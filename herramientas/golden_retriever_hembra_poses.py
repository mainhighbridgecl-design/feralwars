"""golden_retriever_hembra_poses.py: las posturas del boceto de la Golden Retriever hembra, sus caras y sus efectos (el corazón de enredadera, la ronda de flores, el hoyo)."""
import golden_retriever_hembra as H
from golden_retriever_hembra import *
import golden_retriever_hembra_ropa as R
from golden_retriever_hembra_ropa import copihue, margarita, flor, hoja, hueso, abejorro, sube, ramita
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)

# ============================================================================== efectos
def materiales_fx(m): m.material('Sana', (.10, .16, .08), emis=(.10, .84, .20), fuerza=1.15, rug=.5); m.material('Polen', (.3, .22, .06), emis=(1.0, .74, .22), fuerza=1.0, rug=.5)
def rizo(m, p, d, r, col, vueltas=1.6, w=.008):
    """Un zarcillo: el resorte con que se agarra la enredadera."""
    d = uni(d); S, N = marco(d, Y); m.tubo([p + d*r*2.6*t + (S*(1 - math.cos(a)) + N*math.sin(a))*r*(1 - .75*t) for t, a in ((i/16, 2*math.pi*vueltas*i/16) for i in range(17))], [w*(1 - .7*i/16) for i in range(17)], col, 'Tela', n=5, jit=.03)
def corazon(m, c=(.13, .13, -.74), ax=.0880, ay=.0985, copi=True):
    """El corazón de primavera: del hueso que enterró salen dos enredaderas que se buscan y se juntan arriba."""
    materiales_fx(m); m.pieza('Corazon', (0, 0, 0)); c = np.asarray(c, float); az = random.Random(21); f = lambda t: V(16*math.sin(t)**3*ax, (13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t) + 17)*ay, .05*math.sin(t*5))
    for sg in (1, -1):
        g = lambda u, sg=sg: c + f(math.pi*(1 - u*.985))*V(sg, 1, 1) + V(0, 0, .03*sg); K = 46; U = np.linspace(0, 1, K + 1); m.tubo([g(u) for u in U], [float(np.interp(u, (0, .3, .75, 1), (.070, .056, .042, .014))) for u in U], lambda u, k, cc, n: mz(R.V4, R.V2, sube(n, .45, .5, .25)), 'Tela', n=8, jit=.06)
        def marc(u): p = g(u); d = uni(g(min(1, u + .01)) - g(max(0, u - .01))); o = uni((p - c - V(0, 1.55, 0))*V(1, 1, .1)); o = uni(o - d*np.dot(o, d)); return p, d, o, np.cross(d, o)
        for k_, f0, r0 in ((0, 0, .026), (1, math.pi, .019)): P = []; [P.append(p + (o*math.cos(a) + s*math.sin(a))*.062*(1 - .5*u)) for u, a in ((u, u*30 + f0) for u in np.linspace(.0, .96, 90)) for p, d, o, s in (marc(u),)]; m.tubo(P, [r0*(1 - .6*i/89) for i in range(90)], lambda u, k, cc, n: mz(R.V3, R.V1, sube(n, .45, .5, .25)), 'Tela', n=5, jit=.05)
        for i in range(48):                                                                                             # hojas
            u = .03 + .95*i/47; p, d, o, s = marc(u); a = i*2.4; e = uni(o*math.cos(a) + s*math.sin(a)*.6 + Z*.35); hoja(m, p + e*.040, uni(e*.9 + d*.55), uni(Z + e*.3), az.uniform(.13, .20)*(1 - .25*u), .058, R.V3 if i % 3 else R.V4, (R.V1, R.V0, R.V2)[i % 3], dobla=-.18)
        if copi:
            for u, L, k in ((.16, .17, 1), (.30, .22, -1), (.44, .24, 1), (.57, .23, -1), (.68, .26, 1), (.79, .24, 1), (.89, .20, -1), (.985, .23, 1)):
                p, d, o, s = marc(u); q = p + Z*.075 + o*.05*k; e = q - Y*.055 + Z*.02; m.tubo([p, q + Y*.02, e], [.012, .010, .009], R.V3, 'Tela', n=5); copihue(m, e, uni(-Y + Z*.28 + V(sg*.10*k, 0, 0)), L, L*.31, giro_=u*20, vuelo=1.2)
        for i, u in enumerate((.10, .22, .37, .50, .62, .73, .84, .94)):
            p, d, o, s = marc(u); q = p + Z*.085 - o*.03*(1 if i % 2 else -1); (margarita(m, q, uni(Z + Y*.2), .072) if i % 2 else flor(m, q, uni(Z + Y*.2), .066, 5, R.F2, R.F0)); rizo(m, p + o*.05, uni(o + d*.3), .035, R.V1, 1.6)
        for i in range(30): u = az.random(); p, d, o, s = marc(u); s_ = az.uniform(.007, .015); m.gema(p + V(az.uniform(-.24, .24), az.uniform(-.20, .20), az.uniform(-.05, .30)), Y, s_, s_*1.4, V(1, 1, 1), 'Sana' if i % 3 == 0 else 'Polen', n=4, jit=0, jit_p=0)
