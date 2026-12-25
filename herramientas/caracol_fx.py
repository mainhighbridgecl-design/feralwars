"""Efectos del Caracol ermitaño: piezas escondidas en el modelo (escala 0,002) y las funciones que las muestran.

Tres familias de color, para que se lean solas: café = barro (golpea y ensucia), oro = campana (sonido), verde agua = fuego fatuo (magia del pantano).
Las marcas rojas del piso avisan dónde va a pegar: el anillo de afuera es el tamaño y el de adentro crece hasta tocarlo justo cuando pega.
El humo, el polvo y las chispas son partículas (caracol_video.py); en el juego, CPUParticles3D.
"""
from caracol_formas import *
from actor import lim, sube, pulso, vuela, mat, FORMA

O_ = V(0, 0, 0)
LADO_B = rgb('#7a5230'); LADO_C = rgb('#4d3220')
def _esc(m, n): m.pieza(n, O_, m.nombre, .002)
def _anillo(m, r0, r1, y, mat_, col=BLANCO, n=48, desde=0.0, hasta=1.0, alto=.004):
    """Corona plana en el piso entre r0 y r1."""
    A = np.linspace(TAU*desde, TAU*hasta, n + 1); q = lambda r, y_, a: V(math.sin(a)*r, y_, math.cos(a)*r)
    for a, b in zip(A, A[1:]): p = np.array([q(r0, y + alto, a), q(r1, y + alto, a), q(r1, y + alto, b), q(r0, y + alto, b)]); n_ = Modelo._normal(p); p, n_ = (p[::-1], -n_) if n_[1] < 0 else (p, n_); m.cara(p, uni(n_), col, mat_)
def _tira(m, P, w, y, mat_, col=BLANCO):
    """Raya plana por el piso que sigue unos puntos (x, z)."""
    P = [V(x, y, z) for x, z in P]; L = []
    for i, p in enumerate(P): d = uni(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); s = np.cross(Y, d); ww = w(i/(len(P) - 1)) if callable(w) else w; L.append((p + s*ww, p - s*ww))
    for (a, b), (c, d) in zip(L, L[1:]): p = np.array([a, b, d, c]); n = Modelo._normal(p); p, n = (p[::-1], -n) if n[1] < 0 else (p, n); m.cara(p, uni(n), col, mat_)
def _palabra(m, nom, texto, cols, r=.026, alto=.24, ancho=.15, paso=.185, mata='FxOro', borde=None):
    """Onomatopeya con espesor: letra gruesa de color y su borde oscuro por detrás; las letras van bailando."""
    _esc(m, nom); n = len(texto)
    for i, q in enumerate(texto):
        x0 = (i - (n - 1)/2)*paso; g = math.radians((-7, 6, -4, 8, -6, 5)[i % 6]); dy = .018*(1 if i % 2 else -1); c, s = math.cos(g), math.sin(g)
        for L in TRAZOS[q]:
            P = [((a - .5)*ancho*(1 if q not in 'IÍ!¡' else .6), (b - .5)*alto) for a, b in L]; f = lambda z: [V(x0 + x*c - y*s, dy + x*s + y*c, z) for x, y in P]
            m.tubo(f(-.020), [r*1.62]*len(P), borde if borde is not None else TINTA, 'Tinta', n=6, jit=0); m.tubo(f(.014), [r]*len(P), BLANCO, mata, n=6, jit=0)

