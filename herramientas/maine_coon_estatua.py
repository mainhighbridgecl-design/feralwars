"""El Maine Coon del juego congelado en una pose, con todo el detalle del modelo (sin aligerar) y la ropa que uno quiera. Para pósters y láminas en alta.

    python3 herramientas/maine_coon_estatua.py /tmp/gato.pkl carpeta frente=Idle:1.0:arma espalda=Correr:.2:arma vestido=Idle:1:armadura,pantalones,zapatos,casco,arma

Cada pedido es nombre=Clip:segundo[:lo que lleva puesto]. Arma el modelo de nuevo (20 s) y solo toma las posturas del horneado, así se ve lo último que se cambió.
"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, choques as K, maine_coon_vivo as G
from prismas import Modelo, uni


def estatua(m, ch, W, X, ruta):
    e = m.escala; o = Modelo('Maine_Coon', 5); o.mats.update(m.mats); o.pieza('Todo', (0, 0, 0)); sal = o.piezas['Todo']['caras']
    for n in m.orden:
        C = ch.caras[n]
        if not C or abs(np.linalg.det(W[n])) < .03: continue                                                            # lo escondido (ojos cerrados de contento, notas, zetas) solo si esa postura lo muestra
        P = np.concatenate([np.asarray(f[0], float) for f in C])
        if n in m.blandas:
            B, w = m.blandas[n](P/e); w = np.asarray(w, float); Q = np.zeros_like(P)
            for k, b in enumerate(B):
                q = w[:, k] > 1e-4
                if q.any(): Q[q] += w[q, k:k + 1]*((P[q] - ch.pv[b]) @ W[b].T + X[b])
            Q /= np.maximum(1e-9, w.sum(1, keepdims=True))
        else: Q = (P - ch.pv[n]) @ W[n].T + X[n]
        Q /= e; i = 0
        for f in C:
            p = Q[i:i + len(f[0])]; i += len(f[0]); c = np.cross(p[1] - p[0], p[2] - p[0]); L = np.linalg.norm(c)
            sal.append([p, c/L if L > 1e-12 else uni(W.get(n, np.eye(3)) @ np.asarray(f[1], float)), f[2], f[3]])
    return o.escribir(ruta)


def taller(horno, rayos=90):
    m = Modelo(G.MC.NOMBRE, 5); G.materiales_vivos(m); G.armar(m); G.luz(m, rayos); m2 = A.cargar(horno, 'maine_coon_vivo'); e = m2.escala
    for n in m.orden: q = m.piezas[n]; m2.piezas[n] = {**q, 'pivote': q['pivote']*e, 'caras': [[np.asarray(f[0], float)*e, *f[1:]] for f in q['caras']]}
    m2.orden = list(m.orden); m2.mats.update(m.mats); m2.blandas = m.blandas; return m2


def puesto(m, lleva):
    """Un Choques con justo esa ropa: ['arma', 'casco', 'armadura_epico'...]."""
    ch = K.Choques(m, ''); va = {''} | set(lleva) | {'sin_' + r for r in G.RANURAS if r not in lleva}; ch.caras = {n: [f for f in q['caras'] if G.ranura_de(f[3]) in va] for n, q in m.piezas.items()}; return ch


if __name__ == '__main__':
    t0 = time.time(); m = taller(sys.argv[1]); C = {c[0].replace('_loop', ''): c for c in m.clips}; os.makedirs(sys.argv[2], exist_ok=True); print('modelo listo, %.0f s' % (time.time() - t0), flush=True)
    for a in sys.argv[3:]:
        nom, q = a.split('='); q = q.split(':'); ch = puesto(m, [r for r in (q[2] if len(q) > 2 else '').split(',') if r]); W, X = ch.mundo(C[q[0]][2](float(q[1]))); print(nom, estatua(m, ch, W, X, os.path.join(sys.argv[2], nom + '.glb')), '%.0f s' % (time.time() - t0), flush=True)
