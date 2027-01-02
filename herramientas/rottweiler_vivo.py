"""El Rottweiler, para jugar con él: el boceto de rottweiler.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos que se levantan, comisuras, colmillos de arriba y los dos de abajo que le asoman (el derecho, de fierro), lengua de tres tramos, el párpado de abajo y ojos
             cerrados de contento o de sueño
  brasas     todo su pelo de fuego lleva su propio material, «PeloF»: se enciende con un número, la escala del hueso Furia (0 = frío, 1 = Furia 100). Las llamas del lomo y de los
             hombros son piezas sueltas que nacen apagadas
  orejas     caídas, de dos huesos; el pelo de la nuca se le eriza
  cola       nueve tramos, entera y gruesa
  fuelle     dos tablas con su bisagra y el cuero entre las dos: respira con él, y si se enoja se abre entero
  puerta     se abre: adentro está el horno. Por ahí le echa carbón
  mandil     el peto sigue al cuerpo; el ruedo es tela de verdad que cae entre las piernas y no se les mete
  lo demás   la bolsa, las tenazas, el saquito de carbón, la leña, las tiras con herradura y el cencerro cuelgan y se mecen; el filo de las hachas se pone al rojo con un número

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma; «sin_<ranura>» es lo que se ve cuando no la lleva (sin nada puesto no lleva NADA: solo pelo).
Uso: python3 rottweiler_vivo.py salida.glb [--rareza=epico] [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rottweiler as MC, rottweiler_ropa as RO, rottweiler_poses as PO
from rottweiler import *
from rottweiler_copias import GV, RV, G
H = MC

ESCALA = .78                                                    # del modelo a bloques. En el juego se agranda con su porte: 2,2 bloques (propuesto)
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
CLASES = RV.CLASES = ('berserker',)
en_ranura = RV.en_ranura = lambda r, c: r
taller, suaves, Quieto_ = RV.taller, RV.suaves, RV.Quieto
LADOS = ((1, 'D'), (-1, 'I')); I3_ = np.eye(3); T0, K0_ = ((0, 0, 0), 'Torso'), ((0, 0, 0), 'Cadera')
class Quieto(RV.Quieto):
    """El cuerpo en su reposo, para dibujar encima con las funciones del boceto las telas que allá se hacían sobre el cuerpo ya posado."""
    @property
    def W(s): return {n: I3_ for n in s.m.piezas}
def en_pieza(m, pieza_, f, /, *a, **k):
    """Dibuja f en esa pieza y vuelve a la que estaba elegida."""
    antes = m.act; m.act = pieza_; r = f(m, *a, **k); m.act = antes; return r
EJE_COM, GOLA, RUE, FU, PUE = {}, {}, {}, {}, {}
_ejes_arma = RV._ejes_arma
def _ejes_otra(): d, n, s = EJES_MANO['D']; G_ = AGARRE(MUNECA, d, n); return G_, uni(s), uni(d), uni(np.cross(uni(s), uni(d)))      # lo mismo, en su mano izquierda

# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def linea_labio(sg, s=-.10):
    """El borde negro del labio: la misma línea del boceto, sin gesto."""
    P = [h_(0, -.146, .512)]
    for z, x, y, a, b, c in [q for q in BELFO[::-1] if q[0] > .15]: t = math.radians(np.interp(z, (.18, .25, .32, .40, .48), (-34, -50, -60, -66, -78))); P.append(h_(sg*(x + (a + .002)*math.cos(t)), y + .045*s*max(0, (.30 - z)/.16) + (c + .002)*math.sin(t), z))
    fin = P[-1]; return P + [fin + V(sg*x, y*-.55, z) for x, y, z in ((.012, .020, -.024), (.012, .034, -.046))]
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'] = 'abierta'; GESTO['sonrisa'] = -.10                                                    # por dentro se pinta siempre: cerrada no se ve
    era = H.belfo, H.boca; H.belfo, H.boca = lambda *a: None, lambda *a: None
    try: cabeza(m)
    finally: H.belfo, H.boca = era
    m.en('Cabeza'); bola(m, h_(0, -.158, .110), (.160, .092, .100), BOCA, 'Piel', n=12, jit=.03); en, tubo = m.en, m.tubo
    for sg, l in LADOS:                                                                                                 # el belfo de cada lado: se levanta para gruñir y para reír
        m.pieza('Hocico' + l, h_(sg*.150, -.086, .290), 'Cabeza'); m.pieza('Bigotes' + l, h_(sg*.200, -.150, .350), 'Hocico' + l); peg = m.pegar
        m.en = lambda n, l=l: en('Hocico' + l if n == 'Cabeza' else n); m.pegar = lambda P, *a, l=l, **k: peg(['Hocico' + l], *a, **k); m.tubo = lambda *a, l=l, **k: en_pieza(m, 'Bigotes' + l, lambda m, *a, **k: tubo(*a, **k), *a, **k)
        try: belfo(m, sg)
        finally: del m.en, m.pegar, m.tubo
        P = linea_labio(sg); R_ = [.0095, .0098, .0110, .0122, .0130, .0132, .0128, .0118, .0100, .0045][-len(P):]; k = len(P) - 4; m.en('Hocico' + l); m.tubo(P[:k + 1], R_[:k + 1], U1, 'Piel', n=6, jit=.02); m.pieza('Comisura' + l, P[k], 'Hocico' + l); EJE_COM[l] = uni(V(sg, .10, .30)); m.tubo(P[k:], R_[k:], U1, 'Piel', n=6, jit=.02)
        m.pieza('Colmillo' + l, h_(sg*.086, -.176, .432), 'Cabeza'); H.diente(m, h_(sg*.086, -.186, .432), V(sg*.06, -1, .06), .078, .0205); m.en('Cabeza'); [H.diente(m, h_(sg*x, -.184, z), V(0, -1, 0), .032, .0170) for x, z in ((.122, .366), (.140, .304), (.152, .244))]
    m.pieza('Dientes', h_(0, -.172, .462), 'Cabeza'); [H.diente(m, h_(sg*x, -.178, z), V(0, -1, .05), .024, .0125) for sg in (1, -1) for x, z in ((.018, .470), (.046, .462))]
    m.pieza('Mandibula', h_(0, -.150, .070), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.7, fase=.5) for z, y, a, b, c in ((.018, -.238, .214, .040, .078), (.110, -.254, .206, .040, .088), (.210, -.262, .186, .040, .088), (.300, -.264, .162, .040, .082), (.376, -.260, .138, .040, .074), (.434, -.252, .108, .036, .062), (.468, -.244, .070, .026, .042))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(fueg(n, .34), N5, .85*suave((abs(c[0]) - .10)/.05)*suave((-.10 - n[1])/.4)*(c[2] - HC[2] < .20)), jit=.02)
    bor = [(.198, -.214, .066), (.190, -.214, .168), (.168, -.216, .270), (.142, -.216, .354), (.108, -.212, .418), (.056, -.208, .454)]; bor = bor + [(0, -.206, .462)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0125]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg, l in LADOS: m.pieza('Afuera' + l, h_(sg*.100, -.236, .474), 'Mandibula'); H.diente(m, h_(sg*.100, -.236, .478), V(sg*.24, 1, .22), .108 if sg > 0 else .092, .0230 if sg > 0 else .0250, None if sg > 0 else (HI2, HI1, HI0, HI0))      # los de abajo: el izquierdo de marfil; el derecho lo quebró y se hizo uno de fierro
    m.pieza('DientesB', h_(0, -.214, .420), 'Mandibula')
    for sg in (1, -1): [H.diente(m, h_(sg*x, -.214, z), V(0, 1, .04), .026, .0125) for x, z in ((.018, .446), (.046, .438))]; [H.diente(m, h_(sg*x, -.218, z), V(0, 1, 0), .030, .0165) for x, z in ((.136, .330), (.154, .262))]
    lengua_viva(m); gruñido(m)
LEN = [(0, V(0, -.214, .050)), (.25, V(0, -.196, .140)), (.50, V(0, -.190, .236)), (.72, V(0, -.194, .316)), (.88, V(0, -.202, .372)), (1, V(0, -.208, .402))]
def lengua_viva(m):
    """Ancha, en tres tramos: casi siempre está adentro."""
    an = lambda t: float(np.interp(t, (0, .25, .5, .72, .88, 1), (.080, .104, .104, .092, .074, .030))); g = lambda t: .021*(1 - .30*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .50), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))): pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .20 + .95*(a + (b - a)*u) + (.10 if k in (0, 1, 4, 5) else -.12))) if k < 6 else LENGUA2, 'Piel', jit=.025)
def gruñido(m):
    """Las arrugas del hocico: solo cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .020, .330), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.392, .340, .288)): m.trazo([q for q in m.pegar(['Cabeza', 'HocicoD', 'HocicoI'], [h_(sg*x, .5, z - .10*t) for x, t in ((.020, 0), (.052, .20), (.088, .60), (.116, 1.0))], [V(0, -1, 0)]*4) if q], .0100 - .001*j, .012, mz(N2, N1, .5), 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

# ------------------------------------------------------------------------------ ojos: el botón clásico del boceto, con la fragua adentro
def ojo_vivo(m, sg):
    """Con lo que hace falta para actuar: el brillo grande es una pieza aparte, el párpado de abajo y los ojos cerrados, de contento (^) y de sueño (u)."""
    l = 'D' if sg > 0 else 'I'; H.ojo(m, sg, 'clasico'); q = H.O.OJOS['clasico']; c, n, s, u, R = EJE_OJO[l]; di = H.O.direc(n, s, u); hw = q['hw']; z = hw/30; rd = math.radians
    F = m.piezas['Pupila' + l]['caras']; o = c + di(*q['luces'][0][:2])*(R + .0225); gr = [f for f in F if f[3] == 'Brillo' and np.linalg.norm(f[0].mean(0) - o) < R*math.radians(q['luces'][0][2])*1.15]; ids = {id(f) for f in gr}; F[:] = [f for f in F if id(f) not in ids]; m.pieza('PupilaG' + l, o, 'Pupila' + l); k = .62; [m.cara(o + (f[0] - o)/k, *f[1:]) for f in gr]          # al 62 % es la de siempre
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0225; filas = []                                                    # el de abajo: escondido hasta que sonríe con los ojos
    for e_, k0 in ((-q['D'] - 8, 1.004), (-q['D'] - 13, 1.002), (-q['D'] - 25, .975), (-q['D'] - 39, .92), (-q['D'] - 55, .82)):
        f = []
        for x in (np.array((-46, -36, -24, -12, 0, 12, 24, 36, 46))*z).tolist(): y = rd(e_ + .0062/z*x*x); d = s*math.sin(rd(x)) + (n*math.cos(y) + u*math.sin(y))*math.cos(rd(x)); f.append((c + d*rr*k0*(1 - .10*max(0, (abs(x)/z - 30)/16)), d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: F2 if uu < .18 else mz(N4, N3, .6), jit=.04); k = hw/37*1.12
    for nom, contento in (('Feliz', True), ('Sueno', False)):                                                           # sobre lo negro, la línea va de fuego: es lo único que queda del ojo
        m.pieza(nom + l, c, 'Cabeza', .002); R2_ = R + .0320; tela(m, [[(c + di(x*k*(1 - .16*(y/46)**2), y*k)*R2_*(1 - .10*(abs(x)/46)**4), di(x*k, y*k)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(46, -42, 9)], .005, lambda uu, v, cc, nn: mz(N4, N3, min(1, max(0, uu*1.5 - .50))), jit=.04)
        L = ((-36, -13), (-28, -2), (-15, 7.5), (0, 12), (15, 7.5), (28, -2), (36, -13)) if contento else ((-37, -1), (-28, -11), (-15, -18), (0, -21), (15, -18), (28, -11), (37, -1)); m.tubo([c + di(x*k, (y + 1.5)*k)*(R2_ + .0085) for x, y in L], [.0080, .0140, .0180, .0195, .0180, .0140, .0080], F2, 'Pelo', n=6, jit=0)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
OREJA_C = [(0, V(.190, .176, -.050)), (.14, V(.272, .226, -.040)), (.30, V(.354, .206, -.014)), (.48, V(.402, .130, .024)), (.68, V(.416, .036, .058)), (.87, V(.410, -.050, .084)), (1, V(.400, -.104, .096))]
PUNTA_O = {l: h_(*(OREJA_C[-1][1]*V(sg, 1, 1))) for sg, l in LADOS}
EJE_DOBLEZ = {}
def orejas_vivas(m):
    """Caída, entre dos huesos: la base y la punta. La costura se reparte a lo largo de la curva."""
    T_ = np.linspace(0, 1, 41)
    for sg, l in LADOS:
        oreja(m, sg); ce = np.array([h_(*(curva(OREJA_C, t)*V(sg, 1, 1))) for t in T_]); q = m.piezas['Oreja' + l]; i = 20; m.pieza('OrejaP' + l, ce[i], 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l); m.piezas['OrejaM' + l]['caras'] = q['caras']; q['caras'] = []; EJE_DOBLEZ[l] = uni(np.cross(ce[i + 6] - ce[i - 6], V(sg, .1, .3)))
        def pesos(X_, ce=ce, l=l): t = T_[np.argmin(((X_[:, None] - ce[None])**2).sum(2), 1)]; k = suaves((t - .34)/.32); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos
def pelo_cabeza(m):
    """El pelo corto de la cara y los cachetes colorados."""
    for sg, l in LADOS: m.pieza('Patilla' + l, h_(sg*.330, -.060, .020), 'Cabeza')
    lado = {(H, 'pelito'): lambda o, m, p, *a, **k: en_pieza(m, ('PatillaD' if p[0] > 0 else 'PatillaI') if p[1] - HC[1] < -.02 and abs(p[0]) > .30 else 'Cabeza', o, p, *a, **k)}
    with taller(m, manos=lado): pelusa(m)
    for sg, l in LADOS:
        m.pieza('Rubor' + l, en_cara(m, sg*46, -14)[0], 'Cabeza', .002)
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(46 + da) + sg*dx, -14 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0130, .012, rgb('#d8481c'), 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))
def copete_vivo(m):
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); m.pieza('NucaP', h_(0, .150, -.230), 'Cabeza')
    def uno(o, m, p, *a, **k): d = np.asarray(p, float) - HC - V(0, .02, -.02); return en_pieza(m, 'Copete' if math.degrees(math.atan2(d[1], d[2])) % 360 < 134 else 'NucaP', o, p, *a, **k)
    with taller(m, manos={(H, 'pelito'): uno}): viste(m, 'sin_casco', copete, m); viste(m, 'casco', copete, m, 196)
def _gajo(p): return f"{'Gola' if p[1] < 1.415 else 'Gorja'}{int(round(math.degrees(math.atan2(p[0], p[2] - .03))/45)) % 8}"
def gorguera_viva(m):
    """El cuello de toro. Cada gajo es un hueso con su resorte: es lo que se le eriza cuando avisa."""
    GOLA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.300, 1.395, -.004 + d[2]*.215), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.255, 1.560, .040 + d[2]*.200), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    with taller(m, {'Gorguera': T0}, {(H, 'pelito'): lambda o, m, p, *a, **k: en_pieza(m, _gajo(p), o, p, *a, **k)}): viste(m, 'sin_armadura', gorguera, m, Quieto(m), V(0, 0, 0), False); viste(m, 'armadura', gorguera, m, Quieto(m), V(0, 0, 0), True)

