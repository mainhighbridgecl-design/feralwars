"""husky_siberiano_poses.py: las posturas del boceto del Husky siberiano y sus efectos."""
from husky_siberiano import *
import husky_siberiano as H, husky_siberiano_ropa as R
from husky_siberiano_ropa import *
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)
PLANTADO = dict(pieD=PZ(.060, .050, 18), pieI=PZ(-.060, -.020, -26))

def en_mano(l, k=.105, n=None):
    """El shuriken, entre los dedos y el pulgar."""
    def f(E): Q, t, d = E.agarre(l); return Q + d*k*1.22, (uni(t) if n is None else uni(n))
    return f
def quieto():
    """Parado como en el juego: la espada al hombro y un shuriken entre los dedos. Se hace el que no le importa."""
    a = uni(V(-.20, .74, -.60)); Q = V(-.500, 1.010, .330); return dict(traje='ninja', gorguera=False, p=con(giro=(1, 6, 0), torso=(0, 4, -2), cabeza=(-2, 0, 4), manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, -.5, -.5)), manoD=man((.600, .905, .260), (-.35, .75, .55), (.35, -.10, .93), .62, 'R', polo=(1.0, -.5, -.6)), **PLANTADO), viento=V(-.06, .02, -.06), arma=a, mira=V(-.9, -.3, .2), shuriken=en_mano('D', .135, V(.30, .10, 1)))
def desarmado(): d = quieto(); d['p'] = con(d['p'], manoI=BASE['manoI'], manoD=BASE['manoD']); d.pop('arma'); d.pop('shuriken'); return d
def llama(l='D', k=1.0, alto=.13):
    """Un secreto que se le escapa: una llamita de aurora sobre la palma."""
    def f(m, E):
        Q, t, d = E.agarre(l); c = Q + Y*alto; m.pieza('Secreto', (0, 0, 0)); az = random.Random(31)
        for q, mt in enumerate(AM): P = [c + V(math.cos(t_*5.2 + q*1.57)*(.050 + .020*math.sin(t_*7))*(1 - t_*.75), .30*t_ - .03 + .02*q, math.sin(t_*5.2 + q*1.57)*.050*(1 - t_*.75))*k for t_ in np.linspace(0, 1, 15)]; m.tubo(P, [(.030*math.sin(math.pi*min(1, .12 + u))**.7*(1 - .8*u) + .002)*k for u in np.linspace(0, 1, 15)], V(1, 1, 1), mt, n=6, aplana=1.6, jit=0)
        for i in range(12): a_ = az.uniform(0, 6.28); r = az.uniform(.06, .17); m.gema(c + V(math.cos(a_)*r, az.uniform(-.02, .38), math.sin(a_)*r)*k, Y, .0090*k, .018*k, V(1, 1, 1), 'Brillo' if i % 3 else AM[i % 4], n=4)
    return f
def brujo():
    """Con el patín plantado al lado y un secreto en la palma, a punto de contártelo."""
    Q, a = baston_en(-.640, .270, (-.04, .03)); return dict(traje='brujo', gorguera=False, p=con(giro=(1, -4, 0), torso=(1, 0, 0), cabeza=(-1, 3, -4), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=man((.560, 1.010, .330), (.86, .16, -.20), (.30, .12, 1), .18, 'R', polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, mira=V(-.97, 0, .25), gesto=dict(sonrisa=1.15), extra=[llama()])
def berserker():
    """Un hacha al hombro y la otra colgando. La lengua afuera: para él esto es un paseo."""
    a = uni(V(-.34, .62, -.70)); Q = V(-.600, 1.030, .270); b = uni(V(.10, -.30, .95)); Q2 = V(.660, .760, .180)
    return dict(traje='berserker', gorguera=.8, p=con(giro=(3, 5, 0), torso=(2, 4, -2), cabeza=(0, -4, 3), boca=13, manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, -.5, -.5)), manoD=ase(1, Q2, b, (.10, -.95, -.3), .95, polo=(1.0, -.4, -.8)), pieD=PZ(.090, .070, 22), pieI=PZ(-.090, -.030, -30)), viento=V(.04, 0, -.08), arma=a, mira=V(-.86, -.30, .30), arma2=b, mira2=V(.15, -1, -.2), gesto=dict(boca='abierta', lengua=1.0, sonrisa=1.2))
# ------------------------------------------------------------------------------ el Ninja peleando
def abanico(E):
    """Tres shuriken entre los dedos, listos para salir."""
    Q, t, d = E.agarre('D'); return Q, uni(t), uni(d)
