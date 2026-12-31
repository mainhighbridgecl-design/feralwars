"""Las piezas sueltas de las habilidades del Husky siberiano: arte3d/vivos/perro_husky_siberiano/efectos.glb (las usan juego3d/habilidades/recetas_husky.gd y recetas_husky_clases.gd).

    python3 herramientas/husky_siberiano_efectos.py [salida.glb]

Todo sale del trineo que tiraba y del cielo que tenía encima: los copos de acero, el sapo, Don Tronco, la nieve y el hielo, los secretos que se le escapan, la manada de aurora. Medidas en
bloques; miran hacia +Z. Cada pieza es una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de .55 = brilla).
"""
import json, math, os, random, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import husky_siberiano_vivo as VI, husky_siberiano_ropa as RO, husky_siberiano_adornos as AD, golden_retriever_hembra_efectos as GE
from husky_siberiano import *
from maine_coon_efectos import escribir
from prismas import Modelo, marco

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_husky_siberiano', 'efectos.glb'); W1 = V(1, 1, 1); AM = RO.AM; sube = RO.sube
I0, I1, I2, I3, I4 = c_('#f4feff', '#b8eeff', '#68c8f2', '#2f88c8', '#1a4d86')                                        # hielo
B0, B1, B2 = c_('#ffffff', '#dbe6f5', '#a9bbd8')                                                                      # nieve
S0, S1, S2 = c_('#0a1024', '#1a2444', '#33406c')                                                                      # noche
V0, V1, V2, V3 = c_('#dcf78c', '#92d44e', '#4e9c3d', '#2a5f30')                                                       # sapo
def pieza(m, n): m.pieza(n, (0, 0, 0))
anillo_ = lambda r, y, n=16, K=None: np.array([V(math.cos(t)*r*(K[i] if K else 1), y, math.sin(t)*r*(K[i] if K else 1)) for i, t in enumerate(2*math.pi*j/n for j in range(n))])

