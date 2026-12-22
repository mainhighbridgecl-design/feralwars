"""Animaciones del León del Alba: esqueleto con patas que pisan de verdad (cinemática inversa) y clips.

Cada clip es una función pose(t) que devuelve qué hace el cuerpo (medidas del mundo, grados) y resolver() la convierte en
los giros de cada pieza. Las zarpas se plantan donde uno dice; el cuerpo sube, baja y se inclina sin que patinen.

    cuerpo=(x, y, z)  giro=(cabeceo, lados, ladeo)   lomo entero (cabeceo positivo = hacia abajo)
    grupa, cuello, cabeza = (cabeceo, lados, ladeo)  boca = grados que abre
    patas = {'FD': pata(...), 'FI', 'TD', 'TI'}      F delantera, T trasera; D es +x
    cola = (sube, lados, onda, fase)                 melena = (amplitud, fase, abre, atraso)   rayos = (abre, sube, escala)
Los clips no traen desplazamiento: al león lo mueve el juego.
"""
import math
import numpy as np
from prismas import *

TAU = 2*math.pi
def seno(t, T=1.0, f=0.0): return math.sin(TAU*(t/T + f))

def pata(x=0.0, y=0.0, z=0.0, talon=0.0, giro_=0.0, cana=0.0, dedos=None, inclina=0.0):
    """x, y, z: cuánto se corre la zarpa; talon: grados que levanta el talón con los dedos en el suelo; cana: giro extra de la
    caña trasera; inclina: giro libre de la zarpa en el aire (positivo = dedos abajo)."""
    return dict(x=x, y=y, z=z, talon=talon, giro=giro_, cana=cana, dedos=dedos, inclina=inclina)

POSTURA = dict(FD=pata(.02, 0, .13), FI=pata(-.02, 0, -.10), TD=pata(.03, 0, -.17, 8), TI=pata(-.03, 0, .10))
BASE = dict(cuerpo=(0, -.045, 0), giro=(0, 0, 0), grupa=(0, 0, 0), cuello=(-5, 0, 0), cabeza=(4, 0, 0), boca=0.0, patas=POSTURA, cola=(0, 0, 6, 0), melena=(1.6, 0, 0, (0, 0, 0)),
            rayos=(0, 0, 1.0, 0), aplasta=0.0, orejas=(0, 0), parpado=0.0, motas=1.0, fx={})

