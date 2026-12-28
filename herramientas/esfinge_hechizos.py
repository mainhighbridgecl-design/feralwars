"""Los quince hechizos del Esfinge jugable y el tiro del bastón: las piezas y cómo se mueven. Lo usan el juego (efectos.glb) y la película: los dos ven lo mismo.

    python3 herramientas/esfinge_hechizos.py            # escribe efectos.glb con una animación por hechizo

Medidas en bloques, con el mago en el origen mirando hacia +Z. Conservan los tamaños, los alcances y los tiempos de juego/datos/habilidades.json; cambia el dibujo:
cristales, llamas y rayos de caras planas, que nacen de él, del suelo o del cielo. Nada aparece porque sí.
Cada hechizo es una función f(t, C) -> lista de (malla, número, lugar, giro, escala), con t desde que empieza el gesto y C = de dónde sale y a quién le pega.
"""
import json, math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from bipedo import rx, ry, rz, lleva, suave, I3
from raton_ladron_huesos import campana, ps, tramo
from raton_ladron import bola, aro
import esfinge_magia as M
X, Y, Z, B, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(1, 1, 1), 2*math.pi
G_ = 9.8

# ------------------------------------------------------------------------------ las mallas
def materiales(m):
    f = lambda n, c, e, k=.05: m.material(n, (k, k, k), emis=c, fuerza=e, rug=.5)
    f('Fuego', (1.0, .13, .010), 1.20); f('Chispa', (1.0, .36, .030), 1.35); f('Sol', (1.0, .72, .22), 1.5); f('Rojo', (.90, .05, .02), 1.0)
    f('Hielo', (.20, .66, 1.0), 1.05); f('HieloLuz', (.66, .94, 1.0), 1.25); m.material('Escarcha', (.62, .62, .62), emis=(.015, .06, .11), fuerza=1.0, rug=.15); m.material('Nieve', (.80, .84, .90), emis=(.05, .10, .16), fuerza=1.0, rug=.9)
    f('Rayo', (1.0, .84, .20), 1.5); f('RayoLuz', (1.0, .98, .86), 1.8); f('Azul', (.16, .42, 1.0), 1.3); f('AzulLuz', (.56, .82, 1.0), 1.6); f('Violeta', (.50, .16, 1.0), 1.25); f('Rosa', (1.0, .14, .52), 1.25); f('RosaLuz', (1.0, .62, .84), 1.5)
    m.material('Roca', (.42, .42, .42), rug=.95); m.material('Humo', (.40, .40, .40), emis=(.075, .058, .092), fuerza=1.0, rug=1.0); m.material('NubeN', (.44, .44, .44), emis=(.016, .016, .034), fuerza=1.0, rug=1.0)
    m.material('Quemado', (0, 0, 0), emis=(.030, .014, .012), fuerza=1.0, alfa=.62); m.material('VeloH', (0, 0, 0), emis=(.42, .78, 1.0), fuerza=.95, alfa=.34); m.material('Bruma', (0, 0, 0), emis=(.46, .66, .86), fuerza=.80, alfa=.085)
    for n, c, e in (('HazF', (1.0, .30, .05), .34), ('HazH', (.22, .62, 1.0), .28), ('HazR', (1.0, .84, .34), .34), ('HazV', (.50, .20, 1.0), .34), ('Viento', (.40, .74, 1.0), .15)): m.material(n, (0, 0, 0), emis=c, fuerza=e, alfa=0.0)          # alfa 0: se suma
PF = ((0, .42), (.22, 1.0), (.52, .74), (.80, .34), (1, .004))
def lengua(m, p, d, L, w, dobla=V(0, 0, 0), arriba=Z, cols=('Sol', 'Chispa', 'Fuego'), n=5, ese=.10, fase=0.0):
    """Una llama en tres tramos: clara abajo, viva al medio y oscura en la punta, con una vuelta en S."""
    d = uni(d); s, k = marco(d, arriba); K = 10; f = lambda u: p + d*L*u + dobla*L*u*u + s*L*ese*math.sin(TAU*u*.85 + fase)*u; an = lambda u: w*float(np.interp(u, [q[0] for q in PF], [q[1] for q in PF])); se = lambda u: np.array([f(u) + (s*math.cos(a) + k*.62*math.sin(a))*an(u) for a in (TAU*(j + .5)/n for j in range(n))])
    for (a, b), mt in zip(((0, .16), (.16, .46), (.46, 1.0)), cols): m.loft([se(a + (b - a)*i/3) for i in range(4)], B, mt, (a == 0, False), jit=0, jit_p=0)
def disco(m, r, mat, sem=1, n=22, y=.012, irr=.18, col=B, h=.004):
    az = random.Random(sem); R_ = [r*(1 + az.uniform(-irr, irr)) for _ in range(n)]; an = lambda k, y_: np.array([V(math.cos(TAU*i/n)*R_[i]*k, y_, math.sin(TAU*i/n)*R_[i]*k) for i in range(n)]); m.loft([an(1, y), an(.86, y + h)], col, mat, (False, True), jit=0, jit_p=0)
def onda(m, r, w, mat, mat2, n=44, rom=11):
    """Un aro fino en el suelo con rombos: así se lee que se abre."""
    q = lambda k, y: [V(math.cos(TAU*i/n)*k, y, math.sin(TAU*i/n)*k) for i in range(n + 1)]; A, C, D = q(r - w, .010), q(r, .045), q(r + w*.6, .010)
    for i in range(n):
        for a, b in ((A, C), (C, D)): p = np.array([a[i], b[i], b[i + 1], a[i + 1]]); nn = m._normal(p); m.cara(p if nn[1] > 0 else p[::-1], nn if nn[1] > 0 else -nn, B, mat)
    for i in range(rom): t = TAU*i/rom; c = V(math.cos(t), 0, math.sin(t)); m.gema(c*(r - w*2.6) + Y*.03, c, w*1.1, w*2.2, B, mat2, n=4, aplana=.35)
def destello(m, mats, n=26, sem=1, L=(.55, 1.0), w=.040):
    az = random.Random(sem); g = math.pi*(3 - math.sqrt(5))
    for i in range(n): y = 1 - 2*(i + .5)/n; r = math.sqrt(1 - y*y); d = V(r*math.cos(g*i), y, r*math.sin(g*i)); m.mechon(d*.10, d, az.uniform(*L), w*az.uniform(.7, 1.3), w*.7, B, B, arriba=marco(d)[0], quilla=.8, mat=mats[i % len(mats)], perfil=((0, .5), (.25, 1), (1, 0)), jit=0, jit_p=0)
    bola(m, V(0, 0, 0), .17, B, mats[-1], n=8)
def haz(m, mat, h=1.0, r=1.0, n=28, r1=1.0):
    """Un cilindro de luz que se suma, por capas: más fuerte abajo."""
    K = 7
    for k in range(K):
        a, b = 0.0, h*(1 - k/K)**1.4 + .02
        for i in range(n): t0, t1 = TAU*i/n, TAU*(i + 1)/n; q = lambda t, y: V(math.cos(t)*r*(1 + (r1 - 1)*y/h), y, math.sin(t)*r*(1 + (r1 - 1)*y/h)); p = np.array([q(t0, a), q(t0, b), q(t1, b), q(t1, a)]); m.cara(p, V(math.cos(t0), 0, math.sin(t0)), B, mat)
def nube(m, mat, c0, c1, sem=3, n=15, rx_=1.0, ry_=.34):
    """Nubarrón: rizos redondos, chatos abajo y altos al medio. La panza oscura y la cresta clara, para que no parezca una roca."""
    az = random.Random(sem); n = int(n*1.3)
    for i in range(n):
        g = 2.39996*i + az.uniform(-.2, .2); q = math.sqrt((i + .5)/n); r = rx_*(.36 - .17*q)*az.uniform(.82, 1.18); y = az.uniform(.0, .30)*ry_*3*(1 - q)
        bola(m, V(math.cos(g)*q*rx_*.84, y, math.sin(g)*q*rx_*.58), (r, r*.84, r*.95), lambda u, k, c, nn, y=y: mz(c0, c1, min(1, max(0, .30 + .62*nn[1] + .55*y))), mat, n=11, jit=.012)
