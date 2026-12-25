"""Maine Coon hembra, corazón de leona: boceto en 3D de la guerrera que uno juega. Hermana de maine_coon.py: usa sus herramientas, no su cuerpo.

A él le contaron que venía de los leones y ensaya el rugido. Ella no dice nada: caza. Camina bajo, escucha con una oreja hacia atrás, lleva el mandoble callado
detrás de la pierna, y no tiene ni una cicatriz, porque a ella no la tocan. De capa lleva su primera presa: la cortina del salón, que se trepó de gatita y se vino
abajo con todo y argollas. En el pomo le cuelga la única que se le escapó: la pluma de un juguete. Y si ve una caja, se mete, quepa o no quepa.

Es la misma de hoy: durazno a rayas canela, crema, pinceles en las orejas, ojos amarillos, armadura malva con oro, capa rosada y mandoble celeste.

  python3 herramientas/maine_coon_hembra.py salida.glb [--pose=quieta|acecho|salto|caja|sola] [--luz=90] [--sin=cortina,arma]

Las medidas y los colores se cambian en `E`, una copia propia de maine_coon.py: así las funciones que sirven igual (manos, bigotes, pelusa) salen con lo de ella
y al macho no se le toca nada. Mira hacia +Z; D es +X (su izquierda, la de la cortina) e I es -X (su derecha, la del mandoble).
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
def _copia(archivo, nombre):
    sp = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); sys.modules[nombre] = q; sp.loader.exec_module(q); return q
E = _copia('maine_coon', 'maine_coon_de_ella')
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, aro, disco, tela, costura, estrella, cuerda
from gallo_espartano import polar, tabla, anillos, alrededor, gau, pluma
from lobo_feroz import mechas, MECHA
from raton_ladron_huesos import pie, mano as man

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
E.NOMBRE = NOMBRE = 'Maine_Coon_H'
def _tonos(letra, *h):
    for i, c in enumerate(h): setattr(E, f'{letra}{i}', rgb(c)); globals()[f'{letra}{i}'] = rgb(c)
_tonos('O', '#ffe6c6', '#ffcc99', '#f6a974', '#de8658', '#ad5a3d', '#74362a', '#3a1a16')                                # pelaje: durazno a canela
_tonos('C', '#fffaf0', '#fff0dc', '#f6ddbc', '#dcb48c')                                                                 # crema
_tonos('A', '#ecd6ec', '#b48bbb', '#84598b', '#593b64', '#342140')                                                      # acero malva
_tonos('G', '#fff3ae', '#ffd25c', '#dd9b30', '#8c581b')                                                                 # oro
_tonos('B', '#f7fdff', '#c6ecff', '#8ccff5', '#4f97d2', '#2c5e96')                                                      # la hoja, la misma
_tonos('L', '#b98a7c', '#7d4d49', '#4f2d31', '#2b171c')                                                                 # cuero ciruela
_tonos('T', '#ff9cc0', '#ea6a9c', '#c8457d', '#932c60', '#5b1a40')                                                      # la cortina
_tonos('K', '#ffc4b8', '#f0918f', '#ba5d66')                                                                            # rosado de la piel
_tonos('U', '#5a4340', '#2f1c1c', '#140b0c')                                                                            # tizón: pinceles y borde de los ojos
_tonos('W', '#e9c48e', '#cf9f63', '#a97a44', '#74502b')                                                                 # cartón
BOCA, LENGUA, ENCIA = E.BOCA, E.LENGUA, E.ENCIA
LUCES = E.LUCES; guedeja = E.guedeja; GUEDEJA = E.GUEDEJA

# ------------------------------------------------------------------------------ medidas de ella: hombros angostos, caderas a la par, cuello largo
E.HOMBRO, E.CODO, E.MUNECA = V(.298, 1.322, -.005), V(.490, 1.075, -.055), V(.618, .832, .070)
E.INGLE, E.RODILLA, E.TOBILLO, E.PLANTA = V(.150, .785, -.010), V(.190, .475, .055), V(.198, .165, -.035), V(.200, .045, .110)
E.TRONCO = [(.900, -.005, .220, .180, .184), (.980, .000, .236, .196, .194), (1.080, .008, .258, .216, .204), (1.180, .012, .280, .230, .213), (1.280, .010, .286, .222, .215), (1.360, .006, .256, .190, .199), (1.430, .010, .188, .148, .158), (1.480, .014, .134, .118, .128)]
E.CADERA = [(.680, -.010, .100, .110, .110), (.720, -.010, .208, .176, .184), (.790, -.010, .272, .212, .224), (.870, -.008, .264, .206, .212), (.960, -.005, .232, .188, .192)]
HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO, PLANTA = E.HOMBRO, E.CODO, E.MUNECA, E.INGLE, E.RODILLA, E.TOBILLO, E.PLANTA
P_T, P_C = tabla(E.TRONCO), tabla(E.CADERA); E.P_T, E.P_C = P_T, P_C
ESC_T = E.ESC_T; oro, dorado = E.oro, E.dorado; espejado = E.espejado; GESTO = E.GESTO
def acero(base=.35, canto=.011): return lambda u, v, p, n, d: A0 if d < canto else mz(A2, A1, min(1, max(0, base + .45*n[1] + .15*n[2])))
def liso(a, b, k=.5): return lambda u, q, c, n: mz(a, b, min(1, max(0, k + .5*n[1])))


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.775, .095); E.HC = HC
_h0 = lambda x, y, z: HC + V(x, y, z)
def forma(q):
    """De la cabeza de él a la de ella: hocico más corto y angosto, mejillas que se cierran hacia el mentón (cara de corazón) y menos ancho en general."""
    x, y, z = q; t = suave((z - .13)/.24); s = suave((-y - .01)/.20); x *= .955*(1 - .20*t)*(1 - .10*s*(1 - t)); y = y*(1 - .10*t) if y < 0 else y*.985
    if y < -.17: y = -.17 + (y + .17)*.80
    if z > .20: z = .20 + (z - .20)*.80
    return V(x, y, z)
def h_(x, y, z): return HC + forma((x, y, z))
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + V(0, -.010, .020) + d*1.2], [-d])[0]
E.TC = V(0, -.010, .020)
E.SONRISA = {1: .040, -1: .040}
def _deforma(m, piezas):
    for n in piezas:
        for f in m.piezas[n]['caras']: f[0] = np.array([h_(*(p - HC)) for p in f[0]]); a = m._normal(f[0]); l = np.linalg.norm(a); f[1] = a/l if l > 1e-10 else f[1]

def color_cabeza(u, k, c, n):
    q = c - HC
    if GESTO.get('boca') == 'abierta' and n[1] < -.30 and q[2] > .02 and abs(q[0]) < .165: return BOCA
    if q[1] < -.13 or (q[2] > .16 and q[1] < -.02): return C1
    return mz(O2, O1, min(1, max(0, .15 + q[2]*2.2)))
E.color_cabeza = color_cabeza

def mandibula(m):
    """La boca de ella: cerrada, con una sonrisa chica y pareja. Los colmillos solo se ven cuando la abre."""
    if GESTO.get('boca') == 'abierta': return _MAND(m)
    m.en('Cabeza'); labio = E.labio
    m.loft([ovalo(_h0(0, y, z), X, Y, a, .024, n=10, fase=.5) for z, y, a in ((.060, -.130, .130), (.180, -.150, .130), (.290, -.156, .105), (.370, -.150, .060))], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')
    for sg in (1, -1):
        L = [(.000, -.148), (.022, -.162), (.052, -.171), (.086, -.168), (.118, -.152), (.146, -.124), (.166, -.090)] if GESTO.get('boca') != 'feliz' else [(.000, -.146), (.020, -.162), (.050, -.172), (.086, -.166), (.120, -.142), (.150, -.106), (.172, -.064)]
        P = m.pegar(['Cabeza'], [_h0(sg*x, y, .70) for x, y in linea(L, n=3)], [V(0, 0, -1)]*(3*(len(L) - 1) + 1)); m.trazo(P, .0150, .0080, U1, 'Piel', lambda u: 1.0 - .70*max(0, u - .35)/.65)
    m.tubo([_h0(0, -.082, .412), _h0(0, -.118, .412), _h0(0, -.150, .402)], [.0060, .0070, .0080], U1, 'Piel', n=5)
    m.pieza('Mandibula', _h0(0, -.120, .060), 'Cabeza')
    m.loft([ovalo(_h0(0, y, z), X, Y, a, b, c, n=12, p=2.4, fase=.5) for z, y, a, b, c in ((.020, -.190, .140, .030, .050), (.110, -.202, .148, .030, .056), (.200, -.212, .126, .034, .054), (.280, -.216, .096, .040, .050), (.340, -.214, .068, .040, .042), (.372, -.210, .036, .026, .026))], lambda u, k, c, n: mz(C1, C0, .4), jit=.04)
    az = random.Random(12)
    for j, (z, L, W_) in enumerate(((.330, .075, .034), (.270, .105, .054), (.200, .130, .076), (.130, .130, .092))):
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): m.mechon(_h0(x*W_*.86, -.240, z), (x*.30, -1, -.30), L*(1 - .22*abs(x))*az.uniform(.92, 1.08), .030, .018, C1, C0, arriba=(x*.4, .1, 1), dobla=(-x*.1, 0, -.35), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))
_MAND = E.mandibula; E.mandibula = mandibula

def cabeza(m):
    """Cráneo, hocico, boca y nariz salen de las piezas de él, y `forma` los vuelve de ella. La peca de la nariz es de gata naranja de verdad."""
    guarda = E.h_; E.h_ = _h0; E.cabeza(m); E.h_ = guarda; _deforma(m, ('Cabeza', 'Mandibula', 'Nariz')); m.piezas['Cuello']['caras'] = []; m.en('Cuello')
    m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.004, .200, .155, .180), (1.430, .008, .172, .145, .166), (1.520, .030, .158, .145, .158), (1.610, .050, .160, .145, .158))], lambda u, k, c, n: C1 if n[2] > .2 else O3, jit=.05)
    m.en('Nariz'); m.gema(h_(.026, -.036, .432), uni(V(.35, .75, .7)), .0125, .0060, mz(U1, O5, .35), 'Piel', n=7)       # la peca
E.h_ = h_

EJE_OJO = E.EJE_OJO
def ojo(m, sg):
    """Ojos más grandes que los de él, con la punta de afuera bien arriba, delineado natural y tres pestañas en el párpado."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*31, 7); n = uni(V(sg*.38, .09, 1)); R = .160; c = p + n*.010 - n*(R - .030); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); an = GESTO.get('pupila', 13.0)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=20, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    def almendra(k): return lambda x, y: (x, max(-25*k*math.sqrt(max(0, 1 - (x/(38*k))**2))**.8 + x*sg*.24, min(y + x*sg*.15, 30*k*math.sqrt(max(0, 1 - (x/(38*k))**2))**.72 + x*sg*.27)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(42, R + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(36, R + .009, V(1, 1, 1), 'Iris', corte=almendra(1.0)); tapa(31, R + .0115, V(1, 1, 1), 'IrisMedio', (0, -3.0), ey=.88, corte=almendra(.96)); tapa(23, R + .0135, V(1, 1, 1), 'IrisLuz', (0, -7.0), ex=1.15, ey=.72, corte=almendra(.90))
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-an*(1 - (abs(y)/27)**2.0), min(an*(1 - (abs(y)/27)**2.0), x)) - sg*2.5, y + .5); tapa(26, R + .0165, U2, 'Pelo', ex=max(.7, an/22), anillos=(1, .75, .5, .25), corte=raya)
    tapa(7.6, R + .0215, C0, 'Brillo', (-sg*2.5 + 10.0, 11.5), n_=9, anillos=(1, .5)); tapa(3.4, R + .0215, C0, 'Brillo', (-sg*2.5 - 8.5, -9.0), n_=7, anillos=(1, .5)); tapa(1.9, R + .0215, C0, 'Brillo', (-sg*2.5 - 5.5, 13.5), n_=6, anillos=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018; filas = []
    def borde(x, e, k0, k1): xx = math.radians(x); y = math.radians(e - (.0047*x*x if e < 45 else .002*x*x) + x*sg*(.06 if e < 38 else .06 if e < 45 else .04)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); return c + d*rr*k0*k1, d
    for e, k0 in ((34, 1.016), (38, 1.018), (45, 1.002), (56, .996), (69, .980), (84, .950), (101, .905), (115, .80), (130, .54)): filas.append([borde(x, e, k0, k1) for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70))])
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .17 else (mz(O2, K1, .30) if uu < .27 else O1 if uu < .60 else O2), jit=.04)
    for x, L, w, a in ((35, .062, .0100, .35), (44, .078, .0115, .55), (52, .070, .0105, .80)): q, d = borde(sg*x, 35, 1.02, 1 if x < 50 else .93); m.mechon(q - d*.006, uni(d*.55 + s*sg*(.35 + a*.6) + u*(.75 - a*.25)), L, w, .0075, U1, U2, arriba=d, dobla=u*.35, quilla=.7, perfil=((0, .9), (.4, .8), (.75, .45), (1, 0)), jit=0, jit_p=0)
    m.en('Cabeza'); q = []                                                                                             # la ojera crema y el delineado que se le va hacia la sien
    for x in np.linspace(-33, 33, 9): y = -33*math.sqrt(max(0, 1 - (x/47)**2)) + x*sg*.24; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .017, .011, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))
    m.trazo([en_cara(m, sg*a, e) for a, e in linea([(49, 14), (56, 18), (64, 23), (71, 29)], n=3)], .0150, .012, U1, 'Pelo', lambda w: 1.0 - .92*w)

