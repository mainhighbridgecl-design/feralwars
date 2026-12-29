"""Dragón Esmeralda, jefe de los Picos del Aullido: el modelo, hecho desde cero.

Escamas de lutita verde oscuro, vientre de calcita, pirita de oro y esmeraldas de seis caras que le crecieron donde lo hirieron.
Todo se modela en una postura neutra (cuello y cola derechos, alas extendidas) y cada vértice lleva sus huesos.
    D = construir()  ->  D.malla (grupos), D.huesos (nombre -> dict), D.anclas
"""
import math, pickle, os, sys, time
import numpy as np
from forma import *

# ------------------------------------------------------------------ colores
LUT = hx('0b3a2b'); LUT2 = hx('0f5a3f'); ESM = hx('0e7a4c'); ESM2 = hx('1fa866'); MENTA = hx('7fe0a8'); NOCHE = hx('06231d'); CAL = hx('efe3c4'); CAL2 = hx('c9b48a'); CAL3 = hx('8d7a57'); ORO = hx('d8a24a'); GEMA = hx('16c46c'); PIEL = hx('052018'); ASTA = hx('2b2a26'); BOCA = hx('5a1f3a'); LENGUA = hx('b0465e')

# ------------------------------------------------------------------ esqueleto en la postura neutra
H = {}                                                      # nombre -> dict(p=pivote, q=final, padre, r=radio de influencia)
def hueso(n, p, q, padre, r=.5): H[n] = dict(p=V(*p), q=V(*q), padre=padre, r=r); return n
NC, NT = 8, 14
CUE0, CUED, CUEL = V(0, 3.42, 1.86), uni(V(0, .643, .766)), 3.75
COL0, COLD, COLL = V(0, 3.02, -2.72), uni(V(0, -.10, -1)), 7.7
CAB0 = CUE0 + CUED*CUEL; EC = 1.38
def cb(x, y, z): return CAB0 + V(x, y, z)*EC              # medidas de la cabeza -> mundo
EA = 1.18   # tamaño de las alas
def _esqueleto():
    hueso('raiz', (0, 0, 0), (0, .1, 0), None, 1); hueso('cadera', (0, 3.02, -1.75), (0, 3.02, -2.72), 'raiz', .7)
    hueso('lomo1', (0, 3.05, -1.75), (0, 3.08, -.75), 'cadera', .7); hueso('lomo2', (0, 3.08, -.75), (0, 3.06, .25), 'lomo1', .8); hueso('pecho', (0, 3.06, .25), CUE0, 'lomo2', 1.0)
    pa = 'pecho'
    for i in range(NC): pa = hueso(f'cuello{i}', CUE0 + CUED*CUEL*i/NC, CUE0 + CUED*CUEL*(i + 1)/NC, pa, .5 - .02*i)
    hueso('cabeza', CAB0, cb(0, 0, 1.4), pa, .5); hueso('mandibula', cb(0, -.14, .10), cb(0, -.26, 1.3), 'cabeza', .3)
    for i in range(3): hueso(f'lengua{i}', cb(0, -.19, .34 + .26*i), cb(0, -.19, .60 + .26*i), 'mandibula' if i == 0 else f'lengua{i-1}', .1)
    pa = 'cadera'
    for i in range(NT): pa = hueso(f'cola{i}', COL0 + COLD*COLL*i/NT, COL0 + COLD*COLL*(i + 1)/NT, pa, .45 - .024*i)
    for s, g in (('D', 1), ('I', -1)):
        o = cb(.285*g, .165, .50); e = o + V(.8*g, .06, .6)*.2; hueso('ojo' + s, o, e, 'cabeza', .1); hueso('parpS' + s, o, e, 'cabeza', .1); hueso('parpI' + s, o, e, 'cabeza', .1)
        hueso('oreja' + s, cb(.37*g, .03, -.02), cb(.9*g, .15, -.5), 'cabeza', .2); hueso('ceja' + s, cb(.24*g, .30, .52), cb(.34*g, .33, .2), 'cabeza', .1)
        hueso('hombro' + s, (.55*g, 3.45, .80), (.86*g, 2.95, 1.12), 'pecho', .55); hueso('brazo' + s, (.86*g, 2.95, 1.12), (1.02*g, 1.92, .55), 'hombro' + s, .42); hueso('codo' + s, (1.02*g, 1.92, .55), (1.02*g, .68, 1.0), 'brazo' + s, .30)
        hueso('mano' + s, (1.02*g, .68, 1.0), (1.02*g, .20, 1.25), 'codo' + s, .26); hueso('garra' + s, (1.02*g, .20, 1.25), (1.02*g, .10, 1.95), 'mano' + s, .22)
        hueso('muslo' + s, (.58*g, 2.85, -1.95), (.92*g, 1.78, -1.12), 'cadera', .52); hueso('canilla' + s, (.92*g, 1.78, -1.12), (.95*g, .92, -2.25), 'muslo' + s, .30)
        hueso('talon' + s, (.95*g, .92, -2.25), (.95*g, .20, -1.90), 'canilla' + s, .22); hueso('pie' + s, (.95*g, .20, -1.90), (.95*g, .10, -1.15), 'talon' + s, .22)
        # ala
        A0 = V(.50*g, 3.88, .55); A1, A2 = A0 + V(1.65*g, .67, -.65)*EA, A0 + V(3.75*g, 1.27, .30)*EA; A3 = A2 + V(.42*g, .06, -.02)*EA
        hueso('ala0' + s, A0, A1, 'pecho', .34); hueso('ala1' + s, A1, A2, 'ala0' + s, .24); hueso('ala2' + s, A2, A3, 'ala1' + s, .17)
        for d, (ang, L) in enumerate(((4, 4.55), (36, 4.60), (66, 4.15), (97, 3.55))):
            L *= EA; a = math.radians(ang); u = uni(V(math.cos(a)*g, .02 - .05*d, -math.sin(a))); p = A3 if d < 2 else A2 + (A3 - A2)*(.75 - .3*(d - 2)); pa = 'ala2' + s
            for k, (f0, f1) in enumerate(((0, .40), (.40, .73), (.73, 1.0))):
                cur = lambda f: p + u*L*f + V(0, -.45*f*f, 0) + V(0, 0, -.50*f*f*(1 if d < 2 else .4)); pa = hueso(f'dedo{d}{k}{s}', cur(f0), cur(f1), pa, .1)
        for v in range(4):                                     # velas: el medio de cada paño de la membrana
            for k in range(3): hueso(f'vela{v}{k}{s}', (0, 0, 0), (0, 0, 0), 'ala2' + s, .1)
