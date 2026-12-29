"""El escenario del video: Dos Ánimas, el pueblo fantasma del desierto donde vive Siete Tiros. Población: uno... y un perro.
El saloon con sus puertas de vaivén, el correo (el único que sigue abierto: ahí deja las cartas para Doña Ponzoña), el banco tapiado, el molino, el estanque
y la cerca con sus latas. Los cactus llevan sombrero, bigote o estrella de sheriff: son los vecinos. Está cayendo la tarde.

pueblo(ruta) arma la calle; cosas(ruta), lo que se mueve (molino, puertas, letreros, la fogata); camino(ruta), la huella junto a la línea del tren para las
marchas; cielo(q) devuelve los triángulos pintados del fondo: q = 0 la tarde, 1 la noche, -1 el mediodía del duelo.
Todo va un tono más apagado que él. Uso: python3 pistolero_desierto.py <carpeta>
"""
import math, os, sys
import numpy as np
from prismas import *
from raton_ladron import bola
from raton_ladron import aro as _aro
import pistolero as PI
from pistolero import palabra, corazon, rodela, dinamita
def aro(m, c, e, r, w, col, mat='Pelo', **k): _aro(m, c, e, r, w, col, mat, **k)
PI.TRAZOS.update({'L': [[(-.20, .48), (-.20, -.48), (.24, -.48)]], 'O': [[(0, .50), (.26, .28), (.26, -.28), (0, -.50), (-.26, -.28), (-.26, .28), (0, .50)]], 'N': [[(-.24, -.48), (-.24, .48), (.24, -.48), (.24, .48)]], 'R': [[(-.22, -.48), (-.22, .48), (.12, .46), (.22, .24), (.08, .02), (-.22, 0)], [(.02, .0), (.24, -.48)]],
                  'T': [[(-.28, .48), (.28, .48)], [(0, .48), (0, -.48)]], 'Y': [[(-.26, .48), (0, .04), (.26, .48)], [(0, .04), (0, -.48)]], 'D': [[(-.22, -.48), (-.22, .48), (.08, .46), (.26, .20), (.26, -.20), (.08, -.46), (-.22, -.48)]]})
X, Y, Z, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi
F = .60; WHITE = V(1, 1, 1); CZ, R = .75, 7.2          # centro de la calle y a qué distancia están las casas
def c_(h, k=F): return rgb(h)*k
AR = [c_(h, .62) for h in ('#e2b07a', '#d8a26c', '#ebbd88', '#cf9862')]; HU = c_('#b98152', .60)          # arena, y la huella
MA = [c_(h, .58) for h in ('#8f6a56', '#7c5a4c', '#a37c62', '#6b4c44', '#94735f')]; OS = c_('#33222e', .60); PI_ = [c_(h, .56) for h in ('#a87862', '#94685a', '#bb8a6c')]
CO = {n: c_(h, .58) for n, h in dict(rojo='#b8483f', teal='#3f958c', crema='#ecd9b4', most='#d99a34', azul='#5b78a8', rosa='#d9808c', uva='#6e4a74', gris='#a8a4ac', verde='#6f9a56', verdeo='#4c7444', hueso='#efe2c6', metal='#8088a0', oxido='#96583c').items()}
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))
def pol(a, r, y=0.0, cz=CZ): return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def g_(a): return math.radians(a)
def materiales(m):
    m.gema = lambda p, nn_, r, h, col, mat='Pelo', **k: Modelo.gema(m, p, nn_, r, h, col, mat, **k)
    for n in ('Pelo', 'Seda', 'Quitina'): m.material(n, (.5, .5, .5), rug=.95)
    m.material('Metal', (.5, .5, .5), met=.2, rug=.6); m.material('Farol', (.03, .02, .01), emis=(1.0, .60, .20), fuerza=.95); m.material('Fuego0', (.03, .02, .01), emis=(1.0, .84, .36), fuerza=1.1); m.material('Fuego1', (.03, .02, .01), emis=(1.0, .42, .08), fuerza=1.0)
LUZ = dict(dist=.6, minimo=.48, gama=.85, tinte=(1.0, .93, .92))

def suelo(m, r1=34.0, calle=True):
    """Arena en vueltas, con lomas que crecen hacia el horizonte."""
    az = m.az; an = [0, .5, 1.0, 1.55, 2.15, 2.8, 3.5, 4.3, 5.2, 6.2, 7.4, 9.0, 11.2, 14.5, 19, 25, r1]; n = 72; far = c_('#d99a78', .66)
    alto = lambda a, r: 0.0 if r < 7.5 else (r - 7.5)**1.2*.030*(1 + math.sin(3*a + 1) + .6*math.sin(7*a + r*.3)) - .05*lim_((r - 7.5)/4)
    m.pieza('Piso', (0, 0, 0)); tono = lambda c, r: mz(mz(AR[0], AR[int(az.random()*3.99)], .45)*(.95 + .08*(.5 + .5*math.sin(c[0]*1.7 + math.sin(c[2]*1.3)*1.4 + c[2]*.6))), far, lim_((r - 9)/20)*.75)*az.uniform(.98, 1.015)
    m.cara(np.array([pol(-TAU*k/48, 9.2, -.006) for k in range(48)]) if Modelo._normal(np.array([pol(-TAU*k/48, 9.2, -.006) for k in range(48)]))[1] > 0 else np.array([pol(TAU*k/48, 9.2, -.006) for k in range(48)]), Y, AR[0]*.94, 'Pelo')
    for i in range(len(an) - 1):          # cerca, placas de tamaño parecido y corridas (en abanico se veía un sol dibujado en el piso); lejos, vueltas parejas
        r0, r1_ = an[i], an[i + 1]; ce = r1_ < 8; q = max(5, int(round(TAU*(r0 + r1_)/2/.62))) if ce else n; of = az.random()*TAU if ce else 0.0; A = [of + TAU*(k + (az.uniform(-.22, .22) if ce else 0))/q for k in range(q)]
        for k in range(q):
            a0, a1 = A[k], A[(k + 1) % q] + (TAU if k == q - 1 else 0); am = (a0 + a1)/2; Q = [pol(a0, r0, alto(a0, r0)), pol(a0, r1_, alto(a0, r1_))] + ([pol(am, r1_)] if ce else []) + [pol(a1, r1_, alto(a1, r1_)), pol(a1, r0, alto(a1, r0))] + ([pol(am, r0)] if ce and r0 > 0 else [])
            if r0 == 0: Q = Q[:-1]
            Q = np.array(Q); Q = Q if Modelo._normal(Q)[1] > 0 else Q[::-1]; m.cara(Q, uni(Modelo._normal(Q)), tono(Q.mean(0), r1_), 'Pelo')
