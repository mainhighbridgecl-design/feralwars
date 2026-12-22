"""Animaciones del Cuervo Agorero: su propio esqueleto de ave, posturas por clip y resortes para todo lo que cuelga.

Un clip es una función pose(t) que devuelve con(...): lo que no se nombra queda como en BASE.

    cuerpo=(x, y, z)  giro=(cabeceo, lados, ladeo)  aplasta   el tronco: se corre, gira y se aplasta (las patas siguen plantadas)
    cuello, cabeza = (cabeceo, lados, ladeo)                  cabeceo positivo = hacia abajo
    pico = grados que abre   barba = cuánto se erizan las plumas de la garganta   respira = aire (0 a 1)
    parp = (D, I) párpados (0 abierto, 1 cerrado)   ceja = (D, I) grados (positivo = ceño)   ojos = (lados, alto) adónde mira
    alas = {'D': ala(...), 'I': ...}   abre (0 plegada, 1 abierta), alza, adelante, gira, aleteo (grados de la punta)
    patas = {'D': pata(...), 'I': ...}  el tobillo va a (x, y, z) del mundo; suelto = cuelga del cuerpo en vez de pisar
    rabadilla = (sube, abre)   sombrero = (cabeceo, lados, ladeo, alto)   llama = tamaño de la llama de la vela (0 = apagada)
    polilla = None (posada en el sombrero) o dict(p=(x, y, z) en el mundo, giro=(x, y, z), alas=grados)   tapa = grados del morral
    fx = {'FxCarta0': dict(p=..., g=(..), s=...), ...}             efectos sueltos, en el mundo

Los resortes (tiras del manto, collar, penacho de la nuca, plumas de la garganta, pluma del sombrero, plumas de atrás) se simulan
encima con lo que hace el cuerpo: llegan tarde, se pasan y vuelven. Los bucles se simulan dos vueltas para que cierren exactos.
"""
import math
import numpy as np
from prismas import *

TAU = 2*math.pi
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))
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

def ala(abre=0.0, alza=0.0, adelante=0.0, gira=0.0, aleteo=0.0, codo=0.0): return dict(abre=abre, alza=alza, adelante=adelante, gira=gira, aleteo=aleteo, codo=codo)
def pata(x=0.0, y=0.0, z=0.0, suelto=0.0, dedos=0.0): return dict(x=x, y=y, z=z, suelto=suelto, dedos=dedos)
PLEGADA = ala()
BASE = dict(cuerpo=(0, 0, 0), giro=(0, 0, 0), aplasta=1.0, raiz=(0, 0, 0), raizg=(0, 0, 0), cuello=(0, 0, 0), cabeza=(0, 0, 0), pico=0.0, barba=0.0, respira=.3,
            parp=(0, 0), ceja=(0, 0), ojos=(0, 0), alas=dict(D=PLEGADA, I=PLEGADA), patas=dict(D=pata(), I=pata()), rabadilla=(0, 0), sombrero=(0, 0, 0, 0), sombrero_mundo=None,
            llama=1.0, polilla=None, tapa=0.0, fx={}, viento=0.0)
def con(b=None, **k): d = dict(BASE if b is None else b); d.update(k); return d

# alas. Plegada: el antebrazo se dobla bajo el brazo y la mano vuelve (giros de 172° sobre el eje de las plumas), y el ala entera
# queda parada al costado del cuerpo con las plumas hacia atrás y abajo. Abierta: como está armada en el modelo.
def marco_ala(s, plumas=(.20, -.58, -.79), fuera=(1, .10, 0)):
    z = -uni(V(s*plumas[0], plumas[1], plumas[2])); o = V(s*fuera[0], fuera[1], fuera[2]); y = uni(o - z*np.dot(o, z)); x = np.cross(y, z); return np.column_stack([x, y, z])
ALA_PLEGADA = {s: (marco_ala(s), giro(0, 0, s*172), giro(0, 0, -s*172)) for s in (1, -1)}
ALA_ABIERTA = {s: (giro(0, s*4, s*6), giro(0, -s*4, 0), giro(0, s*4, -s*4)) for s in (1, -1)}
def de_cuat(q):
    x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
def mezcla(A, B, u):
    if u <= 0: return A
    if u >= 1: return B
    a, b = np.asarray(cuat(A)), np.asarray(cuat(B))
    if np.dot(a, b) < 0: b = -b
    c = float(np.clip(np.dot(a, b), -1, 1)); th = math.acos(c)
    q = a*(1 - u) + b*u if th < 1e-4 else (math.sin((1 - u)*th)*a + math.sin(u*th)*b)/math.sin(th)
    return de_cuat(q/np.linalg.norm(q))

def espejo(g, s): return (g[0], g[1]*s, g[2]*s)
def alinea(a, b):
    """Giro mínimo que lleva la dirección a a la b."""
    a, b = uni(a), uni(b); v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -.9999: return eje_giro(np.cross(a, V(1, 0, 0)) if abs(a[0]) < .9 else np.cross(a, V(0, 1, 0)), math.pi)
    if np.linalg.norm(v) < 1e-9: return np.eye(3)
    return eje_giro(v, math.atan2(np.linalg.norm(v), c))


