"""Motor de actuación de la Gaviota chillona: el de la ardilla (actor.py) con lo que tiene un pájaro.

Lo que cambia respecto de actor.py:
    cuello=(x, y, z)  estira          el cuello gira y se estira (la cabeza sube): así grita, mira y se asoma
    buche                             la garganta se infla antes del grito (0 a 1)
    manos = {'D': mano(...), ...}     la muñeca del ala va donde se pide (como la mano de la ardilla)
    alas = {'D': (abanico, cierra, remeras[, grande]), ...}   primarias en abanico (grados), cerradas como dedos, secundarias abiertas y
                                      el ala entera más grande (estirón de dibujo animado para volar y golpear)
    cola = dict(sube, lado, abre)     la cola en abanico
    mega                              el cucurucho-megáfono: lugar(...) o mezcla de lugares (por defecto en el ala derecha)
    gorro=(x, y, z) gorrog=(x, y, z)  el barquito de papel se corre y se ladea; casco = lugar(...) si se le cae
    cang = dict(tapa, salta, gira, pinza, mira, susto)   el cangrejito: se tapa las orejeras, salta, gira, abre la pinza, mira
Lo demás (ojos, párpados, cejas, pies, resortes, hornear) es igual que en actor.py.
"""
import math
import numpy as np
from prismas import *
import actor
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, hornear, polvo, estrella, vuela, cae, mezcla_giro, lleva)

BASE = dict(actor.BASE); BASE.update(cuello=(0, 0, 0), estira=0.0, buche=0.0, alas=dict(D=(0, 0, 0), I=(0, 0, 0)), cola=dict(), mega=None, gorro=(0, 0, 0), gorrog=(0, 0, 0), casco=None, cang=dict(), copetef=1.0, pito=None)
for k in ('bellota', 'honda', 'tiro', 'orejas', 'cach', 'esponja', 'colaf', 'gorros', 'gusano', 'bandera', 'bicho', 'carita'): BASE.pop(k, None)
CANG0 = dict(tapa=0.0, salta=0.0, gira=0.0, ladea=0.0, pinza=0.0, mira=(0, 0), susto=0.0, sube=0.0)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE or a in ('choque', 'final'), a
    p.update(k); return p


