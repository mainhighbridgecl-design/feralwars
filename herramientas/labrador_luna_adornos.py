"""Lo que se le suma al Labrador jugable: los adornos de la ropa épica y de la legendaria, y las piezas escondidas que cada animación prende donde le sirven.

  épica       la noche del eclipse: la luna se puso roja y se quebró, y a él le quedaron pedazos clavados en los hombros, en el gorro y en el arma
  legendaria  la luna llena: la que se comió ya no le cabe adentro y le flota detrás de la cabeza, mordida y todo, con sus migas dando vueltas

Las piezas sueltas (migas de luna, sombras, huesos, pulgas, trampas) se modelan en el origen mirando hacia adelante. labrador_luna_efectos.py usa estas mismas formas para lo que el
juego suelta en el mundo: el hueso que le sale de la mano es el mismo que después pega.
"""
import math, random, types
import numpy as np
import labrador_luna as H, labrador_luna_ropa as RO, labrador_luna_vivo as VI
from labrador_luna import *
from labrador_luna_copias import GV
from labrador_luna_ropa import mordida, huesito, luna, CRATERES
W1 = V(1, 1, 1); viste, en_ranura = VI.viste, VI.en_ranura; NEGRO_ = c_('#120d1c')[0]
EFECTOS = tuple(q for q in GV.EFECTOS if q not in ('OvilloG', 'Hebra')) + ('Salpica', 'Flor', 'Brote', 'HuellaL', 'HojaF', 'Cresta', 'AroL', 'LunaG', 'Miga', 'Sombrita', 'OrbeG', 'PulgaG', 'OjoF', 'HuesoF', 'PerritoF', 'LibroG', 'PaginaG', 'SelloF', 'GalletaG', 'CepoG', 'RedG', 'BoleadoraG', 'OllaG', 'LupaG', 'SonajaG', 'Tierra', 'Caldo')

# ------------------------------------------------------------------------------ las formas
def placa(m, B, g, mat, k=1.0, col=W1, c=(0, 0, 0)):
    """Una lámina gruesa con ese contorno, en el plano XY."""
    c = np.asarray(c, float); cen = np.mean(B, 0); an = lambda z, q: np.array([c + V((cen[0] + (x - cen[0])*q)*k, (cen[1] + (y - cen[1])*q)*k, z*k) for x, y in B]); m.loft([an(z, q) for z, q in ((-g, .86), (-g*.4, 1), (g*.4, 1), (g, .86))], col, mat, (False, False), jit=0, jit_p=0)
    for z in (-1, 1):                                                                                                # las dos caras, desde el medio: el mordisco es un hueco, y en abanico desde el borde se tapaba
        A, ce = an(z*g, .86), c + V(cen[0]*k, cen[1]*k, z*g*k)
        for i in range(len(A)):
            a, b = A[i], A[(i + 1) % len(A)]; t = np.array([ce, a, b]); no = np.cross(b - a, ce - a)
            if no[2]*z < 0: t = t[::-1]
            m.cara(t, V(0, 0, z), col(0, 0, ce, V(0, 0, z)) if callable(col) else col, mat)
def luna_f(m, r=.20, mat='Luna', ang=48, rb=.62, g=.16, dientes=4, crater='Luna2'):
    """Un pedazo de la luna, con su mordisco: la que se guarda, la que lanza y la que le contesta desde arriba."""
    placa(m, [(x*r, y*r) for x, y in mordida(ang, rb=rb, dientes=dientes, n=34)], r*g, mat)
    for z in (1, -1):
        for x, y, q in CRATERES[:6]:
            if min(math.hypot(x - px, y - py) for px, py in mordida(ang, rb=rb, dientes=dientes)) > q*1.15 and math.hypot(x - math.cos(math.radians(ang))*1.02, y - math.sin(math.radians(ang))*1.02) > rb + q*.8: m.gema(V(x*r, y*r, z*r*g*.98), Z*z, q*r, r*.035, W1, crater, n=9)
def miga(m, i, k=1.0, mat='Luna'):
    az = random.Random(40 + i); r = az.uniform(.020, .038)*k; m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), r, r*.9, W1, mat, n=5 + i % 2, h2=r*.7)