_esqueleto(); NOM = list(H); IX = {n: i for i, n in enumerate(NOM)}
VEC = {}
def _vecinos():
    for n in NOM: VEC.setdefault(n, set()).add(n)
    for n in NOM:
        p = H[n]['padre']
        if p and p != 'raiz': VEC[n].add(p); VEC[p].add(n)
    for s in 'DI':
        for a, b in (('hombro', 'cuello0'), ('brazo', 'pecho'), ('muslo', 'lomo1'), ('muslo', 'cola0')): VEC[a + s].add(b if b in H else b + s)
    VEC['pecho'].discard('ala0D'); VEC['pecho'].discard('ala0I')
_vecinos()

ESPINA = [f'cola{i}' for i in reversed(range(NT))] + ['cadera', 'lomo1', 'lomo2', 'pecho'] + [f'cuello{i}' for i in range(NC)]
def espina(P):
    """Peso de cada hueso del espinazo según dónde cae el punto a lo largo de él (tres huesos por punto, sin saltos)."""
    seg = [(H[n]['q'], H[n]['p']) if n[:4] == 'cola' or n == 'cadera' else (H[n]['p'], H[n]['q']) for n in ESPINA]; mejor = np.full(len(P), 1e9); s = np.zeros(len(P))
    for i, (a, b) in enumerate(seg):
        ab = b - a; h = np.clip((P - a) @ ab/np.dot(ab, ab), 0, 1); d = np.linalg.norm(P - a - h[:, None]*ab, axis=1); q = d < mejor; mejor[q] = d[q]; s[q] = i + h[q]
    s = np.clip(s, .5, len(seg) - .5); x = np.abs(s[:, None] - (np.arange(len(seg)) + .5)); return np.where(x < .5, .75 - x*x, np.where(x < 1.5, .5*(1.5 - x)**2, 0))
