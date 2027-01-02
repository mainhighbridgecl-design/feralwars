"""Rottweiler: diseño en 3D del berserker de los perros. No necesita Godot ni nada fuera de numpy.

Quién es: cuida el fuego de la fragua desde cachorro, y un día el fuego se quedó con él. Su pelo es carbón y sus manchas, brasas: cuando se enoja se le encienden. Forjó él mismo todo
lo que lleva. Nadie se le acerca, y así le gusta. Lo que nadie sabe: las noches de helada se acuesta afuera, en la puerta del que no tiene leña, y se va antes de que despierten.

Es el de hoy: negro y fuego, ropa roja con negro, dos hachas de acero, una púa en el hombro y la huella en el pecho. Lo suyo, y no de los otros perros: pelo corto y apretado sobre
puro músculo, cuello de toro, cabeza ancha con el hocico corto, las dos manchas de fuego que le hacen de cejas, orejas chicas dobladas hacia adelante, la cola entera, como nace, y
chispas viejas que se le quedaron metidas en el lomo.

  python3 herramientas/rottweiler.py salida.glb [--pose=solo] [--luz=90]

Se arma ya en su pose. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha). La ropa está en rottweiler_ropa.py.

De golden_retriever.py se usan solo las herramientas, en una copia privada (G): cómo se pide una mano en el mango, cómo se dobla el cuerpo, cómo se arma una mano. Al Golden no se
le mueve un pelo.
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia privada de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_del_rottweiler'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
    try: sp.loader.exec_module(q)
    finally:
        for k, v in antes.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    return q

G = copia('golden_retriever')
from prismas import *
from chapas import superficie, linea, chapa, relieve, ribete, pano, espejado
from raton_ladron import bola, aro, disco, tela, costura, cuerda
from golden_retriever import c_, X, Y, Z, polar, frente, gau, tabla, CORTO, RAIZ

NOMBRE = G.NOMBRE = 'Rottweiler'
# ------------------------------------------------------------------------------ colores
N0, N1, N2, N3, N4, N5, N6 = c_('#a5a3ad', '#73717b', '#504e58', '#3a3840', '#2a282e', '#1f1d22', '#151317')           # el carbón: del brillo a la raíz
F0, F1, F2, F3, F4, F5 = c_('#ffcd8e', '#ea9746', '#c86b27', '#9a471b', '#6a2b11', '#421909')                          # el fuego de las manchas
U0, U1, U2 = c_('#4b464f', '#1d1a20', '#0d0b0f')                                                                      # trufa, borde de los ojos, uñas
PAD, PAD2 = c_('#2f2a30', '#51464a')
BOCA, LENGUA, LENGUA2, ENCIA, ROSA, ROSA2 = c_('#4a1016', '#f07b80', '#bf4a57', '#6b2a33', '#c98f84', '#9a6660')
DI0, DI1 = c_('#fff6e2', '#ecd9b4'); HI0, HI1, HI2 = c_('#dfe6ee', '#98a1ae', '#565d69')                                  # dientes y el colmillo de fierro
for _k, _v in dict(D0=N1, D1=N2, D2=N3, D3=N4, D4=N5, D5=N6, D6=N6, C0=F1, C1=F2, C2=F3, C3=F4, U0=U0, U1=U1, U2=U2, PAD=PAD, PAD2=PAD2, BOCA=BOCA, LENGUA=LENGUA, LENGUA2=LENGUA2, ENCIA=ENCIA, ROSA=ROSA, ROSA2=ROSA2).items(): setattr(G, _k, _v)
BRASAS = (((.20, .012, .003), .60), ((.48, .030, .004), .75), ((.80, .072, .006), .85), ((1.0, .15, .010), .95), ((1.0, .28, .028), 1.05), ((1.0, .46, .075), 1.20), ((1.0, .72, .26), 1.50))      # de la raíz a la punta, cuando se enciende
G.LUCES = LUCES = G.LUCES + tuple(f'Brasa{i}' for i in range(len(BRASAS))) + ('Chispa', 'Llama0', 'Llama1', 'Llama2')
LISO = ((0, .70), (.30, 1.0), (.68, .74), (1, .06))                                                                     # el pelo corto: ancho, pegado y de punta redonda

# ------------------------------------------------------------------------------ medidas: pecho de barril, cuello de toro, brazos de herrero, piernas cortas
#          y      z     lado  adelante atrás
TRONCO = [(.850, -.012, .272, .222, .222), (.915, -.006, .264, .222, .216), (.990, .004, .280, .246, .222), (1.080, .012, .330, .288, .246), (1.170, .012, .384, .312, .268), (1.258, .004, .412, .300, .278), (1.338, -.006, .392, .252, .270), (1.408, -.008, .322, .206, .236), (1.470, .004, .254, .186, .204), (1.530, .022, .228, .180, .194)]
CADERA = [(.596, -.010, .120, .124, .128), (.650, -.012, .246, .208, .226), (.730, -.014, .312, .248, .268), (.808, -.012, .308, .238, .256), (.866, -.010, .284, .228, .232), (.920, -.006, .236, .190, .194)]
def musc(g, y):
    """Lo que el músculo le suma al tronco: pectorales, dorsales, paletas, abdomen y los surcos del medio."""
    a = frente(g); pec = .050*gau(a, 31, 22)*gau(y, 1.272, .072 if y > 1.272 else .050); este = -.026*gau(a, 0, 7)*gau(y, 1.265, .085); bajo = -.016*gau(a, 28, 24)*gau(y, 1.178, .020)
    ab = .016*gau(a, 14, 9)*(.5 + .5*math.cos((y - .966)/.078*2*math.pi))*(1 if .90 < y < 1.15 else 0) - .010*gau(a, 0, 4)*(1 if .88 < y < 1.17 else 0); ob = .012*gau(a, 52, 15)*gau(y, 1.02, .06)
    do = .034*gau(a, 112, 26)*gau(y, 1.165, .105); om = .030*gau(a, 146, 17)*gau(y, 1.300, .070); co = -.030*gau(a, 180, 8)*suave((y - .87)/.06)*suave((1.47 - y)/.06); lu = .020*gau(a, 163, 9)*gau(y, .985, .095); return pec + este + bajo + ab + ob + do + om + co + lu
_T0, P_C = tabla(TRONCO), tabla(CADERA)
def P_T(g, y, k=0.0): return _T0(g, y, k + musc(g, y))
P_T.eje = _T0.eje
en_torso = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cad = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
HOMBRO, CODO, MUNECA = V(.462, 1.306, -.016), V(.640, 1.020, -.058), V(.740, .752, .086)
INGLE, RODILLA, TOBILLO, PLANTA = V(.182, .735, -.010), V(.250, .446, .056), V(.268, .168, -.040), V(.278, .045, .128)
KM = 1.27
RB = lambda t: float(np.interp(t, (-.05, .10, .36, .68, .90, 1.05), (.142, .158, .150, .126, .112, .110)))
RA = lambda t: float(np.interp(t, (-.05, .10, .30, .62, .90, 1.02), (.112, .134, .140, .112, .092, .090)))
RM = lambda t: float(np.interp(t, (-.08, .10, .38, .72, .92, 1.05), (.166, .198, .190, .150, .124, .118)))
RC = lambda t: float(np.interp(t, (-.05, .10, .32, .66, .92, 1.04), (.114, .128, .122, .100, .094, .094)))
RBm = lambda e, t, sg: RB(t) + .020*max(0, e[2])*gau(t, .58, .20) + .026*max(0, -e[2])*gau(t, .46, .22) + .012*max(0, e[0]*sg)*gau(t, .20, .16)
RAm = lambda e, t, sg: RA(t) + .022*max(0, .75*e[0]*sg + .5*e[2])*gau(t, .24, .17) + .014*max(0, -e[0]*sg)*gau(t, .30, .16)
RMm = lambda e, t, sg: RM(t) + .026*max(0, e[2])*gau(t, .42, .24) + .016*max(0, -e[2])*gau(t, .40, .22) + .012*max(0, e[0]*sg)*gau(t, .30, .22)
RCm = lambda e, t, sg: RC(t) + .030*max(0, -e[2])*gau(t, .26, .18)
def ancho(y): return 30.0
HC = V(0, 1.752, .135); TC = V(0, -.005, .010)
def h_(x, y, z): return HC + V(x, y, z)
COLA = [(0, .742, -.215), (.022, .728, -.350), (.070, .754, -.478), (.138, .830, -.584), (.210, .940, -.650), (.268, 1.060, -.668)]      # entera, como nace: gruesa en la raíz y en alto
for _k in 'TRONCO CADERA P_T P_C en_torso en_cad HOMBRO CODO MUNECA INGLE RODILLA TOBILLO PLANTA KM RB RA RM RC ancho HC TC h_ COLA'.split(): setattr(G, _k, globals()[_k])
GESTO, EJES_MANO, EJE_OJO, AGARRE, Pose, ase, baston_en = G.GESTO, G.EJES_MANO, G.EJE_OJO, G.AGARRE, G.Pose, G.ase, G.baston_en

VIOLETA = (((.05, .008, .13), .60), ((.13, .016, .34), .80), ((.28, .040, .72), .95), ((.46, .10, 1.0), 1.05), ((.62, .24, 1.0), 1.15), ((.80, .52, 1.0), 1.30), ((.95, .84, 1.0), 1.55)); FUEGO_DE = ['comun']      # de qué color le arde: en el épico, violeta
def materiales(m):
    G.materiales(m)
    for i, (e, f) in enumerate(VIOLETA if FUEGO_DE[0] == 'epico' else BRASAS): m.material(f'Brasa{i}', tuple(min(.6, q*.30) for q in e), emis=e, fuerza=f, rug=.6)
    m.material('Chispa', (.30, .12, .03), emis=(1.0, .36, .05), fuerza=.62, rug=.6)
    for i, (e, f) in enumerate((((1.0, .20, .02), 1.2), ((1.0, .46, .06), 1.6), ((1.0, .80, .36), 2.1))): m.material(f'Llama{i}', tuple(q*.2 for q in e), emis=e, fuerza=f, rug=.6)

sube = lambda n, a=.45, y=.45, z=.20: min(1, max(0, a + y*n[1] + z*n[2]))
negro = lambda n, a=.36: mz(N6, mz(N2, N3, .45), sube(n, a, .52, .16))
fueg = lambda n, a=.46: mz(F4, F1, sube(n, a, .46, .18))
def miembro(a, b, lado, radio):
    """Brazo o pierna con músculos: radio(hacia dónde mira, t)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); S = uni(np.asarray(lado, float) - d*np.dot(lado, d)); N = np.cross(d, S); e = lambda g: S*math.cos(math.radians(g)) + N*math.sin(math.radians(g))
    f = superficie(lambda g, t: a + (b - a)*t + e(g)*radio(e(g), t), lambda g, t: a + (b - a)*t); f.e = e; f.d = d; return f
