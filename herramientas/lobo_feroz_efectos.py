"""Efectos del Lobo Feroz, todos adentro del .glb: esperan escondidos (escala 0,002) y cada animación los prende donde hacen falta.

Su elemento es el SOPLIDO: nieve, hielo y viento blanco azulado. Lo rojo es solo para avisar en el suelo; lo cálido, para el libro y las chispas del hacha.
REGLA de los ataques: lo que pega sale de su cuerpo, de su hacha, de lo que lleva puesto o de su aliento. Nada de cosas del cuento que aparecen de la nada.

  CabezaV    la cabeza de lobo de nieve y viento del tercer soplido (con QuijadaV)
  Manada0-4  los lobos de nieve que trae el aullido
  Fauces     dos mandíbulas gigantes que se cierran: «¡para comerte mejor!»
  MarcaV0-2  el abanico rojo del soplido, en tres tramos: cada soplido llega a uno más lejos
  Libro      el libro gigante del que sale (y, en chiquito, el que lee)
  Colm0-7    los colmillos de hielo que corren por el suelo cuando entierra el hacha escarchada (con GrietaL, Escarcha y Trozo0-13)
"""
import math, random
import numpy as np
from lobo_feroz import *
from lobo_feroz_ropa import tira, cuadros
from lobo_feroz_trofeos import CORAZON, plano, numero, NEGRO
from placas import franja, region

U_ = V(1, 1, 1); O_ = V(0, 1.3, 0)
ABANICO, TRAMOS = .30, ((.95, 3.0), (3.0, 4.35), (4.35, 5.9))                                                        # el soplido: medio ángulo y hasta dónde llega cada tramo
FILA = [(2.42 + .345*i, .66 + 1.62*(i/7)**1.35) for i in range(8)]                                                    # los colmillos de hielo: a qué distancia sale cada par y de qué alto
D0, D1, D2 = rgb('#ffffff'), rgb('#c9dbf1'), rgb('#83a3cf')
def esc(m, n, p=O_, pa=NOMBRE): return m.pieza(n, p, pa, .002)
def luz(m, *a, **k): m.mechon(*a, jit=0, jit_p=0, **k)

def huella(m, f, k, mat='Alerta', gr=.006):
    """Pata de lobo sobre la superficie f(x, y)."""
    for x, y, a, b in ((0, -.16, .30, .24), (-.36, .20, .115, .165), (-.13, .40, .125, .185), (.13, .40, .125, .185), (.36, .20, .115, .165)): placas.placa(m, f, [((x + a*math.cos(t))*k, (y + b*math.sin(t))*k) for t in np.linspace(0, 2*math.pi, 13)[:-1]], du=9, dv=9, grosor=gr, col=U_, mat=mat, cara_interior=False)
    for x, y in ((-.40, .44), (-.14, .67), (.14, .67), (.40, .44)): placas.placa(m, f, [((x + a)*k, (y + b)*k) for a, b in ((-.05, -.04), (.05, -.04), (0, .11))], du=9, dv=9, grosor=gr, col=U_, mat=mat, cara_interior=False)
def copo(m, o, r):
    """Copo de seis brazos: se ve desde cualquier lado porque son tres planos cruzados."""
    for k in range(3):
        a = math.pi*k/3; d = V(math.cos(a), math.sin(a), 0); m.caja(o, d, V(-d[1], d[0], 0), Z, (r, r*.085, r*.085), U_, 'Nieve', b=.3, jit=0)
        for s in (1, -1):
            for e in (1, -1): b = a + s*e*0 + (0 if s > 0 else math.pi); q = o + V(math.cos(b), math.sin(b), 0)*r*.55; d2 = V(math.cos(b + e*.9), math.sin(b + e*.9), 0); m.caja(q + d2*r*.17, d2, V(-d2[1], d2[0], 0), Z, (r*.18, r*.060, r*.060), U_, 'Nieve', b=.3, jit=0)
    m.gema(o, Z, r*.18, r*.16, U_, 'Luna', n=6, jit=0)

