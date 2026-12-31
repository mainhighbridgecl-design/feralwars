"""Actuación de Nin: el cuerpo que patea, la cola, la cara, los tatuajes que se encienden y todo lo que cuelga.

Una postura es un diccionario; lo que no se nombra queda como en BASE:

    raiz=(x, y, z) girar=(x, y, z) eje=(0, .90, 0)               todo el cuerpo: se corre y gira alrededor de «eje»
    cad=(x, y, z) cadg=(..) panza=(..) pecho=(..)                la cadera se corre y gira; la panza y el pecho giran sobre ella
    cab=(x, y, z) cabp=(x, y, z)                                 la cabeza: hacia dónde mira respecto del cuerpo (no la arrastra el pecho) y cuánto se corre
    piernas=dict(D=pie(...) | tijera(...), I=...)                pie(): la bola del pie va a un punto del piso o del cuerpo. tijera(): hacia dónde van muslo, canilla y pie
    brazos=dict(D=mano(...) | codo(...), I=...)                  mano(): la muñeca va a un punto. codo(): hacia dónde van brazo y antebrazo
    mira parp bajo ceno gruno sonrie feliz paz aprieta equis mareo pup abre cejas boca lengua orejas    la cara; gruno=(D, I): el labio levantado; sonrie=(D, I): la sonrisa hasta media mejilla; pup=(ancho, alto): casi siempre una raya
    cola=[(x, y, z), ...] en el cuerpo                           por dónde pasa la cola, desde la base; el largo no cambia nunca
    luz=dict(todo=0..1, RodillaD=1, ...)                         qué tatuajes están encendidos
    corona='nin' | None | lugar(...)                             el mongkhon: puesto, guardado o en otra parte (en su mano, en el poste)
    fx=dict(...) o función(actor) -> dict                        qué efectos se ven y dónde; con función, se calculan desde los huesos ya resueltos

Espacios de «en»: mundo · cuerpo · cadera panza pecho cabeza · D, I (la palma de cada mano). Grados para los giros. Medidas en bloques.
"""
import math
import numpy as np
from pantera_formas import *
from blando import marco3
import actor
from actor import ks, seno, campana, lim, sube, pulso, lugar, mat, mezcla_giro, lleva, FORMA
from pulga_actor import ejes, _num, _pares, _arco, _marco, dos
import pantera_cuerpo as B, pantera_cara as K, pantera_ropa as R_
X_, Y_, Z_ = X, Y, Z; LAD = {'D': 1, 'I': -1}

def pie(x=0.0, y=0.0, z=0.0, talon=0.0, giro=0.0, en='mundo', punta=0.0, rod=(0, 0)): return dict(p=(x, y, z), talon=talon, giro=giro, en=en, punta=punta, rod=rod)
def tijera(muslo, canilla, pie_=None, en='cuerpo', punta=0.0, est=1.0):
    """Pierna por direcciones: hacia dónde va el muslo, la canilla y los dedos del pie (sin decirlo, el pie sigue a la canilla en ángulo recto). est: cuánto se estira en el golpe."""
    return dict(m=muslo, c=canilla, f=pie_, en=en, punta=punta, est=est)
def mano(p, en='pecho', d=(0, 0, 1), n=None, codo=None, puno=.25, pulgar=None): return dict(p=p, en=en, d=d, n=n, codo=codo, puno=puno, pulgar=pulgar)
def codo(brazo, ante, d=None, n=None, en='pecho', puno=1.0, pulgar=None, est=1.0):
    """Brazo por direcciones: hacia dónde va del hombro al codo y del codo a la muñeca. d y n: dedos y palma (sin decirlo, la mano sigue al antebrazo). est: cuánto se estira, como en los dibujos animados."""
    return dict(b=brazo, a=ante, d=d, n=n, en=en, puno=puno, pulgar=pulgar, est=est)
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .90, 0), cad=(0, 0, 0), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, piernas={}, brazos={}, hombros=((0, 0, 0), (0, 0, 0)),
            mira=(0, 0), parp=(.36, .36), bajo=(.46, .46), ceno=(4, 4), gruno=(0.0, 0.0), sonrie=(0.0, 0.0), feliz=0.0, paz=0.0, aprieta=0.0, equis=0.0, mareo=0.0, pup=(.34, 1.05), abre=1.0, cejas=((0, 6), (0, 6)), boca=0.0, lengua=0.0, orejas=((0, 0), (0, 0)), bigotes=0.0,
            cola=None, luz={}, corona='nin', viento=(0, 0, 0), fx={}, final=None)
PIERNAS0 = dict(D=pie(giro=8), I=pie(giro=-8)); BRAZOS0 = dict(D=codo((.35, -.92, .05), (.10, -.80, .55), puno=.35), I=codo((-.35, -.92, .05), (-.10, -.80, .55), puno=.35))
COLA0 = [(0, .80, -.40), (.12, .62, -.72), (.30, .86, -1.02), (.34, 1.26, -1.00), (.24, 1.60, -.80)]
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    for a in ('piernas', 'brazos', 'luz'):
        if a in k and b is not None and isinstance(b.get(a), dict): k = dict(k, **{a: {**b[a], **k[a]}})
    p.update(k); return p

