"""Efectos del Armadillo caballero: piezas escondidas en el modelo (escala 0,002) y las funciones que las muestran.

Dos familias de color, para que se lean solas: acero y piedra = golpe de su cuerpo o su equipo; dorado = honor (magia). Rojo en el piso = aviso: el anillo de afuera es el tamaño y el de
adentro crece hasta tocarlo justo cuando pega. El polvo, las chispas y la sal son partículas (armadillo_video.py); en el juego, CPUParticles3D.
"""
import random
from armadillo_formas import *
from caracol_fx import _esc, _anillo, _tira, _palabra, _u, marca, franja, cuna, estalla, onda, anillo, tajo, arco, palabra, corona, soga, une
from actor import lim, sube, pulso, vuela, mat, FORMA

O_ = V(0, 0, 0); TI0, TI1, TI2 = C_('#a08fb0', '#6f5f86', '#443860')          # piedra morada de la fortaleza
HO0, HO1, HO2 = C_('#8fd07a', '#4f9a4e', '#2f6638')                          # lechuga
N_MARCA, N_ANILLO, N_TERRON, N_HOR, N_ESC, N_LAN, N_MON = 6, 6, 16, 72, 9, 5, 7

def losa(m, c, r, col, mat='Barro', eje=Y, n=6, az=[7]):
    """Un pedazo de piedra facetado, de un solo color."""
    az[0] = (az[0]*37 + 11) % 997; bola(m, c, r, lambda u, k, q, nn: col*(.80 + .35*lim_(.5 + .5*float(nn[1]))), mat, n=n, p=2.6, eje=eje, filas=(-.88, -.20, .52, .90), giro_=az[0]*.37, jit=.07)
def _hormiga(m, nom, k):
    """Una prima de Miga: tres bolitas, seis patas y las mismas pocas ganas. Mide 1 de largo; y arriba, z adelante."""
    _esc(m, nom); c0, c1, c2 = (MG0, MG1, MG2) if k % 3 else (MG1, MG2, MG3); co = lambda u, i, q, n: mz(c2, c1, lim_(.45 + .7*float(n[1])))
    bola(m, V(0, .20, -.30), (.160, .150, .215), co, 'Mascara', n=6, eje=uni(V(0, .15, -1)), filas=(-.90, -.35, .40, .90)); bola(m, V(0, .20, .02), (.100, .100, .130), co, 'Mascara', n=5, eje=Z, filas=(-.8, .8)); bola(m, V(0, .27, .28), (.165, .150, .155), co, 'Mascara', n=7, filas=(-.90, -.35, .40, .90))
    for s in (1, -1):
        m.gema(V(s*.085, .300, .395), uni(V(s*.45, .1, 1)), .066, .018, BLANCO, 'Ojo', n=6); m.gema(V(s*.092, .295, .416), uni(V(s*.35, .1, 1)), .032, .008, NEGRO, 'Tinta', n=5); m.tubo([V(s*.05, .38, .30), V(s*.12, .54, .40)], [.018, .014], c2, 'Mascara', n=3)
        for z, w in ((.12, .10), (.0, -.02), (-.10, -.20)): m.tubo([V(s*.06, .18, z), V(s*.21, .27, z + w*.5), V(s*.29, .0, z + w)], [.024, .020, .014], c2, 'Mascara', n=3)
