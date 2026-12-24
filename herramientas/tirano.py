"""Cocodrilo tirano (jefe del Pantano Pulga, Nv 19), hecho desde cero como personaje con el estilo del Ratón ladrón, la Gaviota y la Cabra.

Quién es: se coronó solo y nadie votó. Todo lo que lleva lo sacó del pantano y lo hizo real a la fuerza: la corona es de lata martillada
con chapitas de bebida por joyas (y adentro, de terciopelo, un hongo rojo con lunares), la capa es de nenúfares gigantes puestos al revés
(por debajo son púrpura, con nervios), el armiño es pelusa de totora, el cetro es un remo con clavos y, colgada del remo, una
jaula de juncos con luciérnagas presas que le alumbran el camino. En la muñeca lleva los collares de un gato y de un perro que no se
arrodillaron, la hebilla es una lata de sardinas y en la nariz tiene el anzuelo del último que quiso pescarlo.

Su chiste propio: dos sapos pajes con gorguera de margarita le llevan la cola en andas. El heraldo (flaco, con gorro de chapita y un
caracol de corneta) lo anuncia; el gordo sirve para todo, hasta de trono. Cuando él cae, los sapos se quedan con la corona y las
luciérnagas se escapan.

Se modela en la pose de reposo a tamaño real, en bloques: +z adelante, y arriba, "D" es +x. Las piezas Fx van escondidas (escala 0.002).

Uso: python3 herramientas/tirano.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/cocodrilo/Cocodrilo_tirano.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, cuerda
from ardilla import vuelta, cinta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Cocodrilo_tirano'

V0, V1, V2, V3, V4, V5 = (rgb(c) for c in ('#bfe060', '#82b843', '#4c8f45', '#2b6a49', '#184a3f', '#0c2d2b'))   # piel: de lima al sol a pantano hondo
C0, C1, C2, C3, C4 = (rgb(c) for c in ('#fbeab0', '#eecf80', '#d8ab58', '#ab7a3c', '#7a522c'))                   # panza y quijada
N0, N1, N2, N3 = (rgb(c) for c in ('#8d55c4', '#6c39a4', '#4d2580', '#321656'))                                  # el revés de los nenúfares: púrpura real
R0, R1 = rgb('#d3a6f0'), rgb('#a56fd8')                                                                          # nervios de la hoja
L0, L1, L2 = (rgb(c) for c in ('#d2f274', '#8fcf4a', '#4f9a3c'))                                                 # borde y derecho de la hoja
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe78c', '#fbbd38', '#cf821c', '#85480f'))                                  # oro de lata
A0, A1, A2, A3 = (rgb(c) for c in ('#f0f4fa', '#bcc6d6', '#7e8a9e', '#475062'))                            # hojalata y acero
W0, W1, W2, W3 = (rgb(c) for c in ('#fffdf3', '#f3ead6', '#d8c8a8', '#6a4326'))                                  # pelusa de totora y sus manchas
H0, H1, H2 = (rgb(c) for c in ('#fffbe8', '#f0dfb4', '#c8a870'))                                                 # dientes y garras
U0, U1, U2 = (rgb(c) for c in ('#5b4a42', '#3a2c2a', '#201716'))                                                 # uñas oscuras
M0, M1, M2, M3 = (rgb(c) for c in ('#dfa766', '#b57a40', '#7f4f27', '#4e2d16'))                                  # madera del remo
P0, P1, P2 = (rgb(c) for c in ('#ff6a55', '#dd2f36', '#981a2c'))                                                 # rojo: hongo, pintura, moño
B0, B1, B2 = (rgb(c) for c in ('#7fb6ff', '#2f6fdc', '#1b3f96'))                                                 # azul
F0, F1, F2 = (rgb(c) for c in ('#ffe3ef', '#ff9cc4', '#e0528f'))                                                 # flor de loto
S0, S1, S2, S3 = (rgb(c) for c in ('#e6d267', '#bda63a', '#86762a', '#5a4e1e'))                                  # sapo heraldo (ocre)
G0, G1, G2, G3 = (rgb(c) for c in ('#c99a78', '#9a6a55', '#6f473f', '#4a2d2c'))                                  # sapo gordo (café rojizo)
Q0, Q1, Q2, Q3 = (rgb(c) for c in ('#a98a5c', '#7d6040', '#573f2a', '#38281b'))                                  # barro
CU0, CU1 = rgb('#b06e40'), rgb('#6f4024')                                                                        # cuero
I0, I1, I2, I3 = (rgb(c) for c in ('#ffe98a', '#ffb224', '#ee5a16', '#5c1408'))                                  # iris: brasa
BLANCO, NEGRO, OJO, BOCA, BOCA2, LEN0, LEN1 = (rgb(c) for c in ('#fffdf4', '#120c0f', '#0e1a18', '#7c1f35', '#4a0f22', '#f58f94', '#d25f73'))
ESCLERA = rgb('#fff6cf')

HC = V(0, 1.60, .10)                                          # centro de la cabeza
def h_(x, y, z): return HC + V(x, y, z)


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)                  # escamas, tela, madera: lo mate
    m.material('Cuerno', (0.5, 0.5, 0.5), met=0.10, rug=0.5)      # dientes, garras
    m.material('Metal', (0.6, 0.6, 0.6), met=0.55, rug=0.28)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Luz', (0.04, 0.05, 0.01), emis=(0.80, 1.0, 0.16), fuerza=1.35, rug=0.6)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxTajo', (0.03, 0.04, 0.02), emis=(0.72, 0.95, 0.42), fuerza=1.0, rug=0.7)
    m.material('Barro', (0.5, 0.5, 0.5), met=0.10, rug=0.35)      # mojado: brilla un poco


# ------------------------------------------------------------------------------ ayudas de forma
def clava(C, y):
    """Valores de una lista de secciones (y, a, b, c...) a la altura y, sin quiebres."""
    return [curva([(q[0], q[i]) for q in C], y) for i in range(1, len(C[0]))]

def sup(C, y, a, fuera=0.0, p=2.3):
    """Punto y normal sobre el volumen de secciones C = (y, ancho, adelante, atrás, z); a = 0 adelante, + hacia D."""
    def pt(y, a):
        w, f, b, z = clava(C, y); s, c = math.sin(a), math.cos(a); return V(math.copysign(abs(s)**(2/p), s)*w, y, z + math.copysign(abs(c)**(2/p), c)*(f if c >= 0 else b))
    q = pt(y, a); n = uni(np.cross(pt(y, a + .03) - pt(y, a - .03), pt(y + .01, a) - pt(y - .01, a))); o = V(math.sin(a), 0, math.cos(a)); n = n if np.dot(n, o) > 0 else -n
    return q + n*fuera, n

def faja(m, C, y0, y1, a0, a1, cols, alto=.034, n=9, curva_=.0):
    """Placa ancha de la panza: una faja que sigue el cuerpo, con el borde de abajo salido (monta sobre la siguiente)."""
    secs = []
    for i in range(n + 1):
        a = a0 + (a1 - a0)*i/n; e = abs(2*i/n - 1); k = 1 - .75*e**5; dy = curva_*e*e; h = y1 - y0
        g = lambda t, f: sup(C, y0 + dy + h*t, a, f)[0]
        secs.append(np.array([g(1.02, -.004), g(.92, alto*.30*k), g(.50, alto*.78*k), g(.10, alto*k), g(-.02, alto*.62*k), g(.0, -.006)]))
    m.loft(secs, lambda u, k, c, nn: cols[2] if k in (3, 4) else (cols[0] if k == 1 else mz(cols[0], cols[1], .55)), jit=.03, jit_p=.03)

def escudo(m, p, n, d, L, w, h, c0, c1, mat='Pelo'):
    """Escama con quilla: base alargada pegada a la piel y un filo que sube hacia atrás (d)."""
    p, n = np.asarray(p, float), uni(n); d = uni(np.asarray(d, float) - n*np.dot(d, n)); s = np.cross(n, d); b = p - n*h*.25
    A, B, C_, D = b - d*L*.5, b + s*w*.5 + d*L*.02, b + d*L*.5, b - s*w*.5 + d*L*.02; T1, T2 = p + n*h*.55 - d*L*.12, p + n*h + d*L*.30
    for q, c in (((A, B, T1), c0), ((B, T2, T1), c0), ((B, C_, T2), c1), ((D, A, T1), c0), ((D, T1, T2), c0), ((C_, D, T2), c1)):
        q = np.array(q); nn = np.cross(q[1] - q[0], q[2] - q[0]); a = np.linalg.norm(nn)
        if a < 1e-10: continue
        nn /= a
        if np.dot(nn, q.mean(0) - (b - n*h)) < 0: q, nn = q[::-1], -nn
        m.cara(q, nn, np.clip(np.asarray(c)*(1 + m.az.uniform(-.06, .06)), 0, 1), mat)

def colmillo(m, p, d, L, r, dobla=(0, 0, 0), cols=(H1, H0), mat='Cuerno', n=6):
    p, d, g = np.asarray(p, float), uni(d), np.asarray(dobla, float); P = [p + (d*u + g*u*u)*L for u in (-.12, .22, .55, .82, 1.0)]
    m.tubo(P, [r*.95, r, r*.74, r*.40, r*.06], [cols[0], cols[1]], mat, n=n, jit=.02, jit_p=.03)

def caparazon(m, c, eje, R, h, filas, cols, n=16, arriba=Y, mat='Pelo', p=2.0, hondo=0.0):
    """Cúpula facetada (sombrero de hongo, tapa de ojo): filas = [(altura 0..1, radio 0..1)]."""
    S, N = marco(eje, arriba); e = uni(eje); m.loft([ovalo(np.asarray(c, float) + e*h*y, S, N, R*r, R*r, n=n, p=p) for y, r in filas], cols, mat, jit=.03)

def chapita(m, c, eje, r, col, col2, arriba=Y, dibujo=None, mat='Metal'):
    """Tapa de botella vista de frente: disco con el borde dentado y un dibujo en el medio."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); n = 18
    q = lambda z, f, d=0.0: np.array([c + e*z*r + (S*math.cos(a) + N*math.sin(a))*r*(f + (d if k % 2 else 0)) for k, a in enumerate(TAU*(k + .5)/n for k in range(n))])
    m.loft([q(-.34, .98, .14), q(-.10, .94, .06), q(.10, .86), q(.18, .74), q(.13, .62)], lambda u, k, cc, nn: col if u < .62 else mz(col, BLANCO, .25), mat, jit=.03, jit_p=0)
    m.gema(c + e*r*.135, e, r*.60, r*.02, col2, 'Pelo', n=12, h2=.001, arriba=N)
    o = c + e*r*.165
    if dibujo == 'corona':
        for x, h in ((-.26, .22), (0, .34), (.26, .22)): m.caja(o + S*x*r + N*(-.12 + h*.5)*r, S, N, e, (r*.10, r*h*.62, r*.02), col, 'Pelo', b=.2, jit=0)
        m.caja(o - N*.20*r, S, N, e, (r*.36, r*.09, r*.02), col, 'Pelo', b=.2, jit=0)
    elif dibujo == 'pez':
        m.gema(o - S*.06*r, e, r*.30, r*.03, col, 'Pelo', n=8, h2=.001, arriba=N, aplana=.62); m.gema(o + S*.32*r, e, r*.17, r*.03, col, 'Pelo', n=3, h2=.001, arriba=N)
    elif dibujo == 'huella':
        m.gema(o - N*.12*r, e, r*.22, r*.03, col, 'Pelo', n=7, h2=.001, arriba=N, aplana=.8)
        for a in (-.75, -.25, .25, .75): m.gema(o + (S*math.sin(a) + N*math.cos(a))*r*.34 - N*.04*r, e, r*.09, r*.03, col, 'Pelo', n=6, h2=.001, arriba=N)
    elif dibujo == 'estrella':
        for k in range(5): a = TAU*k/5; d = S*math.sin(a) + N*math.cos(a); m.mechon(o, d, r*.44, r*.13, r*.03, col, col, arriba=e, perfil=((0, 1), (.4, .62), (1, 0)), jit=0, jit_p=0)
    elif dibujo == 'gota': m.gema(o - N*.08*r, e, r*.24, r*.03, col, 'Pelo', n=9, h2=.001, arriba=N); m.mechon(o, N, r*.42, r*.20, r*.03, col, col, arriba=e, perfil=((0, 1), (1, 0)), jit=0, jit_p=0)

