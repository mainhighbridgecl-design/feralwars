"""Animaciones de la Rata de granero: su propio esqueleto (tronco encorvado, brazos, patas de rata, cola de ocho tramos), posturas por
clip y resortes para lo que cuelga.

Un clip es una función pose(t) que devuelve con(...): lo que no se nombra queda como en BASE.

    cuerpo=(x, y, z)  giro=(cabeceo, lados, ladeo)  aplasta   el tronco (las patas siguen plantadas)      cabeceo positivo = hacia adelante
    raiz=(x, y, z)  raizg=(...)                                 mueve a toda la rata (salta, rueda, cae)
    cuello, cabeza = (cabeceo, lados, ladeo)    boca = grados que abre la mandíbula    nariz = cuánto olfatea (0 a 1)
    respira = aire (0 a 1)   parp = (D, I) párpados (0 abierto, 1 cerrado)   ceja = (D, I) grados (positivo = ceño)   ojos = (lados, alto)
    orejas = ((atrás, cae), (atrás, cae))    D e I
    brazos = {'D': brazo(...), 'I': ...}   adelante, abre, gira, codo, muneca (grados)   o ik=(x, y, z) del mundo para la muñeca
    patas = {'D': pata(...), 'I': ...}      el tobillo va a (x, y, z) del reposo + desplazamiento; suelto = cuelga en vez de pisar
    cola = dict(alza, lado, onda, vel, enrosca, punta)      grados; onda = cuánto culebrea, vel = vueltas por segundo
    barra = 0 (la ratonera apretando) a 1 (abierta)
    horca = None (en la mano derecha) o dict(en=pieza, p=(punto del reposo), g=(giro)) o dict(p=(mundo), g=...)
    mazorca = None (en el bolsillo) o igual que horca      pulga = None (en el sombrero) o dict(p=(mundo), giro=(...))
    sombrero = (cabeceo, lados, ladeo, alto)   sombrero_mundo = None o ((x, y, z), (giro))
    fx = {'FxGrano0': dict(p=..., g=(..), s=...), ...}         efectos sueltos, en el mundo (o en una pieza con en=)
"""
import math
import numpy as np
from prismas import *

TAU = 2*math.pi
def campana(t, c, a): return math.cos(math.pi*.5*(t - c)/a)**2 if abs(t - c) < a else 0.0
def lim(x, a=0.0, b=1.0): return min(b, max(a, x))
def sube(t, a, b): return suave((t - a)/(b - a)) if b > a else float(t >= a)
def pulso(t, a, b, c, d): return sube(t, a, b)*(1 - sube(t, c, d))
FORMA = dict(s=lambda u: u*u*(3 - 2*u), l=lambda u: u, a=lambda u: u**2.4, d=lambda u: 1 - (1 - u)**2.6, r=lambda u: 1 + 2.7*(u - 1)**3 + 1.7*(u - 1)**2, p=lambda u: 1.0 if u > 0 else 0.0)
def ks(t, *K):
    """Claves (t, valor[, forma]): s suave, l pareja, a acelera, d frena, r se pasa y vuelve, p de golpe."""
    if t <= K[0][0]: return np.asarray(K[0][1], float)*1.0
    for a, b in zip(K, K[1:]):
        if t < b[0]: u = FORMA[b[2] if len(b) > 2 else 's']((t - a[0])/(b[0] - a[0])); return np.asarray(a[1], float)*(1 - u) + np.asarray(b[1], float)*u
    return np.asarray(K[-1][1], float)*1.0
def k1(t, *K): return float(ks(t, *K))

def brazo(adelante=0.0, abre=0.0, gira=0.0, codo=0.0, muneca=0.0, ik=None): return dict(adelante=adelante, abre=abre, gira=gira, codo=codo, muneca=muneca, ik=ik)
def pata(x=0.0, y=0.0, z=0.0, suelto=0.0, dedos=0.0): return dict(x=x, y=y, z=z, suelto=suelto, dedos=dedos)
def colita(alza=0.0, lado=0.0, onda=6.0, vel=.35, enrosca=0.0, punta=0.0): return dict(alza=alza, lado=lado, onda=onda, vel=vel, enrosca=enrosca, punta=punta)
BASE = dict(cuerpo=(0, 0, 0), giro=(0, 0, 0), aplasta=1.0, raiz=(0, 0, 0), raizg=(0, 0, 0), cuello=(0, 0, 0), cabeza=(0, 0, 0), boca=0.0, nariz=.3, respira=.3,
            parp=(.08, .08), ceja=(6, 6), ojos=(0, 0), orejas=((0, 0), (0, 0)), brazos=dict(D=brazo(), I=brazo()), patas=dict(D=pata(), I=pata()), cola=colita(), barra=0.0,
            horca=None, mazorca=None, pulga=None, sombrero=(0, 0, 0, 0), sombrero_mundo=None, fx={}, viento=0.0)
def con(b=None, **k): d = dict(BASE if b is None else b); d.update(k); return d

def alinea(a, b):
    """Giro mínimo que lleva la dirección a a la b."""
    a, b = uni(a), uni(b); v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -.9999: return eje_giro(np.cross(a, V(1, 0, 0)) if abs(a[0]) < .9 else np.cross(a, V(0, 1, 0)), math.pi)
    if np.linalg.norm(v) < 1e-9: return np.eye(3)
    return eje_giro(v, math.atan2(np.linalg.norm(v), c))

def dos_huesos(H, T, L1, L2, pista):
    """Rodilla o codo: dónde queda el punto del medio para que H->K->T midan L1 y L2, doblado hacia la pista."""
    d = T - H; dl = min(max(np.linalg.norm(d), abs(L1 - L2)*1.01 + 1e-4), (L1 + L2)*.998); dd = uni(d)
    ad = pista - dd*np.dot(pista, dd); ad = uni(ad) if np.linalg.norm(ad) > 1e-6 else uni(np.cross(dd, V(1, 0, 0)))
    x = (L1*L1 - L2*L2 + dl*dl)/(2*dl); h = math.sqrt(max(0.0, L1*L1 - x*x)); return H + dd*x + ad*h, H + dd*dl


class Rata:
    """Cinemática directa del esqueleto: giros locales -> mundo; piernas y brazos con dos huesos por cinemática inversa."""
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.pad = {n: m.piezas[n]['padre'] for n in m.orden}
        s.pata = m.pata; s.L = {l: (np.linalg.norm(q['K'] - q['H']), np.linalg.norm(q['A'] - q['K'])) for l, q in m.pata.items()}
        s.br = m.brazo; s.LB = {l: (np.linalg.norm(q['E'] - q['S']), np.linalg.norm(q['W'] - q['E'])) for l, q in m.brazo.items()}
        s.ncola = len([n for n in m.orden if n.startswith('Cola')])

    def mundo(s, loc, tras=None):
        W, pos = {}, {}; tras = tras or {}
        for n in s.m.orden:
            R = loc.get(n, np.eye(3)); p = s.pad[n]
            if p is None: W[n] = R; pos[n] = s.P[n] + tras.get(n, 0)
            else: W[n] = W[p] @ R; pos[n] = pos[p] + W[p] @ (s.P[n] - s.P[p] + tras.get(n, 0))
        return W, pos

    def _brazo_ik(s, l, sg, T, W, pos, loc):
        S0, E0, W0 = s.br[l]['S'], s.br[l]['E'], s.br[l]['W']; L1, L2 = s.LB[l]; H = pos['Brazo' + l]; Rb = W['Cuerpo']
        pista = Rb @ uni(V(sg*.6, -.3, -1)); K, A = dos_huesos(H, np.asarray(T, float), L1, L2, pista)
        Wp = W['Cuerpo']; Wm = alinea(Wp @ (E0 - S0), K - H) @ Wp; Wt = alinea(Wm @ (W0 - E0), A - K) @ Wm
        loc['Brazo' + l] = Wp.T @ Wm; loc['Codo' + l] = Wm.T @ Wt

    def resolver(s, q, t=0.0):
        loc, tras, esc = {}, {}, {}
        loc['Rata'] = giro(*q['raizg']); tras['Rata'] = np.asarray(q['raiz'], float)
        loc['Cuerpo'] = giro(*q['giro']); tras['Cuerpo'] = np.asarray(q['cuerpo'], float)
        a = q['aplasta']; b = q['respira']; esc['Cuerpo'] = np.array([1/math.sqrt(a) + .014*b, a, 1/math.sqrt(a) + .020*b])*max(.002, q.get('visible', 1.0))
        loc['Cuello'] = giro(*q['cuello']); loc['Cabeza'] = giro(*q['cabeza']); loc['Mandibula'] = giro(q['boca'], 0, 0)
        nz = q['nariz']; tw = math.sin(t*TAU*9)*nz; loc['Nariz'] = giro(-4*tw, 0, 0); tras['Nariz'] = V(0, .002*tw, .003*abs(tw)); loc['Bigotes'] = giro(6*tw, 0, 0)
        for l, sg in (('D', 1), ('I', -1)):
            i = 0 if l == 'D' else 1
            loc['Parpado' + l] = giro(100*lim(q['parp'][i], -.3, 1.05), 0, 0); loc['Ceja' + l] = giro(0, 0, -sg*q['ceja'][i]); loc['Ojo' + l] = giro(-q['ojos'][1], q['ojos'][0], 0)
            o = q['orejas'][i]; loc['Oreja' + l] = giro(-o[0], 0, -sg*o[1])
            w = q['brazos'][l]
            loc['Brazo' + l] = giro(-w['adelante'], sg*w['gira'], sg*w['abre']); loc['Codo' + l] = giro(-w['codo'], 0, 0); loc['Mano' + l] = giro(-w['muneca'], 0, 0)
        sb = q['sombrero']; loc['Sombrero'] = giro(sb[0], sb[1], sb[2]); tras['Sombrero'] = V(0, sb[3], 0)
        c = q['cola']; n = s.ncola
        for i in range(n):
            f = i/(n - 1); w_ = math.sin(t*TAU*c['vel'] - i*.75)
            loc[f'Cola{i}'] = giro(c['alza']*(1.0 if i == 0 else .12) + c['punta']*f*f*.5 + .35*c['onda']*math.sin(t*TAU*c['vel']*.7 - i*.6)*f, c['lado']*(1.0 if i == 0 else .10) + c['onda']*w_*(.3 + .7*f) + c['enrosca']*f, 0)
        loc['Barra'] = giro(0, 0, 0) if q['barra'] <= 0 else eje_giro(V(1, 0, 0), -math.radians(150*lim(q['barra'])))
        W, pos = s.mundo(loc, tras)
        for l, sg in (('D', 1), ('I', -1)):          # piernas: el tobillo va donde dice la pata (o cuelga si está suelta)
            p = q['patas'][l]; H = pos['Muslo' + l]; Rb = W['Cuerpo']; A0 = s.pata[l]['A'] + V(p['x'], p['y'], p['z'])
            colg = H + Rb @ (s.pata[l]['A'] - s.pata[l]['H']) + Rb @ V(0, .03, .05)
            T = mz(A0, colg, lim(p['suelto'])); L1, L2 = s.L[l]
            K, A = dos_huesos(H, T, L1, L2, Rb @ V(0, .2, 1))
            Wp = W['Cuerpo']; Wm = alinea(Wp @ (s.pata[l]['K'] - s.pata[l]['H']), K - H) @ Wp; Wt = alinea(Wm @ (s.pata[l]['A'] - s.pata[l]['K']), A - K) @ Wm
            fz = W['Rata'] @ Rb @ V(0, 0, 1); yaw = math.atan2(float(fz[0]), float(fz[2]))
            Wpie = ry(yaw) @ giro(-p['dedos']*25 + 55*lim(p['suelto']), 0, 0)
            if abs(q['raizg'][0]) > 1 or abs(q['raizg'][2]) > 1: Wpie = W['Rata'] @ giro(55*lim(p['suelto']), 0, 0)
            loc['Muslo' + l] = Wp.T @ Wm; loc['Pierna' + l] = Wm.T @ Wt; loc['Pie' + l] = Wt.T @ Wpie
        W, pos = s.mundo(loc, tras)
        for l, sg in (('D', 1), ('I', -1)):
            ik = q['brazos'][l]['ik']
            if ik is None: continue
            if isinstance(ik, tuple) and len(ik) == 2 and ik[0] == 'horca':          # agarra el mango de la horca a esa altura (del reposo)
                g = s.m.horca['g']; hd = q['horca']; pt = V(g[0], ik[1], g[2])
                if hd is None: T = pos['ManoD'] + W['ManoD'] @ (pt - s.P['ManoD'])
                else: P_, R_ = colocar(s.m, W, pos, hd, 'Horca'); T = P_ + R_ @ (pt - g)
                T = T + W['Cuerpo'] @ V(sg*.012, 0, -.020)
            elif isinstance(ik, tuple) and ik[0] == 'pieza':          # ('pieza', nombre, desplazamiento, cuánto): la muñeca va a esa pieza
                T = pos[ik[1]] + W[ik[1]] @ np.asarray(ik[2], float); u = ik[3] if len(ik) > 3 else 1.0
                if u < 1: T = pos['Mano' + l]*(1 - u) + T*u
            else: T = np.asarray(ik, float)
            s._brazo_ik(l, sg, T, W, pos, loc)
            loc['Mano' + l] = giro(-q['brazos'][l]['muneca'], 0, 0)
            W, pos = s.mundo(loc, tras)
        return loc, tras, esc, W, pos


