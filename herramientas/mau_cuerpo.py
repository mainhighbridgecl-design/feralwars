"""El Mau egipcio que uno ocupa, él y ella: el cuerpo sin nada puesto. Va encima de los módulos del Esfinge (esfinge, esfinge2, esfinge_cuerpo): de ahí salen el
esqueleto, las manos, la boca que abre y los pesos de la piel. Lo de aquí es lo que hace a esta raza:

  - Pelo: mechones sueltos y en punta como los del Maine Coon, algo más cortos (mau_pelo.py). El pelo corto (pelaje) quedó solo para las orillas de la ropa.
  - Manchas ordenadas (manchas): en filas corridas por los costados y los muslos, barras en brazos y piernas, una raya por el espinazo y anillos en la cola. En el pecho y
    la panza no hay ningún dibujo.
  - La cara de la raza: ojos grandes verde uva, la M con el escarabajo en la frente y las dos rayas del delineado en cada mejilla.
  - Formas para elegir desde el principio: oreja entera o mordida, cicatriz, jopo y patillas. Van en ranuras var_*.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import esfinge as G
G.NOMBRE = 'Mau_egipcio'
import esfinge2 as E2, esfinge_cuerpo as C, mau_pelo
from prismas import *
from placas import linea
from raton_ladron import bola, disco, tela
from escultura import ruido, malla
from gallo_espartano import gau
from escultura_malla import Forma
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
VERDE = {}
C.COLA[:] = [q*V(-1, 1, 1) for q in C.COLA]; C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]          # la cola sale por la derecha: a la izquierda cuelga la media capa

# ------------------------------------------------------------------------------ quién: medidas y colores
_sexo = E2.sexo
def sexo(q):
    _sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # plateado, con manchas carbón
        T('K', '#fffaf0', '#efe6d6', '#d3c8b8', '#a59b90', '#716a66', '#423e40'); T('Q', '#8d8580', '#5d5654', '#3a3536', '#221f22'); T('M', '#9fd36a', '#5fa845', '#3a7a38', '#235329', '#143319')
        S.update(HC=V(0, 1.790, .085), HOMBRO=V(.318, 1.305, -.005), CODO=V(.514, 1.055, -.055), MUNECA=V(.638, .811, .075), INGLE=V(.140, .800, -.010), RODILLA=V(.184, .486, .062), TOBILLO=V(.200, .165, -.035), PLANTA=V(.204, .045, .115), brazo=1.12, cabeza=(1.16, 1.12, 1.10), oreja=1.0, ojo=1.30, an=.95, mano=1.18, pata=1.18)
    else:                                                                                                              # bronce, con manchas café
        T('K', '#fff2d6', '#f9d8a6', '#eab574', '#c6864a', '#8b5630', '#52301e'); T('Q', '#a8683a', '#7d4726', '#54301c', '#331b12'); T('M', '#8ff0dc', '#3fc4b4', '#1f918c', '#146066', '#0c3a42')
        S.update(HC=V(0, 1.785, .085), HOMBRO=V(.262, 1.300, -.005), CODO=V(.446, 1.046, -.055), MUNECA=V(.570, .806, .075), INGLE=V(.138, .800, -.010), RODILLA=V(.178, .488, .062), TOBILLO=V(.190, .165, -.035), PLANTA=V(.194, .045, .115), brazo=.94, cabeza=(1.10, 1.08, 1.07), oreja=1.06, ojo=1.36, an=.84, mano=1.06, pata=1.06)
    T('U', '#4a3a36', '#241a1a', '#120c0d')
G.sexo = sexo
def materiales(m):
    """Los ojos verde uva, que brillan un poco."""
    m.material('Iris', (.02, .08, .02), emis=(.035, .30, .030), fuerza=1.0, rug=.4); m.material('IrisMedio', (.05, .10, .02), emis=(.22, .70, .06), fuerza=1.0, rug=.4); m.material('IrisLuz', (.10, .10, .04), emis=(.72, 1.0, .22), fuerza=1.05, rug=.4)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.10, .035, .03), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.8)

# ------------------------------------------------------------------------------ la forma: atleta, de hombros altos y muslos largos
def cabeza_en(F, k0=.0):
    """Cuña redonda: frente ancha, pómulos suaves, bigoteras cortas."""
    c = S['HC']; f = np.array(S['cabeza']); ella = S['ella']; e = lambda x, y, z, a, b, d, k, h='Cabeza', g='cabeza': F.elip(h, c + np.array((x, y, z))*f, np.array((a, b, d))*f, k, g=g); w = lambda a, b, ra, rb, k, h='Cabeza', g='cabeza': F.cono(h, c + np.array(a)*f, c + np.array(b)*f, ra, rb, k, g=g)
    e(0, .040, -.045, .296, .240, .262, k0); e(0, .060, .085, .248, .176, .190, .10)
    for sg in (1, -1):
        e(sg*.196, -.040, .085, .122, .092, .122, .080); e(sg*.142, -.100, .036, .116, .082, .128, .07)
        e(sg*.105, .142, .162, .100, .044, .070, .06)
    w((0, .080, .205), (0, -.022, .305), .082, .066, .07); e(0, -.086, .190, .118, .064, .118, .06)
    for sg in (1, -1): e(sg*.060, -.090, .288, .080, .061, .074, .030)
    M, q = 'Mandibula', 'quijada'
    for sg in (1, -1): w((sg*.090, -.142, .030), (sg*.042, -.168, .205), .068, .052, .045, M, q)
    e(0, -.168, .248, .064, .046, .062, .035, M, q)
def forma():
    F = C.FormaBoca(); el = not S['ella']; H, Co, W, I_, R_, K_ = (S[q] for q in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); b = S['brazo']; T = lambda c, r, k=.06, h='Torso', **q: F.elip(h, c, r, k, g='tronco', **q)
    if el:
        T((0, 1.195, .000), (.272, .220, .206)); T((0, .995, .022), (.214, .200, .190), .09); T((0, .812, -.022), (.206, .145, .194), .10, 'Cadera'); T((0, 1.335, -.015), (.226, .110, .166), .08)
        for sg in (1, -1): T((sg*.106, 1.250, .092), (.132, .092, .096), .05); T((sg*.138, 1.255, -.130), (.100, .135, .066), .05); T((sg*.206, 1.150, -.020), (.060, .130, .100), .05); F.cono('Torso', (0, 1.470, -.020), (sg*.236, 1.345, -.020), .085, .070, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.640, .050), .160, .152, .07, 'Cabeza', g='cuello')
    else:
        T((0, 1.200, .000), (.206, .200, .178)); T((0, 1.010, .022), (.176, .190, .170), .09); T((0, .815, -.018), (.212, .150, .194), .11, 'Cadera'); T((0, 1.330, -.010), (.168, .095, .140), .08)
        for sg in (1, -1): T((sg*.092, 1.240, .075), (.102, .082, .084), .05); T((sg*.102, 1.255, -.112), (.076, .115, .052), .05); F.cono('Torso', (0, 1.455, -.015), (sg*.204, 1.340, -.015), .068, .060, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.640, .050), .124, .120, .07, 'Cabeza', g='cuello')
    cabeza_en(F, .045)
    for l, sg in (('D', 1), ('I', -1)):
        h, c, w, i, r, k = (q*V(sg, 1, 1) for q in (H, Co, W, I_, R_, K_)); u = uni(c - h); v = uni(w - c); g = 'brazo' + l; q = 1.0 if el else .92
        F.elip('Brazo' + l, h + V(sg*.012, -.006, 0), V(.120, .126, .120)*(1.0 if el else .86), .075, g=g); F.cono('Brazo' + l, h, c, .092*b, .070*b, .05, g=g); F.elip('Brazo' + l, h + (c - h)*.48 + Z*.028, V(.070, .110, .070)*b, .04, g=g); F.elip('Brazo' + l, h + (c - h)*.45 - Z*.034, V(.066, .112, .066)*b, .04, g=g)
        F.elip('Antebrazo' + l, c - Z*.018, V(.066, .066, .064)*b, .04, g=g); F.cono('Antebrazo' + l, c, w + v*.02, .072*b, .060*b, .04, g=g); F.elip('Antebrazo' + l, c + (w - c)*.32 + X*sg*.010, V(.084, .110, .082)*b, .04, g=g)
        g = 'pierna' + l; F.elip('Muslo' + l, i + (r - i)*.28 + V(sg*(.022 if el else .034), 0, .010), V(.132 if el else .146, .200, .150)*q, .11, g=g); F.cono('Muslo' + l, i, r, .136*q, .090*q, .06, g=g); F.elip('Muslo' + l, i + (r - i)*.58 + Z*.040, V(.090, .140, .080)*q, .05, g=g)
        F.elip('Canilla' + l, r + Z*.016, V(.088, .080, .082)*q, .04, g=g); F.cono('Canilla' + l, r, k + V(0, -.01, 0), .084*q, .068*q, .05, g=g); F.elip('Canilla' + l, r + (k - r)*.34 - Z*.044, V(.080, .120, .076)*q, .05, g=g)
        F.cono('MedioIngle' + l if False else 'Muslo' + l, i + V(sg*.030, .075, .080), i + (r - i)*.62 + V(sg*.020, 0, .078), .055*q, .040*q, .07, g=g)                                          # el pliegue de piel del ijar a la rodilla: con eso esta raza corre como corre
    q_ = [z for z in F.L if z['g'] == 'quijada']; F.L = [z for z in F.L if z['g'] != 'quijada'] + q_; return F
def _nada(*a, **k): pass
C.cabeza_en = E2.cabeza_en = cabeza_en; C.forma = forma; C.pliegues_cara = C.pliegues_mas = E2.pliegues = _nada
E2.malva = lambda: (tono('K0'), .60)

# ------------------------------------------------------------------------------ las manchas
class Manto:
    """De qué es cada punto del pelaje: 0 base, 1 mancha, 2 claro. Las manchas son óvalos acostados en la piel, en filas corridas."""
    def __init__(s, F, E): s.F, s.E, s.c = F, E, []; s.si = E2.Sitio(F, E)
    def ovalo(s, p, n, d, a, b): p = np.asarray(p, float); n = uni(n); d = uni(np.asarray(d, float) - n*np.dot(d, n)); s.c.append((p, d, np.cross(n, d), n, a, b))
    def cierra(s):
        z = s.c; s.P, s.D, s.L, s.N = (np.array([q[i] for q in z]) for i in range(4)); s.A, s.B = np.array([q[4] for q in z]), np.array([q[5] for q in z]); s.ar = cKDTree(s.P); return s
    def en_mancha(s, P):
        P = np.asarray(P, float); r = np.full(len(P), 9.0); k = min(8, len(s.P)); _, I = s.ar.query(P, k=k)
        for j in range(k): i = I[:, j]; d = P - s.P[i]; r = np.minimum(r, np.sqrt(((d*s.D[i]).sum(1)/s.A[i])**2 + ((d*s.L[i]).sum(1)/s.B[i])**2 + ((d*s.N[i]).sum(1)/.07)**2))
        return r
def rayo_de(F, O, D, g, lejos=.30): return F.rayo(O, D, lejos, lambda P: F.base(P, solo=g))
def en_hueso(F, a, b, t, gr, g, frente=Z):
    """Puntos de la piel de un miembro: t a lo largo de a -> b, gr grados (0 al frente, 90 hacia afuera). Devuelve puntos y normales."""
    t, gr = np.atleast_1d(np.asarray(t, float)), np.atleast_1d(np.asarray(gr, float)); d = uni(b - a); sg = 1 if (a[0] + b[0]) > 0 else -1; fr = uni(frente - d*np.dot(frente, d)); la = uni(np.cross(fr, d)); la = la if la[0]*sg > 0 else -la; O = a + (b - a)*t[:, None]; r = np.radians(gr)[:, None]; P = rayo_de(F, O, fr*np.cos(r) + la*np.sin(r), g); return P, F.grad(P, 2e-3, lambda q: F.base(q, solo=g))
def en_tronco(F, y, gr):
    y, gr = np.atleast_1d(np.asarray(y, float)), np.radians(np.atleast_1d(np.asarray(gr, float))); O = np.stack([0*y, y, 0*y], 1); g = ('tronco', 'cuello'); P = rayo_de(F, O, np.stack([np.sin(gr), 0*gr, np.cos(gr)], 1), g, .42); return P, F.grad(P, 2e-3, lambda q: F.base(q, solo=g))
MIEMBROS = lambda l: (('brazo' + l, 'Brazo' + l, 'Antebrazo' + l), ('brazo' + l, 'Antebrazo' + l, 'Mano' + l), ('pierna' + l, 'Muslo' + l, 'Canilla' + l), ('pierna' + l, 'Canilla' + l, 'Pie' + l))
def manchas(F, E):
    """Dónde va cada una. En filas trabadas, no al azar: al azar parecían suciedad."""
    M = Manto(F, E); az = random.Random(4); k = 1.0 if not S['ella'] else .90
    def tr(y, a, la, lb, incl=0.0):
        p, n = en_tronco(F, y, a); d = V(math.sin(math.radians(incl))*(1 if (a % 360) < 180 else -1), -1, 0); M.ovalo(p[0], n[0], d, la*k, lb*k)
    for y in np.arange(1.500, .74, -.074): tr(y, 180, .052, .021)                                                       # la raya del espinazo, cortada en eslabones
    for j, y in enumerate(np.arange(1.440, .78, -.112)):                                                                 # los costados: dos vueltas trabadas, cada vez más grandes hacia la cadera
        for i, a in enumerate((153, 126, 99, 74)):
            for sg in (1, -1): b = 1.0 + .16*(j > 2); tr(y - (.056 if i % 2 else 0) + az.uniform(-.008, .008), 180 + sg*(180 - a) if False else sg*a, .043*b*(1.0 if i < 3 else .74), .033*b*(1.0 if i < 3 else .74), 18)
    f = np.array(S['cabeza']); O = S['HC'] + V(0, -.005, -.010)
    for a, e0, e1, w0 in ((0, 108, 184, .021), (27, 100, 172, .020), (-27, 100, 172, .020), (54, 92, 160, .018), (-54, 92, 160, .018)):                      # las rayas de la coronilla a la nuca
        for j, e in enumerate(np.arange(e0, e1, 9.0)):
            x, z = math.radians(a), math.radians(e); d = V(math.sin(x), math.sin(z)*math.cos(x), math.cos(z)*math.cos(x)); p = rayo_de(F, O[None], uni(d*f)[None], ('cabeza',), .62); n = F.grad(p, 2e-3, lambda q: F.base(q, solo=('cabeza',))); M.ovalo(p[0], n[0], V(0, math.cos(z), -math.sin(z)), .036, w0*(1.15 if j % 3 else .8))
    for l, sg in (('D', 1), ('I', -1)):
        h, c, w, i_, r, t = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie'))
        def mi(a, b, g, t0, gr, la, lb, u=None): p, n = en_hueso(F, a, b, t0, gr, g); d = uni(b - a); d = d if u is None else np.cross(n[0], d); M.ovalo(p[0], n[0], d, la*k, lb*k)
        for t0, L in ((-.10, (60, 120, 180)), (.16, (30, 90, 150, 210)), (.42, (0, 60, 120, 180))): [mi(h, c, 'brazo' + l, t0, g, .040, .031) for g in L]
        for t0, L in ((-.04, (55, 100, 145, 190)), (.18, (20, 75, 125, 175, 225)), (.42, (45, 95, 145, 195)), (.68, (10, 60, 115, 170, 225))): [mi(i_, r, 'pierna' + l, t0, g, .052, .040) for g in L]
        for a, b, g, ts in ((h, c, 'brazo' + l, (.74,)), (c, w, 'brazo' + l, (.10, .36, .62)), (r, t, 'pierna' + l, (.14, .40, .66)), (i_, r, 'pierna' + l, (.94,))):                                                              # las barras: medias vueltas que no cierran por dentro
            for j, t0 in enumerate(ts): [mi(a, b, g, t0 + .05*math.cos(math.radians(q - 90)), q, .044, .0205, 1) for q in range(-20, 221, 24)]
    return M.cierra()
def claro(P, N, g):
    """Lo claro de la raza: pechera, panza, mentón, bigoteras, manos y pies, y por dentro de brazos y piernas."""
    P, N, g = np.asarray(P, float), np.asarray(N, float), np.asarray(g); r = np.zeros(len(P), bool); f = np.array(S['cabeza']); q = (P - S['HC'])/f; an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); y = P[:, 1]
    r |= np.isin(g, ('tronco', 'cuello')) & (an < np.interp(y, (.76, .95, 1.15, 1.36, 1.50), (26, 40, 46, 50, 62)))
    ca = np.isin(g, ('cabeza', 'quijada')); r |= ca & (((q[:, 1] < -.050) & (q[:, 2] > .05)) | (q[:, 1] < -.165) & (q[:, 2] > -.10) | ((np.abs(q[:, 0]) < .098) & (q[:, 1] < -.028) & (q[:, 2] > .24)))
    for l, sg in (('D', 1), ('I', -1)):
        W, C_, K_, R_ = (S[z]*V(sg, 1, 1) for z in ('MUNECA', 'CODO', 'TOBILLO', 'RODILLA')); r |= (g == 'brazo' + l) & (((P - W) @ uni(W - C_)) > -.045); r |= (g == 'pierna' + l) & (((P - K_) @ uni(K_ - R_)) > -.045); r |= (g == 'pierna' + l) & (N[:, 0]*sg < -.55); r |= (g == 'brazo' + l) & (N[:, 0]*sg < -.72) & (N[:, 2] > -.3)
    return r
def lomo(P, N): return np.clip(.5 - .62*N[:, 2], 0, 1)
def color(tipo, u, k):
    """tipo: 0 base, 1 mancha, 2 claro; u: de la raíz (0) a la punta (1); k: sombra propia."""
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3'))
    return {0: mz(mz(K3, K2, .5), mz(K2, K1, k), u), 1: mz(Q3, mz(Q2, Q1, k), u), 2: mz(mz(K2, K1, .6), K0, u*.6 + .4*k)}[tipo]
def pinta(E, P, N, cav, g):
    """La piel de abajo lleva el mismo dibujo que el pelo: así los huecos no se notan, y en la cara se pinta derecho."""
    M = S['manto']; e = M.en_mancha(P); cl = claro(P, N, g); k = np.clip(.56 + .24*N[:, 1] + .14*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); lo = lomo(P, N); ca = np.isin(g, ('cabeza', 'quijada')); o = np.zeros((len(P), 3)); f = np.array(S['cabeza']); q = (P - S['HC'])/f
    for i in range(len(P)):
        t = 2 if cl[i] else 1 if e[i] < 1 and not (ca[i] and q[i, 2] > .02) else 0; c = color(t, .55 + .25*k[i], k[i])
        if t == 0: c = mz(c, tono('K3'), .30*lo[i])
        if ca[i] and t == 0: c = mz(c, tono('K1'), .35*float(suave((q[i, 2] - .02)/.2)))
        o[i] = c
    return o
E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = [tono(q) for q in ('K4', 'K3', 'K2', 'K1', 'K0')]; k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
G.rampa = _rampa
G.piel = lambda c, n, mas=0.0, mancha=1.0: _rampa(.66 + .20*n[1] + .07*n[2] + mas)

# ------------------------------------------------------------------------------ el pelo corto
def mechoncitos(m, F, P, N, D, L, w, tipo, az, g=None, mat='Pelaje', ranura=None, alto=1.0, oscuro=None, solo=None, levanta=0.0):
    """Mechones pegados: P raíz, N afuera, D hacia dónde corre el pelo, L largo, w medio ancho, tipo el color de cada uno. Seis caras por mechón: dos lados y la punta, con quilla.
    Se acuestan sobre la forma de verdad (F) y van por encima de la fila siguiente."""
    n = len(P)
    if not n: return
    L, w = np.broadcast_to(np.asarray(L, float), n), np.broadcast_to(np.asarray(w, float), n); D = D - N*(D*N).sum(1)[:, None]; D /= np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True)); T = np.cross(N, D); us = (0.0, .34, .70, 1.0); an = (.62, 1.0, .74, 0.0); bo = np.array((-.004, .0045, .0085, .012))*alto; qu = np.array((.004, .0150, .0165, .013))*alto; f = (lambda q: F.base(q, solo=solo)) if solo else F.base
    Q = P[:, None] + D[:, None]*(L[:, None]*np.array(us)[None])[..., None]; q, nn = F.acerca(Q.reshape(-1, 3), 2, f); q, nn = q.reshape(n, 4, 3), nn.reshape(n, 4, 3); nn[:, 0] = N; sube = np.array(us)**1.4*levanta
    lat = T[:, None]*(w[:, None]*np.array(an)[None])[..., None]; I, R_, K_ = q - lat + nn*(bo[None, :, None] + sube[None, :, None]), q + lat + nn*(bo[None, :, None] + sube[None, :, None]), q + nn*(qu[None, :, None] + sube[None, :, None])
    for i in range(n):
        k = az.uniform(.15, .95); j = 1 + az.uniform(-.05, .05); mt = mat if ranura is None or not ranura[i] else f'{mat}|{ranura[i]}'; m.mats.setdefault(mt, m.mats[mat]); os_ = 0 if oscuro is None else oscuro[i]
        for a in range(3):
            c = color(int(tipo[i]), (.10, .58, 1.0)[a], k)
            if os_ and tipo[i] == 0: c = mz(c, tono('K3'), .42*os_)
            for x, y, lz in ((I, K_, 1.03), (K_, R_, .95)):
                p = np.array([x[i, a], y[i, a], y[i, a + 1], x[i, a + 1]]) if a < 2 else np.array([x[i, a], y[i, a], q[i, 3] + nn[i, 3]*(bo[3] + sube[3])]); no = m._normal(p); l = np.linalg.norm(no)
                if l < 1e-12: continue
                no = no/l
                if no @ N[i] < 0: p, no = p[::-1], -no
                m.cara(p, no, np.clip(c*j*lz, 0, 1), mt)
def _ropa(P, g): return C._ropa_encima(P, g)
def pelaje(m, F, E, fino=1.0):
    """Todo el cuerpo, en filas: el tronco de arriba abajo, los miembros hacia las manos y los pies, y la cabeza de la nariz a la nuca. fino: separación entre filas (1 = cerca)."""
    M = S['manto']; az = random.Random(12); m.pieza('Corto', (0, 0, 0), G.NOMBRE); ab = V(0, -1, 0); pa = .043*fino; tt = ('tronco', 'cuello')
    def pone(P, N, D, g, L, w, sin=None, **k):
        g = np.array([g]*len(P)) if isinstance(g, str) else g; cl = claro(P, N, g); t = np.where(cl, 2, np.where(M.en_mancha(P + uniN(D, N)*L*.35) < 1, 1, 0)); z = np.ones(len(P), bool) if sin is None else ~sin; L = np.asarray(L)*np.array([az.uniform(.90, 1.10) for _ in P]); D = D + np.cross(N, uniN(D, N))*np.array([az.uniform(-.16, .16) for _ in P])[:, None]; r = _ropa(P, g)
        mechoncitos(m, F, P[z], N[z], D[z], L[z], w, t[z], az, ranura=list(r[z]), oscuro=lomo(P, N)[z], **k)
    # el tronco
    ys = np.arange(1.680, .730, -pa)
    for j, y in enumerate(ys):
        P0, _ = en_tronco(F, y, np.arange(0, 360, 30)); r = float(np.linalg.norm(P0[:, [0, 2]], axis=1).mean()); n = max(12, int(2*math.pi*r/(pa*1.02))); P, N = en_tronco(F, np.full(n, y), 360*(np.arange(n) + .5*(j % 2))/n); si = np.min([F.base(P, solo=(q + l,)) for q in ('brazo', 'pierna') for l in 'DI'], 0) < -.004; ca = F.base(P, solo=('cabeza', 'quijada')) < -.010; pone(P, N, np.tile(ab, (n, 1)) + V(0, 0, -.10)*(P[:, 2:3] > 0), 'tronco', pa*1.95, pa*.62, si | ca)
    # brazos y piernas
    for l, sg in (('D', 1), ('I', -1)):
        for g, a, b in MIEMBROS(l):
            A, B = E.pos[a], E.pos[b]; L_ = float(np.linalg.norm(B - A)); t0, t1 = {'B': (-.30, .98), 'A': (.02, .97), 'M': (-.12, .98), 'C': (.02, .95)}[a[0]]; ts = np.arange(t0*L_, t1*L_, pa)/L_
            for j, t in enumerate(ts):
                P0, _ = en_hueso(F, A, B, np.full(12, t), np.arange(0, 360, 30), g); r = float(np.linalg.norm(P0 - (A + (B - A)*t), axis=1).mean()); n = max(8, int(2*math.pi*r/(pa*1.02))); P, N = en_hueso(F, A, B, np.full(n, t), 360*(np.arange(n) + .5*(j % 2))/n, g); si = F.base(P, solo=tt) < -.004
                if a[0] == 'M': si |= F.base(P, solo=('piernaI' if l == 'D' else 'piernaD',)) < .002
                pone(P, N, np.tile(uni(B - A), (n, 1)) + V(0, 0, -.25), g, pa*1.95, pa*.62, si)
    # la cabeza: filas que nacen en la frente y los pómulos y corren hacia la nuca; la cara queda pintada
    f = np.array(S['cabeza']); O = S['HC'] + V(0, -.005, -.010); ph = pa*.92; g = ('cabeza', 'cuello')
    for j, th in enumerate(np.arange(32, 176, ph/.33*57.3)):                                                             # th: ángulo desde la nariz
        n = max(6, int(2*math.pi*math.sin(math.radians(th))*.33/(ph*1.02))); fi = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; a = math.radians(th); D0 = np.stack([np.cos(fi)*math.sin(a), np.sin(fi)*math.sin(a), np.full(n, math.cos(a))], 1); P = rayo_de(F, np.tile(O, (n, 1)), D0*f/np.linalg.norm(D0*f, axis=1, keepdims=True), ('cabeza',), .62); N = F.grad(P, 2e-3, lambda q: F.base(q, solo=('cabeza',))); q = (P - S['HC'])/f
        D = N*(-N[:, 2:3]) + V(0, 0, 1); D = -D + V(0, -.35, 0); si = (F.base(P, solo=('cuello', 'tronco')) < -.002) | ((q[:, 2] > .115) & (q[:, 1] < .165)) | ((q[:, 1] < -.10) & (q[:, 2] > -.02)) | ((q[:, 2] > .02) & (np.abs(q[:, 0]) < .21) & (q[:, 1] < .15) & (q[:, 1] > -.12))
        for s_ in (1, -1): c = (P - h_(s_*.188, .180, -.030))/f; si |= (np.abs(c[:, 0]*.9 + c[:, 1]*.4*s_) < .115) & (np.abs(c[:, 2]) < .050) & (c[:, 1] > -.06)
        pone(P, N, D, 'cabeza', ph*2.0, ph*.62, si)
    C.de_piel(m, 'Corto')
def uniN(D, N): D = D - N*(D*N).sum(1)[:, None]; return D/np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True))

# ------------------------------------------------------------------------------ mechones que sobresalen
def _guedeja(m, p, d0, d1, n, L, w, g, c0, c1, mat='Pelaje'): G.E.guedeja(m, p, d0, d1, n, L, w, g, c0, c1, mat=mat, ese=.12, perfil=((0, .6), (.35, 1), (.72, .62), (1, 0)))
def pelusas(m, F, E):
    """El jopo, que es una forma para elegir. Las patillas están en mau_pelo.mejillas."""
    az = random.Random(6); K0, K1, K2, K3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3')); el = not S['ella']; k = 1.0 if el else .86; f = np.array(S['cabeza']); mt = lambda r: (m.mats.setdefault('Pelaje|' + r, m.mats['Pelaje']), 'Pelaje|' + r)[1]
    m.pieza('Jopo', h_(0, .235, .04), 'Cabeza'); Q3, Q1 = tono('Q3'), tono('Q1')                                         # el jopo: una cresta que nace en la frente y se va para atrás
    for j in range(8):
        for i in (-1, 0, 1):
            e = 66 + 13*j; az_ = i*(12 - .6*j) + (6 if j % 2 else 0); a, b = math.radians(az_), math.radians(e); d = V(math.sin(a)*math.cos(b) if e < 90 else math.sin(a)*.4, math.sin(b), math.cos(b)); P = rayo_de(F, (S['HC'] + V(0, .02, -.01))[None], (d/np.linalg.norm(d))[None], ('cabeza',), .6)[0]; n = F.grad(P[None], 2e-3, F.base)[0]; at = uni(V(i*.22, .30, -1)); L = (.130, .165, .190, .200, .190, .170, .140, .110)[j]*k
            _guedeja(m, P - n*.012, uni(n*1.1 + at*.4), at, n, L, .034*k, .016, Q3 if i == 0 else K3, Q1 if i == 0 else K1, mt('var_jopo'))

# ------------------------------------------------------------------------------ las orejas, enteras o con un mordisco
def oreja(m, sg):
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; b = h_(sg*.180, .150, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*(.40 if not ella else .34), 1, -.08)); N = V(sg*.36, .02, 1); N = uni(N - U*np.dot(N, U)); W_ = np.cross(U, N)*sg; H_ = .365*S['oreja']; kw = 1.0 if not ella else .95; K0, K1, K2, K3, K4, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'Q2', 'Q3')); az = random.Random(3)
    fo = ((-.22, .128), (-.06, .148), (.08, .156), (.24, .150), (.42, .129), (.60, .099), (.76, .066), (.89, .036), (1.0, .010)); an = lambda t: kw*float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); xs = np.linspace(-1, 1, 19); ts = np.concatenate([np.linspace(-.22, .82, 17), (.89, .95, 1.0)])
    muerde = lambda t, x: max(0.0, .30 - math.hypot((t - .60)/.62, (x*sg - 1.02)/1.35)) if sg < 0 else 0.0                  # el mordisco, en la oreja derecha
    def hacer(mordida, ran):
        k_ = lambda t, x: x*(1 - 1.55*muerde(t, x)) if mordida else x
        def pt(t, x, k=0.0): w = an(t); xx = k_(t, x); ho = (.082*abs(x)**2.2 - .050)*min(1, w/.08); return b + U*H_*t + W_*(w*xx + .030*t*t) + N*(ho + k - .055*t*t)
        gr = lambda t, x: (.050*max(0, 1 - max(0, t))**1.3 + .010)*(1 - x*x)**.7 + .004; at = [[pt(t, x, -gr(t, x)) for x in xs] for t in ts]; de = [[pt(t, x*.90, .004) for x in xs] for t in ts]; ce = b + U*H_*.4 + N*.3; r0, r1, r2 = rgb('#ffc4ae'), rgb('#ee8f86'), rgb('#b4525c'); mt = lambda q: q if not ran else (m.mats.setdefault(q + '|' + ran, m.mats[q]), q + '|' + ran)[1]
        pa = lambda q, n, u, v: mz(mz(_rampa(.52 + .2*n[1]), K3, .30), Q2, suave((u - .72)/.12)*.85) if False else mz(mz(mz(_rampa(.52 + .2*n[1]), K3, .30), Q2, suave((u - .72)/.12)*.85), K0, .85*suave((1.0 - math.hypot((u - .40)/.26, (2*v - 1)/.55))/.35))                                                 # por detrás, la mancha clara de los gatos salvajes
        malla(m, at, pa, mt('Pelaje'), ref=lambda p: p - ce, jit=.03); malla(m, de, lambda q, n, u, v: mz(mz(r2, r1, suave(u/.35)), r0, suave((u - .2)/.6)*(.35 + .65*abs(2*v - 1)**1.3)), mt('OrejaLuz'), ref=lambda p: ce - p, jit=.025)
        ca = [(t, -1) for t in np.linspace(-.10, .99, 18)] + [(t, 1) for t in np.linspace(.99, -.10, 18)]; m.tubo([pt(t, x*.985, .002) for t, x in ca], [.0170*(1 - .35*max(0, t)) for t, _ in ca], lambda u, k, c, n: mz(K2, K0, min(1, max(0, .5 + .45*n[1] + .2*n[2]))) if abs(u - .5) > .085 else Q2, mt('Pelaje'), n=7, jit=.02)
        for t0, x0, L in ((-.06, -.62, .150), (.02, -.74, .165), (.12, -.80, .150), (.24, -.82, .120), (-.08, .55, .110), (.02, .66, .120), (.13, .72, .105)): x0 = x0*sg*-1; _guedeja(m, pt(t0, x0, .006), uni(U*.75 - W_*x0*.9 + N*.55), uni(U - W_*x0*.35 + N*.10), N, L, .021, .010, K2, K0, mt('Pelaje'))          # la pelusa de adentro
    hacer(False, 'var_entera' if sg < 0 else '')
    def borde(t, x, k): w = an(t); ho = (.082*abs(x)**2.2 - .050)*min(1, w/.08); return b + U*H_*t + W_*(w*x + .030*t*t) + N*(ho + k - .055*t*t)
    S['borde_' + l] = (borde, U, N, W_)
    if sg < 0: hacer(True, 'var_mordida')
    return b

# ------------------------------------------------------------------------------ la cara
def ceja(m, sg):
    """Sin cejas de verdad: una mancha clara sobre cada ojo que, al fruncirse, dice todo. Encima, la raya de la M."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; m.pieza('Ceja' + l, G.en_cara(m, sg*31, 42)[0], 'Cabeza'); L = [(9, 24), (15, 33), (26, 41), (40, 44), (55, 38), (64, 29)] if not ella else [(11, 31), (19, 41), (31, 46), (45, 46), (58, 38)]; w, h = (.036, .024) if not ella else (.026, .017); P = [(p + n*.005, n) for p, n in (G.en_cara(m, sg*a, e) for a, e in linea(L, n=6))]; N = len(P); se = []; K0, K1, K2, Q3, Q1 = (tono(q) for q in ('K0', 'K1', 'K2', 'Q3', 'Q1'))
    for i, (p, n) in enumerate(P):
        d = uni(P[min(i + 1, N - 1)][0] - P[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); s = s if s[1] < 0 else -s; u = i/(N - 1); f = max(.04, min(1, .55 + u*2.6)*(1 - u)**.62*1.25); se.append(np.array([p - s*w*.95*f - n*.010] + [p + s*w*math.cos(a)*-.92*f + n*h*math.sin(a)*f for a in np.radians((22, 50, 80, 110, 140, 165))] + [p + s*w*.86*f - n*.010]))
    m.loft(se, lambda u, k, c, n: mz(Q3, Q1, min(1, max(0, .35 + .5*n[1]))) if k != 3 and k != 2 else mz(Q1, tono('Q0'), min(1, max(0, .5 + .5*n[1]))), 'Pelaje', jit=.03)
def dibujos_cara(m, F, E):
    """La M de la raza, el escarabajo entre las orejas y el delineado: una raya que sale del ojo y otra que sube por el pómulo."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .86; col = (tono('Q3'), tono('Q1')); tz = E2._trazo; T = lambda L, w, pf, K=22, mt='Pelaje': E2.tinta(m, F, si.cara(tz(L, K)), w*k, pf, col, .0056 if L[0][1] < 71 else .0190, mt); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.6; lu = lambda u: math.sin(math.pi*min(1, max(0, .04 + .92*u)))**.7
    for sg in (1, -1):
        T([(sg*58, 6), (sg*70, 1), (sg*84, -8), (sg*97, -22), (sg*106, -38)], .0230, cu, 26); T([(sg*46, -26), (sg*58, -27), (sg*72, -32), (sg*84, -44)], .0170, cu, 22); T([(sg*66, -52), (sg*78, -56), (sg*92, -62)], .0130, cu, 16)
        T([(sg*7, 33), (sg*9, 44), (sg*15, 58), (sg*20, 70)], .0150, lu, 18); T([(sg*22, 48), (sg*25, 58), (sg*31, 70), (sg*36, 80)], .0170, lu, 20)
    T([(0, 52), (0, 60), (0, 68)], .0110, lu, 12)
    pass
    for c in m.piezas['Marcas']['caras']:
        q = c[0].mean(0)
        if q[1] > S['HC'][1] + .22 and q[2] < S['HC'][2] + .06: c[3] = 'Pelaje|sin_casco'
    m.mats.setdefault('Pelaje|sin_casco', m.mats['Pelaje']); C.de_piel(m, 'Marcas', True)
def cicatriz(m, F, E):
    """Forma para elegir: un tajo viejo que cruza la ceja derecha y sigue en la mejilla, sin pelo."""
    si = E2.Sitio(F, E); m.pieza('Tajo', (0, 0, 0), G.NOMBRE); m.mats.setdefault('Pelaje|var_cicatriz', m.mats['Pelaje']); a, b = rgb('#f3a49b'), rgb('#ffd9cc'); lu = lambda u: math.sin(math.pi*min(1, max(0, .03 + .94*u)))**.6
    for L in ([(-22, 58), (-28, 48), (-33, 38)], [(-46, -20), (-52, -30), (-57, -42)]): E2.tinta(m, F, si.cara(E2._trazo(L, 16)), .0135, lu, (a, b), .0150 if L[0][1] > 0 else .0085, 'Pelaje|var_cicatriz')
    C.de_piel(m, 'Tajo', True)

def bigotes(m):
    """Cuatro largos por lado, tensos, que caen apenas; y dos sobre cada ojo."""
    m.en('Cabeza'); ella = S['ella']; bl = G.BLANCO
    for sg in (1, -1):
        for x, y, a, L, cae, r in ((.100, -.074, .30, .33, .30, .0058), (.104, -.090, .10, .39, .26, .0064), (.098, -.106, -.12, .37, .24, .0060), (.088, -.122, -.36, .29, .20, .0052)):
            p, n = G.recta(m, sg*x, y); L = L*(1.0 if not ella else .94); m.tubo([p + V(sg*L*t, L*(a*t - cae*t*t + (.16*t**3 if ella else 0)), -.30*L*t*t) for t in np.linspace(0, 1, 10)], [r*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 10)], bl, 'Piel', n=5, jit=0)
        for az, el, L in ((25, 50, .18), (33, 49, .13)): p, n = G.en_cara(m, sg*az, el); m.tubo([p + n*.008 + V(sg*L*.60*t, L*(.95*t - .30*t*t), L*.38*t - L*.5*t*t) for t in np.linspace(0, 1, 8)], [.0044*(1 - t)**.6 + .0006 for t in np.linspace(0, 1, 8)], bl, 'Piel', n=5, jit=0)
E2.bigotes = bigotes

# ------------------------------------------------------------------------------ la cola: anillada, de punta oscura
def radio_cola(u): return (1.0 if not S['ella'] else .90)*float(np.interp(u, (0, .05, .14, .35, .65, .88, 1), (.100, .088, .076, .072, .070, .064, .044)))
ANILLOS = ((.13, .020), (.235, .023), (.345, .025), (.455, .026), (.565, .026), (.675, .026), (.785, .027))
def cola(m, fino=1.0):
    f = C.curva_cola(); nc = C.N_COLA; K = 90; X_ = [f(i/K) for i in range(K + 1)]; N = Z; M = []; pa = 'Cadera'; az = random.Random(9)
    for i in range(nc): pa = m.pieza(f'Cola{i}', C.JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    tipo = lambda u: 1 if u > .885 or min(abs(u - a) - w for a, w in ANILLOS) < 0 else 0; m.loft([ovalo(M[i][0], M[i][2], M[i][3], radio_cola(i/K)*.94, radio_cola(i/K)*.94, n=14, p=2.05, fase=.5) for i in range(K + 1)], lambda u, j, c, n: color(tipo(u), .4, .4 + .3*n[1]), 'Pelaje', jit=.02)
    def sitio(u): x = min(K - 1e-6, max(0, u*K)); i = int(x); a = x - i; return tuple(mz(M[i][q], M[i + 1][q], a) for q in range(4))
    LT = float(sum(np.linalg.norm(b - a) for a, b in zip(X_[:-1], X_[1:]))); paso = .046*fino; us = np.arange(.0, 1.0, paso/LT)
    col = mau_pelo.tonos(); esp = .0560
    def filas(alza, largo, pieza):
        """El plumero: vueltas de mechones con anillos oscuros, como la del Maine Coon y más delgado. alza: cuánto se paran (el susto)."""
        for j, u in enumerate(np.arange(.012, .985, esp/LT)):
            x, d, Sx, N_ = sitio(u); r = radio_cola(u); w = .036*float(np.interp(u, (0, .2, 1), (.85, 1, 1))); n = max(8, int(round(2*math.pi*r/(w*1.55)))); t = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; e = Sx[None]*np.cos(t)[:, None] + N_[None]*np.sin(t)[:, None]; o = tipo(min(1, u + .062)); L = float(np.interp(u, (0, .2, .5, .85, 1), (.090, .130, .150, .150, .125)))*largo
            mau_pelo.matas(m, pieza(u), x[None] + e*r*.92, e, np.tile(d, (n, 1)), L, w, [1 if o else 2 if q[1] < -.5 else 0 for q in e], az, col, abre=.85 + alza*1.5, cae=.34 + alza*1.2, g=.48)
    m.pieza('PeloCola', (0, 0, 0), G.NOMBRE); filas(0.0, 1.0, lambda u: 'PeloCola')
    x, d, Sx, N_ = M[-1]; Q3, Q1, Q2 = tono('Q3'), tono('Q1'), tono('Q2')
    for nombre, abre, lar in (('Pincel', 1.0, 1.0), ('PincelE', 2.4, 1.25)):                                              # la punta: roma, casi negra
        m.pieza(nombre, C.JUNTAS[-1] - d*.03, f'Cola{nc - 1}', 1.0 if abre == 1 else .002)
        for j, (n_, ab, L_, w) in enumerate(((9, .60, .105, .034), (7, .34, .135, .034), (4, .10, .150, .032))):
            for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.040 - .014*j) + e*.020, uni(d + e*ab*1.4*abre), uni(d - e*ab*(.45 if abre == 1 else -.5)), e, L_*lar*az.uniform(.92, 1.08), w, w*.5, Q3, mz(Q2, Q1, .35), mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .70), (1, 0)))
    for i in range(nc): m.pieza(f'ColaE{i}', C.JUNTAS[i], f'Cola{i}', .002)                                              # la cola del susto: los mismos pelos, parados
    filas(.85, 1.12, lambda u: f'ColaE{min(nc - 1, int(u*nc))}')
    ar = cKDTree(np.array(X_)); U = np.arange(K + 1)/K
    def pesos(P):
        u = U[ar.query(P)[1]]*nc; W = np.zeros((len(P), nc)); i = np.clip(np.floor(u).astype(int), 0, nc - 1); t = u - i; n = np.arange(len(P)); a = np.where((t < .5) & (i > 0), .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < nc - 1), .5*sm((t - .5)/.5), 0.0); W[n, i] = 1 - a - b; W[n, np.maximum(0, i - 1)] += a; W[n, np.minimum(nc - 1, i + 1)] += b; return [f'Cola{k}' for k in range(nc)], W
    m.blandas['PielCola'] = pesos; R = [q for q in mau_pelo.REG if q['pz'] == 'PeloCola']; a2 = cKDTree(np.concatenate([q['V'] for q in R])); de = np.repeat(np.arange(len(R)), [len(q['V']) for q in R]); Bc, Wc = pesos(np.array([q['raiz'] for q in R])); m.blandas['PeloCola'] = lambda X_: (Bc, Wc[de[a2.query(X_)[1]]])
    mau_pelo.REG[:] = [q for q in mau_pelo.REG if q['pz'] not in ('PeloCola',) and not q['pz'].startswith('ColaE')]

# ------------------------------------------------------------------------------ todo el cuerpo
def manos_y_patas(m):
    """Guantes y calcetines claros, con las almohadillas rosadas y las garras de marfil."""
    K0, K1, K2, K3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3'))
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                a, b, cl = float(np.max(q[2])), float(np.min(q[2])), float(np.mean(q[2]))
                if q[2][1] < .60*a and q[2][0] > .7: continue
                n_ = q[1]; q[2] = np.clip(mz(mz(K3, K2, .8), K0, min(1, max(0, .62 + .32*n_[1] + .10*n_[2] + (cl - .75)*.5))), 0, 1); q[3] = 'Pelaje'
def cuerpo(m, h=.0135, hc=.0095, fino=1.0):
    mau_pelo.TODOS.clear(); G.EJES_MANO.clear(); G.EJE_OJO.clear(); C.EJE_COM.clear(); S['masa'] = E2.Cabeza(); E2.esqueleto(m); manos_y_patas(m)
    for a, b, p in C.MEDIOS: [m.pieza(a + l, m.piezas[b + l]['pivote'].copy(), p + l if p != 'Cadera' else p) for l in 'DI']
    F0 = forma().pose(None); S['F0'] = F0; E0 = C.Postura0(m); S['manto'] = manchas(forma().pose(E0), E0)
    C.boca(m); G.nariz(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (C.ojo, ceja) for s in (1, -1)]; C.pliega_ceja(m); C.bigotes(m); R = C.piel(m, h, hc); cola(m, fino); mau_pelo.mechones(m, R, E0); pelusas(m, R, E0); dibujos_cara(m, R, E0); cicatriz(m, R, E0); return R
