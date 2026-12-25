"""Efectos de la Pulga luchadora: piezas escondidas en el modelo (escala 0,002) y las funciones que las muestran.

Dos familias de color, para que se lean solas: amarillo = golpe de lucha, fucsia = picazón (magia). Rojo en el piso = aviso: el anillo de afuera es el tamaño y el de adentro crece
hasta tocarlo justo cuando pega. El polvo, las chispas y la nube de pica-pica son partículas (pulga_video.py); en el juego, CPUParticles3D.
"""
import random
from pulga_formas import *
from caracol_fx import _esc, _anillo, _tira, _palabra, _u, marca, franja, cuna, estalla, onda, anillo, tajo, arco, palabra, corona, soga, une
from actor import lim, sube, pulso, vuela, mat, FORMA

O_ = V(0, 0, 0); TI0, TI1, TI2 = C_('#a97c50', '#7a5636', '#4b3322')          # tierra del pantano
N_MARCA, N_ANILLO, N_PULGA, N_TERRON, N_BULTO = 6, 6, 12, 14, 6

def _copia(m, nom, P, mat_='FxRosa', cl='FxRosa2'):
    """Una silueta suya, hecha de picazón: para las cuatro esquinas."""
    _esc(m, nom); t = lambda pts, r, mt=mat_, n=7: m.tubo([V(*p) for p in pts], r, BLANCO, mt, n=n, jit=0); h = V(*P['cab']); R = P['R']; q = lambda x, y, z: h + R @ V(x, y, z)
    bola(m, h, (.200, .182, .194), BLANCO, mat_, n=12, eje=R[:, 1], filas=(-.95, -.7, -.3, .2, .6, .9), jit=0)
    for s in (1, -1): bola(m, q(s*.088, .02, .140), (.080, .078, .070), BLANCO, cl, n=9, filas=(-.9, -.4, .3, .85), jit=0); m.gema(q(s*.080, .02, .212), R[:, 2], .034, .006, BLANCO, 'Tinta', n=8); m.tubo([q(s*.12, .13, .02), q(s*.19, .20, .02), q(s*.27, .23, .02)], [.012, .012, .024], BLANCO, mat_, n=5, jit=0)
    for i, (y, z, L) in enumerate(((.17, .06, .13), (.19, -.03, .16), (.16, -.12, .14))): m.mechon(q(0, y - .02, z), R @ uni(V(0, 1, -.35 - .2*i)), L, .036, .028, BLANCO, BLANCO, arriba=R[:, 2], mat=cl, perfil=((0, .8), (.3, 1), (1, 0)))
    a, b = (V(*x) for x in P['tor']); t((a, mz(a, b, .5), b), [.120, .125, .135]); a, b = (V(*x) for x in P['gas']); t((a, mz(a, b, .45), b), [.075, .135, .030])
    for K in P['bra']:
        for s in (1, -1): t([(x*s, y, z) for x, y, z in K], [.046, .040, .044], n=6)
    for s in (1, -1): t([(x*s, y, z) for x, y, z in P['pie']], [.085, .058, .042, .050][:len(P['pie'])], n=7)
    G = np.array([[V(x*w, yz[0] - .035*math.cos(x*9)*(j/3), yz[1]) for x in np.linspace(-1, 1, 9)] for j, (w, yz) in enumerate(P['capa'])]); N = normales(G, tuple(P['capn'])); pano(m, G, N, .012, BLANCO, mat_, borde=BLANCO, jit=0); e_ = G[-1] - N[-1]*.004; m.tubo(list(e_), [.020]*9, BLANCO, cl, n=5, jit=0)

