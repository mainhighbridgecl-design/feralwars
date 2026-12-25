"""Lo que hace Lumisán: las 39 animaciones del V9, pasadas al cuerpo nuevo, más lo que les faltaba para que esté vivo.

El movimiento de cada hueso es el mismo (se lee de arte3d/pruebas/lumisan/Lumisan_V9.glb). Encima va lo que antes no existía: parpadea, mira hacia donde
va, cierra los ojos al dormir y al cantar, sonríe con los ojos cuando está contento, bombea aire con la garganta (los ajolotes de verdad lo hacen todo el
tiempo) y las puntas de las branquias, la cola y el colgante llegan tarde, con peso. Los tres gestos de canto y los dos chorritos del ataque básico son nuevos y siguen la regla del V9: solo
cabeza, mandíbula, garganta, ojos y branquias; ni un paso, ni un baile.

Uso: python3 herramientas/lumisan_clips.py [salida.glb [clip,clip]]     (por defecto juego3d/mascotas/lumisan/Lumisan_V10.glb)
"""
import json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import lumisan as L
from lumisan import TAU

V9 = os.path.join(L.RAIZ, 'arte3d/pruebas/lumisan/Lumisan_V9.glb'); FPS = 30

# ------------------------------------------------------------------ leer el V9
def q2m(q): x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
class Viejo:
    def __init__(s, ruta=V9):
        b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.j['nodes']
        s.nom = [q['name'] for q in N]; s.pa = {c: i for i, q in enumerate(N) for c in q.get('children', [])}; s.ix = {q: i for i, q in enumerate(s.nom)}; s.huesos = [q for q in s.nom if q in L.H]
        s.rest = {q: s.mundo(q, {}) for q in s.huesos}; s.clips = {}
        for a in s.j['animations']:
            c = {}; T = 0
            for ch in a['channels']:
                sa = a['samplers'][ch['sampler']]; t = s.dato(sa['input'])[:, 0].astype(float); c[(s.nom[ch['target']['node']], ch['target']['path'])] = (t, s.dato(sa['output']).astype(float)); T = max(T, t[-1])
            s.clips[a['name']] = (T, c)
    def dato(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(s.b, t, a['count']*c, o).reshape(a['count'], c)
    def local(s, n, X): q = s.j['nodes'][s.ix[n]]; return X.get((n, 'rotation'), q.get('rotation', (0, 0, 0, 1))), X.get((n, 'translation'), q.get('translation', (0, 0, 0)))
    def mundo(s, n, X):
        R, P = np.eye(3), np.zeros(3); cad = []; i = s.ix[n]
        while True:
            cad.append(i)
            if i not in s.pa: break
            i = s.pa[i]
        for i in cad[::-1]: r, t = s.local(s.nom[i], X); P = P + R @ np.asarray(t, float); R = R @ q2m(np.asarray(r, float)/np.linalg.norm(r))
        return R, P
    def en(s, clip, t):
        T, c = s.clips[clip]; X = {}
        for k, (ts, v) in c.items():
            i = min(len(ts) - 1, max(1, int(np.searchsorted(ts, t)))) if len(ts) > 1 else 0
            if len(ts) == 1: X[k] = v[0]; continue
            u = min(1, max(0, (t - ts[i - 1])/(ts[i] - ts[i - 1]))); a, b = v[i - 1], v[i]
            if k[1] == 'rotation':
                if np.dot(a, b) < 0: b = -b
                X[k] = uni(a*(1 - u) + b*u)
            else: X[k] = a*(1 - u) + b*u
        return X
VIEJO = Viejo()
RECTO = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)          # columnas: el hueso del lomo corre hacia atrás y su «arriba» es arriba
EJES = {n: (RECTO if n.startswith(('Tronco', 'Cola')) else VIEJO.rest[n][0]) for n in VIEJO.huesos}          # hacia dónde mira cada hueso en reposo: los mismos ejes del V9

def base(clip, t):
    """Pose del V9 en el cuerpo nuevo: {hueso: giro en el mundo}, y cuánto se mueve la raíz."""
    X = VIEJO.en(clip, t); D = {n: VIEJO.mundo(n, X)[0] @ EJES[n].T for n in VIEJO.huesos}; return D, np.asarray(X.get(('Raiz', 'translation'), (0, 0, 0)), float)