N_BARRO, N_FAT, N_GOTA, N_POMPA, N_BABA, N_MARCA, N_ANILLO = 18, 4, 9, 7, 9, 9, 6
def piezas(m):
    az = random.Random(3)
    # ---- avisos
    for i in range(N_MARCA): _esc(m, f'FxMarca{i}'); _anillo(m, .93, 1.0, .004, 'FxRojo'); [_anillo(m, .84, .895, .004, 'FxRojo', n=2, desde=(k + .18)/16, hasta=(k + .82)/16) for k in range(16)]; _esc(m, f'FxLleno{i}'); _anillo(m, .90, 1.0, .006, 'FxRojo')
    _esc(m, 'FxFranja'); [_tira(m, [(s*.5, 0), (s*.5, 1)], .030, .008, 'FxRojo') for s in (1, -1)]; [_tira(m, [(-.5, z), (.5, z)], .012, .008, 'FxRojo') for z in (.006, .994)]; [_tira(m, [(-.32, .06 + .14*k), (0, .12 + .14*k), (.32, .06 + .14*k)], .026, .008, 'FxRojo') for k in range(6)]
    _esc(m, 'FxCuna'); G = [math.radians(a) for a in np.linspace(-46, 46, 17)]; _tira(m, [(math.sin(a), math.cos(a)) for a in G], .024, .008, 'FxRojo'); _tira(m, [(math.sin(a)*.86, math.cos(a)*.86) for a in G], .009, .008, 'FxRojo'); [_tira(m, [(0, 0), (math.sin(a), math.cos(a))], .016, .008, 'FxRojo') for a in (G[0], G[-1])]; _esc(m, 'FxCunaL'); _tira(m, [(math.sin(a), math.cos(a)) for a in G], .030, .010, 'FxRojo')
    # ---- golpes y ondas
    for i in range(5):
        _esc(m, f'FxEstrella{i}'); g_ = math.pi*(3 - math.sqrt(5))
        for k in range(15): y = 1 - 2*(k + .5)/15; h = math.sqrt(1 - y*y); d = V(h*math.cos(g_*k), y, h*math.sin(g_*k)); m.mechon(d*.02, d, .30*(1.0 if k % 2 else .62), .040, .034, BLANCO, BLANCO, arriba=Y if abs(d[1]) < .9 else X, perfil=((0, .8), (.25, 1), (1, 0)), mat='FxOro2' if k % 2 else 'FxOro', quilla=1, jit=0, jit_p=0)
    for i in range(4):
        _esc(m, f'FxOnda{i}'); n = 40; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .085*(1 + .45*math.sin(a*9) + .25*math.sin(a*17 + 1)); S_.append(np.array([o*.88 + Y*.004, o*.97 + Y*h, o*1.02 + Y*.004]))
        m.loft(S_, BLANCO, 'FxOro', tapas=(False, False), jit=0, jit_p=0)
    for i in range(3):
        _esc(m, f'FxOla{i}'); n = 44; S_ = []
        for k in range(n + 1): a = TAU*k/n; o = V(math.sin(a), 0, math.cos(a)); h = .150*(1 + .40*math.sin(a*7 + i) + .28*math.sin(a*13 + 1)); S_.append(np.array([o*.80 + Y*.002, o*.90 + Y*h*.72, o*(1.0 + .03*math.sin(a*11)) + Y*h, o*1.03 + Y*h*.35, o*1.06 + Y*.002]))
        m.loft(S_, lambda u, k, c, nn: mz(B3, B4, lim_(.75 - .7*float(nn[1]))), 'Barro', tapas=(False, False), jit=.10)
    for i in range(N_ANILLO):          # onda de campana: aro de canto fino, de frente es un círculo y de lado una raya de luz
        _esc(m, f'FxAnillo{i}'); aro(m, O_, Z, 1.0, .022, BLANCO, 'FxOro' if i % 2 else 'FxOro2', n=44, n2=5, jit=0)
    for i in range(5): _esc(m, f'FxCallo{i}'); aro(m, O_, Z, 1.0, .030, BLANCO, 'FxMorado' if i % 2 else 'Fatuo2', n=40, n2=5, jit=0)          # el silencio que viaja
    for i in range(3):          # medialuna de un golpe que barre: en el piso x-z, de -70° a 70°
        _esc(m, f'FxTajo{i}'); S_ = []
        for k in range(23): u = k/22; a = math.radians(-74 + 148*u); o = V(math.sin(a), 0, math.cos(a)); w = .17*math.sin(math.pi*min(1, .04 + .96*u))**.8*(.35 + .65*u); S_.append(np.array([o*(1 - w), o*(1 - w*.45) + Y*.010*w*8, o, o*(1 - w*.45) - Y*.010*w*8]))
        m.loft(S_, BLANCO, ('FxOro', 'Fatuo', 'FxOro2')[i], jit=0, jit_p=0)
    # ---- barro
    for i in range(N_BARRO): _esc(m, f'FxBarro{i}'); r = .040 + .022*((i*7) % 5)/4; bola(m, O_, (r, r*1.25, r*.95), lambda u, k, q, nn: mz(LADO_C, B3, lim_(.35 + .6*float(nn[1]))), 'Barro', n=8, eje=uni(V(az.uniform(-.6, .6), 1, az.uniform(-.6, .6))), filas=(-.92, -.5, .1, .62, .94), jit=.08)
    for i in range(3):
        _esc(m, f'FxCorona{i}')
        for k in range(17): a = TAU*(k + az.uniform(-.2, .2))/17; o = V(math.sin(a), 0, math.cos(a)); L = az.uniform(.45, 1.0); m.mechon(o*.46 - Y*.02, uni(Y + o*.55), L, .115, .070, LADO_C, B3, arriba=o, dobla=o*.55 - Y*.18, perfil=((0, 1), (.4, .72), (.74, .40), (.88, .46), (1, .08)), mat='Barro'); (bola(m, o*(.46 + .75*L) + Y*L*1.02, .055, B3, 'Barro', n=7) if k % 3 == 0 else None)
    for i in range(6):
        _esc(m, f'FxCharco{i}'); n = 26; R_ = [1 + .16*math.sin(3*a + i) + .10*math.sin(7*a + 2*i) for a in (TAU*k/n for k in range(n))]; q = lambda f, y: np.array([V(math.sin(TAU*k/n)*R_[k]*f, y, math.cos(TAU*k/n)*R_[k]*f) for k in range(n)]); m.loft([q(1.0, .003), q(.95, .016), q(.80, .020), q(.35, .017), q(.02, .017)], lambda u, k, c, nn: mz(B4, B3, .25 + .5*ruido(c, 4.5, i)), 'Barro', tapas=(False, False), jit=.05)
        for k in range(5): a = az.uniform(0, TAU); r_ = az.uniform(.2, .7); _tira(m, [(math.sin(a + t)*r_, math.cos(a + t)*r_) for t in np.linspace(0, .5, 5)], lambda u: .020*math.sin(math.pi*u) + .002, .0235, 'Piel', S1)
    # ---- baba: nueve gajos de un anillo de radio 1 que calzan entre sí, y el charquito que escupe
    onda_ = lambda a, q: .030*math.sin(a*9 + q) + .018*math.sin(a*23 + 2*q)
    for i in range(N_BABA):
        _esc(m, f'FxBaba{i}'); n = 15; A = np.linspace(-.375, .375, n); g0 = TAU*i/N_BABA; S_ = []
        for a in A: o = V(math.sin(a), 0, math.cos(a)); w0, w1 = .80 + onda_(a + g0, 0), 1.20 + onda_(a + g0, 2); S_.append(np.array([o*w0 + Y*.002, o*(w0 + .035) + Y*.017, o*(w0 + .13) + Y*.021, o + Y*.016, o*(w1 - .13) + Y*.021, o*(w1 - .035) + Y*.017, o*w1 + Y*.002]))
        malla(m, np.array(S_), lambda c, nn, u, v: mz(mz(L2, L1, lim_(.3 + 1.1*ruido(c + Y*i, 5.5, i))), S0, lim_((abs(v - .5) - .34)*7)*.85), 'Baba', ref=lambda c: Y, jit=.03)
        for k in range(4): a, r, L = az.uniform(-.30, .22), az.uniform(.86, 1.14), az.uniform(.07, .16); _tira(m, [(math.sin(a + L*t)*r, math.cos(a + L*t)*r) for t in np.linspace(0, 1, 6)], lambda u: .013*math.sin(math.pi*u) + .001, .0255, 'Brillo')
        for k in range(3): a, r, q = az.uniform(-.32, .32), az.uniform(.88, 1.12), az.uniform(.018, .034); m.loft([ovalo(V(math.sin(a)*r, .015 + h, math.cos(a)*r), X, Z, q*w, q*w, n=8, p=2) for h, w in ((0, 1.0), (q*.45, .80), (q*.62, .30))], S0, 'Baba', jit=0)
    _esc(m, 'FxMoco'); n = 24; R_ = [1 + .14*math.sin(3*a) + .08*math.sin(8*a + 1) for a in (TAU*k/n for k in range(n))]; q = lambda f, y: np.array([V(math.sin(TAU*k/n)*R_[k]*f, y, math.cos(TAU*k/n)*R_[k]*f) for k in range(n)]); m.loft([q(1.0, .002), q(.93, .018), q(.72, .022), q(.30, .018), q(.02, .018)], lambda u, k, c, nn: mz(S0, mz(L1, L2, ruido(c, 5, 2)), lim_(u*4)), 'Baba', tapas=(False, False), jit=.03); [_tira(m, [(x + .02*t, z + .22*t) for t in np.linspace(0, 1, 5)], lambda u: .026*math.sin(math.pi*u) + .001, .025, 'Brillo') for x, z in ((-.35, -.2), (.25, .15), (.05, -.45))]
    # ---- fuegos fatuos: el que duerme en el farol, despierto y en patota
    for i in range(N_FAT):
        _esc(m, f'FxFat{i}'); fl = lambda r, H_, o=0.0: [ovalo(V(.02*math.sin(y*25 + i)*(y > .06), y*H_/.20 - .05, o - .030*(y/.20)**2*3), X, Z, r*w, r*w, n=10, p=2) for y, w in ((-.010, .40), (.022, .92), (.056, 1.0), (.100, .72), (.145, .38), (.180, .15), (.200, .02))]
        m.loft(fl(.082, .23), BLANCO, 'Fatuo', jit=0); m.loft(fl(.056, .15, .034), BLANCO, 'Fatuo2', jit=0)
        for s in (1, -1): m.gema(V(s*.027, .010, .089), uni(V(s*.2, 0, 1)), .0135, .003, TINTA, 'Tinta', n=9, aplana=1.35); m.tubo([V(s*.044, .044, .084), V(s*.012, .030, .092)], [.0050, .0045], TINTA, 'Tinta', n=4, jit=0)
        m.gema(V(0, -.018, .090), Z, .0110, .003, TINTA, 'Tinta', n=8)
    # ---- burbujas del pantano y gotas
    for i in range(N_POMPA): _esc(m, f'FxPompa{i}'); bola(m, O_, 1.0, BLANCO, 'FxVerde', n=16, filas=(-.985, -.84, -.55, -.18, .18, .55, .84, .985), jit=0); [m.gema(uni(V(x, y, z))*1.0, uni(V(x, y, z)), r, .02, BLANCO, 'Brillo', n=9) for x, y, z, r in ((-.45, .62, .62, .20), (-.20, .78, .55, .08), (.5, .3, -.8, .13))]
    for i in range(N_GOTA): _esc(m, f'FxGota{i}'); m.loft([ovalo(Y*y, X, Z, r, r, n=11, p=2) for y, r in ((-.112, .012), (-.100, .056), (-.062, .094), (-.012, .100), (.042, .078), (.098, .042), (.150, .016), (.185, .002))], BLANCO, 'FxAgua', jit=0); m.gema(V(-.052, .012, .078), uni(V(-.5, .2, 1)), .022, .004, BLANCO, 'Brillo', n=8, aplana=1.6); m.gema(V(-.034, -.040, .086), uni(V(-.4, -.3, 1)), .010, .004, BLANCO, 'Brillo', n=7)
    for i in range(4): _esc(m, f'FxSalta{i}'); [m.mechon(V(math.sin(a), 0, math.cos(a))*.30, uni(Y + V(math.sin(a), 0, math.cos(a))*.75), .62*(1 if k % 2 else .7), .085, .050, BLANCO, BLANCO, arriba=V(math.sin(a), 0, math.cos(a)), dobla=V(math.sin(a), -.2, math.cos(a))*.4, perfil=((0, 1), (.5, .6), (1, 0)), mat='FxAgua', jit=0) for k, a in enumerate(TAU*k/11 for k in range(11))]
    # ---- la gran espiral de barro
    _esc(m, 'FxRemolino'); P = [(math.sin(a)*r, math.cos(a)*r) for a, r in ((TAU*3.0*u, .06 + .94*u) for u in np.linspace(0, 1, 110))]; S_ = []
    for i, (x, z) in enumerate(P):
        u = i/109; d = V(P[min(i + 1, 109)][0] - P[max(i - 1, 0)][0], 0, P[min(i + 1, 109)][1] - P[max(i - 1, 0)][1]); s = uni(np.cross(Y, d)); w = .034 + .052*u; h = .045 + .030*math.sin(i*1.7)*.4 + .02*u; c = V(x, 0, z); S_.append(np.array([c + s*w + Y*.002, c + s*w*.45 + Y*h, c - s*w*.35 + Y*h*.92, c - s*w + Y*.002]))
    m.loft(S_, lambda u, k, c, nn: mz(B4, B3, lim_(.2 + .8*float(nn[1]))), 'Barro', jit=.10); _esc(m, 'FxTrazo')          # y su aviso: la misma espiral, en rojo fino
    _tira(m, P, .011, .006, 'FxRojo')
    # ---- círculo de meditación
    _esc(m, 'FxMandala'); [_anillo(m, a, b, .006, 'Fatuo') for a, b in ((.965, 1.0), (.90, .915), (.56, .575))]; _tira(m, [(math.sin(TAU*2.2*u)*(.05 + .44*u), math.cos(TAU*2.2*u)*(.05 + .44*u)) for u in np.linspace(0, 1, 60)], lambda u: .010 + .016*u, .007, 'Fatuo2')
    for k in range(8): a = TAU*k/8; c = V(math.sin(a), 0, math.cos(a))*.735; e, f = V(math.cos(a), 0, -math.sin(a)), V(math.sin(a), 0, math.cos(a)); _tira(m, [tuple((c + (e*math.cos(t) + f*math.sin(t))*(.018 + .075*t/8.2))[[0, 2]]) for t in np.linspace(0, 8.2, 22)], .010, .007, 'Fatuo2'); _tira(m, [tuple((c + f*z)[[0, 2]]) for z in (-.15, -.10)], .014, .007, 'Fatuo'); _tira(m, [tuple((c + f*z)[[0, 2]]) for z in (.10, .15)], .014, .007, 'Fatuo')
    for i in range(6): _esc(m, f'FxMas{i}'); [m.caja(O_, X, Y, Z, h, BLANCO, 'FxVerde', b=.25, jit=0) for h in ((.052, .017, .017), (.017, .052, .017))]
    # ---- lo que le pasa al rival
    _esc(m, 'FxMareo'); [estrella(m, V(math.sin(a)*.24, .015*math.sin(3*a), math.cos(a)*.24), .062, .020, BLANCO, 'FxOro', eje=V(math.sin(a), 0, math.cos(a))) for a in (TAU*k/4 for k in range(4))]
    _esc(m, 'FxMira'); aro(m, O_, Z, .12, .013, BLANCO, 'FxRojo', n=20, n2=5, jit=0); [m.caja(V(math.cos(a), math.sin(a), 0)*.125, V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0), Z, (.042, .010, .010), BLANCO, 'FxRojo', jit=0) for a in (0, TAU/4, TAU/2, TAU*.75)]; m.gema(O_, Z, .022, .012, BLANCO, 'FxRojo', n=8)
    for i in range(3): _esc(m, f'FxCiego{i}'); [m.tubo([V((a - .5)*.11, (b - .5)*.19, 0) for a, b in L], [.017]*len(L), BLANCO, 'FxMorado', n=5, jit=0) for L in TRAZOS['?']]
    _esc(m, 'FxDebil'); m.loft([np.array([V(x, y, z) for x, y in ((-.028, .10), (.028, .10), (.028, 0), (.075, 0), (0, -.10), (-.075, 0), (-.028, 0))][::1]) for z in (-.014, .014)], BLANCO, 'FxGris', jit=0)
    _esc(m, 'FxLento'); m.tubo(espiral(V(-.012, .010, 0), X, Y, .004, .056, 1.7, 26), [.006 + .010*k/25 for k in range(26)], BLANCO, 'FxOro', n=5, jit=0); m.tubo([V(-.090, -.052, 0), V(0, -.056, 0), V(.075, -.050, 0), V(.098, -.012, 0)], [.006, .016, .015, .013], BLANCO, 'FxOro2', n=6, jit=0); [m.tubo([V(.098, -.010, 0), V(.098 + x, .036, 0)], [.005, .006], BLANCO, 'FxOro2', n=4, jit=0) for x in (-.012, .022)]
    # ---- palabras
    _palabra(m, 'FxTolon0', '¡TOLÓN!', None); _palabra(m, 'FxTolon1', '¡TOLÓN!', None); _palabra(m, 'FxTolon2', '¡TOLÓN!', None); _palabra(m, 'FxShhh', 'SHHH', None, mata='Fatuo2', borde=T4); _palabra(m, 'FxBlam', '¡BLAM!', None, mata='FxRojo'); _palabra(m, 'FxSilencio', '¡SILENCIO!', None, r=.030, alto=.28, mata='FxRojo'); _palabra(m, 'FxPlof', '¡PLOF!', None, mata='FxOro'); _palabra(m, 'FxTun', '¡TUN!', None, mata='FxOro'); _palabra(m, 'FxPerdon', 'PERDÓN...', None, r=.018, alto=.16, ancho=.10, paso=.128, mata='Fatuo2', borde=T4)
    for i in range(3): _esc(m, f'FxZeta{i}'); [m.tubo([V((a - .5)*.10, (b - .5)*.11, 0) for a, b in L], [.013]*len(L), BLANCO, 'Fatuo2', n=5, jit=0) for L in TRAZOS['Z']]
    for i in range(3): _esc(m, f'FxCorazon{i}'); H_ = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]; m.loft([np.array([V(x*.0050*k, y*.0050*k, z) for x, y in H_]) for k, z in ((.55, -.020), (1, -.010), (1, .010), (.55, .020))], BLANCO, 'FxRosa', jit=0)
    _esc(m, 'FxExclama'); m.loft([biselada(Y*y, X, Z, a, a*.62, .4) for y, a in ((-.055, .034), (-.040, .046), (.200, .066), (.228, .052))], BLANCO, 'FxRojo', jit=0); m.loft([biselada(Y*y, X, Z, a, a*.72, .4) for y, a in ((-.165, .030), (-.150, .044), (-.104, .044), (-.090, .030))], BLANCO, 'FxRojo', jit=0)
    for i in range(2): _esc(m, f'FxGotita{i}'); m.loft([ovalo(Y*y, X, Z, r, r, n=8, p=2) for y, r in ((-.024, .003), (-.018, .013), (-.004, .019), (.012, .013), (.034, .001))], BLANCO, 'FxAgua', jit=0)
    # ---- cosas de sus gracias: la taza y la hoja con que tapa a Ratito
    _esc(m, 'FxTaza'); m.loft([ovalo(Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.034, .020), (-.034, .030), (-.010, .040), (.026, .044), (.034, .045), (.034, .038), (.010, .032))], lambda u, k, c, nn: mz(T2, T1, lim_(.4 + .6*float(nn[1]))) if k % 6 else K0, 'Teja', tapas=(True, True), jit=.03); disco(m, Y*.020, Y, .036, .002, H3, 'Piel', n=12); m.tubo(espiral(V(0, 0, .042), X, Y, .003, .014, 1.5, 14), [.0024]*14, S0, 'Teja', n=4)
    _esc(m, 'FxManta')          # una hoja grande que cae por los lados: tapa entera a Ratito
    G = np.array([[V(math.sin(a)*w*1.02, .150*k*math.cos(a)**1.0 if abs(a) < 1.5 else 0, z) for a in np.linspace(-1.42, 1.42, 11)] for z, w, k in ((-.200, .006, .10), (-.150, .066, .62), (-.090, .100, .90), (-.020, .112, 1.02), (.045, .100, .92), (.090, .070, .62), (.125, .020, .30))]); pano(m, G, normales(G, (0, -.2, -.02)), .0050, lambda c, nn, u, v: H0 if abs(v - .5) < .055 else (mz(H3, H2, lim_(.25 + .7*float(nn[1]))) if int(u*6 + abs(v - .5)*9) % 2 else mz(H2, H1, lim_(.1 + .6*float(nn[1])))), 'Pelo', dorso=H3, jit=.05)
    for i in range(12): _esc(m, f'FxSoga{i}'); m.tubo([V(0, -.5, 0), V(0, .5, 0)], [.0095, .0095], B1 if i % 2 else B3, 'Tela', n=5, jit=.04)          # tramos de largo 1: se estiran a lo largo de y

