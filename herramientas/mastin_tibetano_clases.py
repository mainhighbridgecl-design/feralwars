"""El Mastín tibetano con sus otras dos clases, Berserker y Chamán: la ropa y las armas, sobre los mismos huesos y el mismo cuerpo de mastin_tibetano_vivo.py.

  Berserker   La avalancha le partió la puerta en dos, y con cada mitad se hizo un hacha. Pelea a pelo: correas, la cadena de la puerta en el brazo, los clavos en el hombro,
              cuernos de yak y, en el cachete, la patita roja que le pintó un cachorro para la suerte. La aldaba de oro, que se salvó, la lleva en el pecho.
  Chamán      El viejo chamán del refugio le enseñó a escuchar a la montaña. Lleva su tótem, con las tres caras que la cuidan (el oso, la lechuza y el yak) y el farol
              colgando; una corona de ramas donde un pajarito hizo su nido, y él camina derecho para no despertarlo.

Cada pieza va en una ranura nueva: «arma_berserker», «casco_chaman»… Debajo se le ve su propio pelo («sin_casco», «sin_armadura»…), menos al Chamán en el pecho, que
va tapado. Los adornos de legendario (guirnaldas, sol, copos) son los de siempre; los cristales de épico van en cada cosa suya.
"""
import math, random
import numpy as np
import mastin_tibetano as MC, mastin_tibetano_vivo as G, mastin_tibetano_pelaje as PJ
from mastin_tibetano_vivo import *
from placas import *
from mastin_tibetano_copias import GV
viste, reusa, cristal, ranura_de = G.viste, G.reusa, GV.cristal, G.ranura_de
BERS, CHAM = 'berserker', 'chaman'

H0, H1, H2, H3, H4 = c_('#8d95a6', '#565d6e', '#383d4b', '#242833', '#14161d')                                          # hierro negro de la puerta
B0, B1, B2, B3 = c_('#efe2c2', '#c9ae84', '#8a6a48', '#46322a')                                                         # cuerno de yak
S0, S1, S2, S3 = c_('#e2473a', '#b3242a', '#7c1522', '#470c18')                                                         # rojo de guerra
K0, K1, K2, K3 = c_('#77717f', '#4b4653', '#2d2a34', '#17151b')                                                         # pelo de yak, negro frío: que no se pierda contra el suyo


# ------------------------------------------------------------------------------ ayudas
def toca(m, piezas, O, D, slots=('', 'sin_armadura', 'sin_pantalones', 'sin_zapatos', 'sin_casco'), tmax=3.0):
    """Rayos contra lo que se le ve a pelo: el cuerpo y su pelaje, sin la ropa de Paladín."""
    guarda = {n: m.piezas[n]['caras'] for n in piezas}
    for n in piezas: m.piezas[n]['caras'] = [f for f in guarda[n] if ranura_de(f[3]) in slots]
    try: return m.pegar(list(piezas), O, D, tmax)
    finally:
        for n in piezas: m.piezas[n]['caras'] = guarda[n]
def sobre(m, piezas, gy, eje, alza=.012, suaviza=3, **k):
    """Una línea que rodea el cuerpo por encima del pelo: gy = [(grados, alto)], eje(y) = el centro a esa altura. Devuelve [(punto, normal)]."""
    O = [np.asarray(eje(y), float) + polar(g)*1.2 for g, y in gy]; D = [-polar(g) for g, y in gy]; q = toca(m, piezas, O, D, **k); r = np.array([np.linalg.norm((x[0] - np.asarray(eje(y), float))*V(1, 0, 1)) if x else np.nan for x, (g, y) in zip(q, gy)])
    i = np.arange(len(r)); ok = ~np.isnan(r); r = np.interp(i, i[ok], r[ok]); R_ = np.array([r[max(0, j - suaviza):j + suaviza + 1].max() for j in i]); R_ = np.convolve(np.pad(R_, suaviza, mode='edge'), np.ones(2*suaviza + 1)/(2*suaviza + 1), 'valid')
    return [(np.asarray(eje(y), float) + polar(g)*(a + alza), polar(g)) for (g, y), a in zip(gy, R_)]
def correa(m, P, w, g, col, mat='Pelo', **k):
    """Una cinta gruesa sobre [(punto, normal)]."""
    A = []
    for i, (p, n) in enumerate(P): d = uni(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]); S = uni(np.cross(n, d)); n = uni(n - d*np.dot(n, d)); A.append(np.array([p - S*w - n*.012, p - S*w*.90 + n*g, p + S*w*.90 + n*g, p + S*w - n*.012]))
    m.loft(A, col, mat, **{'jit': .05, **k})
def clavo(m, p, d, L, r, col=None, base=True):
    """Un clavo de los de la puerta: cuadrado, forjado a mano, con su arandela."""
    d = uni(d); S, N = marco(d); q = lambda h, k: np.array([p + d*h + (S*x + N*y)*r*k for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); c = col or (lambda u, k, cc, n: mz(H2, H0, min(1, max(0, .35 + .55*n[1] + .18*(k % 2)))))
    if base: m.loft([q(-.006, 1.75), q(.010, 1.75), q(.016, 1.35)], lambda u, k, cc, n: mz(H4, H2, .5 + .5*n[1]), 'Metal', jit=.04)
    m.loft([q(.006, 1.0), q(L*.35, .80), q(L, .03)], c, 'Metal', (False, True), jit=.04)
def eslabones(m, P, r, g, col, n=9, n2=4, arriba=Y):
    """Una cadena por los puntos P, un eslabón de canto y otro de cara."""
    P = [np.asarray(p, float) for p in P]; s = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])])]; k = max(2, int(round(s[-1]/(r*1.45)))); en = lambda x: np.array([np.interp(x, s, [p[i] for p in P]) for i in range(3)])
    for i in range(k + 1): x = s[-1]*i/k; c = en(x); d = uni(en(min(s[-1], x + .01)) - en(max(0, x - .01))); S, N = marco(d, arriba); e = S if i % 2 else N; aro(m, c, e, r*.80, g, col, 'Metal', n=n, n2=n2, arriba=uni(np.cross(d, e)), r2=r*1.12)
def patita(m, p, n, r, col, arriba=Y, alto=.004, mat='Pelo', gira=0.0):
    """La pata de un cachorro, pintada con el dedo."""
    n = uni(n); U = uni(np.asarray(arriba, float) - n*np.dot(arriba, n)); U = eje_giro(n, math.radians(gira)) @ U; S = np.cross(U, n)
    for x, y, a in ((0, -.35, .60), (-.80, .40, .27), (-.29, .88, .28), (.29, .88, .28), (.80, .40, .27)): m.gema(p + (S*x + U*y)*r, n, a*r, alto, col, mat, n=8, h2=.012, arriba=U)


# ============================================================================== BERSERKER
def ejes_hacha(l):
    """(puño, hacia la cabeza del hacha, hacia el filo, de costado). La derecha va en el hueso de la maza; la izquierda, en el de la puerta."""
    if l == 'I': return G._ejes_arma()
    O, S, U, N, c = G._ejes_puerta(); a = uni(-S) if np.dot(-S, Z) > np.dot(S, Z) else uni(S); f = uni(-U); return O, a, f, uni(np.cross(a, f))
def hacha(m, l):
    """Media puerta en un mango de fresno: tablas, trancas de hierro y clavos, con el canto de afuera forjado en filo. La de la derecha se quedó con la mirilla; la de la
    izquierda, con las rayas de lo que crecían los cachorros."""
    O, a, f, n = ejes_hacha(l); kh = lambda u: u if u < .10 else .10 + (u - .10)*1.12; q = lambda u, x=0.0, z=0.0: O + a*kh(u) + f*x*(1 if abs(x) < .06 else 1.16) + n*z; m.en('Mandoble' if l == 'I' else 'Puerta'); az = random.Random(31 if l == 'I' else 47); fi = lambda u, i, c, nn: mz(H3, H1, min(1, max(0, .40 + .55*nn[1] + .12*(i % 2))))
    # el mango, un poco curvo, con cuero y una vuelta de cadena rota en la punta
    cv = lambda u: .030*math.cos((u - .10)*3.2) - .026; us = np.linspace(-.275, .74, 11); m.tubo([q(u, cv(u)) for u in us], [.0330 if u < .2 else .0360 for u in us], lambda u, i, c, nn: mz(M3, M1, .30 + .40*(i % 2) + .2*nn[1]), n=8, jit=.07)
    for i, u in enumerate(np.arange(-.205, .195, .042)): m.loft([ovalo(q(u + h, cv(u)), f, n, r, r, n=9, p=2.2, fase=.5) for h, r in ((-.025, .032), (-.015, .0425), (.015, .0435), (.025, .033))], (L2, S2, L3)[i % 3], jit=.06)
    m.loft([ovalo(q(u, cv(u)), f, n, r, r, n=8, p=2.4, fase=.5) for u, r in ((-.310, .026), (-.297, .050), (-.255, .054), (-.237, .038))], fi, 'Metal', jit=.03); aro(m, q(-.342, cv(-.33)), n, .034, .0110, H1, n=11, n2=5, arriba=a)
    # las tablas: tres, ninguna igual, rotas por abajo
    lado = [(.012, .300, -1), (.012, .815)]; arriba_ = [(.075, .835), (.160, .815), (.240, .765), (.305, .690)]; roto = [(.330, .245), (.300, .290), (.262, .185), (.225, .262), (.190, .205), (.150, .285), (.110, .175), (.070, .250), (.012, .215)]; T = region([(.012, .815)] + arriba_ + [(.330, .600)] + roto)
    esq = region([(x, u) for x, u in [(-.052, .800), (-.052, .270), (.012, .270), (.012, .800)]])
    for s in (1, -1):
        fs = superficie(lambda x, u, s=s: q(u, x, s*.040), lambda x, u, s=s: q(u, x, 0))
        for i, (x0, x1) in enumerate(((.010, .116), (.120, .224), (.228, .332))):
            co = (M1, M2, mz(M1, M2, .4))[(i + (s > 0)) % 3]; placa(m, fs, region([(x0, .10), (x1, .10), (x1, .90), (x0, .90)]).intersection(T), du=.108, dv=.17, grosor=.036, col=lambda x, u, p, nn, d, co=co: mz(co, M3, .75) if d < .007 else mz(co, M0, az.uniform(0, .32)), mat='Pelo', esc=(1, 1), desfase=(x0, az.uniform(0, .1)), jit=.09, canto=lambda *z: M3)
            for _ in range(2): x = (x0 + x1)/2 + az.uniform(-.030, .030); u = az.uniform(.33, .60); L = az.uniform(.08, .17); m.trazo([(q(u + L*t, x + .004*math.sin(t*6), s*.0405), n*s) for t in np.linspace(0, 1, 5)], .0040, .0030, M3, 'Pelo')
        # el lomo, contra el mango, y las dos trancas que lo abrazan
        for u0 in (.345, .655):
            pl = [(-.070, u0 - .040), (.232, u0 - .034), (.282, u0 - .012), (.282, u0 + .012), (.232, u0 + .034), (-.070, u0 + .040)]; bisel(m, fs, pl, [(0, 0), (.008, .014), (.020, .017)], .13, .06, lambda x, u, p, nn, d=0: mz(H3, H1, min(1, max(0, .42 + .50*nn[1]))), esc=(1, 1))
            for x in (.040, .130, .215): m.gema(q(u0, x, s*.056), n*s, .0170, .013, H0, 'Metal', n=6)
        # el golpe de la avalancha: tres rayones
        if l == 'I': [m.trazo([(q(.555 - .17*t + .020*i, .070 + .045*i + .055*t, s*.0405), n*s) for t in np.linspace(0, 1, 6)], .0080, .0045, M4, 'Pelo', lambda w: math.sin(math.pi*(.08 + .84*w))**.6) for i in range(3)] if s < 0 else None
        else:
            for i, (u, k) in enumerate(((.440, 0), (.480, 1), (.520, 0), (.572, 1))): m.trazo([(q(u + .003*math.sin(t*4), .050 + .085*t, s*.0408), n*s) for t in np.linspace(0, 1, 5)], .0062, .0042, C0, 'Pelo', lambda w: .8); k and patita(m, q(u + .004, .172, s*.0400), n*s, .0230, C0, arriba=a)
    if l == 'I':                                                                                                       # la mirilla, con el arco roto por el medio, y sus rejas
        v = lambda k: [(.055 - k, .452 - k), (.200 + k, .452 - k), (.200 + k, .520), (.170 + k*.7, .570 + k*.6), (.115, .592 + k), (.055 - k, .592 + k)]
        for s in (1, -1): fs = superficie(lambda x, u, s=s: q(u, x, s*.043), lambda x, u, s=s: q(u, x, 0)); placa(m, fs, v(0), du=.08, dv=.07, grosor=.010, col=lambda *z: H4, mat='Pelo', esc=(1, 1), cara_interior=False); ribete(m, fs, v(.006), .0125, oro, cerrada=True, alza=.004, paso=.06, esc=(1, 1), n=6); [m.tubo([q(.450, x, s*.052), q(.585, x, s*.052)], [.0105]*2, H1, 'Metal', n=6) for x in (.100, .152)]
    # el canto de afuera, forjado: una media luna que se sale por arriba y por abajo
    arc = [(.225, .905), (.330, .845), (.415, .740), (.462, .610), (.470, .480), (.440, .350), (.380, .235), (.290, .150)]; den = [(.215, .842), (.290, .765), (.330, .680), (.345, .590), (.348, .480), (.338, .370), (.305, .275), (.262, .200)]; K_ = 15; ta = np.linspace(0, 1, K_); cu = lambda L, t: curva([(i/(len(L) - 1), V(x, u, 0)) for i, (x, u) in enumerate(L)], t); A = []
    for t in ta:
        e, d = cu(arc, t), cu(den, t); k = math.sin(math.pi*(.10 + .80*t))**.5; g = .046*k; me = mz(d, e, .58); A.append(np.array([q(d[1], d[0], g), q(me[1], me[0], g*.62), q(e[1], e[0], 0), q(me[1], me[0], -g*.62), q(d[1], d[0], -g)]))
    m.loft(A, lambda u, i, c, nn: (mz(A1, A0, az.uniform(.4, 1)) if i in (1, 2) else mz(H2, H0, min(1, max(0, .40 + .45*nn[1] + az.uniform(-.1, .1))))), 'Metal', jit=.05)
    for s in (1, -1): m.tubo([q(cu(den, t)[1], cu(den, t)[0] - .002, s*.046*math.sin(math.pi*(.10 + .80*t))**.5) for t in ta], [.0100]*K_, lambda u, i, c, nn: mz(H3, H1, .5 + .4*nn[1]), 'Metal', n=5)
    # atrás, el perno de la bisagra, que quedó en punta; arriba, un casquillo
    for u in (.345, .655): m.caja(q(u, -.052, 0), f, a, n, (.030, .046, .052), fi, 'Metal', b=.3)
    clavo(m, q(.500, -.040), -f, .155, .030); m.loft([ovalo(q(u, cv(u)), f, n, r, r, n=8, p=2.4, fase=.5) for u, r in ((.700, .044), (.715, .052), (.765, .050), (.782, .030), (.790, .010))], fi, 'Metal', jit=.03)

