"""golden_retriever_poses.py: las posturas del boceto del Golden Retriever y sus efectos (el espíritu del río, la patita que sana, el primer palo)."""
from golden_retriever import *
from golden_retriever_ropa import *
import golden_retriever as G, golden_retriever_ropa as R
from raton_ladron import bola, aro, disco, cuerda, costura
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)

# ============================================================================== efectos
def materiales_fx(m):
    m.material('Rio', (.52, .54, .56), emis=(.015, .085, .13), fuerza=1.0, rug=.25, met=.42); m.material('Sana', (.10, .16, .08), emis=(.10, .84, .20), fuerza=1.15, rug=.5)
def rio(m, pts, w=.180, crestas=True):
    """El espíritu del río: una cinta de agua que da la vuelta alrededor de él y termina en un pez."""
    materiales_fx(m); m.pieza('Rio', (0, 0, 0)); az = random.Random(12); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 74; X_ = [curva(cl, i/K) for i in range(K + 1)]; S = []; eje = V(0, 1.1, -.05)
    for i, x in enumerate(X_):
        u = i/K; t = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); o = (x - eje)*V(1, .15, 1); o = uni(o - t*np.dot(o, t)); b = np.cross(t, o); b = b if b[1] > 0 else -b; r = w*float(np.interp(u, (0, .06, .30, .50, .60, .645, .70, .78, .88, .96, 1), (.10, .22, .46, .50, .36, .26, .52, .92, 1.16, 1.06, .96)))*(1 + .10*math.sin(i*.9)); S.append((x + b*.018*math.sin(i*.6), t, o, b, r))
    m.loft([ovalo(x, b, o, r, r*.50, n=11, p=1.9, fase=.5) for x, t, o, b, r in S], lambda u, k, c, n: mz(W1, W0, .5 + .4*n[1]) if (n[1] < -.30 and u > .64) or (u > .66 and math.sin(u*61 + k*.9)*math.sin(u*23) > .58) else mz(W3, W1, min(1, max(0, .30 + .50*n[1] + .16*math.sin(u*190) + .14*((k + int(u*74)) % 2)))), 'Rio', (True, False), jit=.05)
    if crestas:
        for i in range(3, K - 3):                                                                                       # espuma en el lomo y salpicaduras
            x, t, o, b, r = S[i]
            for q in range(2): e = uni(b*az.uniform(.6, 1) + o*az.uniform(-.5, .7)); m.mechon(x + e*r*.62, uni(-t*.9 + e*.8), r*az.uniform(.7, 1.35), r*.26, r*.12, W1, W0, arriba=e, dobla=e*-.15, quilla=.6, perfil=((0, .5), (.4, 1), (.8, .6), (1, .05)), mat='Rio')
            if i % 2 == 0: e = uni(b*az.uniform(-.8, 1) + o*az.uniform(-.2, 1)); s = az.uniform(.010, .026); m.gema(x + e*r*az.uniform(1.5, 2.6) - t*az.uniform(0, .1), uni(-t + e), s, s*1.5, W1, 'Rio', n=6)
        for i in range(4, K - 4, 5):                                                                                    # hojas que arrastra
            x, t, o, b, r = S[i]; e = uni(b*az.uniform(-1, 1) + o); hoja(m, x + e*r*1.5, uni(t + e*az.uniform(-.5, .5)), uni(e + Y*.3), .110, .036, *((HOJ[i % 3])))
    x, t, o, b, r = S[-1]; r *= 1.10; up = uni(b*1.0); la = np.cross(t, up); pr = ((-.10, .86, .94, 0), (.10, 1.10, 1.16, .02), (.34, 1.16, 1.18, .03), (.60, 1.02, 1.00, .02), (.84, .76, .74, -.02), (1.02, .48, .46, -.07), (1.12, .22, .22, -.09)); q = lambda s_, x_=0, y_=0: x + t*s_*r*1.75 + la*x_*r + up*y_*r      # la cabeza del pez
    m.loft([ovalo(q(s_, 0, dy), la, up, r*wx*.86, r*wy*.98, n=12, p=2.1, fase=.5) for s_, wx, wy, dy in pr], lambda u, k, c, n: mz(W0, W1, .3) if np.dot(n, up) < -.35 else mz(W3, W1, min(1, max(0, .45 + .5*np.dot(n, up)))), 'Rio', jit=.04)
    m.gema(q(.28, 0, 1.12), up, r*.34, r*.09, '#ffb04a' if False else T1, 'Rio', n=8, arriba=tuple(t), aplana=.7)       # la mancha del koi
    for s in (1, -1):
        n = uni(la*s + up*.35 + t*.25); p = q(.66, s*.78, .34); m.gema(p, n, r*.25, r*.10, W0, 'Espuma', n=10); m.gema(p + n*r*.07, n, r*.155, r*.07, U2, 'Rio', n=9); m.gema(p + n*r*.12 + up*r*.05, n, r*.05, r*.03, V(1, 1, 1), 'Brillo', n=6)
        for j in range(4): d = uni(la*s*(1.1 - .1*j) - t*(.45 + .30*j) - up*(.10 + .16*j)); m.mechon(q(.02, s*.80, -.25), d, r*(1.9 - .24*j), r*.34, r*.06, W2, W0, arriba=uni(up + t*.3), dobla=tuple(-up*.25 - t*.3), quilla=.5, perfil=((0, .4), (.45, .9), (.8, 1), (1, .35)), mat='Rio')      # aletas
        m.tubo([q(1.02, s*.34, -.24), q(1.12, s*.75, -.42), q(.98, s*1.05, -.80), q(.72, s*1.10, -1.05)], [r*.075, r*.060, r*.045, r*.020], W1, 'Rio', n=5)
    m.trazo([(q(1.02, x_, -.34 - .08*(1 - abs(x_)*2)), uni(t - up*.6)) for x_ in (-.36, -.18, 0, .18, .36)], r*.045, r*.03, U2, 'Rio', lambda w_: 1)
    for j in range(6): m.mechon(q(-.25 + .16*j, 0, 1.05 - .02*j), uni(up - t*(.9 - .08*j)), r*(1.05 - .10*abs(j - 2)), r*.20, r*.06, W2, W0, arriba=la, quilla=1, perfil=((0, .6), (.4, 1), (.8, .6), (1, .1)), mat='Rio')                         # aleta del lomo
    for i, L_ in ((int(K*.635), .42),):                                                  # la cola del pez y sus aletas de abajo
        x, t, o, b, r = S[i]
        if L_:
            for j in range(9): a = (j - 4)/4; m.mechon(x + t*.03, uni(-t*(1 - .35*abs(a)) + b*a*1.15), L_*(.62 + .38*abs(a)), .058, .012, W2 if j % 2 else W3, W0, arriba=o, dobla=tuple(b*a*.10 - t*.05), quilla=1, perfil=((0, .35), (.5, 1), (.85, .8), (1, .1)), mat='Rio')
        else: [m.mechon(x - b*r*.7 + o*sg_*r*.3, uni(-t*.8 - b*.8 + o*sg_*(.3 + .2*j)), .17 - .03*j, .038, .009, W2, W0, arriba=o, quilla=1, perfil=((0, .5), (.5, 1), (.85, .8), (1, .1)), mat='Rio') for sg_ in (1, -1) for j in range(3)]
    x, t, o, b, r = S[2]
    for j in range(7): a = (j - 3)/3; m.mechon(x, uni(-t + b*a*.95), .30*(1 - .22*(1 - abs(a))), .040, .010, W2, W0, arriba=o, dobla=tuple(b*a*.2), quilla=1, perfil=((0, .4), (.5, 1), (.85, .8), (1, .1)), mat='Rio')                             # la cola
