"""Actuación del Cangrejo boxeador: dos piernas que se plantan solas, dos brazos que buscan un punto y todo lo que cuelga, con inercia.

Una postura es un diccionario; lo que no se nombra queda como en BASE:

    raiz=(x, y, z)  girar=(x, y, z)  eje        todo el cuerpo: se corre y gira alrededor de "eje" (caídas, saltos)
    cad=(x, y, z)  cadg=(x, y, z)               cadera: cuánto se corre y cuánto gira. De ahí nace la fuerza de cada golpe
    torso=(x, y, z)                             giro del tronco sobre la cadera (y negativo = adelanta el hombro izquierdo, "D")
    pies   = {'D': pie(...), 'I': pie(...)}     corrimiento desde su lugar: x, y, z, talón (levanta el talón y pivotea en la punta) y giro
    brazos = {'D': golpe(p, do, codo), ...}     p: muñeca; do: hacia dónde mira el dorso; codo: hacia dónde apunta (afuera, arriba, adelante).
                                                La muñeca va siempre derecha, en línea con el antebrazo, como debe ser; quiebra=(x, z) la dobla
                                                en='pelea' (default): se mide desde la cadera, sin girar con el tronco; 'torso' o 'mundo'
    hombros = {'D': (x, y, z), ...}             cuánto se adelanta o sube cada hombro
    guantes = {'D': (largo, ancho), ...}        se aplastan al pegar; pulgar = (D, I) grados
    patas  = dict(abre, sube, onda, fase)       patitas de los costados
    ve = (x, y, z)                              adónde miran los ojos, en el mundo (por defecto, al frente a la altura de la cara)
    y todo lo de cangrejo.gesto(): mira, parp, ceno, bajo, feliz, abre, pup, equis, mareo, cejas, tallos, boca, lengua

"D" es +x: su mano izquierda, la del jab. "I", la derecha: la del directo.
"""
import math
import numpy as np
from prismas import *
from leon_alba_clips import lleva, mezcla_giro
import actor
from actor import ks, pie, seno, campana, lim, sube, pulso, TAU, X_, Y_, Z_, estrella, vuela, cae, polvo, mat, Resortes, hornear
import cangrejo as C

LADOS = (('D', 1), ('I', -1))
def golpe(p, do=(1, 0, 0), codo=(.35, -1, -.2), en='pelea', quiebra=(0, 0), a=None, fijo=0.0): return dict(p=p, do=do, codo=codo, en=en, quiebra=quiebra, a=a, fijo=fijo)          # fijo = 1: el codo no gira con el tronco (ganchos)
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, C.CADERA_ + C.SUBE, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), torso=(0, 0, 0), pies=dict(D=pie(), I=pie()), brazos={}, hombros={}, guantes={}, pulgar=(0, 0), patas={}, respira=.3, viento=0.0, fx={}, piezas={}, ve=(0, 1.0, 3.0), fija=.9)          # fija: cuánto sostienen la mirada los ojos cuando la antena se sacude
def con(b=None, **k): p = dict(BASE if b is None else b); p.update(k); return p
def _lista(L): return [(1.0, L)] if isinstance(L, dict) else [q for q in L if q[0] > 1e-4]
FORMA_DE = dict(g=dict(brazos='a', cadg='d', cad='d', torso='s', pies='d', hombros='a'), v=dict(brazos='s', cadg='s'))          # g: golpe (la cadera arranca y el puño llega último, acelerando); v: vuelve
ANTES = dict(pies=.025, cad=.030, cadg=.045, torso=.020, ojos=.0)          # cuánto se adelanta cada parte al puño
def mezcla(a, b, w):
    """Entre dos valores de una postura, sean lo que sean."""
    if isinstance(a, dict) and isinstance(b, dict):
        if ('en' in a or 'en' in b) and (a.get('en') != b.get('en') or (a.get('a') is None) != (b.get('a') is None)): return [(1 - w, a), (w, b)]
        return {k: mezcla(a.get(k, b.get(k)), b.get(k, a.get(k)), w) for k in {**a, **b}}
    if a is None or b is None or isinstance(a, str) or callable(a) or callable(b): return a if w < .5 else b
    if isinstance(a, list) or isinstance(b, list): return [(q*(1 - w), l) for q, l in _lista(a)] + [(q*w, l) for q, l in _lista(b)]
    if isinstance(a, tuple): return tuple(mezcla(x, y, w) for x, y in zip(a, b))
    return np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w if isinstance(a, np.ndarray) else a*(1 - w) + b*w