class Cuervo:
    """Cinemática directa del esqueleto: giros locales -> mundo, con piernas por cinemática inversa."""
    def __init__(s, m):
        s.m = m; s.P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; s.pad = {n: m.piezas[n]['padre'] for n in m.orden}
        s.pata = m.pata; s.L = {l: (np.linalg.norm(q['K'] - q['H']), np.linalg.norm(q['A'] - q['K'])) for l, q in m.pata.items()}

    def mundo(s, loc, tras=None):
        W, pos = {}, {}; tras = tras or {}
        for n in s.m.orden:
            R = loc.get(n, np.eye(3)); p = s.pad[n]
            if p is None: W[n] = R; pos[n] = s.P[n] + tras.get(n, 0)
            else: W[n] = W[p] @ R; pos[n] = pos[p] + W[p] @ (s.P[n] - s.P[p] + tras.get(n, 0))
        return W, pos

    def resolver(s, q):
        loc, tras, esc = {}, {}, {}
        loc['Cuervo'] = giro(*q['raizg']); tras['Cuervo'] = np.asarray(q['raiz'], float)
        loc['Cuerpo'] = giro(*q['giro']); tras['Cuerpo'] = np.asarray(q['cuerpo'], float)
        a = q['aplasta']; b = q['respira']; esc['Cuerpo'] = np.array([1/math.sqrt(a) + .012*b, a, 1/math.sqrt(a) + .018*b])
        loc['Cuello'] = giro(*q['cuello']); loc['Cabeza'] = giro(*q['cabeza']); loc['PicoInf'] = giro(q['pico'], 0, 0)
        esc['Barba'] = np.array([1 + .25*q['barba'], 1 + .35*q['barba'], 1 + .30*q['barba']])
        for l, s_ in (('D', 1), ('I', -1)):
            w = q['alas'][l]; u = lim(w['abre'], 0, 1); G = [mezcla(f, o, u) for f, o in zip(ALA_PLEGADA[s_], ALA_ABIERTA[s_])]
            loc['Ala' + l] = giro(0, s_*w['adelante'], -s_*w['alza']) @ G[0] @ giro(w['gira'], 0, 0)
            loc['Codo' + l] = G[1] @ giro(0, 0, s_*w['codo']); loc['Mano' + l] = G[2] @ giro(0, 0, -s_*w['aleteo'])
            tras['Ala' + l] = V(s_*.035, -.010, -.010)*(1 - u)          # plegada se apoya por fuera del cuerpo
            loc['Parpado' + l] = giro(100*lim(q['parp'][0 if l == 'D' else 1], -.3, 1.05), 0, 0); loc['Ceja' + l] = giro(0, 0, -s_*q['ceja'][0 if l == 'D' else 1])
            loc['Ojo' + l] = giro(-q['ojos'][1], q['ojos'][0], 0)
        loc['Rabadilla'] = giro(-q['rabadilla'][0], 0, 0); esc['Rabadilla'] = np.array([1 + .35*q['rabadilla'][1], 1, 1])
        sb = q['sombrero']; loc['Sombrero'] = giro(sb[0], sb[1], sb[2]); tras['Sombrero'] = V(0, sb[3], 0)
        esc['Llama'] = np.array([.75 + .25*q['llama'], q['llama'], .75 + .25*q['llama']])*(1 if q['llama'] > .02 else .002)
        loc['TapaMorral'] = giro(-q['tapa'], 0, 0)
        W, pos = s.mundo(loc, tras)
        for l, s_ in (('D', 1), ('I', -1)):          # piernas: el tobillo va donde dice la pata (o cuelga si está suelta)
            p = q['patas'][l]; H = pos['Muslo' + l]; Rb = W['Cuerpo']; A0 = s.pata[l]['A'] + V(p['x'], p['y'], p['z'])
            colg = H + Rb @ (s.pata[l]['A'] - s.pata[l]['H']) + Rb @ V(0, .02, -.03)
            T = mz(A0, colg, lim(p['suelto']))
            L1, L2 = s.L[l]; d = T - H; dl = np.linalg.norm(d); dl = min(dl, (L1 + L2)*.998); dd = uni(d)
            lado = Rb @ V(1, 0, 0); ad = uni(np.cross(lado, dd)); ad = ad if np.dot(ad, Rb @ V(0, 0, 1)) > 0 else -ad
            x = (L1*L1 - L2*L2 + dl*dl)/(2*dl); h = math.sqrt(max(0.0, L1*L1 - x*x)); K = H + dd*x + ad*h; A = H + dd*dl
            Wp = W['Cuerpo']; v1 = Wp @ (s.pata[l]['K'] - s.pata[l]['H']); Wm = alinea(v1, K - H) @ Wp
            v2 = Wm @ (s.pata[l]['A'] - s.pata[l]['K']); Wt = alinea(v2, A - K) @ Wm
            yaw = math.atan2(float((W['Cuervo'] @ Rb @ V(0, 0, 1))[0]), float((W['Cuervo'] @ Rb @ V(0, 0, 1))[2]))
            Wpie = ry(yaw) @ giro(p['dedos']*20 + 40*lim(p['suelto']), 0, 0)
            loc['Muslo' + l] = Wp.T @ Wm; loc['Tarso' + l] = Wm.T @ Wt; loc['Pie' + l] = Wt.T @ Wpie
        W, pos = s.mundo(loc, tras)
        return loc, tras, esc, W, pos


# ------------------------------------------------------------------------------ resortes de lo que cuelga
CUELGA = [('Tira0', 3.2, .30, 55, 2.0), ('Tira1', 3.5, .30, 55, 2.0), ('Tira2', 3.0, .30, 55, 2.0), ('Tira3', 3.4, .30, 55, 2.0), ('Tira4', 3.1, .30, 55, 2.0), ('Tira5', 3.6, .30, 55, 2.0), ('Tira6', 2.9, .30, 55, 2.0),
          ('Colgante', 2.6, .22, 50, 1.4), ('Nuca', 5.5, .35, 30, 1.0), ('Barba', 6.0, .40, 18, .7), ('Pluma', 4.2, .26, 35, 1.6), ('Rabadilla', 5.0, .38, 22, .9), ('Nuca', 5.5, .35, 30, 1.0)]
class Resortes:
    """Cada pieza que cuelga es un péndulo con resorte: la empujan la aceleración de su punto de giro y el viento."""
    def __init__(s): s.e = {n: [np.zeros(2), np.zeros(2)] for n, *_ in CUELGA}; s.ant = None
    def paso(s, pos, W, dt, viento=0.0):
        out = {}; ant = s.ant or {n: [pos[n], pos[n]] for n in s.e}
        for n, hz, fr, tope, peso in CUELGA:
            if n not in pos or n in out: continue
            p0, p1 = ant[n]; a = (pos[n] - 2*p1 + p0)/(dt*dt) if s.ant else np.zeros(3); Rp = W[n] @ np.linalg.inv(W[n]) if False else W[n]
            loc = Rp.T @ a                    # aceleración en los ejes de la pieza
            obj = np.array([-loc[2], loc[0]])*.020*peso + np.array([viento*6, 0])
            x, v = s.e[n]; w = TAU*hz; acc = w*w*(obj - x) - 2*fr*w*v; v = v + acc*dt; x = x + v*dt; x = np.clip(x, -tope, tope); s.e[n] = [x, v]
            out[n] = giro(x[0], 0, x[1])
        s.ant = {n: [ant[n][1], pos[n]] for n in s.e}; return out


def hornear(m, nombre, T, f, fps=30, bucle=None):
    esq = Cuervo(m); r = Resortes(); dt = 1/fps; n = int(round(T*fps)); bucle = nombre.endswith('_loop') if bucle is None else bucle
    pases = list(range(n + 1)) if not bucle else list(range(n)) + list(range(n + 1))
    cuadros = {}
    for i, k in enumerate(pases):
        t = k*dt; q = f(t); loc, tras, esc, W, pos = esq.resolver(q); extra = r.paso(pos, W, dt, q.get('viento', 0))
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
        pol(m, q, W, pos, o, t); fxs(m, q, W, pos, o)
        if q['sombrero_mundo'] is not None:          # el sombrero se cae: se pone en el mundo
            p_, g_ = q['sombrero_mundo']; Wp = W['Cabeza']; Pw = pos['Cabeza']; o['Sombrero'] = dict(r=Wp.T @ giro(*g_), t=Wp.T @ (np.asarray(p_, float) - Pw) - (m.piezas['Sombrero']['pivote'] - m.piezas['Cabeza']['pivote']))
        return o
    m.clip(nombre, T, pose, fps)

