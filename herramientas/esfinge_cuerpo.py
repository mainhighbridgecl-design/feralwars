"""El Esfinge jugable: el cuerpo que se mueve, de él y de ella. Es el segundo diseño (esfinge2.py), armado en reposo y con piel que se dobla.

Lo que cambia respecto del boceto:
  - La piel es UNA malla fina (la cabeza, más fina todavía) y cada punto reparte su peso entre los huesos (pesos). En hombros, codos, ingles, rodillas y
    tobillos hay un hueso del medio que gira la mitad: así la piel no se aplasta por dentro al doblar.
  - La boca abre de verdad: la cabeza se esculpe con la quijada abierta y el hueco tallado, y después cada punto vuelve a su lugar con la boca cerrada.
  - La cara es piel que se estira: el hocico, las comisuras y el ceño son huesos que la arrastran.
  - Músculos y pliegues más marcados por delante, y la tinta sigue por los costados, los hombros y los muslos. En pecho y panza, nada.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import esfinge as G, esfinge2 as E2
from prismas import *
from placas import linea
from raton_ladron import bola, aro, disco, tela
from gallo_espartano import gau
from escultura_malla import Forma
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_ = lambda *q: G.h_(*q)
def tono(n): return getattr(G, n)
def sm(x): x = np.clip(x, 0, 1); return x*x*(3 - 2*x)

# ------------------------------------------------------------------------------ la forma, con quijada
ABRE = 20.0                                                      # con cuántos grados abiertos se esculpe la boca
def bisagra(): return h_(0, -.080, .015)
class Postura0:
    """El reposo: cada cosa en su lugar. abre: la quijada, para esculpir. Sirve de postura para las funciones del boceto, que piden una."""
    def __init__(s, m=None, abre=0.0): s.m, s.abre, s.W, s.o, s.d, s.cola = m, abre, _Ident(), {}, dict(viento=V(0, 0, 0)), None; s.J = bisagra(); s.R = rx(math.radians(abre)); s.P = s.pos = _Pivotes(m) if m is not None else {}
    def mundo(s, h, x): x = np.asarray(x, float); return s.J + (x - s.J) @ s.R.T if h == 'Mandibula' and s.abre else x
    def giro(s, h, d): return np.asarray(d, float)
    def lleva(s, pesos, A): return np.asarray(A, float).copy()
class _Ident(dict):
    def __missing__(s, k): return np.eye(3)
    def __contains__(s, k): return True
class _Pivotes:
    def __init__(s, m): s.m = m
    def __getitem__(s, k): return s.m.piezas[k]['pivote']
    def __contains__(s, k): return k in s.m.piezas

def cabeza_en(F, k0=.0):
    c = S['HC']; f = np.array(S['cabeza']); e = lambda x, y, z, a, b, d, k, h='Cabeza', g='cabeza': F.elip(h, c + np.array((x, y, z))*f, np.array((a, b, d))*f, k, g=g); w = lambda a, b, ra, rb, k, h='Cabeza', g='cabeza': F.cono(h, c + np.array(a)*f, c + np.array(b)*f, ra, rb, k, g=g)
    e(0, .045, -.045, .285, .232, .258, k0); e(0, .070, .085, .232, .172, .190, .10)
    for sg in (1, -1):
        e(sg*.196, -.024, .100, .112, .076, .116, .070); e(sg*.142, -.098, .036, .108, .074, .124, .07)                    # el pómulo y la quijada de arriba
        e(sg*.105, .150, .165, .095, .040, .070, .05)
    w((0, .085, .215), (0, -.018, .325), .078, .060, .06); e(0, -.086, .200, .114, .060, .118, .06)
    for sg in (1, -1): e(sg*.061, -.090, .306, .079, .059, .073, .028)
    M, q = 'Mandibula', 'quijada'
    for sg in (1, -1): w((sg*.088, -.142, .030), (sg*.040, -.170, .215), .066, .050, .045, M, q)
    e(0, -.168, .262, .062, .044, .062, .035, M, q)
E2.cabeza_en = cabeza_en
class FormaBoca(Forma):
    """La forma con el hueco de la boca tallado entre el paladar y la quijada."""
    boca = None
    def hueco(s, P): c, R, r = s.boca; x = (P - c) @ R; k0 = np.sqrt(((x/r)**2).sum(-1)); k1 = np.sqrt(((x/(r*r))**2).sum(-1)); return np.where(k1 > 1e-9, k0*(k0 - 1)/np.maximum(k1, 1e-9), -r.min())
    def base(s, P, cual=False, solo=None):
        r = super().base(P, cual, solo)
        if s.boca is None or solo: return r
        d = r[0] if cual else r; e = -s.hueco(np.asarray(P, float)); k = .016; h = np.maximum(k - np.abs(d - e), 0)/k; d = np.maximum(d, e) + h*h*k*.25; return (d, r[1]) if cual else d
def forma():
    """El cuerpo del boceto con más anatomía por delante: hombro, pecho, costillas, panza y muslos que se leen sin ningún dibujo."""
    F = E2.forma(); F.__class__ = FormaBoca; el = not S['ella']; q = 1.0 if el else .86; T = lambda c, r, k=.03, h='Torso', **z: F.elip(h, c, r, k, g='tronco', **z); n0 = len(F.L)
    for sg in (1, -1):
        T((sg*.116*q, 1.258, .120*q), (.118*q, .066, .078), .030 if el else .05)                                          # el pecho
        T((sg*.205*q, 1.150, .062), (.052*q, .105, .085), .035)                                                             # el dorsal, que asoma por el costado
        for y, a in ((1.158, .176), (1.108, .166), (1.060, .154)): T((sg*a*q, y, .118*q), (.046, .020, .062), .022)            # costillas
        for y, x, r in ((1.120, .050, .046), (1.034, .050, .048), (.950, .050, .048)): T((sg*x*q, y, .172*q + .012*(y < 1.0)), (.046*q, .038, .040), .026)              # la panza, de a pares
        T((sg*.150*q, .945, .095), (.070, .085, .085), .05)                                                                   # el oblicuo
        l = 'D' if sg > 0 else 'I'; H, C, W, I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); b = S['brazo']
        F.elip('Brazo' + l, H + (C - H)*.10 + V(sg*.040, .020, .030), V(.078, .098, .074)*b, .030, g='brazo' + l); F.elip('Brazo' + l, H + (C - H)*.14 + V(sg*.030, .010, -.050), V(.070, .092, .060)*b, .030, g='brazo' + l)       # el hombro en dos bultos
        F.elip('Antebrazo' + l, C + (W - C)*.26 + V(sg*.026, .012, .030), V(.050, .088, .048)*b, .028, g='brazo' + l)
        F.elip('Muslo' + l, I_ + (R_ - I_)*.40 + V(sg*.052, 0, .078)*q, V(.060, .130, .060)*q, .035, g='pierna' + l); F.elip('Muslo' + l, I_ + (R_ - I_)*.66 + V(-sg*.034, 0, .062)*q, V(.048, .072, .048)*q, .030, g='pierna' + l); F.elip('Canilla' + l, R_ + (K_ - R_)*.30 + V(sg*.040, 0, -.030), V(.044, .092, .052)*q, .028, g='pierna' + l)
    T((0, .880, .122*q), (.120*q, .070, .066), .09, 'Cadera')
    q_ = [z for z in F.L if z['g'] == 'quijada']; F.L = [z for z in F.L if z['g'] != 'quijada'] + q_                          # la quijada al final: se funde con todo lo demás
    return F

def pliegues_cara(F, E): n = len(F.F); E2.pliegues_cara(F, E); F.F = [q for i, q in enumerate(F.F) if i - n not in (5, 8)]          # sin los del carrillo: ahí se abre la quijada y salían astillas
def pliegues_mas(F, E):
    """Más arrugas por delante, que es donde el pelaje del Maine Coon le ganaba: del hombro al esternón, bajo el pecho, en la panza y por dentro de los muslos."""
    k = 1.0 if not S['ella'] else .70; B = lambda P: F.base(P, solo=('tronco', 'cuello', 'cabeza')); ab = V(0, -1, 0)
    def tr(L, w, h, baja=ab, **q):
        L = linea(L, n=6); O = np.array([V(0, y, 0) for y, _ in L]); D = np.array([V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for _, a in L]); P = F.rayo(O, D, .36, B); F.pliegue(list(zip(P, F.grad(P, f=B))), w, h*k, baja, **q)
    for sg in (1, -1):
        for y0, a0, y1, a1, w, h in ((1.322, 60, 1.250, 12, .032, .010), (1.206, 58, 1.176, 16, .038, .014), (1.086, 60, 1.062, 30, .026, .006)): tr([(y0, sg*a0), ((y0 + y1)/2 - .006, sg*(a0 + a1)/2), (y1, sg*a1)], w, h, fino=.8, hondo=.55)
        for y0, a0, y1, a1, w, h in ((.985, 60, .966, 18, .030, .007), (.850, 54, .800, 22, .034, .010)): tr([(y0, sg*a0), ((y0 + y1)/2 - .008, sg*(a0 + a1)/2), (y1, sg*a1)], w, h, fino=.8, hondo=.5)
        l = 'D' if sg > 0 else 'I'; i, r = E.pos['Muslo' + l], E.pos['Canilla' + l]; d = uni(r - i); fr = uni(Z - d*Z.dot(d)); la = uni(np.cross(fr, d))*sg; la = la if la[0]*sg > 0 else -la
        for L, w, h in (([(.10, -74), (.24, -34), (.30, 4)], .036, .010), ([(.36, -78), (.46, -40), (.49, -8)], .032, .008)):
            L = linea(L, n=5); O = np.array([i + (r - i)*t for t, _ in L]); D = np.array([fr*math.cos(math.radians(g)) + la*math.sin(math.radians(g)) for _, g in L]); P = F.rayo(O, D, .26); F.pliegue(list(zip(P, F.grad(P, f=F.base))), w, h*k, d, fino=.8)

# ------------------------------------------------------------------------------ los pesos: de qué hueso cuelga cada punto
HUESOS = ['Cadera', 'Torso', 'Pecho', 'Cuello', 'Cabeza', 'Mandibula'] + [n + l for l in 'DI' for n in ('Hombro', 'MedioHombro', 'Brazo', 'MedioCodo', 'Antebrazo', 'Mano', 'MedioIngle', 'Muslo', 'MedioRodilla', 'Canilla', 'MedioTobillo', 'Pie', 'Hocico', 'Comisura', 'Ceja')]
IX = {n: i for i, n in enumerate(HUESOS)}
def _tres(W, k, w, a, m_, b):
    """Reparte k entre la madre, el hueso del medio y la hija, según w (0 = madre, 1 = hija)."""
    W[:, IX[a]] += k*np.maximum(0, 1 - 2*w); W[:, IX[m_]] += k*(1 - np.abs(2*w - 1)); W[:, IX[b]] += k*np.maximum(0, 2*w - 1)
def pesos_cuerpo(P, cara=None):
    """[(hueso, peso)] de puntos en reposo cerca del cuerpo: sirve para la piel y para la ropa pegada a ella."""
    P = np.asarray(P, float); F = S['F0']; W = np.zeros((len(P), len(HUESOS))); d = lambda *g: F.base(P, solo=g); dt = np.minimum(d('tronco'), d('cuello')); resto = np.ones(len(P))
    dl = {l: d('pierna' + l) for l in 'DI'}; L_ = {}
    for l, sg in (('D', 1), ('I', -1)):
        H, C, M, I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); d1, d2 = uni(C - H), uni(M - C); a = sm(.5 + (dt - d('brazo' + l))/.11); u = (P - H) @ uni(d1 + X*sg*.55); wh = sm(.5 + (u - .015)/.20); wc = sm(.5 + ((P - C) @ uni(d1 + d2))/.150); wm = sm(.5 + ((P - M) @ d2 - .012)/.060)
        A = np.zeros((len(P), len(HUESOS))); _tres(A, np.ones(len(P)), wh, 'Hombro' + l, 'MedioHombro' + l, 'Brazo' + l); br = A[:, IX['Brazo' + l]].copy(); A[:, IX['Brazo' + l]] = 0; _tres(A, br, wc, 'Brazo' + l, 'MedioCodo' + l, 'Antebrazo' + l); an = A[:, IX['Antebrazo' + l]].copy(); A[:, IX['Antebrazo' + l]] = an*(1 - wm); A[:, IX['Mano' + l]] += an*wm; W += A*a[:, None]; resto -= a
        o = dl['I' if l == 'D' else 'D']; b = sm(.5 + (dt - dl[l])/.13)*sm(.5 + (o - dl[l])/.05); L_[l] = b; e1, e2 = uni(R_ - I_), uni(K_ - R_); u = (P - I_) @ uni(e1 + X*sg*.10) - .010; wi = sm(.5 + u/.21); wr = sm(.5 + ((P - R_) @ uni(e1 + e2))/.165); wk = sm(.5 + ((P - K_) @ uni(e2 + Z*.2) - .015)/.095)
        A = np.zeros((len(P), len(HUESOS))); _tres(A, np.ones(len(P)), wi, 'Cadera', 'MedioIngle' + l, 'Muslo' + l); mu = A[:, IX['Muslo' + l]].copy(); A[:, IX['Muslo' + l]] = 0; _tres(A, mu, wr, 'Muslo' + l, 'MedioRodilla' + l, 'Canilla' + l); ca = A[:, IX['Canilla' + l]].copy(); A[:, IX['Canilla' + l]] = 0; _tres(A, ca, wk, 'Canilla' + l, 'MedioTobillo' + l, 'Pie' + l); b = np.minimum(b, np.maximum(0, resto)); W += A*b[:, None]; resto -= b
    resto = np.maximum(0, resto); y = P[:, 1]; to = sm(.5 + (y - .925)/.19); cu = sm(.5 + (y - 1.470)/.13); ca = np.maximum(sm(.5 + (y - 1.605)/.12), sm(.5 + (d('cuello') - np.minimum(d('cabeza'), d('quijada')))/.07)*(y > 1.50)); pe = .85*np.exp(-(((P - V(0, 1.190, .060))/V(.230, .175, .190))**2).sum(1)); t = to*(1 - cu)*(1 - ca)
    W[:, IX['Cadera']] += resto*(1 - to); W[:, IX['Torso']] += resto*t*(1 - pe); W[:, IX['Pecho']] += resto*t*pe; W[:, IX['Cuello']] += resto*to*cu*(1 - ca); W[:, IX['Cabeza']] += resto*to*ca
    if cara is not None: W = de_cara(P, W, cara)
    return HUESOS, W/np.maximum(1e-9, W.sum(1, keepdims=True))
def de_cara(P, W, wj):
    """La cara: del peso de la cabeza sale lo del hocico, las comisuras, el ceño y la quijada (wj)."""
    f = np.array(S['cabeza']); q = (P - S['HC'])/f; ca = W[:, IX['Cabeza']].copy(); W[:, IX['Cabeza']] = 0; W[:, IX['Mandibula']] += ca*wj; r = np.ones(len(P)); fr = sm((q[:, 2] - .11)/.10)
    for l, sg in (('D', 1), ('I', -1)):
        co = .80*np.exp(-(((q - V(sg*.112, -.122, .235))/V(.050, .042, .085))**2).sum(1)); ho = .85*np.exp(-(((q - V(sg*.066, -.088, .325))/V(.062, .055, .080))**2).sum(1))*fr; ce = .62*np.exp(-(((q - V(sg*.105, .165, .200))/V(.090, .052, .10))**2).sum(1))
        W[:, IX['Comisura' + l]] += ca*co*(1 - .35*wj); W[:, IX['Mandibula']] -= ca*wj*co*.65; W[:, IX['Hocico' + l]] += ca*(1 - wj)*ho*(1 - co); W[:, IX['Ceja' + l]] += ca*(1 - wj)*ce; r -= co*(1 - .35*wj)*1.0
        W[:, IX['Cabeza']] -= ca*(1 - wj)*(ho*(1 - co) + ce) + ca*(co*(1 - .35*wj) - wj*co*.65)
    W[:, IX['Cabeza']] += ca*(1 - wj); return np.maximum(0, W)
def cuatro(B, W):
    """Deja los cuatro huesos que más pesan en cada punto."""
    k = np.argsort(-W, 1)[:, :4]; Q = np.zeros_like(W); np.put_along_axis(Q, k, np.take_along_axis(W, k, 1), 1); Q /= np.maximum(1e-9, Q.sum(1, keepdims=True)); u = Q.max(0) > 1e-4; return [b for b, z in zip(B, u) if z], Q[:, u]
def fija(m, pieza, P, W, B=HUESOS):
    """Anota los pesos ya calculados de los puntos de una pieza: después se buscan por lugar."""
    B, W = cuatro(B, W); a = cKDTree(P); m.blandas[pieza] = lambda X_, a=a, B=B, W=W: (B, W[a.query(X_)[1]])
def de_piel(m, pieza, cara=False): m.blandas[pieza] = lambda X_: cuatro(*pesos_cuerpo(X_, np.zeros(len(X_)) if cara else None))

# ------------------------------------------------------------------------------ la piel
def _ropa_encima(P, g):
    """Debajo de qué ropa queda cada punto de piel: esa parte se guarda en «sin_<ranura>»."""
    r = np.full(len(P), '', dtype='U16'); ella = S['ella']; g = np.asarray(g)
    r[(g == 'tronco') & (P[:, 1] > .915) & (P[:, 1] < 1.425)] = 'sin_armadura'; r[(g == 'tronco') & (P[:, 1] <= .915) & (P[:, 1] > .815)] = 'sin_pantalones'
    for l, sg in (('D', 1), ('I', -1)):
        H, C, M, I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); q = g == 'brazo' + l; t = (P - M) @ uni(M - C); r[q & (t < -.030)] = 'sin_armadura'
        if not ella: t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (t > .40) & (t < .90)] = 'sin_zapatos'
    f = np.array(S['cabeza']); d = (P - S['HC'] - V(0, -.010, 0)); la = np.degrees(np.arcsin(np.clip(d[:, 0]/np.maximum(1e-9, np.linalg.norm(d, axis=1)), -1, 1))); fi = np.degrees(np.arctan2(d[:, 1], d[:, 2])); fi = np.where(fi < -80, fi + 360, fi); borde = np.interp(np.abs(la), (0, 26, 50, 72, 84), (68, 76, 68, 48, 30)); fin = np.interp(np.abs(la), (0, 50, 78, 88), (222, 214, 188, 145)); r[np.isin(g, ('cabeza', 'cuello')) & (fi > borde) & (fi < fin) & (np.abs(la) < 82)] = 'sin_casco'
    return r
BOCA_ = lambda: (rgb('#7a2440'), rgb('#d9707c'))
def piel(m, h=.0125, hc=.0092):
    """Toda la piel: el cuerpo y, más fina, la cabeza con su boca. Devuelve la forma en reposo con pliegues, para apoyar encima lo demás."""
    F0 = forma(); F0.pose(None); S['F0'] = F0; E0, EA = Postura0(m), Postura0(m, ABRE); S['masa'] = E2.Cabeza(); f = np.array(S['cabeza'])
    R = forma().pose(E0); E2.pliegues(R, E0); pliegues_cara(R, E0); pliegues_mas(R, E0); S['F2'] = S['base2'] = R                # la de reposo, con la boca cerrada
    A = forma().pose(EA); an = math.radians(-9 - ABRE*.5); di = V(0, math.sin(an), math.cos(an)); up = V(0, math.cos(an), -math.sin(an)); A.boca = (bisagra() + di*.205*f[2], np.stack([X, up, di], 1), V(.088*f[0], .052*f[1], .200*f[2])); E2.pliegues(A, E0); pliegues_cara(A, E0); pliegues_mas(A, E0)
    yc = 1.440; P0, P1 = V(-.90, -.02, -.60), V(.90, 2.30, .75); gs = np.array([q['g'] for q in A.L]); az = m.az; J, Rj = EA.J, EA.R
    for nombre, F, caja, paso, cab in (('Piel', R, (P0, V(.90, yc + .020, .75)), h, False), ('PielCabeza', A, (V(-.55, yc - .008, -.45), V(.55, P1[1], .65)), hc, True)):
        P, Q, N, cav = F.malla(paso, caja); C = P[Q].mean(1); _, cual = F.base(C, True); g = gs[cual] if cab else np.array([q['g'] for q in F.L])[cual]; Nq = N[Q].mean(1); cq = cav[Q].mean(1); wj = np.zeros(len(P)); dentro = np.zeros(len(P))
        if cab:
            dj, du = F.base(P, solo=('quijada',)), F.base(P, solo=('cabeza', 'cuello')); wj = sm(.5 + (du - dj)/.060)*sm((P[:, 2] - J[2] + .06)/.08); dentro = sm(1 - np.abs(F.hueco(P))/.011)*(du < .02); V0 = J + (P - J) @ Rj; P = P*(1 - wj[:, None]) + V0*wj[:, None]; N = N*(1 - wj[:, None]) + (N @ Rj)*wj[:, None]; C = P[Q].mean(1); Nq = N[Q].mean(1)
        col = E2.pinta(E0, C, Nq, cq, g); r = _ropa_encima(C, np.where(g == 'quijada', 'cabeza', g)); m.pieza(nombre, (0, 0, 0), G.NOMBRE); dq = dentro[Q].mean(1); b0, b1 = BOCA_(); tr = P[Q[:, [0, 1, 2]]]; Nn = np.cross(P[Q[:, 1]] - P[Q[:, 0]], P[Q[:, 2]] - P[Q[:, 0]]) + np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 0]]); l = np.linalg.norm(Nn, axis=1); vu = (Nn*Nq).sum(1) < 0
        for i, q in enumerate(Q):
            if l[i] < 1e-12: continue
            p, n = P[q], Nn[i]/l[i]
            if vu[i]: p, n = p[::-1], -n
            c = col[i]*(1 + az.uniform(-.018, .018))
            if dq[i] > .02: c = mz(c, mz(b1, b0, min(1, max(0, (h_(0, 0, .35)[2] - C[i][2])/.16))), min(1, dq[i]*1.6))
            m.cara(p, n, np.clip(c, 0, 1), 'Piel|' + r[i] if r[i] else 'Piel')
        B, W = pesos_cuerpo(P, wj if cab else None); fija(m, nombre, P, W)
    for r in ('armadura', 'pantalones', 'zapatos', 'casco'): m.mats['Piel|sin_' + r] = m.mats['Piel']
    return R

# ------------------------------------------------------------------------------ la cara
EJE_COM = {}
def _tapa(m, l, sg):
    c, n, s, u, R = G.EJE_OJO[l]
    def q3(x, y, r): x, y = math.radians(x), math.radians(y); return c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r
    return q3, (c, n, s, u, R)
def ojo(m, sg):
    """El ojo del boceto, más lo que hace falta para actuar: pupila redonda, párpado de abajo y ojos cerrados de gusto."""
    E2.ojo(m, sg); l = 'D' if sg > 0 else 'I'; q3, (c, n, s, u, R) = _tapa(m, l, sg); U1, U2 = tono('U1'), tono('U2'); k0 = .26 if not S['ella'] else .27; ps = lambda c_, n_: G.piel(c_, n_, .04, .5)
    ti = lambda x, y: s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x))
    x0, y0 = -sg*3.0, 0.0; m.pieza('PupilaG' + l, q3(x0, y0, R + .0180), 'Pupila' + l); m.loft([np.array([q3(x0 + 18.5*f*math.cos(a), y0 + 21*f*math.sin(a), R + .0180) for a in (2*math.pi*(k + .5)/20 for k in range(20))]) for f in (1, .76, .52, .28, .1)], U2, 'Piel', (False, True), .0, .0)
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0205; filas = []; xs = np.linspace(-56, 56, 17); k1 = lambda x: float(np.interp(abs(x), (0, 42, 56), (1, .985, .86)))
    for e, k in ((-29, 1.004), (-32, 1.014), (-37, 1.012), (-46, .996), (-58, .972), (-72, .930), (-86, .86)): filas.append([(lambda d: (c + d*rr*k*k1(x), d))(ti(x, e + .0052*x*x + x*sg*k0*.8)) for x in xs])
    tela(m, filas, .006, lambda uu, v, cc, nn: U1 if uu < .15 else mz(tono('K2'), tono('K1'), .5) if uu < .32 else ps(cc, nn), 'Piel', jit=.03)
    m.pieza('Feliz' + l, c, 'Cabeza', .002); R2 = R + .036; ta = [[(lambda d: (c + d*R2*(1 - .05*(abs(x)/46)**4), d))(ti(x, y)) for x in np.linspace(-46, 46, 15)] for y in np.linspace(42, -36, 10)]; tela(m, ta, .004, lambda uu, v, cc, nn: ps(cc, nn), 'Piel', jit=.03)
    q = [c + ti(x, y + x*sg*.16)*(R2 + .008) for x, y in linea([(-37, -14), (-27, -2), (-14, 7), (0, 10), (14, 7), (27, -2), (37, -14)], n=3)]; K = len(q); m.tubo(q, [.007 + .0115*math.sin(math.pi*(i + .5)/K) for i in range(K)], U2, 'Piel', n=6, jit=0)
    if S['ella']:
        for x, a in ((26, .3), (34, .55), (41, .8)): d = ti(sg*x, -1 - (x - 22)*.62 + x*.16); m.mechon(c + d*(R2 + .006), uni(s*sg*(.6 + a*.5) - u*(.35 - a*.5) + d*.25), .080, .0110, .0080, U1, U2, arriba=d, dobla=u*.3, quilla=.7, mat='Piel', jit=0, jit_p=0)
    p, nn = G.en_cara(m, sg*50, -20); m.pieza('Rubor' + l, p, 'Cabeza', .002); la = uni(np.cross(Y, nn)); up = np.cross(nn, la)                                                          # el rubor: tres rayitas sobre el pómulo
    for i in (-1, 0, 1): a = p + la*i*.034 + nn*.010; m.tubo([a - up*.020 - la*.008, a + up*.020 + la*.008], [.0085, .0085], rgb('#f0657c'), 'Piel', n=6, jit=0, aplana=.5)
def pliega_ceja(m):
    for l in 'DI': m.piezas['Ceja' + l]['pivote'] = G.EJE_OJO[l][0].copy()                                                # gira alrededor del ojo: así sube de verdad
def boca(m):
    """Los huesos del hocico y las comisuras, la raya de la boca, colmillos, dientes y lengua."""
    f = np.array(S['cabeza']); U1, K4 = tono('U1'), tono('K4'); bl = G.BLANCO; m.pieza('Mandibula', bisagra(), 'Cabeza'); ella = S['ella']
    for l, sg in (('D', 1), ('I', -1)): m.pieza('Hocico' + l, h_(sg*.060, -.050, .230), 'Cabeza'); m.pieza('Comisura' + l, h_(sg*.105, -.118, .170), 'Cabeza'); EJE_COM[l] = Z
    m.pieza('Labio', (0, 0, 0), G.NOMBRE); so = {1: .010, -1: .004}; m.trazo([G.recta(m, 0, y) for y in np.linspace(-.092, -.140, 6)], .0068, .0042, K4, 'Piel', lambda u: 1)
    for sg in (1, -1):
        s = so[sg]; L = [(0, -.138), (.022, -.150), (.050, -.156), (.080, -.150 + s*.5), (.106, -.136 + s), (.128, -.118 + s*1.5)]; P = [G.recta(m, sg*x, y) for x, y in linea(L, n=5)]; m.trazo([(p + n*.002, n) for p, n in P], .0088, .0060, U1, 'Piel', lambda u: 1.0 - .72*max(0, u - .3)/.7)
        for x, y in ((.052, -.082), (.078, -.074), (.066, -.100), (.094, -.094), (.082, -.116)): p, n = G.recta(m, sg*x, y); m.gema(p, n, .0052, .0024, K4, 'Piel', n=5)
    m.blandas['Labio'] = lambda X_: cuatro(*pesos_cuerpo(X_, np.zeros(len(X_))))
    for l, sg in (('D', 1), ('I', -1)):                                                                                  # los colmillos: finos, de gato
        p = h_(sg*.064, -.138, .322); m.pieza('Colmillo' + l, p, 'Hocico' + l); L_ = .078 if not ella else .062; m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .10*y) for t in (2*math.pi*(q + .5)/8 for q in range(8))]) for y, w in ((-.020, .0150), (.004, .0155), (L_*.45, .0120), (L_*.80, .0060), (L_, .0008))], bl, 'Piel', jit=.02, jit_p=.01)
    m.pieza('Dientes', h_(0, -.128, .330), 'Cabeza')
    for sg in (1, -1):
        for x, z in ((.010, .352), (.029, .347)): m.loft([biselada(h_(sg*x, -.128 - y, z), X, Z, .0080*f_, .0065*f_, .4) for y, f_ in ((-.008, 1), (.014, 1), (.021, .7))], bl, 'Piel', jit=.02)
        for z, L_ in ((.235, .034), (.185, .030)): m.gema(h_(sg*(.098 + (.235 - z)*.1), -.120, z), -Y, .014, L_, bl, 'Piel', n=6)
    m.pieza('DientesB', h_(0, -.160, .285), 'Mandibula')
    for sg in (1, -1): p = h_(sg*.046, -.160, .268); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0135), (.018, .0125), (.044, .0070), (.060, .0008))], bl, 'Piel', jit=.02); m.loft([biselada(h_(sg*.017, -.162 + y, .288), X, Z, .0125*f_, .0065*f_, .4) for y, f_ in ((-.008, 1), (.010, 1), (.017, .7))], bl, 'Piel', jit=.02)
    a, b = rgb('#e8687c'), rgb('#b23a56'); cl = lambda u, k, c, n: mz(a, b, .55) if abs(c[0]) < .014 and n[1] > .5 else mz(b, a, .75)
    m.pieza('Lengua0', h_(0, -.150, .070), 'Mandibula'); m.loft([ovalo(h_(0, y, z), X, Y, a_*f[0], b_, c_, n=12, p=2.3, fase=.5) for z, y, a_, b_, c_ in ((.030, -.152, .036, .014, .016), (.100, -.146, .052, .017, .018), (.170, -.146, .058, .017, .018), (.200, -.148, .054, .015, .015))], cl, 'Piel', jit=.03)
    m.pieza('Lengua1', h_(0, -.147, .180), 'Lengua0'); m.loft([ovalo(h_(0, y, z), X, Y, a_*f[0], b_, c_, n=12, p=2.3, fase=.5) for z, y, a_, b_, c_ in ((.162, -.147, .056, .015, .016), (.225, -.150, .053, .014, .014), (.268, -.154, .038, .011, .011), (.290, -.156, .016, .007, .007))], cl, 'Piel', jit=.03)
    m.pieza('Arrugas', h_(0, .040, .300), 'Cabeza', .002)
    for sg in (1, -1):
        for j, (y0, y1) in enumerate(((-.006, .022), (.026, .060), (.060, .094))): m.trazo([G.recta(m, sg*x, y0 + (y1 - y0)*t) for x, t in ((.016, 0), (.040, .40), (.064, .86), (.088, 1.0))], .0085 - .001*j, .0095, tono('K3'), 'Piel', lambda w: math.sin(math.pi*(.12 + .76*w)))
def bigotes(m):
    n0 = len(m.piezas['Cabeza']['caras']); E2.bigotes(m); C = m.piezas['Cabeza']['caras']; nu, m.piezas['Cabeza']['caras'] = C[n0:], C[:n0]; y0 = S['HC'][1] + .10
    for l, sg in (('D', 1), ('I', -1)): m.pieza('Bigotes' + l, h_(sg*.094, -.096, .335), 'Hocico' + l)
    arr = {id(c): c for c in nu}; L = {l: [] for l in 'DI'}; CE = {l: [] for l in 'DI'}
    for c in nu: q = c[0].mean(0); l = 'D' if q[0] > 0 else 'I'; (CE if q[1] > S['HC'][1] + .17 and abs(q[0]) < .30 else L)[l].append(c)
    for l in 'DI': m.piezas['Bigotes' + l]['caras'] += L[l]; m.piezas['Ceja' + l]['caras'] += CE[l]

# ------------------------------------------------------------------------------ la cola
N_COLA = 9
COLA = [V(0, .812, -.140), V(.010, .660, -.340), V(.110, .490, -.520), V(.330, .430, -.610), V(.560, .520, -.590), V(.700, .755, -.530), V(.710, 1.010, -.480), V(.790, 1.190, -.450)]
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
ANILLOS = ((.17, .021), (.29, .022), (.41, .022), (.53, .021), (.65, .021), (.77, .022), (.885, .024))
def radio_cola(u): return (1.0 if not S['ella'] else .86)*float(np.interp(u, (0, .04, .12, .30, .60, .85, 1), (.122, .110, .094, .079, .063, .053, .046)))
def cola(m):
    """Gruesa donde nace, con vueltas de piel y anillos de tinta; en la punta, el pincel, que se mece aparte y se infla con el susto."""
    f = curva_cola(); K = 108; X_ = [f(i/K) for i in range(K + 1)]; N = Z; M = []; pa = 'Cadera'; ella = S['ella']; Q1, Q3, K3 = tono('Q1'), tono('Q3'), tono('K3')
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    ro = lambda u: .0085*max(0, 1 - u*1.3)*max(0, math.sin(u*2*math.pi*19))**2 + .0022*max(0, math.sin(u*2*math.pi*31))**2*(u > .5); en = lambda u: min(abs(u - a) - w for a, w in ANILLOS); an = lambda i, e=0.0: ovalo(M[i][0], M[i][2], M[i][3], radio_cola(i/K) + ro(i/K) + e, radio_cola(i/K) + ro(i/K) + e, n=18, p=2.05, fase=.5); col = lambda u, j, c, n: mz(G.piel(c, n, .02, .8), K3, .10 + .12*(n[1] < 0) + .22*suave((u - .5)/.5))
    tinta = [en((i + .5)/K) < 0 or (i + .5)/K > .955 for i in range(K)]; i = 0
    while i < K:                                                                                                         # de a tramos: piel, tinta, piel…
        j = i
        while j < K and tinta[j] == tinta[i]: j += 1
        a, b = i, j; m.loft([an(q) for q in range(a, b + 1)], (lambda u, k, c, n: mz(Q3, Q1, min(1, max(0, .42 + .5*n[1])))) if tinta[i] else (lambda u, k, c, n, a=a, b=b: col((a + (b - a)*u)/K, k, c, n)), 'Tinta' if tinta[i] else 'Piel', (False, False), jit=.02); i = j
    ar = cKDTree(np.array(X_)); U = np.arange(K + 1)/K
    def pesos(P):
        u = U[ar.query(P)[1]]*N_COLA; W = np.zeros((len(P), N_COLA)); i = np.clip(np.floor(u).astype(int), 0, N_COLA - 1); t = u - i; n = np.arange(len(P)); a = np.where((t < .5) & (i > 0), .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < N_COLA - 1), .5*sm((t - .5)/.5), 0.0); W[n, i] = 1 - a - b; W[n, np.maximum(0, i - 1)] += a; W[n, np.minimum(N_COLA - 1, i + 1)] += b; return [f'Cola{k}' for k in range(N_COLA)], W
    m.blandas['PielCola'] = pesos; x, d, Sx, N_ = M[-1]; G_ = ((0, .55), (.14, .95), (.36, 1), (.62, .72), (.86, .30), (1, 0)); T0, T1 = Q1, rgb('#3fd6d0') if not ella else rgb('#ffa6dc'); k = 1.0 if not ella else .88
    for nombre, abre, lar in (('Pincel', 1.0, 1.0), ('PincelE', 2.3, 1.18)):                                                 # el del susto, todo parado
        m.pieza(nombre, JUNTAS[-1] - d*.03, f'Cola{N_COLA - 1}', 1.0 if abre == 1 else .002); az = random.Random(3)
        for j, (n_, ab, L_, w) in enumerate(((14, .78, .20, .038), (13, .56, .300, .042), (11, .32, .395, .043), (7, .14, .470, .042))):
            for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.045 - .012*j) + e*.014*k, uni(d + e*ab*1.5*abre), uni(d - e*ab*(.42 if abre == 1 else -.5)), e, L_*k*lar*az.uniform(.9, 1.1), w*k, w*.55*k, mz(Q3, tono('U1'), .2), mz(Q1, T1, .15 + .24*j), perfil=G_, mat='Pelo', ese=.25)

# ------------------------------------------------------------------------------ la tinta
def _donde(c):
    """A qué ranura vacía pertenece cada trazo de tinta."""
    y, x = c[1], abs(c[0])
    return 'sin_casco' if y > 1.66 else 'sin_armadura' if y > .915 or x > .36 else 'sin_pantalones' if y > .50 else 'sin_zapatos'
def tinta(m, R):
    """Lo que él tiene en vez de pelaje. A las rayas del boceto se suman las que abrazan el costado, el hombro, la clavícula por fuera y el muslo por delante: de frente se ve
    que siguen, y en el medio del pecho y de la panza no hay nada."""
    E0 = Postura0(m); E2.marcas(m, R, E0, ('lomo', 'miembros')); si = E2.Sitio(R, E0); k = 1.0 if not S['ella'] else .80; col = (tono('Q2'), tono('Q1')); luna = lambda u: math.sin(math.pi*min(1, max(0, u)))**1.1; cuna = lambda u: min(1, u*9 + .15)*max(0, 1 - u)**.75; T = lambda P, w, pf: E2.tinta(m, R, P, w*k, pf, col); tz = E2._trazo
    for sg in (1, -1):
        for y, a0, a1, w in ((1.166, 116, 56, .030), (1.066, 116, 50, .032), (.968, 116, 54, .029), (1.116, 110, 66, .009), (1.018, 108, 62, .010)): T(si.tronco(tz([(y + .030, sg*a0), (y + .006, sg*(a0*.6 + a1*.4)), (y - .004, sg*(a0*.25 + a1*.75)), (y + .012, sg*a1)], 22)), w, cuna)                       # los costados: en punta hacia adelante
        l = 'D' if sg > 0 else 'I'; h, c, w_, i, r, t = (E0.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie'))
        for t0, w0 in ((.16, .030), (.44, .026)): T(si.hueso(h, c, tz([(t0 + .10, 52), (t0 + .03, 16), (t0 - .04, -20), (t0 - .06, -46)], 20)), w0, cuna)                                                                                                                             # las del hombro siguen por delante
        for t0, w0, g1 in ((.24, .030, -14), (.50, .029, -20), (.76, .024, -22)): T(si.hueso(i, r, tz([(t0 + .07, 72), (t0 + .03, 42), (t0 - .02, 14), (t0 - .06, g1)], 22)), w0, cuna)          # y las del muslo
        for t0, w0 in ((.26, .026), (.50, .024)): T(si.hueso(r, t, tz([(t0 + .06, 70), (t0 + .02, 34), (t0 - .03, 0), (t0 - .05, -26)], 16)), w0, cuna)
    for q in m.piezas['Marcas']['caras']: q[3] = 'Tinta|' + _donde(q[0].mean(0)); m.mats.setdefault(q[3], m.mats['Tinta'])
    m.piezas['Marcas']['padre'] = G.NOMBRE; de_piel(m, 'Marcas')
    M_ = m.piezas.pop('Marcas'); m.orden.remove('Marcas'); m.piezas['Marcas'] = M_; m.orden.append('Marcas'); fn = m.blandas.pop('Marcas'); m.blandas['Marcas'] = fn
    n0 = m.orden[:]; E2_m = E2.marcas; m.piezas['Marcas0'] = m.piezas.pop('Marcas'); m.orden[m.orden.index('Marcas')] = 'Marcas0'; m.blandas['Marcas0'] = m.blandas.pop('Marcas'); E2_m(m, R, E0, ('cara',)); q = m.piezas['Marcas']; q['padre'] = G.NOMBRE; de_piel(m, 'Marcas', True)
    for c in q['caras']: c[3] = 'Tinta'

# ------------------------------------------------------------------------------ todo el cuerpo
MEDIOS = (('MedioHombro', 'Brazo', 'Hombro'), ('MedioCodo', 'Antebrazo', 'Brazo'), ('MedioIngle', 'Muslo', 'Cadera'), ('MedioRodilla', 'Canilla', 'Muslo'), ('MedioTobillo', 'Pie', 'Canilla'))
def cuerpo(m, h=.0125, hc=.0092):
    G.EJES_MANO.clear(); G.EJE_OJO.clear(); EJE_COM.clear(); S['masa'] = E2.Cabeza(); E2.esqueleto(m)
    for a, b, p in MEDIOS: [m.pieza(a + l, m.piezas[b + l]['pivote'].copy(), p + l if p != 'Cadera' else p) for l in 'DI']
    boca(m); G.nariz(m); [E2.oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, E2.ceja) for s in (1, -1)]; pliega_ceja(m); bigotes(m); E2.rosa(m); R = piel(m, h, hc); cola(m); tinta(m, R); return R
