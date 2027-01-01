"""Lo que se pone el Beagle rastreador, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma. Se arma en reposo, sobre la piel de verdad.

El emblema de los dos es la brújula con una huella por aguja: su nariz es la que manda. Y los dos se esconden igual, a la vista de todos:
  Él es un roble. Capucha de hojas con dos ramas que dan bellotas encendidas, manto de hojas de otoño y, cruzado en la espalda, un cuerno de caza enorme con la boca asomada sobre el hombro.
  Ella es un rosal, y la rosa de los vientos. El sombrero es una rosa abierta con una veleta en el medio; a la espalda, la estrella de ocho puntas que marca el norte.
  Por la capa de los dos sube el rastro: huellas que brillan.
Lo de siempre sigue: el verde de él, el coral y el turquesa de ella, el cuero, la chapa dorada y el arma que cambia de forma.

El arma es una sola y se rearma: dos cañones con boca de cuerno. Juntos son la escopeta; separados, las dos pistolas; puestos uno detrás del otro, con la brújula de mira, el rifle.
"""
import math, random
from contextlib import contextmanager
import numpy as np
import labrador_ropa as Q, angora2_ropa as A2, mau_cuerpo as B, negro_ropa as T, esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, beagle_formas as F_
from beagle_formas import *
from placas import superficie
falda_, _alas_sup, _col, de_capa, de_pierna, tela_en, rombo = A2.falda_, A2._alas_sup, A2._col, A2.de_capa, A2.de_pierna, A2.tela_en, A2.rombo
materiales = F_.materiales; Q.negro = oscuro
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
def vaina_(m, n_, p, padre='Cadera'):
    """Un hueso de los que cuelgan, puesto en su lugar."""
    m.en(n_) if n_ in m.piezas else m.pieza(n_, p, padre); m.piezas[n_].update(pivote=np.array(p, float), padre=padre)

# ------------------------------------------------------------------------------ PANTALONES
def pantalones(m, E):
    ella = S['ella']; f = falda_(); n0 = set(m.piezas); (faldones_ella if ella else faldones_el)(m, f)
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
    calzas(m, E); cinturon(m, E); colgantes(m, E)
def panel(m, n_, f, xc, an, y0, y1, k, col, pf, dorso, borde=None, NU=15, NV=9, comba=.016, filo=.0095, deriva=0.0, mat='TelaS'):
    """Un paño de la falda con la forma que diga pf(t): su medio ancho de arriba abajo. Devuelve puntos y normales."""
    m.pieza(n_, (0, 0, 0), G.NOMBRE); P, N = [], []
    for a in range(NU):
        t = a/(NU - 1); w = an*pf(t); fi = []
        for b in range(NV): z = 2*b/(NV - 1) - 1; y = y0 + (y1 - y0)*t; x = min(16, max(0, xc + deriva*t*t + z*w)); fi.append(f(y, x, k(y) + comba*(1 - z*z)))
        P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
    P, N = np.array(P), np.array(N); pano(m, P, N, .013, col, mat, dorso=dorso, borde=borde if borde is not None else t_('G1'), jit=.03)
    if filo: cordon(m, [P[a, 0] + N[a, 0]*.007 for a in range(NU)] + [P[-1, b] + N[-1, b]*.007 for b in range(1, NV - 1)] + [P[a, -1] + N[a, -1]*.007 for a in range(NU - 1, -1, -1)], filo)
    return P, N
def faldones_el(m, f):
    """La casaca de montero: abierta adelante, faldones de paño verde que terminan en hojas, y encima las haldas de cuero."""
    M1, M2, M3, M4, T2, T3, L0, L1, L2, L3 = tt('M1', 'M2', 'M3', 'M4', 'T2', 'T3', 'L0', 'L1', 'L2', 'L3'); sale = lambda y: .012 + .100*(y/8)**1.25; az = random.Random(4); pf = lambda t: float(np.interp(t, (0, .25, .7, 1), (.86, 1.0, 1.04, .90)))
    for i, (xc, y1) in enumerate(((1.0, 6.1), (3.05, 5.7), (5.25, 5.2), (10.75, 5.2), (12.95, 5.7), (15.0, 6.1))):
        P, N = panel(m, f'Picos0_{i}', f, xc, 1.26, 0, y1, lambda y, i=i: sale(y) + .016 + .010*(i % 2), lambda c, n, u, v: mz(M4, M2, ac(.36 + .36*n[1] + .22*abs(n[2]) + .16*math.cos(v*math.pi*4) + .18*u)), pf, lambda c, n, u, v: mz(T3, T2, u*.8))
        cordon(m, list(P[-3] + N[-3]*.013), .0048)
        for j in range(5):                                                                                                # las hojas del ruedo
            b = 1.0 + j*1.5; b0 = int(b); p = mz(P[-1, b0], P[-1, min(8, b0 + 1)], b - b0); n = N[-1, b0]; up = uni(P[-1, b0] - P[-4, b0]); hoja(m, p - up*.045 + n*(.014 + .006*(j % 2)), uni(up + n*.10 + X*az.uniform(-.12, .12)), n, .150*az.uniform(.88, 1.12), .046, hoja_cols((1, 3, 4, 2, 5, 3)[(i*2 + j) % 6]), -.10)
        a = 8; p, n = P[a, 4] + N[a, 4]*.018, N[a, 4]; hoja(m, p + Y*.075, -Y, n, .150, .046, (t_('G2'), t_('G1'), t_('G0'), t_('G0')), 0, mat='Metal', vena=0, g=.12)
    P, N = panel(m, 'Picos2_0', f, 8.0, .98, 0, 4.15, lambda y: sale(y) + .034, lambda c, n, u, v: mz(M2, M1, ac(.30 + .40*n[1] + .30*n[2] + .10*math.cos(v*math.pi*6))), lambda t: float(np.interp(t, (0, .35, .62, 1), (.66, .92, 1.0, .02))), lambda c, n, u, v: M4); cordon(m, [mz(P[a, 0], P[a, 4], .24) + N[a, 2]*.018 for a in range(1, 12)] + [mz(P[a, 8], P[a, 4], .24) + N[a, 6]*.018 for a in range(11, 0, -1)], .0048)
    p, n = P[8, 4] + N[8, 4]*.018, N[8, 4]; huella(m, p, n, Y, .066, 'LuzP', .009); hoja(m, P[13, 4] + N[13, 4]*.016 + Y*.05, -Y, N[13, 4], .150, .050, (t_('G2'), t_('G1'), t_('G0'), t_('G0')), 0, mat='Metal', vena=0, g=.12)
    for i, xc in enumerate((2.1, 4.35, 11.65, 13.9)):
        P, N = panel(m, f'Picos1_{i}', f, xc, 1.06, 0, 3.15, lambda y: sale(y) + .050, lambda c, n, u, v: mz(L3, L1, ac(.40 + .40*n[1] + .25*abs(n[2]) + .10*math.cos(u*9))), lambda t: float(np.interp(t, (0, .5, .82, 1), (.90, 1.0, .74, .20))), lambda c, n, u, v: L3)
        for a, b in ((3, 1), (3, 7), (7, 2), (7, 6)): m.gema(P[a, b] + N[a, b]*.016, N[a, b], .011, .008, t_('G0'), 'Metal', n=6)
        p, n = P[8, 4] + N[8, 4]*.016, N[8, 4]; huella(m, p, n, Y, .042, 'Metal', .008, t_('G1'))
def faldones_ella(m, f):
    """La falda es la rosa de los vientos vista desde arriba: puntas largas de coral y cortas de turquesa, cada una con su lado claro y su lado oscuro."""
    M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2'); sale = lambda y: .012 + .135*(y/8)**1.15; m.pieza('TunicaA', (0, 0, 0), G.NOMBRE); np_ = 24; xs = np.linspace(0, 16, np_*4 + 1); pl = lambda x: math.cos(x/16*2*math.pi*np_)
    y1 = lambda x: 5.75 + .16*math.cos(x/16*2*math.pi*np_); k0 = lambda y, x: sale(y) + (.007 + .014*y/8)*pl(x); ca = lambda c, n, u, v: mz(I2, I0, ac(.48 + .30*n[1] + .10*abs(n[2]) + .22*pl(v*16))) if u < .86 else mz(T3, T1, ac(.5 + .3*n[1] + .2*pl(v*16)))
    tela_en(m, f, xs, lambda i: np.linspace(0, y1(xs[i]), 12), k0, .010, ca, 'TelaP', dorso=lambda c, n, u, v: mz(M4, M2, u)); cordon(m, [f(y1(x)*.86, x, k0(y1(x)*.86, x) + .011)[0] for x in xs[::1]], .0052); cordon(m, [f(y1(x), x, k0(y1(x), x) + .006)[0] for x in xs[::1]], .0064)
    dos = lambda a0, a1, b0, b1: (lambda c, n, u, v: mz(a0, a1, ac(.30 + .55*u + .25*n[1] + .15*n[2])) if v < .5 else mz(b0, b1, ac(.25 + .50*u + .25*n[1] + .15*n[2]))); pun = lambda t: float(np.interp(t, (0, .22, .42, 1), (.62, .92, 1.0, .015)))
    for i, xc in enumerate((1.05, 3.05, 5.05, 7.0, 9.0, 10.95, 12.95, 14.95)): panel(m, f'Picos0_{i}', f, xc, .90, 0, 5.05, lambda y: sale(y) + .034, dos(T2, T0, T3, T2), pun, lambda c, n, u, v: T3, NU=13, NV=7, comba=.022, filo=.0080)
    for i, xc in enumerate((.05, 2.05, 4.05, 6.05, 8.0, 9.95, 11.95, 13.95, 15.95)):
        P, N = panel(m, f'Picos1_{i}', f, xc, 1.12, 0, 6.75 if i % 2 == 0 else 6.35, lambda y: sale(y) + .058, dos(M1, M0, M3, M2), pun, lambda c, n, u, v: M4, comba=.030, filo=.0092); e = P[-1, 4]; bola(m, e - Y*.014, .0165, met, 'Metal', n=8); p, n = P[6, 4] + N[6, 4]*.018, N[6, 4]
        if 0 < i < 8: huella(m, p, n, Y, .040, 'LuzP' if i == 4 else 'Metal', .007, None if i == 4 else t_('G0'))
