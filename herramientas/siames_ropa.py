"""Lo que se pone el Siamés monje, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma (los puños). Se arma en reposo, sobre la piel de verdad.

Los dos son monjes boxeadores del Templo de Oro, el de la tierra de donde viene la raza. Todo lo que llevan sale de ahí:
  Él: tiara en forma de torre de templo, collar ancho de oro, hombreras de llamas de oro, banda azul zafiro cruzada, túnica azafrán y, en la espalda, el templo con el sol saliendo.
      Sus puños son cabezas de elefante de acero con colmillos de oro, sobre cuerda de cáñamo.
  Ella: tiara baja con jazmines y plumas de pavo real, guirnalda, chal plisado y, en la espalda, una cola entera de pavo real, del azul de sus ojos. Sus puños son abanicos de pluma de acero.
  Los dos llevan anillos de oro en la cola: la punta quebrada no los deja caer.
Lo de siempre sigue: naranjo (él) y rosado (ella), faja café, tobilleras crema y puños de acero azul con remaches de oro.
"""
import math, random
from contextlib import contextmanager
import numpy as np
from scipy.spatial import cKDTree
import siames_cuerpo as SC, mau_cuerpo as B, negro_ropa as T, monje_ropa as Q
import esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV
from prismas import *
from placas import linea
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel, banda
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, tn, tm, met, cordon, placas = T.W1, T.t_, T.ac, T.tn, T.tm, T.met, T.cordon, T.placas
rad = math.radians; sm = C.sm; ejes, mide = Q.ejes, Q.mide

# ------------------------------------------------------------------------------ colores
def paleta():
    q = lambda *h: tuple(rgb(x) for x in h); az = q('#8fd0ff', '#2f7fdc', '#1c4f9e', '#122f63'); oro = q('#fff6c0', '#ffd257', '#dd9428', '#83501a')
    if not S['ella']: return dict(M=q('#ffc672', '#f98d22', '#d8630f', '#9b420c', '#5c240a'), T=az, L=q('#a9764c', '#74482c', '#4a2c1c', '#291711'), I=q('#fff2d6', '#ead6ae', '#c2a679', '#88704f'), G=oro)
    return dict(M=q('#ffd0de', '#ff7fae', '#dd4a86', '#a52b63', '#661a42'), T=az, L=q('#b0826c', '#7c4e3c', '#523226', '#2e1b16'), I=q('#fffaf0', '#f6e8d2', '#d2bd9e', '#948068'), G=oro)
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
ACERO = [rgb(h) for h in ('#ffffff', '#c4d9f2', '#7f9dc6', '#46628f')]; SOGA = [rgb(h) for h in ('#f6e3b4', '#d6b777', '#a07c45', '#64492a')]; PAVO = [rgb(h) for h in ('#7df0e0', '#18a3ac', '#0b6480', '#0a3560')]
acero = lambda u, k, c, n: mz(ACERO[2], ACERO[0], ac(.34 + .52*n[1] + .22*n[2]))
def materiales(m):
    for n, r in (('TelaP', .85), ('TelaS', .8), ('Crema', .9), ('Madera', .5), ('Soga', .95), ('Flor', .85), ('Hojita', .8)): m.material(n, (.56, .56, .56), rug=r)
    m.material('Zafiro', (.02, .08, .20), emis=(.03, .30, 1.0), fuerza=1.05, rug=.2); m.material('Gema', (.02, .08, .20), emis=(.03, .30, 1.0), fuerza=1.0, rug=.2)
    m.material('LuzO', (.16, .10, .02), emis=(1.0, .60, .12), fuerza=1.05, rug=.3); m.material('LuzA', (.03, .10, .16), emis=(.10, .55, 1.0), fuerza=1.1, rug=.3); m.material('LuzV', (.02, .14, .12), emis=(.08, .92, .72), fuerza=1.0, rug=.3)
    m.material('Chi', (.05, .12, .16), emis=(.22, .78, 1.0), fuerza=1.1, rug=.3)
plano = lambda a, b: (lambda u, k, c, n: mz(a, b, ac(.42 + .5*n[1] + .2*n[2])))

# ------------------------------------------------------------------------------ las formas del templo
def llama(m, p, d, n, L, w, rizo=1.0, cols=None, g=.40, mat='Metal', K=9, dentro=None):
    """La llama de oro de los templos: nace gorda, se tuerce y termina en una punta que se riza. rizo: hacia qué lado y cuánto."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); a, b = cols or (t_('G2'), mz(t_('G1'), t_('G0'), .25)); lat = lambda t: rizo*L*(.17*math.sin(math.pi*t*1.05) - .30*max(0, t - .55)**1.5); P = [p + d*L*t + s*lat(t) for t in np.linspace(0, 1, K)]; se = []
    pf = lambda t: float(np.interp(t, (0, .10, .30, .55, .80, 1), (.62, .86, 1.0, .66, .30, .015)))
    for i, q in enumerate(P): dd = uni(P[min(K - 1, i + 1)] - P[max(0, i - 1)]); ss = uni(np.cross(n, dd)); f = pf(i/(K - 1)); se.append(np.array([q + ss*w*f, q + n*w*g*f, q - ss*w*f, q - n*w*g*.5*f]))
    m.loft(se, lambda u, k, c, nn: mz(a, b, ac(.38 + .42*nn[1] + .25*nn @ n)), mat, jit=.02, jit_p=0)
    if dentro is not None:
        a, b = dentro[:2]; mt = dentro[2] if len(dentro) > 2 else 'TelaS'; K2 = max(4, K - 3); se = []
        for i in range(K2): t = .10 + .58*i/(K2 - 1); q = p + d*L*t + s*lat(t) + n*w*(g*pf(t)*.62); dd = uni(d*L + s*(lat(t + .03) - lat(t - .03))/.06); ss = uni(np.cross(n, dd)); f = pf(t)*(.46 if 0 < i < K2 - 1 else .05); se.append(np.array([q + ss*w*f, q + n*w*.24*f, q - ss*w*f, q - n*w*.10*f]))
        m.loft(se, plano(a, b) if mt != 'Zafiro' else W1, mt, jit=.02, jit_p=0)
    return P[-1]
ficha = Q.ficha
def torre(m, b, e, r, h, n=12, mat='Metal', piso=None, gemas=True):
    """La torre del templo: campana, anillos cada vez más chicos y la aguja. b: base; e: hacia arriba; r: radio de abajo; h: alto."""
    a_, b_ = marco(e)[:2]; col = lambda u, k, c, nn: mz(t_('G2'), t_('G0'), ac(.40 + .5*(nn @ e) + .30*nn[2])); o = lambda y, k: ovalo(b + e*h*y, a_, b_, r*k, r*k, n=n, p=2.05, fase=.5)
    m.loft([o(y, k) for y, k in ((-.04, 1.00), (.00, 1.16), (.05, 1.16), (.07, 1.0), (.15, .98), (.24, .80), (.28, .62), (.30, .74), (.34, .74), (.36, .56))], col, mat, (True, True), jit=.02)
    for i in range(5): y = .37 + .070*i; k = .56 - .085*i; m.loft([o(y - .010, k*.70), o(y, k), o(y + .034, k), o(y + .050, k*.66)], col if i % 2 == 0 else plano(t_('T3'), t_('T1')), mat, jit=.02)
    m.loft([o(.71, .20), o(.76, .16), o(.86, .085), (o(1.0, .010))], col, mat, jit=.02)
    if gemas:
        for i in range(6): t = 2*math.pi*(i + .5)/6; d = a_*math.cos(t) + b_*math.sin(t); llama(m, b + d*r*1.08 + e*h*.03, uni(e + d*.32), d, h*.30, r*.34, .55*(1 if i % 2 else -1), dentro=(t_('T3'), t_('T1')), K=7)
    return b + e*h
def pluma_pavo(m, p, d, n, L, w, k=1.0, mat='Flor', alza=0.0, luz=False):
    """Una pluma de pavo real con su ojo: barbas verdes, bronce, turquesa y el corazón azul."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); placas(m, p, d, n, L, w, .012, .016, alza, (PAVO[3], PAVO[1]), forma=R.LOTO, g=.011, nervio=False, canto=.0065, mat=mat)
    c = p + d*L*.66 + n*(.018 + alza*.45); s = np.cross(d, n); q = lambda x, y, z: c + (s*x + d*y)*w + n*z; ov = lambda a, b, y0, z: np.array([q(a*math.cos(t), y0 + b*math.sin(t), z) for t in np.arange(10)*2*math.pi/10])
    for a, b, y0, z, co, mt in ((.62, .92, .0, .002, (t_('G2'), t_('G1')), 'Metal'), (.46, .68, -.06, .007, (PAVO[1], PAVO[0]), mat), (.29, .42, -.12, .012, (W1, W1) if luz else (t_('T3'), t_('T1')), 'Zafiro' if luz else mat)): m.loft([ov(a, b, y0, z - .006), ov(a, b, y0, z), ov(a*.7, b*.7, y0, z + .004)], plano(*co) if mt != 'Zafiro' else W1, mt, (False, True), jit=.02, jit_p=0)