# ------------------------------------------------------------------------------ la cola
N_COLA = 9; R_COLA = lambda u: float(np.interp(u, (0, .08, .30, .60, .88, 1), (.104, .102, .088, .068, .046, .022)))
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """La del boceto, por tramos: cada uno entra un poco en el que sigue."""
    f = curva_cola(); az = random.Random(231); K = 22; X_ = [f(i/K) for i in range(K + 1)]; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6))
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .20 else M[-1][2]; ab = ab if not M or np.dot(ab, M[-1][2]) > 0 else -ab; M.append((x, d, ab, np.cross(d, ab)))
    def ejes(u): k = min(K - 1e-6, max(0, u*K)); i = int(k); d, o = uni(mz(M[i][1], M[i + 1][1], k - i)), mz(M[i][2], M[i + 1][2], k - i); o = uni(o - d*np.dot(o, d)); return f(u), d, o, np.cross(d, o)
    for i in range(N_COLA): a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); m.loft([ovalo(x, S, o, R_COLA(u), R_COLA(u), n=12, p=2.1, fase=.5) for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4) for x, d, o, S in (ejes(u),)], lambda u, kk, c, n: N5, jit=.05)
    for i in range(K + 1):
        x, d, o, S = M[i]; u = i/K; r = R_COLA(u); n = 11 if u < .5 else 9; m.en(f'Cola{tr(max(0, u - .012))}')
        for q in range(n): t = 2*math.pi*(q + (.5 if i % 2 else 0))/n; e = o*math.cos(t) + S*math.sin(t); c0, c1 = tinta(suave((math.cos(t) - .45)/.25)*suave((.42 - u)/.2), q*2 + i, .30*max(0, -math.cos(t))); H.pelito(m, x + e*r*.96, d, e, .092*az.uniform(.94, 1.06)*(1 if u < .9 else .8), .038 - .012*u, .011, c0, c1, abre=.05, hunde=.004)
    x, d, o, S = M[-1]; m.en(f'Cola{N_COLA - 1}'); m.mechon(x - d*.03, d, .085, .020, .018, N6, N3, arriba=o, quilla=1.0, perfil=((0, .8), (.4, 1), (1, .05)))