def con(**k):
    p = dict(BASE); p.update(k); return p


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
        P, o = s.P, {}; W = {}                         # W: giro en el mundo de cada pieza; pos: dónde queda su pivote
        pos = {}
        def poner(n, R, dt=None):
            o[n] = dict(r=R);
            if dt is not None: o[n]['t'] = np.asarray(dt, float)
            pa = s.padre[n]; Rp = W.get(pa, np.eye(3)); pp = pos.get(pa, P[pa] if pa else np.zeros(3)); W[n] = Rp @ R
            pos[n] = pp + Rp @ (P[n] - (P[pa] if pa else 0) + (np.asarray(dt, float) if dt is not None else 0))
        W['Leon_del_Alba'] = np.eye(3); pos['Leon_del_Alba'] = np.zeros(3)
        if 'raiz' in p: poner('Leon_del_Alba', giro(*p['raiz'][1]), p['raiz'][0])
        poner('Lomo', giro(*p['giro']), p['cuerpo']); poner('Grupa', giro(*p['grupa'])); poner('Cuello', giro(*p['cuello'])); poner('Cabeza', giro(*p['cabeza'])); poner('Mandibula', giro(x=p['boca']))
        # ---- patas
        R0 = W['Leon_del_Alba']; r0 = pos['Leon_del_Alba']
        for l, sg in (('D', 1), ('I', -1)):
            for tipo in 'FT':
                q = p['patas'][tipo + l]; X = np.array([1.0, 0, 0]); ta = math.radians(q['talon'])
                ex = q.get('libre'); lat = W['Lomo' if tipo == 'F' else 'Grupa'] @ X
                if tipo == 'F': nn = ('MusloFrente' + l, 'TibiaFrente' + l, 'PieFrente' + l, 'Garra' + l); largo = .30
                else: nn = ('MusloTrasera' + l, 'TibiaTrasera' + l, 'CanaTrasera' + l, 'PieTrasera' + l, 'GarraTrasera' + l); largo = .27
                pie = nn[-2]; w0 = P[pie]; tgt = R0 @ (w0 + np.array([q['x'], q['y'] + math.sin(ta)*largo, q['z'] + (1 - math.cos(ta))*largo])) + r0
                Rz = R0 @ giro(x=q['talon'] + q['inclina'], y=q['giro']); raiz = 'Lomo' if tipo == 'F' else 'Grupa'
                S = pos[raiz] + W[raiz] @ (P[nn[0]] - P[raiz])
                if tipo == 'F':
                    a, b = P[nn[1]] - P[nn[0]], P[nn[2]] - P[nn[1]]
                    E, F = s._dos(S, tgt, np.linalg.norm(a), np.linalg.norm(b), W[raiz] @ np.array([0, 0.0, -1.0]))
                    RA = s._marco(E - S, lat) @ s._marco(a, X).T; RB = s._marco(F - E, lat) @ s._marco(b, X).T
                    poner(nn[0], W[raiz].T @ RA); poner(nn[1], RA.T @ RB); poner(nn[2], RB.T @ Rz)
                else:
                    a, b, c = P[nn[1]] - P[nn[0]], P[nn[2]] - P[nn[1]], P[nn[3]] - P[nn[2]]
                    RC = R0 @ giro(x=q['cana'] + q['talon']*.55); K = tgt - RC @ c
                    E, F = s._dos(S, K, np.linalg.norm(a), np.linalg.norm(b), W[raiz] @ np.array([0, 0.15, 1.0]))
                    RA = s._marco(E - S, lat) @ s._marco(a, X).T; RB = s._marco(F - E, lat) @ s._marco(b, X).T
                    if np.linalg.norm(F - K) > 1e-3: RC = s._marco(uni(tgt - F), lat) @ s._marco(c, X).T      # no alcanza: la caña apunta a la zarpa
                    poner(nn[0], W[raiz].T @ RA); poner(nn[1], RA.T @ RB); poner(nn[2], RB.T @ RC); poner(nn[3], RC.T @ Rz)
                d = q['dedos'] if q['dedos'] is not None else -q['talon']*.95
                o[nn[-1]] = dict(r=giro(x=d))
        # ---- cola: base y onda que corre hacia la punta
        up, la, on, fa = p['cola']
        for i in range(8):
            k = i/7; o[f'Cola{i}'] = dict(r=giro(x=up*(.35 if i else 1) + on*.45*math.sin(TAU*(fa*2 - k*.7)) - (2 if i > 4 else 0), y=la*(.5 if i else 1) + on*(.5 + k)*math.sin(TAU*(fa - k*.62))))
        o['Mecha'] = dict(r=giro(x=on*.9*math.sin(TAU*(fa*2 - .85)), y=on*1.6*math.sin(TAU*(fa - .74))), s=1 + .05*math.sin(TAU*(fa*3)))
        # ---- melena: viento por anillos, se abre al rugir y se atrasa al girar la cabeza
        am, fm, ab, atr = p['melena']; ax, ay, az = atr
        for n in s.mel:
            r, sc = int(n[6]), n[7]; w = am*math.sin(TAU*(fm - r*.11 + (.13 if sc in 'DI' else 0))); w2 = am*.7*math.sin(TAU*(fm - r*.11 + .3)); q = .5 + .18*r; lag = (.35 + .16*r) if r >= 2 else .22
            if sc == 'S': g = (w*q + ab*.9, w2*.4, 0)
            elif sc == 'B': g = (-w*q*.8 - ab*.6, w2*.4, 0)
            else: sg = 1 if sc == 'D' else -1; g = (w2*.3, -sg*ab*.9 + sg*w*.5, sg*w*q)
            e = np.ones(3)*(1 + ab*.0045); ap = p['aplasta']
            if ap: e = e*np.array([1 - ap*(.62 if sc == 'I' else .30), 1, 1])
            o[n] = dict(r=giro(g[0] - ax*lag, g[1] - ay*lag, g[2] - az*lag), s=e)
        o['Pechera'] = dict(r=giro(x=am*.5*math.sin(TAU*(fm - .6)) - ab*.35))
        # ---- sol: rayos que flotan, orejas, párpados, corazón
        ra, rs, re = p['rayos'][:3]; inc = p['rayos'][3] if len(p['rayos']) > 3 else 0
        o['Rayos'] = dict(r=giro(x=ra*7 - inc + .8*seno(t, T)), t=(0, .02*seno(t, T, .1) + rs, 0), s=max(.002, re))
        for i, n in enumerate(sorted(s.rayos, key=lambda n: int(n[4:]))):
            o[n] = dict(t=s.dir_rayo[n]*(.022*math.sin(TAU*(t/T + i*.21)) + ra*(.30 if i % 2 == 0 else .16)), s=np.array([1, 1, 1])*(1 + ra*.28))
        o['SolPecho'] = dict(s=1 + .025*seno(t, T, .2) + ra*.16)
        o['OrejaD'] = dict(r=giro(y=p['orejas'][0], x=-abs(p['orejas'][0])*.3)); o['OrejaI'] = dict(r=giro(y=-p['orejas'][1], x=-abs(p['orejas'][1])*.3))
        e = min(1, p['parpado'])
        for l in 'DI': o['Parpado' + l] = dict(r=s.m.parpados[l], s=.002 if e < .04 else (1, e, 1))
        # ---- motas de luz que suben alrededor (vueltas enteras: calzan en el bucle)
        for i, n in enumerate(s.motas):
            u = (t/T + i*.618) % 1.0; a = TAU*(i*.382) + u*1.2; f = p['motas']*math.sin(math.pi*u)
            o[n] = dict(t=(.16*math.cos(a), 1.15*u, .16*math.sin(a)), r=giro(y=u*220, x=u*90), s=max(.002, f))
        for n in s.fx: o[n] = dict(s=.002)
        for n, v in p['fx'].items(): o[n] = v
        return o