def trapo_hacha(m):
    """Del mango de la derecha cuelga un pedazo de la cadena y un trapo rojo."""
    O, a, f, n = G._ejes_arma(); A = O - a*.376; m.en('Borla'); e = random.Random(5); [guedeja(m, A + (f*math.cos(t) + n*math.sin(t))*.010, uni(-Y*.9 + (f*math.cos(t) + n*math.sin(t))*.4), -Y, f*math.cos(t) + n*math.sin(t), .190*e.uniform(.7, 1.15), .024, .010, S2, S0 if i % 2 else S1, ese=.3) for i, t in enumerate(np.linspace(0, 2*math.pi, 6)[:-1])]

EJE_T = lambda y: V(0, y, .010)
def correas(m):
    """Dos correas cruzadas y, donde se juntan, la aldaba de oro: es lo único de la puerta que quedó entero."""
    pz = ('Pecho', 'Torso', 'Cadera'); m.en('Pecho')
    for sg in (1, -1):
        gy = [(sg*(-46 + 118*t), 1.405 - .500*t) for t in np.linspace(0, 1, 23)]; P = sobre(m, pz, gy, EJE_T, .004 if sg > 0 else -.010); correa(m, P, .046, .020, lambda u, k, c, n: L3 if k in (0, 2) else mz(L2, L1, .30 + .5*n[1]))
        for i in range(2, 22, 3):
            if abs(i - 9) > 2: p, n = P[i]; m.gema(p + n*.018, n, .0165, .013, H0, 'Metal', n=5)
    p, n = sobre(m, pz, [(g, 1.190) for g in (-8, -4, 0, 4, 8)], EJE_T, .020)[2]; n = uni(n + Y*.06); disco(m, p + n*.004, n, .118, .016, H2, n=14, col_canto=H0); aro(m, p + n*.016, n, .108, .0110, oro, 'Metal', n=20, n2=6); MC.aldaba(m, p + n*.030, n, Y, .078)

def hombro_clavos(m):
    """En el hombro izquierdo, una copa de hierro negro con los clavos de la puerta para afuera. El derecho va a pelo, con una correa."""
    H = HOMBRO; ex = uni(V(1, .24, 0)); ey = uni(np.cross(Z, ex)); k = 1.27; c = H + V(.040, .004, 0); m.en('HombreraD'); az = random.Random(2)
    cu = lambda y, a, b: ovalo(c + ey*y*k, ex, Z, a*k, b*k, n=16, p=2.3, fase=.5); m.loft([cu(-.050, .200, .214), cu(.020, .214, .228), cu(.085, .196, .210), cu(.140, .148, .160), cu(.170, .080, .090), cu(.180, .024, .028)], lambda u, q, cc, n: mz(H4, H1, min(1, max(0, .24 + .52*n[1] + .12*n[2] + az.uniform(-.06, .06)))), 'Metal', jit=.05)
    P = [c + ey*(-.050)*k + (ex*math.cos(t)*.206 + Z*math.sin(t)*.220)*k for t in np.linspace(0, 2*math.pi, 23)]; m.tubo(P, [.0170]*23, lambda u, q, cc, n: mz(L3, L1, .5 + .4*n[1]), 'Pelo', n=6, tapas=(False, False), jit=.05)
    for t, h, L, r in ((90, .050, .220, .033), (46, .095, .250, .035), (-90, .050, .220, .033), (-46, .095, .250, .035), (0, .030, .270, .038), (4, .142, .320, .040), (128, .120, .210, .030), (-128, .120, .210, .030)):
        w = math.radians(t); ra = float(np.interp(h, (-.05, .02, .085, .14, .17), (.200, .214, .196, .148, .080))); d = ex*math.cos(w) + Z*math.sin(w); p = c + (ey*h + d*ra)*k; clavo(m, p, uni(d*(.85 - h*2) + ey*(.42 + h*5.5)), L, r)
    m.en('HombreraI'); H = HOMBRO*V(-1, 1, 1); ex = uni(V(-1, .24, 0)); f = lambda t, r: H + (Y*math.cos(t)*1.02 + Z*math.sin(t))*r + ex*(.075 + .030*math.cos(t))
    P = [(f(t, .262), uni(Y*math.cos(t) + Z*math.sin(t) + ex*.25)) for t in np.linspace(-2.6, 2.6, 25)]; correa(m, P, .040, .020, lambda u, k, c, n: L3 if k in (0, 2) else mz(L2, L1, .3 + .5*n[1])); [m.gema(p + n*.019, n, .0150, .012, H0, 'Metal', n=5) for p, n in P[2::3]]

def brazos_guerra(m):
    """La cadena de la puerta, enrollada en el brazo izquierdo; en el derecho, trapos rojos y una muñequera con clavos."""
    C, W = CODO, MUNECA; e = uni(W - C); S, N = marco(e, V(1, .35, -.35)); m.en('AntebrazoD'); vu = 2.4; r = lambda t: RA(t) + .056
    eslabones(m, [mz(C, W, t) + (S*math.cos(a) + N*math.sin(a))*r(t) for t, a in ((.22 + .56*i/60, 2*math.pi*vu*i/60) for i in range(61))], .046, .0135, lambda u, k, c, n: mz(H2, H0, min(1, max(0, .5 + .5*n[1]))), arriba=e)
    for t in (.10, .88): q = lambda tt, k_: ovalo(mz(C, W, tt), S, N, RA(tt) + k_, RA(tt) + k_, n=13, p=2.2, fase=.5); m.loft([q(t - .050, .026), q(t - .036, .056), q(t + .036, .054), q(t + .050, .026)], lambda u, k, c, n: L3 if k % 3 == 0 else L2, jit=.06)
    C, W = (x*V(-1, 1, 1) for x in (CODO, MUNECA)); e = uni(W - C); S, N = marco(e, V(-1, .35, -.35)); m.en('AntebrazoI'); az = random.Random(6)
    for i, t in enumerate(np.arange(.20, .72, .080)): q = lambda tt, r_: np.array([p + e*.018*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W, tt)), S) for p in ovalo(mz(C, W, tt), S, N, r_, r_, n=13, p=2.2, fase=.5)]); r_ = RA(t) + .044; m.loft([q(t - .050, r_ - .020), q(t - .034, r_ + .002), q(t + .034, r_), q(t + .050, r_ - .022)], S1 if i % 2 else S2, jit=.07)
    for x, L in ((.30, .200), (.62, .150)): p = mz(C, W, .22) + (S*math.cos(x*9) + N*math.sin(x*9))*(RA(.22) + .046); guedeja(m, p, uni(-e*.2 - Y*.8 + (p - mz(C, W, .22))*2), -Y, uni(p - mz(C, W, .22)), L, .030, .008, S2, S0, ese=.4)      # las puntas del trapo
    q = lambda tt, k_: ovalo(mz(C, W, tt), S, N, RA(tt) + k_, RA(tt) + k_, n=13, p=2.2, fase=.5); m.loft([q(.74, .030), q(.76, .062), q(.95, .058), q(.97, .030)], lambda u, k, c, n: mz(L3, L2, .5 + .4*n[1]), jit=.05); [clavo(m, mz(C, W, .855) + (S*math.cos(a) + N*math.sin(a))*(RA(.855) + .056), S*math.cos(a) + N*math.sin(a), .060, .0135) for a in np.arange(8)*math.pi/4 + .3]

def tela_f(Q, centro, grosor=.019):
    """La frazada como superficie: f(a lo ancho 0..1, de arriba abajo 0..1) -> (punto de afuera, normal)."""
    F_, C_ = Q.shape[:2]; CO = C_//2; du, dv = np.gradient(Q, axis=1), np.gradient(Q, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True)); N *= np.sign(np.sum(N*(Q - centro), axis=2).mean() or 1)
    def f(v, u):
        x, y = (min(CO - 1.001, max(0, v*2*(CO - 1))) if v < .5 else min(C_ - 1.001, CO + (v - .5)*2*(CO - 1))), min(F_ - 1.001, max(0, u*(F_ - 1))); i, j = int(y), int(x); a, b = y - i, x - j; w = ((1 - a)*(1 - b), (1 - a)*b, a*(1 - b), a*b); I = ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)); n = uni(sum(k*N[q] for k, q in zip(w, I))); return sum(k*Q[q] for k, q in zip(w, I)) + n*grosor, n
    return f
