"""De los gestos (astarco_actos.py) a los huesos: patas, brazos y cuello por cinemática, y lo que cuelga con peso, viento y piso. Escribe el .glb del juego.

Uso: python3 herramientas/astarco_clips.py [salida.glb [clip,clip]]     (por defecto juego3d/mascotas/astarco/Astarco.glb; con clips sueltos usa la malla guardada en /tmp)

Cómo está pensado: el ciervo se mueve primero. El nido va con el lomo; Saeta se para en el nido, compensa lo que él se inclina y deja la cabeza quieta en el aire, como
todas las aves. Sus manos llegan a un lugar (el carcaj, la cuerda, la cadera) y el codo se acomoda solo; las plumas de cada ala miran a donde les toca según la postura.
"""
import math, os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from gestos import *
import astarco as A, saeta as S
from arquero import TAU, X, Y, Z, mz
from astarco_actos import *

FPS = 30; H = A.H; ORD = A.ORDEN; REP = {h: np.asarray(p, float) for h, (p, _) in H.items()}; MAD = {h: m for h, (_, m) in H.items()}; I3 = np.eye(3); rad = math.radians; E = A.ESC_G
HIJ = {h: [x for x in ORD if MAD[x] == h] for h in ORD}
def _baja(h): r = []; q = list(HIJ[h]); [(r.append(x), q.extend(HIJ[x])) for x in q]; return r
def _bajo(h):
    r, q = [], list(HIJ[h])
    while q: x = q.pop(0); r.append(x); q += HIJ[x]
    return r
DES = {h: _bajo(h) for h in ORD}
SOB, POL = S.PUN, None          # medidas de Saeta en reposo
L1, L2 = np.linalg.norm(S.PUN['R']['E'] - S.PUN['R']['S'])*E, np.linalg.norm(S.PUN['R']['W'] - S.PUN['R']['E'])*E
def _orto(d, n): d = uni(d); n = np.asarray(n, float); n = uni(n - d*np.dot(d, n)); return np.stack([np.cross(d, n), d, n], 1)
PLU0 = {(l, k): _orto(S.di_pluma(l, t), S.nor_ala(l)).T for l in 'RL' for k, t in enumerate(S.TPLU)}
S0 = np.cross(S.W0, S.U0)
def _eje(a, n): a = uni(a); n = uni(n - a*np.dot(a, n)); return np.stack([a, np.cross(n, a), n], 1)
def _bisagra(l):          # el codo en reposo: hacia dónde dobla
    v1, v2 = S.PUN[l]['E'] - S.PUN[l]['S'], S.PUN[l]['W'] - S.PUN[l]['E']; d = uni(v1 + v2); k_ = uni(v1 - d*np.dot(v1, d)); n = np.cross(d, k_); return _eje(v1, n).T, _eje(v2, n).T, n
CODO0 = {l: _bisagra(l) for l in 'RL'}