def pol(m, q, W, pos, o, t):
    """La polilla: posada en el sombrero (aleteando apenas) o volando donde diga el clip."""
    Pc = m.piezas['Cuervo']['pivote']; base = m.piezas['Polilla']['pivote']
    if q['polilla'] is None:
        h = 'Sombrero'; Wh, ph = W[h], pos[h]; w = Wh @ (base - m.piezas[h]['pivote']) + ph
        if q['sombrero_mundo'] is not None: w = np.asarray(q['sombrero_mundo'][0], float) + giro(*q['sombrero_mundo'][1]) @ (base - m.piezas[h]['pivote'])
        R = W['Cuervo'].T @ (Wh if q['sombrero_mundo'] is None else giro(*q['sombrero_mundo'][1])); al = 8 + 10*max(0.0, math.sin(t*2.2))**8*math.sin(t*60)
    else:
        w = np.asarray(q['polilla']['p'], float); R = W['Cuervo'].T @ giro(*q['polilla'].get('giro', (0, 0, 0))); al = q['polilla'].get('alas', 50*math.sin(t*TAU*14))
    o['Polilla'] = dict(r=R, t=W['Cuervo'].T @ (w - pos['Cuervo']) - (base - Pc))
    o['AlaPolD'] = dict(r=giro(0, 0, -al)); o['AlaPolI'] = dict(r=giro(0, 0, al))

def fxs(m, q, W, pos, o):
    for n, d in q['fx'].items():
        if n not in m.piezas: continue
        base = m.piezas[n]['pivote']
        def mundo_(p, en):
            p = np.asarray(p, float)
            return p if not en else pos[en] + W[en] @ (p - m.piezas[en]['pivote'])
        p = mundo_(d.get('p', base), d.get('en'))
        if 'q' in d: p = p*(1 - d['u']) + mundo_(d['q'], d.get('en_q'))*d['u']
        R = giro(*d.get('g', (0, 0, 0)))
        if d.get('en') and d.get('gira_con', True): R = W['Cuervo'].T @ W[d['en']] @ R
        o[n] = dict(r=R, t=W['Cuervo'].T @ (p - pos['Cuervo']) - (base - m.piezas['Cuervo']['pivote']), s=np.ones(3)*max(.002, d.get('s', 1.0)) if np.isscalar(d.get('s', 1.0)) else np.asarray(d['s'], float))


# ------------------------------------------------------------------------------ clips
REF = {}          # puntos del modelo en reposo (los llena animar): polilla, punta del pico, morral
def respira(t, T=2.4): return .5 - .5*math.cos(TAU*t/T)
def parpadea(t, *cuando): return max([campana(t, c, .09) for c in cuando] + [0.0])
def llama_viva(t, k=1.0): return k*(1 + .12*math.sin(t*23) + .08*math.sin(t*37))
def ALAS(**k): a = ala(**k); return dict(D=a, I=a)
def ALAS2(d, i): return dict(D=d, I=i)
def junto(a, b, w):
    """Mezcla dos alas (dict de ala)."""
    return {k: a[k]*(1 - w) + b[k]*w for k in a}
def vuela(p, g=(0, 0, 0), alas=None): d = dict(p=tuple(p), giro=g); d.update({} if alas is None else dict(alas=alas)); return d
def cerca(p, q, u): return tuple(np.asarray(p, float)*(1 - u) + np.asarray(q, float)*u)
def carta(p, g=(0, 0, 0), s=1.0): return dict(p=tuple(p), g=g, s=s)
def estrella(t, t0, c, i=0, dur=.5, alto=.12):
    u = (t - t0)/dur
    if not 0 <= u <= 1: return {}
    return {f'FxEstrella{i % 3}': dict(p=tuple(np.asarray(c, float) + V(0, alto*math.sin(math.pi*u), 0)), g=(0, 0, 400*u), s=math.sin(math.pi*u)*1.0)}
def humo(t, t0, c, n=4, dur=.9, sube_=.25, abre=.18):
    o = {}
    for i in range(n):
        u = (t - t0 - .05*i)/dur
        if 0 <= u <= 1: a = TAU*i/n; o[f'FxHumo{i}'] = dict(p=tuple(np.asarray(c, float) + V(math.sin(a)*abre*u, sube_*u, math.cos(a)*abre*u)), s=(.4 + .9*u)*math.sin(math.pi*min(1, u*1.3)))
    return o
def plumas(t, t0, c, n=8, dur=1.0, fuerza=.6, i0=0):
    o = {}
    for i in range(n):
        u = (t - t0)/dur
        if 0 <= u <= 1:
            a = TAU*(i + .3)/n; v = V(math.sin(a)*fuerza*.6, fuerza*(.5 + .4*((i*5) % 3)/2), math.cos(a)*fuerza*.6); y = v[1]*u*dur - 1.4*(u*dur)**2 + .05*math.sin(u*12 + i)
            p = np.asarray(c, float) + V(v[0]*u*dur, y, v[2]*u*dur); p[1] = max(p[1], .01)
            o[f'FxPluma{(i + i0) % 8}'] = dict(p=tuple(p), g=(70*math.sin(u*9 + i), 200*u + 40*i, 80*math.sin(u*7 + i)), s=1.0*(1 - sube(u, .85, 1)))
    return o
PICO = lambda: REF['pico']

T_IDLE = 4.8
def p_idle(t):
    """Quieto: respira inflando el pecho, mira a un lado y al otro a tirones, como pájaro, parpadea y la vela tiembla."""
    b = respira(t, 2.4); mira = k1(t, (0, 0), (.9, 0), (1.0, 26, 'd'), (2.1, 26), (2.2, -20, 'd'), (3.4, -20), (3.5, 0, 'd'))
    return con(respira=b, cuerpo=(0, .004*b, 0), cuello=(-3 + 2*b, mira*.35, 0), cabeza=(2 - 2*b, mira*.65, 4*math.sin(TAU*t/T_IDLE)), parp=(parpadea(t, 1.6, 4.1) + .12,)*2,
               ceja=(8, 8), alas=ALAS(alza=2*b), llama=llama_viva(t), rabadilla=(3*b, 0))

T_ACI = 3.6
def p_acicala(t):
    """Se acicala: abre un poco el ala, mete el pico entre las plumas, tironea una, la sacude y queda conforme."""
    a = pulso(t, .25, .6, 2.7, 3.2); mete = pulso(t, .55, .85, 1.25, 1.4) + pulso(t, 1.55, 1.8, 2.25, 2.45); tir = campana(t, 1.33, .12) + campana(t, 2.35, .12); sac = pulso(t, 2.6, 2.7, 2.95, 3.1)
    return con(respira=respira(t), giro=(6*a, -8*a, -10*a), cuello=(18*mete + 6*a, -50*a - 10*tir, -14*a), cabeza=(14*mete - 14*tir, -45*a, -25*a + 20*tir),
               pico=12*tir + 6*mete, parp=(.4*a + .5*mete,)*2, alas=ALAS2(ala(abre=.08*a, alza=8*a), ala(abre=.30*a + .15*tir, alza=30*a, adelante=-10*a, aleteo=10*sac*math.sin(t*50))),
               barba=.3*sac, cuerpo=(0, -.01*a, 0), aplasta=1 + .03*sac*math.sin(t*50), llama=llama_viva(t), ceja=(4, 4))

