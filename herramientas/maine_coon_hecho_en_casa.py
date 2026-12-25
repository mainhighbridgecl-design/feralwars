"""Lo que el Maine Coon se había hecho en casa: corona de papel, collar de pulsera, cinto de cordel, taparrabo de su mantita, ovillo y venda.

NO SE USA. Rober pidió (24-dic-2026) que sin equipo el gato no lleve nada: cada cosa aparece solo cuando la tiene equipada. Queda guardado por si alguna
de estas piezas se vuelve un ítem de verdad. Cada función dibuja sobre las piezas del modelo de maine_coon_vivo.py; el detalle que calzaba con el pelo
(más corto donde cuelga algo, claro para el cordel) está en la versión 60df2da5 de maine_coon_pelaje.py.
"""
from maine_coon_pelaje import *

def corona(m):
    """La corona del rey: una tira de papel cortada con tijera, pegada con cinta y pintada con crayones. Le queda chica y ladeada, y una punta ya se le dobló."""
    m.en('Copete'); c = h_(.016, .258, .092); ey = uni(V(.24, 1, .12)); ex = uni(X - ey*ey[0]); ez = np.cross(ex, ey); r0, r1, h0, h1 = .124, .164, .080, .192; N = 7; dob = 2.5
    def f_(g, h):
        a = math.radians(g); t = h/h1; r = r0 + (r1 - r0)*t; k = max(0.0, (h - h0)/(h1 - h0)); d = ex*math.sin(a) + ez*math.cos(a); i = g/360*N; q = max(0.0, 1 - abs(((i - dob + N/2) % N) - N/2)*2)
        return c + ey*(h - .055*k*k*(q > 0)) + d*(r + .085*k*k*(q > 0) + .003*math.sin(3*a))
    f = superficie(f_, lambda g, h: c + ey*h); esc = (math.radians(1)*.144, 1.0); P = [(0, 0, 1)]
    for i in range(N + 1): P.append((360*i/N, 0, 1))
    for i in range(N, 0, -1): a, w = 360*(i - .5)/N, 360/N; P += [(a + w*.5, h0 - .006, 1), (a + w*.05, h1 - .010*((i*3) % 4)/3, 1), (a - w*.04, h1 - .010*((i*3) % 4)/3, 1)]
    P += [(0, h0 - .006, 1)]; papel = lambda u, v, p, n, d: mz(C0, C1, .35 + .35*((int(u/17) + int(v/.03)) % 2)); placa(m, f, [q[:2] for q in P[1:]], du=360/21, dv=.044, grosor=.0060, col=papel, mat='Pelo', dentro=C2, esc=esc, jit=.02)
    alza = .0035; cra = lambda L, col, w=.0062: m.trazo([(p + n*alza, n) for p, n in (f(g, h) for g, h in L)], w, .0030, col, 'Pelo', lambda u: .75 + .25*math.sin(u*23))
    for i in range(N): a, w = 360*(i + .5)/N, 360/N; cra([(a - w*.43, .062), (a - w*.24, .096), (a - w*.02, .136), (a + w*.02, .136), (a + w*.24, .096), (a + w*.43, .062)], R1 if i % 2 == 0 else mz(R1, R2, .4), .0078)       # el borde de las puntas, en crayón rojo
    cra([(g, .016 + .003*math.sin(g*.11)) for g in np.linspace(2, 358, 44)], B4, .0076); cra([(g, .035 + .003*math.sin(g*.13 + 1)) for g in np.linspace(2, 358, 44)], B3, .0054)
    for i in range(N):                                                                                                 # las joyas: un manchón de cada color
        a = 360*(i + .5)/N; p, n = f(a, .073); S = uni(np.cross(Y, n)); U = np.cross(n, S); col = (G1, T1, R1, G1, B3, T1, G2)[i]; m.loft([np.array([p + n*(.004 + z) + (S*math.cos(t)*(1 + .10*math.sin(3*t + i)) + U*math.sin(t))*rr for t in (2*math.pi*(q + .5)/9 for q in range(9))]) for z, rr in ((-.004, .0225), (.002, .0215), (.0040, .0135))], col, 'Pelo', jit=.05)
    p, n = f(162, .044); S = uni(np.cross(Y, n)); U = np.cross(n, S); q = lambda x, y, z=0: p + n*(.0075 + z) + (S*x + U*y)*1.25; Q = [q(-.030, -.030), q(.026, -.036), q(.032, .030), q(-.024, .036)]; tela(m, [[(Q[0], n), (Q[1], n)], [(Q[3], n), (Q[2], n)]], .002, mz(C3, C1, .35), 'Pelo', jit=.02)                                          # la cinta de pegar, atrás



