"""El patio de la tormenta: donde pelea Ocho. Un círculo de piedra en un templo en ruinas, de noche, bajo la lluvia, con ocho braseros alrededor.

En el cielo gira la tormenta, y en el medio está su ojo: un claro redondo y frío, con un rayo parado como pupila. La raya que a Ocho le falta en la frente tiene esa misma forma.
Siete braseros tienen fuego y número. El octavo está apagado y sin marca: es el del próximo.

templo() arma el patio, los pilares, los guardianes, las raíces y los estandartes; cielo() son los triángulos de atrás; tormenta() son las luces y el aire para pantera_luz.foto; lluvia() y salpicado() se dibujan
encima de la foto y se tapan con lo que tienen delante. Todo es azul y frío menos el fuego: así el naranjo se despega siempre. Es lo contrario del claro de Nin, que es rojo y tibio.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from tigre_formas import *
from estudio import hx
import pantera_selva as S
from pantera_selva import raiz, mata, hoja_grande, losa, lin
c_ = lambda h, k=.5: rgb(h)*k
LOS = [c_(h, .27) for h in ('#66788f', '#586a82', '#76889e', '#4c5d75', '#6a7a8c')]; ROC = [c_(h, .36) for h in ('#66788f', '#586a82', '#76889e', '#4c5d75', '#61707f')]; MUS = [c_(h, .46) for h in ('#4f8a78', '#3a6f6a', '#6aa287', '#2c5558')]; RAI = [c_(h, .44) for h in ('#5b5560', '#474453', '#706a70', '#35333f')]
BRO = [c_(h, .62) for h in ('#a8742c', '#7c5220', '#d09a45')]; NOCHE = [c_(h, .60) for h in ('#2a45a0', '#182a66', '#0e1a44')]; HUE = [c_(h, .62) for h in ('#efe4d0', '#cbbd9f')]
CZ, RP = -.20, 4.42                                  # el centro del patio, y a qué distancia están los pilares
NUM = '๑๒๓๔๕๖๗๘'                                     # uno a ocho
def pol(a, r, y=0.0): a = math.radians(a); return V(math.sin(a)*r, y, CZ + math.cos(a)*r)
PILAR = [(157.5, 1.72, 0), (202.5, 1.60, 1), (112.5, 1.30, 2), (247.5, 1.76, 3), (67.5, 1.5, 4), (292.5, 1.42, 5), (22.5, 1.5, 6), (337.5, 1.5, 7)]          # azimut, alto y qué número lleva. El último está apagado
LUGARES = []
def materiales_t(m):
    materiales(m); S.materiales_(m); m.material('Charco', (.5, .5, .5), rug=.08); m.material('Rayo', (.05, .04, .02), emis=(1.0, .86, .50), fuerza=2.6); m.material('SelloVivo', (.05, .04, .02), emis=(1.0, .66, .20), fuerza=2.3); m.material('Brasa', (.05, .02, .01), emis=(1.0, .36, .06), fuerza=1.5)
    for i, (c, f) in enumerate((((1.0, .86, .46), 2.1), ((1.0, .58, .15), 1.7), ((1.0, .32, .05), 1.25))): m.material(f'Fuego{i}', (.05, .03, .01), emis=c, fuerza=f)

# ------------------------------------------------------------------------------ el piso
SELLO = (V(0, 0, CZ), 1.34)
def _suelo(x, y, h=0.0): return V(x, h, CZ - y)
def dibuja_sello(m, vivo=False):
    """Su marca, de oro metida en la piedra: el ocho y, alrededor, siete rayas y el hueco de la octava. vivo: encendida, para poner encima."""
    mt, ho = ('SelloVivo', .010) if vivo else ('OroMojado', .003); col = BLANCO if vivo else (lambda c, n: OR1*.62); r = SELLO[1]
    letrero(m, _suelo, '๘', .98, col, mt, ho, y0=-.49, paso=.05, gordo=.012)
    for a, b in ((.735, .775), (r - .035, r)):
        for k in range(48): t0, t1 = TAU*(k + .06)/48, TAU*(k + .94)/48; P = np.array([_suelo(b*math.cos(t0), b*math.sin(t0), ho), _suelo(b*math.cos(t1), b*math.sin(t1), ho), _suelo(a*math.cos(t1), a*math.sin(t1), ho), _suelo(a*math.cos(t0), a*math.sin(t0), ho)]); P = P if Modelo._normal(P)[1] > 0 else P[::-1]; m.cara(P, Y, BLANCO if vivo else OR1*.62, mt)
    for k in range(8):
        g = TAU*k/8; f = lambda x, y, h=0.0, g=g: _suelo(math.cos(g)*y - math.sin(g)*x, math.sin(g)*y + math.cos(g)*x, h); [mancha(m, f, C, col, mt, ho) for C in (raya_tigre([(0, 1.255), (.05, 1.05), (0, .815)], .070, sem=40 + k, ramas=1) if k else trazo([(0, 1.255), (.050, 1.10), (.058, 1.03), (.050, .96), (0, .815), (-.050, .96), (-.058, 1.03), (-.050, 1.10), (0, 1.255)], [.009]*9))]
def piso(m):
    m.pieza('Piso', (0, 0, 0)); az = m.az; R = 5.6; P = np.array([_suelo(R*math.cos(a), R*math.sin(a), -.050) for a in np.linspace(0, TAU, 33)[:-1]]); P = P if Modelo._normal(P)[1] > 0 else P[::-1]; m.cara(P, Y, c_('#1a2c44', .30), 'Charco')          # el agua entre las losas
    def corona_(r0, r1, n, des, alto=0.0):
        for k in range(n):
            a0, a1 = TAU*(k + des)/n, TAU*(k + 1 + des)/n; gi, ge = .016/r0, .016/r1; z = alto + az.uniform(-.012, .006); T = np.linspace(a0 + ge, a1 - ge, 5); U = np.linspace(a1 - gi, a0 + gi, 4); Q = [_suelo(r1*math.cos(t), r1*math.sin(t)) for t in T] + [_suelo(r0*math.cos(t), r0*math.sin(t)) for t in U]
            if az.random() < .16: Q[0] = mz(Q[0], Q[-2], .32); Q.insert(1, mz(Q[1], Q[0], .5) + (Q[2] - Q[1])*.0)
            losa(m, Q, z, LOS[int(az.random()*4.99)]*az.uniform(.82, 1.05)); az.random() < .30 and mata(m, Q[int(az.random()*len(Q))] - Y*.01, Y, az.uniform(.03, .07), MUS)
    P = np.array([_suelo(SELLO[1]*math.cos(a), SELLO[1]*math.sin(a), 0) for a in np.linspace(0, TAU, 49)[:-1]]); P = P if Modelo._normal(P)[1] > 0 else P[::-1]; m.cara(P, Y, LOS[3]*.80, 'Mojado'); dibuja_sello(m)
    corona_(1.40, 2.16, 11, .12); corona_(2.20, 3.06, 17, .45); corona_(3.10, 3.98, 23, .2); corona_(4.02, 5.06, 27, .6); corona_(5.10, 6.3, 31, .1, -.16); corona_(6.34, 7.9, 35, .5, -.32)
    for x, z, a, b, g in ((-1.95, .70, .55, .26, .3), (1.80, .10, .62, .30, -.4), (.62, 1.72, .50, .22, .1), (-1.05, -1.95, .60, .26, .2), (1.35, -2.15, .52, .24, -.2), (-2.9, -1.15, .56, .34, .8), (3.0, -1.30, .60, .32, -.7), (-.55, 2.55, .62, .26, 0), (2.35, 1.95, .50, .24, .5), (-2.55, 2.25, .50, .26, -.4)):          # charcos
        n = 14; K = [(a*(1 + .16*math.sin(3*t + x) + .10*math.sin(5*t + z))*math.cos(t), b*(1 + .14*math.sin(2*t + z) + .12*math.cos(4*t + x))*math.sin(t)) for t in (TAU*i/n for i in range(n))]; P = np.array([V(x + u*math.cos(g) - v*math.sin(g), .0090, z + u*math.sin(g) + v*math.cos(g)) for u, v in K]); P = P if Modelo._normal(P)[1] > 0 else P[::-1]; m.cara(P, Y, c_('#20344e', .34), 'Charco')
    # la escalinata de atrás
    for i in range(6):
        y, z = -.34 + .24*i, CZ - 5.75 - .46*i; n = 8
        for k in range(n):
            a = -4.4 + 8.8*k/n; w = 8.8/n; az.random() < .93 and m.caja(V(a + w/2 + az.uniform(-.02, .02), y - .02 + az.uniform(-.015, .015), z), X, Y, Z, (w/2 - .012, .13, .25), lambda u, q, c, nn: LOS[(k*3 + i) % 5]*1.05 if nn[1] > .6 else ROC[(k*3 + i) % 5]*.62, 'Mojado', b=.16, jit=.05)

# ------------------------------------------------------------------------------ los braseros
def llama(m, p, s, sem=0):
    """Fuego con viento: tres capas de lenguas, una dentro de otra. La de afuera es roja y ancha; la de adentro, casi blanca."""
    rn = np.random.default_rng(sem + 60); PF = ((0, .62), (.14, 1.0), (.34, .92), (.58, .56), (.80, .24), (1, .01))
    for capa, (n, r, L, w, k) in enumerate(((7, .20, .46, .135, 2), (6, .13, .62, .120, 1), (4, .06, .56, .085, 0))):
        for i in range(n):
            a = TAU*(i + .5*(capa % 2))/n + rn.uniform(-.2, .2); o = V(math.cos(a), 0, math.sin(a)); La = L*rn.uniform(.75, 1.45); m.mechon(p + o*r*s + Y*.02*capa*s, uni(Y + o*.10 + X*.08), La*s, w*s*rn.uniform(.85, 1.15), w*s*.8, BLANCO, BLANCO, arriba=o, dobla=(V(.17, .0, .02) + V(rn.uniform(-.10, .10), 0, rn.uniform(-.08, .08)))*s, mat=f'Fuego{k}', perfil=PF, jit=0, jit_p=.05)
    m.mechon(p + Y*.05*s - X*.03*s, uni(Y + X*.06), .90*s, .105*s, .095*s, BLANCO, BLANCO, arriba=Z, dobla=V(.17, 0, .03)*s, mat='Fuego1', perfil=PF, jit=0, jit_p=.05); m.mechon(p + Y*.06*s + Z*.02*s, uni(Y + X*.10), .66*s, .085*s, .080*s, BLANCO, BLANCO, arriba=Z, dobla=V(.12, 0, .05)*s, mat='Fuego0', perfil=PF, jit=0, jit_p=.05)
    for i in range(8): q = p + V(.10 + .10*i + rn.uniform(-.06, .06), .70 + .17*i + rn.uniform(-.1, .1), rn.uniform(-.16, .16))*s; m.gema(q, uni(V(1, .8, 0)), .015*s, .026*s, BLANCO, 'Fuego1', n=4, h2=.012*s, jit=0)
def pilar(m, a, H, num):
    """Un pilar de piedra con anillos, su número en oro, musgo y un cuenco de bronce arriba. num 7 = el apagado: liso."""
    c = pol(a, RP); az = m.az; o = uni(V(0, 0, CZ) - c)*V(1, 0, 1); q = lambda y, r, n=8, p=3.0: ovalo(c + Y*y, X, Z, r, r, n=n, p=p, fase=.5); G = lambda u, k, cc, n: ROC[(k*3 + int(u*11)*2) % 5]*(1.18 if n[1] > .5 else .92)
    m.loft([q(y, r) for y, r in ((-.30, .40), (-.02, .40), (.02, .37), (.14, .37), (.17, .29), (.26, .27), (H*.52, .250), (H*.54, .275), (H*.66, .275), (H*.68, .245), (H - .16, .235), (H - .12, .30), (H - .02, .31))], G, 'Piedra', jit=.09)
    if num != 7: f = lambda x, y, h=0.0: (lambda la: c + Y*(H*.60 + y) + o*(.268 + h) + la*x)(uni(np.cross(Y, o))); letrero(m, lambda x, y, h=0.0: (lambda la: c + Y*(H*.36 + y) + o*(.262 + h) + la*x)(uni(np.cross(Y, o))), NUM[num], .24, OR1*.8, 'OroMojado', .012, y0=-.12, paso=.03, gordo=.004)
    b = c + Y*(H + .02); P = ((.00, .10), (.03, .20), (.10, .315), (.19, .365), (.22, .372), (.22, .335), (.15, .27), (.10, .12)); m.loft([ovalo(b + Y*y, X, Z, r, r, n=14, p=2) for y, r in P], lambda u, k, cc, n: BRO[1]*(1.0 + .5*lim_(float(n[1]))), 'Oro2', jit=.05); aro(m, b + Y*.205, Y, .368, .024, BRO[2], 'Oro2', n=20, n2=6)
    for k in range(3): g = TAU*k/3 + a; w = V(math.cos(g), 0, math.sin(g)); aro(m, b + w*.375 + Y*.12, np.cross(w, Y), .055, .012, BRO[0], 'Oro2', n=10, n2=5)
    if num != 7:
        [m.gema(b + V(rn_[0], .165, rn_[1]), Y, .055, .035, c_('#1c0f0a'), 'Brasa' if i % 2 else 'Corteza', n=6, jit=.1) for i, rn_ in enumerate([(az.uniform(-.17, .17), az.uniform(-.17, .17)) for _ in range(12)])]; llama(m, b + Y*.15, 1.0, num); LUGARES.append((b + Y*.62, 1.0))
    else: m.cara((lambda P: P if Modelo._normal(P)[1] > 0 else P[::-1])(np.array([b + V(math.cos(t)*.29, .165, math.sin(t)*.29) for t in np.linspace(0, TAU, 15)[:-1]])), Y, c_('#20344e', .3), 'Charco')          # el apagado junta agua
    [mata(m, c + V(math.cos(g)*.30, .06 + .06*i, math.sin(g)*.30), uni(V(math.cos(g), .7, math.sin(g))), .10 + .06*az.random(), MUS) for i, g in enumerate((a + .4, a + 2.4, a + 4.2))]

# ------------------------------------------------------------------------------ los guardianes
def guardian(m, b, g, s=1.0, roto=False, sem=0):
    """Un tigre de piedra sentado, con la boca abierta y brasas en los ojos. roto: le falta media cara. b = dónde se apoya; g = hacia dónde mira."""
    R = giro(0, g, 0); W = lambda p: b + R @ (np.asarray(p, float)*s); az = np.random.default_rng(sem + 5); colr = lambda c, n, u=0, v=0: ROC[int((abs(math.sin(c[0]*37 + c[1]*61 + c[2]*23))*4.99))]*(1.20*lim_(.55 + .6*float(n[1])) + .20)
    def bulto(M, c, na=16, ne=12, corta=None):
        P = np.array([[W(M.desde(V(*c), 360*j/na + 7*(i % 2), -86 + 172*i/(ne - 1), az.uniform(-.012, .012))) for j in range(na)] for i in range(ne)]); malla(m, P, colr, 'Piedra', cv=True, ref=W(c), jit=.07)
    bulto(Masa(elip(V(0, .62, -.12), (.36, .46, .36)), (elip(V(0, .92, .14), (.33, .34, .25)), .10), *[(elip(V(q*.27, .30, -.14), (.19, .27, .32)), .07) for q in (1, -1)]), (0, .62, -.06), 18, 13)
    for q in (1, -1):          # patas de adelante, con sus dedos
        m.loft([ovalo(W(p), R @ X, R @ Z, r*s, r*s*1.1, n=8, p=2.6) for p, r in ((V(q*.20, .86, .22), .13), (V(q*.21, .50, .33), .115), (V(q*.215, .18, .36), .105), (V(q*.22, .03, .38), .125), (V(q*.22, .0, .38), .12))], lambda u, k, c, n: colr(c, n), 'Piedra', jit=.06)
        [m.gema(W(V(q*.22 + d*.062, .055, .50)), R @ Z, .052*s, .055*s, ROC[(d + 2) % 5], 'Piedra', n=6, jit=.06) for d in (-1, 0, 1)]; [m.gema(W(V(q*.30 + d*.07, .06, .20)), R @ Z, .060*s, .07*s, ROC[(d + 3) % 5], 'Piedra', n=6, jit=.06) for d in (-1, 0, 1)]
    H = V(0, 1.36, .22); bulto(Masa(elip(H, (.30, .25, .26)), *[(elip(H + V(q*.19, -.08, .03), (.15, .15, .16)), .05) for q in (1, -1)], *[(elip(H + V(q*.08, -.07, .25), (.105, .080, .10)), .02) for q in (1, -1)], *[(elip(H + V(q*.12, .105, .20), (.12, .042, .085), rz(q*.45)), .025) for q in (1, -1)], (elip(H + V(0, .0, .26), (.065, .06, .12)), .04)), H, 20, 14)
    m.loft([ovalo(W(H + V(0, -.215 - .03*i, .10 + .16*u)), R @ X, R @ Z, r*s, r*s*.9, n=9, p=2.2) for i, (u, r) in enumerate(((.5, .12), (.7, .15), (.8, .13), (.8, .08)))], lambda u, k, c, n: colr(c, n), 'Piedra', jit=.06)          # la mandíbula, abierta
    m.gema(W(H + V(0, -.165, .24)), R @ Z, .105*s, .02*s, c_('#0a0c14'), 'Corteza', n=9, jit=0)
    for q in (1, -1):
        if roto and q > 0: continue
        m.mechon(W(H + V(q*.075, -.13, .315)), R @ uni(V(0, -1, .10)), .16*s, .026*s, .024*s, ROC[2], ROC[2]*1.3, arriba=R @ Z, mat='Piedra', perfil=((0, .9), (.4, .8), (1, .05)))
        m.gema(W(H + V(q*.108, .028, .268)), R @ uni(V(q*.30, .0, 1)), .040*s, .014*s, BLANCO, 'Fuego1', n=6, h2=.010, jit=0, aplana=.55)          # el ojo: una brasa
        m.loft([ovalo(W(H + V(q*(.185 + .02*i), .17 + .05*i, -.02 - .01*i)), R @ X, R @ Z, r*s, r*s*.55, n=7, p=2) for i, r in enumerate((.085, .095, .075, .02))], lambda u, k, c, n: colr(c, n), 'Piedra', jit=.05)
    for k in range(26):          # la melena, como hojas de piedra
        a = -150 + 300*k/25; r = math.radians(a); d = V(math.sin(r), math.cos(r), -.10); m.mechon(W(H + V(math.sin(r)*.24, math.cos(r)*.20 - .02, -.04 - .03*(k % 2))), R @ uni(d + V(0, -.25, 0)), (.145 + .035*(k % 2))*s, .066*s, .040*s, ROC[k % 5]*.9, ROC[2]*1.05, arriba=R @ Z, dobla=R @ V(0, -.05, -.10), mat='Piedra', perfil=((0, .7), (.4, 1), (.8, .55), (1, .05)))
    soga(m, [W(V(math.cos(t)*.31, 1.06 + .05*math.sin(t), .10 + math.sin(t)*.27)) for t in np.linspace(0, TAU, 25)[:-1]], .036*s, [HUE[1]*.7, HUE[0]*.7, NOCHE[1]], paso=4.6, n=8, cierra=True); farol_ = W(V(0, .92, .42)); m.loft([ovalo(farol_ + Y*y*s, X, Z, r*s, r*s, n=10, p=2) for y, r in ((.07, .03), (.05, .065), (-.02, .080), (-.08, .095), (-.09, .080))], BRO[0], 'Oro2', jit=.04)          # su campana
def pedestal(m, b, s, H):
    for y0, y1, r in ((-.45, H*.30, .74), (H*.30, H*.78, .60), (H*.78, H, .70)): m.caja(b + Y*(y0 + y1)/2, X, Y, Z, (r*s, (y1 - y0)/2, r*s*1.08), lambda u, k, c, n: ROC[(k + int(y0*20)) % 5]*(1.15 if n[1] > .5 else .80), 'Piedra', b=.12, jit=.08)
def columna_rota(m, b, H, r=.30, cae=0.0, sem=0):
    az = np.random.default_rng(sem + 3); n = 9; e = uni(V(math.sin(cae), math.cos(cae), .06)); S_, N_ = marco(e, Z); K = []
    for i, y in enumerate((-.4, .10, .12, .22, .25, H*.5, H*.9, H)): q = r*(1.35 if i < 3 else 1.15 if i == 3 else 1.0 - .05*i/7); K.append(np.array([b + e*(y + (az.uniform(-.28, .12) if i == 7 else 0)) + (S_*math.cos(a) + N_*math.sin(a))*q for a in (TAU*k/n for k in range(n))]))
    m.loft(K, lambda u, k, c, nn: ROC[(k*2 + int(u*9)) % 5]*(1.2 if nn[1] > .5 else .85), 'Piedra', jit=.10); [mata(m, b + e*H*f + S_*r*.9*math.cos(a) + N_*r*.9*math.sin(a), uni(S_*math.cos(a) + N_*math.sin(a) + Y*.6), .10, MUS) for f, a in ((.25, 1), (.6, 3.2), (.93, 5.0))]
def estandarte(m, b, H, L=2.6, sem=0, cols=None):
    """Una bandera larga de templo, rota por el viento, que flamea hacia +x."""
    az = np.random.default_rng(sem + 9); m.tubo([b - Y*.4, b + Y*H], [.045, .034], c_('#5a4030', .6), 'Corteza', n=6); m.gema(b + Y*(H + .10), Y, .07, .13, BRO[2], 'Oro2', n=6); A = cols or NOCHE; n = 28; W = .46; L = L*1.12; K = []
    for i in range(n + 1):          # sale del mástil de canto y se va con el viento, cayendo de a poco
        u = i/n; x = .04 + L*u*(1 - .10*u); y = H - .10 - .34*L*u*u + .16*u*math.sin(8.5*u + sem*2.0); z = .40*u**.7*math.sin(11*u + sem) + .08*math.sin(23*u); w = W*(1 - .22*u); K.append((b + V(x, y, z), b + V(x - .16*w, y - w, z + .10*math.sin(9.5*u + sem + .9)*u)))
    for i in range(n):
        for j in range(4):
            if i > n - 5 and az.random() < .20 + .16*(i - n + 5): continue
            p = lambda q, t: K[q][0]*(1 - t) + K[q][1]*t; P = np.array([p(i, j/4), p(i, (j + 1)/4), p(i + 1, (j + 1)/4), p(i + 1, j/4)]); nn = Modelo._normal(P); banda = i in (3, 4, 9, 15); co = (OR2*.16 if banda else A[1] if j in (1, 2) else A[2])*(.62 + .6*lim_(.5 + .8*float(nn[2]) + .4*float(nn[0]))); m.cara(P, nn, co, 'Saten'); m.cara(P[::-1], -nn, co*.8, 'Saten')

def templo():
    """Todo el lugar. La pieza 'Frente' son los pilares que quedan del lado de la cámara."""
    m = Modelo('Templo', 47); m.jit, m.jit_p = .05, .05; materiales_t(m); piso(m); LUGARES.clear(); m.pieza('Pilares', (0, 0, 0)); m.pieza('Frente', (0, 0, 0))
    for a, H, n in PILAR: m.act = 'Pilares' if 90 < a < 270 else 'Frente'; pilar(m, a, H, n)
    m.pieza('Fondo', (0, 0, 0))
    for x, g, roto, sem in ((-3.55, 20, False, 1), (3.60, -20, True, 2)): b = V(x, 0, -5.15); pedestal(m, b, 1.0, .62); guardian(m, b + Y*.62, g, 1.52, roto, sem)
    for x in (-3.35, 3.40): LUGARES.append((V(x, .95, -3.95), .55))          # ofrendas encendidas al pie de cada guardián
    for x, g in ((-3.35, 0), (3.40, 9)): [(m.loft([ovalo(V(x + d, .02 + y*k, -4.02 + e), X, Z, r*k, r*k, n=8, p=2) for y, r in ((0, .05), (.03, .075), (.07, .08), (.075, .06))], BRO[1], 'Oro2', jit=.05), llama(m, V(x + d, .02 + .06*k, -4.02 + e), .22*k, g + i)) for i, (d, e, k) in enumerate(((-.34, .05, 1.2), (-.12, -.06, 1.0), (.10, .06, 1.4), (.33, -.03, 1.1)))]
    for x, z, H, r, ca, s in ((-2.15, -7.9, 3.5, .34, .03, 1), (2.25, -8.0, 2.5, .34, -.05, 2), (-5.3, -6.4, 4.4, .40, .06, 3), (5.5, -6.6, 3.7, .40, -.04, 4), (-6.6, -3.4, 3.0, .38, -.10, 5), (6.8, -3.2, 4.2, .38, .05, 6)): columna_rota(m, V(x, -.3, z), H, r, ca, s)
    m.tubo([V(4.6, .05, -3.5), V(6.2, .12, -2.4)], [.34, .34], ROC[1], 'Piedra', n=9)          # una columna caída
    D = V(-5.0, -.5, -5.6)          # la higuera que se está comiendo el templo: sube por los dos lados y se pierde arriba
    raiz(m, [D + V(-1.6, -.1, .8), D + V(-.9, 1.2, .5), D + V(-.4, 2.8, .2), D + V(-.3, 4.8, -.1), D + V(-.7, 7.2, -.2), D + V(-1.6, 10.5, -.2)], .50, .34, 10, RAI); raiz(m, [D + V(.6, -.1, 1.3), D + V(.5, .9, 1.0), D + V(.1, 2.2, .5), D + V(-.3, 3.8, .1)], .24, .16, 8, RAI); raiz(m, [D + V(1.9, -.1, 1.1), D + V(1.3, .8, .9), D + V(.6, 1.9, .5), D + V(-.1, 3.2, .1)], .20, .14, 7, RAI); raiz(m, [D + V(-2.6, -.1, 1.6), D + V(-1.7, .8, 1.0), D + V(-.9, 2.0, .5)], .24, .14, 7, RAI)
    raiz(m, [D + V(-.4, 4.4, 0), D + V(.5, 5.7, .1), D + V(1.9, 6.6, .1), D + V(3.0, 7.1, .0), D + V(4.1, 7.2, -.1), D + V(5.0, 6.9, -.1)], .22, .03, 7, RAI); raiz(m, [D + V(1.9, 6.6, .1), D + V(2.4, 6.0, .3), D + V(2.7, 5.2, .3)], .08, .015, 5, RAI); raiz(m, [D + V(3.4, 7.1, 0), D + V(3.6, 6.4, .2), D + V(3.5, 5.7, .3)], .06, .012, 5, RAI)
    E = V(5.6, -.5, -5.4); raiz(m, [E + V(1.2, -.1, .4), E + V(.8, 1.6, .2), E + V(.6, 3.4, 0), E + V(.8, 5.6, -.2), E + V(1.5, 8.0, -.3), E + V(2.4, 10.8, -.3)], .44, .30, 10, RAI); raiz(m, [E + V(-1.0, -.1, 1.0), E + V(-.4, 1.0, .7), E + V(.2, 2.4, .3), E + V(.5, 3.8, .1)], .22, .13, 7, RAI); raiz(m, [E + V(.7, 4.8, 0), E + V(-.3, 6.1, .1), E + V(-1.6, 6.8, .1), E + V(-2.8, 7.0, 0), E + V(-3.8, 6.7, 0)], .20, .03, 7, RAI); raiz(m, [E + V(-1.8, 6.8, .1), E + V(-2.1, 6.1, .3), E + V(-2.0, 5.4, .3)], .07, .014, 5, RAI)
    for x, z, H, L, s in ((-4.9, -3.35, 4.6, 2.7, 1), (4.7, -3.75, 4.9, 2.9, 4), (-1.9, -6.9, 4.4, 2.2, 7)): estandarte(m, V(x, 0, z), H, L, s)
    for x, z, L, n in ((-4.4, -4.5, 1.1, 5), (4.8, -4.4, 1.2, 5), (-6.2, -4.7, 1.6, 6), (6.6, -4.9, 1.7, 6), (-3.0, -6.6, .9, 5), (3.1, -6.7, 1.0, 5)):          # hojas grandes, dobladas por la lluvia
        for k in range(n): a = TAU*k/n + x; hoja_grande(m, V(x, -.35, z), uni(V(math.cos(a) + .5, 1.6 + .3*math.sin(k*2.1), math.sin(a))), L*(1 - .06*k), .20, [c_(h, .46) for h in ('#2f7a72', '#235f62', '#46937f', '#1a474e', '#5aa88c')], cae=.55, parte=k % 2)
    return m
def sello():
    m = Modelo('Sello', 3); m.jit, m.jit_p = 0, 0; materiales_t(m); m.pieza('A', (0, 0, 0)); dibuja_sello(m, True); return S._cosas(m)

# ------------------------------------------------------------------------------ las luces
def tormenta(g=0.0, ojo=None, clave=1.0, contra=1.0, relleno=1.0, fuego=1.0, lado=36, alto=40, aire=1.0, extra=()):
    """(luces, ambiente) mirando desde el azimut g: el fuego de los braseros por delante, tibio; el ojo de la tormenta por atrás, frío, que le corta los dos costados."""
    import pantera_luz as L
    a = (ojo or OJO)[0]; lz = [L.sol(g + lado, alto, hx('ffdcb4')*4.2*clave, 8), L.sol(g - 24, 12, hx('ffc48c')*1.25*clave, 14), L.sol(a + 36, 27, hx('9fd6ff')*4.6*contra, 7), L.sol(a - 40, 23, hx('78b2ff')*4.4*contra, 7), L.sol(g - 66, 14, hx('4a78d8')*.70*relleno, 18)]
    return lz + [L.farol(p, hx('ff9038')*2.0*s*fuego, .17*s) for p, s in LUGARES] + list(extra), L.ambiente(hx('3c5f9c')*.62*relleno, hx('4478ae')*.52*relleno, hx('3a3040')*.34*relleno, (a, (ojo or OJO)[1]), hx('86c8ff')*1.25*contra, 4, hx('24466f')*.42, .034*aire, 6)

# ------------------------------------------------------------------------------ el cielo
OJO = (180.0, 15.0, 11.0)          # azimut, altura y radio del ojo de la tormenta, en grados
def rama(P, rn, w, abre=.55, corta=.5, n=2):
    """Un rayo: [(puntos, anchos)] con sus ramas. P = desde y hasta, en cualquier plano."""
    P = [np.asarray(p, float) for p in P]; Q = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a); k = max(2, int(L/(w*9))); d = (b - a)/L; o = np.array([-d[1], d[0]])
        for i in range(1, k + 1): u = i/k; Q.append(a + (b - a)*u + (o*L/k*rn.uniform(-.55, .55) if i < k else 0))
    N = len(Q); R = [(Q, [w*(1 - .55*i/(N - 1)) for i in range(N)])]
    if n > 0:
        for _ in range(3 if n > 1 else 2):
            i = int(rn.uniform(.15, .85)*(N - 1)); d = Q[min(N - 1, i + 1)] - Q[i]; L = np.linalg.norm(Q[-1] - Q[0])*corta*rn.uniform(.35, .9); an = math.atan2(d[1], d[0]) + rn.choice((-1, 1))*rn.uniform(.35, abre + .35); R += rama([Q[i], Q[i] + np.array([math.cos(an), math.sin(an)])*L], rn, w*.46, abre, corta, n - 1)
    return R
def cielo(ojo=None, sem=5, oscuro=0.0, gira=0.0, rayo=1.0, lejos=1.0, luz=1.0, solo=None):
    """Los triángulos del fondo. solo: 'nubes', 'rayos' o 'montes', para filmar cada capa por su lado (las nubes giran, los rayos tiritan). ojo: (azimut, altura, radio). gira: vueltas de la tormenta. rayo: cuánto brilla la pupila. lejos: cuánto brillan los rayos del horizonte. luz: el ojo entero."""
    A, H, R_ = ojo or OJO; rn = np.random.default_rng(sem); T, E = [], []; ap = 1 - .82*oscuro; ce, el = math.radians(A), math.radians(H); c = V(math.sin(ce)*math.cos(el), math.sin(el), math.cos(ce)*math.cos(el)); de = uni(np.cross(c, Y)); up = np.cross(de, c)
    def D(r, w, d=60.0): r = np.radians(r); return (c*math.cos(r) + (de*math.cos(w) + up*math.sin(w))*math.sin(r))*d          # r y w medidos desde el ojo
    def XY(x, y, d=60.0): r = math.hypot(x, y); return D(r, math.atan2(y, x), d)
    def cara(P, co):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(np.asarray(co)*ap)
    C0, C1, C2, C3, C4 = (lin(h) for h in ('#060b1c', '#102044', '#1f497c', '#478ac2', '#d4edff')); az = np.random.default_rng(31)
    # atrás de todo, el claro: aire limpio y frío, más encendido al medio
    NE = 72; K = np.linspace(0, 1.36, 20)
    for i in range(len(K) - 1):
        k = (K[i] + K[i + 1])/2; co = mz(mz(lin('#e2f4ff')*.92, lin('#86c6ee')*.72, lim_(k*1.7)), lin('#2b6ca8')*.56, lim_(k*1.5 - .55))
        for j in range(NE): w0, w1 = TAU*j/NE, TAU*(j + 1)/NE; cara([D(R_*K[i], w0, 60), D(R_*K[i], w1, 60), D(R_*K[i + 1], w1, 60), D(R_*K[i + 1], w0, 60)], mz(C2*.8, co, .15 + .85*luz)*az.uniform(.982, 1.018))
    # la tormenta: tres brazos de nubes que giran y se abren, como gradas alrededor del claro. El canto que mira al ojo está encendido; el resto se va apagando
    BR, PA = 3, 2.75; lp = math.log(PA)/TAU; ESP = PA**(1/BR); wm = math.log(112/R_)/lp; W0 = -1.5; F_ = (0, .035, .10, .21, .36, .56, .78, 1.0)
    for b in range(BR):
        fz = TAU*b/BR + gira*TAU; w = W0; L_ = []
        while w < wm + 1.0: an = math.radians(az.uniform(15, 38)); L_.append((w, an, az.uniform(.75, 1.25))); w += an          # copos de nube, cada uno con su tamaño
        for w_, an, am in L_:
            n = max(5, int(math.degrees(an)/3.2)); U = [.5 - .5*math.cos(math.pi*(q/n)) for q in range(n + 1)]
            def borde(u): w = w_ + an*u; r = R_*math.exp(lp*w)*(1 + .028*math.sin(2.3*w + b)); return w, r*(1 - .235*am*an/.6*math.sqrt(max(0.0, 1 - (2*u - 1)**2))*.62)
            for q0 in range(n):
                (w0, r0), (w1, r1) = borde(U[q0]), borde(U[q0 + 1]); wc = (w0 + w1)/2; na = lambda w: suave(lim_((w - W0)/1.9)); ex = lambda w, r: r + (max(R_*math.exp(lp*w)*ESP*1.42, r*1.1) - r)*na(w); e0, e1 = ex(w0, r0), ex(w1, r1); f = (R_/max(R_, R_*math.exp(lp*wc)))**.80; d = 59.6 - 3.2*(wc - W0)/(wm - W0) - .015*b; te = 1 + .13*(1 - 2*(q0 + .5)/n)*math.cos(wc + fz - .6)
                for q in range(len(F_) - 1):
                    a, c_i = F_[q], F_[q + 1]; m_ = (a + c_i)/2; lo = mz(mz(C1, C0, lim_(1.5*(1 - f))), C2*.86, .85*f*lim_(1 - m_*1.35)); cc = mz(lo, mz(C3*.80, C2, lim_(1.5*(1 - f))), lim_(1 - m_/.30)*(.30 + .70*f)); cc = mz(cc, C4*(.40 + .60*f), lim_(1 - m_/.060)*(.10 + .90*f**1.7)*f**.9*(.25 + .75*luz)); ji = 1 + (.12 if q > 1 else .03)*(az.random() - .5)
                    cara([D(r0 + (e0 - r0)*a, w0 + fz, d), D(r1 + (e1 - r1)*a, w1 + fz, d), D(r1 + (e1 - r1)*c_i, w1 + fz, d), D(r0 + (e0 - r0)*c_i, w0 + fz, d)], cc*ji*te)
    ca = [len(T)]          # hasta acá, las nubes
    def trazo_(P, W, co, d=59.0):
        for i in range(len(P) - 1):
            t = P[i + 1] - P[i]; t = t/(np.linalg.norm(t) + 1e-9); o = np.array([-t[1], t[0]]); e = t*min(W[i], np.linalg.norm(P[i + 1] - P[i]))*.35; cara([XY(*(P[i] - e*(i > 0) + o*W[i]), d), XY(*(P[i] - e*(i > 0) - o*W[i]), d), XY(*(P[i + 1] + e - o*W[i + 1]), d), XY(*(P[i + 1] + e + o*W[i + 1]), d)], co)
    if rayo:          # el rayo que cae parado por el medio del ojo: es su pupila
        rr = np.random.default_rng(77); ys = np.linspace(R_*2.7, -H - 4, 22); xs = [R_*(.30*max(0, y/R_)/2.7 + (0 if i in (0, 21) else (-1)**i*rr.uniform(.018, .070))) for i, y in enumerate(ys)]; P = [np.array([x, y + (0 if i in (0, 21) else rr.uniform(-.05, .05)*R_)]) for i, (x, y) in enumerate(zip(xs, ys))]; W = [R_*float(np.interp(y/R_, (-1.2, 0, 1.0, 2.7), (.011, .019, .026, .034))) for y in ys]
        trazo_(P, [w*3.4 for w in W], lin('#9fd2f6')*.80*rayo, 56.3); trazo_(P, [w*1.9 for w in W], lin('#ffeec2')*1.5*rayo, 56.2); trazo_(P, W, lin('#fffaf0')*3.4*rayo, 56.1)
        for s, y, k in ((-1, 2.05, .9), (1, 1.62, 1.1), (-1, 1.20, 1.2), (1, .72, .9), (-1, .30, .8), (1, -.30, .7)):
            x = float(np.interp(-y*R_, [-q for q in ys], xs))
            for Q, w in rama([np.array([x, y*R_]), np.array([x + s*R_*rr.uniform(.45, .80)*k, y*R_ - R_*rr.uniform(.45, .80)*k])], rr, .017*R_, n=1): trazo_(Q, [v*2.8 for v in w], lin('#a9d8f8')*.75*rayo, 56.25); trazo_(Q, w, lin('#fff6de')*2.6*rayo, 56.05)
    if lejos:          # rayos lejanos, entre las nubes
        rr = np.random.default_rng(sem + 40)
        for x, y, dx, dy, w in ((-R_*2.6, R_*.9, -R_*.6, -R_*2.4, .16), (R_*3.0, R_*.6, R_*.4, -R_*2.2, .17), (R_*1.9, R_*2.6, R_*1.6, -R_*.6, .11), (-R_*3.6, R_*2.2, R_*1.2, -R_*.9, .11)):
            for Q, v in rama([np.array([x, y]), np.array([x + dx, y + dy])], rr, w, n=2): trazo_(Q, [z*2.6 for z in v], lin('#6fb4ea')*.55*lejos, 55.9); trazo_(Q, v, lin('#eef8ff')*1.6*lejos, 55.8)
    ca.append(len(T))          # hasta acá, los rayos
    # el horizonte: montes y torres rotas, a contraluz
    G = lambda a, e, d: _dir(a, e, d); bri = lambda a, e, k: lin('#7cc0ee')*k*math.exp(-((a - A)/26)**2)*lim_((e + 6)/16)
    def monte(P, co, d): [cara([G(a0, -14, d), G(a1, -14, d), G(a1, e1, d), G(a0, e0, d)], co*rn.uniform(.96, 1.04)) for (a0, e0), (a1, e1) in zip(P[:-1], P[1:])]
    AN = lambda p: np.arange(A - 100, A + 101, p); monte([(a, 3.0 + 2.2*math.sin(a*.13) + 1.1*math.sin(a*.37 + 1)) for a in AN(2.5)], lin('#2c588a')*.62, 55.5); monte([(a, 1.2 + 1.7*math.sin(a*.19 + 2) + .9*math.sin(a*.51)) for a in AN(2.0)], lin('#1a3a62')*.60, 54.5)
    def prang(a, w, h, co, d=53, roto=0.0):
        L = [(1.50, -14), (1.50, .2), (1.16, .4), (1.08, h*.17), (1.30, h*.185), (1.30, h*.205), (.96, h*.24), (.98, h*.38), (1.16, h*.395), (1.16, h*.415), (.88, h*.45), (.85, h*.56), (1.0, h*.575), (1.0, h*.59), (.72, h*.63), (.63, h*.73), (.72, h*.745), (.49, h*.79), (.32, h*.88), (.16, h*.92), (.10, h*.95), (.045, h*1.02), (0, h*1.16)]; L = [q for q in L if q[1] < h*(1.2 - roto)]; la = 1 if a < A else -1
        for (w0, e0), (w1, e1) in zip(L[:-1], L[1:]):
            for s0, s1, kk in ((-1, -.38, .72 if la > 0 else 1.0), (-.38, .38, .86), (.38, 1, 1.0 if la > 0 else .72)): k_ = (s0 > 0) == (la > 0) and s0*s1 > 0; cara([G(a + w*w0*s0, e0, d), G(a + w*w0*s1, e0, d), G(a + w*w1*s1, e1, d), G(a + w*w1*s0, e1, d)], (co*kk + (bri(a, e0, .20) if k_ else 0))*rn.uniform(.96, 1.04))
        if roto: w1, e1 = L[-1]; cara([G(a - w*w1, e1, d), G(a + w*w1, e1, d), G(a + w*w1*.5, e1 + h*.05, d), G(a - w*w1*.1, e1 + h*.015, d), G(a - w*w1*.6, e1 + h*.075, d)], co*.9)
        for s in (1, -1):
            for f, y in ((1.24, .21), (1.10, .42), (.95, .595)): y < 1.1 - roto and cara([G(a + s*w*f*.72, h*y, d - .1), G(a + s*w*f, h*y, d - .1), G(a + s*w*f*1.06, h*(y + .075), d - .1)], co*(1.35 if s == la else .85))
    K1, K2 = lin('#142f54')*.60, lin('#0f2444')*.60
    for a, w, h, r in ((-15.0, 2.2, 14.5, 0), (15.6, 2.1, 12.0, .52), (-22.0, 1.5, 9.0, .50), (22.0, 1.5, 10.5, 0), (-9.4, 1.05, 6.0, 0), (9.8, 1.0, 5.4, 0)): prang(A + a, w, h, K1, 53, r)
    for a, w, h, r in ((-33, 2.6, 15, .55), (33, 2.6, 16, 0), (-47, 2.8, 15, 0), (47, 2.8, 14, .5)): prang(A + a, w, h, K2, 51, r)
    def palma(a, e, s, co, d=47.0):          # palmeras dobladas por el viento, hacia +x de la foto
        v = -1.0; P = [(a - v*2.6*s*u*u, -14 + (e + 14)*u) for u in np.linspace(0, 1, 7)]; [cara([G(p[0] - .17*s, p[1], d), G(p[0] + .17*s, p[1], d), G(p2[0] + .13*s, p2[1], d), G(p2[0] - .13*s, p2[1], d)], co) for p, p2 in zip(P[:-1], P[1:])]; tx, ty = P[-1]
        for g in range(-50, 171, 22): g_ = math.radians(g); L = s*(3.2 + .6*math.sin(g*3)); pts = [(tx - v*(math.cos(g_)*L*u*.75 + 1.9*s*u*u), ty + math.sin(g_)*L*u*.75 - 1.0*s*u*u) for u in np.linspace(0, 1, 6)]; [cara([G(p[0], p[1] - .34*s*w0, d - .1), G(p2[0], p2[1] - .34*s*w1, d - .1), G(p2[0], p2[1] + .10*s*w1, d - .1), G(p[0], p[1] + .10*s*w0, d - .1)], co*rn.uniform(.9, 1.1)) for p, p2, w0, w1 in zip(pts[:-1], pts[1:], (.4, 1, 1, .8, .5), (1, 1, .8, .5, .05))]
    for a, e, s in ((-28, 6.5, 1.2), (28, 7.5, 1.25), (-40, 9, 1.6), (41, 8.5, 1.6), (-55, 10, 1.8), (56, 9, 1.8), (-19, 2.6, .8), (19, 2.8, .8)): palma(A + a, e, s, lin('#0a1930')*.62)
    monte([(a, -1.2 + .9*math.sin(a*.7) + .7*math.sin(a*1.7 + 2)) for a in AN(1.5)], lin('#0b1c36')*.62, 45)
    q = slice(None) if solo is None else dict(nubes=slice(0, ca[0]), rayos=slice(*ca), montes=slice(ca[1], None))[solo]; T, E = np.array(T[q]), np.array(E[q]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]; import pantera_luz as L; return L.de_colores((T, np.zeros((len(T), 3)), E))
_dir = S._dir

# ------------------------------------------------------------------------------ la lluvia
VIENTO = V(.34, -1.0, .05)
def lluvia(cuanto=1.0, n=900, sem=2, viento=None, largo=1.0, moja=1.0, cuerpo=(1.5, 9.0), col=(.80, .92, 1.0), libre=()):
    """Para foto(extra=...). Tres telones de agua (lejos, al medio y pegada a la cámara), las coronas donde pega en el piso y el filo de gotas que le salta a quien está parado abajo.
    cuerpo: entre qué distancias está el personaje, para que el agua le reviente en los hombros. libre: [(lugar, radio)] donde no cruza ninguna gota: la cara tiene que verse limpia."""
    import cv2
    d = uni(V(*(viento if viento is not None else VIENTO)))
    def pon(im, Z, CA):
        h, w = Z.shape; pos, r, u, f, foc = CA[:3], CA[3:6], CA[6:9], CA[9:12], CA[12]; rn = np.random.default_rng(sem); e = 8; suma = np.zeros((h, w), np.float32); esc = h/1000; LI = [(w/2 + float((np.asarray(p, float) - pos) @ r)/float((np.asarray(p, float) - pos) @ f)*foc, h/2 - float((np.asarray(p, float) - pos) @ u)/float((np.asarray(p, float) - pos) @ f)*foc, q/float((np.asarray(p, float) - pos) @ f)*foc) for p, q in libre]
        pr = lambda P: (lambda q, z: np.stack([w/2 + (q @ r)/z*foc, h/2 - (q @ u)/z*foc, z], -1))(P - pos, np.maximum((P - pos) @ f, .05)); linea = lambda L_, a, b, g, t: cv2.line(L_, (int(a[0]*2**4), int(a[1]*2**4)), (int(b[0]*2**4), int(b[1]*2**4)), int(g), t, cv2.LINE_AA, 4)
        for z0, z1, k, lar, gr, bri, bl in ((5.5, 13.0, 1.0, .34, 1, 88, .5), (2.4, 5.5, .42, .30, 1, 135, .6), (1.0, 2.2, .055, .20, 2, 120, 1.8)):
            C = np.zeros((h, w), np.uint8); m_ = int(n*k*cuanto); z = rn.uniform(z0, z1, m_); x, y = rn.uniform(-.05, 1.05, m_)*w, rn.uniform(-.10, 1.02, m_)*h; P0 = pos + f*z[:, None] + r*((x - w/2)/foc*z)[:, None] - u*((y - h/2)/foc*z)[:, None]; P1 = P0 + d*(lar*largo*rn.uniform(.6, 1.3, m_))[:, None]; a, b = pr(P0), pr(P1); br = rn.uniform(.45, 1.0, m_)*bri
            for i in range(m_):
                mx, my = int((a[i, 0] + b[i, 0])/2), int((a[i, 1] + b[i, 1])/2)
                if not (0 <= mx < w and 0 <= my < h) or Z[my, mx] < z[i] or any(math.hypot(mx - x_, my - y_) < q_ for x_, y_, q_ in LI): continue
                linea(C, a[i], b[i], br[i], max(1, int(round(gr*esc))))
            suma += cv2.GaussianBlur(C, (0, 0), max(.35, bl*esc)).astype(np.float32)/255
        C = np.zeros((h, w), np.uint8); m_ = int(520*moja); t, q = rn.uniform(0, TAU, m_), 6.2*np.sqrt(rn.random(m_)); P = np.stack([np.sin(t)*q, np.zeros(m_) + .012, CZ + np.cos(t)*q], -1); a = pr(P)          # las coronas del piso
        for i in range(m_):
            x, y, z = a[i]
            if not (0 <= x < w and 0 <= y < h) or z < .6 or abs(Z[int(y), int(x)] - z) > .10 + .02*z: continue
            s = foc/z*rn.uniform(.018, .042); g = rn.uniform(70, 190); [linea(C, (x + math.cos(k)*s*.25, y - .1*s), (x + math.cos(k)*s, y - math.sin(k)*s*1.1), g, 1) for k in (.5, 1.1, 1.65, 2.15, 2.7)]
            if rn.random() < .45: cv2.ellipse(C, (int(x*16), int(y*16)), (int(s*28), int(s*28*abs(float(f[1]))*1.0 + s*3)), 0, 0, 360, int(g*.55), 1, cv2.LINE_AA, 4)
        if moja:          # y donde le pega a él: el canto de arriba de los hombros, la cabeza y los brazos
            p = max(3, int(5*esc)); arriba = np.vstack([np.full((p, w), 99.0, np.float32), Z[:-p]]); borde = (Z > cuerpo[0]) & (Z < cuerpo[1]) & (arriba - Z > .45); ys, xs = np.nonzero(borde)
            if len(xs):
                for i in rn.choice(len(xs), min(len(xs), int(170*moja*cuanto**.5)), replace=False):
                    x, y = float(xs[i]), float(ys[i]) - p*.6; s = foc/float(Z[ys[i], xs[i]])*(.008 + .024*rn.random()**2.2); g = rn.uniform(60, 190)
                    for _ in range(int(rn.integers(1, 4))): k = rn.uniform(.35, 2.6); linea(C, (x + math.cos(k)*s*.2, y - math.sin(k)*s*.2), (x + math.cos(k)*s, y - math.sin(k)*s), g, 1)
        suma += cv2.GaussianBlur(C, (0, 0), .45*esc).astype(np.float32)/255*.9; return im + suma[..., None]*np.asarray(col, np.float32)*.46
    return pon
def juntos(*F):
    F = [q for q in F if q is not None]
    def pon(im, Z, CA):
        for q in F: im = q(im, Z, CA)
        return im
    return pon
def restos(n=60, sem=3, lo=(-3, .2, -2.5), hi=(3, 3.8, 1.8), libre=None):
    """Lo que se lleva el viento: hojas oscuras y chispas de los braseros, todo corriendo hacia +x."""
    az = np.random.default_rng(sem); T, C, E = [], [], []
    for i in range(n):
        p = V(*[az.uniform(a, b) for a, b in zip(lo, hi)]); hoja = i % 3 != 0
        if libre is not None and np.linalg.norm((p - np.asarray(libre[0], float))[:2]) < libre[1]: continue
        R = giro(*az.uniform(0, 360, 3)); r = az.uniform(.028, .060) if hoja else az.uniform(.008, .018); P = [R @ V(0, -1.2, 0)*r, R @ V(.42, -.05, .24)*r, R @ V(0, 1.3, 0)*r, R @ V(-.42, -.05, .24)*r]; c = hx(('#3a6a5a', '#51452e', '#2c5054')[i % 3])*.62 if hoja else hx(('#ffb347', '#ff7a2a', '#ffd98a')[(i//3) % 3])
        for a, b, d, k in ((0, 1, 2, 1.0), (0, 2, 3, .80)): T.append([p + P[a], p + P[b], p + P[d]]); C.append(c*k*1.2 if hoja else c*.1); E.append(c*0 if hoja else c*1.8)
    import pantera_luz as L; return L.de_colores((np.array(T).reshape(-1, 3, 3), np.array(C).reshape(-1, 3), np.array(E).reshape(-1, 3)))