# ------------------------------------------------------------------------------ resortes de lo que cuelga
CUELGA = [('OrejaD', 5.0, .30, 16, .6), ('OrejaI', 4.6, .30, 16, .6), ('Cascabel', 3.0, .22, 50, 1.4), ('Tirante', 2.6, .25, 50, 1.6), ('Bigotes', 6.0, .35, 14, .5), ('Espiga', 4.0, .25, 30, 1.2),
          ('Cola2', 2.2, .35, 18, .7), ('Cola4', 2.0, .35, 22, .8), ('Cola6', 1.8, .35, 26, .9)]
class Resortes:
    """Cada pieza que cuelga es un péndulo con resorte: la empujan la aceleración de su punto de giro y el viento."""
    def __init__(s): s.e = {n: [np.zeros(2), np.zeros(2)] for n, *_ in CUELGA}; s.ant = None
    def paso(s, pos, W, dt, viento=0.0):
        out = {}; ant = s.ant or {n: [pos[n], pos[n]] for n in s.e}
        for n, hz, fr, tope, peso in CUELGA:
            if n not in pos: continue
            p0, p1 = ant[n]; a = (pos[n] - 2*p1 + p0)/(dt*dt) if s.ant else np.zeros(3); loc = W[n].T @ a
            obj = np.array([-loc[2], loc[0]])*.020*peso + np.array([viento*6, 0])
            x, v = s.e[n]; w = TAU*hz; acc = w*w*(obj - x) - 2*fr*w*v; v = v + acc*dt; x = x + v*dt; x = np.clip(x, -tope, tope); s.e[n] = [x, v]
            out[n] = giro(x[0], 0, x[1])
        s.ant = {n: [ant[n][1], pos[n]] for n in s.e}; return out


def colocar(m, W, pos, d, base_pieza):
    """Mundo de una pieza suelta: dict(en=pieza, p=punto del reposo, g=giro) o dict(p=mundo, g=giro); con q/u mezcla dos lugares."""
    def mundo_(p, en):
        p = np.asarray(p, float); return p if not en else pos[en] + W[en] @ (p - m.piezas[en]['pivote'])
    p = mundo_(d.get('p', m.piezas[base_pieza]['pivote']), d.get('en'))
    R = giro(*d.get('g', (0, 0, 0)))
    if d.get('en') and d.get('gira_con', True): R = W[d['en']] @ R
    if 'q' in d:
        u = d['u']; p = p*(1 - u) + mundo_(d['q'], d.get('en_q'))*u
        R2 = giro(*d.get('g2', d.get('g', (0, 0, 0)))); R2 = W[d['en_q']] @ R2 if d.get('en_q') else R2
        R = R if u < .5 else R2
    return p, R

def suelta(m, nombre, W, pos, o, d):
    """Pone una pieza colgada de la raíz donde diga d (en el mundo). Con hasta=punto (o 'horca', la punta de abajo del mango),
    la pieza (que mide 1 hacia +y) se estira desde p hasta ese punto: así se dibuja la soga."""
    p, R = colocar(m, W, pos, d, nombre); Pc = m.piezas['Rata']['pivote']; base = m.piezas[nombre]['pivote']
    s = d.get('s', 1.0); s = np.ones(3)*max(.002, s) if np.isscalar(s) else np.asarray(s, float)
    if 'hasta' in d:
        if isinstance(d['hasta'], str): HP, HR = REF['_horca']; e = HP + HR @ (V(0, .015, 0) - V(0, m.horca['g'][1], 0))
        else: e = np.asarray(d['hasta'], float)
        L = float(np.linalg.norm(e - p)); R = alinea(V(0, 1, 0), e - p) if L > 1e-6 else np.eye(3); s = np.array([1.0, max(.002, L), 1.0])*(1 if d.get('s', 1.0) > .01 else .002)
    o[nombre] = dict(r=W['Rata'].T @ R, t=W['Rata'].T @ (p - pos['Rata']) - (base - Pc), s=s)


def hornear(m, nombre, T, f, fps=30, bucle=None):
    esq = Rata(m); r = Resortes(); dt = 1/fps; n = int(round(T*fps)); bucle = nombre.endswith('_loop') if bucle is None else bucle
    pases = list(range(n + 1)) if not bucle else list(range(n)) + list(range(n + 1))
    cuadros = {}
    for i, k in enumerate(pases):
        t = k*dt; q = f(t); loc, tras, esc, W, pos = esq.resolver(q, t); extra = r.paso(pos, W, dt, q.get('viento', 0))
        if not bucle or i >= n: cuadros[round(t, 5)] = (q, loc, tras, esc, W, pos, extra)
    def pose(t):
        q, loc, tras, esc, W, pos, extra = cuadros[min(cuadros, key=lambda x: abs(x - t))]; o = {}
        for nn in m.orden:
            R = loc.get(nn, np.eye(3))
            if nn in extra: R = R @ extra[nn]
            d = {'r': R}
            if nn in tras: d['t'] = tras[nn]
            if nn in esc: d['s'] = esc[nn]
            o[nn] = d
        vis = max(.002, q.get('visible', 1.0))
        hd = dict(q['horca'] if q['horca'] is not None else dict(en='ManoD')); hd.setdefault('s', vis if q.get('horca_visible') is None else q['horca_visible']); suelta(m, 'Horca', W, pos, o, hd)
        HP, HR = colocar(m, W, pos, hd, 'Horca'); REF['_horca'] = (HP, HR)
        md = dict(q['mazorca'] if q['mazorca'] is not None else dict(en='Cuerpo')); md.setdefault('s', vis); suelta(m, 'Mazorca', W, pos, o, md)
        pul = q['pulga']
        if pul is None:
            h = 'Sombrero'; base = m.piezas['Pulga']['pivote']
            if q['sombrero_mundo'] is None: pul = dict(en=h, g=(0, 30*math.sin(t*1.3), 0))
            else: P_, G_ = q['sombrero_mundo']; pul = dict(p=tuple(np.asarray(P_, float) + giro(*G_) @ (base - m.piezas[h]['pivote'])), g=G_)
        pul = dict(pul); pul.setdefault('s', vis); suelta(m, 'Pulga', W, pos, o, pul)
        for nn, d in q['fx'].items():
            if nn in m.piezas: suelta(m, nn, W, pos, o, d)
        if q['sombrero_mundo'] is not None:          # el sombrero se cae: se pone en el mundo
            p_, g_ = q['sombrero_mundo']; Wp = W['Cabeza']; Pw = pos['Cabeza']; o['Sombrero'] = dict(r=Wp.T @ giro(*g_), t=Wp.T @ (np.asarray(p_, float) - Pw) - (m.piezas['Sombrero']['pivote'] - m.piezas['Cabeza']['pivote']))
        return o
    m.clip(nombre, T, pose, fps)