def calzas(m, E):
    """Los pantalones, metidos en la bota. Él, de paño tostado con rodilleras de cuero; ella, calzas de rayas."""
    ella = S['ella']; F = S['F2']; L1, L2, L3, I0, I1, I2, T1, T2, T3, M2, M3 = tt('L1', 'L2', 'L3', 'I0', 'I1', 'I2', 'T1', 'T2', 'T3', 'M2', 'M3'); N = 24; a_, b_ = (rgb('#5f4630'), rgb('#a98256')) if not ella else (I2, I0); ce = E.mundo('Cadera', V(0, .82, 0)); m.pieza('CalzonA', V(0, .90, 0), 'Cadera')
    P = np.array([R2.anillo_t(E, y, 40, lambda a: k, hueso='Cadera') for y, k in ((.890, .050), (.840, .058), (.790, .060), (.740, .050), (.700, .016))]); malla(m, P, lambda c, n, u, v: mz(a_, b_, ac(.40 + .34*n[1] + .24*n[2])), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .4, 1), jit=.03)
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.pieza('Bombacho' + l, (0, 0, 0), G.NOMBRE); d1, d2 = uni(R_ - I_), uni(K_ - R_)
        an = lambda a, b, t, k, pl=0.0: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*6/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g))
        P = np.array([an(I_, R_, t, k, p) for t, k, p in ((.04, .012, 0), (.20, .024, .001), (.42, .030, .003), (.64, .034, .004), (.84, .030, .003), (.97, .024, .002))] + [an(R_, K_, t, k, p) for t, k, p in ((.12, .022, .002), (.26, .018, .001), (.42, .010, 0), (.56, .004, 0))])
        col = (lambda c, n, u, v: mz(a_, b_, ac(.42 + .32*n[1] + .24*n[2] + .10*math.cos(v*2*math.pi*6)))) if not ella else (lambda c, n, u, v: mz(I2, I0, ac(.5 + .3*n[1] + .24*n[2])) if int(u*9) % 2 else mz(T3, T1, ac(.5 + .3*n[1] + .24*n[2])))
        malla(m, P, col, 'TelaP', cv=True, ref=lambda q: (lambda a, d: q - (a + d*((q - a) @ d)))(*((I_, d1) if (q - R_) @ uni(d1 + d2) < 0 else (R_, d2))), jit=.03)
        if not ella:
            for t, r in ((.70, .0105), (.99, .0105)): h = an(I_, R_, t, .044); cordel(m, list(h) + [h[0]], r, [L1, L3], 'TelaS', n=5, paso=1.5)
            p = E.mundo('Canilla' + l, E.P['Canilla' + l]); q_, nn = B.en_hueso(F, I_, R_, .90, 0, g); c = q_[0] + nn[0]*.040; nz = uni(nn[0]*V(1, .2, 1)); m.loft([np.array([c + X*math.cos(t)*.078*k + Y*math.sin(t)*.098*k + nz*(z - .30*(math.cos(t)*.078*k)**2/.078) for t in (2*math.pi*(i + .5)/14 for i in range(14))]) for k, z in ((1.0, -.016), (1.0, .010), (.78, .022), (.2, .028))], lo(L3, L1), 'TelaS', (False, True), jit=.03); hoja(m, c + Y*.066 + nz*.026, -Y, nz, .130, .038, (t_('G2'), t_('G1'), t_('G0'), t_('G0')), 0, mat='Metal', vena=0, g=.12)
        EV.blanda(m, 'Bombacho' + l, de_pierna(I_, R_, K_, l))
def cinturon(m, E):
    """El cinturón ancho de cuero, y de hebilla la brújula."""
    ella = S['ella']; m.pieza('FajaA', V(0, .90, 0), 'Cadera'); L0, L1, L2, L3, G0 = tt('L0', 'L1', 'L2', 'L3', 'G0'); N = 60; an = lambda y, k: [R2.cintura(E, g, y, k)[0] for g in np.linspace(0, 360, N, endpoint=False)]
    ys = [(.826, .070), (.834, .102), (.872, .112), (.918, .110), (.954, .098), (.964, .066)]; P = np.array([an(y, k) for y, k in ys]); malla(m, P, lambda c, n, u, v: mz(L3, L1, ac(.40 + .45*n[1] + .22*n[2] + .10*math.cos(v*2*math.pi*22))), 'TelaS', cv=True, ref=lambda q: V(q[0], 0, q[2]), jit=.03)
    for y, k, r in ((.832, .098, .0115), (.960, .090, .0115)): h = an(y, k); cordon(m, h + h[:1], r)
    for g in range(30, 340, 20):
        p, d = R2.cintura(E, g, .895, .118); m.gema(p, d, .015, .011, G0, 'Metal', n=7)
    p, d = R2.cintura(E, 0, .893, .128); brujula(m, p, uni(Z + Y*.06), Y, .128 if not ella else .108)
