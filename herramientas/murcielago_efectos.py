"""Efectos del Murciélago dramático. Todas son piezas Fx: nacen escondidas (escala 0.002) y cuelgan de la raíz.

Comunes    FxAviso FxEstrella FxPolvo FxNota FxZeta FxSudor FxBrillo FxMarca FxOnda FxTajo FxSombra FxChispa FxHumo FxLagrima FxMurci FxEstoque FxGrieta FxMira FxGota
Ataúd      FxAtaud (la caja, abierta hacia +z) FxTapa (bisagra en su canto) FxSable0-2          Taladro  FxEspiral0-1
Gracias    FxLuciernaga FxPeluche FxGotita
Sombra     FxDoble FxDobleB (velo) FxGarra0-2          Brindis  FxVampijugo FxCharco FxOrbe0-5
Serenata   FxPenta0-4          Lámpara  FxLampara FxSoga FxSogaB          Lágrimas  FxOla
Luna roja  FxLuna FxHaz (velo)          Tocata   FxConsola FxTubos FxColumna0-6
"""
import math
import numpy as np
from prismas import *
from raton_ladron import bola, aro, disco
from murcielago import (X, Y, Z, TAU, BLANCO, NEGRO, malla, lim_, frutilla, giro_a, F0, F1, F2, F3, F4, H0, H1, H2, A0, A1, A2, A3, R0, R1, R2, R3, VA0, VA1, W0, W1, W2, W3, N0, N1, N2, O0, O1, O2, O3, P0, P1, P2, P3, S0, S1, S2, RU0, RU1, RU2, FR0, FR1, FR2, HO0, HO1, PA0, PA1, PA2, T1, T2, HILO, HC)
VELOS = {'FxDoble': .84, 'FxHaz': .30, 'FxOla': .86}
FX = dict(Estrella=6, Polvo=10, Nota=8, Zeta=3, Sudor=2, Brillo=5, Chispa=10, Humo=6, Lagrima=16, Gota=10, Murci=16, Estoque=3, Tajo=3, Mira=7, Sable=3, Espiral=2, Garra=3, Orbe=6, Penta=5, Columna=7)
O_ = V(0, .5, 0)
PI0, PI1, PI2, PI3 = (rgb(c) for c in ('#b9c0dc', '#8b93b8', '#5d6489', '#3a3e5e'))          # piedra de la fortaleza
HU0, HU1, HU2 = (rgb(c) for c in ('#fff6dd', '#e4d3a8', '#a98f62'))                            # hueso
MA0, MA1, MA2 = (rgb(c) for c in ('#7a4a5e', '#532f45', '#341c30'))                            # madera del ataúd
L0, L1, L2 = (rgb(c) for c in ('#e8fbff', '#8fd8ff', '#3c8fe0'))                                # lágrimas

# ------------------------------------------------------------------------------ ayudas
def orejas_corta(P):
    """Triangula un polígono simple (lista de (x, y)) cortando orejas; devuelve ternas de índices."""
    P = [np.array(p, float) for p in P]; ar = sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(P, P[1:] + P[:1])); I = list(range(len(P))); I = I if ar > 0 else I[::-1]; T = []; cr = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]); g = 0
    while len(I) > 3 and g < 4000:
        g += 1
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            if cr(P[a], P[b], P[c]) <= 1e-12: continue
            if any(cr(P[a], P[b], P[q]) > -1e-12 and cr(P[b], P[c], P[q]) > -1e-12 and cr(P[c], P[a], P[q]) > -1e-12 for q in I if q not in (a, b, c)): continue
            T.append((a, b, c)); I.pop(k); break
        else: break
    return T + [tuple(I[:3])]
def placa(m, P, f, h, col, mat='Pelo', canto=None, mat2=None):
    """Chapa recortada: P = contorno 2D, f(x, y, z) lo lleva al espacio, de -h a h."""
    T = orejas_corta(P); c0 = f(0, 0, 0); ez = uni(f(0, 0, 1) - c0)
    for z, s in ((h, 1), (-h, -1)):
        for a, b, c in T: q = np.array([f(*P[i], z) for i in ((a, b, c) if s > 0 else (c, b, a))]); m.cara(q, ez*s, col(P[a], P[b], P[c]) if callable(col) else col, mat)
    n = len(P); ar = sum(P[i][0]*P[(i + 1) % n][1] - P[(i + 1) % n][0]*P[i][1] for i in range(n))
    for i in range(n):
        a, b = (P[i], P[(i + 1) % n]) if ar > 0 else (P[(i + 1) % n], P[i]); q = np.array([f(*a, -h), f(*b, -h), f(*b, h), f(*a, h)]); m.cara(q, uni(Modelo._normal(q)), canto if canto is not None else (col if not callable(col) else col(a, b, a)), mat2 or mat)
def espejo_(P): return P + [(-x, y) for x, y in reversed(P) if abs(x) > 1e-6]
SIL_M = espejo_([(0, .30), (.10, .34), (.17, .62), (.26, .36), (.30, .22), (.52, .40), (.96, .46), (1.30, .10), (1.06, .02), (.96, -.28), (.74, -.14), (.60, -.40), (.40, -.22), (.20, -.52), (0, -.62)])          # la señal del murciélago (medio)
def estrella5(m, o, r1, r2, h, col, mat, n=5):
    A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
    for s in (1, -1):
        for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, col, mat)
def llama(m, c, L, w, mat='FxAzul', d=Y):
    m.mechon(c, d, L, w, w*.9, BLANCO, BLANCO, arriba=Z, mat=mat, perfil=((0, .45), (.28, 1.0), (.62, .55), (1, 0)), jit=0, jit_p=0); m.mechon(c, d, L*.55, w*.5, w*.55, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, .6), (.35, 1.0), (1, 0)), jit=0, jit_p=0)