def piezas(m):
    az = random.Random(9)
    # ---- avisos
    for i in range(N_MARCA): _esc(m, f'FxMarca{i}'); _anillo(m, .93, 1.0, .004, 'FxRojo'); [_anillo(m, .84, .895, .004, 'FxRojo', n=2, desde=(k + .18)/16, hasta=(k + .82)/16) for k in range(16)]; _esc(m, f'FxLleno{i}'); _anillo(m, .90, 1.0, .006, 'FxRojo')
    _esc(m, 'FxFranja'); [_tira(m, [(s*.5, 0), (s*.5, 1)], .030, .008, 'FxRojo') for s in (1, -1)]; [_tira(m, [(-.5, z), (.5, z)], .012, .008, 'FxRojo') for z in (.006, .994)]; [_tira(m, [(-.32, .06 + .14*k), (0, .12 + .14*k), (.32, .06 + .14*k)], .026, .008, 'FxRojo') for k in range(6)]
    _esc(m, 'FxCuna'); G = [math.radians(a) for a in np.linspace(-46, 46, 17)]; _tira(m, [(math.sin(a), math.cos(a)) for a in G], .024, .008, 'FxRojo'); _tira(m, [(math.sin(a)*.86, math.cos(a)*.86) for a in G], .009, .008, 'FxRojo'); [_tira(m, [(0, 0), (math.sin(a), math.cos(a))], .016, .008, 'FxRojo') for a in (G[0], G[-1])]; _esc(m, 'FxCunaL'); _tira(m, [(math.sin(a), math.cos(a)) for a in G], .030, .010, 'FxRojo')
    for i in range(6): _esc(m, f'FxVa{i}'); _tira(m, [(-.5, -.35), (0, .35), (.5, -.35)], .10, .009, 'FxRojo')          # flechas del rebote
    # ---- golpes y ondas: 0 a 4 doradas, 5 a 9 blancas y turquesas (metal contra metal)
    for i in range(10):
        _esc(m, f'FxEstrella{i}'); g_ = math.pi*(3 - math.sqrt(5)); a, b = ('FxOro', 'FxOro2') if i < 5 else ('FxTurq', 'FxOro2')
        for k in range(15): y = 1 - 2*(k + .5)/15; h = math.sqrt(1 - y*y); d = V(h*math.cos(g_*k), y, h*math.sin(g_*k)); m.mechon(d*.02, d, .30*(1.0 if k % 2 else .62), .040, .034, BLANCO, BLANCO, arriba=Y if abs(d[1]) < .9 else X, perfil=((0, .8), (.25, 1), (1, 0)), mat=b if k % 2 else a, quilla=1, jit=0, jit_p=0)
    for i in range(4):
        _esc(m, f'FxOnda{i}'); n = 40; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .085*(1 + .45*math.sin(a*9) + .25*math.sin(a*17 + 1)); S_.append(np.array([o*.88 + Y*.004, o*.97 + Y*h, o*1.02 + Y*.004]))
        m.loft(S_, BLANCO, 'FxOro' if i % 2 else 'FxLuz', tapas=(False, False), jit=0, jit_p=0)
    for i in range(3):          # la piedra que levanta un porrazo
        _esc(m, f'FxOla{i}'); n = 44; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .150*(1 + .40*math.sin(a*7 + i) + .28*math.sin(a*13 + 1)); S_.append(np.array([o*.80 + Y*.002, o*.90 + Y*h*.72, o*(1.0 + .03*math.sin(a*11)) + Y*h, o*1.03 + Y*h*.35, o*1.06 + Y*.002]))
        m.loft(S_, lambda u, k, c, nn: mz(TI1, TI0, lim_(.75 - .7*float(nn[1]))), 'Barro', tapas=(False, False), jit=.10)
    for i in range(N_ANILLO): _esc(m, f'FxAnillo{i}'); aro(m, O_, Z, 1.0, .024, BLANCO, ('FxOro', 'FxOro2', 'FxLuz', 'FxTurq', 'FxOro2', 'FxTurq')[i], n=44, n2=5, jit=0)
    for i in range(5):          # medialuna de un golpe que barre: en el piso x-z, de -70° a 70°
        _esc(m, f'FxTajo{i}'); S_ = []
        for k in range(23): u = k/22; a = math.radians(-74 + 148*u); o = V(math.sin(a), 0, math.cos(a)); w = .17*math.sin(math.pi*min(1, .04 + .96*u))**.8*(.35 + .65*u); S_.append(np.array([o*(1 - w), o*(1 - w*.45) + Y*.010*w*8, o, o*(1 - w*.45) - Y*.010*w*8]))
        m.loft(S_, BLANCO, ('FxOro2', 'FxTurq', 'FxOro', 'FxOro2', 'FxTurq')[i], jit=0, jit_p=0)
    for i in range(N_TERRON): _esc(m, f'FxBarro{i}'); r = .040 + .026*((i*7) % 5)/4; losa(m, O_, (r, r*.85, r*1.1), mz(TI1, TI0, (i*3 % 5)/5), 'Barro', eje=uni(V(az.uniform(-.6, .6), 1, az.uniform(-.6, .6))), n=6)
    for i in range(2):          # grieta: donde se estrella
        _esc(m, f'FxGrieta{i}'); _anillo(m, 0.0, .40, .0025, 'Barro', TI2, n=18)
        for k in range(11):
            a = TAU*(k + az.uniform(-.25, .25))/11; o = V(math.sin(a), 0, math.cos(a)); s = V(o[2], 0, -o[0]); L = az.uniform(.75, 1.15); _tira(m, [tuple((o*.30)[[0, 2]]), tuple((o*.55 + s*az.uniform(-.09, .09))[[0, 2]]), tuple((o*.80 + s*az.uniform(-.10, .10))[[0, 2]]), tuple((o*L + s*az.uniform(-.06, .06))[[0, 2]])], lambda u: .050*(1 - u)**.8 + .002, .0035, 'Barro', TI2)
            r = az.uniform(.10, .17); c = o*az.uniform(.40, .52); m.loft([ovalo(c + o*q*.6 + V(0, h, 0), s, o, r*w, r*w*.7, n=5, fase=.3) for q, h, w in ((0, -.02, 1.1), (.05, .07, .95), (.10, .115, .45))], lambda u, k_, c_, nn: mz(TI1, TI0, lim_(.3 + .8*float(nn[1]))), 'Barro', jit=.09)
    # ---- el túnel: hoyo y montones de losas levantadas
    for i in range(2):
        _esc(m, f'FxHoyo{i}'); _anillo(m, 0.0, .78, .0030, 'Tinta', TI2*.45, n=20)
        for k in range(13): a = TAU*(k + az.uniform(-.2, .2))/13; o = V(math.sin(a), 0, math.cos(a)); s = V(o[2], 0, -o[0]); r = az.uniform(.13, .20); losa(m, o*az.uniform(.80, .96) + Y*r*.35, (r, r*.62, r*.9), mz(TI2, TI0, az.uniform(.2, .9)), 'Barro', eje=uni(Y + o*.4 + s*az.uniform(-.3, .3)), n=6)
    for i in range(N_MON): _esc(m, f'FxMonton{i}'); [losa(m, V(math.sin(a)*r_, h, math.cos(a)*r_), (q, q*.8, q), mz(TI2, TI0, az.uniform(.2, .9)), 'Barro', eje=uni(V(math.sin(a)*.6, 1, math.cos(a)*.6)), n=6) for a, r_, h, q in [(0, 0, .12, .30)] + [(TAU*(k + az.uniform(-.2, .2))/6, .30, .03, az.uniform(.16, .24)) for k in range(6)]]
    # ---- honor: escudos y lanzas de luz, y el campo
    for i in range(N_ESC):
        _esc(m, f'FxEscudoL{i}'); f = lambda x, y, h: V(x, y, .10*(1 - x*x - y*y) + h); K = lambda r, n=20: [(r*math.cos(t), r*math.sin(t)) for t in (TAU*j/n for j in range(n))]; P = np.array([[f(r*math.cos(t), r*math.sin(t), 0) for t in (TAU*j/20 for j in range(20))] for r in (.03, .5, .92)]); malla(m, P, BLANCO, 'FxHonor', cv=True, ref=-Z*3, jit=.02); malla(m, P - Z*.04, BLANCO, 'FxHonor', cv=True, ref=-Z*3, jit=.02, dentro=True); m.tubo([f(*q, .0) for q in K(.95)] + [f(*K(.95)[0], .0)], [.055]*21, BLANCO, 'FxOro2', n=5, jit=0, tapas=(False, False))
        calco(m, f, [(x*2.0, y*2.0 - .50) for x, y in ((-.115, .165), (-.150, .325), (-.070, .262), (0, .360), (.070, .262), (.150, .325), (.115, .165))], BLANCO, 'FxOro2', h=.05, centro=(0, 0), jit=0); calco(m, f, [(x*1.0, y*.36 - .32) for x, y in ((-.23, .2), (.23, .2), (.23, -.2), (-.23, -.2))], BLANCO, 'FxOro2', h=.05, centro=(0, -.32), jit=0)
    for i in range(N_LAN):
        _esc(m, f'FxLanzaL{i}'); q = lambda y, r: ovalo(Y*y, X, Z, r, r, n=8, p=2); m.loft([q(0, .004), q(.16, .070), (q(.24, .030))], BLANCO, 'FxOro2', jit=0); m.loft([q(.22, .034), q(1.50, .046), q(1.52, .150), q(1.66, .070), q(1.70, .034), q(2.05, .030), q(2.08, .050), q(2.14, .010)], BLANCO, 'FxHonor', jit=.02); [m.mechon(V(math.cos(a)*.05, 1.66, math.sin(a)*.05), uni(V(math.cos(a), 1.2, math.sin(a))), .42, .07, .02, BLANCO, BLANCO, arriba=Y, mat='FxLuz', jit=0) for a in (0, TAU/3, 2*TAU/3)]
    _esc(m, 'FxCampo'); [_anillo(m, a, b, .006, 'FxOro') for a, b in ((.955, 1.0), (.885, .905), (.50, .520))]; ox = lambda x, y, a: ((x*math.cos(a) + y*math.sin(a)), (-x*math.sin(a) + y*math.cos(a)))
    for k in range(8): a = TAU*k/8; _tira(m, [ox(x*.95, .53 + y*.95, a) for x, y in ((-.115, .02), (-.150, .18), (-.070, .11), (0, .22), (.070, .11), (.150, .18), (.115, .02), (-.115, .02))], .013, .007, 'FxOro2'); a += TAU/16; _tira(m, [ox(0, .56, a), ox(0, .84, a)], .012, .007, 'FxLuz')
    _tira(m, [ox(.42*math.sin(t), .42*math.cos(t), 0) for t in (TAU*j/8*3 for j in range(9))], .012, .007, 'FxLuz')
    for i in range(6): _esc(m, f'FxRayo{i}'); m.loft([ovalo(Y*y, X, Z, r, r, n=5, p=2) for y, r in ((0, .030), (.5, .022), (1, .002))], BLANCO, 'FxOro2' if i % 2 else 'FxLuz', jit=0)          # hebras de luz que suben: de alto 1
    # ---- sus títulos: el pergamino que no se termina
    LIN = [('DON RODELA', .15, .100, .150, .013, VN1), ('CABALLERO', .115, .080, .118, .010, TINTA_), ('SIN CABALLO', .115, .080, .112, .010, TINTA_)]
    for i in range(7):
        _esc(m, f'FxTira{i}'); m.caja(V(0, .004, .25), X, Y, Z, (.40, .004, .252), CR0 if i % 2 else mz(CR0, CR1, .35), 'Tela', b=.1, jit=.02); f = lambda x, y: V(-x, .0105, .25 + y)
        if i == 0: [escribe(m, lambda x, y, z0=z0: f(x, -y + z0), t, al, an, pa, r, c) for (t, al, an, pa, r, c), z0 in zip(LIN, (-.135, .035, .165))]
        else: [m.tubo([f(-.33, z), f(-.33 + w, z)], [.0085]*2, TINTA_ if j else VN1, 'Tinta', n=4, jit=0) for j, (z, w) in enumerate(((-.19, .40 + .1*(i % 2)), (-.12, .62 - .08*(i % 3)), (-.05, .56 + .04*(i % 2)), (.02, .64), (.09, .48 + .06*(i % 3)), (.16, .58)))]
    _esc(m, 'FxRodillo'); m.tubo([V(x, 0, 0) for x in (-.44, -.42, .42, .44)], [.060, .078, .078, .060], CR1, 'Tela', n=12); [m.tubo([V(s*.42, 0, 0), V(s*.52, 0, 0)], [.030, .036], VN1, 'Cuero', n=8) for s in (1, -1)]
    _esc(m, 'FxHoja0'); P = np.array([[V(x*.23, .175 - .35*y, .02*math.sin(y*4)) for x in np.linspace(-1, 1, 5)] for y in np.linspace(0, 1, 6)]); pano(m, P, np.tile(Z, (6, 5, 1)), .007, lambda c, n, u, v: CR0, 'Tela', jit=.02); [m.tubo([V(x*.24, y, .012) for x in (-1.08, -1, 1, 1.08)], [.012, .026, .026, .012], CR1, 'Tela', n=8) for y in (.18, -.18)]; [m.tubo([V(-.17, y, .024), V(-.17 + w, y, .024)], [.0065]*2, TINTA_, 'Tinta', n=4, jit=0) for y, w in ((.11, .30), (.065, .34), (.02, .27), (-.025, .33), (-.07, .30), (-.115, .20))]          # lo que sostiene en la mano
    # ---- el guante del reto y su marca
    def guante(mt, c0, c1): bola(m, O_, (.085, .100, .050), c0, mt, n=9, p=2.6, filas=(-.95, -.5, .4, .95), jit=0); [m.tubo([V(x, .075, 0), V(x*1.25, .185, .012), V(x*1.25, .205, .012)], [.030, .028, .014], c0, mt, n=6, jit=0) for x in (-.052, 0, .052)]; m.tubo([V(.07, -.01, .01), V(.130, .055, .02), V(.142, .072, .02)], [.030, .027, .013], c0, mt, n=6, jit=0); m.loft([ovalo(Y*y, X, Z, r, r*.66, n=10, p=2.2) for y, r in ((-.065, .064), (-.155, .100), (-.165, .092))], c1, mt, jit=0)
    _esc(m, 'FxGuante'); guante('Cuero', VN1, VN2); [m.gema(V(x, .080, -.032), V(0, .2, -1), .022, .014, AC1, 'Acero', n=7) for x in (-.05, 0, .05)]; aro(m, V(0, -.150, 0), Y, .098, .010, OR1, 'Oro', n=12, r2=.068); _esc(m, 'FxReto'); guante('FxRojo', BLANCO, BLANCO)
    # ---- la colonia
    for i in range(N_HOR): _hormiga(m, f'FxHor{i}', i)
    # ---- palabras
    _palabra(m, 'FxClanc', '¡CLANC!', None, r=.030, alto=.25, ancho=.155, paso=.195, mata='FxLuz'); _palabra(m, 'FxClang', '¡CLANG!', None, r=.030, alto=.25, ancho=.155, paso=.195, mata='FxLuz'); _palabra(m, 'FxPaf', '¡PAF!', None); _palabra(m, 'FxPum', '¡PUM!', None, r=.030, alto=.28); _palabra(m, 'FxZas', '¡ZAS!', None); _palabra(m, 'FxBonc', '¡BONC!', None); _palabra(m, 'FxFiu', '¡FIUUU!', None, r=.022, alto=.20, ancho=.125, paso=.155, mata='FxTurq'); _palabra(m, 'FxCarga', '¡A LA CARGA!', None, r=.030, alto=.28, mata='FxOro'); _palabra(m, 'FxPerdon', '¡MIL DISCULPAS!', None, r=.018, alto=.16, ancho=.10, paso=.126, mata='FxTurq'); _palabra(m, 'FxHonor', '¡POR MI HONOR!', None, r=.026, alto=.24, ancho=.145, paso=.180, mata='FxOro'); _palabra(m, 'FxNic', '¡ÑIIIC!', None, r=.016, alto=.15, ancho=.10, paso=.120, mata='FxGris')
    # ---- lo que le pasa al rival
    _esc(m, 'FxMareo'); [estrella(m, V(math.sin(a)*.24, .015*math.sin(3*a), math.cos(a)*.24), .062, .020, BLANCO, 'FxOro', eje=V(math.sin(a), 0, math.cos(a))) for a in (TAU*k/4 for k in range(4))]
    _esc(m, 'FxDebil'); m.loft([np.array([V(x, y, z) for x, y in ((-.028, .10), (.028, .10), (.028, 0), (.075, 0), (0, -.10), (-.075, 0), (-.028, 0))][::1]) for z in (-.014, .014)], BLANCO, 'FxGris', jit=0)
    _esc(m, 'FxLento'); [m.tubo([V(x - .05, y + .05, 0), V(x + .02, y, 0), V(x - .05, y - .05, 0)], [.011]*3, BLANCO, 'FxOro2', n=5, jit=0) for x, y in ((.05, 0), (-.03, 0))]; m.tubo([V(-.12, -.10, 0), V(.10, -.10, 0)], [.010]*2, BLANCO, 'FxOro', n=5, jit=0)          # flechas hacia atrás: vas lento
    for i in range(3): _esc(m, f'FxZeta{i}'); [m.tubo([V((a - .5)*.10, (b - .5)*.11, 0) for a, b in L], [.013]*len(L), BLANCO, 'FxTurq', n=5, jit=0) for L in TRAZOS['Z']]
    for i in range(3): _esc(m, f'FxGotita{i}'); m.loft([ovalo(Y*y, X, Z, r, r, n=8, p=2) for y, r in ((-.024, .003), (-.018, .013), (-.004, .019), (.012, .013), (.034, .001))], BLANCO, 'FxAgua', jit=0)
    for i in range(2): _esc(m, f'FxCorazon{i}'); H_ = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]; m.loft([np.array([V(x*.0050*k, y*.0050*k, z) for x, y in H_]) for k, z in ((.55, -.020), (1, -.010), (1, .010), (.55, .020))], BLANCO, 'FxRosa', jit=0)
    _esc(m, 'FxExclama'); m.loft([biselada(Y*y, X, Z, a, a*.62, .4) for y, a in ((-.055, .034), (-.040, .046), (.200, .066), (.228, .052))], BLANCO, 'FxRojo', jit=0); m.loft([biselada(Y*y, X, Z, a, a*.72, .4) for y, a in ((-.165, .030), (-.150, .044), (-.104, .044), (-.090, .030))], BLANCO, 'FxRojo', jit=0)
    _esc(m, 'FxPregunta'); [m.tubo([V((a - .5)*.17, (b - .5)*.30, 0) for a, b in L], [.024]*len(L), BLANCO, 'FxTurq', n=5, jit=0) for L in TRAZOS['?']]
    for i in range(3): _esc(m, f'FxBrillo{i}'); [m.mechon(O_, V(math.cos(a), math.sin(a), 0), L, .030, .016, BLANCO, BLANCO, arriba=Z, mat='FxOro2', perfil=((0, 1), (.2, .8), (1, 0)), jit=0) for a, L in ((TAU*k/8, .30 if k % 2 == 0 else .14) for k in range(8))]
    # ---- cosas de sus gracias: aceitera, trapo, ensalada, hoja y medalla
    _esc(m, 'FxAceitera'); m.loft([ovalo(Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.050, .040), (-.050, .052), (.004, .052), (.030, .030), (.040, .012))], lambda u, k, c, n: cuero(c, n) if c[1] < -.006 else oro(c, n), 'Oro', jit=.02); m.tubo([V(0, .036, 0), V(.0, .062, .040), V(0, .078, .115)], [.012, .009, .0045], OR1, 'Oro', n=7); m.tubo([V(0, .016, -.040), V(0, .020, -.085), V(0, -.034, -.082), V(0, -.036, -.044)], [.0070]*4, OR2, 'Oro', n=5)
    _esc(m, 'FxAceite'); m.loft([ovalo(Y*y, X, Z, r, r, n=8, p=2) for y, r in ((-.028, .004), (-.020, .017), (-.004, .023), (.014, .014), (.040, .001))], OR1, 'Vidrio', jit=0)
    _esc(m, 'FxTrapo'); P = np.array([[V(x*.10*(1 + .1*math.sin(y*5)), -.17*y, .018*math.sin(x*3 + y*4)) for x in np.linspace(-1, 1, 6)] for y in np.linspace(0, 1, 6)]); pano(m, P, np.tile(Z, (6, 6, 1)), .008, lambda c, n, u, v: VN0 if (int(u*5) + int(v*5)) % 2 else CR0, 'Tela', jit=.03)
    _esc(m, 'FxPlato'); m.loft([ovalo(Y*y, X, Z, r, r, n=16, p=2) for y, r in ((-.055, .060), (-.055, .078), (-.020, .150), (.030, .185), (.036, .180), (-.004, .130), (-.018, .04))], lambda u, k, c, n: mz(M2, M0, lim_(.4 + .6*float(n[1]))), 'Barro', jit=.04)
    for i in range(3):
        _esc(m, f'FxLechuga{i}')
        for k in range((7, 5, 3)[i]): a = TAU*(k*.382 + i*.21); o = V(math.sin(a), 0, math.cos(a)); r_ = .035 + .070*((k*3) % 5)/5; m.mechon(o*r_*.4, uni(o*.9 + Y*.75), .105, .052, .012, HO2, HO0 if k % 2 else HO1, arriba=Y, dobla=o*.4 - Y*.35, mat='Pelo', perfil=((0, .5), (.45, 1), (.8, .8), (1, .15)), jit=.08)
    bola(m.en('FxLechuga0'), V(.05, .055, .06), .024, rgb('#e8483c'), 'Mascara', n=8); bola(m, V(-.06, .055, -.02), .022, rgb('#e8483c'), 'Mascara', n=8)
    _esc(m, 'FxSal'); m.loft([ovalo(Y*y, X, Z, r, r, n=9, p=2) for y, r in ((-.010, .085), (.012, .074), (.045, .040), (.066, .008))], SAL, 'Mascara', jit=.05)          # el montoncito de sal en el gorro
    _esc(m, 'FxHoja'); m.mechon(V(0, 0, -.07), Z, .17, .050, .008, HO2, HO1, arriba=Y, dobla=Y*.25, mat='Pelo', perfil=((0, .1), (.3, .85), (.6, 1), (1, 0))); m.tubo([V(0, 0, -.07), V(0, .006, -.105)], [.004, .003], M1, 'Barro', n=4)
    _esc(m, 'FxMedalla'); m.loft([np.array([V(x, y, z) for x, y in ((-.026, .060), (.026, .060), (.016, 0), (-.016, 0))]) for z in (-.004, .004)], TU1, 'Tela', jit=0); disco(m, V(0, -.022, .004), Z, .030, .007, OR1, 'Oro', n=12, col_canto=OR2); m.gema(V(0, -.022, .012), Z, .012, .006, VN1, 'Mascara', n=6)

