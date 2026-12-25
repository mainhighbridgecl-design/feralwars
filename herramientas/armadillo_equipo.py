"""Lo que lleva Don Rodela: la lanza de torneo con punta de corona y su pendón, la rodela con la hormiga (para no olvidarse del juramento) y el juramento mismo, firmado con la pata."""
import math
import numpy as np
from armadillo_formas import *
from armadillo import LADOS, NOMBRE

LA0 = V(1.02, .780, .300)                                       # la empuñadura de la lanza; a lo largo de +y va la punta
LA_BUTT, LA_PUNTA, LA_PEND = -.600, 1.960, 1.300                # desde la empuñadura: el pomo, la punta y dónde nace el pendón
def lanza(m):
    m.pieza('Lanza', LA0, NOMBRE); q = lambda y, r, n=12: np.array([LA0 + V(r*math.cos(a), y, r*math.sin(a)) for a in (TAU*(k + .5)/n for k in range(n))]); Y_ = np.linspace(.135, 1.74, 38); R_ = [float(np.interp(y, (.135, .30, 1.74), (.050, .058, .030))) for y in Y_]
    m.loft([q(y, r) for y, r in zip(Y_, R_)], lambda u, k, c, n: mz(TU3, TU2, lim_(.5 + .6*n[0])) if ((k/12) + u*6.0) % 1 < .5 else mz(CR2, CR1, lim_(.6 + .6*n[0])), 'Cuero', jit=.025)          # franjas en espiral
    m.loft([q(y, r) for y, r in ((-.62, .022), (-.60, .046), (-.55, .056), (-.50, .046), (-.485, .030))], ORO, 'Oro', jit=.02); m.loft([q(y, r) for y, r in ((-.49, .034), (-.30, .046), (-.12, .040), (-.09, .028))], lambda u, k, c, n: TU2 if ((k/12) + u*1.6) % 1 < .5 else CR1, 'Cuero', jit=.025); cordel(m, [LA0 + Y*y for y in (-.10, .10)], .026, (VN1, VN2), 'Cuero', n=7, paso=1.1)
    m.loft([q(y, r, 18) for y, r in ((.100, .030), (.092, .150), (.104, .156), (.150, .110), (.230, .066), (.262, .056))], ACERO, 'Acero', jit=.025); p = list(q(.098, .154, 18)); ribete(m, p, .0095, cierra=True); [remache(m, LA0 + V(.118*math.cos(a), .144, .118*math.sin(a)), V(math.cos(a), .9, math.sin(a)), .011) for a in (TAU*(i + .5)/8 for i in range(8))]          # la rodela que cuida la mano
    m.loft([q(y, r) for y, r in ((1.70, .034), (1.71, .046), (1.78, .044), (1.80, .034))], ORO, 'Oro', jit=.02); m.loft([q(y, r) for y, r in ((1.78, .030), (1.82, .056), (1.862, .062), (1.866, .046), (1.83, .020))], ORO, 'Oro', jit=.02)
    for i in range(5): a = TAU*(i + .5)/5; o = V(math.cos(a), 0, math.sin(a)); m.mechon(LA0 + Y*1.852 + o*.050, uni(Y + o*.42), .112, .026, .013, OR1, OR0, arriba=o, mat='Oro', quilla=.9, perfil=((0, 1), (.4, .85), (1, .06))); bola(m, LA0 + Y*1.958 + o*.093, .0135, AC0, 'Acero', n=7)
    # pendón de dos puntas
    a = LA0 + Y*LA_PEND; [aro(m, a + Y*y, Y, .044, .009, OR1, 'Oro', n=10, n2=5) for y in (.010, .330)]; an = 'Lanza'; H = (.340, .325, .305, .280, .255, .0)
    for i in range(NPE):
        x0 = .040 + PPE*i; b = a + V(x0, .170, 0); m.pieza(f'Pendon{i}', b, an); an = f'Pendon{i}'; T = np.linspace(-.02 if i else 0, PPE, 4)
        def fila(t, i=i, x0=x0, a=a): h = float(np.interp(i + t/PPE, range(6), (.340, .322, .300, .272, .240, .205))); return [a + V(x0 + t - (0 if i < NPE - 1 else 0), .170 + h*y, 0) for y in np.linspace(-.5, .5, 7)]
        P = np.array([fila(t) for t in T])
        if i == NPE - 1: P[-1] = [p + X*(.115*abs(y)*2 - .035) for p, y in zip(P[-1], np.linspace(-.5, .5, 7))]
        N = np.tile(Z, (4, 7, 1)); pano(m, P - Z*.005, N, .010, lambda c, n, u, v: mz(TU3, TU2, .5 + .5*abs(n[2])) if abs(v - .5) < .36 else CR1, 'Tela', dorso=lambda c, n, u, v: mz(TU3, TU2, .5) if abs(v - .5) < .36 else CR1, jit=.045); [ribete(m, [P[k][s] for k in range(4)], .0065, puntas=False) for s in (0, -1)]
        if i in (1, 2):
            for z in (1, -1): f = lambda x, y, h, z=z: a + V(.040 + PPE*1.5 + x*(1), .170 + y, z*(.0055 + h)); K = [(x, y) for x, y in ([(-.075, -.06), (-.092, .055), (-.045, .008), (0, .080), (.045, .008), (.092, .055), (.075, -.06)])]; calco(m, f, K, lambda c, n: oro(c, V(0, .5, 0)), 'Oro', h=.007, borde=OR2, centro=(0, -.02)) if i == 1 else None
