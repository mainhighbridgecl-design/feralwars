"""La ropa de los dos Esfinges magos, por ranura: Capucha (casco), Túnica (armadura), Falda arcana (pantalones), Sandalias (zapatos) y Bastón (arma).

Lo que va pegado al cuerpo se arma en reposo y se dobla con él (viste). Lo que cuelga se arma con la postura ya puesta: mangas, faldas, manto y velo son tela
simulada que choca con el cuerpo (pano.py). El motivo de todo es el ojo de pupila de raya: en la frente, en la hebilla, en la espalda y en la cabeza del bastón,
donde el cubo de fuego de siempre es la pupila.
"""
import math, random
import numpy as np
import esfinge as G
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel, _met, _partes
from raton_ladron import bola, aro, disco, tela, costura
from gallo_espartano import tabla, gau
from escultura import pano, cordel, banda, malla, normales
from pano import Pano, elipsoide, capsula
X, Y, Z, S = G.X, G.Y, G.Z, G.S
def colores():
    for k in dir(G):
        if len(k) == 2 and k[0] in 'KMGUTLWI' and k[1].isdigit(): globals()[k] = getattr(G, k)
colores(); BLANCO = G.BLANCO
AZUL = [rgb(c) for c in ('#5b7bff', '#2f49c8', '#1d2c86', '#111a52')]
def acota(x): return min(1.0, max(0.0, x))
def oro(u, k, c, n): return mz(G2, G1, acota(.55 + .6*n[1]))
def dorado(u, v, p, n, d): return G0 if d < .005 else mz(G2, G1, acota(.55 + .5*n[1]))
def liso(a, b, k=.5): return lambda u, q, c, n: mz(a, b, acota(k + .5*n[1]))
def chapa(a, b, canto=None, k=.45): return lambda u, v, p, n, d: canto if canto is not None and d < .006 else mz(a, b, acota(k + .5*n[1] + .15*n[2]))

# ------------------------------------------------------------------------------ superficies para vestir
class Red:
    """Tabla de dos entradas para no tirar los mismos rayos mil veces."""
    def __init__(s, a, b, F): s.a, s.b, s.F = np.asarray(a, float), np.asarray(b, float), np.asarray(F, float)
    def __call__(s, x, y):
        i = min(len(s.a) - 2, max(0, int(np.searchsorted(s.a, x) - 1))); j = min(len(s.b) - 2, max(0, int(np.searchsorted(s.b, y) - 1))); u, v = acota((x - s.a[i])/(s.a[i + 1] - s.a[i])), acota((y - s.b[j])/(s.b[j + 1] - s.b[j])); F = s.F
        return (F[i, j]*(1 - u) + F[i + 1, j]*u)*(1 - v) + (F[i, j + 1]*(1 - u) + F[i + 1, j + 1]*u)*v
def cuerpo_d(P):
    """Distancia a la piel del cuerpo entero, con los hombros fundidos."""
    d = S['T'].lejos(P)[0]
    for q, k in S['partes']: e = q.lejos(P)[0]; h = np.clip(.5 + .5*(d - e)/k, 0, 1); d = d*(1 - h) + e*h - k*h*(1 - h)
    return d
def baja(O, D, t):
    """Desde lejos hacia O: a qué distancia de O está la piel."""
    t = np.full(len(D), float(t))
    for _ in range(40): t = np.maximum(0, t - cuerpo_d(O + D*t[:, None])*.8)
    return t
CP = V(0, 1.270, .0)
def rumbo(az, el): a, e = math.radians(az), math.radians(el); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))
def prepara():
    """Los rayos del pecho y los de la cabeza, de una vez."""
    A, E_ = np.arange(0, 361, 6.0), np.arange(-16, 83, 3.0); D = np.array([rumbo(a, e) for a in A for e in E_]); S['r_pecho'] = Red(A, E_, baja(CP[None], D, .75).reshape(len(A), len(E_)))
    La, Fi = np.arange(-88, 89, 4.0), np.arange(-60, 261, 5.0); O = S['HC'] + V(0, -.010, 0); D = np.array([casco_d(l, f) for l in La for f in Fi]); P = S['masa'].rayo(O, D, .55); S['r_casco'] = Red(La, Fi, np.linalg.norm(P - O, axis=1).reshape(len(La), len(Fi))); S['O_casco'] = O
    xs, ys = np.arange(-.36, .37, .04), np.arange(.90, 1.53, .03); t = np.full(len(xs)*len(ys), 1.0); P0 = np.array([(x, y, 0) for x in xs for y in ys], float)
    for _ in range(50): t = np.maximum(-.4, t - cuerpo_d(P0 + Z*t[:, None])*.8)
    S['r_frente'] = Red(xs, ys, t.reshape(len(xs), len(ys)))
def pecho(az, el, sube=0.0): return CP + rumbo(az, el)*(S['r_pecho'](az % 360, el) + sube)
def casco_d(la, fi): l, f = math.radians(la), math.radians(fi); return V(math.sin(l), math.cos(l)*math.sin(f), math.cos(l)*math.cos(f))
def casco(la, fi, sube=0.0): return S['O_casco'] + casco_d(la, fi)*(S['r_casco'](la, fi) + sube)
def encoge(P, esc, d): q = _met(region(P), esc).buffer(-d, join_style='mitre'); return _met(q, (1/esc[0], 1/esc[1]))

# ------------------------------------------------------------------------------ dibujos
OJO_A = linea([(-1, 0, 1), (-.52, .50), (0, .66), (.52, .50), (1, 0, 1), (.52, -.42), (0, -.55), (-.52, -.42)], cerrada=True, n=4)
RAYA = linea([(0, .56, 1), (.15, .22), (.17, -.05), (.13, -.28), (0, -.50, 1), (-.13, -.28), (-.17, -.05), (-.15, .22)], cerrada=True, n=2)
LLAMA = linea([(.05, 1, 1), (.20, .50), (.58, .05), (.56, -.50), (.20, -.92), (-.25, -.92), (-.58, -.50), (-.52, .02), (-.30, .34, 1), (-.16, .02), (-.02, .45)], cerrada=True, n=3)
COPO = [[(0, 1), (.30, .52), (.30, -.52), (0, -1), (-.30, -.52), (-.30, .52)], [(.62, .42), (.86, .10), (.86, -.42), (.62, -.72), (.42, -.42), (.42, .10)], [(-.62, .42), (-.42, .10), (-.42, -.42), (-.62, -.72), (-.86, -.42), (-.86, .10)]]
RAYO = [(.30, 1), (-.52, -.08), (-.06, -.08), (-.30, -1), (.56, .24), (.08, .24)]
def dibujo(m, f, P, c, k, esc, col, mat, alto=.006, alza=0.0, du=6, dv=.03, lado=1.0, gira=0.0):
    a = math.radians(gira); q = [((x*math.cos(a) - y*math.sin(a)), (x*math.sin(a) + y*math.cos(a))) for x, y in np.asarray(P)[:, :2]]; bisel(m, f, region([(c[0] + lado*x*k/esc[0], c[1] + y*k/esc[1]) for x, y in q]), [(0, 0), (.004, alto), (.02, alto*1.1)], du, dv, col, mat, esc=esc, alza=alza, jit=.02)
def ojo_en(m, f, c, k, esc, alza=0.0, du=6, dv=.03, lado=1.0, grande=False, gira=0.0):
    """El ojo de pupila de raya: marco de oro, blanco turquesa que brilla y la raya."""
    e = max(1.0, k/.075); dibujo(m, f, OJO_A*V(1.24, 1.32, 1)[:2], c, k, esc, dorado, 'Metal', .008, alza, du, dv, lado, gira); dibujo(m, f, OJO_A, c, k, esc, lambda *q: V(1, 1, 1), 'Gema', .004, alza + .007*e, du, dv, lado, gira); dibujo(m, f, RAYA*1.12, c, k, esc, lambda *q: U2, 'Piel', .003, alza + .011*e, du, dv, lado, gira)

HOJA = linea([(-.42, 0, 1), (-.92, .28), (-.90, .58), (-.46, .84), (0, 1.0, 1), (.46, .84), (.90, .58), (.92, .28), (.42, 0, 1)], cerrada=False, n=4)
LOTO = linea([(-.30, 0, 1), (-.80, .34), (-.84, .62), (-.34, .90), (0, 1.0, 1), (.34, .90), (.84, .62), (.80, .34), (.30, 0, 1)], cerrada=False, n=4)
def petalo(m, b, d, u, L, W, alto=.02, comba=.05, sube=0.0, cols=None, filo=dorado, forma=HOJA, g=.012, nervio=True, canto=.013, mat='Tela', mat_filo='Metal', cae=0.0, dentro=None):
    """Una hoja curva: placa con filo de oro y el centro de otro color. b: donde nace; d: hacia dónde; u: hacia afuera."""
    d = uni(d); u = uni(np.asarray(u, float) - d*np.dot(u, d)); s = np.cross(u, d); b = np.asarray(b, float); q = lambda x, t: b + d*L*t + s*W*x + u*(alto*math.sin(math.pi*min(1, max(0, t))*.8) + sube*t*t - cae*t*t*t - comba*x*x*(1 - .35*t)); f = superficie(q, b + d*L*.5 - u*.6); esc = (W, L)
    placa(m, f, forma, du=.34, dv=.125, grosor=g, col=filo, mat=mat_filo, esc=esc, jit=.03, dentro=G2 if dentro is None else dentro); a, z = cols or (M2, M0)
    placa(m, f, encoge(forma, esc, canto), du=.34, dv=.125, grosor=0, col=lambda uu, v, p, n, dd: mz(a, z, acota(.15 + .75*v + .15*n[1])), mat=mat, esc=esc, alza=.004, canto=False, cara_interior=False, jit=.04)
    if nervio: ribete(m, f, [(0, t) for t in np.linspace(.10, .90, 7)], .0075, G1, 'Metal', n=5, r2=.003, alza=.006)
    return f

