"""Recluta de trapo: el rival de práctica del Lince Comando. Un saco de entrenar con brazos y piernas de verdad, para que se le puedan torcer las
muñecas, cargarlo en la cadera, barrerle la pierna y tirarlo al suelo.

Lleva casaca azul de recluta con un blanco en el pecho, un plato de perro de casco, orejas de trapo y ojos de botón. Le sale paja por todos lados.
Usa el mismo motor que el lince (marcial.py). No va al juego: ahí el rival es el jugador.

Uso: python3 herramientas/recluta.py salida.glb -
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura
from marcial import pie, mano, lugar, lim, giro, LADO, I3
from comando import Masa, malla, esp, lim_

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
A0, A1, A2, A3 = (rgb(c) for c in ('#ecd3a2', '#d4b27a', '#aa8450', '#6f5230'))          # arpillera
P0, P1 = rgb('#ffe083'), rgb('#d9a53c')                                                  # paja
U0, U1, U2, U3 = (rgb(c) for c in ('#8fb1e6', '#5b84cc', '#3c5c9c', '#22365f'))          # casaca azul
M0, M1, M2 = (rgb(c) for c in ('#7cc0f5', '#2f86d8', '#1b548f'))                         # plato
B0, B1, NEGRO, ROJO, ROJ2, CAF, CAF2 = (rgb(c) for c in ('#fffaf0', '#dcd3c2', '#1c161a', '#e23a34', '#9c1d22', '#7a5638', '#4b3220'))
LEN = rgb('#ff8f9a')

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Metal', (.58, .58, .60), met=.36, rug=.32); m.material('Tinta', (.10, .10, .10), rug=.5); m.material('Ojo', (.42, .42, .42), emis=(.20, .20, .19), rug=.4)
def saco(c, n, u=0, v=0):
    f = min(1, max(0, .5 + .5*float(n[1]))); b = mz(A2, A1, min(1, f*1.8)) if f < .55 else mz(A1, A0, (f - .55)*2); r = ruido(c, 21, 3); return mz(b, A3, .30) if r > .76 else b
def azul(c, n, u=0, v=0):
    f = min(1, max(0, .5 + .5*float(n[1]))); b = mz(U2, U1, min(1, f*1.7)) if f < .6 else mz(U1, U0, (f - .6)*1.8); r = ruido(c, 15, 6); return mz(b, U3, .28) if r > .74 else b

saco4 = lambda u, k, c, n: saco(c, n)

TOR = Masa(elip((0, .820, 0), (.158, .120, .112)), (elip((.105, .892, -.010), (.088, .044, .062)), .05), (elip((-.105, .892, -.010), (.088, .044, .062)), .05), (elip((0, .665, .004), (.126, .110, .104)), .08), (elip((0, .530, 0), (.132, .082, .108)), .06))
def tor(y, az, s=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .5, s)
VUELTA = [360*k/24 for k in range(24)]; HC = V(0, 1.105, .010)
CAB = Masa(elip((0, 1.105, .004), (.156, .158, .150)), (elip((0, 1.060, .100), (.082, .062, .080)), .06))
def cara_(az, el, s=0.0): return CAB.desde(HC, az, el, s)

def tronco(m):
    m.pieza('Cadera', (0, .525, 0), 'Recluta'); P = np.array([[V(0, .442, 0)]*24] + [np.array([tor(y, a, .002) for a in VUELTA]) for y in (.456, .485, .525, .570, .600)]); P[1] = V(0, .456, 0) + (P[1] - V(0, .456, 0))*.8; malla(m, P, saco, 'Tela', cv=True, ref=(0, .52, 0))
    cordel(m, [tor(.585, a, .010) for a in np.linspace(0, 360, 30)], .0105, [P1, A2], 'Tela'); p = tor(.585, 30, .016); [cordel(m, [p, p + V(s*.012, -.035, .010), p + V(s*.020, -.075, .006)], .0075, [P1, A2], 'Tela') for s in (1, -1)]
    m.pieza('Cintura', (0, .630, 0), 'Cadera'); malla(m, np.array([[tor(y, a, .004) for a in VUELTA] for y in (.565, .600, .640, .680, .715)]), saco, 'Tela', cv=True, ref=(0, .64, 0)); costura(m, [(tor(y, 0, .006), Z, X) for y in np.linspace(.585, .700, 6)], .012, .0032, CAF2, 'Tela')
    m.pieza('Pecho', (0, .710, 0), 'Cintura'); m.pieza('Torax', (0, .82, .01), 'Pecho'); filas = [('y', y) for y in (.632, .66, .70, .745, .79, .835)] + [('e', e) for e in (12, 28, 46, 66, 86)]; tp = lambda a, e, s: TOR.desde(V(0, .840, 0), a, e, s, .6)
    P = np.array([[tor(q, a, .010 + (.012 if i == 0 else 0) + .003*math.sin(math.radians(a*6) + i)) if k == 'y' else tp(a, q, .010) for a in VUELTA] for i, (k, q) in enumerate(filas)]); N = normales(P, (0, .80, 0), cv=True); pano(m, P, N, .009, azul, cv=True, dorso=U3, borde=U3); m.tubo([p + n*.006 for p, n in zip(P[0], N[0])] + [P[0][0] + N[0][0]*.006], [.0065]*25, U3, 'Tela', n=5, tapas=(False, False))
    # el blanco pintado en el pecho y dos parches
    c = tor(.800, 0, .022); E = lambda x, y, h: TOR.rayo(V(x, c[1] + y, 0), Z, .5, .0205 + h); ci = lambda r, h: np.array([E(r*math.cos(a), r*math.sin(a), h) for a in (TAU*(k + .5)/20 for k in range(20))])
    for r, h, col in ((.082, .001, B0), (.060, .0030, ROJO), (.038, .0050, B0), (.017, .0070, ROJO)): m.loft([ci(r, h - .006), ci(r, h), ci(.002, h + .0006)], col, 'Tela', (False, True), jit=.03)
    q = lambda x, y, h: TOR.rayo(V(x, .70 + y, 0), -Z, .5, .021 + h); G = np.array([[q(x, y, 0) for x in np.linspace(-.045, .035, 4)] for y in np.linspace(-.030, .035, 4)]); pano(m, G, np.broadcast_to(-Z, G.shape), .004, lambda c_, n, u, v: A0 if (int(u*3) + int(v*3)) % 2 else ROJ2, borde=A2)
    for a in range(0, 360, 30): m.mechon(V(0, .950, 0) + rumbo(a, 0)*.055, uni(rumbo(a, 0)*1.1 + Y*(.25 + .2*math.sin(a))), .060, .009, .006, P1, P0, arriba=Y, mat='Tela')          # paja del cuello
    m.pieza('Cuello', (0, .930, 0), 'Pecho'); m.loft([ovalo((0, y, 0), X, Z, r, r, n=12) for y, r in ((.900, .058), (.940, .054), (1.000, .060))], saco4, 'Tela'); cordel(m, [V(math.sin(g)*.060, .952, math.cos(g)*.060) for g in np.linspace(0, TAU, 16)], .0085, [ROJO, ROJ2], 'Tela')
    p = V(0, .575, -.108); pa = 'Cadera'
    for i in range(3): m.pieza(f'Rabo{i}', p, pa); pa = f'Rabo{i}'; q = p + V(0, .018*i - .004, -.048); cordel(m, [p, mz(p, q, .5), q], .014 - .002*i, [P1, A2], 'Tela'); p = q
    [m.mechon(p, uni(V(x, y, -1)), .055, .009, .006, P1, P0, arriba=Y, mat='Tela') for x, y in ((0, 0), (.5, .3), (-.5, .3), (.3, -.5), (-.3, -.5))]

def cabeza(m):
    m.pieza('Cabeza', (0, .975, 0), 'Cuello'); az = [360*k/22 for k in range(22)]; P = np.array([[cara_(a, e) for a in az] for e in (-88, -66, -46, -28, -12, 3, 18, 34, 50, 68, 88)]); malla(m, P, saco, 'Tela', cv=True, ref=HC, jit=.05)
    costura(m, [(cara_(180, e, .002), CAB.normal(cara_(180, e)), X) for e in np.linspace(-40, 40, 7)], .013, .0034, CAF2, 'Tela'); costura(m, [(cara_(64, e, .002), CAB.normal(cara_(64, e)), Z) for e in np.linspace(-34, 14, 5)], .012, .0032, CAF2, 'Tela')
    p = cara_(0, -5, .004); m.loft([ovalo(p + Z*z + Y*.002, X, Y, a, b, n=10) for z, a, b in ((-.012, .030, .020), (.006, .033, .023), (.018, .024, .016), (.024, .008, .006))], lambda u, k, c, n: CAF2 if n[1] < .3 else CAF, 'Tela')          # nariz
    G = np.array([[cara_(-46 + 26*v, -8 - 24*u, .003) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 4)]); pano(m, G, CAB.normal(G), .004, lambda c, n, u, v: U1 if (int(u*3) + int(v*3)) % 2 else U0, borde=U3)          # parche del cachete
    B = {'D': (cara_(25, 15, .004), .036, CAF, B0), 'I': (cara_(-25, 15, .004), .030, M1, NEGRO)}
    for l, s in (('D', 1), ('I', -1)):
        c, r, col, hi = B[l]; n = uni(CAB.normal(c) + Z*.6); t, w = marco(n); m.pieza('Ojo' + l, c, 'Cabeza'); disco(m, c + n*.006, n, r, .006, col, 'Tela', n=14); aro(m, c + n*.012, n, r*.80, r*.11, mz(col, B0, .35), 'Tela', n=14, n2=5); [m.gema(c + n*.0125 + t*x*r*.30 + w*y*r*.30, n, r*.13, .003, NEGRO, 'Tinta', n=6) for x in (1, -1) for y in (1, -1)]; [m.tubo([c + n*.013 + (t*x + w)*r*.30, c + n*.017, c + n*.013 - (t*x + w)*r*.30], [r*.075]*3, hi, 'Tela', n=4) for x in (1, -1)]
        m.pieza('Equis' + l, c, 'Cabeza', .002); [m.tubo([c + n*.012 + (t*x + w)*r*.80, c + n*.018, c + n*.012 - (t*x + w)*r*.80], [.0075, .0085, .0075], NEGRO, 'Tela', n=5) for x in (1, -1)]
        m.pieza('Mareo' + l, c, 'Cabeza', .002); disco(m, c + n*.008, n, .040, .006, B0, 'Ojo', n=16); m.tubo([c + n*.018 + (t*math.cos(k*.55) + w*math.sin(k*.55))*(.003 + .033*k/28) for k in range(29)], [.0042]*28 + [.001], NEGRO, 'Tinta', n=4, jit=0)
        q = c + Y*.048; m.pieza('Ceja' + l, q, 'Cabeza'); cordel(m, [cara_(s*(12 + 28*v), 35 + 3*math.sin(v*3), .008) for v in np.linspace(0, 1, 5)], .0085, [CAF2, NEGRO], 'Tela')
        b = cara_(s*84, 40, -.012); d = uni(V(s*.80, -.30, .05)); m.pieza('Oreja' + l, b, 'Cabeza'); G = np.array([[b + d*L + V(0, -.16*L*L*5, 0) + V(0, 0, 1)*x*w + V(s, 0, 0)*.010*(1 - x*x) for x in np.linspace(-1, 1, 5)] for L, w in ((0, .030), (.045, .046), (.090, .050), (.130, .042), (.158, .018))]); pano(m, G, normales(G, b - V(s*.1, .1, 0)), .008, lambda c_, n_, u, v: CAF if ruido(c_, 22, 2) < .6 else CAF2, dorso=LEN, borde=CAF2)
    # bocas: seria (cosida), abierta y la lengua de vencido
    m.pieza('Boca', cara_(0, -32, .003), 'Cabeza'); L = [cara_(a, -31 - 3*math.cos(math.radians(a*2.4)), .003) for a in np.linspace(-34, 34, 9)]; m.tubo(L, [.0046]*9, CAF2, 'Tela', n=5); costura(m, [(p, CAB.normal(p), Y) for p in L[1:-1]], .010, .0030, CAF2, 'Tela')
    c = cara_(0, -33, .002); m.pieza('BocaO', c, 'Cabeza', .002); n = CAB.normal(c); t, w = marco(n); m.loft([np.array([c + n*h + t*math.cos(a)*.040*k + w*math.sin(a)*.030*k for a in (TAU*(j + .5)/14 for j in range(14))]) for k, h in ((1, -.014), (1.05, .006), (.84, .008), (.82, .001))], [CAF2, CAF2, rgb('#4a1420')], 'Tela', (False, True)); m.gema(c + n*.004 - w*.012, n, .022, .006, LEN, 'Tela', n=9)
    c = cara_(14, -34, .004); m.pieza('LenguaR', c, 'Cabeza', .002); m.mechon(c, uni(V(.25, -.75, .55)), .085, .024, .010, LEN, LEN, arriba=Z, dobla=(0, -.5, 0), perfil=((0, .8), (.4, 1), (.8, .95), (1, .45)), mat='Tela')
    # el plato de perro
    T_ = rz(math.radians(6)) @ rx(math.radians(-5)); c = V(0, 1.222, -.004); m.pieza('Plato', c, 'Cabeza'); q = lambda y, r: np.array([c + T_ @ V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(k + .5)/20 for k in range(20))])
    m.loft([q(-.026, .150), q(-.030, .180), q(-.020, .186), q(-.012, .172), q(.052, .146), q(.068, .134), q(.070, .118), q(.062, .112), q(.060, .010)], lambda u, k, p, n: M0 if .12 < u < .34 else (M1 if u < .75 else M2), 'Metal', (False, True), jit=.05); m.loft([q(.040, .140), q(.034, .150), q(-.024, .176)], M2, 'Metal', (True, False), hueco=True, jit=.03)
    h = lambda x, y, z: c + T_ @ (V(0, .018 + y, .1665 - (y + .01)*.38 - x*x*2.8) + V(x, 0, z)); m.tubo([h(-.030, 0, .002), h(.030, 0, .002)], [.0085]*2, B0, 'Tela', n=6, aplana=.6); [m.gema(h(x, y, .003), Z, .0115, .006, B0, 'Tela', n=7) for x in (.034, -.034) for y in (.009, -.009)]          # hueso
    m.tubo([cara_(s*78, e, .004) for s, e in [(1, 40), (1, 10), (1, -24)]] + [cara_(a, -66, .004) for a in (50, 0, -50)] + [cara_(-78, e, .004) for e in (-24, 10, 40)], [.0050]*9, CAF2, 'Tela', n=5)

S_J, E_J, W_J = V(.196, .868, -.006), V(.292, .700, -.020), V(.352, .536, .036)
H_J, K_J, A_J = V(.082, .500, 0), V(.108, .288, .030), V(.112, .076, -.010); GPIE = 10.0
def extremidades(m):
    m.brazo, m.mano, m.pata = {}, {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E, W = esp(S_J, s), esp(E_J, s), esp(W_J, s); d, d2 = uni(E - Ho), uni(W - E); m.brazo[l] = dict(S=Ho, E=E, W=W); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; an = lambda A, B, L, o_, f_: np.array([[mz(A, B, t) + (o_*math.cos(g) + f_*math.sin(g))*r for g in (TAU*j/13 for j in range(13))] for t, r in L])
        m.pieza('Brazo' + l, Ho, 'Pecho'); malla(m, an(Ho, E, ((-.30, .030), (-.20, .054), (0, .064), (.3, .062), (.62, .056)), o, f), azul, 'Tela', cv=True, ref=lambda c, A=Ho, D=d: c - A - D*float((c - A) @ D)); aro(m, mz(Ho, E, .62), d, .056, .0085, U3, 'Tela', n=13, n2=5, arriba=f); malla(m, an(Ho, E, ((.45, .046), (.75, .047), (1.0, .046), (1.10, .030)), o, f), saco, 'Tela', cv=True, ref=lambda c, A=Ho, D=d: c - A - D*float((c - A) @ D))
        o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; m.pieza('Antebrazo' + l, E, 'Brazo' + l); malla(m, an(E, W, ((-.18, .026), (-.08, .044), (.12, .048), (.5, .046), (.85, .038), (1.02, .034)), o2, f2), saco, 'Tela', cv=True, ref=lambda c, A=E, D=d2: c - A - D*float((c - A) @ D)); cordel(m, [mz(E, W, .90) + (o2*math.cos(g) + f2*math.sin(g))*.040 for g in np.linspace(0, TAU, 14)], .0070, [P1, A2], 'Tela'); [m.mechon(mz(E, W, .92) + (o2*math.cos(g) + f2*math.sin(g))*.034, uni(d2*-.6 + o2*math.cos(g) + f2*math.sin(g)), .036, .0065, .005, P1, P0, arriba=d2, mat='Tela') for g in np.linspace(0, TAU, 8)[:-1]]
        p0 = uni(-X*s - d2*np.dot(-X*s, d2)); t0 = np.cross(d2, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda a, b, c=0.0: W + d2*a + t0*b + p0*c; m.pieza('Mano' + l, W, 'Antebrazo' + l); m.loft([biselada(at(a, 0), t0, -p0, w, h, .6) for a, w, h in ((-.008, .024, .024), (.014, .036, .027), (.044, .043, .027), (.064, .040, .024))], saco4, 'Tela'); D = []
        for i, (b, dr, La, Lb, w, r) in enumerate(((at(.018, .034, .004), uni(d2*.6 + t0*.8 + p0*.12), .030, .026, .0165, .0165), (at(.060, -.002, 0), d2, .034, .032, .040, .0225))):
            a_, c_ = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; la = uni(np.cross(dr, p0)); m.pieza(a_, b, 'Mano' + l); e = b + dr*La; m.loft([ovalo(b - dr*.012, la, p0, w*.95, r, n=9), ovalo(b + dr*La*.5, la, p0, w, r, n=9), ovalo(e, la, p0, w*.93, r*.92, n=9), ovalo(e + dr*.006, la, p0, w*.7, r*.7, n=9)], saco4, 'Tela'); m.pieza(c_, e, a_); m.loft([ovalo(e - dr*.006, la, p0, w*.7, r*.7, n=9), ovalo(e + dr*.004, la, p0, w*.93, r*.92, n=9), ovalo(e + dr*Lb*.6, la, p0, w*.80, r*.84, n=9), ovalo(e + dr*Lb, la, p0, w*.42, r*.45, n=9)], saco4, 'Tela'); ej = uni(np.cross(dr, p0)) if i else uni(np.cross(dr, uni(p0*.75 - t0*.55 + d2*.15))); D.append((a_, c_, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
        m.mano[l] = dict(f=d2, p=p0, t=t0, c=at(.046, 0, .018), dedos=D, s=s)
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; m.pieza('Muslo' + l, H, 'Cadera'); malla(m, an(H, K, ((-.26, .034), (-.12, .066), (.08, .076), (.4, .073), (.75, .062), (1.0, .055), (1.08, .036)), o, f), saco, 'Tela', cv=True, ref=lambda c, A_=H, D=d: c - A_ - D*float((c - A_) @ D))
        if s > 0: q = lambda x, y, h: mz(H, K, .45 + y) + (f*math.cos(x) + o*math.sin(x))*(.0725 + h); G = np.array([[q(x, y, 0) for x in np.linspace(-.1, .9, 4)] for y in np.linspace(-.13, .15, 4)]); pano(m, G, normales(G, mz(H, K, .45)), .005, lambda c, n, u, v: ROJ2 if (int(u*3) + int(v*3)) % 2 else A0, borde=CAF2)
        d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; m.pieza('Pierna' + l, K, 'Muslo' + l); malla(m, an(K, A, ((-.17, .030), (-.08, .052), (.10, .058), (.35, .056), (.70, .043), (1.0, .036), (1.08, .034)), o2, f2), saco, 'Tela', cv=True, ref=lambda c, A_=K, D=d2: c - A_ - D*float((c - A_) @ D)); cordel(m, [mz(K, A, .84) + (o2*math.cos(g) + f2*math.sin(g))*.043 for g in np.linspace(0, TAU, 14)], .0075, [P1, A2], 'Tela'); [m.mechon(mz(K, A, .87) + (o2*math.cos(g) + f2*math.sin(g))*.036, uni(d2*-.5 + o2*math.cos(g) + f2*math.sin(g)), .036, .0065, .005, P1, P0, arriba=d2, mat='Tela') for g in np.linspace(0, TAU, 8)[:-1]]
        a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f_, w_, y: V(A[0], 0, A[2]) + F*f_ + La*w_*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l); m.loft([ovalo(at(f_, 0, y), La, Y, w, h1, h2, n=12, p=2.6) for f_, y, w, h1, h2 in ((-.056, .036, .016, .016, .016), (-.044, .040, .034, .034, .034), (-.010, .046, .042, .044, .040), (.040, .038, .044, .030, .034), (.078, .034, .046, .020, .030))], lambda u, k, c, n: U2 if n[1] > -.4 else U3, 'Tela', jit=.05); m.pieza('Punta' + l, at(.072, 0, .026), 'Pie' + l); m.loft([ovalo(at(f_, 0, y), La, Y, w, h1, h2, n=12, p=2.6) for f_, y, w, h1, h2 in ((.062, .034, .044, .018, .026), (.090, .033, .048, .022, .029), (.120, .030, .042, .018, .026), (.140, .028, .022, .010, .014))], lambda u, k, c, n: U1 if n[1] > -.4 else U3, 'Tela', jit=.05)

def palo(m):
    """El garrote de práctica (y sus dos mitades, para cuando el lince se lo quiebra)."""
    for n, a, b in (('Palo', -.26, .30), ('Palo0', -.26, .02), ('Palo1', .02, .30)):
        m.pieza(n, (0, 0, 0), 'Recluta', .002); m.tubo([V(.002*math.sin(y*40), y, 0) for y in np.linspace(a, b, 7)], [float(np.interp(y, (-.26, -.16, .30), (.0165, .0170, .0265))) for y in np.linspace(a, b, 7)], [CAF, A2, CAF], 'Tela', n=8, jit=.08)
        if n != 'Palo': y0 = .02; sg = 1 if n == 'Palo0' else -1; [m.mechon(V(.010*math.cos(g), y0 - sg*.01, .010*math.sin(g)), uni(V(.25*math.cos(g), sg, .25*math.sin(g))), .034 + .012*(k % 2), .006, .005, A1, A0, arriba=X, mat='Tela') for k, g in enumerate(np.linspace(0, TAU, 7)[:-1])]
        if a < -.2: cordel(m, [V(.0185*math.cos(g), -.22 + .010*g/TAU, .0185*math.sin(g)) for g in np.linspace(0, 4*TAU, 40)], .0052, [P1, ROJ2], 'Tela')

OBJETOS = ('plato', 'palo', 'palo0', 'palo1')
NADA = lugar('raiz', (0, .6, .4), s=.002)
GUARDIA = dict(cad=(0, -.035, 0), cadg=(5, 0, 0), cin=(2, 0, 0), pec=(6, 0, 0), tw=34, cab=(-2, 0, 0), pD=pie(.115, -.115, 34, 18), pI=pie(-.095, .125, -4), mD=mano((.095, .930, .235), 'raiz', (-.12, 1, .25), (-1, 0, -.1), 'puno'), mI=mano((-.090, .955, .345), 'raiz', (.05, 1, .35), (1, 0, -.15), 'puno'),
               ceja=((0, 10), (0, 10)), equis=0.0, mareo=0.0, boca=0.0, leng=0.0, ojo=1.0, plato=None, palo=NADA, palo0=NADA, palo1=NADA)
_c = lambda al, an, **k: dict(dict(ceja=(al, an), equis=0, mareo=0, boca=0, leng=0, ojo=1), **k)
CARAS = dict(serio=_c(0, 10), bravo=_c(-.010, 20), susto=_c(.020, -18, boca=1.0, ojo=1.15), ay=_c(.006, -14, equis=1, boca=1.0), mareo=_c(.012, -10, mareo=1, boca=.7), ko=_c(.004, -8, equis=1, leng=1, boca=.0), duda=_c(.014, -8))

def cara(c, q, t):
    S = c.S; eq, ma = float(q['equis']), float(q['mareo']); o = float(q['ojo'])*(1 if eq < .5 and ma < .5 else .002)
    for i, (l, g) in enumerate(LADO):
        c.pon('Ojo' + l); S['Ojo' + l] = np.ones(3)*max(.002, o); c.pon('Equis' + l); S['Equis' + l] = np.ones(3)*max(.002, eq if ma < .5 else .002); c.pon('Mareo' + l, eje_giro(V(g*.35, .1, 1), g*t*7) if ma > .01 else I3); S['Mareo' + l] = np.ones(3)*max(.002, ma); al, an = q['ceja'][i]; c.pon('Ceja' + l, eje_giro(V(g*.4, .3, 1), g*math.radians(an)), (0, al, 0))
    b = float(q['boca']); le = float(q['leng']); c.pon('Boca'); S['Boca'] = np.ones(3)*(1 if b < .2 else .002); c.pon('BocaO'); S['BocaO'] = np.ones(3)*max(.002, b if b >= .2 else 0); c.pon('LenguaR'); S['LenguaR'] = np.ones(3)*max(.002, le)

def montar(m):
    m.raiz = 'Recluta'; m.objetos = dict(plato='Plato', palo='Palo', palo0='Palo0', palo1='Palo1'); m.casa = dict(plato=lugar('Cabeza', tuple(m.piezas['Plato']['pivote'])), palo=NADA, palo0=NADA, palo1=NADA); m.cara = cara; m.extra = None; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], .080, .042, GPIE; m.apoya = ['Cadera', 'Cintura', 'Torax', 'Cabeza', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI']
    m.cuelga = [('OrejaD', 2.6, .22, 70, .9, .20), ('OrejaI', 2.4, .22, 70, .9, .20)] + [(f'Rabo{i}', 3.0 - .3*i, .24, 60, .8, .15) for i in range(3)]; m.rebota, m.salta, m.dueno, m.familia = [], {}, {}, {}; return m

def construir():
    m = Modelo('Recluta_de_trapo', 5); materiales(m); m.pieza('Recluta', (0, 0, 0)); tronco(m); cabeza(m); extremidades(m); palo(m); fa = [n for n in m.orden if n[:-1] in ('Equis', 'Mareo') or n in ('BocaO', 'LenguaR')]; cu = [n for n in m.orden if n not in fa and not n.startswith('Palo')]; luz_contacto(m, cu, cu, dist=.24, minimo=.44, sin_mats=('Tinta',)); return m

if __name__ == '__main__': m = construir(); print(m.escribir(sys.argv[1]))