# ------------------------------------------------------------------------------ cómo se muestran
def _u(t, a, b): return (t - a)/(b - a)
def marca(i, t, t0, t1, x, z, r):
    """Círculo de aviso: aparece en t0, el de adentro crece y lo toca en t1 (cuando pega)."""
    if not t0 <= t < t1 + .05: return {}
    a = sube(t, t0, t0 + .12); return {f'FxMarca{i}': dict(p=(x, .004 + .0012*i, z), g=(0, 24*(t - t0), 0), s=(r*a, 1, r*a)), f'FxLleno{i}': dict(p=(x, .005 + .0012*i, z), s=(r*max(.02, _u(t, t0, t1)), 1, r*max(.02, min(1, _u(t, t0, t1)))))}
def franja(t, t0, t1, x, z, largo, ancho, giro_=0.0):
    if not t0 <= t < t1 + .05: return {}
    a = sube(t, t0, t0 + .22); return {'FxFranja': dict(p=(x, .004, z), g=(0, giro_, 0), s=(ancho*(1 + .05*math.sin(t*24)*(t > t1 - .3)), 1, largo*a))}
def cuna(t, t0, t1, x, z, r, giro_=0.0):
    if not t0 <= t < t1 + .05: return {}
    a = sube(t, t0, t0 + .15); u = min(1, max(.03, _u(t, t0, t1))); return {'FxCuna': dict(p=(x, .004, z), g=(0, giro_, 0), s=(r*a, 1, r*a)), 'FxCunaL': dict(p=(x, .005, z), g=(0, giro_, 0), s=(r*u, 1, r*u))}