# ------------------------------------------------------------------ las posturas de los brazos de Saeta. En su propia medida: «p» desde el pecho, «t» para tirar (mira derecho al blanco)
def _bow(w, u): u = uni(np.asarray(u, float)); w = uni(np.asarray(w, float) - u*np.dot(w, u)); return np.stack([np.cross(w, u), w, u], 1)
def postura(n, l, v):
    """-> (dónde va la muñeca, en qué marco: 'p' pecho o 't' tiro, hacia dónde el codo, giro de la mano o None, plumas(t) -> (hacia dónde, cara de arriba))"""
    q = 1 if l == 'R' else -1; m = np.array((q, 1, 1.0))
    if n == 'cae':          # descansan. En la izquierda, el arco parado al costado
        pl = lambda t: (V(q*(.10 - .10*t), -.92, -.36 - .10*t), V(q*.95, .10, -.25))
        return (V(.225, -.170, .070)*m if l == 'R' else V(-.250, -.085, .125)), 'p', V(q*.45, -.10, -1), (None if l == 'R' else _bow(V(-.12, .98, .10), V(-.30, -.05, .95))), pl
    if n == 'cadera': return V(.150, -.135, .060)*m, 'p', V(q*1, .15, -.35), None, lambda t: (V(q*(.30 - .30*t), -.86, -.45), V(q*.80, .25, -.55))
    if n == 'carcaj': return V(.205, .170, -.225)*m, 'p', V(q*1, .55, -.35), None, lambda t: (V(q*(.25 + .25*t), -.80, -.55 + .2*t), V(q*.70, .35, -.60))
    if n == 'arriba': return V(.165, .610, .100)*m, 'p', V(q*1, .1, -.1), (None if l == 'R' else _bow(V(-.25, 1, 0), V(-.35, .10, .93))), lambda t: (V(q*(.75 - .15*t), -.60 + .35*t, -.30), V(q*.25, .25, -.95))
    if n == 'ojos': return V(.045, .520, .270)*m, 'p', V(q*1, .35, .20), None, lambda t: (V(q*(.30 - .20*t), -.96, .10 + .10*t), V(q*.30, .05, .95))
    if n == 'abraza': return V(.060, -.300, .300)*m, 'p', V(q*1, .05, .0), None, lambda t: (V(q*(.20 - .10*t), -.92, .05 + .22*t), V(q*.75, .20, .62))          # hacia adelante y abajo, sobre los polluelos
    if n == 'guardia': return V(-.120, .020, .300), 'p', V(-.8, -.5, -.3), _bow(V(-.55, .84, 0), V(-.05, -.12, 1)), lambda t: (V(-.15, -.95, -.25), V(-.95, .05, -.25))          # el arco cruzado adelante
    if n == 'abiertas':          # las alas abiertas: galz arriba, galy atrás, galf puntas
        z, y, f = (rad(x if np.isscalar(x) else x[0 if l == 'R' else 1]) for x in (v['galz'], v['galy'], v['galf'])); al = V(q*math.cos(z)*math.cos(y), math.sin(z), -math.sin(y)*math.cos(z)); R = rz(q*z*.85) @ ry(q*y*.9); s0 = (S.PUN[l]['S'] - S.H['G_Pecho'][0]); w_ = s0 + al*.505 + V(0, .055*math.sin(f), .035)
        return w_, 'p', V(0, -.25, -1), (None if l == 'R' else _bow(R @ V(q*.1, .35, .94), R @ V(q*.80, .05, -.10))), lambda t: (R @ V(q*(.02 + .30*t + .50*t**3), -.10 + math.sin(f)*(.10 + .55*t), -1 + .42*t), R @ V(0, 1, -.08))
    if n in ('tiro', 'suelta'):
        el = rad(v['gel']); u = V(0, math.sin(el), math.cos(el)); ca = rad(v['gcanto']); R_ = giro(*v['ggir']); Q0 = R_ @ (V(.135, 1.300, .115) - S.H0) + S.H0; G = Q0 + u*.540; w = uni(np.cross(u, np.cross(uni(V(-.10 + math.sin(ca), math.cos(ca), 0)), u))); B = np.stack([np.cross(w, u), w, u], 1); off = lambda l_: B @ S.MANO0[l_].T @ (S.PUN[l_]['M'] - S.PUN[l_]['W'])
        if l == 'L': return G - off('L'), 't', V(-.45, -1, .10), B, lambda t: (V(-.10, -.92, -.22 - .20*t), V(-1, 0, -.2))
        if n == 'suelta': return G - u*.76 + V(.16, -.02, .02) - off('R'), 't', V(.55, .15, -1), None, lambda t: (V(-.10 + .25*t, -.90 + .50*min(1, t*1.6), -.35 - .70*min(1, t*1.6)), V(.95, .3, .1))
        return G - u*(.13 + .51*v['gten']) - off('R'), 't', V(.60, .28, -1), B, lambda t: (V(-.30 - .08*min(1, t*1.6), -.98 + .62*min(1, t*1.6), -.30 - .72*min(1, t*1.6)), V(1, .2, .1))
    raise KeyError(n)


# ------------------------------------------------------------------ medidas sacadas de la malla: hasta dónde llega cada hueso
_ME = {}
def medidas():
    if not _ME:
        P_, _, _, J_, W_ = malla()[0][:5]; me = np.argmax(W_, 1); hu = J_[np.arange(len(J_)), me]
        for h in ORD:
            q = P_[hu == A.IX[h]]
            if len(q): _ME[h] = q - REP[h]
    return _ME
def mide_pezuna(h):          # el borde de abajo de la pezuña, visto de perfil
    if ('p', h) not in _ME: q = medidas()[h]; q = q[q[:, 1] < np.quantile(q[:, 1], .35)]; a = np.linspace(0, TAU, 40, False); D = np.stack([a*0, -np.abs(np.cos(a)), np.sin(a)], 1); _ME['p', h] = q[np.unique(np.argmax(q @ D.T, 0))]
    return _ME['p', h]
def mide_largo(h, d):          # hasta dónde llega lo que cuelga
    k = ('l', h)
    if k not in _ME: q = medidas().get(h); _ME[k] = float(np.quantile(q @ d, .99)) if q is not None else .10
    return _ME[k]


