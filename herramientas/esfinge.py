"""Esfinge, el gato mago: boceto en 3D de los dos que uno juega, él y ella, con el estilo del ratón ladrón (prismas.py y placas.py).

Son los de hoy: piel rosada sin pelo, orejas enormes, ojos celestes y ceño; él de morado con oro y un cubo de fuego en el bastón, ella de lila y con el cubo rosado.
Un solo motivo manda en todo lo que llevan: el ojo de pupila de raya.

  python3 herramientas/esfinge.py salida.glb [--quien=el|ella] [--pose=quieto] [--luz=90] [--sin=arma,capucha]

La piel es una malla que se dobla (no piezas pegadas): se esculpe en reposo y la postura la dobla mezclando huesos, como lo hace el juego. Las arrugas son
pliegues montados encima, que son lo que tapa las uniones. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la del bastón).
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
def _copia(archivo, nombre):
    sp = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); sys.modules[nombre] = q; sp.loader.exec_module(q); return q
E = _copia('maine_coon', 'maine_coon_del_esfinge')
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, aro, disco, tela, costura
from gallo_espartano import polar, tabla, alrededor, gau
from raton_ladron_huesos import pie, mano as man
from escultura import Masa, elip, cono, malla, ruido
from bipedo import Bipedo

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Esfinge'
GESTO = {}
EJES_MANO, EJE_OJO = {}, {}
def tonos(letra, *h):
    for i, c in enumerate(h): globals()[f'{letra}{i}'] = rgb(c)
tonos('G', '#fff3ae', '#ffd25c', '#dd9b30', '#8c581b')                                                                  # oro
tonos('U', '#5a3a4c', '#2f1a2a', '#150a16')                                                                             # tizón ciruela: delineado, pupila
tonos('T', '#b8fff2', '#4fdccf', '#1f9aa6', '#12606f')                                                                  # turquesa
tonos('L', '#c98a56', '#8f5836', '#5c3524', '#321b16')                                                                  # cuero
tonos('W', '#c4935a', '#93643a', '#653f25', '#3d2417')                                                                  # madera del bastón
tonos('I', '#fffdf4', '#f6ecd6', '#dccbac', '#b19a7c')                                                                  # lino
BLANCO = rgb('#fffaf4')

# ------------------------------------------------------------------------------ quién: medidas y colores de cada uno
S = {}
def sexo(q):
    """Pone las medidas y los colores de él o de ella. Lo demás del archivo lee de aquí."""
    S.clear(); S['ella'] = ella = q == 'ella'; S['q'] = q; g = globals()
    if not ella:
        tonos('K', '#ffdccb', '#f6bca8', '#e2978c', '#bd6d72', '#834257', '#4c2338')                                    # piel: durazno, rosa, malva
        tonos('M', '#a672ee', '#6f3cc4', '#4d2593', '#321763', '#1b0c3b')                                               # la túnica morada
        S.update(HC=V(0, 1.795, .095), HOMBRO=V(.292, 1.322, -.005), CODO=V(.492, 1.078, -.055), MUNECA=V(.628, .832, .070), INGLE=V(.138, .785, -.010), RODILLA=V(.182, .475, .055), TOBILLO=V(.196, .160, -.035), PLANTA=V(.200, .045, .110),
                 brazo=1.0, cabeza=(1.0, 1.0, 1.0), oreja=1.0, ojo=1.0)
        S['tronco'] = [(.655, -.012, .012, .012, .012), (.662, -.012, .085, .085, .085), (.700, -.012, .176, .156, .164), (.770, -.012, .214, .190, .200), (.850, -.008, .212, .200, .190), (.930, .002, .206, .210, .172), (1.010, .012, .210, .220, .170), (1.095, .016, .230, .222, .186), (1.185, .012, .254, .212, .206), (1.265, .004, .254, .188, .208), (1.330, -.002, .218, .154, .188), (1.385, .000, .166, .130, .158), (1.440, .008, .134, .118, .134), (1.500, .020, .121, .112, .126), (1.560, .034, .118, .110, .123), (1.620, .046, .116, .108, .121)]
    else:
        tonos('K', '#ffe6da', '#fcc7b6', '#eba195', '#c97381', '#8f4765', '#552742')
        tonos('M', '#efa8f0', '#c763cf', '#94409f', '#642672', '#371343')
        S.update(HC=V(0, 1.790, .092), HOMBRO=V(.258, 1.318, -.005), CODO=V(.446, 1.070, -.055), MUNECA=V(.572, .828, .070), INGLE=V(.140, .785, -.010), RODILLA=V(.176, .478, .055), TOBILLO=V(.186, .160, -.035), PLANTA=V(.190, .045, .110),
                 brazo=.90, cabeza=(.955, .985, .97), oreja=1.05, ojo=1.07)
        S['tronco'] = [(.655, -.012, .012, .012, .012), (.662, -.012, .085, .085, .085), (.700, -.012, .190, .158, .170), (.770, -.012, .240, .194, .210), (.850, -.008, .228, .198, .198), (.930, .002, .200, .196, .172), (1.010, .012, .194, .200, .164), (1.095, .016, .204, .198, .174), (1.185, .012, .216, .186, .186), (1.265, .006, .214, .166, .186), (1.330, .000, .184, .140, .168), (1.385, .000, .138, .118, .140), (1.440, .010, .108, .101, .117), (1.500, .022, .098, .095, .109), (1.560, .036, .096, .094, .107), (1.620, .048, .095, .092, .105)]
    S['P_T'] = tabla(S['tronco'], 2.15)
sexo('el')


def materiales(m):
    E.materiales(m)
    m.material('Piel', (.60, .60, .60), rug=.55)
    m.material('PielLuz', (.52, .50, .50), emis=(.20, .060, .045), fuerza=1.0, rug=.6)                                 # la oreja, que deja pasar la luz
    m.material('Tela', (.56, .56, .56), rug=.9)
    m.material('Iris', (.01, .06, .10), emis=(.006, .20, .46), fuerza=1.0, rug=.4)
    m.material('IrisMedio', (.01, .08, .10), emis=(.02, .56, .80), fuerza=1.05, rug=.4)
    m.material('IrisLuz', (.04, .10, .10), emis=(.30, 1.0, .94), fuerza=1.10, rug=.4)
    if S['ella']: brasa = ((1.0, .045, .32), (1.0, .20, .62), (1.0, .72, .90))
    else: brasa = ((1.0, .085, .006), (1.0, .34, .02), (1.0, .80, .30))
    for n, c, f in zip(('Fuego', 'Chispa', 'Sol'), brasa, (1.30, 1.35, 1.45)): m.material(n, (.10, .05, .03), emis=c, fuerza=f, rug=.6)
    m.material('Gema', (.04, .10, .12), emis=(.03, .62, .66), fuerza=.9, rug=.2)
    m.material('Escrito', (.10, .08, .02), emis=(1.0, .62, .16), fuerza=.9, rug=.4)
    m.material('Hielo', (.10, .14, .18), emis=(.20, .66, 1.0), fuerza=1.05, rug=.3)
    m.material('HieloLuz', (.12, .16, .18), emis=(.66, .94, 1.0), fuerza=1.2, rug=.3)
    m.material('Rayo', (.10, .10, .04), emis=(1.0, .84, .20), fuerza=1.4, rug=.3)
    m.material('RayoLuz', (.10, .10, .10), emis=(1.0, .98, .86), fuerza=1.6, rug=.3)
LUCES = ('Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'Brillo', 'Filo', 'Fuego', 'Chispa', 'Sol', 'Ambar', 'Hojas', 'Gema', 'Escrito', 'Hielo', 'HieloLuz', 'Rayo', 'RayoLuz')


# ------------------------------------------------------------------------------ la piel
def rampa(k):
    k = min(1.0, max(0.0, k))*4; i = min(3, int(k)); return mz((K4, K3, K2, K1, K0)[i], (K4, K3, K2, K1, K0)[i + 1], k - i)
def piel(c, n, mas=0.0, mancha=1.0):
    """El color de la piel en un punto: claro arriba, malva abajo, y unas manchas grandes y suaves, que en el lomo son más oscuras."""
    k = .70 + .24*n[1] + .07*n[2] + mas
    if mancha > 0: k -= mancha*(.10 + .10*max(0, -n[2]))*suave((ruido(c, 4.2, 3) - .50)*5)
    return rampa(k)
def de_piel(mas=0.0, mancha=1.0): return lambda u, k, c, n: piel(c, n, mas, mancha)

def pliegue(m, pts, w, h, baja, mas=0.0, perf=None, mat='Piel', hondo=.75):
    """Un rollito de piel que cae hacia `baja` (dirección, o función del punto): lomo claro que nace liso y termina en un surco oscuro. pts: [(punto, normal)]."""
    P = [q for q in pts if q is not None]; N = len(P)
    if N < 3: return
    secs = []
    for i, (p, n) in enumerate(P):
        d = uni(P[min(i + 1, N - 1)][0] - P[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); b = baja(p) if callable(baja) else baja; s = s if np.dot(s, b) > 0 else -s; u = i/(N - 1); f = max(.02, perf(u) if perf else math.sin(math.pi*min(1, .06 + .88*u))**.75)
        secs.append(np.array([p - s*w*f - n*.003, p - s*w*.42*f + n*h*.70*f, p + s*w*.10*f + n*h*f, p + s*w*.40*f + n*h*.52*f, p + s*w*.56*f - n*.005, p - n*.012]))
    def col(u, k, c, n):
        if k == 0: return piel(c, n, mas + .02, .6)
        if k == 1: return piel(c, n, mas + .10, .4)
        if k == 2: return mz(piel(c, n, mas, .4), K3, .22*hondo)
        return mz(piel(c, n, mas, 0), K4, hondo)
    m.loft(secs, col, mat, (True, True), jit=.02, jit_p=.0)

def suelda(J, d, e, ancho):
    """Peso del hueso de después de la coyuntura J, para una piel que viene por d y sigue por e."""
    b = uni(uni(d) + uni(e)); return lambda P: np.array([suave(x) for x in ((P - J) @ b)/(2*ancho) + .5])

def pesos_tronco(P):
    y = P[:, 1]; s = lambda c, a: np.array([suave(q) for q in (y - c)/(2*a) + .5]); t, cu, ca = s(.930, .085), s(1.445, .060), s(1.610, .045); w = np.stack([1 - t, t*(1 - cu), t*cu*(1 - ca), t*cu*ca], 1); return ['Cadera', 'Torso', 'Cuello', 'Cabeza'], w


# ------------------------------------------------------------------------------ la cabeza: una cuña de pómulos altos
def h_(x, y, z): return S['HC'] + V(x, y, z)*np.array(S['cabeza'])
def lomo(k, c, n, x0=0.0):
    """La espalda más oscura que el frente, de la coronilla a la cola: se va apagando hacia los costados, sin borde."""
    return mz(k, mz(K3, K4, .22), (.50 if not S['ella'] else .38)*suave((-n[2] - .05)/.75)*gau(abs(c[0] - x0), 0, .105))
def cabeza_masa():
    c = S['HC']; f = np.array(S['cabeza']); e = lambda x, y, z, a, b, d: elip(c + np.array((x, y, z))*f, np.array((a, b, d))*f); k = lambda a, b, ra, rb: cono(c + np.array(a)*f, c + np.array(b)*f, ra, rb); L = [(e(0, .040, -.050, .292, .236, .262), 0), (e(0, .064, .085, .232, .176, .190), .10)]
    for sg in (1, -1): L += [(e(sg*.196, -.030, .098, .112, .080, .120), .09), (e(sg*.128, -.118, .055, .118, .082, .140), .09)]
    L += [(k((0, .075, .215), (0, -.020, .322), .082, .064), .07), (e(0, -.110, .200, .120, .075, .120), .08)]
    for sg in (1, -1): L += [(e(sg*.064, -.092, .306, .080, .061, .074), .055)]
    L += [(e(0, -.164, .260, .066, .046, .066), .060), (k((0, -.140, .02), (0, -.250, -.010), .135, .120), .09)]
    return Masa(*L)

def cabeza(m):
    """Los anillos nacen en la nariz y se van abriendo como abanico por la coronilla hasta la nuca: así no queda una estrella de triángulos en la cabeza pelada."""
    M_ = S['masa'] = cabeza_masa(); f = np.array(S['cabeza']); m.pieza('Cabeza', (0, 1.560, .050), 'Cuello'); N = 44; filas = []
    G_ = [(.372, -.070, 0), (.352, -.070, 0), (.326, -.069, 0), (.298, -.066, 0), (.268, -.058, 0), (.236, -.047, 2), (.202, -.036, 3), (.166, -.025, 5), (.130, -.017, 8), (.095, -.012, 11)] + [(.060 - .080*suave(t), -.014 - .150*t, 16 + 80*t) for t in np.linspace(0, 1, 13)] + [(-.018, -.205, 96)]
    for z, y, al in G_:
        a = math.radians(al); up = V(0, math.cos(a), -math.sin(a)); C = h_(0, y, z); D = np.array([X*math.sin(t) + up*math.cos(t) for t in (2*math.pi*(j + .5)/N for j in range(N))]); filas.append(M_.rayo(C, D, .50))
    P = np.array(filas); P[0] = P[0].mean(0) + (P[0] - P[0].mean(0))*.9; ref = S['HC'] + V(0, -.02, .02)
    for _ in range(6):                                                                                                  # el surco entre el hocico y la mejilla, sin arrugones
        Q = (np.roll(P, 1, 1) + np.roll(P, -1, 1))*.25; Q[1:-1] += (P[:-2] + P[2:])*.25; w = np.zeros(len(P)); w[2:13] = (.25, .55, .75, .85, .85, .85, .75, .6, .45, .3, .15); P[1:-1] = P[1:-1]*(1 - w[1:-1, None, None]) + Q[1:-1]*w[1:-1, None, None]
    def col(c, n, u, v):
        q = (c - S['HC'])/f; k = piel(c, n, 0, .8); hocico = suave((q[2] - .20)/.10)*suave((-.02 - q[1])/.05); k = mz(k, mz(K1, K0, .5 + .5*max(0, n[1])), .75*hocico)
        s = suave((q[1] - .10)/.16)*suave((.10 - q[2])/.2); k = mz(k, K3, .20*s); return lomo(k, c, n, S['HC'][0])                                        # la coronilla, apenas más oscura
    malla(m, P, col, 'Piel', cv=True, ref=ref, jit=.022); p = P[0]; m.loft([p, p - Z*.01], K1, 'Piel', jit=.02)

def en_cara(m, az, el, sube=0.0):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); O = S['HC'] + V(0, -.010, .020); p = S['masa'].rayo(O, d, .55); return p + S['masa'].normal(p[None])[0]*sube, S['masa'].normal(p[None])[0]
def cara(m, L, n=5): return [en_cara(m, a, e) for a, e in linea(L, n=n)]
def recta(m, x, y): p = S['masa'].rayo(h_(x, y, 0), Z, .60); return p, S['masa'].normal(p[None])[0]                      # mirando la cara de frente

def boca(m):
    """Cerrada, con la comisura que sube más de un lado: seguro de lo que sabe."""
    m.en('Cabeza'); so = GESTO.get('sonrisa', {1: .020, -1: .004} if not S['ella'] else {1: .026, -1: .020})
    m.trazo([recta(m, 0, y) for y in np.linspace(-.092, -.140, 6)], .0068, .0040, K4, 'Piel', lambda u: 1)
    for sg in (1, -1):
        s = so[sg]; L = [(0, -.138), (.022, -.150), (.050, -.156), (.080, -.150 + s*.5), (.106, -.136 + s), (.126, -.118 + s*1.5)]; P = [recta(m, sg*x, y) for x, y in linea(L, n=4)]; m.trazo(P, .0098, .0055, U1, 'Piel', lambda u: 1.0 - .70*max(0, u - .3)/.7)
        for i, (x, y) in enumerate(((.052, -.082), (.078, -.074), (.066, -.100), (.094, -.094), (.082, -.116))): p, n = recta(m, sg*x, y); m.gema(p, n, .0052, .0022, K4, 'Piel', n=5)                    # los poros de los bigotes
    if not S['ella'] or GESTO.get('colmillo'):                                                                          # la punta de un colmillo
        p, n = recta(m, .056, -.152); m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.7 + .004) for t in (2*math.pi*(q + .5)/6 for q in range(6))]) for y, w in ((-.008, .0120), (.010, .0110), (.030, .0055), (.040, .0006))], [BLANCO, BLANCO, BLANCO, BLANCO], 'Piel', jit=.02, jit_p=.01)

def nariz(m):
    m.pieza('Nariz', h_(0, -.050, .365), 'Cabeza'); q = lambda z, k, dy=0.0: np.array([h_(x*k, -.048 + (y*k) + dy, z) for x, y in ((.026, .022), (.044, .015), (.047, .002), (.029, -.016), (.010, -.030), (-.010, -.030), (-.029, -.016), (-.047, .002), (-.044, .015), (-.026, .022))]); a, b = rgb('#e77f86'), rgb('#ffb3ab')
    m.loft([q(.352, 1.05), q(.384, 1.0), q(.404, .82, .001), q(.412, .50, .003)], lambda u, k, c, n: mz(a, b, .85) if n[1] > .45 else (mz(a, b, .35) if n[1] > -.1 else mz(K4, a, .4)), 'Piel', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.015, -.056, .407), h_(sg*.029, -.050, .399), h_(sg*.039, -.041, .387)], [.0046, .0068, .0036], mz(U1, K4, .3), 'Piel', n=5, aplana=.6)
    m.gema(h_(-.015, -.030, .407), uni(V(-.2, .7, .8)), .009, .004, BLANCO, 'Brillo', n=6)

def ojo(m, sg):
    """Ojo de limón: grande, inclinado, celeste que brilla, con la pupila de raya. El delineado oscuro es de su piel."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*31, 6); n = uni(V(sg*.42, .06, 1)); R = .146*S['ojo']; c = p + n*.004 - n*(R - .030); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); an = GESTO.get('pupila', 9.5 if not S['ella'] else 12.0)
    def di(x, y): x, y = math.radians(x), math.radians(y); return n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=22, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                o.append(c + di(x, y)*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    k0 = .26 if not S['ella'] else .27
    def limon(k):
        A, B0, B1 = 41*k, 27*k, 22*k                                                                                    # medio largo, alto arriba, alto abajo
        def f(x, y): t = max(-1, min(1, x/A)); w = (1 - abs(t)**1.7); base = x*sg*k0; return x, max(-B1*w + base, min(B0*w + base, y + base))
        return f
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(46, R + .004, U2, 'Piel', anillos=(1, .9), corte=limon(1.15)); tapa(41, R + .009, V(1, 1, 1), 'Iris', corte=limon(1.0)); tapa(35, R + .0115, V(1, 1, 1), 'IrisMedio', (0, -2.0), ey=.90, corte=limon(.93)); tapa(25, R + .0135, V(1, 1, 1), 'IrisLuz', (0, -6.5), ex=1.15, ey=.70, corte=limon(.82))
    m.pieza('Pupila' + l, c, 'Cabeza'); al = 25; raya = lambda x, y: (max(-an*(1 - (abs(y)/al)**1.8), min(an*(1 - (abs(y)/al)**1.8), x)) - sg*3.0, y); tapa(al - 1, R + .0165, U2, 'Piel', ex=max(.7, an/22), anillos=(1, .75, .5, .25), corte=raya)
    tapa(7.0, R + .0215, BLANCO, 'Brillo', (-sg*3 + 9.5, 9.5), n_=9, anillos=(1, .5)); tapa(3.0, R + .0215, BLANCO, 'Brillo', (-sg*3 - 8.0, -9.0), n_=7, anillos=(1, .5))
    # el párpado: visera de piel que gira, con su pliegue
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018; filas = []
    def borde(x, e, k1, k2): xx = math.radians(x); y = math.radians(e - (.0042*x*x if e < 45 else .002*x*x) + x*sg*(.12 if e < 38 else .10 if e < 48 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); return c + d*rr*k1*k2, d
    for e, k1 in ((31, 1.014), (35, 1.020), (41, 1.014), (47, .996), (52, 1.006), (62, 1.000), (75, .975), (90, .93), (105, .86), (120, .72)): filas.append([borde(x, e, k1, k2) for x, k2 in ((-60, .74), (-52, .92), (-43, 1), (-32, 1), (-21, 1), (-10, 1), (0, 1), (10, 1), (21, 1), (32, 1), (43, 1), (52, .92), (60, .74))])
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .15 else mz(K3, K4, .35) if uu < .27 else K1 if uu < .37 else mz(K3, K4, .5) if uu < .46 else piel(cc, nor, .04, .5), 'Piel', jit=.03)
    if S['ella']:
        for x, L, w, a in ((30, .070, .0100, .20), (40, .088, .0115, .45), (49, .084, .0105, .80)): q, d = borde(sg*x, 32, 1.02, 1 if x < 48 else .95); m.mechon(q - d*.006, uni(d*.55 + s*sg*(.35 + a*.6) + u*(.75 - a*.25)), L, w, .0075, U1, U2, arriba=d, dobla=u*.35, quilla=.7, mat='Piel', perfil=((0, .9), (.4, .8), (.75, .45), (1, 0)), jit=0, jit_p=0)
    # el delineado: una raya de su piel que se va hacia la sien, y otra corta que baja
    m.en('Cabeza'); q = [(c + di(x, -22.5*(1 - abs(x/42)**1.7) + x*sg*k0)*(R + .003), di(x, -20)) for x in np.linspace(-41, 41, 13)]; m.trazo(q, .0165, .010, U1, 'Piel', lambda w: .55 + .45*math.sin(math.pi*w))
    L_ = [(50, 13), (57, 16), (65, 20), (73, 27)] if S['ella'] else [(50, 13), (55, 15), (60, 17), (65, 19)]
    m.trazo([en_cara(m, sg*a, e) for a, e in linea(L_, n=3)], .0190 if not S['ella'] else .0170, .012, U1, 'Piel', lambda w: 1.0 - .90*w)

def cerrado(m, sg):
    """El ojo cerrado de concentrarse: la piel baja entera y queda la línea del delineado."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    di = lambda x, y: s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x))
    t = [[(c + di(x, y)*(R + .012), di(x, y)) for x in np.linspace(-43, 43, 12)] for y in np.linspace(40, -30, 9)]; tela(m, t, .004, lambda uu, v, cc, nn: piel(cc, nn, .06, .5), 'Piel', jit=.03)
    m.tubo([c + di(x, -13*(1 - (x/40)**2) + x*sg*.26)*(R + .020) for x in np.linspace(-39, 39, 13)], [.005 + .010*math.sin(math.pi*(i + .6)/13.2) for i in range(13)], U1, 'Piel', n=6, jit=0)
    if S['ella']:
        for x, a in ((24, .25), (32, .5), (39, .8)): d = di(sg*x, -13*(1 - (x/40)**2) + x*.26); m.mechon(c + d*(R + .018), uni(s*sg*(.6 + a*.5) - u*(.75 - a*.6) + d*.25), .070, .0100, .0075, U1, U2, arriba=d, dobla=u*.3, quilla=.7, mat='Piel', jit=0, jit_p=0)

def ceja(m, sg):
    """No tiene cejas: tiene un rollo de piel oscura sobre cada ojo, y con eso frunce el ceño."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Ceja' + l, en_cara(m, sg*31, 42)[0], 'Cabeza'); ella = S['ella']
    L = [(8, 24), (15, 33), (26, 40), (40, 42), (54, 37)] if not ella else [(11, 33), (19, 41), (30, 46), (43, 46), (55, 40)]; w, h = (.034, .030) if not ella else (.022, .017); P = [(p + n*(.006 if not ella else .010), n) for p, n in (en_cara(m, sg*a, e) for a, e in linea(L, n=4))]; N = len(P); secs = []
    for i, (p, n) in enumerate(P):
        d = uni(P[min(i + 1, N - 1)][0] - P[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); s = s if s[1] < 0 else -s; u = i/(N - 1); f = max(.05, (1 - u)**.55 if u > .3 else .80 + .66*u*.6); secs.append(np.array([p - s*w*f - n*.008, p - s*w*.45*f + n*h*.75*f, p + s*w*.05*f + n*h*f, p + s*w*.42*f + n*h*.6*f, p + s*w*.60*f - n*.006]))
    m.loft(secs, lambda u, k, c, n: mz(K3, K2, .5) if k == 0 else mz(K3, K4, .15) if k == 1 else mz(K4, K3, .35), 'Piel', jit=.03)

def arrugas_cara(m):
    m.en('Cabeza'); ab = V(0, -1, 0); ella = S['ella']; k = 1.0 if not ella else .72
    for j, (e0, e1, W) in enumerate(((40, 47, 34), (52, 60, 40), (65, 73, 44), (80, 86, 46))[:4 if not ella else 3]): pliegue(m, cara(m, [(-W, e1 - 6), (-W*.55, e1), (-W*.2, e0 + 2), (0, e0 - 2), (W*.2, e0 + 2), (W*.55, e1), (W, e1 - 6)], 4), .034*k, .0085*k, ab, hondo=.6)                    # la frente: en V, como si siempre estuviera pensando
    for sg in (1, -1):
        pliegue(m, cara(m, [(sg*5, 20), (sg*6, 29), (sg*8, 38)], 5), .024*k, .009*k, V(-sg, 0, 0))                       # las dos del entrecejo
        for j, (a0, e0, a1, e1) in enumerate(((72, 20, 78, -30),)): pliegue(m, cara(m, [(sg*a0, e0), (sg*(a0 + 9), (e0 + e1)/2 + 6), (sg*a1, e1)], 7), .046*k, .0080*k, V(sg*.2, 0, -1), hondo=.45)                # detrás del pómulo

def bigotes(m):
    """Pocos, cortos y crespos: a un esfinge apenas le salen."""
    m.en('Cabeza')
    for sg in (1, -1):
        for x, y, a, b, L, r in ((.094, -.076, .30, -.6, .20, .5), (.100, -.096, .05, .9, .24, -.4), (.092, -.114, -.25, .5, .19, .6)):
            p, n = recta(m, sg*x, y); q = [p + V(sg*L*t, L*(a*t + .10*math.sin(t*5*abs(b) + b)*t), -.10*L*t + r*.10*L*math.sin(t*4)*t) for t in np.linspace(0, 1, 9)]; m.tubo(q, [.0042*(1 - t)**.6 + .0007 for t in np.linspace(0, 1, 9)], BLANCO, 'Piel', n=4, jit=0)
        p, n = en_cara(m, sg*28, 47); L = .16; m.tubo([p + n*.01 + V(sg*L*.55*t, L*(.95*t - .25*t*t), L*.35*t - L*.5*t*t + .02*math.sin(t*6)*t) for t in np.linspace(0, 1, 8)], [.0036*(1 - t)**.6 + .0006 for t in np.linspace(0, 1, 8)], BLANCO, 'Piel', n=4, jit=0)

def oreja(m, sg):
    """Enorme, como una vela: por fuera de piel, por dentro rosada y con las venas a contraluz."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; b = h_(sg*.182, .150, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*(.46 if not ella else .40), 1, -.05)); N = V(sg*.34, .04, 1); N = uni(N - U*np.dot(N, U)); W_ = np.cross(U, N)*sg; H_ = .500*S['oreja']; kw = 1.0 if not ella else .93
    fo = ((-.16, .118), (0, .150), (.12, .168), (.26, .170), (.42, .152), (.58, .121), (.74, .081), (.88, .042), (1.0, .004)); an = lambda t: kw*float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 13; xs = np.linspace(-1, 1, K)
    corre = lambda t: .030*math.sin(math.pi*max(0, t))*0 + (.052 if ella else .034)*t*t
    def pt(t, x, k): w = an(t); hondo = (.070*(x*x) - .046)*min(1, w/.07); return b + U*H_*t + W_*(w*x + corre(t)) + N*(hondo + k - (.075 if not ella else .062)*t*t)
    ts = (-.16, -.05, .07, .19, .31, .43, .55, .67, .79, .90, 1.0)
    gr = lambda t: .046*max(0, 1 - max(0, t))**1.2 + .007
    m.loft([np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -gr(t)*(1 - x*x)**.8 - .002) for x in xs[::-1][1:-1]]) for t in ts], lambda u, k, c, n: mz(piel(c, n, .02, 1.0), K3, .55*suave((u - .55)/.45)) if np.dot(n, N) < .25 else K2, 'Piel', jit=.03)
    den = [[(pt(t, x*.90, .006), N) for x in xs] for t in (-.04, .07, .19, .31, .43, .55, .67, .79, .90, .965)]; a, z = rgb('#ffb39a'), rgb('#e0676f')
    tela(m, den, .003, lambda u, v, c, n: mz(mz(K4, z, .4 + .6*suave(u/.28)), a, suave((u - .12)/.5)*(.35 + .65*abs(2*v - 1)**1.2)), 'PielLuz', jit=.03)
    sup = lambda t, x: (pt(t, x*.90, .0095), N)                                                                         # las venas
    for x0, x1, x2, t1 in ((-.10, -.35, -.55, .74), (.05, .02, .10, .86), (.20, .42, .58, .66)): m.trazo([sup(t, float(np.interp(t, (0, t1*.45, t1), (x0, x1, x2)))) for t in np.linspace(.04, t1, 9)], .0085, .0045, mz(z, K3, .55), 'Piel', lambda w: 1 - .85*w)
    for t0, x0, t1, x1 in ((.30, -.28, .48, -.70), (.36, .04, .58, -.18), (.34, .30, .52, .10), (.42, .46, .52, .78)): m.trazo([sup(t0 + (t1 - t0)*q, x0 + (x1 - x0)*q) for q in np.linspace(0, 1, 5)], .0055, .0035, mz(z, K3, .5), 'Piel', lambda w: 1 - .85*w)
    canto = [pt(t, x, .002) for t, x in [(t, -1) for t in np.linspace(-.02, .985, 14)] + [(t, 1) for t in np.linspace(.985, -.02, 14)]]; m.tubo(canto, [.0135]*len(canto), lambda u, k, c, n: mz(K1, K0, .5 + .4*n[1]), 'Piel', n=5, jit=.02)          # el borde, doblado
    for j, (t, x0, x1) in enumerate(((.02, -.8, .4), (.10, -.95, -.1))): pliegue(m, [(pt(t + .05*math.sin(math.pi*q), x0 + (x1 - x0)*q, -gr(t)*(1 - (x0 + (x1 - x0)*q)**2)**.8 - .004), -N) for q in np.linspace(0, 1, 9)], .034, .014, V(0, -1, 0))         # por detrás, donde nace
    q = pt(.16, sg*-1.0 if False else -1.0, .0); S['borde_' + l] = (pt, U, N, W_); return b


# ------------------------------------------------------------------------------ cuerpo: tronco, brazos y piernas que se funden en una sola piel
def rollo(t, w, h, g0=0.0, abre=180.0, sube=0.0, hondo=.55):
    """Un pliegue que es parte de la malla: en t nace liso, engorda en w y cae en un surco. g0 y abre: de qué lado y hasta dónde da la vuelta; sube: cuánto se corre hacia los costados."""
    def A(g): d = abs(((g - g0 + 180) % 360) - 180); return 1.0 if abre >= 180 else 1 - suave((d/abre - .25)/.75)
    def corre(g): d = ((g - g0 + 180) % 360) - 180; return -sube*(1 - math.cos(math.radians(d)))*.5
    def alto(x): return h*(suave(x + 1)**1.3 if x < 0 else float(np.interp(x, (0, .14, .30, .55, .9), (1, .80, -.32, -.10, 0))) if x < .9 else 0.0) if x > -1 else 0.0
    def surco(x): return hondo*float(np.interp(x, (.02, .16, .34, .50, .8), (0, 1, .85, .25, 0)))
    return dict(t=t, w=w, A=A, corre=corre, alto=alto, surco=surco)

class Tramo:
    """Un hueso con carne: la línea que pasa por las coyunturas, redondeada en los codos, y su medida en cada punto y de cada lado."""
    def __init__(s, pts, radios, K=60):
        P = [np.asarray(p, float) for p in pts]; L = [0.0]
        for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
        s.T = T_ = L[-1]; s.L = L; cu = lambda x: next(mz(P[i], P[i + 1], (x - L[i])/(L[i + 1] - L[i])) for i in range(len(P) - 1) if x <= L[i + 1] + 1e-9)
        su = lambda x: sum(w*cu(min(T_, max(0, x + d))) for w, d in ((.2, -.045), (.2, -.022), (.2, 0), (.2, .022), (.2, .045))); s.K, s.C = K, np.array([su(T_*i/K) for i in range(K + 1)]); N0 = V(0, .1, 1); s.M = []; s.r = radios
        for i, c in enumerate(s.C): d = uni(s.C[min(K, i + 1)] - s.C[max(0, i - 1)]); Sx, Nx = marco(d, N0); N0 = Nx; s.M.append((c, d, Sx, Nx))
        s.R = np.array([np.mean([radios(i/K, g) for g in range(0, 360, 45)]) for i in range(K + 1)])
    def __call__(s, t, g, mas=0.0):
        x = min(1, max(0, t))*s.K; i = min(s.K - 1, int(x)); f = x - i; (a, _, S0, N0), (b, _, S1, N1) = s.M[i], s.M[i + 1]; c = mz(a, b, f); u, n = uni(mz(S0, S1, f)), uni(mz(N0, N1, f)); e = u*math.sin(math.radians(g)) + n*math.cos(math.radians(g)); return c + e*(s.r(t, g) + mas), e
    def lejos(s, P): D = np.linalg.norm(P[:, None] - s.C[None], axis=2) - s.R[None]; i = D.argmin(1); e = P - s.C[i]; return D[np.arange(len(P)), i], e/np.maximum(1e-9, np.linalg.norm(e, axis=1, keepdims=True))

class Tronco:
    def __init__(s, T, p=2.15):
        s.ys = np.linspace(T[0][0], T[-1][0], 300); s.G = np.array([curva([(q[0], q[1:]) for q in T], y) for y in s.ys]); s.p = p
    def lejos(s, P):
        z, a, f, b = (np.interp(P[:, 1], s.ys, s.G[:, i]) for i in range(4)); e = np.stack([P[:, 0], np.zeros(len(P)), P[:, 2] - z], 1); rho = np.maximum(1e-9, np.linalg.norm(e, axis=1)); e = e/rho[:, None]
        r = ((np.abs(e[:, 0])/a)**s.p + (np.abs(e[:, 2])/np.where(e[:, 2] >= 0, f, b))**s.p)**(-1/s.p); d = (rho - r)*.92; y = P[:, 1]; d = np.where(y < s.ys[0], np.hypot(np.maximum(d, 0), s.ys[0] - y), d); return d, e

def funde(P, N, partes):
    """Empuja hacia afuera los puntos que quedan cerca de otra parte, para que las dos superficies sean la misma en la unión: así no se ve dónde empieza el brazo."""
    P = P.copy()
    for q, k in partes:
        d, e = q.lejos(P); h = np.clip(.5 - .5*d/k, 0, 1); s = -(mz(np.zeros_like(d), d, h) - k*h*(1 - h)); s = np.where(d < -k*1.02, 0, s); u = N*(1 - h[:, None]) + e*h[:, None]; u /= np.maximum(1e-9, np.linalg.norm(u, axis=1, keepdims=True)); P = P + u*s[:, None]
    return P

def forrada(m, sup, ts, N, rollos, col, mat='Piel', jit=.018, fase=0.0, partes=()):
    """Malla de anillos sup(t, g) -> (punto, afuera) con los pliegues adentro: cada uno trae sus propios anillos, que siguen su curva."""
    q = [(t, None) for t in ts]
    for r in rollos: q = [(t, k) for t, k in q if k is not None or not (r['t'] - r['w']*1.02 < t < r['t'] + r['w']*.92)]
    for i, r in enumerate(rollos): q += [(r['t'] + r['w']*x, i) for x in (-1, -.52, 0, .15, .32, .9)]
    q.sort(key=lambda z: z[0]); q = [z for i, z in enumerate(q) if i == 0 or z[0] - q[i - 1][0] > 1e-4]; F, Q = [], []
    corr = lambda t, g: sum(r['corre'](g)*max(0, 1 - abs(t - r['t'])/(r['w']*2.2)) for r in rollos)
    for i, (t, _) in enumerate(q):
        f, u = [], []
        for j in range(N): g = 360*(j + fase + .5*(i % 2))/N; p, n = sup(min(ts[-1], max(ts[0], t + corr(t, g))), g); f.append(p + n*sum(r['alto']((t - r['t'])/r['w'])*r['A'](g) for r in rollos)); u.append(n)
        F.append(f); Q.append(u)
    F, Q = np.array(F), np.array(Q)
    if partes: F = funde(F.reshape(-1, 3), Q.reshape(-1, 3), partes).reshape(F.shape)
    for i in range(len(q) - 1):
        tm = (q[i][0] + q[i + 1][0])/2; o = i % 2
        for j in range(N):
            k = (j + 1) % N; tri = (((i, j), (i, k), (i + 1, j)), ((i, k), (i + 1, k), (i + 1, j))) if not o else (((i, j), (i + 1, k), (i + 1, j)), ((i, j), (i, k), (i + 1, k)))
            for T_ in tri:
                p = np.array([F[a] for a in T_]); n = m._normal(p); l = np.linalg.norm(n)
                if l < 1e-10: continue
                n = n/l; fu = sum(Q[a] for a in T_); g = 360*(j + .5 + fase + .25)/N
                if np.dot(n, fu) < 0: p, n = p[::-1], -n
                c = col(p.mean(0), n, tm, g); h = max([0] + [r['surco']((tm - r['t'])/r['w'])*r['A'](g) for r in rollos]); m.cara(p, n, np.clip(mz(c, K4, h)*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
    return F

def arruga(m, sup, partes, pts, w, h, baja, hondo=.42):
    """Un pliegue corto que nace y muere liso sobre la piel ya fundida. pts: [(t, grados)] de punta a punta."""
    q = [sup(t, g) for t, g in linea(pts, n=5)]; P, N = np.array([a for a, _ in q]), np.array([b for _, b in q])
    if partes: P = funde(P, N, partes)
    pliegue(m, list(zip(P, N)), w, h, baja, hondo=hondo, perf=lambda u: math.sin(math.pi*min(1, max(0, .02 + .96*u)))**.9)

def cuero(c, n, t=0, g=0):
    """El color del cuerpo entero: el mismo en el tronco, los brazos y las piernas, así no se nota dónde cambia de malla. Más claro al frente, más rosado en las coyunturas."""
    f = suave((n[2] - .1)/.7)*suave((.30 - abs(c[0]))/.16)*suave((c[1] - .70)/.12)*suave((1.50 - c[1])/.2); k = mz(piel(c, n, .02, 1.0 - suave(n[2]*3)), K0, .34*f); r = max(gau(np.linalg.norm(c - S[q]*V(1 if c[0] > 0 else -1, 1, 1)), 0, w) for q, w in (('CODO', .085), ('RODILLA', .10), ('HOMBRO', .10))); k = mz(k, ROSA, .24*r); r = max(suave(1.15 - np.linalg.norm(c - S[q]*V(1 if c[0] > 0 else -1, 1, 1))/w) for q, w in (('MUNECA', .17), ('TOBILLO', .20))); k = mz(k, K0, .42*r); return lomo(k, c, n) if c[1] > .72 else k
ROSA = rgb('#e8847e')

def en_tronco(g, y): p = S['P_T'](g, y); q = [S['P_T'](g + a, y + b) for a, b in ((2, 0), (-2, 0), (0, .006), (0, -.006))]; n = uni(np.cross(q[0] - q[1], q[2] - q[3])); n = n if np.dot(n, p - S['P_T'].eje(y)) > 0 else -n; return p, n
def tronco(m):
    """De la cadera al cuello. Pliegues en el cuello, la axila y los costados; en el pecho y la panza, nada."""
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .800, -.010), NOMBRE); m.pieza('Torso', (0, .930, -.005), 'Cadera'); m.pieza('Pecho', (0, 1.180, .010), 'Torso'); m.pieza('Cuello', (0, 1.440, .010), 'Torso')
    m.pieza('PielTronco', (0, 0, 0), 'Cadera'); m.blandas['PielTronco'] = pesos_tronco; T = S['tronco']; ys = [q[0] for q in T]; ys = sorted(set(ys + [(a + b)/2 for a, b in zip(ys[2:-5], ys[3:-4])])); ella = S['ella']; k = 1.0 if not ella else .70; R = rollo
    ro = [R(-1.520, .034, .011*k, 0, 128, .050, .34), R(-1.458, .040, .012*k, 180, 132, -.050, .30)]                                  # el cuello: dos vueltas que caen hacia el pecho
    #  forma: (grados, alto, ancho en grados, ancho en alto, cuánto)
    F = [(sg*g, y, a, b, h) for sg in (1, -1) for g, y, a, b, h in ((32, 1.262, 24, .060, .016 if not ella else .010), (150, 1.255, 22, .075, .022), (24, 1.392, 20, .022, .010), (104, .770, 30, .060, .010))] + [(0, 1.250, 9, .070, -.012), (180, 1.18, 9, .16, -.012), (0, .985, 40, .085, .010)]
    def sup(t, g):
        y = -t; p, n = en_tronco(g % 360, y); h = 0.0
        for g0, y0, a, b, q in F: d = ((g - g0 + 180) % 360) - 180; h += q*math.exp(-(d/a)**2 - ((y - y0)/b)**2)
        d = abs((g % 360) - 180); h += .008*k*max(0, 1 - d/13)*suave((y - .90)/.1)*suave((1.40 - y)/.08)*max(0, math.sin(y*2*math.pi/.078)); return p + n*h, n                  # el espinazo, apenas
    forrada(m, sup, [-y for y in ys[::-1]], 30, ro, cuero, partes=[(q, k_) for q, k_ in S['partes']]); P = S['P_T']; y = ys[0]; m.cara(np.array([P(360*j/26, y) for j in range(26)])[::-1], V(0, -1, 0), K2, 'Piel')
    for sg in (1, -1):                                                                                                  # la axila y el costado, por atrás
        for pts, w, h in (([(-1.235, sg*108), (-1.215, sg*128), (-1.180, sg*150)], .030, .010), ([(-1.185, sg*104), (-1.165, sg*120), (-1.140, sg*136)], .024, .008), ([(-.960, sg*92), (-.940, sg*116), (-.945, sg*142)], .030, .010), ([(-.905, sg*104), (-.892, sg*124), (-.900, sg*146)], .026, .008)): arruga(m, sup, S['partes'], pts, w*(1.25 if not ella else 1.0), h*k*.62, V(0, -1, 0), hondo=.26)

def huesos_brazo(sg):
    H, C, W = (S[q]*V(sg, 1, 1) for q in ('HOMBRO', 'CODO', 'MUNECA')); e = uni(W - C); A0 = V(sg*.110, 1.318, -.006); L = [float(np.linalg.norm(b - a)) for a, b in ((A0, H), (H, C), (C, W))]; T_ = sum(L); tH, tC = L[0]/T_, (L[0] + L[1])/T_; k = S['brazo']; co = lambda g: math.cos(math.radians(g)); q = lambda x: tH + (tC - tH)*x; z = lambda x: tC + (1 - tC)*x
    X_ = (0, tH*.6, q(.10), q(.35), q(.62), q(.88), tC, z(.22), z(.55), z(.82), 1.0); Q = (.070, .092, .096, .088, .076, .065, .068, .076, .064, .050, .049)
    r = lambda t, g: k*float(np.interp(t, X_, Q))*(1 + .10*gau(t, q(.45), .09)*max(0, co(g)) + .09*gau(t, q(.40), .10)*max(0, -co(g)) + .16*gau(t, tC, .030)*max(0, -co(g))**2)
    return Tramo((A0, H, C, W + e*.012), r), tH, tC, (H, C, W, e, A0)
def huesos_pierna(sg):
    H, R_, K_ = (S[q]*V(sg, 1, 1) for q in ('INGLE', 'RODILLA', 'TOBILLO')); e = uni(K_ - R_); A0 = H + V(-sg*.030, .060, .0); L = [float(np.linalg.norm(b - a)) for a, b in ((A0, H), (H, R_), (R_, K_))]; T_ = sum(L); tH, tR = L[0]/T_, (L[0] + L[1])/T_; k = 1.0 if not S['ella'] else .97; co = lambda g: math.cos(math.radians(g)); q = lambda x: tH + (tR - tH)*x; z = lambda x: tR + (1 - tR)*x
    X_ = (0, tH, q(.22), q(.50), q(.78), tR, z(.24), z(.50), z(.78), 1.0); Q = (.096, .126, .130, .116, .094, .080, .080, .070, .057, .056)
    r = lambda t, g: k*float(np.interp(t, X_, Q))*(1 + .13*gau(t, q(.30), .12)*max(0, -co(g)) + .10*gau(t, q(.45), .13)*max(0, co(g)) + .26*gau(t, z(.24), .085)*max(0, -co(g)) + .15*gau(t, tR, .035)*max(0, co(g))**2)
    return Tramo((A0, H, R_, K_ + e*.02), r), tH, tR, (H, R_, K_, e, A0)
def huesos():
    """Las partes que se funden con el tronco. Se arman antes que las mallas."""
    S['H'] = {}
    for sg, l in ((1, 'D'), (-1, 'I')): S['H']['b' + l] = huesos_brazo(sg); S['H']['p' + l] = huesos_pierna(sg)
    S['T'] = Tronco(S['tronco']); S['partes'] = [(S['H'][q][0], .075 if q[0] == 'b' else .070) for q in ('bD', 'bI', 'pD', 'pI')]

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; tr, tH, tC, (H, C, W, e, A0) = S['H']['b' + l]; d = uni(C - H); kk = 1.0 if not S['ella'] else .70; R = rollo
    m.pieza('Hombro' + l, (sg*.120, 1.340, .000), 'Torso'); m.pieza('Brazo' + l, H, 'Hombro' + l); m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.pieza('Mano' + l, W, 'Antebrazo' + l); we = suelda(C, d, e, .050); wh = suelda(H + V(-sg*.02, 0, 0), uni(H - A0), d, .060)
    def pesos(P): a, b = wh(P), we(P); return ['Torso', 'Brazo' + l, 'Antebrazo' + l], np.stack([(1 - a), a*(1 - b), a*b], 1)
    n = 'PielBrazo' + l; m.pieza(n, (0, 0, 0), 'Brazo' + l); m.blandas[n] = pesos; forrada(m, tr, [i/18 for i in range(19)], 16, [], cuero, fase=.5, partes=[(S['T'], .075)]); S['brazo_' + l] = (tr, tH, tC); mano(m, sg, W, e)
    m.en(n)
    for pts, w, h in (([(tC + .004, -58), (tC + .014, 0), (tC + .004, 58)], .017, .0060), ([(.940, 100), (.930, 180), (.945, 270)], .017, .0065)): arruga(m, tr, None, pts, w*1.15, h*kk*.80, e, hondo=.34)

AGARRE = lambda W, d, n: W + d*.100 + n*.060
def mano(m, sg, W, d):
    """Mano de mago: palma angosta, tres dedos largos que terminan en yema y pulgar, con nudillos arrugados y uñas cortas."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); k = .96 if not S['ella'] else .86; c0 = lambda c, q: mz(piel(c, q, .10, .3), K0, .35)
    m.en('Mano' + l); b = lambda t, hs, hn: ovalo(W + d*t*k, s, n, hs*k, hn*k, n=14, p=2.7, fase=.5); m.loft([b(-.030, .050, .046), b(.006, .058, .046), (b(.050, .078, .050)), b(.092, .084, .046), b(.118, .076, .036)], lambda u, q, c, nn: mz(K1, K2, .3) if np.dot(nn, n) > .6 else c0(c, nn), 'Piel', jit=.03)
    for x, t, r in ((0, .040, .032), (.046, .090, .022), (0, .098, .023), (-.046, .090, .022)): bola(m, W + d*t*k + s*x*k + n*.042*k, (r*k, r*.85*k, .014*k), rgb('#e98a8c'), 'Piel', n=8, eje=n, jit=.03)
    for x in (-.046, 0, .046): pliegue(m, [(W + d*(.100 + .004*math.cos(j))*k + s*(x + j*.0105)*k - n*(.044 - .0016*j*j)*k, -n) for j in range(-2, 3)], .018*k, .010*k, d, hondo=.5)                                          # nudillos
    A = W + d*.108*k; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(12)
    def tramo(p, a, L, r0, r1, gordo=0.0):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); nn = nn if np.dot(nn, n) > 0 else -nn; m.loft([ovalo(p + dd*L*t, s, nn, (r0*(1 - t) + r1*t + gordo*gau(t, .55, .3))*f, (r0*(1 - t) + r1*t + gordo*gau(t, .55, .3))*f, n=9, p=2.2, fase=.5) for t, f in ((-.10, .78), (.06, 1.0), (.35, .97), (.75, .97), (.95, .90), (1.06, .60))], lambda u, q, c, nr: mz(K1, K2, .35) if np.dot(nr, n) > .55 else c0(c, nr), 'Piel', jit=.03); return p + dd*L, dd, nn
    fin = []; larg = {.052: .098, 0: .112, -.052: .094}
    for q, L in larg.items(): p, dd, nn = tramo(A + s*q*k, cu, L*k, .0275*k, .0240*k); fin.append((p, q, L)); pliegue(m, [(A + s*(q + j*.009)*k + dd*(L*.52)*k - nn*(.0255 - .0018*j*j)*k, -nn) for j in range(-2, 3)], .013*k, .007*k, d, hondo=.45)
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.098*k; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, q, L in fin:
        e, dd, nn = tramo(p, cu*2.4, L*.80*k, .0240*k, .0200*k, .0060*k); m.mechon(e - dd*.010*k - nn*.008*k, uni(dd - nn*.10), .036*k, .0090*k, .0105*k, I2, I0, arriba=-nn, dobla=nn*.45, quilla=1.0, mat='Piel', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)
    T = W + s*.060*k + d*.020*k + n*.012*k; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.70 + d*.58 + n*.36); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t*k, ts, tn, r*k, r*k, n=9, p=2.2, fase=.5)
    m.loft([q(-.024, .026), q(.004, .033), q(.046, .030), q(.082, .026), q(.108, .029), q(.128, .021), q(.134, .012)], lambda u, w, c, nn: c0(c, nn), 'Piel', jit=.03); m.mechon(T + td*.122*k, td, .034*k, .0090*k, .0105*k, I2, I0, arriba=-tn, dobla=tn*.45, quilla=1.0, mat='Piel', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)

