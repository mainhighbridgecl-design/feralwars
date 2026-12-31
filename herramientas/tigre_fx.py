"""Los efectos de Ocho: agua y rayo. La lluvia se le pega al golpe y sale en olas de tajo limpio; por adentro corre un rayo del mismo oro de sus rayas.

Son piezas escondidas en el modelo (escala .002) que una postura muestra con fx=dict(FxArco=dict(p=..., g=..., s=...)). Nada de estrellas ni lunas: eso es de la Pantera.

  FxArco FxGancho FxTajo FxEnso      olas en arco, en el plano x-y y con radio 1 (se ponen con arco_en), con su rayo adentro
  FxRemolino                         el agua que sube girando alrededor de él; base en el origen, alto 1
  FxSalpica0-3 FxCorona0-1           el golpe: el agua que revienta; y la que salta del piso
  FxCharco FxGota0-11 FxRaya0-9      charco de radio 1, gotas y rayas de velocidad (largo 1 hacia +x)
  FxTrueno0-7                        rayos sueltos, con ramas: largo 1 hacia +x (se ponen con truenos)
  FxZarpa                            la garra gigante de agua, abierta hacia +z, con sus cuatro tajos atrás
  FxHoja0-7                          sus rayas de oro cuando se le salen del cuerpo, encendidas: largo 1 hacia +z
  FxOcho0-7                          los ocho surcos de agua del piso, largo 1 hacia +z
  FxFirma0-9                         el ocho tailandés de un solo trazo, de cara a +z y con alto 1 (firma_en(t) dice por dónde va)
  FxFel0-1 + C, A, P                 los dos tigres de agua que corren: cuerpo, manos y patas, para que galopen (se ponen con felino_en)
  FxCaraA FxCaraB                    el tigre de la tormenta: arriba y mandíbula, con la bisagra en el origen, de cara a +z; medio ancho 1,1 (mordida(...))
"""
import math
import numpy as np
from tigre_formas import *
O_ = V(0, 0, 0); SIN_LUZ_FX = ('FxTinta', 'FxTintaB', 'FxTintaO', 'FxNegra', 'FxRayo', 'FxHalo')
def materiales_fx(m):
    # el agua: oscura al fondo, espuma casi blanca en la cresta. El rayo sí tiene luz propia
    m.material('FxTinta', (.022, .135, .27), emis=(.06, .36, .86), fuerza=.13, rug=.10); m.material('FxTintaB', (.27, .40, .50), emis=(.42, .80, 1.0), fuerza=.29, rug=.14); m.material('FxTintaO', (.008, .045, .13), emis=(.02, .14, .46), fuerza=.10, rug=.10)
    m.material('FxNegra', (.05, .04, .02), emis=(1.0, .74, .30), fuerza=1.35, rug=.3); m.material('FxRayo', (.05, .04, .02), emis=(1.0, .88, .58), fuerza=2.6, rug=.3); m.material('FxHalo', (.05, .04, .02), emis=(.42, .74, 1.0), fuerza=.62, rug=.3); m.material('FxOscuro', (.010, .014, .030), rug=.2)
def quebrada(Q, rn, k):
    """Los puntos de un rayo que sigue a Q: cada uno se corre a un lado y al otro."""
    out = []
    for i, q in enumerate(Q): out.append(q if i in (0, len(Q) - 1) else q + V(*rn.uniform(-1, 1, 3))*k*(1.0 if i % 2 else .6))
    return out
def rayo_(m, Q, r, rn, ramas=3, largo=.30):
    """Un rayo por los puntos Q, con el núcleo blanco y sus ramas."""
    n = len(Q); m.tubo(Q, [r*(.55 + .75*math.sin(math.pi*min(1, (i + .6)/n))) if i < n - 1 else r*.06 for i in range(n)], BLANCO, 'FxRayo', n=4, jit=0, jit_p=0)
    L = float(np.linalg.norm(np.asarray(Q[-1]) - np.asarray(Q[0])))
    for k in range(ramas):
        i = int(rn.integers(1, max(2, n - 2))); d = uni(np.asarray(Q[min(n - 1, i + 1)]) - np.asarray(Q[i])); o = uni(d*rn.uniform(.3, .9) + V(*rn.uniform(-1, 1, 3))*.9); l = L*largo*rn.uniform(.5, 1.0); P = quebrada([np.asarray(Q[i]) + o*l*u for u in np.linspace(0, 1, 5)], rn, l*.10); m.tubo(P, [r*.55, r*.50, r*.40, r*.26, r*.04], BLANCO, 'FxRayo', n=4, jit=0, jit_p=0)
def rayo_en(m, en, w, sem, n=17, t0=.10):
    """El rayo que corre por adentro de una ola."""
    rn = np.random.default_rng(sem + 1900); Q = []
    for i, t in enumerate(np.linspace(t0, 1.0, n)): p, la, no = en(t, rn.uniform(-.55, .45)*(1 if 0 < i < n - 1 else .1)); Q.append(p + no*w*rn.uniform(-.35, .55)*.5 + no*w*.18)
    rayo_(m, Q, w*.050, rn, 6, .10)
def _pz(m, n): m.pieza(n, O_, m.nombre, .002)
def hebra(m, en, t0, t1, c, w, gordo, mat, n=16, sem=0.0, lados=6, dz=0.0):
    """Una hebra de tinta líquida: tubo aplastado que sigue en(t, lado) -> (punto, hacia el lado, normal). c = a qué altura del brochazo va; w(t) = medio ancho."""
    S0 = []
    for i in range(n + 1):
        u = i/n; t = t0 + (t1 - t0)*u; p, la, no = en(t, c + .05*math.sin(5*t + sem)); f = min(1.0, .10 + (1 - (1 - min(1, u/.16))**2)*.95)*min(1.0, .02 + (1 - (1 - min(1, (1 - u)/.12))**2)); a = w(t)*f; S0.append(np.array([p + no*dz + la*math.cos(q)*a + no*math.sin(q)*a*gordo for q in (TAU*(k + .5)/lados for k in range(lados))]))
    m.loft(S0, BLANCO, mat, jit=0, jit_p=0)
