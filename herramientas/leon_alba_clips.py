"""Animaciones del León del Alba: esqueleto de felino, posturas por clip e inercia de todo lo que cuelga.

1. Cada clip es una función pose(t): qué hace el cuerpo (medidas del mundo, grados).
2. Esqueleto.resolver() la convierte en giros por pieza: las zarpas se plantan donde uno dice (cinemática inversa) y el cuerpo sube,
   baja y se inclina sin que patinen. La columna se dobla en dos partes (cintura y grupa) y las paletas suben con cada paso.
3. Inercia simula con resortes lo que no se mueve por músculo: melena, cola, orejas, panza y los rayos del sol. Así todo llega un
   poco tarde y se pasa de largo, como en un animal de verdad, y nada atraviesa el piso.

    cuerpo=(x, y, z)  giro=(cabeceo, lados, ladeo)   pecho y todo lo que cuelga de él (cabeceo positivo = hacia abajo)
    grupa = (cabeceo, lados, ladeo)                  se reparte entre cintura y cadera; cintura= lo fija aparte. Cabeceo positivo levanta
                                                     las ancas (columna estirada); negativo las mete abajo (columna encorvada)
    cuello, cabeza = (cabeceo, lados, ladeo)         boca = grados que abre
    hombros = {'D': (sube, adelante), 'I': ...}      respira = aire en las costillas (0 a 1)
    patas = {'FD': pata(...), 'FI', 'TD', 'TI'}      F delantera, T trasera; D es +x
    cola = (sube, lados, onda, fase)                 cola_fuerza = 1 firme, 0 floja
    melena = (amplitud, fase, abre)                  rayos = (abre, sube, escala, inclina)
    cadera = (x, y, z)                               corre la cadera y deja que el cuerpo gire alrededor (para pararse en dos patas); reemplaza a cuerpo
    libre = función(inercia, dt, o, W, pos)          último retoque con todo ya resuelto en el mundo (rayos que vuelan, luz que apunta)
Los clips no traen desplazamiento: al león lo mueve el juego.
"""
import math
import numpy as np
from prismas import *

TAU = 2*math.pi
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))
def campana(t, c, a): return max(0.0, 1 - abs(t - c)/a)**1.5 if abs(t - c) < a else 0.0          # golpecito suave alrededor de c
def sale_(k): k = min(1, max(0, k)); return 1 - (1 - k)**3

def pata(x=0.0, y=0.0, z=0.0, talon=0.0, giro_=0.0, cana=0.0, dedos=None, inclina=0.0, suelto=0.0, cuelga=(20, 0, .85), pie=20.0):
    """x, y, z: cuánto se corre la zarpa; talon: grados que levanta el talón con los dedos en el suelo; cana: giro extra de la caña
    trasera; inclina: giro libre de la zarpa en el aire (positivo = dedos abajo). suelto (0 a 1): deja el piso y sigue al cuerpo,
    con cuelga = (grados hacia adelante, grados hacia +x, largo) y la zarpa doblada pie grados."""
    return dict(x=x, y=y, z=z, talon=talon, giro=giro_, cana=cana, dedos=dedos, inclina=inclina, suelto=suelto, cuelga=cuelga, pie=pie)

POSTURA = dict(FD=pata(.01, 0, .13), FI=pata(-.01, 0, -.11), TD=pata(.02, 0, -.20, 8), TI=pata(-.02, 0, .12))
BASE = dict(cuerpo=(0, -.05, 0), giro=(0, 0, 0), grupa=(0, 0, 0), cintura=None, cuello=(-5, 0, 0), cabeza=(4, 0, 0), boca=0.0, patas=POSTURA, hombros=dict(D=(0, 0), I=(0, 0)), respira=0.3,
            cola=(0, 0, 6, 0), cola_fuerza=1.0, melena=(1.6, 0, 0), rayos=(0, 0, 1.0, 0), arco=1.0, orejas=(0, 0), parpado=0.0, mirada=1.0, furia=0.0, motas=1.0, fx={}, mundo=False, caen=None, viento=0.0)

def con(**k):
    p = dict(BASE); p.update(k); return p

def cuat_mat(q):
    x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
def mezcla_giro(A, B, f):
    if f <= 0: return A
    if f >= 1: return B
    a, b = cuat(A), cuat(B); d = float(np.dot(a, b))
    if d < 0: b, d = -b, -d
    if d > .9995: q = a + (b - a)*f; return cuat_mat(q/np.linalg.norm(q))
    th = math.acos(d); return cuat_mat((math.sin((1 - f)*th)*a + math.sin(f*th)*b)/math.sin(th))
def lleva(a, b):
    """Giro más corto que lleva la dirección a hasta b."""
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -.9999: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K/(1 + c)