_capsula_el = RV._capsula_el
def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con lo gordo de la cola sumado: la espalda, el fuelle, las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .085
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [_capsula_el(A, B, .205 + g), _capsula_el(B, C, .150 + g), _capsula_el(C, C + W['Pie' + l] @ V(0, -.09, .13), .130 + g)]
    en = lambda x: pos['Torso'] + W['Torso'] @ (np.asarray(x, float) - P['Torso']); Q.append((en((0, 1.18, 0)), W['Torso'], np.array([.36 + g, .34 + g, .30 + g]))); Q.append((en((-.02, 1.235, -.40)), W['Torso'], np.array([.24 + g*.6, .30 + g*.5, .16 + g*.6]))); return Q
SUELO_COLA = [.12, .15, .17, .17, .16, .15, .13, .11, .09]

# ------------------------------------------------------------------------------ las telas
def pesos_torso(X_): w = suaves((X_[:, 1] - .82)/.24); return ['Cadera', 'Torso'], np.stack([1 - w, w], 1)              # entre la cadera y el torso, como las hacía torso_en en el boceto
def pesos_fuelle(X_):
    """El cuero del fuelle: pegado a la tabla de adentro por un lado y a la de afuera por el otro."""
    d = X_ - FU['o']; y, h = d @ FU['ay'], d @ FU['n']; a = np.array([FU['alto'](float(q)) for q in y]); k = np.clip((h - .028)/np.maximum(.01, a - .052), 0, 1); return ['Fuelle', 'FuelleT'], np.stack([1 - k, k], 1)
