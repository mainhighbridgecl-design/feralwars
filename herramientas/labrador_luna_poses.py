"""labrador_luna_poses.py: las posturas del boceto del Labrador nuevo y sus efectos."""
from labrador_luna import *
import math, random
import numpy as np
import labrador_luna as L, labrador_luna_ropa as R
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)
PLANTADO = dict(pieD=PZ(.060, .060, 20), pieI=PZ(-.060, -.010, -26))
def palma(l='D', alto=.20, k=.05):
    def f(E): Q, t, d = E.agarre(l); return Q + Y*alto + Z*k
    return f
def brujo():
    """Con el báculo plantado y una sombra en la palma. Se relame: ya le dio hambre."""
    Q, a = baston_en(-.845, .330, (-.03, .02), 1.08); return dict(traje='brujo', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(-2, 4, -4), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=man((.760, 1.120, .380), (.86, .16, -.20), (.30, .12, 1), .18, 'R', polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, extra=[R.orbe(palma())], gesto=dict(relame=1.0, sonrisa=1.15))
def chaman():
    """El tambor a la espalda, la raíz plantada y el sonajero en alto."""
    Q, a = baston_en(-.845, .330, (-.03, .02), 1.08); b = uni(V(.22, 1, .10)); return dict(traje='chaman', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(-1, 3, 4), boca=13, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=ase(1, V(.800, 1.360, .420), b, (-.35, .05, .95), .95, polo=(1.0, -.7, -.4)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, arma2=b, gesto=dict(boca='abierta', sonrisa=1.1))
def rastreador():
    """El trabuco al hombro y la lupa lista: algo huele bien."""
    Q, u = V(-.700, 1.300, .330), uni(V(-.20, .90, -.42)); b = uni(V(.10, 1, .12)); return dict(traje='rastreador', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(2, 6, -3), manoI=ase(-1, Q, u, (.35, .10, .95), .95, polo=(1.0, -.7, -.3)), manoD=ase(1, V(.740, 1.260, .470), b, (-.35, .05, .95), .95, polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=u, arma2=b, gesto=dict(relame=1.0))
POSES = dict(solo=solo, brujo=brujo, chaman=chaman, rastreador=rastreador)
# ------------------------------------------------------------------------------ cuando pelea
def heroe():
    """El del póster: con la luna detrás, el pedazo suyo en alto y la sombra lista en la otra mano."""
    Q, a = V(-.960, 1.360, .300), uni(V(-.09, 1, .04)); return dict(traje='brujo', p=con(cadera=(0, -.050, 0), giro=(0, -8, 0), torso=(-3, 2, -2), cabeza=(8, 7, -5), cejaD=-.03, cejaI=.08, cenoD=10, cenoI=-4, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.9, -.3)), manoD=man((.840, 1.230, .560), (.80, .10, -.10), (.35, .22, 1), .18, 'R', polo=(1.0, -.7, -.4)), pieD=PZ(.110, .170, 24), pieI=PZ(-.110, -.100, -30)), viento=V(.24, .05, -.26), arma=a, abajo=1.30, mira=V(.25, 0, 1), extra=[R.orbe(palma('D', .24, .05), .150, 1.3)], gesto=dict(relame=1.0, sonrisa=1.25), cola=None)
def hechiza():
    """Orbe sombrío: la sombra sale disparada y deja una estela de migas de luna."""
    Q, a = V(-.800, 1.520, -.020), uni(V(-.42, 1, -.10)); c = V(1.55, 1.78, .62)
    def estela(m, E):
        az = random.Random(4); p = E.agarre('D')[0] + V(.10, .05, .05); m.pieza('Estela', (0, 0, 0)); d = uni(c - p); s, t = marco(d, Y)
        for i in range(5): fa = i*1.257; P = [mz(p, c, u) + (s*math.cos(fa + u*4.2) + t*math.sin(fa + u*4.2))*(.035 + .150*u) for u in np.linspace(0, .94, 15)]; m.tubo(P, [.018*math.sin(math.pi*(j + 1)/16.5)**.7 for j in range(15)], V(1, 1, 1), 'Luna' if i % 2 else 'Morado', n=5, aplana=1.5, jit=0)
        for i in range(34): u = az.random(); q = mz(p, c, u) + V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))*(.05 + .12*u); m.gema(q, uni(V(az.gauss(0, 1), az.gauss(0, 1), 1)), az.uniform(.008, .022), .008, V(1, 1, 1), ('Luna', 'Brillo', 'Morado')[i % 3], n=4)
    return dict(traje='brujo', p=con(cadera=(0, -.070, 0), giro=(3, 20, 0), torso=(5, 16, -3), cabeza=(-2, 12, 4), boca=16, cejaD=-.10, cejaI=-.10, cenoD=20, cenoI=20, parpadoD=.30, parpadoI=.30, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.2, -.9)), manoD=man((1.050, 1.560, .420), (.10, 1, .05), (1, .12, .30), .10, 'R', polo=(.5, -1.0, -.3)), pieD=PZ(.190, .260, 46), pieI=PZ(-.170, -.200, -20, talon=6)), viento=V(-.34, .08, -.22), arma=a, abajo=.95, mira=V(.5, 0, 1), extra=[R.orbe(c, .215, 1.8), estela], gesto=dict(boca='abierta', lengua=.0))
