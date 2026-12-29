"""Las tres sombras del gato negro (Danza de cuchillas y Mil sombras): el modelo ya animado, congelado en una postura y rebajado a unas mil caras.

    ESF_DATOS=<datos horneados> python3 herramientas/negro_siluetas.py       # escribe negro_siluetas.npz
"""
import os, sys, pickle
import numpy as np, meshoptimizer as MO
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A + '/negro_pelicula', A]
import estudio as ES
POSES = dict(A=('Doble_punalada', .20), B=('Tormenta_de_acero', .20), C=('Guardia', 0.0))
def red(F_, h, o):
    """La superficie F_ = 0 de una grilla (surface nets)."""
    s = F_ > 0; n = np.array(F_.shape); c = np.zeros(n - 1, int)
    for i in range(8): d = (i & 1, i >> 1 & 1, i >> 2 & 1); c += s[tuple(slice(d[k], n[k] - 1 + d[k]) for k in range(3))]
    act = (c > 0) & (c < 8); ix = -np.ones(n - 1, int); ix[act] = np.arange(act.sum()); q = np.argwhere(act); P = np.zeros((len(q), 3)); W = np.zeros(len(q))
    for a in range(3):
        for u in (0, 1):
            for v in (0, 1): e = [0, 0, 0]; e[(a + 1) % 3], e[(a + 2) % 3] = u, v; p0 = q + e; p1 = p0.copy(); p1[:, a] += 1; f0, f1 = F_[tuple(p0.T)], F_[tuple(p1.T)]; k = (f0 > 0) != (f1 > 0); t = np.where(k, f0/np.where(k, f0 - f1, 1), 0); P += (p0 + t[:, None]*np.eye(3)[a])*k[:, None]; W += k
    P = P/W[:, None]*h + o; I = []
    for a in range(3):
        b, c_ = (a + 1) % 3, (a + 2) % 3; p0 = np.argwhere(np.diff(s.astype(int), axis=a) != 0); p0 = p0[(p0[:, b] > 0) & (p0[:, c_] > 0) & (p0[:, b] < n[b] - 1) & (p0[:, c_] < n[c_] - 1)]; g = lambda u, v: ix[tuple((p0 - np.eye(3, dtype=int)[b]*u - np.eye(3, dtype=int)[c_]*v).T)]; Q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); fl = s[tuple(p0.T)]; Q = np.where(fl[:, None], Q, Q[:, ::-1]); I += [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]
    return P, np.concatenate(I)
def rebaja(T, meta, h=.024):
    """Todo se funde en una sola piel y después se rebaja: queda una mancha con forma de gato y no un montón de piezas."""
    import scipy.ndimage as ND; o = T.reshape(-1, 3).min(0) - 8*h; n = np.ceil((T.reshape(-1, 3).max(0) + 8*h - o)/h).astype(int); G = np.zeros(n, bool); k = 7; uv = np.array([(i/k, j/k) for i in range(k + 1) for j in range(k + 1 - i)])
    for u, v in uv: p = np.floor((T[:, 0]*(1 - u - v) + T[:, 1]*u + T[:, 2]*v - o)/h).astype(int); G[tuple(p.T)] = True
    G = ND.binary_fill_holes(ND.binary_closing(G, iterations=2)); P, I = red(ND.gaussian_filter(G.astype(np.float32), .75) - .42, h, o + h/2); u = np.ascontiguousarray(P.astype(np.float32)); I = np.ascontiguousarray(I.ravel().astype(np.uint32)); D = np.zeros_like(I); n = MO.simplify(D, I, u, target_index_count=meta*3, target_error=.06); return u[D[:n].reshape(-1, 3)]
if __name__ == '__main__':
    a = ES.actor('el'); R = {}
    for k, (c, t) in POSES.items():
        p = a.pose(c, t); T, C, E, M = a.tris(p, 'superior', giro=-(p.get('_', 0) if False else 0)); W, X = a.huesos(p); no = np.array(a.hu)[np.load(ES.DATOS + '/piel_el.npz')['PZ']] if False else None
        g = np.degrees(np.arctan2(W[a.ix['Cabeza']][0, 2], W[a.ix['Cabeza']][2, 2])) if k == 'B' else 0.0; T, C, E, M = a.tris(p, 'superior', giro=-g); y = T.reshape(-1, 3)[:, 1].max(); L = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); R['T' + k] = rebaja(T[L > 1e-6], 1500).astype(np.float32); O = []
        for l in 'DI': o = a.en('Ojo' + l); f = a.Rg @ (W[a.ix['Cabeza']] @ np.array([0, 0, 1.0])); f = f/np.linalg.norm(f); O.append((o + f*.05, f))
        R['O' + k] = np.array(O, np.float32); print(k, len(R['T' + k]), 'caras, alto', round(float(y), 2))
    np.savez_compressed(A + '/negro_siluetas.npz', **R)