T_SAC = 2.4
def p_sacude(t):
    """Se sacude entero como perro mojado: se esponja, tiembla rapidísimo de la cabeza a la cola y queda despeinado un instante."""
    e = pulso(t, .2, .45, 1.6, 2.0); v = pulso(t, .5, .6, 1.45, 1.6); w = math.sin(t*70)
    return con(respira=.6, barba=e, aplasta=1 - .04*e + .02*v*w, giro=(0, 10*v*w, 5*v*w), cuello=(-5*e, 18*v*math.sin(t*70 + .6), 0), cabeza=(-6*e, 22*v*math.sin(t*70 + 1.1), 10*v*w),
               parp=(.9*v,)*2, alas=ALAS(abre=.15*e, alza=10*e + 8*v*w), rabadilla=(10*e, .8*e), llama=llama_viva(t, 1 - .5*v), viento=.3*v*w, sombrero=(0, 0, 6*v*w, .02*v*abs(w)))

T_CAR = 5.4
def p_carta(t):
    """Saca una carta del morral con el pico, la da vuelta, te la muestra con cara de «ya te toca»... y se ríe a graznidos."""
    baja = pulso(t, .3, .8, 1.1, 1.5); muestra = pulso(t, 1.5, 1.9, 3.6, 4.1); rie = pulso(t, 3.6, 3.75, 4.8, 5.1); ri = rie*abs(math.sin(t*16))
    mor = REF['morral'] + V(0, .06, .02); pico = PICO(); boca = pico + V(0, -.050, -.040)
    if t < 1.5: c0 = dict(p=tuple(mor), q=tuple(boca), en_q='Cabeza', u=sube(t, 1.05, 1.5), g=(-70, 0, 0))
    elif t < 3.6: c0 = dict(p=tuple(boca), en='Cabeza', g=(-10*(1 - sube(t, 1.5, 1.9)), 180*(1 - sube(t, 1.6, 2.1)), 0))
    else: c0 = dict(p=tuple(boca), en='Cabeza', q=tuple(mor), u=sube(t, 4.2, 4.8), g=(-70*sube(t, 4.2, 4.8), 0, 0), gira_con=False)
    c0['s'] = sube(t, .95, 1.05)*(1 - sube(t, 4.7, 4.8)); fx = {'FxCarta0': c0}
    return con(respira=respira(t), giro=(10*baja - 4*rie, -10*baja, 0), cuello=(35*baja - 12*muestra - 8*ri, -30*baja, 0), cabeza=(30*baja - 20*muestra + 10*ri, -25*baja + 6*muestra, 10*muestra),
               pico=10*campana(t, 1.05, .1) + 14*ri + 4*muestra*0, tapa=40*pulso(t, .7, .9, 1.2, 1.4), ceja=(20*muestra + 8, 20*muestra + 8), parp=(.15 + .2*muestra,)*2, barba=.5*rie,
               alas=ALAS2(ala(abre=.15*rie, alza=20*ri), ala(abre=.15*rie, alza=20*ri)), aplasta=1 - .03*ri, fx=fx, llama=llama_viva(t))

T_MAL = 5.2
def p_carta_mala(t):
    """Saca una carta... y le sale a él la mala suerte: ojos como platos, se eriza entero, la tira lejos, la carta arde y él se tapa con las alas."""
    baja = pulso(t, .3, .7, 1.0, 1.3); lee = pulso(t, 1.3, 1.6, 2.2, 2.3); susto = sube(t, 2.2, 2.35)*(1 - sube(t, 4.5, 5.0)); tira = pulso(t, 2.6, 2.75, 2.9, 3.2); tapa_ = pulso(t, 3.2, 3.5, 4.4, 4.9)
    mor = REF['morral'] + V(0, .06, .02); pico = PICO(); boca = pico + V(0, -.050, -.040); s_ = sube(t, .9, 1.0)
    if t < 1.3: c1 = dict(p=tuple(mor), q=tuple(boca), en_q='Cabeza', u=sube(t, .95, 1.3), g=(-70, 0, 0))
    elif t < 2.6: c1 = dict(p=tuple(boca), en='Cabeza', g=(-10, 180*sube(t, 1.3, 1.6), 0))
    else:
        u = sube(t, 2.6, 3.05); c1 = dict(p=tuple(np.asarray(pico, float) + V(-.4*u, .35*math.sin(math.pi*u) + .05*u, -.05 - .15*u)), g=(-80 + 400*u, 300*u, 0))
    if t >= 3.05: s_ = 1 - sube(t, 3.4, 3.6)
    c1['s'] = s_; fx = {'FxCarta1': c1}; fx.update(humo(t, 3.1, V(-.42, .62, .30), 4, .9, .30, .14))
    w = math.sin(t*55)
    return con(respira=.8 if susto else respira(t), giro=(10*baja - 10*susto + 14*tapa_, 0, 0), cuerpo=(0, .03*pulso(t, 2.2, 2.3, 2.4, 2.6), -.03*susto), aplasta=1 + .06*pulso(t, 2.2, 2.3, 2.4, 2.6) - .04*tapa_,
               cuello=(30*baja - 25*lee - 15*susto + 20*tapa_, 0, 0), cabeza=(25*baja - 10*lee - 10*susto + 25*tapa_ + 3*susto*w, 25*tira, 0), pico=24*pulso(t, 2.2, 2.3, 2.5, 2.7) + 6*susto,
               parp=(-.25*susto + .9*tapa_,)*2, ceja=(-20*susto + 8, -20*susto + 8), barba=susto, tapa=35*pulso(t, .6, .8, 1.0, 1.2),
               alas=ALAS2(ala(abre=.25*susto + .25*tapa_, alza=35*susto + 10*tapa_, adelante=50*tapa_, aleteo=8*susto*w), ala(abre=.25*susto + .45*tira + .25*tapa_, alza=35*susto + 30*tira + 10*tapa_, adelante=60*tira + 50*tapa_)),
               rabadilla=(14*susto, .8*susto), fx=fx, llama=llama_viva(t), viento=.4*tira, sombrero=(0, 0, 0, .025*pulso(t, 2.2, 2.3, 2.5, 2.8)))

T_GRA = 2.2
def p_grazna(t):
    """Grazna tres veces, estirando el cuello y erizando la barba; con cada ¡cra! se le levanta el sombrero."""
    o = sum(campana(t, c, .14) for c in (.5, .95, 1.4)); pre = pulso(t, .1, .35, 1.6, 1.9)
    return con(respira=.5 + .5*o, giro=(-6*pre + 8*o, 0, 0), cuello=(-15*pre + 18*o, 0, 0), cabeza=(-10*pre - 10*o, 0, 0), pico=34*o, barba=pre*.5 + .6*o, ceja=(14, 14), parp=(.1,)*2,
               alas=ALAS(abre=.10*o, alza=14*o), sombrero=(0, 0, 0, .030*o), aplasta=1 - .03*o, llama=llama_viva(t, 1 + .3*o), rabadilla=(10*o, .5*o))

T_LAD = 2.8
def p_ladea(t):
    """Curioso: ladea la cabeza para un lado, después del todo para el otro, y te mira con un solo ojo."""
    g = k1(t, (0, 0), (.3, 0), (.5, 38, 'r'), (1.2, 38), (1.4, -50, 'r'), (2.2, -50), (2.5, 0))
    return con(respira=respira(t), cabeza=(0, 0, g), cuello=(-5, g*.2, g*.15), ojos=(0, 0), parp=(.1 + .3*(g < -20), .1), ceja=(4 - .2*g, 4 + .2*g), llama=llama_viva(t), pico=4*campana(t, 1.9, .15))