FR, CR = 10, 11; FHR, CHR = (0, 3, 6, 9), (0, 2, 4, 6, 8, 10)                                                          # el ruedo: 10 filas de 11 puntos, doblado entre 18 huesos
def marcos_ruedo(X_, filas=FHR, cols=CHR):
    """El lugar y el giro de cada hueso de la tela. X_[fila, columna]."""
    f, c = (np.array(q) for q in zip(*[(f, c) for f in filas for c in cols])); dv = X_[np.maximum(0, f - 1), c] - X_[np.minimum(FR - 1, f + 1), c]; dv /= np.maximum(1e-9, np.linalg.norm(dv, axis=1, keepdims=True)); du = X_[f, np.minimum(CR - 1, c + 1)] - X_[f, np.maximum(0, c - 1)]; du = du - dv*(du*dv).sum(1)[:, None]; du /= np.maximum(1e-9, np.linalg.norm(du, axis=1, keepdims=True)); R_ = np.stack([du, dv, np.cross(du, dv)], 2); return {(int(a), int(b)): (X_[a, b], R_[i]) for i, (a, b) in enumerate(zip(f, c))}
def pesos_ruedo(X_):
    """Cada punto de la tela, entre los cuatro huesos que tiene alrededor."""
    M = RUE['malla'].reshape(-1, 3); i = np.argmin(((X_[:, None] - M[None])**2).sum(2), 1); f0, c0 = np.divmod(i, CR); f, c = f0.astype(float), c0.astype(float); G_ = RUE['malla']
    for _ in range(3):                                                                                                  # un ajuste fino de en qué punto de la reja cae
        fi, ci = np.clip(np.floor(f).astype(int), 0, FR - 2), np.clip(np.floor(c).astype(int), 0, CR - 2); a, b = f - fi, c - ci; P = (G_[fi, ci]*((1 - a)*(1 - b))[:, None] + G_[fi, ci + 1]*((1 - a)*b)[:, None] + G_[fi + 1, ci]*(a*(1 - b))[:, None] + G_[fi + 1, ci + 1]*(a*b)[:, None]); du, dv = G_[fi, ci + 1] - G_[fi, ci], G_[fi + 1, ci] - G_[fi, ci]; e = X_ - P; c = np.clip(c + (e*du).sum(1)/np.maximum(1e-9, (du*du).sum(1)), 0, CR - 1); f = np.clip(f + (e*dv).sum(1)/np.maximum(1e-9, (dv*dv).sum(1)), 0, FR - 1)
    fh, ch = np.array(FHR, float), np.array(CHR, float); i = np.clip(np.searchsorted(fh, f, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(ch, c, 'right') - 1, 0, len(ch) - 2); a = np.clip((f - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((c - ch[j])/(ch[j + 1] - ch[j]), 0, 1); K = len(ch); N = ['Cadera'] + [f'Ruedo{r}_{q}' for r in FHR[1:] for q in CHR]; w = np.zeros((len(X_), len(N))); n = np.arange(len(X_)); ix = lambda r, q: np.where(r == 0, 0, 1 + (r - 1)*K + q)
    for r, q, z in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, q)), z)
    return N, w
