"""Actuación de la Pulga luchadora: dos patas de resorte, cuatro brazos, capa de tela y una garrapata en el hombro.

Una postura es un diccionario; lo que no se nombra queda como en BASE:

    raiz=(x, y, z) girar=(x, y, z) eje=(0, .60, 0) aplasta=1     todo el cuerpo: se corre y gira alrededor de «eje»; aplasta < 1 = más baja y más ancha
    cad=(x, y, z) cadg=(x, y, z) panza=(..) pecho=(..)           la cadera se corre y gira; la guata y el pecho giran sobre ella
    cab=(x, y, z) cabp=(x, y, z)                                 la cabeza: hacia dónde mira respecto del rumbo del cuerpo (no la arrastra el pecho) y cuánto se corre
    pies=dict(D=pie(...), I=pie(...))                            dónde pisa la bola del pie, medido desde su lugar de reposo
    manos={'1D': mano(...), '1I':.., '2D':.., '2I':..}           1 = brazos de arriba, 2 = los de abajo; la muñeca va al punto p del espacio «en»
    mira parp bajo ceno feliz paz aprieta equis mareo agua pup abre cejas boca lengua          la cara (parp: 0 abierto, 1 cerrado)
    antenas=((atrás, abre), (..)) cresta=1 gaster=(sube, lado) panzon=1                        antenas, cresta erizada, la panza de atrás y cuánto está llena
    capa=dict(toma={(fila, columna): lugar}, viento=(x, y, z))   de qué puntas la tiene agarrada · tirante=lugar(...) cinturon=lugar(...)
    roncha=dict(en, mira, cara, ojos, brazos, infla, aplasta, agua, patas, cejas) · estira = cuánto pueden alargarse los brazos

Grados para los giros (x positivo = hacia adelante, y = hacia su izquierda). Medidas en bloques. Lo que cuelga y la capa se simulan encima.
"""
import copy, math
import numpy as np
from pulga_formas import *
from blando import marco3
import actor, pano as PA
from actor import ks, seno, campana, lim, sube, pulso, lugar, mat, _lista, mezcla_giro, lleva, FORMA
import pulga as C, pulga_cuerpo as B, pulga_roncha as O

X_, Y_, Z_ = X, Y, Z; BR = ('1D', '1I', '2D', '2I'); LAD = {'D': 1, 'I': -1}
def cadena(t, A, *pasos):
    """De un lugar (o una mano) a otro: cadena(t, A, (desde, hasta, B), ...). Se puede repetir el mismo lugar."""
    for i in range(len(pasos) - 1, -1, -1):
        a, b, B_ = pasos[i]
        if t >= b: return B_
        if t > a: w = suave((t - a)/(b - a)); return [(q*(1 - w), l) for q, l in _lista(pasos[i - 1][2] if i else A)] + [(q*w, l) for q, l in _lista(B_)]
    return A
def ejes(arriba, frente):
    """Giro para un lugar(): hacia dónde queda su cabeza y hacia dónde mira."""
    y = uni(np.asarray(arriba, float)); z = np.asarray(frente, float); z = uni(z - y*np.dot(z, y)); return np.column_stack([np.cross(y, z), y, z])
def pata(x, y, z=0.0, talon=-30, punta=-5, rod=(0, 0), giro=0, en='cuerpo'): return pie(x, y, z, talon, giro, en, punta, rod)          # en el aire: medida en el cuerpo
def pie(x=0.0, y=0.0, z=0.0, talon=0.0, giro=0.0, en='mundo', punta=0.0, rod=(0, 0)):
    """La bola del pie, corrida desde su lugar de reposo. talon: grados que levanta el talón; punta: dobla los dedos; rod: abre y sube la rodilla."""
    return dict(p=(x, y, z), talon=talon, giro=giro, en=en, punta=punta, rod=rod)
def mano(p, en='pecho', d=(0, 0, 1), n=None, codo=None, puno=.25, pulgar=None, abre=0.0):
    """La muñeca en p; d = hacia dónde apuntan los dedos; n = hacia dónde mira la palma (por omisión, hacia adentro); codo = hacia dónde se va el codo. Todo en los ejes de «en»."""
    return dict(p=p, en=en, d=d, n=n, codo=codo, puno=puno, pulgar=pulgar, abre=abre)
BRZ0 = dict(D=(.050, -.030, .050), I=(-.050, -.030, .050))          # los brazos de Roncha si nadie dice nada
RO0 = dict(en=None, mira=(0, 0), cara='risa', ojos='abre', brazos={}, infla=1.0, aplasta=1.0, agua=0.0, patas=(0, 0), cejas=(0, 0), tam=1.0, bota=(0, 0), late=1.0, pup=1.0)
R_HOMBRO = lugar('pecho', (-.232, .876, -.010), (0, -10, 4), 1.14)          # su puesto de siempre: el hombro izquierdo
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .60, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), cabs=1.0, respira=.3, pies={}, manos={}, hombros=(0, 0),
            mira=(0, 0), parp=(.22, .22), bajo=(.25, .25), ceno=(8, 8), feliz=0.0, paz=0.0, aprieta=0.0, equis=0.0, mareo=0.0, agua=0.0, pup=1.0, abre=1.0, cejas=((0, 6), (0, 6)), boca=0.0, lengua=0.0,
            antenas=((0, 0), (0, 0)), cresta=1.0, gaster=(0, 0), panzon=1.0, capa={}, tirante=None, cinturon=None, roncha={}, viento=(0, 0, 0), estira=1.42, fx={}, final=None)
PIES0 = dict(D=pie(), I=pie()); MANOS0 = {'1D': mano((.250, .575, .110), 'cadera', (-.55, -.30, .78), (-.85, -.3, -.5), (1, .1, -.35), .72), '1I': mano((-.250, .575, .110), 'cadera', (.55, -.30, .78), (.85, -.3, -.5), (-1, .1, -.35), .72),
                                         '2D': mano((.110, .705, .165), 'pecho', (-.95, .10, .10), (0, .1, -1), (.9, -.7, .1), .30), '2I': mano((-.100, .690, .172), 'pecho', (.95, .15, .10), (0, .1, -1), (-.9, -.7, .1), .30)}
