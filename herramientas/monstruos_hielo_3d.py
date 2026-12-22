"""Monstruos de hielo (Cumbres Heladas / zona c_glaciar del continente central): del diseño vóxel al juego.

python3 herramientas/monstruos_hielo_3d.py

Toma los diseños aprobados de herramientas/monstruos_hielo.py (a su tamaño en gatos, TAMANO) y escribe para cada uno:
  arte3d/monstruos/<id>/modelo.glb        el modelo POR PIEZAS: un nodo por pieza (cuerpo, cabeza, brazos, patas,
                                          carámbanos...), colgado de su pieza madre (PADRES) y con el origen en su
                                          punto de giro (los pivotes que marca pieza() en el diseño)
  arte3d/monstruos_bajo/<id>/modelo.glb   el modelo liviano de una pieza (lejos, celular: no se anima)
El juego mueve las piezas (respira, mira, acciones de espera, pasos, ataques) en juego3d/combate/vida_hielo.gd según
"hielo" en juego/datos/monstruos.json (exportar_monstruos.py escribe sus datos), con las fichas aprobadas.
posar() queda para las vistas previas (ya no se exportan poses enteras).
1 vóxel = 1/24 de bloque, como los personajes y el resto de los monstruos: el Maine Coon mide lo mismo que en el juego.
"""
import importlib.util, io, contextlib, math, os, sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


ex = _cargar("exportar_3d", "exportar_3d.py")
mh = _cargar("monstruos_hielo", "monstruos_hielo.py")

# id, nombre del diseño, nivel, rango, agresivo, velocidad (bloques/s), efecto vivo (vida_hielo.gd), especial
HIELO = [
    ("cristalito", "Cristalito", 40, "normal", True, 3.4, "cria", ""),
    ("escarchito", "Escarchito", 42, "normal", False, 2.2, "rebote", ""),
    ("carambalo", "Carámbalo", 46, "normal", True, 2.0, "flota", ""),
    ("espectro_helado", "Espectro Helado", 52, "normal", True, 2.2, "espectro", ""),
    ("errante_glacial", "Errante Glacial", 56, "normal", True, 1.8, "puntas", ""),
    ("cristaracnido", "Cristarácnido", 62, "minijefe", True, 3.0, "arana", "salto"),
    ("golem_glaciar", "Gólem de Glaciar", 66, "minijefe", True, 1.6, "golem", "embestida"),
    ("vigia_sin_rostro", "Vigía Sin Rostro", 72, "minijefe", True, 1.4, "vigia", "aullido"),
]
# Ataques a distancia (fichas aprobadas, 16 dic 2026; juego3d/combate/tiro_hielo.gd). alcance/minimo/lejos en bloques,
# cada = segundos entre tiros, mult = daño respecto al ataque normal. "lejos" > 0: se queda a esa distancia (distancia pura).
DISTANCIA = {
    "carambalo": {"tipo": "caramb", "alcance": 7.0, "minimo": 1.5, "lejos": 5.0, "cada": 2.8, "mult": 1.0},
    "espectro_helado": {"tipo": "llama", "alcance": 8.0, "minimo": 2.0, "lejos": 5.5, "cada": 3.4, "mult": 1.0},
    "errante_glacial": {"tipo": "fila", "alcance": 6.5, "minimo": 2.5, "cada": 6.0, "mult": 1.0},
    "cristaracnido": {"tipo": "tela", "alcance": 7.0, "minimo": 3.0, "cada": 7.0, "mult": 1.0},
    "golem_glaciar": {"tipo": "penasco", "alcance": 9.0, "minimo": 3.5, "cada": 8.0, "mult": 1.0},
    "vigia_sin_rostro": {"tipo": "rayo", "alcance": 10.0, "minimo": 3.0, "cada": 7.0, "mult": 1.0},
}
# Cómo se mueve cada pose: inclinación hacia adelante (grados), balanceo de lado, estirado vertical, empuje adelante
# (vóxeles) y giro. "carga" se echa atrás y se encoge; "golpe" se lanza adelante; "especial" exagera la carga.
POSES = {
    "quieto": (0, 0, 1.00, 0, 0),
    "camina1": (4, 4, 0.98, 1, 4),
    "camina2": (4, -4, 0.98, 1, -4),
    "carga": (-10, 0, 0.92, -2, 0),
    "golpe": (16, 0, 1.04, 4, 0),
    "especial": (-16, 0, 0.88, -3, 0),
}
FLOTAN = {"carambalo", "espectro_helado"}          # no se inclinan tanto: se mecen