# ------------------------------------------------------------------ un clip entero
def armar(clip):
    T = DURA[clip]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES; VI = [vida(clip, float(t), T) for t in ts]; LOC, OFF, ESC = [], [], []
    def mundo(loc, off, raiz=None):
        W = {'Raiz': raiz if raiz is not None else (I3, np.zeros(3))}
        for h in ORD[1:]: R, Q = W[MAD[h]]; o = REP[h] - REP[MAD[h]]; o = o + off[h] if h in off else o; W[h] = (R @ loc[h] if h in loc else R, Q + R @ o)
        return W
    def sigue(W, loc, off, h):          # pone al día un hueso y todo lo que cuelga de él
        for x in [h] + DES[h]: R, Q = W[MAD[x]]; o = REP[x] - REP[MAD[x]]; o = o + off[x] if x in off else o; W[x] = (R @ loc[x] if x in loc else R, Q + R @ o)
    for j, t in enumerate(ts):
        v = VI[j]; loc, off, esc = {}, {}, {}; t = float(t); RA = (v['raiz'][0], np.asarray(v['raiz'][1], float)) if v['raiz'] is not None else (I3, np.zeros(3))
        # ---------- él
        off['Cuerpo'] = np.array(v['tor'], float)*KT; loc['Cuerpo'] = giro(*v['gir']); loc['Cadera'] = giro(*v['cad']); loc['Pecho'] = giro(*v['pec']); cu = np.array(v['cue'], float); c2 = np.array(v['cue2'], float); loc['Cuello_1'] = giro(*(cu*.38 + (c2[0], 0, 0))); loc['Cuello_2'] = giro(*(cu*.34 + (c2[1], 0, 0))); loc['Cuello_3'] = giro(*(cu*.28 + (c2[2], 0, 0))); loc['Cabeza'] = giro(*v['cab']); loc['Mandibula'] = rx(rad(v['boca']) - A.ABRE)
        if v['quieta'] > 0: R0 = loc['Cuerpo'] @ loc['Pecho']; loc['Cuello_1'] = entre(loc['Cuello_1'], R0.T @ loc['Cuello_1'], v['quieta'])          # la cabeza no copia el cabeceo del cuerpo
        r = v['inf']; esc['Panza'] = (1 + .055*r, 1 + .075*r, 1 + .025*r); l, ab = v['len'], rad(v['boca']); la = v['lam']; loc['Lengua'] = rx(.10*min(1, l*3) - .16*l + .05*(ab < .02)) @ ry(rad(18*la)); off['Lengua'] = np.array((0, .006*min(1, l*2), .050*l)); loc['Lengua_Punta'] = rx(.95*l*(1 - .5*min(1, ab/.5)) + v['lam2']); off['Lengua_Punta'] = np.array((0, 0, .030*l)); off['Nariz'] = np.array((0, .0050*v['nar'], .002*v['nar'])); loc['Nariz'] = rx(-.10*v['nar'])
        for l_, q in (('R', 1), ('L', -1)):
            loc['Ojo_' + l_] = A.mirada(v['ojo'][0] - q*v['bizco'], v['ojo'][1]); a, b = v['parL'] if (l_ == 'L' and v['parL']) else v['par']; loc.update(A.parpados_r(l_, a + .010*v['ojo'][1]*(a > .1), b, v['ladeo']))
            al, enj = v['cejaL'] if (l_ == 'L' and v['cejaL']) else v['ceja']; al -= .30*max(0, 1 - max(0, a)); n_ = A.HR @ (A.OJ_A['n']*(q, 1, 1)); loc['Ceja_' + l_] = eje_giro(n_, q*.36*enj) @ eje_giro(np.cross(n_, marco(n_, Y)[1]), .14*al); off['Ceja_' + l_] = np.array((-q*.008*max(0, enj), .020*al*(1.0 if al > 0 else .7) - .010*max(0, enj), .005*enj))
            o, og = v['ore'][0 if q > 0 else 1], v['org'][0 if q > 0 else 1]; caida = max(0, -o); loc['Oreja_' + l_] = rz(q*rad(-1.15*caida + .75*max(0, o))) @ ry(q*rad(-og*.9 + .45*caida - .6*max(0, o))) @ rx(rad(.35*caida)); loc['OrejaPunta_' + l_] = rz(q*rad(-.35*caida)); loc['Manta_' + l_] = rz(q*rad(v['manta']))
        loc['Cola_1'] = ry(rad(-v['col']*.7)) @ rx(-rad(v['cola']*.8)); loc['Cola_2'] = ry(rad(-v['col']*.6)) @ rx(-rad(v['cola']*.35)); W = mundo(loc, off)
        if v['hocico'] is not None:          # el hocico llega a un lugar (medido desde el nido, o en el mundo): cuello y cabeza buscan solos
            u, meta, donde = v['hocico']; B0 = {h: loc[h].copy() for h in ('Cuello_1', 'Cuello_2', 'Cuello_3', 'Cabeza')}; pun = REP['Nariz'] - REP['Cabeza'] + V(0, -.02, .05)
            M = W['Nido'][1] + W['Nido'][0] @ np.asarray(meta, float) if donde == 'nido' else np.asarray(meta, float); Q_ = {h: I3 for h in B0}
            for _ in range(26):
                for h, f in (('Cabeza', .35), ('Cuello_3', .55), ('Cuello_2', .55), ('Cuello_1', .50)):
                    R, P_ = W[h]; pu = W['Cabeza'][1] + W['Cabeza'][0] @ pun; g_ = entre(I3, arco(pu - P_, M - P_), f); Q_[h] = Q_[h] @ (R.T @ g_ @ R) if False else Q_[h]; loc[h] = W[MAD[h]][0].T @ g_ @ R; lim = {'Cabeza': 62, 'Cuello_3': 58, 'Cuello_2': 58, 'Cuello_1': 52}[h]; an = math.degrees(angulo(loc[h])); loc[h] = entre(I3, loc[h], min(1, lim/max(1e-6, an))); sigue(W, loc, off, h)
            for h in B0: loc[h] = entre(B0[h], loc[h], u)
            W = mundo(loc, off)
        yaw = ry(rad(v['gir'][1] + .85*v['pec'][1])); yaw_c = ry(rad(v['gir'][1] + .6*v['cad'][1]))          # las patas: hombro, codo y rodilla por cinemática; la caña y la pezuña se dan
        for h in CUATRO:
            k_, l_ = h.split('_'); q = 1 if l_ == 'R' else -1; n1, n2, n3, n4 = (f'{x}_{l_}' for x in A.TRAMO[k_]); ho = f'{A.HOM[k_]}_{l_}'; pa = MAD[ho]; Rp, Pp = W[pa]; hp = Pp + Rp @ (REP[n1] - REP[pa]); dx, dy, dz, pi, ca = v['pies'].get(h, (0, 0, 0, 0, 0)); Ya = yaw if k_ == 'Brazo' else yaw_c; F = REP[n4] + np.array((dx, dy, dz))*KT; v1, v2, v3 = REP[n2] - REP[n1], REP[n3] - REP[n2], REP[n4] - REP[n3]; largo = np.linalg.norm(v1) + np.linalg.norm(v2)
            incl = math.atan2((F - hp)[2], -(F - hp)[1]) - math.atan2((REP[n4] - REP[n1])[2], -(REP[n4] - REP[n1])[1]); Rk = rx(-.75*incl*(1 - min(1, abs(ca)/50)) + rad(ca)); Rm = rx(rad(pi)); u = 0.0
            if h in v['aire']: u, (ax, ay, az), ca2, pi2 = v['aire'][h]; F2 = hp + Ya @ (np.array((q*ax, ay, az))*KT); F = F*(1 - u) + F2*u; Rk = entre(Rk, Ya @ rx(rad(ca2)), u); Rm = entre(Rm, Ya @ rx(rad(ca2 + pi2)), u)
            F = F + V(0, max(0.0, -.002 - (F[1] + (mide_pezuna(n4) @ Rm.T)[:, 1].min())), 0)          # la pezuña no atraviesa el piso
            Cq = F - Rk @ v3; lat = uni(X*(.5 - .4*u) + Rp @ X*(.5 + .4*u)); di = uni(Cq - hp); do = np.cross(di, lat)*(-1 if k_ == 'Brazo' else 1); de_ = suave((abs(np.dot(di, lat)) - .55)/.35); do = uni(uni(do)*(1 - de_) + Rp @ V(0, .4, -1 if k_ == 'Brazo' else 1)*de_); K_, C_ = tramos(hp, Cq, (hp + Cq)*.5 + do, np.linalg.norm(v1), np.linalg.norm(v2)); ante = [Rp]; RR = []
            for de, v_ in ((K_ - hp, v1), (C_ - K_, v2), (F - C_, v3)): am = abs(np.dot(uni(de), lat)); Rh_ = _eje(de, lat) @ _eje(v_, X).T; RR.append(entre(Rh_, arco(ante[-1] @ v_, de) @ ante[-1], suave((am - .55)/.35)) if am > .55 else Rh_); ante.append(RR[-1])
            R1, R2, R3 = RR; Rr = Rp.T @ R1; loc[ho] = entre(I3, Rr, .42); loc[n1] = loc[ho].T @ Rr; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ R3; loc[n4] = R3.T @ Rm
        # ---------- los polluelos
        for k in (0, 1):
            p = v['po'][k]; b_ = f'Pollo_{k + 1}'; M0 = A.marco_pollo(k); xp, zp = M0[:, 0], M0[:, 2]; mio = lambda a: M0 @ giro(*a) @ M0.T; loc[b_] = mio(p['gir']); off[b_] = M0 @ (np.array(p['tor'], float)); esc[b_] = np.array(p['esc'], float)*np.ones(3); loc[b_ + '_C'] = mio(p['cab']); esc[b_ + '_O'] = (1, max(.10, p['ojos']), 1); loc[b_ + '_P'] = eje_giro(xp, rad(p['pico']))
            for l_, q in (('R', 1), ('L', -1)): loc[f'{b_}_A_{l_}'] = eje_giro(zp, q*rad(p['alas'])) @ eje_giro(Y, -q*rad(p['alas']*.35))
            if p['w'] is not None:          # fuera del nido: (cuánto, lugar en el mundo, hacia dónde)
                u, lug, gy = p['w']; Rn, Pn = W['Nido']; Pw = RA[0].T @ (np.asarray(lug, float) - RA[1]); P0 = Pn + Rn @ (REP[b_] - REP['Nido'] + off[b_]); off[b_] = Rn.T @ (P0*(1 - u) + Pw*u - Pn) - (REP[b_] - REP['Nido']); loc[b_] = entre(loc[b_], Rn.T @ RA[0].T @ ry(rad(gy)) @ giro(*p['gir']) @ M0.T, u)
        # ---------- Saeta
        saeta_(v, W, RA, loc, off, esc); LOC.append(loc); OFF.append(off); ESC.append(esc)
    RA = [(v['raiz'][0], np.asarray(v['raiz'][1], float)) if v['raiz'] is not None else (I3, np.zeros(3)) for v in VI]; WW = [mundo(LOC[j], OFF[j], RA[j]) for j in range(n)]; vi = [v['vto'] for v in VI]; tt = ts
    def cuelga(h, d, lg, kk, cc, g=0.0, vto=0.0, tope=.8, piso=.03, amp=0.0, fr=9.0, fa=0.0):
        """Lo que cuelga llega tarde. d: hacia dónde cae en reposo; g: cuánto manda el peso (0 = sigue a su madre, 1 = siempre a plomo); vto: cuánto lo lleva el viento; amp: flamea."""
        ob = np.zeros((n, 3)); d = uni(np.asarray(d, float)); ex = max(.03, mide_largo(h, d))
        for j, W in enumerate(WW):
            R, P_ = W[h]; a = R @ d; w = vi[j]*vto; a = uni(a*(1 - g) + V(0, -1, 0)*g + V(0, .10, -1)*w*1.3)
            if amp and w > 0: a = uni(a + V(math.sin(tt[j]*fr*TAU/max(.2, 1) + fa), .5*math.sin(tt[j]*fr*TAU*.5 + fa*2), 0)*amp*w) if not bucle else uni(a + V(math.sin(TAU*round(fr*T)*tt[j]/T + fa), .5*math.sin(TAU*round(fr*T*.5)*tt[j]/T + fa*2), 0)*amp*w)
            ob[j] = P_ + a*lg; ob[j][1] = max(piso, ob[j][1])
        re = resorte(ob, dt, bucle, kk, cc)
        for j, W in enumerate(WW):
            R0, P_ = W[h]; re[j][1] = max(piso*.6, re[j][1]); a = arco(R0 @ d, re[j] - P_); an = angulo(a); a = entre(I3, a, min(tope, an)/an) if an > 1e-6 else I3; Rf = a @ R0; dd = Rf @ d; al = max(-1, min(1, (.012 - (RA[j][1][1] if VI[j]['raiz'] is None else 0.0) - P_[1])/ex))
            if dd[1] < al: ho = V(dd[0], 0, dd[2]); ho = uni(ho) if np.linalg.norm(ho) > 1e-3 else V(0, 0, 1); Rf = arco(dd, ho*math.sqrt(max(0, 1 - al*al)) + V(0, al, 0)) @ Rf
            LOC[j][h] = W[MAD[h]][0].T @ Rf; sigue(W, LOC[j], OFF[j], h)
    for l_, q in (('R', 1), ('L', -1)):
        cuelga('OrejaPunta_' + l_, A.OREJA_D*(q, 1, 1), .16, 420, 17, tope=.45); cuelga('Manta_' + l_, V(q*.12, -1, 0), .30, 260, 13, .25, .10, .42)
        for k in range(4):
            fa = k*1.1 + (q > 0)*.6; cuelga(f'Crin_{l_}_{k + 1}_1', A.crin_p(k, q, .52) - A.crin_p(k, q, .06), .16, 230, 13, .30, .80, .75, amp=.10, fr=3.0, fa=fa); cuelga(f'Crin_{l_}_{k + 1}_2', A.crin_p(k, q, 1) - A.crin_p(k, q, .52), .17, 150, 9, .30, 1.10, .85, amp=.22, fr=3.0, fa=fa + 1)
        cuelga(f'Trenza_{l_}_1', REP[f'Trenza_{l_}_2'] - REP[f'Trenza_{l_}_1'], .16, 240, 12, .55, .55, .8); cuelga(f'Trenza_{l_}_2', V(0, -1, .1), .20, 190, 12, .60, .75, .9)
        for k in range(3): cuelga(f'Colgante_{l_}_{k + 1}', V(0, -1, 0), .26, 230 - 30*k, 13, 1.0, .45, .95)
    cuelga('Barba_1', V(0, -1, .1), .16, 260, 14, .45, .45, .7); cuelga('Barba_2', V(0, -1, .1), .16, 220, 12, .45, .55, .75)
    cuelga('Cola_1', A.COLA[1] - A.COLA[0], .12, 460, 20, .05, .10, .5); cuelga('Cola_2', A.COLA[3] - A.COLA[1], .14, 320, 15, .10, .15, .6)
    for i in range(7): a, b = S._falda(i, .03), S._falda(i, .48); r_ = V(math.sin(S.FALDA[i][0]), 0, math.cos(S.FALDA[i][0])); cuelga(f'G_Falda_{i + 1}_1', b - a, .12, 220, 13, .30, .75, .9, amp=.05, fr=4, fa=i); cuelga(f'G_Falda_{i + 1}_2', S._falda(i, 1) - b, .13, 160, 10, .35, 1.05, .95, amp=.16, fr=4, fa=i + 1)
    for l_, q in (('R', 1), ('L', -1)): cuelga(f'G_Cinta_{l_}_1', S._cinta(q, .5) - S._cinta(q, .06), .22, 170, 13, .45, 1.4, 1.3, amp=.14, fr=3.5, fa=q); cuelga(f'G_Cinta_{l_}_2', S._cinta(q, 1) - S._cinta(q, .52), .24, 120, 11, .40, 1.8, 1.3, amp=.34, fr=3.5, fa=q + 1.2)
    cuelga('G_Cresta_1', S.CRE[12] - S.CRE[0], .11, 420, 17, .05, .25, .55, amp=.05, fr=5); cuelga('G_Cresta_2', S.CRE[29] - S.CRE[12], .15, 230, 11, .12, .40, .75, amp=.12, fr=5, fa=1); cuelga('G_Egreta', V(0, -1, .15), .12, 260, 13, .45, .50, .7)
    out = []
    for j in range(n):
        p = {h: {} for h in ORD}
        for h, R in LOC[j].items(): p[h]['r'] = R
        for h, o in OFF[j].items(): p[h]['t'] = o
        for h, e in ESC[j].items(): p[h]['s'] = e
        if VI[j]['raiz'] is not None: p['Raiz'] = dict(r=RA[j][0], t=RA[j][1])
        out.append({h: d for h, d in p.items() if d})
    if bucle: out[-1] = out[0]
    return T, out