ANCHO_M, LARGO_M, TAJO = AN_M*1.10, LM, 7/18
def capa_rota(m):
    """Lo que quedó de la frazada: roja oscura, hecha jirones, con el zarpazo de la avalancha. No la cambia por nada."""
    Q = FINA['Q']; f = tela_f(Q, V(0, 1.1, 0)); m.en('Manta'); esc = (ANCHO_M, LARGO_M); az = random.Random(12)
    for lado in (0, 1):
        v0, v1 = (.0, .497) if lado == 0 else (.503, 1.0); n = 9; pu = []
        for i in range(n + 1):                                                                                          # el borde de abajo, en puntas
            v = v0 + (v1 - v0)*i/n; ex = abs(v - .5)*2; pu.append((v, .80 - .20*ex + az.uniform(-.045, .045) + (.090 if i % 2 else -.060)))
        R_ = region([(v0, .0), (v1, .0)] + pu[::-1])
        for (a, b, L, w) in (((.16, .34, .20, .013), (.215, .30, .30, .015), (.275, .33, .22, .013)) if lado == 0 else ((.78, .46, .13, .011),)): R_ = R_.difference(region([(a, b), (a + w, b + L*.35), (a + w*.9 + .02, b + L), (a - w*.2 + .008, b + L*.45)]))      # el zarpazo
        def tono(v, u, p, nn, d):
            if d < .012: return S3
            if u < .10: return S3
            if d < .034: return mz(S3, H4, .4)
            zz = abs(((v*22) % 2) - 1); fr = abs(u - (.34 + .035*zz)); return H4 if fr < .016 else mz(S3, S2, .5) if fr < .036 else mz(S2, S1, .20 + .30*(int(u*17) % 2) + .25*(int(v*27) % 2))
        placa(m, f, R_, du=1/26, dv=1/18, grosor=.017, col=tono, mat='Pelo', esc=esc, jit=.08)
    for lado in (0, 1):                                                                                                 # hilos sueltos en las puntas
        for i in range(14): v = (.02 if lado == 0 else .52) + .46*(i + az.random())/14; p, nn = f(v, .60 + .18*(1 - abs(v - .5)*2)); q, _ = f(v, .52 + .18*(1 - abs(v - .5)*2)); d = uni(p - q); m.mechon(p - nn*.012, uni(d + V(az.uniform(-.2, .2), 0, 0)), .11*az.uniform(.7, 1.3), .010, .006, S3, S1, arriba=nn, quilla=.8)

def cuernos(m):
    """Una banda de hierro con dos cuernos de yak. El izquierdo se lo quebró contra una piedra, y le puso una punta de fierro."""
    m.en('Casco'); cz = -.045; pu = lambda t, dy, k: h_(math.cos(t)*.352*k, .176 + .128*max(0, math.sin(t))**1.7 + dy, cz + math.sin(t)*(.232 if math.sin(t) > 0 else .336)*k); T_ = np.linspace(0, 2*math.pi, 31)[:-1]
    A = [np.array([pu(t, dy, k) for t in T_]) for dy, k in ((-.036, .97), (-.032, 1.030), (.032, 1.030), (.036, .97))]; m.loft(A, lambda u, k, c, n: mz(H4, H1, min(1, max(0, .35 + .5*n[1] + .22*n[2]))), 'Metal', (False, False), jit=.05)
    for t in np.linspace(.35, math.pi - .35, 6): m.gema(pu(t, 0, 1.035), uni(V(math.cos(t), .1, math.sin(t))), .0170, .013, G1, 'Metal', n=6)
    anc = lambda u, k, c, n: mz(B3, B2, min(1, u*2.4)) if u < .42 else mz(B2, B0, min(1, (u - .42)/.50))
    for sg in (1, -1):
        L = [V(.300, .215, -.035), V(.400, .222, -.030), (.505, .262, -.012), (.590, .350, .020), (.618, .470, .050), (.590, .585, .060), (.520, .672, .045)]; L = [h_(sg*x, y, z) for x, y, z in L]; cl = [(i/(len(L) - 1), p) for i, p in enumerate(L)]; fin = 1.0 if sg < 0 else .66; K_ = 17; us = np.linspace(0, fin, K_)
        m.tubo([curva(cl, u) for u in us], [(.092*(1 - u)**.72 + .006)*(1 + (.055 if i % 2 else -.02)*(u < .75)) for i, u in enumerate(us)], anc, 'Pelo', n=9, jit=.05); d0 = uni(L[1] - L[0]); c = curva(cl, .06); S, N = marco(d0); m.loft([ovalo(c + d0*h, S, N, r, r, n=12, p=2.2, fase=.5) for h, r in ((-.020, .088), (-.012, .106), (.030, .102), (.040, .084))], lambda u, k, cc, n: mz(H3, H1, .4 + .5*n[1]), 'Metal', jit=.04)
        if sg > 0:
            p, d = curva(cl, .66), uni(curva(cl, .70) - curva(cl, .62)); S, N = marco(d); m.loft([ovalo(p + d*h, S, N, r, r, n=9, p=2.2, fase=.5) for h, r in ((-.060, .046), (-.050, .056), (-.010, .050), (.060, .030), (.115, .004))], lambda u, k, cc, n: mz(H2, H0, min(1, max(0, .45 + .5*n[1]))), 'Metal', jit=.05); [m.gema(p - d*.030 + (S*math.cos(a) + N*math.sin(a))*.050, S*math.cos(a) + N*math.sin(a), .010, .008, G1, 'Metal', n=5) for a in np.arange(4)*math.pi/2]
        else:                                                                                                          # del entero cuelga un cordón rojo con una cuenta
            p = curva(cl, .52) - Y*.030; m.tubo([p, p - Y*.060 + V(-.01, 0, .01), p - Y*.125], [.0075, .0070, .0065], S1, 'Pelo', n=5); bola(m, p - Y*.142, .021, G1, 'Metal', n=7); [m.mechon(p - Y*.155, uni(-Y + V(x, 0, z)), .070, .012, .007, S2, S0, arriba=Z) for x, z in ((.15, .1), (-.15, .1), (0, -.15))]
    p, n = toca(m, ('Cabeza', 'HocicoD'), [h_(.262, -.070, 1.0)], [V(-.10, 0, -1)])[0]; n = uni(n + V(.25, .1, .6)); patita(m, p + n*.010, n, .060, lambda u, k, c, nn: mz(S1, S0, .5 + .4*nn[1]), arriba=Y, alto=.006, gira=-14)

def cinto_guerra(m):
    """Cinturón ancho, la cerradura rota de hebilla y, alrededor, tiras de cuero con pelo de yak."""
    m.en('Cinto'); q = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 27)[:-1]]); m.loft([q(.806, .040), q(.816, .066), q(.922, .062), q(.934, .038)], lambda u, k, c, n: mz(L3, L2, .5 + .4*n[1]), jit=.06); f = superficie(lambda g, y: P_C(g, y, .067), lambda g, y: P_C.eje(y))
    for g in range(-165, 181, 22):
        if abs(g) > 24: p, n = f(g, .868); clavo(m, p, n, .034, .0150)
    fh = superficie(lambda x, y: P_C(x/.0061, .866 + y*.6, .078) + V(0, y*.4, 0), lambda x, y: V(0, .86, 0)); B = linea([(-.098, -.090), (.070, -.090), (.104, -.050), (.098, .088), (-.060, .096), (-.104, .060)], cerrada=True, n=1); placa(m, fh, B, du=.05, dv=.05, grosor=.030, col=lambda u, v, p, n, d: H0 if d < .009 else mz(H3, H1, .30 + .5*n[1]), esc=(1, 1), jit=.07); ribete(m, fh, B, .0110, oro, cerrada=True, alza=.004, n=5)
    o, n = fh(0, .014); m.gema(o + n*.002, n, .026, .006, H4, 'Pelo', n=10, h2=.002); m.caja(o - Y*.040 + n*.002, X, Y, n, (.0105, .030, .005), H4, b=.2); aro(m, o + n*.004, n, .034, .0065, oro, 'Metal', n=12, n2=5); [m.gema(fh(x, y)[0] + n*.004, n, .012, .010, G1, 'Metal', n=5) for x, y in ((-.074, -.066), (.070, -.062), (.072, .062), (-.072, .062))]
    az = random.Random(15)
    for i, (g, w, L) in enumerate(((36, .100, .250), (-36, .100, .270), (74, .104, .255), (-74, .104, .240), (112, .104, .235), (-112, .104, .250))):
        d = polar(g); A = P_C(g, .840, .066); m.en(f'Faldon{i}'); s_ = uni(np.cross(Y, d)); fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x*(1 + .16*t) - Y*L*t + d*(.24*L*t + .012 - (x/.11)**2*.018), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2)
        bo = [(-w, .0), (w, .0), (w*.96, .78), (w*.62, .94), (w*.36, .80), (w*.05, 1.0), (-w*.30, .84), (-w*.66, .97), (-w*.98, .74)]; placa(m, fl, bo, du=.07, dv=.25, grosor=.014, col=lambda u, v, p, n, d_: L3 if d_ < .010 else mz(L2, L1, .30 + .50*v), mat='Pelo', esc=(1, L), jit=.09)
        for x in (-w*.62, 0, w*.62): p, n = fl(x, .20); m.gema(p + n*.004, n, .0165, .013, H0, 'Metal', n=5)
        for j, (t, k_) in enumerate(((.52, 5), (.80, 5))):
            for q_ in range(k_): x = (q_ - (k_ - 1)/2)/((k_ - 1)/2)*w*.92; p, n = fl(x, t); guedeja(m, p - n*.010, uni(-Y*.7 + d*.5 + s_*az.uniform(-.2, .2)), uni(-Y + d*.12 + s_*az.uniform(-.15, .15)), n, (.175 if j else .140)*az.uniform(.85, 1.2), .036, .019, K3, (K1, K2, K0)[(q_ + i + j) % 3], ese=.2, jit_p=.05)
    # adelante, un retazo de la frazada, tajeado
    m.en('FaldonM'); f2 = superficie(lambda x, t: V(x*(1 + .20*t) + .008*math.sin(t*3), .846 - .350*t, .318 + .075*t + .014*math.sin(x*22 + t*4)*t - .026*(x/.09)**2*(1 - t)), lambda x, t: V(0, .846 - .35*t, 0)); bo = region([(-.095, 0), (.095, 0), (.100, .74), (.066, .97), (.044, .78), (.010, 1.04), (-.028, .80), (-.056, .95), (-.098, .70)]).difference(region([(.030, .34), (.046, .52), (.036, .66), (.024, .50)]))
    placa(m, f2, bo, du=.036, dv=.10, grosor=.013, col=lambda x, t, p, n, d_: S3 if d_ < .012 else H4 if abs(t - .60 - .06*abs(((x*30) % 2) - 1)) < .028 else mz(S2, S1, .25 + .35*(int(t*12) % 2)), mat='Pelo', esc=(1, .35), jit=.07)