class Esqueleto:
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.padre = {n: m.piezas[n]['padre'] for n in m.orden}
        s.mel = [n for n in m.orden if n.startswith('Melena')]; s.rayos = [n for n in m.orden if n.startswith('Rayo') and n != 'Rayos']
        s.motas = [n for n in m.orden if n.startswith('Mota')]; s.fx = [n for n in m.orden if n.startswith('Fx')]
        c = s.P['Rayos']; s.dir_rayo = {n: uni(s.P[n] - c) for n in s.rayos}

    @staticmethod
    def _marco(d, lat):
        d = uni(d); l = uni(lat - d*np.dot(lat, d)); return np.column_stack([l, d, np.cross(l, d)])

    @staticmethod
    def _dos(S, T, a, b, polo):
        d = T - S; D = float(np.linalg.norm(d)); u = d/max(D, 1e-6); D = min(D, (a + b)*.9985); D = max(D, abs(a - b) + .02)
        x = (a*a - b*b + D*D)/(2*D); h = math.sqrt(max(0.0, a*a - x*x)); q = uni(polo - u*np.dot(polo, u)); return S + u*x + q*h, S + u*D

    def resolver(s, p, t=0.0, T=1.0):
        """Devuelve los giros por pieza y, aparte, el giro y la posición de cada pieza en el mundo (los usa Inercia)."""
        P, o = s.P, {}; W, pos = {None: np.eye(3)}, {None: np.zeros(3)}
        def poner(n, R, dt=None):
            o[n] = dict(r=R); pa = s.padre[n]; d = P[n] - (P[pa] if pa else 0)
            if dt is not None: dt = np.asarray(dt, float); o[n]['t'] = dt; d = d + dt
            W[n] = W[pa] @ R; pos[n] = pos[pa] + W[pa] @ d
        cu = p['cuerpo']; rz = p.get('raiz'); poner('Leon_del_Alba', rz[1] if rz else np.eye(3), rz[0] if rz else None)          # raiz = (corrimiento, matriz de giro)
        g = p['grupa']; ci = p['cintura'] if p['cintura'] is not None else tuple(q*.5 for q in g); gr = g if p['cintura'] is not None else ci
        if p.get('cadera') is not None:
            R1 = giro(*p['giro']); R2 = R1 @ giro(*ci); R3 = R2 @ giro(*gr); h = (P['MusloTraseraD'] + P['MusloTraseraI'])/2
            cu = h + np.asarray(p['cadera'], float) - (P['Lomo'] + R1 @ (P['Cintura'] - P['Lomo']) + R2 @ (P['Grupa'] - P['Cintura']) + R3 @ (h - P['Grupa']))
        poner('Lomo', giro(*p['giro']), cu); poner('Cintura', giro(*ci)); poner('Grupa', giro(*gr)); poner('Cuello', giro(*p['cuello'])); poner('Cabeza', giro(*p['cabeza'])); poner('Mandibula', giro(x=p['boca']))
        # ---- patas
        R0, r0 = (np.eye(3), np.zeros(3)) if p['mundo'] else (W['Leon_del_Alba'], pos['Leon_del_Alba']); X_ = np.array([1.0, 0, 0])
        for l, sg in (('D', 1), ('I', -1)):
            hs, hz = p['hombros'][l]; poner('Hombro' + l, giro(x=-hz*95, z=-sg*hs*40), (-sg*hs*.25, hs, hz))
            for tipo in 'FT':
                q = p['patas'][tipo + l]; ta = math.radians(q['talon']); tr = 'Lomo' if tipo == 'F' else 'Grupa'; base = W[tr]; lat = base @ X_
                if tipo == 'F': nn = ('MusloFrente' + l, 'TibiaFrente' + l, 'PieFrente' + l, 'Garra' + l); largo = .33; raiz = 'Hombro' + l
                else: nn = ('MusloTrasera' + l, 'TibiaTrasera' + l, 'CanaTrasera' + l, 'PieTrasera' + l, 'GarraTrasera' + l); largo = .31; raiz = 'Grupa'
                tgt = R0 @ (P[nn[-2]] + np.array([q['x'], q['y'] + math.sin(ta)*largo, q['z'] + (1 - math.cos(ta))*largo])) + r0
                Rz = R0 @ giro(x=q['talon'] + q['inclina'], y=q['giro']); S = pos[raiz] + W[raiz] @ (P[nn[0]] - P[raiz]); w = min(1.0, max(0.0, q['suelto']))
                tramos = [P[nn[i + 1]] - P[nn[i]] for i in range(len(nn) - 2)]; total = sum(np.linalg.norm(x) for x in tramos)
                if w > 0:                                                        # suelta: cuelga del cuerpo, con las coyunturas dobladas
                    al, be, k = q['cuelga']; a_, b_ = math.radians(al), math.radians(be); v = base @ np.array([math.cos(a_)*math.sin(b_), -math.cos(a_)*math.cos(b_), math.sin(a_)])
                    tgt = tgt*(1 - w) + (S + v*total*k)*w; Rl = base @ rz_(b_); Rz = mezcla_giro(Rz, Rl @ giro(x=-al + q['pie']), w)
                if tipo == 'F':
                    a, b = tramos; E, F = s._dos(S, tgt, np.linalg.norm(a), np.linalg.norm(b), base @ np.array([0, -0.30, -1.0]))
                    RA = s._marco(E - S, lat) @ s._marco(a, X_).T; RB = s._marco(F - E, lat) @ s._marco(b, X_).T
                    poner(nn[0], W[raiz].T @ RA); poner(nn[1], RA.T @ RB); poner(nn[2], RB.T @ Rz)
                else:
                    a, b, c = tramos; RC = R0 @ giro(x=q['cana'] + q['talon']*.55)
                    if w > 0: RC = mezcla_giro(RC, Rl @ giro(x=-al + 26), w)
                    K = tgt - RC @ c; E, F = s._dos(S, K, np.linalg.norm(a), np.linalg.norm(b), base @ np.array([0, -0.55, 1.0]))          # la rodilla mira adelante y abajo: si no, con la zarpa atrás se da vuelta hacia el lomo
                    RA = s._marco(E - S, lat) @ s._marco(a, X_).T; RB = s._marco(F - E, lat) @ s._marco(b, X_).T
                    if np.linalg.norm(F - K) > 1e-3: RC = s._marco(uni(tgt - F), lat) @ s._marco(c, X_).T          # no alcanza: la caña apunta a la zarpa
                    poner(nn[0], W[raiz].T @ RA); poner(nn[1], RA.T @ RB); poner(nn[2], RB.T @ RC); poner(nn[3], RC.T @ Rz)
                o[nn[-1]] = dict(r=giro(x=q['dedos'] if q['dedos'] is not None else -q['talon']*.95 + 12*w))
        # ---- respiración: se llenan las costillas y después la panza
        b = p['respira']; o['Costillas'] = dict(s=(1 + .030*b, 1 + .016*b, 1.0)); s.panza = (1 + .022*b, 1 + .026*b)
        # ---- cola: base y onda que corre hacia la punta (la inercia la suelta)
        up, la, on, fa = p['cola']
        for i in range(8):
            k = i/7; o[f'Cola{i}'] = dict(r=giro(x=up*(.35 if i else 1) + on*.20*math.sin(TAU*(fa*2 - k*.7)) - (2 if i > 4 else 0), y=la*(.5 if i else 1) + on*(.5 + k)*math.sin(TAU*(fa - k*.62))))
        o['Mecha'] = dict(r=giro(x=on*.9*math.sin(TAU*(fa*2 - .85)), y=on*1.6*math.sin(TAU*(fa - .74))), s=(1 + .05*math.sin(TAU*(fa*3)))*p.get('llama', 1.0))
        # ---- melena: aire que corre por los anillos; se abre al rugir y acompaña a las paletas
        am, fm, ab = p['melena'][:3]
        for n in s.mel:
            r, sc = int(n[6]), n[7]; w = am*math.sin(TAU*(fm - r*.11 + (.13 if sc in 'DI' else 0))); w2 = am*.7*math.sin(TAU*(fm - r*.11 + .3)); q = .5 + .18*r; dt = np.zeros(3)
            if sc == 'S': g_ = (w*q + ab*.9, w2*.4, 0)
            elif sc == 'B': g_ = (-w*q*.8 - ab*.6, w2*.4, 0)
            else:
                sg = 1 if sc == 'D' else -1; g_ = (w2*.3, -sg*ab*.9 + sg*w*.5, sg*w*q)
                if r >= 4: hs, hz = p['hombros'][sc]; dt = np.array([sg*max(0, hs)*.35, hs*.75, hz*.45]); g_ = (g_[0], g_[1], g_[2] + sg*hs*30)
            o[n] = dict(r=giro(*g_), t=dt, s=np.ones(3)*(1 + ab*.0045))
        o['Pechera'] = dict(r=giro(x=am*.5*math.sin(TAU*(fm - .6)) - ab*.35))
        # ---- sol, orejas, párpados, corazón
        ra, rs, re, inc = p['rayos']
        o['Rayos'] = dict(r=giro(x=ra*7 - inc + .8*seno(t, T)), t=(0, .02*seno(t, T, .1) + rs, 0), s=max(.002, re)); o['Arco'] = dict(s=max(.002, p['arco']))
        for i, n in enumerate(sorted(s.rayos, key=lambda n: int(n[4:]))):
            o[n] = dict(t=s.dir_rayo[n]*(.022*math.sin(TAU*(t/T + i*.21)) + ra*(.30 if i % 2 == 0 else .16)), s=np.array([1, 1, 1])*(1 + ra*.28))
        o['SolPecho'] = dict(s=(1 + .025*seno(t, T, .2) + ra*.16)*(.4 + .6*p['arco']))
        o['OrejaD'] = dict(r=giro(y=p['orejas'][0], x=-abs(p['orejas'][0])*.3)); o['OrejaI'] = dict(r=giro(y=-p['orejas'][1], x=-abs(p['orejas'][1])*.3))
        e = min(1, p['parpado'])
        for l in 'DI': o['Parpado' + l] = dict(r=s.m.parpados[l], s=.002 if e < .04 else (1, e, 1))
        # ---- ojos: luz blanca que late apenas; «Furia» la tapa cuando ataca
        for l in 'DI': o['Ojo' + l] = dict(s=max(.002, p['mirada']*(1 + .035*math.sin(TAU*(3*t/T + .1))))); o['Furia' + l] = dict(s=max(.002, p['furia']))
        # ---- motas de luz que suben alrededor (vueltas enteras: calzan en el bucle)
        for i, n in enumerate(s.motas):
            u = (t/T + i*.618) % 1.0; a = TAU*(i*.382) + u*1.2; f = p['motas']*math.sin(math.pi*u)
            o[n] = dict(t=(.16*math.cos(a), 1.15*u, .16*math.sin(a)), r=giro(y=u*220, x=u*90), s=max(.002, f))
        for n in s.fx: o[n] = dict(s=.002)
        for n, v in p['fx'].items(): o[n] = v
        return o, W, pos