T_POL = 5.4
def p_polilla(t):
    """La polilla baja del sombrero y se le para en la punta del pico: se pone bizco, la quiere morder... y le muerde el aire. Ella vuelve al sombrero."""
    R = REF['polilla']; pk = PICO() + V(0, .020, .006)
    if t < .3 or t > 4.9: pol = None
    elif t < 1.4:
        u = sube(t, .3, 1.4); a = u*TAU*1.2; pol = vuela(cerca(R, pk, u) + V(.12*math.sin(a)*(1 - u), .08*math.sin(math.pi*u), .10*math.cos(a)*(1 - u)), (0, 300*u, 0))
    elif t < 3.0: pol = vuela(pk, (0, 180, 0), 6 + 20*max(0.0, math.sin(t*3))**10*math.sin(t*40))
    else:
        u = sube(t, 3.0, 4.9); pol = vuela(cerca(pk, R, u) + V(-.18*math.sin(math.pi*u), .14*math.sin(math.pi*u), .05*math.sin(TAU*u)), (0, 180 - 180*u, 0))
    biz = pulso(t, 1.3, 1.5, 2.8, 2.95); mord = campana(t, 2.9, .08) + campana(t, 3.2, .08); sigue = pulso(t, 3.0, 3.2, 4.4, 4.9)
    return con(respira=respira(t), cuello=(-10*biz + 5*mord, -15*sigue*math.sin(TAU*(t - 3)*.5), 0), cabeza=(10*biz - 12*mord - 20*sigue, 25*sigue*math.sin(TAU*(t - 3)*.5), 6*biz), pico=30*mord,
               ojos=(0, -14*biz), parp=(.25*biz,)*2, ceja=(-10*biz + 15*mord, -10*biz + 15*mord), polilla=pol, llama=llama_viva(t), barba=.4*mord)

T_VEL = 4.6
def p_vela(t):
    """Una ráfaga le apaga la vela: ¡mal agüero! Se asusta, aletea desesperado... y con el aleteo la llama vuelve a prender. Se arregla el sombrero."""
    sopla = pulso(t, .3, .5, .7, .9); fuego = 1 - sube(t, .45, .7) + sube(t, 2.9, 3.3); susto = pulso(t, .9, 1.05, 2.9, 3.4); ale = pulso(t, 1.6, 1.8, 2.9, 3.3); w = math.sin(TAU*t*6)
    alivio = pulso(t, 3.3, 3.6, 4.1, 4.5)
    return con(respira=.7 if susto else respira(t), viento=.6*sopla, giro=(-8*susto, 0, 0), cuerpo=(0, .04*ale*max(0.0, w), 0), aplasta=1 - .04*alivio,
               cuello=(-15*susto + 10*alivio, 0, 0), cabeza=(-25*pulso(t, .9, 1.1, 1.6, 1.8) + 5*alivio, -40*pulso(t, .9, 1.1, 1.6, 1.8), 8*sopla), pico=18*pulso(t, 1.0, 1.1, 1.3, 1.5) + 10*ale,
               parp=(-.2*susto + .8*alivio,)*2, ceja=(-15*susto + 8, -15*susto + 8), barba=susto, alas=ALAS(abre=.8*ale + .1*susto, alza=10 + 45*ale*w, aleteo=-20*ale*w),
               sombrero=(-10*sopla, 0, -12*sopla, .01*alivio*math.sin(t*30)), llama=llama_viva(t, max(.01, fuego)), fx=humo(t, .65, REF['llama'], 3, .9, .22, .05), patas=dict(D=pata(y=.04*ale*max(0.0, w)), I=pata(y=.04*ale*max(0.0, w))))

T_DOR = 4.0
def p_duerme(t):
    """Duerme parado: esconde la cabeza contra el pecho, esponjado; la vela baja y la polilla también duerme."""
    b = respira(t, T_DOR)
    return con(respira=.3 + .5*b, aplasta=.96 + .02*b, cuerpo=(0, -.02, 0), giro=(6, 0, 0), cuello=(26, -10, 0), cabeza=(18, -25, -20 + 2*b), parp=(1, 1), barba=.4, llama=.45 + .05*math.sin(t*9),
               alas=ALAS(alza=-2 + 2*b), rabadilla=(-6, .2), pico=2*b, patas=dict(D=pata(), I=pata(y=.05, suelto=.6)))

T_CAM = .80; V_CAM = .55
def p_caminar(t):
    """Camina como cuervo: pasos alternados, sacando pecho y con el cabeceo de pájaro (la cabeza se queda quieta y alcanza al cuerpo)."""
    u = (t % T_CAM)/T_CAM; L = V_CAM*T_CAM*.6
    def pie(f):
        x = (u + f) % 1.0
        if x < .6: return pata(z=L*(.5 - x/.6))
        k = (x - .6)/.4; return pata(z=L*(-.5 + suave(k)), y=.05*math.sin(math.pi*k))
    bob = math.sin(TAU*u*2); cab = ((u*2) % 1.0)
    return con(respira=.4, cuerpo=(0, .012*abs(math.sin(TAU*u)), 0), giro=(6, 6*math.sin(TAU*u), 4*math.sin(TAU*u)), patas=dict(D=pie(0), I=pie(.5)),
               cuello=(-4, -6*math.sin(TAU*u), 0), cabeza=(2, -4*math.sin(TAU*u), 0), alas=ALAS(alza=3*bob), rabadilla=(4*bob, 0), llama=llama_viva(t), ceja=(10, 10))
def p_caminar_c(t): q = p_caminar(t); return q

T_COR = .48; V_COR = 1.5
def p_correr(t):
    """Corre a saltos con las dos patas juntas y las alas medio abiertas para equilibrarse."""
    u = (t % T_COR)/T_COR; L = V_COR*T_COR*.42
    if u < .42: z = L*(.5 - u/.42); y = 0.0; air = 0.0
    else: k = (u - .42)/.58; z = L*(-.5 + suave(k)); y = .09*math.sin(math.pi*k); air = math.sin(math.pi*k)
    w = math.sin(TAU*u)
    return con(respira=.7, raiz=(0, .10*air, 0), cuerpo=(0, -.015*(1 - air), 0), giro=(14 - 6*air, 0, 0), aplasta=1 - .05*(1 - air)*campana(u, .2, .2) + .03*air,
               patas=dict(D=pata(z=z, y=y - .10*air, suelto=.3*air), I=pata(z=z, y=y - .10*air, suelto=.3*air)), cuello=(-10 + 6*w, 0, 0), cabeza=(-4 - 6*w, 0, 0),
               alas=ALAS(abre=.35 + .1*air, alza=25 + 25*w, aleteo=-15*w), viento=.5, rabadilla=(10*air, .3), llama=llama_viva(t, .8), ceja=(12, 12), pico=6)

