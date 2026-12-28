"""Los adornos del Golden en épico (amatistas que le brotan, como las hojas a su palo) y legendario (el sol detrás de la cabeza y alas: de hojas de oro el Chamán, de olas el
Guardián, de plumas el Rastreador), y lo que se le ve alrededor cuando hace sus gracias."""
import math, random, types
import numpy as np
import golden_retriever_vivo as VI, golden_retriever_ropa as RO, maine_coon as GATO
from golden_retriever import *
from golden_retriever_copias import GV
viste, en_ranura = GV.viste, VI.en_ranura
AMA = c_('#f3d9ff', '#cf8bff', '#9a4df0', '#5b1fae'); O0, O1, O2 = c_('#fff6c8', '#ffd45e', '#e59a2c')
EFECTOS = GV.EFECTOS + ('BotonG', 'LlaveG', 'Mariposa', 'MalaD', 'MalaI', 'Salpica', 'Flor', 'Brote', 'HuellaL', 'HojaF', 'Onda', 'Cresta', 'PatoG')

def cristal(m, p, d, L, r, az):
    """Prisma de seis caras con punta: cada cara con su tono, para que se lea como cristal."""
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .8 else X); a0 = az.uniform(0, 1); q = lambda t, k: np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a))*r*k for a in (2*math.pi*(i + a0)/6 for i in range(6))]); m.loft([q(-.10, .75), q(.10, 1.0), q(.68, .92), q(1.0, .04)], lambda u, k, c, n: AMA[(k*2 + (u > .6)) % 4] if u < .6 else AMA[k % 2], 'Cristal', (False, False), jit=.05)