# ------------------------------------------------------------------------------ ayudas para los clips
REF = {}
def respira(t, T=2.2): return .5 - .5*math.cos(TAU*t/T)
def parpadea(t, *cuando): return max([campana(t, c, .09) for c in cuando] + [0.0])
def BR(**k): b = brazo(**k); return dict(D=b, I=b)
def PA(**k): p = pata(**k); return dict(D=p, I=p)
def cerca(p, q, u): return tuple(np.asarray(p, float)*(1 - u) + np.asarray(q, float)*u)
def mano_d(**k): return dict(D=brazo(**k), I=brazo())
def estrella(t, t0, c, i=0, dur=.5, alto=.12, s=1.0):
    u = (t - t0)/dur
    if not 0 <= u <= 1: return {}
    return {f'FxEstrella{i % 3}': dict(p=tuple(np.asarray(c, float) + V(0, alto*math.sin(math.pi*u), 0)), g=(0, 0, 400*u), s=math.sin(math.pi*u)*s)}
def nube(t, t0, c, nombre='FxPolvo', n=4, dur=.9, sube_=.20, abre=.20, tam=1.0, hacia=(0, 0, 0)):
    o = {}
    for i in range(n):
        u = (t - t0 - .05*i)/dur
        if 0 <= u <= 1: a = TAU*i/n; o[f'{nombre}{i}'] = dict(p=tuple(np.asarray(c, float) + V(math.sin(a)*abre*u, sube_*u, math.cos(a)*abre*u) + np.asarray(hacia, float)*u), g=(0, 90*u + 40*i, 0), s=tam*(.4 + .9*u)*math.sin(math.pi*min(1, u*1.3)))
    return o
def chispas(t, t0, c, nombre='FxGrano', n=8, dur=.8, fuerza=.6, i0=0, hacia=(0, 0, 0), s=1.0):
    o = {}
    for i in range(n):
        u = (t - t0)/dur
        if 0 <= u <= 1:
            a = TAU*(i + .3)/n; v = V(math.sin(a)*fuerza*.5, fuerza*(.6 + .3*((i*5) % 3)/2), math.cos(a)*fuerza*.5) + np.asarray(hacia, float); tt = u*dur
            p = np.asarray(c, float) + V(v[0]*tt, v[1]*tt - 2.6*tt*tt, v[2]*tt); rebota = p[1] < .012; p[1] = max(p[1], .012)
            o[f'{nombre}{(i + i0) % 10 if nombre == "FxGrano" else (i + i0) % 4}'] = dict(p=tuple(p), g=(200*tt + 40*i, 300*tt, 90*i), s=s*(1 - sube(u, .85, 1)))
    return o

def HA(pitch, adelante, codo):
    """Muñeca derecha para que la horca quede con ese cabeceo (0 = parada, 90 = apuntando adelante)."""
    return -pitch - adelante - codo
def ojea(t, *K): return k1(t, *K)
def cola_viva(t, k=1.0, **x): c = colita(onda=8*k, vel=.35); c.update(x); return c


# ------------------------------------------------------------------------------ clips: espera
T_IDLE = 4.0
def p_idle(t):
    """Quieta, apoyada en la horca: respira con la panza, olfatea a ratos, mueve las orejas por separado y mira a un lado y al otro."""
    b = respira(t, 2.0); mira = k1(t, (0, 0), (.7, 0), (.85, 22, 'd'), (1.8, 22), (1.95, -18, 'd'), (3.0, -18), (3.2, 0, 'd'))
    nz = .25 + .75*(pulso(t, .2, .3, .9, 1.0) + pulso(t, 2.4, 2.5, 3.0, 3.1))
    return con(respira=b, cuerpo=(0, .003*b, 0), giro=(2*b, 0, 0), cuello=(-2, mira*.35, 0), cabeza=(2 - 3*nz, mira*.65, 3*math.sin(TAU*t/T_IDLE)), nariz=nz, parp=(parpadea(t, 1.4, 3.6) + .10,)*2,
               orejas=((8*campana(t, 1.2, .15), 0), (8*campana(t, 2.7, .15), 0)), cola=cola_viva(t), brazos=dict(D=brazo(), I=brazo(adelante=8*b, codo=10)))

T_OLF = 3.6
def p_olfatea(t):
    """Algo huele raro: se para en las patas de atrás, estira el cuello y olfatea a tirones para todos lados... nada. Baja desconfiada."""
    up = pulso(t, .2, .55, 2.8, 3.3); mira = k1(t, (0, 0), (.6, 0), (.7, 30, 'p'), (1.2, 30), (1.3, -28, 'p'), (1.8, -28), (1.9, 10, 'p'), (2.5, 10), (2.7, 0))
    alto = k1(t, (0, 0), (.6, 0), (.7, -10, 'p'), (1.2, -10), (1.3, 6, 'p'), (1.8, 6), (1.9, -18, 'p'), (2.5, -18), (2.7, 0))
    return con(respira=.6, cuerpo=(0, .060*up, -.02*up), giro=(-18*up, 0, 0), cuello=(-15*up, mira*.4, 0), cabeza=(-10*up + alto, mira*.6, 0), nariz=.3 + .7*up, orejas=((-10*up, 0),)*2,
               ojos=(mira*.2, 0), parp=(.1 + .3*pulso(t, 2.6, 2.8, 3.2, 3.5),)*2, ceja=(6 + 14*pulso(t, 2.6, 2.8, 3.2, 3.5),)*2, brazos=dict(D=brazo(adelante=10*up), I=brazo(adelante=55*up, codo=70*up, muneca=-30*up)),
               patas=PA(dedos=.5*up), cola=cola_viva(t, alza=-8*up))

T_RAS = 3.4
def p_rasca(t):
    """Se rasca la oreja con la mano a toda velocidad, con cara de gusto... y la pulga sale volando del sombrero, mareada."""
    r = pulso(t, .3, .55, 2.2, 2.5); v = r*math.sin(t*44); gusto = pulso(t, .7, .9, 2.0, 2.3)
    R = REF['pulga']; pul = None
    if 1.0 < t < 3.0:
        u = sube(t, 1.0, 1.6); u2 = sube(t, 2.3, 3.0); pul = dict(p=tuple(np.asarray(R, float) + V(-.20*u + .20*u2, .25*math.sin(math.pi*u) + .03*(1 - u2)*(u > .99) + .25*math.sin(math.pi*u2), .08*u - .08*u2)), g=(0, 300*t, 200*t))
    return con(respira=.5, giro=(0, 0, -10*r), cuello=(0, 0, -12*r), cabeza=(6*r, 8*r, -22*r + 3*v), parp=(.85*gusto + .1, .85*gusto + .1), ceja=(-10*gusto, -10*gusto), boca=6*gusto, nariz=.2,
               orejas=((0, 0), (10*r + 6*v, 18*r)), brazos=dict(D=brazo(), I=brazo(ik=tuple(REF['oreja_i'] + V(-.02 + .015*v, -.03 + .012*v, -.01)), muneca=-30)), cola=cola_viva(t, onda=8 + 10*gusto, vel=.35 + .8*gusto),
               patas=dict(D=pata(), I=pata(dedos=gusto*abs(math.sin(t*20)))), pulga=pul)

T_MAZ = 5.0
def p_mazorca(t):
    """Saca la mazorca del bolsillo, la huele, la roe a toda máquina como máquina de escribir (vuelan granos), eructa y la guarda."""
    saca = sube(t, .3, .7); come = pulso(t, 1.2, 1.4, 3.3, 3.5); guarda = sube(t, 4.1, 4.6); ch = come*abs(math.sin(t*38))
    boca_ = REF['boca']
    if t < 1.0: mz_ = dict(en='Cuerpo', q=tuple(boca_ + V(-.030, -.030, .010)), en_q='Cabeza', u=sube(t, .35, 1.0), g=(0, 0, 0), g2=(0, 0, 90))
    elif t < 4.1: mz_ = dict(p=tuple(boca_ + V(-.030 + .040*math.sin((t - 1.2)*5)*come, -.030, .010)), en='Cabeza', g=(0, 0, 90 + 15*math.sin((t - 1.2)*5)*come))
    else: mz_ = dict(p=tuple(boca_ + V(-.030, -.030, .010)), en='Cabeza', q=tuple(REF['mazorca']), en_q='Cuerpo', u=sube(t, 4.1, 4.6), g=(0, 0, 90), g2=(0, 0, 0))
    fx = {}
    for k in range(5): fx.update(chispas(t, 1.5 + .35*k, boca_ + V(0, -.04, .02), n=2, dur=.7, fuerza=.45, i0=2*k, hacia=(.3*math.sin(k*2.1), 0, .25)))
    eructo = pulso(t, 3.7, 3.8, 4.0, 4.2)
    return con(
               respira=.4 + .4*eructo, giro=(6*come, 0, 0), cuello=(8*come - 10*eructo, 0, 0), cabeza=(8*come - 15*eructo, -6*come, 0), boca=6*saca + 18*ch + 26*eructo, nariz=.9*pulso(t, .9, 1.0, 1.2, 1.3) + .2,
               parp=(.5*come + .6*eructo, .5*come + .6*eructo), ceja=(-8*come, -8*come), orejas=((-8*eructo, 6*come), (-8*eructo, 6*come)), aplasta=1 + .04*eructo,
               brazos=dict(D=brazo(), I=brazo(ik=tuple(mz_ik(t)))), mazorca=mz_, fx=fx, cola=cola_viva(t, onda=8 + 8*come, vel=.35 + .6*come))
def mz_ik(t):
    """Dónde va la muñeca izquierda en el clip de la mazorca."""
    a = REF['mano_i']; b = REF['mazorca'] + V(-.030, -.015, .010); c = REF['boca'] + V(-.045, -.090, -.010)
    if t < .3: return cerca(a, b, sube(t, 0, .3))
    if t < 1.0: return cerca(b, c, sube(t, .35, 1.0))
    if t < 4.1: return tuple(np.asarray(c, float) + V(.030*math.sin((t - 1.2)*5)*pulso(t, 1.2, 1.4, 3.3, 3.5), 0, 0))
    if t < 4.6: return cerca(c, b, sube(t, 4.1, 4.6))
    return cerca(b, a, sube(t, 4.6, 5.0))