# ============================================================================== lo suelto
def suelto(m):
    pieza(m, 'Copito'); AD.copito(m, .5)
    pieza(m, 'CopoAcero'); AD.copo_volador(m, .5)                                                                         # el shuriken: un copo de acero de un bloque
    pieza(m, 'Kunai'); AD.kunai(m, 2.6)
    pieza(m, 'Eslabon'); RO.cuerda(m, [V(0, 0, z) for z in np.linspace(-.52, .52, 9)], .060, c_('#ee4b42')[0], c_('#c12b36')[0], n=6)      # un tramo de la cuerda roja, de un bloque
    pieza(m, 'Dardo')                                                                                                    # el dardo: una espina de hielo con plumas de cuerda y la gota del sapo
    m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=7, fase=.5) for z, r in ((-.30, .020), (-.10, .040), (.16, .030), (.42, .004))], lambda u, k, c, n: (I0, I1, I2)[k % 3], 'Cristal', jit=.04); m.gema(V(0, 0, .38), Z, .055, .10, W1, 'Veneno', n=7, h2=.05)
    [m.mechon(V(0, 0, -.22), uni(V(math.cos(a)*.7, math.sin(a)*.7, -1)), .22, .070, .012, c_('#c12b36')[0], c_('#ff9c88')[0], arriba=V(math.cos(a), math.sin(a), 0), quilla=.5, mat='Tela') for a in (.3, 2.4, 4.5)]
    pieza(m, 'Burbuja'); AD.burbuja(m, .5)
    for i in range(3): pieza(m, f'Esquirla{i}'); AD.esquirla(m, i*2 + 1, 6.0)
    for i in range(2): pieza(m, f'BolaNieve{i}'); az = random.Random(5 + i); m.gema(V(0, 0, 0), uni(V(.3, 1, .2)), .46, .40, B0, 'Pelo', n=9, h2=.36); [m.gema(V(math.cos(a)*.26, az.uniform(-.1, .2), math.sin(a)*.26), uni(V(math.cos(a), .4, math.sin(a))), .24, .18, mz(B1, B0, az.random()), 'Pelo', n=7) for a in np.linspace(0, 6.28, 6)[:-1]]
    for i, (n, a, b, mat) in enumerate((('Nube', '#8fa2c4', '#ffffff', 'Pelo'), ('NubeV', '#356b3a', '#a7dc62', 'Pelo'), ('NubeO', '#141a34', '#5a6796', 'Pelo'))):                  # bocanadas: nieve, veneno y sombra
        pieza(m, n); az = random.Random(40 + i); a, b = c_(a, b); [bola(m, V(math.cos(t)*r, y, math.sin(t)*r), s, lambda u, kk, cc, nn: mz(a, b, min(1, max(0, .48 + .52*nn[1]))), mat, n=10, jit=.05) for t, r, y, s in [(0, 0, .02, .34)] + [(2*math.pi*j/6 + az.uniform(-.2, .2), .27, az.uniform(-.08, .10), az.uniform(.19, .27)) for j in range(6)]]
    pieza(m, 'Huella')                                                                                                   # su huella, de aurora, acostada en el suelo
    m.gema(V(0, 0, -.12), Y, .24, .022, W1, 'Aurora1', n=9, aplana=.80); [m.gema(V(x, 0, z), Y, .105, .020, W1, 'Aurora1', n=8, aplana=1.30) for x, z in ((-.27, .10), (-.10, .29), (.10, .29), (.27, .10))]
    pieza(m, 'Estrella'); T = [V(math.sin(math.pi*i/4)*(.5 if i % 2 == 0 else .14), 0, math.cos(math.pi*i/4)*(.5 if i % 2 == 0 else .14)) for i in range(8)]; [m.cara(np.array([T[i], T[(i + 1) % 8], V(0, z*.06, 0)]) if z > 0 else np.array([T[(i + 1) % 8], T[i], V(0, z*.06, 0)]), uni(np.cross(T[i], T[(i + 1) % 8]))*(-z), W1, 'Brillo') for i in range(8) for z in (1, -1)]
    for i in range(4): pieza(m, f'Secreto{i}'); AD.secreto(m, AM[i], 4.0, (0, 1, 2, 0)[i])
    pieza(m, 'Pulga'); AD.pulga(m, 5.0, 'Aurora1')
    pieza(m, 'Hueso'); AD.hueso_f(m, 2.6)

# ============================================================================== el sapo y Don Tronco
def sapos(m):
    pieza(m, 'Sapo'); AD.sapo(m, 3.3); m.piezas['Sapo']['caras'] = [[f[0] + V(0, .360, 0), *f[1:]] for f in m.piezas['Sapo']['caras']]      # un bloque de ancho, parado en el suelo
    pieza(m, 'Papada'); bola(m, V(0, 0, 0), .5, lambda u, k, c, n: mz(V1, V0, sube(n, .5, .5, .2)), 'Metal', n=13, jit=.02); [m.gema(V(math.sin(a)*.42, -.1 + .2*(i % 2), math.cos(a)*.42), uni(V(math.sin(a), 0, math.cos(a))), .05, .02, V2, 'Metal', n=6) for i, a in enumerate((-.7, .8, .1))]      # lo que infla al cantar
    pieza(m, 'Lengua'); m.tubo([V(0, 0, z) for z in np.linspace(0, .92, 6)], [.050, .042, .036, .034, .040, .070], c_('#ff6a8a')[0], 'Piel', n=8); bola(m, V(0, 0, .95), .085, c_('#ff8aa6')[0], 'Piel', n=9)      # de un bloque de largo