def vela(m, c, h, r, mat='FxAzul', L=.10):
    m.tubo([c, c + Y*h], [r, r*.92], [PA1, PA0], n=7, jit=.03); [m.tubo([c + V(math.sin(a)*r*.9, h, math.cos(a)*r*.9), c + V(math.sin(a)*r*1.05, h*(1 - .4*k), math.cos(a)*r*1.05)], [r*.32, r*.22], PA0, n=5) for a, k in ((.5, 1.0), (2.6, .7), (4.4, 1.3))]; llama(m, c + Y*(h + .004), L, L*.24, mat)
def bat(m, o, k=1.0, cu=(A1, A0), al=(A2, R1), mat='Seda', ojos=True):
    """Murcielaguito de cara a +z, con las alas en V: aletea cambiando su alto (escala en y)."""
    bola(m, o, (.040*k, .042*k, .038*k), lambda u, kk, c, n: mz(cu[0], cu[1], .5 + .5*n[1]), mat, n=8, eje=Y)
    for s in (1, -1):
        m.mechon(o + V(s*.018, .030, .004)*k, uni(V(s*.35, 1, 0)), .052*k, .017*k, .010*k, cu[1], S1, arriba=Z, perfil=((0, .8), (.4, 1), (1, 0)), mat=mat)
        if ojos: m.gema(o + V(s*.015, .010, .036)*k, uni(V(s*.3, .1, 1)), .0085*k, .003*k, BLANCO, 'FxRojo', n=6)
        W_ = [(.024, .012), (.095, .062), (.185, .070), (.262, .010), (.205, .012), (.180, -.045), (.135, -.012), (.104, -.055), (.066, -.020), (.030, -.030)]
        f = lambda x, y, z, s=s: o + V(s*x, abs(x)*.62 + y*.25 + z, -y*.95)*k
        for z, c in ((.003, al[0]), (-.003, al[1])):
            for a, b, c_ in orejas_corta(W_): q = np.array([f(*W_[i], z) for i in (a, b, c_)]); n = uni(Modelo._normal(q)); up = z > 0; q, n = (q, n) if (n[1] > 0) == up else (q[::-1], -n); m.cara(q, n, c*(1 + m.az.uniform(-.05, .05)), mat)
        m.tubo([f(.020, .016, .003), f(.095, .062, .004), f(.262, .012, .003)], [.006*k, .0055*k, .002*k], VA0, n=4)
        m.mechon(o + V(s*.010, -.012, .036)*k, uni(V(0, -1, .1)), .016*k, .005*k, .004*k, W0, W0, arriba=Z, perfil=((0, 1), (1, 0)))

