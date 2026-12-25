"""Saca del .glb ya horneado por dónde pasa la punta que pega y le calza un círculo: así la medialuna de cada golpe va justo por donde fue el arma.

python3 herramientas/armadillo_arcos.py modelo.glb      escribe armadillo_arcos.json (después hay que volver a hornear esos clips)
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from estudio import Escena
import blando
PEDIDOS = dict(Colazo=('Maza', (0, .10, -.136), .98, 1.42), Molinete=('Lanza', (0, 1.96, 0), 1.34, 1.70), Molinete_b=('Lanza', (0, 1.96, 0), 1.80, 2.14), Molinete_c=('Lanza', (0, 1.96, 0), 2.25, 2.60))
def calza(P):
    c0 = P.mean(0); n = np.linalg.svd(P - c0)[2][2]; a = np.linalg.svd(P - c0)[2][0]; b = np.cross(n, a); x, y = (P - c0) @ a, (P - c0) @ b; A = np.stack([2*x, 2*y, np.ones(len(x))], 1); s = np.linalg.lstsq(A, x*x + y*y, rcond=None)[0]; r = float(np.sqrt(s[2] + s[0]**2 + s[1]**2)); return c0 + a*s[0] + b*s[1], n, r
def saca(ruta):
    e = Escena(ruta); ix = {q['name']: k for k, q in enumerate(e.nodos)}; o = {}
    for k, (nodo, q, t0, t1) in PEDIDOS.items():
        clip = k.split('_')[0]
        if clip not in e.anims: continue
        T = np.arange(t0, t1 + 1e-6, 1/60); P = np.array([(M := e.pose(clip, float(t))[ix[nodo]])[:3, :3] @ np.asarray(q, float) + M[:3, 3] for t in T]); v = np.linalg.norm(np.diff(P, axis=0), axis=1)*60; m = v > .22*v.max(); i0, i1 = np.argmax(m), len(m) - np.argmax(m[::-1]); T, P = T[i0:i1 + 1], P[i0:i1 + 1]
        c, n, r = calza(P); d0 = P[0] - c; d0 -= n*np.dot(d0, n); d0 /= np.linalg.norm(d0); an = np.unwrap([np.arctan2(np.dot(np.cross(d0, p - c), n), np.dot(d0, p - c)) for p in P])
        if an[-1] < 0: n, an = -n, -an
        o[k] = [[round(float(x), 4) for x in c], [round(float(x), 4) for x in n], round(r, 4), [[round(float(t), 3), round(float(np.degrees(x)), 1)] for t, x in zip(T, an)], [round(float(x), 4) for x in d0]]; print(k, 'radio', round(r, 2), 'barrido', round(float(np.degrees(an[-1])), 1), 'centro', np.round(c, 2), 'eje', np.round(n, 2), 'segundos', round(float(T[0]), 2), round(float(T[-1]), 2))
    json.dump(o, open(os.path.join(AQUI, 'armadillo_arcos.json'), 'w')); return o
if __name__ == '__main__': saca(sys.argv[1])