def rz_(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


# ------------------------------------------------------------------------------ inercia
class Inercia:
    """Resortes para lo que cuelga. Cada pieza es una punta de masa atada a su giro: se atrasa cuando el cuerpo acelera, se pasa de
    largo cuando frena, cae con su peso si el cuerpo se inclina, y no baja del piso."""
    DT = 1/240
    def __init__(s, e):
        s.e = e; P, m = e.P, e.m
        def punta(n):
            V_ = np.concatenate([f[0] for f in m.piezas[n]['caras']]) - P[n]; d = np.linalg.norm(V_, axis=1); v = V_[d > np.percentile(d, 70)].mean(0); return v
        L = [(n, punta(n), (3.3 - .20*int(n[6])), .30, 30, 3.2, 3.5, .10) for n in e.mel] + [(n, punta(n), 3.2 - .12*int(n[5]), .30, 9, 2.4, .8, .06) for n in m.orden if n.startswith('Manto')] + [('Pechera', punta('Pechera'), 2.6, .32, 26, 3.0, 3.0, .10), ('OrejaD', punta('OrejaD'), 7.0, .34, 32, .5, .5, .05), ('OrejaI', punta('OrejaI'), 7.0, .34, 32, .5, .5, .05)]
        s.gr = s._grupo(L); s.ra = s._grupo([(n, e.dir_rayo[n]*1.0, 1.7 + .13*(i % 4), .30, 10, 1.0, 0, .05) for i, n in enumerate(e.rayos)]); s.hal = s._grupo([('Rayos', np.array([0, 1.2, -.7]), 1.5, .42, 15, 1.2, 0, .05)])
        nn = [f'Cola{i}' for i in range(8)] + ['Mecha']; s.cola = []
        for i, n in enumerate(nn): v = (P[nn[i + 1]] - P[n]) if i < 8 else punta('Mecha')*.8; s.cola.append((n, v, 4.6 - .30*i, .55, .165 - .009*i if i < 8 else .30))
        s.reinicia()

    @staticmethod
    def _grupo(L):
        n, v, hz, ze, lim, aire, peso, r = zip(*L); v = np.array(v, float); om = TAU*np.array(hz); return dict(n=n, v=v, L=np.linalg.norm(v, axis=1), k=om**2, c=2*np.array(ze)*om, lim=np.radians(lim), aire=np.array(aire, float), peso=np.array(peso, float), r=np.array(r, float), q=None, u=None, q0=None)
    def reinicia(s):
        for g in (s.gr, s.ra, s.hal): g['q'] = None
        s.cq = None; s.py, s.pv, s.cy, s.cv = 0.0, 0.0, None, 0.0; s.libres = {}

    def _paso(s, g, Wp, x, R, viento, dt):
        """Un paso de un grupo de puntas: Wp giro del padre, x pivote, R giro propio pedido. Devuelve el giro corregido en el mundo."""
        Wt = np.einsum('nij,njk->nik', Wp, R); d = np.einsum('nij,nj->ni', Wt, g['v']); qt = x + d
        if g['q'] is None: g['q'], g['u'], g['q0'] = qt.copy(), np.zeros_like(qt), qt.copy()
        ut = (qt - g['q0'])/dt; g['q0'] = qt.copy(); G = np.array([0, -9.0, 0]); pe = (G - np.einsum('nij,j->ni', Wt, G))*g['peso'][:, None]
        a = (qt - g['q'])*g['k'][:, None] + (ut - g['u'])*g['c'][:, None] + (viento - g['u'])*g['aire'][:, None] + pe
        u = g['u'] + a*dt; q = g['q'] + u*dt; w = q - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]
        dn = d/g['L'][:, None]; wn = w/g['L'][:, None]; co = np.clip((dn*wn).sum(1), -1, 1); an = np.arccos(co); ma = an > g['lim']          # tope
        if ma.any():
            ej = wn - dn*co[:, None]; ej /= np.maximum(1e-9, np.linalg.norm(ej, axis=1, keepdims=True)); wl = dn*np.cos(g['lim'])[:, None] + ej*np.sin(g['lim'])[:, None]; w[ma] = (wl*g['L'][:, None])[ma]
        q2 = x + w; b = q2[:, 1] < g['r']
        if b.any(): q2[b, 1] = g['r'][b]; w = q2 - x; w *= (g['L']/np.maximum(1e-9, np.linalg.norm(w, axis=1)))[:, None]; q2 = x + w
        g['u'] = (q2 - g['q'])/dt; g['u'][b] *= .7; g['q'] = q2
        return [lleva(d[i], w[i]) @ Wt[i] for i in range(len(w))]

    def paso(s, p, t, T, dt):
        """Resuelve la postura de p y le suma la inercia de este instante. Devuelve los giros por pieza."""
        e = s.e; P, pad = e.P, e.padre; o, W, pos = e.resolver(p, t, T); vi = np.array([0, 0, -p['viento']]); n_ = max(1, int(round(dt/s.DT))); h = dt/n_
        def piv(n): pa = pad[n]; return pos[pa] + W[pa] @ (P[n] - P[pa] + (np.asarray(o[n]['t'], float) if n in o and 't' in o[n] else 0))
        def corre(g):
            Wp = np.array([W[pad[n]] for n in g['n']]); x = np.array([piv(n) for n in g['n']]); R = np.array([o.get(n, {}).get('r', np.eye(3)) for n in g['n']])
            for _ in range(n_): Wn = s._paso(g, Wp, x, R, vi, h)
            for n, q, a in zip(g['n'], Wn, x): W[n] = q; pos[n] = a; o.setdefault(n, {})['r'] = W[pad[n]].T @ q
        corre(s.gr); corre(s.hal); corre(s.ra)
        # cola: cada coyuntura busca su lugar en la cola que pide el clip, más floja hacia la punta, y el largo se conserva
        fz = p['cola_fuerza']; G = np.array([0, -9.0, 0]); pa = pad['Cola0']; x0 = pos[pa] + W[pa] @ (P['Cola0'] - P[pa]); Wt, X_, A = [], [x0], W[pa]
        for n, v, *_ in s.cola: A = A @ o[n]['r']; Wt.append(A); X_.append(X_[-1] + A @ v)
        if s.cq is None: s.cq = [x.copy() for x in X_[1:]]; s.c0 = [x.copy() for x in X_[1:]]; s.cu = [np.zeros(3)]*9
        ut = [(X_[i + 1] - s.c0[i])/dt for i in range(9)]; s.c0 = [x.copy() for x in X_[1:]]
        for _ in range(n_):
            ant = x0; du = uni(W[pa] @ np.array([0, -.15, -1.0]))
            for i, (n, v, hz, ze, r) in enumerate(s.cola):
                om = TAU*hz; q, u = s.cq[i], s.cu[i]; L = float(np.linalg.norm(v)); u = u + ((X_[i + 1] - q)*om*om*fz + (ut[i] - u)*2*ze*om*math.sqrt(fz) + (vi - u)*(1.0 + 3.0*(1 - fz)) + G*(1 - fz)*1.5)*h; q2 = q + u*h
                d = uni(q2 - ant); co = float(np.dot(d, du)); lm = .62 if i else .9
                if co < math.cos(lm): ej = uni(d - du*co); d = du*math.cos(lm) + ej*math.sin(lm)                       # no se dobla más de lo que da el hueso
                q2 = ant + d*L
                if i == 8: r = r*(.4 + .6*p.get('llama', 1.0))
                if q2[1] < r:                                                    # apoya en el piso
                    y = max(-L*.98, min(L*.98, r - ant[1])); ho = np.array([d[0], 0, d[2]]); hn = np.linalg.norm(ho); q2 = ant + np.array([0, y, 0]) + (ho/hn if hn > 1e-6 else np.array([0, 0, -1.0]))*math.sqrt(L*L - y*y); s.cu[i] = (q2 - q)/h*np.array([.75, 0, .75])
                else: s.cu[i] = (q2 - q)/h
                s.cq[i] = q2; du = uni(q2 - ant); ant = q2
        ant = x0
        for i, (n, v, *_) in enumerate(s.cola):
            Wn = lleva(Wt[i] @ v, s.cq[i] - ant) @ Wt[i]; W[n], pos[n] = Wn, ant; o[n]['r'] = W[pad[n]].T @ Wn; ant = s.cq[i]
        # panza: baja y rebota cuando el cuerpo sube o frena
        y = float(pos['Cintura'][1]); s.cy = y if s.cy is None else s.cy; v = (y - s.cy)/dt; ac = (v - s.cv)/dt; s.cy, s.cv = y, v; om = TAU*3.4
        for _ in range(n_): s.pv += (-om*om*s.py - 2*.30*om*s.pv - .55*float(np.clip(ac, -60, 60)))*h; s.py = float(np.clip(s.py + s.pv*h, -.050, .040))
        o['Panza'] = dict(t=(0, s.py*.7, 0), s=(e.panza[0] - s.py*.5, e.panza[1] - s.py*.6, 1.0))
        if p['caen']: s._caen(p, t, dt, o, W, pos)
        if p.get('libre'): p['libre'](s, dt, o, W, pos)
        return o

    def _caen(s, p, t, dt, o, W, pos):
        """Los rayos se sueltan uno a uno, caen al piso, rebotan y se apagan como brasas."""
        t0, cada, apaga = p['caen']
        for n in s.e.rayos:
            i = int(n[4:]); ti = t0 + cada*((i*7) % 17)
            if t < ti: continue
            if n not in s.libres:
                eje = W['Rayos'] @ s.e.dir_rayo[n]; ho = uni(np.array([eje[0], 0.0, eje[2]]) + np.array([.02*(i - 8), 0, -.01])); s.libres[n] = dict(x=pos[n].copy(), v=ho*.5 + np.array([0, .5, 0]), R=W[n].copy(), F=lleva(eje, ho + np.array([0, -.03, 0])) @ W[n], n=0)
            b = s.libres[n]; h = dt/2
            for _ in range(2):
                b['v'][1] -= 7.5*h; b['x'] = b['x'] + b['v']*h
                if b['x'][1] < .07: b['x'][1] = .07; b['v'] = np.array([b['v'][0]*.55, -b['v'][1]*.32 if b['v'][1] < -.6 else 0.0, b['v'][2]*.55])
            R = mezcla_giro(b['R'], b['F'], suave((t - ti)/.55)); pa = s.e.padre[n]; esc = 1 - suave((t - apaga - .035*i)/.55)
            o[n] = dict(t=W[pa].T @ (b['x'] - pos[pa]) - (s.e.P[n] - s.e.P[pa]), r=W[pa].T @ R, s=max(.002, esc))