def jazmin(m, c, n, r, col=None):
    """Una flor de jazmín: cinco pétalos blancos y el botón amarillo."""
    n = uni(n); s, u = marco(n)[:2]; a, b = col or (rgb('#e9dfe2'), rgb('#ffffff'))
    for i in range(5): t = 2*math.pi*i/5; d = s*math.cos(t) + u*math.sin(t); p = np.cross(n, d); m.loft([np.array([c + d*r*.10 + p*r*.10, c + d*r*.10 + n*r*.22, c + d*r*.10 - p*r*.10]), np.array([c + d*r*.62 + p*r*.34 + n*r*.16, c + d*r*.66 + n*r*.34, c + d*r*.62 - p*r*.34 + n*r*.16]), np.array([c + d*r + p*r*.03 + n*r*.05, c + d*r + n*r*.10, c + d*r - p*r*.03 + n*r*.05])], plano(a, b), 'Flor', (False, True), jit=.02, jit_p=0)
    m.gema(c + n*r*.22, n, r*.20, r*.16, t_('G1'), 'Flor', n=5)
def zafiro(m, c, n, r, arriba=Y): n = uni(n); a, b = marco(n, arriba)[:2]; m.loft([ovalo(c + n*h, a, b, r*k, r*k*1.25, n=10, p=2.1, fase=.5) for h, k in ((-.004, 1.32), (.008, 1.36), (.014, 1.12))], met, 'Metal', (False, True), jit=.02); m.loft([ovalo(c + n*h, a, b, r*k, r*k*1.25, n=8, p=2.1, fase=.5) for h, k in ((.012, 1.0), (.026, .74), (.032, .30))], W1, 'Zafiro', (False, True), jit=0, jit_p=0)
def emblema(m, c, n, u, k, *a, **q):
    """El emblema de los dos: la gema azul (su ojo) entre llamas de oro. Va donde las piezas prestadas llevaban la luna."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n)
    for g, L in ((0, 1.35), (52, 1.05), (-52, 1.05), (104, .85), (-104, .85)): d = u*math.cos(rad(g)) + s*math.sin(rad(g)); llama(m, c + d*k*.26, d, n, k*L*.80, k*.26, .5*(0 if g == 0 else 1 if g > 0 else -1), K=6)
    zafiro(m, c + n*k*.05, n, k*.34, u)
@contextmanager
def emblemas():
    v = T.luna; T.luna = emblema
    try: yield
    finally: T.luna = v

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """La túnica de siempre, ceñida y con pliegues, y la banda azul que le cruza el pecho. En ella, corpiño con canesú de oro."""
    ella = S['ella']; m.pieza('TunicaS', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.862, 1.420, 18); M0, M1, M2, M3, M4 = (t_(f'M{i}') for i in range(5)); plie = lambda a, y: .0050*math.cos(rad(a*12 + y*70))*float(np.interp(y, (.86, 1.0, 1.2), (1, .8, .15)))
    P = np.array([R2.anillo_t(E, y, N, lambda a, y=y: .040 + plie(a, y)) for y in ys]); ce = V(0, 1.1, 0); malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.42 + .40*n[1] + .22*n[2] + .10*math.cos(v*2*math.pi*12 + u*6))), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.035); C.de_piel(m, 'TunicaS')
    for j, y in enumerate((.990, 1.060, 1.130, 1.200, 1.270)):                                                            # el brocado: florcitas de oro al tresbolillo
        for i in range(13): gr = 360*(i + .5*(j % 2))/13; p = R2.anillo_t(E, y, 1, lambda z: .042, gr, gr + 1)[0]; rombo(m, p, uni((p - V(0, p[1], 0)) + Y*.02), Y, .0125 if not ella else .0115)
    # la banda: baja del hombro izquierdo a la cadera derecha y vuelve por la espalda
    m.pieza('BandaS', (0, 0, 0), G.NOMBRE); L = [(1.415, 62, .090), (1.360, 44, .076), (1.265, 22, .070), (1.150, 0, .066), (1.045, -26, .064), (.975, -58, .064), (.955, -92, .064), (.985, -126, .064), (1.085, -158, .064), (1.215, -184, .068), (1.330, -212, .078), (1.405, -238, .092)]; q = linea([(y, g) for y, g, _ in L], n=5); ks = np.interp(np.linspace(0, len(L) - 1, len(q)), range(len(L)), [z[2] for z in L])
    pt = [R2.anillo_t(E, y, 1, lambda z, k=k: k, g, g + 1)[0] for (y, g), k in zip(q, ks)]; nn = [uni((p - V(0, p[1], 0)) + Y*(.20 if p[1] > 1.34 else .02)) for p in pt]; K = len(pt); w = .078 if not ella else .086; F_, co = [], 9
    for i, (p, n) in enumerate(zip(pt, nn)): d = uni(pt[min(K - 1, i + 1)] - pt[max(0, i - 1)]); s = uni(np.cross(n, d)); F_.append([p + s*w*z + n*(.012*math.cos(z*9.5) - .022*z*z) for z in np.linspace(-1, 1, co)])
    F_ = np.array(F_); Nn = np.array([[nn[i]]*co for i in range(K)]); pano(m, F_, Nn, .014, lambda c, n, u, v: mz(t_('T3'), t_('T0'), ac(.34 + .40*n[1] + .20*n[2] + .20*math.cos(v*19))), 'TelaS', borde=t_('G1'), jit=.03)
    for z in (0, co - 1): cordon(m, [F_[i, z] + nn[i]*.012 for i in range(K)], .0105)
    if not ella:
        for i in range(4, K - 2, 5): m.gema(pt[i] + nn[i]*.026, nn[i], .017, .008, t_('G1'), 'Metal', n=4, arriba=uni(pt[min(K - 1, i + 1)] - pt[i - 1]))
    EV.blanda(m, 'BandaS', lambda X_: C.cuatro(*C.pesos_cuerpo(X_)))
def collar(m, E):
    """El collar ancho de oro: tres vueltas con zafiros, puntas de llama alrededor y la joya del pecho. En ella, más fino y con la guirnalda de jazmines."""
    ella = S['ella']; en = S['en_hombros']; A = np.linspace(0, 360, 61)[:-1]; m.pieza('CollarS', (0, 0, 0), G.NOMBRE); G0, G1, G2, T1, T3, M1, M3 = (t_(q) for q in ('G0', 'G1', 'G2', 'T1', 'T3', 'M1', 'M3')); ce = E.mundo('Torso', V(0, 1.18, 0)); vm = .56 if not ella else .46
    pt = lambda a, v, k: en(a, v)[0] + en(a, v)[1]*k; ba = .030; Vs = np.linspace(.0, vm, 10); P = np.array([[pt(a, v, ba) for a in A] for v in Vs])
    def col(c, n, u, v): i = int(u*8.99); k = ac(.40 + .45*n[1] + .22*n[2]); return mz(G2, G0, k) if i % 3 != 1 else mz(T3, T1, k) if i < 6 or ella else mz(M3, M1, k)
    malla(m, P, col, 'Metal', cv=True, ref=lambda q: q - ce, jit=.02); malla(m, np.array([[pt(a, vm, ba) for a in A], [pt(a, vm, .004) for a in A]]), lambda c, n, u, v: G2, 'Metal', cv=True, ref=lambda q: q - ce, jit=.02)
    for v, r in ((.0, .017), (vm*.34, .0085), (vm*.67, .0085), (vm, .014)): h = [pt(a, v, ba + .003) for a in A]; cordon(m, h + h[:1], r)
    nz = 14 if not ella else 12
    for i in range(nz): a = 360*(i + .5)/nz; p, n = en(a, vm*.50); zafiro(m, p + n*(ba + .004), n, .0165 if i % 2 else .012, uni(en(a, .1)[0] - p))
    np_ = 22 if not ella else 20                                                                                          # las llamas del borde
    for i in range(np_): a = 360*(i + .5)/np_; p, n = en(a, vm); q, _ = en(a, vm + .30); la = abs(math.sin(rad(a))); llama(m, p + n*(ba*.8), uni(q - p + n*.02), n, (.150 if i % 2 else .115)*(1 if not ella else .82), .038 if not ella else .031, .45*(1 if a < 180 else -1), dentro=(T3, T1) if i % 2 else (M3, M1), K=7)
    p = R2.anillo_t(E, 1.205, 1, lambda z: .088, 0, 1)[0]; n = uni(V(0, .05, 1)); emblema(m, p + Y*.030, n, Y, .092 if not ella else .076)
    for i in (-1, 0, 1): m.tubo([p + X*i*.052 - Y*(.035 + .018*(i == 0)) + n*.006, p + X*i*.056 - Y*(.075 + .03*(i == 0)) + n*.010], [.007, .007], G1, 'Metal', n=5); m.gema(p + X*i*.056 - Y*(.098 + .034*(i == 0)) + n*.012, Y, .014, .024, W1, 'Zafiro', n=6)
    EV.blanda(m, 'CollarS', EV.pesos_pelerina)
def hombros(m, E):
    """Las hombreras del templo: llamas de oro que se levantan y se rizan hacia afuera. Ella, un hombro así y en el otro un ramo."""
    ella = S['ella']; en = S['en_hombros']; T1, T3, M1, M3, G0, G2 = (t_(q) for q in ('T1', 'T3', 'M1', 'M3', 'G0', 'G2'))
    for l, a0, sg in (('D', 90, 1), ('I', 270, -1)):
        n_ = 'LlamaH' + l; m.pieza(n_, (0, 0, 0), 'Hombrera' + l); p, n = en(a0, .60); k = 1.0 if not ella else .80
        m.loft([ovalo(p + n*h + X*sg*.010, Z, uni(np.cross(n, Z)), .118*q*k, .092*q*k, n=14, p=2.2, fase=.5) for h, q in ((.012, 1.05), (.040, 1.08), (.060, .90), (.070, .55))], met, 'Metal', (False, True), jit=.02); zafiro(m, p + n*.070 + X*sg*.010, n, .034*k, uni(V(0, .3, 1)))
        if not ella or sg < 0:
            for z, L, w, ri in ((-.112, .230, .064, -1.0), (-.058, .320, .076, -.9), (0, .400, .088, .0), (.058, .320, .076, .9), (.112, .230, .064, 1.0)): d = uni(V(sg*(.74 - abs(z)*1.2), .90 + .3*abs(z), z*3.2)); llama(m, p + X*sg*.030 + Z*z*k + Y*(.020 - abs(z)*.35), d, uni(V(sg*.35, .9, 0) - d*.3), L*k, w*k, ri if ri else .35, dentro=(T3, T1) if abs(z) != .058 else (M3, M1), K=9)
        else:
            az = random.Random(5); jazmin(m, p + n*.075 + X*.01, uni(n + Z*.2), .082, (M3, M1))
            for i in range(9): t = 2*math.pi*i/9; o = Z*math.cos(t) + uni(np.cross(n, Z))*math.sin(t); jazmin(m, p + o*.090 + n*(.040 + .010*(i % 2)), uni(n*.7 + o), .046)
            for i in range(3): m.tubo([p + Z*(i - 1)*.05 + X*.05, p + Z*(i - 1)*.062 + X*.085 - Y*.08, p + Z*(i - 1)*.07 + X*.085 - Y*.16], [.009, .012, .004], (rgb('#dfe9d0'), rgb('#ffffff')), 'Flor', n=5) if False else [jazmin(m, p + Z*(i - 1)*.055 + X*(.070 + .008*j) - Y*(.050 + .040*j), uni(X + Z*(i - 1)*.4), .026) for j in range(3)]
        EV.cuelga_de(m, n_, 'Hombrera' + l)
def brazos(m, E):
    """En la derecha, manga corta con vuelta; en la izquierda, el brazo libre. En los dos, el cordón de los boxeadores con sus puntas."""
    ella = S['ella']; F = S['F2']; N = 22; M0, M1, M2, M3, M4 = (t_(f'M{i}') for i in range(5))
    for l, sg in (('D', 1), ('I', -1)):
        H, Co = (E.pos[q + l] for q in ('Brazo', 'Antebrazo')); g = 'brazo' + l; d = uni(Co - H); re = lambda q: q - (H + d*((q - H) @ d))
        def an(t, k, pl=0.0): P, n = B.en_hueso(F, H, Co, np.full(N, t), 360*np.arange(N)/N, g); return P + n*(k + pl*np.cos(np.arange(N)*2*math.pi*5/N))[:, None]
        if sg < 0 or ella:
            t1 = .50 if not ella else .34; m.pieza('MangaS' + l, (0, 0, 0), G.NOMBRE); ts = ((-.16, .034), (.02, .044), (t1*.5, .054), (t1, .068)); P = np.array([an(t, k, .007*i/3) for i, (t, k) in enumerate(ts)]); malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.40 + .42*n[1] + .2*n[2] + .10*math.cos(v*2*math.pi*5))), 'TelaP', cv=True, ref=re, jit=.04)
            a, b = (t_('T3'), t_('T0')); q = [an(t1 - .10, .070, .007), an(t1 - .095, .084, .007), an(t1 + .03, .088, .007), an(t1 + .035, .012)]; malla(m, np.array(q), lambda c, n, u, v: mz(a, b, ac(.42 + .42*n[1] + .2*n[2])) if u < .7 else mz(M4, M3, .3), 'TelaS', cv=True, ref=re, jit=.03); h = an(t1 - .10, .080, .007); cordon(m, list(h) + [h[0]], .0085); h = an(t1 + .03, .089, .007); cordon(m, list(h) + [h[0]], .0085); C.de_piel(m, 'MangaS' + l)
        t0 = .72 if not ella else .60; m.pieza('Cordon' + l, (0, 0, 0), G.NOMBRE)
        for i, (t, c) in enumerate(((t0 - .055, 'M'), (t0, 'G'), (t0 + .055, 'T'))): h = an(t, .040); cordel(m, list(h), .0185, [t_(c + '1'), t_(c + '3')], 'TelaS' if c != 'G' else 'Metal', n=6, paso=1.6, cierra=True)
        p, n = B.en_hueso(F, H, Co, t0, 74, g); p, n = p[0] + n[0]*.056, n[0]; m.gema(p, n, .026, .018, t_('G1'), 'Metal', n=6)
        for e in (1, -1): cordel(m, [p + Z*e*.012*j - Y*.040*j + n*(.014*math.sin(j*.8)) for j in range(6)], .0115, [t_('M1'), t_('T1')], 'TelaS', n=5); m.gema(p + Z*e*.062 - Y*.215, Y, .014, .022, t_('G1'), 'Metal', n=6)
        C.de_piel(m, 'Cordon' + l)
def templo(m, c, n, u, k):
    """El Templo de Oro con el sol saliendo detrás: tres techos en punta, la torre al medio y las columnas."""
    s = np.cross(u, n); q = lambda L, h=0.0: [c + (s*x + u*y)*k + n*h for x, y in L]; G0, G1, G2, M0, M1, M3, T3 = (t_(z) for z in ('G0', 'G1', 'G2', 'M0', 'M1', 'M3', 'T3')); go = plano(G2, G0); osc = plano(rgb('#7a3a12'), rgb('#c06a1c')); dc = [(.60*math.cos(t), .22 + .60*math.sin(t)) for t in np.linspace(-.35, math.pi + .35, 20)]
    ficha(m, q(dc), n, .005, plano(M1, M0), 'TelaP')                                                                     # el sol
    for i in range(13): t = mz(-.18, math.pi + .18, i/12); o = np.array((math.cos(t), math.sin(t))); p = np.array((-o[1], o[0])); L = .30 if i % 2 == 0 else .19; f = lambda a, b: tuple(np.array((0, .22)) + o*a + p*b); ficha(m, q([f(.68, .040), f(.68 + L, .004), f(.68 + L, -.004), f(.68, -.040)]), n, .006, go)
    ficha(m, q([(-.86, -.62), (.86, -.62), (.80, -.52), (-.80, -.52)]), n, .010, go); ficha(m, q([(-.72, -.52), (.72, -.52), (.68, -.44), (-.68, -.44)]), n, .010, go)
    ficha(m, q([(-.60, -.44), (.60, -.44), (.60, -.12), (-.60, -.12)]), n, .006, osc)
    for x in (-.52, -.28, .28, .52): ficha(m, q([(x - .045, -.44), (x + .045, -.44), (x + .045, -.12), (x - .045, -.12)]), n, .014, go)
    ficha(m, q([(-.13, -.44), (.13, -.44), (.13, -.24), (0, -.10), (-.13, -.24)]), n, .010, plano(T3, T3), 'TelaS')
    for y, w, h, z in ((-.12, .80, .26, .012), (.07, .56, .26, .018), (.25, .36, .24, .024)):
        ficha(m, q([(-w*.74, y), (w*.74, y), (w*.24, y + h*.72), (-w*.24, y + h*.72)], z - .010), n, .012, plano(M3, M1), 'TelaP')
        for e in (1, -1): m.tubo([c + (s*x*e + u*yy)*k + n*(z + .004) for x, yy in ((w*.24, y + h*.74), (w*.50, y + h*.26), (w*.80, y + .010), (w*1.02, y + .045), (w*1.10, y + .150))], [.011, .013, .013, .011, .003], met, 'Metal', n=5, jit=.02)
        m.tubo([c + (s*x + u*(y + .002))*k + n*(z + .004) for x in (-w*.76, w*.76)], [.010, .010], met, 'Metal', n=5)
    for y, w, h in ((.47, .115, .085), (.57, .085, .070), (.65, .060, .060)): ficha(m, q([(-w, y), (w, y), (w*.70, y + h), (-w*.70, y + h)], .010), n, .012, go)
    ficha(m, q([(-.034, .71), (.034, .71), (.004, 1.06), (-.004, 1.06)], .010), n, .010, go); m.gema(c + u*k*.60 + n*.030, n, .018, .014, W1, 'Zafiro', n=6, arriba=u)
def espalda(m, E):
    """Lo que más se le mira. Él: capa azul zafiro que termina en tres llamas, con el templo y el sol. Ella: una cola entera de pavo real."""
    ella = S['ella']; T0, T1, T2, T3, M0, M1, M2, M3, M4, G0, G1, G2 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M0', 'M1', 'M2', 'M3', 'M4', 'G0', 'G1', 'G2'))
    if not ella:
        bo = lambda x: .80 + .185*max(math.cos((x - .5)*math.pi*2.0)**2*(1 if abs(x - .5) < .25 else 0), .80*math.exp(-((abs(x - .5) - .385)/.075)**2)); Q_ = Q.tela_manto(28, 45, bo); f, N = R.superficie_de(Q_, V(0, 1, .1)); m.pieza('CapaS', (0, 0, 0), G.NOMBRE); pli = lambda v: math.cos(v*math.pi*12)
        pano(m, Q_, N, .016, lambda c, n, u, v: mz(M3, M1, ac(.38 + .36*n[1] + .26*abs(n[0]) + .16*pli(v))) if u > .885 else mz(T3, T1, ac(.34 + .36*n[1] + .28*abs(n[0]) + .20*pli(v))), 'TelaS', dorso=tm(M4, M2, .35), borde=G1, jit=.035); ln = lambda L, r=.0060: m.tubo([f(v, u, .003)[0] for v, u in L], [r]*len(L), met, 'Metal', n=5, jit=.02)
        ln([(v, .885) for v in np.linspace(.01, .99, 44)], .0090); ln([(v, .994) for v in np.linspace(0, 1, 52)], .0130); [ln([(v, u) for u in np.linspace(.01, .99, 24)], .0125) for v in (.004, .996)]
        Q.estampa(m, f, (.5, .530), lambda c, n, u: templo(m, c, n, u, .262), .22)
        for i in range(17):                                                                                             # la cenefa de llamitas
            v = .045 + .91*i/16; p, n = f(v, .868, .006); q, _ = f(v, .76, .006)
            if not .24 < v < .76 or True: llama(m, p, uni(q - p), n, .075, .021, .4*(1 if i % 2 else -1), K=5, g=.22)
        for v, u, r in ((.13, .30, .020), (.87, .30, .020), (.17, .55, .015), (.83, .55, .015), (.24, .16, .014), (.76, .16, .014)): p, n = f(v, u, .006); R2.estrella(m, p, n, uni(f(v, u - .05)[0] - p), r*1.7, 'Metal', G0)
        Q.de_manto(m, 'CapaS')
    else:
        bo = lambda x: .90 - .20*abs(2*x - 1)**2.2; Q_ = Q.tela_manto(24, 33, bo); f, N = R.superficie_de(Q_, V(0, 1, .1)); m.pieza('CapaS', (0, 0, 0), G.NOMBRE); pli = lambda v: math.cos(v*math.pi*12)
        pano(m, Q_, N, .014, lambda c, n, u, v: mz(M3, M1, ac(.38 + .36*n[1] + .26*abs(n[0]) + .16*pli(v))), 'TelaP', dorso=tm(M4, M2, .35), borde=G1, jit=.035); Q.de_manto(m, 'CapaS'); m.pieza('PavoS', (0, 0, 0), G.NOMBRE); az = random.Random(3)
        for j, (u, n_, L, w) in enumerate(((.80, 9, .330, .072), (.655, 8, .310, .069), (.510, 9, .285, .065), (.370, 8, .250, .060), (.235, 7, .210, .054), (.115, 6, .165, .046))):      # de abajo hacia arriba, montadas como tejas
            for i in range(n_):
                v = (.5 + (i - (n_ - 1)/2)/n_*.985); uu = u*(1 - .13*abs(2*v - 1)**2.2); p, n = f(v, uu, .004 + .006*j); q, _ = f(min(.99, max(.01, v + (v - .5)*.10)), min(.99, uu + .14)); d = uni(q - p); pluma_pavo(m, p + n*(.004 + .003*(i % 2)), uni(d + n*.05), n, L*az.uniform(.96, 1.04), w, alza=.010)
        Q.de_manto(m, 'PavoS')
def cintas(m, E):
    """Las dos puntas del nudo de la banda, en la nuca."""
    ella = S['ella']; c = (t_('M3'), t_('M0')) if not ella else (t_('T3'), t_('T0')); en = S['en_hombros']
    for i, l in enumerate('DI'): P, w = Q.cadena_de(m, f'Cola{l}B_'); L = Q.suaviza([p + X*(1 if l == 'D' else -1)*(.125 if not ella else .060)*min(1, i_/3) for i_, p in enumerate(P)], 3); L = L[:int(len(L)*(.56 if not ella else .80))]; q, pe = Q.por_linea(Q.suaviza(P, 3), w); Q.cinta(m, f'CintaS{l}', L, pe, .034, c, mat='TelaS')
    p, n = en(182, .06); m.pieza('NudoS', (0, 0, 0), G.NOMBRE); p = p + n*.064 + Y*.030; emblema(m, p + n*.012, n, Y, .066); EV.blanda(m, 'NudoS', lambda P: C.cuatro(*R.pesos_caida(P)))
def guirnalda(m, E):
    """Ella: la guirnalda de jazmines y rosas que se regala en el templo."""
    en = S['en_hombros']; pe = lambda y, g, k: R2.anillo_t(E, y, 1, lambda z: k, g, g + 1)[0]; H = [en(180, .14)[0] + V(0, .048, -.030), en(135, .24)[0] + V(0, .046, 0), en(95, .34)[0] + V(0, .050, 0), en(62, .46)[0] + V(0, .044, 0), pe(1.330, 36, .100), pe(1.215, 27, .092), pe(1.110, 18, .094), pe(1.030, 8, .098), pe(1.010, 0, .100)]; H = H + [p*V(-1, 1, 1) for p in H[-2:0:-1]]; n = len(H); P = []
    for i in range(n): p0, p1, p2, p3 = (H[(i + d) % n] for d in (-1, 0, 1, 2)); P += [.5*((2*p1) + (p2 - p0)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (3*p1 - p0 - 3*p2 + p3)*t**3) for t in np.arange(10)/10]
    P = np.array(P + P[:1]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m.pieza('Guirnalda', (0, 0, 0), G.NOMBRE); ce = []; r = .031; N_ = int(L[-1]/(r*1.62)); N_ -= N_ % 2; mi = L[np.argmin(np.where(P[:, 2] > 0, P[:, 1], 9))]; bl, b2, M1, M3 = rgb('#ffffff'), rgb('#dcd3da'), t_('M1'), t_('M3')
    for i in range(N_):
        s = (mi + i*L[-1]/N_) % L[-1]; p = np.array([np.interp(s, L, P[:, q]) for q in range(3)]); d = uni(np.array([np.interp((s + .01) % L[-1], L, P[:, q]) for q in range(3)]) - p); ce.append(p); k = i % 9; o = uni(V(p[0], .15, p[2])); bola(m, p, r*(1.0 if k else 1.25), plano(b2, bl) if k not in (0,) else plano(M3, M1), 'Flor', n=7, eje=d)
        if k == 0 and p[2] > -.05: jazmin(m, p + o*r*.9, o, .052)
    q = ce[0] - Y*.020 + Z*.010; jazmin(m, q + Z*.030, uni(V(0, .1, 1)), .070, (M3, M1)); ce.append(q)
    for i in range(5):
        for j in range(4): c = q + V((i - 2)*.022*(1 + .25*j), -.045 - .040*j, .010 - .004*abs(i - 2)); bola(m, c, .017, plano(b2, bl) if j < 3 else plano(t_('G2'), t_('G1')), 'Flor', n=6); ce.append(c)
    EV.blanda(m, 'Guirnalda', Q.rigidas(ce, lambda Q_: C.cuatro(*R.pesos_caida(Q_))))
def armadura(m, E): torso(m, E); brazos(m, E); collar(m, E); hombros(m, E); espalda(m, E); cintas(m, E); guirnalda(m, E) if S['ella'] else None

# ------------------------------------------------------------------------------ PANTALONES
def faldas(m, E):
    """Los paños del bailarín del templo: el del medio, dos en punta de llama a los lados y el vuelo de la túnica atrás."""
    ella = S['ella']; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I2, G0, G1, G2 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I2', 'G0', 'G1', 'G2')); n0 = set(m.piezas)
    def tela(n, c): [q.__setitem__(3, c) for q in m.piezas[n]['caras'] if q[3] == 'Tela']
    for i, (a, b) in enumerate(((60, 164), (196, 300))):
        L = .350 if not ella else .420; fo = lambda v, i=i: (.86 + .26*(v if i == 0 else 1 - v)); f, _ = R.falda(m, E, f'VueloS{i}', a, b, L, 11, 21, 1.24, lambda c, n, u, v: mz(M3, M1, ac(.38 + .36*n[1] + .22*abs(n[0]) + .16*math.cos(v*2*math.pi*6))) if u < .84 else mz(T3, T1, ac(.44 + .4*n[1])), lambda c, n, u, v: M4, G1, V(0, 0, 0), k=.078, sale=.44, gordo=.092, ondas=6, hondo=.016, forma=fo, grosor=.015); tela(f'VueloS{i}', 'TelaP')
        for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 12)], .0095)
        R.ribete_en(m, f, [(v, .84) for v in np.linspace(.01, .99, 24)], .0065); R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 24)], .0110)
    for i, (a, b) in enumerate(((17, 58), (302, 343))):                                                                  # las puntas de llama
        L = .430 if not ella else .400; f, _ = R.falda(m, E, f'PuntaS{i}', a, b, L, 13, 11, 1.10, lambda c, n, u, v: mz(T3, T1, ac(.38 + .40*n[1] + .24*n[2])), lambda c, n, u, v: T3, G1, V(0, 0, 0), k=.090, sale=.44, gordo=.100, forma=lambda v: 1.0 - .52*abs(2*v - 1)**1.15, grosor=.016); tela(f'PuntaS{i}', 'TelaS')
        for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 13)], .0105)
        R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 15)], .0125); R.ribete_en(m, f, [(v, .80) for v in np.linspace(.06, .94, 11)], .0060)
        for u, k in ((.24, .050), (.50, .064)): c, n = f(.5, u, .010); emblema(m, c, n, uni(f(.5, u - .1)[0] - f(.5, u + .1)[0]), k)
        c, n = f(.5, 1, .004); m.gema(c - Y*.026, Y, .015, .028, G1, 'Metal', n=6)
    f, _ = R.falda(m, E, 'PanoS', -14, 14, .560 if not ella else .600, 15, 9, 1.18, lambda c, n, u, v: mz(I2, I0, ac(.40 + .4*n[1] + .2*n[2])) if not ella else mz(I2, I0, ac(.36 + .4*n[1] + .2*n[2] + .22*math.cos(v*2*math.pi*4))), lambda c, n, u, v: I2, G1, V(0, 0, 0), k=.112, sale=.44, gordo=.106, forma=(lambda v: 1.0 - .26*abs(2*v - 1)), grosor=.016); tela('PanoS', 'Crema')
    for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 15)], .0120)
    R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 9)], .0135)
    for u in (.60, .88): R.ribete_en(m, f, [(v, u) for v in np.linspace(.03, .97, 7)], .0070)
    c, n = f(.5, .40, .008); up = uni(f(.5, .26)[0] - f(.5, .54)[0]); (elefantito(m, c, n, up, .092) if not ella else pluma_pavo(m, c - up*.075, up, n, .165, .056)); c, n = f(.5, .735, .010); emblema(m, c, n, up, .060)
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
def elefantito(m, c, n, u, k):
    """El elefante del templo, plano y de oro."""
    s = np.cross(u, n); q = lambda L, h=0.0: [c + (s*x + u*y)*k + n*h for x, y in L]; go = plano(t_('G2'), t_('G0')); az = plano(t_('T3'), t_('T1'))
    ficha(m, q([(.46*math.cos(t), .20 + .42*math.sin(t)) for t in np.arange(14)*2*math.pi/14]), n, .010, go)
    for e in (1, -1): ficha(m, q([(e*x, y) for x, y in ((.34, .52), (.86, .60), (1.02, .22), (.80, -.22), (.42, -.10))][::e]), n, .007, az, 'TelaS'); m.tubo([c + (s*x*e + u*y)*k + n*.012 for x, y in ((.24, -.10), (.36, -.42), (.60, -.56))], [.0085, .0070, .002], rgb('#fffdf2'), 'Crema', n=5); m.gema(c + (s*e*.20 + u*.24)*k + n*.016, n, .0085, .006, W1, 'Zafiro', n=5)
    m.tubo([c + (s*x + u*y)*k + n*.012 for x, y in ((0, .02), (0, -.40), (.05, -.80), (.22, -.98), (.36, -.86))], [.018, .015, .012, .010, .006], met, 'Metal', n=6); emblema(m, c + u*k*.52 + n*.010, n, u, k*.34)
def colgantes(m, E):
    """Él: la campana de bronce del templo y la cajita del amuleto. Ella: la campanita y un abanico cerrado."""
    ella = S['ella']; pv = lambda n: m.piezas[n]['pivote'].copy(); p, n = R2.cintura(E, 62, .880, .118); s = uni(np.cross(Y, n)); m.pieza('CampanaS', pv('Bolsa'), 'Bolsa'); c = p - Y*.105 + n*.034; k = 1.0 if not ella else .76; br = plano(rgb('#6e4316'), rgb('#ffcf6a'))
    m.loft([ovalo(c + Y*h*k, s, n, r*k, r*k, n=14, p=2, fase=.5) for h, r in ((-.092, .074), (-.084, .082), (-.066, .072), (-.020, .060), (.024, .054), (.052, .038), (.062, .012))], br, 'Metal', jit=.02); [cordon(m, [c + Y*y*k + (s*math.cos(t) + n*math.sin(t))*r*k for t in np.linspace(0, 2*math.pi, 17)], .006) for y, r in ((-.066, .075), (.020, .057))]; bola(m, c - Y*.104*k, .020*k, t_('G2'), 'Metal', n=8); aro(m, c + Y*.080*k, n, .020, .0075, t_('G1'), n=12); m.tubo([p + Y*.030, c + Y*.092*k], [.010, .009], t_('M2'), 'TelaP', n=5)
    m.loft([ovalo(c - Y*(.120 + h)*k, s, n, w*k, .004, n=8, p=2.4, fase=.5) for h, w in ((0, .010), (.03, .034), (.075, .040), (.100, .006))], plano(t_('M3'), t_('M0')), 'TelaP', jit=.02); EV.cuelga_de(m, 'CampanaS', 'Bolsa')      # la hoja que la hace sonar con el viento
    p, n = R2.cintura(E, 328, .880, .118); s = uni(np.cross(Y, n)); m.pieza('AmuletoS', pv('Frasco'), 'Frasco'); c = p - Y*.078 + n*.030; cj = lambda w, h, z: np.array([c + s*x*w + Y*y*h + n*z for x, y in ((-1, -.9), (1, -.9), (1.08, .1), (0, 1.25), (-1.08, .1))])
    m.loft([cj(.046, .056, -.016), cj(.050, .060, -.010), cj(.050, .060, .010), cj(.040, .048, .018)], met, 'Metal', jit=.02); zafiro(m, c + n*.016, n, .018); m.tubo([p + Y*.025, c + Y*.070], [.008, .008], t_('T1'), 'TelaS', n=5); EV.cuelga_de(m, 'AmuletoS', 'Frasco')
def anillos(m, E):
    """Los anillos de la cola: dice el cuento que un siamés cuidaba ahí los de una princesa, y que la punta se le quedó torcida para no perderlos."""
    f = C.curva_cola(); ella = S['ella']; k = 1.0 if not ella else .90
    for j, (u, r, w, co) in enumerate(((.50, .150, .034, 'G'), (.585, .152, .022, 'T'), (.655, .154, .034, 'G'), (.79, .152, .026, 'G'))):
        i = min(C.N_COLA - 1, int(u*C.N_COLA)); x = f(u); d = uni(f(u + .01) - f(u - .01)); a, b = marco(d)[:2]; m.pieza(f'AnilloS{j}', C.JUNTAS[i].copy(), f'Cola{i}'); r *= k; o = lambda h, q: np.array([x + d*h + (a*math.cos(t) + b*math.sin(t))*q for t in (2*math.pi*(z + .5)/20 for z in range(20))])
        L = [(-w, r - .016), (-w, r + .004), (-w*.55, r + .016), (w*.55, r + .016), (w, r + .004), (w, r - .016)]; m.loft([o(h, q) for h, q in L], met if co == 'G' else plano(t_('T3'), t_('T0')), 'Metal', (False, False), jit=.02); m.loft([o(h, q - .003) for h, q in L[::-1][:1] + L[:1]], t_('G3'), 'Metal', (False, False), jit=.02, hueco=True)
        if co == 'G': [zafiro(m, x + (a*math.cos(t) + b*math.sin(t))*(r + .014), a*math.cos(t) + b*math.sin(t), .0165, d) for t in (2*math.pi*(z + .25)/6 for z in range(6))]
def rombo(m, p, n, u, k, mat='Metal', cols=None, h=.007):
    """Un rombito bordado, apenas levantado de la tela."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); q = lambda e, z: np.array([p + u*k*1.45*e + n*z, p - s*k*e + n*z, p - u*k*1.45*e + n*z, p + s*k*e + n*z]); a, b = cols or (t_('G2'), t_('G0')); m.loft([q(1, -.004), q(1, h*.5), q(.45, h)], plano(a, b), mat, (False, True), jit=.02, jit_p=0)