def botas_guerra(m, sg):
    """Trapos y cordón rojo hasta la rodilla, una rodillera de hierro con su clavo y una chapa sobre el pie."""
    l = 'D' if sg > 0 else 'I'; R, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R); fr = V(0, .1, 1); S, N = marco(e, fr); m.en('Canilla' + l); r = lambda t: RC(t) + .052
    for t0, t1, w in ((.20, .40, .05), (.74, .94, .05)): q = lambda t, k_: ovalo(mz(R, K, t), S, N, RC(t) + k_, RC(t) + k_, n=13, p=2.2, fase=.5); m.loft([q(t0, .028), q(t0 + .03, .060), q(t1 - .03, .058), q(t1, .028)], lambda u, k, c, n: L3 if k % 4 == 0 else mz(L3, L2, .6), jit=.07)
    for s in (1, -1): m.tubo([mz(R, K, t) + (N*math.cos(a) + S*math.sin(a))*(r(t) + .014) for t, a in ((.24 + .68*i/36, s*(2*math.pi*1.5*i/36 + .5)) for i in range(37))], [.0125]*37, lambda u, k, c, n: mz(S2, S0, .4 + .5*n[1]), 'Pelo', n=5, jit=.05)
    m.en('Rodillera' + l); c = R + V(0, .012, .128); D_ = uni(V(sg*.08, .10, 1)); S, N = marco(D_, Y); q = lambda z, r_: ovalo(c + D_*z, S, N, r_*1.10, r_*1.20, r_*1.25, n=10, p=2.8, fase=.5); m.loft([q(-.020, .122), q(.020, .120), q(.052, .088), q(.066, .040)], lambda u, k, cc, n: mz(H4, H1, min(1, max(0, .30 + .5*n[1] + .1*(k % 2)))), 'Metal', jit=.06); clavo(m, c + D_*.062, D_, .135, .032); [m.gema(c + D_*.030 + (S*math.cos(a) + N*math.sin(a))*.104, uni(D_ + S*math.cos(a) + N*math.sin(a)), .012, .009, H0, 'Metal', n=5) for a in np.arange(5)*2*math.pi/5 + .3]
    m.en('Pie' + l); x = K[0]; fp = superficie(lambda g, t: V(x + sg*.004 + math.sin(math.radians(g))*.178*(1 + .04*t), .062 + math.cos(math.radians(g))*(.146 + .012*(1 - t)), -.040 + .130*t), lambda g, t: V(x, .03, .03)); ec = (math.radians(1)*.16, .12); B = linea([(-86, .05, 1), (86, .05, 1), (92, .70, 1), (40, 1.0), (0, 1.12), (-40, 1.0), (-92, .70, 1)], cerrada=True, n=3); placa(m, fp, B, du=24, dv=.5, grosor=.018, col=lambda u, v, p, n, d_: H0 if d_ < .010 else mz(H4, H1, min(1, max(0, .30 + .5*n[1]))), esc=ec, jit=.06); [clavo(m, *fp(g, .55), .040, .0135) for g in (-52, 0, 52)]

FINA = {}
def berserker(m):
    s = lambda r: f'{r}_{BERS}'
    with reusa(m):
        viste(m, s('arma'), hacha, m, 'I'); viste(m, s('arma'), hacha, m, 'D'); viste(m, s('arma'), trapo_hacha, m); [viste(m, s('armadura'), f, m) for f in (correas, hombro_clavos, brazos_guerra, capa_rota)]; viste(m, s('casco'), cuernos, m); viste(m, s('pantalones'), cinto_guerra, m)
        viste(m, s('pantalones'), G.colgados_vivos, m); [viste(m, s('zapatos'), botas_guerra, m, sg) for sg in (1, -1)]
    epico_b(m)

# ============================================================================== CHAMÁN
V0, V1, V2, V3, V4 = c_('#b9dc7c', '#7cb552', '#4c8c43', '#2e6338', '#1a3d29')                                          # hoja
T0, T1, T2, T3 = c_('#7fae5f', '#4f8a4c', '#33683d', '#1f4530')                                                         # lana verde del poncho
Q0, Q1, Q2 = c_('#f3cf72', '#d99a35', '#9a6420')                                                                        # lana ocre
W0, W1, W2 = c_('#8fe0e6', '#3fa9c4', '#22708f')                                                                        # el río
D0_, D1_, D2_, D3_ = c_('#d8a772', '#ad7748', '#7d5033', '#51331f')                                                     # madera tallada
HOJA = ((0, .12), (.18, .72), (.42, 1.0), (.70, .74), (.90, .28), (1, 0))
def hoja(m, p, d, L, w, arriba=Y, dobla=(0, 0, 0), tono=1, az=random):
    """Una hoja con su nervio."""
    a, b = ((V3, V2), (V2, V1), (V2, V0), (V4, V2))[tono % 4]; m.mechon(p, d, L, w, .010, a, b, arriba=arriba, dobla=dobla, quilla=.35, perfil=HOJA, mat='Hoja', jit=.05, jit_p=.05)
def ramita(m, P, r0, r1, n=6, tono=(D3_, D2_)): m.tubo(P, [r0 + (r1 - r0)*i/(len(P) - 1) for i in range(len(P))], lambda u, k, c, nn: mz(*tono, min(1, max(0, .35 + .5*nn[1] + .2*(k % 2)))), n=n, jit=.08)
def edelweiss(m, p, n, r, gira=0.0):
    """La flor de las nieves: blanca, de lana, con el centro amarillo."""
    n = uni(n); S, N = marco(n)
    for i in range(8): t = 2*math.pi*i/8 + gira; d = S*math.cos(t) + N*math.sin(t); m.mechon(p + d*r*.10, uni(d + n*(.22 if i % 2 else .42)), r*(1.0 if i % 2 else .78), r*.24, .006, C1, N0, arriba=n, dobla=-n*.25, quilla=.3, perfil=((0, .5), (.4, 1), (.8, .6), (1, 0)), jit=.03)
    [m.gema(p + (S*math.cos(t) + N*math.sin(t))*r*.15*(t > 0) + n*.012, n, r*.12, .012, Q0, 'Pelo', n=5) for t in (0, 1.0, 2.3, 3.6, 4.9)]

def ejes_totem(): O, a, f, n = G._ejes_arma(); return O, -a, f, uni(np.cross(-a, f))
GANCHO_T = (1.060, .262)                                        # de dónde cuelga el farol: (a lo alto, hacia adelante)
def totem(m):
    """Un poste de ciprés con las tres caras que cuidan la montaña: abajo el oso, que duerme; al medio la lechuza, que mira; arriba el yak, que empuja. Arriba de todo le
    volvió a brotar una ramita."""
    O, a, f, n = ejes_totem(); q = lambda u, x=0.0, z=0.0: O + a*u + f*x + n*z; m.en('Mandoble'); az = random.Random(21); ma = lambda u, k, c, nn: mz(D3_, D1_, min(1, max(0, .40 + .30*(k % 2) + .30*np.dot(nn, a) + .25*np.dot(nn, f))))
    sec = lambda u, x, z, b=.30, dx=0.0: biselada(q(u, dx), f, n, x, z, b)
    m.tubo([q(u, .008*math.sin(u*7), .006*math.sin(u*5 + 1)) for u in np.linspace(-.800, .30, 13)], [.0310 + .0030*math.sin(i*1.9) for i in range(13)], lambda u, k, c, nn: mz(D3_, D2_, .35 + .45*(k % 2)), n=8, jit=.08); m.loft([ovalo(q(u), f, n, r, r, n=8, p=2.4, fase=.5) for u, r in ((-.835, .014), (-.815, .036), (-.745, .044), (-.725, .038))], lambda u, k, c, nn: mz(H3, H1, .5), 'Metal', jit=.04)
    for i, u in enumerate(np.arange(-.150, .160, .038)): m.loft([ovalo(q(u + h), f, n, r, r, n=9, p=2.2, fase=.5) for h, r in ((-.023, .032), (-.014, .0415), (.014, .0425), (.023, .033))], (T2, T1, Q1)[i % 3], jit=.06)      # donde se agarra: cordón de lana
    [m.loft([ovalo(q(u + h), f, n, r, r, n=9, p=2.2, fase=.5) for h, r in ((-.016, .036), (-.010, .052), (.010, .052), (.016, .036))], co, jit=.04) for u, co in ((.205, D1_), (.240, S1), (-.215, D1_))]
    ojo_ = lambda u, z, x, r, c1, c2: (m.gema(q(u, x, z), f, r, .012, c1, 'Pelo', n=10, h2=.004), m.gema(q(u, x + .010, z), f, r*.52, .009, c2, 'Pelo', n=8, h2=.004))
    # el oso, dormido
    u0 = .372; m.loft([sec(u0 - .105, .074, .078), sec(u0 - .080, .100, .106), sec(u0 + .060, .104, .110), sec(u0 + .096, .078, .084)], ma, jit=.06)
    m.loft([biselada(q(u0 - .034, x), a, n, h, w, .35) for x, h, w in ((.080, .050, .064), (.140, .046, .056), (.164, .032, .038))], lambda u, k, c, nn: mz(D2_, D0_, .55 + .3*np.dot(nn, a)), jit=.05); m.gema(q(u0 - .012, .166), f, .024, .016, H4, 'Pelo', n=7); m.tubo([q(u0 - .062, .150, -.034), q(u0 - .070, .164, 0), q(u0 - .062, .150, .034)], [.0060]*3, D3_, 'Pelo', n=4)
    for s in (1, -1): m.tubo([q(u0 + .030 + .012*abs(t), .108, s*.056 + t*.026) for t in (-1, -.5, 0, .5, 1)], [.0050, .0080, .0085, .0080, .0050], H4, 'Pelo', n=5, jit=0); bola(m, q(u0 + .098, .010, s*.080), (.034, .034, .022), lambda u, k, c, nn: mz(D3_, D1_, .5 + .4*np.dot(nn, a)), n=8, eje=a)
    # la lechuza, con las alas abiertas
    u0 = .600; m.loft([sec(u0 - .110, .070, .074), sec(u0 - .080, .092, .100), sec(u0 + .055, .098, .110), sec(u0 + .092, .074, .084)], lambda u, k, c, nn: mz(D2_, D0_, min(1, max(0, .25 + .30*(k % 2) + .35*np.dot(nn, f)))), jit=.06)
    for s in (1, -1):
        ojo_(u0 + .020, s*.046, .100, .046, C0, H4); m.gema(q(u0 + .034, .124, s*.056), f, .010, .006, N0, 'Pelo', n=5, h2=.002); m.mechon(q(u0 + .070, .030, s*.066), uni(a + n*s*.55 + f*.2), .070, .028, .018, D2_, D1_, arriba=f, quilla=.8)
        for j, (du, L, w, co) in enumerate(((.048, .250, .030, T1), (.010, .230, .030, C1), (-.028, .200, .029, S1), (-.064, .160, .027, T2))): d = uni(n*s + a*(.30 - .17*j)); m.mechon(q(u0 + du, -.020, s*.074), d, L, w, .015, mz(co, D3_, .45), co, arriba=f, dobla=-a*.12, quilla=.8, perfil=((0, .8), (.45, 1), (.85, .85), (1, .25)), jit=.06)
    m.gema(q(u0 - .012, .108), f, .022, .040, Q1, 'Pelo', n=5, arriba=a, aplana=1.5)
    # el yak
    u0 = .838; m.loft([sec(u0 - .115, .076, .082), sec(u0 - .080, .106, .112), sec(u0 + .060, .110, .118), sec(u0 + .105, .080, .088)], ma, jit=.06); m.loft([biselada(q(u0 - .040, x), a, n, h, w, .35) for x, h, w in ((.086, .054, .082), (.148, .050, .078), (.170, .036, .054))], lambda u, k, c, nn: mz(D1_, D0_, .55 + .3*np.dot(nn, a)), jit=.05)
    for s in (1, -1):
        m.gema(q(u0 - .034, .172, s*.030), f, .013, .008, H4, 'Pelo', n=6, h2=.004); ojo_(u0 + .034, s*.062, .110, .026, C0, H4); L = [q(u0 + .050, 0, s*.100), q(u0 + .058, .004, s*.180), q(u0 + .100, .016, s*.246), q(u0 + .176, .020, s*.262), q(u0 + .238, .010, s*.226)]; cl = [(i/4, x) for i, x in enumerate(L)]; m.tubo([curva(cl, u) for u in np.linspace(0, 1, 11)], [.034*(1 - u)**.7 + .004 for u in np.linspace(0, 1, 11)], lambda u, k, c, nn: mz(B2, B0, u), 'Pelo', n=7, jit=.05); aro(m, q(u0 + .054, .002, s*.138), n, .040, .0085, G1, n=10, n2=5)
        m.mechon(q(u0 + .010, .010, s*.108), uni(n*s - a*.55), .090, .030, .014, D3_, D2_, arriba=f, quilla=.8)
    aro(m, q(u0 - .078, .176), n, .028, .0070, G1, n=12, n2=5, arriba=f); [m.mechon(q(u0 + .100, .040 + .016*i, .030*(i - 1.5)), uni(f*.75 - a*.35 + n*.12*(i - 1.5)), .105, .026, .014, K3, K1, arriba=a, dobla=-a*.5, quilla=.7) for i in range(4)]
    [m.trazo([(q(u, .1125, z), f) for u, z in L], .0085, .005, co, 'Pelo', lambda w: 1.0) for L, co in ((((.905, -.022), (.880, 0), (.905, .022)), S1), (((.890, -.022), (.865, 0), (.890, .022)), C0))]
    # arriba, el gancho del farol y la ramita que brotó
    uh, xh = GANCHO_T; m.tubo([q(.930, -.020), q(1.010, -.010), q(1.080, .050), q(1.112, .140), q(1.104, .220), q(uh + .012, xh), q(uh - .006, xh - .006)], [.0300, .0260, .0215, .0185, .0160, .0130, .0100], lambda u, k, c, nn: mz(D3_, D1_, .4 + .4*(k % 2)), n=7, jit=.07); ramita(m, [q(1.000, -.020), q(1.090, -.070, .020), q(1.170, -.080, .010)], .014, .006)
    for u, x, z, d in ((1.100, -.074, .018, a*.6 - f*.6 + n*.6), (1.150, -.080, .012, a*.7 - f*.5 - n*.5), (1.172, -.080, .010, a + f*.25), (1.060, .040, .010, a*.6 + n*.9), (1.108, .150, -.004, a*.8 - n*.6)): hoja(m, q(u, x, z), uni(d), .115, .036, arriba=uni(f - d*.3), dobla=-a*.25, tono=az.randrange(3))
