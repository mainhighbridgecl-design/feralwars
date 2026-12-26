"""Detalle fino: miles de mechones, hebras y puntadas armados de una vez con numpy.

Bloque: un montón de triángulos con un color por cara y un material. Va dentro de la lista de caras de una pieza, como una cara más; a_blender.guarda sabe leerlo.
ModeloFino: el Modelo de siempre, pero cada mechón grande sale peinado en hebras.
siembra + mechones: el pelaje corto. Los puntos caen parejos sobre los triángulos pintados y cada mechón toma el color de donde nace: las rayas quedan de pelo, no de calcomanía."""
import math, os, random, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.environ.get('MOTOR', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from prismas import *
import prismas as _P
TAU = 2*math.pi
nr = lambda v: v/np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))
class Bloque:
    def __init__(s, V, F, C, mat, liso=False): s.V, s.F, s.C, s.mat, s.liso = np.asarray(V, np.float32).reshape(-1, 3), np.asarray(F, np.int32).reshape(-1, 3), np.asarray(C, np.float32).reshape(-1, 3), mat, liso
    def mueve(s, f): s.V = np.asarray(f(s.V.astype(float)), np.float32); return s
    def __len__(s): return len(s.F)
def cada(caras, f):
    """Aplica f(puntos) a cada cara y a cada bloque de la lista."""
    for q in caras:
        if isinstance(q, Bloque): q.mueve(f)
        else: q[0] = f(q[0])
def solo_caras(L): return [q for q in L if not isinstance(q, Bloque)]

# ------------------------------------------------------------------------------ mechones de a miles
def _patron(K):
    """Triángulos de un mechón de K secciones (izquierda, lomo, derecha) y punta."""
    F, seg, lado = [], [], []
    for i in range(K - 1):
        a, b = 3*i, 3*i + 3
        F += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]; seg += [i]*4; lado += [-1, -1, 1, 1]
    a, p = 3*(K - 1), 3*K; F += [(a, a + 1, p), (a + 1, a + 2, p)]; seg += [K - 1]*2; lado += [-1, 1]; return np.array(F)[:, ::-1], np.array(seg), np.array(lado)
def mechones(p, d, n, L, w, t, c0, c1, g=0.0, U=(0, .34, .70), perfil=(.72, 1.0, .62), mat='Pelo', luz=.05):
    """p raíz, d hacia dónde sale, n arriba, L largo, w medio ancho, t alto del lomo, g cuánto se dobla (vector, por u²). Todo (n, ...) o parejo."""
    m = len(p); K = len(U); ar = lambda x: np.broadcast_to(np.asarray(x, float).reshape(-1, 1) if np.ndim(x) == 1 and np.shape(x)[0] == m else np.asarray(x, float), (m, 1)); L, w, t = ar(L), ar(w), ar(t); d = nr(np.asarray(d, float)); n = np.asarray(n, float); g = np.broadcast_to(np.asarray(g, float), (m, 3)); V_ = np.empty((m, 3*K + 1, 3))
    for i, (u, f) in enumerate(zip(U, perfil)):
        c = p + (d*u + g*u*u)*L; e = nr(d + 2*g*u); S = nr(np.cross(e, n)); N = np.cross(S, e); V_[:, 3*i] = c - S*w*f; V_[:, 3*i + 1] = c + N*t*f; V_[:, 3*i + 2] = c + S*w*f
    V_[:, -1] = p + (d + g)*L; F, seg, lado = _patron(K); fa = (F[None] + (np.arange(m)*(3*K + 1))[:, None, None]); c0, c1 = (np.broadcast_to(np.asarray(c, float), (m, 3)) for c in (c0, c1)); q = (seg/max(1, K - 1))[None, :, None]; C = (c0[:, None]*(1 - q) + c1[:, None]*q)*(1 + luz*lado)[None, :, None]
    return Bloque(V_, fa, np.clip(C, 0, 1), mat)
def ralea(P, r, az):
    """Deja puntos a no menos de r entre sí (r puede cambiar de punto en punto). Devuelve los índices."""
    n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); pr = az.random(n); par = cKDTree(P).query_pairs(float(r.max()), output_type='ndarray')
    if len(par): par = par[np.linalg.norm(P[par[:, 0]] - P[par[:, 1]], axis=1) < .5*(r[par[:, 0]] + r[par[:, 1]])]
    vivo, queda = np.ones(n, bool), np.zeros(n, bool)
    for _ in range(40):
        if not vivo.any(): break
        par = par[vivo[par[:, 0]] & vivo[par[:, 1]]]; pierde = np.zeros(n, bool); a, b = par[:, 0], par[:, 1]; pierde[np.where(pr[a] < pr[b], a, b)] = True; gana = vivo & ~pierde; queda |= gana; cae = np.zeros(n, bool); cae[b[gana[a]]] = True; cae[a[gana[b]]] = True; vivo &= ~gana & ~cae
    return np.nonzero(queda)[0]