def bordados(m, E):
    """El brocado de los bombachos: rombos de oro al tresbolillo, un galón con zafiros por el costado y, en el puño, pétalos de loto."""
    F = S['F2']; ella = S['ella']; e = 0.0 if not ella else -.008; T0, T1, T3, G0, G1, G2 = (t_(q) for q in ('T0', 'T1', 'T3', 'G0', 'G1', 'G2'))
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.en('Bombacho' + l); L1, L2 = np.linalg.norm(R_ - I_), np.linalg.norm(K_ - R_)
        def en(w, gr, al=0.0):                                                                                           # w: 0 en la ingle, 1 en la rodilla, hasta 1,41 en el puño
            k, pl = np.interp(w, (-.04, .14, .34, .56, .78, .96, 1.12, 1.26, 1.36, 1.41), (.030, .032, .036, .048, .076, .094, .098, .094, .070, .034)), np.interp(w, (-.04, .34, .56, .78, 1.12, 1.36, 1.41), (0, .003, .005, .009, .010, .006, .002)); a, b, t = (I_, R_, w) if w < 1 else (R_, K_, w - 1); p, n = B.en_hueso(F, a, b, t, gr, g); return p[0] + n[0]*(k + e + pl*math.cos(rad(gr)*6) + al)
        nor = lambda w, gr: (lambda q: q if q @ (en(w, gr) - mz(I_, R_, min(1, w))) > 0 else -q)(uni(np.cross(en(min(1.40, w + .03), gr) - en(w - .03, gr), en(w, gr + 5) - en(w, gr - 5))))
        fu = max(range(0, 360, 10), key=lambda gr: en(.9, gr)[0]*sg)                                                      # el lado de afuera
        ws = np.linspace(.42, 1.33, 15); Pq = np.array([[en(w, fu + x, .006 + .004*(abs(x) < 9)) for x in (-15, -8, 0, 8, 15)] for w in ws]); Nq = np.array([[nor(w, fu + x) for x in (-15, -8, 0, 8, 15)] for w in ws]); pano(m, Pq, Nq, .008, lambda c, n, u, v: mz(*((t_('M3'), t_('M1')) if abs(v - .5) < .30 else (G2, G0)), ac(.40 + .42*n[1] + .25*n[2])), 'TelaP', borde=G1, jit=.02)
        for z in (0, 4): cordon(m, [Pq[i, z] for i in range(15)], .0085)
        for i in range(2, 14, 3): zafiro(m, Pq[i, 2] + Nq[i, 2]*.004, Nq[i, 2], .0165, uni(Pq[i - 1, 2] - Pq[i, 2])); i + 1 < 14 and rombo(m, (Pq[i + 1, 2] + Pq[min(14, i + 2), 2])/2 + Nq[i + 1, 2]*.004, Nq[i + 1, 2], uni(Pq[i - 1, 2] - Pq[i, 2]), .013)
        for j, w in enumerate((.60, .74, .88, 1.02, 1.16)):
            for i in range(9):
                gr = fu + 360*(i + .5*(j % 2) + .5)/9; d = abs((gr - fu + 180) % 360 - 180)
                if d > 24: rombo(m, en(w, gr, .001), nor(w, gr), uni(en(w - .05, gr) - en(w, gr)), .0165 if (i + j) % 3 else .0205, cols=None if (i + j) % 3 else (T1, T0), mat='Metal' if (i + j) % 3 else 'TelaS')
        for i in range(12):                                                                                               # el puño: un aro de pétalos que miran para arriba
            gr = fu + 30*i + 15; llama(m, en(1.355, gr, .006), uni(en(1.20, gr) - en(1.355, gr)), nor(1.30, gr), .100, .026, 0, K=6)
        [cordon(m, [en(w, gr, .008) for gr in range(0, 361, 15)], r) for w, r in ((1.365, .0125), (1.330, .0070))]