def pesos(P, nombres, p=5.0):
    """Reparto automático: manda el hueso más cercano y se mezcla sólo con sus vecinos."""
    P = np.asarray(P, float); D = np.empty((len(P), len(nombres)))
    for j, n in enumerate(nombres):
        a, b = H[n]['p'], H[n]['q']; ab = b - a; h = np.clip((P - a) @ ab/np.dot(ab, ab), 0, 1); D[:, j] = np.linalg.norm(P - a - h[:, None]*ab, axis=1)/H[n]['r'] + .02
    m = D.argmin(1); M = np.array([[1.0 if b in VEC[a] else 0.0 for b in nombres] for a in nombres]); W = (D.min(1)[:, None]/D)**p*M[m]; W /= W.sum(1, keepdims=True)
    tr = np.array([n in ESPINA for n in nombres])
    if all(n in nombres for n in ('pecho', 'cuello0', 'cuello1')):                 # en el espinazo el reparto es parejo a lo largo: el cuello y la cola se doblan como goma
        S = espina(P); t = W[:, tr].sum(1); j = [nombres.index(n) if n in nombres else -1 for n in ESPINA]; W[:, tr] = 0
        for a, b in enumerate(j):
            if b >= 0: W[:, b] += t*S[:, a]
    k = np.argsort(-W, 1)[:, :6]; w = np.take_along_axis(W, k, 1); w /= w.sum(1, keepdims=True)
    return np.array([IX[n] for n in nombres])[k], w

TRONCO = ['cadera', 'lomo1', 'lomo2', 'pecho'] + [f'cuello{i}' for i in range(NC)] + [f'cola{i}' for i in range(NT)]
PATAS = [a + s for s in 'DI' for a in ('hombro', 'brazo', 'codo', 'mano', 'muslo', 'canilla', 'talon', 'pie', 'garra')]

# ------------------------------------------------------------------ cuerpo esculpido
def cuerpo():
    b = Bulto(); h = b.hueso; o = b.bola
    # tronco: pelvis, cintura recogida, costillar hondo
    h((0, 3.0, -2.75), (0, 3.0, -1.9), .42, .60, .25, esc=(1, 1.12, 1)); h((0, 3.0, -1.9), (0, 3.04, -.8), .60, .54, .3, esc=(1, 1.10, 1)); h((0, 3.02, -.8), (0, 2.86, .5), .54, .84, .35, esc=(1, 1.12, 1))
    h((0, 2.86, .5), (0, 2.92, 1.25), .93, .92, .35, esc=(1, 1.20, 1)); h((0, 3.0, 1.2), (0, 3.45, 2.0), .82, .62, .4, esc=(1, 1.08, 1)); o((0, 2.20, 1.45), (.50, .68, .60), .45)      # quilla del pecho
    b.par('bola', (.46, 2.72, 1.56), (.46, .64, .48), k=.25)                                               # pectorales
    b.par('hueso', (.46, 3.72, .95), (.40, 3.55, -.75), .34, .20, k=.35)                                    # dorsales donde nacen las alas
    h((0, 3.92, .9), (0, 3.62, -1.6), .16, .10, .35)                                                       # espinazo
    # cuello: con tendones y nuca marcada
    n = 12; r = lambda u: .62 - .27*u - .03*math.sin(u*math.pi)
    for i in range(n): u, w = i/n, (i + 1)/n; h(CUE0 + CUED*CUEL*u, CUE0 + CUED*CUEL*w, r(u), r(w), .12, esc=(1, 1.10, 1))
    up = V(0, CUED[2], -CUED[1])
    b.par('hueso', tuple(CUE0 + V(.36, 0, 0) - up*.10), tuple(CAB0 + V(.20, 0, 0) - CUED*.25), .16, .11, k=.2)
    h(CUE0 + up*.44, CAB0 + up*.20 - CUED*.1, .15, .10, .25)
    # cola
    for i in range(NT): u, w = i/NT, (i + 1)/NT; q = lambda x: .50*(1 - x)**.95 + .06; h(COL0 + COLD*COLL*u, COL0 + COLD*COLL*w, q(u), q(w), .10, esc=(1, 1.06, 1))
    # patas de adelante
    p = b.par
    p('hueso', (.60, 3.50, .75), (.92, 2.85, 1.15), .44, .52, k=.35); p('bola', (1.02, 2.92, 1.18), (.41, .58, .50), k=.25)                       # paleta y hombro
    p('hueso', (.92, 2.85, 1.12), (1.03, 1.95, .58), .46, .31, k=.22); p('bola', (1.12, 2.42, .66), (.24, .48, .30), k=.2)                       # brazo y tríceps
    p('hueso', (1.03, 1.95, .56), (1.02, .74, 1.0), .33, .215, k=.12); p('bola', (1.12, 1.58, .78), (.27, .50, .29), k=.18); p('bola', (1.03, 1.98, .42), .17, k=.12)    # antebrazo y codo
    p('hueso', (1.02, .72, 1.0), (1.02, .26, 1.25), .24, .31, k=.12, esc=(1.15, 1, 1))
    # patas de atrás
    p('hueso', (.52, 2.95, -1.95), (.92, 1.82, -1.15), .68, .37, k=.35, esc=(.80, 1, 1.05)); p('bola', (.72, 2.45, -1.95), (.36, .66, .52), k=.3); p('bola', (.94, 1.80, -1.02), (.22, .26, .22), k=.14)
    p('hueso', (.93, 1.78, -1.15), (.95, .98, -2.22), .35, .19, k=.14); p('bola', (.95, 1.55, -1.62), (.25, .40, .35), k=.2); p('bola', (.95, .98, -2.32), .15, k=.10)
    p('hueso', (.95, .94, -2.25), (.95, .26, -1.92), .20, .27, k=.10, esc=(1.15, 1, 1))
    return b