def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; tr, tH, tR, (H, R_, K_, e, A0) = S['H']['p' + l]; d = uni(R_ - H); kk = 1.0 if not S['ella'] else .70; R = rollo; m.pieza('Muslo' + l, H, 'Cadera'); m.pieza('Canilla' + l, R_, 'Muslo' + l); m.pieza('Pie' + l, K_, 'Canilla' + l); wr, wh = suelda(R_, d, e, .055), suelda(H, -Y, d, .070)
    def pesos(P): a, b = wh(P), wr(P); return ['Cadera', 'Muslo' + l, 'Canilla' + l], np.stack([1 - a, a*(1 - b), a*b], 1)
    n = 'PielPierna' + l; m.pieza(n, (0, 0, 0), 'Muslo' + l); m.blandas[n] = pesos; forrada(m, tr, [i/18 for i in range(19)], 18, [], cuero, fase=.5, partes=[(S['T'], .070)]); S['pierna_' + l] = (tr, tH, tR); pata(m, sg, K_)
    m.en(n)
    for pts, w, h in (([(tR - .026, -62), (tR - .044, 0), (tR - .030, 50)], .024, .0085), ([(tR + .036, -44), (tR + .046, 6), (tR + .034, 58)], .020, .0065), ([(tR + .010, 130), (tR + .002, 180), (tR + .010, 230)], .020, .0070), ([(.930, 100), (.915, 180), (.930, 260)], .020, .0080), ([(.968, -60), (.960, 20), (.972, 110)], .017, .0060)): arruga(m, tr, None, pts, w*1.15, h*kk*.80, e, hondo=.34)