HOJ = ((R.c_('#6fa648')[0], R.c_('#cfe27a')[0]), (R.c_('#4b9447')[0], R.c_('#a9cf5c')[0]), (R.c_('#ee8b2c')[0], R.c_('#ffd07a')[0]))

def patita(m, c, N, r, U=Y):
    """La patita verde del Toque sanador."""
    materiales_fx(m); m.pieza('Patita', (0, 0, 0)); N = uni(N); U = uni(np.asarray(U, float) - N*np.dot(U, N)); S = np.cross(U, N); f = superficie(lambda x, y: np.asarray(c, float) + S*x + U*y, lambda x, y: np.asarray(c, float) + S*x + U*y - N); huella(m, f, 0, 0, r, V(1, 1, 1), mat='Sana', alto=.030); huella(m, f, 0, 0, -r if False else r, V(1, 1, 1), mat='Sana', alto=-.030)
    for i in range(14): a = 2*math.pi*i/14; k = 1.55 + .22*math.sin(i*2.3); m.gema(np.asarray(c, float) + (S*math.cos(a) + U*math.sin(a))*r*k + N*.02*math.sin(i), N, r*.055, r*.12, V(1, 1, 1), 'Sana', n=5)
def circulo(m, r=1.15, c=(0, .012, 0)):
    """El Círculo ancestral: un anillo de luz en el pasto, con patitas."""
    materiales_fx(m); m.pieza('Circulo', (0, 0, 0)); c = np.asarray(c, float); aro(m, c, Y, r, .020, V(1, 1, 1), 'Sana', n=64, n2=5); aro(m, c, Y, r*.80, .010, V(1, 1, 1), 'Sana', n=56, n2=5)
    for i in range(12):
        a = 2*math.pi*i/12 + .12; p = c + V(math.sin(a), 0, math.cos(a))*r*.90; o = V(math.sin(a), 0, math.cos(a)); s = np.cross(o, Y); f = superficie(lambda x, y, p=p, o=o, s=s: p + s*x - o*y, lambda x, y, p=p: p - Y); huella(m, f, 0, 0, .062, V(1, 1, 1), mat='Sana', alto=.010)
        a += .26; p = c + V(math.sin(a), 0, math.cos(a))*r*1.02; m.mechon(p, uni(Y + V(math.sin(i*2.), 0, math.cos(i*3.))*.12), .16 + .12*((i*7) % 5)/5, .012, .012, V(1, 1, 1), V(1, 1, 1), quilla=1, mat='Sana')