def epico(m):
    az = random.Random(77)
    def hombros(sube):
        for l, sg in (('D', 1), ('I', -1)):
            H = HOMBRO*V(sg, 1, 1); m.en('Hombrera' + l)
            for x, y, z, dx, dy, dz, L, r in ((.03, .165, -.03, .30, 1, -.25, .230, .036), (.10, .130, .03, .75, 1, .10, .175, .030), (-.04, .160, .02, -.15, 1, .05, .150, .027), (.09, .120, -.09, .60, .8, -.70, .165, .028), (.155, .060, -.02, 1.1, .5, -.1, .120, .023)): cristal(m, H + V(sg*x, y + sube, z), V(sg*dx, dy, dz), L, r, az)
    def corona():
        m.en('Casco')
        for g, L in ((-62, .13), (-24, .17), (0, .215), (24, .17), (62, .13)): q = m.pegar(['Casco', 'Cabeza'], [h_(math.sin(math.radians(g)), .255, math.cos(math.radians(g)) - .02)], [V(-math.sin(math.radians(g)), 0, -math.cos(math.radians(g)))])[0]; p = q[0]; d = uni((p - h_(0, p[1] - HC[1], -.02))*V(1, 0, 1)); cristal(m, p - d*.01, d*.55 + Y*1.0, L, .024, az)
    def yelmo():
        m.en('Casco')
        for sg in (1, -1): [cristal(m, h_(sg*x, y, z), V(sg*dx, dy, dz), L, .026, az) for x, y, z, dx, dy, dz, L in ((.205, .270, .030, .6, 1, .25, .17), (.250, .215, -.060, .9, .9, -.2, .20), (.245, .190, -.150, .9, .6, -.7, .15))]
    def sombrero():
        m.en('Casco'); [cristal(m, h_(math.sin(math.radians(g))*.330, .245, -.034 + math.cos(math.radians(g))*.325), V(math.sin(math.radians(g))*.7, 1, math.cos(math.radians(g))*.7), L, .023, az) for g, L in ((-52, .12), (-30, .155), (38, .13), (62, .16), (84, .12))]
    G_, a, f, n = VI._ejes_arma(); s = np.cross(a, f)
    def baston(): m.en('Mandoble'); T = G_ + a*(VI.LARGO[1] - .34); [cristal(m, T + a*.225 + (s*math.cos(t) + f*math.sin(t))*.095, s*math.cos(t) + f*math.sin(t) + a*.95, .150 if i % 2 else .115, .024, az) for i, t in enumerate(np.linspace(0, 2*math.pi, 8)[:-1] + .2)]; cristal(m, G_ - a*(VI.LARGO[0] - .02), -a, .075, .034, az)
    def lanza():
        m.en('Mandoble'); T = G_ + a*(VI.LARGO_L[1] - .42); [cristal(m, T + s*sg*.036 - a*.01, a*.75 + s*sg*.75, L, .022, az) for sg in (1, -1) for L in (.135,)]; [cristal(m, T + f*sg*.036 - a*.03, a*.6 + f*sg*.9, .095, .019, az) for sg in (1, -1)]
        m.en('Escudo'); g, S, U, N, c = VI._ejes_escudo(); [cristal(m, c + S*x + U*y + N*.02, S*dx + U*dy + N*.25, L, .030, az) for x, y, dx, dy, L in ((0, .725, 0, 1, .17), (.12, .690, .45, 1, .13), (-.12, .690, -.45, 1, .13), (.325, .10, 1, .25, .12), (-.325, .10, -1, .25, .12), (0, -.715, 0, -1, .11))]
    def larga(x0): m.en('Escopeta'); up = VI._mira_e(); s_ = np.cross(up, a); [cristal(m, G_ + a*x + up*y + s_*z*.036, a*.9 + s_*z*.8 + up*.2, L, .019, az) for z in (1, -1) for x, y, L in ((x0, .040, .11), (x0 - .12, .035, .085))]
    def cortas(): [(m.en('Pistola' + l), [cristal(m, q[0] + q[1]*.30 + q[2]*.120 + np.cross(q[2], q[1])*z*.026, q[1]*.8 + np.cross(q[2], q[1])*z*.9, .070, .015, az) for z in (1, -1)]) for l, sg in (('D', 1), ('I', -1)) for q in ((AGARRE(MUNECA*V(sg, 1, 1), *EJES_MANO[l][:2]), *VI.ejes_pistola(l)),)]
    for c, k in (('chaman', .020), ('guardian', .045), ('rastreador', .0)): viste(m, en_ranura('armadura', c) + '_epico', hombros, k)
    viste(m, 'casco_epico', corona); viste(m, 'casco_guardian_epico', yelmo); viste(m, 'casco_rastreador_epico', sombrero); viste(m, 'arma_epico', baston); viste(m, 'arma_guardian_epico', lanza); viste(m, 'arma_rastreador_epico', larga, .84); viste(m, 'arma_rastreador_rifle_epico', larga, 1.02); viste(m, 'arma_rastreador_pistolas_epico', cortas)