T_CAS = 3.4
def p_cascabel(t):
    """Agarra el cascabel del gato que lleva de trofeo y te lo hace sonar en la cara, burlona, con una risita de rata."""
    ag = pulso(t, .3, .6, 2.6, 2.9); su = ag*math.sin(t*30); rie = pulso(t, .9, 1.1, 2.4, 2.8); ri = rie*abs(math.sin(t*16))
    cas = REF['cascabel']
    return con(respira=.5 + .3*ri, giro=(-4*rie, 0, 0), cuerpo=(0, .006*ri, 0), cuello=(-6*rie, 0, 0), cabeza=(-8*rie + 4*ri, 10*rie, 8*rie), boca=8*ri + 4*rie, parp=(.45*rie, .45*rie), ceja=(-12*rie, -12*rie),
               orejas=((0, 8*ri), (0, 8*ri)), nariz=.3, brazos=dict(D=brazo(), I=brazo(ik=tuple(cerca(REF['mano_i'], cas + V(-.025, -.040 + .008*su, .045 + .008*su), ag)), muneca=-20)),
               cola=cola_viva(t, onda=8 + 12*rie, vel=.35 + .9*rie, punta=10*rie))

T_TRA = 4.6
def p_ratonera(t):
    """Se acuerda de la ratonera de la cola: la trae adelante, tira para sacársela... y la barra le aprieta los dedos. Sacude la mano y sopla."""
    trae = pulso(t, .2, .7, 3.6, 4.2); tira = pulso(t, 1.1, 1.3, 1.9, 2.0); pum = sube(t, 1.95, 2.0); duele = pulso(t, 2.0, 2.1, 3.4, 3.8); sac = pulso(t, 2.1, 2.2, 3.0, 3.2)*math.sin(t*40)
    barra = pulso(t, 1.3, 1.5, 1.92, 1.97)*.85
    rt = REF['ratonera']
    return con(respira=.6, giro=(10*trae - 6*duele, -20*trae, 0), cuello=(10*trae - 10*duele, -20*trae, 0), cabeza=(14*trae - 15*duele, -10*trae + 20*duele, 10*duele), parp=(.2*trae - .25*pulso(t, 1.98, 2.0, 2.3, 2.5) + .5*pulso(t, 2.6, 2.8, 3.2, 3.6),)*2,
               ceja=(-10*tira + 26*duele,)*2, boca=10*tira + 20*pulso(t, 1.98, 2.05, 2.3, 2.6) + 10*pulso(t, 2.8, 3.0, 3.3, 3.6), orejas=((-15*duele, 0),)*2,
               cola=colita(alza=30*trae + 12*tira, lado=100*trae, onda=6*(1 - trae), vel=.35, enrosca=40*trae), barra=barra,
               brazos=dict(D=brazo(), I=brazo(ik=('pieza', 'Ratonera', (0, .03 + .04*sac*duele, .01), sube(t, .4, .8)*(1 - sube(t, 3.4, 3.9))*(1 - .5*duele)), muneca=-20 + 30*sac*duele)),
               fx=estrella(t, 1.97, (-.20, .32, .14), 0, .45, .10, .7))

T_ROE = 4.4
def p_roe(t):
    """Afila los dientes royendo el mango de la horca: saltan astillas; después se mira los dientes con orgullo (brillan)."""
    lleva = pulso(t, .2, .6, 2.9, 3.3); roe = pulso(t, .7, .8, 2.7, 2.8); r = roe*abs(math.sin(t*34)); org = pulso(t, 3.2, 3.4, 4.0, 4.3)
    fx = {}
    for k in range(4): fx.update(chispas(t, .9 + .45*k, REF['boca'] + V(.05, -.03, .0), 'FxAstilla', n=2, dur=.6, fuerza=.4, i0=2*k, hacia=(.3, 0, .1)))
    fx.update(estrella(t, 3.4, REF['boca'] + V(0, -.02, .03), 1, .5, .02, .45))
    return con(respira=.5, giro=(8*lleva, 18*lleva, 0), cuello=(10*lleva - 6*org, 20*lleva, 0), cabeza=(6*lleva - 10*org, 25*lleva, -10*lleva), boca=14*r + 16*org, parp=(.5*roe, .5*roe), ceja=(-12*roe - 8*org,)*2,
               brazos=dict(D=brazo(adelante=30*lleva, abre=-20*lleva, gira=-30*lleva, codo=40*lleva, muneca=HA(-55*lleva, 30*lleva, 40*lleva) + 55*lleva*0), I=brazo(ik=('horca', .55))), fx=fx,
               nariz=.3 + .5*roe, cola=cola_viva(t, onda=8 + 6*roe))

T_PUL = 4.8
def p_pulga(t):
    """La pulga salta del sombrero a la punta de la nariz: se pone bizca, le tira un manotazo... y se pega ella misma en la nariz. La pulga vuelve, riéndose."""
    R = REF['pulga']; nz = REF['nariz'] + V(0, .016, .004)
    if t < .3 or t > 4.5: pul = None
    elif t < 1.0: u = sube(t, .3, 1.0); pul = dict(p=tuple(np.asarray(cerca(R, nz, u), float) + V(0, .20*math.sin(math.pi*u), 0)), g=(0, 0, 360*u))
    elif t < 2.25: pul = dict(en='Cabeza', p=tuple(REF['nariz'] + V(0, .014, .004)), g=(0, 180 + 20*math.sin(t*9), 0))
    else: u = sube(t, 2.25, 3.0); u2 = sube(t, 3.6, 4.5); pul = dict(p=tuple(np.asarray(cerca(nz, R, u2), float) + V(.10*u*(1 - u2) - .10*u2*0, .22*math.sin(math.pi*u) + .10*u*(1 - u2) + .2*math.sin(math.pi*u2), .10*u*(1 - u2))), g=(0, 300*t, 0))
    biz = pulso(t, .9, 1.1, 2.2, 2.3); man = pulso(t, 1.9, 2.15, 2.25, 2.6); pega = campana(t, 2.25, .10); dol = pulso(t, 2.3, 2.4, 3.4, 3.8)
    return con(respira=.5, cuello=(-6*biz + 10*pega, 0, 0), cabeza=(-8*biz + 15*pega, 0, 8*dol), ojos=(0, -10*biz), parp=(.15*biz + .8*pega + .3*dol, .15*biz + .8*pega + .3*dol), ceja=(-14*biz + 18*dol,)*2, nariz=.1 + .9*dol,
               boca=8*dol, orejas=((-10*dol, 0),)*2, brazos=dict(D=brazo(), I=brazo(ik=tuple(cerca(REF['mano_i'], REF['nariz'] + V(-.04 + .03*man, -.03, -.06 + .05*man), man + .4*dol)), muneca=-40)),
               pulga=pul, fx=estrella(t, 2.25, REF['nariz'] + V(0, .04, .03), 0, .45, .12, .7), cola=cola_viva(t))

T_DOR = 4.0
def p_duerme(t):
    """Duerme sentada abrazando la horca: la cabeza cae, las orejas caídas, la panza sube y baja; la cola se enrosca."""
    b = respira(t, T_DOR)
    return con(respira=.2 + .7*b, aplasta=.95 + .03*b, cuerpo=(0, -.040, -.01), giro=(12, 0, 4), cuello=(25, 0, 6), cabeza=(28 + 3*b, -8, 14), parp=(1, 1), ceja=(-8, -8), boca=4*b, nariz=.05,
               orejas=((-15, 25), (-15, 25)), patas=PA(dedos=.3), brazos=dict(D=brazo(adelante=6, codo=10), I=brazo(ik=('horca', .42))), horca=dict(en='ManoD', g=(-6, 0, -8)),
               cola=colita(alza=-6, lado=40, onda=3, vel=.25, enrosca=-60), sombrero=(14, 0, 8, -.010))

T_CAM = .90; V_CAM = .45
def p_caminar(t):
    """Camina encorvada, apoyando la horca como bastón cada dos pasos; la cabeza adelante y la cola culebrea."""
    u = (t % T_CAM)/T_CAM; L = V_CAM*T_CAM*.55
    def pie(f):
        x = (u + f) % 1.0
        if x < .58: return pata(z=L*(.5 - x/.58))
        k = (x - .58)/.42; return pata(z=L*(-.5 + suave(k)), y=.045*math.sin(math.pi*k), dedos=.4*math.sin(math.pi*k))
    w = math.sin(TAU*u)
    return con(respira=.5, cuerpo=(0, .010*abs(math.sin(TAU*u)), 0), giro=(8, 5*w, 4*w), patas=dict(D=pie(0), I=pie(.5)), cuello=(-4, -5*w, 0), cabeza=(-2, -4*w, 0), nariz=.6,
               brazos=dict(D=brazo(adelante=18*w, codo=8 - 8*w, muneca=HA(0, 18*w, 8 - 8*w) + 6*w), I=brazo(adelante=-22*w, codo=25)), cola=colita(onda=16, vel=1/T_CAM, alza=-2), orejas=((4*w, 0), (-4*w, 0)))

T_COR = .50; V_COR = 1.55
def p_correr(t):
    """Corre agachada y rapidísimo, con la horca adelante como lanza y las orejas para atrás; la cola sale derecha detrás."""
    u = (t % T_COR)/T_COR; L = V_COR*T_COR*.48
    def pie(f):
        x = (u + f) % 1.0
        if x < .45: return pata(z=L*(.5 - x/.45))
        k = (x - .45)/.55; return pata(z=L*(-.5 + suave(k)), y=.07*math.sin(math.pi*k), dedos=.6*math.sin(math.pi*k))
    w = math.sin(TAU*u)
    return con(respira=.8, cuerpo=(0, .018*abs(w) - .03, .02), giro=(28, 4*w, 3*w), patas=dict(D=pie(0), I=pie(.5)), cuello=(-22, 0, 0), cabeza=(-14, -3*w, 0), nariz=.4, boca=8,
               brazos=dict(D=brazo(adelante=62, codo=20, muneca=HA(40, 62, 20)), I=brazo(ik=('horca', .62))), cola=colita(alza=10, onda=10, vel=1/T_COR), orejas=((-30, 10), (-30, 10)), ceja=(18, 18), viento=.6)