def pata(m, sg, K_):
    """Pata larga con dedos de mono: cuatro, separados, con su almohadilla."""
    l = 'D' if sg > 0 else 'I'; m.en('Pie' + l); x = K_[0]; k = 1.0 if not S['ella'] else .90; c0 = lambda c, q: mz(piel(c, q, .08, .3), K0, .25)
    q = lambda z, y, a, b, c: ovalo(V(x + sg*.004, y, z), X, Y, a*k, b*k, c*k, n=14, p=2.4, fase=.5)
    m.loft([ovalo(V(K_[0], y, z), X, Z, a*k, b*k, n=14, p=2.2, fase=.5) for y, z, a, b in ((.190, -.034, .058, .062), (.150, -.030, .062, .070), (.105, -.018, .068, .082))], lambda u, i, c, n: c0(c, n), 'Piel', jit=.03)
    m.loft([q(-.108, .058, .040, .034, .040), q(-.084, .066, .062, .050, .052), q(-.020, .076, .074, .062, .062), q(.055, .066, .088, .052, .054), q(.108, .052, .090, .038, .042), q(.128, .046, .080, .026, .032)], lambda u, i, c, n: mz(K3, K2, .5) if n[1] < -.6 else c0(c, n), 'Piel', jit=.03)
    m.pieza('Garra' + l, V(S['PLANTA'][0]*sg, .050, .125), 'Pie' + l); gx = S['PLANTA'][0]*sg
    for dx, L, r, ab in ((-.070, .092, .0270, -.30), (-.025, .118, .0290, -.10), (.025, .118, .0290, .10), (.070, .092, .0270, .30)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(gx + dx*k, .036, .100); p = lambda t, y, w: ovalo(b + dr*t*L*k + Y*y, la, Y, r*w*k, r*w*k, r*w*.95*k, n=9, p=2.2, fase=.5)
        m.loft([p(-.14, .008, .92), p(.12, .010, 1.0), p(.42, .010, .94), p(.72, .003, 1.08), p(.94, -.003, .98), p(1.08, -.007, .60)], lambda u, i, c, n: rgb('#e98a8c') if n[1] < -.6 else c0(c, n), 'Piel', jit=.03)
        m.mechon(b + dr*L*1.00*k + Y*.002, uni(dr - Y*.15), .040*k, r*.30, r*.38, I2, I0, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .9), (.3, 1), (.7, .6), (1, 0)), jit_p=.02)
        pliegue(m, [(b + dr*L*.36*k + la*j*.010*k + Y*(.010 + .0275*k - .0014*j*j), Y) for j in range(-2, 3)], .015*k, .008*k, dr, hondo=.45)

