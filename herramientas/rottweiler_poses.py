"""rottweiler_poses.py: las posturas del boceto del Rottweiler y sus efectos."""
from rottweiler import *
import rottweiler as H, rottweiler_ropa as R
from rottweiler_ropa import *
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)
PLANTADO = dict(pieD=PZ(.090, .060, 20), pieI=PZ(-.090, -.030, -28))

def quieto():
    """Parado como en el juego: un hacha al hombro y la otra de bastón. No está posando: está esperando que te vayas."""
    a = uni(V(-.30, .66, -.68)); Q = V(-.720, 1.030, .270); b = uni(V(.10, -1, .06)); Q2 = V(.830, .876, .270)
    return dict(traje='berserker', p=con(giro=(3, 5, 0), torso=(2, 3, -1), cabeza=(3, -4, 2), manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, -.5, -.5)), manoD=ase(1, Q2, b, (-.55, -.05, .85), .95, polo=(1.0, -.3, -.6)), **PLANTADO), viento=V(.02, 0, -.06), arma=a, mira=V(-.86, -.30, .30), arma2=b, mira2=V(.62, 0, .80))
def desarmado(): d = quieto(); d['p'] = con(d['p'], manoI=BASE['manoI'], manoD=BASE['manoD']); [d.pop(k) for k in ('arma', 'arma2')]; return d

# ------------------------------------------------------------------------------ fuego y chispas
def lengua_fuego(m, p, d, L, w, az, capas=3, menea=.16):
    """Una llama: tres pieles, roja afuera y casi blanca adentro, que se tuercen distinto."""
    d = uni(d); S, N = marco(d, Z); fa = az.uniform(0, 6.28)
    for c in range(capas):
        LL, ww = L*(1, .74, .46)[c], w*(1, .66, .36)[c]; mt = f'Llama{c}'; se = []
        for u in np.linspace(0, 1, 8): c_u = p + d*LL*u + (S*math.sin(u*5.2 + fa + c*.5) + N*math.cos(u*4.1 + fa*1.7))*L*menea*u*(1 - .25*u); r = ww*(.55 + .75*math.sin(math.pi*min(1, u*1.25 + .12)))*(1 - u)**.55 + .0008; se.append(np.array([c_u + (S*math.cos(q) + N*math.sin(q))*r for q in np.linspace(0, 2*math.pi, 6)[:-1] + c]))
        m.loft(se, V(1, 1, 1), mt, jit=0, jit_p=0)
def chispas_en(m, c, n, r, sube=.5, az=None, k=1.0, mats=(4, 5, 6)):
    """Chispas que salen de un punto y caen: rayitas, no bolitas."""
    az = az or random.Random(3)
    for _ in range(n):
        d = uni(V(az.gauss(0, 1), abs(az.gauss(0, 1))*sube + .1, az.gauss(0, 1))); t = az.random()**.6; p = np.asarray(c) + d*r*t - Y*r*.45*t*t; v = uni(d - Y*.9*t); m.gema(p, v, .0055*k*(1.3 - t), az.uniform(.014, .040)*k*(1.3 - t), V(1, 1, 1), f'Brasa{az.choice(mats)}', n=4, jit=0, jit_p=0)
def ardor(E, m, k=1.0, sem=5):
    """Cuando se enoja: fuego en el lomo, los hombros y el fuelle, y vapor por las orejas."""
    m.pieza('Ardor', (0, 0, 0)); az = random.Random(sem)
    for sg in (1, -1):
        for i in range(5): p = E.mundo('Cabeza', h_(sg*(.330 + .012*i), .10 - .06*i, -.17 - .010*i)); lengua_fuego(m, p, uni(V(sg*.62, 1, -.75)), az.uniform(.18, .30)*k, .036*k, az, 3)
    for i in range(9): g = 180 + (i - 4)*17 + az.uniform(-5, 5); p = E.mundo('Cuello', V(math.sin(math.radians(g))*.28, 1.60 + az.uniform(-.05, .05), .03 + math.cos(math.radians(g))*.24)); lengua_fuego(m, p, uni(V(math.sin(math.radians(g))*.5, 1, math.cos(math.radians(g))*.7)), az.uniform(.18, .32)*k, .040*k, az)
    fb = musculos(-1)[0]
    for i in range(8): t = az.uniform(.02, .75); q, n = fb(az.uniform(-70, 70), t); lengua_fuego(m, E.mundo('BrazoI', q), uni(E.giro('BrazoI', n)*.6 + Y), az.uniform(.12, .22)*k, .028*k, az)