def farol_totem(m):
    O, a, f, n = ejes_totem(); p = O + a*GANCHO_T[0] + f*GANCHO_T[1]
    if 'FarolT' not in m.piezas: m.pieza('FarolT', p, 'Mandoble')
    m.en('FarolT'); farol(m, p, cae=-a, k=1.05, S=n)
def plumas_totem(m):
    """Bajo el oso, una pollera de plumas y cuentas que cuelga sola."""
    A = G._ejes_arma(); A = A[0] - A[1]*.376; m.en('Borla'); az = random.Random(4)
    for i in range(9): t = 2*math.pi*i/9; d = V(math.cos(t), 0, math.sin(t)); p = A - Y*.118 + d*.070; m.tubo([p + Y*.030 - d*.022, p, p - Y*.030], [.0045]*3, L2, 'Pelo', n=4); bola(m, p - Y*.038, .0145, (Q1, S1, C1)[i % 3], n=6); m.mechon(p - Y*.048, uni(-Y + d*.28), .150*az.uniform(.8, 1.2), .026, .007, (S1, C0, T1)[i % 3], (S0, N0, V1)[i % 3], arriba=d, dobla=d*.12, quilla=.5, perfil=((0, .3), (.25, .9), (.6, 1), (.88, .7), (1, .1)), mat='Hoja' if i % 3 == 2 else 'Pelo')

def corona(m):
    """Una corona de ramas que se siguen creyendo vivas: brotan, dan hojas y flores de la nieve."""
    m.en('Casco'); cz = -.045; pu = lambda t, dy, k: h_(math.cos(t)*.362*k, .188 + .118*max(0, math.sin(t))**1.7 + dy, cz + math.sin(t)*(.250 if math.sin(t) > 0 else .345)*k); az = random.Random(9)
    for j in range(3): m.tubo([pu(t, .026*math.sin(5*t + j*2.1), 1 + .045*math.cos(5*t + j*2.1)) for t in np.linspace(0, 2*math.pi, 41)], [.0175]*41, lambda u, k, c, nn, j=j: mz((D3_, D2_, M3)[j], (D2_, D1_, M1)[j], .35 + .5*nn[1]), n=5, tapas=(False, False), jit=.08)
    for i in range(30):
        t = 2*math.pi*(i + az.random()*.6)/30; p = pu(t, az.uniform(-.01, .03), 1.03); d = uni(V(math.cos(t), 0, math.sin(t))*az.uniform(.5, 1.0) + Y*az.uniform(.1, .8) + V(-math.sin(t), 0, math.cos(t))*az.uniform(-.8, .8))
        if math.sin(t) > .35 and d[1] < .2: d = uni(d + Y*.5)
        hoja(m, p, d, az.uniform(.115, .165), .040, arriba=uni(Y + V(math.cos(t), 0, math.sin(t))*.6), dobla=-Y*.35, tono=i)
    for sg in (1, -1):                                                                                                  # las dos ramas, como astas
        P = [h_(sg*x, y, z) for x, y, z in ((.300, .200, -.040), (.392, .290, -.050), (.452, .410, -.040), (.470, .540, -.010), (.446, .660, .030))]; cl = [(i/4, x) for i, x in enumerate(P)]; ramita(m, [curva(cl, u) for u in np.linspace(0, 1, 9)], .034, .008, n=7)
        for u, d, L in ((.30, (.8, .5, .25), .150), (.52, (-.35, .75, .45), .170), (.72, (.75, .6, -.2), .130)):
            a = curva(cl, u); d = uni(V(sg*d[0], d[1], d[2])); b = a + d*L; ramita(m, [a, mz(a, b, .5) + Y*.008, b], .015, .005); [hoja(m, b - d*x, uni(d + V(az.uniform(-.7, .7), az.uniform(-.1, .6), az.uniform(-.6, .6))), .105, .034, dobla=-Y*.3, tono=az.randrange(4)) for x in (0, .02, .05)]
            if u > .5: [bola(m, b + V(az.uniform(-.03, .03), -.024 - .012*k, az.uniform(-.03, .03)), .0150, lambda uu, k_, c, nn: mz(S2, S0, .5 + .5*nn[1]), n=6) for k in range(2)]
        e = P[-1]; [hoja(m, e, uni(V(sg*x, y, z)), .120, .038, dobla=-Y*.3, tono=i) for i, (x, y, z) in enumerate(((0, 1, .2), (.7, .6, .2), (-.6, .7, 0), (.1, .5, .8)))]
    for t, r in ((1.02, .072), (1.30, .058), (.74, .054), (2.35, .056)): p = pu(t, .020, 1.10); edelweiss(m, p, uni(V(math.cos(t), .35, math.sin(t)*1.3)), r, t)
NIDO = (-.105, .455, -.100)
def nido(m):
    """El nido, entre los pelos de la coronilla."""
    m.en('Casco'); c = h_(*NIDO); az = random.Random(17); U = uni(V(-.16, 1, -.08)); S, N = marco(U)
    for j, (h, r) in enumerate(((-.055, .078), (-.030, .112), (.000, .134), (.026, .142))):
        for k in range(2): m.tubo([c + U*(h + az.uniform(-.008, .008)) + (S*math.cos(t) + N*math.sin(t))*r*(1 + .05*math.sin(t*3 + j + k)) for t in np.linspace(k*.8, 2*math.pi + k*.8, 15)], [.0150]*15, lambda u, q, cc, nn, j=j, k=k: mz((D3_, D2_)[k], (D1_, Q1)[k], .30 + .45*nn[1]), n=5, tapas=(False, False), jit=.10)
    m.loft([ovalo(c + U*h, S, N, r, r, n=12, p=2, fase=.5) for h, r in ((-.070, .050), (-.050, .092), (-.010, .124), (.012, .124), (-.020, .090), (-.034, .02))], lambda u, k, cc, nn: mz(D3_, D2_, .3 + .3*(k % 2)), jit=.08)
    for i in range(20): t = az.uniform(0, 6.28); d = S*math.cos(t) + N*math.sin(t); p = c + U*az.uniform(-.04, .03) + d*.125; m.mechon(p, uni(d*.5 + (S*-math.sin(t) + N*math.cos(t))*az.choice((-1, 1)) + U*az.uniform(-.2, .5)), az.uniform(.06, .12), .0060, .0050, D2_, Q1, arriba=U, quilla=1, perfil=((0, 1), (.6, .8), (1, .2)))
def pajaro(m):
    """El inquilino: un petirrojo gordo que no se baja nunca."""
    c = h_(*NIDO) + V(-.012, .062, .010)
    for n_, p, pa in (('Pajaro', c - Y*.050, 'Casco'), ('PajaroC', c + V(0, .038, .012), 'Pajaro'), ('PajaroD', c + V(.052, .022, .020), 'Pajaro'), ('PajaroI', c + V(-.052, .022, .020), 'Pajaro')):
        if n_ not in m.piezas: m.pieza(n_, p, pa)
    P0_, P1_, P2_ = c_('#a9805a', '#7a5a41', '#4d3a2e'); m.en('Pajaro'); bola(m, c, (.074, .068, .086), lambda u, k, cc, nn: mz(P2_, P1_, .5 + .5*nn[1]) if nn[2] < .10 else mz(C1, C0, .5) if nn[1] < -.35 else mz(c_('#d8551f')[0], c_('#ff9a45')[0], min(1, max(0, .45 + .6*nn[1]))), n=11, jit=.04)
    [m.mechon(c + V(x, .006, -.066), uni(V(x*2, .38, -1)), .095, .020, .010, P2_, P1_, arriba=Y, quilla=.6, perfil=((0, .7), (.6, 1), (1, .7))) for x in (-.012, .012)]
    m.en('PajaroC'); h = c + V(0, .066, .026); bola(m, h, (.055, .052, .056), lambda u, k, cc, nn: mz(P1_, P0_, .5 + .5*nn[1]) if nn[1] > .25 or nn[2] < -.1 else mz(c_('#d8551f')[0], c_('#ff9a45')[0], .6), n=10, jit=.04); m.gema(h + V(0, -.006, .054), Z, .0145, .030, Q1, 'Pelo', n=5, h2=.004)
    for sg in (1, -1): p = h + V(sg*.036, .012, .038); d = uni(V(sg*.7, .15, .7)); m.gema(p, d, .0130, .009, H4, 'Pelo', n=8, h2=.004); m.gema(p + d*.007 + Y*.005, d, .0042, .004, N0, 'Pelo', n=5, h2=.001)
    [m.mechon(h + V(x, .044, -.004), uni(V(x*6, 1, -.35)), .040, .008, .006, P1_, P0_, arriba=Z) for x in (-.008, .0, .008)]
    for sg, l in ((1, 'D'), (-1, 'I')): m.en('Pajaro' + l); [m.mechon(c + V(sg*.062, .020 - .012*j, .020 - .012*j), uni(V(sg*.20, -.30 - .1*j, -1)), .115 - .012*j, .028, .010, P2_, (P1_, P0_, C2)[j], arriba=V(sg, .2, 0), quilla=.5, perfil=((0, .6), (.4, 1), (.8, .7), (1, .1))) for j in range(3)]

