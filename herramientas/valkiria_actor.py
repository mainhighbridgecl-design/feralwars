"""Motor de actuación del Águila valkiria: dos piernas, dos brazos con garras, dos alas de cuarenta plumas que se pliegan como capa, trenzas, paño, lanza, escudo
y una ardilla en el hombro.

Una acción es una función pose(t) que devuelve un diccionario; lo que no se nombra queda como en BASE:
    raiz girar eje aplasta · cad cadg · pecho · cab cabp · pies · hombros · mira parp ceno bajo feliz abre pup equis mareo cejas boca lengua       como en actor.py
    manos = {'D': toma('Lanza', h), 'I': toma('Escudo')} o mano(...)       toma: la mano va al objeto y lo agarra a la altura h; el OBJETO manda
    puno = (D, I)                      0 = abierta, 1 = cerrada · pulgar = (D, I): 1 = parado
    alas = ala(...) o (D, I)           abre 0 = capa, 1 = desplegada · alza sube el ala entera · barre hacia atrás (negativo: adelante) · incl · codo · muneca · fan
    alitas = (alza, abre)              las del casco: 0 = normales, + = paradas, - = caídas
    lanza escudo cuerno tinta          lugar(...) de cada cosa; None = la lanza y el escudo en la mano, el cuerno en el cinturón
    trz = (dirección, fuerza) o None   las trenzas: hacia dónde van (en el pecho) y cuánto mandan sobre el peso
    chisme = ardi(...)                 sin nombrarla va sentada en la hombrera
    perg = dict(lugar, largo, piso)    el pergamino: cuántos tramos se ven y hacia dónde sigue por el suelo
    luz luzl                           la piedra del peto y del casco · la hoja de la lanza
Las plumas, las alitas, la cola, las trenzas, el paño, las tiras, las cintas, el cuerno, la bolsa y el jirón se mueven solos con resortes.
"""
import math
import numpy as np
from prismas import *
import actor, valkiria as E_
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, mezcla_giro, lleva)
rad = math.radians

def toma(obj, h=0.0, codo=(1, -.55, -.75), inv=False, yaw=0.0, x=0.0): return dict(toma=obj, h=h, codo=codo, inv=inv, yaw=yaw, x=x)
def ala(abre=0.0, alza=0.0, barre=0.0, incl=0.0, codo=0.0, muneca=0.0, fan=1.0, comba=0.0): return dict(abre=abre, alza=alza, barre=barre, incl=incl, codo=codo, muneca=muneca, fan=fan, comba=comba)
def mezcla(a, b, w): return {k: a[k]*(1 - w) + b[k]*w for k in a}
CH0 = dict(lugar=None, w=1.0, giro=(0, 0, 0), brazos=((0, 0), (0, 0)), cab=(0, 0, 0), salta=0.0, aplasta=1.0, tam=1.0, ojos='abre', boca=0.0, lupa=0.0, cola=(0, 0), pies=(0, 0))
def ardi(**k): assert all(a in CH0 for a in k), k; q = dict(CH0); q.update(k); return q
CAPA, VUELO = ala(0.0), ala(1.0)

BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .60, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)), pies=dict(D=pie(), I=pie()), manos=dict(D=toma('Lanza'), I=toma('Escudo')), puno=(1.0, 1.0), pulgar=(0.0, 0.0),
            alas=CAPA, alitas=(0, 0), colaa=(0, 0), lanza=lugar('mundo', (.47, .64, .12)), escudo=lugar('mundo', (-.44, .60, .10), (0, -40, 0)), cuerno=None, tinta=None, trz=None, chisme={}, perg=None, luz=0.0, luzl=0.0,
            mira=(0, 0), parp=(.10, .10), ceno=(12, 12), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), boca=0.0, lengua=0.0, viento=(0, 0, 0), ritmo=dict(lengua=9.0, mareo=7.5), fx={}, final=None)