def galones(m, E):
    """La faja café de siempre, con vueltas de trencilla de oro y azul entre medio y rombos bordados."""
    m.en('Faja'); K = 48; ci = lambda gr, y, k: R2.cintura(E, gr, y, k)
    for y in (.885, .920, .955): cordel(m, [ci(360*j/K, y, .106)[0] - (V(0, 0, .012) if 90 < 360*j/K < 270 else 0) for j in range(K)], .0105, [t_('G1'), t_('T1'), t_('G1'), t_('M1')], 'TelaS', n=5, paso=1.7, cierra=True)
    for i in range(12):
        gr = 30*i + 15
        if 40 < gr < 320: p, n = ci(gr, .938, .112); rombo(m, p, n, Y, .015)
    p, n = ci(306, .915, .120)                                                                                             # las puntas pasan por encima del bombacho, no por adentro
    for q in m.piezas['PuntasF']['caras']: q[0] = q[0] + n*(np.clip(p[1] - q[0][:, 1:2], 0, .5)*.24)
def pantalones(m, E):
    with emblemas(): Q.bombachos(m, E); bordados(m, E); faldas(m, E); Q.faja(m, E); galones(m, E); colgantes(m, E); anillos(m, E)

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """A pata pelada, como se pelea en el templo: cuerda en el empeine, tobillera de tela crema y ajorcas de oro con cascabeles."""
    ella = S['ella']; F = S['F2']; N = 20; I0, I2 = t_('I0'), t_('I2'); k = 1.0 if not ella else .90
    for l, sg in (('D', 1), ('I', -1)):
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; g = 'pierna' + l; an = lambda t, q: (lambda z: z[0] + z[1]*q)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); m.pieza('TobilleraS' + l, (0, 0, 0), G.NOMBRE); d = uni(b - a); co = np.cos(np.arange(N)*2*math.pi/N)[:, None]
        for i in range(5): t = .50 + .078*i; z = .016*(1 if i % 2 else -1); q0, q1, ad = an(t - .052, .024) + d*z*co, an(t + .058, .030) + d*z*co, an(t, .004); malla(m, np.array([mz(ad, q0, .6), q0, mz(q0, q1, .85), mz(ad, q1, .7)]), tm(I2, I0, .46), 'Crema', cv=True, ref=lambda q, t=t: q - (a + (b - a)*t), jit=.05)
        h = an(.44, .036); cordel(m, list(h), .0170, [t_('M1'), t_('T1')], 'TelaS', n=6, paso=1.6, cierra=True); C.de_piel(m, 'TobilleraS' + l)
        K = S['TOBILLO']*V(sg, 1, 1); x = K[0]; m.pieza('AjorcaS' + l, K.copy(), 'Pie' + l); o = lambda y, r: np.array([V(x + math.cos(t)*r*k, y, K[2] - .004 + math.sin(t)*r*1.02*k) for t in (2*math.pi*(z + .5)/18 for z in range(18))])
        for y, r in ((.150, .112), (.118, .122)): m.loft([o(y - .013, r - .020), o(y - .011, r), o(y + .011, r), o(y + .013, r - .020)], met, 'Metal', (False, False), jit=.02)
        for i in range(9): t = 2*math.pi*(i + .5)/9; bola(m, V(x + math.cos(t)*.128*k, .098, K[2] - .004 + math.sin(t)*.130*k), .0175, t_('G1'), 'Metal', n=7)
        c = V(x, .158, K[2] + .110*k); llama(m, c, uni(V(0, 1, .10)), Z, .135*k, .040*k, 0, dentro=(t_('T3'), t_('T1'))); [llama(m, c + X*e*.028, uni(V(e*.62, 1, .05)), Z, .095*k, .027*k, .6*e, K=6) for e in (1, -1)]
        for i, z in enumerate((.018, .050, .082)):                                                                       # la cuerda del empeine
            aa = (.088, .097, .103)[i]*k*(1.02 if not ella else .98); P = [V(x + sg*.004 + math.cos(t)*aa, .060 + math.sin(t)*(.060, .053, .047)[i]*k, z + .012*math.cos(2*t)) for t in np.linspace(0, 2*math.pi, 21)[:-1]]; cordel(m, [V(p[0], max(.010, p[1]), p[2]) for p in P], .0130, [SOGA[0], SOGA[2]], 'Soga', n=5, paso=1.5, cierra=True)