def tronco(m):
    """Don Tronco parado, de un bloque de alto, y los pedazos en que revienta. La bufanda sobrevive."""
    k = 2.35; RO.don_tronco(m, V(0, .195*k, 0), Y, Z, k, 'Tronco'); M0, M1, M2, M3, M4 = RO.M0, RO.M1, RO.M2, RO.M3, RO.M4
    for i in range(4):
        pieza(m, f'Astilla{i}'); az = random.Random(90 + i); L = az.uniform(.16, .30); q = lambda y, w: np.array([V(x*w*.10, y, z*w*.06 + (.05 if x == 0 else 0)) for x, z in ((-1, 0), (-.6, 1), (.6, 1), (1, 0), (.5, -1), (-.5, -1))]); m.loft([q(-L, .1), q(-L*.6, .8), q(0, 1), q(L*.5, .9), q(L, .15)], lambda u, k, c, n: (RO.K0 if k in (0, 1, 2) else (M0, M1)[k % 2]), 'Pelo', jit=.10)
    pieza(m, 'Bufandita'); [RO.cinta(m, [V(sg*(.05 + .30*t), .05*math.sin(t*5 + sg), .10*math.sin(t*3)) for t in np.linspace(0, 1, 8)], Z, .085, .02, RO.R1, 'Tela', nx=3) for sg in (1, -1)]; bola(m, V(0, 0, 0), .075, RO.rojo_, 'Tela', n=8)

# ============================================================================== hielo
def hielo(m):
    for i in range(3):                                                                                                   # carámbanos que salen del suelo: un bloque de alto, un poco acostados hacia +Z
        pieza(m, f'Carambano{i}'); az = random.Random(20 + i)
        for j, (x, z, h, r, la) in enumerate(((0, 0, 1.0, .20, .16), (-.22, -.04, .62, .14, .30), (.21, .05, .70, .15, -.24), (.04, .20, .46, .12, .10))[:4 - i % 2]):
            a0 = az.uniform(0, 1); q = lambda t, k: np.array([V(x - la*t*h*.45 + math.cos(b)*r*k, t*h - .12, z + .22*t*h + math.sin(b)*r*k) for b in (2*math.pi*(e + a0)/6 for e in range(6))]); m.loft([q(0, 1.0), q(.34, .92), q(.74, .56), q(1.0, .03)], lambda u, k, c, n: (I0, I2, I1, I3, I1, I2)[(k + j) % 6] if u < .7 else (I0, I1)[k % 2], 'Cristal', (False, False), jit=.05)
        m.loft([anillo_(.36, -.03, 12, [1 + az.uniform(-.12, .12) for _ in range(12)]), anillo_(.26, .06, 12), anillo_(.05, .09, 12)], lambda u, k, c, n: mz(B2, B0, sube(n, .5, .5, .1)), 'Pelo', jit=.06)
    pieza(m, 'Escarcha')                                                                                                 # el suelo congelado: un copo de un bloque de radio, acostado
    for k in range(6):
        a = math.pi*k/3; e = V(math.sin(a), 0, math.cos(a)); la = V(e[2], 0, -e[0]); m.caja(e*.50, e, Y, la, (.50, .012, .030), I0, 'Escarcha', b=.2, jit=0)
        for t, L in ((.34, .20), (.58, .26), (.80, .14)): [m.caja(e*t + uni(e*.6 + la*z)*L*.5, uni(e*.6 + la*z), Y, V(0, 0, 1) if 0 else np.cross(uni(e*.6 + la*z), Y), (L*.5, .010, .022), I0, 'Escarcha', b=.2, jit=0) for z in (1, -1)]
    pieza(m, 'Hoyo')                                                                                                     # el hoyo en el hielo, de un bloque de radio: la orilla blanca, las placas partidas y el agua negra
    az = random.Random(6); K_ = [1 + az.uniform(-.09, .09) for _ in range(20)]; m.loft([anillo_(1.10, .0, 20, K_), anillo_(1.04, .085, 20, K_), anillo_(.93, .080, 20, K_), anillo_(.88, .0, 20, K_)], lambda u, k, c, n: (B0, I1, B1)[k % 3] if n[1] > .3 else I2, 'Cristal', (False, False), jit=.03); m.cara(anillo_(.90, .012, 20, K_)[::-1], Y, S0, 'Metal')
    for i in range(13):                                                                                                  # el hielo que se quebró y quedó parado en la orilla: puntas, nunca ladrillos
        a = 2*math.pi*(i + az.uniform(.1, .7))/13; e = V(math.sin(a), 0, math.cos(a)); L = az.uniform(.16, .40); m.gema(e*az.uniform(1.00, 1.12) + Y*.03, uni(e*az.uniform(.5, 1.0) + Y + V(e[2], 0, -e[0])*az.uniform(-.4, .4)), L, L*az.uniform(.26, .36), (I1, I0, B0)[i % 3], 'Cristal', n=5, h2=.05)
    pieza(m, 'Bloque')                                                                                                   # el hielo que encierra a alguien: un bloque de alto, media transparencia no hay: va con luz propia
    az = random.Random(8); K_ = [1 + az.uniform(-.10, .10) for _ in range(8)]; m.loft([anillo_(r, y, 8, K_) for r, y in ((.40, 0), (.47, .18), (.44, .62), (.34, .90), (.16, 1.02))], lambda u, k, c, n: (I1, I2, I0, I2)[k % 4], 'Cristal', (True, True), jit=.05)

