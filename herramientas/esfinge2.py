"""El Esfinge mago, segundo diseño: el cuerpo de él y de ella. Usa las poses, los ojos y las ayudas del primero (esfinge.py), que queda igual.

Lo nuevo: la piel es una sola escultura (escultura_malla.py) con anatomía de gato esfinge y pliegues de verdad, puesta ya en la postura; cabeza, manos y patas más
grandes, como los Maine Coon; y las marcas de tinta de su propia piel, que es lo que él tiene en vez de pelaje.

    python3 esfinge2_boceto/arma.py 60 el-quieto ella-quieto
"""
import math, random, sys
import numpy as np
import esfinge as G
from prismas import *
from escultura_malla import Forma
from escultura import ruido
from gallo_espartano import gau
from placas import linea
from raton_ladron import bola, disco, tela, aro
X, Y, Z, S = G.X, G.Y, G.Z, G.S
GESTO = G.GESTO
def tonos(letra, *h):
    for i, c in enumerate(h): v = rgb(c); globals()[f'{letra}{i}'] = v; setattr(G, f'{letra}{i}', v)

_sexo = G.sexo
def sexo(q):
    """Las medidas del segundo diseño: cabeza un tercio del cuerpo, hombros anchos, brazos y patas con carne."""
    _sexo(q); ella = S['ella']
    if not ella:
        tonos('K', '#ffe3d2', '#fcc4ae', '#eda193', '#c97476', '#8b465c', '#4a2336'); tonos('Q', '#8f70bd', '#603d92', '#40286c', '#23143f')
        S.update(HC=V(0, 1.800, .090), HOMBRO=V(.318, 1.300, -.005), CODO=V(.520, 1.055, -.055), MUNECA=V(.650, .815, .075), INGLE=V(.150, .775, -.010), RODILLA=V(.196, .470, .060), TOBILLO=V(.212, .160, -.035), PLANTA=V(.216, .045, .115), brazo=1.18, cabeza=(1.20, 1.17, 1.15), oreja=1.10, ojo=1.22, an=1.0, mano=1.20, pata=1.16)
    else:
        tonos('K', '#fff0e6', '#ffd2c4', '#f3ac9f', '#d57d89', '#994d6c', '#5a2944'); tonos('Q', '#d982c4', '#a84a98', '#74306e', '#3d163c')
        S.update(HC=V(0, 1.795, .090), HOMBRO=V(.272, 1.300, -.005), CODO=V(.460, 1.050, -.055), MUNECA=V(.590, .815, .075), INGLE=V(.146, .775, -.010), RODILLA=V(.186, .472, .060), TOBILLO=V(.198, .160, -.035), PLANTA=V(.202, .045, .115), brazo=1.0, cabeza=(1.14, 1.13, 1.12), oreja=1.16, ojo=1.30, an=.86, mano=1.08, pata=1.04)
G.sexo = sexo

# ------------------------------------------------------------------------------ la forma
def cabeza_en(F, k0=.0):
    """El cráneo: cuña de pómulos altos, ceño marcado, bigoteras gordas y mentón."""
    c = S['HC']; f = np.array(S['cabeza']); e = lambda x, y, z, a, b, d, k: F.elip('Cabeza', c + np.array((x, y, z))*f, np.array((a, b, d))*f, k, g='cabeza'); w = lambda a, b, ra, rb, k: F.cono('Cabeza', c + np.array(a)*f, c + np.array(b)*f, ra, rb, k, g='cabeza'); ella = S['ella']
    e(0, .045, -.045, .285, .232, .258, k0); e(0, .070, .085, .232, .172, .190, .10)
    for sg in (1, -1):
        e(sg*.196, -.026, .100, .112, .074, .116, .075); e(sg*.132, -.112, .050, .112, .078, .135, .08)                    # pómulo y quijada
        e(sg*.105, .150, .165, .095, .040, .070, .05)                                                                       # el hueso del ceño
    w((0, .085, .215), (0, -.018, .325), .078, .060, .06); e(0, -.108, .200, .112, .072, .115, .07)
    for sg in (1, -1): e(sg*.060, -.090, .306, .078, .058, .072, .030)
    e(0, -.166, .268, .058, .042, .058, .030)