def estalla(i, t, t0, p, s=1.0, dura=.22, giro_=0.0):
    u = _u(t, t0, t0 + dura)
    if not 0 <= u <= 1: return {}
    e = (1 - (1 - min(1, u/.30))**3)*(1 - suave((u - .42)/.58)); return {f'FxEstrella{i}': dict(p=p, g=(giro_, 40*u + 30*i, 20*u), s=max(.002, e*s))}
def onda(i, t, t0, x, z, r=1.4, dura=.45, que='FxOnda', y=.0, alto=1.0):
    u = _u(t, t0, t0 + dura)
    if not 0 <= u <= 1: return {}
    q = 1 - (1 - u)**2.2; e = max(.02, r*(.10 + .90*q)); h = alto*math.sin(math.pi*min(1, .22 + .78*u))*(1 - u**4); return {f'{que}{i}': dict(p=(x, y, z), g=(0, 60*u, 0), s=(e, max(.02, h), e))}
def anillo(i, t, t0, p, r=(.1, 1.2), dura=.5, g=(0, 0, 0), grosor=1.0, viaja=(0, 0, 0), que='FxAnillo'):
    """Onda de sonido: aro que se abre (de cara a +z antes de girar) y puede viajar."""
    u = _u(t, t0, t0 + dura)
    if not 0 <= u <= 1: return {}
    q = 1 - (1 - u)**1.8; e = r[0] + (r[1] - r[0])*q; k = grosor*(1 - u)**.8; return {f'{que}{i}': dict(p=np.asarray(p, float) + np.asarray(viaja, float)*u, g=g, s=(e, e, max(.05, k*e*.5 + .25*k)))} if k > .03 else {}
