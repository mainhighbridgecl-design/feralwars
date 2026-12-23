"""Lumisán, el ajolote cantor: mascota de apoyo (V10).

Quién es: un ajolote que se cura cantando y no soporta ver a nadie herido. Sabe tres cantos, y cada par de branquias se sabe uno: las de abajo el de
la Vida, las del medio el del Maná y las de arriba el del Viento. El par que canta se abre y se enciende; así se sabe qué está cantando sin leer nada.
Al costado de la cola lleva escrita la primera frase de su Canto de Vida, en un pentagrama de verdad.

Es el esqueleto de Lumisán V9 (los mismos nombres y los mismos ejes), con hueso nuevo solo donde hacía falta: párpados, ojos, garganta, lengua, la punta
de cada branquia, dos tramos más de cola y el colgante. Por eso sirven sus 39 animaciones (lumisan_clips.py las lee del V9 y les suma vida).

Ejes: y arriba, +z adelante; R = +x, como en el V9. Uso: python3 herramientas/lumisan.py salida.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from piel_suave import Suave, cadena, linea

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAU = 2*math.pi

# ------------------------------------------------------------------ colores
C = {k: rgb(v) for k, v in dict(
    P0='#fff3ec', P1='#ffdcd6', P2='#f9b9bf', P3='#ee8fa4', P4='#d8627f',          # piel: lomo, cuerpo, costados, puntas
    V0='#fffaf5', V1='#f2dcef', V2='#d9b9dd',                                          # panza de perla, con sombra lila
    R='#ff7f93',                                                                       # rubor
    T0='#c8405f', T1='#ef8196', T2='#ffb0bf',                                             # branquias
    F0='#e9476a', F1='#ff86a0', F2='#ffc3d2', F3='#fff0f4',                            # flecos
    A0='#f3a0b8', A1='#f7bfd6', A2='#e3c8f2', A3='#cfe0ff',                            # aletas: rosa, lila y el borde celeste
    O0='#0b0614', O1='#2a1246', O2='#8a3fd0', O3='#ff86cf',                            # ojo
    B0='#ea7088', B1='#c0476a', B2='#8a2650', L0='#ff8d9c', L1='#e65c74',              # boca y lengua
    K0='#2f7a78', K1='#174648', M0='#ffd880', M1='#d9962f', M2='#8a5516',              # cordón y oro
    PE='#ffe6b0', PES='#5a1a3c').items()}
TINTA = (.56, .56, .56)          # el sol del juego dobla lo que ilumina: la piel clara va a poco más de la mitad

# ------------------------------------------------------------------ esqueleto (pivotes en reposo)
Z_ESP = dict(Tronco_1=.39, Tronco_2=.135, Tronco_3=-.105, Cola_1=-.335, Cola_1B=-.505, Cola_2=-.675, Cola_2B=-.845, Cola_3=-1.015, Cola_3B=-1.19, Cola_4=-1.36)
def y_esp(z): return .945 + .012*math.cos(z*1.4)
H = {}          # nombre -> (pivote, madre)
H['Raiz'] = ((0, 0, 0), None); H['Cabeza'] = ((0, .97, .47), 'Raiz'); H['Mandibula'] = ((0, .955, .655), 'Cabeza'); H['Lengua'] = ((0, .925, .74), 'Mandibula'); H['Garganta'] = ((0, .845, .60), 'Cabeza')
OJO = np.array((.335, 1.118, .925)); OJO_N = uni((.70, .24, .68)); R_OJO = .128
for l, q in (('R', 1), ('L', -1)):
    H['Ojo_' + l] = (tuple(OJO*(q, 1, 1)), 'Cabeza'); H['Parpado_' + l] = (tuple(OJO*(q, 1, 1)), 'Cabeza'); H['ParpadoBajo_' + l] = (tuple(OJO*(q, 1, 1)), 'Cabeza')
# branquias: raíz, hacia dónde sale, cuánto y hacia dónde se dobla, largo
BRAN = {1: ((.372, 1.195, .490), (.46, .88, .02), (.40, -.26, -.44), .82), 2: ((.425, 1.090, .475), (.93, .38, -.10), (-.02, .10, -.62), .84), 3: ((.408, .980, .462), (.90, -.16, -.34), (-.14, .34, -.46), .76)}
def curva_bran(i, lado=1, n=25):
    r, d, g, L = BRAN[i]; m = np.array((lado, 1, 1.0)); r, d, g = np.array(r)*m, uni(d)*m, np.array(g)*m; u = np.linspace(0, 1, n)[:, None]; p = r + L*(d*u + g*u*u); return p
for l, q in (('R', 1), ('L', -1)):
    for i in (1, 2, 3): c = curva_bran(i, q, 101); H[f'Gill_{l}_{i}'] = (tuple(c[0]), 'Cabeza'); H[f'Gill_{l}_{i}_Punta'] = (tuple(c[40]), f'Gill_{l}_{i}'); H[f'Gill_{l}_{i}_Fin'] = (tuple(c[70]), f'Gill_{l}_{i}_Punta')
pa = 'Raiz'
for n, z in Z_ESP.items(): H[n] = ((0, y_esp(z), z), pa); pa = n
PATAS = {'Delantera': ((.253, .840, .330), (.360, .732, .240), (.370, .645, .100), 'Tronco_1'), 'Trasera': ((.180, .850, -.300), (.300, .770, -.390), (.310, .700, -.520), 'Tronco_3')}
for k, (a, b, c, t) in PATAS.items():
    for l, q in (('R', 1), ('L', -1)):
        m = np.array((q, 1, 1.0)); H[f'Aleta_{k}_{l}'] = (tuple(m*a), t); H[f'Aleta_{k}_{l}_Codo'] = (tuple(m*b), f'Aleta_{k}_{l}'); H[f'Aleta_{k}_{l}_Pie'] = (tuple(m*c), f'Aleta_{k}_{l}_Codo')
PIE = {'Delantera': ((-.087, .026, -.996), (.001, 1.0, .026)), 'Trasera': ((-.214, .161, -.964), (.018, .987, .161))}          # hacia dónde apunta el pie y su empeine (los del V9)
H['Colgante'] = ((0, .752, .435), 'Tronco_1')
ESPALDA = ['Cabeza', *Z_ESP]
_cen = [.56] + [(a + b)/2 for a, b in zip(list(Z_ESP.values()), list(Z_ESP.values())[1:] + [-1.56])]
PESO = cadena(ESPALDA, _cen)
def largo(P): return np.clip((1.14 - np.asarray(P)[:, 2])/2.78, 0, 1)          # 0 en la nariz, 1 en la punta de la cola

# ------------------------------------------------------------------ perfiles
def _c(z, *k): return curva(sorted(k), z)
def cab(z):
    """Cabeza en z: medio ancho, y de arriba, y de la comisura, y de abajo."""
    f = max(0.0, min(1.0, (z - .62)/.515)); w = _c(min(z, .62), (.34, .300), (.42, .372), (.50, .446), (.57, .492), (.62, .504))*max(0, 1 - f**2.35)**(1/1.95)
    yb = .950 + .078*min(1.0, max(0.0, (1.135 - z)/.42))**1.5 - .02*max(0, .66 - z)/.3
    ys = _c(min(z, .70), (.34, 1.140), (.42, 1.190), (.50, 1.240), (.60, 1.285), (.70, 1.300)); ys = yb + (ys - yb)*max(0, 1 - max(0, (z - .70)/.435)**2.45)**(1/2.0)
    yi = _c(min(z, .72), (.34, .772), (.42, .757), (.50, .757), (.60, .768), (.72, .788)); yi = yb - (yb - yi)*max(0, 1 - max(0, (z - .72)/.415)**2.4)**(1/2.1); return w, ys, yb, yi
CUE = [(.56, .30, .15, .14), (.50, .335, .175, .165), (.42, .330, .192, .182), (.34, .316, .202, .200), (.25, .312, .209, .214), (.16, .322, .212, .230), (.07, .334, .212, .240), (-.02, .336, .209, .241), (-.11, .324, .204, .231), (-.20, .299, .198, .213), (-.29, .264, .191, .192), (-.38, .224, .183, .170),
       (-.47, .188, .174, .153), (-.56, .158, .165, .139), (-.66, .131, .154, .127), (-.77, .107, .141, .115), (-.89, .086, .127, .103), (-1.01, .068, .111, .091), (-1.13, .052, .094, .078), (-1.25, .038, .075, .063), (-1.36, .026, .055, .047), (-1.46, .015, .035, .031), (-1.54, .005, .014, .013)]
_CZ = [c[0] for c in CUE][::-1]
def cue(z): return tuple(np.interp(z, _CZ, [c[k] for c in CUE][::-1]) for k in (1, 2, 3))
def aleta(z):
    """Cuánto sobresalen la aleta de arriba y la de abajo."""
    a = _c(z, (-1.62, .0), (-1.54, .075), (-1.42, .150), (-1.25, .215), (-1.05, .252), (-.85, .250), (-.65, .205), (-.45, .142), (-.25, .098), (-.05, .080), (.12, .060), (.24, .0))
    b = _c(z, (-1.62, .0), (-1.54, .060), (-1.42, .115), (-1.25, .158), (-1.05, .172), (-.85, .160), (-.65, .115), (-.50, .050), (-.40, .0)) if z < -.40 else 0.0
    on = 1 + .07*math.sin(z*17) ; return max(0, a*on), max(0, b*(1 + .08*math.sin(z*19 + 1)))

# ------------------------------------------------------------------ cómo se pinta la piel
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
def pinta(P, N):
    """Lomo casi blanco, costados rosados, panza de perla; las puntas (hocico, patas, cola) más rosadas."""
    P, N = np.asarray(P, float), np.asarray(N, float); arr = np.clip(N[:, 1]*.5 + .5, 0, 1); q = _m(C['P2'], C['P1'], (arr - .28)/.28); q = _m(q, C['P0'], (arr - .58)/.36); q = _m(q, C['V1'], (.36 - arr)/.16); q = _m(q, C['V0'], (.18 - arr)/.18)
    z = P[:, 2]; q = _m(q, C['P2'], (-z - .55)/1.1*.75)
    ch = np.exp(-(((np.abs(P[:, 0]) - .462)/.085)**2 + ((P[:, 1] - 1.035)/.050)**2 + ((z - .800)/.095)**2)); q = _m(q, C['R'], ch*1.05)          # rubor, debajo del ojo
    ho = np.exp(-((P[:, 0]/.20)**2 + ((P[:, 1] - 1.04)/.085)**2 + ((z - 1.13)/.075)**2)); return _m(q, C['P2'], ho*.55)
def pinta_aleta(P, N):
    P = np.asarray(P, float); out = []
    for x, y, z in P:
        _, t, b = cue(z); h = y - y_esp(z); a, d = aleta(z); u = (h - t)/max(.02, a) if h > 0 else (-h - b)/max(.02, d); u = min(1, max(0, u)); c = mz(C['P2'], C['A0'], min(1, u*2.2)); c = mz(c, C['A1'], min(1, max(0, u - .30)/.30)); c = mz(c, C['A2'], min(1, max(0, u - .56)/.24)); c = mz(c, C['A3'], min(1, max(0, u - .80)/.18))
        s = (z + .32*abs(h))*21; r = .5 + .5*math.cos(TAU*s/1.0*.5); out.append(c*(1 - .16*(r**6)*(u < .93)))
    return np.array(out)


# ------------------------------------------------------------------ gestos que se arman con los huesos nuevos
def parpados(l, arriba=1.0, abajo=1.0):
    """1 = abierto, 0 = cerrado (cada uno tapa medio ojo); más de 1 = bien abierto; abajo menos de 0 = sonríe con los ojos."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); t = marco(n, (0, 1, 0))[1]; e = np.cross(n, t)
    return {f'Parpado_{l}': dict(r=eje_giro(e, 1.12*arriba)), f'ParpadoBajo_{l}': dict(r=eje_giro(e, -1.02*abajo))}