def _pulguita(m, nom, col, k):
    """Una hincha: del porte de un dedo, con la misma máscara que su ídola."""
    _esc(m, nom); c = V(0, .062, 0); bola(m, c, (.034, .036, .046), lambda u, i, q, n: mz(Q2, Q1, lim_(.45 + .6*float(n[1]))), 'Piel', n=7, eje=uni(V(0, -.3, 1)), filas=(-.9, -.4, .3, .85)); h = V(0, .092, .036); bola(m, h, (.030, .028, .029), lambda u, i, q, n: mz(col*.7, col, lim_(.45 + .6*float(n[1]))), 'Mascara', n=8, filas=(-.9, -.4, .3, .85))
    for s in (1, -1): m.gema(h + V(s*.0125, .004, .0235), uni(V(s*.3, .1, 1)), .0125, .004, BLANCO, 'Ojo', n=7); m.gema(h + V(s*.0118, .004, .0275), uni(V(s*.15, .1, 1)), .0062, .002, BLANCO*0, 'Tinta', n=6); m.tubo([V(s*.020, .058, -.004), V(s*.050, .066, .022), V(s*.046, .026, -.020), V(s*.048, .006, .014)], [.012, .010, .006, .007], lambda u, i, q, n: BL0 if u > .66 else Q1, 'Piel', n=5); m.tubo([V(s*.022, .070, .030), V(s*.046, .096 + .02*(k % 2), .040)], [.0075, .0080], Q0, 'Piel', n=5); m.tubo([h + V(s*.015, .022, 0), h + V(s*.026, .042, .002)], [.003, .005], Q1, 'Piel', n=4)