def cuerda_cinto(m):
    """El cinto es un cordel de dos vueltas, con el nudo sobre la cadera derecha."""
    m.en('Cadera'); yy = lambda g, k: .874 + k + .010*math.cos(math.radians(g - 40)); c0, c1 = mz(C3, L0, .25), mz(C2, C3, .5)
    for k in (-.013, .015): cuerda(m, [P_CL(g, yy(g, k), .046) for g in np.linspace(-32, 328, 41)], .0155, c0, c1, n=5)
    g = -32; d = polar(g); s = uni(np.cross(Y, d)); p = P_CL(g, yy(g, 0), .058); bola(m, p, (.030, .026, .022), c1, n=8, eje=uni(s + Y*.3), jit=.05); cuerda(m, [p + s*x + Y*y + d*z for x, y, z in ((-.026, .020, .004), (0, .030, .014), (.026, .014, .010), (.020, -.016, .012), (-.010, -.026, .010))], .0105, c1, c0, n=5)
    for x, L in ((-.018, .150), (.016, .115)):
        q = [p + s*(x + .020*math.sin(t*3 + x*40)*t) - Y*(.012 + L*t) + d*(.012 + .018*math.sin(math.pi*t)) for t in np.linspace(0, 1, 7)]; cuerda(m, q, .0095, c0, c1, n=5)
        for a in (-1, 0, 1): m.mechon(q[-1] + Y*.006, uni(-Y + s*a*.35 + d*.05), .034, .006, .005, c1, C2, arriba=d, quilla=.8)

def retazo(m):
    """Un pedazo de la mantita: el que le sobró cuando la cortó para que le cupiera de capa."""
    m.en('Tabardo'); F, C = 10, 8; Lt = .262; z0 = P_CL(0, .860, .066)[2]; malla = []
    for i in range(F):
        t = i/(F - 1); f = []
        for j in range(C): x = j/(C - 1) - .5; f.append((V(x*(.215 + .030*t) + .006*math.sin(t*3), .888 - (Lt + .040*x)*t, z0 + .046*t + .013*math.sin(j*1.5 + t*3.4)*t - .115*x*x*(1 - .35*t)), Z))
        malla.append(f)
    cu = lambda u, v, c, n: (C1 if int(v*40 + u*30) % 2 else C2) if u > .90 or v < .07 or v > .93 else (T1, T2, T3)[(int(u*3.4)*2 + int(v*3.2)) % 3] if (int(u*3.4), int(v*3.2)) != (1, 2) else R2
    tela(m, malla, .012, cu, jit=.05); P = [malla[-1][j][0] for j in range(C)]
    for x in np.linspace(.02, .98, 15): k = x*(C - 1); a = min(C - 2, int(k)); q = mz(P[a], P[a + 1], k - a); m.mechon(q + Z*.006 + Y*.008, uni(-Y + X*(x - .5)*.2 + Z*.15), .046, .010, .007, C1, C0, arriba=Z, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))
    f = superficie(lambda x, y: V(x, .755 + y, np.interp(x, [malla[5][j][0][0] for j in range(C)], [malla[5][j][0][2] for j in range(C)]) + .012 - y*.17), lambda x, y: V(0, .755, 0))
    est = [(.038*math.sin(math.pi*i/5)*(1 if i % 2 == 0 else .46) - .034, .038*math.cos(math.pi*i/5)*(1 if i % 2 == 0 else .46) + .008) for i in range(10)]; bisel(m, f, est, [(0, 0), (.005, .008), (.014, .010)], .020, .020, lambda *q: G1, 'Pelo', (1, 1))
    m.tubo([malla[0][j][0] + Y*.006 + Z*.006 for j in range(C)], [.012, .016, .017, .017, .017, .017, .016, .012], T2, 'Pelo', n=6, jit=.05)                  # la vuelta que da por encima del cordel