def forma():
    """Todo el cuerpo en reposo, cada masa en su hueso."""
    F = Forma(); el = not S['ella']; an = S['an']; H, C, W, I_, R_, K_ = (S[q] for q in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); b = S['brazo']; T = lambda c, r, k=.06, h='Torso', **q: F.elip(h, c, r, k, g='tronco', **q)
    if el:
        T((0, 1.185, .000), (.268, .215, .205)); T((0, .985, .030), (.222, .190, .205), .09); T((0, .800, -.022), (.232, .140, .206), .10, 'Cadera'); T((0, 1.330, -.015), (.215, .110, .165), .08)
        for sg in (1, -1): T((sg*.112, 1.255, .095), (.128, .085, .092), .05); T((sg*.135, 1.255, -.135), (.095, .130, .062), .05); F.cono('Torso', (0, 1.470, -.020), (sg*.250, 1.345, -.020), .085, .072, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.640, .050), .162, .150, .07, 'Cabeza', g='cuello')
    else:
        T((0, 1.200, .000), (.214, .200, .180)); T((0, 1.010, .025), (.186, .190, .178), .09); T((0, .805, -.018), (.218, .145, .196), .11, 'Cadera'); T((0, 1.330, -.010), (.172, .095, .140), .08)
        for sg in (1, -1): T((sg*.095, 1.245, .075), (.105, .080, .082), .05); T((sg*.105, 1.255, -.115), (.078, .115, .052), .05); F.cono('Torso', (0, 1.455, -.015), (sg*.210, 1.340, -.015), .068, .060, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.640, .050), .122, .116, .07, 'Cabeza', g='cuello')
    cabeza_en(F, .045)
    for l, sg in (('D', 1), ('I', -1)):
        h, c, w, i, r, k = (q*V(sg, 1, 1) for q in (H, C, W, I_, R_, K_)); u = uni(c - h); v = uni(w - c); g = 'brazo' + l; q = 1.0 if el else .90
        F.elip('Brazo' + l, h + V(sg*.012, -.010, 0), V(.118, .125, .120)*(1.0 if el else .84), .075, g=g); F.cono('Brazo' + l, h, c, .096*b*.92, .070*b, .05, g=g); F.elip('Brazo' + l, h + (c - h)*.50 + Z*.030, V(.070, .105, .070)*b, .04, g=g); F.elip('Brazo' + l, h + (c - h)*.45 - Z*.036, V(.066, .110, .066)*b, .04, g=g)
        F.elip('Antebrazo' + l, c - Z*.022, V(.064, .062, .062)*b, .04, g=g); F.cono('Antebrazo' + l, c, w + v*.02, .070*b, .056*b, .04, g=g); F.elip('Antebrazo' + l, c + (w - c)*.30 + X*sg*.010, V(.080, .098, .080)*b*.98, .04, g=g)
        g = 'pierna' + l; F.elip('Muslo' + l, i + (r - i)*.26 + V(sg*.032, 0, .022), V(.146, .185, .150)*q, .11, g=g); F.cono('Muslo' + l, i, r, .138*q, .094*q, .06, g=g); F.elip('Muslo' + l, i + (r - i)*.62 + Z*.036, V(.092, .120, .080)*q, .05, g=g)
        F.elip('Canilla' + l, r + Z*.016, V(.090, .078, .082)*q, .04, g=g); F.cono('Canilla' + l, r, k + V(0, -.01, 0), .086*q, .070*q, .05, g=g); F.elip('Canilla' + l, r + (k - r)*.36 - Z*.040, V(.080, .110, .074)*q, .05, g=g)
    return F

class Cabeza:
    """La cabeza en reposo, para pegarle ojos, nariz, boca y ropa tirando rayos."""
    def __init__(s): s.F = Forma(); cabeza_en(s.F); s.F.pose(None)
    def __call__(s, p): return s.F.base(np.asarray(p, float))
    def rayo(s, O, D, lejos=.9, sube=0.0): return s.F.rayo(O, D, lejos, lambda q: s.F.base(q) - sube)
    def normal(s, P, e=2e-3): return s.F.grad(P, e, s.F.base)
G.cabeza_masa = lambda: Cabeza()