# ------------------------------------------------------------------------------ ciclos de pasos
def paso(u, A, alto, apoyo, trasera=False, talon=26):
    """Zarpa en el ciclo: u de 0 a 1 (0 = toca el suelo adelante). A: medio paso."""
    u %= 1.0
    if u < apoyo:
        k = u/apoyo; tl = talon*suave((k - .62)/.38); return pata(0, 0, A*(1 - 2*k), tl)
    k = (u - apoyo)/(1 - apoyo); z = -A + 2*A*(k - .13*math.sin(TAU*k)*(1 - k)); y = alto*math.sin(math.pi*k**.82)
    inc = curva([(0, talon), (.28, 58 if not trasera else 48), (.62, 24), (.86, -12), (1, 0)], k)
    si = math.sin(math.radians(max(0, inc))); L = .27 if trasera else .30
    return pata(0, y + L*si, z + L*(1 - math.cos(math.radians(max(0, inc)))), 0, cana=(18*math.sin(math.pi*k) if trasera else 0), inclina=inc, dedos=curva([(0, -talon*.9), (.25, 10), (.7, 6), (1, 0)], k))

def sumar(b, **k):
    q = dict(b)
    for a, v in k.items(): q[a] = q[a] + v
    return q

def mezclar(a, b, f):
    """Postura entre dos poses (para entrar y salir de una acción)."""
    if isinstance(a, dict): return {k: mezclar(a[k], b[k], f) if k in b and a[k] is not None and b[k] is not None else (a[k] if f < .5 else b.get(k, a[k])) for k in a}
    if isinstance(a, (tuple, list)): return tuple(mezclar(x, y, f) for x, y in zip(a, b))
    return a*(1 - f) + b*f if isinstance(a, (int, float)) else (a if f < .5 else b)