def modelo_de(nombre):
    """El diseño a su tamaño, apoyado en y = 0, SIN el rastro de puntas (en el juego son un efecto aparte) ni lo que
    es partícula ("fuera"). Devuelve (vóxeles, pieza de cada vóxel, pivotes)."""
    mh.SIN_RASTRO = True
    gato = mh.je.md.maine_coon()
    ys = [k[1] for k in gato.v]
    alto_gato = max(ys) - min(ys) + 1
    fn = dict((n, f) for n, _, _, f in mh.MONSTRUOS)[nombre]
    m = mh.con_tamano(nombre, fn, alto_gato)
    mh.SIN_RASTRO = False
    piezas = getattr(m.v, "partes", {})
    fuera = {"fuera", "rastro"}
    y0 = min(k[1] for k, c in m.v.items() if piezas.get(k, "cuerpo") not in fuera)
    vox, de = {}, {}
    for (x, y, z), c in m.v.items():
        p = piezas.get((x, y, z), "cuerpo")
        if p in fuera:
            continue
        vox[(x, y - y0, z)] = c
        de[(x, y - y0, z)] = p
    piv = {n: (p[0], p[1] - y0, p[2]) for n, p in getattr(m, "pivotes", {}).items()}
    return vox, de, piv


def voxeles_de(nombre):
    return modelo_de(nombre)[0]


def posar(vox, pose, flota=False):
    """Inclina (eje x, alrededor de la base), balancea (eje z), estira y empuja el modelo: muestreo inverso."""
    incl, bal, sy, dz, giro = POSES[pose]
    if flota:
        incl, bal = incl * 0.4, bal * 0.6
    if pose == "quieto":
        return dict(vox)
    keys = np.array(list(vox.keys()), np.int32)
    cols = list(vox.values())
    lo, hi = keys.min(0), keys.max(0)
    dims = hi - lo + 1
    vol = np.full(tuple(dims), -1, np.int32)
    vol[tuple((keys - lo).T)] = np.arange(len(keys))
    a, b, g = math.radians(incl), math.radians(bal), math.radians(giro)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])
    S = np.diag([1 / math.sqrt(sy), sy, 1 / math.sqrt(sy)])
    M = Ry @ Rz @ Rx @ S                                                    # fuente -> destino
    Minv = np.linalg.inv(M)
    piv = np.array([(lo[0] + hi[0]) / 2.0, 0.0, (lo[2] + hi[2]) / 2.0])
    # caja de destino: las esquinas transformadas
    esq = np.array([[x, y, z] for x in (lo[0], hi[0] + 1) for y in (lo[1], hi[1] + 1) for z in (lo[2], hi[2] + 1)], float)
    d = (esq - piv) @ M.T + piv + np.array([0, 0, dz])
    dlo, dhi = np.floor(d.min(0)).astype(int) - 1, np.ceil(d.max(0)).astype(int) + 1
    dlo[1] = max(dlo[1], 0)
    gx, gy, gz = np.meshgrid(np.arange(dlo[0], dhi[0]), np.arange(dlo[1], dhi[1]), np.arange(dlo[2], dhi[2]), indexing="ij")
    P = np.stack([gx, gy, gz], -1).reshape(-1, 3).astype(float) + 0.5
    src = (P - piv - np.array([0, 0, dz])) @ Minv.T + piv
    si = np.floor(src).astype(int) - lo
    ok = np.all((si >= 0) & (si < dims), axis=1)
    idx = np.full(len(P), -1)
    idx[ok] = vol[tuple(si[ok].T)]
    sel = idx >= 0
    out = {}
    dest = np.floor(P[sel]).astype(int)
    for (x, y, z), i in zip(dest.tolist(), idx[sel].tolist()):
        out[(x, y, z)] = cols[i]
    return out