def cactus(m, c, s=1.0, g=0.0, brazos=((1, .48), (-1, .62)), cosa=None):
    """Un vecino. cosa: sombrero, bigote, estrella o flor."""
    e = V(math.sin(g), 0, math.cos(g)); S = uni(np.cross(Y, e)); q = lambda x, y, z: c + (S*x + Y*y + e*z)*s; col = lambda u, k, cc, n: mz(CO['verdeo'], CO['verde'], lim_(.35 + .5*n[1] + .30*(k % 2))); aca = lambda y, r: np.array([q(0, y, 0) + (S*math.cos(a) + e*math.sin(a))*r*s*(1.0 if j % 2 else .84) for j, a in enumerate(TAU*(j + .5)/14 for j in range(14))])
    m.loft([aca(y, r) for y, r in ((-.05, .15), (.10, .175), (.7, .19), (1.15, .18), (1.36, .13), (1.43, .04))], col, 'Pelo', jit=.03)
    for x, h in brazos: m.tubo([q(x*.10, h, 0), q(x*.29, h, 0), q(x*.385, h + .07, 0), q(x*.40, h + .28, 0), q(x*.395, h + .46, 0), q(x*.395, h + .52, 0)], [.08*s, .088*s, .094*s, .090*s, .070*s, .020*s], col, 'Pelo', n=9, arriba=e, jit=.04)
    for j in range(24): a = 2.4*j; h = .14 + 1.12*j/24; d = S*math.sin(a) + e*math.cos(a); m.mechon(q(0, h, 0) + d*.165*s, uni(d + Y*.12), .060*s, .007*s, .006*s, CO['hueso'], CO['hueso'], arriba=Y, perfil=((0, 1), (1, 0)))
    if cosa:
        for x in (1, -1): m.gema(q(x*.065, 1.06, .172), uni(e + S*x*.3), .030*s, .010*s, OS, n=8, h2=.004)
    if cosa == 'sombrero': o = q(0, 1.40, 0); up = uni(Y - e*.08 + S*.08); T = uni(np.cross(S, up)); m.loft([ovalo(o + up*y*s, uni(np.cross(up, e)), T, w*s, w*s, n=14, p=2) for y, w in ((-.02, .22), (.0, .36), (.025, .36), (.03, .20), (.20, .17), (.24, .10))], lambda u, k, cc, n: CO['uva'] if .5 < u < .66 else MA[2]*1.05, jit=.03)
    if cosa in ('bigote', 'sombrero'): [m.mechon(q(x*.01, .955, .185), uni(S*x - Y*.25 + e*.2), .15*s, .040*s, .022*s, OS, OS, arriba=e, dobla=Y*.35) for x in (1, -1)]
    if cosa == 'estrella': rodela(m, q(.05, .74, .19), e, .085*s, .015*s, 5, CO['most'], 'Metal'); m.mechon(q(0, .96, .19), uni(S), .06*s, .012*s, .01*s, OS, OS, arriba=e)
    if cosa == 'flor': [m.gema(q(.10*math.sin(a), 1.43, .10*math.cos(a)), uni(Y + S*math.sin(a) + e*math.cos(a)), .075*s, .02*s, CO['rosa'], n=7) for a in np.linspace(0, TAU, 6)[:-1]]; bola(m, q(0, 1.46, 0), .05*s, CO['most'], n=7)
def barril(m, c, s=1.0, col=None): m.loft([ovalo(c + Y*y*s, X, Z, r*s, r*s, n=12, p=2) for y, r in ((0, .20), (.06, .225), (.32, .255), (.58, .225), (.64, .20))], lambda u, k, q, n: (col if col is not None else MA[2])*(1.0 if k % 2 else .86), jit=.04); [aro(m, c + Y*y*s, Y, r*s, .014*s, CO['metal'], n=14, n2=4, arriba=Z) for y, r in ((.12, .243), (.52, .243))]; m.loft([ovalo(c + Y*y*s, X, Z, .19*s, .19*s, n=12, p=2) for y in (.60, .625)], MA[1])
def cajon(m, c, s, g, txt=None, abierto=False):
    e = V(math.sin(g), 0, math.cos(g)); S = uni(np.cross(Y, e)); [m.caja(c + Y*s*(.18 + .33*j), S, Y, e, (s*.52, s*.155, s*.46), MA[(j*2 + 2) % 5], b=.10) for j in range(3)]; [m.caja(c + Y*s*.5 + S*x*s*.47 + e*z*s*.43, S, Y, e, (s*.07, s*.52, s*.07), MA[1], b=.15) for x in (1, -1) for z in (1, -1)]
    if txt: palabra(m, txt, c + Y*s*.52 + e*s*.475, S, Y, s*.40, s*.040, CO['rojo'], 'Pelo')
def rueda_(m, c, e, r, col=None):
    """Una rueda de carreta."""
    e = uni(e); S, T = marco(e, Y); col = MA[1] if col is None else col; aro(m, c, e, r, .045*r/.5, col, n=22, n2=5, arriba=Y); aro(m, c, e, r + .03*r/.5, .016, CO['metal'], n=22, n2=4, arriba=Y); [m.tubo([c, c + (S*math.cos(a) + T*math.sin(a))*r], [.026, .020], MA[2], n=5) for a in np.linspace(0, TAU, 11)[:-1]]; m.loft([ovalo(c + e*z, S, T, w, w, n=10, p=2) for z, w in ((-.09, .05), (-.05, .085), (.05, .085), (.09, .05))], MA[0], jit=.03)