T_VIO = 1.7
def p_te_vio(t):
    """¡Te vio!: da un respingo, se para en las patas de atrás con las orejas paradas, y te sisea mostrando los dientes con la horca en guardia."""
    s_ = sube(t, .08, .2); sis = pulso(t, .45, .65, 1.25, 1.6); w = math.sin(t*50)
    return con(respira=.8, cuerpo=(0, .05*pulso(t, .08, .16, .25, .45) + .03*s_, -.02*s_), aplasta=1 + .07*pulso(t, .08, .16, .25, .45), giro=(-14*s_ + 18*sis, 0, 0), cuello=(-12*s_ + 6*sis, 0, 0),
               cabeza=(-6*s_ + 2*sis*w, 0, 0), boca=34*sis + 2*sis*w, nariz=.9*s_, parp=(-.25*s_,)*2, ceja=(26*sis - 8*s_,)*2, orejas=((-12*s_ - 25*sis, 0),)*2,
               brazos=dict(D=brazo(adelante=40*sis, codo=40*sis, muneca=HA(55*sis, 40*sis, 40*sis)), I=brazo(ik=('horca', .55))), sombrero=(0, 0, 0, .035*pulso(t, .08, .16, .25, .45)),
               cola=colita(alza=20*s_, onda=4, vel=2, punta=30*sis), fx={'FxAviso': dict(p=(0, 1.08 + .05*s_, .10), s=1.2*pulso(t, .06, .2, .9, 1.1))})


# ------------------------------------------------------------------------------ clips: pelea
T_HOR = 1.4; T_HOR_GOLPE = .70
def p_horcazo(t):
    """Horcazo (su golpe de siempre): echa la horca atrás con las dos manos, se agacha... y la clava adelante dando un paso largo."""
    c = pulso(t, .05, .5, .6, .66); g = pulso(t, .6, T_HOR_GOLPE, .85, 1.2)
    a = 50 + 50*g - 15*c; cd = 30*(1 - g) + 30*c; pit = 66 - 4*g
    return con(respira=.7, giro=(-6*c + 14*g, 10*c - 6*g, 0), cuerpo=(0, -.03*c - .02*g, -.03*c + .14*g), cuello=(-10*c - 8*g, -8*c, 0), cabeza=(-6*c + 6*g, -6*c, 0), boca=10*c + 24*g, ceja=(26, 26), parp=(.15,)*2,
               orejas=((-25, 6),)*2, brazos=dict(D=brazo(adelante=a, codo=cd, muneca=HA(pit, a, cd)), I=brazo(ik=('horca', .62))),
               patas=dict(D=pata(z=-.02*c + .10*g), I=pata(z=-.04*c - .03*g)), cola=colita(alza=6 + 12*g, onda=4, vel=1.5, punta=20*g), fx=estrella(t, T_HOR_GOLPE, (.12, .48, .98), 0, .4, .1))

T_BAR = 1.8; T_BAR_GOLPE = .86
def p_barrido(t):
    """Barrido: gira entera con la horca estirada a la altura de la cintura y deja un arco rojo alrededor."""
    c = pulso(t, .05, .5, .55, .6); gira = k1(t, (0, 0), (.5, 30), (.62, 30), (1.12, -330, 'd'), (1.6, -360)); g = pulso(t, .6, .7, 1.05, 1.3)
    a = 70 + 10*g; cd = 15; pit = 74
    fx = {}
    if .62 < t < 1.25: fx['FxTajo'] = dict(p=(0, .34, 0), g=(0, gira + 100, 0), s=np.array([1.0, 1.0, 1.0])*math.sin(math.pi*sube(t, .62, 1.25)))
    return con(respira=.8, raizg=(0, gira, 0), giro=(10 + 8*g, 0, -6*g), cuerpo=(0, -.03*c - .02*g, 0), cuello=(-8*g, 20*g, 0), cabeza=(-4*g, 15*g, 0), boca=14*g, ceja=(24, 24), orejas=((-30*g, 20*g),)*2,
               brazos=dict(D=brazo(adelante=a, abre=40*g, codo=cd, muneca=HA(pit, a, cd)), I=brazo(ik=('horca', .55))), patas=PA(z=0.0), cola=colita(alza=14*g, onda=4, vel=1.2, lado=-50*g), fx=fx, viento=.8*g)

T_MOR = 1.2; T_MOR_GOLPE = .56
def p_mordisco(t):
    """Mordisco: se agacha, abre la boca enorme con los dientes amarillos al frente y se tira de cabeza a morder; cierra de golpe."""
    c = pulso(t, .05, .4, .48, .52); g = pulso(t, .48, T_MOR_GOLPE, .70, 1.0); cierra = sube(t, T_MOR_GOLPE - .02, T_MOR_GOLPE + .02)
    return con(respira=.7, giro=(-6*c + 16*g, 0, 0), cuerpo=(0, -.04*c, -.03*c + .18*g), aplasta=1 - .05*c, cuello=(-20*c + 8*g, 0, 0), cabeza=(-14*c - 4*g, 0, 0), boca=40*c + 40*g*(1 - cierra) + 4*cierra*g,
               ceja=(28, 28), parp=(-.1*c,)*2, orejas=((-35*(c + g), 0),)*2, nariz=1.0*c, brazos=dict(D=brazo(adelante=20*g, codo=10, muneca=HA(30*g, 20*g, 10)), I=brazo(adelante=30*g, codo=40, abre=-10)),
               patas=dict(D=pata(z=.08*g), I=pata(z=-.02*g)), cola=colita(alza=10*g, punta=30*g, onda=3, vel=2), fx=estrella(t, T_MOR_GOLPE, (0, .58, .62), 0, .35, .08, .7))

T_RTZ = 1.7; T_RTZ_GOLPE = .88
def p_ratonerazo(t):
    """Ratonerazo: gira la cola hacia atrás para tomar impulso y la barre en un latigazo de costado: la ratonera se abre y muerde."""
    c = pulso(t, .05, .55, .74, .78); g = pulso(t, .74, T_RTZ_GOLPE, 1.05, 1.45); w = sube(t, .74, T_RTZ_GOLPE)
    return con(respira=.7, raiz=(0, 0, .12*g), giro=(4*g, -25*c + 60*g, 0), cuello=(0, 20*c - 40*g, 0), cabeza=(-6*c + 4*g, 15*c - 30*g, 0), boca=8 + 20*g, ceja=(28, 28), orejas=((-20, 0),)*2,
               cola=colita(alza=20*c + 15*g, lado=-50*c + 130*w*(1 - sube(t, 1.05, 1.45)), onda=2, vel=1.5, enrosca=10*g, punta=20*c), barra=pulso(t, .45, .6, T_RTZ_GOLPE - .02, T_RTZ_GOLPE),
               brazos=dict(D=brazo(adelante=20, codo=20, muneca=HA(10, 20, 20)), I=brazo(adelante=20*c, abre=-30*c, codo=40)), patas=dict(D=pata(z=.06*g), I=pata(z=.02*g)),
               fx={**estrella(t, T_RTZ_GOLPE, (.05, .30, .55), 0, .4, .1), **chispas(t, T_RTZ_GOLPE, V(.05, .20, .55), 'FxAstilla', n=4, dur=.6, fuerza=.5)}, viento=.5*g)

T_PES = 2.6; T_PES_GOLPE = 1.25
def p_peste(t):
    """Peste: toma aire (se infla, la nariz le tiembla)... y estornuda una nube verde de peste con motas rojas que envenena lo que toca."""
    aire = sube(t, .1, 1.0)*(1 - sube(t, T_PES_GOLPE - .05, T_PES_GOLPE + .05)); est = pulso(t, T_PES_GOLPE - .05, T_PES_GOLPE + .03, 1.45, 1.9)
    fx = {}
    for i in range(4):
        u = (t - T_PES_GOLPE - .06*i)/1.1
        if 0 <= u <= 1: a = (i - 1.5)*.45; fx[f'FxEspora{i}'] = dict(p=(math.sin(a)*1.0*u, .58 - .25*u + .1*math.sin(i), .45 + 1.1*u*math.cos(a)), g=(0, 70*u + 50*i, 0), s=(.6 + 1.6*u)*math.sin(math.pi*min(1, u*1.2)))
    return con(respira=.3 + .7*aire, aplasta=1 + .04*aire, giro=(-14*aire + 16*est, 0, 0), cuello=(-15*aire + 10*est, 0, 0), cabeza=(-15*aire - 2*est, 0, 0), boca=6*aire + 34*est, nariz=.3 + .7*aire,
               parp=(.3*aire + .9*est,)*2, ceja=(-15*aire + 15*est,)*2, orejas=((-15*est, 0),)*2, cuerpo=(0, -.02*est, .05*est), sombrero=(-15*est, 0, 0, .04*est),
               brazos=dict(D=brazo(), I=brazo(adelante=20*aire, codo=30)), cola=colita(alza=20*est, onda=6, vel=1, punta=30*est), fx=fx, viento=.4*est)

T_LLA = 2.8; T_LLA_SALEN = 1.05
def p_llamada(t):
    """Llamada del granero: golpea el suelo con la horca y chilla; tres ratitas salen del suelo entre polvo y corren hacia adelante."""
    al = pulso(t, .1, .45, .55, .62); pum = pulso(t, .55, .62, .9, 1.3); chi = pulso(t, .8, .95, 1.6, 2.0)
    fx = nube(t, .62, (.16, .03, .25), 'FxPolvo', 4, .8, .15, .25)
    for i in range(3):
        u = (t - T_LLA_SALEN - .12*i)/1.5
        if 0 <= u <= 1:
            x0 = (i - 1)*.30; z = .45 + 1.2*u; x = x0 + .10*math.sin(u*14 + i)
            fx[f'FxRatita{i}'] = dict(p=(x, .03*abs(math.sin(u*30)) - .05*(1 - sube(u, 0, .12)), z), g=(0, 35*math.cos(u*14 + i), 0), s=2.4*sube(u, 0, .1)*(1 - sube(u, .9, 1)))
    return con(respira=.7, cuerpo=(0, .04*al, 0), giro=(-10*al + 6*pum - 12*chi, 0, 0), cuello=(-15*chi, 0, 0), cabeza=(-22*chi, 0, 0), boca=36*chi, nariz=.8*chi, ceja=(-10*chi, -10*chi),
               orejas=((-20*chi, 0),)*2, brazos=dict(D=brazo(adelante=25*al - 10*pum, codo=20, muneca=HA(0, 25*al - 10*pum, 20)), I=brazo(ik=('horca', .55))),
               horca=dict(en='ManoD', p=tuple(np.asarray(REF['horca_g'], float) + V(0, .10*al - .02*pum, 0))), cola=colita(alza=16*chi, onda=8, vel=1.5, punta=20*chi), fx=fx)