def brote(m, p, k=1.0, luz=True):
    """Lo que ella pone en la mano de cada herido: una semilla que ya decidió ser flor."""
    materiales_fx(m); m.pieza('Brote', (0, 0, 0)); p = np.asarray(p, float); bola(m, p, (.050*k, .026*k, .046*k), H.T_2, 'Pelo', n=10, jit=.08); t = p + Y*.100*k + X*.008; m.tubo([p, p + Y*.05*k - X*.008, t], [.010*k, .009*k, .008*k], R.V2, 'Tela', n=6); [hoja(m, t, uni(X*s + Y*.75 + Z*.2), uni(Y*.6 - X*s*.6 + Z*.6), .110*k, .044*k, R.V2, R.V0, dobla=-.25) for s in (1, -1)]
    if luz: az = random.Random(4); [m.gema(t + V(az.uniform(-.16, .16), az.uniform(-.04, .34), az.uniform(-.12, .14))*k, Y, s, s*1.4, V(1, 1, 1), 'Sana' if i % 2 else 'Polen', n=4, jit=0, jit_p=0) for i, s in ((i, az.uniform(.006, .013)) for i in range(22))]
def ronda(m, r=1.10):
    """La ronda de flores: donde toca el bastón, el suelo florece en círculo. Las raíces de adentro son las que enredan."""
    materiales_fx(m); m.pieza('Ronda', (0, 0, 0)); az = random.Random(5); P = lambda a, k=1.0, y=0.0: V(math.sin(a)*r*k, y, math.cos(a)*r*k*.96); R.aro(m, V(0, .014, 0), Y, r*.97, .016, V(1, 1, 1), 'Sana', n=64, n2=5); R.aro(m, V(0, .012, 0), Y, r*.72, .008, V(1, 1, 1), 'Sana', n=56, n2=5)
    for i in range(26):
        a = 2*math.pi*i/26 + .06; p = P(a, 1 + .05*math.sin(i*2.1)); h = .15 + .15*((i*7) % 5)/4; t = p + Y*h; m.tubo([p - Y*.02, p + Y*h*.5 + V(.012, 0, 0), t], [.012, .010, .009], R.V2, 'Tela', n=5); [hoja(m, p + Y*h*.35, uni(V(math.cos(a)*s, .7, -math.sin(a)*s)), uni(Y + V(math.sin(a), 0, math.cos(a))*.5), .085, .030, R.V3, R.V0, dobla=-.2) for s in (1, -1)]; n = uni(Y + V(math.sin(a), 0, math.cos(a))*.55)
        (margarita(m, t, n, .062) if i % 3 == 0 else flor(m, t, n, .062, 5, R.F2, R.F0) if i % 3 == 1 else flor(m, t, n, .058, 6, R.AM2, R.AM0, R.AM3)); m.gema(p + Y*(h + .10 + .10*az.random()), Y, .011, .018, V(1, 1, 1), 'Sana', n=5)
    for i in range(12): a = 2*math.pi*i/12; o = V(math.sin(a), 0, math.cos(a)); s = np.cross(o, Y); f = superficie(lambda x, y, p=P(a, .845, .012), o=o, s=s: p + s*x - o*y, lambda x, y, p=P(a, .845): p - Y); huella(m, f, 0, 0, .055, V(1, 1, 1), mat='Sana', alto=.010)
