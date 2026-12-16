"""Monstruos de hielo (Cumbres Heladas / zona c_glaciar del continente central): del diseño vóxel al juego.

python3 herramientas/monstruos_hielo_3d.py

Toma los diseños aprobados de herramientas/monstruos_hielo.py (a su tamaño en gatos, TAMANO) y escribe para cada uno:
  arte3d/monstruos/<id>/modelo.glb + camina1, camina2, carga, golpe, especial (.glb)   las poses que alterna el juego
  arte3d/monstruos_bajo/<id>/modelo.glb                                               el modelo liviano (lejos, celular)
Las poses se hacen inclinando y estirando el modelo entero (muestreo inverso con numpy: sin agujeros).
Los efectos vivos (partículas, luces, puntas de hielo al caminar, flotar, rebotar) los hace el juego:
juego3d/combate/vida_hielo.gd, según "hielo" en juego/datos/monstruos.json (exportar_monstruos.py escribe sus datos).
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
    ("cristalito", "Cristalito", 60, "normal", True, 3.4, "cria", ""),
    ("escarchito", "Escarchito", 61, "normal", False, 2.2, "rebote", ""),
    ("carambalo", "Carámbalo", 63, "normal", True, 2.0, "flota", ""),
    ("espectro_helado", "Espectro Helado", 66, "normal", True, 2.2, "espectro", ""),
    ("errante_glacial", "Errante Glacial", 68, "normal", True, 1.8, "puntas", ""),
    ("cristaracnido", "Cristarácnido", 71, "minijefe", True, 3.0, "arana", "salto"),
    ("golem_glaciar", "Gólem de Glaciar", 73, "minijefe", True, 1.6, "golem", "embestida"),
    ("vigia_sin_rostro", "Vigía Sin Rostro", 76, "minijefe", True, 1.4, "vigia", "aullido"),
]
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


def voxeles_de(nombre):
    """El diseño a su tamaño, apoyado en y = 0 y SIN el rastro de puntas (en el juego son un efecto aparte)."""
    mh.SIN_RASTRO = True
    gato = mh.je.md.maine_coon()
    ys = [k[1] for k in gato.v]
    alto_gato = max(ys) - min(ys) + 1
    fn = dict((n, f) for n, _, _, f in mh.MONSTRUOS)[nombre]
    m = mh.con_tamano(nombre, fn, alto_gato)
    mh.SIN_RASTRO = False
    y0 = min(k[1] for k in m.v)
    return {(x, y - y0, z): c for (x, y, z), c in m.v.items()}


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
        base = voxeles_de(nombre)
        alto, radio, centro = medidas(base)
        carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
        os.makedirs(carpeta, exist_ok=True)
        caras = 0
        k = GRUESO.get(mid, 1)
        for pose in POSES:
            v = posar(base, pose, mid in FLOTAN)
            if k > 1:
                v = mitad(v, k)
            P, N, T, C, I = ex.malla(v, (centro[0] / k, centro[1] / k), escala=ex.VOXEL * k)
            ex.escribir_glb(os.path.join(carpeta, ("modelo" if pose == "quieto" else pose) + ".glb"), mid, P, N, T, C, I)
            caras = max(caras, len(I) // 6)
        bajo = os.path.join(RAIZ, "arte3d", "monstruos_bajo", mid)
        os.makedirs(bajo, exist_ok=True)
        kb = k * 2
        P, N, T, C, I = ex.malla(mitad(base, kb), (centro[0] / kb, centro[1] / kb), escala=ex.VOXEL * kb)
        ex.escribir_glb(os.path.join(bajo, "modelo.glb"), mid, P, N, T, C, I)
        datos[mid] = (alto, radio)
        print("ok", mid, "alto", round(alto, 2), "radio", round(radio, 2), "caras", caras, "liviano", len(I) // 6)
    return datos


def medidas_de(mid):
    """Alto y radio (bloques) sin escribir modelos: para exportar_monstruos.py --solo-datos."""
    nombre = dict((i, n) for i, n, *_ in HIELO)[mid]
    alto, radio, _ = medidas(voxeles_de(nombre))
    return alto, radio


if __name__ == "__main__":
    exportar()
