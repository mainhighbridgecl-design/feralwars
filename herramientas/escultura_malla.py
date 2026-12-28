"""Piel esculpida de una sola pieza: masas que se funden (elipsoides y conos, cada uno pegado a su hueso) con pliegues de verdad, y una malla pareja encima.

A diferencia de escultura.py, que saca la piel tirando rayos desde un eje, acá la forma puede ser cualquiera (tronco, brazos y cabeza a la vez): se recorre el
espacio en cubitos, se pone un punto en cada cubito que la piel atraviesa, se acomodan los puntos para que las caras queden parejas y se pegan a la piel.

    F = Forma(); F.elip('Torso', (0, 1.2, 0), (.25, .23, .2), k=.05); F.cono('BrazoD', H, C, .10, .07)
    F.pose(E)                                         # E: la postura (esfinge.Pose) o None para el reposo
    F.pliegue([(p, n), ...], ancho, alto, baja)       # un rollo de piel que cae hacia «baja» y termina en un surco
    P, Q, N, cav = F.malla(.0135)                     # puntos, caras de cuatro, normales y cuánto sobresale (+) o se hunde (-) cada punto
"""
import math
import numpy as np
from prismas import uni, mz, suave

class Forma:
    def __init__(s): s.L, s.F, s.C, s.E = [], [], [], None
    def elip(s, h, c, r, k=.05, R=None, g=''): s.L.append(dict(t='e', h=h, c=np.asarray(c, float), r=np.asarray(r, float)*np.ones(3), R=np.eye(3) if R is None else np.asarray(R, float), k=k, g=g or h))
    def cono(s, h, a, b, ra, rb, k=.05, h2=None, g=''): s.L.append(dict(t='c', h=h, h2=h2 or h, a=np.asarray(a, float), b=np.asarray(b, float), ra=ra, rb=rb, k=k, g=g or h))
    def pose(s, E):
        s.E = E; mu = (lambda h, x: x) if E is None else E.mundo; gi = (lambda h: np.eye(3)) if E is None else (lambda h: E.W[h])
        for q in s.L:
            if q['t'] == 'e': q['C'], q['M'] = mu(q['h'], q['c']), gi(q['h']) @ q['R']
            else: q['A'], q['B'] = mu(q['h'], q['a']), mu(q['h2'], q['b'])
        return s
    def _uno(s, q, P):
        if q['t'] == 'e': x = (P - q['C']) @ q['M']; r = q['r']; k0 = np.sqrt(((x/r)**2).sum(-1)); k1 = np.sqrt(((x/(r*r))**2).sum(-1)); return np.where(k1 > 1e-9, k0*(k0 - 1)/np.maximum(k1, 1e-9), -r.min())
        ab = q['B'] - q['A']; t = np.clip(((P - q['A']) @ ab)/float(ab @ ab), 0, 1); return np.sqrt(((P - q['A'] - t[..., None]*ab)**2).sum(-1)) - (q['ra'] + (q['rb'] - q['ra'])*t)
    def base(s, P, cual=False, solo=None):
        P = np.asarray(P, float); d = None; m = None
        for i, q in enumerate(s.L):
            if solo and q['g'] not in solo: continue
            e = s._uno(q, P)
            if d is None: d, m, me = e, np.zeros(e.shape, int), e.copy()
            else:
                if cual: b = e < me; m[b] = i; me = np.minimum(me, e)
                k = q['k']; h = np.maximum(k - np.abs(d - e), 0)/k if k > 0 else 0; d = np.minimum(d, e) - h*h*k*.25
        for c, r, k in s.C: e = r - np.sqrt(((P - c)**2).sum(-1)); h = np.maximum(k - np.abs(d - e), 0)/k; d = np.maximum(d, e) + h*h*k*.25                                    # lo que se cava (las cuencas)
        return (d, m) if cual else d
    def __call__(s, P):
        P = np.asarray(P, float); fo = P.shape[:-1]; P = P.reshape(-1, 3); d = s.base(P)
        for f in s.F: d = d - f(P, d)
        return d.reshape(fo)
    def pliegue(s, pts, w, h, baja, hondo=.62, perf=None, fino=.5):
        """Un rollo de piel: pts = [(punto, normal)] de punta a punta. Engorda hacia arriba y cae en un surco del lado de «baja»."""
        P = np.array([p for p, _ in pts], float); N = np.array([n for _, n in pts], float); K = len(P); T = np.gradient(P, axis=0); T /= np.maximum(1e-9, np.linalg.norm(T, axis=1, keepdims=True)); B = np.cross(N, T); B /= np.maximum(1e-9, np.linalg.norm(B, axis=1, keepdims=True)); b0 = np.array([baja(p) if callable(baja) else baja for p in P], float); B *= np.where((B*b0).sum(1) >= 0, 1, -1)[:, None]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L /= L[-1]; pf = perf or (lambda u: math.sin(math.pi*min(1, max(0, u)))**fino); A = np.array([pf(u) for u in L]); lo, hi = P.min(0) - w*2.4, P.max(0) + w*2.4; seg = P[1:] - P[:-1]; l2 = np.maximum(1e-12, (seg**2).sum(1))
        def f(X, d):
            o = np.zeros(len(X)); q = np.all((X > lo) & (X < hi), axis=1) & (np.abs(d) < w*2.2)
            if not q.any(): return o
            x = X[q]; r = x[:, None] - P[None, :-1]; t = np.clip((r*seg[None]).sum(-1)/l2, 0, 1); D = np.linalg.norm(r - t[..., None]*seg[None], axis=-1); i = D.argmin(1); j = np.arange(len(x)); t = t[j, i]; c = P[i] + seg[i]*t[:, None]; b = B[i]*(1 - t[:, None]) + B[i + 1]*t[:, None]; a = A[i]*(1 - t) + A[i + 1]*t; z = ((x - c)*b).sum(1); la = np.linalg.norm(x - c - z[:, None]*b, axis=1); W = w*(.45 + .55*a)
            o[q] = h*a*(np.exp(-((z + .30*W)/(.62*W))**2) - hondo*np.exp(-((z - .58*W)/(.34*W))**2))*np.exp(-(np.maximum(0, la - w*1.2)/(w*.6))**2); return o
        s.F.append(f)
    def empuja(s, c, r, h):
        """Un bulto (h > 0) o un hueco suave (h < 0) alrededor de un punto."""
        c = np.asarray(c, float); r = np.asarray(r, float)*np.ones(3); s.F.append(lambda X, d: h*np.exp(-(((X - c)/r)**2).sum(1)))
    def cava(s, c, r, k=.02): s.C.append((np.asarray(c, float), r, k))
    def grad(s, P, e=1.5e-3, f=None): f = f or s; P = np.asarray(P, float); G = np.stack([f(P + np.eye(3)[i]*e) - f(P - np.eye(3)[i]*e) for i in range(3)], -1); return G/np.maximum(1e-9, np.linalg.norm(G, axis=-1, keepdims=True))
    def acerca(s, P, veces=3, f=None, e=2e-3):
        """Lleva unos puntos a la piel (con pliegues y todo). Devuelve los puntos y sus normales."""
        f = f or s; P = np.asarray(P, float).copy()
        for _ in range(veces): G = np.stack([f(P + np.eye(3)[i]*e) - f(P - np.eye(3)[i]*e) for i in range(3)], -1)/(2*e); l = np.linalg.norm(G, axis=-1, keepdims=True); P -= G/np.maximum(l, .35)**2*np.clip(f(P), -.03, .03)[..., None]
        return P, G/np.maximum(1e-9, l)
    def rayo(s, O, D, lejos=.6, f=None):
        f = f or s.base; O, D = np.broadcast_arrays(np.asarray(O, float), np.asarray(D, float)); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(60): t = np.maximum(0.0, t - f(O + D*t[..., None])*.85)
        return O + D*t[..., None]
    def malla(s, h=.0135, caja=None, vueltas=9, mas=4):
        """Red de superficie: un punto por cubito que la piel atraviesa."""
        P0 = np.concatenate([[q['C'] - q['r'].max(), q['C'] + q['r'].max()] if q['t'] == 'e' else [np.minimum(q['A'], q['B']) - max(q['ra'], q['rb']), np.maximum(q['A'], q['B']) + max(q['ra'], q['rb'])] for q in s.L]); lo, hi = (P0.min(0) - .05, P0.max(0) + .05) if caja is None else (np.asarray(caja[0], float), np.asarray(caja[1], float))
        n = np.ceil((hi - lo)/(h*mas)).astype(int) + 1; g = np.stack(np.meshgrid(*[np.arange(a) for a in n], indexing='ij'), -1); d = s.base((lo + g*h*mas).reshape(-1, 3)).reshape(n); cerca = np.abs(d) < h*mas*1.9 + .03; N = (n - 1)*mas + 1; D = np.full(N, 9.0, np.float32)
        G = np.stack(np.meshgrid(*[np.arange(a) for a in N], indexing='ij'), -1).reshape(-1, 3); b = np.rint(G/mas).astype(int); q = cerca[b[:, 0], b[:, 1], b[:, 2]]; sg = np.sign(d[b[:, 0], b[:, 1], b[:, 2]]); D = D.reshape(-1); D[:] = sg*9.0; D[q] = s(lo + G[q]*h); D = D.reshape(N)
        S = D < 0; es = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; c = lambda a, e: a[e[0]:N[0] - 1 + e[0], e[1]:N[1] - 1 + e[1], e[2]:N[2] - 1 + e[2]]; cu = sum(c(S, e).astype(np.int8) for e in es); act = (cu > 0) & (cu < 8); ix = np.argwhere(act); num = np.full(act.shape, -1, int); num[tuple(ix.T)] = np.arange(len(ix)); su = np.zeros((len(ix), 3)); nu = np.zeros(len(ix))
        for a in range(8):
            for b_ in range(a + 1, 8):
                e, f = np.array(es[a]), np.array(es[b_])
                if abs(e - f).sum() != 1: continue
                da, db = D[tuple((ix + e).T)], D[tuple((ix + f).T)]; z = (da < 0) != (db < 0); t = np.where(z, da/np.where(np.abs(da - db) < 1e-9, 1, da - db), 0); su[z] += (e + (f - e)*t[:, None])[z]; nu[z] += 1
        V_ = lo + (ix + su/np.maximum(1, nu)[:, None])*h; Q = []
        for ax in range(3):
            o = [i for i in range(3) if i != ax]; e = np.zeros(3, int); e[ax] = 1; A = S[tuple(slice(0, N[i] - (1 if i == ax else 0)) for i in range(3))]; B = S[tuple(slice(e[i], N[i]) for i in range(3))]; z = np.argwhere(A != B); z = z[(z[:, o[0]] > 0) & (z[:, o[1]] > 0) & (z[:, o[0]] < N[o[0]] - 1) & (z[:, o[1]] < N[o[1]] - 1)]; u, v = np.zeros(3, int), np.zeros(3, int); u[o[0]] = 1; v[o[1]] = 1; q = np.stack([num[tuple((z - u - v).T)], num[tuple((z - v).T)], num[tuple(z.T)], num[tuple((z - u).T)]], 1); fl = A[tuple(z.T)]; fl = fl if ax != 1 else ~fl; q[~fl] = q[~fl][:, ::-1]; Q.append(q)
        Q = np.concatenate(Q); Q = Q[(Q >= 0).all(1)]; ar = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); ar = np.concatenate([ar, ar[:, ::-1]]); cn = np.bincount(ar[:, 0], minlength=len(V_))[:, None]
        from scipy.ndimage import map_coordinates
        red = lambda q: map_coordinates(D, ((np.asarray(q) - lo)/h).reshape(-1, 3).T, order=1, mode='nearest').reshape(np.asarray(q).shape[:-1])                       # la distancia, leída de los cubitos: barato
        for it in range(vueltas):
            m = np.stack([np.bincount(ar[:, 0], V_[ar[:, 1], i], len(V_)) for i in range(3)], 1)/np.maximum(1, cn); n_ = s.grad(V_, 3e-3, red); dv = m - V_; dv -= n_*(dv*n_).sum(1)[:, None]; V_ = s.acerca(V_ + dv*.6, 1, red, h*.4)[0]
        V_ = s.acerca(V_, 2)[0]
        n_ = s.grad(V_, 4e-3, red); cav = 0
        for r, w in ((.020, .55), (.042, .45)): dd = _esfera(24); cav = cav + w*np.mean([red(V_ + e*r) for e in dd], 0)/r
        return V_, Q, n_, cav

def _esfera(n): g = math.pi*(3 - math.sqrt(5)); return [np.array((math.cos(g*i)*math.sqrt(1 - y*y), y, math.sin(g*i)*math.sqrt(1 - y*y))) for i in range(n) for y in (1 - 2*(i + .5)/n,)]
