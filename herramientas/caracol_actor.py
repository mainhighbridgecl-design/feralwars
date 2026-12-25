"""Actuación del Caracol ermitaño: un cuerpo sin huesos de verdad, con una casa encima, dos bigotes que son sus manos y una inquilina.

Una postura es un diccionario; lo que no se nombra queda como en BASE:

    raiz=(x, y, z) girar=(x, y, z) eje=(0, .3, 0)     todo el cuerpo
    pie=dict(onda, fase, estira, curva, colac, cola=(sube, lado), alza, achata)
                                                      la suela: onda de avance, largo, cuánto dobla adelante y atrás, latigazo de la cola, frente en alto
    tem=(x, y, z) temg=(x, y, z)                      el templo sobre el lomo (además se bambolea solo, con peso)
    suelto=None | lugar(...)                          el templo fuera del lomo: rodando, por el aire
    cab=(x, y, z) cabg=(x, y, z)                      la cabeza: cuánto se corre de su lugar (el cuello la sigue, por largo que sea) y cómo gira
    onda_c=(cuánto, fase) hunde=0..1                  cuello que ondula · cuánto se metió en la concha (0 afuera, 1 adentro)
    asoma=(D, I)                                      desde adentro, cuánto saca cada bigote por la puerta
    espia=0..1                                        encerrado, cuánto asoma la cabeza (chica) por la puerta
    tallos=((adelante, afuera, largo), (...))         los tallos de los ojos (D, I)
    mira parp bajo ceno feliz paz equis mareo agua pup cejas boca lengua cach      la cara
    bigotes={'D': br(p, d, ...) | toma(obj, h, yaw), 'I': ...}                    dónde va la punta y con qué dirección llega; lo que sobra se enrosca
    baston=lugar(...)                                 dónde está el bastón (el farol cuelga con su peso)
    puertas=(D, I)  cifra=0 | (0, 1, .5)  luces=(abajo, medio, arriba, corazón)  campana=grados  fatuo=tamaño
    ratito=dict(en=lugar, mira, yergue, arquea, cara, ojos, helecho, ...)
    fx={pieza: dict(p, g, s)}

"D" es +x. Grados en los giros (x positivo = adelante/abajo, y = hacia +x, z = ladeo). Medidas en bloques.
Con inercia: templo, cabeza y ojos, bigotes, barba, cejas, letrero, farol, campana, cuerda, flecos, calcetines, maleta y pañuelo.
"""
import math
import numpy as np
from caracol_formas import *
from blando import marco3
import actor
from actor import ks, seno, campana, lim, sube, pulso, lugar, mat, _lista, mezcla_giro, lleva, FORMA
import caracol as C, caracol_templo as T

def cadena(t, A, *pasos):
    """Pasa de un lugar (o una mano) a otro: cadena(t, A, (desde, hasta, B), ...). Como la de actor.py, pero el mismo lugar se puede repetir en la lista (allá la segunda vez salta)."""
    for i in range(len(pasos) - 1, -1, -1):
        a, b, B = pasos[i]
        if t >= b: return B
        if t > a: w = suave((t - a)/(b - a)); return [(q*(1 - w), l) for q, l in _lista(pasos[i - 1][2] if i else A)] + [(q*w, l) for q, l in _lista(B)]
    return A
NB, LB, NC, NP = C.NB_, C.LB, C.NC_, C.NP_
CUM = np.linspace(0, LB, NB); GR = np.array([C.GB(t) for t in np.linspace(0, 1, NB)])
X_, Y_, Z_ = X, Y, Z
PORT = T.PORTAL; PREST = C.HC + V(0, -.075, -.050)          # portal y base de la cabeza en reposo
ZPIE = np.array([C.pie_z(i) for i in range(NP)]); IA = (T.CEN[2] - C.Z0)/(C.Z1 - C.Z0)*(NP - 1)          # en qué hueso del pie va parado el templo

BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .30, 0), pie=dict(), tem=(0, 0, 0), temg=(0, 0, 0), temf=1.0, suelto=None, cab=(0, 0, 0), cabg=(0, 0, 0), cabs=1.0, onda_c=(0, 0), hunde=0.0, asoma=(0, 0), espia=0.0, respira=.3, tallos=((0, 0, 1), (0, 0, 1)),
            mira=(0, 0), parp=(.35, .35), bajo=(.2, .2), ceno=(0, 0), feliz=0.0, paz=0.0, equis=0.0, mareo=0.0, agua=0.0, pup=1.0, cejas=((0, 0), (0, 0)), boca=0.0, lengua=0.0, cach=1.0,
            bigotes=None, baston=None, farolg=(0, 0, 0), puertas=(118, 118), cifra=0, luces=(1, 1, 1, 1), campana=0.0, fatuo=1.0, ratito={}, viento=0.0, fx={}, final=None)
PIE0 = dict(onda=.18, fase=0.0, estira=1.0, curva=0.0, colac=0.0, cola=(0, 0), alza=0.0, achata=1.0)
BR0 = dict(p=(0, 0, 0), d=(0, 0, 1), g=NB - 1.0, en='cuerpo', sal=(.86, -.34, .40), rizo=28.0, eje=None, onda=.010, hz=.35, fase=0.0, fija=.45, toma=None, h=0.0, yaw=0.0, giro=1.0, r=.021, largo=1.0)
def br(p, d=(0, 0, 1), g=NB - 1.0, **k):
    """Punta (o la coyuntura g) en p, llegando con dirección d. en = 'cuerpo', 'cabeza', 'mundo', 'templo'... · rizo: grados por tramo de lo que sobra · fija: cuánto manda la postura sobre el resorte."""
    q = dict(BR0); q.update(p=p, d=d, g=g)
    for a in k: assert a in BR0, a
    q.update(k); return q
def toma(obj='Baston', h=0.0, yaw=0.0, **k):
    """Le da la vuelta al mango de algo a la altura h; yaw = por qué lado llega (0 = +z del objeto)."""
    q = dict(BR0); q.update(toma=obj, h=h, yaw=yaw, g=NB - 5.0, fija=.62, onda=.006); q.update(k); return q
RT0_ = dict(en=None, mira=(0, 0), yergue=0.0, arquea=0.0, cara='risa', ojos='abre', helecho=0.0, onda=1.0, tam=1.0, maleta=1.0, tallos=(0, 0), pup=1.0, late=1.0)
def en_techo(u, t, mira=0.0, sube_=.066, s=1.0):
    """Un lugar sobre las tejas para Ratito: u = vuelta de la espiral, t = 0 en el alero, 1 en la cumbrera; mira = grados desde «hacia afuera»."""
    p, n = T.techo(u, t, sube_); o = T.dirr(T.fi(u)); f = uni(o - n*np.dot(o, n)); f = eje_giro(n, math.radians(mira)) @ f; return lugar('templo', tuple(p), np.column_stack([np.cross(n, f), n, f]), s)