# ------------------------------------------------------------------ la cara
def pul(t, a, b, c, d): return float(suave((t - a)/max(1e-6, b - a))*(1 - suave((t - c)/max(1e-6, d - c))))          # sube de a a b, baja de c a d
def guino(t, t0, c=.07, q=.03, a=.13): return pul(t, t0 - c, t0, t0 + q, t0 + q + a)
def cara(clip, t, T):
    """(párpado de arriba, de abajo, ladeo, mirada a los lados, mirada arriba). 1 = abierto; de abajo menos de 0 = sonríe."""
    a, b, la, mx, my = 1.0, 1.0, 0.0, 0.0, 0.0; g = guino
    if clip == 'flotar': a -= g(t, 1.62); mx = .10*math.sin(TAU*t/T); my = .05*math.sin(TAU*t/T + 1)
    elif clip == 'caminar': a -= g(t, 1.12); mx = .06*math.sin(TAU*t/T)
    elif clip == 'volar': a = .92; b = .9
    elif clip == 'sprint': a = .74; b = .62
    elif clip == 'planeo': a = .66 - .55*g(t, 1.5, .16, .10, .22); b = .55
    elif clip in ('giro_izquierda', 'giro_derecha'): mx = (-1 if clip == 'giro_izquierda' else 1)*.42*pul(t, .0, .16, .62, 1.0)
    elif clip == 'frenar': a = 1.0 + .12*pul(t, .05, .2, .6, 1.1) - g(t, 1.02)
    elif clip == 'despegar': a = 1.0 + .16*pul(t, .22, .42, .8, 1.2) - .5*pul(t, .0, .12, .2, .32); my = .20*pul(t, .1, .3, .9, 1.2)
    elif clip == 'aterrizar': a -= g(t, .98, .08, .06, .16); my = -.22*pul(t, .1, .35, .85, 1.1)
    elif clip == 'vigilancia': a = 1.14 - g(t, .98); mx = curva([(0, 0), (.30, -.46), (.80, -.40), (1.18, .48), (1.62, .42), (T, 0)], t)
    elif clip == 'olfatear': a = .80 - .75*g(t, 1.32); my = -.34*pul(t, .15, .4, 1.05, 1.4)
    elif clip == 'recoger': a = 1.0 - g(t, .56); my = -.42*pul(t, .08, .3, .7, 1.0)
    elif clip == 'proyectil_agua': a = 1 - .48*pul(t, .10, .34, .52, .60) + .16*pul(t, .56, .64, .80, 1.0); b = 1 - .55*pul(t, .10, .34, .52, .60)
    elif clip == 'chorro_agua': k = pul(t, .20, .5, 1.35, 1.6); a = 1 - .52*k; b = 1 - .60*k
    elif clip == 'coletazo': k = pul(t, .05, .3, .52, .9); a = 1 - .30*k - .6*g(t, .58); b = 1 - .35*k; la = .16*k
    elif clip in ('sanar', 'regeneracion', 'manantial_arcano'): k = pul(t, .22, .50, T - .62, T - .22); a = 1 - .90*k; b = 1 - 1.30*k
    elif clip == 'purificar': k = pul(t, .15, .38, .78, .92); a = 1 - .92*k + .14*pul(t, .88, 1.0, 1.3, 1.6); b = 1 - .9*k
    elif clip == 'escudo': k = pul(t, .2, .5, 1.5, 1.8); a = 1 - .26*k; b = 1 - .30*k; la = .10*k
    elif clip == 'recibir_golpe': k = pul(t, .02, .10, .30, .52); a = 1 - .98*k; b = 1 - .80*k; la = -.14*k
    elif clip == 'aturdido': a = .46 + .10*math.sin(TAU*t/T); b = .75; la = -.12; mx = .34*math.cos(TAU*2*t/T); my = .28*math.sin(TAU*2*t/T)
    elif clip == 'recuperar': a = curva([(0, .46), (.30, .55), (.60, 1.0), (T, 1.0)], t) - g(t, .36) - g(t, .74); b = curva([(0, .75), (T, 1)], t); la = -.12*(1 - suave(t/.6))
    elif clip == 'ko': a = curva([(0, 1), (.10, 1.12), (.45, .55), (.80, .0), (T, 0)], t); b = curva([(0, 1), (.45, .8), (.85, .0), (T, .0)], t); la = -.14*suave(t/.6)
    elif clip == 'levantarse': a = curva([(0, 0), (.35, .0), (.62, .42), (.78, .05), (1.02, 1.0), (T, 1)], t); b = curva([(0, .0), (.35, .0), (.6, .5), (1.0, 1), (T, 1)], t); la = -.14*(1 - suave(t/.9))
    elif clip == 'alegria': k = pul(t, .12, .34, 1.45, 1.80); a = 1 - .30*k; b = 1 - 1.45*k
    elif clip == 'victoria': k = pul(t, .15, .36, .95, 1.15) + .8*pul(t, 1.45, 1.6, 1.75, 2.0); a = 1 - .34*k; b = 1 - 1.45*k
    elif clip == 'afecto': k = pul(t, .25, .55, 1.40, 1.75); a = 1 - .92*k; b = 1 - 1.40*k
    elif clip == 'enojo': k = pul(t, .10, .35, 1.5, 1.85); a = 1 - .36*k; b = 1 - .30*k; la = .34*k
    elif clip == 'miedo': k = pul(t, .05, .20, 1.6, 1.9); a = 1 + .20*k - g(t, .92, .05, .02, .08); la = -.22*k; mx = .12*k*math.sin(t*23)
    elif clip == 'tristeza': k = pul(t, .15, .55, 1.5, 1.95); a = 1 - .42*k - .55*g(t, 1.18, .18, .10, .26); b = 1 - .15*k; la = -.32*k; my = -.34*k
    elif clip == 'curiosidad': k = pul(t, .15, .4, 1.5, 1.85); a = 1 + .14*k - g(t, .98); mx = .28*k*math.sin(TAU*t/T); my = .10*k
    elif clip == 'sorpresa': a = 1 - g(t, .10, .06, .02, .08) + .26*pul(t, .14, .26, .85, 1.25); my = .10*pul(t, .14, .3, .8, 1.2)
    elif clip == 'dormir': a = .0; b = -.02; la = -.05
    elif clip == 'despertar': a = curva([(0, 0), (.30, .0), (.50, .38), (.66, .04), (.95, 1.08), (T, 1)], t) - g(t, 1.18); b = curva([(0, -.02), (.30, .0), (.6, .5), (1, 1), (T, 1)], t)
    return a, b, la, mx, my

