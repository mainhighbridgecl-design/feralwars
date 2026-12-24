"""Motor de vuelo: el cuerpo de un ave que pelea, con alas que se pliegan por tramos, cola en abanico, patas de tres huesos y garras.

Se resuelve junto con los rivales de marcial.py (mismo reloj, mismas claves, mismos agarres «o:»). Un ala son tres huesos (brazo, antebrazo y mano)
en un plano, y las plumas giran sobre su hueso como en un ave de verdad: plegadas quedan todas hacia la cola, unas debajo de otras; abiertas se reparten
en abanico. Cómo vuela un halcón (de lo publicado sobre el peregrino): gota (alas pegadas y cola cerrada, lo más rápido), copa (las manos se despegan
un poco para corregir), M (codo adelante, mano atrás: así sale de la picada) y freno (cuerpo parado, alas y cola abiertas, patas adelante).

    raiz  gir                     como en marcial.py. gir gira alrededor de «eje»: x = cabeceo (90 = vuela acostado), y = rumbo
    rol                           tonel: gira sobre su propio largo (grados)            nivel  1 = la cabeza sigue mirando al horizonte aunque el cuerpo gire
    cad  cadg  pec                cadera (corre, gira) y pecho                            cab  cabp = la cabeza (giros) y cuánto se estira el cuello
    des                           alas: 0 plegadas, 1 abiertas. aba = cuánto más (o menos) se abren las plumas que los huesos
    alza  barre  tuerce           alas, desde el hombro: hacia la espalda (aletear), hacia la cabeza (parado: levantar los brazos), borde de ataque arriba
    quiebra  flexa  dedos         muñeca hacia la espalda, puntas de las plumas hacia la espalda (negativo: agarra), separación de las tres plumas de la punta
    mD  mI = mano(p, en, d, n)    el ala como brazo: la palma va a p, las plumas apuntan a d y la palma mira a n (None = manda des, alza, barre...)
    pD  pI = pie(x, z, yaw)       apoyada en el piso; tar = cuánto se inclina la caña hacia atrás        pata(p, d, s) en el aire
    gar                           garras: 0 abiertas y planas, .5 en gancho, 1 puño
    cola  abanico                 cola (hacia la espalda, al lado, ladeo) y cuánto se abre (0 a 1)
    estira                        volando acostado, cuánto echa la cabeza atrás para mirar adelante (grados; solo cuenta con nivel = 0)
    bate  hz                      aleteo: cuánto (0 a 1) y veces por segundo; se suma a lo demás
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from leon_alba_clips import mezcla_giro
import marcial
from marcial import (X, Y, Z, TAU, I3, LADO, FORMA, seno, lim, sube, pulso, campana, ks, k1, base, lleva, mat, mano, lugar, espejo, ref, Cuerpo, Resortes, resolver,
                     parpadeo, golpeado, _tramo, _fluido, _sin_viajes, Clip, BASE, RETRASO)

def pie(x=0.0, z=0.0, yaw=0.0, y=0.0, tar=30.0, ladeo=0.0, punta=0.0, en='piso', rod=None, arco=0.0): return dict(tipo='pie', v=(x, y, z), g=(yaw, punta, ladeo), tar=tar, en=en, rod=rod, arco=arco)
def pata(p, d=(0, 0, 1), s=(0, -1, 0), tar=20.0, en='raiz', rod=(0, .3, 1), arco=0.0): return dict(tipo='pata', p=p, d=d, s=s, tar=tar, en=en, rod=rod, arco=arco)

# ------------------------------------------------------------------------------ el ala: ángulos en su plano (0 = hacia la punta, + hacia la cabeza)
ABIERTA, PLEGADA = dict(h=-8.0, f=20.0, m=-8.0), dict(h=-104.0, f=64.0, m=-97.0)
NPRI, NSEC, NTER, NCOL = 10, 8, 3, 9
def abanico_pri(i, d):
    """Ángulo absoluto (en el plano del ala) de la primaria i (0 = la de adentro, 9 = la de la punta)."""
    u = i/(NPRI - 1); return (-92 + 88*u**1.12)*d + (-93.0 + 1.6*u)*(1 - d)
def abanico_sec(i, d): u = i/(NSEC - 1); return (-99 + 9*u)*d + (-95 + 2.0*u)*(1 - d)          # 0 = junto al codo
def abanico_ter(i, d): u = i/max(1, NTER - 1); return (-104 + 5*u)*d + (-96 + 1.5*u)*(1 - d)
def tramos_ala(d):
    """Los tres huesos según cuánto está abierta. A medio abrir hace la M de la salida de picada."""
    s = suave(lim(d)); f = lambda k, p=1.0: PLEGADA[k] + (ABIERTA[k] - PLEGADA[k])*s**p + (ABIERTA[k] - PLEGADA[k])*max(0.0, d - 1)*.5; return f('h', .90), f('f', 1.0), f('m', 1.12)

ALAS = dict(plegada=dict(des=0, alza=0, barre=0, tuerce=0, quiebra=0, flexa=0, dedos=0, aba=0), planeo=dict(des=1, alza=6, barre=0, tuerce=2, quiebra=-3, flexa=4, dedos=.35, aba=0), M=dict(des=.56, alza=3, barre=6, tuerce=3, quiebra=-6, flexa=0, dedos=0, aba=-.12), gota=dict(des=.10, alza=4, barre=2, tuerce=0, quiebra=0, flexa=0, dedos=0, aba=-.10),
            copa=dict(des=.30, alza=2, barre=4, tuerce=0, quiebra=-8, flexa=0, dedos=0, aba=-.1), freno=dict(des=1, alza=18, barre=16, tuerce=18, quiebra=8, flexa=12, dedos=1, aba=.05), arriba=dict(des=.92, alza=52, barre=6, tuerce=8, quiebra=-10, flexa=-4, dedos=.5, aba=0), abajo=dict(des=1, alza=-46, barre=8, tuerce=-10, quiebra=-14, flexa=6, dedos=.4, aba=0),
            imponente=dict(des=.95, alza=10, barre=34, tuerce=0, quiebra=6, flexa=4, dedos=.8, aba=.05), jarra=dict(des=.34, alza=30, barre=4, tuerce=0, quiebra=-10, flexa=0, dedos=0, aba=-.2))
def ala(n, **k): return dict(ALAS[n], **k)

def bate_ala(p, a, estilo=0.0):
    """Un aleteo: p de 0 a 1 (baja en la primera mitad), a = cuánto. Baja abierta y torcida hacia adelante; sube a medio plegar, con la muñeca primero."""
    p = p % 1.0; w = p/.54*.5 if p < .54 else .5 + (p - .54)/.46*.5; c = math.cos(TAU*w); s = math.sin(TAU*w); sub = math.sin(math.pi*(w - .5)*2) if w > .5 else 0.0; baj = math.sin(math.pi*w*2) if w < .5 else 0.0
    return dict(alza=a*(5 + 41*c), des=-a*.36*max(0.0, sub)**.9, barre=a*(9*baj - 10*sub), tuerce=a*(-13*baj + 17*sub), quiebra=a*(13*baj - 30*sub + 5*c), dedos=a*(.45*baj), cuerpo=a*(-.026*math.cos(TAU*(w - .20))))


class Ave(Cuerpo):
    """Resuelve la postura de un ave. Comparte con marcial.Cuerpo los espacios, los objetos y la salida."""
    def __init__(s, m, G=(0, 0, 0)):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.pad = {n: m.piezas[n]['padre'] for n in m.orden}; s.raiz = m.raiz; s.fx = [n for n in m.orden if n.startswith('Fx') and s.pad[n] == s.raiz]; s.fxc = [n for n in m.orden if n.startswith('Fx') and s.pad[n] != s.raiz]; s.ant = {}; s.dob = {}; s.otro = None; s.flex = {'D': 0.0, 'I': 0.0}
        s.Gr = ry(math.radians(G[2])); s.Gp = V(G[0], 0, G[1]); po = V(0, 0, 1)
        for q in m.pata.values(): A, B, C_ = q['H'], q['K'], q['A']; k = uni(C_ - A); v = B - A; q['polo'] = uni(v - k*np.dot(v, k)); q['L'] = (float(np.linalg.norm(B - A)), float(np.linalg.norm(C_ - B)), float(np.linalg.norm(q['T'] - C_))); q['M1'] = s._marco(B - A, q['polo']); q['M2'] = s._marco(C_ - B, q['polo']); q['M3'] = s._marco(q['T'] - C_, V(0, 0, 1))
        for q in m.brazo.values(): A, B, C_ = q['S'], q['E'], q['W']; k = uni(C_ - A); v = B - A; q['polo'] = uni(v - k*np.dot(v, k)); q['L'] = (float(np.linalg.norm(B - A)), float(np.linalg.norm(C_ - B))); q['M1'] = s._marco(B - A, q['polo']); q['M2'] = s._marco(C_ - B, q['polo'])
        s.simples = [n for n in m.orden if n not in s.fx and n not in s.fxc]; s.objs = m.objetos; s.casa = m.casa; D = [uni(V(x, y, z)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]; s.apoyo = []
        for n in m.apoya: Q = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - s.P[n]; s.apoyo.append((n, Q[sorted({int(np.argmax(Q @ d)) for d in D})]))

    def tronco(s, q, t, dy=0.0):
        P = s.P; W, pos, S = s.W, s.pos, s.S = {s.raiz: I3, None: I3}, {s.raiz: np.zeros(3), None: np.zeros(3)}, {}; s.nue = {}; s.q = q; s.q_t = t
        s.ej = np.asarray(q['eje'], float); gx, gy, gz = q['gir']; s.Rr = s.Gr @ giro(gx, gy, gz) @ ry(math.radians(float(q['rol']))); s.pr = s.Gp + s.Gr @ (np.asarray(q['raiz'], float) + s.ej) + Y*dy; R = s.Rr; s.vis = max(.002, q['vis']); tw = q['tw']
        W['Cadera'] = R @ giro(*(np.asarray(q['cadg'], float) + V(0, tw[0]*.4, 0))); pos['Cadera'] = s.pr + R @ (P['Cadera'] - s.ej + np.asarray(q['cad'], float)); S['Cadera'] = np.ones(3)*s.vis; a = q['aire']
        s.pon('Pecho', giro(*(np.asarray(q['pec'], float) + V(0, tw[2]*.6, 0)))); s.pon('Torax'); S['Torax'] = np.array([1 + .020*a, 1 + .008*a, 1 + .038*a]); Rc = W['Pecho']
        f = lim(float(q['nivel'])); Rn = s.Gr @ ry(math.radians(gy)) @ giro(*q['cab']); Rs = R @ rx(math.radians(-float(q['estira']))) @ giro(*q['cab']); Rh = Rn if f > .999 else (Rs if f < .001 else mezcla_giro(Rs, Rn, f)); fl = lim(q['flojo'])
        if fl > .001: Rh = mezcla_giro(Rh, Rc @ giro(*q['cab']), fl)
        W['Cuello'] = mezcla_giro(Rc, Rh, .42); pos['Cuello'] = pos['Pecho'] + Rc @ (P['Cuello'] - P['Pecho']); W['Cabeza'] = Rh; pos['Cabeza'] = pos['Cuello'] + W['Cuello'] @ (P['Cabeza'] - P['Cuello'] + np.asarray(q['cabp'], float) + V(0, .003*a, 0))
        # cola
        cx, cy, cz = q['cola']; s.pon('Cola', giro(cx, 0, 0) @ rz(math.radians(cy)) @ ry(math.radians(cz))); ab = float(q['abanico'])
        for i in range(NCOL): g = (i - (NCOL - 1)/2)/((NCOL - 1)/2); s.pon(f'Rec{i}', rz(math.radians(g*(2.5 + 47*ab))) @ rx(math.radians(-7*ab*abs(g))))
        s.m.cara(s, q, t)

    # ---------------------------------------------------------------- alas
    def _huesos(s, l, g, q, i):
        """El ala sin blanco: giros en el mundo de brazo, antebrazo y mano."""
        d = float(q['des'][i]); h, f, m_ = tramos_ala(d); e = suave(lim(d)); r = math.radians; Rp = s.W['Pecho']; k = .35 + .65*e
        Rs = Rp @ ry(r(g*(q['alza'][i]*k - 69*(1 - e)))) @ rz(r(g*q['barre'][i])) @ rx(r(-q['tuerce'][i]*k)); qb = q['quiebra'][i]*k
        A = Rs @ rz(r(g*(h - ABIERTA['h']))); B = A @ rz(r(g*((f - ABIERTA['f']) - (h - ABIERTA['h'])))) @ ry(r(g*qb*.30)); C_ = B @ rz(r(g*((m_ - ABIERTA['m']) - (f - ABIERTA['f'])))) @ ry(r(g*qb)); return A, B, C_
    def _brazo(s, L, l, g):
        W, pos, P, q = s.W, s.pos, s.P, s.q; i = 0 if l == 'D' else 1; d = s.m.brazo[l]; h = s.m.mano[l]; Rp = W['Pecho']; fo = 1 - suave(lim(float(q['des'][i])*1.7)) if L is None or L[0][1] is None else 0.0; H = pos['Pecho'] + Rp @ (d['S'] - P['Pecho'] + V(g*.050, -.012, .010)*fo); la, lb = d['L']; B0 = base(h['f'], h['p']); R = None; ac = 0.0
        for w, tg in (L if L is not None else [(1.0, None)]):
            if w < 1e-6: continue
            if tg is None: G = s._huesos(l, g, q, i)
            else:
                Re, f = s.espacio(tg['en']); T = f(tg['p']); Rh = Re @ base(tg['d'], tg['n']) @ B0.T if tg['d'] is not None else None; po = Rp @ uni(np.asarray(tg['codo'] if tg['codo'] is not None else (g*.9, -.55, -.45), float)); off = h['c'] - P['Mano' + l]
                if Rh is None: Tw = T - uni(T - H)*float(np.linalg.norm(off))
                else: Tw = T - Rh @ off
                po = s._dobla('b' + l, H, Tw, po, Rp, 1.8); E, A = s._dos(H, Tw, la, lb, po, 1.10); p2 = E - (H + (A - H)*la/(la + lb)); p2 = uni(p2) if np.linalg.norm(p2) > 1e-4 else po; W1 = s._marco(E - H, p2) @ d['M1'].T; W2 = s._marco(A - E, p2) @ d['M2'].T; G = (W1, W2, Rh if Rh is not None else W2)
            ac += w; R = G if R is None else tuple(mezcla_giro(a, b, w/ac) for a, b in zip(R, G))
        W['Brazo' + l], W['Antebrazo' + l], W['Mano' + l] = R; pos['Brazo' + l] = H; pos['Antebrazo' + l] = H + R[0] @ (d['E'] - d['S']); pos['Mano' + l] = pos['Antebrazo' + l] + R[1] @ (d['W'] - d['E'])
        # el pliegue de piel y plumas que va del hombro a la muñeca
        v = pos['Mano' + l] - H; D = float(np.linalg.norm(v)); nor = R[0] @ V(0, 0, -1) + R[1] @ V(0, 0, -1); b0 = s.m.patagio[l]; W['Patagio' + l] = base(v, nor) @ b0['B'].T; pos['Patagio' + l] = H.copy(); k = D/b0['L']; s.S['Patagio' + l] = k; s._plumas(l, g, i)
    def _plumas(s, l, g, i, flex=0.0):
        """Cada pluma gira sobre su hueso hasta su lugar en el abanico."""
        q = s.q; d = float(q['des'][i]); e = lim(suave(lim(d)) + float(q['aba'][i]), 0, 1.15); h, f, m_ = tramos_ala(d); r = math.radians; o = s.m.pluma[l]; fx = float(q['flexa'][i]) + flex; de = float(q['dedos'][i])
        for k in range(NPRI):
            a = abanico_pri(k, e) - m_ - (o['pri'][k] - ABIERTA['m']); u = k/(NPRI - 1); a += de*e*(k - 7.2)*5.0*(k > 6); ej = o['ejp'][k]; b = fx*(.30 + .55*u); s.pon(f'Pri{l}{k}', rz(r(g*a)) @ eje_giro(ej, r(b))); s.pon(f'Pun{l}{k}', eje_giro(ej, r(b*(1.1 + .4*u))))
        for k in range(NSEC): a = abanico_sec(k, e) - f - (o['sec'][k] - ABIERTA['f']); s.pon(f'Sec{l}{k}', rz(r(g*a)) @ eje_giro(o['ejs'][k], r(fx*.22)))
        for k in range(NTER): a = abanico_ter(k, e) - h - (o['ter'][k] - ABIERTA['h']); s.pon(f'Ter{l}{k}', rz(r(g*a)))
        s.pon('Alula' + l, rz(r(g*(26*de*e - 6*(1 - e)))))
    # ---------------------------------------------------------------- patas
    def _pierna(s, L, l, g):
        W, pos, P = s.W, s.pos, s.P; d = s.m.pata[l]; Rc = W['Cadera']; H = pos['Cadera'] + Rc @ (d['H'] - P['Cadera']); lu, ll, lt = d['L']; T, A, PO = np.zeros(3), np.zeros(3), np.zeros(3); Rf = None; ac = h = 0.0; qs = []
        for w, p in L:
            Re, f = s.espacio(p['en']); ta = math.radians(p['tar'])
            if p['tipo'] == 'pie': ya, pu, la = p['g']; Ry = ry(math.radians(ya)); R_ = Re @ Ry @ rx(math.radians(pu)) @ rz(math.radians(la)); q = f(np.asarray(p['v'], float) + V(0, d['T'][1], 0)); an = q + Re @ Ry @ V(0, math.cos(ta), -math.sin(ta))*lt; po = Re @ Ry @ V(g*.22, .25, 1.0) if p['rod'] is None else Re @ np.asarray(p['rod'], float)
            else: q = f(p['p']); fo = uni(Re @ np.asarray(p['d'], float)); dn = Re @ np.asarray(p['s'], float); dn = uni(dn - fo*np.dot(dn, fo)); up = -dn; R_ = np.column_stack([np.cross(up, fo), up, fo]); an = q + R_ @ V(0, math.cos(ta), -math.sin(ta))*lt; po = Re @ np.asarray(p['rod'], float)
            T = T + q*w; A = A + an*w; ac += w; Rf = R_ if Rf is None else mezcla_giro(Rf, R_, w/ac); PO = PO + uni(po)*w; h += p['arco']*w; qs.append(q)
        if len(L) == 2 and h: k = Y*h*4*L[0][0]*L[1][0]*lim(float(np.linalg.norm(qs[1] - qs[0]))/.06); T, A = T + k, A + k
        # la caña no se estira: se vuelve a poner a su largo, y si la pierna no alcanza, el pie se queda corto
        A = T + uni(A - T)*lt; polo = s._dobla('p' + l, H, A, uni(PO), Rc, 1.8); K, A2 = s._dos(H, A, lu, ll, polo, 1.10); falta = A2 - A; A = A2; T = T + falta*(1.0 if np.linalg.norm(falta) > .02 else 0.0); po = K - (H + (A - H)*lu/(lu + ll)); po = uni(po) if np.linalg.norm(po) > 1e-4 else polo
        W['Muslo' + l] = s._marco(K - H, po) @ d['M1'].T; pos['Muslo' + l] = H; W['Pierna' + l] = s._marco(A - K, po) @ d['M2'].T; pos['Pierna' + l] = K; W['Cana' + l] = s._marco(T - A, np.cross(T - A, Rf @ X)) @ d['M3'].T; pos['Cana' + l] = A; W['Pie' + l], pos['Pie' + l] = Rf, T; c = float(s.q['gar'][0 if l == 'D' else 1])
        for a_, b_, ej, atras in d['dedos']: s.pon(a_, eje_giro(ej, math.radians((-16*campana(c, .28, .30) + 62*max(0.0, c - .15)) if not atras else (-10*campana(c, .28, .30) + 50*max(0.0, c - .15))))); s.pon(b_, eje_giro(ej, math.radians(80*c)))
    def cierra(s, q, t):
        for n in s.simples:
            if n not in s.W: s.pon(n)
        if s.m.extra: s.m.extra(s, q, t)
        for n in ('ManoD', 'ManoI', *s.objs.values()): s.ant[n] = (s.W[n], s.pos[n])
        s.dob.update(s.nue)


class Aire(Resortes):
    """Resortes en vuelo: el viento puede ser un vector (en el piso del ave), y las puntas de las plumas ceden al empujar el aire."""
    def paso(s, dt, viento, t):
        c = s.c; W, pos = c.W, c.pos; vi0 = np.asarray(viento, float); vi0 = c.Gr @ vi0*1.6 if vi0.ndim else c.Rr @ V(0, 0, -1)*float(vi0)*1.6; fu = float(np.linalg.norm(vi0))
        for n, v, L, k, fr, ct, st, aire, peso in s.L:
            R0 = c.gira.get(n, I3) if hasattr(c, 'gira') else I3; c.pon(n, R0); x = pos[n]; W0 = W[n]; d = W0 @ v; qt = x + d; e = s.q.get(n)
            if e is None or np.linalg.norm(qt - e[2]) > .8: s.q[n] = [qt.copy(), np.zeros(3), qt.copy()]; continue
            q, u, q0 = e; ut = (qt - q0)/dt; onda = np.cross(uni(vi0), Y if abs(vi0[1]) < .9*fu else X)*math.sin(t*15 + L*70 + x[0]*9)*.30*fu + Y*math.sin(t*11 + L*50)*.22*fu if fu > .05 else 0.0; a = (qt - q)*k + (ut - u)*fr + (vi0 + onda - u)*aire - Y*9*peso; na = math.sqrt(a @ a); a = a*(900/na) if na > 900 else a; u = u + a*dt; q = q + u*dt; w = q - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); dn, wn = d/L, w/L; co = float(dn @ wn)
            if co < ct: ej = wn - dn*co; ne = math.sqrt(ej @ ej); w = (dn*ct + ej/max(ne, 1e-9)*st)*L
            q2 = x + w
            if q2[1] < .010: q2[1] = .010; w = q2 - x; w = w*(L/max(1e-9, math.sqrt(w @ w))); q2 = x + w
            s.q[n] = [q2, (q2 - e[0])/dt, qt]; W[n] = lleva(d, w) @ W0
        for n, *_ in s.L:
            for h in s.hijos[n]:
                if h not in s.q: c.pon(h)
        for i, (l, g) in enumerate(LADO):          # las puntas ceden hacia el lado contrario al que se mueve el ala
            p = c.pos['Mano' + l] + c.W['Mano' + l] @ (c.m.mano[l]['f']*.40); no = c.W['Mano' + l] @ V(0, 0, -1); rel = p - c.pos['Pecho']; e = s.y.setdefault('ala' + l, [rel, 0.0, 0.0]); vn = float((rel - e[0]) @ no)/dt; e[0] = rel; ob = -max(-26, min(26, vn*4.4)); om = TAU*7.5; e[2] += (om*om*(ob - e[1]) - 2*.55*om*e[2])*dt; e[1] += e[2]*dt; e[1] = lim(e[1], -30, 34); c._plumas(l, g, i, e[1]*suave(lim(float(c.q['des'][i])*1.6)))
        for n, pa, hz, ze, ga, a, b in c.m.rebota:
            yv = float(pos[pa][1]); e = s.y.setdefault(n, [yv, 0.0, 0.0, 0.0]); vv = (yv - e[0])/dt; ac = max(-70, min(70, (vv - e[1])/dt)); e[0], e[1] = yv, vv; om = TAU*hz; e[3] += (-om*om*e[2] - 2*ze*om*e[3] - ga*ac)*dt; e[2] += e[3]*dt
            if not a <= e[2] <= b: e[2] = lim(e[2], a, b); e[3] *= -.25


# ------------------------------------------------------------------------------ claves
OBJ = ('pD', 'pI', 'mD', 'mI'); PARES = marcial.PARES + ('des', 'aba', 'alza', 'barre', 'tuerce', 'quiebra', 'flexa', 'dedos', 'gar')
def _ancho(k, v):
    v = np.asarray(v, float); return np.array([v, v]) if k in PARES and v.ndim == 0 else (np.array([v, v]) if k in ('ceja', 'ore') and v.ndim == 1 else v)
BASE_AVE = dict(BASE, eje=(0, .62, 0), rol=0.0, nivel=1.0, estira=0.0, cabp=(0, 0, 0), cola=(28, 0, 0), abanico=0.0, bate=0.0, hz=3.0, gar=0.0, **ALAS['plegada'])
RETR = dict(RETRASO, cola=.05, abanico=.03, cab=.02)

def actuar(per, claves, extra=None, fx=None, base_=None, dur=.26, pestañea=(), vive=1.0, golpes=()):
    """Convierte claves en pose(t). Como marcial.actuar, más el aleteo (bate, hz) y las posturas de ala: la clave «ala» pone todas las de ALAS."""
    B = dict(BASE_AVE); B.update(per.GUARDIA); C = {}; objs = OBJ + tuple(per.OBJETOS); CA = per.CARAS
    def abre(d):
        d = dict(d)
        if 'c' in d: d = dict(CA[d.pop('c')], **d)
        if 'ala' in d: a = d.pop('ala'); d = dict(ALAS[a] if isinstance(a, str) else a, **d)
        return d
    B.update(abre(base_ or {})); NUM = [k for k in B if k not in objs and k != 'estelas']
    for c in claves:
        t, d = c[0], abre(c[1]); f = c[2] if len(c) > 2 and c[2] else 'f'; w = c[3] if len(c) > 3 else dur
        for k, v in d.items():
            assert k in B, k
            C.setdefault(k, []).append((t, v if k in objs or k == 'estelas' else _ancho(k, v), f if k not in objs else ('s' if f == 'f' else f), w))
    for k, L in C.items():
        L.sort(key=lambda q: q[0]); R = []; s0 = 's' if k in objs else 'f'
        if L[0][0] > 0: R.append((0.0, B[k] if k in objs or k == 'estelas' else _ancho(k, B[k]), s0))
        for t, v, f, w in L:
            if R and w is not None and t - w > R[-1][0] + 1e-6: R.append((t - w, R[-1][1], s0))
            if R and t <= R[-1][0] + 1e-6: t = R[-1][0] + 1e-4 if len(R) > 1 or t > 0 else t
            R.append((t, v, f))
        C[k] = R
    ev = lambda k, t: _fluido(C[k], max(0.0, t)) if k in C else _ancho(k, B[k]); fase = {}
    def fase_(t):
        """Vueltas de aleteo hasta t (la frecuencia puede cambiar a mitad de camino)."""
        if 'hz' not in C: return float(B['hz'])*t
        n = int(t*240)
        if not fase: fase[0] = 0.0; fase['n'] = 0
        for j in range(fase['n'], n): fase[j + 1] = fase[j] + float(ev('hz', j/240))/240
        fase['n'] = max(fase['n'], n); return fase[n] + (t*240 - n)/240*float(ev('hz', t))
    def pose(t):
        q = {}
        for k in NUM: q[k] = ev(k, t - RETR.get(k, 0.0))
        q['tw'] = np.array([float(ev('tw', t - r)) for r in (0, .014, .030)])
        for k in objs:
            if k in C: a, b, u = _tramo(C[k], t); q[k] = [(1.0, a)] if u <= 0 or a is b else ([(1.0, b)] if u >= 1 else [(1 - u, a), (u, b)]); q[k] = None if all(v is None for _, v in q[k]) else q[k]
            else: q[k] = None if B[k] is None else [(1.0, B[k])]
        if vive: a = TAU*t/1.8; q['aire'] = q['aire'] + .5*vive*math.sin(a); q['pec'] = q['pec'] + np.array([.8*math.sin(a - .3), 0, 0])*vive; q['cab'] = q['cab'] + np.array([-.6*math.sin(a - .6), .6*math.sin(TAU*t/2.9), 0])*vive
        if pestañea: q['parp'] = np.maximum(q['parp'], parpadeo(t, pestañea))
        for D in ((golpeado(t, golpes) if golpes else {}), (extra(t, q) if extra else None) or {}):
            for k, v in D.items():
                if k[0] == '+': q[k[1:]] = q[k[1:]] + (np.ones(3)*float(v) if k == '+tw' else _ancho(k[1:], v))
                elif k == 'tw': q['tw'] = np.ones(3)*float(v)
                else: q[k] = v if k in objs or k == 'estelas' else _ancho(k, v)
        a = float(q['bate'])
        if a > .001:
            b = bate_ala(q.get('fase', None) if q.get('fase') is not None else fase_(t), a); u = b.pop('cuerpo')
            for k, v in b.items(): q[k] = q[k] + np.array([v, v])
            q['raiz'] = q['raiz'] + np.array([0, u, 0])
        q['estelas'] = q.get('estelas') if 'estelas' in q else (_tramo(C['estelas'], t)[0] if 'estelas' in C else ()); q['fx'] = (lambda C_, t=t: fx(t, C_)) if fx else None; return q
    return pose


# ------------------------------------------------------------------------------ hornear
def simular(m, mr, clip, fps=30, sub=3):
    """Como marcial.simular, con el ave de protagonista."""
    C = [Ave(m)] + [Cuerpo(mr, G) for _, G in clip.rivales]; PP = [clip.pose] + [p for p, _ in clip.rivales]
    for c in C[1:]: c.otro = C[0]
    C[0].otro = C[1] if len(C) > 1 else None
    if len(C) > 1: C[0].otros = C[1:]
    R = [Aire(C[0])] + [Resortes(c) for c in C[1:]]; T = clip.T; N = max(2, int(round(T*fps))); dt = T/N/sub; bucle = clip.nombre.endswith('_loop'); H = {}; reloj = [0.0]; out = [[] for _ in C]
    def un(t, guarda):
        Q = [p(t) for p in PP]; resolver(C, Q, t)
        for c, r, q in zip(C, R, Q): r.paso(dt, q['viento'] if c is C[0] else float(q['viento']), t); c.salto = {n: e[2] for n, e in r.y.items() if len(e) == 4}
        for e in Q[0]['estelas']: k = e['k']; f = lambda b: C[b[2] if len(b) > 2 else 0].espacio(b[0])[1](b[1]); H.setdefault(k, []).append((reloj[0], f(e['a']), f(e['b']))); H[k] = H[k][-150:]
        reloj[0] += dt
        if guarda: [o.append(_salida(c, q, t, H if c is C[0] else {}, reloj[0] - dt, C)) for o, c, q in zip(out, C, Q)]
    if bucle:
        v = max(2, int(math.ceil(2.4/T)) + 1)
        for j in range(v):
            for i in range(N*sub): un(((i + 1)/(N*sub)*T) % T, j == v - 1 and (i + 1) % sub == 0)
        out = [[o[-1]] + o[:-1] + [o[-1]] for o in out]
    else:
        for i in range(int(.8/dt)): un(0.0, False)
        un(0.0, True)
        for i in range(N*sub): un((i + 1)/(N*sub)*T, (i + 1) % sub == 0)
    for o, c in zip(out, C): _sin_viajes(o, c.fx + [n for n in c.objs.values()], bucle)
    return N/fps, out

def _salida(c, q, t, H, reloj, C):
    o = marcial._salida(c, dict(q, estelas=()), t, {}, reloj, C)
    if H:
        ce = c.Gp + c.Gr @ np.asarray(q['raiz'], float); ce = V(ce[0], max(0.0, float(q['raiz'][1])), ce[2])
        for e in q['estelas']:
            for n, v in _estela(e, H.get(e['k'], []), reloj).items():
                if n in c.P: o[n] = dict(t=np.asarray(v['p']) - ce - c.P[n], r=v['g'], s=np.maximum(.002, np.asarray(v['s'], float)))
    return o
NCINTA = 14
def _estela(e, h, reloj):
    """Cinta de aire entre dos puntos: por donde pasó la punta del ala, la garra o la cola hace un instante."""
    k, dura, f = e['k'], e.get('dura', .20), e.get('f', 1.0); o = {}
    if f <= .01 or len(h) < 3: return o
    T = np.array([x[0] for x in h]); A = np.array([x[1] for x in h]); B = np.array([x[2] for x in h]); n = NCINTA; ts = [reloj - dura*i/n for i in range(n + 1)]; I = lambda M, t: np.array([np.interp(t, T, M[:, j]) for j in range(3)])
    for i in range(n):
        if ts[i + 1] < T[0]: break
        a0, a1, b0, b1 = I(A, ts[i]), I(A, ts[i + 1]), I(B, ts[i]), I(B, ts[i + 1]); w = (1 - (i + .5)/n)**e.get('punta', .8)*f; ca, cb = (a0 + b0)/2, (a1 + b1)/2; z = cb - ca; L = float(np.linalg.norm(z))
        if L < .004 or L > 1.6: continue
        x = ((a0 - b0) + (a1 - b1))/2*w; zu = z/L; x = x - zu*(x @ zu); an = float(np.linalg.norm(x))
        if an < .003: continue
        xu = x/an; o[f'FxCinta{k}_{i}'] = dict(p=ca, g=np.column_stack([xu, np.cross(zu, xu), zu]), s=(an, .05, L*1.12))
    return o

def hornear(m, mr, clips, procesos=4):
    """Los simula en paralelo y los deja en los dos modelos (los rivales extra van como Clip__2, Clip__3)."""
    import multiprocessing as mp
    global _M; _M = m, mr, clips
    if procesos > 1 and len(clips) > 1:
        with mp.get_context('fork').Pool(procesos) as p: R = dict(p.imap_unordered(_uno, sorted(range(len(clips)), key=lambda i: -clips[i].T*(1 + len(clips[i].rivales)))))
    else: R = dict(_uno(i) for i in range(len(clips)))
    for i, c in enumerate(clips):
        Tr, out = R[i]
        for j, o in enumerate(out): k = len(o) - 1; f = lambda t, o=o, k=k, Tr=Tr: o[min(k, int(round(t/Tr*k)))]; (m if j == 0 else mr).clip(c.nombre + (f'__{j}' if j > 1 else ''), Tr, f)
def _uno(i): m, mr, C = _M; return i, simular(m, mr, C[i])


# ------------------------------------------------------------------------------ rutas de vuelo
class Ruta:
    """Un camino por el aire: puntos (segundo, (x, y, z)) de «raiz» (y = 0 es parado en el piso). El cuerpo se acuesta en la dirección en que va,
    se ladea en las curvas según la fuerza que hace y mira hacia donde vuela. yaw fijo = rizos (la vuelta se cuenta entera, sin saltos).

    peso(t) dice cuánto manda la ruta sobre la postura: 0 parado, 1 volando. Afuera de [t0, t1] no toca nada."""
    def __init__(s, pts, v0=None, v1=None, yaw=None, entra=.16, sale=.34, banca=1.0, sube_=1.0, tope=74, mira=.75, estira=80):
        from scipy.interpolate import CubicSpline
        T = [p[0] for p in pts]; P = np.array([p[1] for p in pts], float); s.t0, s.t1 = T[0], T[-1]; s.f = CubicSpline(T, P, bc_type=((1, np.asarray(v0, float)) if v0 is not None else (2, np.zeros(3)), (1, np.asarray(v1, float)) if v1 is not None else (2, np.zeros(3)))); s.entra, s.sale, s.mira, s.est = entra, sale, mira, estira
        n = max(8, int((s.t1 - s.t0)*240)); s.ts = np.linspace(s.t0, s.t1, n + 1); v = s.f(s.ts, 1); a = s.f(s.ts, 2); vh = np.hypot(v[:, 0], v[:, 2])
        if yaw is None:
            y = np.unwrap(np.arctan2(v[:, 0], v[:, 2])); w = np.clip(vh/.8, 0, 1)
            for i in range(1, len(y)): y[i] = y[i - 1] + (y[i] - y[i - 1])*w[i]          # casi vertical: conserva el rumbo
            gx = np.arctan2(vh, v[:, 1])
        else: r = math.radians(yaw); y = np.full(n + 1, r); fw = v[:, 0]*math.sin(r) + v[:, 2]*math.cos(r); gx = np.unwrap(np.arctan2(fw, v[:, 1]))
        lat = a[:, 0]*np.cos(y) - a[:, 2]*np.sin(y); rol = -np.degrees(np.arctan2(lat*banca, 9.0 + np.maximum(0, a[:, 1])*.5)); rol = np.clip(rol, -tope, tope); k = np.hanning(33); k /= k.sum(); su = lambda q: np.convolve(np.pad(q, 16, mode='edge'), k, 'valid'); s.gx, s.y, s.rol = np.degrees(su(gx)), np.degrees(su(y)), su(rol)
    def en(s, t): return s.f(min(s.t1, max(s.t0, t)))
    def vel(s, t): return s.f(min(s.t1, max(s.t0, t)), 1)
    def peso(s, t): return pulso(t, s.t0, s.t0 + s.entra, s.t1 - s.sale, s.t1)
    def __call__(s, t, q):
        if not s.t0 <= t <= s.t1: return {}
        w = s.peso(t); I = lambda A: float(np.interp(t, s.ts, A)); g = np.array([I(s.gx), I(s.y), 0.0]); g0 = np.asarray(q['gir'], float); g0 = g0 + 360*np.round((g - g0)/360); gx = (g[0] + 180) % 360 - 180; inv = sube(abs(gx - 62), 78, 128)
        return {'raiz': s.en(t), 'gir': g*w + g0*(1 - w), 'rol': q['rol'] + I(s.rol)*w, 'nivel': q['nivel']*(1 - inv*w), 'estira': s.est*w, '+cab': (lim((gx - 90)*s.mira, -42, 58)*w*(1 - inv), 0, 0)}
def rutas(*R):
    """Varias rutas en un mismo clip, y lo que el clip quiera sumar encima."""
    def ex(t, q):
        o = {}
        for r in R:
            d = r(t, q)
            if d: o.update(d)
        return o
    return ex