# ------------------------------------------------------------------------------ clips
T_IDLE = 4.0
def p_idle(t):
    r = seno(t, T_IDLE/2); parp = max(0, 1 - abs(t - 1.62)/.075) + max(0, 1 - abs(t - 3.30)/.07)
    return con(cuerpo=(.012*seno(t, T_IDLE), -.045 + .013*r, .008*seno(t, T_IDLE, .2)), giro=(-.5*r, .5*seno(t, T_IDLE), .7*seno(t, T_IDLE)), grupa=(.8*r, -.8*seno(t, T_IDLE), -.5*seno(t, T_IDLE)),
               cuello=(-6 - 1.4*seno(t, T_IDLE/2, -.1), 3.0*seno(t, T_IDLE, .05), 0), cabeza=(5 + 1.2*seno(t, T_IDLE/2, -.2), 4.0*seno(t, T_IDLE, -.02), 1.5*seno(t, T_IDLE, .3)), boca=2.5 + 2.0*max(0, seno(t, T_IDLE/2, .1)),
               cola=(2, 0, 9, t/T_IDLE), melena=(2.4, t/T_IDLE*2, 1.2*r, (0, 2.0*seno(t, T_IDLE, -.12), 0)), orejas=(18*max(0, 1 - abs(t - 2.35)/.14), 18*max(0, 1 - abs(t - .85)/.14)), parpado=min(1, parp))

T_VIG = 5.0
def p_vigilar(t):
    g = curva([(0, 0), (.7, 26), (1.7, 28), (2.6, -24), (3.7, -27), (4.5, -4), (5.0, 0)], t); gl = curva([(0, 0), (.85, 26), (1.8, 28), (2.8, -24), (3.85, -27), (4.65, -4), (5.0, 0)], t)
    h = curva([(0, 0), (.7, 1), (4.2, 1), (5, 0)], t); r = seno(t, T_VIG/2)
    return con(cuerpo=(0, -.045 + .02*h + .012*r, .02*h), giro=(-2.5*h - .4*r, g*.10, 0), grupa=(1.5*h, -g*.08, 0), cuello=(-6 - 9*h, g*.55, 0), cabeza=(5 + 5*h, g*.62, g*.10), boca=3,
               cola=(8*h, 0, 10, t/T_VIG*2), melena=(2.2, t/T_VIG*2, 2*h, (0, (g - gl)*1.6 + g*.10, 0)), orejas=(14*h + 10*max(0, 1 - abs(t - 1.3)/.12), 14*h + 10*max(0, 1 - abs(t - 3.2)/.12)), parpado=max(0, 1 - abs(t - 2.12)/.08))

T_SAC = 1.9
def p_sacudir(t):
    e = suave(t/.25)*(1 - suave((t - 1.15)/.5)); s_ = math.sin(TAU*3.4*t)*e; s2 = math.sin(TAU*3.4*(t - .055))*e; ba = curva([(0, 0), (.25, 1), (1.2, 1), (1.9, 0)], t)
    return con(cuerpo=(0, -.045 - .05*ba, .02*ba), giro=(4*ba, 0, 3.5*s_), grupa=(-3*ba, 0, -2.5*s2), cuello=(-6 + 16*ba, 9*s_, 8*s_), cabeza=(5 + 6*ba, 15*s_, 20*s_), boca=2 + 6*ba, parpado=ba*.9,
               cola=(3, 0, 9 + 6*e, t*1.1/T_SAC), melena=(3 + 3*e, t*2.2/T_SAC, 7*e, (0, 13*s2, 17*s2)), orejas=(22*s_, -22*s_), rayos=(.10*e, 0, 1))

T_CAM = 1.24
FASE_CAM = dict(TI=0.0, FI=.25, TD=.5, FD=.75)
def p_caminar(t):
    u = t/T_CAM; q = {k: paso(u - f, .34 if k[0] == 'F' else .33, .13 if k[0] == 'F' else .11, .64, k[0] == 'T') for k, f in FASE_CAM.items()}
    for k in q: q[k] = sumar(q[k], x=(-.05 if k[1] == 'D' else .05))
    s1, s2 = seno(u), seno(u*2, 1.0, .05)
    return con(patas=q, cuerpo=(.020*s1, -.085 + .014*s2, 0), giro=(1.0*s2, 2.0*seno(u, 1, .1), 2.2*seno(u, 1, .12)), grupa=(-1.2*s2, -4.0*seno(u, 1, .1), -3.0*s1), cuello=(5 + 2.0*seno(u*2, 1, .30), -1.5*s1, 0),
               cabeza=(-4 - 2.2*seno(u*2, 1, .42), -1.5*seno(u, 1, .1), 0), boca=4, cola=(-2, 0, 11, u), melena=(3.4, u*2, 0, (2.5*seno(u*2, 1, .3), 2.5*seno(u, 1, -.08), 2.5*seno(u, 1, .05))), rayos=(.02, 0, 1))

