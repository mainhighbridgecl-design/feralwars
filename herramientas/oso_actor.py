"""Motor de actuación del Oso forzudo: el de la ardilla (actor.py) con la montaña que carga, dedos que se cierran, panza que bambolea,
delantal de tela y a Gramo, el lemming entrenador.

Lo que cambia respecto de actor.py:
    puno=(D, I)                 0 = mano abierta, 1 = puño
    rodillas                    cuánto abre las rodillas (0,35 parado; 1 o más en cuclillas de sumo)
    montana                     1 = en la espalda, 0 = no la trae (se achica en su lugar) · monte = lugar(...) para llevarla a otro lado
    nube                        vueltas que va dando la nubecita alrededor del pico
    panza                       infla la panza (0,1 = un 10 % más)
    brilla                      0 a 1: la pintura de la cara se enciende
    gramo = dict(lugar, giro, brazos=((lado, frente), ...), pies=(D, I), cab, salta, aplasta, ojos='abre'|'cierra'|'risa', boca, paleta, tam)
    piedra = None | lugar(...)  la piedrita que Gramo trata de levantar
Lo demás (ojos, párpados, cejas, pies, manos) es igual que en actor.py. La panza, las orejas, los papelitos, el pino, la vincha y el delantal se
mueven solos con resortes.
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
import actor
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, polvo, estrella, vuela, cae, mezcla_giro, lleva)
rad = math.radians

BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .60, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)), pies=dict(D=pie(), I=pie()), rodillas=.35, manos=None, puno=(.25, .25), mira=(0, 0), parp=(.10, .10),
            ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), boca=0.0, lengua=0.0, orejas=((0, 0), (0, 0)), montana=1.0, monte=None, nube=0.0, pino=0.0, panza=0.0, brilla=0.0, gramo={}, piedra=None, viento=(0, 0, 0), ritmo=dict(lengua=9.0, mareo=7.5), fx={}, final=None)
GRA0 = dict(lugar=None, giro=(0, 0, 0), brazos=((0, 0), (0, 0)), pies=(0, 0), cab=(0, 0, 0), salta=0.0, aplasta=1.0, ojos='abre', boca=0.0, paleta=1.0, tam=1.0, w=1.0)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    if b is not None:
        for q in ('manos', 'pies', 'gramo'):
            if q in k and isinstance(b.get(q), dict) and isinstance(k[q], dict): k = dict(k, **{q: {**b[q], **k[q]}})
    p.update(k); return p


class Tonelada(actor.Actor):
    def __init__(s, m, alto=1.08):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(m.angulo), alto; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.bola = {l: m.pies[l]['bola'] for l in 'DI'}; s.taco = {l: m.pies[l]['taco'] for l in 'DI'}; s.palma = {l: s.P['Mano' + l] + m.palma_off[l] for l in 'DI'}; s.sueltas = ('Montana', 'Gramo', 'GPiedra')

    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        n = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', D='ManoD', I='ManoI').get(en, en); q = P[n]
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho']))
        if en in 'DI': c = s.palma[en]; return R, lambda p: o + R @ (c - q + np.asarray(p, float))          # medido desde el centro de la palma
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    def resolver(s, p, t=0.0):
        P = s.P; r0 = 'Tonelada'; s.W, s.pos, s.S = {None: np.eye(3), r0: np.eye(3)}, {None: np.zeros(3), r0: np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S; s.libre = {}
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']; f = p['panza']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); S['Panza'] = np.array([1 + .022*b + f, 1 + .012*b + .5*f, 1 + .040*b + 1.2*f]); S['Torso'] = np.array([1 + .020*b + .3*f, 1 + .010*b, 1 + .034*b + .3*f])
        for n in ('Faja', 'Soga', 'Tirantes', 'Mono'): s._pon(n, np.eye(3))
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=6*math.sin(t*p['ritmo']['lengua']))); S['Lengua'] = np.ones(3)*max(.002, p['lengua'])
        s._pon('Pintura', np.eye(3)); s._pon('PinturaLuz', np.eye(3)); S['PinturaLuz'] = np.ones(3)*(max(.002, .97 + .03*p['brilla']) if p['brilla'] > .02 else .002)
        s._ojos(p, t); s._piernas(p)
        for i, l in enumerate('DI'): g = 1 if l == 'D' else -1; a, o = p['orejas'][i]; s._pon('Oreja' + l, giro(x=-a, z=-g*o)); q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g*rad(an)), q['alt']*dy)
        # ---- la montaña: en la espalda, o donde diga el clip
        W['Montana'], pos['Montana'] = W['Pecho'].copy(), pos['Pecho'] + W['Pecho'] @ (P['Montana'] - P['Pecho']); e = p['montana']; s.libre['Montana'] = 0.0
        if p['monte'] is not None: q, Rq, e = s._lugar(p['monte']); W['Montana'], pos['Montana'] = Rq, q; s.libre['Montana'] = sum(w for w, l in _lista(p['monte']) if l['en'] == 'mundo')
        S['Montana'] = np.ones(3)*max(.002, e); S['Tirantes'] = np.ones(3)*max(.002, p['montana'] if p['monte'] is None else .002)
        s._pon('Pino', giro(z=p['pino'])); a = TAU*p['nube']; c = s.m.nube_eje; d = P['Nube'] - c; s._pon('Nube', np.eye(3), ry(a) @ d - d + V(0, .018*math.sin(a*2), 0))
        for i, l in enumerate('DI'): s._brazo(p, l, p['puno'][i]); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        return s

    def _piernas(s, p):
        P, W, pos = s.P, s.W, s.pos; ro = p['rodillas']
        for l, g in (('D', 1), ('I', -1)):
            q = p['pies'][l]; ta = q['talon']; piv = s.bola[l] if ta >= 0 else s.taco[l]; Rp = giro(ta, q['giro'], q['ladeo']); a = piv + np.array([q['x'], q['y'], q['z']]) + Rp @ (P['Pie' + l] - piv)
            if q['en'] == 'mundo': Rf, T = Rp, a
            else: Rw, f = s._en(q['en']); Rf, T = Rw @ Rp, f(a)
            H = pos['Cadera'] + W['Cadera'] @ (P['Muslo' + l] - P['Cadera']); v1, v2 = P['Pantorrilla' + l] - P['Muslo' + l], P['Pie' + l] - P['Pantorrilla' + l]; lat = W['Cadera'] @ X_
            E, F = s._dos(H, T, np.linalg.norm(v1), np.linalg.norm(v2), Rf @ np.array([0, .15, .5]) + W['Cadera'] @ np.array([g*ro*1.2, .1, .8]), 1.22)
            W['Muslo' + l] = s._marco(E - H, lat) @ s._marco(v1, X_).T; pos['Muslo' + l] = H; W['Pantorrilla' + l] = s._marco(F - E, lat) @ s._marco(v2, X_).T; pos['Pantorrilla' + l] = E; W['Pie' + l] = Rf; pos['Pie' + l] = F

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        def M(d, b): d = uni(d); b = uni(b - d*np.dot(b, d)); return np.column_stack([d, b, cruz(d, b)])
        return M(d1, b1) @ M(d0, b0).T

    def _brazo(s, p, l, puno):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = _lista(p['manos'][l]); T, c = np.zeros(3), np.zeros(3)
        for w, q in Q: T = T + s._en(q['en'])[1](q['p'])*w; c = c + np.asarray(q['codo'], float)*w
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float)); v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2)
        fal = np.linalg.norm(T - Hr) - (la + lb)*.92; H = Hr + uni(T - Hr)*lim(fal*.7, 0, .075); Wp = W['Pecho']          # el hombro acompaña a la mano que va lejos
        E, F = s._dos(H, T, la, lb, Wp @ np.array([g*c[0], c[1], c[2]]), 1.18); s.falta = getattr(s, 'falta', {}); s.falta[l] = float(np.linalg.norm(T - F))
        W['Brazo' + l] = s._orienta(v1, -Z_, E - H, Wp @ V(g*.2, .1, -1)); pos['Brazo' + l] = H; Rb = s._orienta(v2, Y_, F - E, Wp @ V(0, .8, -.6)); W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for w, q in Q: Ri = (Rb if q['g'] is None else s._en(q['en'])[0] @ mat(q['g'])) @ giro(*q['gl']); ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F
        s._pon('Dedos' + l, giro(y=-g*78*puno)); s._pon('Puntas' + l, giro(y=-g*92*puno)); s._pon('Pulgar' + l, giro(x=34*puno, y=-g*46*puno, z=g*22*puno))

    def gramo(s, p, t):
        W, pos, S, P = s.W, s.pos, s.S, s.P; q = dict(GRA0); q.update(p['gramo']); casa = lugar('Mono', tuple(P['Gramo'])); L = q['lugar'] or casa
        if q['w'] < 1 and q['lugar'] is not None: L = [(1 - q['w'], casa)] + [(q['w']*w, l) for w, l in _lista(q['lugar'])]
        x, R, e = s._lugar(L); s.libre['Gramo'] = sum(w for w, l in _lista(L) if l['en'] == 'mundo'); up = lim(R[1, 1]*1.0) if q['lugar'] is None else 0.0
        W['Gramo'] = R @ giro(*q['giro']); pos['Gramo'] = x + W['Gramo'] @ V(0, q['salta'], 0); k = q['aplasta']; S['Gramo'] = np.array([k**-.5, k, k**-.5])*q['tam']
        s._pon('GCab', giro(*q['cab']))
        for i, (l, g) in enumerate((('D', 1), ('I', -1))): a, b = q['brazos'][i]; s._pon('GBrazo' + l, rz(rad(g*a)) @ rx(rad(-b))); s._pon('GPie' + l, giro(x=q['pies'][i]))
        for n, v in (('GAbre', q['ojos'] == 'abre'), ('GCierra', q['ojos'] == 'cierra'), ('GRisa', q['ojos'] == 'risa')): s._pon(n, np.eye(3)); S[n] = np.ones(3)*(1.0 if v else .002)
        s._pon('GBoca', np.eye(3)); S['GBoca'] = np.array([.75 + .25*q['boca'], q['boca'], 1])*1.0 if q['boca'] > .05 else np.ones(3)*.002; s._pon('GPaleta', np.eye(3)); S['GPaleta'] = np.ones(3)*max(.002, q['paleta']); s._pon('GVincha', np.eye(3))
        if p['piedra'] is not None: x, R, e = s._lugar(p['piedra']); W['GPiedra'], pos['GPiedra'], S['GPiedra'] = R, x, np.ones(3)*max(.002, e); s.libre['GPiedra'] = sum(w for w, l in _lista(p['piedra']) if l['en'] == 'mundo')
        else: W['GPiedra'], pos['GPiedra'], S['GPiedra'] = np.eye(3), pos['Gramo'] + V(0, .03, 0), np.ones(3)*.002; s.libre['GPiedra'] = s.libre['Gramo']


DEL = ['Del0', 'Del1', 'Del2', 'Del3']
class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso
    #          pieza      Hz   freno tope aire peso
    COLG = [('OrejaD', 6.4, .30, 14, .3, 0), ('OrejaI', 6.0, .30, 14, .3, 0), ('Mono', 5.6, .34, 9, .2, 0)] + [(f'Papel{i}', 2.9 + .22*i, .15, 48, 1.4, .8) for i in range(4)]
    def __init__(s, a):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso in s.COLG: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso))
        n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), -9.))
        s.vd = [P[DEL[i + 1]] - P[DEL[i]] for i in range(3)] + [V(0, -.105, .010)]; s.reinicia()
    def reinicia(s): s.a.ant = {}; s.g['q'] = None; s.d = None; s.b = None; s.x1 = {}

    def _punta(s, n, x, hz, ze, tope, dt, ny, peso=0.0):
        """Resorte de un punto en el mundo: devuelve cuánto se separa de donde debería estar."""
        q = s.x1.get(n)
        if q is None or np.linalg.norm(q[2] - x) > .6: q = s.x1[n] = [x.copy(), np.zeros(3), x.copy()]
        a, v, x0 = q; om = TAU*hz; ut = (x - x0)/dt
        for i in range(ny): h = dt/ny; xi = x0 + (x - x0)*(i + 1)/ny; v = v + ((xi - a)*om*om + (ut - v)*2*ze*om)*h; a = a + v*h
        d = a - x; L = float(np.linalg.norm(d))
        if L > tope: d = d*tope/L; a = x + d; v = ut + (v - ut)*.6
        s.x1[n] = [a, v, x.copy()]; return d

    def _delantal(s, p, dt, ny, vi):
        """Cuatro eslabones que cuelgan: buscan la vertical y la forma del cuerpo a la vez, y no atraviesan piernas, panza ni piso."""
        e = s.a; W, pos, P = e.W, e.pos, e.P; Rc = W['Cadera']; x0 = pos['Cadera'] + Rc @ (P['Del0'] - P['Cadera']); h = dt/ny; L = [float(np.linalg.norm(v)) for v in s.vd]
        ca = [(pos['Muslo' + l], pos['Pantorrilla' + l], .172) for l in 'DI'] + [(pos['Pantorrilla' + l], pos['Pie' + l], .135) for l in 'DI']; fr = uni(Rc @ V(0, -.1, 1)); kc = (.80, .55, .42, .36); an = [Rc @ v for v in s.vd]
        T = [x0]; [T.append(T[-1] + uni(an[i]*kc[i]/L[i] + V(0, -1, 0)*(1 - kc[i]) + 1e-6*fr)*L[i]) for i in range(4)]
        if s.d is None: s.d = [np.array(x) for x in T[1:]]; s.dv = [np.zeros(3)]*4; s.d0 = x0.copy()
        ut = (x0 - s.d0)/dt; s.d0 = x0.copy()
        for _ in range(ny):
            pr = x0
            for i in range(4):
                q, v = s.d[i], s.dv[i]; ob = pr + uni(an[i]*kc[i]/L[i] + V(0, -1, 0)*(1 - kc[i]) + 1e-6*fr)*L[i]; om = TAU*(4.6 - .75*i); v = v + ((ob - q)*om*om - (v - ut*.55)*2*.20*om + (vi - v*.25)*(.5 + .4*i))*h; q2 = q + v*h
                for A, B, r in ca:
                    ab = B - A; u = lim(float(np.dot(q2 - A, ab)/max(1e-9, np.dot(ab, ab)))); c = A + ab*u; w = q2 - c; dw = float(np.linalg.norm(w))
                    if dw < r: q2 = q2 + fr*max(0.0, (math.sqrt(max(0.0, r*r - dw*dw + float(np.dot(w, fr))**2)) - float(np.dot(w, fr))))*.6
                q2 = pr + uni(q2 - pr)*L[i]
                roza = q2[1] < .022
                if q2[1] < .020: q2 = V(q2[0], .020, q2[2]); ho = V(q2[0] - pr[0], 0, q2[2] - pr[2]); y = q2[1] - pr[1]; r_ = math.sqrt(max(0, L[i]**2 - y*y)); q2 = pr + V(0, y, 0) + uni(ho if np.linalg.norm(ho) > 1e-5 else V(fr[0], 0, fr[2]))*r_
                s.dv[i] = (q2 - q)/h*(.90 if roza else .985);          # en el piso se arrastra: si no, la punta patina de un lado a otro
                s.d[i] = q2; pr = q2
        pr = x0; lat = Rc @ X_
        for i, n in enumerate(DEL):
            d = s.d[i] - pr; W[n] = e._orienta(s.vd[i], X_, d, lat if abs(np.dot(uni(d), lat)) < .95 else Rc @ Z_); pos[n] = pr; pr = s.d[i]
        W['Delantal'], pos['Delantal'] = np.eye(3), P['Delantal'].copy()

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.asarray(p['viento'], float); vi = V(0, 0, -float(vi)) if vi.ndim == 0 else vi; ny = max(1, int(round(dt/s.DT))); h = dt/ny
        # ---- la panza: una bolsa que se atrasa, sube, baja y se va a los lados
        A = pos['Cadera'] + W['Cadera'] @ (V(0, .64, .14) - P['Cadera']); d = W['Cadera'].T @ s._punta('panza', A, 3.3, .17, .052, dt, ny); pos['Panza'] = pos['Panza'] + W['Cadera'] @ (d*V(.55, .55, .40)); W['Panza'] = W['Panza'] @ giro(x=-d[1]*110, y=d[0]*90, z=-d[0]*120); S['Panza'] = S['Panza']*np.array([1 - d[1]*1.3 + d[2]*.6, 1 + d[1]*1.9, 1 - d[1]*1.1 + d[2]*.9])
        A = pos['Pecho'] + W['Pecho'] @ (V(0, .93, .20) - P['Pecho']); d = W['Pecho'].T @ s._punta('pecho', A, 4.4, .24, .022, dt, ny); pos['Torso'] = pos['Torso'] + W['Pecho'] @ (d*.4); S['Torso'] = S['Torso']*np.array([1, 1 + d[1]*1.4, 1 - d[1]*.8])
        g = s.g; base = {k: W[k].copy() if k in W else W[pad[k]].copy() for k in g['n']}
        for k in g['n']:
            if k not in pos: e._pon(k, np.eye(3))
        Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ W[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi*.5, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        s._delantal(p, dt, ny, vi)
        # ---- el pino se cimbra con la montaña y la vincha flamea
        c = pos['Montana'] + W['Montana'] @ (P['Pino'] - P['Montana']); d = W['Montana'].T @ s._punta('pino', c + W['Montana'] @ V(0, .32, 0), 2.6, .12, .16, dt, ny); W['Pino'] = W['Montana'] @ giro(x=d[2]*160, z=-d[0]*160 + p['pino'])
        e.gramo(p, t); c = pos['GVincha'] + W['GVincha'] @ V(0, -.02, -.08); d = W['GVincha'].T @ (s._punta('vincha', c, 3.4, .16, .060, dt, ny) + vi*.012); W['GVincha'] = W['GVincha'] @ giro(x=d[1]*-520, y=-d[0]*520)
        for n in ('ManoD', 'ManoI', 'Cabeza', 'Montana', 'Gramo', 'Mono'): e.ant[n] = (W[n], pos[n])
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; Rc, c = W['Cuerpo'], pos['Cuerpo']
        for n in e.sueltas: q = pos[n]; f = e.libre.get(n, 0.0); pos[n] = q*f + (c + Rc @ (e.sq*(Rc.T @ (q - c))))*(1 - f)          # lo que va encima se aplasta con el cuerpo
        for n in e.m.orden:
            if n in e.fx or n == 'Tonelada' or n not in W: continue
            pa = e.padre[n]
            if pa in e.sueltas and n in ('Pino', 'Nube', 'GCab', 'GBrazoD', 'GBrazoI', 'GPieD', 'GPieI'): tt = P[n] - P[pa] if n != 'Nube' else W[pa].T @ (pos[n] - s._mont0(e, p))
            else: tt = W[pa].T @ (pos[n] - pos[pa])
            o[n] = dict(r=W[pa].T @ W[n], t=tt - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o
    @staticmethod
    def _mont0(e, p):
        """Dónde estaba la montaña antes de aplastarla con el cuerpo (la nubecita se midió ahí)."""
        return e._mz


def _mont_guarda(f):
    def g(s, p, t): s.a._mz = s.a.pos['Montana'].copy(); return f(s, p, t)
    return g
Resortes._salida = _mont_guarda(Resortes._salida)
BLANDOS = DEL + ['Panza', 'Torso', 'Pino', 'GVincha', 'Gramo']


RAPIDOS = ('FxRoca', 'FxManoN', 'FxZarpa', 'FxBola', 'FxCristal', 'FxLosa', 'FxBolon', 'FxAbanico')          # efectos que de verdad corren: no son un cambio de lugar
def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Una acción arranca con los resortes tal como los deja el reposo del que sale (f.previo) y llega al que sigue (f.vuelve) sin salto."""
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
            res.reinicia(); vu = 1 if TB > 2.6 else 2; kb = int(round(TB*fps))*sub*vu; [res.paso(base(0.0), 0.0, TB*vu/kb) for _ in range(90)]
            for i in range(kb): u = ((i + 1)/kb*TB*vu) % TB; o = res.paso(base(u), u, TB*vu/kb)
            return o
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF = reposo(*fin) if fin and fin != pre else None
        if pre: o = reposo(*pre); oF = o if fin == pre else oF
        else: o = [res.paso(f(0.0), 0.0, dt) for i in range(int(1.0/dt))][-1]
        out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        if oF is not None:          # lo que cuelga llega a donde lo espera el reposo
            for j in range(8):
                w = 1 - j/8; w = w*w*(3 - 2*w)
                for n in list(res.g['n']) + BLANDOS:
                    A, B = out[-1 - j][n], oF[n]; q = dict(A, r=mezcla_giro(A['r'], B['r'], w), t=np.asarray(A['t'])*(1 - w) + np.asarray(B['t'])*w)
                    if 's' in A and 's' in B: q['s'] = np.asarray(A['s'])*(1 - w) + np.asarray(B['s'])*w
                    out[-1 - j][n] = q
        if fin is not None:          # los efectos se apagan antes de que termine el clip
            for n in res.a.fx:
                if oF is not None and np.max(oF[n].get('s', 1)) > .01: continue
                for j in range(5): out[-1 - j][n] = dict(out[-1 - j][n], s=np.maximum(.002, np.asarray(out[-1 - j][n].get('s', 1.0))*j/5))
    rap = [n for n in res.a.fx if n.startswith(RAPIDOS)]; actor._sin_viajes(out, [n for n in res.a.fx if n not in rap], bucle=bucle); actor._sin_viajes(out, rap, bucle=bucle, salto=1.4); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