CAPA0 = dict(toma={}, viento=(0, 0, 0))
ANIDA = dict(pies=PIES0, manos=MANOS0, capa=CAPA0, roncha=RO0)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    for a in ANIDA:
        if a in k and b is not None and isinstance(b.get(a), dict): k = dict(k, **{a: {**b[a], **k[a]}})
    p.update(k); return p
def espejo(p):
    """La misma postura para el otro lado (menos Roncha, que tiene su hombro)."""
    v = lambda a: (-a[0], a[1], a[2]); g = lambda a: (a[0], -a[1], -a[2]); q = dict(p)
    for a in ('raiz', 'cad', 'cabp'): q[a] = v(p[a])
    for a in ('girar', 'cadg', 'panza', 'pecho', 'cab'): q[a] = g(p[a])
    for a in ('parp', 'bajo', 'ceno', 'cejas', 'antenas', 'hombros'): q[a] = (p[a][1], p[a][0])
    q['mira'] = (-p['mira'][0], p['mira'][1]); q['gaster'] = (p['gaster'][0], -p['gaster'][1]); M = {**MANOS0, **p['manos']}; F = {**PIES0, **p['pies']}
    ma = lambda h: [(w, dict(l, p=v(l['p']), d=v(l['d']), n=None if l['n'] is None else v(l['n']), codo=None if l['codo'] is None else v(l['codo']), en=l['en'][:-1] + 'DI'['ID'.index(l['en'][-1])] if l['en'] in BR else l['en'])) for w, l in _lista(h)]
    q['manos'] = {a: ma(M[a[0] + 'DI'['ID'.index(a[1])]]) for a in BR}; q['pies'] = {a: [(w, dict(l, p=v(l['p']), giro=-l['giro'])) for w, l in _lista(F['DI'['ID'.index(a)]])] for a in 'DI'}; return q

# ------------------------------------------------------------------------------ de postura en postura
def _entera(p): return dict(p, **{a: {**d, **p.get(a, {})} for a, d in ANIDA.items()})
_num = lambda L: isinstance(L, tuple) and len(L) and isinstance(L[-1], (int, float, np.floating))          # un corrimiento (x, y, z), no un lugar
def _pares(L): return [(1.0, L)] if isinstance(L, dict) or _num(L) else [q for q in L if q[0] > 1e-4]
def mezcla(a, b, w):
    """Entre dos valores de una postura, sean lo que sean."""
    if w <= 0: return a
    if w >= 1: return b
    if isinstance(a, dict) and isinstance(b, dict):
        if 'en' in a and 'en' in b and 'p' in a: return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)]
        if 'raiz' in a: a, b = _entera(a), _entera(b)
        if 'brazos' in a and 'brazos' in b: a, b = (dict(q, brazos={**BRZ0, **(q['brazos'] or {})}) for q in (a, b))
        return {k: mezcla(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if isinstance(a, list) or isinstance(b, list) or (_num(a) and isinstance(b, dict) and 'en' in b) or (_num(b) and isinstance(a, dict) and 'en' in a): return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)] if a is not None and b is not None else (a if w < .5 else b)
    if a is None or b is None or isinstance(a, str) or isinstance(b, str) or callable(a) or callable(b): return a if w < .5 else b
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(mezcla(x, y, w) for x, y in zip(a, b))
    if isinstance(a, tuple) or isinstance(b, tuple): return a if w < .5 else b
    return a*(1 - w) + b*w