T_GRA = 2.0; T_GRA_SUELTA = 1.0
def p_granos(t):
    """Metralla de maíz: muerde la mazorca a toda velocidad con las mejillas llenas... y escupe una ráfaga de granos hacia adelante."""
    saca = sube(t, .05, .35); come = pulso(t, .35, .45, .85, .95); esc = pulso(t, .95, 1.0, 1.45, 1.6); guarda = sube(t, 1.6, 1.95)
    b = REF['boca']; ch = come*abs(math.sin(t*40))
    if t < .35: mz_ = dict(en='Cuerpo', q=tuple(b + V(-.020, -.050, .020)), en_q='Cabeza', u=saca, g=(0, 0, 0), g2=(0, 0, 90))
    elif t < 1.6: mz_ = dict(en='Cabeza', p=tuple(b + V(-.020 - .06*esc, -.050 - .03*esc, .020)), g=(0, 0, 90))
    else: mz_ = dict(en='Cabeza', p=tuple(b + V(-.080, -.080, .020)), q=tuple(REF['mazorca']), en_q='Cuerpo', u=guarda, g=(0, 0, 90), g2=(0, 0, 0))
    fx = {}
    for k in range(10):
        u = (t - T_GRA_SUELTA - .045*k)/.45
        if 0 <= u <= 1: a = ((k*7) % 10 - 4.5)*.05; fx[f'FxGrano{k}'] = dict(p=(math.sin(a)*1.4*u, .58 - .18*u*u + .03*math.sin(k), .35 + 1.4*u*math.cos(a)), g=(400*u, 300*u, 0), s=1.2)
    ik = mz_ik_g(t)
    return con(respira=.5 + .5*come, aplasta=1 + .03*come, giro=(4*come - 8*esc, 0, 0), cuello=(6*come - 10*esc, 0, 0), cabeza=(6*come - 6*esc + 3*esc*math.sin(t*60), 0, 0), boca=16*ch + 22*esc, parp=(.4*come,)*2,
               ceja=(20, 20), orejas=((-12*esc, 0),)*2, brazos=dict(D=brazo(), I=brazo(ik=ik)), mazorca=mz_, fx=fx, cola=colita(onda=8, vel=1.2, punta=15*esc))
def mz_ik_g(t):
    a = REF['mano_i']; b = REF['mazorca'] + V(-.030, -.015, .010); c = REF['boca'] + V(-.045, -.090, -.010)
    if t < .05: return tuple(a)
    if t < .35: return cerca(b, c, sube(t, .05, .35))
    if t < 1.6: return tuple(np.asarray(c, float) + V(-.06, -.03, 0)*pulso(t, .95, 1.0, 1.45, 1.6))
    return cerca(c, a, sube(t, 1.6, 2.0))

# ------------------------------------------------------------------------------ ataques con el tridente (los nuevos)
def guardia(a=55, cd=20, pit=60):
    """Tridente con las dos manos, en guardia: la derecha arriba del mango y la izquierda más abajo."""
    return dict(D=brazo(adelante=a, codo=cd, muneca=HA(pit, a, cd)), I=brazo(ik=('horca', .62)))

T_TRI = 2.3; T_TRI_GOLPES = (.58, 1.08, 1.62)
def p_triple(t):
    """Tres estocadas: pincha adelante, vuelve, pincha otra vez dando un paso, y la tercera la clava con todo el cuerpo (destello rojo)."""
    g1, g2, g3 = T_TRI_GOLPES
    c = pulso(t, .05, .42, .50, .55); h1 = pulso(t, .50, g1, .66, .80); r1 = pulso(t, .72, .90, .98, 1.02); h2 = pulso(t, .98, g2, 1.16, 1.30)
    r3 = pulso(t, 1.22, 1.45, 1.52, 1.56); h3 = pulso(t, 1.52, g3, 1.85, 2.15); g = max(h1, h2, h3*1.2)
    paso = .10*sube(t, .5, g1) + .10*sube(t, .98, g2) + .16*sube(t, 1.52, g3)
    a = 50 + 42*g - 18*max(c, r1, r3); cd = 34*(1 - g) + 20*max(c, r1, r3); pit = 68 - 6*g
    fx = {}
    for i, gg in enumerate(T_TRI_GOLPES): fx.update(estrella(t, gg, (.13, .48 - .02*i, .98 + paso), i, .35, .08, .8 + .4*(i == 2)))
    if t > g3 - .03: fx['FxTajo'] = dict(p=(0, .46, paso - .3), g=(0, 0, 90), s=np.array([.35, 1, .55])*math.sin(math.pi*sube(t, g3 - .03, g3 + .25)))
    return con(respira=.8, raiz=(0, 0, paso), giro=(-8*max(c, r1, r3) + 14*g, 8*max(c, r1, r3) - 6*g, 0), cuerpo=(0, -.025*g, .10*g), cuello=(-10*g, -6*max(c, r1, r3), 0), cabeza=(4*g, 0, 0), boca=12 + 22*g, ceja=(30, 30),
               parp=(.12,)*2, orejas=((-28, 8),)*2, brazos=dict(D=brazo(adelante=a, codo=cd, muneca=HA(pit, a, cd)), I=brazo(ik=('horca', .62))),
               patas=dict(D=pata(z=.08*g), I=pata(z=-.03*g)), cola=colita(alza=8 + 14*g, onda=4, vel=2, punta=25*g), fx=fx)

T_EMB = 2.6; T_EMB_GOLPE = 1.32; EMB_LARGO = 1.55
def p_embestida(t):
    """Embestida: se agacha, rasca el suelo con la pata como toro y los ojos se le encienden; sale disparada con el tridente adelante,
    clava, y frena patinando entre polvo."""
    c = pulso(t, .05, .40, .95, 1.0); rasca = pulso(t, .35, .45, .85, .95)*math.sin(t*26); corre = sube(t, .95, T_EMB_GOLPE); fren = sube(t, T_EMB_GOLPE, 1.85)
    z = EMB_LARGO*corre**1.3 + .12*fren; aire = pulso(t, .95, 1.0, T_EMB_GOLPE - .04, T_EMB_GOLPE)
    u = (t*6) % 1.0; w = math.sin(TAU*u)*aire
    fx = nube(t, .45, (.08, .02, -.10), 'FxPolvo', 2, .5, .08, .10, .6)
    if 1.0 < t < 1.85:
        k = int((t - 1.0)/.12) % 4; t0 = 1.0 + .12*int((t - 1.0)/.12); fx[f'FxPolvo{k}'] = dict(p=(0, .05, mz(0, EMB_LARGO, sube(t0, .95, T_EMB_GOLPE))), g=(0, 40*k, 0), s=.6 + 2.0*(t - t0))
    fx.update(nube(t, T_EMB_GOLPE, (0, .02, EMB_LARGO + .10), 'FxPolvo', 4, .7, .12, .25, 1.1))
    if .98 < t < T_EMB_GOLPE + .1: fx['FxEstela'] = dict(p=(.12, .50, z + .78), s=np.array([1.4, 1.4, .3 + 1.2*sube(t, .98, 1.2)])*(1 - sube(t, T_EMB_GOLPE, T_EMB_GOLPE + .1)))
    fx.update(estrella(t, T_EMB_GOLPE, (.12, .50, EMB_LARGO + .82), 0, .45, .10, 1.2))
    a = 62 + 10*aire; cd = 18
    return con(respira=.9, raiz=(0, .03*abs(w), z), giro=(16*c + 22*aire - 10*pulso(t, T_EMB_GOLPE, 1.4, 1.6, 2.0), 0, 0), cuerpo=(0, -.05*c, .04*aire), aplasta=1 - .05*c, cuello=(-22*c - 14*aire, 0, 0), cabeza=(-10*c - 6*aire, 0, 0),
               boca=10 + 26*aire, ceja=(34, 34), parp=(-.1*c,)*2, ojos=(0, 0), orejas=((-35*(c + aire), 0),)*2, nariz=.6*c, brazos=dict(D=brazo(adelante=a, codo=cd, muneca=HA(48, a, cd)), I=brazo(ik=('horca', .62))),
               patas=dict(D=pata(z=-.04*c + .10*rasca*c + (.12*w if aire else 0), y=.03*max(0.0, rasca)*c + .05*max(0.0, w), dedos=.5*abs(rasca)), I=pata(z=-.04*c - .12*w*(aire > 0), y=.05*max(0.0, -w))),
               cola=colita(alza=12 + 20*aire, onda=4, vel=3, punta=-10*aire), fx=fx, viento=.9*aire)