def ojos(a, b, la, mx, my):
    P = {}
    for l, q in (('R', 1), ('L', -1)):
        n = L.OJO_N*(q, 1, 1); t = marco(n, (0, 1, 0))[1]; e = np.cross(n, t); lad = eje_giro(n, la*q)
        P[f'Parpado_{l}'] = dict(r=lad @ eje_giro(e, 1.12*min(1.28, max(-.02, a)))); P[f'ParpadoBajo_{l}'] = dict(r=eje_giro(e, -1.02*min(1.15, max(-.46, b)))); P[f'Ojo_{l}'] = dict(r=eje_giro((0, 1, 0), mx) @ eje_giro(e, my*.8))
    return P

# ------------------------------------------------------------------ los tres gestos de canto (los pone el juego solo si está quieto)
T_CANTO = .90
# el ataque básico no venía en el V9: flota como en la espera, se le infla la garganta y escupe un globito de agua, una vez hacia cada lado
T_CHORRITO, SALE_CHORRITO = .74, .25
for _q in ('chorrito_1', 'chorrito_2'): VIEJO.clips[_q] = (T_CHORRITO, {})
def largo_gesto(clip): return T_CHORRITO if clip.startswith('chorrito') else T_CANTO
def escupe(clip, t):
    q = 1 if clip.endswith('1') else -1; T = T_CHORRITO; K = lambda *k: curva([(0, 0), *k, (T, 0)], t); ai = pul(t, .0, .17, .20, .27); so = pul(t, .20, .25, .31, .46); cu = pul(t, .40, .50, .54, .68)          # cu: se saborea la gotita que le quedó
    br = {i: .26*ai - .34*so*(1.0 if i != 2 else .8) + .10*cu*math.sin(t*46 + i) for i in (1, 2, 3)}
    return dict(cab=(K((.18, -17), (.26, 13), (.34, 7), (.48, -6)), K((.18, -11*q), (.26, 7*q), (.46, 2*q)), K((.18, 11*q), (.26, -9*q), (.40, -5*q), (.54, 8*q))), boca=2*ai + 21*so + 5*cu, garg=1.75*ai - .5*so + .25*cu, br=br, lengua=.4*so + .9*cu, ojo=(1 + .10*ai - .92*so - .45*cu, 1 - .15*ai - .75*so - 1.1*cu),
                cuerpo=(K((.18, -10), (.26, 8), (.40, -6), (.56, 2)), K((.18, -4*q), (.26, 4*q)), K((.18, 6*q), (.28, -5*q))), corre=(0, K((.18, .045), (.27, -.015), (.42, .020)), K((.18, -.110), (.26, .130), (.40, -.095), (.56, -.025))))