from golden_retriever_hembra_ropa import huella
def luz_flor(m, c, N, r):
    """La señal que deja cuando sana: su flor de ocho pétalos con la huella adentro."""
    materiales_fx(m); m.pieza('Senal', (0, 0, 0)); N = uni(N); U = uni(Y - N*N[1]); S = np.cross(U, N); c = np.asarray(c, float)
    for z in (1, -1): f = superficie(lambda x, y, z=z: c + S*x*z + U*y, lambda x, y, z=z: c - N*z); R.emblema(m, f, 0, 0, r, col=lambda i, j, cc, n: V(1, 1, 1), cen=V(1, 1, 1)*.10, mat='Sana', alto=.014)
def terrones(m, c, d, n=46, abre=.55, L=1.0, semilla=3):
    """La tierra que vuela cuando cava."""
    m.pieza('Terrones', (0, 0, 0)); az = random.Random(semilla); d = uni(d); S, N = marco(d, Y); c = np.asarray(c, float)
    for i in range(n): t = az.random(); a = az.uniform(0, 6.28); q = c + d*L*t + (S*math.cos(a) + N*math.sin(a))*abre*t*az.random() - Y*.45*L*t*t; s = az.uniform(.018, .062)*(1 - .4*t); m.gema(q, uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))), s, s*.7, mz(H.T_3, H.T_0, az.random()), 'Pelo', n=6, h2=s*.6)
def hoyo(m, c, r):
    m.pieza('Hoyo', (0, 0, 0)); c = np.asarray(c, float); az = random.Random(2); n = 16; K = [1 + az.uniform(-.10, .10) for _ in range(n)]; an = lambda k, h: np.array([c + V(math.cos(t)*r*k*K[i], h, math.sin(t)*r*k*K[i]*.85) for i, t in enumerate(2*math.pi*j/n for j in range(n))]); m.loft([an(1.45, -.02), an(1.18, .085), an(.92, .070), an(.70, .012), an(.05, .010)], lambda u, k, cc, nn: mz(H.T_3, H.T_0, min(1, max(0, .25 + .5*nn[1] + .2*nn[2]))) if u < .55 else H.T_3*.55, 'Pelo', jit=.08)
def mancha(m):
    """Tierra fresca en la punta de la nariz: la prueba."""
    m.en('Cabeza'); q = en_cara(m, 0, -3, ('Nariz', 'Cabeza'));
    if q: [m.gema(q[0] + V(x, y, .002), q[1], s, .006, mz(H.T_1, H.T_2, .5), 'Pelo', n=7) for x, y, s in ((.004, .022, .022), (-.022, .010, .012), (.026, .034, .010))]

# ============================================================================== posturas de pie, una por clase
def quieta():
    """Parada como en el juego, con el bastón plantado al lado y la cadera a un costado."""
    Q, a = baston_en(-.620, .285, (-.05, .02), .86); return dict(traje='chaman', p=con(**QUIETA, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=man((.545, .790, .190), (-.45, .30, .84), (.30, -.92, .25), .16)), viento=V(.05, 0, -.08), arma=1)
def desarmada(): d = quieta(); d['p'] = con(d['p'], manoI=man((-.545, .790, .190), (.45, .30, .84), (-.30, -.92, .25), .16)); d.pop('arma'); return d
def guardiana():
    Q, a = baston_en(-.625, .255, (-.04, .02), .86); return dict(gorguera=.80, traje='guardian', p=con(**QUIETA, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=ase(1, V(.520, .905, .330), (0, .05, 1), (0, -1, .05), .95, polo=(1.0, -.3, -.6))), viento=V(.05, 0, -.10), arma=1)
