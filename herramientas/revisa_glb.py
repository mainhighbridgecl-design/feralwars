"""Revisa un modelo por piezas (.glb con sus clips adentro) antes de mostrarlo. Sirve para cualquier criatura, no solo el león.

    python3 herramientas/revisa_glb.py modelo.glb                      bucles, piso y caras al revés
    python3 herramientas/revisa_glb.py modelo.glb piso Muerte 1.5,2.4  qué piezas se meten en el piso en esos segundos
    python3 herramientas/revisa_glb.py modelo.glb saltos [grados 60]   piezas que giran o se corren de golpe entre dos cuadros (codo que se da vuelta, ojo que tirita)
    python3 herramientas/revisa_glb.py modelo.glb tira Clip salida.jpg [cuadros] [giro altura distancia foco_y] [t0 t1]
    python3 herramientas/revisa_glb.py modelo.glb cerca Clip:segundo:giro:altura:distancia:foco_y salida.jpg

- bucles: los clips que terminan en _loop tienen que cerrar en 0 (si no, saltan); los demás, terminar cerca de como empiezan.
- piso: el punto más bajo de cada clip. Las zarpas apoyadas van en 0; más de 0.1 bajo el piso se nota.
- caras al revés: Godot no dibuja las caras de atrás. Una pieza armada al revés acá se ve y en el juego desaparece.
Giros en radianes (0 = de frente, -1.57 = de lado).
"""
import math, os, sys
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estudio import Escena, Estudio, camara, _lib, ESTUDIO_LISO

LUZ = dict(ganancia=2.0, emision=1.0)          # como lo ilumina el juego
OCULTO = ('Fx', 'Mota')


def nubes(e): return {i: np.unique(np.concatenate([p[0] for p in e.prims[n['mesh']]]).round(4), axis=0) for i, n in enumerate(e.nodos) if 'mesh' in n}

def bajos(e, V, clip, t):
    m = e.pose(clip, t); return sorted((round(float((V[i] @ m[i][1, :3] + m[i][1, 3]).min()), 3), e.nodos[i]['name']) for i in V if not e.nodos[i]['name'].startswith(OCULTO) and np.linalg.norm(m[i][:3, :3], axis=0).min() > .01)

def clips(e):
    V = nubes(e); mal = 0
    for c, (_, d) in e.anims.items():
        a, b = e.pose(c, 0), e.pose(c, d); dif, donde = max((float(np.abs(a[i] - b[i]).max()), e.nodos[i]['name']) for i in a); bucle = c.endswith('_loop')
        y, pz, t = min(((bajos(e, V, c, t) or [(0.0, 'nada a la vista')])[0] + (round(float(t), 2),)) for t in np.arange(0, d + 1e-6, 1/30)); av = []
        if bucle and dif > 2e-3: av.append(f'NO CIERRA ({donde})')
        if y < -.10: av.append(f'{pz} se mete {-y:.2f} en el piso a los {t} s')
        mal += len(av); print(f'  {c:18s}{d:5.2f} s   cierre {dif:.4f}   piso {y:+.3f}   {"; ".join(av)}')
    return mal

def saltos(e, grados=60.0, parte=.17):
    """Entre un cuadro y el siguiente, a 30 por segundo: qué pieza gira más de «grados» o se corre más de «parte» del alto del personaje.
    Un puño que pega puede pasarse; un codo o una canilla que giran 170 grados son un brazo que se dio vuelta."""
    m0 = e.pose(None, 0); y = [float((p[0] @ m0[i][1, :3] + m0[i][1, 3]).max()) for i, n in enumerate(e.nodos) if 'mesh' in n and not n['name'].startswith(OCULTO) for p in e.prims[n['mesh']]]; alto = max(y)
    for c, (_, d) in e.anims.items():
        A, L = e.pose(c, 0), []
        for k in range(1, int(round(d*30)) + 1):
            B = e.pose(c, min(d, k/30))
            for i, n in enumerate(e.nodos):
                if 'mesh' not in n or n['name'].startswith(OCULTO): continue
                a, b = A[i], B[i]; na, nb = np.linalg.norm(a[:3, :3], axis=0), np.linalg.norm(b[:3, :3], axis=0)
                if min(na.min(), nb.min()) < .01: continue
                g = math.degrees(math.acos(max(-1, min(1, (np.trace((a[:3, :3]/na).T @ (b[:3, :3]/nb)) - 1)/2)))); s_ = float(np.linalg.norm(a[:3, 3] - b[:3, 3]))/alto
                if g > grados or s_ > parte: L.append((g, s_, n['name'], round((k - 1)/30, 2)))
            A = B
        L.sort(reverse=True); print(f'  {c:18s}' + ('; '.join(f'{n} a los {t} s: {g:.0f}°, {s_*100:.0f} % del alto' for g, s_, n, t in L[:5]) + (f'  (y {len(L) - 5} más)' if len(L) > 5 else '') if L else 'parejo'))