def forro(m, f, ts, col, n=20, tapas=(True, True)): m.loft([np.array([f(360*(i + .5)/n, t)[0] for i in range(n)]) for t in ts], col, tapas=tapas, jit=.035)

def pelito(m, p, d, n, L, w, g, c0, c1, abre=.10, dobla=.16, lado=0.0, mat='Pelo', perfil=LISO, jit_p=.05, hunde=.012):
    """Un mechón corto y apretado: sale casi acostado y la punta se pega al cuerpo."""
    n = uni(n); d = np.asarray(d, float); d = uni(d - n*np.dot(d, n)); s = np.cross(n, d); m.mechon(np.asarray(p, float) - n*hunde - d*.016, uni(d + n*(abre + .10) + s*lado), L, w, g, c0, c1, arriba=n, dobla=-n*dobla, quilla=.35, perfil=perfil, mat=mat, jit_p=jit_p)
def tinta(f, k, br=0):
    """(raíz, punta) de un mechón: f = cuánto de fuego tiene, k = 0, 1 o 2 para que no salgan todos iguales, br = cuánto brilla ahí el lomo."""
    a, b = ((N6, N3), (N6, N4), (N5, N3))[k % 3]; b = mz(b, N1, .55*br); u, v = ((F4, F1), (F4, F2), (F3, F1))[k % 3]; return mezcla(a, u, f), mezcla(b, v, f)

# ------------------------------------------------------------------------------ cabeza
#          z      y     lado  arriba abajo: ancha entre las orejas, frente apenas curva y un escalón marcado antes del hocico
CRANEO = [(-.300, .004, .112, .096, .092), (-.270, .006, .226, .168, .172), (-.184, .010, .336, .230, .248), (-.066, .012, .388, .252, .284), (.050, .008, .394, .248, .294), (.140, -.006, .370, .226, .282), (.204, -.028, .320, .186, .252), (.250, -.054, .248, .134, .206), (.278, -.076, .166, .078, .136)]
CANO = ((.140, -.072, .232, .140, .160), (.218, -.084, .212, .130, .150), (.300, -.094, .194, .118, .134), (.380, -.100, .178, .108, .120), (.444, -.103, .158, .096, .104), (.486, -.105, .124, .074, .080), (.506, -.105, .070, .044, .046))
ABRE = lambda: GESTO.get('boca', 'cerrada') == 'abierta'
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.4], [-d])[0]
def fuego(q):
    """Cuánto de fuego hay en ese punto de la cara: los costados del hocico, las mejillas y el mentón. El puente, la frente y alrededor de los ojos, negros."""
    x, y, z = float(q[0]), float(q[1]), float(q[2]); ax = abs(x); ho = suave((z - .165)/.040)*suave((-.048 - y + .10*max(0, ax - .12))/.018)*(suave((ax - .062)/.020) if y > -.20 else 1.0)
    me = suave((-.088 - y - .55*max(0, .075 - z) + .10*max(0, ax - .30))/.022)*suave((z + .085)/.030); return min(1.0, max(ho, me))
def mezcla(a, b, f): return mz(a, F5, min(1, f*2)) if f < .5 else mz(F5, b, min(1, f*2 - 1))                                    # del carbón al fuego se pasa por el café tostado
def tono(q, n, a=.36): return mezcla(negro(n, a), fueg(n), fuego(q))
def color_cabeza(u, k, c, n): return tono(c - HC, n)

def cabeza(m):
    m.pieza('Cuello', (0, 1.400, .010), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=22, p=2.15, fase=.5) for y, z, a, b, c in ((1.330, -.012, .312, .216, .250), (1.410, -.002, .286, .206, .236), (1.490, .018, .266, .200, .222), (1.570, .042, .256, .194, .216), (1.650, .064, .250, .186, .214))], lambda u, k, c, n: mz(negro(n, .34), fueg(n, .34), .75*suave((n[2] - .80)/.15)*suave((u - .30)/.3)), jit=.04)
    m.pieza('Cabeza', (0, 1.520, .056), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=36, p=2.25, fase=.5) for z, y, a, b, c in [tuple(curva([(i/(len(CRANEO) - 1), np.array(q)) for i, q in enumerate(CRANEO)], u)) for u in np.linspace(0, 1, 15)]], color_cabeza, jit=.02); ab = ABRE()
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.6, fase=.5) for z, y, a, b, c in CANO], lambda u, k, c, n: tono(c - HC, n) if n[1] > -.62 or not ab else BOCA, jit=.02)
    P = [(0, .108, .208), (0, .052, .246), (0, .026, .308), (0, .012, .384), (0, -.004, .456)]; secs = []              # el puente: ancho y recto, negro hasta la nariz
    for i, (q, w, h) in enumerate(zip(P, (.066, .088, .094, .088, .074), (.016, .030, .026, .022, .018))): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .040, n=12, p=2.5, fase=.5))
    m.loft(secs, lambda u, k, c, n: negro(n, .42), jit=.02)
    for sg in (1, -1): belfo(m, sg); quijada(m, sg)
    boca(m); nariz(m)