def heroe():
    """El póster: se le encendieron las brasas y viene hacia acá. Las hachas salen del fuego."""
    a = uni(V(-.25, .93, -.22)); Q = V(-.900, 1.450, .130); b = uni(V(.20, -.93, .32)); Q2 = V(.800, 1.010, .440)
    return dict(traje='berserker', rojo_vivo=1.0, fuelle=1.35, p=con(cadera=(.02, -.150, .04), giro=(12, -10, 0), torso=(10, -8, 3), cabeza=(4, -8, 3), boca=11, parpadoD=.46, parpadoI=.46, cenoD=30, cenoI=30, manoI=ase(-1, Q, a, (.45, .10, .90), .95, polo=(1.0, .1, -.4)), manoD=ase(1, Q2, b, (-.50, .22, .84), .95, polo=(1.0, -.1, -.5)), pieD=PZ(.200, .270, 26), pieI=PZ(-.260, -.250, -50)), viento=V(.10, .02, -.06), arma=a, mira=V(-.80, -.34, .50), arma2=b, mira2=V(.48, .08, .86), gesto=dict(furia=.88, boca='abierta', **{'gruñe': 1.0}, sonrisa=.1, orejas=.10), extra=[lambda m, E: ardor(E, m)])
def furia():
    """Rabia: ruge con los brazos abiertos y el fuelle entero."""
    a = uni(V(-.36, .92, -.12)); Q = V(-.960, 1.250, .200); b = uni(V(.36, .92, -.12)); Q2 = V(.960, 1.250, .200)
    return dict(traje='berserker', rojo_vivo=.8, fuelle=1.5, p=con(cadera=(0, -.090, 0), giro=(-6, 0, 0), torso=(-10, 0, 0), cabeza=(-16, 0, 0), boca=17, parpadoD=.42, parpadoI=.42, cenoD=27, cenoI=27, manoI=ase(-1, Q, a, (.30, .10, .95), .95, polo=(1.0, -.4, -.4)), manoD=ase(1, Q2, b, (-.30, .10, .95), .95, polo=(1.0, -.4, -.4)), pieD=PZ(.180, .060, 30), pieI=PZ(-.180, .040, -30)), viento=V(.02, .04, -.08), arma=a, mira=V(-.88, -.30, .36), arma2=b, mira2=V(.88, -.30, .36), gesto=dict(furia=1.0, boca='abierta', **{'gruñe': 1.0}, sonrisa=.1, orejas=.15), extra=[lambda m, E: ardor(E, m, 1.15, 9)])
def estela(m, c, u, v, r, a0, a1, w, n=34, sale=V(0, 0, 0)):
    """El rastro de un filo al rojo: una media luna de fuego en el plano (u, v), angosta donde partió."""
    an = np.radians(np.linspace(a0, a1, n)); c = np.asarray(c, float); q = lambda a, k, i: c + (u*math.cos(a) + v*math.sin(a))*k + sale*(i/(n - 1)); nn = uni(np.cross(u, v)); f = [math.sin(math.pi*min(1, (i + .4)/(n + 2))*.96)**.8*(.25 + .75*i/(n - 1)) for i in range(n)]
    for k0, k1, mt, g in ((.0, 1.0, 'Brasa2', .010), (.0, .66, 'Llama0', .014), (.0, .38, 'Llama1', .018), (.0, .16, 'Llama2', .022)): m.loft([np.array([q(a, r - w*f_*k0, i), q(a, r - w*f_*mz(k0, k1, .5), i) + nn*g*f_, q(a, r - w*f_*k1, i), q(a, r - w*f_*mz(k0, k1, .5), i) - nn*g*f_]) for i, (a, f_) in enumerate(zip(an, f))], V(1, 1, 1), mt, jit=0, jit_p=0)
def golpea():
    """Salto furioso: cae con las dos al rojo y el piso ya lo sabe."""
    a = uni(V(-.34, .86, -.38)); b = uni(V(.34, .86, -.38)); Q, Q2 = V(-.720, 1.800, .340), V(.740, 1.780, .360)
    def ex(m, E):
        ardor(E, m, 1.0, 7); m.pieza('Estelas', (0, 0, 0)); az = random.Random(6)
        for sg, q in ((-1, Q), (1, Q2)): estela(m, q + V(sg*.20, -.06, -.10), Z, Y, .98, 232, 84, .36, sale=V(0, 0, 0))
        for i in range(90): t = az.uniform(0, 6.28); r = az.uniform(.25, 1.15); m.gema(V(math.cos(t)*r, az.uniform(.0, .55)*(1.2 - r), -.05 + math.sin(t)*r*.8), uni(V(math.cos(t), .9, math.sin(t))), az.uniform(.006, .014), az.uniform(.02, .06), V(1, 1, 1), f'Brasa{az.choice((3, 4, 5, 6))}', n=4)
    return dict(traje='berserker', rojo_vivo=1.0, fuelle=1.5, p=con(cadera=(0, .360, 0), giro=(12, 8, 0), torso=(-8, 5, 0), cabeza=(-6, -6, 0), boca=16, parpadoD=.42, parpadoI=.42, cenoD=28, cenoI=28, manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, .3, .3)), manoD=ase(1, Q2, b, (-.55, .10, .80), .95, polo=(1.0, .3, .3)), pieD=PZ(.110, .280, 14, .480, 10), pieI=PZ(-.080, -.340, -12, .280, 50)), viento=V(.02, .16, -.16), arma=a, mira=V(-.16, .50, .85), arma2=b, mira2=V(.16, .50, .85), gesto=dict(furia=.9, boca='abierta', **{'gruñe': 1.0}, sonrisa=.1, orejas=.2), extra=[ex])