def rastreadora():
    Q, u = V(-.250, .800, .400), uni(V(.70, .60, .20)); return dict(gorguera=.60, traje='rastreador', p=con(**QUIETA, manoI=ase(-1, Q, u, (.42, -.60, .62), .95, polo=(1.0, -.2, -.7)), manoD=ase(1, Q + u*.430, u, (-.55, .62, .55), .80, polo=(1.0, -.9, .1))), viento=V(.05, 0, -.10), arma=(Q, u))

# ============================================================================== el póster y lo que hace cada clase
PASO = dict(pieD=PZ(.040, .090, 14), pieI=PZ(-.050, -.050, -24))
def heroina():
    """El póster: planta el bastón y del hueso enterrado salen dos enredaderas que se juntan en un corazón."""
    Q, a = baston_en(-.700, .300, (-.06, .02), .90); M_ = V(.660, 1.050, .470); return dict(traje='chaman', p=con(cadera=(.026, -.030, 0), giro=(-2, 2, 1), torso=(-3, 4, 3), cabeza=(-4, 8, -7), boca=0, cejaD=.05, cejaI=.05, parpadoD=.05, parpadoI=.05, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=man(tuple(M_), (.76, .20, -.60), (.46, .22, .84), .14, 'R', polo=(1.0, -.9, -.1)), **PASO), viento=V(.22, .04, -.18), arma=1, largo=(.90, 1.14), gesto=dict(lengua=.6, mirada=(7, -2), abejorro=0), extra=[lambda m, E: corazon(m), lambda m, E: brote(m, E.mundo('ManoD', MUNECA) + V(.060, .105, .125), 2.0), lambda m, E: abejorro(m, E.mundo('ManoD', MUNECA) + V(.16, .66, .20), uni(V(-.75, -.12, .75)), Y, 1.35, pz='AbejorroVuela')])
def sana():
    """La ronda de flores: levanta el bastón, suena la campana y el pasto florece alrededor."""
    Q = V(-.640, 1.560, .240); a = uni(V(-.14, 1, .10)); return dict(traje='chaman', p=con(cadera=(0, -.040, 0), giro=(-3, 0, 0), torso=(-6, -4, 0), cabeza=(-12, -6, -6), boca=0, cejaD=.08, cejaI=.08, parpadoD=.05, parpadoI=.05, manoI=ase(-1, Q, a, (.40, .05, .92), .95, polo=(1.0, -.1, -.4)), manoD=man((.680, 1.020, .400), (.72, .30, -.55), (.55, .20, .80), .10, 'R', polo=(1.0, -.6, -.2)), **PASO), viento=V(.08, .24, -.18), arma=1, largo=(.86, .86), suena=1.0, gesto=dict(lengua=.4, mirada=(-6, 6), abejorro=1), extra=[lambda m, E: ronda(m), lambda m, E: luz_flor(m, E.mundo('ManoD', MUNECA) + V(.10, .46, .20), V(.15, 0, 1), .185)])
def protege():
    """Guardiana: se planta. Lo que ella planta no se mueve."""
    c, N = V(.240, .800, .740), uni(V(.16, .04, 1)); U = V(.03, 1, -.05); S = np.cross(uni(U), N); Q = V(-.540, .930, .120); a = uni(V(.10, .12, 1))
    return dict(traje='guardian', gorguera=.80, p=con(cadera=(-.020, -.130, .020), giro=(8, -8, 0), torso=(8, -8, 0), cabeza=(-2, 4, -3), boca=0, cenoD=20, cenoI=20, cejaD=-.11, cejaI=-.11, parpadoD=.40, parpadoI=.40, pieD=PZ(.060, .320, 10), pieI=PZ(-.110, -.300, -34, talon=16), manoD=ase(1, c - N*.115 + Y*.04, S*-1 + Y*.05, N*.6 + Y*.4, 1.0, polo=(1.0, -.2, -.5)), manoI=ase(-1, Q, a, (.55, -.75, .05), .95, polo=(1.0, .1, -.9))), viento=V(.06, .16, -.45), arma=1, escudo=(c, N, U), mira=V(0, 1, 0), largo=(.80, 1.24), gesto=dict(lengua=0.0), lanza=(Q, a))