def quijada(m, sg):
    """El músculo de morder: un bulto duro entre la mejilla y la oreja."""
    m.en('Cabeza'); c = h_(sg*.300, -.120, .020); bola(m, c, (.105, .135, .150), lambda u, k, cc, n: tono(cc - HC, n), n=16, eje=uni(V(sg*.10, 1, .30)), jit=.03)

#        z      x     y      a     b     c
BELFO = ((.100, .196, -.140, .026, .044, .044), (.166, .192, -.150, .054, .084, .086), (.240, .172, -.158, .076, .110, .114), (.316, .146, -.163, .088, .118, .124), (.386, .118, -.163, .090, .114, .120), (.446, .092, -.156, .082, .098, .100), (.486, .070, -.147, .062, .070, .070), (.508, .056, -.140, .026, .028, .028))
def belfo(m, sg):
    """El labio de arriba: firme y grueso, con el borde negro. gruñe: lo levanta y muestra el colmillo."""
    m.en('Cabeza'); ab = ABRE(); s = GESTO.get('sonrisa', -.25); gr = GESTO.get('gruñe', 0.0)*(1.0 if sg > 0 else .65); sp = max(0.0, s)                                               # sp: la risa levanta el labio entero, no solo la comisura
    m.loft([ovalo(h_(sg*(x + .010*gr*gau(z, .36, .10) + .012*sp*gau(z, .24, .10)), y + (.045 if s < 0 else .085)*s*max(0, (.30 - z)/.16) + .034*gr*gau(z, .37, .11) + .034*sp*gau(z, .34, .13), z), X, Y, a*(1 + .08*gr), b, c*(1 - .34*gr*gau(z, .37, .12) - .26*min(1.3, sp)*gau(z, .35, .14)), n=18, p=2.25, fase=.5) for z, x, y, a, b, c in BELFO], lambda u, k, c, n: tono(c - HC, n) if not (ab and n[1] < -.42 and n[0]*sg < .35 and c[2] - HC[2] < .48) else (mz(ENCIA, BOCA, .45) if n[1] > -.75 else BOCA), jit=.02)
    for i, (z, dy) in enumerate(((.436, .010), (.398, -.024), (.350, .008), (.306, -.030), (.262, .000))):               # los poros del bigote y sus pelos, cortos y negros
        q = m.pegar(['Cabeza'], [h_(sg*.60, -.145 + dy, z)], [V(-sg, 0, 0)])[0]
        if q: p, n = q; m.gema(p + n*.001, n, .0085, .0032, F5, 'Pelo', n=6, jit_p=0); d = uni(V(sg*1, .02 - .14*(i % 2), -.22)); L = .078 - .006*i; m.tubo([p + d*L*t + V(0, -.14, -.20)*L*t*t for t in np.linspace(0, 1, 5)], [.0032*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 5)], N6, 'Pelo', n=4, jit=0)

def diente(m, p, d, L, r, cols=None):
    cols = cols or (DI1, DI0, DI0, DI0); n = 7; d = uni(d); S, N = marco(d, Z); m.loft([np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a)*.85)*r*w for a in (2*math.pi*(k + .5)/n for k in range(n))]) for t, w in ((-.15, .95), (.10, 1.0), (.50, .78), (.82, .40), (1, .05))], list(cols), 'Piel' if cols[0] is DI1 else 'Metal', jit=.02, jit_p=.01)
def boca(m):
    """Cerrada: una raya firme, sin sonrisa, y dos colmillos de abajo que le asoman por fuera. El derecho se le quebró mordiendo un yunque; se hizo uno de fierro."""
    ab = ABRE(); m.en('Cabeza'); s = GESTO.get('sonrisa', -.25); gru = GESTO.get('gruñe', 0.0)
    for sg in (1, -1):
        gr = gru*(1.0 if sg > 0 else .65); P = [h_(0, -.146, .512)]
        for z, x, y, a, b, c in [q_ for q_ in BELFO[::-1] if q_[0] > .15]: t = math.radians(np.interp(z, (.18, .25, .32, .40, .48), (-34, -50, -60, -66, -78))); sp = max(0.0, s); cc = c*(1 - .34*gr*gau(z, .37, .12) - .26*min(1.3, sp)*gau(z, .35, .14)); P.append(h_(sg*(x + .010*gr*gau(z, .36, .10) + .012*sp*gau(z, .24, .10) + (a*(1 + .08*gr) + .002)*math.cos(t)), y + (.045 if s < 0 else .085)*s*max(0, (.30 - z)/.16) + .034*gr*gau(z, .37, .11) + .034*sp*gau(z, .34, .13) + (cc + .002)*math.sin(t), z))
        fin = P[-1]; P += [fin + V(sg*x, y*(1 if s > 0 else -.55), z) for x, y, z in ((.012, .020, -.024), (.012, .034, -.046))]; m.tubo(P, [.0095, .0098, .0110, .0122, .0130, .0132, .0128, .0118, .0100, .0045][-len(P):], U1, 'Piel', n=6, jit=.02)
    m.pieza('Mandibula', h_(0, -.150, .070), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.7, fase=.5) for z, y, a, b, c in ((.018, -.238, .214, .040, .078), (.110, -.254, .206, .040, .088), (.210, -.262, .186, .040, .088), (.300, -.264, .162, .040, .082), (.376, -.260, .138, .040, .074), (.434, -.252, .108, .036, .062), (.468, -.244, .070, .026, .042))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(fueg(n, .34), N5, .85*suave((abs(c[0]) - .10)/.05)*suave((-.10 - n[1])/.4)*(c[2] - HC[2] < .20)), jit=.02)
    if not ab:
        for sg in (1, -1): diente(m, h_(sg*.100, -.236, .478), V(sg*.24, 1, .22), .108 if sg > 0 else .092, .0230 if sg > 0 else .0250, None if sg > 0 else (HI2, HI1, HI0, HI0))
        if gru: [diente(m, h_(sg*.112, -.196, .436), V(sg*.05, -1, .08), .060*gru, .0180) for sg in (1, -1)]
        return
    m.en('Cabeza'); bola(m, h_(0, -.158, .110), (.160, .092, .100), BOCA, 'Piel', n=12, jit=.03)
    for sg in (1, -1): diente(m, h_(sg*.086, -.192, .432), V(sg*.06, -1, .06), .084, .0215); [diente(m, h_(sg*x, -.188, z), V(0, -1, 0), .034, .0175) for x, z in ((.122, .366), (.140, .304), (.152, .244))]; [diente(m, h_(sg*x, -.182, z), V(0, -1, .05), .026, .0125) for x, z in ((.018, .470), (.046, .462))]
    m.en('Mandibula'); bor = [(.198, -.214, .066), (.190, -.214, .168), (.168, -.216, .270), (.142, -.216, .354), (.108, -.212, .418), (.056, -.208, .454)]; bor = bor + [(0, -.206, .462)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0125]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg in (1, -1): diente(m, h_(sg*.086, -.214, .412), V(sg*.12, 1, .06), .088, .0220, None if sg > 0 else (HI2, HI1, HI0, HI0)); [diente(m, h_(sg*x, -.214, z), V(0, 1, .04), .026, .0125) for x, z in ((.018, .446), (.046, .438))]; [diente(m, h_(sg*x, -.218, z), V(0, 1, 0), .030, .0165) for x, z in ((.136, .330), (.154, .262))]
    f = GESTO.get('lengua', .0); m.pieza('Lengua', h_(0, -.200, .160), 'Mandibula'); se = []
    for i, (z, y, a, g) in enumerate(((.050, -.214, .080, .020), (.140, -.196, .104, .022), (.236, -.190, .104, .022), (.316, -.194, .092, .020), (.372, -.202, .074, .016), (.402, -.208, .034, .009))):
        dy, dz = 0, 0
        if f: dy, dz = -f*(.0 if i < 3 else (.004, .050, .150)[i - 3]), f*(.0 if i < 3 else (.060, .106, .098)[i - 3]); a *= 1 + .20*f*(i > 2)
        N = Y if not f or i < 4 else uni(V(0, .5, 1)); se.append(np.array([h_(0, y + dy, z + dz) + X*a*q_ + N*g*h for q_, h in ((-1, 0), (-.74, .9), (-.3, 1.05), (0, .5), (.3, 1.05), (.74, .9), (1, 0), (.6, -.7), (0, -.9), (-.6, -.7))]))
    m.loft(se, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .30 + .7*u)), 'Piel', jit=.02)