def cola(m, pts, luz=True):
    """Larga y fina como látigo, con vueltas de piel donde nace y un mechoncito en la punta: es lo único que le sale de pelo."""
    m.pieza('Cola', (0, 0, 0)); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(q/L[-1], p) for q, p in zip(L, P)]; K = 40; X_ = [curva(cl, i/K) for i in range(K + 1)]; k = 1.0 if not S['ella'] else .88; rr = lambda u: k*float(np.interp(u, (0, .05, .15, .4, .75, 1), (.066, .062, .050, .038, .026, .017))); N = Z; M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    m.loft([ovalo(x, Sx, N_, rr(i/K), rr(i/K), n=10, p=2.1, fase=.5) for i, (x, d, Sx, N_) in enumerate(M)], lambda u, j, c, n: mz(piel(c, n, 0, 1.0), K4, (.30 if not S['ella'] else .22) + .42*suave((u - .40)/.5)), 'Piel', jit=.03)
    for i in (1, 2, 4, 6, 9, 12): x, d, Sx, N_ = M[i]; r = rr(i/K); pliegue(m, [(x + (Sx*math.cos(t) + N_*math.sin(t))*r*.99, Sx*math.cos(t) + N_*math.sin(t)) for t in np.linspace(0, 2*math.pi, 15)], .024*(1 - i/20), .012*(1 - i/18), d, perf=lambda u: .9, hondo=.6)
    x, d, Sx, N_ = M[-1]; az = random.Random(3); G_ = ((0, .5), (.12, .85), (.32, 1), (.60, .70), (.85, .28), (1, 0))
    for j, (n_, ab, L_, w) in enumerate(((7, .62, .115, .024), (6, .34, .150, .024), (3, .10, .175, .022))):
        for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); E.guedeja(m, x - d*(.030 - .012*j) + e*.010, uni(d + e*ab*1.6), uni(d*1.0 - e*ab*.25), e, L_*az.uniform(.9, 1.1), w, w*.55, mz(U0, K4, .3), U1, perfil=G_, mat='Pelo', ese=.2)