def choques_ruedo(P, W, pos):
    """Lo que el ruedo no atraviesa: los muslos y las canillas, con su pantalón y su bota."""
    from pano import capsula
    Q = []
    for l in 'DI': A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]; Q += [capsula(A, B, .262, .205), capsula(B, C, .205, .178), capsula(C, C + W['Pie' + l] @ V(0, -.07, .16), .165, .150)]
    return Q

# ------------------------------------------------------------------------------ la ropa del berserker
def berserker_vivo(m):
    E = Quieto(m); tapa = lambda a, y: a < float(np.interp(y, (.90, 1.0, 1.10, 1.205, 1.31, 1.39), (108, 104, 88, 66, 51, 42))) or y < .94
    viste(m, 'armadura', H.pelaje_torso, m, tapa); viste(m, 'armadura', H.hombro_peludo, m, -1); viste(m, 'armadura', H.pelaje_brazo, m, 1, ante=.36); viste(m, 'armadura', H.pelaje_brazo, m, -1, ante=.0)
    viste(m, 'armadura', RO.yunque, m); viste(m, 'armadura', RO.guante, m); viste(m, 'armadura', RO.munequera, m); viste(m, 'pantalones', RO.pantalon, m); viste(m, 'pantalones', RO.cinto, m); [viste(m, 'zapatos', RO.bota, m, s) for s in (1, -1)]; viste(m, 'casco', RO.casco, m)
    with taller(m, {'Collar': (V(0, 1.480, .010), 'Cuello')}): p, n = viste(m, 'armadura', RO.collar, m, E)
    with taller(m, {'Mandil': T0, 'Tirantes': T0, 'Tubo': T0, 'Bolsa': (p + n*.020, 'Cuello'), 'Fuelle': (V(-.004, 1.250, -.312), 'Torso'), 'Puerta': (V(0, 1.196, .300), 'Torso')}):
        viste(m, 'armadura', RO.mandil, m, E, {}); viste(m, 'armadura', RO.tirantes, m, E); viste(m, 'armadura', RO.bolsa, m, E, p, n); FU.clear(); ini = viste(m, 'armadura', RO.fuelle, m, E, 1.0, viva=FU); PUE.clear(); PUE.update(viste(m, 'armadura', RO.puerta, m, E, True)); viste(m, 'armadura', RO.tubo_cobre, m, E, ini)
    m.blandas.update(Mandil=pesos_torso, Tirantes=pesos_torso, Tubo=pesos_torso, FuelleP=pesos_fuelle)
    with taller(m, {'Ruedo': K0_}): viste(m, 'pantalones', RO.ruedo, m, E, {})
    RUE['malla'] = np.transpose(np.array(RO.RUEDO['C'], float), (1, 0, 2)); RUE['marcos'] = marcos_ruedo(RUE['malla']); [m.pieza(f'Ruedo{f}_{c}', RUE['marcos'][f, c][0], 'Cadera') for f in FHR[1:] for c in CHR]; m.blandas['Ruedo'] = pesos_ruedo
    a = lambda g, y, k: P_C(g, y, k)
    with taller(m, {'Broche': (a(0, .876, .070), 'Cadera'), 'Tenazas': (a(60, .846, .074), 'Cadera'), 'Carbon': (a(-56, .846, .068), 'Cadera'), 'Lena': (a(222, .850, .080), 'Cadera'), **{f'Tira{i}': (a(g, .836, .062), 'Cadera') for i, g in enumerate((88, 118, -92))}}):
        viste(m, 'pantalones', RO.broche, m, E); viste(m, 'pantalones', RO.tenazas, m, E); viste(m, 'pantalones', RO.carbon, m, E); viste(m, 'pantalones', RO.lena, m, E); viste(m, 'pantalones', RO.herraduras, m, E, {})
    viste(m, 'arma', hachas_vivas, m)