def feliz(m, sg):
    """Los ojos cerrados de gusto: dos arcos con sus pestañas."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    di = lambda x, y: s*math.sin(math.radians(x)) + (n*math.cos(math.radians(y)) + u*math.sin(math.radians(y)))*math.cos(math.radians(x))
    tapa = [[(c + di(x, y)*(R + .012), di(x, y)) for x in np.linspace(-41, 41, 11)] for y in np.linspace(36, -35, 8)]; tela(m, tapa, .004, lambda uu, v, cc, nn: mz(O1, C1, min(1, max(0, uu*1.4 - .2))), jit=.04)
    q = [c + di(x, y + x*sg*.16)*(R + .021) for x, y in ((-36, 2), (-27, -9), (-15, -16), (0, -19), (15, -16), (27, -9), (36, 2))]; m.tubo(q, [.006, .011, .0145, .0155, .0145, .012, .008], U2, 'Pelo', n=6, jit=0)
    for x, y, a in ((22, -13, .2), (31, -5, .5), (37, 3, .8)): d = di(sg*x, y + x*.16); m.mechon(c + d*(R + .020), uni(s*sg*(.6 + a*.5) - u*(.75 - a*.6) + d*.25), .060, .0100, .0075, U1, U2, arriba=d, dobla=u*.3, quilla=.7, jit=0, jit_p=0)

def ceja(m, sg):
    """Finas y arqueadas, de pelo canela: apenas marcadas, pero dicen todo."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*31, 46); m.pieza('Ceja' + l, p, 'Cabeza'); P = [en_cara(m, sg*a, e) for a, e in ((14, 45), (23, 52), (34, 56), (46, 55), (57, 50))]
    for i, ((q0, n0), (q1, n1), w) in enumerate(zip(P[:-1], P[1:], (.0165, .0185, .0165, .0125))): d = uni(q1 - q0); m.mechon(q0 + n0*.030 - d*.015, d + n0*.10, np.linalg.norm(q1 - q0)*1.7, w*1.15, .019, O5, O5, arriba=n0, dobla=-n0*.05, quilla=.3, perfil=((0, .75), (.35, 1), (.75, .66), (1, 0)))

def rayas(m):
    """La M de la frente, más fina, y las dos rayas de cada mejilla."""
    m.en('Cabeza')
    def ra(L, w, col=O4, alto=.008, pf=lambda u: .30 + .80*math.sin(math.pi*min(1, .12 + .80*u))): m.trazo([en_cara(m, a, e) for a, e in linea(L, n=4)], w, alto, col, 'Pelo', pf)
    ra([(0, 34), (0, 46), (0, 60)], .013)
    for sg in (1, -1):
        ra([(sg*7, 27), (sg*8, 40), (sg*11, 55), (sg*14, 68)], .0155); ra([(sg*8, 30), (sg*13, 40), (sg*19, 48), (sg*22, 56)], .0125)
        ra([(sg*58, 2), (sg*68, -4), (sg*80, -10), (sg*92, -15)], .019, O3); ra([(sg*52, -17), (sg*63, -23), (sg*75, -29), (sg*88, -36)], .017, O3)
        for a, e in ((46, -13), (51, -9), (56, -13), (51, -17)):                                                        # rubor: pelitos rosados en la mejilla
            q = en_cara(m, sg*a, e)
            if q: m.mechon(q[0] - q[1]*.004, uni(V(sg*.8, -.10, -.55) + q[1]*.10), .050, .022, .009, mz(K1, C1, .35), mz(K0, C1, .4), arriba=q[1], dobla=-q[1]*.2, quilla=.4, perfil=MECHA)

def oreja(m, sg):
    """Más altas y más finas que las de él, enteras, con pinceles largos que se curvan hacia afuera. La derecha escucha siempre lo que pasa atrás."""
    l = 'D' if sg > 0 else 'I'; b = h_(sg*.198, .168, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*.34, 1, -.05)); N = V(sg*.36, .02, 1); N = uni(N - U*np.dot(N, U)); W_ = np.cross(U, N)*sg; H_ = .455
    fo = ((-.14, .092), (0, .126), (.14, .138), (.32, .127), (.52, .098), (.72, .061), (.88, .031), (1.0, .006)); an = lambda t: float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); K = 9
    def pt(t, x, k): w = an(t); return b + U*H_*t + W_*(w*x) + N*((.040*(x*x) - .022)*min(1, w/.07) + k) - N*.045*t*t + W_*.036*t*t
    ts = (-.14, -.03, .10, .24, .38, .52, .66, .80, .92, 1.0); xs = np.linspace(-1, 1, K)
    atras = [np.array([pt(t, x, .0) for x in xs] + [pt(t, x, -(.068*(1 - x*x)*(1 - t)**.8 + .006*(1 - t))) for x in xs[::-1][1:-1]]) for t in ts]; m.loft(atras, lambda u, k, c, n: mz(O2, O4, max(0, u - .40)*1.3) if np.dot(n, N) < .25 else O2, jit=.05)
    m.loft([np.array([pt(t, x, -.002 - .010*(j > 8)) for j, x in enumerate(np.r_[xs, xs[::-1][1:-1]])]) for t in (.82, .94, 1.0)], U1, jit=.04)
    malla = [[(pt(t, x*.80, .008), N) for x in xs] for t in (-.02, .12, .26, .40, .54, .68, .82)]; tela(m, malla, .004, lambda u, v, c, n: mz(K1, K0, .35 + .5*u + .35*abs(v - .5)), 'Piel', jit=.04)
    for x, d, L, w, t0 in ((-.80, .10, .225, .023, .02), (-.62, .22, .265, .025, .00), (-.40, .30, .240, .023, -.02), (-.16, .26, .180, .020, -.03), (.44, -.22, .200, .021, .00), (.66, -.14, .225, .023, .02), (.84, -.02, .200, .021, .06)): guedeja(m, pt(t0, x*.92, .006), U*.8 + W_*d*.5 + N*.42, U*1.0 + W_*d*1.5 - N*.02, N, L, w, .013, C1, C0, ese=.2)
    for x, d, L in ((-.9, -.7, .15), (.9, .7, .15), (0, 0, .15)): m.mechon(pt(-.08, x*.8, -.04), uni(U*.4 + W_*d - N*.7), L, .042, .024, O3, O2, arriba=-N, dobla=-Y*.3, quilla=.4)
    T_ = pt(.93, 0, -.006)
    for a, dd, L, w in ((0, 0, .270, .022), (.40, -.02, .215, .018), (-.40, -.02, .200, .018), (.15, -.05, .245, .019), (-.1, .04, .180, .016)): guedeja(m, T_ - U*.030 + N*dd*.4, U*1.0 + W_*a*.35 - N*.12, U*.42 + W_*(a*.5 + .62) - N*.50, N, L, w, .016, U1, U2, ese=.30)
    BORDE_OREJA[l] = (pt(.40, 1.0, -.004), W_, U, N); return b
BORDE_OREJA = {}


# ------------------------------------------------------------------------------ el pelo largo: flequillo, gola corta, babero y la trenza
def flequillo(m):
    """Un mechón ancho que nace en la coronilla y se peina hacia su izquierda, y el resto liso hacia atrás, camino a la trenza."""
    m.pieza('Copete', h_(0, .240, .060), 'Cabeza'); az = random.Random(8)
    for i, (x, z, L, dx, dz, w) in enumerate(((-.105, .120, .300, .72, .50, .046), (-.075, .150, .330, .82, .56, .050), (-.040, .165, .350, .95, .50, .052), (-.004, .170, .350, 1.05, .40, .052), (.034, .160, .330, 1.10, .26, .050), (.070, .140, .300, 1.15, .06, .046), (-.060, .110, .360, .92, .26, .050), (-.015, .118, .370, 1.05, .16, .052), (.030, .115, .340, 1.10, -.04, .050))):
        guedeja(m, h_(x, .262 - 1.0*x*x - .20*max(0, z - .06), z), (.16 + dx*.30, .90, .50), (dx, -.42 - .12*(i % 3), dz), uni(V(.2, 1, .7)), L*az.uniform(.94, 1.06), w, w*.52, O3 if i % 3 == 0 else O2, O1 if i % 3 == 0 else O0, ese=.22)
    for j, (z, n, L, w) in enumerate(((.075, 5, .260, .046), (.005, 6, .290, .050), (-.075, 6, .300, .052), (-.155, 6, .300, .054))):
        for i in range(n):
            k = (i - (n - 1)/2)/((n - 1)/2); x = k*.150 + az.uniform(-.008, .008); osc = (i + j) % 3 == 0
            guedeja(m, h_(x, .262 - 1.05*x*x - (.45*max(0, abs(z) - .06) if z > -.12 else .030 + .80*(-.12 - z)), z), (k*.34, .72 - .12*j, -.55 - .15*j), (-k*.10, -.05 - .16*j, -1), uni(V(x*2.0, 1, .1)), L*az.uniform(.92, 1.08), w, w*.50, O4 if osc else O3, O2 if osc else (O1, O0, O1)[(i + j) % 3], ese=.12)

def mata(m, az, p, d0, d1, n, L, w, a, b, tres=True, ese=.22):
    s = uni(cruz(d0, n)) if np.linalg.norm(cruz(d0, n)) > .05 else uni(cruz(n, Y))
    for e, f, ww in (((0, 1.0, 1.0), (.72, .80, .72), (-.70, .76, .70)) if tres else ((0, 1.0, 1.0),)): guedeja(m, p + s*w*e*.8 - n*(.014 if e else 0), d0 + s*e*.26, d1 + s*e*.18 + V(*(az.uniform(-.08, .08) for _ in 'xyz')), n, L*f*az.uniform(.93, 1.08), w*ww, w*.48*ww, mz(a, b, .0 if e == 0 else .12), mz(b, a, .0 if e == 0 else .28), ese=ese)