def torbellino():
    """Torbellino de hachas: gira y todo lo que está cerca se arrepiente."""
    a = uni(V(-.97, .10, .20)); b = uni(V(.97, .02, -.22)); Q, Q2 = V(-.980, 1.200, .200), V(.980, 1.130, -.180)
    def ex(m, E):
        ardor(E, m, .8, 8); m.pieza('Estelas', (0, 0, 0)); az = random.Random(16); u, v = uni(V(1, .05, 0)), uni(V(0, -.03, 1))
        for a0, r, y, w in ((8, 1.66, 1.18, .30), (188, 1.70, 1.26, .30)): estela(m, V(0, y, 0), u, v, r, a0 + 158, a0, w, 46, V(0, -.03, 0))
        for i in range(150): t = az.uniform(0, 6.28); r = az.gauss(1.62, .13); tt = V(math.sin(t), 0, -math.cos(t)); m.gema(V(math.cos(t)*r, 1.20 + az.gauss(0, .16), math.sin(t)*r), uni(tt + V(math.cos(t), .1, math.sin(t))*.35), az.uniform(.005, .012), az.uniform(.02, .07), V(1, 1, 1), f'Brasa{az.choice((3, 4, 5, 6))}', n=4)
    return dict(traje='berserker', rojo_vivo=1.0, fuelle=1.3, p=con(cadera=(0, -.110, 0), giro=(4, 18, 0), torso=(4, 14, 0), cabeza=(2, 0, 0), boca=12, parpadoD=.42, parpadoI=.42, cenoD=26, cenoI=26, manoI=ase(-1, Q, a, (.20, .10, .98), .95, polo=(1.0, -.5, -.3)), manoD=ase(1, Q2, b, (.20, .10, .98), .95, polo=(1.0, -.5, -.3)), pieD=PZ(.120, .200, 40), pieI=PZ(-.140, -.180, -10, 0, 34)), viento=V(.20, .06, -.10), arma=a, mira=V(.20, 0, .98), arma2=b, mira2=V(-.20, 0, -.98), gesto=dict(furia=.88, boca='abierta', **{'gruñe': .8}, sonrisa=.2, orejas=.2), extra=[ex])
def forja():
    """Si nadie lo apura, baja el yunque y se arregla el filo con la otra hacha, que por detrás es martillo."""
    a = uni(V(.0, .80, .50)); Q = V(-.620, 1.600, .360); b = uni(V(-.80, -.14, .58)); Q2 = V(.720, .950, .470)
    def ex(m, E):
        m.pieza('Tronco', (0, 0, 0)); az = random.Random(3); c = V(.24, 0, .86); m.loft([ovalo(c + Y*y, X, Z, r, r, n=16, p=2, fase=.5) for y, r in ((0, .30), (.05, .275), (.30, .255), (.50, .262), (.52, .250))], lambda u, k, cc, n: mz(M3, M1, .35 + .4*max(0, n[2]) + .12*(k % 3 == 0)) if n[1] < .8 else M0, 'Cuero', jit=.09); m.tubo([c + V(math.cos(t)*.270, .40, math.sin(t)*.270) for t in np.linspace(0, 2*math.pi, 25)], [.020]*25, A2, 'Metal', n=6, tapas=(False, False)); k = 1.45
        m.pieza('YunqueSuelo', (0, 0, 0)); e = uni(V(-.96, 0, .28)); w = np.cross(Y, e); yunque_en(m, lambda x, y, z=0.0: c + V(0, .52, 0) + (e*x + Y*y + w*z)*k, 0, Y, w); m.pieza('Golpe', (0, 0, 0)); p = Q2 + b*.60 + V(.06, .02, .20); chispas_en(m, p, 170, .95, 1.1, az, 1.25, (4, 5, 5, 6)); [lengua_fuego(m, p, uni(V(math.cos(t), .5, math.sin(t))), .20, .030, az, 3) for t in np.linspace(0, 6.28, 8)[:-1]]
    return dict(traje='berserker', fuelle=1.2, p=con(cadera=(-.02, -.120, -.06), giro=(16, 6, 0), torso=(14, -5, -4), cabeza=(16, 12, 0), parpadoD=.30, parpadoI=.30, cenoD=10, cenoI=10, manoI=ase(-1, Q, a, (.55, -.20, .80), .95, polo=(1.0, .2, -.3)), manoD=ase(1, Q2, b, (-.30, -.50, -.80), .95, polo=(1.0, -.4, -.5)), pieD=PZ(.180, .080, 26), pieI=PZ(-.180, -.160, -34)), viento=V(.02, 0, -.04), arma=a, mira=V(-.05, .55, -.83), arma2=b, mira2=V(.50, 0, .86), rojo2=.95, gesto=dict(sin_yunque=1), extra=[ex])