# ------------------------------------------------------------------------------ TÚNICA (armadura)
def tunica(m):
    """El cuerpo de la túnica: tela cruzada de pliegues finos y la franja dorada del pecho, con los signos de sus tres magias."""
    ella = S['ella']; m.pieza('Tunica', (0, 0, 0), 'Torso'); m.blandas['Tunica'] = G.pesos_tronco; P_T = S['P_T']; N = 60; ys = np.linspace(.880, 1.425, 15)
    def hueco(g, y): a = g if g <= 180 else g - 360; t = suave((y - .93)/.42); k = math.cos(math.radians(a*(9 if not ella else 8)) + (2.2 + (abs(a)*.02))*t*3.0*(1 if a > 0 else -1)); return .020 + .0075*k*(1 - .35*t)*suave((abs(a) - 14)/12), k
    P = np.array([[P_T(360*j/N, y, hueco(360*j/N, y)[0]) for j in range(N)] for y in ys]); a, b, c = (M2, M1, M0)
    malla(m, P, lambda q, n, u, v: mz(mz(a, b, acota(.60 + .30*n[1] + .30*hueco(360*v, ys[0] + (ys[-1] - ys[0])*u)[1])), c, .18*suave((n[1] + .1)*2)), 'Tela', cv=True, ref=lambda q: q - V(0, q[1], .005), jit=.03)
    f = superficie(lambda g, y: P_T(g, y, .030), lambda g, y: P_T.eje(y)); esc = (.0038, 1.0); w = 15.5 if not ella else 13.5
    if not ella:
        B = [(-w*.92, .930), (w*.92, .930), (w*1.12, 1.385), (-w*1.12, 1.385)]; placa(m, f, B, du=5.2, dv=.045, grosor=.012, col=dorado, mat='Metal', esc=esc); placa(m, f, encoge(B, esc, .013), du=5.2, dv=.045, grosor=0, col=chapa(M4, M3, None, .4), mat='Tela', esc=esc, alza=.004, canto=False, cara_interior=False)
        dibujo(m, f, LLAMA, (0, 1.205), .036, esc, lambda *q: V(1, 1, 1), 'Escrito', .004, .006, 5, .02); [dibujo(m, f, p, (0, 1.105), .036, esc, lambda *q: V(1, 1, 1), 'Escrito', .004, .006, 5, .02) for p in COPO]; dibujo(m, f, RAYO, (0, 1.005), .038, esc, lambda *q: V(1, 1, 1), 'Escrito', .004, .006, 5, .02)
        for y in (1.155, 1.055): ribete(m, f, [(x, y) for x in np.linspace(-w*.80, w*.80, 5)], .005, G1, 'Metal', n=5, alza=.004)

def cruce(m):
    """El cruce de la túnica de ella: dos bandas claras que se montan sobre el pecho."""
    P_T = S['P_T']
    for i, sg in enumerate((1, -1)):
        f = superficie(lambda g, y: P_T(g, y, .036 + .010*i), lambda g, y: P_T.eje(y)); esc = (.0036, 1.0); L = linea([(sg*62, 1.40), (sg*36, 1.27), (sg*6, 1.12), (-sg*28, .99), (-sg*52, .93)], n=5); B = franja(L, .092, esc=esc); placa(m, f, B, du=6, dv=.04, grosor=.012, col=lambda u, v, p, n, d: mz(G2, G1, .75), mat='Metal', esc=esc, jit=.02); placa(m, f, encoge(B, esc, .010), du=6, dv=.04, grosor=0, col=lambda u, v, p, n, d: mz(rgb('#f3a9cf'), rgb('#ffe6f2'), acota(.45 + .5*n[1] + .2*n[2])), mat='Tela', esc=esc, alza=.004, canto=False, cara_interior=False, jit=.04)