RAIZ_T = V(0, 1.585, -.235)                                    # donde nace la trenza (medidas del reposo, en la cabeza)
def gola(m, E_, viento=V(0, 0, 0), sin_ropa=False):
    """Corta a los lados, con un babero crema largo que termina en punta; atrás todo el pelo corre hacia la trenza."""
    m.pieza('Melena', (0, 0, 0)); az = random.Random(23); vi = np.asarray(viento, float); boca = GESTO.get('boca') == 'abierta'
    def tinte(g, i, j):
        a = abs(((g + 180) % 360) - 180)
        if a < 40: return (C2, C0) if i % 3 else (C1, C0)
        if a < 66: return ((C3, C1), (O1, C1), (C2, C0))[i % 3]
        return ((O3, O1), (O2, O0), (O3, O0), (O4, O2))[(i + j) % 4]
    #        pieza    y      z     lado  adel  atrás  n   largo (adelante, lado, atrás)  ancho  abre
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate((('Pecho', 1.365, .004, .225, .172, .190, 17, .330, .170, .110, .052, .20), ('Pecho', 1.420, .008, .195, .155, .170, 17, .345, .190, .130, .053, .36), ('Cuello', 1.490, .020, .172, .148, .160, 16, .320, .205, .150, .052, .55), ('Cuello', 1.560, .035, .166, .146, .156, 15, .270, .215, .160, .049, .72))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); q = E_.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E_.giro(pz, d); fr = max(0, c); L = Ll + (La - Ll)*fr**2.6 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*fr**2)
            if boca and abs(((g + 180) % 360) - 180) < (58 if pz == 'Cuello' else 0): continue
            u, v = tinte(g, i, j); hacia = E_.giro(pz, V(-d[0]*.55*fr, 0, 0)); mata(m, az, q - D*.028, uni(D*(.72 + ab_) + Y*(.10*ab_ - .32)), uni(-Y + D*(.10 + .20*ab_) + hacia + vi*.5), uni(D + Y*.55), L, w, u, v)
    for sg in (1, -1):                                                                                                 # patillas cortas: le dejan la cara en punta de corazón
        for i, (x, y, z, dx, dy, dz, L, a, b) in enumerate(((.296, .120, -.060, 1, .20, -.70, .150, O4, O2), (.312, .060, -.045, 1, .00, -.62, .185, O3, O1), (.318, -.005, -.030, 1, -.20, -.55, .215, O3, O0), (.310, -.068, -.012, 1, -.42, -.46, .230, C3, C1), (.284, -.126, .010, .95, -.72, -.40, .225, C2, C0), (.240, -.172, .035, .75, -1.0, -.34, .205, C2, C0), (.300, .030, -.130, 1, .00, -.95, .220, O4, O2), (.300, -.060, -.120, 1, -.30, -.90, .240, O4, O1), (.268, -.145, -.100, .9, -.6, -.75, .230, O3, O1))):
            if boca and y < -.10 and z > 0: x, y, z, dx, dz, L = x*1.10, y + .050, z - .070, 1.2, -.7, L*.8
            p = E_.mundo('Cabeza', h_(sg*x*.92, y, z)); d = E_.giro('Cabeza', V(sg*dx, dy, dz)); mata(m, az, p, uni(d + Y*.06), uni(d*.42 - Y*.80 + E_.giro('Cabeza', -Z)*.25), uni(E_.giro('Cabeza', V(sg*.6, .35, .75))), L, .041, a, b)
    R = E_.mundo('Cabeza', RAIZ_T)
    for j, (y, r, zz, nn, w) in enumerate(((.215, .165, .95, 7, .058), (.140, .235, .95, 9, .060), (.050, .270, .92, 10, .060), (-.045, .278, .90, 10, .058), (-.125, .250, .90, 9, .054))):      # la nuca: todo corre hacia donde nace la trenza
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; g = 100 + 160*t; d = polar(g); p = E_.mundo('Cabeza', _h0(d[0]*r, y, -.035 + d[2]*r*zz)); D = E_.giro('Cabeza', d); q = R - p; L = min(.40, np.linalg.norm(q)*1.02 + .05); u, v = ((O4, O2), (O3, O0), (O4, O1), (O3, O1), (O5, O3))[(i*2 + j) % 5]
            mata(m, az, p - D*.012, uni(D*.55 + uni(q)*.8), uni(uni(q) + D*.05), uni(D + Y*.4), L, w, u, v, tres=j > 0, ese=.05)

def trenza(m, pts, r=.128, puntas=.24, anillos_=True):
    """La trenza: tres cabos gruesos que se montan uno sobre otro. Con casco lleva tres argollas de cortina; sin él, el pelo solo."""
    m.pieza('Trenza', (0, 0, 0)); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); T_ = L[-1]; rr = lambda s: r*float(np.interp(s/T_, (0, .10, .35, .75, 1), (.70, 1.0, 1.04, .86, .56))); s = 0.0; N = -Z; i = 0
    cu = lambda q: curva(cl, min(T_, max(0, q)))
    K = 26; M = []
    for k in range(K + 1): d = uni(cu(T_*k/K + .01) - cu(T_*k/K - .01)); S, N = marco(d, N); M.append((cu(T_*k/K), S, N, rr(T_*k/K)))
    m.loft([ovalo(c, S, N_, q*.62, q*.50, n=9, p=2.1, fase=.5) for c, S, N_, q in M], lambda u, k, c, n: O4, jit=.05); N = -Z
    while s < T_ - .02:
        q = rr(s); c = cu(s); d = uni(cu(s + .01) - cu(s - .01)); S, N = marco(d, N); sg = 1 if i % 2 else -1; a, b = ((O2, O0), (O1, C1), (O2, O0), (O1, O0), (O3, O1))[(i*2) % 5]
        for cara in (1, -1):                                                                                           # por delante y por detrás
            n = N*cara; p0 = c + S*sg*q*.92 + n*q*.10 - d*q*.35; p1 = c + S*sg*q*.55 + n*q*.74 + d*q*.35; p2 = c - S*sg*q*.10 + n*q*.80 + d*q*1.05; p3 = c - S*sg*q*.48 + n*q*.42 + d*q*1.65; cc = [(0, p0), (.36, p1), (.72, p2), (1, p3)]; secs = []
            for t, w in ((0, .40), (.14, .74), (.34, .98), (.58, .96), (.80, .66), (1, .20)): x = curva(cc, t); dd = uni(curva(cc, min(1, t + .04)) - curva(cc, max(0, t - .04))); nn = uni(x - c - d*np.dot(x - c, d)); s1, n1 = marco(dd, nn); secs.append(np.array([x + s1*q*.52*w, x + s1*q*.24*w + n1*q*.30*w, x - s1*q*.24*w + n1*q*.30*w, x - s1*q*.52*w, x - n1*q*.20*w]))
            m.loft(secs, lambda u, k, cen, nr, a=a, b=b: mz(a, b, min(1, max(0, (.25 + .75*u) + (.20 if k == 1 else -.10 if k == 3 else -.02*k)))), jit=.05, jit_p=.05)
        s += q*.86; i += 1
    d = uni(P[-1] - P[-2]); S, N = marco(d, N); az = random.Random(5); q = rr(T_)
    for k in range(11): a = 2.399*k; e = (S*math.cos(a) + N*math.sin(a)); guedeja(m, P[-1] + e*q*.45*(k/11)**.5 - d*.03, uni(d + e*.55), uni(d*1.0 + e*(-.06 + .06*(k % 3)) - Y*.35), e + V(0, 0, .01), puntas*az.uniform(.75, 1.15), .032, .017, (O3, O2, C2)[k % 3], (O0, C1, C0)[k % 3], ese=.3)      # la punta, clarita
    if anillos_:
        for t in (.055, .50, .975): c = cu(T_*t); d = uni(cu(T_*t + .01) - cu(T_*t - .01)); q = rr(T_*t); aro(m, c, d, q*1.02, .0165, G1, n=16, n2=6); aro(m, c + d*.026, d, q*.98, .0090, G2, n=16, n2=5)