# ------------------------------------------------------------------ piezas
def construir(d=1.0, hornear=True):
    """d: cuánto detalle (1 = el modelo entero; .45 = el liviano para celulares viejos)."""
    m = Suave('Lumisan', 11); m.jit, m.jit_p = .012, .012; n_ = lambda k, mi=3: max(mi, int(round(k*d)))
    m.material('Piel', TINTA); m.material('Mojado', (.62, .62, .62), alfa=.9); m.material('Oro', (.62, .62, .62), met=.4, alfa=.8); m.material('Cuero', TINTA)
    m.material('Brillo', emis=(1, 1, 1), fuerza=1.15); m.material('Peca', emis=tuple(C['PE']), fuerza=1.05); m.material('Perla', TINTA)
    for n, (p, pa) in H.items(): m.pieza(n, p, pa)
    cabeza(m, d, n_); cuerpo(m, d, n_); ojos(m, d, n_); boca(m, d, n_)
    for l, q in (('R', 1), ('L', -1)):
        for i in (1, 2, 3): branquia(m, l, q, i, d, n_)
        for k in PATAS: pata(m, k, l, q, d, n_)
    adornos(m, d, n_)
    if hornear:          # los párpados quedan sin sombra propia: en reposo están medio metidos en la cabeza, y al moverse mostrarían una mancha
        par = [(f, np.array(f[2])) for n in H if n.startswith('Parpado') for f in m.piezas[n]['caras']]
        m.hornear_luz(sin_mats=('Brillo', 'Peca'), dist=.42, minimo=.50, gama=.9, tinte=(1.0, .90, .95), suelo=-9.0)
        for f, c in par: f[2] = c*.94
    return m