def con(b=None, **k):
    b = BASE if b is None else b; p = dict(b)
    for a in k: assert a in BASE, a
    for q in ('manos', 'pies', 'chisme'):
        if q in k and isinstance(b.get(q), dict) and isinstance(k[q], dict): k = dict(k, **{q: {**b[q], **k[q]}})
    p.update(k); return p

BP, BA = -26.0, 14.0          # barrido de la capa (abraza la espalda) y del ala abierta


class Brunilda(actor.Actor):
    OBJ = ('Lanza', 'Escudo', 'Cuerno', 'Chisme', 'Perg', 'Tinta')
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(m.angulo), 1.04; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}; s.falta = {}
        s.bola = {l: m.pies[l]['bola'] for l in 'DI'}; s.taco = {l: m.pies[l]['taco'] for l in 'DI'}; s.nombre = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', D='ManoD', I='ManoI', lanza='Lanza', escudo='Escudo', chisme='Chisme', perg='Perg', cuerno='Cuerno', hombrera='Hombrera')

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        def M(d, b): d = uni(d); b = b - d*np.dot(b, d); b = uni(b) if np.linalg.norm(b) > 1e-5 else uni(V(.01, .3, .9) - d*np.dot(V(.01, .3, .9), d)); return np.column_stack([d, b, cruz(d, b)])
        return M(np.asarray(d1, float), np.asarray(b1, float)) @ M(np.asarray(d0, float), np.asarray(b0, float)).T

    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        n = s.nombre.get(en, en); q = P[n]; ob = n in s.OBJ
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho'])*(0 if ob else 1))
        if en in ('D', 'I'): c = s.m.palma_off[en]; return R, lambda p: o + R @ (c + np.asarray(p, float))          # medido desde lo que agarra
        if ob: return R, lambda p: o + R @ np.asarray(p, float)
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    def resolver(s, p, t=0.0):
        P = s.P; r0 = E_.RAIZ_P; s.W, s.pos, s.S = {None: np.eye(3), r0: np.eye(3)}, {None: np.zeros(3), r0: np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S; I_ = np.eye(3)
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); cb = np.asarray(p['cab'], float); s._pon('Cuello', giro(*(cb*.35))); s._pon('Cabeza', giro(*(cb*.65)), p['cabp']); b = p['respira']
        s._pon('Panza', I_); s._pon('Torso', I_); S['Panza'] = np.array([1 + .012*b, 1 + .008*b, 1 + .022*b]); S['Torso'] = np.array([1 + .016*b, 1 + .012*b, 1 + .030*b]); s._pon('Peto', I_); s._pon('Manto', I_)
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=-6*p['lengua'] + 7*p['lengua']*math.sin(t*p['ritmo']['lengua']))); s._ojos(p, t); s._piernas(p)
        for i, l in enumerate('DI'): g = 1 if l == 'D' else -1; o = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(o['ceja'], g*rad(an)), o['alt']*dy)
        s._pon('Casco', I_); al = p['alitas']; al = (al, al) if np.isscalar(al[0]) else al
        for i, l in enumerate('DI'): q = s.m.alita[l]; g = q['s']; s._pon('Alita' + l, eje_giro(q['e'], g*rad(al[i][0]))); s._pon('AlitaB' + l, eje_giro(q['e'], -g*rad(al[i][1])))
        for n in ('Cola', 'Bolsa', 'Rollo', 'Jiron', 'Tira0', 'Tira1', 'Tira2', 'Tira3', 'Tira4', 'Tira5'): s._pon(n, I_)
        W['Cola'] = W['Cadera'] @ giro(x=-p['colaa'][0]); S['Cola'] = np.array([1 + p['colaa'][1], 1, 1])
        A = p['alas']; A = (A, A) if isinstance(A, dict) else A
        for i, l in enumerate('DI'): s._ala(l, A[i])
        for k_, n in (('lanza', 'Lanza'), ('escudo', 'Escudo'), ('tinta', 'Tinta')):
            if p[k_] is not None and not any(q['en'] in 'DI' for _, q in _lista(p[k_])): s._objeto(n, p[k_])
        for i, l in enumerate('DI'): s._brazo(p, l, p['puno'][i]); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        for k_, n in (('lanza', 'Lanza'), ('escudo', 'Escudo'), ('tinta', 'Tinta')):
            if p[k_] is not None and n not in W: s._objeto(n, p[k_])
        Rb = W['Pecho'].T @ W['BrazoI']; s._pon('Hombrera', mezcla_giro(I_, Rb @ s.br0.T if hasattr(s, 'br0') else I_, .30))
        for n in ('LuzPeto', 'LuzCasco'): s._pon(n, I_); S[n] = np.ones(3)*max(.002, p['luz'])
        s._pon('LuzLanza', I_); S['LuzLanza'] = np.array([1, 1, 1])*(1.0 if p['luzl'] > .02 else .002)*(1 if p['luzl'] >= 1 or p['luzl'] <= .02 else 1)
        return s

    def _objeto(s, n, L): x, R, e = s._lugar(L); s.W[n], s.pos[n], s.S[n] = R, x, np.ones(3)*max(.002, e); s.ant[n] = (R, x)

    # ---- alas
    def _ala(s, l, a):
        g = 1 if l == 'D' else -1; W, pos, P = s.W, s.pos, s.P; k = a['abre']; ku = lim(k, 0, 1); f0, f1 = E_.PLEGADA, E_.ABIERTA; R = W['Pecho'] @ ry(rad(g*(BP + (BA - BP)*ku + a['barre']))) @ rx(rad(a['incl'] + 5*(1 - ku))) @ rz(rad(g*a['alza'])); s.alaR = getattr(s, 'alaR', {}); s.alaR[l] = R
        an = {h: f0[h] + (f1[h] - f0[h])*k for h in 'ham'}; ex = dict(h=0.0, a=a['codo'], m=a['codo'] + a['muneca']); pa = 'Pecho'
        for h in 'ham': n = f'Ala{l}{h}'; W[n] = R @ rz(rad(g*(an[h] + ex[h] - f1[h]))); pos[n] = pos[pa] + W[pa] @ (P[n] - P[pa]); pa = n
        nn = R @ -Z_
        for full, l_, h, fr, aa, ap, pi, tipo, i, L in s.m.rem:
            if l_ != l: continue
            b = f'Ala{l}{h}'; an_ = ap + ((f1[h] if tipo != 'T' else -90) + (aa - (f1[h] if tipo != 'T' else -90))*a['fan'] - ap)*k + ex[h]*(1.0 if tipo != 'T' else .3); c = a['comba']*{'T': .1, 'S': .3 + .05*i, 'P': .6 + .07*i}[tipo]
            d = R @ V(g*math.cos(rad(an_)), math.sin(rad(an_)), 0); W[full] = eje_giro(uni(cruz(d, nn)), rad(c)) @ R @ rz(rad(g*(an_ - aa))); pos[full] = pos[b] + W[b] @ (P[full] - P[b]) + nn*pi*(1 - ku) + d*{'T': .02, 'S': .11, 'P': .23}[tipo]*(1 - ku)**2          # plegadas resbalan hacia abajo: la capa llega a las canillas

    # ---- brazos: la mano va al objeto y lo agarra
    def _meta(s, q, l, H):
        g = 1 if l == 'D' else -1; of = s.m.palma_off[l]
        if 'toma' not in q: Rw, f = s._en(q['en']); R = None if q['g'] is None else Rw @ mat(q['g']); return f(q['p']), R, giro(*q['gl'])
        Ro, f = s._en({'Lanza': 'lanza', 'Escudo': 'escudo'}.get(q['toma'], q['toma'])); c = f((q['x'], q['h'], -.036) if q['toma'] == 'Escudo' else (0, q['h'], 0)); e = Ro @ Y_*(-1 if q['inv'] else 1)
        d = c - H; d = d - e*np.dot(d, e); d = uni(d) if np.linalg.norm(d) > .03 else uni(s.W['Pecho'] @ Z_ - e*np.dot(s.W['Pecho'] @ Z_, e)); d = eje_giro(e, rad(q['yaw'])) @ d; R = np.column_stack([cruz(e, d), e, d]); return c - R @ of, R, np.eye(3)
    def _brazo(s, p, l, cierra):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Wp = W['Pecho']; Hr = pos['Pecho'] + Wp @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float)); Q = _lista(p['manos'][l]); T, c = np.zeros(3), np.zeros(3); Rs = []
        for w, q in Q: x, R, gl = s._meta(q, l, Hr); T = T + x*w; c = c + np.asarray(q['codo'], float)*w; Rs.append((w, R, gl))
        v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2); fal = np.linalg.norm(T - Hr) - (la + lb)*.94; H = Hr + uni(T - Hr)*lim(fal*.7, 0, .055)
        E, F = s._dos(H, T, la, lb, Wp @ np.array([g*c[0], c[1], c[2]]), 1.20); s.falta[l] = float(np.linalg.norm(T - F))
        W['Brazo' + l] = s._orienta(v1, Z_, E - H, Wp @ V(-g*.25, .35, 1)); pos['Brazo' + l] = H; Rb = s._orienta(v2, Y_, F - E, Wp @ V(-g*.15, 1, .35)); W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for w, Ri, gl in Rs: Ri = (Rb if Ri is None else Ri) @ gl; ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F; k = lim(cierra, -.4, 1.2); s._pon('Dedos' + l, giro(y=-g*62*k)); s._pon('Puntas' + l, giro(y=-g*78*k)); u = p['pulgar'][0 if l == 'D' else 1]; s._pon('Pulgar' + l, giro(y=-g*(26*k*(1 - u) - 14*u), x=16*k*(1 - u) - 58*u)); s.S['Pulgar' + l] = np.ones(3)*(1 + .75*u)


