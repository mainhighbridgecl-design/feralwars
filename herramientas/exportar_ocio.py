"""Modelos de la pose ociosa (juego3d/jugador/pose_ociosa.gd): el cuadro "quieto" partido en piezas rígidas.

    python3 herramientas/exportar_ocio.py            (todas las razas, macho y hembra)

Para que el personaje se siente, se ponga en cuatro patas o se eche sin deformarse, cada pieza (cuerpo, cabeza, brazo
y antebrazo (codo), muslo, pierna de abajo (rodilla) y planta del pie (tobillo), cola) se mueve entera. Partir la malla en el juego no sirve: el mallado junta caras de muchos vóxeles y, al
separar las piezas, quedan agujeros donde se tocaban. Acá se parte cada vóxel y cada pieza se mallea cerrada.

Por carpeta (macho <lado>_<raza> y hembra <lado>_<raza>_hembra), un .glb con un nodo por pieza:
  arte3d/personajes/<carpeta>/cuerpo_ocio.glb         el cuerpo sin ropa (sin los vóxeles de la cara, como caras.py)
  arte3d/personajes/<carpeta>/ocio.glb                el modelo vestido, sin arma (cuando no hay equipo)
  arte3d/equipo/<carpeta>/casco_<rareza>_ocio.glb     (hembra: solo el casco; la ropa es la del macho)
  arte3d/equipo/<lado>_<raza>/<slot>_<rareza>_ocio.glb  armadura, pantalones, zapatos
Los vértices quedan en el espacio del cuadro (como los demás .glb); el juego cuelga cada nodo de su punto de giro.
La cara (ojos y boca de caras.py) va entera con la cabeza: no hace falta partirla.

Correr después de exportar_3d.py, exportar_equipo.py, sexos.py y caras.py.
"""
import importlib.util, json, os, struct, sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cm = _cargar("caras", "caras.py")
eqx, ex, eq, pv2 = cm.eqx, cm.ex, cm.eq, cm.pv2
PIEZAS = ["cuerpo", "cabeza", "brazo_i", "brazo_d", "antebrazo_i", "antebrazo_d", "pierna_i", "pierna_d", "pie_i", "pie_d",
          "planta_i", "planta_d", "cola"]
CODO = 16          # del codo para abajo (y < 16): el antebrazo con la mano
RODILLA = 5        # de la rodilla para abajo (y < 5): la pierna de abajo ("pie")
TOBILLO = 2        # del tobillo para abajo (y < 2): la planta del pie


def parte(X, Y, Z, ancho):
    """La pieza de un vóxel (centro en vóxeles, x y z centrados como en el juego). Igual que pose_ociosa.gd."""
    if Z < -4.6 and abs(X) < 3.6 and Y < 26:
        return "cola"
    if Y >= 7 and ((abs(X) >= ancho and Y < 25) or (abs(X) >= ancho + 1 and Y < 28)):
        if Y < CODO:
            return "antebrazo_d" if X > 0 else "antebrazo_i"
        return "brazo_d" if X > 0 else "brazo_i"
    if Y >= 24:
        return "cabeza"
    if Y < TOBILLO:                               # la planta: para apoyarla o doblarla en el tobillo
        return "planta_d" if X > 0 else "planta_i"
    if Y < RODILLA:                               # de la rodilla para abajo: para sentarse con los pies en el suelo
        return "pie_d" if X > 0 else "pie_i"
    if Y < 11:
        return "pierna_d" if X > 0 else "pierna_i"
    return "cuerpo"


def partir(voxeles, W):
    centro = (W / 2.0, 5.5)
    out = {}
    for (x, y, z), c in voxeles.items():
        p = parte(x + 0.5 - centro[0], y + 0.5, z + 0.5 - centro[1], W / 2.0)
        out.setdefault(p, {})[(x, y, z)] = c
    return out