def sec(t, *K, antes=ANTES, alza=.30):
    """De postura en postura: K = (segundo, postura[, forma]). Cada parte del cuerpo llega a su tiempo (primero la cadera, al final el puño) y
    el pie que cambia de lugar se levanta solo."""
    out = {}
    for c in {k for q in K for k in q[1]}:
        if c == 'fx': continue
        u = t + antes.get(c, 0.0); v = lambda q, c=c: q[1][c] if q[1].get(c) is not None else BASE.get(c, PREDET.get(c))
        if u <= K[0][0]: out[c] = v(K[0]); continue
        if u >= K[-1][0]: out[c] = v(K[-1]); continue
        i = 0
        while K[i + 1][0] <= u: i += 1
        fo = K[i + 1][2] if len(K[i + 1]) > 2 else 's'; fo = FORMA_DE[fo].get(c, 's') if fo in FORMA_DE else fo; w = actor.FORMA[fo]((u - K[i][0])/(K[i + 1][0] - K[i][0])); a, b = v(K[i]), v(K[i + 1])
        out[c] = mezcla(a, b, w)
        if c == 'pies':
            for l in 'DI':
                A, B = a[l], b[l]
                if isinstance(out[c][l], dict) and isinstance(A, dict): d = math.hypot(A['x'] - B['x'], A['z'] - B['z']); out[c][l] = dict(out[c][l], y=out[c][l]['y'] + (min(.055, d*alza)*math.sin(math.pi*lim(w)) if d > .035 else 0))
    return con(None, **out)
PREDET = dict(mira=(0, 0), parp=(0, 0), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=(1, 1), pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), tallos=((0, 0), (0, 0)), boca=0.0, lengua=0.0, ojog=((0, 0, 0), (0, 0, 0)))
def cadena(t, A, *pasos):
    """Pasa de un golpe a otro: cadena(t, A, (desde, hasta, B[, forma]), ...). forma: la de ks (s, l, a, d, r)."""
    for i in range(len(pasos) - 1, -1, -1):
        a, b, B = pasos[i][:3]
        if t >= b: return B
        if t > a: ant = pasos[i - 1][2] if i else A; w = actor.FORMA[pasos[i][3] if len(pasos[i]) > 3 else 's']((t - a)/(b - a)); return [(1 - w, ant), (w, B)]
    return A


