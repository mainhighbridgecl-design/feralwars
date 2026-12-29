"""Los cuatro animales del Chamán, uno por elemento: el zorro de fuego, el yak de tierra, la ballena de agua y el águila del trueno. En el juego van hechos de luz
(juego3d/materiales/espiritu.gdshader): lo que importa es la silueta y cómo se mueven.

    python3 herramientas/chaman_animales.py [foto.jpg]        escribe arte3d/vivos/espiritus/<animal>.glb

Miran hacia +Z y se apoyan en y = 0 (el águila y la ballena, con el centro del cuerpo en el origen). Medidas en bloques.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'espiritus')
def c_(*h): return [rgb(q) for q in h]
def sec(z, y, a, b, b2=None, n=12, p=2.3, x=0): return ovalo(V(x, y, z), X, Y, a, b, b2, n=n, p=p, fase=.5)
def seno(t, T, f=0.0): return math.sin(TAU*(t/T + f))
def luz(a, b): return lambda u, k, c, n: mz(a, b, min(1, max(0, .5 + .62*n[1] + .18*n[2])))
def empieza(n): m = Modelo(n, 5); m.material('Pelo', (.62, .62, .62)); m.material('Ojo', (0, 0, 0), emis=(1, 1, 1), fuerza=1.0); return m
def pata(m, n, sg, x, y0, y1, z, r, c, padre, dz=0.0, garra=None):
    """Dos huesos y el pie: arriba n + '0', abajo n + '1'."""
    m.pieza(n + '0', V(x, y0, z), padre); m.hueso(V(x, y0 + r*.5, z), V(x, y1, z + dz), [(0, r*1.35, r*1.5, r*1.5), (.5, r*1.1, r*1.25, r*1.2), (1, r*.80, r*.85, r*.85)], c, n=8)
    m.pieza(n + '1', V(x, y1, z + dz), n + '0'); m.hueso(V(x, y1 + r*.2, z + dz), V(x, .05, z + dz*.2), [(0, r*.82, r*.88, r*.88), (.55, r*.58, r*.62, r*.62), (.86, r*.72, r*.80, r*.70), (1, r*.85, r*1.15, r*.75)], c, n=8)
    if garra is not None: m.loft([sec(z + dz*.2 - r*.6, .06, r*.8, .06, n=8), sec(z + dz*.2 + r*.4, .07, r*.95, .07, n=8), sec(z + dz*.2 + r*1.35, .05, r*.62, .05, n=8)], garra)
def galope(t, T, amp, base, orden):
    """orden: (pata, cuándo le toca, hacia dónde dobla la de abajo). Mientras va por el aire, recoge."""
    d = {}
    for n, f, sg in orden:
        a = TAU*(t/T + f); s, c = math.sin(a), math.cos(a); d[n + '0'] = dict(r=giro(x=-amp*s + base)); d[n + '1'] = dict(r=giro(x=sg*(12 + 46*max(0, c))))
    return d

# ------------------------------------------------------------------------------ el yak: una montaña con cuernos
def yak():
    m = empieza('Yak'); A, B, C, D, K0, K1 = c_('#d8a25c', '#9a6432', '#5e3a1e', '#38220f', '#fff0c8', '#c9a878'); co = luz(C, A)
    m.pieza('Yak', (0, 0, 0)); m.pieza('Cuerpo', V(0, 1.02, 0), 'Yak')
    m.loft([sec(-1.16, 1.02, .10, .14), sec(-1.06, 1.03, .34, .40), sec(-.70, 1.04, .50, .52), sec(-.20, 1.06, .56, .58), sec(.28, 1.16, .60, .68), sec(.66, 1.18, .56, .64), sec(.96, 1.08, .36, .46), sec(1.12, 1.02, .20, .26)], co)
    for f, (y, r, L, dz) in enumerate(((1.30, .50, .52, -.10), (1.02, .58, .60, -.06), (.72, .56, .58, -.04))):                   # la falda de pelo, en tres vueltas
        for i in range(9):
            z = -1.0 + .25*i + (f % 2)*.10
            for sg in (1, -1):
                k = 1 - .35*abs((z + .02)/1.15)**2.2; p = V(sg*r*k, y + .10*(z > 0), z); m.mechon(p, V(sg*(.34 - .10*f), -1, dz - .16), L*(1 + .06*math.sin(5*i + f)), .19, .055, mz(B, A, .25 + .2*(f == 0)), C if f < 2 else D, arriba=V(sg, .3, 0), dobla=V(-sg*.10, 0, -.10), perfil=((0, .7), (.35, 1), (.75, .7), (1, .05)))
    for i in range(8): z = -.62 + .19*i; m.mechon(V(0, 1.60 + .20*math.exp(-((z - .42)/.42)**2), z), V(.10*(-1)**i, .55, -1), .46, .20, .06, A, B, arriba=Y, dobla=V(0, -.30, 0))                  # el lomo
    for i in range(5): a = math.radians(-60 + 30*i); m.mechon(V(math.sin(a)*.30, .74, .98), V(math.sin(a)*.25, -1, .10), .48, .17, .05, B, D, arriba=Z, perfil=((0, .7), (.35, 1), (.75, .7), (1, .05)))   # el pecho
    m.pieza('Cabeza', V(0, 1.16, .98), 'Cuerpo')
    m.loft([sec(.92, 1.16, .28, .30), sec(1.14, 1.12, .33, .34), sec(1.38, 1.02, .28, .29), sec(1.62, .88, .19, .19), sec(1.80, .80, .20, .16), sec(1.90, .78, .12, .09)], co)
    for sg in (1, -1):
        P = [V(sg*x, y, z) for x, y, z in ((.20, 1.34, 1.16), (.42, 1.36, 1.14), (.68, 1.38, 1.18), (.88, 1.52, 1.26), (.94, 1.76, 1.34), (.84, 1.98, 1.38))]; m.tubo(P, [.115, .112, .098, .078, .050, .004], [K1, K0], n=8)
        m.mechon(V(sg*.30, 1.24, 1.06), V(sg*1, -.35, -.25), .34, .11, .04, B, D, arriba=Y); m.gema(V(sg*.262, 1.12, 1.34), V(sg*.9, .1, .55), .050, .030, K0, 'Ojo', n=8); m.gema(V(sg*.075, .82, 1.90), Z, .034, .02, D, 'Pelo', n=6)
    for i in range(7): a = math.radians(-54 + 18*i); m.mechon(V(math.sin(a)*.22, 1.42, 1.16 + .06*math.cos(a)), V(math.sin(a)*.55, -.35, 1), .40, .13, .045, A, B, arriba=Y, dobla=V(0, -.62, 0))         # el flequillo
    for i in range(3): m.mechon(V(.07*(i - 1), .72, 1.70), V(.15*(i - 1), -1, .05), .30, .08, .03, B, D, arriba=Z)
    m.pieza('Cola', V(0, 1.24, -1.08), 'Cuerpo'); m.tubo([V(0, 1.24, -1.04), V(0, 1.30, -1.34), V(0, 1.14, -1.58)], [.07, .06, .05], [A, B], n=6)
    for i in range(7): a = TAU*i/7; m.mechon(V(.05*math.cos(a), 1.14 + .05*math.sin(a), -1.52), V(.42*math.cos(a), -.5 + .35*math.sin(a), -1), .62, .13, .05, A, C, arriba=Y, dobla=V(0, -.25, 0))
    for n, x, z in (('DD', .30, .62), ('DI', -.30, .62), ('TD', .30, -.70), ('TI', -.30, -.70)): pata(m, n, 1, x, .80, .42, z, .145, co, 'Cuerpo', 0, D)
    T = .56
    def corre(t):
        d = galope(t, T, 40, 0, (('DD', 0, 1), ('DI', .12, 1), ('TD', .50, 1), ('TI', .62, 1))); s = seno(t, T, .10); d['Cuerpo'] = dict(t=V(0, .10*abs(seno(t, T*2, .1)) - .02, 0), r=giro(x=7*s)); d['Cabeza'] = dict(r=giro(x=16 - 9*seno(t, T, .28))); d['Cola'] = dict(r=giro(x=28*seno(t, T, .3) - 18, y=10*seno(t, T))); return d
    m.clip('Corre_loop', T, corre); return m

# ------------------------------------------------------------------------------ el zorro: una llama con patas
def zorro():
    m = empieza('Zorro'); A, B, C, D, W = c_('#ffb347', '#ff7a1e', '#d8400e', '#6a1a0a', '#fff3cf'); co = lambda u, k, c, n: mz(mz(C, A, min(1, max(0, .5 + .6*n[1]))), W, max(0, -n[1] - .30)*1.2)
    m.pieza('Zorro', (0, 0, 0)); m.pieza('Pecho', V(0, .64, .16), 'Zorro'); m.loft([sec(-.12, .64, .155, .165), sec(.12, .65, .175, .19), sec(.36, .66, .165, .20), sec(.54, .70, .11, .15), sec(.62, .74, .07, .09)], co)
    m.pieza('Grupa', V(0, .64, -.02), 'Pecho'); m.loft([sec(.06, .64, .150, .16), sec(-.18, .64, .135, .145), sec(-.42, .65, .150, .165), sec(-.60, .67, .10, .12), sec(-.68, .68, .04, .05)], co)
    m.pieza('Cabeza', V(0, .82, .56), 'Pecho'); m.loft([sec(.44, .80, .10, .11), sec(.56, .88, .165, .15), sec(.70, .89, .175, .14), sec(.84, .86, .105, .085), sec(1.00, .83, .055, .045), sec(1.10, .82, .032, .028)], co, jit=.03); m.gema(V(0, .835, 1.115), Z, .030, .022, D, 'Pelo', n=6)
    for sg in (1, -1):
        m.loft([np.array([V(sg*.04, .98, .60), V(sg*.17, .95, .58), V(sg*.12, .97, .66)]), np.array([V(sg*.10, 1.16, .585), V(sg*.185, 1.13, .575), V(sg*.155, 1.14, .625)]), np.array([V(sg*.165, 1.33, .575)]*3)], [B, D]); m.gema(V(sg*.108, .895, .815), V(sg*.75, .15, .65), .036, .020, W, 'Ojo', n=8, aplana=.7)
        for i in range(4): m.mechon(V(sg*.15, .86 - .05*i, .62 - .03*i), V(sg*(.75 - .1*i), -.30 - .15*i, -.80), .24, .075, .025, A, W, arriba=Y)          # las mejillas
    for i in range(6): m.mechon(V(.03*(-1)**i, .80 + .02*i*(i < 3), .46 - .13*i), V(.08*(-1)**i, .50, -1), .24 - .012*i, .085, .03, A, C, arriba=Y, dobla=V(0, .10, 0))                                                      # el lomo, que arde
    for i in range(5): a = math.radians(-60 + 30*i); m.mechon(V(math.sin(a)*.10, .56, .46), V(math.sin(a)*.5, -.9, .25), .22, .08, .025, W, A, arriba=Z)
    L = [('Cola0', V(0, .70, -.62), 'Grupa'), ('Cola1', V(0, .74, -.92), 'Cola0'), ('Cola2', V(0, .78, -1.24), 'Cola1')]; q = [(-.60, .70, .05), (-.78, .72, .11), (-.96, .75, .165), (-1.16, .78, .20), (-1.38, .80, .185), (-1.60, .82, .11), (-1.78, .83, .01)]
    for i, (n, p, pa) in enumerate(L):
        m.pieza(n, p, pa); S = q[i*2:i*2 + 3]; m.loft([sec(z, y, r, r*.95, n=9) for z, y, r in S], [mz(B, A, .3*i), mz(B, W, .15 + .38*i)])
        for k in range(8): a = TAU*(k/8 + .06*i); z, y, r = S[1]; m.mechon(V(math.cos(a)*r*.85, y + math.sin(a)*r*.8, z + .06), V(math.cos(a)*.42, math.sin(a)*.42 + .12, -1), .36 + .05*i, .10, .03, mz(B, A, .5), W if i == 2 else A, arriba=V(math.cos(a), math.sin(a), 0), dobla=V(0, .12, 0))
    for n, x, z, pa in (('DD', .105, .38, 'Pecho'), ('DI', -.105, .38, 'Pecho'), ('TD', .115, -.46, 'Grupa'), ('TI', -.115, -.46, 'Grupa')): pata(m, n, 1, x, .56, .30, z, .062, [B, D], pa, 0, D)
    T = .42
    def corre(t):
        s = seno(t, T); d = galope(t, T, 52, 0, (('DD', .02, 1), ('DI', .10, 1), ('TD', .50, 1), ('TI', .58, 1))); d['Pecho'] = dict(t=V(0, .09*max(0, seno(t, T, .15)), 0), r=giro(x=-9*s)); d['Grupa'] = dict(r=giro(x=22*s)); d['Cabeza'] = dict(r=giro(x=-6*s))
        for i in range(3): d[f'Cola{i}'] = dict(r=giro(x=13*seno(t, T, -.16*(i + 1)) - 4, y=9*seno(t, T*1, .25 - .14*i)))
        return d
    m.clip('Corre_loop', T, corre); return m

# ------------------------------------------------------------------------------ la ballena
def ballena():
    m = empieza('Ballena'); A, B, C, D, W = c_('#7fd4ff', '#2f8fe0', '#175bb0', '#0b2f6e', '#eafcff')
    def co(u, k, c, n): b = max(0, -n[1] - .12); return mz(mz(C, A, min(1, max(0, .45 + .55*n[1]))), W, min(1, b*1.5))
    m.pieza('Ballena', (0, 0, 0)); m.pieza('Cuerpo', V(0, 0, .30), 'Ballena')
    m.loft([sec(2.02, -.10, .10, .05, .08), sec(1.92, -.10, .34, .15, .24), sec(1.62, -.06, .56, .30, .44), sec(1.18, 0, .70, .46, .62), sec(.62, .03, .78, .58, .68), sec(.05, .04, .74, .58, .62), sec(-.45, .04, .62, .50, .50)], co)
    for i in range(7):                                                                                                                     # los pliegues de la garganta
        x = -.45 + .15*i; m.tubo([V(x*.80, -.44 + .12*abs(x)**1.5, 1.58), V(x*.95, -.60 + .20*abs(x)**1.5, 1.20), V(x, -.70 + .24*abs(x)**1.5, .60), V(x*.9, -.62 + .20*abs(x)**1.5, .05)], [.006, .030, .034, .006], C, n=5)
    for sg in (1, -1):
        m.gema(V(sg*.655, .03, 1.30), V(sg, .05, .15), .075, .045, W, 'Ojo', n=10); m.tubo([V(sg*.12, -.06, 2.00), V(sg*.46, -.08, 1.74), V(sg*.66, -.14, 1.36), V(sg*.70, -.06, 1.12)], [.012, .030, .030, .006], D, n=5)
        m.pieza('Aleta' + ('D' if sg > 0 else 'I'), V(sg*.66, -.24, .78), 'Cuerpo'); m.mechon(V(sg*.58, -.24, .78), V(sg*1, -.32, -.42), 1.72, .30, .065, B, A, arriba=V(0, 1, .2), dobla=V(0, -.10, -.34), perfil=((0, .55), (.18, .95), (.45, 1), (.75, .74), (.93, .40), (1, .08)))
        for i in range(4): m.gema(V(sg*(.90 + .30*i), -.34 - .11*i, .84 - .20*i - .03*i*i), V(sg, 0, 0), .035, .03, W, 'Pelo', n=5)
    for i in range(6): m.gema(V((-1)**i*.10 - .02, .20 + .04*i, 1.80 - .13*i), Y, .042, .030, W, 'Pelo', n=6)
    m.pieza('Medio', V(0, .04, -.40), 'Cuerpo'); m.loft([sec(-.30, .04, .66, .53, .54), sec(-.80, .06, .50, .43, .40), sec(-1.28, .08, .34, .32, .28)], co); m.mechon(V(0, .44, -.72), V(0, .55, -1), .52, .26, .05, C, A, arriba=X, perfil=((0, .8), (.3, 1), (.7, .55), (1, .05)))
    m.pieza('Atras', V(0, .08, -1.24), 'Medio'); m.loft([sec(-1.16, .08, .37, .34, .30), sec(-1.60, .10, .21, .24, .20), sec(-2.02, .12, .10, .16, .12), sec(-2.20, .12, .06, .10, .08)], co)
    m.pieza('Cola', V(0, .12, -2.12), 'Atras')
    for sg in (1, -1): m.mechon(V(sg*.02, .12, -2.08), V(sg*1, 0, -.62), 1.22, .34, .05, B, A, arriba=Y, dobla=V(-sg*.06, .02, -.22), perfil=((0, .35), (.22, .90), (.50, 1), (.78, .62), (.94, .28), (1, .04)))
    m.mechon(V(0, .12, -2.04), -Z, .30, .16, .05, B, C, arriba=Y)
    T = 1.5
    def nada(t):
        d = {'Medio': dict(r=giro(x=10*seno(t, T, -.10))), 'Atras': dict(r=giro(x=17*seno(t, T, -.22))), 'Cola': dict(r=giro(x=26*seno(t, T, -.36))), 'Cuerpo': dict(r=giro(x=-4*seno(t, T)))}
        for l, sg in (('D', 1), ('I', -1)): d['Aleta' + l] = dict(r=giro(z=sg*(16*seno(t, T, .05) + 6), y=sg*8*seno(t, T, -.1)))
        return d
    m.clip('Nada_loop', T, nada)
    J = 1.5                                                                                                                                # el salto: sale derecha, se arquea arriba y cae de cabeza
    def salta(t):
        u = t/J; q = math.sin(math.pi*u); g = curva([(0, 18), (.30, 6), (.55, -10), (.80, -20), (1, -26)], u); d = {'Medio': dict(r=giro(x=g*.7)), 'Atras': dict(r=giro(x=g)), 'Cola': dict(r=giro(x=g*1.1 + 16*math.sin(TAU*u*1.5))), 'Cuerpo': dict(r=giro(x=-g*.35))}
        for l, sg in (('D', 1), ('I', -1)): d['Aleta' + l] = dict(r=giro(z=sg*(34*q - 14), y=sg*(-20 + 34*q)))
        return d
    m.clip('Salta', J, salta); return m

# ------------------------------------------------------------------------------ el águila del trueno
def aguila():
    m = empieza('Aguila'); A, B, C, D, W = c_('#ffe45c', '#f2a81c', '#8a5a10', '#3a2608', '#fffbe0'); co = luz(C, A)
    m.pieza('Aguila', (0, 0, 0)); m.pieza('Cuerpo', V(0, 0, 0), 'Aguila'); m.loft([sec(-.78, .03, .05, .05), sec(-.60, .02, .15, .13), sec(-.20, 0, .235, .21), sec(.20, 0, .26, .24), sec(.48, .03, .20, .19), sec(.66, .07, .13, .13)], co)
    for f in range(3):
        for i in range(5): a = math.radians(200 + 35*i); m.mechon(V(math.cos(a)*.20, math.sin(a)*.18, .40 - .28*f), V(math.cos(a)*.22, math.sin(a)*.18, -1), .30, .11, .03, B, W if f == 0 else A, arriba=V(math.cos(a), math.sin(a), 0))
    m.pieza('Cabeza', V(0, .08, .60), 'Cuerpo'); m.loft([sec(.54, .07, .12, .12), sec(.68, .12, .155, .15), sec(.84, .13, .145, .13), sec(.96, .11, .08, .08)], lambda u, k, c, n: mz(W, A, .25*(1 - n[1])), jit=.02)
    m.tubo([V(0, .13, .92), V(0, .13, 1.06), V(0, .08, 1.16), V(0, -.03, 1.20)], [.075, .062, .040, .004], [B, C], n=8)
    for sg in (1, -1): m.gema(V(sg*.125, .155, .865), V(sg*.85, .1, .5), .036, .02, W, 'Ojo', n=8, aplana=.7); m.mechon(V(sg*.05, .22, .92), V(sg*.55, .16, -1), .24, .05, .02, B, C, arriba=Y)
    for i in range(6): a = math.radians(30 + 24*i); m.mechon(V(math.cos(a)*.10, .16 + math.sin(a)*.08, .66), V(math.cos(a)*.35, math.sin(a)*.45, -1), .28, .085, .025, W, A, arriba=V(math.cos(a), math.sin(a), 0))
    m.pieza('Cola', V(0, .02, -.66), 'Cuerpo')
    for i in range(7): a = math.radians(-36 + 12*i); m.mechon(V(math.sin(a)*.08, .02, -.62), V(math.sin(a), 0, -math.cos(a)), .86 - .03*abs(i - 3), .115, .018, A, B if i % 2 else W, arriba=Y, perfil=((0, .35), (.35, .85), (.72, 1), (.92, .75), (1, .15)))
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Ala0' + l, V(sg*.18, .10, .22), 'Cuerpo'); m.hueso(V(sg*.12, .10, .24), V(sg*.98, .14, .34), [(0, .09, .12, .10), (.5, .06, .09, .08), (1, .055, .07, .07)], co, lado=Z, n=8)
        for i in range(7): x = .22 + .125*i; m.mechon(V(sg*x, .10 + .005*i, .22), V(sg*(.05 + .02*i), -.03, -1), .72 + .03*i, .105, .018, A, B, arriba=Y, perfil=((0, .45), (.4, .95), (.75, 1), (.94, .65), (1, .15)))
        for i in range(8): x = .18 + .11*i; m.mechon(V(sg*x, .15, .28), V(sg*.05, .02, -1), .36, .095, .022, W, A, arriba=Y)
        m.pieza('Ala1' + l, V(sg*.98, .14, .34), 'Ala0' + l); m.hueso(V(sg*.94, .14, .34), V(sg*1.50, .14, .30), [(0, .055, .07, .07), (1, .03, .035, .035)], co, lado=Z, n=7)
        for i in range(8): a = math.radians(4 + 11.5*i); L = 1.02 + .10*i - .012*i*i; m.mechon(V(sg*(1.02 + .065*i), .14, .30), V(sg*math.sin(a), 0, -math.cos(a)), L, .090, .016, A, mz(B, C, .1*i), arriba=Y, dobla=V(0, .06, 0), perfil=((0, .45), (.4, .95), (.72, .92), (.93, .50), (1, .08)))
        for i in range(6): m.mechon(V(sg*(1.0 + .08*i), .18, .33), V(sg*(.12 + .12*i), .02, -1), .36, .085, .02, W, A, arriba=Y)
        m.pieza('Garra' + l, V(sg*.10, -.16, -.10), 'Cuerpo'); m.tubo([V(sg*.10, -.12, -.10), V(sg*.12, -.34, -.02)], [.065, .035], [A, B], n=6)
        for i in range(4): a = math.radians((-40, 0, 40, 180)[i]); d_ = V(math.sin(a), 0, math.cos(a)); q = V(sg*.12, -.34, -.02); m.tubo([q, q + d_*.10 - Y*.03, q + d_*.17 - Y*.10], [.026, .022, .002], [B, D], n=5)
    T = .80
    def vuela(t):
        s, s2 = seno(t, T), seno(t, T, -.14); d = {'Cuerpo': dict(t=V(0, -.10*s, 0), r=giro(x=-4)), 'Cola': dict(r=giro(x=8*s2)), 'Cabeza': dict(r=giro(x=5))}
        for l, sg in (('D', 1), ('I', -1)): d['Ala0' + l] = dict(r=giro(z=sg*(8 + 34*s))); d['Ala1' + l] = dict(r=giro(z=sg*(-6 + 30*s2), y=sg*8*max(0, -s)))
        return d
    m.clip('Vuela_loop', T, vuela)
    def picada(t):
        s = seno(t, .30); d = {'Cola': dict(s=V(.55, 1, 1.05)), 'GarraD': dict(r=giro(x=70)), 'GarraI': dict(r=giro(x=70)), 'Cabeza': dict(r=giro(x=-6))}
        for l, sg in (('D', 1), ('I', -1)): d['Ala0' + l] = dict(r=giro(z=sg*(16 + 2*s)) @ giro(y=sg*42)); d['Ala1' + l] = dict(r=giro(y=sg*34, z=sg*(-10 + 3*s)))
        return d
    m.clip('Picada_loop', .30, picada)
    def frena(t):
        u = suave(min(1, t/.16)); a = picada(0); s = seno(t, .55); d = {'Cuerpo': dict(r=giro(x=-52*u)), 'Cola': dict(r=giro(x=26*u), s=V(.55 + .65*u, 1, 1.05)), 'GarraD': dict(r=giro(x=70 - 105*u)), 'GarraI': dict(r=giro(x=70 - 105*u)), 'Cabeza': dict(r=giro(x=40*u))}
        for l, sg in (('D', 1), ('I', -1)): d['Ala0' + l] = dict(r=giro(z=sg*(16 + (26 + 14*s)*u)) @ giro(y=sg*42*(1 - u) - sg*6*u)); d['Ala1' + l] = dict(r=giro(y=sg*34*(1 - u), z=sg*(-10*(1 - u) + 20*u + 10*s*u)))
        return d
    m.clip('Frena', .90, frena); return m

ANIMALES = dict(zorro=zorro, yak=yak, ballena=ballena, aguila=aguila)
if __name__ == '__main__':
    M = {n: f() for n, f in ANIMALES.items()}
    for n, m in M.items(): print(n, m.escribir(os.path.join(SAL, n + '.glb')))
    if len(sys.argv) > 1:
        import cv2, vista_rapida as VR
        from choques import Choques
        def foto(m, clip, t, g, el, dist, cy, al):
            ch = Choques.__new__(Choques); ch.m = m; NN = list(m.orden); ch.caras = {n: m.piezas[n]['caras'] for n in NN}; ch.B, ch.Q, ch.te = {}, {}, {}; ch.pv = {n: np.asarray(m.piezas[n]['pivote'], float) for n in NN}; ch.pa = {n: m.piezas[n]['padre'] for n in NN}; ch.vis = NN; D = VR.triangulos(ch)
            po = next(c for c in m.clips if c[0] == clip)[2](t) if clip else {}; im = VR.pinta(ch, D, *ch.mundo(po), g, el, tam=420, dist=dist, centro=cy, alto=al); cv2.putText(im, f'{m.nombre} {clip} {t:.2f}', (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); return im
        L = [foto(M['yak'], 'Corre_loop', t, g, 14, 8, 1.0, 3.0) for t, g in ((.05, 90), (.19, 90), (.33, 60), (.47, 25), (.1, 150))] + [foto(M['zorro'], 'Corre_loop', t, g, 14, 8, .7, 2.6) for t, g in ((.02, 90), (.12, 90), (.24, 70), (.32, 30), (.1, 150))]
        L += [foto(M['ballena'], q, t, g, e, 12, 0, 5.2) for q, t, g, e in (('Nada_loop', .2, 90, 8), ('Nada_loop', .9, 60, 20), ('Salta', .3, 90, 5), ('Salta', .9, 70, 8), ('Salta', 1.3, 30, 10))] + [foto(M['aguila'], q, t, g, e, 11, 0, 4.6) for q, t, g, e in (('Vuela_loop', .1, 20, 30), ('Vuela_loop', .5, 60, 20), ('Picada_loop', .1, 30, 40), ('Picada_loop', .1, 90, 10), ('Frena', .3, 30, 10))]
        cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 5]) for i in range(0, len(L), 5)]), [1, 88])