def shuriken_abanico(m, E, r=.150, n=None):
    Q, t, d = abanico(E); n = uni(V(.10, .10, 1)) if n is None else uni(n); s = uni(np.cross(n, Y)); m.pieza('Abanico', (0, 0, 0))
    for i, (a, e) in enumerate(((-.62, .235), (0, .270), (.62, .235))): u = uni(Y*math.cos(a) + s*math.sin(a)); copo_acero(m, Q + u*e + n*(.030*i - .03), uni(n + s*(.18*(i - 1))), r, u)
AIRE = ([(0, 0, 0), (.12, .02, -.10), (.34, .12, -.16), (.60, .08, -.18), (.84, .20, -.20), (1.06, .16, -.18)], .098), ([(0, 0, 0), (.08, -.06, -.14), (.26, -.06, -.24), (.48, -.16, -.28), (.68, -.10, -.32), (.86, -.18, -.32)], .084)
AIRE_I = ([(0, 0, 0), (-.14, .04, -.12), (-.36, .12, -.20), (-.60, .06, -.24), (-.84, .18, -.26), (-1.04, .12, -.26)], .098), ([(0, 0, 0), (-.08, -.06, -.16), (-.26, -.08, -.28), (-.46, -.20, -.34), (-.66, -.14, -.38), (-.82, -.24, -.38)], .084)
def heroe():
    """El póster: la espada atrás, los copos adelante, la máscara arriba. Por una vez, callado."""
    a = uni(V(-.62, .76, -.16)); Q = V(-.560, 1.050, .150); return dict(traje='ninja', gorguera=False, tronco=False, p=con(cadera=(0, -.115, 0), giro=(3, 10, 0), torso=(4, 6, -3), cabeza=(-3, -14, 4), manoI=ase(-1, Q, a, (.45, .25, .85), .95, polo=(1.0, -.5, -.4)), manoD=man((.520, 1.120, .420), (-.30, .72, .60), (-.18, .55, .82), .62, 'R', polo=(1.0, -.7, -.3)), pieD=PZ(.200, .200, 26), pieI=PZ(-.230, -.190, -46)), viento=V(.10, .02, -.05), puntas=AIRE, puntas_n=uni(V(.05, .35, 1)), arma=a, mira=V(-.76, -.62, .1), extra=[shuriken_abanico], gesto=dict(mascara=True, sonrisa=0.0, pena=-1.0, colmillo=False), cola=[V(0, .74, -.20), V(-.08, .84, -.36), V(-.24, .98, -.46), V(-.44, 1.10, -.48), V(-.62, 1.14, -.42), V(-.74, 1.06, -.36), V(-.78, .92, -.34)])
def estela(c, r, a0, a1, ancho, sale=.10, mat='Hielo'):
    """El rastro del filo: una media luna de escarcha, angosta donde partió y ancha junto a la hoja."""
    def f(m, E):
        m.pieza('Estela', (0, 0, 0)); n = 30; az = random.Random(9); an = [math.radians(mz(a0, a1, i/(n - 1))) for i in range(n)]; w = [ancho*math.sin(math.pi*min(1, (i + .3)/(n + 1.5))*.96)**.8*(.35 + .65*i/(n - 1)) for i in range(n)]; q = lambda t, k: c + V(math.cos(t)*k, math.sin(t)*k, sale*math.cos(t*1.3))
        m.loft([np.array([q(t, r), q(t, r - .4*w_) + Z*.014, q(t, r - w_), q(t, r - .4*w_) - Z*.014]) for t, w_ in zip(an, w)], V(1, 1, 1), mat, jit=0); m.tubo([q(t, r) for t in an], [.003 + .016*math.sin(math.pi*(i + .4)/n)**.6 for i in range(n)], V(1, 1, 1), 'Brillo', n=5, jit=0)
        for i in range(26): t = az.choice(an[6:]); copo_ = q(t, r + az.uniform(-.30, .16)) + Z*az.uniform(-.10, .10); m.gema(copo_, uni(V(az.uniform(-1, 1), 1, 0)), az.uniform(.008, .020), .012, V(1, 1, 1), 'Brillo' if i % 3 else mat, n=6)
    return f
def tajo():
    """Tajo del viento norte: la hoja baja cruzada y deja una media luna de escarcha."""
    a = uni(V(.86, -.30, .42)); Q = V(.020, .930, .600)
    return dict(traje='ninja', gorguera=False, p=con(cadera=(0, -.135, .02), giro=(6, 16, 0), torso=(8, 14, -4), cabeza=(-6, -22, 3), manoI=ase(-1, Q, a, (.20, -.35, .90), .95, polo=(1.0, -.2, -.2)), manoD=man((.640, 1.200, -.240), (-.10, .80, .50), (.62, .40, -.60), .55, polo=(1.0, -.2, -.8)), pieD=PZ(.200, -.200, 46), pieI=PZ(-.200, .290, -16)), viento=V(-.12, .05, -.06), arma=a, mira=V(-.30, -.95, .0), extra=[estela(V(-.10, 1.12, .62), 1.10, 158, -26, .40)], gesto=dict(mascara=True, sonrisa=0.0, pena=-1.1, colmillo=False), puntas=AIRE_I, puntas_n=uni(V(.05, .35, 1)))