NPE, PPE = 5, .112
ES0, RE = V(-1.30, 1.000, .300), .385                           # la rodela: centro y radio; mira hacia +z
def es_(x, y, h=0.0): r2 = (x*x + y*y)/RE**2; return ES0 + V(x, y, .085*(1 - r2) + h)
def escudo(m):
    m.pieza('Escudo', ES0, NOMBRE); n = 30; an = lambda r, h=0.0: [es_(r*math.cos(TAU*k/n), r*math.sin(TAU*k/n), h) for k in range(n)]; fr = (.004, .22, .44, .62, .78, .90, .965)
    malla(m, np.array([an(RE*f) for f in fr]), lambda c, nn, u, v: tela()(c, nn + V(0, 0, 0)) if (int(v*4) % 2 == 0) else mz(CR2, CR1, lim_(.6 + .6*float(nn[1]))), 'Mascara', cv=True, ref=ES0 - Z*.6, jit=.03); malla(m, np.array([an(RE*f, -.022) for f in fr]), lambda c, nn, u, v: mz(M2, M0, .35 + .4*(int((c[0] + 9)/.07) % 2)), 'Barro', cv=True, ref=ES0 - Z*.6, jit=.05, dentro=True)
    ribete(m, an(RE*.975, -.008), .026, ACERO, 'Acero', n=8, cierra=True); ribete(m, an(RE*.905, .004), .0080, cierra=True); [remache(m, es_(RE*.975*math.cos(a), RE*.975*math.sin(a), .014), V(math.cos(a)*.35, math.sin(a)*.35, 1), .0135) for a in (TAU*(i + .5)/14 for i in range(14))]
    for a in (0, 90, 180, 270): t = math.radians(a); m.tubo([es_(r*math.cos(t), r*math.sin(t), .001) for r in np.linspace(.0, RE*.90, 6)], [.0075]*6, ORO, 'Oro', n=5, jit=.02)
    c = lambda x, y, h: es_(x, y - .012, h); calco(m, c, [(.205*math.cos(a), .205*math.sin(a)) for a in (TAU*i/26 for i in range(26))], lambda q, nn: VN2, 'Mascara', h=.008, borde=OR1, centro=(0, 0)); L, P_, co = hormiga_(.78); ox = lambda q: [(x, y - .025) for x, y in q]
    for q in L: calco(m, c, ox(q), lambda p, nn: oro(p, nn), 'Oro', h=.022, borde=OR2, hundido=-.004, centro=tuple(np.mean(ox(q), 0)))
    for q in P_: [m.tubo([c(s*x, y - .025, .013) for x, y in q], [.0085, .0075, .0050], ORO, 'Oro', n=5, jit=.02) for s in (1, -1)]
    [bola(m, c(s*.030, .078 - .025, .024), .0085, VN3, 'Tinta', n=7) for s in (1, -1)]; calco(m, c, ox(co), lambda p, nn: oro(p, nn), 'Oro', h=.017, borde=OR2, centro=(0, .135)); [bola(m, c(x*.78, y*.78 - .025, .016), .0095, TU1, 'Mascara', n=7) for x, y in ((-.095, .287), (0, .307), (.095, .287))]
    for x, y, g, L_ in ((.255, .150, 40, .055), (.285, .090, 55, .040), (-.250, -.190, -35, .060)): t = math.radians(g); m.tubo([es_(x + L_*k*math.cos(t), y + L_*k*math.sin(t), .002) for k in (-1, 0, 1)], [.002, .0062, .002], AC4, 'Acero', n=4, jit=.02)          # rayones
    for k in (1, -1): t = math.radians(-40*k); co_, si_ = math.cos(t), math.sin(t); calco(m, es_, [(-.232 + u*co_ - w*si_, .178 + u*si_ + w*co_) for u, w in ((-.075, -.020), (.075, -.020), (.084, 0), (.075, .020), (-.075, .020), (-.084, 0))], lambda c, n, k=k: PI0 if k > 0 else mz(PI0, PI1, .35), 'Tela', h=.007 + .005*(k > 0), borde=PI2, centro=(-.232, .178), jit=.02)          # y dos curitas en cruz
    for y in (.115, -.115): m.tubo([ES0 + V(x, y, .085*(1 - (x*x + y*y)/RE**2) - .026 - .070*(1 - (x/.13)**2)) for x in np.linspace(-.13, .13, 7)], [.016]*7, CUERO, 'Cuero', n=6, aplana=.5)