# ------------------------------------------------------------------------------ postura
BASE = dict(cadera=(0, -.020, 0), giro=(2, 0, 0), torso=(3, 0, 0), cabeza=(0, 0, 0), parpadoD=.10, parpadoI=.10, cenoD=0, cenoI=0, respira=.4, pieD=pie(.020, 0, .020, 0, 14), pieI=pie(-.020, 0, -.020, 0, -16), manoD=man((.520, .800, .120), (.3, .3, .9), (.10, -.98, .15), .35), manoI=man((-.520, .800, .120), (-.3, .3, .9), (-.10, -.98, .15), .35))
from bipedo import posturas
con, mas, claves = posturas(BASE, {})

class Pose:
    """El cuerpo ya puesto en su postura. Lo rígido sigue a su pieza y la piel se dobla entre las suyas (los mismos pesos que usará el juego)."""
    def __init__(s, m, p):
        e = Bipedo(m, NOMBRE, EJES_MANO, EJE_OJO, centro=(0, .80, 0), planta=(0, *(S['PLANTA'] - S['TOBILLO'])[1:]), parpado=60, extras=s._extras, rodillas=.18, lado='I'); s.e, s.p, s.P = e, p, e.P; s.o, s.W, s.pos = e.resolver(p); s.m = m
        for n in m.orden:
            if n not in s.W: pa = m.piezas[n]['padre']; s.W[n] = s.W[pa] if pa else np.eye(3); s.pos[n] = (s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa])) if pa else np.zeros(3)
        for n in m.orden: s.dobla(n)
        for n in m.orden: m.piezas[n]['pivote'] = np.zeros(3); m.piezas[n]['padre'] = None
    def dobla(s, n):
        m = s.m
        if n in m.blandas:
            C = m.piezas[n]['caras']
            if not C: return
            A = np.concatenate([f[0] for f in C]); Q, V_ = s.lleva(m.blandas[n], A), np.concatenate([A[i:i + 1] for i in range(0)] or [A[:0]]); i = 0
            for f in C:
                k = len(f[0]); viejo = f[1]; f[0] = Q[i:i + k]; i += k; a = m._normal(f[0]); l = np.linalg.norm(a)
                if l > 1e-12: f[1] = a/l
        else:
            R, x, k, P = s.W[n], s.pos[n], np.ones(3)*np.asarray(s.o.get(n, {}).get('s', 1.0), float), s.P[n]
            for f in m.piezas[n]['caras']: f[0] = x + ((f[0] - P)*k) @ R.T; f[1] = uni(R @ (f[1]/k))
    def lleva(s, pesos, A):
        """Puntos del reposo llevados a la postura con sus pesos."""
        A = np.asarray(A, float); B, w = pesos(A); return sum(w[:, i:i + 1]*(s.pos[b] + (A - s.P[b]) @ s.W[b].T) for i, b in enumerate(B))
    @staticmethod
    def _extras(e, p, poner, o, W, pos): pass
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)