class Ave(actor.Actor):
    def __init__(s, m, angulo=None, alto=1.10):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang = angulo or dict(m.angulo); s.alto = alto; P = s.P
        s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.bola = {l: V(g*.090, 0, .080) for l, g in (('D', 1), ('I', -1))}; s.taco = {l: V(g*.086, 0, -.024) for l, g in (('D', 1), ('I', -1))}
        s.palma = {l: P['Mano' + l] + m.ala[l]['df']*.020 for l in 'DI'}

    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S = {None: np.eye(3), 'Gaviota': np.eye(3)}, {None: np.zeros(3), 'Gaviota': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); e = p['estira']
        s._pon('Cuello', giro(*p['cuello']), (0, e*.45, e*.10)); s._pon('Cabeza', giro(*p['cab']), np.asarray(p['cabp'], float) + V(0, e*.55, e*.05)); b = p['respira']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); S['Panza'] = np.array([1 + .024*b, 1 + .010*b, 1 + .034*b]); S['Torso'] = np.array([1 + .030*b, 1 + .016*b, 1 + .046*b])
        bu = p['buche']; s._pon('Buche', np.eye(3), (0, 0, .010*bu)); S['Buche'] = np.array([1 + .55*bu, 1 + .30*bu, 1 + 1.10*bu])
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=8*math.sin(t*p['ritmo']['lengua']))); S['Lengua'] = np.ones(3)*max(.002, p['lengua'])
        s._ojos(p, t); s._piernas(p)
        s.B = _lista(p['mega'] if p['mega'] is not None else s.m.mega_lugar)
        for l in 'DI': s._brazo(p, l); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l]); s._dedos(p, l)
        s.bp, s.bR, s.bs = s._lugar(s.B); W['Megafono'], pos['Megafono'] = s.bR, s.bp; S['Megafono'] = np.ones(3)*max(.002, s.bs)
        c = dict(sube=0.0, lado=0.0, abre=0.0); c.update(p['cola']); s._pon('Cola', giro(x=-c['sube'], y=c['lado'])); S['Cola'] = np.array([1 + .45*c['abre'], 1, 1 - .10*c['abre']])
        g = p['gorro']; s._pon('Gorro', giro(*p['gorrog']), g)
        if p['casco'] is not None: q, Rq, e_ = s._lugar(p['casco']); W['Gorro'], pos['Gorro'] = Rq, q
        s._cangrejo(p, t)
        for n in ('Copete', 'Pito', 'Cabo', 'PuntaA', 'PuntaB'): s._pon(n, np.eye(3))
        for i, l in enumerate('DI'):
            g_ = 1 if l == 'D' else -1; q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g_*math.radians(an)), q['alt']*dy)
        return s

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        """Giro que lleva la dirección d0 a d1 y el lado b0 (perpendicular) a b1: así un ala estirada hacia el costado no se tuerce."""
        def M(d, b): d = uni(d); b = uni(b - d*np.dot(b, d)); return np.column_stack([d, b, np.cross(d, b)])
        return M(d1, b1) @ M(d0, b0).T

    def _brazo(s, p, l):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = _lista(p['manos'][l]); T, c = np.zeros(3), np.zeros(3)
        for w, q in Q: T = T + s._en(q['en'])[1](q['p'])*w; c = c + np.asarray(q['codo'], float)*w
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float))
        v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2); fal = np.linalg.norm(T - Hr) - (la + lb)*.94
        H = Hr + uni(T - Hr)*lim(fal*.6, 0, .040)
        E, F = s._dos(H, T, la, lb, W['Pecho'] @ np.array([g*c[0], c[1], c[2]])); Wp = W['Pecho']; atras = s.m.ala[l]['atras']
        W['Brazo' + l] = s._orienta(v1, -Z_, E - H, Wp @ -Z_); pos['Brazo' + l] = H
        Rb = s._orienta(v2, atras, F - E, Wp @ V(0, -.25, -1)); W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for w, q in Q: Ri = (Rb if q['g'] is None else s._en(q['en'])[0] @ mat(q['g'])) @ giro(*q['gl']); ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F

    def _dedos(s, p, l):
        a = s.m.ala[l]; g = 1 if l == 'D' else -1; ab, ci, re = p['alas'][l][:3]; s.S['Brazo' + l] = np.ones(3)*(p['alas'][l][3] if len(p['alas'][l]) > 3 else 1.0); eF = uni(np.cross(a['df'], a['afuera']))*g          # eje para cerrar hacia la palma
        for i in range(4):
            f = (i - 1.5)/1.5; s._pon(f'Dedo{l}{i}', eje_giro(a['afuera'], -g*math.radians(ab*(f + .6)*.55)) @ eje_giro(eF, math.radians(ci*(.75 + .1*i))))
        s._pon('Remeras' + l, eje_giro(a['afuera'], -g*math.radians(re)))

    def _cangrejo(s, p, t):
        c = dict(CANG0); c.update(p['cang']); W, S = s.W, s.S; m = s.m; e, f, x = m.cang['e'], m.cang['f'], m.cang['x']
        s._pon('Cangrejo', eje_giro(e, math.radians(c['gira'])) @ eje_giro(f, math.radians(c['ladea'])), e*(.06*c['salta'] + .010*c['sube']))
        for l, g in (('D', 1), ('I', -1)):
            w = c['tapa']; op = c['pinza']*(.6 + .4*math.sin(t*22 + g)) if c['pinza'] else 0.0
            s._pon('Pinza' + l, eje_giro(f, g*math.radians(-96*w + 14*op)) @ eje_giro(x, math.radians(-28*w + 10*op)))
            mx, my = c['mira']; s._pon('Ojito' + l, eje_giro(f, math.radians(-g*8*c['susto'] - mx*.5)) @ eje_giro(x, math.radians(my*.6 - 16*c['susto'])))
            S['Ojito' + l] = np.ones(3)*(1 + .35*c['susto'])
        s._pon('Orejeras', np.eye(3))


class Resortes(actor.Resortes):
    """Lo que cuelga y rebota: el copete, el pito, el cabo, la panza y el buche."""
    def __init__(s, a, lista):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso, r in lista:
            q = np.concatenate([f_[0] for f_ in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso, r))
        n, v, hz, ze, tope, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float)
        s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float)); s.reinicia()

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.array([0, 0, -float(p['viento'])]); ny = max(1, int(round(dt/s.DT))); h = dt/ny
        if p['casco'] is None: y = s._uno('casco', float(pos['Gorro'][1]), 4.6, .30, .14, 0, .06, dt, ny); pos['Gorro'] = pos['Gorro'] + W['Gorro'] @ e.m.casco['e']*y          # el gorro de papel salta un poco
        y = s._uno('panza', float(pos['Cadera'][1]), 4.0, .26, .34, -.030, .030, dt, ny); S['Panza'] = S['Panza']*np.array([1 - y*3.0, 1 + y*3.2, 1 - y*3.0]); pos['Panza'] = pos['Panza'] + np.array([0, y*.5, 0])
        y = s._uno('cang', float(pos['Cangrejo'][1]), 6.0, .22, .30, -.012, .012, dt, ny); pos['Cangrejo'] = pos['Cangrejo'] + np.array([0, y, 0])
        g = s.g; base = {k: W[k].copy() for k in g['n']}; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ base[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; Rc, c = W['Cuerpo'], pos['Cuerpo']; o = {}
        B = e.B; en_cuerpo = sum(w for w, l in B if l['en'] != 'mundo')/max(1e-6, sum(w for w, l in B)); q = pos['Megafono']; q2 = c + Rc @ (e.sq*(Rc.T @ (q - c))); pos['Megafono'] = q*(1 - en_cuerpo) + q2*en_cuerpo
        for n in e.m.orden:
            if n in e.fx or n == 'Gaviota' or n not in W: continue
            pa = e.padre[n]; o[n] = dict(r=W[pa].T @ W[n], t=W[pa].T @ (pos[n] - pos[pa]) - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items():
            q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o