# ------------------------------------------------------------------------------ CASCO
def casco(m, E):
    """Él: la tiara de los templos, con su torre entre las orejas, y el cordón sagrado de los boxeadores con dos borlas atrás. Ella: tiara baja, jazmines y tres plumas de pavo real que caen por la nuca."""
    T.T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; T0, T1, T3, M0, M1, M3, G0, G1, G2 = (t_(q) for q in ('T0', 'T1', 'T3', 'M0', 'M1', 'M3', 'G0', 'G1', 'G2')); m.pieza('TiaraS', HC.copy(), 'Cabeza')
    fr = linea([(-79, 58), (-66, 56), (-46, 62), (-24, 69), (0, 72), (24, 69), (46, 62), (66, 56), (79, 58)], n=4); P = [R.casco(l, a, .036) for l, a in fr]; nn = [uni(p - O) for p in P]; K = len(P); up = [uni(uni(R.casco(l, a + 6, .036) - p)) for (l, a), p in zip(fr, P)]
    wi = [.044*float(np.interp(abs(l), (0, 40, 79), (1.15, 1.0, .72))) for l, _ in fr]; se = [np.array([p - u*w, p - u*w + n*.020, p + n*.028, p + u*w + n*.020, p + u*w]) for p, n, u, w in zip(P, nn, up, wi)]; m.loft(se, met, 'Metal', jit=.02); [cordon(m, [p + e*u*w + n*.018 for p, n, u, w in zip(P, nn, up, wi)], .0085) for e in (1, -1)]
    for i in range(3, K - 3, 4):
        l = fr[i][0]; L = float(np.interp(abs(l), (0, 20, 50, 80), (.215, .160, .120, .080)))*(1 if not ella else .86)
        if abs(l) > 8: llama(m, P[i] + up[i]*.030 + nn[i]*.016, uni(up[i] + nn[i]*.10 + X*np.sign(l)*.10), nn[i], L, .034, .55*np.sign(l), dentro=(T3, T1), K=7)
        zafiro(m, P[i] + nn[i]*.026, nn[i], .0125, up[i])
    c = R.casco(0, 74, .062); n = uni(V(0, .30, 1)); u = uni(Y - n*Y.dot(n)); emblema(m, c + u*.018, n, u, .100 if not ella else .086); llama(m, c + u*.080 - n*.012, uni(u - n*.10), n, .205 if not ella else .150, .052, 0, dentro=(T3, T1))
    # el cordón: da la vuelta por detrás de las orejas
    at = linea([(-79, 58), (-86, 108), (-74, 154), (-48, 174), (-20, 181), (0, 182), (20, 181), (48, 174), (74, 154), (86, 108), (79, 58)], n=5); Pa = [R.casco(l, a, .052) for l, a in at]; cordel(m, Pa, .030, [M1, T1, M1, G1], 'TelaS', n=7, paso=1.5)
    for sg in (1, -1):                                                                                                   # las aletas de oro detrás de la oreja
        p = R.casco(sg*80, 70, .052); nl = uni(X*sg + Z*.25)
        for g, L, w in ((62, .190, .040), (28, .235, .046), (-10, .180, .038)): d = uni(V(sg*.42, math.sin(rad(g)), -math.cos(rad(g)))); llama(m, p + d*.020, d, nl, L*(1 if not ella else .84), w, .7*(-sg), dentro=(T3, T1) if g == 28 else None, K=8)
        zafiro(m, p + nl*.022, nl, .026)
    if not ella:
        e = uni(V(0, 1, -.16)); torre(m, HC + V(0, .232, -.055), e, .118, .500)
        for i, x in enumerate((1, -1)): pass
        P0, w = Q.cadena_de(m, 'Cresta0_'); b0 = R.casco(0, 182, .070); L = Q.suaviza([b0] + [q + V(0, -.02, -.02) for q in P0[1:]], 6)
        for sg in (1, -1):
            L2 = [q + X*sg*(.030 + .060*i/len(L)) for i, q in enumerate(L)]; _, pe = Q.por_linea(L2, w); nm = 'BorlaS' + ('D' if sg > 0 else 'I'); m.pieza(nm, (0, 0, 0), G.NOMBRE); cordel(m, L2, .0195, [M1, T1, M1, G1], 'TelaS', n=6, paso=1.5); q = L2[-1]; d = uni(L2[-1] - L2[-5]); m.loft([ovalo(q + d*h, *marco(d)[:2], r, r, n=10, p=2.1, fase=.5) for h, r in ((-.020, .026), (-.010, .042), (.020, .042), (.034, .030))], met, 'Metal', jit=.02)
            for i in range(9): t = 2*math.pi*i/9; a_, b_ = marco(d)[:2]; o = a_*math.cos(t) + b_*math.sin(t); m.tubo([q + d*.024 + o*.018, q + d*.090 + o*.036, q + d*.170 + o*.026], [.015, .015, .003], tn(T3, T0), 'TelaS', n=5, jit=.05)
            EV.blanda(m, nm, pe)
    else:
        torre(m, HC + V(0, .236, -.050), uni(V(0, 1, -.14)), .092, .300, gemas=False)
        for i in range(12): t = 2*math.pi*i/12; o = V(math.cos(t), 0, math.sin(t)); jazmin(m, HC + V(0, .256, -.055) + o*.120, uni(o + Y*.8), .046, None if i % 3 else (M3, M1))
        p = R.casco(74, 82, .075); jazmin(m, p, uni(X + Z*.5), .078, (M3, M1)); [jazmin(m, p + V(.004 + .004*j, -.075 - .046*j, .018), uni(X + Z*.5), .034) for j in range(5)]          # la rosa junto a la oreja, con su hilo de jazmines
        for i, (La, w_) in enumerate(((1.0, .100), (.9, .086), (.9, .086))):
            P0, w = Q.cadena_de(m, f'Cresta{i}_'); L = Q.suaviza(P0, 4); q, pe = Q.por_linea(L, w); nm = f'PlumaS{i}'; m.pieza(nm, (0, 0, 0), G.NOMBRE); nk = len(L) - 1; m.tubo(L, [.010*(1 - .5*j/nk) for j in range(nk + 1)], met, 'Metal', n=5)
            for j in range(4, nk - 3, 3):                                                                                # las barbas sueltas
                d = uni(L[j + 1] - L[j - 1]); no = uni(V(0, .25, -1) - d*np.dot(V(0, .25, -1), d)); s = np.cross(d, no)
                for e in (1, -1): m.mechon(L[j], uni(d + s*e*.8), .095, .016, .004, PAVO[2], PAVO[0], arriba=no, mat='Flor', perfil=((0, .5), (.4, 1), (1, 0)), jit=.03, jit_p=0)
            j = int(nk*.62); d = uni(L[-1] - L[j]); pluma_pavo(m, L[j] + V(0, 0, -.012), d, uni(V(0, .25, -1)), .250*La, w_, luz=True); EV.blanda(m, nm, pe)