def sombrita(m, i, k=1.0, cara=True):
    """Un pedacito de noche: redondo, con dos ojitos verdes. Es lo que queda cuando él se come la luz."""
    az = random.Random(70 + i); r = az.uniform(.055, .075)*k; m.loft([ovalo(V(0, y*r, 0), X, Z, r*w, r*w*.94, n=11, p=2, fase=.5) for y, w in ((-.95, .30), (-.60, .84), (0, 1.0), (.50, .84), (.95, .46), (1.45, .15), (1.75, .02))], W1, 'Noche', jit=.03)
    if cara: [m.gema(V(z*r*.36, r*.10, r*.90), uni(V(z*.34, .05, 1)), r*.20, r*.08, W1, 'Luna', n=7, aplana=1.3) for z in (1, -1)]
    for j in range(3): a = TAU_*(j/3 + .1*i); m.mechon(V(math.cos(a)*r*.7, -r*.3, math.sin(a)*r*.7), V(math.cos(a), .7, math.sin(a)), r*.95, r*.26, r*.12, W1, W1, arriba=Y, quilla=.6, mat='Morado', jit=0, jit_p=0)
TAU_ = 2*math.pi
def orbe(m, r=.11):
    bola(m, V(0, 0, 0), r, W1, 'Noche', n=14, jit=.05); az = random.Random(5)
    for q in range(4): ej = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); s, t = marco(ej, Y if abs(ej[1]) < .9 else X); m.tubo([(s*math.cos(a) + t*math.sin(a))*r*(1.10 + .26*i/16) + ej*r*.10*math.sin(a*2) for i, a in enumerate(np.linspace(0, 4.9, 17))], [r*.085*math.sin(math.pi*(i + .6)/17.4)**.7 + .001 for i in range(17)], W1, 'Morado' if q % 2 else 'Luna', n=5, aplana=1.5, jit=0)
def pulga(m, k=1.0, luz=None):
    """Una pulga, con las patas de atrás larguísimas y cara de estar en una fiesta."""
    b0, b1, b2 = c_('#8a5a3c', '#5a3422', '#2e1810'); col = lambda u, kk, c, n: mz(b2, b0, RO.sube(n)); P = lambda *q: V(*q)*k; m.loft([ovalo(P(0, .050 + y, z), X, Y, w*k, h*k, n=10, p=2.1, fase=.5) for z, y, w, h in ((-.062, -.010, .010, .012), (-.045, .000, .030, .036), (-.010, .008, .040, .048), (.024, .004, .034, .040), (.046, .000, .024, .028), (.052, 0, .004, .005))], col, 'Piel', jit=.05); bola(m, P(0, .056, .064), (.028*k, .028*k, .026*k), col, 'Piel', n=9)
    for z in (1, -1): m.gema(P(z*.014, .062, .087), uni(V(z*.4, .15, 1)), .0115*k, .005*k, W1, 'Pelo', n=8); m.gema(P(z*.014, .061, .0925), uni(V(z*.4, .1, 1)), .0052*k, .003*k, b2, 'Pelo', n=7); m.tubo([P(z*.010, .080, .070), P(z*.022, .108, .086)], [.0040*k, .0022*k], b2, 'Piel', n=4); m.tubo([P(z*.030, .046, -.020), P(z*.058, .096, -.040), P(z*.064, .004, -.066), P(z*.066, .002, -.040)], [.0105*k, .0085*k, .0055*k, .0045*k], b1, 'Piel', n=5); [m.tubo([P(z*.026, .036, q), P(z*.050, .030, q + .010), P(z*.054, .002, q + .018)], [.0062*k, .0055*k, .0038*k], b1, 'Piel', n=4) for q in (.010, .036)]
    if luz: m.gema(P(0, .096, -.012), Y, .013*k, .010*k, W1, luz, n=6)
def ojo_f(m, k=1.0):
    """El mal de ojo: uno solo, de perro hambriento, con la luna de pupila."""
    al = [V(math.cos(t)*.20, math.sin(t)*.095*(1 if math.sin(t) > 0 else .8), 0)*k for t in np.linspace(0, TAU_, 29)]; m.tubo(al, [.0135*k]*29, W1, 'Morado', n=5, jit=0, tapas=(False, False)); m.gema(V(0, 0, 0), Z, .070*k, .024*k, W1, 'Luna', n=14); m.gema(V(.006, -.002, .018)*k, Z, .032*k, .012*k, NEGRO_, 'Pelo', n=10, aplana=1.25); m.gema(V(-.020, .026, .028)*k, Z, .013*k, .005*k, W1, 'Brillo', n=7)
    for t in np.linspace(.35, math.pi - .35, 5): m.mechon(V(math.cos(t)*.20, math.sin(t)*.10, 0)*k, V(math.cos(t), math.sin(t)*1.6, 0), .062*k, .013*k, .008*k, W1, W1, arriba=Z, quilla=1, mat='Morado', jit=0, jit_p=0)
