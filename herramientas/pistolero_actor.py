"""Motor de actuación del Escorpión pistolero: ocho patas que pisan, torso, dos pinzas, una cola que apunta como un arma, un poncho de tela y una planta que se cree perro.

Una acción es una función pose(t) que devuelve un diccionario; lo que no se nombra queda como en BASE:
    raiz=(x, y, z)  girar=(x, y, z)  eje  aplasta        todo el cuerpo
    cad, cadg / pecho / cab, cabp / lomo                 cadera (corre, gira) · torso · cabeza · lomo
    pies = {'D0': paso(x, z, giro, y, talon), ...}       dónde está cada bota en el mundo; las que faltan pisan en su lugar. patea() las calcula solas
    manos = {'D': garra(...), 'I': ...}  pinza=(D, I)    dónde va el CENTRO del agarre, hacia dónde apunta la pinza y cuánto se abre (0 a 1)
    cola = rabo(g, d, w)  colaf                          dónde va el aguijón, hacia dónde apunta y para qué lado hace la panza; colaf 1 = dura, 0 = floja
    arma = lugar(...)  gira  tambor  martillo  balas     La Señora: en 'D' va en la pinza; gira = vueltas en el dedo (grados); balas = cuántas quedan prendidas
    sombrero = lugar(...) o (x, y, z)                    en la cabeza (con ese ladeo) o donde se diga; si se le vuela, aparece el sombrerito de abajo
    hombro  vuelo                                        1 = poncho echado al hombro derecho (va en serio) · el ruedo se abre al girar
    bigote = (alza, enrosca) o ((..), (..))              las alas del bigote y sus puntas
    mira parp ceno bajo feliz abre pup equis mareo cejas boca quel paja      la cara
    rulo = perro(...)                                    su planta rodadora; sin nombrarla va sentada en la montura
    reloj  cartel  armonica  flor  dinas  soga  luz  luzt        lo que saca, lo que se enciende
El poncho, el sombrero, la pluma, el bigote, las alforjas, los estribos, la cantimplora, las espuelas, la cola y Rulo se mueven solos con resortes.
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
import actor
from actor import (seno, campana, lim, sube, pulso, ks, lugar, mat, TAU, X_, Y_, Z_, _lista, polvo, estrella, vuela, cae, mezcla_giro, lleva)
import pistolero as E_
from pistolero import CADP, PIEP, YAWP, FEM, TIB, TOBY, COLA_L, COLA_G, COLA_W, TEL_D, TEL_L, NP, arco_cola, lado, ARMA, BOCA_A, GAT, RULO, RULO_R, PON_C, PON_R, poncho_p, poncho_f
rad = math.radians; NES = [n for n in NP if n != E_.PANTU]          # las siete botas con espuela

def garra(p, d=(0, 0, 1), up=(0, 1, 0), en='pecho', codo=(1, -.45, -.55)): return dict(p=p, d=d, up=up, en=en, codo=codo)
def espejo(q): f = lambda v: (-v[0], v[1], v[2]); return dict(q, p=f(q['p']), d=f(q['d']), up=f(q['up']))
def par(*a, **k): q = garra(*a, **k); return dict(D=q, I=espejo(q))
def rabo(g, d=(0, -.36, 1), w=(0, .22, -1), en='cuerpo', q=1.0, s=1.0): return dict(g=g, d=d, w=w, en=en, q=q, s=s)
def paso(x, z, giro=0.0, y=0.0, talon=0.0, en='mundo'): return dict(x=x, z=z, giro=giro, y=y, talon=talon, en=en)
RUL0 = dict(lugar=None, w=1.0, giro=(0, 0, 0), rueda=0.0, salta=0.0, aplasta=1.0, tam=1.0, ojos='abre', boca=.6, lengua=1.0, menea=0.0, orejas=(0, 0), cejas=(0, 0), boca2=1.0)
def perro(**k): assert all(a in RUL0 for a in k), k; q = dict(RUL0); q.update(k); return q

QUIETA = rabo(tuple(COLA_G), tuple(TEL_D), tuple(COLA_W)); EN_MANO = lugar('D'); LADEO = (-6, 0, 0)
BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .50, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), lomo=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)), pies={}, rodillas=0.0, manos=None, pinza=(.12, .15),
            cola=QUIETA, colaf=.35, arma=EN_MANO, gira=0.0, tambor=0.0, martillo=0.0, balas=6, sombrero=LADEO, hombro=0.0, vuelo=0.0, bigote=(0, 0), mira=(0, 0), parp=(.34, .34), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), boca=('S', 1.0), quel=.0, paja=1.0,
            rulo={}, reloj=None, cartel=None, armonica=None, flor=0.0, dinas=(1, 1, 1), soga=1.0, luz=0.0, luzt=0.0, descalza=(), brinca=1.0, viento=(0, 0, 0), ritmo=dict(mareo=7.5, quel=14.0), fx={}, final=None)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    if b is not None:
        for q in ('manos', 'pies', 'rulo'):
            if q in k and isinstance(b.get(q), dict) and isinstance(k[q], dict): k = dict(k, **{q: {**b[q], **k[q]}})
    p.update(k); return p

# ------------------------------------------------------------------------------ ocho patas que pisan de verdad
GRUPO = (('D0', 'I1', 'D2', 'I3'), ('I0', 'D1', 'I2', 'D3'))          # nunca se levantan las ocho: cuatro pisan mientras cuatro avanzan
REST = {f'{l}{i}': (PIEP[i][0]*s, PIEP[i][2], s*YAWP[i]) for i in range(4) for l, s in (('D', 1), ('I', -1))}
def _planta(n, b, abre=1.0): x, z, y = REST[n]; a = rad(b[2]); return np.array([b[0] + (x*math.cos(a) + z*math.sin(a))*abre, b[1] + (-x*math.sin(a) + z*math.cos(a))*abre, b[2]])
def patea(t, B, h=.16, alto=.085, talon=18.0, abre=1.0, desde=0.0, hasta=1e9, minimo=.012):
    """Pisadas para cualquier recorrido del cuerpo, B(t) = (x, z, rumbo en grados). Cada bota queda clavada donde pisó hasta que le toca."""
    out = {}
    B_ = lambda u: np.asarray(B(min(hasta, max(desde, u))), float); k = math.floor((t - desde)/h); f = (t - desde)/h - k; ab = abre if callable(abre) else (lambda u: abre)
    for g, G in enumerate(GRUPO):
        kk = k if (k % 2) == g else k - 1
        pl = lambda q, n: _planta(n, B_(desde + (q + 1.5)*h) if q >= 0 else B_(desde), ab(desde + (q + 1.5)*h) if q >= 0 else ab(desde))
        for j, n in enumerate(G):
            b = pl(kk, n)
            if kk != k: x, y, ta = b, 0.0, 0.0
            else:
                a = pl(kk - 2, n); u = lim((f - .10*j)/.70); d = float(np.linalg.norm(b[:2] - a[:2])) + abs(b[2] - a[2])*.006; e = u*u*(3 - 2*u); x = a*(1 - e) + b*e; q = lim((d - minimo)/.10); y = alto*q*math.sin(math.pi*u)**.8 if 0 < u < 1 else 0.0; ta = talon*q*math.sin(TAU*u*.8)*(1 - u) if 0 < u < 1 else 0.0
            out[n] = paso(x[0], x[1], x[2], y, ta)
    return out
def cinta(P, v): return {n: dict(q, z=q['z'] - v[1], x=q['x'] - v[0]) for n, q in P.items()}          # la misma marcha vista desde el cuerpo (para los bucles)

# ------------------------------------------------------------------------------ la forma del poncho: caído, o echado sobre el hombro derecho
PF = np.array([poncho_f(c) for c in range(PON_C)]); PT0 = np.array([[poncho_p(f, r) for r in range(PON_R + 1)] for f in PF])          # [columna][fila]
def _hombro():
    T = PT0.copy()
    for c in range(PON_C):
        f = math.degrees(PF[c]); f = f - 360 if f > 180 else f
        w = lim((f + 14)/20)*lim((128 - f)/24)          # las columnas del frente derecho y del costado
        if w <= 0: continue
        k = (f + 5)/115; P = [V(.150 + .050*k, .950, .150 - .085*k), V(.225 + .045*k, .958 - .012*k, .075 - .070*k), V(.245 + .055*k, .885 - .030*k, -.060 - .030*k), V(.250 + .075*k, .770 - .050*k, -.130 - .030*k)]
        for r in range(4): T[c, r + 1] = T[c, r + 1]*(1 - w) + P[r]*w
    return T
PT1 = _hombro(); PUP = np.linalg.norm(PT1 - PT0, axis=2)


class Pistolero(actor.Actor):
    RELATIVO = ('arma', 'rulo', 'cartel', 'reloj', 'sombrero')
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(arriba=30.0, abajo=-40.0), 1.02; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; P = s.P
        s.punta0 = m.punta - P['Aguijon']; s.nombre = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', lomo='Lomo', montura='Montura', funda='Funda', D='PinzaD', I='PinzaI', punta='Aguijon', arma='Arma', rulo='Rulo', cartel='Cartel', reloj='Reloj', sombrero='Sombrero')
        s.fuera = {n for n in m.orden if n.startswith('Pon') and n != 'Poncho'}

    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        n = s.nombre.get(en, en); q = P[n]
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho'])*(0 if en in s.RELATIVO else 1))
        if en in ('D', 'I'): c = s.m.agarre[en]; return R, lambda p: o + R @ (c + np.asarray(p, float))          # medido desde el centro del agarre
        if en == 'punta': return R, lambda p: o + R @ (s.punta0 + np.asarray(p, float))
        if en in s.RELATIVO: return R, lambda p: o + R @ np.asarray(p, float)
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        def M(d, b): d = uni(d); b = b - d*np.dot(b, d); b = uni(b) if np.linalg.norm(b) > 1e-5 else uni(V(.01, .3, .9) - d*np.dot(V(.01, .3, .9), d)); return np.column_stack([d, b, cruz(d, b)])
        return M(np.asarray(d1, float), np.asarray(b1, float)) @ M(np.asarray(d0, float), np.asarray(b0, float)).T

    def resolver(s, p, t=0.0):
        P = s.P; r0 = E_.RAIZ_P; s.W, s.pos, s.S = {None: np.eye(3), r0: np.eye(3)}, {None: np.zeros(3), r0: np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq; I3_ = np.eye(3)
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Lomo', giro(*p['lomo'])); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']
        s._pon('Torso', I3_); S['Torso'] = np.array([1 + .020*b, 1 + .012*b, 1 + .034*b]); S['Lomo'] = np.array([1 + .010*b, 1 + .014*b, 1.0]); s._pon('Montura', I3_); s._pon('Funda', I3_); s._ojos(p, t)
        bi = p['bigote']; bi = (bi, bi) if np.isscalar(bi[0]) else bi
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; o = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(o['ceja'], g*rad(an)), o['alt']*dy); w = p['quel']; s._pon('Quel' + l, giro(x=8*w*math.sin(t*p['ritmo']['quel'] + i*1.9), y=g*(8*w*math.sin(t*p['ritmo']['quel'] + i*2.4)))); a, b_ = bi[i]; s._pon('Bigote' + l, giro(z=g*a)); s._pon('BigoteP' + l, giro(z=g*b_))
        bo, ab = p['boca']
        for n in 'SMOA': s._pon('Boca' + n, I3_); S['Boca' + n] = np.ones(3)*.002
        S['Boca' + bo] = np.array([.72 + .28*min(1, ab), max(.08, ab), 1.0]) if bo == 'A' else np.ones(3)*(ab if bo == 'O' else 1.0)
        so = p['sombrero']; libre = isinstance(so, (dict, list)); s.puesto = not libre or all(q['en'] == 'cabeza' for _, q in _lista(so))          # con el sombrero en la cara no asoma el otro
        if not libre: s._pon('Sombrero', giro(*so))
        else: x, Rs, e = s._lugar(so); W['Sombrero'], pos['Sombrero'], S['Sombrero'] = Rs, x, np.ones(3)*e
        for n in ('Paja', 'Rollo', 'AlforjaI', 'Cantimplora', 'Lazo', 'EstriboD', 'EstriboI', 'Pluma'): s._pon(n, I3_)
        S['Paja'] = np.ones(3)*max(.002, p['paja']); S['Lazo'] = np.ones(3)*max(.002, p['soga'])
        for n in s.m.luces: s._pon(n, I3_) if s.padre[n] in W else None; S[n] = np.ones(3)*(1.0 if p['luz'] > .5 else .002)
        for n in NP: s._pata(p, n)
        for i, l in enumerate('DI'): s._brazo(p, l, p['pinza'][i]); s.ant['Pinza' + l] = (W['Pinza' + l], pos['Pinza' + l])
        x, Ra, e = s._lugar(p['arma']); R2 = Ra @ rx(rad(p['gira'])); W['Arma'], pos['Arma'], S['Arma'] = R2, x + Ra @ GAT*e - R2 @ GAT*e, np.ones(3)*e; s._pon('Tambor', rz(rad(p['tambor']))); s._pon('Martillo', rx(-rad(42*p['martillo'])))
        return s

    def _pata(s, p, n):
        P, W, pos = s.P, s.W, s.pos; i, g = int(n[1]), 1 if n[0] == 'D' else -1; q = p['pies'].get(n); x0, z0, y0 = REST[n]
        if q is None: q = paso(x0, z0, y0)
        Rw, f = s._en(q['en']); Rp = Rw @ giro(q['talon'], q['giro']); T = f((q['x'], q['y'], q['z'])) + Rp @ V(0, TOBY, -.036); H = pos['Cadera'] + W['Cadera'] @ (lado(CADP[i], g) - P['Cadera'])
        d = T - H; D = float(np.linalg.norm(d)); a, b = FEM, TIB; k = lim(D/((a + b)*.985), 1.0, 1.25); a, b = a*k, b*k; D = min(D, (a + b)*.9985); D = max(D, abs(a - b) + .02); u = uni(d); x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x))
        fu = W['Cadera'] @ V(REST[n][0], 0, REST[n][1] - CADP[i][2]); fu = uni(V(fu[0], .0, fu[2]) + 1e-6*X_); po = W['Cadera'] @ Y_*(1.0) + fu*(.75 + p['rodillas']); po = uni(po - u*np.dot(po, u)); K = H + u*x + po*h; A = H + u*D
        r = s.m.pata[n]; W['Femur' + n] = s._orienta(r['K'] - r['H'], Y_, K - H, W['Cadera'] @ Y_*.4 + po); pos['Femur' + n] = H; W['Tibia' + n] = s._orienta(r['A'] - r['K'], uni(V(r['d'][0], 0, r['d'][2])), A - K, uni(Rp @ Z_ + fu*.4)); pos['Tibia' + n] = K
        R0 = ry(rad(y0)); W['Pie' + n] = Rp @ R0.T; pos['Pie' + n] = A; s._pon('Pantu' + n, np.eye(3)); s.S['Pantu' + n] = np.ones(3)*(.002 if n in p['descalza'] else 1.0)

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

    # ---- Rulo
    def rulo(s, p, t, res=None, dt=0, ny=1):
        W, pos, S = s.W, s.pos, s.S; q = dict(RUL0); q.update(p['rulo']); casa = lugar('montura', tuple(RULO)); L = q['lugar'] or casa
        if q['w'] < 1 and q['lugar'] is not None: L = [(1 - q['w'], casa)] + [(q['w']*w, l) for w, l in _lista(q['lugar'])]
        x, R, e = s._lugar(L); suelto = sum(w for w, l in _lista(L) if l['en'] == 'mundo'); s.rul_libre = suelto; R = R @ giro(*q['giro']); x = x + V(0, q['salta'], 0); k = q['aplasta']; tilt = np.zeros(3)
        if res is not None and suelto < .5 and p['brinca'] > 0: d = res._punta('Rulo', x, 3.3, .22, .080, dt, ny)*p['brinca']; x = x + V(d[0]*.25, max(0.0, d[1]), d[2]*.25); dl = R.T @ d; tilt = V(-dl[2]*150, 0, dl[0]*150); k = k*(1 + lim(d[1]*2.0, -.14, .14))
        R = R @ giro(x=tilt[0], z=tilt[2]) @ rx(rad(q['rueda'])); W['Rulo'], pos['Rulo'], S['Rulo'] = R, x, np.array([k**-.5, k, k**-.5])*q['tam']*e; I_ = np.eye(3)
        for nm, o in (('Abre', 'abre'), ('Cierra', 'cierra'), ('Risa', 'risa')): s._pon('Rulo' + nm, I_); S['Rulo' + nm] = np.ones(3)*(1.0 if q['ojos'] == o else .002)
        s._pon('RuloBoca', I_); S['RuloBoca'] = np.array([.7 + .3*q['boca'], max(.05, q['boca']), 1.0]) if q['boca'] > .05 else np.ones(3)*.002; s._pon('RuloLengua', I_); S['RuloLengua'] = np.ones(3)*max(.002, q['lengua']); s._pon('RuloCola', giro(z=q['menea']))
        for i, (l, g) in enumerate((('D', 1), ('I', -1))): s._pon('RuloOr' + l, giro(z=g*q['orejas'][i])); s._pon('RuloCe' + l, giro(z=-g*q['cejas'][1]), (0, q['cejas'][0], 0))


class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso
    #         pieza         Hz   freno tope aire peso
    COLG = [('Sombrero', 5.2, .30, 4, .3, 0), ('Pluma', 4.6, .16, 13, .9, 0), ('BigoteD', 5.6, .24, 7, .2, 0), ('BigoteI', 5.9, .24, 7, .2, 0), ('Paja', 6.4, .16, 11, .3, 0), ('PuntaD', 4.0, .18, 34, 1.2, .3), ('PuntaI', 4.4, .18, 34, 1.2, .3), ('AlforjaI', 2.7, .16, 16, .1, .7), ('Cantimplora', 2.9, .13, 24, .1, .9), ('Lazo', 3.3, .16, 18, .2, .8), ('EstriboD', 2.4, .11, 34, .2, .9), ('EstriboI', 2.5, .11, 34, .2, .9), ('Rollo', 5.0, .30, 5, 0, 0),
            ('RuloOrD', 4.4, .18, 24, .8, .2), ('RuloOrI', 4.9, .18, 24, .8, .2), ('RuloLengua', 4.0, .18, 26, .6, .6), ('RuloCola', 4.6, .18, 20, .5, 0)] + [('Pantu' + n, 6.0, .32, 6, 0, 0) for n in NP]
    COLG2 = [('BigotePD', 4.2, .16, 16, .4, 0), ('BigotePI', 4.5, .16, 16, .4, 0)]          # cuelgan de algo que también cuelga
    def __init__(s, a): s.a = a; s.g = s._grupo(s.COLG); s.g2 = s._grupo(s.COLG2); s.reinicia()
    def _grupo(s, G):
        m, P = s.a.m, s.a.P; L = []
        for n, hz, ze, tope, aire, peso in G: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, (q[d > np.percentile(d, 65)].mean(0) if n != 'Sombrero' else V(0, .2, 0)), hz, ze, tope, aire, peso))
        n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); return dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), -9.), q=None)
    def reinicia(s): s.a.ant = {}; s.g['q'] = s.g2['q'] = None; s.x1 = {}; s.cq = None; s.pq = None

    def _punta(s, n, x, hz, ze, tope, dt, ny):
        """Resorte de un punto en el mundo: devuelve cuánto se separa de donde debería estar."""
        q = s.x1.get(n)
        if q is None or np.linalg.norm(q[2] - x) > .45: q = s.x1[n] = [x.copy(), np.zeros(3), x.copy()]
        a, v, x0 = q; om = TAU*hz; ut = (x - x0)/dt
        for i in range(ny): h = dt/ny; xi = x0 + (x - x0)*(i + 1)/ny; v = v + ((xi - a)*om*om + (ut - v)*2*ze*om)*h; a = a + v*h
        d = a - x; L = float(np.linalg.norm(d))
        if L > tope: d = d*tope/L; a = x + d; v = ut + (v - ut)*.6
        s.x1[n] = [a, v, x.copy()]; return d

    KC = np.array([.94, .74, .56, .46]); FR = np.array([7.4, 4.9, 3.5, 2.7])
    def _poncho(s, p, dt, ny, vi):
        """16 columnas de 4 nudos: cada uno busca la forma del cuerpo y la vertical a la vez, choca con brazos, torso, montura, Rulo y piso, y no se arruga de más."""
        e = s.a; W, pos, P = e.W, e.pos, e.P; Rc = W['Pecho']; o = pos['Pecho']; q0 = P['Pecho']; h_ = lim(p['hombro']); w = h_*h_*(3 - 2*h_); T = PT0*(1 - w) + PT1*w; sb = math.sin(math.pi*w); T[:, 1:, 1] += PUP[:, 1:]*.42*sb; T[:, 1:, 0] += PUP[:, 1:]*.30*sb
        if p['vuelo']: v = p['vuelo']; k = np.array([0, .10, .28, .52, .78])*v; r_ = T[:, :, [0, 2]] - np.array([0, E_.PON_Z]); T[:, :, [0, 2]] += r_*k[None, :, None]*.62; T[:, :, 1] += k[None, :]*.20
        M = o + (T - q0) @ Rc.T; L = np.linalg.norm(M[:, 1:] - M[:, :-1], axis=2); ab = np.array([0, -1.0, 0]); mv = PUP[:, 1:] > .05; kc = s.KC[None, :]*np.ones((PON_C, 1)); kc = np.where(mv, kc*(1 - w) + .97*w, kc); kc[6:11, 2:] = np.maximum(kc[6:11, 2:], .88)          # la espalda sigue al cuerpo: suelta, la punta quedaba a veces arriba y a veces abajo del lomo
        if p['vuelo']: kc = kc + (1 - kc)*lim(p['vuelo'])*.7
        def meta(ant_, r): d = M[:, r + 1] - M[:, r]; n = np.linalg.norm(d, axis=1, keepdims=True); u = d/np.maximum(n, 1e-9)*kc[:, r:r + 1] + ab*(1 - kc[:, r:r + 1]); return ant_ + u/np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)*L[:, r:r + 1]
        if s.pq is None:
            a = M[:, 0]; Q = []
            for r in range(4): a = meta(a, r); Q.append(a)
            s.pq = np.stack(Q, 1); s.pv = np.zeros_like(s.pq); s.p0 = M[:, 0].copy()
        ut = (M[:, 0] - s.p0)/dt; s.p0 = M[:, 0].copy(); h = dt/ny; A, B, R_ = [], [], []
        for l in 'DI':
            g = 1.0 if l == 'D' else 1.12; H, C, F = pos['Brazo' + l], pos['Antebrazo' + l], pos['Pinza' + l]; ad = C + (F - C)*.55
            for a, b, r in ((H, C, .096*g), (C, ad, .088*g)): A.append(a); B.append(b); R_.append(r)
        f = lambda n, q: pos[n] + W[n] @ (np.asarray(q, float) - P[n]); A += [f('Pecho', (-.055, .86, .098)), f('Pecho', (0, .56, .075)), f('Lomo', (0, .50, -.02))]; B += [f('Pecho', (.055, .86, .098)), f('Pecho', (0, .74, .088)), f('Lomo', (0, .50, -.36))]; R_ += [.165, .198, .165]
        if e.rul_libre < .5: A.append(pos['Rulo']); B.append(pos['Rulo'] + V(0, 1e-3, 0)); R_.append(RULO_R*.92)
        A, B, R_ = np.array(A), np.array(B), np.array(R_); AB = B - A; q2 = np.maximum((AB**2).sum(1), 1e-9); vi_ = np.asarray(vi, float)
        for _ in range(ny):
            a = M[:, 0]
            for r in range(4):
                ob = meta(a, r); q, v = s.pq[:, r], s.pv[:, r]; om = TAU*(s.FR[r]*(1 - w*mv[:, r]) + 7.0*w*mv[:, r])[:, None]; v = v + ((ob - q)*om*om - (v - ut*(.80 - .12*r))*2*.24*om + (vi_ - v*.25)*(.3 + .5*r))*h; x = q + v*h
                D = x[:, None] - A[None]; u = np.clip((D*AB[None]).sum(2)/q2[None], 0, 1); c = A[None] + AB[None]*u[..., None]; d = x[:, None] - c; n = np.linalg.norm(d, axis=2); me = n < R_[None]; me[6:11, 6:] = False          # a la espalda, el lomo y Rulo la empujaban a veces para arriba y a veces para abajo
                if me.any(): x = x + ((d/np.maximum(n, 1e-6)[..., None])*np.where(me, R_[None] - n, 0)[..., None]).sum(1)
                d = x - a; x = a + d*(L[:, r]/np.maximum(np.linalg.norm(d, axis=1), 1e-6))[:, None]; pi = x[:, 1] < .03; x[pi, 1] = .03
                s.pv[:, r] = (x - q)/h*.985; s.pv[pi, r] *= .86; s.pq[:, r] = x; a = x
            # entre columnas vecinas: ni muy juntas ni muy abiertas
            for r in range(4):
                x = s.pq[:, r]; y = np.roll(x, -1, 0); d = y - x; n = np.linalg.norm(d, axis=1); l0 = np.linalg.norm(np.roll(M[:, r + 1], -1, 0) - M[:, r + 1], axis=1); ob = np.clip(n, l0*.62, l0*1.22); c = d/np.maximum(n, 1e-6)[:, None]*((n - ob)*.25)[:, None]; s.pq[:, r] = x + c - np.roll(c, 1, 0)
        X = np.concatenate([M[:, :1], s.pq], 1)
        def ejes(T_): S = np.roll(T_, -1, 0) - np.roll(T_, 1, 0); N = np.empty_like(T_); N[:, 1:-1] = T_[:, 2:] - T_[:, :-2]; N[:, 0] = T_[:, 1] - T_[:, 0]; N[:, -1] = T_[:, -1] - T_[:, -2]; S = S/np.maximum(np.linalg.norm(S, axis=2, keepdims=True), 1e-9); N = N - S*(N*S).sum(2, keepdims=True); N = N/np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); return np.stack([S, N, np.cross(S, N)], 3)
        E1 = ejes(X); G = np.einsum('crij,crkj->crik', E1, s.E0 if hasattr(s, 'E0') else ejes(PT0)); s.E0 = getattr(s, 'E0', ejes(PT0))
        for c in range(PON_C):
            for r in range(1, 5): n = f'Pon{c}_{r}'; W[n] = G[c, r]; pos[n] = X[c, r]
        W['Poncho'], pos['Poncho'] = np.eye(3), P['Poncho'].copy()

    def _cola(s, p, dt, ny):
        """Cada coyuntura busca su lugar, más floja hacia la punta; el largo se conserva y no baja del piso."""
        e = s.a; W, pos, S, P = e.W, e.pos, e.S, e.P; X, Rs, Ra, k = e.cola(p); f = p['colaf']; n = 6; h = dt/ny; Lr = [float(np.linalg.norm(X[i + 1] - X[i])) for i in range(n)]
        if s.cq is None: s.cq = [x.copy() for x in X[1:]]; s.cu = [np.zeros(3)]*n; s.c0 = [x.copy() for x in X[1:]]
        ut = [(X[i + 1] - s.c0[i])/dt for i in range(n)]; s.c0 = [x.copy() for x in X[1:]]
        for _ in range(ny):
            an = X[0]
            for i in range(n):
                om = TAU*(4.6 - .34*i); q, u = s.cq[i], s.cu[i]; u = u + ((X[i + 1] - q)*om*om + (ut[i] - u)*2*.30*om)*h; q2 = q + u*h; q2 = q2 + (X[i + 1] - q2)*f**2*.5; q2 = an + uni(q2 - an)*Lr[i]; r = .085 if i < 5 else .080
                if q2[1] < r and an[1] > r - Lr[i]: y = max(-Lr[i]*.98, r - an[1]); ho = V(q2[0] - an[0], 0, q2[2] - an[2]); ho = uni(ho) if np.linalg.norm(ho) > 1e-6 else -Z_; q2 = an + V(0, y, 0) + ho*math.sqrt(max(0, Lr[i]**2 - y*y))
                s.cu[i] = (q2 - q)/h; s.cq[i] = q2; an = q2
        an = X[0]; D = np.eye(3)
        for i in range(n): nm = f'Cola{i}'; b = s.cq[i]*(1 - f**3) + X[i + 1]*f**3; D = lleva(X[i + 1] - X[i], b - an); W[nm] = D @ Rs[i]; pos[nm] = an; an = b; S[nm] = np.ones(3) if k < 1.002 else np.ones(3)*min(1.32, k)
        W['Aguijon'] = mezcla_giro(np.eye(3), D, .8) @ Ra; pos['Aguijon'] = an; S['Aguijon'] = np.ones(3)

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny; s._cola(p, dt, ny); I_ = np.eye(3)
        for n in ('LuzTelson', 'Flor', 'PuntaD', 'PuntaI'): e._pon(n, I_)
        S['LuzTelson'] = np.ones(3)*max(.002, p['luzt']); S['Flor'] = np.ones(3)*max(.002, p['flor'])
        for i in range(6): e._pon(f'LuzCola{i}', I_)
        A = pos['Pecho'] + W['Pecho'] @ (V(0, .80, .18) - P['Pecho']); d = W['Pecho'].T @ s._punta('pecho', A, 4.6, .24, .016, dt, ny); S['Torso'] = S['Torso']*np.array([1, 1 + d[1]*1.2, 1 - d[1]*.8])
        for n in ('PinzaD', 'PinzaI', 'Arma', 'Aguijon', 'Cabeza', 'Sombrero', 'Cuerpo', 'Lomo', 'Montura'): e.ant[n] = (W[n], pos[n])
        e.rulo(p, t, s, dt, ny); e.ant['Rulo'] = (W['Rulo'], pos['Rulo'])
        for nm, k in (('Reloj', 'reloj'), ('Cartel', 'cartel'), ('Armonica', 'armonica')):          # lo que sale de los bolsillos
            q = p[k]
            if q is None: continue
            x, R, es = e._lugar(q['lugar'] if 'lugar' in q else q); W[nm], pos[nm], S[nm] = R, x, np.ones(3)*max(.002, es); e.ant[nm] = (R, x)
            if nm == 'Reloj': e._pon('RelojTapa', ry(-rad(158*q.get('abre', 0)))); ho = q.get('hora', 11.92); e._pon('AgujaH', rz(rad(90 - 30*ho))); e._pon('AgujaM', rz(-rad(360*(ho % 1)))); S['AgujaH'] = S['AgujaM'] = np.ones(3)
            if nm == 'Cartel':
                for i in range(3): e._pon(f'Cero{i}', I_); S[f'Cero{i}'] = np.ones(3)*(1.0 if i < q.get('ceros', 0) else .002)
        for G in (s.g, s.g2):          # lo que cuelga con peso propio
            Wp = np.array([W[pad[k]] for k in G['n']]); x = np.array([pos[k] for k in G['n']]); R = np.array([W[pad[k]].T @ W[k] for k in G['n']])
            for _ in range(ny): Wn = s._paso(G, Wp, x, R, vi*.5, h)
            for k, q in zip(G['n'], Wn): W[k] = q
            if G is s.g:
                for l in 'DI': r_ = W['BigoteP' + l] if False else None; g = 1 if l == 'D' else -1; bi = p['bigote']; bi = (bi, bi) if np.isscalar(bi[0]) else bi; e._pon('BigoteP' + l, giro(z=g*bi['DI'.index(l)][1]))
                e._pon('Pluma', W['Sombrero'].T @ W['Pluma'])
        for i, n in enumerate(NES): d = s._punta('Esp' + n, pos['Pantu' + n], 5.4 + .4*(i % 3), .10, .06, dt, ny); fr = W['Pantu' + n] @ e.m.pata[n]['d']; L_ = uni(cruz(Y_, e.m.pata[n]['d'])); e._pon('Esp' + n, eje_giro(L_, float(np.dot(d, fr) + d[1])*26))          # las rodajas tintinean
        s._poncho(p, dt, ny, vi); return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; Rc, c = W['Cuerpo'], pos['Cuerpo']; q = pos['Rulo']; f = e.rul_libre; pos['Rulo'] = q*f + (c + Rc @ (e.sq*(Rc.T @ (q - c))))*(1 - f)
        for n in e.m.orden:
            if n in e.fx or n == E_.RAIZ_P or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for i in range(6):          # cuando la cola se estira, lo que sigue ya va en su lugar: se descuenta la escala de la madre
            k = float(np.max(S[f'Cola{i}']))
            if k > 1.001:
                for n in [f'Cola{i + 1}' if i < 5 else 'Aguijon', f'LuzCola{i}']: v = (o[n]['t'] + P[n] - P[f'Cola{i}'])/k; o[n]['t'] = v - (P[n] - P[f'Cola{i}']); o[n]['s'] = np.asarray(o[n].get('s', 1.0))*np.ones(3)/(k if not n.startswith('Luz') else 1)
        nb = p['balas']
        for i in range(6): o[f'Cart{i}'] = dict(s=np.ones(3)*(1.0 if i < nb else .002)); o[f'Bala{i}'] = dict(s=np.ones(3)*(1.0 if i < nb else .002))
        for i in range(3): o[f'Dina{i}'] = dict(s=np.ones(3)*(1.0 if p['dinas'][i] else .002))
        o['Sombrerito'] = dict(s=np.ones(3)*(.002 if e.puesto else 1.0))
        for nm, k in (('Reloj', 'reloj'), ('Cartel', 'cartel'), ('Armonica', 'armonica')):
            if p[k] is None: o[nm] = dict(s=np.ones(3)*.002)
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o


BLANDOS = [f'Pon{c}_{r}' for c in range(PON_C) for r in range(1, 5)] + [f'Cola{i}' for i in range(6)] + ['Aguijon', 'Torso', 'Rulo', 'BigotePD', 'BigotePI'] + ['Esp' + n for n in NES]

def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Una acción arranca con los resortes tal como los deja el reposo del que sale (f.previo) y llega al que sigue (f.vuelve) sin salto."""
    import pistolero_efectos as FX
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
                    if 's' in A and 's' in B: q['s'] = np.asarray(A['s'])*(1 - w) + np.asarray(B['s'])*w
                    out[-1 - j][n] = q
        if fin is not None:          # los efectos se apagan antes de que termine el clip
            for n in res.a.fx:
                if oF is not None and np.max(oF[n].get('s', 1)) > .01: continue
                for j in range(5): out[-1 - j][n] = dict(out[-1 - j][n], s=np.maximum(.002, np.asarray(out[-1 - j][n].get('s', 1.0))*j/5))
    rap = [n for n in res.a.fx if n.startswith(FX.RAPIDOS)]; actor._sin_viajes(out, [n for n in res.a.fx if n not in rap], bucle=bucle); actor._sin_viajes(out, rap, bucle=bucle, salto=1.4); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