def _pasa(a, b, w):
    """Como mezcla, pero deja que las formas elásticas se pasen de largo (w fuera de 0 a 1) en los números."""
    if 0 <= w <= 1: return mezcla(a, b, w)
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(_pasa(x, y, w) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict) and not ('en' in a and 'p' in a): return {k: _pasa(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if isinstance(a, dict) and isinstance(b, dict) and a.get('en') == b.get('en') and 'd' in a: return {k: (_pasa(a[k], b[k], w) if k in ('p', 'puno') else mezcla(a[k], b[k], lim(w))) for k in a}
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a*(1 - w) + b*w
    return mezcla(a, b, lim(w))
ANTES = dict(cad=.045, cadg=.045, panza=.025, pecho=.0, manos=-.02, cab=.035, mira=.075, parp=.06, cejas=.04, antenas=-.05, gaster=-.05, roncha=-.06, boca=.02)          # lo que arranca antes (+) o después (-): la cadera empuja, el pecho sigue, los ojos ya llegaron
def sec(t, *K, antes=ANTES):
    """De postura en postura: K = (segundo, postura[, forma]). forma: s suave, l pareja, a acelera, d frena, r se pasa y vuelve, R rebota, p salta."""
    out = {}; K = [(q[0], _entera(con(None, **q[1])), *q[2:]) for q in K]
    for c in {k for q in K for k in q[1]}:
        if c in ('fx', 'final'): continue
        u = t + antes.get(c, 0.0)*lim((t - K[0][0])/.16); v = lambda q: q[1].get(c, BASE.get(c))
        if u <= K[0][0]: out[c] = v(K[0]); continue
        if u >= K[-1][0]: out[c] = v(K[-1]); continue
        i = 0
        while K[i + 1][0] <= u: i += 1
        w = FORMA[K[i + 1][2] if len(K[i + 1]) > 2 else 's']((u - K[i][0])/(K[i + 1][0] - K[i][0])); out[c] = _pasa(v(K[i]), v(K[i + 1]), w)
    return con(None, **out)

# ------------------------------------------------------------------------------ el cuerpo
def _arco(a, b):
    """El giro más corto que lleva a hacia b."""
    c = np.cross(a, b); n = np.linalg.norm(c); return np.eye(3) if n < 1e-8 else eje_giro(c/n, math.atan2(n, float(np.dot(a, b))))
def _marco(d, n):
    d = uni(d); n = np.asarray(n, float); n = n - d*np.dot(n, d); n = uni(n) if np.linalg.norm(n) > 1e-6 else uni(np.cross(d, X_ if abs(d[0]) < .8 else Y_)); return np.column_stack([d, n, np.cross(d, n)])
def dos(S, T, a, b, polo, estira=1.25):
    """Codo o rodilla: de S a T con dos huesos de largo a y b, doblando hacia «polo». Devuelve (coyuntura, punta alcanzada, cuánto se estiró)."""
    v = T - S; L = float(np.linalg.norm(v)); u = v/max(L, 1e-9); k = 1.0
    if L > (a + b)*.995: k = min(estira, L/((a + b)*.995))
    a, b = a*k, b*k; L = min(L, (a + b)*.9995); L = max(L, abs(a - b)*1.02 + 1e-4); c = (a*a + L*L - b*b)/(2*L); h = math.sqrt(max(0.0, a*a - c*c)); p = np.asarray(polo, float); p = p - u*np.dot(p, u); p = uni(p) if np.linalg.norm(p) > 1e-6 else uni(np.cross(u, X_)); return S + u*c + p*h, S + u*L, k

class Actor:
    T = None
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = m.madre; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; P = s.P
        s.br, s.pi = {}, {}
        for i in BR:
            H, Co, W = P['Brazo' + i], P['Antebrazo' + i], P['Mano' + i]; u = uni(W - H); q = uni((Co - H) - u*np.dot(Co - H, u)); N = np.cross(u, q); z = B.ZP['mano' + i]; s.br[i] = dict(a=float(np.linalg.norm(Co - H)), b=float(np.linalg.norm(W - Co)), A=_marco(Co - H, N), B=_marco(W - Co, N), M=np.column_stack([z['d'], z['n'], z['w']]), **z)
        for l in 'DI':
            H, K, A, Bo = P['Muslo' + l], P['Canilla' + l], P['Pie' + l], P['Punta' + l]; u = uni(A - H); q = uni((K - H) - u*np.dot(K - H, u)); N = np.cross(u, q); s.pi[l] = dict(a=float(np.linalg.norm(K - H)), b=float(np.linalg.norm(A - K)), A=_marco(K - H, N), B=_marco(A - K, N), po=q, pie=A - Bo)
        for l in 'DI': s.P['Cordon' + l] = np.zeros(3)          # la punta de cada cordón de la máscara: ejes con «y» hacia la cabeza, como quien cuelga de él
    # ---- espacios
    def en(s, en):
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'cuerpo': return s.R0, lambda p: s.o0 + s.R0 @ np.asarray(p, float)          # medidas de la pose de reposo, siguiendo al cuerpo entero
        if en == 'suelo': return s.Rs, lambda p: s.os + s.Rs @ np.asarray(p, float)          # el piso donde está parada, solo con su rumbo
        if en == 'mano_cin': o = s.ant.get('Mano1I', (0, s.P['Mano1I']))[1]; return s.R0, lambda p: o + s.R0 @ np.asarray(p, float)          # donde está la mano, con los ejes del cuerpo
        if en == 'capa_punta': R, o = s.ant.get('Capa56', (np.eye(3), s.P['Capa56'])); return R, lambda p: o + R @ np.asarray(p, float)          # la punta de la capa: ejes de la tela
        if en in BR: en = 'Mano' + en
        if en == 'cabeza_pie': R, o = s.W['Cabeza'], s.pos['Cabeza']; q = s.P['Cabeza']; return R, lambda p: o + R @ (C.HC - q + np.asarray(p, float)*V(1, 1, 1) - V(s.P['PuntaI'][0] + .14, s.P['PuntaI'][1], s.P['PuntaI'][2]))
        n = dict(cadera='Cadera', panza='Panza', pecho='Pecho', cabeza='Cabeza', roncha='Roncha', cinturon='Cinturon', gaster='Gaster1').get(en, en); R, o = (s.W[n], s.pos[n]) if n in s.W else s.ant.get(n, (np.eye(3), s.P[n])); q = s.P[n]; k = s.K.get(n, 1.0); return R, lambda p: o + R @ (k*(np.asarray(p, float) - q))
    def lugar(s, L):
        L = _pares(L); tot = sum(w for w, _ in L); p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L: Rw, f = s.en(l['en']); w = w/tot; p = p + f(l['p'])*w; e += l['s']*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e
    def pon(s, n, R=None, dt=(0, 0, 0), S=None):
        pa = s.padre[n]; k = s.K.get(pa, 1.0); s.W[n] = s.W[pa] if R is None else s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (k*(s.P[n] - s.P[pa] + np.asarray(dt, float))); s.K[n] = k; s.S[n] = np.ones(3)*k if S is None else np.asarray(S, float)*k*np.ones(3)

    # ---- postura sin inercia
    def resolver(s, p, t=0.0):
        P = s.P; no = s.m.nombre; s.W, s.pos, s.S, s.K = {no: np.eye(3)}, {no: np.zeros(3)}, {no: np.ones(3)}, {no: 1.0}; W, pos, S, K = s.W, s.pos, s.S, s.K; s.p = p; p = s.p = _entera(p)
        s.R0 = R = mat(p['girar']); ej = np.asarray(p['eje'], float); s.o0 = np.asarray(p['raiz'], float) + ej - R @ ej; f = R @ Z_; yaw = math.atan2(f[0], f[2]) if math.hypot(f[0], f[2]) > .2 else 0.0; s.Rs = ry(yaw); s.os = s.o0*V(1, 0, 1); a = p['aplasta']; an = a**-.5; b = p['respira']
        W['Cadera'] = R @ mat(p['cadg']); pos['Cadera'] = s.o0 + R @ (P['Cadera'] + np.asarray(p['cad'], float) + V(0, (a - 1)*.40, 0)); S['Cadera'] = np.array([an, a, an]); K['Cadera'] = 1.0
        ant, Ra = 'Cadera', W['Cadera']
        for n, g, res in (('Panza', p['panza'], .4), ('Pecho', p['pecho'], 1.0)): W[n] = Ra @ mat(g); pos[n] = pos[ant] + Ra @ ((P[n] - P[ant])*V(1, a, 1)); q = 1 + .016*b*res; S[n] = np.array([an*q, a, an*(1 + .030*b*res)]); K[n] = 1.0; ant, Ra = n, W[n]
        Rh = R @ mat(p['cab']); W['Cuello'] = mezcla_giro(Ra, Rh, .45); pos['Cuello'] = pos['Pecho'] + Ra @ ((P['Cuello'] - P['Pecho'])*V(1, a, 1) + V(0, .004*b, 0)); S['Cuello'] = np.ones(3); K['Cuello'] = 1.0
        ac = a**.5; W['Cabeza'] = Rh; pos['Cabeza'] = pos['Cuello'] + W['Cuello'] @ (P['Cabeza'] - P['Cuello']) + Rh @ np.asarray(p['cabp'], float); S['Cabeza'] = np.array([ac**-.5, ac, ac**-.5])*p['cabs']; K['Cabeza'] = p['cabs']
        s.cara(p, t); s.pon('Tirantes'); m_ = (P['Cadera'] + P['Pecho'])/2
        if p['tirante'] is not None: q, Rt, e = s.lugar(p['tirante']); W['Tirante'], pos['Tirante'] = Rt, q
        else: W['Tirante'] = W['Pecho']; pos['Tirante'] = pos['Pecho'] + W['Pecho'] @ (P['Tirante'] - P['Pecho'])
        S['Tirante'] = np.ones(3); K['Tirante'] = 1.0
        if p['cinturon'] is not None: q, Rt, e = s.lugar(p['cinturon']); W['Cinturon'], pos['Cinturon'] = Rt, q; S['Cinturon'] = np.ones(3)*e; K['Cinturon'] = e
        else: s.pon('Cinturon'); S['Cinturon'] = np.array([an, 1, an])
        for l in 'DI': s.pierna(p, l)
        for i in BR: s.brazo(p, i)
        return s

    def cara(s, p, t):
        W, pos, S = s.W, s.pos, s.S; k = s.K['Cabeza']; s.pon('Nariz'); s.pon('Mandibula', giro(x=p['boca'])); q = lim(p['lengua']); s.pon('Lengua', giro(x=6*math.sin(t*9)*q), (0, 0, .045*q), (1, 1, 1 + .5*q))
        for i, l in enumerate('DI'):
            g = LAD[l]; s.pon('Ojo' + l, None, (0, 0, .010*(p['abre'] - 1))); s.K['Ojo' + l] = ke = k*(1 + (p['abre'] - 1)*.55); S['Ojo' + l] = np.ones(3)*ke; f, z, x, me, ap = p['feliz'], p['paz'], p['equis'], p['mareo'], p['aprieta']; ci = max(f, z, ap)
            q = p['parp'][i]; u = 44 - 58*lim(q, -.35, 1); lo = -44 + 28*p['bajo'][i]; u = u*(1 - ci) - 14*ci; lo = lo*(1 - ci) - 15*ci; lo = min(lo, u - .5); mm = p['mira'] if np.ndim(p['mira'][0]) == 0 else p['mira'][i]
            s.pon('Globo' + l, giro(x=-lim(mm[1], -30, 30), y=lim(mm[0], -36, 36))); s.pon('Pupila' + l, None, S=p['pup']); s.pon('Destello' + l, None, S=1.0 if u - lo > 16 and x < .5 and me < .5 else .002)
            ce = p['ceno'][i]*(1 - ci); s.pon('Parpado' + l, eje_giro(Z_, g*math.radians(ce)) @ giro(x=-u)); s.pon('Bajo' + l, eje_giro(Z_, -g*math.radians(ce*.3)) @ giro(x=-lo))
            for n, v in (('Risa', f*2.2 - 1.2), ('Paz', z*2.2 - 1.2), ('Aprieta', ap*2.2 - 1.2), ('Equis', x), ('Mareo', me), ('Agua', p['agua'])): s.pon(n + l, eje_giro(Z_, g*t*7.0) if n == 'Mareo' else None, S=max(.002, lim(v)))
            dy, an = p['cejas'][i]; s.pon('Ceja' + l, eje_giro(Z_, g*math.radians(an)) @ giro(x=-dy*220), (0, dy*.55, dy*.10))
        for i in range(3): s.pon(f'Cresta{i}', None, S=(1, p['cresta'], 1))
        for i, l in enumerate('DI'): a, f = p['antenas'][i]; s.pon(f'Antena{l}0', giro(x=-a) @ giro(z=-LAD[l]*f)); s.pon(f'Antena{l}1', giro(x=-a*.4)); s.pon(f'Antena{l}2', giro(x=-a*.4))

    def brazo(s, p, i):
        b = s.br[i]; P, W, pos, S = s.P, s.W, s.pos, s.S; g = LAD[i[1]]; L = _pares(p['manos'][i]); tot = sum(w for w, _ in L); T, D, N, Q = np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3); pu = pg = 0.0; Rp = W['Pecho']; e = B.ESC[int(i[0])]
        for w, q in L:
            w = w/tot; R, f = s.en(q['en']); T += f(q['p'])*w; d = uni(np.asarray(q['d'], float)); D += R @ d*w; n = np.asarray(q['n'] if q['n'] is not None else (-g, 0, 0), float); n = n - d*np.dot(n, d); n = uni(n) if np.linalg.norm(n) > 1e-4 else uni(np.cross(d, Y_)); N += R @ n*w
            Q += (R @ np.asarray(q['codo'], float) if q['codo'] is not None else Rp @ V(g*1.0, -.75, -.55))*w; pu += q['puno']*w; pg += (q['puno'] if q['pulgar'] is None else q['pulgar'])*w
        D = uni(D) if np.linalg.norm(D) > 1e-3 else Z_; h = p['hombros'][0 if g > 0 else 1]; H0 = pos['Pecho'] + Rp @ ((P['Hombro' + i] - P['Pecho'])*V(1, p['aplasta'], 1)); v = Rp.T @ (T - H0); sh = V(g*.012*lim(-v[0]*g*4, -1, 1)*-1, .022*lim(v[1]*2.5, -.4, 1) + .02*h, .020*lim(v[2]*2.5, -1, 1))*e; H = H0 + Rp @ sh
        E, M, k = dos(H, T, b['a'], b['b'], Q, p['estira']); u = uni(M - H); q = (E - H) - u*np.dot(E - H, u); q = uni(q) if np.linalg.norm(q) > 1e-5 else uni(Q - u*np.dot(Q, u)); NN = np.cross(u, q); W['Hombro' + i] = mezcla_giro(np.eye(3), _arco(b['A'][:, 0], uni(Rp.T @ (E - H))), .55); W['Hombro' + i] = Rp @ W['Hombro' + i]; pos['Hombro' + i] = H; S['Hombro' + i] = np.ones(3); s.K['Hombro' + i] = 1.0
        an = k**-.4; W['Brazo' + i] = _marco(E - H, NN) @ b['A'].T; pos['Brazo' + i] = H; S['Brazo' + i] = np.array([an, k, an]); W['Antebrazo' + i] = _marco(M - E, NN) @ b['B'].T; pos['Antebrazo' + i] = E; S['Antebrazo' + i] = np.array([an, k, an]); s.K['Brazo' + i] = s.K['Antebrazo' + i] = 1.0
        F = _marco(D, N); W['Mano' + i] = F @ b['M'].T; pos['Mano' + i] = M; S['Mano' + i] = np.ones(3); s.K['Mano' + i] = 1.0; pu = lim(pu, -.25, 1.05); s.pon('Dedos' + i, eje_giro(b['w'], math.radians(-14 + 96*pu))); s.pon('Yemas' + i, eje_giro(b['w'], math.radians(-22 + 100*pu))); s.pon('Pulgar' + i, eje_giro(b['d'], -b['sg']*math.radians(52*lim(pg, -.3, 1))) @ eje_giro(b['n'], b['sg']*math.radians(34*lim(pg, -.3, 1))))

    def pierna(s, p, l):
        q = s.pi[l]; P, W, pos, S = s.P, s.W, s.pos, s.S; g = LAD[l]; L = _pares(p['pies'][l]); tot = sum(w for w, _ in L); T = np.zeros(3); RF = None; ta = pn = ac = 0.0; ro = np.zeros(2)
        for w, f in L: w = w/tot; R, fn = s.en(f['en']); T += fn(P['Punta' + l] + np.asarray(f['p'], float))*w; ac += w; Rl = R @ ry(math.radians(f['giro'])); RF = Rl if RF is None else mezcla_giro(RF, Rl, w/ac); ta += f['talon']*w; pn += f['punta']*w; ro += np.asarray(f['rod'], float)*w
        H = pos['Cadera'] + W['Cadera'] @ ((P['Muslo' + l] - P['Cadera'])*V(1, p['aplasta'], 1)); mx = (q['a'] + q['b'])*.985
        lejos = lambda a: float(np.linalg.norm(T + RF @ rx(math.radians(a)) @ q['pie'] - H)) > mx
        if lejos(ta) and ta < 66 and all(f['en'] in ('mundo', 'suelo') for _, f in L):          # si no alcanza, levanta el talón: lo justo
            lo, hi = ta, 66.0
            for _ in range(9): m_ = (lo + hi)/2; lo, hi = (m_, hi) if lejos(m_) else (lo, m_)
            ta = hi
        A = T + RF @ rx(math.radians(ta)) @ q['pie']
        po = W['Cadera'] @ (q['po'] + V(g*ro[0], ro[1], 0)) + RF @ V(0, 0, .35); L_ = float(np.linalg.norm(A - H)); b_ = min(q['b'], q['a'] + max(0.0, L_ - .11))          # en cuclillas la canilla se acorta: si no, la rodilla se metería para adentro
        K, A2, k = dos(H, A, q['a'], b_, po, 1.35); u = uni(A2 - H); v = (K - H) - u*np.dot(K - H, u); v = uni(v) if np.linalg.norm(v) > 1e-5 else uni(po - u*np.dot(po, u)); NN = np.cross(u, v); an = k**-.4; RP = RF @ rx(math.radians(ta))
        W['Muslo' + l] = _marco(K - H, NN) @ q['A'].T; pos['Muslo' + l] = H; S['Muslo' + l] = np.array([an, k, an]); W['Rodilla' + l] = mezcla_giro(W['Muslo' + l], _marco(A2 - K, NN) @ q['B'].T, .45); pos['Rodilla' + l] = K; S['Rodilla' + l] = np.ones(3); W['Canilla' + l] = _marco(A2 - K, NN) @ q['B'].T; pos['Canilla' + l] = K; S['Canilla' + l] = np.array([an, k*b_/q['b'], an])
        W['Pie' + l] = RP; pos['Pie' + l] = A2; S['Pie' + l] = np.ones(3); pos['Punta' + l] = A2 - RP @ q['pie']; W['Punta' + l] = RF @ rx(math.radians(pn)); S['Punta' + l] = np.ones(3)
        for n in ('Muslo', 'Rodilla', 'Canilla', 'Pie', 'Punta'): s.K[n + l] = 1.0

    # ---- Roncha
    def roncha(s, p, t):
        q = p['roncha']; o, R, e = s.lugar(q['en'] or R_HOMBRO); e = max(.002, e*q['tam']); W, pos, S, K = s.W, s.pos, s.S, s.K; T_ = s.T or 4.0; w = TAU*max(1, round(1.3*T_))/T_*t*q['late']; W['Roncha'], pos['Roncha'] = R, o; S['Roncha'] = np.ones(3)*e; K['Roncha'] = e; P = s.P; inf = q['infla']; a = q['aplasta']*(1 + .020*math.sin(w)*q['late']); r0 = s.m.roncha; an = a**-.5
        pat = .030*lim((inf - 1)*2); cy = r0['CR'][1] - O.O_[1]; yc = cy*a + (r0['RR'][1]*(inf - 1)*a); C0 = o + R @ (e*V(0, yc, 0)); sc = np.array([an*inf, a*inf, an*inf]); W['RoCuerpo'] = R; pos['RoCuerpo'] = C0; S['RoCuerpo'] = sc*e; K['RoCuerpo'] = e
        ka = inf**.62 if inf > 1 else inf; mi = q['mira']; Rc = R @ giro(x=-mi[1] + 3*math.sin(w*.5 + .6)*q['late'], y=mi[0], z=3*math.sin(w*.5)*q['late']); pr = r0['RR'][2]*an*(inf - ka); W['RoCara'] = Rc; pos['RoCara'] = C0 + R @ (e*(ka*(P['RoCara'] - r0['CR']) + V(0, 0, pr*.97))) ; S['RoCara'] = np.array([an, a, an])*ka*e; K['RoCara'] = ka*e
        for i, l in enumerate('DI'):
            s.pon('RoOjo' + l); s.pon('RoPupila' + l, None, (LAD[l]*0 + .006*lim(mi[0]/30, -1, 1), .005*lim(mi[1]/30, -1, 1), 0), q['pup']); s.pon('RoAgua' + l, None, S=max(.002, lim(q['agua']))); dy, ag = q['cejas']; s.pon('RoCeja' + l, eje_giro(Z_, LAD[l]*math.radians(ag)), (0, dy, 0))
            for n, c in (('RoCierra', 'cierra'), ('RoFeliz', 'feliz')): s.pon(n + l, None, S=1.0 if q['ojos'] == c else .002)
        for n, c in (('RoRisa', 'risa'), ('RoGrito', 'grito'), ('RoMuda', 'muda'), ('RoPuchero', 'puchero')): s.pon(n, None, S=1.0 if q['cara'] == c else .002)
        kl = 1.0 + .22*(ka - 1); s.pon('RoCapa'); pos['RoCapa'] = C0 + R @ (e*(P['RoCapa'] - r0['CR'])*(inf**.9)); S['RoCapa'] = np.ones(3)*e*max(1, inf**.55)
        for i, l in enumerate('DI'):
            g = LAD[l]; h = C0 + R @ (e*(r0['HB'][l] - r0['CR'])*sc); d = q['brazos'].get(l) or V(g*.050, -.030, .050)
            L_ = _pares(d if isinstance(d, (dict, list)) else tuple(float(z_) for z_ in d)); tw = sum(w_ for w_, _ in L_); T = sum(((s.lugar(k_)[0] if isinstance(k_, dict) else h + R @ (e*np.asarray(k_, float)))*w_/tw for w_, k_ in L_), np.zeros(3))
            v = T - h; Lb = max(1e-4, float(np.linalg.norm(v))); d = v/Lb; kk = Lb/(r0['L']*e); fr = marco3(d, uni(np.cross(d, R @ Z_) + 1e-4)); W['RoBrazo' + l] = fr @ s.m.ejes['RoBrazo' + l].T; pos['RoBrazo' + l] = h; gr = max(.55, kk**-.30)*e*kl; S['RoBrazo' + l] = np.array([gr, kk*e, gr]); W['RoMano' + l] = W['RoBrazo' + l]; pos['RoMano' + l] = T; S['RoMano' + l] = np.ones(3)*e*kl; K['RoBrazo' + l] = K['RoMano' + l] = e
            x = q['patas'][i]; W['RoPata' + l] = R @ giro(x=x); pos['RoPata' + l] = o + R @ (e*(P['RoPata' + l] - O.O_ + V(0, .0, 0))); S['RoPata' + l] = np.ones(3)*e*kl; K['RoPata' + l] = e*kl; s.pon('RoBota' + l, giro(x=q['bota'][i] - x*.4))
            for j in range(2): n = f'RoGancho{l}{j}'; W[n] = R @ giro(z=g*6*math.sin(w + j)); pos[n] = C0 + R @ (e*(P[n] - r0['CR'])*sc); S[n] = np.ones(3)*e*kl; K[n] = e

    # ---- lo que choca con la capa
    def choques(s):
        W, pos, P = s.W, s.pos, s.P; f = lambda n, c, r, R=None: PA.elipsoide(pos[n] + W[n] @ (V(*c) - P[n]), W[n] if R is None else W[n] @ R, np.asarray(r)*(s.S[n] if R is None else 1)); L = [f('Pecho', (0, .784, -.004), (.176, .098, .132)), f('Panza', (0, .665, 0), (.122, .085, .102)), f('Cadera', (0, .530, 0), (.150, .096, .120)), f('Cabeza', (0, 1.075, .035), (.196, .178, .190))]; k = s.p['panzon']
        R = np.column_stack([X_, uni(np.cross(B.GD, X_)), B.GD])
        for i, (c, r) in enumerate(((.20, (.134, .128, .100)), (.50, (.146, .138, .105)), (.80, (.104, .100, .110)))): n = f'Gaster{i}'; L.append(PA.elipsoide(pos[n] + W[n] @ ((B.GA0 + B.GD*B.GL*c + V(0, .016, 0) - P[n])*k), W[n] @ R, np.asarray(r)*k))
        for i in BR: e = B.ESC[int(i[0])]; L += [PA.capsula(pos['Brazo' + i], pos['Antebrazo' + i], .056*e, .042*e), PA.capsula(pos['Antebrazo' + i], pos['Mano' + i], .046*e, .040*e)]
        for l in 'DI': L += [PA.capsula(pos['Muslo' + l], pos['Canilla' + l], .100, .060), PA.capsula(pos['Canilla' + l], pos['Pie' + l], .056, .052)]
        return L

# ------------------------------------------------------------------------------ inercia
class Resortes:
    DT = 1/240; _uno = actor.Resortes._uno; OM = 13.0          # lo más rápido que gira un cordón (rad/s): sin este tope da un latigazo entero en un solo cuadro
    #            pieza       Hz  freno tope aire peso
    G = [[('Gaster0', 2.3, .20, 26, .3, .15)] + [(f'Cresta{i}', 6.4 + .5*i, .20, 26, 1.0, .1) for i in range(3)] + [(f'Antena{l}0', 4.6, .16, 34, .5, .1) for l in 'DI'] + [(f'Lazo{l}0', 1.9, .22, 95, 2.2, 1.0) for l in 'DI'] + [('Solapa' + l, 5.2, .22, 15, 1.4, .1) for l in 'DI'],
         [('Gaster1', 2.7, .18, 24, .3, .15)] + [(f'Antena{l}1', 5.0, .15, 30, .5, .1) for l in 'DI'] + [(f'Lazo{l}1', 2.2, .20, 80, 2.4, 1.0) for l in 'DI'],
         [('Gaster2', 3.1, .17, 24, .3, .15)] + [(f'Antena{l}2', 4.4, .13, 36, .6, .15) for l in 'DI'] + [(f'Lazo{l}2', 2.4, .20, 80, 2.6, 1.0) for l in 'DI'], [(f'Lazo{l}3', 2.6, .20, 80, 2.8, 1.0) for l in 'DI']]
    CAE = tuple(f'Lazo{l}{i}' for l in 'DI' for i in range(4))          # cuelgan de verdad: buscan el suelo
    def __init__(s, a):
        s.a = a; P, m = a.P, a.m; s.gs = []
        for L in s.G + [[('RoCapa', 3.4, .20, 60, 1.6, .5)]]:
            v = []
            for q in L: x = np.concatenate([f[0] for f in m.piezas[q[0]]['caras']]) - P[q[0]]; d = np.linalg.norm(x, axis=1); v.append(x[d > np.percentile(d, 65)].mean(0))
            n, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), .010)))
        s.cp = m.capa; s.F0 = {k: v[1] for k, v in s.cp['D'].items()}; s.reinicia()
    def reinicia(s):
        s.a.ant = {}; s.r1 = {}; s.lado = {}; s.pano = PA.Pano(s.cp['molde'], gravedad=8.0, aire=3.4, freno=1.1, roce=.30, iter=16, sub=2, doblez=.12); s.pano.poner(s.cp['G'])
        for g in s.gs: g['q'] = None; g['dir'] = {}
    def agarre(s): e = s.a; W, o, q = e.W['Pecho'], e.pos['Pecho'], e.P['Pecho']; return np.array([o + W @ (B.agarre(c) - q) for c in range(B.CO)])
    def _paso(s, g, Wp, x, R, viento, dt):
        L = actor.Resortes._paso(s, g, Wp, x, R, viento, dt); D = g.setdefault('dir', {})
        for i, n in enumerate(g['n']):
            if n not in s.CAE: continue
            d = L[i] @ uni(g['v'][i]); a = D.get(n)
            if a is not None:
                an = math.acos(lim(float(np.dot(a, d)), -1, 1)); mx = s.OM*dt
                if an > mx: d2 = mezcla_giro(np.eye(3), _arco(a, d), mx/an) @ a; L[i] = _arco(d, d2) @ L[i]; g['u'][i] = g['u'][i]*.5; g['q'][i] = x[i] + d2*g['L'][i]; d = d2
            D[n] = d
        return L
    def _grupo(s, g, W0, x, vi, ny, h):
        I = np.tile(np.eye(3), (len(g['n']), 1, 1))
        for _ in range(ny): Wn = s._paso(g, W0, x, I, vi, h)
        return Wn
    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); p = e.p; W, pos, S, P, K = e.W, e.pos, e.S, e.P, e.K; vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        for j, g in enumerate(s.gs[:4]):
            for n in g['n']:
                R = None
                if n == 'Gaster0': a, l = p['gaster']; R = giro(x=-a, y=l) @ mezcla_giro(np.eye(3), W['Cadera'].T @ e.R0, .35)
                elif n.startswith('Gaster'): a, l = p['gaster']; R = giro(x=-a*.55, y=l*.6)
                elif n.startswith(('Antena', 'Cresta')): W0 = W[n]; e.pon(n, W[e.padre[n]].T @ W0 if n[-1] == '0' or n.startswith('Cresta') else giro(x=-p['antenas'][0 if n[6] == 'D' else 1][0]*.4), S=(1, p['cresta'], 1) if n.startswith('Cresta') else None); continue
                e.pon(n, R)
                if n.startswith('Gaster'): k = p['panzon']; K[n] = k; S[n] = np.ones(3)*k
            W0 = np.array([W[n] for n in g['n']])
            for i, n in enumerate(g['n']):
                if n in s.CAE:          # pasan por encima del cuello de la capa y bajan por la espalda; el lado de la cinta sigue al de la cabeza y recuerda el de antes: así nunca se da vuelta de golpe
                    d = uni(V(0, -1, 0) + W['Cabeza'] @ V(LAD[n[4]]*.10, 0, (-1.7, -.62, -.42, -.36)[int(n[5])])); x_ = W['Cabeza'][:, 0]; m_ = x_ - d*np.dot(x_, d) + .20*s.lado.get(n, 0*x_); m_ = uni(m_ - d*np.dot(m_, d)); s.lado[n] = m_
                    v_ = uni(g['v'][i]); W0[i] = _marco(d, m_) @ _marco(v_, X_).T
            Wn = s._grupo(g, W0, np.array([pos[n] for n in g['n']]), vi, ny, h)
            for n, q in zip(g['n'], Wn): W[n] = q
        e.pos['Lazos'] = None; e.pos.pop('Lazos')
        for i, l in enumerate('DI'): n = f'Lazo{l}3'; d = W[n] @ uni(g['v'][i]); e.ant['Cordon' + l] = (marco3(-d, W['Cabeza'][:, 0]), pos[n] + d*(C.LL/C.NL + .02))
        e.roncha(p, t); g = s.gs[4]; Wn = s._grupo(g, np.array([W['RoCapa']]), np.array([pos['RoCapa']]), vi, ny, h); W['RoCapa'] = Wn[0]
        # ---- la capa
        c = p['capa']; ex = {}; vc = vi + np.asarray(c['viento'], float)
        if not c.get('libre'):          # si la capa se le vino adelante, un soplido la devuelve a la espalda
            q = (s.pano.malla()[4:].reshape(-1, 3) - pos['Pecho']) @ W['Pecho']; f_ = float(np.mean(q[:, 2] > .10)); vc = vc + W['Pecho'] @ V(0, 0, -7.5*min(1.0, 3.0*(f_ - .04))) if f_ > .04 else vc
        for k, L in c['toma'].items():
            if isinstance(L, tuple): w_, L = L; ex[k] = s.pano.malla()[k]*(1 - w_) + e.lugar(L)[0]*w_          # (peso, lugar): la va llevando de a poco
            elif L is not None: ex[k] = e.lugar(L)[0]
        s.pano.paso(s.agarre(), e.choques(), dt, viento=vc, extra=ex or None); D = s.pano.marcos(B.HF, B.HC_)
        for (f, q), (x, F) in D.items(): n = f'Capa{B.HF.index(f)}{B.HC_.index(q)}'; W[n] = F @ s.F0[f, q].T; pos[n] = x; S[n] = np.ones(3); K[n] = 1.0
        for n in ('Cadera', 'Pecho', 'Cabeza', 'Roncha', 'Cinturon', 'Mano1D', 'Mano1I', 'Mano2D', 'Mano2I', 'Capa50', 'Capa56', 'Capa53'): e.ant[n] = (W[n], pos[n])
        return s._salida(p, t)
    def _salida(s, p, t):
        """Todas las piezas cuelgan de la raíz: giro, lugar y tamaño van directos al mundo."""
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; no = e.m.nombre
        for n in e.m.orden:
            if n in e.fx or n == no or n not in W: continue
            o[n] = dict(r=W[n] @ e.m.eje(n), t=pos[n] - P[n], s=S.get(n, np.ones(3)))
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o