def gesto(clip, t):
    """Toma aire, cierra los ojos y suelta la primera nota. Cada canto con su aire: Vida se inclina, Maná alza la cara, Viento sacude las plumas."""
    if clip.startswith('chorrito'): return escupe(clip, t)
    ai = pul(t, .0, .30, .36, .52); so = pul(t, .38, .50, .70, T_CANTO); par = {'canto_verde': 3, 'canto_azul': 2, 'canto_morado': 1}[clip]; k = {'canto_verde': (-7, 9, 0), 'canto_azul': (-9, -13, 0), 'canto_morado': (-6, -4, 11)}[clip]
    cab = (k[0]*ai + k[1]*so, 0, k[2]*so*math.sin(t*15)); br = {}
    for i in (1, 2, 3): br[i] = (-.16*ai + (.34 if i == par else .05)*so)
    return dict(cab=cab, boca=6*ai + 24*so, garg=1.0*ai + .35*so, br=br, lengua=.5*so, ojo=(1 - .95*max(ai, so), 1 - 1.3*so))


# ------------------------------------------------------------------ peso: lo que cuelga llega tarde
def resorte(obj, dt, T, bucle, k, c, vueltas=5):
    """obj: posiciones a las que quiere ir (n, 3), una por cuadro. Devuelve dónde está de verdad. En los bucles da varias vueltas para que cierre."""
    n = len(obj); m = n - 1; x, v = obj[0].copy(), np.zeros(3); S = 6; h = dt/S; out = np.zeros_like(obj)
    for vu in range(vueltas if bucle else 1):
        for i in range(m if bucle else n):
            out[i] = x
            for s in range(S):
                o = obj[i]*(1 - s/S) + obj[min(i + 1, n - 1)]*(s/S); v = v + ((o - x)*k - v*c)*h; x = x + v*h
    if bucle: out[m] = out[0]
    return out
def arco(a, b):
    a, b = uni(a), uni(b); e = np.cross(a, b); s = np.linalg.norm(e); return np.eye(3) if s < 1e-7 else eje_giro(e/s, math.atan2(s, float(np.dot(a, b))))
SUBE = {'caminar': .034}          # el pie nuevo es un poco más gordo
BUCLES = {'flotar', 'volar', 'sprint', 'planeo', 'caminar', 'aturdido', 'dormir'}

