"""Escribe el modelo de Ocho para el juego: python3 ocho_juego.py -> arte3d/monstruos/tigre_muay_thai/modelo.glb"""
import os, sys, time, json
from ocho_vida import *
RAIZ = os.environ.get('JUEGO', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); RUTA = f'{RAIZ}/arte3d/monstruos/tigre_muay_thai/modelo.glb'
def lejana(ks, pr, gr, n):
    """La misma figura con menos mechones y más anchos, y recortada hasta n caras."""
    a = O.KS[0], O.PR[0], O.GR[0]; O.KS[0], O.PR[0], O.GR[0] = ks, pr, gr; q = construir(); M = malla(q); O.KS[0], O.PR[0], O.GR[0] = a; k = len(M[4])
    if k > n: M = q._aligerar(*M, n, {i: (2.2 if any(x in nm for x in ('Ojo', 'Pupila', 'Parpado', 'Cabeza', 'Ceja', 'Nariz', 'Mandibula')) else 1.0) for i, nm in enumerate(q.orden)}, 60)
    return M, k
def escribe(fps=30):
    t = time.time(); m = todo(); sin = [n for n in m.orden if n not in m.fx]; O_ = Ocho(m); hornea(m, O_, fps=fps); P = malla(m, sin); E = malla(m, m.fx); (A, na), (B, nb) = lejana(3.7, .085, 1.75, 14000), lejana(6.4, .15, 2.9, 5000)
    print('caras', len(P[4]), 'media', na, '->', len(A[4]), 'baja', nb, '->', len(B[4]), 'efectos', len(E[4]), 'huesos', len(m.orden)); os.makedirs(os.path.dirname(RUTA), exist_ok=True)
    print(m.escribir_juego(RUTA, sueltas=m.fx, mallas=[('Piel', *P), ('PielMedia', *A), ('PielBaja', *B), ('PielEfectos', *E)], ralear=(.004, .0004, .004)), round(os.path.getsize(RUTA)/1e6, 1), 'MB', round(time.time() - t), 's'); return m, A, B
if __name__ == '__main__':
    m, A, B = escribe()
    from vista import *
    I = [Vista(m, [q]).foto({}, 380, 460, giro=-25, dist=5.2) for q in (A, B)]; cv2.imwrite('/tmp/h.jpg', np.hstack(I), [1, 90])