# ------------------------------------------------------------------------------ los pliegues
def pliegues(F, E):
    """Los rollos de piel, donde los tiene un esfinge: en cascada del cuello al pecho, en las axilas, la cintura, los codos, las rodillas y las muñecas, como medias caídas."""
    k = 1.0 if not S['ella'] else .66; mu = E.mundo; B = F.base; gr = lambda P: F.grad(P, f=B); ab = V(0, -1, 0)
    def tr(h, y, z=0.0): return lambda a, dy=0.0: (mu(h, V(0, y + dy, z)), E.W[h] @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    def tronco(L, w, h_, hueso='Torso', baja=ab, **q):
        B = lambda P: F.base(P, solo=('tronco', 'cuello', 'cabeza'))
        """L: [(altura, grados)]"""
        L = linea(L, n=5); O = np.array([mu(hueso, V(0, y, 0)) for y, _ in L]); D = np.array([E.W[hueso] @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for _, a in L]); P = F.rayo(O, D, .34, B); F.pliegue(list(zip(P, F.grad(P, f=B))), w, h_*k, baja, **q)
    def hueso(a, b, L, w, h_, baja=None, frente=None, **q):
        """Alrededor de un hueso a -> b: L = [(cuánto a lo largo, grados)], con 0 grados al frente y 90 hacia afuera."""
        d = uni(b - a); sg = 1 if (a[0] + b[0]) > 0 else -1; fr = Z if frente is None else frente; fr = uni(fr - d*np.dot(fr, d)); la = uni(np.cross(fr, d)); la = la if la[0]*sg > 0 else -la; L = linea(L, n=5); O = np.array([a + (b - a)*t for t, _ in L]); D = np.array([fr*math.cos(math.radians(g)) + la*math.sin(math.radians(g)) for _, g in L]); P = F.rayo(O, D, .24); F.pliegue(list(zip(P, gr(P))), w, h_*k, d if baja is None else baja, **q)
    # el cuello: cae en V hacia el pecho, sin dar la vuelta (entero parecía un cuello de chaleco); los tendones y los rollos del cogote
    for y, a, ca, w, h_ in ((1.530, 74, .120, .058, .026), (1.440, 86, .150, .060, .026), (1.350, 62, .120, .056, .016)): tronco([(y, -a), (y - ca*.40, -a*.62), (y - ca*.85, -a*.22), (y - ca, 3), (y - ca*.80, a*.26), (y - ca*.36, a*.64), (y + .010, a*.96)], w, h_, fino=.8)
    for sg in (1, -1): tronco([(1.560, sg*78), (1.470, sg*52), (1.385, sg*20)], .040, .012, baja=V(sg, 0, 0), hondo=.3)
    for y, a, w, h_ in ((1.585, 52, .056, .030), (1.500, 66, .062, .030), (1.415, 58, .056, .016)): tronco([(y + .040, 180 - a), (y + .006, 180 - a*.5), (y - .006, 180), (y + .006, 180 + a*.5), (y + .040, 180 + a)], w, h_, 'Cuello' if y > 1.5 else 'Torso', fino=.8)
    for sg in (1, -1):
        # la clavícula, las axilas que irradian, dos costillas y la cintura, que no llega adelante
        tronco([(1.392, sg*16), (1.400, sg*42), (1.388, sg*66)], .040, .014, hondo=.5)
        for L, w, h_ in (([(1.235, sg*60), (1.185, sg*70), (1.165, sg*88)], .046, .022), ([(1.150, sg*66), (1.105, sg*78), (1.092, sg*98)], .044, .017), ([(1.270, sg*142), (1.200, sg*126), (1.176, sg*106)], .050, .022), ([(1.170, sg*148), (1.108, sg*130), (1.088, sg*110)], .050, .020)): tronco(L, w, h_, fino=.8)
        for y0, a0, a1 in ((1.060, 34, 84), (1.010, 40, 88)): tronco([(y0 + .012, sg*a0), (y0, sg*(a0 + a1)/2), (y0 + .020, sg*a1)], .040, .009, hondo=.4, fino=1)
        for L, w, h_ in (([(.965, sg*156), (.930, sg*130), (.940, sg*100), (.968, sg*76)], .054, .024), ([(.880, sg*150), (.862, sg*124), (.876, sg*96)], .048, .016)): tronco(L, w, h_, 'Cadera', fino=.9)
        tronco([(.880, sg*70), (.815, sg*46), (.748, sg*26)], .046, .016, 'Cadera', hondo=.7, fino=.9)                       # la ingle
        tronco([(1.345, sg*158), (1.255, sg*147), (1.150, sg*149)], .050, .020, baja=E.W['Torso'] @ V(sg*1, 0, 0), hondo=.5)          # el borde de la paleta
    for y in np.arange(1.350, .88, -.078): tronco([(y - .012, 180 - 11), (y, 180), (y - .012, 180 + 11)], .036, .011, 'Torso' if y > .95 else 'Cadera', hondo=.3)          # el espinazo
    for l, sg in (('D', 1), ('I', -1)):
        h, c, w, i, r, t = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie')); fr = E.W['Torso'] @ Z
        # el brazo: el borde del hombro, el codo y la muñeca, siempre a medias
        for L, wd, h_ in (([(.34, 36), (.46, 90), (.40, 150)], .048, .015), ([(.52, -40), (.66, 0), (.60, 40)], .044, .012)): hueso(h, c, L, wd, h_, frente=fr, fino=.9)
        for L, wd, h_ in (([(-.13, 112), (-.19, 168), (-.11, 228)], .044, .020), ([(.05, 112), (.04, 168), (.06, 224)], .040, .020), ([(.06, -58), (.14, -4), (.06, 50)], .042, .018), ([(.40, 30), (.50, 92), (.44, 150)], .044, .012), ([(.84, 110), (.89, 180), (.85, 250)], .042, .017), ([(.93, -60), (.97, 0), (.93, 60)], .040, .016)): hueso(c, w, L, wd, h_, frente=fr, fino=.9)
        # la pierna: el anca de gato, la rodilla y el talón
        for L, wd, h_ in (([(.10, 30), (.42, 60), (.74, 96), (.92, 140)], .056, .018), ([(.62, -70), (.74, -26), (.70, 24)], .046, .013)): hueso(i, r, L, wd, h_, fino=.9)
        for L, wd, h_ in (([(-.18, -72), (-.26, 0), (-.18, 72)], .048, .023), ([(.07, -62), (.11, 0), (.07, 62)], .044, .019), ([(.05, 132), (.09, 180), (.05, 228)], .042, .018), ([(.34, 60), (.50, 110), (.62, 150)], .046, .014), ([(.80, -70), (.86, -8), (.80, 60)], .044, .019), ([(.93, 120), (.98, 180), (.93, 240)], .042, .018)): hueso(r, t, L, wd, h_, fino=.9)

def pliegues_cara(F, E):
    """La frente siempre pensando, las bolsas bajo los ojos, los carrillos y las arrugas entre las orejas."""
    k = 1.0 if not S['ella'] else .62; M = S['masa']; O = S['HC'] + V(0, -.010, .020)
    def raya(L, w, h_, baja=V(0, -1, 0), **q):
        L = linea(L, n=5); D = np.array([V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)) for a, e in ((math.radians(x), math.radians(y)) for x, y in L)]); P = M.rayo(O[None], D, .60); N = M.normal(P); F.pliegue([(E.mundo('Cabeza', p), E.giro('Cabeza', n)) for p, n in zip(P, N)], w, h_*k, E.giro('Cabeza', baja), **q)
    for e0, e1, W, h_ in ((40, 52, 30, .022), (56, 66, 38, .023), (72, 80, 44, .021)): raya([(-W, e1 - 6), (-W*.55, e1), (-W*.2, e0 + 3), (0, e0 - 1), (W*.2, e0 + 3), (W*.55, e1), (W, e1 - 6)], .046, h_, fino=.45)
    for sg in (1, -1):
        raya([(sg*7, 30), (sg*8, 22), (sg*10, 12)], .030, .014, V(sg, 0, 0))                                                # entre las cejas
        raya([(sg*14, -12), (sg*26, -21), (sg*42, -20), (sg*56, -10)], .038, .014)                                          # la bolsa del ojo
        raya([(sg*88, -26), (sg*78, -42), (sg*60, -54)], .054, .020, V(sg*.7, -.7, 0))                                    # el carrillo
    for e, W in ((100, 32), (122, 38)): raya([(-W, e - 4), (-W*.4, e), (W*.4, e), (W, e - 4)], .048, .016, V(0, -.3, -1), hondo=.5)
    for e, W in ((-14, 44), (-32, 50)): raya([(180 - W, e + 8), (180 - W*.45, e), (180 + W*.45, e), (180 + W, e + 8)], .056, .026)                                                       # el cogote