class Actor:
    def __init__(s, m): s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
    _marco = staticmethod(actor.Actor._marco); _dos = staticmethod(actor.Actor._dos)
    @staticmethod
    def _ejes(l, a, do): th, a, do = C.ejes_guante(l, a, do); return np.column_stack([th, a, do])*np.array([1 if l == 'D' else -1, 1, 1])          # x del mundo en reposo

    def _pon(s, n, R=None, dt=(0, 0, 0)):
        pa = s.padre[n]; R = np.eye(3) if R is None else R; s.W[n] = s.W[pa] @ R; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa] + np.asarray(dt, float))

    def _en(s, en):
        P = s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        a = V(0, C.SUBE, 0)          # las posturas se escriben con las alturas del dibujo (sin levantar)
        if en == 'torso': R, o = s.W['Torso'], s.pos['Torso']; return R, lambda p: o + R @ (np.asarray(p, float) + a - P['Torso'])
        R = s.W['Cuerpo']; o = s.pos['Cadera']; return R, lambda p: o + R @ (np.asarray(p, float) + a - P['Cadera'])          # 'pelea'

    def _vista(s, p):
        """Los ojos no se despegan del rival: 've' es un punto del mundo; el giro se reparte entre la antena y el ojo. mira se suma."""
        q = {k: p[k] for k in C.GESTO if k in p}
        if p.get('ve') is None: return q
        R, o = s.W['Torso'], s.pos['Torso']; mi, og = [], []; m0 = q.get('mira', (0, 0)); g0 = q.get('ojog', ((0, 0, 0), (0, 0, 0)))
        for i, l in enumerate('DI'):
            d = R.T @ (np.asarray(p['ve'], float) - (o + R @ (s.m.ojo[l]['c'] - s.P['Torso']))); y, x = math.degrees(math.atan2(d[0], max(.05, d[2]))), math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))); a, b = lim(y*.68, -42, 42), lim(-x*.5, -24, 24); mm = m0 if np.ndim(m0[0]) == 0 else m0[i]
            og.append((g0[i][0] + b, g0[i][1] + a, g0[i][2])); mi.append((y - a + mm[0], x + b + mm[1]))
        q['mira'], q['ojog'] = tuple(mi), tuple(og); return q

    def resolver(s, p, t=0.0):
        P, m = s.P, s.m; s.W, s.pos, s.S = {None: np.eye(3), 'Cangrejo': np.eye(3)}, {None: np.zeros(3), 'Cangrejo': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej + R @ (P['Cuerpo'] - ej); k = p['aplasta']; S['Cuerpo'] = np.array([k**-.5, k, k**-.5])
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Torso', giro(*p['torso'])); b = p['respira']; s.g = g = C.gesto(m, t=t, **s._vista(p)); g['Carne'] = dict(s=np.array([1 + .016*b, 1 + .006*b, 1 + .034*b])); g['Caparazon'] = dict(t=(0, 0, -.004*b))
        # ---- piernas
        for l, s_ in LADOS:
            f = m.pie[l]; Tt, Rt, ac = np.zeros(3), None, 0.0
            for w, q in _lista(p['pies'].get(l) or pie()):
                Rp = giro(q['talon'], q['giro'], q['ladeo']); piv = f['bola'] if q['talon'] >= 0 else f['taco']; T = piv + V(q['x'], q['y'], q['z']) + Rp @ (P['Bota' + l] - piv)
                if q['en'] != 'mundo': Rw, F = s._en(q['en']); T, Rp = F(T - V(0, C.SUBE, 0)), Rw @ Rp
                Tt = Tt + T*w; ac += w; Rt = Rp if Rt is None else mezcla_giro(Rt, Rp, w/ac)
            T, Rp = Tt, Rt
            H = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera']); v1, v2 = P['Canilla' + l] - P['Muslo' + l], P['Bota' + l] - P['Canilla' + l]; lat = W['Cadera'] @ X_
            E, F_ = s._dos(H, T, np.linalg.norm(v1), np.linalg.norm(v2), Rp @ np.array([s_*.10, .15, .8]) + W['Cadera'] @ np.array([s_*.30, .1, .6]), 1.14)
            lt = uni(lat*.5 + Rp @ X_*.5); W['Muslo' + l] = s._marco(E - H, lt) @ s._marco(v1, X_).T; pos['Muslo' + l] = H; W['Canilla' + l] = s._marco(F_ - E, lt) @ s._marco(v2, X_).T; pos['Canilla' + l] = E; W['Bota' + l] = Rp; pos['Bota' + l] = F_
            Rm = W['Cadera'].T @ lleva(W['Cadera'] @ v1, E - H) @ W['Cadera']; s._pon('Pernera' + l, mezcla_giro(np.eye(3), Rm, .72)); s._pon('Borla' + l)
        # ---- brazos: la muñeca derecha, en línea con el antebrazo
        for l, s_ in LADOS:
            hom, cod, mun, a0, d0 = C.BRAZO[l]; Q = _lista(p['brazos'].get(l) or golpe(mun, (s_, 0, 0), en='torso')); T, c, do, qb, aa = np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(2), np.zeros(3); wa = 0.0
            for w, q in Q: Rq, F = s._en(q['en']); T = T + F(q['p'])*w; k_ = np.asarray(q['codo'], float)*np.array([s_, 1, 1]); c = c + (W['Torso'] @ k_*(1 - q['fijo']) + W['Cuerpo'] @ k_*q['fijo'])*w; do = do + Rq @ uni(q['do'])*w; qb = qb + np.asarray(q['quiebra'], float)*w; aa, wa = (aa + Rq @ uni(q['a'])*w, wa + w) if q['a'] is not None else (aa, wa)
            Ht = pos['Torso'] + W['Torso'] @ (P['Brazo' + l] - P['Torso'] + np.asarray(p['hombros'].get(l, (0, 0, 0)), float)); v1, v2 = cod - hom, mun - cod; la, lb = np.linalg.norm(v1), np.linalg.norm(v2)
            H = Ht + uni(T - Ht)*lim((np.linalg.norm(T - Ht) - (la + lb)*.92)*.7, 0, .055); E, F_ = s._dos(H, T, la, lb, c, 1.06); l0, l1 = np.cross(v1, v2), np.cross(E - H, F_ - E); l1 = l1 if np.linalg.norm(l1) > 1e-6 else W['Torso'] @ l0
            W['Brazo' + l] = s._marco(E - H, l1) @ s._marco(v1, l0).T; pos['Brazo' + l] = H; W['Antebrazo' + l] = s._marco(F_ - E, l1) @ s._marco(v2, l0).T; pos['Antebrazo' + l] = E
            a = uni(F_ - E); a = uni(a*(1 - wa) + aa) if wa > 0 else a; G = s._ejes(l, a, do) @ giro(x=qb[0], z=qb[1]); W['Guante' + l] = G; pos['Guante' + l] = F_
            al, an = p['guantes'].get(l, (1.0, 1.0)); S['Guante' + l] = np.array([an, al, an]); s._pon('Lazo' + l); s._pon('Pulgar' + l, giro(z=-s_*p['pulgar'][0 if l == 'D' else 1]))
        # ---- patitas y antenas
        q = dict(abre=0.0, sube=0.0, onda=0.0, fase=0.0); q.update(p['patas'])
        for l, s_ in LADOS:
            for i in range(3):
                on = q['onda']*math.sin(TAU*(q['fase'] + i*.22 + (.5 if l == 'I' else 0))); s._pon(f'Pata{l}{i}', giro(z=s_*(q['sube']*(1.1 - .25*i) + on), y=-s_*on*.6)); s._pon(f'Pua{l}{i}', giro(z=s_*(q['abre'] + on*.8)))
            s._pon('Tallo' + l, g['Tallo' + l]['r']); s._pon('Tallo2' + l, g['Tallo2' + l]['r'])
        for n, v in p['piezas'].items(): g[n] = v
        return s


class Cuelga(Resortes):
    """Todo lo que cuelga o es blando: antenas, patitas, perneras, moños, borlas y pulgares. Se simula madre primero, hija después."""
    #        pieza    Hz   freno tope aire peso piso
    G1 = [(f'Tallo{l}', 8.5, .36, 15, .3, .0, .04) for l in 'DI'] + [(f'Pata{l}{i}', 7.5 + .5*i, .30, 26, .4, .3, .012) for l in 'DI' for i in range(3)] + [(f'Pernera{l}', 5.2, .42, 16, 1.6, .15, .02) for l in 'DI'] + [(f'Borla{l}', 4.2, .28, 56, 1.4, 1.8, .010) for l in 'DI'] + [(f'Lazo{l}', 7.5, .40, 38, 1.0, .9, .010) for l in 'DI'] + [(f'Pulgar{l}', 12.0, .34, 12, .1, .0, .02) for l in 'DI']
    G2 = [(f'Tallo2{l}', 9.0, .32, 15, .4, .0, .04) for l in 'DI'] + [(f'Pua{l}{i}', 8.5 + .5*i, .28, 30, .4, .2, .010) for l in 'DI' for i in range(3)]
    def __init__(s, a):
        s.a = a; s.gs = []
        for L in (s.G1, s.G2):
            n, v = [], []
            for q in L: x = np.concatenate([f[0] for f in s.a.m.piezas[q[0]]['caras']]) - a.P[q[0]]; d = np.linalg.norm(x, axis=1); n.append(q[0]); v.append(x[d > np.percentile(d, 65)].mean(0))
            _, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.gs.append(dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)))
        s.reinicia()
    def reinicia(s):
        for g in s.gs: g['q'] = None
    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); W, pos, pad, P = e.W, e.pos, e.padre, e.P; ny = max(1, int(round(dt/s.DT))); h = dt/ny; vi = np.array([0, 0, -float(p['viento'])])
        ojo0 = {l: W['Tallo2' + l] @ e.g['Ojo' + l]['r'] for l in 'DI'}          # adónde tienen que mirar los ojos aunque la antena se sacuda
        for g in s.gs:
            loc = {k: e._loc0(k) for k in g['n']} if g is s.gs[1] else None
            if loc:
                for k in g['n']: pa = pad[k]; W[k] = W[pa] @ loc[k]; pos[k] = pos[pa] + W[pa] @ (P[k] - P[pa])
            Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ W[k] for k in g['n']])
            if g is s.gs[0]: e.l0 = {k: W[pad[k]].T @ W[k] for k in s.gs[1]['n']}
            for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi, h)
            for k, q in zip(g['n'], Wn): W[k] = q
        for l in 'DI': e.g['Ojo' + l] = dict(e.g['Ojo' + l], r=mezcla_giro(e.g['Ojo' + l]['r'], W['Tallo2' + l].T @ ojo0[l], p['fija']))
        return s._salida(p, t)
    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}
        for n in W:
            if n is None or n == 'Cangrejo': continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n, v in e.g.items():
            if n.startswith('Tallo'): continue
            o[n] = {**o.get(n, {}), **v}
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): o[n] = dict(t=np.asarray(v.get('p', (0, -1, 0)), float) - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        return o
Actor._loc0 = lambda s, k: s.l0[k]