def galleta(m, c, n, u, k):
    """Lo que de verdad persigue: una galleta con forma de hueso, ya mordida."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); a, b = rgb('#b9752f'), rgb('#ffd48a'); P = []
    for t in np.linspace(0, 2*math.pi, 40, endpoint=False):
        x, y = math.cos(t), math.sin(t); r = 1/max(abs(x)/.34, abs(y)/1.0, 1e-6); r = min(r, 1.0); P.append((x*r, y*r))
    f = lambda K, z: np.array([c + (s*x*K + u*y*K)*k + n*z*k for x, y in P]); m.loft([f(1, -.16), f(1.04, 0), f(1, .16), f(.8, .20)], lo(a, b, .5), 'TelaS', jit=.04)
    for y in (1, -1):
        for x in (1, -1):
            if (x, y) == (1, 1): continue
            m.loft([ovalo(c + (s*x*.30 + u*y*.92)*k + n*z*k, s, u, .36*k*q, .34*k*q, n=10, p=2, fase=.5) for z, q in ((-.17, .94), (0, 1.04), (.17, .94), (.21, .7))], lo(a, b, .5), 'TelaS', jit=.04)
    for y in (-.45, 0, .45): m.gema(c + u*y*k + n*.21*k, n, .07*k, .02*k, a, 'TelaS', n=6)
def colgantes(m, E):
    """La bolsa de las galletas, el mapa enrollado y, al otro lado, el farol (él) o el catalejo (ella)."""
    ella = S['ella']; s0 = -1 if not ella else 1; L0, L1, L2, L3, I0, I1, I2, T1, T3, M1, M3, G0 = tt('L0', 'L1', 'L2', 'L3', 'I0', 'I1', 'I2', 'T1', 'T3', 'M1', 'M3', 'G0')
    p, d = R2.cintura(E, s0*40, .850, .150); s = uni(np.cross(Y, d)); vaina_(m, 'Frasco0', p); c = p - Y*.085; o = lambda y, a, b: ovalo(c + Y*y, s, d, a, b, n=14, p=2.8, fase=.5)
    m.loft([o(-.098, .050, .030), o(-.088, .074, .046), o(-.020, .086, .052), o(.050, .080, .048), o(.064, .074, .042)], lo(L3, L1), 'TelaS', jit=.03); galleta(m, c + Y*.108 + s*.020 + d*.004, d, uni(Y + s*.30), .068); galleta(m, c + Y*.080 - s*.036 + d*.010, d, uni(Y - s*.45), .050)
    m.loft([ovalo(c + Y*y + d*z, s, d, a, .012, n=12, p=2.6, fase=.5) for y, z, a in ((.066, .046, .078), (.030, .060, .080), (-.010, .064, .064), (-.036, .062, .026))], lo(L2, L0), 'TelaS', jit=.03); huella(m, c + Y*.006 + d*.076, d, Y, .030, 'Metal', .008, G0)
    p, d = R2.cintura(E, s0*68, .850, .150); s = uni(np.cross(Y, d)); vaina_(m, 'Frasco1', p); a = uni(-Y*.80 + s*s0*.40); e1, e2 = marco(a)[:2]; c = p - Y*.10; o = lambda h, r: ovalo(c + a*h, e1, e2, r, r, n=11, p=2, fase=.5)          # el mapa
    m.loft([o(-.155, .034), o(-.150, .044), o(.150, .044), o(.155, .034)], lambda u, k, cc, n: mz(I2, I0, ac(.45 + .4*n[1] + .25*n[2] + .12*(k % 2))), 'TelaP', jit=.04); [m.loft([o(h - .012, .049), o(h, .053), o(h + .012, .049)], lo(M3 if not ella else T3, M1 if not ella else T1), 'TelaS', jit=.03) for h in (-.055, .055)]; m.tubo([p + Y*.03, c - a*.02], [.007]*2, L2, 'TelaS', n=5)
    m.loft([o(-.157, .024), o(-.157, .012)], I2*.6, 'TelaP', (True, False), jit=0)
    p, d = R2.cintura(E, -s0*42, .846, .166); s = uni(np.cross(Y, d)); m.pieza('SartaA', p.copy(), 'Cadera')
    if not ella:                                                                                                          # el farolito
        aro(m, p - Y*.012, d, .026, .0065, G0, n=12, n2=5); c = p - Y*.130; o = lambda y, r, N=8: ovalo(c + Y*y, X, Z, r, r, n=N, p=2, fase=.5); m.loft([o(.094, .008), o(.086, .026), (o(.060, .058)), o(.050, .064), o(.042, .056)], met, 'Metal', jit=.02); m.loft([o(.044, .044), o(.0, .054), o(-.046, .044)], W1, 'VidV', jit=0, jit_p=0); m.loft([o(-.044, .056), o(-.056, .062), o(-.070, .046)], met, 'Metal', jit=.02)
        for i in range(4): t = 2*math.pi*(i + .5)/4; e = X*math.cos(t) + Z*math.sin(t); m.tubo([c + Y*.046 + e*.052, c + e*.062, c - Y*.048 + e*.052], [.0068]*3, met, 'Metal', n=5)
        for i, (x, L) in enumerate(((-.03, .10), (.03, .085))): hoja(m, p - Y*.030 + s*x, uni(-Y*.35 + s*np.sign(x)), d, L, .030, hoja_cols(3 + i), -.2)
    else:                                                                                                                 # el catalejo
        a = uni(-Y + s*.10*s0); e1, e2 = marco(a)[:2]; c = p; o = lambda h, r: ovalo(c + a*h, e1, e2, r, r, n=12, p=2, fase=.5); aro(m, p - Y*.004, d, .022, .006, G0, n=12, n2=5); m.loft([o(.018, .020), o(.024, .030), o(.040, .030), o(.044, .024), o(.110, .026)], met, 'Metal', jit=.02); m.loft([o(.108, .030), o(.180, .034)], lo(T3, T1), 'TelaS', jit=.02); m.loft([o(.176, .040), o(.190, .044), o(.206, .042), o(.206, .032)], met, 'Metal', jit=.02); m.loft([o(.203, .032), o(.212, .020), o(.214, .004)], W1, 'VidV', jit=0, jit_p=0)

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """Botas de camino: caña alta con la vuelta hacia afuera, puntera de bronce y la huella encendida en la suela."""
    ella = S['ella']; F = S['F2']; N = 24; k = 1.0 if not ella else .95; L0, L1, L2, L3, M0, M1, M2, M3, T1, T3, G0 = tt('L0', 'L1', 'L2', 'L3', 'M0', 'M1', 'M2', 'M3', 'T1', 'T3', 'G0'); a_, b_ = (L3, L1)
    for l, sg in (('D', 1), ('I', -1)):
        x = S['PLANTA'][0]*sg; g = 'pierna' + l; n_ = 'BabuchaP' + l; m.pieza(n_, m.piezas['Pie' + l]['pivote'].copy(), 'Pie' + l)
        se = [(-.165, .040, .040, .070), (-.150, .085, .080, .078), (-.110, .122, .120, .098), (-.040, .134, .150, .110), (.050, .138, .132, .098), (.140, .144, .104, .080), (.225, .140, .088, .072), (.290, .118, .074, .066), (.328, .078, .052, .062), (.345, .034, .026, .058)]
        an = lambda z, w, h, y, e=0.0: np.array([V(x + math.cos(t)*(w + e)*k, max(.004, y + math.sin(t)*(h + e)*(1 if math.sin(t) > 0 else .62)), z) for t in (2*math.pi*(i + .5)/18 for i in range(18))]); m.loft([an(*z) for z in se], lambda u, q, c, n: mz(L3, L2, .5)*.6 if n[1] < -.55 else mz(a_, b_, ac(.40 + .46*n[1] + .22*n[2])), 'TelaS', jit=.03)
        m.loft([an(z, w, h, y, .008) for z, w, h, y in ((.282, .121, .072, .064), (.292, .118, .072, .064), (.318, .098, .062, .062), (.336, .070, .048, .060), (.350, .034, .026, .058))], lambda u, q, c, n: met(u, q, c, n), 'Metal', jit=.02)
        for px, pz, r1, r2 in ((0, .035, .074, .062), (-.070, .150, .026, .032), (-.026, .190, .026, .034), (.026, .190, .026, .034), (.070, .150, .026, .032)): m.loft([ovalo(V(x + px*k, y_, pz), X, Z, r1*k*q, r2*k*q, n=12, p=2.2, fase=.5) for y_, q in ((.010, 1.0), (.0015, 1.0), (.0005, .82))], W1, 'LuzP', jit=0, jit_p=0)
        for z0, w, h, y in ((.045, .143, .137, .098), (.150, .148, .106, .078)): m.tubo([V(x + math.cos(t)*w*k, y + math.sin(t)*h, z0 + .02*math.sin(t)) for t in np.linspace(-.12*math.pi, 1.12*math.pi, 15)], [.0145]*15, lo(M3, M1), 'TelaS', n=6, jit=.02); m.gema(V(x, y + h + .014, z0 + .02), Y, .020, .012, G0, 'Metal', n=6)
        cordon(m, [V(x + e*w*k*1.02, .030, z) for e, L in ((1, se[1:-1]), (-1, se[1:-1][::-1])) for z, w, _, _ in L] + [V(x + se[1][1]*k*1.02, .030, se[1][0])], .0105)
        zg = float(m.piezas['Garra' + l]['pivote'][2]); m.piezas[n_]['padre'] = G.NOMBRE; m.blandas[n_] = lambda Q_, l=l, zg=zg: (['Pie' + l, 'Garra' + l], (lambda w: np.stack([1 - w, w], 1))(np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1)**2*(3 - 2*np.clip((np.asarray(Q_)[:, 2] - zg + .055)/.11, 0, 1))))
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; q_ = lambda t, o: (lambda z: z[0] + z[1]*o)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); n2 = 'TobilleraA' + l; m.pieza(n2, (0, 0, 0), G.NOMBRE); re = lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a)))
        P = np.array([q_(t, o) for t, o in ((.26, .030), (.40, .042), (.56, .044), (.72, .044), (.86, .048), (.97, .056), (.99, .032))]); malla(m, P, lambda c, n, u, v: mz(a_, b_, ac(.42 + .44*n[1] + .24*n[2] + .12*math.cos(u*20))), 'TelaS', cv=True, ref=re, jit=.03)
        V_ = np.array([q_(t, o) for t, o in ((.20, .034), (.18, .058), (.20, .078), (.32, .086), (.42, .084), (.43, .060))]); malla(m, V_, tn4_(M3, M1), 'TelaS', cv=True, ref=re, jit=.03); cordon(m, list(V_[4]) + [V_[4][0]], .0105); cordon(m, list(V_[1]) + [V_[1][0]], .0090)
        d0 = uni(b - a); fr = lambda t, o, an_: (lambda z: (z[0][0] + z[1][0]*o, z[1][0]))(B.en_hueso(F, a, b, np.array([t]), np.array([an_]), g)); a0 = max(range(0, 360, 10), key=lambda q: float((fr(.6, .1, q)[0] - (a + (b - a)*.6)) @ Z))
        for i in range(11):                                                                                               # hojas o pétalos que cuelgan de la vuelta
            an_ = a0 + 360*i/11; p, n = fr(.36, .092, an_); (hoja(m, p, uni(d0 + n*.16), n, .135*(1.12 if i % 2 else .92), .040, hoja_cols((1, 3, 2, 4, 1, 5)[i % 6]), -.08) if not ella else petalo_rosa(m, p - n*.012, n, -d0, .110, .044, 8, 34, petalo_cols((0, 3)[i % 2]), NU=6, NV=6, filo=.0034, g=.006))
        for t in (.56, .74): h = [fr(t, .056, a0 + da)[0] for da in range(0, 361, 15)]; m.tubo(h, [.0125]*len(h), lo(L3, L0), 'TelaS', n=6, jit=.02); p, n = fr(t, .070, a0 + sg*38); m.loft([ovalo(p + n*z, d0, np.cross(n, d0), .024*q, .020*q, n=8, p=2.6, fase=.5) for z, q in ((-.012, 1), (.008, 1), (.014, .7))], met, 'Metal', jit=.02)
        C.de_piel(m, n2)
def tn4_(a, b): return lambda c, n, u, v: mz(a, b, ac(.44 + .42*n[1] + .22*n[2]))

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """Él: jubón verde con la camisa a la vista y cordones cruzados. Ella: corsé coral con ballenas y cordón turquesa."""
    ella = S['ella']; m.pieza('TunicaT', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.862, 1.440, 19); M0, M1, M2, M3, M4, T1, T3, I0, I2, L0, L2, L3, G0 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T3', 'I0', 'I2', 'L0', 'L2', 'L3', 'G0'); ce = V(0, 1.15, 0); ab = lambda y: 15 + 12*(y - .862)/.578
    pt = lambda y, a, k: R2.anillo_t(E, y, 1, lambda z: k, a, a + 1)[0]; fr = lambda a: abs(((a + 180) % 360) - 180); P = np.array([R2.anillo_t(E, y, N, lambda a, y=y: .038 + (.010 if fr(a) > ab(y) else 0) + (.004*math.cos(rad(a*10)) if ella else .003*math.cos(rad(a*7)))) for y in ys])
    malla(m, P, lambda c, n, u, v: mz(I2, I0, ac(.50 + .34*n[1] + .22*n[2] + .10*math.cos(u*34))) if fr(v*360) < ab(.862 + .578*u) else mz(M4, M2, ac(.36 + .40*n[1] + .22*n[2] + .14*math.cos(v*2*math.pi*(10 if ella else 7)))), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.03)
    for sg in (1, -1): cordon(m, [pt(y, sg*ab(y), .056) for y in np.linspace(.93, 1.42, 16)], .0120)
    ys2 = np.linspace(.985, 1.235, 5 if not ella else 6)
    for i, y in enumerate(ys2):                                                                                           # el cordón que lo cierra
        for sg in (1, -1): m.gema(pt(y, sg*(ab(y) + 4), .060), uni(pt(y, sg*ab(y), .06)*V(1, 0, 1)), .011, .008, G0, 'Metal', n=6)
        if i: [cordel(m, [pt(mz(ys2[i - 1], y, t), sg*mz(-ab(ys2[i - 1]), ab(y), t), .058 + .010*math.sin(math.pi*t)) for t in np.linspace(0, 1, 7)], .0075, [L0, L2] if not ella else [T1, T3], 'TelaS', n=5, paso=1.5) for sg in (1, -1)]
    for a in range(70, 300, 26):                                                                                          # bordado de oro
        for j, y in enumerate((1.00, 1.13)): p = pt(y, a + 13*j, .056); n = uni(p*V(1, 0, 1)); hoja(m, p + Y*.035, -Y, n, .070, .022, (t_('G2'), t_('G1'), G0, G0), 0, mat='Metal', vena=0, g=.10, forma=ROBLE if not ella else ROSAL)
    C.de_piel(m, 'TunicaT')
def bandolera(m, E):
    """La cartuchera cruza del hombro derecho a la cadera izquierda."""
    ella = S['ella']; L0, L1, L2, L3, G0 = tt('L0', 'L1', 'L2', 'L3', 'G0'); m.pieza('CorreaA', (0, 0, 0), G.NOMBRE); P = ((1.400, 246, .100), (1.420, 276, .100), (1.385, 306, .100), (1.300, 332, .096), (1.195, 2, .090), (1.095, 30, .084), (1.005, 60, .084), (.968, 92, .086), (.975, 124, .090), (1.03, 152, .096), (1.13, 180, .098), (1.25, 208, .100), (1.35, 232, .100)); P = [(y, g if g >= 246 else g + 360, k) for y, g, k in P]
    L = linea([(y, g) for y, g, _ in P], n=5); ks = np.interp(np.linspace(0, len(P) - 1, len(L)), range(len(P)), [q[2] for q in P]); pts = [R2.anillo_t(E, y, 1, lambda z, k=k: k, g, g + 1)[0] for (y, g), k in zip(L, ks)]; nn = [uni(p - V(0, p[1] - .02, 0)) for p in pts]; banda(m, pts, nn, .040, .010, lambda u, k, c, n_: mz(L3, L1, ac(.36 + .4*n_[1] + .3*n_[2])), 'TelaS', jit=.04)
    for i in range(14, len(pts) - 24, 3): d = uni(pts[i + 1] - pts[i - 1]); a = uni(np.cross(nn[i], d)); a = a if a[1] > 0 else -a; cartucho(m, pts[i] + nn[i]*.026 - a*.066, a, .0225, .125, i//3); m.tubo([pts[i] + nn[i]*z + d*x for x, z in ((-.028, .010), (-.020, .044), (0, .054), (.020, .044), (.028, .010))], [.0075]*5, lo(L3, L0), 'TelaS', n=5, jit=.02)
    C.de_piel(m, 'CorreaA')
def manto(m, E):
    """Los hombros. Él: tres vueltas de hojas de roble, cada una de su color. Ella: dos vueltas de pétalos de rosa sobre hojitas de rosal."""
    ella = S['ella']; en = S['en_hombros']; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2'); m.pieza('PecheraA', (0, 0, 0), G.NOMBRE); A = np.arange(0, 360, 7.5); Vs = np.linspace(.02, .90, 9); ce = E.mundo('Torso', V(0, 1.18, 0)); az = random.Random(3)
    malla(m, np.array([[en(a, v)[0] + en(a, v)[1]*.006 for a in A] for v in Vs]), tn(M4, M3, .4), 'TelaS', cv=True, ref=lambda q: q - ce, jit=.03)
    if not ella:
        for j, (v, n_, L, w, k, co) in enumerate(((.62, 15, .300, .098, .012, (0, 1, 3, 0, 4, 1, 2)), (.38, 14, .265, .092, .030, (1, 2, 0, 3, 1, 5, 0)), (.15, 12, .225, .084, .048, (2, 1, 3, 1, 4, 2, 1)))):
            for i in range(n_):
                a = 360*(i + .5*(j % 2))/n_; frn = min(a % 360, 360 - a % 360); p, n = en(a, v); q, _ = en(a, min(1.16, v + .24)); la = abs(math.sin(rad(a))); L2 = L*(1 + .14*la)*(1 if frn > 40 else .78)*az.uniform(.90, 1.10); hoja(m, p + n*(k + .006*(i % 2)), uni(uni(q - p) + n*(.14 + .06*la) + X*az.uniform(-.10, .10)), n, L2, w*(1 + .10*la)*az.uniform(.92, 1.06), hoja_cols(co[i % 7]), -.14, vena=.0050)
    else:
        for i in range(14): a = 360*(i + .5)/14; p, n = en(a, .60); q, _ = en(a, .85); hoja(m, p + n*.010, uni(uni(q - p) + n*.10), n, .235, .064, (T3, T3, T2, T1), -.12, forma=ROSAL, vena=.0044)
        for j, (v, n_, L, w, a0, a1, k, i_) in enumerate(((.42, 11, .230, .112, 96, 128, .020, (0, 3)), (.14, 10, .190, .100, 92, 122, .040, (3, 1)))):
            for i in range(n_):
                a = 360*(i + .5*(j % 2))/n_; frn = min(a % 360, 360 - a % 360); p, n = en(a, v); q, _ = en(a, v + .24); d = uni(q - p); petalo_rosa(m, p + n*k, uni(d*V(1, .3, 1)), Y, L*(1 if frn > 35 else .82), w, a0 + (8 if frn > 40 else 22), a1 + (6 if frn > 40 else 18), petalo_cols(i_[i % 2]), NU=7, NV=7, filo=.0042, g=.007)
    EV.blanda(m, 'PecheraA', EV.pesos_pelerina)
    m.pieza('CuelloA', (0, 0, 0), G.NOMBRE); K = 40; a_, b_ = (T3, T1) if not ella else (T3, T1)                       # la bufanda
    for i, (v, r, h, cae) in enumerate(((.06, .050, .052, .098), (.0, .044, .100, .125))):
        Q_ = []
        for j in range(K): t = 360*j/K; p, n = en(t, max(0, v)); f = max(0, math.cos(rad(t))); Q_.append(p + E.W['Torso'] @ (Y*(h - cae*f**2) + V(math.sin(rad(t)), 0, math.cos(rad(t)))*(.010 + .030*f)))
        Q_ = R2.aparta(np.array(Q_)[None], r*.70, 4)[0]; ola = lambda j: 1 + .13*math.sin(j*2*math.pi*5/K + i*2) + .07*math.sin(j*2*math.pi*11/K + i); se = []
        for j in range(K + 1): p = Q_[j % K]; d = uni(Q_[(j + 1) % K] - Q_[(j - 1) % K]); o = uni(np.cross(d, E.W['Torso'] @ Y)); o = o if o @ (p - E.mundo('Torso', V(0, p[1], 0))) > 0 else -o; nn = np.cross(d, o); se.append(ovalo(p, o, nn if nn[1] > 0 else -nn, r*.92*ola(j), r*ola(j + 3), n=10, p=2.1, fase=.5 + .15*math.sin(j*.7)))
        m.loft(se, lambda u, k, c, n: mz(a_, b_, ac(.36 + .45*n[1] + .18*n[2] + .10*math.cos(k*1.9))), 'TelaS', (False, False), jit=.035)
    EV.blanda(m, 'CuelloA', EV.pesos_pelerina)
    p = R2.anillo_t(E, 1.225, 1, lambda z: .136, 0, 1)[0]; n = uni(V(0, .10, 1)); m.pieza('JoyaA', p.copy(), 'Torso'); r = .066 if not ella else .058          # la chapa dorada de siempre
    aro(m, p + Y*(r + .012), Z, .014, .005, t_('G0'), n=10, n2=5); o = lambda k, h: ovalo(p + n*h, X, uni(np.cross(n, X)), r*k, r*k, n=18, p=2, fase=.5); m.loft([o(.96, -.014), o(1.04, .002), o(1.0, .012), o(.86, .012), o(.82, .006), o(.1, .006)], met, 'Metal', jit=.02); huella(m, p + n*.008 - Y*r*.06, n, Y, r*.58, 'LuzQ', .007)
def hombros(m, E):
    """Él: a la derecha, tres hojas de bronce con su bellota encendida; a la izquierda, el botón donde se apoya el cuerno. Ella: una rosa en un hombro y media rosa de los vientos en el otro."""
    ella = S['ella']; en = S['en_hombros']; G0, G1, G2, L1, L3, M1, M3 = tt('G0', 'G1', 'G2', 'L1', 'L3', 'M1', 'M3')
    for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
        p, n = en(a0, .44); n_ = 'TulipanH' + l; m.pieza(n_, p.copy(), 'Hombrera' + l); n = uni(V(sg*.72, .70, 0)); al = uni(np.cross(n, Z)); al = al if al[1] > 0 else -al; o = lambda r, h, f=.92: ovalo(p + n*h, Z, al, r, r*f, n=16, p=2.2, fase=.5); br = (G2, G1, G0, G0)
        if not ella:
            m.loft([o(.112, .010), o(.118, .034), o(.100, .058), o(.05, .064)], lo(L3, L1), 'TelaS', (False, True), jit=.03); q = ovalo(p + n*.036, Z, al, .118, .110, n=24, p=2.2); cordon(m, list(q) + [q[0]], .0100)
            for z, L, w, ri in ((.0, .300, .100, 0), (.105, .250, .084, .3), (-.105, .250, .084, -.3)): nf = uni(V(sg*.80, .22, .10 + z*1.5)); d = uni(V(sg*.55, -.62, z*3.6)); hoja(m, p + n*(.064 + .010*(z == 0)) + Z*z*.35, d, uni(n + V(sg*.3, 0, 0)), L, w, br, -.22, mat='Metal', vena=.0052, g=.16)
            for z, d in ((-.050, V(sg*.5, .8, -.35)), (.040, V(sg*.35, .9, .30))) if sg < 0 else ((.0, V(sg*.6, .75, .35)),): bellota(m, p + n*.070 + Z*z, uni(d), .046)
        elif sg > 0: rosa(m, p + n*.040 + V(.010, .020, .02), uni(V(.60, .70, .40)), .150, gira=.3)
        else:
            c = p + n*.050; nf = uni(V(-.70, .62, .34)); brujula(m, c, nf, Y, .098)
            for i in range(8): t = rad(45*i + 22.5); u_, s_ = marco(nf)[1], marco(nf)[0]; hoja(m, c - nf*.012 + (u_*math.cos(t) + s_*math.sin(t))*.070, uni(u_*math.cos(t) + s_*math.sin(t) - nf*.25), nf, .130, .038, tt('T3', 'T3', 'T2', 'T1'), -.2, forma=ROSAL, vena=.003)
def mangas(m, E):
    """La camisa arremangada y, en el antebrazo, el guante de cuero con su hoja de bronce."""
    ella = S['ella']; F = S['F2']; N = 28; M0, M1, M2, M3, M4, T1, T2, T3, I0, I1, I2, L0, L1, L2, L3, G0, G1, G2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3', 'I0', 'I1', 'I2', 'L0', 'L1', 'L2', 'L3', 'G0', 'G1', 'G2')
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, Mu = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); g = 'brazo' + l
        def an(a, b, t, k, pl=0.0, np_=7): P, n = B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g); return P + n*(k + pl*np.cos(np.arange(N)*2*math.pi*np_/N))[:, None]
        rd = lambda a, b: (lambda q: q - (a + (b - a)*((q - a) @ (b - a))/((b - a) @ (b - a)))); re = rd(H, Co); ts = ((-.14, .036, 0), (.06, .056, .004), (.26, .066, .008), (.48, .070, .010), (.68, .068, .009), (.86, .054, .005), (1.02, .044, .002), (1.18, .040, .001), (1.32, .030, 0)) if not ella else ((-.14, .040, .002), (.06, .080, .010), (.26, .104, .014), (.46, .104, .014), (.62, .066, .006), (.72, .034, 0), (.92, .030, 0), (1.10, .030, 0), (1.32, .026, 0))
        def en_(t, k, p_):
            if t <= .9: return an(H, Co, t, k, p_)
            a, b = an(H, Co, min(t, .9), k, p_), an(Co, Mu, max(0, t - .98), k, p_); w = min(1, max(0, (t - .9)/.16)); return a*(1 - w) + b*w
        P = np.array([en_(*z) for z in ts]); K = len(ts); m.pieza('MangaA' + l, (0, 0, 0), G.NOMBRE); c1 = (lambda c, n, u, v: mz(I2, I0, ac(.46 + .38*n[1] + .2*n[2] + .16*math.cos(v*2*math.pi*7)))) if not ella else (lambda c, n, u, v: mz(M3, M1, ac(.42 + .40*n[1] + .2*n[2] + .16*math.cos(v*2*math.pi*7))) if u < .56 else mz(I2, I0, ac(.48 + .38*n[1] + .2*n[2])))
        malla(m, P, c1, 'TelaP', cv=True, ref=re, jit=.03)
        if ella: h = P[4] + np.array([uni(re(z))*.004 for z in P[4]]); cordel(m, list(h) + [h[0]], .0170, [T1, T3], 'TelaS', n=6, paso=1.5); h = P[5] + np.array([uni(re(z))*.004 for z in P[5]]); cordon(m, list(h) + [h[0]], .0085)
        else: h = en_(.80, .066, .004); cordel(m, list(h) + [h[0]], .0160, [M1, M3], 'TelaS', n=6, paso=1.5)
        C.de_piel(m, 'MangaA' + l)
        n_ = 'BrazalA' + l; m.pieza(n_, (0, 0, 0), G.NOMBRE); re2 = rd(Co, Mu); P = np.array([an(Co, Mu, t, k) for t, k in ((.22, .020), (.21, .052), (.34, .050), (.50, .044), (.68, .038), (.84, .036), (.94, .042), (.96, .014))]); c0, c1_ = (L3, L1) if not ella else (T3, T1)
        malla(m, P, lambda c, n, u, v: mz(c0, c1_, ac(.42 + .4*n[1] + .2*n[2] + .10*math.cos(u*26))), 'TelaS', cv=True, ref=re2, jit=.03); [cordon(m, list(P[i]) + [P[i][0]], .0105) for i in (1, 6)]
        d = uni(Mu - Co); fr = lambda t, o, a: (lambda z: (z[0][0] + z[1][0]*o, z[1][0]))(B.en_hueso(F, Co, Mu, np.array([t]), np.array([a]), g)); p, n = fr(.26, .062, 90); hoja(m, p, d, n, .185, .064, (G2, G1, G0, G0), 0, mat='Metal', vena=.0045, g=.18, forma=ROBLE if not ella else ROSAL)
        for i in range(4):                                                                                                # el cordón por dentro
            t = .34 + .13*i; a, b = fr(t, .050, 250)[0], fr(t + .10, .048, 290)[0]; m.tubo([a, mz(a, b, .5) - re2(mz(a, b, .5))*(-.10), b], [.0060]*3, L0 if not ella else I0, 'TelaS', n=5, jit=.02)
        C.de_piel(m, n_)
def capa(m, E): (capa_ella if S['ella'] else capa_el)(m, E)
def rastro(m, f, L, k, r, K=9):
    """El rastro: huellas encendidas una detrás de otra por una línea (fila, cuánto afuera, lado), y la puntada de oro que las une, como en un mapa."""
    C_ = linea([(y, s if l == 'D' else -s) for y, s, l in L], n=8); q = lambda y, s, k_: f(y, _col('D' if s >= 0 else 'I', abs(s)), k_); n_ = len(C_); LL = np.concatenate([[0], np.cumsum([np.linalg.norm(q(*b, 0)[0] - q(*a, 0)[0]) for a, b in zip(C_[:-1], C_[1:])])]); at = lambda t: np.array([np.interp(t*LL[-1], LL, C_[:, i]) for i in (0, 1)])
    for i in range(K): t = (i + .5)/K; a, b = at(t), at(min(1, t + .02)); p, n = q(*a, k); p2, _ = q(*b, k); d = uni(p2 - p); s = np.cross(n, d); yield p + s*r*.55*(1 if i % 2 else -1), n, d, i
def capa_el(m, E):
    """La capa: paño verde con el rastro bordado subiendo de una orilla a la otra, ruedo de hojas de otoño y, arriba, el follaje. Encima, el cuerno."""
    f = _alas_sup(); M0, M1, M2, M3, M4, T2, T3, G0 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T2', 'T3', 'G0'); az = random.Random(12)
    for l in 'DI':
        n_ = f'Capa0{l}'; m.pieza(n_, (0, 0, 0), G.NOMBRE); ss = np.linspace(0, 1, 21); xs = [_col(l, s) for s in ss]; yb = lambda s: 8.6 + 1.9*s; kk = lambda y, x: .004 + (.005 + .012*min(1, y/7))*math.cos((x if x < 6.5 else 13 - x)*3.6) + .010*(y/8)
        P, Nn = tela_en(m, f, xs, lambda i: np.linspace(0, yb(ss[i]), 17), kk, .012, lambda c, n, u, v: mz(M4, M2, ac(.30 + .34*n[1] + .30*abs(n[2]) + .12*math.cos(v*22) + .16*u)), 'TelaS', dorso=lambda c, n, u, v: mz(T3, T2, .25 + .6*u), borde=M4); cordon(m, list(P[-1] + Nn[-1]*.006), .0100); cordon(m, list(P[-2] + Nn[-2]*.013), .0050); cordon(m, [P[a, -1] + Nn[a, -1]*.006 for a in range(17)], .0090)
        for i in range(8): j = 1 + int(i*2.6); p, n = P[-1, j], Nn[-1, j]; up = uni(P[-1, j] - P[-3, j]); hoja(m, p - up*.050 + n*(.014 + .008*(i % 2)), uni(up + n*.12 + X*az.uniform(-.10, .10)), n, .200*az.uniform(.88, 1.12), .064, hoja_cols((3, 4, 1, 5, 3, 2, 4, 0)[(i + (3 if l == 'I' else 0)) % 8]), -.10, vena=.0045)
        de_capa(m, n_); n_ = f'Capa1{l}'; m.pieza(n_, (0, 0, 0), G.NOMBRE)                                                # el follaje, en vueltas trabadas
        for j, (y0, n, L, w, k, co) in enumerate(((2.75, 5, 2.7, .092, .030, (0, 1, 3, 1, 0)), (1.35, 5, 2.6, .090, .048, (1, 2, 0, 4, 1)), (.0, 4, 2.4, .088, .066, (2, 1, 3, 1)))):
            for i in range(n): s = min(.97, (i + (.5 if j % 2 else .28))/(n - .2)); yy = y0 + az.uniform(-.15, .15); LL = L*az.uniform(.92, 1.08); hoja_en(m, lambda t, s=s, yy=yy, LL=LL, k=k: f(yy + LL*t, _col(l, s), k + .012*(i % 2) + .030*t), LL*.09, w, hoja_cols(co[i]), vena=.0048)
        de_capa(m, n_)
    m.pieza('Capa2D', (0, 0, 0), G.NOMBRE)
    for p, n, d, i in rastro(m, f, ((8.9, .86, 'D'), (7.9, .55, 'D'), (7.2, .22, 'D'), (6.6, .16, 'I'), (6.3, .52, 'I'), (5.4, .84, 'I')), .036, .062, 9): huella(m, p, n, d, .054, 'LuzP', .008)
    de_capa(m, 'Capa2D'); cuerno(m, E)
def cuerno(m, E):
    """El cuerno de caza: una vuelta y media de bronce cruzada en la espalda, la cola pasa por el medio y la boca asoma encendida sobre el hombro izquierdo."""
    T1, T3, M1, M3, G0, G1, G2, L1, L3 = tt('T1', 'T3', 'M1', 'M3', 'G0', 'G1', 'G2', 'L1', 'L3'); c = V(0, 1.190, -.500); R_ = .360; m.pieza('CuernoA', c.copy(), 'Torso'); n = uni(V(0, .10, -1)); u = uni(Y - n*Y.dot(n)); s = np.cross(u, n)          # s apunta a su derecha
    q = lambda g, r, z=0.0: c + (X*math.sin(rad(g)) + u*math.cos(rad(g)))*r + n*z                                          # g: grados desde arriba, hacia su izquierda (+X)
    P = [q(-330, R_*.86, .030)] + [q(g, R_*(.90 + .10*(g + 330)/600), .030 - .055*(g + 330)/620) for g in range(-300, 271, 15)]; e = P[-1]                                          # termina en su derecha y sube
    fin = [q(292, R_*1.02, -.03), q(318, R_*1.08, -.035), q(345, R_*1.20, -.035), q(372, R_*1.42, -.020), V(.330, 1.720, -.520), V(.430, 1.790, -.500)]; P += fin; K = len(P); rr = [mz(.022, .046, (i/(K - 1))**1.2) if i < K - 6 else .046 + .008*(i - K + 6) for i in range(K)]
    m.tubo(P, rr, met, 'Metal', n=9, jit=.02); d = uni(V(.60, .50, .26)); b = P[-1] + d*.360; boca_cuerno(m, b, d, .275, largo=1.36, gordo=.32)
    bo = P[0]; dd = uni(P[0] - P[1]); m.loft([ovalo(bo + dd*h, *marco(dd)[:2], r, r, n=10, p=2, fase=.5) for h, r in ((-.01, .016), (.02, .020), (.050, .034), (.058, .034), (.056, .018))], met, 'Metal', jit=.02)
    for g in (-285, -210, -120, -30, 40, 130, 215): i = int(np.argmin([np.linalg.norm(p - q(g, R_*.95)) for p in P[:-6]])); d_ = uni(P[i + 1] - P[i - 1]); a, b_ = marco(d_)[:2]; m.loft([ovalo(P[i] + d_*h, a, b_, rr[i]*k, rr[i]*k, n=10, p=2, fase=.5) for h, k in ((-.022, 1.05), (-.014, 1.5), (.014, 1.5), (.022, 1.05))], met, 'Metal', (False, False), jit=.02)
    for g0, g1 in ((-165, -130), (150, 185)): cordel(m, [q(g, R_*(.985 if g < 0 else 1.0), .004) for g in np.linspace(g0, g1, 9)], .0560, [M1, M3], 'TelaS', n=8, paso=1.6)          # el cuero verde donde se toma
    p = q(0, R_*1.0, .045); nn = n; [hoja(m, p + nn*.012 + X*x, uni(-u*.8 + X*x*6), nn, L, w, hoja_cols(i), -.15, vena=.0045) for x, L, w, i in ((-.045, .20, .062, 4), (.045, .20, .062, 3), (0, .22, .066, 1))]; bellota(m, p + nn*.040 - u*.010, uni(-u + nn*.35), .048); bellota(m, p + nn*.034 - u*.004 + X*.052, uni(-u + nn*.3 + X*.5), .040)
    for i, x in enumerate((-.03, .035)): A2.borla(m, q(180, R_*1.02, .03) + X*x - u*.02, .110, (T3, T1), .026)
def capa_ella(m, E):
    """Cuatro puntas largas de la rosa de los vientos, de dos tonos, y las cortas de turquesa por debajo. Arriba, un cuello de pétalos."""
    f = _alas_sup(); M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, G0, G1 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'G0', 'G1'); pf = lambda t: float(np.interp(t, (0, .28, .50, 1), (.55, .90, 1.0, .015)))
    def tira(n_, l, sc, an, y1, k, co, filo):
        m.pieza(n_, (0, 0, 0), G.NOMBRE); NU, NV = 18, 9; P, N = [], []
        for a in range(NU):
            t = a/(NU - 1); w = an*pf(t); fi = [f(y1*t, _col(l, min(1, max(0, sc + z*w))), k + .024*(1 - abs(z)) + .012*t) for z in np.linspace(-1, 1, NV)]; P.append([q[0] for q in fi]); N.append([q[1] for q in fi])
        P, N = np.array(P), np.array(N); e = 1 if l == 'D' else -1; pano(m, P, N, .011, lambda c, n, u, v: mz(*(co[0] if v < .5 else co[1]), ac(.18 + .72*u + .22*n[1])), 'TelaS', dorso=lambda c, n, u, v: mz(T3, T2, u), borde=G1, jit=.03)
        cordon(m, [P[a, 0] + N[a, 0]*.006 for a in range(NU)] + [P[a, -1] + N[a, -1]*.006 for a in range(NU - 2, -1, -1)], filo); m.gema(P[-1, 4] - Y*.016, -Y, .014, .028, W1, 'VidV', n=6); de_capa(m, n_)
    for l in 'DI':
        for j, (sc, y1) in enumerate(((.02, 7.6), (.50, 8.9), (.98, 8.6))): tira(f'Capa{j}{l}', l, sc, .27, y1, .004, ((T2, T0), (T3, T2)), .0080)
        for j, (sc, y1) in enumerate(((.255, 10.2), (.750, 12.0))): tira(f'Capa{3 + j}{l}', l, sc, .270, y1, .034, ((M1, M0), (M3, M1)), .0095)
    m.pieza('Capa5D', (0, 0, 0), G.NOMBRE)
    for l in 'DI':
        for i, y in enumerate((5.0, 6.0, 7.0, 8.0)): s = .750 + .055*(1 if i % 2 else -1); p, n = f(y, _col(l, s), .070); p2, _ = f(y - .5, _col(l, .750), .070); huella(m, p, n, uni(p2 - p), .050, 'LuzP', .008)
    de_capa(m, 'Capa5D'); en = S['en_hombros']; m.pieza('PelusaA', (0, 0, 0), G.NOMBRE)                                    # el cuello de pétalos que se levanta por detrás
    for j, (v, n_, L, w, a0, a1, i_) in enumerate(((.20, 9, .230, .098, 40, 74, 2), (.06, 8, .200, .088, 26, 58, 3))):
        for i in range(n_): a = 74 + 212*(i + .5)/n_; p, n = en(a, v); petalo_rosa(m, p + n*(.012 + .014*j), V(math.sin(rad(a)), 0, math.cos(rad(a))), Y, L, w, a0, a1, petalo_cols(i_ if i % 2 else 0), NU=7, NV=7, filo=.0042, g=.007)
    EV.blanda(m, 'PelusaA', EV.pesos_pelerina); estrella_norte(m, E)
def estrella_norte(m, E):
    """La rosa de los vientos a la espalda: ocho puntas de esmalte con filo de oro, el aro con sus marcas y, al centro, la huella que brilla."""
    c = V(0, 1.300, -.455); m.pieza('RosaV', c.copy(), 'Torso'); n = uni(V(0, .10, -1)); u = uni(Y - n*Y.dot(n)); s = np.cross(u, n); M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2 = tt('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2'); o = lambda r, h, N=40: np.array([c + (s*math.cos(t) + u*math.sin(t))*r + n*h for t in (2*math.pi*(i + .5)/N for i in range(N))])
    for i in range(8): t = rad(45*i + 22.5); d = u*math.cos(t) + s*math.sin(t); punta2(m, c - n*.020, d, n, .430, .040, .014, t_('G0'), t_('G2'), mat='Metal')
    for i in (1, 3, 5, 7): t = rad(45*i); d = u*math.cos(t) + s*math.sin(t); punta2(m, c - n*.006, d, n, .600 if i in (1, 7) else .500, .112, .036, T0, T2, filo=.0085); m.gema(c + d*((.600 if i in (1, 7) else .500) + .018), d, .018, .030, W1, 'VidM', n=6)
    for i, L in ((0, .640), (2, .690), (4, .500), (6, .690)): t = rad(45*i); d = u*math.cos(t) + s*math.sin(t); punta2(m, c + n*.004, d, n, L, .130, .046, M0, M2, filo=.0095); m.gema(c + d*(L + .020), d, .022, .036, W1, 'VidV', n=6)
    for r, g in ((.300, .0140), (.345, .0070)): h = list(o(r, .012)); m.tubo(h + h[:2], [g]*42, met, 'Metal', n=6, jit=.02)
    for i in range(24): t = 2*math.pi*i/24; d = u*math.cos(t) + s*math.sin(t); m.tubo([c + d*.306 + n*.014, c + d*(.340) + n*.014], [.0055 if i % 3 == 0 else .0034]*2, met, 'Metal', n=4)
    m.loft([o(.165, -.01, 24), o(.172, .050, 24), o(.158, .070, 24), o(.140, .062, 24)], met, 'Metal', (False, False), jit=.02); m.loft([o(.146, .050, 24), o(.140, .058, 24), o(.02, .060, 24)], lo(T3, oscuro()[1], .5), 'Flor', (False, True), jit=.02); huella(m, c + n*.062 - u*.004, n, u, .104, 'LuzQ', .014)
def armadura(m, E): torso(m, E); mangas(m, E); bandolera(m, E); manto(m, E); hombros(m, E); capa(m, E)

# ------------------------------------------------------------------------------ CASCO
def casco(m, E): (sombrero_rosa if S['ella'] else copa_roble)(m, E)
def copa_roble(m, E):
    """La capucha de hojas: nacen en la frente y caen hacia la nuca, una vuelta sobre otra. De las sienes salen dos ramas con hojas y bellotas encendidas."""
    en, f = Q.capucha(m, E); O = S['O_casco']; HC = S['HC']; az = random.Random(9); G0, G1, G2, M1, M3 = tt('G0', 'G1', 'G2', 'M1', 'M3'); m.pieza('Nuca', (0, 0, 0), G.NOMBRE); nuca(m, E); m.pieza('DiademaA', HC.copy(), 'Cabeza')
    for j, (a, n_, ab, L, w, k, co) in enumerate(((186, 7, 44, .260, .084, .040, (0, 1, 3, 0, 4, 1, 0)), (164, 7, 47, .260, .084, .046, (1, 0, 2, 1, 0, 3, 1)), (142, 7, 48, .260, .084, .052, (0, 4, 1, 2, 1, 0, 5)), (120, 7, 46, .250, .082, .058, (1, 1, 3, 0, 2, 1, 1)), (99, 6, 40, .235, .080, .064, (2, 0, 1, 3, 1, 4)))):
        for i in range(n_):
            l = ab*(2*(i + (.5 if j % 2 else .25))/(n_ - .25) - 1); l = max(-ab, min(ab, l)); p = en(l, a, k); nn = uni(p - O); q = en(l*1.05, a + 14, k); hoja(m, p, uni(uni(q - p) + nn*(.22 + .05*(i % 2)) + X*az.uniform(-.14, .14)), nn, L*az.uniform(.90, 1.12), w, hoja_cols(co[i]), -.18, vena=.0048)
    BO = linea([(-84, -10), (-70, 22), (-52, 52), (-28, 66), (0, 61), (28, 66), (52, 52), (70, 22), (84, -10)], n=6); BK = lambda t: (float(np.interp(t, np.linspace(0, 1, len(BO)), [q[0] for q in BO])), float(np.interp(t, np.linspace(0, 1, len(BO)), [q[1] for q in BO])))
    for j, (n_, L, w, da, k, fr_, co) in enumerate(((17, .265, .086, 11, .058, .15, (1, 2, 0, 1, 3, 2)), (16, .200, .068, 2, .082, .55, (0, 3, 1, 4, 0, 5, 1)))):          # la melena de hojas que enmarca la cara
        for i in range(n_):
            t = (i + .5*(1 - j) + .25)/(n_ - .5*j); t = min(1, max(0, t)); l, a = BK(t); p = en(l, a + da, k); ra = uni((p - O)*V(1, 1, 0) + Y*.02); hoja(m, p, uni(ra + Z*(fr_*.55) + V(az.uniform(-.14, .14), az.uniform(-.10, .10), 0)), uni(Z + ra*(-.45*fr_) + Y*.2), L*az.uniform(.88, 1.10)*(.80 if abs(l) > 74 else 1), w, hoja_cols(co[i % len(co)]), -.12, vena=.0046)
    p = en(0, 68, .130) + V(0, .012, .085); n = uni(V(0, .22, 1)); brujula(m, p, n, Y, .104)                                                 # la brújula de la frente
    for e in (1, -1):
        b = en(e*31, 104, .030); L = [b, b + V(e*.060, .110, -.020), b + V(e*.165, .215, -.050), b + V(e*.215, .345, -.035), b + V(e*.190, .490, -.010)]; P = rama(m, L, .036, .012, K=16); luces = []
        for i, d, L2 in ((5, V(e*.95, .30, .20), .170), (9, V(-e*.60, .80, .15), .150), (11, V(e*.90, .55, -.20), .150)):
            c = P[i]; d = uni(d); Z_ = rama(m, [c, c + d*L2*.5 + Y*.012, c + d*L2 + Y*.045], .019, .007, n=6, K=7); luces.append((Z_[-1], uni(d + Y*.3)))
        luces.append((P[-1], uni(V(-e*.1, 1, 0))))
        for j, (c, d) in enumerate(luces):
            a, b2 = marco(d)[:2]
            for i in range(4 if j != 1 else 3): t = 2*math.pi*(i + .3*j)/(4 if j != 1 else 3); o = a*math.cos(t) + b2*math.sin(t); hoja(m, c - d*.02, uni(d*.75 + o), uni(d - o*.4), .135*az.uniform(.9, 1.15), .046, hoja_cols((1, 3, 4, 2, 5, 1)[(i + j*2 + (e > 0)) % 6]), -.15, vena=.0036)
            if j in (0, 2, 3): bellota(m, c + (d*.012 if j == 3 else -Y*.018), d if j == 3 else uni(-Y + d*.35), .036 if j != 3 else .042)
        p = en(e*48, 100, .070); hoja(m, p, uni(V(e*.7, .4, .5)), uni(p - O), .15, .05, hoja_cols(2), -.15)
    p = en(36, 64, .130); n = uni(V(.16, .22, 1)); u_ = uni(V(.25, .9, .2)); a, b = marco(n, u_)[:2]                 # la lupa: baja sobre el ojo cuando apunta
    c = p + n*.030 + V(.035, .045, .02); kl = 1.25; o = lambda r, h: ovalo(c + n*h, a, b, r*kl, r*kl, n=20, p=2, fase=.5); m.pieza('LupaA', p.copy(), 'DiademaA'); m.loft([o(.068, -.014), o(.076, -.010), o(.076, .014), o(.066, .020), o(.060, .010)], met, 'Metal', (False, False), jit=.02); m.loft([o(.062, .000), o(.058, .010), o(.03, .017), o(.004, .019)], lambda u, k, c_, n_: mz(rgb('#6fa39a'), rgb('#e6fff6'), ac(.35 + .11*(k % 9))), 'Metal', (True, True), jit=.05); [m.loft([ovalo(c + n*h + (a*x + b*y)*kl, a, b, r*k_, r*k_*1.5, n=8, p=2, fase=.5) for h, k_ in ((.016, 1), (.021, .8), (.022, .1))], W1, 'VidW', jit=0, jit_p=0) for x, y, r in ((-.022, .024, .012), (.024, -.022, .006))]; m.tubo([p - V(.02, .02, 0), p + n*.03 - b*.03, c - b*.090], [.012, .011, .010], met, 'Metal', n=6); m.gema(p + n*.02 - V(.015, .015, 0), n, .022, .016, G0, 'Metal', n=7)
def nuca(m, E):
    """La tela que junta la capucha con el manto."""
    HC = S['HC']; w = lambda p: E.lleva(R.pesos_caida, p[None])[0]; M1, M2, M3, M4 = tt('M1', 'M2', 'M3', 'M4'); A = np.linspace(76, 284, 40); fi = []; cl = ((-.030, .352, .372, -.040), (-.110, .348, .372, -.045), (-.200, .318, .350, -.032), (-.280, .286, .316, -.018), (-.350, .270, .300, -.008)); k = 1.0; m.en('Nuca'); az = random.Random(2)
    for y in np.linspace(-.030, -.350, 9): x = [float(np.interp(-y, [-q[0] for q in cl], [q[i] for q in cl])) for i in (1, 2, 3)]; fi.append([w(HC + V(math.sin(rad(a))*x[0]*k, y, x[2] + math.cos(rad(a))*x[1]*k)) for a in A])
    P = R2.aparta(np.array(fi), .020, 4); N = normales(P, w(HC + V(0, -.15, 0))); pano(m, P, N, .014, lambda c, n, u, v: mz(M4, M2, ac(.36 + .34*n[1])), 'TelaS', dorso=lambda c, n, u, v: M4, borde=M3, jit=.03)
    for j, i0 in enumerate((4, 1)):
        for i in range(9): c = 2 + int((i + .5*(j % 2))*4.2); c = min(37, c); p, n = P[i0, c] + N[i0, c]*(.018 + .012*j), N[i0, c]; hoja(m, p, uni(uni(P[min(8, i0 + 2), c] - P[i0, c]) + n*.22), n, .225*az.uniform(.9, 1.1), .076, hoja_cols((0, 1, 2, 1, 4, 0, 3, 1, 0)[(i + 2*j) % 9]), -.12, vena=.0045)
    EV.blanda(m, 'Nuca', lambda P: C.cuatro(*R.pesos_caida(P)))
def mono_(m, c, n, L):
    """El moño turquesa de atrás: dos lazadas, el nudo y dos puntas."""
    T1, T2, T3 = tt('T1', 'T2', 'T3'); u = uni(Y - n*Y.dot(n)); s = np.cross(u, n); col = lambda c_, nn, a, b: mz(T3, T1, ac(.34 + .40*nn[1] + .30*abs(nn[2]) + .12*math.cos(b*9)))
    for e in (1, -1):
        P = np.array([[c + s*e*L*math.sin(math.pi*a)**.85 + n*(.030 + .085*math.sin(2*math.pi*a)) + u*((.030 + .105*math.sin(math.pi*a)**.8)*z + .055*math.sin(math.pi*a)) for z in np.linspace(-1, 1, 7)] for a in np.linspace(.02, .98, 17)]); N = normales(P, c + s*e*L*.5 + n*.03); pano(m, P, N, .010, col, 'TelaS', dorso=lambda c_, nn, a, b: mz(T3, T2, .4), borde=t_('G1'), jit=.02); [cordon(m, [P[i, j] for i in range(17)], .0062) for j in (0, 6)]
        P = np.array([[c + s*e*(.035 + .200*a + .035*math.sin(a*5)) - u*(.330*a) + n*(.040 + .035*math.sin(a*6 + e)) + (s*.94 + u*e*.30)*z*(.030 + .034*a) - u*(.050*(1 - abs(z)) if a > .99 else 0)*-1 for z in np.linspace(-1, 1, 5)] for a in np.linspace(0, 1, 10)]); N = normales(P, c - n*2); pano(m, P, N, .009, col, 'TelaS', dorso=lambda c_, nn, a, b: mz(T3, T2, .4), borde=t_('G1'), jit=.02); cordon(m, [P[i, 0] for i in range(10)] + [P[-1, j] for j in range(1, 4)] + [P[i, 4] for i in range(9, -1, -1)], .0058)
    m.loft([ovalo(c + n*(.045 + h), s, u, .050*k, .056*k, n=12, p=2.4, fase=.5) for h, k in ((-.05, .8), (-.02, 1.0), (.02, 1.0), (.040, .75), (.048, .2))], lambda a, b, c_, nn: mz(T3, T1, ac(.45 + .5*nn[1])), 'TelaS', jit=.03); huella(m, c + n*.094, n, u, .034, 'Metal', .008, t_('G0'))
def sombrero_rosa(m, E):
    """El sombrero es una rosa abierta, ladeada, y ella asoma por debajo. Del medio sale la veleta: un sabueso de oro que corre y apunta al rastro."""
    T.T.casco_base(); O = S['O_casco']; HC = S['HC']; m.pieza('Gorro', HC.copy(), 'Cabeza'); G0, G1, G2, T0, T1, T2, T3, M1, M3, M4, I0 = tt('G0', 'G1', 'G2', 'T0', 'T1', 'T2', 'T3', 'M1', 'M3', 'M4', 'I0'); U = uni(V(-.20, 1, .44)); a, b = marco(U, Z)[:2]; c = HC + V(-.020, .365, -.120)          # a: a los lados, b: adelante
    if abs(a[0]) < .5: a, b = b, a
    a = a if a[0] > 0 else -a; b = np.cross(a, U); b = b if b[2] > 0 else -b; q = lambda t, r, h: c + (a*math.sin(t) + b*math.cos(t))*r + U*h
    m.loft([np.array([q(2*math.pi*(i + .5)/20, r, h) for i in range(20)]) for r, h in ((.200, -.100), (.270, -.050), (.285, .030), (.255, .120), (.180, .175), (.06, .200))], lo(M4, M3), 'Flor', (False, True), jit=.03)
    for i in range(10): t = 2*math.pi*(i + .5)/10; o = uni(q(t, 1, 0) - c); de = max(0, math.cos(t)); hoja(m, q(t, .250, .004 + .03*de), uni(o - U*(.10 - .16*de)), U, .330*(1 - .30*de**2), .092, (T3, T3, T2, T1), -.10, forma=ROSAL, vena=.0044)          # los sépalos y las hojas, por debajo
    for j, (n_, r, h, L, w, a0, a1, i_) in enumerate(((8, .215, .010, .365, .205, 50, 104, (0, 3)), (7, .180, .060, .310, .185, 28, 84, (3, 1)), (6, .135, .105, .260, .160, 8, 56, (1, 3)), (5, .085, .130, .215, .125, -8, 30, (0, 1)), (3, .038, .150, .170, .085, -16, 14, (2, 0)))):
        for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_ + .2*j; o = uni(q(t, 1, 0) - c); petalo_rosa(m, q(t, r, h), o, U, L, w, a0, a1, petalo_cols(i_[i % 2]), rizo=.16, filo=.0060, g=.010)
    h = [q(t, .300, -.022) for t in np.linspace(0, 2*math.pi, 33)]; cordel(m, h, .0190, [T1, T3], 'TelaS', n=6, paso=1.5)
    p = q(.62, .330, -.004); n = uni(uni(p - c) + Z*.35); brujula(m, p + n*.012, n, Y, .078)
    for e in (.92, 1.12): t = e; x = q(t, .325, -.02); L_ = [x, x + V(.02, -.10, .02), x + V(.05, -.20, .0), x + V(.045, -.30, .03)]; A2.pluma(m, [curva([(i/3, z) for i, z in enumerate(L_)], s) for s in np.linspace(0, 1, 9)], [uni(p - c)]*9, .026, (T3, T2, T1, T0), 'TelaS', g=.1, cana=0, pf=((0, .7), (.9, 1), (1, .5)), filo=.0034)          # las cintas
    mono_(m, HC + V(0, .225, -.350), uni(V(0, .22, -1)), .300)
    v0 = q(0, 0, .19); top = v0 + Y*.455; m.tubo([v0 - Y*.05, top], [.0135, .0095], met, 'Metal', n=7, jit=.02); bola(m, v0 + Y*.120, .030, met, 'Metal', n=10); bola(m, top + Y*.012, .020, W1, 'VidV', n=10); m.pieza('LunaC', v0 + Y*.27, 'Gorro')
    for i in range(4): t = math.pi/4 + math.pi*i/2; d = X*math.cos(t) + Z*math.sin(t); m.en('Gorro'); m.tubo([v0 + Y*.120, v0 + Y*.120 + d*.135], [.0060, .0050], met, 'Metal', n=5); m.gema(v0 + Y*.120 + d*.150, d, .014, .024, W1, ('VidV', 'VidM')[i % 2], n=6)
    m.en('LunaC'); d = uni(V(.80, 0, .60)); k = v0 + Y*.235; m.tubo([k - d*.270, k + d*.270], [.0085]*2, met, 'Metal', n=6, jit=.02); punta2(m, k + d*.255, d, Y, .115, .042, .012, G0, G2, mat='Metal'); [hoja(m, k - d*.170, uni(-d + Y*e*.55), uni(np.cross(d, Y)), .140, .040, (G2, G1, G0, G0), 0, mat='Metal', vena=0, forma=ROSAL, g=.12) for e in (1, -1)]; sabueso(m, k + Y*.118, d, Y, .340, .020)
    for e in (1, -1):                                                                                                     # los pendientes de la orilla
        for l in (40, 62): p = R.casco(e*l, 62 if l == 40 else 46, .080)

# ------------------------------------------------------------------------------ ARMA: una sola que se rearma
def _ejes(l='I'):
    """Dónde la toma la mano: el puño (G_), hacia dónde sale el tiro (f, los nudillos), arriba (a, el pulgar) y el costado (n)."""
    if l == 'I': G_, a, f, n = EV._ejes_arma(); return G_, f, a, np.cross(f, a)
    G_, a, f, s = T_ejes('D'); return G_, f, a, np.cross(f, a)
import negro_ropa as _NR
T_ejes = _NR.ejes_daga
K_ARMA = dict(arma=1.26, arma_pistolas=1.30, arma_rifle=1.14)
class _Arma:
    """Dibuja con las medidas del arma: x hacia la boca, y hacia arriba, z al costado."""
    def __init__(s, m, l): s.m = m; s.G, s.f, s.a, s.n = _ejes(l)
    def q(s, x, y=0.0, z=0.0): return s.G + s.f*x + s.a*y + s.n*z
    def sec(s, x, y, ry, rz, p=2.6, N=12, z=0.0): return ovalo(s.q(x, y, z), s.n, s.a, rz, ry, n=N, p=p, fase=.5)
    def caja(s, L, col, mat, **k): s.m.loft([s.sec(*z) for z in L], col, mat, **k)
    def aro(s, x, y, r, g=.012, z=0.0, w=.012): s.m.loft([s.sec(x + h, y, r*k, r*k, 2, 14, z) for h, k in ((-w, .90), (-w*.5, 1 + g/r), (w*.5, 1 + g/r), (w, .90))], met, 'Metal', jit=.02)
def _empunadura(A, L3, L1):
    """El puño de nogal con su casquillo, el gatillo y el guardamonte: igual en las tres formas."""
    m = A.m; ma = lo(L3, L1, .45); m.loft([ovalo(A.q(x, y), A.n, uni(A.f*.95 + A.a*.30), .026*k, .036*k, n=10, p=2.4, fase=.5) for x, y, k in ((.026, .062, 1.1), (.010, .030, 1.0), (-.008, -.010, 1.0), (-.026, -.052, 1.08), (-.040, -.086, 1.26), (-.045, -.098, 1.18))], ma, 'Madera', jit=.04); m.loft([ovalo(A.q(x, y), A.n, uni(A.f*.95 + A.a*.30), .034*k, .046*k, n=10, p=2.4, fase=.5) for x, y, k in ((-.040, -.084, 1.0), (-.046, -.100, 1.06), (-.051, -.112, .7))], met, 'Metal', jit=.02)
    m.tubo([A.q(x, y) for x, y in ((.040, .040), (.050, .004), (.080, -.012), (.112, .004), (.120, .042))], [.0075]*5, met, 'Metal', n=6, jit=.02); m.tubo([A.q(.074, .042), A.q(.082, .020), A.q(.076, .004)], [.0075, .0065, .0045], met, 'Metal', n=5)
def _perrillo(A, x, y, z, k=1.0):
    """El percutor es una cabecita de sabueso que muerde."""
    m = A.m; o = lambda h, v, ry, rz: ovalo(A.q(x + h*k, y + v*k, z), A.n, A.a, rz*k, ry*k, n=8, p=2.2, fase=.5); m.loft([o(-.030, .016, .010, .010), o(-.020, .026, .021, .019), o(.004, .028, .021, .019), o(.018, .020, .013, .013), o(.040, .014, .010, .010), o(.046, .013, .005, .005)], met, 'Metal', jit=.02); m.tubo([A.q(x - .012*k, y - .016*k, z), A.q(x - .016*k, y + .014*k, z)], [.012*k, .014*k], met, 'Metal', n=6)
    for e in (1, -1): m.mechon(A.q(x - .008*k, y + .040*k, z + e*.014*k), uni(-A.a*.9 - A.f*.4 + A.n*e*.35), .036*k, .011*k, .005*k, t_('G1'), t_('G2'), arriba=A.n*e, mat='Metal', perfil=((0, .7), (.6, 1), (1, .3)), jit=.02, jit_p=0)
    m.gema(A.q(x + .012*k, y + .036*k, z + .013*k), A.n, .005*k, .004*k, W1, 'VidV', n=5); m.gema(A.q(x + .012*k, y + .036*k, z - .013*k), -A.n, .005*k, .004*k, W1, 'VidV', n=5)
def _canon(A, x0, x1, y, r, z0=0.0, z1=0.0, boca=.095, largo=1.5):
    """Un cañón de bronce oscuro que se abre en boca de cuerno (él) o de rosa (ella)."""
    m = A.m; ella = S['ella']; a_, b_ = (rgb('#3b3f44'), rgb('#b5bcc0')) if not ella else (rgb('#5b4a4c'), rgb('#e6cfc8')); P = [A.q(mz(x0, x1, t), y, mz(z0, z1, t**1.8)) for t in np.linspace(0, 1, 8)]; m.tubo(P, [r]*8, lambda u, k, c, n: mz(a_, b_, ac(.40 + .5*n[1] + .25*n[2])), 'Metal', n=10, jit=.02); d = uni(P[-1] - P[-3])
    if boca: boca_cuerno(m, P[-1] + d*boca*largo*.80, d, boca, largo=largo, gordo=r/boca*1.02, petalos=0 if not ella else 8, N=18 if not ella else 32)
    return P, d
def _tabla(m, A, L, c0, c1): A.caja(L, lambda u, k, c, n: mz(c0, c1, ac(.40 + .42*n[1] + .22*n[2] + .12*math.sin(u*31 + k))), 'Madera', jit=.04)
def crece(m, A, n0, k):
    """Todo lo que no es el puño, más grande, medido desde la mano."""
    for c in m.piezas[m.act]['caras'][n0:]: c[0] = A.G + (np.asarray(c[0], float) - A.G)*k
def _culata(A, L3, L1):
    m = A.m; _tabla(m, A, [(.020, .062, .030, .026), (-.040, .052, .032, .026), (-.120, .030, .040, .028), (-.230, -.002, .062, .032), (-.330, -.028, .078, .034), (-.372, -.036, .080, .033)], L3, L1); A.caja([(-.368, -.036, .084, .037), (-.384, -.038, .088, .038), (-.396, -.038, .072, .030)], met, 'Metal', jit=.02)
    for e in (1, -1): huella(m, A.q(-.262, -.008, e*.036), A.n*e, uni(-A.f*.2 + A.a), .042, 'LuzP', .007); hoja(m, A.q(-.060, .050, e*.030), uni(-A.f + A.a*-.28), A.n*e, .150, .036, (t_('G2'), t_('G1'), t_('G0'), t_('G0')), 0, mat='Metal', vena=0, g=.14, forma=ROBLE if not S['ella'] else ROSAL)
def _cajon(A, x1=.170):
    """El mecanismo: caja de bronce grabada, con la brújula al costado."""
    m = A.m; A.caja([(-.020, .080, .030, .030, 3.2), (-.006, .080, .046, .046, 3.2), (x1, .080, .048, .050, 3.2), (x1 + .014, .080, .036, .040, 3.2)], met, 'Metal', jit=.02); M1, M3 = tt('M1', 'M3')
    for e in (1, -1): rombo(m, A.q(.036, .082, e*.047), A.n*e, A.f, .030, (M3, M1), 'Flor'); m.gema(A.q(.036, .082, e*.052), A.n*e, .010, .008, W1, 'VidV', n=6)
def _cintas(A, x, y, n=2):
    """Lo que cuelga del arma: la chapa dorada y dos hojas (él) o dos cintas (ella)."""
    m = A.m; ella = S['ella']; p = A.q(x, y); aro(m, p, A.f, .014, .0045, t_('G0'), n=10, n2=5); c = p - A.a*.052 + A.n*.004; m.loft([ovalo(c + A.n*h, A.f, A.a, r, r, n=14, p=2, fase=.5) for h, r in ((-.007, .030), (0, .034), (.007, .030))], met, 'Metal', jit=.02); huella(m, c + A.n*.007 - A.a*.002, A.n, A.a, .019, 'LuzQ', .004); huella(m, c - A.n*.007 - A.a*.002, -A.n, A.a, .019, 'LuzQ', .004)
    for i, e in enumerate((1, -1)): (hoja(m, p - A.a*.010, uni(-A.a*.8 + A.f*e*.8), A.n, .105, .032, hoja_cols((3, 1)[i]), -.1) if not ella else hoja(m, p - A.a*.010, uni(-A.a*.8 + A.f*e*.8), A.n, .100, .030, tt('T3', 'T3', 'T2', 'T1'), -.1, forma=ROSAL))
def escopeta(m, E):
    """Los dos cañones juntos."""
    m.en('Baston'); A = _Arma(m, 'I'); L0, L1, L2, L3, M1, M3, G0 = tt('L0', 'L1', 'L2', 'L3', 'M1', 'M3', 'G0'); _empunadura(A, L3, L1); n0 = len(m.piezas['Baston']['caras']); _culata(A, L3, L1); _cajon(A)
    for e in (1, -1): _canon(A, .150, .600, .096, .0375, e*.036, e*.092, .098, 1.45); _perrillo(A, .000, .126, e*.030, 1.25)
    _tabla(m, A, [(.170, .050, .026, .040), (.200, .046, .034, .052), (.330, .048, .034, .054), (.430, .054, .026, .046), (.450, .058, .012, .030)], L3, L1); cordel(m, [A.q(x, .044) for x in np.linspace(.225, .325, 8)], .0480, [M1, M3], 'TelaS', n=9, paso=1.5)
    for x, w in ((.462, .088), (.560, .105)): A.caja([(x - .013, .096, .040, w*.86, 3), (x - .008, .096, .047, w, 3), (x + .008, .096, .047, w, 3), (x + .013, .096, .040, w*.86, 3)], met, 'Metal', jit=.02)
    brujula(m, A.q(.100, .134), A.a, A.f, .050, False); huella(m, A.q(.100, .147), A.a, A.f, .020, 'LuzQ', .004); m.tubo([A.q(.17, .142), A.q(.44, .142)], [.0085]*2, met, 'Metal', n=5); m.gema(A.q(.562, .152), A.a, .012, .016, W1, 'VidV', n=6); _cintas(A, -.150, -.022); crece(m, A, n0, K_ARMA['arma'])
def pistola(m, l, nombre):
    """Medio arma: un cañón con su boca."""
    m.en(nombre); A = _Arma(m, l); L1, L3, M1, M3 = tt('L1', 'L3', 'M1', 'M3'); _empunadura(A, L3, L1); n0 = len(m.piezas[nombre]['caras']); A.caja([(-.052, .076, .022, .020, 2.8), (-.040, .080, .036, .032, 2.8), (.110, .082, .040, .036, 2.8), (.124, .084, .032, .030, 2.8)], met, 'Metal', jit=.02); _canon(A, .110, .300, .092, .0340, 0, 0, .088, 1.35); _tabla(m, A, [(.110, .056, .014, .022), (.130, .052, .022, .030), (.220, .058, .020, .028), (.245, .064, .010, .018)], L3, L1); A.aro(.255, .092, .036, .010); _perrillo(A, -.026, .116, 0, 1.25)
    for e in (1, -1): rombo(m, A.q(.036, .084, e*.035), A.n*e, A.f, .028, (M3, M1), 'Flor'); m.gema(A.q(.036, .084, e*.040), A.n*e, .010, .008, W1, 'VidV', n=6)
    m.gema(A.q(.262, .136), A.a, .010, .014, W1, 'VidV', n=6); crece(m, A, n0, K_ARMA['arma_pistolas']); _cintas(A, -.052, -.106)
def rifle(m, E):
    """Los cañones uno detrás del otro, y la brújula y la lupa hechas mira."""
    m.en('Baston'); A = _Arma(m, 'I'); L0, L1, L2, L3, M1, M3, T1, T3 = tt('L0', 'L1', 'L2', 'L3', 'M1', 'M3', 'T1', 'T3'); _empunadura(A, L3, L1); n0 = len(m.piezas['Baston']['caras']); _culata(A, L3, L1); _cajon(A); _canon(A, .150, .620, .094, .0400, boca=0); _canon(A, .600, 1.080, .094, .0320, 0, 0, .070, 1.3); _perrillo(A, -.004, .124, 0, 1.2)
    _tabla(m, A, [(.170, .054, .024, .036), (.200, .050, .034, .044), (.400, .052, .032, .044), (.540, .060, .022, .036), (.570, .064, .010, .022)], L3, L1); cordel(m, [A.q(x, .050) for x in np.linspace(.265, .375, 8)], .0430, [M1, M3], 'TelaS', n=9, paso=1.5)
    for x in (.590, .640): A.aro(x, .094, .042, .014, w=.016)
    A.aro(.860, .094, .034, .010); hoja(m, A.q(.700, .128), A.f, A.a, .150, .034, (t_('G2'), t_('G1'), t_('G0'), t_('G0')), 0, mat='Metal', vena=0, forma=ROBLE if not S['ella'] else ROSAL)
    y = .206; A.caja([(-.090, y, .034, .034, 2, 14), (-.086, y, .046, .046, 2, 14), (-.050, y, .046, .046, 2, 14), (-.034, y, .033, .033, 2, 14), (.180, y, .033, .033, 2, 14), (.220, y, .054, .054, 2, 14), (.300, y, .058, .058, 2, 14), (.306, y, .050, .050, 2, 14)], lambda u, k, c, n: mz(T3, T1, ac(.4 + .5*n[1] + .2*n[2])) if .42 < u < .62 else met(u, k, c, n), 'Metal', jit=.02)
    for x, r, e in ((.302, .050, 1), (-.088, .036, -1)): m.loft([ovalo(A.q(x + e*h, y), A.n, A.a, r*k, r*k, n=14, p=2, fase=.5) for h, k in ((0, 1.0), (.008, .8), (.013, .4), (.014, .05))], W1, 'VidV', jit=0, jit_p=0); m.loft([ovalo(A.q(x + e*h, y + r*.30, r*.25), A.n, A.a, r*k, r*k, n=8, p=2, fase=.5) for h, k in ((.010, .30), (.016, .24), (.017, .03))], W1, 'VidW', jit=0, jit_p=0)
    for x in (.000, .150): m.tubo([A.q(x, .118), A.q(x, y - .030)], [.016, .012], met, 'Metal', n=6); A.aro(x, y, .034, .010)
    brujula(m, A.q(.075, y + .034), A.a, A.f, .040, False)
    for e in (1, -1): rama(m, [A.q(.800, .070, e*.012), A.q(.700, .046, e*.028), A.q(.560, .034, e*.040)], .012, .006, n=6, K=7)                                                  # las patas, plegadas
    _cintas(A, -.150, -.022); crece(m, A, n0, K_ARMA['arma_rifle'])
def armas(m, E, viste):
    """Cada forma en su ranura: arma (la escopeta), arma_pistolas y arma_rifle."""
    G2_ = T_ejes('D')[0]; m.pieza('PistolaD', np.array(G2_, float), 'ManoD'); viste(m, 'arma', escopeta, m, E); viste(m, 'arma_rifle', rifle, m, E); viste(m, 'arma_pistolas', pistola, m, 'I', 'Baston'); viste(m, 'arma_pistolas', pistola, m, 'D', 'PistolaD')

# ------------------------------------------------------------------------------ RAREZAS
def epico(m, E, viste):
    """Cristales que brotan entre las hojas."""
    cr = lambda p, d, L, w, mt: EV.cristal(m, p, d, L, w, mt); ella = S['ella']
    def hombros_():
        en = S['en_hombros']
        for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
            m.en('TulipanH' + l)
            for i in range(5): p, n = en(a0 + (i - 2)*20, .98); cr(p + n*.014, uni(n + V(sg*.40, .10 + .22*(i % 2), 0)), .140 + .050*(i % 2), .026, 'VidM' if i % 2 else 'VidV')
    def frente():
        m.en('Gorro')
        for sg in (1, -1):
            for i, l in enumerate((22, 38, 54)): p = S['O_casco'] + R.casco_d(sg*l, 92 + 6*i)*(S['r_casco'](sg*l, 92 + 6*i) + .060); n = uni(p - S['O_casco']); cr(p, uni(n*.8 + Y*.8), .170 - .022*i, .024 - .003*i, 'VidM' if i % 2 == 0 else 'VidV')
    viste(m, 'armadura_epico', hombros_); viste(m, 'casco_epico', frente)
def legendario(m, E, viste):
    """Los Perros de Caza, la constelación: el aro del cielo detrás de la cabeza con sus marcas, y los dos sabuesos de estrellas que se persiguen alrededor."""
    ella = S['ella']; k0 = 1.0 if not ella else .95
    def cielo():
        c = S['HC'] + V(0, .235 if not ella else .200, -.400); m.piezas['Aureola'].update(pivote=c.copy(), padre='Cabeza') if 'Aureola' in m.piezas else m.pieza('Aureola', c.copy(), 'Cabeza'); m.en('Aureola'); q = lambda r, t, z=0.0: c + (X*math.sin(t) + Y*math.cos(t))*r*k0 + Z*z
        for r, g, mt in ((.640, .0130, 'LuzQ'), (.700, .0070, 'LuzP')): h = [q(r, 2*math.pi*i/72) for i in range(72)]; m.tubo(h + h[:2], [g]*74, W1, mt, n=6, jit=0, jit_p=0)
        for i in range(36): t = 2*math.pi*i/36; m.tubo([q(.648, t), q(.692 if i % 3 else .735, t)], [.0050 if i % 3 else .0085]*2, W1, 'LuzP' if i % 3 else 'LuzQ', n=4, jit=0)
        for i in range(4): t = 2*math.pi*(i + .5)/4; estrella(m, q(.770, t), Z, uni(q(1, t) - c), .085, 'LuzQ')
        for t0 in (-.62, -.62 + math.pi): o = uni(q(1, t0) - c); d = V(o[1], -o[0], 0); constelacion(m, q(.845, t0), d, o, .50*k0, curva_=.50/.845)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            m.en('BabuchaP' + l); b = S['TOBILLO']*V(sg, 1, 1)
            for i in range(5): t = rad(-60 + 60*i); d = V(sg*math.cos(t), 0, -math.sin(t)); p = b + d*V(.215, 0, .235) + Y*(.05 + .05*(i % 2)); huella(m, p, uni(d + Y*.3), Y, .050, 'LuzP', .008); huella(m, p - d*.004, -uni(d + Y*.3), Y, .050, 'LuzP', .004)
    viste(m, 'casco_legendario', cielo); viste(m, 'zapatos_legendario', tobillos)