def tajo(i, t, t0, p, r=1.0, dura=.24, g=(0, 0, 0), barre=70):
    """Medialuna del golpe: acompaña el barrido y se afina."""
    u = _u(t, t0, t0 + dura)
    if not 0 <= u <= 1: return {}
    k = math.sin(math.pi*min(1, .25 + .75*u)); return {f'FxTajo{i}': dict(p=p, g=mat(g) @ ry(math.radians(barre*(u - .5))), s=(r*(.86 + .16*u), max(.02, 1.6*k), r*(.86 + .16*u)))}
def terrones(t, t0, c, n0, n, f=1.0, dire=None, abre=1.0, tam=1.0, piso=.03, sem=0):
    """Pedazos de barro que saltan, caen, rebotan apenas y se achican."""
    out = {}; T_ = t - t0
    if not 0 <= T_ <= 1.15: return out
    for i in range(n):
        a = TAU*((i + .37*sem)*.618 % 1); q = ((i*37 + sem*11) % 10)/10; d = V(math.sin(a), 0, math.cos(a)); v = (d*(1.0 + 1.6*q)*abre + Y*(2.1 + 2.3*((i*53) % 10)/10))*f if dire is None else (np.asarray(dire, float)*(.7 + .6*q) + d*.8*abre + Y*(.6 + 1.4*((i*53) % 10)/10))*f
        x, R = vuela(t, t0, np.asarray(c, float), v, piso=piso, rebota=.18, roce=.35, giro_=(300, 160*q, 90)); e = tam*(.75 + .6*q)*min(1, T_/.05)*(1 - suave((T_ - .72)/.40))
        if e > .02: out[f'FxBarro{(n0 + i) % N_BARRO}'] = dict(p=x, g=R, s=e)
    return out