def _arcos(z, ns, ni, w=None):
    """Media vuelta de arriba (de la comisura derecha a la izquierda) y la de abajo (de vuelta) para una rebanada de la cabeza."""
    w0, ys, yb, yi = cab(z); w0 = w0 if w is None else w; sup, inf = [], []
    for k in range(ns + 1):
        a = math.pi*k/ns; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c)**(2/2.35), c); y = abs(s)**(2/2.15); mej = 1 + .035*math.sin(min(math.pi, 2*min(a, math.pi - a)))          # la mejilla sobresale un poco más arriba de la boca
        sup.append((w0*x*mej, yb + (ys - yb)*y, z))
    for k in range(ni + 1):
        a = math.pi + math.pi*k/ni; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c)**(2/2.5), c); y = abs(s)**(2/2.0); inf.append((w0*x, yb - (yb - yi)*y, z))
    return np.array(sup), np.array(inf)
ZB = .715          # la comisura de la boca

def cabeza(m, d, n_):
    ns, ni = 2*n_(13, 5), 2*n_(8, 4); at = list(np.linspace(.34, ZB, n_(8, 4) + 1)); u = np.linspace(0, 1, n_(13, 6) + 1)[1:]; de = list(ZB + (1.135 - ZB)*np.sin(u*math.pi/2)**.92); Zs = at + de; S = [_arcos(z, ns, ni) for z in Zs]
    piel = dict(suav=.86, grupo='piel', pliegue=62, col=pinta, mezcla=.85, largo=largo, canta=.16); cen = lambda c: (0, 1.0, min(c[2], .9))
    m.en('Cabeza')
    with m.con(**piel): m.manto([s[0] for s in S], C['P1'], fuera=cen)
    # abajo: el cuero de la quijada se estira entre la cabeza, la mandíbula y la garganta
    def pq(P):
        P = np.asarray(P, float); z = P[:, 2]; _y = np.array([cab(q)[2] for q in z]); ma = np.clip((z - (ZB - .13))/.17, 0, 1); ma = ma*ma*(3 - 2*ma); ba = np.clip((_y - P[:, 1])/.11, 0, 1); ga = np.exp(-(((z - .60)/.17)**2))*ba*.85*(np.abs(P[:, 0]) < .47)
        W = np.stack([(1 - ma)*(1 - ga), ma*(1 - ga), ga], 1); return ['Cabeza', 'Mandibula', 'Garganta'], W
    canta = lambda P: .16 + .84*np.exp(-(((np.asarray(P)[:, 2] - .60)/.17)**2 + (np.asarray(P)[:, 0]/.27)**2))*np.clip((.90 - np.asarray(P)[:, 1])/.07, 0, 1)
    with m.con(**{**piel, 'peso': pq, 'canta': canta}): m.manto([s[1] for s in S], C['V0'], fuera=cen)
    # labios: el canto de cada uno, hacia adentro
    F = [s for z, s in zip(Zs, S) if z >= ZB - 1e-6]
    for lado in (0, 1):
        ex = lambda s, k: s[0][0 if k == 0 else -1]; borde = [ex(s, 0) for s in F] + [ex(s, 1) for s in F[::-1][1:]]; borde = np.array(borde); den = borde*(.955, 1, 1) + (0, .020 if lado == 0 else -.016, -.018); den[:, 2] = np.maximum(den[:, 2], ZB - .02)
        with m.con(suav=.6, grupo='labio' + str(lado), peso=pq if lado else None, largo=0.0): m.manto([borde, den], C['B0'], fuera=lambda c, q=lado: (0, c[1] + (.3 if q == 0 else -.3), .8), jit=0)
    # la sonrisa: una línea que nace en el centro y sube hasta un hoyuelo en cada mejilla
    up = np.array([s_[0][0] for s_ in F]); Q = [p*(-1, 1, 1) for p in up] + [p for p in up[::-1][1:]]; L_ = []
    for k, p in enumerate(Q): t = uni(Q[min(k + 1, len(Q) - 1)] - Q[max(k - 1, 0)]); nn = uni(np.cross(t, (0, 1, 0))); nn = nn if np.dot(nn, p - V(0, p[1], .55)) > 0 else -nn; L_.append((p + nn*.0015 + V(0, .001, 0), nn))
    m.en('Cabeza')
    with m.con(suav=0, canta=0): m.trazo(L_, .0074, .0042, C['B0'], 'Piel', perfil=lambda u: .30 + .70*min(1, 5.5*min(u, 1 - u))**.7)
    for q in (1, -1):
        e = L_[-1] if q > 0 else L_[0]; ho = [e[0]*(1, 1, 1) + V(q*(.000 + .010*t), .000 + .034*t - .018*t*t, .004 - .030*t) for t in (0, .35, .7, 1.0)]; r = m.pegar(['Cabeza'], [h + V(q*.3, 0, 0) for h in ho], [(-q, 0, 0)]*4); r = [x for x in r if x]
        with m.con(suav=0): m.trazo([(p_ + n_2*.001, n_2) for p_, n_2 in r], .0070, .0036, mz(C['B0'], C['P3'], .35), 'Piel', perfil=lambda u: 1.0 - .75*u)
    # nariz
    r = m.pegar(['Cabeza'], [(q*.060, 1.066, 1.5) for q in (1, -1)], [(0, 0, -1)]*2)
    for q in r:
        if q: p, n = q; m.gema(p - n*.004, n, .013, .007, C['P4']*.75, 'Piel', n=6, h2=.004, aplana=.7)