ZIG = lambda x, k: abs(((x*k) % 2) - 1)
def poncho(m):
    """Una túnica de lana tejida en el refugio: montañas alrededor de la panza y, más abajo, el río."""
    n = 32; an = np.linspace(0, 360, n + 1)[:-1]
    def tono(u, k, c, nn):
        g = math.degrees(math.atan2(c[0], c[2])); y = c[1]; z = ZIG(g/360 + 1/64, 16)
        if 1.108 < y < 1.206: return T3
        if 1.088 < y <= 1.108 or 1.206 <= y < 1.226: return Q1
        if .943 < y < .985: return W1 if (z > .5) == (y > .964) else W0
        if .925 < y <= .943 or .985 <= y < 1.003: return C1
        return mz(T2, T1, .35 + .30*(k % 2) + .25*nn[1])
    def vuelta(y, k, on=0.0): return np.array([P_T(g, y, k + on*math.cos(math.radians(g*7)) + .010*gau(((g + 180) % 360) - 180, 0, 30)) for g in an])
    ys = [1.060, 1.088, 1.108, 1.132, 1.157, 1.182, 1.206, 1.226, 1.280, 1.335, 1.390, 1.430, 1.468]; m.en('Pecho'); m.loft([vuelta(y, .056 if y < 1.10 else .048 if y < 1.38 else .034) for y in ys], tono, jit=.05, tapas=(False, False))
    f = superficie(lambda g, y: P_T(g, y, .049), lambda g, y: P_T.eje(y)); e = (math.radians(1)*.40, 1.0)                    # nueve cerros bordados, cada uno con su nieve
    for i in range(9):
        g, h = -160 + 40*i, .092 if i % 2 == 0 else .072; y0 = 1.110; k = .52; q = lambda x, y, g=g, h=h, y0=y0: (g + x, y0 + h*y); cerro = [q(-20, 0), q(20, 0), q(3, 1), q(-2, .97)]; bisel(m, f, region(cerro), [(0, 0), (.004, .006), (.012, .007)], 9, .05, lambda u, v, p, nn, *z, g=g: mz(A3, A2, .5) if u > g + 1 else mz(A2, A1, .5), 'Pelo', esc=e, jit=.05)
        nieve = [q(-20*(1 - k) - 1, k), q(-6, k - .10), q(-1, k + .06), q(5, k - .12), q(3 + 17*(1 - k) + .5, k), q(3, 1.03), q(-2, 1.0)]; bisel(m, f, region(nieve), [(0, 0), (.004, .005)], 9, .05, lambda *z: C0, 'Pelo', esc=e, jit=.04, alza=.0065)
    ys = [.868, .880, .905, .925, .943, .964, .985, 1.003, 1.040, 1.085]; m.en('Torso'); m.loft([vuelta(y, .064 if y < .90 else .050, .008 if y < .93 else 0) for y in ys], tono, jit=.05, tapas=(False, False))
def mangas(m, sg):
    """Mangas anchas de lana hasta el codo, con su guarda, y el pelo del antebrazo a la vista."""
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d = uni(C - H); S, N = marco(d, V(0, .2, 1)); m.en('Brazo' + l); L_ = float(np.linalg.norm(C - H)); az = random.Random(3 + sg)
    per = ((-.16, .152), (.02, .196), (.22, .204), (.45, .206), (.66, .212), (.74, .216), (.82, .220), (.90, .226), (.94, .222)); q = lambda t, r: ovalo(H + d*L_*t, S, N, r, r*1.02, n=16, p=2.2, fase=.5); m.loft([q(t, r) for t, r in per], lambda u, k, c, nn: (lambda t: Q1 if t > .90 else (C0 if k % 2 else W1) if .70 < t < .85 else mz(T2, T1, .30 + .30*(k % 2) + .30*nn[1]))(float(np.dot(c - H, d))/L_), jit=.05, tapas=(False, False)); m.loft([q(.93, .216), q(.70, .180), q(.55, .140)], T3, jit=.05, tapas=(False, False), hueco=True)
    for i in range(20): a = 2*math.pi*(i + .5)/20; e = S*math.cos(a) + N*math.sin(a); m.mechon(H + d*L_*.925 + e*.214, uni(d + e*.12 - Y*.2), .075*az.uniform(.8, 1.2), .012, .008, C2, C0, arriba=e, quilla=.7, perfil=((0, .7), (.5, 1), (1, .3)))
def hombros_hoja(m, sg):
    """Sobre los hombros, un manto de hojas grandes, como tejas. En el izquierdo le crecieron dos hongos."""
    l = 'D' if sg > 0 else 'I'; H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .24, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(sg*.020, .010, 0); m.en('Hombrera' + l); az = random.Random(12 + sg)
    m.loft([ovalo(c + ey*y, ex, Z, a, b, n=14, p=2.3, fase=.5) for y, a, b in ((.060, .226, .240), (.120, .200, .214), (.172, .140, .152), (.200, .060, .070))], lambda u, k, cc, nn: mz(V4, V3, .3 + .4*nn[1]), 'Hoja', jit=.06)
    for j, (h, r, n_, L, w) in enumerate(((.050, .205, 13, .200, .072), (.100, .180, 12, .195, .070), (.150, .130, 10, .185, .066), (.190, .060, 6, .165, .060))):
        for i in range(n_):
            t = 2*math.pi*(i + .5*(j % 2))/n_; d = ex*math.cos(t) + Z*math.sin(t); p = c + ey*h + d*r
            if np.dot(d, ex) < -.75 and j < 2: continue
            hoja(m, p - d*.02 + ey*.012, uni(d*.85 - ey*(.62 - .18*j)), L*az.uniform(.88, 1.12), w, arriba=uni(d*.5 + ey), dobla=-ey*.55, tono=(i*2 + j) % 4)
    if sg > 0:
        for x, z, k in ((.045, .070, 1.0), (.085, -.010, .72)): b = c + ey*.200 + ex*x + Z*z; U = uni(ey + ex*.25 + Z*z*2); m.tubo([b - U*.02, b + U*.085*k], [.018*k, .014*k], C1, n=7); S, N = marco(U); m.loft([ovalo(b + U*(.078 + h)*k, S, N, r*k, r*k, n=11, p=2, fase=.5) for h, r in ((0, .020), (.002, .062), (.022, .060), (.044, .040), (.054, .014))], lambda u, q, cc, nn: C1 if nn @ U < -.3 else mz(S1, S0, .5 + .4*nn[1]), jit=.04); [m.gema(b + U*.114*k + (S*math.cos(t) + N*math.sin(t))*.034*k, uni(U + (S*math.cos(t) + N*math.sin(t))*.9), .011*k, .005, N0, 'Pelo', n=6) for t in (.4, 2.4, 4.4)]
def collares(m):
    """Cuentas grandes de madera pintada, tres vueltas; al medio, una carita tallada, y a los lados plumas."""
    m.en('Collar'); az = random.Random(8)
    for j, (dy, k, r, n_) in enumerate(((.012, 1.12, .040, 21), (-.046, 1.20, .046, 21), (-.112, 1.25, .052, 19))):
        for i in range(n_):
            t = -126 + 252*i/(n_ - 1); d = polar(t); p = V(d[0]*.352*k, 1.452 + dy - (.060 + .030*j)*max(0, d[2])**1.5, .012 + d[2]*(.318 if d[2] > 0 else .29)*k); co = ((D1_, D2_, D1_, C1), (S1, D1_, Q1, D1_), (D2_, W1, D1_, C0))[j][i % 4]; bola(m, p, (r*.92, r*.80, r*.92), lambda u, q, cc, nn, co=co: mz(mz(co, D3_, .45), co, .55 + .45*nn[1]), n=7, eje=uni(np.cross(Y, d)), filas=(-.92, -.5, .5, .92), jit=.05)
    c = V(0, 1.215, .462); F = uni(V(0, .10, 1)); disco(m, c, F, .094, .024, D1_, 'Pelo', n=12, col_canto=D3_); [m.gema(c + V(sg*.034, .020, .026), F, .017, .010, H4, 'Pelo', n=7) for sg in (1, -1)]; m.tubo([c + V(-.040, -.030, .026), c + V(0, -.046, .030), c + V(.040, -.030, .026)], [.007, .009, .007], S2, 'Pelo', n=5); m.gema(c + V(0, -.004, .028), F, .014, .018, D0_, 'Pelo', n=5); [m.trazo([(c + V(sg*x, y, .0255), F) for x, y in ((.052, .010), (.066, -.012))], .007, .005, S1, 'Pelo', lambda w: 1) for sg in (1, -1)]; [hoja(m, c + V(x, .078, 0), uni(V(x*7, 1, .15)), .085, .028, arriba=Z, tono=i) for i, x in enumerate((-.045, 0, .045))]
    for x, co, c1 in ((-.150, S1, S0), (-.095, C1, N0), (.095, C1, N0), (.150, T1, V1)): p = V(x, 1.222 + abs(x)*.30, .448 - abs(x)*.50); bola(m, p, .018, Q1, n=6); m.mechon(p - Y*.016, uni(-Y + V(x*.4, 0, .22)), .170, .032, .008, mz(co, H4, .25), c1, arriba=Z, dobla=V(0, -.1, -.1), quilla=.5, perfil=((0, .3), (.25, .9), (.6, 1), (.88, .7), (1, .1)))
def brazos_chaman(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); S, N = marco(e, V(sg, .35, -.35)); m.en('Antebrazo' + l); az = random.Random(30 + sg)
    for t, k, co in (((.74, .046, T2), (.80, .050, Q1), (.86, .050, S1), (.92, .046, T1)) if sg > 0 else ((.82, .048, Q1), (.89, .046, T2))): q = lambda h, k_: ovalo(mz(C, W, t) + e*h, S, N, RA(t) + k_, RA(t) + k_, n=12, p=2.2, fase=.5); m.loft([q(-.013, k - .018), q(-.007, k), q(.007, k), q(.013, k - .018)], co, jit=.05)
    if sg < 0:                                                                                                          # en el derecho, una enredadera que le fue subiendo
        P = [mz(C, W, .90 - .95*u) + (S*math.cos(a) + N*math.sin(a))*(RA(.90 - .95*u) + .058) for u, a in ((i/34, i/34*2*math.pi*2.1) for i in range(35))]; m.tubo(P, [.0105]*35, lambda u, k, c, nn: mz(V4, V2, .5 + .4*nn[1]), 'Hoja', n=5, jit=.06)
        for i in range(2, 34, 3): p = P[i]; o = uni(p - mz(C, W, float(np.clip(np.dot(p - C, e)/np.linalg.norm(W - C), 0, 1)))); hoja(m, p, uni(o*.7 + uni(P[i + 1] - P[i - 1])*(.8 if i % 2 else -.6)), .085, .030, arriba=o, dobla=-Y*.3, tono=i)
def antebrazo_pelo(m, sg):
    """El pelo del antebrazo, entero; el de arriba va tapado por la manga."""
    b = 'Brazo' + ('D' if sg > 0 else 'I'); n = len(m.piezas[b]['caras']); PJ.brazo_pelo(m, sg, True); del m.piezas[b]['caras'][n:]