T_COR = .62
FASE_COR = dict(TI=0.0, TD=.08, FI=.47, FD=.57)
def p_correr(t):
    u = t/T_COR; q = {}
    for k, f in FASE_COR.items():
        z0 = .16 if k[0] == 'F' else .10
        b = paso(u - f, .74 if k[0] == 'F' else .76, .46 if k[0] == 'F' else .36, .27, k[0] == 'T', 40); q[k] = sumar(b, z=z0, x=(-.10 if k[1] == 'D' else .10))
    fl = math.cos(TAU*(u - .02)); ca = math.sin(TAU*(u + .04))          # fl +1: recogido; ca: cabeceo
    y = .075*math.cos(TAU*(2*u - .82)) + .045*math.cos(TAU*(u - .34))
    return con(patas=q, cuerpo=(0, -.12 + y, .05*fl), giro=(6.5*ca + 1, 0, 0), grupa=(19*fl + 1, 0, 0), cuello=(20 - 7*ca - 6*fl, 0, 0), cabeza=(-17 + 3*fl, 0, 0), boca=11 + 5*fl,
               cola=(8 + 8*math.sin(TAU*(u - .25)), 0, 8, u), melena=(7.0, u*2, -7 + 5*math.sin(TAU*(u + .2)), (6*math.sin(TAU*(u - .08)), 0, 0)), rayos=(.04 + .04*fl, -.16, .96, 24 + 3*ca), orejas=(26, 26))

def p_acechar(t):
    T = 2.0; u = t/T; q = {k: paso(u - f, .26, .10, .70, k[0] == 'T', 18) for k, f in FASE_CAM.items()}
    s1, s2 = seno(u), seno(u*2, 1.0, .05)
    return con(patas=q, cuerpo=(.015*s1, -.34 + .010*s2, .04), giro=(2.5, 1.5*seno(u, 1, .1), 1.8*seno(u, 1, .12)), grupa=(-1, -3*seno(u, 1, .1), -2.4*s1), cuello=(24 + 1.2*s2, -1*s1, 0), cabeza=(-23 - 1.2*s2, 0, 0), boca=5,
               cola=(-10, 0, 8, u), melena=(1.8, u*2, -3, (1.5*s2, 0, 0)), rayos=(-.05, -.12, .94), orejas=(26, 26))
T_ACE = 2.0