T_CAI = 3.0; T_CAI_GOLPE = 1.95; CAI_Z = 1.30
def p_caida(t):
    """Caída del cielo: se agacha, salta altísimo y desaparece; en el suelo, sobre el enemigo, aparece un círculo rojo... y cae desde arriba
    con el tridente para abajo, clavándolo en el centro. Se levanta tranquila, arreglándose el sombrero."""
    agacha = pulso(t, .05, .35, .40, .45); sube1 = sube(t, .42, .80); baja = sube(t, 1.62, T_CAI_GOLPE); fin = sube(t, 2.15, 2.8)
    if t < 1.2: y = 2.6*sube1**.7; z = .30*sube1
    elif t < 1.62: y = 2.6; z = CAI_Z
    else: y = 2.6*(1 - baja**1.8); z = CAI_Z
    vis = 1.0 - sube(t, .70, .78) + sube(t, 1.58, 1.62)
    aire = pulso(t, .42, .5, 1.85, T_CAI_GOLPE)
    pit = 160*sube(t, .5, .8) if t < 1.2 else (175 - 175*fin if t > T_CAI_GOLPE else 175)
    fx = {}
    fx['FxMarca'] = dict(p=(0, .0, CAI_Z), g=(0, t*60, 0), s=(.4 + .6*sube(t, .85, 1.2))*(1 + .10*math.sin(t*20))*(1 - sube(t, T_CAI_GOLPE, T_CAI_GOLPE + .1)) if .85 < t < T_CAI_GOLPE + .1 else 0)
    fx['FxOnda'] = dict(p=(0, .01, CAI_Z), s=(.5 + 1.8*sube(t, T_CAI_GOLPE, 2.4))*(1 - sube(t, 2.3, 2.5)) if T_CAI_GOLPE <= t < 2.5 else 0)
    fx.update(nube(t, T_CAI_GOLPE, (0, .02, CAI_Z), 'FxPolvo', 4, .8, .15, .35, 1.1)); fx.update(estrella(t, T_CAI_GOLPE, (0, .30, CAI_Z + .05), 0, .5, .15, 1.3))
    fx.update(nube(t, .45, (0, .02, 0), 'FxPolvo', 2, .5, .10, .2, .7) if t < 1.0 else {})
    a = 20 + 130*aire; cd = 10
    return con(respira=.8, visible=vis, raiz=(0, y, z), giro=(-12*agacha + 10*aire, 0, 0), cuerpo=(0, -.06*agacha + .05*aire, 0), aplasta=1 - .07*agacha + .05*aire - .08*pulso(t, T_CAI_GOLPE, 2.0, 2.05, 2.2),
               cuello=(-15*aire, 0, 0), cabeza=(-10*aire, 0, 0), boca=30*aire, ceja=(34, 34), orejas=((-30*aire, 0),)*2, sombrero=(0, 0, 0, .05*aire - .04*pulso(t, 2.3, 2.45, 2.6, 2.75)),
               brazos=dict(D=brazo(adelante=a, codo=cd, muneca=HA(pit, a, cd)), I=brazo(ik=('horca', .62)) if t < 2.3 else brazo(ik=('pieza', 'Sombrero', (.0, -.01, .08), pulso(t, 2.3, 2.45, 2.6, 2.8)), muneca=-40)),
               patas=PA(suelto=aire, dedos=aire), cola=colita(alza=20*aire, onda=6, vel=2, punta=40*aire), fx=fx, viento=.8*aire)

T_REM = 2.4; T_REM_GOLPE = 1.62
def p_remolino(t):
    """Remolino: hace girar el tridente delante del cuerpo como un molino (un aro rojo zumba alrededor), cada vez más rápido,
    y lo baja de golpe adelante contra el suelo."""
    alza = sube(t, .1, .4); gira = pulso(t, .3, .5, 1.35, 1.45); baja = sube(t, 1.40, T_REM_GOLPE); vuelve = sube(t, 1.9, 2.35)
    top = V(0, .56, .36); ang = 1500*sube(t, .3, 1.45)**1.2
    hor = None; mid = V(0, .45 - REF['horca_g'][1], 0)          # el tridente gira por el medio del mango, no por la mano
    if .25 < t < 1.40: G = (0, 0, ang); hor = dict(p=tuple(top - giro(*G) @ mid), g=G)
    elif t >= 1.40 and t < 2.0: u = baja; G = (mz(0, 115, u), 0, 0); hor = dict(p=tuple(mz(top - mid, V(.10, .50, .45), u)), g=G)
    fx = {}
    if .45 < t < 1.42: fx['FxTajo'] = dict(p=(0, .56, .40), g=(90, 0, ang*1.1), s=np.array([.85, 1, .85])*gira)
    fx.update(estrella(t, T_REM_GOLPE, (.10, .10, 1.0), 0, .45, .12, 1.1)); fx.update(nube(t, T_REM_GOLPE, (.1, .02, 1.0), 'FxPolvo', 4, .7, .12, .25, 1.0))
    if hor is None: br = dict(D=brazo(adelante=40*(1 - vuelve), codo=20, muneca=HA(40*(1 - vuelve), 40*(1 - vuelve), 20)), I=brazo(ik=('horca', .62)))
    else: br = dict(D=brazo(ik=('horca', .52), muneca=-20), I=brazo(ik=('horca', .38), muneca=-20))
    w = math.sin(t*30)*gira
    return con(respira=.8, giro=(-6*gira + 22*pulso(t, 1.40, T_REM_GOLPE, 1.8, 2.1), 0, 0), cuerpo=(0, .02*gira, .06*baja*(1 - vuelve)), cuello=(-14*gira + 6*baja, 0, 0), cabeza=(-14*gira + 2*w, 0, 0), boca=26*gira + 20*baja*(1 - vuelve),
               ceja=(30, 30), orejas=((-20*gira, 15*gira),)*2, horca=hor, brazos=br, patas=dict(D=pata(z=.06*baja), I=pata(z=-.02*baja)), cola=colita(alza=12*gira, onda=10, vel=3, enrosca=30*gira), fx=fx, viento=.8*gira)

T_LAN = 3.0; T_LAN_SUELTA = .95; T_LAN_GOLPE = 1.22; T_LAN_TIRA = 1.75; LAN_Z = 1.45
def p_lanza(t):
    """Lanzamiento: echa el tridente atrás como jabalina y lo tira; vuela girando apenas, se clava en el enemigo y queda temblando.
    Tiene una soga atada a la muñeca: tira de un tirón y el tridente vuelve volando a su mano."""
    c = pulso(t, .05, .70, .85, T_LAN_SUELTA); tira = pulso(t, T_LAN_TIRA - .05, T_LAN_TIRA + .05, 1.95, 2.3); vuelta = sube(t, T_LAN_TIRA, 2.15)
    g = REF['horca_g']; hor = None; fx = {}
    clav = V(.10, .55, LAN_Z)          # el mango queda clavado ahí (punta del centro en el enemigo)
    if T_LAN_SUELTA <= t < T_LAN_TIRA:
        u = sube(t, T_LAN_SUELTA, T_LAN_GOLPE); vib = math.sin((t - T_LAN_GOLPE)*45)*math.exp(-(t - T_LAN_GOLPE)*6)*(t > T_LAN_GOLPE)
        p0 = V(.16, .62, .10); P = mz(p0, clav - V(0, 0, .55), u) + V(0, .10*math.sin(math.pi*u), 0)
        hor = dict(p=tuple(P), g=(82 + 8*vib*0 - 6*math.sin(math.pi*u), 0, 6*vib))
    elif t >= T_LAN_TIRA and vuelta < 1:
        P = mz(clav - V(0, 0, .55), V(.16, .62, .10), vuelta**1.4) + V(0, .18*math.sin(math.pi*vuelta), 0); hor = dict(p=tuple(P), g=(82 - 60*vuelta, 0, 360*vuelta))
    if hor is not None or t > T_LAN_SUELTA - .02:
        fx['FxSoga'] = dict(en='ManoD', p=tuple(m_mano_d()), hasta='horca', s=1.0 if T_LAN_SUELTA - .02 < t < 2.12 else 0)
    fx.update(estrella(t, T_LAN_GOLPE, (.10, .58, LAN_Z - .05), 0, .4, .1, 1.0))
    a = mz(10, -40, c) + 120*pulso(t, T_LAN_SUELTA - .05, T_LAN_SUELTA + .05, 1.2, 1.5)
    if hor is None and t < T_LAN_SUELTA: br = dict(D=brazo(adelante=a, abre=20*c, codo=40*c, muneca=HA(90*c, a, 40*c)), I=brazo(adelante=50*c, abre=-20*c, codo=30))
    else: br = dict(D=brazo(adelante=mz(80, 20, sube(t, 1.3, 1.6)) - 50*tira + 40*sube(t, 2.0, 2.15), codo=30 + 30*tira, muneca=HA(90, 80, 30)*(t > 2.1) + 0), I=brazo(adelante=30 + 30*tira, abre=-10, codo=50 + 30*tira))
    return con(respira=.8, giro=(-10*c + 18*pulso(t, T_LAN_SUELTA - .05, T_LAN_SUELTA + .05, 1.2, 1.5) - 14*tira, -30*c + 20*pulso(t, T_LAN_SUELTA - .05, T_LAN_SUELTA + .05, 1.2, 1.5), 0), cuerpo=(0, 0, -.04*c + .06*pulso(t, .9, 1.0, 1.2, 1.4) - .05*tira),
               cuello=(-6*c, 20*c, 0), cabeza=(-4*c, 15*c, 0), boca=10 + 20*pulso(t, .9, 1.0, 1.3, 1.5) + 16*tira, ceja=(30, 30), orejas=((-20, 6),)*2, horca=hor, brazos=br,
               patas=dict(D=pata(z=-.05*c + .06*pulso(t, .9, 1.0, 1.3, 1.6)), I=pata(z=.04*c)), cola=colita(alza=10 + 10*tira, onda=6, vel=2, punta=20*tira), fx=fx)
def m_mano_d(): return REF['mano_d']

T_GOL = .85
def p_golpe(t):
    """Le pegan: se encoge, chilla con los ojos cerrados, se le aplastan las orejas y vuelve a la guardia."""
    g = pulso(t, 0, .06, .25, .7)
    return con(respira=.6, giro=(-16*g, 0, 8*g), cuerpo=(0, 0, -.05*g), cuello=(-12*g, 0, 0), cabeza=(-10*g, -10*g, 14*g), parp=(.9*g,)*2, boca=24*g, ceja=(-10*g, -10*g), orejas=((-30*g, 20*g),)*2,
               brazos=dict(D=brazo(adelante=10*g, codo=20*g), I=brazo(adelante=30*g, abre=-20*g, codo=40*g)), sombrero=(0, 0, 10*g, .02*g), cola=colita(alza=20*g, onda=4, vel=2, punta=40*g),
               fx=chispas(t, .02, V(0, .5, .1), 'FxPolvo', n=2, dur=.5, fuerza=.3, s=.6))

