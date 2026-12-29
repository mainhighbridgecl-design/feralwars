"""Lo que se pone el gato negro, él y ella, por ranuras: casco, armadura, pantalones, zapatos y arma. Se arma en reposo, apoyado en la piel de verdad.

Los dos son ladrones de la luna. El emblema de todo es una media luna de plata con un ojo de gato adentro.
Él: capucha índigo de punta caída, bufanda roja con dos colas, hombreras de placas como plumas de cuervo, bandolera con seis dagas para lanzar y capa roja de dos puntas.
Ella: capucha ciruela con diadema de media luna y cintas, corpiño, pétalos en los hombros, capa fucsia de dos puntas y falda abierta.
Lo de siempre sigue: cuero oscuro con remaches de plata, rojo (él) y fucsia (ella), cinto café con hebilla de oro y una daga en cada mano.
"""
import math, random
from contextlib import contextmanager
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as NB, mau_cuerpo as B
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, mau_ropa as T
from prismas import *
from placas import superficie, linea, placa
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel, banda
from pano import Pano
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, tn, tm, met, cuero, cordon, placas = T.W1, T.t_, T.ac, T.tn, T.tm, T.met, T.cuero, T.cordon, T.placas
plata = lambda u, k, c, n: mz(t_('I3'), t_('I0'), ac(.44 + .50*n[1] + .18*n[2]))
@contextmanager
def con_tonos(**k):
    """Corre algo con otra paleta: I=('G', …) cambia una letra por otra. Así las piezas del Mau se visten de cuero y plata."""
    v = {}
    for a, L in k.items():
        for i, c in enumerate(L):
            for M_ in (G, R, R2):                                                                                       # R y R2 guardan su propia copia de los tonos
                if hasattr(M_, f'{a}{i}'): v[M_, f'{a}{i}'] = getattr(M_, f'{a}{i}'); setattr(M_, f'{a}{i}', c)
    r0 = T.rgb; T.rgb = lambda h: {'#7a2a20': t_('T3'), '#d8573a': t_('T2')}.get(h, r0(h))                                # los forros rojizos del Mau
    try: yield
    finally:
        T.rgb = r0
        for (M_, a), c in v.items(): setattr(M_, a, c)
def letra(a, n=4): return tuple(getattr(G, f'{a}{i}') for i in range(n))
def materiales(m):
    ella = S['ella']; T.materiales(m)
    for i, h in enumerate(('#a88a78', '#6a4a40', '#41292a', '#221418') if not ella else ('#b98a92', '#7c4a5a', '#4d2b3a', '#28141f')): [setattr(M_, f'L{i}', T.rgb(h)) for M_ in (G, R, R2)]      # cuero oscuro
    m.material('Gema', (.10, .04, .16), emis=(.42, .16, 1.0) if not ella else (1.0, .16, .62), fuerza=1.0, rug=.2); m.material('Acero', (.60, .60, .62), met=1.0, rug=.25)
    m.material('LunaLuz', (.10, .12, .16), emis=(.30, .52, .95) if not ella else (.95, .42, .78), fuerza=1.0, rug=.3); m.material('Sombra', (.03, .02, .05), emis=(.16, .05, .34) if not ella else (.34, .04, .24), fuerza=1.0, rug=.9); m.material('Ojito', (.12, .08, .01), emis=(1.0, .62, .06), fuerza=1.2, rug=.3)

# ------------------------------------------------------------------------------ el emblema
def luna(m, c, n, u, k, g=.010, alas=0.0, mat='Gema', col=None, gira=.62, ojo=True):
    """La media luna de plata con el ojo de gato adentro. k: radio."""
    n = uni(n); u = uni(u - n*np.dot(u, n)); s = np.cross(u, n); a0 = gira; q = lambda x, y, z=0.0: c + (s*(x*math.cos(a0) - y*math.sin(a0)) + u*(x*math.sin(a0) + y*math.cos(a0)))*k + n*z*k; se = []; K = 18
    for i in range(K + 1):
        t = math.radians(mz(-128, 128, i/K)); o = V(-math.cos(t), math.sin(t), 0); w = max(.012, .46*(math.cos(t/2.02))**1.25*1.0); p = o*(1 - w*.5); se.append(np.array([q(*(o*(1.0))[:2], -.02), q(*(o*(1.0))[:2], .10), q(*(o*(1 - w*.45))[:2], .20), q(*(o*(1 - w))[:2], .10), q(*(o*(1 - w))[:2], -.02)]))
    m.loft(se, col or plata, 'Metal', jit=.02, jit_p=0)
    if ojo:
        e = lambda x, y, z: q(.16 + x*.44, y*.44, z); al = [(-1, 0), (-.55, .42), (0, .58), (.55, .42), (1, 0), (.55, -.42), (0, -.58), (-.55, -.42)]
        m.loft([np.array([e(x*f, y*f, z) for x, y in al]) for f, z in ((1.22, -.02), (1.22, .06), (1.0, .10))], met, 'Metal', (False, True), jit=.02); m.loft([np.array([e(x*f, y*f, z) for x, y in al]) for f, z in ((.96, .09), (.60, .15), (.10, .17))], W1, 'Ojito', (False, True), jit=0, jit_p=0); m.loft([np.array([e(x, y, z) for x, y in ((0, .52), (.13, 0), (0, -.52), (-.13, 0))]) for z in (.14, .185)], t_('U2'), 'Piel', (False, True), jit=0)
