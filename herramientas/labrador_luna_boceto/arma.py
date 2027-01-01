"""arma.py luz pose…: arma cada pose del Labrador nuevo y la deja lista para fotografiar (en paralelo). ant_hoy = el Labrador que está en el juego; el_ = el Golden macho; hu_ = el Husky siberiano."""
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import foto as F
F.TMP = os.path.join(os.path.dirname(F.TMP), 'labrador'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
def uno(p, luz):
    r = F.TMP + f'/M/{p}.npz'; t = time.time()
    if p == 'ant_hoy': sys.path.insert(0, os.path.join(HERR, 'golden_retriever_boceto')); import gato as K; np.savez(r, *K.para_foto(os.path.join(HERR, '..', 'arte3d', 'vivos', 'perro_labrador', 'modelo.glb'))); return
    if p[:3] == 'el_': import golden_retriever as G; F.guarda(G.construir(p[3:], luz), r); return
    if p[:3] == 'hu_': import husky_siberiano as H; F.guarda(H.construir(p[3:], luz), r); return
    import labrador_luna as L; m = L.construir(p, luz); F.guarda(m, r); print(p, len(F.abre(r)[0]), round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    import prismas; prismas._lib(); F._lib()                                                                              # las dos ayudas en C, compiladas antes de repartir
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: [f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]]