def nariz(m):
    """Ancha, negra y chata."""
    m.pieza('Nariz', h_(0, -.030, .450), 'Cabeza'); per = ((.034, .044), (.068, .036), (.088, .008), (.076, -.022), (.044, -.036), (.015, -.052), (-.015, -.052), (-.044, -.036), (-.076, -.022), (-.088, .008), (-.068, .036), (-.034, .044)); yc = -.032; q = lambda z, k, dy=0.0: np.array([h_(x*k, yc + y*k + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.424, 1.05), q(.474, 1.05), q(.508, .93, .002), q(.526, .62, .006), q(.532, .26, .010)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .14 + .75*n[1]))), 'Trufa', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.028, yc - .014, .528), h_(sg*.050, yc - .004, .515), h_(sg*.072, yc + .013, .488)], [.0092, .0136, .0076], U2, 'Piel', n=6, aplana=.7)
    m.gema(h_(-.034, yc + .034, .512), uni(V(-.25, .75, .62)), .0165, .0045, V(1, 1, 1), 'Brillo', n=7, aplana=.5)
    m.tubo([h_(0, yc - .050, .516), h_(0, yc - .086, .514), h_(0, yc - .118, .510)], [.0088, .0088, .0095], U2, 'Piel', n=5)

# ------------------------------------------------------------------------------ ojos: de botón, más chicos que los de los otros, con la fragua adentro
G.en_cara = en_cara
O = copia('golden_retriever_ojos', golden_retriever=G)
SEIS = ('clasico', 'grande', 'sol', 'ovalado', 'chiquito'); ESTILO = 'clasico'
O.OJOS['clasico'].update(az=25.5, el=8.5, R=.106, sale=.034, ceja=29.0); O.OJOS['grande'].update(az=26.0, el=9.0, R=.120, sale=.036, ceja=31.5); O.OJOS['sol'].update(az=26.0, el=9.0, R=.112, sale=.036, ceja=30.0); O.OJOS['ovalado'].update(az=25.0, el=9.0, R=.108, sale=.036, ceja=30.5); O.OJOS['chiquito'].update(az=27.0, el=8.0, R=.086, sale=.030, ceja=28.5)
O.D2, O.D3, O.C1 = N4, F3, F3                                                                                         # el párpado, negro; el borde y la bolsita de abajo, de fuego: si no, el ojo se pierde en la cara
FONDO = ((.30, .050, .006), (.95, .28, .035))                                                                       # el reflejo de abajo: la boca del horno
def ensancha(P, c, n, sg, linea=None):
    """La funda del párpado, más ancha hacia la oreja: a media asta dejaba el brillo afuera. Negra sobre negro, abierta no se nota. linea: [(x, y)] del borde de abajo, que no se toca."""
    la = uni(X*sg - n*np.dot(X*sg, n)); ar = np.cross(n, la)*sg; o = []
    for v in np.asarray(P, float) - c:
        r = max(1e-9, np.linalg.norm(v)); x, y = math.degrees(math.atan2(v @ la, v @ n)), math.degrees(math.asin(max(-1, min(1, (v @ ar)/r)))); y0 = float(np.interp(x, *zip(*linea))) if linea else 22*math.sqrt(max(0, 1 - min(1, abs(x)/38)**2)); a = math.radians(x + 11*suave((y - y0 - 4)/9)*suave((x - 2)/14)*(abs(x) < 80)); e = math.radians(y); o.append(c + (n*math.cos(a)*math.cos(e) + la*math.sin(a)*math.cos(e) + ar*math.sin(e))*r)
    return np.array(o)
def ojo(m, sg, nombre):
    q = O.OJOS[nombre]; antes = q['fondo']; q['fondo'] = FONDO if not GESTO.get('furia') else ((.75, .10, .010), (1.6, .62, .10)); m.mats.pop('IrisMedio', None); m.mats.pop('IrisLuz', None); O.ojo(m, sg, nombre); q['fondo'] = antes
    F = m.piezas['Pupila' + ('D' if sg > 0 else 'I')]; c = np.asarray(F['pivote'], float)                                           # los brillos, más pegados al globo: con el párpado a media asta asomaban por encima, y en una cara negra se ve
    for x in F['caras']:
        if x[3] == 'Brillo': x[0] = c + (x[0] - c)*(1 - .0045/(q['R'] + .0225))
    for x in m.piezas['Parpado' + ('D' if sg > 0 else 'I')]['caras']: x[0] = ensancha(x[0], c, en_cara(m, sg*q['az'], q['el'], ('Cabeza',))[1], sg)