def hornear(m, e, ine, nombre, T, f, fps):
    """Simula el clip entero (los bucles, varias vueltas para que calcen) y lo deja listo para escribir."""
    bucle = nombre.endswith('_loop'); k = max(2, int(round(T*fps))); sub = max(1, int(round(120/fps))); dt = T/k/sub; ine.reinicia(); out = []
    if bucle:
        for v in range(int(math.ceil(2.4/T)) + 1):
            out = []
            for i in range(k*sub):
                o = ine.paso(f((i + 1)/(k*sub)*T % T), (i + 1)/(k*sub)*T % T, T, dt)
                if (i + 1) % sub == 0: out.append(o)
        out = [out[-1]] + out[:-1] + [out[-1]]
    else:
        for i in range(int(1.0/dt)): o = ine.paso(f(0.0), 0.0, T, dt)
        out = [o]
        for i in range(k*sub):
            t = (i + 1)/(k*sub)*T; o = ine.paso(f(t), t, T, dt)
            if (i + 1) % sub == 0: out.append(o)
    m.clip(nombre, T, lambda t: out[min(k, int(round(t/T*k)))], fps)


# ------------------------------------------------------------------------------ ciclos de pasos
def paso(u, A, alto, apoyo, trasera=False, talon=26, flex=58):
    """Zarpa en el ciclo: u de 0 a 1 (0 = toca el suelo adelante). A: medio paso. flex: cuánto dobla la muñeca al alzarla."""
    u %= 1.0
    if u < apoyo:
        k = u/apoyo; tl = talon*suave((k - .62)/.38); return pata(0, 0, A*(1 - 2*k), tl)
    k = (u - apoyo)/(1 - apoyo); z = -A + 2*A*(k - .13*math.sin(TAU*k)*(1 - k)); y = alto*math.sin(math.pi*k**.82)
    inc = curva([(0, talon), (.28, flex if not trasera else flex*.83), (.62, 24), (.86, -12), (1, 0)], k)
    ded = curva([(0, -talon*.9), (.25, 10), (.7, 6), (1, 0)], k) if flex > 78 else curva([(0, -talon*.9), (.26, -flex*.46), (.60, 0), (1, 0)], k)          # al paso, los dedos se despegan al final: la garra no raspa el piso
    si = math.sin(math.radians(max(0, inc))); L = .31 if trasera else .33; y += .20*math.sin(math.radians(max(0, inc + ded)))*(flex <= 78)
    return pata(0, y + L*si, z + L*(1 - math.cos(math.radians(max(0, inc)))), 0, cana=(12*math.sin(math.pi*k) if trasera else 0), inclina=inc, dedos=ded)

def paleta(u, apoyo, sube, corre, baja=.4):
    """Paleta en el ciclo: con la zarpa apoyada sube (el cuerpo cuelga de ella) y se va hacia atrás; en el aire vuelve adelante."""
    u %= 1.0
    if u < apoyo: k = u/apoyo; return (sube*math.sin(math.pi*k)**1.2, corre*math.cos(math.pi*k))
    k = (u - apoyo)/(1 - apoyo); return (-sube*baja*math.sin(math.pi*k), -corre*math.cos(math.pi*k))

def sumar(b, **k):
    q = dict(b)
    for a, v in k.items(): q[a] = q[a] + v
    return q


# ------------------------------------------------------------------------------ clips
def aire(t, T, entra=.42):
    u = (t/T) % 1.0; return suave(u/entra) if u < entra else 1 - suave((u - entra)/(1 - entra))

T_IDLE = 6.0
def p_idle(t):
    """Quieto: respira hondo, pasa el peso de un lado al otro, sigue algo con la mirada y da coletazos con la punta."""
    T = T_IDLE; b = aire(t, 3.0); b2 = aire(t - .16, 3.0); s1 = seno(t, T); lado = seno(t, T, -.05)
    parp = campana(t, 1.62, .11) + campana(t, 3.45, .10) + campana(t, 5.25, .11); q = dict(POSTURA); q['TD'] = pata(.02, 0, -.20, 8 + 7*max(0, -lado))
    return con(patas=q, cuerpo=(.045*s1, -.055 + .016*b, .014*seno(t, T, .2)), giro=(-.9*b + .4, 1.6*seno(t, T, .05), 1.9*seno(t, T, .02)), cintura=(.5*b, -1.2*seno(t, T, .02), -1.6*lado), grupa=(.2, -1.4*lado, -2.8*seno(t, T, -.09)),
               cuello=(-6 - 2.0*b2, 4.5*seno(t, T, -.07) + 1.6*seno(t, T/2, .1), 1.2*seno(t, T, .1)), cabeza=(6 + 1.6*aire(t - .30, 3.0), 6.0*seno(t, T, -.15) + 2.0*seno(t, T/2, .02), 2.2*seno(t, T, -.02)), boca=2.5 + 3.0*aire(t - .1, 3.0),
               hombros=dict(D=(.022*s1, .010*seno(t, T, .2)), I=(-.022*s1, .010*seno(t, T, .2))), respira=b, cola=(3, 9*campana(t, 3.85, .45) - 7*campana(t, 4.40, .40), 8, t/T*2), melena=(2.2, t/T*3, 1.4*b2),
               orejas=(20*campana(t, 2.35, .20) + 16*campana(t, 4.9, .18), 20*campana(t, .85, .20) + 14*campana(t, 3.7, .18)), parpado=min(1, parp))

T_VIG = 6.0
def p_vigilar(t):
    """Vigila: oye algo, gira primero la cabeza, después el cuello y el pecho; acomoda una mano y mira al otro lado."""
    G = [(0, 0), (.75, 30), (2.3, 34), (3.25, -26), (4.7, -30), (5.6, -3), (6.0, 0)]; g = lambda d: curva(G, t - d) if t >= d else curva(G, t - d + T_VIG)*0
    h = curva([(0, 0), (.8, 1), (5.0, 1), (6.0, 0)], t); b = aire(t, 3.0); q = dict(POSTURA); ps = lambda a, b_: suave((t - a)/(b_ - a)); ar = lambda a, b_: math.sin(math.pi*ps(a, b_))
    m = ps(.75, 1.15) - ps(5.0, 5.4); q['FD'] = pata(.01 + .12*m, .16*(ar(.75, 1.15) + ar(5.0, 5.4)), .13 + .08*m, 0, inclina=30*(ar(.75, 1.15) + ar(5.0, 5.4)))
    return con(patas=q, cuerpo=(.05*(ps(.55, 1.0) - ps(2.9, 3.4))*-1 - .03*(ps(3.0, 3.6) - ps(5.0, 5.6)), -.055 + .030*h + .014*b, .02*h), giro=(-3.0*h - .7*b, g(.18)*.17, -g(.18)*.04), cintura=(1*h, -g(.26)*.10, 0), grupa=(1*h, -g(.32)*.08, g(.32)*.05),
               cuello=(-7 - 9*h - 1.2*b, g(.09)*.52, -g(.09)*.06), cabeza=(6 + 6*h, g(0)*.60, g(.03)*.10), boca=3 + 2*b + 5*campana(t, 2.1, .5), hombros=dict(D=(.03*ar(.75, 1.15), .04*m), I=(.02*h, 0)), respira=b,
               cola=(8*h, 8*campana(t, 2.6, .5) - 8*campana(t, 4.2, .5), 9, t/T_VIG*3), melena=(2.0, t/T_VIG*3, 2*h), orejas=(14*h + 14*campana(t, 1.5, .2), 14*h + 14*campana(t, 3.9, .2)), parpado=campana(t, 2.55, .12) + campana(t, 5.2, .12))