def lobo_nieve(m, nom, nomM, o, k, az, padre=NOMBRE, melena=1.0, cuerpo=False, mirada=False):
    """Cabeza de lobo hecha de nieve, con el pelo que se lo lleva el viento (en azul, y la boca honda, para que se lea contra la nieve). Mira a +Z; k: escala. nomM: la quijada, aparte."""
    T = lambda x, y, z: o + V(x, y, z)*k; esc(m, nom, o, padre); co = lambda u, i, c, n: mz(D2, D0, min(1, max(0, .50 + .55*n[1] + .15*n[2]))); hondo = rgb('#2a4680'); cb = lambda u, i, c, n: hondo if n[1] < -.70 and c[2] > o[2] + .12*k else co(u, i, c, n); cq = lambda u, i, c, n: hondo if n[1] > .70 else co(u, i, c, n); m.loft([ovalo(T(0, y, z), X, Y, a*k, b*k, c*k, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((-.36, .05, .16, .16, .14), (-.18, .06, .30, .27, .22), (.02, .03, .295, .245, .21), (.17, -.01, .235, .175, .15), (.32, -.050, .175, .125, .095), (.52, -.075, .150, .105, .070), (.66, -.085, .120, .080, .050), (.72, -.09, .070, .050, .035))], cb, 'Ventisca', jit=.03)
    bola(m, T(0, -.040, .73), (.068*k, .050*k, .045*k), rgb('#2c4a80'), 'Ventisca', n=8, jit=.02)
    for sg in (1, -1):
        m.gema(T(sg*.145, .095, .185), uni(V(sg*.50, .15, 1)), .072*k, .026*k, U_, 'Luna', n=8, arriba=V(-sg*.5, 1, 0), aplana=.62, jit=0); luz(m, T(sg*.030, .125, .235), uni(V(sg*1, .50, -.35)), .29*k, .058*k, .045*k, D2, D2, arriba=(0, .6, 1), mat='Ventisca', quilla=.6)
        if mirada:                                                                                                    # la cabeza grande: ojo prendido, con su cuenca oscura, el ceño encima y un hilo de luz que se le escapa
            c = T(sg*.232, .062, .190); nn = uni(V(sg*1, .16, .42)); m.gema(c - nn*.004*k, nn, .098*k, .030*k, rgb('#1b3a78'), 'Ventisca', n=9, arriba=V(-sg*.25, 1, 0), aplana=.66, jit=0); m.gema(c + nn*.018*k, nn, .070*k, .024*k, U_, 'Luna', n=9, arriba=V(-sg*.25, 1, 0), aplana=.60, jit=0); m.gema(c + nn*.034*k, nn, .034*k, .014*k, U_, 'Brillo', n=8, arriba=V(-sg*.25, 1, 0), aplana=.62, jit=0)
            m.mechon(T(sg*.150, .058, .330), uni(V(sg*.62, .46, -.78)), .34*k, .052*k, .044*k, D2, D0, arriba=(sg*1, .8, 0), mat='Ventisca', quilla=.7, perfil=((0, .5), (.3, 1), (.7, .7), (1, 0))); [luz(m, c + nn*.02*k + V(0, .012*e, -.03)*k, uni(V(sg*.50, .20 + .18*e, -1)), (.42 - .10*e)*k, .020*k, .014*k, U_, U_, arriba=Y, mat='Luna', quilla=1, dobla=(0, .18, 0)) for e in (0, 1)]
        [m.mechon(T(sg*.21, y, .02), uni(V(sg*1, e, -.55)), L*k, .075*k, .035*k, D1, D0, arriba=(0, 1, .3), dobla=(0, -.15, -.15), mat='Ventisca', quilla=.5) for y, e, L in ((.05, .25, .30), (-.04, -.05, .36), (-.12, -.35, .34))]; m.mechon(T(sg*.150, .18, -.06), uni(V(sg*.34, 1, -.34)), .46*k, .125*k, .055*k, D1, D0, arriba=(sg*.2, .3, 1), mat='Ventisca', quilla=.7, perfil=((0, .85), (.3, 1), (.7, .52), (1, 0)))
        for x, z, L, w in ((.118, .55, .190, .031), (.080, .66, .055, .016), (.138, .45, .065, .019), (.150, .36, .075, .021), (.165, .27, .060, .019)): luz(m, T(sg*x, -.120, z), (0, -1, .06), L*k, w*k, w*k, U_, U_, arriba=Z, mat='Colmillo', quilla=1, perfil=((0, 1), (.5, .72), (1, 0)))
    n_ = int(26*melena)
    for i in range(n_): a = 2*math.pi*(i + az.uniform(-.3, .3))/n_*1.0; r = az.uniform(.16, .27); d = V(math.cos(a), math.sin(a)*.9, 0); m.mechon(T(d[0]*r, .03 + d[1]*r, -.16 - .14*az.random()), uni(d*az.uniform(.55, 1.0) + V(0, .10, -1)), az.uniform(.42, .74)*k*melena, .115*k, .055*k, D1 if i % 3 else D2, D0, arriba=d, dobla=-d*.25, mat='Ventisca', quilla=.5)
    if cuerpo:                                                                                                         # el cuerpo se deshace en viento
        m.loft([ovalo(T(0, y, z), X, Y, a*k, b*k, n=10, p=2.2, fase=.5) for z, y, a, b in ((-.25, .02, .20, .19), (-.55, -.05, .27, .29), (-.95, -.02, .23, .24), (-1.40, .03, .17, .16), (-1.95, .10, .07, .06), (-2.35, .16, .01, .01))], co, 'Ventisca', jit=.04)
        for sg in (1, -1): m.tubo([T(sg*.17, -.15, -.50), T(sg*.20, -.36, -.18), T(sg*.18, -.38, .20), T(sg*.17, -.36, .34)], [.095*k, .075*k, .058*k, .070*k], co, 'Ventisca', n=7, jit=.04); [luz(m, T(sg*.17 + e*.045, -.37, .38), (e*.3, -.25, 1), .11*k, .016*k, .014*k, U_, U_, arriba=Y, mat='Colmillo', quilla=1) for e in (-1, 0, 1)]
        for i in range(16): a = 2*math.pi*i/16; d = V(math.cos(a), math.sin(a), 0); z = -.5 - 1.2*(i % 4)/4; m.mechon(T(d[0]*.20, d[1]*.20, z), uni(d*.35 + V(0, .1, -1)), az.uniform(.5, .9)*k, .07*k, .035*k, D2, D0, arriba=d, dobla=-d*.2, mat='Ventisca', quilla=.5)
    p = T(0, -.12, .02); esc(m, nomM, p, nom); m.loft([ovalo(T(0, y, z), X, Y, a*k, b*k, c*k, n=10, p=2.3, fase=.5) for z, y, a, b, c in ((-.02, -.18, .13, .035, .05), (.14, -.20, .145, .035, .065), (.38, -.21, .115, .028, .055), (.60, -.215, .085, .025, .045), (.70, -.215, .045, .015, .025))], cq, 'Ventisca', jit=.03)
    for sg in (1, -1):
        for x, z, L, w in ((.066, .62, .110, .020), (.090, .50, .050, .015), (.105, .38, .056, .016), (.118, .26, .050, .015)): luz(m, T(sg*x, -.190, z), (0, 1, .05), L*k, w*k, w*k, U_, U_, arriba=Z, mat='Colmillo', quilla=1, perfil=((0, 1), (.5, .72), (1, 0)))
    for i in range(7): x = -.09 + .03*i; m.mechon(T(x, -.24, .55 - .05*abs(i - 3)), (x*2, -1, -.9), az.uniform(.18, .30)*k, .045*k, .025*k, D2, D0, arriba=Z, mat='Ventisca', quilla=.5)

def efectos(m):
    az = random.Random(55); o = O_; g = math.pi*(3 - math.sqrt(5))
    for i in range(12): esc(m, f'Polvo{i}'); polvareda_n(m, o, .150, az)
    for i in range(5): esc(m, f'HumoC{i}'); polvareda_n(m, o, .070, az, n=6, a=rgb('#eef2f8'), b=rgb('#b9c3d3'))
    for nom, R_, n_ in (('Choque', .56, 14), ('ChoqueV', .90, 20)):                                                    # choques: astillas de hielo alrededor de un corazón blanco
        esc(m, nom); bola(m, o, R_*.20, U_, 'Brillo', n=9, jit=0)
        for k in range(n_): y = 1 - 2*(k + .5)/n_; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*k), y, h*math.sin(g*k)); L = R_*(.55 + .45*((k*7) % 5)/4); luz(m, o + d*R_*.12, d, L, R_*.085, R_*.085, U_, U_, arriba=marco(d, V(.3, .8, .5))[1], mat=('Brillo', 'Tajo', 'Luna')[k % 3], quilla=1, perfil=((0, .7), (.25, 1), (1, 0)))
    for i in range(4): esc(m, f'Destello{i}'); destello(m, o, .20, ('Brillo', 'Tajo'))
    for i in range(14): esc(m, f'Esquirla{i}'); luz(m, o - Z*.09, Z, .20*az.uniform(.7, 1.3), .019, .019, U_, U_, arriba=Y, mat=('Tajo', 'Brillo', 'Luna')[i % 3], quilla=1, perfil=((0, .2), (.35, 1), (1, 0)))
    for i in range(10): esc(m, f'Chisp{i}'); luz(m, o - Z*.07, Z, .16*az.uniform(.7, 1.3), .013, .013, U_, U_, arriba=Y, mat=('Chispa', 'Sol', 'Fuego')[i % 3], quilla=1, perfil=((0, .2), (.35, 1), (1, 0)))
    for i in range(14): esc(m, f"Copo{i}"); copo(m, o, .060*az.uniform(.8, 1.5))
    w = lambda r, y, K=56: np.array([o + V(math.sin(2*math.pi*k/K)*r, y, math.cos(2*math.pi*k/K)*r) for k in range(K)])
    esc(m, 'Onda'); m.loft([w(1.0, 0), w(.985, .045), w(.945, 0)], U_, 'Brillo', (False, False), jit=0, jit_p=0); m.loft([w(.935, 0), w(.925, .030), w(.890, 0)], U_, 'Tajo', (False, False), jit=0, jit_p=0)
    for k in range(28): a = 2*math.pi*k/28; d = V(math.sin(a), 0, math.cos(a)); luz(m, o + d*1.0 + Y*.012, d, .20 if k % 2 else .11, .034, .016, U_, U_, arriba=Y, mat='Tajo', quilla=.6, perfil=((0, 1), (1, 0)))
    esc(m, 'OndaP')
    for k in range(22): a = 2*math.pi*k/22; d = V(math.sin(a), 0, math.cos(a)); bola(m, o + d*(1.0 + .06*(k % 3)) + Y*.04, (.14, .10 + .05*(k % 2), .12), D0 if k % 2 else D1, 'Nieve', n=7, jit=.03)
    esc(m, 'Grieta')
    for k in range(9):
        a = 2*math.pi*(k + az.uniform(-.25, .25))/9; p = o + V(0, .012, 0); L = az.uniform(.6, 1.15); P = [p]
        for s_ in range(5): a += az.uniform(-.38, .38); p = p + V(math.sin(a), 0, math.cos(a))*L/5; P.append(p)
        m.tubo(P, [.048, .042, .034, .025, .015, .001], rgb('#22304e'), 'Pelo', n=4, aplana=.25, jit=0); m.tubo([x + Y*.006 for x in P[:5]], [.018, .016, .012, .008, .001], U_, 'Tajo', n=4, aplana=.3, jit=0)
    for i in range(3):                                                                                                # zeta
        esc(m, f'Zeta{i}'); [m.caja(o + V(0, y, 0), X, Y, Z, (.080, .017, .016), U_, 'Brillo', b=.3, jit=0) for y in (.075, -.075)]; dz = uni(V(.12, .14, 0)); m.caja(o, dz, np.cross(Z, dz), Z, (.092, .017, .014), U_, 'Brillo', b=.3, jit=0)
    esc(m, 'Admira'); m.loft([ovalo(o + Y*y, X, Z, r, r, n=8, p=2.3, fase=.5) for y, r in ((-.05, .030), (-.03, .046), (.24, .070), (.27, .052))], U_, 'Alerta', jit=0); bola(m, o - Y*.135, .048, U_, 'Alerta', n=8, jit=0)
    for i in range(3): esc(m, f'Toc{i}'); m.tubo([o + V(math.sin(a)*.12, math.cos(a)*.12, 0) for a in np.linspace(-.75, .75, 9)], [.004, .012, .017, .020, .021, .020, .017, .012, .004], U_, 'Brillo', n=5, jit=0)
    for i in range(3): esc(m, f'Corazon{i}'); placas.placa(m, plano(o, X, Y, Z), [(x*.075, y*.075) for x, y in CORAZON], du=.05, dv=.05, grosor=.030, alza=.015, col=U_, mat='Alerta')
    esc(m, 'Gota'); m.loft([ovalo(o + Y*y, X, Z, a, a, n=8) for y, a in ((-.030, .004), (-.020, .020), (.002, .024), (.024, .012), (.046, .001))], rgb('#e8fbff'), 'Brillo', jit=0)
    for i in range(5):                                                                                                # mareado: tres chanchitos muertos de la risa y dos estrellas
        esc(m, f'Vuelta{i}')
        if i % 2: estrella(m, o, .095, .032, U_, 'Sol', 5, .45); continue
        C1, C2 = rgb('#ffb3b8'), rgb('#f08c98'); bola(m, o, (.088, .082, .086), C1, 'Piel', n=11, jit=.02); m.loft([ovalo(o + V(0, -.008, z), X, Y, a, b, n=9, p=2.3) for z, a, b in ((.070, .040, .032), (.098, .038, .030), (.101, .030, .024))], C2, 'Piel', jit=.02)
        for e in (1, -1): m.gema(o + V(e*.014, -.008, .103), Z, .0075, .003, rgb('#8a2a40'), 'Pelo', n=6); m.tubo([o + V(e*.036 + x, .030 + .012*(1 - (x/.014)**2), .076) for x in (-.014, -.007, 0, .007, .014)], [.002, .004, .005, .004, .002], U2, 'Pelo', n=4); m.mechon(o + V(e*.046, .064, .008), uni(V(e*.5, 1, .35)), .058, .026, .010, C1, C2, arriba=Z, mat='Piel', quilla=.6)
        T_ = (S1, W2, B1)[i//2]; m.loft([ovalo(o + Y*y, X, Z, a, a, n=8, fase=.5) for y, a in ((.070, .060), (.082, .060), (.086, .042), (.128, .034), (.130, .010))], T_, 'Pelo', jit=.05)                 # cada uno con el sombrero de su casa
    for i in range(7):                                                                                                # marcas en el suelo: aro rojo con la pata de lobo adentro
        esc(m, f'Marca{i}'); m.loft([w(.50, 0, 28), w(.50, .012, 28), w(.455, .012, 28), w(.455, 0, 28)], U_, 'Alerta', (False, False), jit=0, jit_p=0); huella(m, lambda x, y: (o + V(-x, .008, y), Y), .42)
    esc(m, 'MarcaL')                                                                                                   # la franja por donde va a correr el hielo: de largo 1 hacia +Z
    for x in (.5, -.5): m.caja(o + V(x, .008, .5), X, Y, Z, (.030, .008, .5), U_, 'Alerta', b=.2, jit=0)
    for z in (0, 1): m.caja(o + V(0, .008, z), X, Y, Z, (.53, .008, .006), U_, 'Alerta', b=.2, jit=0)
    for i, (r0, r1) in enumerate(TRAMOS):                                                                             # el abanico del soplido: tres tramos, con ondas que van para afuera
        esc(m, f'MarcaV{i}'); dd = lambda a: V(math.sin(a), 0, math.cos(a)); y8 = V(0, .008, 0)
        for e in (1, -1): d = dd(e*ABANICO); m.caja(o + d*(r0 + r1)/2 + y8, V(d[2], 0, -d[0]), Y, d, (.040, .008, (r1 - r0)/2 - .02), U_, 'Alerta', b=.2, jit=0)
        m.tubo([o + dd(a)*r1 + y8 for a in np.linspace(-ABANICO, ABANICO, 19)], [.046]*19, U_, 'Alerta', n=4, aplana=.25, jit=0)
        for k in range(3): r = mz(r0, r1, (k + .75)/3.3); w_ = ABANICO*(.62 - .10*k); m.tubo([o + dd(a)*(r - .16*(1 - math.cos(a/w_*1.1))) + y8 for a in np.linspace(-w_, w_, 13)], [.002] + [.040*math.sin(math.pi*j/12)**.6 + .002 for j in range(1, 12)] + [.002], U_, 'Alerta', n=4, aplana=.3, jit=0)
    # piedras de la panza
    for i in range(5):
        esc(m, f'Piedra{i}'); r = .150*az.uniform(.88, 1.14); q = [az.uniform(.82, 1.10) for _ in range(9)]; m.loft([np.array([o + V(math.cos(2*math.pi*k/9)*r*f*q[k], y*r, math.sin(2*math.pi*k/9)*r*f*q[(k + 2) % 9]) for k in range(9)]) for y, f in ((-.82, .45), (-.45, .90), (.05, 1.02), (.52, .82), (.84, .40))], lambda u, k, c, n: mz(rgb('#6d7688'), rgb('#aeb6c4'), min(1, max(0, .5 + .5*n[1]))), 'Pelo', jit=.07)
    for i in range(8): esc(m, f'Astilla{i}'); m.mechon(o - Z*.10, Z, .22*az.uniform(.7, 1.2), .030, .014, W0, W1, arriba=Y, quilla=.6, perfil=((0, .5), (.4, 1), (1, .1)))
    # la paja de su hombrera, que se le vuela cuando le pegan
    for i in range(7): esc(m, f'Paja{i}'); [m.mechon(o + V(az.uniform(-.04, .04), az.uniform(-.04, .04), -.12), uni(V(az.uniform(-.35, .35), az.uniform(-.35, .35), 1)), az.uniform(.26, .42), .019, .010, S2, S0, arriba=Y, quilla=.5) for _ in range(4)]
    esc(m, 'Ladrillo0'); m.caja(o, X, Y, Z, (.150, .066, .075), B0, 'Pelo', b=.2, jit=.05); m.caja(o - Y*.066, X, Y, Z, (.120, .012, .055), MO, 'Pelo', b=.3, jit=.05)                         # el que tenía entre los dientes
    # el soplido: de largo 1 hacia +Z, con cintas que se enroscan
    for i in range(3):
        esc(m, f'Soplo{i}'); q3 = lambda z, r, n=16: np.array([o + Z*z + (X*math.cos(a) + Y*math.sin(a))*r for a in (2*math.pi*(k + .5)/n for k in range(n))]); R0 = lambda z: .045 + .40*z**.85
        if i < 2: m.loft([q3(z, R0(z)*(1.0, .62)[i]) for z in (0, .12, .30, .55, .80, 1.0)], U_, 'Viento', (False, False), jit=0, jit_p=0)
        for k in range(4):
            f0 = 2*math.pi*k/4 + i; z0, z1 = .02 + .06*k, .80 + .06*k; P = []
            for s in np.linspace(0, 1, 22): z = mz(z0, z1, s); a = f0 + 6.5*z; P.append(o + Z*z + (X*math.cos(a) + Y*math.sin(a))*R0(z)*(.95 if k % 2 else .66))
            m.tubo(P, [.002 + (.026 + .016*(k % 2))*math.sin(math.pi*j/21)**.7*(.35 + .9*j/21) for j in range(22)], U_, ('Brillo', 'Tajo', 'Luna', 'Tajo')[k], n=4, jit=0)
    for i in range(3):                                                                                                # la ráfaga del «¡soplaré!»: un abanico ancho hecho de rayas finas, para que se vea al que está adentro
        esc(m, f'Rafaga{i}'); R0 = lambda z: .055 + .42*z**.90
        fin = (1.0, .84, .66)[i]; m.loft([np.array([o + Z*z*fin + (X*math.cos(a) + Y*math.sin(a))*max(.004, R0(z*fin)*(1.0, .78, .56)[i]*(1 if z < .72 else math.sqrt(max(0, 1 - ((z - .72)/.28)**2))**.8)) for a in (2*math.pi*(k + .5)/16 for k in range(16))]) for z in (0, .12, .30, .52, .72, .84, .93, .98, 1.0)], U_, 'Viento', (False, False), jit=0, jit_p=0)      # tres velos, uno adentro del otro y redondeados: se va perdiendo de a poco
        for k in range(11 if i < 2 else 13):
            z0 = az.uniform(.02, .55) if k % 3 else az.uniform(.02, .12); L = az.uniform(.26, .46); f0 = az.uniform(0, 2*math.pi); q = (.96, .62, .80)[i]*az.uniform(.75, 1.0); gi = (2.3, -2.0, .35)[i]*az.uniform(.8, 1.2); P = [o + Z*mz(z0, min(1.0, z0 + L), s) + (X*math.cos(f0 + gi*s) + Y*math.sin(f0 + gi*s))*R0(mz(z0, min(1.0, z0 + L), s))*q for s in np.linspace(0, 1, 13)]; w_ = az.uniform(.0070, .0135)
            m.tubo(P, [.0008 + w_*math.sin(math.pi*(j/12)**.75)**.8 for j in range(13)], U_, ('Brillo', 'Tajo', 'Luna')[k % 3], n=4, jit=0)
    for i in range(5):                                                                                                # aros de viento que viajan por el soplido
        esc(m, f'Aro{i}')
        for k in range(3): a0 = 2*math.pi*k/3; m.tubo([o + V(math.cos(a)*r, math.sin(a)*r, .10*(a - a0)) for a, r in ((a0 + 1.75*s, .50 - .10*s) for s in np.linspace(0, 1, 12))], [.003 + .036*math.sin(math.pi*j/11)**.7 for j in range(12)], U_, ('Brillo', 'Tajo', 'Luna')[k], n=4, jit=0)
    # la cabeza de lobo de nieve, la manada y las fauces
    lobo_nieve(m, 'CabezaV', 'QuijadaV', o, 1.0, az, melena=1.35, mirada=True)
    for i in range(5): lobo_nieve(m, f'Manada{i}', f'ManadaQ{i}', o, .62, az, melena=.75, cuerpo=True)
    fauces(m, o)
    # la luna del aullido
    esc(m, 'LunaG'); m.loft([np.array([o + V(math.cos(a)*r, math.sin(a)*r, z) for a in np.linspace(0, 2*math.pi, 41)[:-1]]) for r, z in ((1.0, 0), (.985, .02), (.6, .05), (.1, .06))], U_, 'LunaC', jit=0, jit_p=0)
    for x, y, r in ((-.40, .34, .19), (.34, .36, .13), (.13, -.46, .22), (-.47, -.29, .12), (.55, -.08, .14), (-.06, .69, .10)): disco(m, o + V(x, y, .058), Z, r, .005, U_, 'Crater', n=13)
    for r in (1.22, 1.50): m.loft([np.array([o + V(math.cos(a)*q, math.sin(a)*q, -.06) for a in np.linspace(0, 2*math.pi, 41)[:-1]]) for q in (r, .3)], U_, 'Viento', (False, True), jit=0, jit_p=0)
    # la furia: brasas en los ojos y jirones de viento
    for l, sg in (('D', 1), ('I', -1)):
        c0, n, s, u, R = EJE_OJO[l]; q = c0 + n*(R + .030); esc(m, 'Brasa' + l, q, 'Cabeza'); m.gema(q, n, .075, .022, U_, 'Fuego', n=9, arriba=u, aplana=.60, jit=0); m.gema(q + n*.012, n, .042, .018, U_, 'Sol', n=8, arriba=u, aplana=.60, jit=0)
        for k, (a, L, w_) in enumerate(((.35, .34, .032), (.70, .24, .024), (.05, .22, .020))): lengua(m, q, uni(V(sg*1.0, a, -.55)), L, w_, U_, 'Fuego', onda=.14, fase=k*2.0 + sg, lado=Y)
    for i in range(6): esc(m, f'Aura{i}'); [m.tubo([o + V(math.cos(a0 + 2.2*s)*(.52 - .16*s), .85*s, math.sin(a0 + 2.2*s)*(.52 - .16*s)) for s in np.linspace(0, 1, 12)], [.002 + .024*math.sin(math.pi*j/11)**.7 for j in range(12)], U_, mt, n=4, jit=0) for a0, mt in ((0, 'Brillo'), (2.1, 'Tajo'), (4.2, 'Luna'))]
    colmillos(m, o)
    libro(m, az)
    esc(m, 'Manta')                                                                                                   # el paño de la canasta
    M_ = [[(o + V((i - 5)/5*.48, .015*math.sin(i*1.7 + j), (j - 5)/5*.48), Y) for i in range(11)] for j in range(11)]; tela(m, M_, .012, lambda u, v, c, n: R1 if (int(u*10) + int(v*10)) % 2 else P0)

def polvareda_n(m, c, r, az, n=8, a=None, b=None):
    a, b = D0 if a is None else a, D2 if b is None else b; co = lambda u, k, cc, nn: mz(b, a, .5 + .5*nn[1]); bola(m, c, r*.66, co, 'Nieve', n=8, filas=(-.92, -.45, .45, .92), jit=.02); g = math.pi*(3 - math.sqrt(5)); f = az.uniform(0, 6)
    for k in range(n): y = 1 - 2*(k + .5)/n; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*k + f), y*.85, h*math.sin(g*k + f)); bola(m, c + d*r*.60, r*az.uniform(.40, .58), co, 'Nieve', n=7, eje=d, filas=(-.85, -.1, .60, .95), jit=.02)