# ------------------------------------------------------------------------------ ARMA: los puños
def punos(m, E):
    """Cuerda de cáñamo en mano y muñeca, y encima el acero. Él: un elefante con los colmillos hacia adelante. Ella: un abanico de plumas de acero con el filo adelante."""
    ella = S['ella']; F = S['F2']; N = 20
    for l, sg in (('D', 1), ('I', -1)):
        W, d, b, a = ejes(l); z = mide(m, l); Co = E.pos['Antebrazo' + l]; Wr = E.pos['Mano' + l]; g = 'brazo' + l; an = lambda t, k: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, Co, Wr, np.full(N, t), 360*np.arange(N)/N, g)); m.pieza('PunoS' + l, W.copy(), 'Mano' + l); am, bm = (z['a'][0] + z['a'][1])/2, z['b'][1]; ha = (z['a'][1] - z['a'][0])/2*1.12; ld = z['d'][1]; bc = (z['b'][0] + z['b'][1])/2; hb = (z['b'][1] - z['b'][0])/2*1.16; q = lambda x, y, h: W + a*(am + x*ha) + d*(y*ld) + b*(bm + h)
        S.setdefault('puno', {})[l] = W + d*(ld*1.35) + a*am + b*bc
        ov = lambda y, k, n_=18: [W + d*(y*ld + .012*math.cos(t)) + a*(am + ha*k*math.copysign(abs(math.cos(t))**.8, math.cos(t))) + b*(bc + hb*k*math.copysign(abs(math.sin(t))**.8, math.sin(t))) for t in (2*math.pi*(i + .5)/n_ for i in range(n_))]
        for i, y in enumerate((.14, .34, .54, .74, .94)): cordel(m, ov(y, 1.07 - .02*(i == 4)), .0215, [SOGA[0], SOGA[2]] if i != 2 else [t_('M1'), t_('M3')], 'Soga' if i != 2 else 'TelaS', n=6, paso=1.5, cierra=True)
        m.pieza('CuerdaS' + l, (0, 0, 0), G.NOMBRE)
        for i, t in enumerate(np.linspace(.63, .97, 6)): h = an(t, .046); cordel(m, list(h), .0270, [SOGA[0], SOGA[2]], 'Soga', n=6, paso=1.5, cierra=True)
        ref = lambda q_: q_ - (Co + (Wr - Co)*(((q_ - Co) @ (Wr - Co))/((Wr - Co) @ (Wr - Co)))); Pm = np.array([an(t, k) for t, k in ((.44, .030), (.445, .074), (.51, .082), (.58, .074), (.585, .030))]); malla(m, Pm, lambda c, n, u, v: mz(ACERO[3], ACERO[0], ac(.36 + .46*n[1] + .24*n[2])), 'Metal', cv=True, ref=ref, jit=.025)
        for t, k in ((.445, .075), (.58, .075)): h = an(t, k); cordon(m, list(h) + [h[0]], .0120)
        for gr in (0, 60, 120, 180, 240, 300): p, n = B.en_hueso(F, Co, Wr, .52, gr, g); m.gema(p[0] + n[0]*.082, n[0], .019, .013, t_('G1'), 'Metal', n=6)                # los remaches de siempre
        C.de_piel(m, 'CuerdaS' + l); az = plano(ACERO[3], ACERO[1])
        if not ella:
            f = lambda x, y, h: q(x*1.20, .50 + y*.76, .038 + h*1.30); m.loft([np.array([f(x*e, yy*e, h) for x, yy in ((math.cos(t)*(.74 + .10*math.sin(t)), math.sin(t)*.72) for t in np.arange(16)*2*math.pi/16)]) for e, h in ((1.0, -.040), (1.0, .000), (.90, .030), (.62, .052), (.20, .062))], acero, 'Metal', (False, True), jit=.02)      # la cabeza
            for e in (1, -1):
                oj = [(.52, .62), (1.02, .92), (1.52, .66), (1.62, .10), (1.34, -.46), (.92, -.62), (.58, -.30)]; Pq = np.array([f(e*x, y, .010 - .050*max(0, x - .8)**2) for x, y in oj]); no = uni(b + a*e*.25); Pq = Pq if m._normal(Pq) @ no > 0 else Pq[::-1]; m.loft([Pq - no*.010, Pq + no*.004, Pq*.80 + Pq.mean(0)*.20 + no*.012], az, 'Metal', (True, True), jit=.02); Pr = Pq*.62 + Pq.mean(0)*.38; m.loft([Pr + no*.009, Pr + no*.015], plano(t_('T3'), t_('T1')), 'TelaS', (False, True), jit=.02); cordon(m, list(Pq + no*.004) + [Pq[0] + no*.004], .0080)
                m.tubo([f(e*.40, -.02 + .10, .012), f(e*.60, .48 + .10, .040), f(e*.66, 1.02, .062), f(e*.52, 1.52, .092), f(e*.36, 1.86, .134)], [.031, .035, .030, .020, .002], met, 'Metal', n=8, jit=.02); m.tubo([f(e*.49, .24, .022), f(e*.56, .40, .032)], [.034, .034], acero, 'Metal', n=8)
                m.gema(f(e*.36, .16, .050), b, .0220, .013, W1, 'Zafiro', n=6, arriba=d); m.tubo([f(e*.20, .06, .056), f(e*.36, -.02, .056), f(e*.54, .08, .044)], [.0055, .0075, .003], met, 'Metal', n=5)
            tr = [f(0, .30, .050), f(0, .66, .056), f(0, .98, .058), f(0, 1.22, .078), f(0, 1.30, .118), f(0, 1.16, .140)]; m.tubo(tr, [.040, .036, .031, .026, .021, .014], acero, 'Metal', n=8, jit=.02)        # la trompa, enroscada hacia arriba
            for p, r in ((mz(tr[0], tr[1], .5), .041), (tr[1], .038), (mz(tr[1], tr[2], .6), .035)): aro(m, p, d, r, .0055, t_('G1'), n=12, n2=4)
            emblema(m, f(0, -.30, .056), uni(b + d*-.2), -d, .058)
        else:
            c = q(0, .10, .022)
            for i, gr in enumerate((-64, -32, 0, 32, 64)):
                r = rad(gr); dd = uni(d*math.cos(r) + a*math.sin(r) + b*(.20 - .06*abs(i - 2))); s = uni(np.cross(b, dd)); L = ld*(1.52 - .13*abs(i - 2)); w = .036; pf = lambda t: float(np.interp(t, (0, .2, .62, .84, 1), (.30, .62, 1.0, .72, .02))); se = [np.array([c + dd*L*t + s*w*pf(t), c + dd*L*t + b*.016*pf(t), c + dd*L*t - s*w*pf(t), c + dd*L*t - b*.008*pf(t)]) + b*(.010*(i % 2)) for t in np.linspace(0, 1, 9)]; m.loft(se, acero, 'Metal', jit=.02, jit_p=0)
                m.tubo([c + dd*L*t + b*(.018*pf(t) + .010*(i % 2)) for t in (.06, .3, .52)], [.006, .006, .004], met, 'Metal', n=5); e = c + dd*L*.66 + b*(.018 + .010*(i % 2)); a2, b2 = s, dd
                for k_, h, co, mt in ((1.0, .000, met, 'Metal'), (.74, .006, plano(PAVO[1], PAVO[0]), 'Flor')): m.loft([ovalo(e + b*(h - .006), a2, b2, .026*k_, .036*k_, n=9, p=2, fase=.5), ovalo(e + b*h, a2, b2, .026*k_, .036*k_, n=9, p=2, fase=.5), ovalo(e + b*(h + .004), a2, b2, .020*k_, .028*k_, n=9, p=2, fase=.5)], co, mt, (False, True), jit=.02)
                m.gema(e + b*.010, b, .0125, .010, W1, 'Zafiro', n=6, arriba=dd)
            jazmin(m, c + b*.020 + d*.010, b, .040, (t_('M3'), t_('M1')))