T_SAC = 2.3
def p_sacudir(t):
    """Se sacude: baja la cabeza, cierra los ojos y la sacudida le corre de la cabeza a la cola."""
    f = 3.5; ent = lambda d: suave((t - .34 - d)/.22)*(1 - suave((t - 1.35 - d)/.45)); s_ = lambda d: math.sin(TAU*f*(t - .34 - d))*ent(d); ba = curva([(0, 0), (.32, 1), (1.45, .85), (1.85, -.15), (2.3, 0)], t)
    q = dict(POSTURA); q['FD'] = pata(.05*ba, 0, .13); q['FI'] = pata(-.05*ba, 0, -.11)
    return con(patas=q, cuerpo=(.03*s_(.10), -.055 - .09*ba, .05*ba), giro=(6*ba, 0, 8*s_(.09)), cintura=(-1.5*ba, 0, 6*s_(.14)), grupa=(-1.5*ba, 3*s_(.17), 8*s_(.18)), cuello=(-6 + 18*ba, 10*s_(.03), 11*s_(.04)), cabeza=(6 + 5*ba, 13*s_(0), 24*s_(0)),
               boca=2 + 7*ent(.05) + 10*campana(t, 1.80, .25), parpado=min(1, 1.1*suave((t - .16)/.16)*(1 - suave((t - 1.62)/.16))), hombros=dict(D=(.03*s_(.08), 0), I=(-.03*s_(.08), 0)), respira=curva([(0, .3), (.30, 1), (1.4, .4), (1.8, 0), (2.3, .3)], t),
               cola=(4, 9*s_(.24), 7, t/T_SAC), melena=(2.4, t/T_SAC*2, 4*ent(.05)), orejas=(26*ba, 26*ba), rayos=(.10*ent(.1), 0, 1, 0))

T_CAM, A_CAM, AP_CAM = 1.26, .52, .63; V_CAM = 2*A_CAM/(AP_CAM*T_CAM)
FASE_CAM = dict(TI=0.0, FI=.24, TD=.5, FD=.74)
def p_caminar(t):
    """Camina: las paletas suben una y otra, la cadera se mece, la cabeza va baja y asiente, las zarpas se doblan al alzarse."""
    u = t/T_CAM; q = {k: paso(u - f, A_CAM*(1 if k[0] == 'F' else .97), .17 if k[0] == 'F' else .13, AP_CAM, k[0] == 'T', 30, 74 if k[0] == 'F' else 58) for k, f in FASE_CAM.items()}
    for k in q: q[k] = sumar(q[k], x=(-.075 if k[1] == 'D' else .075))
    a, a2 = (lambda f: seno(u, 1, f)), (lambda f: seno(u*2, 1, f))
    return con(patas=q, cuerpo=(.050*a(.02), -.115 + .024*a2(.06), .012*a2(.3)), giro=(1.6*a2(.0), 3.0*a(.10), 2.6*a(.02)), cintura=(-.8*a2(-.05), -4.0*a(.06), -2.0*a(-.04)), grupa=(-.8*a2(-.1), -5.0*a(.02), -5.5*a(-.08)),
               cuello=(9 + 3.2*a2(.26), -2.6*a(.04), -1.4*a(.0)), cabeza=(-8 - 3.4*a2(.36), -1.8*a(-.02), -1.0*a(.0)), boca=5 + 1.5*a2(.2), hombros={l: paleta(u - FASE_CAM['F' + l], AP_CAM, .095, .13) for l in 'DI'},
               respira=.5 + .5*a(.3), cola=(-3, 5*a(-.25), 7, u), melena=(1.8, u*2, 0), viento=V_CAM)

T_COR, A_COR, AP_COR = .58, .84, .29; V_COR = 2*A_COR/(AP_COR*T_COR)
FASE_COR = dict(TI=0.0, TD=.09, FI=.46, FD=.57)
def p_correr(t):
    """Corre: la columna entera se junta y se estira, las manos van a buscar lejos y las ancas empujan."""
    u = t/T_COR; q = {}
    for k, f in FASE_COR.items():
        b = paso(u - f, A_COR*(1 if k[0] == 'F' else 1.02), .46 if k[0] == 'F' else .30, AP_COR, k[0] == 'T', 42, 86 if k[0] == 'F' else 80); q[k] = sumar(b, z=.18 if k[0] == 'F' else .16, x=(-.13 if k[1] == 'D' else .13))
    fl = math.cos(TAU*(u + .05)); ca = math.sin(TAU*(u - .20)); y = .085*math.cos(TAU*(2*u - .82)) + .050*math.cos(TAU*(u - .34)) + .05*fl          # fl +1: recogido; ca: cabeceo
    gx, cx, gr = 5.5*ca + 1, -7.5*fl + .5, -10*math.cos(TAU*(u + .01)) + .5
    return con(patas=q, cuerpo=(.02*math.sin(TAU*u), -.14 + y, .07*fl), giro=(gx, 0, 1.5*math.sin(TAU*(u + .3))), cintura=(cx, 0, 0), grupa=(gr, 0, 2.0*math.sin(TAU*(u + .1))), cuello=(20 - 5*ca + 2*fl, 0, 0), cabeza=(-18 - 1.5*ca - 3*fl, 0, 0),
               boca=12 + 7*math.cos(TAU*(u - .10)), hombros={l: paleta(u - FASE_COR['F' + l], AP_COR, .10, .19, .6) for l in 'DI'}, respira=.5 - .5*fl, cola=(13 - .80*(gx + cx + gr), 0, 4, u), melena=(3.0, u*2, -5 + 4*math.sin(TAU*(u + .2))),
               rayos=(.04 + .04*fl, -.16, .96, 24 + 3*ca), orejas=(28, 28), viento=V_COR)

T_TRO, A_TRO, AP_TRO = .60, .50, .44; V_TRO = 2*A_TRO/(AP_TRO*T_TRO)
FASE_TRO = dict(FD=0.0, TI=.03, FI=.50, TD=.53)
def p_trotar(t):
    """Trota: va de a dos patas cruzadas, rebota poco y lleva la cabeza baja y quieta, mirando a la presa."""
    u = t/T_TRO; q = {k: paso(u - f, A_TRO*(1 if k[0] == 'F' else .98), .26 if k[0] == 'F' else .19, AP_TRO, k[0] == 'T', 34, 82 if k[0] == 'F' else 60) for k, f in FASE_TRO.items()}
    for k in q: q[k] = sumar(q[k], x=(-.10 if k[1] == 'D' else .10), z=.04)
    a, a2 = (lambda f: seno(u, 1, f)), (lambda f: seno(u*2, 1, f))
    return con(patas=q, cuerpo=(.022*a(.05), -.150 + .042*a2(.10), .015*a2(.3)), giro=(2 + 1.3*a2(.05), 2.2*a(.10), 1.6*a(.02)), cintura=(-1.0*a2(-.02), -2.8*a(.06), -1.4*a(-.04)), grupa=(-1.2*a2(-.08), -3.6*a(.02), -3.4*a(-.08)),
               cuello=(19 + 2.2*a2(.30), -1.6*a(.04), 0), cabeza=(-17 - 2.4*a2(.40), -1.0*a(-.02), 0), boca=9 + 4*a2(.15), hombros={l: paleta(u - FASE_TRO['F' + l], AP_TRO, .095, .16) for l in 'DI'},
               respira=.5 + .5*a2(.2), cola=(7, 6*a(-.25), 6, u), melena=(2.5, u*2, -2 + 2*a2(.35)), rayos=(.02 + .02*a2(.2), -.07, .98, 9 + 2*a2(.3)), orejas=(16, 16), viento=V_TRO)

T_GUA = 2.8
def p_guardia(t):
    """En guardia, entre un ataque y otro: agazapado, carga el peso de un hombro al otro, gruñe con los ojos encendidos y azota la cola."""
    u = t/T_GUA; a, a2 = (lambda f: seno(u, 1, f)), (lambda f: seno(u*2, 1, f)); d, i = max(0, a(0)), max(0, -a(0))
    q = dict(FD=pata(.10, 0, .20, 5*i), FI=pata(-.10, 0, .02, 5*d), TD=pata(.08, 0, -.26, 12), TI=pata(-.08, 0, .06, 8))
    return con(patas=q, cuerpo=(.055*a(0), -.27 - .020*a2(.1), -.05 + .02*a2(.2)), giro=(5 + .8*a2(.1), 1.5*a(.05), -1.6*a(0)), cintura=(-2, -1.5*a(0), 0), grupa=(-3, -2*a(-.05), 1.8*a(-.05)), cuello=(21 + 1.5*a2(.2), -2.5*a(.02), 0), cabeza=(-17 - 1.2*a2(.25), -1.5*a(.0), 1.5*a(.1)),
               boca=11 + 5*a2(.15), hombros=dict(D=(.13 + .05*d - .02*i, -.03), I=(.13 + .05*i - .02*d, -.03)), respira=.5 + .6*a2(0), cola=(3, 20*a2(-.1), 9, u*2), melena=(2.0, u*2, 4 + 1.5*a2(.1)), orejas=(24 + 2*a2(.3), 24 - 2*a2(.3)), rayos=(.04 + .03*a2(.1), -.03, 1, 5), furia=.50 + .10*a2(.1))