def raices():
    """Raíces que enredan: golpea el suelo con la raíz y el cerro le contesta."""
    Q, a = V(-.620, 1.180, .560), uni(V(.06, 1, -.10)); b = uni(V(.35, 1, -.10))
    def brotan(m, E):
        az = random.Random(9); m.pieza('Brotes', (0, 0, 0))
        for i, (x, z, h, gi) in enumerate(((-1.35, .45, 1.45, -.3), (1.02, .80, 1.05, .5), (1.42, .10, 1.70, .9), (-1.10, -.55, 1.30, 2.4), (.38, 1.12, .62, .1), (1.00, -.75, 1.50, -1.8), (-.95, 1.05, .70, 3.0))):
            P = [V(x, -.06, z)]; d = V(0, 1, 0)
            for j in range(13): u = j/12; P.append(P[-1] + d*h*.120); d = uni(d + V(math.cos(gi + u*5.2), .55 - 1.30*u, math.sin(gi + u*5.2))*.40)
            m.tubo(P, [.066*(1 - .94*(j/13)**1.2)*(.60 + .45*h) for j in range(14)], lambda u, k, c, n: R.madera(n, .46 + .10*(k % 2)), 'Cuero', n=8, jit=.07)
            for j in (4, 7, 10): R.hoja(m, P[j], uni(V(az.gauss(0, 1), .8, az.gauss(0, 1))), Y + Z*.5, .13, .045, R.S2, R.S1)
            if i % 2 == 0: R.hongo(m, P[6] + V(0, .02, 0), uni(V(.1, 1, .3)), 1.25)
            for j in range(6): t = 6.28*j/6 + i; m.gema(V(x + math.cos(t)*.13, .015, z + math.sin(t)*.13), uni(V(math.cos(t), .6, math.sin(t))), .038*(.7 + .5*az.random()), .030, rgb('#6b4630'), 'Cuero', n=5)
        for i in range(36): t = az.uniform(0, 6.28); r = az.uniform(.5, 1.45); m.gema(V(math.cos(t)*r, az.uniform(.1, 1.3), .2 + math.sin(t)*r*.8), uni(V(az.gauss(0, 1), az.gauss(0, 1), 1)), az.uniform(.008, .018), .008, V(1, 1, 1), 'Luna' if i % 3 else 'Brillo', n=4)
    return dict(traje='chaman', p=con(cadera=(0, -.130, 0), giro=(7, -8, 0), torso=(6, -8, 0), cabeza=(-9, 8, -4), boca=19, cejaD=-.06, cejaI=-.06, cenoD=14, cenoI=14, parpadoD=.22, parpadoI=.22, manoI=ase(-1, Q, a, (.55, .0, .85), .95, polo=(1.0, -.2, -.3)), manoD=ase(1, V(.900, 2.030, .220), b, (-.25, .15, .95), .95, polo=(1.0, -.5, -.5)), pieD=PZ(.170, .190, 30), pieI=PZ(-.150, -.090, -34)), viento=V(.20, .10, -.26), arma=a, arma2=b, abajo=1.10, extra=[brotan], gesto=dict(boca='abierta', lengua=.0))
