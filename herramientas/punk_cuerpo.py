"""Hiena Punk: su guardia encorvada, sus caras, la cadena (una cuerda simulada con el candado en la punta) y Pelusa.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), grun (nariz arriba), lengua, cach,
ore = (hacia atrás, hacia afuera) por oreja, nariz (1 = olfatea), risa (1 = se ríe: sacude la mandíbula, los hombros y la cresta).
cresta: 1 abierta, 0 como siempre, -1 caída.   tinta = de qué color lleva las puntas y la lata (número de punk.TINTAS).   cola = (alto, lado).
Cadena: largo = bloques de cadena suelta. libre = 1: el candado cuelga y se mueve solo; 0: va donde diga «candado». desde = de dónde sale
(0 mano derecha, 1 mano izquierda, 2 la boca).  tensa = 1: la cadena va recta (un latigazo).  ve = 0: no se ve.
Pelusa: pu = (alto, giros), pcab, ala = cuánto abre las alas (0 a 1) por lado, vuelo = aletea (0 a 1), pico (0 a 1), pfel, pparp (párpado triste), pceja (1 enojo, -1 pena),
tene (1 = lleva el tenedor), pcres (1 = tiene cresta).
La patineta: tabla(...) la pone en el piso con las ruedas apoyadas; las ruedas giran solas con lo que avanza.
"""
import math
import numpy as np
from prismas import *
from marcial import *
import punk
from punk import CUE, HC, EC, TOE, A_J, GPIE, PLANTA, ATRAS, ESL, PASO_E, RR, TINTAS, cara_

NADA = lugar('raiz', (0, .6, .5), s=.002); NADAP = lugar('piso', (0, .05, .6), s=.002)
COSAS = dict(candado='Candado', lata='Lata', tabla='Tabla', pelusa='Pelusa', chicle='Chicle', chicle2='Chicle2', chcara='ChicleCara', cartel='Cartel', tapa='Tapa', hueso='Hueso', hueso0='Hueso0', hueso1='Hueso1', aviso='Aviso', siete='Siete', tacho='Tacho', bicho0='Bicho0', bicho1='Bicho1', bicho2='Bicho2', bicho3='Bicho3')
OBJETOS = tuple(COSAS); PISO = ('cartel', 'aviso', 'tacho', 'bicho0', 'bicho1', 'bicho2', 'bicho3'); ALTO_T = .092          # de las ruedas a la tabla
ESPALDA = lugar('Pecho', (-.012, .945, -.262), rz(math.radians(-38)) @ rx(math.radians(-90)) @ ry(math.radians(180)))          # cruzada en la espalda, con el cartel hacia afuera
HOMBRO = lugar('Pecho', (-.208, 1.172, -.006), (0, 8, 0))          # el lugar de Pelusa
def tabla(x=0.0, z=0.0, yaw=0.0, y=0.0, p=0.0, r=0.0, en='piso', s=1.0, arco=0.0):
    """La patineta en el piso. p = grados que levanta la punta (positivo), r = ladeo."""
    return lugar(en, (x, ALTO_T + y, z), (-p, yaw, r), s, arco=arco)
def pal(l, t=(0, .02), pose='agarra', **k): return None
SUELTA_D = mano((.300, .700, .150), 'raiz', (.15, -1, .45), (-1, .1, 0), 'puno', codo=(.9, -.4, -.5))          # la cadena cuelga del puño
LATA_I = mano((-.315, .800, .205), 'raiz', (-.30, .15, 1), (.95, 0, .3), 'agarra', codo=(-.9, -.6, -.4))
LATA0 = lugar('ManoI', (.006, .004, .014), (0, 0, 0))
GUARDIA = dict(cad=(0, -.045, -.030), cadg=(14, 0, 0), cin=(10, 0, 0), pec=(12, 0, 0), tw=10, cab=(4, 0, 0), pD=pie(.175, -.085, 18), pI=pie(-.165, .115, -14), mD=SUELTA_D, mI=LATA_I,
               up=(40, 40), lo=(36, 36), ceno=(8, 8), ceja=((-2, 8), (-2, 8)), mira=(0, 0), pup=(.9, .9), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, agua=0.0, boca=0.0, comis=(.4, .4), grun=0.0, lengua=0.0, cach=(.95, .95), ore=((0, 0), (0, 0)), nariz=0.0, risa=0.0,
               cresta=0.0, tinta=0.0, cola=(0, 0), largo=.50, libre=1.0, desde=0.0, tensa=0.0, ve=1.0, tapa_=1.0, pu=(0, 0, 0, 0), pcab=(0, 0, 0), ala=(0, 0), vuelo=0.0, pico=0.0, pfel=0.0, pparp=0.0, pceja=0.0, tene=1.0, pcres=0.0,
               **{k: (NADAP if k in PISO else NADA) for k in OBJETOS if k not in ('candado', 'lata', 'tabla', 'pelusa')}, candado=None, lata=LATA0, tabla=None, pelusa=None)