T_ACE, A_ACE, AP_ACE = 2.2, .36, .70; V_ACE = 2*A_ACE/(AP_ACE*T_ACE)
def p_acechar(t):
    """Acecha: la panza casi en el piso, las paletas asoman por encima del lomo, la cabeza quieta y clavada en la presa."""
    u = t/T_ACE; q = {k: paso(u - f, A_ACE, .15 if k[0] == 'F' else .10, AP_ACE, k[0] == 'T', 20, 66 if k[0] == 'F' else 42) for k, f in FASE_CAM.items()}; a, a2 = (lambda f: seno(u, 1, f)), (lambda f: seno(u*2, 1, f))
    return con(patas=q, cuerpo=(.030*a(.02), -.47 + .012*a2(.05), .05), giro=(3.5, 2.0*a(.1), 2.2*a(.05)), cintura=(-1.5, -2.6*a(.06), -1.6*a(0)), grupa=(-2.5, -3.4*a(.02), -3.8*a(-.06)), cuello=(25 - .8*a2(.05), -2.0*a(.1), -2.2*a(.05)), cabeza=(-26 + .5*a2(.05), 0, 0),
               boca=4 + 3*campana(t, 1.2, .5), mirada=1.12, hombros={l: (lambda h: (h[0] + .075, h[1]))(paleta(u - FASE_CAM['F' + l], AP_ACE, .13, .13, .7)) for l in 'DI'}, respira=.4 + .3*a(.2), cola=(-9, 0, 4, u), melena=(1.0, u*2, -3), rayos=(-.05, -.12, .94, 0), orejas=(20 + 8*a2(.1), 20 + 8*a2(.3)), viento=V_ACE)

T_ZAR, T_ZAR_GOLPE = .98, .42
def p_zarpazo(t, sg=1):
    """Zarpazo: el peso se va atrás y las ancas empujan; el hombro lleva a la zarpa, que barre cruzado, sigue de largo y cae adelante."""
    A, B = ('FD', 'FI') if sg > 0 else ('FI', 'FD'); c = lambda *k: curva(k, t); cd = lambda d, *k: curva(k, max(0, t - d)); q = dict(POSTURA); z0 = .13 if sg > 0 else -.11
    q[A] = pata(sg*c((0, .01), (.14, .16), (.29, .50), (.37, .30), (.43, -.30), (.52, -.78), (.64, -.52), (.80, -.10), (.98, .01)), c((0, 0), (.14, .58), (.29, 1.34), (.37, 1.26), (.43, .95), (.52, .50), (.64, .06), (.70, 0), (.81, .17), (.92, 0), (.98, 0)),
                c((0, z0), (.14, .18), (.29, .34), (.37, .98), (.43, 1.24), (.52, 1.04), (.64, .62), (.80, .30), (.98, z0)), 0, giro_=-sg*c((0, 0), (.29, -26), (.42, 26), (.52, 58), (.70, 10), (.98, 0)),
                inclina=c((0, 0), (.15, 48), (.29, -34), (.41, 10), (.52, 44), (.66, 4), (.80, 26), (.98, 0)), dedos=c((0, 0), (.20, 4), (.29, -30), (.42, 12), (.60, 0), (.98, 0)))
    q[B] = pata(-sg*.01, 0, -.11 if sg > 0 else .13, c((0, 0), (.40, 4), (.55, 12), (.98, 0)))
    for l, z in (('TD', -.20), ('TI', .12)): q[l] = pata(.02 if l == 'TD' else -.02, 0, z, c((0, 8 if l == 'TD' else 0), (.26, 2), (.42, 26 if l == 'TD' else 12), (.60, 18 if l == 'TD' else 8), (.98, 8 if l == 'TD' else 0)))
    K = ((0, 0), (.27, 18), (.42, -10), (.53, -23), (.72, -9), (.98, 0)); gi = lambda d: sg*cd(d, *K); b = c((0, 2), (.24, 8), (.42, 28), (.58, 20), (.98, 2)); f = campana(t, .43, .13)
    fx = {}
    if .345 < t < .62: k = (t - .345)/.275; fx['FxTajo' + ('D' if sg > 0 else 'I')] = dict(s=np.array([1, 1, 1])*max(.002, (.35 + .75*sale_(k*1.6))*(1 - max(0, (k - .55)/.45)**2)), r=giro(z=-sg*(-16 + 22*sale_(k*1.4))), t=(0, 0, .16*k))
    return con(patas=q, cuerpo=(-sg*c((0, 0), (.26, .13), (.42, .04), (.60, -.03), (.98, 0)), -.05 + c((0, 0), (.19, -.08), (.31, .05), (.44, -.10), (.60, -.09), (.98, 0)), c((0, 0), (.25, -.20), (.42, .20), (.55, .25), (.98, 0))), giro=(c((0, 0), (.27, -11), (.44, 8), (.60, 5), (.98, 0)), gi(.03), -sg*c((0, 0), (.27, -7), (.44, 8), (.60, 4), (.98, 0))),
               cintura=(c((0, 0), (.25, 5), (.42, -5), (.98, 0)), -gi(0)*.36, 0), grupa=(c((0, 0), (.24, 5), (.40, -5), (.98, 0)), -gi(-.02)*.32, sg*c((0, 0), (.26, 5), (.44, -6), (.98, 0))), cuello=(c((0, -6), (.27, -13), (.44, 7), (.60, 4), (.98, -6)), -gi(.05)*.42, 0),
               cabeza=(c((0, 5), (.27, 9), (.45, -6), (.98, 5)), -gi(.08)*.50, -sg*c((0, 0), (.28, 7), (.46, -10), (.98, 0))), boca=b, hombros={A[1]: (c((0, 0), (.27, .10), (.42, .03), (.60, -.02), (.98, 0)), c((0, 0), (.27, -.10), (.42, .19), (.55, .17), (.98, 0))), B[1]: (c((0, 0), (.27, .07), (.45, .06), (.98, 0)), 0)},
               respira=c((0, .3), (.25, 1), (.45, 0), (.98, .3)), cola=(5, -gi(.10)*.7, 6, t/T_ZAR), melena=(1.8, t/T_ZAR*2, 3*f), orejas=(18 + 10*f, 18 + 10*f), rayos=(.12*f, 0, 1, 0), furia=c((0, 0), (.10, .20), (.27, .90), (.40, 1.18), (.56, 1.0), (.80, .30), (.98, 0)), fx=fx)

