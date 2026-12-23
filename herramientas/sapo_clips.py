"""Animaciones del Sapo barquero: su propio esqueleto (tronco de pera, cabeza con mandíbula y buche, brazos cortos, patas de rana abiertas),
posturas por clip y resortes para lo que cuelga (faldones, pañuelo, boya, frasco, caracol, anzuelo y la flor del sombrero).

Un clip es una función pose(t) que devuelve con(...): lo que no se nombra queda como en BASE.

    cuerpo=(x, y, z)  giro=(cabeceo, lados, ladeo)  aplasta   el tronco (las patas siguen plantadas)      cabeceo positivo = hacia adelante
    raiz=(x, y, z)  raizg=(...)                                 mueve a todo el sapo (salta, rueda, cae de guata)
    cuello, cabeza = (cabeceo, lados, ladeo)    boca = grados que abre la mandíbula    buche = cuánto se infla (1 = normal)
    respira = aire (0 a 1)   parp = (D, I) párpados (0 abierto, 1 cerrado; .16 es su mirada de siempre)   ceja = (D, I) grados (positivo = ceño)   ojos = (lados, alto)
    brazos = {'D': brazo(...), 'I': ...}   adelante, abre, gira, codo, muneca (grados)   o ik=(x, y, z) del mundo para la muñeca, ('remo', y) o ('pieza', nombre, desplazamiento, cuánto)
    patas = {'D': pata(...), 'I': ...}      el tobillo va a (x, y, z) del reposo + desplazamiento; suelto = cuelga en vez de pisar
    remo = None (en la mano derecha) o dict(en=pieza, p=(punto del reposo), g=(giro)) o dict(p=(mundo), g=...)
    pipa = None (en la boca) o igual que el remo     brasa = cuánto brilla    mosca = None (zumba sobre la cabeza) o dict(p=(mundo)...)   aletea = alas de la mosca
    sombrero = (cabeceo, lados, ladeo, alto)   sombrero_mundo = None o ((x, y, z), (giro))
    fx = {'FxGota0': dict(p=..., g=(..), s=...), ...}         efectos sueltos, en el mundo (o en una pieza con en=); FxLengua lleva hasta=(punto)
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
BASE = dict(cuerpo=(0, 0, 0), giro=(0, 0, 0), aplasta=1.0, raiz=(0, 0, 0), raizg=(0, 0, 0), cuello=(0, 0, 0), cabeza=(0, 0, 0), boca=0.0, buche=1.0, respira=.3,
            parp=(.16, .16), ceja=(4, 4), ojos=(0, 0), brazos=dict(D=brazo(), I=brazo()), patas=dict(D=pata(), I=pata()),
            remo=None, pipa=None, brasa=0.0, mosca=None, pupila=(1.45, .55), sonrisa=(-.25, -.25), mejillas=1.0, puno=(.25, .25), panza=1.0, sombrero=(0, 0, 0, 0), sombrero_mundo=None, fx={}, viento=0.0)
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


class Sapo:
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
        loc['Sapo'] = giro(*q['raizg']); tras['Sapo'] = np.asarray(q['raiz'], float)
        loc['Cuerpo'] = giro(*q['giro']); tras['Cuerpo'] = np.asarray(q['cuerpo'], float)
        a = q['aplasta']; b = q['respira']; esc['Cuerpo'] = np.array([1/math.sqrt(a) + .014*b, a, 1/math.sqrt(a) + .020*b])*max(.002, q.get('visible', 1.0))
        loc['Cuello'] = giro(*q['cuello']); loc['Cabeza'] = giro(*q['cabeza']); loc['Mandibula'] = giro(q['boca'], 0, 0)
        bu = q['buche']; esc['Buche'] = np.array([1 + .45*(bu - 1), 1 + .85*(bu - 1), 1 + .75*(bu - 1)])
        pz = q['panza']*(1 + .030*q['respira']); esc['Panza'] = np.array([pz, 1 + .5*(pz - 1), pz*1.1 - .1])
        son = q['sonrisa'] if isinstance(q['sonrisa'], tuple) else (q['sonrisa'],)*2; pu = q['puno'] if isinstance(q['puno'], tuple) else (q['puno'],)*2
        pw, ph = q['pupila']
        for l, sg in (('D', 1), ('I', -1)):
            i = 0 if l == 'D' else 1
            loc['Comisura' + l] = giro(55*son[i], 0, 0); esc['Pupila' + l] = np.array([pw, ph, pw]); esc['Mejilla' + l] = np.ones(3)*q['mejillas']
            loc['Dedos' + l] = giro(75*pu[i], 0, 0); loc['Pulgar' + l] = giro(0, 0, 30*pu[i]*(-1 if l == 'D' else 1))
            loc['Parpado' + l] = eje_giro(s.m.ojo[l]['S'], math.radians(108*lim(q['parp'][i], -.3, 1.05))); loc['Ceja' + l] = giro(0, 0, -sg*q['ceja'][i]); loc['Ojo' + l] = giro(-q['ojos'][1], q['ojos'][0], 0)
            w = q['brazos'][l]
            loc['Brazo' + l] = giro(-w['adelante'], sg*w['gira'], sg*w['abre']); loc['Codo' + l] = giro(-w['codo'], 0, 0); loc['Mano' + l] = giro(-w['muneca'], 0, 0)
        sb = q['sombrero']; loc['Sombrero'] = giro(sb[0], sb[1], sb[2]); tras['Sombrero'] = V(0, sb[3], 0)
        W, pos = s.mundo(loc, tras)
        for l, sg in (('D', 1), ('I', -1)):          # piernas: el tobillo va donde dice la pata (o cuelga si está suelta)
            p = q['patas'][l]; H = pos['Muslo' + l]; Rb = W['Cuerpo']; A0 = s.pata[l]['A'] + V(p['x'], p['y'], p['z'])
            colg = H + Rb @ (s.pata[l]['A'] - s.pata[l]['H']) + Rb @ V(0, .03, .05)
            T = mz(A0, colg, lim(p['suelto'])); L1, L2 = s.L[l]
            K, A = dos_huesos(H, T, L1, L2, Rb @ V(sg*.9, .25, 1))
            Wp = W['Cuerpo']; Wm = alinea(Wp @ (s.pata[l]['K'] - s.pata[l]['H']), K - H) @ Wp; Wt = alinea(Wm @ (s.pata[l]['A'] - s.pata[l]['K']), A - K) @ Wm
            fz = W['Sapo'] @ Rb @ V(0, 0, 1); yaw = math.atan2(float(fz[0]), float(fz[2]))
            Wpie = ry(yaw) @ giro(-p['dedos']*25 + 55*lim(p['suelto']), 0, 0)
            if abs(q['raizg'][0]) > 1 or abs(q['raizg'][2]) > 1: Wpie = W['Sapo'] @ giro(55*lim(p['suelto']), 0, 0)
            loc['Muslo' + l] = Wp.T @ Wm; loc['Pierna' + l] = Wm.T @ Wt; loc['Pie' + l] = Wt.T @ Wpie
        W, pos = s.mundo(loc, tras)
        for l, sg in (('D', 1), ('I', -1)):
            ik = q['brazos'][l]['ik']
            if ik is None: continue
            if isinstance(ik, tuple) and len(ik) == 2 and ik[0] == 'remo':          # agarra el mango de la horca a esa altura (del reposo)
                g = s.m.remo['g']; hd = q['remo']; pt = V(g[0], ik[1], g[2])
                if hd is None: T = pos['ManoD'] + W['ManoD'] @ (pt - s.P['ManoD'])
                else: P_, R_ = colocar(s.m, W, pos, hd, 'Remo'); T = P_ + R_ @ (pt - g)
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
CUELGA = [(f'Faldon{i}', 3.2 + .2*i, .30, 22, 1.3) for i in range(6)] + [('Panuelo', 3.0, .25, 35, 1.3), ('Boya', 2.2, .22, 45, 1.6), ('Frasco', 2.6, .22, 40, 1.5), ('Caracol', 2.5, .22, 35, 1.4),
          ('Anzuelo', 3.0, .22, 40, 1.4), ('Flor', 4.0, .25, 22, .9), ('Panza', 2.6, .18, 5, .5), ('CintaD', 3.6, .25, 40, 1.3), ('CintaI', 3.4, .25, 40, 1.3)] + [(f'Alga{i}', 2.4 + .3*i, .25, 45, 1.6) for i in range(4)]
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
    """Pone una pieza colgada de la raíz donde diga d (en el mundo). Con hasta=punto (o 'remo', el gancho de arriba),
    la pieza (que mide 1 hacia +y) se estira desde p hasta ese punto: así se dibuja la soga."""
    p, R = colocar(m, W, pos, d, nombre); Pc = m.piezas['Sapo']['pivote']; base = m.piezas[nombre]['pivote']
    s = d.get('s', 1.0); s = np.ones(3)*max(.002, s) if np.isscalar(s) else np.asarray(s, float)
    if 'hasta' in d:
        if isinstance(d['hasta'], str): HP, HR = REF['_remo']; e = HP + HR @ (V(0, .930, 0) - V(0, m.remo['g'][1], 0))
        else: e = np.asarray(d['hasta'], float)
        L = float(np.linalg.norm(e - p)); R = alinea(V(0, 1, 0), e - p) if L > 1e-6 else np.eye(3); s = np.array([1.0, max(.002, L), 1.0])*(1 if d.get('s', 1.0) > .01 else .002)
    o[nombre] = dict(r=W['Sapo'].T @ R, t=W['Sapo'].T @ (p - pos['Sapo']) - (base - Pc), s=s)


def hornear(m, nombre, T, f, fps=30, bucle=None):
    esq = Sapo(m); r = Resortes(); dt = 1/fps; n = int(round(T*fps)); bucle = nombre.endswith('_loop') if bucle is None else bucle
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
        hd = dict(q['remo'] if q['remo'] is not None else dict(en='ManoD')); hd.setdefault('s', vis if q.get('remo_visible') is None else q['remo_visible']); suelta(m, 'Remo', W, pos, o, hd)
        HP, HR = colocar(m, W, pos, hd, 'Remo'); REF['_remo'] = (HP, HR)
        pd = dict(q['pipa'] if q['pipa'] is not None else dict(en='Cabeza')); pd.setdefault('s', vis); suelta(m, 'Pipa', W, pos, o, pd)
        o['Brasa'] = dict(r=np.eye(3), s=np.ones(3)*(.6 + .4*q['brasa'] + .1*math.sin(t*9)))
        mo = q['mosca']
        if mo is None: mo = dict(p=tuple(zumba(t, pos['Cabeza'])), g=(0, math.degrees(t*2.3) + 90, 0))
        mo = dict(mo); mo.setdefault('s', 1.0); suelta(m, 'Mosca', W, pos, o, mo)
        for l, sg in (('D', 1), ('I', -1)): o['Ala' + l] = dict(r=giro(0, 0, sg*(10 + 45*math.sin(t*TAU*13 + sg))*q.get('aletea', 1.0)))
        for nn, d in q['fx'].items():
            if nn in m.piezas: suelta(m, nn, W, pos, o, d)
        if q['sombrero_mundo'] is not None:          # el sombrero (el nenúfar) se cae: se pone en el mundo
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
    """Muñeca derecha para que el remo quede con ese cabeceo (0 = parada, 90 = apuntando adelante)."""
    return -pitch - adelante - codo
def ojea(t, *K): return k1(t, *K)
def cola_viva(t, k=1.0, **x): c = colita(onda=8*k, vel=.35); c.update(x); return c


# ------------------------------------------------------------------------------ lo que siente: cara, cuerpo y signos
CARAS = dict(
    gruñon=dict(),
    contento=dict(pupila=(1.05, 1.3), sonrisa=(.75, .75), ceja=(-8, -8), mejillas=1.2, parp=(.10, .10)),
    feliz=dict(parp=(1.0, 1.0), sonrisa=(1.0, 1.0), ceja=(-14, -14), mejillas=1.4, buche=1.3, _fx=('FxFelizD', 'FxFelizI', 'FxRuborD', 'FxRuborI')),
    enojado=dict(pupila=(1.45, .30), sonrisa=(-1.0, -1.0), ceja=(34, 34), mejillas=1.3, parp=(.22, .22), _fx=('FxVena',)),
    triste=dict(pupila=(1.15, 1.4), sonrisa=(-1.0, -1.0), ceja=(-24, -24), parp=(.42, .42), mejillas=.9, cabeza=(4, 0, 0), _fx=('FxLagrimaD', 'FxLagrimaI', 'FxNube')),
    asustado=dict(pupila=(.45, .50), sonrisa=(-.6, -.6), ceja=(-26, -26), parp=(-.30, -.30), boca=14, _fx=('FxSudorD', 'FxSudorI')),
    asco=dict(pupila=(1.35, .40), sonrisa=(-.9, -.2), ceja=(10, 26), parp=(.55, .20), mejillas=1.2, boca=6),
    enamorado=dict(pupila=(1.10, 1.45), sonrisa=(.9, .9), ceja=(-16, -16), mejillas=1.3, _fx=('FxRuborD', 'FxRuborI', 'FxCorazon0', 'FxCorazon1', 'FxCorazon2')),
    sorpresa=dict(pupila=(.60, .60), parp=(-.30, -.30), ceja=(-28, -28), boca=26, sonrisa=(-.2, -.2)),
    duda=dict(pupila=(1.0, 1.0), ceja=(-20, 18), sonrisa=(-.5, .3), parp=(.1, .35), _fx=('FxPregunta',)),
    burlon=dict(parp=(1.0, .05), sonrisa=(1.0, .2), ceja=(-10, 14), mejillas=1.25, pupila=(1.0, 1.0)),
    mareado=dict(parp=(.9, .9), sonrisa=(-.5, .5), _fx=('FxEspiralD', 'FxEspiralI')),
    nocaut=dict(parp=(1.0, 1.0), sonrisa=(-1, -1), boca=26, _fx=('FxXD', 'FxXI')),
    orgulloso=dict(pupila=(1.35, .60), sonrisa=(.6, .9), ceja=(-6, 10), parp=(.40, .40), mejillas=1.15, cabeza=(-10, 0, 0), panza=1.06),
)
def cara(nombre, u=1.0, t=0.0, **mas):
    """Los parámetros de una emoción, mezclados con la cara de siempre en u (0 nada, 1 entera); incluye sus signos (fx)."""
    if u <= 0: return dict(mas)
    C_ = CARAS[nombre]; out = {}
    for k, v in C_.items():
        if k == '_fx': continue
        b = BASE.get(k, 0.0) if k in BASE else (1.0 if k == 'buche' else 0.0)
        if isinstance(v, tuple): out[k] = tuple(float(x)*u + float(y)*(1 - u) for x, y in zip(v, b if isinstance(b, tuple) else (b,)*len(v)))
        else: out[k] = v*u + (b if not isinstance(b, tuple) else 0.0)*(1 - u)
    fx = {}
    for n in C_.get('_fx', ()):
        g = (0, 0, 0); ss = u
        if n.startswith(('FxCorazon', 'FxNota')): ss = u*(1 + .15*math.sin(t*9 + int(n[-1])))
        if n == 'FxVena': ss = u*(1 + .25*abs(math.sin(t*12)))
        if n.startswith('FxSudor'): ss = u*(1 + .05*math.sin(t*7))
        if n.startswith('FxEspiral'): g = (0, 0, 0)
        d = dict(en='Cabeza', g=g, s=ss)
        if n.startswith(('FxCorazon', 'FxNota')): d['p'] = None
        if n == 'FxNube': d = dict(en='Cabeza', g=(0, 20*math.sin(t*1.3), 0), s=u)
        fx[n] = d
    for k in list(fx):
        if fx[k].get('p', 1) is None:
            fx[k].pop('p'); i = int(k[-1]); fx[k]['g'] = (0, 0, 10*math.sin(t*4 + i))
    out['fx'] = fx; out.update(mas); return out
def con_cara(nombre, u, t, **k):
    """con(...) con una emoción encima: los fx de la emoción se suman a los del clip, y lo que diga el clip manda."""
    c = cara(nombre, u, t); fx = dict(c.pop('fx', {})); fx.update(k.pop('fx', {})); c.update(k); return con(fx=fx, **c)

# ------------------------------------------------------------------------------ ayudas propias del sapo
def zumba(t, c):
    """Por dónde anda la mosca cuando nadie la molesta: dando vueltas sobre la cabeza del sapo."""
    return np.asarray(c, float) + V(.22*math.sin(t*1.9), .30 + .05*math.sin(t*4.3), .10 + .17*math.cos(t*1.3))
def guardia(a=40, cd=30, pit=70, y=.50, cuerpo_=0.0):
    """Remo con las dos manos: la derecha abajo del mango y la izquierda más arriba."""
    return dict(D=brazo(adelante=a, codo=cd, muneca=HA(pit - cuerpo_, a, cd)), I=brazo(ik=('remo', y)))
def lengua(t, a, b, objetivo, punta=True, s=1.0):
    """La lengua sale de la boca entre a y b (sale, pega, vuelve); objetivo: punto del mundo o función de t."""
    if not a <= t <= b: return {}
    u = (t - a)/(b - a); ext = sube(u, 0, .35)*(1 - sube(u, .62, 1.0))
    obj = np.asarray(objetivo(t) if callable(objetivo) else objetivo, float); bo = np.asarray(REF['boca'], float)
    q = bo + (obj - bo)*ext
    fx = {'FxLengua': dict(en='Mandibula', p=tuple(REF['boca_r']), hasta=tuple(q), s=1.0 if ext > .02 else 0)}
    if punta: fx['FxPunta'] = dict(p=tuple(q), g=(0, 0, 0), s=s*(.6 + .4*ext) if ext > .02 else 0)
    return fx
def humo(t, t0, c, i=0, dur=1.6, hacia=(0, .25, .05), tam=.5):
    u = (t - t0)/dur
    if not 0 <= u <= 1: return {}
    return {f'FxHumo{i % 4}': dict(p=tuple(np.asarray(c, float) + np.asarray(hacia, float)*u + V(.02*math.sin(u*9 + i), 0, 0)), g=(0, 80*u + 50*i, 20*u), s=tam*(.3 + 1.0*u)*math.sin(math.pi*min(1, u*1.25)))}
def gotas(t, t0, c, n=8, dur=.8, fuerza=.7, i0=0, hacia=(0, 0, 0), s=1.0): return chispas(t, t0, c, 'FxGota', n, dur, fuerza, i0, hacia, s)
def bobo(t): return .16 + .85*parpadea(t, 1.3, 3.1)


# ------------------------------------------------------------------------------ clips: espera
T_IDLE = 4.0
def p_idle(t):
    """Quieto, apoyado en el remo: el buche late sin parar (así respiran los sapos), parpadea despacio, chupa la pipa y suelta humito, mira con desconfianza a un lado y al otro."""
    b = respira(t, 2.0); bu = 1 + .10*max(0.0, math.sin(t*TAU*2.5)); mira = k1(t, (0, 0), (.8, 0), (1.0, 18, 'd'), (2.0, 18), (2.2, -14, 'd'), (3.2, -14), (3.5, 0, 'd'))
    ch = pulso(t, .8, 1.0, 1.4, 1.6); fx = humo(t, 1.5, REF['pipa_b'], 0, 1.8, (.04, .30, .05), .35); fx.update(humo(t, -.5, REF['pipa_b'], 1, 1.8, (.04, .30, .05), .35)); fx.update(humo(t, 3.5, REF['pipa_b'], 1, 1.8, (.04, .30, .05), .35))
    return con(respira=b, buche=bu, cuerpo=(0, .004*b, 0), giro=(2*b, 0, 2*math.sin(TAU*t/T_IDLE)), cuello=(0, mira*.3, 0), cabeza=(-2*ch, mira*.7, 2*math.sin(TAU*t/T_IDLE)), ojos=(mira*.4, 0), parp=(bobo(t),)*2,
               brasa=ch, boca=0, brazos=dict(D=brazo(), I=brazo(adelante=6*b, codo=12)), fx=fx)

T_MOS = 3.8; T_MOS_LENGUA = 1.30
def p_caza_mosca(t):
    """La mosca se le para enfrente: la sigue con los ojos, bizco... ¡lengüetazo! La mosca lo esquiva por un pelo y se le para en el sombrero. Él refunfuña."""
    frente = V(.02, .64, .46); top = REF['sombrero_top']
    if t < .3: mo = dict(p=tuple(mz(zumba(t, REF['cabeza']), frente, sube(t, 0, .3))))
    elif t < T_MOS_LENGUA + .02: mo = dict(p=tuple(frente + V(.05*math.sin(t*7), .03*math.sin(t*11), .03*math.cos(t*5))), g=(0, 180, 0))
    elif t < 2.6: u = sube(t, T_MOS_LENGUA + .02, 2.6); mo = dict(p=tuple(mz(frente + V(0, .18, 0), top, u) + V(.15*math.sin(u*9)*(1 - u), .12*math.sin(math.pi*u), 0)), g=(0, 400*u, 0))
    elif t < 3.4: mo = dict(en='Sombrero', p=tuple(REF['sombrero_top_r']), g=(0, 30, 0)); 
    else: u = sube(t, 3.4, 3.8); mo = dict(p=tuple(mz(top, zumba(t, REF['cabeza']), u)))
    mira = pulso(t, .3, .5, 1.25, 1.3); biz = pulso(t, .6, .9, 1.2, 1.25); dispara = pulso(t, 1.15, T_MOS_LENGUA - .05, T_MOS_LENGUA + .15, 1.55)
    enojo = pulso(t, 1.6, 1.8, 3.4, 3.7); mira_arriba = pulso(t, 2.4, 2.6, 3.3, 3.5); gru = enojo*abs(math.sin(t*14))
    fx = lengua(t, 1.15, 1.6, frente + V(0, .01, .02))
    return con(respira=.5, buche=1 + .3*biz + .4*gru, giro=(6*dispara - 4*mira_arriba, 0, 0), cuello=(8*dispara, 0, 0), cabeza=(6*mira + 12*dispara - 18*mira_arriba, 0, 0), boca=34*dispara + 6*gru,
               ojos=(12*biz*math.sin(t*3), -6*mira + 25*mira_arriba), parp=(.15*mira + .5*enojo*(1 - mira_arriba), .15*mira + .5*enojo*(1 - mira_arriba)), ceja=(4 + 24*enojo, 4 + 24*enojo),
               brazos=dict(D=brazo(), I=brazo(adelante=20*enojo, abre=-20*enojo, codo=60*enojo, muneca=-20*enojo)), mosca=mo, fx=fx)

T_FUM = 4.6
def p_fuma(t):
    """Fuma tranquilo: toma la pipa con la mano, chupa hasta que la brasa se pone roja (se le infla el buche) y suelta tres anillos de humo, uno detrás del otro. Cierra los ojos de gusto."""
    toma = pulso(t, .2, .5, 3.9, 4.3); chupa = pulso(t, .6, 1.4, 1.6, 1.7); suelta_ = pulso(t, 1.7, 1.8, 3.2, 3.5)
    fx = {}
    for i, t0 in enumerate((1.8, 2.3, 2.8)): fx.update(humo(t, t0, REF['boca'] + V(.02, .01, .03), i, 1.6, (0, .30, .45), .55))
    anillo = sum(campana(t, t0 + .05, .10) for t0 in (1.8, 2.3, 2.8))
    return con(respira=.3 + .6*chupa, buche=1 + 1.0*chupa*(1 - suelta_) + .5*suelta_*(1 - anillo), brasa=chupa + .3*toma, giro=(-4*chupa, 0, 0), cuello=(-6*chupa, 0, 0), cabeza=(-10*chupa - 6*suelta_, 10*toma, 4*toma),
               boca=6*anillo, parp=(.16 + .55*(chupa + suelta_),)*2, ceja=(-8*suelta_, -8*suelta_),
               brazos=dict(D=brazo(), I=brazo(ik=('pieza', 'Pipa', (.040, -.040, .080), toma), muneca=-30*toma)), fx=fx)

T_PEA = 4.6
def p_peaje(t):
    """Cuenta el peaje: saca una moneda del caracol, la muerde para ver si es de verdad, sonríe con los ojos y la vuelve a guardar."""
    ag = pulso(t, .2, .7, 3.6, 4.1); a_boca = pulso(t, .9, 1.4, 2.8, 3.3); muerde = pulso(t, 1.6, 1.7, 2.2, 2.3)*abs(math.sin(t*18)); feliz = pulso(t, 2.3, 2.5, 3.2, 3.5)
    car = np.asarray(REF['caracol'], float); bo = np.asarray(REF['boca'], float) + V(-.04, -.02, .02)
    if t < .9: ik = tuple(cerca(REF['mano_i'], car, sube(t, .2, .7)))
    elif t < 3.3: ik = tuple(cerca(car, bo + V(-.04, -.06, .01), sube(t, .9, 1.4)*(1 - sube(t, 2.8, 3.3))))
    else: ik = tuple(cerca(car, REF['mano_i'], sube(t, 3.6, 4.1)))
    fx = {}
    if .7 < t < 3.6: fx['FxMoneda0'] = dict(en='ManoI', p=tuple(REF['mano_i'] + V(-.010, -.040, .040)), g=(0, 0, 0), s=1.0)
    fx.update(estrella(t, 2.45, bo + V(-.05, .08, .03), 0, .5, .06, .45))
    return con(respira=.5, giro=(4*a_boca, -14*ag, 0), cuello=(4*a_boca, -12*ag + 10*a_boca, 0), cabeza=(6*a_boca, -14*ag + 18*a_boca, -8*a_boca), boca=8*a_boca + 14*muerde, parp=(.16 + .5*feliz,)*2, ceja=(4 - 14*feliz, 4 - 14*feliz),
               ojos=(-15*ag*(1 - a_boca), -10*a_boca), buche=1 + .2*feliz, brazos=dict(D=brazo(), I=brazo(ik=ik, muneca=-30)), fx=fx)

T_MOJ = 4.6
def p_moja(t):
    """Se moja: se saca el nenúfar del sombrero, que viene lleno de agua del pantano, y se lo da vuelta en la cabeza. Tirita de gusto y se lo vuelve a poner."""
    alza = pulso(t, .3, .9, 3.4, 4.0); vuelca = pulso(t, 1.1, 1.4, 2.3, 2.6); gusto = pulso(t, 1.5, 1.8, 3.0, 3.4); tir = gusto*math.sin(t*40)
    fx = {}
    for k in range(5): fx.update(gotas(t, 1.35 + .16*k, REF['cabeza'] + V(-.10 + .04*k, .22, .02), n=2, dur=.6, fuerza=.1, i0=2*k, hacia=(0, -.6, 0)))
    fx.update(gotas(t, 2.0, REF['cabeza'] + V(0, .05, .05), n=6, dur=.7, fuerza=.55, i0=0))
    return con(respira=.5, sombrero=(-20*vuelca, 0, 75*vuelca*alza, .10*alza), giro=(0, 0, 3*tir), cuello=(-4*gusto, 0, 0), cabeza=(-6*gusto, 0, 4*tir), parp=(.16 + .6*gusto,)*2, ceja=(-10*gusto, -10*gusto),
               buche=1 + .25*gusto, boca=4*gusto, brazos=dict(D=brazo(), I=brazo(ik=('pieza', 'Sombrero', (-.10, .0, .03), alza), muneca=-30)), fx=fx, aplasta=1 - .02*gusto)

T_CRO = 2.8
def p_croa(t):
    """Croa porque sí: infla el buche como globo dos veces, ¡CROAC, CROAC!, con los ojos cerrados. La mosca sale arrancando."""
    b1 = pulso(t, .2, .55, .62, .75); b2 = pulso(t, .95, 1.30, 1.37, 1.5); c = max(b1, b2); cr = campana(t, .66, .07) + campana(t, 1.41, .07)
    mo = dict(p=tuple(zumba(t, REF['cabeza']) + V(0, .25*sube(t, .65, 1.2)*(1 - sube(t, 2.2, 2.8)), 0)), g=(0, 600*t, 0))
    fx = {'FxAnillo': dict(p=(0, .44, .25), g=(90, 0, 0), s=.25 + .6*sube(t, .62, 1.0) if .62 < t < 1.0 else 0)}
    return con(respira=.3 + .6*c, buche=1 + 1.6*c, giro=(-6*c, 0, 0), cabeza=(-10*c + 6*cr, 0, 0), boca=4*c + 10*cr, parp=(.16 + .6*c,)*2, ceja=(-6*c, -6*c), aplasta=1 + .03*c, mosca=mo, fx=fx)

T_RAS = 3.2
def p_rasca(t):
    """Se rasca la panza con gusto, a dos manos casi; suspira largo y la panza le tiembla."""
    r = pulso(t, .3, .6, 2.3, 2.6); v = r*math.sin(t*30); sus = pulso(t, 2.4, 2.6, 2.9, 3.2)
    return con(respira=.5 + .5*sus, buche=1 + .5*sus, aplasta=1 + .02*v, giro=(-6*r, 0, 3*v), cabeza=(-8*r - 6*sus, 0, 4*v), parp=(.16 + .55*r,)*2, ceja=(-10*r, -10*r), boca=6*sus,
               brazos=dict(D=brazo(), I=brazo(ik=tuple(np.asarray(REF['panza'], float) + V(-.03 + .03*v, .02*v, 0)) if r > 0 else None, muneca=-40)))

T_DOR = 4.0
def p_duerme(t):
    """Duerme sentado abrazado al remo: le sale una burbuja por la nariz que crece y se achica con cada ronquido; la mosca descansa en el sombrero."""
    b = respira(t, T_DOR)
    return con(respira=.2 + .7*b, buche=1 + .5*b, aplasta=.94 + .03*b, cuerpo=(0, -.050, -.01), giro=(10, 0, 4), cuello=(14, 0, 6), cabeza=(16 + 3*b, -6, 10), parp=(1.05, 1.05), ceja=(-6, -6), boca=2*b,
               patas=PA(dedos=.3), brazos=dict(D=brazo(adelante=6, codo=10), I=brazo(ik=('remo', .40))), remo=dict(en='ManoD', g=(-6, 0, -10)), sombrero=(12, 0, 6, -.010), aletea=0.0,
               mosca=dict(en='Sombrero', p=tuple(REF['sombrero_top_r']), g=(0, 40, 0)), fx={'FxZzz': dict(en='Cabeza', p=tuple(REF['nariz_r'] + V(.010, .010, .020)), s=.10 + .45*b)})

T_CAM = .90; V_CAM = .40
def p_caminar(t):
    """Camina como pato, abierto de patas y balanceándose; clava el remo como bastón a cada paso del pie derecho."""
    u = (t % T_CAM)/T_CAM; L = V_CAM*T_CAM*.55
    def pie(f):
        x = (u + f) % 1.0
        if x < .58: return pata(z=L*(.5 - x/.58))
        k = (x - .58)/.42; return pata(z=L*(-.5 + suave(k)), y=.040*math.sin(math.pi*k), dedos=.4*math.sin(math.pi*k))
    w = math.sin(TAU*u)
    return con(respira=.5, buche=1 + .1*abs(w), cuerpo=(0, .012*abs(w), 0), giro=(4, 4*w, 10*w), patas=dict(D=pie(0), I=pie(.5)), cuello=(-2, -4*w, -6*w), cabeza=(0, -3*w, -4*w),
               brazos=dict(D=brazo(adelante=14*w, codo=8 - 6*w, muneca=HA(-4*w, 14*w, 8 - 6*w)), I=brazo(adelante=-20*w, codo=25, abre=-10)))

T_SAL = .72
def p_saltar(t):
    """Corre a saltos de sapo: se encoge, sale disparado estirando las patas para atrás y cae aplastado; el remo adelante."""
    u = (t % T_SAL)/T_SAL; aire = math.sin(math.pi*min(1, u/.6)) if u < .6 else 0.0; ag = campana(u, .82, .18) + campana(u, -.18, .18)
    return con(respira=.8, buche=1.1, raiz=(0, .16*aire, 0), aplasta=1 + .10*aire - .10*ag, giro=(16*aire - 8*ag, 0, 0), cuello=(-10*aire, 0, 0), cabeza=(-6*aire + 6*ag, 0, 0), boca=6*aire,
               patas=PA(z=-.14*aire, y=.02*aire, suelto=.7*aire, dedos=aire), brazos=dict(D=brazo(adelante=40, codo=30, muneca=HA(50, 40, 30)), I=brazo(adelante=30*aire, abre=-30, codo=30)), viento=.6)

T_VIO = 1.6
def p_te_vio(t):
    """¡Te vio!: pega un salto, se le abren los ojos como platos y se le infla el buche de rabia; agarra el remo con las dos manos."""
    s_ = sube(t, .06, .2); bri = pulso(t, .06, .14, .22, .40)
    return con(respira=.8, raiz=(0, .08*bri, 0), aplasta=1 + .08*bri, buche=1 + 1.2*pulso(t, .3, .5, 1.0, 1.4), giro=(-8*s_, 0, 0), cabeza=(-6*s_, 0, 0), boca=14*pulso(t, .4, .55, 1.0, 1.3),
               parp=(.16 - .4*s_ + .3*sube(t, 1.0, 1.4),)*2, ceja=(4 + 26*sube(t, .5, .8),)*2, brazos=guardia(30*s_, 30*s_, 30*s_, .46), sombrero=(0, 0, 0, .04*bri),
               fx={'FxAviso': dict(p=(0, 1.02 + .05*s_, .10), s=1.2*pulso(t, .06, .2, .9, 1.1))})


# ------------------------------------------------------------------------------ clips: pelea con el remo
T_RMZ = 1.6; T_RMZ_GOLPE = .82
def p_remazo(t):
    """Remazo: echa el remo atrás por encima del hombro con las dos manos, infla el buche... y lo baja de golpe con el bichero por delante. Salpica el pantano."""
    c = pulso(t, .05, .55, .66, .72); g = pulso(t, .66, T_RMZ_GOLPE, 1.0, 1.4); b = 14*g - 8*c
    pit = -40*c + 128*g; a = 90*g + 60*c; cd = 50*c + 10*g
    fx = gotas(t, T_RMZ_GOLPE, (.12, .03, .92), n=8, fuerza=.8); fx.update(estrella(t, T_RMZ_GOLPE, (.12, .25, .92), 0, .4, .10))
    fx['FxOnda'] = dict(p=(.12, .01, .92), s=(.2 + .6*sube(t, T_RMZ_GOLPE, 1.3))*(1 - sube(t, 1.2, 1.4)) if T_RMZ_GOLPE <= t < 1.4 else 0)
    return con(respira=.8, buche=1 + .8*c, giro=(b, 10*c - 6*g, 0), cuerpo=(0, -.02*c, -.03*c + .10*g), cuello=(-8*c + 4*g, 0, 0), cabeza=(-10*c + 6*g, 0, 0), boca=6*c + 20*g, ceja=(26, 26), parp=(.15,)*2,
               brazos=guardia(a, cd, pit, .48, b), patas=dict(D=pata(z=-.02*c + .10*g), I=pata(z=-.03*c - .02*g)))

T_GAN = 2.1; T_GAN_GOLPE = .66; T_GAN_TIRA = 1.20
def p_gancho(t):
    """Bichero: tira una estocada larga con el gancho de fierro, engancha al enemigo... y tira hacia él de un tirón, echándose para atrás."""
    c = pulso(t, .05, .45, .52, .56); g = pulso(t, .56, T_GAN_GOLPE, 1.0, 1.1); tira = pulso(t, 1.0, T_GAN_TIRA, 1.5, 1.9)
    pit = 82 + 4*g; a = 60 + 40*g - 20*c - 30*tira; cd = 40*(1 - g) + 30*c + 40*tira
    fx = estrella(t, T_GAN_GOLPE, (.12, .48, 1.05), 0, .35, .08); fx.update(estrella(t, T_GAN_TIRA, (.12, .48, .70), 1, .35, .06, .6))
    b = -6*c + 14*g - 16*tira
    return con(respira=.8, buche=1 + .4*c + .6*tira, raiz=(0, 0, .10*g - .12*tira*0), giro=(b, 8*c, 0), cuerpo=(0, -.02*c, -.03*c + .10*g - .10*tira), cuello=(-8*c, 0, 0), cabeza=(-6*c + 4*g - 8*tira, 0, 0),
               boca=6 + 16*g + 14*tira, ceja=(28, 28), parp=(.2 - .3*tira,)*2, brazos=guardia(a, cd, pit, .56, b), patas=dict(D=pata(z=.08*g - .06*tira), I=pata(z=-.02*g - .10*tira)))

T_LEN = 1.2; T_LEN_GOLPE = .50
def p_lenguetazo(t):
    """Lengüetazo: abre la bocaza de lado a lado y le planta la lengua al enemigo como un latigazo; la recoge al tiro."""
    c = pulso(t, .05, .30, .40, .45); ab = pulso(t, .32, .40, .62, .85)
    fx = lengua(t, .36, .78, (0, .48, 1.10)); fx.update(estrella(t, T_LEN_GOLPE, (0, .52, 1.10), 0, .35, .08, .7))
    return con(respira=.7, buche=1 + .6*c, giro=(-6*c + 10*ab, 0, 0), cuerpo=(0, -.02*c, .05*ab), cuello=(-8*c + 4*ab, 0, 0), cabeza=(-8*c + 2*ab, 0, 0), boca=6*c + 42*ab, ceja=(24, 24), parp=(.1,)*2,
               brazos=dict(D=brazo(adelante=14, codo=20, muneca=HA(10, 14, 20)), I=brazo(adelante=20*ab, abre=-20*ab, codo=30)), patas=dict(D=pata(z=.04*ab), I=pata()), fx=fx)

T_LYR = 2.8; T_LYR_PEGA = .58; T_LYR_TRAE = 1.15; T_LYR_GOLPE = 1.62; LYR_CERCA = .62
def p_lengua_remazo(t):
    """Lengua y remazo: le pega la lengua al enemigo, lo arrastra hasta sus pies... y lo recibe con un remazo de abajo para arriba que lo manda a volar."""
    c = pulso(t, .05, .30, .42, .48); ab = pulso(t, .40, .50, 1.10, 1.25)
    def obj(tt): return V(0, .48, mz(1.15, LYR_CERCA, sube(tt, T_LYR_PEGA + .05, T_LYR_TRAE)))
    fx = {}
    if .44 <= t <= 1.25:
        u = sube(t, .44, T_LYR_PEGA); r = sube(t, T_LYR_TRAE, 1.25); bo = np.asarray(REF['boca'], float); q = bo + (obj(t) - bo)*u*(1 - r)
        fx['FxLengua'] = dict(en='Mandibula', p=tuple(REF['boca_r']), hasta=tuple(q), s=1.0 if u*(1 - r) > .02 else 0); fx['FxPunta'] = dict(p=tuple(q), s=1.0 if u*(1 - r) > .02 else 0)
    car = pulso(t, 1.15, 1.45, 1.52, 1.55); g = pulso(t, 1.52, T_LYR_GOLPE, 1.85, 2.3)
    pit = 40 - 70*car + 70*g*(1 - sube(t, 1.85, 2.3)); a = 30 + 70*g - 30*car; cd = 30 + 20*car - 20*g
    fx.update(estrella(t, T_LYR_PEGA, (0, .50, 1.15), 0, .35, .06, .6)); fx.update(estrella(t, T_LYR_GOLPE, (.10, .50, LYR_CERCA + .10), 1, .45, .15, 1.1))
    b = 10*ab - 10*car + 16*g
    return con(respira=.8, buche=1 + .6*c + .5*car, giro=(b, 20*car - 10*g, 0), cuerpo=(0, -.03*car, .06*g), cuello=(4*ab - 6*car, 0, 0), cabeza=(4*ab - 10*car + 6*g, 0, 0), boca=6*c + 40*ab + 18*g, ceja=(26, 26),
               brazos=guardia(a, cd, pit, .50, b) if t > 1.0 else dict(D=brazo(adelante=30, codo=30, muneca=HA(40 - b, 30, 30)), I=brazo(adelante=20*ab, abre=-20, codo=40)),
               patas=dict(D=pata(z=.06*g), I=pata(z=-.04*car)), fx=fx)

T_PAL = 2.4; T_PAL_SUELTA = 1.02; T_PAL_GOLPE = 1.48; PAL_Z = 1.65
def p_paletada(t):
    """Paletada de barro: hunde la pala en el pantano, carga una bola de barro con algas y la lanza en arco con el remo como catapulta. Antes marca dónde va a caer."""
    c = pulso(t, .05, .55, .80, .9); lanza = pulso(t, .82, T_PAL_SUELTA, 1.25, 1.7)
    pit = 30*c - 75*lanza; a = 20 + 40*lanza - 10*c; cd = 30 + 20*c - 20*lanza
    pala = V(0, .13 - REF['remo_g'][1], .012)
    fx = {}
    if .45 < t < T_PAL_SUELTA: fx['FxBarro'] = dict(en='Remo', p=tuple(REF['remo_g'] + pala), s=.5 + .5*sube(t, .45, .7))
    elif T_PAL_SUELTA <= t < T_PAL_GOLPE + .02:
        u = sube(t, T_PAL_SUELTA, T_PAL_GOLPE); p0 = V(.30, .55, .45); p1 = V(.05, .04, PAL_Z); fx['FxBarro'] = dict(p=tuple(mz(p0, p1, u) + V(0, .55*math.sin(math.pi*u), 0)), g=(400*u, 0, 0), s=1.0)
    fx['FxMarca'] = dict(p=(.05, 0, PAL_Z), g=(0, t*60, 0), s=(.5 + .3*sube(t, .5, .9))*(1 - sube(t, T_PAL_GOLPE, T_PAL_GOLPE + .1)) if .5 < t < T_PAL_GOLPE + .1 else 0)
    for k in range(4): fx.update(chispas(t, T_PAL_GOLPE, V(.05, .03, PAL_Z), 'FxChapo', 1, .7, .6, k, hacia=(.3*math.sin(k*1.7), 0, .2*math.cos(k*1.7)), s=1.2))
    fx.update(chispas(t, .55, V(.25, .02, .32), 'FxChapo', 2, .5, .35, 2, s=.6))
    fx.update(estrella(t, T_PAL_GOLPE, (.05, .20, PAL_Z), 0, .45, .10))
    b = 12*c - 10*lanza
    return con(respira=.8, buche=1 + .5*c, giro=(b, -10*c + 14*lanza, 0), cuerpo=(0, -.04*c, .04*lanza), cuello=(10*c - 12*lanza, 0, 0), cabeza=(8*c - 14*lanza, 0, 0), boca=8 + 16*lanza, ceja=(24, 24),
               brazos=guardia(a, cd, pit, .45, b), patas=dict(D=pata(z=.03*lanza), I=pata(z=-.04*c)), fx=fx)

T_PER = 2.8; T_PER_GOLPE = 1.42; PER_CLAVA = .62; PER_Z = 1.25
def p_pertiga(t):
    """Salto con pértiga: corre dos saltitos, clava la pala del remo adelante, se cuelga y pasa volando por arriba... y le planta los dos pies palmeados al enemigo. Cae y recupera el remo."""
    apo = sube(t, .40, .55); pasa = sube(t, .55, 1.30); pat = pulso(t, 1.20, T_PER_GOLPE, 1.55, 1.75); cae = sube(t, 1.55, 1.85); toma = sube(t, 1.95, 2.35)
    B = V(.20, .012, PER_CLAVA)
    if t < .40: z = .30*sube(t, 0, .40); y = .05*abs(math.sin(t*TAU*1.25)); ang = -40
    elif t < 1.30: z = mz(.30, PER_Z - .25, pasa); y = .55*math.sin(math.pi*pasa); ang = mz(-40, 50, pasa)
    else: z = mz(PER_Z - .25, PER_Z - .10, cae); y = mz(.55*math.sin(math.pi*1.0) + .05, 0, cae**1.5) + .10*(1 - cae); ang = 50
    G = (ang, 0, 0); g_y = REF['remo_g'][1]
    rem = None
    if .40 <= t < 2.0: rem = dict(p=tuple(B + giro(*G) @ V(0, g_y - .012, 0) + V(.045, 0, 0)), g=G) if t < 1.30 else dict(p=tuple(B + giro(*G) @ V(0, g_y - .012, 0) + V(.045, 0, 0)), g=G)
    if 1.30 <= t < 2.0: rem = dict(p=tuple(B + giro(55, 0, 0) @ V(0, g_y - .012, 0) + V(.045, 0, 0)), g=(55, 0, 0))
    vuelve = None
    if 2.0 <= t < 2.35: u = sube(t, 2.0, 2.35); vuelve = dict(p=tuple(mz(B + giro(55, 0, 0) @ V(0, g_y - .012, 0), V(.25, .40, PER_Z - .05), u)), g=(55 - 55*u, 0, 0))
    if vuelve: rem = vuelve
    fx = estrella(t, T_PER_GOLPE, (0, .30, PER_Z + .05), 0, .45, .10, 1.1); fx.update(gotas(t, .55, B, n=5, fuerza=.4)); fx.update(gotas(t, 1.85, (0, .02, PER_Z - .1), n=6, fuerza=.5, i0=5))
    agarra = ('pieza', 'Remo', (0, .62, 0), 1.0) if rem is not None and t < 2.0 else None
    return con(respira=.9, buche=1.2, raiz=(0, y, z), giro=(-20*pasa*(1 - pat) - 30*pat + 10*cae*(1 - toma), 0, 0), aplasta=1 - .08*campana(t, 1.85, .1), cuello=(-10*pasa, 0, 0), cabeza=(-10*pasa + 10*pat, 0, 0), boca=10 + 24*pat, ceja=(28, 28),
               brazos=dict(D=brazo(ik=agarra, muneca=0) if agarra else brazo(adelante=40*(1 - toma), codo=30), I=brazo(ik=('pieza', 'Remo', (0, .48, 0), 1.0)) if agarra else brazo(adelante=30, abre=-30, codo=40)),
               remo=rem, patas=PA(suelto=max(sube(t, .45, .6)*(1 - cae), 0), z=.22*pat, y=.10*pat, dedos=pat), fx=fx, viento=.8*pasa*(1 - cae))


# ------------------------------------------------------------------------------ clips: pelea con el cuerpo
T_PZ = 3.0; T_PZ_GOLPE = 1.82; PZ_Z = 1.25
def p_panzazo(t):
    """Panzazo: se agacha, salta altísimo, en el aire se pone de guata y cae con la panza encima del enemigo, donde ya había un círculo rojo. Salpica todo el pantano; se levanta mareado."""
    ag = pulso(t, .05, .35, .40, .45); vuela = sube(t, .42, T_PZ_GOLPE); para = sube(t, T_PZ_GOLPE + .25, 2.6)
    if t < T_PZ_GOLPE: y = 1.5*math.sin(math.pi*vuela*.5 + 0)*(1 - vuela**3) + .14*sube(t, 1.3, T_PZ_GOLPE); z = (PZ_Z - .22)*vuela; pit = 82*sube(t, .7, 1.4)
    else: y = .14*(1 - para); z = PZ_Z - .22 + .22*para; pit = 82*(1 - para)
    pl = campana(t, T_PZ_GOLPE + .06, .10)
    fx = {}
    fx['FxMarca'] = dict(p=(0, 0, PZ_Z), g=(0, t*60, 0), s=(.6 + .3*sube(t, .6, 1.0))*(1 + .1*math.sin(t*20))*(1 - sube(t, T_PZ_GOLPE, T_PZ_GOLPE + .1)) if .6 < t < T_PZ_GOLPE + .1 else 0)
    fx['FxOnda'] = dict(p=(0, .01, PZ_Z), s=(.5 + 1.9*sube(t, T_PZ_GOLPE, 2.4))*(1 - sube(t, 2.3, 2.5)) if T_PZ_GOLPE <= t < 2.5 else 0)
    fx.update(gotas(t, T_PZ_GOLPE, (0, .05, PZ_Z), n=10, fuerza=1.0, dur=.9)); fx.update(estrella(t, T_PZ_GOLPE, (.15, .35, PZ_Z), 0, .5, .15, 1.2))
    for k in range(4): fx.update(chispas(t, T_PZ_GOLPE, V(0, .03, PZ_Z), 'FxChapo', 1, .7, .7, k, hacia=(.5*math.sin(k*1.6), 0, .5*math.cos(k*1.6)), s=1.3))
    mar = pulso(t, 2.4, 2.5, 2.8, 3.0)
    return con(respira=.8, buche=1 + .5*vuela*(1 - para), raiz=(0, y, z), raizg=(pit, 0, 0), aplasta=1 - .10*ag - .22*pl, giro=(-14*ag, 0, 0), cuerpo=(0, -.05*ag, 0), cuello=(-20*vuela*(1 - para), 0, 0), cabeza=(-14*vuela*(1 - para) + 10*mar*math.sin(t*20), 0, 10*mar),
               boca=20*vuela*(1 - para), parp=(.16 + .5*pl + .4*mar, .16 + .5*pl + .2*mar), ceja=(26, 26), brazos=dict(D=brazo(adelante=60*vuela*(1 - para), abre=40*vuela*(1 - para), codo=20), I=brazo(adelante=60*vuela*(1 - para), abre=-50*vuela*(1 - para), codo=20)),
               remo=dict(en='ManoD', g=(0, 0, -30*vuela*(1 - para))), patas=PA(suelto=sube(t, .45, .6)*(1 - para), z=-.10*vuela*(1 - para), dedos=vuela*(1 - para)), fx=fx, viento=.8*vuela*(1 - para))

T_CRB = 2.6; T_CRB_GOLPE = 1.30
def p_croar(t):
    """Croar retumbante: toma aire hasta que el buche es más grande que su cabeza y suelta un ¡CROOOAC! que sale en anillos y empuja a todos para atrás."""
    inf = sube(t, .15, 1.20); suelta_ = sube(t, T_CRB_GOLPE - .04, 1.60); gr = pulso(t, T_CRB_GOLPE - .04, T_CRB_GOLPE, 1.75, 2.0); w = gr*math.sin(t*60)
    fx = {}
    for i in range(3):
        u = (t - T_CRB_GOLPE - .14*i)/.7
        if 0 <= u <= 1: fx['FxAnillo' if i == 0 else f'FxBurbuja{i}'] = dict(p=(0, .46, .30 + 1.0*u), g=(90, 0, 0), s=(.3 + 1.6*u)*(1 - sube(u, .7, 1))) if i == 0 else dict(p=(0, .46, .30 + .9*u), s=0)
    fx['FxAnillo'] = fx.get('FxAnillo', {'p': (0, 0, 0), 's': 0})
    for i in range(2):
        u = (t - T_CRB_GOLPE - .18*(i + 1))/.7
        if 0 <= u <= 1: fx[f'FxOnda'] = dict(p=(0, .01, .25 + .6*u), s=.4 + 1.4*u) if i == 0 else fx.get('FxOnda', {})
    return con(respira=.3 + .7*inf*(1 - suelta_), buche=1 + 2.6*inf*(1 - suelta_) + .3*gr, giro=(-12*inf*(1 - suelta_) + 10*gr, 0, 0), cuerpo=(0, .02*inf*(1 - suelta_), 0), cuello=(-10*inf*(1 - suelta_) + 6*gr, 0, 0),
               cabeza=(-16*inf*(1 - suelta_) + 8*gr + 2*w, 0, 0), boca=6*inf*(1 - suelta_) + 34*gr + 3*w, parp=(.16 + .62*inf*(1 - suelta_) - .5*gr,)*2, ceja=(-6*inf + 34*gr,)*2, aplasta=1 + .05*inf*(1 - suelta_),
               brazos=dict(D=brazo(adelante=10, codo=20, muneca=HA(0, 10, 20)), I=brazo(adelante=30*gr, abre=-50*gr, codo=30*gr)), sombrero=(0, 0, 0, .04*gr), fx=fx, viento=.9*gr)

T_ESC = 2.4; T_ESC_SALE = .90; T_ESC_GOLPE = 1.30; ESC_Z = 1.55
def p_escupitajo(t):
    """Escupitajo venenoso: hace gárgaras con el buche (se pone verde por dentro), marca al enemigo con la mirada y le escupe un gargajo verde en arco. Deja un charco de veneno que burbujea."""
    gar = pulso(t, .1, .3, .75, .85); gw = gar*math.sin(t*26); esc = pulso(t, .82, T_ESC_SALE, 1.05, 1.3)
    fx = {}
    if T_ESC_SALE <= t < T_ESC_GOLPE + .02:
        u = sube(t, T_ESC_SALE, T_ESC_GOLPE); p0 = np.asarray(REF['boca'], float) + V(0, 0, .05); p1 = V(0, .03, ESC_Z)
        fx['FxBaba'] = dict(p=tuple(mz(p0, p1, u) + V(0, .30*math.sin(math.pi*u), 0)), g=(-30 + 70*u, 0, 0), s=1.0)
    fx['FxMarca'] = dict(p=(0, 0, ESC_Z), g=(0, t*60, 0), s=.55*(1 - sube(t, T_ESC_GOLPE, T_ESC_GOLPE + .1)) if .3 < t < T_ESC_GOLPE + .1 else 0)
    fx['FxCharco'] = dict(p=(0, 0, ESC_Z), g=(0, 20, 0), s=(.4 + .8*sube(t, T_ESC_GOLPE, 1.6)) if t >= T_ESC_GOLPE else 0)
    for i in range(3):
        u = ((t - T_ESC_GOLPE - .25*i) % .75)/.75
        if t > T_ESC_GOLPE + .25*i: fx[f'FxBurbuja{i}'] = dict(p=(.08*math.sin(i*2.3), .02 + .10*u, ESC_Z + .08*math.cos(i*2.3)), s=.4*math.sin(math.pi*u))
    fx.update(chispas(t, T_ESC_GOLPE, V(0, .03, ESC_Z), 'FxGota', 6, .6, .5))
    return con(respira=.7, buche=1 + .6*gar + .3*abs(gw) + .5*pulso(t, .8, .85, .9, 1.0), giro=(-6*gar + 10*esc, 0, 0), cuello=(-8*gar + 8*esc, 0, 0), cabeza=(-10*gar + 4*gw + 12*esc, 0, 0), boca=4*abs(gw) + 26*esc, ceja=(26, 26),
               parp=(.2,)*2, brazos=dict(D=brazo(adelante=14, codo=20, muneca=HA(10, 14, 20)), I=brazo(adelante=10*esc, abre=-20, codo=40)), fx=fx)

T_HUM = 2.8; T_HUM_GOLPE = 1.40
def p_humo(t):
    """Humo de pipa: chupa la pipa tanto que la brasa se pone al rojo y el buche se le hincha; suelta una nube verde y apestosa que avanza... y después tose."""
    chupa = sube(t, .15, 1.15)*(1 - sube(t, 1.2, 1.3)); sop = pulso(t, 1.22, 1.30, 1.70, 1.95); tos = pulso(t, 2.0, 2.1, 2.5, 2.7)*abs(math.sin(t*22))
    fx = {}
    for i in range(4):
        u = (t - 1.25 - .10*i)/1.2
        if 0 <= u <= 1: fx[f'FxHumo{i}'] = dict(p=(.04*math.sin(i*2.1) + .10*(i % 2 - .5), .46 + .10*u + .04*i, .30 + .95*u), g=(0, 60*u + 80*i, 0), s=(.6 + 2.2*u)*(1 - sube(u, .75, 1)))
    fx.update(humo(t, 2.1, REF['boca'] + V(0, .04, .02), 0, .9, (0, .2, .1), .45))
    return con(respira=.3 + .7*chupa, buche=1 + 1.8*chupa + .4*tos, brasa=chupa*2, giro=(-10*chupa + 14*sop + 6*tos, 0, 0), cuello=(-10*chupa + 6*sop, 0, 0), cabeza=(-12*chupa + 10*sop + 8*tos, 0, 0), boca=30*sop + 14*tos,
               parp=(.16 + .5*chupa - .3*sop + .5*tos,)*2, ceja=(-10*chupa + 26*sop,)*2, aplasta=1 + .04*chupa,
               brazos=dict(D=brazo(adelante=10, codo=20, muneca=HA(0, 10, 20)), I=brazo(ik=('pieza', 'Pipa', (.040, -.040, .080), pulso(t, .1, .3, 1.1, 1.25)), muneca=-30, adelante=30*tos, codo=60*tos)), fx=fx)


# ------------------------------------------------------------------------------ clips: recibir, ganar, morir
T_GOL = .85
def p_golpe(t):
    """Le pegan: se le aplasta la cara, el buche se le desinfla de golpe y suelta un ¡crac! con los ojos cerrados."""
    g = pulso(t, 0, .06, .25, .7)
    return con(respira=.6, buche=1 - .2*g, giro=(-14*g, 0, 8*g), cuerpo=(0, 0, -.05*g), cuello=(-10*g, 0, 0), cabeza=(-10*g, -10*g, 12*g), parp=(.95*g + .16*(1 - g),)*2, boca=20*g, ceja=(-10*g, -10*g),
               aplasta=1 - .06*g, brazos=dict(D=brazo(adelante=10*g, codo=20*g, muneca=HA(-10*g, 10*g, 20*g)), I=brazo(adelante=30*g, abre=-20*g, codo=40*g)), sombrero=(0, 0, 10*g, .02*g),
               fx=chispas(t, .02, V(0, .5, .1), 'FxGota', n=3, dur=.5, fuerza=.3, s=.8))

T_FUE = 2.2
def p_golpe_fuerte(t):
    """Le pegan fuerte: sale para atrás y cae sentado de poto; la pipa le salta de la boca, la ataja en el aire con la mano y se la vuelve a poner, de mal humor."""
    g = pulso(t, 0, .1, .4, .8); sen = pulso(t, .2, .45, 1.2, 1.7); ataja = sube(t, .45, .75); pone = sube(t, 1.3, 1.7)
    pi_ = None
    if .1 < t < 1.7:
        u = sube(t, .1, .45)
        if t < .45: pi_ = dict(p=tuple(np.asarray(REF['pipa'], float) + V(.15*u, .25*math.sin(math.pi*u*.8), .05*u)), g=(400*u, 0, 200*u))
        else: pi_ = dict(en='ManoI', p=tuple(REF['mano_i'] + V(0, -.03, .05)), g=(0, 0, 90), q=tuple(REF['pipa']), en_q='Cabeza', u=pone)
    ik = None
    if .3 < t < 1.75: ik = tuple(cerca(REF['pipa'] + V(.10, .18, .05), REF['pipa'] + V(-.04, -.03, -.02), sube(t, 1.1, 1.6)))
    return con(respira=.8, buche=1 + .6*g, raiz=(0, .05*math.sin(math.pi*min(1, t/.45)), -.18*sube(t, 0, .45)), cuerpo=(0, -.09*sen, -.03*sen), aplasta=1 - .08*campana(t, .45, .1), giro=(-20*g + 4*sen, 0, 10*sen),
               cuello=(-14*g, 0, 0), cabeza=(-12*g + 8*pone, 10*ataja*(1 - pone), 0), parp=(.9*g + .5*(1 - g)*ataja,)*2, boca=24*g, ceja=(-10*g + 30*pone, -10*g + 30*pone),
               brazos=dict(D=brazo(adelante=20*g, abre=30*g, codo=20, muneca=HA(-10, 20*g, 20)), I=brazo(ik=ik, muneca=-30) if ik else brazo(adelante=30*g, abre=-40*g, codo=40*g)),
               patas=PA(z=.08*sen, suelto=.4*sen), pipa=pi_, fx=estrella(t, .45, (0, .25, -.30), 0, .5, .08, .7))

T_ATU = 2.4
def p_aturdido(t):
    """Aturdido: tambalea en círculos con los ojos cada uno para su lado y la lengua colgando; la mosca y dos estrellas le dan vueltas a la cabeza."""
    a = TAU*t/T_ATU; hc = np.asarray(REF['cabeza'], float) + V(0, .20, 0)
    fx = {f'FxEstrella{i}': dict(p=tuple(hc + V(.22*math.sin(a*2 + TAU*i/2), .04*math.sin(a*4 + i), .22*math.cos(a*2 + TAU*i/2))), g=(0, 0, math.degrees(a*3)), s=.5) for i in range(2)}
    fx['FxLengua'] = dict(en='Mandibula', p=tuple(REF['boca_r']), hasta=tuple(np.asarray(REF['boca'], float) + V(.02*math.sin(a), -.09, .03)), s=1.0)
    return con(respira=.5, buche=1 + .3*math.sin(a*2), giro=(4 + 6*math.sin(a), 0, 10*math.cos(a)), cuello=(10*math.sin(a + .6), 0, 12*math.cos(a + .6)), cabeza=(8 + 8*math.sin(a + 1), 0, 16*math.cos(a + 1)), parp=(.8, .3), boca=22,
               ojos=(25*math.sin(a*3), 15*math.cos(a*2)), brazos=dict(D=brazo(adelante=6, codo=10), I=brazo(adelante=10 + 6*math.sin(a), abre=-20, codo=20)), fx=fx,
               mosca=dict(p=tuple(hc + V(.26*math.sin(-a*2 + 1), .10, .26*math.cos(-a*2 + 1))), g=(0, math.degrees(-a*2 + 1), 0)), sombrero=(0, 0, 10*math.cos(a), 0))

T_FES = 3.2
def p_festeja(t):
    """Ganó: hace girar el remo arriba de la cabeza, salta en una pata croando de contento y le llueven las monedas del peaje."""
    u = (t % .4)/.4; sal = max(0.0, math.sin(math.pi*u))*(t < 2.4); cr = (t < 2.6)*abs(math.sin(t*12)); gira = 900*sube(t, .2, 2.4)
    rem = dict(p=(.05, .86 + .05*sal, .08), g=(0, gira, 90)) if .2 < t < 2.4 else None
    fx = {}
    for k in range(3): fx.update(chispas(t, .5 + .7*k, V(0, .95, .1), 'FxMoneda', 1, .9, .5, k, hacia=(.2*math.sin(k*2), 0, .2*math.cos(k*2))))
    pd = 1 if int(t/.4) % 2 else 0
    return con(respira=.8, buche=1 + 1.2*cr, raiz=(0, .06*sal, 0), giro=(-6*(t < 2.4), 0, 8*math.sin(t*TAU/.8)*(t < 2.4)), cabeza=(-10*cr, 0, 10*math.sin(t*TAU/.8)), boca=12*cr, parp=(.9*(t < 2.6),)*2, ceja=(-12, -12),
               brazos=dict(D=brazo(ik=(.10, .84, .10), muneca=0), I=brazo(ik=(-.06, .84, .08), muneca=0)) if rem else dict(D=brazo(), I=brazo()),
               remo=rem, patas=dict(D=pata(y=.07*sal*pd, dedos=pd*sal), I=pata(y=.07*sal*(1 - pd), dedos=(1 - pd)*sal)), fx=fx)

T_MUE = 3.4
def p_muerte(t):
    """Muere: un último croac flojito, suelta el remo, se tambalea y cae de espaldas con las patas para arriba. El nenúfar le cae en la guata, la lengua queda afuera y la mosca, por fin, se le para en la nariz."""
    gr = pulso(t, .05, .25, .5, .7); cae = sube(t, .8, 1.45)**1.6; reb = campana(t, 1.55, .12)
    hat = None
    if t > .9: u = sube(t, .9, 2.0); hat = (tuple(mz(np.asarray(REF['sombrero_c'], float), V(0, .30, -.30), u) + V(0, .35*math.sin(math.pi*u), 0)), (-90*u, 200*u, 20*math.sin(u*9)*(1 - u)))
    rem = None
    if t > .55: u = sube(t, .55, 1.1); rem = dict(p=tuple(np.asarray(REF['remo_g'], float) + V(.12*u, -.20*u, .04*u)), g=(0, 0, -86*u**1.5))
    mo = None if t < 2.2 else dict(p=tuple(mz(zumba(t, REF['cabeza']), V(0, .30, -.55), sube(t, 2.2, 3.0))), g=(0, 90, 0))
    fx = {}
    for k in range(3): fx.update(chispas(t, 1.45 + .05*k, V(0, .05, -.30), 'FxChapo', 1, .7, .5, k, hacia=(.3*math.sin(k*2.1), 0, -.1), s=1.0))
    if t > 1.5: fx['FxLengua'] = dict(en='Mandibula', p=tuple(REF['boca_r']), hasta=tuple(np.asarray(REF['boca_mundo_muerto'], float)), s=1.0)
    return con(respira=.2 + .4*gr, buche=1 + 1.2*gr - .3*cae, raiz=(0, .03*reb, -.12*cae), giro=(-12*gr - 92*cae, 0, 8*cae), cuerpo=(0, -.10*cae, 0), cuello=(-14*gr + 16*cae, 0, 0), cabeza=(-12*gr + 14*cae, 30*cae, 0), boca=16*gr + 24*cae,
               parp=(.16 + .62*cae, .38 + .62*cae), ceja=(-10, -10), patas=PA(suelto=cae, dedos=1), brazos=dict(D=brazo(adelante=30*cae, abre=50*cae, codo=20), I=brazo(adelante=30*cae, abre=-50*cae, codo=20)),
               sombrero_mundo=hat, remo=rem, mosca=mo, fx=fx, aletea=1.0 - sube(t, 2.9, 3.0))

T_DER = 2.4
def p_derrotado(t):
    """Derrotado: patas para arriba, la lengua afuera, una pata que tiembla de vez en cuando y la mosca paseándose por su nariz."""
    q = dict(p_muerte(T_MUE)); q['fx'] = {k: v for k, v in q['fx'].items() if k == 'FxLengua'}
    tiembla = pulso(t, .8, .9, 1.2, 1.3)*math.sin(t*50)
    q['patas'] = dict(D=pata(suelto=1, dedos=1 - .6*tiembla), I=pata(suelto=1, dedos=1)); q['boca'] = 24 + 3*math.sin(TAU*t/T_DER); q['buche'] = .7 + .1*math.sin(TAU*t/T_DER)
    q['mosca'] = dict(p=(.02*math.sin(TAU*t/T_DER), .30, -.55 + .02*math.cos(TAU*t/T_DER)), g=(0, 360*t/T_DER, 0)); q['aletea'] = 0.0
    return q


def siente(q, nombre, u, t):
    """Pone una emoción encima de una pose ya hecha (u de 0 a 1): mezcla la cara con la del clip y suma sus signos."""
    if u <= .001: return q
    q = dict(q); C_ = CARAS[nombre]
    for k, v in C_.items():
        if k == '_fx': continue
        a = q.get(k, BASE.get(k, 1.0 if k in ('buche', 'mejillas', 'panza') else 0.0))
        if isinstance(v, tuple):
            a = a if isinstance(a, tuple) else (a,)*len(v); q[k] = tuple(float(x)*(1 - u) + float(y)*u for x, y in zip(a, v))
        else: q[k] = float(a)*(1 - u) + v*u
    fx = dict(q.get('fx', {})); fx.update(cara(nombre, u, t).get('fx', {})); q['fx'] = fx; return q
def con_emo(f, *pasos):
    """Clip con emociones: pasos = (nombre, función de t que da cuánto)."""
    def g(t):
        q = f(t)
        for n, u in pasos: q = siente(q, n, u(t), t)
        return q
    g.__doc__ = f.__doc__; return g
def notas(t, t0, c, n=3, dur=1.4):
    o = {}
    for i in range(n):
        u = (t - t0 - .25*i)/dur
        if 0 <= u <= 1: o[f'FxNota{i}'] = dict(en='Cabeza', p=tuple(np.asarray(c, float) + V(.10*math.sin(u*5 + i) + .05*i, .25*u, .02)), g=(0, 0, 15*math.sin(u*9)), s=math.sin(math.pi*u)*1.1)
    return o
def destello(t, t0, c, i=0, dur=.28, s=1.0):
    u = (t - t0)/dur
    if not 0 <= u <= 1: return {}
    return {f'FxDestello{i}': dict(p=tuple(c), g=(0, 0, 40*u + 20*i), s=s*(.5 + 1.2*u)*(1 - u**2))}
def arco_agua(t, a, b, c, g0, g1, s=1.0):
    if not a <= t <= b: return {}
    u = (t - a)/(b - a); return {'FxArco': dict(p=tuple(c), g=(0, mz(g0, g1, u), 0), s=np.array([s, s, s])*math.sin(math.pi*u)**.6)}

# ------------------------------------------------------------------------------ espera con sentimientos
T_PIE = 6.0
def p_pierde_moneda(t):
    """Pierde la moneda: la tira al aire feliz, se le cae y se va rodando... se asusta, la busca, se pone a llorar con un nubarrón encima;
    de repente la ve entre sus patas, ¡la recoge y la abraza contra el cachete! Le salen corazones."""
    mano = np.asarray(REF['mano_i'], float) + V(-.01, -.04, .05); suelo = V(-.30, .012, .30)
    fx = {}
    if t < .8: u = (t % .4)/.4; fx['FxMoneda0'] = dict(p=tuple(mano + V(0, .16*math.sin(math.pi*u), 0)), g=(720*u, 0, 0), s=1.0)
    elif t < 1.25: u = sube(t, .8, 1.25); fx['FxMoneda0'] = dict(p=tuple(mz(mano + V(0, .10, 0), suelo, u) + V(0, .10*math.sin(math.pi*u) + .04*campana(u, .7, .1), 0)), g=(900*u, 0, 300*u), s=1.0)
    elif t < 4.6: fx['FxMoneda0'] = dict(p=tuple(suelo + V(0, .010, 0)), g=(90, 30, 0), s=1.0)
    elif t < 5.0: u = sube(t, 4.6, 5.0); fx['FxMoneda0'] = dict(p=tuple(mz(suelo + V(0, .01, 0), mano + V(.02, .22, 0), u)), g=(90 - 90*u, 0, 0), s=1.0)
    else: fx['FxMoneda0'] = dict(en='Cabeza', p=tuple(REF['cabeza'] + V(-.17, -.04, .07)), g=(0, 90, 0), s=1.0)
    tira = pulso(t, 0, .1, .7, .8); mira_ = pulso(t, 1.0, 1.2, 3.5, 3.7); llora = pulso(t, 2.0, 2.3, 3.4, 3.6); sol = llora*abs(math.sin(t*9))
    ve = pulso(t, 3.5, 3.6, 4.1, 4.3); agacha = pulso(t, 4.2, 4.5, 4.8, 5.0); abraza = sube(t, 5.0, 5.3); salto = campana(t, 5.45, .12) + campana(t, 5.75, .12)
    ik = None
    if t < .8: ik = tuple(mano + V(.01, .04, -.05) + V(0, .03*(1 - abs(math.sin(math.pi*((t % .4)/.4)))), 0))
    elif 4.2 < t < 5.0: ik = tuple(cerca(REF['mano_i'], suelo + V(.02, .05, -.02), agacha))
    elif t >= 5.0: ik = tuple(cerca(suelo + V(.02, .20, -.02), REF['cabeza'] + V(-.16, -.09, .05), abraza))
    q = con(respira=.5 + .4*sol, buche=1 + .3*sol, raiz=(0, .05*salto, 0), giro=(8*mira_ + 2*llora + 14*agacha, -20*mira_, 6*llora), cuerpo=(0, -.05*agacha, 0), cuello=(8*mira_ - 6*llora, -10*mira_, 0), cabeza=(10*mira_ - 8*llora - 6*ve, -16*mira_ + 10*ve, 8*abraza),
            ojos=(-14*mira_, -16*mira_ + 10*ve), boca=6*tira + 8*sol + 16*ve, brazos=dict(D=brazo(), I=brazo(ik=ik, muneca=-30) if ik else brazo(adelante=-6*llora, codo=6)), fx=fx,
            patas=dict(D=pata(y=.04*salto), I=pata(y=.04*salto)), mosca=dict(p=tuple(zumba(t, REF['cabeza']) + V(0, .10*llora, 0))))
    q = siente(q, 'contento', tira, t); q = siente(q, 'asustado', pulso(t, .9, 1.1, 1.9, 2.1), t); q = siente(q, 'triste', llora, t); q = siente(q, 'sorpresa', ve, t)
    q = siente(q, 'enamorado', sube(t, 5.0, 5.3), t)
    if ve > 0: q['fx']['FxAviso'] = dict(p=tuple(REF['cabeza'] + V(0, .32, .05)), s=1.0*ve)
    return q

T_BUR = 2.8
def p_se_burla(t):
    """Se burla de ti: se pone de lado, guiña un ojo, saca la lengua moviéndola y se ríe a carcajadas con la panza que le rebota."""
    gi = pulso(t, .1, .35, 2.3, 2.7); len_ = pulso(t, .5, .65, 1.4, 1.55); rie = pulso(t, 1.5, 1.6, 2.3, 2.6); r = rie*abs(math.sin(t*16))
    fx = {}
    if len_ > .02: fx['FxLengua'] = dict(en='Mandibula', p=tuple(REF['boca_r']), hasta=tuple(np.asarray(REF['boca'], float) + V(.03*math.sin(t*20), -.04, .09*len_)), s=1.0); fx['FxPunta'] = dict(p=tuple(np.asarray(REF['boca'], float) + V(.03*math.sin(t*20), -.04, .09*len_)), s=.5)
    q = con(respira=.5 + .5*r, buche=1 + .5*r, panza=1 + .05*r, giro=(-4*rie, 25*gi, -6*rie), cuerpo=(0, .012*r, 0), cuello=(0, -15*gi, 0), cabeza=(-10*rie + 4*r, -10*gi, 10*gi), boca=14*len_ + 20*r,
            brazos=dict(D=brazo(), I=brazo(ik=tuple(np.asarray(REF['cabeza'], float) + V(-.20, .00, .02)) if gi > .5 and rie < .5 else None, muneca=-30, adelante=20*r, codo=60*r)), puno=(.25, .0), fx=fx)
    q = siente(q, 'burlon', gi*(1 - rie), t); q = siente(q, 'feliz', rie, t); return q

# ------------------------------------------------------------------------------ ataques nuevos (con más efectos)
T_COM = 2.6; T_COM_GOLPES = (.55, 1.12, 1.75)
def p_combo(t):
    """Combo de remo: un picotazo con el bichero, un paletazo de costado que deja un arco de agua, y un remazo final de arriba que revienta el pantano."""
    g1, g2, g3 = T_COM_GOLPES
    c1 = pulso(t, .05, .40, .46, .50); h1 = pulso(t, .46, g1, .66, .80)
    c2 = pulso(t, .74, .95, 1.0, 1.02); h2 = pulso(t, 1.0, g2, 1.25, 1.40); lado = k1(t, (.7, 0), (1.0, -55, 'd'), (g2, 15, 'a'), (1.35, 40, 'd'), (1.5, 20))
    c3 = pulso(t, 1.35, 1.62, 1.66, 1.68); h3 = pulso(t, 1.66, g3, 1.95, 2.3)
    paso = .06*sube(t, .45, g1) + .06*sube(t, 1.0, g2) + .10*sube(t, 1.66, g3)
    pit = 86*h1 - 10*c1 + 85*(h2 + c2)*(1 - h3 - c3)*(t > .74) - 40*c3 + 128*h3; a = 40 + 50*h1 + 40*(h2 + c2)*(t < 1.4) + 60*c3 + 80*h3; cd = 40 - 20*h1 + 50*c3 + 10*h3
    b = -6*c1 + 12*h1 + 6*h2 - 10*c3 + 16*h3
    fx = destello(t, g1, (.10, .48, 1.0), 0, s=.8); fx.update(destello(t, g2, (.05, .42, .95), 1, s=.9)); fx.update(destello(t, g3, (.12, .10, 1.0), 2, s=1.3))
    fx.update(arco_agua(t, 1.0, 1.35, (0, .40, paso), -120, 60, .9)); fx.update(gotas(t, g3, (.12, .03, 1.0), n=10, fuerza=1.0)); fx.update(gotas(t, g2, (.05, .4, .95), n=4, fuerza=.5, i0=10))
    for k in range(3): fx.update(chispas(t, g3, V(.12, .03, 1.0), 'FxChapo', 1, .7, .8, k, hacia=(.4*math.sin(k*2.1), 0, .3*math.cos(k*2.1)), s=1.2))
    fx['FxOnda'] = dict(p=(.12, .01, 1.0), s=(.3 + 1.0*sube(t, g3, 2.3))*(1 - sube(t, 2.2, 2.4)) if g3 <= t < 2.4 else 0)
    return con(respira=.9, buche=1 + .5*max(c1, c2, c3), raiz=(0, 0, paso), giro=(b, lado*.6 + 8*c3, 0), cuerpo=(0, -.02*c3, .06*max(h1, h3)), cuello=(-6*c3, lado*.3, 0), cabeza=(-6*c3 + 6*h3, lado*.2, 0), boca=8 + 18*max(h1, h2, h3),
               brazos=guardia(a, cd, pit, .50, b), patas=dict(D=pata(z=.06*max(h1, h3)), I=pata(z=-.03*c3)), fx=fx, viento=.6*max(h2, h3))

T_OLA = 2.8; T_OLA_GOLPE = .95; T_OLA_PEGA = 1.55; OLA_Z0, OLA_Z1 = .55, 1.95
def p_ola(t):
    """Ola del pantano: levanta el remo bien alto y lo azota plano contra el agua; sale una ola que avanza arrastrando renacuajos y nenúfares y revuelca a todos."""
    c = pulso(t, .05, .70, .80, .85); g = pulso(t, .85, T_OLA_GOLPE, 1.4, 1.9); b = -10*c + 22*g
    pit = -45*c + 125*g; a = 70*c + 80*g; cd = 50*c
    fx = destello(t, T_OLA_GOLPE, (.12, .05, .75), 0, s=1.1); fx.update(gotas(t, T_OLA_GOLPE, (.12, .03, .75), n=10, fuerza=.9))
    if T_OLA_GOLPE <= t < 2.4:
        u = sube(t, T_OLA_GOLPE, 2.3); z = mz(OLA_Z0, OLA_Z1, u**.8)
        fx['FxOla'] = dict(p=(.05, 0, z - .30), s=np.array([1.0 + .6*u, (.4 + 1.1*math.sin(math.pi*min(1, u*1.4)))*(1 - sube(u, .8, 1)), 1.0 + .3*u]))
        for k in range(4):
            v = (t - T_OLA_GOLPE - .18*k)/.7
            if 0 <= v <= 1: fx[f'FxRenacuajo{k}'] = dict(p=(-.25 + .17*k, .02 + .35*math.sin(math.pi*v), z - .05 + .1*v), g=(-200*v, 60*k, 0), s=1.2)
            v = (t - T_OLA_GOLPE - .1 - .2*k)/.8
            if 0 <= v <= 1: fx[f'FxHoja{k}'] = dict(p=(-.30 + .2*k, .03 + .25*math.sin(math.pi*v), z + .05*v), g=(300*v, 90*k, 100*v), s=1.0)
        for k in range(3): fx.update(gotas(t, T_OLA_GOLPE + .25*k, (0, .15, mz(OLA_Z0, OLA_Z1, sube(T_OLA_GOLPE + .25*k, T_OLA_GOLPE, 2.3)**.8)), n=3, fuerza=.6, i0=3*k + 1, hacia=(0, 0, .4)))
    fx.update(destello(t, T_OLA_PEGA, (0, .35, 1.30), 1, s=.9))
    return con(respira=.9, buche=1 + .9*c, giro=(b, 0, 0), cuerpo=(0, .03*c - .04*g, -.03*c + .06*g), cuello=(-12*c + 8*g, 0, 0), cabeza=(-12*c + 6*g, 0, 0), boca=6*c + 26*g, aplasta=1 - .05*g,
               brazos=guardia(a, cd, pit, .62, b), patas=dict(D=pata(z=.08*g), I=pata(z=-.02*c)), fx=fx, viento=.5*g)

T_MOL = 2.4; T_MOL_GOLPE = .95
def p_molinete(t):
    """Molinete: gira entero con el remo estirado como aspa de molino, salpicando agua en círculo... y queda tan mareado que se le ponen los ojos en espiral."""
    c = pulso(t, .05, .30, .35, .40); gira = 540*sube(t, .35, 1.55)**1.1; g = pulso(t, .35, .5, 1.45, 1.6); mar = pulso(t, 1.6, 1.75, 2.2, 2.4)
    fx = arco_agua(t, .5, 1.5, (0, .36, 0), gira - 60, gira + 60, 1.05) if False else {}
    if .45 < t < 1.55: fx['FxArco'] = dict(p=(0, .36, 0), g=(0, gira - 90, 0), s=np.array([1.05, 1.05, 1.05])*g)
    for k in range(4): fx.update(gotas(t, .55 + .25*k, (.6*math.sin(math.radians(90*k)), .36, .6*math.cos(math.radians(90*k))), n=3, fuerza=.5, i0=3*k, hacia=(.5*math.sin(math.radians(90*k)), 0, .5*math.cos(math.radians(90*k)))))
    fx.update(destello(t, T_MOL_GOLPE, (0, .40, .95), 0, s=.8)); fx.update(destello(t, T_MOL_GOLPE + .25, (0, .40, -.95), 1, s=.8))
    w = mar*math.sin(t*9)
    q = con(respira=.9, buche=1 + .4*c, raizg=(0, gira, 0), giro=(6*g, 0, -8*g + 10*w), cuello=(-6*g, 0, 8*w), cabeza=(-4*g, 0, 14*w), boca=10*g + 10*mar, brazos=dict(D=brazo(adelante=85*g + 10*c, abre=20*g, codo=5, muneca=HA(90*g - 6*g, 85*g + 10*c, 5)), I=brazo(ik=('remo', .45))),
            patas=dict(D=pata(y=.02*abs(math.sin(t*12))*g), I=pata(y=.02*abs(math.cos(t*12))*g)), fx=fx, viento=.9*g)
    return siente(q, 'mareado', mar, t)

T_BZT = 3.4; T_BZT_SALE = .95; T_BZT_ATRAPA = 1.55; T_BZT_REVIENTA = 2.75; BZT_Z = 1.25
def p_burbuja(t):
    """Burbuja trampa: infla el buche, sopla una burbuja de pantano que flota hasta el enemigo y lo encierra; él se ríe... y la burbuja revienta salpicando todo."""
    inf = pulso(t, .1, .8, .9, 1.05); sop = pulso(t, .85, .95, 1.1, 1.3); rie = pulso(t, 1.7, 1.9, 2.7, 3.0); r = rie*abs(math.sin(t*15))
    fx = {}
    bo = np.asarray(REF['boca'], float) + V(0, 0, .05)
    if .85 <= t < T_BZT_SALE: fx['FxBurbujota'] = dict(p=tuple(bo + V(0, 0, .04)), s=.25*sube(t, .85, T_BZT_SALE))
    elif T_BZT_SALE <= t < T_BZT_ATRAPA: u = sube(t, T_BZT_SALE, T_BZT_ATRAPA); fx['FxBurbujota'] = dict(p=tuple(mz(bo + V(0, 0, .06), V(0, .46, BZT_Z), u) + V(0, .06*math.sin(math.pi*u), 0)), g=(0, 60*u, 0), s=.25 + .35*u)
    elif T_BZT_ATRAPA <= t < T_BZT_REVIENTA: u = sube(t, T_BZT_ATRAPA, 1.8); w = math.sin(t*8); fx['FxBurbujota'] = dict(p=(0, .46 + .02*w, BZT_Z), g=(0, 30*t, 6*w), s=np.array([.60 + 1.55*u + .05*w, .60 + 1.75*u - .05*w, .60 + 1.55*u + .05*w]))
    fx.update(gotas(t, T_BZT_REVIENTA, (0, .35, BZT_Z), n=12, fuerza=1.0, dur=.8)); fx.update(destello(t, T_BZT_REVIENTA, (0, .50, BZT_Z), 0, s=2.2)); fx.update(destello(t, T_BZT_REVIENTA + .06, (.15, .70, BZT_Z), 1, s=1.2))
    for k in range(3): fx.update(chispas(t, T_BZT_REVIENTA, V(0, .30, BZT_Z), 'FxChapo', 1, .7, .7, k, hacia=(.4*math.sin(k*2.1), .1, .3*math.cos(k*2.1)), s=1.0))
    for i in range(2):
        v = (t - .3 - .3*i)/.6
        if 0 <= v <= 1: fx[f'FxBurbuja{i}'] = dict(p=tuple(bo + V(.03*i, .05*v, .02)), s=.25*math.sin(math.pi*v))
    q = con(respira=.3 + .6*inf + .4*r, buche=1 + 1.8*inf, panza=1 + .05*r, giro=(-8*inf + 8*sop - 4*rie, 0, 0), cuello=(-8*inf + 8*sop, 0, 0), cabeza=(-10*inf + 10*sop - 8*rie + 3*r, 0, 0), boca=4*inf + 16*sop + 18*r,
            mejillas=1 + .6*inf, brazos=dict(D=brazo(adelante=12, codo=20, muneca=HA(0, 12, 20)), I=brazo(adelante=20*rie, abre=-20*rie, codo=70*rie, ik=tuple(np.asarray(REF['panza'], float) + V(0, .02*r, .02)) if rie > .5 else None, muneca=-30)), fx=fx)
    q = siente(q, 'burlon', pulso(t, 1.2, 1.5, 1.7, 1.9), t); return siente(q, 'feliz', rie, t)


CLIPS = [('Idle_loop', T_IDLE, p_idle),
         ('Caza_mosca', T_MOS, con_emo(p_caza_mosca, ('contento', lambda t: .6*pulso(t, .3, .5, 1.1, 1.2)), ('enojado', lambda t: pulso(t, 1.6, 1.8, 3.3, 3.6)))),
         ('Fuma_pipa', T_FUM, con_emo(p_fuma, ('feliz', lambda t: pulso(t, 1.75, 1.95, 3.3, 3.8)))),
         ('Peaje', T_PEA, con_emo(p_peaje, ('enamorado', lambda t: pulso(t, 2.3, 2.5, 3.3, 3.6)))),
         ('Pierde_moneda', T_PIE, p_pierde_moneda), ('Se_burla', T_BUR, p_se_burla),
         ('Se_moja', T_MOJ, con_emo(p_moja, ('feliz', lambda t: pulso(t, 1.6, 1.9, 3.0, 3.4)))),
         ('Croa', T_CRO, lambda t: (lambda q: dict(q, fx={**q['fx'], **notas(t, .6, REF['cabeza'] + V(.10, .16, .05))}))(siente(p_croa(t), 'contento', pulso(t, .5, .7, 2.2, 2.6), t))),
         ('Rasca_panza', T_RAS, con_emo(p_rasca, ('feliz', lambda t: .9*pulso(t, .5, .8, 2.2, 2.6)))),
         ('Duerme_loop', T_DOR, p_duerme), ('Caminar_loop', T_CAM, p_caminar), ('Saltar_loop', T_SAL, con_emo(p_saltar, ('enojado', lambda t: .5))),
         ('Te_vio', T_VIO, con_emo(p_te_vio, ('sorpresa', lambda t: pulso(t, .06, .15, .45, .6)), ('enojado', lambda t: sube(t, .5, .8)))),
         ('Remazo', T_RMZ, con_emo(p_remazo, ('enojado', lambda t: .9))), ('Bichero', T_GAN, con_emo(p_gancho, ('enojado', lambda t: .8), ('burlon', lambda t: pulso(t, 1.3, 1.5, 1.9, 2.1)))),
         ('Lenguetazo', T_LEN, con_emo(p_lenguetazo, ('enojado', lambda t: .7))), ('Lengua_y_remazo', T_LYR, con_emo(p_lengua_remazo, ('enojado', lambda t: .9))),
         ('Combo_de_remo', T_COM, con_emo(p_combo, ('enojado', lambda t: 1.0))), ('Ola_del_pantano', T_OLA, con_emo(p_ola, ('enojado', lambda t: 1.0 - pulso(t, 1.6, 1.9, 2.4, 2.8)), ('orgulloso', lambda t: pulso(t, 1.6, 1.9, 2.4, 2.8)))),
         ('Molinete', T_MOL, con_emo(p_molinete, ('enojado', lambda t: pulso(t, 0, .1, 1.4, 1.6)))), ('Burbuja_trampa', T_BZT, p_burbuja),
         ('Paletada_de_barro', T_PAL, con_emo(p_paletada, ('enojado', lambda t: .8))), ('Salto_con_pertiga', T_PER, con_emo(p_pertiga, ('enojado', lambda t: .8), ('orgulloso', lambda t: pulso(t, 2.0, 2.2, 2.6, 2.8)))),
         ('Panzazo', T_PZ, con_emo(p_panzazo, ('enojado', lambda t: .9*(1 - sube(t, 1.8, 2.0))), ('mareado', lambda t: pulso(t, 2.3, 2.45, 2.85, 3.0)))),
         ('Croar', T_CRB, con_emo(p_croar, ('enojado', lambda t: .9))), ('Escupitajo', T_ESC, con_emo(p_escupitajo, ('asco', lambda t: pulso(t, .1, .3, .75, .85)), ('burlon', lambda t: pulso(t, 1.4, 1.6, 2.1, 2.4)))),
         ('Humo_de_pipa', T_HUM, con_emo(p_humo, ('enojado', lambda t: pulso(t, 1.1, 1.25, 1.75, 1.95)), ('asco', lambda t: pulso(t, 2.0, 2.1, 2.5, 2.7)))),
         ('Golpe', T_GOL, con_emo(p_golpe, ('asustado', lambda t: pulso(t, 0, .06, .25, .7)))),
         ('Golpe_fuerte', T_FUE, con_emo(p_golpe_fuerte, ('asustado', lambda t: pulso(t, 0, .1, .4, .8)), ('enojado', lambda t: pulso(t, 1.3, 1.6, 2.0, 2.2)))),
         ('Aturdido_loop', T_ATU, con_emo(p_aturdido, ('mareado', lambda t: 1.0))),
         ('Festeja', T_FES, lambda t: (lambda q: dict(q, fx={**q['fx'], **notas(t, .3, REF['cabeza'] + V(.10, .16, .05)), **notas(t, 1.6, REF['cabeza'] + V(-.12, .16, .05))}))(siente(siente(p_festeja(t), 'feliz', 1.0, t), 'enamorado', pulso(t, 2.4, 2.6, 3.0, 3.2), t))),
         ('Muerte', T_MUE, con_emo(p_muerte, ('triste', lambda t: pulso(t, .05, .25, .7, .9)), ('nocaut', lambda t: sube(t, 1.4, 1.6)))),
         ('Derrotado_loop', T_DER, con_emo(p_derrotado, ('nocaut', lambda t: 1.0)))]

def animar(m, solo=None, lista=None):
    import sapo as S
    HC = S.HC; REF['cabeza'] = HC.copy(); REF['boca_r'] = HC + V(0, S.LABIO - .004, .150); REF['boca'] = HC + V(0, S.LABIO - .004, .185); REF['nariz_r'] = HC + V(0, .033, .160)
    REF['mano_i'] = m.brazo['I']['W'].copy(); REF['mano_d'] = m.brazo['D']['W'].copy(); REF['remo_g'] = m.remo['g'].copy(); REF['pipa'] = m.pipa['c'].copy(); REF['pipa_b'] = m.pipa['c'] + m.pipa['d']*.086 + V(0, .02, 0)
    REF['caracol'] = m.piezas['Caracol']['pivote'] + V(-.010, -.040, -.010); REF['panza'] = S.sobre(.27, -.25, .02); REF['sombrero_c'] = m.piezas['Sombrero']['pivote'].copy()
    REF['sombrero_top_r'] = m.piezas['Sombrero']['pivote'] + V(-.04, .03, .02); REF['sombrero_top'] = REF['sombrero_top_r'] + V(0, .02, 0)
    REF['boca_mundo_muerto'] = V(.06, .10, -.66)
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, n, T, f)