RT_CASA = en_techo(.170, .34, 16, s=1.32)
def _bigotes0():
    return dict(D=toma('Baston', 0.0, 200), I=br((-.330, .405, .700), (-.55, -.10, .75), 9.0, rizo=33.0, eje=(-.35, 0, -1), fija=.30))
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    for a in ('pie', 'ratito', 'bigotes'):
        if a in k and b is not None and isinstance(b.get(a), dict): k = dict(k, **{a: {**b[a], **k[a]}})
    p.update(k); return p

# ------------------------------------------------------------------------------ de postura en postura
def mezcla(a, b, w):
    """Entre dos valores de una postura, sean lo que sean."""
    if w <= 0: return a
    if w >= 1: return b
    if isinstance(a, dict) and isinstance(b, dict):
        if 'en' in a and 'en' in b and ('p' in a or 'toma' in a): return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)]
        if 'raiz' in a: a, b = _entera(a), _entera(b)
        return {k: mezcla(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if isinstance(a, list) or isinstance(b, list): return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)] if a is not None and b is not None else (a if w < .5 else b)
    if a is None or b is None or isinstance(a, str) or isinstance(b, str) or callable(a) or callable(b): return a if w < .5 else b
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(mezcla(x, y, w) for x, y in zip(a, b))
    if isinstance(a, tuple) or isinstance(b, tuple): return a if w < .5 else b
    return np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w if isinstance(a, np.ndarray) or isinstance(b, np.ndarray) else a*(1 - w) + b*w
def _entera(p): return dict(p, pie={**PIE0, **p.get('pie', {})}, ratito={**RT0_, **p.get('ratito', {})})          # lo que una postura no dice vale lo de siempre: así al mezclar no salta
def _pares(L): return [(1.0, L)] if isinstance(L, dict) else [q for q in L if q[0] > 1e-4]
ANTES = dict(pie=.05, tem=.0, temg=.0, cab=.03, cabg=.0, tallos=-.05, mira=.07, parp=.06, cejas=.04, bigotes=-.02, baston=-.02, ratito=-.05, boca=.03)          # lo que arranca antes (+) o después (-): el cuerpo empuja, la cabeza sigue y los ojos llegan al final
def sec(t, *K, antes=ANTES):
    """De postura en postura: K = (segundo, postura[, forma]). forma: s suave, l pareja, a acelera, d frena, r se pasa y vuelve, R rebota, p salta."""
    out = {}; K = [(q[0], _entera(con(None, **q[1])), *q[2:]) for q in K]
    for c in {k for q in K for k in q[1]}:
        if c in ('fx', 'final'): continue
        u = t + antes.get(c, 0.0); v = lambda q: q[1].get(c, BASE.get(c))
        if u <= K[0][0]: out[c] = v(K[0]); continue
        if u >= K[-1][0]: out[c] = v(K[-1]); continue
        i = 0
        while K[i + 1][0] <= u: i += 1
        w = FORMA[K[i + 1][2] if len(K[i + 1]) > 2 else 's']((u - K[i][0])/(K[i + 1][0] - K[i][0])); a, b = v(K[i]), v(K[i + 1])
        out[c] = _pasa(a, b, w)
    return con(None, **out)