CHAIN = {}
class Cuerda:
    """Una cadena de piezas (trenza, paño, cinta, cola de ardilla): cada punto busca su lugar, cae con su peso, no se estira y no entra al cuerpo."""
    def __init__(s, e, piezas, fin, hz=0.0, ze=.25, peso=1.0, aire=.8, frente=Z_, sigue=.0):
        s.e, s.n = e, piezas; P = e.P; Q = [P[n] for n in piezas] + [np.asarray(fin, float)]; s.v = [Q[i + 1] - Q[i] for i in range(len(piezas))]; s.L = [float(np.linalg.norm(v)) for v in s.v]; s.hz, s.ze, s.peso, s.aire, s.f, s.sigue = hz, ze, peso, aire, frente, sigue; s.x = None
    def reinicia(s): s.x = None
    def paso(s, x0, me, F, vi, dt, ny, choca=(), k=1.0, suelo=.02, freno=1.4):
        """x0: de dónde nace; me: puntos que busca (o None); F: hacia dónde mira la cara de adelante, en el mundo."""
        N = len(s.L); e = s.e
        if s.x is None or np.linalg.norm(s.x0 - x0) > .6:
            s.x = [q.copy() for q in me] if me is not None else [x0 - Y_*sum(s.L[:i + 1]) for i in range(N)]; s.u = [np.zeros(3) for _ in range(N)]; s.x0 = x0.copy(); s.m0 = [q.copy() for q in s.x]
        me_ = me if me is not None else s.x; h = dt/ny; ux = (x0 - s.x0)/dt; um = [(a - b)/dt for a, b in zip(me_, s.m0)] if me is not None else None; om = TAU*s.hz*math.sqrt(max(k, 0))
        for j in range(ny):
            a = s.x0 + ux*h*(j + 1)
            for i in range(N):
                q, u = s.x[i], s.u[i]; f = V(0, -9.0, 0)*s.peso + (vi - u)*s.aire - (u - ux*(.55 - .1*i if s.sigue else 0))*freno*.5
                if me is not None and om > 0: b = s.m0[i] + um[i]*h*(j + 1); f = f + (b - q)*om*om + (um[i] - u)*2*s.ze*om
                u = u + f*h; q2 = q + u*h
                for c, r in choca:
                    d = q2 - c; L = float(np.linalg.norm(d))
                    if L < r: q2 = c + d*(r/max(L, 1e-6))
                q2 = a + uni(q2 - a)*s.L[i]
                if q2[1] < suelo: q2[1] = suelo
                s.u[i] = (q2 - q)/h*.998; s.x[i] = q2; a = q2
        s.x0 = x0.copy(); s.m0 = [q.copy() for q in me_]; a = x0; pa = None
        for i, n in enumerate(s.n): d = s.x[i] - a; R = Brunilda._orienta(s.v[i], s.f, d, F); e.W[n] = R; e.pos[n] = a.copy(); a = s.x[i]