T_VUE = .60
def p_vuelo(t):
    """Vuela aleteando fuerte, con las patas recogidas y el manto flameando."""
    u = (t % T_VUE)/T_VUE; w = math.sin(TAU*u); w2 = math.sin(TAU*u - 1.0)
    return con(respira=.7, raiz=(0, .55 + .05*math.sin(TAU*u + 2.2), 0), giro=(30, 0, 0), cuerpo=(0, 0, 0), cuello=(-30, 0, 0), cabeza=(-6, 0, 0),
               patas=dict(D=pata(suelto=1, dedos=1), I=pata(suelto=1, dedos=1)), alas=ALAS(abre=1, alza=48*w, aleteo=-30*w2, adelante=12*w, gira=-10*w), viento=.9, rabadilla=(-10, 1),
               llama=llama_viva(t, .8), ceja=(10, 10), pico=4)

T_VIO = 1.7
def p_te_vio(t):
    """¡Te vio!: da un respingo, se eriza, abre las alas para verse más grande y te clava los ojos rojos."""
    s_ = sube(t, .1, .22); gr = pulso(t, .45, .7, 1.2, 1.6); w = math.sin(t*40)
    return con(respira=.8, cuerpo=(0, .05*pulso(t, .1, .2, .25, .4), 0), aplasta=1 + .08*pulso(t, .1, .2, .25, .4) - .05*gr, giro=(-10*s_ + 12*gr, 0, 0), cuello=(-20*s_ + 20*gr, 0, 0),
               cabeza=(-6*s_ + 2*gr*w, 0, 0), pico=26*gr, barba=s_, parp=(-.25*s_,)*2, ceja=(22*s_, 22*s_), alas=ALAS(abre=.55*gr + .15*s_, alza=30*gr + 10*s_),
               sombrero=(0, 0, 0, .04*pulso(t, .1, .2, .25, .45)), rabadilla=(12*s_, s_), llama=llama_viva(t, 1 + .5*gr), fx={'FxAviso': dict(p=(0, 1.22 + .05*s_, .05), s=1.2*pulso(t, .08, .2, .9, 1.1))})

T_PIC = 1.25; T_PIC_GOLPE = .62
def p_picotazo(t):
    """Picotazo (su golpe de siempre): echa la cabeza bien atrás, se agacha... y clava el pico adelante; queda un instante estirado."""
    c = pulso(t, .05, .45, .55, .62); g = pulso(t, .55, T_PIC_GOLPE, .78, 1.05)
    return con(respira=.6, giro=(-10*c + 16*g, 0, 0), cuerpo=(0, -.03*c - .02*g, -.04*c + .12*g), aplasta=1 - .05*c, cuello=(-30*c + 26*g, 0, 0), cabeza=(-18*c + 8*g, 0, 0), pico=8*c + 30*pulso(t, .5, .56, .6, .7),
               ceja=(25, 25), parp=(.2,)*2, alas=ALAS(abre=.25*c + .15*g, alza=25*c - 10*g), barba=c, patas=dict(D=pata(z=-.02*c + .08*g), I=pata(z=-.06*c + .02*g)), rabadilla=(15*g, .3), llama=llama_viva(t),
               fx=estrella(t, T_PIC_GOLPE, (0, .62, .78), 0, .4))

T_ALE = 1.5; T_ALE_GOLPE = .75
def p_aletazo(t):
    """Aletazo: abre las alas enteras hacia atrás, carga, y las cierra de golpe hacia adelante: una ráfaga violeta empuja lo que tenga enfrente."""
    c = pulso(t, .1, .55, .62, .70); g = pulso(t, .62, T_ALE_GOLPE, .9, 1.3); w = math.sin(t*40)*c*.3
    fx = {}
    for i in range(3):
        u = (t - T_ALE_GOLPE - .05*i)/.5
        if 0 <= u <= 1: fx[f'FxRafaga{i}'] = dict(p=(0, .50 + .04*i, .25 + 1.0*u), g=(0, 0, 0), s=np.array([.6 + .9*u, 1 + .3*i, .6 + .9*u])*math.sin(math.pi*min(1, u*1.2)))
    return con(respira=.8, giro=(-14*c + 10*g, 0, 0), cuerpo=(0, .02*c, -.03*c + .06*g), cuello=(-18*c + 8*g, 0, 0), cabeza=(-8*c + 4*g, 0, 0), pico=20*c, barba=c, ceja=(25, 25),
               alas=ALAS(abre=c + g, alza=40*c + 10*g + 10*w, adelante=-45*c + 70*g, aleteo=-25*c + 40*g, gira=-20*c + 25*g), viento=.8*g, rabadilla=(20*c, c), fx=fx, llama=llama_viva(t, 1 - .7*g),
               sombrero=(-8*g, 0, 0, .02*c))

T_CAR2 = 1.9; T_CAR2_SUELTA = .95
def p_cartas(t):
    """Lanza tres cartas de mal agüero: abre el ala, las saca en abanico y las tira de un latigazo; vuelan girando con un brillo rojo."""
    c = pulso(t, .15, .7, .85, 1.0); g = pulso(t, .85, T_CAR2_SUELTA, 1.1, 1.5)
    fx = {}
    for i in range(3):
        a = (i - 1)*.35
        if t < T_CAR2_SUELTA: p = V(.34 + .02*i, .52 + .05*(i - 1), -.05 + .04*i); s_ = sube(t, .3 + .1*i, .5 + .1*i); gr = (0, 90, (i - 1)*25)
        else:
            u = (t - T_CAR2_SUELTA)/.7; p = V(.34 + math.sin(a)*1.8*u - .3*u, .52 + .05*(i - 1) + .10*math.sin(math.pi*u), -.05 + 1.9*u*math.cos(a)); s_ = 1 - sube(u, .85, 1); gr = (0, 90 + 900*u, (i - 1)*25)
        fx[f'FxCarta{2 + i}'] = carta(p, gr, s_)
    return con(respira=.7, giro=(4*c, -25*c + 35*g, 0), cuello=(0, 20*c - 25*g, 0), cabeza=(0, 15*c - 20*g, 0), pico=14*c + 10*g, ceja=(22, 22), parp=(.2,)*2,
               alas=ALAS2(ala(abre=.9*c + .4*g, alza=30*c, adelante=-30*c + 90*g, aleteo=-20*c + 30*g), ala(abre=.1*c, alza=6*c)), fx=fx, llama=llama_viva(t), barba=.5*g,
               patas=dict(D=pata(z=-.03*c + .03*g), I=pata(z=.03*c - .02*g)))

