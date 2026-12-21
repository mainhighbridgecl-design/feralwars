"""Castillos reales para el juego: El Gran Guardián (perros) y La Gran Esfinge (gatos), ambos góticos.

Uso:  python3 herramientas/castillos/exportar.py

Arma el castillo con las mismas piezas de las imágenes de diseño (perro_gotico.py) y escribe:
  - juego/datos/castillos/<bando>.bin: la malla (triángulos con normales y color; aparte los que brillan) y el
    mapa de alturas del choque, en el formato de var_to_bytes de Godot (lo lee juego3d/mundo/castillo_real.gd).
  - juego/datos/castillos.json: dónde va, a qué altura, el podio que se escribe en el terreno (celdas de 3 x 3)
    y las celdas donde no crecen árboles ni matas.
Coordenadas: el castillo mira al sur (+z del juego); su centro en el mundo es "centro" (x, y del suelo, z).
"""
import json, math, os, struct, sys
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, AQUI)
import estilo                                   # noqa: E402
import perro_gotico as GOT                      # noqa: E402
import gato_gotico as GAT                       # noqa: E402

# Cada uno al norte de su capital, sobre el camino real que sale por la puerta norte; el pecho mira a la ciudad.
CASTILLOS = {
    'perros': dict(nombre='El Gran Guardián', centro=(2234, 231), base=13,
                   suelo=GOT.gotico_suelo, castillo=GOT.gotico_castillo),
    'gatos': dict(nombre='La Gran Esfinge', centro=(219, 313), base=12,
                  suelo=GAT.gato_suelo, castillo=GAT.gato_castillo),
}
# Rectángulo que ocupa (local al centro): sin árboles ni monstruos adentro.
OCUPA = (-52, 52, -72, 92)


# ------------------------------------------------------------------ malla

def malla(cfg):
    E = estilo.Escena(220, res=1.0)
    cx, cy = 110.0, 110.0
    cfg['castillo'](E, cx, cy, 0.0, rotulos=False)
    grupos = [[], []]
    for tris, cols, brillo in zip(E.piezas, E.colores, E.brillo):
        tris = np.asarray(tris, np.float64)
        # escena (x este, y sur, z arriba) -> juego (x este, y arriba, z sur), local al centro
        g = np.stack([tris[..., 0] - cx, tris[..., 2], tris[..., 1] - cy], -1)
        n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])
        largo = np.linalg.norm(n, axis=1)
        ok = largo > 1e-7
        g, n, cols, brillo = g[ok], n[ok] / largo[ok, None], cols[ok], brillo[ok]
        if not len(g):
            continue
        # normales hacia afuera de la pieza (todas son convexas o casi)
        centro = g.reshape(-1, 3).mean(0)
        afuera = np.einsum('ij,ij->i', n, g.mean(1) - centro) < 0
        n[afuera] *= -1
        # Godot dibuja de frente los triángulos en sentido horario vistos desde afuera
        frente = np.einsum('ij,ij->i', np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]), n) > 0
        g[frente] = g[frente][:, [0, 2, 1]]
        for k in range(len(g)):
            grupos[int(brillo[k] > 0)].append((g[k], n[k], cols[k]))
    return grupos


def alturas(grupos):
    """Altura máxima de lo construido en cada celda de 1 x 1 (para el choque)."""
    x0, x1, z0, z1 = OCUPA
    w, d = x1 - x0, z1 - z0
    h = np.full((w, d), -1e9)
    for grupo in grupos:
        if not grupo:
            continue
        T = np.array([t for t, _, _ in grupo])
        lado = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.maximum(
            np.linalg.norm(T[:, 2] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1)))
        pasos = np.clip(np.ceil(lado / 0.35), 1, 120).astype(int)
        for p in np.unique(pasos):
            sel = T[pasos == p]
            a, b = np.meshgrid(np.arange(p + 1), np.arange(p + 1), indexing='ij')
            m = a + b <= p
            u, v = a[m] / p, b[m] / p
            pts = sel[:, None, 0] + u[None, :, None] * (sel[:, None, 1] - sel[:, None, 0]) + \
                v[None, :, None] * (sel[:, None, 2] - sel[:, None, 0])
            pts = pts.reshape(-1, 3)
            i = np.floor(pts[:, 0] - x0).astype(int)
            j = np.floor(pts[:, 2] - z0).astype(int)
            ok = (i >= 0) & (i < w) & (j >= 0) & (j < d)
            np.maximum.at(h, (i[ok], j[ok]), pts[ok, 1])
    # vértices del mapa de alturas: lo más alto de las 4 celdas que tocan (así no quedan rendijas)
    hv = np.full((w + 1, d + 1), -1e9)
    for di in (0, 1):
        for dj in (0, 1):
            hv[di:di + w, dj:dj + d] = np.maximum(hv[di:di + w, dj:dj + d], h)
    # donde no hay nada construido el choque se hunde bien abajo: ahí manda el terreno (también sobre el mar)
    hv[hv < -1e8] = -60.0
    return hv


# ------------------------------------------------------------------ suelo

