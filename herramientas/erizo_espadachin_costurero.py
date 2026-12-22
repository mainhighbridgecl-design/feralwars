"""El costurero donde se crió el Erizo Espadachín (107): escenario para su video y su visor, a su escala (un dedal le queda de casco).

Mesa de tablas, un paño de fieltro con borde de encaje de ruedo de duelo, la caja abierta atrás con su forro acolchado, carretes, tijeras,
botones, alfileres clavados como faroles y la cinta de medir. «Muneco» es aparte: un alfiletero enojado que hace de rival de práctica.

Uso: python3 herramientas/erizo_espadachin_costurero.py [salida.glb]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, cuerda, tela, costura, ovillo
from erizo_espadachin import X, Y, Z, RAIZ, ESCALA, cifra, bigote, rgb
import erizo_espadachin as EE

N1 = rgb('#17121b')
def carrete(m, c, r, h, hilo, hilo2, eje=Y, madera=('#d9a869', '#b07c45')):
    e = uni(eje); S, N = marco(e, Z if abs(e[1]) > .5 else Y); q = lambda t, rr, n=20: ovalo(c + e*t, S, N, rr, rr, n=n, p=2.0, fase=.5); a, b = (rgb(x) for x in madera)
    for sg in (1, -1): m.loft([q(sg*h*.40, r*.92), q(sg*h*.42, r), q(sg*h*.485, r), q(sg*h*.50, r*.93)], lambda u, k, cc, n: a if k % 2 else mz(a, b, .35), jit=.04); m.gema(c + e*sg*h*.502, e*sg, r*.24, .004, rgb('#3a2418'), 'Pelo', n=10)
    k = max(5, int(h*.78/(r*.16)))
    for i in range(k): t = -h*.39 + h*.78*(i + .5)/k; w = h*.39/k; m.loft([q(t - w*1.02, r*.74), q(t - w*.45, r*.80), q(t + w*.45, r*.80), q(t + w*1.02, r*.74)], hilo if i % 2 else hilo2, tapas=(False, False), jit=.04)

def boton(m, c, eje, r, col, borde, gira=0.0, hilo=None):
    e = uni(eje); disco(m, c, e, r, r*.13, col, 'Pelo', n=20, col_canto=borde, bisel=.35); aro(m, c + e*r*.13, e, r*.80, r*.075, borde, 'Pelo', n=20, n2=5); S, N = marco(e, Z if abs(e[1]) > .8 else Y); S, N = S*math.cos(gira) + N*math.sin(gira), N*math.cos(gira) - S*math.sin(gira)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): m.gema(c + (S*a + N*b)*r*.20 + e*r*.125, e, r*.105, r*.02, N1, 'Pelo', n=7)
    if hilo is not None:
        for d in (S + N, S - N): m.tubo([c - d*r*.21 + e*r*.12, c + e*r*.30, c + d*r*.21 + e*r*.12], [r*.055]*3, hilo, n=4)

def alfiler(m, p, d, L, col):
    d = uni(d); m.tubo([p - d*.05, p + d*L], [.016, .016], EE.M1, 'Metal', n=6); bola(m, p + d*(L + .055), .075, col, 'Metal', n=10, filas=(-.95, -.6, 0, .6, .95), jit=.02)

def mesa(m):
    az = random.Random(3)
    for i in range(-7, 8):                                                                                          # tablas
        z = i*1.05 - 1.0; x0 = -11.0
        while x0 < 11:
            L = az.uniform(4, 7); m.caja(V(x0 + L/2, -.085, z), X, Y, Z, (L/2 - .012, .085, .512), mz(rgb('#8d6041'), rgb('#6f4730'), az.uniform(0, 1)), b=.18, jit=.03)
            for k in range(2): m.trazo([(V(mz(x0 + .4, x0 + L - .4, t), .001, z + az.uniform(-.02, .02) + (k - .5)*.45), Y) for t in np.linspace(0, 1, 7)], .012, .004, rgb('#543524'), 'Pelo')
            x0 += L
def pano(m, r=2.55):
    """Fieltro redondo con borde de encaje: el ruedo."""
    n = 64; q = lambda rr, y, f=0.0: np.array([V(math.sin(a)*rr*(1 + f*abs(math.sin(a*12))), y, math.cos(a)*rr*(1 + f*abs(math.sin(a*12)))) for a in (2*math.pi*k/n for k in range(n))]); a, b = rgb('#2c5560'), rgb('#244853')
    m.loft([q(r, .0), q(r, .022), q(r - .03, .030), q(r*.72, .030), q(r*.70, .030), q(r*.36, .030), q(.02, .030)], lambda u, k, c, nn: a if .30 < u < .72 else (mz(a, b, .6) if u < .99 else b), tapas=(False, True), jit=.025)
    for rr, col in ((r*.71, rgb('#c9b88f')), (r*.90, rgb('#c9b88f'))):                                                 # pespuntes
        k = int(rr*2*math.pi/.16)
        for i in range(k): g = 2*math.pi*i/k; o = V(math.sin(g), 0, math.cos(g)); m.caja(o*rr + Y*.036, o, Y, np.cross(o, Y), (.013, .008, .050), col, b=.4, jit=.03)
    ns = 24*4; e0, e1 = rgb('#d9ccb0'), rgb('#b9a988')
    malla = []
    for t in (0, .35, .75, 1.0): malla.append([(V(math.sin(g), 0, math.cos(g))*(r + .02 + (.34 - .10*(1 - abs(math.sin(g*12))))*t) + Y*(.026 - .016*t), Y) for g in (2*math.pi*k/ns for k in range(ns + 1))])
    tela(m, malla, .010, lambda u, v, c, nn: e0 if u > .7 else mz(e0, e1, .5), jit=.03)
    for k in range(24): g = 2*math.pi*(k + .5)/24; o = V(math.sin(g), 0, math.cos(g)); m.gema(o*(r + .20) + Y*.034, Y, .045, .004, rgb('#4a3326'), 'Pelo', n=8, jit=0); m.gema(o*(r + .085) + Y*.036, Y, .022, .004, rgb('#4a3326'), 'Pelo', n=6, jit=0)

def caja_(m):
    """La caja abierta: madera, forro acolchado en la tapa y cosas que asoman."""
    c = V(0, 0, -5.4); w, h, d = 4.0, 1.35, 1.35; a, b = rgb('#7a4a2f'), rgb('#5d3622'); t = .10
    for s_, hh, pos in ((X, (w, h/2, t), V(0, h/2, d)), (X, (w, h/2, t), V(0, h/2, -d)), (Z, (d, h/2, t), V(w - t, h/2, 0)), (Z, (d, h/2, t), V(-w + t, h/2, 0))): m.caja(c + pos, s_, Y, np.cross(s_, Y), hh, a, b=.25, jit=.03)
    for y in (.12, h - .10): m.caja(c + V(0, y, d + .07), X, Y, Z, (w + .05, .085, .05), b, b=.3)
    for x in (-w + .12, w - .12): m.caja(c + V(x, h/2, d + .08), X, Y, Z, (.12, h/2, .05), b, b=.3)
    m.caja(c + V(0, h - .12, d + .14), X, Y, Z, (.26, .20, .06), EE.O1, 'Metal', b=.35); m.gema(c + V(0, h - .16, d + .21), Z, .055, .01, N1, 'Pelo', n=8)
    # tapa con forro acolchado
    U = uni(V(0, 1, -.22)); F = uni(np.cross(X, U)); p0 = c + V(0, h, -d - .04); H = 2.75; m.caja(p0 + U*H/2 - F*.08, X, U, F, (w, H/2, .10), b, b=.2, jit=.03); nx, ny = 16, 6; f0, f1 = rgb('#7d5a78'), rgb('#5f4362')
    for i in range(nx):
        for j in range(ny):
            for q in (0, 1):
                x, y = -w + .20 + (i + .5 + .5*q)*(2*w - .4)/nx, .18 + (j + .5 + .5*q)*(H - .36)/ny
                if q and (i == nx - 1 or j == ny - 1): continue
                hw, hh = (2*w - .4)/nx/2, (H - .36)/ny/2; ce = p0 + X*x + U*y + F*.02; top = ce + F*.115; P = [ce + X*hw, ce + U*hh, ce - X*hw, ce - U*hh]
                for k in range(4): T = np.array([P[k], P[(k + 1) % 4], top]); n = np.cross(T[1] - T[0], T[2] - T[0]); m.cara(T, uni(n) if np.dot(n, F) > 0 else -uni(n), mz(f0, f1, .15 + .7*(k in (2, 3)))*(1 + m.az.uniform(-.04, .04)), 'Pelo') if np.dot(n, F) > 0 else m.cara(T[::-1], -uni(n), mz(f0, f1, .15 + .7*(k in (2, 3))), 'Pelo')
                if (i + j) % 2 == 0 and not q: m.gema(ce + X*hw + F*.02, F, .045, .025, EE.O1, 'Metal', n=6)
    # lo que asoma
    ov = c + V(-2.1, h + .28, .10); r = .78; bola(m, ov, r*.93, rgb('#b8772c'), n=14)
    for e, tono, rr, k in ((V(.2, 1, .3), rgb('#e0a03c'), .97, 7), (V(1, .25, -.2), rgb('#f2bd58'), 1.0, 7), (V(-.35, .3, 1), rgb('#d08f30'), 1.03, 5)):
        e = uni(e)
        for i in range(k): hh = (i - (k - 1)/2)*.15; aro(m, ov + e*hh, e, math.sqrt(max(1e-3, (r*rr)**2 - hh*hh)), .060, tono if i % 2 == 0 else mz(tono, rgb('#8a5a20'), .3), 'Pelo', n=20, n2=4)
    for d_ in (V(.55, 1, -.15), V(-.30, 1, -.1)): d_ = uni(d_); m.tubo([ov, ov + d_*1.9], [.042, .042], rgb('#d9c08a'), n=6); bola(m, ov + d_*1.96, .11, rgb('#a8324a'), n=9)
    for k, (col, x, y) in enumerate(((rgb('#33607a'), .1, .20), (rgb('#a23b4d'), .35, .42), (rgb('#c9a24a'), .15, .62))):                                # telas dobladas
        m.caja(c + V(x + 1.0, h - .10 + y, .05), X, Y, Z, (1.05, .125, 1.0), col, b=.5, jit=.03); m.caja(c + V(x + 1.0, h - .10 + y + .02, 1.06), X, Y, Z, (1.04, .035, .03), mz(col, V(1, 1, 1), .25), b=.4)
    for i, col in enumerate(('#2f7f86', '#c23848', '#e8b23a')): carrete(m, c + V(2.75 + .52*(i - 1)*1.25, h + .30, .25 - .25*(i % 2)), .30, .78, rgb(col), mz(rgb(col), N1, .25))

def tijeras(m):
    """Tijeras enormes, apoyadas en la caja."""
    pv = V(3.95, 1.55, -3.55); a, b, c = EE.M0, EE.M1, EE.M2
    for sg in (1, -1):
        d = uni(V(-.16 + sg*.20, 1, -.52)); s_ = uni(np.cross(d, Z)); n = uni(np.cross(s_, d)); of = n*sg*.035; H = []
        for u, w0, w1 in ((-.20, -.13, .13), (.15, -.15, .15), (1.1, -.10, .13), (2.0, -.04, .10), (2.55, .04, .05)): x = pv + of + d*u; H.append(np.array([x + s_*sg*w1, x + n*.035, x + s_*sg*w0, x - n*.035]))
        m.loft(H, lambda u, k, cc, nn: (a, b, c, b)[k % 4], 'Metal', jit=.02); h0 = pv + of - d*.15; e = -d; m.tubo([h0, h0 + e*.40 - s_*sg*.02, h0 + e*.72 + s_*sg*-.10], [.10, .085, .075], b, 'Metal', n=8)
        ce = h0 + e*1.12 - s_*sg*.34; aro(m, ce, n, .33, .085, rgb('#a8324a'), 'Pelo', n=18, n2=7, r2=.42, arriba=d)
    disco(m, pv + V(0, 0, .10), Z, .13, .05, EE.O1, n=12, col_canto=EE.O0); m.caja(pv + V(0, 0, .155), uni(V(1, .4, 0)), uni(V(-.4, 1, 0)), Z, (.09, .014, .006), EE.O3, b=.3)

def cinta_(m):
    """La cinta de medir desenrollada."""
    P = [(-4.6, .0, -1.2), (-3.9, 0, -2.4), (-2.6, 0, -3.25), (-1.0, 0, -3.35), (.6, 0, -3.10), (2.2, 0, -3.25), (3.4, 0, -2.6), (4.3, 0, -1.5), (4.9, 0, -.1)]; cl = [(i/(len(P) - 1), V(*p)) for i, p in enumerate(P)]; NQ = 60; J0, J1 = EE.J0*.86, EE.J1*.86; f = [[], [], []]; num = 1
    pt = lambda u: curva(cl, u) + Y*(.012 + .05*max(0, math.sin(u*17))**2)
    for i in range(NQ + 1):
        u = i/NQ; p = pt(u); d = uni(pt(min(1, u + .01)) - pt(max(0, u - .01))); s_ = uni(np.cross(Y, d))
        for k, w in enumerate((-.15, 0, .15)): f[k].append((p + s_*w, Y))
        if 0 < i < NQ: h = .055 if i % 3 == 0 else .030; m.caja(p + s_*(.145 - h) + Y*.022, d, Y, s_, (.010, .004, h), N1, b=.3, jit=0)
        if 0 < i < NQ and i % 3 == 0: cifra(m, num % 10, p - s_*.055 - d*.05 + Y*.022, -d, -s_, Y, .10, N1); num += 1
    tela(m, f, .014, lambda u, v, c, n: J0 if int(v*NQ/3) % 2 else J1, jit=.02)
    c = V(-4.75, .15, -.75)                                                                                          # el rollo
    for i in range(5): r = .20 + .075*i; m.loft([ovalo(c + Y*y, X, Z, r, r, n=20, p=2.0) for y in (-.15, .15)], J0 if i % 2 else J1, tapas=(False, False), jit=.02); aro(m, c + Y*.15, Y, r, .022, J1, 'Pelo', n=20, n2=4)

def sueltos(m):
    B = [((-3.05, .05, -1.25), .30, '#c23848', '#8f2234', .3), ((-2.75, .13, -1.55), .24, '#e8b23a', '#b07f1d', 1.1), ((3.35, .05, -.75), .34, '#2f7f86', '#1f5a60', .5), ((3.70, .14, -1.05), .26, '#efe2c6', '#bda87f', .9), ((3.05, .05, -1.35), .22, '#5b4a83', '#3d3060', .2), ((-3.6, .05, .85), .26, '#efe2c6', '#bda87f', .7), ((3.55, .05, 1.0), .24, '#c23848', '#8f2234', .1), ((-2.3, .04, -2.6), .19, '#3f86b0', '#2a5f82', .4), ((1.9, .04, -2.75), .20, '#e07a2e', '#a85517', .8), ((-.6, .04, -3.95), .22, '#7fb04a', '#567c2c', .5)]
    for (x, y, z), r, a, b, g in B: boton(m, V(x, y*1.0 + r*.02, z), V(.25*(y > .1), 1, .15*(y > .1)), r, rgb(a), rgb(b), g)
    boton(m, V(-3.45, .34, -1.75), V(.45, .28, 1), .36, rgb('#3f86b0'), rgb('#2a5f82'), .4, EE.H0)
    for p, r, h, a, e in ((V(-4.35, .46, -3.1), .42, .92, '#c23848', Y), (V(-3.45, .46, -3.5), .42, .92, '#2f7f86', Y), (V(-3.95, 1.36, -3.3), .40, .88, '#e8b23a', Y), (V(2.55, .30, -3.75), .30, .80, '#5b4a83', V(1, 0, .35)), (V(-4.9, .30, 1.6), .30, .74, '#3f86b0', V(.3, 0, 1)), (V(5.0, .42, .9), .38, .84, '#e07a2e', Y)): carrete(m, p, r, h, rgb(a), mz(rgb(a), N1, .22), e)
    for p, d, L, c in ((V(-2.45, 0, -1.95), V(-.12, 1, .05), .85, '#e0455a'), (V(2.55, 0, -1.95), V(.16, 1, -.05), .90, '#46dcc8'), (V(-3.0, 0, .15), V(-.2, 1, .1), .70, '#f8c92e'), (V(3.05, 0, .30), V(.12, 1, .12), .78, '#f3f6fa'), (V(1.15, 0, -2.75), V(.05, 1, -.1), .72, '#c23848'), (V(-1.25, 0, -2.80), V(-.08, 1, -.08), .80, '#8f6ad0')): alfiler(m, p, d, L, rgb(c))
    # hebra roja que se pierde por la mesa
    P = [(-4.35, .02, -2.6), (-3.2, .02, -2.2), (-3.6, .02, -.4), (-2.95, .02, .7), (-3.4, .02, 1.7), (-2.4, .02, 2.6)]; cl = [(i/5, V(*p)) for i, p in enumerate(P)]; m.tubo([curva(cl, u) for u in np.linspace(0, 1, 40)], [.020]*40, EE.H1, n=5, jit=.03)

def muneco(m):
    """Don Tomate: alfiletero con cara de pocos amigos sobre un carrete. El rival de práctica."""
    m.pieza('Muneco', (0, 0, 0)); carrete(m, V(0, .36, 0), .30, .72, rgb('#5b4a83'), rgb('#3d3060')); m.pieza('MunecoCuerpo', (0, .70, 0), 'Muneco'); c = V(0, 1.10, 0); r = .50; n = 20
    q = lambda y, k: np.array([c + Y*y*r*.82 + V(math.sin(a), 0, math.cos(a))*r*k*(1 - .07*(abs(math.cos(a*4)) < .45)) for a in (2*math.pi*(j + .5)/n for j in range(n))]); K0, K1 = rgb('#e2434f'), rgb('#b9263a')
    m.loft([q(-.98, .40), q(-.80, .72), q(-.35, .98), q(.15, 1.0), q(.60, .82), q(.86, .46), q(.80, .08)], lambda u, k, cc, nn: K0 if nn[1] > .1 else mz(K1, K0, .3), jit=.04)
    for k in range(7): a = 2*math.pi*k/7; oo = V(math.sin(a), 0, math.cos(a)); m.mechon(c + Y*r*.72, oo + Y*.12, .40, .10, .03, rgb('#2f8f4e'), rgb('#7fd06a'), arriba=Y, dobla=-Y*.5, perfil=((0, .6), (.4, 1), (1, 0)))
    m.tubo([c + Y*.40, c + V(.02, .56, -.02), c + V(.07, .68, -.02)], [.045, .036, .040], rgb('#3f7d3a'), n=6)
    en = lambda a, y: m.pegar(['MunecoCuerpo'], [c + V(math.sin(a)*1.2, y, math.cos(a)*1.2)], [V(-math.sin(a), 0, -math.cos(a))])[0]
    for sg, rr in ((1, .105), (-1, .120)):                                                                          # ojos: botones desparejos
        p, nn = en(sg*.36, .10); boton(m, p + nn*.02, nn, rr, EE.I1 if sg > 0 else rgb('#8fc7d8'), EE.I2 if sg > 0 else rgb('#4f8ca5'), .78, N1); P = [en(sg*a, y) for a, y in ((.14, .20), (.32, .275), (.54, .315))]; m.trazo([(p + n*.012, n) for p, n in P], .032, .030, N1, 'Pelo', lambda u: 1.0 - .4*u)
    m.trazo([(p + n*.008, n) for p, n in (en(a, -.16 + .035*math.cos(a*7) - .05*abs(a)) for a in np.linspace(-.40, .40, 11))], .016, .012, N1, 'Pelo', lambda u: 1)          # boca cosida
    for a in np.linspace(-.34, .34, 6): p, nn = en(a, -.16 + .035*math.cos(a*7) - .05*abs(a)); m.tubo([p + nn*.012 - Y*.045, p + nn*.022, p + nn*.012 + Y*.045], [.009]*3, N1, n=4, jit=0)
    for d_, L, col in ((V(.5, .8, .2), .34, '#46dcc8'), (V(-.6, .7, .1), .38, '#f8c92e'), (V(.1, .9, -.6), .30, '#f3f6fa'), (V(.95, .25, -.3), .30, '#8f6ad0'), (V(-.9, .1, -.4), .33, '#c23848')):
        d_ = uni(d_); h = m.pegar(['MunecoCuerpo'], [c + d_*1.4], [-d_])[0]; alfiler(m, h[0] - d_*.02, d_, L*.62, rgb(col))

def tiros(m):
    """Lo que vuela en el duelo: un alfiler y un botonazo del rival, y los alfileres del erizo clavados en él. Apuntan hacia +z; el video y el visor los mueven y los esconden."""
    m.pieza('TiroAlfiler', (0, 0, 0)); m.tubo([V(0, 0, .42), V(0, 0, .26), V(0, 0, -.26)], [0, .017, .017], EE.M1, 'Metal', n=6); bola(m, V(0, 0, -.32), .075, rgb('#8f6ad0'), 'Metal', n=10, eje=Z, filas=(-.95, -.6, 0, .6, .95))
    m.pieza('TiroBoton', (0, 0, 0)); boton(m, V(0, 0, 0), X, .30, rgb('#2f7f86'), rgb('#1f5a60'), .4)
    m.pieza('Clavados', (0, .70, 0), 'MunecoCuerpo')                                                                # los tres alfileres del erizo, ya clavados en la cara
    for a, y, col in ((-.86, .13, EE.T1), (-.62, -.02, EE.O0), (-.40, -.24, EE.K0)): p, nn = m.pegar(['MunecoCuerpo'], [V(math.sin(a)*1.2, 1.10 + y, math.cos(a)*1.2)], [V(-math.sin(a), 0, -math.cos(a))])[0]; d_ = uni(nn + V(-.5, .12, .5)); alfiler(m, p - d_*.02, d_, .24, col)

def construir(escala=ESCALA):
    m = Modelo('Costurero', semilla=5); m.jit, m.jit_p = .045, .04; EE.materiales(m); m.pieza('Costurero', (0, 0, 0)); mesa(m); pano(m); caja_(m); tijeras(m); cinta_(m); sueltos(m); m.hornear_luz(dist=.9, minimo=.40, dirs=80); muneco(m); m.hornear_luz(sin_piezas=('Costurero',), dist=.6, minimo=.45); tiros(m)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    return m

if __name__ == '__main__': print(construir().escribir(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/erizo/Costurero.glb')))