ALA = lambda sg: (V(sg*.150, 1.315, -.300), V(sg*.560, 1.640, -.430), V(sg*.930, 1.760, -.560))                            # de dónde nace cada ala, su codo y su punta
def legendario(m):
    W = V(1, 1, 1)
    def alas(tipo):
        az = random.Random(88)
        for l, sg in (('D', 1), ('I', -1)):
            A, B, C = ALA(sg); h0 = m.pieza('Ala' + l, A, 'Torso') if 'Ala' + l not in m.piezas else 'Ala' + l; h1 = m.pieza('AlaP' + l, B, h0) if 'AlaP' + l not in m.piezas else 'AlaP' + l; at = V(0, .05, -1)
            def una(p, d, L, w, chica=False):
                if tipo == 'chaman': RO.hoja(m, p, d, at, L, w*1.10, O2 if chica else O1, O0, dobla=.10, mat='Pluma')
                elif tipo == 'rastreador': m.mechon(p, d, L, w*.92, .012, C0, C0, arriba=at, dobla=at*.08, quilla=.6, perfil=((0, .45), (.22, .92), (.60, 1), (.82, .84), (.92, .55), (1, .05)), mat='Pluma', jit=.03); d_ = uni(d); m.mechon(p + d_*L*.74, d_, L*.27, w*.80, .014, O1, O0, arriba=at, quilla=.7, perfil=((0, .98), (.4, .80), (.75, .45), (1, .04)), mat='Pluma', jit=.03)
                else: m.loft([ovalo(x_, sx, sy, r*w*2.0, r*.028, n=6, p=1.8, fase=.5) for x_, sx, sy, r in _ola(p, d, L, sg)], lambda u, k, c, n: mz(C2, C0, min(1, .35 + u)) if u < .72 else mz(O1, O0, (u - .72)/.28), 'Pluma', jit=.03)
            m.en(h0); m.tubo([A, mz(A, B, .5) + Y*.03, B], [.036, .032, .026], lambda u, k, c, n: mz(O2, O0, .5 + .45*n[1]), 'Metal', n=7, jit=.03); m.en(h1); m.tubo([B, mz(B, C, .5) + Y*.03, C], [.026, .022, .010], lambda u, k, c, n: mz(O2, O0, .5 + .45*n[1]), 'Metal', n=7, jit=.03)
            for i in range(8): t = i/7; p = mz(B, C, t); an = math.radians(mz(-98, 8, t**.9)); m.en(h1); una(p - at*.010*i, V(sg*math.cos(an), math.sin(an), -.10 - .02*i), mz(.60, .54, t), .070)
            for i in range(6): t = i/5; p = mz(A, B, .16 + .84*t); an = math.radians(mz(-96, -92, t)); m.en(h0); una(p - at*.006*i, V(sg*math.cos(an)*.6 + sg*.12, math.sin(an), -.10), mz(.34, .56, t), .070)
            for q, (P0, P1, N, L) in enumerate(((A, B, 5, .22), (B, C, 5, .21))):
                m.en((h0, h1)[q]); [una(mz(P0, P1, (i + .5)/N) - at*.034, V(sg*(.15 + .55*q*(i + .5)/N), -1 + .55*q*(i + .5)/N, .05), L, .056, True) for i in range(N)]
    def _ola(p, d, L, sg):                                                                                              # una lengua de ola, que rompe hacia afuera
        d = uni(d); s = uni(np.cross(d, V(0, 0, 1))); return [(p + d*L*u + s*sg*.16*L*u*u*u, uni(s*(1 - .4*u) - d*.5*u*u*sg), V(0, 0, 1), r) for u, r in ((0, .30), (.15, .62), (.38, .92), (.62, 1.0), (.82, .74), (1, .10))]
    def sol_():
        c = h_(0, .140, -.350); m.pieza('Halo', c, 'Cabeza') if 'Halo' not in m.piezas else m.en('Halo'); aro(m, c, Z, .400, .0135, W, 'Aureola', n=36, n2=5); aro(m, c, Z, .340, .0070, W, 'Aureola', n=32, n2=4)
        for i in range(16): t = 2*math.pi*i/16; d = V(math.cos(t), math.sin(t), 0); m.mechon(c + d*.416, d, .190 if i % 2 == 0 else .105, .032, .010, W, W, arriba=Z, quilla=1, mat='Aureola', perfil=((0, .8), (.25, 1), (.7, .45), (1, 0)), jit=0, jit_p=0)
        for i in range(8): t = 2*math.pi*(i + .5)/8; d = V(math.cos(t), math.sin(t), 0); p = c + d*.370; [m.gema(p + d*r*y + np.cross(Z, d)*r*x, Z, .034*k, .005, W, 'Aureola', n=7) for r in (.024,) for x, y, k in ((0, -.45, .42), (-.85, .30, .22), (-.30, .82, .24), (.30, .82, .24), (.85, .30, .22))]
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            K_ = TOBILLO*V(sg, 1, 1); m.en('Pie' + l)
            for i, (an, L) in enumerate(((66, .200), (42, .175), (18, .140))): a = math.radians(an); RO.hoja(m, K_ + V(sg*.120, .010 - .02*i, -.050), V(sg*.45, math.sin(a), -math.cos(a)), V(sg, .1, .2), L, .040, O1, O0, dobla=.1, mat='Pluma')
    for c in VI.CLASES: viste(m, en_ranura('armadura', c) + '_legendario', alas, c); viste(m, en_ranura('casco', c) + '_legendario', sol_); viste(m, en_ranura('zapatos', c) + '_legendario', tobillos)