# ------------------------------------------------------------------------------ poses
def quieto():
    """Sin nada puesto: él, derecho y con los brazos sueltos; ella, con el peso en una cadera y la mano en la cintura."""
    p = con(cadera=(0, -.014, 0), giro=(0, 0, 0), torso=(-1, 0, 0), cabeza=(-4, 0, 0), parpadoD=.16, parpadoI=.16, cenoD=6, cenoI=6, pieD=pie(.020, 0, .035, 0, 14), pieI=pie(-.020, 0, -.025, 0, -16), manoD=man((.440, .775, .110), (-.35, .18, .92), (-.02, -.98, .20), .34, polo=(.75, -.1, -1.0)), manoI=man((-.440, .775, .110), (.35, .18, .92), (.02, -.98, .20), .34, polo=(.75, -.1, -1.0)))
    if S['ella']: p = con(p, cadera=(.030, -.020, 0), giro=(0, 3, -4), torso=(0, 2, 5), cabeza=(-2, 3, 3), cenoD=3, cenoI=3, parpadoD=.13, parpadoI=.13, manoD=man((.330, .930, .070), (.10, .55, -.80), (-.62, -.55, .52), .22, polo=(1.0, .10, -.75)), manoI=man((-.405, .780, .110), (.35, .18, .92), (.02, -.98, .20), .34, polo=(.75, -.1, -1.0)))
    return dict(p=p, cola=[(0, .800, -.180), (.010, .650, -.300), (.100, .480, -.430), (.300, .430, -.500), (.520, .540, -.480), (.640, .780, -.420), (.620, 1.040, -.380), (.700, 1.240, -.360)], desnudo=True)
