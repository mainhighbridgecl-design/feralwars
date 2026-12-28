"""arma.py luz pose…: arma cada pose y la guarda lista para fotografiar. quieto-puerta = quieto sin la puerta; hoy = el de vóxeles; gato y gata = los Maine Coon, para comparar."""
import sys, time, numpy as np
import cumbre; F = cumbre.F; import mastin_tibetano as G
def uno(p, luz):
    r = F.TMP + f'/M/{p}.npz'; t = time.time()
    if p == 'hoy':
        A = F.HERR + '/../arte3d/'; P = [F.de_glb(A + 'personajes/perro_mastin_tibetano/quieto.glb')] + [F.de_glb(A + f'caras/perro_mastin_tibetano/{n}.glb') for n in ('vestida_ojos_0', 'vestida_boca_0')]; q = [np.concatenate([x[i] for x in P]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(r, *q); return
    if p == 'gato': import maine_coon as E; F.guarda(E.construir('quieto', luz), r); return
    if p == 'gata': import maine_coon_hembra as E; F.guarda(E.construir('quieta', luz), r); return
    if p == 'dentro':                                                                                                    # la puerta sola, clavada en la nieve, para mirarla por la espalda
        from prismas import Modelo, V
        m = Modelo('Puerta', 5); G.materiales(m); G.puerta(m, V(0, .735, 0), V(0, 0, 1), nieve=1.0); m.hornear_luz(sin_mats=G.LUCES, dirs=luz); F.guarda(m, r); np.savez(F.TMP + '/M/dentro_luz.npz', luz=np.array(m.luz_farol, float)); return
    m = G.construir(p.split('-')[0], luz, tuple(p.split('-')[1:])); F.guarda(m, r); np.savez(F.TMP + f'/M/{p}_luz.npz', luz=np.array(getattr(m.pose, 'luz', None) if getattr(m.pose, 'luz', None) is not None else (m.luz_farol if getattr(m, 'luz_farol', None) is not None else (0, -99, 0)), float)); print(p, len(F.abre(r)[0]), round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: [f.result() for f in [ex.submit(uno, p, int(sys.argv[1])) for p in sys.argv[2:]]]
