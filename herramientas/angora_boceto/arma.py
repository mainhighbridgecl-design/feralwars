"""arma.py luz pose...: arma cada postura y la guarda lista para fotografiar. hoy, hoy_mago, hoy_arquero = los de vóxeles. El Maine Coon del juego (gato_vestido) lo arma mastin_tibetano_boceto/arma.py."""
import sys, time, os, numpy as np
import comun as C; F = C.F
def uno(p, luz):
    t = time.time()
    if p.startswith('hoy'):
        A = C.HERR + '/../arte3d/'; cl = p[4:]; P = [F.de_glb(A + (f'clases/gato_angora__{cl}' if cl else 'personajes/gato_angora') + '/quieto.glb')] + [F.de_glb(A + f'caras/gato_angora/{n}.glb') for n in ('vestida_ojos_0', 'vestida_boca_0')]; q = [np.concatenate([x[i] for x in P]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(C.M(p), *q); return
    import angora as G
    m = G.construir(p.split('-')[0], luz, tuple(p.split('-')[1:])); F.guarda(m, C.M(p)); N = [n for n in m.orden if m.piezas[n]['caras']]; np.savez(C.M(p + '_piezas'), n=np.array(N), c=np.array([sum(len(f[0]) - 2 for f in m.piezas[n]['caras']) for n in N])); print(p, len(F.abre(C.M(p))[0]), round(time.time() - t, 1), flush=True)
TODAS = 'solo clerigo mago arquero renace elementos dispara secreto c_sereno c_contento c_curioso c_pluma c_enojo renace_poster elementos_poster dispara_poster gatito hoy hoy_mago hoy_arquero'.split()
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    if 'todas' in sys.argv: sys.argv[2:] = TODAS
    with ProcessPoolExecutor(2) as ex: [f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]]