K_HACHA = 1.20
def hachas_vivas(m):
    """La Yunta: la de la derecha se llama Mandoble, como todas las armas del juego; la otra, Hacha2. El filo al rojo es una pieza aparte, que nace apagada."""
    for l, (G_, a, f, n), nom, cual in (('I', _ejes_arma(), 'Mandoble', 0), ('D', _ejes_otra(), 'Hacha2', 1)):
        def sen(o, m, P, *q, nom=nom, **k): m.pieza('Dije', P[0], nom); r = o(m, P, *q, **k); return r
        with taller(m, {'Hacha' + l: (G_, 'Mano' + l, nom)}, {(RO, 'cadena'): sen} if cual else {}):
            q = m.piezas.get(nom); RO.hacha(m, G_, a, f, K_HACHA, 'Hacha' + l, 0.0, cual)
        if cual:                                                                                                         # del cencerro para abajo cuelga; el resto es hacha
            D = m.piezas['Dije']['caras']; pv = np.asarray(m.piezas['Dije']['pivote'], float); malo = [x for x in D if (x[0].mean(0) - G_) @ a > -.300*K_HACHA]; ids = {id(x) for x in malo}; D[:] = [x for x in D if id(x) not in ids]; m.piezas[nom]['caras'] += malo
        m.pieza('Filo' + l, G_ + a*.500*K_HACHA, nom, .002); N0 = len(m.piezas['Filo' + l]['caras'])
        with taller(m, {'HachaX': (G_, nom, 'Filo' + l)}, {(RO, 'cadena'): lambda o, m, *q, **k: None}): RO.hacha(m, G_, a, f, K_HACHA, 'HachaX', 1.0, cual)
        F = m.piezas['Filo' + l]['caras']; F[:] = [[x[0] + x[1]*.0016, x[1], x[2], f'Fi{l}{x[3][5]}'] for x in F if x[3].startswith('Brasa')]; [m.mats.setdefault(f'Fi{l}{i}', dict(m.mats[f'Brasa{i}'])) for i in range(7)]; m.pieza('Rojo' + l, G_, nom, .002); m.en(nom)