def saeta_(v, W, RA, loc, off, esc):
    Rn, Pn = W['Nido']; Rnw = RA[0] @ Rn; der = RA[0].T @ ry(math.atan2(Rnw[0, 2], Rnw[2, 2])); Rp = entre(Rn, der, v['gbal']); FP = Pn + Rn @ (A.PISO_N - REP['Nido']); suelta = 0.0
    if v['gw'] is not None: u, lug, gy = v['gw']; FP = FP*(1 - u) + (RA[0].T @ (np.asarray(lug, float) - RA[1]))*u; Rp = entre(Rp, RA[0].T @ ry(rad(gy)), u); suelta = u
    Ry = Rp @ ry(rad(v['gy'])); Rb = Ry @ giro(*v['ggir']); Pb = FP + Ry @ ((S.H0 + np.array(v['gtor'], float))*E); loc['Garza'] = Rn.T @ Rb; off['Garza'] = Rn.T @ (Pb - Pn) - (REP['Garza'] - REP['Nido']); Rc = Rb @ giro(*v['gpec']); Pc = Pb + Rb @ (REP['G_Pecho'] - REP['Garza']); loc['G_Pecho'] = Rb.T @ Rc
    # cuello y cabeza: la cabeza mira a donde quiere y los tres tramos se reparten el camino
    mi = giro(*v['gmi']); Rh = entre(Rc @ mi, Rp @ mi, v['gfijo']); D = Rc.T @ Rh; cu = v['gcu']; R_ = [Rc @ entre(I3, D, f) @ rx(rad(b)) for f, b in zip((.22, .52, .84), cu)]; ant = Rc
    for k in range(3): loc[f'G_Cuello_{k + 1}'] = ant.T @ R_[k]; ant = R_[k]
    loc['G_Cabeza'] = ant.T @ Rh; ej = S.HR @ X; loc['G_Pico'] = rx(rad(v['gpic']))
    if v['pico'] is not None:          # el pico llega a un lugar (desde el nido, o sobre ella misma)
        u, meta, donde = v['pico']; H4 = ('G_Cuello_1', 'G_Cuello_2', 'G_Cuello_3', 'G_Cabeza'); B0 = {h: loc[h].copy() for h in H4}; pun = S.en(S.HO, S.HR, S.EC)((0, -.012, .300))*E + (A.PISO_N - REP['G_Cabeza']); M = Pn + Rn @ np.asarray(meta, float) if donde == 'nido' else Pc + Rc @ (np.asarray(meta, float)*E)
        def cad():
            R, P_ = Rc, Pc; out = []
            for h, a in zip(H4, ('G_Pecho',) + H4[:3]): P_ = P_ + R @ (REP[h] - REP[a]); R = R @ loc[h]; out.append((R, P_))
            return out
        for _ in range(30):
            for i in (3, 2, 1, 0): C_ = cad(); R, P_ = C_[i]; Rh_, Ph_ = C_[3]; pu = Ph_ + Rh_ @ pun; g_ = entre(I3, arco(pu - P_, M - P_), (.50, .55, .50, .28)[i]); Rm_ = C_[i - 1][0] if i else Rc; q_ = Rm_.T @ g_ @ R; an = math.degrees(angulo(q_)); loc[H4[i]] = entre(I3, q_, min(1, (52, 62, 62, 60)[i]/max(1e-6, an)))
        for h in H4: loc[h] = entre(B0[h], loc[h], u)
    for l_, q in (('R', 1), ('L', -1)):
        n, ax, ay = (S.HR @ x for x in S.ejes_ojo(q, S.OJ_G)); fu, fd = A.cierra(q, S.OJ_G); eje = np.cross(ay, n); gp = v['gpar']; loc['G_Parpado_' + l_] = eje_giro(n, q*v['gsev']) @ eje_giro(eje, max(0, 1 - gp)*(fu + fd*.95)); o_ = v['gojo']; loc['G_Ojo_' + l_] = S.HR @ ry(rad(o_[0] - q*4)) @ rx(-rad(o_[1])) @ S.HR.T
    # los brazos
    Rt = Rp; Ot = FP + Rp @ (np.array(v['gtor'], float)*E); MAN = {}
    for l_, q in (('R', 1), ('L', -1)):
        w = dict(v['br'] if l_ == 'R' else v['bl']); ga = v['gala'] if np.isscalar(v['gala']) else v['gala'][0 if l_ == 'R' else 1]
        if ga > 0: w = {k_: x*(1 - ga) for k_, x in w.items()}; w['abiertas'] = ga
        tot = sum(w.values()); w = {k_: x/max(1, tot) for k_, x in w.items()}; w['cae'] = w.get('cae', 0) + max(0, 1 - tot); nb, na, nm = f'G_Brazo_{l_}', f'G_Ante_{l_}', f'G_Mano_{l_}'; So = Pc + Rc @ (REP[nb] - REP['G_Pecho']); v1, v2 = REP[na] - REP[nb], REP[nm] - REP[na]; R1 = R2 = Rm = Rc; PL = [Rc]*5; acum = 0.0
        for k_, x in sorted(w.items(), key=lambda e: -e[1]):          # cada postura se resuelve sola y se mezclan los giros: la mano hace un arco y no atraviesa el cuerpo
            if x < 1e-4: continue
            p, fr, co, gi, pl = postura(k_, l_, v); Rf, Of = (Rc, Pc) if fr == 'p' else (Rt, Ot); K_, F_ = tramos(So, Of + Rf @ (p*E), So + Rf @ uni(co)*.4, L1, L2); a1 = arco(Rc @ v1, K_ - So) @ Rc; a2 = arco(a1 @ v2, F_ - K_) @ a1; am = a2 if gi is None else Rf @ gi @ S.MANO0[l_].T
            acum += x; f = x/acum; R1, R2, Rm = entre(R1, a1, f), entre(R2, a2, f), entre(Rm, am, f); PL = [entre(PL[i], Rf @ _orto(*pl(t_)), f) for i, t_ in enumerate(S.TPLU)]
        F_ = So + R1 @ v1 + R2 @ v2
        if v['mano'] is not None and v['mano'][0] == l_: _, u, meta, donde = v['mano']; M = Pn + Rn @ np.asarray(meta, float) if donde == 'nido' else np.asarray(meta, float); ro = Rm @ R2.T; K_, F_ = tramos(So, F_*(1 - u) + M*u, So + R1 @ v1, L1, L2); R1 = arco(R1 @ v1, K_ - So) @ R1; R2 = arco(R2 @ v2, F_ - K_) @ R2; Rm = ro @ R2
        loc[nb] = Rc.T @ R1; loc[na] = R1.T @ R2; loc[nm] = R2.T @ Rm; MAN[l_] = (Rm, F_)
        for i in range(5): loc[f'G_Plu_{l_}_{i + 1}'] = (R1 if i < 3 else R2).T @ PL[i] @ PLU0[l_, i]
    # el arco, la cuerda y la flecha
    Rl, Pl = MAN['L']; Rr, Pr = MAN['R']; vib = v['gvib']; te = v['gten']*v['gag'] + .30*vib; th = rad(14.3)*te; loc['Arco'] = eje_giro(S.W0, rad(v['ggira'])); loc['Arco_A'] = eje_giro(S0, -th); loc['Arco_B'] = eje_giro(S0, th); Ra, Pa = Rl @ loc['Arco'], Pl + Rl @ (REP['Arco'] - REP['G_Mano_L']); N0 = Pa + Ra @ (REP['Cuerda'] - REP['Arco'] - S.U0*(.045*E*vib)); gan = Pr + Rr @ ((S.PUN['R']['M'] - S.PUN['R']['W'])*E); N = N0*(1 - v['gag']) + gan*v['gag']; off['Cuerda'] = Ra.T @ (N - Pa) - (REP['Cuerda'] - REP['Arco'])
    fm = v['gflm']; Pf = N*(1 - fm) + gan*fm; u1 = uni(Pa - N) if np.linalg.norm(Pa - N) > 1e-4 else Rl @ S.U0; u2 = Rr @ S.MANO0['R'] @ uni(V(.10, .95, .35)); dr = uni(u1*(1 - fm) + u2*fm); loc['Flecha'] = Rc.T @ arco(Rl @ S.MANO0['L'] @ S.MANO0['L'].T @ Z, dr) @ (Rl @ np.eye(3)) if False else Rc.T @ arco(Z, dr); off['Flecha'] = Rc.T @ (Pf - Pc) - (REP['Flecha'] - REP['G_Pecho']); esc['Flecha'] = np.ones(3)*max(.01, v['gfl'])
    # las patas
    for l_, q in (('R', 1), ('L', -1)):
        n1, n2, n3 = f'G_Pata_{l_}_1', f'G_Pata_{l_}_2', f'G_Dedos_{l_}'; hp = Pb + Rb @ (REP[n1] - REP['Garza']); v1, v2 = REP[n2] - REP[n1], REP[n3] - REP[n2]; pd = v['gpies'][0 if q > 0 else 1]; F = FP + Ry @ (REP[n3] - A.PISO_N + np.array(pd, float)*E); Rm = Ry; al = v['gpata'] if q > 0 else v['gpatal']; vu = v['gvue']; K_, F_ = tramos(hp, F, hp + Rb @ V(q*.02, -.25, -.55), np.linalg.norm(v1), np.linalg.norm(v2)); R1 = arco(Rb @ v1, K_ - hp) @ Rb; R2 = arco(R1 @ v2, F_ - K_) @ R1
        for x, t1, t2, dd, Rx in ((al, V(-q*.08, -.12, 1), V(0, -1, -.24), 52, Rp), (vu, V(q*.05, -.42, -.90), V(0, -.16, -1), 74, Rb)):
            if x > 0: R1b = arco(Rb @ v1, Rx @ uni(t1)) @ Rb; R2b = arco(R1b @ v2, Rx @ uni(t2)) @ R1b; R1, R2, Rm = entre(R1, R1b, x), entre(R2, R2b, x), entre(Rm, Rx @ rx(rad(dd)), x)
        loc[n1] = Rb.T @ R1; loc[n2] = R1.T @ R2; loc[n3] = R2.T @ Rm
    cp = v['gcop']; loc['G_Cresta_1'] = rx(-rad(44*cp)); loc['G_Cresta_2'] = rx(-rad(16*cp)); loc['G_Cola'] = rx(-rad(30*(v['gala'] if np.isscalar(v['gala']) else max(v['gala'])))) @ ry(rad(v['gcola']))


