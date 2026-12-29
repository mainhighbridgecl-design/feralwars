"""Las quince habilidades de arco del Mau egipcio jugable y su flecha de siempre: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película.

    python3 herramientas/mau_disparos.py            # escribe efectos.glb

Medidas en bloques, con el arquero en el origen mirando hacia +Z. Conservan alcances, áreas y tiempos de juego/datos/habilidades.json, y la flecha va a los 12 bloques por
segundo del juego. Todo nace del arco, de su mano, del suelo o del cielo; hojas, ramas, escarabajos y un halcón: nada ajeno al arquero.
Cada habilidad es una función f(t, C) -> (lista de (malla, número, lugar, giro, escala), datos), con t desde que empieza el gesto y C = de dónde sale y a quién le pega.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron_huesos import campana, ps, tramo
from raton_ladron import bola, aro
import esfinge_hechizos as EH
from esfinge_hechizos import lengua, disco, onda, destello, haz, nace, sale_, azar, llamarada, G_, TAU, B, X, Y, Z
VEL = 12.0                                                       # bloques por segundo, como en el juego
O_ = V(0, 0, 0)
def materiales(m):
    EH.materiales(m); f = lambda n, c, e, k=.05: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('VerdeL', (.22, 1.0, .30), 1.25); f('VerdeC', (.66, 1.0, .52), 1.4); f('Blanco', (.86, 1.0, .96), 1.5); f('OroL', (1.0, .74, .16), 1.35); f('OroC', (1.0, .92, .56), 1.6); f('SaviaL', (.55, 1.0, .16), 1.25); f('Naranja', (1.0, .36, .05), 1.25)
    m.material('Palo', (.60, .60, .60), rug=.7); m.material('PlumaR', (.62, .62, .62), rug=.8); m.material('Acero', (.62, .66, .66), rug=.25); m.material('HojaV', (.60, .60, .60), emis=(.02, .07, .01), fuerza=1.0, rug=.7); m.material('RamaV', (.55, .55, .55), rug=.85); m.material('Espina', (.55, .55, .55), rug=.6); m.material('PlumaH', (.62, .62, .62), rug=.8); m.material('OroD', (.62, .62, .62), emis=(.10, .06, .01), fuerza=1.0, rug=.3); m.material('Tierra', (.60, .60, .60), rug=1.0)
    for n, c, e in (('HazV', (.20, 1.0, .30), .34), ('HazB', (.80, 1.0, .95), .30), ('HazO', (1.0, .74, .20), .34), ('HazS', (.60, 1.0, .20), .20), ('HazF', (1.0, .30, .05), .34), ('CintaV', (.30, 1.0, .36), .42), ('CintaB', (.86, 1.0, .96), .34), ('CintaO', (1.0, .76, .22), .46), ('CintaF', (1.0, .36, .08), .46), ('CintaS', (.62, 1.0, .24), .42), ('Ala', (.70, .95, 1.0), .22)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)
MA, MB, MC = rgb('#8a5a34'), rgb('#c48f58'), rgb('#4e2f1c'); R0, R1, R2 = rgb('#ff8a5e'), rgb('#e4492f'), rgb('#a62a24'); H0, H1, H2 = rgb('#d6f58a'), rgb('#6fbf3e'), rgb('#2f7a2c'); E0, E1 = rgb('#a9784a'), rgb('#5a3620'); HA, HB, HC_, HD = rgb('#f3e6cc'), rgb('#b07a4a'), rgb('#6e4630'), rgb('#3a2620')
lz = lambda a, b, k=.45: lambda u, q, c, n: mz(a, b, min(1, max(0, k + .5*n[1] + .15*n[2])))
def flecha(m, L=.72, punta='Acero', plumas=(R1, R2), hojas=False):
    """La flecha en vuelo, centrada cerca de la punta y mirando a +Z. Algo más gorda que la del arco, para que se lea de lejos."""
    a, b = V(0, 0, -L*.72), V(0, 0, L*.20); m.tubo([a, (a + b)/2, b], [.016, .016, .015], lz(MA, MB), 'Palo', n=6, jit=.02)
    m.loft([np.array([b + Z*h + X*w*x + Y*w2*y for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]) for h, w, w2 in ((-.01, .016, .016), (.02, .058, .018), (.07, .044, .016), (.19, .001, .001))], B if punta != 'Acero' else lz(rgb('#7f96a0'), rgb('#f0fbf8')), punta, jit=0, jit_p=0)
    for i in range(3):
        t = TAU*i/3 + .5; e = X*math.cos(t) + Y*math.sin(t); la = np.cross(Z, e); ab = np.array([a + Z*x + e*y for x, y in ((.0, .014), (.03, .075), (.17, .072), (.25, .014))])
        for sg in (1, -1): q = ab[::sg] + la*.004*sg; n = m._normal(q); m.cara(q, n/np.linalg.norm(n), mz(*plumas, .3*i), 'PlumaR')
    if hojas:
        for i in range(7): t = 2.4*i; e = X*math.cos(t) + Y*math.sin(t); hoja(m, a + Z*(.08 + .075*i) + e*.012, uni(e*.8 - Z*.6), .15, .045, e)
def hoja(m, p, d, L, w, arriba=Y, dobla=.25, mat='HojaV', c=(H2, H0)): m.mechon(np.asarray(p, float), uni(d), L, w, w*.18, c[0], c[1], arriba=arriba, dobla=uni(arriba)*dobla, quilla=.7, mat=mat, perfil=((0, .12), (.28, 1), (.62, .72), (1, 0)), jit=.02)
def cinta(m, L, w, mat, n=3, giro=0.0):
    """La estela: tres cintas que se afinan hacia atrás y se suman a lo que hay detrás."""
    for i in range(n):
        e = V(math.cos(math.pi*i/n + giro), math.sin(math.pi*i/n + giro), 0); K = 7
        for k in range(K): z0, z1 = -L*k/K, -L*(k + 1)/K; w0, w1 = (w*(1 - k/K)**1.25*(1 if k else .55), w*(1 - (k + 1)/K)**1.25); p = np.array([e*w0 + Z*z0, -e*w0 + Z*z0, -e*w1 + Z*z1, e*w1 + Z*z1]); nn = np.cross(e, Z); [m.cara(p[::s], nn*s, B, mat) for s in (1, -1)]
def rama(m, P, r, sem=1, hojas=6, espinas=0):
    """Enredadera: un tallo que se afina, con brotes."""
    az = random.Random(sem); K = len(P) - 1; m.tubo(P, [r*(1 - .75*(i/K)**1.4) for i in range(K + 1)], lz(rgb('#2f5a24'), rgb('#7fae48')), 'RamaV', n=6, jit=.04)
    for i in range(hojas): j = 1 + int((K - 1)*(i + .5)/hojas); d = uni(P[min(K, j + 1)] - P[j - 1]); s, k = marco(d); g = 2.4*i + az.random(); e = s*math.cos(g) + k*math.sin(g); hoja(m, P[j] + e*r*.6, uni(e + d*.7), az.uniform(.13, .20), az.uniform(.045, .06), e)
    for i in range(espinas): j = 1 + int((K - 1)*(i + .5)/espinas); d = uni(P[min(K, j + 1)] - P[j - 1]); s, k = marco(d); g = 2.4*i + 1; e = s*math.cos(g) + k*math.sin(g); espina(m, P[j] + e*r*.5, uni(e + d*.3), .09, .020)
def espina(m, p, d, L, r): s, k = marco(uni(d)); q = lambda h, w: np.array([p + uni(d)*L*h + (s*math.cos(TAU*(i + .5)/6) + k*math.sin(TAU*(i + .5)/6))*r*w for i in range(6)]); m.loft([q(0, 1), q(.35, .74), q(.75, .34), q(1, .01)], lambda u, i, c, n: mz(E1, E0, min(1, max(0, .15 + u + .3*n[1]))), 'Espina', jit=.03, jit_p=0)
def escarabajo(m, e=1.0):
    q = lambda x, y, z: V(x, y, z)*e; m.loft([np.array([q(math.cos(t)*a, h, math.sin(t)*b - .02) for t in (TAU*(i + .5)/12 for i in range(12))]) for a, b, h in ((.055, .072, -.012), (.060, .080, .012), (.048, .064, .040), (.020, .028, .056))], lz(rgb('#8a5a10'), rgb('#ffd95a'), .5), 'OroD', (True, True), jit=.02); m.loft([np.array([q(math.cos(t)*a, .010 + math.sin(t)*a*.8, z) for t in (TAU*(i + .5)/9 for i in range(9))]) for a, z in ((.036, .050), (.040, .070), (.026, .094), (.006, .102))], lz(rgb('#3a2410'), rgb('#a06a1c')), 'OroD', (False, True), jit=.02)
    for sg in (1, -1): [m.tubo([q(sg*.045, .0, z), q(sg*.090, .012, z + dz), q(sg*.105, -.035, z + dz*1.4)], [.008*e, .007*e, .004*e], rgb('#3a2410'), 'OroD', n=4, jit=0) for z, dz in ((.035, .03), (0, 0), (-.035, -.03))]; m.gema(q(sg*.020, .024, .088), uni(V(sg*.5, .5, 1)), .010*e, .008*e, B, 'VerdeL', n=5)
def halcon(m):
    """El halcón compañero: cuerpo, cola y cabeza en una malla; las alas aparte, para que aletee. Mira a +Z, mide un bloque y medio de punta a punta."""
    m.pieza('Halcon', O_); se = []
    for z, a, b, y in ((-.34, .030, .024, .0), (-.24, .085, .070, .0), (-.08, .125, .115, -.01), (.10, .130, .125, 0), (.22, .100, .100, .03), (.30, .086, .092, .055), (.38, .080, .084, .060), (.45, .052, .056, .050), (.48, .02, .02, .045)): se.append(ovalo(V(0, y, z), X, Y, a, b, n=12, p=2.1, fase=.5))
    m.loft(se, lambda u, k, c, n: mz(HA, rgb('#fffaf0'), max(0, -n[1])) if n[1] < -.15 else (HD if u > .72 and n[1] > .35 else mz(HC_, HB, min(1, max(0, .4 + .5*n[1])))), 'PlumaH', jit=.05)
    for i in range(9):                                                                                                  # la pechera moteada
        t = -math.pi/2 + (i % 3 - 1)*.55; z = .20 - .10*(i//3); p = V(math.cos(t)*.120, math.sin(t)*.118, z); hoja(m, p, uni(V(0, -.2, -1)), .10, .030, V(math.cos(t), math.sin(t), 0), .05, 'PlumaH', (HB, HC_))
    m.loft([ovalo(V(0, y, z), X, Y, r, r*1.1, n=8, p=2, fase=.5) for y, z, r in ((.052, .44, .036), (.050, .50, .032), (.030, .545, .020), (-.004, .552, .003))], lambda u, k, c, n: rgb('#f2b51f') if u < .55 else rgb('#33241c'), 'OroD', jit=.02)
    for sg in (1, -1):
        c = V(sg*.066, .078, .395); n = uni(V(sg*1.0, .15, .45)); m.gema(c, n, .026, .016, B, 'OroL', n=8); m.gema(c + n*.010, n, .013, .010, rgb('#17100c'), 'OroD', n=6); m.tubo([c + V(sg*.004, .034, .02), c + V(sg*.010, .026, -.05)], [.014, .006], HD, 'PlumaH', n=5, jit=0)
        m.tubo([V(sg*.045, -.10, .02), V(sg*.050, -.165, .06), V(sg*.052, -.18, .11)], [.020, .014, .012], rgb('#f2b51f'), 'OroD', n=5, jit=0); [espina(m, V(sg*.052 + dx, -.180, .11), uni(V(dx*4, -.6, 1)), .05, .010) for dx in (-.018, 0, .018)]
    for i in range(7): a = (i - 3)*.115; hoja(m, V(.02*(i - 3), .0, -.28), uni(V(math.sin(a), .02, -math.cos(a))), .34 - .012*abs(i - 3), .044, Y, .02, 'PlumaH', (HB, HC_) if i % 2 else (HC_, HD))
    m.tubo([V(math.cos(t)*.100, .045 + math.sin(t)*.100, .275) for t in np.linspace(0, TAU, 15)], [.014]*15, lz(rgb('#c08a1c'), rgb('#ffdf6a')), 'OroD', n=5, jit=0); m.gema(V(0, -.066, .285), uni(V(0, -.6, .8)), .026, .020, B, 'VerdeL', n=6)          # el collar de oro
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('AlaH' + l, O_); m.tubo([V(0, 0, .10), V(sg*.24, .02, .17), V(sg*.44, .02, .10), V(sg*.62, .0, -.02)], [.050, .044, .032, .012], lz(HC_, HB), 'PlumaH', n=7, jit=.04)
        for i in range(12): u = (i + .5)/12; b = V(sg*.64*u, .0, .10 + .06*math.sin(math.pi*u) - .13*u*u); a = 1.45*u**1.5; hoja(m, b, uni(V(sg*math.sin(a), 0, -math.cos(a))), .27 + .13*math.sin(math.pi*min(1, .2 + .7*u)), .050, Y, .03, 'PlumaH', (HA, HC_) if i % 2 else (HB, HD))
        for i in range(9): u = (i + .5)/9; b = V(sg*.56*u, .028, .11 + .06*math.sin(math.pi*u) - .10*u*u); a = 1.2*u**1.5; hoja(m, b, uni(V(sg*math.sin(a), 0, -math.cos(a))), .16, .044, Y, .03, 'PlumaH', (HB, HC_))
def ojo(m):
    """El ojo del halcón: dorado, con el párpado y la lágrima de los dibujos egipcios. Mira a +Z."""
    m.pieza('OjoH', O_); al = lambda x: .36*max(0, 1 - (abs(x)/1.0)**1.9); xs = np.linspace(-1, 1, 25); P = lambda k, y0: [V(x, y0 + k*al(x), .0) for x in xs]
    for k, w in ((1, .055), (-1, .040)): m.tubo(P(k, 0), [w*(.35 + .65*math.sin(math.pi*(i/24))**.6) for i in range(25)], B, 'OroL', n=6, jit=0)
    m.tubo([V(x*1.08, .20 + 1.05*al(x) - .06*x*x, 0) for x in xs], [.040*math.sin(math.pi*min(1, .05 + .92*i/24))**.6 for i in range(25)], B, 'OroC', n=6, jit=0)
    m.tubo([V(.12, -.34, 0), V(.10, -.56, 0), V(.02, -.78, 0)], [.050, .040, .006], B, 'OroL', n=6, jit=0); cu = [V(-.25, -.30, 0) + V(-.62*u, -.42*u + .10*math.sin(3*u), 0) for u in np.linspace(0, 1, 12)] + [V(-.87, -.63, 0) + V(.13*math.sin(a), .13 - .13*math.cos(a), 0)*(1 - .06*i) for i, a in enumerate(np.linspace(.3, 5.2, 12))]; m.tubo(cu, [.036*(1 - .7*i/len(cu)) for i in range(len(cu))], B, 'OroL', n=5, jit=0)
    m.pieza('Iris', O_); m.loft([np.array([V(math.cos(t)*r, math.sin(t)*r, z) for t in (TAU*i/20 for i in range(20))]) for r, z in ((.34, -.02), (.34, .03), (.27, .06))], B, 'OroC', (True, True), jit=0, jit_p=0); m.gema(V(0, 0, .055), Z, .15, .05, rgb('#1a0f04'), 'Tierra', n=12); m.gema(V(.10, .11, .09), Z, .045, .02, B, 'Blanco', n=6)
def mallas():
    m = Modelo('Disparos', 9); materiales(m); p = lambda n: m.pieza(n, O_); az = random.Random(4)
    # del Esfinge, lo que es de fuego: para la flecha que explota
    for k in range(3): p(f'Llama{k}'); q = (0, .9, 2.0)[k]; lengua(m, O_, V(.04*(k - 1), 1, .05), 1.0, .150, V(.10*(k - 1), 0, 0), fase=q); lengua(m, V(.10, 0, .02), V(.34, 1, .12), .62, .095, V(-.20, .1, 0), fase=q + 1); lengua(m, V(-.10, 0, -.02), V(-.32, 1, -.10), .50 + .08*k, .085, V(.22, .1, 0), fase=q + 2)
    for k, mt in enumerate(('Chispa', 'Sol', 'Fuego')): p(f'Brasa{k}'); m.gema(O_, Y, .034, .050, B, mt, n=4)
    for k, mt in enumerate(('Naranja', 'Sol', 'Fuego')): p(f'Cubo{k}'); m.caja(O_, X, Y, Z, (.075, .075, .075), B, mt, b=.18, jit=0)
    p('Humo0')
    for i in range(13): g = 2.4*i; k = math.sqrt((i + .5)/13); bola(m, V(math.cos(g)*.5*k, .5*math.sin(3.1*i), math.sin(g)*.5*k), az.uniform(.20, .30), lambda u, q, c, n: mz(rgb('#8a6a60'), rgb('#d8ccc4'), min(1, max(0, .3 + .5*n[1] + .4*float(c[1])))), 'Humo', n=10, jit=.012)
    p('OndaF'); onda(m, 1.0, .030, 'Chispa', 'Sol'); p('OndaV'); onda(m, 1.0, .028, 'VerdeL', 'VerdeC'); p('OndaO'); onda(m, 1.0, .028, 'OroL', 'OroC'); p('Quemado0'); disco(m, 1.0, 'Quemado', 3, irr=.16); p('DestF'); destello(m, ('Sol', 'Chispa', 'Fuego'), 26, 1)
    for n, L in (('DestV', ('VerdeL', 'VerdeC', 'Blanco')), ('DestB', ('Blanco', 'VerdeC', 'Blanco')), ('DestO', ('OroL', 'OroC', 'Blanco')), ('DestS', ('SaviaL', 'VerdeC', 'Blanco'))): p(n); destello(m, L, 20, 3, (.45, .9), .032)
    # flechas y estelas
    p('FlechaP'); flecha(m); p('FlechaL'); flecha(m, punta='VerdeC'); p('FlechaO'); flecha(m, punta='OroC', plumas=(rgb('#ffd95a'), rgb('#e09a1c'))); p('FlechaB'); flecha(m, .86, 'Blanco'); p('FlechaH'); flecha(m, .78, 'SaviaL', (H1, H2), hojas=True); p('FlechaF'); flecha(m, .78, 'Sol'); [lengua(m, V(math.cos(t), math.sin(t), 0)*.03 + Z*.10, uni(V(math.cos(t)*.3, math.sin(t)*.3, -1)), .46, .050, V(-math.cos(t), -math.sin(t), 0)*.2, V(math.cos(t), math.sin(t), 0)) for t in (TAU*i/6 for i in range(6))]
    for n, mt, L, w in (('EstV', 'CintaV', 1.5, .075), ('EstB', 'CintaB', 1.2, .060), ('EstO', 'CintaO', 1.9, .080), ('EstF', 'CintaF', 1.4, .085), ('EstS', 'CintaS', 1.5, .075), ('EstC', 'CintaB', .62, .036)): p(n); cinta(m, L, w, mt)
    p('AnilloB'); aro(m, O_, Z, 1.0, .040, B, 'Blanco', n=30, n2=6); [m.gema(V(math.cos(t), math.sin(t), 0)*1.0, V(math.cos(t), math.sin(t), 0), .070, .13, B, 'VerdeC', n=4) for t in (TAU*i/6 for i in range(6))]
    p('AnilloV'); [m.tubo([V(math.cos(a)*(1 - .16*u), math.sin(a)*(1 - .16*u), -.5*u) for u in np.linspace(0, 1, 12) for a in (g + 2.1*u,)], [.045*math.sin(math.pi*min(1, .06 + .9*u)) for u in np.linspace(0, 1, 12)], B, 'VerdeC', n=5, jit=0) for g in (TAU*i/4 for i in range(4))]
    # clavada en el suelo
    p('Clavada'); q = V(0, .36, -.05); d = uni(V(0, -1, .16)); R = lleva(Z, d); n0 = len(m.piezas['Clavada']['caras']); flecha(m, .62)
    for c in m.piezas['Clavada']['caras'][n0:]: c[0] = c[0] @ R.T + V(0, .20, 0); c[1] = R @ c[1]
    p('Terron'); [m.gema(V(math.cos(t)*.10, .02, math.sin(t)*.10), uni(V(math.cos(t), 1.2, math.sin(t))), .035, .05, rgb('#a08058'), 'Tierra', n=5) for t in (TAU*i/6 for i in range(6))]
    # hojas y ramas
    for k in range(3): p(f'Hoja{k}'); hoja(m, V(0, 0, -.08), Z, .20 + .03*k, .058, Y, .3, c=((H2, H0), (H1, H0), (rgb('#8a7a24'), rgb('#f0d860')))[k])
    p('Remolino'); [m.tubo([V(math.cos(g)*r, y, math.sin(g)*r) for g, r, y in ((TAU*(i/6 + u*.8), .30 + .60*(i % 6 + u)/6.5, .06 + 1.1*((i*.31) % 1.0) + .18*u) for u in np.linspace(0, 1, 20))], [.017*math.sin(math.pi*min(1, .02 + .97*u)) for u in np.linspace(0, 1, 20)], B, ('VerdeC', 'CintaB')[i % 2], n=4, jit=0) for i in range(12)]
    for k in range(3):                                                                                                  # las ramas que amarran: suben en espiral por fuera del radio 1
        p(f'Amarra{k}'); P = [V(math.cos(g)*r, y, math.sin(g)*r) for u in np.linspace(0, 1, 26) for g, r, y in ((TAU*(k/3 + u*1.15), 1.0 + .10*math.sin(9*u + k) - .10*u, .02 + 1.0*u**1.1),)]; rama(m, P, .085, 5 + k, 9, 5)
    p('Raices'); [rama(m, [V(math.cos(g + .5*u)*(.4 + .95*u), .03 + .10*math.sin(math.pi*u), math.sin(g + .5*u)*(.4 + .95*u)) for u in np.linspace(0, 1, 9)], .060, 20 + i, 3, 1) for i, g in enumerate(TAU*i/7 + .2*math.sin(i) for i in range(7))]
    p('Semilla'); bola(m, V(0, .03, 0), .10, lz(rgb('#5a3a1c'), rgb('#a8743a')), 'Tierra', n=8); [hoja(m, V(0, .08, 0), uni(V(math.cos(t), .9, math.sin(t))), .26, .070, V(math.cos(t), .2, math.sin(t))) for t in (.3, 2.4, 4.5)]
    for i in range(7): p(f'Petalo{i}'); hoja(m, O_, Z, .62, .20, Y, .35, c=(rgb('#7a2a4a'), rgb('#ff9ab0')) if i % 2 else (rgb('#4f8a34'), H0)); espina(m, Z*.50 + Y*.10, uni(Z + Y*.4), .16, .030)
    p('Puas'); [espina(m, V(math.cos(t)*r, -.02, math.sin(t)*r), uni(V(math.cos(t)*k, 1, math.sin(t)*k)), L, w) for i in range(17) for t, r, k, L, w in (((2.4*i), .16 + .74*math.sqrt(i/17), .25 + .45*(i/17), .95 - .45*(i/17), .085),)]
    # escarabajos, halcón y ojo
    p('Escar'); escarabajo(m, 1.5)
    for l, sg in (('D', 1), ('I', -1)): p('AlaE' + l); [m.mechon(V(sg*.02, .07, z), uni(V(sg, .25, -.35 - .3*j)), .26 - .05*j, .060, .003, B, B, arriba=Y, mat='Ala', quilla=.3, perfil=((0, .2), (.5, 1), (1, .1)), jit=0, jit_p=0) for j, z in enumerate((.01, -.03))]
    halcon(m); ojo(m)
    # círculos del suelo y luz
    for n, a, b in (('PisoV', 'VerdeL', 'VerdeC'), ('PisoO', 'OroL', 'OroC')):
        p(n); aro(m, V(0, .014, 0), Y, .985, .014, B, a, n=56, n2=4); aro(m, V(0, .014, 0), Y, .80, .007, B, a, n=48, n2=4)
        for i in range(12): t = TAU*i/12; c = V(math.cos(t), 0, math.sin(t)); s = V(-c[2], 0, c[0]); m.tubo([c*.82 + Y*.014, c*.96 + Y*.014], [.012, .012], B, a, n=4, jit=0); m.loft([np.array([c*r + s*w + Y*.016, c*r - s*w + Y*.016]) if False else np.array([c*r + s*w, c*r + Y*.02, c*r - s*w, c*r - Y*.001]) + Y*.012 for r, w in ((.50, .004), (.60, .034), (.74, .004))], B, b, jit=0, jit_p=0)
        for i in range(4): t = TAU*i/4 + TAU/8; c = V(math.cos(t), 0, math.sin(t)); m.tubo([c*r + V(-c[2], 0, c[0])*.10*math.sin(9*r) + Y*.014 for r in np.linspace(.10, .46, 8)], [.010]*8, B, a, n=4, jit=0)
    for mt in ('HazV', 'HazO', 'HazS', 'HazF', 'HazB'): p(mt); haz(m, mt)
    for n in list(m.piezas):
        if not m.piezas[n]['caras']: raise SystemExit('malla vacía: ' + n)
    return m

# ------------------------------------------------------------------------------ de dónde sale y a quién le pega
class De:
    """mu(t): la muesca de la flecha; mano(t): la palma derecha; blancos: [(x, z, alto)], el primero es el elegido."""
    def __init__(s, mu=None, mano=None, blancos=((0, 4.0, 1.0),), ella=False): s.mu = mu or (lambda t: V(-.15, 1.05, .35)); s.mano = mano or (lambda t: V(-.10, 1.2, .6)); s.bl = [V(x, 0, z) for x, z, *_ in blancos]; s.al = [float(q[2]) if len(q) > 2 else 1.0 for q in blancos]; s.ella = ella
    def pecho(s, i=0): return s.bl[i] + Y*s.al[i]*.55
def vuela(L, lu, t, ts, a, b, k=0, malla='FlechaP', est='EstC', v=VEL, e=1.0, arco_=0.0, luz=None, gira=6.0, pasa=0.0):
    """Una flecha de a hasta b (y pasa bloques más allá). Devuelve el segundo en que llega. arco_: cuánto se levanta a mitad de camino."""
    D = float(np.linalg.norm(b - a)); T = D/v; u = (t - ts)/T; fin = 1 + pasa/D
    if 0 <= u < fin:
        x = a + (b - a)*u + Y*arco_*4*u*(1 - u); d = uni(b - a + Y*arco_*4*(1 - 2*u)); R = lleva(Z, d) @ rz(gira*t); ap = suave((fin - u)/.06) if pasa else 1.0; L.append((malla, k, x, R, e*ap)); est and L.append((est, k, x - d*.35*e, R, V(1, 1, min(1, .25 + u*D/1.2))*e*ap)); luz and lu.append((x, luz, 1.1*e))
    return ts + T
def golpe(L, t, tp, x, k=0, dest='DestB', e=.7, clava=False):
    w = (t - tp)/.26
    if 0 < w < 1: L.append((dest, 500 + k, x, rz(w + k), e*nace(w, .14, .7)))
def hojas(L, t, t0, c, n=10, r=.7, k0=0, vy=1.6, dura=1.0, baja=.8):
    """Hojitas que saltan y caen meciéndose."""
    for i in range(n):
        q = azar('ho', k0, i); w = t - t0 - q.uniform(0, .08); T = dura*q.uniform(.7, 1.15); g = q.uniform(0, TAU); v = r*q.uniform(.6, 1.4)
        if 0 < w < T: x = c + V(math.cos(g)*v*sale_(w/T*1.3), vy*q.uniform(.5, 1.1)*w - baja*w*w, math.sin(g)*v*sale_(w/T*1.3)) + V(.10*math.sin(7*w + i), 0, .08*math.cos(6*w + i)); x[1] = max(.03, x[1]); L.append((f'Hoja{i % 3}', k0*40 + i, x, ry(g + 4*w) @ rx(3*math.sin(5*w + i)) @ rz(2*w), .85*nace(w/T, .10, .35)))
def frente(C, i=0, alto=None): return C.pecho(i) if alto is None else C.bl[i] + Y*alto

# ------------------------------------------------------------------------------ el golpe de siempre
def tiro(t, C, ts=.32, e=1.0, k=0, dest=None, oro=False):
    """La flecha: con su estela corta; en el remate, más grande y verde. Con el Ojo del halcón encima, dorada."""
    L, lu = [], []; a, b = C.mu(ts), frente(C) if dest is None else dest; g = e > 1.2; tp = vuela(L, lu, t, ts, a, b, k, 'FlechaO' if oro else 'FlechaL' if g else 'FlechaP', 'EstO' if oro else 'EstV' if g else 'EstC', e=e if not g else 1.25, luz='R' if oro else 'G' if g else None); golpe(L, t, tp, b, k, 'DestO' if oro else 'DestV' if g else 'DestB', .85 if g or oro else .48); return L, dict(sale=ts, pega=[tp], luces=lu)

# ------------------------------------------------------------------------------ Puntería
def disparo_cargado(t, C):
    ts = 1.50; L, lu = [], []; a = C.mu(ts); f = frente(C); d = uni((f - a)*V(1, .25, 1)); fin = a + d*15.0; v = 17.0; k = suave((t - .20)/1.2)
    if .15 < t < ts:                                                                                                    # el viento que se junta alrededor de la flecha
        x = C.mu(t) + d*.62
        for i in range(12): w = (t*1.7 + i/12) % 1.0; r = .85*(1 - w)*(.5 + .5*k); g = TAU*(i/12*5 + w*.8); L.append((f'Hoja{i % 3}' if i % 3 == 0 else 'EstC', i, x + V(math.cos(g)*r, math.sin(g)*r, -.3 + .5*w), (ry(g) @ rx(3*w)) if i % 3 == 0 else lleva(Z, uni(V(-math.sin(g), math.cos(g), .5))), (.6 if i % 3 == 0 else .55)*nace(w, .2, .25)*k))
        L.append(('AnilloV', 0, x + d*.25, lleva(Z, d) @ rz(6*t), V(.34, .34, .5)*(1.25 - .35*k)*k)); lu.append((x, 'G', 1.3*k))
    u = (t - ts)*v/15.0
    if 0 <= u < 1: x = a + d*15*u; L.append(('FlechaL', 0, x, lleva(Z, d) @ rz(14*t), 1.75)); L.append(('EstV', 0, x - d*.5, lleva(Z, d) @ rz(9*t), V(1.9, 1.9, 1.9*min(1, u*4 + .2)))); L.append(('AnilloV', 1, x - d*.05, lleva(Z, d) @ rz(11*t), V(.36, .36, .9))); lu.append((x, 'G', 2.2))
    for i in range(4): w = (t - ts - .055*i)/.40; 0 < w < 1 and L.append(('AnilloV', 10 + i, a + d*(1.0 + 1.9*i), lleva(Z, d) @ rz(3*w + i), V(.40 + .75*sale_(w), .40 + .75*sale_(w), .25)*nace(w, .1, .7)))
    pe = []
    for i, x in enumerate(C.bl):
        dd = float((x - a*V(1, 0, 1)) @ uni(d*V(1, 0, 1))); la = float(np.linalg.norm((x - a*V(1, 0, 1)) - uni(d*V(1, 0, 1))*dd))
        if la < .9 and dd < 15: tp = ts + dd/v; pe.append(tp); golpe(L, t, tp, x + Y*C.al[i]*.55, i, 'DestV', 1.15); hojas(L, t, tp, x + Y*C.al[i]*.55, 7, .8, i, 1.5, .7)
    return L, dict(sale=ts, pega=pe, fuerte=True, luces=lu)
def flecha_perforante(t, C):
    ts = .20; L, lu = [], []; a = C.mu(ts); d = uni((frente(C) - a)*V(1, .3, 1)); v = 15.0; u = (t - ts)*v/10
    if 0 <= u < 1: x = a + d*10*u; L.append(('FlechaB', 0, x, lleva(Z, d) @ rz(10*t), 1.35)); L.append(('EstB', 0, x - d*.4, lleva(Z, d), V(1.7, 1.7, 2.2*min(1, u*4 + .15)))); lu.append((x, 'H', 1.7))
    for i in range(9): z = 1.0 + 1.05*i; w = (t - ts - z/v)/.55; 0 < w < 1 and L.append(('AnilloB', i, a + d*z, lleva(Z, d) @ rz(.5*i + 1.2*w), V(1, 1, 1)*(.20 + .26*sale_(w*1.4))*nace(w, .10, .65)))
    pe = []
    for i, x in enumerate(C.bl):
        dd = float((x - a*V(1, 0, 1)) @ uni(d*V(1, 0, 1))); la = float(np.linalg.norm((x - a*V(1, 0, 1)) - uni(d*V(1, 0, 1))*dd))
        if la < .9 and dd < 10: tp = ts + dd/v; pe.append(tp); golpe(L, t, tp, x + Y*C.al[i]*.55, i, 'DestB', .95)
    return L, dict(sale=ts, pega=pe, luces=lu)
def tiro_rapido(t, C):
    L, lu = [], []; a, b = C.mu(.20), frente(C); tp = vuela(L, lu, t, .20, a, b, 0, 'FlechaP', 'EstB', 17, 1.1, luz='H'); golpe(L, t, tp, b, 0, 'DestB', .7); return L, dict(sale=.20, pega=[tp], luces=lu)
def flecha_explosiva(t, C):
    ts, R = .20, 2.0; L, lu = [], []; a, b = C.mu(ts), frente(C); tp = vuela(L, lu, t, ts, a, b, 0, 'FlechaF', 'EstF', VEL, 1.3, .12, 'F'); u = (t - ts)/(tp - ts)
    if 0 < u < 1: [L.append((f'Brasa{i % 3}', i, a + (b - a)*max(0, u - .035*(i + 1)) + V(.06*math.sin(9*i + 8*t), .05*math.cos(7*i) - .10*(i/12), 0), rx(9*t + i), 1.5*(1 - i/13))) for i in range(12) if u - .035*(i + 1) > 0]
    llamarada(L, t, tp, C.bl[0] + Y*.05, R*.92, 14, .66)
    for i in range(34):                                                                                                 # la bola de cubitos naranjas
        q = azar('cu', i); w = (t - tp)/(.55 + .35*q.random()); y = 1 - 2*(i + .5)/34; r = math.sqrt(1 - y*y); d = V(r*math.cos(2.4*i), abs(y)*.9 + .1, r*math.sin(2.4*i))
        if 0 < w < 1: x = C.bl[0] + Y*.35 + d*R*q.uniform(.55, 1.0)*sale_(w*1.35) - Y*1.6*w*w; x[1] = max(.06, x[1]); L.append((f'Cubo{i % 3}', i, x, rx(7*w + i) @ ry(5*w + i), q.uniform(1.1, 2.2)*nace(w, .07, .55)))
    w = (t - tp)/.5; 0 < w < 1 and lu.append((b, 'F', 3.6*(1 - w))); return L, dict(sale=ts, pega=[tp], fuerte=True, luces=lu)
def ojo_del_halcon(t, C):
    """El ojo dorado se abre sobre él un instante, y su luz le baja al arco. Lo que dura: 8 segundos de flechas doradas."""
    L, lu = [], []; c = V(0, 2.95, .10); ab = suave((t - .20)/.22)*(1 - suave((t - 1.20)/.25)); k = suave((t - .08)/.14)*(1 - suave((t - 1.30)/.20))
    if k > .01: y = .06 + .94*ab*(1 - .92*campana(t, .86, .07)); L.append(('OjoH', 0, c, I3, V(.95, .95*max(.10, y), .95)*(.55 + .45*k)*k)); L.append(('Iris', 0, c + V(.10*math.sin(3.2*t)*ab, 0, .04), I3, V(.95, .95*max(.02, y), .95)*k*(1 + .06*math.sin(TAU*t*6)))); lu.append((c, 'R', 2.4*k))
    w = (t - .24)/.5; 0 < w < 1 and L.append(('DestO', 0, c, rz(w), 1.5*nace(w, .10, .75))); w = (t - .30)/.7; 0 < w < 1 and (L.append(('HazO', 0, V(0, 0, 0), I3, V(.62, 2.9, .62)*nace(w, .15, .6))), L.append(('OndaO', 0, Y*.02, ry(w), V(1, 1, 1)*(.3 + 1.5*sale_(w)))))
    for i in range(12): w = ((t - .35)*.9 + i/12) % 1.0; .35 < t < 2.6 and L.append(('EstO', i, V(math.cos(TAU*(i/12*3 + w*.5))*.55, .1 + 1.9*w, math.sin(TAU*(i/12*3 + w*.5))*.55), lleva(Z, Y), .30*nace(w, .2, .4)*(1 - suave((t - 2.2)/.4))))
    return L, dict(sale=.05, pega=[], luces=lu)

# ------------------------------------------------------------------------------ Lluvia
def _cono(t, C, n, alc, ang, ts=.20, malla='FlechaP', est='EstV', luz='G', e=1.0):
    L, lu, pe = [], [], []; a = C.mu(ts)
    for i in range(n):
        g = math.radians(-ang/2 + ang*(i/(n - 1)))*.92; d = V(math.sin(g), -.02, math.cos(g)); T0 = (C.bl[0]*V(1, 0, 1)); g0 = math.atan2(T0[0], T0[2]); d = ry(g0) @ d; al = alc; hit = None
        for j, x in enumerate(C.bl):
            q = (x - a)*V(1, 0, 1); dd = float(q @ d)
            if 0 < dd < al and np.linalg.norm(q - d*dd) < .55: al, hit = dd, j
        b = a + d*al; tp = vuela(L, lu, t, ts + .006*abs(i - n//2), a + d*.5, b, i, malla, est, VEL, e, luz=luz if i % 2 == 0 else None)
        if hit is None:                                                                                                 # la que no le pega a nadie queda clavada
            w = t - tp; k = suave(w/.04)*(1 - suave((w - 1.6)/.3)); w > 0 and k > .01 and (L.append(('Clavada', i, b*V(1, 0, 1), ry(math.atan2(d[0], d[2])) @ rx(.10*math.sin(40*w)*math.exp(-9*w)), 1.1*k)), L.append(('Terron', i, b*V(1, 0, 1), ry(i), 1.2*k)))
        else: pe.append((hit, tp)); golpe(L, t, tp, b*V(1, 0, 1) + Y*C.al[hit]*.55, i, 'DestV', .75)
    return L, lu, [tp for _, tp in sorted(pe)] or [ts + .4]
def flecha_multiple(t, C): L, lu, pe = _cono(t, C, 5, 8.0, 60, malla='FlechaL', e=1.1); return L, dict(sale=.20, pega=pe, luces=lu)
def disparo_de_retirada(t, C):
    L, lu, pe = _cono(t, C, 3, 5.0, 60, est='EstB', luz=None, e=1.15); w = t - .10
    for i in range(12):
        q = azar('re', i); u = (w - .015*i)/.7; g = math.pi*((i + q.uniform(-.6, .6))/11); x = V(math.cos(g)*.5, .10, .35) + V(math.cos(g)*1.0, .28, .85*math.sin(g) + .3)*sale_(max(0, u))*q.uniform(.55, 1.25) + Y*q.uniform(0, .35)*max(0, u)
        if 0 < u < 1: L.append(('Humo0', i, x, ry(i + u), (.16 + .20*u)*q.uniform(.5, 1.35)*nace(u, .15, .6)))
    for i, x in enumerate(C.bl):                                                                                        # el freno: arena que se les queda en las patas
        for j in range(5): u = ((t - pe[0] - .1)/.8 + j/5) % 1.0; pe[0] + .1 < t < pe[0] + 1.6 and np.linalg.norm(x) < 5.3 and L.append(('Terron', 40 + i*5 + j, x + V(math.cos(TAU*(j/5 + u*.6))*.5, .05 + .25*math.sin(math.pi*u), math.sin(TAU*(j/5 + u*.6))*.5), ry(6*u), .9*nace(u, .2, .3)))
    return L, dict(sale=.20, pega=pe, luces=lu)
def salto_atras(t, C, d=4.0):
    """El juego lo corre cuatro bloques hacia atrás; las hojas quedan girando donde estaba."""
    ts = .20; L, lu = [], []; a, b = C.mu(ts) - Z*d*suave((ts - .04)/.48), frente(C); tp = vuela(L, lu, t, ts, a, b, 0, 'FlechaL', 'EstV', VEL, 1.2, luz='G'); golpe(L, t, tp, b, 0, 'DestV', .8); w = t - .04; k = suave(w/.12)*(1 - suave((w - .75)/.35))
    if w > 0 and k > .01: L.append(('Remolino', 0, O_, ry(-11*t), V(.85, 1.15, .85)*k*(.7 + .5*sale_(w)))); L.append(('Remolino', 1, Y*.2, ry(-8*t + 2), V(.55, 1.35, .55)*k))
    for i in range(24):
        q = azar('sa', i); u = w/(.9 + .35*q.random()); g = TAU*(i/24*5) - 9*w*q.uniform(.7, 1.2); r = (.35 + .75*u)*q.uniform(.6, 1.1)
        if 0 < u < 1: L.append((f'Hoja{i % 3}', i, V(math.cos(g)*r, .08 + q.uniform(.4, 1.7)*sale_(u*1.2), math.sin(g)*r), ry(-g) @ rx(6*w + i), q.uniform(.7, 1.1)*nace(u, .10, .35)))
    return L, dict(sale=ts, pega=[tp], luces=lu, corre=(.04, .52, -d))
OLAS = (.20, .50, .80, 1.10, 1.40)
def _cae(L, t, tp, x, k, e=1.0, est='EstV', dura=1.0, malla='FlechaP', d=V(.10, -1, .16)):
    """Una flecha que cae del cielo en x en el segundo tp y queda clavada."""
    d = uni(d); w = (t - tp)/.26 + 1
    if 0 < w < 1: y = x - d*5.4*(1 - w); R = lleva(Z, d) @ rz(k); L.append((malla, k, y + Y*.12, R, e*suave(w*6))); L.append((est, k, y - d*.3, R, e*1.1))
    w = t - tp; q = suave(w/.03)*(1 - suave((w - dura)/.25))
    if w >= 0 and q > .01: L.append(('Clavada', k, x, ry(k*1.3) @ rx(.12*math.sin(42*w)*math.exp(-9*w)), e*q)); L.append(('Terron', k, x, ry(k), 1.2*e*q))
    u = w/.22; 0 < u < 1 and L.append(('DestV', 700 + k, x + Y*.08, ry(k), .40*e*nace(u, .12, .7)))
def tormenta_de_flechas(t, C):
    R = 2.5; L, lu = [], []; c = C.bl[0]; caen = [o + .42 for o in OLAS]; k = suave((t - .18)/.25)*(1 - suave((t - caen[-1] - .45)/.35))
    if k > .01: L.append(('PisoV', 0, c + Y*.012, ry(.6*t), V(1, 1, 1)*R*k)); lu.append((c + Y*.6, 'G', .9*k))
    for j, o in enumerate(OLAS):
        a = C.mu(o); w = (t - o)/.30
        for i in range(3): dd = uni(V(.10*(i - 1), .80, .62)); 0 <= w < 1 and (L.append(('FlechaL', j*20 + i, a + dd*(.5 + 5.6*w), lleva(Z, dd), 1.0*(1 - suave((w - .8)/.2)))), L.append(('EstV', j*20 + i, a + dd*(.1 + 5.6*w), lleva(Z, dd), .9*min(1, w*5)*(1 - suave((w - .8)/.2)))))
        for i in range(7):
            q = azar('to', j, i); g, r = q.uniform(0, TAU), R*math.sqrt(q.random())*.92; x = c + V(math.cos(g)*r, 0, math.sin(g)*r); x = C.bl[i].copy()*V(1, 0, 1) + V(q.uniform(-.2, .2), 0, q.uniform(-.2, .2)) if i < len(C.bl) and np.linalg.norm(C.bl[i] - c) < R else x; _cae(L, t, caen[j] + .02*i, x, 100 + j*20 + i, 1.1, dura=.75)
    return L, dict(sale=.20, pega=caen, luces=lu)
def lluvia_de_flechas(t, C):
    R, D = 3.0, 5.0; L, lu = [], []; c = C.bl[0]; ts = .20; t0 = .95; k = suave((t - .5)/.4)*(1 - suave((t - t0 - D)/.4)); a = C.mu(ts)
    for i in range(9): dd = uni(V(.16*math.sin(2.4*i)*(i/9 + .3), 1, .30 + .14*math.cos(2.4*i))); w = (t - ts - .012*i)/.42; 0 <= w < 1 and (L.append(('FlechaL', i, a + dd*(.4 + 7.5*w), lleva(Z, dd), 1.05*(1 - suave((w - .85)/.15)))), L.append(('EstV', i, a + dd*(7.5*w), lleva(Z, dd), 1.0*min(1, w*5)*(1 - suave((w - .85)/.15)))))
    if k > .01: L.append(('PisoV', 0, c + Y*.012, ry(.5*t), V(1, 1, 1)*R*k)); L.append(('PisoV', 1, c + Y*.018, ry(-.8*t), V(1, 1, 1)*R*.55*k)); L.append(('HazV', 0, c, I3, V(R*.98, .9*k, R*.98))); lu.append((c + Y*1.0, 'G', 1.6*k))
    n = 0
    for i in range(int(D*15)):
        tp = t0 + .10 + i/15; q = azar('ll', i); g, r = q.uniform(0, TAU), R*math.sqrt(q.random())*.94
        if tp - .3 < t < tp + 1.2: _cae(L, t, tp, c + V(math.cos(g)*r, 0, math.sin(g)*r), 200 + i % 60, 1.1, dura=.7, malla='FlechaL' if i % 4 == 0 else 'FlechaP', est='EstV')
    for j in range(5): w = (t - t0 - .15 - j)/.6; 0 < w < 1 and L.append(('OndaV', j, c + Y*.02, ry(j), V(1, 1, 1)*R*sale_(w)))
    return L, dict(sale=ts, pega=[t0 + .15 + j for j in range(5)], fuerte=True, luces=lu)

# ------------------------------------------------------------------------------ Naturaleza
def flecha_de_enredadera(t, C):
    ts = .20; L, lu = [], []; a, b = C.mu(ts), frente(C); tp = vuela(L, lu, t, ts, a, b, 0, 'FlechaH', 'EstS', VEL, 1.25, luz='G'); golpe(L, t, tp, b, 0, 'DestS', .8); u = (t - ts)/(tp - ts)
    if 0 < u < 1: [L.append((f'Hoja{i % 3}', i, a + (b - a)*max(0, u - .06*(i + 1)) + V(.10*math.sin(5*i + 6*t), .10*math.cos(4*i), 0), ry(5*t + i) @ rx(3*t), .7*(1 - i/8))) for i in range(7) if u - .06*(i + 1) > 0]
    c, h = C.bl[0], C.al[0]; r = .30*h + .16; w = t - tp; k = 1 - suave((w - 2.0)/.35)
    if w > 0 and k > .01:
        ap = 1 - .16*suave((t - .52)/.08)*math.exp(-3*max(0, t - .56)) - .06*suave((t - .52)/.08); L.append(('Raices', 0, c, ry(.3), V(r*1.6, 1.0, r*1.6)*suave(w/.16)*k))
        for i in range(3): e = suave((w - .05*i)/.26); e > .01 and L.append((f'Amarra{i}', i, c, ry(-1.6*(1 - e)), V(r*ap*(1.25 - .25*e), h*.86*e, r*ap*(1.25 - .25*e))*(.55 + .45*k)*(1 if k > .3 else k/.3)))
        hojas(L, t, tp, c + Y*h*.5, 12, .9, 3, 1.8, 1.0)
    hojas(L, t, tp + 2.05, c + Y*h*.4, 12, .8, 4, 1.4, .8); return L, dict(sale=ts, pega=[tp], luces=lu, amarra=(tp, tp + 2.0))
def trampa_de_espinas(t, C, pisa=1.5):
    """La semilla queda escondida; el primero que la pisa abre la flor. En la película la pisan a los `pisa` segundos."""
    ts = .20; L, lu = [], []; c = V(0, 0, 1.6); w = t - ts; k = suave(w/.18); z = suave((t - pisa)/.10); f = 1 - suave((t - pisa - 3.0)/.35)
    if w > 0 and z < 1: L.append(('Semilla', 0, c, ry(.4 + .1*math.sin(3*t)), V(1, 1, 1)*.95*k*(1 - z)*(1 + .06*math.sin(TAU*t*1.2)))); L.append(('PisoV', 0, c + Y*.006, ry(.4*t), V(1, 1, 1)*(1.0*k*(1 - z)*(.86 + .14*math.exp(-3*w)))*(1 - .72*suave((w - .5)/.5)) + 1e-3))
    u = w/.4; 0 < u < 1 and L.append(('OndaV', 0, c + Y*.02, I3, V(1, 1, 1)*(.2 + .9*sale_(u))))
    if z > 0 and f > .01:
        for i in range(7): g = TAU*i/7; a = mz(1.35, .42, z*(1 + .25*math.exp(-9*(t - pisa))*math.sin(26*(t - pisa)))); L.append((f'Petalo{i}', i, c + V(math.cos(g), 0, math.sin(g))*.16 + Y*.03, ry(-g + math.pi/2) @ rx(-a), 1.45*z*f))
        L.append(('Puas', 0, c, ry(.2), V(.95, 1.0*sale_((t - pisa)/.14)*(1 + .2*math.exp(-8*(t - pisa))), .95)*f)); L.append(('Raices', 0, c, ry(1), V(.85, 1.2, .85)*z*f))
        for i in range(3): L.append((f'Amarra{i}', i, c, ry(2), V(.50, .95*C.al[0]*suave((t - pisa - .06*i)/.22), .50)*f + 1e-3))
        lu.append((c + Y*.5, 'G', 1.6*math.exp(-3*(t - pisa))))
    hojas(L, t, pisa, c + Y*.3, 16, 1.1, 7, 2.6, 1.1); golpe(L, t, pisa + .03, c + Y*.6, 3, 'DestV', 1.0); return L, dict(sale=ts, pega=[pisa], luces=lu, trampa=c, amarra=(pisa, pisa + 3.0))
def flecha_de_savia(t, C):
    ts = .20; L, lu = [], []; a, b = C.mu(ts), C.bl[0] + Y*C.al[0]*1.05; tp = vuela(L, lu, t, ts, a, b, 0, 'FlechaH', 'EstS', 8.0, 1.2, 1.1, 'G', 3.0); w = t - tp; c = C.bl[0]
    golpe(L, t, tp, b, 0, 'DestS', 1.0)
    for i in range(26):
        q = azar('sv', i); u = (w - .02*i)/1.5; g = TAU*(i/26*4) + 3.0*w; r = (.65 - .15*u)*q.uniform(.7, 1.1)
        if 0 < u < 1: L.append((f'Hoja{i % 2}', i, c + V(math.cos(g)*r, b[1]*(1.05 - .95*u) + .06*math.sin(6*w + i), math.sin(g)*r), ry(-g) @ rx(2*w + i) @ rz(w), q.uniform(.6, 1.0)*nace(u, .12, .3)))
    u = (w - .1)/1.2; 0 < u < 1 and (L.append(('HazS', 0, c, I3, V(.60, 1.2*C.al[0] + .2, .60)*nace(u, .2, .5))), L.append(('OndaV', 0, c + Y*.02, ry(u), V(1, 1, 1)*(.25 + .75*sale_(u)))), lu.append((c + Y*.8, 'G', 1.6*nace(u, .2, .5))))
    for i in range(6): u = (w - .15 - .10*i)/.8; 0 < u < 1 and L.append(('EstS', 20 + i, c + V(math.cos(2.4*i)*.42, .2 + 1.5*u, math.sin(2.4*i)*.42), lleva(Z, Y), .35*nace(u, .2, .4)))
    return L, dict(sale=ts, pega=[], cura=tp, luces=lu)
def enjambre(t, C):
    ts, D, R = .20, 4.0, 2.5; L, lu = [], []; c = C.bl[0]; a = C.mano(ts); dd = float(np.linalg.norm(c - a)); k = suave((t - .55)/.4)*(1 - suave((t - ts - .5 - D)/.4))
    if k > .01: L.append(('PisoO', 0, c + Y*.012, ry(-.5*t), V(1, 1, 1)*R*k)); lu.append((c + Y*.8, 'R', 1.0*k))
    for i in range(30):
        q = azar('en', i); t0 = ts + .014*i; T = .50 + .15*q.random(); u = (t - t0)/T; sen = 1 if i % 4 else -1; ra = R*(.30 + .62*math.sqrt(q.random())); om = sen*q.uniform(3.6, 5.6); fa = q.uniform(0, TAU); hh = q.uniform(.35, 1.45); f = lambda tt: c + V(math.cos(fa + om*tt)*ra*(1 + .12*math.sin(3*tt + i)), hh + .22*math.sin(5*tt + fa), math.sin(fa + om*tt)*ra*(1 + .12*math.cos(2.6*tt + i)))
        if u <= 0: continue
        fin = suave((t - ts - .5 - D - .02*i)/.45)
        if fin >= 1: continue
        def lug(tt): v = (tt - t0)/T; w_ = suave(v); y = f(tt); return mz(a + V(.25*math.sin(7*tt + i), .15*math.cos(9*tt + i), 0)*min(1, max(0, v)*3), y, w_) if v < 1 else y
        x, x2 = lug(t), lug(t + .02); d = uni(x2 - x + 1e-6); x = x + Y*2.6*fin*fin; e = (.72 if i % 3 else 1.0)*suave(u*6)*(1 - fin); Rr = lleva(Z, uni(d*V(1, .4, 1))); L.append(('Escar', i, x, Rr, e)); al = .85*math.sin(TAU*t*17 + i)
        for l, sg in (('D', 1), ('I', -1)): L.append(('AlaE' + l, i, x + Rr @ V(0, .03, 0)*e, Rr @ rz(sg*(.35 + al*.8)), e))
    pe = [ts + .75 + j for j in range(4)]
    for j, tp in enumerate(pe): [golpe(L, t, tp + .04*i, x + Y*C.al[i]*.5, j*5 + i, 'DestO', .55) for i, x in enumerate(C.bl) if np.linalg.norm(x - c) < R]
    return L, dict(sale=ts, pega=pe, luces=lu)
def halcon_companero(t, C, ve=7.5):
    """Baja en picada del cielo, le pega al objetivo y se queda dándole vueltas; cada segundo vuelve a caerle encima."""
    L, lu = [], []; c, h = C.bl[0], C.al[0]; t0, tp = .45, 1.28; pe = [tp + 1.0*j for j in range(int(max(1, ve - 1.3)))]; R = 1.25
    def lug(tt):
        if tt < tp: u = (tt - t0)/(tp - t0); a = V(-3.4, 7.2, -4.2); m_ = V(-1.2, 2.6, 1.2); b = c + Y*h*.85; u = max(0, u)**1.25; return (1 - u)**2*a + 2*u*(1 - u)*m_ + u*u*b
        w = tt - tp; f = w % 1.0; g = TAU*.5*w*2*.5 + .6 + math.pi*(int(w) % 2)*0; g = .8 + TAU*w*.62; al = h + .75 + .10*math.sin(3*w); ci = c + V(math.sin(g)*R, al, math.cos(g)*R); q = max(suave((f - .72)/.28), 1 - suave(f/.28)); return mz(ci, c + Y*h*.85, q)
    if t > t0:
        x, x2 = lug(t), lug(t + .03); d = uni(x2 - x + V(0, 0, 1e-6)); f = (t - tp) % 1.0 if t > tp else 0; pic = suave((d[1]*-1 - .35)/.35); la = uni(np.cross(Y, d)) if abs(d[1]) < .97 else X; up = np.cross(d, la); ro = -.45*(1 - pic) if t > tp else 0; Rr = np.column_stack([la, up, d]) @ rz(ro); k = suave((t - t0)/.12)*(1 - suave((t - ve + .3)/.3)); e = 1.15; L.append(('Halcon', 0, x, Rr, e*k)); al = mz(.62*math.sin(TAU*t*3.4) + .12, .30, pic); cie = .95*pic
        for l, sg in (('D', 1), ('I', -1)): L.append(('AlaH' + l, 0, x + Rr @ V(sg*.085, .045, .02)*e*k, Rr @ ry(sg*cie) @ rz(sg*al), e*k))
        if pic > .3 and t < tp + .02 or (t > tp and f > .74): L.append(('EstO', 0, x - d*.35, lleva(Z, d), V(1.6, 1.6, 1.3)*k)); lu.append((x, 'R', 1.1))
    for j, q in enumerate(pe):
        golpe(L, t, q, c + Y*h*.8, j, 'DestO', .95)
        for i in range(5):                                                                                              # se le caen unas plumas
            z = azar('pl', j, i); w = t - q; g = z.uniform(0, TAU); T = z.uniform(.6, 1.0)
            if 0 < w < T: L.append(('Hoja2', j*8 + i, c + V(math.cos(g)*.6*sale_(w), h*.9 + .5*w - .9*w*w, math.sin(g)*.6*sale_(w)), ry(g + 5*w) @ rx(3*w), .7*nace(w/T, .1, .4)))
    return L, dict(sale=.12, pega=pe, luces=lu)
TODOS = dict(Disparo_cargado=(disparo_cargado, 2.6), Flecha_perforante=(flecha_perforante, 1.6), Tiro_rapido=(tiro_rapido, 1.0), Flecha_explosiva=(flecha_explosiva, 4.0), Ojo_del_halcon=(ojo_del_halcon, 2.7), Flecha_multiple=(flecha_multiple, 2.8), Salto_atras=(salto_atras, 1.6), Disparo_de_retirada=(disparo_de_retirada, 2.6), Tormenta_de_flechas=(tormenta_de_flechas, 3.0), Lluvia_de_flechas=(lluvia_de_flechas, 6.6), Flecha_de_enredadera=(flecha_de_enredadera, 4.0), Trampa_de_espinas=(trampa_de_espinas, 5.2), Flecha_de_savia=(flecha_de_savia, 2.8), Enjambre=(enjambre, 5.6), Halcon_companero=(halcon_companero, 7.6))
if __name__ == '__main__':
    m = mallas(); print({n: sum(len(c[0]) - 2 for c in q['caras']) for n, q in m.piezas.items()})
    for n, (f, T) in TODOS.items(): C = De(blancos=((0, 4.2, 1.2), (1.5, 4.9, 1.0), (-1.5, 4.7, 1.0))); mx = max(len(f(T*i/60, C)[0]) for i in range(61)); print(n, 'hasta', mx, 'piezas a la vez')