# Los grandes se exportan con vóxeles más gruesos (k = 2 o 3: cada k x k x k = 1), con el mismo tamaño en el mundo:
# así el modelo pesa 4 a 9 veces menos y anda bien en el celular. El liviano lleva el doble de k.
GRUESO = {"cristaracnido": 3, "golem_glaciar": 2, "vigia_sin_rostro": 2}


def mitad_piezas(vox, de, k=2):
    """Como mitad(), pero cada pieza por separado (una celda gruesa no mezcla piezas)."""
    if k <= 1:
        return vox, de
    por = {}
    for p, c in vox.items():
        por.setdefault(de[p], {})[p] = c
    out, out_de = {}, {}
    for nombre, v in por.items():
        for p, c in mitad(v, k).items():
            if p not in out:
                out[p] = c
                out_de[p] = nombre
    return out, out_de


# De qué pieza cuelga cada una (las que faltan cuelgan de la raíz: "suelo", las piernas y las patas, para que los pies
# no se despeguen cuando el cuerpo sube y baja).
PADRES = {
    "escarchito": {"cristal": "cuerpo", "ojos": "cuerpo"},
    "carambalo": dict({"ojo": "nucleo", "caramb_c": "nucleo"}, **{"caramb%d" % i: "nucleo" for i in range(9)}),
    "espectro_helado": {"manto": "cuerpo", "faldon": "manto", "cabeza": "cuerpo", "brazo_i": "cuerpo",
                        "brazo_d": "cuerpo", "farol": "brazo_d"},
    "errante_glacial": {"cabeza": "torso", "brazo_i": "torso", "brazo_d": "torso"},
    "cristaracnido": {"abdomen": "cuerpo", "queli_i": "cuerpo", "queli_d": "cuerpo"},
    "cristalito": {"abdomen": "cuerpo", "queli_i": "cuerpo", "queli_d": "cuerpo"},
    "golem_glaciar": {"cabeza": "torso", "brazo_i": "torso", "brazo_d": "torso"},
    "vigia_sin_rostro": {"cabeza": "torso", "halo": "cabeza", "brazo_i": "torso", "brazo_d": "torso",
                         "cadena_i": "torso", "cadena_d": "torso"},
}