T_ZAR, T_ZAR_GOLPE = .92, .42
def p_zarpazo(t, sg=1):
    """Zarpazo: carga el peso atrás, alza la zarpa con las garras abiertas y barre cruzado. sg = +1 con la D."""
    A, B = ('FD', 'FI') if sg > 0 else ('FI', 'FD'); c = lambda *k: curva(k, t); q = dict(POSTURA)
    q[A] = pata(sg*c((0, .02), (.14, .18), (.30, .52), (.38, .30), (.44, -.30), (.52, -.72), (.66, -.34), (.92, .02)), c((0, 0), (.14, .62), (.30, 1.30), (.38, 1.18), (.44, .92), (.52, .52), (.66, .10), (.80, 0), (.92, 0)),
                c((0, .13 if sg > 0 else -.10), (.14, .22), (.30, .42), (.38, 1.02), (.44, 1.20), (.52, .96), (.66, .42), (.92, .13 if sg > 0 else -.10)), 0, giro_=-sg*c((0, 0), (.30, -24), (.42, 25), (.52, 55), (.80, 5), (.92, 0)),
                inclina=c((0, 0), (.16, 40), (.30, -38), (.42, 12), (.52, 40), (.70, 6), (.92, 0)), dedos=c((0, 0), (.20, -8), (.30, -26), (.42, 10), (.60, 0), (.92, 0)))
    gi = sg*c((0, 0), (.30, 17), (.42, -10), (.52, -20), (.70, -8), (.92, 0)); ade = c((0, 0), (.28, -.13), (.42, .16), (.54, .18), (.92, 0)); g2 = sg*c((0, 0), (.34, 17), (.46, -10), (.58, -20), (.76, -8), (.92, 0))
    b = c((0, 0), (.26, 6), (.42, 24), (.56, 18), (.92, 2)); f = max(0, 1 - abs(t - .43)/.11)
    fx = {}
    if .345 < t < .62: k = (t - .345)/.275; fx['FxTajo' + ('D' if sg > 0 else 'I')] = dict(s=np.array([1, 1, 1])*max(.002, (.35 + .75*sale_(k*1.6))*(1 - max(0, (k - .55)/.45)**2)), r=giro(z=-sg*(-16 + 22*sale_(k*1.4))), t=(0, 0, .16*k))
    return con(patas=q, cuerpo=(-sg*c((0, 0), (.26, .10), (.42, .05), (.92, 0)), -.045 + c((0, 0), (.20, -.03), (.32, .06), (.44, -.07), (.60, -.05), (.92, 0)), ade), giro=(c((0, 0), (.28, -9), (.44, 6), (.60, 3), (.92, 0)), gi, -sg*c((0, 0), (.28, -5), (.44, 6), (.92, 0))),
               grupa=(c((0, 0), (.28, 5), (.44, -4), (.92, 0)), -gi*.7, 0), cuello=(c((0, -6), (.28, -12), (.44, 6), (.92, -6)), -gi*.35, 0), cabeza=(c((0, 5), (.28, 8), (.44, -4), (.92, 5)), -gi*.45, -sg*c((0, 0), (.28, 6), (.44, -8), (.92, 0))), boca=b,
               cola=(4, -gi*.6, 9, t/T_ZAR), melena=(2.4, t/T_ZAR*2, 3*f, (c((0, 0), (.3, -5), (.46, 8), (.7, 2), (.92, 0)), (gi - g2)*1.5, 0)), orejas=(20*f + 10, 20*f + 10), rayos=(.12*f, 0, 1), fx=fx)

def sale_(k): k = min(1, max(0, k)); return 1 - (1 - k)**3