def _iguales(L):
    """Junta los pedidos repetidos (el mismo diccionario) para que la mezcla no salte."""
    o = []
    for w, q in L:
        if w <= 1e-4: continue
        k = next((i for i, (_, z) in enumerate(o) if z is q), None)
        if k is None: o.append((w, q))
        else: o[k] = (o[k][0] + w, q)
    t = sum(w for w, _ in o); return [(w/t, q) for w, q in o]
def _lados(a, b, w, D): return {l: _iguales([(q*(1 - w), z) for q, z in _pares(a.get(l, D[l]))] + [(q*w, z) for q, z in _pares(b.get(l, D[l]))]) for l in 'DI'}
def _entre(k, x, y, w):
    if w <= 0 or x is y: return x
    if w >= 1: return y
    if k in ('piernas', 'brazos'): return _lados(x, y, w, PIERNAS0 if k == 'piernas' else BRAZOS0)
    if k == 'cola': return [tuple(np.asarray(p, float)*(1 - w) + np.asarray(q, float)*w) for p, q in zip(x or COLA0, y or COLA0)]
    if k == 'luz': return {n: x.get(n, x.get('todo', 0.0))*(1 - w) + y.get(n, y.get('todo', 0.0))*w for n in {'todo', *x, *y}}
    if k == 'corona': return None if x is None and y is None else [(q, z) for q, z in [(1 - w, x), (w, y)] for z in [z]] if not (isinstance(x, list) or isinstance(y, list)) else (x if w < .5 else y)
    if k in ('fx', 'final'): return x if w < .5 else y
    return (np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w) if np.ndim(x) == np.ndim(y) else (np.broadcast_to(np.asarray(x, float), np.shape(y) if np.ndim(y) else np.shape(x))*(1 - w) + np.broadcast_to(np.asarray(y, float), np.shape(y) if np.ndim(y) else np.shape(x))*w)
def mezcla(a, b, w):
    """Una postura entre otras dos. Pies apoyados van derecho por el piso; pies en el aire y manos, en arco alrededor de la cadera y del hombro."""
    return a if w <= 0 else b if w >= 1 else {k: _entre(k, a[k], b[k], w) for k in BASE}
ATRASO = dict(cad=-.030, cadg=-.034, raiz=-.010, girar=-.016, panza=-.018, pecho=-.004, brazos=.010, hombros=.010, cab=.030, cabp=.026, mira=-.05, orejas=.05, cola=.02)          # la cadera sale antes; la cabeza y las orejas llegan después
def sec(t, *C, atraso=1.0):
    """Una postura tras otra: (segundo, postura[, forma]), con las formas de ks(). Cada parte del cuerpo con su atraso, para que no se mueva como un bloque."""
    def en(u):
        if u <= C[0][0]: return C[0][1], C[0][1], 0.0
        for a, b in zip(C, C[1:]):
            if u < b[0]: return a[1], b[1], float(FORMA[b[2] if len(b) > 2 else 's']((u - a[0])/(b[0] - a[0])))
        return C[-1][1], C[-1][1], 0.0
    M = {}; o = {}
    for k in BASE:
        d = ATRASO.get(k, 0.0)*atraso
        if d not in M: M[d] = en(t - d)
        a, b, w = M[d]; o[k] = _entre_l(k, a[k], b[k], w)
    return o
def _entre_l(k, x, y, w):
    """Como _entre, pero deja pasarse un poco (formas r y R) en lo que son números."""
    if 0 <= w <= 1 or x is y: return _entre(k, x, y, w)
    if k in ('piernas', 'brazos', 'cola', 'luz', 'corona', 'fx', 'final', 'parp', 'bajo', 'gruno', 'sonrie', 'feliz', 'paz', 'aprieta', 'equis', 'boca', 'pup', 'abre'): return _entre(k, x, y, lim(w))
    return np.asarray(x, float)*(1 - w) + np.asarray(y, float)*w
def suma(p, **k):
    """La misma postura con algo sumado (respirar, temblar, botar)."""
    o = dict(p)
    for n, v in k.items(): o[n] = np.asarray(o[n], float) + np.asarray(v, float)
    return o