T_FUE = 2.1
def p_golpe_fuerte(t):
    """Le pegan fuerte: sale para atrás de espaldas, el sombrero salta y le cae tapándole los ojos; se lo sube con un dedo."""
    g = pulso(t, 0, .1, .4, .8); tumb = pulso(t, .1, .3, .6, .9); som = k1(t, (0, 0), (.1, .25, 'd'), (.55, 0, 'a'), (.62, -.035, 'd'), (1.3, -.035), (1.7, 0)); tapa_ = pulso(t, .58, .65, 1.4, 1.7)
    sube_d = pulso(t, 1.2, 1.4, 1.6, 1.8)
    return con(respira=.8, raiz=(0, .06*math.sin(math.pi*min(1, t/.5)), -.20*sube(t, 0, .6)), giro=(-22*g + 8*tumb, 0, 14*tumb), cuello=(-20*g, 0, 0), cabeza=(-14*g, 0, 10*tumb), parp=(.9*g + tapa_,)*2, boca=24*g,
               orejas=((-30*g, 30*g),)*2, brazos=dict(D=brazo(adelante=20*g, abre=30*g, codo=20), I=brazo(ik=tuple(cerca(REF['mano_i'], REF['nariz'] + V(-.03, .10, -.08), sube_d)) if sube_d > 0 else None, adelante=30*g, abre=-40*g, codo=40*g)),
               patas=PA(suelto=.5*pulso(t, 0, .1, .4, .55)), sombrero=(-30*tapa_, 0, 20*pulso(t, .1, .2, .5, .6), som), cola=colita(alza=30*g, onda=6, vel=2, punta=60*g), fx=nube(t, .45, (0, .03, -.25), 'FxPolvo', 3, .7, .1, .2, .8))

T_ATU = 2.4
def p_aturdido(t):
    """Aturdida: tambalea en círculos con la lengua afuera y los ojos en blanco; la pulga y dos estrellas le dan vueltas a la cabeza."""
    a = TAU*t/T_ATU; hc = V(0, .88, .12)
    fx = {f'FxEstrella{i}': dict(p=tuple(hc + V(.20*math.sin(a*2 + TAU*i/2), .04*math.sin(a*4 + i), .20*math.cos(a*2 + TAU*i/2))), g=(0, 0, math.degrees(a*3)), s=.5) for i in range(2)}
    return con(respira=.5, giro=(4 + 6*math.sin(a), 0, 10*math.cos(a)), cuello=(10*math.sin(a + .6), 0, 12*math.cos(a + .6)), cabeza=(10 + 8*math.sin(a + 1), 0, 18*math.cos(a + 1)), parp=(.9, .6), boca=18, ojos=(20*math.sin(a*3), 15),
               orejas=((10, 30), (10, 30)), brazos=dict(D=brazo(adelante=6, codo=10), I=brazo(adelante=10 + 6*math.sin(a), abre=-20, codo=20)), fx=fx, pulga=dict(p=tuple(hc + V(.24*math.sin(-a*2 + 1), .10, .24*math.cos(-a*2 + 1))), g=(0, math.degrees(-a*2 + 1), 0)),
               cola=colita(onda=12, vel=1/T_ATU, lado=20*math.sin(a)), sombrero=(0, 0, 10*math.cos(a), 0))

T_FES = 3.2
def p_festeja(t):
    """Ganó: se ríe a carcajadas de rata, baila un zapateo con la horca al hombro y termina haciendo sonar el cascabel del gato."""
    u = (t % .4)/.4; sal = max(0.0, math.sin(math.pi*u))*(t < 2.2); rie = (t < 2.4)*abs(math.sin(t*15)); cas = pulso(t, 2.3, 2.5, 3.0, 3.2)
    pd = 1 if int(t/.4) % 2 else 0
    return con(respira=.8, raiz=(0, .05*sal, 0), giro=(-8*(t < 2.2), 0, 8*math.sin(t*TAU/.8)*(t < 2.2)), cuello=(-10*(t < 2.2), 0, 0), cabeza=(-12*rie, 0, 10*math.sin(t*TAU/.8)), boca=26*rie, parp=(.6*(t < 2.4),)*2, ceja=(-10, -10),
               brazos=dict(D=brazo(adelante=60, abre=20, codo=110, muneca=HA(-60, 60, 110)), I=brazo(ik=tuple(REF['cascabel'] + V(-.025, -.04, .05)) if cas > 0 else None, adelante=40*(t < 2.2), abre=-50*(t < 2.2), codo=60)),
               patas=dict(D=pata(y=.06*sal*pd, dedos=pd*sal), I=pata(y=.06*sal*(1 - pd), dedos=(1 - pd)*sal)), cola=colita(onda=16, vel=2.5, punta=30), orejas=((0, 15*rie), (0, 15*rie)))

T_MUE = 3.4
def p_muerte(t):
    """Muere: chilla, suelta la horca, se tambalea y cae de espaldas; el sombrero rueda, la pulga se escapa... y por fin la ratonera se abre."""
    gr = pulso(t, .05, .2, .5, .7); cae = sube(t, .8, 1.45)**1.6; reb = campana(t, 1.55, .12)
    hat = None
    if t > .9: u = sube(t, .9, 2.4); hat = ((-.10 - .35*u, max(.06, .95 - 1.6*u) if u < .55 else .06 + .015*campana(u, .7, .1), -.20 - .30*u), (25*math.sin(u*9)*(1 - u), 220*u, 30*math.sin(u*7)*(1 - u)))
    hor = None
    if t > .55: u = sube(t, .55, 1.1); hor = dict(p=tuple(np.asarray(REF['horca_g'], float) + V(.10*u, -.25*u, .05*u)), g=(0, 0, -85*u**1.5))
    pul = None if t < 1.2 else dict(p=tuple(REF['pulga'] + V(-.6*sube(t, 1.2, 3.4), .6*sube(t, 1.2, 3.4)*0 + .4*abs(math.sin(t*6))*(1 - sube(t, 3.0, 3.4)) - .7*sube(t, 1.2, 2.0), -.4*sube(t, 1.2, 3.4))), g=(0, 0, 300*t))
    fx = nube(t, 1.45, (0, .05, -.30), 'FxPolvo', 4, 1.0, .12, .30); fx.update(estrella(t, 2.6, (.25, .10, -.55), 0, .5, .08, .6))
    return con(respira=.2 + .4*gr, raiz=(0, .03*reb, -.12*cae), giro=(-15*gr - 92*cae, 0, 10*cae), cuerpo=(0, -.12*cae, 0), cuello=(-20*gr + 25*cae, 0, 0), cabeza=(-15*gr + 20*cae, 35*cae, 0), boca=34*gr + 20*cae,
               parp=(cae, cae), ceja=(-10, -10), orejas=((-20*gr, 30*cae),)*2, patas=PA(suelto=cae, dedos=1), brazos=dict(D=brazo(adelante=30*cae, abre=50*cae, codo=20), I=brazo(adelante=30*cae, abre=-50*cae, codo=20)),
               sombrero_mundo=hat, horca=hor, pulga=pul, barra=sube(t, 2.55, 2.65), cola=colita(alza=-10*cae, onda=6*(1 - cae), vel=1, lado=30*cae), fx=fx)

T_DER = 2.4
def p_derrotado(t):
    """Derrotada: patas para arriba, la lengua afuera, una pata que le tiembla de vez en cuando y la ratonera abierta al lado."""
    q = dict(p_muerte(T_MUE)); q['fx'] = {}; q['pulga'] = dict(p=(-1.0, .02, -.6), g=(0, 0, 0)); q['barra'] = 1.0
    tiembla = pulso(t, .8, .9, 1.2, 1.3)*math.sin(t*50)
    q['patas'] = dict(D=pata(suelto=1, dedos=1 - .6*tiembla), I=pata(suelto=1, dedos=1)); q['boca'] = 20 + 4*math.sin(TAU*t/T_DER); q['cola'] = colita(lado=30, onda=2, vel=1/T_DER)
    return q


CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Olfatea', T_OLF, p_olfatea), ('Rasca', T_RAS, p_rasca), ('Mazorca', T_MAZ, p_mazorca), ('Cascabel', T_CAS, p_cascabel), ('Ratonera', T_TRA, p_ratonera),
         ('Roe_horca', T_ROE, p_roe), ('Pulga', T_PUL, p_pulga), ('Duerme_loop', T_DOR, p_duerme), ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Te_vio', T_VIO, p_te_vio),
         ('Horcazo', T_HOR, p_horcazo), ('Barrido', T_BAR, p_barrido), ('Mordisco', T_MOR, p_mordisco), ('Ratonerazo', T_RTZ, p_ratonerazo), ('Peste', T_PES, p_peste), ('Llamada', T_LLA, p_llamada),
         ('Granos', T_GRA, p_granos), ('Tres_estocadas', T_TRI, p_triple), ('Embestida', T_EMB, p_embestida), ('Caida_del_cielo', T_CAI, p_caida), ('Remolino', T_REM, p_remolino), ('Lanzamiento', T_LAN, p_lanza), ('Golpe', T_GOL, p_golpe), ('Golpe_fuerte', T_FUE, p_golpe_fuerte), ('Aturdido_loop', T_ATU, p_aturdido), ('Festeja', T_FES, p_festeja), ('Muerte', T_MUE, p_muerte),
         ('Derrotado_loop', T_DER, p_derrotado)]

def animar(m, solo=None, lista=None):
    REF['pulga'] = m.piezas['Pulga']['pivote'].copy(); REF['boca'] = m.cabeza_c + V(0, -.066, .165); REF['nariz'] = m.cabeza_c + V(0, -.034, .190)
    REF['mazorca'] = m.mazorca['c'].copy(); REF['mano_i'] = m.brazo['I']['W'].copy(); REF['mano_d'] = m.brazo['D']['W'].copy(); REF['oreja_i'] = m.oreja['I']['b'] + m.oreja['I']['d']*.03
    REF['cascabel'] = m.piezas['Cascabel']['pivote'] + V(0, -.024, .008); REF['ratonera'] = m.piezas['Ratonera']['pivote'].copy(); REF['horca_g'] = m.horca['g'].copy()
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, n, T, f)