def boca(m, d, n_):
    """Por dentro: paladar, piso de la boca y la lengua. Solo se ven cuando abre."""
    Zs = np.linspace(ZB - .10, 1.10, n_(8, 4)); na = 2*n_(8, 4); arr, aba = [], []
    for z in Zs:
        w, ys, yb, yi = cab(max(z, .50)); w *= .965; A, B = [], []
        for k in range(na + 1): a = math.pi*k/na; q_ = min(1, max(0, (abs(math.cos(a)) - .30)/.30)); A.append((w*math.cos(a), yb + .006 + min(.10, (ys - yb)*.45)*math.sin(a)*(1 - q_*q_*(3 - 2*q_)), z))          # plano bajo los ojos: si no, el globo se asoma por el paladar
        for k in range(na + 1): a = math.pi*k/na; B.append((w*math.cos(a), yb - .008 - min(.085, (yb - yi)*.62)*math.sin(a), z))
        arr.append(A); aba.append(B)
    osc = lambda P, N: _m(C['B2'], C['B0'], (np.asarray(P)[:, 2] - .66)/.34)
    m.en('Cabeza')
    with m.con(suav=.8, grupo='paladar', col=osc, mezcla=.5): m.manto(arr, C['B1'], fuera=lambda c: (c[0]*2.2, c[1] + .5, c[2]), jit=0)
    z0 = Zs[0]; w, ys, yb, yi = cab(z0); G = [[(w*.96*f*math.cos(a), yb - .03 + .20*f*math.sin(a), z0 - .035*(1 - f)) for a in np.linspace(0, TAU, 2*n_(8, 5) + 1)] for f in (1.0, .6, .02)]
    with m.con(suav=.8, grupo='fondo', col=lambda P, N: np.repeat(C['B2'][None], len(P), 0)): m.manto(G, C['B2'], fuera=lambda c: (c[0], c[1], c[2] - 1), jit=0)
    m.en('Mandibula')
    with m.con(suav=.8, grupo='piso', col=osc, mezcla=.5): m.manto(aba, C['B1'], fuera=lambda c: (c[0]*2.2, c[1] - .5, c[2]), jit=0)
    m.en('Lengua')
    S = [ovalo((0, .912 + .006*math.sin(3*u), .735 + .285*u), X, Y, .165*max(.02, 1 - abs(2*u - .82)**3.2)**.5 if u < .999 else .01, .030*max(.05, 1 - u**4), .018, n=n_(12, 6), p=2.2) for u in np.linspace(0, 1, n_(7, 4))]
    with m.con(suav=.9, grupo='lengua', col=lambda P, N: _m(C['L1'], C['L0'], np.asarray(N)[:, 1])): m.loft(S, C['L0'], 'Mojado', jit=0)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


def cuerpo(m, d, n_):
    n = 2*n_(10, 5); m.en('Tronco_2'); piel = dict(suav=.86, grupo='piel', pliegue=62, col=pinta, mezcla=.85, largo=largo, peso=PESO, canta=.16)
    # surcos de los costados: catorce pliegues finos, como los de un ajolote de verdad
    zz = []; z = .56
    while z > -1.54: zz.append(z); z -= .030/max(.4, d) if z > -.42 else .050/max(.4, d)
    zz.append(-1.545); S = []
    for z in zz:
        w, t, b = cue(z); g = .5 + .5*math.cos(TAU*(z - .18)/.09); s = 1 - .030*(g**3)*(1 if -.30 < z < .22 else 0); q = ovalo((0, y_esp(z), z), X, Y, w, t, b, n=n, p=2.25); a = np.abs((q[:, 1] - y_esp(z))/max(t, b)); q[:, 0] *= 1 - (1 - s)*np.clip(1.25 - 1.3*a, 0, 1); S.append(q)
    with m.con(**piel): m.manto(S, C['P1'], fuera=lambda c: (0, y_esp(c[2]), c[2]), cerrado=True)
    # aletas: una hoja de dos caras con nervios y el borde encendido
    for signo in (1, -1):
        zz = [z for z in np.arange(.24 if signo > 0 else -.40, -1.625, -.040/max(.45, d))] + [-1.625]; G = {1: [], -1: []}
        for z in zz:
            w, t, b = cue(max(z, -1.54)); a = aleta(z)[0 if signo > 0 else 1]; base = (t if signo > 0 else b)*(.55 if z > -1.50 else 0)
            for q in (1, -1): G[q].append([(q*(.026*(1 - u)**.8*(1 if z > -1.45 else .5) + .0045), y_esp(max(z, -1.62)) + signo*(base + (a + (t if signo > 0 else b) - base)*u), z - .05*u*u) for u in (0, .38, .62, .84, 1.0)])
        borde = lambda P, sg=signo: np.array([min(1, max(0, ((sg*(y - y_esp(z)) - (cue(z)[1] if sg > 0 else cue(z)[2]))/max(.03, aleta(z)[0 if sg > 0 else 1]) - .55)/.45)) for _, y, z in np.asarray(P)])
        al = dict(suav=.75, grupo=f'aleta{signo}', pliegue=80, col=pinta_aleta, mezcla=.6, largo=largo, peso=PESO, canta=lambda P, f=borde: .22 + .70*f(P), vuela=lambda P, f=borde: .030*f(P)*np.clip((.1 - np.asarray(P)[:, 2])/.8, 0, 1))
        with m.con(**al):
            for q in (1, -1): m.manto(G[q], C['A0'], fuera=lambda c, q=q: (-q, c[1], c[2]))
            m.manto([[g[-1] for g in G[1]], [g[-1] for g in G[-1]]], C['A3'], fuera=lambda c, sg=signo: (0, c[1] - sg, c[2]), jit=0)
    # collar de piel donde salen las branquias
    for l, q in (('R', 1), ('L', -1)):
        pts = [(q*.10, .782, .452), (q*.24, .800, .455), (q*.345, .860, .460), (q*.405, .945, .463), (q*.425, 1.04, .468), (q*.398, 1.13, .472), (q*.340, 1.195, .476), (q*.270, 1.225, .480)]; m.en('Cabeza')
        with m.con(suav=.9, grupo='collar' + l, col=lambda P, N: _m(pinta(P, N), C['P3'], np.full(len(P), .42)), largo=largo, canta=.2): m.tubo(pts, [.018, .036, .048, .054, .054, .046, .030, .010], C['P2'], 'Piel', n=n_(9, 5), jit=0)


