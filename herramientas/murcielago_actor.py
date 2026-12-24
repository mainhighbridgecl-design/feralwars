"""Motor de actuación del Murciélago dramático: el de la ardilla (actor.py) con alas que son capa, espada, copa y una araña que lo acompaña.

Lo que cambia respecto de actor.py:
    alas = {'D': ala(...), 'I': ala(...)}   abre 0 = capa que cae hasta el ruedo, 1 = ala desplegada · cierra 0 = abierta adelante, 1 = envuelto ·
                                            vuelo = cuánto vuela el ruedo · grande = estirón al volar · fan = abre el abanico · atras = la echa atrás ·
                                            hem = a qué altura termina la capa. Cada nudo de la grilla es un resorte: la tela se atrasa y flamea sola.
    cuello                                  el cuello alto se eriza (0 a 1; negativo = se cae)
    espada, copa = lugar(...)               dónde está cada cosa; la mano va detrás con toma('Espada', 'D', h, yaw)
    lleno (jugo)  frutilla  reloj           cuánto queda en la copa y si trae la frutilla
    arana = dict(lugar=None | lugar(...), hilo=largo, techo=None | altura, mira, inclina, giro, ladea, salta, patas, violin, arco, cartel, num, brazos)
    ataja = None | dict(techo=...)          el hilo que lo sostiene del cuello cuando se desmaya
    se_ve (0 a 1)                           para deshacerse en murciélagos y volver
Lo demás (ojos, párpados, cejas, pies, hornear) es igual que en actor.py.
"""
import math
import numpy as np
from prismas import *
try: from prismas import cruz          # la rápida; las prismas.py que no la traen usan la de numpy
except ImportError: from numpy import cross as cruz
import actor
from actor import (seno, campana, lim, sube, pulso, ks, pie, mano, lugar, palma, cadena, mat, TAU, X_, Y_, Z_, _lista, polvo, estrella, vuela, cae, mezcla_giro, lleva)
from murcielago import meta_ala, ejes_ala, ala, NC, NF, ALA0
rad = math.radians

BASE = dict(raiz=(0, 0, 0), girar=(0, 0, 0), eje=(0, .42, 0), aplasta=1.0, cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(0, 0, 0), cab=(0, 0, 0), cabp=(0, 0, 0), respira=.3, hombros=((0, 0, 0), (0, 0, 0)), pies=dict(D=pie(), I=pie()), manos=None, mira=(0, 0), parp=(.18, .18), ceno=(0, 0), bajo=(0, 0),
            feliz=(0, 0), abre=1.0, pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), boca=0.0, lengua=0.0, orejas=((0, 0), (0, 0)), cuello=0.0, alas=dict(D=ala(), I=ala()), espada=None, copa=None, lleno=1.0, frutilla=1.0, arana={}, ataja=None, se_ve=1.0, viento=(0, 0, 0), firme=1.0, ritmo=dict(lengua=9.0, mareo=7.5), fx={}, final=None)
ARA0 = dict(lugar=None, w=1.0, hilo=1.0, techo=None, mira=(0, 0), inclina=0.0, giro=0.0, ladea=0.0, salta=0.0, patas=0.0, violin=0.0, arco=0.0, cartel=0.0, num=None, brazos=((0, 0), (0, 0)), tam=1.0)
ENV = lugar('cadera', (0, 0, 0), (0, 0, 0))          # la espada envainada (se corrige en Conde.__init__)
def con(b=None, **k):
    p = dict(BASE if b is None else b)
    for a in k: assert a in BASE, a
    if b is not None:
        for q in ('manos', 'alas', 'pies', 'arana'):
            if q in k and isinstance(b.get(q), dict) and isinstance(k[q], dict): k = dict(k, **{q: {**b[q], **k[q]}})
    p.update(k); return p
OFF = {}
def toma(obj, l, h=0.0, yaw=0.0, codo=(1, -.55, -.75), lad=0.0):
    """La mano que agarra el mango de algo a la altura h, dándole la vuelta con yaw (grados)."""
    return dict(p=None, en=obj, h=h, yaw=yaw, lad=lad, g=None, gl=(0, 0, 0), codo=codo, toma=l)


