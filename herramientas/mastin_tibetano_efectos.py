"""Las piezas sueltas de las habilidades del Mastín tibetano: arte3d/vivos/perro_mastin_tibetano/efectos.glb. Las de Paladín las usa juego3d/habilidades/recetas_paladin.gd; las de
cuando era Tanque, recetas_montana.gd (de ahí siguen vivas la Puerta, la Cuerda, las Banderas, la Flecha y las piedras).

    python3 herramientas/mastin_tibetano_efectos.py

Todo sale de él: la puerta del refugio, la roca que pisa, la nieve que lleva encima, las banderas de los cachorros y la montaña que está convencido de ser. Esa montaña es
el Guardián del Himalaya: Monte es su propia cabeza tallada en roca sobre un macizo, con MonteQuijada (gira en las orejas) para que aúlle con él y MonteOjos aparte para
que se abran. Medidas en bloques; miran hacia +Z. Cada pieza es una malla de caras planas con su color en el vértice (alfa: 1 = mate, .8 = metal, menos de .55 = brilla).
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola
import mastin_tibetano as MC
from mastin_tibetano import X, Y, Z
from maine_coon_efectos import escribir

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_mastin_tibetano', 'efectos.glb')
alto = lambda a, b, n, k=.5: mz(a, b, min(1, max(0, .5 + k*n)))
S0, S1, S2, S3 = (rgb(c) for c in ('#ffffff', '#e4eefb', '#b9cfee', '#86a4d4'))                                         # nieve, de la luz a la sombra
P0, P1, P2, P3 = (rgb(c) for c in ('#b3b0b6', '#86838f', '#5c5a69', '#3b3a48'))                                         # roca de la cumbre
M0, M1, M2, M3 = (rgb(c) for c in ('#9a6a42', '#774c2c', '#53321d', '#37200f'))                                         # los tablones
O0, O1, O2 = (rgb(c) for c in ('#ffe49a', '#f2b63c', '#a86d18'))
BANDERAS = [rgb(c) for c in ('#3f8fe8', '#f6f3ea', '#ea4635', '#46b566', '#ffc93c')]
W = V(1, 1, 1)
SOL = uni(V(-.45, .80, .40))

def anillo(az, y, rx_, rz_, n, irr=.16, fase=0., dx=0., dz=0.): return np.array([V(dx + math.cos(t)*rx_*az.uniform(1 - irr, 1 + irr), y + az.uniform(-.03, .03), dz + math.sin(t)*rz_*az.uniform(1 - irr, 1 + irr)) for t in (2*math.pi*(q + fase)/n for q in range(n))])
def roca_o_nieve(corte=.52): return lambda u, k, c, n: alto(S2, S0, n[1]*.6 + n[2]*.3) if n[1] > corte else alto(P3, P0, n[1]*.7 + n[2]*.45 - n[0]*.25)

def rocas(m):
    az = random.Random(5)
    for i in range(3):                                                                                                 # peñascos con su gorro de nieve
        m.pieza(f'Roca{i}', (0, 0, 0)); r = az.uniform(.40, .48)
        m.loft([anillo(az, -.40, r*.42, r*.42, 6), anillo(az, -.22, r*.95, r*.90, 6, fase=.4), anillo(az, .06, r*1.05, r, 6, fase=.2), anillo(az, .27, r*.72, r*.70, 6, fase=.5), anillo(az, .39, r*.24, r*.24, 6)], roca_o_nieve(.60), 'Pelo', jit=.09)
        m.loft([anillo(az, .20, r*.80, r*.78, 7, .10), anillo(az, .30, r*.76, r*.72, 7, .10), anillo(az, .42, r*.40, r*.38, 7, .10), anillo(az, .455, r*.10, r*.10, 7, .1)], lambda u, k, c, n: alto(S2, S0, n[1]*.7 + n[2]*.2), 'Pelo', jit=.03)
    for i in range(2):                                                                                                 # la cuña de roca que levanta el golpe: asoma del suelo con nieve en la punta
        m.pieza(f'Cuna{i}', (0, 0, 0)); a = lambda y, r, dz, f=0: anillo(az, y, r*az.uniform(.85, 1.1), r*.66, 6, .13, f, 0, dz)
        m.loft([a(-.35, .46, -.04), a(.10, .37, .05, .3), a(.50, .27, .17), a(.80, .145, .29, .3), a(.97, .035, .39)], roca_o_nieve(.45), 'Pelo', jit=.09)
        m.loft([a(.60, .235, .215), a(.72, .215, .27, .3), a(.90, .110, .355), a(1.01, .018, .41)], lambda u, k, c, n: alto(S2, S0, n[1]*.7 + n[2]*.2 - n[0]*.2), 'Pelo', jit=.03)
    for i in range(3):                                                                                                 # las lajas de la coraza: piedra plana con una montañita tallada que brilla
        m.pieza(f'Laja{i}', (0, 0, 0)); C = [V(-.27, -.44, 0), V(.22, -.50, 0), V(.34, -.08, 0), V(.27, .34, 0), V(.04, .52, 0), V(-.25, .40, 0), V(-.35, -.05, 0)]; C = [c*V(az.uniform(.88, 1.1), az.uniform(.92, 1.06), 1) for c in C]; an = lambda k, z: np.array([c*k + Z*(z - .16*(c[0]/.35)**2*.35) for c in C])
        m.loft([an(.90, -.085), an(1.0, -.050), an(1.0, .045), an(.86, .090), an(.40, .105)], lambda u, k, c, n: alto(P3, P0, n[1]*.6 + n[2]*.5 - n[0]*.2) if n[1] < .7 else S0, 'Pelo', jit=.07)
        m.loft([np.array([V(x, y + dy, z) for x, y, z in ((-.24, .36, -.08), (.03, .49, -.08), (.24, .31, -.08), (.24, .31, .075), (.03, .49, .085), (-.24, .36, .075))]) for dy in (-.03, .045)] + [np.array([V(x, y, z) for x, y, z in ((-.16, .43, -.03), (.02, .55, -.03), (.17, .39, -.03), (.17, .39, .03), (.02, .55, .03), (-.16, .43, .03))])], lambda u, k, c, n: alto(S2, S0, n[1]), 'Pelo', jit=.02)
        z = .118; m.tubo([V(-.17, -.17, z - .012), V(-.055, .03, z), V(-.005, -.045, z), V(.075, .115, z), V(.19, -.17, z - .014)], [.017, .017, .014, .017, .017], W, 'Runa', n=4, jit=0)

def nieves(m):
    az = random.Random(9)
    for i in range(3): m.pieza(f'Nieve{i}', (0, 0, 0)); [bola(m, V(*(az.uniform(-.20, .20) for _ in range(3))), az.uniform(.22, .34), lambda u, k, c, n: alto(S2, S0, n[1]*.8 + n[2]*.2), 'Pelo', n=7, jit=.04) for _ in range(3)]
    m.pieza('Bola', (0, 0, 0)); bola(m, V(0, 0, 0), .5, lambda u, k, c, n: alto(S2, S0, n[1]*.8 + n[2]*.2), 'Pelo', n=11, jit=.05)
    for k in range(9): d = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); bola(m, d*.42, az.uniform(.10, .17), lambda u, k, c, n: alto(S2, S0, n[1]*.8 + n[2]*.2), 'Pelo', n=6, jit=.04)      # apretada con las manos: con bultos
    m.pieza('Copo', (0, 0, 0))
    for j in range(6):
        t = math.pi*j/3; d = V(math.cos(t), math.sin(t), 0); p = V(-d[1], d[0], 0); m.tubo([d*.06, d*.5], [.050, .034], W, 'Escarcha', n=4, jit=0)
        for h, L in ((.24, .13), (.36, .10)): [m.tubo([d*h, d*(h + L*.75) + p*q*L], [.032, .020], W, 'Escarcha', n=4, jit=0) for q in (1, -1)]
    # la ola de la avalancha: una cresta que rompe hacia adelante
    m.pieza('Ola', (0, 0, 0)); n = 13; pf = [(-.75, .0), (-.55, .42), (-.28, .82), (.05, 1.08), (.36, 1.10), (.55, .92), (.46, .74), (.28, .66), (.20, .40), (.34, .14), (.62, .0)]; sec = []
    for i in range(n):
        x = -1.45 + 2.9*i/(n - 1); k = (1 - .62*abs(x/1.45)**2.2)*az.uniform(.84, 1.14); sec.append(np.array([V(x + az.uniform(-.05, .05), y*k, z*(.55 + .45*k) - .55*(x/1.45)**2 + az.uniform(-.04, .04)) for z, y in pf]))
    m.loft(sec, lambda u, k, c, nn: alto(S3, S0, nn[1]*.75 + nn[2]*.15) if c[1] < .75 else alto(S2, S0, .4 + nn[1]*.6), 'Pelo', jit=.04)
    for k in range(20): x = az.uniform(-1.3, 1.3); q = 1 - .6*abs(x/1.45)**2; bola(m, V(x, q*az.uniform(.25, 1.15), .45*q - .5*(x/1.45)**2 + az.uniform(-.1, .22)), az.uniform(.06, .17), lambda u, k, c, nn: alto(S2, S0, nn[1]), 'Pelo', n=6, jit=.04)

def picos(m):
    """Los cerros del Bastión: cada uno con su cumbre, un hombro más bajo y la nieve chorreada. Son anchos a propósito: puestos uno al lado del otro se juntan en una cordillera."""
    az = random.Random(13)
    def cerro(cx, cz, h, rx_, rz_, inc, corte, N=9):
        f = az.random(); R = [anillo(az, y*h, rx_*k, rz_*k, N, .15 if y < .95 else .05, f, cx + inc*y*h, cz) for y, k in ((-.14, 1.12), (.10, .99), (.30, .78), (.50, .56), (.68, .37), (.86, .17), (1.0, .02))]
        def tono(u, k, c, n):
            luz = n @ SOL; linea = h*(corte + .10*math.sin(k*2.3 + cx*9) + .07*math.sin(k*5.1))                         # la nieve baja más por unas canaletas que por otras
            return (mz(S1, S0, min(1, luz*1.6)) if luz > .18 else mz(S3, S2, .5 + luz)) if c[1] > linea else alto(P3, mz(P0, S2, .30), luz*1.05)
        m.loft(R, tono, 'Pelo', jit=.06)
    for i, (dx, h2, inc) in enumerate(((.36, .60, .05), (-.38, .68, -.07), (.40, .50, .03))):
        m.pieza(f'Pico{i}', (0, 0, 0)); cerro(0, 0, 1.0, .50, .34, inc, .50); cerro(dx, .05, h2, .36, .27, -inc, .34); cerro(-dx*.95, .10, h2*.62, .30, .23, 0, .24)

def refugio(m):
    """La puerta del refugio, hecha luz; y las banderas de los cachorros con su cuerda."""
    an_, al_ = .46, .74; arco = lambda x: al_ - .16*(x/an_)**2                                                         # medio ancho, medio alto y la curva de arriba
    m.pieza('Puerta', (0, 0, 0))
    for i in range(5):
        x0, x1 = -an_ + 2*an_*i/5 + .008, -an_ + 2*an_*(i + 1)/5 - .008; q = lambda z, g=0: np.array([V(x0 + g, -al_ + g, z), V(x1 - g, -al_ + g, z), V(x1 - g, arco(x1) - g, z), V(x0 + g, arco(x0) - g, z)]); m.loft([q(-.045, .010), q(-.030), q(.030), q(.045, .010)], lambda u, k, c, n, i=i: mz((M0, M1)[i % 2], M2, .30 - .3*n[2]), 'Pelo', jit=.05)
    bor = [V(-an_, -al_, 0)] + [V(x, arco(x), 0) for x in np.linspace(-an_, an_, 9)] + [V(an_, -al_, 0)]; m.tubo(bor + [bor[0]], [.050]*(len(bor) + 1), O1, 'Metal', n=5, jit=.03)
    for y in (.36, -.40): m.loft([np.array([V(x, y - w, z), V(x, y + w, z), V(x, y + w, -z), V(x, y - w, -z)]) for x, w, z in ((-an_, .055, .062), (0, .050, .066), (an_*.94, .055, .062))], lambda u, k, c, n: alto(P2, P0, n[1]*.5 + n[2]*.4), 'Metal', jit=.03)
    for s in (1, -1): m.tubo([V(math.sin(t)*.115, -.03 + math.cos(t)*.115, s*.085) for t in np.linspace(0, 2*math.pi, 13)], [.022]*13, O0, 'Metal', n=5, jit=0); m.gema(V(0, .10, s*.065), Z*s, .055, .045, O1, 'Metal', n=7)
    m.pieza('Cuerda', (0, 0, 0)); m.tubo([V(x, -.22*(1 - x*x), 0) for x in np.linspace(-1, 1, 15)], [.012]*15, rgb('#e9d9b8'), 'Pelo', n=4, jit=0)
    for i, co in enumerate(BANDERAS):                                                                                  # cuelgan de su borde de arriba
        m.pieza(f'Bandera{i}', (0, 0, 0)); os_ = mz(co, V(0, 0, 0), .22)
        for s in (1, -1):
            for j in range(3):
                y0, y1 = -j/3*.30, -(j + 1)/3*.30; z0, z1 = .016*math.sin(j*1.6), .016*math.sin((j + 1)*1.6); q = np.array([V(-.11, y0, z0), V(.11, y0, z0), V(.11, y1, z1), V(-.11, y1, z1)]); no = uni(np.cross(q[1] - q[0], q[2] - q[0]))*s; m.cara((q if s < 0 else q[::-1]) + no*.002, no, co if j < 2 else os_, 'Pelo')
            for k in (-1, 1): q = np.array([V(k*.11, -.30, .016*math.sin(4.8)), V(0, -.30, .016*math.sin(4.8)), V(k*.11, -.385, 0)]); no = Z*s; q = q if (np.cross(q[1] - q[0], q[2] - q[0]) @ no) > 0 else q[::-1]; m.cara(q + no*.002, no, os_, 'Pelo')
            for x, y, r in ((0, -.165, .036), (-.050, -.115, .015), (-.018, -.092, .016), (.018, -.092, .016), (.050, -.115, .015)): m.gema(V(x, y, s*.014), Z*s, r, .006, MC.C0 if i != 1 else rgb('#c8352b'), 'Pelo', n=7, h2=.001)
    m.pieza('Flecha', (0, 0, 0)); R0 = rgb('#ff5a40')                                                                 # el desafío: apunta a él sobre la cabeza de cada enemigo. Redonda, para que se lea desde cualquier lado
    a = lambda z, r: np.array([V(math.cos(t)*r, math.sin(t)*r, z) for t in (2*math.pi*(i + .5)/6 for i in range(6))]); m.loft([a(-.50, .090), a(-.45, .135), a(.02, .135)], R0, 'Desafio', jit=0); m.loft([a(-.01, .135), a(-.02, .310), a(.05, .320), a(.50, .012)], R0, 'Desafio', jit=0)

def paladin(m, q, G):
    """Lo del Paladín. La Aldaba (la cara de oro de su puerta; el aro aparte, para que golpee), la Cumbre (su casco, para que caiga del cielo), la Tranca, el
    Corazon del sacrificio y la Nota del canto."""
    m.pieza('Aldaba', (0, 0, 0)); MC.aldaba(m, V(0, 0, 0), Z, Y, .5, suelta='AldabaAro')
    B = [(np.asarray(p, float), nor, c) for n in ('Casco', 'Bandera0', 'Bandera1', 'Bandera2') if n in q.piezas for p, nor, c, mt in q.piezas[n]['caras'] if G.ranura_de(mt) == 'casco' or n != 'Casco']; P = np.concatenate([p for p, _, _ in B])
    base, alto_ = P[:, 1].min(), np.percentile(P[:, 1], 99.9); ce = V((P[:, 0].min() + P[:, 0].max())/2, base, (P[:, 2].min() + P[:, 2].max())/2); k = 1.0/float(P[:, 0].max() - P[:, 0].min()); m.pieza('Cumbre', (0, 0, 0))      # mide 1 de ancho; el juego le da el porte
    for p, nor, c in B: m.cara((p - ce)*k, nor, c, 'Metal' if c[0] > .7 and c[2] < .45 else 'Pelo')
    az = np.random.default_rng(5); an = lambda y, r: np.array([V(math.cos(t)*r*az.uniform(.84, 1.10), y + .05*r*az.uniform(-1, 1), math.sin(t)*r*az.uniform(.84, 1.10)) for t in (2*math.pi*i/11 for i in range(11))])
    m.loft([an(-.46, .02), an(-.34, .15), an(-.20, .30), an(-.07, .42), an(.035, .455), an(.17, .425), an(.30, .33), an(.42, .20)], lambda u, k, c, n: mz(P3, P0, min(1, max(0, .45 + .5*n[1] + .25*n[2]))), 'Pelo', jit=.06)      # arrancada de raíz: se le ve la roca por abajo mientras cae
    m.pieza('Tranca', (0, 0, 0)); caja = lambda x0, x1, a, b, g=.012: [np.array([V(x, y, z) for y, z in ((-a + g, -b), (a - g, -b), (a, -b + g), (a, b - g), (a - g, b), (-a + g, b), (-a, b - g), (-a, -b + g))]) for x in (x0, x1)]
    m.loft(caja(-.64, .64, .085, .050), lambda u, k, c, n: alto(M2, M0, n[1]*.7 + n[2]*.4), 'Pelo', jit=.05)
    for x in (-.60, -.02, .60): m.loft(caja(x - .045, x + .045, .100, .064), lambda u, k, c, n: alto(O2, O0, n[1]*.7 + n[2]*.4), 'Metal', jit=.03); [m.gema(V(x, y, .064), Z, .020, .014, O0, 'Metal', n=6) for y in (.050, -.050)]
    m.pieza('Corazon', (0, 0, 0)); lat = [V(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t) + 2.5, 0)/32 for t in (2*math.pi*i/22 for i in range(22))]
    m.loft([np.array([p*k + V(0, 0, z) for p in lat]) for k, z in ((.30, -.200), (.72, -.150), (.95, -.070), (1.0, .0), (.95, .070), (.72, .150), (.30, .200))], lambda u, k, c, n: mz(rgb('#c3131d'), rgb('#ff8a6a'), min(1, max(0, .45 + .5*n[1] + .25*n[2]))), 'Metal', jit=.05)
    m.pieza('Nota', (0, 0, 0)); bola(m, V(-.10, -.26, 0), (.15, .11, .09), lambda u, k, c, n: alto(O2, O0, n[1]*.8 + n[2]*.3), 'Metal', n=9, eje=uni(V(1, .35, 0)), jit=.02); m.tubo([V(.035, -.24, 0), V(.045, .34, 0)], [.024, .024], O1, 'Metal', n=5, jit=0)
    m.loft([np.array([V(x, y + w, .016), V(x, y - w, .016), V(x, y - w, -.016), V(x, y + w, -.016)]) for x, y, w in ((.045, .27, .080), (.14, .17, .070), (.20, .05, .040), (.19, -.05, .008))], lambda u, k, c, n: alto(O2, O0, n[1]*.6 + n[2]*.4), 'Metal', jit=0)

def monte(m, q, G, cuenta=1500):
    """La montaña que cree ser: su cabeza tallada a golpes en la roca, con una melena de riscos nevados, y abajo un macizo con sus cumbres."""
    C0_ = V(*q.piezas['Cabeza']['pivote']); K, SUBE = 2.55, 3.05       # cuántas veces más grande que él, y a qué alto queda el cuello
    AD = lambda x: (np.asarray(x, float) - C0_)*K + V(0, SUBE, 0); az = np.random.default_rng(4); a2 = random.Random(3); piv = V(*q.piezas['Mandibula']['pivote'])
    def tono(no, c=None, nieve=.42):
        h = float(no @ SOL); return mz(S2, S0, .5 + .5*h) if no[1] > nieve + .14*az.random() else mz(P3, mz(P0, S3, .40), min(1, max(0, .40 + .62*h + .10*az.random())))
    grupos = {'Monte': ['Cabeza', 'HocicoD', 'HocicoI', 'Nariz'] + [n for n in q.orden if n.startswith('Oreja')], 'MonteQuijada': ['Mandibula']}; pesa = {'Cabeza': 1.7, 'HocicoD': 1.9, 'HocicoI': 1.9, 'Nariz': 2.4}
    for nom, NN in grupos.items():
        P, N, C, J, I = [], [], [], [], []; NN = [n for n in NN if n in q.piezas]
        for j, n in enumerate(NN):
            for p, nor, c, mt in q.piezas[n]['caras']:
                if G.ranura_de(mt) not in ('', 'sin_casco', 'var_ojos_0') or (n == 'Cabeza' and mt.startswith('Piel') and nor[1] < 0): continue
                b = len(P)
                for x in p: P.append(np.asarray(x, float)); N.append(nor); C.append((128, 128, 128, 255)); J.append(j)
                for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
        p, nr, co, jo, ind = q._aligerar(np.array(P, np.float32), np.array(N, np.float32), np.array(C, np.uint8), np.array(J), np.array(I, np.uint32), cuenta if nom == 'Monte' else 260, {j: pesa.get(n, 1.2) for j, n in enumerate(NN)}, 60, True)[:5]
        m.pieza(nom, V(0, SUBE, 0) if nom == 'Monte' else AD(piv)); osc = {j for j, n in enumerate(NN) if n == 'Nariz'}
        for t in ind:
            x = AD(p[t]); no = np.cross(x[1] - x[0], x[2] - x[0]); L = np.linalg.norm(no)
            if L > 1e-6: no = no/L; m.cara(x, no, mz(P3, P2, .5 + .5*float(no @ SOL)) if int(jo[t[0]]) in osc else tono(no), 'Pelo')
    m.en('Monte'); H = V(0, SUBE + .42, -.10)                                                                          # la melena: riscos en vueltas, los de atrás más largos
    def risco(b, d, L, r):
        d = uni(d); S_, N_ = marco(d, Y); n = 5; fa = a2.random(); an = lambda h, k, dz=0.: np.array([b + d*L*h + Y*dz + (S_*math.cos(t)*1.15 + N_*math.sin(t)*.80)*r*k*a2.uniform(.86, 1.14) for t in (2*math.pi*(i + fa)/n for i in range(n))])
        m.loft([an(-.10, .90), an(.22, 1.05), an(.58, .74, -.03*L), an(1.0, .06, -.10*L)], lambda u, k, c, no: tono(no, c, .34), 'Pelo', jit=.05)
    for z, r0, n, L, w, tira, a0 in ((.30, .98, 13, .62, .27, .30, 0), (-.12, 1.12, 14, .92, .33, -.02, .5), (-.62, 1.05, 13, 1.12, .36, -.45, 0), (-1.02, .74, 9, 1.05, .36, -1.0, .5)):
        for i in range(n):
            t = 2*math.pi*(i + a0)/n + math.pi/2; c, s_ = math.cos(t), math.sin(t)
            if z > 0 and s_ < -.55: continue                                                                           # delante de la quijada, no
            risco(H + V(c*r0, s_*r0*.92, z), V(c, s_*.80 - .22, tira), L*a2.uniform(.85, 1.15)*(1 + .15*(s_ < 0)), w)
    risco(H + V(0, .1, -1.1), V(0, .15, -1), 1.0, .55)
    NS = 18; g_ = [1.0, .62, .90, .70, 1.0, .66]                                                                       # el macizo: lomos y quebradas que caen hasta el suelo
    def an(y, r, f): return np.array([V(math.sin(t)*r*k, y + a2.uniform(-.09, .09), math.cos(t)*r*k*.88) for t, k in ((2*math.pi*(i + f)/NS, (1.0 + .20*(g_[i % 6] - .8)*(2.4 - y))*a2.uniform(.92, 1.08)) for i in range(NS))])
    m.loft([an(-.06, 2.45, 0), an(.50, 1.98, .2), an(1.05, 1.62, 0), an(1.60, 1.36, .2), an(2.15, 1.16, 0), an(2.75, .86, .2)], lambda u, k, c, n: tono(n, c, .56 if c[1] < 1.5 else .16), 'Pelo', jit=.06, tapas=(False, True))
    for gr, r, L, w in ((-66, 1.62, 2.45, .86), (62, 1.70, 2.10, .80), (-112, 1.80, 1.70, .74), (118, 1.78, 2.0, .80), (-28, 2.05, 1.15, .62), (33, 2.10, .95, .58), (168, 1.80, 1.85, .84), (-152, 1.92, 1.35, .70)):      # las cumbres de los lados, como los cerros de su hombro
        g = math.radians(gr); c0 = V(math.sin(g)*r, 0, math.cos(g)*r*.88); fa = a2.random(); an2 = lambda y, k, f, dx=0.: np.array([c0 + V(math.sin(g)*dx, y, math.cos(g)*dx) + V(math.cos(t), 0, math.sin(t))*w*k*a2.uniform(.84, 1.16) for t in (2*math.pi*(i + f + fa)/7 for i in range(7))])
        m.loft([an2(-.10, 1.25, 0), an2(L*.28, .92, .3), an2(L*.55, .60, .1, .03), an2(L*.80, .30, .3, .05), an2(L, .03, .2, .06)], lambda u, k, c, n, L=L: tono(n, c, .62 if c[1] < L*.55 else .12), 'Pelo', jit=.06)
    m.pieza('MonteOjos', V(0, SUBE, 0))                                                                                # los ojos: dos brasas de farol bajo el ceño
    for l, (c, n, s, u, R) in MC.EJE_OJO.items():
        c, n, s, u = (np.asarray(v, float) for v in (c, n, s, u)); sg = 1 if l == 'D' else -1; o = AD(c) + n*R*K*.98; m.gema(o, n, R*K*.50, R*K*.20, W, 'Farol', n=9, aplana=.50, arriba=uni(u - s*.28))

def construir():
    m = Modelo('Efectos_Montana', 3); MC.materiales(m)
    for n, e, f in (('Runa', (1.0, .70, .26), 1.2), ('Escarcha', (.62, .86, 1.0), 1.15), ('Desafio', (1.0, .12, .05), 1.1), ('Farol', (1.0, .74, .30), 1.3)): m.material(n, (.1, .1, .1), emis=e, fuerza=f)
    import mastin_tibetano_vivo as G
    q = Modelo(G.NOMBRE, 5); G.materiales_vivos(q); G.armar(q); rocas(m); nieves(m); picos(m); refugio(m); monte(m, q, G); paladin(m, q, G); return m

if __name__ == '__main__': os.makedirs(os.path.dirname(os.path.abspath(SAL)), exist_ok=True); escribir(construir(), os.path.abspath(SAL))