HI = [rgb(c) for c in ('#16386e', '#2f74bd', '#7cc3f0', '#d8f2ff')]                                                   # hielo, de lo hondo al filo
def hielo(m, b, d, L, r, g=(0, 0, 0), az=None, n=6, romo=.0):
    """Colmillo de hielo: nace en b, sale hacia d y se dobla con g*u². Cada cara tiene su tono, sin luz propia: así se lee como hielo y no como papel."""
    b, d, g = np.asarray(b, float), uni(d), np.asarray(g, float); f0 = az.uniform(0, 1); t = [az.uniform(-.20, .20) for _ in range(n)]; lz = uni(V(-.45, .55, .70)); S0 = marco(d, Z)[0]; secs = []
    for u, f in ((-.04, .92), (.10, 1.0), (.38, .80), (.66, .50), (.88, .20), (1.0, .012 + romo)): e = uni(d + 2*g*u); S = uni(S0 - e*np.dot(S0, e)); N = cruz(e, S); secs.append(np.array([b + (d*u + g*u*u)*L + (S*math.cos(a)*1.0 + N*math.sin(a)*1.12)*r*f for a in (2*math.pi*(k + f0)/n for k in range(n))]))
    def co(u, k, c, nn): q = min(1, max(0, .46 + .40*float(np.dot(nn, lz)) + .30*u + t[k % n])); return mz(HI[0], HI[1], q/.34) if q < .34 else mz(HI[1], HI[2], (q - .34)/.36) if q < .70 else mz(HI[2], HI[3], (q - .70)/.30)
    m.loft(secs, co, 'Hielo', jit=.02, jit_p=.03)