# ------------------------------------------------------------------------------ las otras dos, en lo suyo
def hechiza():
    """Abre el frasco: los secretos salen en espiral y son ellos los que pegan."""
    Q = V(-.560, 1.240, .240); a = uni(V(-.16, 1, .14))
    def luz(m, E):
        fr = E._frasco; m.pieza('Espiral', (0, 0, 0)); az = random.Random(12)
        for q, mt in enumerate(AM):
            P = [curva([(0, fr + Y*.12), (.25, fr + V(.30, .42 + .05*q, .10)), (.50, V(.35, 2.35 - .10*q, .10)), (.75, V(1.02 + .05*q, 1.72 - .06*q, .42)), (1, V(.82, 1.30, .92))], u) + V(math.cos(u*13 + q*1.57), math.sin(u*13 + q*1.57), math.sin(u*9 + q))*(.09*math.sin(math.pi*u) + .015) for u in np.linspace(0, 1, 40)]; m.tubo(P, [.034*math.sin(math.pi*(i + .4)/40)**.7 + .004 for i in range(40)], V(1, 1, 1), mt, n=6, aplana=1.9, jit=0)
        for i in range(46): u = az.random(); c = curva([(0, fr), (.25, fr + V(.30, .46, .1)), (.50, V(.35, 2.32, .1)), (.75, V(1.05, 1.68, .4)), (1, V(.82, 1.30, .92))], u); m.gema(c + V(az.gauss(0, .10), az.gauss(0, .10), az.gauss(0, .10)), Y, .010, .020, V(1, 1, 1), 'Brillo' if i % 3 else AM[i % 4], n=4)
    return dict(traje='brujo', gorguera=False, p=con(cadera=(0, -.050, 0), giro=(2, -8, 0), torso=(3, -6, 0), cabeza=(-8, 6, -5), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.4, -.5)), manoD=man((.640, 1.190, .520), (.10, .95, .10), (.30, .30, 1), .10, 'R', polo=(1.0, -.6, -.2)), pieD=PZ(.090, .160, 20), pieI=PZ(-.100, -.060, -26)), viento=V(.22, .04, -.20), arma=a, mira=V(-.97, 0, .25), extra=[luz], gesto=dict(boca='abierta', sonrisa=1.2, pena=-.9))
def golpea():
    """Salta con los dos frenos en alto. Frenar, lo que se dice frenar, no va a frenar."""
    a = uni(V(-.30, .86, -.42)); b = uni(V(.34, .84, -.42)); Q, Q2 = V(-.400, 1.900, .120), V(.420, 1.880, .160)
    def nieve(m, E):
        m.pieza('Nieve', (0, 0, 0)); az = random.Random(5)
        for i in range(70): t = az.uniform(0, 6.28); r = az.uniform(.10, .75); h = az.uniform(0, .55)*(1 - r*.8); s = az.uniform(.012, .050)*(1 - .4*h); m.gema(V(math.cos(t)*r, .02 + h, -.10 + math.sin(t)*r*.8), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), s, s*.9, P0 if RAREZA == 'legendario' else B0, 'Pelo', n=6)
    return dict(traje='berserker', gorguera=.8, p=con(cadera=(0, .340, 0), giro=(10, 8, 0), torso=(-6, 6, 0), cabeza=(-4, -10, -3), boca=17, manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, .3, .3)), manoD=ase(1, Q2, b, (-.55, .10, .80), .95, polo=(1.0, .3, .3)), pieD=PZ(.090, .260, 14, .460, 10), pieI=PZ(-.060, -.320, -12, .260, 50)), viento=V(.02, .10, -.16), arma=a, mira=V(-.75, .10, .62), arma2=b, mira2=V(.75, .10, .62), extra=[nieve], gesto=dict(boca='abierta', lengua=.9, sonrisa=1.3, pena=-1.1))
