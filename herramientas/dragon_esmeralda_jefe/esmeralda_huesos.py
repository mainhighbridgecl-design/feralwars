"""Cómo se mueve el Dragón Esmeralda. Una postura es un diccionario (lo que falta queda como en BASE); Actor(...).hornea la convierte en
la posición y el giro de cada hueso, con pies clavados, cuello de largo fijo que busca con la cabeza, y cola, orejas y alas con inercia.

  raiz=(x, z) rumbo      dónde está y hacia dónde mira (grados)        alza: altura (vuelo)   vuelo: (cabeceo, ladeo) del cuerpo en el aire
  cad=(x, y, z) cadg     cadera: corre y gira                           lomo=(cabeceo, giro, ladeo) repartido entre lomo y pecho
  cab=(x, y, z)          dónde va la nuca, en medidas del cuerpo parado; cabm=1: en medidas del mundo
  mira=(cabeceo, giro, ladeo)  hacia dónde apunta la cabeza             nuca: con qué fuerza se arquea el cuello; base=(sube, lado): por dónde sale del pecho
  boca, lengua           quijada en grados; lengua=(sube, lado)         ojos=(giro, sube)  parp=(D, I) cierre 0 a 1  ceja=(D, I) grados  oreja=(abre, cae)
  pies                   nombre -> (x, z, giro, alto, talón) en el mundo
  alas=dict(abre, sube, barre, tuerce, punta, infla)  o {'D': ..., 'I': ...}      cola=(sube, lado, curva, enrosca, onda, fase)
"""
import math, pickle, numpy as np
from forma import *

g_ = math.radians
def RX(a): c, s = math.cos(g_(a)), math.sin(g_(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def RY(a): c, s = math.cos(g_(a)), math.sin(g_(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def RZ(a): c, s = math.cos(g_(a)), math.sin(g_(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def giro(x=0, y=0, z=0): return RY(y) @ RX(x) @ RZ(z)          # x positivo = hacia abajo; y positivo = hacia su izquierda (D es +x)
def marco3(d, n): d = uni(d); n = np.asarray(n, float); n = uni(n - d*np.dot(n, d)); return np.stack([np.cross(n, d), n, d], 1)
def entre(a, b):
    """El giro más corto que lleva la dirección a hasta b."""
    a, b = uni(a), uni(b); v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -.9999: return eje(marco(a)[0], math.pi)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K/(1 + c)
def a_cuat(R):
    t = np.trace(R)
    if t > 0: s = math.sqrt(t + 1)*2; q = (s/4, (R[2, 1] - R[1, 2])/s, (R[0, 2] - R[2, 0])/s, (R[1, 0] - R[0, 1])/s)
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]: s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2])*2; q = ((R[2, 1] - R[1, 2])/s, s/4, (R[0, 1] + R[1, 0])/s, (R[0, 2] + R[2, 0])/s)
    elif R[1, 1] > R[2, 2]: s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2])*2; q = ((R[0, 2] - R[2, 0])/s, (R[0, 1] + R[1, 0])/s, s/4, (R[1, 2] + R[2, 1])/s)
    else: s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1])*2; q = ((R[1, 0] - R[0, 1])/s, (R[0, 2] + R[2, 0])/s, (R[1, 2] + R[2, 1])/s, s/4)
    return uni(np.array(q))
def de_cuat(q): w, x, y, z = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)], [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)], [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])
def mgiro(A, B, t):
    """Mezcla de giros. Acepta t fuera de 0..1 un poco."""
    a, b = a_cuat(A), a_cuat(B); c = np.dot(a, b)
    if c < 0: b, c = -b, -c
    if c > .9995: return de_cuat(uni(a*(1 - t) + b*t))
    w = math.acos(min(1, c)); return de_cuat((a*math.sin((1 - t)*w) + b*math.sin(t*w))/math.sin(w))

ALA = dict(abre=0.0, sube=0.0, barre=0.0, tuerce=0.0, punta=0.0, infla=.15, cierra=0.0)
BASE = dict(raiz=(0, 0), rumbo=0.0, alza=0.0, vuelo=(0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), lomo=(0, 0, 0), cab=(0, 5.55, 3.55), cabm=0.0, mira=(8, 0, 0), nuca=1.0, base=(30, 0), boca=2.0, lengua=(0, 0), ojos=(0, 0), parp=(0.0, 0.0), ceja=(0, 0), oreja=(0, 0),
            pies={}, alas=ALA, cola=(0, 0, 0, 0, 6, 0), pecho_=0.0, sueltos=0.0, latigo=0.0)