def branquia(m, l, q, i, d, n_):
    P = curva_bran(i, q, 25); nom = [f'Gill_{l}_{i}', f'Gill_{l}_{i}_Punta', f'Gill_{l}_{i}_Fin']; f = linea(nom, P, (.20, .55, .86)); L = BRAN[i][3]; m.en(nom[0]); us = np.linspace(0, 1, n_(13, 6)); az = np.random.RandomState(40 + i)
    pt = lambda u: np.array([np.interp(u, np.linspace(0, 1, 25), P[:, k]) for k in range(3)])
    tal = lambda P_, N_: np.array([mz(mz(C['T0'], C['T1'], min(1, u/.45)), C['T2'], min(1, max(0, u - .45)/.5)) for u in f.largo(P_)])
    rad = lambda u: .040*(1 - u)**.8 + .0105 + .016*max(0, 1 - u/.10)
    with m.con(peso=f, suav=.9, grupo=f'tallo{l}{i}', col=tal, par=i, canta=lambda P_: np.clip(f.largo(P_) - .15, 0, 1)*.60, largo=.10, vuela=0.0): m.tubo([pt(u) for u in us], [rad(u) for u in us], C['T1'], 'Piel', n=n_(9, 5), arriba=(0, 0, 1), jit=0)
    # flecos: plumas blandas en dos hileras a los lados y una por detrás, más largas al medio, peinadas hacia la punta y vencidas por su peso
    for fila, (ang, cuantos, lf, an_) in enumerate(((80, 19, .300, .0225), (-80, 19, .300, .0225), (118, 14, .255, .0205), (-118, 14, .255, .0205), (180, 12, .215, .0190))):
        nf = n_(cuantos, 8)
        for k in range(nf):
            u = .07 + .91*(k + (.5 if fila % 2 else .0) + az.uniform(-.22, .22))/nf; u = min(.985, max(.055, u)); p = pt(u); T = uni(pt(min(1, u + .03)) - pt(max(0, u - .03))); A = uni(np.array((0, .25, 1.0)) - T*np.dot((0, .25, 1.0), T)); S = np.cross(T, A)*q          # A: hacia adelante
            a = math.radians(ang + az.uniform(-13, 13)); dr = uni(S*math.sin(a) + A*math.cos(a)*(1 if abs(ang) > 90 else .45) + T*(.46 + .62*u)); lar = lf*(.34 + .66*math.sin(math.pi*min(1, .13 + .80*u))**.75)*az.uniform(.84, 1.12); gx = uni(T*1.25 + V(0, -.42, 0) - A*.25)
            tt = (0.0, .30, .58, .82, 1.0) if d > .8 else (0.0, .42, .78, 1.0); pr = [p + dr*lar*t + gx*lar*.50*t*t for t in tt]; an2 = an_*az.uniform(.85, 1.15); gr = [an2*float(np.interp(t, (0, .30, .58, .82, 1.0), (.50, .95, 1.0, .66, 0))) for t in tt]; ub = u; lado = uni(np.cross(T, dr))          # la cara ancha de cada pluma mira de frente
            def pf(P_, ub=ub): h, w = f.reparte(ub); return h, np.repeat(w, len(P_), 0)
            def t_(P_, p0=p, lar=lar): return np.clip(np.linalg.norm(np.asarray(P_, float) - p0, axis=1)/(lar*1.18), 0, 1)
            def cf(P_, N_, t_=t_, ub=ub): t = t_(P_); c = _m(mz(C['T0'], C['T1'], ub), C['F1'], t/.30); c = _m(c, C['F2'], (t - .28)/.34); return _m(c, C['F3'], (t - .66)/.30)
            with m.con(peso=pf, col=cf, par=i, canta=lambda P_, t_=t_: np.clip((t_(P_) - .06)/.66, 0, 1), vuela=lambda P_, t_=t_: .034*t_(P_)**1.5, largo=.10 + .06*u, suav=.55, grupo=f'f{l}{i}{fila}{k}', pliegue=100):
                m.tubo(pr, gr, C['F1'], 'Piel', n=4 if d > .8 else 3, aplana=.30, arriba=tuple(lado), jit=0, tapas=(False, False))
    # la perla de la punta: la nota que le toca a ese par
    e = uni(P[-1] - P[-3])
    with m.con(peso=lambda P_: ([nom[2]], np.ones((len(P_), 1))), par=i, canta=1.0, suav=.8, grupo=f'perla{l}{i}', vuela=0.0, largo=.16, col=lambda P_, N_: _m(C['F1'], C['F3'], np.asarray(N_)[:, 1]*.5 + .6)):
        m.loft([ovalo(P[-1] + e*z_, *marco(e, (0, 1, 0)), r_, r_, n=n_(9, 6), p=2) for z_, r_ in ((-.024, .010), (-.010, .019), (.010, .0245), (.032, .021), (.054, .011), (.070, .002))], C['F2'], 'Perla', jit=0)