def loto(m, c, eje, R, arriba=Y):
    """Flor de loto: tres rondas de pétalos y el botón de oro."""
    S, N = marco(eje, arriba); e = uni(eje); c = np.asarray(c, float)
    for f, (k, alza, L, w) in enumerate(((9, .30, 1.0, .30), (8, .85, .84, .27), (6, 1.9, .62, .22))):
        for i in range(k):
            a = TAU*(i + .5*(f % 2))/k; o = S*math.cos(a) + N*math.sin(a); d = uni(o + e*alza); m.mechon(c + o*R*.10 + e*R*.05*f, d, R*L, R*w, R*.07, mz(F2, F1, .35*f), mz(F1, F0, .5 + .25*f), arriba=uni(e - o*alza*.6), dobla=e*.16, perfil=((0, .45), (.42, 1.0), (.78, .72), (1, 0)), jit_p=.05)
    bola(m, c + e*R*.20, (R*.17, R*.12, R*.17), O1, eje=e, n=8)
    for i in range(8): a = TAU*i/8; o = S*math.cos(a) + N*math.sin(a); m.gema(c + e*R*.30 + o*R*.12, e, R*.035, R*.05, O0, 'Pelo', n=4)

def nenufar(m, c, n, arriba, R, muesca=-math.pi/2, k=20, fondo=.10, tono=0.0):
    """Hoja de nenúfar gigante vista por el revés (hacia n): vino con nervios dorados y el borde lima levantado; por el otro lado, verde."""
    n = uni(n); S, N = marco(n, arriba); c = np.asarray(c, float); g0 = .27
    A = [muesca + g0 + (TAU - 2*g0)*i/k for i in range(k + 1)]; on = lambda i, a: 1 + .028*math.sin(a*5 + tono*9)
    pt = lambda a, r, z: c + (S*math.cos(a) + N*math.sin(a))*R*r + n*R*z
    base = 1 + m.az.uniform(-.05, .05)
    def cara(q, col, hacia):
        q = np.array(q); nn = Modelo._normal(q); a = np.linalg.norm(nn)
        if a < 1e-10: return
        nn /= a
        if np.dot(nn, hacia) < 0: q, nn = q[::-1], -nn
        m.cara(q, nn, np.clip(np.asarray(col)*base*(1 + m.az.uniform(-.045, .045)), 0, 1), 'Pelo')
    z = lambda r: -fondo*(1 - r*r)*0 + fondo*(1 - r*r)          # abombada hacia afuera
    RR = (0.0, .36, .70, .96); esp = .035
    for i in range(k):
        a, b = A[i], A[i + 1]; f0, f1 = on(i, a), on(i + 1, b)
        for j in range(3):
            r0, r1 = RR[j], RR[j + 1]; ca = mz(mz(N2, N1, .35 + .5*tono), N0, (.0, .16, .42)[j])*(1.03 if i % 2 else .97)
            cara((pt(a, r0*f0, z(r0)), pt(a, r1*f0, z(r1)), pt(b, r1*f1, z(r1)), pt(b, r0*f1, z(r0))) if j else (pt(a, 0, z(0)), pt(a, r1*f0, z(r1)), pt(b, r1*f1, z(r1))), ca, n)
            cara((pt(a, r0*f0, z(r0) - esp), pt(a, r1*f0, z(r1) - esp), pt(b, r1*f1, z(r1) - esp), pt(b, r0*f1, z(r0) - esp)) if j else (pt(a, 0, z(0) - esp), pt(a, r1*f0, z(r1) - esp), pt(b, r1*f1, z(r1) - esp)), mz(N3, N2, .10 + .22*j), -n)
        # borde levantado, lima
        e0 = lambda a, f: (pt(a, .95*f, z(.95) + .004), pt(a, 1.00*f, .075), pt(a, 1.045*f, .070), pt(a, 1.01*f, -.035), pt(a, .95*f, -.03))
        p, q = e0(a, f0), e0(b, f1)
        for w in range(5): cara((p[w], p[(w + 1) % 5], q[(w + 1) % 5], q[w]), (L1, L0, L1, N2, N2)[w], (p[w] + p[(w + 1) % 5])/2 - sum(p)/5)
    for a in (A[0], A[-1]): cara((pt(a, 0, z(0)), pt(a, .96, z(.96)), pt(a, .96, -.03), pt(a, 0, z(0) - esp)), L1, V(0, 0, 0) + (S*math.sin(a) - N*math.cos(a))*(1 if a == A[0] else -1))
    nv = 7; T_ = (TAU - 2*g0)/nv          # nervios que se abren en horqueta, con espinitas
    for i in range(nv):
        a = muesca + g0 + T_*(i + .5); m.tubo([pt(a, r, z(r) + .010) for r in (.03, .24, .50)], [R*.024, R*.020, R*.015], [R1, R1], n=4, aplana=.7, arriba=n, jit=.03)
        for sg in (1, -1): m.tubo([pt(a, .49, z(.49) + .010), pt(a + sg*T_*.16, .72, z(.72) + .010), pt(a + sg*T_*.27, .94, z(.94) + .008)], [R*.014, R*.010, R*.004], [R1, R0], n=4, aplana=.7, arriba=n, jit=.03)
        m.gema(pt(a, .50, z(.50) + .030), n, R*.022, R*.05, R0, 'Pelo', n=4, h2=.002)
    m.gema(c + n*R*(fondo + .02), n, R*.07, R*.04, R0, 'Pelo', n=8, h2=.004, arriba=N)


# ------------------------------------------------------------------------------ tronco
#          y     ancho adelante atrás  z
CADERA = [(.33, .17, .15, .16, -.02), (.38, .32, .30, .30, -.01), (.48, .450, .45, .41, .00), (.62, .520, .54, .47, .02), (.76, .530, .565, .47, .035), (.90, .500, .52, .44, .04), (1.02, .440, .44, .40, .035), (1.12, .33, .32, .32, .02)]
PECHO = [(.88, .30, .30, .28, .02), (.98, .425, .42, .385, .025), (1.10, .470, .435, .405, .02), (1.21, .462, .395, .390, .01), (1.31, .385, .320, .335, .00), (1.40, .27, .235, .25, .00)]

def color_tronco(u, k, c, n):
    if n[1] < -.6: return mz(C3, V3, .5)
    a = min(1, max(0, (c[1] - .35)/.95)); g = mz(mz(V3, V2, a), V1, .35*max(0, n[1]) + .15*a)
    return mz(g, V4, .55) if n[2] < -.80 and abs(c[0]) < .16 else g

def tronco(m):
    m.pieza('Coco', (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), 'Coco')
    m.pieza('Cadera', (0, .60, -.04), 'Cuerpo'); m.pieza('Panza', (0, .60, -.04), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=18, p=2.3) for y, w, f, b, z in CADERA], color_tronco)
    m.pieza('Pecho', (0, .96, -.02), 'Cadera'); m.pieza('Torso', (0, .96, -.02), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=18, p=2.3) for y, w, f, b, z in PECHO], color_tronco)
    # la pechera de placas: siete fajas crema que montan una sobre otra, más anchas en la panza
    m.en('Panza')
    for y0, y1, a in ((.405, .515, .62), (.505, .625, .82), (.612, .735, .93), (.722, .848, .95), (.835, .955, .92), (.940, 1.050, .84)): faja(m, CADERA, y0, y1, -a, a, (C0, C1, C3), .036, 10, .02)
    m.en('Torso')
    for y0, y1, a in ((1.030, 1.140, .78), (1.125, 1.225, .68), (1.210, 1.300, .56)): faja(m, PECHO, y0, y1, -a, a, (C0, C1, C3), .036, 9, .015)
    m.en('Panza'); o, n = sup(CADERA, .690, 0.0, .040)          # ombligo con hilacha: el detalle poco real
    m.gema(o, n, .026, .006, C4, 'Pelo', n=8, h2=.02, arriba=Y, aplana=.7)
    for s in (1, -1):          # escamas del costado, en filas trabadas
        for i, y in enumerate((.50, .61, .72, .83, .94)):
            for j in range(4): a = s*(1.15 + .27*j + .12*(i % 2)); q, n = sup(CADERA, y, a); m.en('Panza'); escudo(m, q, n, V(0, -1, -.25), .115, .092, .024, mz(V2, V1, .55 - .12*j), mz(V3, V2, .5))
        for i, y in enumerate((1.05, 1.16)):
            for j in range(3): a = s*(1.05 + .27*j + .12*(i % 2)); q, n = sup(PECHO, y, a); m.en('Torso'); escudo(m, q, n, V(0, -1, -.25), .105, .084, .022, mz(V2, V1, .6 - .12*j), mz(V3, V2, .5))


# ------------------------------------------------------------------------------ patas cortas y anchas
def piernas(m):
    m.pies = {}
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = V(s*.265, .50, .02), V(s*.350, .310, .150), V(s*.335, .125, .010)
        m.pieza('Muslo' + l, cad, 'Cadera')
        piel = lambda u, k, c, n: mz(V3, V1, min(1, max(0, .42 + .55*n[1] + .15*s*n[0]))) if s*n[0] > -.45 else mz(C2, V3, .45)
        m.hueso(cad, rod, [(-.60, .10, .11, .11), (-.30, .175, .180, .185), (.15, .205, .210, .215), (.60, .185, .185, .185), (1.0, .140, .135, .135), (1.25, .080, .080, .080)], piel, n=12, p=2.2)
        for i, (t, g) in enumerate(((.02, .2), (.10, .9), (.02, 1.6), (.48, .55), (.46, 1.3), (.80, .9))):
            c = mz(cad, rod, t); o = uni(V(s*math.cos(g - .6), .15, math.sin(g - .6))); q = m.pegar(['Muslo' + l], [c + o*.5], [-o], .6)[0]
            if q: escudo(m, q[0], q[1], V(0, -1, .2), .11, .095, .026, V1, V3)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l)
        m.hueso(rod, tob, [(-.30, .085, .090, .090), (.05, .118, .120, .122), (.50, .110, .110, .112), (.95, .100, .100, .100), (1.25, .085, .085, .085)], piel, n=11, p=2.2)
        d = uni(V(s*.15, .25, 1)); S, N = marco(d, Y); c = rod + d*.085          # rodillera: dos placas
        for dy, w in ((.030, .085), (-.045, .070)): escudo(m, c + N*dy + d*.02, d, V(0, -1, 0), .095, w*1.6, .030, V1, V3)
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l)
        rum = s*.16; f = V(math.sin(rum), 0, math.cos(rum)); lat = V(math.cos(rum), 0, -math.sin(rum)); b = V(s*.335, 0, .05)
        m.loft([ovalo(b + f*z + V(0, y, 0), lat, Y, w, h, h2, n=12, p=2.4) for z, y, w, h, h2 in ((-.150, .055, .050, .035, .040), (-.115, .062, .100, .070, .060), (-.02, .075, .135, .095, .073), (.10, .062, .150, .060, .060), (.17, .045, .140, .032, .043))], lambda u, k, c, n: mz(V2, V1, max(0, n[1])) if n[1] > -.3 else C3)
        for i, (a, L, w) in enumerate(((-.52, .150, .046), (-.17, .185, .050), (.17, .185, .050), (.52, .150, .046))):          # cuatro dedos con garra y la membrana entre ellos
            dd = uni(f*math.cos(a*.75) + lat*math.sin(a*.75)); p = b + f*.115 + lat*a*.235 + V(0, .040, 0)
            m.loft([ovalo(p + dd*z + V(0, dy, 0), np.cross(Y, dd), Y, r, r*h, .040 + dy if False else r*.8, n=8, p=2.2) for z, r, h, dy in ((-.03, w*.9, .9, .004), (.05, w, 1.0, .006), (L*.68, w*.98, .95, .002), (L*.92, w*.70, .75, -.006), (L, w*.30, .4, -.012))], lambda u, k, c, n: mz(V2, V1, .3 + .7*max(0, n[1])) if n[1] > -.35 else C2, jit=.03)
            colmillo(m, p + dd*(L*.86) + V(0, .008, 0), uni(dd + V(0, -.12, 0)), .088, .026, V(0, -.16, 0), (U1, U0), n=6)
        for a in (-.345, 0, .345):
            dd = uni(f*math.cos(a*.75) + lat*math.sin(a*.75)); p = b + f*.10 + lat*a*.235 + V(0, .022, 0); lt = np.cross(Y, dd)
            m.loft([np.array([p + dd*z + lt*w, p + dd*z + V(0, .012, 0), p + dd*z - lt*w, p + dd*z - V(0, .010, 0)]) for z, w in ((0, .052), (.09, .050), (.135, .030))], [V3, V2], jit=.03)
        colmillo(m, b - f*.150 + V(0, .035, 0), uni(-f + V(0, -.1, 0)), .050, .020, V(0, -.1, 0), (U1, U0), n=5)          # espolón
        m.pies[l] = dict(bola=V(s*.350, 0, .20), taco=V(s*.325, 0, -.08))