def colmillos(m, o):
    """La fila que corre por el suelo: pares de colmillos que se doblan hacia adentro, como una boca que se abre en la nieve. El último par es el más grande y se cierra sobre el rival."""
    az = random.Random(77)
    for i, (z, h) in enumerate(FILA):
        esc(m, f'Colm{i}'); fin = i == len(FILA) - 1; w = .30 + .20*h if not fin else .70
        for sg in (1, -1):
            k = h*az.uniform(.90, 1.08)*(1.0 if (i + (sg > 0)) % 2 else .86) if not fin else h; hielo(m, o + V(sg*w, -.02, az.uniform(-.05, .05)), (sg*.24, 1, .16), k, .105 + .070*h, (-sg*(.30 + (.12 if fin else 0)), 0, .05), az)
            for e, q in ((-.17, .52), (.16, .40)): hielo(m, o + V(sg*(w + .10*az.random()), -.02, e - .02), (sg*.45, 1, e*1.6), k*q*az.uniform(.85, 1.15), .055 + .042*h, (-sg*.22, 0, 0), az, 5)
            hielo(m, o + V(sg*(w + .16 + .05*h), -.02, .04), (sg*1.0, .75, .2), k*.34, .050 + .036*h, (0, .15, 0), az, 5)
            for e in (-.12, .10): bola(m, o + V(sg*(w + .06), .015, e), (.13 + .05*h, .055 + .02*h, .11 + .03*h), D0 if e > 0 else D1, 'Nieve', n=8, jit=.03)
        if fin:                                                                                                       # y dos más por delante y por detrás: lo encierran
            for sz in (1, -1): hielo(m, o + V(.06*sz, -.02, sz*.62), (0, 1, sz*.30), h*.62, .20, (0, 0, -sz*.34), az); hielo(m, o + V(-.22*sz, -.02, sz*.55), (-sz*.3, 1, sz*.42), h*.40, .13, (0, 0, -sz*.20), az, 5)
        m.tubo([o + V(-w*.9, .012, -.12), o + V(-w*.3, .012, .03), o + V(w*.35, .012, -.05), o + V(w*.9, .012, .10)], [.004, .024, .022, .004], U_, 'Tajo', n=4, aplana=.3, jit=0)
    esc(m, 'GrietaL'); P = [o + V((.055 + .03*(k % 3))*(-1)**k*(1 if 0 < k < 16 else 0), .012, k/16) for k in range(17)]                       # la grieta que se abre a lo largo, de 1 hacia +Z
    m.tubo(P, [.020] + [.115 + .03*(k % 2) for k in range(15)] + [.01], rgb('#12244a'), 'Pelo', n=4, aplana=.10, jit=0); m.tubo([q + Y*.012 for q in P], [.008] + [.036 + .012*(k % 2) for k in range(15)] + [.002], U_, 'Tajo', n=4, aplana=.25, jit=0)
    for i in range(14): esc(m, f'Trozo{i}'); L = .30*az.uniform(.65, 1.45); hielo(m, o - Z*L*.5, Z, L, L*.24, (az.uniform(-.2, .2), 0, 0), az, 5, .25)                                                                   # los pedazos, cuando revienta (y lo que se lleva el viento)
    # la escarcha del filo: va pegada al hacha
    from lobo_feroz import EJES; from lobo_feroz_trofeos import FILO_H; from placas import linea; H = EJES['HachaH']; c0 = H(.42, 0); F = np.array(linea(FILO_H, n=3)); esc(m, 'Escarcha', c0, 'Hacha')
    for k in range(1, len(F) - 1): t_ = uni(np.append(F[k + 1] - F[k - 1], 0)); fu = V(-t_[1], t_[0], 0); fu = fu if fu[0] > 0 else -fu; b = H(*(F[k] - fu[:2]*.055)); d = uni(H(*(F[k] + fu[:2])) - H(*F[k])); [hielo(m, b + s*.012*uni(cruz(d, H(.4, 1) - H(.4, 0))), d + az.uniform(-.25, .25)*uni(H(.4, 1) - H(.4, 0)) + s*.22*uni(cruz(d, H(.4, 1) - H(.4, 0))), (.21 if k % 2 else .13)*az.uniform(.85, 1.2), .036, (0, 0, 0), az, 5) for s in (1, -1)]
    for s in (1, -1): m.tubo([H(q[0] - .10, q[1]*.92, s*.030) for q in F], [.004] + [.014]*(len(F) - 2) + [.004], U_, 'Luna', n=4, jit=0)