def _halcon(m, c, n, u, k, g=.010): luna(m, c, n, u, k*.80)
def _escarabajo(m, c, n, u, k, alas=0.0, mat='Gema'): luna(m, c, n, u, k*max(1.0, alas*.62))
@contextmanager
def lunas():
    """Las piezas prestadas del Mau llevan la luna donde él lleva el halcón y ella el escarabajo."""
    v = T.halcon, T.escarabajo, T.pluma; T.halcon, T.escarabajo = _halcon, _escarabajo
    T.pluma = lambda m, p, d, n, L, w, *a, **k: placas(m, p, d, n, L, w*1.05, .010, .008, 0, (t_('M4'), t_('M1')), forma=R2.PLACA, g=.012, nervio=True, canto=.007, mat='Cuero')
    try: yield
    finally: T.halcon, T.escarabajo, T.pluma = v

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """Cuero entallado; adelante, un peto acolchado gris humo con los remaches de plata de siempre."""
    h = tuple(rgb(q) for q in (('#6b6f88', '#4b4f66', '#31344a', '#1e2030') if not S['ella'] else ('#8a6a8e', '#644a6a', '#432f4a', '#2a1c30')))
    with con_tonos(I=h, G=letra('I')): T.torso(m, E)
def mangas(m, E):
    """Manga corta y brazal en los dos brazos: el de la derecha, con tres púas de plata; en el otro, vendas."""
    with lunas(), con_tonos(G=letra('I')): [T.manga(m, E, l, sg) for l, sg in (('D', 1), ('I', -1))]
ABRE = 40                                                       # adelante la pelerina queda abierta: se ven el peto y la bandolera
def recorta(m, vmax):
    A, Vs, P = S['hombros']; ar = cKDTree(P.reshape(-1, 3)); q = m.piezas['Pelerina']; o = []
    for c in q['caras']:
        i = ar.query(c[0].mean(0))[1]; v, a = Vs[i//len(A)], A[i % len(A)]; a = min(a, 360 - a)
        if v < vmax and a > ABRE - 12*v: o.append(c)
    q['caras'] = o
def placas_cuervo(m, E):
    """Las hombreras de él: tres vueltas de placas en punta, negras azuladas con filo de acero, montadas como plumas de cuervo."""
    R2.placas_hombro(m, E, ()); recorta(m, .80); en = S['en_hombros']; az = random.Random(4); M0, M1, M2, M3, M4, I1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'I1')); n0 = len(m.piezas['Pelerina']['caras'])
    with con_tonos(G=letra('I')):
        for fi, (v, n_, L, w, lev, cor) in enumerate(((.50, 18, .235, .060, .14, 0), (.26, 15, .200, .058, .24, .5))):
            for i in range(n_):
                a = 360*(i + cor)/n_
                if min(a, 360 - a) < ABRE + 2: continue
                p, n = en(a, v); q, _ = en(a, min(1.17, v + .22)); d = uni(q - p); lado = abs(math.sin(math.radians(a))); placas(m, p + n*(.012 + .006*fi), uni(d + n*lev), n, L*(1 + .22*lado)*az.uniform(.95, 1.05), w*(1 + .14*lado), .022, .012, .02*lado, ((M4, M2), (M3, M1))[fi], forma=R2.PLACA, g=.013, nervio=False, canto=.008, mat='Cuero')
    EV.blanda(m, 'Pelerina', EV.pesos_pelerina)
def petalos(m, E):
    """Los hombros de ella: dos vueltas de pétalos ciruela y fucsia con filo de plata."""
    R2.placas_hombro(m, E, (), base=.026); recorta(m, .72); en = S['en_hombros']; M0, M1, M2, M3, M4, T0, T1, T2, T3 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3'))
    with con_tonos(G=letra('I')):
        for fi, (v, n_, L, w, lev, cor) in enumerate(((.50, 16, .200, .058, .16, 0), (.27, 13, .160, .054, .26, .5))):
            for i in range(n_):
                a = 360*(i + cor)/n_
                if min(a, 360 - a) < ABRE + 2: continue
                p, n = en(a, v); q, _ = en(a, min(1.17, v + .2)); d = uni(q - p); lado = abs(math.sin(math.radians(a))); placas(m, p + n*(.012 + .006*fi), uni(d + n*lev), n, L*(1 + .16*lado), w, .020, .012, .03*lado, ((M4, M1), (T3, T1))[fi], forma=R.LOTO, g=.013, nervio=fi == 0, canto=.007, mat='Metal')
    EV.blanda(m, 'Pelerina', EV.pesos_pelerina)