def piezas(m):
    az = random.Random(5)
    # ---- avisos
    for i in range(N_MARCA): _esc(m, f'FxMarca{i}'); _anillo(m, .93, 1.0, .004, 'FxRojo'); [_anillo(m, .84, .895, .004, 'FxRojo', n=2, desde=(k + .18)/16, hasta=(k + .82)/16) for k in range(16)]; _esc(m, f'FxLleno{i}'); _anillo(m, .90, 1.0, .006, 'FxRojo')
    _esc(m, 'FxFranja'); [_tira(m, [(s*.5, 0), (s*.5, 1)], .030, .008, 'FxRojo') for s in (1, -1)]; [_tira(m, [(-.5, z), (.5, z)], .012, .008, 'FxRojo') for z in (.006, .994)]; [_tira(m, [(-.32, .06 + .14*k), (0, .12 + .14*k), (.32, .06 + .14*k)], .026, .008, 'FxRojo') for k in range(6)]
    _esc(m, 'FxCuna'); G = [math.radians(a) for a in np.linspace(-46, 46, 17)]; _tira(m, [(math.sin(a), math.cos(a)) for a in G], .024, .008, 'FxRojo'); _tira(m, [(math.sin(a)*.86, math.cos(a)*.86) for a in G], .009, .008, 'FxRojo'); [_tira(m, [(0, 0), (math.sin(a), math.cos(a))], .016, .008, 'FxRojo') for a in (G[0], G[-1])]; _esc(m, 'FxCunaL'); _tira(m, [(math.sin(a), math.cos(a)) for a in G], .030, .010, 'FxRojo')
    _esc(m, 'FxCruz'); [_tira(m, [(-s, -1), (s, 1)], .055, .008, 'FxRojo') for s in (1, -1)]; [_anillo(m, .20, .24, .009, 'FxRojo')]          # la equis por donde cruzan las cuatro
    for i in range(3): _esc(m, f'FxVa{i}'); _tira(m, [(-.5, -.35), (0, .35), (.5, -.35)], .10, .009, 'FxRojo')          # flechas
    # ---- golpes y ondas: 0 a 4 amarillas, 5 a 9 fucsias
    for i in range(10):
        _esc(m, f'FxEstrella{i}'); g_ = math.pi*(3 - math.sqrt(5)); a, b = ('FxOro', 'FxOro2') if i < 5 else ('FxRosa', 'FxRosa2')
        for k in range(15): y = 1 - 2*(k + .5)/15; h = math.sqrt(1 - y*y); d = V(h*math.cos(g_*k), y, h*math.sin(g_*k)); m.mechon(d*.02, d, .30*(1.0 if k % 2 else .62), .040, .034, BLANCO, BLANCO, arriba=Y if abs(d[1]) < .9 else X, perfil=((0, .8), (.25, 1), (1, 0)), mat=b if k % 2 else a, quilla=1, jit=0, jit_p=0)
    for i in range(4):
        _esc(m, f'FxOnda{i}'); n = 40; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .085*(1 + .45*math.sin(a*9) + .25*math.sin(a*17 + 1)); S_.append(np.array([o*.88 + Y*.004, o*.97 + Y*h, o*1.02 + Y*.004]))
        m.loft(S_, BLANCO, 'FxOro' if i < 2 else 'FxRosa', tapas=(False, False), jit=0, jit_p=0)
    for i in range(3):          # la ola de picazón: cresta de dientes
        _esc(m, f'FxOlaR{i}'); n = 54; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); d = k % 3; h = (.10, .24, .15)[d]*(1 + .25*math.sin(a*5 + i)); S_.append(np.array([o*.945 + Y*.002, o*.970 + Y*h*.6, o*(1.0 + .014*(d == 1)) + Y*h, o*1.012 + Y*h*.30, o*1.022 + Y*.002]))
        m.loft(S_, BLANCO, ('FxRosa', 'FxRosa2', 'FxRosa')[i], tapas=(False, False), jit=0)
    for i in range(3):          # tierra que levanta un porrazo
        _esc(m, f'FxOla{i}'); n = 44; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .150*(1 + .40*math.sin(a*7 + i) + .28*math.sin(a*13 + 1)); S_.append(np.array([o*.80 + Y*.002, o*.90 + Y*h*.72, o*(1.0 + .03*math.sin(a*11)) + Y*h, o*1.03 + Y*h*.35, o*1.06 + Y*.002]))
        m.loft(S_, lambda u, k, c, nn: mz(TI1, TI0, lim_(.75 - .7*float(nn[1]))), 'Barro', tapas=(False, False), jit=.10)
    for i in range(N_ANILLO): _esc(m, f'FxAnillo{i}'); aro(m, O_, Z, 1.0, .024, BLANCO, ('FxOro', 'FxOro2', 'FxOro', 'FxRosa', 'FxRosa2', 'FxRosa')[i], n=44, n2=5, jit=0)
    for i in range(5):          # medialuna de un golpe que barre: en el piso x-z, de -70° a 70°
        _esc(m, f'FxTajo{i}'); S_ = []
        for k in range(23): u = k/22; a = math.radians(-74 + 148*u); o = V(math.sin(a), 0, math.cos(a)); w = .17*math.sin(math.pi*min(1, .04 + .96*u))**.8*(.35 + .65*u); S_.append(np.array([o*(1 - w), o*(1 - w*.45) + Y*.010*w*8, o, o*(1 - w*.45) - Y*.010*w*8]))
        m.loft(S_, BLANCO, ('FxOro', 'FxOro2', 'FxRosa', 'FxAzul', 'FxOro')[i], jit=0, jit_p=0)
    for i in range(N_TERRON): _esc(m, f'FxBarro{i}'); r = .036 + .022*((i*7) % 5)/4; bola(m, O_, (r, r*1.2, r*.9), lambda u, k, q, nn: mz(TI2, TI0, lim_(.35 + .6*float(nn[1]))), 'Barro', n=7, eje=uni(V(az.uniform(-.6, .6), 1, az.uniform(-.6, .6))), filas=(-.9, -.4, .3, .85), jit=.08)
    # ---- grieta: donde se estrella
    for i in range(2):
        _esc(m, f'FxGrieta{i}'); _anillo(m, 0.0, .40, .0025, 'Barro', TI2, n=18)
        for k in range(11):
            a = TAU*(k + az.uniform(-.25, .25))/11; o = V(math.sin(a), 0, math.cos(a)); s = V(o[2], 0, -o[0]); L = az.uniform(.75, 1.15); _tira(m, [tuple((o*.30)[[0, 2]]), tuple((o*.55 + s*az.uniform(-.09, .09))[[0, 2]]), tuple((o*.80 + s*az.uniform(-.10, .10))[[0, 2]]), tuple((o*L + s*az.uniform(-.06, .06))[[0, 2]])], lambda u: .050*(1 - u)**.8 + .002, .0035, 'Barro', TI2)
            r = az.uniform(.10, .17); c = o*az.uniform(.40, .52); m.loft([ovalo(c + o*q*.6 + V(0, h, 0), s, o, r*w, r*w*.7, n=5, fase=.3) for q, h, w in ((0, -.02, 1.1), (.05, .07, .95), (.10, .115, .45))], lambda u, k_, c_, nn: mz(TI1, TI0, lim_(.3 + .8*float(nn[1]))), 'Barro', jit=.09)
    # ---- picazón: bultos, chispa, y la corona con que revientan
    for i in range(N_BULTO):
        _esc(m, f'FxBulto{i}'); m.loft([ovalo((0, y, 0), X, Z, r, r, n=15, p=2) for y, r in ((-.02, 1.16), (.05, 1.12), (.12, .98), (.36, .92), (.58, .72), (.72, .44), (.78, .14))], lambda u, k, c, nn: mz(RR0, FU0, .5) if u < .18 else mz(mz(RR2, RR1, lim_(.25 + .8*float(nn[1]))), RR0, lim_((float(c[1]) - .56)*5)), 'Piel', jit=.03); m.gema(V(-.26, .62, .34), uni(V(-.4, .75, .5)), .16, .03, BLANCO, 'Brillo', n=8, aplana=1.4)
    for i in range(4): _esc(m, f'FxCorona{i}'); [m.mechon(V(math.sin(a), 0, math.cos(a))*.34, uni(Y + V(math.sin(a), 0, math.cos(a))*.75), .75*(1 if k % 2 else .62), .110, .070, BLANCO, BLANCO, arriba=V(math.sin(a), 0, math.cos(a)), dobla=V(math.sin(a), -.2, math.cos(a))*.4, perfil=((0, 1), (.5, .6), (1, 0)), mat='FxRosa' if k % 2 else 'FxRosa2', jit=0) for k, a in enumerate(TAU*k/12 for k in range(12))]
    _esc(m, 'FxPicada'); m.loft([ovalo((0, 0, z), X, Y, r, r, n=9, p=2) for z, r in ((-.30, .004), (-.16, .034), (-.04, .072), (.04, .084), (.10, .060), (.135, .010))], BLANCO, 'FxRosa', jit=0); bola(m, V(0, 0, .035), .052, BLANCO, 'FxRosa2', n=8, filas=(-.9, -.4, .3, .85), jit=0); [m.mechon(V(0, 0, .03), uni(V(math.cos(a), math.sin(a), -.3)), .13, .022, .018, BLANCO, BLANCO, arriba=Z, mat='FxRosa2') for a in (TAU*k/6 for k in range(6))]
    # ---- las copias
    a = math.radians(-8); RA = rx(math.radians(4)); RB = rx(math.radians(20))
    A = dict(cab=(0, .90, .14), R=RA, tor=((0, .42, -.02), (0, .72, .05)), gas=((0, .44, -.08), (0, .38, -.46)), bra=(((.17, .70, .06), (.32, .66, .08), (.36, .86, .20)), ((.15, .58, .06), (.27, .50, .10), (.24, .58, .26))), pie=((.09, .42, 0), (.24, .38, .17), (.22, .13, -.12), (.23, .03, .12)), capa=((.14, (.76, -.06)), (.30, (.62, -.24)), (.42, (.44, -.42)), (.46, (.30, -.52))), capn=(0, .3, 1.2))
    Bb = dict(cab=(0, .07, .50), R=RB, tor=((0, 0, -.06), (0, 0, .30)), gas=((0, .04, -.10), (0, .30, -.34)), bra=(((.17, 0, .28), (.32, .02, .38), (.50, .05, .52)), ((.15, 0, .16), (.30, .01, .16), (.46, .04, .14))), pie=((.09, 0, -.08), (.15, .02, -.34), (.19, .03, -.60), (.20, .01, -.72)), capa=((.14, (.10, .28)), (.30, (.22, .06)), (.42, (.38, -.18)), (.48, (.52, -.34))), capn=(0, -1, 0))
    for i in range(3): _copia(m, f'FxCopiaA{i}', A); _copia(m, f'FxCopiaB{i}', Bb)
    # ---- la hinchada
    for i in range(N_PULGA): _pulguita(m, f'FxPulguita{i}', (AZ2, FU1, AM1, LI2)[i % 4], i)
    # ---- meteoro, estela del trompo y destello del cinturón
    _esc(m, 'FxMeteoro'); [m.loft([ovalo((0, y, 0), X, Z, r*(1 + .10*math.sin(k*2.0)), r, n=14, p=2) for k, (y, r) in enumerate(P_)], BLANCO, mt, (True, False), jit=0) for P_, mt in ((((-.62, .02), (-.56, .26), (-.36, .46), (0, .60), (.50, .56), (1.1, .34)), 'FxRosa'), (((-.52, .02), (-.46, .20), (-.28, .36), (.05, .46), (.8, .30)), 'FxOro'))]; [m.mechon(V(math.sin(b)*.44, .10, math.cos(b)*.44), uni(Y + V(math.sin(b), 0, math.cos(b))*.22), 1.5*(1 if k % 2 else .7), .17, .06, BLANCO, BLANCO, arriba=V(math.sin(b), 0, math.cos(b)), mat='FxOro' if k % 2 else 'FxRosa', perfil=((0, .8), (.3, 1), (1, 0)), jit=0) for k, b in enumerate(TAU*k/10 for k in range(10))]
    _esc(m, 'FxDestello'); [m.mechon(O_, V(math.cos(a), math.sin(a), 0), L, .040, .020, BLANCO, BLANCO, arriba=Z, mat='FxOro2', perfil=((0, 1), (.2, .8), (1, 0)), jit=0) for a, L in ((TAU*k/8, .62 if k % 2 == 0 else .30) for k in range(8))]
    _esc(m, 'FxHaz'); [m.cara(np.array([V(0, 0, .02), V(math.sin(a - w), y, math.cos(a - w)), V(math.sin(a + w), y + .02, math.cos(a + w))]), Y, BLANCO, 'FxOro2' if k % 2 else 'FxOro') for k, (a, w, y) in enumerate(((math.radians(q), math.radians(ww), yy) for q, ww, yy in ((-34, 2.2, .10), (-22, 3.2, -.06), (-9, 2.6, .16), (3, 3.6, .02), (15, 2.4, -.10), (26, 3.0, .12), (36, 2.0, 0))))]
    # ---- lo que le pasa al rival
    _esc(m, 'FxMareo'); [estrella(m, V(math.sin(a)*.24, .015*math.sin(3*a), math.cos(a)*.24), .062, .020, BLANCO, 'FxOro', eje=V(math.sin(a), 0, math.cos(a))) for a in (TAU*k/4 for k in range(4))]
    _esc(m, 'FxHuella'); [m.gema(V(x, y, 0), Z, r, .012, BLANCO, 'FxRosa', n=12, aplana=k) for x, y, r, k in ((0, -.028, .062, .80), (-.078, .040, .026, 1.25), (-.029, .080, .028, 1.3), (.029, .080, .028, 1.3), (.078, .040, .026, 1.25))]          # la marca del cinturón: una huella
    for i in range(3): _esc(m, f'FxCiego{i}'); [m.tubo([V((a - .5)*.11, (b - .5)*.19, 0) for a, b in L], [.017]*len(L), BLANCO, 'FxOro2', n=5, jit=0) for L in TRAZOS['?']]
    _esc(m, 'FxDebil'); m.loft([np.array([V(x, y, z) for x, y in ((-.028, .10), (.028, .10), (.028, 0), (.075, 0), (0, -.10), (-.075, 0), (-.028, 0))][::1]) for z in (-.014, .014)], BLANCO, 'FxGris', jit=0)
    _esc(m, 'FxLento'); [m.tubo([V(x - .05, y + .05, 0), V(x + .02, y, 0), V(x - .05, y - .05, 0)], [.011]*3, BLANCO, 'FxRosa2', n=5, jit=0) for x, y in ((.05, 0), (-.03, 0))]; m.tubo([V(-.12, -.10, 0), V(.10, -.10, 0)], [.010]*2, BLANCO, 'FxRosa', n=5, jit=0)          # flechas hacia atrás: vas lento
    # ---- números y palabras
    for q in '123': _palabra(m, 'FxN' + q, q, None, r=.040, alto=.36, ancho=.24, mata='FxOro')
    _palabra(m, 'FxPaf', '¡PAF!', None); _palabra(m, 'FxPum', '¡PUM!', None, r=.030, alto=.28); _palabra(m, 'FxZas', '¡ZAS!', None); _palabra(m, 'FxPlop', '¡POP!', None, mata='FxRosa'); _palabra(m, 'FxBoing', '¡BOING!', None, r=.022, alto=.20, ancho=.125, paso=.155); _palabra(m, 'FxRelevo', '¡RELEVO!', None, r=.030, alto=.28, mata='FxRosa', borde=AZ4)
    for i in range(3): _esc(m, f'FxRas{i}'); [m.tubo([V(.045*(j % 2) - .02, .06 - .04*j, 0) for j in range(4)], [.010]*4, BLANCO, 'FxRosa2', n=5, jit=0)]          # rayitas de picazón
    for i in range(3): _esc(m, f'FxZeta{i}'); [m.tubo([V((a - .5)*.10, (b - .5)*.11, 0) for a, b in L], [.013]*len(L), BLANCO, 'FxAzul', n=5, jit=0) for L in TRAZOS['Z']]
    for i in range(4): _esc(m, f'FxCorazon{i}'); H_ = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]; m.loft([np.array([V(x*.0050*k, y*.0050*k, z) for x, y in H_]) for k, z in ((.55, -.020), (1, -.010), (1, .010), (.55, .020))], BLANCO, 'FxRosa', jit=0)
    _esc(m, 'FxExclama'); m.loft([biselada(Y*y, X, Z, a, a*.62, .4) for y, a in ((-.055, .034), (-.040, .046), (.200, .066), (.228, .052))], BLANCO, 'FxRojo', jit=0); m.loft([biselada(Y*y, X, Z, a, a*.72, .4) for y, a in ((-.165, .030), (-.150, .044), (-.104, .044), (-.090, .030))], BLANCO, 'FxRojo', jit=0)
    for i in range(3): _esc(m, f'FxGotita{i}'); m.loft([ovalo(Y*y, X, Z, r, r, n=8, p=2) for y, r in ((-.024, .003), (-.018, .013), (-.004, .019), (.012, .013), (.034, .001))], BLANCO, 'FxAgua', jit=0)
    # ---- cosas de sus gracias: la bolsa de papel, la máscara mojada, el peine y la tarjeta
    _esc(m, 'FxBolsa'); PA0, PA1, PA2 = C_('#e9cfa2', '#cba873', '#9c7848'); w = lambda y, a, b, z=.02, g=0.0: biselada(V(0, y, z), rz(g) @ X, Z, a, b, .16); m.loft([w(-.235, .262, .238), w(-.20, .256, .232), w(-.05, .250, .236), (w(.12, .256, .232)), w(.255, .250, .222), w(.275, .235, .205), w(.262, .13, .12), w(.268, .02, .02)], lambda u, k, c, nn: PA2 if c[1] < -.215 else mz(PA1, PA0, lim_(.45 + .5*float(nn[1]) + .5*float(nn[2]))), 'Tela', (False, True), jit=.05)
    for s in (1, -1): m.gema(V(s*.098, .040, .262), uni(V(s*.05, 0, 1)), .062, .004, BLANCO, 'Ojo', n=14, aplana=1.12); m.tubo([V(s*.098 + .064*math.cos(a), .040 + .072*math.sin(a), .262) for a in (TAU*k/13 for k in range(14))], [.007]*14, PA2, 'Tela', n=5)          # hoyos para los ojos: hechos a mano
    m.tubo([V(x, -.105 - .035*math.cos(x*14), .262) for x in np.linspace(-.075, .075, 7)], [.007]*7, OSC, 'Tinta', n=5, jit=0); m.caja(V(.150, .165, .258), X, Y, Z, (.030, .030, .003), AM1, 'Tela', b=.3); m.caja(V(-.02, -.17, .246), uni(X + Y*.2), Y, Z, (.05, .012, .003), BL1, 'Tela', b=.3)
    _esc(m, 'FxOjoB'); [m.gema(V(s*.098, .040, .270), Z, .027, .004, BLANCO, 'Tinta', n=11) for s in (1, -1)]; _esc(m, 'FxCierraB'); [m.tubo([V(s*.098 + x, .040 - .016*math.cos(x*26), .274) for x in np.linspace(-.05, .05, 7)], [.002] + [.009]*5 + [.002], OSC, 'Tinta', n=5, jit=0) for s in (1, -1)]
    _esc(m, 'FxMascara'); f = lambda x, y, h: V(x, y - .05*abs(x)*6*abs(x), .018 + h - x*x*1.2); calco(m, f, [(.120*math.sin(a)*(1 + .10*math.cos(a)), .155*math.cos(a)) for a in (TAU*k/22 for k in range(22))], lambda c, n: mz(AZ2, AZ1, .5), 'Tela', h=.010, hundido=.010, borde=AZ3, centro=(0, 0), pasos=(1.0, .6, .15)); [calco(m, f, polar([(q, .050*(1.35 if q in (45, 80) else 1)) for q in range(0, 360, 24)], s*.055, .030, s), AM1, 'Tela', h=.015, hundido=-.004, borde=AM2, centro=(s*.055, .030)) for s in (1, -1)]; [calco(m, f, polar([(q, .030) for q in range(0, 360, 36)], s*.055, .030), OSC, 'Tela', h=.018, hundido=-.008, centro=(s*.055, .030)) for s in (1, -1)]; calco(m, f, polar([(q, .040) for q in range(0, 360, 30)], 0, -.070), BL0, 'Tela', h=.014, hundido=-.004, centro=(0, -.070)); calco(m, f, polar([(q, .028) for q in range(0, 360, 36)], 0, -.070), OSC, 'Tela', h=.017, hundido=-.008, centro=(0, -.070))
    _esc(m, 'FxPeine'); m.caja(V(0, .055, 0), X, Y, Z, (.075, .016, .010), LI2, 'Mascara', b=.4); [m.caja(V(-.066 + .012*k, .015, 0), X, Y, Z, (.0030, .030, .006), LI1, 'Mascara', b=.2) for k in range(12)]
    _esc(m, 'FxTarjeta'); m.caja(O_, X, Y, Z, (.095, .070, .005), BL0, 'Tela', b=.2); m.caja(V(0, 0, .0045), X, Y, Z, (.088, .063, .002), BL1, 'Tela', b=.2); _esc(m, 'FxFirma'); [m.tubo([V(x, y, .011) for x, y in L], [.0055]*len(L), FU1, 'Mascara', n=5, jit=0) for L in (((-.045, -.038), (.010, .036)), ((.010, -.038), (-.045, .036)), ((.020, -.030), (.040, .010), (.052, -.030), (.066, .010)))]; m.gema(V(.050, .030, .009), Z, .018, .005, RR2, 'Mascara', n=9)
    _esc(m, 'FxLapiz'); m.tubo([V(0, -.080, 0), V(0, -.058, 0), V(0, .060, 0), V(0, .078, 0)], [.0015, .0085, .0085, .0085], lambda u, k, c, n: OSC if u < .1 else (Q0 if u < .34 else (AM1 if u < .8 else FU1)), 'Tela', n=6)