def siembra(T, r, az, factor=3.0):
    """Puntos parejos sobre los triángulos T (n, 3, k): r = distancia entre raíces, número o uno por triángulo. -> (filas (m, k), índice del triángulo)."""
    A = np.linalg.norm(np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]), axis=1)/2; r = np.broadcast_to(np.asarray(r, float), (len(T),)); q = A/np.maximum(1e-9, r*r)*factor; m = int(q.sum()) + 1; i = az.choice(len(T), m, p=q/q.sum()); a, b = az.random(m), az.random(m); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]
    X = T[i, 0] + (T[i, 1] - T[i, 0])*a[:, None] + (T[i, 2] - T[i, 0])*b[:, None]; k = ralea(X[:, :3], r[i], az); return X[k], i[k]
def tangente(d, n):
    """d sin lo que apunta para adentro o para afuera de la piel."""
    return nr(d - n*(d*n).sum(-1, keepdims=True))
def gira(d, n, a):
    """Gira cada d alrededor de su n (radianes)."""
    a = np.asarray(a, float)[:, None]; return d*np.cos(a) + np.cross(n, d)*np.sin(a)
def ruido(P, f=1.0, s=0):
    """Ruido suave y barato, de -1 a 1: para que el color del pelo no sea parejo."""
    P = np.asarray(P, float)*f; az = np.random.default_rng(s + 71); q = 0
    for _ in range(5): k = nr(az.normal(size=3))*az.uniform(.7, 1.9); q = q + np.sin(P @ k*TAU + az.uniform(0, TAU))
    return q/2.6

# ------------------------------------------------------------------------------ el mechón grande, peinado
def peinado(p0, d, L, w, t, c0, c1, arriba, dobla, perfil, az, mat='Pelo', hebras=None, suelto=.10):
    """Las hebras de un mechón grande: nacen repartidas en la base, corren juntas y algunas se escapan antes de la punta."""
    m = hebras or int(np.clip(round(w*430), 6, 34)); U = np.array([0, .20, .42, .64, .84]); x = np.linspace(-.92, .92, m) + az.uniform(-.5, .5, m)*(1.6/m); np_ = int(np.clip(round(w*95), 1, 5)); pt = np.linspace(-1, 1, np_)*.60 if np_ > 1 else np.zeros(1); k_ = np.argmin(np.abs(x[:, None] - pt[None]*1.1), 1); xp = pt[k_] + az.uniform(-.10, .10, m); Lp = (1 - .20*np.abs(pt) - az.uniform(0, .13, np_))[k_]; alto = np.sqrt(np.maximum(0, 1 - x*x))*az.uniform(.80, 1.12, m); Lh = L*Lp*az.uniform(.86, 1.05, m); fu = az.uniform(-1, 1, m)*suelto*(az.random(m) < .45); ph = az.uniform(0, TAU, m); on = az.uniform(.02, .06, m)
    d = uni(d); g = np.asarray(dobla, float); pf = np.array(perfil, float); C_, S_, N_ = [], [], []
    for u in (*U, 1.0): e = d + 2*g*u; S, N = marco(e, arriba); C_.append(p0 + (d*u + g*u*u)*L); S_.append(S); N_.append(N)
    C_, S_, N_ = np.array(C_), np.array(S_), np.array(N_); K = len(U); V_ = np.empty((m, 3*K + 1, 3)); ws = w*2.15/m*az.uniform(.8, 1.35, m)
    def en(u):          # el lugar de cada hebra en su propio u
        c = np.stack([np.interp(u, (*U, 1.0), C_[:, k]) for k in range(3)], 1); S, N = (np.stack([np.interp(u, (*U, 1.0), A[:, k]) for k in range(3)], 1) for A in (S_, N_)); f = np.interp(u, pf[:, 0], pf[:, 1]); s_ = np.clip(u, 0, 1)**1.35; return c + S*(((x*(1 - s_) + xp*s_*.75)*w*np.maximum(f, .62*s_) + (fu*u**2 + on*np.sin(u*7 + ph)*u)*w*2.2)[:, None]) + N*((alto*t*(f*.95 + .05))[:, None]), S, N
    for i, (u, wf) in enumerate(zip(U, (.8, 1.0, .95, .75, .45))): q, S, N = en(u*Lh/L); V_[:, 3*i] = q - S*(ws*wf)[:, None]; V_[:, 3*i + 1] = q + N*(ws*wf*1.0)[:, None]; V_[:, 3*i + 2] = q + S*(ws*wf)[:, None]
    V_[:, -1] = en(np.minimum(1.0, Lh/L))[0] + (d*np.maximum(0, Lh - L)[:, None]); F, seg, lado = _patron(K); fa = F[None] + (np.arange(m)*(3*K + 1))[:, None, None]; to = (1 + az.normal(0, .115, m))[:, None, None]; q = ((seg + .5)/K)[None, :, None]; bl = (az.random(m) < .22)[:, None, None]*.20*q
    C = (np.asarray(c0)*(1 - q) + np.asarray(c1)*q)*to; C = C*(1 - bl) + bl*np.minimum(1, np.asarray(c1)*1.25 + .06); C = C*(.74 + .30*np.minimum(1, q*1.7))*(1 + .06*lado)[None, :, None]; return Bloque(V_, fa, np.clip(C, 0, 1), mat)