# ------------------------------------------------------------------------------ épico y legendario
def epico(m, E, viste):
    en = S['en_hombros']; ella = S['ella']; cr = lambda *a: EV.cristal(m, *a, mat='Zafiro')
    def hombros_():
        for l, sg, a0 in (('D', 1, 90), ('I', -1, 270)):
            m.en('LlamaH' + l)
            for i in range(4): z = (i - 1.5)*.070; p, n = en(a0 - sg*z*160, .74); cr(p + n*.050, uni(V(sg*.9, .55, z*4)), .165 - .03*abs(i - 1.5), .026)
    def corona():
        m.en('TiaraS')
        for l, a, k in ((-38, 74, .9), (-18, 80, 1.15), (18, 80, 1.15), (38, 74, .9)): p = R.casco(l, a, .044); cr(p, uni(uni(p - S['O_casco']) + Y*1.1), .150*k, .021*k)
    def filos():
        for l in 'DI':
            W, d, b, a = ejes(l); z = mide(m, l); m.en('CuerdaS' + l); F = S['F2']; Co = E.pos['Antebrazo' + l]; Wr = E.pos['Mano' + l]
            for gr in (50, 90, 130): p, n = B.en_hueso(F, Co, Wr, .50, gr, 'brazo' + l); cr(p[0] + n[0]*.074, uni(n[0] - uni(Wr - Co)*.7), .135, .021)
    viste(m, 'armadura_epico', hombros_); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', filos)