def glb_partes(ruta, nombre, voxeles, W):
    """Un .glb con un nodo (y una malla cerrada) por pieza."""
    centro = (W / 2.0, 5.5)
    partes, vistas, accesos, mallas, nodos = [], [], [], [], []
    desplaz = 0

    def agregar(arr, tipo, comp, objetivo, minmax=False, normalizado=False):
        nonlocal desplaz
        datos = arr.tobytes()
        relleno = (-len(datos)) % 4
        vistas.append({"buffer": 0, "byteOffset": desplaz, "byteLength": len(datos), "target": objetivo})
        acc = {"bufferView": len(vistas) - 1, "componentType": comp, "count": int(arr.shape[0]), "type": tipo}
        if normalizado:
            acc["normalized"] = True
        if minmax:
            acc["min"] = [float(v) for v in arr.min(axis=0)]
            acc["max"] = [float(v) for v in arr.max(axis=0)]
        accesos.append(acc)
        partes.append(datos + b"\0" * relleno)
        desplaz += len(datos) + relleno
        return len(accesos) - 1

    por_parte = partir(voxeles, W)
    for p in PIEZAS:
        if not por_parte.get(p):
            continue
        P, N, T, C, I = eqx.malla_junta(por_parte[p], centro)
        a_pos = agregar(P, "VEC3", 5126, 34962, True)
        a_nor = agregar(N, "VEC3", 5126, 34962)
        a_uv = agregar(T, "VEC2", 5126, 34962)
        a_col = agregar(np.round(C * 255).astype(np.uint8), "VEC4", 5121, 34962, normalizado=True)
        a_ind = agregar(I, "SCALAR", 5125, 34963)
        mallas.append({"name": p, "primitives": [{"attributes": {"POSITION": a_pos, "NORMAL": a_nor, "TEXCOORD_0": a_uv,
                                                                "COLOR_0": a_col}, "indices": a_ind, "material": 0}]})
        nodos.append({"name": p, "mesh": len(mallas) - 1})
    binario = b"".join(partes)
    gltf = {
        "asset": {"version": "2.0", "generator": "gatos-vs-perros exportar_ocio.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"name": nombre, "children": list(range(1, len(nodos) + 1))}] + nodos,
        "meshes": mallas,
        "materials": [{"name": "voxel", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
        "buffers": [{"byteLength": len(binario)}],
        "bufferViews": vistas, "accessors": accesos,
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    with open(ruta, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binario)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(binario), 0x004E4942) + binario)


def sin_cara(lado, q, desnudo):
    """El modelo quieto sin los vóxeles de la cara que pone caras.py (como los cuerpos del juego)."""
    ref, zona, _piezas = cm.zonas(lado, q, desnudo)
    Z = zona["ojos"] | zona["boca"]
    v = pv2.personaje(lado, q, 0, con_arma=False, desnudo=desnudo).v
    return {k: c for k, c in v.items() if not (k in Z and v[k] == ref.get(k))}


def exportar(lado, rid, p, hembra):
    q = pv2.hembra(rid, p) if hembra else p
    carpeta = f"{lado}_{rid}" + ("_hembra" if hembra else "")
    W = 15 + p.get("ancho", 0)
    c_pers = os.path.join(RAIZ, "arte3d", "personajes", carpeta)
    c_equi = os.path.join(RAIZ, "arte3d", "equipo", carpeta)
    os.makedirs(c_equi, exist_ok=True)
    n = 0
    glb_partes(os.path.join(c_pers, "cuerpo_ocio.glb"), f"{carpeta}_cuerpo_ocio", sin_cara(lado, q, True), W)
    glb_partes(os.path.join(c_pers, "ocio.glb"), f"{carpeta}_ocio", sin_cara(lado, q, False), W)
    n += 2
    _cuerpo, pzs = eq.piezas(lado, q, 0)
    for slot, por_r in pzs.items():
        if slot == "arma" or (hembra and slot != "casco"):
            continue
        for r, v in por_r.items():
            if v:
                glb_partes(os.path.join(c_equi, f"{slot}_{r}_ocio.glb"), f"{carpeta}_{slot}_{r}_ocio", v, W)
                n += 1
    return n


def main():
    total = 0
    for lado, rid, p in pv2.RAZAS:
        for hembra in (False, True):
            total += exportar(lado, rid, p, hembra)
        print("ok", lado, rid)
    print(total, "modelos de pose ociosa")


if __name__ == "__main__":
    main()