def ovillo_afuera(m):
    """El ovillo, sin faldón que lo sostenga: más gordo y colgando por afuera del pelo del muslo."""
    az = random.Random(6); m.en('Ovillo'); d = polar(64); c = P_CL(64, .765, .195); r = .084; bola(m, c, r, R2, n=12, jit=.04)
    for i in range(10): e = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); S, N = marco(e, Y); h = az.uniform(-.5, .5)*r; q = math.sqrt(max(0, 1 - (h/r)**2))*r + .004; m.tubo([c + e*h + (S*math.cos(t) + N*math.sin(t))*q for t in np.linspace(0, 2*math.pi, 17)], [.0072]*17, R1 if i % 3 else R0, 'Pelo', n=4, tapas=(False, False), jit=.04)
    m.tubo([P_CL(64, .876, .052), P_CL(64, .862, .110), c + Y*(r + .030), c + Y*(r - .010)], [.0085]*4, R1, 'Pelo', n=5); m.tubo([c + V(.02, -.060, .05), c + V(.05, -.125, .055), c + V(.03, -.190, .04), c + V(.06, -.255, .055)], [.0065, .006, .006, .0035], R1, 'Pelo', n=4)


def collar(m):
    """Su primer collar, de pulsera en la muñeca izquierda, con hebilla y chapita."""
    C, W = CODO, MUNECA; e = uni(W - C); m.en('AntebrazoD'); ra = lambda t: float(np.interp(t, (.10, .34, .66, .90, 1.02), (.096, .104, .090, .076, .070)))
    r = ra(.93) + .026; S, N = marco(e, V(1, .35, -.35)); q = lambda t, k: ovalo(mz(C, W, t), S, N, r + k, r + k, n=14, p=2.1, fase=.5); m.loft([q(.835, -.014), q(.848, .003), q(.978, .001), q(.988, -.016)], lambda u, k, c, n: R1 if k % 7 else R2, 'Pelo', jit=.04)
    for t in (.862, .964): m.tubo([mz(C, W, t) + (S*math.cos(a) + N*math.sin(a))*(r + .0035) for a in np.linspace(0, 2*math.pi, 21)], [.0042]*21, R3, 'Pelo', n=4, tapas=(False, False), jit=.02)
    o = uni(V(.45, .15, 1) - e*np.dot(V(.45, .15, 1), e)); p = mz(C, W, .913) + o*(r + .006); s = np.cross(o, e); P = [p + s*x + e*y for x, y in ((-.030, -.030), (.030, -.030), (.030, .030), (-.030, .030), (-.030, -.030))]; m.tubo(P, [.0068]*5, G1, 'Metal', n=5, tapas=(False, False), jit=.02); m.tubo([p - s*.030, p + s*.020], [.0045, .0040], G2, 'Metal', n=5)
    o2 = uni(o*.80 - s*.60); p2 = mz(C, W, .950) + o2*(r + .004); aro(m, p2 + o2*.010 - Y*.006, s*.3 + e*.6 + o2*.2, .013, .0036, G1, n=9, n2=4); d = uni(-Y + o2*.25); ce = p2 + o2*.020 + d*.054; disco(m, ce, o2, .040, .0070, G1, n=12, col_canto=G2); [bola(m, ce + o2*.0075 + (uni(np.cross(Y, o2))*x + d*y)*.040, (.0088*k, .0088*k, .0040), G3, 'Metal', n=6, eje=o2, jit=.02) for x, y, k in ((0, .26, 1.35), (-.46, -.16, .72), (0, -.40, .72), (.46, -.16, .72))]

def venda(m, sg=-1):
    """La canilla derecha vendada."""
    R, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R); rc = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.092, .104, .102, .088, .082, .084))); m.en('CanillaI' if sg < 0 else 'CanillaD')
    S, N = marco(e, Z)
    for i, t in enumerate(np.arange(.62, .97, .078)): r = rc(t) + .018; q = lambda tt, r_: np.array([p + e*.016*(1 if i % 2 else -1)*np.dot(uni(p - mz(R, K, tt)), S) for p in ovalo(mz(R, K, tt), S, N, r_, r_, n=12, p=2.2, fase=.5)]); m.loft([q(t - .050, r - .012), q(t - .034, r + .002), q(t + .034, r), q(t + .050, r - .013)], mz(C1, C2, .45) if i % 2 else mz(C0, C1, .6), jit=.05)
    a = uni(V(-1, 0, .5)); p = mz(R, K, .72) + a*(rc(.7) + .026); s = uni(np.cross(Y, a)); bola(m, p, (.020, .017, .013), C2, n=7, eje=a, jit=.05)
    for x, L_ in ((-.45, .095), (.35, .075)): m.mechon(p, uni(-Y + s*x + a*.35), L_, .015, .006, C1, C2, arriba=a, dobla=-a*.3, quilla=.8, perfil=((0, .6), (.3, 1), (.9, .85), (1, .5)))