def apunta():
    """Rastreadora: dispara, y donde yerra sale una flor."""
    Q, u = V(-.280, .900, .340), uni(V(.12, .10, 1)); b = Q + u*.95 + Y*.08; az = random.Random(9); S = uni(np.cross(Y, u))
    def tiro(m, E):
        materiales_fx(m); m.pieza('Tiro', (0, 0, 0))
        for i in range(15): t = .10 + 1.05*(i/14)**.9; p = b + u*t + S*az.uniform(-.38, .38)*t + Y*(az.uniform(-.22, .32)*t); n = uni(V(-.5, .3, .6) + V(az.uniform(-.5, .5), az.uniform(-.5, .5), 0)); k = .75 + .5*t; (margarita(m, p, n, .050*k) if i % 3 == 0 else flor(m, p, n, .050*k, 5, R.F2, R.F0) if i % 3 == 1 else flor(m, p, n, .046*k, 6, R.AM2, R.AM0, R.AM3))
        for i in range(26): t = az.uniform(0, 1.0); p = b + u*t + S*az.uniform(-.34, .34)*t + Y*az.uniform(-.22, .30)*t; m.tubo([p - u*.05, p], [.004, .010], V(1, 1, 1), 'Polen', n=5, jit=0)
    return dict(traje='rastreador', gorguera=.62, p=con(cadera=(0, -.080, 0), giro=(5, -12, 0), torso=(6, -12, 0), cabeza=(-1, 14, -3), boca=0, cenoD=20, cenoI=20, cejaD=-.10, cejaI=-.10, parpadoD=.36, parpadoI=.36, pieD=PZ(.060, .240, 10), pieI=PZ(-.110, -.240, -32, talon=8), manoI=ase(-1, Q, u, (.55, -.55, .30), .95, polo=(1.0, .1, -.7)), manoD=ase(1, Q + u*.430, u, (-.62, .60, .10), .80, polo=(1.0, -.7, .1))), viento=V(.18, .06, -.26), arma=(Q, u), mira=V(-.10, 1, -.05), gesto=dict(lengua=.45), extra=[tiro])

# ============================================================================== ella sin ropa
SENTADA = dict(cadera=(0, -.520, -.030), pieD=PZ(.150, .430, 30, .045, inc=-60), pieI=PZ(-.150, .430, -30, .045, inc=-60)); COLA_SENTADA = [(0, .250, -.300), (.170, .200, -.420), (.400, .210, -.420), (.630, .300, -.320), (.780, .480, -.210), (.840, .700, -.140)]
def secreto():
    """¿Dónde lo dejé?: sentada, abrazando el último hueso, con la tierra todavía en la nariz."""
    def huesito(m, E):
        m.pieza('HuesoCinta', (0, 0, 0)); c = V(.0, .560, .520); e = uni(V(1, .30, .05)); l = uni(V(-.30, 1, 0)); hueso(m, c, e, l, .78, .070)
        for x in (-.05, .05): p = c + e*x; m.loft([ovalo(p + e*q, l, uni(np.cross(e, l)), .052, .052, n=10, fase=.5) for q in (-.024, .024)], R.F2, 'Tela', jit=.04)
        q = c + Z*.055; [m.loft([np.array([q + V(s*x, y + dy, z) for y, z in ((.0, .0), (.0, .022))] + [q + V(s*x, y + dy, z) for y, z in ((-w, .022), (-w, 0))]) for x, w, dy in ((.0, .03, .015), (.06, .10, .05), (.115, .11, .055), (.135, .06, .03))], lambda u, k, cc, n: mz(R.F3, R.F1, sube(n)), 'Tela', jit=.04) for s in (1, -1)]; m.gema(q + Z*.012, Z, .030, .020, R.F1, 'Tela', n=8); [m.loft([np.array([q + V(s*(.02 + .07*t) + x*.028, -.16*t, .01 + .02*t + z) for x, z in ((-1, 0), (1, 0), (1, .010), (-1, .010))]) for t in (0, .5, 1)], R.F2, 'Tela', jit=.04) for s in (1, -1)]
    return dict(p=con(giro=(-6, 0, 0), torso=(9, 0, 2), cabeza=(-7, -12, -12), boca=0, cejaD=.10, cejaI=.03, cenoD=-12, cenoI=-6, parpadoD=.0, parpadoI=.06, manoD=man((.265, .600, .500), (-.70, .45, .55), (-.25, .35, .90), .55, 'R', polo=(1.0, -.5, -.3)), manoI=man((-.265, .480, .500), (.70, .45, .55), (.25, .35, .90), .55, 'R', polo=(1.0, -.5, -.3)), **SENTADA), viento=V(.04, .02, -.05), cola=COLA_SENTADA, op_cola=dict(cae=.7), gesto=dict(lengua=.5, mirada=(-10, 6)), extra=[huesito, lambda m, E: mancha(m)])