def _pasa(a, b, w):
    """Como mezcla, pero deja que las formas elásticas se pasen de largo (w fuera de 0 a 1) en los números."""
    if 0 <= w <= 1: return mezcla(a, b, w)
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(_pasa(x, y, w) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict) and not ('en' in a or 'en' in b or 'toma' in a): return {k: _pasa(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a*(1 - w) + b*w
    return mezcla(a, b, lim(w))

# ------------------------------------------------------------------------------ el cuerpo
class Actor:
    T = None
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.luz = {}
        for n in m.orden:
            if n.startswith('Luz'): s.luz.setdefault({'0': 0, '1': 1, '2': 2, '5': 3}[n[3]], []).append(n)
        s.d_cue = np.array([uni(C.JC[min(i + 1, NC - 1)] - C.JC[max(i - 1, 0)]) for i in range(NC)]); s.f_cue = np.linspace(0, 1, NC)
        s.lat = {l: np.cross(marco(C.BIGD[l], Y)[1], C.BIGD[l]) for l in 'DI'}; s.seg_c = np.linalg.norm(np.diff(C.JC, axis=0), axis=1)
        s.Bd = {l: (C.TALLO[l][0], C.EC[l]) for l in 'DI'}
        s.pt0 = [C.TALLO[l][0] + C.TALLO[l][1]*C.LT for l in 'DI']
    # ---- espacios
    def en(s, en):
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'cuerpo': return s.R0, lambda p: s.o0 + s.R0 @ np.asarray(p, float)          # medidas de la pose de reposo, siguiendo al cuerpo
        if en == 'suelo': return s.Rs, lambda p: s.os + s.Rs @ np.asarray(p, float)          # el piso donde está parado, solo con su rumbo
        if en in ('D', 'I'): Q = s.ant.get('big' + en); o, F = (Q if Q is not None else (s.pos['Cabeza'], s.W['Cabeza'])); return F, lambda p: o + F @ np.asarray(p, float)          # la punta de un bigote: y a lo largo
        n = dict(templo='Templo', cabeza='Cabeza', baston='Baston', farol='Farol', campana='Campana', ratito='Ratito', letrero='Letrero').get(en, en)
        R, o = (s.W[n], s.pos[n]) if n in s.W else s.ant.get(n, (np.eye(3), s.P[n])); q = s.P[n]; return R, lambda p: o + R @ (np.asarray(p, float) - q)
    def lugar(s, L):
        L = _pares(L); tot = sum(w for w, _ in L); p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L: Rw, f = s.en(l['en']); w = w/tot; p = p + f(l['p'])*w; e += l['s']*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e
    def pon(s, n, R=None, dt=(0, 0, 0)):
        pa = s.padre[n]; k = s.K.get(pa, 1.0); s.W[n] = s.W[pa] if R is None else s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (k*(s.P[n] - s.P[pa] + np.asarray(dt, float))); s.K[n] = k

    # ---- postura sin inercia
    def resolver(s, p, t=0.0):
        P = s.P; no = s.m.nombre; s.W, s.pos, s.S, s.K = {no: np.eye(3)}, {no: np.zeros(3)}, {}, {no: 1.0}; W, pos, S, K = s.W, s.pos, s.S, s.K; s.p = p
        s.R0 = R = mat(p['girar']); ej = np.asarray(p['eje'], float); s.o0 = np.asarray(p['raiz'], float) + ej - R @ ej; f = R @ Z_; yaw = math.atan2(f[0], f[2]) if math.hypot(f[0], f[2]) > .2 else 0.0; s.Rs = ry(yaw); s.os = V(*s.o0)*V(1, 0, 1); h = s.h = lim(p['hunde']); b = p['respira']
        s.es = lim(p['espia']); s.hc = sube(h, 0, .62)*(1 - .40*s.es); s.hp = sube(h, .50, .97); s.ho = h > .985 and s.es < .02          # cabeza y cuello primero; el pie al final; ho: ya no se ve
        s._pie(p, t); s._templo0(p); return s

    def _pie(s, p, t):
        q = dict(PIE0); q.update(p['pie']); n = NP; W, pos, S = s.W, s.pos, s.S; dz = (C.Z1 - C.Z0)/(n - 1); en = 1 - .93*s.hp; k = np.array([q['estira']*(1 + .42*q['onda']*math.cos(TAU*(q['fase'] - i/4.2))) for i in range(n)])*en
        up = np.array([q['onda']*.030*(1 + math.sin(TAU*(q['fase'] - i/4.2))) for i in range(n)])*en; yw = np.zeros(n); pi = np.zeros(n)
        for i in range(n):
            d = i - IA; yw[i] = q['curva']*max(0, d)/(n - 1 - IA) - q['colac']*max(0, -d)/IA - q['cola'][1]*max(0, (2.9 - i)/2.9)**1.2; pi[i] = q['cola'][0]*max(0, (3.1 - i)/3.1)**1.1 - q['alza']*max(0, (i - 6.2)/2.8)**1.3
        Q = np.zeros((n, 3)); ia = int(IA); f = IA - ia; base = V(0, .05, T.CEN[2]); D = [ry(math.radians(yw[i])) @ rx(math.radians(pi[i])) @ Z_ for i in range(n)]
        Q[ia] = base - D[ia]*dz*k[ia]*f; [Q.__setitem__(i, Q[i - 1] + (D[i - 1] + D[i])/2*dz*(k[i - 1] + k[i])/2) for i in range(ia + 1, n)]; [Q.__setitem__(i, Q[i + 1] - (D[i + 1] + D[i])/2*dz*(k[i + 1] + k[i])/2) for i in range(ia - 1, -1, -1)]
        s.apr = float(q['achata']); br_ = 1 + .010*p['respira']
        for i in range(n):
            nm = f'Pie{i}'; kk = max(.05, k[i]); W[nm] = s.R0 @ ry(math.radians(yw[i])) @ rx(math.radians(pi[i])); x = Q[i].copy(); x[1] = (x[1] - .05) + .05*s.apr*en + up[i]; pos[nm] = s.o0 + s.R0 @ x; an = kk**-.32 if en > .5 else en; S[nm] = np.array([an*br_, s.apr*(kk**-.30 if en > .5 else en)*br_, kk if en > .5 else en]); S[nm] = np.ones(3)*.002 if s.ho else S[nm]; s.K[nm] = 1.0
        s.Qp = Q; s.yf = yw[-1]

    def _templo0(s, p):
        """Dónde quiere estar el templo (después el resorte lo hace pesar)."""
        ba = V(0, -T.CEN[1]*.94*sube(s.h, .56, .92) + .16*(s.apr - 1), 0); s.pos['Templo'] = s.o0 + s.R0 @ (T.CEN + ba + np.asarray(p['tem'], float)); s.W['Templo'] = s.R0 @ giro(*p['temg']); s.K['Templo'] = 1.0
        if p['suelto'] is not None: q, R, e = s.lugar(p['suelto']); s.pos['Templo'], s.W['Templo'] = q, R; s.K['Templo'] = e; s.S['Templo'] = np.ones(3)*e

    def cuello(s, p, t, lag=0.0):
        """Cuello, ropa y cabeza: la cabeza va a su lugar y el cuello la sigue, repartiendo el estirón."""
        P, W, pos, S = s.P, s.W, s.pos, s.S; h = s.hc; Rh = s.R0 @ mat(p['cabg']); x0 = PREST + np.asarray(p['cab'], float) + V(0, .006*p['respira'], 0) + lag
        dentro = PORT - T.EP*.10 + V(0, -.02, 0) + V(0, -T.CEN[1]*.94*sube(s.h, .56, .92), 0); umbral = PORT + T.EP*.16 + V(0, .02, 0) + V(0, -T.CEN[1]*.94*sube(s.h, .56, .92), 0); x = x0 if h <= 0 else curva([(0, x0), (.55, umbral), (1.0, dentro)], h); Rh = mezcla_giro(Rh, s.R0, sube(h, .1, .7)); disp = x - PREST; far = lim((np.linalg.norm(disp) - .10)/.5); am, fa = p['onda_c']
        J = np.zeros((NC, 3)); Jr = np.zeros((NC, 3)); cor = disp*(min(1, .26/max(1e-6, np.linalg.norm(disp))) if h <= 0 else 1); ln = uni(disp) if np.linalg.norm(disp) > .05 else Z_
        for j in range(NC):
            f = s.f_cue[j]; w = suave(f)*(1 - far) + f*far; J[j] = C.JC[j] + disp*w + (np.cross(ln, X_)*math.sin(TAU*(1.5*f - fa)) + X_*.6*math.cos(TAU*(1.5*f - fa)))*am*math.sin(math.pi*f); Jr[j] = C.JC[j] + cor*suave(f)
        if h <= 0 and far > 0:          # estirón largo: sube por dentro de la túnica, sale por arriba y recién ahí se va
            i6 = 6; cc = Jr[i6]; fin = J[-1]; hh = np.linalg.norm(fin - cc); U = np.linspace(0, 1, 19)[:, None]; ta = uni(uni(Jr[7] - Jr[5])*.62 + uni(fin - cc)*.38)*hh*.95; tb = uni(uni(fin - cc)*.75 + ln*.45)*hh*.85
            c2 = (2*U**3 - 3*U**2 + 1)*cc + (3*U**2 - 2*U**3)*fin + (U**3 - 2*U**2 + U)*ta + (U**3 - U**2)*tb; Q = np.concatenate([Jr[:i6], c2]); A = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); L1 = A[i6]; sj = np.concatenate([L1*np.array([0, .40, .80]), L1 + (A[-1] - L1)*np.linspace(.03, 1, NC - 3)]); Jf = np.stack([np.interp(sj, A, Q[:, i]) for i in range(3)], 1)
            a_ = np.sin(math.pi*np.clip((sj - L1)/(A[-1] - L1), 0, 1))[:, None]; f_ = np.linspace(0, 1, NC)[:, None]; Jf += (np.cross(ln, X_)[None]*np.sin(TAU*(1.5*f_ - fa)) + X_[None]*.6*np.cos(TAU*(1.5*f_ - fa)))*am*a_; w_ = suave(min(1, far*1.5)); J = J*(1 - w_) + Jf*w_
        yawh = math.atan2(*(s.R0.T @ Rh @ Z_)[[0, 2]]); esc_ = 1 - .52*sube(h, .15, .75)
        for nom, Q, largo in (('Cuello', J, True), ('Ropa', Jr, False)):
            Q = s.o0 + Q @ s.R0.T
            for j in range(NC):
                d = uni(Q[min(j + 1, NC - 1)] - Q[max(j - 1, 0)]); R1 = s.R0 @ s._arco(s.d_cue[j], s.R0.T @ d); R1 = eje_giro(d, yawh*suave(s.f_cue[j])) @ R1; nm = f'{nom}{j}'; W[nm] = R1; pos[nm] = Q[j]; s.K[nm] = 1.0
                a, b_ = max(0, j - 1), min(NC - 1, j + 1); k = np.linalg.norm(Q[b_] - Q[a])/np.linalg.norm(C.JC[b_] - C.JC[a]) if largo else 1.0; an = max(.40, min(1.25, k**-.42)) if largo else 1.0; k = max(.25, k); S[nm] = np.array([an, k, an])*(1, 1, 1) if h <= 0 else np.array([an*esc_, k, an*esc_]) if largo else np.array([esc_, max(.3, 1 - .75*h), esc_])
                if s.ho: S[nm] = np.ones(3)*.002
        e = p['cabs']*(1 - .50*sube(h, .15, .70)); e = .002 if s.ho else e; W['Cabeza'] = Rh; pos['Cabeza'] = s.o0 + s.R0 @ x; s.K['Cabeza'] = e; S['Cabeza'] = np.ones(3)*e; b = p['respira']
        for n in ('Nariz', 'Flequillo', 'Hongos', 'MotaD', 'MotaI'): s.pon(n)
        for i, l in enumerate('DI'): s.pon('Cachete' + l); c = p['cach'] if np.ndim(p['cach']) == 0 else p['cach'][i]; S['Cachete' + l] = np.array([c, 1 + (c - 1)*.8, c])
        s.pon('Mandibula', giro(x=p['boca'])); s.pon('Lengua', giro(x=6*math.sin(t*9)*lim(p['lengua'])), (0, 0, .05*lim(p['lengua'])*(p['lengua'] > 0))); S['Lengua'] = np.array([1, 1, 1 + .5*lim(p['lengua'])])
        for n, j in (('Broche', 7), ('Collar', 4)): R1 = W[f'Ropa{j}']; W[n] = R1; pos[n] = pos[f'Ropa{j}'] + R1 @ ((esc_ if h > 0 else 1.0)*(P[n] - P[f'Ropa{j}'])); s.K[n] = 1.0; S[n] = np.ones(3)*(.002 if s.ho or h > .8 else esc_)
        s.pon('Cuello'); s.pon('Manto')
    @staticmethod
    def _arco(a, b):
        """El giro más corto que lleva a hacia b."""
        c = np.cross(a, b); n = np.linalg.norm(c); return np.eye(3) if n < 1e-8 else eje_giro(c/n, math.atan2(n, float(np.dot(a, b))))

    def ojos_meta(s, p):
        """Dónde quiere estar cada ojo y desde dónde sale su tallo."""
        k = s.K['Cabeza']; W, pos, P = s.W, s.pos, s.P; en = 1 - .72*sube(s.h, 0, .34)*(1 - s.es); o = []
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; b, c = s.Bd[l]; a, f, L = p['tallos'][i]; v = giro(x=a, z=-g*f) @ (c - b)*(1 + (L - 1))*en; o.append((pos['Cabeza'] + W['Cabeza'] @ (k*(b - P['Cabeza'])), pos['Cabeza'] + W['Cabeza'] @ (k*(b + v - P['Cabeza']))))
        return o
    def ojos(s, p, t, E):
        W, pos, S = s.W, s.pos, s.S; k = s.K['Cabeza']*(1 - .30*sube(s.h, .1, .5))
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; b, c0 = s.Bd[l]; B, c = E[i]; up = uni(c - B); d0 = W['Cabeza'] @ uni(c0 - b); R1 = mezcla_giro(np.eye(3), s._arco(d0, up), .45); W['Ojo' + l] = R1 @ W['Cabeza']; pos['Ojo' + l] = c; s.K['Ojo' + l] = k; S['Ojo' + l] = np.ones(3)*k
            # tallo: de la cabeza al ojo, con una curva
            d1 = W['Cabeza'] @ C.TALLO[l][1]; L = np.linalg.norm(c - B); fin = c - uni(up*.8 + W['Ojo' + l] @ Y_*.2)*.056*k*min(1, L/.12); U = np.linspace(0, 1, C.NT_); h01 = 3*U**2 - 2*U**3; h10 = U**3 - 2*U**2 + U; h11 = U**3 - U**2; mm = np.linalg.norm(fin - B); Q = B + (fin - B)*h01[:, None] + d1*mm*h10[:, None] + uni(up + W['Ojo' + l] @ Y_*.3)*mm*h11[:, None]; lt = W['Cabeza'] @ X_
            for j in range(C.NT_):
                d = uni(Q[min(j + 1, C.NT_ - 1)] - Q[max(j - 1, 0)]); nm = f'Tallo{l}{j}'; F = marco3(d, lt); W[nm] = F @ s.m.ejes[nm].T; pos[nm] = Q[j]; s.K[nm] = 1.0; kk = max(.2, mm/C.LT); an = max(.55, min(1.3, kk**-.35))*k; S[nm] = np.array([an, kk, an]) if not s.ho else np.ones(3)*.002
            s.pon('Tallo' + l); q = p['parp'][i]; f, z, x, m_ = p['feliz'], p['paz'], p['equis'], p['mareo']; ci = max(f, z, x*.0); u = 46 - 62*lim(q, -.35, 1); lo = -44 + 28*p['bajo'][i]; u = u*(1 - ci) - 15*ci; lo = lo*(1 - ci) - 16*ci; lo = min(lo, u - .5)
            mm_ = p['mira'] if np.ndim(p['mira'][0]) == 0 else p['mira'][i]; s.pon('Globo' + l, giro(x=-lim(mm_[1], -34, 34), y=lim(mm_[0], -42, 42))); s.pon('Pupila' + l); S['Pupila' + l] = np.ones(3)*p['pup']; s.pon('Destello' + l); S['Destello' + l] = np.ones(3)*(1.0 if u - lo > 16 and x < .5 and m_ < .5 else .002)
            ce = p['ceno'][i]*(1 - ci); tw = eje_giro(Z_, g*math.radians(ce)); s.pon('Parpado' + l, tw @ giro(x=-u)); s.pon('Bajo' + l, eje_giro(Z_, -g*math.radians(ce*.3)) @ giro(x=-lo))
            for n, v in (('Risa', f*2.2 - 1.2), ('Paz', z*2.2 - 1.2), ('Equis', x), ('Mareo', m_), ('Agua', p['agua'])): s.pon(n + l, eje_giro(Z_, g*t*7.0) if n == 'Mareo' else None); S[n + l] = np.ones(3)*max(.002, lim(v))
            dy, an = p['cejas'][i]; s.pon('Ceja' + l, eje_giro(Z_, g*math.radians(an)) @ giro(x=-dy*220), (0, dy*.55, dy*.10))

    # ---- los bigotes
    def bigotes(s, p, t):
        """Coyunturas pedidas (2, NB, 3), cuánto se estira cada uno y cuánto manda la postura."""
        k_ = s.K['Cabeza'] if not s.ho else .002; W, pos, P = s.W, s.pos, s.P; Rc = W['Cabeza']; fl0 = max(.10, 1 - .86*sube(s.h, .05, .6)); O = np.zeros((2, NB, 3)); KS, FI = np.ones(2), np.zeros(2); s.agarre = {}; bs = p['bigotes'] or {}
        for a, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; asm = lim(p['asoma'][a]); fl = fl0*(1 - asm) + asm; B = pos['Cabeza'] + Rc @ (k_*(C.BIG0[l] - P['Cabeza'])); L = _pares(bs.get(l) or _bigotes0()[l]); tot = sum(w for w, _ in L); Pt, D1, D0, EJ, EV = np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3); G = rz_ = on = fi_ = hz = fa = la = 0.0; KH = None
            for w, q in L:
                w = w/tot
                if q['toma']:
                    o = q['toma']; Ro, po = s.W[o], s.pos[o]; ra = float(np.interp(q['g'], range(NB), GR)); u = Ro @ V(math.sin(math.radians(q['yaw'])), 0, math.cos(math.radians(q['yaw']))); ax = Ro @ Y_; RH = q['r'] + ra*.85; pp = po + ax*q['h'] + u*RH; dd = np.cross(ax, u)*q['giro']; ej = ax*q['giro']; s.agarre.setdefault(o, []).append((w, a, q['g']))
                    if KH is None or KH[1] != o: KH = (w, o, po + ax*q['h'], ax, u, RH, q['giro']) if KH is None or w >= KH[0] else KH
                    else: v = KH[0] + w; z = w/v; KH = (v, o, KH[2]*(1 - z) + (po + ax*q['h'])*z, uni(KH[3]*(1 - z) + ax*z), uni(KH[4]*(1 - z) + u*z), KH[5]*(1 - z) + RH*z, KH[6])
                else: Re, f = s.en(q['en']); pp = f(q['p']); dd = Re @ uni(np.asarray(q['d'], float)); ej = Re @ (np.asarray(q['eje'], float) if q['eje'] is not None else np.cross(uni(np.asarray(q['d'], float)), Y_) + V(0, 0, 1e-3))
                so = np.asarray(q['sal'], float)*np.array([g, 1, 1]); Pt += pp*w; D1 += dd*w; D0 += Rc @ uni(so)*w; G += np.interp(q['g'], range(NB), CUM)*w; rz_ += q['rizo']*w; EJ += ej*w; on += q['onda']*w; fi_ += q['fija']*w; hz += q['hz']*w; fa += q['fase']*w; la += q['largo']*w
            if s.T: hz = round(hz*s.T)/s.T
            D0, D1 = uni(D0), uni(D1); la *= fl; G *= la
            if s.hc > 0 and asm < 1: q_ = sube(s.h, .05, .55)*(1 - asm); Pt = Pt*(1 - q_) + (B + Rc @ V(g*.05, -.05, .05)*G/.6)*q_
            di = np.linalg.norm(Pt - B); U = np.linspace(0, 1, 21)[:, None]; fijo = (2*U**3 - 3*U**2 + 1)*B + (3*U**2 - 2*U**3)*Pt; tan = (U**3 - 2*U**2 + U)*D0 + (U**3 - U**2)*D1; lo, hi = di*.30 + .005, di*.30 + 3.2
            for _ in range(12):
                mm = (lo + hi)/2; c = fijo + tan*mm; q = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
                if q < G: lo = mm
                else: hi = mm
            c = fijo + tan*lo; e = np.linalg.norm(np.diff(c, axis=0), axis=1); larg = e.sum(); kk = max(1.0, min(5.0, larg/max(G, 1e-4)))*la; A = np.concatenate([[0], np.cumsum(e)]); sj = CUM*kk; X1 = np.zeros((NB, 3)); den = sj <= A[-1] + 1e-6
            for i in range(3): X1[den, i] = np.interp(sj[den], A, c[:, i])
            x = Pt.copy(); d = D1.copy(); ax = uni(EJ) if np.linalg.norm(EJ) > 1e-3 else X_; an_ = A[-1]; to = 0.0
            for j in range(int(den.sum()), NB):
                Lj = sj[j] - an_; an_ = sj[j]; to += Lj; w_ = 0.0
                if KH is not None: w_, _, o, ho, u, RH, gi = KH; r_ = max(.024, RH - .05*to); fj = to/r_*gi; xh = o + ho*(.010 + .17*to) + (u*math.cos(fj) + np.cross(ho, u)*math.sin(fj))*r_
                v_ = (sj[j] - A[-1])/max(1e-6, sj[j] - sj[j - 1]); an = math.radians(rz_)*(v_ + 1)*(1 + .05*v_)*(1 + .16*math.sin(TAU*(hz*t + fa) - .6*j + .3*v_)); d = eje_giro(ax, an) @ D1; x = x + d*Lj; X1[j] = x if w_ == 0 else (xh if w_ > .999 else x*(1 - w_) + xh*w_)
            sg = CUM/LB; env = np.sin(math.pi*np.clip(sg/max(.3, G/LB), 0, 1))**1.3; ph = TAU*(hz*t + fa + .25*a) - sg*5; lt = uni(np.cross(D0, Y_) + V(1e-4, 0, 0)); X1 += (lt[None]*(np.sin(ph)*env)[:, None] + Y_[None]*(np.cos(ph + 1.1)*env*.6)[:, None])*on; X1[:, 1] = np.maximum(X1[:, 1], GR*.9); X1[0] = B; O[a] = X1; KS[a] = kk; FI[a] = fi_
        return O, KS, FI
    def arma_bigotes(s, Q, KS):
        s.Qb = Q; k_ = s.K['Cabeza'] if not s.ho else .002
        for a, l in enumerate('DI'):
            q = Q[a]; lt = s.W['Cabeza'] @ s.lat[l]; ds = np.array([uni(q[min(j + 1, NB - 1)] - q[max(j - 1, 0)]) for j in range(NB)]); lt = uni(lt - ds[0]*np.dot(lt, ds[0]))
            for j in range(NB):
                if j: lt = s._arco(ds[j - 1], ds[j]) @ lt; lt = uni(lt - ds[j]*np.dot(lt, ds[j]))
                nm = f'Bigote{l}{j}'; F = np.column_stack([lt, ds[j], np.cross(lt, ds[j])]); s.W[nm] = F @ s.m.ejes[nm].T; s.pos[nm] = q[j]; s.K[nm] = 1.0; kk = KS[a]; an = max(.45, min(1.0, kk**-.40))*(k_*(1 - s.p['asoma'][a]) + s.p['asoma'][a]*(1.0 if j > 2 else max(k_, .7))); s.S[nm] = np.array([an, kk, an]) if not s.ho or s.p['asoma'][a] > .5 else np.ones(3)*.002
            s.pon('Bigote' + l); F = np.column_stack([lt, ds[-1], np.cross(lt, ds[-1])]); s.ant['big' + l] = (q[-1], F)
    def punta(s, l, g=NB - 1.0): q = s.Qb['DI'.index(l)]; i = min(NB - 2, int(g)); f = g - i; return q[i]*(1 - f) + q[i + 1]*f

    # ---- Ratito
    def ratito(s, p, t):
        q = dict(RT0_); q.update(p['ratito']); o, R, e = s.lugar(q['en'] or RT_CASA); e *= q['tam']; W, pos, S, K = s.W, s.pos, s.S, s.K; W['Ratito'], pos['Ratito'] = R, o; S['Ratito'] = np.ones(3)*max(.002, e); K['Ratito'] = max(.002, e); T_ = s.T or 4.0; w = TAU*max(1, round(1.1*T_))/T_*t*q['late']; on = q['onda']
        ar, ye = q['arquea'] + .05*on*math.sin(w), q['yergue']; h = [0, .055*ar, .055*ar + .010*max(0, ye), .075*max(0, ye)]; zz = [.028*ar, .010*ar, -.012*ar, -.034*ar - .045*max(0, ye)]
        for i in range(4): s.pon(f'Rt{i}', giro(x=(34*ar, 10*ar, -14*ar - 26*ye, -30*ar - 46*ye)[i]), (0, h[i], zz[i]))
        s.pon('RtPiel'); u = s.W['Rt3']; c0 = s.pos['Rt3'] + u @ (K['Ratito']*(s.P['RtCabeza'] - s.P['Rt3'])); pos['RtCabeza'] = c0; W['RtCabeza'] = R @ giro(x=-q['mira'][1] + 5*on*math.sin(w + .8), y=q['mira'][0], z=5*on*math.sin(w*.5 + .4)); K['RtCabeza'] = K['Ratito']
        for n, c in (('RtRisa', 'risa'), ('RtGrito', 'grito'), ('RtMuda', 'muda')): s.pon(n); S[n] = np.ones(3)*(1.0 if q['cara'] == c else .002)
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; a, f = q['tallos'] if np.ndim(q['tallos'][0]) == 0 else q['tallos'][i]; s.pon('RtTallo' + l, giro(x=a + 6*on*math.sin(w + 1.6 + .5*i), z=-g*f)); s.pon('RtPupila' + l); S['RtPupila' + l] = np.ones(3)*q['pup']
            for n, c in (('RtParpado', 'cierra'), ('RtFeliz', 'feliz')): s.pon(n + l); S[n + l] = np.ones(3)*(1.0 if q['ojos'] == c else .002)
        u = s.W['Rt1']; k = K['Ratito']; W['RtH0'] = u @ giro(x=-6 + 5*on*math.sin(w - .6)); pos['RtH0'] = s.pos['Rt1'] + u @ (k*(s.P['RtH0'] - s.P['Rt1'])); K['RtH0'] = k; h = lim(q['helecho'], -.1, 1.15)
        for i in range(1, C.NF): s.pon(f'RtH{i}', giro(x=-(1 - h)*(33 + 5.5*i) - h*(5 + 6*math.sin(w*2 - .7*i)*on)))
        s.pon('RtMaleta', giro(x=0)); S['RtMaleta'] = np.ones(3)*max(.002, q['maleta']); s.pon('RtPanuelo')