def hombros(m, E):
    """En el hombro izquierdo, la luna: a él le salen tres garras de acero; a ella, una sola luna grande y parada. El derecho queda libre."""
    ella = S['ella']; en = S['en_hombros']; m.pieza('AstroD', (0, 0, 0), 'HombreraD'); p, n = en(90, .46); u = uni(en(90, .20)[0] - p)
    if not ella:
        q, nn = en(90, .30); m.loft([np.array([q + nn*h + (u*math.cos(t)*.150 + np.cross(u, nn)*math.sin(t)*.165)*r for t in (2*math.pi*(i + .5)/18 for i in range(18))]) for h, r in ((.010, 1.02), (.055, 1.0), (.092, .74), (.108, .30))], tn(t_('I3'), t_('I1'), .40), 'Metal', (False, True), jit=.03)
        for g in (-46, 0, 46): r = math.radians(g); d = uni(-u*math.cos(r)*.8 + np.cross(u, nn)*math.sin(r) + nn*.9); b = q + nn*.050 + (-u*math.cos(r) + np.cross(u, nn)*math.sin(r))*.110; m.tubo([b + d*x + Y*(.55*x*x) for x in np.linspace(0, .200, 7)], [.036*(1 - i/6)**.8 + .001 for i in range(7)], plata, 'Metal', n=8, jit=.02)
        luna(m, q + nn*.112, nn, uni(u + Y*.4), .074)
    else: luna(m, p + n*.045 + Y*.075, uni(n*.8 + X), Y, .150, gira=1.57); aro(m, p + n*.040, n, .050, .013, t_('I1'), n=14)
    EV.cuelga_de(m, 'AstroD', 'HombreraD'); m.pieza('AstroI', (0, 0, 0), 'HombreraI'); p, n = en(270, .42); aro(m, p + n*.045, n, .026, .009, t_('I1'), n=12); EV.cuelga_de(m, 'AstroI', 'HombreraI')
def bufanda(m, E):
    """La bufanda enrollada, gorda, y sus dos colas, que vuelan por la espalda. En ella, un pañuelo más fino con moño."""
    en = S['en_hombros']; K = 44; ella = S['ella']; a, b = t_('T3'), t_('T1'); m.pieza('Bufanda', (0, 0, 0), G.NOMBRE); q_ = 1.0 if not ella else .80
    for i, (r, h, cae) in enumerate(((.060, .035, .060), (.056, .110, .025)) if not ella else ((.046, .040, .035),)):
        Q = np.array([en(360*j/K, 0)[0] + V(math.sin(2*math.pi*j/K), 0, math.cos(2*math.pi*j/K))*(.016 + .030*max(0, math.cos(2*math.pi*j/K))) + Y*(h - cae*max(0, math.cos(2*math.pi*j/K))**2) for j in range(K)]); Q = R2.aparta(Q[None], r*.8, 4)[0]; se = []; ola = lambda j: 1 + .12*math.sin(j*2*math.pi*5/K + i*2) + .07*math.sin(j*2*math.pi*11/K + i)
        for j in range(K + 1): p = Q[j % K]; o = uni(V(p[0], 0, p[2])); se.append(ovalo(p, o, Y, r*.9*ola(j), r*ola(j + 3), n=10, p=2.1, fase=.5 + .15*math.sin(j*.7)))
        m.loft(se, tn(a, b, .42), 'Tela', (False, False), jit=.035)
        if i == 0: p = Q[0] + V(0, -.02, r + .010); luna(m, p, uni(V(0, .1, 1)), Y, .062 if not ella else .055)
    EV.blanda(m, 'Bufanda', lambda P: C.cuatro(*R.pesos_caida(P)))
    for i, (g, L, w) in enumerate(((196, .72, .070), (172, .60, .062)) if not ella else ((188, .50, .050), (170, .44, .046))):                              # las colas
        p = en(g, 0)[0] + V(math.sin(math.radians(g)), 0, math.cos(math.radians(g)))*.060 + Y*.045; n = uni(V(math.sin(math.radians(g)), .1, math.cos(math.radians(g)))); d1 = uni(V((.42 if g > 180 else -.34)*(-1), -1, -.62)); co, K_ = 7, 14; x = p.copy(); P = [x.copy()]
        for j in range(K_): x = x + uni(mz(n, d1, suave((j + .5)/K_*3.0)))*L/K_; P.append(x.copy())
        wf = EV.cadena(m, f'Cola{"DI"[i]}B_', P, 'Torso', 5); m.pieza(f'ColaB{i}', (0, 0, 0), G.NOMBRE); s = uni(np.cross(Y, n)); az = random.Random(i); W_ = [w*float(np.interp(j/K_, (0, .15, .7, 1), (.55, .85, 1.1, 1.2))) for j in range(K_ + 1)]
        Q = np.array([[P[j] + s*W_[j]*z + n*(.016*math.cos(z*6 + j*.5)) - Y*(.050*(j == K_)*(1 if k % 2 else -.4)) for k, z in enumerate(np.linspace(-1, 1, co))] for j in range(K_ + 1)]); pano(m, Q, normales(Q, V(0, 1.2, 0)), .014, lambda c, n_, u, v: mz(a, b, ac(.40 + .40*n_[1] + .30*math.cos(v*12 + u*5))) if u < .80 or u > .88 else mz(t_('I2'), t_('I0'), .6), 'Tela', dorso=lambda c, n_, u, v: t_('T3'), borde=t_('T2'), jit=.035); ar = cKDTree(np.array(P)); EV.blanda(m, f'ColaB{i}', lambda X_, wf=wf, ar=ar, K_=K_: wf(ar.query(X_)[1]/K_))