_c = lambda up, lo, ceno, al, an, pw=.9, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(38, 38, 8, -3, 9), alerta=_c(52, 50, 4, 5, 6, .74), enojo=_c(30, 30, 19, -12, 20, .72, grun=.4), furia=_c(32, 28, 22, -13, 24, .55, grun=1.0), concentra=_c(25, 26, 12, -8, 14, .70), sorpresa=_c(66, 60, 0, 14, -8, .74), susto=_c(70, 62, -4, 16, -18, .44), miedo=_c(56, 50, -12, 7, -26, .55), triste=_c(33, 48, -15, 3, -27, 1.28), llora=_c(22, 26, -17, 1, -31, 1.30, agua=1), emocion=_c(54, 54, -10, 9, -22, 1.45, agua=1),
             aburrido=_c(12, 38, 2, -7, 2, 1.0), astuto=_c(20, 27, 9, -9, 14, .85), tierno=_c(50, 50, -4, 9, -13, 1.40), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 10, -8, 1.2, feliz=1), dolor=_c(-14, 9, 6, -9, 24, grun=.5), normal=_c(43, 44, 2, 2, 2, 1.0), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), verguenza=_c(35, 50, -13, 8, -24, .85), orgullo=_c(16, 34, 0, 5, -5, .95), asco=_c(22, 14, 6, -5, 16, .8, grun=.8),
             esfuerzo=_c(12, 8, 15, -10, 19, .7, grun=.7), ilusion=_c(58, 56, -5, 13, -13, 1.48), loca=_c(60, 56, 10, 4, 14, .42), nervio=_c(60, 52, -6, 11, -16, .52), riepena=_c(24, 30, -14, 4, -28, 1.2, agua=1))

def cara(c, q, t):
    S = c.S; pon = c.pon; ri = float(q['risa']); ja = ri*abs(math.sin(t*math.pi*6)); b = float(q['boca'])*(1 - .55*min(1, ri)*(1 - abs(math.sin(t*math.pi*6)))); gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(24*le - 4*ja, 6*le*math.sin(t*9), 0), (0, -.004*le, .070*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    ol = float(q['nariz']); pon('Nariz', giro(-9*gr - 7*ol*math.sin(t*26), 0, 5*ol*math.sin(t*19)), (0, .006*gr + .0030*ol*math.sin(t*26) + .0010*math.sin(t*4.1), 0)); S['Nariz'] = np.ones(3)*(1 + .06*ol*math.sin(t*26) + .010*math.sin(t*2.7))
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.95, 0, .25), g*math.radians(34*co)), (0, .008*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .30*abs(co))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v)
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba - 5*ja)) @ eje_giro(o['fr'], math.radians(-g*(fu + 2*math.sin(t*1.7 + g)))))
    cr = float(q['cresta']); up, dn = max(0, cr), max(0, -cr); ti = int(round(float(q['tinta'])))
    for i in range(4):          # la cresta: abierta, como siempre o vencida para un lado
        gi[f'Cresta{i}'] = rz(math.radians(dn*(62 + 9*i) + 3*ja*(-1)**i)) @ rx(math.radians((-9, 0, 8, 6)[i]*up + 2*math.sin(t*2.1 + i)*.4)); S[f'Cresta{i}'] = np.array([1 + .16*up, 1 + .15*up - .12*dn, 1 + .06*up])
        for j, n in enumerate(TINTAS): S[f'Punta{i}_{n}'] = np.ones(3)*(1.0 if j == ti else .002)
    al, la = (float(x) for x in q['cola'])
    for i in range(4): gi[f'Cola{i}'] = giro((34 if al > 0 else 26)*al*(1.2 if i == 0 else .9), 0, (la*20 + 5*math.sin(t*3.1 - i*.8))*(1 if i else .6))

def _otra_vez(c, raiz):
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)