T_SAL, T_SAL_GOLPE = 1.55, .92
def p_salto(t):
    """Salto de caza: se agazapa y menea las ancas, la columna se estira como un resorte y cae con todo el peso en las manos.
    El avance lo pone el juego (de .46 a .92 s)."""
    c = lambda *k: curva(k, t); ag = c((0, 0), (.24, .92), (.38, 1.06), (.45, 1.0), (.52, 0)); v = (t - .50)/(.92 - .50); alt = 4*1.0*v*(1 - v) if 0 < v < 1 else 0; me = math.sin(TAU*5*t)*suave((t - .14)/.08)*(1 - suave((t - .36)/.08)); q = {}
    f = lambda a, b, cc, d, e_: c((0, a), (.34, b), (.50, cc), (.70, d), (.92, e_), (1.12, e_*.5 + a*.5), (1.35, a), (1.55, a))
    for l, sg in (('D', 1), ('I', -1)):
        z0 = .13 if l == 'D' else -.11; z1 = -.20 if l == 'D' else .12
        q['F' + l] = pata(sg*c((0, .01), (.6, .02), (.8, .13), (.92, .06), (1.55, .01)), alt + c((0, 0), (.44, 0), (.53, .34), (.70, .66), (.86, .20), (.92, 0), (1.55, 0)), f(z0, .12, .45, 1.04, .66), 0, inclina=c((0, 0), (.44, 0), (.55, 52), (.74, -30), (.90, -8), (.96, 0), (1.55, 0)), dedos=c((0, 0), (.55, 6), (.74, -26), (.94, 0), (1.55, 0)))
        q['T' + l] = pata(0, alt + c((0, 0), (.50, 0), (.62, .05), (.80, .20), (.98, .12), (1.08, 0), (1.55, 0)), f(z1, .10*sg*-1 + .14, -.44, -.94, -.34) + c((0, 0), (.92, 0), (1.10, .46), (1.30, 0), (1.55, 0)), c((0, 8 if l == 'D' else 0), (.36, 16), (.50, 56), (.56, 0), (1.08, 0), (1.55, 8 if l == 'D' else 0)),
                         cana=c((0, 0), (.50, 0), (.72, 54), (.98, 18), (1.12, 0), (1.55, 0)), inclina=c((0, 0), (.50, 0), (.70, 66), (.98, 10), (1.10, 0), (1.55, 0)))
    ex = campana(t, .70, .28); imp = campana(t, .97, .12)
    return con(patas=q, cuerpo=(0, -.05 - .50*ag + alt + c((0, 0), (.44, 0), (.53, .22), (.64, .06), (.78, 0), (.89, 0), (.99, -.36), (1.16, -.20), (1.34, -.02), (1.55, 0)), c((0, 0), (.36, -.24), (.52, .18), (.92, .22), (1.12, .10), (1.55, 0))), giro=(c((0, 0), (.36, 6), (.52, -18), (.72, -3), (.92, 17), (1.04, 9), (1.22, -2), (1.55, 0)), 0, 0),
               cintura=(c((0, 0), (.34, 4), (.53, 7), (.74, 8), (.92, -3), (1.06, -12), (1.27, -2), (1.55, 0)), 3.5*me, 0), grupa=(c((0, 0), (.34, 6), (.54, 9), (.76, 9), (.95, -5), (1.10, -14), (1.31, -2), (1.55, 0)), 5*me, 4*me), cuello=(c((0, -6), (.34, 20), (.54, 2), (.74, 9), (.96, 2), (1.08, 14), (1.28, -9), (1.55, -6)), 0, 0),
               cabeza=(c((0, 5), (.34, -24), (.54, 4), (.74, -5), (.96, -4), (1.10, 8), (1.55, 5)), 0, 0), boca=c((0, 2), (.36, 7), (.62, 28), (.88, 38), (1.02, 12), (1.55, 2)), hombros={l: (c((0, 0), (.36, .17), (.54, .0), (.92, -.03), (1.0, .17), (1.18, .06), (1.55, 0)), c((0, 0), (.36, -.06), (.56, .10), (.76, .20), (.95, .08), (1.55, 0))) for l in 'DI'},
               respira=c((0, .3), (.40, 1), (.62, .2), (.98, -.4), (1.25, .9), (1.55, .3)), cola=(c((0, 0), (.36, 9), (.50, 24), (.66, 6), (.96, 18), (1.55, 2)), 0, 5, t/T_SAL), melena=(2 + 2*ex, t/T_SAL*2, c((0, 0), (.36, -3), (.7, -5), (.98, 6), (1.2, 2), (1.55, 0))), orejas=(24, 24), rayos=(.10*ex + .2*imp, -.10*ex, 1, 0), furia=c((0, 0), (.15, .30), (.38, .85), (.52, 1.08), (.94, 1.22), (1.14, .80), (1.44, 0), (1.55, 0)),
               viento=c((0, 0), (.46, 0), (.56, 6), (.86, 6), (.95, 0), (1.55, 0)))

T_RUG, T_RUG_GOLPE = 3.2, .86
GOLPES_RUG = (.88, 1.18, 1.48, 1.78)
def p_rugido(t):
    """Rugido del alba: se llena de aire, planta las manos y ruge desde la panza; cada onda sale de un apretón de las costillas."""
    c = lambda *k: curva(k, t); a = c((0, 0), (.50, 1), (.76, .92), (.90, 0)); r = c((0, 0), (.72, 0), (.90, 1), (2.10, .95), (2.65, .1), (3.2, 0)); v = math.sin(TAU*13*t)*r; em = sum(campana(t, g + .05, .17) for g in GOLPES_RUG); em2 = sum(campana(t, g + .12, .17) for g in GOLPES_RUG)
    ps = lambda a_, b_: suave((t - a_)/(b_ - a_)); q = dict(FD=pata(.01 + .07*r, 0, .13 + .07*r), FI=pata(-.01 - .07*r, .15*math.sin(math.pi*ps(.10, .42)) + .10*math.sin(math.pi*ps(2.65, 2.95)), -.11 + .22*(ps(.10, .42) - ps(2.65, 2.95)), 0, inclina=30*math.sin(math.pi*ps(.10, .42))), TD=pata(.04, 0, -.20, 8 + 8*r), TI=pata(-.04, 0, .12))
    fx = {}
    if .84 < t < 2.45: k = (t - .84)/1.61; fx['FxFulgor'] = dict(s=(.75 + .25*math.sin(TAU*9*t))*math.sin(math.pi*min(1, k*1.0))**.4)
    for i, t0 in enumerate(GOLPES_RUG):
        k = (t - t0)/.62
        if 0 < k < 1: e = (.18 + .95*sale_(k))*(1 - max(0, (k - .72)/.28)**2*.95); fx[f'FxOnda{i}'] = dict(t=uni(V(0, .06, 1))*(.05 + 2.3*k), r=giro(z=(1 if i % 2 else -1)*70*k), s=(e, e, max(.05, e)))
    k = (t - .86)/.85
    if 0 < k < 1: e = .30 + 3.4*sale_(k); fx['FxSuelo'] = dict(s=(e, max(.02, 1.2*(1 - k)), e), r=giro(y=35*sale_(k)))
    return con(patas=q, cuerpo=(.006*v, -.05 + .06*a - .11*r - .02*em2 + .004*v, -.15*a + .11*r + .045*em2), giro=(-9*a + 1.0*r + 1.6*em2 + .5*v, 0, 0), cintura=(4*a - 4.0*em2 + 1.5*r, 0, .3*v), grupa=(3*a - 3.0*em2 + 1.0*r, 0, .4*v), cuello=(-6 - 14*a - 4*r - 3.5*em + .8*v, 3*math.sin(TAU*.55*t)*r, 0), cabeza=(5 + 14*a - 15*r - 3.5*em + 1.0*v, 4*math.sin(TAU*.55*t + .6)*r, .8*v),
               boca=2 + 4*a + 30*r + 8*em*r + 1.4*v, hombros=dict(D=(.05*a - .03*r + .03*em2, -.04*a + .04*r), I=(.05*a - .03*r + .03*em2, -.04*a + .04*r)), respira=1.5*a - .5*r - .9*em2 + .3*(1 - min(1, a + r)), cola=(5*a + 14*r, 0, 6, t/T_RUG*2), melena=(1.8 + 1.8*r, t/T_RUG*3, -4*a + 11*r + 4*em + 1.0*v),
               rayos=(-.10*a + .85*r + .22*em, .05*r, 1 + .10*r, 0), orejas=(28*r + 10*a, 28*r + 10*a), parpado=1.05*a*(1 - ps(.72, .84)), furia=c((0, 0), (.45, .15), (.78, .70), (.92, 1.22), (2.10, 1.12), (2.70, .35), (3.08, 0), (3.2, 0)) + .10*em, fx=fx)