def bandolera(m, E):
    """La correa que cruza el pecho con las seis dagas de lanzar (Abanico de dagas sale de aquí). Por detrás la tapa la capa."""
    ella = S['ella']; m.pieza('Correa', (0, 0, 0), G.NOMBRE); P = []
    for y, g, k in ((1.420, 252, .120), (1.440, 282, .112), (1.400, 312, .112), (1.315, 336, .106), (1.210, 4, .090), (1.105, 32, .082), (1.015, 60, .080), (.968, 92, .080), (.960, 124, .080), (1.010, 152, .078), (1.120, 176, .078), (1.260, 204, .090), (1.360, 230, .105)): P.append((y, g if g > 240 else g + 360, k))
    Q = linea([(y, g) for y, g, _ in P], n=5); ks = np.interp(np.linspace(0, len(P) - 1, len(Q)), range(len(P)), [q[2] for q in P]); pts = [R2.anillo_t(E, y, 1, lambda z, k=k: k, g, g + 1)[0] for (y, g), k in zip(Q, ks)]; nn = [uni(p - V(0, p[1] - .02, 0)) for p in pts]
    banda(m, pts, nn, .040, .012, lambda u, k, c, n_: mz(t_('L3'), t_('L1'), ac(.36 + .4*n_[1] + .3*n_[2])), 'Cuero', jit=.04); N = len(pts); I_ = [int(N*u) for u in np.linspace(.165, .435, 6)]; S['ganchos'] = []
    for i in I_:
        n = nn[i]; d = uni(pts[i + 1] - pts[i - 1]); ab = uni(np.cross(n, d)); ab = ab if ab[1] < 0 else -ab; c = pts[i] + n*.022; S['ganchos'].append((c.copy(), ab)); daga_chica(m, c - ab*.020, ab, n, .80 if not ella else .72); banda(m, [c - d*.030, c + n*.020, c + d*.030], [n]*3, .020, .008, t_('L1'), 'Cuero', jit=.03)
    EV.blanda(m, 'Correa', lambda X_: C.cuatro(*C.pesos_cuerpo(X_)))
def daga_chica(m, p, d, n, k=1.0, mat='Metal'):
    """La daga de lanzar: una hoja en rombo y una argolla. p: donde se toma; d: hacia la punta."""
    d = uni(d); n = uni(n - d*np.dot(n, d)); s = np.cross(d, n); q = lambda x, y, z: p + (s*x + d*y + n*z)*k
    for sg in (1, -1): F_ = [q(0, .030, 0), q(.034, .062, 0), q(0, .205, 0), q(-.034, .062, 0)]; c = q(0, .075, .013*sg); [m.cara(*(lambda t: ((lambda a: (np.array(t), a) if a @ n*sg > 0 else (np.array(t[::-1]), -a))(uni(np.cross(t[1] - t[0], t[2] - t[0])))))([F_[i], F_[(i + 1) % 4], c]), mz(t_('I2'), t_('I0'), .35 + .5*(i in (0, 1))), mat) for i in range(4)]
    m.tubo([q(0, .034, 0), q(0, -.060, 0)], [.013*k, .011*k], t_('T2'), 'Cuero', n=6, jit=.03); aro(m, q(0, -.082, 0), n, .021*k, .0065*k, t_('I1'), n=10, n2=5)