# ------------------------------------------------------------------------------ cómo se muestran los que son solo suyos
def terrones(t, t0, c, n0, n, f=1.0, dire=None, abre=1.0, tam=1.0, piso=.03, sem=0):
    """Pedazos de losa que saltan, caen, rebotan apenas y se achican."""
    out = {}; T_ = t - t0
    if not 0 <= T_ <= 1.15: return out
    for i in range(n):
        a = TAU*((i + .37*sem)*.618 % 1); q = ((i*37 + sem*11) % 10)/10; d = V(math.sin(a), 0, math.cos(a)); v = (d*(1.0 + 1.6*q)*abre + Y*(2.1 + 2.3*((i*53) % 10)/10))*f if dire is None else (np.asarray(dire, float)*(.7 + .6*q) + d*.8*abre + Y*(.6 + 1.4*((i*53) % 10)/10))*f
        x, R = vuela(t, t0, np.asarray(c, float), v, piso=piso, rebota=.24, roce=.35, giro_=(300, 160*q, 90)); e = tam*(.75 + .6*q)*min(1, T_/.05)*(1 - suave((T_ - .72)/.40))
        if e > .02: out[f'FxBarro{(n0 + i) % N_TERRON}'] = dict(p=x, g=R, s=e)
    return out
def grieta(i, t, t0, t1, x, z, r=1.0, muere=.6):
    if not t0 <= t <= t1: return {}
    a = (1 - (1 - min(1, (t - t0)/.10))**2)*(1 - suave((t - t1 + muere)/muere)); return {f'FxGrieta{i}': dict(p=(x, -.02*(1 - a), z), g=(0, 40*i, 0), s=(r*(.55 + .45*a), max(.02, a*r), r*(.55 + .45*a)))} if a > .03 else {}