# ------------------------------------------------------------------------------ la piel
def sangre(P, E):
    """Dónde se le nota la sangre bajo la piel: nudillos, codos, rodillas, nariz y orejas."""
    r = np.zeros(len(P))
    for l in 'DI':
        for n, w in (('Antebrazo', .10), ('Canilla', .11), ('Mano', .09), ('Pie', .10)): r = np.maximum(r, np.exp(-(np.linalg.norm(P - E.pos[n + l], axis=1)/w)**2))
    return r
def puntas(P, E, g):
    """Las puntas teñidas: la piel se vuelve malva hacia las manos y los pies, como en los gatos de puntas oscuras."""
    r = np.zeros(len(P))
    for l in 'DI':
        for a, b, t0 in (('Antebrazo', 'Mano', .18), ('Canilla', 'Pie', .30)):
            A, B = E.pos[a + l], E.pos[b + l]; d = B - A; t = ((P - A) @ d)/(d @ d); D = np.linalg.norm(P - A - np.clip(t, 0, 1.1)[:, None]*d, axis=1); q = np.clip((t - t0)/(1.02 - t0), 0, 1); r = np.maximum(r, q*q*(3 - 2*q)*(D < .20)*(t < 1.5)*(g == ('brazo' if a[0] == 'A' else 'pierna') + l))
    return r
def malva(): return (rgb('#8d5f97'), .62) if not S['ella'] else (rgb('#c678ab'), .60)
def pinta(E, C, N, cav, g):
    """Claro en el lomo de cada pliegue y malva hondo en el surco; más oscuro por la espalda y rosado en las coyunturas."""
    k = .615 + .16*N[:, 1] + .07*N[:, 2] + np.clip(cav*2.05 - .02, -.50, .26); z = E.W['Torso'].T @ N.T; k = k - .10*np.clip(-z[2], 0, 1); base = np.array([G.rampa(x) for x in k]); s = sangre(C, E); ro = rgb('#ef7f7a'); base = base*(1 - .30*s[:, None]) + ro*.30*s[:, None]
    ma = np.array([suave((ruido(c, 5.0, 3) - .52)*4.5) for c in C]); base = base*(1 - .13*ma[:, None]) + G.K3*.13*ma[:, None]; mv, f = malva(); q = (puntas(C, E, g)*f)[:, None]; return base*(1 - q) + mv*(.55 + .75*k[:, None])*q
def piel_entera(m, E, h=.0150, saca=None):
    F = forma().pose(E); S['base2'] = F
    pliegues(F, E); pliegues_cara(F, E); P, Q, N, cav = F.malla(h); m.pieza('PielCuerpo', (0, 0, 0)); C = P[Q].mean(1); Nq = N[Q].mean(1); cq = cav[Q].mean(1); _, cual = F.base(C, True); gs = [q['g'] for q in F.L]; col = pinta(E, C, Nq, cq, np.array(gs)[cual]); S['F2'] = F; az = m.az
    for i, q in enumerate(Q):
        if saca and saca(gs[cual[i]], C[i]): continue
        p = P[q]; n = m._normal(p); l = np.linalg.norm(n)
        if l < 1e-12: continue
        n = n/l
        if n @ Nq[i] < 0: p, n = p[::-1], -n
        m.cara(p, n, np.clip(col[i]*(1 + az.uniform(-.022, .022)), 0, 1), 'Piel')

# ------------------------------------------------------------------------------ las marcas de tinta
class Sitio:
    """Lugares sobre la piel ya puesta en su postura: por altura y grados en el tronco, a lo largo de un hueso, o mirando la cara."""
    def __init__(s, F, E): s.F, s.E = F, E
    def tronco(s, L, hueso='Torso'): O = np.array([s.E.mundo(hueso, V(0, y, 0)) for y, _ in L]); D = np.array([s.E.W[hueso] @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) for _, a in L]); return s.F.rayo(O, D, .36, lambda P: s.F.base(P, solo=('tronco', 'cuello', 'cabeza')))
    def hueso(s, a, b, L, frente=Z):
        d = uni(b - a); sg = 1 if (a[0] + b[0]) > 0 else -1; fr = uni(frente - d*np.dot(frente, d)); la = uni(np.cross(fr, d)); la = la if la[0]*sg > 0 else -la; return s.F.rayo(np.array([a + (b - a)*t for t, _ in L]), np.array([fr*math.cos(math.radians(g)) + la*math.sin(math.radians(g)) for _, g in L]), .24)
    def cara(s, L): D = np.array([V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)) for a, e in ((math.radians(x), math.radians(y)) for x, y in L)]); P = S['masa'].rayo((S['HC'] + V(0, -.010, .020))[None], D, .60); return np.array([s.E.mundo('Cabeza', p) for p in P])
def tinta(m, F, P, w, perf=None, col=None, alto=.0050, mat='Piel'):
    """Una pincelada de tinta sobre la piel: sigue los puntos P, con medio ancho w*perf(u), pegada a los pliegues."""
    P = np.asarray(P, float); K = len(P); P, N = F.acerca(P, 2); T = np.gradient(P, axis=0); B = np.cross(N, T); B /= np.maximum(1e-9, np.linalg.norm(B, axis=1, keepdims=True)); pf = perf or (lambda u: math.sin(math.pi*min(1, max(0, u)))**.7); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = L/L[-1]; A = np.array([pf(u) for u in L]); e = np.linspace(-1, 1, 7); X_ = P[:, None] + B[:, None]*(e[None, :, None]*(w*A)[:, None, None]); Y_, M = F.acerca(X_.reshape(-1, 3), 3); Y_ = (Y_ + M*alto).reshape(K, 7, 3); M = M.reshape(K, 7, 3); c0, c1 = col or (Q2, Q1)
    for i in range(K - 1):
        for j in range(6):
            p = np.array([Y_[i, j], Y_[i, j + 1], Y_[i + 1, j + 1], Y_[i + 1, j]]); n = m._normal(p); l = np.linalg.norm(n)
            if l < 1e-12: continue
            n = n/l; f = M[i, j] + M[i + 1, j + 1]
            if n @ f < 0: p, n = p[::-1], -n
            u = (L[i] + L[i + 1])/2; m.cara(p, n, np.clip(mz(c0, c1, min(1, max(0, .35 + .5*n[1] + .25*n[2])))*(1 + m.az.uniform(-.05, .05)), 0, 1), mat)