def empalma(f, T_, a=.13, b=.22):
    """La misma acción, pero arranca justo de la postura del bucle del que sale (f.previo) y termina en la de aquel al que vuelve (f.vuelve)."""
    import functools
    pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None)
    @functools.wraps(f)
    def g(t):
        p = f(t); q = p; w = sube(t, 0, a)
        if pre and w < 1: q = mezcla(pre[0](0.0), q, w)
        w = sube(t, T_ - b, T_ - .01)
        if fin and w > 0: q = mezcla(q, fin[0](0.0), w)
        return dict(q, fx=p['fx'], final=p.get('final')) if q is not p else p
    return g
_REPOSOS = {}
def _mez(a, b, w):
    """Entre dos cuadros ya resueltos."""
    return {n: dict(r=mezcla_giro(a[n]['r'], b[n]['r'], w) if 'r' in a[n] and 'r' in b[n] else a[n].get('r', b[n].get('r', np.eye(3))), t=np.asarray(a[n].get('t', (0, 0, 0)))*(1 - w) + np.asarray(b[n].get('t', (0, 0, 0)))*w, s=np.asarray(a[n]['s'])*np.ones(3)*(1 - w) + np.asarray(b[n]['s'])*np.ones(3)*w) for n in a if n in b}
CARAS = ('Risa', 'Paz', 'Aprieta', 'Equis', 'Mareo', 'Destello', 'RoRisa', 'RoGrito', 'RoMuda', 'RoPuchero', 'RoCierra', 'RoFeliz')
def hornear(m, res, nombre, T_, f, fps=30, sub=4):
    """Simula el clip entero. Los bucles dan varias vueltas y funden el final con la vuelta anterior; las acciones arrancan con la tela y los resortes como los deja el reposo
    del que salen (f.previo) y terminan donde los espera aquel al que vuelven (f.vuelve)."""
    k = max(2, int(round(T_*fps))); dt = T_/k/sub; e = res.a; bucle = nombre.endswith('_loop')
    def reposo(base, TB):
        """Cómo queda todo (resortes y tela) al final de un bucle: se simula una sola vez y se guarda, porque de ahí salen y ahí vuelven casi todos los clips."""
        q = (getattr(base, '__name__', repr(base)), TB)
        if q not in _REPOSOS: o = vueltas(base, TB)[1][-1]; _REPOSOS[q] = (o, copy.deepcopy((res.gs, e.ant, res.r1, res.lado, {a: getattr(res.pano, a) for a in ('x', 'v', 'f0', 'e0')})))
        else: res.reinicia(); e.T = TB; res.gs, e.ant, res.r1, res.lado, pa = copy.deepcopy(_REPOSOS[q][1]); [setattr(res.pano, a, v) for a, v in pa.items()]
        return _REPOSOS[q][0]
    def vueltas(base, TB):
        res.reinicia(); e.T = TB; kb = max(2, int(round(TB*fps))); db = TB/kb/sub; A = B_ = None; [res.paso(base(0.0), 0.0, 1/60) for _ in range(50)]
        for v in range(max(3, int(math.ceil(5.0/TB)) + 1)):
            A, B_ = B_, []
            for i in range(kb*sub):
                u = ((i + 1)/(kb*sub)*TB) % TB; o = res.paso(base(u), u, db)
                if (i + 1) % sub == 0: B_.append(o)
        return A, B_
    if bucle:
        A, B_ = vueltas(f, T_); A = [A[-1]] + A; B_ = [A[-1]] + B_; N = min(k - 1, 10); out = list(B_); fx = set(e.fx)          # A termina donde B empieza
        for j in range(N + 1): i = k - N + j; w = suave(j/N); q = _mez({n: v for n, v in B_[i].items() if n not in fx}, {n: v for n, v in A[i].items() if n not in fx}, w); out[i] = {**B_[i], **q}
        out[-1] = out[0] = B_[0]
    else:
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF = reposo(*fin) if fin and fin != pre else None
        if pre: o = reposo(*pre); oF = o if fin == pre else oF
        else: res.reinicia(); e.T = T_; o = [res.paso(f(0.0), 0.0, dt) for i in range(int(1.2/dt))][-1]
        e.T = T_; out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T_; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        fx = set(e.fx)
        if oF is not None:          # todo llega a donde lo espera el reposo
            N = 9
            for j in range(N + 1): w = suave(1 - j/N); a = {n: v for n, v in out[-1 - j].items() if n not in fx and not n.startswith(CARAS)}; out[-1 - j] = {**out[-1 - j], **_mez(a, {n: oF[n] for n in a if n in oF}, w)}
        for j in range(1, 6):          # ningún efecto queda a la vista cuando termina la acción
            w = 1 - ((6 - j)/5)**1.5
            for n in e.fx:
                q = out[-j].get(n)
                if q is not None and 's' in q: out[-j][n] = dict(q, s=np.maximum(.002, np.asarray(q['s'], float)*w))
    if e.fx: actor._sin_viajes(out, e.fx, bucle=bucle, salto=.8)
    return nombre, k/fps, out, fps
def preparar(res, *L):
    """Deja listos los reposos antes de repartir el trabajo entre procesos."""
    for f, T_ in L: g = lambda t, f=f: f(0.0); g.previo = (f, T_); hornear(None, res, 'nada', .5, g)
def guardar_clip(m, r): nombre, Tr, out, fps = r; k = len(out) - 1; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