def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven, modeladas en el origen mirando hacia adelante. Los corazones, las notas y demás son los del Maine Coon, y el
    ovillo también: es de un gato, y él le anda buscando el dueño."""
    GV.MC = types.SimpleNamespace(NOMBRE=NOMBRE, ovillo_suelto=GATO.ovillo_suelto); GV.efectos(m)
    for n in [n for n in m.orden if n.startswith('Hebra')]: del m.piezas[n]; m.orden.remove(n)
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); W = V(1, 1, 1)
    e('BotonG'); B_ = c_('#e8573f', '#ff8a66', '#a8321f', '#5a1c14'); disco(m, V(0, 0, 0), Z, .095, .026, B_[0], 'Piel', n=18, col_canto=B_[2]); aro(m, V(0, 0, .026), Z, .076, .011, B_[1], 'Piel', n=18, n2=5); [m.gema(V(x, y, .0265), Z, .0165, .004, B_[3], 'Piel', n=7) for x in (-.026, .026) for y in (-.026, .026)]; [m.tubo([V(-.026, y, .031), V(.026, -y, .031)], [.0065]*2, RO.K0, 'Tela', n=5) for y in (.026, -.026)]
    e('LlaveG'); aro(m, V(0, .072, 0), Z, .046, .0135, O1, n=16, n2=6); m.tubo([V(0, .028, 0), V(0, -.120, 0)], [.0135]*2, O1, 'Metal', n=7); [m.caja(V(.026, y, 0), X, Y, Z, (.022, .010, .009), O2, 'Metal', b=.25) for y in (-.112, -.082)]; m.gema(V(0, .072, 0), Z, .018, .010, RO.R1, 'Piel', n=8)
    e('PatoG'); RO.pato(m, V(0, 0, 0), Z, X, 1.0)
    e('Mariposa'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=7, fase=.5) for z, r in ((-.055, .003), (-.030, .009), (.005, .011), (.022, .013), (.040, .010), (.050, .004))], c_('#4a2a5c')[0], 'Pelo', jit=.05); [m.tubo([V(sg*.004, .006, .046), V(sg*.014, .026, .066), V(sg*.022, .034, .074)], [.0022, .0018, .0026], c_('#4a2a5c')[0], 'Pelo', n=4) for sg in (1, -1)]
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Mala' + l, (sg*.006, .004, .005), 'Mariposa', .002 if False else 1.0)
        for P, c0, c1 in (([(0, .012), (.045, .060), (.098, .072), (.112, .044), (.084, .008), (.030, -.004)], c_('#ff9a3c')[0], c_('#ffd977')[0]), ([(0, -.002), (.040, -.004), (.076, -.022), (.070, -.054), (.040, -.062), (.010, -.030)], c_('#ff6f61')[0], c_('#ffb36b')[0])):
            m.loft([np.array([V(sg*(.006 + x*k), .004 + dy, .005 + z*k) for x, z in P][::sg]) for dy, k in ((-.0030, .92), (0, 1.0), (.0030, .92))], lambda u, k, c, n, a=c0, b=c1: mz(b, a, min(1, abs(c[0])*11)), 'Pelo', jit=.04); x, z = np.mean(P, 0); m.gema(V(sg*(.012 + x*1.25), .008, .005 + z*1.2), Y, .011, .002, C0, 'Pelo', n=7)
    for i in range(10): e(f'Salpica{i}'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=6, p=2, fase=.5) for z, r in ((-.055, .002), (-.020, .013), (.008, .018), (.026, .010))], W, 'Agua', jit=0, jit_p=0)
    for i in range(5):
        e(f'Flor{i}'); co = c_('#fff3d6', '#ffd0dc', '#ffe58a', '#cfe8ff', '#ffc2a0')[i]; m.tubo([V(0, 0, 0), V(.006, .05, .004), V(0, .105, 0)], [.0062, .0056, .0050], c_('#5fa04a')[0], 'Pelo', n=5); RO.hoja(m, V(.003, .035, 0), V(1, .6, .2), Y, .050, .016, *c_('#4b8f3c', '#8fd06a'), nervio=False); RO.hoja(m, V(.003, .055, 0), V(-1, .7, -.3), Y, .042, .014, *c_('#4b8f3c', '#8fd06a'), nervio=False)
        for k in range(6): a = 2*math.pi*k/6; RO.hoja(m, V(0, .105, 0), uni(V(math.cos(a), .42, math.sin(a))), Y, .048, .019, mz(co, D2, .25), co, nervio=False, dobla=.1)
        m.gema(V(0, .112, 0), Y, .014, .010, O1, 'Pelo', n=7)
    for i in range(3):
        e(f'Brote{i}')
        for d, L, w in ((V(.7, .7, .1), .120, .036), (V(-.7, .8, -.1), .105, .032), (V(0, 1, .25), .135, .034)): RO.hoja(m, V(0, .02, 0), d, V(0, .4, 1), L, w, *c_('#4b8f3c', '#a6e070'), dobla=-.15)
        m.tubo([V(0, -.02, 0), V(0, .04, 0)], [.009, .007], c_('#5fa04a')[0], 'Pelo', n=5)
    for i in range(6):
        e(f'HuellaL{i}'); [m.gema(V(x, 0, z), Y, r, .006, W, 'Brote', n=9, h2=.002, aplana=1.0) for x, z, r in ((0, -.030, .048), (-.062, .030, .022), (-.022, .062, .024), (.022, .062, .024), (.062, .030, .022))]
    for i in range(6): e(f'HojaF{i}'); RO.hoja(m, V(0, -.055, 0), Y, Z, .110, .036, *c_(*(('#4b8f3c', '#a6e070'), ('#c9722a', '#ffc46b'), ('#7da53c', '#e2ee8a'))[i % 3]), dobla=.15)
    for i in range(3):                                                                                                  # una ola chica, con su espuma
        e(f'Cresta{i}'); A_ = lambda t, r: V(math.sin(t)*r, math.cos(t)*r - .10, 0); ts = np.linspace(-.86, .86, 9); m.tubo([A_(t, .150) + V(0, 0, -.012) for t in ts], [.004, .017, .028, .035, .038, .035, .028, .017, .004], W, 'Agua', n=6, jit=0); m.tubo([A_(t, .176) + V(0, 0, .010) for t in ts], [.003, .009, .014, .017, .019, .017, .014, .009, .003], c_('#ffffff')[0], 'Espuma', n=5, jit=0)
        for t, r in ((-.62, .013), (-.34, .017), (-.02, .020), (.30, .016), (.60, .013)): bola(m, A_(t, .196 + .010*math.sin(9*t)) + V(0, 0, .024), (r, r, r), c_('#ffffff')[0], 'Espuma', n=6, jit=0)
    for i in range(3): e(f'Onda{i}'); m.tubo([V(math.sin(t)*.16, math.cos(t)*.16 - .10, 0) for t in np.linspace(-.80, .80, 9)], [.004, .010, .015, .018, .019, .018, .015, .010, .004], W, 'OroLuz', n=5, jit=0)