def corona(i, t, t0, x, z, r=.5, alto=1.0, dura=.55, que='FxCorona'):
    u = _u(t, t0, t0 + dura)
    if not 0 <= u <= 1: return {}
    h = math.sin(math.pi*min(1, u**.62)); a = .55 + .60*u; return {f'{que}{i}': dict(p=(x, -.05*u, z), g=(0, 30*i, 0), s=(r*a, max(.02, alto*h), r*a))}
def charco(i, t, t0, t1, x, z, r=.6, nace=.25, muere=.5):
    if not t0 <= t <= t1: return {}
    a = (1 - (1 - min(1, (t - t0)/nace))**2.4)*(1 - suave((t - t1 + muere)/muere)); return {f'FxCharco{i}': dict(p=(x, .001 + .0015*i, z), g=(0, 70*i, 0), s=(r*a, 1, r*a))} if a > .02 else {}
def baba(i, t, t0, t1, x, z, r, ang):
    """Un gajo del anillo de baba: centro (x, z), radio r, a cuántos grados desde +z."""
    if not t0 <= t <= t1: return {}
    a = 1 - (1 - min(1, (t - t0)/.12))**2; fin = 1 - suave((t - t1 + .6)/.6); e = r*(.96 + .04*a); return {f'FxBaba{i}': dict(p=(x, .0005*(i % 2) - .030*(1 - a*fin), z), g=(0, ang, 0), s=(e, 1, e))} if a*fin > .02 else {}