def roca(m, r, sem=1):
    az = random.Random(sem); an = [az.uniform(.80, 1.16) for _ in range(9)]; K = 6
    m.loft([np.array([V(math.cos(TAU*j/9)*r*k*an[j]*(1 + .10*math.sin(3*j + z*9)), math.sin(TAU*j/9)*r*k*an[(j + 3) % 9], z*r) for j in range(9)]) for z, k in ((-.96, .30), (-.62, .80), (-.14, 1.04), (.36, .96), (.74, .62), (.98, .22))], lambda u, k, c, n: mz(rgb('#3a2430'), rgb('#7a5148'), min(1, max(0, .4 + .5*n[1] + .2*((k*7) % 3 - 1)))), 'Roca', jit=.10, jit_p=.03)
    for i in range(7): t = TAU*i/7 + az.uniform(-.2, .2); P = [V(math.cos(t + .5*u)*r*k, math.sin(t + .5*u)*r*k, z*r) for u, z, k in ((0, -.5, .92), (.3, -.1, 1.07), (.7, .3, 1.03), (1, .7, .72))]; m.tubo(P, [.02*r/.4, .045*r/.4, .040*r/.4, .015*r/.4], B, ('Chispa', 'Sol')[i % 2], n=4, jit=0)
def mallas():
    m = Modelo('Hechizos', 9); materiales(m); p = lambda n: m.pieza(n, (0, 0, 0)); az = random.Random(4); O = V(0, 0, 0)
    for k in range(3): p(f'Llama{k}'); q = (0, .9, 2.0)[k]; lengua(m, O, V(.04*(k - 1), 1, .05), 1.0, .150, V(.10*(k - 1), 0, 0), fase=q); lengua(m, V(.10, 0, .02), V(.34, 1, .12), .62, .095, V(-.20, .1, 0), fase=q + 1); lengua(m, V(-.10, 0, -.02), V(-.32, 1, -.10), .50 + .08*k, .085, V(.22, .1, 0), fase=q + 2); lengua(m, V(.01, 0, .09), V(.02, 1, .34), .42, .070, V(0, .1, -.2), arriba=X, fase=q)
    for k, mt in enumerate(('Chispa', 'Sol', 'Fuego')): p(f'Brasa{k}'); m.gema(O, Y, .034, .050, B, mt, n=4)
    p('Humo0')                                                                                                          # humo de bolitas suaves: abajo lo pinta el fuego, arriba se aclara. Pocas y grandes parecían piedras
    for i in range(15):
        y = az.uniform(-.42, .62); k = 1 - .55*abs(y - .05); g = 2.4*i; c0 = V(math.cos(g)*.52*k*math.sqrt((i + .5)/15)*1.25, y, math.sin(g)*.52*k*math.sqrt((i + .5)/15)*1.25)
        bola(m, c0, az.uniform(.20, .31)*(1.15 - .3*max(0, y)), lambda u, q, c, n: mz(mz(rgb('#e0703a'), rgb('#77617c'), min(1, max(0, (float(c[1]) + .62)/.42))), rgb('#cdc6d8'), min(1, max(0, .15 + .62*(float(c[1]) + .2) + .28*float(n[1])))), 'Humo', n=11, jit=.012)
    p('OndaF'); onda(m, 1.0, .030, 'Chispa', 'Sol'); p('OndaH'); onda(m, 1.0, .030, 'Hielo', 'HieloLuz'); p('OndaR'); onda(m, 1.0, .026, 'Rayo', 'RayoLuz'); p('Quemado0'); disco(m, 1.0, 'Quemado', 3, irr=.16); disco(m, .62, 'Quemado', 5, irr=.2, y=.018)
    for i in range(16): t = TAU*i/16 + az.uniform(-.1, .1); q = az.uniform(.35, .95); c = V(math.cos(t), 0, math.sin(t)); m.tubo([c*q + Y*.022, c*(q + .06) + marco(c)[0]*.04 + Y*.022, c*(q + az.uniform(.14, .26)) + Y*.022], [.010, .016, .003], B, ('Fuego', 'Chispa')[i % 3 == 0], n=3, jit=0)
    for n, mt in (('PisoF', 'Rojo'), ('PisoF2', 'Chispa'), ('PisoH', 'Hielo'), ('PisoR', 'Rayo')): p(n); M.circulo(m, V(0, .014, 0), Y, 1.0, mt, giro=.2, arriba=Z)
    for n, a, b, c in (('TiroF', 'Fuego', 'Chispa', 'Sol'), ('TiroE', 'Rosa', 'RosaLuz', 'RosaLuz')):          # el tiro del bastón: un cubo encendido con su cola
        p(n); s, k = marco(uni(V(1, 1, 1)), Y); m.caja(O, s, k, uni(V(1, 1, 1)), (.075, .075, .075), B, c, b=.2, jit=0)
        for i in range(9): t = TAU*i/9; e = V(math.cos(t), math.sin(t), 0); lengua(m, e*.06 + Z*.04, uni(-Z + e*.20), (.62, .40)[i % 2], .052, -e*.22, e, (c, b, a), n=4)
    p('Bola'); M.bola_fuego(m, O, .235, Z, chispas=0, sube=.25); [lengua(m, V(math.cos(t), math.sin(t), 0)*.15, uni(V(math.cos(t)*.34, math.sin(t)*.34, -1)), (.95, .66)[i % 2], .105, V(-math.cos(t)*.22, -math.sin(t)*.22 + .14, 0), V(math.cos(t), math.sin(t), 0)) for i, t in ((i, TAU*i/11) for i in range(11))]
    p('Dardo'); m.gema(Z*.22, Z, .050, .20, B, 'Sol', n=6, h2=.34); [lengua(m, V(math.cos(t), math.sin(t), 0)*.03 - Z*.02, uni(V(math.cos(t)*.24, math.sin(t)*.24, -1)), (.60, .42)[i % 2], .050, V(-math.cos(t), -math.sin(t), 0)*.18, V(math.cos(t), math.sin(t), 0)) for i, t in ((i, TAU*i/8) for i in range(8))]
    p('Roca0'); roca(m, .42); [lengua(m, V(math.cos(t), math.sin(t), 0)*.33 + Z*.05, uni(V(math.cos(t)*.22, math.sin(t)*.22, -1)), (1.75, 1.20, 1.45)[i % 3], .165, V(-math.cos(t), -math.sin(t), 0)*.18, V(math.cos(t), math.sin(t), 0)) for i, t in ((i, TAU*i/13) for i in range(13))]
    p('Escombro0'); roca(m, .10, 5)
    for k in range(3): p(f'Cristal{k}'); M.cristal(m, Y*.47, Y, 1.0, (.150, .125, .175)[k], sem=11 + k); [M.cristal(m, V(math.cos(t)*.11, .20, math.sin(t)*.11), uni(V(math.cos(t)*.42, 1, math.sin(t)*.42)), .46, .066, sem=30 + k*4 + i) for i, t in ((i, TAU*i/(2 + k) + k) for i in range(2 + k))]
    p('Lanza'); M.cristal(m, O, Z, 1.55, .125, sem=3); [M.cristal(m, -Z*.42 + (X*math.cos(t) + Y*math.sin(t))*.075, uni(Z*.80 + (X*math.cos(t) + Y*math.sin(t))*.62), .50, .058, sem=5 + i) for i, t in ((i, TAU*i/5 + .3) for i in range(5))]
    for i in range(2): P = [Z*(-.62 + 1.25*u) + (X*math.cos(TAU*(i/2 + 1.15*u)) + Y*math.sin(TAU*(i/2 + 1.15*u)))*(.26 - .15*u) for u in np.linspace(0, 1, 26)]; m.tubo(P, [.013*math.sin(math.pi*min(1, .03 + .96*u)) for u in np.linspace(0, 1, 26)], B, 'Hielo', n=4, jit=0)
    p('Esquirla'); M.cristal(m, O, Z, .62, .075, sem=8); M.cristal(m, -Z*.16 + X*.05, uni(Z + X*.35), .26, .036, sem=9); P = [-Z*.25, -Z*.60, -Z*1.0]; m.tubo(P, [.022, .014, .001], B, 'Hielo', n=4, jit=0)
    p('Copo0'); M.copo(m, O, Z, 1.0)
    p('Escarcha0'); disco(m, .44, 'Nieve', 2, n=15, irr=.24, col=rgb('#dff2ff')); [M.cristal(m, V(math.cos(t)*q, .05, math.sin(t)*q), uni(V(math.cos(t)*.35, 1, math.sin(t)*.35)), az.uniform(.10, .24), .030, sem=50 + i) for i, t, q in ((i, TAU*i/6 + az.uniform(-.3, .3), az.uniform(.10, .36)) for i in range(6))]
    p('Bloque'); q_ = lambda k, y: np.array([V(sx*.5*k, y, sz*.5*k) for sx, sz in ((.72, 1), (1, .72), (1, -.72), (.72, -1), (-.72, -1), (-1, -.72), (-1, .72), (-.72, 1))]); L_ = [q_(.94, 0), q_(1.04, .10), q_(1.0, .62), q_(.90, .93), q_(.66, 1.02)]; m.loft(L_, B, 'VeloH', (False, True), jit=0, jit_p=0)
    for a in L_[1:4:2]: m.tubo([*a, a[0]], [.012]*9, B, 'HieloLuz', n=4, jit=0)
    for i in range(0, 8, 1): m.tubo([L_[j][i] for j in range(5)], [.009, .012, .011, .010, .004], B, ('HieloLuz', 'Hielo')[i % 2], n=4, jit=0)
    for i in range(9): t = TAU*i/9 + .2; M.cristal(m, V(math.cos(t)*.52, .10, math.sin(t)*.52), uni(V(math.cos(t)*.55, 1, math.sin(t)*.55)), az.uniform(.24, .44), .065, sem=70 + i)
    p('Trozo0'); M.cristal(m, O, Y, .34, .095, sem=21); p('Trozo1'); M.cristal(m, O, Y, .22, .085, n=5, sem=22)
    p('Vientos'); [m.tubo([V(math.cos(g)*r, y, math.sin(g)*r) for g, r, y in ((TAU*(i/7 + u*.85), .34 + .66*(i % 7 + u)/7.5, (i*.37 + u*.5) % 1.0*0 + .06 + .90*((i*.29) % 1.0) + .16*u) for u in np.linspace(0, 1, 24))], [.015*math.sin(math.pi*min(1, .02 + .97*u)) for u in np.linspace(0, 1, 24)], B, 'Viento', n=4, jit=0) for i in range(14)]
    p('Nieblas'); [bola(m, V(math.cos(t)*q, h, math.sin(t)*q), (r, r*.7, r), B, 'Bruma', n=8, jit=0) for t, q, h, r in ((TAU*i/18 + az.uniform(-.2, .2), az.uniform(.35, .88), az.uniform(.02, .40), az.uniform(.16, .30)) for i in range(18))]
    for k in range(6): p(f'Rayo{k}'); M.rayo(m, O, Z, w=.0125, sem=3 + k, ramas=4 + k % 3, aspero=.13)
    for k in range(3):                                                                                                  # el mismo quiebre, en azul, para la Descarga y la Chispa
        p(f'RayoA{k}'); M.rayo(m, O, Z, w=.0135, sem=23 + k, ramas=5, aspero=.17, mt='AzulLuz', mr='Azul')
    for k in range(2): p(f'RayoPiso{k}'); [M.rayo(m, Y*.03 + V(math.cos(t), 0, math.sin(t))*.10, Y*.03 + V(math.cos(t), 0, math.sin(t))*az.uniform(.6, 1.0), w=.016, sem=40 + 9*k + i, ramas=2, aspero=.14) for i, t in ((i, TAU*i/7 + az.uniform(-.2, .2)) for i in range(7))]
    p('NubeN0'); nube(m, 'NubeN', rgb('#14162a'), rgb('#7d84a8'), 3); p('NubeN1'); nube(m, 'NubeN', rgb('#181a30'), rgb('#8b91b2'), 8, 13)
    p('BolaR'); bola(m, O, .13, B, 'RayoLuz', n=10); bola(m, O, .23, B, 'HazH', n=10); bola(m, O, .31, B, 'HazV', n=10)
    for i in range(11): y = 1 - 2*(i + .5)/11; r = math.sqrt(1 - y*y); d = V(r*math.cos(2.4*i), y, r*math.sin(2.4*i)); s, k = marco(d); e = s*math.cos(i) + k*math.sin(i); M.rayo(m, d*.16, uni(d + e*1.3)*.44, w=.014, sem=80 + i, ramas=1, aspero=.24, mt=('AzulLuz', 'RayoLuz')[i % 2], mr='Azul')
    for k, mt in enumerate(('Violeta', 'RosaLuz', 'Violeta')): p(f'Cubito{k}'); m.caja(O, X, Y, Z, (.052, .052, .052), B, mt, b=.2, jit=0)
    p('DestF'); destello(m, ('Fuego', 'Chispa', 'Sol')); p('DestH'); destello(m, ('Hielo', 'HieloLuz')); p('DestR'); destello(m, ('Rayo', 'RayoLuz'), w=.032); p('DestV'); destello(m, ('Violeta', 'RosaLuz'), w=.036); p('DestE'); destello(m, ('Rosa', 'RosaLuz'))
    for n, mt in (('HazF', 'HazF'), ('HazH', 'HazH'), ('HazR', 'HazR'), ('HazV', 'HazV')): p(n); haz(m, mt)
    return m