PG0 = V(-1.30, .420, .600)
def juramento(m):
    """Enrollado (Rollo) y abierto (Jura). «JURO NO COMERME A MIGA», y la firma: una pata."""
    m.pieza('Rollo', PG0, NOMBRE, .002); m.tubo([PG0 + X*x for x in (-.085, -.080, 0, .080, .085)], [.026, .030, .029, .030, .026], CR1, 'Tela', n=10); aro(m, PG0, X, .030, .0065, VN1, 'Cuero', n=10, n2=5); disco(m, PG0 + Z*.030, Z, .020, .006, VN1, 'Cuero', n=9)
    m.pieza('Jura', PG0, NOMBRE, .002); w, h = .200, .400; P = np.array([[PG0 + V(x*w, -y*h, .012*math.sin(y*5)) for x in np.linspace(-1, 1, 7)] for y in np.linspace(0, 1, 9)]); pano(m, P, np.tile(Z, (9, 7, 1)), .006, lambda c, n, u, v: mz(CR1, CR0, .5) if .04 < v < .96 else CR2, 'Tela', jit=.03)
    for y in (0, 1): m.tubo([PG0 + V(x*w, -y*h, .012*math.sin(y*5) + .004) for x in (-1.10, -1, 0, 1, 1.10)], [.010, .024, .024, .024, .010], CR1, 'Tela', n=9)
    for q in (1, -1):          # por las dos caras: así se lee venga de donde venga
        f = lambda x, y, q=q: PG0 + V(q*x, y, q*.0095 + .012*math.sin(-y/h*5)); escribe(m, lambda x, y: f(x, -.072 + y), 'JURO', .052, .036, .052, .0050, TINTA_); escribe(m, lambda x, y: f(x, -.148 + y), 'NO COMERME', .036, .024, .0345, .0038, VN1); escribe(m, lambda x, y: f(x, -.216 + y), 'A MIGA', .046, .032, .046, .0046, TINTA_)
        for x, y, a, b in ((0, -.325, .036, .028), (-.046, -.285, .013, .017), (-.016, -.266, .013, .018), (.016, -.266, .013, .018), (.046, -.285, .013, .017)): calco(m, lambda u, v, k: f(u, v) + Z*q*(k - .002), [(x + a*math.cos(t), y + b*math.sin(t)) for t in (TAU*i/10 for i in range(10))], lambda c, n: VN1, 'Tinta', h=.003, centro=(x, y))
def equipo(m): lanza(m); escudo(m); juramento(m)