# ------------------------------------------------------------------------------ su secreto
COLA_S = [V(0, .270, -.250), V(.10, .175, -.440), V(.28, .150, -.560), V(.50, .170, -.560), V(.68, .230, -.460), V(.76, .330, -.330), V(.74, .430, -.240)]
def aulla():
    """De noche, cuando cree que nadie lo oye."""
    def canto(m, E):
        b = E.mundo('Cabeza', h_(0, -.17, .50)); m.pieza('Canto', (0, 0, 0)); d = uni(E.giro('Cabeza', V(0, -.10, 1))); az = random.Random(2)
        cen = lambda u: b + d*(.08 + 1.25*u) + Y*1.35*u**1.7 + V(-.10*math.sin(u*5), 0, .35*u*u)
        for q in range(11):                                                                                               # los secretos salen de a uno y se van trenzando hasta volverse aurora
            fa = q*.898; mt = AM[(0, 1, 2, 3, 1, 0, 3, 2, 0, 1, 3)[q]]; P = [cen(u) + V(math.cos(u*8.5 + fa), .5*math.sin(u*6 + fa), math.sin(u*8.5 + fa))*(.014 + .40*u**1.15) for u in np.linspace(.0, .80 + .06*(q % 4), 40)]; m.tubo(P, [.003 + .0125*math.sin(math.pi*min(1, (i + .5)/40))**.8 for i in range(40)], V(1, 1, 1), mt, n=6, aplana=1.3, jit=0)
        for i in range(60): u = az.random(); m.gema(cen(u) + V(az.gauss(0, .03 + .20*u), az.gauss(0, .03 + .16*u), az.gauss(0, .03 + .20*u)), Y, .008, .017, V(1, 1, 1), 'Brillo' if i % 3 else AM[i % 4], n=4)
        don_tronco(m, V(.82, .245, -.72), V(-.10, 1, .02), uni(V(.70, .22, .72)), 1.25, 'TroncoSuelo')
    return dict(traje='ninja', gorguera=False, tronco=False, p=con(cadera=(0, -.555, -.040), giro=(-6, 0, 0), torso=(0, 0, 0), cabeza=(-50, 0, 0), boca=12, pieD=PZ(.150, .470, 30, .045, inc=-60), pieI=PZ(-.150, .470, -30, .045, inc=-60), manoD=man((.300, .420, .300), (-.8, .4, .2), (-.25, -.80, .55), .25), manoI=man((-.300, .420, .300), (.8, .4, .2), (.25, -.80, .55), .25)), viento=V(.03, 0, -.02), cola=COLA_S, extra=[canto], gesto=dict(boca='abierta', lengua=0.0, ojos='feliz', sonrisa=.7, orejas=.45))
def aguanta():
    """De día se los tiene que aguantar, y se le nota."""
    n = V(-.62, 0, -.78); d = uni(V(-.42, .90, .05)); a = np.cross(n, d); q = lambda v, s: tuple(np.asarray(v)*V(s, 1, 1))
    return dict(traje='ninja', gorguera=False, p=con(giro=(1, 0, 0), torso=(3, 0, 0), cabeza=(4, 0, -5), manoD=man((.235, 1.440, .620), q(a, 1), q(d, 1), .12, polo=(1.0, -.7, .2)), manoI=man((-.235, 1.440, .620), q(a, -1), q(d, -1), .12, polo=(1.0, -.7, .2)), pieD=PZ(-.070, .030, 0), pieI=PZ(.070, .030, 0)), viento=V(.02, 0, -.03), gesto=dict(infla=1.0, sonrisa=.2, pena=.9, oreja=1.0, colmillo=False))
# ------------------------------------------------------------------------------ caras, ojos y rarezas
def cara(gesto, cabeza=(-1, 0, 3), boca=0, **k):
    def f(): d = desarmado(); d['p'] = con(d['p'], cabeza=cabeza, boca=boca, **k); d['gesto'] = dict(gesto); return d
    return f
CARAS = dict(contento=cara(dict(boca='abierta', lengua=1.0, sonrisa=1.4, pena=-.2), boca=13), aguantando=cara(dict(infla=1.0, sonrisa=.25, pena=.9, oreja=1.0, colmillo=False), (2, 0, -4)), curioso=cara(dict(sonrisa=.6, pena=.4), (-2, 6, 17)), decidido=cara(dict(mascara=True, sonrisa=0.0, pena=-1.4, orejas=.25, colmillo=False), (3, 0, 0)))
def con_rareza(f, r):
    def g(): d = f(); d['rareza'] = r; return d
    return g
def con_ojos(e): return cara(dict(estilo=e), (-1, 0, 2))
def quieto_sc(): d = quieto(); d['cola'] = [V(*q)*V(1, 1, 1) + V(0, .30, -.50) for q in COLA]; return d              # la cola más atrás, para mirar los cascabeles
POSES = dict(quieto=quieto, desarmado=desarmado, quieto_sc=quieto_sc, brujo=brujo, berserker=berserker, heroe=heroe, tajo=tajo, hechiza=hechiza, golpea=golpea, aulla=aulla, aguanta=aguanta, **CARAS, **{'o_' + e: con_ojos(e) for e in H.SEIS}, **{f'{c}_{r}': con_rareza(f, r) for c, f in (('ni', quieto), ('br', brujo), ('be', berserker)) for r in ('normal', 'epico', 'legendario')})