# ------------------------------------------------------------------------------ cómo se mueven
class De:
    """De dónde sale y a quién le pega. mano(t), cubo(t): lugares en el marco del mago; blancos: [(x, z, alto)], el primero es el elegido; ella: cambia el color del tiro."""
    def __init__(s, mano=None, cubo=None, blancos=((0, 4.0, 1.0),), ella=False, giro=None): s.mano, s.cubo = mano or (lambda t: V(.15, 1.05, .75)), cubo or (lambda t: V(-.25, 1.55, 1.40)); s.bl = [V(x, 0, z) for x, z, *_ in blancos]; s.al = [float(q[2]) if len(q) > 2 else 1.0 for q in blancos]; s.ella = ella
    def pecho(s, i=0): return s.bl[i] + Y*s.al[i]*.55
def nace(u, a=.15, b=.35): return 0.0 if u <= 0 or u >= 1 else suave(min(1, u/a))*suave(min(1, (1 - u)/b))
def sale_(u): return 1 - (1 - min(1.0, max(0.0, u)))**3
def azar(*k): return random.Random(repr(k))
def llamarada(L, t, t0, c, r, n=12, dura=.62, k0=0, alto=1.0):
    """Reventón de fuego: destello, corona de llamas que se abre, onda, brasas con peso, humo y la mancha que queda."""
    u = (t - t0)/dura; q = azar('ll', k0)
    if 0 < u < 1:
        if u < .5: L.append(('DestF', k0, c + Y*.12, ry(k0 + 2*u), r*1.05*nace(u*2, .18, .55)))
        for i in range(n): g = TAU*i/n + q.uniform(-.2, .2); d = V(math.cos(g), 0, math.sin(g)); v = q.uniform(.75, 1.1); L.append((f'Llama{i % 3}', k0*40 + i, c + d*r*v*.62*sale_(u*1.3), lleva(Y, uni(Y + d*(.95 - .5*u))) @ ry(g), r*alto*q.uniform(.62, 1.0)*nace(u, .16, .62)))
        L.append((f'Llama{k0 % 3}', k0*40 + 38, c, ry(g), r*1.25*alto*nace(u, .14, .60)))
    u = (t - t0)/.55
    if 0 < u < .85: L.append(('OndaF', k0, c*V(1, 0, 1) + Y*.02, ry(k0), V(1, .55 + .6*(1 - u), 1)*r*(.25 + .95*sale_(u))))
    for i in range(8):
        w = t - t0 - q.uniform(0, .05); T = q.uniform(.55, .95); g = q.uniform(0, TAU); v = q.uniform(1.2, 2.8)*r**.5; vy = q.uniform(2.2, 4.4)
        if 0 < w < T: x = c + V(math.cos(g)*v*w, .1 + vy*w - G_*.5*w*w, math.sin(g)*v*w); x[1] = max(.03, x[1]); L.append((f'Brasa{i % 3}', k0*40 + i, x, rx(9*w) @ ry(7*w), 1.5*(1 - (w/T)**2)))
    for i in range(6):                                                                                                  # el humo sube en rizos chicos, unos detrás de otros
        u = (t - t0 - .08 - .055*i)/(.95 + .07*i); g = 2.4*i + k0
        if 0 < u < 1: a_ = r*(.16 + .30*math.sqrt(i/6))*(1 + .35*u); L.append(('Humo0', k0*40 + i, c + V(math.cos(g + .5*u)*a_, r*(.16 + (1.25 - .10*i)*sale_(u*.8)), math.sin(g + .5*u)*a_), ry(g + 1.4*u), r*(.27 - .018*i)*nace(u, .22, .62)))
    u = (t - t0)/3.2
    if 0 < u < 1: L.append(('Quemado0', k0, c*V(1, 0, 1), ry(k0*2.1), V(1, 1, 1)*r*.84*suave(min(1, u*22))*suave(min(1, (1 - u)/.18))))