def hueso_f(m, k=1.0, mat='Espiritu', ojos=True):
    a, b = V(-.15, 0, 0)*k, V(.15, 0, 0)*k; m.tubo([a, a*.4, b*.4, b], [.040*k, .030*k, .030*k, .040*k], W1, mat, n=8, jit=0); [bola(m, c + V(z*.024, s*.034, 0)*k, (.042*k, .040*k, .036*k), W1, mat, n=9, jit=0) for c, z in ((a, -1), (b, 1)) for s in (1, -1)]
    if ojos: [m.gema(V(z*.030, .012, .030)*k, Z, .0095*k, .005*k, NEGRO_, 'Pelo', n=8, aplana=1.4) for z in (1, -1)]
def perrito(m, k=1.0, mat='Espiritu', cuerpo=True, entero=False):
    """Un cachorro de espíritu, de orejas caídas: el que se le aparece cuando comparte. El cuerpo se le deshace como humo."""
    P = lambda *q: V(*q)*k; ve = mat
    m.loft([ovalo(P(0, y, z), X, Y, w*k, h*k, n=14, p=2.2, fase=.5) for z, y, w, h in ((-.135, .000, .050, .050), (-.095, .006, .112, .100), (-.020, .010, .136, .122), (.050, .000, .116, .102), (.088, -.030, .078, .062), (.150, -.042, .066, .050), (.182, -.042, .038, .030))], W1, ve, jit=0, jit_p=0); m.gema(P(0, -.022, .186), Z, .024*k, .014*k, NEGRO_, 'Pelo', n=8, aplana=1.3); m.gema(P(0, -.084, .140), uni(V(0, -.6, .7)), .020*k, .010*k, c_('#ff8b98')[0], 'Pelo', n=7, aplana=.8)
    for s in (1, -1):
        m.gema(P(s*.056, .030, .088), uni(V(s*.5, .15, 1)), .0200*k, .008*k, NEGRO_, 'Pelo', n=9); m.gema(P(s*.056 - .006, .038, .098), uni(V(s*.4, .2, 1)), .0068*k, .003*k, W1, 'Brillo', n=6)
        m.loft([np.array([P(s*(x + .014*q), y, z + w*t) for q, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))]) for x, y, z, w in ((.092, .100, -.030, .030), (.142, .084, -.020, .052), (.160, .010, -.006, .058), (.156, -.066, .004, .040), (.148, -.108, .008, .008))], W1, 'Luna2' if mat == 'Espiritu' else mat, jit=0, jit_p=0)
    if not cuerpo: return
    if entero:      # el de las habilidades: se lo ve siempre de atrás, y sin ancas ni cola parada parecía un pez
        m.loft([ovalo(P(0, y, z), X, Y, w*k, h*k, n=12, p=2.2, fase=.5) for z, y, w, h in ((-.385, -.050, .020, .020), (-.370, -.048, .072, .070), (-.315, -.046, .112, .108), (-.235, -.040, .106, .100), (-.150, -.030, .104, .098), (-.085, -.020, .096, .092))], W1, ve, jit=0, jit_p=0)
        m.tubo([P(0, .030, -.345), P(.010, .090, -.395), P(.022, .160, -.405), P(.030, .215, -.375), P(.030, .240, -.335)], [k*q for q in (.030, .028, .023, .015, .003)], W1, 'Luna2', n=7, jit=0)
        for s in (1, -1):
            m.tubo([P(s*.060, -.07, -.12), P(s*.080, -.160, -.06), P(s*.084, -.190, -.005)], [.036*k, .030*k, .015*k], W1, ve, n=7, jit=0)
            m.tubo([P(s*.066, -.06, -.300), P(s*.100, -.130, -.335), P(s*.102, -.200, -.375), P(s*.100, -.222, -.345)], [.052*k, .042*k, .028*k, .016*k], W1, ve, n=7, jit=0)
        return
    m.tubo([P(0, -.02 - .09*t, -.06 - .36*t) for t in np.linspace(0, 1, 6)], [k*q for q in (.098, .104, .090, .062, .034, .003)], W1, ve, n=9, jit=0); m.tubo([P(.02 + .10*t, -.07 + .16*t, -.28 - .16*t) for t in np.linspace(0, 1, 5)], [k*q for q in (.026, .024, .020, .014, .002)], W1, 'Luna2', n=6, jit=0)
    for s in (1, -1): m.tubo([P(s*.060, -.07, -.10), P(s*.078, -.145, -.05), P(s*.080, -.165, -.01)], [.034*k, .028*k, .012*k], W1, ve, n=7, jit=0)