def dispara():
    """El trabuco a la cadera: las galletas salen de a dos, y siempre mira si alguna cayó cerca."""
    Q, u = V(-.330, 1.240, .420), uni(V(.10, .07, 1))
    def galletas(m, E):
        az = random.Random(2); k = 1.12; q0 = E.agarre('I')[0]; up = uni(Y - u*np.dot(Y, u)); s = np.cross(up, u); m.pieza('Tiro', (0, 0, 0)); ga = lambda uu, kk, cc, nn: mz(rgb('#8a5426'), rgb('#f2c078'), R.sube(nn, .55)); b0 = q0 + (u*.96 + up*.05)*k
        for i in range(11): t = 6.28*i/11; e = s*math.cos(t) + up*math.sin(t); L_ = az.uniform(.16, .34); m.loft([np.array([b0 + e*.045 + (u*.9 + e*.55)*L_*v + (np.cross(u, e)*a_ + e*b_)*w for a_, b_ in ((1, 0), (0, 1), (-1, 0), (0, -1))]) for v, w in ((0, .030), (.45, .040), (1, .002))], V(1, 1, 1), 'Vela' if i % 2 else 'Brillo', jit=0)
        for i, (x, y, z, kk) in enumerate(((.34, .03, .10, 1.25), (.52, -.02, -.10, 1.25), (.78, .07, .06, 1.15), (.96, -.03, -.05, 1.15))):
            p = b0 + u*x + up*y + s*z; R.huesito(m, p, uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))), kk, col=ga); m.tubo([p - u*.06, p - u*.22], [.022, .002], V(1, 1, 1), 'Luna', n=5, jit=0)
        for i in range(22): p = b0 + u*az.uniform(.0, .9) + s*az.gauss(0, .09) + up*az.gauss(0, .09); m.gema(p, u, az.uniform(.008, .018), .008, V(1, 1, 1), ('Vela', 'Brillo', 'Luna')[i % 3], n=4)
    return dict(traje='rastreador', p=con(cadera=(0, -.110, 0), giro=(5, -14, 0), torso=(6, -14, 0), cabeza=(-2, 18, -3), cejaD=-.10, cejaI=-.10, cenoD=18, cenoI=18, parpadoD=.34, parpadoI=.34, manoI=ase(-1, Q, u, (.55, -.55, .30), .95, polo=(1.0, .1, -.7)), manoD=ase(1, Q + u*.520 - Y*.020, u, (-.62, .60, .10), .80, polo=(1.0, -.7, .1)), pieD=PZ(.090, .320, 12), pieI=PZ(-.150, -.300, -34, talon=8)), viento=V(.10, .06, -.34), arma=u, mira=V(-.08, 1, -.05), extra=[galletas], gesto=dict(relame=1.0))

# ------------------------------------------------------------------------------ su cara
def _cara(g, **k): return lambda: dict(p=con(**{**dict(giro=(1, 0, 0), torso=(0, 0, 0), cabeza=(-1, 0, 0)), **k}), viento=V(.04, 0, -.05), gesto=g)
CARAS = dict(
    f_calma=_cara(dict()),
    f_contento=_cara(dict(boca='abierta', sonrisa=1.2), boca=17, cabeza=(-3, 0, 6), cejaD=.06, cejaI=.06),
    f_hambre=_cara(dict(relame=1.0, sonrisa=1.25), cabeza=(0, 0, -5), cejaD=.03, cejaI=.03),
    f_pena=_cara(dict(pena=-1.9, mirada=(0, 9)), cabeza=(6, 0, 7), cejaD=.16, cejaI=.16, cenoD=-22, cenoI=-22),
    f_alerta=_cara(dict(alerta=1.0), cabeza=(-4, 0, -3), cejaD=.10, cejaI=.10, parpadoD=.0, parpadoI=.0),
    f_bravo=_cara(dict(), cabeza=(4, 0, 0), cejaD=-.12, cejaI=-.12, cenoD=24, cenoI=24, parpadoD=.34, parpadoI=.34))
def amarillo(): return {**solo(), 'pelaje': 'amarillo'}
def negro(): return {**solo(), 'pelaje': 'negro'}