def armar(clip):
    """Todas las poses de un clip: (duración, [pose por cuadro])."""
    canto = clip.startswith(('canto_', 'chorrito')); T = largo_gesto(clip) if canto else VIEJO.clips[clip][0]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES
    B = [base('flotar' if canto else clip, float(t)) for t in ts]; H, PO = L.H, []; sube = SUBE.get(clip, 0.0)
    for t, (D, tr) in zip(ts, B):
        t = float(t)
        if canto:
            g = gesto(clip, t); G = D['Cabeza']; nu = G @ giro(math.radians(g['cab'][0]), math.radians(g['cab'][1]), math.radians(g['cab'][2])); q = nu @ G.T
            for h in D:
                if h == 'Cabeza' or h == 'Mandibula' or h.startswith('Gill'): D[h] = q @ D[h]
            D['Mandibula'] = nu @ eje_giro((1, 0, 0), math.radians(g['boca']))
            for l, s in (('R', 1), ('L', -1)):
                for i in (1, 2, 3):
                    r = nu @ eje_giro((0, 1, 0), 0) @ eje_giro((0, 0, 1), s*g['br'][i]*(.8 if i < 3 else -.8)) @ nu.T
                    for h in (f'Gill_{l}_{i}', f'Gill_{l}_{i}_Punta'): D[h] = r @ D[h]
            if 'cuerpo' in g:
                q = giro(*(math.radians(x) for x in g['cuerpo'])); D = {h: q @ R for h, R in D.items()}; tr = np.asarray(tr, float); eje = V(0, .55, 0); tr = q @ (tr - eje) + eje + g['corre']          # gira alrededor de su panza, no de los pies
        PO.append((D, np.asarray(tr, float) + (0, sube, 0)))
    # lugares y direcciones en el mundo, para los resortes
    def lugares(D, tr):
        W = {'Raiz': (D['Raiz'], np.asarray(tr, float))}
        for h, (p, pa) in H.items():
            if h == 'Raiz': continue
            R0, P0 = W[pa]; W[h] = (D.get(h, R0), P0 + R0 @ (np.asarray(p, float) - np.asarray(H[pa][0], float)))
        return W
    WW = [lugares(*q) for q in PO]; extra = [dict() for _ in ts]; Z0 = V(0, 0, -1)
    for l, s in (('R', 1), ('L', -1)):
        for i in (1, 2, 3):
            c = L.curva_bran(i, s, 101); d1 = uni(c[70] - c[40]); d2 = uni(c[-1] - c[70]); a, b = f'Gill_{l}_{i}_Punta', f'Gill_{l}_{i}_Fin'; lg = .42
            ob = np.array([W[a][1] + W[a][0] @ (d1*lg) for W in WW]); re = resorte(ob, dt, T, bucle, 210, 15)
            for j, W in enumerate(WW): q = arco(W[a][0] @ d1, re[j] - W[a][1]); extra[j][a] = q @ W[a][0]
            ob = np.array([W[b][1] + extra[j][a] @ (d2*.36) for j, W in enumerate(WW)]); re = resorte(ob, dt, T, bucle, 120, 9.5)
            for j, W in enumerate(WW): q = arco(extra[j][a] @ d2, re[j] - W[b][1]); ang = math.acos(max(-1, min(1, (np.trace(q) - 1)/2))); q = q if ang < .7 else arco(extra[j][a] @ d2, mz(extra[j][a] @ d2, uni(re[j] - W[b][1]), .7/ang)); extra[j][b] = q @ extra[j][a]
    ob = np.array([W['Cola_4'][1] + W['Cola_3B'][0] @ (Z0*.30) for W in WW]); re = resorte(ob, dt, T, bucle, 170, 12)
    for j, W in enumerate(WW):
        loc = W['Cola_3'][0].T @ W['Cola_3B'][0]; q = arco(W['Cola_3B'][0] @ Z0, re[j] - W['Cola_4'][1]); extra[j]['Cola_4'] = q @ W['Cola_3B'][0] @ loc
    ob = np.array([W['Colgante'][1] + V(0, -.16, 0) for W in WW]); re = resorte(ob, dt, T, bucle, 260, 5.5)
    for j, W in enumerate(WW): lib = arco((0, -1, 0), re[j] - W['Colgante'][1]); gi = W['Tronco_1'][0]; fr = uni(gi @ V(0, 0, 1)*(1, 0, 1)); extra[j]['Colgante'] = lib @ ry(math.atan2(fr[0], fr[2]))
    no_hundir(PO, extra, lugares, T, bucle)
    ciclos = max(1, round(T/1.15)); out = []
    for j, t in enumerate(ts):
        t = float(t); D, tr = PO[j]; D = {**D, **extra[j]}; p = {}          # extra manda: lo que cuelga y lo que se apoya
        for h, (_, pa) in H.items():
            if h in D: p[h] = dict(r=(D[pa] if pa and pa in D else np.eye(3)).T @ D[h] if pa else D[h])
        p['Raiz']['t'] = np.asarray(tr, float); f = cara(clip, t, T)
        if canto: g = gesto(clip, t); f = (*g['ojo'], 0, 0, 0)
        p.update(ojos(*f)); b = .5 - .5*math.cos(TAU*ciclos*t/T); b = b**1.6; am = {'dormir': .75, 'sprint': 1.3, 'volar': 1.1, 'ko': .15}.get(clip, 1.0); ab = max(0, math.acos(max(-1, min(1, (np.trace(p['Mandibula']['r']) - 1)/2))))
        ga = .60*b*am + (g['garg'] if canto else 0); p['Garganta'] = dict(s=(1 + .09*ga, 1 + .30*ga, 1 + .13*ga), t=(0, -.020*ga - .06*ab, 0)); p['Lengua'] = dict(r=eje_giro((1, 0, 0), -.30*ab*(1 + (g['lengua'] if canto else 0))))
        out.append(p)
    return T, out