def libro_g(m, k=1.0):
    """El libro abierto, con las hojas mordidas."""
    R0_, R1_, K0_, K1_, TI = RO.R1, RO.R3, RO.K0, RO.K1, NEGRO_
    for s in (1, -1):
        q = lambda x, y, z: V(s*x*k, y*k, z*k + .22*x*k); m.loft([np.array([q(x, y, z) for x, y in ((0, -.150), (.135, -.150), (.135, .150), (0, .150))]) for z in (-.016, .0)], mz(R1_, R0_, .7), 'Cuero', jit=.03); bo = [(0, -.138), (.122, -.138), (.122, .040), (.100, .046), (.094, .080), (.066, .084), (.058, .116), (.034, .120), (.026, .138), (0, .138)] if s > 0 else [(0, -.138), (.122, -.138), (.122, .138), (0, .138)]
        m.loft([np.array([q(x, y, z) for x, y in bo]) for z in (.002, .020)], lambda u, kk, c, n: mz(K1_, K0_, .5 + .5*n[2]), 'Tela', jit=.02); [m.tubo([q(.022, y, .0215), q(.100 if y < .04 else .050, y, .0215)], [.0026*k]*2, TI, 'Pelo', n=3, jit=0) for y in (-.105, -.080, -.055, -.030, -.005, .020, .060)]
def pagina(m, k=1.0): m.loft([np.array([V(x*k, y*k, z + .012*math.sin(x*26)*k) for x, y in ((-.055, -.075), (.055, -.075), (.055, .020), (.036, .030), (.030, .056), (.008, .058), (.0, .075), (-.055, .075))]) for z in (-.003, .003)], RO.K0, 'Tela', jit=.02); [m.tubo([V(-.038, y, .006)*k, V(.030, y, .006)*k], [.0026*k]*2, NEGRO_, 'Pelo', n=3, jit=0) for y in (-.050, -.028, -.006, .016)]
def sello(m, r=.30, mat='Morado'):
    """El círculo que dibuja en el suelo: acostado, con la luna mordida al medio."""
    an = lambda q, w, mt: m.tubo([V(math.sin(t)*q, 0, math.cos(t)*q) for t in np.linspace(0, TAU_, 37)], [w]*37, W1, mt, n=4, jit=0, tapas=(False, False)); an(r, .0075, mat); an(r*.80, .0045, 'Luna'); m.loft([np.array([V(x*r*.46, z, -y*r*.46) for x, y in mordida(48, rb=.62, n=28)]) for z in (-.004, .004)], W1, 'Luna', jit=0, jit_p=0)
    for i in range(6): a = TAU_*i/6; e, s = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); m.tubo([e*r*.66 - s*r*.07, e*r*.72, e*r*.66 + s*r*.07], [.0045]*3, W1, mat, n=4, jit=0)
def aro_l(m, r=.10):
    """La onda de sus hechizos: un anillo de luna al que también le falta un mordisco."""
    B = [(x, y) for x, y in mordida(48, rb=.50, dientes=3, n=40)]; d = [math.hypot(x, y) for x, y in B]; Q = [(x, y) for (x, y), q in zip(B, d) if q > .93]; n = len(Q) - 1
    for k, g, mt in ((1.0, .0075, 'Luna'), (.84, .0040, 'Morado')): m.tubo([V(x*r*k, y*r*k, 0) for x, y in Q], [g*(.25 + .75*min(1, 5*min(i, n - i)/n)) for i in range(n + 1)], W1, mt, n=5, jit=0)
GA = lambda u, kk, c, n: mz(c_('#8a5426')[0], c_('#f2c078')[0], RO.sube(n, .55))
def galleta(m, k=1.0): huesito(m, V(0, 0, 0), X, k, 'Pelo', GA)
def cepo(m, k=1.0, abre=1.0):
    """El cepo: dos mandíbulas de fierro con dientes y, de carnada, una galleta. abre: 1 = armado, 0 = cerrado."""
    A1, A3, O1 = RO.A1, RO.A3, RO.O1; P = lambda *q: V(*q)*k; f = lambda u, kk, c, n: mz(A3, A1, RO.sube(n)); disco(m, P(0, .008, 0), Y, .060*k, .012*k, A3, n=12, col_canto=A1); m.caja(P(0, .006, 0), X, Y, Z, (.20*k, .008*k, .020*k), A3, 'Metal', b=.3)
    for s in (1, -1):
        g = math.radians(82*(1 - abre)); q = lambda t, h=0.0: P(math.sin(t)*.165, .014 + (math.cos(t)*.150 + h*0)*math.sin(g) + h*math.cos(g), s*(math.cos(t)*.150*math.cos(g) - h*math.sin(g)) + s*.006); ts = np.linspace(-1.45, 1.45, 11); m.tubo([q(t) for t in ts], [.0115*k]*11, f, 'Metal', n=6)
        for t in np.linspace(-1.2, 1.2, 7): a, b = q(t), q(t, .050); m.tubo([a, mz(a, b, .5), b], [.012*k, .0085*k, .0015*k], f, 'Metal', n=5)
    huesito(m, P(0, .034, 0), uni(V(1, 0, .6)), .62*k, 'Pelo', GA); m.tubo([P(.20, .012, 0), P(.27, .010, .03), P(.33, .012, -.01)], [.008*k]*3, A3, 'Metal', n=5)