# ------------------------------------------------------------------------------ la Furia: las brasas del pelo y las llamas
def separa_fuego(m):
    """El pelo que es fuego pasa a su propio material: es el que se enciende."""
    m.mats.setdefault('PeloF', dict(m.mats['Pelo']))
    for q in m.piezas.values():
        for f in q['caras']:
            b, *r = f[3].split('|')
            if b not in ('Pelo', 'Piel'): continue
            x, g, z = (float(c) for c in f[2])
            if x > .055 and x > 2.6*g*.80 and g > 1.35*z: mt = 'PeloF' + ('|' + r[0] if r else ''); m.mats.setdefault(mt, m.mats[f[3]]); f[3] = mt
LLAMAS = {}                                                     # pieza -> (hacia dónde sube, tamaño): las mueve ardor() en cada clip
def llamas_vivas(m):
    """Las lenguas de fuego de cuando se enoja: detrás de las orejas, en la nuca y en el hombro peludo. Cada una es una pieza, apagada."""
    LLAMAS.clear(); az = random.Random(5); L = []
    for sg, l in LADOS:
        for i in range(5): L.append(('Cabeza', h_(sg*(.330 + .012*i), .10 - .06*i, -.17 - .010*i), uni(V(sg*.62, 1, -.75)), az.uniform(.20, .32), .038))
    for i in range(9): g = 180 + (i - 4)*17 + az.uniform(-5, 5); L.append(('Cuello', V(math.sin(math.radians(g))*.28, 1.60 + az.uniform(-.05, .05), .03 + math.cos(math.radians(g))*.24), uni(V(math.sin(math.radians(g))*.5, 1, math.cos(math.radians(g))*.7)), az.uniform(.20, .34), .042))
    fb = musculos(-1)[0]
    for i in range(8): t = az.uniform(.02, .75); q, n = fb(az.uniform(-70, 70), t); L.append(('BrazoI', q, uni(n*.6 + Y), az.uniform(.14, .24), .030))
    for i, (pa, p, d, L_, w) in enumerate(L): n = f'Llama{i:02d}'; m.pieza(n, p, pa, .002); PO.lengua_fuego(m, p, d, L_, w, az, 3); LLAMAS[n] = (d, L_)

# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    H.materiales(m); RO.materiales_ropa(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.14, .02, .01), (1.0, .10, .03), 1.15); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('Tajo', (.20, .06, .01), (1.0, .30, .04), 1.2); W('TajoB', (.20, .12, .04), (1.0, .72, .28), 1.6); m.material('Polvo', (.30, .24, .20), rug=.95); m.material('Humo', (.16, .15, .16), rug=.95)
LUCES_ = ()
def armar(m, clases=CLASES):
    """Todo él con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, orejas, cola, manos y patas."""
    global LUCES_
    for d in (EJES_MANO, EJE_OJO, EJE_COM): d.clear()
    cuerpo(m); cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                           # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try:
        orejas_vivas(m)
        for s in (1, -1): ojo_vivo(m, s); ceja(m, s, H.O.OJOS['clasico']['ceja'])
        pelo_cabeza(m)
    finally: en_cara.__defaults__ = antes
    for s in (1, -1): brazo(m, s); pierna(m, s); H.trapecio(m, s); pelaje_pata(m, s)
    viste(m, 'sin_armadura', pelaje_torso, m); viste(m, 'sin_pantalones', pelaje_cadera, m)
    for s in (1, -1): viste(m, 'sin_armadura', H.nuca_y_clavicula, m, s); viste(m, 'sin_armadura', hombro_peludo, m, s); viste(m, 'sin_armadura', pelaje_brazo, m, s); viste(m, 'sin_pantalones', pelaje_pierna, m, s, True, False); viste(m, 'sin_zapatos', pelaje_pierna, m, s, False, True)
    copete_vivo(m); gorguera_viva(m); cola_viva(m)
    with taller(m, {'Chispas': T0}): viste(m, 'sin_armadura', chispas, m, Quieto(m))
    with taller(m): berserker_vivo(m)                                                                                   # pedir una pieza que ya existe solo la elige
    llamas_vivas(m); m.pieza('Furia', V(0, 1.0, 0), 'Cadera', .002)                                                     # Furia: un hueso sin nada; su escala dice cuánto arde
    import rottweiler_adornos as AD; AD.efectos(m); GV.EFECTOS = AD.EFECTOS + ('Llama',); separa_fuego(m)
    LUCES_ = GV.LUCES_ = RV.LUCES_ = tuple(sorted({n.split('|')[0] for n, q in m.mats.items() if q['emis'] is not None})); m.extra = dict(estado={n: dict(q) for n, q in _estado().items()}, luces=LUCES_)
def _estado(): return dict(GOLA=GOLA, RUE=RUE, FU={k: v for k, v in FU.items() if k != 'alto'}, EJE_COM=EJE_COM, EJE_DOBLEZ=EJE_DOBLEZ, EJES_MANO=EJES_MANO, EJE_OJO=EJE_OJO, PUE=PUE, LLAMAS=LLAMAS)
def despierta(m):
    """El modelo recién traído del horno: vuelve a llenar las medidas que se anotan al armarlo."""
    global LUCES_
    for n, q in _estado().items(): q.clear(); q.update(m.extra['estado'][n])
    FU.clear(); FU.update(m.extra['estado']['FU']); LUCES_ = GV.LUCES_ = RV.LUCES_ = m.extra['luces']; return m
efectos_de = GV.efectos_de
def luz(m, dirs=90): return RV.luz(m, dirs, tinte=(.97, .95, .97))
def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90, rareza='superior', guarda=None):
    H.FUEGO_DE[0] = rareza; RO.pal(rareza, 'berserker'); m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import rottweiler_clips as K; K.animar(m, sys.modules[__name__], escala, solo, guarda)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def desviste(m, puesto, clase='berserker', modo=''):
    """Deja solo lo que se vería con esa ropa. puesto: {ranura: rareza}."""
    from bipedo import punta
    m.puntas = {n: punta(m, {n: m.piezas[n]['pivote']}, n) for n in m.orden if m.piezas[n]['caras']}; va = {''} | {('sin_' + r) for r in RANURAS if r not in puesto} | set(puesto) | {f'{r}_{q}' for r, q in puesto.items()}
    for q in m.piezas.values(): q['caras'] = [f for f in q['caras'] if ranura_de(f[3]) in va]
    return m

if __name__ == '__main__':
    import rottweiler_vivo as G_
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/rottweiler/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G_.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40)), rareza=op.get('rareza', 'superior'), guarda=op.get('guarda')); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G_.desviste(m, ro).escribir(sal, piel=True, sueltas=G_.efectos_de(m)))
