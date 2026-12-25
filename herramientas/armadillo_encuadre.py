"""¿Se corta algún letrero, número o cabeza en el borde del cuadro? Proyecta las piezas con la cámara de cada escena, sin dibujar nada (dos segundos por video).

python3 herramientas/armadillo_encuadre.py ataques|vida [Pieza,Pieza...]
"""
import sys
import numpy as np
from armadillo_video import *
PIDE = ('FxClanc', 'FxClang', 'FxPaf', 'FxPum', 'FxZas', 'FxBonc', 'FxFiu', 'FxCarga', 'FxPerdon', 'FxHonor', 'FxNic', 'FxExclama', 'FxPregunta', 'Cabeza', 'Yelmo', 'MiCabeza')
def mira(video, pide=PIDE):
    A = Escena(GLB); G = guiones()[video]; V = {}
    import armadillo; m_ = armadillo.construir(con_clips=False).piezas
    for i, q in enumerate(A.nodos):
        n = q.get('name')
        if n in pide: V[n] = (i, np.concatenate([np.asarray(f[0], float) for f in m_[n]['caras']]) - m_[n]['pivote'])
    for k, e in enumerate(G):
        r = Rodaje.__new__(Rodaje); r.e, r.i = e, k; r.vel, r.z0 = e.get('vel', 0), e.get('z0', 0.0); r.ini = [q[0][0] for q in e['tomas']]; D = A.duracion(e['clip']); loop = e['clip'].endswith('_loop'); malo = {}
        for t in np.arange(0, e['dur'], 1/15):
            c, _ = r.cam(t); pos, ri, u, fw = camara(**c); th = math.tan(math.radians(FOV/2)); tc = t % D if loop else min(D, t); M = A.pose(e['clip'], tc); av = r.z0 + r.vel*t if r.vel else 0
            for n, (i, x) in V.items():
                m = M[i]
                if x is None or np.linalg.norm(m[:3, 0]) < .15: continue
                p = x @ m[:3, :3].T + m[:3, 3] + np.array([0, ALTO, av]) - pos; z = p @ fw; X, Y_ = p @ ri/(z*th*W/H), p @ u/(z*th); f = max(X.max() - 1, -1 - X.min(), Y_.max() - 1, -1 - Y_.min())
                if f > .02: malo.setdefault(n, []).append((round(float(t), 2), round(float(f)/2, 2)))
        if malo: print(f'{k:2d} {e["clip"]:16s}', '  '.join(f'{n} {q[0][0]}–{q[-1][0]} (sale {max(b for _, b in q)*100:.0f} %)' for n, q in malo.items()))
if __name__ == '__main__': mira(sys.argv[1], tuple(sys.argv[2].split(',')) if len(sys.argv) > 2 else PIDE)