def pata(m, k, l, q, d, n_):
    a, b, c, tr = PATAS[k]; s = np.array((q, 1, 1.0)); a, b, c = (np.array(x)*s for x in (a, b, c)); del_ = k == 'Delantera'; f1 = 1.0 if del_ else .94; nom = [tr, f'Aleta_{k}_{l}', f'Aleta_{k}_{l}_Codo', f'Aleta_{k}_{l}_Pie']
    e = uni(uni(c - b) + 1.4*uni(np.array(PIE[k][0])*s)); fin = c + e*.050 + V(0, 0 if del_ else .036, 0); ini = a + (a - b)*.42; c2 = c + V(0, 0 if del_ else .030, 0); Q = np.array([ini, a, (a*.55 + b*.45), b, (b*.45 + c2*.55), c2, fin]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]
    f = linea(nom, Q, ((la[0] + la[1])/2, (la[1] + la[3])/2, (la[3] + la[5])/2 + .02, la[5] + .05)); us = np.linspace(0, 1, n_(13, 7)); pt = lambda u: np.array([np.interp(u, la, Q[:, j]) for j in range(3)])
    rad = lambda u: f1*np.interp(u, [0, la[1], la[3], la[5], 1], [.135, .108, .074, .060, .058]); alto = lambda u: f1*np.interp(u, [0, la[1], la[3], la[5], 1], [.125, .102, .072, .056, .034])
    pin = lambda P, N: _m(pinta(P, N), C['P3'], (f.largo(P) - .50)*1.10); m.en(nom[1]); S = []
    for u in us:
        T = uni(pt(min(1, u + .02)) - pt(max(0, u - .02))); lado = uni(np.cross(T, (0, 1, 0))); S.append(ovalo(pt(u), lado, np.cross(lado, T), rad(u), alto(u), n=n_(10, 6), p=2.2))
    with m.con(peso=f, suav=.86, grupo='pata' + k + l, pliegue=62, col=pin, mezcla=.8, canta=.18, largo=.45 if del_ else .62): m.loft(S, C['P1'], 'Piel', jit=0)
    # manito: palma y dedos con la yema redonda (cuatro adelante, cinco atrás)
    e, ar = (uni(np.array(x)*s) for x in PIE[k]); lado = uni(np.cross(e, ar))*q; nd = 4 if del_ else 5; m.en(nom[3]); pp = lambda P: ([nom[3]], np.ones((len(P), 1)))
    with m.con(peso=pp, suav=.85, grupo='mano' + k + l, col=lambda P, N: _m(C['P3'], C['P2'], np.asarray(N)[:, 1]*.5 + .5), canta=.25, largo=.5):
        alza = 0.0 if del_ else .040          # el pie de atrás pisa más abajo
        m.loft([ovalo(c + e*z_ + ar*(alza - .004), lado, ar, r_*f1, h_*f1, n=n_(10, 6), p=2.3) for z_, r_, h_ in ((.010, .050, .040), (.045, .066, .030), (.080, .070, .024), (.104, .054, .016))], C['P2'], 'Piel', jit=0)
        for j in range(nd):
            an = math.radians((j - (nd - 1)/2)*(27 if del_ else 23)); dd = uni(e*math.cos(an) + lado*math.sin(an)); o = c + e*.070 + ar*alza + lado*math.sin(an)*.055*f1; lg = (.118 - .012*abs(j - (nd - 1)/2))*f1
            with m.con(col=lambda P, N, o=o, lg=lg: _m(C['P3'], C['P4'], np.linalg.norm(np.asarray(P, float) - o, axis=1)/lg - .25), grupo=f'dedo{k}{l}{j}'): m.tubo([o + dd*lg*t + ar*(.012*math.sin(math.pi*t) - .010*t) for t in (0, .35, .70, .88, 1.0)], [.019*f1, .0155*f1, .0150*f1, .0165*f1, .004*f1], C['P3'], 'Piel', n=n_(7, 4), jit=0)


def _casco(c, n, arr, r, a0, a1, b0, b1, na, nb, borde=0.0):
    """Pedazo de esfera: a = ángulo alrededor de n (ancho), b = altura desde el ecuador. Para los párpados."""
    n = uni(n); s, t = marco(n, arr); G = []
    for i in range(na + 1):
        fi = []; be = b0 + (b1 - b0)*i/na
        for k in range(nb + 1): al = a0 + (a1 - a0)*k/nb; fi.append(c + r*(n*math.cos(al)*math.cos(be) + s*math.sin(al)*math.cos(be) + t*math.sin(be)))
        G.append(fi)
    return np.array(G)