def cola(m, pts, viento=V(0, 0, 0)):
    """Más larga y más fina de abajo que la de él, y con la punta blanca: es lo que siguen los suyos en el pasto alto."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 25; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .68, .86, 1), (.046, .062, .088, .118, .134, .104, .030))); N = Z; M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    blanca = lambda u: u > .74; osc = lambda u: not blanca(u) and (u*8.2) % 1 > .60
    m.loft([ovalo(x, S, N_, rr(i/K)*.86, rr(i/K)*.86, n=9, p=2.1, fase=.5) for i, (x, d, S, N_) in enumerate(M)], lambda u, k, c, n: C2 if blanca(u) else O4 if osc(u) else O2, jit=.05)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 9 if u < .2 else 12; Lm = float(np.interp(u, (0, .2, .5, .85, 1), (.095, .165, .220, .245, .22))); o = osc(u + .02)
        for k in range(n):
            t = 2*math.pi*(k + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = ((C2, C0), (C1, C0), (C3, C1))[(k + i) % 3] if blanca(u) else ((O5, O4), (O5, O3))[k % 2] if o else ((O3, O1), (O2, O0), (O2, O1), (O1, O0))[(k + i) % 4]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.55 + e*.95), uni(d*1.0 + e*.42 + viento*.5 - Y*.12), e, Lm*az.uniform(.88, 1.12), .044*(.8 + .4*r/.134), .023, a, b, ese=.15)
    x, d, S, N_ = M[-1]; [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.1 + viento*.4), S*a + N_*b + Z*.01, .26, .035, .020, C1, C0) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]


# ------------------------------------------------------------------------------ cuerpo y coraza
def cuerpo(m):
    acol = lambda u, k, c, n: mz(T4, T3, .55 if k % 2 else .15)                                                         # el acolchado rosa oscuro de debajo de la coraza
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .800, -.010), NOMBRE); anillos(E.CADERA, m, lambda u, k, c, n: mz(L3, T4, .5), jit=.05)
    m.pieza('Torso', (0, .930, -.005), 'Cadera'); anillos([q for q in E.TRONCO if q[0] < 1.20], m, acol, jit=.05); m.pieza('Pecho', (0, 1.180, .010), 'Torso'); anillos([q for q in E.TRONCO if q[0] > 1.15], m, acol, jit=.05)

huella = E.huella
def peto(m):
    """Coraza de hojas: una placa con el escote en V por donde le cae el babero y tres láminas en punta que se montan hacia abajo, como un brote. Forradas: no suenan."""
    f = superficie(lambda g, y: P_T(g, y, .032 + .012*gau(g, 0, 14)), lambda g, y: P_T.eje(y)); m.pieza('Peto', (0, 1.180, .010), 'Pecho')
    fr = [(0, 1.040, 1), (24, 1.066), (54, 1.092), (84, 1.104), (100, 1.110, 1), (100, 1.190), (84, 1.262), (66, 1.336, 1), (48, 1.338), (28, 1.290), (0, 1.222, 1)]; B = linea(espejado(fr), cerrada=True, n=4); placa(m, f, B, du=9, dv=.046, grosor=.022, col=acero(.40), esc=ESC_T); ribete(m, f, B, .0090, oro, cerrada=True, alza=.004, paso=.045, esc=ESC_T, n=5)
    at = [(180 + g, y, *r) for g, y, *r in espejado([(0, 1.030, 1), (30, 1.056), (78, 1.096, 1), (78, 1.180), (70, 1.270), (56, 1.345, 1), (30, 1.352), (0, 1.340)])]; B2 = linea(at, cerrada=True, n=4); placa(m, f, B2, du=9, dv=.046, grosor=.022, col=acero(.36), esc=ESC_T); ribete(m, f, B2, .0090, oro, cerrada=True, alza=.004, paso=.045, esc=ESC_T, n=5)
    for sg in (1, -1): ribete(m, f, linea([(sg*10, 1.080), (sg*36, 1.110), (sg*70, 1.140), (sg*88, 1.180)], n=5), .0048, A0, alza=.002, paso=.05, esc=ESC_T, n=4)                      # una vena en cada mitad
    for j, (y0, y1, k, W_) in enumerate(((.886, .966, .014, 92), (.938, 1.024, .021, 96), (.990, 1.080, .028, 100))):
        fl = superficie(lambda g, y, k=k: P_T(g, y, k + .010*gau(g, 0, 14)), lambda g, y: P_T.eje(y)); m.en('Torso'); bajo = [(0, y0 - .030, 1), (22, y0 - .004), (W_*.6, y0 + .020), (W_, y0 + .034, 1)]; B = linea(espejado(bajo + [(W_ + 2, y1 + .010, 1), (W_*.5, y1), (0, y1 - .010)]), cerrada=True, n=3); placa(m, fl, B, du=9, dv=.04, grosor=.015, col=acero(.24 + .06*j), esc=ESC_T); ribete(m, fl, linea(espejado(bajo), n=4), .0075, oro, alza=.004, paso=.04, esc=ESC_T, n=5)
        Ba = linea([(180 + g, y, *r) for g, y, *r in espejado([(0, y0 - .010, 1), (40, y0 + .008), (80, y0 + .030, 1), (82, y1 + .010, 1), (40, y1), (0, y1)])], cerrada=True, n=3); placa(m, fl, Ba, du=9, dv=.04, grosor=.015, col=acero(.22 + .06*j), esc=ESC_T)
    m.en('Peto'); huella(m, f, 0, 1.128, .058, dorado, ESC_T, alza=.004, alto=.013, du=5, dv=.022)

def hoja(m, f, w, L, col, esc, grosor=.014, vena=True, borde=.0072, base=.72, ancho=.42):
    """Una placa con forma de hoja sobre la superficie f(x, t): t va de 0 (arriba) a 1 (la punta). Con ribete de oro y su nervadura."""
    B = linea([(-w*base, .0, 1), (-w*.98, ancho*.62), (-w*.86, ancho*1.45), (-w*.40, .86), (0, 1.04, 1), (w*.40, .86), (w*.86, ancho*1.45), (w*.98, ancho*.62), (w*base, .0, 1)], cerrada=True, n=3); placa(m, f, B, du=w*.40, dv=.17, grosor=grosor, col=col, esc=esc)
    ribete(m, f, linea([(-w*base, .0, 1), (-w*.98, ancho*.62), (-w*.86, ancho*1.45), (-w*.40, .86), (0, 1.04, 1), (w*.40, .86), (w*.86, ancho*1.45), (w*.98, ancho*.62), (w*base, .0, 1)], n=4), borde, oro, alza=.003, paso=.04, esc=esc, n=5)
    if vena: V0 = tuple(min(1.0, q*1.22) for q in A0); ribete(m, f, [(0, .10), (0, .45), (0, .84)], borde*1.10, V0, alza=.002, n=4, esc=esc); [ribete(m, f, [(0, t), (sg*w*.55, t - .13)], borde*.80, V0, alza=.001, n=4, esc=esc) for t in (.42, .62) for sg in (1, -1)]

def hombrera(m, sg):
    """La derecha, a la vista: una copa chica y tres hojas que caen por el brazo. La izquierda es solo la copa, porque la tapa la cortina."""
    l = 'D' if sg > 0 else 'I'; H = HOMBRO*V(sg, 1, 1); m.pieza('Hombrera' + l, H, 'Hombro' + l); ex = uni(V(sg, .22, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(sg*.022, .008, 0); k = .90
    cu = lambda y, a, b: ovalo(c + ey*y*k, ex, Z, a*k, b*k, n=18, p=2.2, fase=.5); m.loft([cu(-.018, .176, .190), cu(.030, .180, .194), cu(.082, .162, .176), cu(.124, .122, .136), cu(.150, .070, .082), cu(.160, .026, .032)], lambda u, q, cc, n: mz(A2, A1, min(1, max(0, .32 + .55*n[1] + .15*n[2]))), 'Metal', jit=.03)
    P = [c + ey*(-.018)*k + (ex*math.cos(t)*.180 + Z*math.sin(t)*.194)*k for t in np.linspace(0, 2*math.pi, 25)]; m.tubo(P, [.0092]*25, oro, 'Metal', n=5, tapas=(False, False), jit=.02)
    if sg > 0: return
    for g, L, w, al in ((-62, .200, .070, .004), (62, .200, .070, .004), (-24, .262, .078, .014), (24, .262, .078, .014), (0, .235, .070, .030)):                       # las hojas del brazo
        a = math.radians(g); d = ex*math.cos(a) + Z*math.sin(a); s_ = uni(np.cross(ey, d)); o = c + (ex*math.cos(a)*.176 + Z*math.sin(a)*.190)*k + ey*.010
        fl = superficie(lambda x, t, o=o, d=d, s_=s_, L=L, al=al: o + s_*x - ey*L*t + d*(al + .050*t - .030*t*t - (x/.07)**2*.018), lambda x, t, o=o, d=d, L=L: o - ey*L*t - d*.2); hoja(m, fl, w, L, acero(.36 if g else .46), (1, L), grosor=.013)
    for i, (h, r) in enumerate(((.050, .030), (.098, .024))): m.loft([np.array([c + ey*(y + h*k) + ex*x for y, x in ((0, 0),)][0:1])] if False else [ovalo(c + ex*(.085 - .055*i) + ey*(h + z)*k, ex, Z, r*q, r*q, n=8, fase=.5) for z, q in ((.0, 1.0), (.050, .7), (.066, .15))], oro, 'Metal', jit=.02)
    ribete_ = [c + ey*y*k + ex*x*k for y, x in ((-.018, .182), (.030, .186), (.082, .168), (.124, .126), (.150, .072), (.162, .0), (.150, -.072), (.124, -.126))]; m.tubo(ribete_, [.0085, .0100, .0105, .0105, .0100, .0095, .0085, .0060], oro, 'Metal', n=5, jit=.02)

def broche(m, c, F, U, r):
    """La leona del broche: sin melena, con los ojos cerrados. Los abre cuando ella ruge."""
    F = uni(F); U = uni(np.asarray(U, float) - F*np.dot(U, F)); S = np.cross(U, F); q = lambda x, y, z: c + (S*x + U*y + F*z)*r; d = lambda x, y, z: uni(S*x + U*y + F*z)
    disco(m, q(0, 0, -.18), F, r*1.16, r*.16, G2, n=18, col_canto=G3); aro(m, q(0, 0, -.02), F, r*1.12, r*.095, G1, n=20, n2=6); [m.gema(q(math.cos(t)*1.12, math.sin(t)*1.12, .06), F, r*.075, r*.07, G0, 'Metal', n=6) for t in np.linspace(0, 2*math.pi, 13)[:-1]]
    ov = lambda x, y, z, a, b, e=None: ovalo(q(x, y, z), S, U, a*r, b*r, None if e is None else e*r, n=14, p=2.2, fase=.5)
    m.loft([ov(0, .02, -.05, .72, .70), ov(0, .04, .22, .70, .66, .62), ov(0, .05, .42, .56, .52, .50), ov(0, .06, .54, .34, .34, .34)], lambda u, k, cc, n: mz(G2, G1, min(1, max(0, .50 + .5*np.dot(n, U)))), 'Metal', jit=.03)
    for sg in (1, -1):
        bola(m, q(sg*.56, .60, .08), (.23*r, .23*r, .12*r), G1, 'Metal', n=9, eje=U, jit=.03); m.gema(q(sg*.56, .58, .20), F, .13*r, .03*r, G3, 'Metal', n=7)
        P = [q(sg*x, y, z) for x, y, z in ((.13, .13, .60), (.22, .045, .59), (.34, .035, .55), (.46, .115, .47))]; m.tubo(P, [.020*r, .036*r, .036*r, .016*r], G3, 'Metal', n=5, jit=.02)                                # ojo cerrado
        bola(m, q(sg*.15, -.27, .60), (.18*r, .14*r, .16*r), liso(G2, G1), 'Metal', n=9, eje=U, jit=.03)
    m.loft([ovalo(q(0, y, z), S, d(0, .4, 1), a*r, b*r, n=8, p=2.4, fase=.5) for y, z, a, b in ((.46, .44, .08, .06), (.20, .60, .11, .09), (-.06, .72, .13, .10), (-.16, .76, .11, .08))], lambda u, k, cc, n: mz(G1, G0, .4), 'Metal', jit=.03)
    m.loft([np.array([q(x*k_, -.17 + y*k_, z) for x, y in ((.13, .07), (.14, .01), (.04, -.09), (-.04, -.09), (-.14, .01), (-.13, .07))]) for z, k_ in ((.72, 1), (.82, .9), (.85, .5))], G3, 'Metal', jit=.02); m.loft([ov(0, -.44, .30, .24, .10), ov(0, -.44, .52, .18, .09), ov(0, -.43, .60, .09, .05)], G2, 'Metal', jit=.02)


# ------------------------------------------------------------------------------ brazos y piernas
def pelaje(osc=3): return lambda j, i: tuple(mz(a, b, ((i*7 + j*3) % 5)/4) for a, b in (((O4, O3), (O3, O2)) if j % osc == osc - 1 else ((O2, O1), (O1, O0))))
GUANTE = lambda j, i: ((C2, C0), (C1, C0), (C3, C1))[(i + j) % 3]
def brazo(m, sg, ropa=True):
    """Guantes crema hasta medio antebrazo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(40 + sg); H, C, W_ = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W_ - C)
    m.pieza('Hombro' + l, (sg*.115, 1.345, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=10, fase=.5) for x, y, z, a, b in ((.130, 1.316, .000, .080, .102), (.215, 1.324, .000, .100, .118), (.298, 1.318, -.005, .104, .114), (.355, 1.288, -.010, .072, .080))], O2, jit=.05)
    m.pieza('Brazo' + l, H, 'Hombro' + l); rb = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.090, .104, .097, .083, .075, .072))); m.hueso(H - d*.02, C + d*.012, [(t, rb(t)*.96, rb(t)*1.04, rb(t)) for t in (0, .12, .40, .70, .92, 1)], lambda u, k, c, n: O4 if int(u*7) % 3 == 2 else O2, n=11, jit=.05)
    fb = alrededor(H, C, V(sg, .4, 0), lambda g, t: rb(t)); mechas(m, fb, (.18, .32, .46, .60, .74, .88), (.110, .110, .105, .100, .095, .090), .037, .019, pelaje(), 0, 360, 12, baja=1, az=az, abre=.20, dobla=-.20)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); ra = RA; m.hueso(C - e*.02, W_ + e*.010, [(t, ra(t), ra(t)*1.05, ra(t)) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: C1 if u > .45 else O2, n=11, jit=.05)
    fa = alrededor(C, W_, V(sg, .35, -.35), lambda g, t: ra(t)); mechas(m, fa, (.00, .10, .20, .30), (.110, .108, .104, .100), .037, .019, lambda j, i: pelaje(3)(j, i) if j < 3 else ((O1, C1), (C2, C0))[i % 2], 0, 360, 11, baja=1, az=az, abre=.22, dobla=-.20)
    mechas(m, fa, (.42, .54, .66, .78, .90), (.095, .092, .088, .084, .078), .036, .018, GUANTE, 0, 360, 10, baja=1, az=az, abre=.20, dobla=-.20)
    for g, L in ((150, .13), (180, .15), (210, .13)): o, n = fb(g, .98); m.mechon(C - n*.02 - e*.02, uni(n*.8 - e*.65), L, .036, .022, O4, O2, arriba=n, dobla=-Y*.30, quilla=.4)
    if ropa: brazal(m, sg)
    n0 = len(m.orden); E.mano(m, sg, W_, e); k = .90
    for q in m.orden[n0:]:                                                                                             # las manos, un poco más chicas que las de él
        z = m.piezas[q]; z['pivote'] = W_ + (z['pivote'] - W_)*k
        for f in z['caras']: f[0] = W_ + (f[0] - W_)*k
RA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.070, .084, .087, .075, .063, .060)))
E.AGARRE = AGARRE = lambda W_, d, n: W_ + d*.089 + n*.067