PIE0 = {'DD': (1.02, 1.25), 'DI': (-1.02, 1.25), 'TD': (.95, -1.90), 'TI': (-.95, -1.90)}

def _pie0(P, p):
    """Dónde queda un pie que nadie movió: debajo del cuerpo, esté donde esté."""
    r = P.get('raiz', (0, 0)); g = P.get('rumbo', 0); q = RY(g) @ V(PIE0[p][0], 0, PIE0[p][1]); return (q[0] + r[0], q[2] + r[1], g, 0, 0)
def mezcla(a, b, t):
    if t <= 0: return a
    if t >= 1: return b
    o = {}
    for k in set(a) | set(b):
        x, y = a.get(k, BASE.get(k)), b.get(k, BASE.get(k))
        if k == 'alas': x, y = alas2(x), alas2(y); o[k] = {s: {q: x[s][q]*(1 - t) + y[s][q]*t for q in ALA} for s in 'DI'}
        elif k == 'pies': o[k] = {p: tuple(np.asarray((x or {}).get(p) or _pie0(a, p), float)*(1 - t) + np.asarray((y or {}).get(p) or _pie0(b, p), float)*t) for p in PIE0 if (x or {}).get(p) or (y or {}).get(p)}
        elif isinstance(x, (tuple, list, np.ndarray)): o[k] = tuple(np.asarray(x, float)*(1 - t) + np.asarray(y, float)*t)
        else: o[k] = x*(1 - t) + y*t
    return o
def alas2(a):
    a = a or {}
    if 'D' in a or 'I' in a: return {s: {**ALA, **a.get(s, {})} for s in 'DI'}
    return {s: {**ALA, **a} for s in 'DI'}
SUAVES = dict(s=lambda u: u*u*(3 - 2*u), l=lambda u: u, a=lambda u: u**2.4, d=lambda u: 1 - (1 - u)**2.6, r=lambda u: 1 + 2.2*(u - 1)**3 + 1.2*(u - 1)**2, g=lambda u: u**1.6 if u < .5 else 1 - 1.0*(1 - u)**1.6*2**.6*.5*2 if False else u*u*(3 - 2*u), p=lambda u: 0.0)
def ks(t, *K):
    """Claves (segundo, valor[, forma]): s suave, l pareja, a acelera, d frena, r se pasa y vuelve. Valor: número, tupla o postura."""
    if t <= K[0][0]: return K[0][1]
    for a, b in zip(K, K[1:]):
        if t <= b[0]:
            u = (t - a[0])/max(1e-6, b[0] - a[0]); u = SUAVES[b[2] if len(b) > 2 else 's'](u); x, y = a[1], b[1]
            if isinstance(x, dict): return mezcla(x, y, u) if 0 < u < 1 else (x if u <= 0 else y if u == 1 else mezcla(x, y, .9999))
            if isinstance(x, (tuple, list)): return tuple(p*(1 - u) + q*u for p, q in zip(x, y))
            return x*(1 - u) + y*u
    return K[-1][1]
def camp(t, c, a): return math.cos(math.pi*.5*(t - c)/a)**2 if abs(t - c) < a else 0.0
def entra(t, a, b): u = min(1, max(0, (t - a)/max(1e-6, b - a))); return u*u*(3 - 2*u)
def pulso(t, a, b, c, d): return entra(t, a, b)*(1 - entra(t, c, d))
def sen(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))