def curva_larga(P, n, paso, arr):
    """n tramos de largo parejo sobre la curva que pasa por P. Si la curva se acaba, sigue derecho."""
    P = [np.asarray(q, float) for q in P]; Q = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; m0 = (P[i + 1] - P[i - 1])/2 if i else uni(arr)*np.linalg.norm(b - a)*.9; m1 = (P[i + 2] - P[i])/2 if i + 2 < len(P) else (b - a)*.7
        for u in np.linspace(0, 1, 24, endpoint=False): u2, u3 = u*u, u*u*u; Q.append((2*u3 - 3*u2 + 1)*a + (u3 - 2*u2 + u)*m0 + (3*u2 - 2*u3)*b + (u3 - u2)*m1)
    Q.append(P[-1]); d = uni(Q[-1] - Q[-3]); Q += [Q[-1] + d*.03*(i + 1) for i in range(60)]; out = [Q[0]]; k = 0
    while len(out) <= n:
        a = out[-1]
        while k < len(Q) - 1 and np.linalg.norm(Q[k + 1] - a) < paso: k += 1
        b0, b1 = Q[k], Q[min(k + 1, len(Q) - 1)]; lo, hi = 0.0, 1.0
        for _ in range(18): m_ = (lo + hi)/2; lo, hi = (m_, hi) if np.linalg.norm(mz(b0, b1, m_) - a) < paso else (lo, m_)
        out.append(a + uni(mz(b0, b1, hi) - a)*paso)
    return out

def _entre_dir(a, b, w):
    """Dirección entre otras dos, por el arco."""
    c = lim(float(np.dot(a, b)), -1, 1)
    if c < -.98: b = uni(b + Y_*.25)
    an = math.acos(lim(float(np.dot(a, b)), -1, 1)); return uni(a*(1 - w) + b*w) if an < 1e-3 else uni((a*math.sin((1 - w)*an) + b*math.sin(w*an))/math.sin(an))