# ------------------------------------------------------------------------------ la capa de dos puntas: al medio queda corta y por ahí sale la cola
FC, CC = 12, 11; FHC, CHC = (0, 3, 6, 9, 11), (0, 2, 5, 8, 10); CAPA = {}
def largo_capa(v): a = abs(2*v - 1); return (.700 + .230*a**1.6)*(1.0 if not S['ella'] else .96)
def nueva_capa(): return Pano(CAPA['plano'], gravedad=14.0, aire=3.0, doblez=.14, roce=.18, freno=1.2, piso=.105)
def capa(m, E, choques):
    ella = S['ella']; en = S['en_hombros']; A = np.linspace(112, 248, CC); ag = np.array([en(a, .74)[0] + en(a, .74)[1]*(.016 + .010*math.cos(i*2.1)) for i, a in enumerate(A)]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ag, axis=0), axis=1))]); o = np.array([V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for a in A]); ab = 1.30; me = d[-1]/2; La = [largo_capa(c/(CC - 1)) for c in range(CC)]
    pl = np.array([[(me + (d[c] - me)*(1 + (ab - 1)*(f/(FC - 1))**.8), -La[c]*f/(FC - 1)) for c in range(CC)] for f in range(FC)]); X0 = np.array([[ag[c] - Y*La[c]*.97*f/(FC - 1) + o[c]*(.03 + .26*(f/(FC - 1))**.9) for c in range(CC)] for f in range(FC)]); CAPA.update(plano=pl, agarre=ag); p = nueva_capa(); p.poner(X0)
    for i in range(360): p.paso(ag, choques, 1/60, V(0, 0, 0))
    Q = p.malla().copy(); CAPA['X0'] = Q.copy(); CAPA['plano'] = Q[:1] + (Q - Q[:1])*1.05; c_ = CAPA['campo'] = EV.Campo('Manto', Q, FHC, CHC, 'Torso'); c_.huesos(m, p.marcos(FHC, CHC)); CAPA['agarre_w'] = EV.pesos_pelerina(ag)[1]
    F, K = 24, 37; az = random.Random(7); ro = [(.0 if k % 3 == 0 else -.045 - .05*az.random()) if 0 < k < K - 1 else 0 for k in range(K)]; lee = lambda y, x: EV.catmull(Q, min(1, y)*(FC - 1), x*(CC - 1))
    fino = np.array([[lee(y/(F - 1)*(1 + ro[x]*suave((y/(F - 1) - .72)/.28)), x/(K - 1)) for x in range(K)] for y in range(F)]); f, N = R.superficie_de(fino, V(.0, 1.0, .1)); m.pieza('Capa', (0, 0, 0), G.NOMBRE); T0, T1, T2, T3, M1, M2, M3, M4 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M1', 'M2', 'M3', 'M4'))
    pli = lambda v: math.cos(v*math.pi*10); ho = lambda c, n, v: ac(.34 + .34*n[1] + .30*abs(n[0]) + .20*pli(v)); pano(m, fino, N, .016, lambda c, n, u, v: mz(M4, M2, ho(c, n, v)) if u > .84 else mz(M3, M1, ho(c, n, v)), 'Tela', dorso=tm(T3, T1, .3), borde=t_('T3'), jit=.035)
    for L_ in ([(0, u) for u in np.linspace(0, .97, 22)], [(1, u) for u in np.linspace(0, .97, 22)]): m.tubo([f(v, u, .004)[0] for v, u in L_], [.0115]*len(L_), plata, 'Metal', n=6, jit=.02)
    c, n = f(.50, .60, .010); u = uni(f(.50, .40)[0] - f(.50, .80)[0]); n0 = len(m.piezas['Capa']['caras']); luna(m, c, n, u, .165 if not ella else .150)
    for x, y, r in ((.22, .56, .020), (.79, .62, .018), (.14, .74, .014), (.86, .78, .016), (.28, .76, .012), (.71, .48, .012)): p_, nn = f(x, y, .004); R2.estrella(m, p_, nn, u, r*1.6, 'Metal', t_('I0'))
    s = uni(np.cross(u, n)); u_ = np.cross(n, s); an = float(np.linalg.norm(f(.72, .60)[0] - f(.28, .60)[0]))/.44; al_ = float(np.linalg.norm(f(.5, .80)[0] - f(.5, .40)[0]))/.40; sg_ = 1 if (f(.72, .60)[0] - f(.28, .60)[0]) @ s > 0 else -1
    for q in m.piezas['Capa']['caras'][n0:]:                                                                            # el dibujo se dobla con la tela
        o_ = []
        for p in q[0]:
            e = p - c
            if np.linalg.norm(e) > .24: o_.append(p); continue
            pp, nn = f(min(.985, max(.015, .50 + sg_*(e @ s)/an)), min(.985, max(.015, .60 - (e @ u_)/al_)), .010); o_.append(pp + nn*max(.003, e @ n))
        q[0] = np.array(o_); w = m._normal(q[0]); lw = np.linalg.norm(w); w = w/lw if lw > 1e-12 else q[1]; q[1] = w if w @ q[1] > -.2 else -w
    hp = EV.pesos_pelerina
    def g(P): B1, W_ = c_.pesos(P); B2, W2 = hp(P); return B1 + B2[1:], np.concatenate([W_[:, :1]*W2[:, :1], W_[:, 1:], W_[:, :1]*W2[:, 1:]], 1)
    EV.blanda(m, 'Capa', lambda P: C.cuatro(*g(P)))

# ------------------------------------------------------------------------------ PANTALONES
def faldones(m, E):
    """Él: faldones de cuero en punta sobre un forro rojo corto, abiertos adelante. Ella: falda abierta a los lados, con el paño del medio."""
    ella = S['ella']; h = tuple(rgb(q) for q in (('#a83038', '#7e2029', '#55141f', '#330b14') if not ella else ('#e77ab4', '#b84a86', '#7c2c60', '#4a183c')))
    with lunas(), con_tonos(I=h, G=letra('I')): T.faldellin(m, E)
def cinto(m, E):
    """El cinto café con hebilla de oro: un ojo de gato."""
    with lunas(): T.cinto(m, E)