def pincelada(m, en, w, hebras=7, sem=0, mats=('FxTintaB', 'FxTinta', 'FxTintaB', 'FxTintaO', 'FxTinta'), n=22, seco=.42, gordo=.42, gotas=12, luz=True):
    """Una pincelada de tinta viva. en(t, lado): la superficie, con t de 0 (donde empezó, ya seca) a 1 (la punta mojada) y lado de -1 a 1."""
    rn = np.random.default_rng(sem + 1300)
    for j in range(hebras):
        c = (j - (hebras - 1)/2)/max(1, hebras - 1)*2; e = abs(c); t0 = seco*rn.random()**.8*(.35 + .65*e); t1 = 1 - .10*e*rn.random() - .03*rn.random(); a = rn.uniform(.80, 1.25); hebra(m, en, t0, t1, c*.94, lambda t, a=a: w(t)/hebras*1.24*a, gordo, mats[int(rn.random()*len(mats)*.999)], n, rn.uniform(0, 6), dz=rn.uniform(-.3, .3)*w(.6)/hebras)
    if luz: hebra(m, en, .24, .985, rn.uniform(-.2, .3), lambda t: w(t)*.050, .8, 'FxTintaB', n, 1.0, 5, dz=w(.6)/hebras*.9)          # el brillo mojado
    for k in range(gotas):
        t = rn.uniform(.30, 1.0); s = rn.choice((-1, 1))*rn.uniform(1.10, 1.9); p, la, no = en(t, s); q, *_ = en(min(1.0, t + .02), s); q0, *_ = en(t - .02, s); d = uni(q - q0 + la*.5*np.sign(s)*np.linalg.norm(q - q0)); gota(m, p + no*rn.uniform(-.5, .5)*w(.6), d, w(.6)*rn.uniform(.05, .15), rn.uniform(.8, 2.4), BLANCO, ('FxTinta', 'FxTintaB')[k % 2], 6)
def _arco(a0, a1, w, incl=0.0): return lambda t, s: (lambda a: (V(math.cos(a), math.sin(a), 0)*(1 - w*s + incl*t) + Z*.0, -V(math.cos(a), math.sin(a), 0), Z))(math.radians(a0 + (a1 - a0)*t))
_ancho = lambda w, p=((0, .25, .62, .90, 1), (.35, .80, 1.0, .92, .60)): (lambda t: w*float(np.interp(t, *p)))
def salpica(m, sem, mat=('FxTintaB', 'FxTinta', 'FxTintaO')):
    """El agua que revienta con el golpe: lenguas finas que salen hacia todos lados, gotas en la punta, un aro que se abre y el rayo en el medio. De cara a +z, radio 1."""
    rn = np.random.default_rng(sem + 1500); N_ = 22; S_ = V(1, 0, 0)
    for k in range(N_):
        a = TAU*(k + rn.uniform(-.32, .32))/N_; L = rn.uniform(.52, 1.0)*(1.18 if k % 3 == 0 else .82); z = rn.uniform(-.10, .62); d = uni(V(math.cos(a), math.sin(a), z)); la = uni(np.cross(d, Z)); n = np.cross(la, d); w = rn.uniform(.030, .062); cu = V(0, -.16, -.10)*rn.uniform(.4, 1.2); p = lambda u: d*L*u + cu*u*u
        m.loft([np.array([p(u) + (la*math.cos(q)*f + n*math.sin(q)*f*.55)*w for q in (TAU*(i + .5)/6 for i in range(6))]) for u, f in ((.10, .55), (.24, 1.25), (.42, .92), (.60, .50), (.76, .26), (.86, .34), (.95, .50), (1.0, .26), (1.02, .03))], BLANCO, mat[(0, 1, 1, 2)[k % 4]], jit=0, jit_p=0)
        if k % 2: gota(m, p(1.0)*rn.uniform(1.16, 1.55) + V(0, -.05, 0), uni(d + Y*.1), w*rn.uniform(.35, .75), rn.uniform(.6, 1.8), BLANCO, mat[0] if k % 4 == 1 else mat[1], 6)
    for r, g, mt in ((.46, .020, mat[0]), (.66, .012, mat[1])):          # los aros: finos y rotos
        for a0 in np.linspace(0, TAU, 6)[:-1] + rn.uniform(0, 1): P = [V(math.cos(a)*r, math.sin(a)*r, .10 + .04*math.sin(3*a)) for a in np.linspace(a0, a0 + rn.uniform(.5, .95), 9)]; m.tubo(P, [g*math.sin(math.pi*(i + .3)/9) + .002 for i in range(9)], BLANCO, mt, n=5, jit=0)
    for k in range(6): a = TAU*(k + rn.uniform(-.3, .3))/6; d = uni(V(math.cos(a), math.sin(a), rn.uniform(.1, .7))); rayo_(m, quebrada([d*u for u in np.linspace(.03, rn.uniform(.55, 1.05), 7)], rn, .055), .016, rn, 1, .4)
    m.gema(V(0, 0, .06), Z, .115, .06, BLANCO, 'FxRayo', n=8, h2=.05, jit=0)
def corona(m, sem):
    """La tinta que salta del piso: una corona de lenguas y un aro. Radio 1; la base en el origen."""
    rn = np.random.default_rng(sem + 1600); n = 22; aro(m, Y*.02, Y, .82, .060, BLANCO, 'FxTinta', n=34, n2=6, jit=0)
    for k in range(n):
        a = TAU*(k + rn.uniform(-.25, .25))/n; o = V(math.cos(a), 0, math.sin(a)); H = rn.uniform(.26, .72); r = rn.uniform(.045, .075); S_ = V(-math.sin(a), 0, math.cos(a)); c = lambda u: o*(.80 + .42*u*H + .20*u*u) + Y*H*(u - .22*u*u)
        m.loft([np.array([c(u) + (S_*math.cos(q)*1.5*(1 - .5*u) + uni(o - Y*.3)*math.sin(q)*.7)*r*f for q in (TAU*i/6 for i in range(6))]) for u, f in ((0, 1.3), (.3, .9), (.6, .52), (.80, .62), (.93, .90), (1.0, .60), (1.04, .05))], BLANCO, ('FxTinta', 'FxTintaB', 'FxTinta', 'FxTintaO')[k % 4], jit=0, jit_p=0)
        if k % 2: gota(m, c(1.12) + Y*rn.uniform(.05, .22), uni(o*.6 + Y), r*rn.uniform(.5, .9), 1.0, BLANCO, 'FxTintaB', 6)
