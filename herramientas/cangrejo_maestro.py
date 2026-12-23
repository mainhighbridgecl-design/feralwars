"""Cangrejo gigante, el maestro del Cangrejo boxeador (Paso del Oeste y los dos puertos).

Quién es: el campeón que nunca perdió. Es el mismo cangrejo (cangrejo.py), con cuarenta años más encima: enorme, panzón, de color vino, con la
barba y los bigotes blancos hasta el cinturón, cejas de viejo, moño de maestro, guantes de cuero café de los de antes y el cinturón de campeón de
verdad, el que su alumno solo tiene de juguete. En el caparazón ya no le caben los nocauts: la grieta de su única pelea difícil está pegada con
oro, y le crecieron picorocos.

No cambia ni un hueso del alumno, así que sirven sus mismos golpes. Lo que suma: Barba, Barba1, BigoteD/I, Bigote2D/I y Mono (cuelgan, con
inercia). Mide lo mismo que él; en el juego se agranda con "escala".

Uso: python3 herramientas/cangrejo_maestro.py [salida.glb [Clip,Clip]]   (por defecto arte3d/pruebas/cangrejo/Cangrejo_gigante.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import cinta
import cangrejo as L

RAIZ = L.RAIZ
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

# ------------------------------------------------------------------------------ los colores del viejo
PALETA = dict(
    S0='#b5dccb', S1='#5f9f92', S2='#357069', S3='#234c4d', S4='#0d2328', Q0='#c4d98c', Q1='#7d9f4a',          # caparazón verde mar, con musgo
    B0='#f6ead0', B1='#dcc193', B2='#a27c4d', O0='#e58a72', O1='#ab3032', O2='#7f1f29', O3='#54121e', O4='#2c0913',          # conchitas de hueso; cuerpo color vino
    C0='#ffe2ba', C1='#f3c592', C2='#dc9a65', C3='#a5623d', G0='#c98a4c', G1='#8a5128', G2='#5d351b', G3='#2e180d',          # cara tostada; cuero café
    N0='#4a4658', N1='#23202c', N2='#0f0d15', W0='#f3e7cc', W1='#dac79f', W2='#a89067', A0='#ffe38a', A1='#f2b32c', A2='#b06f10',          # raso negro, cuero gastado y oro
    I0='#e8ffff', I1='#8fdcf2', I2='#3a97c4', I3='#0f3850', OJO='#2a1018', ROJO='#c9922e', ROJO2='#7c5416', CURITA='#ff00ff', CURITA2='#ff00ff')          # ojos claros, cordones dorados; la curita sale (cara)
CANA0, CANA1, CANA2, CANA3 = (rgb(c) for c in ('#ffffff', '#eef2fa', '#cfd9ea', '#94a5c4'))          # canas
PERLA0, PERLA1 = rgb('#fffaf4'), rgb('#e9d8f0')
def paleta():
    for k, c in PALETA.items(): setattr(L, k, rgb(c))
    L.MORADO, L.MORADO2 = L.O1, L.O2; L.AN = .092          # sin ojo en tinta, y la boca cabe entera bajo el bigote

# más panza y más hombro que el alumno
CARNE = [(.500, .150, .120, .110, .000), (.545, .192, .154, .130, .000), (.590, .234, .196, .150, .003), (.632, .290, .248, .164, .008), (.688, .340, .286, .172, .013), (.750, .366, .284, .175, .016), (.812, .380, .250, .173, .019),
         (.868, .378, .214, .168, .023), (.920, .356, .172, .158, .030), (.966, .312, .134, .134, .037), (1.002, .238, .092, .100, .044), (1.018, .140, .052, .060, .050)]

def piel(m, x, h, pz=('Carne',)):
    """Como la del alumno, pero tira tres rayos y se queda con el de más adelante: el que pasa justo por una junta pega en la espalda y abre un hoyo."""
    Q = [q for q in m.pegar(list(pz), [V(x + e, L.BASE_CARA + h + e*.7, 1.0) for e in (0, 8e-4, -1.1e-3)], [-Z]*3, 1.6) if q is not None]
    return max(Q, key=lambda q: q[0][2]) if Q else None

def torso(m):
    m.pieza('Cangrejo', (0, 0, 0)); m.pieza('Cuerpo', (0, L.CADERA_, 0), 'Cangrejo'); m.pieza('Cadera', (0, L.CADERA_, 0), 'Cuerpo'); m.pieza('Torso', (0, L.CINTURA, 0), 'Cadera'); m.pieza('Carne', (0, L.CINTURA, 0), 'Torso')
    color = lambda u, k, c, n: mz(L.O2, L.O1, min(1, max(0, .5 + .5*float(n[1]) + .3*float(n[2]))))
    ys = [q[0] for q in CARNE]; fino = sorted(set(ys + [a + (b - a)*k/3 for a, b in zip(ys[:-2], ys[1:-1]) for k in (1, 2)])); en = lambda y: curva([(q[0], V(q[1], q[2], q[3])) for q in CARNE], y); zc = lambda y: curva([(q[0], q[4]) for q in CARNE], y)
    m.loft([(lambda q: ovalo((0, y, zc(y)), X, Z, q[0], q[1], q[2], n=46, p=2.3))(en(y)) for y in fino], color, jit=.012, jit_p=0)
    # peto claro, que baja redondo por la panza
    ancho = lambda y: curva([(.545, .120), (.590, .168), (.640, .214), (.700, .252), (.770, .276), (.840, .274), (.905, .240), (.950, .178), (.975, .110), (.988, .030)], y); ys = [.548, .572, .60, .63, .66, .69, .72, .75, .78, .82, .86, .895, .925, .948, .966, .979, .988]; NX = 18; us = [math.sin(math.pi/2*(2*i/NX - 1)*.96)/math.sin(math.pi/2*.96) for i in range(NX + 1)]
    G_ = [[(lambda q: q[0] + q[1]*(.0105 if 0 < i < NX else -.003))(piel(m, u*ancho(y), y - L.BASE_CARA)) for i, u in enumerate(us)] for y in ys]
    pliegues = (.612, .664, .722)          # los pliegues de la panza, que son las placas del cangrejo
    for a in range(len(ys) - 1):
        for i in range(NX):
            q = np.array([G_[a][i], G_[a][i + 1], G_[a + 1][i + 1], G_[a + 1][i]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[2] > 0 else (q[::-1], -nn); y = (ys[a] + ys[a + 1])/2
            m.cara(q, nn, np.clip((L.C2 if i in (0, NX - 1) or a == len(ys) - 2 else mz(L.C2, L.C1, min(1, max(0, .10 + 2.6*(y - .58) + .25*(1 - abs(us[i]))))))*(1 + m.az.uniform(-.012, .012)), 0, 1), 'Pelo')
    for y in pliegues:
        P = [piel(m, x*ancho(y)*.86, y - L.BASE_CARA + .014*x*x) for x in np.linspace(-1, 1, 15)]; m.trazo([(p + n*.004, n) for p, n in P if p is not None], .0072, .0030, mz(L.C3, L.C2, .35), 'Pelo', perfil=lambda u: .25 + .75*math.sin(math.pi*u))
    for x0, y0, x1, y1, w in ((-.262, .800, -.196, .700, .0085), (-.232, .816, -.158, .690, .0100), (-.196, .816, -.132, .706, .0085), (.196, .664, .250, .742, .0090)):          # cicatrices: un zarpazo viejo en la panza
        P = [piel(m, x0 + (x1 - x0)*u + .010*math.sin(math.pi*u), y0 + (y1 - y0)*u - L.BASE_CARA) for u in np.linspace(0, 1, 9)]; P = [q for q in P if q is not None]
        m.loft([ovalo(p + n*.003, uni(np.cross(n, P[min(k + 1, len(P) - 1)][0] - P[max(k - 1, 0)][0])), n, w*f, .0065*f + .001, n=6, p=2) for k, (p, n) in enumerate(P) for f in (.12 + .88*math.sin(math.pi*k/(len(P) - 1)),)], rgb('#ffc7b2'), 'Pelo', jit=.02, jit_p=0)

# ------------------------------------------------------------------------------ el caparazón, con toda su historia
def lomo(m, x, h):
    """Punto del lomo y su normal, mirándolo de atrás."""
    for e in (0, 6e-4, -9e-4, 1.8e-3):
        q = m.pegar(['Caparazon'], [L.CC + V(x + e, h + e*.7, -.8)], [Z], 1.4)[0]
        if q is not None: return q

def picoroco(m, p, n, r, h=None):
    """Picoroco (percebe chileno): un volcancito de placas con la boca oscura."""
    h = r*1.05 if h is None else h; S, N = marco(n, Y); an = lambda z, k, f=0.0: np.array([p + n*z + (S*math.cos(a) + N*math.sin(a))*r*k*(1 + .10*((i + int(f)) % 2)) for i, a in ((i, TAU*(i + .5)/10) for i in range(10))])
    m.loft([an(-r*.30, 1.12), an(h*.10, 1.0), an(h*.62, .74), an(h, .56)], lambda u, k, c, nn: mz(L.W2, L.W0, .25 + .75*(k % 2)) if u < .9 else L.W0, 'Nuez', jit=.05, tapas=(False, False))
    m.loft([an(h, .56), an(h*.92, .40), an(h*.55, .26)], [L.W1, L.S4], hueco=True, tapas=(False, True)); m.mechon(p + n*h*.50 - S*r*.02, uni(n + N*.25), h*.62, r*.20, r*.16, L.B1, L.B0, arriba=N, perfil=((0, .9), (.6, .8), (1, .1)), jit_p=0)

def caparazon(m):
    L.caparazon(m); q = m.piezas['Caparazon']; q['caras'] = [c for c in q['caras'] if c[3] != 'Pelo']          # fuera la cuenta y las curitas del alumno
    m.en('Caparazon')
    # la grieta de su única pelea difícil, pegada con oro
    def grieta(P, w):
        Q = []
        for (x0, h0), (x1, h1) in zip(P[:-1], P[1:]): Q += [(x0 + (x1 - x0)*u, h0 + (h1 - h0)*u) for u in np.linspace(0, 1, 5)[:-1]]
        Q = [lomo(m, *q) for q in Q + [P[-1]]]; Q = [q for q in Q if q is not None]
        Q = [(Q[k][0] + Q[k][1]*.007, Q[k][1]) for k in range(len(Q))]; m.trazo(Q, w*1.15, .0062, lambda u, k, c, n: mz(L.A1, L.A0, .5 + .5*float(n[1])), 'Nuez', perfil=lambda u: 1.0 - .55*u)
    grieta([(.245, .178), (.170, .118), (.186, .060), (.096, .020), (.108, -.040), (.030, -.092)], .0095); grieta([(.170, .118), (.092, .124), (.048, .088)], .0068); grieta([(.096, .020), (.022, .034)], .0060); grieta([(.108, -.040), (.182, -.080), (.196, -.128)], .0062)
    # la cuenta de sus nocauts: de a cinco, por todo el lomo
    n5 = 0
    for cx, ch, g_ in ((-.235, .105, 10), (-.090, .165, 4), (-.255, -.010, 14), (-.115, .055, 6), (-.215, -.118, 20), (-.075, -.050, 8), (-.110, -.160, 14), (.245, .035, -12), (.250, -.055, -18), (.060, -.172, -6), (.075, .190, -5)):
        a = math.radians(g_); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); k = .74
        def palo(d, largo, giro_, alza=0.0):
            q0 = lomo(m, cx + u[0]*d, ch + u[1]*d)
            if q0 is None: return
            p, n = q0; T = uni(V(v[0], v[1], 0)*math.cos(giro_) + V(u[0], u[1], 0)*math.sin(giro_)); T = uni(T - n*np.dot(T, n)); m.caja(p + n*(.0055 + alza), uni(np.cross(T, n)), T, n, (.0056*k, largo*k, .0032), L.W0, b=.5, jit=.03)
        for i in range(4): palo((-.054 + .036*i)*k, .040 - .003*(i % 2), .05*((i*5) % 3 - 1))
        palo(0, .086, 1.02, .0050); n5 += 1
    m.cuenta = n5*5
    # picorocos en los hombros y en el borde, y musgo que cuelga
    for x, h, r in ((-.318, .118, .034), (-.352, .062, .026), (-.286, .160, .022), (.330, .092, .030), (.300, .148, .022), (.356, .030, .020), (-.020, -.225, .022), (.030, -.236, .017)):
        q0 = lomo(m, x, h)
        if q0 is not None: picoroco(m, q0[0] + q0[1]*.004, uni(q0[1] + V(np.sign(x)*.35, .20, 0)), r)
    for i in range(9):
        v = .70 + .60*i/8; p = L.contorno(v, .985, .030); m.mechon(p, uni(V(.10*math.sin(i*2.3), -1, -.18)), .050 + .026*((i*3) % 4)/3, .013, .005, L.S2, L.Q1 if i % 2 else L.Q0, arriba=-Z, dobla=V(0, 0, .05), perfil=((0, .8), (.45, 1.0), (1, .15)), jit_p=.05)

# ------------------------------------------------------------------------------ cara
def cara(m):
    m.pieza('Carne', (0, L.CINTURA, 0), 'Torso') if 'Carne' not in m.piezas else m.en('Carne'); q = m.piezas['Carne']; n0 = len(q['caras']); L.cara(m)
    def sobra(c):          # la curita y la nariz rota del alumno
        x = np.mean(c[0], 0); k = c[2]; return (k[0] > .75 and k[1] < .1 and k[2] > .75) or (abs(x[0]) < .075 and .865 < x[1] < .965 and k[0] > 2.6*k[1])
    q['caras'] = q['caras'][:n0] + [c for c in q['caras'][n0:] if not sobra(c)]
    m.en('Mandibula'); m.piezas['Mandibula']['caras'] = []; Q = []          # mentón chico: lo tapa la barba
    for x in np.linspace(-.128, .128, 11): t = abs(x)/.128; a, n = piel(m, x, -.128 + .058*t**2.2); r = 1 - .55*t**2.2; T = uni(np.cross(L.UP, n)); T = T if T[0] > 0 else -T; c = a + n*.004*r; Q.append(np.array([c + (L.UP*math.sin(w)*.030 + n*math.cos(w)*.030)*r for w in (TAU*(k + .5)/8 for k in range(8))]))
    m.loft(Q, lambda u, k, c, n: mz(L.C2, L.C1, min(1, max(0, .6 + .5*float(n[1])))), jit=.02)
    m.en('Carne'); p, n = piel(m, 0, -.004); n = uni(n + Y*.05); U = uni(Y - n*np.dot(Y, n)); S = np.cross(U, n)          # nariz de papa, colorada
    def bola_(c, a, b, h, tono): m.loft([ovalo(c + n*h*math.sin(t), S, U, a*math.cos(t), b*math.cos(t), n=14, p=2) for t in np.radians((-38, -12, 12, 34, 54, 72, 84))], lambda u, k, x, nn: mz(tono[0], tono[1], min(1, max(0, .42 + .58*float(nn[1]) + .18*float(nn[2])))), 'Pelo', jit=.012, jit_p=0)
    for t in (1, -1): bola_(p + S*t*.044 - U*.010 + n*.008, .030, .026, .034, (L.O2, mz(L.O1, L.O0, .35)))
    bola_(p + n*.022 + U*.004, .052, .044, .050, (L.O1, mz(L.O0, rgb('#ffb8a0'), .35)))
    for t in (1, -1):          # cachetes colorados
        c, nn = piel(m, t*.150, .010); U2 = uni(Y - nn*np.dot(Y, nn)); S2 = np.cross(U2, nn); m.gema(c - nn*.001, nn, .040, .0045, mz(L.C1, rgb('#f0705a'), .42), 'Pelo', n=11, h2=.002, arriba=U2)
        P = [piel(m, t*(.196 + .016*math.sin(math.pi*u)), .934 - .110*u - L.BASE_CARA) for u in np.linspace(0, 1, 7)]; m.trazo([(a + b*.004, b) for a, b in P if a is not None], .0052, .0022, mz(L.C3, L.C2, .3), 'Pelo', perfil=lambda u: math.sin(math.pi*u))          # arruga del cachete

def ojos(m):
    """Los del alumno, sin el ojo en tinta y con ojeras de viejo."""
    L.ojos(m)
    for l, s in (('D', 1), ('I', -1)):
        q = m.ojo[l]; c, e, S, N = q['c'], q['e'], q['S'], q['N']; b = m.piezas['Bajo' + l]; b['caras'] = [[k[0], k[1], np.clip(mz(L.O1, L.C2, .30)*(1 + .06*((i % 3) - 1)), 0, 1), *k[3:]] for i, k in enumerate(b['caras'])]
        pt = lambda a, g, r: c + (e*math.cos(math.radians(a)) + (S*math.cos(math.radians(g)) + N*math.sin(math.radians(g)))*math.sin(math.radians(a)))*L.RO*r
        m.en('Ojo' + l)
        for a, r, w, k in ((56, 1.085, .0105, .28), (72, 1.100, .0080, .10)): m.tubo([pt(a, g, r) for g in np.linspace(-158, -22, 11)], [w*f for f in (.25, .6, .85, 1, 1.05, 1.08, 1.05, 1, .85, .6, .25)], mz(L.O2, L.C2, k), n=6, jit=.02, jit_p=0)

# ------------------------------------------------------------------------------ canas
def mecha(m, P, w, t, c0, c1, frente, perfil=((0, .62), (.28, 1.0), (.62, .80), (.86, .44), (1, .04)), jit=.03):
    """Un mechón ancho que sigue una línea de puntos, con la quilla mirando hacia `frente`."""
    P = [np.asarray(p, float) for p in P]; K = [(i/(len(P) - 1), p) for i, p in enumerate(P)]; us = sorted({u for u, _ in perfil} | {k/8 for k in range(9)}); pt = lambda u: curva(K, min(1, max(0, u))); secs = []
    for u in us:
        p, d = pt(u), uni(pt(u + .05) - pt(u - .05)); S = np.cross(np.asarray(frente, float), d); S = uni(S); N = uni(np.cross(d, S)); f = float(curva([(a, b) for a, b in perfil], u)); secs.append(np.array([p + S*w*f, p + S*w*.45*f + N*t*.86*f, p + N*t*f, p - S*w*.45*f + N*t*.72*f, p - S*w*f, p - N*t*.40*f]))
    m.loft(secs, lambda u, k, c, n: np.asarray(mz(c0, c1, u))*(1.0 if k in (1, 2) else .955 if k in (0, 3) else .86), 'Pelo', (True, False), jit, .02)

ANILLO = .664          # donde se amarra la barba
def barba(m):
    """Mechones anchos que nacen en la mandíbula y se juntan todos en un anillo de oro. Barba sigue al mentón; Barba1 es la punta, que se mece más."""
    zc = lambda y: float(curva([(.50, .344), (.56, .352), (.62, .358), (.68, .360), (.73, .354), (.78, .338), (.82, .310), (.86, .272)], y)); ancho = lambda f: float(curva([(0, .94), (.18, 1.0), (.42, .90), (.68, .60), (.88, .32), (1, .22)], f))
    m.pieza('Barba', (0, .805, .225), 'Mandibula'); m.pieza('Barba1', (0, ANILLO + .024, zc(ANILLO) - .010), 'Barba'); m.en('Barba')
    def linea(u, y0, y1, dz, ab=.166, n=9):
        o = []
        for k in range(n): f = k/(n - 1); y = y0 + (y1 - y0)*f; o.append(V(u*ab*ancho(f), y, zc(y) + dz*(1 - .55*f) - .125*abs(u)**2.1*(1 - f)**.9))
        return o
    for i, u in enumerate((-1, -.74, -.47, -.19, .19, .47, .74, 1)): mecha(m, linea(u, .862 - .022*abs(u), ANILLO - .004, .000), .036 - .006*abs(u), .021, CANA2, mz(CANA0, CANA1, i % 2), Z, ((0, .70), (.22, 1.0), (.55, .82), (.85, .52), (1, .42)))
    for i, u in enumerate((-.62, -.33, 0, .33, .62)): mecha(m, linea(u, .866 - .010*abs(u), ANILLO + .004, .020), .029, .019, CANA1, mz(CANA0, CANA1, .4*(i % 2)), Z, ((0, .70), (.22, 1.0), (.55, .80), (.85, .44), (1, .34)))
    for t in (1, -1):          # dos mechas sueltas a cada lado
        mecha(m, [V(t*.150, .846, .232), V(t*.174, .800, .270), V(t*.174, .752, .300), V(t*.158, .706, .316), V(t*.150, .668, .328)], .024, .015, CANA2, CANA0, uni(Z + X*t*.4), ((0, .7), (.35, 1.0), (.7, .62), (1, .05)))
    m.en('Barba1'); c = V(0, ANILLO, zc(ANILLO) - .004)          # el anillo, con su perla, y la punta
    m.loft([ovalo(c + Y*y, X, Z, rx_, rz_, n=14, p=2.1) for y, rx_, rz_ in ((.025, .044, .034), (.023, .053, .042), (.000, .057, .046), (-.023, .052, .041), (-.025, .043, .033))], lambda u, k, q, n: mz(L.A2, L.A0, min(1, max(0, .45 + .55*float(n[2]) + .25*float(n[1])))), 'Nuez', jit=.03)
    m.gema(c + Z*.044, Z, .0175, .012, PERLA0, 'Nuez', n=9, h2=.004)
    for u, la in ((-.9, .066), (.9, .066), (-.45, .084), (.45, .084), (0, .098)): mecha(m, [c - Y*.018 + X*u*.028, c - Y*(.018 + la*.45) + X*u*.050 + Z*.008*(1 - abs(u)), c - Y*(.018 + la) + X*u*.026], .023, .018, CANA1, CANA0, Z, ((0, .75), (.4, 1), (1, .05)))

def bigotes(m):
    """Bigotes largos: nacen bajo la nariz, tapan la boca y cuelgan a los lados de la barba."""
    for l, s in (('D', 1), ('I', -1)):
        e = V(s, 1, 1); m.pieza('Bigote' + l, V(.016, .880, .245)*e, 'Carne'); f = uni(Z + X*s*.25)
        for P, w in (([(.004, .882, .258), (.052, .886, .274), (.106, .872, .284), (.153, .836, .298), (.183, .776, .312)], .037), ([(.004, .866, .272), (.046, .860, .296), (.092, .842, .312), (.132, .806, .324), (.156, .756, .334)], .031)): mecha(m, [V(*q)*e for q in P], w, .020, CANA1, CANA0, f, ((0, .55), (.35, 1.0), (.8, .84), (1, .60)))
        m.pieza('Bigote2' + l, V(.172, .790, .310)*e, 'Bigote' + l)
        for P, w in (([(.176, .806, .308), (.194, .750, .318), (.202, .686, .328), (.196, .616, .330), (.176, .540, .322)], .027), ([(.146, .786, .326), (.164, .732, .338), (.168, .676, .344), (.158, .626, .340)], .021)): mecha(m, [V(*q)*e for q in P], w, .015, CANA1, CANA0, f, ((0, .85), (.3, 1.0), (.7, .62), (1, .05)))

def cejas(m):
    """Cejas de viejo: tupidas, blancas y con la punta caída, tan largas que se salen del ojo."""
    for l, s in (('D', 1), ('I', -1)):
        q = m.ojo[l]; p = m.piezas['Ceja' + l]; p['caras'] = []; m.en('Ceja' + l); c, nc, alt = q['c'], q['ceja'], q['alt']; S = q['S']; b2 = c + nc*(L.RO*1.150); lad = uni(S*s - nc*np.dot(S*s, nc))
        pt = lambda x: b2 + lad*x + alt*(.014*math.cos(x/.070*1.35) - .004) - nc*(5.0*x*x)
        m.loft([ovalo(pt(x), uni(np.cross(nc, uni(pt(x + .01) - pt(x - .01)))), nc, r, r*.72, n=8, p=2.2) for x, r in ((-.062, .006), (-.050, .014), (-.022, .0185), (.010, .0190), (.042, .0170), (.066, .0100))], lambda u, k, x, n: mz(CANA2, CANA0, min(1, max(0, .45 + .6*float(n[1])))), jit=.03)
        for x, an_, la, w in ((-.050, 92, .036, .0120), (-.032, 72, .046, .0135), (-.012, 56, .054, .0140), (.010, 40, .060, .0145), (.030, 24, .066, .0145)):
            a = math.radians(an_); d = uni(lad*math.cos(a) + alt*math.sin(a) + nc*.30); m.mechon(pt(x) - d*.010 + nc*.006, d, la, w, .0100, CANA2, CANA0, arriba=nc, dobla=lad*.30 - alt*.15, perfil=((0, .8), (.35, 1.0), (.75, .6), (1, .06)), jit_p=.02)
        P = [pt(.048), pt(.066) + lad*.020 + alt*.004, pt(.066) + lad*.060 - alt*.012, pt(.066) + lad*.084 - alt*.056, pt(.066) + lad*.082 - alt*.112]; mecha(m, P, .0165, .0115, CANA1, CANA0, nc, ((0, .85), (.35, 1.0), (.7, .66), (1, .05)))          # la punta larga, que cuelga por fuera
        P = [pt(.040) + alt*.004, pt(.062) + lad*.020 + alt*.018, pt(.062) + lad*.056 + alt*.010, pt(.062) + lad*.082 - alt*.024]; mecha(m, P, .0135, .0100, CANA2, CANA0, nc, ((0, .85), (.35, 1.0), (.7, .60), (1, .05)))

def mono(m):
    """El moño de maestro, entre las dos antenas, con su cordón dorado."""
    o = V(0, 1.028, .032); m.pieza('Mono', o, 'Torso'); an = lambda y, r, dz=0.0, n=12: ovalo(o + Y*y + Z*dz, X, Z, r, r, n=n, p=2.1)
    m.loft([an(-.030, .070, .004), an(-.012, .066, .004), an(.006, .040)], lambda u, k, c, n: mz(CANA2, CANA1, (k % 2)*.8), jit=.03, tapas=(False, False))          # el pelo tirante
    m.loft([an(.000, .026), an(.006, .034), an(.018, .034), an(.024, .026)], [L.A1, L.A0, L.A1], 'Nuez', jit=.03)          # cordón
    m.loft([an(.020, .024), an(.034, .046), an(.058, .056), an(.082, .046), an(.098, .024)], lambda u, k, c, n: mz(CANA2, CANA0, min(1, max(0, .45 + .55*float(n[1]) + .12*(k % 2)))), jit=.03)
    for i in range(5): a = TAU*i/5 + .3; d = V(math.sin(a)*.55, .9, math.cos(a)*.40 - .25); m.mechon(o + Y*.084 + V(math.sin(a), 0, math.cos(a))*.012, uni(d), .042 + .012*(i % 2), .0120, .0085, CANA1, CANA0, arriba=uni(V(math.sin(a), .1, math.cos(a))), dobla=V(0, -.25, -.10), perfil=((0, .9), (.5, 1.0), (1, .08)), jit_p=.02)
    for t in (1, -1): m.tubo([o + V(t*.018, .012, -.030), o + V(t*.040, .010, -.056), o + V(t*.052, -.030, -.072), o + V(t*.050, -.066, -.078)], [.0052, .0050, .0048, .0044], [L.A1, L.A0], 'Nuez', n=5, jit=0)

# ------------------------------------------------------------------------------ el cinturón de campeón, el de verdad
def cinturon(m):
    m.en('Elastico'); q = m.piezas['Elastico']; q['caras'] = []; ab = lambda y, e, n=44: ovalo(V(0, y, .006), X, Z, .2300 + e, .1960 + e, n=n, p=2.15)
    m.loft([ab(.530, .004), ab(.532, .014), ab(.572, .017), ab(.612, .014), ab(.614, .004)], lambda u, k, c, n: mz(L.N2, mz(L.G3, L.N1, .5), .35 + .5*max(0, float(n[1])) + .25*(k % 2)), 'Nuez', jit=.03, jit_p=0)          # correa de cuero negro
    for y in (.5385, .6055): m.tubo([V(math.cos(t)*.2475, y, .006 + math.sin(t)*.2135) for t in np.linspace(0, TAU, 37)], [.0042]*37, L.A1, 'Nuez', n=5, tapas=(False, False), jit=0)
    sale = lambda x, y=.572: next(q for q in (m.pegar(['Elastico'], [V(x + e, y + e*.6, 1.0)], [-Z], 1.4)[0] for e in (0, 7e-4, -9e-4, 2e-3)) if q is not None)          # un rayo justo en la junta pasa de largo
    def placa(x, rx_, ry_, y=.572, k=1.0, puntas=0):
        p, n = sale(x, y); n = uni(n*V(1, .2, 1) + Y*.12); U = uni(Y - n*np.dot(Y, n)); S = np.cross(U, n); bor = lambda e, z, N=28: np.array([p + n*z + S*math.cos(a)*rx_*e*(1 + .055*math.cos(puntas*a)) + U*math.sin(a)*ry_*e*(1 + .055*math.cos(puntas*a)) for a in (TAU*(i + .5)/N for i in range(N))])
        m.loft([bor(1.00, -.006), bor(1.02, .008), bor(.97, .017), bor(.90, .018), bor(.86, .0125), bor(.80, .0125)], lambda u, i, c, nn: mz(L.A2, L.A0, min(1, max(0, .35 + .55*float(np.dot(nn, uni(Y + Z*.6)))))) if u < .72 else L.A2, 'Nuez', jit=.04)
        for i in range(int(16*k)): a = TAU*i/int(16*k); m.gema(p + n*.0175 + S*math.cos(a)*rx_*.935 + U*math.sin(a)*ry_*.935, n, .0062*k, .0050*k, L.A0, 'Nuez', n=6, h2=.001)
        return p, n, S, U
    p, n, S, U = placa(0, .138, .080, .556, puntas=6)          # la grande: dos pinzas que sostienen una perla
    m.loft([ovalo(p + n*z, S, U, .034*k, .034*k, n=14, p=2) for z, k in ((.010, .85), (.018, 1.0), (.032, .92), (.043, .66), (.049, .30))], lambda u, k, c, nn: mz(PERLA1, PERLA0, min(1, max(0, .4 + .7*float(np.dot(nn, uni(Y + Z)))))), 'Nuez', jit=.02)
    for t in (1, -1):
        c = p + n*.016 + S*t*.052 - U*.010; m.tubo([c - S*t*.004 - U*.034, c + S*t*.016 - U*.014, c + S*t*.012 + U*.012], [.0062, .0082, .0100], [L.ROJO2, L.O2], 'Nuez', n=7, jit=.03); b = c + S*t*.012 + U*.012
        for d, la, g_ in ((uni(-S*t*.75 + U*.9), .040, S*t*.35), (uni(-S*t*.05 + U), .046, -S*t*.55)): m.mechon(b, d, la, .0098, .0075, L.O2, L.O1, arriba=n, dobla=g_, mat='Nuez', perfil=((0, .85), (.4, 1.15), (1, .10)), jit_p=0)
    for t in (1, -1):
        for x, r in ((.158, .030),): q0, n0, S0, U0 = placa(t*x, r, .036, k=.6); m.gema(q0 + n0*.013, n0, .0135, .009, rgb('#3fb8a0'), 'Nuez', n=8, h2=.003)

ETAPAS = [L.materiales, torso, caparazon, cara, ojos, L.brazos, L.patitas, L.piernas, L.short, cinturon, barba, bigotes, cejas, mono]
def construir():
    paleta(); antes = L.ETAPAS, L.piel; L.ETAPAS, L.piel = ETAPAS, piel
    try: m = L.construir()
    finally: L.ETAPAS, L.piel = antes
    m.piezas['Protector']['caras'] = []; m.nombre = 'Cangrejo_gigante'          # el maestro ya no usa protector bucal
    m.pieza('FxMoco', (0, 0, 0), 'Cangrejo', escala=.002); al = np.radians(np.linspace(-88, 88, 9)); an = lambda a: ovalo(V(0, .090*math.sin(a), 0), X, Z, .090*math.cos(a), .090*math.cos(a), n=14, p=2)          # la burbuja de cuando se duerme
    m.loft([an(a) for a in al], lambda u, k, c, n: mz(rgb('#8fd3f2'), rgb('#ffffff'), min(1, max(0, .35 + .5*float(n[1]) + .75*(1 - abs(float(n[2])))**2))), 'Pelo', jit=0, jit_p=0); m.gema(V(-.034, .040, .068), uni(V(-.45, .55, 1)), .022, .006, L.BLANCO, 'Brillo', n=8); m.gema(V(.030, -.034, .074), uni(V(.4, -.4, 1)), .010, .003, L.BLANCO, 'Brillo', n=6)
    return m

if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cangrejo/Cangrejo_gigante.glb'); os.makedirs(os.path.dirname(sal), exist_ok=True); m = construir(); m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith('Fx')])
    import cangrejo_maestro_clips; cangrejo_maestro_clips.animar(m, set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None); print(m.escribir(sal))