class Conde(actor.Actor):
    def __init__(s, m, alto=1.12):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}; s.ang, s.alto = dict(m.angulo), alto; P = s.P; s.fx = [n for n in m.orden if n.startswith('Fx')]; s.ant = {}
        s.bola = {l: V(g*.056, 0, .058) for l, g in (('D', 1), ('I', -1))}; s.taco = {l: V(g*.056, 0, -.034) for l, g in (('D', 1), ('I', -1))}; s.palma = {l: P['Mano' + l] + m.palma_off[l] for l in 'DI'}
        s.nudos = {l: [[f'Ala{l}{c}_{r}' for r in range(NF)] for c in range(NC)] for l in 'DI'}; s.F0 = {l: m.ala[l]['E'] for l in 'DI'}
        s.env = lugar('Cadera', tuple(P['Vaina'] - m.vaina_d*.036), lleva(Y_, m.vaina_d))          # envainada: la hoja baja por la vaina
        s.rig = [n for n in m.orden if n.startswith(('Membrana', 'Forro', 'Varilla', 'Hilo', 'Ataja')) and n not in ('AtajaA', 'AtajaB')]

    # ---- espacios
    def _en(s, en):
        W, pos, P = s.W, s.pos, s.P
        if en == 'mundo': return np.eye(3), lambda p: np.asarray(p, float)
        if en in ('Espada', 'Copa'):
            R, o = W[en], pos[en]; return R, lambda p: o + R @ np.asarray(p, float)          # medido desde su mango
        n = dict(pecho='Pecho', cabeza='Cabeza', cadera='Cadera', cuerpo='Cuerpo', D='ManoD', I='ManoI').get(en, en); q = P[n]
        if n in W and n in pos: R, o = W[n], pos[n]
        else: R, o = s.ant.get(n) or (W['Pecho'], pos['Pecho'] + W['Pecho'] @ (q - P['Pecho']))
        if en in 'DI': c = s.palma[en]; return R, lambda p: o + R @ (c - q + np.asarray(p, float))
        return R, lambda p: o + R @ (np.asarray(p, float) - q)

    def resolver(s, p, t=0.0):
        P = s.P; s.W, s.pos, s.S = {None: np.eye(3), 'Conde': np.eye(3)}, {None: np.zeros(3), 'Conde': np.zeros(3)}, {}; W, pos, S = s.W, s.pos, s.S
        R = mat(p['girar']); ej = np.asarray(p['eje'], float); W['Cuerpo'] = R; pos['Cuerpo'] = np.asarray(p['raiz'], float) + ej - R @ ej; k = p['aplasta']; s.sq = np.array([k**-.5, k, k**-.5]); S['Cuerpo'] = s.sq
        s._pon('Cadera', giro(*p['cadg']), p['cad']); s._pon('Pecho', giro(*p['pecho'])); s._pon('Cabeza', giro(*p['cab']), p['cabp']); b = p['respira']
        s._pon('Panza', np.eye(3)); s._pon('Torso', np.eye(3)); S['Panza'] = np.array([1 + .016*b, 1 + .008*b, 1 + .024*b]); S['Torso'] = np.array([1 + .028*b, 1 + .014*b, 1 + .050*b])
        s._pon('Mandibula', giro(x=p['boca'])); s._pon('Lengua', giro(x=6*math.sin(t*p['ritmo']['lengua']))); S['Lengua'] = np.ones(3)*max(.002, p['lengua'])
        s._ojos(p, t); s._piernas(p); s._pon('Vaina', np.eye(3))
        for i, l in enumerate('DI'):
            g = 1 if l == 'D' else -1; a, o = p['orejas'][i]; s._pon('Oreja' + l, giro(x=-a, z=-g*o)); q = s.m.ojo[l]; dy, an = p['cejas'][i]; s._pon('Ceja' + l, eje_giro(q['ceja'], g*rad(an)), q['alt']*dy)
            c = p['cuello']; s._pon('Cuello' + l, giro(x=-9*c, y=-g*7*c, z=-g*13*c)); S['Cuello' + l] = np.array([1 + .06*c, 1 + .16*c, 1 + .06*c])
        for n in ('Chorrera', 'Reloj', 'Coleta'): s._pon(n, np.eye(3))
        # ---- las cosas mandan y las manos van detrás
        for o, d in (('Espada', s.env), ('Copa', None)):
            L = p[o.lower()]; L = d if L is None else L
            if L is None: L = lugar('Cadera', (.10, .30, -.06), (170, 0, 0))
            q, Rq, e = s._lugar(L); W[o], pos[o], S[o] = Rq, q, np.ones(3)*max(.002, e)
        s._pon('Jugo', np.eye(3)); S['Jugo'] = np.ones(3)*max(.002, p['lleno']); s._pon('Frutilla', np.eye(3)); S['Frutilla'] = np.ones(3)*max(.002, p['frutilla'])
        for l in 'DI': s._brazo(p, l); s.ant['Mano' + l] = (W['Mano' + l], pos['Mano' + l])
        return s

    @staticmethod
    def _orienta(d0, b0, d1, b1):
        def M(d, b): d = uni(d); b = uni(b - d*np.dot(b, d)); return np.column_stack([d, b, cruz(d, b)])
        return M(d1, b1) @ M(d0, b0).T

    def _brazo(s, p, l):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; Q = []
        for w, q in _lista(p['manos'][l]):          # una mano que agarra algo se convierte en un lugar del espacio de esa cosa
            if q.get('toma'): Rh = ry(rad(q['yaw'])) @ rz(rad(q['lad'])); q = dict(q, p=V(0, q['h'], 0) - Rh @ s.m.palma_off[l], g=Rh)
            Q.append((w, q))
        T, c = np.zeros(3), np.zeros(3)
        for w, q in Q: T = T + s._en(q['en'])[1](q['p'])*w; c = c + np.asarray(q['codo'], float)*w
        Hr = pos['Pecho'] + W['Pecho'] @ (P['Brazo' + l] - P['Pecho'] + np.asarray(p['hombros'][0 if l == 'D' else 1], float))
        v1, v2 = P['Antebrazo' + l] - P['Brazo' + l], P['Mano' + l] - P['Antebrazo' + l]; la, lb = np.linalg.norm(v1), np.linalg.norm(v2); fal = np.linalg.norm(T - Hr) - (la + lb)*.94; H = Hr + uni(T - Hr)*lim(fal*.6, 0, .040)
        E, F = s._dos(H, T, la, lb, W['Pecho'] @ np.array([g*c[0], c[1], c[2]]), 1.34); Wp = W['Pecho']
        W['Brazo' + l] = s._orienta(v1, -Z_, E - H, Wp @ V(g*.2, .1, -1)); pos['Brazo' + l] = H; Rb = s._orienta(v2, Y_, F - E, Wp @ V(0, .8, -.6)); W['Antebrazo' + l] = Rb; pos['Antebrazo' + l] = E; R, ac = None, 0.0
        for w, q in Q: Ri = (Rb if q['g'] is None else s._en(q['en'])[0] @ mat(q['g'])) @ giro(*q['gl']); ac += w; R = Ri if R is None else mezcla_giro(R, Ri, w/ac)
        W['Mano' + l] = R; pos['Mano' + l] = F

    # ---- alas
    def meta(s, p, l):
        P, W, pos = s.P, s.W, s.pos; g = 1 if l == 'D' else -1; fp = lambda q: pos['Pecho'] + W['Pecho'] @ (np.asarray(q, float) - P['Pecho']); Rc = W['Cuerpo'] @ giro(*(np.asarray(p['cadg'], float)*np.array([.35, 1, .35]))); oc = pos['Cadera']; fc = lambda q: oc + Rc @ (np.asarray(q, float) - P['Cadera'])
        return meta_ala(g, pos['Brazo' + l], pos['Antebrazo' + l], pos['Mano' + l], fp, fc, p['alas'][l])
    def pon_ala(s, l, Q, otra=None):
        g = 1 if l == 'D' else -1; E = ejes_ala(Q, g, otra); R = np.einsum('crij,crkj->crik', E, s.F0[l])
        for c in range(NC):
            for r in range(NF): n = s.nudos[l][c][r]; s.W[n] = R[c, r]; s.pos[n] = Q[c, r]

    # ---- la araña
    def arana(s, p, t, col):
        W, pos, S = s.W, s.pos, s.S; q = dict(ARA0); q.update(p['arana']); Ro = W['OrejaI']; g = pos['OrejaI'] + Ro @ (s.m.gancho - s.P['OrejaI']); fz = W['Cabeza'] @ Z_; yaw = math.atan2(fz[0], fz[2]) if math.hypot(fz[0], fz[2]) > .2 else 0.0; Rb = ry(yaw*.8)
        x = col; gan = g
        if q['lugar'] is not None:
            y, Rl, e = s._lugar(q['lugar']); w = q['w']; x = col*(1 - w) + y*w; Rb = mezcla_giro(Rb, Rl, w)
            if q['techo'] is not None and q['techo'] != 'sin': gan = g*(1 - w) + V(y[0], q['techo'], y[2])*w
        W['Arana'] = Rb @ giro(q['inclina'], q['giro'], q['ladea']); pos['Arana'] = x + V(0, q['salta'], 0); S['Arana'] = np.ones(3)*q['tam']; W['Gancho'], pos['Gancho'] = np.eye(3), (gan if q['techo'] != 'sin' or q['lugar'] is None else pos['Arana'] + V(0, .031, 0)); s._pon('AranaCab', giro(-q['mira'][1], q['mira'][0], 0))
        for i in range(4):
            for l, gg in (('D', 1), ('I', -1)):
                k = s.m.pata[f'{l}{i}']; ej = uni(cruz(k['d'], Y_)); f = q['patas'] + i*.27 + (.5 if l == 'I' else 0); an = 7*math.sin(TAU*f) if i else 0.0; ya = 9*math.cos(TAU*f) if i else 0.0
                if i == 0: a, b = q['brazos'][0 if l == 'D' else 1]; an, ya = a, gg*b
                s._pon(f'Pata{l}{i}', eje_giro(Y_, rad(ya)) @ eje_giro(ej, rad(an)))
        v = lim(q['violin']); s._pon('Violin', np.eye(3)); S['Violin'] = np.ones(3)*max(.002, v); ar = s.m.violin['s']*(.030*math.sin(TAU*q['arco'])); s._pon('Arco', eje_giro(s.m.violin['n'], rad(6*math.sin(TAU*q['arco']*.5))), ar); S['Arco'] = np.ones(3)*max(.002, v)
        c = lim(q['cartel'], 0, 2.6); s._pon('Cartel', giro(x=(1 - min(1, c))*70, z=9)); S['Cartel'] = np.ones(3)*max(.002, c)
        for n in s.m.numeros: s._pon(n, np.eye(3)); S[n] = np.ones(3)*(1.0 if q['num'] is not None and n == f"Num{q['num']}" else .002)