def ceja(m, sg, el):
    """Las dos manchas de fuego sobre los ojos. En él son las cejas, y con ellas lo dice todo."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*22.5, el, ('Cabeza', 'Parpado' + l)); p = p + nn*.006; m.pieza('Ceja' + l, p - nn*.15, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b; az = random.Random(15 + sg)
    for j, (dy, n_) in enumerate(((.022, 5), (-.004, 6))):
        for i in range(n_):
            t = (i - (n_ - 1)*.42)/(n_*.46); w = t*.078/.27; ni = uni(nn*math.cos(w) + a*math.sin(w)); ai = uni(a*math.cos(w) - nn*math.sin(w)); q = p + (ni - nn)*.27 + b*(dy + .030*t - .010*t*t) + ni*.003
            m.mechon(q, uni(ai*(.90 + .10*t) + b*(.52 - .20*t) + ni*(.05 - .16*max(0, t))), .088*az.uniform(.92, 1.08)*(1 - .16*abs(t)), .0265, .020, (F3, F4)[(i + j) % 2], (F1, F2)[(i + j) % 2], arriba=ni, dobla=-ni*.40, quilla=.4, perfil=CORTO)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
def oreja(m, sg):
    """Chica, en triángulo y doblada hacia adelante; nace a la altura de la coronilla y la ensancha. La izquierda tiene el agujero de una chispa."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Oreja' + l, h_(sg*.262, .176, -.040), 'Cabeza'); az = random.Random(133 + sg); at = GESTO.get('orejas', 0.0); al = GESTO.get('alerta', 0.0)          # orejas: 1 = echadas hacia atrás
    C_ = [(0, V(.190, .176, -.050)), (.14, V(.272, .226 + .02*al, -.040)), (.30, V(.354, .206 + .03*al, -.014)), (.48, V(.402, .130 + .03*al, .024)), (.68, V(.416, .036 + .03*al, .058)), (.87, V(.410, -.050 + .02*al, .084)), (1, V(.400, -.104 + .02*al, .096))]
    if at: C_ = [(t, mz(q, V(.226 + .25*t, .176 - .05*t - .30*t*t, -.055 - .24*t), at)) for t, q in C_]
    an = lambda t: float(np.interp(t, (0, .10, .24, .42, .62, .82, .94, 1), (.080, .118, .136, .130, .102, .060, .028, .006))); ce = lambda t: h_(*(curva(C_, t)*V(sg, 1, 1)))
    def ejes(t):
        d = uni(ce(min(1, t + .03)) - ce(max(0, t - .03))); N = uni(mz(V(sg*.12, 1, .10), V(sg*.86, .12, .46 - .7*at), suave((t - .08)/.36))); N = uni(N - d*np.dot(N, d)); return d, np.cross(d, N), N
    ts = (0, .06, .13, .21, .30, .40, .50, .60, .70, .79, .87, .94, 1.0); K = 11; xs = np.linspace(-1, 1, K); se = []
    for t in ts: d, W, N = ejes(t); w = an(t); g = .040*(1 - .50*t); se.append(np.array([ce(t) + W*w*x + N*g*(1 - .80*x*x) for x in xs] + [ce(t) + W*w*x - N*g*(.40 - .30*x*x) for x in xs[::-1][1:-1]]))
    m.loft(se, lambda u, k, c, n: mz(N6, N3, min(1, max(0, .20 + .55*n[1] + .30*u))) if k < 10 else mz(ROSA2, N5, .72) if 12 < k < 17 else N6, jit=.035)
    for j, (u0, nn_) in enumerate(((.16, 4), (.30, 5), (.46, 5), (.62, 4), (.78, 3))):
        for i in range(nn_): x = ((i + .5)/nn_*2 - 1)*.84; d, W, N = ejes(u0); c0, c1 = tinta(0, i + j, .5 if u0 < .35 else .15); pelito(m, ce(u0) + W*an(u0)*x + N*(.040*(1 - .5*u0)*(1 - .8*x*x) + .004), d - W*x*.18, uni(N + W*x*.35), .098*az.uniform(.92, 1.08), .040, .010, c0, c1, abre=.05)
    if sg > 0: d, W, N = ejes(.60); c = ce(.60) + W*.030; m.gema(c + N*.034, N, .0200, .003, F3, 'Pelo', n=9, jit_p=0); m.gema(c + N*.0365, N, .0135, .003, U2, 'Piel', n=9, jit_p=0)

def pelusa(m):
    """El pelo corto de la cara, peinado de la nariz hacia atrás. Entre los ojos y el hocico, limpio: ahí se lee la expresión."""
    m.en('Cabeza'); az = random.Random(252); foco = h_(0, -.050, .440); Q = []; tapa = GESTO.get('_tapa')
    def mata(q, L, w, g, a, b):
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n)); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.006 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; pelito(m, p, d, n, L*az.uniform(.90, 1.10), w, g, a, b, abre=.02, dobla=.12, lado=az.uniform(-.07, .07), hunde=.006)
    for j, e in enumerate((50, 40, 30, 20, 10, 0, -10, -20, -30, -40, -50)):
        for i in range(5): Q.append((j, i, 54 + 10.5*i + (5 if j % 2 else 0) - (8 if e < -20 else 0) - (8 if e > 45 else 0), e, .098 + .010*i, .034 + .002*i))
    for sg in (1, -1):
        for (j, i, a, e, L, w), q in [(z, en_cara(m, sg*z[2], z[3])) for z in Q]:
            if q is None or a > 100: continue
            f = fuego(q[0] - HC); c0, c1 = tinta(f, i + j*2, .25*(e > 20)); mata(q, L, w, .011, c0, c1)

def copete(m, arriba=True):
    """La coronilla y la nuca: pelo corto y acostado hacia atrás. arriba: desde qué ángulo se dibuja (True = todo; con casco, solo la nuca)."""
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); az = random.Random(208); F = []; TE = V(0, .02, -.02)
    for j, (el, n, wd, L, w) in enumerate(((62, 5, 30, .096, .040), (73, 7, 46, .108, .042), (84, 8, 54, .114, .042), (95, 9, 62, .120, .044), (106, 9, 66, .124, .046), (117, 10, 74, .128, .046), (128, 10, 78, .130, .047), (139, 10, 80, .132, .048), (150, 10, 80, .134, .048), (161, 9, 76, .136, .048), (172, 9, 72, .138, .048), (183, 8, 66, .138, .048), (194, 8, 62, .130, .048), (205, 7, 56, .120, .046))):
        for i in range(n): F.append((j, i, ((i + .5)/n*2 - 1)*wd + (2.0 if j % 2 else -2.0), el, L, w))
    def rayo(a, el): e = math.radians(el); r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(e), math.cos(math.radians(a))*math.cos(e)); return HC + TE + r*1.3, -r
    R_ = [rayo(a, el) for _, _, a, el, _, _ in F]; pega = m.pegar(['Cabeza'], [q[0] for q in R_], [q[1] for q in R_])
    for (j, i, a, el, L, w), q in zip(F, pega):
        if q is None or el < (0 if arriba is True else float(arriba)): continue
        p, n = q; e = math.radians(el); d = V(.22*math.sin(math.radians(a)), math.cos(e), -math.sin(e)); c0, c1 = tinta(0, i*2 + j, .55*gau(el, 88, 26)); pelito(m, p, d, n, L*az.uniform(.94, 1.06), w, .012, c0, c1, abre=.05, lado=az.uniform(-.05, .05), hunde=.006)

def gorguera(m, E, viento=V(0, 0, 0), vestido=False, corta=1.0):
    """No tiene melena: el cuello de toro, con el pelo corto y dos pliegues de cuero en la nuca."""
    m.pieza('Gorguera', (0, 0, 0)); az = random.Random(229)
    for j, (pz, y, z, a, f, b, N) in enumerate((('Pecho', 1.392, -.006, .352, .222, .264, 26), ('Cuello', 1.436, .002, .300, .216, .250, 26), ('Cuello', 1.482, .014, .280, .212, .238, 25), ('Cuello', 1.528, .028, .270, .206, .230, 24), ('Cuello', 1.574, .042, .264, .200, .226, 24), ('Cuello', 1.620, .056, .260, .194, .222, 23), ('Cuello', 1.664, .068, .256, .188, .218, 22))):
        if vestido and j == 0: continue
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-3, 3); d = polar(g); c = math.cos(math.radians(g)); G_ = frente(g); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); fu = suave((34 - G_)/12)*suave((j - 1.5)/2); c0, c1 = tinta(fu, i*2 + j, .45*gau(G_, 150, 40))
            pelito(m, q, uni(-E.giro(pz, Y) + D*.05), uni(D + E.giro(pz, Y)*.25), .124*az.uniform(.92, 1.08), .044, .014, c0, c1, abre=.08, lado=az.uniform(-.06, .06))

