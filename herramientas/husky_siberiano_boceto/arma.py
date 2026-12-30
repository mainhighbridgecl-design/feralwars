"""arma.py luz pose…: arma cada pose del Husky y la deja lista para fotografiar (en paralelo). hoy = el de vóxeles; el_ = el Golden macho; gato = el Maine Coon del juego."""
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import foto as F
F.TMP = os.path.join(os.path.dirname(F.TMP), 'husky'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
def uno(p, luz):
    r = F.TMP + f'/M/{p}.npz'; t = time.time()
    if p == 'hoy':
        A = F.HERR + '/../arte3d/'; b = 'perro_husky_siberiano'; P = [F.de_glb(A + f'personajes/{b}/quieto.glb')] + [F.de_glb(A + f'caras/{b}/{n}.glb') for n in ('vestida_ojos_0',)]; q = [np.concatenate([x[i] for x in P]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(r, *q); return
    if p == 'gato': import vecino; np.savez(r, *vecino.con_ojos()); return
    if p[:3] == 'el_': import golden_retriever as G; F.guarda(G.construir(p[3:], luz), r); return
    import husky_siberiano as H; m = H.construir(p, luz); F.guarda(m, r); print(p, len(F.abre(r)[0]), round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: [f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]]