class Actor:
    def __init__(s, m):
        s.tuerce = {}; s.cola_m = None; s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = m.madre; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; P = s.P; s.br, s.pi = {}, {}
        for l in 'DI':
            H, C, W = P['Brazo' + l], P['Antebrazo' + l], P['Mano' + l]; u = uni(W - H); q = uni((C - H) - u*np.dot(C - H, u)); N = np.cross(u, q); z = B.ZP['mano' + l]; s.br[l] = dict(a=float(np.linalg.norm(C - H)), b=float(np.linalg.norm(W - C)), A=_marco(C - H, N), B=_marco(W - C, N), M=np.column_stack([z['d'], z['n'], z['w']]), **z)
            H, K_, A, Bo = P['Muslo' + l], P['Canilla' + l], P['Pie' + l], P['Punta' + l]; u = uni(A - H); q = uni((K_ - H) - u*np.dot(K_ - H, u)); N = np.cross(u, q); s.pi[l] = dict(a=float(np.linalg.norm(K_ - H)), b=float(np.linalg.norm(A - K_)), A=_marco(K_ - H, N), B=_marco(A - K_, N), po=q, pie=A - Bo)
    # ---- espacios
    def en(s, en):
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'cuerpo': return s.R0, lambda p: s.o0 + s.R0 @ np.asarray(p, float)
        if en in 'DI': b = s.br[en]; Rm, M = s.W['Mano' + en], s.pos['Mano' + en]; d, n, th = Rm @ b['d'], Rm @ b['n'], Rm @ b['w']*b['sg']; e = B.EM; return np.column_stack([np.cross(th, d), th, d]), lambda p: M + d*.035*e + n*.026*e + np.column_stack([np.cross(th, d), th, d]) @ np.asarray(p, float)
        n = dict(cadera='Cadera', panza='Panza', pecho='Pecho', cabeza='Cabeza').get(en, en); R, o = (s.W[n], s.pos[n]) if n in s.W else s.ant.get(n, (np.eye(3), s.P[n])); q = s.P[n]; k = s.K.get(n, 1.0); return R, lambda p: o + R @ (k*(np.asarray(p, float) - q))
    def lugar(s, L):
        L = _pares(L); tot = sum(w for w, _ in L); p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L: Rw, f = s.en(l['en']); w = w/tot; p = p + f(l['p'])*w; e += l.get('s', 1.0)*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e
    def pon(s, n, R=None, dt=(0, 0, 0), S=None):
        pa = s.padre[n]; k = s.K.get(pa, 1.0); s.W[n] = s.W[pa] if R is None else s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (k*(s.P[n] - s.P[pa] + np.asarray(dt, float))); s.K[n] = k; s.S[n] = np.ones(3)*k if S is None else np.asarray(S, float)*k*np.ones(3)
    def libre(s, n, o, R, e=1.0): s.W[n], s.pos[n], s.S[n], s.K[n] = R, np.asarray(o, float), np.ones(3)*e, e

    # ---- postura sin inercia
    def resolver(s, p, t=0.0):
        P = s.P; no = s.m.nombre; s.W, s.pos, s.S, s.K = {no: np.eye(3)}, {no: np.zeros(3)}, {no: np.ones(3)}, {no: 1.0}; W, pos, S, K_ = s.W, s.pos, s.S, s.K; p = s.p = dict(p, piernas={**PIERNAS0, **p['piernas']}, brazos={**BRAZOS0, **p['brazos']})
        s.R0 = R = mat(p['girar']); ej = np.asarray(p['eje'], float); s.o0 = np.asarray(p['raiz'], float) + ej - R @ ej; b = p['respira']
        W['Cadera'] = R @ mat(p['cadg']); pos['Cadera'] = s.o0 + R @ (P['Cadera'] + np.asarray(p['cad'], float)); S['Cadera'] = np.ones(3); K_['Cadera'] = 1.0; ant, Ra = 'Cadera', W['Cadera']
        for n, g, res in (('Panza', p['panza'], .4), ('Pecho', p['pecho'], 1.0)): W[n] = Ra @ mat(g); pos[n] = pos[ant] + Ra @ (P[n] - P[ant]); S[n] = np.array([1 + .012*b*res, 1, 1 + .026*b*res]); K_[n] = 1.0; ant, Ra = n, W[n]
        Rh = R @ mat(p['cab']); W['Cuello'] = mezcla_giro(Ra, Rh, .5); pos['Cuello'] = pos['Pecho'] + Ra @ (P['Cuello'] - P['Pecho']); S['Cuello'] = np.ones(3); K_['Cuello'] = 1.0
        W['Cabeza'] = Rh; pos['Cabeza'] = pos['Cuello'] + W['Cuello'] @ (P['Cabeza'] - P['Cuello']) + Rh @ np.asarray(p['cabp'], float); S['Cabeza'] = np.ones(3); K_['Cabeza'] = 1.0
        s.cara(p, t)
        for l in 'DI': s.pierna(p, l)
        for l in 'DI': s.ruedo(l)
        for l in 'DI': s.brazo(p, l)
        s.cola(p); s.puesto(p); s.encendido(p); return s

    def cara(s, p, t):
        S = s.S; k = s.K['Cabeza']; s.pon('Nariz'); s.pon('Mandibula', giro(x=p['boca'])); q = lim(p['lengua']); s.pon('Lengua', giro(x=5*math.sin(t*9)*q), (0, .003*q, .045*q), (1, 1, 1 + .4*q)); pu = p['pup'] if np.ndim(p['pup']) else (p['pup'], p['pup'])
        for i, l in enumerate('DI'): s.pon('Bigotes' + l, giro(z=LAD[l]*(p['bigotes'] + 9*p['gruno'][i]))); s.pon('Gruno' + l, None, S=max(.002, lim(p['gruno'][i])*(1 - lim(p['sonrie'][i])))); s.pon('Sonrisa' + l, None, S=max(.002, lim(p['sonrie'][i])))
        for i, l in enumerate('DI'):
            g = LAD[l]; s.pon('Ojo' + l, None, (0, 0, .010*(p['abre'] - 1))); s.K['Ojo' + l] = ke = k*(1 + (p['abre'] - 1)*.55); S['Ojo' + l] = np.ones(3)*ke; f, z, x, me, ap = p['feliz'], p['paz'], p['equis'], p['mareo'], p['aprieta']; ci = max(f, z, ap)
            q = p['parp'][i]; u = 46 - 60*lim(q, -.35, 1); lo = -46 + 28*p['bajo'][i]; u = u*(1 - ci) - 14*ci; lo = lo*(1 - ci) - 15*ci; lo = min(lo, u - .5); mm = p['mira'] if np.ndim(p['mira'][0]) == 0 else p['mira'][i]
            s.pon('Globo' + l, giro(x=-lim(mm[1], -30, 30), y=lim(mm[0], -36, 36))); s.pon('Pupila' + l, None, S=(pu[0], pu[1], 1)); s.pon('Destello' + l, None, S=1.0 if u - lo > 16 and x < .5 and me < .5 else .002)
            ce = (p['ceno'][i] + 13)*(1 - ci); s.pon('Parpado' + l, eje_giro(Z_, g*math.radians(ce)) @ giro(x=-u)); s.pon('Bajo' + l, eje_giro(Z_, g*math.radians(5 - ce*.10)*(1 - ci)) @ giro(x=-lo))
            for n, v in (('Risa', f*2.2 - 1.2), ('Paz', z*2.2 - 1.2), ('Aprieta', ap*2.2 - 1.2), ('Equis', x), ('Mareo', me)): s.pon(n + l, eje_giro(Z_, g*t*7.0) if n == 'Mareo' else None, S=max(.002, lim(v)))
            dy, an = p['cejas'][i]; s.pon('Ceja' + l, eje_giro(Z_, g*math.radians(an)) @ giro(x=-dy*220), (0, dy*.55, dy*.10))
            a, f = p['orejas'][i]; s.pon(f'Oreja{l}0', giro(x=-a) @ giro(z=-g*f)); s.pon(f'Oreja{l}1', giro(x=-a*.4) @ giro(z=-g*f*.4))

    def _pierna1(s, l, f):
        """Una pierna pedida de una sola manera: dónde va el tobillo, hacia dónde dobla la rodilla, el giro del pie y de sus dedos y cuánto se estira."""
        q = s.pi[l]; P, W, pos = s.P, s.W, s.pos; g = LAD[l]; H = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera'])
        if 'm' in f:
            R = s.en(f['en'])[0]; dm, dc = R @ uni(np.asarray(f['m'], float)), R @ uni(np.asarray(f['c'], float)); k = f.get('est', 1.0); K_ = H + dm*q['a']*k; A = K_ + dc*q['b']*k
            ff = R @ uni(np.asarray(f['f'], float)) if f['f'] is not None else uni(-dm + dc*np.dot(dm, dc)) if abs(np.dot(dm, dc)) < .98 else R @ Z_
            v = uni(ff - dc*np.dot(ff, dc)) if np.linalg.norm(ff - dc*np.dot(ff, dc)) > .05 else R @ Z_; si = uni(np.cross(-dc, v)); z = ff; x = uni(si - z*np.dot(si, z)); RP = np.column_stack([x, np.cross(z, x), z]); u = uni(A - H); w_ = (K_ - H) - u*np.dot(K_ - H, u)
            return dict(A=A, v=uni(w_) if np.linalg.norm(w_) > 1e-3 else uni(v), RP=RP, RT=RP, pn=f['punta'], k=k, piso=False)
        R, fn = s.en(f['en']); T = fn(P['Punta' + l] + np.asarray(f['p'], float)); RF = R @ ry(math.radians(f['giro'])); ta = f['talon']; mx = (q['a'] + q['b'])*.985; lejos = lambda a: float(np.linalg.norm(T + RF @ rx(math.radians(a)) @ q['pie'] - H)) > mx
        if lejos(ta) and ta < 66 and f['en'] == 'mundo':
            lo, hi = ta, 66.0
            for _ in range(9): m_ = (lo + hi)/2; lo, hi = (m_, hi) if lejos(m_) else (lo, m_)
            ta = hi
        A = T + RF @ rx(math.radians(ta)) @ q['pie']; po = W['Cadera'] @ (q['po'] + V(g*f['rod'][0], f['rod'][1], 0)) + RF @ V(0, 0, .55); K_, A2, k = dos(H, A, q['a'], q['b'], po, 1.12); u = uni(A2 - H); w_ = (K_ - H) - u*np.dot(K_ - H, u)
        return dict(A=A, v=uni(w_) if np.linalg.norm(w_) > 1e-5 else uni(po - u*np.dot(po, u)), RP=RF @ rx(math.radians(ta)), RT=RF, pn=f['punta'], k=1.0, piso=f['en'] == 'mundo')
    def _arco(s, L, H, piso=False):
        """Varios puntos con peso, mezclados en arco alrededor de H (derecho, si todos están en el piso)."""
        if piso: return sum(w*A for w, A in L)
        d, ac = None, 0.0
        for w, A in L: u = uni(A - H); ac += w; d = u if d is None else _entre_dir(d, u, w/ac)
        return H + d*sum(w*float(np.linalg.norm(A - H)) for w, A in L)
    def pierna(s, p, l):
        q = s.pi[l]; P, W, pos, S = s.P, s.W, s.pos, s.S; H = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera']); L = [(w, s._pierna1(l, f)) for w, f in _iguales(_pares(p['piernas'][l]))]
        if len(L) == 1: r = L[0][1]
        else:
            piso = all(x['piso'] for _, x in L); A = s._arco([(w, x['A']) for w, x in L], H, piso); r = dict(k=sum(w*x['k'] for w, x in L), pn=sum(w*x['pn'] for w, x in L)); v = sum(w*x['v'] for w, x in L); r['v'] = uni(v) if np.linalg.norm(v) > .05 else L[0][1]['v']; ac = 0.0
            for w, x in L: ac += w; r['RP'], r['RT'] = (x['RP'], x['RT']) if ac == w else (mezcla_giro(r['RP'], x['RP'], w/ac), mezcla_giro(r['RT'], x['RT'], w/ac))
            if piso: di = float(np.linalg.norm((L[0][1]['A'] - L[-1][1]['A'])[[0, 2]])); A = A + Y_*math.sin(math.pi*lim(L[-1][0]))*min(.10, .32*di)          # un pie que cambia de lugar se levanta solo
            else: A = A + Y_*max(0.0, .085 - A[1])
            r['A'] = A
        K_, A2, k = dos(H, r['A'], q['a']*r['k'], q['b']*r['k'], r['v'], 1.12); k *= r['k']; u = uni(A2 - H); w_ = (K_ - H) - u*np.dot(K_ - H, u); v = uni(w_) if np.linalg.norm(w_) > 1e-5 else r['v']; RP = r['RP']
        NN = np.cross(u, v); an = k**-.4; WM = _marco(K_ - H, NN) @ q['A'].T; WC = _marco(A2 - K_, NN) @ q['B'].T
        W['Muslo' + l] = WM; pos['Muslo' + l] = H; S['Muslo' + l] = np.array([an, k, an]); W['Nalga' + l] = mezcla_giro(W['Cadera'], WM, .5); pos['Nalga' + l] = H; S['Nalga' + l] = np.ones(3); W['Rodilla' + l] = mezcla_giro(WM, WC, .5); pos['Rodilla' + l] = K_; S['Rodilla' + l] = np.ones(3)*1.02
        W['Canilla' + l] = WC; pos['Canilla' + l] = K_; S['Canilla' + l] = np.array([an, k, an]); W['Pie' + l] = RP; pos['Pie' + l] = A2; S['Pie' + l] = np.ones(3); pos['Punta' + l] = A2 - RP @ q['pie']; W['Punta' + l] = r['RT'] @ rx(math.radians(r['pn'])); S['Punta' + l] = np.ones(3)
        for n in ('Nalga', 'Muslo', 'Rodilla', 'Canilla', 'Pie', 'Punta'): s.K[n + l] = 1.0
    def ruedo(s, l):
        """El ruedo del short va con el muslo, pero cuelga: por abajo se despega y por arriba se apoya."""
        H = s.pos['Muslo' + l]; WM, WC = s.W['Muslo' + l], s.W['Cadera']; d = uni(s.pos['Canilla' + l] - H); alza = lim(1 + d[1]*1.0, 0, 1.6)
        for i in range(4):
            n = f'Ruedo{l}{i}'; r = s.P[n] - s.P['Muslo' + l]; a, b = H + WM @ r, H + mezcla_giro(WC, WM, .60) @ r; q = a*.80 + b*.20; q = q - Y_*.060*alza*(1 if (WM @ (r - V(0, r[1], 0)))[1] < .02 else .25); e = q - H; t = lim(float(e @ d), 0, .36); o = e - d*float(e @ d); L = float(np.linalg.norm(o)); mn_ = .152 + .050*(1 - t/.36)
            if L < mn_: q = q + (uni(o) if L > 1e-5 else WM @ Z_)*(mn_ - L)
            s.W[n] = mezcla_giro(WC, WM, .86); s.pos[n] = q; s.S[n] = np.ones(3); s.K[n] = 1.0

    def _brazo1(s, p, l, q):
        """Un brazo pedido de una sola manera: hombro, muñeca, hacia dónde dobla el codo, giro de la mano, puño y estirón."""
        b = s.br[l]; P, W, pos = s.P, s.W, s.pos; g = LAD[l]; Rp = W['Pecho']; R, f = s.en(q['en']); H0 = pos['Pecho'] + Rp @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if g > 0 else 1], float))
        sube_ = lambda T: Rp @ (lambda v: V(-g*.034*lim(-v[0]*g*3, 0, 1), .056*lim(v[1]*2.0, -.3, 1), .066*lim(v[2]*2.0, -1, 1)))(Rp.T @ (T - H0))
        if 'b' in q: db, da = R @ uni(np.asarray(q['b'], float)), R @ uni(np.asarray(q['a'], float)); k = q['est']; H = H0 + sube_(H0 + db*b['a'] + da*b['b']); E = H + db*b['a']*k; M = E + da*b['b']*k
        else: T = f(q['p']); H = H0 + sube_(T); po = Rp @ (np.asarray(q['codo'], float) if q['codo'] is not None else V(g*1.0, -.70, -.45)); E, M, k = dos(H, T, b['a'], b['b'], po, 1.14); da = uni(M - E)
        D = R @ uni(np.asarray(q['d'], float)) if q['d'] is not None else da; u = uni(M - H); v = (E - H) - u*np.dot(E - H, u); at = Rp @ V(g, -.7, -.45); v = uni(v) if np.linalg.norm(v) > 1e-4 else uni(at - u*np.dot(at, u)); WA = _marco(M - E, np.cross(u, v)) @ b['B'].T
        n = R @ np.asarray(q['n'], float) if q['n'] is not None else WA @ b['n']; n = n - D*np.dot(n, D); n = uni(n) if np.linalg.norm(n) > 1e-4 else uni(np.cross(D, Y_)); pu = lim(q['puno'], -.25, 1.05); return dict(H=H, M=M, v=v, WH=_marco(D, n) @ b['M'].T, k=k, pu=pu, pg=pu if q['pulgar'] is None else q['pulgar'])
    def brazo(s, p, l):
        b = s.br[l]; P, W, pos, S = s.P, s.W, s.pos, s.S; Rp = W['Pecho']; L = [(w, s._brazo1(p, l, q)) for w, q in _iguales(_pares(p['brazos'][l]))]; r = L[0][1]
        if len(L) > 1:
            H = sum(w*x['H'] for w, x in L); v = sum(w*x['v'] for w, x in L); r = dict(H=H, M=s._arco([(w, x['M']) for w, x in L], H), v=uni(v) if np.linalg.norm(v) > .05 else r['v'], **{k: sum(w*x[k] for w, x in L) for k in ('k', 'pu', 'pg')}); ac = 0.0
            for w, x in L: ac += w; r['WH'] = x['WH'] if ac == w else mezcla_giro(r['WH'], x['WH'], w/ac)
        H, k = r['H'], r['k']; E, M, k2 = dos(H, r['M'], b['a']*k, b['b']*k, r['v'], 1.02); k *= k2; u = uni(M - H); v = (E - H) - u*np.dot(E - H, u); v = uni(v) if np.linalg.norm(v) > 1e-4 else r['v']; NN = np.cross(u, v); WH = r['WH']
        W['Hombro' + l] = Rp @ mezcla_giro(np.eye(3), _arco(b['A'][:, 0], uni(Rp.T @ (E - H))), .5); pos['Hombro' + l] = H; S['Hombro' + l] = np.ones(3); an = k**-.4; WB = _marco(E - H, NN) @ b['A'].T; WA = _marco(M - E, NN) @ b['B'].T; W['Brazo' + l] = WB; pos['Brazo' + l] = H; S['Brazo' + l] = np.array([an, k, an]); W['Codo' + l] = mezcla_giro(WB, WA, .5); pos['Codo' + l] = E; S['Codo' + l] = np.ones(3)*1.03
        # el antebrazo acompaña el giro de la muñeca, para que la cuerda no se estrangule
        dif = WA.T @ WH; ax = uni(P['Mano' + l] - P['Antebrazo' + l]); w0 = b['w'] - ax*np.dot(b['w'], ax); w1 = dif @ b['w']; w1 = w1 - ax*np.dot(w1, ax); tw = math.atan2(float(np.dot(np.cross(uni(w0), uni(w1)), ax)), float(np.dot(uni(w0), uni(w1))))
        an_ = s.tuerce.get(l); tw = tw if an_ is None else tw + TAU*round((an_ - tw)/TAU); s.tuerce[l] = tw if abs(tw) < 4.4 else None          # sin dar la vuelta de golpe entre dos cuadros
        W['Antebrazo' + l] = WA @ eje_giro(ax, tw*.55); pos['Antebrazo' + l] = E; S['Antebrazo' + l] = np.array([an, k, an]); W['Mano' + l] = WH; pos['Mano' + l] = M; S['Mano' + l] = np.ones(3)
        for n_ in ('Hombro', 'Brazo', 'Codo', 'Antebrazo', 'Mano'): s.K[n_ + l] = 1.0
        pu, pg = r['pu'], r['pg']; s.pon('Dedos' + l, eje_giro(b['w'], math.radians(-14 + 96*pu))); s.pon('Yemas' + l, eje_giro(b['w'], math.radians(-26 + 112*pu))); s.pon('Pulgar' + l, eje_giro(b['d'], -b['sg']*math.radians(58*lim(pg, -.3, 1))) @ eje_giro(b['n'], b['sg']*math.radians(40*lim(pg, -.3, 1))))

    def cola(s, p):
        o = s.pos['Cadera'] + s.W['Cadera'] @ (s.P['Cola0'] - s.P['Cadera']); f = s.en('cuerpo')[1]; Q = s.cola_m if s.cola_m is not None else [f(q) for q in (COLA0 if p['cola'] is None else p['cola'])]; pts = curva_larga([o] + [np.array([q[0], max(q[1], .075), q[2]]) for q in Q], B.NK, B.LK, s.W['Cadera'] @ V(0, -.25, -1)); x = s.W['Cadera'] @ X_
        for i in range(B.NK): d = uni(pts[i + 1] - pts[i]); x = uni(x - d*np.dot(x, d)); n = f'Cola{i}'; s.W[n] = np.column_stack([x, d, np.cross(x, d)]) @ s.m.ejes[n].T; s.pos[n] = pts[i]; s.S[n] = np.ones(3); s.K[n] = 1.0
        s.punta, s.punta_d = pts[-1] - uni(pts[-1] - pts[-2])*.030, uni(pts[-1] - pts[-2])

    def puesto(s, p):
        """Lo que va puesto, pegado a su hueso. El mongkhon puede estar en la cabeza, guardado o en otra parte."""
        c = p['corona']
        if isinstance(c, list): c = [(w, lugar('cabeza', s.P['Mongkhon']) if q == 'nin' else q) for w, q in c if q is not None]; c = c or None
        if isinstance(c, str) and c == 'nin': s.pon('Mongkhon')
        elif c is None: s.pon('Mongkhon', None, S=.002); s.K['Mongkhon'] = .002
        else: o, R, e = s.lugar(c); s.libre('Mongkhon', o, R, e)
        for n in s.m.orden:
            if n not in s.W and n not in s.fx and not n.startswith('Luz') and s.padre[n] in s.W: s.pon(n)
    def encendido(s, p):
        q = p['luz']; t = q.get('todo', 0.0)
        for n, h in B.LUCES:
            c = n[3:]; v = q.get(c, q.get(c[:-1], t) if c[-1] in 'DI' else q.get('Cola', t) if c.startswith('Cola') else t); s.W[n], s.pos[n], s.K[n] = s.W[h], s.pos[h], s.K[h]; s.S[n] = np.asarray(s.S[h])*(1.0 if v > .5 else .002)