def dedos_pata(b):
    """Dedos: 4 adelante y un espolón atrás por pata; devuelve dónde nacen las garras."""
    G = []
    for s, g in (('D', 1), ('I', -1)):
        for (x, y, z), hu, esc in (((1.02*g, .20, 1.25), 'garra' + s, 1.28), ((.95*g, .20, -1.90), 'pie' + s, 1.18)):
            for k, a in enumerate((-34, -11, 12, 35)):
                q = math.radians(a); d = V(math.sin(q), 0, math.cos(q)); c = V(x, y, z) + d*.10; j = c + d*.27*esc + V(0, .10, 0); e = c + d*.50*esc + V(0, -.045, 0); b.hueso(c, j, .165, .155, .08); b.hueso(j, e, .155, .12, .06); G.append((e + d*.02, d, hu, .40*esc))
            d = V(-.55*g if hu[0] == 'g' else -.5*g, 0, -.80); d = uni(d); c = V(x, y + .14, z - .12); e = c + d*.22 + V(0, -.05, 0); b.hueso(c, e, .10, .08, .08); G.append((e, d, hu, .26))
    return G

def flujo(P):
    """Hacia dónde apuntan las escamas: de la cabeza a la cola en el cuerpo, hacia abajo en las patas."""
    P = np.asarray(P, float); t = lim((P - CUE0) @ CUED/.6, 0, 1)[:, None]; D = -CUED*t + V(0, -.05, -1)*(1 - t); x = np.abs(P[:, 0])
    pata = ss(.62, .95, x)*ss(3.1, 2.3, P[:, 1]); at = P[:, 2] < 0; aba = np.where(at[:, None], V(0, -1, .0), V(0, -1, .12)); return uni(D*(1 - pata[:, None]) + aba*pata[:, None])

def tono(P, N, rg):
    """Color de cada escama: lomo casi negro, flancos esmeralda, claro hacia el vientre; vetas grandes y pirita suelta."""
    P = np.asarray(P, float); n = len(P); v = .5 + .5*np.sin(P[:, 2]*1.7 + 2.1*np.sin(P[:, 1]*1.3 + np.abs(P[:, 0])*1.1)); arr = ss(-.35, .95, N[:, 1]); a = (arr*.75 + v*.30 + rg.normal(0, .10, n))
    c = mz(ESM2, ESM, ss(.0, .35, a)[:, None]); c = mz(c, LUT2, ss(.30, .62, a)[:, None]); c = mz(c, LUT, ss(.58, .95, a)[:, None]); c *= rg.uniform(.80, 1.22, (n, 1)); k = rg.random(n); c = np.where((k < .05)[:, None], mz(c, MENTA, .45), c); oro = (k > .984) & (arr < .9); return np.where(oro[:, None], ORO*rg.uniform(.7, 1.1, (n, 1)), c), oro

class Dragon: pass