def _trazo(q, K): L = linea(q, n=max(2, int(K/max(1, len(q) - 1)))); return [(a, b) for a, b in L]
def rombo(m, F, p, r, largo, arriba, col=None, mat='Piel'): u = uni(np.asarray(arriba, float)); tinta(m, F, [np.asarray(p) + u*largo*t for t in np.linspace(-1, 1, 7)], r, lambda x: max(.02, 1 - abs(2*x - 1)), col, .0054, mat)

def marcas(m, F, E, partes=('lomo', 'miembros', 'cara'), mat='Piel'):
    """Lo que él tiene en vez de pelaje: la tinta de los hechizos en su propia piel. Rayas de gato y lunas en brazos, piernas, lomo y cola; en el pecho y la panza, nada."""
    enciende = {} if mat == 'Piel' else dict(mat=mat, col=(V(1, 1, 1), V(1, 1, 1))); tinta = lambda *a, **q: globals()['tinta'](*a, **{**q, **enciende}); rombo = lambda *a, **q: globals()['rombo'](*a, **{**q, **enciende})
    si = Sitio(F, E); k = 1.0 if not S['ella'] else .82; m.pieza('Marcas', (0, 0, 0)); fr = E.W['Torso'] @ Z; ab = E.W['Torso'] @ V(0, 1, 0); cuna = lambda u: min(1, u*9 + .15)*max(0, 1 - u)**.75; luna = lambda u: math.sin(math.pi*min(1, max(0, u)))**1.1
    # el lomo: rombos por el espinazo y rayas que bajan hacia los costados
    for y in (1.400, 1.290, 1.180, 1.070, .960) if 'lomo' in partes else (): rombo(m, F, si.tronco([(y, 180)])[0], .026*k, .046*k, ab)
    for sg in (1, -1) if 'lomo' in partes else ():
        for i, (y, a, w) in enumerate(((1.355, 58, .029), (1.245, 74, .034), (1.135, 82, .036), (1.025, 80, .033), (.915, 70, .029), (1.300, 50, .009), (1.190, 60, .010), (1.080, 62, .010), (.970, 58, .009))): L = _trazo([(y, 180 - sg*13), (y - .006, 180 - sg*a*.45), (y + .030, 180 - sg*a*.78), (y + .084, 180 - sg*a)], 20); tinta(m, F, si.tronco(L), w*k, cuna)
    for l, sg in (('D', 1), ('I', -1)) if 'miembros' in partes else ():
        h, c, w, i, r, t = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie'))
        for t0, w0, a0, a1 in ((.16, .036, 16, 172), (.44, .031, 24, 176), (.31, .010, 40, 150), (.59, .009, 44, 150)): tinta(m, F, si.hueso(h, c, _trazo([(t0 - .05, a0), (t0 + .10, 60), (t0 + .13, 104), (t0 - .02, a1)], 22), fr), w0*k, luna)
        for t0, w0 in ((.20, .029), (.44, .026), (.66, .022), (.32, .008), (.55, .008), (.77, .007)): tinta(m, F, si.hueso(c, w, _trazo([(t0 - .06, 8), (t0 + .07, 60), (t0 + .08, 120), (t0 - .06, 188)], 20), fr), w0*k, luna)
        for q in (.32, .555): rombo(m, F, si.hueso(c, w, [(q + .06, 88)], fr)[0], .011*k, .018*k, uni(c - w))
        for t0, w0 in ((.24, .036), (.50, .034), (.76, .029), (.385, .008), (.64, .008)): tinta(m, F, si.hueso(i, r, _trazo([(t0 - .10, 20), (t0 + .06, 66), (t0 + .08, 116), (t0 - .04, 176)], 22)), w0*k, luna)
        for t0, w0 in ((.26, .032), (.50, .029), (.72, .024), (.38, .009), (.61, .008)): tinta(m, F, si.hueso(r, t, _trazo([(t0 - .06, 24), (t0 + .06, 74), (t0 + .06, 126), (t0 - .06, 192)], 20)), w0*k, luna)
    # la cabeza: tres pinceladas de la frente a la nuca y el ojo de Horus, que baja por la mejilla
    for az, e0, e1, w0 in ((0, 92, 192, .032), (24, 90, 178, .027), (-24, 90, 178, .027), (52, 84, 160, .022), (-52, 84, 160, .022), (12, 100, 156, .009), (-12, 100, 156, .009), (38, 96, 146, .009), (-38, 96, 146, .009)) if 'lomo' in partes else (): tinta(m, F, si.cara([(az*(1 if e < 90 else 1), e) for e in np.linspace(e0, e1, 26)]), w0*k, lambda u: math.sin(math.pi*min(1, max(0, .03 + .94*u)))**.6)
    for sg in (1, -1) if 'cara' in partes else ():
        tinta(m, F, si.cara(_trazo([(sg*33, -17), (sg*35, -27), (sg*39, -38), (sg*46, -48)], 22)), .0170*k, lambda u: min(1, .55 + 3*u)*max(0, 1 - u)**.6); tinta(m, F, si.cara(_trazo([(sg*58, 6), (sg*70, 2), (sg*82, -6), (sg*92, -18), (sg*98, -32)], 26)), .0190*k, lambda u: min(1, .30 + 3*u)*max(0, 1 - u)**.6)
        tinta(m, F, si.cara(_trazo([(sg*64, -10), (sg*74, -16), (sg*82, -26), (sg*86, -38)], 20)), .0135*k, lambda u: min(1, .20 + 3*u)*max(0, 1 - u)**.6)