# ------------------------------------------------------------------------------ cómo se muestran los que son solo suyos
def terrones(t, t0, c, n0, n, f=1.0, dire=None, abre=1.0, tam=1.0, piso=.03, sem=0):
    """Pedazos de tierra que saltan, caen, rebotan apenas y se achican."""
    out = {}; T_ = t - t0
    if not 0 <= T_ <= 1.15: return out
    for i in range(n):
        a = TAU*((i + .37*sem)*.618 % 1); q = ((i*37 + sem*11) % 10)/10; d = V(math.sin(a), 0, math.cos(a)); v = (d*(1.0 + 1.6*q)*abre + Y*(2.1 + 2.3*((i*53) % 10)/10))*f if dire is None else (np.asarray(dire, float)*(.7 + .6*q) + d*.8*abre + Y*(.6 + 1.4*((i*53) % 10)/10))*f
        x, R = vuela(t, t0, np.asarray(c, float), v, piso=piso, rebota=.18, roce=.35, giro_=(300, 160*q, 90)); e = tam*(.75 + .6*q)*min(1, T_/.05)*(1 - suave((T_ - .72)/.40))
        if e > .02: out[f'FxBarro{(n0 + i) % N_TERRON}'] = dict(p=x, g=R, s=e)
    return out
def grieta(i, t, t0, t1, x, z, r=1.0, muere=.6):
    if not t0 <= t <= t1: return {}
    a = (1 - (1 - min(1, (t - t0)/.10))**2)*(1 - suave((t - t1 + muere)/muere)); return {f'FxGrieta{i}': dict(p=(x, -.02*(1 - a), z), g=(0, 40*i, 0), s=(r*(.55 + .45*a), max(.02, a*r), r*(.55 + .45*a)))} if a > .03 else {}
def bulto(i, t, t0, h, x, z, r, y=0.0, late=2.0):
    """Una roncha que se hincha en el piso y late cada vez más rápido hasta reventar."""
    if not t0 <= t < h: return {}
    u = (t - t0)/(h - t0); e = r*(.10 + .90*FORMA['r'](min(1, u*2.2)))*(1 + (.05 + .10*u)*math.sin(TAU*late*(t - t0)*(1 + 1.6*u))); return {f'FxBulto{i}': dict(p=(x, y, z), g=(0, 37*i, 0), s=(e, e*(.55 + .55*u), e))}
def cruz(t, t0, t1, x, z, r):
    if not t0 <= t < t1 + .05: return {}
    a = sube(t, t0, t0 + .18); return {'FxCruz': dict(p=(x, .004, z), s=(r*a, 1, r*a))}
def salto_(a, b, u, alto): """De a hasta b por el aire."""; a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