def glb_piezas(ruta, nombre, vox, de, piv, centro, k, padres):
    """Un .glb con un nodo por pieza: su malla con el origen en el pivote y colgado de su madre."""
    import json, struct
    import numpy as np
    esc = ex.VOXEL * k
    por = {}
    for p, c in vox.items():
        por.setdefault(de[p], {})[p] = c
    nombres = sorted(por, key=lambda n: (n != "cuerpo" and n != "torso" and n != "nucleo", n))
    # pivote en metros (las coordenadas del modelo que arma ex.malla con este centro)
    def en_metros(p):
        return np.array([(p[0] - centro[0]) * ex.VOXEL, p[1] * ex.VOXEL, (p[2] - centro[1]) * ex.VOXEL], np.float32)
    pm = {n: (en_metros(piv[n]) if n in piv else np.zeros(3, np.float32)) for n in nombres}
    bufs, vistas, accesos, mallas, nodos = [], [], [], [], []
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
        bufs.append(datos + b"\0" * relleno)
        desplaz += len(datos) + relleno
        return len(accesos) - 1

    indice = {}
    caras = 0
    for n in nombres:
        P, N, T, C, I = ex.malla(por[n], (centro[0] / k, centro[1] / k), escala=esc)
        P = (P - pm[n]).astype(np.float32)
        caras += len(I) // 6
        a = [agregar(P, "VEC3", 5126, 34962, True), agregar(N, "VEC3", 5126, 34962), agregar(T, "VEC2", 5126, 34962),
             agregar(np.round(C * 255).astype(np.uint8), "VEC4", 5121, 34962, normalizado=True),
             agregar(I, "SCALAR", 5125, 34963)]
        mallas.append({"name": n, "primitives": [{"attributes": {"POSITION": a[0], "NORMAL": a[1], "TEXCOORD_0": a[2],
                                                                "COLOR_0": a[3]}, "indices": a[4], "material": 0}]})
        madre = padres.get(n)
        if madre not in por:
            madre = None
        t = pm[n] - (pm[madre] if madre else 0)
        indice[n] = len(nodos) + 1
        nodos.append({"name": n, "mesh": len(mallas) - 1, "translation": [float(v) for v in t], "_madre": madre})
    raiz_hijos = []
    for n, nd in zip(nombres, nodos):
        madre = nd.pop("_madre")
        if madre:
            nodos[indice[madre] - 1].setdefault("children", []).append(indice[n])
        else:
            raiz_hijos.append(indice[n])
    binario = b"".join(bufs)
    gltf = {
        "asset": {"version": "2.0", "generator": "gatos-vs-perros monstruos_hielo_3d.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"name": nombre, "children": raiz_hijos}] + nodos,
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
    return caras, nombres


def mitad(vox, k=2):
    """Cada k x k x k vóxeles = 1 (el color que más hay; los brillantes se conservan)."""
    from collections import Counter
    celdas = {}
    for (x, y, z), c in vox.items():
        celdas.setdefault((x // k, y // k, z // k), []).append(c)
    out = {}
    minimo = max(2, k * k // 2)
    for celda, lst in celdas.items():
        br = [c for c in lst if max(c) > 225 and (max(c) - min(c)) > 60]
        if len(lst) >= minimo or br:
            out[celda] = Counter(br or lst).most_common(1)[0][0]
    return out


def medidas(vox):
    xs = [k[0] for k in vox]; ys = [k[1] for k in vox]; zs = [k[2] for k in vox]
    alto = (max(ys) + 1) * ex.VOXEL
    radio = max(max(xs) - min(xs) + 1, max(zs) - min(zs) + 1) * ex.VOXEL / 2.0
    return alto, radio, ((min(xs) + max(xs) + 1) / 2.0, (min(zs) + max(zs) + 1) / 2.0)


def exportar():
    datos = {}
    for mid, nombre, *_ in HIELO:
        base, de, piv = modelo_de(nombre)
        alto, radio, centro = medidas(base)
        carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
        os.makedirs(carpeta, exist_ok=True)
        for pose in POSES:                                         # las poses enteras de antes ya no se usan
            viejo = os.path.join(carpeta, pose + ".glb")
            if pose != "quieto" and os.path.exists(viejo):
                os.remove(viejo)
        k = GRUESO.get(mid, 1)
        v, d = mitad_piezas(base, de, k)
        caras, piezas = glb_piezas(os.path.join(carpeta, "modelo.glb"), mid, v, d, piv, centro, k, PADRES.get(mid, {}))
        bajo = os.path.join(RAIZ, "arte3d", "monstruos_bajo", mid)
        os.makedirs(bajo, exist_ok=True)
        kb = k * 2
        P, N, T, C, I = ex.malla(mitad(base, kb), (centro[0] / kb, centro[1] / kb), escala=ex.VOXEL * kb)
        ex.escribir_glb(os.path.join(bajo, "modelo.glb"), mid, P, N, T, C, I)
        datos[mid] = (alto, radio)
        print("ok", mid, "alto", round(alto, 2), "radio", round(radio, 2), "caras", caras, "liviano", len(I) // 6, "piezas", piezas)
    return datos


def medidas_de(mid):
    """Alto y radio (bloques) sin escribir modelos: para exportar_monstruos.py --solo-datos."""
    nombre = dict((i, n) for i, n, *_ in HIELO)[mid]
    alto, radio, _ = medidas(voxeles_de(nombre))
    return alto, radio


if __name__ == "__main__":
    exportar()