# ------------------------------------------------------------------------------ las piezas
def crece(m, piezas, c, k):
    """Agranda unas piezas alrededor de un punto, con sus pivotes."""
    c = np.asarray(c, float)
    for n in piezas:
        q = m.piezas[n]; q['pivote'] = c + (q['pivote'] - c)*k
        for f in q['caras']: f[0] = c + (f[0] - c)*k
def esqueleto(m):
    m.pieza(G.NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, .800, -.010), G.NOMBRE); m.pieza('Torso', (0, .930, -.005), 'Cadera'); m.pieza('Pecho', (0, 1.180, .010), 'Torso'); m.pieza('Cuello', (0, 1.440, .010), 'Torso'); m.pieza('Cabeza', (0, 1.560, .050), 'Cuello')
    for sg, l in ((1, 'D'), (-1, 'I')):
        H, C, W, I_, R_, K_ = (S[q]*V(sg, 1, 1) for q in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); m.pieza('Hombro' + l, (sg*.120, 1.340, .000), 'Torso'); m.pieza('Brazo' + l, H, 'Hombro' + l); m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.pieza('Mano' + l, W, 'Antebrazo' + l)
        G.mano(m, sg, W, uni(W - C)); crece(m, [n + l for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')], W, S['mano']); m.pieza('Muslo' + l, I_, 'Cadera'); m.pieza('Canilla' + l, R_, 'Muslo' + l); m.pieza('Pie' + l, K_, 'Canilla' + l); G.pata(m, sg, K_); crece(m, ['Pie' + l, 'Garra' + l], V(K_[0], 0, .03), S['pata'])

def rosa(m):
    """Manos y patas teñidas de malva, con las yemas rosadas y las garras de marfil."""
    mv, f = malva()
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                a = float(np.max(q[2])); b = float(np.min(q[2])); cl = float(np.mean(q[2]))
                if b > .86*a and cl > .80: continue                                                                     # las garras quedan claras
                if q[2][1] < .60*a: continue                                                                            # las almohadillas, rosadas
                q[2] = q[2]*(1 - f) + mv*(.40 + .95*cl)*f
def ojo(m, sg):
    """El ojo del primer diseño con el párpado rehecho: más liso, con la raya de tinta que sale hacia la sien."""
    G.ojo(m, sg); l = 'D' if sg > 0 else 'I'; c, n, s, u, R = G.EJE_OJO[l]; m.piezas['Parpado' + l]['caras'] = []; m.en('Parpado' + l); rr = R + .018; filas = []; xs = np.linspace(-60, 60, 25); k2 = lambda x: float(np.interp(abs(x), (0, 43, 52, 60), (1, 1, .93, .76)))
    def borde(x, e, k1): xx = math.radians(x); y = math.radians(e - (.0042*x*x if e < 45 else .002*x*x) + x*sg*(.12 if e < 38 else .10 if e < 48 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); return c + d*rr*k1*k2(x), d
    for e, k1 in ((30.5, 1.012), (33.5, 1.026), (37, 1.026), (41, 1.012), (44, 1.004), (47, 1.012), (51, 1.022), (56, 1.018), (62, 1.004), (70, .985), (80, .955), (92, .92), (106, .86), (120, .74)): filas.append([borde(x, e, k1) for x in xs])
    tela(m, filas, .007, lambda uu, v, cc, nor: G.U1 if uu < .16 else mz(Q2, Q3, .3) if uu < .31 else mz(K2, K1, .5) if uu < .39 else mz(Q1, Q2, .4) if uu < .47 else G.piel(cc, nor, .04, .5), 'Piel', jit=.03)
    if S['ella']:
        for x, L, w, a in ((26, .075, .0105, .10), (35, .098, .0125, .32), (44, .110, .0125, .56), (52, .094, .0110, .85)): q, d = borde(sg*x, 32, 1.02); m.mechon(q - d*.006, uni(d*.55 + s*sg*(.35 + a*.6) + u*(.75 - a*.25)), L, w, .0085, G.U1, G.U2, arriba=d, dobla=u*.45, quilla=.7, mat='Piel', perfil=((0, .9), (.4, .8), (.75, .45), (1, 0)), jit=0, jit_p=0)
def ceja(m, sg):
    """El ceño: un rollo de piel teñido de tinta, gordo hacia la nariz y afilado hacia la sien."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; m.pieza('Ceja' + l, G.en_cara(m, sg*31, 42)[0], 'Cabeza'); L = [(8, 23), (15, 33), (26, 41), (40, 44), (56, 38), (66, 28)] if not ella else [(10, 31), (19, 41), (31, 47), (45, 47), (59, 39)]; w, h = (.040, .030) if not ella else (.026, .017); P = [(p + n*(.004 if not ella else .008), n) for p, n in (G.en_cara(m, sg*a, e) for a, e in linea(L, n=8))]; N = len(P); se = []
    for i, (p, n) in enumerate(P):
        d = uni(P[min(i + 1, N - 1)][0] - P[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); s = s if s[1] < 0 else -s; u = i/(N - 1); f = max(.04, min(1, .55 + u*2.6)*(1 - u)**.62*1.25); se.append(np.array([p - s*w*.95*f - n*.010] + [p + s*w*math.cos(a)*-.92*f + n*h*math.sin(a)*f for a in np.radians((22, 50, 80, 110, 140, 165))] + [p + s*w*.86*f - n*.010]))
    m.loft(se, lambda u, k, c, n: mz(Q3, Q1, min(1, max(0, .42 + .55*n[1] + .15*n[2]))), 'Piel', jit=.03)
def oreja(m, sg):
    """La oreja de murciélago: ancha, carnosa donde nace, con el borde doblado, la nervadura de adentro y la punta teñida por detrás."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; b = G.h_(sg*.176, .128, -.030); m.pieza('Oreja' + l, b, 'Cabeza'); U = uni(V(sg*(.52 if not ella else .46), 1, -.06)); N = V(sg*.38, .04, 1); N = uni(N - U*np.dot(N, U)); W_ = np.cross(U, N)*sg; H_ = .520*S['oreja']; kw = 1.22 if not ella else 1.14
    fo = ((-.18, .108), (-.06, .142), (.06, .166), (.20, .176), (.36, .167), (.52, .142), (.68, .105), (.82, .064), (.92, .032), (1.0, .003)); an = lambda t: kw*float(np.interp(t, [a for a, _ in fo], [q for _, q in fo])); xs = np.linspace(-1, 1, 23); ts = np.concatenate([np.linspace(-.18, .80, 20), (.86, .92, .965, 1.0)]); co = .060 if ella else .040
    def pt(t, x, k=0.0): w = an(t); ho = (.092*abs(x)**2.2 - .058)*min(1, w/.08); return b + U*H_*t + W_*(w*x*(1 + .05*math.sin(t*5)) + co*t*t) + N*(ho + k - (.090 if not ella else .070)*t*t + .030*max(0, t - .8)**1.2*4)
    gr = lambda t, x: (.052*max(0, 1 - max(0, t))**1.3 + .008)*(1 - x*x)**.7 + .004; at = [[pt(t, x, -gr(t, x)) for x in xs] for t in ts]; ner = lambda t, x: .017*max(0, 1 - max(0, t)/.62)*(gau(x, -.30 + .25*t, .11) + .8*gau(x, .16 + .30*t, .10) + .7*gau(x, .58 + .1*t, .08)); de = [[pt(t, x*.93, .004 + ner(t, x)) for x in xs] for t in ts]; ce = b + U*H_*.4 + N*.3
    from escultura import malla; f1 = lambda p: p - ce; pa = lambda q, n, u, v: mz(mz(G.piel(q, n, .02, .8), Q1, .72*suave((u - .60 - .10*abs(2*v - 1))/.16)), K3, .16*gau(v, .5, .12)); malla(m, at, pa, 'Piel', ref=lambda p: -(ce - p), jit=.02); r0, r1, r2 = rgb('#ffc3ae'), rgb('#f08d86'), rgb('#b9505f')
    malla(m, de, lambda q, n, u, v: mz(mz(r2, r1, suave(u/.30)), r0, suave((u - .20)/.6)*(.30 + .70*abs(2*v - 1)**1.3) + .35*max(0, n @ N - .75)*(u < .6)), 'PielLuz', ref=lambda p: ce - p, jit=.025)
    sup = lambda t, x: (pt(t, x*.93, .0085 + ner(t, x)), N)                                                                 # las venas, finas y con ramas
    for x0, x1, x2, t1 in ((-.12, -.40, -.60, .74), (.04, .00, .08, .86), (.22, .46, .62, .68)): m.trazo([sup(t, float(np.interp(t, (0, t1*.45, t1), (x0, x1, x2)))) for t in np.linspace(.10, t1, 12)], .0110, .0040, mz(r2, K4, .35), 'Piel', lambda w: 1 - .85*w)
    for t0, x0, t1, x1 in ((.30, -.31, .50, -.74), (.36, -.02, .60, -.26), (.34, .32, .56, .16), (.42, .50, .54, .82), (.55, .02, .74, .26)): m.trazo([sup(t0 + (t1 - t0)*q, x0 + (x1 - x0)*q) for q in np.linspace(0, 1, 6)], .0075, .0032, mz(r2, K4, .3), 'Piel', lambda w: 1 - .85*w)
    ca = [(t, -1) for t in np.linspace(-.06, .985, 24)] + [(t, 1) for t in np.linspace(.985, -.06, 24)]; m.tubo([pt(t, x*.99, .002) for t, x in ca], [.0175*(1 - .45*max(0, t)) for t, _ in ca], lambda u, k, c, n: mz(K1, K0, min(1, max(0, .5 + .45*n[1] + .2*n[2]))), 'Piel', n=8, jit=.015)
    S['borde_' + l] = (lambda t, x, k: pt(t, x, k), U, N, W_); return b
def bigotes(m):
    """Bigotes de mago: dos largos por lado, que caen y se rizan en la punta, y unos cortos."""
    m.en('Cabeza'); ella = S['ella']
    for sg in (1, -1):
        for x, y, P, r in (((.098, -.084, ((0, 0, 0), (.10, .010, -.010), (.22, -.045, -.045), (.32, -.165, -.050), (.345, -.300, -.020), (.300, -.385, .020), (.245, -.375, .040), (.250, -.325, .040)), .0085), (.088, -.112, ((0, 0, 0), (.08, -.020, .005), (.165, -.090, -.010), (.215, -.205, .000), (.205, -.300, .030), (.155, -.335, .050), (.125, -.300, .055)), .0072)) if not ella else
                           ((.098, -.084, ((0, 0, 0), (.12, .035, -.015), (.26, .055, -.060), (.38, .030, -.100), (.455, .075, -.110), (.440, .125, -.100), (.405, .110, -.095)), .0066), (.092, -.108, ((0, 0, 0), (.11, -.010, -.005), (.24, -.040, -.040), (.34, -.075, -.070), (.405, -.050, -.080), (.390, -.010, -.075)), .0058))):
            p, n = G.recta(m, sg*x, y); q = linea([(a, c_) for a, c_, _ in P], n=5); z = np.interp(np.linspace(0, len(P) - 1, len(q)), range(len(P)), [d for _, _, d in P]); pts = [p + V(sg*a, c_, d) for (a, c_), d in zip(q, z)]; K = len(pts); m.tubo(pts, [r*(1 - (i/(K - 1))**1.4*.88) for i in range(K)], G.BLANCO, 'Piel', n=6, jit=0)
        for x, y, a, L in ((.100, -.074, .42, .15), (.104, -.098, -.05, .13)): p, n = G.recta(m, sg*x, y); m.tubo([p + V(sg*L*t, L*a*t + .02*math.sin(t*4), -.12*L*t) for t in np.linspace(0, 1, 7)], [.0044*(1 - t)**.7 + .0007 for t in np.linspace(0, 1, 7)], G.BLANCO, 'Piel', n=5, jit=0)
        for az, el, L in ((25, 50, .19), (33, 49, .13)): p, n = G.en_cara(m, sg*az, el); m.tubo([p + n*.008 + V(sg*L*.60*t, L*(.95*t - .30*t*t), L*.38*t - L*.5*t*t) for t in np.linspace(0, 1, 8)], [.0044*(1 - t)**.6 + .0006 for t in np.linspace(0, 1, 8)], G.BLANCO, 'Piel', n=5, jit=0)
def cola(m, pts):
    """Larga, gruesa donde nace y con anillos de tinta; en la punta, un pincel de pelo que parece recién mojado."""
    m.pieza('Cola', (0, 0, 0)); P = [np.asarray(q, float) for q in pts]; P[0] = P[0] + V(0, .01, .05); L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(q/L[-1], p) for q, p in zip(L, P)]; K = 84; X_ = [curva(cl, i/K) for i in range(K + 1)]; k = 1.0 if not S['ella'] else .86; rr = lambda u: k*float(np.interp(u, (0, .04, .12, .30, .60, .85, 1), (.118, .106, .090, .074, .058, .048, .042))); N = Z; M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    ro = lambda u: .0075*max(0, 1 - u*1.5)*max(0, math.sin(u*2*math.pi*17))**2; an = [(.17, .021), (.29, .022), (.41, .022), (.53, .021), (.65, .021), (.77, .022), (.885, .024)]
    def col(u, j, c, n):
        q = j/K if False else u; e = min((abs(q - a) - w) for a, w in an); b = mz(G.piel(c, n, .02, .8), K3, .10 + .10*(n[1] < 0)); return mz(Q3, Q1, min(1, max(0, .42 + .5*n[1]))) if e < 0 or q > .955 else b
    m.loft([ovalo(x, Sx, N_, rr(i/K) + ro(i/K), rr(i/K) + ro(i/K), n=16, p=2.05, fase=.5) for i, (x, d, Sx, N_) in enumerate(M)], col, 'Piel', jit=.02); x, d, Sx, N_ = M[-1]; az = random.Random(3); G_ = ((0, .55), (.14, .95), (.36, 1), (.62, .72), (.86, .30), (1, 0)); T0, T1 = Q1, rgb('#3fd6d0') if not S['ella'] else rgb('#ffa6dc')
    if S.get('luz_tinta'):                                                                                              # los anillos encendidos
        for a, w in an: i0, i1 = int((a - w)*K), int((a + w)*K) + 1; m.loft([ovalo(M[i][0], M[i][2], M[i][3], rr(i/K) + ro(i/K) + e, rr(i/K) + ro(i/K) + e, n=16, p=2.05, fase=.5) for i, e in [(i0, -.004)] + [(i, .006) for i in range(i0, i1 + 1)] + [(i1, -.004)]], V(1, 1, 1), S['luz_tinta'], jit=0)
    for j, (n_, ab, L_, w) in enumerate(((13, .78, .20, .040), (12, .56, .300, .043), (10, .32, .395, .044), (7, .14, .470, .043))):
        for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.045 - .012*j) + e*.014*k, uni(d + e*ab*1.5), uni(d - e*ab*.42), e, L_*k*az.uniform(.9, 1.1), w*k, w*.55*k, mz(Q3, G.U1, .2), mz(Q1, T1, .15 + .22*j), perfil=G_, mat='Pelo' if not S.get('luz_tinta') or j < 2 else S['luz_tinta'], ese=.25)

