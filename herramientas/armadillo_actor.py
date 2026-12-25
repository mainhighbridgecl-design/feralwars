"""Actuación del Armadillo caballero: su cuerpo, el caparazón que se cierra en bola, la visera, la lengua que no obedece, la lanza, el escudo y Miga.

Una postura es un diccionario; lo que no se nombra queda como en BASE:

    raiz=(x, y, z) girar=(x, y, z) eje=(0, .70, 0) aplasta=1     todo el cuerpo: se corre y gira alrededor de «eje»; el rumbo (para «suelo») es girar[1]
    cad=(x, y, z) cadg=(x, y, z) panza=(..) pecho=(..)           la cadera se corre y gira; la barriga y el pecho giran sobre ella; las láminas se reparten la diferencia
    cab=(x, y, z) cabp=(x, y, z)                                 la cabeza: hacia dónde mira respecto del rumbo del cuerpo, y cuánto se corre
    bola=0..1                                                    se cierra: 1 = bola perfecta alrededor de CO (rodar(x, z, giro) da raiz, girar y eje)
    pies=dict(D=pie(...), I=pie(...))                            dónde pisa la bola del pie, medido desde su lugar de reposo
    manos=dict(D=mano(...), I=mano(...))                         la muñeca va al punto p del espacio «en»; agarra('D', y) toma la lanza a esa altura
    lanza=lugar(...)  escudo=lugar(...)                          la lanza espera parada a su derecha; el escudo va en lugar('brazo') · escg = grados que gira sobre sí mismo · salero=lugar(...) fuera del cinto
    mira parp bajo ceno feliz paz aprieta equis mareo agua pup abre cejas boca lengua          la cara (parp: 0 abierto, 1 cerrado)
    visera=0 abierta, 1 cerrada · yelmo=lugar(...) sacado · orejas=((atrás, abre), (..)) · bigote=(alza, enrula) · nariz=(x, y) · pluma = cuánto se le cae el penacho · falda = grados que se va para atrás la punta de la sobreveste
    lame=dict(a=lugar(...), k=1, sube=.1, fin=None, g=1)         la lengua larga: hasta dónde llega, cuánto salió (k) y qué tan gorda
    cola=(sube, lado, punta, onda) · jura=dict(en=lugar(...), abre=0..1) el juramento
    miga=dict(en, tam, alto, incl, cab, panza, parp, mira, cejas, ojos, boca, agua, pup, antenas, brazos, patas, late)

Espacios de «en»: mundo · cuerpo (medidas de reposo, siguiendo al cuerpo) · suelo · cadera panza pecho cabeza · bola (desde CO) · lanza (desde la empuñadura, y = hacia la punta) ·
escudo · brazo (donde va el escudo) · jura · miga (desde el piso debajo de ella) · micabeza · lengua (en el tramo «mano» de la lengua larga; y = hacia la punta) · D, I (el centro de la palma: y = pulgar, z = dedos).
Grados para los giros (x positivo = hacia adelante, y = hacia su izquierda). Medidas en bloques. Lo que cuelga se simula encima.
"""
import copy, math
import numpy as np
from armadillo_formas import *
from blando import marco3
import actor
from actor import ks, seno, campana, lim, sube, pulso, lugar, mat, _lista, mezcla_giro, lleva, FORMA
from pulga_actor import cadena, ejes, pie, pata, mano, _num, _pares, _arco, _marco, dos, _mez
import armadillo as C, armadillo_cuerpo as B, armadillo_equipo as Q, armadillo_miga as O

X_, Y_, Z_ = X, Y, Z; LAD = {'D': 1, 'I': -1}; CO, RC = B.CO, B.RC
def agarra(l, y=0.0, g=20, en='lanza', puno=.88, al_reves=False, codo=None, p=(0, 0, 0), r=.026):
    """La mano l toma un palo que va a lo largo de «y»: a qué altura, y desde qué lado (g = hacia dónde quedan los dedos, en grados desde +z hacia +x)."""
    t = math.radians(g); d = V(math.sin(t), 0, math.cos(t)); a = -Y_ if al_reves else Y_; n = np.cross(d, a) if l == 'D' else np.cross(a, d); e = B.EM; return mano(V(0, y, 0) + V(*p) - d*.030*e - n*(.0245*e + r*.75), en, d, n, codo, puno)
def rodar(x=0.0, z=0.0, giro_=0.0, rumbo_=0.0, alto=0.0): return dict(raiz=(x, RC - CO[1] + alto, z), girar=(giro_, rumbo_, 0), eje=tuple(CO))          # la bola rodando: su centro queda sobre (x, z)
MI0 = dict(en=lugar('mundo', (-.98, 0, .56), (0, 10, 0)), tam=1.0, alto=0.0, incl=(0, 0, 0), cab=(0, 0, 0), panza=(0, 0), parp=(.40, .40), mira=(0, 0), cejas=(0, 0), ojos='abre', boca='seria', agua=0.0, pup=1.0, antenas=((0, 0), (0, 0)), brazos=dict(D=None, I=None), patas={}, late=1.0)
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .70, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, bola=0.0, pies={}, manos={}, hombros=(0, 0), estira=1.32,
            mira=(0, 0), parp=(.20, .20), bajo=(.25, .25), ceno=(4, 4), feliz=0.0, paz=0.0, aprieta=0.0, equis=0.0, mareo=0.0, agua=0.0, pup=1.0, abre=1.0, cejas=((0, 4), (0, 4)), boca=0.0, lengua=0.0, lame=None, nariz=(0, 0),
            visera=0.0, rendija=1.0, yelmo=None, orejas=((0, 0), (0, 0)), bigote=(0, 0), pluma=0.0, falda=0.0, cola=(0, 0, 0, 0), lanza=lugar('mundo', (.800, .605, .380), (0, 0, 0)), escudo=lugar('brazo'), escg=0.0, salero=None, jura=None, miga={}, viento=(0, 0, 0), fx={}, final=None)
PIES0 = dict(D=pie(giro=10), I=pie(giro=-10)); LAN0 = BASE['lanza']; MANOS0 = dict(D=agarra('D', .02, 24, codo=(1, -.1, -.6)), I=mano((-.600, .900, .455), 'cuerpo', (.62, .10, .60), (.60, 0, -.80), (-1, -.4, -.3), .75))
ANIDA = dict(pies=PIES0, manos=MANOS0, miga=MI0)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    for a in ANIDA:
        if a in k and b is not None and isinstance(b.get(a), dict): k = dict(k, **{a: {**b[a], **k[a]}})
    if 'miga' in k: assert set(k['miga']) <= set(MI0), set(k['miga']) - set(MI0)
    p.update(k); return p