def colgantes(m, E):
    """Lo que usa para sus trucos: el saco de pimienta, dos bombas de humo, el cascabel y las dos vainas."""
    ella = S['ella']
    p, n = R2.cintura(E, 52, .880, .118); m.pieza('Bolsa', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n)); c = p - Y*.095 + n*.016; r0, r1 = rgb('#8a3a1e'), rgb('#d9713a')                                         # la pimienta
    m.loft([ovalo(c + Y*h, s, n, a, b, n=12, p=2.2, fase=.5) for h, a, b in ((-.078, .030, .024), (-.062, .070, .052), (-.010, .082, .062), (.040, .060, .046), (.062, .030, .024), (.082, .046, .036))], tn(r0, r1), 'Tela', jit=.05); cordon(m, [c + Y*.060 + (s*math.cos(t)*.036 + n*math.sin(t)*.030) for t in np.linspace(0, 2*math.pi, 11)], .008, 'G1', 'G2'); m.tubo([p + Y*.03, c + Y*.075], [.010, .010], t_('L1'), 'Cuero', n=5); m.gema(c + n*.066 - Y*.012, n, .022, .010, t_('T1'), 'Metal', n=5)
    p, n = R2.cintura(E, 306, .880, .118); m.pieza('Soga', p + Y*.02, 'Cadera'); s = uni(np.cross(Y, n))                      # las bombas de humo
    for j, (x, y, r) in enumerate(((-.042, -.080, .050), (.044, -.105, .044))): c = p + s*x + Y*y + n*.022; bola(m, c, r, t_('M4') if j else t_('M3'), 'Cuero', n=10); aro(m, c, uni(Y + n*.3), r*1.02, .0075, t_('I1'), n=14, n2=5); m.tubo([c + Y*r, c + Y*(r + .026) + s*.010, p + Y*.03 + s*x*.6], [.0070]*3, rgb('#d8c08a'), 'Hilo', n=5)
    p, n = R2.cintura(E, 330, .880, .118); m.pieza('Frasco', p + Y*.02, 'Cadera'); c = p - Y*.070 + n*.014; bola(m, c, .040, t_('G1'), 'Metal', n=10); aro(m, c, Y, .0405, .0060, t_('G2'), n=14, n2=5); m.tubo([c - X*.024 + n*.036 - Y*.018, c + n*.042 - Y*.018, c + X*.024 + n*.036 - Y*.018], [.0060]*3, t_('U1'), 'Metal', n=5); m.tubo([p + Y*.03, c + Y*.038], [.008, .008], t_('T1'), 'Tela', n=5)                      # el cascabel
    for l, sg in (('D', 1), ('I', -1)):                                                                                  # las vainas, a la cadera y echadas hacia atrás
        G_, a, w = vaina(E, sg); m.pieza('Vaina' + l, G_.copy(), 'Cadera'); n = w; s = np.cross(a, n); L = LARGO()*.90
        m.loft([ovalo(G_ + a*(L*t + .075), s, n, r*1.0, r*.42, n=10, p=2.2, fase=.5) for t, r in ((0, .052), (.06, .060), (.35, .054), (.75, .042), (.97, .024), (1.02, .008))], cuero(3, 1), 'Cuero', jit=.04)
        for t, r in ((.03, .060), (.93, .030)): m.loft([ovalo(G_ + a*(L*t + .075 + h), s, n, r*k, r*.46*k, n=10, p=2.2, fase=.5) for h, k in ((-.016, 1.0), (-.012, 1.10), (.012, 1.10), (.016, 1.0))], plata, 'Metal', jit=.02)
def LARGO(): return .58 if not S['ella'] else .54
def vaina(E, sg):
    """Dónde va la daga guardada: el puño (G_), hacia dónde apunta la hoja (a) y el costado de afuera (w)."""
    p, n = R2.cintura(E, 104 if sg > 0 else 256, .900, .115); a = uni(V(sg*.10, -.80, -.62)); w = uni(n - a*np.dot(n, a)); return p + n*.030 + V(0, .035, .060), a, w

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    with lunas(), con_tonos(M=letra('I') + (t_('I3'),), I=letra('I'), G=letra('I')): T.zapatos(m, E)