def suelo(cfg):
    """Podio, escalinata, estanque y jardines en celdas de 3 x 3 alineadas al mundo."""
    CENTRO, BASE = cfg['centro'], cfg['base']
    X0 = (CENTRO[0] + OCUPA[0]) // 3 * 3 - 3
    Z0 = (CENTRO[1] + OCUPA[2]) // 3 * 3 - 3
    N = max(OCUPA[1] - OCUPA[0], OCUPA[3] - OCUPA[2]) + 12
    E = estilo.Escena(N, res=1.0)
    E.alt[:] = -999
    cfg['suelo'](E, CENTRO[0] - X0, CENTRO[1] - Z0, float(BASE))
    celdas = []
    libres = []
    for i in range(0, N - 2, 3):
        for j in range(0, N - 2, 3):
            wx, wz = X0 + i, Z0 + j
            lx, lz = wx + 1.5 - CENTRO[0], wz + 1.5 - CENTRO[1]
            dentro = OCUPA[0] <= lx <= OCUPA[1] and OCUPA[2] <= lz <= OCUPA[3]
            a = float(E.alt[i + 1, j + 1])
            if a < -900:
                if dentro:
                    libres.append([wx, wz])
                continue
            mat = int(E.mat[i + 1, j + 1])
            arriba = '%02x%02x%02x' % tuple(int(round(c * 255)) for c in E.col[i + 1, j + 1])
            lado = '%02x%02x%02x' % tuple(int(round(c * 255)) for c in E.lado[i + 1, j + 1])
            h = int(math.floor(a + 0.5)) + (1 if mat == 1 else 0)   # agua: la superficie queda en h - 1
            celdas.append([wx, wz, h, 'w' if mat == 1 else 's', arriba, lado])
    return celdas, libres


# ------------------------------------------------------------------ formato de Godot (var_to_bytes)

def _u32(v):
    return struct.pack('<I', v)


def var_entero(v):
    return _u32(2) + struct.pack('<i', v)


def var_real(v):
    return _u32(3 | (1 << 16)) + struct.pack('<d', v)


def var_vec3(arr):
    arr = np.ascontiguousarray(arr, '<f4').reshape(-1, 3)
    return _u32(36) + _u32(len(arr)) + arr.tobytes()


def var_color(arr):
    arr = np.ascontiguousarray(arr, '<f4').reshape(-1, 4)
    return _u32(37) + _u32(len(arr)) + arr.tobytes()


def var_f32(arr):
    arr = np.ascontiguousarray(arr, '<f4').ravel()
    return _u32(32) + _u32(len(arr)) + arr.tobytes()


def var_lista(items):
    return _u32(28) + _u32(len(items)) + b''.join(items)


def uno(bando, cfg):
    grupos = malla(cfg)
    celdas, libres = suelo(cfg)
    CENTRO, BASE = cfg['centro'], cfg['base']
    # el podio no pisa el suelo de la ciudad (su anillo de bosque y el camino real ya llegan hasta acá)
    ciudad = json.load(open(os.path.join(REPO, 'juego/datos/ciudades.json')))[bando]
    ind = json.load(open(os.path.join(REPO, 'juego/datos/mundo/indice.json')))
    ap = ind['aparicion'][bando]
    ccx, ccz = int(ap['x']) + ciudad['desfase'][0], int(ap['z']) + ciudad['desfase'][1]
    tomadas = set()
    for j, fila in enumerate(ciudad['filas']):
        for i, t in enumerate(fila):
            if t != '.':
                tomadas.add((ccx + ciudad['x0'] + i * 3, ccz + ciudad['z0'] + j * 3))
    celdas = [c for c in celdas if (c[0], c[1]) not in tomadas]
    libres = [c for c in libres if (c[0], c[1]) not in tomadas]
    hv = alturas(grupos)
    partes = []
    for grupo in grupos:
        if grupo:
            T = np.array([t for t, _, _ in grupo], np.float32).reshape(-1, 3)
            Nn = np.repeat(np.array([n for _, n, _ in grupo], np.float32), 3, 0)
            C = np.repeat(np.array([c for _, _, c in grupo], np.float32), 3, 0)
            C = np.concatenate([C, np.ones((len(C), 1), np.float32)], 1)
        else:
            T = Nn = np.zeros((0, 3), np.float32)
            C = np.zeros((0, 4), np.float32)
        partes += [var_vec3(T), var_vec3(Nn), var_color(C)]
    # alturas en el orden de HeightMapShape3D: fila por fila a lo largo de x
    ancho, largo = hv.shape
    datos = var_lista(partes + [var_f32(hv.T), var_entero(ancho), var_entero(largo),
                                var_real(float(OCUPA[0])), var_real(float(OCUPA[2]))])
    os.makedirs(os.path.join(REPO, 'juego/datos/castillos'), exist_ok=True)
    with open(os.path.join(REPO, 'juego/datos/castillos/%s.bin' % bando), 'wb') as f:
        f.write(datos)
    print(bando, 'triángulos', sum(len(g) for g in grupos), '(brillan %d)' % len(grupos[1]),
          'celdas', len(celdas), 'libres', len(libres), 'bin %.1f MB' % (len(datos) / 1e6),
          'choque', ancho, 'x', largo, 'alto máx %.1f' % hv.max())
    return {
        'nombre': cfg['nombre'],
        'centro': [CENTRO[0], BASE, CENTRO[1]],
        'malla': 'res://juego/datos/castillos/%s.bin' % bando,
        'ocupa': [CENTRO[0] + OCUPA[0], CENTRO[1] + OCUPA[2], OCUPA[1] - OCUPA[0], OCUPA[3] - OCUPA[2]],
        'celdas': celdas,
        'libres': libres,
    }


def main():
    salida = {
        'nota': 'Castillos reales de cada bando. Lo genera herramientas/castillos/exportar.py; lo usa '
                'juego3d/mundo/castillo_real.gd (suelo al leer las zonas y el castillo al acercarse).',
    }
    for bando, cfg in CASTILLOS.items():
        salida[bando] = uno(bando, cfg)
    with open(os.path.join(REPO, 'juego/datos/castillos.json'), 'w') as f:
        json.dump(salida, f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