from leon_alba_clips import mezcla_giro
# ------------------------------------------------------------------------------ la cadena: una cuerda con peso
NC = 22          # puntos de la cuerda
def _cuerda(c, q, t):
    """Simula la cadena entre la mano y el candado. Con libre = 1 el candado es el peso de la punta; con 0 va donde lo pusieron."""
    e = getattr(c, 'cad', None); L = max(.10, float(q['largo'])); li = lim(float(q['libre'])); te = lim(float(q['tensa'])); d = int(round(float(q['desde'])))
    a = (c.espacio('ManoD')[1]((0, 0, 0)) if d == 0 else c.espacio('ManoI')[1]((0, 0, 0)) if d == 1 else c.espacio('Mandibula')[1](V(0, 1.290, .300))); T = c.pos['Candado'].copy(); seg = L/(NC - 1)
    if e is None: P = np.array([a - Y*L*k/(NC - 1) for k in range(NC)]); e = c.cad = dict(P=P, U=np.zeros_like(P), t=t, li=1.0, n=V(0, 0, 1), T=T)
    dt = t - e['t']; dt = dt if 1e-4 < dt < .05 else e.get('dt', 1/90); e['dt'], e['t'] = dt, t; P, U = e['P'], e['U']
    if li > .5 and e['li'] <= .5: U[-1] = (T - e['T'])/dt*.7          # lo suelta con la velocidad que traía
    e['li'], e['T'] = li, T.copy(); w = np.full(NC, 1.0); w[0] = 0; w[-1] = .16 if li > .5 else 0; n = 3; h = dt/n; pel = [(c.pos['Pecho'] + c.W['Pecho'] @ V(0, .10, 0), c.pos['Cadera'] - Y*.05, .185), (c.pos['Cabeza'] + c.W['Cabeza'] @ (HC - CUE), c.pos['Cabeza'] + c.W['Cabeza'] @ (HC - CUE + V(0, -.04, .16)), .17)]
    for _ in range(n):
        A = P.copy(); U[:, 1] -= 11.0*h; U *= math.exp(-h*(1.6 + 3.0*(1 - li))); P = P + U*h*w[:, None]**.01*(w > 0)[:, None]; P[0] = a
        if li <= .5: P[-1] = T
        for _k in range(26):
            D = P[1:] - P[:-1]; l = np.maximum(1e-9, np.linalg.norm(D, axis=1))
            for par in (0, 1):
                i = np.arange(par, NC - 1, 2); D = P[i + 1] - P[i]; l = np.maximum(1e-9, np.linalg.norm(D, axis=1)); s_ = w[i] + w[i + 1]; k = np.where(l > seg, (l - seg)/l/np.maximum(s_, 1e-9), 0)[:, None]*D; P[i] += k*w[i][:, None]; P[i + 1] -= k*w[i + 1][:, None]
        for (p0, p1, r) in pel:          # no atraviesa el cuerpo ni la cabeza
            ab = p1 - p0; u = np.clip(((P - p0) @ ab)/max(1e-9, float(ab @ ab)), 0, 1); q_ = P - p0 - u[:, None]*ab; m_ = np.linalg.norm(q_, axis=1); mal = (m_ < r) & (w > 0); mal[-1] = mal[-1] and li > .5; P[mal] += (q_*(np.maximum(0, r - m_)/np.maximum(m_, 1e-6))[:, None])[mal]
        P[:, 1] = np.maximum(P[:, 1], .024); fr = P[:, 1] < .03; U = (P - A)/h; U[fr] *= .80; U = np.clip(U, -26, 26)
    if li > .5: P[-1][1] = max(P[-1][1], .05)
    if te > .001:          # un latigazo: la cuerda se estira hacia la recta
        R_ = a + (P[-1] - a)*np.linspace(0, 1, NC)[:, None]; P = P*(1 - te*.85) + R_*te*.85
    e['P'], e['U'] = P, U; return P