def ojo_luz(m, c, n, d, k):
    s = np.cross(d, n); ov = lambda a, b, z, y0=0: np.array([c + (s*a*math.cos(t) + d*(y0 + b*math.sin(t)))*k + n*z for t in np.arange(10)*2*math.pi/10])
    for sg in (1, -1):
        for a, b, z, mt in ((1.0, 1.35, .000, 'LuzV'), (.70, .95, .006, 'LuzO'), (.42, .58, .012, 'LuzA')): L = ov(a, b, z*sg); m.cara(L if m._normal(L) @ n*sg > 0 else L[::-1], n*sg, W1, mt)
def legendario(m, E, viste):
    """Él: el arco del templo, de llamas de luz, a su espalda. Ella: la cola de pavo real abierta, de luz. Los dos: llamas en los tobillos y en los puños."""
    ella = S['ella']; c = V(0, 1.300, -.520)
    def pinta_llama(p, d, L, w, ri, mt): llama(m, p, d, Z, L, w, ri, g=.16, mat=mt, K=8, cols=(W1, W1))
    def atras():
        m.pieza('HaloS', c.copy(), 'Torso')
        if not ella:
            ar = lambda t: np.array((math.sin(t)*(.50 + .02*math.cos(t)), -math.cos(t)*.50 + .26*max(0, -math.cos(t))**6))      # el contorno: redondo abajo y en punta arriba
            T_ = np.linspace(0, 2*math.pi, 61); m.tubo([c + X*ar(t)[0] + Y*ar(t)[1] for t in T_], [.0125]*61, W1, 'LuzO', n=5, jit=0); m.tubo([c + (X*ar(t)[0] + Y*ar(t)[1])*.86 for t in T_], [.0070]*61, W1, 'LuzA', n=4, jit=0); N_ = 26
            for i in range(N_):
                t = 2*math.pi*(i + .5)/N_; p = ar(t); q = ar(t + .02) - ar(t - .02); o = uni(V(q[1], -q[0], 0)); o = o if o[:2] @ p > 0 else -o; al = max(0, -math.cos(t)); L = .120 + .130*al**1.5; pinta_llama(c + V(p[0], p[1], 0), uni(o + Y*.45), L*(1 if i % 2 else .74), .036 + .010*al, .7*(1 if p[0] > 0 else -1), 'LuzO' if i % 2 else 'LuzA')
            pinta_llama(c + V(0, .755, 0), Y, .30, .055, 0, 'LuzO')
        else:
            for j, (n_, R_, k) in enumerate(((13, .86, .066), (12, .66, .052), (9, .47, .040))):
                for i in range(n_):
                    g = rad(mz(-104, 104, i/(n_ - 1))); o = X*math.sin(g) + Y*math.cos(g); r = R_*(1 - .10*abs(math.sin(g))**2); e = c + o*r + V(0, -.02, .012*j); ojo_luz(m, e, Z, o, k); m.tubo([c + o*(.30 if j < 2 else .24) + V(0, -.02, .012*j), e - o*k*1.35], [.0035, .0060], W1, 'LuzV', n=4, jit=0)
                    if j == 0: [m.mechon(e + o*k*1.2, uni(o + np.cross(o, Z)*x), .105, .012, .004, W1, W1, arriba=Z, mat='LuzA', perfil=((0, .7), (.4, 1), (1, 0)), jit=0, jit_p=0) for x in (-.7, 0, .7)]
    def corona():
        m.pieza('AuraS', m.piezas['Aureola']['pivote'].copy(), 'Aureola'); h = S['HC'] + V(0, .560 if not ella else .470, -.075)
        for i in range(10): t = 2*math.pi*i/10; o = V(math.cos(t), 0, math.sin(t)); p = h + o*.250; llama(m, p, uni(Y + o*.25), o, .110 if i % 2 else .070, .022, .5, mat='LuzO' if i % 2 else 'LuzA', cols=(W1, W1), K=6)
    def fuego(b, d, up, k, n0, sem):
        az = random.Random(sem)
        for i in range(n0): m.mechon(b + up*.012*i, uni(d + up*az.uniform(.1, .9) + np.cross(d, up)*az.uniform(-.5, .5)), .200*k*az.uniform(.8, 1.2), .034*k, .010, W1, W1, arriba=up, dobla=V(0, .35, 0), quilla=.6, mat=('LuzO', 'LuzA')[i % 2] if not ella else ('LuzV', 'LuzA')[i % 2], perfil=((0, .6), (.3, 1), (.7, .6), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)): m.en('AjorcaS' + l); fuego(S['TOBILLO']*V(sg, 1, 1) + V(sg*.100, .000, -.070), uni(V(sg*.5, .3, -.8)), V(0, 1, 0), 1.0, 6, 3)
    def filos():
        for l in 'DI': W, d, b, a = ejes(l); z = mide(m, l); m.en('PunoS' + l); [fuego(W + d*(z['d'][1]*x) + a*y*.10 + b*(z['b'][1] + .02), uni(b*.7 - d*.8 + a*y), a, .80, 3, 5 + i) for i, (x, y) in enumerate(((.15, .5), (.15, -.5)))]
    viste(m, 'armadura_legendario', atras); viste(m, 'casco_legendario', corona); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', filos)