# ============================================================================== la aurora: la manada, los ojos, la luna
def aurora_(m):
    pieza(m, 'LoboCab'); AD.lobo(m, 2.4, AM[0], AM[1], cuerpo=True)                                                      # la cabeza de un lobo de aurora, de un bloque, deshaciéndose hacia atrás
    pieza(m, 'LoboCab2'); AD.lobo(m, 2.4, AM[2], AM[1], cuerpo=True)
    pieza(m, 'Lobo'); P = lambda x, y, z: V(x, y, z)                                                                     # un lobo entero, corriendo: el cuerpo; las patas van aparte. Mide 1,1 de largo y .85 a las orejas
    m.loft([ovalo(P(0, y, z), X, Y, w, h, n=11, p=2.2, fase=.5) for z, y, w, h in ((-.60, .52, .020, .020), (-.52, .52, .098, .112), (-.30, .515, .112, .124), (-.06, .505, .128, .158), (.16, .525, .140, .182), (.32, .58, .108, .140), (.42, .63, .060, .070))], W1, AM[0], jit=0, jit_p=0)
    n0 = len(m.piezas['Lobo']['caras']); AD.lobo(m, 1.20, AM[0], AM[1], cuerpo=False); f = m.piezas['Lobo']['caras']; f[n0:] = [[np.asarray(q[0], float) + V(0, .76, .50), *q[1:]] for q in f[n0:]]
    for i in range(8): g = 2*math.pi*i/8; m.mechon(P(math.sin(g)*.10, .57 + math.cos(g)*.14, .30), uni(V(math.sin(g)*.5, math.cos(g)*.45, -1)), .19, .080, .03, W1, W1, arriba=V(math.sin(g), math.cos(g), 0), quilla=.6, mat=AM[1] if i % 2 else AM[0], jit=0, jit_p=0)
    m.tubo([P(0, .56 + .20*t + .05*math.sin(t*5), -.54 - .52*t) for t in np.linspace(0, 1, 9)], [float(np.interp(t, (0, .25, .6, 1), (.040, .085, .075, .002))) for t in np.linspace(0, 1, 9)], W1, AM[1], n=7, jit=0); m.tubo([P(.03*math.sin(t*4), .50 + .13*t, -.52 - .40*t) for t in np.linspace(0, 1, 7)], [.045*(1 - t) + .001 for t in np.linspace(0, 1, 7)], W1, AM[2], n=6, jit=0)
    m.tubo([P(math.sin(t)*.155, .565 + math.cos(t)*.190, .19) for t in np.linspace(0, 2*math.pi, 17)], [.020]*17, c_('#ee4b42')[0], 'Tela', n=6, tapas=(False, False))      # el collar rojo del tiro
    pieza(m, 'LoboPata'); m.tubo([P(0, 0, 0), P(0, -.17, .03), P(0, -.33, -.02), P(0, -.42, .03)], [.068, .050, .034, .042], W1, AM[1], n=7, jit=0)      # cuelga de su cadera
    pieza(m, 'Ojo'); AD.ojo_f(m, 2.4)
    for n, c, mat in (('OjoCeleste', '#7fd4ff', 'OjoC'), ('OjoMiel', '#ffb648', 'OjoM')):                                # sus dos ojos, sueltos en lo oscuro: redondos, de botón, con su brillo
        col = LINEAL(c_(c)[0]); m.material(mat, tuple(col*.2), emis=tuple(col), fuerza=1.05, rug=.5); pieza(m, n); m.gema(V(0, 0, 0), Z, .5, .10, W1, mat, n=16); m.gema(V(0, 0, .06), Z, .27, .07, c_('#0a0e1e')[0], 'Pelo', n=14); m.gema(V(-.15, .17, .12), Z, .11, .03, W1, 'Brillo', n=8); m.gema(V(.13, -.15, .11), Z, .055, .02, W1, 'Brillo', n=7)
    pieza(m, 'Luna'); AD.luna(m, .5, .155, 205, 'Tajo')
    pieza(m, 'LunaA'); AD.luna(m, .5, .155, 205, AM[0])
    pieza(m, 'LunaLlena')                                                                                                # la luna del norte: redonda, con cráteres, y en la cara que mira, una huella
    o_ = lambda r, z: ovalo(V(0, 0, z), X, Y, r, r, n=26, p=2.0, fase=.5); al = lambda r: float(np.interp(r, (0, .16, .32, .45, .5), (.098, .090, .068, .034, .0))); m.loft([o_(.5, -.02), o_(.5, .0), o_(.45, .034), o_(.32, .068), o_(.16, .090), o_(.004, .098)], c_('#fdf6dc')[0], 'LunaL', (True, True), jit=0)
    for x, y, r in ((0, -.10, .135), (-.185, .055, .058), (-.068, .150, .058), (.068, .150, .058), (.185, .055, .058), (.31, -.20, .045), (-.33, -.15, .036), (.27, .25, .030), (-.25, .28, .026)): q = math.hypot(x, y); m.gema(V(x, y, al(q) - .004), uni(V(x*.35, y*.35, 1)), r, .013, W1, 'LunaS', n=10, h2=.02)
    pieza(m, 'Garra')                                                                                                    # una garra de aurora, de un bloque de alto, que sale del suelo y se curva hacia +Z
    for j, x in enumerate((-.26, 0, .26)): h = (.86, 1.05, .86)[j]; m.tubo([V(x*(1 - .25*t), h*math.sin(t*1.75)*1.02 - .10, -.20 + .62*t*t) for t in np.linspace(0, 1, 9)], [.115*(1 - t)**.75 + .002 for t in np.linspace(0, 1, 9)], W1, (AM[1], AM[0], AM[2])[j], n=7, jit=0)
    pieza(m, 'Sello')                                                                                                    # la constelación del trineo, acostada: un bloque de radio, con su aro doble y ocho huellas
    for r, w in ((.985, .016), (.90, .008)): m.tubo([V(math.sin(t)*r, 0, math.cos(t)*r) for t in np.linspace(0, 2*math.pi, 49)], [w]*49, W1, AM[2], n=4, jit=0, tapas=(False, False))
    C = [V(x*.92, 0, (y - .52)*1.55) for x, y in RO.CARRO]; [m.tubo([a, b], [.0075]*2, W1, AM[0], n=4, jit=0) for a, b in list(zip(C[:-1], C[1:])) + [(C[3], C[6])]]
    for c, r in zip(C, (.13, .10, .12, .10, .11, .12, .15)): T = [c + V(math.sin(math.pi*i/4), 0, math.cos(math.pi*i/4))*r*(1 if i % 2 == 0 else .28) + Y*.012 for i in range(8)]; [m.cara(np.array([T[(i + 1) % 8], T[i], c + Y*.034])[::-1], Y, W1, 'Brillo') for i in range(8)]
    pieza(m, 'Trineo')                                                                                                   # el trineo, de aurora: 1,6 de largo
    for z_ in (1, -1): x = z_*.26; m.tubo([V(x, .05, -.80), V(x, .04, -.30), V(x, .04, .40), V(x, .10, .66), V(x, .28, .80), V(x, .40, .74)], [.030, .032, .032, .030, .026, .020], W1, AM[0], n=6, jit=0); [m.tubo([V(x, .05, z), V(x*.92, .34, z - .05)], [.022, .020], W1, AM[1], n=5, jit=0) for z in (-.55, -.10, .35)]; m.tubo([V(x*.92, .34, .35), V(x*.92, .34, -.60), V(x*.80, .92, -.78)], [.024, .024, .020], W1, AM[1], n=6, jit=0)
    [m.tubo([V(-.24, .35, z), V(.24, .35, z)], [.026]*2, W1, AM[0], n=5, jit=0) for z in np.linspace(-.52, .34, 6)]; m.tubo([V(-.21, .90, -.78), V(.21, .90, -.78)], [.024]*2, W1, AM[2], n=6, jit=0); m.tubo([V(-.26, .40, .74), V(0, .44, .86), V(.26, .40, .74)], [.022]*3, W1, AM[2], n=6, jit=0)
    pieza(m, 'Corazon'); T = lambda t: V(.40*math.sin(t)**3, .032*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)), 0); L = [T(t) for t in np.linspace(0, 2*math.pi, 29)[:-1]]; ce = V(0, .03, 0); [m.cara(np.array([L[i], L[(i + 1) % 28], ce + Z*z*.15])[::(1 if z < 0 else -1)], uni(np.cross(L[(i + 1) % 28] - L[i], ce + Z*z*.15 - L[i]))*(1 if z < 0 else 1), W1, (AM[3], AM[2])[(i // 4) % 2]) for i in range(28) for z in (1, -1)]
def LINEAL(c): return VI.LIN(np.asarray(c, float))

# ============================================================================== hierro
def hierros(m):
    pieza(m, 'PlacaH'); A0, A1, A2, A3 = RO.A0, RO.A1, RO.A2, RO.A3                                                       # una placa de freno, con sus remaches y su copo
    q = lambda r, z: np.array([V(math.sin(math.pi*(i + .5)/3)*r, math.cos(math.pi*(i + .5)/3)*r, z) for i in range(6)]); m.loft([q(.42, -.03), q(.50, .0), q(.46, .05), q(.40, .055), q(.38, .035), q(.02, .045)], lambda u, k, c, n: (A0, A1)[k % 2] if .3 < u < .65 else mz(A3, A1, sube(n, .5, .3, .3)), 'Metal', (True, True), jit=.02); [m.gema(V(math.sin(math.pi*(i + .5)/3)*.44, math.cos(math.pi*(i + .5)/3)*.44, .055), Z, .032, .024, RO.O1, 'Metal', n=7) for i in range(6)]
    for k in range(3): a = math.pi*k/3; d = V(math.cos(a), math.sin(a), 0); m.caja(V(0, 0, .055), d, cruz(Z, d), Z, (.27, .022, .014), I1, 'Escarcha', b=.2, jit=0); [m.caja(d*.17*z + V(0, 0, .055) + uni(d*z + cruz(Z, d)*w)*.05, uni(d*z + cruz(Z, d)*w), cruz(Z, uni(d*z + cruz(Z, d)*w)), Z, (.055, .016, .012), I1, 'Escarcha', b=.2, jit=0) for z in (1, -1) for w in (1, -1)]
    pieza(m, 'Colmillos')                                                                                                # la mordida: dos filas de colmillos de hielo que se cierran; esta es la de abajo, la otra es la misma al revés
    for i in range(9): a = math.radians(-64 + 16*i); h = (.34, .24, .30, .52, .30, .52, .30, .24, .34)[i]; c = V(math.sin(a)*.50, 0, math.cos(a)*.62 - .30); m.loft([np.array([c + V(math.cos(t)*.085*k, h*u, math.sin(t)*.085*k - .06*u) for t in (2*math.pi*j/6 for j in range(6))]) for u, k in ((0, 1), (.35, .85), (.75, .42), (1, .02))], lambda u, k, cc, n: (I0, I1, I0, I2)[k % 4], 'Cristal', (False, False), jit=.04)
    m.tubo([V(math.sin(math.radians(a))*.50, -.02, math.cos(math.radians(a))*.62 - .30) for a in np.linspace(-72, 72, 13)], [.075]*13, lambda u, k, c, n: mz(I4, I2, sube(n)), 'Cristal', n=7)

# ============================================================================== sus sombras
POSES = dict(SombraA=('Ataque1', .30), SombraB=('Ataque3', .32), SombraC=('Corte_rapido', .20), SombraD=('Orgullo', 1.10), SombraE=('Relampago', .20))
def posado(ruta, mallas, poses):
    """Las mallas de un .glb con esqueleto en un instante de una animación: {nombre: (triángulos, colores)}. poses: {nombre: (animación, segundo)}."""
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = 28 + n; sal = {}
    def lee(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; q = np.frombuffer(b, {5126: '<f4', 5121: 'u1', 5123: '<u2', 5125: '<u4', 5122: '<i2', 5120: 'i1'}[a['componentType']], a['count']*k, bi + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k)
        return q/{5121: 255.0, 5123: 65535.0, 5122: 32767.0, 5120: 127.0}[a['componentType']] if a.get('normalized') else q
    def mat(t, r, s): x, y, z, w = r; M = np.eye(4); M[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*np.asarray(s); M[:3, 3] = t; return M
    pa = {h: i for i, q in enumerate(j['nodes']) for h in q.get('children', [])}; sk = j['skins'][0]; IB = lee(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); por = {a['name'].replace('_loop', '').replace('_x2', ''): a for a in j['animations']}
    for nom, (cl, seg) in poses.items():
        L = [dict(translation=q.get('translation', (0, 0, 0)), rotation=q.get('rotation', (0, 0, 0, 1)), scale=q.get('scale', (1, 1, 1))) for q in j['nodes']]
        for c in por[cl]['channels']:
            s = por[cl]['samplers'][c['sampler']]; ts, v = lee(s['input'])[:, 0], lee(s['output']); x = min(max(seg*(2 if por[cl]['name'].endswith('_x2') else 1), ts[0]), ts[-1]); i = min(len(ts) - 2, int(np.searchsorted(ts, x, 'right')) - 1) if len(ts) > 1 else 0
            if len(ts) > 1: k = (x - ts[i])/max(1e-6, ts[i + 1] - ts[i]); p, q = v[i], v[i + 1]; q = -q if len(p) == 4 and np.dot(p, q) < 0 else q; p = p*(1 - k) + q*k
            else: p = v[0]
            L[c['target']['node']][c['target']['path']] = p/np.linalg.norm(p) if len(p) == 4 else p
        G_ = {}
        def glo(i):
            if i not in G_: m_ = mat(L[i]['translation'], L[i]['rotation'], L[i]['scale']); G_[i] = glo(pa[i]) @ m_ if i in pa else m_
            return G_[i]
        J_ = np.array([glo(i) for i in sk['joints']]) @ IB; TT, CC = [], []
        for q in j['meshes']:
            if q['name'] not in mallas: continue
            for pr in q['primitives']:
                at = pr['attributes']; P = lee(at['POSITION']); h = np.c_[P, np.ones(len(P))]; jo, w = lee(at['JOINTS_0']).astype(int), lee(at['WEIGHTS_0']); r = sum(w[:, k:k + 1]*np.einsum('nij,nj->ni', J_[jo[:, k]], h)[:, :3] for k in range(4)); I = lee(pr['indices'])[:, 0].reshape(-1, 3); TT.append(r[I]); CC.append(lee(at['COLOR_0'])[I[:, 0], :3])
        sal[nom] = (np.concatenate(TT), np.concatenate(CC))
    return sal
def sombras(m):
    """Él mismo, quieto a mitad de un golpe: los clones de sombra. Sale de su malla de lejos, la de modelo.glb (hay que hacerlo antes: husky_siberiano_juego.py)."""
    ruta = os.path.join(os.path.dirname(SAL), 'modelo.glb')
    if not os.path.exists(ruta): print('sin modelo.glb no hay sombras'); return
    for n, (T, C) in posado(ruta, {q + '_2' for q in ('cuerpo', 'armadura', 'pantalones', 'zapatos', 'casco', 'arma')}, POSES).items():
        pieza(m, n); no = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(no, axis=1); LI = np.where(C <= .04045, C/12.92, ((C + .055)/1.055)**2.4)
        for i in np.where(L > 1e-8)[0]: m.cara(T[i], no[i]/L[i], LI[i], 'Pelo')

def tine(m, n, eje, u0, u1, sombra=.34):
    """Lo que es de aurora, pero con bulto: el color va cambiando a lo largo y cada cara recibe su luz. De un solo color encendido se veía plano como una calcomanía."""
    q = m.piezas[n]['caras']; P = np.concatenate([f[0] for f in q if f[3].startswith('Aurora')])[:, eje]; a, b = P.min(), P.max()
    for f in q:
        if not f[3].startswith('Aurora'): continue
        no = np.asarray(f[1], float); no = no if no.ndim == 1 else no.mean(0); u = (float(np.asarray(f[0])[:, eje].mean()) - a)/max(1e-6, b - a); f[2] = mz(RO.aurora(u0 + (u1 - u0)*u), W1, .10)*(1 - sombra + sombra*(.62*no[1] + .38*abs(no[0]) + .35)); f[3] = 'Pelo'

TOPES = dict(CopoAcero=560, Kunai=420, Copito=120, Sapo=1300, Papada=260, Tronco=2300, Lobo=1700, LoboCab=900, LoboCab2=900, Pulga=520, Secreto0=330, Secreto1=330, Secreto2=330, Secreto3=330, Trineo=1500, Nube=420, NubeV=420, NubeO=420, Burbuja=170, BolaNieve0=170, BolaNieve1=170, Sello=2400, Escarcha=900, Colmillos=700, Hoyo=700, Eslabon=220, Ojo=700, PlacaH=360)
def construir(alivia=True):
    RO.pal(); m = Modelo('HuskyEfectos', 5); VI.materiales_vivos(m); m.material('LunaL', (.9, .86, .74), emis=(.93, .88, .70), fuerza=1.05, rug=.7); m.material('LunaS', (.6, .58, .52), emis=(.56, .55, .52), fuerza=1.0, rug=.7)
    for f in (suelto, sapos, tronco, hielo, aurora_, hierros): f(m)
    for n, eje, u0, u1 in (('LoboCab', 2, .72, .10), ('LoboCab2', 2, .98, .48), ('Lobo', 2, .70, .12), ('LoboPata', 1, .30, .36), ('Garra', 1, .74, .12), ('Trineo', 1, .60, .20)): tine(m, n, eje, u0, u1)
    if alivia: GE.TOPES.clear(); GE.TOPES.update({k: v for k, v in TOPES.items() if k in m.piezas}); GE.aliviar(m)
    sombras(m); return m
if __name__ == '__main__':
    m = construir(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(SAL); os.makedirs(os.path.dirname(sal), exist_ok=True); escribir(m, sal); print(sal, sum(len(f[0]) - 2 for n in m.orden for f in m.piezas[n]['caras']))