def _candado(c, P, t):
    """Hacia dónde apunta el candado: sigue a la cadena, pero en el piso se acuesta o se para, nunca queda en el aire."""
    e = c.cad; b = uni(P[-1] - P[-3]); y = P[-1][1]; o = e.get('pc', P[-1]); dt = max(1e-3, e.get('dt', 1/90)); v = float(np.linalg.norm(P[-1] - o))/dt; e['pc'] = P[-1].copy(); h = V(b[0], 0, b[2]); l = float(np.linalg.norm(h)); h = h/l if l > .05 else e.get('ph', V(0, 0, 1)); h = uni(e.get('ph', h) + (h - e.get('ph', h))*.22 + V(1e-5, 0, 0)); e['ph'] = h
    if float(c.q_li if hasattr(c, 'q_li') else 1) <= .5 and v > 2: f = lim((v - 2)/3); b = uni(b*(1 - f) + uni(P[-1] - P[0])*f + V(1e-4, 0, 0))          # lanzado, tira hacia afuera y pega con el cuerpo
    k = lim((.40 - y)/.12)*lim(1.6 - v/1.2); yy = -lim((y - .045)/.200); r = h*math.sqrt(max(0, 1 - yy*yy)) + Y*yy; b = uni(b*(1 - k) + r*k + V(1e-4, 0, 0)); m_ = -lim(y/.235, 0, 1)
    if b[1] < m_ and y < .24: b = uni(h*math.sqrt(1 - m_*m_ + 1e-6) + Y*m_)          # no se mete en el piso
    a = e.get('pb', b); a = uni(a + (b - a)*min(1, dt*34)); a = uni(V(a[0], 0, a[2])*(math.sqrt(1 - m_*m_ + 1e-6)/max(1e-3, math.hypot(a[0], a[2]))) + Y*m_) if a[1] < m_ else a; e['pb'] = a; R = lleva(Y, -a) @ ry(math.radians(20)); q = lim((.20 - y)/.12)*lim(1 - abs(a[1])*1.4)
    if q > .01: x_ = uni(np.cross(-a, Y if abs(a[1]) < .95 else Z)); R = mezcla_giro(R, np.column_stack([x_, -a, np.cross(x_, -a)]), q)
    return R
def extra(c, q, t):
    """La cadena eslabón por eslabón, la lata, las ruedas, la hombrera, la falda y Pelusa."""
    S, m, W, pos = c.S, c.m, c.W, c.pos; ti = int(round(float(q['tinta']))); ve = float(q['ve'])*c.vis
    P = _cuerda(c, q, t); D = np.linalg.norm(np.diff(P, axis=0), axis=1); ac = np.concatenate([[0], np.cumsum(D)]); Lt = float(ac[-1]); n_ = min(ESL, max(1, int(round(float(q['largo'])/PASO_E)))); est = Lt/max(.05, n_*PASO_E); no = c.cad['n']; pt = lambda s: np.array([np.interp(s, ac, P[:, j]) for j in range(3)])
    for k in range(ESL):
        n = f'Eslabon{k}'
        if k >= n_ or ve < .1: W[n], pos[n], S[n] = I3, P[0].copy(), np.ones(3)*.002; continue
        a, b = pt(Lt*k/n_), pt(Lt*(k + 1)/n_); d = b - a; l = float(np.linalg.norm(d)); d = d/l if l > 1e-6 else -Y; no = no - d*float(no @ d); l_ = float(np.linalg.norm(no)); no = no/l_ if l_ > 1e-4 else uni(np.cross(d, X)); c.cad['n'] = no if k == 0 else c.cad['n']; W[n] = np.column_stack([np.cross(no, d), no, d]); pos[n] = (a + b)/2; S[n] = np.array([1, 1, lim(est, .9, 1.35)])*ve
    c.q_li = q['libre']; W['Candado'] = _candado(c, P, t); pos['Candado'] = P[-1].copy(); S['Candado'] = np.ones(3)*max(.002, ve)
    for n in TINTAS: c.pon('Lata_' + n); S['Lata_' + n] = np.ones(3)*(1.0 if TINTAS[ti] == n else .002)
    # las ruedas giran con lo que avanza la patineta
    R, p = W['Tabla'], pos['Tabla']; an = getattr(c, 'rueda', (0.0, p.copy(), t)); v = float((p - an[1]) @ (R @ Z)); v = 0.0 if abs(v) > .4 else v; a = an[0] + v/RR; c.rueda = (a, p.copy(), t)
    for i in (0, 1): c.pon(f'Rueda{i}', rx(a))
    Rp = W['Pecho']; Rb = W['BrazoD']; c.pon('Hombrera'); W['Hombrera'] = mezcla_giro(Rp, Rb, .45); [c.pon(h) for h in m.orden if m.piezas[h]['padre'] == 'Hombrera']
    n = 'Pelusa'; y, *g = q['pu']; R, p = W[n], pos[n]; W[n], pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); vu = float(q['vuelo']); f = math.sin(t*TAU*4.5); ti_ = S[n][0]
    c.pon('PeCuerpo', giro(24*vu, 0, 0), (0, .003*math.sin(t*5.2)*(1 - vu) - .018*vu*f, 0)); c.pon('PeCuello', giro(-14*vu, 0, 0)); c.pon('PeCabeza', giro(*q['pcab']) @ giro(-8*vu, 0, 0)); c.pon('PePico', giro(34*float(q['pico']), 0, 0)); h = float(q['pfel']); ce = float(q['pceja']); pr = float(q['pparp'])
    for i, (l, s) in enumerate(LADO):
        c.pon('PeOjo' + l); S['PeOjo' + l] = np.ones(3)*(1 if h < .5 else .002); c.pon('PeFeliz' + l); S['PeFeliz' + l] = np.ones(3)*max(.002, h if h >= .5 else .002); c.pon('PeParp' + l, rx(math.radians(-62 + 62*pr))); S['PeParp' + l] = np.ones(3)*(1.0 if pr > .05 and h < .5 else .002); c.pon('PeCeja' + l, rz(math.radians(s*26*ce)), (0, -.004*max(0, ce) + .004*max(0, -ce), 0))
        a = float(q['ala'][i]); ab = 12 + 88*max(a, vu*.75) + 52*vu*f; c.pon('PeAla' + l, rz(math.radians(s*ab)) @ rx(math.radians(-14*vu))); c.pon('PeMano' + l, rz(math.radians(s*(-18*max(a, vu) + 30*vu*math.sin(t*TAU*4.5 - 1.1))))); S['PeAla' + l] = np.array([1, 1 + .35*max(a, vu), 1 + .35*max(a, vu)]); c.pon('PePata' + l, giro(58*vu + 6*vu*math.sin(t*9 + i), 0, 0))
    te = float(q['tene']); cr = float(q['pcres']); c.pon('PeTenedor', rz(math.radians(3*math.sin(t*3)))); S['PeTenedor'] = np.ones(3)*max(.002, te); c.pon('PeCresta'); S['PeCresta'] = np.array([1, 1, 1])*max(.002, cr)
    for h_ in m.familia['Pelusa']:
        if h_ not in W: c.pon(h_)