def agarra(l, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano l en el bastón: Q es el punto del palo, a hacia dónde apunta el pulgar y d hacia dónde van los dedos."""
    sg = 1 if l == 'D' else -1; a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = np.cross(d, a)*sg; return man(tuple(np.asarray(Q, float) - d*.092 - n*.066), tuple(a), tuple(d), cierra, w, polo=polo)

def guardia():
    """Parado como la Gran Esfinge: derecho, el bastón plantado al costado y la otra mano recogida delante."""
    if not S['ella']:
        G_ = V(-.640, 1.060, .235); a = uni(V(-.02, 1, .02))
        p = con(cadera=(0, -.012, 0), giro=(0, 0, 0), torso=(-1, 0, 0), cabeza=(-3, 0, 0), parpadoD=.18, parpadoI=.18, cenoD=7, cenoI=7, pieD=pie(.030, 0, .030, 0, 14), pieI=pie(-.030, 0, -.020, 0, -14), manoD=man((.545, .985, .300), (.30, .62, .72), (-.10, -.30, .95), .26, polo=(1.0, -.35, -.55)), manoI=agarra('I', G_, a, (.55, 0, .83), polo=(1.0, -.35, -.55)))
        return dict(p=p, baston=(G_, a, V(0, 0, 1)), viento=V(.05, 0, -.15), cola=[(0, .800, -.190), (.010, .640, -.360), (.110, .470, -.520), (.330, .420, -.600), (.560, .520, -.580), (.700, .760, -.520), (.700, 1.020, -.470), (.790, 1.200, -.440)])
    G_ = V(.610, 1.000, .210); a = uni(V(.10, 1, .02))
    p = con(cadera=(-.034, -.020, 0), giro=(0, -4, 4), torso=(0, -3, -5), cabeza=(-2, -5, 4), parpadoD=.13, parpadoI=.13, cenoD=3, cenoI=3, pieD=pie(.045, 0, .060, 0, 22), pieI=pie(.000, 0, -.020, 0, -10), manoD=agarra('D', G_, a, (-.55, 0, .83), polo=(1.0, -.45, -.45)), manoI=man((-.400, .960, .160), (.15, .60, .78), (.86, -.42, .28), .30, polo=(1.0, .10, -.75)))
    return dict(p=p, baston=(G_, a, V(0, 0, 1)), viento=V(-.10, 0, -.18), cola=[(0, .800, -.190), (-.010, .640, -.360), (-.110, .470, -.520), (-.330, .420, -.600), (-.560, .520, -.580), (-.700, .760, -.520), (-.690, 1.020, -.470), (-.780, 1.200, -.440)])
def magia():
    """Lanzando: él empuja el fuego con la palma abierta y el bastón en alto; ella deja caer el hielo desde arriba."""
    if not S['ella']:
        G_ = V(-.740, 1.090, .120); a = uni(V(-.17, .97, -.10))
        p = con(cadera=(-.02, -.075, -.03), giro=(4, -12, 0), torso=(3, -10, 0), cabeza=(-3, 8, -4), parpadoD=.10, parpadoI=.10, cenoD=11, cenoI=11, pieD=pie(.080, 0, .210, 0, 12), pieI=pie(-.090, 0, -.190, 8, -34), manoD=man((.655, 1.060, .500), (.98, .10, .05), (.05, .16, .98), .12, 'R', polo=(1.0, -.65, -.25)), manoI=agarra('I', G_, a, (.35, -.10, .93), polo=(.9, -.5, -.6)))
        return dict(p=p, baston=(G_, a, V(.25, 0, 1)), viento=V(.35, .10, -1.15), gesto=dict(pupila=6.0), cola=[(0, .770, -.220), (-.030, .640, -.420), (-.150, .560, -.640), (-.380, .620, -.800), (-.600, .840, -.840), (-.680, 1.120, -.800), (-.600, 1.380, -.780), (-.700, 1.560, -.760)], magia='fuego')
    G_ = V(-.735, 1.060, .200); a = uni(V(-.27, .96, -.03))
    p = con(cadera=(.03, -.045, 0), giro=(0, 12, -3), torso=(-3, 12, 6), cabeza=(-6, -4, -7), parpadoD=.10, parpadoI=.10, cenoD=5, cenoI=5, pieD=pie(.040, 0, .150, 0, 18), pieI=pie(-.030, .0, -.170, 30, -16), manoD=man((.560, 1.700, .330), (-.30, .10, .95), (.18, .93, .30), .06, 'R', polo=(1.0, -.35, -.3)), manoI=agarra('I', G_, a, (.45, 0, .89), polo=(1.0, -.5, -.5)))
    return dict(p=p, baston=(G_, a, V(.35, 0, 1)), viento=V(-.55, .12, -1.10), gesto=dict(pupila=7.5), cola=[(0, .780, -.210), (.030, .640, -.400), (.170, .560, -.600), (.420, .610, -.720), (.640, .820, -.740), (.720, 1.090, -.700), (.660, 1.330, -.680), (.770, 1.500, -.650)], magia='hielo')
POSES = dict(quieto=quieto, guardia=guardia, magia=magia)

def armar(m):
    EJES_MANO.clear(); EJE_OJO.clear(); huesos(); tronco(m); cabeza(m); boca(m); nariz(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; arrugas_cara(m); [cerrado(m, s) for s in (1, -1) if GESTO.get('ojos') == 'cerrados']; bigotes(m)
    for s in (1, -1): brazo(m, s); pierna(m, s)

def construir(quien='el', pose='quieto', luz=90, sin=()):
    import esfinge_ropa as R
    sexo(quien); d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); R.materiales(m); armar(m); puesto = [] if d.get('desnudo') else [q for q in R.SLOTS if q not in sin]
    if puesto: R.pegada(m, puesto); R.tapa(m, puesto)
    m.blandas_viejas = dict(m.blandas); P = Pose(m, d['p']); P.d = d; P.cola = [np.array(q, float) for q in d['cola']]; cola(m, P.cola)
    if puesto: R.suelta(m, P, puesto)
    if d.get('magia') and 'magia' not in sin: import esfinge_magia as H; H.efecto(m, P, d['magia'])
    if luz: m.hornear_luz(sin_mats=LUCES + ('CristalFuego', 'CristalHielo', 'CristalRayo'), dirs=luz, minimo=.42, tinte=(1.0, .90, .94))
    m.pose = P; return m

if __name__ == '__main__':
    import esfinge as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('quien', 'el'), op.get('pose', 'quieto'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