TRAZO8 = [(521, 513), (500, 496), (465, 490), (437, 476), (425, 443), (437, 408), (475, 392), (508, 400), (530, 430), (537, 475), (524, 525), (505, 575), (462, 591), (400, 577), (340, 515), (285, 491), (256, 506), (247, 545), (222, 572), (175, 566), (138, 538), (116, 490), (112, 447), (128, 380), (165, 345), (210, 327), (285, 317), (370, 313), (460, 297), (517, 260), (548, 196), (600, 140)]
_F8 = {}
def firma_en(t):
    """Por dónde va el pincel cuando firma: (punto, hacia dónde avanza), con t de 0 a 1. Centrado en el origen, alto 1."""
    if not _F8:
        P = [np.array([(x - 330)/480, (366 - y)/480]) for x, y in TRAZO8]; Q = []
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; m0 = (P[i + 1] - P[max(0, i - 1)])/2; m1 = (P[min(len(P) - 1, i + 2)] - P[i])/2
            for u in np.linspace(0, 1, 12, endpoint=False): u2, u3 = u*u, u**3; Q.append((2*u3 - 3*u2 + 1)*a + (u3 - 2*u2 + u)*m0 + (3*u2 - 2*u3)*b + (u3 - u2)*m1)
        Q = np.array(Q + [P[-1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); _F8['q'], _F8['d'] = Q, d/d[-1]
    f = lambda u: V(float(np.interp(u, _F8['d'], _F8['q'][:, 0])), float(np.interp(u, _F8['d'], _F8['q'][:, 1])), 0); t = min(1.0, max(0.0, t)); return f(t), uni(f(min(1, t + .012)) - f(max(0, t - .012)))
def firma(m):
    an = lambda t: .070*float(np.interp(t, (0, .03, .12, .30, .62, .86, .97, 1.0), (.30, .85, .80, 1.0, 1.25, .95, .60, .08)))
    for i in range(10):
        _pz(m, f'FxFirma{i}')
        for j, (c, a, mt) in enumerate(((-.78, .30, 'FxTintaO'), (-.36, .34, 'FxTinta'), (.05, .36, 'FxTintaB'), (.44, .34, 'FxTinta'), (.80, .28, 'FxTintaO'))):
            S0 = []
            for t in np.linspace(max(0, i/10 - .004), min(1, (i + 1)/10 + .004), 10): p, d = firma_en(t); la = np.cross(Z, d); w = an(t); r = w*a*1.15; c_ = c + .05*math.sin(17*t + 2*j); S0.append(np.array([p + la*(c_*w + r*math.cos(q)) + Z*(r*.55*math.sin(q) + .010*(1 - abs(c))) for q in (TAU*(k + .5)/6 for k in range(6))]))
            m.loft(S0, BLANCO, mt, jit=0, jit_p=0)
        if i in (2, 5, 7, 9): p, d = firma_en((i + .6)/10); la = np.cross(Z, d); gota(m, p + la*.12*(1 if i % 2 else -1), uni(d + la*.4), .022, 1.6, BLANCO, 'FxTintaB', 6); gota(m, p - la*.15*(1 if i % 2 else -1) - d*.05, uni(d - la), .014, 1.2, BLANCO, 'FxTinta', 6)
def zarpa(m):
    """El zarpazo gigante: su propio brazo sigue en tinta. Desde el origen (donde está su mano) sale un brochazo gordo que sube, engorda y baja, y termina en una pata de tigre enorme, apoyada, con cuatro garras clavadas y sus rayas negras. Va hacia +z y mide 1."""
    _pz(m, 'FxZarpa'); T_ = lambda K, mt, ta=(True, True): m.loft(K, BLANCO, mt, ta, jit=0, jit_p=0)
    eje = lambda t: V(.03*math.sin(math.pi*t), .150*max(0.0, math.sin(math.pi*t))**.9 + .078*t, .70*t); dire_ = lambda t: uni(eje(min(1, t + .02)) - eje(max(0, t - .02))); W = lambda t: float(np.interp(t, (0, .12, .40, .72, .90, 1.0), (.030, .062, .104, .122, .116, .108)))
    def an(t, k=1.0, n=16): d = dire_(t); la = uni(np.cross(Y, d)); up = np.cross(d, la); return np.array([eje(t) + (la*math.cos(a) + up*math.sin(a))*W(t)*k for a in (TAU*q/n for q in range(n))])
    T_([an(t, .90) for t in np.linspace(0, 1.0, 20)], 'FxTintaO'); rn = np.random.default_rng(4)
    for k in range(17):          # las hebras del brochazo, casi derechas, alrededor del brazo
        a0 = TAU*k/17; gi = rn.uniform(-.35, .35); en = lambda t, s, a0=a0, gi=gi: (lambda d: (lambda la: (lambda up, a: (eje(t) + (la*math.cos(a) + up*math.sin(a))*W(t)*.96, uni(-la*math.sin(a) + up*math.cos(a)), la*math.cos(a) + up*math.sin(a)))(np.cross(d, la), a0 + gi*t))(uni(np.cross(Y, d))))(dire_(t)); hebra(m, en, .01 + .22*rn.random()*(k % 2), 1.0, 0, lambda t: W(t)*.225, .55, ('FxTinta', 'FxTintaB', 'FxTinta', 'FxTinta', 'FxTintaB')[k % 5], 18, 0, 6)
    c = V(0, .050, .76); q = lambda z, a, b, y: ovalo(c + V(0, y, z), X, Y, a, b, b*.80, n=18, p=2.4); T_([q(z, a, b, y) for z, a, b, y in ((-.16, .108, .104, .030), (-.09, .150, .112, .022), (.0, .188, .112, .008), (.08, .200, .100, -.004), (.14, .180, .080, -.014), (.18, .11, .046, -.020))], 'FxTinta')          # la pata
    for k, (x, a_) in enumerate(((-.176, -24), (-.062, -8), (.062, 8), (.176, 24))):
        d = uni(V(math.sin(math.radians(a_)), 0, math.cos(math.radians(a_)))); la = uni(np.cross(Y, d)); b = c + V(x, -.018, .135 - 1.2*x*x)
        T_([ovalo(p, la, uni(np.cross(t, la)), r*1.02, r*.94, n=14, p=2.3) for p, t, r in ((b - d*.08, d, .050), (b - d*.03, d, .078), (b + d*.03, d, .086), (b + d*.08 - Y*.008, uni(d - Y*.25), .078), (b + d*.115 - Y*.020, uni(d - Y*.5), .056), (b + d*.135 - Y*.032, uni(d - Y*.8), .022))], ('FxTinta', 'FxTintaB', 'FxTintaB', 'FxTinta')[k])
        m.mechon(b + d*.100 + Y*.022, uni(d + Y*.30), .190, .0330, .0320, BLANCO, BLANCO, arriba=Y, dobla=V(0, -.92, 0), mat='FxTintaB', perfil=((0, .85), (.22, 1), (.55, .76), (.82, .38), (1, 0)), jit=0, jit_p=0)          # la garra, curva hacia el piso
        en = lambda t, s, b=b, d=d, la=la: (b + d*(.10 - .46*(1 - t)) + Y*(.095 + .30*(1 - t)**1.5) + la*s*.018 + X*x*.5*(1 - t), la, Y); pincelada(m, en, _ancho(.022, ((0, .4, .85, 1), (.25, .8, 1.0, .7))), 3, 90 + k, n=14, seco=.5, gotas=4, luz=False)
    for k, t in enumerate((.30, .42, .54, .66, .78, .90)):          # sus rayas, también en tinta: entran por los dos lados y casi se tocan arriba
        d = dire_(t); la = uni(np.cross(Y, d)); up = np.cross(d, la); w = W(t)*.085
        for s_ in (1, -1): Q = [eje(t) + d*(.030*math.sin(2.6*u + k) - .02*u) + (la*s_*math.cos(a) + up*math.sin(a))*W(t)*1.055 for u, a in zip(np.linspace(0, 1, 10), np.radians(np.linspace(-28, 80, 10)))]; Q = quebrada(Q, np.random.default_rng(k*3 + s_ + 5), W(t)*.10); m.tubo(Q, [w*float(np.interp(u, (0, .35, .75, 1), (.10, 1.0, .72, .06))) for u in np.linspace(0, 1, 10)], NG1, 'FxNegra', n=6, jit=0)
    for z, rx, ry, y in ((-.02, .182, .118, .012), (.075, .190, .104, -.002)):
        for s_ in (1, -1): Q = [c + V(s_*math.cos(a)*rx, y + math.sin(a)*ry, z + .012*math.sin(3*a)) for a in np.radians(np.linspace(10, 80, 8))]; m.tubo(Q, [.018*float(np.interp(u, (0, .35, .75, 1), (.10, 1.0, .72, .06))) for u in np.linspace(0, 1, 8)], NG1, 'FxNegra', n=6, jit=0)
    rn = np.random.default_rng(9); [gota(m, c + V(rn.uniform(-.30, .30), rn.uniform(.0, .30), rn.uniform(-.35, .25)), V(rn.uniform(-.4, .4), rn.uniform(.1, .7), -1), rn.uniform(.008, .022), rn.uniform(.8, 2.0), BLANCO, ('FxTinta', 'FxTintaB')[k % 2], 6) for k in range(20)]
def felino(m, i):
    """Un tigre de agua, corriendo: la ola que lleva adentro empuja hacia adelante y las rayas son rayo. Mira a +z, mide 1 y pisa el origen. Tres piezas: el cuerpo, las manos (colgadas del hombro) y las patas (de la cadera)."""
    rn = np.random.default_rng(i + 700); s0 = 1 if i else -1; T_ = lambda K, mt, ta=(True, True): m.loft(K, BLANCO, mt, ta, jit=0, jit_p=0)
    SE = ((-.47, .500, .040, .050), (-.42, .505, .098, .112), (-.28, .500, .122, .148), (-.08, .470, .106, .126), (.10, .490, .124, .152), (.24, .525, .122, .160), (.34, .570, .094, .124), (.43, .605, .076, .094)); zs = [q[0] for q in SE]; f_ = lambda z, k: float(np.interp(z, zs, [q[k] for q in SE]))
    _pz(m, f'FxFel{i}C'); T_([ovalo(V(0, y, z), X, Y, a, b, n=14, p=2.3) for z, y, a, b in SE], 'FxTintaO')
    for k in range(19):          # las hebras del lomo y de los costados
        a0 = TAU*k/19; gi = rn.uniform(-.5, .5); w0 = .026*rn.uniform(.75, 1.35); en = lambda t, s, a0=a0, gi=gi: (lambda z, a: (V(math.cos(a)*f_(z, 2), f_(z, 1) + math.sin(a)*f_(z, 3), z), V(-math.sin(a), math.cos(a), 0), V(math.cos(a), math.sin(a), 0)))(-.46 + .89*t, a0 + gi*(t - .5)); hebra(m, en, .02 + .20*rn.random(), 1.0 - .12*rn.random(), 0, lambda t, w=w0: w, .55, ('FxTinta', 'FxTinta', 'FxTintaB', 'FxTinta', 'FxTintaO')[k % 5], 16, 0, 6)
    cab = lambda z, y, a, b: ovalo(V(0, y, z), X, Y, a, b, n=14, p=2.5); T_([cab(*q) for q in ((.37, .610, .080, .092), (.42, .640, .134, .120), (.48, .650, .146, .126), (.535, .642, .134, .112), (.570, .620, .100, .084), (.600, .604, .084, .064), (.645, .596, .078, .058), (.662, .594, .046, .034))], 'FxTinta'); T_([cab(*q) for q in ((.49, .550, .088, .030), (.56, .522, .072, .027), (.622, .500, .058, .023), (.640, .497, .026, .012))], 'FxTinta')          # la cabeza de gato grande y la quijada, abierta
    m.gema(V(0, .616, .662), uni(V(0, .5, 1)), .026, .010, BLANCO, 'FxTintaO', n=8, h2=.008, jit=0)
    for s in (1, -1):
        m.tubo([V(s*.034, .652, .586), V(s*.064, .668, .580), V(s*.100, .690, .552)], [.006, .017, .004], BLANCO, 'FxRayo', n=6, jit=0); m.tubo([V(s*.018, .668, .600), V(s*.062, .698, .588), V(s*.116, .722, .544)], [.010, .018, .006], BLANCO, 'FxTintaO', n=6, jit=0)          # el ojo, de lado, y su ceja
        m.mechon(V(s*.100, .735, .452), uni(V(s*.42, 1, -.12)), .088, .052, .026, BLANCO, BLANCO, arriba=Z, mat='FxTinta', perfil=((0, 1), (.45, .95), (.8, .6), (1, .15)), jit=0, jit_p=0); m.mechon(V(s*.102, .742, .470), uni(V(s*.42, 1, -.10)), .058, .030, .010, BLANCO, BLANCO, arriba=Z, mat='FxTintaB', perfil=((0, 1), (.5, .9), (1, .1)), jit=0, jit_p=0)
        m.mechon(V(s*.046, .570, .640), uni(V(0, -1, .10)), .086, .016, .015, BLANCO, BLANCO, arriba=Z, mat='FxTintaB', perfil=((0, 1), (.5, .7), (1, .05)), jit=0, jit_p=0); m.mechon(V(s*.034, .512, .628), Y, .040, .010, .010, BLANCO, BLANCO, arriba=Z, mat='FxTintaB', perfil=((0, 1), (1, .05)), jit=0, jit_p=0); m.gema(V(s*.040, .592, .655), uni(V(s*.4, 0, 1)), .034, .012, BLANCO, 'FxTintaB', n=8, h2=.012, jit=0)
        for k in range(12):          # las patillas: espuma corta, abierta hacia los lados y hacia atrás
            f = k//6; a = math.radians(-78 + 27*(k % 6) + 13*f); b = V(s*abs(math.cos(a))*(.118 + .010*f), .636 + math.sin(a)*(.112 + .010*f), .470 - .060*f); d = uni(V(s*math.cos(a)*1.1, math.sin(a)*1.0, -.75 - .45*f)); m.mechon(b, d, (.090 + .035*f)*rn.uniform(.85, 1.2), .030, .015, BLANCO, BLANCO, arriba=uni(V(s*math.cos(a), math.sin(a), 0)), mat=('FxTintaB', 'FxTinta')[(k + f) % 2], perfil=((0, .8), (.35, 1), (.75, .55), (1, .04)), jit=0, jit_p=0)
    for k in range(5): m.mechon(V(0, .745 - .035*k, .42 - .085*k), uni(V(.10*(-1)**k, .55, -1)), .13, .030, .016, BLANCO, BLANCO, arriba=Y, mat=('FxTintaB', 'FxTinta')[k % 2], perfil=((0, .8), (.3, 1), (1, .04)), jit=0, jit_p=0)          # el lomo se le eriza
    for k, z in enumerate((-.38, -.31, -.215, -.12, -.02, .075, .17, .265)):          # las rayas: unas bajan del lomo, otras suben de la panza, y ninguna da la vuelta entera
        for s in (1, -1):
            for a0, a1, w in (((86, 86 - 74 - 22*((k + (s > 0)) % 2), .0125),) if (k + (s > 0)) % 3 else ((84, 34, .0115), (-34, 6, .0095))):
                Q = [V(s*math.cos(a)*(f_(z + dz, 2) + .018), f_(z, 1) + math.sin(a)*(f_(z + dz, 3) + .018), z + dz) for a, dz in zip(np.radians(np.linspace(a0, a1, 9)), np.linspace(-.030, .034, 9))]; Q = quebrada(Q, np.random.default_rng(k*5 + s + 9*i + 1), .015); m.tubo(Q, [w*float(np.interp(u, (0, .30, .70, 1), (.55, 1.0, .62, .05))) for u in np.linspace(0, 1, 9)], BLANCO, 'FxRayo', n=5, jit=0)
    P = [V(0, .56, -.45), V(s0*.03, .66, -.60), V(s0*.05, .70, -.78), V(s0*.02, .66, -.96), V(-s0*.05, .68, -1.12)]; Q = [q for q, _ in camino(P, 15)]; m.tubo(Q, [.032*float(np.interp(u, (0, .5, .85, 1), (1.0, .8, .9, .15))) for u in np.linspace(0, 1, 15)], BLANCO, 'FxTinta', n=8, jit=0); m.tubo([q + Y*.022 for q in Q[1:]], [.012*math.sin(math.pi*(k + .5)/14) + .002 for k in range(14)], BLANCO, 'FxTintaB', n=5, jit=0); [aro(m, Q[k], uni(Q[k + 1] - Q[k - 1]), .031, .007, BLANCO, 'FxRayo', n=10, n2=4, jit=0) for k in (4, 7, 10)]
    for k in range(12): gota(m, V(rn.uniform(-.16, .16), rn.uniform(.45, .80), rn.uniform(-1.0, -.2)), V(rn.uniform(-.2, .2), rn.uniform(-.1, .4), -1), rn.uniform(.008, .020), rn.uniform(1.0, 2.4), BLANCO, ('FxTintaB', 'FxTinta')[k % 2], 6)
    for n, x0, R_, J in (('A', .088, (.074, .050, .034, .046), ((0, 0, 0), (0, -.20, -.045), (0, -.38, .005), (0, -.455, .045))), ('P', .082, (.100, .062, .032, .044), ((0, 0, 0), (0, -.20, .075), (0, -.36, -.070), (0, -.455, .010)))):
        _pz(m, f'FxFel{i}{n}')
        for s in (1, -1):
            g = giro(x=s*s0*13); Q = [g @ V(s*x0, *q[1:]) for q in J]; Q5 = [q for q, _ in camino(Q, 9)]; r = [float(np.interp(u, (0, .36, .76, 1), R_)) for u in np.linspace(0, 1, 9)]; m.tubo(Q5, r, BLANCO, 'FxTintaO', n=9, jit=0); [m.tubo([q + g @ V(math.cos(a)*w*.75, 0, math.sin(a)*w*.75) for q, w in zip(Q5, r)], [w*.40*math.sin(math.pi*min(1, (j + .8)/9)) + .002 for j, w in enumerate(r)], BLANCO, ('FxTinta', 'FxTintaB', 'FxTinta')[k % 3], n=5, jit=0) for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]
            pa = Q5[-1]; T_([ovalo(pa + V(0, y, z), X, Y, a, b, n=10) for z, y, a, b in ((-.05, .0, .034, .034), (.0, -.006, .052, .040), (.05, -.012, .050, .032), (.075, -.018, .026, .016))], 'FxTintaB'); [m.mechon(pa + V(dx, -.018, .062), uni(V(dx*2, -.35, 1)), .045, .009, .008, BLANCO, BLANCO, arriba=Y, mat='FxRayo', perfil=((0, 1), (.6, .6), (1, .03)), jit=0, jit_p=0) for dx in (-.028, 0, .028)]
            for t in (.22, .42): q = Q5[int(t*8)]; aro(m, q, uni(Q5[int(t*8) + 1] - q), float(np.interp(t, (0, .36, .76, 1), R_))*1.02, .0065, BLANCO, 'FxRayo', n=9, n2=4, jit=0)
def felino_en(i, p, yaw, u, s, ladea=0.0, sube_=0.0):
    """El tigre de agua i en p, mirando hacia yaw, en el momento u de su galope (0 a 1), de tamaño s."""
    a, b = math.sin(TAU*u), math.cos(TAU*u); R_ = giro(y=yaw) @ giro(z=ladea) @ giro(x=9*b - sube_); c = np.asarray(p, float) + Y*s*(.03 + .10*max(0.0, a)); s = max(.002, s)
    return {f'FxFel{i}C': dict(p=c, g=R_, s=s), f'FxFel{i}A': dict(p=c + R_ @ V(0, .47, .25)*s, g=R_ @ giro(x=-(14 + 56*a)), s=s), f'FxFel{i}P': dict(p=c + R_ @ V(0, .47, -.32)*s, g=R_ @ giro(x=10 + 52*a), s=s)}
BIS = V(0, -.42, -.30)          # la bisagra de la mandíbula, en las medidas del mural
def _bulto(x, y): return .74*(1 - (x/1.22)**2) - .10 - .16*max(0.0, y - .35)**2 + .40*math.exp(-(x*x/.15 + (y + .50)**2/.12)) - .10*math.exp(-((abs(x) - .385)**2/.035 + (y + .01)**2/.020))
def cara_mural():
    """Los trazos de la cara, en medias caras: x de 0 a 1 hacia un lado (el otro es el espejo), y = 0 en los ojos. [(recorrido, medio ancho)]"""
    return [([(.085, .10), (.27, .295), (.58, .335)], .062), ([(.095, .33), (.30, .535), (.64, .545)], .064), ([(.085, .58), (.27, .80), (.58, .79)], .062), ([(.15, .98), (.30, 1.10), (.50, 1.06)], .044),          # frente
            ([(.06, -.115), (.18, .005), (.36, .100), (.54, .125), (.72, .115)], .040), ([(.06, -.115), (.22, -.145), (.40, -.120), (.56, -.030), (.72, .115)], .020), ([(.16, -.235), (.36, -.225), (.56, -.120)], .026),          # ojo
            ([(.105, -.12), (.070, -.28), (.115, -.43)], .023), ([(1.00, .30), (.82, .22), (.68, .27)], .040), ([(1.10, .06), (.90, -.02), (.75, .03)], .046), ([(1.12, -.18), (.90, -.25), (.70, -.17)], .050), ([(1.06, -.44), (.84, -.49), (.64, -.38)], .048), ([(.94, -.68), (.76, -.71), (.58, -.58)], .042), ([(.76, -.90), (.62, -.90), (.48, -.76)], .034),          # mejillas
            ([(.0, -.585), (.10, -.645), (.25, -.62), (.36, -.52)], .017), ([(.0, -.60), (.07, -.74), (.23, -.82), (.42, -.73)], .024), ([(.05, -1.10), (.16, -1.16), (.29, -1.06)], .030), ([(.02, -1.24), (.10, -1.33), (.20, -1.28)], .024),          # boca y barba
            ([(.58, 1.00), (.70, 1.34), (.92, 1.26), (.98, .92)], .038), ([(.72, 1.06), (.79, 1.18), (.86, 1.04)], .026), ([(1.16, .58), (1.04, .50), (.92, .56)], .036), ([(1.26, .30), (1.18, .22), (1.08, .26)], .028)]          # orejas y melena
def cara_tinta(m):
    """La misma cara que está pintada en el muro, ahora con bulto y viva: los trazos, los ojos, los sables y la lengua."""
    def su(x, y, h=0.0):
        e = .01; p = V(x, y, _bulto(x, y)); n = uni(np.cross(V(e, 0, _bulto(x + e, y) - p[2]), V(0, e, _bulto(x, y + e) - p[2]))); return p + n*h - BIS, n
    def trazo_(P, w, sem, he=5, h=.03, baja=0.0):
        Q = por(P, 40)
        def en(t, s):
            t = min(1.0, max(0.0, t)); k = t*39; i = min(38, int(k)); a, b = np.asarray(Q[i]), np.asarray(Q[i + 1]); q = a + (b - a)*(k - i); d = uni(np.array([*(b - a), 0.0])); la = np.array([-d[1], d[0]]); q = q + la*w*s*.9; p, n = su(q[0], q[1], h); p2, _ = su(q[0] + la[0]*.02, q[1] + la[1]*.02, h); return p + Y*baja, uni(p2 - p), n
        pincelada(m, en, _ancho(w, ((0, .12, .5, .85, 1), (.45, 1.0, 1.05, .85, .40))), he, sem, n=13, seco=.10, gordo=.62, gotas=3 if w > .03 else 0, luz=w > .036)
    L = cara_mural(); abajo = {13, 15, 16, 17}
    _pz(m, 'FxCaraA')
    for i, (P, w) in enumerate(L):
        if i in abajo: continue
        for s in (1, -1): trazo_([(s*x, y) for x, y in P], w, 100 + 4*i + (s > 0), 5 if w > .03 else 3)
    for s in (1, -1):
        c, n = su(s*.385, -.012, .02); m.gema(c, n, .155, .02, BLANCO, 'FxTintaO', n=18, h2=.05, jit=0); m.gema(c + n*.045, n, .122, .02, BLANCO, 'FxNegra', n=18, h2=.035, jit=0); m.gema(c + n*.066, n, .080, .02, BLANCO, 'FxRayo', n=16, h2=.025, jit=0); m.gema(c + n*.096, n, .030, .012, BLANCO, 'FxOscuro', n=12, h2=.016, jit=0, aplana=3.2)
        for (x, y, L_, r, cu) in ((.185, -.60, .66, .082, .22), (.335, -.60, .22, .044, .05), (.075, -.63, .13, .034, .02)):          # sables y dientes
            b, n = su(s*x, y, -.02); Q = [b + V(0, -L_*t, cu*math.sin(1.3*t) - cu*.9*t*t) for t in np.linspace(0, 1, 9)]; m.loft([ovalo(q, X, uni(np.cross(X, uni(Q[min(8, k + 1)] - Q[max(0, k - 1)]))), rr, rr*1.15, n=9) for k, (q, rr) in enumerate((q, r*float(np.interp(t, (0, .15, .55, .85, 1), (.85, 1.0, .72, .36, .03)))) for q, t in zip(Q, np.linspace(0, 1, 9)))], BLANCO, 'FxTintaB', jit=0, jit_p=0)
        for q0, q1, q2 in (((.36, -.50), (.86, -.46), (1.44, -.26)), ((.38, -.56), (.90, -.62), (1.50, -.58))): a, b, c_2 = (su(s*q[0], q[1], .03)[0] for q in (q0, q1, q2)); m.tubo([a, a + (b - a)*.5 + Z*.05, b + Z*.10, c_2 + Z*.05], [.014, .016, .011, .002], BLANCO, 'FxTintaB', n=5, jit=0)
    c, n = su(0, -.455, .02); m.gema(c, n, .165, .05, BLANCO, 'FxTinta', n=12, h2=.05, jit=0, aplana=.70); m.gema(c + Y*.030 + n*.05, uni(n + Y*.4), .080, .02, BLANCO, 'FxTintaB', n=10, h2=.012, jit=0, aplana=.5)
    _pz(m, 'FxCaraB')
    for i in sorted(abajo):
        P, w = L[i]; k = 1.25
        for s in (1, -1): trazo_([(s*x, y) for x, y in P], w*k, 200 + 4*i + (s > 0), 4)
    for s in (1, -1): trazo_([(s*1.02, -.40), (s*.90, -.70), (s*.68, -.94), (s*.40, -1.12), (s*.06, -1.20)], .062, 260 + (s > 0), 6); trazo_([(s*.90, -.46), (s*.74, -.70), (s*.54, -.84)], .040, 270 + (s > 0), 4)          # la quijada
    m.tubo([su(x, -.74 - .10*(1 - (x/.45)**2), .0)[0] for x in np.linspace(-.46, .46, 13)], [.050]*13, BLANCO, 'FxTinta', n=7, jit=0)
    for s in (1, -1):
        for (x, y, L_, r) in ((.265, -.80, .30, .056), (.13, -.86, .13, .032)):
            b, n = su(s*x, y, -.03); Q = [b + V(-s*.03*t, L_*t, .04*math.sin(2*t)) for t in np.linspace(0, 1, 7)]; m.loft([ovalo(q, X, Z, rr, rr, n=8) for q, rr in ((q, r*float(np.interp(t, (0, .2, .7, 1), (.9, 1.0, .55, .03)))) for q, t in zip(Q, np.linspace(0, 1, 7)))], BLANCO, 'FxTintaB', jit=0, jit_p=0)
    le = lambda t, s: (V(s*.20*(1 - .25*t), -.40 - .02*math.cos(2.4*t) - .06*(1 - s*s)*0, -.10 + .86*t) + V(0, .05*abs(s), 0) - V(0, 0, 0), X, Y); pincelada(m, le, _ancho(.20, ((0, .3, .8, 1), (.8, 1.0, .95, .55))), 6, 300, mats=('FxMag',), n=12, seco=.0, gordo=.5, gotas=0, luz=False)
def mordida(p, s, abre, g=(0, 0, 0)):
    """La cara de tinta con la bisagra en p, de tamaño s y la boca abierta «abre» grados."""
    R0 = giro(*g); return dict(FxCaraA=dict(p=p, g=R0 @ giro(x=-abre*.40), s=s), FxCaraB=dict(p=p, g=R0 @ giro(x=abre*.60), s=s))
def raya_viva(p, ancho, alto, inclina=0.0, hacia=(0, 0, 1), fondo=.55):
    """La raya que vuela: una medialuna acostada con la panza hacia adelante. p = la parte de más adelante."""
    p = np.asarray(p, float); d = uni(V(*hacia)); la = uni(np.cross(Y, d)); a = math.radians(inclina); la = la*math.cos(a) + Y*math.sin(a); o = arco_entre('FxTajo', p + la*ancho - d*fondo*ancho, p - la*ancho - d*fondo*ancho, d); q = o['FxTajo']; q['s'] = np.array([1, 1, alto])*np.asarray(q['s'], float); return o
def hoja(m, i):
    """Una de sus ocho rayas, suelta: la misma raya quebrada que lleva en la piel, encendida. Largo 1 hacia +z, el lomo hacia +y."""
    _pz(m, f'FxHoja{i}'); s_ = 1 if i % 2 else -1; rn = np.random.default_rng(i + 50); R_ = [(0, -.5), (.085*s_, -.10), (-.045*s_, .5)]; PZ_ = [raya_tigre(R_, .066, sem=300 + i, ramas=3), raya_tigre(R_, .066, sem=300 + i, ramas=0, vena=.46)]
    f = lambda x, y, h=0.0: V(x, h + .05*math.cos(3*y), y); g = lambda x, y, h=0.0: V(x, .05*math.cos(3*y) - h, y)
    for q, (C_s, mt, h) in enumerate(((PZ_[0], 'FxNegra', .012), (PZ_[1], 'FxRayo', .030))): [(mancha(m, f, C, BLANCO, mt, h, jit=0), mancha(m, g, C, BLANCO, mt, h, jit=0)) for C in C_s]
    [gota(m, V(rn.uniform(-.16, .16), rn.uniform(-.06, .06), z), -Z, rn.uniform(.008, .018), 1.8, BLANCO, 'FxTintaB', 6) for z in (-.42, -.2, .05, .25)]
def piezas(m):
    materiales_fx(m)
    _pz(m, 'FxArco'); pincelada(m, _arco(-168, 30, .165), _ancho(.165), 9, 1, n=34, gotas=20); rayo_en(m, _arco(-168, 30, .165), .165, 1, 21)
    _pz(m, 'FxGancho'); pincelada(m, _arco(-126, 84, .150), _ancho(.150), 8, 2, n=34, gotas=20); rayo_en(m, _arco(-126, 84, .150), .150, 2, 21)
    _pz(m, 'FxTajo'); pincelada(m, _arco(-62, 34, .120), _ancho(.120), 7, 3, n=20, gotas=12, seco=.55); rayo_en(m, _arco(-62, 34, .120), .120, 3, 13)
    _pz(m, 'FxEnso'); pincelada(m, _arco(-262, 72, .085), _ancho(.085, ((0, .06, .3, .8, 1), (.7, 1.0, .85, .8, .5))), 8, 4, n=60, gotas=30, seco=.10)
    _pz(m, 'FxRemolino'); re = lambda t, s: (lambda a, r, y: (V(math.cos(a)*r, y + s*.060, math.sin(a)*r), Y, V(math.cos(a), 0, math.sin(a))))(TAU*(2.35*t) - .6, .56 - .26*t, .02 + .95*t**1.1); pincelada(m, re, _ancho(.060, ((0, .12, .4, .7, 1), (.6, 1.0, .72, .80, .35))), 6, 5, n=70, gotas=34, seco=.16)
    for i in range(4): _pz(m, f'FxSalpica{i}'); salpica(m, i, ('FxTintaB', 'FxTinta', 'FxTintaO'))
    for i in range(2): _pz(m, f'FxCorona{i}'); corona(m, i)
    _pz(m, 'FxCharco'); f = lambda x, y, h=0.0: V(x, .004 + h, -y); [mancha(m, f, [(r*(1 + .13*math.sin(3*a + g) + .10*math.sin(5*a + 2*g) + .05*math.sin(9*a))*math.cos(a), r*(1 + .13*math.sin(3*a + g) + .10*math.sin(5*a + 2*g) + .05*math.sin(9*a))*math.sin(a)) for a in (TAU*k/44 for k in range(44))], BLANCO, mt, h, jit=0) for r, g, mt, h in ((.88, .4, 'FxTintaO', .003), (.80, .5, 'FxTinta', .008), (.42, 1.6, 'FxTintaB', .012))]; [mancha(m, f, [(math.cos(b)*d + q*math.cos(a), math.sin(b)*d + q*math.sin(a)) for a in (TAU*k/9 for k in range(9))], BLANCO, 'FxTinta', .006, jit=0) for b, d, q in ((.3, 1.12, .07), (1.4, 1.06, .05), (2.6, 1.15, .08), (3.9, 1.10, .06), (5.0, 1.18, .05), (5.7, 1.05, .04))]
    for i in range(12): _pz(m, f'FxGota{i}'); gota(m, O_, X, .5, .8 + .5*(i % 3), BLANCO, ('FxTinta', 'FxTintaB', 'FxTinta')[i % 3], 7)
    for i in range(10): _pz(m, f'FxRaya{i}'); pincelada(m, lambda t, s: (V(1 - t, s*.5, 0), Y, Z), _ancho(.5), 3, 60 + i, n=8, gotas=0, seco=.5, gordo=.5, luz=False)
    zarpa(m); cara_tinta(m); [hoja(m, i) for i in range(8)]; [felino(m, i) for i in range(2)]
    for i in range(8): _pz(m, f'FxTrueno{i}'); rn = np.random.default_rng(2100 + i); rayo_(m, quebrada([V(u, 0, 0) for u in np.linspace(0, 1, 11)], rn, .045), .0105, rn, 5, .34)
    firma(m)
    for i in range(8): _pz(m, f'FxOcho{i}'); fo = lambda t, s: (V(s*.085, .012, .10 + .90*t), X, Y); pincelada(m, fo, _ancho(.085, ((0, .1, .7, 1), (.5, 1.0, .85, .3))), 6, 80 + i, n=16, gotas=5, seco=.12, gordo=.22)

# ------------------------------------------------------------------------------ cómo se ponen en una postura
PUNTA = dict(FxArco=30.0, FxGancho=84.0, FxTajo=34.0, FxEnso=72.0)
def arco_en(que, centro, punta, trae, r=None):
    """Pone un arco de modo que su punta caiga justo en «punta» y el resto venga desde el lado «trae» (una dirección)."""
    c, p = np.asarray(centro, float), np.asarray(punta, float); t = uni(p - c); b = np.asarray(trae, float); b = uni(b - t*np.dot(b, t)); a = math.radians(PUNTA[que]); l1 = V(math.cos(a), math.sin(a), 0); l2 = V(math.sin(a), -math.cos(a), 0); A = np.column_stack([l1, l2, np.cross(l1, l2)]); B = np.column_stack([t, b, np.cross(t, b)])
    return {que: dict(p=c, g=B @ A.T, s=float(np.linalg.norm(p - c)) if r is None else r)}
TRAMO = dict(FxArco=198.0, FxGancho=210.0, FxTajo=96.0, FxEnso=334.0)
def arco_entre(que, p0, p1, hacia):
    """La pincelada que parte en p0 y termina, mojada, en p1, comba hacia «hacia»."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); u = uni(p1 - p0); h = np.asarray(hacia, float); h = uni(h - u*np.dot(h, u)); g = math.radians(TRAMO[que]); r = float(np.linalg.norm(p1 - p0))/(2*math.sin(g/2)); c = (p0 + p1)/2 - h*r*math.cos(g/2); t = uni(p1 - c); b = (p0 - c) - t*np.dot(p0 - c, t); return arco_en(que, c, p1, b*math.copysign(1, math.sin(g)))
def _hacia(d, arriba=Y):
    """Giro que lleva +z hacia d."""
    d = uni(V(*d)); x = np.cross(arriba, d); x = uni(x) if np.linalg.norm(x) > 1e-3 else X; return np.column_stack([x, np.cross(d, x), d])
def golpe(i, p, s=.5, d=(0, 0, 1)): return {f'FxSalpica{i}': dict(p=p, g=_hacia(d), s=s)}
def rayas(P, desde=0):
    """[(desde dónde, hacia dónde, largo, grosor)]"""
    out = {}
    for i, (p, d, l, w) in enumerate(P): d = uni(V(*d)); y = uni(np.cross(d, V(.01, .02, 1))); out[f'FxRaya{(desde + i) % 10}'] = dict(p=p, g=np.column_stack([d, y, np.cross(d, y)]), s=(l, w, w))
    return out
def truenos(P, desde=0, gordo=1.0):
    """[(desde, hasta)] o [(desde, hasta, grosor)]: rayos sueltos."""
    out = {}
    for i, q in enumerate(P): p0, p1 = np.asarray(q[0], float), np.asarray(q[1], float); L = float(np.linalg.norm(p1 - p0)); d = (p1 - p0)/L; y = uni(np.cross(d, V(.01, .02, 1))); w = (q[2] if len(q) > 2 else 1.0)*gordo; out[f'FxTrueno{(desde + i) % 8}'] = dict(p=p0, g=np.column_stack([d, y, np.cross(d, y)]), s=(L, L**.5*w, L**.5*w))
    return out
def gotas(P, desde=0):
    """[(posición, hacia dónde va, tamaño)]"""
    out = {}
    for i, (p, d, s) in enumerate(P): d = uni(V(*d)); y = uni(np.cross(d, V(.01, .02, 1))); out[f'FxGota{(desde + i) % 12}'] = dict(p=p, g=np.column_stack([d, y, np.cross(d, y)]), s=s)
    return out
def hojas(P, cara=Z): return {f'FxHoja{i}': dict(p=p, g=_hacia(d, cara), s=s) for i, (p, d, s) in enumerate(P)}          # cara: hacia dónde muestran el lomo

def firmado(t, p, g, s, k=1.0):
    """La firma dibujada hasta t (0 a 1), en p. k: cuánto queda (1 entera, 0 nada)."""
    return {f'FxFirma{i}': dict(p=p, g=g, s=max(.002, s*k)) for i in range(10) if t >= (i + .5)/10 and k > .01}
