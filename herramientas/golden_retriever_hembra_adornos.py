"""Los adornos de la Golden hembra en épico (le florecen amatistas: cada cristal es un pétalo) y legendario (una flor de luz detrás de la cabeza y alas de pétalos: de copihue la
Chamán, de girasol la Guardiana y de libélula la Rastreadora), y lo que se le ve alrededor cuando hace sus gracias."""
import math, random, types
import numpy as np
import golden_retriever_hembra_vivo as VI, golden_retriever_hembra_ropa as RO, golden_retriever_hembra as H
from golden_retriever_hembra import *
from golden_retriever_hembra_copias import GV
viste, en_ranura = GV.viste, VI.en_ranura
AMA = c_('#f7e2ff', '#d79bff', '#a55cf2', '#6526b8'); O0, O1, O2 = c_('#fff6c8', '#ffd45e', '#e59a2c')
EFECTOS = tuple(q for q in GV.EFECTOS if q not in ('OvilloG', 'Hebra')) + ('HuesoG', 'HoyoG', 'MontonG', 'BrotG', 'FlorG', 'Florcita', 'PetF', 'PetM', 'PetG', 'HojaF', 'HuellaL', 'AbejaG', 'RegaderaG', 'Rocio', 'MapaG', 'CharcoG', 'PanoG', 'Tierra', 'Onda', 'TroncoG', 'MargaG')

def cristal(m, p, d, L, r, az, tono=0):
    """Prisma de seis caras con punta: cada cara con su tono, para que se lea como cristal."""
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .8 else X); a0 = az.uniform(0, 1); q = lambda t, k: np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a))*r*k for a in (2*math.pi*(i + a0)/6 for i in range(6))]); m.loft([q(-.10, .62), q(.22, 1.0), q(.62, .94), q(1.0, .04)], lambda u, k, c, n: AMA[(k*2 + tono + (u > .6)) % 4] if u < .6 else AMA[k % 2], 'Cristal', (False, False), jit=.05)
def loto(m, p, n, r, az, np_=6, alto=.8):
    """Una flor de amatista: los pétalos son cristales que se abren, y al medio queda el más largo."""
    n = uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else Z); p = np.asarray(p, float)
    for i in range(np_): a = 2*math.pi*i/np_; e = S*math.cos(a) + N*math.sin(a); cristal(m, p + e*r*.16, e + n*alto*(1 if i % 2 else 1.5), r*(1.0 if i % 2 else .86), r*.24, az, i)
    cristal(m, p, n, r*.78, r*.20, az)