# ------------------------------------------------------------------------------ brazos y manos con garras
def brazos(m):
    m.mano = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = V(s*.455, 1.185, .010), V(s*.660, .900, -.030), V(s*.625, .820, .270)
        piel = lambda u, k, c, n: mz(V3, V1, min(1, max(0, .40 + .55*n[1] + .22*s*n[0]))) if s*n[0] > -.55 else mz(C2, V2, .5)
        m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.42, .060, .065, .065), (-.20, .125, .130, .130), (.10, .158, .160, .162), (.48, .138, .140, .140), (.88, .112, .112, .112), (1.18, .070, .070, .070)], piel, n=11, p=2.2)
        dr = uni(cod - hom)
        for t, g, L in ((-.02, -.55, .125), (-.02, .15, .135), (-.02, .85, .125), (.34, -.25, .115), (.34, .50, .115), (.66, .10, .100)):          # hombrera de escamas propias
            S, N = marco(dr, V(s, .3, 0)); o = uni(N*math.cos(g) + S*math.sin(g)); q = m.pegar(['Brazo' + l], [mz(hom, cod, t) + o*.5], [-o], .6)[0]
            if q: escudo(m, q[0], q[1], dr, L, .105, .036, V1, V3)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l)
        m.hueso(cod, mun, [(-.22, .072, .075, .075), (.02, .112, .114, .114), (.40, .118, .118, .118), (.78, .098, .098, .098), (1.04, .084, .084, .084)], piel, n=11, p=2.2)
        da = uni(mun - cod); S, N = marco(da, Y)
        colmillo(m, cod - da*.085, uni(-da + V(0, .2, 0)), .075, .036, V(0, .12, 0), (V3, V1), 'Pelo', 5)          # punta del codo
        if s > 0:          # brazalete de cuero con tachas (la mano del cetro)
            c = mz(cod, mun, .62); m.loft([ovalo(c + da*z, S, N, r, r, n=14, p=2.1) for z, r in ((-.085, .122), (-.078, .136), (.062, .122), (.070, .108))], lambda u, k, q, n: CU0 if n[1] > .2 else mz(CU0, CU1, .5), jit=.05)
            for z in (-.066, .052): aro(m, c + da*z, da, .134 - .10*(z + .066), .010, O1, 'Metal', n=14, n2=5, arriba=N)
            for i in range(7): a = TAU*i/7; o = S*math.cos(a) + N*math.sin(a); m.gema(c + o*.130 - da*.006, o, .020, .034, A1, 'Metal', n=4, h2=.006)
        else:          # trofeos: el collar de un gato (rojo, cascabel) y el de un perro (azul, hueso)
            for t, ca, cb, R in ((.44, P1, P2, .128), (.78, B1, B2, .112)):
                c = mz(cod, mun, t); m.loft([ovalo(c + da*z, S, N, r, r, n=14, p=2.1) for z, r in ((-.030, R - .012), (-.026, R + .004), (.026, R), (.030, R - .014))], lambda u, k, q, n: ca if k % 7 else O1, jit=.04)
            c = mz(cod, mun, .44); o = uni(S*-s*.0 - N*.80 + V(s*.75, 0, 0)); bola(m, c + o*.150, .040, lambda u, k, q, n: O0 if n[1] > 0 else O1, 'Metal', n=9); aro(m, c + o*.150, uni(N), .040, .006, O2, 'Metal', n=10, n2=4); m.gema(c + o*.186, o, .010, .004, NEGRO, 'Pelo', n=5)
            c = mz(cod, mun, .78); o = uni(N*.55 + V(s, 0, 0)); q = c + o*.128
            for g_ in (1, -1):
                for h in (1, -1): bola(m, q + da*g_*.034 + np.cross(o, da)*h*.014, .017, H0, n=7)
            m.tubo([q - da*.036, q + da*.036], [.014, .014], H1, n=6)
        # la mano: palma y dedos en dos tramos (los dedos apuntan a +z, la palma mira hacia adentro)
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); pn = -s*X; c = mun + V(0, 0, .085); m.mano[l] = dict(c=mun + V(-s*.085, 0, .120), d=Z)
        m.loft([ovalo(mun + V(0, 0, z), Y, X, w, t, t, n=11, p=2.3) for z, w, t in ((-.05, .070, .070), (.0, .094, .078), (.07, .112, .070), (.13, .108, .060), (.165, .088, .046))], lambda u, k, q, n: C2 if np.dot(n, pn) > .55 else mz(V3, V1, .45 + .5*max(0, n[1]) + .2*max(0, s*n[0])))
        def falange(p, d, L, r0, r1, garra=None, dob=.0):
            d = uni(d); S_, N_ = marco(d, Y); m.loft([ovalo(p + d*L*u + pn*dob*u*u, S_, N_, r, r, n=8, p=2.2) for u, r in ((-.16, r0*.80), (.06, r0), (.55, mz(r0, r1, .5).item() if False else (r0 + r1)/2*.94), (.90, r1), (1.06, r1*.72))], lambda u, k, q, n: C2 if np.dot(n, pn) > .6 else mz(V3, V1, .5 + .5*max(0, n[1])), jit=.03)
            if garra: colmillo(m, p + d*L*.96, uni(d + pn*.25), garra, r1*.80, pn*.30, (U1, U0), n=6)
        base = lambda y: mun + V(s*.012, y, .150); m.pieza('Dedos' + l, base(-.020), 'Mano' + l)
        for y, L in ((.022, .092), (-.034, .088), (-.084, .076)): falange(base(y), V(0, y*.6, 1), L, .038, .035)
        m.pieza('Punta' + l, base(-.020) + V(0, 0, .088), 'Dedos' + l)
        for y, L in ((.022, .070), (-.034, .066), (-.084, .056)): falange(base(y*1.10) + V(0, 0, .090), V(-s*.18, y*.4, 1), L, .035, .027, .070)
        m.pieza('Indice' + l, base(.078), 'Mano' + l); falange(base(.078), V(0, .10, 1), .090, .040, .036)
        m.pieza('Yema' + l, base(.078) + V(0, .009, .090), 'Indice' + l); falange(base(.078) + V(0, .009, .090), V(-s*.12, .05, 1), .076, .036, .028, .078)
        p = mun + V(-s*.030, .078, .045); m.pieza('Pulgar' + l, p, 'Mano' + l); d = uni(V(-s*.30, .95, .42)); S_, N_ = marco(d, Z)
        m.loft([ovalo(p + d*L, S_, N_, r, r, n=8, p=2.2) for L, r in ((-.03, .036), (.02, .046), (.075, .040), (.115, .034), (.130, .022))], lambda u, k, q, n: mz(V2, V1, .4 + .6*max(0, n[1])), jit=.03); colmillo(m, p + d*.118, d, .068, .024, V(-s*.1, 0, .2), (U1, U0), n=6)


# ------------------------------------------------------------------------------ cola
NC = 8
COLA = [V(0, y, z) for y, z in ((.62, -.34), (.640, -.66), (.700, -.96), (.755, -1.24), (.790, -1.49), (.790, -1.72), (.772, -1.93), (.752, -2.12), (.805, -2.33))]
GRUESO = [.300, .250, .205, .168, .134, .104, .080, .058, .016]
def cola(m):
    m.punta_cola = COLA[NC].copy(); m.grueso_cola = GRUESO
    for i in range(NC):
        m.pieza(f'Cola{i}', COLA[i], f'Cola{i - 1}' if i else 'Cadera'); a, b = COLA[i], COLA[i + 1]; d = uni(b - a); r0, r1 = GRUESO[i], GRUESO[i + 1]; S, N = marco(d, Y); L = float(np.linalg.norm(b - a))
        banda = i % 2 == 1
        secs = [ovalo(a + d*L*u, S, N, r*1.02, r*1.04, r*.90, n=12, p=2.2) for u, r in ((-.20 if i else -.5, r0*(.96 if i else .92)), (.05, r0*1.02), (.50, (r0 + r1)/2*1.02), (.98, r1*1.02), (1.10, r1*.9))]
        m.loft(secs, lambda u, k, c, n, i=i, banda=banda: C2 if n[1] < -.62 else (mz(V3, V4, .55) if banda and .20 < u < .72 else mz(mz(V3, V2, .6), V1, .75*max(0, n[1]))), jit=.03)
        for j in range(2 if i < 7 else 1):          # la cresta: doble hasta la mitad y después una sola, como las de verdad
            u = (.28 + .48*j); p = mz(a, b, u); r = r0 + (r1 - r0)*u; h = (.135 - .012*i)*(1 if i < 6 else .85); 
            for s in ((1, -1) if i < 4 else (0,)):
                o = uni(N + S*s*.62) if s else N; escudo(m, p + o*r*.98, uni(o + S*s*.10), d, L*.50, .075 - .004*i, h, mz(V2, V1, .35), V4)
        for s in (1, -1):
            for j in range(2): u = .25 + .5*j; p = mz(a, b, u); r = r0 + (r1 - r0)*u; o = uni(S*s + N*.10); escudo(m, p + o*r*.99, o, d, L*.38, r*.55, .018, mz(V2, V1, .6), V3)
    m.en('Cola7'); a, b = COLA[7], COLA[8]; d = uni(b - a); c = mz(a, b, .18); S, N = marco(d, Y)          # el moño que le hicieron los sapos, con su argolla de oro
    aro(m, c, d, .060, .014, O1, 'Metal', n=12, n2=5); k = c + N*.082
    for s in (1, -1):
        m.loft([ovalo(k + S*s*x + N*(.010 + .25*x), d, N, w*.55, w, n=8, p=2.1) for x, w in ((.0, .018), (.035, .044), (.075, .058), (.110, .044), (.122, .018))], lambda u, kk, q, n: P0 if n[1] > .1 else P1, jit=.03)
        m.mechon(k, uni(S*s*.55 - d*.25 + N*-.35 + d*.6), .150, .030, .008, P1, P0, arriba=N, dobla=V(0, -.25, 0), perfil=((0, .5), (.6, 1.0), (1, .9)))
    m.gema(k + N*.006, N, .026, .018, P2, 'Pelo', n=7, h2=.02)


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.350, .13, .11, .12, -.02), (-.300, .25, .20, .22, -.01), (-.180, .355, .265, .285, .00), (-.02, .395, .285, .290, .00), (.12, .385, .255, .250, -.02), (.24, .335, .190, .190, -.05), (.32, .27, .12, .13, -.07)]
#        z    ancho  arriba  labio       (el hocico de arriba; el labio sube y baja: la sonrisa ondulada de los cocodrilos)
HOCICO = [(.10, .375, .150, -.105), (.22, .345, .105, -.128), (.34, .305, .050, -.098), (.46, .280, .015, -.140), (.58, .258, .005, -.105), (.70, .268, .030, -.122), (.79, .278, .055, -.112), (.87, .245, .045, -.104), (.925, .175, .010, -.096), (.950, .095, -.030, -.090)]
#           z    ancho  abajo
QUIJADA = [(-.12, .325, -.25), (.02, .365, -.335), (.16, .365, -.365), (.30, .312, -.345), (.44, .270, -.318), (.58, .262, -.305), (.70, .285, -.315), (.82, .300, -.312), (.92, .262, -.275), (.985, .180, -.225), (1.01, .095, -.180)]
def labio(z): return clava(HOCICO, z)[2]
def ancho_h(z): return clava(HOCICO, z)[0]
def ancho_q(z): return clava(QUIJADA, z)[0]