T_MAL2 = 3.0; T_MAL2_CAE = 2.15
def p_maleficio(t):
    """Maleficio: alza las alas, seis cartas le giran por encima de la cabeza, aparece un sello rojo en el suelo frente a él... y las cartas caen en picada dentro del sello."""
    c = pulso(t, .1, .5, 2.0, 2.4); bra = pulso(t, .4, .7, 2.0, 2.2); w = math.sin(t*3)
    fx = {}
    for i in range(6):
        a = TAU*i/6 + t*4; s_ = sube(t, .3 + .08*i, .5 + .08*i)
        if t < 1.9: p = V(math.sin(a)*.32, 1.30 + .04*math.sin(a*2), math.cos(a)*.32)
        else:
            u = sube(t, 1.9 + .04*i, T_MAL2_CAE); a0 = TAU*i/6 + 1.9*4; p0 = V(math.sin(a0)*.32, 1.30, math.cos(a0)*.32); p1 = V(math.sin(a0)*.18, .02, 1.1 + math.cos(a0)*.18); p = np.asarray(cerca(p0, p1, u**1.6), float)
            s_ = 1 - sube(t, T_MAL2_CAE, T_MAL2_CAE + .08)
        fx[f'FxCarta{i}'] = carta(p, (90*(t >= 1.9), math.degrees(a), 0), s_)
    se = pulso(t, .8, 1.2, 2.6, 2.9); fx['FxSello'] = dict(p=(0, .01, 1.1), g=(0, t*40, 0), s=se*(1 + .15*campana(t, T_MAL2_CAE, .15)))
    fx.update(humo(t, T_MAL2_CAE, V(0, .02, 1.1), 4, .7, .25, .25)); fx.update(estrella(t, T_MAL2_CAE, (0, .45, 1.1), 1, .5, .2))
    return con(respira=.8, giro=(-12*c, 0, 0), cuello=(-25*c + 30*pulso(t, 1.9, 2.0, 2.3, 2.5), 0, 0), cabeza=(-15*c + 20*pulso(t, 1.9, 2.0, 2.3, 2.5), 0, 4*w*c), pico=20*c, barba=c, ceja=(30*c, 30*c), parp=(.25*c,)*2,
               alas=ALAS(abre=bra, alza=50*bra + 6*w*bra, adelante=10*bra, aleteo=-15*bra), fx=fx, llama=llama_viva(t, 1 + .8*c), sombrero=(0, 0, 0, .02*c), viento=.4*c)

T_PCD = 2.2; T_PCD_GOLPE = 1.32
def p_picada(t):
    """Picada: salta aleteando hasta arriba, se da vuelta en el aire y baja en picada con el pico por delante; clava, rebota y se acomoda."""
    sal = sube(t, .2, .75); baja = sube(t, 1.05, T_PCD_GOLPE); fin = sube(t, 1.5, 2.0); w = math.sin(TAU*t*4)
    y = .80*sal - .80*baja; z = .55*baja; aire = pulso(t, .2, .3, 1.25, T_PCD_GOLPE)
    pitch = k1(t, (0, 0), (.2, -10), (.75, 20), (1.05, 70), (T_PCD_GOLPE, 75), (1.5, 20), (2.0, 0))
    fx = plumas(t, T_PCD_GOLPE, V(0, .05, .95), 6, .8, .5); fx.update(estrella(t, T_PCD_GOLPE, (0, .3, .95), 2, .5))
    return con(respira=.8, raiz=(0, max(0.0, y), z*(1 - fin*0)), giro=(pitch, 0, 0), cuello=(-20*aire + 20*baja, 0, 0), cabeza=(-10*aire + 10*baja, 0, 0), pico=10*aire,
               patas=dict(D=pata(suelto=aire, dedos=aire, z=z*fin*0), I=pata(suelto=aire, dedos=aire)), alas=ALAS(abre=aire*(1 - .6*baja), alza=45*w*aire*(1 - baja) - 20*baja, aleteo=-25*w*aire),
               viento=.9*aire, ceja=(28, 28), barba=baja, fx=fx, llama=llama_viva(t, .8), aplasta=1 - .08*pulso(t, T_PCD_GOLPE, 1.36, 1.45, 1.6))

T_GRI = 1.7; T_GRI_GOLPE = .62
def p_graznido(t):
    """Graznido maldito: toma aire, se estira, abre el pico enorme y suelta un ¡CRAAA! que sale en aros rojos y aturde."""
    c = pulso(t, .05, .45, .55, .6); g = pulso(t, .55, T_GRI_GOLPE, 1.1, 1.5); w = math.sin(t*60)*g
    fx = {}
    for i in range(3):
        u = (t - T_GRI_GOLPE - .12*i)/.6
        if 0 <= u <= 1: fx[f'FxGrito{i}'] = dict(p=(0, .70, .55 + 1.1*u), s=(.5 + 1.6*u)*math.sin(math.pi*min(1, u*1.1)))
    return con(respira=.3 + .7*c, giro=(-12*c + 14*g, 0, 0), cuello=(-25*c + 25*g, 0, 0), cabeza=(-15*c - 5*g + 2*w, 0, 0), pico=10*c + 45*g, barba=.4*c + g, ceja=(30, 30), parp=(-.2*g,)*2,
               alas=ALAS(abre=.35*g, alza=30*g + 5*w), aplasta=1 + .04*c - .04*g, sombrero=(-10*g, 0, 0, .05*g), fx=fx, llama=llama_viva(t, 1 + g), viento=.6*g, rabadilla=(16*g, g))

T_GOL = .85
def p_golpe(t):
    """Le pegan: se encoge, cierra los ojos, se le vuelan dos plumas y vuelve a ponerse en guardia."""
    g = pulso(t, 0, .06, .25, .7)
    return con(respira=.6, giro=(-14*g, 0, 8*g), cuerpo=(0, 0, -.05*g), cuello=(-15*g, 0, 0), cabeza=(-10*g, -10*g, 14*g), parp=(.9*g,)*2, pico=12*g, barba=g, ceja=(-10*g, -10*g),
               alas=ALAS(abre=.25*g, alza=20*g), fx=plumas(t, .02, V(0, .5, .1), 3, .6, .4), sombrero=(0, 0, 10*g, .02*g), llama=llama_viva(t))

T_FUE = 2.1
def p_golpe_fuerte(t):
    """Le pegan fuerte: sale para atrás dando tumbos, el sombrero salta y le cae encima tapándole los ojos; se lo acomoda con el ala."""
    g = pulso(t, 0, .1, .4, .8); tumb = pulso(t, .1, .3, .6, .9); som = k1(t, (0, 0), (.1, .25, 'd'), (.55, 0, 'a'), (.62, -.04, 'd'), (1.3, -.04), (1.7, 0)); tapa_ = pulso(t, .58, .65, 1.4, 1.7)
    return con(respira=.8, raiz=(0, .08*math.sin(math.pi*min(1, t/.5)), -.20*sube(t, 0, .6)), giro=(-25*g + 10*tumb, 0, 15*tumb), cuello=(-25*g, 0, 0), cabeza=(-15*g, 0, 12*tumb), parp=(.9*g + tapa_,)*2, pico=18*g,
               alas=ALAS2(ala(abre=.5*g + .5*pulso(t, 1.2, 1.35, 1.55, 1.75), alza=40*g + 60*pulso(t, 1.2, 1.35, 1.55, 1.75), adelante=60*pulso(t, 1.2, 1.35, 1.55, 1.75)), ala(abre=.5*g, alza=40*g)),
               patas=dict(D=pata(suelto=.6*pulso(t, 0, .1, .4, .55)), I=pata(suelto=.6*pulso(t, 0, .1, .4, .55))), sombrero=(-30*tapa_, 0, 20*pulso(t, .1, .2, .5, .6), som), barba=g,
               fx=plumas(t, .02, V(0, .55, .05), 5, .8, .55), llama=llama_viva(t, 1 - .6*g))