T_SAL, T_SAL_GOLPE = 1.5, .92
def p_salto(t):
    """Salto de caza: se agazapa, vuela estirado con las zarpas adelante y cae encima. El avance lo pone el juego (.46 a .92 s)."""
    c = lambda *k: curva(k, t); ag = c((0, 0), (.30, 1), (.44, 1), (.52, 0)); y = 0.0
    v = (t - .50)/(.92 - .50); en = 0 < v < 1
    if en: y = 4*.95*v*(1 - v)
    f = lambda a, b, cc, d, e_: c((0, a), (.34, b), (.50, cc), (.70, d), (.92, e_), (1.10, e_*.4 + a*.6), (1.5, a))
    alt = y if en else 0; q = {}
    for l, sg in (('D', 1), ('I', -1)):
        z0 = .13 if l == 'D' else -.10; z1 = -.17 if l == 'D' else .10
        q['F' + l] = pata(sg*c((0, .02), (.6, .02), (.8, .10), (.92, .04), (1.5, .02)), alt*1.0 + c((0, 0), (.44, 0), (.54, .34), (.70, .62), (.86, .20), (.92, 0), (1.5, 0)), f(z0, .10, .45, .98, .62), 0, inclina=c((0, 0), (.44, 0), (.56, 35), (.74, -32), (.90, -8), (.96, 0), (1.5, 0)),
                         dedos=c((0, 0), (.55, 0), (.74, -24), (.94, 0), (1.5, 0)))
        q['T' + l] = pata(0, alt*1.0 + c((0, 0), (.50, 0), (.62, .16), (.80, .24), (.98, .10), (1.08, 0), (1.5, 0)), f(z1, .10*sg*-1 + .12, -.42, -.86, -.30) + c((0, 0), (.92, 0), (1.10, .42), (1.5, 0)), c((0, 8 if l == 'D' else 0), (.36, 14), (.50, 52), (.56, 0), (1.08, 0), (1.5, 8 if l == 'D' else 0)),
                         cana=c((0, 0), (.50, 0), (.72, 52), (.98, 18), (1.12, 0), (1.5, 0)), inclina=c((0, 0), (.50, 0), (.70, 62), (.98, 10), (1.10, 0), (1.5, 0)))
    ex = max(0, 1 - abs(t - .70)/.24); imp = max(0, 1 - abs(t - .97)/.10)
    return con(patas=q, cuerpo=(0, -.045 - .40*ag + alt + c((0, 0), (.90, 0), (.99, -.26), (1.18, -.10), (1.5, 0)), c((0, 0), (.36, -.14), (.52, .16), (.92, .20), (1.10, .10), (1.5, 0))), giro=(c((0, 0), (.36, 3), (.52, -17), (.72, -3), (.92, 15), (1.06, 5), (1.5, 0)), 0, 0),
               grupa=(c((0, 0), (.36, 9), (.54, -14), (.74, -10), (.96, 14), (1.14, 5), (1.5, 0)), 0, 0), cuello=(c((0, -6), (.36, 18), (.54, 4), (.74, 8), (.96, 4), (1.5, -6)), 0, 0), cabeza=(c((0, 5), (.36, -20), (.54, 2), (.74, -4), (.96, -6), (1.5, 5)), 0, 0),
               boca=c((0, 2), (.36, 7), (.62, 26), (.88, 34), (1.02, 10), (1.5, 2)), cola=(c((0, 0), (.36, 9), (.50, 26), (.66, 8), (.96, 16), (1.5, 2)), 0, 7, t/T_SAL), melena=(3 + 3*ex, t/T_SAL*2, c((0, 0), (.36, -3), (.7, -8), (.98, 9), (1.2, 2), (1.5, 0)), (c((0, 0), (.5, 6), (.72, 9), (.98, -9), (1.2, 0), (1.5, 0)), 0, 0)),
               orejas=(22, 22), rayos=(.10*ex + .2*imp, -.10*ex, 1))

T_RUG, T_RUG_GOLPE = 3.0, .86
def p_rugido(t):
    """Rugido del alba: toma aire, planta las zarpas y ruge; la melena y el sol se abren y sale la onda de luz."""
    c = lambda *k: curva(k, t); a = c((0, 0), (.55, 1), (.78, .85), (.92, 0)); r = c((0, 0), (.72, 0), (.90, 1), (2.15, 1), (2.65, 0), (3, 0)); v = math.sin(TAU*13*t)*r
    q = dict(FD=pata(.05 + .03*r, 0, .15 + .05*r), FI=pata(-.05 - .03*r, 0, c((0, -.10), (.4, .06), (3, -.10))), TD=pata(.04, 0, -.17, 8), TI=pata(-.04, 0, .10))
    fx = {}
    if .84 < t < 2.45: k = (t - .84)/1.61; fx['FxFulgor'] = dict(s=(.75 + .25*math.sin(TAU*9*t))*math.sin(math.pi*min(1, k*1.0))**.4)
    for i, t0 in enumerate((.88, 1.18, 1.48, 1.78)):
        k = (t - t0)/.62
        if 0 < k < 1: e = (.18 + .95*sale_(k))*(1 - max(0, (k - .72)/.28)**2*.95); fx[f'FxOnda{i}'] = dict(t=uni(V(0, .06, 1))*(.05 + 2.3*k), r=giro(z=(1 if i % 2 else -1)*70*k), s=(e, e, max(.05, e)))
    k = (t - .86)/.85
    if 0 < k < 1: e = .30 + 3.4*sale_(k); fx['FxSuelo'] = dict(s=(e, max(.02, 1.2*(1 - k)), e), r=giro(y=35*sale_(k)))
    return con(patas=q, cuerpo=(.006*v, -.045 + .05*a - .07*r + .004*v, -.09*a + .08*r), giro=(-7*a - 1.5*r + .5*v, 0, 0), grupa=(5*a + 1*r, 0, .4*v), cuello=(-6 - 13*a - 5*r + .8*v, 2*math.sin(TAU*.55*t)*r, 0), cabeza=(5 + 13*a - 15*r + 1.0*v, 3*math.sin(TAU*.55*t + .6)*r, .8*v),
               boca=2 + 4*a + 36*r + 1.4*v, cola=(4*a + 13*r, 0, 7, t/T_RUG*2), melena=(2 + 2.5*r, t/T_RUG*3, -5*a + 13*r + 1.0*v, (0, 0, 0)), rayos=(-.10*a + 1.0*r, .05*r, 1 + .10*r), orejas=(26*r, 26*r), parpado=.55*a + .35*r, fx=fx)