def hoyo(i, t, t0, t1, x, z, r=.60):
    if not t0 <= t <= t1: return {}
    a = FORMA['r'](min(1, (t - t0)/.20))*(1 - suave((t - t1 + .30)/.30)); return {f'FxHoyo{i}': dict(p=(x, 0, z), g=(0, 50*i, 0), s=(r*a, max(.02, r*a), r*a))} if a > .02 else {}
def monton(i, t, t0, t1, x, z, r=.32):
    """Una losa que se levanta y se vuelve a asentar: por donde va pasando debajo."""
    if not t0 <= t <= t1: return {}
    u = (t - t0)/(t1 - t0); a = FORMA['r'](min(1, u*4))*(1 - suave((u - .5)/.5)); return {f'FxMonton{i}': dict(p=(x, -.03*(1 - a), z), g=(0, 77*i, 0), s=(r*max(.02, a), r*max(.02, a), r*max(.02, a)))} if a > .03 else {}
def aparece(n, t, t0, t1, p, g=(0, 0, 0), s=1.0, entra=.12, sale=.16):
    """Una cosa que aparece y se va achicándose."""
    if not t0 <= t <= t1: return {}
    e = min(1.0, max(.0, FORMA['r'](min(1, (t - t0)/entra))))*(1 - suave((t - t1 + sale)/sale)); return {n: dict(p=p, g=g, s=max(.002, e*s) if np.ndim(s) == 0 else tuple(max(.002, e*q) for q in s))}