def reves(e):
    st = Estudio(700, 700, ss=1); L = st._pieza(e); W = H = 700; C = Counter(); tot = 0; idle = next((c for c in e.anims if c.lower().startswith('idle')), None); m = e.pose(idle, .4) if idle else e.pose(None, 0); T, nom = [], []
    for i, P, *_ in L:
        M = m[i]
        if np.linalg.norm(M[:3, :3], axis=0).min() < 8e-3: continue
        T.append(P @ M[:3, :3].T + M[:3, 3]); nom += [e.nodos[i]['name']]*len(P)
    T = np.concatenate(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); cen = T.reshape(-1, 3); lo, hi = cen.min(0), cen.max(0); foco = (lo + hi)/2; d = np.linalg.norm(hi - lo)*1.9
    for g in np.linspace(0, 2*math.pi, 10, endpoint=False):
        for al in (-.25, .25, .9):
            pos, r, u, f = camara(giro=g, altura=al, distancia=d, foco=foco); foc = (H/2)/math.tan(math.radians(15)); rel = cen - pos; z = rel @ f
            S = np.ascontiguousarray(np.stack([W/2 + (rel @ r)/z*foc, H/2 - (rel @ u)/z*foc, z], -1).reshape(-1, 9).astype(np.float32)); IZ = np.zeros((H, W), np.float32); ID = np.full((H, W), -1, np.int32)
            _lib().ids(W, H, len(S), S.ctypes.data, IZ.ctypes.data, ID.ctypes.data); q = ID[ID >= 0]; tot += len(q); C.update(nom[k] for k in q[((T[q, 0] - pos)*N[q]).sum(1) > 0])
    n = sum(C.values()); print(f'  caras vistas por detrás: {n} de {tot} píxeles ({100*n/max(1, tot):.2f} %)' + (f'   {C.most_common(6)}' if n else '')); return n/max(1, tot) > .001

def dibuja(e, st, clip, t, g, al, d, fy): return st.dibujar(st.triangulos(e, e.pose(clip, t), **LUZ), camara(giro=g, altura=al, distancia=d, foco=(0, fy, -.2)), fov=30, amb=ESTUDIO_LISO, vineta=.2)

def tira(e, clip, salida, n=10, vista=(-1.25, .10, 9.5, 1.55), tramo=None):
    from PIL import Image, ImageDraw
    st = Estudio(480, 360, ss=1, R=1024); T = e.duracion(clip); t0, t1 = tramo or (0, T); o = Image.new('RGB', (2400, 360*math.ceil(n/5)))
    for k in range(n):
        t = t0 + (t1 - t0)*k/(n - 1 if tramo else n); im = Image.fromarray(dibuja(e, st, clip, t, *vista)); ImageDraw.Draw(im).text((6, 6), f'{clip} {t:.2f}', fill=(255, 255, 255)); o.paste(im, ((k % 5)*480, (k//5)*360))
    o.save(salida, quality=88); print(salida)


if __name__ == '__main__':
    a = sys.argv[1:]; e = Escena(a[0]); q = a[1] if len(a) > 1 else ''
    if q == 'piso':
        V = nubes(e)
        for t in map(float, a[3].split(',')): print(t, bajos(e, V, a[2], t)[:8])
    elif q == 'saltos': print(os.path.basename(a[0])); saltos(e, float(a[2]) if len(a) > 2 else 60.0)
    elif q == 'tira':
        x = list(map(float, a[4:])); tira(e, a[2], a[3], int(x[0]) if x else 10, tuple(x[1:5]) if len(x) >= 5 else (-1.25, .10, 9.5, 1.55), tuple(x[5:7]) if len(x) >= 7 else None)
    elif q == 'cerca':
        from PIL import Image
        c, *x = a[2].split(':'); Image.fromarray(dibuja(e, Estudio(1280, 960), c, *map(float, x))).save(a[3], quality=92); print(a[3])
    else:
        print(os.path.basename(a[0]), f'({len(e.nodos)} piezas, {len(e.anims)} clips)'); sys.exit(1 if clips(e) + reves(e) else 0)