def brazal(m, sg):
    """A la izquierda, un brazal largo con una hoja que le cubre el codo. A la derecha, la mano del mandoble, una tira de la misma cortina y una argolla."""
    C, W_ = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W_ - C); m.en('AntebrazoD' if sg > 0 else 'AntebrazoI'); f2 = lambda k: alrededor(C, W_, V(sg, .35, -.35), lambda g, t: RA(t) + k); esc = (math.radians(1)*.085, float(np.linalg.norm(W_ - C)))
    if sg > 0:
        f = f2(.021); LA, LB = ((-178, .34, 1), (-90, .26), (-34, .10), (0, -.10, 1), (34, .10), (90, .26), (178, .34, 1)), ((178, .92, 1), (90, .92), (34, .98), (0, 1.10, 1), (-34, .98), (-90, .92), (-178, .92, 1)); placa(m, f, linea(LA + LB, cerrada=True, n=3), du=24, dv=.10, grosor=.016, col=acero(.36), esc=esc)
        for q in (LA, LB): ribete(m, f, linea(q, n=5), .0085, oro, alza=.003, paso=.05, esc=esc, n=5)
        ribete(m, f, [(0, .02), (0, .5), (0, .98)], .0060, A0, alza=.002, n=4, esc=esc, paso=.05); [ribete(m, f, [(0, t), (sgg*42, t - .14)], .0046, A0, alza=.002, n=4, esc=esc, paso=.05) for t in (.36, .60, .84) for sgg in (1, -1)]
    else:
        for i, t in enumerate(np.arange(.40, .92, .080)): r = RA(t) + .014; S, N = marco(e, V(sg, .35, -.35)); q = lambda tt, r_: np.array([p + e*.013*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W_, tt)), S) for p in ovalo(mz(C, W_, tt), S, N, r_, r_, n=12, p=2.2, fase=.5)]); m.loft([q(t - .048, r - .011), q(t - .034, r + .001), q(t + .034, r - .001), q(t + .048, r - .012)], T1 if i % 2 else T2, jit=.05)
        aro(m, mz(C, W_, .36), e, RA(.36) + .022, .0095, G1, n=16, n2=6); aro(m, mz(C, W_, .935), e, RA(.93) + .020, .0085, G1, n=16, n2=6)