def epico(m):
    az = random.Random(77); sg_ = ((1, 'D'), (-1, 'I'))
    def hombros(pos):
        for sg, l in sg_: m.en('Hombrera' + l); (x, y, z), d, r = pos[l] if isinstance(pos, dict) else pos; H_ = HOMBRO*V(sg, 1, 1); loto(m, H_ + V(sg*x, y, z), V(sg*d[0], d[1], d[2]), r, az)
    def corona(): m.en('Casco'); [(lambda q: q and loto(m, q[0] - q[1]*-.030, uni(q[1] + Y*.9), r, az, 5))(m.pegar(['Casco', 'Cabeza'], [h_(math.sin(math.radians(g))*.9, .262, math.cos(math.radians(g))*.9 - .02)], [V(-math.sin(math.radians(g)), 0, -math.cos(math.radians(g)))])[0]) for g, r in ((-104, .095), (-58, .105), (-12, .120), (92, .100))]
    def yelmo(): m.en('Casco'); [loto(m, h_(sg*x, y, z), V(sg*.8, 1, dz), r, az, 5) for sg in (1, -1) for x, y, z, dz, r in ((.262, .300, .06, .35, .110), (.270, .285, -.15, -.5, .095))]
    def sombrero(): m.en('Casco'); [loto(m, h_(math.sin(math.radians(g))*.335, .240, -.026 + math.cos(math.radians(g))*.335), V(math.sin(math.radians(g)), .9, math.cos(math.radians(g))), r, az, 5) for g, r in ((-62, .095), (-22, .110), (110, .090))]
    G_, a, f, n = VI._ejes_arma(); s = np.cross(a, f)
    def baston(): m.en('Mandoble'); y1 = VI.LARGO[1] - .165; [loto(m, G_ + a*y + s*x + f*.03, uni(s*dx + a*dy + f*.35), r, az, 5) for x, y, dx, dy, r in ((.035, y1 + .02, 1, .5, .095), (-.150, y1 + .185, -.2, 1, .100), (-.030, y1 + .165, .5, 1, .080))]; cristal(m, G_ - a*(VI.LARGO[0] - .10), -a, .110, .040, az)
    def lanza():
        m.en('Mandoble'); T = G_ + a*(VI.LARGO_L[1] - .40); [cristal(m, T + e*.050 - a*.01, a*.75 + e*.80, L, .024, az) for e, L in ((s, .145), (-s, .145), (f, .105), (-f, .105))]
        m.en('Escudo'); g, S, U, N, c = VI._ejes_escudo(); [cristal(m, c + (S*math.cos(t) + U*math.sin(t))*.330 + N*.035, (S*math.cos(t) + U*math.sin(t)) + N*.45, .165 if i % 2 else .120, .034, az, i) for i, t in enumerate(np.linspace(0, 2*math.pi, 13)[:-1])]
    def larga(x0): m.en('Escopeta'); up = VI._mira_e(); s_ = np.cross(up, a); [loto(m, G_ + a*x + up*y + s_*z*.034, s_*z + a*.8 + up*.25, r, az, 5) for z in (1, -1) for x, y, r in ((x0, .062, .070),)]; cristal(m, G_ + a*.02 + up*.10, up + a*.3, .070, .017, az)
    def cortas(): [(m.en('Pistola' + l), [cristal(m, q[0] + q[1]*.23 + q[2]*.122 + np.cross(q[2], q[1])*z*.026, q[1]*.6 + np.cross(q[2], q[1])*z*.9, .062, .015, az) for z in (1, -1)]) for sg, l in sg_ for q in ((AGARRE(MUNECA*V(sg, 1, 1), *EJES_MANO[l][:2]), *VI.ejes_pistola(l)),)]
    viste(m, 'armadura_epico', hombros, ((.075, .100, .035), (.9, 1, .4), .150)); viste(m, 'armadura_guardian_epico', hombros, dict(D=((.170, .000, .090), (1, .25, .8), .120), I=((.110, .075, .030), (.7, 1, .5), .150))); viste(m, 'armadura_rastreador_epico', hombros, ((.080, .105, .030), (.8, 1, .4), .140))
    viste(m, 'casco_epico', corona); viste(m, 'casco_guardian_epico', yelmo); viste(m, 'casco_rastreador_epico', sombrero); viste(m, 'arma_epico', baston); viste(m, 'arma_guardian_epico', lanza); viste(m, 'arma_rastreador_epico', larga, .62); viste(m, 'arma_rastreador_rifle_epico', larga, .64); viste(m, 'arma_rastreador_pistolas_epico', cortas)

ANCHA = ((0, .16), (.14, .52), (.34, .90), (.56, 1.0), (.76, .86), (.91, .52), (1, .05))
def ala_petalo(m, p, d, n, L, w, c0, c1, borde, nervio=O1, curva_=.10, puntos=None):
    """Un pétalo de ala: ancho, con el nervio al medio, las venas que salen de él y el borde de otro color."""
    d = uni(d); n = uni(np.asarray(n, float) - d*np.dot(n, d)); s = np.cross(d, n); an = lambda t: w*float(np.interp(t, *zip(*ANCHA))); f = superficie(lambda x, t: p + d*L*t + s*an(t)*x + n*(-curva_*L*t*t + .10*w*(1 - x*x)*math.sin(math.pi*t)), lambda x, t: p + d*L*t - n)
    pano(m, f, np.linspace(-1, 1, 9), (0, .10, .24, .40, .56, .70, .82, .92, 1), .008, lambda u, v, c, nn: borde if abs(v - .5) > .43 or u > .93 else mz(c0, c1, min(1, max(0, 1.1*u - .10))), 'Pluma', jit=.03)
    for z in (1, -1):
        e = lambda x, t, z=z: (lambda q: q[0] + n*z*.007 - (n*.008 if z < 0 else 0))(f(x, t)); m.tubo([e(0, t) for t in np.linspace(.02, .90, 7)], [.0095*(1 - .7*t) + .001 for t in np.linspace(0, 1, 7)], nervio, 'Metal', n=5, jit=0)
        for t0 in (.18, .36, .54): [m.tubo([e(0, t0), e(q*.42, t0 + .10), e(q*.78, t0 + .16)], [.0052, .0042, .0022], nervio, 'Metal', n=4, jit=0) for q in (1, -1)]
    if puntos is not None: [m.gema(f(x, t)[0] + n*z*.010, n*z, .0125, .003, puntos, 'Tela', n=6, jit=0) for z in (1, -1) for x, t in ((-.42, .50), (.40, .46), (-.30, .68), (.34, .70), (.0, .80), (-.55, .60), (.56, .60))]