def fauces(m, o):
    """Mandíbula de arriba y de abajo, de colmillos de luz. Se abren y se cierran girando sobre la bisagra de atrás. Miran a +Z."""
    b = o - Z*.55
    for sg, nom, n_ in ((1, 'FauceA', 13), (-1, 'FauceB', 11)):
        esc(m, nom, b); R_ = lambda a, f=1.0: b + V(math.sin(a)*.58*f, 0, .30 + math.cos(a)*.98*f); A = np.linspace(-1.75, 1.75, 25); m.tubo([R_(a) + Y*sg*.05 for a in A], [.012] + [.046]*23 + [.012], U_, 'Luna', n=6, jit=0); m.tubo([R_(a, .93) + Y*sg*.10 for a in A], [.008] + [.026]*23 + [.008], U_, 'Tajo', n=5, jit=0)
        m.loft([np.array([R_(a, f) + Y*sg*h for a in A]) for f, h in ((1.0, .05), (.86, .30), (.50, .46), (.06, .50))], U_, 'Viento', (False, True), jit=0, jit_p=0)
        for k in range(n_): a = -1.62 + 3.24*k/(n_ - 1); L = (.50 if abs(abs(a) - .54) < .14 else .24 if abs(a) < .4 else .30)*(1.0 if sg > 0 else .86); luz(m, R_(a) + Y*sg*.03, (0, -sg, .10), L, L*.17 + .018, L*.17 + .018, U_, U_, arriba=uni(R_(a) - b), mat='Colmillo', quilla=1, perfil=((0, 1), (.45, .78), (.8, .36), (1, 0)))
        if sg > 0:
            for e in (1, -1): m.gema(b + V(e*.24, .52, .74), uni(V(e*.4, .5, 1)), .115, .030, U_, 'Luna', n=8, arriba=V(-e*.6, 1, 0), aplana=.5, jit=0); luz(m, b + V(e*.26, .46, .18), uni(V(e*.45, 1, -.45)), .52, .13, .05, U_, U_, arriba=(0, .3, 1), mat='Tajo', quilla=.6, perfil=((0, .8), (.3, 1), (.7, .5), (1, 0)))

