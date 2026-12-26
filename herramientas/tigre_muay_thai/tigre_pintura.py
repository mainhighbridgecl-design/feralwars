"""Pintar sobre las caras sin perder el facetado: se parten en triángulos coplanares donde pasa el pincel y se corta el borde del trazo.

Trazo(P, w, col, mat): línea de puntos sobre la piel con medio ancho w en cada uno. pinta(T, base, trazos) -> [(triángulos, color, material)...]"""
import numpy as np
class Trazo:
    def __init__(s, P, w, nombre='', N=None):
        s.P = np.asarray(P, float); s.w = np.asarray(w, float)*np.ones(len(s.P)); s.nombre = nombre; s.N = None if N is None else np.asarray(N, float); s.c = (s.P.min(0) + s.P.max(0))/2; s.r = float(np.linalg.norm(s.P - s.c, axis=1).max() + s.w.max())
    def g(s, Q):
        """> 0 adentro del trazo."""
        Q = np.asarray(Q, float)[..., :3]; A, B = s.P[:-1], s.P[1:]; BA = B - A; L2 = np.maximum(1e-12, (BA*BA).sum(1)); out = np.full(len(Q), -9.0)
        for i in range(0, len(Q), 6000):
            q = Q[i:i + 6000]; h = np.clip(np.einsum('nkj,kj->nk', q[:, None] - A[None], BA)/L2, 0, 1); d = np.linalg.norm(q[:, None] - A[None] - h[..., None]*BA[None], axis=2); out[i:i + 6000] = (s.w[:-1] + (s.w[1:] - s.w[:-1])*h - d).max(1)
        return out
def parte(T, tr, h):
    """Divide (sin cambiarles el plano) los triángulos que toca el trazo hasta que el lado mida menos que h."""
    D_ = T.shape[2]; lejos, cerca = [], [T]
    fin = []
    for _ in range(9):
        T = np.concatenate(cerca) if cerca else np.zeros((0, 3, D_))
        if not len(T): break
        G3 = T[..., :3]; c = G3.mean(1); r = np.linalg.norm(G3 - c[:, None], axis=2).max(1); e = np.linalg.norm(np.roll(G3, -1, 1) - G3, axis=2); mx = e.max(1); toca = tr.g(c) > -r*1.02
        lejos.append(T[~toca]); T, mx, e = T[toca], mx[toca], e[toca]; ya = mx <= h; fin.append(T[ya]); T, e = T[~ya], e[~ya]
        if not len(T): break
        k = e.argmax(1); i = np.arange(len(T)); a, b, d = T[i, k], T[i, (k + 1) % 3], T[i, (k + 2) % 3]; m = (a + b)/2; cerca = [np.stack([a, m, d], 1), np.stack([m, b, d], 1)]
    else: fin += cerca
    j = lambda L: np.concatenate(L) if L else np.zeros((0, 3, D_)); return j(lejos), j(fin)
def corta(T, G):
    """T (n,3,3), G (n,3) -> (adentro, afuera), cortando por donde G cambia de signo."""
    p = G > 0; n = p.sum(1); si, no = [T[n == 3]], [T[n == 0]]
    for cant in (1, 2):
        t, g = T[n == cant], G[n == cant]
        if not len(t): continue
        k = (g > 0).argmax(1) if cant == 1 else (g <= 0).argmax(1); i = np.arange(len(t)); a, b, c = (t[i, (k + j) % 3] for j in range(3)); va, vb, vc = (g[i, (k + j) % 3] for j in range(3)); ab = a + (b - a)*(va/(va - vb))[:, None]; ac = a + (c - a)*(va/(va - vc))[:, None]
        x, y = np.stack([a, ab, ac], 1), np.concatenate([np.stack([ab, b, c], 1), np.stack([ab, c, ac], 1)]); (si if cant == 1 else no).append(x); (no if cant == 1 else si).append(y)
    return np.concatenate(si), np.concatenate(no)
def pinta(T, trazos, h=.012):
    """-> (lo que quedó sin pintar, [triángulos de cada trazo])"""
    out = []
    for tr in trazos:
        G3 = T[..., :3]; cerca = np.linalg.norm(G3.mean(1) - tr.c, axis=1) < tr.r + np.linalg.norm(G3 - G3.mean(1)[:, None], axis=2).max(1); a, b = parte(T[cerca], tr, h) if cerca.any() else (T[cerca], T[cerca][:0])
        si, no = corta(b, tr.g(b.reshape(-1, b.shape[2])).reshape(-1, 3)) if len(b) else (b, b); out.append(si); T = np.concatenate([T[~cerca], a, no])
    return T, out