def astillas(L, t, t0, c, n=9, r=.7, k0=0, vy=2.6):
    q = azar('as', k0)
    for i in range(n):
        g = TAU*i/n + q.uniform(-.3, .3); v = q.uniform(.8, 2.0)*r; y0 = q.uniform(.1, 1.0); w = t - t0; T = q.uniform(.55, .85); vv = vy*q.uniform(.5, 1.1)
        if 0 < w < T: x = c + V(math.cos(g)*(.25*r + v*w), y0 + vv*w - G_*.5*w*w, math.sin(g)*(.25*r + v*w)); x[1] = max(.04, x[1]); L.append((f'Trozo{i % 2}', k0*30 + i, x, rx(8*w + i) @ rz(5*w), 1.15*(1 - (w/T)**3)))
def helada(L, t, t0, t1, c, alto, ancho=None, k0=0):
    """El bloque de hielo que encierra a uno; al terminar se quiebra."""
    if t0 < t < t1: a = ancho or .62*alto + .30; u = (t - t0)/.16; q = 1.12 if u < 1 else 1 + .10*math.exp(-8*(u - 1)); L.append(('Bloque', k0, c*V(1, 0, 1), ry(.4 + k0), V(a, (alto*1.14 + .10), a)*suave(min(1, u))*q))
    astillas(L, t, t1, c, 11, alto, 60 + k0); u = (t - t1)/.4
    if 0 < u < 1: L.append(('DestH', 60 + k0, c + Y*alto*.5, ry(u), alto*.9*nace(u, .15, .6)))