def palo(m, Q, a, d, L=.62):
    """El primer palo: una rama cualquiera, mordida, que de tanto cuidarla volvió a brotar."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); m.pieza('Palo', (0, 0, 0)); az = random.Random(8); ce = lambda y: Q + a*y + d*.018*math.sin(y*7) + s*.014*math.sin(y*11 + 1); co = lambda u, kk, c, n: mz(M3, M0, min(1, max(0, .42 + .34*n[1] + .2*(kk % 2)))); N = 13; Y_ = np.linspace(-L, L, N); m.tubo([ce(y) for y in Y_], [.040 + .006*math.sin(y*9) - .010*abs(y)/L for y in Y_], co, 'Cuero', n=8, jit=.07)
    for e in (1, -1): m.gema(ce(e*L), a*e, .030, .006, T0, 'Cuero', n=8)
    for y, t, l in ((.34, 1.0, .20), (-.30, -.9, .16), (.50, -1.6, .12)): p = ce(y); e = uni(s*math.sin(t) + d*math.cos(t)*.6 + a*.6*np.sign(y) + Y*.8); m.tubo([p, p + e*l*.6, p + e*l + Y*.02], [.020, .015, .008], co, 'Cuero', n=6); [hoja(m, p + e*l*k, uni(e*.4 + Y*.5 + s*z), uni(Y + d*.5), .115, .038, E3, E0 if k == 1 else E1) for k, z in ((1, .1), (.75, .9), (.8, -.9))]
    for y in (.17, .22, .27, -.17, -.22, -.27): p = ce(y); [m.trazo([(p + (uni(d*math.cos(t) + Y*math.sin(t)))*.0415 + a*j*.010, uni(d*math.cos(t) + Y*math.sin(t))) for j in (-1, 0, 1)], .013, .005, M0, 'Cuero', lambda w: 1) for t in (.2, 1.1)]

# ============================================================================== posturas
PLANTADO = dict(pieD=PZ(.075, .060, 16), pieI=PZ(-.075, -.020, -24))
def heroe():
    """El póster: planta el bastón y el río le salta a la mano convertido en pez."""
    Q, a = baston_en(-.800, .260, (-.05, .03), .98); r = [(1.75, -.32, -2.60), (1.62, .06, -2.00), (1.02, .46, -1.16), (-.10, .86, -1.10), (-1.04, 1.22, -.84), (-1.36, 1.62, -.28), (-1.12, 2.12, -.62), (-.30, 2.50, -.86), (.62, 2.58, -.66), (1.20, 2.46, -.26), (1.34, 2.10, .14), (1.10, 1.76, .42)]
    return dict(traje='chaman', p=con(cadera=(.018, -.030, 0), giro=(-2, 4, 1), torso=(-4, 6, 0), cabeza=(-6, 8, 5), boca=20, cejaD=.05, cejaI=.05, parpadoD=.06, parpadoI=.06, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=man((.700, 1.060, .470), (.78, .20, -.58), (.50, .28, .82), .10, 'R', polo=(1.0, -.9, -.1)), **PLANTADO), viento=V(.34, .06, -.20), arma=1, largo=(.98, 1.16), gesto=dict(lengua=.75, mirada=(6, 4)), extra=[lambda m, E: rio(m, r)], cola=None)
def desarmado(): d = quieto(); d['p'] = con(d['p'], manoI=BASE['manoI']); d.pop('arma'); return d
def sana():
    """El Círculo ancestral: levanta el bastón y el suelo se llena de patitas verdes."""
    Q = V(-.760, 1.700, .260); a = uni(V(-.16, 1, .10)); return dict(traje='chaman', p=con(cadera=(0, -.050, 0), giro=(-3, 0, 0), torso=(-7, -4, 0), cabeza=(-14, -6, -4), boca=24, cejaD=.08, cejaI=.08, parpadoD=.08, parpadoI=.08, manoI=ase(-1, Q, a, (.40, .05, .92), .95, polo=(1.0, -.1, -.4)), manoD=man((.760, 1.040, .420), (.72, .30, -.55), (.55, .20, .80), .10, 'R', polo=(1.0, -.6, -.2)), **PLANTADO), viento=V(.10, .30, -.22), arma=1, largo=(.90, .92), gesto=dict(lengua=.35, mirada=(-6, -8)), extra=[lambda m, E: circulo(m), lambda m, E: patita(m, E.mundo('ManoD', MUNECA) + V(.10, .52, .20), V(.15, 0, 1), .150)])
def aguanta():
    """Guardián: el escudo adelante y el cuerpo detrás. Nadie pasa, y el que está atrás respira."""
    c, N = V(.300, .800, .800), uni(V(.20, .04, 1)); U = V(.03, 1, -.05); S = np.cross(uni(U), N); Q = V(-.700, 1.250, .020); a = uni(V(.10, .06, 1))
    return dict(traje='guardian', gorguera=.80, p=con(cadera=(-.020, -.150, .020), giro=(8, -10, 0), torso=(8, -10, 0), cabeza=(-3, 4, -3), boca=8, cenoD=12, cenoI=12, cejaD=-.02, cejaI=-.02, parpadoD=.26, parpadoI=.26, pieD=PZ(.050, .340, 10), pieI=PZ(-.110, -.330, -34, talon=16), manoD=ase(1, c - N*.115 + Y*.04, S*-1 + Y*.05, N*.6 + Y*.4, 1.0, polo=(1.0, -.2, -.5)), manoI=ase(-1, Q, a, (.55, -.75, .05), .95, polo=(1.0, .0, -.7))), viento=V(.06, .20, -.55), arma=1, escudo=(c, N, U), mira=V(0, 1, 0), largo=(.85, 1.35), gesto=dict(boca='cerrada'), lanza=(Q, a))
def apunta():
    """Rastreador: las piernas abiertas y la escopeta a la altura de la cadera."""
    Q, u = V(-.330, .960, .360), uni(V(.12, .10, 1)); return dict(traje='rastreador', gorguera=.62, p=con(cadera=(0, -.090, 0), giro=(5, -12, 0), torso=(6, -12, 0), cabeza=(-3, 14, -3), boca=8, cenoD=10, cenoI=10, cejaD=-.01, cejaI=-.01, parpadoD=.24, parpadoI=.24, pieD=PZ(.060, .260, 10), pieI=PZ(-.110, -.260, -32, talon=8), manoI=ase(-1, Q, u, (.55, -.55, .30), .95, polo=(1.0, .1, -.7)), manoD=ase(1, Q + u*.470 + Y*.0, u, (-.62, .60, .10), .80, polo=(1.0, -.7, .1))), viento=V(.20, .06, -.30), arma=(Q, u), mira=V(-.10, 1, -.05), gesto=dict(boca='cerrada'))
SENTADO = dict(cadera=(0, -.560, -.040), pieD=PZ(.150, .470, 30, .045, inc=-60), pieI=PZ(-.150, .470, -30, .045, inc=-60)); COLA_SENTADO = [(0, .270, -.300), (.180, .210, -.440), (.440, .215, -.440), (.690, .300, -.330), (.860, .480, -.210), (.930, .700, -.140)]
def secreto():
    """¿Me lo tiras?: sentado, con el primer palo atravesado en la boca y la cola que no para."""
    return dict(p=con(giro=(-6, 0, 0), torso=(10, 0, 2), cabeza=(-9, 6, 11), boca=9, cejaD=.12, cejaI=.12, cenoD=-13, cenoI=-13, parpadoD=.04, parpadoI=.04, manoD=man((.240, .330, .560), (-.95, .10, .25), (.10, -.10, 1), .20, 'R', polo=(1.0, -.2, -.6)), manoI=man((-.240, .330, .560), (.95, .10, .25), (-.10, -.10, 1), .20, 'R', polo=(1.0, -.2, -.6)), **SENTADO), viento=V(.05, .03, -.06), cola=COLA_SENTADO, op_cola=dict(cae=.7), gesto=dict(boca='abierta', lengua=0.0, mirada=(-3, 5), pupila=18.0), extra=[lambda m, E: palo(m, E.mundo('Cabeza', h_(0, -.178, .345)), E.giro('Cabeza', X), E.giro('Cabeza', Z))])
def juega():
    """La invitación a jugar: pecho al suelo y cola arriba."""
    return dict(p=con(cadera=(0, -.250, -.300), giro=(56, 0, 0), torso=(12, 0, 0), cabeza=(-10, 0, 12), boca=22, cejaD=.10, cejaI=.10, parpadoD=.02, parpadoI=.02, pieD=PZ(.100, -.300, 14), pieI=PZ(-.100, -.300, -14), manoD=man((.460, .130, .860), (-.98, .05, .10), (.10, -.12, 1), .06, 'R', polo=(1.0, .5, -.6)), manoI=man((-.460, .130, .860), (.98, .05, .10), (-.10, -.12, 1), .06, 'R', polo=(1.0, .5, -.6))), viento=V(.05, .05, -.10), cola=[(0, .760, -.540), (.040, .930, -.650), (.120, 1.150, -.720), (.250, 1.360, -.700), (.390, 1.540, -.620), (.500, 1.680, -.500)], gesto=dict(lengua=1.0, mirada=(0, 6)))
def caras():
    o = {}
    for n, g, k in (('contento', dict(ojos='feliz', lengua=1.0), dict(boca=26, cejaD=.10, cejaI=.10, cabeza=(-4, 0, 9))),
                    ('curioso', dict(boca='cerrada', mirada=(8, 4)), dict(boca=0, cejaD=.12, cejaI=.02, cenoD=-6, cabeza=(2, -8, 20), parpadoD=.0, parpadoI=.08)),
                    ('preocupado', dict(boca='cerrada', pupila=18.0, mirada=(0, -4)), dict(boca=0, cenoD=-26, cenoI=-26, cejaD=.12, cejaI=.12, parpadoD=.16, parpadoI=.16, cabeza=(9, 4, -8))),
                    ('decidido', dict(boca='cerrada'), dict(boca=0, cenoD=17, cenoI=17, cejaD=-.05, cejaI=-.05, parpadoD=.32, parpadoI=.32, cabeza=(4, 0, 0)))):
        d = quieto(); d['p'] = con(d['p'], **k); d['gesto'] = g; o[n] = (lambda d=d: d)
    return o
def con_ojos():
    """Cada expresión con cada opción de ojos, para elegir: o_almendra_curioso…"""
    o = {}
    from golden_retriever_ojos import BOTON
    marca = dict(decidido=dict(boca=0, cenoD=27, cenoI=27, cejaD=-.10, cejaI=-.10, parpadoD=.44, parpadoI=.44, cabeza=(8, 0, 0)), preocupado=dict(boca=0, cenoD=-27, cenoI=-27, cejaD=.10, cejaI=.10, parpadoD=.30, parpadoI=.30, cabeza=(10, 4, -8)))      # el botón no tiene iris: la emoción la llevan el párpado, la ceja y la cabeza
    for e in ('almendra', 'cachorro', 'miel', 'boton', 'risueno', *BOTON):
        for n, f in dict(quieto=quieto, **caras()).items():
            def g(e=e, f=f, n=n):
                d = dict(f()); d['gesto'] = dict(d.get('gesto', {}), estilo=e)
                if e in BOTON and n in marca: d['p'] = con(d['p'], **marca[n])
                if n == 'preocupado' and e == 'b_oval': d['p'] = con(d['p'], parpadoD=.12, parpadoI=.12)
                if n == 'decidido' and e in BOTON and e != 'b_calmo': d['p'] = con(d['p'], cejaD=-.17, cejaI=-.17, cenoD=30, cenoI=30, **(dict(parpadoD=.47, parpadoI=.47) if e == 'b_oval' else {}))
                return d
            o[f'o_{e}_{n}'] = g
    return o
def rarezas():
    o = {}
    for r in ('normal', 'epico', 'legendario'):
        for c, f in (('ch', quieto), ('gu', guardian), ('ra', rastreador)): o[f'{c}_{r}'] = (lambda r=r, f=f: dict(f(), rareza=r))
    return o
POSES = dict(desarmado=desarmado, heroe=heroe, sana=sana, aguanta=aguanta, apunta=apunta, secreto=secreto, juega=juega, **caras(), **con_ojos(), **rarezas())