def manta_verde(m):
    """La frazada, en verde: un árbol grande, sus raíces y el río que le sale de abajo. Alrededor caen hojas."""
    Q = FINA['Q']; f = tela_f(Q, V(0, 1.1, 0)); m.en('Manta'); esc = (ANCHO_M, LARGO_M); az = random.Random(6)
    def tono(v, u, p, nn, d):
        o = abs(v - .5)
        if u > .950 or d < .010: return C1
        if u > .890: return Q1 if int(v*26) % 2 else T3
        if u > .800: z = ZIG(v, 18); return W0 if abs((u - .800)/.09 - (.25 + .5*z)) < .17 else W2 if (u - .800)/.09 < .25 + .5*z else W1
        if u > .785: return C1
        if v < .060 or v > .940 or (o < .040 and u > TAJO - .03): return T3
        return mz(T2, T1, .25 + .35*(int(u*17) % 2) + .22*(int(v*27) % 2))
    for v0, v1 in ((0, .497), (.503, 1)): placa(m, f, region([(v0, 0), (v1, 0), (v1, .985), (v0, .985)]), du=1/26, dv=1/18, grosor=.017, col=tono, mat='Pelo', esc=esc, jit=.07)
    la = 1.0 if np.dot(Q[2, -1] - Q[2, 0], X) < 0 else -1.0; cv, cu, es = .252, .480, .80
    def bord(P, col, alto=.008, alza=0.0, mat='Pelo'): bisel(m, f, region([(cv + la*x*es/esc[0], cu - y*es/esc[1]) for x, y in P]), [(0, 0), (.005, alto), (.014, alto)], 1/26, 1/18, col if callable(col) else (lambda *q: col), mat, esc=esc, jit=.06, alza=alza)
    bord([(-.030, -.330), (-.024, -.090), (-.120, .040), (-.095, .058), (-.016, -.030), (-.010, .090), (.022, .090), (.022, -.010), (.110, .075), (.132, .052), (.036, -.090), (.040, -.330), (.120, -.385), (.060, -.375), (.010, -.360), (-.050, -.378), (-.115, -.385)], D3_, .009)
    circ = lambda x, y, r, n=11, f0=0: [(x + r*(1 + .10*(-1)**i)*math.cos(2*math.pi*i/n + f0), y + r*(1 + .10*(-1)**i)*math.sin(2*math.pi*i/n + f0)) for i in range(n)]
    for x, y, r, co in ((-.125, .110, .090, V3), (.130, .125, .095, V3), (.005, .200, .120, V2), (-.090, .215, .070, V1), (.100, .235, .072, V1), (.005, .290, .062, V0)): bord(circ(x, y, r, f0=x*9), co, .010, .006 + .004*(co is V1) + .008*(co is V0))
    for x, y, r in ((-.060, .160, .016), (.070, .175, .016), (.010, .250, .015), (-.120, .080, .014), (.150, .110, .015)): bord(circ(x, y, r, 7), S0, .008, .022)
    for v, u, g in ((.12, .24, .5), (.42, .30, 2.0), (.10, .60, 1.2), (.40, .66, .2), (.66, .26, 1.0), (.88, .34, 2.4), (.72, .52, .4), (.90, .62, 1.6), (.62, .70, 2.8)):
        c, s_ = math.cos(g), math.sin(g); P = [(v + (x*c - y*s_)*.034/esc[0], u + (x*s_ + y*c)*.034/esc[1]) for x, y in ((-1, 0), (-.3, .48), (.35, .42), (1, 0), (.35, -.42), (-.3, -.48))]; bisel(m, f, region(P), [(0, 0), (.004, .005)], 1/26, 1/16, lambda *q: V0, 'Pelo', esc=esc, jit=.05)
    for c in np.r_[np.linspace(.01, .488, 17), np.linspace(.512, .99, 17)]: p, n = f(c, .978); q, _ = f(c, .92); d = uni(p - q); m.mechon(p - n*.017 - d*.01, uni(d + V(az.uniform(-.2, .2), -.15, 0)), .085*az.uniform(.85, 1.15), .015, .009, C2, C0, arriba=n, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))

def cinto_chaman(m):
    """Una faja de cuerda, paños tejidos con flecos y, colgando, un manojo de hierbas."""
    m.en('Cinto'); T_ = np.linspace(0, 360, 61)
    for j in range(3): m.tubo([P_C(g, .868 + .024*math.sin(math.radians(g*6) + j*2.1), .066 + .020*math.cos(math.radians(g*6) + j*2.1)) for g in T_], [.0230]*61, lambda u, k, c, n, j=j: mz((L3, D2_, L3)[j], (L1, D0_, L0)[j], .45 + .4*n[1]), n=6, tapas=(False, False), jit=.06)
    p = P_C(-8, .866, .100); bola(m, p, (.050, .046, .040), lambda u, k, c, n: mz(L2, D0_, .5 + .4*n[1]), n=9); [m.tubo([p + V(x*.3, -.02, 0), p + V(x, -.120, .030), p + V(x*1.3, -.215 + abs(x), .040)], [.0165, .0160, .0190], lambda u, k, c, n: mz(L2, D0_, .4 + .3*(k % 2)), n=6) for x in (-.030, .036)]
    az = random.Random(25)
    for i, (g, w, L) in enumerate(((36, .106, .300), (-36, .106, .285), (74, .108, .285), (-74, .108, .300), (112, .106, .275), (-112, .106, .260))):
        d = polar(g); A = P_C(g, .840, .064); m.en(f'Faldon{i}'); s_ = uni(np.cross(Y, d)); fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x*(1 + .14*t) - Y*L*t + d*(.24*L*t + .010 - (x/.11)**2*.018 + .006*math.sin(x*40 + i)*t), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2)
        def tono(x, t, p, n, d_, i=i, w=w): z = ZIG(x/w/2, 3); return C1 if t > .93 or d_ < .008 else (Q1, W1, S1)[i % 3] if .66 < t < .80 and z > .5 else T3 if .62 < t < .84 else C1 if .30 < t < .36 or .20 < t < .24 else mz(T2, T1, .3 + .4*(int(t*14) % 2))
        placa(m, fl, [(-w, .0), (w, .0), (w, 1), (-w, 1)], du=w/3, dv=.085, grosor=.013, col=tono, mat='Pelo', esc=(1, L), jit=.06)
        for q_ in range(7): x = (q_ - 3)/3*w*.94; p, n = fl(x, .98); m.mechon(p - n*.006, uni(-Y + d*.25 + s_*az.uniform(-.2, .2)), .070*az.uniform(.85, 1.2), .014, .009, C2, C0, arriba=n, dobla=-n*.1, quilla=.7, perfil=((0, .8), (.4, 1), (.8, .7), (1, .2)))
    m.en('FaldonM'); f2 = superficie(lambda x, t: V(x*(1 + .22*t), .846 - .390*t, .320 + .085*t + .012*math.sin(x*22 + t*4)*t - .026*(x/.09)**2*(1 - t)), lambda x, t: V(0, .846 - .39*t, 0))
    placa(m, f2, [(-.100, 0), (.100, 0), (.100, .90), (0, 1.0), (-.100, .90)], du=.034, dv=.075, grosor=.013, col=lambda x, t, p, n, d_: Q1 if d_ < .012 else T3 if d_ < .024 else mz(C2, C1, .5 + .3*(int(t*13) % 2)), mat='Pelo', esc=(1, .39), jit=.05)
    esp = [(.004 + .0088*a*math.cos(a), .46 + (.0088*a*math.sin(a))/.39) for a in np.linspace(.6, 7.4, 22)]; ribete(m, f2, esp, .0095, W2, 'Pelo', alza=.011, paso=.04, esc=(1, .39), n=5); [bisel(m, f2, region([(x + a, t + b/.39) for a, b in ((-.026, 0), (0, .012), (.026, 0), (0, -.012))]), [(0, 0), (.004, .006)], .05, .1, lambda *q: T1, 'Pelo', esc=(1, .39)) for x, t in ((0, .16), (0, .78))]; [m.mechon(f2(x, .97 - abs(x)*.9)[0], uni(V(x*2, -1, .2)), .080, .014, .009, C2, C0, arriba=Z, quilla=.7) for x in np.linspace(-.095, .095, 8)]
def hierbas(m):
    """En el hueso de la llave, un manojo de hierbas y una calabacita que suena."""
    g = 55; d = polar(g); a = P_C(g, .832, .078); m.en('Llave'); az = random.Random(3); m.tubo([a + Y*.02, a - Y*.050], [.0065]*2, L1, 'Pelo', n=5); aro(m, a - Y*.060, Y, .026, .0085, S1, 'Pelo', n=9, n2=5); [hoja(m, a - Y*.055, uni(-Y + V(az.uniform(-.45, .45), 0, az.uniform(-.45, .45))), az.uniform(.12, .20), .028, arriba=d, tono=i) for i in range(9)]; [m.tubo([a - Y*.05, a - Y*.16 + V(x, 0, z), a - Y*.215 + V(x*1.8, 0, z*1.8)], [.004, .004, .003], V2, 'Hoja', n=4) or edelweiss(m, a - Y*.220 + V(x*1.8, 0, z*1.8), uni(-Y + V(x, 0, z)*9 + d*.4), .034) for x, z in ((.03, .02), (-.03, .03))]
def pies_chaman(m, sg):
    """Cuerda y lana hasta media pierna, cuentas en el tobillo y unas hojas que se le pegaron."""
    l = 'D' if sg > 0 else 'I'; R, K = (q*V(sg, 1, 1) for q in (RODILLA, TOBILLO)); e = uni(K - R); S, N = marco(e, V(0, .1, 1)); m.en('Canilla' + l); az = random.Random(41 + sg)
    for i, t in enumerate(np.arange(.30, .90, .066)): q = lambda h, k_: ovalo(mz(R, K, t) + e*h, S, N, RC(t) + k_, RC(t) + k_, n=13, p=2.2, fase=.5); m.loft([q(-.020, .030), q(-.012, .056), q(.012, .055), q(.020, .030)], (T2, D1_, T1, Q1, T2, D2_)[i % 6], jit=.07)
    for i in range(13): a = 2*math.pi*i/13; d = N*math.cos(a) + S*math.sin(a); bola(m, mz(R, K, .955) + d*(RC(.95) + .050), .0215, (D1_, S1, C1, D2_)[i % 4], n=6, filas=(-.9, -.4, .4, .9))
    m.en('Pie' + l); x = K[0]
    for i in range(9): a = math.radians(-80 + 160*i/8); d = V(math.sin(a), 0, math.cos(a)); hoja(m, V(x, .200, -.030) + d*.125, uni(d + V(0, -.35, 0)), .130*az.uniform(.85, 1.15), .046, arriba=uni(Y + d*.5), dobla=-Y*.5, tono=i)
    f = superficie(lambda g, t: V(x + sg*.004 + math.sin(math.radians(g))*.172, .062 + math.cos(math.radians(g))*.138, .020 + .050*t), lambda g, t: V(x, .03, .03)); [m.tubo([f(g, t)[0] for g in range(-90, 91, 15)], [.0140]*13, lambda u, k, c, n: mz(L3, D1_, .5 + .4*(k % 2)), n=6, jit=.06) for t in (0, 1)]

def epico_b(m):
    """Hielo de amatista: le crece en las bisagras de las hachas, entre los clavos del hombro y en la banda de los cuernos."""
    az = random.Random(78)
    def arma():
        for l in 'ID':
            O, a, f, n = ejes_hacha(l); m.en('Mandoble' if l == 'I' else 'Puerta'); q = lambda u, x, z=0.0: O + a*(u if u < .10 else .10 + (u - .10)*1.12) + f*x*1.16 + n*z
            for u, x, z, d, L, r in ((.800, .060, 0, (.95, .35, .1), .170, .032), (.780, .130, .012, (.85, .75, .35), .120, .025), (.765, .010, -.012, (.80, -.55, -.3), .125, .025), (.420, -.050, .02, (-.35, -1, .4), .130, .026), (.585, -.050, -.02, (.40, -1, -.4), .110, .023)): cristal(m, q(u, x, z), a*d[0] + f*d[1] + n*d[2], L, r, az)
    def hombro():
        for l, sg, L_ in (('D', 1, ((.235, .165, .15, .80, .95, .55, .200, .036), (.160, .150, -.26, .45, .85, -.75, .220, .037), (.330, .070, -.10, 1.1, .45, -.30, .160, .030), (.100, .250, .04, .25, 1, .25, .170, .031))), ('I', -1, ((.16, .235, .06, .45, 1, .30, .150, .028), (.20, .200, -.10, .6, .9, -.55, .130, .026)))):
            H = HOMBRO*V(sg, 1, 1); m.en('Hombrera' + l); [cristal(m, H + V(sg*x, y, z), V(sg*dx, dy, dz), L, r, az) for x, y, z, dx, dy, dz, L, r in L_]
    def banda():
        m.en('Casco')
        for t, L, r in ((90, .165, .030), (66, .120, .024), (114, .120, .024), (244, .150, .028), (296, .150, .028), (270, .190, .032)): a = math.radians(t); d = V(math.cos(a), 0, math.sin(a)); cristal(m, h_(d[0]*.352, .205 + .128*max(0, d[2])**1.7, -.045 + d[2]*(.232 if d[2] > 0 else .336)), uni(d*.55 + Y), L, r, az)
    viste(m, f'arma_{BERS}_epico', arma); viste(m, f'armadura_{BERS}_epico', hombro); viste(m, f'casco_{BERS}_epico', banda)