class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso
    #         pieza         Hz   freno tope aire peso
    COLG = [('Cola', 3.6, .26, 16, .8, .05), ('Bolsa', 2.5, .16, 24, .1, .8), ('Rollo', 4.4, .30, 6, 0, .1), ('Jiron', 2.6, .18, 40, 1.4, .7), ('AlitaD', 5.6, .20, 10, .5, 0), ('AlitaI', 5.9, .20, 10, .5, 0)] + [(f'Tira{i}', 3.0 + .12*i, .20, 34, .5, .8) for i in range(6)]
    COLG2 = [('AlitaBD', 5.0, .16, 13, .8, 0), ('AlitaBI', 5.3, .16, 13, .8, 0)]
    TR = {1: [V(s*.176, 1.030, .100) for s in (1,)] + [V(.166, .950, .176), V(.152, .862, .216), V(.140, .775, .214), V(.134, .690, .192)]}
    def __init__(s, a):
        s.a = a; m = a.m; s.g = s._grupo(s.COLG); s.g2 = s._grupo(s.COLG2); s.gp = s._grupo([(r[0], {'T': 6.4, 'S': 6.0, 'P': 5.2 - .10*r[8]}[r[7]], .34, 15 if r[7] == 'P' else 9, 1.1, 0) for r in m.rem], punta=True)
        s.tr = {l: Cuerda(a, [f'Tr{l}{i}' for i in range(5)], m.trenza[l]['X'][5], hz=1.5, ze=.35, peso=.55, aire=.5, sigue=1.0) for l in 'DI'}; p0 = a.P['Falda0']; s.fa = Cuerda(a, ['Falda0', 'Falda1', 'Falda2'], p0 - Y_*.268, hz=1.7, ze=.30, peso=.6, aire=.9, sigue=1.0)
        s.ci = {n: Cuerda(a, [n + '0', n + '1'], a.P[n + '1'] - Y_*L, hz=0, peso=.75, aire=2.4) for n, L in (('CintaA', .105), ('CintaB', .085))}; X = m.ch_cola; s.cc = Cuerda(a, ['ChCola0', 'ChCola1', 'ChCola2'], X[3] + V(0, .05, .02), hz=3.6, ze=.22, peso=.10, aire=1.0, frente=X_); s.cc0 = [np.asarray(q) for q in X[1:3]] + [X[3] + V(0, .05, .02)]
        s.reinicia()
    def _grupo(s, G, punta=False):
        m, P = s.a.m, s.a.P; L = []
        for n, hz, ze, tope, aire, peso in G: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 90 if punta else 65)].mean(0), hz, ze, tope, aire, peso))
        n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); return dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), .012), q=None)
    def reinicia(s):
        s.a.ant = {}; s.g['q'] = s.g2['q'] = s.gp['q'] = None; s.x1 = {}
        for c in list(s.tr.values()) + [s.fa, s.cc] + list(s.ci.values()): c.reinicia()

    def _punta(s, n, x, hz, ze, tope, dt, ny):
        """Resorte de un punto en el mundo: devuelve cuánto se separa de donde debería estar."""
        q = s.x1.get(n)
        if q is None or np.linalg.norm(q[2] - x) > .45: q = s.x1[n] = [x.copy(), np.zeros(3), x.copy()]
        a, v, x0 = q; om = TAU*hz; ut = (x - x0)/dt
        for i in range(ny): h = dt/ny; xi = x0 + (x - x0)*(i + 1)/ny; v = v + ((xi - a)*om*om + (ut - v)*2*ze*om)*h; a = a + v*h
        d = a - x; L = float(np.linalg.norm(d))
        if L > tope: d = d*tope/L; a = x + d; v = ut + (v - ut)*.6
        s.x1[n] = [a, v, x.copy()]; return d

    def _chisme(s, p, t, dt, ny, vi):
        e = s.a; W, pos, S, P = e.W, e.pos, e.S, e.P; q = dict(CH0); q.update(p['chisme']); casa = lugar('hombrera', tuple(P['Chisme'])); L = q['lugar'] or casa
        if q['w'] < 1 and q['lugar'] is not None: L = [(1 - q['w'], casa)] + [(q['w']*w, l) for w, l in _lista(q['lugar'])]
        x, R, es = e._lugar(L); suelto = sum(w for w, l in _lista(L) if l['en'] == 'mundo'); e.ch_libre = suelto
        if suelto < .5: R = mezcla_giro(R, ry(math.atan2(R[0, 2], R[2, 2])), .55)          # se equilibra: no se ladea tanto como el hombro
        R = R @ giro(*q['giro']); x = x + V(0, q['salta'], 0); k = q['aplasta']
        if suelto < .5: d = s._punta('ch', x, 3.6, .24, .050, dt, ny); x = x + V(0, max(0.0, d[1]*.8), 0); dl = R.T @ d; k = k*(1 + lim(d[1]*2.4, -.12, .12)); R = R @ giro(x=-dl[2]*170, z=dl[0]*170)
        W['Chisme'], pos['Chisme'], S['Chisme'] = R, x, np.array([k**-.5, k, k**-.5])*q['tam']*es; e.ant['Chisme'] = (R, x); I_ = np.eye(3); e._pon('ChCab', giro(*q['cab'])); e._pon('ChCasco', I_)
        for i, (l, g) in enumerate((('D', 1), ('I', -1))): a, b = q['brazos'][i]; e._pon('ChBr' + l, giro(x=-a, z=g*b)); e._pon('ChPie' + l, giro(x=-q['pies'][i]))
        e._pon('ChLupa', I_); S['ChLupa'] = np.ones(3)*max(.002, q['lupa'])
        for nm, o in (('ChAbre', 'abre'), ('ChCierra', 'cierra'), ('ChRisa', 'risa')): e._pon(nm, I_); S[nm] = np.ones(3)*(1.0 if q['ojos'] == o else .002)
        e._pon('ChBoca', I_); S['ChBoca'] = np.array([.75 + .25*q['boca'], max(.1, q['boca']), 1.0]) if q['boca'] > .05 else np.ones(3)*.002
        Rc = R @ giro(x=-q['cola'][0], z=q['cola'][1]); b = x + R @ ((P['ChCola0'] - P['Chisme'])*S['Chisme']); s.cc.paso(b, [b + Rc @ ((c - P['ChCola0'])*S['Chisme']) for c in s.cc0], Rc @ X_, vi*.4, dt, ny, freno=.6)
        for i in range(3): S[f'ChCola{i}'] = np.ones(3)*q['tam']*es

    def _perg(s, p, t):
        e = s.a; q = p['perg']
        if q is None: return
        x, R, es = e._lugar(q['lugar']); e.W['Perg'], e.pos['Perg'], e.S['Perg'] = R, x, np.ones(3)*max(.002, es); la = uni(R @ X_); d = uni(q.get('cae', -Y_) if not callable(q.get('cae')) else q['cae'](0)); pi = np.asarray(q.get('piso', (0, 0, 1)), float); n = q['largo']; a = x.copy(); on = q.get('onda', 0.0); rol = q.get('rollo', 1.0); e.perg_fin = a
        for i in range(E_.PN):
            nm = f'PergH{i}'; k = lim(n - i)
            if k <= .01: e.W[nm], e.pos[nm], e.S[nm] = np.eye(3), a.copy(), np.ones(3)*.002; continue
            dd = d(i) if callable(d) else d; dd = uni(dd + R @ Z_*on*math.sin(t*5 - i*.9)); y1 = a[1] + dd[1]*E_.PH
            if y1 < .012 or a[1] < .02: pl = uni(pi - la*np.dot(pi, la)); h = max(-.98, min(0.0, (.012 - a[1])/E_.PH)); dd = uni(pl*math.sqrt(1 - h*h) + V(0, h, 0) + V(0, .35*abs(on)*math.sin(t*5 - i), 0))
            l2 = uni(la - dd*np.dot(la, dd)); M = np.column_stack([l2, -dd, cruz(l2, -dd)]); e.W[nm] = M; e.pos[nm] = a.copy(); e.S[nm] = np.array([es, k*es, es]); a = a + dd*E_.PH*k*es
        e.perg_fin = a

    def paso(s, p, t, dt):
        e = s.a
        if not hasattr(e, 'br0'): e.br0 = np.eye(3)
        e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.asarray(p['viento'], float); ny = max(1, int(round(dt/s.DT))); h = dt/ny; I_ = np.eye(3); Wp, o = W['Pecho'], pos['Pecho']; f = lambda n, q: pos[n] + W[n] @ (np.asarray(q, float) - P[n])
        A = f('Pecho', (0, .86, .18)); d = Wp.T @ s._punta('pecho', A, 4.8, .26, .014, dt, ny); S['Torso'] = S['Torso']*np.array([1, 1 + d[1]*.9, 1 - d[1]*.7])
        for G in (s.g, s.gp):
            Wq = np.array([W[pad[k]] for k in G['n']]); x = np.array([pos[k] for k in G['n']]); R = np.array([W[pad[k]].T @ W[k] for k in G['n']])
            for _ in range(ny): Wn = s._paso(G, Wq, x, R, vi*(.35 if G is s.gp else .6), h)
            for k, q in zip(G['n'], Wn): W[k] = q
        for l in 'DI': al = p['alitas']; al = (al, al) if np.isscalar(al[0]) else al; q = e.m.alita[l]; e._pon('AlitaB' + l, eje_giro(q['e'], -q['s']*rad(al['DI'.index(l)][1])))
        G = s.g2; Wq = np.array([W[pad[k]] for k in G['n']]); x = np.array([pos[k] for k in G['n']]); R = np.array([W[pad[k]].T @ W[k] for k in G['n']])
        for _ in range(ny): Wn = s._paso(G, Wq, x, R, vi*.6, h)
        for k, q in zip(G['n'], Wn): W[k] = q
        # las trenzas caen sobre el pecho
        ch = [(f('Pecho', c), r) for c, r in (((0, .885, .015), .222), ((0, .790, .010), .204), ((0, .700, .000), .190), ((.215, .935, .0), .104), ((-.215, .935, .0), .118))]
        for l, g in (('D', 1), ('I', -1)):
            b = pos['Cabeza'] + W['Cabeza'] @ (P[f'Tr{l}0'] - P['Cabeza']); T = p['trz']; T = T[0 if l == 'D' else 1] if T is not None and isinstance(T[0], (tuple, list)) and not np.isscalar(T[0][0]) else T; me = [f('Pecho', V(c[0]*g, c[1], c[2])) for c in s.TR[1]]; k = 1.0
            if T is not None: dr, fu = T; dr = Wp @ uni(np.asarray(dr, float)) if np.ndim(dr) == 1 else Wp @ uni(np.asarray(dr[l], float)); Ls = np.cumsum(s.tr[l].L); mt = [b + dr*q for q in Ls]; me = [a*(1 - fu) + c*fu for a, c in zip(me, mt)]; k = 1 + 34*fu
            s.tr[l].paso(b, me, Wp @ Z_, vi*.8, dt, ny, ch if T is None or T[1] < .5 else (), k)
        # el paño de adelante choca con los muslos
        b = pos['Falda0'] = pos['Cadera'] + W['Cadera'] @ (P['Falda0'] - P['Cadera']); mu = [(pos[a + l]*(1 - u) + pos[c + l]*u, r) for l in 'DI' for a, c in (('Muslo', 'Pantorrilla'),) for u, r in ((.35, .108), (.65, .100), (1.0, .082))]; me = [b + W['Cadera'] @ V(0, -y, .004) for y in (.092, .184, .268)]; s.fa.paso(b, me, W['Cadera'] @ Z_, vi, dt, ny, mu)
        for n, c in s.ci.items(): b = pos['Lanza'] + W['Lanza'] @ (P[n + '0'] - P['Lanza']); c.paso(b, None, W['Lanza'] @ Z_, vi + V(0, 0, 0), dt, ny, freno=2.2)
        # el cuerno, en el cinturón o donde se diga
        if p['cuerno'] is None:
            x = f('Cadera', (-.196, .580, .060)); d = s._punta('cuerno', x, 2.2, .14, .07, dt, ny); dl = W['Cadera'].T @ d; W['Cuerno'] = W['Cadera'] @ giro(x=28 + dl[2]*230, y=172, z=-dl[0]*230); pos['Cuerno'] = x - W['Cuerno'] @ V(0, .02, 0); S['Cuerno'] = np.ones(3)
        else: x, R, es = e._lugar(p['cuerno']); W['Cuerno'], pos['Cuerno'], S['Cuerno'] = R, x, np.ones(3)*es
        for n in ('ManoD', 'ManoI', 'Lanza', 'Escudo', 'Cabeza', 'Cuerpo', 'Cuerno', 'Pecho', 'Hombrera'): e.ant[n] = (W[n], pos[n])
        s._chisme(p, t, dt, ny, vi); s._perg(p, t); return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; Rc, c = W['Cuerpo'], pos['Cuerpo']; q = pos['Chisme']; f = e.ch_libre; pos['Chisme'] = q*f + (c + Rc @ (e.sq*(Rc.T @ (q - c))))*(1 - f)
        for n in e.m.orden:
            if n in e.fx or n == E_.RAIZ_P or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        if p['perg'] is None:
            for n in ['Perg'] + [f'PergH{i}' for i in range(E_.PN)]: o[n] = dict(s=np.ones(3)*.002)
        o['LuzNombre'] = dict(s=np.ones(3)*max(.002, (p['perg'] or {}).get('brilla', .002)))
        if p['tinta'] is None: o['Tinta'] = dict(s=np.ones(3)*.002)
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o


