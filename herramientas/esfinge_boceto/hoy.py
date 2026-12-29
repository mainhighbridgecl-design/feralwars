"""Los dos modelos de vóxeles que el juego usa hoy, con sus ojos y su boca, para ponerlos al lado."""
import numpy as np, foto as F, os
R = os.path.dirname(F.HERR) + '/arte3d/'
for s, n in (('gato_esfinge', 'hoy_el'), ('gato_esfinge_hembra', 'hoy_ella')):
    L = [F.de_glb(R + f'personajes/{s}/quieto.glb')] + [F.de_glb(R + f'caras/{s}/{q}.glb') for q in ('vestida_ojos_0', 'vestida_boca_0') if os.path.exists(R + f'caras/{s}/{q}.glb')]; a = [np.concatenate(q) for q in zip(*L)]; a[1] = (np.clip(a[1], 0, 1)**2.2).astype(np.float32); np.savez(F.TMP + f'/M/{n}.npz', *a); print(n, len(a[0]), a[0][..., 1].min(), a[0][..., 1].max(), len(L))
