"""Efectos de los ataques nuevos del Cocodrilo tirano (los usa tirano_ataques.py). Todas son piezas Fx: nacen escondidas (escala 0.002).

FxGrieta          el suelo que se parte: rayos quebrados y losas levantadas
FxRoca0-5         terrones que saltan
FxColmilloA/B     quijada de luz: colmillos que se cierran sobre lo que muerde (A arriba, B abajo)
FxLuz6-9          más luciérnagas       FxCola0-9    la estela de cada una (apunta a -z)       FxFlor0-2   estallido de luz lima
FxPompa           burbuja gigante (velo transparente)       FxPompaB    sus brillos y aros       FxGota0-7   lo que queda al reventar
FxOla             la ola de barro que avanza hacia +z, con cresta de corona
FxSapito0-6       sapos de barro que llueven       FxMira0-6    la marca chica de cada uno
FxSombra          sombra redonda de lo que va a caer       FxHaz       haz de luz de oro (velo transparente)       FxChispa0-7 esquirlas de oro
FxEco0-2          anillos del rugido (miran a +z)
"""
import math
import numpy as np
from prismas import *
from raton_ladron import bola, aro
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
BLANCO, Q0, Q1, Q2, Q3, Q4 = (rgb(c) for c in ('#fffdf4', '#a98a5c', '#7d6040', '#573f2a', '#38281b', '#1d140d'))
H0, H2, NEGRO, U1, W0 = (rgb(c) for c in ('#fffbe8', '#c8a870', '#120c0f', '#3a2c2a', '#fffdf3'))
VELOS = {'FxPompa': .34, 'FxHaz': .42}          # piezas transparentes y cuánto tapan (el dibujante del video las mezcla aparte)
FX2 = dict(Roca=6, Cola=10, Flor=3, Gota=8, Sapito=7, Mira=7, Chispa=8, Eco=3)

def materiales(m):
    m.material('Pompa', (.30, .34, .24), emis=(.52, .80, .46), fuerza=.55, rug=.1, alfa=.34)
    m.material('Haz', (.05, .04, .01), emis=(1.0, .80, .28), fuerza=1.0, rug=.7, alfa=.42)

def quebrada(az, L, n=5, k=.16):
    """Línea en zigzag desde el centro, en el piso."""
    P = [V(0, 0, 0)]; a = 0.0
    for i in range(1, n + 1): a = (-1)**i*k*az.uniform(.6, 1.2); P.append(V(math.sin(a*(1 - .3*i/n)), 0, math.cos(a))*L*i/n)
    return P