# ------------------------------------------------------------------------------ el ataúd
CAJA = [(.205, 0), (.335, .86), (.215, 1.24)]          # medio contorno (x, y)
FONDO, FRENTE = -.20, .15
def contorno(k=1.0, d=0.0): return [(x*k + d, y if i else y - d*.4) for i, (x, y) in enumerate(CAJA)][:2] + [(CAJA[2][0]*k + d, CAJA[2][1] + d)] + [(-CAJA[2][0]*k - d, CAJA[2][1] + d), (-CAJA[1][0]*k - d, CAJA[1][1]), (-CAJA[0][0]*k - d, -d*.4)]
def ataud(m):
    m.pieza('FxAtaud', (0, 0, 0), 'Conde', escala=.002); P, Q = contorno(), contorno(1, -.030); f = lambda x, y, z: V(x, y + .012, z); n = len(P)
    def anillo(A, za, B, zb, col, mat='Pelo', hacia=1):
        for i in range(n): j = (i + 1) % n; q = np.array([f(*A[i], za), f(*A[j], za), f(*B[j], zb), f(*B[i], zb)]); nn = uni(Modelo._normal(q)); c = q.mean(0) - V(0, .62, (za + zb)/2); s = np.dot(nn, c)*hacia; q, nn = (q, nn) if s > 0 else (q[::-1], -nn); m.cara(q, nn, col(i) if callable(col) else col, mat)
    for a, b, k in ((FONDO, FONDO + .11, MA1), (FONDO + .11, FONDO + .22, MA0), (FONDO + .22, FRENTE, MA1)): anillo(P, a, P, b, lambda i, k=k: k*(1 + .06*(-1)**i))
    anillo(P, FRENTE, Q, FRENTE, O1, 'Metal'); [m.cara(np.array([f(*P[i], FONDO) for i in (T if sum(1 for _ in T) else T)][::-1]), -Z, MA2, 'Pelo') for T in orejas_corta(P)]
    for i in range(n):          # canto de oro mirando adelante
        j = (i + 1) % n; q = np.array([f(*P[i], FRENTE), f(*P[j], FRENTE), f(*Q[j], FRENTE + .004), f(*Q[i], FRENTE + .004)]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[2] > 0 else (q[::-1], -nn); m.cara(q, nn, O1, 'Metal')
    anillo(Q, FONDO + .04, Q, FRENTE, lambda i: (R2, R3)[i % 2], 'Seda', -1)          # forro por dentro
    for r in range(7):          # acolchado del fondo: rombos con botón
        for c in range(-2, 3):
            x = c*.115 + (.057 if r % 2 else 0); y = .10 + r*.175; lim = np.interp(y, [0, .86, 1.24], [.175, .305, .185]) - .02
            if abs(x) > lim: continue
            b = f(x, y, FONDO + .045); k = [f(max(-lim - .02, min(lim + .02, x + dx)), min(1.20, max(.015, y + dy)), FONDO + .035) for dx, dy in ((.0585, 0), (0, .088), (-.0585, 0), (0, -.088))]; t = b + Z*.030
            for i in range(4): q = np.array([k[i], k[(i + 1) % 4], t]); m.cara(q, uni(Modelo._normal(q)), (R1, R2, R3, R2)[i], 'Seda')
            m.gema(b + V(.0585, 0, -.004), Z, .009, .006, O1, 'Metal', n=6)
    for s in (1, -1):          # asas
        for y in (.42, .82): x = np.interp(y, [0, .86], [.205, .335]); aro(m, V(s*(x + .022), y, -.02), uni(V(s*.2, 1, 0)), .045, .009, O1, 'Metal', n=12, n2=5)
    # la tapa: pivote en la bisagra (su canto en -x, adelante); cerrada tapa la caja
    h = V(-.27, 0, FRENTE + .010); m.pieza('FxTapa', h, 'Conde', escala=.002); P3 = contorno(1, .012); placa(m, P3, lambda x, y, z: V(x, y + .012, FRENTE + .030 + z), .020, lambda a, b, c: MA0, canto=O2, mat2='Metal'); placa(m, contorno(1, -.035), lambda x, y, z: V(x, y + .012, FRENTE + .054 + z), .008, MA1); placa(m, contorno(1, -.030), lambda x, y, z: V(x, y + .012, FRENTE + .006 + z), .004, R2, 'Seda')
    placa(m, [(x*.155, y*.155 + .74) for x, y in SIL_M], lambda x, y, z: V(x, y, FRENTE + .066 + z), .008, O1, 'Metal'); m.gema(V(0, .75, FRENTE + .078), Z, .026, .010, RU1, 'Jugo', n=8, h2=.004)
    for y0, y1, x in ((.10, .48, .15), ): 
        for s in (1, -1): m.tubo([V(s*x, y0, FRENTE + .064), V(s*(x + .045), y1, FRENTE + .064)], [.007, .007], O2, 'Metal', n=4)
        m.tubo([V(-x, y0, FRENTE + .064), V(x, y0, FRENTE + .064)], [.007, .007], O2, 'Metal', n=4); m.tubo([V(-x - .045, y1, FRENTE + .064), V(x + .045, y1, FRENTE + .064)], [.007, .007], O2, 'Metal', n=4)
    for i, w in enumerate((.075, .10, .06)): m.caja(V(0, .40 - .09*i, FRENTE + .064), X, Y, Z, (w, .010, .003), O1, 'Metal', b=.3)          # el epitafio
    m.tapa_h = h

def doble(m, nm, B=False):
    """Su sombra: silueta de capa, orejas y garras, con ojos y sonrisa que arden. De pie en el pivote, de cara a +z."""
    m.pieza(nm, (0, 0, 0), 'Conde', escala=.002); f = lambda x, y, z: V(x, y, z)
    medio = [(0, .60), (0, 1.02), (.045, 1.03), (.125, 1.30), (.150, 1.02), (.165, .93), (.215, 1.02), (.200, .80), (.150, .70)]
    brazoA = [(.24, .72), (.38, .86), (.40, 1.04), (.355, 1.15), (.415, 1.10), (.42, 1.23), (.455, 1.11), (.50, 1.20), (.495, 1.07), (.565, 1.10), (.485, .98), (.475, .82), (.42, .66), (.56, .60), (.50, .46), (.60, .34), (.50, .24), (.54, .08), (.40, .13), (.34, .0), (.22, .09), (.12, .0), (0, .07)]
    P = medio + brazoA; Q = [(-x, y) for x, y in reversed(P) if x > 1e-6]
    if B:          # el brazo D cruza adelante con la zarpa enorme
        Q2 = medio + [(.24, .74), (.44, .80), (.58, .62), (.62, .40), (.72, .22), (.60, .28), (.58, .10), (.51, .26), (.42, .08), (.43, .30), (.33, .20), (.42, .42), (.40, .56), (.34, .50), (.38, .30), (.30, .10), (.20, .16), (.12, .02), (0, .07)]; P = Q2
    C = P + Q; C = [p for i, p in enumerate(C) if i == 0 or p != C[i - 1]]; C = [p for i, p in enumerate(C) if not (p[0] == 0 and p[1] == .60)]
    cx, cy = 0, .62; G = [((x - cx)*1.035 + (.012 if x > 0 else -.012 if x < 0 else 0), (y - cy)*1.030 + cy + (.008 if y > .5 else -.008)) for x, y in C]
    placa(m, G, lambda x, y, z: f(x, y, z - .010), .006, BLANCO, 'FxLila'); placa(m, C, f, .010, BLANCO, 'Sombra'); placa(m, C, lambda x, y, z: f(x, y, z - .021), .004, BLANCO, 'Sombra')
    for s in (1, -1): placa(m, [(s*.030, .845), (s*.105, .905), (s*.118, .860), (s*.080, .830)], lambda x, y, z: f(x, y, .014 + z), .004, BLANCO, 'FxRojo')
    S = [(-.105, .775), (-.075, .745), (-.045, .770), (-.015, .735), (.015, .770), (.045, .738), (.075, .770), (.105, .775), (.070, .705), (.0, .690), (-.070, .705)]; placa(m, S, lambda x, y, z: f(x, y, .014 + z), .004, BLANCO, 'FxRojo')

def efectos(m, o=O_):
    az = m.az; chico = lambda n, p=o: m.pieza(n, p, 'Conde', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.062, .022), (.135, .046), (.155, .038))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.115, 0), X, Y, Z, (.027, .026, .023), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']): chico(f'FxEstrella{i}'); estrella5(m, o, .150, .060, .038, BLANCO, 'FxSol'); estrella5(m, o, .084, .036, .052, BLANCO, 'Brillo')
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); c1, c2 = (rgb('#d9d6ee'), rgb('#9a98c0')) if i % 2 else (rgb('#ecebf8'), rgb('#adaccf'))
        for dx, dy, dz, r in ((0, 0, 0, .062), (.055, .015, .015, .045), (-.050, .022, -.015, .042), (.008, .055, .0, .040)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(c2, c1, .5 + .5*n[1]), n=8, jit=.03)
    for i in range(FX['Humo']):
        chico(f'FxHumo{i}'); c1, c2 = ((A1, F1), (A2, VA1))[i % 2]
        for dx, dy, dz, r in ((0, 0, 0, .070), (.065, .020, .02, .050), (-.058, .030, -.01, .048), (.0, .062, .02, .044)): bola(m, o + V(dx, dy, dz), r, lambda u, k, c, n: mz(c1, c2, .5 + .5*n[1]), n=8, jit=.03)
    for i in range(FX['Nota']):
        chico(f'FxNota{i}'); mt = ('FxLila', 'FxSol', 'FxAzul', 'FxRosa')[i % 4]; do = i % 2
        for dx in ((0, .085) if do else (0,)): m.loft([ovalo(o + V(dx, 0, z), X, Y, .034, .026, n=9, p=2, fase=.3) for z in (-.011, .011)], BLANCO, mt, jit=0); m.caja(o + V(dx + .028, .070, 0), X, Y, Z, (.0065, .070, .0085), BLANCO, mt, b=.3)
        if do: m.caja(o + V(.0705, .134, 0), X, Y, Z, (.049, .012, .0085), BLANCO, mt, b=.3)
        else: m.caja(o + V(.050, .124, 0), uni(V(1, -.7, 0)), uni(V(.7, 1, 0)), Z, (.028, .0085, .0085), BLANCO, mt, b=.3)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .046, 0), X, Y, Z, (.046, .012, .011), BLANCO); m.caja(o - V(0, .046, 0), X, Y, Z, (.046, .012, .011), BLANCO); d = uni(V(.070, .080, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.054, .012, .0107), BLANCO)
    for i in range(FX['Sudor']): chico(f'FxSudor{i}'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.020, .005), (-.014, .014), (0, .017), (.014, .010), (.030, .001))], [L1, L0], 'Seda', jit=.02)
    for i in range(FX['Brillo']):
        chico(f'FxBrillo{i}')
        for k in range(4): a = math.pi*k/4; d = V(math.cos(a), math.sin(a), 0); L = .120 if k % 2 == 0 else .054; [m.mechon(o, d*s, L, .011, .008, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for s in (1, -1)]
    for i in range(FX['Chispa']):
        chico(f'FxChispa{i}'); k = .7 + .3*(i % 3)
        for e in (Y, X*.55): m.loft([ovalo(o + e*v*k, *marco(uni(e)), r*k, r*k*.5, n=4, p=2) for v, r in ((-.095, .002), (0, .022), (.095, .002))], BLANCO, ('FxSol', 'Brillo', 'FxRojo')[i % 3], jit=0, jit_p=0)
    for i in range(FX['Lagrima']): chico(f'FxLagrima{i}'); k = .8 + .3*(i % 3); m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k, n=8, p=2) for y, r in ((-.038, .009), (-.026, .028), (.0, .034), (.026, .020), (.060, .002))], lambda u, kk, c, n: mz(L2, L0, lim_(.45 + .55*n[1])), 'Seda', jit=.03); m.gema(o + V(-.010, .006, .028)*k, uni(V(-.4, .3, 1)), .007, .002, BLANCO, 'Brillo', n=5)
    for i in range(FX['Gota']): chico(f'FxGota{i}'); k = .8 + .3*(i % 3); m.loft([ovalo(o + V(0, y*k, 0), X, Z, r*k, r*k, n=8, p=2) for y, r in ((-.036, .010), (-.024, .028), (.0, .034), (.026, .020), (.056, .002))], lambda u, kk, c, n: mz(RU2, RU0, lim_(.45 + .55*n[1])), 'Jugo', jit=.03); m.gema(o + V(-.010, .006, .028)*k, uni(V(-.4, .3, 1)), .007, .002, BLANCO, 'Brillo', n=5)
    chico('FxGotita'); m.loft([ovalo(o + V(0, y, z), X, Y, r, r, n=9, p=2) for y, z, r in ((0, 0, .013), (0, .004, .015), (0, .009, .008))], RU1, 'Jugo', jit=.02); m.mechon(o + V(0, -.008, .004), -Y, .026, .010, .006, RU1, RU1, arriba=Z, perfil=((0, .8), (.8, 1), (1, .5)), mat='Jugo')
    chico('FxCharco'); [m.loft([np.array([o + V(math.sin(a), 0, math.cos(a))*r*(1 + .09*math.sin(a*5 + r*7) + .05*math.sin(a*9)) + Y*yy for a in (TAU*k/32 for k in range(32))]) for yy in (y - .006, y)], c, 'Jugo', jit=.03) for r, y, c in ((1.0, .006, RU2), (.80, .010, RU1), (.30, .013, RU0))]
    chico('FxPoza'); [m.loft([np.array([o + V(math.sin(a), 0, math.cos(a))*r*(1 + .09*math.sin(a*5 + r*7) + .05*math.sin(a*9)) + Y*yy for a in (TAU*k/32 for k in range(32))]) for yy in (y - .006, y)], c, 'Seda', jit=.03) for r, y, c in ((1.0, .006, L2), (.82, .010, L1), (.34, .013, L0))]
    chico('FxSombra'); m.loft([np.array([o + V(math.sin(a), 0, math.cos(a)) + Y*y for a in (TAU*k/30 for k in range(30))]) for y in (-.004, .004)], rgb('#1c1a33'), 'Pelo', jit=0, jit_p=0)
    for i, (R, w, a0, a1) in enumerate(((1.0, .15, -1.25, 1.25), (1.0, .12, -1.9, 1.9), (1.0, .09, -2.6, 2.6))):
        chico(f'FxTajo{i}'); n = 24
        for mat, r_, w_, h in (('FxRojo', R, w, .012), ('Brillo', R*1.012, w*.36, .020)):
            Q = []
            for k in range(n + 1): u = k/n; a = a0 + (a1 - a0)*u; f = math.sin(math.pi*u)**.6*(.35 + .65*u); d = V(math.sin(a), 0, math.cos(a)); Q.append(np.array([o + d*(r_ + .02), o + d*(r_ - w_*f*.5) + Y*h*f, o + d*(r_ - w_*f - .002), o + d*(r_ - w_*f*.5) - Y*h*f]))
            m.loft(Q, BLANCO, mat, jit=0, jit_p=0)
    for i in range(FX['Estoque']):          # la estocada: aguja de luz hacia +z, de largo 1, con aro de aire
        chico(f'FxEstoque{i}'); [m.loft([ovalo(o + Z*z, X, Y, r*k, r*k, n=8, p=2) for z, r in ((0, .001), (.30, .026), (.72, .034), (.93, .020), (1.0, .001))], BLANCO, mt, jit=0, jit_p=0) for mt, k in (('FxRojo', 1.0),)]; m.loft([ovalo(o + Z*z, X, Y, r, r, n=6, p=2) for z, r in ((.25, .001), (.80, .040), (1.06, .001))], BLANCO, 'Brillo', jit=0, jit_p=0)
        for z, r in ((.55, .080), (.78, .115)): aro(m, o + Z*z, Z, r, .0065, BLANCO, 'FxRojo', n=22, n2=4)
    chico('FxMarca'); aro(m, o + Y*.006, Y, .92, .020, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); aro(m, o + Y*.006, Y, .82, .008, BLANCO, 'FxRojo', n=40, n2=4, arriba=Z); placa(m, [(x*.54, y*.54 + .02) for x, y in SIL_M], lambda x, y, z: o + V(x, .008 + z, -y), .004, BLANCO, 'FxRojo')
    for i in range(FX['Mira']): chico(f'FxMira{i}'); aro(m, o + Y*.006, Y, .23, .011, BLANCO, 'FxRojo', n=22, n2=4, arriba=Z); placa(m, [(x*.13, y*.13) for x, y in SIL_M], lambda x, y, z: o + V(x, .008 + z, -y), .004, BLANCO, 'FxRojo')
    chico('FxOnda'); aro(m, o + Y*.02, Y, 1.0, .024, BLANCO, 'FxLila', n=44, n2=5, arriba=Z)
    for k in range(18): a = TAU*k/18; d = V(math.sin(a), 0, math.cos(a)); m.mechon(o + d*.96 + Y*.01, uni(d*.55 + Y), .19 if k % 2 else .12, .050, .018, A1, F1, arriba=uni(-d), perfil=((0, 1), (.5, .7), (1, 0)), mat='Seda')
    chico('FxGrieta')          # el piso quebrado
    for k in range(9):
        a = TAU*k/9 + .3*math.sin(k*3); L = .55 + .35*((k*37) % 10)/10; P_ = [o]; b = a
        for j in range(4): b += .45*(-1)**(j + k); P_.append(P_[-1] + V(math.sin(b), 0, math.cos(b))*L/4)
        m.tubo([p + Y*.003 for p in P_], [.030, .026, .020, .012, .001], rgb('#171426'), n=4, aplana=.12, arriba=Y, jit=0)
        if k % 2: p = P_[2]; m.gema(p + V(.05*math.sin(b), .02, .05*math.cos(b)), uni(V(math.sin(b*3), 1, math.cos(b*2))), .040, .030, PI1, 'Pelo', n=5)
    for i in range(FX['Murci']): chico(f'FxMurci{i}'); bat(m, o, 1.0 + .28*(i % 3), ((A1, F2), (H1, VA1), (A0, F1))[i % 3], ((A1, R1), (A2, S2), (A0, R0))[i % 3])
    ataud(m)
    for i in range(FX['Sable']):          # sables de la caja (la punta en +z; pivote en la guarda)
        chico(f'FxSable{i}'); m.loft([np.array([o + V(-w, 0, z), o + V(0, .010*w/.030, z), o + V(w, 0, z), o + V(0, -.010*w/.030, z)]) for z, w in ((.0, .024), (.10, .030), (.62, .026), (.74, .001))], lambda u, k, c, n: P0 if n[1] > 0 else P1, 'Metal', jit=.02); m.loft([ovalo(o + Z*z, X, Y, a, a*.8, n=9, p=2) for z, a in ((-.022, .024), (-.006, .066), (.006, .060), (.014, .022))], O1, 'Metal'); m.tubo([o - Z*.02, o - Z*.13], [.015, .013], (R1, F2, T2)[i], 'Seda', n=6); m.gema(o - Z*.14, -Z, .019, .014, (RU1, VA0, T1)[i], 'Jugo', n=7)
    for i, (mt, r1, w, v) in enumerate((('FxRojo', .30, .070, 2.2), ('Brillo', .36, .030, 1.8))):          # el taladro: cinta en hélice, angosta abajo
        chico(f'FxEspiral{i}'); Q = []
        for k in range(49): u = k/48; a = TAU*v*u; r = .05 + r1*u**.8; d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*u)**.5; y = .95*u; Q.append(np.array([o + d*r + Y*(y + w*f), o + d*(r + .012*f) + Y*y, o + d*r + Y*(y - w*f), o + d*(r - .006*f) + Y*y]))
        m.loft(Q, BLANCO, mt, jit=0, jit_p=0)
    chico('FxLuciernaga'); bola(m, o, (.013, .012, .020), N1, 'Seda', n=7, eje=Y); bola(m, o - Z*.022, .017, BLANCO, 'FxSol', n=8, filas=(-.9, -.4, .4, .9)); bola(m, o + Z*.018 + Y*.004, .010, R1, 'Seda', n=6, filas=(-.9, 0, .9)); [m.mechon(o + V(0, .008, 0), uni(V(s, .8, -.3)), .045, .014, .002, W0, W1, arriba=Z, perfil=((0, .3), (.6, 1), (1, .3))) for s in (1, -1)]
    [m.mechon(o - Z*.022, V(math.cos(a), math.sin(a), 0), .042 if k % 2 else .058, .006, .005, BLANCO, BLANCO, arriba=Z, mat='FxSol', perfil=((0, 1), (1, 0)), jit=0, jit_p=0) for k, a in enumerate(TAU*q/8 for q in range(8))]
    chico('FxPeluche'); frutilla(m, o, .105, -Y); [m.gema(o + V(s*.034, .022, .098), uni(V(s*.35, .1, 1)), .013, .006, NEGRO, 'Seda', n=8) for s in (1, -1)]; [m.gema(o + V(s*.034 - .004, .027, .106), uni(V(s*.35, .1, 1)), .004, .001, BLANCO, 'Brillo', n=5) for s in (1, -1)]; m.tubo([o + V(-.018, -.010, .104), o + V(0, -.020, .105), o + V(.018, -.010, .104)], [.002, .003, .002], NEGRO, n=4); [m.gema(o + V(s*.058, -.004, .086), uni(V(s*.6, 0, 1)), .012, .002, S0, 'Pelo', n=7) for s in (1, -1)]
    doble(m, 'FxDoble'); doble(m, 'FxDobleB', True)
    for i in range(FX['Garra']):          # tres rasguños paralelos, en el plano xy mirando a +z
        chico(f'FxGarra{i}')
        for k in (-1, 0, 1):
            for mt, w in (('FxRojo', .032), ('Brillo', .012)): m.loft([np.array([o + V(-.30 + .60*u + k*.02, .26 - .52*u + k*.115 + .06*math.sin(math.pi*u), z_) + V(.65, .75, 0)*w*f*s for s, z_ in ((1, 0), (0, .012 + (mt == 'Brillo')*.006), (-1, 0), (0, -.012 - (mt == 'Brillo')*.006))]) for u in np.linspace(0, 1, 11) for f in [math.sin(math.pi*u)**.7 + .01]], BLANCO, mt, jit=0, jit_p=0)
    chico('FxVampijugo'); bat(m, o, 3.4, (RU2, RU1), (RU1, FR0), 'Jugo'); [bola(m, o + V(.16*math.sin(a), -.05 - .03*k, -.14 - .06*k), .036 - .005*k, RU1, 'Jugo', n=7) for k, a in enumerate((0, 2.4, 4.4))]
    for i in range(FX['Orbe']): chico(f'FxOrbe{i}'); bola(m, o, .030, BLANCO, 'Brillo', n=8, filas=(-.9, -.4, .4, .9)); [m.mechon(o, uni(V(math.sin(a), math.cos(a), -.6)), .085, .022, .018, BLANCO, BLANCO, mat='FxRojo', perfil=((0, .7), (.35, 1), (1, 0)), jit=0, jit_p=0) for a in (TAU*k/7 for k in range(7))]
    for i in range(FX['Penta']):          # una línea del pentagrama hecha aro, con puntitas de clave
        chico(f'FxPenta{i}'); n = 44; m.tubo([o + V(math.sin(a)*(1 + .03*math.sin(5*a)), .05*math.sin(3*a + i), math.cos(a)*(1 + .03*math.sin(5*a))) for a in (TAU*k/n for k in range(n + 1))], [.017]*(n + 1), BLANCO, ('Brillo', 'FxLila')[i % 2], n=5, tapas=(False, False), jit=0, jit_p=0)
        for k in range(3): a = TAU*(k + .3*i)/3; p = o + V(math.sin(a), .05*math.sin(3*a + i), math.cos(a)); bola(m, p, .055, BLANCO, 'FxSol' if k % 2 else 'FxRosa', n=8, filas=(-.9, -.4, .4, .9)); m.caja(p + V(0, .11, 0), X, Y, Z, (.010, .11, .010), BLANCO, 'FxSol' if k % 2 else 'FxRosa', b=.3)
    # ---- la lámpara de araña (pivote: el centro de la rueda)
    chico('FxLampara'); R = .62; aro(m, o, Y, R, .036, PI3, 'Metal', n=28, n2=6, arriba=Z); aro(m, o + Y*.02, Y, R*.98, .016, O1, 'Metal', n=28, n2=4, arriba=Z); aro(m, o + Y*.34, Y, R*.52, .028, PI3, 'Metal', n=20, n2=6, arriba=Z); m.loft([ovalo(o + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((-.30, .004), (-.26, .03), (-.18, .085), (-.10, .05), (.05, .035), (.40, .030), (.60, .05), (.66, .02))], lambda u, k, c, n: (PI3, PI2)[k % 2] if .15 < u < .9 else O1, 'Metal', jit=.05)
    for k in range(8):
        a = TAU*k/8; d = V(math.sin(a), 0, math.cos(a)); m.tubo([o + d*R*.10 - Y*.12, o + d*R*.55 - Y*.16, o + d*R*.92 - Y*.02], [.020, .022, .020], PI3, 'Metal', n=5); m.loft([ovalo(o + d*R + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((.02, .02), (.05, .062), (.07, .066), (.075, .03))], O1, 'Metal'); vela(m, o + d*R + Y*.07, .13, .028, L=.15); m.tubo([o + d*R*.95 + Y*.04, o + d*R*.10 + Y*.62], [.007, .007], O2, 'Metal', n=4)
        m.mechon(o + d*R - Y*.03, -Y, .13, .030, .022, RU0, RU1, mat='Jugo', perfil=((0, .3), (.55, 1), (1, .02))); m.mechon(o + d*R*.55 - Y*.17, -Y, .10, .024, .018, L0, L1, mat='Seda', perfil=((0, .3), (.55, 1), (1, .02)))
        if k % 2: vela(m, o + V(math.sin(a), 0, math.cos(a))*R*.52 + Y*.36, .10, .022, L=.12)
    m.tubo([o + Y*y for y in (.62, 1.2)], [.016, .016], PI2, 'Metal', n=5); [aro(m, o + Y*(.74 + .085*k), (X, Z)[k % 2], .034, .011, PI2, 'Metal', n=9, n2=4, arriba=Y) for k in range(8)]
    chico('FxSoga'); 
    def soga(L):
        m.tubo([o + Y*y for y in np.linspace(0, L, 9)], [.016]*9, PA2, n=6); [m.tubo([o + V(math.sin(a + q)*.015, L*k/40, math.cos(a + q)*.015) for k, a in enumerate(np.linspace(0, TAU*7, 41))], [.0075]*41, PA1, n=4) for q in (0, math.pi)]
    soga(1.0); chico('FxSogaB'); soga(3.0)
    # ---- mar de lágrimas: una ola que rompe hacia +z (pivote en el piso, ancho 1.7)
    chico('FxOla'); pf = ((-.62, .0), (-.42, .16), (-.22, .42), (-.04, .70), (.16, .86), (.36, .84), (.48, .70), (.46, .58), (.36, .62), (.24, .56), (.16, .36), (.18, .14), (.30, .0)); Q = []
    for x in np.linspace(-.95, .95, 15): k = 1 - .45*abs(x/.95)**2.2 + .05*math.sin(x*9); Q.append(np.array([o + V(x, y*k, z*k + .10*math.cos(x*4)) for z, y in pf]))
    m.loft(Q, lambda u, k, c, n: L0 if k in (4, 5) else mz(L2, L1, lim_(.30 + (c[1] - o[1])*.9 + .18*(int(u*14) % 2))), 'Seda', jit=.04)
    for i in range(16): x = -.86 + 1.72*i/15; k = 1 - .45*abs(x/.95)**2.2; bola(m, o + V(x, .80*k + .03*math.sin(i*2.1), (.40 + .05*math.cos(i*1.7))*k + .08), .058 + .018*math.sin(i*3.3), BLANCO if i % 2 else L0, n=7, filas=(-.9, -.4, .4, .9))
    # ---- la luna roja y su haz
    chico('FxLuna'); bola(m, o, .52, lambda u, k, c, n: BLANCO, 'FxRojo', n=22, filas=(-.98, -.9, -.75, -.55, -.3, 0, .3, .55, .75, .9, .98))
    for x, y, r in ((-.18, .16, .11), (.14, .22, .07), (.10, -.10, .14), (-.22, -.20, .08), (.27, .02, .05), (-.02, .36, .05), (-.05, -.33, .07)): z = math.sqrt(max(0, .52**2 - x*x - y*y)); n = uni(V(x, y, z)); m.gema(o + n*.519, n, r, .006, R2, 'Pelo', n=11); m.gema(o + n*.523, n, r*.7, .006, R1, 'Pelo', n=10)
    chico('FxHaz'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=26, p=2) for y, r in ((0, 1.0), (1.0, .62))], BLANCO, 'FxRojo', tapas=(False, False), jit=0, jit_p=0)          # alto 1, se estira hasta la luna
    # ---- la Tocata: consola adelante (baja, para que se le vea la cara) y tubos en abanico detrás
    m.pieza('FxConsola', (0, 0, 0), 'Conde', escala=.002); K_ = lambda x, y, z: V(x, y, z)
    m.caja(K_(0, .16, .40), X, Y, Z, (.36, .16, .085), PI2, b=.15, jit=.05); m.caja(K_(0, .025, .40), X, Y, Z, (.41, .028, .12), PI3, b=.25); m.caja(K_(0, .325, .385), X, Y, Z, (.39, .016, .115), PI1, b=.3)
    for f_ in range(2):          # dos teclados de hueso
        y0, z0 = .352 + .040*f_, .345 + .085*f_; m.caja(K_(0, y0 - .012, z0), X, Y, Z, (.34, .012, .045), N1, b=.2)
        for k in range(17): x = -.32 + .04*k; m.caja(K_(x, y0 + .004, z0), X, Y, Z, (.0175, .008, .042), HU0 if k % 2 else HU1, b=.3, jit=.03); 
        for k in range(16):
            if k % 7 not in (2, 6): m.caja(K_(-.30 + .04*k, y0 + .017, z0 + .014), X, Y, Z, (.0105, .008, .026), N2, b=.3)
    for s in (1, -1):
        m.loft([biselada(K_(s*.41, y, .40), X, Z, w, w*1.3, .3) for y, w in ((0, .065), (.05, .070), (.07, .048), (.38, .044), (.42, .066), (.45, .060))], lambda u, k, c, n: (PI1, PI2)[k % 2], jit=.04); 
        for dx, h in ((-.032, .09), (.0, .14), (.034, .07)): vela(m, K_(s*.41 + dx, .45, .40 + .02*math.cos(dx*90)), h, .017, L=.095)
        b = K_(s*.20, .17, .488); placa(m, [(x*.085, y*.085) for x, y in SIL_M], lambda x, y, z, b=b: b + V(x, y, z), .008, O1, 'Metal')
    bola(m, K_(0, .18, .485), (.060, .062, .040), lambda u, k, c, n: mz(HU2, HU0, .5 + .5*n[1]), n=11); [m.gema(K_(s*.024, .185, .524), Z, .017, .003, NEGRO, 'Pelo', n=7) for s in (1, -1)]; m.gema(K_(0, .160, .524), Z, .008, .002, NEGRO, 'Pelo', n=3); [m.caja(K_(x, .128, .506), X, Y, Z, (.008, .014, .008), HU0, b=.3) for x in (-.027, -.009, .009, .027)]; [m.mechon(K_(s*.040, .225, .485), uni(V(s*.6, 1, 0)), .085, .026, .012, HU1, HU0, arriba=Z, perfil=((0, .7), (.4, 1), (1, 0))) for s in (1, -1)]
    m.pieza('FxTubos', (0, 0, 0), 'Conde', escala=.002); z0 = -.62; m.caja(V(0, .10, z0), X, Y, Z, (.86, .10, .16), PI3, b=.12); m.caja(V(0, .22, z0), X, Y, Z, (.80, .025, .14), PI1, b=.3)
    for k in range(13):
        f = (k - 6)/6; h = 1.74 - 1.02*abs(f)**1.25 + (.10 if k % 2 else 0); r = .062 - .012*abs(f); e = uni(V(f*.42, 1, -.05)); b = V(f*.70, .22, z0 + .02 - .05*(k % 2)); S_, N_ = marco(e, Z); m.loft([ovalo(b + e*y, S_, N_, rr, rr, n=10, p=2) for y, rr in ((0, r*.35), (.10, r*.9), (.13, r), (h, r), (h + .015, r*1.18), (h + .05, r*1.18), (h + .055, r*.8))], lambda u, kk, c, n: (O1 if kk in (3, 4, 5) else mz(HU2, HU0, lim_(.35 + .7*n[2]))) if k % 2 == 0 else (O0 if kk in (3, 4, 5) else mz(O3, O1, lim_(.35 + .7*n[2]))), 'Metal' if k % 2 else 'Pelo', jit=.03)
        q = b + e*.22 + Z*r*.96; m.caja(q, S_, N_ if abs(N_[1]) > .5 else e, Z, (r*.55, .040, .006), NEGRO, b=.5); m.mechon(q - e*.03 + Z*.004, e, .060, r*.60, .010, O0, O1, arriba=Z, perfil=((0, 1), (.4, .7), (1, 0)), mat='Metal')
    for s in (1, -1):          # pináculos con velas
        c = V(s*.90, 0, z0 + .02); m.loft([biselada(c + Y*y, X, Z, w, w, .3) for y, w in ((0, .10), (.12, .105), (.14, .075), (.78, .066), (.82, .10), (.88, .09), (.90, .055))], lambda u, k, cc, n: (PI1, PI2)[k % 2], jit=.04); vela(m, c + Y*.90, .16, .034, L=.17)
    c = V(0, 2.16, z0 + .06); placa(m, [(x*.27, y*.27) for x, y in SIL_M], lambda x, y, z: c + V(x, y, z), .020, O1, 'Metal'); m.gema(c + Z*.022, Z, .050, .022, RU1, 'Jugo', n=9, h2=.005)
    for i in range(FX['Columna']):          # tubo de órgano que revienta del piso soplando fuego azul (pivote en el piso)
        m.pieza(f'FxColumna{i}', (0, 0, 0), 'Conde', escala=.002); c = V(0, 0, 0); h = .95; m.loft([ovalo(c + Y*y, X, Z, r, r, n=11, p=2) for y, r in ((-.10, .115), (h, .115), (h + .02, .145), (h + .08, .145), (h + .085, .10))], lambda u, k, cc, n: (O1 if k else mz(HU2, HU0, lim_(.4 + .6*n[1] + .25*(int(math.atan2(n[0], n[2])*3) % 2)))) if i % 2 else (HU0 if k else mz(O3, O0, lim_(.35 + .35*(int(math.atan2(n[0], n[2])*3) % 2)))), 'Pelo' if i % 2 else 'Metal', jit=.03); m.caja(c + V(0, .30, .112), X, Y, Z, (.058, .045, .008), NEGRO, b=.5)
        for a in (TAU*k/6 for k in range(6)): d = V(math.sin(a), 0, math.cos(a)); m.mechon(c + d*.055 + Y*(h + .06), uni(d*.35 + Y), .42, .070, .060, BLANCO, BLANCO, arriba=uni(d), mat='FxAzul', perfil=((0, .4), (.3, 1), (.65, .5), (1, 0)), jit=0, jit_p=0)
        m.mechon(c + Y*(h + .06), Y, .62, .085, .080, BLANCO, BLANCO, arriba=Z, mat='FxAzul', perfil=((0, .5), (.3, 1), (.6, .55), (1, 0)), jit=0, jit_p=0); m.mechon(c + Y*(h + .06), Y, .36, .055, .055, BLANCO, BLANCO, arriba=Z, mat='Brillo', perfil=((0, .6), (.35, 1), (1, 0)), jit=0, jit_p=0)
        for a in (TAU*k/7 for k in range(7)): d = V(math.sin(a), 0, math.cos(a)); m.gema(c + d*.17 + Y*.02, uni(d + Y*1.2), .055, .06, (PI0, PI1, PI2)[int(a*3) % 3], 'Pelo', n=5)