def red(m, k=1.0, n=7):
    """La red, hecha un ovillo para lanzarla."""
    for j in range(n): ej = uni(V(math.sin(j*2.4), math.cos(j*1.7), math.sin(j*1.1 + 1))); s, t = marco(ej, Y if abs(ej[1]) < .9 else X); m.tubo([(s*math.cos(a) + t*math.sin(a))*.085*k for a in np.linspace(0, TAU_, 15)], [.0085*k]*15, lambda u, kk, c, no: mz(RO.K2, RO.K0, RO.sube(no)), 'Tela', n=5, tapas=(False, False))
    [m.gema(V(math.cos(a)*.09, .03*math.sin(3*a), math.sin(a)*.09)*k, V(math.cos(a), 0, math.sin(a)), .017*k, .014*k, RO.A2, 'Metal', n=6) for a in np.linspace(0, TAU_, 6)[:-1]]
def boleadora(m, k=1.0):
    """Tres salchichas amarradas: dan vueltas, se enredan y además huelen bien."""
    s0, s1 = c_('#e07a5a', '#8c3324'); P = lambda *q: V(*q)*k
    for a in (0, 2.09, 4.19): d = V(math.cos(a), 0, math.sin(a)); t = cruz(Y, d); m.tubo([V(0, 0, 0), d*.11*k, d*.20*k], [.0065*k]*3, RO.K1, 'Tela', n=5); m.tubo([d*.20*k - t*.050*k, d*.215*k - t*.030*k, d*.222*k, d*.215*k + t*.030*k, d*.20*k + t*.050*k], [.010*k, .030*k, .033*k, .030*k, .010*k], lambda u, kk, c, n: mz(s1, s0, RO.sube(n, .5)), 'Piel', n=9)
    m.gema(V(0, 0, 0), Y, .020*k, .014*k, RO.K0, 'Tela', n=7)
def olla_g(m, k=1.0, humo=True):
    """La olla de humo: adentro va una receta suya. Nadie aguanta el olor."""
    m.loft([ovalo(V(0, y*k, 0), X, Z, r*k, r*k, n=14, p=2, fase=.5) for y, r in ((-.080, .035), (-.072, .066), (-.035, .088), (.008, .088), (.040, .072), (.050, .068), (.058, .082), (.070, .082), (.072, .068))], lambda u, kk, c, n: mz(RO.A4, RO.A1, RO.sube(n, .30)), 'Metal', (True, False), jit=.04); m.loft([ovalo(V(0, y*k, 0), X, Z, r*k, r*k, n=14, p=2, fase=.5) for y, r in ((.060, .070), (.062, .01))], W1, 'Luna2', (False, True), jit=0); [m.tubo([V(z*.080, .030, 0)*k, V(z*.118, .040, 0)*k, V(z*.112, .068, 0)*k, V(z*.080, .060, 0)*k], [.0070*k]*4, RO.A2, 'Metal', n=5) for z in (1, -1)]
    if humo: [bola(m, V(x, y, z)*k, r*k, W1, 'Luna2', n=7, jit=0) for x, y, z, r in ((.02, .090, .0, .022), (-.026, .084, .012, .016), (.004, .122, -.008, .014))]
def caldo(m, r=.045): m.gema(V(0, 0, 0), Y, r, r, W1, 'Luna2', n=8); m.gema(V(-.35*r, .45*r, .80*r), uni(V(-.4, .5, .8)), r*.24, r*.10, W1, 'Brillo', n=6)
def tierra(m, i, k=1.0): az = random.Random(80 + i); s = az.uniform(.030, .055)*k; m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), s, s*.8, mz(*c_('#4a2f1e', '#8a623e'), az.random()), 'Pelo', n=6, h2=s*.6)
def raiz_f(m, k=1.0, L=.16, i=0):
    """Una raíz que sale de la tierra y agarra."""
    az = random.Random(90 + i); m0, m1 = c_('#4a3020', '#a9764a')
    for a, l in ((.3, 1.0), (2.3, .82), (4.3, .9)): d = V(math.cos(a), 0, math.sin(a)); m.tubo([d*.030*k - Y*.03*k, d*.050*k + Y*L*.35*l, d*.045*k + Y*L*.75*l, -d*.012*k + Y*L*1.0*l, -d*.055*k + Y*L*.94*l], [.022*k, .018*k, .014*k, .009*k, .002*k], lambda u, kk, c, n: mz(m0, m1, RO.sube(n, .45)), 'Cuero', n=6, jit=.06)
