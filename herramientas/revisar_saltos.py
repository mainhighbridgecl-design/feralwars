"""Busca en un .glb lo que a 6 fotos por segundo no se ve: piezas que cambian de lugar de un cuadro al otro (y en los de al lado casi no se mueven), y efectos que
quedan a la vista cuando la acción ya terminó. Sirve con modelos por piezas y con modelos de esqueleto.

Un salto justo en el cuadro de un golpe es lo normal (el latigazo de la cabeza al recibirlo); en cualquier otro momento es un error: casi siempre un lugar que se
repite en una cadena(), una postura que no dice un valor que la otra sí, o un «if t < algo» en vez de pasar de a poco.

Uso: python3 herramientas/revisar_saltos.py <modelo.glb> [Clip ...] [--desde 0.028] [--sin Fx,Halo]
"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from estudio import Escena
try: import blando          # enseña a Escena a leer esqueletos
except ImportError: pass

def revisar(ruta, clips=(), desde=.028, sin=('Fx',), fps=30):
    """{acción: [(metros, pieza, segundo)]} de los saltos, y {acción: [efectos a la vista al terminar]}."""
    e = Escena(ruta); nom = [q.get('name') or '' for q in e.nodos]; ve_ = [i for i, n in enumerate(nom) if n and not n.startswith(tuple(sin))]; fx = [i for i, n in enumerate(nom) if n.startswith('Fx')]; S, F = {}, {}
    for c in clips or sorted(e.anims, key=str):
        k = max(2, int(round(e.duracion(c)*fps))); M = [e.pose(c, min(e.duracion(c), i/fps)) for i in range(k + 1)]; P = np.stack([[m[i][:3, 3] for i in ve_] for m in M]); T = np.stack([[np.linalg.norm(m[i][:3, 0]) for i in ve_] for m in M])
        v = np.linalg.norm(np.diff(P, axis=0), axis=2)*((T[1:] > .05) & (T[:-1] > .05)); z = np.zeros((1, v.shape[1])); al = np.maximum(np.concatenate([z, v[:-1]]), np.concatenate([v[1:], z])); a, b = np.where((v > desde) & (v > 3.2*np.maximum(al, .004)))
        S[c] = sorted(((round(float(v[i, j]), 3), nom[ve_[j]], round((i + 1)/fps, 2)) for i, j in zip(a, b)), reverse=True)
        F[c] = [] if c.endswith('_loop') else [nom[i] for i in fx if np.linalg.norm(M[-1][i][:3, 0]) > .02]
    return S, F

if __name__ == '__main__':
    A = sys.argv[1:]; q = lambda n, d: A[A.index(n) + 1] if n in A else d; usa = {A.index(n) + 1 for n in ('--desde', '--sin') if n in A}; L = [a for i, a in enumerate(A) if not a.startswith('--') and i not in usa]
    S, F = revisar(L[0], L[1:], float(q('--desde', .028)), tuple(q('--sin', 'Fx').split(',')))
    for c in S:
        if S[c] or F[c]: print(f'{c:22s}', f'{len(S[c]):3d} saltos:', ' '.join(f'{n}@{t:.2f} {d*100:.0f}cm' for d, n, t in S[c][:4]), ('· AL TERMINAR QUEDAN ' + ', '.join(F[c][:6])) if F[c] else '')
    print('acciones revisadas:', len(S))