T_ATU = 2.4
def p_aturdido(t):
    """Aturdido: tambalea en círculos con los ojos cerrados y la lengua afuera, y la polilla le da vueltas a la cabeza."""
    a = TAU*t/T_ATU; hc = V(0, .95, .10)
    fx = {f'FxEstrella{i}': dict(p=tuple(hc + V(.20*math.sin(a*2 + TAU*i/3), .05*math.sin(a*4 + i), .20*math.cos(a*2 + TAU*i/3))), g=(0, 0, math.degrees(a*3)), s=.55) for i in range(2)}
    return con(respira=.5, giro=(4 + 6*math.sin(a), 0, 10*math.cos(a)), cuello=(10*math.sin(a + .6), 0, 12*math.cos(a + .6)), cabeza=(10 + 8*math.sin(a + 1), 0, 18*math.cos(a + 1)), parp=(.95, .7), pico=14,
               alas=ALAS(abre=.15, alza=10 + 6*math.sin(a*2)), ceja=(-15, -15), fx=fx, polilla=vuela(hc + V(.26*math.sin(-a*2 + 1), .10, .26*math.cos(-a*2 + 1)), (0, math.degrees(-a*2 + 1) - 90, 0)),
               llama=llama_viva(t, .6), sombrero=(0, 0, 10*math.cos(a), 0))

T_FES = 3.0
def p_festeja(t):
    """Ganó: se ríe a carcajadas de cuervo, salta con las alas arriba y hace una reverencia sacándose el sombrero."""
    u = (t % .5)/.5; sal = max(0.0, math.sin(math.pi*u))*(t < 1.5); rie = (t < 1.8)*abs(math.sin(t*15)); rev = pulso(t, 1.9, 2.2, 2.6, 2.95)
    return con(respira=.8, raiz=(0, .10*sal, 0), giro=(-10*(t < 1.8) + 40*rev, 0, 0), cuello=(-15*(t < 1.8) + 15*rev, 0, 0), cabeza=(-10*rie + 10*rev, 0, 0), pico=22*rie, barba=.6*rie,
               parp=(.6*(t < 1.8),)*2, ceja=(-10, -10), alas=ALAS2(ala(abre=.8*(t < 1.8) + .3*rev, alza=60*(t < 1.8) + 20*sal, aleteo=-20*sal, adelante=80*rev), ala(abre=.8*(t < 1.8) + .3*rev, alza=60*(t < 1.8) + 20*sal - 30*rev, aleteo=-20*sal)),
               patas=dict(D=pata(y=.10*sal - .10*sal, suelto=.3*sal), I=pata(suelto=.3*sal)), sombrero=(0, 0, -40*rev, .12*rev), llama=llama_viva(t, 1.2), rabadilla=(10*sal, .5))

T_MUE = 3.4
def p_muerte(t):
    """Muere: un último graznido, se tambalea, cae de espaldas con las patas para arriba; estallan plumas, el sombrero rueda, la vela se apaga y la polilla se va volando."""
    gr = pulso(t, .05, .2, .5, .7); cae = sube(t, .8, 1.5)**1.6; reb = campana(t, 1.6, .12)
    hat = None
    if t > .9:
        u = sube(t, .9, 2.4); hat = (tuple(V(.15 + .35*u, max(.07, 1.05 - 1.6*u + 1.2*u*u*0) if u < .55 else .07 + .02*campana(u, .7, .1), -.10 - .25*u)), (90*sube(t, 1.3, 1.7), 200*u, -90*sube(t, 1.0, 1.6)))
    pol = None if t < 1.2 else vuela(tuple(REF['polilla'] + V(-.6*sube(t, 1.2, 3.4), .8*sube(t, 1.2, 3.4) + .1*math.sin(t*6), -.3*sube(t, 1.2, 3.4))), (0, -90, 0))
    fx = plumas(t, 1.5, V(0, .25, -.30), 8, 1.2, .7); fx.update(humo(t, 1.3, V(.45, .12, -.3), 3, 1.2, .3, .06))
    return con(respira=.2 + .4*gr, raiz=(0, .04*reb, -.10*cae), giro=(-15*gr - 95*cae, 0, 10*cae), cuerpo=(0, -.10*cae, 0), cuello=(-25*gr + 30*cae, 0, 0), cabeza=(-15*gr + 20*cae, 35*cae, 0), pico=30*gr + 20*cae,
               parp=(cae, cae), ceja=(-10, -10), barba=gr, alas=ALAS(abre=.5*cae, alza=-10*cae + 20*reb, aleteo=10*cae), patas=dict(D=pata(suelto=cae, dedos=1), I=pata(suelto=cae, dedos=1)),
               sombrero_mundo=hat, llama=1 - sube(t, 1.2, 1.4), polilla=pol, fx=fx)

T_DER = 2.4
def p_derrotado(t):
    """Derrotado: patas arriba, una pata le tiembla de vez en cuando y los ojos son dos X."""
    q = p_muerte(T_MUE); q = dict(q); q['fx'] = {}; q['polilla'] = vuela(tuple(REF['polilla'] + V(-.6, .8, -.3)), (0, -90, 0)) if False else q['polilla']
    tiembla = pulso(t, .8, .9, 1.2, 1.3)*math.sin(t*50)
    q['patas'] = dict(D=pata(suelto=1, dedos=1 - .5*tiembla), I=pata(suelto=1, dedos=1)); q['pico'] = 20 + 4*math.sin(TAU*t/T_DER)
    return q

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Acicala', T_ACI, p_acicala), ('Sacude', T_SAC, p_sacude), ('Carta', T_CAR, p_carta), ('Carta_mala', T_MAL, p_carta_mala), ('Grazna', T_GRA, p_grazna),
         ('Ladea', T_LAD, p_ladea), ('Polilla', T_POL, p_polilla), ('Vela', T_VEL, p_vela), ('Duerme_loop', T_DOR, p_duerme), ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr),
         ('Vuelo_loop', T_VUE, p_vuelo), ('Te_vio', T_VIO, p_te_vio), ('Picotazo', T_PIC, p_picotazo), ('Aletazo', T_ALE, p_aletazo), ('Cartas', T_CAR2, p_cartas), ('Maleficio', T_MAL2, p_maleficio),
         ('Picada', T_PCD, p_picada), ('Graznido', T_GRI, p_graznido), ('Golpe', T_GOL, p_golpe), ('Golpe_fuerte', T_FUE, p_golpe_fuerte), ('Aturdido_loop', T_ATU, p_aturdido),
         ('Festeja', T_FES, p_festeja), ('Muerte', T_MUE, p_muerte), ('Derrotado_loop', T_DER, p_derrotado)]

def animar(m, solo=None, lista=None):
    esq = Cuervo(m); W, pos = esq.mundo({})
    REF['polilla'] = m.piezas['Polilla']['pivote'].copy(); REF['pico'] = m.cabeza_c + V(0, -.086, .372); REF['morral'] = m.piezas['Morral']['pivote'] + V(-.015, -.045, .005)
    REF['llama'] = m.piezas['Llama']['pivote'].copy()
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, n, T, f)