# ------------------------------------------------------------------------------ el pelaje, sin nada puesto: carbón, y fuego en la cara, los guantes y las patas
def pecho_fuego(a, y): return 0.0                                                                                        # los de verdad tienen dos manchas ahí; la regla de Rober es ningún dibujo en el pecho
def pelaje_torso(m, tapa=None):
    """tapa(a, y): donde la ropa lo cubre, para no dibujarlo."""
    az = random.Random(252); pz = lambda y: 'Pecho' if y > 1.14 else 'Torso'; ys = np.arange(1.420, .895, -.052)
    for j, y in enumerate(ys):
        n = int(round(np.interp(y, (.90, 1.0, 1.25, 1.42), (20, 22, 27, 24))))
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + 180 + az.uniform(-2, 2); a = frente(g)
            if tapa and tapa(a, y): continue
            p, nn = en_torso(g, y); br = max(.55*gau(a, 150, 24)*gau(y, 1.30, .10), .45*gau(a, 30, 20)*gau(y, 1.22, .07), .30*gau(a, 112, 24)*gau(y, 1.20, .10)); c0, c1 = tinta(pecho_fuego(a, y), i + j*2, br); la = np.cross(Y, nn)
            m.en(pz(y)); pelito(m, p, uni(uni(en_torso(g, y - .05)[0] - p) + la*math.sin(math.radians(g))*(.18 if a < 90 else -.10)), nn, .108*az.uniform(.92, 1.08), .049, .012, c0, c1, lado=az.uniform(-.06, .06))
def pelaje_cadera(m):
    az = random.Random(271); m.en('Cadera')
    for j, y in enumerate((.892, .842, .792, .742, .694)):
        n = 24
        for i in range(n): g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-2, 2); a = frente(g); p, nn = en_cad(g, y); c0, c1 = tinta(0, i + j*2, .30*gau(a, 140, 40)); pelito(m, p, uni(en_cad(g, max(.60, y - .05))[0] - p) if y > .70 else -Y, nn, (.100 if y > .76 else .076)*az.uniform(.94, 1.06), .048, .012, c0, c1, lado=az.uniform(-.06, .06))
def hombro_peludo(m, sg):
    """La bola del hombro."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(290 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .34, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.012, -.008, 0); perf = [(-.140, .136), (-.060, .166), (.020, .168), (.086, .140), (.132, .092), (.154, .030)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); f = superficie(lambda t, h: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*R(h) + ey*h, lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([f(360*(i + .5)/18, h)[0] for i in range(18)]) for h, r in perf], lambda u, k, cc, n: negro(n), jit=.04)
    for j, (h, n) in enumerate(((.128, 7), (.090, 11), (.044, 13), (-.004, 14), (-.052, 14), (-.100, 14))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-4, 4)
            if math.cos(math.radians(t)) < -.55: continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); c0, c1 = tinta(0, i*2 + j, .65*gau(h, .05, .06)); pelito(m, p, dn, nn, .118*az.uniform(.93, 1.07), .048, .013, c0, c1, lado=az.uniform(-.05, .05))
def trapecio(m, sg):
    """El lomo del hombro: baja del cuello a la bola del brazo. Es lo que le da cuello de toro."""
    m.en('Pecho'); m.loft([ovalo(V(sg*x, y, z), uni(V(-sg*.45, 1, 0)), Z, a, b, n=14, fase=.5) for x, y, z, a, b in ((.060, 1.500, -.030, .090, .150), (.170, 1.462, -.032, .104, .166), (.280, 1.404, -.034, .098, .160), (.380, 1.346, -.034, .080, .140), (.450, 1.300, -.034, .050, .100))], lambda u, k, c, n: negro(n), jit=.04); l = 'D' if sg > 0 else 'I'; az = random.Random(310 + sg)
    O = [(sg*x, z) for j, x in enumerate(np.arange(.185, .56, .046)) for z in np.arange(-.170 + .02*(j % 2), .150, .043)]; q = m.pegar(['Pecho', 'Hombro' + l], [V(x, 1.90, z) for x, z in O], [V(0, -1, 0)]*len(O))
    for i, ((x, z), r) in enumerate(zip(O, q)):
        if r is None or r[1][1] < .15: continue
        p, n = r; m.en('Pecho' if abs(x) < .34 else 'Hombro' + l); c0, c1 = tinta(0, i, .45*gau(abs(x), .34, .10)); bo = suave((abs(z + .02) - .035)/.085); pelito(m, p, mz(V(sg*1, -.35, 0), V(sg*.30, -1, .30*np.sign(z + .02)), bo), n, .112*az.uniform(.93, 1.07), .046, .013, c0, c1, lado=az.uniform(-.05, .05))          # arriba van hacia el hombro; en los bordes caen por el lomo y por el pecho
def nuca_y_clavicula(m, sg):
    """Los costados del cuello, por atrás y por adelante, donde el lomo del hombro se junta con la espalda y el pecho."""
    az = random.Random(330 + sg); LO = lambda x: float(np.interp(x, (.06, .17, .28, .38), (1.400, 1.350, 1.310, 1.290)))
    for fr in (-1, 1):
        O = [(sg*x, y) for j, y in enumerate(np.arange(1.545, 1.28, -.046)) for x in np.arange(.036 + .024*(j % 2), .40, .047) if y > LO(x)]; q = m.pegar(['Pecho'], [V(x, y, fr*1.2) for x, y in O], [V(0, 0, -fr)]*len(O))
        for i, ((x, y), r) in enumerate(zip(O, q)):
            if r is None or r[1][2]*fr < .12: continue
            p, n = r; m.en('Pecho'); c0, c1 = tinta(0, i, .30*gau(abs(x), .22, .10)); pelito(m, p, V(sg*(.10 + .9*abs(x)), -1, 0), n, .112*az.uniform(.93, 1.07), .048, .013, c0, c1, lado=az.uniform(-.05, .05))
def tubo_pelo(m, f, filas, az, w, L, g=.012, fu=lambda e, t: 0.0, br=lambda e, t: 0.0, sin=None):
    for j, (t, n) in enumerate(filas):
        for i in range(n):
            u = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); e = f.e(u)
            if sin and sin(e, t): continue
            p, nn = f(u, t); c0, c1 = tinta(fu(e, t), i*2 + j, br(e, t)); pelito(m, p, f(u, t + .16)[0] - p, nn, L*(1 - .34*suave((t - .72)/.26))*az.uniform(.93, 1.07), w, g, c0, c1, lado=az.uniform(-.05, .05))
def musculos(sg):
    H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); I, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); at = uni(V(sg, .15, -.10)); return miembro(H, C, at, lambda e, t: RBm(e, t, sg)), miembro(C, W, at, lambda e, t: RAm(e, t, sg)), miembro(I, R, uni(V(sg, 0, 0)), lambda e, t: RMm(e, t, sg)), miembro(R, K, uni(V(sg, 0, 0)), lambda e, t: RCm(e, t, sg))
GUANTE = lambda e, t, sg: suave((t - .44 + .20*max(0, -e[0]*sg) - .06*max(0, e[0]*sg))/.12)                                # dónde el negro del brazo se vuelve fuego
CALCETA = lambda e, t, sg: suave((t - .30 + .30*max(0, e[2]) + .14*max(0, -e[0]*sg) - .12*max(0, -e[2]))/.14)
def pelaje_brazo(m, sg, desde=0.0, codo=True, ante=1.0, corto=False):
    l = 'D' if sg > 0 else 'I'; az = random.Random(260 + sg); fb, fa, _, _ = musculos(sg); m.en('Brazo' + l); tubo_pelo(m, fb, [q for q in ((.16, 15), (.30, 15), (.44, 15), (.58, 14), (.72, 14), (.86, 13), (.98, 13)) if desde <= q[0]], az, .046, .112, br=lambda e, t: .55*max(0, e[0]*sg)*gau(t, .45, .25))
    m.en('Antebrazo' + l); tubo_pelo(m, fa, [q for q in ((-.04, 14), (.08, 14), (.20, 14), (.32, 14), (.44, 13), (.56, 13), (.68, 12), (.80, 12), (.92, 12)) if q[0] <= ante], az, .043, .104, fu=lambda e, t: GUANTE(e, t, sg), br=lambda e, t: .45*max(0, e[0]*sg)*gau(t, .22, .18))
def pelaje_pierna(m, sg, arriba=True, abajo=True):
    l = 'D' if sg > 0 else 'I'; az = random.Random(275 + sg); _, _, fm, fc = musculos(sg)
    if arriba: m.en('Muslo' + l); tubo_pelo(m, fm, ((.06, 16), (.20, 17), (.34, 17), (.48, 17), (.62, 16), (.76, 15), (.90, 14), (1.0, 14)), az, .050, .118, br=lambda e, t: .40*max(0, e[0]*sg)*gau(t, .40, .25), sin=lambda e, t: t < .28 and e[0]*sg < -.70)
    if abajo: m.en('Canilla' + l); tubo_pelo(m, fc, ((.04, 14), (.16, 14), (.29, 14), (.42, 13), (.55, 13), (.68, 13), (.81, 12), (.93, 12)), az, .045, .106, fu=lambda e, t: CALCETA(e, t, sg))

DEDOS = ((-.112, .108, .0530, -.24), (-.039, .140, .0575, -.07), (.039, .140, .0575, .07), (.112, .108, .0530, .24))
def pata(m, sg, l, K):
    """Pata de fuego, ancha y apretada, con una raya negra en cada dedo, como la llevan todos los de su raza."""
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=16, p=2.5, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=14, p=2.2, fase=.5) for y, z, a, b in ((.215, -.036, .092, .098), (.160, -.030, .100, .110), (.100, -.010, .112, .130))], lambda u, k, c, n: fueg(n, .40), jit=.035); m.loft([bo(-.152, .072, .066, .050, .062), bo(-.120, .082, .102, .074, .072), bo(-.026, .092, .126, .090, .080), bo(.068, .086, .142, .079, .074), bo(.142, .073, .148, .061, .060)], lambda u, k, c, n: F4 if n[1] < -.75 else fueg(n, .48), jit=.035)
    g = V(PLANTA[0]*sg, .045, PLANTA[2]); m.pieza('Garra' + l, V(g[0], .050, .138), 'Pie' + l)
    for dx, L, r, ab in DEDOS:
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(g[0] + dx, .056, .128); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=12, p=2.3, fase=.5)
        m.loft([q(-.10, .007, .92, .95), q(.20, .016, 1.0, 1.16), q(.55, .010, 1.04, 1.06), q(.82, .000, .94, .90), q(1.0, -.010, .64, .60)], lambda u, k, cc, n: (PAD if .46 < u < .92 else F4) if n[1] < -.6 else fueg(n, .52), jit=.035)
        m.mechon(b + dr*L*.90 + Y*.004, uni(dr - Y*.20), .060, r*.34, r*.42, U2, U0, arriba=Y, dobla=-Y*.34, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .12)), jit_p=.02)
        m.loft([np.array([(lambda c: c + la*r*.34*f*sx + Y*(.0035 if sx == 0 else -.006))(b + dr*t*L + Y*(y + r*.95*k)) for sx in (-1, 0, 1)]) for t, y, k, f in ((.10, .012, 1.10, .15), (.26, .016, 1.155, .80), (.46, .012, 1.09, 1.0), (.66, .006, 1.00, .70), (.80, .001, .91, .20))], lambda u, k, c, n: N5, jit=.05)      # la raya de carbón
def pelaje_pata(m, sg):
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; az = random.Random(285 + sg); m.en('Pie' + l)
    for j, z in enumerate((-.100, -.048, .004, .056, .104)):
        for i in range(8): t = math.radians((i - 3.5)*26 + (8 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); c0, c1 = tinta(1, i + j); pelito(m, V(x, .090, z) + V(d[0]*.130, d[1]*.082, 0), Z - Y*.05, d, .100 - .014*(j == 4), .040, .012, c0, c1, abre=.04)
    for j, (y, r) in enumerate(((.196, .094), (.150, .102))):
        for i in range(12): t = math.radians(360*(i + .5*(j % 2))/12); d = V(math.sin(t), 0, math.cos(t)); c0, c1 = tinta(1, i + j); pelito(m, V(x, y, -.034) + d*r, -Y, d, .092*az.uniform(.94, 1.06), .040, .012, c0, c1)
    bola(m, V(x + sg*.003, .016, .058), (.090, .018, .066), PAD, 'Piel', n=11, jit=.04)

def cola(m, pts, viento=V(0, 0, 0), cae=1.0, k=1.0):
    """Entera, como nace: gruesa en la raíz, lisa, y termina en punta. Negra por arriba y de fuego por debajo."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(231); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 22; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .08, .30, .60, .88, 1), (.104, .102, .088, .068, .046, .022))); M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .20 else M[-1][2]; ab = ab if not M or np.dot(ab, M[-1][2]) > 0 else -ab; M.append((x, d, ab, np.cross(d, ab)))
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=12, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], lambda u, kk, c, n: N5, jit=.05)
    for i in range(0, K + 1):
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = 11 if u < .5 else 9
        for q in range(n): t = 2*math.pi*(q + (.5 if i % 2 else 0))/n; e = o*math.cos(t) + S*math.sin(t); c0, c1 = tinta(suave((math.cos(t) - .45)/.25)*suave((.42 - u)/.2), q*2 + i, .30*max(0, -math.cos(t))); pelito(m, x + e*r*.96, d, e, k*.092*az.uniform(.94, 1.06)*(1 if u < .9 else .8), k*(.038 - .012*u), .011, c0, c1, abre=.05, hunde=.004)
    x, d, o, S = M[-1]; m.mechon(x - d*.03, d, .085*k, .020*k, .018*k, N6, N3, arriba=o, quilla=1.0, perfil=((0, .8), (.4, 1), (1, .05)))