def pierna(m, sg, ropa=True):
    """Grebas finas con una hoja que le sube por la rodilla, y sandalias de suela blanda: ella no hace ruido. Medias crema desde la rodilla."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(80 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); m.pieza('Muslo' + l, H, 'Cadera'); rm = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.120, .144, .138, .110, .094, .086))); m.hueso(H - d*.03, R + d*.015, [(t, rm(t)*.94, rm(t), rm(t)*1.06) for t in (0, .10, .40, .72, .92, 1)], lambda u, k, c, n: O4 if int(u*7) % 3 == 2 else O2, n=12, jit=.05)
    fm = alrededor(H, R, V(sg, 0, 0), lambda g, t: rm(t)); mechas(m, fm, (.10, .25, .40, .55, .70, .85), (.132, .132, .127, .122, .112, .102), .043, .022, pelaje(), 0, 360, 12, baja=1, az=az, abre=.20, dobla=-.20)
    m.pieza('Canilla' + l, R, 'Muslo' + l); rc = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.082, .092, .090, .076, .068, .070))); m.hueso(R - e*.02, K + e*.01, [(t, rc(t)*.94, rc(t), rc(t)*1.08) for t in (0, .10, .34, .66, .92, 1)], C1, n=11, jit=.05); fr = V(0, .1, 1); fc = lambda k: alrededor(R, K, fr, lambda g, t: rc(max(-.05, t)) + k + .012*gau(((g + 180) % 360) - 180, 0, 22)); esc = (math.radians(1)*.09, float(np.linalg.norm(K - R)))
    mechas(m, fc(-.004), (-.04, .10, .24, .38, .52, .66, .80, .94), .105, .038, .020, lambda j, i: ((O2, C1), (O1, C0))[i % 2] if j < 2 else GUANTE(j, i), 0, 360, 11, baja=1, az=az, abre=.24, dobla=-.22)
    m.pieza('Rodillera' + l, R, 'Canilla' + l)
    if ropa:
        m.en('Canilla' + l); f = fc(.022); LA, LB = ((-118, .30, 1), (-70, .20), (-30, .10), (0, .06), (30, .10), (70, .20), (118, .30, 1)), ((118, .86, 1), (70, .92), (30, 1.00), (0, 1.12, 1), (-30, 1.00), (-70, .92), (-118, .86, 1)); placa(m, f, linea(LA + LB, cerrada=True, n=3), du=17, dv=.11, grosor=.016, col=acero(.34), esc=esc); [ribete(m, f, linea(q, n=5), .0082, oro, alza=.003, paso=.045, esc=esc, n=5) for q in (LA, LB)]
        ribete(m, f, [(0, .16), (0, .6), (0, 1.0)], .0058, A0, alza=.002, n=4, esc=esc, paso=.05); [ribete(m, f, [(0, t), (s_*40, t - .13)], .0045, A0, alza=.002, n=4, esc=esc, paso=.05) for t in (.44, .66, .88) for s_ in (1, -1)]
        for t in (.44, .72): tt = [mz(R, K, t) + (f(g, t)[0] - mz(R, K, t)) for g in range(118, 243, 16)]; m.tubo(tt, [.0105]*len(tt), T2, 'Pelo', n=5, aplana=1.5)
        m.en('Rodillera' + l); c = R + V(0, -.050, .070); D_ = uni(V(sg*.06, .10, 1)); S, N = marco(D_, Y); fk = superficie(lambda x, t: c + N*(.165*t) + S*x + D_*(.040*math.sin(math.pi*min(1, t*.9 + .1)) - (x/.07)**2*.020), lambda x, t: c + N*(.165*t) - D_*.3); hoja(m, fk, .070, .165, acero(.48), (1, .165), grosor=.014, base=.60)
    pie_(m, sg, l, K, az, ropa)

def pie_(m, sg, l, K, az, ropa=True):
    ropa = ropa and not GESTO.get('descalza')
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=12, p=2.5, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=11, p=2.2, fase=.5) for y, z, a, b in ((.215, -.030, .074, .082), (.160, -.025, .080, .092), (.105, -.010, .088, .106))], C1, jit=.04); m.loft([bo(-.138, .070, .054, .044, .054), bo(-.110, .078, .084, .062, .062), bo(-.030, .086, .100, .076, .072), bo(.060, .080, .112, .068, .068), bo(.128, .070, .118, .054, .058)], lambda u, k, c, n: C2 if n[1] < -.5 else mz(C1, C0, .4), jit=.04)
    for j, z in enumerate((-.080, -.022, .036, .094)):
        for i in range(6): t = math.radians((i - 2.5)*33 + (10 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .082, z) + V(d[0]*.098, d[1]*.064, 0), uni(d*.36 + Z - Y*.06), .108, .036, .018, mz(C2, C0, .5*(i % 2)), C0, arriba=d, dobla=-d*.34, quilla=.45, perfil=MECHA)
    for i in range(8): t = math.radians(100 + 160*(i + .5)/8); d = V(math.sin(t), 0, math.cos(t)); m.mechon(V(x, .165, -.028) + d*.076, uni(d*.55 - Y*.80), .110, .036, .020, mz(C2, C1, .5), C0, arriba=d, dobla=d*.20 - Y*.05, quilla=.45, perfil=MECHA)
    if ropa:
        m.loft([bo(-.150, .034, .064, .030, .030), bo(-.112, .032, .096, .034, .030), bo(-.030, .030, .112, .034, .028), bo(.070, .030, .124, .034, .028), bo(.140, .032, .126, .030, .028)], lambda u, k, c, n: T2 if n[1] < -.4 else L1 if abs(n[1]) < .5 else T2, jit=.05); bola(m, V(x + sg*.003, -.002, .050), (.060, .010, .044), T4, 'Pelo', n=9); [bola(m, V(x + sg*.003 + a, -.002, .050 + b), (.020, .009, .024), T4, 'Pelo', n=7) for a, b in ((-.062, .040), (-.022, .066), (.022, .066), (.062, .040))]        # la suela, forrada, con su huella
        for i, (z0, z1, h, w) in enumerate(((.052, .142, .078, .126), (-.030, .062, .104, .116))): fp = superficie(lambda g, t, z0=z0, z1=z1, h=h, w=w: V(x + sg*.004 + math.sin(math.radians(g))*w*(1 + .04*t), .056 + math.cos(math.radians(g))*(h + .012*(1 - t)), z0 + (z1 - z0)*t), lambda g, t: V(x, .03, (z0 + z1)/2)); ec = (math.radians(1)*w, z1 - z0); B = [(94, .42, 1), (46, .84), (0, 1.26, 1), (-46, .84), (-94, .42, 1)]; placa(m, fp, linea([(-90, 0, 1), (90, 0, 1)] + B, cerrada=True, n=3), du=23, dv=.42, grosor=.013, col=acero(.36), esc=ec); ribete(m, fp, linea(B, n=4), .0072, oro, alza=.003, paso=.04, esc=ec, n=5)
        aro(m, V(x, .205, -.030), uni(V(0, 1, .06)), .088, .0100, G1, n=18, n2=6, r2=.096)
    else: bola(m, V(x + sg*.003, .018, .056), (.072, .018, .054), K1, 'Piel', n=10, jit=.04); [bola(m, V(x + sg*.003 + a, .021, .020), (.034, .015, .031), mz(K1, K0, .35), 'Piel', n=8, jit=.04) for a in (-.045, .045)]; bola(m, V(x + sg*.002, .027, -.080), (.043, .016, .038), mz(K1, K2, .2), 'Piel', n=8, jit=.04)
    G_ = V(PLANTA[0]*sg, .045, PLANTA[2]); m.pieza('Garra' + l, V(G_[0], .050, .125), 'Pie' + l)
    for dx, L, r, ab in ((-.086, .092, .0405, -.26), (-.030, .120, .0440, -.08), (.030, .120, .0440, .08), (.086, .092, .0405, .26)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G_[0] + dx, .046, .112); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=9, p=2.3, fase=.5)
        m.loft([q(-.10, .006, .92, .95), q(.20, .012, 1.0, 1.12), q(.55, .008, 1.04, 1.04), q(.82, .000, .96, .92), q(1.0, -.008, .66, .62)], lambda u, k, cc, n: K1 if n[1] < -.6 else mz(C1, C0, .5 + .5*max(0, n[1])), jit=.04); m.mechon(b + dr*L*.93, uni(dr - Y*.20), .040, r*.28, r*.36, C3, C2, arriba=Y, dobla=-Y*.35, quilla=1.0, mat='Piel', perfil=((0, .8), (.25, 1), (.65, .62), (1, 0)), jit_p=.02)
        for a_, Lm in ((-.3, .056), (.3, .058)): m.mechon(b + dr*L*.30 + la*a_*r + Y*.038, uni(dr + Y*.25 + la*a_*.4), Lm, .017, .010, C2, C0, arriba=Y, dobla=-Y*.5, quilla=.4)


# ------------------------------------------------------------------------------ cinto: hojas, la argolla y la caja plegada
def cinto(m):
    m.pieza('Cinto', (0, .880, -.005), 'Cadera'); fk = lambda k: superficie(lambda g, y: P_C(g, y, k), lambda g, y: P_C.eje(y)); q = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 25)[:-1]]); m.loft([q(.842, .012), q(.850, .023), q(.914, .025), q(.924, .012)], liso(L2, L1, .5), jit=.05); f = fk(.026)
    for y in (.857, .907): costura(m, [(*f(g, y), f(g + 1, y)[0] - f(g, y)[0]) for g in range(-170, 180, 14) if abs(g) > 16], .014, .0034, L0)
    c, n = f(0, .882); aro(m, c + n*.014, n, .056, .0115, G1, n=20, n2=6); aro(m, c + n*.014, n, .056, .0050, G0, n=20, n2=4)          # la hebilla es otra argolla de la cortina
    fh = superficie(lambda x, y: P_C(x/.0046, .882 + y, .030), lambda x, y: V(0, .88, 0)); huella(m, fh, 0, .002, .036, lambda *a: G1, (1, 1), alto=.010, du=.02, dv=.02)
    for i, (g, w, L) in enumerate(((0, .074, .300), (42, .076, .255), (-42, .076, .255), (84, .076, .235), (-84, .076, .235), (127, .074, .215), (-127, .074, .215))):
        d = polar(g); A = P_C(g, .850, .030 + (.010 if i % 2 == 0 and i else .0) + (.014 if i == 0 else 0)); m.pieza(f'Faldon{i}', A, 'Cadera'); s_ = uni(np.cross(Y, d)); ab = .20
        fl = superficie(lambda x, t, A=A, d=d, s_=s_, L=L: A + s_*x - Y*L*t + d*(ab*L*t + .012 - (x/.075)**2*.016), lambda x, t, A=A, d=d, L=L: A - Y*L*t - d*.2); hoja(m, fl, w, L, acero(.30), (1, L), base=.86, ancho=.36); m.gema(fl(0, .07)[0] + d*.004, d, .012, .008, G1, 'Metal', n=6)

def letras(txt, x0, y0, h, w, sep):
    """Trazos de palo para las letras de la caja: [(x, y), ...] por trazo."""
    T_ = dict(F=[[(0, 0), (0, 1), (1, 1)], [(0, .54), (.8, .54)]], R=[[(0, 0), (0, 1), (.8, 1), (1, .78), (.8, .52), (0, .52)], [(.5, .52), (1, 0)]], A=[[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], Á=[[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)], [(.45, 1.16), (.80, 1.40)]], G=[[(1, .82), (.7, 1), (.3, 1), (0, .74), (0, .26), (.3, 0), (.72, 0), (1, .24), (1, .46), (.6, .46)]], I=[[(.5, 0), (.5, 1)]], L=[[(0, 1), (0, 0), (.95, 0)]])
    o = []; x = x0
    for c in txt:
        a = w*(.45 if c == 'I' else 1)
        for t in T_[c]: o.append([(x + (p - (.275 if c == 'I' else 0))*w, y0 + q*h) for p, q in t])
        x += a + sep
    return o, x - sep - x0
def carton(m, c, S, U, N, w, h, g, marca=True, capas=3, col=(W2, W0)):
    """Un cartón plegado: capas con el canto ondulado a la vista, cinta de embalar y lo que trae impreso (al revés, claro)."""
    for k in range(capas): o = c + N*(k - (capas - 1)/2)*g*1.15 + S*(.006*(k % 2)); m.caja(o, S, U, N, (w - .006*(k % 2), h - .008*(k % 2), g*.5), lambda u, q, cc, n, k=k: mz(W3, W2, .5) if abs(np.dot(n, N)) < .5 else mz(col[0], col[1], .55 + .3*np.dot(n, U)), b=.12, jit=.03)
    t = c + N*(capas*g*.60); m.caja(t, S, U, N, (.026, h*.985, .0022), rgb('#f3e2b8'), b=.1, jit=.02)
    if marca:
        o, an = letras('FRÁGIL', 0, 0, .046, .030, .012); q = lambda x, y: t - S*(x - an/2)*(w/.115)*.72 - U*(y + h*.34) + N*.002      # patas arriba
        for tr in o: m.tubo([q(*p) for p in tr], [.0046]*len(tr), R_, 'Pelo', n=4, aplana=.5, jit=0, arriba=N)
        for x in (-w*.52, w*.52): p = t + S*x - U*h*.10 + N*.002; [m.tubo([p + S*a + U*b for a, b in L], [.0056]*len(L), U1, 'Pelo', n=4, aplana=.5, jit=0, arriba=N) for L in (((0, h*.30), (0, -h*.16)), ((-.030, -h*.06), (0, -h*.20), (.030, -h*.06)))]
R_ = rgb('#c8323a')
def caja_plegada(m):
    """Al cinto, atrás a la derecha: un cartón doblado y amarrado con cordel. Para emergencias."""
    g = -128; d = polar(g); a = P_C(g, .872, .040); m.pieza('Bolsa', a, 'Cadera'); s_ = uni(np.cross(Y, d)); U_ = uni(Y*1.0 + s_*.10); S_ = uni(np.cross(U_, d)); c = a - Y*.150 + d*.072; carton(m, c, S_, U_, d, .120, .145, .012)
    ro, rc = rgb('#e8d3a4'), rgb('#a8824e'); z = .026
    for L in ([c + S_*.128 + U_*.02 + d*z, c - S_*.128 + U_*.02 + d*z, c - S_*.132 + U_*.02 - d*z, c + S_*.132 + U_*.02 - d*z, c + S_*.128 + U_*.02 + d*z], [c + S_*.045 + U_*.150 + d*z, c + S_*.045 - U_*.150 + d*z]): cuerda(m, L, .0072, ro, rc, n=5)
    cuerda(m, [c + U_*.150, a + d*.010 + Y*.004], .0085, ro, rc, n=5); [m.mechon(c + S_*.045 + U_*.02 + d*(z + .006), uni(S_*q + U_*.5 + d*.3), .052, .013, .007, ro, rc, arriba=d, quilla=.6, perfil=((0, .3), (.4, 1), (.8, .8), (1, .2))) for q in (1, -1)]


# ------------------------------------------------------------------------------ casco: frontal, plumas y argolla
def casco(m):
    """Nada de coronas, que brillan y espantan a la presa: un frontal malva en punta, dos hojas de oro que se van para atrás y dos plumas detrás de la oreja izquierda."""
    m.pieza('Casco', h_(0, .20, .10), 'Cabeza'); P = [en_cara(m, a, e) for a, e in ((-74, 60), (-52, 56), (-30, 52), (-14, 44), (0, 37), (14, 44), (30, 52), (52, 56), (74, 60))]; m.tubo([p + n*.020 for p, n in P], [.0085, .0105, .0115, .0120, .0125, .0120, .0115, .0105, .0085], oro, 'Metal', n=6, arriba=Z, jit=.02)
    c, n = en_cara(m, 0, 45); U_ = uni(Y - n*np.dot(Y, n)); S_ = np.cross(U_, n); f = superficie(lambda x, t: c + U_*(.090 - .170*t) + S_*x + n*(.026 + .014*math.sin(math.pi*min(1, max(0, t))) - (x/.05)**2*.014), lambda x, t: c - n*.3); hoja(m, f, .050, .170, acero(.55), (1, .170), grosor=.012, borde=.0070, base=.55, ancho=.34, vena=False); m.gema(f(0, .40)[0] + n*.004, n, .020, .014, B2, 'Filo', n=8, aplana=1.3)
    for sg in (1, -1):
        for a, e, L, w in ((20, 49, .120, .021), (36, 56, .135, .023), (52, 60, .140, .022)): p, nn = en_cara(m, sg*a, e); m.mechon(p + nn*.022, uni(V(sg*.75, .42, -.62)), L, w, .013, G2, G0, arriba=nn, dobla=-nn*.10 + Y*.12, quilla=.5, mat='Metal', perfil=((0, .3), (.35, 1), (.70, .72), (1, 0)), jit_p=.03)
    b = h_(.262, .150, -.120)
    for d, L, w, a, z, cu in ((V(.62, .80, -.66), .43, .044, T1, T3, -.22), (V(.86, .56, -.72), .37, .040, C0, C2, -.25), (V(.40, .72, -.95), .33, .036, A1, A3, -.20)): pluma(m, b, uni(d), uni(V(.55, .10, .85)), L, w, lambda u, x, lado, a=a, z=z: mz(z, a, min(1, .30 + .9*u)) if u < .80 else mz(a, U1, .75), curva_=cu, raquis=C1, tajos=((.46, .45),))
    m.gema(b + V(.012, .010, .020), uni(V(.7, .3, .6)), .026, .016, G1, 'Metal', n=8)
    m.en('OrejaI'); c, W_, U, N = BORDE_OREJA['I']; aro(m, c + W_*.018 - U*.020, uni(N*.8 + U*.35), .045, .0085, G1, n=16, n2=6, arriba=W_)


# ------------------------------------------------------------------------------ el mandoble de ella
def mandoble(m, G_, a, f, largo=1.560, colgante=True, cae=-Y):
    """La misma hoja, pero sin una mella: la afila todas las noches. Junto a la guarda, una rayita por cada pelea ganada. Del pomo cuelga la única presa que se le fue."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = np.cross(a, f); q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Mandoble', (0, 0, 0))
    for i, u in enumerate(np.arange(-.225, .200, .034)): r = .0265 + .003*math.sin(u*9); m.loft([ovalo(q(u + h), f, n, r*k, r*k*.88, n=8, p=2.2, fase=.5) for h, k in ((-.020, .80), (-.012, 1.02), (.012, 1.06), (.021, .84))], (T3, L1, L2)[i % 3], jit=.05)
    m.loft([ovalo(q(u), f, n, r, r*.9, n=8, p=2.2, fase=.5) for u, r in ((-.262, .022), (-.250, .036), (-.236, .036), (-.222, .026))], oro, 'Metal', jit=.02); aro(m, q(-.306), n, .046, .0140, G1, n=18, n2=7, arriba=a); bola(m, q(-.306), (.022, .022, .022), B2, 'Filo', n=8, jit=0)      # el pomo, otra argolla
    u0 = .230; m.loft([np.array([q(u0 + u, x*k, z*k) for u, x, z in ((-.034, -.058, -.028), (-.034, .058, -.028), (-.034, .058, .028), (-.034, -.058, .028))]) + a*h for h, k in ((-.004, .72), (.006, 1.0), (.052, 1.06), (.070, .80))], oro, 'Metal', jit=.03)
    for s in (1, -1): m.gema(q(u0, 0, s*.034), n*s, .024, .018, T1, 'Metal', n=6); huella(m, superficie(lambda x, y, s=s: q(u0 + .006 + y, x, s*.031), lambda x, y: q(u0)), 0, 0, .001, G0, (1, 1)) if False else None
    for sg in (1, -1):                                                                                                 # la guarda: dos alas de hojas que miran a la punta
        for j, (x0, h0, L, w, an) in enumerate(((.040, .004, .275, .056, .26), (.046, .030, .185, .046, .80))):
            d = uni(f*sg*math.cos(an) + a*math.sin(an)); P = [q(u0 + h0, sg*x0) + d*L*t + a*.055*t*t for t in np.linspace(0, 1, 7)]; secs = []
            for i, p in enumerate(P): t = i/6; dd = uni(P[min(6, i + 1)] - P[max(0, i - 1)]); s1 = uni(np.cross(n, dd)); ww = w*float(np.interp(t, (0, .3, .65, .9, 1), (.55, 1, .78, .34, .04))); g = .020*(1 - .5*t) - .004*j; secs.append(np.array([p + s1*ww, p + n*g, p - s1*ww, p - n*g]))
            m.loft(secs, lambda u, k, cc, nn, j=j: mz(G2, G0 if j == 1 else G1, min(1, max(0, .45 + .55*np.dot(nn, a)))), 'Metal', jit=.03)
    u1 = u0 + .040; perfil = ((0, .062), (.10, .062), (.13, .112), (.20, .122), (.55, .116), (1.05, .104), (largo - .26, .096), (largo - .10, .060), (largo - .02, .014), (largo, .002)); wi = lambda u: float(np.interp(u, [x for x, _ in perfil], [w for _, w in perfil])); us = sorted(set([x for x, _ in perfil] + list(np.linspace(.24, largo - .30, 11)))); g = .0145
    def secc(u): w1 = wi(u); k = min(1, wi(u)/.05); ca = .024*k*(1 if u < largo - .40 else max(0, (largo - .26 - u)/.14)); return np.array([q(u1 + u, x, z) for x, z in ((w1, 0), (w1 - .034*k, g*k), (ca, g*1.05*k), (0, g*(.45 if ca > .004 else 1.05)*k), (-ca, g*1.05*k), (-w1 + .034*k, g*k), (-w1, 0), (-w1 + .034*k, -g*k), (-ca, -g*1.05*k), (0, -g*(.45 if ca > .004 else 1.05)*k), (ca, -g*1.05*k), (w1 - .034*k, -g*k))])
    m.loft([secc(u) for u in us], lambda u, k, c, nn: B0 if k in (0, 5, 6, 11) else B3 if k in (2, 3, 8, 9) else (B1 if (k in (1, 10)) != (.50 < u + (.03 if k > 5 else 0) < .60 or .645 < u + (.03 if k > 5 else 0) < .68) else B2), 'Hoja', jit=.02, jit_p=.0)
    for s in (1, -1):                                                                                                  # la cuenta de peleas: palitos de a cinco, el quinto cruzado
        for gr in range(3):
            o = .215 + gr*.092
            for i in range(4): m.trazo([(q(u1 + o + i*.0155, .038 + .034*v, s*(g*1.08)), n*s) for v in np.linspace(0, 1, 4)], .0034, .0030, B4, 'Hoja', lambda w: 1)
            m.trazo([(q(u1 + o - .010 + .068*v, .044 + .022*v, s*(g*1.15)), n*s) for v in np.linspace(0, 1, 4)], .0034, .0034, B4, 'Hoja', lambda w: 1)
        L = [q(u1 + u, s*wi(u) + s*.0015, 0) for u in us if .13 <= u <= largo]; m.tubo(L, [.0042]*len(L), V(1, 1, 1), 'Filo', n=4, jit=0)
    if colgante: juguete(m, q(-.355), cae)