class Actor:
    def __init__(s, datos='/tmp/esm_h.pkl'):
        d = pickle.load(open(datos, 'rb')) if isinstance(datos, str) else datos; s.H, s.NOM, s.EJE = d['H'], d['NOM'], d['EJE']; s.ix = {n: i for i, n in enumerate(s.NOM)}; s.p = {n: h['p'] for n, h in s.H.items()}; s.q = {n: h['q'] for n, h in s.H.items()}; H = s.H; s.NC = 8; s.NT = 14
        s.lcue = [np.linalg.norm(s.q[f'cuello{i}'] - s.p[f'cuello{i}']) for i in range(8)]; s.dcue = uni(s.q['cuello0'] - s.p['cuello0']); s.dcol = uni(s.q['cola0'] - s.p['cola0']); s.lcol = np.linalg.norm(s.q['cola0'] - s.p['cola0']); s.plega = s._plegada()
    def _plegada(s):
        """Giro de cada hueso del ala cuando está plegada como manto, respecto del pecho."""
        o = {}
        for l, g in (('D', 1), ('I', -1)):
            A = [s.p['ala0' + l], s.p['ala1' + l], s.p['ala2' + l], s.q['ala2' + l]]; nr = V(0, 1, 0)
            dirs = dict(ala0=(A[1] - A[0], V(.52*g, .36, -1.0), V(.75*g, .8, .1)), ala1=(A[2] - A[1], V(.17*g, -.26, 1.0), V(1.0*g, .40, -.05)), ala2=(A[3] - A[2], V(.10*g, -.80, .30), V(1.0*g, .15, 0)))
            for n, (d, f, nf) in dirs.items(): o[n + l] = marco3(f, nf) @ marco3(d, nr).T
            for d in range(4):
                for k in range(3): n = f'dedo{d}{k}'; r = s.q[n + l] - s.p[n + l]; f = V((.02 - .045*d - .02*k)*g, -.30 + .15*d - .04*k, -1.0); o[n + l] = marco3(f, V(1.0*g, .12 + .10*d, 0)) @ marco3(r, nr).T
        return o
    # ---------------------------------------------------------------- una postura
    def resuelve(s, P, mem=None, dt=1/30):
        P = {**BASE, **P}; ix = s.ix; n = len(s.NOM); R = np.tile(np.eye(3), (n, 1, 1)); X = np.zeros((n, 3)); p = s.p
        def pone(a, r, x): R[ix[a]] = r; X[ix[a]] = x
        def cuelga(a, pa, r): pone(a, r, X[ix[pa]] + R[ix[pa]] @ (p[a] - p[pa]))
        Rr = giro(0, P['rumbo'], 0); xr = V(P['raiz'][0], P['alza'], P['raiz'][1]); cen = V(0, 3.0, -.3); Rv = Rr @ giro(P['vuelo'][0], 0, P['vuelo'][1]); xv = xr + Rr @ cen - Rv @ cen
        pone('raiz', Rv, xv); c = P['cad']; cg = P['cadg']; Rc = Rv @ giro(*cg); pone('cadera', Rc, xv + Rv @ (p['cadera'] + V(*c))); lo = np.asarray(P['lomo'], float); r = Rc
        for a, pa, k in (('lomo1', 'cadera', .30), ('lomo2', 'lomo1', .35), ('pecho', 'lomo2', .35)): r = r @ giro(*(lo*k)); cuelga(a, pa, r)
        Rp, xp = R[ix['pecho']], X[ix['pecho']]
        # cabeza y cuello: curva de largo fijo entre el pecho y la nuca
        b0 = xp + Rp @ (p['cuello0'] - p['pecho']); mi = P['mira']; Rcab = Rr @ giro(*mi); m = np.asarray(P['cab'], float); mund = P['cabm']; meta = (xr + Rr @ m)*(1 - mund) + m*mund; L = sum(s.lcue); v = meta - b0; d = np.linalg.norm(v); mx = L*.985
        if d > mx: meta = b0 + v*(mx/d)
        bp, by = P['base'][:2]; T0 = Rp @ V(math.cos(g_(bp))*math.sin(g_(by)), math.sin(g_(bp)), math.cos(g_(bp))*math.cos(g_(by))); T1 = Rcab @ uni(V(0, -.18, 1)); nu = P['nuca']
        def curva_(h): u = np.linspace(0, 1, 33)[:, None]; P1, P2 = b0 + T0*h*nu, meta - T1*h; return (1 - u)**3*b0 + 3*u*(1 - u)**2*P1 + 3*u*u*(1 - u)*P2 + u**3*meta
        lo_, hi = .02, 6.0
        for _ in range(16):
            h = (lo_ + hi)/2; q = curva_(h); lar = np.linalg.norm(np.diff(q, axis=0), axis=1).sum()
            if lar < L: lo_ = h
            else: hi = h
        C = curva_((lo_ + hi)/2); cu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); cu *= L/cu[-1]; ac = np.cumsum([0] + s.lcue); J = np.stack([np.interp(ac, cu, C[:, k]) for k in range(3)], 1); r = Rp; ro = mi[2]
        for i in range(8):
            d_ = uni(J[i + 1] - J[i]); r = entre(r @ s.dcue, d_) @ r; f = (i + 1)/8; r2 = r
            quiere = Rcab @ V(1, 0, 0); q = r @ V(1, 0, 0); qq = uni(quiere - d_*np.dot(quiere, d_)); a = math.atan2(np.dot(np.cross(q, qq), d_), np.dot(q, qq)); r2 = eje(d_, a*f**1.5) @ r; pone(f'cuello{i}', r2, J[i])
        pone('cabeza', Rcab, J[8]); xc = J[8]
        def decab(a, r): pone(a, Rcab @ r, xc + Rcab @ (p[a] - p['cabeza']))
        decab('mandibula', RX(P['boca'])); r = R[ix['mandibula']]
        for i in range(3): r = r @ giro(-P['lengua'][0]/3 - min(P['boca'], 30)*.10, P['lengua'][1]/3, 0); cuelga(f'lengua{i}', 'mandibula' if i == 0 else f'lengua{i-1}', r)
        for k, (l, g) in enumerate((('D', 1), ('I', -1))):
            nn, a, u = s.EJE[l]; decab('ojo' + l, eje(V(0, 1, 0), g_(P['ojos'][0])) @ eje(a*g, -g_(P['ojos'][1])*1)); ci = P['parp'][k]; decab('parpS' + l, eje(a, g_(30*ci)*s._sg(a, nn, u))); decab('parpI' + l, eje(a, -g_(20*ci)*s._sg(a, nn, u)))
            decab('ceja' + l, RX(P['ceja'][k]*.6) @ RZ(-P['ceja'][k]*g*.8)); ab, ca = P['oreja'][:2]; decab('oreja' + l, giro(ca, -ab*g, 0))
        # patas
        for q, l, g, dela in (('DD', 'D', 1, True), ('DI', 'I', -1, True), ('TD', 'D', 1, False), ('TI', 'I', -1, False)): s._pata(q, l, g, dela, P, R, X, Rr, xr, Rp, Rc)
        # cola con inercia
        sb, la, cv, en, on, fa = P['cola']; r = Rc; tr = P['alza'] < .3; xq = X[ix['cadera']] + Rc @ (p['cola0'] - p['cadera'])
        for i in range(s.NT):
            f = i/(s.NT - 1); a = math.sin(fa - i*.42)*on*(.25 + f)*.16; bv = math.cos(fa*.7 - i*.36)*on*.05*(.3 + f); loc = giro((-sb*.42 if i < 3 else 0) + (-cv)*(1/s.NT) + bv, la*(.16 if i < 4 else .065) + en/s.NT*(.5 + f) + a, 0); r = r @ loc; quiere = r @ s.dcol
            if mem is not None:
                k = f'c{i}'; act, vel = mem.get(k, (quiere, np.zeros(3))); fz = (260*(1 - f)**1.6 + 34)*(1 + 9*P['latigo']); am = 2*math.sqrt(fz)*.62; sub = 4
                for _ in range(sub): ac_ = (quiere - act)*fz - vel*am; vel = vel + ac_*dt/sub; act = uni(act + vel*dt/sub)
                mem[k] = (act, vel); quiere = act
            rad = .50*(1 - f)**.95 + .07
            if tr:                                               # la cola descansa en el piso, no lo atraviesa
                fin = xq + quiere*s.lcol; 
                if fin[1] < rad: quiere = uni(V(quiere[0], 0, quiere[2]))*math.sqrt(max(0, 1 - min(1, abs((rad - xq[1])/s.lcol))**2)) + V(0, np.clip((rad - xq[1])/s.lcol, -1, 1), 0); quiere = uni(quiere)
            r = entre(r @ s.dcol, quiere) @ r; pone(f'cola{i}', r, xq); xq = xq + quiere*s.lcol
        s._alas(P, R, X, Rp, xp, mem, dt); return R, X
    @staticmethod
    def _sg(a, n, u): return 1.0 if np.dot(np.cross(a, u), n) > 0 else -1.0
    def _pata(s, q, l, g, dela, P, R, X, Rr, xr, Rp, Rc):
        ix, p = s.ix, s.p; f = P['pies'].get(q)
        if f is None: b = PIE0[q]; w = xr + Rr @ V(b[0], 0, b[1]); f = (w[0], w[2], P['rumbo'], 0, 0)
        x, z, yaw, alto, tal = f; Rf = giro(0, yaw, 0); su = P['sueltos']
        if dela: a, b, c, h, e, base, pb = 'brazo' + l, 'codo' + l, 'mano' + l, 'garra' + l, 'hombro' + l, Rp, 'pecho'
        else: a, b, c, h, e, base, pb = 'muslo' + l, 'canilla' + l, 'talon' + l, 'pie' + l, None, Rc, 'cadera'
        if e: xe = X[ix[pb]] + base @ (p[e] - p[pb]); 
        A = X[ix[pb]] + base @ (p[a] - p[pb]); nud = V(x, alto + p[h][1], z)                     # nudillos en el piso
        Rh = Rf @ RX(tal); muñ = nud + Rh @ (p[c] - p[h])
        if su > 0:                                               # colgando en vuelo
            cu = xr*0 + A + base @ (V(.02*g, -.78, .22) if dela else V(.12*g, -.55, -2.15)); muñ = mz(muñ, cu, su); Rh = mgiro(Rh, base @ RX(50 if dela else 104), su); nud = muñ + Rh @ (p[h] - p[c])
        if e:                                                    # la paleta acompaña al brazo
            v = uni(muñ - A); re = uni(base @ (p[c] - p[a])); Re = mgiro(np.eye(3), entre(re, v), .30) @ base; R[ix[e]] = Re; X[ix[e]] = xe; A = xe + Re @ (p[a] - p[e])
        L1, L2 = np.linalg.norm(p[b] - p[a]), np.linalg.norm(p[c] - p[b]); v = muñ - A; d = np.linalg.norm(v); d2 = min(d, (L1 + L2)*.995)
        if d > d2: muñ = A + v*(d2/d); nud = muñ + Rh @ (p[h] - p[c])
        u = uni(muñ - A); polo = base @ (V(.25*g, .0, -1) if dela else V(.42*g, .15, 1)); polo = uni(polo - u*np.dot(polo, u)); ca = np.clip((L1*L1 + d2*d2 - L2*L2)/(2*L1*max(d2, 1e-4)), -1, 1); k = A + u*L1*ca + polo*L1*math.sqrt(1 - ca*ca)
        for n_, x0, x1, r0 in ((a, A, k, p[b] - p[a]), (b, k, muñ, p[c] - p[b])): lado = Rf @ V(1, 0, 0); la0 = V(1, 0, 0); f0 = uni(r0); m0 = np.stack([uni(la0 - f0*np.dot(la0, f0)), np.cross(f0, uni(la0 - f0*np.dot(la0, f0))), f0], 1); f1 = uni(x1 - x0); l1 = np.cross(polo, u); l1 = l1 if np.dot(l1, lado) > 0 else -l1; l1 = uni(l1 - f1*np.dot(l1, f1)); m1 = np.stack([l1, np.cross(f1, l1), f1], 1); R[ix[n_]] = m1 @ m0.T; X[ix[n_]] = x0
        R[ix[c]] = entre(Rh @ (p[h] - p[c]), nud - muñ) @ Rh; X[ix[c]] = muñ; Rg = Rf if su <= 0 else mgiro(Rf, base @ RX(64 if dela else 142), su); R[ix[h]] = Rg if tal >= 0 or su > 0 else Rf @ RX(tal); X[ix[h]] = nud
    def _alas(s, P, R, X, Rp, xp, mem, dt):
        ix, p = s.ix, s.p; A = alas2(P['alas'])
        for l, g in (('D', 1), ('I', -1)):
            w = A[l]; ab, su, ba, tu, pu, inf, ci = (w[k] for k in ('abre', 'sube', 'barre', 'tuerce', 'punta', 'infla', 'cierra'))
            if mem is not None:                                  # la punta llega después que el hombro
                k = 'a' + l; a1, v1 = mem.get(k, (su, 0.0)); fz = 95
                for _ in range(4): v1 += ((su - a1)*fz - v1*2*math.sqrt(fz)*.75)*dt/4; a1 += v1*dt/4
                mem[k] = (a1, v1); pu = pu + (a1 - su)*.85; inf = inf + np.clip(v1*.0022, -.9, .9)
            Rfl = RY(-ba*g) @ RZ(su*g) @ RX(tu); Rpu = RZ(pu*g*.5); e = max(0.0, min(1.0, ab)); e0, e1, e2 = entra(e, 0, .75), entra(e, .08, .95), entra(e, .15, 1.0)
            x = xp + Rp @ (p['ala0' + l] - p['pecho']); Ra = {}
            for n, k, fl in (('ala0', e0, Rfl), ('ala1', e1, Rfl @ Rpu), ('ala2', e1, Rfl @ Rpu @ Rpu)): Ra[n] = Rp @ mgiro(s.plega[n + l], fl, k); R[ix[n + l]] = Ra[n]; X[ix[n + l]] = x; nx = {'ala0': 'ala1', 'ala1': 'ala2'}.get(n); x = x + Ra[n] @ (p[nx + l] - p[n + l]) if nx else x
            for d in range(4):
                xx = X[ix['ala2' + l]] + Ra['ala2'] @ (p[f'dedo{d}0{l}'] - p['ala2' + l]); ciz = RY(ci*g*(8 + 20*d)*-1)
                for k in range(3): n = f'dedo{d}{k}{l}'; fl = Rfl @ Rpu @ Rpu @ RZ(pu*g*(.30 + .35*k)) @ ciz; r = Rp @ mgiro(s.plega[n], fl, e2); R[ix[n]] = r; X[ix[n]] = xx; xx = xx + r @ (s.q[n] - p[n])
            for v in range(4):
                for k in range(3):
                    n = f'vela{v}{k}{l}'; a = f'dedo{v}{k}{l}'; ra, xa = R[ix[a]], X[ix[a]] + R[ix[a]] @ (p[n] - p[a])
                    if v < 3: b = f'dedo{v+1}{k}{l}'; rb, xb = R[ix[b]], X[ix[b]] + R[ix[b]] @ (p[n] - p[b])
                    else: b = ('pecho', 'pecho', 'lomo1')[k]; rb, xb = R[ix[b]], X[ix[b]] + R[ix[b]] @ (p[n] - p[b])
                    r = mgiro(ra, rb, .5); nn = r @ V(0, 1, 0); R[ix[n]] = r; X[ix[n]] = (xa + xb)/2 + nn*inf*(.95 if v == 3 else .75)*(1.1 - .25*k)*((.04 + .96*e*e) if v == 3 else (.35 + .65*e))
    # ---------------------------------------------------------------- una acción entera
    def hornea(s, f, dur, fps=24, calienta=1.0, t0=0.0):
        """f(t) -> postura. Devuelve R (n, huesos, 3, 3) y X (n, huesos, 3). Antes de empezar simula un rato para que la cola llegue en movimiento."""
        n = int(round(dur*fps)); mem = {}; dt = 1/fps; Rs, Xs = [], []
        for i in range(-int(calienta*fps), n): r, x = s.resuelve(f(t0 + max(0, i)*dt if i < 0 else t0 + i*dt), mem, dt); (Rs.append(r), Xs.append(x)) if i >= 0 else None
        return np.array(Rs, np.float32), np.array(Xs, np.float32)

def viste(g, R, X, piv):
    """Lleva los vértices de un grupo a su lugar con los huesos."""
    P = g['P']; o = np.zeros_like(P); J, W = g['J'], g['W']; A = np.asarray(R, float); B = np.asarray(X, float) - np.einsum('nij,nj->ni', A, piv)
    for k in range(J.shape[1]):
        w = W[:, k]; q = w > 1e-5
        if not q.any(): continue
        j = J[q, k]; o[q] += w[q, None]*(np.einsum('nij,nj->ni', A[j], P[q]) + B[j])
    return o
