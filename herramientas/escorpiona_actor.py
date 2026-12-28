"""Motor de actuación de la Escorpiona sobreprotectora: un cuerpo con ocho patas que pisan, torso, dos pinzas, una cola que apunta y siete crías.

Una acción es una función pose(t) que devuelve un diccionario; lo que no se nombra queda como en BASE:
    raiz=(x, y, z)  girar=(x, y, z)  eje  aplasta        todo el cuerpo
    cad, cadg / pecho / cab, cabp / lomo                 cadera (corre, gira) · torso · cabeza · lomo
    pies = {'D0': paso(x, z, giro, y, talon), ...}       dónde está cada pantufla en el mundo; las que faltan pisan en su lugar. patea() las calcula solas
    manos = {'D': garra(...), 'I': ...}  pinza=(D, I)    dónde va el CENTRO del agarre, hacia dónde apunta la pinza y cuánto se abre (0 a 1)
    cola = rabo(g, d, w)  colaf                          dónde va el aguijón, hacia dónde pincha y para qué lado hace la panza la cola; colaf 1 = dura, 0 = floja
    corcho                                               1 = puesto, 0 = colgando de su hilo
    mira parp ceno bajo feliz abre pup equis mareo cejas boca nuca quel orejas      cara, ojos de la nuca, quelíceros y nudo del pañuelo
    movil  cuna  luz  descalza                           vueltas del móvil, balanceo de la cuna, filos que brillan, patas sin pantufla
    crias = {0: cria(...), ...}                          las que faltan van en su sitio
El delantal, las llaves, el móvil, los aros, el nudo, la hebra, el corcho suelto, la cola y los saltitos de las crías se mueven solos con resortes.
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
import actor
from actor import (seno, campana, lim, sube, pulso, ks, lugar, mat, TAU, X_, Y_, Z_, _lista, polvo, estrella, vuela, cae, mezcla_giro, lleva)
import escorpiona as E_
from escorpiona import CADP, PIEP, YAWP, FEM, TIB, TOBY, COLA_L, COLA_G, COLA_W, TEL_D, TEL_L, SITIO, MIRA, NP, arco_cola, lado
rad = math.radians

def garra(p, d=(0, 0, 1), up=(0, 1, 0), en='pecho', codo=(1, -.45, -.55)): return dict(p=p, d=d, up=up, en=en, codo=codo)
def espejo(q): f = lambda v: (-v[0], v[1], v[2]); return dict(q, p=f(q['p']), d=f(q['d']), up=f(q['up']))
def par(*a, **k): q = garra(*a, **k); return dict(D=q, I=espejo(q))
def rabo(g, d=(0, -.42, 1), w=(0, .25, -1), en='cuerpo', q=1.0, s=1.0): return dict(g=g, d=d, w=w, en=en, q=q, s=s)
def paso(x, z, giro=0.0, y=0.0, talon=0.0, en='mundo'): return dict(x=x, z=z, giro=giro, y=y, talon=talon, en=en)
CRI0 = dict(lugar=None, giro=(0, 0, 0), cab=(0, 0, 0), pin=((0, 0), (0, 0)), corre=None, cola=(0, 0), salta=0.0, aplasta=1.0, ojos='abre', boca=0.0, tam=1.0, w=1.0, hunde=0.0, capa=0.0)
def cria(**k): assert all(a in CRI0 for a in k), k; q = dict(CRI0); q.update(k); return q

QUIETA = rabo(tuple(COLA_G), tuple(TEL_D), tuple(COLA_W))
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .45, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), lomo=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)), pies={}, rodillas=0.0, manos=None, pinza=(.15, .15),
            cola=QUIETA, colaf=.35, corcho=1.0, mira=(0, 0), parp=(.08, .08), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), boca=('S', 1.0), nuca=dict(mira=(0, 0), parp=.1), quel=.2, orejas=((0, 0), (0, 0)),
            movil=0.0, cuna=(0, 0), colcha=1.0, luz=0.0, descalza=(), crias={}, brinca=1.0, viento=(0, 0, 0), ritmo=dict(mareo=7.5, quel=14.0), fx={}, final=None)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    if b is not None:
        for q in ('manos', 'pies', 'crias', 'nuca'):
            if q in k and isinstance(b.get(q), dict) and isinstance(k[q], dict): k = dict(k, **{q: {**b[q], **k[q]}})
    p.update(k); return p

# ------------------------------------------------------------------------------ ocho patas que pisan de verdad
GRUPO = (('D0', 'I1', 'D2', 'I3'), ('I0', 'D1', 'I2', 'D3'))          # nunca se levantan las ocho: cuatro pisan mientras cuatro avanzan
REST = {f'{l}{i}': (PIEP[i][0]*s, PIEP[i][2], s*YAWP[i]) for i in range(4) for l, s in (('D', 1), ('I', -1))}
def _planta(n, b, abre=1.0): x, z, y = REST[n]; a = rad(b[2]); return np.array([b[0] + (x*math.cos(a) + z*math.sin(a))*abre, b[1] + (-x*math.sin(a) + z*math.cos(a))*abre, b[2]])
def patea(t, B, h=.16, alto=.085, talon=18.0, abre=1.0, desde=0.0, hasta=1e9, minimo=.012):
    """Pisadas para cualquier recorrido del cuerpo, B(t) = (x, z, rumbo en grados). Cada pantufla queda clavada donde pisó hasta que le toca."""
    out = {}
    B_ = lambda u: np.asarray(B(min(hasta, max(desde, u))), float); k = math.floor((t - desde)/h); f = (t - desde)/h - k; ab = abre if callable(abre) else (lambda u: abre)
    for g, G in enumerate(GRUPO):
        kk = k if (k % 2) == g else k - 1          # el último turno de este grupo
        pl = lambda q, n: _planta(n, B_(desde + (q + 1.5)*h) if q >= 0 else B_(desde), ab(desde + (q + 1.5)*h) if q >= 0 else ab(desde))
        for j, n in enumerate(G):
            b = pl(kk, n)
            if kk != k: x, y, ta = b, 0.0, 0.0
            else:
                a = pl(kk - 2, n); u = lim((f - .10*j)/.70); d = float(np.linalg.norm(b[:2] - a[:2])) + abs(b[2] - a[2])*.006; e = u*u*(3 - 2*u); x = a*(1 - e) + b*e; q = lim((d - minimo)/.10); y = alto*q*math.sin(math.pi*u)**.8 if 0 < u < 1 else 0.0; ta = talon*q*math.sin(TAU*u*.8)*(1 - u) if 0 < u < 1 else 0.0
            out[n] = paso(x[0], x[1], x[2], y, ta)
    return out
def cinta(P, v): return {n: dict(q, z=q['z'] - v[1], x=q['x'] - v[0]) for n, q in P.items()}          # la misma marcha vista desde el cuerpo (para los bucles)


class Ponzona(actor.Actor):
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(arriba=38.0, abajo=-56.0), 1.08; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; P = s.P
        s.hij = {i: [n for n in m.orden if n.startswith(f'C{i}') and n != f'C{i}'] for i in range(7)}; s.crias_p = {f'C{i}' for i in range(7)} | {n for L in s.hij.values() for n in L}
        s.punta0 = m.punta - P['Aguijon']; s.vc = [P[f'Cola{i + 1}'] - P[f'Cola{i}'] for i in range(5)] + [P['Aguijon'] - P['Cola5']]; s.ex = [E_.CAB_K if n in ('Mono',) else 1.0 for n in ('Mono',)]
        s.nombre = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', lomo='Lomo', cuna='Cuna', mono='Mono', D='PinzaD', I='PinzaI', punta='Aguijon')

    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        n = s.nombre.get(en, en); q = P[n]
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho']))
        if en in ('D', 'I'): c = s.m.agarre[en]; return R, lambda p: o + R @ (c + np.asarray(p, float))          # medido desde el centro del agarre
        if en == 'punta': return R, lambda p: o + R @ (s.punta0 + np.asarray(p, float))
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        def M(d, b): d = uni(d); b = b - d*np.dot(b, d); b = uni(b) if np.linalg.norm(b) > 1e-5 else uni(V(.01, .3, .9) - d*np.dot(V(.01, .3, .9), d)); return np.column_stack([d, b, cruz(d, b)])
        return M(np.asarray(d1, float), np.asarray(b1, float)) @ M(np.asarray(d0, float), np.asarray(b0, float)).T

    def resolver(s, p, t=0.0):
        P = s.P; r0 = E_.RAIZ_P; s.W, s.pos, s.S = {None: np.eye(3), r0: np.eye(3)}, {None: np.zeros(3), r0: np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq; I3_ = np.eye(3)
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Lomo', giro(*p['lomo'])); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']
        s._pon('Torso', I3_); S['Torso'] = np.array([1 + .020*b, 1 + .012*b, 1 + .034*b]); S['Lomo'] = np.array([1 + .012*b, 1 + .018*b, 1.0]); s._pon('Cuna', giro(x=p['cuna'][0], z=p['cuna'][1])); s._pon('Colcha', I3_); S['Colcha'] = np.array([1, max(.4, p['colcha']), 1])
        s._ojos(p, t); q = p['nuca']; mx, my = q.get('mira', (0, 0)); pa = q.get('parp', .1)
        for l in 'DI': nu = s.m.nuca[l]; s._pon('Nuca' + l, I3_); S['Nuca' + l] = np.ones(3)*q.get('abre', 1.0); s._pon('NucaP' + l, eje_giro(Y_, rad(lim(mx, -34, 34))) @ eje_giro(nu['S'], -rad(lim(my, -24, 24)))); s._pon('NucaT' + l, eje_giro(nu['S'], -rad(34 - 66*pa)))
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; o = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(o['ceja'], g*rad(an)), o['alt']*dy); a, ab = p['orejas'][i]; s._pon('Nudo' + l, giro(x=-a, z=-g*ab)); w = p['quel']; s._pon('Quel' + l, giro(x=6*w*math.sin(t*p['ritmo']['quel'] + i*1.9), y=g*(-12*w + 10*w*math.sin(t*p['ritmo']['quel'] + i*2.4)))); s._pon('Aro' + l, I3_)
        bo, ab = p['boca']
        for n in 'SMOA': s._pon('Boca' + n, I3_); S['Boca' + n] = np.ones(3)*.002
        S['Boca' + bo] = np.array([.72 + .28*min(1, ab), max(.08, ab), 1.0]) if bo == 'A' else np.ones(3)*(ab if bo == 'O' else 1.0)
        s._pon('Mono', I3_); s._pon('Hebra', I3_); s._pon('Llaves', I3_)
        for n in s.m.luces: s._pon(n, I3_) if s.padre[n] in W else None; S[n] = np.ones(3)*(1.0 if p['luz'] > .5 else .002)
        for n in NP: s._pata(p, n)
        for i, l in enumerate('DI'): s._brazo(p, l, p['pinza'][i]); s.ant['Pinza' + l] = (W['Pinza' + l], pos['Pinza' + l])
        return s

    def _pata(s, p, n):
        P, W, pos = s.P, s.W, s.pos; i, g = int(n[1]), 1 if n[0] == 'D' else -1; q = p['pies'].get(n); x0, z0, y0 = REST[n]
        if q is None: q = paso(x0, z0, y0)
        Rw, f = s._en(q['en']); Rp = Rw @ giro(q['talon'], q['giro']); T = f((q['x'], q['y'], q['z'])) + Rp @ V(0, TOBY, -.036); H = pos['Cadera'] + W['Cadera'] @ (lado(CADP[i], g) - P['Cadera'])
        d = T - H; D = float(np.linalg.norm(d)); a, b = FEM, TIB; k = lim(D/((a + b)*.985), 1.0, 1.25); a, b = a*k, b*k; D = min(D, (a + b)*.9985); D = max(D, abs(a - b) + .02); u = uni(d); x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x))
        fu = W['Cadera'] @ V(REST[n][0], 0, REST[n][1] - CADP[i][2]); fu = uni(V(fu[0], .0, fu[2]) + 1e-6*X_); po = W['Cadera'] @ Y_*(1.0) + fu*(.75 + p['rodillas']); po = uni(po - u*np.dot(po, u)); K = H + u*x + po*h; A = H + u*D
        r = s.m.pata[n]; W['Femur' + n] = s._orienta(r['K'] - r['H'], Y_, K - H, W['Cadera'] @ Y_*.4 + po); pos['Femur' + n] = H; W['Tibia' + n] = s._orienta(r['A'] - r['K'], uni(V(r['d'][0], 0, r['d'][2])), A - K, uni(Rp @ Z_ + fu*.4)); pos['Tibia' + n] = K
        R0 = ry(rad(y0)); W['Pie' + n] = Rp @ R0.T; pos['Pie' + n] = A; s._pon('Pantu' + n, np.eye(3)); S_ = s.S; S_['Pantu' + n] = np.ones(3)*(.002 if n in p['descalza'] else 1.0)

    def _meta(s, q, l):
        """Dónde queda la muñeca y cómo gira la pinza para que el agarre caiga en p apuntando a d."""
        Rw, f = s._en(q['en']); M = s._orienta(Z_, Y_, q['d'], q['up']); R = Rw @ M; return f(q['p']) - R @ s.m.agarre[l], R
    def _brazo(s, p, l, abre):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = _lista(p['manos'][l]); T, c, R, ac = np.zeros(3), np.zeros(3), None, 0.0
        for w, q in Q: x, Ri = s._meta(q, l); T = T + x*w; c = c + np.asarray(q['codo'], float)*w; ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float)); v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Pinza' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2)
        fal = np.linalg.norm(T - Hr) - (la + lb)*.92; H = Hr + uni(T - Hr)*lim(fal*.7, 0, .070); Wp = W['Pecho']
        E, F = s._dos(H, T, la, lb, Wp @ np.array([g*c[0], c[1], c[2]]), 1.24); s.falta = getattr(s, 'falta', {}); s.falta[l] = float(np.linalg.norm(T - F))
        W['Brazo' + l] = s._orienta(v1, Y_, E - H, Wp @ V(g*.1, 1, -.1)); pos['Brazo' + l] = H; W['Antebrazo' + l] = s._orienta(v2, Y_, F - E, Wp @ V(0, 1, -.35)); pos['Antebrazo' + l] = E; W['Pinza' + l] = R; pos['Pinza' + l] = F
        s._pon('Dedo' + l, giro(y=-g*(46*abre - 6)))

    # ---- la cola
    def cola(s, p):
        """Puntos de la cadena, giro de cada tramo y giro del aguijón, todavía sin inercia."""
        W, pos, P = s.W, s.pos, s.P; b = pos['Lomo'] + W['Lomo'] @ (P['Cola0'] - P['Lomo']); g = d = w = np.zeros(3); q = e = 0.0
        for a, C in _lista(p['cola']): Rw, f = s._en(C['en']); g = g + f(C['g'])*a; d = d + Rw @ uni(np.asarray(C['d'], float))*a; w = w + Rw @ uni(np.asarray(C['w'], float))*a; q += C['q']*a; e += C['s']*a
        X, E, N, k = arco_cola(b, g, np.array(COLA_L)*e, w, q); Rs = [s._orienta(s.m.cola_e[i], s.m.cola_n[i], E[i], N[i]) for i in range(6)]; d = uni(d); Ra = s._orienta(TEL_D, s.m.telson_n, d, N[5] if abs(np.dot(d, N[5])) < .97 else E[5]); return X, Rs, Ra, k*e

    # ---- las crías
    def crias(s, p, t, res=None, dt=0, ny=1):
        W, pos, S, P = s.W, s.pos, s.S, s.P; s.loc = {}; s.libre = {}
        for i in range(7):
            n = f'C{i}'; q = dict(CRI0); q.update(p['crias'].get(i, {})); casa = lugar('mono' if i == 6 else 'cuna', tuple(SITIO[i]), (0, MIRA[i], 0)); L = q['lugar'] or casa
            if q['w'] < 1 and q['lugar'] is not None: L = [(1 - q['w'], casa)] + [(q['w']*w, l) for w, l in _lista(q['lugar'])]
            x, R, e = s._lugar(L); suelta = sum(w for w, l in _lista(L) if l['en'] == 'mundo'); s.libre[n] = suelta; R = R @ giro(*q['giro']); x = x + R @ V(0, q['salta'] - .10*q['hunde'], 0); k = q['aplasta']; tilt = np.zeros(3)
            if res is not None and suelta < .5 and p['brinca'] > 0:          # va sentada: salta y se ladea cuando la mamá se sacude
                d = res._punta(n, x, 3.1 + .31*i, .22, .085, dt, ny)*p['brinca']; up = max(0.0, d[1]); x = x + V(d[0]*.25, up, d[2]*.25); dl = R.T @ d; tilt = V(-dl[2]*160, 0, dl[0]*160); k = k*(1 + lim(d[1]*2.2, -.16, .16))
            R = R @ giro(x=tilt[0], z=tilt[2]); W[n], pos[n], S[n] = R, x, np.array([k**-.5, k, k**-.5])*q['tam']*e; o = s.loc; I_ = np.eye(3)
            o[n + 'Cab'] = dict(r=giro(*q['cab'])); f = q['corre']; c = q['cola']; o[n + 'Cola'] = dict(r=giro(x=c[0], z=c[1]))
            for j, (l, g) in enumerate((('D', 1), ('I', -1))): a, b = q['pin'][j]; o[f'{n}Pin{l}'] = dict(r=ry(rad(g*a)) @ rx(rad(-b)))
            for j, g in enumerate('AB'): a = TAU*((f or 0) + .5*j); o[f'{n}P{g}'] = dict(r=giro(y=(16*math.sin(a) if f is not None else 0)), t=V(0, max(0, .010*math.cos(a)) if f is not None else 0, 0))
            for nm, v in (('Abre', q['ojos'] == 'abre'), ('Cierra', q['ojos'] == 'cierra'), ('Risa', q['ojos'] == 'risa')): o[n + nm] = dict(s=1.0 if v else .002)
            o[n + 'Boca'] = dict(s=np.array([.75 + .25*q['boca'], q['boca'], 1]) if q['boca'] > .05 else .002)
            if n + 'Buf' in P: o[n + 'Buf'] = dict(r=giro(x=-8 + 10*math.sin(t*3 + i)*0 - tilt[0]*.5, z=tilt[2]*.5))
            if n + 'Capa' in P: o[n + 'Capa'] = dict(r=giro(x=q['capa']))
            if n + 'Chup' in P: o[n + 'Chup'] = {}


DEL = ['Del0', 'Del1', 'Del2', 'Del3']
class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso
    #         pieza      Hz   freno tope aire peso
    COLG = [('NudoD', 4.6, .22, 26, .5, 0), ('NudoI', 5.0, .22, 26, .5, 0), ('AroD', 3.4, .14, 60, .4, .9), ('AroI', 3.7, .14, 60, .4, .9), ('Llaves', 2.7, .13, 55, .3, .9), ('Hebra', 2.2, .16, 60, 1.0, .8), ('CorchoC', 2.4, .10, 85, .4, 1.0), ('Mono', 5.4, .30, 7, .1, 0)] + [('Pantu' + n, 6.0, .32, 7, 0, 0) for n in NP]
    def __init__(s, a):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso in s.COLG: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso))
        n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), -9.))
        s.vd = [P[DEL[i + 1]] - P[DEL[i]] for i in range(3)] + [V(0, -.080, .004)]; s.lm = float(np.linalg.norm(m.movil_b - P['Movil'])); s.vm = [m.colgantes[i] - P[f'Mov{i}'] for i in range(4)]; s.reinicia()
    def reinicia(s): s.a.ant = {}; s.g['q'] = None; s.d = None; s.x1 = {}; s.cq = None; s.pe = {}

    def _punta(s, n, x, hz, ze, tope, dt, ny):
        """Resorte de un punto en el mundo: devuelve cuánto se separa de donde debería estar."""
        q = s.x1.get(n)
        if q is None or np.linalg.norm(q[2] - x) > .45: q = s.x1[n] = [x.copy(), np.zeros(3), x.copy()]
        a, v, x0 = q; om = TAU*hz; ut = (x - x0)/dt
        for i in range(ny): h = dt/ny; xi = x0 + (x - x0)*(i + 1)/ny; v = v + ((xi - a)*om*om + (ut - v)*2*ze*om)*h; a = a + v*h
        d = a - x; L = float(np.linalg.norm(d))
        if L > tope: d = d*tope/L; a = x + d; v = ut + (v - ut)*.6
        s.x1[n] = [a, v, x.copy()]; return d

    def _pendulo(s, n, x, L, hz, ze, dt, ny, piso=.03, tope=80):
        """Algo que cuelga de un hilo desde x: devuelve hacia dónde apunta el hilo."""
        q = s.pe.get(n)
        if q is None or np.linalg.norm(q[2] - x) > .6: q = s.pe[n] = [x - Y_*L, np.zeros(3), x.copy()]
        a, v, x0 = q; om = TAU*hz
        for i in range(ny):
            h = dt/ny; xi = x0 + (x - x0)*(i + 1)/ny; ob = xi - Y_*L; v = v + ((ob - a)*om*om - v*2*ze*om)*h; b = a + v*h; b = xi + uni(b - xi)*L
            if b[1] < piso and xi[1] > piso - L: y = max(-L*.999, min(L, piso - xi[1])); ho = V(b[0] - xi[0], 0, b[2] - xi[2]); ho = ho/max(1e-6, np.linalg.norm(ho)) if np.linalg.norm(ho) > 1e-6 else X_; b = xi + V(0, y, 0) + ho*math.sqrt(max(0, L*L - y*y))
            v = (b - a)/h*(.6 if b[1] < piso + .002 else 1.0); a = b
        s.pe[n] = [a, v, x.copy()]; d = uni(a - x); c = -d[1]
        if c < math.cos(rad(tope)) and a[1] > piso + .01: ho = V(d[0], 0, d[2]); ho = uni(ho); d = ho*math.sin(rad(tope)) - Y_*math.cos(rad(tope)); s.pe[n][0] = x + d*L; s.pe[n][1] = v*.5
        return d

    def _delantal(s, p, dt, ny, vi):
        """Cuatro eslabones que cuelgan: buscan la vertical y la forma del cuerpo a la vez, y no atraviesan las patas de adelante, la panza ni el piso."""
        e = s.a; W, pos, P = e.W, e.pos, e.P; Rc = W['Pecho']; x0 = pos['Pecho'] + Rc @ (P['Del0'] - P['Pecho']); h = dt/ny; L = [float(np.linalg.norm(v)) for v in s.vd]
        ca = [(pos['Cadera'] + W['Cadera'] @ (V(0, .500, .06) - P['Cadera']), pos['Cadera'] + W['Cadera'] @ (V(0, .40, .10) - P['Cadera']), .225)]; fr = uni(Rc @ V(0, -.1, 1)); kc = (.85, .60, .40, .30); an = [Rc @ v for v in s.vd]
        T = [x0]; [T.append(T[-1] + uni(an[i]*kc[i]/L[i] + V(0, -1, 0)*(1 - kc[i]) + 1e-6*fr)*L[i]) for i in range(4)]
        if s.d is None: s.d = [np.array(x) for x in T[1:]]; s.dv = [np.zeros(3)]*4; s.d0 = x0.copy()
        ut = (x0 - s.d0)/dt; s.d0 = x0.copy()
        for _ in range(ny):
            pr = x0
            for i in range(4):
                q, v = s.d[i], s.dv[i]; ob = pr + uni(an[i]*kc[i]/L[i] + V(0, -1, 0)*(1 - kc[i]) + 1e-6*fr)*L[i]; om = TAU*(4.4 - .70*i); v = v + ((ob - q)*om*om - (v - ut*.55)*2*.20*om + (vi - v*.25)*(.5 + .4*i))*h; q2 = q + v*h
                for A, B, r in ca:
                    ab = B - A; u = lim(float(np.dot(q2 - A, ab)/max(1e-9, np.dot(ab, ab)))); c = A + ab*u; w = q2 - c; dw = float(np.linalg.norm(w))
                    if dw < r: q2 = q2 + fr*max(0.0, (math.sqrt(max(0.0, r*r - dw*dw + float(np.dot(w, fr))**2)) - float(np.dot(w, fr))))*.6
                q2 = pr + uni(q2 - pr)*L[i]; roza = q2[1] < .022
                if q2[1] < .020: q2 = V(q2[0], .020, q2[2]); ho = V(q2[0] - pr[0], 0, q2[2] - pr[2]); y = q2[1] - pr[1]; r_ = math.sqrt(max(0, L[i]**2 - y*y)); q2 = pr + V(0, y, 0) + uni(ho if np.linalg.norm(ho) > 1e-5 else V(fr[0], 0, fr[2]))*r_
                s.dv[i] = (q2 - q)/h*(.90 if roza else .985); s.d[i] = q2; pr = q2
        pr = x0; la = Rc @ X_
        for i, n in enumerate(DEL): d = s.d[i] - pr; W[n] = e._orienta(s.vd[i], X_, d, la if abs(np.dot(uni(d), la)) < .95 else Rc @ Z_); pos[n] = pr; pr = s.d[i]
        W['Delantal'], pos['Delantal'] = np.eye(3), P['Delantal'].copy()

    def _cola(s, p, dt, ny):
        """Cada coyuntura busca su lugar, más floja hacia la punta; el largo se conserva y no baja del piso."""
        e = s.a; W, pos, S, P = e.W, e.pos, e.S, e.P; X, Rs, Ra, k = e.cola(p); f = p['colaf']; n = 6; h = dt/ny; Lr = [float(np.linalg.norm(X[i + 1] - X[i])) for i in range(n)]
        if s.cq is None: s.cq = [x.copy() for x in X[1:]]; s.cu = [np.zeros(3)]*n; s.c0 = [x.copy() for x in X[1:]]
        ut = [(X[i + 1] - s.c0[i])/dt for i in range(n)]; s.c0 = [x.copy() for x in X[1:]]
        for _ in range(ny):
            an = X[0]
            for i in range(n):
                om = TAU*(4.4 - .34*i); q, u = s.cq[i], s.cu[i]; u = u + ((X[i + 1] - q)*om*om + (ut[i] - u)*2*.30*om)*h; q2 = q + u*h; q2 = q2*(1 - f*h*60*0) if 0 else q2; q2 = q2 + (X[i + 1] - q2)*f**2*.5; q2 = an + uni(q2 - an)*Lr[i]; r = .085 if i < 5 else .080
                if q2[1] < r and an[1] > r - Lr[i]: y = max(-Lr[i]*.98, r - an[1]); ho = V(q2[0] - an[0], 0, q2[2] - an[2]); ho = uni(ho) if np.linalg.norm(ho) > 1e-6 else -Z_; q2 = an + V(0, y, 0) + ho*math.sqrt(max(0, Lr[i]**2 - y*y))
                s.cu[i] = (q2 - q)/h; s.cq[i] = q2; an = q2
        an = X[0]; D = np.eye(3)
        for i in range(n):
            nm = f'Cola{i}'; b = s.cq[i]*(1 - f**3) + X[i + 1]*f**3; D = lleva(X[i + 1] - X[i], b - an); W[nm] = D @ Rs[i]; pos[nm] = an; S[nm] = np.array([1, 1, 1.0])*1.0; an = b
            m0 = e.m.cola_e[i]; S[nm] = np.ones(3) if k < 1.002 else np.ones(3)*min(1.32, k)
        W['Aguijon'] = mezcla_giro(np.eye(3), D, .8) @ Ra; pos['Aguijon'] = an; S['Aguijon'] = np.ones(3)

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny; s._cola(p, dt, ny); I_ = np.eye(3); co = p['corcho'] > .5
        for n in ('Corcho', 'CorchoC', 'LuzTelson'): e._pon(n, I_)
        S['Corcho'] = np.ones(3)*(1.0 if co else .002); S['CorchoC'] = np.ones(3)*(.002 if co else 1.0)
        for i in range(6): e._pon(f'LuzCola{i}', I_)
        # ---- el torso rebota un poco
        A = pos['Pecho'] + W['Pecho'] @ (V(0, .74, .18) - P['Pecho']); d = W['Pecho'].T @ s._punta('pecho', A, 4.4, .24, .020, dt, ny); S['Torso'] = S['Torso']*np.array([1, 1 + d[1]*1.2, 1 - d[1]*.8])
        # ---- lo que cuelga con peso propio
        g = s.g; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ W[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi*.5, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        e._pon('Hebra', W[pad['Hebra']].T @ W['Hebra'])
        s._delantal(p, dt, ny, vi)
        # ---- el móvil de cuna: siempre cuelga derecho, gira y se hamaca
        e._pon('Movil', I_); a = pos['Movil']; d = s._pendulo('movil', a, s.lm, 1.7, .12, dt, ny, piso=.10, tope=78); fr = W['Cuerpo'] @ Z_; yw = math.atan2(fr[0], fr[2]); W['Movil'] = lleva(-Y_, d) @ ry(yw + TAU*p['movil']); e._pon('LuzMovil', I_); S['LuzMovil'] = np.ones(3)*(1.0 if p['luz'] < -.5 else .002)
        for i in range(4): n = f'Mov{i}'; e._pon(n, I_); d = s._pendulo(n, pos[n], float(np.linalg.norm(s.vm[i])), 1.9 + .23*i, .10, dt, ny, piso=.05, tope=70); W[n] = lleva(-Y_, d) @ W['Movil'] @ ry(math.sin(t*1.7 + i*2.2)*0)
        # ---- las crías, al final: dependen de la cuna, del moño, de las pinzas o de la cola
        for n in ('Mono', 'Cuna', 'Aguijon', 'Cabeza', 'PinzaD', 'PinzaI', 'Cuerpo', 'Lomo'): e.ant[n] = (W[n], pos[n])
        e.crias(p, t, s, dt, ny); return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; Rc, c = W['Cuerpo'], pos['Cuerpo']
        for i in range(7): n = f'C{i}'; q = pos[n]; f = e.libre[n]; pos[n] = q*f + (c + Rc @ (e.sq*(Rc.T @ (q - c))))*(1 - f)          # lo que va encima se aplasta con el cuerpo
        for n in e.m.orden:
            if n in e.fx or n == E_.RAIZ_P or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for i in range(6):          # cuando la cola se estira, lo que sigue ya va en su lugar: se descuenta la escala de la madre
            k = float(np.max(S[f'Cola{i}']))
            if k > 1.001:
                for n in [f'Cola{i + 1}' if i < 5 else 'Aguijon', f'LuzCola{i}'] + (['Movil'] if i == 4 else []): v = (o[n]['t'] + P[n] - P[f'Cola{i}'])/k; o[n]['t'] = v - (P[n] - P[f'Cola{i}']); o[n]['s'] = np.asarray(o[n].get('s', 1.0))*np.ones(3)/(k if not n.startswith('Luz') else 1)
        for n, q in e.loc.items(): o[n] = dict(r=q.get('r', np.eye(3)), t=np.asarray(q.get('t', (0, 0, 0)), float), s=np.asarray(q.get('s', 1.0), float)*np.ones(3))
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o


BLANDOS = DEL + [f'Cola{i}' for i in range(6)] + ['Aguijon', 'Movil', 'Torso', 'Mov0', 'Mov1', 'Mov2', 'Mov3'] + [f'C{i}' for i in range(7)]

def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Una acción arranca con los resortes tal como los deja el reposo del que sale (f.previo) y llega al que sigue (f.vuelve) sin salto."""
    import escorpiona_efectos as FX
    k = max(2, int(round(T*fps))); dt = T/k/sub; res.reinicia(); out = []; bucle = nombre.endswith('_loop')
    if bucle:
        for v in range(max(2, int(math.ceil(2.6/T)) + 1)):
            out = []
            for i in range(k*sub):
                u = ((i + 1)/(k*sub)*T) % T; o = res.paso(f(u), u, dt)
                if (i + 1) % sub == 0: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        def reposo(base, TB):
            res.reinicia(); kb = int(round(TB*fps))*2; [res.paso(base(0.0), 0.0, TB/kb) for _ in range(60)]
            for i in range(kb): u = ((i + 1)/kb*TB) % TB; o = res.paso(base(u), u, TB/kb)
            return o
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF = reposo(*fin) if fin and fin != pre else None
        if pre: o = reposo(*pre); oF = o if fin == pre else oF
        else: o = [res.paso(f(0.0), 0.0, dt) for i in range(int(1.0/dt))][-1]
        out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        if oF is not None:          # lo que cuelga llega a donde lo espera el reposo
            for j in range(9):
                w = 1 - j/9; w = w*w*(3 - 2*w)
                for n in list(res.g['n']) + BLANDOS:
                    A, B = out[-1 - j][n], oF[n]; q = dict(A, r=mezcla_giro(A['r'], B['r'], w), t=np.asarray(A['t'])*(1 - w) + np.asarray(B['t'])*w)
                    if 's' in A and 's' in B and n not in ('CorchoC',): q['s'] = np.asarray(A['s'])*(1 - w) + np.asarray(B['s'])*w
                    out[-1 - j][n] = q
        if fin is not None:          # los efectos se apagan antes de que termine el clip
            for n in res.a.fx:
                if oF is not None and np.max(oF[n].get('s', 1)) > .01: continue
                for j in range(5): out[-1 - j][n] = dict(out[-1 - j][n], s=np.maximum(.002, np.asarray(out[-1 - j][n].get('s', 1.0))*j/5))
    rap = [n for n in res.a.fx if n.startswith(FX.RAPIDOS)]; actor._sin_viajes(out, [n for n in res.a.fx if n not in rap], bucle=bucle); actor._sin_viajes(out, rap, bucle=bucle, salto=1.4); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