RAIZ_A = lambda sg: V(sg*.105, 1.200, -.340)
def legendario(m):
    W = V(1, 1, 1); MA0, MA1 = c_('#fffdf2', '#ffe9c2')
    def alas(tipo):
        for sg, l in ((1, 'D'), (-1, 'I')):
            A = RAIZ_A(sg); h0 = m.pieza('Ala' + l, A, 'Torso') if 'Ala' + l not in m.piezas else 'Ala' + l; h1 = m.pieza('AlaP' + l, A + V(sg*.02, .03, 0), h0) if 'AlaP' + l not in m.piezas else 'AlaP' + l; at = V(sg*.25, .05, -1)
            if tipo == 'chaman': up, lo = ((V(sg*.86, 1.0, -.30), .92, .205), (V(sg*1.0, .36, -.34), .80, .175)), ((V(sg*.95, -.30, -.30), .62, .150), (V(sg*.55, -.95, -.22), .50, .120)); c0, c1, bo, pu = c_('#d42a62')[0], c_('#ff9dbd')[0], c_('#fff0f4')[0], MA0
            elif tipo == 'guardian': up, lo = ((V(sg*.62, 1.0, -.26), .82, .120), (V(sg*.92, .72, -.30), .90, .125), (V(sg*1.0, .30, -.34), .84, .120)), ((V(sg*1.0, -.10, -.34), .72, .112), (V(sg*.85, -.52, -.30), .58, .104), (V(sg*.50, -.95, -.22), .46, .092)); c0, c1, bo, pu = c_('#e8761f')[0], c_('#ffd44a')[0], c_('#fff3b8')[0], None
            else: up, lo = ((V(sg*.90, .80, -.26), 1.06, .115),), ((V(sg*1.0, .16, -.30), .92, .110),); c0, c1, bo, pu = c_('#7fd2f0')[0], c_('#e8fbff')[0], c_('#ffffff')[0], None
            m.en(h1); [ala_petalo(m, A + V(sg*.03, .02, -.012*i), d, at, L, w, c0, c1, bo, puntos=pu) for i, (d, L, w) in enumerate(up)]; m.en(h0); [ala_petalo(m, A + V(sg*.03, -.02, -.020 - .012*i), d, at, L, w, c0, c1, bo, puntos=pu) for i, (d, L, w) in enumerate(lo)]
            bola(m, A, (.052, .052, .040), O1, 'Metal', n=9); m.gema(A - Z*.036, -Z, .034, .022, W, 'Sol', n=8)
    def flor_luz():
        """La aureola: su emblema dibujado con luz."""
        c = h_(0, .150, -.350); m.pieza('Halo', c, 'Cabeza') if 'Halo' not in m.piezas else m.en('Halo'); aro(m, c, Z, .300, .0075, W, 'Aureola', n=36, n2=4)
        for i in range(8):
            t = 2*math.pi*(i + .5)/8; d, s = V(math.sin(t), math.cos(t), 0), V(math.cos(t), -math.sin(t), 0); m.tubo([c + d*(.300 + y) + s*x for x, y in ((-.060, .0), (-.092, .070), (-.078, .150), (0, .215), (.078, .150), (.092, .070), (.060, .0))], [.0085, .0110, .0115, .0120, .0115, .0110, .0085], W, 'Aureola', n=5, jit=0); m.gema(c + d*.375, Z, .015, .006, W, 'Aureola', n=7)
        for i in range(16): t = 2*math.pi*i/16; d = V(math.sin(t), math.cos(t), 0); m.mechon(c + d*(.545 if i % 2 else .500), d, .095 if i % 2 else .060, .014, .006, W, W, arriba=Z, quilla=1, mat='Aureola', perfil=((0, .3), (.3, 1), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for sg, l in ((1, 'D'), (-1, 'I')):
            K_ = TOBILLO*V(sg, 1, 1); m.en('Pie' + l); [RO.hoja(m, K_ + V(sg*.118, .030 - .02*i, -.040), V(sg*.55, math.sin(math.radians(an)), -math.cos(math.radians(an))), V(sg, .1, .2), L, .044, O2, O0, dobla=.1, mat='Pluma') for i, (an, L) in enumerate(((68, .185), (40, .170), (12, .135)))]
            m.gema(K_ + V(sg*.126, .020, -.030), V(sg, .1, -.1), .024, .012, W, 'Sol', n=8)
    for c in VI.CLASES: viste(m, en_ranura('armadura', c) + '_legendario', alas, c); viste(m, en_ranura('casco', c) + '_legendario', flor_luz); viste(m, en_ranura('zapatos', c) + '_legendario', tobillos)

def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven, modeladas en el origen mirando hacia adelante. Los corazones, las notas y demás son los del Maine Coon."""
    GV.MC = types.SimpleNamespace(NOMBRE=NOMBRE, ovillo_suelto=lambda m, p, r: m.pieza('OvilloG', (0, 0, 0), None)); GV.efectos(m)
    for n in [n for n in m.orden if n.startswith(('Hebra', 'OvilloG'))]: del m.piezas[n]; m.orden.remove(n)
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); W = V(1, 1, 1); T0, T1, T2, T3 = H.T_0, H.T_1, H.T_2, H.T_3; tie = lambda u, k, c, n: mz(T3, T0, min(1, max(0, .34 + .5*n[1] + .15*n[2])))
    v0, v1, v2, v3 = c_('#e2f29a', '#a3cf5e', '#639f49', '#38723f'); r0, r1, r2, r3 = c_('#ffd9e4', '#ffa3c3', '#f2709f', '#c9467d')
    e('HuesoG'); RO.hueso(m, V(0, 0, 0), X, Y, .36, .040); [m.tubo([V(x, .036, .0), V(x, 0, .036), V(x, -.036, 0), V(x, 0, -.036), V(x, .036, 0)], [.012]*5, r2, 'Tela', n=5) for x in (0,)]; [RO.petalo(m, V(0, .034, .012), V(sg, .55, .3), Z, .075, .034, r3, r1) for sg in (1, -1)]
    az = random.Random(2); K_ = [1 + az.uniform(-.10, .10) for _ in range(16)]; an = lambda k, h: np.array([V(math.cos(t)*k*K_[i], h, math.sin(t)*k*K_[i]*.88) for i, t in enumerate(2*math.pi*j/16 for j in range(16))])
    e('HoyoG'); m.loft([an(.250, -.01), an(.205, .040), an(.160, .034), an(.120, .008), an(.010, .006)], lambda u, k, c, n: tie(u, k, c, n) if u < .55 else T3*.5, 'Pelo', jit=.08)
    e('MontonG'); m.loft([an(.215, -.01), an(.185, .035), an(.120, .082), an(.050, .104), an(.004, .106)], tie, 'Pelo', jit=.09)
    e('BrotG'); m.tubo([V(0, -.02, 0), V(.006, .05, 0), V(0, .105, 0)], [.0110, .0095, .0080], v2, 'Tela', n=6); [RO.hoja(m, V(0, .100, 0), uni(V(sg, .85, .15)), uni(V(-sg*.6, .7, .5)), .120, .046, v2, v0, dobla=-.25) for sg in (1, -1)]
    def alta(nom, h, f):
        e(nom); P = [V(0, -.02, 0), V(.022, h*.34, .010), V(-.012, h*.70, -.004), V(0, h, .012)]; m.tubo([curva([(i/3, q) for i, q in enumerate(P)], t) for t in np.linspace(0, 1, 9)], [.0150*(1 - .45*t) for t in np.linspace(0, 1, 9)], lambda u, k, c, n: mz(v3, v1, RO.sube(n)), 'Tela', n=6); [RO.hoja(m, curva([(i/3, q) for i, q in enumerate(P)], t), uni(V(sg, .45, .2)), uni(V(-sg*.3, 1, .4)), L, .046, v3, v1, dobla=-.25) for sg, t, L in ((1, .30, .150), (-1, .48, .135), (1, .66, .100))]; f(P[-1])
    alta('FlorG0', .46, lambda p: RO.flor(m, p, uni(V(0, .45, 1)), .150, 7, r2, r0, capas=2, abre=.22)); alta('FlorG1', .40, lambda p: RO.margarita(m, p, uni(V(0, .55, 1)), .135, 13)); alta('FlorG2', .54, lambda p: (RO.flor(m, p, uni(V(0, .35, 1)), .155, 13, *c_('#e8981f', '#ffcf42'), cen=c_('#4a2a17')[0], capas=2, abre=.16, k_cen=.42, w=.30)))
    for i in range(6): e(f'Florcita{i}'); [RO.margarita(m, V(0, 0, 0), Y, .062) if i % 3 == 0 else RO.flor(m, V(0, 0, 0), Y, .062, 5, r2, r0) if i % 3 == 1 else RO.flor(m, V(0, 0, 0), Y, .058, 6, *c_('#e8981f', '#fff0a0'))]
    e('MargaG'); m.tubo([V(0, -.20, 0), V(.008, -.10, .004), V(0, 0, 0)], [.0085, .0080, .0072], v2, 'Tela', n=6); RO.hoja(m, V(.006, -.11, 0), uni(V(1, .7, .1)), uni(V(-.4, .8, .4)), .070, .024, v3, v1); m.gema(V(0, .012, 0), Y, .032, .020, c_('#ffcf42')[0], 'Pelo', n=9)      # la margarita que deshoja: el botón; sus pétalos son los PetM
    for i in range(10): e(f'PetF{i}'); RO.petalo(m, V(0, 0, -.045), Z, Y, .096, .040, *((r3, r1), (r2, r0), (r3, r0))[i % 3], dobla=-.22)      # pétalos de copihue
    for i in range(8): e(f'PetM{i}'); RO.petalo(m, V(0, 0, -.045), Z, Y, .092, .028, *c_('#efe2c8', '#fffaf0'), dobla=-.20)                   # y de margarita
    for i in range(10): e(f'PetG{i}'); RO.petalo(m, V(0, 0, -.045), Z, Y, .104, .036, *((c_('#f29a12')[0], c_('#ffcf3a')[0]), (c_('#e07f08')[0], c_('#ffb91f')[0]))[i % 2], dobla=-.20)      # y del girasol
    for i in range(6): e(f'HojaF{i}'); RO.hoja(m, V(0, -.055, 0), Y, Z, .110, .036, *((v3, v1), (v2, v0), (v3, v0))[i % 3], dobla=.15)
    for i in range(6): e(f'HuellaL{i}'); [m.gema(V(x, 0, z), Y, r, .006, W, 'Brote', n=9, h2=.002, aplana=1.0) for x, z, r in ((0, -.030, .048), (-.062, .030, .022), (-.022, .062, .024), (.022, .062, .024), (.062, .030, .022))]
    VI.abeja_viva(m, 'AbejaG', NOMBRE, V(0, 0, 0), Z, Y, 1.25); m.piezas['AbejaG']['escala'] = .002
    ros = lambda u, k, c, n: mz(r3, r1, RO.sube(n)); e('RegaderaG'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=14, p=2.1, fase=.5) for y, r in ((-.105, .082), (-.100, .094), (.060, .078), (.075, .084), (.085, .078))], ros, 'Metal', (True, False), jit=.03); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=14, fase=.5) for y, r in ((.085, .078), (.050, .070), (.048, .01))], c_('#2f8cca')[0], 'Piel', (False, True), hueco=True, jit=.02)      # llena hasta arriba
    m.tubo([V(0, -.060, .070), V(0, -.010, .150), V(0, .060, .215)], [.026, .019, .017], ros, 'Metal', n=8); m.loft([ovalo(V(0, .060, .215) + uni(V(0, .75, .70))*y, X, uni(V(0, .70, -.75)), r, r, n=12, fase=.5) for y, r in ((-.004, .018), (.030, .048), (.040, .050), (.046, .044), (.050, .004))], lambda u, k, c, n: mz(O2, O0, RO.sube(n)), 'Metal', jit=.03); m.tubo([V(0, .070, -.070), V(0, .150, -.110), V(0, .130, -.180), V(0, .020, -.170), V(0, -.050, -.088)], [.0125]*5, lambda u, k, c, n: mz(O2, O0, RO.sube(n)), 'Metal', n=7); RO.flor(m, V(.0885, -.020, 0), X, .044, 5, *c_('#efe2c8', '#fffaf0')); RO.flor(m, V(-.0885, -.020, 0), -X, .044, 5, *c_('#efe2c8', '#fffaf0'))
    for i in range(10): e(f'Rocio{i}'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=6, p=2, fase=.5) for y, r in ((-.026, .003), (-.014, .012), (.006, .011), (.036, .001))], W, 'Agua', jit=0, jit_p=0)
    e('MapaG'); f = superficie(lambda x, y: V(x, y, .020*math.sin(x*9) + .010*math.sin(y*14)), lambda x, y: V(x, y, -1)); pano(m, f, np.linspace(-.21, .21, 9), np.linspace(-.150, .150, 7), .007, lambda u, v, c, n: c_('#d3b78a')[0] if min(u, v, 1 - u, 1 - v) < .07 else c_('#f6e6c6')[0], 'Tela', jit=.03)
    for z in (1, -1): g_ = lambda x, y, z=z: (lambda q: (q[0] + V(0, 0, z*.008), V(0, 0, z)))(f(x, y)); [ribete(m, g_, [(x - .024, y - .024), (x + .024, y + .024)], .0058, RO.ROJO, 'Tinta', n=4, alza=.001) or ribete(m, g_, [(x + .024, y - .024), (x - .024, y + .024)], .0058, RO.ROJO, 'Tinta', n=4, alza=.001) for x, y in ((-.120, .070), (.110, -.060), (.020, .080))]; [m.gema(g_(x, y)[0], V(0, 0, z), .0060, .002, T2, 'Tinta', n=5, jit=0) for x, y in ((-.085, .045), (-.050, .020), (-.015, -.002), (.020, -.020), (.060, -.036))]
    e('PanoG'); f = superficie(lambda x, y: V(x*(1 - .55*y)*.5, -y*.30, .045*math.sin(x*5 + 1)*y + .030*math.sin(y*7)), lambda x, y: V(x*.5, -y*.30, -1)); pano(m, f, np.linspace(-.34, .34, 9), np.linspace(0, 1, 7), .006, lambda u, v, c, n: c_('#ffffff')[0] if .06 < u < .92 else r1, 'Tela', jit=.02)      # el pañuelo de la cueca
    e('CharcoG'); m.loft([np.array([V(math.cos(t)*r*(1 + .10*math.sin(3*t)), h, math.sin(t)*r*.80*(1 + .08*math.cos(2*t))) for t in np.linspace(0, 2*math.pi, 25)[:-1]]) for r, h in ((.44, .000), (.42, .008), (.20, .009), (.01, .009))], lambda u, k, c, n: mz(c_('#3f86b8')[0], c_('#a8dcf6')[0], .35 + .4*(k % 5 == 0)), 'Tela', (False, True), jit=.04)
    e('TroncoG'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=10, p=2.2, fase=.5) for y, r in ((-.02, .190), (.05, .165), (.250, .150), (.290, .156))], lambda u, k, c, n: mz(T3, T1, RO.sube(n) if k % 2 else .3), 'Cuero', (False, False), jit=.06); m.loft([ovalo(V(0, .290, 0), X, Z, r, r, n=10, p=2.2, fase=.5) for r in (.156, .110, .060, .004)], lambda u, k, c, n: c_('#e8c890', '#c79560')[int(u*3.2) % 2], 'Cuero', (False, True), jit=.03)
    for i in range(12): e(f'Tierra{i}'); az = random.Random(40 + i); s = az.uniform(.026, .058); m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), s, s*.7, mz(T3, T0, .3 + .5*az.random()), 'Pelo', n=6, h2=s*.6)
    for i in range(3): e(f'Onda{i}'); m.tubo([V(math.sin(t)*.16, math.cos(t)*.16, 0) for t in np.linspace(0, 2*math.pi, 33)], [.0052]*33, W, 'Polen', n=4, jit=0, tapas=(False, False))      # un anillo de polen
