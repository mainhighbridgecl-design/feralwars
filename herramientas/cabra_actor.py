"""Motor de actuación de la Cabra montañista: el de la ardilla (actor.py) con lo que lleva una cabra de montaña.

Lo que cambia respecto de actor.py:
    cuello=(x, y, z)  estira          el cuello gira y se estira (la cabeza sube): así se asoma y embiste
    gafas                             0 = en la frente, 1 = bajadas sobre los ojos (antes del salto de cumbre)
    orejas = ((sube, atras), ...)     orejas de cabra, acostadas: suben o bajan y se van hacia atrás (además cuelgan con resorte)
    cola = dict(sube, lado)           la colita que se para
    catalejo, bandera, brujula        lugar(...) o mezcla de lugares; None = en su sitio (bolsillo, mochila, mosquetón)
    tela                              cuánto flamea la banderita (grados)
    pika = dict(asoma, mira, ladea, susto, saluda, duerme, salta)   la compañera de cordada en la mochila
Lo demás (ojos, párpados, cejas, pies, manos, resortes, hornear) es igual que en actor.py.
"""
import math
import numpy as np
from prismas import *
import actor
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, hornear, polvo, estrella, vuela, cae, mezcla_giro, lleva)

BASE = dict(actor.BASE); BASE.update(cuello=(0, 0, 0), estira=0.0, gafas=0.0, cola=dict(), catalejo=None, bandera=None, brujula=None, tela=0.0, pika=dict(), moch=0.0)
for k in ('bellota', 'honda', 'tiro', 'cach', 'esponja', 'colaf', 'gorro', 'gorrog', 'gorros', 'casco', 'gusano', 'bicho', 'carita'): BASE.pop(k, None)
PIKA0 = dict(asoma=1.0, mira=(0, 0), ladea=0.0, susto=0.0, saluda=0.0, duerme=0.0, salta=0.0)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE or a in ('choque', 'final'), a
    p.update(k); return p


class Cabra(actor.Actor):
    def __init__(s, m, angulo=None, alto=1.10):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang = angulo or dict(m.angulo); s.alto = alto; P = s.P
        s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.bola = {l: m.pies[l]['bola'] for l in 'DI'}; s.taco = {l: m.pies[l]['taco'] for l in 'DI'}
        s.palma = {l: m.mano[l]['c'].copy() for l in 'DI'}
        s.sitio = dict(Catalejo=lugar('Mochila', tuple(P['Catalejo'])), Bandera=lugar('Mochila', tuple(P['Bandera'])), Brujula=None)

    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S = {None: np.eye(3), 'Cabra': np.eye(3)}, {None: np.zeros(3), 'Cabra': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); e = p['estira']
        s._pon('Cuello', giro(*p['cuello']), (0, e*.45, e*.10)); s._pon('Cabeza', giro(*p['cab']), np.asarray(p['cabp'], float) + V(0, e*.55, e*.05)); b = p['respira']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); S['Panza'] = np.array([1 + .022*b, 1 + .010*b, 1 + .034*b]); S['Torso'] = np.array([1 + .026*b, 1 + .014*b, 1 + .040*b])
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=8*math.sin(t*p['ritmo']['lengua']))); S['Lengua'] = np.ones(3)*max(.002, p['lengua']); s._pon('Perilla', np.eye(3))
        s._ojos(p, t); s._piernas(p)
        s._pon('Mochila', np.eye(3), (0, .012*p['moch'], 0)); s.ant['Mochila'] = (W['Mochila'], pos['Mochila'])
        for l in 'DI': s._brazo(p, l); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        for n, k_ in (('Catalejo', 'catalejo'), ('Bandera', 'bandera')):
            L = p[k_] if p[k_] is not None else s.sitio[n]; q, Rq, e_ = s._lugar(L); W[n], pos[n] = Rq, q; S[n] = np.ones(3)*max(.002, e_)
        s._pon('Tela', giro(y=p['tela']))
        c = dict(sube=0.0, lado=0.0); c.update(p['cola']); s._pon('Cola', giro(x=-c['sube'], y=c['lado']))
        s._pon('Gafas', giro(x=s.m.gafas['baja']*p['gafas']))
        s._pon('Brujula', np.eye(3)); s._pon('BufandaA', np.eye(3)); s._pon('BufandaB', np.eye(3))
        s._pika(p, t)
        for i, l in enumerate('DI'):
            g_ = 1 if l == 'D' else -1; a, o = p['orejas'][i]; s._pon('Oreja' + l, giro(y=g_*o, z=g_*a))
            q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g_*math.radians(an)), q['alt']*dy)
        return s

    def _pika(s, p, t):
        c = dict(PIKA0); c.update(p['pika']); W, S = s.W, s.S; mx, my = c['mira']; a = c['asoma']
        s._pon('Pika', giro(x=-my + 18*c['duerme'], y=mx, z=c['ladea']), (0, -.085*(1 - a) + .030*c['salta'] + .010*c['susto'], 0)); S['Pika'] = np.ones(3)*max(.002, (1 + .12*c['susto'])*lim(a*3))
        w = c['saluda']; s._pon('PikaMano', giro(z=-(70 + 25*math.sin(t*16))*w, x=-20*w)); s._pon('PikaCierra', np.eye(3)); S['PikaCierra'] = np.ones(3)*max(.002, c['duerme'])


class Resortes(actor.Resortes):
    """Lo que cuelga y rebota: las puntas de la bufanda, la brújula, la perilla y las orejas; la mochila y la panza saltan."""
    def __init__(s, a, lista):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso, r in lista:
            q = np.concatenate([f_[0] for f_ in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso, r))
        n, v, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float)
        s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)); s.reinicia()

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        y = s._uno('panza', float(pos['Cadera'][1]), 4.0, .26, .34, -.030, .030, dt, ny); S['Panza'] = S['Panza']*np.array([1 - y*3.0, 1 + y*3.2, 1 - y*3.0]); pos['Panza'] = pos['Panza'] + np.array([0, y*.5, 0])
        y = s._uno('moch', float(pos['Pecho'][1]), 4.6, .24, .30, -.018, .018, dt, ny); pos['Mochila'] = pos['Mochila'] + np.array([0, y, 0])
        g = s.g; base = {k: W[k].copy() for k in g['n']}; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ base[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        if p['brujula'] is not None: q, Rq, e_ = e._lugar(p['brujula']); W['Brujula'], pos['Brujula'] = Rq, q          # en la mano: manda el clip
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; Rc, c = W['Cuerpo'], pos['Cuerpo']; o = {}
        for n in ('Catalejo', 'Bandera'):          # lo que va suelto pero en el cuerpo se aplasta con él
            L = p['catalejo' if n == 'Catalejo' else 'bandera'] or e.sitio[n]; B = _lista(L); en_c = sum(w for w, l in B if l['en'] != 'mundo')/max(1e-6, sum(w for w, l in B)); q = pos[n]; q2 = c + Rc @ (e.sq*(Rc.T @ (q - c))); pos[n] = q*(1 - en_c) + q2*en_c
        for n in e.m.orden:
            if n in e.fx or n == 'Cabra' or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items():
            q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o