T_MUE = 3.8; T_MUE_RODILLAS, T_MUE_CAE, T_MUE_CABEZA = 1.06, 1.62, 1.80
ALTO_CUERPO = 1.72
def p_muerte(t):
    """Muere: el golpe le echa la cabeza atrás, da dos pasos torcidos, se le doblan las manos y toca el piso con el pecho; ceden las
    ancas, el cuerpo rueda de lado y la cabeza cae al final. Un último aire, y los rayos del sol caen uno a uno."""
    c = lambda *k: curva(k + ((T_MUE, k[-1][1]),), t); ps = lambda a, b: suave((t - a)/(b - a)); ar = lambda a, b: math.sin(math.pi*ps(a, b))
    ro = c((0, 0), (.18, -5), (.46, 5), (.78, -4), (1.02, 3), (1.22, 12), (1.40, 34), (1.53, 64), (1.62, 88), (1.71, 80), (1.81, 86.5), (1.93, 83.5), (2.10, 84.5))
    C = np.array([c((0, 0), (.18, .06), (.46, -.07), (.78, .05), (1.02, -.02), (1.22, -.11), (1.42, -.30), (1.62, -.50), (1.90, -.56)), c((0, 1.67), (.18, 1.66), (.42, 1.58), (.62, 1.53), (.80, 1.43), (1.00, 1.10), (1.10, 1.02), (1.22, 1.05), (1.40, .98), (1.53, .85), (1.62, .69), (1.72, .77), (1.83, .705), (2.0, .72)),
                  c((0, 0), (.18, -.18), (.46, -.06), (.80, .06), (1.06, .20), (1.62, .24))])
    R = giro(y=c((0, 0), (.18, -6), (.50, 5), (.80, -4), (1.22, -9), (1.62, -15), (2.0, -16))) @ rz_(math.radians(ro)) @ giro(x=c((0, 0), (.18, -8), (.46, -2), (.78, 5), (1.02, 16), (1.14, 12), (1.24, 13), (1.45, 5), (1.62, 0)))
    raiz = (C - R @ np.array([0, ALTO_CUERPO, 0]), R); q = {}
    # manos: la derecha (queda arriba) retrocede, resbala y se suelta; la izquierda da un paso para no caer y se dobla
    q['FD'] = pata(.01 + .10*ps(.14, .38) + .06*ps(.84, 1.06), .22*ar(.14, .38), .13 - .24*ps(.14, .38) + .46*ps(.82, 1.08), 22*ps(.86, 1.06), inclina=34*ar(.14, .38), suelto=ps(1.20, 1.46), pie=c((1.2, 10), (1.6, 44), (2.0, 34)),
                   cuelga=(c((1.2, 30), (1.6, 22), (1.85, 44), (2.05, 38), (2.50, 38), (2.58, 43), (2.72, 37), (2.86, 40), (3.05, 38)), c((1.2, 0), (1.55, 16), (1.80, -30), (1.92, -21), (2.06, -26)), c((1.2, .74), (1.6, .90), (1.85, .80), (2.1, .84))))
    q['FI'] = pata(-.01 - .20*ps(.42, .64) - .10*ps(.88, 1.10), .20*ar(.42, .64), -.11 + .22*ps(.42, .64) + .26*ps(.86, 1.10), 24*ps(.90, 1.10), inclina=34*ar(.42, .64), suelto=ps(1.28, 1.54), pie=c((1.2, 10), (1.6, 30), (2.0, 46)),
                   cuelga=(c((1.2, 40), (1.6, 30), (1.85, 16), (2.05, 20)), c((1.2, 0), (1.6, 12), (1.85, 7), (2.05, 9)), c((1.2, .70), (1.6, .80), (1.9, .74))))
    q['TD'] = pata(.02 + .04*ps(.60, .82), .12*ar(.60, .82), -.20 + .10*ps(.60, .82), 8 + 14*ps(1.0, 1.25), suelto=ps(1.24, 1.50), pie=c((1.2, 10), (1.7, 40), (2.1, 34)), cuelga=(c((1.2, 6), (1.6, -14), (1.9, 16), (2.1, 9)), c((1.2, 0), (1.58, 17), (1.82, -25), (1.95, -16), (2.10, -21)), c((1.2, .72), (1.6, .86), (1.9, .74), (2.1, .77))))
    q['TI'] = pata(-.02 + .16*ps(1.05, 1.32), 0, .12 + .10*ps(1.05, 1.32), 10*ps(1.0, 1.25), suelto=ps(1.30, 1.56), pie=c((1.2, 10), (1.7, 24), (2.1, 40)), cuelga=(c((1.2, 6), (1.6, -6), (1.9, -20), (2.1, -16)), c((1.2, 2), (1.45, 18), (1.6, 16), (1.78, 7), (1.92, -3), (2.05, -3.5)), c((1.2, .70), (1.6, .78), (1.9, .72))))
    aire_ = c((0, .3), (.16, .9), (.55, -.3), (.85, .5), (1.06, -.8), (1.35, .4), (1.62, -1.6), (1.80, .1), (2.35, 1.1), (2.95, -.9))
    return con(raiz=raiz, mundo=True, patas=q, cuerpo=(0, 0, 0), giro=(0, 0, 0), cintura=(c((0, 0), (.18, 6), (.5, -3), (1.02, -9), (1.25, -4), (1.62, -3), (2.0, -6)), c((0, 0), (.3, 4), (.65, -5), (1.0, 3), (1.45, 7), (1.62, -4), (1.75, 0), (2.0, -2.5)), c((0, 0), (1.05, 0), (1.25, 9), (1.45, 5), (1.62, -5), (1.8, 1))),
               grupa=(c((0, 0), (.18, 7), (.5, -2), (1.02, -10), (1.25, -2), (1.62, -4), (2.0, -8)), c((0, 0), (.35, 4), (.7, -5), (1.05, 3), (1.45, 8), (1.65, -8), (1.78, -4), (2.0, -6)), c((0, 0), (.35, -4), (.70, 5), (1.05, 0), (1.28, 13), (1.48, 6), (1.66, -6), (1.85, 1))),
               cuello=(c((0, -6), (.17, -30), (.46, 2), (.80, 15), (1.02, 6), (1.12, -4), (1.32, 6), (1.62, -4), (2.0, 8), (2.9, 11)), c((0, 0), (.20, -9), (.52, 9), (.82, -5), (1.30, 4), (1.58, 17), (1.80, -13), (1.90, -6), (2.02, -11)), c((0, 0), (.2, 8), (.55, -8), (1.0, 4), (1.6, -6), (1.85, 2))),
               cabeza=(c((0, 5), (.15, -14), (.44, 10), (.80, 16), (1.06, 4), (1.16, -10), (1.36, 8), (1.66, -6), (1.95, 6), (2.9, 9)), c((0, 0), (.24, -10), (.58, 9), (.9, -5), (1.62, 15), (1.84, -10), (1.94, -3), (2.08, -7)), c((0, 0), (.22, 14), (.58, -12), (1.0, 5), (1.64, -8), (1.88, 3))),
               boca=c((0, 2), (.13, 30), (.50, 12), (.95, 17), (1.08, 8), (1.45, 20), (1.64, 27), (1.84, 9), (2.35, 17), (2.95, 9)), parpado=c((0, 0), (.10, .9), (.34, .35), (.80, .55), (1.06, .85), (1.35, .55), (1.62, 1), (1.95, .55), (2.45, .62), (3.0, 1)), orejas=(28*(1 - .6*ps(1.9, 2.6)), 28*(1 - .6*ps(1.9, 2.6))),
               mirada=c((0, 1), (.12, 1.30), (.34, .85), (.80, .75), (1.06, 1.05), (1.22, .55), (1.62, .95), (1.76, .35), (1.96, .62), (2.35, .42), (2.80, .16), (3.05, 0))*(1 - .30*ps(.9, 1.1)*max(0, math.sin(TAU*7.3*t)*math.sin(TAU*4.1*t + 1))),
               hombros=dict(D=(c((0, 0), (.18, .06), (.8, .04), (1.04, .17), (1.3, .08), (1.7, -.03), (2.0, 0)), 0), I=(c((0, 0), (.5, .08), (.8, .04), (1.06, .17), (1.3, .10), (1.62, .10), (1.8, .03)), 0)), respira=aire_, cola=(c((0, 0), (.18, 14), (.6, -4), (1.2, 0)), c((0, 0), (.3, -9), (.7, 8), (1.2, 0)), 6*(1 - ps(1.0, 1.7)), t/T_MUE*3),
               cola_fuerza=1 - .955*ps(1.10, 1.75), llama=1 - .30*ps(1.9, 3.2), melena=(1.6*(1 - ps(1.2, 2.0)), t/T_MUE*3, -3*ps(.8, 1.2)), rayos=(-.05*ps(.3, 1.0), -.06*ps(.6, 1.1), 1, 0), arco=max(.002, 1 - ps(1.05, 1.85)*(1.0) + .12*ar(1.05, 1.85)*math.sin(TAU*9*t)), motas=1 - ps(1.4, 2.4), caen=(.98, .038, 2.75))


CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Vigilar_loop', T_VIG, p_vigilar), ('Sacudir_melena', T_SAC, p_sacudir), ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Trotar_loop', T_TRO, p_trotar), ('Guardia_loop', T_GUA, p_guardia), ('Acechar_loop', T_ACE, p_acechar),
         ('Zarpazo_D', T_ZAR, lambda t: p_zarpazo(t, 1)), ('Zarpazo_I', T_ZAR, lambda t: p_zarpazo(t, -1)), ('Salto_de_caza', T_SAL, p_salto), ('Rugido', T_RUG, p_rugido), ('Muerte', T_MUE, p_muerte)]

def animar(m, solo=None):
    from leon_alba_ataques import ATAQUES
    e = Esqueleto(m); ine = Inercia(e)
    for n, T, f, *fps in [*CLIPS, *ATAQUES]:
        if solo is None or n in solo: hornear(m, e, ine, n, T, f, fps[0] if fps else 60 if n in ('Correr_loop', 'Trotar_loop', 'Zarpazo_D', 'Zarpazo_I', 'Salto_de_caza') else 30)
    return e