def tibio():
    """A medio encender: todavía te está avisando."""
    d = quieto(); a = uni(V(-.46, -.42, .78)); b = uni(V(.46, -.42, .78)); d.update(p=con(cadera=(0, -.045, 0), giro=(8, 0, 0), torso=(6, 0, 0), cabeza=(10, 0, -2), parpadoD=.44, parpadoI=.44, cenoD=26, cenoI=26, manoI=ase(-1, V(-.840, .880, .280), a, (.10, -.75, -.60), .95, polo=(1.0, -.3, -.6)), manoD=ase(1, V(.840, .880, .280), b, (-.10, -.75, -.60), .95, polo=(1.0, -.3, -.6)), pieD=PZ(.120, .050, 24), pieI=PZ(-.120, .010, -26)), arma=a, mira=V(-.30, -.86, -.40), arma2=b, mira2=V(.30, -.86, -.40), rojo_vivo=.42, fuelle=1.2, gesto={'furia': .55, 'gruñe': 1.0, 'sonrisa': 0.0}, extra=[lambda m, E: ardor(E, m, .55, 3)]); return d
# ------------------------------------------------------------------------------ su secreto
COLA_S = [V(0, .250, -.300), V(.10, .150, -.430), V(.28, .110, -.500), V(.50, .100, -.440), V(.66, .095, -.280), V(.72, .100, -.120)]
def duerme():
    """Las noches de helada, en la puerta del que no tiene leña. Se va antes de que despierten."""
    return dict(traje='berserker', fuelle=.6, p=con(cadera=(0, -.535, -.060), giro=(-14, 0, 0), torso=(4, 0, 3), cabeza=(-2, -9, 11), boca=0, parpadoD=1.0, parpadoI=1.0, cenoD=0, cenoI=0, pieD=PZ(.110, .560, 28, .050, inc=-62), pieI=PZ(-.090, .500, -24, .050, inc=-58), manoD=man((.400, .640, .250), (-.95, .10, -.10), (-.10, -.25, .95), .30, 'R', polo=(1.0, .4, -.2)), manoI=man((-.740, .140, .020), (.95, .10, .30), (-.30, -.10, .95), .25, 'R', polo=(.9, .3, -.5))), viento=V(.0, 0, -.02), cola=COLA_S, gesto=dict(furia=.62, orejas=.0, ojos='feliz'))

# ------------------------------------------------------------------------------ caras
def cara(gesto, cabeza=(2, 0, 2), boca=0, **k):
    def f(): d = desarmado(); d['p'] = con(d['p'], cabeza=cabeza, boca=boca, **k); d['gesto'] = dict(gesto); return d
    return f
CARAS = dict(calma=cara({}, (0, 0, 2)), avisa=cara({'gruñe': 1.0, 'sonrisa': 0.0, 'orejas': .15}, (8, -4, -4), parpadoD=.46, parpadoI=.42, cenoD=28, cenoI=24), rie=cara(dict(boca='abierta', sonrisa=1.5, lengua=.55, ojos='feliz'), (-10, 6, 6), 15, cenoD=-6, cenoI=-6), duele=cara(dict(boca='abierta', sonrisa=-.6, orejas=.5), (-4, -8, -8), 8, parpadoD=.02, parpadoI=.04, cenoD=-12, cenoI=-14), rabia=cara({'furia': .9, 'boca': 'abierta', 'gruñe': 1.0, 'sonrisa': .1}, (6, 0, -3), 13, parpadoD=.46, parpadoI=.46, cenoD=30, cenoI=30))
def solo_furia(): d = H.solo(); d['gesto'] = dict(furia=1.0); return d
def con_rareza(f, r):
    def g(): d = f(); d['rareza'] = r; return d
    return g
POSES = dict(tibio=tibio, quieto=quieto, desarmado=desarmado, heroe=heroe, furia=furia, solo_furia=solo_furia, golpea=golpea, torbellino=torbellino, forja=forja, duerme=duerme, **CARAS, **{'be_' + r: con_rareza(quieto, r) for r in ('normal', 'epico', 'legendario')})