def color_cabeza(u, k, c, n):
    y, z = c[1] - HC[1], c[2] - HC[2]
    if n[1] < -.55: return mz(C2, C3, .4)
    return mz(mz(V3, V2, .6), V1, min(1, max(0, .25 + .55*n[1] + .5*z)))

def cabeza(m):
    m.cabeza_c = HC.copy(); m.pieza('Cuello', (0, 1.32, .0), 'Pecho')
    m.loft([ovalo(V(0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in ((1.18, .31, .27, .29, .0), (1.30, .325, .29, .30, .02), (1.42, .325, .30, .30, .05), (1.54, .30, .27, .28, .07))], lambda u, k, c, n: (BOCA2 if c[1] > 1.40 else C1) if n[2] > .30 else (V3 if n[2] < -.3 else V2))
    m.pieza('Cabeza', (0, 1.47, .04), 'Cuello')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=16, p=2.25) for z, w, a, b, dy in CRANEO], color_cabeza)
    # --- hocico de arriba
    def sec(z, w, top, lip):
        P = []
        for i in range(11):
            a = math.pi*i/10; ca, sa = math.cos(a), math.sin(a); P.append(HC + V(math.copysign(abs(ca)**.80, ca)*w, lip + (top - lip)*abs(sa)**.78, z))
        for x, dy in ((-.86, -.016), (-.50, .030), (0, .040), (.50, .030), (.86, -.016)): P.append(HC + V(x*w, lip + dy, z))
        return np.array(P)
    zz = np.concatenate([np.linspace(.10, .87, 15), [.925, .950]]); T = [clava(HOCICO, z) for z in zz]
    def col_h(u, k, c, n):
        if 11 <= k <= 14: return BOCA2
        if k in (0, 9, 10, 15): return mz(V0, C1, .25)          # el borde del labio, claro
        y = c[2] - HC[2]; g = mz(V2, V1, min(1, max(0, .35 + .65*n[1])))
        return mz(g, V3, .60) if k in (4, 5) and int(u*17) % 3 != 1 else g          # manchas oscuras por el lomo del hocico
    m.loft([sec(z, *t) for z, t in zip(zz, T)], col_h, jit=.035)
    for s in (1, -1):
        bola(m, h_(s*.118, .040, .842), (.066, .044, .074), lambda u, k, c, n: mz(V2, V1, .5 + .5*n[1]), n=10, eje=uni(V(s*.3, 1, .1)))          # narices
        e = uni(V(s*.50, .50, .85)); q = h_(s*.136, .056, .892); m.gema(q + e*.012, e, .036, .003, NEGRO, 'Pelo', n=8, h2=.030, arriba=V(s*.4, 0, -1), aplana=.55)
        aro(m, q + e*.004, e, .040, .011, V1, 'Pelo', n=10, n2=4, arriba=V(s*.4, 0, -1), r2=.026)
        bola(m, h_(s*.315, -.075, .030), (.105, .165, .175), lambda u, k, c, n, s=s: mz(V2, V1, min(1, max(0, .4 + .5*n[1] + .2*s*n[0]))), n=11)          # el músculo de la quijada
        for x, y, z, w in ((.385, .02, .08, .075), (.405, -.07, .00, .085), (.375, -.16, .08, .080), (.365, .06, -.08, .075), (.395, -.02, -.12, .08), (.34, -.02, .19, .062)):
            o = uni(V(s*1, .15, .15)); q = m.pegar(['Cabeza'], [h_(s*x, y, z) + o*.4], [-o], .8)[0]
            if q: escudo(m, q[0], q[1], V(0, -.2, -1), w*1.25, w, .024, V1, V3)
        for z, x, L in ((.40, .11, .070), (.53, .085, .060), (.65, .10, .060)):          # verrugas del hocico
            q = m.pegar(['Cabeza'], [h_(s*x, .6, z)], [-Y], 1.0)[0]; escudo(m, q[0], q[1], -Z, L, L*.85, .022, V1, V3)
    for i, (x, z, L, h) in enumerate(((0, -.22, .15, .055), (-.13, -.20, .13, .045), (.13, -.20, .13, .045), (.07, -.31, .12, .045), (-.07, -.31, .12, .045))):          # placas de la nuca
        o = uni(V(x*1.6, .8, (z + .05)*2)); q = m.pegar(['Cabeza'], [h_(x, 0, z) + o*.7], [-o], 1.0)[0]
        if q: escudo(m, q[0], q[1], V(0, -.5, -1), L, L*.85, h, V1, V4)
    # --- dientes de arriba: pocos, gordos y desparejos; el tercero de la derecha es de oro
    for s in (1, -1):
        for z, L, r in ((.215, .075, .024), (.335, .060, .020), (.455, .150, .036), (.590, .070, .022), (.690, .085, .025)):
            oro = s > 0 and z == .455; x = s*(max(ancho_h(z), ancho_q(z))*.985 + .004); colmillo(m, h_(x, labio(z) + .018, z), uni(V(s*.10, -1, .04)), L, r, V(-s*.10, 0, 0), (O1, O0) if oro else (H1, H0), 'Metal' if oro else 'Cuerno', 7)
        colmillo(m, h_(s*.060, -.085, .925), V(0, -1, .10), .062, .021, (0, 0, 0), n=6)
    m.diente_oro = h_(ancho_h(.455) + .03, labio(.455) - .06, .455)
    # --- quijada de bulldog: más larga que el hocico, con dos colmillos que suben por fuera
    m.pieza('Mandibula', h_(0, -.13, -.02), 'Cabeza')
    def secq(z, w, bajo):
        lip = labio(min(.95, max(.10, z))) - .014 if z > .10 else -.115 - .05*(.10 - z); P = []
        for i in range(11):
            a = math.pi*i/10; ca, sa = math.cos(a), math.sin(a); P.append(HC + V(-math.copysign(abs(ca)**.80, ca)*w, lip + (bajo - lip)*abs(sa)**.80, z))
        for x, dy in ((.84, .010), (.62, -.060), (0, -.072), (-.62, -.060), (-.84, .010)): P.append(HC + V(x*w, lip + dy, z))
        return np.array(P)
    zq = np.concatenate([np.linspace(-.12, .92, 17), [.985, 1.01]]); m.loft([secq(z, *clava(QUIJADA, z)) for z in zq], lambda u, k, c, n: (BOCA if k in (12, 13) else BOCA2) if 11 <= k <= 14 else (mz(V0, C1, .35) if k in (0, 9, 10, 15) else mz(mz(C0, C1, .7), C2, min(1, max(0, .25 - .7*n[1])))), jit=.03)
    for s in (1, -1):
        colmillo(m, h_(s*.288, -.120, .800), uni(V(s*.16, 1, .02)), .205, .042, V(-s*.16, 0, -.04), n=8)          # los dos grandes
        for z, L, r in ((.275, .070, .021), (.395, .060, .019), (.520, .080, .022), (.640, .070, .020)): colmillo(m, h_(s*(ancho_q(z)*.86), labio(z) - .03, z), uni(V(s*.05, 1, 0)), L, r, n=6)
        colmillo(m, h_(s*.085, -.110, .965), uni(V(s*.1, 1, .08)), .075, .024, n=6)
        for z in (.10, .28, .46): m.gema(h_(s*ancho_q(z)*.72, clava(QUIJADA, z)[1]*.93, z), uni(V(s*.6, -1, 0)), .030, .010, C3, 'Pelo', n=6, h2=.01)          # verruguitas de la quijada
    # lengua gorda, con su surco
    m.pieza('Lengua', h_(0, -.200, .16), 'Mandibula')
    m.loft([ovalo(h_(0, y, z), X, Y, w, a, b, n=10, p=2.2) for z, y, w, a, b in ((.08, -.205, .12, .030, .03), (.24, -.185, .165, .040, .03), (.46, -.180, .160, .040, .03), (.66, -.185, .150, .036, .03), (.80, -.180, .110, .028, .02), (.86, -.180, .050, .012, .01))], lambda u, k, c, n: LEN1 if abs(c[0]) < .035 and n[1] > .3 else LEN0, jit=.03)
    # papada: el buche que se infla cuando respira o ruge
    m.pieza('Papada', h_(0, -.30, .06), 'Cabeza')
    m.loft([ovalo(h_(0, -.300 - y, .115 - .25*y), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b in ((-.10, .30, .30, .20), (.0, .318, .335, .22), (.075, .285, .300, .21), (.130, .20, .21, .16), (.155, .10, .11, .09))], lambda u, k, c, n: BOCA if n[1] > .7 else (C1 if int(u*8) % 2 else mz(C1, C2, .75)), jit=.03)
    # la cicatriz: le cruza el ojo izquierdo y baja por la mejilla
    q = m.pegar(['Cabeza'], [h_(x, y, 1.0) for x, y in ((-.262, .092), (-.292, .050), (-.312, .012), (-.322, -.022))], [uni(V(.10, 0, -1))]*4, 1.5)
    m.trazo(q, .015, .010, rgb('#f7b6a4'), 'Pelo')
    m.en('Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in ((-.06, .30, .30, .20, .06), (-.18, .295, .27, .20, .07), (-.27, .25, .20, .18, .05), (-.32, .15, .12, .12, .03))], lambda u, k, c, n: BOCA2 if n[2] < .5 else BOCA, jit=.02)          # la garganta: tapa el hueco cuando abre


# ------------------------------------------------------------------------------ ojos
RO, ALTO = .138, 1.10
ANGULO = dict(arriba=34.0, abajo=-50.0)
def ojos(m):
    """Los del ratón y la ardilla (esferas con párpados que giran), en las torretas de cocodrilo: iris de brasa, pupila en rendija."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        c = h_(s*.188, .255, .185); e = uni(V(s*.30, -.02, 1)); S, N = marco(e, Y); m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        m.en('Cabeza')          # la torreta: párpado carnoso y antifaz oscuro alrededor
        ce = c - e*.062 + V(0, .004, 0); R = .176
        bola(m, ce, (R, R*1.02, R*1.04), lambda u, k, q, n: V4 if np.dot(n, e) > .30 else mz(V3, V1, min(1, max(0, .3 + .7*n[1]))), n=14, eje=Y, filas=(-.96, -.80, -.50, -.12, .28, .62, .86, .97))
        for a in np.linspace(-.9, 3.9, 7): o = uni(S*math.cos(a)*s + N*math.sin(a) - e*.35); escudo(m, ce + o*R*.99, o, -e, .085, .070, .030, V2, V4)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        m.tubo([c + dirp(74, a)*RO*1.05*1.0 for a in np.linspace(0, TAU, 21)], [.0190]*21, lambda u, k, x, n_: V5 if np.dot(x - c, N) > -.02 else V4, n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=18, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 42.0: return ESCLERA*(.84 + .16*min(1, max(0, .7 - 1.6*y)))
            if a > 36.5: return I3
            return mz(I1, I0, min(1, max(0, -y*2.4))) if y < 0 else mz(I1, I2, min(1, y*2.2))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-15, 20, .0290), (15, -15, .0125)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.014, d, r, .002, BLANCO, 'Brillo', n=8, h2=.003, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 88, 66, 44, 41, 35, 21), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l)
        Q = []          # rendija parada, gorda en el medio, pegada a la esfera
        for f in (1.0, .60, .18):
            pts = []
            for k in range(16): g = TAU*(k + .5)/16; px = 9.5*f*math.cos(g)*(1 - .45*abs(math.sin(g))**2); py = 29*f*math.sin(g); pts.append(c + uni(e + S*math.tan(math.radians(px)) + N*math.tan(math.radians(py)))*RO*1.011)
            Q.append(np.array(pts))
        m.loft(Q, NEGRO, 'Pelo', tapas=(False, True), jit=.01, jit_p=0)
        def tapa(r, lado, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(6, 174, 12)); PH = np.radians((0, 18, 38, 60, 84, 112, 142))*lado
            for i in range(11):
                for j in range(6):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(i, j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.080, 1, lambda i, j: mz(V2, V1, .25 + .15*j) if (i + j) % 3 else mz(V2, V1, .05 + .15*j))
        m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.004 for a in np.radians(np.linspace(8, 172, 13))], [.0155]*13, V5, n=6, jit=0, jit_p=0)          # el filo del párpado, grueso y oscuro
        if s < 0: m.tubo([pt(math.radians(70 - 6*j), math.radians(a)) + uni(pt(math.radians(70), math.radians(a)) - c)*.003 for j, a in enumerate((6, 30, 55, 80))], [.010, .012, .012, .006], rgb('#f7b6a4'), n=5, aplana=.5, jit=0)          # la cicatriz pasa por el párpado
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.072, -1, lambda i, j: mz(V1, V0, .55 if j else .85))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((62, 50, 34, 20, 8), RO*1.034, BLANCO)
        m.tubo([c + dirp(3 + 35*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0040 + .0070*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.115 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.008, .015, .018, .019, .020, .020, .020, .019, .018, .015, .008], OJO, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.135), d, np.cross(e, d), e, (.080, .017, .012), OJO, b=.3)
        # la ceja: una visera de hueso con tres púas, gorda hacia la nariz
        nc = uni(N*.55 + e*.85); b = c + uni(N*.86 + e*.60)*RO*1.24; lad = uni(S*s); alt = N; m.pieza('Ceja' + l, b, 'Cabeza'); m.ojo[l].update(ceja=e, alt=alt)
        F = [(-.150, -.022, .052, .036), (-.080, .002, .060, .046), (.0, .016, .056, .044), (.085, .006, .046, .036), (.150, -.030, .022, .020)]
        m.loft([ovalo(b + lad*x + alt*y - e*(.9*x*x*3) - nc*.012, np.cross(lad, alt)*1.0, alt, d_, h, n=8, p=1.9) for x, y, d_, h in F], lambda u, k, q, n: V4 if n[1] < .1 else mz(V3, V2, .5), jit=.03)
        for x, L in ((-.105, .085), (-.020, .110), (.070, .090)):
            if s < 0 and x == -.020: L = .045          # la púa quebrada por el tajo
            p = b + lad*x + alt*(.030 + .1*x*0) - e*(.02 + 3*x*x*.9); colmillo(m, p, uni(alt*1 + lad*(.15 + 2.2*x) - e*.55), L, .032, -e*.25, (V3, V1), 'Pelo', 5)


# ------------------------------------------------------------------------------ corona, capa, medalla, cinturón
CORONA = h_(-.025, .392, -.060)
def corona(m):
    """Lata martillada y torcida: siete puntas disparejas con chapitas, y adentro el terciopelo es un hongo rojo con lunares."""
    m.pieza('Corona', CORONA, 'Cabeza'); m.corona = dict(c=CORONA, g=(-10, 6, 13)); c = CORONA; n = 28; R0_, R1_ = .188, .218
    def pt(a, y, out=0.0): r = R0_ + (R1_ - R0_)*y/.10 + out; w = 1 + .035*math.sin(3*a + .6); return c + V(math.sin(a)*r*w, y, math.cos(a)*r*w*.96)
    secs = lambda ys: [np.array([pt(TAU*(k + .5)/n, y, o) for k in range(n)]) for y, o in ys]
    m.loft(secs(((-.012, .006), (-.012, .020), (.014, .022), (.022, .008), (.082, .006), (.090, .018), (.112, .016), (.112, -.006))), lambda u, k, q, nn: (O0 if k % 4 else O1) if u < .3 or u > .72 else (mz(O1, O2, .55) if (k*7) % 5 else O1), 'Metal', tapas=(False, False), jit=.06)
    m.loft(secs(((.112, -.004), (-.012, -.004))), O3, 'Metal', tapas=(False, False), hueco=True)
    puntas = [(0, .235, .070), (.86, .185, .062), (1.70, .200, .064), (2.60, .170, .060), (3.55, .185, .062), (4.45, .125, .058), (5.38, .205, .064)]
    cols = [(P1, BLANCO, 'corona'), (B1, BLANCO, 'pez'), (L1, V4, 'huella'), (O1, P2, None), (P1, C0, None), (N1, C0, 'estrella'), (BLANCO, B1, 'gota')]
    for i, ((a, h, w), (ca, cb, di)) in enumerate(zip(puntas, cols)):
        o = V(math.sin(a), 0, math.cos(a)); t = V(math.cos(a), 0, -math.sin(a)); b = pt(a, .100); d = uni(Y + o*(.30 if i != 5 else .95) + t*(.05*math.sin(i*2.3)))
        A = []
        for u, f in ((0, 1.25), (.30, .82), (.66, .46), (1.0, .10)): q = b + d*h*u; A.append(np.array([q + t*w*f, q + o*.012, q - t*w*f, q - o*.010]))
        m.loft(A, lambda u, k, q, nn: O0 if np.dot(nn, o) > 0 and k == 0 else (O1 if np.dot(nn, o) > 0 else O2), 'Metal', jit=.04)
        tip = b + d*h; chapita(m, tip + o*.006, uni(o + Y*.15), .044 if i else .054, ca, cb, arriba=d, dibujo=di)
    for a, ca, cb, di, r in ((.43, L1, C0, 'estrella', .040), (-.46, B1, O0, None, .040), (1.28, P1, O0, None, .036), (2.15, BLANCO, P1, None, .036), (-1.35, O0, P2, None, .036), (3.1, B1, BLANCO, None, .036)):          # las joyas de la banda
        o = V(math.sin(a), 0, math.cos(a)); chapita(m, pt(a, .052, .012), o, r, ca, cb, dibujo=di)
    chapita(m, pt(-.02, .054, .014), Z, .052, P1, O0, dibujo='corona')
    for a in (2.62, 2.74, 2.86): m.gema(pt(a, .05, .010), V(math.sin(a), 0, math.cos(a)), .010, .006, A1, 'Metal', n=5)          # remaches del parche
    caparazon(m, c + V(0, .060, 0), Y, .196, .150, ((-.1, .92), (.10, 1.0), (.42, .90), (.72, .66), (.92, .34), (1.0, .08)), lambda u, k, q, nn: mz(P1, P0, max(0, nn[1])), n=18)          # el hongo
    for a, y, r in ((.2, .30, .030), (1.1, .52, .026), (1.9, .25, .030), (2.8, .55, .028), (3.6, .28, .026), (4.5, .50, .030), (5.4, .30, .024), (0, .97, .030)):
        rr = (.196*(.93 - .10*y - .75*max(0, y - .4)**1.5 if y < .9 else 0)); q = c + V(0, .060 + .150*y, 0) + V(math.sin(a), 0, math.cos(a))*rr; m.gema(q, uni(V(math.sin(a), y*1.6, math.cos(a))), r, .008, BLANCO, 'Pelo', n=7, h2=.02)

#        nombre  madre      ángulo (0 = atrás, + hacia D)  altura  radio
CAPA = [('CapaA', 'Pecho', 0.0, 1.160, .320), ('CapaB', 'Pecho', .90, 1.140, .300), ('CapaC', 'Pecho', -.90, 1.140, .300),
        ('CapaD', 'CapaA', .46, .850, .325), ('CapaE', 'CapaA', -.46, .850, .325), ('CapaF', 'CapaB', 1.20, .830, .300), ('CapaG', 'CapaC', -1.20, .830, .300),
        ('CapaH', 'CapaD', .74, .520, .325), ('CapaJ', 'CapaE', -.74, .520, .325), ('CapaK', 'CapaF', 1.34, .510, .285), ('CapaL', 'CapaG', -1.34, .510, .285)]
def capa(m):
    """Capa real de nenúfares: tres filas trabadas como tejas, cada hoja colgada de la de arriba (se mueven con resorte)."""
    def lugar_(a, y):
        rw, rb = curva([(.50, .70), (.86, .625), (1.17, .52)], y), curva([(.50, .72), (.86, .585), (1.17, .465)], y); return V(math.sin(a)*rw, y, -math.cos(a)*rb), uni(V(math.sin(a)/rw, 0, -math.cos(a)/rb))
    for i, (nm, pa, a, y, R) in enumerate(CAPA):
        c, o = lugar_(a, y); n = uni(o + Y*(.20 if y > 1 else .16)); S, N = marco(n, Y); m.pieza(nm, c + N*R*.92 - n*.01, pa); nenufar(m, c + n*(.085 - .038*((i >= 3) + (i >= 7)) + (.035, -.01, -.01, .030, -.012, -.008, .022, .016, -.012, -.004, .012)[i]), n, Y, R, muesca=-math.pi/2 + .5*math.sin(i*2.1), tono=(i*.37) % .8)
    m.en('CapaE'); c, o = lugar_(-.46, .87); loto(m, c + o*.075 + V(-.06, -.10, 0), uni(o + Y*.2), .085)          # un loto chico pegado en la capa

def collar(m):
    """Armiño de pantano: tres vueltas de pelusa de totora con sus manchas café, cerradas con un loto."""
    m.pieza('Collar', (0, 1.30, 0), 'Pecho')
    for f, (y, r, n, k) in enumerate(((1.215, .505, 21, .088), (1.300, .430, 19, .080), (1.372, .350, 16, .068))):
        for i in range(n):
            a = TAU*(i + .5*(f % 2))/n; o = V(math.sin(a), 0, math.cos(a)); q = k*(1 + .13*math.sin(i*2.7 + f*1.3)); p = V(o[0]*r, y - .015*math.cos(a), o[2]*r*.86 - .005)
            bola(m, p, (q, q*.92, q), lambda u, kk, c, nn: mz(W2, W0, min(1, max(0, .45 + .6*nn[1]))), n=8, eje=uni(o*.6 + Y + V(math.sin(i*3.1), 0, math.cos(i*4.3))*.4), filas=(-.94, -.45, .25, .78, .97), jit=.04, jit_p=.04)
            m.mechon(p + o*q*.5, uni(o - Y*(.5 + .4*math.sin(i*1.9))), q*1.15, q*.42, q*.34, W1, W0, arriba=uni(Y + o*.6), dobla=V(0, -.2, 0), perfil=((0, .9), (.5, .8), (1, 0)), jit_p=.05)          # una mecha que se escapa
            if (i + 2*f) % 3 == 0: m.mechon(p + o*q*.86 + Y*.012, uni(o*.35 - Y), .075, .017, .014, W3, NEGRO, arriba=o, perfil=((0, .35), (.45, 1), (1, .1)))          # las manchas del armiño
    loto(m, V(.255, 1.235, .480), uni(V(.45, .10, 1)), .125)

def medalla(m):
    """Collar de mando: anillas de lata enganchadas de hombro a hombro y una chapa dorada con su propio colmillo."""
    m.en('Torso'); P = []
    for i in range(11): a = -.95 + 1.9*i/10; y = 1.180 - .130*(1 - (a/.95)**2)**.9; q, n = sup(PECHO, y, a, .062 + .06*abs(a)); P.append((q, n))
    for i, (q, n) in enumerate(P):
        if i == 5: continue
        d = uni(P[min(i + 1, 10)][0] - P[max(i - 1, 0)][0]); aro(m, q + n*.006*(i % 2), uni(n + np.cross(n, d)*(.45 if i % 2 else -.45)), .036, .0095, A0 if i % 2 else A1, 'Metal', n=11, n2=5, arriba=d, r2=.024)
    q, n = P[5]; m.pieza('Medalla', q + n*.012, 'Pecho'); c = q + n*.030 - Y*.080
    aro(m, q + n*.014 - Y*.012, X, .022, .007, O1, 'Metal', n=9, n2=4); chapita(m, c, uni(n + Y*.05), .104, O1, P1, dibujo='corona')

def cinturon(m):
    """Soga doble bajo la panza con una lata de sardinas de hebilla (la tapa enrollada con su llave)."""
    m.en('Panza'); 
    for dy, f in ((.0, 0), (-.052, .5)): cuerda(m, [sup(CADERA, .490 + dy, a, .040)[0] for a in np.linspace(0, TAU, 41)], .026, M0, M2, n=6)
    q, n = sup(CADERA, .470, 0, .075); n = uni(n*.25 + Z); S, N = marco(n, Y); L = lambda z, f: biselada(q + n*z, S, N, .150*f, .092*f, .55)
    m.loft([L(-.035, .92), L(-.030, 1.0), L(.034, 1.0), L(.044, 1.05), L(.050, 1.02), L(.046, .93)], lambda u, k, c, nn: B1 if u < .42 else A0, 'Metal', jit=.03); m.loft([L(.047, .95), L(.020, .90)], A2, 'Metal', tapas=(False, True), hueco=True)
    for i, x in enumerate((-.075, -.020, .036)):          # quedan tres sardinas
        m.loft([ovalo(q + n*.032 + S*x + N*y, S, n, w, .018, n=7, p=2) for y, w in ((-.066, .006), (-.044, .022), (.0, .026), (.040, .020), (.056, .008))], [A2, A0], 'Metal', jit=.06); m.gema(q + n*.052 + S*x + N*.034, n, .007, .003, NEGRO, 'Pelo', n=5)
    r = q + n*.060 + S*.118; m.tubo([r + N*y for y in (-.088, .088)], [.032, .032], [A1, A0], 'Metal', n=10); aro(m, r + N*.120, S, .026, .008, A1, 'Metal', n=10, n2=4); m.tubo([r + N*.08, r + N*.10], [.010, .010], A2, 'Metal', n=5)
    for i, a in enumerate((1.9, 2.1)): q2, n2 = sup(CADERA, .43, a, .05); m.mechon(q2, uni(V(.2 - .3*i, -1, -.1)), .17, .020, .018, M0, M1, arriba=n2, perfil=((0, .8), (.8, 1), (1, .7)))          # puntas del nudo
    # la llave del pantano, colgada del cinturón
    k, n3 = sup(CADERA, .44, .95, .070); m.pieza('Llave', k, 'Cadera'); d = -Y; aro(m, k + d*.055, n3, .042, .012, O2, 'Metal', n=12, n2=5); m.tubo([k, k + d*.018], [.010, .010], M1, n=5); m.tubo([k + d*.095, k + d*.260], [.013, .013], [O2, O1], 'Metal', n=6); t = uni(np.cross(n3, Y))
    for y, w in ((.215, .040), (.248, .052)): m.caja(k + d*y + t*w*.5, t, Y, n3, (w*.5, .010, .009), O1, 'Metal', b=.3)

def anzuelo(m):
    """El anzuelo del último que quiso pescarlo, de aro en la nariz, con su pedazo de línea y la boya."""
    p = h_(-.215, .000, .850); m.pieza('Anzuelo', p, 'Cabeza'); o = uni(V(-1, 0, .25)); R = .044
    m.tubo([p + V(0, -.040, 0) + (Y*math.cos(a) + V(0, 0, 1)*math.sin(a))*R + o*.012 for a in np.linspace(-.5, 3.9, 13)], [.0085]*11 + [.007, .002], [A0, A1], 'Metal', n=6)
    q = p + V(0, -.040, 0) + (Y*math.cos(-.5) + Z*math.sin(-.5))*R + o*.012; m.tubo([q, q + V(-.012, -.09, -.02), q + V(-.004, -.15, -.015)], [.0035]*3, W1, n=4)
    b = q + V(-.004, -.175, -.015); bola(m, b, .032, lambda u, k, c, n: P1 if u > .5 else BLANCO, n=9); m.tubo([b + Y*.028, b + Y*.050], [.006, .004], A2, n=5)


# ------------------------------------------------------------------------------ el cetro: un remo con clavos y la jaula de luciérnagas
REPOSO_CETRO = V(.80, .985, .44)
def cetro(m):
    g = REPOSO_CETRO; m.pieza('Cetro', g, 'Coco'); m.cetro = dict(g=g, abajo=.965, arriba=1.13); y = lambda v: g + Y*v
    m.tubo([y(v) for v in (-.965, -.60, -.20, .20, .42)], [.036, .034, .033, .034, .038], lambda u, k, c, n: (M0, M1, M0, M1, M0, M0)[k % 6]*(1 - .12*(int(u*11) % 2)), n=8, jit=.05)
    m.loft([ovalo(y(v), X, Z, r, r, n=9, p=2) for v, r in ((-.985, .030), (-.975, .046), (-.880, .046), (-.870, .036))], lambda u, k, c, n: O1 if n[1] > -.5 else O2, 'Metal')          # contera de lata
    for v in np.linspace(-.115, .115, 9): m.tubo([y(v) + (X*math.cos(a) + Z*math.sin(a))*.037 for a in np.linspace(0, TAU, 9)], [.014]*9, CU0 if int(round(v*1000)) % 2 else mz(CU0, CU1, .5), n=5, tapas=(False, False))          # empuñadura
    # la pala: ancha, pintada de rojo con corona dorada, mordida en un borde
    B = [(.36, .040, .034), (.44, .070, .030), (.56, .126, .026), (.74, .160, .023), (.92, .166, .021), (1.04, .150, .020), (1.11, .100, .017), (1.13, .04, .012)]
    def seccion(v):
        w, t = clava(B, v); mor = .100*max(0.0, 1 - ((v - .895)/.105)**2)**.5*(1 - .16*abs(math.sin((v - .79)*44))) if abs(v - .895) < .105 else 0.0; wl = max(.02, w - mor); c = y(v)          # al borde de este lado le falta un mordisco
        return np.array([c + X*w, c + X*w*.80 + Z*t, c + Z*t*1.12, c - X*wl*.80 + Z*t, c - X*wl, c - X*wl*.80 - Z*t, c - Z*t*1.12, c + X*w*.80 - Z*t])
    def col_p(u, k, c, n):
        v = c[1] - g[1]; borde = abs(n[2]) < .5; veta = .92 if k in (1, 6) else 1.0
        if abs(v - .895) < .11 and k in (3, 4): return mz(M0, H0, .55)
        return (P1 if not borde else P2)*veta if .60 < v < 1.0 else ((mz(M0, H1, .25) if not borde else M1)*veta)
    m.loft([seccion(v) for v in (.36, .42, .48, .56, .60, .66, .72, .785, .80, .83, .86, .895, .93, .96, .99, 1.003, 1.04, 1.08, 1.11, 1.13)], col_p, jit=.05)
    for sg in (1, -1):          # la corona pintada, en las dos caras
        o = y(.745) + X*.012 + Z*sg*.028; m.caja(o - Y*.050, X, Y, Z*sg, (.078, .018, .004), O1, 'Pelo', b=.2)
        for x, h in ((-.060, .080), (0, .112), (.060, .080)): m.mechon(o + X*x - Y*.040, Y, h, .026, .006, O1, O0, arriba=Z*sg, perfil=((0, 1), (1, .05)), jit=0)
        for x, h in ((-.060, .052), (0, .084), (.060, .052)): m.gema(o + X*x + Y*h, Z*sg, .012, .005, C0, 'Pelo', n=6)
    for i, (v, L) in enumerate(((.64, .075), (.76, .100), (.88, .095), (1.00, .075))):          # clavos oxidados
        p = y(v) + X*.145; d = uni(X + Y*(.12*(i - 1))); m.tubo([p, p + d*(L*.6 + .02), p + d*(L + .02)], [.013, .012, .002], [A2, A0], 'Metal', n=6)
    for k in range(5): v = .335 + .022*k; m.tubo([y(v) + (X*math.cos(a) + Z*math.sin(a))*(.045 + .002*k) for a in np.linspace(0, TAU, 11)], [.0115]*11, W1 if k % 2 else W2, n=5, tapas=(False, False))          # amarra
    # la jaula de juncos
    k = y(.395) - X*.085 + Z*.020; m.tubo([y(.375) - X*.030, y(.425) - X*.060 + Z*.010, k], [.014, .013, .012], M1, n=6); m.pieza('Jaula', k, 'Cetro'); m.jaula = dict(p=k); c = k - Y*.215; m.jaula['c'] = c
    m.tubo([k, k - Y*.070], [.007, .007], W2, n=4); aro(m, k - Y*.078, X, .018, .006, O1, 'Metal', n=9, n2=4)
    H = [(-.115, .072), (-.10, .088), (0, .102), (.085, .084), (.110, .040)]
    disco(m, c - Y*.118, Y, .084, .014, M1, 'Pelo', n=12, col_canto=M2, arriba=Z); caparazon(m, c + Y*.095, Y, .088, .050, ((-.2, 1.04), (.1, 1.0), (.6, .55), (1, .10)), [M2, M0], n=12, arriba=Z)
    for i in range(9): a = TAU*i/9; o = V(math.sin(a), 0, math.cos(a)); m.tubo([c + Y*v + o*r for v, r in H[:4]], [.0085]*4, M0 if i % 2 else M1, n=5)
    for v, r in ((-.045, .098), (.040, .098)): aro(m, c + Y*v, Y, r, .007, M2, 'Pelo', n=14, n2=4, arriba=Z)
    m.pieza('Bichos', c, 'Jaula')          # las luciérnagas presas
    for i, (x, v, z) in enumerate(((.030, .030, .012), (-.034, -.010, .024), (.010, -.050, -.030), (-.012, .045, -.022))):
        b = c + V(x, v, z); bola(m, b, (.020, .024, .020), BLANCO, 'Luz', n=7, filas=(-.9, -.3, .4, .9), jit=0); m.gema(b + Y*.024, Y, .012, .010, U1, 'Pelo', n=6)
        for s in (1, -1): m.mechon(b + Y*.018, uni(V(s, .4, -.3)), .030, .010, .002, W0, W0, arriba=Z, perfil=((0, .5), (.6, 1), (1, .2)), jit=0)


# ------------------------------------------------------------------------------ los sapos pajes
PAJES = dict(A=V(0, 0, -2.10), B=V(0, 0, -1.49))
def sapo(m, L, c, pal, gordo):
    a0, a1, a2, a3 = pal; k = 1.38 if gordo else 1.22; w = 1.18 if gordo else .92; n = f'Paje{L}'; o = lambda x, y, z: c + V(x*k*w, y*k, z*k)
    m.pieza(n, c, 'Coco'); piel = lambda u, kk, q, nn: mz(C0, C1, .5) if nn[2] > .62 and abs(q[0] - c[0]) < .085*k else mz(a2, a0, min(1, max(0, .45 + .55*nn[1])))
    m.loft([ovalo(o(0, y, z), X, Z, r*k*w, f*k, b*k, n=12, p=2.1) for y, r, f, b, z in ((.030, .050, .050, .050, 0), (.050, .092, .085, .088, 0), (.105, .112, .108, .104, 0), (.165, .098, .092, .090, 0), (.205, .070, .066, .066, 0))], piel, jit=.04)
    for i in range(15):          # la gorguera: una margarita entera
        a = TAU*i/15; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o(0, .200, 0) + d*.045*k, uni(d + Y*(.10 + .12*(i % 2))), .115*k, .026*k, .010, W1, W0, arriba=Y, dobla=V(0, -.12, 0), perfil=((0, .55), (.55, 1.0), (.9, .75), (1, .35)), jit=.02)
    aro(m, o(0, .200, 0), Y, .062*k*w, .018*k, O1, 'Pelo', n=14, n2=5, arriba=Z)
    if gordo:          # botones de semilla y un parche
        for y in (.085, .125, .160): m.gema(o(0, y, .104 - .010*abs(y - .12)*10), Z, .010, .006, P1, 'Pelo', n=6)
    hc = o(0, .300, .010); m.pieza(n + 'Cab', o(0, .215, -.005), n); q_ = lambda x, y, z: hc + V(x*k*w, y*k, z*k)
    m.loft([ovalo(q_(0, y, z), X, Z, r*k*w, f*k, b*k, n=14, p=2.15) for y, r, f, b, z in ((-.030, .118, .118, .090, .008), (.000, .140, .130, .108, .004), (.035, .132, .114, .104, 0), (.066, .098, .080, .084, -.004), (.084, .050, .040, .046, -.006))], lambda u, kk, p, nn: BOCA2 if nn[1] < -.8 else mz(a2, a0, min(1, max(0, .45 + .55*nn[1]))), jit=.04)
    m.tubo([q_(math.sin(a)*.139, -.020 + .016*abs(math.sin(a))**3, math.cos(a)*.128 + .008) for a in np.linspace(-1.35, 1.35, 13)], [.007*k]*13, a3, n=5, jit=0)          # labio ancho
    for x, y, z, r in ((.075, .058, -.050, .013), (-.055, .070, -.055, .011), (.020, .078, -.060, .012), (-.100, .040, -.030, .012), (.105, .030, -.045, .011)): m.gema(q_(x, y, z), uni(V(x*4, 1, z*3)), r*k, .008, a1 if gordo else a3, 'Pelo', n=6, h2=.004)          # verrugas
    m.sapo = getattr(m, 'sapo', {}); m.sapo[L] = dict(k=k, w=w, c=c, hc=hc)
    for s in (1, -1):          # ojos de pelota arriba de la cabeza
        e = uni(V(s*.35, .10, 1)); p = q_(s*.074, .078, .040); bola(m, p - e*.008, .047*k, lambda u, kk, z, nn: mz(a2, a0, .5 + .5*nn[1]), n=10); bola(m, p + e*.012*k, .040*k, BLANCO, n=10, eje=e, jit=.01)
        m.gema(p + e*.050*k, e, .0215*k, .003, NEGRO, 'Pelo', n=10, h2=.006, arriba=Y, aplana=.66); m.gema(p + e*.053*k + V(-.007, .009, 0)*k, e, .0072*k, .002, BLANCO, 'Brillo', n=6)
        m.gema(q_(s*.024, .012, .132), uni(V(s*.3, .3, 1)), .006, .002, a3, 'Pelo', n=5)
    m.pieza(n + 'Cierra', q_(0, .078, .045), n + 'Cab', escala=.002)          # párpados cerrados (duerme, esfuerzo, susto al revés)
    for s in (1, -1): e = uni(V(s*.35, .10, 1)); p = q_(s*.074, .078, .040); bola(m, p + e*.014*k, .0435*k, lambda u, kk, z, nn: mz(a2, a1, .5), n=10, eje=e, jit=.02); m.tubo([p + e*.050*k + (X*math.cos(t)*.030 - Y*math.sin(t)*.012)*k for t in np.linspace(.0, math.pi, 7)], [.0045*k]*7, NEGRO, n=4)
    m.pieza(n + 'Boca', q_(0, -.022, -.050), n + 'Cab')
    m.loft([ovalo(q_(0, y, z), X, Z, r*k*w, f*k, b*k, n=14, p=2.15) for y, r, f, b, z in ((-.030, .124, .124, .075, .008), (-.055, .108, .104, .070, .006), (-.074, .064, .060, .045, .002))], lambda u, kk, p, nn: BOCA if nn[1] > .5 else C1, jit=.03)
    m.loft([ovalo(q_(0, -.030, z), X, Y, r*k, .008, n=8, p=2) for z, r in ((.000, .040), (.060, .045), (.100, .024))], LEN0, jit=.02)
    for l, s in (('D', 1), ('I', -1)):
        b = o(s*.098, .160, .020); m.pieza(n + 'Brazo' + l, b, n); d = uni(V(s*.35, -1, .25))
        m.tubo([b - d*.02, b + d*.045*k, b + d*.100*k, b + d*.145*k], [.026*k, .024*k, .019*k, .020*k], [a1, a0], n=7)
        for t in (-.6, 0, .6): v = uni(d + V(0, 0, 1)*t*.9 + X*s*.15); m.tubo([b + d*.140*k, b + d*.140*k + v*.040*k], [.010*k, .012*k], a0, n=5); m.gema(b + d*.140*k + v*.044*k, v, .014*k, .008, S0 if not gordo else G0, 'Pelo', n=6)
        b = o(s*.088, .078, -.020); m.pieza(n + 'Pata' + l, b, n)
        bola(m, b + V(s*.030, -.008, .010)*k, (.044*k, .052*k, .064*k), lambda u, kk, z, nn: mz(a2, a0, .4 + .6*nn[1]), n=9, eje=uni(V(s*.2, 1, .3)))
        f0 = V(b[0] + s*.050*k, .016, b[2] + .010*k); m.tubo([b + V(s*.045, -.030, -.020)*k, f0 + V(-s*.004, .012, -.018)*k, f0 + V(0, .004, .010)*k], [.026*k, .022*k, .016*k], a1, n=6)
        for t in (-.55, 0, .55): v = uni(V(math.sin(t + s*.25), 0, math.cos(t + s*.25))); m.loft([ovalo(f0 + v*z*k, np.cross(Y, v), Y, r*k, .014, .015, n=7, p=2) for z, r in ((-.02, .014), (.030, .017), (.088, .016), (.104, .010))], [a1, a0], jit=.03)
    if not gordo:          # el heraldo: gorro de chapita con pluma y la correa de la corneta
        g = q_(-.035, .100, -.030); e = uni(V(-.30, 1, -.15)); chapita(m, g + e*.020, e, .066, P1, P2, arriba=Z, dibujo=None)
        m.mechon(g + e*.022 + V(-.045, 0, -.01), uni(V(-.45, 1, -.75)), .200, .026, .010, B1, B0, arriba=uni(V(-1, .1, .5)), dobla=V(0, -.10, -.35), perfil=((0, .25), (.3, .85), (.7, 1.0), (1, 0)))
        m.tubo([o(math.sin(a)*.114, .120 + .055*math.cos(a + .6), math.cos(a)*.112) for a in np.linspace(0, TAU, 15)], [.008]*15, CU0, n=4, tapas=(False, False))
    else:          # el gordo: una curita en cruz en la cabeza (gajes del oficio)
        g = q_(.030, .088, -.004); e = uni(V(.15, 1, .1)); S, N = marco(e, Z)
        for a in (.7, 2.27): d = S*math.cos(a) + N*math.sin(a); m.caja(g + e*.004, d, np.cross(e, d), e, (.044, .013, .004), rgb('#f3c9a0'), b=.4)

def bandejas(m):
    """Cada sapo carga la cola sobre una hojita de nenúfar, con las dos manos; cuando no carga, la lleva a la espalda."""
    m.bandeja = {}
    for L in 'AB':
        q = m.sapo[L]; k = q['k']; R = .185*k*q['w'] + .035; c = q['c'] + V(0, .56, 0); n = f'Hoja{L}'; m.pieza(n, c, 'Coco'); m.bandeja[L] = R
        for rr, y0, y1, col in ((1.0, -.014, .0, L2), (.90, .0, .006, L1)): m.loft([np.array([c + V(math.sin(a), 0, math.cos(a))*R*rr*(1 + .03*math.sin(a*4)) + Y*y for a in (.22 + (TAU - .44)*i/15 for i in range(16))] + [c + Y*y]) for y in (y0, y1)], lambda u, kk, p, nn, col=col: col*(1.05 if kk % 2 else .97), jit=.03)
        A = [.22 + (TAU - .44)*i/15 for i in range(16)]; m.tubo([c + V(math.sin(a), 0, math.cos(a))*R*(1 + .03*math.sin(a*4)) + Y*.012 for a in A], [.016]*16, L0, n=5)
        for i in range(6): a = .22 + (TAU - .44)*(i + .5)/6; m.tubo([c + Y*.008, c + V(math.sin(a), 0, math.cos(a))*R*.92 + Y*.010], [.006, .003], L0, n=4)

def caracola(m):
    """La corneta del heraldo: una concha de caracol. Cuelga en su espalda; para tocar va a la boca."""
    c = PAJES['A'] + V(.0, .150, -.135); m.pieza('Caracola', c, 'PajeA'); P, R = [], []
    for i in range(22): u = i/21; a = TAU*1.9*u; r = .018 + .036*u; P.append(c + V(.030*(1 - u) - .010, r*math.cos(a), r*math.sin(a))); R.append(.010 + .017*u)
    m.tubo(P, R, lambda u, k, q, n: mz(W0, rgb('#f2a35e'), .5*(int(u*30) % 3 == 0) + .3*u), n=8)
    a = TAU*1.9; d = uni(V(-.2, -math.sin(a), math.cos(a))); b = P[-1]; S, N = marco(d, X); m.caracola = dict(c=c, boca=b + d*.10, d=d)
    m.loft([ovalo(b + d*z, S, N, r, r, n=12, p=2) for z, r in ((0, .027), (.040, .036), (.080, .060), (.094, .072))], [rgb('#f2a35e'), W0], tapas=(True, False), jit=.03); m.loft([ovalo(b + d*z, S, N, r, r, n=12, p=2) for z, r in ((.094, .071), (.050, .036), (.02, .02))], [F1, F2], tapas=(False, True), hueco=True)


# ------------------------------------------------------------------------------ efectos (escondidos hasta que un clip los usa)
FX = dict(Estrella=3, Polvo=8, Barro=12, Burbuja=5, Nota=3, Zeta=3, Vapor=4, Luz=6, Sudor=2, Brillo=2)
def efectos(m):
    o = V(0, .8, 0); chico = lambda n, p=None: m.pieza(n, o if p is None else p, 'Coco', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.09, .032), (.20, .068), (.23, .056))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.17, 0), X, Y, Z, (.040, .038, .034), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat, n in ((.170, .070, .042, 'FxSol', 5), (.095, .042, .058, 'Brillo', 5)):
            A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
            for s in (1, -1):
                for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.105, .026), (-.068, .086), (.004, .112), (.068, .082), (.103, .026))], mz(rgb('#c9b78a'), rgb('#9c8a5e'), .5*(i % 2)), jit=.05)
    for i in range(FX['Barro']):          # goterones de barro con su punta
        chico(f'FxBarro{i}'); k = .8 + .28*(i % 3)
        m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k, n=7, p=2, fase=.3*i) for y, r in ((-.060, .016), (-.040, .046), (.0, .056), (.040, .034), (.085, .004))], lambda u, kk, c, n: mz(Q2, Q0, max(0, n[1])*.8), 'Barro', jit=.05)
    for i in range(FX['Burbuja']):
        chico(f'FxBurbuja{i}'); bola(m, o, .070, lambda u, k, c, n: mz(Q1, Q0, .5 + .5*n[1]), 'Barro', n=9); m.gema(o + V(-.028, .045, .040), uni(V(-.4, .7, .6)), .014, .004, BLANCO, 'Brillo', n=6)
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); col = rgb('#fff3c4')
        m.loft([ovalo(o + V(0, 0, z), X, Y, .038, .029, n=10, p=2, fase=.3) for z in (-.010, .010)], col, 'FxSol', jit=0); m.caja(o + V(.032, .075, 0), X, Y, Z, (.0075, .075, .0085), col, 'FxSol', b=.3); m.caja(o + V(.056, .138, 0), uni(V(1, -.6, 0)), uni(V(.6, 1, 0)), Z, (.030, .0095, .0085), col, 'FxSol', b=.3)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .064, 0), X, Y, Z, (.064, .016, .015), BLANCO); m.caja(o - V(0, .064, 0), X, Y, Z, (.064, .016, .015), BLANCO); d = uni(V(.098, .112, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.075, .016, .0147), BLANCO)
    for i in range(FX['Vapor']):          # bufido de rabia por la nariz y por la corona
        chico(f'FxVapor{i}')
        for dx, dy, r in ((0, 0, .058), (.055, .016, .046), (-.050, .012, .042), (.018, .048, .040)): bola(m, o + V(dx, dy, 0), r, lambda u, k, c, n: mz(rgb('#e9e4dc'), BLANCO, .5 + .5*n[1]), n=8, jit=.03)
    for i in range(FX['Luz']):          # una luciérnaga libre
        chico(f'FxLuz{i}'); bola(m, o, (.030, .036, .030), BLANCO, 'Luz', n=7, filas=(-.9, -.3, .4, .9), jit=0); m.gema(o + Y*.036, Y, .018, .015, U1, 'Pelo', n=6)
        for s in (1, -1): m.mechon(o + Y*.026, uni(V(s, .5, -.2)), .060, .018, .003, W0, W0, arriba=Z, perfil=((0, .5), (.6, 1), (1, .2)), jit=0)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .018), (0, .021), (.018, .012), (.038, .001))], [B0, BLANCO], 'Barro', jit=.02)
    for i in range(FX['Brillo']):          # el "ting" del diente de oro
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .150 if k % 2 == 0 else .070; [m.mechon(o, d*s, L, .014, .010, BLANCO, BLANCO, 'Brillo' and Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    chico('FxMoco'); bola(m, o, .11, lambda u, k, c, n: mz(rgb('#a9dcd8'), BLANCO, .4 + .5*n[1]), 'Barro', n=12); m.gema(o + V(-.045, .060, .070), uni(V(-.4, .6, .7)), .022, .004, BLANCO, 'Brillo', n=6)          # la burbuja al dormir
    # tajos: medialunas del remo y de la cola (en el plano xz, abiertas hacia +z)
    for i, (R, w, a0, a1) in enumerate(((1.0, .17, -1.25, 1.25), (1.0, .13, -1.9, 1.9))):
        chico(f'FxTajo{i}'); n = 20
        for mat, r_, w_, h in (('FxTajo', R, w, .012), ('Brillo', R*1.012, w*.34, .020)):
            Q = []
            for k in range(n + 1): u = k/n; a = a0 + (a1 - a0)*u; f = math.sin(math.pi*u)**.6*(.35 + .65*u); d = V(math.sin(a), 0, math.cos(a)); Q.append(np.array([o + d*(r_ + .02), o + d*(r_ - w_*f*.5) + Y*h*f, o + d*(r_ - w_*f - .002), o + d*(r_ - w_*f*.5) - Y*h*f]))
            m.loft(Q, BLANCO, mat, jit=0, jit_p=0)
    # la marca real en el suelo: aro rojo con una corona adentro
    chico('FxMarca')
    for R, g in ((.86, .022), (.74, .010)): aro(m, o + Y*.006, Y, R, g, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z)
    m.caja(o + V(0, .006, -.20), X, Y, Z, (.27, .005, .045), BLANCO, 'FxRojo', b=.2, jit=0)
    for x, L in ((-.20, .30), (0, .42), (.20, .30)): m.mechon(o + V(x, .006, -.15), Z, L, .095, .005, BLANCO, BLANCO, arriba=Y, mat='FxRojo', perfil=((0, 1), (1, .04)), jit=0)
    chico('FxOnda'); aro(m, o + Y*.02, Y, 1.0, .035, rgb('#d8c79a'), 'Pelo', n=40, n2=5, arriba=Z)          # onda del golpe
    for i in range(20): a = TAU*i/20; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o + d*.98, uni(d + Y*.9), .16, .05, .03, Q1, Q0, arriba=Y, mat='Barro')
    chico('FxCharco')          # el barro que se abre
    for r, y, c in ((1.0, .008, Q3), (.88, .014, Q2), (.62, .018, Q3), (.40, .021, rgb('#1d140d'))): m.loft([np.array([o + V(math.sin(a), 0, math.cos(a))*r*(1 + .05*math.sin(a*5 + r*7)) + Y*yy for a in (TAU*k/26 for k in range(26))]) for yy in (y - .010, y)], c, 'Barro', jit=.04)
    # las fauces del pantano: una quijada de barro que sale del suelo (arriba y abajo), con raíces por dientes
    for nm, s in (('FxFauceA', 1), ('FxFauceB', -1)):
        chico(nm); R = .80; n = 16; Q = []          # media argolla gorda que se afina en las bisagras; acostada en el suelo, abierta hacia afuera (s*z)
        for k in range(n + 1):
            a = -math.pi/2 + math.pi*k/n; f = math.cos(a)**.55*.86 + .14; d = V(math.sin(a), 0, s*math.cos(a)); c = o + d*R*V(1, 1, 1.18); Q.append(np.array([c + d*.15*f - Y*.02, c + d*.10*f + Y*.17*f, c - d*.06*f + Y*.20*f, c - d*.13*f + Y*.10*f, c - d*.12*f - Y*.04, c + d*.05 - Y*.06]))
        F = []          # el paladar: un cuenco de barro que panza hacia afuera; al cerrarse, las dos mitades hacen una cabezota maciza
        for j in range(6):
            v = j/5; f = math.cos(v*math.pi/2)**.75; F.append(np.array([o + V(math.sin(a)*R*.99*f, -.46*math.sin(v*math.pi/2) - .01, s*(math.cos(a)*R*1.16*f + .16*(1 - f))) for a in np.linspace(-math.pi/2, math.pi/2, 15)] + [o + V(0, -.46*math.sin(v*math.pi/2) - .01, 0)]))
        m.loft(F, lambda u, kk, c, nn: mz(Q2, Q1, lim_((c[1] - o[1])/-.46*.8 + .10*math.sin(c[0]*9 + c[2]*7))), 'Barro', tapas=(True, True), jit=.05)
        for j in range(3):          # surcos del paladar
            z = s*(.22 + .22*j); w = R*.78*math.sqrt(max(.05, 1 - (z/(R*1.16))**2)); m.tubo([o + V(x*w, .012 + .03*(1 - x*x), z + s*.05*(1 - x*x)) for x in np.linspace(-1, 1, 7)], [.012, .024, .030, .032, .030, .024, .012], mz(Q3, P1, .45), 'Barro', n=5)
        m.loft(Q, lambda u, kk, c, nn: mz(Q2, Q0, .25 + .6*max(0, nn[1])) if kk != 3 else Q3, 'Barro', jit=.08)
        for k in range(1, n):          # dientes de raíz: los más largos adelante; miran hacia arriba (al cerrarse, hacia el medio)
            a = -math.pi/2 + math.pi*k/n; f = .45 + .55*math.cos(a); d = V(math.sin(a), 0, s*math.cos(a)); c = o + d*R*V(1, 1, 1.18) + Y*.15*f; L = (.30 if k % 2 else .20)*f + .05; colmillo(m, c, uni(Y - d*.10), L, .052*f + .012, -d*.12, (Q0, H0), 'Cuerno', 6)
        for k in (2, 5, 8, 11, 14): a = -math.pi/2 + math.pi*k/n; f = math.cos(a)**.55*.86 + .14; d = V(math.sin(a), 0, s*math.cos(a)); c = o + d*(R + .13*f)*V(1, 1, 1.18) + Y*.10*f; m.mechon(c, uni(d + Y*.3), .16*f, .06*f, .05*f, Q1, Q0, arriba=Y, mat='Barro')          # escamas de barro
        for x in (-.30, .30):          # ojos: dos brasas hundidas en el barro, una pareja en cada quijada (se ve de los dos lados)
            c = o + V(x, -.30, s*.80); d = uni(V(x*.5, -.55, s*.85)); bola(m, c - d*.02, (.135, .125, .135), lambda u, kk, q, nn: mz(Q1, Q0, .5 + .5*nn[2]*s), 'Barro', n=10); m.gema(c + d*.125, d, .072, .014, Q3, 'Barro', n=9, h2=.01, arriba=V(0, 0, s)); m.gema(c + d*.138, d, .052, .012, BLANCO, 'FxRojo', n=8, h2=.01, arriba=V(0, 0, s), aplana=.62)
        for x, z, k in ((-.10, 1.02, .9), (.14, .98, 1.0), (.0, .62, 1.2), (-.42, .45, .9), (.44, .52, 1.0), (.05, .30, .9)): c = o + V(x, -.46*(1 - (z/1.1)**2)**.5*.9 - .02, s*z*.86); m.mechon(c, uni(V(x*.4, -.9, s*.4)), .15*k, .06*k, .05*k, Q1, Q0, arriba=V(0, 0, s), mat='Barro')


SUELTAS = ('Fx', 'Globo', 'Pupila', 'Parpado', 'Bajo', 'Equis', 'Mareo', 'Risa', 'Ojo', 'Cetro', 'Jaula', 'Bichos', 'Paje', 'Caracola', 'Hoja')
def lim_(x): return max(0.0, min(1.0, float(x)))

def construir(con_clips=True, solo=None):
    m = Modelo(NOMBRE, 23); materiales(m); m.angulo = ANGULO
    tronco(m); piernas(m); brazos(m); cola(m); cabeza(m); ojos(m); corona(m); capa(m); collar(m); medalla(m); cinturon(m); anzuelo(m); cetro(m); sapo(m, 'A', PAJES['A'], (S0, S1, S2, S3), False); sapo(m, 'B', PAJES['B'], (G0, G1, G2, G3), True); bandejas(m); caracola(m); efectos(m); import tirano_efectos; tirano_efectos.efectos(m)
    luz = dict(sin_mats=('Brillo', 'Luz', 'FxRojo', 'FxSol', 'FxTajo', 'Pompa', 'Haz'), minimo=.42, gama=.80, tinte=(1.0, .93, .88))
    m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith(SUELTAS)], dist=.55, **luz)
    for g in (('Cetro', 'Jaula', 'Bichos'), ('PajeA', 'Caracola'), ('PajeB',), ('HojaA',), ('HojaB',)): m.hornear_luz(sin_piezas=[n for n in m.orden if not n.startswith(g)], dist=.16, suelo=-1e9, **luz)
    for g in ('FxFauceA', 'FxFauceB', 'FxOla'): m.hornear_luz(sin_piezas=[n for n in m.orden if n != g], dist=.25, suelo=-1e9, **luz)
    if con_clips:
        import tirano_ataques as A; A.animar(m, solo)
    else: m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0))})
    return m

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cocodrilo/Cocodrilo_tirano.glb'); os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
    quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(','))); print(m.escribir(ruta), ruta, len(m.orden), 'piezas')