LB = dict(w=1.20, h=.86, g=.085)
def libro(m, az):
    """Libro de cuentos: acostado y abierto, el lomo a lo largo de Z. LibroA queda a +x y LibroB a -x, que gira sobre el lomo para cerrarse."""
    w, h, g = LB['w'], LB['h'], LB['g']; o = V(0, .05, 0); T1, T2 = rgb('#a3202c'), rgb('#6d1220'); PG, PG2 = rgb('#fff6df'), rgb('#e6d4ae')
    for sg, nom in ((1, 'LibroA'), (-1, 'LibroB')):
        esc(m, nom, o); m.caja(o + V(sg*w*.5, -.012, 0), X, Y, Z, (w*.5 + .03, .024, h + .05), lambda u, k, c, n: T1, 'Pelo', b=.4, jit=.03); [m.caja(o + V(sg*x, -.012, z), X, Y, Z, (.075, .030, .075), O1, 'Metal', b=.35) for x in (w - .02,) for z in (h - .02, -h + .02)]
        P = [(0, .0), (.10, g*1.1), (.40, g*1.25), (.80, g), (w - .05, g*.72), (w - .05, .004), (0, .004)]; m.loft([np.array([o + V(sg*x, y, z) for x, y in P]) for z in (-h, -h*.5, 0, h*.5, h)], lambda u, k, c, n: PG if n[1] > .4 else PG2, 'Pelo', jit=.025)
        for j in range(5): m.tubo([o + V(sg*(w - .046), .010 + j*.011, z) for z in (-h, h)], [.0022]*2, rgb('#c9b184'), 'Pelo', n=3)
        y_ = lambda x: float(np.interp(x, [q[0] for q in P[:5]], [q[1] for q in P[:5]])) + .004; f = lambda x, z, sg=sg: (o + V(sg*x, y_(x), -z), Y)
        for j in range(7):
            z = .62 - .185*j; L = (.36, .40, .38, .40, .34, .39, .22)[j]
            if sg < 0 and j < 4: continue
            placas.placa(m, f, region([(.60 - L, z - .020), (.60 + L, z - .020), (.60 + L, z + .020), (.60 - L, z + .020)] if sg > 0 or True else []), du=.2, dv=.5, grosor=.003, alza=.001, col=rgb('#8a765a'), mat='Pelo', cara_interior=False)
        if sg < 0:                                                                                                     # el dibujo: él, con la luna atrás
            from lobo_feroz_ropa import LOBO_AULLA; from shapely.geometry import Polygon, Point
            c = (.60, .36); ci = lambda r: [(c[0] + r*math.cos(a), c[1] + r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 23)[:-1]]; placas.placa(m, f, region(ci(.33)), du=.2, dv=.2, grosor=.003, alza=.001, col=rgb('#ffd98a'), mat='Pelo', cara_interior=False); q = Polygon([(-a*.32, b*.32) for a, b in LOBO_AULLA]).buffer(0).intersection(Point(0, 0).buffer(.325)); q = max(q.geoms, key=lambda s: s.area) if q.geom_type != 'Polygon' else q; placas.placa(m, f, region([(c[0] + a, c[1] + b) for a, b in q.exterior.coords[:-1]]), du=.2, dv=.2, grosor=.003, alza=.004, col=F5, mat='Pelo', cara_interior=False)
        # tapa de afuera: título en oro (se ve cuando está cerrado)
        fo = lambda x, z, sg=sg: (o + V(sg*x, -.037, z), -Y)
        if sg < 0: placas.placa(m, fo, [(.10, -.72), (1.10, -.72), (1.10, .72), (.10, .72)], huecos=[[(.15, -.67), (1.05, -.67), (1.05, .67), (.15, .67)]], du=.5, dv=.5, grosor=.006, alza=.004, col=O1, mat='Metal', cara_interior=False); huella(m, lambda x, y: fo(.60 + x, y), .62, 'Metal', .006)
    m.en('LibroA'); m.tubo([o + V(0, -.02, z) for z in (-h - .05, 0, h + .05)], [.045]*3, T2, 'Pelo', n=8)
    for i in range(3): esc(m, f'Pagina{i}', o + Y*.05); M_ = [[(o + V(x*(w - .08), .05 + .10*math.sin(math.pi*x), z), Y) for z in (-h*.98, -h*.3, h*.3, h*.98)] for x in np.linspace(0, 1, 7)]; tela(m, M_, .006, PG, jit=.02)
    for i, (x, z, k) in enumerate(((.72, -.52, .95), (-.78, -.46, 1.15), (.92, .10, .70), (-.98, .14, .78))):          # pinos de cartón que se levantan
        p = o + V(x, .09, z); esc(m, f'Pop{i}', p); L = [(-.05, 0), (.05, 0), (.05, .12), (.30, .12), (.13, .36), (.23, .36), (.09, .60), (.16, .60), (0, .92), (-.16, .60), (-.09, .60), (-.23, .36), (-.13, .36), (-.30, .12), (-.05, .12)]
        for a in (0, math.pi/2): d = V(math.cos(a), 0, math.sin(a)); placas.placa(m, plano(p, d, Y, np.cross(d, Y)), [(q*k, y*k) for q, y in L], du=.3, dv=.3, grosor=.016, alza=.008, col=lambda u, v, c, n, dd: rgb('#2f6b52') if dd > .022 else rgb('#8fc7a4'), mat='Pelo')
    p = o + V(0, .09, -.70); esc(m, 'PopLuna', p); disco(m, p + Y*1.25, Z, .46, .012, rgb('#ffe9ac'), 'Pelo', n=22, col_canto=rgb('#d9a94c')); m.tubo([p, p + Y*.82], [.014, .012], rgb('#d9a94c'), n=4)
    esc(m, 'Hoja'); M_ = [[(o*0 + O_ + V((i - 2)/2*.42, .02*math.sin(i*2 + j), (j - 2)/2*.60), Y) for i in range(5)] for j in range(5)]; tela(m, M_, .006, PG, jit=.03); [m.tubo([O_ + V(-.30, .034, z), O_ + V(.30*(1 if z < .4 else .2), .034, z)], [.010]*2, rgb('#8a765a'), n=4) for z in (-.40, -.24, -.08, .08, .24, .40)]
    esc(m, 'HojaB'); bola(m, O_, .22, PG, n=8, jit=.10)