class Resortes:
    DT = 1/240; _paso = actor.Resortes._paso; _uno = actor.Resortes._uno
    #          pieza      Hz   freno tope aire peso
    COLG = [('Chorrera', 5.0, .24, 26, .8, .3), ('Reloj', 2.7, .16, 60, .4, 1.6), ('OrejaD', 6.4, .30, 15, .5, 0), ('OrejaI', 6.0, .30, 15, .5, 0), ('Coleta', 2.6, .20, 62, .8, 1.5)]
    def __init__(s, a):
        s.a = a; m, P = a.m, a.P; L = []
        for n, hz, ze, tope, aire, peso in s.COLG: q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(q, axis=1); L.append((n, q[d > np.percentile(d, 65)].mean(0), hz, ze, tope, aire, peso))
        n, v, hz, ze, tope, aire, peso = zip(*L); v = np.array(v, float); om = TAU*np.array(hz, float); s.g = dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(tope), aire=np.array(aire, float), peso=np.array(peso, float), r=np.full(len(n), -9.))
        u = np.linspace(0, 1, NF)[None, :, None]; s.hz_c = 9.5 - 6.7*u; s.hz_a = 11 - 5.0*u; s.u = u; s.meta = None; s.reinicia()
    def reinicia(s): s.a.ant = {}; s.g['q'] = None; s.r1 = {}; s.q = {}; s.v = {}; s.x0 = {}; s.ar = None

    def _tela(s, l, p, X, dt, ny, vi):
        """Los nudos del ala persiguen su lugar: firmes junto al brazo y flojos en el ruedo; no bajan del piso ni entran al cuerpo."""
        e = s.a; ab = p['alas'][l]['abre']; h = dt/ny; om = TAU*(s.hz_c*(1 - ab) + s.hz_a*ab)*p['firme']; ze = .42*(1 - ab) + .50*ab; q = s.q.get(l)
        if q is None: q = X.copy(); s.v[l] = np.zeros_like(X); s.x0[l] = X.copy()
        ut = (X - s.x0[l])/dt; s.x0[l] = X.copy(); v = s.v[l]; ai = (.6 + 2.0*s.u)*s.u; Rc, oc = e.W['Cadera'], e.pos['Cadera']; g = 1 if l == 'D' else -1
        for _ in range(ny):
            v = v + ((X - q)*om*om + (ut*(1 - .55*s.u) - v)*2*ze*om + (vi - v*.35)*ai + V(0, -5.0, 0)*(1 - min(1.0, p['firme']))*s.u)*h; q = q + v*h; q[:, 0] = X[:, 0]
            y = q[..., 1] < .012
            if y.any(): q[..., 1] = np.where(y, .012, q[..., 1]); v[y] *= np.array([.75, 0, .75])
            if ab < .8:          # fuera del cuerpo
                z = (q - oc) @ Rc; r = np.sqrt((z[..., 0]/.125)**2 + (z[..., 2]/.118)**2); en = (r < 1) & (z[..., 1] > -.26) & (z[..., 1] < .24)
                if en.any(): en[:, 0] = False; z[en, 0] /= np.maximum(.15, r[en]); z[en, 2] /= np.maximum(.15, r[en]); q[en] = (oc + z @ Rc.T)[en]
        s.v[l] = v; s.q[l] = q; Q = q
        if s.meta is not None: Q = q*(1 - s.meta[0]) + s.meta[1][l]*s.meta[0]
        if l == 'I' and 'D' in s.sal: m_ = (Q[0] + s.sal['D'][0])/2; Q = Q.copy(); Q[0] = m_; s.sal['D'][0] = m_          # las dos mitades van cosidas en la espalda
        s.sal[l] = Q.copy()

    def paso(s, p, t, dt):
        e = s.a; e.resolver(p, t); P, pad, W, pos, S = e.P, e.padre, e.W, e.pos, e.S; vi = np.asarray(p['viento'], float); vi = V(0, 0, -float(vi)) if vi.ndim == 0 else vi; ny = max(1, int(round(dt/s.DT))); h = dt/ny
        y = s._uno('panza', float(pos['Cadera'][1]), 4.4, .28, .20, -.018, .018, dt, ny); S['Panza'] = S['Panza']*np.array([1 - y*3, 1 + y*3, 1 - y*3])
        g = s.g; base = {k: W[k].copy() for k in g['n']}; Wp = np.array([W[pad[k]] for k in g['n']]); x = np.array([pos[k] for k in g['n']]); R = np.array([W[pad[k]].T @ base[k] for k in g['n']])
        for _ in range(ny): Wn = s._paso(g, Wp, x, R, vi*.5, h)
        for k, q in zip(g['n'], Wn): W[k] = q
        s.sal = {}
        for l in 'DI': s._tela(l, p, e.meta(p, l), dt, ny, vi)
        e.pon_ala('D', s.sal['D'], s.sal['I'][1]); e.pon_ala('I', s.sal['I'], s.sal['D'][1])
        # la araña cuelga de la oreja: un péndulo con hilo
        q = dict(ARA0); q.update(p['arana']); gan = pos['OrejaI'] + W['OrejaI'] @ (e.m.gancho - P['OrejaI']); L = float(np.linalg.norm(e.m.arana0))*q['hilo']; d0 = uni(e.m.arana0); X = gan + d0*L
        if s.ar is None: s.ar = [X.copy(), np.zeros(3)]
        for _ in range(ny):
            a, v = s.ar; om = TAU*1.75; v = v + ((X - a)*om*om - v*2*.13*om + (vi*.6 - v)*.3)*h; a = a + v*h; r = a - gan; n = max(1e-6, np.linalg.norm(r)); r = r/n
            if r[1] > -.30: r = uni(V(r[0], -.30, r[2])); 
            a = gan + r*L; v = v - r*np.dot(v, r); s.ar = [a, v]
        e.arana(p, t, s.ar[0])
        at = p['ataja']; f = lambda q_: pos['Pecho'] + W['Pecho'] @ (q_ - P['Pecho'])
        W['AtajaA'] = W['AtajaB'] = np.eye(3); pos['AtajaA'] = f(P['AtajaA']) if not at or 'en' not in at else (pos['PieD'] + pos['PieI'])/2; k = 1.0 if at else .002; S['AtajaA'] = S['AtajaB'] = np.ones(3)*k; pos['AtajaB'] = pos['AtajaA'] + (V(at.get('x', 0), at['techo'], at.get('z', 0)) if at else V(0, .002, 0))
        for n in e.rig: W[n], pos[n] = np.eye(3), P[n].copy()
        for n in ('Mano' + 'D', 'ManoI', 'Espada', 'Copa', 'Arana', 'OrejaI', 'Cabeza'): e.ant[n] = (W[n], pos[n])
        return s._salida(p, t)

    def _salida(s, p, t):
        e = s.a; P, W, pos, S = e.P, e.W, e.pos, e.S; o = {}; ig = np.ones(3); inv = 1/e.sq
        for n in e.m.orden:
            if n in e.fx or n == 'Conde' or n not in W: continue
            pa = e.padre[n]; tt = W[pa].T @ (pos[n] - pos[pa]); 
            if pa == 'Cuerpo' and n.startswith(('Arana', 'Gancho', 'AtajaA', 'AtajaB')): tt = tt*inv if n != 'AtajaA' else tt          # lo que cuelga del techo no se aplasta con él
            o[n] = dict(r=W[pa].T @ W[n], t=tt - (P[n] - P[pa]))
            if n in S: o[n]['s'] = S[n]
        v = p['se_ve']
        if v < 1: o['Cuerpo']['s'] = np.asarray(o['Cuerpo']['s'])*max(.002, v); c = np.asarray(p['raiz'], float) + V(0, .55, 0); o['Cuerpo']['t'] = np.asarray(o['Cuerpo']['t'])*v + c*(1 - v)
        for n in e.fx: o[n] = dict(s=.002)
        F = p['fx']; F = F(e) if callable(F) else F
        for n, v in F.items(): q = np.asarray(v.get('p', (0, -1, 0)), float); o[n] = dict(t=q - P[n], r=mat(v.get('g', (0, 0, 0))), s=np.maximum(.002, np.asarray(v.get('s', 1.0), float)*np.ones(3)))
        if p.get('final'): p['final'](e, o)
        return o