def rayo(L, t, a, b, k, malla='Rayo', n=6, g=1.0, pasos=30):
    """Un rayo de a hasta b que cambia de forma cada dos cuadros."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; l = float(np.linalg.norm(d)); i = int(t*pasos + k*3.7); s = max(.55, min(3.2, l*.42))*g; L.append((f'{malla}{(i*5 + k) % n}', k, a, lleva(Z, d/l) @ rz(2.4*i), V(s, s, l)))
def copos(L, t, t0, t1, f, n, k0=0, e=.07):
    for i in range(n):
        q = azar('co', k0, i); T = q.uniform(.7, 1.3); u = ((t - t0)/T + q.random()) % 1.0
        if t0 < t < t1 + T*(1 - u): L.append(('Copo0', k0*60 + i, f(i, u, q), ry(5*u + i) @ rx(3*u), e*q.uniform(.6, 1.3)*nace(u, .2, .3)*suave(min(1, (t1 + .3 - t)/.3)) if t < t1 + .3 else .001))

def tiro(t, C, ts=.32, e=1.0, k=0, dest=None):
    """El tiro del bastón: sale del cubo a 11 bloques por segundo y revienta chico."""
    L = []; a = C.cubo(ts); b = C.pecho(0) if dest is None else dest; T = float(np.linalg.norm(b - a))/11; u = (t - ts)/T; n = 'TiroE' if C.ella else 'TiroF'; de = 'DestE' if C.ella else 'DestF'; d = uni(b - a)
    if 0 < u < 1: L.append((n, k, a + (b - a)*u, lleva(Z, d) @ rz(9*t), e*(.6 + .4*min(1, u*5))))
    w = (t - ts)/.16
    if 0 < w < 1: L.append((de, k*2, a, rz(w), .46*e*nace(w, .2, .6)))
    w = (t - ts - T)/.26
    if 0 < w < 1: L.append((de, k*2 + 1, b, rz(w), .80*e*nace(w, .15, .7)))
    for i in range(6):
        q = azar('ti', k, i); w = t - ts - T; g = q.uniform(0, TAU); x = b + V(math.cos(g)*1.5*w, q.uniform(.4, 2.2)*w - 4.9*w*w, math.sin(g)*1.5*w)
        if 0 < w < .45: L.append((f'Brasa{i % 3}', k*20 + i, x, rx(8*w), e*1.3*(1 - w/.45)))
    return L, dict(sale=ts, pega=[ts + T], luces=[(a + (b - a)*min(1, max(0, u)), 'E' if C.ella else 'F', .5*e if 0 < u < 1.2 else 0)])
def bola_de_fuego(t, C):
    ts = .60; L = []; m0 = C.mano(min(t, ts)); b = C.pecho(0); T = float(np.linalg.norm(b - C.mano(ts)))/11; u = (t - ts)/T; lu = []
    k = suave((t - .10)/.42)
    if .08 < t < ts: L.append(('Bola', 0, m0 + V(0, .17*k, .03), lleva(Z, uni(V(.05, .9, .5))) @ rz(5*t), .62*k*(1 + .07*math.sin(TAU*t*9)))); lu.append((m0, 'F', 1.1*k))
    if .10 < t < ts:                                                                                                    # las brasas que junta entran en espiral
        for i in range(10): w = (t*2.1 + i/10) % 1.0; r = .75*(1 - w); g = TAU*(i/10*3 + w*.9); L.append((f'Brasa{i % 3}', i, m0 + V(math.cos(g)*r, .55*(1 - w)*math.sin(i*2.1), math.sin(g)*r) + Y*.12, ry(g), 1.1*nace(w, .2, .2)*k))
    if 0 <= u < 1:
        a = C.mano(ts) + V(0, .05, .12); x = a + (b - a)*u; d = uni(b - a); L.append(('Bola', 0, x, lleva(Z, d) @ rz(8*t), 1.0 + .06*math.sin(TAU*t*11))); lu.append((x, 'F', 1.8))
        for i in range(9): w = u - .035*(i + 1); q = azar('bo', i); w > 0 and L.append((f'Brasa{i % 3}', 20 + i, a + (b - a)*w + V(q.uniform(-.14, .14), q.uniform(-.1, .2), 0), rx(9*t + i), 1.4*(1 - i/10)))
        for i in range(4): w = u - .09*(i + 1); w > 0 and L.append(('Humo0', 100 + i, a + (b - a)*w + Y*(.05 + .05*i), ry(i), .12 + .035*i))
    llamarada(L, t, ts + T, C.bl[0] + Y*.05, 1.5, 13, .66); u = (t - ts - T)/.6; 0 < u < 1 and lu.append((b, 'F', 3.0*(1 - u)))
    return L, dict(sale=ts, pega=[ts + T], fuerte=True, luces=lu)
def muro_de_llamas(t, C):
    """Cinco columnas en fila, cruzadas al camino, que se levantan una detrás de otra."""
    ts, D = .60, 5.0; L, lu = [], []; z = 3.0
    u = (t - .14)/.46
    if 0 < u: k = min(1, u); [L.append((f'Llama{i % 3}', 300 + i, V(-2.4 + 4.8*i/11, 0, z), ry(i), .16*k*nace(min(.98, max(.02, (t - .14 - .035*i)/1.0)), .15, .3))) for i in range(12) if t < ts + .3]
    for i in range(5):
        t0 = ts + .07*i; w = t - t0; k = suave(w/.22)*(1 - suave((w - D + .4)/.4)); x = V(-2.0 + i, 0, z)
        if w > 0 and k > .01:
            h = 1.55*(1 + .16*math.sin(TAU*(w*1.25 - i*.23)) + .22*math.exp(-5*w))*k
            for j in range(6): g = TAU*j/6 + i; r = .30 if j else 0; L.append((f'Llama{(i + j + int(t*7 + j*.37))%3}', i*10 + j, x + V(math.cos(g)*r, 0, math.sin(g)*r*.75), ry(g + .5*math.sin(3*t + j)), V(.95, (1.0 if j == 0 else .62 + .12*math.sin(TAU*(1.7*w + j*.31)))*1.0, .95)*h*(1 if j == 0 else .92)))
            L.append(('HazF', i, x, I3, V(.55, 1.7*k, .55))); L.append(('Quemado0', i, x, ry(i), V(.66, 1, .62)*k)); i % 2 == 0 and lu.append((x + Y*.8, 'F', 1.5*k))
            for j in range(3): q = azar('mu', i, j); v = (w*q.uniform(.7, 1.1) + q.random()) % 1.0; L.append((f'Brasa{j}', i*10 + j, x + V(q.uniform(-.4, .4) + .12*math.sin(6*v), .4 + 2.0*v, q.uniform(-.3, .3)), rx(6*v), 1.3*nace(v, .2, .4)*k))
    return L, dict(sale=ts, pega=[ts + .15 + j for j in range(5)], luces=lu)
def dardo_de_fuego(t, C):
    ts = .20; L = []; a, b = C.mano(ts) + Z*.1, C.pecho(0); T = float(np.linalg.norm(b - a))/14; u = (t - ts)/T; x = a + (b - a)*min(1, max(0, u))
    if 0 <= u < 1: L.append(('Dardo', 0, x, lleva(Z, uni(b - a)) @ rz(14*t), 1.05)); [L.append((f'Brasa{i % 3}', i, a + (b - a)*(u - .04*(i + 1)) + V(.05*math.sin(9*i), .05*math.cos(7*i) - .25*(.04*i)**1.5, 0), rx(t*9), 1.3*(1 - i/12))) for i in range(12) if u - .04*(i + 1) > 0]
    w = (t - ts - T)/.30; 0 < w < 1 and L.append(('DestF', 0, b, rz(w), 1.0*nace(w, .15, .7)))
    w = t - ts - T                                                                                                      # queda quemándose
    if 0 < w < 3: [L.append((f'Llama{(i + int(t*8)) % 3}', 200 + i, C.bl[0] + V(math.cos(TAU*i/4 + .5)*.30*C.al[0], C.al[0]*(.10 + .22*i), math.sin(TAU*i/4 + .5)*.30*C.al[0]), ry(i + t), C.al[0]*.42*(1 + .2*math.sin(TAU*(3*t + i*.3)))*suave(w/.15)*suave((3 - w)/.3))) for i in range(4)]
    return L, dict(sale=ts, pega=[ts + T], luces=[(x, 'F', 1.0 if 0 <= u < 1 else 1.2*max(0, 1 - w))])
def columna_de_fuego(t, C):
    ts, re, R = 1.0, .6, 1.8; L, lu = [], []; c = C.bl[0]; k = suave((t - ts*.35)/.4)*(1 - suave((t - ts - re - .9)/.3)); t1 = ts + re
    if k > .01: L.append(('PisoF', 0, c + Y*.012, ry(1.2*t), V(1, 1, 1)*R*k)); L.append(('PisoF2', 0, c + Y*.020, ry(-1.8*t), V(1, 1, 1)*R*.62*k)); w = min(1, max(0, (t - ts)/re)); L.append(('HazF', 0, c, I3, V(R*.96, .30 + .5*w, R*.96)*k)); lu.append((c + Y*.4, 'F', .8*k))
    if ts < t < t1: [L.append((f'Brasa{i % 3}', i, c + V(math.cos(2.4*i)*R*.8*math.sqrt((i + .5)/16), .1 + 1.4*(((t - ts)*1.6 + i*.37) % 1.0), math.sin(2.4*i)*R*.8*math.sqrt((i + .5)/16)), rx(t*7), 1.4)) for i in range(16)]
    w = t - t1
    if 0 < w < 1.15:
        q = suave(w/.12)*(1 - suave((w - .75)/.4)); H = 4.2*sale_(w/.22)
        for j in range(4):                                                                                              # cuatro pisos de llamas que giran, cada uno para su lado
            n = (9, 8, 6, 4)[j]; r = R*(.72, .58, .42, .22)[j]
            for i in range(n): g = TAU*i/n + (5.5 if j % 2 else -4.5)*w + j; d = V(math.cos(g), 0, math.sin(g)); L.append((f'Llama{(i + j) % 3}', j*12 + i, c + d*r + Y*H*(.0, .20, .42, .62)[j], ry(-g) @ rz(-.16 + .10*j), (1.45, 1.55, 1.5, 1.4)[j]*q*(1 + .14*math.sin(TAU*(4*w + i*.27)))))
        L.append(('HazF', 1, c, I3, V(R*.9, H*1.25, R*.9)*q)); L.append(('HazF', 2, c, I3, V(R*.5, H*1.5, R*.5)*q)); lu.append((c + Y*1.5, 'F', 4.2*q))
    llamarada(L, t, t1, c, R, 12, .5, 1); return L, dict(sale=ts, pega=[t1], fuerte=True, avisa=(ts, t1), luces=lu)
def meteoro(t, C):
    ts, re, R = 1.5, .8, 3.5; L, lu = [], []; c = C.bl[0]; q = azar('me', 7); k = suave((t - .5)/.6)*(1 - suave((t - ts - 3.4)/.4)); P = [V(0, 0, 0)] + [V(math.cos(g)*r, 0, math.sin(g)*r) for g, r in ((1.0, 2.0), (3.3, 2.1), (5.3, 1.7), (2.2, 2.3), (4.3, 1.0))]; pe = []
    if k > .01: L.append(('PisoF', 0, c + Y*.010, ry(.6*t), V(1, 1, 1)*R*k)); L.append(('PisoF2', 0, c + Y*.018, ry(-.9*t), V(1, 1, 1)*R*.55*k)); L.append(('HazF', 0, c, I3, V(R*.98, .45*k, R*.98)*1.0)); lu.append((c + Y*1.2, 'F', 1.2*k))
    for i, p in enumerate(P):
        ti = ts + re + .4*i; pe.append(ti); x = c + p; w = (t - ti)/.55 + 1; d = uni(V(.42, -1, .30)); a = suave((t - ti + .8)/.2)*(1 - suave((t - ti)/.12))
        if a > .01: L.append(('OndaF', 20 + i, x + Y*.02, ry(3*t), V(1, 1, 1)*2.0*(1.0 - .55*min(1, max(0, (t - ti + .8)/.8)))*a)); L.append(('OndaF', 30 + i, x + Y*.02, ry(-t), V(1, 1, 1)*2.0*a*.98))
        if 0 < w < 1: y = x - d*9.5*(1 - w); L.append(('Roca0', i, y, lleva(Z, d) @ rz(3*t + i), 1.35*suave(w*5))); lu.append((y, 'F', 1.6))
        llamarada(L, t, ti, x, 2.0, 10, .62, 2 + i, .95); w = t - ti; 0 < w < .35 and lu.append((x + Y*.6, 'F', 4*(1 - w/.35)))
        for j in range(4):
            z = azar('es', i, j); g = z.uniform(0, TAU); v = z.uniform(1.5, 3.2)
            if 0 < w < .85: s = x + V(math.cos(g)*v*w, .1 + 4.0*w - G_*.5*w*w, math.sin(g)*v*w); s[1] = max(.06, s[1]); L.append(('Escombro0', i*5 + j, s, rx(9*w) @ ry(j), 1.5*(1 - (w/.85)**4)))
    return L, dict(sale=ts, pega=pe, fuerte=True, avisa=(ts, ts + re), luces=lu, cielo=('F', k))
def lanza_de_hielo(t, C):
    ts = .60; L, lu = [], []; b = C.pecho(0)*V(1, 0, 1) + Y*1.0; a = C.mano(min(t, ts)); f = V(-.06, 1.09, .72); d = uni(V(C.bl[0][0], -.02, C.bl[0][2])); k = suave((t - .18)/.34); fin = f + d*8.2; u = (t - ts)/(8.2/17)
    if .18 < t < ts: x = (a + f)*.5 + d*.18; L.append(('Lanza', 0, x, lleva(Z, uni(f + d*.3 - a)) @ rz(2.2*t), V(k, k, .35 + .65*k)*.92)); lu.append((x, 'H', 1.0*k)); copos(L, t, .1, ts, lambda i, v, q: x + V(math.cos(TAU*(q.random() + v*.8)), math.sin(TAU*(q.random() + v)), 0)*(.62*(1 - v)) + d*q.uniform(-.5, .6), 12, 0)
    if 0 <= u < 1.0: x = f + d*8.2*u; L.append(('Lanza', 0, x, lleva(Z, d) @ rz(9*t), 1.15)); lu.append((x, 'H', 1.6)); [L.append(('Copo0', 60 + i, f + d*8.2*max(0, u - .05*i) + V(.16*math.sin(4*i), .16*math.cos(5*i), 0), ry(9*t + i), .07)) for i in range(1, 9)]
    for i in range(13):                                                                                                 # la escarcha que deja en el suelo, con sus cristales
        s = (i + 1)/13; w = t - ts - s*8.2/17; e = suave(w/.14)*(1 - suave((w - 1.7)/.4)); q = azar('la', i)
        if w > 0 and e > .01: x = (f + d*8.2*s)*V(1, 0, 1) + V(q.uniform(-.12, .12), 0, 0); L.append(('Escarcha0', i, x, ry(i*1.7), 1.15*e)); i % 2 and L.append((f'Cristal{i % 3}', 100 + i, x + V((.26 if i % 4 == 1 else -.26), 0, 0), ry(i) @ rz(-.35 if i % 4 == 1 else .35), .48*e*(1 + .25*math.exp(-9*w))))
    pe = []
    for i, x in enumerate(C.bl):
        dd = float((x - f*V(1, 0, 1)) @ d); la = float(np.linalg.norm((x - f*V(1, 0, 1)) - d*dd))
        if la < .9 and 0 < dd < 8.2: tp = ts + dd/17; pe.append(tp); w = (t - tp)/.32; 0 < w < 1 and L.append(('DestH', i, x + Y*1.0, rz(w), .95*nace(w, .15, .7))); astillas(L, t, tp, x + Y*.3, 6, .7, i)
    return L, dict(sale=ts, pega=pe, luces=lu)
def nova_helada(t, C):
    ts, R = .20, 3.0; L, lu = [], []; w = t - ts; u = w/.42; c = V(0, 0, 0)
    if 0 < u < 1.4: L.append(('OndaH', 0, c + Y*.02, ry(.5), V(1, .8 + .8*max(0, 1 - u), 1)*(.3 + R*sale_(u)))); L.append(('HazH', 0, c, I3, V(R*sale_(u), 1.0*max(.01, 1 - u*.7), R*sale_(u))))
    if w > 0: e = suave(w/.3)*(1 - suave((w - 1.8)/.4)); L.append(('PisoH', 0, c + Y*.012, ry(.3*t), V(1, 1, 1)*R*e)) if e > .01 else None; lu.append((c + Y*.6, 'H', 3.0*max(0, 1 - w/.5) + .6*e))
    for j, (n, r, h) in enumerate(((9, .95, .75), (14, 1.85, 1.0), (20, 2.75, 1.25))):
        for i in range(n): q = azar('no', j, i); g = TAU*(i + .5*(j % 2))/n + q.uniform(-.08, .08); w = t - ts - .10*j - .02; e = suave(w/.11)*(1 + .28*math.exp(-9*max(0, w))*math.cos(18*w))*(1 - suave((w - 1.45 - q.uniform(0, .2))/.28)); w > 0 and e > .01 and L.append((f'Cristal{(i + j) % 3}', j*24 + i, V(math.cos(g)*r, -.02, math.sin(g)*r), ry(-g) @ rz(-q.uniform(.25, .55)), V(1, 1, 1)*h*q.uniform(.65, 1.1)*e))
    pe = []
    for i, x in enumerate(C.bl):
        dd = float(np.linalg.norm(x))
        if dd < R + .3: tp = ts + .10 + .14*dd/R; pe.append(tp); helada(L, t, tp, tp + 2.0, x, C.al[i], k0=i)
    copos(L, t, ts, ts + 1.8, lambda i, v, q: V(math.cos(TAU*q.random()), 0, math.sin(TAU*q.random()))*R*q.uniform(.3, .95) + Y*(.1 + 1.7*v), 26, 1, .08); return L, dict(sale=ts, pega=pe, fuerte=True, luces=lu)
def fragmentos_de_hielo(t, C):
    ts = .20; L, lu = [], []; a = C.mano(ts); pe = []
    for i in range(9):
        t0 = ts + .010*i; g = math.radians(-32 + 64*i/8); d = V(math.sin(-g), 0, math.cos(g)); a_ = V(0, .95, .35) + d*.35; T = 4.0/15; u = (t - t0)/T; x = a_ + d*4.0*u
        if 0 <= u < 1: L.append(('Esquirla', i, x + Y*(-.35*u), lleva(Z, uni(d - Y*.09)) @ rz(12*t + i), 1.15*suave(u*8)*(1 - suave((u - .85)/.15)))); i % 3 == 1 and lu.append((x, 'H', .7))
        w = t - t0 - T; e = suave(w/.08)*(1 - suave((w - .55)/.3)); w > 0 and e > .01 and (L.append(('Escarcha0', i, (a_ + d*4.0)*V(1, 0, 1), ry(i), .75*e)), L.append((f'Cristal{i % 3}', i, (a_ + d*4.0)*V(1, 0, 1), ry(i) @ rx(.3), .50*e)))
        for j in range(3): w = u - .10*(j + 1); 0 < w < 1 and 0 <= u < 1.2 and L.append(('Copo0', i*4 + j, a_ + d*4.0*w + V(.05*math.sin(9*j + i), .06*math.cos(5*j), 0), ry(8*t), .055))
    for i, x in enumerate(C.bl):
        dd = float(np.linalg.norm(x)); tp = ts + .02 + dd/15
        if dd < 4.3 and abs(math.degrees(math.atan2(x[0], x[2]))) < 38: pe.append(tp); w = (t - tp)/.3; 0 < w < 1 and L.append(('DestH', i, x + Y*C.al[i]*.6, rz(w), .85*nace(w, .15, .7))); astillas(L, t, tp, x + Y*.2, 7, .7, i)
    return L, dict(sale=ts, pega=pe, luces=lu)
def prision_de_hielo(t, C):
    """Mientras cierra la mano, el suelo se va helando alrededor del otro; cuando cierra el puño, los cristales se juntan."""
    ts = 1.0; L, lu = [], []; c, h = C.bl[0], C.al[0]; R = .55*h + .45; k = suave((t - .30)/.5)*(1 - suave((t - ts - 2.1)/.4))
    if k > .01: L.append(('PisoH', 0, c + Y*.012, ry(-1.4*t), V(1, 1, 1)*R*1.55*k)); [L.append(('Escarcha0', i, c + V(math.cos(TAU*i/7)*R*.8, 0, math.sin(TAU*i/7)*R*.8), ry(i), 1.1*suave((t - .35 - .07*i)/.2)*k)) for i in range(7)]; lu.append((c + Y*h*.6, 'H', 1.1*k + 2.6*campana(t, ts, .25)))
    for i in range(12): g = TAU*i/12; t0 = .42 + .045*((i*5) % 12); e = suave((t - t0)/.16)*k; z = suave((t - ts + .05)/.07); a = mz(.50, -.42, z); hh = (mz(.42, 1.10, z))*h*(1.0 if i % 2 else .78); w = t - ts; e > .01 and t < ts + 2.0 and L.append((f'Cristal{i % 3}', i, c + V(math.cos(g)*R*mz(1.10, .92, z), -.02, math.sin(g)*R*mz(1.10, .92, z)), ry(-g) @ rz(-a), V(1.25, 1, 1.25)*hh*e))
    helada(L, t, ts, ts + 2.0, c, h, R*1.40); w = (t - ts)/.36; 0 < w < 1 and L.append(('DestH', 0, c + Y*h*.6, ry(w), h*1.3*nace(w, .12, .7))); w = (t - ts)/.5; 0 < w < 1 and L.append(('OndaH', 0, c + Y*.02, I3, V(1, 1, 1)*(R + 1.2*sale_(w))))
    copos(L, t, .3, ts + 2.0, lambda i, v, q: c + V(math.cos(TAU*(q.random() + v*.5)), 0, math.sin(TAU*(q.random() + v*.5)))*R*1.3 + Y*(.1 + h*1.2*v), 16, 2, .07); return L, dict(sale=ts, pega=[ts], fuerte=True, luces=lu)
def ventisca(t, C):
    ts, D, R = 1.5, 4.5, 3.5; L, lu = [], []; c = C.bl[0]; w = t - ts; k = suave(w/.45)*(1 - suave((w - D + .5)/.5)); k0 = suave((t - .5)/.6)
    if t < ts + .25 and k0 > 0:                                                                                         # arriba del bastón, el embudo que está revolviendo
        a = C.cubo(t) + Y*.35; q = k0*(1 - suave((t - ts)/.25)); L.append(('Vientos', 5, a, ry(-9*t), V(.62, .75, .62)*q)); L.append(('Vientos', 6, a + Y*.15, ry(-13*t), V(.40, .9, .40)*q)); copos(L, t, .4, ts, lambda i, v, q_: a + V(math.cos(TAU*(q_.random() - v*1.5)), 0, math.sin(TAU*(q_.random() - v*1.5)))*(.25 + .5*v) + Y*.9*v, 14, 3, .06); lu.append((a, 'H', 1.0*q))
    if t > .7: e = max(suave((t - .7)/.5)*(t < ts + .4), k); e > .01 and L.append(('PisoH', 0, c + Y*.012, ry(-.8*t), V(1, 1, 1)*R*e))
    if k > .01:
        for j in range(4): L.append(('Vientos', j, c + Y*.05, ry(-(5.5 - .9*j)*t + j*1.6), V(R*(.98 - .20*j), 3.6 - .3*j, R*(.98 - .20*j))*k))
        for j in range(3): L.append(('Nieblas', j, c, ry(-(1.8 + .6*j)*t + 2*j), V(R*(1.0 - .22*j), 2.0 + .6*j, R*(1.0 - .22*j))*k))
        for i in range(22): q = azar('ve', i); r = R*q.uniform(.30, .95); y = .25 + 2.7*((q.random() + w*.16) % 1.0); g = TAU*q.random() - w*(7.5 - 3.6*r/R); L.append((f'Trozo{i % 2}' if i % 3 else 'Esquirla', i, c + V(math.cos(g)*r, y, math.sin(g)*r), ry(-g) @ rx(.5 + 4*w), q.uniform(.7, 1.15)*k))
        copos(L, t, ts, ts + D - .3, lambda i, v, q: c + V(math.cos(TAU*q.random() - 6*v), 0, math.sin(TAU*q.random() - 6*v))*R*q.uniform(.25, 1.0) + Y*(3.0*q.random() + .4*math.sin(6*v)), 44, 4, .085)
        for i in range(11): g = TAU*i/11 + .3; q = azar('vs', i); r = R*q.uniform(.35, .92); L.append(('Escarcha0', i, c + V(math.cos(g)*r, 0, math.sin(g)*r), ry(i), 1.6*k))
        lu += [(c + Y*1.4, 'H', 2.0*k)]
    pe = [ts + .15 + .45*i for i in range(10)]; tc = pe[2]
    for i, x in enumerate(C.bl):
        if float(np.linalg.norm(x - c)) < R: helada(L, t, tc, tc + 2.0, x, C.al[i], k0=i)
    return L, dict(sale=ts, pega=pe, congela=tc, luces=lu)
def chispa(t, C):
    ts = .20; L, lu = [], []; P = [C.mano(min(max(t, ts), ts + .2))] + [C.pecho(i) for i in range(min(3, len(C.bl)))]; pe = []
    for i in range(len(P) - 1):
        t0 = ts + .09*i; pe.append(t0); w = t - t0
        if 0 <= w < .24: rayo(L, t, P[i], P[i + 1], i, g=.9 + .4*(w < .07)); rayo(L, t, P[i], P[i + 1], 10 + i, 'RayoA', 3, .8); lu.append((P[i + 1], 'R', 2.4*(1 - w/.24)))
        u = w/.30
        if 0 < u < 1: L.append(('DestR', i, P[i + 1], rz(3*u), .85*nace(u, .12, .7)))
        for j in range(4): 0 < w < .6 and int(w*18 + j) % 3 == 0 and rayo(L, t, P[i + 1] + V(.2*math.cos(j*2), -.2, .2*math.sin(j*2)), P[i + 1] + V(.45*math.cos(j*2 + w*9), .25*math.sin(j*3), .45*math.sin(j*2 + w*9)), 30 + i*4 + j, 'RayoA', 3, .7)
    w = (t - ts + .02)/.18; 0 < w < 1 and L.append(('DestR', 9, P[0], rz(w), .42*nace(w, .2, .6))); return L, dict(sale=ts, pega=pe, luces=lu)
def teletransporte(t, C, d=6.0, alto=1.95):
    """Se deshace en cubitos violetas que corren por el suelo y lo arman de nuevo seis bloques más allá. A los 0,20 ya no está; a los 0,40 llegó."""
    t0, t1 = .20, .40; L, lu = [], []
    for i in range(56):
        q = azar('te', i); g = q.uniform(0, TAU); r = q.uniform(.08, .42); y = alto*(i + .5)/56; a = V(math.cos(g)*r, y, math.sin(g)*r); s = t0 - .07 + .06*q.random(); u = (t - s)/(t1 - t0 + .10); g2 = g + 2; b = V(math.cos(g2)*r, y, d + math.sin(g2)*r)
        if 0 < u < 1: v = suave(u); m_ = mz(a, b, v); m_ = m_ + V(math.cos(g*3)*.35, (.35 - y)*.75, math.sin(g*2)*.2)*math.sin(math.pi*u); L.append((f'Cubito{i % 3}', i, m_, rx(9*t + i) @ ry(7*t), q.uniform(.9, 1.8)*nace(u, .12, .15)))
        w = (t - t1)/.55
        if 0 < w < 1 and i % 2: L.append((f'Cubito{i % 3}', 100 + i, b + V(math.cos(g2)*.9, .5 + .3*math.sin(i), math.sin(g2)*.9)*sale_(w)*.8, rx(9*t) @ ry(i), q.uniform(.6, 1.2)*(1 - w)))
    for k, (s, z) in enumerate(((t0, 0), (t1, d))):
        w = (t - s + .06)/.34
        if 0 < w < 1: L.append(('HazV', k, V(0, 0, z), I3, V(.62, 2.6, .62)*nace(w, .2, .6))); L.append(('DestV', k, V(0, .95, z), ry(w), 1.25*nace(w, .15, .7))); lu.append((V(0, 1, z), 'V', 2.4*(1 - w)))
    return L, dict(sale=t0, pega=[], llega=t1, luces=lu, oculta=(t0 - .01, t1 - .01))
def descarga(t, C):
    ts = .60; L, lu = [], []; a, b = C.cubo(ts), C.pecho(0); v = 9.0; T = float(np.linalg.norm(b - a))/v; k = suave((t - .14)/.40); pe = [ts + T + .12*i for i in range(5)]; d = uni((b - a)*V(1, 0, 1)); w = t - ts - T
    if .12 < t < ts: x = C.cubo(t); L.append(('BolaR', 0, x, rz(9*t) @ rx(6*t), .75*k*(1 + .10*math.sin(TAU*t*13)))); [rayo(L, t, x + V(.75*math.cos(2.1*j + 5*t), .55*math.sin(3*j), .5*math.sin(2.1*j + 5*t)), x, j, 'RayoA', 3, .7) for j in range(3) if int(t*24 + j) % 2]; lu.append((x, 'A', 1.4*k))
    if t >= ts and w < .60:
        x = a + (b - a)*min(1, (t - ts)/T) if w < 0 else b + d*.5*min(5, w/.12); L.append(('BolaR', 0, x, rz(11*t) @ rx(8*t), 1.05*(1 + (.35*math.exp(-14*(w % .12)) if w > 0 else 0)))); lu.append((x, 'A', 2.2))
        for j in range(4): int(t*26 + j*1.3) % 2 and rayo(L, t, x, x + uni(V(math.cos(j*1.9 + 6*t), -.35 + .8*math.sin(j*2.3 + 4*t), math.sin(j*1.9 + 6*t)))*(.75 if w < 0 else 1.05), j, 'RayoA' if j % 2 else 'Rayo', 3 if j % 2 else 6, .75)
        if w < 0: [L.append(('Brasa1', 60 + j, x - uni(b - a)*.16*(j + 1) + V(.06*math.sin(9*j + 20*t), .06*math.cos(7*j + 17*t), 0), I3, .9*(1 - j/8))) for j in range(7)]
    for i, tp in enumerate(pe): u = (t - tp)/.20; 0 < u < 1 and L.append(('DestR', i, b + d*.5*i, rz(u + i), .80*nace(u, .12, .7)))
    return L, dict(sale=ts, pega=pe, empuja=.5, luces=lu)
def _nubes(L, c, R, k, t, n=7, y=5.2, k0=0): [L.append((f'NubeN{i % 2}', k0 + i, c + V(math.cos(TAU*i/max(1, n - 1))*R*.62*(i > 0), y + .25*math.sin(i*2 + t), math.sin(TAU*i/max(1, n - 1))*R*.62*(i > 0)), ry(i + .15*t), V(1, .85, 1)*R*.62*k)) for i in range(n)]
def campo_estatico(t, C):
    ts, re, R = 1.0, .5, 3.5; L, lu = [], []; c = C.bl[0]; pe = [ts + re + .9*i for i in range(4)]; k = suave((t - .30)/.7)*(1 - suave((t - pe[-1] - .55)/.45)); m_ = C.mano(min(t, ts))
    if k > .01: _nubes(L, c, R, k, t); kk = suave((t - .7)/.4)*k; L.append(('PisoR', 0, c + Y*.012, ry(.7*t), V(1, 1, 1)*R*kk))
    if .42 < t < ts - .02 and int(t*22) % 3: rayo(L, t, m_ + V(.4, 3.2, .6), m_, 90, g=.8); lu.append((m_, 'R', 1.6)); L.append(('DestR', 40, m_, rz(9*t), .38))
    w = (t - ts)/.4; 0 < w < 1 and (L.append(('RayoPiso0', 40, m_*V(1, 0, 1), ry(int(t*20)), 1.2)), L.append(('OndaR', 40, m_*V(1, 0, 1), I3, V(1, 1, 1)*(.2 + 1.6*sale_(w)))))
    for j, tp in enumerate(pe):
        for i in range(9):
            q = azar('ca', j, i); g, r = q.uniform(0, TAU), R*math.sqrt(q.random())*.95; x = c + V(math.cos(g)*r, 0, math.sin(g)*r); s = tp + .05*(i % 5) + q.uniform(0, .03); w = t - s
            if i < len(C.bl): x = C.bl[i].copy() if float(np.linalg.norm(C.bl[i] - c)) < R else x
            if 0 <= w < .20: rayo(L, t, x + V(.5*math.sin(i), 5.0, .5*math.cos(i)), x, j*9 + i, g=1.0 + .6*(w < .05)); L.append((f'RayoPiso{i % 2}', j*9 + i, x, ry(int(t*18) + i), .85)); i < 3 and lu.append((x + Y*.5, 'R', 3.2*(1 - w/.2)))
            u = w/.34; 0 < u < 1 and L.append(('DestR', j*9 + i, x + Y*.10, ry(u), .75*nace(u, .12, .7)))
        w = (t - tp)/.6; 0 < w < 1 and L.append(('OndaR', j, c + Y*.02, ry(j), V(1, 1, 1)*(R*sale_(w))))
    return L, dict(sale=ts, pega=pe, fuerte=True, avisa=(ts, ts + re), luces=lu, cielo=('N', k), rayo=[t - tp for tp in pe])
def tormenta_electrica(t, C):
    ts = 1.5; L, lu = [], []; n = len(C.bl); pe = [ts + .25*i for i in range(8)]
    for i in range(n):
        x, h = C.bl[i], C.al[i]; k = suave((t - .80 - .08*i)/.45)*(1 - suave((t - pe[-1] - .30)/.35)); k > .01 and _nubes(L, x, .95 + .25*h, k, t, 3, h + 2.0, 10*i)
    k = suave((t - .5)/.6)*(1 - suave((t - ts)/.15)); a = V(0, C.mano(min(t, ts))[1] + .02, C.mano(min(t, ts))[2] + .06); k > .01 and (L.append(('BolaR', 0, a, rz(8*t), .52*k*(1 + .1*math.sin(TAU*t*11)))), lu.append((a, 'R', 1.4*k)))
    for i, tp in enumerate(pe):
        j = i % n; x, h = C.bl[j], C.al[j]; w = t - tp
        if 0 <= w < .20: rayo(L, t, x + V(.15*math.sin(i), h + 1.95, 0), x + Y*h*.45, i, g=1.3 + .6*(w < .05)); rayo(L, t, x + V(-.15, h + 1.95, .1), x, 20 + i, g=1.0); L.append((f'RayoPiso{i % 2}', i, x, ry(int(t*18) + i), .95)); lu.append((x + Y*.6, 'R', 3.6*(1 - w/.2)))
        u = w/.34; 0 < u < 1 and L.append(('DestR', i, x + Y*h*.45, ry(u), .95*nace(u, .12, .7)))
    return L, dict(sale=ts, pega=pe, fuerte=True, luces=lu, cielo=('N', .5*suave((t - .8)/.5)*(1 - suave((t - pe[-1] - .3)/.4))), rayo=[t - tp for tp in pe])
TODOS = dict(Bola_de_fuego=(bola_de_fuego, 2.6), Muro_de_llamas=(muro_de_llamas, 6.0), Dardo_de_fuego=(dardo_de_fuego, 1.9), Columna_de_fuego=(columna_de_fuego, 3.4), Meteoro=(meteoro, 6.0), Lanza_de_hielo=(lanza_de_hielo, 3.2), Nova_helada=(nova_helada, 3.0), Fragmentos_de_hielo=(fragmentos_de_hielo, 1.6), Prision_de_hielo=(prision_de_hielo, 4.0), Ventisca=(ventisca, 6.6), Chispa=(chispa, 1.2), Teletransporte=(teletransporte, 1.2), Descarga=(descarga, 2.2), Campo_estatico=(campo_estatico, 5.2), Tormenta_electrica=(tormenta_electrica, 4.0), Tiro=(tiro, 1.2))