def chispas(m, E):
    """Las que le saltaron encima en tantos años de fragua y nunca se apagaron: puntitos de brasa en los hombros, el lomo y la nuca."""
    m.pieza('Chispas', (0, 0, 0)); az = random.Random(77); L = []
    for _ in range(26): g = 180 + az.gauss(0, 52); y = az.uniform(1.04, 1.42); L.append(('Pecho' if y > 1.14 else 'Torso', *en_torso(g, y)))
    for sg in (1, -1):
        fb, fa, _, _ = musculos(sg)
        for _ in range(9): L.append(('Brazo' + 'ID'[sg > 0], *fb(az.uniform(-95, 95), az.uniform(.05, .95))))
        for _ in range(5): L.append(('Antebrazo' + 'ID'[sg > 0], *fa(az.uniform(-90, 90), az.uniform(.05, .45))))
    for pz, p, n in L:
        q, N = E.mundo(pz, p), uni(E.giro(pz, n)); d = uni(-Y - N*np.dot(-Y, N)); r = az.choice((.0060, .0075, .0085, .0110)); m.gema(q + N*.012, N, r, .006, V(1, 1, 1), 'Chispa' if not GESTO.get('furia') else 'Brasa5', n=5, arriba=d, aplana=1.7, jit=0, jit_p=0)

for _k in 'cabeza ceja oreja pelusa copete gorguera pelaje_torso pelaje_cadera hombro_peludo pelaje_brazo pelaje_pierna pelaje_pata cola CRANEO pata'.split(): setattr(G, _k, globals()[_k])
def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); an = lambda f, y, n=44: np.array([f(360*(i + .5)/n, y) for i in range(n)]); co = lambda u, k, c, n: negro(n, .30)
    m.pieza('Cadera', (0, .770, -.010), NOMBRE); m.loft([an(P_C, y) for y in (.598, .630, .670, .720, .780, .840, .890, .918)], co, jit=.035)
    m.pieza('Torso', (0, .905, -.004), 'Cadera'); m.loft([an(P_T, y) for y in np.linspace(.852, 1.180, 14)], co, jit=.035)
    m.pieza('Pecho', (0, 1.140, .010), 'Torso'); m.loft([an(P_T, y) for y in np.linspace(1.130, 1.528, 17)], lambda u, k, c, n: mz(negro(n, .30), F4, .7*pecho_fuego(frente(math.degrees(math.atan2(c[0], c[2]))), c[1])), jit=.035)