def salto_(a, b, u, alto): """De a hasta b por el aire."""; a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def fila(t, L, tam=.17, alto=.035, ritmo=9.0, pega=True):
    """Hormigas caminando: L = {número: (punto, rumbo en grados[, giro])}. Van a pasitos."""
    out = {}
    for i, q in L.items(): p, g = np.asarray(q[0], float), q[1]; w = ritmo*t + i*1.7; k = q[2] if len(q) > 2 else 1.0; out[f'FxHor{i % N_HOR}'] = dict(p=p + Y*alto*abs(math.sin(w))*.5, g=(0, g + 9*math.sin(w), 6*math.sin(w)) if not isinstance(g, np.ndarray) else g, s=tam*k)
    return out

# ------------------------------------------------------------------------------ el caballo de la colonia: 72 hormigas en su puesto
def _tubo(a, b, n, r, v, fase=0.0, k=2.399): """n puestos alrededor de un hueso que va de a hasta b."""; return [((i + .5)/n, fase + k*i, r) for i in range(n)], a, b, v
KCAB = 1.20                                                     # el caballo es algo más grande que uno de verdad: así se ve la cabeza por delante del jinete
def caballo(f=0.0, corre=1.0, cabecea=0.0):
    """Puestos de las 72 hormigas de un caballo de 1,55 de alto al lomo, parado en el origen y mirando a +z. f = fase del galope (vueltas). Devuelve [(punto, giro)]."""
    w = TAU*f; s, c = math.sin(w)*corre, math.cos(w)*corre; y0 = 1.10 + .10*s; pa = math.radians(7*c); Rb = rx(pa); B_ = lambda x, y, z: V(0, y0, 0) + Rb @ V(x, y, z); L = []
    def hueso(a, b, n, r, fase=0.0, r2=None, cierra=False):
        a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); S_, N_ = marco(d, Y if abs(d[1]) < .9 else -Z)
        for i in range(n): u = (i + .5)/n; an = fase + 2.399*i; o = S_*math.cos(an) + N_*math.sin(an); q = r + ((r2 if r2 is not None else r) - r)*u; y = uni(o); z = d; L.append((a*(1 - u) + b*u + o*q, np.column_stack([np.cross(y, z), y, z])))
    hueso(B_(0, 0, -.62), B_(0, .02, .58), 22, .25)                                                 # el tronco
    cu, ca = B_(0, .14, .56), B_(0, .74 - .07*c + .10*cabecea, .98 + .05*s); hueso(cu, ca, 8, .15, .4, .11)          # el cuello
    ho = ca + rx(pa + math.radians(38 + 10*s)) @ V(0, .02, .46); hueso(ca, ho, 6, .115, 1.0, .085)                    # la cabeza
    for x in (.09, -.09): L.append((ca + V(x, .15, -.02), rx(-1.2)))                                 # las orejas
    for i in range(4): u = (i + .5)/4; p = cu*(1 - u) + ca*u + V(0, .06, -.17); L.append((p, rx(math.radians(-60 - 14*s))))          # la crin
    for i in range(6): u = (i + .5)/6; a = math.radians(38 + 62*u + 16*s); p = B_(0, .10, -.66) + V(0, .10*math.sin(2.6*u) - .34*u*u*(1 - .5*corre), -.72*u); L.append((p, rx(-a) @ ry(math.pi)))          # la cola
    for x, z, fa, at in ((.17, .46, .0, 0), (-.17, .46, .12, 0), (.18, -.50, .52, 1), (-.18, -.50, .64, 1)):          # las patas: galopan de a pares
        q = TAU*(f + fa); a1 = (42*math.sin(q) + (8 if at else 4))*corre; a2 = max(0.0, 62*math.sin(q + 1.35))*corre*(1 if at else 1); H = B_(x, -.12, z); K_ = H + rx(math.radians(-a1)) @ V(0, -.46, 0); P = K_ + rx(math.radians(-a1 + (a2 if not at else a2))) @ V(0, -.47, 0); hueso(H, K_, 3, .085, x*9 + z); hueso(K_, P, 3, .060, x*5 + z)
    return [(p*KCAB, g) for p, g in L[:N_HOR]]
LOMO = V(0, 1.36*KCAB, -.10)                                         # donde se sienta el jinete