_guardado = {}
def poses(c):
    if c not in _guardado: _guardado[c] = armar(c)
    return _guardado[c]
def animar(m, solo=None):
    for c in DURA:
        if solo and c not in solo: continue
        T, Q = poses(c); m.clip(c, T, lambda t, Q=Q, T=T: Q[min(len(Q) - 1, int(round(t/T*(len(Q) - 1))))], FPS)
    return m
def clase(n): return 'ojo_p' if n.endswith('_O') else 'pollo' if n.startswith('Pollo') else 'ojo' if 'Ojo' in n or 'Parpado' in n or n in ('Nariz', 'Lengua', 'Lengua_Punta') else 'garza' if n.startswith('G_') or n in ('Garza', 'Arco', 'Arco_A', 'Arco_B', 'Cuerda', 'Flecha') else 'nido' if n == 'Nido' else 'ciervo'
def liviana(AT, I, tabla):
    """La malla se separa en piezas sueltas (la piel, cada mechón, cada escama, cada ramita) y cada clase se simplifica a su medida. tabla: clase -> (error, ¿saca las muy chicas?)"""
    from aligera_piel import simplifica
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    P, J, W = AT['POSITION'], AT['JOINTS_0'], AT['WEIGHTS_0']; ip = np.unique(np.round(P*1e5).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); a = ip[I]; n = ip.max() + 1; nom = {i: h for h, i in A.IX.items()}; ks = ('ojo_p', 'pollo', 'ojo', 'garza', 'nido', 'ciervo')
    nc, co = connected_components(coo_matrix((np.ones(len(a)*2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 2]])), shape=(n, n)), directed=False); ct = co[a[:, 0]]; me = J[np.arange(len(J)), np.argmax(W, 1)]; K = np.array([ks.index(clase(nom[int(j)])) for j in me[I[:, 0]]]); M = np.zeros((nc, len(ks)), int); np.add.at(M, (ct, K), 1); cp = np.argmax(M, 1)[ct]
    return np.concatenate([I[cp == i].reshape(-1) if tabla.get(k) is None else simplifica(AT, I[cp == i].reshape(-1), tabla[k][0], (.15, .35, .02, .20) if tabla[k][0] > .002 else (.35, .55, .10, .30), poda=tabla[k][1]) for i, k in enumerate(ks)])