def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); fb, fa, _, _ = musculos(sg)
    m.pieza('Hombro' + l, (sg*.170, 1.330, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=14, fase=.5) for x, y, z, a, b in ((.170, 1.330, -.010, .126, .150), (.320, 1.322, -.012, .148, .168), (.446, 1.304, -.016, .150, .160), (.530, 1.262, -.020, .106, .118))], lambda u, k, c, n: negro(n), jit=.04)
    m.pieza('Brazo' + l, H, 'Hombro' + l); forro(m, fb, (-.06, .02, .12, .24, .38, .52, .66, .80, .92, 1.03), lambda u, k, c, n: negro(n)); m.pieza('Antebrazo' + l, C, 'Brazo' + l); bola(m, C - fa.d*.004, (.108, .112, .108), lambda u, k, c, n: negro(n), n=14, jit=.04); forro(m, fa, (-.05, .04, .14, .24, .36, .50, .64, .78, .90, 1.02), lambda u, k, c, n: mz(negro(n), fueg(n), GUANTE(n, u*1.07 - .05, sg))); G.mano(m, sg, W, uni(W - C)); marcas_mano(m, sg)
def marcas_mano(m, sg):
    """Una raya de carbón en cada nudillo."""
    l = 'D' if sg > 0 else 'I'; d, n, s = EJES_MANO[l]; W = MUNECA*V(sg, 1, 1); k = KM; A = W + d*.118*k; cu = math.radians(14); dd = uni(d*math.cos(cu) + n*math.sin(cu)); nn = uni(np.cross(s, dd)); nn = nn if np.dot(nn, n) < 0 else -nn; m.en('Dedos' + l)
    for q, r in ((.070, .0405), (0, .0430), (-.070, .0395)): m.loft([np.array([A + s*q*k + dd*t*k + s*r*.36*f*sx*k + nn*(r*k*(1.0 if sx == 0 else .955) + .003) for sx in (-1, 0, 1)]) for t, f in ((.012, .2), (.026, .9), (.046, 1.0), (.062, .7), (.074, .15))], lambda u, kk, c, n_: N5, jit=.05)
def pierna(m, sg, calzada=False):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); _, _, fm, fc = musculos(sg)
    m.pieza('Muslo' + l, H, 'Cadera'); forro(m, fm, (-.09, .02, .14, .28, .42, .56, .70, .84, .96, 1.04), lambda u, k, c, n: negro(n)); m.pieza('Canilla' + l, R, 'Muslo' + l); bola(m, R + V(0, 0, .004), (.118, .118, .118), lambda u, k, c, n: negro(n), n=14, jit=.04); forro(m, fc, (-.05, .06, .16, .28, .42, .58, .74, .90, 1.02), lambda u, k, c, n: mz(negro(n), fueg(n, .40), CALCETA(n, u*1.07 - .05, sg)))
    if calzada: m.pieza('Pie' + l, K, 'Canilla' + l)
    else: pata(m, sg, l, K)

# ------------------------------------------------------------------------------ la furia: se le encienden las brasas
def enciende(m, k=1.0, piezas=None):
    """Todo lo que es fuego en su pelo empieza a brillar: la raíz al rojo y la punta casi blanca. k = cuánto."""
    az = random.Random(4)
    for n in piezas or m.orden:
        for f in m.piezas[n]['caras']:
            if f[3] not in ('Pelo', 'Piel'): continue
            r, g, b = (float(q) for q in f[2])
            if r > .055 and r > 2.6*g*.80 and g > 1.35*b: l = (math.log(max(r, 1e-3)) - math.log(.075))/(math.log(.95) - math.log(.075)); l = l if az.random() > .09 else l*.35; i = int(np.clip(round((5.4*max(0, l)**1.7 - .25 + .55*max(0, float(f[1][1])))*k + az.uniform(-.45, .45)), 0, len(BRASAS) - 2)); f[3] = f'Brasa{i}'; f[2] = V(1, 1, 1)

# ------------------------------------------------------------------------------ en su pose
from bipedo import posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.018, 0), giro=(3, 0, 0), torso=(3, 0, 0), cabeza=(2, 0, 0), boca=0, parpadoD=.31, parpadoI=.33, cenoD=15, cenoI=16, respira=.4, pieD=pie(.030, 0, .020, 0, 16), pieI=pie(-.030, 0, -.020, 0, -18), manoD=man((.735, .770, .150), (-.3, .3, .9), (.10, -.98, .18), .55), manoI=man((-.735, .770, .150), (.3, .3, .9), (-.10, -.98, .18), .55))
con, mas, claves = posturas(BASE, {}); G.con, G.mas, G.claves, G.BASE = con, mas, claves, BASE

def armar(m, traje=None):
    """El cuerpo y lo que lleva puesto. Sin traje queda solo él, con todo su pelo."""
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); e = GESTO.get('estilo', ESTILO); G.PARPADO = O.baja(O.OJOS[e])
    for f in (oreja, lambda m, s: ojo(m, s, e), lambda m, s: ceja(m, s, O.OJOS[e]['ceja'])):
        for s in (1, -1): f(m, s)
    if GESTO.get('ojos') == 'feliz': antes = O.U2; O.U2 = F2; [O.cerrados(m, s, e) for s in (1, -1)]; O.U2 = antes            # sobre lo negro, la raya del ojo cerrado va de fuego
    pelusa(m); [brazo(m, s) for s in (1, -1)]; [pierna(m, s) for s in (1, -1)]
    [trapecio(m, s) for s in (1, -1)]
    if traje is None: copete(m); pelaje_torso(m); [nuca_y_clavicula(m, s) for s in (1, -1)]; pelaje_cadera(m); [(hombro_peludo(m, s), pelaje_brazo(m, s), pelaje_pierna(m, s), pelaje_pata(m, s)) for s in (1, -1)]
    else: import rottweiler_ropa as R; R.vestir(m, traje)

def solo():
    """Sin nada puesto: solo él."""
    return dict(p=con(), viento=V(.04, 0, -.05))
POSES = dict(solo=solo)

def construir(pose='solo', luz=90, sin=()):
    d = pose if isinstance(pose, dict) else (POSES.get(pose) or __import__('rottweiler_poses').POSES[pose])(); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); FUEGO_DE[0] = d.get('rareza', 'comun'); materiales(m); t = d.get('traje'); GESTO['_tapa'] = t is not None
    if t is not None: import rottweiler_ropa as R; R.pal(d.get('rareza', 'superior'), t); R.materiales_ropa(m)
    armar(m, t); E = Pose(m, d['p']); vi = d.get('viento', V(0, 0, 0)); gorguera(m, E, vi, t is not None, d.get('gorguera', 1.0))
    if 'cola' not in sin: cola(m, [E.mundo('Cadera', q) for q in COLA] if d.get('cola') is None else d['cola'], vi, **d.get('op_cola', {}))
    if t is None: chispas(m, E)
    if GESTO.get('furia'): enciende(m, GESTO['furia'])
    if t is not None: import rottweiler_ropa as R; R.telas(m, E, t, d)
    for f in d.get('extra', ()): f(m, E)
    if luz: m.hornear_luz(sin_mats=LUCES + ('GemaE', 'Vela', 'Tinta'), dirs=luz, tinte=(.97, .95, .97))
    m.pose = E; return m

if __name__ == '__main__':
    import rottweiler as H
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = H.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