def falda_(c):
    """Los paños siguen a los muslos: adelante y atrás se levantan con la pierna que los empuja."""
    gi = c.gira; R = c.W['Cadera'].T; v = {l: R @ uni(c.W['Muslo' + l] @ (c.P['Pierna' + l] - c.P['Muslo' + l])) for l in 'DI'}; av = {l: math.degrees(math.atan2(v[l][2], -v[l][1])) for l in 'DI'}; fu = {l: math.degrees(math.atan2(v[l][0]*(1 if l == 'D' else -1), -v[l][1])) for l in 'DI'}
    gi['FaldaF'] = rx(math.radians(-lim(max(av.values()) - 26, 0, 78)*.92)); gi['FaldaT'] = rx(math.radians(lim(-min(av.values()) - 4, 0, 60)*.8))
    for l, s in LADO: gi['Falda' + l] = rz(math.radians(s*lim(fu[l] - 8, 0, 60)*.8)) @ rx(math.radians(-lim(av[l] - 24, -30, 60)*.42))
def extra_(c, q, t): falda_(c); extra(c, q, t)

def montar(m):
    m.raiz = 'Hiena'; m.objetos = dict(COSAS); m.casa = dict({k: (NADAP if k in PISO else NADA) for k in COSAS}, candado=lugar('ManoD', (0, -.4, 0)), lata=LATA0, tabla=ESPALDA, pelusa=HOMBRO)
    m.cara, m.extra = cara, extra_; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], PLANTA, ATRAS - .02, GPIE; m.apoya = ['Cadera', 'Cintura', 'Pecho', 'Cabeza', 'Nariz', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI', 'PuntaD', 'PuntaI']
    m.cuelga = [(f'Cresta{i}', 4.6 - .2*i, .55, 12, .12, .0) for i in range(4)] + [('FaldaF', 3.4, .50, 40, .7, .05), ('FaldaT', 3.2, .50, 40, .9, .05), ('FaldaD', 3.3, .50, 30, .7, .05), ('FaldaI', 3.3, .50, 30, .7, .05), ('Cinta0', 2.6, .28, 70, 1.3, .12), ('Cinta1', 2.9, .28, 70, 1.3, .12), ('PatillaD', 3.4, .40, 14, .5, .05), ('PatillaI', 3.2, .40, 14, .5, .05)] + [(f'Cola{i}', 3.8 - .2*i, .75, 34, .6, .06) for i in range(4)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Pelusa': fam('Pelusa')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m