# ------------------------------------------------------------------------------ inercia
class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso; _uno = actor.Resortes._uno
    #            pieza       Hz  freno tope aire peso
    G1 = [(f'Barba{k}', 3.3 + .14*abs(k - 3), .32, 27, .7, .5) for k in range(7)] + [('CejaD', 5.2, .26, 16, .5, .1), ('CejaI', 5.4, .26, 16, .5, .1), ('Farol', 1.35, .10, 80, .3, 1.0), ('Letrero', 1.9, .16, 40, .5, 1.0), ('Cuerda', 1.0, .14, 50, .5, 1.0), ('RtMaleta', 4.0, .2, 40, .2, .4), ('RtPanuelo', 5.0, .3, 14, .5, .1)] + [(f'Fleco{k}', 1.7 + .1*k, .18, 50, 1.5, 1.0) for k in range(7)] + [(f'Calcetin{k}', 2.0 + .14*k, .16, 60, 1.7, 1.0) for k in range(4)] + [('Campana', 1.55, .07, 62, .05, .9)]
    G2 = [(f'BarbaB{k}', 2.7 + .12*abs(k - 3), .27, 38, 1.0, .7) for k in range(7)] + [('Badajo', 1.9, .10, 34, .0, 1.0)]
    CAE = ('Farol', 'Letrero', 'Cuerda', 'Campana', 'Badajo') + tuple(f'Fleco{k}' for k in range(7)) + tuple(f'Calcetin{k}' for k in range(4))          # cuelgan de verdad: buscan el suelo aunque el templo se incline
    def __init__(s, a):
        s.a = a; P, m = a.P, a.m; s.gs = []
        for L in (s.G1, s.G2):
            v = []
            for q in L: x = np.concatenate([f[0] for f in m.piezas[q[0]]['caras']]) - P[q[0]]; d = np.linalg.norm(x, axis=1); v.append(x[d > np.percentile(d, 65)].mean(0))
            n, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), .012)))
        om = TAU*2.05; s.gt = dict(n=('Templo',), v=np.array([[0, .95, 0.]]), L=np.array([.95]), k=np.array([om**2]), c=np.array([2*.26*om]), lim=np.radians([13.0]), aire=np.array([.05]), peso=np.array([0.]), r=np.array([-9.])); s.reinicia()
        i = np.arange(1, NB); s.om = TAU*8.2*(1 - .52*(i - 1)/(NB - 2)); s.ze = .46
        G = [C.en_manto(a, f, .009) for f in (0, .08, .18, .30, .44, .60, .78, .95) for a in range(-80, 81, 20)]; Q = np.array([q[0] for q in G] + [V(0, .772, .398), V(0, .752, .396)]); no, w = C._pesos_manto(Q)
        s.man = dict(N=np.array([q[1] for q in G]), h=[(n, w[:, j:j + 1], Q - P[n]) for j, n in enumerate(no) if w[:, j].max() > 1e-6])          # el frente del manto, para que la barba caiga por fuera
    def reinicia(s):
        s.a.ant = {}; s.q = None; s.r1 = {}; s.gt['q'] = None; s.eo = None; s.meta = None; s.sue = None
        for g in s.gs: g['q'] = None
    def _manto(s):
        """Dónde está ahora el frente del manto: puntos, hacia dónde mira cada uno, y el centro y el eje del cuello de la túnica."""
        e = s.a; X = np.zeros((len(s.man['N']) + 2, 3)); N = np.zeros_like(s.man['N'])
        for n, w, D in s.man['h']: R = e.W[n]; E = e.m.eje(n); q = e.S.get(n); A = R if q is None else R @ (E*np.asarray(q)) @ E.T; X += w*(e.pos[n] + D @ A.T); N += w[:-2]*(s.man['N'] @ R.T)
        return X[:-2], N/np.linalg.norm(N, axis=1, keepdims=True), X[-2], uni(X[-2] - X[-1])
    def _barba_afuera(s, g):
        """Con la cabeza gacha la barba no se mete en la túnica: se apoya encima. Es un empujón suave que depende solo de la postura, así que no salta."""
        e = s.a; k = 1 - sube(e.h, .02, .30)
        if k <= 0 or not g['n'][0].startswith('Barba'): return
        X, N, C0, A0 = s._manto(); s.antes.update({n: e.W[n] for n in g['n'] if n.startswith('Barba')})
        for i, n in enumerate(g['n']):
            if not n.startswith('Barba'): continue
            x = e.pos[n]
            for _ in range(2):
                for f in (.45, .85, 1.25):
                    a = e.W[n] @ g['v'][i]*f; p = x + a; D = p - X; d2 = (D*D).sum(1); w = np.exp((d2.min() - d2)/(2*.045**2)); w /= w.sum(); nn = uni(w @ N); q = .030 - float(w @ (D*N).sum(1)); em = .5*(q + math.sqrt(q*q + .008**2))*k*(1 - sube(float((p - C0) @ A0), -.02, .06))
                    if em > 1e-4: e.W[n] = e._arco(uni(a), uni(a + nn*em)) @ e.W[n]
    def _grupo(s, g, W0, x, vi, ny, h):
        I = np.tile(np.eye(3), (len(g['n']), 1, 1))
        for _ in range(ny): Wn = s._paso(g, W0, x, I, vi, h)
        return Wn
    def _big(s, p, t, dt, ny, vi):
        """Cada coyuntura persigue su lugar, más floja hacia la punta; el largo se conserva y no baja del piso."""
        e = s.a; X1, KS, FI = e.bigotes(p, t); Lj = np.diff(CUM)[None]*KS[:, None]; h = dt/ny
        if s.q is None: s.q = X1[:, 1:].copy(); s.x0 = X1[:, 1:].copy(); s.u = np.zeros_like(s.q)
        ut = (X1[:, 1:] - s.x0)/dt; s.x0 = X1[:, 1:].copy(); om = s.om[None, :, None]; aire = (np.arange(NB - 1)/NB)[None, :, None]*.8
        for _ in range(ny):
            u = s.u + ((X1[:, 1:] - s.q)*om*om + (ut - s.u)*2*s.ze*om + (vi - s.u)*aire)*h; q = s.q + u*h; ant = X1[:, 0].copy()
            for i in range(NB - 1):
                d = q[:, i] - ant; d /= np.maximum(1e-9, np.linalg.norm(d, axis=1, keepdims=True)); y = ant[:, 1] + d[:, 1]*Lj[:, i]; r = GR[i + 1]*.9; baja = y < r
                if baja.any(): dy = np.clip((r - ant[:, 1])/Lj[:, i], -.98, .98); ho = d*V(1, 0, 1); ho /= np.maximum(1e-9, np.linalg.norm(ho, axis=1, keepdims=True)); d = np.where(baja[:, None], ho*np.sqrt(1 - dy*dy)[:, None] + Y_[None]*dy[:, None], d)
                ant = ant + d*Lj[:, i:i + 1]; q[:, i] = ant
            s.u = (q - s.q)/h; s.q = q
        w = FI[:, None, None]; Q = np.concatenate([X1[:, :1], s.q*(1 - w) + X1[:, 1:]*w], 1)
        if s.meta is not None: Q = Q*(1 - s.meta[0]) + s.meta[1]*s.meta[0]; Q[:, 0] = X1[:, 0]
        e.arma_bigotes(Q, KS)
        for o, A in e.agarre.items():          # el bastón se atrasa con el bigote que lo lleva
            tot = sum(w for w, _, _ in A); de = sum((e.punta('DI'[a], g) - (X1[a, int(g)]*(1 - g % 1) + X1[a, min(NB - 1, int(g) + 1)]*(g % 1)))*w for w, a, g in A)/max(tot, 1.0); e.pos[o] = e.pos[o] + de*.9

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); W, pos, S, P = e.W, e.pos, e.S, e.P; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        # ---- el templo pesa: se atrasa, se pasa y vuelve
        su = p['suelto'] is not None
        if s.sue is not None and s.sue != su: s.gt['q'] = None
        s.sue = su
        if not su: Wn = s._grupo(s.gt, W['Templo'][None], pos['Templo'][None], vi, ny, h)[0]; W['Templo'] = mezcla_giro(W['Templo'], Wn, p['temf']); y = s._uno('templo', float(pos['Templo'][1]), 3.4, .24, .10, -.03, .05, dt, ny); pos['Templo'] = pos['Templo'] + V(0, y, 0)
        for n in ('Ampolletas', 'Suela') + tuple(k for L in e.luz.values() for k in L): e.pon(n)
        S['Suela'] = np.ones(3)*max(.002, sube(e.h, .90, 1.0))
        for i, l in enumerate('DI'): g = 1 if l == 'D' else -1; e.pon('Puerta' + l, eje_giro(T.NP, g*math.radians(p['puertas'][i])))
        for i, v in enumerate(p['luces']):
            for n in e.luz.get(i, ()): S[n] = np.ones(3)*max(.002, lim(v))
        # ---- cabeza y ojos: los ojos van en la punta de un tallo blando
        e.cuello(p, t); M = e.ojos_meta(p); C_ = np.array([q[1] for q in M])
        if s.eo is None: s.eo, s.ev, s.e0 = C_.copy(), np.zeros((2, 3)), C_.copy()
        vt = (C_ - s.e0)/dt; s.e0 = C_.copy(); om = TAU*5.0
        for _ in range(ny): s.ev += ((C_ - s.eo)*om*om + (vt - s.ev)*2*.34*om)*h; s.eo = s.eo + s.ev*h
        d = s.eo - C_; L = np.linalg.norm(d, axis=1, keepdims=True); d = d*np.minimum(1, .085/np.maximum(L, 1e-9)); s.eo = C_ + d; e.ojos(p, t, [(M[i][0], C_[i] + d[i]*(1 - sube(e.h, 0, .3)*(1 - e.es))) for i in range(2)])
        # ---- bastón y bigotes
        b = p['baston'] if p['baston'] is not None else lugar('cuerpo', tuple(P['Baston'])); q, R, k = e.lugar(b); W['Baston'], pos['Baston'] = R, q; S['Baston'] = np.ones(3)*max(.002, k); e.K['Baston'] = max(.002, k); s._big(p, t, dt, ny, vi)
        # ---- lo que cuelga
        s.antes = {}
        for g in s.gs:
            for n in g['n']:
                if n.startswith('Rt'): continue
                e.pon(n, *((None,) if not n.startswith('Ceja') else (e.W[e.padre[n]].T @ W[n], (0, p['cejas'][0 if n[-1] == 'D' else 1][0]*.55, p['cejas'][0 if n[-1] == 'D' else 1][0]*.10))))
            if g is s.gs[0]: e.ratito(p, t)
            for n in g['n']:          # la mitad de abajo cuelga como si a la de arriba no la hubiera corrido el manto
                if n.startswith('BarbaB') and 'Barba' + n[6:] in s.antes: W[n] = mezcla_giro(W[n], s.antes['Barba' + n[6:]], .85)
            W0 = np.array([W[n] for n in g['n']])
            for i, n in enumerate(g['n']):
                if n in s.CAE: up = W0[i] @ Y_; W0[i] = mezcla_giro(np.eye(3), e._arco(up, Y_), .96) @ W0[i]
                if n == 'Campana' and p['campana']: W0[i] = eje_giro(W['Templo'] @ T.EX, math.radians(p['campana'])) @ W0[i]
                if n == 'Farol' and any(p['farolg']): W0[i] = W0[i] @ giro(*p['farolg'])
            Wn = s._grupo(g, W0, np.array([pos[n] for n in g['n']]), vi, ny, h)
            for n, q in zip(g['n'], Wn): W[n] = q
            s._barba_afuera(g)
        c = p['cifra']; a, b_, u = c if isinstance(c, tuple) else (int(c), int(c), 0.0); ej = e.m.letrero['S']
        for i, n in enumerate(e.m.cifras): v = a if u < .5 else b_; e.pon(n, eje_giro(ej, math.radians(-180*u if u < .5 else 180 - 180*u))); S[n] = np.ones(3)*(1.0 if i == v else .002)
        e.pon('Fatuo'); f = p['fatuo']; S['Fatuo'] = np.array([f*(1 + .06*math.sin(t*11)), f*(1 + .10*math.sin(t*13 + 1)), f*(1 + .06*math.sin(t*11))])
        for n in ('Templo', 'Cabeza', 'Baston', 'Farol', 'Campana', 'Ratito', 'Letrero'): e.ant[n] = (W[n], pos[n])
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; no = e.m.nombre
        for n in e.m.orden:
            if n in e.fx or n == no or n not in W: continue
            pa = e.padre[n]; k = e.K.get(pa, 1.0) if pa != no else 1.0; Ep, En = e.m.eje(pa), e.m.eje(n); o[n] = dict(r=Ep.T @ W[pa].T @ W[n] @ En, t=Ep.T @ (W[pa].T @ (pos[n] - pos[pa]))/k - e.m.lugar0(n)); q = S.get(n)
            if q is not None: o[n]['s'] = q if pa == no else (q/k if n in ('Ojo', 'Cabeza') else q)
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o