class Resortes:
    """Lo que cuelga: orejas, cintas, hebras, paño, flores y borlas. Cada pieza es una masa atada a su madre: se atrasa, cae con su peso y no baja del piso."""
    DT = 1/240
    #       pieza       Hz  freno tope aire peso radio
    G = [[(f'Cinta{l}{q}0', 3.0, .20, 95, 3.0, .85, .01) for l in 'DI' for q in (0, 1)] + [(f'Hebra{l}0', 2.8, .22, 100, 1.2, .9, .01) for l in 'DI'] + [(f'Pano{q}0', 2.6, .28, 70, 2.0, .9, .01) for q in (0, 1)] + [(f'Ramo{q}', 2.6, .18, 80, .8, 1.0, .01) for q in range(3)] + [('Borla', 2.2, .20, 60, .4, 1.0, .01), ('Trofeos', 2.4, .22, 60, .4, 1.0, .01), ('MongkhonCola', 6.0, .30, 10, .3, .05, .01)],
         [(f'Cinta{l}{q}1', 3.2, .18, 60, 3.4, .85, .01) for l in 'DI' for q in (0, 1)] + [(f'Hebra{l}1', 3.0, .20, 60, 1.2, .9, .01) for l in 'DI'] + [(f'Pano{q}1', 2.8, .26, 50, 2.4, .9, .01) for q in (0, 1)],
         [(f'Cinta{l}{q}2', 3.4, .16, 60, 3.8, .85, .01) for l in 'DI' for q in (0, 1)] + [(f'Hebra{l}2', 3.2, .18, 60, 1.2, .9, .01) for l in 'DI'] + [(f'Pano{q}2', 3.0, .24, 50, 2.8, .9, .01) for q in (0, 1)]]
    def __init__(s, a):
        s.a = a; s.gs = []; vec = {**{f'Cinta{l}{q}{i}': v[1] for (l, q, i), v in R_.CINTA.items()}, **{f'Hebra{l}{i}': v[1] for (l, i), v in R_.COLA_C.items()}, **{f'Pano{q}{i}': v[1] for (q, i), v in R_.PA.items()}, **{f'Ramo{q}': R_.MK['ramo', q][1] for q in range(3)}, **{q: R_.GU_[q][1] for q in ('Borla', 'Trofeos')}, 'MongkhonCola': R_.MK['cola'][1]}
        for L in s.G:
            n, hz, ze, tope, aire, peso, r = zip(*L); v = np.array([vec[q] for q in n], float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2*.35, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)))
        s.reinicia()
    COLA = np.array([8.5, 5.4, 3.8, 3.0, 2.4]); FRENO = .46          # vueltas por segundo de cada punto de la cola: la base manda, la punta llega tarde
    def _cola(s, p, dt):
        e = s.a; R = mat(p['girar']); ej = np.asarray(p['eje'], float); o0 = np.asarray(p['raiz'], float) + ej - R @ ej; T = np.array([o0 + R @ np.asarray(q, float) for q in (COLA0 if p['cola'] is None else p['cola'])])
        if s.kq is None: s.kq, s.ku, s.kt = T.copy(), np.zeros_like(T), T.copy()
        om = (TAU*s.COLA[:len(T)])[:, None]; n = max(1, int(round(dt/s.DT))); h = dt/n; T0 = s.kt
        for i in range(n):
            Ti = T0 + (T - T0)*(i + 1)/n; s.ku = s.ku + (om**2*(Ti - s.kq) - 2*s.FRENO*om*s.ku + np.asarray(p['viento'], float)*.6)*h; s.kq = s.kq + s.ku*h; b = s.kq[:, 1] < .075; s.kq[b, 1] = .075; s.ku[b] *= .8
        s.kt = T; e.cola_m = s.kq
    def reinicia(s):
        s.a.ant = {}; s.a.tuerce = {}; s.kq = None; s.a.cola_m = None
        for g in s.gs: g['q'] = None
    def paso(s, p, t, dt):
        e = s.a; s._cola(p, dt); e.resolver(p, t); vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        for g in s.gs:
            for n in g['n']: e.pon(n)
            W0 = np.array([e.W[n] for n in g['n']]); x = np.array([e.pos[n] for n in g['n']]); I = np.tile(np.eye(3), (len(g['n']), 1, 1))
            for _ in range(ny): Wn = actor.Resortes._paso(s, g, W0, x, I, vi, h)
            for n, q in zip(g['n'], Wn): e.W[n] = q
        e.ant = {n: (e.W[n], e.pos[n]) for n in ('Cadera', 'Pecho', 'Cabeza')}; return s._salida(p, t)
    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; no = e.m.nombre
        for n in e.m.orden:
            if n in e.fx or n == no or n not in W: continue
            o[n] = dict(r=W[n] @ e.m.eje(n), t=pos[n] - P[n], s=S.get(n, np.ones(3)))
        for n, q in ((p['fx'](e) if callable(p['fx']) else p['fx']) if e.fx else {}).items(): o[n] = dict(r=mat(q.get('g', (0, 0, 0))), t=np.asarray(q['p'], float) - P[n], s=np.asarray(q.get('s', 1.0), float)*np.ones(3))
        if p.get('final'): p['final'](e, o)
        return o