def hojita(m, i, k=1.0):
    if i % 3 == 0: RO.hongo(m, V(0, -.045, 0)*k, Y, 1.0*k, 'Luna')
    elif i % 3 == 1: RO.hoja(m, V(0, -.055, 0)*k, Y, Z, .110*k, .036*k, *c_('#4b8f3c', '#a6e070'), dobla=.15)
    else: huesito(m, V(0, 0, 0), uni(V(.3, 1, 0)), .42*k, 'Cuero')
def huella_l(m, k=1.0, mat='Luna'):
    [m.gema(V(x, 0, z)*k, Y, r*k, .006, W1, mat, n=9, h2=.002, aplana=a) for x, z, r, a in ((0, -.030, .052, 1.15), (-.070, .030, .024, 1), (-.026, .068, .027, 1), (.026, .068, .027, 1), (.070, .030, .024, 1))]

def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven. Los corazones, las notas y demás son los del Maine Coon."""
    GV.MC = types.SimpleNamespace(NOMBRE=NOMBRE, ovillo_suelto=lambda m, p, r: m.pieza('OvilloG', (0, 0, 0), None)); GV.efectos(m)
    for n in [n for n in m.orden if n.startswith(('Hebra', 'OvilloG'))]: del m.piezas[n]; m.orden.remove(n)
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); r_ = RO.RAREZA
    for i in range(10): e(f'Salpica{i}'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=6, p=2, fase=.5) for z, r in ((-.055, .002), (-.020, .013), (.008, .018), (.026, .010))], W1, 'Agua', jit=0, jit_p=0)
    RO.pal(r_, 'chaman')
    for i in range(5): e(f'Flor{i}'); RO.hongo(m, V(0, 0, 0), Y, 1.25, 'Luna'); RO.hongo(m, V(.050, -.004, .020), V(.35, 1, .1), .72, 'Luna2')
    for i in range(3): e(f'Brote{i}'); raiz_f(m, 1.0, .16, i)
    for i in range(6): e(f'HuellaL{i}'); huella_l(m)
    for i in range(6): e(f'HojaF{i}'); hojita(m, i)
    for i in range(3):                                                                                                  # una ola chica, con su espuma
        e(f'Cresta{i}'); A_ = lambda t, r: V(math.sin(t)*r, math.cos(t)*r - .10, 0); ts = np.linspace(-.86, .86, 9); m.tubo([A_(t, .150) + V(0, 0, -.012) for t in ts], [.004, .017, .028, .035, .038, .035, .028, .017, .004], W1, 'Agua', n=6, jit=0); m.tubo([A_(t, .176) + V(0, 0, .010) for t in ts], [.003, .009, .014, .017, .019, .017, .014, .009, .003], W1, 'Brillo', n=5, jit=0)
    e('SonajaG')
    with VI.taller(m, {'Sonaja': ((0, 0, 0), NOMBRE, 'SonajaG')}): RO.sonaja(m, V(0, 0, 0), Y, Z, 1.05)
    RO.pal(r_, 'brujo'); e('LunaG'); luna_f(m, .20); [(e(f'AroL{i}'), aro_l(m)) for i in range(3)]
    for i in range(8): e(f'Miga{i}'); miga(m, i)
    for i in range(8): e(f'Sombrita{i}'); sombrita(m, i)
    e('OrbeG'); orbe(m)
    for i in range(5): e(f'PulgaG{i}'); pulga(m, 1.0, 'Luna')
    e('OjoF'); ojo_f(m); e('HuesoF'); hueso_f(m)
    for i in range(2): e(f'PerritoF{i}'); perrito(m)
    e('LibroG'); libro_g(m); e('PaginaG'); pagina(m); e('SelloF'); sello(m); [(e(f'Caldo{i}'), caldo(m, (.026, .038, .050)[i % 3])) for i in range(5)]
    RO.pal(r_, 'rastreador')
    for i in range(3): e(f'GalletaG{i}'); galleta(m, 1.0)
    e('CepoG'); cepo(m); e('RedG'); red(m); e('BoleadoraG'); boleadora(m); e('OllaG'); olla_g(m); e('LupaG')
    with VI.taller(m, {'Lupa': ((0, 0, 0), NOMBRE, 'LupaG')}): RO.lupa(m, V(0, 0, 0), Y, Z, 1.05)
    for i in range(6): e(f'Tierra{i}'); tierra(m, i)
    RO.pal(r_, 'brujo')

# ------------------------------------------------------------------------------ la épica: astillas de la luna roja
def cristal(m, p, d, L, r, az, tono=0):
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .8 else X); a0 = az.uniform(0, 1); AMA = c_('#fff0e0', '#ffb08a', '#f0584a', '#8c1f38'); q = lambda t, k: np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a))*r*k for a in (TAU_*(i + a0)/5 for i in range(5))]); m.loft([q(-.10, .62), q(.20, 1.0), q(.58, .72), q(1.0, .03)], lambda u, k, c, n: AMA[(k*2 + tono + (u > .6)) % 4] if u < .6 else AMA[k % 2], 'Cristal', (False, False), jit=.07)
def racimo(m, p, d, r, az, n=4):
    d = uni(d); S, N = marco(d, Y if abs(d[1]) < .9 else Z); p = np.asarray(p, float); cristal(m, p, d, r*1.25, r*.28, az); [cristal(m, p + (S*math.cos(a) + N*math.sin(a))*r*.20, d*(1.1 if i % 2 else .7) + (S*math.cos(a) + N*math.sin(a))*.75, r*(.80 if i % 2 else .58), r*.20, az, i) for i, a in enumerate(TAU_*(j + .3)/n for j in range(n))]
def epico(m):
    az = random.Random(31); G_, a, f, n = VI._ejes_arma(); s = np.cross(a, f); HD, HI = HOMBRO, HOMBRO*V(-1, 1, 1)
    def hombros(L):
        for l, (dx, dy, dz), d, r in L:
            m.en('Hombrera' + l); sg = 1 if l == 'D' else -1; H_ = HD if l == 'D' else HI; p = H_ + V(sg*dx, dy, dz)*3; q = m.pegar(['Hombrera' + l, 'Hombro' + l, 'Brazo' + l], [p], [uni(H_ - p)])[0]; x = q[0] - q[1]*.014 if q is not None else H_ + V(sg*dx, dy, dz); racimo(m, x, V(sg*d[0], d[1], d[2]), r, az)
    def casco(L):
        m.en('Casco')
        for g, y, r, k in L:
            t = math.radians(g); p = h_(math.sin(t)*1.0, y, math.cos(t)*1.0 - .02); q = m.pegar(['Casco'], [p], [uni(h_(0, y - .05, -.02) - p)])[0]
            if q is not None: racimo(m, q[0] - q[1]*.014, uni(q[1] + Y*k), r, az)
    def baston(ys): m.en('Mandoble'); [racimo(m, G_ + a*y*VI.K_BASTON + n*x, n*x*14 + a*.7, r, az) for y, x, r in ys]
    def trabuco(): m.en('Escopeta'); up = VI._mira_e(); s_ = np.cross(up, a); [racimo(m, G_ + (a*x + up*y + s_*z*.060)*VI.K_TRABUCO, a*.8 + s_*z*.9 + up*.35, r, az) for z in (1, -1) for x, y, r in ((.62, .050, .085), (-.20, .0, .070))]
    Q = (('D', (.10, .12, .0), (.7, 1, .05), .170), ('I', (.10, .12, .0), (.7, 1, .05), .170)); viste(m, 'armadura_epico', hombros, Q); viste(m, 'armadura_chaman_epico', hombros, Q); viste(m, 'armadura_rastreador_epico', hombros, Q)
    viste(m, 'casco_epico', casco, ((-74, .46, .105, .7), (74, .46, .105, .7), (180, .44, .105, .8))); viste(m, 'casco_chaman_epico', casco, ((-88, .150, .095, .9), (88, .150, .095, .9))); viste(m, 'casco_rastreador_epico', casco, ((-88, .30, .105, .8), (88, .30, .105, .8)))
    viste(m, 'arma_epico', baston, ((.56, .040, .115), (.40, -.038, .090), (-.34, .036, .080))); viste(m, 'arma_chaman_epico', baston, ((.52, .046, .105), (.24, -.046, .090), (-.34, .040, .080))); viste(m, 'arma_rastreador_epico', trabuco)
    def rifle(): m.en('Escopeta'); up = VI._mira_e(); s_ = np.cross(up, a); [racimo(m, G_ + (a*x + up*y + s_*z*.050)*VI.K_RIFLE, a*.8 + s_*z*.9 + up*.2, r, az) for z in (1, -1) for x, y, r in ((.86, .030, .085), (-.20, .0, .070))]
    def cortas(): [(m.en('Pistola' + l), racimo(m, g + (q_[0]*.20 + q_[1]*.155)*VI.K_PISTOLA, q_[1]*.8 - q_[0]*.5, .060, az, 3)) for l, sg in VI.LADOS_ for g, q_ in ((AGARRE(MUNECA*V(sg, 1, 1), *EJES_MANO[l][:2]), VI.ejes_pistola(l)),)]
    viste(m, 'arma_rastreador_rifle_epico', rifle); viste(m, 'arma_rastreador_pistolas_epico', cortas)

# ------------------------------------------------------------------------------ la legendaria: la luna llena
def legendario(m):
    """Hilos de luna en los brazos y las botas, y el arma con migas que le flotan alrededor."""
    G_, a, f, n = VI._ejes_arma(); s = np.cross(a, f); G2 = V(1, 1, 1)
    def brazos(m):
        for sg, l in VI.LADOS: C, W = CODO*V(sg, 1, 1), MUNECA*V(sg, 1, 1); m.en('Antebrazo' + l); [RO.anillo_en(m, mz(C, W, t), uni(W - C), RA(t) + .034, .0105, lambda *q: W1, 'Luna') for t in (.36, .90)]
    def pies(m):
        for sg, l in VI.LADOS: R, K = RODILLA*V(sg, 1, 1), TOBILLO*V(sg, 1, 1); m.en('Canilla' + l); [RO.anillo_en(m, mz(R, K, t), uni(K - R), .194 if t < .5 else .180, .0105, lambda *q: W1, 'Luna') for t in (.40, .64)]
    def baston(m, L): m.en('Mandoble'); az = random.Random(3); [m.tubo([G_ + a*(y0 + .12*u)*VI.K_BASTON + (s*math.cos(u*9 + y0) + f*math.sin(u*9 + y0))*.075 for u in np.linspace(0, 1, 11)], [.0085*math.sin(math.pi*(i + .5)/11) + .001 for i in range(11)], W1, 'Luna', n=5, jit=0) for y0 in L]
    def trabuco(m):
        m.en('Escopeta'); up = VI._mira_e(); s_ = np.cross(up, a)
        for x in (.44, .70): c = G_ + (a*x + up*.050)*VI.K_TRABUCO; RO.anillo_en(m, c, a, .112*VI.K_TRABUCO, .0100, lambda *q: W1, 'Luna', lado=up)
    for c in VI.CLASES: r = lambda q: en_ranura(q, c) + '_legendario'; viste(m, r('armadura'), brazos, m); viste(m, r('zapatos'), pies, m)
    viste(m, 'arma_legendario', baston, m, (-.62, -.34, .30)); viste(m, 'arma_chaman_legendario', baston, m, (-.62, -.34, .30)); viste(m, 'arma_rastreador_legendario', trabuco, m)
    def rifle(m):
        m.en('Escopeta'); up = VI._mira_e()
        for x in (.50, .90): RO.anillo_en(m, G_ + (a*x + up*.045)*VI.K_RIFLE, a, .074*VI.K_RIFLE, .0095, lambda *q: W1, 'Luna', lado=up)
    def cortas(m):
        for l, sg in VI.LADOS_: u, up = VI.ejes_pistola(l); m.en('Pistola' + l); RO.anillo_en(m, AGARRE(MUNECA*V(sg, 1, 1), *EJES_MANO[l][:2]) + (u*.230 + up*.128)*VI.K_PISTOLA, u, .047*VI.K_PISTOLA, .0080, lambda *q: W1, 'Luna', lado=up)
    viste(m, 'arma_rastreador_rifle_legendario', rifle, m); viste(m, 'arma_rastreador_pistolas_legendario', cortas, m)
def halo(m):
    """La luna llena, mordida, que le flota detrás de la cabeza. Las migas giran aparte."""
    c = hg(0, .145, -.56); m.pieza('LunaH', c, 'Torso'); m.pieza('MigasH', c, 'Torso')
    def f(m):
        m.en('LunaH'); RO.pal('legendario', 'brujo'); luna(m, c, V(0, .05, 1), .46, ang=52, mat='Luna', rb=.56, g=.10)
        m.en('MigasH'); az = random.Random(12)
        for i in range(14): t = TAU_*i/14; r = .585 + .05*math.sin(i*2.3); m.gema(c + V(math.cos(t)*r, math.sin(t)*r, .03*math.sin(i*3.1)), uni(V(math.cos(t), math.sin(t), .3)), az.uniform(.016, .034), az.uniform(.016, .030), W1, 'Luna' if i % 3 else 'Brillo', n=5)
    r = RO.RAREZA
    for cl in VI.CLASES: viste(m, en_ranura('casco', cl) + '_legendario', f, m)
    RO.pal(r, 'brujo')