def moco(t, t0, t1, x, z, r=.4):
    if not t0 <= t <= t1: return {}
    a = (1 - (1 - min(1, (t - t0)/.22))**2.4)*(1 - suave((t - t1 + .5)/.5)); return {'FxMoco': dict(p=(x, .002, z), g=(0, 30, 0), s=(r*a, 1, r*a))} if a > .02 else {}
def arco(i, t, K, ancho=1.0, queda=.16, crece=1.0):
    """Medialuna por donde de verdad pasó la punta: K = (centro, eje de giro, radio, ((segundo, grados), ...), dirección del grado 0). La saca caracol_arcos.py del clip horneado."""
    c, n, r, L, d0 = K; r = r*crece; ta, tb = L[0][0], L[-1][0]
    if not ta < t < tb + queda: return {}
    n = uni(np.asarray(n, float)); d0 = uni(np.asarray(d0, float) - n*np.dot(d0, n)); an = float(np.interp(t, [q[0] for q in L], [q[1] for q in L])); pas = an - L[0][1]
    if pas < 40: return {}
    v = eje_giro(n, math.radians(an - 74)) @ d0; k = min(1, (pas - 40)/60)*(1 - suave((t - tb)/queda)); return {f'FxTajo{i}': dict(p=c, g=np.column_stack([np.cross(n, v), n, v]), s=(r, max(.02, 1.8*k*ancho), r))} if k > .02 else {}