def hornear(m, res, nombre, T_, f, fps=30, sub=4):
    """Simula el clip entero. Los bucles dan varias vueltas hasta que calzan; las acciones arrancan con los resortes como los deja el reposo del que salen (f.previo) y
    terminan donde los espera aquel al que vuelven (f.vuelve)."""
    k = max(2, int(round(T_*fps))); dt = T_/k/sub; res.reinicia(); out = []; e = res.a; bucle = nombre.endswith('_loop')
    if bucle:
        e.T = T_
        for v in range(max(2, int(math.ceil(3.2/T_)) + 1)):
            out = []
            for i in range(k*sub):
                u = ((i + 1)/(k*sub)*T_) % T_; o = res.paso(f(u), u, dt)
                if (i + 1) % sub == 0: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        def reposo(base, TB):
            res.reinicia(); vu = 1 if TB >= 3 else 2; kb = int(round(TB*fps))*2*vu; e.T = TB; [res.paso(base(0.0), 0.0, 1/60) for _ in range(40)]
            for i in range(kb): u = ((i + 1)/kb*TB*vu) % TB; o = res.paso(base(u), u, TB*vu/kb)
            return o, e.Qb.copy()
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF, QF = reposo(*fin) if fin and fin != pre else (None, None)
        if pre: o, q = reposo(*pre); oF, QF = (o, q) if fin == pre else (oF, QF)
        else: e.T = T_; o = [res.paso(f(0.0), 0.0, dt) for i in range(int(.8/dt))][-1]
        e.T = T_; out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T_; res.meta = (suave((u - T_ + .24)/.24), QF) if QF is not None and u > T_ - .24 else None; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        if oF is not None:          # lo que cuelga llega a donde lo espera el reposo
            N = 8
            for j in range(N):
                w = 1 - j/N
                for n in [n for g in res.gs for n in g['n']] + ['Templo']: out[-1 - j][n] = dict(out[-1 - j][n], r=mezcla_giro(out[-1 - j][n]['r'], oF[n]['r'], w))
        for j in range(1, 6):          # ningún efecto queda a la vista cuando termina la acción
            w = 1 - ((6 - j)/5)**1.5
            for n in e.fx:
                q = out[-j].get(n)
                if q is not None and 's' in q: out[-j][n] = dict(q, s=np.maximum(.002, np.asarray(q['s'], float)*w))
    actor._sin_viajes(out, e.fx, bucle=bucle, salto=.8); Tr = k/fps; return nombre, Tr, out, fps
def guardar_clip(m, r): nombre, Tr, out, fps = r; k = len(out) - 1; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