def craneo(m, c, e, s=1.0):
    """La calavera de una vaca enorme, con su diente de oro."""
    e = uni(e); S = uni(np.cross(Y, e)); N = np.cross(e, S); q = lambda x, y, z: c + (S*x + N*y + e*z)*s; h = CO['hueso']
    m.loft([ovalo(q(0, y, z), S, N, w*s, k*s, n=10, p=2.3) for z, y, w, k in ((-.22, .20, .15, .12), (-.10, .22, .25, .18), (.08, .19, .22, .16), (.28, .11, .13, .11), (.46, .06, .12, .085), (.54, .04, .09, .05))], lambda u, k, cc, n: h*(1 if k % 2 else .92), jit=.05)
    for x in (1, -1): m.gema(q(x*.165, .235, .045), uni(S*x + N*.35 + e*.4), .070*s, .01*s, OS, n=9); m.gema(q(x*.045, .085, .53), uni(e + S*x*.3), .028*s, .008*s, OS, n=6); m.tubo([q(x*.20, .27, -.10), q(x*.42, .34, -.10), q(x*.62, .48, -.04), q(x*.66, .68, .02)], [.070*s, .060*s, .040*s, .006*s], lambda u, k, cc, n: mz(CO['gris'], h, u), n=8, jit=.04); [m.mechon(q(x*.05*(j + .6), -.01, .47 - .05*j), -N, .06*s, .022*s, .018*s, CO['most'] if (x, j) == (1, 0) else h, h, arriba=e, perfil=((0, 1), (1, .7))) for j in range(3)]
def aviso_(m, c, S, e, s=1.0, ceros=3, tacha=True):
    """Un afiche de SE BUSCA con su cara (y los ceros que él mismo le agregó)."""
    T = uni(np.cross(e, S)); q = lambda x, y, z=0.0: c + (S*x + T*y)*s + e*z; m.caja(c, S, T, e, (.20*s, .27*s, .006), CO['crema']*1.04, b=.05); palabra(m, 'SE BUSCA', q(0, .19, .010), S, T, .062*s, .0075*s, OS, 'Pelo')
    m.gema(q(0, .035, .008), e, .085*s, .004, CO['uva'], n=12, h2=.002); m.gema(q(0, .015, .012), e, .060*s, .004, CO['rosa']*1.1, n=10, h2=.002, aplana=.8); m.caja(q(0, .085, .014), S, T, e, (.125*s, .012*s, .003), CO['hueso'], b=.3); m.caja(q(0, .118, .014), S, T, e, (.060*s, .030*s, .003), CO['hueso'], b=.3); [m.mechon(q(x*.005, .0, .018), uni(S*x - T*.3), .06*s, .016*s, .004, OS, OS, arriba=e) for x in (1, -1)]
    palabra(m, '$7' + '0'*ceros, q(0, -.155, .010), S, T, .085*s, .010*s, CO['rojo'], 'Pelo'); m.gema(q(0, .25, .012), e, .014*s, .01, CO['metal'], 'Metal', n=6)
def tabla(m, a, b, e, w, col, g=.022): d = uni(b - a); m.caja((a + b)/2, d, uni(np.cross(e, d)), e, (float(np.linalg.norm(b - a))/2, w, g), col, b=.12)

def casa(m, a, r, w, h, col, frente, puerta=0.0, pw=.62, ph=1.55, ventanas=(), techo=1.0, lado=1):
    """Fachada de tablas con su frente falso, su porche y sus postes. Devuelve la función que ubica cosas en ella."""
    az = m.az; c = pol(a, r); e = uni(-pol(a, 1, 0, 0)); S = uni(np.cross(Y, e)); q = lambda x, y, z=0.0: c + S*x + Y*y + e*z; n = int(w/.21); d = w/n
    m.caja(q(0, h*.48, -.12), S, Y, e, (w/2 - .02, h*.48, .05), OS, b=.05); [m.caja(q(x*(w/2 - .03), h*.40, -.75), e, Y, S, (.66, h*.40, .04), MA[3], b=.05) for x in (1, -1)]
    for i in range(n):
        x = -w/2 + d*(i + .5); alto = h*(1.0 if abs(x) < w*.30 else .86) + az.uniform(-.03, .03); k = col*az.uniform(.80, 1.08) if az.random() < .62 else MA[int(az.random()*4.99)]*az.uniform(.9, 1.05); tr = [(0.0, alto)]
        for vx, vy, vw, vh in list(ventanas) + ([(puerta, ph/2, pw, ph/2 + .001)] if pw else []):
            if abs(x - vx) < vw/2 + d*.35: tr = [s_ for y0, y1 in tr for s_ in ((y0, min(y1, vy - vh)), (max(y0, vy + vh), y1)) if s_[1] - s_[0] > .05]
        for y0, y1 in tr: m.caja(q(x, (y0 + y1)/2, az.uniform(-.012, .012)), S, Y, e, (d/2 - .006, (y1 - y0)/2, .026), k, b=.10)
    m.caja(q(0, h*1.0 + .05, .02), S, Y, e, (w*.33, .055, .08), MA[1], b=.2); [m.caja(q(x*w*.42, h*.86 + .05, .02), S, Y, e, (w*.095, .050, .07), MA[1], b=.2) for x in (1, -1)]; [m.caja(q(x*(w/2 - .04), h*.43, .035), S, Y, e, (.05, h*.43, .035), MA[1], b=.2) for x in (1, -1)]
    for vx, vy, vw, vh in ventanas:
        [m.caja(q(vx + x*vw/2, vy, .045), S, Y, e, (.035, vh + .04, .03), MA[2], b=.2) for x in (1, -1)]; [m.caja(q(vx, vy + y*vh, .045), S, Y, e, (vw/2 + .06, .035, .035), MA[2], b=.2) for y in (1, -1)]; m.caja(q(vx, vy, -.05), S, Y, e, (vw/2, vh, .01), c_('#2c3a52', .7), b=.02); m.caja(q(vx, vy, -.03), S, Y, e, (.014, vh, .014), MA[2]); m.caja(q(vx, vy, -.03), S, Y, e, (vw/2, .014, .014), MA[2])
    if pw: [m.caja(q(puerta + x*(pw/2 + .02), ph/2, .05), S, Y, e, (.045, ph/2 + .03, .04), MA[2], b=.2) for x in (1, -1)]; m.caja(q(puerta, ph + .03, .05), S, Y, e, (pw/2 + .07, .045, .045), MA[2], b=.2)
    # el porche: tarima, postes y alero (con sus tablas faltantes)
    [m.caja(q(-w/2 + .16*(i + .5), .07, .48), S, Y, e, (.074, .045, .50), MA[(i*3) % 5]*az.uniform(.92, 1.05), b=.15) for i in range(int(w/.16))]; py = ph + .55*techo; [m.caja(q(x, py/2, .92), S, Y, e, (.045, py/2, .045), MA[1], b=.25) for x in (-w/2 + .08, -w*.17, w*.17, w/2 - .08)]
    for i in range(int(w/.24)):
        if az.random() > .10: x = -w/2 + .24*(i + .5); a_, b_ = q(x, py + .30, .04), q(x, py - .02 + az.uniform(-.02, .02), 1.08 + az.uniform(-.03, .05)); tabla(m, a_, b_, uni(np.cross(uni(b_ - a_), S))*(1 if np.cross(uni(b_ - a_), S)[1] > 0 else -1), .108, MA[int(az.random()*4.99)]*.96)
    [m.tubo([q(x, py - .28, .92), q(x + .22*s_, py - .02, .92)], [.022, .022], MA[1], n=5) for x, s_ in ((-w/2 + .08, 1), (w/2 - .08, -1))]; frente and frente(q, S, e); return q, S, e