COLA_F = {'Cola_1B': .25, 'Cola_2': .5, 'Cola_2B': .75, 'Cola_3': 1.0, 'Cola_3B': 1.0, 'Cola_4': 1.0}
def no_hundir(PO, extra, lugares, T, bucle, aire=.012):
    """Las branquias, la cola y el colgante son más largos que los del V9: donde tocarían el piso, se apoyan y se doblan hacia arriba."""
    n = len(PO); alza = {}
    def alto(W, puntos): return min(float((W[h][1] + W[h][0] @ (p - np.asarray(L.H[h][0], float)))[1]) - baja for h, p, baja in puntos)
    ramas = {}
    for l, q in (('R', 1), ('L', -1)):
        for i in (1, 2, 3): c = L.curva_bran(i, q, 101); b = f'Gill_{l}_{i}'; ramas[b] = ({b: 1.0, b + '_Punta': 1.0, b + '_Fin': 1.0}, [(b + ('' if k < 40 else '_Punta' if k < 70 else '_Fin'), c[k], d) for k, d in ((22, .16), (38, .22), (54, .235), (70, .21), (86, .15), (100, .07))], b)
    zz = [(-.62, 'Cola_1B'), (-.76, 'Cola_2'), (-.93, 'Cola_2B'), (-1.10, 'Cola_3'), (-1.28, 'Cola_3B'), (-1.46, 'Cola_4')]; ramas['cola'] = (COLA_F, [(h, V(0, L.y_esp(z) - L.cue(z)[2] - L.aleta(z)[1], z), 0.0) for z, h in zz], 'Cola_1B')
    ramas['Colgante'] = ({'Colgante': 1.0}, [('Colgante', V(0, .600, .447), 0.0)], 'Colgante')
    for r, (parte, pts, raiz) in ramas.items():
        th = np.zeros(n)
        for j in range(n):
            D = {**PO[j][0], **extra[j]}; W = lugares(D, PO[j][1])
            if alto(W, pts) >= aire: continue
            d = W[pts[-1][0]][1] + W[pts[-1][0]][0] @ (pts[-1][1] - np.asarray(L.H[pts[-1][0]][0], float)) - W[raiz][1]; e = np.cross(d, (0, 1, 0)); e = uni(e) if np.linalg.norm(e) > 1e-4 else V(1, 0, 0)
            for k in range(1, 34):
                a = .045*k; D2 = {**D, **{h: eje_giro(e, a*f) @ D[h] for h, f in parte.items() if h in D}}
                if alto(lugares(D2, PO[j][1]), pts) >= aire: break
            th[j] = a; alza.setdefault(r, {})[j] = e
        if not th.any(): continue
        m = np.maximum(th, np.maximum(np.roll(th, 1) if bucle else np.r_[th[0], th[:-1]], np.roll(th, -1) if bucle else np.r_[th[1:], th[-1]])); k = np.array([1, 3, 4, 3, 1])/12.0; m = np.convolve(np.r_[m[-3:-1], m, m[1:3]] if bucle else np.r_[m[:1], m[:1], m, m[-1:], m[-1:]], k, 'valid'); cerca = sorted(alza[r])
        for j in range(n):
            if m[j] < 1e-4: continue
            e = alza[r][min(cerca, key=lambda x: abs(x - j))]; D = {**PO[j][0], **extra[j]}
            for h, f in parte.items(): extra[j][h] = eje_giro(e, m[j]*f) @ D[h]

_guardado = {}
def poses(clip):
    if clip not in _guardado: _guardado[clip] = armar(clip)
    return _guardado[clip]
def animar(m, solo=None):
    for c in VIEJO.clips:
        if solo and c not in solo: continue
        T, P = poses(c); m.clip(c, T, lambda t, P=P, T=T: P[min(len(P) - 1, int(round(t*FPS*(len(P) - 1)/max(1, round(T*FPS)))))], FPS)
    return m


if __name__ == '__main__':
    import time
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(L.RAIZ, 'juego3d/mascotas/lumisan/Lumisan_V10.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = L.construir(); animar(m, solo); b = L.construir(.45); print(m.escribir_suave(sal, ejes=EJES, fps=FPS, otras=[('PielBaja', b)]), sal, round(time.time() - t, 1), 's')