def palabra(n, t, t0, t1, p, s=1.0, g=(0, 0, 0), tiembla=0.0, sube_=.08):
    """Sale de golpe, se pasa y vuelve; tiembla mientras dura y se va hacia arriba."""
    if not t0 <= t <= t1: return {}
    u = min(1, (t - t0)/.16); e = s*FORMA['r'](u)*(1 - suave((t - t1 + .16)/.16)); q = np.asarray(p, float) + V(tiembla*math.sin(t*83), sube_*(t - t0)/(t1 - t0) + tiembla*math.sin(t*71 + 1), 0); return {n: dict(p=q, g=mat(g) @ rz(math.radians(3*math.sin(t*9))), s=max(.002, e))}
def soga(a, b, n=12, cae=0.0):
    """Cuerda de a hasta b, en tramos que se estiran."""
    a, b = np.asarray(a, float), np.asarray(b, float); P = [a*(1 - u) + b*u - Y*cae*math.sin(math.pi*u) for u in np.linspace(0, 1, n + 1)]; out = {}
    for i, (p, q) in enumerate(zip(P, P[1:])): d = q - p; L = float(np.linalg.norm(d)); S, N = marco(d, Z if abs(uni(d)[2]) < .9 else X); out[f'FxSoga{i}'] = dict(p=(p + q)/2, g=np.column_stack([S, uni(d), np.cross(S, uni(d))]), s=(1, L*1.06, 1))
    return out
def une(*D):
    o = {}
    for d in D: o.update(d or {})
    return o