def pon_escamas(M, Q, N, D, tam, col, J, W, grupo='cuerpo', alto=None, ancho=None, brillo=0):
    EP, ET, TO = escama_tipo(); k = len(EP); E = escamas(Q, N, D, tam, alto, ancho); n = len(Q); T = (ET[None] + k*np.arange(n)[:, None, None]).reshape(-1, 3); C = (col[:, None]*TO[None, :, None]).reshape(-1, 3); M.pon(grupo, E.reshape(-1, 3), T, np.clip(C, 0, 1), np.repeat(J, k, 0), np.repeat(W, k, 0), brillo)

def garra(M, p, d, L, r, hu, curva_=.55):
    """Garra de calcita curva, con la base oscura."""
    d = uni(d); pts = [p - d*.05 + V(0, .03, 0)] + [p + d*L*u + V(0, .16*L*math.sin(u*math.pi*.75) - curva_*L*u*u*.45, 0) for u in (.18, .42, .70, 1.0)]; P, T, u, k = tubo(pts, [r*.95, r*1.05, r*.86, r*.5, .004], 6); P[:, 1] = np.maximum(P[:, 1], .004); c = mz(ASTA, CAL, ss(.10, .75, u)[:, None])*np.where(np.isin(k, (1, 4)), .78, 1.0)[:, None]; M.pon('cuerpo', P, T, c, IX[hu], None)

def construir(semilla=11, cache='/tmp/esmeralda.pkl', detalle=1.0):
    t0 = time.time(); rg = np.random.default_rng(semilla); D = Dragon(); M = D.malla = Malla(); an = D.anclas = {}
    b = cuerpo(); G = dedos_pata(b); P, T = b.malla(.045); P, T = aligerar(P, T, 26000); D.bulto = b
    J, W = pesos(P, TRONCO + PATAS); A_, B_, C_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; cp, _ = tono((A_ + B_ + C_)/3, uni(np.cross(B_ - A_, C_ - A_)), np.random.default_rng(5)); cp = np.where((cp[:, 0] > cp[:, 1])[:, None], LUT, cp); M.pon('piel', P, T, mz(PIEL, cp, .55), J, W)                     # lo que se ve entre las escamas: aquí corre la luz
    # escamas
    def radio(p):
        x = np.abs(p[:, 0]); r = np.full(len(p), .150); t = (p - CUE0) @ CUED; cue = t > 0; r = np.where(cue, mz(.150, .098, lim(t/CUEL)), r); tc = (p - COL0) @ COLD; r = np.where((tc > 0) & (p[:, 2] < -2.7), mz(.145, .060, lim(tc/COLL)), r); pata = (x > .62) & (p[:, 1] < 2.5); r = np.where(pata, mz(.070, .135, lim((p[:, 1] - .3)/2.0)), r); r = np.where((p[:, 1] < .5) & (x > .5), .062, r); r = np.where((p[:, 1] > 3.3) & (np.abs(p[:, 2]) < 1.6) & ~cue, .185, r); return r*.86/detalle
    f, Q = repartir(P, T, radio, semilla); N = b.normal(Q); Q = b.posar(Q, 2)
    # el vientre y la garganta van con placas aparte: ahí no hay escamas
    lad = V(1, 0, 0); hacia = np.where(((Q - CUE0) @ CUED > 0)[:, None], V(0, -CUED[2], CUED[1]), V(0, -1, .0)); eje_c = np.abs(Q[:, 0]); vien = (np.sum(N*hacia, 1) > .60) & (eje_c < .46) & ~((np.abs(Q[:, 0]) > .55) & (Q[:, 1] < 2.6)) & (Q[:, 1] > 1.2); cab = (Q - CAB0) @ CUED > -.12; q = ~(vien | cab); Q, N = Q[q], N[q]
    col, oro = tono(Q, N, rg); r = radio(Q); J, W = pesos(Q, TRONCO + PATAS); F = flujo(Q); pon_escamas(M, Q, N, F, r*1.36*rg.uniform(.92, 1.14, len(Q)), col, J, W, alto=rg.uniform(.65, 1.05, len(Q)))
    for p, d, hu, L in G: garra(M, p, d, L, .112, hu)
    vientre(M, b, rg); D.n_esc = len(Q)
    import esmeralda_cabeza as ec, esmeralda_alas as ea, esmeralda_gemas as eg
    ec.cabeza(D, rg); ea.alas(D, rg); eg.gemas(D, np.random.default_rng(4) if fino.simple else rg)      # en el juego, las mismas esmeraldas en las tres mallas
    D.huesos = H; D.nombres = NOM; D.g = {k: M.junta(k) for k in M.g}; print('construido', {k: len(v['T']) for k, v in D.g.items()}, f'{time.time() - t0:.1f}s')
    return D

