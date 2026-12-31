"""Ocho con todas sus animaciones: hornea la vida (tigre_clips.py) y los ataques (tigre_ataques.py) y escribe el .glb.

    python3 herramientas/tigre_vivo.py [salida.glb] [--solo=Clip,Clip] [--sin-luz]

Cada acción arranca con lo que cuelga como lo deja el bucle del que sale (se simula antes) y termina calzando con el segundo 0 del bucle al que vuelve.
"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
from tigre_actor import *
import tigre as C
FPS = 30; CALCE = 9          # cuadros por segundo y en cuántos se junta el final con el bucle al que vuelve
ENTRA = 6; YA = dict(Impacto=3, Impacto_fuerte=3, La_octava=3, Muerte=3)          # en cuántos cuadros sale del bucle anterior; si le están pegando, casi de golpe
def todos():
    import tigre_clips as V_; L = list(V_.CLIPS)
    for n in ('tigre_ataques', 'desafio_clips'):
        try: M = __import__(n)
        except ImportError as e:
            if e.name != n: raise
            continue
        L += M.CLIPS if n == 'tigre_ataques' else M.CLIPS_OCHO
    return L
def _entre(a, b, w):
    o = dict(a)
    for n in a:
        if n in b and not n.startswith('Fx'): x, y = a[n], b[n]; o[n] = dict(r=mezcla_giro(np.asarray(x['r'], float), np.asarray(y['r'], float), w), t=np.asarray(x['t'], float)*(1 - w) + np.asarray(y['t'], float)*w, s=np.asarray(x['s'], float)*(1 - w) + np.asarray(y['s'], float)*w)
    return o
def hornear(m, nombres=None):
    """{clip: [un cuadro cada 1/30 s]}. Los bucles primero, porque los demás calzan con ellos."""
    a = Actor(m); r = Resortes(a); L = todos(); DE = {n: (d, f) for n, d, f in L}; Q = {}
    def bucle(n):
        if n in Q: return Q[n]
        d, f = DE[n]; N = int(round(d*FPS)); r.reinicia(); pre = max(2*N, 45); [r.paso(f(((i - pre) % N)/FPS), 0, 1/FPS) for i in range(pre)]; Q[n] = [r.paso(f((i % N)/FPS), i/FPS, 1/FPS) for i in range(N + 1)]; Q[n][-1] = Q[n][0]; return Q[n]
    pedir = [n for n, _, _ in L if nombres is None or n in nombres]
    for n in pedir:
        d, f = DE[n]
        if n.endswith('_loop'): bucle(n); continue
        N = int(round(d*FPS)); r.reinicia()
        if f.previo: dp, fp = DE[f.previo]; Np = int(round(dp*FPS)); [r.paso(fp(((i - 48) % Np)/FPS), 0, 1/FPS) for i in range(48)]
        q = [r.paso(f(i/FPS), i/FPS, 1/FPS) for i in range(N + 1)]
        if f.previo:          # que no cambie de cara ni de brazos de un cuadro al otro
            B0 = bucle(f.previo)[0]; e = YA.get(n, ENTRA)
            for i in range(e): q[i].update({k: v for k, v in _entre(B0, q[i], suave(i/e)).items() if not k.startswith('Fx')})
        vuelve = f.vuelve or ('Derrotado_loop' if n == 'Muerte' else None)
        if vuelve:
            B_ = bucle(vuelve); Nb = len(B_) - 1
            for i in range(CALCE + 1): k = N - CALCE + i; w = suave(i/CALCE); q[k] = _entre(q[k], B_[(k - N) % Nb], w)
        Q[n] = q
    return {n: Q[n] for n in Q}
def quietos(q):
    """Un efecto escondido espera, chiquito, donde va a aparecer (y se queda donde se fue). Sin esto el juego lo dibuja viajando desde el piso durante un cuadro."""
    N = sorted({n for c in q for n in c if n.startswith('Fx')}); q = [dict(c) for c in q]; ch = np.ones(3)*.002
    for n in N:
        hay = [n in c for c in q]
        for i in range(len(q)):
            if hay[i]: continue
            j = i + 1 if i + 1 < len(q) and hay[i + 1] else i - 1 if i and hay[i - 1] else None
            if j is not None: q[i][n] = dict(r=q[j][n]['r'], t=q[j][n]['t'], s=ch)
    return q
def poner(m, Q):
    m.clips.clear(); Q = {n: quietos(q) for n, q in Q.items()}
    for n, q in Q.items(): m.clip(n, (len(q) - 1)/FPS, lambda t, q=q: q[min(len(q) - 1, int(round(t*FPS)))], FPS)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; solo = next((q[7:].split(',') for q in sys.argv if q.startswith('--solo=')), None); m = C.construir('--sin-luz' not in sys.argv); poner(m, hornear(m, solo)); print(C.guardar(m, a[0] if a else C.SALIDA), len(m.orden), 'piezas', len(m.clips), 'animaciones', round(sum(q[1] for q in m.clips), 1), 's')