def efectos(m, o=V(0, .8, 0)):
    materiales(m); az = m.az; chico = lambda n: m.pieza(n, o, 'Coco', escala=.002)
    # ---- el suelo que se parte
    chico('FxGrieta')
    for j in range(9):
        L = (1.0, .72, .86)[j % 3]; g = ry(TAU*j/9 + .18*math.sin(j*2.7)); P = [g @ p for p in quebrada(az, L)]
        for col, w0, y, mat in ((Q3, .085, .006, 'Barro'), (Q4, .050, .011, 'Barro')):
            for i in range(len(P) - 1):
                a, b = P[i], P[i + 1]; d = uni(b - a); l = np.cross(Y, d); wa, wb = w0*(1 - i/5)*L, w0*(1 - (i + 1)/5)*L; q = np.array([a - l*wa, a + l*wa, b + l*wb, b - l*wb]) + o + Y*y
                for t in ((0, 1, 2), (0, 2, 3)): z = q[list(t)]; nn = np.cross(z[1] - z[0], z[2] - z[0]); m.cara(z if nn[1] > 0 else z[::-1], Y, col, mat)
    for j in range(11):          # losas levantadas alrededor del golpe
        a = TAU*j/11 + .2*math.sin(j*1.9); d = V(math.sin(a), 0, math.cos(a)); r = .34 + .16*(j % 3); k = .8 + .25*(j % 2); up = uni(Y - d*(.75 + .3*(j % 2))); e1 = np.cross(Y, d); m.caja(o + d*r + Y*.045, e1, uni(np.cross(up, e1)), up, (.105*k, .080*k, .028), Q1 if j % 2 else Q0, 'Barro', b=.35)
    for i in range(FX2['Roca']):
        chico(f'FxRoca{i}'); k = .75 + .22*(i % 4); m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k*.85, n=6, p=2, fase=.5*i) for y, r in ((-.085, .035), (-.045, .090), (.02, .100), (.075, .045))], lambda u, kk, c, n: mz(Q2, Q0, .25 + .7*max(0, n[1])), 'Barro', jit=.10)
    # ---- colmillos de luz
    for nm, s in (('FxColmilloA', -1), ('FxColmilloB', 1)):
        chico(nm); P = [o + V(math.sin(a)*.46, 0, (math.cos(a) - .55)*.62) for a in np.linspace(-1.75, 1.75, 15)]
        m.tubo(P, [.008 + .018*math.sin(math.pi*i/14) for i in range(15)], BLANCO, 'FxTajo', n=5, jit=0)
        for i in range(9):
            a = -1.5 + 3.0*i/8; c = o + V(math.sin(a)*.46, 0, (math.cos(a) - .55)*.62); L = (.21 if i % 2 else .34)*(.62 + .38*math.cos(a*.9)); r = .058*(.7 + .3*math.cos(a))
            for mat, kr, kl in (('FxTajo', 1.0, 1.0), ('Brillo', .56, .86)): m.loft([ovalo(c + Y*s*L*kl*v + V(math.sin(a), 0, math.cos(a))*(.012 if mat == 'Brillo' else 0), X, Z, r*kr*w, r*kr*w, n=5, p=2) for v, w in ((-.06, .8), (.15, 1.0), (.55, .62), (1.0, .03))], BLANCO, mat, jit=0, jit_p=0)
    # ---- luciérnagas
    for i in range(6, 10):
        chico(f'FxLuz{i}'); bola(m, o, (.030, .036, .030), BLANCO, 'Luz', n=7, filas=(-.9, -.3, .4, .9), jit=0); m.gema(o + Y*.036, Y, .018, .015, U1, 'Pelo', n=6)
        for s in (1, -1): m.mechon(o + Y*.026, uni(V(s, .5, -.2)), .060, .018, .003, W0, W0, arriba=Z, perfil=((0, .5), (.6, 1), (1, .2)), jit=0)
    for i in range(FX2['Cola']):
        chico(f'FxCola{i}'); m.loft([ovalo(o - Z*z, X, Y, r, r, n=6, p=2) for z, r in ((-.02, .010), (.03, .034), (.16, .026), (.40, .012), (.70, .001))], BLANCO, 'Luz', jit=0, jit_p=0); m.loft([ovalo(o - Z*z, X, Y, r, r, n=5, p=2) for z, r in ((-.045, .004), (.0, .020), (.10, .018), (.24, .001))], BLANCO, 'Brillo', jit=0, jit_p=0)
    for i in range(FX2['Flor']):
        chico(f'FxFlor{i}'); bola(m, o, .085, BLANCO, 'Brillo', n=9, jit=0); D = [V(math.cos(p)*math.cos(q), math.sin(p), math.cos(p)*math.sin(q)) for p, k in ((-.95, 4), (-.32, 7), (.32, 7), (.95, 4)) for q in (TAU*(j + .5*(k % 2) + .2*i)/k for j in range(k))]
        for j, d in enumerate(D): L = (.40, .25, .31)[j % 3]; m.loft([ovalo(o + d*z*L, *marco(d), r, r, n=4, p=2) for z, r in ((.10, .036), (.38, .026), (1.0, .001))], BLANCO, 'Luz', jit=0, jit_p=0)
    # ---- la burbuja
    chico('FxPompa'); bola(m, o, 1.0, lambda u, k, c, n: mz(rgb('#8fbf6a'), rgb('#e9ffd0'), .5 + .5*n[1]), 'Pompa', n=30, filas=(-.96, -.82, -.62, -.38, -.13, .13, .38, .62, .82, .96), jit=.02)
    chico('FxPompaB')          # aros finos y reflejos: lo que la hace leerse como burbuja desde cualquier lado
    for e, r, y in ((uni(V(.25, 1, .10)), .985, 0), (uni(V(1, .25, .3)), .985, 0), (uni(V(-.35, .3, 1)), .985, 0)): aro(m, o, e, r, .010, rgb('#d9ffb0'), 'FxTajo', n=44, n2=4)
    for a, h, L, w in ((-.80, .62, .30, .075), (-1.12, .26, .10, .050), (2.4, -.55, .30, .050), (.75, .66, .24, .060), (3.7, .60, .30, .060), (-.30, -.62, .26, .035)):          # reflejos: comas blancas pegadas a la piel
        P = [o + V(math.sin(a + L*t*1.1)*math.cos(h - .10*t*t), math.sin(h - .10*t*t), math.cos(a + L*t*1.1)*math.cos(h - .10*t*t))*.99 for t in np.linspace(-1, 1, 8)]; m.tubo(P, [w*max(.08, math.sin(math.pi*(i + .5)/8))*.7 for i in range(8)], BLANCO, 'Brillo', n=6, jit=0)
    for i in range(FX2['Gota']):
        chico(f'FxGota{i}'); k = .8 + .3*(i % 3); m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k, n=7, p=2) for y, r in ((-.055, .014), (-.036, .044), (0, .052), (.040, .030), (.090, .003))], lambda u, kk, c, n: mz(rgb('#7fc257'), rgb('#f0ffd8'), .5 + .5*n[1]), 'Barro', jit=.03)
    # ---- la ola: una pared de barro que se enrosca hacia adelante, con la cresta en punta como una corona
    chico('FxOla'); n = 18; S = []
    for k in range(n + 1):
        x = -1 + 2*k/n; f = (1 - abs(x)**2.6)*.86 + .14; h = f*(1.0 + .10*math.sin(x*9 + .6)); c = o + V(x*1.30, 0, -.34*x*x)
        S.append(np.array([c + V(0, y*h, z*(.45 + .55*f)) for y, z in ((-.12, .46), (.06, .34), (.30, .20), (.58, .15), (.84, .26), (1.00, .46), (1.02, .60), (1.13, .52), (1.12, .26), (.92, .00), (.60, -.22), (.25, -.42), (-.12, -.60))]))
    m.loft(S, lambda u, kk, c, nn: mz(Q3, Q2, .5 + .5*nn[1]) if kk in (1, 2, 3, 4) else (mz(Q1, H2, .55) if kk in (5, 6, 7) else mz(Q2, Q0, .2 + .7*max(0, nn[1]))), 'Barro', jit=.07)
    for k in range(9):          # puntas de la cresta: gotas largas que caen hacia adelante, las del medio más altas
        x = -.86 + 1.72*k/8; f = (1 - abs(x)**2.6)*.86 + .14; h = f*(1.0 + .10*math.sin(x*9 + .6)); c = o + V(x*1.30, 1.07*h, -.34*x*x + .50*(.45 + .55*f)); L = (.34 if k % 2 == 0 else .22)*(.5 + .5*f)
        m.loft([ovalo(c + uni(V(x*.25, 1, .55))*L*v, X, Z, r, r, n=6, p=2) for v, r in ((-.25, .070), (.15, .075), (.6, .040), (1.0, .004))], [Q0, H2], 'Barro', jit=.05)
        if k % 2: bola(m, c + V(.03, L*1.15, .24), .034, lambda u, kk, p, nn: mz(Q1, H2, .5 + .5*nn[1]), 'Barro', n=7)
    for s in (1, -1):          # ojos hundidos: el pantano también te mira
        c = o + V(s*.36, .60, .20); bola(m, c, (.125, .105, .09), lambda u, kk, p, nn: mz(Q2, Q0, .5 + .5*nn[1]), 'Barro', n=10); m.gema(c + V(0, -.004, .080), uni(V(s*.1, .0, 1)), .070, .014, Q4, 'Barro', n=9, h2=.01); m.gema(c + V(0, -.004, .096), uni(V(s*.1, 0, 1)), .050, .012, BLANCO, 'FxRojo', n=8, h2=.01, aplana=.55); m.mechon(c + V(-s*.13, .045, .07), uni(V(s, .42, 0)), .27, .038, .05, Q2, Q1, arriba=Z, mat='Barro')
    for j in range(9): x = -1.1 + 2.2*j/8; bola(m, o + V(x, .02, .50 - .28*x*x), .10 + .04*(j % 3), lambda u, kk, p, nn: mz(Q1, H2, .35 + .5*nn[1]), 'Barro', n=8)          # espuma del pie
    # ---- la lluvia de sapos
    for i in range(FX2['Sapito']):
        chico(f'FxSapito{i}'); k = .92 + .10*(i % 3); c1, c2 = (Q1, Q0) if i % 2 else (Q2, mz(Q0, Q1, .4)); f_ = lambda u, kk, p, nn, c1=c1, c2=c2: mz(c1, c2, .4 + .6*nn[1]); v = lambda x, y, z: o + V(x, y, z)*k
        bola(m, v(0, .120, -.01), (.150*k, .110*k, .155*k), f_, 'Barro', n=11, jit=.05); bola(m, v(0, .165, .105), (.128*k, .076*k, .095*k), f_, 'Barro', n=11, jit=.05); m.tubo([v(math.sin(a)*.122, .148 + .010*abs(math.sin(a)), .105 + math.cos(a)*.090) for a in np.linspace(-1.35, 1.35, 9)], [.007]*9, Q4, 'Barro', n=4)
        for s in (1, -1):
            e = v(s*.070, .235, .115); bola(m, e, .044*k, f_, 'Barro', n=8); m.gema(e + uni(V(s*.3, .15, 1))*.038*k, uni(V(s*.3, .15, 1)), .026*k, .008, BLANCO, 'FxRojo' if i % 2 else 'Luz', n=7, h2=.01, aplana=.7)
            bola(m, v(s*.150, .070, -.050), (.055*k, .062*k, .095*k), f_, 'Barro', n=8)
            for zz, xx in ((.12, .155), (-.03, .205)): m.loft([ovalo(v(s*xx, .016, zz + q), X, Y, r, .014, n=6, p=2) for q, r in ((-.04, .02), (.02, .040), (.07, .034))], c1, 'Barro', jit=.04)
    for i in range(FX2['Mira']):
        chico(f'FxMira{i}'); aro(m, o + Y*.006, Y, .30, .014, BLANCO, 'FxRojo', n=24, n2=4, arriba=Z)
        for j in range(3): a = (j - 1)*.62; m.mechon(o + V(0, .006, -.10), uni(V(math.sin(a), 0, math.cos(a))), .27, .045, .005, BLANCO, BLANCO, arriba=Y, mat='FxRojo', perfil=((0, .35), (.8, 1.0), (1, .5)), jit=0)          # una patita de sapo
    # ---- lo que cae del cielo
    chico('FxSombra'); m.loft([np.array([o + V(math.sin(a), 0, math.cos(a)) + Y*y for a in (TAU*k/30 for k in range(30))]) for y in (-.004, .004)], rgb('#1c2233'), 'Pelo', jit=0, jit_p=0)
    chico('FxHaz'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=26, p=2) for y, r in ((0, 1.0), (7.0, .55))], BLANCO, 'Haz', tapas=(False, False), jit=0, jit_p=0)
    for i in range(FX2['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.13, .002), (0, .030), (.13, .002))], BLANCO, 'FxSol' if i % 2 else 'Brillo', jit=0, jit_p=0)
    for i in range(FX2['Eco']): chico(f'FxEco{i}'); aro(m, o, Z, 1.0, .030, rgb('#f3ead6'), 'Pelo', n=36, n2=5); [m.mechon(o + V(math.sin(a), math.cos(a), 0)*1.02, uni(V(math.sin(a), math.cos(a), -.5)), .13, .035, .02, W0, W0, arriba=Z) for a in (TAU*j/18 for j in range(18))]