# ------------------------------------------------------------------------------ CASCO
def capucha(m, E):
    """La capucha: domo de tela con pliegues, orla gruesa alrededor de la cara, aros de plata donde salen las orejas. Él: punta que se quiebra y cae. Ella: diadema de media luna y tres cintas."""
    T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; m.pieza('Gorro', HC.copy(), 'Cabeza'); hu = [R._hueco_oreja(s, .03).buffer(2.0) for s in (1, -1)]; M0, M1, M2, M3, M4, T1, T2, T3 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T1', 'T2', 'T3')); plie = lambda l, a: math.cos(math.atan2(l, a - 128)*9)*suave((math.hypot(l, a - 128) - 16)/34)*suave((a - 84)/26)
    f = superficie(lambda l, a: R.casco(l, a, .040 + .020*suave((a - 95)/60) + .013*plie(l, a)), O); Bo = [(-88, 14), (-83, -4), (-73, 30), (-52, 60), (-26, 73), (0, 60, 1), (26, 73), (52, 60), (73, 30), (83, -4), (88, 14), (88, 150), (78, 192), (50, 216), (0, 224), (-50, 216), (-78, 192), (-88, 150)] if not ella else [(-88, 40), (-81, 26), (-66, 56), (-40, 76), (0, 78), (40, 76), (66, 56), (81, 26), (88, 40), (88, 146), (74, 184), (46, 202), (0, 208), (-46, 202), (-74, 184), (-88, 146)]
    placa(m, f, linea(Bo, cerrada=True, n=4), hu, du=3.8, dv=4.6, grosor=.018, col=lambda u, v, p, n, d: mz(M4, M1, ac(.34 + .40*n[1] + .14*abs(n[2]) + .24*plie(u, v))), mat='Tela', esc=(.005, .005), jit=.03)
    L = [q[:2] for q in (Bo[1:10] if not ella else Bo[1:8])]; q = linea(L, n=5); P = [R.casco(l, a, .056) for l, a in q]; K = len(P); m.tubo(P, [.033*(.55 + .45*math.sin(math.pi*min(1, max(0, (i + 1)/(K + 1))))**.4) for i in range(K)], lambda u, k, c, n: mz(M3, M1, ac(.40 + .5*n[1] + .25*n[2])), 'Tela', n=9, jit=.03)
    m.tubo([R.casco(l, a - 4.8, .048) for l, a in q], [.0165]*K, tn(T3, T1, .5), 'Tela', n=7, jit=.02); m.tubo([R.casco(l, a + 7.5, .066) for l, a in q], [.0085]*K, plata, 'Metal', n=6, jit=.02)
    for ho in hu: b = list(ho.exterior.coords)[:-1]; b = linea([tuple(z) for z in b[::max(1, len(b)//14)]], cerrada=True, n=2); m.tubo([R.casco(x, y, .058) for x, y in b] + [R.casco(*b[0], .058)], [.0150]*(len(b) + 1), plata, 'Metal', n=6, jit=.02)
    c = R.casco(0, 72 if not ella else 82, .082); n = uni(V(0, .38, 1)); up = uni(Y - n*Y.dot(n))
    if not ella:
        luna(m, c, n, up, .088); D0 = R.casco_d(0, 128); Cu = [(0, V(0, .205, -.150)), (.28, V(0, .235, -.285)), (.52, V(.012, .205, -.400)), (.72, V(.028, .120, -.490)), (.87, V(.040, .010, -.530)), (1, V(.046, -.100, -.520))]; rr = lambda s: float(np.interp(s, (0, .14, .32, .52, .72, .90, 1), (.268, .222, .158, .104, .062, .032, .012))); K = 32; cs = [HC + curva(Cu, i/K) for i in range(K + 1)]; wf = EV.cadena(m, 'Cresta0_', cs[7:], 'Cabeza', 4); m.pieza('PlumaC0', (0, 0, 0), G.NOMBRE); N = X; se = []
        for i in range(K + 1): s = i/K; d = uni(cs[min(K, i + 1)] - cs[max(0, i - 1)]); d = uni(mz(D0, d, suave(s*4))); A, N = marco(d, N); ola = math.sin(s*2*math.pi*6.5); r = rr(s)*(1 + .080*ola*suave(s*5)*(1 - .5*s)); se.append(np.array([cs[i] + (A*math.cos(t) + N*math.sin(t))*r*(1 + .05*math.sin(3*t + s*9)) for t in (2*math.pi*(j + .5)/18 for j in range(18))]))
        m.loft(se, lambda u, k, c_, n_: mz(M4, M1, ac(.32 + .42*n_[1] + .16*n_[2] + .14*math.sin(u*2*math.pi*6.5))), 'Tela', jit=.03);
        e = cs[-1]; d = uni(cs[-1] - cs[-4]); m.loft([ovalo(e - d*h, *marco(d)[:2], r, r, n=9, p=2.1, fase=.5) for h, r in ((.060, .036), (.050, .046), (.030, .042), (.0, .014))], plata, 'Metal', jit=.02); luna(m, e + d*.056, uni(V(.2, .1, -1)), -d, .052, ojo=False, gira=1.57)
        ar = cKDTree(np.array(cs)); EV.blanda(m, 'PlumaC0', lambda X_, wf=wf, ar=ar: wf(np.clip((ar.query(X_)[1] - 7)/(K - 7), 0, 1)))
    else:
        luna(m, c + up*.040, n, up, .118, gira=1.57)
        for sg in (1, -1):                                                                                              # las cadenitas de la diadema
            for j, (l0, l1, h) in enumerate(((12, 40, 9), (40, 64, 8))): m.tubo([R.casco(sg*mz(l0, l1, t), float(np.interp(mz(l0, l1, t), (0, 40, 66, 81), (78, 76, 56, 26))) - 5 - h*math.sin(math.pi*t), .064) for t in np.linspace(0, 1, 9)], [.0060]*9, plata, 'Metal', n=5, jit=.02)
            for l, a in ((26, 64), (52, 58)): p = R.casco(sg*l, a, .070); m.gema(p, uni(p - O), .016, .020, W1, 'Gema', n=6)
        for i, (l, La, w) in enumerate(((0, .52, .078), (26, .46, .062), (-26, .46, .062))):
            p = R.casco(l, 192, .040); nn_ = uni(p - O); d0 = uni(R.casco(l, 204, .040) - p + nn_*.02); d1 = uni(V(math.sin(math.radians(l))*.40, -1, -.30)); K = 12; x = p.copy(); P = [x.copy()]
            for j in range(K): x = x + uni(mz(d0, d1, suave((j + .5)/K*2.4)))*La/K; P.append(x.copy())
            wf = EV.cadena(m, f'Cresta{i}_', P, 'Cabeza', 4); m.pieza(f'PlumaC{i}', (0, 0, 0), G.NOMBRE); nn = uni(nn_*V(1, .2, 1)); s = uni(np.cross(Y, nn)); W_ = [float(np.interp(j/K, (0, .3, .8, 1), (.55, .85, 1.0, .86)))*w for j in range(K + 1)]; co = 7
            Q = np.array([[P[j] + s*W_[j]*z - nn*(.026*z*z - .009*math.cos(z*7)) - Y*(.055*abs(z)*(j == K)) for z in np.linspace(-1, 1, co)] for j in range(K + 1)]); pano(m, Q, normales(Q, O), .012, lambda c_, n_, u, v, i=i: mz(t_('I2'), t_('I0'), .6) if .80 < u < .87 else mz((T3, M4, M4)[i], (T1, M1, M1)[i], ac(.40 + .4*n_[1] + .25*math.cos(v*12))), 'Tela', dorso=lambda c_, n_, u, v: T3, borde=t_('T2'), jit=.03)
            ar = cKDTree(np.array(P)); EV.blanda(m, f'PlumaC{i}', lambda X_, wf=wf, ar=ar, K=K: wf(ar.query(X_)[1]/K))

# ------------------------------------------------------------------------------ ARMA: las dos dagas
def ejes_daga(l):
    """Dónde la toma la mano: puño (G_), hacia dónde sale la hoja (a, el lado del pulgar), hacia dónde mira el filo (f, los nudillos) y la cara plana (s)."""
    d, n, s = G.EJES_MANO[l]; W = S['MUNECA']*V(1 if l == 'D' else -1, 1, 1); a = uni(s); a = a if a[1] > -.2 or True else -a; f = uni(d - a*np.dot(d, a)); return W + d*.092 + n*.066, a, f, np.cross(a, f)
def hoja(L, ella):
    """(a lo largo, medio ancho del filo, medio ancho del lomo, cuánto se curva)"""
    return ((0, .040, .034, 0), (.10, .050, .038, .004), (.30, .056, .036, .010), (.52, .056, .030, .012), (.72, .048, .022, .002), (.88, .030, .010, -.022), (1.0, .001, .001, -.052)) if not ella else ((0, .026, .026, 0), (.12, .040, .040, 0), (.34, .050, .050, 0), (.52, .040, .040, 0), (.72, .036, .036, 0), (.88, .022, .022, 0), (1.0, .001, .001, 0))
def daga(m, nombre, G_, a, f, s, padre, escala=1.0):
    """Él: colmillo curvo con guarda de media luna. Ella: hoja de doble filo con la luna calada en el pomo."""
    ella = S['ella']; m.pieza(nombre, G_, padre, escala); P = lambda x, y, z=0.0: G_ + a*x + f*y + s*z; L = LARGO(); I0, I1, I2, I3 = letra('I')
    m.loft([ovalo(P(x, 0), s, f, r, r*1.18, n=10, p=2.3, fase=.5) for x, r in ((-.100, .021), (-.092, .027), (-.040, .024), (0, .026), (.045, .024), (.082, .027))], cuero(3, 1), 'Cuero', jit=.04)
    for i in range(6): x = -.075 + .028*i; cordon(m, [P(x + .010*math.sin(t), math.cos(t)*.032, math.sin(t)*.028) for t in np.linspace(0, 2*math.pi, 11)], .0062, 'T1', 'T3', 'Hilo')
    if not ella: m.loft([ovalo(P(-.112 - h, 0), s, f, r, r*1.1, n=9, p=2.1, fase=.5) for h, r in ((-.012, .022), (0, .034), (.018, .036), (.034, .020), (.040, .004))], plata, 'Metal', jit=.02); m.gema(P(-.126, .0, 0) + s*.036, s, .014, .010, W1, 'Gema', n=6); m.gema(P(-.126, .0, 0) - s*.036, -s, .014, .010, W1, 'Gema', n=6)
    else: luna(m, P(-.160, 0), s, -a, .052, ojo=False, gira=1.57); m.gema(P(-.160, 0), s, .017, .017, W1, 'Gema', n=6)
    for sg in (1, -1):                                                                                                  # la guarda: una luna acostada que abraza la hoja
        se = [];
        for i in range(9): t = i/8; g = math.radians(82*t); c = P(.105 + .085*(1 - math.cos(g)), sg*.118*math.sin(g)); w = .024*(1 - t)**.8 + .003; se.append(ovalo(c, uni(a*math.cos(g) - f*sg*math.sin(g)), s, w, w*.95, n=7, p=2.2, fase=.5))
        m.loft(se, met, 'Metal', jit=.02)
    m.gema(P(.108, 0) + s*.026, s, .022, .014, W1, 'Ojito', n=8); m.gema(P(.108, 0) - s*.026, -s, .022, .014, W1, 'Ojito', n=8); A = hoja(L, ella); K = 16; se = []
    for i in range(K + 1): u = i/K; w, b, cu = (float(np.interp(u, [q[0] for q in A], [q[j] for q in A])) for j in (1, 2, 3)); x = .118 + (L - .118 + .06)*u; y = cu*1.6 if not ella else 0; g = .0135*(1 - .75*u); se.append(np.array([P(x, y + w), P(x, y + w*.42, g), P(x, y - b*.55, g*1.05), P(x, y - b, 0), P(x, y - b*.55, -g*1.05), P(x, y + w*.42, -g)]))
    m.loft(se, lambda u, k, c, n: mz(I1, I0, .7) if k in (0, 5) else mz(I3, mz(t_('M2'), I2, .45), ac(.40 + .4*n[1] + .2*u)) if k in (1, 4) else (mz(I3, I2, ac(.5 + .5*n[1]))if not ella else mz(I1, I0, .7)), 'Metal', jit=.02, jit_p=.0)
    for w in (1, -1): m.tubo([P(.150 + (L - .28)*t, (.012*math.sin(t*2.4) if not ella else 0), w*(.0150 - .004*t)) for t in np.linspace(0, 1, 7)], [.0065*(1 - .6*t) for t in np.linspace(0, 1, 7)], W1, 'Gema', n=5, jit=0)                                 # la canal que brilla
    return P
def armas(m, E):
    for l in 'DI': G_, a, f, s = ejes_daga(l); daga(m, 'Daga' + l, G_, a, f, s, 'Mano' + l)