# ------------------------------------------------------------------------------ su secreto
def cachorro(m, p, d, k=1.0):
    """Un cachorro fantasma: de los que nadie ve, y siempre tienen hambre."""
    p = np.asarray(p, float); d = uni(d); s = np.cross(Y, d); q = lambda x, y, z: p + (s*x + Y*y + d*z)*k; co = lambda u, kk, c, n: mz(V(.34, .62, .86), V(1, 1, 1), min(1, max(0, .44 + .34*n[1] + .34*float(np.dot(n, d))))); m.pieza('Cachorro', (0, 0, 0))
    ca = lambda x, y, z: q(x*1.28, .36 + (y - .36)*1.28, z*1.28 - .02); S_ = [(.00, -.34, .008), (.03, -.26, .040), (.02, -.14, .085), (-.02, .00, .135), (-.02, .14, .155), (.02, .27, .125), (.05, .34, .085)]; m.loft([ovalo(q(0, y, z + .035*math.sin(y*9)), s, d, r*k, r*1.08*k, n=14, p=2.1, fase=.5) for z, y, r in S_], co, 'Espiritu', jit=.03)
    bola(m, ca(0, .470, .075), (.222*k, .196*k, .212*k), co, 'Espiritu', n=16, filas=(-.97, -.82, -.5, -.1, .35, .72, .95), jit=.03); bola(m, ca(0, .425, .225), (.112*k, .090*k, .122*k), co, 'Espiritu', n=13, jit=.03); bola(m, ca(0, .460, .312), (.046*k, .033*k, .028*k), c_('#26467a')[0], 'Piel', n=10)
    for z in (1, -1):
        m.loft([np.array([ca(z*(.128 + .050*u) + z*a*.018, .560 - .235*u, .060 + b*w) for a, b in ((1, 0), (.4, 1), (-1, .6), (-1, -.6), (.4, -1))]) for u, w in ((0, .040), (.25, .070), (.6, .078), (.88, .046), (1, .006))], lambda u, kk, c, n: co(0, 0, c, n)*.80, 'Espiritu', jit=.03)
        e = ca(z*.072, .492, .224); m.gema(e, uni(d + s*z*.35 + Y*.08), .052*k, .022*k, c_('#16305c')[0], 'Piel', n=10); m.gema(e + (d*.022 + Y*.018 - s*.006)*k, d, .016*k, .004, V(1, 1, 1), 'Brillo', n=6)
        m.tubo([q(z*.090, .190, .075), q(z*.100, .130, .170), q(z*.075, .120, .255)], [.046*k, .040*k, .034*k], co, 'Espiritu', n=8, jit=.03)
    m.tubo([ca(x, .398 - .018*math.cos(x*26), .302) for x in np.linspace(-.045, .045, 7)], [.0062*k]*7, c_('#26467a')[0], 'Piel', n=5); m.loft([ovalo(ca(.004, y, zz), s, d*.5 + Y*.5, w*k, .010*k, n=8, fase=.5) for y, zz, w in ((.378, .300, .018), (.350, .318, .024), (.322, .322, .018), (.308, .320, .005))], rgb('#ff9fb8'), 'Piel')
    m.tubo([q(0, .02, -.10), q(.05, .08, -.20), q(.12, .18, -.25), q(.17, .30, -.23)], [.044*k, .040*k, .030*k, .006*k], co, 'Espiritu', n=8, jit=.03); az = random.Random(4); [m.gema(q(az.gauss(0, .17), az.uniform(-.34, .6), az.gauss(0, .16)), Y, az.uniform(.006, .014), .008, V(1, 1, 1), 'Espiritu' if i % 2 else 'Brillo', n=4) for i in range(22)]
SENTADO = dict(cadera=(0, -.655, -.060), pieD=PZ(.170, .520, 30, .050, inc=-58), pieI=PZ(-.170, .520, -30, .050, inc=-58)); COLA_SENTADO = [(0, .335, -.320), (-.180, .205, -.480), (-.440, .175, -.500), (-.690, .215, -.390), (-.880, .330, -.240)]
def secreto():
    """No se la comió entera: guardó un pedazo, y todas las noches lo comparte."""
    c = V(.830, .930, .690)
    def parte(m, E): m.pieza('Pedazo', (0, 0, 0)); R.luna(m, c + V(.03, .17, .03), uni(V(-.45, .25, 1)), .170, ang=62, g=.30, rb=.92, dientes=4); cachorro(m, V(1.72, .60, .80), uni(V(-1, .05, .42)), 1.10)
    return dict(traje='brujo', p=con(giro=(-4, 0, 0), torso=(7, 12, 0), cabeza=(5, 26, 6), boca=10, cejaD=.10, cejaI=.10, cenoD=-12, cenoI=-12, parpadoD=.16, parpadoI=.16, manoD=man(tuple(c - V(.10, 0, .05)), (.5, .1, -.8), (.9, .10, .45), .22, 'R', polo=(.8, -1.0, -.3)), manoI=man((-.420, .470, .520), (.95, .10, .25), (-.10, -.35, 1), .20, 'R', polo=(1.0, -.2, -.6)), **SENTADO), viento=V(.05, .03, -.06), cola=COLA_SENTADO, gesto=dict(boca='abierta', sonrisa=1.1, lengua=.0), extra=[parte])
POSES.update(heroe=heroe, hechiza=hechiza, raices=raices, dispara=dispara, secreto=secreto, amarillo=amarillo, negro=negro, **CARAS)
