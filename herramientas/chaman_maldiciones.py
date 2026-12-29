"""Lo que usa el Chamán en sus maldiciones: el cuervo que se para en la cabeza, la lechuza gigante del tótem, el ratoncito en que se convierte el enemigo, y el clavo y la sombra
de la Sombra clavada. Mismas medidas y mismos ejes que chaman_animales.py.

    python3 herramientas/chaman_maldiciones.py [foto.jpg]      escribe arte3d/vivos/espiritus/<cosa>.glb

El cuervo y la lechuza van hechos de luz (los pinta el juego); el ratoncito y el clavo llevan sus colores. La sombra es plana, con los pies en el origen y la cabeza hacia +Z a un bloque.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from chaman_animales import X, Y, Z, TAU, SAL, c_, sec, seno, luz, empieza
def anillo(y, z, a, b, n=12, p=2.3): return ovalo(V(0, y, z), X, Z, a, b, n=n, p=p, fase=.5)                 # sección acostada, para lo que está parado

# ------------------------------------------------------------------------------ el cuervo (con las patas en y = 0)
def cuervo():
    m = empieza('Cuervo'); A, B, C, D, W = c_('#b9a4d8', '#6f5a96', '#3b2a58', '#1c1230', '#fff0ff'); co = luz(C, A)
    m.pieza('Cuervo', (0, 0, 0)); m.pieza('Cuerpo', V(0, .22, 0), 'Cuervo')
    m.loft([sec(-.30, .20, .03, .03), sec(-.20, .21, .085, .075), sec(-.04, .245, .125, .12), sec(.10, .29, .115, .125), sec(.19, .335, .075, .085)], co)
    for f in range(3):
        for i in range(5): a = math.radians(198 + 36*i); m.mechon(V(math.cos(a)*.10, .28 + math.sin(a)*.085 - .02*f, .16 - .10*f), V(math.cos(a)*.25, -.35 + math.sin(a)*.2, -1), .15, .055, .016, B, A if f == 0 else C, arriba=V(math.cos(a), math.sin(a), 0))
    m.pieza('Cabeza', V(0, .355, .15), 'Cuerpo'); m.loft([sec(.08, .36, .055, .06), sec(.16, .395, .092, .092), sec(.26, .40, .084, .080), sec(.335, .385, .045, .045)], co, jit=.02)
    m.tubo([V(0, .395, .31), V(0, .388, .41), V(0, .362, .49), V(0, .335, .515)], [.046, .036, .018, .002], [C, D], n=8)
    for sg in (1, -1): m.gema(V(sg*.072, .415, .275), V(sg*.88, .12, .45), .026, .015, W, 'Ojo', n=8, aplana=.75)
    for i in range(5): a = math.radians(40 + 25*i); m.mechon(V(math.cos(a)*.05, .40 + math.sin(a)*.06, .17), V(math.cos(a)*.35, math.sin(a)*.65, -1), .16, .045, .013, B, A, arriba=V(math.cos(a), math.sin(a), 0))
    m.pieza('Cola', V(0, .21, -.24), 'Cuerpo')
    for i in range(5): a = math.radians(-22 + 11*i); m.mechon(V(math.sin(a)*.04, .21, -.22), V(math.sin(a), -.10, -math.cos(a)), .34, .05, .010, B, C if i % 2 else A, arriba=Y, perfil=((0, .4), (.4, .9), (.75, 1), (.93, .7), (1, .15)))
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Ala' + l, V(sg*.085, .32, .08), 'Cuerpo'); m.hueso(V(sg*.06, .32, .09), V(sg*.46, .33, .12), [(0, .04, .055, .05), (.5, .028, .045, .04), (1, .018, .024, .024)], co, lado=Z, n=7)
        for i in range(9): x = .08 + .048*i; q = max(0, i - 4)/4; m.mechon(V(sg*x, .322 + .002*i, .085), V(sg*(.06 + .95*q), -.03, -1 + .25*q), .30 + .035*i - .012*q*i, .046, .009, B, A if i % 2 else C, arriba=Y, perfil=((0, .45), (.4, .95), (.75, 1), (.94, .6), (1, .1)))
        for i in range(6): m.mechon(V(sg*(.08 + .06*i), .338, .115), V(sg*.12, .03, -1), .15, .042, .012, A, B, arriba=Y)
        m.pieza('Pata' + l, V(sg*.05, .17, .02), 'Cuerpo'); m.tubo([V(sg*.05, .16, .02), V(sg*.052, .02, .03)], [.024, .013], [C, D], n=6)
        for i in range(4): a = math.radians((-32, 0, 32, 180)[i]); d = V(math.sin(a), 0, math.cos(a)); m.tubo([V(sg*.052, .02, .03), V(sg*.052, .022, .03) + d*.05, V(sg*.052, -.01, .03) + d*.088], [.013, .011, .001], D, n=5)
    plega = lambda sg, k: giro(z=-sg*10*k) @ giro(y=sg*84*k) @ giro(x=-46*k)                                                                                 # el ala guardada, colgando a lo largo del cuerpo
    T = .40
    def vuela(t):
        s, s2 = seno(t, T), seno(t, T, -.12); d = {'Cuerpo': dict(t=V(0, -.05*s, 0), r=giro(x=-6)), 'Cola': dict(r=giro(x=10*s2)), 'PataD': dict(r=giro(x=62)), 'PataI': dict(r=giro(x=62))}
        for l, sg in (('D', 1), ('I', -1)): d['Ala' + l] = dict(r=giro(z=sg*(10 + 46*s), y=sg*10*max(0, -s)))
        return d
    m.clip('Vuela_loop', T, vuela)
    def posa(t):
        y = curva([(0, 0), (.35, 0), (.45, 34), (1.0, 34), (1.1, -30), (1.6, -30), (1.72, 0), (2.4, 0)], t); r = curva([(0, 0), (.45, 0), (.60, 26), (.95, 26), (1.1, 0), (1.25, -22), (1.55, -22), (1.72, 0), (2.4, 0)], t)
        d = {'Cuerpo': dict(t=V(0, .008*seno(t, 1.2), 0), r=giro(x=2*seno(t, 1.2))), 'Cabeza': dict(r=giro(y=y, z=r)), 'Cola': dict(r=giro(x=-8 + 5*seno(t, 1.2, .2)))}
        for l, sg in (('D', 1), ('I', -1)): d['Ala' + l] = dict(r=plega(sg, 1))
        return d
    m.clip('Posa_loop', 2.4, posa)
    def pica(t):
        k = curva([(0, 0), (.08, -.35), (.17, 1), (.25, .15), (.33, 1), (.42, .1), (.55, 0)], t); d = {'Cuerpo': dict(r=giro(x=44*k)), 'Cabeza': dict(r=giro(x=52*max(0, k))), 'Cola': dict(r=giro(x=26*k)), 'PataD': dict(r=giro(x=-44*k)), 'PataI': dict(r=giro(x=-44*k))}
        for l, sg in (('D', 1), ('I', -1)): a = .55 + .25*math.sin(t*40); d['Ala' + l] = dict(r=plega(sg, a) @ giro(z=sg*38*(1 - a)))
        return d
    m.clip('Pica', .55, pica); return m

# ------------------------------------------------------------------------------ la lechuza del tótem, enorme y de frente (el centro del cuerpo, en el origen)
def lechuza():
    m = empieza('Lechuza'); m.material('Iris', (1, .72, .10)); m.material('Pupila', (.06, .01, .10)); A, B, C, D, W = c_('#e6c8ff', '#a878e0', '#6a3cae', '#341a62', '#fff6ff')
    co = lambda u, k, c, n: mz(C, A, min(1, max(0, .45 + .45*n[2] + .25*n[1])))
    m.pieza('Lechuza', (0, 0, 0)); m.pieza('Cuerpo', V(0, 0, 0), 'Lechuza'); m.loft([anillo(-1.10, -.02, .12, .10), anillo(-.95, 0, .38, .30), anillo(-.50, .02, .62, .46), anillo(-.05, .03, .68, .50), anillo(.35, .02, .60, .45), anillo(.60, 0, .46, .36)], co)
    for f in range(5):                                                                                                                    # el pecho, en hileras
        y = .42 - .26*f; r = (.56, .66, .68, .62, .50)[f]
        for i in range(8 - (f % 2)): a = math.radians(-70 + (140/(7 - (f % 2)))*i); m.mechon(V(math.sin(a)*r*.92, y, math.cos(a)*r*.72), V(math.sin(a)*.25, -1, math.cos(a)*.30), .40, .145, .035, mz(A, B, .18*f), W if (i + f) % 2 else B, arriba=V(math.sin(a), .1, math.cos(a)), perfil=((0, .7), (.4, 1), (.78, .72), (1, .06)))
    m.pieza('Cabeza', V(0, .60, 0), 'Cuerpo'); m.loft([anillo(.42, 0, .44, .34), anillo(.62, .03, .62, .46), anillo(.90, .05, .70, .50), anillo(1.18, .03, .62, .46), anillo(1.36, 0, .40, .32), anillo(1.44, -.02, .16, .14)], co)
    for sg in (1, -1):
        m.en('Cabeza'); m.mechon(V(sg*.34, 1.24, .10), V(sg*.62, 1, -.12), .62, .20, .06, B, W, arriba=Z, dobla=V(sg*.05, .05, -.10))                             # los penachos
        o = V(sg*.315, .88, .44); e_ = uni(V(sg*.26, .02, 1))
        for i in range(18):                                                                                                                # la cara: un plato de plumas alrededor de cada ojo
            a = TAU*i/18; S, N = marco(e_); d = S*math.cos(a) + N*math.sin(a); m.mechon(o + d*.20 - e_*.02, d + e_*.10, .25 + .05*math.sin(3*i), .058, .018, W, mz(A, B, .4*(i % 2)), arriba=e_, perfil=((0, .8), (.5, 1), (.85, .6), (1, .1)))
        l = 'D' if sg > 0 else 'I'
        m.pieza('Ojo' + l, o + e_*.03, 'Cabeza'); m.gema(o + e_*.03, e_, .245, .085, W, 'Iris', n=16, h2=.05)
        m.pieza('Pupila' + l, o + e_*.10, 'Ojo' + l); m.gema(o + e_*.10, e_, .125, .040, W, 'Pupila', n=14, h2=.03); m.gema(o + e_*.135 + V(-.045, .055, 0), e_, .036, .018, W, 'Ojo', n=8, h2=.01)
        m.pieza('Parpado' + l, o + e_*.02 + V(0, .26, 0), 'Cabeza'); m.gema(o + e_*.05, e_, .270, .115, B, 'Pelo', n=16, h2=.03)
        m.en('Cabeza'); m.mechon(o + V(-sg*.20, .16, .10), V(sg*1, .52, .10), .52, .075, .045, C, D, arriba=Z, perfil=((0, .7), (.3, 1), (.75, .7), (1, .1)))                 # la ceja, que le da la cara de enojada
    m.en('Cabeza'); m.tubo([V(0, .86, .50), V(0, .76, .66), V(0, .64, .68), V(0, .56, .62)], [.085, .075, .045, .004], [W, B], n=8)
    m.pieza('Cola', V(0, -.95, -.10), 'Cuerpo')
    for i in range(7): a = math.radians(-30 + 10*i); m.mechon(V(math.sin(a)*.18, -.92, -.10), V(math.sin(a), -math.cos(a), -.1), .72, .13, .02, B, A if i % 2 else C, arriba=Z, perfil=((0, .5), (.5, .95), (.85, .8), (1, .15)))
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Ala0' + l, V(sg*.50, .34, -.04), 'Cuerpo'); m.hueso(V(sg*.40, .34, -.04), V(sg*1.55, .52, -.06), [(0, .16, .14, .14), (.5, .11, .10, .10), (1, .09, .08, .08)], co, lado=Y, n=8)
        for i in range(8): x = .52 + .145*i; m.mechon(V(sg*x, .36 + .022*i, -.08), V(sg*(.10 + .03*i), -1, -.04), 1.02 + .06*i, .150, .024, B, A if i % 2 else C, arriba=Z, perfil=((0, .5), (.4, .95), (.75, 1), (.94, .65), (1, .12)))
        for i in range(9): x = .46 + .13*i; m.mechon(V(sg*x, .40 + .02*i, .02), V(sg*.12, -1, .05), .50, .130, .030, A, W if i % 2 else B, arriba=Z)
        m.pieza('Ala1' + l, V(sg*1.55, .52, -.06), 'Ala0' + l); m.hueso(V(sg*1.50, .51, -.06), V(sg*2.35, .74, -.06), [(0, .09, .08, .08), (1, .04, .04, .04)], co, lado=Y, n=7)
        for i in range(9): a = math.radians(4 + 9.5*i); L = 1.42 + .10*i - .016*i*i; m.mechon(V(sg*(1.58 + .092*i), .53 + .022*i, -.08), V(sg*math.sin(a), -math.cos(a), -.02), L, .128, .022, A, mz(B, C, .1*i), arriba=Z, perfil=((0, .45), (.4, .95), (.72, .92), (.93, .50), (1, .08)))
        for i in range(7): m.mechon(V(sg*(1.54 + .11*i), .56 + .025*i, .02), V(sg*(.18 + .12*i), -1, .05), .52, .115, .028, A, W if i % 2 else B, arriba=Z)
    J = 2.4
    def abre(t):
        u = curva([(0, 0), (.10, 0), (.42, 1.10), (.56, 1), (2.0, 1), (2.4, 1)], t); o = curva([(0, 0), (.50, 0), (.62, 1.06), (.70, 1), (1.18, 1), (1.24, .1), (1.30, 1), (2.4, 1)], t); b = curva([(0, 0), (1.02, 0), (1.14, -.55), (1.30, 1), (1.62, .1), (2.4, 0)], t); s = seno(t, 1.1)
        d = {'Cuerpo': dict(r=giro(x=-6 + 10*u - 9*b), s=V(1, .86 + .14*u, 1)), 'Cabeza': dict(r=giro(x=24*(1 - u) - 6 + 12*max(0, b)), t=V(0, -.14*(1 - u), 0)), 'Cola': dict(r=giro(x=-8*s*u))}
        for l, sg in (('D', 1), ('I', -1)):
            d['Ala0' + l] = dict(r=giro(y=sg*(-48*max(0, b) + 22*max(0, -b))) @ giro(z=sg*(-72*(1 - u) + 8*u + 5*s*u))); d['Ala1' + l] = dict(r=giro(y=sg*(-34*max(0, b))) @ giro(z=sg*(-86*(1 - u) + 6*s*u)))
            k = min(1.15, max(0, o)); d['Parpado' + l] = dict(s=V(1.0, max(.02, 1 - k), max(.02, 1 - .6*k))); d['Pupila' + l] = dict(s=V(1, 1, 1)*(1.0 - .42*suave((t - 1.02)/.12) + .30*suave((t - 1.6)/.3)))
        return d
    m.clip('Abre', J, abre); return m

# ------------------------------------------------------------------------------ el ratoncito: chico, gris y muerto de susto (con sus colores)
def ratoncito():
    m = empieza('Ratoncito'); m.material('Negro', (.02, .02, .03)); A, B, C, P, Q, W = c_('#8d909e', '#6d7080', '#4b4e5e', '#dd8a96', '#c4606e', '#d2cbc0'); pelo = lambda u, k, c, n: mz(mz(C, A, min(1, max(0, .5 + .5*n[1]))), W, min(1, max(0, n[2]*1.5 - .55)))
    m.pieza('Ratoncito', (0, 0, 0)); m.pieza('Cuerpo', V(0, .05, 0), 'Ratoncito'); m.loft([anillo(.005, 0, .09, .08), anillo(.06, 0, .150, .135), anillo(.15, 0, .155, .140), anillo(.24, .01, .120, .110), anillo(.31, .02, .080, .080)], pelo)
    m.pieza('Cabeza', V(0, .31, .02), 'Cuerpo'); m.loft([sec(-.13, .385, .05, .05), sec(-.08, .39, .115, .11), sec(.01, .39, .142, .128), sec(.09, .375, .112, .098), sec(.16, .355, .062, .055), sec(.205, .350, .026, .024)], lambda u, k, c, n: mz(mz(C, A, min(1, max(0, .55 + .45*n[1]))), W, min(1, max(0, -n[1]*1.4 - .35))))
    m.gema(V(0, .356, .214), Z, .026, .022, Q, 'Pelo', n=8)
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Oreja' + l, V(sg*.085, .47, -.03), 'Cabeza'); e_ = uni(V(sg*.22, .05, 1)); o = V(sg*.150, .545, -.03); m.gema(o, e_, .112, .020, B, 'Pelo', n=12, h2=.018); m.gema(o + e_*.012, e_, .082, .018, P, 'Pelo', n=12, h2=.004)
        m.en('Cabeza'); m.gema(V(sg*.082, .415, .098), uni(V(sg*.62, .22, .75)), .036, .022, W, 'Negro', n=10); m.gema(V(sg*.082, .415, .098) + uni(V(sg*.62, .22, .75))*.016 + V(-.008, .012, 0), uni(V(sg*.62, .22, .75)), .012, .008, W, 'Ojo', n=6)
        for i in range(3): m.tubo([V(sg*.045, .350 - .010*i, .175), V(sg*.17, .365 - .032*i, .160)], [.0045, .0012], W, n=4)
        m.pieza('Brazo' + l, V(sg*.095, .245, .06), 'Cuerpo'); m.tubo([V(sg*.095, .245, .06), V(sg*.105, .20, .13), V(sg*.045, .235, .175)], [.034, .028, .020], [B, A], n=7); m.gema(V(sg*.038, .243, .185), uni(V(-sg*.3, .3, 1)), .024, .020, P, 'Pelo', n=7)
        m.pieza('Pata' + l, V(sg*.085, .04, .02), 'Cuerpo'); m.loft([sec(-.01, .030, .034, .026, x=sg*.088, n=8), sec(.07, .028, .044, .026, x=sg*.094, n=8), sec(.14, .024, .036, .020, x=sg*.100, n=8), sec(.165, .022, .014, .010, x=sg*.101, n=8)], P)
        m.en('Cabeza'); m.caja(V(sg*.0115, .322, .186), X, Y, Z, (.010, .018, .006), W, b=.2)
    m.pieza('Cola', V(0, .05, -.10), 'Cuerpo'); m.tubo([V(0, .05, -.10), V(.05, .035, -.24), V(.17, .03, -.33), V(.31, .05, -.32), V(.37, .12, -.24), V(.34, .19, -.20)], [.026, .021, .017, .013, .010, .003], [Q, P], n=6)
    def tiembla(t):
        s = seno(t, .12); d = {'Cuerpo': dict(t=V(.006*s, 0, 0), s=V(1.02, .96, 1.02)), 'Cabeza': dict(t=V(-.007*s, -.012, 0), r=giro(x=8, z=2*s)), 'Cola': dict(r=giro(y=5*s))}
        for l, sg in (('D', 1), ('I', -1)): d['Oreja' + l] = dict(r=giro(x=-34, z=-sg*(22 + 3*s))); d['Brazo' + l] = dict(r=giro(x=-14 + 3*s))
        return d
    m.clip('Tiembla_loop', .24, tiembla)
    def mira(t):
        y = curva([(0, 0), (.12, 0), (.24, 42), (.55, 42), (.70, -42), (1.05, -42), (1.18, 0), (1.4, 0)], t); s = curva([(0, 0), (.10, .20), (.20, -.10), (.30, 0), (1.4, 0)], t); d = {'Cuerpo': dict(s=V(1 - s*.5, 1 + s, 1 - s*.5)), 'Cabeza': dict(r=giro(y=y, z=.18*y)), 'Cola': dict(r=giro(y=12*seno(t, .7)))}
        for l, sg in (('D', 1), ('I', -1)): d['Oreja' + l] = dict(r=giro(x=-6*abs(seno(t, .35)), z=-sg*8)); d['Brazo' + l] = dict(r=giro(x=8*seno(t, .35, .25*sg)))
        return d
    m.clip('Mira', 1.4, mira)
    def bola(t):
        s = seno(t, .2); d = {'Cabeza': dict(r=giro(x=-24)), 'Cola': dict(r=giro(x=20*s, y=30))}
        for l, sg in (('D', 1), ('I', -1)): d['Oreja' + l] = dict(r=giro(x=-40 + 10*s)); d['Brazo' + l] = dict(r=giro(z=sg*(70 + 14*s)) @ giro(x=-60)); d['Pata' + l] = dict(r=giro(z=sg*(38 - 12*s)) @ giro(x=30*s*sg))
        return d
    m.clip('Bola_loop', .2, bola); return m

# ------------------------------------------------------------------------------ el clavo (la punta en y = 0) y la sombra plana de un enemigo
def clavo():
    m = empieza('Clavo'); m.material('Runa', (1, .35, .9), emis=(1, .3, .85), fuerza=1.1); A, B, C, R, H, V_ = c_('#a8703c', '#7a4a24', '#4a2a14', '#c8303a', '#f3e6c8', '#3f9a56'); m.pieza('Clavo', (0, 0, 0))
    m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((.0, .004), (.20, .036), (.46, .056), (.80, .064), (.84, .050))], lambda u, k, c, n: mz(H, A, min(1, max(0, (c[1] - .16)/.06))), jit=.07)
    for y in (.50, .66): m.loft([ovalo(V(0, y + d, 0), X, Z, r, r, n=8, p=2, fase=.5) for d, r in ((-.03, .060), (-.02, .074), (.02, .076), (.03, .062))], R if y < .6 else V_)
    m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=10, p=2, fase=.5) for y, r in ((.80, .07), (.84, .135), (.92, .150), (.98, .115), (1.0, .06))], [B, A]); m.gema(V(0, .985, 0), Y, .062, .05, A, 'Runa', n=6)
    for i in range(3): a = TAU*i/3; m.mechon(V(math.cos(a)*.07, .60, math.sin(a)*.07), V(math.cos(a)*.7, -.75, math.sin(a)*.7), .30, .060, .012, (R, H, V_)[i], (H, R, H)[i], arriba=V(math.cos(a), .4, math.sin(a)))
    return m
def sombra():
    from shapely.geometry import Point, LineString
    from shapely.ops import unary_union
    from shapely import affinity, constrained_delaunay_triangles
    m = empieza('Sombra'); m.material('Fondo', (.05, 0, .09)); m.material('Borde', (1, .25, .85)); m.pieza('Sombra', (0, 0, 0)); el = lambda x, z, a, b: affinity.scale(Point(x, z).buffer(1, 16), a, b, origin=(x, z))
    F = unary_union([el(0, .30, .25, .30), el(0, .69, .185, .175), el(.185, .885, .125, .125), el(-.185, .885, .125, .125), el(.12, .03, .075, .06), el(-.12, .03, .075, .06), LineString([(.18, .12), (.34, .16), (.44, .30), (.40, .46), (.47, .56)]).buffer(.028, 6), LineString([(-.20, .44), (-.36, .52), (-.40, .64)]).buffer(.05, 6), LineString([(.20, .44), (.34, .60)]).buffer(.05, 6)])
    for P, y, mt in ((F.buffer(.038, 8), 0.0, 'Borde'), (F, .006, 'Fondo')):
        for t in constrained_delaunay_triangles(P).geoms:
            q = [V(x, y, z) for x, z in list(t.exterior.coords)[:3]]; n = np.cross(q[1] - q[0], q[2] - q[0]); q = q if n[1] > 0 else q[::-1]; m.cara(q, Y, V(1, 1, 1), mt)
    return m
COSAS = dict(cuervo=cuervo, lechuza=lechuza, ratoncito=ratoncito, clavo=clavo, sombra=sombra)
if __name__ == '__main__':
    M = {n: f() for n, f in COSAS.items()}
    for n, m in M.items(): print(n, m.escribir(os.path.join(SAL, n + '.glb')))
    if len(sys.argv) > 1:
        import cv2, vista_rapida as VR
        from choques import Choques
        def foto(m, clip, t, g, el, dist, cy, al):
            ch = Choques.__new__(Choques); ch.m = m; NN = list(m.orden); ch.caras = {n: m.piezas[n]['caras'] for n in NN}; ch.B, ch.Q, ch.te = {}, {}, {}; ch.pv = {n: np.asarray(m.piezas[n]['pivote'], float) for n in NN}; ch.pa = {n: m.piezas[n]['padre'] for n in NN}; ch.vis = [n for n in NN if ch.caras[n]]; D = VR.triangulos(ch)
            po = next(c for c in m.clips if c[0] == clip)[2](t) if clip else {}; im = VR.pinta(ch, D, *ch.mundo(po), g, el, tam=420, dist=dist, centro=cy, alto=al); cv2.putText(im, f'{m.nombre} {clip} {t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); return im
        L = [foto(M['cuervo'], q, t, g, e, 3.2, .26, .95) for q, t, g, e in (('Posa_loop', 0, 30, 10), ('Posa_loop', .7, 160, 25), ('Pica', .17, 60, 10), ('Vuela_loop', .1, 35, 22), ('Vuela_loop', .3, 90, 10))]
        L += [foto(M['lechuza'], 'Abre', t, g, e, 14, .1, 5.2) for t, g, e in ((.05, 0, 4), (.36, 0, 4), (.9, 0, 4), (.9, 38, 8), (1.30, 18, 4))]
        L += [foto(M['ratoncito'], q, t, g, e, 3.2, .28, .85) for q, t, g, e in (('Tiembla_loop', .03, 20, 10), ('Mira', .4, 20, 12), ('Mira', .9, 70, 12), ('Bola_loop', .05, 10, 10), ('Tiembla_loop', .03, 160, 14))]
        L += [foto(M['clavo'], None, 0, 20, 10, 5, .5, 1.5), foto(M['clavo'], None, 0, 20, 50, 5, .5, 1.5), foto(M['sombra'], None, 0, 0, 80, 5, .0, 1.9), foto(M['sombra'], None, 0, 90, 40, 5, .0, 1.9), foto(M['lechuza'], 'Abre', .58, 0, 0, 14, .8, 2.4)]
        cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 5]) for i in range(0, len(L), 5)]), [1, 88])