def blandos(m): return [f'Tr{l}{i}' for l in 'DI' for i in range(5)] + ['Falda0', 'Falda1', 'Falda2', 'CintaA0', 'CintaA1', 'CintaB0', 'CintaB1', 'ChCola0', 'ChCola1', 'ChCola2', 'Cuerno', 'Chisme', 'Torso'] + [r[0] for r in m.rem]

def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Una acción arranca con los resortes tal como los deja el reposo del que sale (f.previo) y llega al que sigue (f.vuelve) sin salto."""
    try: import valkiria_efectos as FX; RAP = FX.RAPIDOS
    except ImportError: RAP = ('Fx~',)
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
                for n in list(res.g['n']) + list(res.g2['n']) + blandos(m):
                    A, B = out[-1 - j][n], oF[n]; q = dict(A, r=mezcla_giro(A['r'], B['r'], w), t=np.asarray(A['t'])*(1 - w) + np.asarray(B['t'])*w)
                    if 's' in A and 's' in B: q['s'] = np.asarray(A['s'])*(1 - w) + np.asarray(B['s'])*w
                    out[-1 - j][n] = q
        if fin is not None:          # los efectos se apagan antes de que termine el clip
            for n in res.a.fx:
                if oF is not None and np.max(oF[n].get('s', 1)) > .01: continue
                for j in range(5): out[-1 - j][n] = dict(out[-1 - j][n], s=np.maximum(.002, np.asarray(out[-1 - j][n].get('s', 1.0))*j/5))
    rap = [n for n in res.a.fx if n.startswith(RAP)]; actor._sin_viajes(out, [n for n in res.a.fx if n not in rap], bucle=bucle); actor._sin_viajes(out, rap, bucle=bucle, salto=1.4); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