def vientre(M, b, rg):
    """Placas de calcita desde la garganta hasta media cola, montadas una sobre otra como tejas."""
    cen, tan, aba, an, pa = [], [], [], [], []
    for u in np.linspace(.985, -.07, 32): cen.append(CUE0 + CUED*CUEL*u); tan.append(-CUED); aba.append(V(0, -CUED[2], CUED[1])); an.append(.23 + .20*(1 - max(0, u)))
    for k, z in enumerate(np.linspace(1.80, -1.55, 23)):
        w = ss(1.9, 1.0, z); a = uni(mz(V(0, -.70, .72), V(0, -1, 0), w)); cen.append(V(0, mz(3.3, 2.95, w), z)); aba.append(a); tan.append(uni(V(0, -a[2], a[1]))); an.append(.45 - .15*ss(.2, -1.5, z))
    for u in np.linspace(.01, .80, 34): cen.append(COL0 + COLD*COLL*u); tan.append(COLD); aba.append(V(0, -1, .1)); an.append(.25*(1 - u)**.8 + .035)
    cen, tan, aba = map(np.array, (cen, tan, aba)); nk = 9
    # punto de la superficie en cada ángulo del abanico
    todo = []
    for c, t, a, w in zip(cen, tan, aba, an):
        f = []
        for s in np.linspace(-1, 1, nk):
            q = c + V(s*w, 0, 0); lo, hi = 0.0, 1.9
            d = uni(a + V(s*.35, 0, 0)); xs = np.linspace(0, 1.9, 60); v = b.valor(q + d*xs[:, None]); k = np.where(v > 0)[0]; k = k[0] if len(k) else 20; f.append((q + d*xs[k], d))
        hc = np.dot(f[nk//2][0] - c, a) + .03                                  # los bordes no bajan por las patas
        todo.append([(p - d*max(0, np.dot(p - c, a) - hc + .20*s*s*(w > .28))/max(.3, np.dot(d, a)), d) for (p, d), s in zip(f, np.linspace(-1, 1, nk))])
    for i in range(len(todo)):
        c0 = np.array([p for p, d in todo[i]]); d0 = np.array([d for p, d in todo[i]]); j = min(i + 1, len(todo) - 1); c1 = np.array([p for p, d in todo[j]]); paso = np.linalg.norm(c1[nk//2] - c0[nk//2]) if j > i else .15; t = uni(c1[nk//2] - c0[nk//2]) if j > i else tan[i]; s = np.abs(np.linspace(-1, 1, nk)); L = max(.12, min(paso*1.55, .44))
        arq = (1 - s**2.2)*.32*L; fil = [c0 - t*L*.30 - d0*.02, c0 + d0*(.030 + .012*(1 - s))[:, None], c0 + t*(L*.72 + arq)[:, None] + d0*(.052 + .030*(1 - s*s))[:, None], c0 + t*(L*1.02 + arq)[:, None] + d0*(.040 + .012*(1 - s))[:, None], c0 + t*(L*1.00 + arq)[:, None] - d0*.02]
        fil = [q - V(1, 0, 0)*0 for q in fil]; P = np.concatenate(fil); T, C = [], []; base = mz(CAL, CAL2, rg.uniform(0, .35))*rg.uniform(.9, 1.05)
        for a in range(4):
            for k in range(nk - 1):
                x, y, z_, w_ = a*nk + k, a*nk + k + 1, (a + 1)*nk + k + 1, (a + 1)*nk + k; T += [(x, y, z_), (x, z_, w_)]; e = abs((k + .5)/(nk - 1)*2 - 1); cc = mz(base, mz(CAL3, ESM, .5), ss(.55, 1.0, e))*(.72, .92, 1.08, .60)[a]; C += [cc*rg.uniform(.94, 1.04), cc*rg.uniform(.94, 1.04)]
        T = np.array(T); A, B, Cc = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        if np.sum(np.cross(B - A, Cc - A)*d0[nk//2]) < 0: T = T[:, ::-1]
        J, W = pesos(P, TRONCO, 2.6); M.pon('cuerpo', P, T, np.array(C), J, W)
