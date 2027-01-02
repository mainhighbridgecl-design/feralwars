"""Las piezas sueltas de las habilidades del Labrador: arte3d/vivos/perro_labrador/efectos_luna.glb (las usan juego3d/habilidades/recetas_labrador_luna.gd y recetas_labrador_luna_clases.gd).

    python3 herramientas/labrador_luna_efectos.py [salida.glb]

Todo sale de su hambre: la luna que mordió, el plato que se traga todo, la olla de la abuela, los cachorros a los que les comparte, lo que tiene enterrado en el patio y las galletas que
dispara. Medidas en bloques; miran hacia +Z. Cada pieza es una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de .55 = brilla).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labrador_luna as H, labrador_luna_ropa as RO, labrador_luna_vivo as VI, labrador_luna_adornos as AD, golden_retriever_hembra_efectos as GE
from labrador_luna import *
from maine_coon_efectos import escribir
from prismas import Modelo, marco
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_labrador', 'efectos_luna.glb'); W1 = V(1, 1, 1); TAU = 2*math.pi; sube = RO.sube
def pieza(m, n): m.pieza(n, (0, 0, 0))
def esf(m, c, r, col, mat, n=11, jit=.04): bola(m, V(*c), r, col, mat, n=n, jit=jit)
def aro(r, y, n=20, K=None, a0=0.0): return np.array([V(math.cos(t)*r*(K[i] if K else 1), y, math.sin(t)*r*(K[i] if K else 1)) for i, t in enumerate(a0 + TAU*j/n for j in range(n))])
def tinte(a, b, k=.55): return lambda u, kk, c, n: mz(a, b, sube(n, k))
M0, M1, M2, M3 = c_('#d9a468', '#a9764a', '#74492c', '#432819')                                                       # madera y tierra
P0, P1, P2, P3 = c_('#d6dccf', '#a3ab9f', '#727b74', '#454d4b')                                                       # piedra
B0, B1 = c_('#fff4dc', '#d8bf94')                                                                                    # hueso
A0, A1 = c_('#eaffff', '#8fd6ec')                                                                                    # espuma

# ============================================================================== la luna y la noche
def noche(m):
    pieza(m, 'Luna'); AD.luna_f(m, .5)
    pieza(m, 'LunaR'); AD.luna_f(m, .5, 'Roja', crater='Roja2')                                                       # la del eclipse
    pieza(m, 'LunaN'); AD.luna_f(m, .5, 'Noche', crater='Morado')                                                     # lo que queda cuando se la come
    pieza(m, 'Aro'); AD.aro_l(m, .5)
    for i in range(3): pieza(m, f'Miga{i}'); az = random.Random(12 + i); m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .42, .36, W1, 'Luna', n=5 + i, h2=.28); m.gema(V(.10, .18, .16), uni(V(.3, .6, .6)), .13, .05, W1, 'Luna2', n=6)
    for i in range(2): pieza(m, f'Sombra{i}'); AD.sombrita(m, i, 6.4)
    pieza(m, 'Orbe'); AD.orbe(m, .42)
    pieza(m, 'Pulga'); AD.pulga(m, 5.0, 'Luna')
    pieza(m, 'Ojo'); AD.ojo_f(m, 2.4)
    pieza(m, 'Hueso'); AD.hueso_f(m, 2.5)
    pieza(m, 'Perrito'); AD.perrito(m, 2.6, entero=True)
    pieza(m, 'Sello'); AD.sello(m, 1.0)
    pieza(m, 'Pagina'); AD.pagina(m, 5.2)
    pieza(m, 'Huella')
    for x, z, r, a in ((0, -.030, .052, 1.15), (-.070, .030, .025, 1), (-.026, .070, .028, 1), (.026, .070, .028, 1), (.070, .030, .025, 1)):      # almohadillas gorditas, con su borde y su brillo: de un solo tono, de cerca eran cinco círculos pegados
        c = V(x, 0, z)*4.2; r *= 4.2; m.gema(c, Y, r*1.14, r*.16, W1, 'LunaB', n=9, h2=.02, aplana=a); m.gema(c + V(0, r*.10, 0), Y, r*.94, r*.34, W1, 'LunaM', n=9, h2=.01, aplana=a); m.gema(c + V(-r*.16, r*.34, r*.20), Y, r*.50, r*.22, W1, 'Luna', n=7, h2=.01, aplana=a)
    for n, a, b in (('Nube', '#b9c6cf', '#ffffff'), ('NubeV', '#3f6b2e', '#b9e870'), ('NubeN', '#15122c', '#54487e')):   # bocanadas: nube, caldo y noche
        pieza(m, n); az = random.Random(len(n)); a, b = c_(a, b); f = lambda u, kk, c, nn: mz(a, b, min(1, max(0, .48 + .52*nn[1])))
        for t, r, y, s in [(0, 0, .02, .34)] + [(TAU*j/6 + az.uniform(-.2, .2), az.uniform(.24, .31), az.uniform(-.06, .13), az.uniform(.16, .23)) for j in range(6)]: esf(m, (math.cos(t)*r, y, math.sin(t)*r), s, f, 'Pelo', 9)
    # la pata de sombra que sale de la tierra: se curva hacia +Z y las uñas son de luna
    pieza(m, 'Garra'); q = lambda t: V(0, 1.02*math.sin(t*1.45) - .16, -.24 + .55*t*t); T = np.linspace(0, 1, 9); m.tubo([q(t) for t in T], [float(np.interp(t, (0, .5, .8, 1), (.235, .165, .190, .150))) for t in T], W1, 'Noche', n=11, jit=.02); c = q(1.0); d = uni(q(1.0) - q(.9)); u = uni(np.cross(d, X))
    for j, x in enumerate((-.19, -.066, .066, .19)):
        b = c + X*x + d*(.05 - abs(x)*.25); esf(m, b, .098, W1, 'Noche', 9); e = uni(d*.8 - u*.75 + X*x*.8) if (d*.8 - u*.75)[1] < (d*.8 + u*.75)[1] else uni(d*.8 + u*.75 + X*x*.8); m.tubo([b + e*.06, b + e*.16, b + e*.25 + d*.01], [.046, .032, .002], W1, 'Luna', n=6, jit=0)
    for k in range(5): a = TAU*k/5; m.mechon(V(math.cos(a)*.20, .0, -.22 + math.sin(a)*.20), uni(V(math.cos(a)*.7, 1, math.sin(a)*.7)), .34, .10, .04, W1, W1, arriba=Y, quilla=.6, mat='Morado', jit=0, jit_p=0)
    # su plato, de un bloque de radio: se traga todo. Por dentro no tiene fondo
    pieza(m, 'Plato'); m.loft([aro(r, y, 30) for r, y in ((1.02, -.03), (1.06, .03), (.97, .23), (.93, .27), (.88, .27), (.85, .22), (.80, .035))], lambda u, k, c, n: mz(P3, P1, sube(n, .5)) if n[1] < .55 else P0, 'Metal', (False, False), jit=.02); m.loft([aro(.82, .04, 30), aro(.40, .035, 30), aro(.02, .03, 30)], W1, 'Noche', (False, True), jit=0)
    for k in range(3): a = TAU*k/3 + math.pi/2; e = V(math.cos(a), 0, math.sin(a)); RO.huesito(m, e*1.035 + Y*.125, uni(np.cross(Y, e)), 1.75, 'Pelo', tinte(B1, B0))
    # lo que queda cuando muerde: una hilera de dientes; la de arriba es la misma al revés
    pieza(m, 'Dientes')
    for i in range(9):
        a = math.radians(-66 + 16.5*i); h = (.16, .20, .24, .46, .22, .46, .24, .20, .16)[i]; w = .088 if h > .4 else .075; e = V(math.sin(a)*.46, 0, math.cos(a)*.56 - .28)
        m.loft([np.array([e + V(math.cos(t)*w*k, h*y, math.sin(t)*w*k*.8 - .05*y) for t in (TAU*j/6 for j in range(6))]) for y, k in ((0, 1), (.4, .86), (.78, .46), (1, .04))], lambda u, k, c, n: mz(B1, B0, sube(n, .6)), 'Pelo', (True, True), jit=.03)
    m.tubo([V(math.sin(math.radians(a))*.46, -.03, math.cos(math.radians(a))*.56 - .28) for a in np.linspace(-74, 74, 13)], [.085]*13, tinte(*c_('#6d2440', '#d8728c')), 'Piel', n=7)
    # la campana de la cena
    pieza(m, 'Campana'); O0, O1, O2 = c_('#ffe79a', '#e0a63c', '#8a5620'); m.loft([aro(r, y, 16) for r, y in ((.05, .50), (.14, .48), (.22, .38), (.27, .18), (.33, .02), (.42, -.08), (.44, -.14), (.38, -.13), (.24, .05), (.02, .30))], lambda u, k, c, n: mz(O2, O0, sube(n, .5)), 'Metal', (True, True), jit=.02); esf(m, (0, -.14, 0), .09, O2, 'Metal', 9); m.tubo([V(0, .48, 0), V(-.07, .58, 0), V(0, .68, 0), V(.07, .58, 0), V(0, .48, 0)], [.026]*5, O1, 'Metal', n=6)
def olla(m): pieza(m, 'Olla'); AD.olla_g(m, 3.6, False); pieza(m, 'Gota'); AD.caldo(m, .42); pieza(m, 'Agua'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=8, p=2, fase=.5) for z, r in ((-.50, .01), (-.15, .17), (.12, .25), (.28, .20), (.36, .03))], lambda u, k, c, n: mz(A1, A0, sube(n, .6)), 'Agua', jit=0)

# ============================================================================== lo que tiene enterrado en el patio (Chamán)
def patio(m):
    RO.pal('superior', 'chaman')
    def hongo(n, h, cap, mat, r_):                                                                                   # un hongo: pie gordo, sombrero con lunares
        az = random.Random(r_); ton = tinte(*c_('#b79a78', '#fff0d2')); m.tubo([V(.04*math.sin(t*3)*h, t*h*.66, 0) for t in np.linspace(0, 1, 6)], [h*q for q in (.17, .125, .10, .095, .10, .11)], ton, 'Pelo', n=9); y = h*.60
        m.loft([aro(r*h, y + z*h, 15) for r, z in ((.10, .02), (.36, -.03), (.44, .0), (.43, .07), (.34, .21), (.19, .32), (.02, .37))], cap, 'Pelo' if mat is None else mat, (True, True), jit=.03)
        for i in range(8): a = i*2.4 + az.random(); t = (.34, .22, .12)[i % 3]; q = .29 - t*.62; m.gema(V(math.cos(a)*t*h*1.12, y + h*(q + .06), math.sin(a)*t*h*1.12), uni(V(math.cos(a)*t*2.2, 1, math.sin(a)*t*2.2)), h*(.050 + .03*az.random()), h*.022, W1, 'Luna', n=8)
    for i, (a, b) in enumerate((('#5a2f86', '#b98af0'), ('#1f6f5e', '#6fe0b4'), ('#a4432f', '#ff9a6a'))): pieza(m, f'Hongo{i}'); hongo(i, 1.0, tinte(*c_(a, b)), None, i)
    pieza(m, 'HongoG'); hongo(3, 2.6, tinte(*c_('#4a2a78', '#a678e8')), None, 9); [RO.hongo(m, V(math.cos(a)*.42, 0, math.sin(a)*.42), uni(V(math.cos(a)*.25, 1, math.sin(a)*.25)), 4.2 + k, 'Luna2' if k % 2 else 'Luna') for k, a in enumerate((.4, 1.9, 3.4, 5.1))]
    for i in range(3): pieza(m, f'Raiz{i}'); AD.raiz_f(m, 4.0 + .5*i, (1.0, .86, 1.12)[i], i)
    for i in range(3): pieza(m, f'Terron{i}'); az = random.Random(60 + i); m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .44, .36, mz(M3, M1, .25 + .25*i), 'Pelo', n=6 + i % 2, h2=.28)
    pieza(m, 'Hoja'); RO.hoja(m, V(0, -.5, 0), Y, Z, 1.0, .34, *c_('#3f8a36', '#b2ee78'), dobla=.15)
    pieza(m, 'Galleta'); RO.huesito(m, V(0, 0, 0), X, 3.9, 'Pelo', AD.GA); pieza(m, 'Brotecito'); [RO.hoja(m, V(0, 0, 0), uni(V(z*.8, 1, 0)), Z, .62, .22, *c_('#4b9a3c', '#c2f684'), dobla=.3) for z in (1, -1)]; m.tubo([V(0, -.30, 0), V(0, 0, 0)], [.035, .030], c_('#6bb04a')[0], 'Pelo', n=5)
    # el hueso gigante: lo encontró un verano y todavía no le cuenta a nadie de qué bicho es. Tres bloques de largo, parado
    pieza(m, 'HuesoG'); ho = lambda u, k, c, n: mz(B1, B0, sube(n, .55)) if (k*7 + int(c[1]*9)) % 11 else mz(P2, B1, .5); m.tubo([V(.05*math.sin(t*4), .30 + t*2.35, 0) for t in np.linspace(0, 1, 9)], [.34, .25, .215, .20, .20, .205, .22, .26, .35], ho, 'Pelo', n=12, jit=.03)
    [esf(m, (z*.27, y, 0), (.33, .31, .29), ho, 'Pelo', 12) for y in (.20, 2.78) for z in (1, -1)]; [RO.hongo(m, V(.19, y, .10), uni(V(1, .9, .4)), k, 'Luna') for y, k in ((.95, 2.2), (1.55, 1.6))]; m.tubo([V(math.cos(a)*(.235), .95 + a*.13, math.sin(a)*.235) for a in np.linspace(0, 7.5, 24)], [.030]*24, tinte(*c_('#2f6a38', '#8fd66a')), 'Pelo', n=5)
    # cuatro piedras con las fases de la luna
    for i, ang in enumerate((0, 48, 48, 48)):
        pieza(m, f'Piedra{i}'); az = random.Random(20 + i); K = [1 + az.uniform(-.12, .12) for _ in range(9)]; m.loft([aro(r, y, 9, K, .2*i) for r, y in ((.30, -.10), (.31, .10), (.27, .55), (.22, .86), (.10, 1.0))], lambda u, k, c, n: mz(P3, P0, sube(n, .5, .5, .1)), 'Pelo', (True, True), jit=.05)
        B = [(math.cos(t), math.sin(t)) for t in np.linspace(0, TAU, 25)[:-1]] if i == 0 else mordida_(.50 + .17*i); AD.placa(m, [(x*.155, y*.155) for x, y in B], .03, 'Luna', c=(0, .56, .275)); [m.gema(V(math.cos(a)*.30, .02, math.sin(a)*.30), Y, .09, .05, c_('#5c9c40')[0], 'Pelo', n=6) for a in (.4, 1.5, 2.9, 4.2, 5.3)]
    # el tótem: abajo él de cachorro, con la lengua afuera; arriba la luna dormida, mordida. Dos bloques
    pieza(m, 'Totem'); ma = lambda u, k, c, n: mz(M3, M1, sube(n, .48, .5, .15)) if k % 3 else mz(M2, M0, sube(n, .45)); m.loft([aro(r, y, 13) for r, y in ((.40, -.10), (.36, .06), (.34, .30), (.36, .55), (.37, .80), (.33, 1.00), (.27, 1.08), (.25, 1.16))], ma, 'Cuero', (True, True), jit=.05)
    m.loft([ovalo(V(0, .48, z), X, Y, w, h, n=12, p=2.3, fase=.5) for z, w, h in ((.20, .24, .20), (.42, .21, .16), (.55, .17, .13), (.58, .05, .05))], ma, 'Cuero', jit=.04); m.gema(V(0, .58, .57), Z, .085, .05, c_('#2a1610')[0], 'Cuero', n=9, aplana=1.3); m.loft([np.array([V(x*w, y, z) for x, z in ((-1, .46 + b), (1, .46 + b), (1, .50 + b), (-1, .50 + b))]) for y, w, b in ((.36, .07, .0), (.22, .085, .08), (.12, .05, .08))], tinte(*c_('#a83c54', '#ff90a4')), 'Piel', jit=.02)
    for z in (1, -1):
        m.gema(V(z*.17, .72, .33), uni(V(z*.3, .1, 1)), .075, .04, W1, 'Luna', n=10); m.gema(V(z*.17, .72, .365), uni(V(z*.3, .1, 1)), .034, .02, c_('#1a100c')[0], 'Pelo', n=8)
        m.loft([np.array([V(z*(x + .05*q), y, zz + w*t) for q, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))]) for x, y, zz, w in ((.30, .96, .0, .10), (.46, .90, .02, .17), (.50, .62, .04, .19), (.45, .38, .06, .10), (.42, .30, .07, .02))], ma, 'Cuero', jit=.05)
    AD.placa(m, [(x*.44, y*.44) for x, y in mordida_(.62)], .13, 'Luna', c=(0, 1.56, 0)); [m.tubo([V(z*.15 + .075*math.cos(t), 1.60 - .045*math.sin(t), .145) for t in np.linspace(0, math.pi, 6)], [.016]*6, c_('#3c4a34')[0], 'Pelo', n=4) for z in (1, -1)]; m.tubo([V(.06*math.cos(t), 1.42 - .035*math.sin(t), .145) for t in np.linspace(.2, 2.9, 6)], [.014]*6, c_('#3c4a34')[0], 'Pelo', n=4)
    [RO.hongo(m, V(math.cos(a)*.34, y, math.sin(a)*.34), uni(V(math.cos(a), .9, math.sin(a))), k, 'Luna' if i % 2 else 'Luna2') for i, (a, y, k) in enumerate(((2.6, .20, 2.6), (.5, .86, 2.0), (3.6, .70, 2.2), (4.7, .30, 2.6), (5.6, .95, 1.8)))]
    for k in range(6): a = TAU*k/6 + .3; e = V(math.cos(a), 0, math.sin(a)); m.tubo([e*.26 + Y*.16, e*.46 + Y*.08, e*.68 - Y*.03, e*.86 - Y*.12], [.10, .085, .055, .01], ma, 'Cuero', n=6, jit=.05)
    # el pescado que se comió: lo que vuelve es la raspa, y viene enojada
    pieza(m, 'Raspa'); m.tubo([V(0, .02*math.sin(z*5), z) for z in np.linspace(-.40, .18, 7)], [.022]*7, W1, 'Espiritu', n=6, jit=0); [m.tubo([V(0, 0, z), V(s*w, .03, z - .07), V(s*w*1.25, -.04, z - .15)], [.018, .015, .004], W1, 'Espiritu', n=5, jit=0) for z, w in ((.10, .15), (-.02, .17), (-.14, .14), (-.25, .09)) for s in (1, -1)]; [m.tubo([V(0, 0, z), V(0, s*w, z - .07), V(0, s*w*1.25, z - .15)], [.016, .013, .004], W1, 'Espiritu', n=5, jit=0) for z, w in ((.10, .17), (-.02, .19), (-.14, .15), (-.25, .09)) for s in (1, -1)]
    m.loft([ovalo(V(0, .0, z), X, Y, w, h, n=10, p=2, fase=.5) for z, w, h in ((.12, .07, .10), (.22, .13, .19), (.36, .11, .15), (.48, .05, .06), (.50, .01, .01))], W1, 'Espiritu', jit=0); [m.gema(V(s*.115, .05, .30), X*s, .055, .02, c_('#0d1a14')[0], 'Pelo', n=8) for s in (1, -1)]; [m.caja(V(0, s*.15, -.47), uni(V(0, s, -.8)), X, uni(V(0, .8, s)), (.15, .016, .05), W1, 'Luna2', b=.3, jit=0) for s in (1, -1)]
    # la ola: dos bloques de ancho, rompe hacia +Z
    pieza(m, 'Ola'); xs = np.linspace(-1, 1, 13); PR = ((-.55, .0), (-.38, .34), (-.16, .72), (.10, .96), (.34, .94), (.46, .76), (.36, .74), (.20, .66), (.12, .40), (.20, .0)); al = lambda x: 1 - .42*abs(x)**2.2; G_ = [[V(x, y*al(x) + .03*math.sin(x*9 + j), z*(.75 + .25*al(x)) + .06*math.sin(x*5 + j*.8)) for x in xs] for j, (z, y) in enumerate(PR)]
    for j in range(len(PR) - 1):
        for i in range(12): a, b, c, d = G_[j][i], G_[j][i + 1], G_[j + 1][i + 1], G_[j + 1][i]; no = np.cross(b - a, d - a); m.cara(np.array([a, b, c, d])[::-1], -uni(no), mz(*c_('#1f7fb8', '#8fe0f2'), min(1, max(0, .15 + .9*(j if j < 5 else 9 - j)/5 + .12*((i + j) % 2)))) if j not in (3, 4) else A0 if (i + j) % 2 else A1, 'Pelo')
    for i, x in enumerate(np.linspace(-.92, .92, 12)): esf(m, (x, .93*al(x) - .03, .44*al(x) + .03*math.sin(i*2.1)), .085 + .035*(i % 3)*.6, tinte(A1, V(1, 1, 1)), 'Pelo', 7)
def mordida_(rb): return RO.mordida(48, rb=rb, dientes=4, n=34)

def espiritu(m):
    """El Gran espíritu: su misma cabeza, aullando con los ojos cerrados y sin nada puesto. Va con el material de los seres de luz."""
    from bipedo import eje_giro
    from maine_coon_juego import color_final
    q = H.construir('solo', 0); van = [n for n in q.orden if n.startswith(('Cabeza', 'Hocico', 'Nariz', 'Dientes', 'Colmillo', 'Mandibula', 'Lengua', 'Oreja', 'Ojo', 'Copete', 'Pelusa', 'Nuca', 'Gola', 'Gorja', 'Ceja', 'Cuello', 'Parpado', 'Belfo'))]
    pc, pm = hg(0, 0, 0), hg(0, -.150, .090); pieza(m, 'Espiritu'); P, N, C, J, I = [], [], [], [], []
    bo = {n for n in van if n.startswith(('Mandibula', 'DientesB', 'Lengua')) and n != 'LenguaF'}; R = eje_giro(X, math.radians(27)); van = [n for n in van if not n.startswith('Ojo')]
    for n in van:
        for p, no, c, mt in q.piezas[n]['caras']:
            if mt.startswith('Brillo'): continue
            p = np.asarray(p, float); no = np.asarray(no, float)
            if n in bo: p = pm + (p - pm) @ R.T; no = R @ no
            b = len(P); P += list(p); N += [no]*len(p); C += [(*np.clip(np.asarray(color_final(q, c, mt)[0], float), 0, 1), 1.0)]*len(p); J += [q.orden.index(n)]*len(p); I += [(b, b + a, b + a + 1) for a in range(1, len(p) - 1)]
    P, N, C, J, I = np.array(P, np.float32), np.array(N, np.float32), np.array(C), np.array(J), np.array(I, np.uint32); c8 = np.round(C*255).astype(np.uint8); pe = {i: (2.2 if n.startswith(('Nariz', 'Hocico', 'Mandibula', 'Belfo', 'Parpado')) else 1.5 if n.startswith(('Cabeza', 'Oreja')) else .7) for i, n in enumerate(q.orden)}
    p, no, co, jo, ind = q._aligerar(P, N, c8, J, I, 5000, pe, 46, True, ())
    for t in ind: m.cara((p[t] - pc), no[t[0]], np.clip((co[t[0], :3]/255.0)**2.2*2.4 + .05, 0, 1), 'Pelo')
    for l in 'DI': o = np.concatenate([np.asarray(f[0], float) for f in q.piezas['Ojo' + l]['caras']]); c = o.mean(0) - pc; m.gema(c + Z*.012, uni(V(c[0]*.9, .05, .30)), .074, .030, W1, 'Luna', n=12)      # los ojos, de luna

# ============================================================================== las galletas (Rastreador)
def galletas(m):
    RO.pal('superior', 'rastreador'); O = tinte(*c_('#8a5620', '#ffdf8c')); ro = tinte(*c_('#7c1f28', '#ff7a58')); an = lambda z, r: ovalo(V(0, 0, z), X, Y, r, r, n=10, fase=.5)
    pieza(m, 'Bala'); RO.huesito(m, V(0, 0, 0), Z, 1.45, 'Pelo', AD.GA)                                              # la galleta que vuela: con forma de hueso, .37 de largo
    pieza(m, 'Perdigon'); m.gema(V(0, 0, 0), uni(V(.3, 1, .2)), .46, .40, c_('#e0a862')[0], 'Pelo', n=6, h2=.34)      # una miga
    pieza(m, 'Chile'); m.loft([an(z, r) for z, r in ((-.16, .05), (-.13, .085), (.0, .075), (.12, .045), (.22, .004))], ro, 'Metal', jit=.03); m.tubo([V(0, 0, -.15), V(.02, .05, -.24)], [.024, .012], c_('#5c9c40')[0], 'Pelo', n=5)
    pieza(m, 'Cartucho'); m.loft([an(z, r) for z, r in ((-.02, .078), (.16, .078), (.185, .060), (.19, .010))], ro, 'Tela', jit=.03); m.loft([an(z, r) for z, r in ((-.16, .080), (-.15, .096), (-.135, .096), (-.13, .082), (-.02, .082), (-.015, .070))], O, 'Metal', jit=.03)
    pieza(m, 'Vaina'); m.loft([an(z, r) for z, r in ((-.16, .070), (-.15, .082), (-.13, .082), (-.125, .064), (-.11, .070), (.14, .068), (.15, .058))], O, 'Metal', jit=.03)
    pieza(m, 'Mira'); n = V(1, 1, 1); m.tubo([V(math.sin(t)*.40, math.cos(t)*.40, 0) for t in np.linspace(0, TAU, 29)], [.032]*29, n, 'Luna', n=5, tapas=(False, False), jit=0); [m.caja(V(math.sin(a), math.cos(a), 0)*.42, V(math.sin(a), math.cos(a), 0), V(math.cos(a), -math.sin(a), 0), Z, (.15, .026, .024), n, 'Luna', b=.2, jit=0) for a in (0, math.pi/2, math.pi, 1.5*math.pi)]; RO.huesito(m, V(0, 0, 0), uni(V(1, .5, 0)), .70, 'Luna', lambda *q: W1)
    pieza(m, 'Lata'); m.loft([aro(r, y, 14) for r, y in ((.24, -.24), (.26, -.22), (.25, -.20), (.25, .18), (.26, .20), (.24, .22))], lambda u, k, c, n: mz(*c_('#6a1f2c', '#e0523c'), sube(n, .5)) if .2 < u < .75 else mz(P2, P0, sube(n)), 'Metal', jit=.02); RO.huesito(m, V(0, 0, .255), X, 1.1, 'Pelo', tinte(B1, B0))
    pieza(m, 'Cepo'); AD.cepo(m, 2.6, .15)

TOPES = dict(Mira=420, Miga0=40, Sombra0=420, Sombra1=420, Orbe=520, Pulga=520, Ojo=520, Hueso=360, Perrito=900, Sello=900, Nube=420, NubeV=420, NubeN=420, Garra=900, Plato=1500, Dientes=520, Campana=420, Olla=520, Gota=70, Hongo0=420, Hongo1=420, Hongo2=420,
    HongoG=1100, Raiz0=300, Raiz1=300, Raiz2=300, HuesoG=1700, Totem=3600, Raspa=620, Ola=1100, Galleta=260, Bala=170, Cepo=1500, Lata=420, Piedra0=420, Piedra1=420, Piedra2=420, Piedra3=420, Hoja=60, Brotecito=130, Huella=420, Pagina=160, Aro=420)
def construir(alivia=True):
    RO.pal('superior', 'brujo'); m = Modelo('LabradorEfectos', 5); VI.materiales_vivos(m); m.material('Roja', (.25, .05, .04), emis=(1.0, .28, .20), fuerza=1.0, rug=.7); m.material('Roja2', (.15, .02, .04), emis=(.60, .08, .16), fuerza=.95, rug=.7)
    tonos = [('Luna', (.60, .78, .33)), ('LunaM', (.47, .63, .23)), ('LunaB', (.32, .46, .15))]; [m.material(n, (.20, .20, .15), emis=e, fuerza=1.0, rug=.7) for n, e in tonos]      # la luna, en tres luces según hacia dónde mira cada cara: de una sola, de día quedaba una mancha blanca
    fant = [('Espiritu', (.078, .235, .330)), ('EspirituM', (.050, .160, .245)), ('EspirituB', (.030, .100, .175))]; [m.material(n, (.34, .44, .50), emis=e, fuerza=.95, rug=.5) for n, e in fant]      # y los fantasmas, igual: el dibujo de espiritu.gdshader los aclara 1,6 veces
    orej = [('OrejaF', (.020, .070, .125)), ('OrejaFM', (.013, .047, .090)), ('OrejaFB', (.008, .030, .060))]; [m.material(n, (.24, .34, .38), emis=e, fuerza=.95, rug=.5) for n, e in orej]      # las orejas y la cola del cachorro, más oscuras que él: de luna quedaban blancas y no se le veían
    for f in (noche, olla, patio, espiritu, galletas): f(m)
    if alivia: GE.TOPES.clear(); GE.TOPES.update({k: v for k, v in TOPES.items() if k in m.piezas}); GE.aliviar(m)
    for nom, q in m.piezas.items():
        hacia = np.array((.25, .30, .85) if nom == 'Huella' else (.35, .8, .25))      # la huella se para mirando a la cámara, con los dedos para arriba
        for f in q['caras']:
            if nom == 'Perrito' and f[3] == 'Luna2': n = np.asarray(f[1], float).reshape(-1, 3)[0]; k = .5 + .5*(n @ hacia); f[3] = orej[0 if k > .60 else 1 if k > .36 else 2][0]
            elif f[3] in ('Luna', 'Espiritu'): n = np.asarray(f[1], float).reshape(-1, 3)[0]; k = .5 + .5*(n @ hacia); f[3] = (tonos if f[3] == 'Luna' else fant)[0 if k > .60 else 1 if k > .36 else 2][0]
    return m
if __name__ == '__main__':
    m = construir(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(SAL); os.makedirs(os.path.dirname(sal), exist_ok=True); escribir(m, sal); print(sal, sum(len(f[0]) - 2 for n in m.orden for f in m.piezas[n]['caras']))