def juguete(m, A, cae=-Y):
    """Un cordel, un cascabel chico y las plumas de una caña de juguete, ya masticadas."""
    d = uni(cae); S, N = marco(d, Z); B_ = A + d*.115 + S*.012; m.tubo([A - d*.03, A + d*.05 + S*.014, B_], [.0052]*3, C2, 'Pelo', n=5); c = B_ + d*.030; bola(m, c, .031, oro, 'Metal', n=10, jit=.03, eje=d); aro(m, c, d, .0315, .0042, G2, n=12, n2=4); m.gema(c + d*.020 + Z*.018, uni(d + Z), .007, .004, U2, 'Piel', n=5)
    for i, (a, b, L, w, c1, c0) in enumerate(((.10, .16, .270, .036, T1, T3), (-.42, .05, .235, .032, B2, B4), (.48, -.05, .225, .031, G1, G3), (-.10, -.25, .190, .028, C0, C2))): pluma(m, c + d*.026, uni(d + S*a + N*b), uni(N + S*.3*(1 if i % 2 else -1)), L, w, lambda u, x, lado, c1=c1, c0=c0: mz(c0, c1, min(1, .25 + 1.1*u)), curva_=.10*(1 if i % 2 else -1), grosor=.008, raquis=C1, tajos=((.46, .5),) if i % 2 else ((.66, .55),))


# ------------------------------------------------------------------------------ la cortina
AGARRA_C = [(0, V(.205, 1.385, .165)), (.16, V(.300, 1.425, .110)), (.34, V(.352, 1.440, -.010)), (.52, V(.290, 1.425, -.140)), (.72, V(.140, 1.404, -.220)), (.88, V(.010, 1.394, -.240)), (1, V(-.105, 1.382, -.234))]
def cortina(m, E_, viento=V(.5, 0, -.8), largo=.860, segundos=2.6, choca=(), fruncido=.014, piso=None, agarre=AGARRA_C, vuelo=1.30, con_broche=True, zarpazo=None):
    """Su primera presa: la cortina rosada del salón, con sus argollas, el ruedo de pompones y los tres zarpazos por donde se bajó, remendados con hilo de oro."""
    from pano import Pano, elipsoide, capsula
    F_, C_ = 17, 45; U = np.linspace(0, 1, C_); base = [curva(agarre, u) for u in U]; lar = sum(np.linalg.norm(b - a) for a, b in zip(base[:-1], base[1:])); an = lar*vuelo; pl = [[((u - .5)*an, -largo*f/(F_ - 1)) for u in U] for f in range(F_)]; pa = Pano(pl, gravedad=13.0, aire=3.0, doblez=.10, roce=.2, freno=1.4)
    fuera = [uni((b - V(.02, b[1], -.02))*V(1, 0, 1)) for b in base]; P0 = lambda i: E_.mundo('Pecho', base[i]) + E_.giro('Pecho', fuera[i])*(.024 + fruncido*math.cos(U[i]*2*math.pi*8)*(1 if U[i] < .55 else .45)); ag = np.array([P0(i) for i in range(C_)]); T_ = E_.W['Pecho']; X0 = np.array([[ag[c] - T_[:, 1]*largo*f/(F_ - 1)*.98 + E_.giro('Pecho', fuera[c])*(.05*min(1, f/3) + .10*f/(F_ - 1)) for c in range(C_)] for f in range(F_)]); pa.poner(X0); b = lambda pz, x, r: elipsoide(E_.mundo(pz, x), E_.W[pz], r)
    ch = [b('Pecho', V(0, 1.250, .000), (.325, .24, .262)), b('Torso', V(0, 1.040, .000), (.292, .22, .246)), b('Cadera', V(0, .850, -.005), (.318, .17, .270)), b('Cuello', V(0, 1.480, .01), (.18, .12, .18))]
    for l, sg in (('D', 1), ('I', -1)):
        ch += [elipsoide(E_.mundo('Hombrera' + l, HOMBRO*V(sg, 1, 1)), np.eye(3), (.185, .175, .195)), capsula(E_.pos['Brazo' + l], E_.pos['Antebrazo' + l], .135, .105), capsula(E_.pos['Antebrazo' + l], E_.pos['Mano' + l], .115, .100), capsula(E_.pos['Muslo' + l], E_.pos['Canilla' + l], .165, .125)]
    if 'cola' in E_.__dict__: ch += [capsula(E_.cola[i], E_.cola[i + 1], .085, .11) for i in range(min(3, len(E_.cola) - 1))]
    ch += list(choca)
    for i in range(int(segundos*60)): t = i/60; pa.paso(ag, ch, 1/60, np.asarray(viento, float)*(1 + .30*math.sin(t*3.1) + .12*math.sin(t*7.3)))
    Q = pa.malla(); du = np.gradient(Q, axis=1); dv = np.gradient(Q, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True)); N *= np.sign(np.sum(N*(Q - E_.mundo('Pecho', V(0, 1.1, 0))), axis=2).mean() or 1); m.pieza('Cortina', (0, 0, 0))
    def tono(u, v, c, n):
        if u > .915: return G1 if u < .95 else C1
        if u < .06: return T3
        k = int(v*18); return (T1, T2)[k % 2] if int(u*16) % 5 else mz((T1, T2)[k % 2], T0, .45)
    tela(m, [[(Q[f, c], N[f, c]) for c in range(C_)] for f in range(F_)], .012, tono, jit=.04)
    def f(v, u):
        x, y = min(C_ - 1.001, max(0, v*(C_ - 1))), min(F_ - 1.001, max(0, u*(F_ - 1))); i, j = int(y), int(x); a, b_ = y - i, x - j; w = ((1 - a)*(1 - b_), (1 - a)*b_, a*(1 - b_), a*b_); I = ((i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)); return sum(k*Q[q] for k, q in zip(w, I)) + uni(sum(k*N[q] for k, q in zip(w, I)))*.013, uni(sum(k*N[q] for k, q in zip(w, I)))
    # los tres zarpazos, donde más se miran: en la espalda, en diagonal, cosidos con oro
    v0 = GESTO.get('zarpazo', .73) if zarpazo is None else zarpazo; sen = 1.0 if np.dot(Q[2, -1] - Q[2, 0], E_.giro('Pecho', X)) < 0 else -1.0
    for k, (dv_, u0, u1) in enumerate(((-.150, .20, .78), (0, .11, .86), (.150, .20, .78))):
        cv = lambda t: (v0 + sen*(dv_ + .150*(.5 - t) + .020*math.sin(math.pi*t)), u0 + (u1 - u0)*t); P = [f(*cv(t)) for t in np.linspace(0, 1, 23)]; an_ = lambda t: .040*(math.sin(math.pi*min(1, .02 + .80*t**.8))**.9 if t < .985 else 0.0)
        for w_, al, co in ((1.32, .004, T3), (1.0, .009, T4)): m.trazo([(p + n*.001, n) for p, n in P], .040*w_, al, co, 'Pelo', lambda w: max(.04, an_(w)/.040))
        n_ = 13 if k == 1 else 11; Zg = []
        for i in range(n_): t = .10 + .80*i/(n_ - 1); (p, n), (q, _) = f(*cv(t)), f(*cv(min(1, t + .03))); lad = uni(np.cross(n, uni(q - p)))*(1 if i % 2 else -1); Zg.append((p + lad*(an_(t) + .016) + n*.012, n))
        for (a, na), (b_, nb) in zip(Zg[:-1], Zg[1:]): m.tubo([a, mz(a, b_, .5) + na*.008, b_], [.0078, .0092, .0078], G1, 'Metal', n=5, jit=.02)
        for a, na in Zg: m.gema(a, na, .0135, .009, G0, 'Metal', n=6)
    esc = (an, largo); pez = [(-1, .55), (-.62, .12), (-.2, .46), (.35, .42), (.85, 0), (.35, -.42), (-.2, -.46), (-.62, -.12), (-1, -.55)]
    for v, u, k, col in ((.10, .30, .034, C0), (.24, .56, .034, C0), (.36, .26, .034, C0), (.13, .76, .034, C0), (.42, .78, .034, C0), (.955, .62, .032, C0), (.96, .28, .032, C0), (.30, .86, .030, O0)): bisel(m, f, region([(v + sen*x*k/esc[0], u - y*k/esc[1]) for x, y in pez]), [(0, 0), (.005, .008), (.016, .008)], .03, .06, lambda *q, c=col: c, 'Pelo', esc=esc, jit=.04)
    for i in range(23): v = (i + .5)/23; p, n = f(v, .999); q, _ = f(v, .93); d = uni(p - q); m.tubo([p - n*.010, p + d*.022 - n*.008], [.004, .004], G2, 'Pelo', n=4); bola(m, p + d*.040 - n*.008, .0225, (C0, T0, C0, G0)[i % 4], n=8, jit=.07)                             # pompones
    k9 = [i for i in range(C_) if i % 5 == 0]
    for i in k9: aro(m, ag[i] + T_[:, 1]*.022, uni(np.cross(E_.giro('Pecho', fuera[i]), T_[:, 1])), .034, .0080, G1, n=14, n2=6)                                                                                                                 # las argollas
    m.tubo([E_.mundo('Pecho', b_) + T_[:, 1]*.040 + E_.giro('Pecho', fu)*.018 for b_, fu in zip(base[::2], fuera[::2])], [.0100]*len(base[::2]), L1, 'Pelo', n=6)
    if con_broche: broche(m, E_.mundo('Pecho', V(.186, 1.352, .236)), E_.giro('Pecho', V(.46, .16, .87)), E_.giro('Pecho', Y), .074)
    return dict(malla=Q, an=an, largo=largo, f=f, U=U)


# ------------------------------------------------------------------------------ la caja abierta
def caja(m, w=.40, d=.34, h=.34, c=V(0, 0, 0)):
    """Le queda chica. Eso no es un problema de ella, es un problema de la caja."""
    m.pieza('Caja', (0, 0, 0)); g = .012; col = lambda u, k, cc, n: mz(W2, W0, min(1, max(0, .50 + .35*n[1] + .22*n[2]))); m.caja(c + V(0, g, 0), X, Z, Y, (w, d, g), W2, b=.1)
    for S, D_, a, p in ((X, Z, w, d), (X, -Z, w, d), (Z, X, d, w), (Z, -X, d, w)):
        ab = V(*(D_*.10)); m.loft([np.array([c + D_*(p + (y/h)*.018 + e) + S*(a + (y/h)*.018)*s + Y*y for s, e in ((-1, -g), (1, -g), (1, g), (-1, g))]) for y in (0, h*.5, h)], col, jit=.03)
        o = c + D_*(p + .022) + Y*h; di = uni(D_*(1.0 if abs(D_[2]) > .5 else .9) + Y*(-.45 if D_[2] > .5 else .25 if D_[2] < -.5 else -.10)); L = .185; nn = uni(np.cross(S, di)); nn = nn if nn[1] > 0 else -nn
        m.loft([np.array([o + di*L*t + S*(a - .012*t)*s + nn*e for s, e in ((-1, -g*.7), (1, -g*.7), (1, g*.7), (-1, g*.7))]) for t in (0, .5, 1)], col, jit=.03)
    t = c + Z*(d + .034); m.caja(t + Y*h*.5, X, Y, Z, (.032, h*.5, .003), rgb('#f3e2b8'), b=.1, jit=.02); o, an = letras('FRÁGIL', 0, 0, .092, .062, .024)
    for tr in o: m.tubo([t + V(.0 - (x - an/2)*1.05, h*.66 - y, .006 + .014*(1 - 0)) for x, y in tr], [.0090]*len(tr), R_, 'Pelo', n=4, aplana=.5, jit=0, arriba=Z)
    for x in (-.300, .300): [m.tubo([t + V(x + a, h*.5 + b, .010) for a, b in L], [.0085]*len(L), U1, 'Pelo', n=4, aplana=.5, jit=0, arriba=Z) for L in (((0, .085), (0, -.085)), ((-.036, -.045), (0, -.092), (.036, -.045)))]