def armar(m):
    G.EJES_MANO.clear(); G.EJE_OJO.clear(); S['masa'] = Cabeza(); esqueleto(m); G.huesos(); G.boca(m); G.nariz(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo, ceja) for s in (1, -1)]; [G.cerrado(m, s) for s in (1, -1) if GESTO.get('ojos') == 'cerrados']; bigotes(m); rosa(m)

SLOTS = ('capucha', 'tunica', 'falda', 'sandalias', 'baston')
def construir(quien='el', pose='quieto', luz=90, sin=(), h=.0150):
    import esfinge2_ropa as R2, esfinge2_magia as MA
    sexo(quien); d = G.POSES[pose](); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(G.NOMBRE, 5); G.materiales(m); m.material('Piel', (.54, .54, .54), rug=.55); m.material('Petalo', (.56, .56, .56), emis=(.165, .070, .130), fuerza=1.0, rug=.7); R2.R.materiales(m); armar(m); puesto = [] if d.get('desnudo') else [q for q in SLOTS if q not in sin]
    if puesto: R2.pegada(m, puesto)
    P = G.Pose(m, d['p']); P.d = d; P.cola = [np.array(q, float) for q in d['cola']]; S['luz_tinta'] = MA.TINTA.get(d.get('magia')); cola(m, P.cola); piel_entera(m, P, h, R2.tapa(P, puesto) if puesto else None)
    marcas(m, S['F2'], P, ('lomo', 'miembros', 'cara') if not puesto else ('cara',), S['luz_tinta'] or 'Piel')
    if puesto: R2.suelta(m, P, puesto)
    if d.get('magia') and puesto: MA.efecto(m, P, d['magia'])
    if luz: m.hornear_luz(sin_mats=G.LUCES + ('CristalFuego', 'CristalHielo', 'CristalRayo'), dirs=luz, minimo=.50, tinte=(1.0, .90, .94))
    m.pose = P; return m
