"""Lo que comparten los guiones del boceto de la Angora: la gata armada (una vez, guardada en /tmp), vestirla, ponerla en una postura y sacar la foto (foto.py, el de la Maine Coon hembra).

    A = actor('mago')            vestida de esa clase; actor(None), sin nada puesto
    t = A.pose(p)                sus triángulos en esa postura (p sale de poses.py), listos para F.foto
"""
import os, sys, tempfile, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import cloudpickle, foto as F
import angora_hembra as H; G = H.G
TMP = os.path.join(tempfile.gettempdir(), 'angora_hembra_boceto'); os.makedirs(TMP, exist_ok=True); BASE = os.path.join(TMP, 'gata.pkl')
EST = ('GOLA', 'TELAS', 'CADENAS', 'EJES_MANO', 'EJE_OJO', 'EJE_COM', 'NUEVO'); _M = {}
def gata():
    """El modelo armado, en sus medidas de modelar. Se rehace cuando cambia angora_hembra.py o su ropa."""
    if 'm' in _M: return _M['m']
    fresco = max(os.path.getmtime(os.path.join(HERR, f)) for f in ('angora_hembra.py', 'angora_hembra_ropa.py', 'angora_vivo.py', 'angora_porte.py'))
    if not os.path.exists(BASE) or os.path.getmtime(BASE) < fresco:
        t = time.time(); import angora_hembra_ropa as RO; m = G.Modelo(H.A.NOMBRE, 5); G.materiales_vivos(m); RO.materiales(m); H.armar(m); G.luz(m, 60); cloudpickle.dump((m, {n: dict(getattr(G, n)) for n in EST}), open(BASE + '.x', 'wb')); os.replace(BASE + '.x', BASE); print('armada %.0f s' % (time.time() - t), flush=True)
    m, est = cloudpickle.load(open(BASE, 'rb'))
    for n in EST: d = getattr(G, n); d.clear(); d.update(est[n])
    G.JUNTAS[:] = G.NUEVO['juntas']; _M['m'] = m; return m
def reposo_ropa(clase, ropa='superior', sin=()): return G.se_ven({r: ropa for r in G.RANURAS if r not in sin} if clase else {}, clase or 'clerigo')
class Actor:
    def __init__(s, clase, ropa='superior', sin=()):
        m = s.m = gata(); s.clase = clase; va = reposo_ropa(clase, ropa, sin); s.P = {n: np.asarray(q['pivote'], float) for n, q in m.piezas.items()}; s.pa = {n: q['padre'] for n, q in m.piezas.items()}; s.L = []
        for n in m.orden:
            T, Co, Em, Me = [], [], [], []
            for p, nor, c, mt in m.piezas[n]['caras']:
                if G.ranura_de(mt) not in va: continue
                q = m.mats[mt]; e = np.array(q['emis'], float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); c = np.asarray(c)[:3]*np.array(q['base'])[:3]
                for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1])); Co.append(c); Em.append(e); Me.append(1.0 if q['met'] >= .3 else 0.0)
            if not T: continue
            T = np.array(T, float); w = None
            if n in m.blandas: B, w = m.blandas[n](T.reshape(-1, 3)); w = (list(B), np.asarray(w, float)/np.maximum(1e-9, np.asarray(w, float).sum(1, keepdims=True)))
            s.L.append((n, T.reshape(-1, 3), np.array(Co, np.float32), np.array(Em, np.float32), np.array(Me, np.float32), w))
    def mundo(s, o):
        W, X = {}, {}
        for n in s.m.orden:
            q = o.get(n, {}); a = s.pa[n]; e = q.get('s', s.m.piezas[n]['escala']); R = np.asarray(q.get('r', np.eye(3)), float)*np.asarray(e, float); d = s.P[n] - (s.P[a] if a else 0) + np.asarray(q.get('t', (0, 0, 0)), float)
            if a: W[n], X[n] = W[a] @ R, X[a] + W[a] @ d
            else: W[n], X[n] = R, d
        return W, X
    def pose(s, o, sin=()):
        W, X = s.mundo(o); T, C_, E_, M_ = [], [], [], []
        for n, P, c, e, me, w in s.L:
            if n in sin or (np.abs(W[n]).max() < .02 and w is None): continue
            if w is None: Q = X[n] + (P - s.P[n]) @ W[n].T
            else: Q = sum(w[1][:, [k]]*(X[b] + (P - s.P[b]) @ W[b].T) for k, b in enumerate(w[0]))
            T.append(Q.reshape(-1, 3, 3)); C_.append(c); E_.append(e); M_.append(me)
        return tuple(np.concatenate(q).astype(np.float32) for q in (T, C_, E_, M_))