def ojos(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        c = OJO*(q, 1, 1); n = OJO_N*(q, 1, 1); s, t = marco(n, (0, 1, 0)); g = f'ojo{l}'; R = R_OJO; na = 2*n_(15, 7)
        # globo: negro violeta, con el iris encendido abajo
        m.en('Ojo_' + l); S = []
        for u in np.linspace(0, 1, n_(15, 6)): be = u*1.75; S.append(np.array([c + R*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(na)*TAU/na]))
        def co(P, N, c=c, n=n, t=t):
            v = (np.asarray(P, float) - c)/R; h = v @ t; e = np.sqrt(np.maximum(0, 1 - (v @ n)**2)); k = np.clip((e - .52)/.16, 0, 1)*np.clip((.92 - e)/.10, 0, 1)*np.clip((-h + .18)/.55, 0, 1); q_ = _m(C['O0'], C['O1'], np.clip(-h + .2, 0, 1)); q_ = _m(q_, C['O2'], k*1.15); return _m(q_, C['O3'], k**2*np.clip((-h - .30)/.35, 0, 1)*1.1)
        with m.con(suav=1.0, grupo=g, col=co, mezcla=0.0, canta=.0, largo=0.0): m.loft(S, C['O0'], 'Mojado', (False, False), jit=0, jit_p=0)
        # brillos
        for (x, y, rx_, ry_, giro_) in ((.30*-q, .36, .335, .285, .35*q), (-.40*-q, -.30, .125, .110, 0), (.02*-q, .015, .060, .060, 0)):
            ce = uni(n + s*x + t*y); s2, t2 = marco(ce, (0, 1, 0)); K = [np.array([c + (R*1.006 + .0045*(1 - f))*uni(ce + (s2*math.cos(a)*rx_*math.cos(giro_) - t2*math.sin(a)*ry_*0 + t2*(math.sin(a)*ry_ + math.cos(a)*rx_*math.sin(giro_)*.4))*f) for a in np.arange(n_(12, 8))*TAU/n_(12, 8)]) for f in (1.0, .55, .02)]
            with m.con(suav=0.0): m.loft(K, (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        # reborde del ojo y párpados. Abiertos, el de arriba queda guardado bajo la ceja; se cierran girando sobre el eje de lado
        m.en('Cabeza'); pie = lambda P, N: _m(pinta(P, N), C['P3'], np.full(len(P), .50))
        A = [c + R*(n*math.cos(1.42) + (s*math.cos(a) + t*math.sin(a))*math.sin(1.42))*1.03 for a in np.arange(na)*TAU/na]; ra = [.016 + .013*max(0, math.sin(a))**1.5 for a in np.arange(na)*TAU/na]; sec = []
        for k in range(na): r_ = uni(A[k] - c - n*np.dot(A[k] - c, n)); sec.append([A[k] + ra[k]*(r_*math.cos(b) + n*math.sin(b)) for b in np.arange(n_(8, 5))*TAU/n_(8, 5)])
        with m.con(suav=.95, grupo='reb' + l, col=pie, canta=.12): sec.append(sec[0]); m.manto(np.array(sec), C['P2'], fuera=lambda p, A=np.array(A): A[np.argmin(np.linalg.norm(A - p, axis=1))], cerrado=True, jit=0)
        pin = lambda P, N: _m(pinta(P, N), C['P2'], np.full(len(P), .55))
        for nom, b0, b1, r_ in ((f'Parpado_{l}', .0, 1.62, 1.045), (f'ParpadoBajo_{l}', -2.15, .0, 1.030)):          # cerrados tapan medio ojo cada uno; se guardan girados (ver PARPADO en lumisan_clips)
            m.en(nom); G = _casco(c, n, (0, 1, 0), R*r_, -1.52, 1.52, b0, b1, n_(11, 4), 2*n_(12, 4)); arriba = nom.startswith('Parpado_')
            with m.con(suav=1.0, grupo=nom, col=pin, canta=.12):
                m.manto(G, C['P1'], fuera=lambda p, c=c: c, jit=0); bo = G[0] if arriba else G[-1]; de = c + (bo - c)*.955          # el canto, con una línea de pestaña
            with m.con(suav=.5, grupo=nom + 'b'): m.manto([bo, de], C['PES'], fuera=lambda p, ar=arriba, t=t: p + t*(1 if ar else -1), jit=0)
            nb = 2*n_(9, 5); an_ = np.linspace(-1.40, 1.40, nb + 1); s1, t1 = marco(n, (0, 1, 0)); sg = 1 if arriba else -1; an2 = lambda al: .012 + (.105 if arriba else .080)*max(0, math.cos(al*1.09))**.55
            fila = lambda f: [c + R*(r_ + .012)*(n*math.cos(al)*math.cos(f*an2(al)*sg) + s1*math.sin(al)*math.cos(f*an2(al)*sg) + t1*math.sin(f*an2(al)*sg)) for al in an_]
            with m.con(suav=.8, grupo=nom + 'p'): m.manto([fila(0.0), fila(.5), fila(1.0)], C['PES'], fuera=lambda p, c=c: c, jit=0)          # pestaña: una línea gruesa que se afina en las puntas


NOTAS_COLA = [(74, .5), (78, .5), (76, .5), (71, .5), (74, .5), (81, .5), (78, .5)]          # la primera frase del Canto de Vida
def adornos(m, d, n_):
    az = np.random.RandomState(5)
    # la gota de la frente y la línea de luces del costado: se encienden con el color del canto
    r = m.pegar(['Cabeza'], [(0, 1.60, 1.42)], [(0, -.66, -.75)])[0]
    if r:
        p, n = r; m.en('Cabeza'); f = uni(np.cross((1, 0, 0), n)); f = f if f[1] < 0 else -f; K = []
        for u in np.linspace(0, 1, n_(8, 5)): a = .034*math.sin(math.pi*u**1.55)**.9 + .0012; K.append(ovalo(p + f*(-.072 + .115*u) - n*.0035, X, n, a, a*.36, a*.30, n=n_(10, 6), p=2))
        with m.con(suav=.95, grupo='gota', canta=1.0, largo=.08, col=lambda P, N: _m(C['F2'], C['P0'], np.asarray(N)[:, 1])): m.loft(K, C['P0'], 'Perla', jit=0)
    zs = [.27, .15, .03, -.09, -.21, -.33, -.45, -.57]
    for q in (1, -1):
        R_ = m.pegar(['Tronco_2'], [(q*1.2, y_esp(z) + .055, z) for z in zs], [(-q, 0, 0)]*len(zs)); m.en('Tronco_2')
        for (z, e) in zip(zs, R_):
            if not e: continue
            p, n = e; tam = .024 - .010*(.27 - z)/.84
            with m.con(suav=.9, grupo=f'luz{q}{z}', peso=PESO, canta=1.0, largo=largo, col=lambda P, N: np.repeat(C['P0'][None], len(P), 0)): m.loft([np.array([p + n*(h*tam - .003) + (V(0, 0, 1)*math.cos(a)*1.5 + np.cross(n, (0, 0, 1))*math.sin(a))*tam*w for a in np.arange(n_(9, 6))*TAU/n_(9, 6)]) for w, h in ((1.12, 0), (.86, .36), (.42, .56), (.02, .62))], C['P0'], 'Perla', (False, False), jit=0)
    # pecas de oro en la cabeza y el lomo
    pun = []
    for _ in range(n_(46, 16)): pun.append((az.uniform(-.40, .40), 2.0, az.uniform(.40, 1.05))) if az.uniform() < .55 else pun.append((az.uniform(-.24, .24), 2.0, az.uniform(-.45, .36)))
    for o, e in zip(pun, m.pegar(['Cabeza', 'Tronco_2'], pun, [(0, -1, 0)]*len(pun))):
        if not e or e[1][1] < .35 or (abs(o[0]) < .07 and (o[2] < .24 or .80 < o[2] < 1.02)): continue
        p, n = e; en = o[2] > .52; oro = az.uniform() < .28; tam = az.uniform(.0055, .0125)*(.75 if oro else 1.0); s, t = marco(n, (0, 0, 1)); m.en('Cabeza' if en else 'Tronco_2')
        with m.con(peso=None if en else PESO, suav=0, canta=0): m.loft([np.array([p + n*h + (s*math.cos(a) + t*math.sin(a)*1.25)*tam*w for a in np.arange(5)*TAU/5 + o[0]*9]) for w, h in ((1, -.001), (.7, .0035), (.02, .0045))], C['PE'] if oro else mz(C['P3'], C['P4'], az.uniform(.1, .6)), 'Peca' if oro else 'Piel', (False, False), jit=0, jit_p=0)
    pentagrama(m, d, n_); colgante(m, d, n_)


def pentagrama(m, d, n_):
    """En la cola: cinco líneas finas y las primeras notas de su canto."""
    zs = np.linspace(-.50, -1.30, n_(22, 9)); hy = lambda z, k: (k - 2)*.0300*np.interp(z, [-1.30, -.50], [.62, 1.0]) + .012
    for q in (1, -1):
        ori = [(q*1.0, y_esp(z) + hy(z, k), z) for k in range(5) for z in zs]; R_ = m.pegar(['Tronco_2'], ori, [(-q, 0, 0)]*len(ori)); m.en('Tronco_2'); b = len(zs)
        base = dict(peso=PESO, largo=largo, suav=0)
        for k in range(5):
            P = [r for r in R_[k*b:(k + 1)*b] if r]; P = [(p + n*.0015, n) for p, n in P]
            with m.con(**base, canta=.75, col=lambda P_, N_: np.repeat(C['P3'][None], len(P_), 0)): m.trazo(P, .0032, .0022, C['P3'], 'Perla', perfil=lambda u: .35 + .65*math.sin(math.pi*min(1, max(0, .10 + .80*u)))**.4)
        for j, (mi, _) in enumerate(NOTAS_COLA[:n_(7, 5)]):
            z = -.575 - .100*j; esc = np.interp(z, [-1.30, -.50], [.70, 1.0]); lu = {71: 1.0, 74: 2.0, 76: 2.5, 78: 3.0, 81: 4.0}[mi]; y0 = y_esp(z) + (lu - 2)*.0300*np.interp(z, [-1.30, -.50], [.62, 1.0]) + .012
            r = m.pegar(['Tronco_2'], [(q*1.0, y0, z), (q*1.0, y0 + .062*esc, z - .017*esc*q*0 - .016*esc)], [(-q, 0, 0)]*2)
            if not r[0]: continue
            p, n = r[0]; s = V(0, 0, -1); t = uni(np.cross(n, s)); t = t if t[1] > 0 else -t
            with m.con(**base, canta=1.0, col=lambda P_, N_: np.repeat(C['P4'][None], len(P_), 0)):
                m.loft([np.array([p + n*(h + .002) + ((s*math.cos(a)*.0205 + t*(math.sin(a)*.0150 + math.cos(a)*.0065)))*w*esc for a in np.arange(n_(9, 6))*TAU/n_(9, 6)]) for w, h in ((1, 0), (.72, .0026), (.02, .0032))], C['P4'], 'Perla', (False, False), jit=0)
                top = p + t*.066*esc + s*.0175*esc; m.trazo([(p + s*.0175*esc + n*.002, n), (p + s*.0175*esc + t*.033*esc + n*.002, n), (top + n*.002, n)], .0028*esc, .003, C['P4'], 'Perla', perfil=lambda u: 1.0)
                if j % 3 != 1: m.trazo([(top + n*.002, n), (top - t*.012*esc + s*.013*esc + n*.002, n), (top - t*.030*esc + s*.016*esc + n*.002, n)], .0042*esc, .003, C['P4'], 'Perla', perfil=lambda u: 1.15 - .8*u)


def colgante(m, d, n_):
    """Cordón de cuero y un diapasón de oro con su gota de jade: el que da la nota."""
    m.en('Tronco_1'); pts = []; k = n_(22, 12)
    for i in range(k + 1): a = TAU*i/k; z = .395 + .045*(-math.sin(a)*.5 + .5); w, t, b = cue(z); pts.append((w*1.045*math.cos(a), y_esp(z) + (t if math.sin(a) > 0 else b)*1.05*math.sin(a), z))
    with m.con(suav=.8, grupo='cordon', canta=0): m.tubo(pts, [.0155]*(k + 1), C['K0'], 'Cuero', n=5, tapas=(False, False), arriba=(0, 0, 1), jit=.05)
    m.en('Colgante'); o = V(0, .752, .435)
    with m.con(suav=.4, grupo='oro', pliegue=40, canta=0):
        m.tubo([o + V(math.sin(a)*.018, -.016 + math.cos(a)*.018, .012) for a in np.linspace(0, TAU, n_(9, 6))], [.0055]*n_(9, 6), C['M0'], 'Oro', n=4, tapas=(False, False), jit=0)
        m.tubo([o + V(0, -.034, .012), o + V(0, -.056, .012)], [.0075, .0095], C['M1'], 'Oro', n=6, jit=0)
        U = [(-.028, -.134), (-.032, -.098), (-.025, -.072), (0, -.058), (.025, -.072), (.032, -.098), (.028, -.134)]; m.tubo([o + V(x, y, .012) for x, y in U], [.0085, .0085, .0095, .0105, .0095, .0085, .0085], C['M0'], 'Oro', n=6, arriba=(0, 0, 1), jit=0)
        for x in (-.030, .030): m.gema(o + V(x*.94, -.139, .012), (0, 1, 0), .0125, .011, C['M0'], 'Oro', n=6, jit=0)
    with m.con(suav=.5, grupo='jade', canta=1.0, col=lambda P, N: _m(rgb('#2fae78'), rgb('#b9ffdc'), np.asarray(N)[:, 1]*.5 + .5)): m.loft([ovalo(o + V(0, y, .012), X, Z, r, r*.8, n=n_(8, 6), p=2) for y, r in ((-.082, .002), (-.093, .009), (-.107, .0155), (-.119, .014), (-.130, .002))], rgb('#58e0a0'), 'Perla', jit=0)


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); m.clip('quieto', 1.0, lambda t: {**parpados('R'), **parpados('L')}); print(m.escribir_suave(sys.argv[1] if len(sys.argv) > 1 else '/tmp/lumisan/reposo.glb'), round(time.time() - t, 1), 's')