def cava():
    """Cavando: medio cuerpo en el hoyo y la cola de bandera. La tierra cae donde sea."""
    return dict(p=con(cadera=(0, -.230, -.280), giro=(54, 0, 0), torso=(14, 4, 0), cabeza=(-20, 0, 10), boca=0, cejaD=.08, cejaI=.08, parpadoD=.05, parpadoI=.05, pieD=PZ(.130, -.300, 16), pieI=PZ(-.130, -.300, -16), manoD=man((.170, .150, .640), (-.98, .05, .10), (.05, -.60, .60), .25, 'R', polo=(1.0, .5, -.6)), manoI=man((-.190, .300, .560), (.98, .05, .10), (-.05, -.40, -.75), .25, 'R', polo=(1.0, .5, -.6))), viento=V(.05, .05, -.10), cola=[(0, .735, -.510), (.040, .900, -.610), (.110, 1.110, -.680), (.230, 1.310, -.660), (.360, 1.480, -.590), (.460, 1.610, -.480)], gesto=dict(lengua=.7, mirada=(0, -6)), extra=[lambda m, E: hoyo(m, (0, 0, .720), .30), lambda m, E: terrones(m, (-.16, .12, .50), (-.42, .95, -.80), 90, .80, 1.7), lambda m, E: mancha(m)])

# ============================================================================== sus caras, sus ojos y las cuatro rarezas
def caras():
    o = {}
    for n, g, k in (('contenta', dict(ojos='feliz', boca='abierta', lengua=1.0), dict(boca=22, cejaD=.10, cejaI=.10, cabeza=(-4, 0, -9))),
                    ('curiosa', dict(lengua=.4, mirada=(8, 6)), dict(cejaD=.12, cejaI=.02, cenoD=-6, cabeza=(2, -8, 20), parpadoD=.0, parpadoI=.06)),
                    ('preocupada', dict(lengua=0.0, sonrisa=.15, mirada=(0, -5), pena=1.0), dict(cenoD=-26, cenoI=-26, cejaD=.05, cejaI=.05, parpadoD=.16, parpadoI=.16, cabeza=(8, 3, -4))),
                    ('decidida', dict(lengua=0.0, sonrisa=.7), dict(cenoD=24, cenoI=24, cejaD=-.13, cejaI=-.13, parpadoD=.40, parpadoI=.40, cabeza=(7, 0, 0)))):
        d = quieta(); d['p'] = con(d['p'], **k); d['gesto'] = g; o[n] = (lambda d=d: d)
    return o
def con_ojos():
    def f(e): d = quieta(); d['gesto'] = dict(estilo=e); return d
    return {f'o_{e}': (lambda e=e: f(e)) for e in H.SEIS}
def rarezas(): return {f'{c}_{r}': (lambda r=r, f=f: dict(f(), rareza=r)) for r in ('normal', 'epico', 'legendario') for c, f in (('ch', quieta), ('gu', guardiana), ('ra', rastreadora))}
POSES = dict(quieta=quieta, desarmada=desarmada, guardiana=guardiana, rastreadora=rastreadora, heroina=heroina, sana=sana, protege=protege, apunta=apunta, secreto=secreto, cava=cava, **caras(), **con_ojos(), **rarezas())