T_MUE = 2.6
def p_muerte(t):
    """Herido, da un paso, se le doblan las manos, cae de costado y el sol se apaga."""
    c = lambda *k: curva(k, t); q = {}
    cae = c((0, 0), (.95, 0), (1.45, 1), (1.62, .95), (1.80, 1), (2.6, 1)); do = c((0, 0), (.30, .15), (.85, 1), (2.6, 1))
    for l, sg in (('D', 1), ('I', -1)):
        q['F' + l] = pata(sg*.03 + (-.34 if l == 'D' else .40)*cae, .05*do, (.13 if l == 'D' else -.10)*(1 - do) + .26*do + .16*cae*(l == 'D'), 0, inclina=5*do + 14*cae)
        q['T' + l] = pata((-.30 if l == 'D' else .34)*cae, 0, (-.17 if l == 'D' else .10) + .10*do - .22*cae, 8 + 10*cae)
    a = c((0, 0), (.95, 0), (1.45, 78), (1.60, 74), (1.80, 80), (2.6, 80)); y = c((0, 0), (.95, 0), (1.15, .13), (1.45, .38), (1.62, .34), (1.80, .36), (2.6, .36))
    ap = c((0, 1), (.9, .9), (1.6, .45), (2.3, 0), (2.6, 0))
    return con(raiz=((1.42*cae, y, 0), (0, 0, a)), aplasta=cae, patas=q, cuerpo=(0, -.045 - .50*do + .20*cae, .02*do), giro=(11*do - 8*cae, c((0, 0), (.25, 8), (.7, -5), (1.5, 0)), 0), grupa=(-9*do + 4*cae, 0, 0), cuello=(c((0, -6), (.20, -20), (.85, 16), (1.5, 6), (2.6, 14)), -9*cae, -4*cae),
               cabeza=(c((0, 5), (.20, -10), (.85, 14), (1.5, 4), (2.6, 10)), c((0, 0), (.25, -14), (.7, 8), (1.5, -6), (2.6, -8)), 0), boca=c((0, 2), (.18, 24), (.6, 10), (1.5, 14), (2.6, 7)), cola=(-6*do, 5.5*cae, 9*(1 - cae) + 1, t/T_MUE*2), melena=(2.5*(1 - cae) + .4, t/T_MUE*2, -5*cae, (c((0, 0), (.25, -9), (.6, 4), (1.5, 0)), 0, 7*cae)),
               rayos=(-.12*(1 - ap), -1.2*(1 - ap), max(.002, ap)), parpado=c((0, 0), (.16, .9), (.4, .2), (1.5, .5), (2.0, 1), (2.6, 1)), orejas=(22, 22), motas=ap)


CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Vigilar_loop', T_VIG, p_vigilar), ('Sacudir_melena', T_SAC, p_sacudir), ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Acechar_loop', T_ACE, p_acechar),
         ('Zarpazo_D', T_ZAR, lambda t: p_zarpazo(t, 1)), ('Zarpazo_I', T_ZAR, lambda t: p_zarpazo(t, -1)), ('Salto_de_caza', T_SAL, p_salto), ('Rugido', T_RUG, p_rugido), ('Muerte', T_MUE, p_muerte)]

def animar(m):
    e = Esqueleto(m)
    for n, T, f in CLIPS: m.clip(n, T, (lambda f_, T_: (lambda t: e.resolver(f_(t), t, T_)))(f, T), fps=60 if n in ('Correr_loop', 'Zarpazo_D', 'Zarpazo_I') else 30)
    return e