# ------------------------------------------------------------------------------ de postura en postura
def _entera(p): return dict(p, **{a: {**d, **p.get(a, {})} for a, d in ANIDA.items()})
def mezcla(a, b, w):
    """Entre dos valores de una postura, sean lo que sean."""
    if w <= 0: return a
    if w >= 1: return b
    if isinstance(a, dict) and isinstance(b, dict):
        if 'en' in a and 'en' in b and 'p' in a: return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)]
        if 'raiz' in a: a, b = _entera(a), _entera(b)
        return {k: mezcla(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if a is None or b is None: return _nada(a, b, w)
    if isinstance(a, list) or isinstance(b, list) or (_num(a) and isinstance(b, dict) and 'en' in b) or (_num(b) and isinstance(a, dict) and 'en' in a): return [((1 - w)*q, l) for q, l in _pares(a)] + [(w*q, l) for q, l in _pares(b)]
    if isinstance(a, str) or isinstance(b, str) or callable(a) or callable(b): return a if w < .5 else b
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(mezcla(x, y, w) for x, y in zip(a, b))
    if isinstance(a, tuple) or isinstance(b, tuple): return a if w < .5 else b
    return a*(1 - w) + b*w
def _nada(a, b, w):
    """Una de las dos no lo nombra: la lengua y el juramento crecen de a poco; lo demás cambia a la mitad."""
    q, w = (b, w) if a is None else (a, 1 - w)
    if isinstance(q, dict) and 'k' in q: return dict(q, k=q['k']*w)
    if isinstance(q, dict) and 'abre' in q: return dict(q, abre=q['abre']*w)
    return a if (w if a is None else 1 - w) < .5 else b
def _pasa(a, b, w):
    """Como mezcla, pero deja que las formas elásticas se pasen de largo (w fuera de 0 a 1) en los números."""
    if 0 <= w <= 1: return mezcla(a, b, w)
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(_pasa(x, y, w) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict) and not ('en' in a and 'p' in a): return {k: _pasa(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if isinstance(a, dict) and isinstance(b, dict) and a.get('en') == b.get('en') and 'd' in a: return {k: (_pasa(a[k], b[k], w) if k in ('p', 'puno') else mezcla(a[k], b[k], lim(w))) for k in a}
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a*(1 - w) + b*w
    return mezcla(a, b, lim(w))
ANTES = dict(cad=.045, cadg=.045, panza=.025, pecho=.0, manos=-.02, cab=.035, mira=.075, parp=.06, cejas=.04, orejas=-.05, cola=-.06, bigote=-.06, miga=.0, boca=.02)          # lo que arranca antes (+) o después (-): la cadera empuja, el pecho sigue, los ojos ya llegaron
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
def alma(t, **K):
    """Una sola cosa por su cuenta: alma(t, visera=((0, 0), (.4, 1, 'a')), ...) devuelve un diccionario para con()."""
    out = {}
    for c, k in K.items():
        if t <= k[0][0]: out[c] = k[0][1]; continue
        if t >= k[-1][0]: out[c] = k[-1][1]; continue
        i = 0
        while k[i + 1][0] <= t: i += 1
        w = FORMA[k[i + 1][2] if len(k[i + 1]) > 2 else 's']((t - k[i][0])/(k[i + 1][0] - k[i][0])); out[c] = _pasa(k[i][1], k[i + 1][1], w)
    return out

# ------------------------------------------------------------------------------ el cuerpo
UB = uni(V(0, math.cos(math.radians(76)), math.sin(math.radians(76))))          # por dónde asoma el yelmo cuando está hecho bola
TRONCO = ('Cadera', 'Panza', 'Pecho', 'Cuello')
class Actor:
    T = None
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = m.madre; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; P = s.P; s.br, s.pi = {}, {}
        for l in 'DI':
            H, Co, W = P['Brazo' + l], P['Antebrazo' + l], P['Mano' + l]; u = uni(W - H); q = uni((Co - H) - u*np.dot(Co - H, u)); N = np.cross(u, q); z = B.ZP['mano' + l]; s.br[l] = dict(a=float(np.linalg.norm(Co - H)), b=float(np.linalg.norm(W - Co)), A=_marco(Co - H, N), B=_marco(W - Co, N), M=np.column_stack([z['d'], z['n'], z['w']]), **z)
            H, K, A, Bo = P['Muslo' + l], P['Canilla' + l], P['Pie' + l], P['Punta' + l]; u = uni(A - H); q = uni((K - H) - u*np.dot(K - H, u)); N = np.cross(u, q); s.pi[l] = dict(a=float(np.linalg.norm(K - H)), b=float(np.linalg.norm(A - K)), A=_marco(K - H, N), B=_marco(A - K, N), po=q, pie=A - Bo)
        s.pm = {}
        for l in 'DI':
            for k in (1, 2): H, K, A = O.CAM[l, k], O.ROM[l, k], O.PIM[l, k]; u = uni(A - H); q = uni((K - H) - u*np.dot(K - H, u)); N = np.cross(u, q); s.pm[l, k] = dict(a=float(np.linalg.norm(K - H)), b=float(np.linalg.norm(A - K)), A=_marco(K - H, N), B=_marco(A - K, N), po=q)
        s.muslo0 = {l: math.atan2((P['Canilla' + l] - P['Muslo' + l])[2], -(P['Canilla' + l] - P['Muslo' + l])[1]) for l in 'DI'}
    # ---- espacios
    def en(s, en):
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en == 'cuerpo': return s.R0, lambda p: s.o0 + s.R0 @ np.asarray(p, float)
        if en == 'suelo': return s.Rs, lambda p: s.os + s.Rs @ np.asarray(p, float)          # el piso donde está parado, solo con su rumbo
        if en == 'bola': return s.R0, lambda p: s.o0 + s.R0 @ (CO + np.asarray(p, float))
        if en in ('lanza', 'escudo', 'brazo', 'jura', 'miga', 'micabeza', 'lengua', 'D', 'I'): R, o, k = s.F.get(en) or s.ant.get('F' + en) or (np.eye(3), dict(lanza=Q.LA0, escudo=Q.ES0, brazo=Q.ES0, jura=Q.PG0, miga=O.O_, micabeza=O.OC, lengua=C.HC).get(en, s.P['ManoD' if en == 'D' else 'ManoI']), 1.0); return R, lambda p: o + R @ (k*np.asarray(p, float))
        n = dict(cadera='Cadera', panza='Panza', pecho='Pecho', cabeza='Cabeza', yelmo='Yelmo', maza='Maza').get(en, en); R, o = (s.W[n], s.pos[n]) if n in s.W else s.ant.get(n, (np.eye(3), s.P[n])); q = s.P[n]; k = s.K.get(n, 1.0); return R, lambda p: o + R @ (k*(np.asarray(p, float) - q))
    def lugar(s, L):
        L = _pares(L); tot = sum(w for w, _ in L); p = np.zeros(3); R = None; e = 0.0; ac = 0.0
        for w, l in L: Rw, f = s.en(l['en']); w = w/tot; p = p + f(l['p'])*w; e += l.get('s', 1.0)*w; Rl = Rw @ mat(l['g']); ac += w; R = Rl if R is None else mezcla_giro(R, Rl, w/ac)
        return p, R, e
    def pon(s, n, R=None, dt=(0, 0, 0), S=None):
        pa = 'Yelmo' if n in ('OrejaD0', 'OrejaI0') and s.p['yelmo'] is None else s.padre[n]; k = s.K.get(pa, 1.0); s.W[n] = s.W[pa] if R is None else s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (k*(s.P[n] - s.P[pa] + np.asarray(dt, float))); s.K[n] = k; s.S[n] = np.ones(3)*k if S is None else np.asarray(S, float)*k*np.ones(3)
    def libre(s, n, o, R, e=1.0): s.W[n], s.pos[n], s.S[n], s.K[n] = R, np.asarray(o, float), np.ones(3)*e, e

    # ---- postura sin inercia
    def resolver(s, p, t=0.0):
        P = s.P; no = s.m.nombre; s.W, s.pos, s.S, s.K, s.F = {no: np.eye(3)}, {no: np.zeros(3)}, {no: np.ones(3)}, {no: 1.0}, {}; W, pos, S, K = s.W, s.pos, s.S, s.K; p = s.p = _entera(p); g = p['girar']
        s.R0 = R = mat(g); ej = np.asarray(p['eje'], float); s.o0 = np.asarray(p['raiz'], float) + ej - R @ ej; s.Rs = ry(math.radians(g[1])) if not isinstance(g, np.ndarray) else np.eye(3); s.os = s.o0*V(1, 0, 1); a = p['aplasta']; an = a**-.5; b = p['respira']
        bo = lim(p['bola']); s.wh = 0.0; s.bw = w = suave(lim((bo - .10)/.62)); s.co = s.o0 + R @ CO; kt, kl = 1 - .25*w, 1 - .84*w          # cuánto se achican el tronco y lo demás para caber en la bola
        W['Cadera'] = R @ mat(p['cadg']); pos['Cadera'] = s.o0 + R @ (P['Cadera'] + np.asarray(p['cad'], float) + V(0, (a - 1)*.42, 0)); S['Cadera'] = np.array([an, a, an]); K['Cadera'] = 1.0; ant, Ra = 'Cadera', W['Cadera']
        for n, g_, res in (('Panza', p['panza'], .5), ('Pecho', p['pecho'], 1.0)): W[n] = Ra @ mat(g_); pos[n] = pos[ant] + Ra @ ((P[n] - P[ant])*V(1, a, 1)); q = 1 + .013*b*res; S[n] = np.array([an*q, a, an*(1 + .026*b*res)]); K[n] = 1.0; ant, Ra = n, W[n]
        Rh = R @ mat(p['cab']); W['Cuello'] = mezcla_giro(Ra, Rh, .45); pos['Cuello'] = pos['Pecho'] + Ra @ ((P['Cuello'] - P['Pecho'])*V(1, a, 1) + V(0, .004*b, 0)); S['Cuello'] = np.ones(3); K['Cuello'] = 1.0
        ac = a**.5; W['Cabeza'] = Rh; pos['Cabeza'] = pos['Cuello'] + W['Cuello'] @ (P['Cabeza'] - P['Cuello']) + Rh @ np.asarray(p['cabp'], float); S['Cabeza'] = np.array([ac**-.5, ac, ac**-.5]); K['Cabeza'] = 1.0
        # el caparazón: la primera lámina sigue al pecho y la última a la cadera; en bola mandan todas juntas
        Wp, Wc = W['Pecho'], W['Cadera']; c0 = (pos['Pecho'] + Wp @ ((CO - P['Pecho'])*V(1, a, 1)) + pos['Cadera'] + Wc @ ((CO - P['Cadera'])*V(1, a, 1)))/2; s.cc = c0*(1 - w) + s.co*w; s.libre('Coraza', s.cc, mezcla_giro(mezcla_giro(Wp, Wc, .5), R, w))
        for i in range(B.NC): Ri = mezcla_giro(mezcla_giro(Wp, Wc, .04 + .92*i/(B.NC - 1)), R, w); s.libre(f'Concha{i}', s.cc, Ri @ giro(x=-B.GIRA[i]*bo)); S[f'Concha{i}'] = np.array([1, 1 + (a - 1)*(1 - w), 1 + (an - 1)*(1 - w)])
        s.libre('Nucleo', s.cc, R, max(.002, sube(bo, .12, .50)))
        if w > 0:          # todo lo demás se mete
            for n in TRONCO: pos[n] = s.co + (pos[n] - s.co)*kt; S[n] = S[n]*kt; K[n] = kt; W[n] = mezcla_giro(W[n], R, w)
            wh = suave(lim((bo - .04)/.60)); Rb = R @ giro(x=76); o = pos['Cabeza'] + Rh @ (C.HC - P['Cabeza']); o = o*(1 - wh) + (s.co + R @ (UB*.392))*wh; W['Cabeza'] = mezcla_giro(Rh, Rb, wh); K['Cabeza'] = kc = 1 - .55*wh; pos['Cabeza'] = o - W['Cabeza'] @ (kc*(C.HC - P['Cabeza'])); S['Cabeza'] = (S['Cabeza']*(1 - wh) + wh)*kc; s.wh = wh          # la cara se encoge adentro del yelmo: así el hocico no asoma por abajo
        s.cara(p, t); s.pon('Cinto'); S['Cinto'] = np.array([an, 1, an])*K['Cinto']; s.pon('Salero')
        for l in 'DI': s.pon('Escarcela' + l)
        for i in range(3): s.pon(f'Faldon{i}')
        for n in ('lanza', 'escudo'):          # lo que no depende de las manos se ubica antes, y ellas lo buscan
            if not s._en_mano(p[n]): q, Rt, e = s.lugar(p[n]); s.F[n] = (Rt, q, e)
        s.miga_cuerpo(p, t)
        if p['jura'] is not None: q, Rt, e = s.lugar(p['jura']['en']); s.F['jura'] = (Rt, q, e)
        for l in 'DI': s.pierna(p, l)
        for l in 'DI': s.brazo(p, l)
        s.equipo(p); s.miga_miembros(p, t)
        if w > 0:
            for l in 'DI':
                for n in ('Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Yemas', 'Pulgar', 'Muslo', 'Rodilla', 'Canilla', 'Pie', 'Punta', 'Escarcela'): s.mete(n + l, kl)
            for n in ('Salero', 'Faldon0', 'Faldon1', 'Faldon2'): s.mete(n, kl)
        s.cola(p, t); return s
    def mete(s, n, k): s.pos[n] = s.co + (s.pos[n] - s.co)*k; s.S[n] = s.S[n]*k; s.K[n] = s.K.get(n, 1.0)*k

    def cara(s, p, t):
        W, pos, S = s.W, s.pos, s.S; k = s.K['Cabeza']; s.pon('Nariz', giro(x=-p['nariz'][1], y=p['nariz'][0]), (0, .0, .0)); s.pon('Mandibula', giro(x=p['boca'])); q = lim(p['lengua']); s.pon('Lengua', giro(x=5*math.sin(t*9)*q), (0, .004*q, .060*q), (1, 1, 1 + .45*q))
        for i, l in enumerate('DI'):
            g = LAD[l]; s.pon('Ojo' + l, None, (0, 0, .010*(p['abre'] - 1))); s.K['Ojo' + l] = ke = k*(1 + (p['abre'] - 1)*.55); S['Ojo' + l] = np.ones(3)*ke; f, z, x, me, ap = p['feliz'], p['paz'], p['equis'], p['mareo'], p['aprieta']; ci = max(f, z, ap)
            q = p['parp'][i]; u = 46 - 60*lim(q, -.35, 1); lo = -46 + 28*p['bajo'][i]; u = u*(1 - ci) - 14*ci; lo = lo*(1 - ci) - 15*ci; lo = min(lo, u - .5); mm = p['mira'] if np.ndim(p['mira'][0]) == 0 else p['mira'][i]
            s.pon('Globo' + l, giro(x=-lim(mm[1], -30, 30), y=lim(mm[0], -36, 36))); s.pon('Pupila' + l, None, S=p['pup']); s.pon('Destello' + l, None, S=1.0 if u - lo > 16 and x < .5 and me < .5 else .002)
            ce = p['ceno'][i]*(1 - ci); s.pon('Parpado' + l, eje_giro(Z_, g*math.radians(ce)) @ giro(x=-u)); s.pon('Bajo' + l, eje_giro(Z_, -g*math.radians(ce*.3)) @ giro(x=-lo))
            for n, v in (('Risa', f*2.2 - 1.2), ('Paz', z*2.2 - 1.2), ('Aprieta', ap*2.2 - 1.2), ('Equis', x), ('Mareo', me), ('Agua', p['agua'])): s.pon(n + l, eje_giro(Z_, g*t*7.0) if n == 'Mareo' else None, S=max(.002, lim(v)))
            dy, an = p['cejas'][i]; vc = lim(p['visera']*1.6 - .6); s.pon('Ceja' + l, eje_giro(Z_, g*math.radians(an)) @ giro(x=-dy*220), (0, dy*.55 - .020*vc, dy*.10 - .030*vc))          # con la visera cerrada, las cejas se aplastan adentro
        vi = max(p['visera'], suave(lim(p['bola']*3)))
        if p['yelmo'] is not None: q, R, e = s.lugar(p['yelmo']); s.libre('Yelmo', q, R, e)
        else: s.pon('Yelmo'); s.K['Yelmo'] = 1.0; S['Yelmo'] = np.ones(3)
        s.pon('Visera', giro(x=C.VISTA*(1 - vi)), S=1 - .30*s.wh)
        for l in 'DI': s.pon('Rendija' + l, None, (.010*lim(p['mira'][0] if np.ndim(p['mira'][0]) == 0 else 0, -20, 20)/20, 0, 0), max(.002, p['rendija']*lim((vi - .80)*6)) if p['yelmo'] is None and s.bw < .5 else .002)
        # la lengua larga: del fondo de la boca hasta donde le digan
        q = p['lame']; N_ = C.NLE
        if q is None or q['k'] < .02:
            for i in range(N_): s.libre(f'Lengua{i}', pos['Mandibula'], W['Cabeza'], .002)
        else:
            Rc = W['Cabeza']; o = pos['Mandibula'] + W['Mandibula'] @ (s.P['Lengua0'] - s.P['Mandibula']); T = s.lugar(q['a'])[0]; L = float(np.linalg.norm(T - o)); f = Rc @ uni(V(0, -math.sin(math.radians(p['boca']*.5)), 1)); fi = uni(np.asarray(q['fin'], float)) if q.get('fin') is not None else uni(T - o); su = V(0, q.get('sube', .08), 0); A, D = o + f*max(.16, L*.38) + su, T - fi*L*.30 + su
            bz = lambda u: o*(1 - u)**3 + 3*A*u*(1 - u)**2 + 3*D*u*u*(1 - u) + T*u**3; on = q.get('onda', 0.0); ex = Rc @ X_; kq = lim(q['k']); U = np.linspace(0, kq, N_ + 1); pts = [bz(u) + V(0, on*math.sin(u*9 - t*14)*u*(1 - u)*4*.25, 0) for u in U]; gr = q.get('g', 1.0)*max(.75, min(1.0, (C.LLE*N_/max(L*kq, .2))**.35))
            for i in range(N_): d = pts[i + 1] - pts[i]; Li = max(1e-4, float(np.linalg.norm(d))); z = d/Li; x = uni(ex - z*np.dot(ex, z)); s.libre(f'Lengua{i}', pts[i], np.column_stack([x, np.cross(z, x), z])); S[f'Lengua{i}'] = np.array([gr*min(1, .35 + kq*1.2), gr, Li/C.LLE])
            i = q.get('mano', 3); d = uni(pts[i + 1] - pts[i]); s.F['lengua'] = (np.column_stack([uni(np.cross(d, Y_)), d, np.cross(uni(np.cross(d, Y_)), d)]), pts[i], 1.0)

    def brazo(s, p, l):
        b = s.br[l]; P, W, pos, S = s.P, s.W, s.pos, s.S; g = LAD[l]; L = _pares(p['manos'][l]); tot = sum(w for w, _ in L); T, D, N, Q_ = np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3); pu = pg = 0.0; Rp = W['Pecho']
        for w, q in L:
            w = w/tot; R, f = s.en(q['en']); T += f(q['p'])*w; d = uni(np.asarray(q['d'], float)); D += R @ d*w; n = np.asarray(q['n'] if q['n'] is not None else (-g, 0, 0), float); n = n - d*np.dot(n, d); n = uni(n) if np.linalg.norm(n) > 1e-4 else uni(np.cross(d, Y_)); N += R @ n*w
            Q_ += (Rp @ (np.asarray(q['codo'], float) if q['codo'] is not None else V(g*1.0, -.60, -.55)))*w; pu += q['puno']*w; pg += (q['puno'] if q['pulgar'] is None else q['pulgar'])*w
        D = uni(D) if np.linalg.norm(D) > 1e-3 else Z_; h = p['hombros'][0 if g > 0 else 1]; H0 = pos['Pecho'] + Rp @ ((P['Hombro' + l] - P['Pecho'])*V(1, p['aplasta'], 1)); v = Rp.T @ (T - H0); sh = V(-g*.020*lim(-v[0]*g*3, 0, 1), .034*lim(v[1]*2.0, -.4, 1) + .02*h, .045*lim(v[2]*2.0, -1, 1)); H = H0 + Rp @ sh
        E, M, k = dos(H, T, b['a'], b['b'], Q_, p['estira']); u = uni(M - H); q = (E - H) - u*np.dot(E - H, u); q = uni(q) if np.linalg.norm(q) > 1e-5 else uni(Q_ - u*np.dot(Q_, u)); NN = np.cross(u, q); W['Hombro' + l] = Rp @ mezcla_giro(np.eye(3), _arco(b['A'][:, 0], uni(Rp.T @ (E - H))), .55); pos['Hombro' + l] = H; S['Hombro' + l] = np.ones(3); s.K['Hombro' + l] = 1.0
        an = k**-.4; W['Brazo' + l] = _marco(E - H, NN) @ b['A'].T; pos['Brazo' + l] = H; S['Brazo' + l] = np.array([an, k, an]); W['Antebrazo' + l] = _marco(M - E, NN) @ b['B'].T; pos['Antebrazo' + l] = E; S['Antebrazo' + l] = np.array([an, k, an]); s.K['Brazo' + l] = s.K['Antebrazo' + l] = 1.0
        F = _marco(D, N); W['Mano' + l] = F @ b['M'].T; pos['Mano' + l] = M; S['Mano' + l] = np.ones(3); s.K['Mano' + l] = 1.0; pu = lim(pu, -.25, 1.05); s.pon('Dedos' + l, eje_giro(b['w'], math.radians(-14 + 96*pu))); s.pon('Yemas' + l, eje_giro(b['w'], math.radians(-22 + 100*pu))); s.pon('Pulgar' + l, eje_giro(b['d'], -b['sg']*math.radians(52*lim(pg, -.3, 1))) @ eje_giro(b['n'], b['sg']*math.radians(34*lim(pg, -.3, 1))))
        e = B.EM; Rm = W['Mano' + l]; d, n, th = Rm @ b['d'], Rm @ b['n'], Rm @ b['w']*b['sg']; s.F[l] = (np.column_stack([np.cross(th, d), th, d]), M + d*.030*e + n*(.0245*e + .020), 1.0); s.codo = getattr(s, 'codo', {}); s.codo[l] = E

    @staticmethod
    def _en_mano(L): return any(l['en'] in ('D', 'I', 'brazo') for _, l in _pares(L))
    def equipo(s, p):
        """Lo que va en la mano o en el antebrazo se ubica recién cuando los brazos ya están."""
        b = s.br['I']; Rm, M = s.W['ManoI'], s.pos['ManoI']; z = -(Rm @ b['n']); th = Rm @ b['w']*b['sg']; y = Y_*.85 + th*.25; y = uni(y - z*np.dot(y, z)); y = eje_giro(z, math.radians(p['escg'])) @ y; s.F['brazo'] = (np.column_stack([np.cross(y, z), y, z]), M + (s.codo['I'] - M)*.30 + z*.100, 1.0)
        for n in ('lanza', 'escudo'):
            if n not in s.F: q, Rt, e = s.lugar(p[n]); s.F[n] = (Rt, q, e)
        if p['salero'] is not None: q, Rt, e = s.lugar(p['salero']); s.libre('Salero', q, Rt, e)
        (R, o, e), (R2, o2, e2) = s.F['lanza'], s.F['escudo']; s.libre('Lanza', o, R, e); s.libre('Escudo', o2, R2, e2)
        for i in range(Q.NPE): s.pon(f'Pendon{i}')
        j = p['jura']
        if j is None: s.libre('Rollo', s.P['Rollo'], np.eye(3), .002); s.libre('Jura', s.P['Jura'], np.eye(3), .002)
        else: R, o, e = s.F['jura']; a = lim(j['abre']); s.libre('Rollo', o, R, e if a < .06 else .002); s.libre('Jura', o, R, e); s.S['Jura'] = np.array([1, max(.06, a), 1])*e if a >= .06 else np.ones(3)*.002

    def pierna(s, p, l):
        q = s.pi[l]; P, W, pos, S = s.P, s.W, s.pos, s.S; g = LAD[l]; L = _pares(p['pies'][l]); tot = sum(w for w, _ in L); T = np.zeros(3); RF = None; ta = pn = ac = 0.0; ro = np.zeros(2)
        for w, f in L: w = w/tot; R, fn = s.en(f['en']); T += fn(P['Punta' + l] + np.asarray(f['p'], float))*w; ac += w; Rl = R @ ry(math.radians(f['giro'])); RF = Rl if RF is None else mezcla_giro(RF, Rl, w/ac); ta += f['talon']*w; pn += f['punta']*w; ro += np.asarray(f['rod'], float)*w
        H = pos['Cadera'] + W['Cadera'] @ ((P['Muslo' + l] - P['Cadera'])*V(1, p['aplasta'], 1)); mx = (q['a'] + q['b'])*.985
        lejos = lambda a: float(np.linalg.norm(T + RF @ rx(math.radians(a)) @ q['pie'] - H)) > mx
        if lejos(ta) and ta < 66 and all(f['en'] in ('mundo', 'suelo') for _, f in L):          # si no alcanza, levanta el talón: lo justo
            lo, hi = ta, 66.0
            for _ in range(9): m_ = (lo + hi)/2; lo, hi = (m_, hi) if lejos(m_) else (lo, m_)
            ta = hi
        A = T + RF @ rx(math.radians(ta)) @ q['pie']; po = W['Cadera'] @ (q['po'] + V(g*ro[0], ro[1], 0)) + RF @ V(0, 0, .35); L_ = float(np.linalg.norm(A - H)); b_ = min(q['b'], q['a'] + max(0.0, L_ - .13))          # en cuclillas la canilla se acorta: si no, la rodilla se metería para adentro
        K, A2, k = dos(H, A, q['a'], b_, po, 1.30); u = uni(A2 - H); v = (K - H) - u*np.dot(K - H, u); v = uni(v) if np.linalg.norm(v) > 1e-5 else uni(po - u*np.dot(po, u)); NN = np.cross(u, v); an = k**-.4; RP = RF @ rx(math.radians(ta))
        W['Muslo' + l] = _marco(K - H, NN) @ q['A'].T; pos['Muslo' + l] = H; S['Muslo' + l] = np.array([an, k, an]); W['Rodilla' + l] = mezcla_giro(W['Muslo' + l], _marco(A2 - K, NN) @ q['B'].T, .45); pos['Rodilla' + l] = K; S['Rodilla' + l] = np.ones(3); W['Canilla' + l] = _marco(A2 - K, NN) @ q['B'].T; pos['Canilla' + l] = K; S['Canilla' + l] = np.array([an, k*b_/q['b'], an])
        W['Pie' + l] = RP; pos['Pie' + l] = A2; S['Pie' + l] = np.ones(3); pos['Punta' + l] = A2 - RP @ q['pie']; W['Punta' + l] = RF @ rx(math.radians(pn)); S['Punta' + l] = np.ones(3); v = W['Cadera'].T @ (K - H); s.alza = getattr(s, 'alza', {}); s.alza[l] = math.degrees(math.atan2(v[2], max(-v[1], -.05) if v[1] > .05 else -v[1]) - s.muslo0[l])
        for n in ('Muslo', 'Rodilla', 'Canilla', 'Pie', 'Punta'): s.K[n + l] = 1.0

    def giro_cola(s, i, p, t):
        su, la, pu, on = p['cola']; n = B.NK; k = i/(n - 1); w = (.30, .22, .16, .11, .08, .06, .04, .03)[i]; return giro(x=su*w + (pu*(.0, .0, .02, .08, .15, .22, .26, .27)[i]) , y=la*(.16, .16, .15, .13, .12, .10, .09, .09)[i] + on*(.35 + .65*k)*math.sin(TAU*(t/(s.T or 4.0)*max(1, round((s.T or 4.0)/2.2)) - k*.55))*.30)
    def cola(s, p, t):
        for i in range(B.NK):
            s.pon(f'Cola{i}', s.giro_cola(i, p, t))
            if i == 0 and s.bw > 0: s.mete('Cola0', 1 - .84*s.bw); s.S['Cola0'] = np.ones(3)*s.K['Cola0']
        s.pon('Maza')

    # ---- Miga
    def miga_cuerpo(s, p, t):
        q = p['miga']; o, R, e = s.lugar(q['en']); e = max(.002, e*q['tam']); P, W, pos, S = s.P, s.W, s.pos, s.S; T_ = s.T or 4.0; w = TAU*max(1, round(.55*T_))/T_*t; la = q['late']; s.libre('Miga', o, R, e); s.F['miga'] = (R, o, e)
        Rc = R @ mat(q['incl']); s.libre('MiCuerpo', o + R @ (e*(O.OT - O.O_ + V(0, q['alto'] + .0045*math.sin(w)*la, 0))), Rc, e); s.pon('MiPanza', giro(x=-q['panza'][0] - 2.5*math.sin(w - .7)*la, y=q['panza'][1]))
        s.pon('MiCabeza'); W['MiCabeza'] = R @ mat(q['cab']) @ giro(x=1.2*math.sin(w - .4)*la); s.F['micabeza'] = (W['MiCabeza'], pos['MiCabeza'], e); mx, my = q['mira']; dy, ag = q['cejas']
        for i, l in enumerate('DI'):
            g = LAD[l]; ex, ey, n = s.m.miojo[l]; s.pon('MiOjo' + l); s.pon('MiPupila' + l, None, ex*lim(mx, -30, 30)*.00062 + ey*lim(my, -30, 30)*.00070 - n*.0022*(lim(abs(mx)/30)**2 + lim(abs(my)/30)**2), q['pup'] if q['ojos'] == 'abre' else .002); pa = lim(q['parp'][i] if isinstance(q['parp'], tuple) else q['parp']); s.pon('MiParpado' + l, None, S=(1, max(.02, pa), 1) if pa > .03 and q['ojos'] == 'abre' else .002)
            s.pon('MiCeja' + l, eje_giro(n, g*math.radians(ag)), ey*(dy - .012*pa)); s.pon('MiAgua' + l, None, S=max(.002, lim(q['agua'])))
            for nn, c in (('MiCierra', 'cierra'), ('MiFeliz', 'feliz')): s.pon(nn + l, None, S=1.0 if q['ojos'] == c else .002)
            for j in range(2): s.pon(f'MiAntena{l}{j}', s.giro_ant(q, i, j))
        for nn, c in (('MiSeria', 'seria'), ('MiRisa', 'risa'), ('MiHabla', 'habla'), ('MiGrito', 'grito')): s.pon(nn, None, S=1.0 if q['boca'] == c else .002)
        s.pon('MiPluma')
    def giro_ant(s, q, i, j): a, f = q['antenas'][i]; g = LAD['DI'[i]]; return giro(x=-a) @ giro(z=-g*f) if j == 0 else giro(x=-a*.5)
    def miga_miembros(s, p, t):
        q = p['miga']; R, o, e = s.F['miga']; P, W, pos, S = s.P, s.W, s.pos, s.S; Wc, pc = W['MiCuerpo'], pos['MiCuerpo']
        for l in 'DI':
            g = LAD[l]; h = pc + Wc @ (e*(O.HOMM[l] - O.OT)); d = q['brazos'].get(l) or V(g*.050, -.075, .105); L_ = _pares(d if isinstance(d, (dict, list)) else tuple(float(z_) for z_ in d)); tw = sum(w_ for w_, _ in L_); T = sum(((s.lugar(k_)[0] if isinstance(k_, dict) else h + R @ (e*np.asarray(k_, float)))*w_/tw for w_, k_ in L_), np.zeros(3))
            v = T - h; Lb = max(1e-4, float(np.linalg.norm(v))); d = v/Lb; kk = Lb/(O.LBM*e); fr = marco3(d, uni(np.cross(d, R @ Z_) + 1e-4)); W['MiBrazo' + l] = fr @ s.m.ejes['MiBrazo' + l].T; pos['MiBrazo' + l] = h; gr = max(.6, kk**-.30)*e; S['MiBrazo' + l] = np.array([gr, kk*e, gr]); W['MiMano' + l] = W['MiBrazo' + l]; pos['MiMano' + l] = T; S['MiMano' + l] = np.ones(3)*e; s.K['MiBrazo' + l] = s.K['MiMano' + l] = e
            for k in (1, 2):
                z = s.pm[l, k]; H = pc + Wc @ (e*(O.CAM[l, k] - O.OT)); f = q['patas'].get((l, k), (0, 0, 0)); T = sum(((s.lugar(k_)[0] if isinstance(k_, dict) else o + R @ (e*(O.PIM[l, k] - O.O_ + np.asarray(k_, float))))*w_ for w_, k_ in _lista_(f)), np.zeros(3)); po = R @ V(g*.55, 1.0, .10 if k == 1 else -.30)
                K, A, kz = dos(H, T, z['a']*e, z['b']*e, po, 1.6); u = uni(A - H); v = (K - H) - u*np.dot(K - H, u); v = uni(v) if np.linalg.norm(v) > 1e-6 else uni(po - u*np.dot(po, u)); NN = np.cross(u, v); an = kz**-.4*e; n1, n2 = f'MiMuslo{l}{k}', f'MiPata{l}{k}'; W[n1] = _marco(K - H, NN) @ z['A'].T; pos[n1] = H; S[n1] = np.array([an, kz*e, an]); W[n2] = _marco(A - K, NN) @ z['B'].T; pos[n2] = K; S[n2] = np.array([an, kz*e, an]); s.K[n1] = s.K[n2] = e
def _lista_(f): L = _pares(f if isinstance(f, (dict, list)) else tuple(float(q) for q in f)); t = sum(w for w, _ in L); return [(w/t, k) for w, k in L]
def pasitos(f, largo=.10, alto=.045, dir_=(0, 0, 1)):
    """Las cuatro patas de Miga al trote: f = fase en vueltas."""
    d = uni(np.asarray(dir_, float)); o = {}
    for (l, k), c in ((('D', 1), 0.0), (('I', 2), .0), (('I', 1), .5), (('D', 2), .5)): u = (f + c) % 1; o[l, k] = tuple(d*largo*(.5 - u/.55 if u < .55 else -.5 + suave((u - .55)/.45)) + V(0, alto*math.sin(math.pi*(u - .55)/.45) if u > .55 else 0, 0))
    return o

# ------------------------------------------------------------------------------ inercia
def _cosido(d, y): z = uni(np.cross(d, y)); return d, np.cross(z, d), z
class Resortes:
    DT = 1/240; RAPIDO = dict(Pen=17.0, Col=17.0, Fal=17.0, Ore=20.0)          # lo más rápido que giran las cadenas largas (rad/s): sin tope, dan un latigazo entero en un solo cuadro
    #            pieza       Hz  freno tope aire peso radio
    G = [[('Cola0', 2.6, .42, 16, .1, .05, .16), ('Penacho0', 4.6, .26, 22, 1.2, .10, .01), ('Pendon0', 2.0, .24, 70, 3.2, .75, .01), ('Faldon0', 2.2, .30, 46, 1.6, .85, .01), ('Salero', 1.9, .16, 70, .5, 1.0, .01)] + [q for l in 'DI' for q in ((f'Oreja{l}0', 4.4, .20, 26, .8, .10, .01), (f'Bigote{l}0', 5.4, .22, 20, .6, .10, .01), ('Escarcela' + l, 3.2, .26, 34, .5, .50, .01), (f'MiAntena{l}0', 5.0, .16, 34, .5, .10, .01))] + [('MiPluma', 4.0, .20, 30, 1.0, .10, .01)] + [(f'Concha{i}', 6.5 + .4*i, .24, 3.2, .0, .0, -9.) for i in range(7)],
         [('Cola1', 2.8, .36, 16, .1, .05, .14), ('Penacho1', 3.8, .22, 24, 1.6, .14, .01), ('Pendon1', 2.2, .22, 60, 3.6, .75, .01), ('Faldon1', 2.4, .26, 44, 1.8, .85, .01)] + [q for l in 'DI' for q in ((f'Oreja{l}1', 4.0, .17, 34, 1.0, .16, .01), (f'Bigote{l}1', 5.0, .18, 26, .7, .14, .01), (f'MiAntena{l}1', 4.6, .14, 36, .6, .15, .01))],
         [('Cola2', 2.9, .32, 16, .1, .06, .12), ('Penacho2', 3.4, .20, 26, 1.8, .16, .01), ('Pendon2', 2.4, .20, 55, 4.0, .75, .01), ('Faldon2', 2.6, .24, 44, 2.0, .85, .01)], [('Cola3', 3.0, .28, 17, .1, .06, .105), ('Penacho3', 3.1, .18, 28, 2.0, .18, .01), ('Pendon3', 2.6, .19, 55, 4.4, .75, .01)],
         [('Cola4', 3.0, .26, 18, .1, .07, .095), ('Penacho4', 2.9, .17, 30, 2.2, .20, .01), ('Pendon4', 2.8, .18, 55, 4.8, .75, .01)], [('Cola5', 3.0, .24, 18, .1, .08, .09), ('Penacho5', 2.7, .16, 34, 2.4, .22, .01)], [('Cola6', 3.0, .22, 18, .1, .10, .12)], [('Cola7', 2.9, .20, 20, .1, .14, .15)]]
    def __init__(s, a):
        s.a = a; P, m = a.P, a.m; s.gs = []
        for L in s.G:
            v = []
            for q in L: x = np.concatenate([f[0] for f in m.piezas[q[0]]['caras']]) - P[q[0]]; d = np.linalg.norm(x, axis=1); v.append(x[d > np.percentile(d, 65)].mean(0))
            for i, q in enumerate(L):
                if q[0].startswith('Cola'): j = int(q[0][4:]); v[i] = B.PK[j + 1] - B.PK[j] if j < 7 else B.MAZA - B.PK[7]
                if q[0].startswith('Concha'): j = int(q[0][6:]); f = math.radians(B.ATRAS[j] - 25); v[i] = V(0, math.cos(f), -math.sin(f))*RC
            n, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)))
        s.reinicia()
    def reinicia(s):
        s.a.ant = {}
        for g in s.gs: g['q'] = None; g['dir'] = {}
    def _paso(s, g, W0, x, R, vi, dt):
        L = actor.Resortes._paso(s, g, W0, x, R, vi, dt); D = g.setdefault('dir', {}); en_bola = 1 + .7*s.a.bw
        for i, n in enumerate(g['n']):
            om = s.RAPIDO.get(n[:3])
            if om is None: continue
            d = L[i] @ uni(g['v'][i]); a = D.get(n)
            if a is not None:
                an = math.acos(lim(float(np.dot(a, d)), -1, 1)); mx = om*en_bola*dt
                if an > mx: d2 = mezcla_giro(np.eye(3), _arco(a, d), mx/an) @ a; L[i] = _arco(d, d2) @ L[i]; g['u'][i] = g['u'][i]*.5; g['q'][i] = x[i] + d2*g['L'][i]; d = d2
            D[n] = d
        for i, n in enumerate(g['n']):          # el pendón está cosido a la lanza: gira alrededor de ella, pero casi no se corre a lo largo
            if not n.startswith('Pendon'): continue
            y = s.a.W['Lanza'][:, 1]; d = g['q'][i] - x[i]; l_ = float(np.linalg.norm(d)); d = d/l_; k = float(np.dot(d, y)); m_ = .20
            if abs(k) > m_: q = uni(d - y*k); d2 = q*math.sqrt(1 - m_*m_) + y*math.copysign(m_, k); v = W0[i] @ g['v'][i]; L[i] = np.column_stack(_cosido(uni(d2), y)) @ np.column_stack(_cosido(uni(v), y)).T @ W0[i]; g['q'][i] = x[i] + d2*l_; g['u'][i] = g['u'][i] - y*np.dot(g['u'][i], y)
            else: v = W0[i] @ g['v'][i]; L[i] = np.column_stack(_cosido(d, y)) @ np.column_stack(_cosido(uni(v), y)).T @ W0[i]
        return L
    def _grupo(s, g, W0, x, vi, ny, h):
        I = np.tile(np.eye(3), (len(g['n']), 1, 1))
        for _ in range(ny): Wn = s._paso(g, W0, x, I, vi, h)
        return Wn
    def _local(s, n, p, t):
        e = s.a; q = p['miga']
        if n.startswith('Cola'): return e.giro_cola(int(n[4:]), p, t)
        if n.startswith('Penacho'): return giro(x=-p['pluma'])
        if n.startswith('Oreja'): a, f = p['orejas'][0 if n[5] == 'D' else 1]; g = LAD[n[5]]; return giro(x=-a) @ giro(z=-g*f) if n[-1] == '0' else giro(x=-a*.45)
        if n.startswith('Bigote'): g = LAD[n[6]]; return giro(z=g*p['bigote'][0]) if n[-1] == '0' else giro(z=g*p['bigote'][1])
        if n == 'Faldon0': return giro(x=p['falda'] - lim(max(e.alza['D'], e.alza['I'])*.72 - 4, 0, 92)*(1 - lim(abs(p['falda'])/40)))
        if n.startswith('Escarcela'): return eje_giro(X_, -math.radians(lim(e.alza[n[-1]]*.45 - 4, 0, 60)))
        if n.startswith('MiAntena'): return e.giro_ant(q, 0 if n[8] == 'D' else 1, int(n[9]))
        return None
    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); p = e.p; W, pos, S, P, K = e.W, e.pos, e.S, e.P, e.K; vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        for g in s.gs:
            for n in g['n']:
                if n.startswith('Concha'): continue
                if n == 'Salero' and p['salero'] is not None: continue
                if n[-1] == '0' and n.startswith(('Cola', 'Faldon')) or n.startswith(('Escarcela', 'Salero')):          # estas ya quedaron en su lugar (y del tamaño que pida la bola)
                    R = s._local(n, p, t); W[n] = W[e.padre[n]] if R is None else W[e.padre[n]] @ R; continue
                e.pon(n, s._local(n, p, t))
            Wn = s._grupo(g, np.array([W[n] for n in g['n']]), np.array([pos[n] for n in g['n']]), vi, ny, h)
            for n, q in zip(g['n'], Wn):
                if n != 'Salero' or p['salero'] is None: W[n] = q
        e.pon('Maza')
        for n in ('Cadera', 'Pecho', 'Cabeza', 'Yelmo', 'Maza', 'Escudo', 'Lanza'): e.ant[n] = (W[n], pos[n])
        for n, q in e.F.items(): e.ant['F' + n] = q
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
CARAS = ('Risa', 'Paz', 'Aprieta', 'Equis', 'Mareo', 'Destello', 'Rendija', 'MiSeria', 'MiRisa', 'MiHabla', 'MiGrito', 'MiCierra', 'MiFeliz', 'MiParpado', 'Rollo', 'Jura', 'Lengua')
def hornear(m, res, nombre, T_, f, fps=30, sub=4):
    """Simula el clip entero. Los bucles dan varias vueltas y funden el final con la vuelta anterior; las acciones arrancan con los resortes como los deja el reposo
    del que salen (f.previo) y terminan donde los espera aquel al que vuelven (f.vuelve)."""
    k = max(2, int(round(T_*fps))); dt = T_/k/sub; e = res.a; bucle = nombre.endswith('_loop')
    def reposo(base, TB):
        q = (getattr(base, '__name__', repr(base)), TB)
        if q not in _REPOSOS: o = vueltas(base, TB)[1][-1]; _REPOSOS[q] = (o, copy.deepcopy((res.gs, e.ant)))
        else: res.reinicia(); e.T = TB; res.gs, e.ant = copy.deepcopy(_REPOSOS[q][1])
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