def hornear(m, res, nombre, T, f, fps=30, sub=4):
    """Una acción arranca con los resortes tal como los deja el reposo del que sale (f.previo) y llega al que sigue (f.vuelve) sin salto."""
    k = max(2, int(round(T*fps))); dt = T/k/sub; res.reinicia(); res.meta = None; out = []; bucle = nombre.endswith('_loop'); cop = lambda: {l: res.q[l].copy() for l in 'DI'}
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
            return o, cop()
        pre, fin = getattr(f, 'previo', None), getattr(f, 'vuelve', None); oF, QF = reposo(*fin) if fin and fin != pre else (None, None)
        if pre: o, q = reposo(*pre); oF, QF = (o, q) if fin == pre else (oF, QF)
        else: o = [res.paso(f(0.0), 0.0, dt) for i in range(int(1.0/dt))][-1]
        out = [o]
        for i in range(k*sub):
            u = (i + 1)/(k*sub)*T; a = lim((u - T + .24)/.24); res.meta = (a*a*(3 - 2*a), QF) if QF is not None and a > 0 else None; o = res.paso(f(u), u, dt)
            if (i + 1) % sub == 0: out.append(o)
        res.meta = None
        if oF is not None:          # lo que cuelga llega a donde lo espera el reposo
            for j in range(7):
                w = 1 - j/7
                for n in list(res.g['n']) + ['Arana', 'Gancho']: A, B = out[-1 - j][n], oF[n]; out[-1 - j][n] = dict(A, r=mezcla_giro(A['r'], B['r'], w), t=np.asarray(A['t'])*(1 - w) + np.asarray(B['t'])*w)
    if not bucle and fin is not None:          # los efectos se apagan antes de que termine el clip
        for n in res.a.fx:
            if oF is not None and np.max(oF[n].get('s', 1)) > .01: continue
            for j in range(5): out[-1 - j][n] = dict(out[-1 - j][n], s=np.maximum(.002, np.asarray(out[-1 - j][n].get('s', 1.0))*j/5))
    actor._sin_viajes(out, res.a.fx, bucle=bucle); Tr = k/fps; m.clip(nombre, Tr, lambda t: out[min(k, int(round(t/Tr*k)))], fps)