# ------------------------------------------------------------------------------ poses
con, mas, claves = E.con, E.mas, E.claves
def agarra(l, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano l en el mango: Q es el punto del mango, a hacia dónde apunta el pulgar y d hacia dónde van los dedos."""
    sg = 1 if l == 'D' else -1; a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = np.cross(d, a)*sg; return man(tuple(np.asarray(Q, float) - d*.089 - n*.067), tuple(a), tuple(d), cierra, w, polo=polo)

def quieta():
    """Como espera: el peso en una cadera, la cabeza apenas ladeada y el mandoble callado detrás de la pierna."""
    G_ = V(-.560, .800, .040); a = uni(V(.38, .30, .87))                                                                   # el pulgar mira adelante: la hoja sale por el otro lado, hacia atrás y abajo
    p = con(cadera=(.030, -.020, 0), giro=(0, 4, -3), torso=(1, 4, 4), cabeza=(2, 5, 5), parpadoD=.13, parpadoI=.16, cenoD=-14, cenoI=-14, cejaD=.09, cejaI=.06, orejaI=(6, 12, 44), orejaD=(0, 2, 4), pieD=pie(.000, 0, -.010, 0, 14), pieI=pie(-.030, 0, .050, 0, -22), manoD=man((.470, .815, .210), (-.35, .45, .82), (-.42, -.80, .42), .30, polo=(1.0, -.2, -.6)), manoI=agarra('I', G_, a, (-.30, -.80, .42), polo=(.9, -.4, -.7)))
    return dict(p=p, viento=V(.10, 0, -.10), cortina=V(.25, 0, -.45), cola=[(0, .800, -.215), (.030, .650, -.350), (.190, .520, -.470), (.450, .490, -.530), (.720, .610, -.500), (.900, .850, -.440), (.940, 1.120, -.400), (1.060, 1.320, -.400)], trenza=[(0, 0, 0), (-.055, -.120, -.105), (-.125, -.290, -.150), (-.180, -.490, -.140), (-.200, -.700, -.130)], arma=('I', -1))

def acecho():
    """La cazadora: agazapada, una mano en el suelo, la espada lista detrás y los ojos enteros abiertos."""
    G_ = V(-.720, 1.020, -.060); a = uni(V(-.36, .78, -.50))
    p = con(raiz=(0, 0, 0), cadera=(-.030, -.400, -.220), giro=(28, 6, 0), torso=(33, 8, 5), cabeza=(-2, 7, -6), parpadoD=.02, parpadoI=.02, cejaD=.10, cejaI=.10, cenoD=5, cenoI=5, orejaD=(10, 0, 2), orejaI=(10, 0, 2), pieD=pie(.170, 0, .220, 0, 26), pieI=pie(-.200, 0, -.380, 38, -34), manoD=man((.250, .135, .640), (-.93, .10, -.10), (-.05, -.42, .90), .06, 'R', polo=(1.0, .2, -.6)), manoI=agarra('I', G_, a, (-.72, .10, .66), polo=(.9, -.2, -.8)))
    return dict(p=p, viento=V(.25, .05, -.25), cortina=V(1.2, .3, -2.0), cola=[(0, .500, -.540), (.060, .520, -.760), (.260, .660, -.920), (.500, .930, -.930), (.640, 1.250, -.830), (.620, 1.560, -.700), (.720, 1.830, -.600), (.930, 1.930, -.540)], trenza=[(0, 0, 0), (.060, -.060, -.120), (.180, -.200, -.170), (.300, -.400, -.120), (.350, -.600, -.060)], arma=('I', 1), gesto=dict(pupila=19.0))

def cartel():
    """La del póster: el acecho de costado, con la cara vuelta hacia quien la mira."""
    d = acecho(); G_ = V(-.760, 1.050, -.020); a = uni(V(-.50, .82, -.20)); d['p'] = con(d['p'], cabeza=(-4, 26, -8), torso=(33, 11, 5), manoI=agarra('I', G_, a, (-.50, -.10, .86), polo=(.9, -.2, -.8))); d['viento'] = V(.10, .22, -.40); d['cortina'] = V(1.5, 1.0, -2.8); return d

def salto():
    """Salto aplastante, a lo gata: la zarpa por delante y el mandoble que viene atrás."""
    G_ = V(-.700, 2.020, -.200); a = uni(V(-.50, .62, -.60))
    p = con(raiz=(0, .640, 0), cadera=(0, 0, -.05), giro=(20, 10, 4), torso=(12, 14, 4), cabeza=(6, 4, -4), parpadoD=.14, parpadoI=.14, cenoD=12, cenoI=12, cejaD=-.04, cejaI=-.04, orejaD=(-16, 14, -10), orejaI=(-16, 14, -10), boca=34, nariz=-5, pieD=pie(.080, .420, .340, 0, 16, 10, 10, 1), pieI=pie(-.090, .060, -.420, 0, -14, 62, 24, 1), manoD=man((.560, 1.640, .560), (-1, .05, .05), (.02, .62, .78), .02, 'R', polo=(1.0, -.7, -.2)), manoI=agarra('I', G_, a, (-.62, -.12, .70), polo=(.9, -.3, -.8)))
    return dict(p=p, viento=V(0, .30, -.45), cortina=V(.8, 2.4, -2.6), cola=[(0, 1.420, -.300), (.040, 1.460, -.520), (.180, 1.600, -.730), (.390, 1.840, -.830), (.600, 2.100, -.800), (.800, 2.290, -.700), (1.030, 2.350, -.620)], trenza=[(0, 0, 0), (-.030, .060, -.170), (-.080, .190, -.320), (-.120, .380, -.420), (-.180, .580, -.430)], arma=('I', 1), gesto=dict(boca='abierta', pupila=9.0))

def en_caja():
    """Su secreto: si cabe, se sienta. Si no cabe, también."""
    p = con(cadera=(0, -.530, -.060), giro=(-4, 0, 0), torso=(8, 0, 3), cabeza=(8, 5, 8), pieD=pie(.050, .330, .330, 0, 16, -58, 0, 0), pieI=pie(-.050, .330, .330, 0, -16, -58, 0, 0), manoD=man((.265, .520, .370), (-.80, .20, .50), (-.10, -.52, .85), .30, 'R', polo=(1.0, -.2, -.5)), manoI=man((-.265, .520, .370), (.80, .20, .50), (.10, -.52, .85), .30, 'R', polo=(1.0, -.2, -.5)), orejaD=(4, 10, 6), orejaI=(4, 10, 6))
    return dict(p=p, viento=V(.05, 0, -.05), cortina=V(.05, 0, -.20), cola=[(.020, .330, -.280), (.120, .480, -.420), (.330, .560, -.480), (.580, .430, -.400), (.760, .290, -.170), (.800, .215, .150), (.700, .205, .450), (.490, .215, .650)], trenza=[(0, 0, 0), (-.060, -.120, -.070), (-.170, -.260, -.060), (-.265, -.420, .020), (-.290, -.590, .090)], gesto=dict(boca='feliz', ojos='feliz'), caja=True, descalza=True, arma=('X', V(-.930, 1.560, -.420), uni(V(.10, -1, .05)), V(1, .1, .25)))

def sola():
    """Sin nada puesto: solo ella."""
    d = quieta(); d['p'] = con(d['p'], manoI=man((-.560, .800, .130), (.30, .30, .9), (-.05, -.98, .15), .35), manoD=man((.560, .800, .130), (-.30, .30, .9), (.05, -.98, .15), .35)); d.pop('arma'); d.pop('cortina'); d['desnuda'] = True; return d
POSES = dict(quieta=quieta, acecho=acecho, cartel=cartel, salto=salto, caja=en_caja, sola=sola)


def pelo_solo(m):
    """El cuerpo cuando no lleva la pieza que lo tapa: las mismas funciones del pelaje de él, con las medidas y los colores de ella, y sin cicatrices: a ella no la tocan."""
    PJ = _copia('maine_coon_pelaje', 'maine_coon_pelaje_de_ella')
    for k in dir(E):
        if not k.startswith('_') and k in PJ.__dict__: setattr(PJ, k, getattr(E, k))
    PJ.TRONCO_L = [(.900, -.005, .214, .178, .180), (.965, .000, .222, .186, .184), (1.040, .008, .242, .204, .194), (1.130, .012, .272, .224, .208), (1.220, .012, .292, .234, .216), (1.300, .010, .288, .222, .216), (1.370, .006, .254, .186, .198), (1.430, .010, .188, .148, .158), (1.480, .014, .134, .118, .128)]
    PJ.CADERA_L = [(.680, -.010, .100, .110, .110), (.720, -.010, .210, .178, .184), (.790, -.010, .274, .212, .226), (.850, -.008, .262, .204, .212), (.890, -.006, .224, .180, .186), (.930, -.005, .170, .140, .140)]
    PJ.P_TL, PJ.P_CL = tabla(PJ.TRONCO_L), tabla(PJ.CADERA_L); PJ.TAJOS, PJ._TJ = [], [np.array([[90.0, 90.0], [91.0, 91.0]])]; PJ.TRENZA_G = 180.0
    PJ.CLARO, PJ.OSCURO, PJ.CREMA = ((O2, O1), (O2, O0), (O3, O0)), ((O5, O4), (O4, O3)), ((C2, C0), (C1, C0)); PJ.BASE_P, PJ.RAYA_P = (O3, O2), (O5, O4); PJ.melena_lomo = lambda m: None; PJ.jopo = lambda m: None
    PJ.torso(m); PJ.brazos(m); PJ.caderas(m); PJ.piernas(m)

def armar(m, desnuda=False):
    for d in (E.EJES, E.EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; rayas(m); E.pelusa(m); [feliz(m, s) for s in (1, -1) if GESTO.get('ojos') == 'feliz']; E.bigotes(m); flequillo(m)
    for s in (1, -1): brazo(m, s, not desnuda); pierna(m, s, not desnuda)
    if desnuda: [m.pieza('Hombrera' + l, HOMBRO*V(sg, 1, 1), 'Hombro' + l) for l, sg in (('D', 1), ('I', -1))]; pelo_solo(m)
    else: peto(m); [hombrera(m, s) for s in (1, -1)]; cinto(m); caja_plegada(m); casco(m)

def construir(pose='quieta', luz=90, sin=()):
    d = POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); GESTO['descalza'] = d.get('descalza', False); m = Modelo(NOMBRE, 5); E.materiales(m); des = d.get('desnuda', False); armar(m, des)
    if d.get('caja'):
        for i in range(7): m.piezas[f'Faldon{i}']['caras'] = []                                                                   # adentro no se ven, y las puntas atravesaban el cartón: en el modelo completo se doblan
        m.piezas['Bolsa']['caras'] = []                                                                      # el cartón que llevaba al cinto ya está abierto
    P = E.Pose(m, d['p']); P.cola = [np.array(q, float) for q in d['cola']]
    if 'melena' not in sin: gola(m, P, d['viento']); R = P.mundo('Cabeza', RAIZ_T); trenza(m, [R + np.asarray(q, float) for q in d['trenza']], anillos_=not des)
    if 'cola' not in sin: cola(m, P.cola, d['viento'])
    if d.get('cortina') is not None and 'cortina' not in sin: cortina(m, P, d['cortina'])
    if d.get('arma') and 'arma' not in sin:
        q = d['arma']
        if q[0] == 'X': P.arma = q[1:]; mandoble(m, *P.arma, cae=V(.25, -1, .1))
        else: l, s = q; dd, n, t = E.EJES_MANO[l]; W0 = MUNECA*V(-1 if l == 'I' else 1, 1, 1); P.arma = (P.mundo('Mano' + l, AGARRE(W0, dd, n)), P.giro('Mano' + l, t)*s, P.giro('Mano' + l, dd)); mandoble(m, *P.arma)
    if d.get('caja'): caja(m)
    if GESTO.get('boca') == 'abierta': E.fauces(m, P)
    if luz: m.hornear_luz(sin_mats=LUCES, dirs=luz)
    m.pose = P; return m

if __name__ == '__main__':
    import maine_coon_hembra as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'quieta'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