def epico_c(m):
    """El mismo hielo, entre las caras del tótem, bajo las hojas de los hombros y en la corona."""
    az = random.Random(79)
    def arma():
        O, a, f, n = ejes_totem(); m.en('Mandoble')
        for u, z, x, d, L, r in ((.470, .090, 0, (.35, 1, .2), .130, .026), (.480, -.090, -.02, (.40, -1, 0), .115, .024), (.705, .070, -.06, (.5, .8, -.8), .120, .025), (.945, .070, -.06, (.8, .8, -.5), .150, .029), (.950, -.080, -.03, (.9, -.75, -.3), .130, .027), (.300, 0, -.085, (.3, .1, -1), .120, .025)): cristal(m, O + a*u + n*z + f*x, a*d[0] + n*d[1] + f*d[2], L, r, az)
    def hombros():
        for l, sg in (('D', 1), ('I', -1)): H = HOMBRO*V(sg, 1, 1); m.en('Hombrera' + l); [cristal(m, H + V(sg*x, y, z), V(sg*dx, dy, dz), L, r, az) for x, y, z, dx, dy, dz, L, r in ((.06, .205, -.10, .25, 1, -.35, .170, .032), (.16, .180, -.02 if sg < 0 else -.12, .75, .9, -.1, .145, .028), (.03, .200, .12 if sg < 0 else -.20, .1, .9, .5 if sg < 0 else -.7, .130, .026))]
    def corona_():
        m.en('Casco')
        for t, L, r in ((90, .175, .030), (68, .125, .024), (112, .125, .024), (238, .150, .028), (302, .150, .028)): a = math.radians(t); d = V(math.cos(a), 0, math.sin(a)); cristal(m, h_(d[0]*.355, .215 + .118*max(0, d[2])**1.7, -.045 + d[2]*(.245 if d[2] > 0 else .340)), uni(d*.6 + Y), L, r, az)
    viste(m, f'arma_{CHAM}_epico', arma); viste(m, f'armadura_{CHAM}_epico', hombros); viste(m, f'casco_{CHAM}_epico', corona_)

MELENA = ('Gola', 'Gorja', 'Aro', 'Nuca')
def chaman(m):
    s = lambda r: f'{r}_{CHAM}'; m.material('Hoja', (0.62, 0.62, 0.62), rug=.75)
    with reusa(m):
        viste(m, s('arma'), totem, m); viste(m, s('arma'), farol_totem, m); viste(m, s('arma'), plumas_totem, m); [viste(m, s('casco'), f, m) for f in (corona, nido, pajaro)]; [viste(m, s('armadura'), f, m) for f in (poncho, collares, manta_verde)]
        for sg in (1, -1): [viste(m, s('armadura'), f, m, sg) for f in (mangas, hombros_hoja, brazos_chaman)]; viste(m, s('armadura'), antebrazo_pelo, m, sg); viste(m, s('zapatos'), pies_chaman, m, sg)
        [viste(m, s('pantalones'), f, m) for f in (cinto_chaman, hierbas)]; llave = list(m.piezas['Llave']['caras']); viste(m, s('pantalones'), G.colgados_vivos, m); m.piezas['Llave']['caras'] = llave                   # la llave del refugio, no: en su lugar van las hierbas
    epico_c(m)
def copias(m, clase):
    """La melena con el pecho tapado es la misma que la de Paladín: se copia ya con su sombra."""
    if clase != CHAM: return
    for n, q in m.piezas.items():
        if n.startswith(MELENA): q['caras'] += [[f[0].copy(), f[1].copy(), f[2].copy(), f[3].split('|')[0] + '|armadura_' + CHAM] for f in q['caras'] if ranura_de(f[3]) == 'armadura']


# ------------------------------------------------------------------------------ armarlo
def armar(m, cuales=(BERS, CHAM)):
    for c in cuales: globals()[c](m) if c in globals() else None

def alma(e, ine, clase, K):
    """Lo que cada clase le suma al esqueleto: al Chamán, el farol que cuelga del tótem y el pajarito."""
    if clase != CHAM: return
    e.extras = K.extras_chaman(e, e.extras); _, a, _, _ = G._ejes_arma(); q = ine._grupo([('FarolT', a*.24, 0, 1.2, 150, .25, 1.0, .02)]); ine.niv.append(q); ine.sueltas.append('FarolT')
# ------------------------------------------------------------------------------ los gestos de siempre (reír, bailar, dormirse), con lo que lleva cada uno
SIN_LA_PUERTA = ('Mirilla',)                                                                                            # la que se hace con la puerta, solo de Paladín
def hacha_clavada(Q, abajo=(.045, -1, -.03), filo=(-.42, 0, .90), k=1):
    """El hacha izquierda sin la mano: el agarre en Q, la cabeza hacia abajo, el filo hacia filo. Se pide como la puerta plantada, que es el mismo hueso."""
    G0, S, U, N, c0 = G._ejes_puerta(); O, a, f, n = ejes_hacha('D'); A = uni(np.array(abajo, float)); F = np.array(filo, float); F = uni(F - A*np.dot(F, A)); D = np.stack([A, F, np.cross(A, F)], 1) @ np.stack([a, f, n], 1).T; c = np.array(Q, float) - D @ (G0 - c0); return (k, *c, *(D @ N), *(D @ U))
def en_la_puerta(p):
    """Cuánto tiene apoyada la mano izquierda en la puerta plantada (0 a 1)."""
    import mastin_tibetano_clips as C
    q = p['manoD']; P = p['pta']; c, N, U = P[1:4], uni(P[4:7]), P[7:10]; U = uni(U - N*np.dot(U, N)); d = q[:3] - c; x, y, z = float(d @ np.cross(U, N)), float(d @ U), float(d @ N); f = lambda v, a, b: C.suave((v - a)/(b - a)); return float(np.clip(q[12], 0, 1))*f(abs(x), .62, .42)*f(y, .40, .55)*f(abs(z), .42, .28)
def gesto(clase, K, f):
    """El mismo gesto, con las armas de la clase: el Berserker para sus dos hachas en el suelo; el Chamán, su tótem, y la mano que apoyaba en la puerta le queda suelta."""
    import mastin_tibetano_clips as C
    IZQ, CAN = hacha_clavada((.8335, .850, .345)), np.array(C.puño('D', (.8335, .820, .345), (-.045, 1, -.05), (-.62, -.10, .78), 'R', polo=(1.0, -.25, -.65))); FALDA_ = hacha_clavada((-.060, .640, .600), (1, .06, -.10), (0, .30, .95))
    def g(t):
        p = f(t); w = en_la_puerta(p); kf = C.suave(min(1.0, float(p['far'][0])))*C.suave((1.10 - float(p['far'][2]))/.09)
        if clase == BERS: p['espL'][2] += .034; p['pta'][:] = np.array(IZQ)*(1 - kf) + np.array(FALDA_)*kf; p['manoD'] = p['manoD']*(1 - w) + CAN*w
        else: p['pta'][0] = 0; p['manoD'] = p['manoD']*(1 - w) + np.array(C.SUELTA_D)*w
        return p
    return g
def gestos(K, clase):
    """Los gestos del mastín que sirven para la clase, como los pide clips()."""
    import mastin_tibetano_gestos as GE
    ya = {q[0] for q in K.clips()}; L = [q for q in GE.clips() if q[0] not in ya and q[0].replace('_loop', '') not in SIN_LA_PUERTA]; return [(n, T, gesto(clase, K, f), fx, fps, u, *((K.PAJ_GESTO.get(n.replace('_loop', ''), K.paj_tranquilo)(T),) if clase == CHAM else ())) for n, T, f, fx, fps, u in L]

_DES = {}
def despeja(clase):
    """El buscador de cruces (mastin_tibetano_despeja.py) en copia propia: las hachas o el tótem en vez de la maza y la puerta, y su tabla, mastin_tibetano_despeja_<clase>.json."""
    if clase in _DES: return _DES[clase]
    import importlib.util, os; aqui = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('mastin_tibetano_despeja_' + clase, os.path.join(aqui, 'mastin_tibetano_despeja.py')); q = importlib.util.module_from_spec(sp); sp.loader.exec_module(q); D = q.D; q.RUTA = D.RUTA = os.path.join(aqui, f'mastin_tibetano_despeja_{clase}.json'); D._T = None
    hu = D.Despeja.hundidos
    def hundidos(s, a, W, X, en, extra=0.0):                                                                            # el arma tampoco entra en el piso
        r = hu(s, a, W, X, en, extra)
        if a not in ('Mandoble', 'Puerta'): return r
        P = X[a] + s.P[a] @ W[a].T; k = P[:, 1] < .006
        if not k.any(): return r
        z = (P[k], .006 - P[k, 1], np.tile([0.0, 1.0, 0.0], (int(k.sum()), 1))); return z if r is None else tuple(np.concatenate([x, y]) for x, y in zip(r, z))
    D.Despeja.hundidos = hundidos
    BLANDO = {'HombreraI': -.070, 'BrazoI': -.050, 'BrazoD': -.050} if clase == BERS else {'HombreraI': -.055, 'HombreraD': -.055, 'BrazoI': -.035, 'BrazoD': -.035}          # el pelo del hombro, las hojas y las mangas ceden; el hierro no
    q.MAZA_EN = {**q.MAZA_EN, **BLANDO}
    if clase == BERS: q.PUERTA_EN = {**{k: v for k, v in q.MAZA_EN.items() if k != 'Puerta'}, 'AntebrazoI': .002, 'ManoI': .004, 'DedosI': .004}; q.MAZA_EN = {**q.MAZA_EN, 'ManoD': .004, 'DedosD': .004}
    else:
        def que(s, p): return not s.libre and float(p['espL'][0]) < .5, False, not s.libre
        q.Clip._que = que
    D.ESPADA_EN = q.MAZA_EN; du = lambda L: [n for n in L if n not in BLANDO]; bl = lambda L: [n for n in L if n in BLANDO]
    q.PARES[:] = [z for a, b, c, d in q.PARES for z in ((a, b, du(c), d), (a + ' (blando)', b, bl(c), .065)) if z[2]]
    _DES[clase] = q; return q
def clips(K, e, clase):
    """Los clips de la clase, con el reloj del esqueleto puesto y el pajarito en lo suyo: (nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    import mastin_tibetano_clips as C; DES = despeja(clase)
    def T_(n, f, T, paj=None):
        def g(t):
            e.tic, e.dura = t, T; p = f(t)
            if clase == CHAM: p['arma'][:] = 180.0; p['paj'], p['pajv'] = (np.array(x, float) for x in paj(t))
            return p if DES.APAGADO() else DES.aplica(p, DES.en(n, t), e)
        g.sola = f; return g
    def corta(f, T, si):
        if f is None or not si: return f
        def g(t, W, pos): d = f(t, W, pos); k = 1 - C.suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, g_, np.asarray(s, float)*k) for n, (x, g_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T, *paj), corta(fx, T, not n.endswith('_loop') and n != 'Cae'), fps, u) for n, T, f, fx, fps, u, *paj in K.clips() + gestos(K, clase)]