class ModeloFino(Modelo):
    """Igual que Modelo, pero los mechones de pelo salen peinados: el mechón de siempre queda abajo, más angosto y oscuro, y encima van las hebras."""
    PEINA = ('Pelo', 'Tinta', 'TintaLuz', 'OroLiquido')
    def __init__(s, *a, **k): super().__init__(*a, **k); s.az2 = np.random.default_rng(len(s.nombre)*7 + 5)
    def mechon(s, p0, d, L, w, t, c0, c1=None, arriba=(0, 1, 0), dobla=(0, 0, 0), mat='Pelo', quilla=0.5, perfil=((0, .6), (.3, 1.0), (.66, .74), (1, 0)), punta=None, ladeo=0.0, jit=None, jit_p=0.09, liso_=False):
        if liso_ or mat not in s.PEINA or w < .0105 or L < .035: return super().mechon(p0, d, L, w, t, c0, c1, arriba, dobla, mat, quilla, perfil, punta, ladeo, jit, jit_p)
        c1 = c0 if c1 is None else c1; b = 1 + s.az.uniform(-jit_p, jit_p); c0, c1 = np.asarray(c0)*b, np.asarray(c1)*b; super().mechon(p0, d, L*.90, w*.86, t*.72, c0*.70, c1*.78, arriba, dobla, mat, quilla, perfil, punta, ladeo, jit, 0.0)
        p0 = np.asarray(p0, float); s.piezas[s.act]['caras'].append(peinado(p0, d, L, w, t, c0, c1, arriba, dobla, perfil, s.az2, mat))
        if w > .030 and L > .10 and punta is None:          # mechoncitos encima, cada uno para su lado: rompen la forma de hoja
            S, N = marco(d, arriba); az = s.az2
            for x in np.linspace(-.62, .62, int(np.clip(round(w*80), 3, 6))): k = az.uniform(.42, .60); s.piezas[s.act]['caras'].append(peinado(p0 + uni(d)*L*az.uniform(.02, .26) + S*x*w*.9 + N*t*(.55*(1 - x*x) + .25), uni(uni(d) + S*(x*.16 + az.normal(0, .07)) + N*az.uniform(.02, .14)), L*az.uniform(.56, .80), w*k, t*k*1.3, c0*az.uniform(.86, 1.08), c1*az.uniform(.90, 1.12), arriba, np.asarray(dobla, float)*az.uniform(.7, 1.2) - N*.06, perfil, az, mat, suelto=.16))
        if punta is not None:          # lo que va mojado: la punta de cada hebra
            B = s.piezas[s.act]['caras'][-1]; k = len(_patron(5)[0]); se = np.tile(_patron(5)[1], len(B.F)//k) >= 3; s.piezas[s.act]['caras'][-1] = Bloque(B.V, B.F[~se], B.C[~se], mat); mt, co = (punta, c1) if isinstance(punta, str) else punta; s.piezas[s.act]['caras'].append(Bloque(B.V, B.F[se], np.asarray(co)*s.az2.uniform(.88, 1.08, int(se.sum()))[:, None], mt))