def collar(m):
    """Collar ancho de mago: vueltas de oro, lapislázuli y turquesa sobre los hombros, con gotas en el borde."""
    ella = S['ella']; m.pieza('Collar', (0, 0, 0), 'Torso'); m.blandas['Collar'] = lambda P: (['Torso'], np.ones((len(P), 1))); q0 = 57
    fu = ((0, 6), (45, 11), (75, 21), (90, 25), (120, 24), (150, 15), (180, 10)); ab = [a for a, _ in fu]; be = [b for _, b in fu]
    def el(az, v): a = abs(((az + 180) % 360) - 180); return q0 + (float(np.interp(a, ab, be)) - q0)*v
    B = [0, .10, .13, .34, .38, .60, .64, .86, .91, 1.0]; alt = [.034, .034, .030, .030, .036, .036, .030, .030, .038, .038]
    f = superficie(lambda az, v: pecho(az, el(az, v), float(np.interp(v, B, alt)) + .014*(1 - v)), CP); K = 40
    def col(u, v, p, n, d):
        j = int((u % 360)/(360/K)); g = mz(G2, G1, acota(.55 + .6*n[1]))
        if v < .10 or .34 <= v < .38 or .60 <= v < .64 or v >= .91 or .10 <= v < .13 or .86 <= v < .91: return g
        if v < .34: return (T2, T1)[j % 2] if j % 4 else g
        if v < .60: return (AZUL[2], AZUL[1])[j % 2] if not ella else (M2, M1)[j % 2]
        return ((T2, T1)[(j//2) % 2] if j % 2 else mz(M1, M0, .4)) if j % 5 else g
    placa(m, f, [(0, 0), (360, 0), (360, 1), (0, 1)], col=col, mat='Metal', grosor=.014, corte=[np.linspace(0, 360, K + 1), sorted(set(B + [.22, .49, .75]))], esc=(.004, .2), jit=.05)
    if not ella:
        for i in range(K//2):                                                                                           # las gotas del borde
            az = 360*(i + .5)/(K//2); p, n = f(az, .97); q, _ = f(az, .80); d = uni(p - q)
            if az < 100 or az > 260: petalo(m, p + n*.004, d, n, .062, .023, .006, .004, 0, (T3, T1) if i % 2 else (AZUL[2], AZUL[0]), forma=LOTO, g=.010, nervio=False, canto=.006, mat='Metal')
    else:                                                                                                               # dos vueltas de pétalos: el collar es una flor abierta
        for vu, (v0, L, W, n_, c) in enumerate(((.93, .125, .050, 16, (M2, M0)), (.70, .110, .044, 16, (rgb('#f07fae'), rgb('#ffe0ec'))))):
            for i in range(n_):
                az = 360*(i + .5*vu)/n_; p, n = f(az, v0); q, _ = f(az, v0 - .15); d = uni(uni(p - q) + n*.10)
                if vu or az < 112 or az > 248: petalo(m, p + n*(.006 + .008*vu), d, n, L, W, .012, .012, .012, c, forma=LOTO, g=.009, canto=.008, nervio=False)
    p, n = f(0, .50); S['f_collar'] = (f, el)

def hombrera(m, sg):
    """Tres hojas encimadas que se levantan hacia afuera."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; m.pieza('Hombrera' + l, S['HOMBRO']*V(sg, 1, 1), 'Hombro' + l); H = S['HOMBRO']*V(sg, 1, 1)
    if not ella:
        c = H + V(-sg*.020, -.004, -.004); esc = (.0031, .0031)
        for i, (e0, e1, pico, r, ab, cols) in enumerate(((52, 6, 17, 0, 96, (M4, M2)), (72, 26, 15, .020, 104, (M3, M1)), (89, 46, 12, .040, 116, (M2, M0)))):
            R = V(.205, .176, .212) + r; f = superficie(lambda a, e, R=R: c + V(sg*math.cos(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), math.sin(math.radians(a))*math.cos(math.radians(e)))*R*(1 + .10*suave((e1 + 10 - e)/22)*(1 - abs(a)/140)), c)
            B = linea([(-ab, e0, 1), (ab, e0, 1), (ab, e1 + 16), (ab*.55, e1 + 3), (ab*.22, e1 - 2), (0, e1 - pico, 1), (-ab*.22, e1 - 2), (-ab*.55, e1 + 3), (-ab, e1 + 16)], cerrada=True, n=3)
            placa(m, f, B, du=16, dv=11, grosor=.016, col=dorado, mat='Metal', esc=esc, jit=.03, dentro=G3); placa(m, f, encoge(B, esc, .017), du=16, dv=11, grosor=0, col=lambda u, v, p, n, d, cols=cols: mz(cols[0], cols[1], acota(.35 + .55*n[1] + .2*abs(n[2]))), mat='Metal', esc=esc, alza=.004, canto=False, cara_interior=False, jit=.04)
            for a in (-52, 0, 52): p, n = f(a, e1 + (9 if a else -pico*.25)); m.gema(p + n*.004, n, .015 if a else .017, .010, V(1, 1, 1) if not a else G0, 'Gema' if not a else 'Metal', n=6)
        for k_, gz, al in ((1.0, .0, 26), (.74, .085, 8), (.74, -.085, 8)):                                               # las aletas: se levantan como las orejas de la capucha
            a_ = math.radians(al); ex, ey = V(sg*math.cos(a_), math.sin(a_), 0), V(-sg*math.sin(a_), math.cos(a_), 0); b = H + V(sg*.075, .118 - abs(gz)*.35, gz); A_ = linea([(0, -.062, 1), (.12, -.052), (.245, .000), (.345, .130, 1), (.235, .082), (.115, .064), (0, .066, 1)], cerrada=True, n=4)*k_
            for e in (1, -1): f = superficie(lambda x, y, e=e: b + ex*x + ey*y + Z*(e*(.018 - .9*max(0, .10*k_ - abs(y - .30*x*x/k_))*0) + gz*x*.9), b - Z*e); placa(m, f, A_, du=.05, dv=.05, grosor=.018, col=dorado, mat='Metal', jit=.03, dentro=G3); placa(m, f, encoge(A_, (1, 1), .015), du=.05, dv=.05, grosor=0, col=lambda u, v, p, n, d: mz(M3, M0, acota(.15 + 2.2*u)), mat='Metal', alza=.004, canto=False, cara_interior=False, jit=.04)
        p = H + V(-sg*.010, .206, 0); m.loft([ovalo(p + Y*h, X, Z, r, r, n=12, p=2.1, fase=.5) for h, r in ((-.016, .050), (.006, .054), (.020, .040))], oro, 'Metal', jit=.02); m.gema(p + Y*.020, Y, .034, .024, V(1, 1, 1), 'Gema', n=6)
    else:
        for i, (dx, dy, ay, L, W, c) in enumerate(((.075, .066, -1.55, .225, .125, (M3, M1)), (.040, .100, -.95, .230, .130, (M1, M0)), (-.020, .122, -.42, .225, .120, (rgb('#f07fae'), rgb('#ffe3f0'))))):
            for z, k in ((-.105, .84), (.105, .84), (0, 1)): petalo(m, H + V(sg*(dx - abs(z)*.30), dy - abs(z)*.35 + .004*(z == 0), z), V(sg, ay, z*3.2), V(sg*.62, 1, z*4.0), L*k, W*.62*k, .024, .028, .012, c, forma=LOTO, g=.011, canto=.010, nervio=z == 0)

def brazal(m, sg):
    """Brazal con las tres piedras de sus magias; se ve cuando la manga cae."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; tr, tH, tC = S['brazo_' + l]; m.pieza('Brazal' + l, (0, 0, 0), 'Antebrazo' + l); z = lambda x: tC + (1 - tC)*x; m.en('Brazal' + l)
    def ani(t, k, n=16): return np.array([tr(t, 360*(j + .5)/n, k)[0] for j in range(n)])
    T_ = ((.44, .010, 0), (.46, .020, 1), (.50, .020, 1), (.52, .012, 2), (.90, .012, 2), (.92, .021, 1), (.965, .021, 1), (.985, .010, 1)); m.loft([ani(z(a), k) for a, k, _ in T_], lambda u, k, c, n: oro(u, k, c, n) if (u < .43 or u > .57) else mz(M3, M2, acota(.5 + .5*n[1])), 'Metal', jit=.03)
    for i, (mt, x) in enumerate((('Fuego', .58), ('HieloLuz', .71), ('Rayo', .83))): p, n = tr(z(x), 180 if not ella else 170, .012); disco(m, p + n*.002, n, .023, .007, G1, 'Metal', n=10); m.gema(p + n*.008, n, .0165, .012, V(1, 1, 1), mt, n=6)

# ------------------------------------------------------------------------------ CAPUCHA (casco)
def _hueco_oreja(sg, gordo=.034):
    """El tajo por donde sale la oreja, en grados del casco."""
    pt, U, N, W_ = S['borde_' + ('D' if sg > 0 else 'I')]; O = S['O_casco']; L = []
    for x in np.linspace(-1, 1, 9):
        for t, k in ((.10, .010), (.10, -.040)): p = pt(t, x, k) - O; r = np.linalg.norm(p); la = math.degrees(math.asin(max(-1, min(1, p[0]/r)))); fi = math.degrees(math.atan2(p[1], p[2])); L.append((la, fi if fi > -60 else fi + 360))
    from shapely.geometry import MultiPoint
    return MultiPoint(L).convex_hull.buffer(2.2)

def capucha(m):
    """Capucha de mago con la caída de la Gran Esfinge: banda de oro con el tercer ojo, tela rayada, dos alas que caen junto a la cara y la punta larga por la espalda."""
    m.pieza('Capucha', S['HC'], 'Cabeza'); f = superficie(lambda l, a: casco(l, a, .020 + .010*suave((a - 100)/60)), S['O_casco']); esc = (.0042, .0042); hu = [_hueco_oreja(s) for s in (1, -1)]
    B = linea([(-86, 100), (-80, 60), (-66, 74), (-40, 80), (0, 74), (40, 80), (66, 74), (80, 60), (86, 100), (84, 150), (76, 196), (50, 224), (0, 234), (-50, 224), (-76, 196), (-84, 150)], cerrada=True, n=4); K = 11.0
    def raya(u, v, p, n, d): k = abs(((u + K/2) % K) - K/2); return mz(M2, M1, acota(.55 + .5*n[1]))
    placa(m, f, B, hu, du=5.5, dv=9, grosor=.014, col=raya, mat='Tela', esc=esc, jit=.03)
    for u in np.arange(-77, 78, K):                                                                                     # las rayas de oro, de adelante hacia atrás
        q = [(u, v) for v in np.arange(78, 228, 7.0)]; tr = []
        for p in q + [None]:
            if p is not None and region(B, hu).buffer(-1.2).contains(__import__('shapely').geometry.Point(p)): tr.append(p); continue
            if len(tr) > 2: placa(m, f, franja(tr, .017, esc=esc), du=5.5, dv=9, grosor=.006, col=lambda uu, v, p_, n, d: mz(G3, G1, acota(.55 + .5*n[1])), mat='Metal', esc=esc, alza=.005, jit=.03)
            tr = []
    # la banda
    g = superficie(lambda l, a: casco(l, a, .026), S['O_casco']); D_ = linea([(-80, -12, 1), (-71, 22), (-58, 45), (-36, 57), (-14, 59), (0, 54), (14, 59), (36, 57), (58, 45), (71, 22), (80, -12, 1), (83, 26), (78, 62), (60, 80), (30, 83), (0, 80), (-30, 83), (-60, 80), (-78, 62), (-83, 26)], cerrada=True, n=4)
    placa(m, g, D_, hu, du=6, dv=7, grosor=.018, col=dorado, mat='Metal', esc=esc, jit=.03); D2 = encoge(D_, esc, .024)
    placa(m, g, D2, hu, du=6, dv=7, grosor=0, col=lambda u, v, p, n, d: mz(AZUL[2], AZUL[1], acota(.4 + .5*n[1])) if int((abs(u) + 3)/6) % 2 else mz(T3, T2, acota(.4 + .5*n[1])), mat='Metal', esc=esc, alza=.004, canto=False, cara_interior=False, jit=.04)
    # el tercer ojo, sobre la frente, con su cresta
    c, _ = g(0, 60); n = uni(V(0, .30, 1)); c = c + n*.004 + Y*.020; up = uni(Y - n*Y.dot(n)); h = superficie(lambda x, y: c + X*x + up*y + n*(.020 - 1.6*x*x - .8*y*y), c - n); ojo_en(m, h, (0, .004), .072, (1, 1), 0, .03, .03)
    for a, L, w in ((0, .150, .026), (34, .105, .020), (-34, .105, .020)): r = math.radians(a); d = uni(up*math.cos(r) + X*math.sin(r) - n*.10); petalo(m, c + d*.046 + n*.004, d, n, L, w, .010, .006, -.030, (T3, T1) if a else (AZUL[2], AZUL[0]), forma=LOTO, g=.012, nervio=False, canto=.006, mat='Metal')

def diadema(m):
    """La capucha de ella: diadema de loto con el tercer ojo, aros en la oreja y (ya en su postura) el velo."""
    m.pieza('Capucha', S['HC'], 'Cabeza'); esc = (.0042, .0042); hu = [_hueco_oreja(s) for s in (1, -1)]; g = superficie(lambda l, a: casco(l, a, .022), S['O_casco']); D_ = linea([(-79, 0, 1), (-70, 26), (-56, 48), (-34, 60), (-12, 60), (0, 52, 1), (12, 60), (34, 60), (56, 48), (70, 26), (79, 0, 1), (82, 30), (76, 62), (58, 76), (30, 78), (0, 74), (-30, 78), (-58, 76), (-76, 62), (-82, 30)], cerrada=True, n=4)
    placa(m, g, D_, hu, du=6, dv=7, grosor=.016, col=dorado, mat='Metal', esc=esc, jit=.03); placa(m, g, encoge(D_, esc, .022), hu, du=6, dv=7, grosor=0, col=lambda u, v, p, n, d: mz(rgb('#c2407f'), rgb('#ff9fc6'), acota(.4 + .5*n[1])) if int((abs(u) + 3)/6) % 2 else mz(M2, M0, acota(.4 + .5*n[1])), mat='Metal', esc=esc, alza=.004, canto=False, cara_interior=False, jit=.04)
    c, _ = g(0, 60); n = uni(V(0, .30, 1)); c = c + n*.002 + Y*.012; up = uni(Y - n*Y.dot(n)); h = superficie(lambda x, y: c + X*x + up*y + n*(.020 - 1.6*x*x - .8*y*y), c - n)
    for a, L, w, z in ((62, .120, .034, -.012), (-62, .120, .034, -.012), (32, .150, .038, -.006), (-32, .150, .038, -.006), (0, .185, .040, 0)): r = math.radians(a); d = uni(up*math.cos(r) + X*math.sin(r) - n*.06); petalo(m, c + d*.024 + n*z, d, n, L, w, .012, .012, -.030, (rgb('#f07fae'), rgb('#ffe9f3')) if abs(a) != 32 else (M1, M0), forma=LOTO, g=.012, nervio=False, canto=.008)
    ojo_en(m, h, (0, .002), .060, (1, 1), 0, .03, .03)
    for t, l in ((.42, 'I'), (.55, 'I'), (.48, 'D')):                                                                     # aros
        pt, U, N, W_ = S['borde_' + l]; m.en('Oreja' + l); p = pt(t, -1 if np.dot(W_, X)*(1 if l == 'I' else -1) > 0 else 1, .0); o = uni(p - pt(t, 0, 0)); aro(m, p + o*.022 - Y*.012, uni(np.cross(o, Y)), .034, .0075, G1, n=14, n2=5, arriba=Y); m.gema(p + o*.022 - Y*.054, Y, .013, .022, V(1, 1, 1), 'Gema', n=5)

def velo(m, E):
    """El velo que cae detrás de las orejas y enmarca la cara: liviano, claro en el ruedo, con rayos y orla de oro."""
    R, C = 26, 33; HC = S['HC']; ws = np.linspace(-1, 1, C); vi = np.asarray(E.d.get('viento', V(0, 0, 0)), float); P = np.zeros((R, C, 3)); fb = lambda l: float(np.interp(abs(l), (0, 14, 30, 50, 76), (112, 118, 128, 136, 146))); T_ = np.zeros((R, C))
    for j, w in enumerate(ws):
        la = 76*w; f0 = fb(la); f1 = 186 - 14*abs(w); base = casco(la, f1, .036) - HC; largo = .900 - .30*abs(w)**1.6; arco = .24
        for i in range(R):
            q = i/(R - 1)*(arco + largo)
            if q < arco: p = casco(la, f0 + (f1 - f0)*q/arco, .034 + .008*(1 - q/arco)) - HC; t = 0.0
            else:
                t = (q - arco)/.90; o = uni(V(base[0], 0, base[2])); ab = float(np.interp(t, (0, .25, 1), (0, .030, .070))) + .022*math.cos(w*math.pi*5)*suave(t*2.4); p = base - Y*(q - arco) + o*ab + V(-.115*w*suave(t*2.6) + .06*w*abs(w)*t*t, 0, -.045*t*(1 - abs(w)**2)) + V(0, 0, .13*abs(w)**4*math.exp(-((t - .16)/.13)**2) - .030*abs(w)*suave(t*2.4))
            P[i, j] = HC + p; T_[i, j] = t
    Q = E.lleva(pesos_caida, P.reshape(-1, 3)).reshape(R, C, 3); ola = np.sin(T_*7.0 + ws[None, :]*2.0)*.05*T_; Q = Q + vi[None, None]*(.34*T_**1.8)[..., None] + np.array([.6, .2, -.5])[None, None]*(ola*min(1.0, np.linalg.norm(vi)))[..., None]; f, N = superficie_de(Q, E.mundo('Cabeza', HC) - Y*.3); m.pieza('Velo', (0, 0, 0)); cl, os_ = rgb('#ffe3f4'), rgb('#e58fd0')
    pano(m, Q, N, .010, lambda c, n, u, v: mz(G2, G1, acota(.55 + .6*n[1])) if u > .955 else mz(mz(M1, os_, suave(u*2.0)), cl, acota(.95*suave((u - .30)/.7) + .15*n[1])), 'Tela', dorso=lambda c, n, u, v: mz(M2, os_, u), borde=G1, jit=.025)
    for L in ([(0, u) for u in np.linspace(0, 1, 20)], [(1, u) for u in np.linspace(0, 1, 20)]): ribete_en(m, f, L, .009)
    banda(m, [f(v, .0)[0] + f(v, .0)[1]*.004 for v in np.linspace(0, 1, 25)], [f(v, .0)[1] for v in np.linspace(0, 1, 25)], .016, .009, mz(G2, G1, .7), 'Metal', jit=.05)
    for v in (.10, .20, .30, .40, .5, .60, .70, .80, .90): ribete_en(m, f, [(v, u) for u in np.linspace(.02, .955, 18)], .0055)
    for v in np.linspace(.08, .92, 9): p, n = f(v, 1.0); m.gema(p - Y*.022, Y, .012, .024, V(1, 1, 1), 'Gema', n=5)

def pesos_caida(P):
    y = P[:, 1]; s = lambda c, a: np.array([suave(q) for q in (y - c)/(2*a) + .5]); ca, cu = s(1.600, .050), s(1.500, .050); return ['Cabeza', 'Cuello', 'Torso'], np.stack([ca, (1 - ca)*cu, (1 - ca)*(1 - cu)], 1)
def alas(m, sg):
    """El ala de la capucha: nace bajo la oreja, se abre hasta el hombro y sigue por delante como una caída que baja al pecho."""
    l = 'D' if sg > 0 else 'I'; HC = S['HC']; m.pieza('Ala' + l, (0, 0, 0), 'Cabeza'); m.blandas['Ala' + l] = pesos_caida
    ys = (.085, .030, -.050, -.130, -.210, -.290); Fx = ((.300, .010), (.302, .050), (.288, .088), (.252, .118), (.205, .150), (.168, .178)); Ox = ((.312, -.020), (.344, -.020), (.382, -.022), (.408, -.020), (.412, -.010), (.392, .010)); Bx = ((.262, -.120), (.262, -.150), (.260, -.182), (.256, -.204), (.250, -.220), (.244, -.236)); R, C = 26, 9
    def pt(i, w, k=0.0):
        y = ys[0] + (ys[-1] - ys[0])*i; q = lambda T: V(float(np.interp(-y, [-a for a in ys], [t[0] for t in T])), 0, float(np.interp(-y, [-a for a in ys], [t[1] for t in T]))); F, O, B = q(Fx), q(Ox), q(Bx); p = F*(2*(w - .5)*(w - 1)) + O*(4*w*(1 - w)) + B*(2*w*(w - .5)); c = V(.05, 0, -.03); p = p + uni(p - c)*k; return HC + V(sg*p[0], y, p[2])
    P = np.array([[pt(i/(R - 1), w) for w in np.linspace(0, 1, C)] for i in range(R)]); N = normales(P, HC + V(0, -.15, -.03)); ra = lambda u: (int(u*R*.99) % 5) == 4
    pano(m, P, N, .013, lambda c, n, u, v: mz(G3, G1, acota(.6 + .5*n[1])) if ra(u) else mz(M2, M1, acota(.55 + .4*n[1] + .2*n[2])), 'Tela', dorso=lambda c, n, u, v: M3, borde=G1, jit=.03)
    canto = [pt(i/(R - 1), 0, .006) for i in range(R)]; m.tubo(canto, [.0125]*R, lambda u, k, c, n: mz(G2, G1, acota(.55 + .6*n[1])), 'Metal', n=6, jit=.02); m.tubo([pt(1, w, .006) for w in np.linspace(0, 1, C)], [.011]*C, lambda u, k, c, n: mz(G2, G1, acota(.55 + .6*n[1])), 'Metal', n=6, jit=.02)
    # la caída de adelante
    m.pieza('Caida' + l, (0, 0, 0), 'Torso'); m.blandas['Caida' + l] = pesos_caida; K = 30; y0, y1 = HC[1] - .235, 1.110; F_ = []
    for i in range(K + 1):
        u = i/K; y = y0 + (y1 - y0)*u; xi, xo = mz(.196, .142, suave(u*1.5)), mz(.330, .246, suave(u*1.3)); f = []
        for w in np.linspace(0, 1, 5): x = xi + (xo - xi)*w; zf = S['r_frente'](x, y); z = max(zf + .078, float(np.interp(y, (1.20, 1.40, 1.50, 1.56), (0, .245, .262, .250)))) - .030*(2*w - 1)**2 - .05*w*(1 - suave(u*3)); f.append(V(sg*x, y, z))
        F_.append(f)
    P = np.array(F_)
    for _ in range(5): P[1:-1] = (P[:-2] + 2*P[1:-1] + P[2:])/4                                                        # sin escalones donde pasa del ala al pecho
    N = normales(P, V(0, 1.3, -.4)); pano(m, P, N, .014, lambda c, n, u, v: mz(G3, G1, acota(.6 + .5*n[1])) if int(u*K) % 5 == 4 else mz(M2, M1, acota(.55 + .4*n[1] + .2*n[2])), 'Tela', dorso=lambda c, n, u, v: M3, borde=G1, jit=.03)
    co = lambda u, k, c, n: mz(G2, G1, acota(.55 + .6*n[1])); e = P[-1] + N[-1]*.007; m.tubo(list(e), [.016]*5, co, 'Metal', n=6, jit=.02); m.tubo(list(P[-3] + N[-3]*.010), [.008]*5, co, 'Metal', n=5, jit=.02); c = e[2]; m.gema(c - Y*.040 + N[-1][2]*.006, N[-1][2], .030, .016, V(1, 1, 1), 'Gema', n=6, arriba=Y)
    for w in (0, 4): m.tubo(list(P[:, w] + N[:, w]*.006), [.0095]*len(P), co, 'Metal', n=5, jit=.02)

def espalda(m):
    """La caída de atrás: cierra las dos alas y termina en punta, con una borla."""
    HC = S['HC']; m.pieza('Espalda', (0, 0, 0), 'Cabeza'); m.blandas['Espalda'] = pesos_caida; R, C = 26, 17; ws = np.linspace(-1, 1, C); ys = (-.02, -.13, -.21, -.30, -.40, -.56); ax = (.262, .262, .256, .240, .200, .150); zc = (-.330, -.332, -.322, -.326, -.350, -.395); ze = (-.150, -.182, -.204, -.236, -.275, -.330); q = lambda T, y: float(np.interp(-y, [-a for a in ys], T)); P = np.zeros((R, C, 3))
    for i in range(R):
        for j, w in enumerate(ws):
            y = -.02 + (-.29 - .235*(1 - abs(w)**1.15) + .02)*i/(R - 1); x = q(ax, y)*w; z = mz(q(zc, y), q(ze, y), abs(w)**2.2) - .010*math.cos(w*math.pi*4)*suave((-y - .12)/.2); o = HC + V(x, y, 0)
            if y > -.24: p = S['masa'].rayo(o, -Z, .6); z = min(z, p[2] - HC[2] - .032) if S['masa'](o[None])[0] < 0 else z
            P[i, j] = HC + V(x, y, z)
    N = normales(P, HC + V(0, -.2, .05)); pano(m, P, N, .013, lambda c, n, u, v: mz(M2, M1, acota(.55 + .4*n[1] + .25*abs(n[2]))), 'Tela', dorso=lambda c, n, u, v: M3, borde=G1, jit=.03); co = lambda u, k, c, n: mz(G2, G1, acota(.55 + .6*n[1])); f, _ = superficie_de(P, HC + V(0, -.2, .05))
    for la in (-55, -44, -33, -22, -11, 0, 11, 22, 33, 44, 55): w = .5 + .5*math.sin(math.radians(la))*.300/.262; placa(m, lambda v, u: f(v, u), franja([(w, u) for u in np.linspace(.0, .985, 14)], .017, esc=(.50, .45)), du=1/(C - 1), dv=1/(R - 1), grosor=.006, col=lambda uu, v, p_, n, d: mz(G3, G1, acota(.55 + .5*n[1] + .2*abs(n[2]))), mat='Metal', esc=(.50, .45), alza=.005, jit=.03)
    m.tubo([P[-1, j] + N[-1, j]*.006 for j in range(C)], [.0125]*C, co, 'Metal', n=6, jit=.02)
    p = P[-1, C//2] + N[-1, C//2]*.012; m.gema(p - Y*.020, N[-1, C//2], .036, .018, V(1, 1, 1), 'Gema', n=6); m.loft([ovalo(p - Y*h, X, Z, r, r, n=8, p=2.1, fase=.5) for h, r in ((.050, .012), (.056, .026), (.074, .026), (.080, .016))], oro, 'Metal', jit=.02)
    for j in range(9): t = 2*math.pi*j/9; e = X*math.cos(t) + Z*math.sin(t); m.mechon(p - Y*.076, uni(-Y + e*.16), .125, .013, .010, M1, M0, arriba=e, quilla=.8, perfil=((0, .6), (.4, 1), (.85, 1), (1, .5)), mat='Tela')

# ------------------------------------------------------------------------------ SANDALIAS (zapatos)
def sandalia(m, sg):
    """Suela, tiras cruzadas y tobillera de oro: los dedos quedan libres."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; x = S['TOBILLO'][0]*sg; gx = S['PLANTA'][0]*sg; k = 1.0 if not ella else .90; m.pieza('Sandalia' + l, S['TOBILLO']*V(sg, 1, 1), 'Pie' + l)
    su = [(-.128, .052), (-.110, .074), (-.040, .086), (.050, .100), (.110, .116)]; pl = np.array([(x + sg*.004 + w*k, z) for z, w in su] + [(x + sg*.004 - w*k, z) for z, w in su[::-1]]); q = lambda y, e: np.array([V(a, y, b) for a, b in (pl - pl.mean(0))*e + pl.mean(0)]); m.loft([q(-.016, .97), q(-.010, 1), q(.022, 1.0), q(.026, .96)], lambda u, i, c, n: mz(L2, L1, acota(.5 + .5*n[1])) if u < .4 else oro(u, i, c, n), 'Piel', jit=.03)
    ani = lambda z, y, a, b, c, e: ovalo(V(x + sg*.004, y, z), X, uni(V(0, 1, -.35)), a*k + e, b*k + e, c*k, n=14, p=2.4, fase=.5)
    for z, a, b in ((-.004, .078, .066), (.046, .090, .056)): m.loft([ani(z + h, .070, a, b, .058, e) for h, e in ((-.019, .002), (-.015, .012), (.015, .012), (.019, .002))], lambda u, i, c, n: mz(L2, L0, acota(.35 + .6*n[1])) if not ella else mz(M3, M1, acota(.35 + .6*n[1])), 'Piel', jit=.03)
    m.gema(V(x + sg*.004, .070 + .066*k + .014, .020), uni(V(0, 1, .30)), .026, .016, V(1, 1, 1), 'Gema', n=6); disco(m, V(x + sg*.004, .070 + .062*k + .010, .020), uni(V(0, 1, .30)), .034, .008, G1, 'Metal', n=12)
    T_ = ((.158, .078, .084, 0), (.166, .086, .092, 1), (.196, .083, .088, 1), (.204, .076, .080, 0), (.252, .074, .078, 2), (.260, .084, .088, 1), (.286, .085, .089, 1), (.294, .076, .080, 0)); S_ = lambda y: S['TOBILLO']*V(sg, 0, 1) + (S['RODILLA'] - S['TOBILLO'])*V(sg, 0, 1)*(y - S['TOBILLO'][1])/(S['RODILLA'][1] - S['TOBILLO'][1]) + V(0, y, 0)
    m.pieza('Tobillera' + l, S['TOBILLO']*V(sg, 1, 1), 'Canilla' + l); m.loft([ovalo(S_(y), X, Z, a*k, b*k, n=14, p=2.1, fase=.5) for y, a, b, _ in T_], lambda u, i, c, n: mz(M3, M2, acota(.5 + .5*n[2])) if .42 < u < .58 else oro(u, i, c, n), 'Metal', jit=.03)
    for j in range(6 if not ella else 0): y = .300 + .026*j; m.loft([ovalo(S_(y + h) + X*0, uni(V(1, .22*(1 if j % 2 else -1), 0)), Z, (.078 + .0035*j)*e, (.082 + .005*j)*e, n=14, p=2.1, fase=.5) for h, e in ((-.014, .97), (-.008, 1.05), (.010, 1.05), (.016, .97))], lambda u, i, c, n, j=j: mz(I2, I1, acota(.4 + .5*n[1])) if j % 2 else mz(I3, I2, acota(.5 + .5*n[1])), 'Tela', jit=.04)

# ------------------------------------------------------------------------------ lo que cuelga: tela de verdad
def choques(E, manto=False, x=0.0):
    b = lambda pz, x, r: elipsoide(E.mundo(pz, x), E.W[pz], r); a = S['tronco']; an = max(q[2] for q in a); L = [b('Cadera', V(0, .790, -.010), (an + .030 + x, .15, .235 + x)), b('Torso', V(0, 1.02, .006), (an + .012, .24, .245))]
    for l in 'DI': L += [capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], .146 + x, .116 + x), capsula(E.pos['Canilla' + l], E.pos['Pie' + l], .116 + x, .100 + x), capsula(E.pos['Pie' + l] - V(0, .06, 0), E.pos['Garra' + l], .092, .090)]
    me = lambda n: (E.pos[n + 'D'] + E.pos[n + 'I'])/2; L += [capsula(me('Muslo'), me('Canilla') + E.W['Cadera'][:, 2]*.02, .150 + x, .120 + x), capsula(me('Canilla') + E.W['Cadera'][:, 2]*.02, me('Pie') + V(0, .06, 0), .120 + x, .100 + x)]          # entre las piernas la falda no se hunde
    if manto: L += [b('Pecho', V(0, 1.255, -.004), (.290, .20, .255))]
    if getattr(E, 'cola', None) is not None: L += [capsula(E.cola[i], E.cola[i + 1], .085, .080) for i in range(min(4, len(E.cola) - 1))]
    return L
def cuelga(E, plano, agarre, X0, ch, viento, segundos=2.2, **k):
    pa = Pano(plano, **dict(dict(gravedad=13.0, aire=2.6, doblez=.12, roce=.25, freno=1.4, piso=.045), **k)); pa.poner(X0)
    for i in range(int(segundos*60)): t = i/60; pa.paso(agarre, ch, 1/60, np.asarray(viento, float)*(1 + .22*math.sin(t*3.1) + .10*math.sin(t*7.3)))
    return pa.malla()
def superficie_de(Q, ref):
    n_ = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); n_ /= np.maximum(1e-9, np.linalg.norm(n_, axis=-1, keepdims=True)); N = n_*(1 if (n_*(Q - np.asarray(ref, float))).sum() >= 0 else -1); F, C = Q.shape[:2]      # todas para el mismo lado, aunque la tela se doble
    def f(v, u, k=0.0):
        x, y = min(C - 1.001, max(0, v*(C - 1))), min(F - 1.001, max(0, u*(F - 1))); i, j = int(y), int(x); a, b = y - i, x - j; w = ((1 - a)*(1 - b), (1 - a)*b, a*(1 - b), a*b); I = ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)); n = uni(sum(q*N[z] for q, z in zip(w, I))); return sum(q*Q[z] for q, z in zip(w, I)) + n*(.013 + k), n
    return f, N
def cintura(E, g, y=.905, k=.040): return E.mundo('Cadera', S['P_T'](g, y, k)), E.giro('Cadera', uni((S['P_T'](g, y, k) - S['P_T'].eje(y))))
def falda(m, E, nombre, g0, g1, largo, F, C, vuelo, col, dorso, borde, viento, y=.905, k=.040, ondas=0, hondo=.0, sale=.10, forma=None, grosor=.012, segundos=2.2, gordo=0.0, plisa=0.0, **kw):
    """Un paño que cuelga del cinto entre g0 y g1 grados. vuelo: cuánto se ensancha abajo; ondas: pliegues; forma(v) -> cuánto baja el ruedo en cada columna."""
    gs = np.linspace(g0, g1, C); on = lambda c: hondo*(.5 + .5*math.cos(2*math.pi*ondas*c/(C - 1))) if ondas else 0.0; R = [cintura(E, g, y, k + on(c)) for c, g in enumerate(gs)]; A = np.array([r[0] for r in R]); D = np.array([r[1] for r in R]); fo = forma or (lambda v: 1.0); L = [largo*fo(c/(C - 1)) for c in range(C)]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); d -= d[-1]/2
    pl = [[(d[c]*(1 + (vuelo - 1)*f/(F - 1)), -L[c]*f/(F - 1)) for c in range(C)] for f in range(F)]; X0 = np.array([[A[c] + D[c]*(.02*min(f, 1) + sale*L[c]*(f/(F - 1))**1.2*(1 + 2*on(c)/max(1e-6, hondo or 1)*.25)) - Y*L[c]*.985*f/(F - 1) for c in range(C)] for f in range(F)]); Q = cuelga(E, pl, A, X0, choques(E, x=gordo), viento, segundos, **kw)
    ce = E.mundo('Cadera', V(0, .6, 0)); f, N = superficie_de(Q, ce)
    if plisa: Q = Q + N*(plisa*np.array([1 if c % 2 else -1 for c in range(C)])[None, :, None]*np.linspace(.4, 1.25, F)[:, None, None]); f, N = superficie_de(Q, ce); N = N*0 + np.array([[uni(V(*(q - ce)*V(1, 0, 1))) for q in fila] for fila in Q])
    m.pieza(nombre, (0, 0, 0)); pano(m, Q, N, grosor, col, 'Tela', dorso=dorso, borde=borde, jit=.035); return f, Q
def ribete_en(m, f, L, r=.010, col=None, n=5): m.tubo([f(v, u, .001)[0] for v, u in L], [r]*len(L), col or (lambda u, k, c, nn: mz(G2, G1, acota(.55 + .6*nn[1]))), 'Metal', n=n, jit=.02)

def faldas(m, E):
    """Falda arcana: enagua de lino plisada, dos paños morados a los lados y el paño de adelante con el ojo."""
    if S['ella']: return faldas_ella(m, E)
    vi = np.asarray(E.d.get('viento', V(0, 0, 0)))*V(.5, .3, .35); m1 = lambda c, n, u, v: mz(mz(M2, M1, acota(.50 + .55*n[1] + .25*n[2])), M0, .15) if u < .90 else mz(G2, G1, acota(.55 + .6*n[1]))
    falda(m, E, 'Enagua', 190, 530, .640, 11, 65, 1.12, lambda c, n, u, v: (I0, I2)[int(v*64) % 2] if u < .88 else mz(T3, T1, acota(.5 + .5*n[1])) if u < .94 else I0, lambda c, n, u, v: I3, I1, vi*.6, k=.022, sale=.10, plisa=.013)
    for sg in (1, -1):
        a, b = (38, 142) if sg > 0 else (218, 322); f, Q = falda(m, E, 'Pano' + ('D' if sg > 0 else 'I'), a, b, .610, 15, 15, 1.45, m1, lambda c, n, u, v: M3, G1, vi, k=.050, ondas=4, hondo=.020, sale=.26, gordo=.060, forma=lambda v: 1.0 - .30*(1 - (v if sg > 0 else 1 - v))**2)
        ribete_en(m, f, [(0, u) for u in np.linspace(0, 1, 14)]); ribete_en(m, f, [(1, u) for u in np.linspace(0, 1, 14)])
    f, Q = falda(m, E, 'Delantero', -19, 19, .650, 16, 7, 1.30, lambda c, n, u, v: mz(G2, G1, acota(.55 + .5*n[1] + .2*n[2])) if (v < .10 or v > .90 or u > .93) else mz(M4, M3, acota(.45 + .5*n[2])), lambda c, n, u, v: M3, G1, vi, k=.066, sale=.16, gordo=.075, forma=lambda v: 1.0 - .13*abs(2*v - 1))
    lado = 1.0 if np.dot(Q[3, -1] - Q[3, 0], E.giro('Cadera', X)) > 0 else -1.0; an = float(np.linalg.norm(Q[8, -1] - Q[8, 0])); esc = (an, .650); f2 = lambda v, u: f(v, u, .001); ojo_en(m, f2, (.5, .60), .062, (an, -.650), .001, .17, .066, lado)
    for u, P in ((.26, LLAMA), (.40, RAYO)): dibujo(m, f2, P, (.5, u), .034, (an, -.650), lambda *q: V(1, 1, 1), 'Escrito', .004, .001, .17, .066, lado)
    for u in (.78, .84): ribete_en(m, f, [(v, u) for v in np.linspace(.14, .86, 6)], .005)

def faldas_ella(m, E):
    """La falda de ella es un loto boca abajo: pétalos largos que se montan sobre una enagua plisada."""
    vi = np.asarray(E.d.get('viento', V(0, 0, 0)))*V(.5, .3, .35); r0, r1, r2 = rgb('#fff0f7'), rgb('#f6bcd8'), rgb('#e487b6')
    falda(m, E, 'Enagua', 190, 530, .650, 12, 65, 1.42, lambda c, n, u, v: (r0, r2)[int(v*64) % 2] if u < .90 else mz(G2, G1, acota(.5 + .5*n[1])), lambda c, n, u, v: r2, G1, vi*.8, k=.022, sale=.20, plisa=.013); pt = lambda v: 1.0 - .52*abs(2*v - 1)**1.7
    for i, (a, b, L, go, k, (c0, c1)) in enumerate(((104, 176, .640, .045, .040, (M3, M1)), (184, 256, .640, .045, .040, (M3, M1)), (52, 124, .590, .070, .050, (M2, M0)), (236, 308, .590, .070, .050, (M2, M0)), (4, 72, .500, .095, .060, (M3, M1)), (288, 356, .500, .095, .060, (M3, M1)), (-30, 30, .430, .120, .070, (rgb('#d6569a'), rgb('#ffc4de'))))):
        f, Q = falda(m, E, f'Petalo{i}', a, b, L, 14, 11, 1.55, lambda c, n, u, v, c0=c0, c1=c1: mz(c0, c1, acota(.10 + .70*u + .25*n[1])), lambda c, n, u, v, c0=c0: c0, G1, vi, k=k, sale=.26, gordo=go, forma=pt); ribete_en(m, f, [(0, u) for u in np.linspace(.05, 1, 14)] + [(v, 1) for v in np.linspace(.08, 1, 12)] + [(1, u) for u in np.linspace(.93, .05, 13)], .0105); ribete_en(m, f, [(.5, u) for u in np.linspace(.06, .88, 10)], .0050)

def vara(m, G_, a, frente, abajo=1.05, arriba=.98):
    """La vara de ella: caña de oro rosado que arriba es un loto abierto; sobre la flor gira el cubo rosado."""
    a = uni(a); f = uni(np.asarray(frente, float) - a*np.dot(frente, a)); s = np.cross(a, f); m.pieza('Baston', (0, 0, 0)); q = lambda h, x=0.0, z=0.0: G_ + a*h + s*x + f*z; R0, R1 = rgb('#8e3a5e'), rgb('#e08aa8'); az = random.Random(6)
    H = np.linspace(-abajo + .05, arriba*.60, 26); r = lambda h: .0235 + .006*suave((h - .2)/.5); m.loft([ovalo(q(h), s, f, r(h), r(h), n=8, p=2.0, fase=.5) for h in H], lambda u, k, c, n: mz(R0, R1, acota(.45 + .5*n[1] + .3*(k % 2))), 'Metal', jit=.03)
    an = lambda h, w, e=.012, co=oro, mt='Metal': m.loft([ovalo(q(h + x), s, f, w*k, w*k, n=10, p=2.1, fase=.5) for x, k in ((-e*1.3, .80), (-e, 1.0), (e, 1.0), (e*1.3, .80))], co, mt, jit=.02)
    for h, w, e in ((-abajo + .035, .034, .030), (-.165, .038, .010), (.165, .038, .010), (.34, .036, .008), (.40, .036, .008), (arriba*.60, .046, .016)): an(h, w, e)
    m.gema(q(-abajo + .010), -a, .026, .030, G1, 'Metal', n=6)
    for i, h in enumerate(np.arange(-.140, .150, .031)): m.loft([ovalo(q(h + e), s, f, .0295*k, .0295*k, n=9, p=2.1, fase=.5) for e, k in ((-.017, .86), (-.010, 1.02), (.010, 1.04), (.018, .86))], (T2, T3)[i % 2], 'Tela', jit=.05)
    c0 = arriba*.62; b = q(c0); c = q(c0 + .285)
    for n_, L, w, ab, su, g0, co in ((8, .200, .066, .78, .060, .5, (rgb('#c65bd0'), rgb('#f3b6ff'))), (8, .240, .064, .42, .040, 0, (rgb('#ee7fb0'), rgb('#ffe0ee'))), (6, .200, .046, .20, .015, .5, (rgb('#ffb9d6'), rgb('#ffffff')))):
        for i in range(n_): t = 2*math.pi*(i + g0)/n_; o = s*math.cos(t) + f*math.sin(t); d = uni(a + o*ab); petalo(m, b + o*.022 + a*.010, d, uni(o - a*ab*.5), L, w, -.030, .020, su, co, forma=LOTO, g=.010, canto=.008, nervio=False, dentro=co[1])
    m.loft([ovalo(q(c0 + h), s, f, w, w, n=10, p=2.1, fase=.5) for h, w in ((-.040, .030), (-.024, .052), (.010, .050), (.040, .030))], oro, 'Metal', jit=.02); [m.gema(q(c0 - .010, 0, e*.046), f*e, .018, .012, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]
    cubo(m, c, .058, 20, a)
    for sg in (1, -1):                                                                                                  # la media luna de oro que rodea el cubo
        ts = np.linspace(.55, 2.72, 15); P = [c + s*sg*math.sin(t)*.165 - a*math.cos(t)*.165 for t in ts]; w = [.004 + .014*math.sin(math.pi*i/14) for i in range(15)]; m.loft([ovalo(p, uni(p - c), f, w[i], w[i]*.8, n=6, p=2.2, fase=.5) for i, p in enumerate(P)], oro, 'Metal', jit=.02)
    for i in range(8): t = 2*math.pi*i/8 + .2; o = s*math.cos(t) + f*math.sin(t); m.mechon(c + o*.046 - a*.026, uni(a + o*.35), az.uniform(.08, .15), .017, .013, V(1, 1, 1), V(1, 1, 1), arriba=f, dobla=a*.6 + s*az.uniform(-.25, .25), quilla=1, mat=('Fuego', 'Chispa')[i % 2], perfil=((0, .35), (.25, 1), (.6, .62), (1, 0)), jit=0, jit_p=0)
    for i in range(7): o = s*az.uniform(-1, 1) + f*az.uniform(-1, 1); m.gema(c + o*.10 + a*az.uniform(.05, .30), a, az.uniform(.006, .010), .010, V(1, 1, 1), ('Chispa', 'Sol')[i % 2], n=4)
    for sg, L in ((1, .42), (-1, .34)):                                                                                 # dos cintas
        p = q(c0 - .055, sg*.02); vi = S.get('viento', V(0, 0, 0)); K = 12; ma = []
        for i in range(K + 1): u = i/K; x = p + V(sg*(.030 + .10*u) + .020*math.sin(u*7 + sg), -L*u, .020*math.cos(u*6)) + vi*.35*u*u; w = .020*(.6 + .5*u); ma.append([(x + X*w*e, Z) for e in (-1, 0, 1)])
        tela(m, ma, .006, lambda u, v, cc, n: mz(M1, rgb('#ffd3e6'), suave(u*1.2)), jit=.04)
    S['foco'] = c; return c

def cinto(m):
    """Cinto ancho con la hebilla del ojo, tres frascos con sus magias y el grimorio de bolsillo."""
    ella = S['ella']; m.pieza('Cinto', (0, 0, 0), 'Cadera'); m.blandas['Cinto'] = lambda P: (['Cadera', 'Torso'], np.array([[1 - t, t] for t in (suave((y - .90)/.10) for y in P[:, 1])])); P_T = S['P_T']; N = 40; an = lambda y, k: np.array([P_T(360*(j + .5)/N, y, k) for j in range(N)])
    m.loft([an(y, k) for y, k in ((.868, .040), (.872, .060), (.884, .064), (.890, .056), (.946, .054), (.952, .062), (.964, .060), (.968, .036))], lambda u, k, c, n: oro(u, k, c, n) if u < .42 or u > .60 else mz(L3, L2, acota(.5 + .6*n[1])) if not ella else mz(rgb('#b03c74'), rgb('#f07fae'), acota(.5 + .6*n[1])), 'Metal', jit=.03)
    f = superficie(lambda g, y: P_T(g, y, .058), lambda g, y: P_T.eje(y))
    for j in range(16):
        g = 28 + (360 - 56)*(j + .5)/16; p, n = f(g, .918); m.gema(p, n, .013, .009, V(1, 1, 1) if j % 3 == 1 else G1, 'Gema' if j % 3 == 1 else 'Metal', n=6)
    c, n = f(0, .918); h = superficie(lambda x, y: c + X*x + Y*y + Z*(.022 - 1.1*x*x), c - Z)
    if ella:
        for i in range(10): t = 2*math.pi*(i + .5)/10; d = X*math.cos(t) + Y*math.sin(t); petalo(m, c + d*.030 + Z*.010, d, Z, .090 if abs(math.cos(t)) > .5 else .072, .028, .006, .008, 0, (rgb('#f07fae'), rgb('#ffe9f3')) if i % 2 else (M1, M0), forma=LOTO, g=.010, nervio=False, canto=.006)
    ojo_en(m, h, (0, 0), .086 if not ella else .056, (1, 1), .0 if not ella else .010, .03, .03)
def colgantes(m, E):
    """Frascos y grimorio: cuelgan derechos del cinto."""
    m.pieza('Frascos', (0, 0, 0)); ab = uni(-Y)
    for i, (g, mt, mt2, L) in enumerate(((-34, 'Fuego', 'Sol', .070), (-48, 'Hielo', 'HieloLuz', .100), (-62, 'Rayo', 'RayoLuz', .078))):
        p, n = cintura(E, g if not S['ella'] else g - 14, .885, .098 if not S['ella'] else .150); q = p + n*(.030 if not S['ella'] else .075) - Y*L; m.tubo([p - n*.02 + Y*.02, p, q], [.007]*3, L1, 'Piel', n=5); s = uni(np.cross(Y, n)); r = .030
        m.loft([ovalo(q - Y*h, s, n, r*k, r*k, n=8, p=2.1, fase=.5) for h, k in ((0, .50), (.016, .55), (.020, .42), (.034, .46), (.052, .96), (.100, 1.0), (.114, .72))], lambda u, k, c, nn: oro(u, k, c, nn) if u < .30 else V(1, 1, 1), 'Metal' if False else 'Cristal' + mt, jit=.02); m.loft([ovalo(q - Y*h, s, n, r*k, r*k, n=8, p=2.1, fase=.5) for h, k in ((-.006, .55), (.020, .66), (.026, .50))], oro, 'Metal', jit=.02); m.loft([ovalo(q - Y*h, s, n, r*1.04, r*1.04, n=8, p=2.1, fase=.5) for h in (.070, .078)], oro, 'Metal', jit=.02)
    m.pieza('Grimorio', (0, 0, 0)); p, n = cintura(E, 74, .885, .100 if not S['ella'] else .165); n = uni(n*V(1, 0, 1)); s = uni(np.cross(Y, n)); c = p + n*.040 - Y*.130; u_ = uni(Y + s*.10); s = np.cross(u_, n); w, h, g = .078, .100, .030
    m.caja(c, s, u_, n, (w*.93, h*.94, g*.80), lambda u, k, cc, nn: mz(I2, I1, .5 + .3*math.sin(cc[1]*900)), 'Tela', b=.10, jit=.05)
    for e in (1, -1): m.caja(c + n*e*g, s, u_, n, (w, h, .0075), mz(L2, L1, .4 if e > 0 else .1), 'Piel', b=.35, jit=.04)
    m.caja(c - s*w, n, u_, s, (g + .006, h, .010), L2, 'Piel', b=.35)
    for a in (1, -1):
        for b in (1, -1): m.caja(c + n*(g + .004) + s*a*(w - .016) + u_*b*(h - .016), s, u_, n, (.020, .020, .008), oro, 'Metal', b=.4)
    f = superficie(lambda x, y: c + s*x + u_*y + n*(g + .008), c); ojo_en(m, f, (0, 0), .036, (1, 1), 0, .05, .05)
    for a in (-.032, .032): m.tubo([p + s*a + Y*.03 - n*.03, p + s*a + n*.02, c + s*a + u_*h + n*.0], [.009]*3, L1, 'Piel', n=5)

def manto(m, E, largo=1.300):
    """El manto que se ve jugando: morado hondo, orla de oro, estrellas y el ojo grande bordado; abierto al medio para la cola."""
    ella = S['ella']; F, C = 24, 30; U_ = np.linspace(0, 1, C); w = .86 if not ella else .74; ab = 2.05; vi = np.asarray(E.d.get('viento', V(0, 0, 0)), float); fo = (lambda u: 1.0) if not ella else (lambda u: .80 + .20*(1 - abs(4*abs(u - .5) - 1)**1.5)); pl = [[((u - .5)*w*(1 + (ab - 1)*f/(F - 1)), -largo*fo(u)*f/(F - 1)) for u in U_] for f in range(F)]; q = lambda u: V(.275*math.cos(math.pi*u), 1.400 - .012*math.sin(math.pi*u), -.030 - .215*math.sin(math.pi*u)); ag = np.array([E.mundo('Pecho', q(u)) + E.giro('Pecho', V(math.cos(math.pi*u), 0, -math.sin(math.pi*u)))*.020*math.cos(u*2*math.pi*7) for u in U_])
    T = E.W['Pecho']; X0 = np.array([[ag[c] - Y*largo*fo(U_[c])*.98*f/(F - 1) - T[:, 2]*(.02 + .22*f/(F - 1)) + T[:, 0]*(.5 - U_[c])*w*(ab - 1)*.8*f/(F - 1) for c in range(C)] for f in range(F)]); ch = choques(E, True, .085)
    for l in 'DI': ch += [capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .125, .105)]
    Q = cuelga(E, pl, ag, X0, ch, vi, 3.0, corte=(C//2, 11), aire=3.0, doblez=.10); f, N = superficie_de(Q, E.mundo('Pecho', V(0, 1.1, .1))); m.pieza('Manto', (0, 0, 0))
    a, b = (M3, M2) if not ella else (M2, M1); col = lambda c, n, u, v: mz(a, b, acota(.45 + .40*n[1] + .35*abs(n[0]))); do = lambda c, n, u, v: mz(M4, AZUL[3], .5)
    for c0, c1 in ((0, C//2), (C//2, C)): pano(m, Q[11:, c0:c1], N[11:, c0:c1], .012, lambda c, n, u, v: col(c, n, u, v), 'Tela', dorso=do, borde=G2, jit=.03)
    pano(m, Q[:12], N[:12], .012, col, 'Tela', dorso=do, borde=G2, jit=.03)
    lado = 1.0 if np.dot(Q[2, -1] - Q[2, 0], E.giro('Pecho', X)) < 0 else -1.0; an = w*1.20; esc = (an, -largo); f2 = lambda v, u: f(v, u, .001); md = (C//2 - .5)/(C - 1)
    # la orla: dos cordones y greca de triángulos
    h = .5/(C - 1)
    for L in ([(0, u) for u in np.linspace(0, 1, 24)], [(1, u) for u in np.linspace(0, 1, 24)], [(v, 1) for v in np.linspace(0, md - h, 12)], [(v, 1) for v in np.linspace(md + h, 1, 12)], [(md - h, u) for u in np.linspace(.490, 1, 13)], [(md + h, u) for u in np.linspace(.490, 1, 13)]): ribete_en(m, f, L, .0115)
    for v0, v1 in ((.03, md - h - .012), (md + h + .012, .97)) if not ella else ():
        n_ = 7
        for i in range(n_): c = v0 + (v1 - v0)*(i + .5)/n_; dibujo(m, f2, [(-1, -1), (1, -1), (0, 1)], (c, .950), .036, (w*ab, -largo), dorado, 'Metal', .005, .001, 1/(C - 1), 1/(F - 1), lado)
        ribete_en(m, f, [(v, .905) for v in np.linspace(v0, v1, 12)], .006)
    if True: ojo_en(m, f2, (md, .355), .168 if not ella else .145, esc, .006, 1/(C - 1), 1/(F - 1), lado)
    for i, gr in enumerate((-78, -56, -34, 34, 56, 78)) if not ella else ():                                             # las pestañas de luz del ojo
        t = math.radians(gr); d = V(math.sin(t), math.cos(t), 0); p0, p1 = d*.200*V(1.15, .78, 1), d*(.262 if i in (2, 3) else .275)*V(1.15, .78, 1); L = [(md + lado*(p0 + (p1 - p0)*k)[0]/an,   .355 - (p0 + (p1 - p0)*k)[1]/largo) for k in np.linspace(0, 1, 5)]; m.trazo([(p + n*.006, n) for p, n in (f2(*z) for z in L)], .012, .009, G1, 'Metal', lambda x: 1.0 - .8*x)
    az = random.Random(8); st = np.array([(math.cos(math.pi*i/4 + math.pi/2)*(1 if i % 2 == 0 else .34), math.sin(math.pi*i/4 + math.pi/2)*(1 if i % 2 == 0 else .34)) for i in range(8)])
    for v, u, k in ((.13, .30, .024), (.20, .52, .030), (.10, .66, .020), (.27, .72, .022), (.36, .62, .018), (.88, .30, .024), (.80, .52, .030), (.91, .68, .020), (.74, .74, .022), (.65, .62, .018), (.16, .84, .024), (.36, .84, .020), (.64, .85, .020), (.85, .84, .024)): dibujo(m, f2, st, (v, u), k, esc, lambda *q: V(1, 1, 1), 'Escrito', .004, .001, 1/(C - 1), 1/(F - 1), lado)
    return f

def manga(m, E, sg):
    """Manga de campana: ceñida arriba y abierta como boca de campana en la muñeca; por dentro lleva la noche."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; tr, tH, tC = S['brazo_' + l]; pes = m.blandas_viejas['PielBrazo' + l]; K = 60; T_ = np.linspace(0, 1, K + 1); C_ = E.lleva(pes, np.array([tr.C[int(round(t*60))] for t in T_])); d1 = uni(C_[-1] - C_[-12]); arriba = max(0.0, d1[1]); fin = .965 - .30*arriba; t0 = tH*.55; R = 20; NN = 22; cen = lambda t: C_[min(K, int(round(t*K)))]*(1 - (t*K - int(t*K))*0) if False else np.array([np.interp(t, T_, C_[:, i]) for i in range(3)])
    P, N_, g = [], [], []; Nv = V(0, -1, .1); w0 = E.d.get('viento', V(0, 0, 0)); boca = .150 if not ella else .165
    for i in range(R + 1):
        x = i/R; t = t0 + (fin - t0)*x; c = cen(t); d = uni(cen(min(1, t + .03)) - cen(max(0, t - .03))); s, Nv = marco(d, Nv); b = suave((x - .38)/.62); r0 = float(np.interp(t, np.linspace(0, 1, 61), tr.R)); r = r0 + .024 + (boca - .030)*b**1.35; f = []
        for j in range(NN):
            a = 2*math.pi*j/NN; e = s*math.cos(a) + Nv*math.sin(a); ab = max(0.0, -e[1]); pli = 1 + (.06 + .10*b)*math.cos(a*7 + 1.0)*(b**.6)*.8; p = c + e*r*pli - Y*(.210 if not ella else .270)*b**1.8*ab**1.3*(1 - .75*arriba) + d*(-.035*b*(1 - ab)*(1 - arriba)) + w0*.10*b*b*ab; p[1] = max(p[1], .06); f.append(p)
        P.append(f)
    P = np.array(P); cs = np.array([cen(t0 + (fin - t0)*i/R) for i in range(R + 1)]); N_ = np.zeros_like(P)
    for i in range(R + 1): N_[i] = normales(P, cs[i], cv=True)[i]
    m.pieza('Manga' + l, (0, 0, 0)); pano(m, P, N_, .011, lambda c, n, u, v: mz(G2, G1, acota(.55 + .6*n[1])) if u > .945 else mz(T3, T2, acota(.5 + .5*n[1])) if .885 < u < .915 else mz(M2, M1, acota(.55 + .45*n[1] + .2*n[2])), 'Tela', cv=True, dorso=lambda c, n, u, v: mz(AZUL[3], AZUL[2], .35 + .4*u) if not ella else mz(rgb('#7a2350'), rgb('#ff9cc4'), .2 + .5*u), borde=G1, jit=.03); az = random.Random(5 + sg)
    m.tubo([P[-1][j % NN] + N_[-1][j % NN]*.006 for j in range(NN + 1)], [.0105]*(NN + 1), lambda u, k, c, n: mz(G2, G1, acota(.55 + .6*n[1])), 'Metal', n=5, jit=.02)
    for _ in range(26):                                                                                                 # estrellas del forro
        i, j = az.randint(int(R*.55), R - 2), az.randrange(NN); p, n = P[i][j], N_[i][j]; m.gema(p - n*.002, -n, az.choice((.006, .008, .011)), .003, V(1, 1, 1), 'Escrito', n=4)

# ------------------------------------------------------------------------------ BASTÓN (arma)
def cubo(m, c, r, gira=0.0, eje=Y):
    """El cubo de siempre, parado en una esquina: de frente es la pupila de raya."""
    q = uni(V(1, 1, 1)); v = np.cross(q, eje); s = np.linalg.norm(v); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); R = np.eye(3) + K + K @ K*((1 - np.dot(q, eje))/(s*s + 1e-9)); a = math.radians(gira); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ R
    e = [R[:, i] for i in range(3)]; m.caja(c, *e, (r*.80,)*3, V(1, 1, 1), 'Chispa', b=.18, jit=0); m.caja(c, *e, (r*.58, r*.58, r*.845), V(1, 1, 1), 'Sol', b=.10, jit=0); m.caja(c, e[1], e[2], e[0], (r*.58, r*.58, r*.845), V(1, 1, 1), 'Sol', b=.10, jit=0); m.caja(c, e[2], e[0], e[1], (r*.58, r*.58, r*.845), V(1, 1, 1), 'Sol', b=.10, jit=0)
    for i in range(3):                                                                                                  # las aristas, más hondas de color
        for s1 in (1, -1):
            for s2 in (1, -1): j, k = (i + 1) % 3, (i + 2) % 3; m.caja(c + (e[j]*s1 + e[k]*s2)*r*.735, e[j], e[k], e[i], (r*.115, r*.115, r*.84), V(1, 1, 1), 'Fuego', b=.3, jit=0)

def baston(m, G_, a, frente, abajo=1.05, arriba=.98):
    """Madera retorcida que arriba se abre en un ojo de oro; adentro flota el cubo. G_: dónde lo agarra; a: hacia arriba; frente: hacia dónde mira el ojo."""
    a = uni(a); f = uni(np.asarray(frente, float) - a*np.dot(frente, a)); s = np.cross(a, f); m.pieza('Baston', (0, 0, 0)); q = lambda h, x=0.0, z=0.0: G_ + a*h + s*x + f*z
    ser = lambda h: V(.012*math.sin(h*7.0 + .5), .010*math.sin(h*5.3 + 2.0), 0); r = lambda h: float(np.interp(h, (-abajo, -abajo*.6, -.10, .10, .5, arriba*.62), (.024, .030, .031, .031, .036, .044)))
    H = np.linspace(-abajo + .07, arriba*.64, 40); m.loft([ovalo(q(h, *ser(h)[:2]), s*math.cos(h*4) + f*math.sin(h*4), f*math.cos(h*4) - s*math.sin(h*4), r(h), r(h)*.86, n=8, p=2.0, fase=.5) for h in H], lambda u, k, c, n: mz(mz(W2, W1, acota(.5 + .5*n[1] + .2*n[2])), W0, .35*(k % 3 == 0)), 'Piel', jit=.05)
    for g0 in (0, math.pi): P = [q(h, *(ser(h)[:2] + np.array([math.cos(h*9 + g0), math.sin(h*9 + g0)])*(r(h) + .004))) for h in np.linspace(.20, arriba*.66, 26)]; m.tubo(P, [.0125*(.45 + .55*math.sin(math.pi*min(1, .08 + .9*i/25))) for i in range(26)], lambda u, k, c, n: mz(W3, W1, acota(.5 + .5*n[1])), 'Piel', n=5, jit=.04)      # la rama que se enrosca
    m.loft([ovalo(q(h, *ser(-abajo + .08)[:2]), s, f, w, w, n=10, p=2.1, fase=.5) for h, w in ((-abajo, .010), (-abajo + .030, .030), (-abajo + .085, .036), (-abajo + .10, .028))], oro, 'Metal', jit=.02)                                                                    # la contera
    for h0, h1 in ((-.135, .135),):                                                                                     # el puño
        for i, h in enumerate(np.arange(h0, h1, .030)): m.loft([ovalo(q(h + e, *ser(h)[:2]), s, f, (r(h) + .006)*k, (r(h) + .006)*k*.9, n=9, p=2.1, fase=.5) for e, k in ((-.017, .86), (-.010, 1.02), (.010, 1.04), (.018, .86))], (T2, T3)[i % 2], 'Tela', jit=.05)
        for h in (h0 - .022, h1 + .010): m.loft([ovalo(q(h + e, *ser(h)[:2]), s, f, (r(h) + .010)*k, (r(h) + .010)*k, n=10, p=2.1, fase=.5) for e, k in ((-.014, .85), (-.008, 1.05), (.008, 1.05), (.014, .85))], oro, 'Metal', jit=.02)
    hc = arriba - .02; c = q(hc); Rx, Ry_ = .150, .245; base = hc - Ry_
    m.loft([ovalo(q(base + h, 0), s, f, w, w*.8, n=10, p=2.2, fase=.5) for h, w in ((-.080, .044), (-.070, .058), (-.040, .062), (-.012, .050), (.012, .030))], oro, 'Metal', jit=.02); [m.gema(q(base - .050, 0, e*.048), f*e, .022, .015, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]
    al = lambda t: (Rx*math.sin(t)*(1 - .18*abs(math.cos(t))**3), -Ry_*math.cos(t))                                      # el párpado de oro: dos medias lunas que no se tocan arriba
    for sg in (1, -1):
        ts = np.linspace(.02, 2.74, 18); P = [q(hc + al(t)[1], sg*al(t)[0]) for t in ts]; w = [.026 + .018*math.sin(math.pi*min(1, i/17*1.05)) if i < 17 else .004 for i in range(18)]; se = []
        for i, p in enumerate(P): d = uni(P[min(17, i + 1)] - P[max(0, i - 1)]); o = uni(np.cross(d, f)); se.append(ovalo(p, o, f, w[i], w[i]*.72, n=8, p=2.4, fase=.5))
        m.loft(se, oro, 'Metal', jit=.02); p = P[-1]; d = uni(P[-1] - P[-3]); m.mechon(p - d*.012, d, .085, .017, .013, G1, G0, arriba=f, dobla=s*sg*.9, quilla=1, mat='Metal', perfil=((0, .8), (.35, 1), (.75, .55), (1, 0)))
        for i in (5, 9, 13): t = ts[i]; o = uni(P[i] - c); m.mechon(P[i] + o*.012, uni(o + a*.55), .070 + .012*(i == 9), .018, .012, G2, G0, arriba=f, dobla=a*.5, quilla=1, mat='Metal', perfil=((0, .9), (.35, 1), (.75, .6), (1, 0)))                                            # las pestañas
        P2 = [q(hc + al(t)[1]*.80, sg*al(t)[0]*.74) for t in np.linspace(.25, 2.6, 13)]; m.tubo(P2, [.0055 + .004*math.sin(math.pi*i/12) for i in range(13)], V(1, 1, 1), 'Gema', n=5, jit=0)
    cubo(m, c, .066, 20, a); az = random.Random(4); llama = lambda p, d, L, w, mt: m.mechon(p, d, L, w, w*.8, V(1, 1, 1), V(1, 1, 1), arriba=f, dobla=a*.6 + s*az.uniform(-.25, .25), quilla=1, mat=mt, perfil=((0, .35), (.25, 1), (.6, .62), (1, 0)), jit=0, jit_p=0)
    for i in range(9): t = 2*math.pi*i/9 + .2; o = s*math.cos(t) + f*math.sin(t); llama(c + o*.052 - a*.030, uni(a + o*.35), az.uniform(.10, .19), .020, ('Fuego', 'Chispa')[i % 2])
    for i in range(7): o = s*az.uniform(-1, 1) + f*az.uniform(-1, 1); m.gema(c + o*.10 + a*az.uniform(.05, .34), a, az.uniform(.006, .011), .010, V(1, 1, 1), ('Chispa', 'Sol')[i % 2], n=4)
    # una borla y dos cuentas que cuelgan de la cabeza
    p = q(base - .02, -.066); m.tubo([p, p - Y*.05 + X*.004, p - Y*.12], [.0045]*3, L1, 'Piel', n=4)
    for h, rr, co, mt in ((.055, .020, V(1, 1, 1), 'Gema'), (.095, .017, G1, 'Metal')): bola(m, p - Y*h, rr, co, mt, n=8)
    for j in range(8): t = 2*math.pi*j/8; m.mechon(p - Y*.112, uni(-Y + (X*math.cos(t) + Z*math.sin(t))*.16), .105, .011, .008, M1, M0, arriba=X*math.cos(t) + Z*math.sin(t), quilla=.8, perfil=((0, .6), (.4, 1), (.85, 1), (1, .5)), mat='Tela')
    S['foco'] = c; return c

# ------------------------------------------------------------------------------ todo junto
SLOTS = ('capucha', 'tunica', 'falda', 'sandalias', 'baston')
def materiales(m):
    for n, c, e in (('Fuego', (1.0, .20, .02), 1.0), ('Hielo', (.25, .70, 1.0), .9), ('Rayo', (1.0, .84, .25), 1.0)): m.material('Cristal' + n, (.04, .04, .04), emis=c, fuerza=e*.75, rug=.2)
def pegada(m, puesto):
    """Lo que se arma en reposo y sigue al cuerpo."""
    colores(); prepara()
    if 'tunica' in puesto: tunica(m); S['ella'] and cruce(m); collar(m); [f(m, s) for f in (hombrera, brazal) for s in (1, -1)]
    if 'falda' in puesto: cinto(m)
    if 'capucha' in puesto and S['ella']: diadema(m)
    elif 'capucha' in puesto: capucha(m); [alas(m, s) for s in (1, -1)]; espalda(m)
    if 'sandalias' in puesto: [sandalia(m, s) for s in (1, -1)]
def suelta(m, E, puesto):
    """Lo que se arma con la postura ya puesta."""
    if 'falda' in puesto: faldas(m, E); colgantes(m, E)
    if 'tunica' in puesto: manto(m, E); [manga(m, E, s) for s in (1, -1)]
    if 'capucha' in puesto and S['ella']: velo(m, E)
    if 'baston' in puesto and E.d.get('baston'): (vara if S['ella'] else baston)(m, *E.d['baston'])
def tapa(m, puesto):
    """Saca la piel que queda debajo de la tela, para que nada asome."""
    def quita(n, si): m.piezas[n]['caras'] = [f for f in m.piezas[n]['caras'] if not si(f[0].mean(0))]
    if 'tunica' in puesto: quita('PielTronco', lambda c: .93 < c[1] < 1.40); [quita('PielBrazo' + l, lambda c, sg=sg: abs(c[0]) < S['CODO'][0] and c[1] > S['CODO'][1] + .03) for l, sg in (('D', 1), ('I', -1))]
    if 'falda' in puesto: quita('PielTronco', lambda c: c[1] < .95); [quita('PielPierna' + l, lambda c: c[1] > .62) for l in 'DI']
