"""arma.py luz pose…: arma cada pose y la guarda lista para fotografiar (quieta-arma = quieta sin el mandoble; macho_quieto y hoy salen del macho y del modelo de vóxeles)."""
import sys, time, numpy as np
import foto as F, maine_coon_hembra as G
for p in sys.argv[2:]:
    if p == 'macho_quieto': import maine_coon as E; F.guarda(E.construir('quieto', int(sys.argv[1])), F.TMP + '/M/macho_quieto.npz'); continue
    if p == 'hoy':
        A = F.HERR + '/../arte3d/'; P = [F.de_glb(A + 'personajes/gato_maine_coon_hembra/quieto.glb')] + [F.de_glb(A + f'caras/gato_maine_coon_hembra/{n}.glb') for n in ('vestida_ojos_0', 'vestida_boca_0')]; q = [np.concatenate([x[i] for x in P]) for i in range(4)]; q[1] = q[1]**1.9; np.savez(F.TMP + '/M/hoy.npz', *q); continue
    t = time.time(); s = tuple(p.split('-')[1:]); m = G.construir(p.split('-')[0], int(sys.argv[1]), s); F.guarda(m, F.TMP + f"/M/{p}.npz"); print(p, len(F.abre(F.TMP + f"/M/{p}.npz")[0]), round(time.time() - t, 1))