CERCA = (g_(222), g_(262), 4.7)
CASAS = dict(saloon=(g_(150), R, 4.5, 3.5), correo=(g_(107), R - .1, 2.9, 2.7), banco=(g_(192), R + .1, 3.0, 2.9))
def en_casa(n, x, y, z=0.0): a, r = CASAS[n][:2]; c = pol(a, r); e = uni(-pol(a, 1, 0, 0)); S = uni(np.cross(Y, e)); return c + S*x + Y*y + e*z, S, e
MOL, FOG = pol(g_(228), 9.6), V(1.75, 0, -.95)
def pueblo(ruta):
    m = Modelo('Pueblo', 41); materiales(m); az = m.az; suelo(m); m.pieza('Cosas', (0, 0, 0))
    # huellas de carreta por la calle y la arena grabada a balazos
    for s in (1, -1): [m.cara(np.array([V(-7 + .5*i, .004, 1.9 + s*.34 + .16*math.sin(.5*i) - .05), V(-7 + .5*i, .004, 1.9 + s*.34 + .16*math.sin(.5*i) + .05), V(-6.5 + .5*i, .004, 1.9 + s*.34 + .16*math.sin(.5*i + .5) + .05), V(-6.5 + .5*i, .004, 1.9 + s*.34 + .16*math.sin(.5*i + .5) - .05)]), Y, AR[3]*.93, 'Pelo') for i in range(30)]
    for k in range(34): p = pol(az.uniform(0, TAU), 1.9 + 4.4*az.random()); m.gema(p, uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), az.uniform(.03, .10), az.uniform(.015, .05), PI_[k % 3], n=6, h2=.01, jit=.10)
    def saloon(q, S, e):
        m.caja(q(0, 3.02, .10), S, Y, e, (1.30, .30, .035), CO['teal']*.92, b=.08); m.caja(q(0, 3.02, .085), S, Y, e, (1.36, .36, .03), CO['most']*.90, b=.08); palabra(m, 'SALOON', q(0, 3.02, .150), S, Y, .40, .042, CO['hueso']*1.12, 'Pelo', sep=.98)
        [m.gema(q(x, y, .16), e, .026, .008, OS, n=8) for x, y in ((-1.12, 3.16), (.62, 2.84), (1.16, 3.10))]; [bola(m, q(x, 3.66, .02), .10, CO['most'], n=9) for x in (-1.3, 1.3)]; bola(m, q(0, 3.70, .02), .13, CO['rojo'], n=9); aviso_(m, q(-1.02, 1.12, .055), uni(S + Y*.05), e, 1.15); aviso_(m, q(.98, 1.22, .055), uni(S - Y*.07), e, 1.0, 2)
        barril(m, q(1.72, .11, .50)); barril(m, q(2.06, 0, 1.30), .9); m.tubo([q(-1.62, .11, .40), q(-1.62, .62, .36)], [.03, .03], MA[1], n=5); m.caja(q(-1.62, .46, .42), S, Y, e, (.36, .03, .20), MA[2], b=.2); m.caja(q(-1.62, .78, .22), S, uni(Y - e*.2), uni(e + Y*.2), (.36, .26, .025), MA[2], b=.2); [m.caja(q(-1.62 + x, .22, .42), S, Y, e, (.03, .22, .18), MA[1], b=.2) for x in (-.30, .30)]          # el banquito donde toca la armónica
    a, r, w, h = CASAS['saloon']; casa(m, a, r, w, h, CO['rojo'], saloon, 0, .95, 1.62, [(-1.55, 1.95, .62, .34), (1.55, 1.95, .62, .34), (-.0, 2.45, .5, .20)])
    def correo(q, S, e):
        m.caja(q(0, 2.62, .10), S, Y, e, (.92, .22, .03), CO['crema'], b=.08); palabra(m, 'CORREO', q(0, 2.62, .140), S, Y, .28, .030, CO['azul']*.9, 'Pelo', sep=.98)
        p = q(-.95, .11, .55); m.caja(p + Y*.42, S, Y, e, (.05, .42, .05), MA[1], b=.2); m.loft([ovalo(p + Y*1.0 + e*z, S, Y, .16, .17, n=10, p=2.8) for z in (-.24, .24)], CO['rojo'], jit=.04); corazon(m, p + Y*1.0 + e*.255, e, .085, .012, CO['rosa']*1.15, 'Pelo'); [m.caja(p + Y*(1.20 + .03*j) + S*(.03*j - .04) + e*.10, uni(S + e*.2*j), Y, uni(e - S*.2*j), (.11, .008, .08), CO['hueso'], b=.05) for j in range(4)]; m.caja(p + Y*1.10 + S*.18, S, Y, e, (.01, .10, .03), CO['most'])          # el buzón, rebalsado de cartas para ella
        [m.caja(q(.85 + .05*j, .15 + .028*j, .62), uni(S + e*(.3*j - .5)), Y, uni(e - S*(.3*j - .5)), (.12, .012, .08), CO['hueso']*(.95 + .03*(j % 2)), b=.05) for j in range(6)]; corazon(m, q(1.12, .33, .62), Y, .04, .01, CO['rojo'], 'Pelo')
    a, r, w, h = CASAS['correo']; casa(m, a, r, w, h, CO['azul'], correo, .25, .66, 1.5, [(-.72, 1.25, .52, .32)])
    def banco(q, S, e):
        m.caja(q(0, 2.60, .10), S, Y, e, (.95, .24, .03), CO['uva'], b=.08); palabra(m, 'BANCO', q(0, 2.60, .140), S, Y, .32, .034, CO['most'], 'Pelo', sep=.98); [tabla(m, q(-.36, y - s*.16, .09), q(.36, y + s*.16, .09), e, .065, MA[(k*2) % 5]) for k, (y, s) in enumerate(((.55, 1), (.95, -1), (1.30, 1)))]
        c = q(.92, .11, .50); m.caja(c + Y*.34, S, Y, e, (.34, .34, .30), CO['metal']*.8, 'Metal', b=.12); aro(m, c + Y*.36 + e*.32, e, .10, .018, CO['most'], 'Metal', n=12, n2=5, arriba=Y); [m.tubo([c + Y*.36 + e*.33, c + Y*.36 + e*.33 + (S*math.cos(g) + Y*math.sin(g))*.15], [.014, .012], CO['most'], 'Metal', n=5) for g in (.4, 2.5, 4.6)]; [dinamita(m, c + S*(-.10 + .10*j) + Y*.76, Y, .20, .045) for j in range(3)]; aviso_(m, q(-.92, 1.20, .055), S, e, 1.1, 1)
    a, r, w, h = CASAS['banco']; casa(m, a, r, w, h, MA[2], banco, 0, .70, 1.55, [(.98, 1.70, .5, .26)])
    # el estanque de agua, sobre sus cuatro patas
    c = pol(g_(82), 9.6); L = [c + V(x*.72, 0, z*.72) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; T = [c + V(x*.52, 2.6, z*.52) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; [m.tubo([p, q], [.075, .065], MA[1], n=6) for p, q in zip(L, T)]; [m.tubo([L[i]*.85 + T[i]*.15, T[(i + 1) % 4]*.85 + L[(i + 1) % 4]*.15], [.03, .03], MA[0], n=5) for i in range(4)]
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=18, p=2) for y, r in ((2.6, .92), (2.64, .95), (4.1, .88), (4.12, .95), (4.16, .95), (4.85, .06))], lambda u, k, q, n: (MA[(k*2) % 5]*1.02 if u < .62 else CO['oxido']*(1 if k % 2 else .9)), jit=.05); [aro(m, c + Y*y, Y, r, .022, CO['metal'], n=20, n2=4, arriba=Z) for y, r in ((2.9, .955), (3.4, .935), (3.85, .915))]
    # la torre del molino (las aspas van aparte, porque giran)
    c = MOL; L = [c + V(x*.62, 0, z*.62) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; T = [c + V(x*.13, 4.6, z*.13) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; [m.tubo([p, q], [.05, .035], MA[1], n=5) for p, q in zip(L, T)]; [m.tubo([mz(L[i], T[i], u), mz(L[(i + 1) % 4], T[(i + 1) % 4], u)], [.022, .022], MA[0], n=4) for i in range(4) for u in (.25, .50, .75)]
    # la cerca, con sus latas para practicar (dos ya cayeron)
    g0, g1, r = CERCA; n = 5; po = [pol(g0 + (g1 - g0)*i/(n - 1), r) for i in range(n)]; [m.caja(p + Y*.44, *[uni(v) for v in (np.cross(Y, p - pol(0, 0)), Y, p - pol(0, 0))], (.055, .46, .055), MA[1], b=.25) for p in po]; [tabla(m, a + Y*y + Y*az.uniform(-.03, .03), b + Y*y + Y*az.uniform(-.03, .03), uni(-(a + b)/2 + pol(0, 0)), .055, MA[(i*2 + k) % 5]) for i, (a, b) in enumerate(zip(po[:-1], po[1:])) for k, y in enumerate((.40, .74))]
    for k, (i, u) in enumerate(((0, .3), (0, .75), (1, .5), (2, .25), (3, .4), (3, .8))): p = mz(po[i], po[i + 1], u) + Y*.80; m.loft([ovalo(p + Y*y, X, Z, .062, .062, n=10, p=2) for y in (0, .17)], (CO['rojo'], CO['metal'], CO['teal'])[k % 3], 'Metal', jit=.05); m.gema(p + Y*.09 + uni(pol(0, 0) - p)*.064, uni(pol(0, 0) - p), .016, .003, OS, n=6)
    # los vecinos
    for a, r, s, g, co in ((84, 5.0, 1.10, -100, 'estrella'), (131, 5.6, .92, -52, None), (171, 6.0, 1.0, -8, 'bigote'), (208, 6.1, 1.22, 30, 'sombrero'), (66, 6.6, 1.3, -110, None), (268, 6.6, 1.2, 80, 'flor'), (283, 5.8, .8, 100, None)): cactus(m, pol(g_(a), r), s, g_(g), cosa=co)
    for k in range(17): a = (38 + 270*((k*.618) % 1)); cactus(m, pol(g_(a), 11.5 + 9*((k*.37) % 1), .1), 1.0 + .7*((k*.23) % 1), k, brazos=((1, .5),) if k % 3 else ((1, .48), (-1, .66)))
    craneo(m, pol(g_(94), 4.1), V(-.75, .10, .55), 1.05); rueda_(m, pol(g_(203), 5.3, .52), uni(V(.35, .30, .9)), .50); cajon(m, pol(g_(116), 5.0), .52, g_(-50), 'TNT'); cajon(m, pol(g_(120.5), 5.05) + Y*.0, .44, g_(-20)); [dinamita(m, pol(g_(116), 5.0) + V(-.12 + .09*j, .60, .02*j), uni(V(.2*(j - 1), 1, .1)), .24, .042) for j in range(4)]
    a, S, e = en_casa('saloon', 0, 0, 2.1); [m.caja(a + S*x + Y*.42, S, Y, e, (.05, .42, .05), MA[1], b=.25) for x in (-2.05, -1.05)]; m.tubo([a - S*2.35 + Y*.74, a - S*.75 + Y*.74], [.045, .045], MA[2], n=7); c = a - S*1.55 + e*.42; m.loft([ovalo(c + Y*y, S, e, w, d, n=12, p=5) for y, w, d in ((0, .46, .17), (.30, .56, .22), (.30, .50, .165), (.24, .48, .15))], lambda u, k, q, n: MA[2] if u < .8 else c_('#4b8a94', .7), jit=.04)          # el palenque y el abrevadero
    # la fogata: piedras y leños (las llamas van aparte, de noche)
    [m.gema(FOG + V(math.sin(w)*.24, .03, math.cos(w)*.24), uni(V(math.sin(w), 1.2, math.cos(w))), .085, .06, PI_[k % 3]*.8, n=7, h2=.02, jit=.10) for k in range(9) for w in [TAU*k/9]]; [m.tubo([FOG + V(math.sin(w)*.20, .03, math.cos(w)*.20), FOG + V(-math.sin(w)*.03, .20, -math.cos(w)*.03)], [.030, .024], MA[k % 3]*.8, n=6) for k in range(5) for w in [TAU*k/5 + .3]]; [m.gema(FOG + V(math.sin(w)*.08, .03, math.cos(w)*.08), Y, .08, .03, c_('#4a3a40', .6), n=6) for w in (0, 2, 4)]
    m.hornear_luz(sin_piezas=['Piso'], sin_mats=('Farol', 'Fuego0', 'Fuego1'), **LUZ); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def cosas(ruta):
    """Lo que se mueve: las aspas del molino, las puertas del saloon, los letreros que cuelgan y las llamas de la fogata."""
    m = Modelo('Moviles', 43); materiales(m); o = MOL + Y*4.72; e = uni(pol(0, 0) - MOL); e = uni(V(e[0], 0, e[2])); S = uni(np.cross(Y, e)); o = o + e*.24; m.pieza('Molino', o)
    for k in range(14): a = TAU*k/14; d = S*math.sin(a) + Y*math.cos(a); t = S*math.cos(a) - Y*math.sin(a); k % 14 == 5 or m.caja(o + d*.68, uni(t + e*.45), d, uni(e - t*.45), (.105, .40, .010), (CO['hueso'] if k % 7 else CO['rojo'])*.96, b=.1)
    aro(m, o, e, .70, .014, CO['metal'], n=24, n2=4, arriba=Y); bola(m, o, .10, CO['oxido'], n=8)
    m.pieza('Veleta', MOL + Y*4.72); m.tubo([o - e*.1, o - e*1.15], [.03, .02], CO['metal'], n=5); m.caja(o - e*1.35, e, Y, S, (.34, .20, .012), CO['teal'], b=.1); palabra(m, '7', o - e*1.33 + S*.02, -e, Y, .28, .026, CO['hueso'], 'Pelo'); palabra(m, '7', o - e*1.33 - S*.02, e, Y, .28, .026, CO['hueso'], 'Pelo')
    for s, n in ((1, 'PuertaD'), (-1, 'PuertaI')):
        b, S, e = en_casa('saloon', s*.47, 0, .05); m.pieza(n, b + Y*.9); c = b - S*s*.235 + Y*.86; [m.caja(c + S*x*.205, S, Y, e, (.026, .43 - .0*x, .022), CO['teal']*.95, b=.2) for x in (1, -1)]; [m.caja(c + Y*y, S, Y, e, (.21, .030, .022), CO['teal']*.95, b=.2) for y in (-.40, .0, .40)]; [m.caja(c + Y*(-.36 + .072*k + (.05 if k > 4 else 0)), S, uni(Y - e*.7), uni(e + Y*.7), (.19, .030, .006), CO['teal']*.82, b=.1) for k in range(10)]
    b, S, e = en_casa('saloon', 0, 2.36, .92); m.pieza('Letrero', b); [m.tubo([b + S*x, b + S*x - Y*.20], [.010, .010], CO['metal'], n=4) for x in (-.36, .36)]; m.caja(b - Y*.34, S, Y, e, (.52, .145, .022), MA[2]*1.05, b=.12); [palabra(m, q, b - Y*.34 + S*x + e*.03, S, Y, .15, .018, CO['rojo'], 'Pelo') for q, x in (('S', -.40), ('N', -.13), ('L', .11), ('E', .25), ('Y', .40))]; m.tubo([b - Y*.27 + S*-.265 + e*.03, b - Y*.41 + S*-.265 + e*.03], [.018, .018], CO['rojo'], n=5)          # la I va sin remates: con ellos se leía una T
    b, S, e = en_casa('correo', .95, 1.92, .92); m.pieza('Letrero2', b); [m.tubo([b + S*x, b + S*x - Y*.10], [.009, .009], CO['metal'], n=4) for x in (-.13, .13)]; m.caja(b - Y*.24, S, Y, e, (.19, .14, .02), CO['crema'], b=.12); corazon(m, b - Y*.24 + e*.022, e, .085, .010, CO['rojo'], 'Pelo')
    m.pieza('Matojo', V(0, 0, 0), escala=.002)          # el que cruza la calle en el duelo
    for k in range(26): a = 2.4*k; b = math.acos(1 - 2*(k + .5)/26); u = V(math.sin(b)*math.cos(a), math.cos(b), math.sin(b)*math.sin(a)); w = uni(np.cross(u, V(.3, .8, .5))); v = np.cross(w, u); m.tubo([(u*math.cos(q) + w*math.sin(q))*.24 + v*.05*math.sin(q*2) for q in np.linspace(0, 2.6, 7)], [.010]*7, MA[k % 5]*1.15, n=4)
    m.pieza('Fuego', FOG + Y*.08, escala=.002)
    for k in range(9): a = 2.4*k; r = .03 + .085*(k % 3 > 0); p = FOG + V(math.sin(a)*r, .07, math.cos(a)*r); L = (.44, .30, .24)[k % 3]; m.mechon(p, uni(V(-math.sin(a)*.12, 1, -math.cos(a)*.12)), L, .055, .05, WHITE, WHITE, arriba=X, dobla=V(math.cos(a), 0, math.sin(a))*.18, mat=('Fuego0', 'Fuego1', 'Fuego1')[k % 3], perfil=((0, .5), (.3, 1), (1, 0)), jit=0, jit_p=0)
    m.hornear_luz(sin_mats=('Farol', 'Fuego0', 'Fuego1'), **LUZ); m.clip('Quieto', .1, lambda t: {'Molino': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def camino(ruta):
    """La huella junto a la línea del tren (de z = -13 a 13), para las marchas."""
    m = Modelo('Camino', 47); materiales(m); az = m.az; L = 13.0; m.pieza('Piso', (0, 0, 0)); xs = [-16, -11, -7.5, -5, -3.4, -2.2, -1.3, -.6, .1, .8, 1.5, 2.3, 3.2, 4.4, 6, 8.5, 12, 18]; al = lambda x, z: (max(0, abs(x) - 4)**1.25)*.045*(1 + .7*math.sin(z*.55 + x*.4)); n = 46; zs = np.linspace(-L - 9, L + 9, n)
    for i in range(len(xs) - 1):
        for j in range(n - 1): Q = np.array([V(x, al(x, z), z) for x, z in ((xs[i], zs[j]), (xs[i], zs[j + 1]), (xs[i + 1], zs[j + 1]), (xs[i + 1], zs[j]))]); c = Q.mean(0); m.cara(Q, uni(Modelo._normal(Q)), mz(AR[0], AR[int(az.random()*3.99)], .6)*(1 - .07*(abs(c[0]) < 1.0))*(.94 + .10*(.5 + .5*math.sin(c[0]*1.7 + c[2]*1.1)))*az.uniform(.97, 1.02), 'Pelo')
    m.pieza('Cosas', (0, 0, 0)); z = -L - 5
    while z < L + 5: m.caja(V(2.75, .035, z), X, Y, Z, (.62, .045, .085), MA[int(az.random()*4.99)]*.95, b=.2); z += .42
    for x in (2.40, 3.10): m.caja(V(x, .115, 0), Z, Y, X, (L + 5, .045, .030), CO['metal']*.95, 'Metal', b=.1)
    for k in range(8):          # los postes del telégrafo, con sus cables
        z = -L - 3 + 4.4*k; p = V(4.6, .02, z); m.tubo([p, p + Y*3.5], [.075, .055], MA[1], n=6); m.caja(p + Y*3.2, X, Y, Z, (.42, .045, .05), MA[0], b=.2); [bola(m, p + V(x, 3.30, 0), .045, CO['teal'], n=6) for x in (-.36, .36)]
        if k < 7: [m.tubo([p + V(x, 3.33 - .32*4*u*(1 - u), 4.4*u) for u in np.linspace(0, 1, 8)], [.009]*8, OS, n=4) for x in (-.36, .36)]
        if k % 3 == 1: aviso_(m, p + V(-.09, 1.35, 0), Z, -X, 1.1, k % 4)
    for k in range(26): z = -L - 5 + 1.45*k; s = 1 if k % 3 else -1; x = (5.8 + 5.5*((k*.618) % 1))*s; s > 0 and cactus(m, V(x, al(x, z), z), 1.0 + .5*((k*.37) % 1), -1.4, brazos=((1, .5),) if k % 2 else ((1, .48), (-1, .66)), cosa=(None, 'sombrero', None, 'bigote', 'estrella', None, 'flor')[k % 7])
    for k in range(7): z = -L + 3.9*k; (craneo(m, V(1.75, .0, z), V(-1, .1, .2), .75), rueda_(m, V(1.80, .42, z), uni(V(-1, .35, .2)), .42), barril(m, V(1.72, 0, z), .85), cajon(m, V(1.78, 0, z), .42, -1.4, 'TNT'))[0] if False else [lambda: craneo(m, V(1.72, .0, z), V(-1, .1, .2), .75), lambda: rueda_(m, V(1.80, .42, z), uni(V(-1, .35, .2)), .42), lambda: barril(m, V(1.72, 0, z), .85), lambda: cajon(m, V(1.78, 0, z), .42, -1.4, 'TNT')][k % 4]()
    for k in range(60): p = V(az.uniform(-3.2, 2.0), 0, az.uniform(-L - 4, L + 4)); abs(p[0]) > .9 and m.gema(p, uni(V(az.uniform(-.2, .2), 1, 0)), az.uniform(.03, .10), az.uniform(.015, .05), PI_[k % 3], n=6, h2=.01, jit=.10)
    m.hornear_luz(sin_piezas=['Piso'], **LUZ); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

# ------------------------------------------------------------------------------ el cielo, pintado: triángulos que brillan solos
SOL = (125.0, 10.0, 5.2); LUNA = (164.0, 17.0, 2.6)          # azimut, altura y radio, en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): c = rgb(h)*k; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
TARDE = [(-30, '#b98a6a'), (-9, '#c69874'), (-2, '#e0b68c'), (0, '#f7dcae'), (3, '#f8d6a6'), (7, '#f2c098'), (13, '#dca6a0'), (22, '#ac90ae'), (36, '#7076a6'), (90, '#454f84')]
NOCHE_ = [(-30, '#141430'), (-9, '#1a1a3a'), (-2, '#24234a'), (0, '#3a3264'), (4, '#2e2c5e'), (10, '#20244f'), (20, '#161c42'), (90, '#0c1030')]
MEDIO = [(-30, '#c79a72'), (-9, '#cfa27a'), (-2, '#dcb890'), (0, '#f2e2c0'), (4, '#d9e2d2'), (10, '#a9ccd4'), (22, '#74abc8'), (90, '#4a86b4')]
def cielo(q=0.0):
    """(T, C, E, M) para el estudio."""
    az = np.random.default_rng(9); T, E = [], []; no, me = max(0.0, q), max(0.0, -q); f = lambda K, e: np.array([np.interp(e, [k[0] for k in K], np.array([lin(k[1]) for k in K])[:, i]) for i in range(3)]); w_ = (1 - no)**2.6*(1 - me)
    grad = lambda e: f(TARDE, e)*w_ + f(NOCHE_, e)*(1 - (1 - no)**2.6)*1.15 + f(MEDIO, e)*me*.86
    def al(c): c = np.asarray(c); return c*(w_ + me*1.05) + float(np.mean(c))*np.array([.24, .27, .74])*.55*(1 - (1 - no)**2.6)
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(c)
    el = [-30, -14, -8, -4, -2, -1, 0, 1, 2, 3.5, 5, 7, 9, 11.5, 14, 18, 23, 32, 48, 80]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-((((a0 + 2.5) - SOL[0] + 180) % 360 - 180)/30)**2 - ((m_ - SOL[1])/10)**2); gl = math.exp(-((((a0 + 2.5) - LUNA[0] + 180) % 360 - 180)/16)**2 - ((m_ - LUNA[1])/9)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.97, 1.04) + lin('#ffd9a0')*.22*g*w_ + lin('#9ad8ff')*.06*gl*no)
    for _ in range(380):
        a, e = az.uniform(0, 360), 5 + 40*az.random()**1.1; s = az.uniform(.05, .12)*(1 + 1.6*(az.random() < .08)); br = az.uniform(.35, 1.0)*(.80*max(0, no - .15)/.85 + .10*w_*lim_((e - 26)/12)); c = lin(('#fff4d8', '#dfe4ff', '#cdeaff')[int(az.random()*2.99)])*br + grad(e)*(1 - br)
        if br < .03 or math.hypot(a - LUNA[0], e - LUNA[1]) < LUNA[2] + 1.0: continue
        for q_ in (0, 90): cara([_dir(a + s*math.cos(math.radians(q_ + w))*l, e + s*math.sin(math.radians(q_ + w))*l, 58) for w, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
    disco = lambda A, H, r, d, c, n=34: cara([_dir(A + r*math.cos(TAU*i/n)/math.cos(math.radians(H)), H + r*math.sin(TAU*i/n), d) for i in range(n)], c)
    if no < .55:          # el sol grande de la tarde (al mediodía está arriba y no se ve)
        b = (1 - no/.55)*(1 - me); [disco(SOL[0], SOL[1] - 14*no, SOL[2]*k, 57.6 - .1*i, grad(SOL[1])*(1 - q_*b) + lin('#ffd98a')*q_*b) for i, (k, q_) in enumerate(((1.55, .14), (1.26, .28), (1.0, .92)))]
    if no > .3:
        b = lim_((no - .3)/.4); [disco(LUNA[0], LUNA[1], LUNA[2]*k, 57.2 - .1*i, grad(LUNA[1])*(1 - q_*b) + lin(h)*q_*b) for i, (k, q_, h) in enumerate(((1.7, .06, '#cfe6ff'), (1.35, .12, '#cfe6ff'), (1.0, .88, '#fff0cc')))]; [disco(LUNA[0] + x, LUNA[1] + y, r, 56.7, lin('#e3cfa8')*.88*b + grad(LUNA[1])*(1 - b), 12) for x, y, r in ((-.9, .6, .55), (.7, -.8, .75), (.9, 1.0, .35), (-.5, -1.2, .30))]
    def nube(a, e, w, h, c, d=54.0): up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.7*(.55 + .45*abs(math.sin(u*9 + a)))) for u in np.linspace(0, 1, 13)]; [cara([_dir(p[0], e - .12*h, d), _dir(p2[0], e - .12*h, d), _dir(*p2, d), _dir(*p, d)], al(c)*(1 - .3*no) + grad(e)*.0) for p, p2 in zip(up[:-1], up[1:])]
    for a, e, w, h, c in ((158, 12.6, 15, .8, '#f0a87c'), (118, 14.5, 17, 1.0, '#d98a80'), (182, 9.5, 16, .9, '#e8a07a'), (96, 9.0, 15, .9, '#e09a78'), (205, 15, 19, 1.2, '#a8708a'), (138, 20, 20, 1.2, '#a06a88'), (72, 16, 18, 1.2, '#a8708a'), (240, 12, 16, 1.0, '#c08080'), (20, 13, 18, 1.2, '#9a6a88'), (300, 14, 18, 1.1, '#9a6a88')): nube(a, e, w, h, lin(c))
    def mesa(a, w, h, c, d, es=.72):          # las mesas del desierto, con sus vetas y su falda
        P = [(0, 1), (.30, .92), (.42, .80), (1.0, es)]; lo = lambda y: np.interp(y/h, [p[0] for p in P], [1.45, 1.05, .92, es]); ys = [-3, 0, h*.30, h*.42, h*.60, h*.78, h]
        for i, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
            for s in np.linspace(-1, .75, 8): k = (1.0, .93, 1.08, .90, 1.04, .96)[i]*(1.12 - .30*lim_((s + 1)/2)); cara([_dir(a + s*w*lo(max(0, y0)), y0, d), _dir(a + (s + .25)*w*lo(max(0, y0)), y0, d), _dir(a + (s + .25)*w*lo(y1), y1, d), _dir(a + s*w*lo(y1), y1, d)], al(c)*k)
    for a, w, h, c, d in ((108, 9, 8.6, '#d3917c', 52), (172, 10, 9.6, '#cc8876', 52), (150, 5, 5.6, '#dba488', 53), (214, 9, 7.6, '#c48478', 52), (70, 9, 7.4, '#c48478', 52), (133, 3.0, 6.8, '#c07c70', 50), (190, 2.4, 7.6, '#b87268', 49), (88, 3.0, 8.4, '#b87268', 49), (252, 8, 7, '#bc8078', 52), (30, 9, 7, '#bc8078', 52), (330, 10, 6, '#bc8078', 52), (295, 6, 7, '#bc8078', 52)): mesa(a, w, h, lin(c)*.82, d, .80 if w > 4 else .62)
    for k, (a, e) in enumerate(((126, 17.5), (130.5, 19.0), (121, 20.5))): [cara([_dir(a, e, 47), _dir(a + s*.75, e + .42, 47), _dir(a + s*1.6, e + .10, 47), _dir(a + s*.75, e + .18, 47)], al(lin('#3a2440'))) for s in (1, -1)]          # tres jotes dando vueltas
    T, E = np.array(T), np.array(E); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]          # todas de cara al centro: si no, les cae la luz del borde
    return T, np.zeros((len(T), 3)), E, np.zeros(len(T))
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pistolero_video'; os.makedirs(d, exist_ok=True); L = sys.argv[2:] or ['pueblo', 'cosas', 'camino']; [print(n, globals()[n](f'{d}/{n}.glb')) for n in L]