_malla = []
def malla(fresca=False):
    """[(la completa), (la de los celulares)]. Dibujarla tarda más de un minuto: se guarda en /tmp y se vuelve a hacer solo si cambió alguna de las herramientas que la dibujan. Aligerarla toma unos segundos."""
    if _malla and not fresca: return _malla
    import hashlib, glob
    from aligera_piel import simplifica
    k = hashlib.md5(b''.join(open(os.path.join(A.RAIZ, 'herramientas', f), 'rb').read() for f in ('astarco.py', 'saeta.py', 'arquero.py', 'carne.py', 'piel_suave.py'))).hexdigest()[:12]; f = f'/tmp/astarco_cruda_{k}.pkl'
    if os.path.exists(f) and not fresca: cruda = pickle.load(open(f, 'rb'))
    else: m = A.construir(); cruda = m._armar([n for n in m.orden if m.piezas[n]['caras']], A.IX); [os.remove(x) for x in glob.glob('/tmp/astarco_cruda_*.pkl')]; pickle.dump(cruda, open(f, 'wb'))
    P_, N_, C_, J_, W_, U_, V_, I_ = cruda; V_ = V_.copy(); V_[(J_[:, 0] == A.IX['Nido']) & (abs(V_[:, 1] - 4) < .1), 1] = 4.3          # la madera del nido no es asta: la savia no la enciende
    traba = np.isin(J_[:, 0], [i for n_, i in A.IX.items() if 'Ojo' in n_ or 'Parpado' in n_ or n_.endswith('_O')]) & (W_[:, 0] > 200); AT = dict(POSITION=P_, NORMAL=N_, COLOR_0=C_, JOINTS_0=J_, WEIGHTS_0=W_, TEXCOORD_0=U_, TEXCOORD_1=V_); I_ = simplifica(AT, I_.reshape(-1), .004, traba=traba).reshape(-1, 3); _malla.clear()
    for tb in (dict(ojo_p=(.0008, False)), dict(ojo_p=(.003, False), pollo=(.012, True), ojo=(.0015, False), garza=(.010, True), nido=(.038, True), ciervo=(.024, True))): u, inv = np.unique(liviana(AT, I_, tb), return_inverse=True); _malla.append(tuple(x[u] for x in (P_, N_, C_, J_, W_, U_, V_)) + (inv.reshape(-1, 3).astype(np.uint32),))
    return _malla
class Hecha(A.Esculpido):
    """Un modelo con la malla ya armada: solo pone huesos y clips."""
    ar = None
    def _armar(s, nombres, ix): return s.ar
def modelo(ar): m = Hecha('Astarco', 5); A.materiales(m); [m.pieza(n, *H[n]) for n in ORD]; m.ar = ar; m.piezas['Cuerpo']['caras'] = [None]; return m


if __name__ == '__main__':
    import time
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A.RAIZ, 'juego3d/mascotas/astarco/Astarco.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; alta, baja = malla(); print('malla', round(time.time() - t, 1)); m = modelo(alta); animar(m, solo); print('gestos', round(time.time() - t, 1))
    print(m.escribir_suave(sal, fps=FPS, otras=[('PielBaja', modelo(baja))] if not solo else []), sal, round(time.time() - t, 1), 's')
