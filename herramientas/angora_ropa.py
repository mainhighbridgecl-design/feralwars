"""La ropa del Angora. Tres clases y, en cada una, cinco ranuras: casco, armadura, pantalones, zapatos y arma.

La pregunta que se hicieron los tres es la misma, ¿de quién era la primera pluma?, y cada uno la lleva encima en una pieza distinta:
  clerigo   cree que era de un ángel. La lleva de broche, en la armadura
  mago      la estudia: escribe con ella. La lleva en la cinta del sombrero, en el casco
  arquero   encontró al dueño, un halcón. Es la cola de la única flecha que nunca dispara, en la armadura (va en el carcaj)

Todo se construye con la pose ya puesta (E): la tela cuelga de verdad y no atraviesa las piernas ni los brazos.
"""
import math, random
import numpy as np
from prismas import *
import angora as G
from angora import (X, Y, Z, HC, KC, H_, HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO, PLANTA, KM, KP, S0, S1, S2, S3, S4, S5, G0, G1, G2, G3, K0, K1, K2, U0, U1, U2, nieve, tronco, cerca, capsulas, man)
from angora_pelo import Peine, cinta, spl, PLUMA
from placas import superficie, linea, region, placa, ribete, bisel, franja
from raton_ladron import bola, aro, disco, cuerda, estrella, costura
from gallo_espartano import polar, gau
from maine_coon import HUELLA, DEDOS_H

RANURAS = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma')
C0, C1, C2, C3 = (rgb(c) for c in ('#fffdf6', '#fbf1da', '#e8d6b4', '#b99f7c'))                                      # marfil
B0, B1, B2, B3, B4 = (rgb(c) for c in ('#bfe6ff', '#6db4f7', '#2f74d6', '#1f479f', '#14295f'))                        # azul del clérigo
L0, L1, L2, L3 = (rgb(c) for c in ('#d9a066', '#a8683a', '#774324', '#472614'))                                      # cuero y madera
R0, R1, R2 = (rgb(c) for c in ('#ff8a7a', '#d8362f', '#8c1a24'))
V0, V1, V2, V3, V4 = (rgb(c) for c in ('#c9f08a', '#7cc653', '#3f9a48', '#256b3b', '#123f2b'))                        # verdes del arquero


PM = tuple(rgb(c) for c in ('#e9c4ff', '#a765dd', '#6f35b4', '#472083', '#281150', '#170a33'))                       # violeta de noche del mago
FU = tuple(rgb(c) for c in ('#fff2a6', '#ffc63d', '#ff7a1c', '#c93414'))                                              # su lado de fuego
HI = tuple(rgb(c) for c in ('#eefcff', '#a6e8ff', '#46b0f2', '#1f63bd'))                                              # su lado de hielo
MF, MH = (rgb('#c65bcb'), rgb('#8a2a9c'), rgb('#54146a')), (rgb('#8583f5'), rgb('#4a3cc0'), rgb('#2a2082'))            # la tela de cada mitad


# ------------------------------------------------------------------------------ las rarezas
# De qué está hecha la ropa de cada clase, y cuántos tonos trae cada cosa, del más claro al más oscuro. El lugar en la lista (desde 1) es el rol que lee personaje.gdshader.
FAMILIAS = {'clerigo': dict(C=4, B=5, G=4, L=4), 'mago': dict(PM=6, MF=3, G=4, MH=3, L=4), 'arquero': dict(V=5, L=4, G=4, PH=4)}
ORO_ = dict(normal=('#d8c39a', '#ac8c5e', '#7b6040', '#4e3b27'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbd6', '#ffe27a', '#f5b138', '#a8681c'))
CUERO_ = dict(normal=('#b8967a', '#8a6a52', '#5f4738', '#3c2c22'), epico=('#cda0b4', '#96607c', '#633a54', '#3d2134'), legendario=('#ffe6bd', '#dcb074', '#a06f3a', '#66421f'))
COLORES = {
    # el sanador: lino crudo y azul lavado; de amatista; y de serafín, que en los cuadros viejos es el ángel de las alas rojas (el de las azules es el querubín)
    'clerigo': dict(normal=dict(C=('#e9e0cc', '#d2c6ab', '#ad9e80', '#7e7158'), B=('#c3ccd4', '#8d9fae', '#637789', '#475a6e', '#2e3b4b')),
                    epico=dict(C=('#ffffff', '#f4edff', '#dccff5', '#a896ca'), B=('#f0d9ff', '#c48ff8', '#8c50d6', '#5f3399', '#381b63')),
                    legendario=dict(C=('#ffffff', '#fff6dc', '#f6dfa8', '#c9a262'), B=('#ffd9a4', '#ff8a58', '#dc3638', '#a11d32', '#5e1124'))),
    # el mago: noche desteñida; amatista encendida; y el eclipse: noche cerrada, con una mitad de fuego y la otra de hielo
    'mago': dict(normal=dict(PM=('#d6cadd', '#a295b0', '#776b8a', '#544b6d', '#373049', '#221d30'), MF=('#b98e9f', '#82596a', '#4e3541'), MH=('#979bb3', '#646886', '#3c3f57')),
                 epico=dict(PM=('#ffdcff', '#e684ff', '#ab38e8', '#7220b4', '#410f78', '#230648'), MF=('#ff92e6', '#d636b2', '#841478'), MH=('#b4b0ff', '#7656ff', '#4024b8')),
                 legendario=dict(PM=('#fff0c0', '#9288dc', '#423f82', '#292760', '#18163c', '#0d0c24'), MF=('#ff9a68', '#dc3a30', '#921a28'), MH=('#c4f2ff', '#48a8f4', '#2060be'))),
    # el arquero: bosque seco; bosque de amatista; y bosque de otoño, con el cuero claro y las plumas de un halcón de oro
    'arquero': dict(normal=dict(V=('#c9caa0', '#959d6c', '#6b7553', '#4b553a', '#2f3726'), PH=('#ebe2ce', '#c8b08c', '#84694f', '#4f3f31')),
                    epico=dict(V=('#eed2ff', '#bb88ee', '#8252c8', '#563192', '#33195c'), PH=('#f8ecff', '#d4b0f2', '#7e4eae', '#472664')),
                    legendario=dict(V=('#fff4a8', '#ffcb4a', '#ee8f2a', '#bd4f20', '#712817'), PH=('#fffbe6', '#ffe390', '#dd9831', '#94551c')))}
def pal(r='superior', clase='clerigo'):
    """Pone los colores de esa rareza en lo que después se dibuja. Los de «superior» son los del diseño, los de arriba."""
    import angora_vivo as VI
    g = globals(); q = {**{k: g['DISENO'][k] for k in ('C', 'B', 'G', 'L', 'V', 'PM', 'MF', 'MH', 'PH')}}
    if r != 'superior': q.update({k: tuple(rgb(h) for h in v) for k, v in {**dict(G=ORO_[r], L=CUERO_[r]), **COLORES[clase][r]}.items()})
    pone(q, VI)
def pone(q, VI):
    g = globals()
    for k, v in q.items():
        if k in ('PM', 'MF', 'MH', 'PH'): g[k] = tuple(v)
        else: g.update({f'{k}{i}': x for i, x in enumerate(v)})
    for i in range(4): setattr(VI, f'G{i}', q['G'][i])


def materiales(m):
    m.material('Lino', (.80, .80, .80), rug=.8)
    for n, c, f in (('Estrella', (1.0, .72, .16), 1.55), ('EstrellaC', (1.0, .95, .66), 1.5), ('LlamaN', (1.0, .30, .02), 1.25), ('LlamaA', (1.0, .66, .08), 1.35), ('LlamaB', (1.0, .95, .62), 1.4), ('Hielo', (.10, .50, 1.0), 1.0), ('HieloC', (.55, .88, 1.0), 1.15), ('Chispa', (1.0, .90, .25), 1.6), ('LuzB', (.80, .90, 1.0), 1.0), ('Savia', (.35, 1.0, .22), 1.15), ('SaviaC', (.86, 1.0, .55), 1.3), ('AlaLuz1', (.26, .46, 1.0), .72), ('AlaLuz3', (.52, .72, 1.0), .86), ('AlaLuz2', (.92, .96, 1.0), 1.0), ('AlaOro', (1.0, .78, .30), 1.05)):
        m.material(n, (.10, .10, .10), emis=c, fuerza=f, rug=.4)
LUCES = ['Estrella', 'EstrellaC', 'LlamaN', 'LlamaA', 'LlamaB', 'Hielo', 'HieloC', 'Chispa', 'LuzB', 'Savia', 'SaviaC', 'AlaLuz1', 'AlaLuz2', 'AlaLuz3', 'AlaOro']


# ------------------------------------------------------------------------------ tela
class Lienzo:
    """Un paño ya colgado, P[fila][columna]. f(u, v) da el punto y la normal de su cara de afuera (u a lo ancho, v de arriba abajo, de 0 a 1): sobre eso se borda."""
    def __init__(s, P, afuera, cierra=False, g=.012):
        s.P = P = np.asarray(P, float); s.F, s.C = P.shape[:2]; s.cierra, s.g = cierra, g; du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if cierra else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
        O = np.array([[afuera(P[i, j]) for j in range(s.C)] for i in range(s.F)]); s.N = N*(1 if (N*O).sum(2).mean() >= 0 else -1)
    def f(s, u, v):
        x = (u % 1.0)*s.C if s.cierra else min(s.C - 1.0001, max(0, u*(s.C - 1))); y = min(s.F - 1.0001, max(0, v*(s.F - 1))); i, j = int(y), int(x) % s.C; a, b = y - i, x - int(x); j2 = (j + 1) % s.C; q = ((1 - a)*(1 - b), (1 - a)*b, a*(1 - b), a*b); I = ((i, j), (i, j2), (i + 1, j), (i + 1, j2))
        n = uni(sum(k*s.N[z] for k, z in zip(q, I))); return sum(k*s.P[z] for k, z in zip(q, I)) + n*s.g, n
    def teje(s, m, col, forro=None, mat='Tela', jit=.020, sin=None, canto=None):
        A, B, N = s.P + s.N*s.g, s.P, s.N; C_ = s.C if s.cierra else s.C - 1; base = 1 + m.az.uniform(-.015, .015); col_ = col if callable(col) else (lambda *q: col); fo = forro if callable(forro) else (lambda *q: forro) if forro is not None else (lambda *q: col_(*q)*.62); ca = canto if canto is not None else col_
        def quad(q, u, v, fuera, c):
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                t = np.array(tri); n = cruz(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
                if l < 1e-10: continue
                n = n/l
                if np.dot(n, fuera) < 0: t, n = t[::-1], -n
                k = c(u, v, t.mean(0), n) if callable(c) else c; m.cara(t, n, np.clip(np.asarray(k)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
        for i in range(s.F - 1):
            for j in range(C_):
                j2 = (j + 1) % s.C; u, v = (j + .5)/C_, (i + .5)/(s.F - 1)
                if sin and sin(u, v): continue
                nm = N[i, j] + N[i, j2] + N[i + 1, j2] + N[i + 1, j]; quad((A[i, j], A[i, j2], A[i + 1, j2], A[i + 1, j]), u, v, nm, col_); quad((B[i, j], B[i, j2], B[i + 1, j2], B[i + 1, j]), u, v, -nm, fo)
        for i, d in ((0, -1), (s.F - 1, 1)):
            for j in range(C_): j2 = (j + 1) % s.C; w = s.P[i, j] - s.P[i - d, j]; quad((A[i, j], A[i, j2], B[i, j2], B[i, j]), (j + .5)/C_, i/(s.F - 1), w, ca)
        if not s.cierra:
            for j, d in ((0, 1), (s.C - 1, -1)):
                for i in range(s.F - 1): w = s.P[i, j] - s.P[i, j + d]; quad((A[i, j], A[i + 1, j], B[i + 1, j], B[i, j]), j/C_, (i + .5)/(s.F - 1), w, ca)
        return s
    def esc(s, u, v, h=.04):
        """Cuánto mide en el mundo una unidad de u y una de v en ese lugar: para que un bordado redondo salga redondo."""
        v0, v1 = max(0, v - h), min(1, v + h); return (float(np.linalg.norm(s.f(u + h, v)[0] - s.f(u - h, v)[0]))/(2*h), float(np.linalg.norm(s.f(u, v1)[0] - s.f(u, v0)[0]))/(v1 - v0))
    def plano(s, u0, v0, ex, ey):
        """g(x, y): el punto de la tela que está a x hacia ex y a y hacia ey del lugar (u0, v0). Con esto un bordado redondo queda redondo aunque la tela esté fruncida."""
        ex, ey = uni(ex), uni(ey); c0 = s.f(u0, v0)[0]; memo = {}
        def g(x, y):
            k = (round(x, 5), round(y, 5))
            if k not in memo:
                u, v = u0, v0
                for _ in range(9):
                    p = s.f(u, v)[0] - c0; r = np.array([x - np.dot(p, ex), y - np.dot(p, ey)]); h = .012; a, b = s.f(u + h, v)[0] - s.f(u - h, v)[0], s.f(u, min(1, v + h))[0] - s.f(u, max(0, v - h))[0]; J = np.array([[np.dot(a, ex), np.dot(b, ex)], [np.dot(a, ey), np.dot(b, ey)]])/(2*h); du, dv = np.linalg.lstsq(J, r, rcond=None)[0]; u, v = u + .85*float(np.clip(du, -.12, .12)), min(.999, max(.001, v + .85*float(np.clip(dv, -.12, .12))))
                memo[k] = s.f(u, v)
            return memo[k]
        return g
    def fila(s, v, a=0.0, b=1.0, n=None):
        """Los puntos de una línea a lo ancho, para seguirla con un galón."""
        n = n or max(4, int(round((b - a)*(s.C if s.cierra else s.C - 1)))); q = [s.f(a + (b - a)*i/n, v) for i in range(n + 1)]; return [p for p, _ in q], [n_ for _, n_ in q]
    def columna(s, u, a=0.0, b=1.0, n=None): n = n or max(3, int(round((b - a)*(s.F - 1)))); q = [s.f(u, a + (b - a)*i/n) for i in range(n + 1)]; return [p for p, _ in q], [n_ for _, n_ in q]

def suelta(m, E, nombre, cuelga, de):
    """Lo que sigue se dibuja en su propia pieza: en el modelo que se mueve (angora_vivo.py) cuelga de ese punto. E.sueltas: pieza -> (punto, de qué pieza cuelga)."""
    if E is not None: E.__dict__.setdefault('sueltas', {})[nombre] = (np.asarray(cuelga, float), de)
    m.pieza(nombre, (0, 0, 0))
def galon(m, PN, w, g, col, mat='Metal', jit=.012, tapas=(True, True)):
    """Una cinta cosida encima, del mismo ancho de punta a punta."""
    P, N = PN; K = len(P); S_ = []
    for i in range(K):
        d = uni(P[min(K - 1, i + 1)] - P[max(0, i - 1)]) if np.linalg.norm(P[0] - P[-1]) > 1e-5 or 0 < i < K - 1 else uni(P[1] - P[-2]); n = uni(N[i] - d*np.dot(N[i], d)); s = cruz(n, d); c = P[i]; S_.append(np.array([c + s*w, c + s*w*.72 + n*g, c - s*w*.72 + n*g, c - s*w, c - n*g*.6]))
    m.loft(S_, col, mat, tapas, jit, .01)
def dorado(k=0.0): return lambda u, q, c, n: mz(G3 if n[1] < -.55 else G2, G1 if n[1] < .55 else G0, min(1, max(0, .52 + .5*n[1] + k)))
def dora(u, v, p, n, d): return G0 if d < .005 else mz(G2, G1, min(1, max(0, .55 + .5*n[1])))
def tinta(a, b, k=.5): return lambda u, q, c, n: mz(a, b, min(1, max(0, k + .5*n[1])))
def bordado(m, f, P, u0, v0, r, esc, col, alto=.008, mat='Tela', du=.03, dv=.05, giro_=0.0, lado=1.0, alza=0.0, sube=-1.0):
    """Un dibujo cosido: P en unidades de r, con y hacia arriba. sube = -1 si v crece hacia abajo (paños), 1 si crece hacia arriba (sobre el cuerpo)."""
    c, s = math.cos(math.radians(giro_)), math.sin(math.radians(giro_)); q = region([(u0 + lado*(x*c - y*s)*r/esc[0], v0 + sube*(x*s + y*c)*r/esc[1]) for x, y, *_ in P]); bisel(m, f, q, [(0, 0), (.10*r, alto*.85), (.24*r, alto)], du, dv, col if callable(col) else (lambda *z: col), mat, esc=esc, jit=.02, alza=alza)
def oval(x, y, a, b, g, n=11): g = math.radians(g); return [(x + a*math.cos(t)*math.cos(g) - b*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, n)[:-1]]
def patita(m, f, u0, v0, r, esc, col, **k):
    """La pata, el escudo de los gatos de Miraluna."""
    bordado(m, f, HUELLA, u0, v0, r, esc, col, **k); [bordado(m, f, oval(*q), u0, v0, r, esc, col, **k) for q in DEDOS_H]

def pluma(m, P, N, w, col, raquis, mat='Tela', g=.006, perfil=PLUMA, comba=.22, jit=.018, muescas=(), xs=(-1, -.52, -.09, .09, .52, 1)):
    """Una pluma por la curva P, con su cañón al medio. col(u, x): color según el largo y el ancho. muescas: [(u, lado)] donde las barbas se abren."""
    K = len(P) - 1; F = []; us = [i/11 for i in range(12)]; al = lambda u: float(np.interp(u, [a for a, _ in perfil], [b for _, b in perfil]))
    for u in us:
        i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); d = uni(P[min(K, a + 1)] - P[a]); n = mz(N[a], N[a + 1], i - a); n = uni(n - d*np.dot(n, d)); S = cruz(n, d); f = max(.02, al(u)); r = []
        for x in xs: k = 1.0 - max([.34*max(0, 1 - abs(u - mu)/.055) for mu, la in muescas if la*x > .6] or [0]); r.append((c + S*w*f*x*k + n*(-comba*w*abs(x)**1.4*f + (.004 if abs(x) < .1 else 0)), n))
        F.append(r)
    A = np.array([[p + n*g*.5 for p, n in r] for r in F]); B = np.array([[p - n*g*.5 for p, n in r] for r in F]); base = 1 + m.az.uniform(-.02, .02)
    for i in range(len(F) - 1):
        for j in range(len(xs) - 1):
            u, x = (us[i] + us[i + 1])/2, (xs[j] + xs[j + 1])/2; c = raquis if abs(x) < .1 else col(u, x)
            for Q, sg in ((A, 1), (B, -1)):
                for tri in ((Q[i, j], Q[i, j + 1], Q[i + 1, j + 1]), (Q[i, j], Q[i + 1, j + 1], Q[i + 1, j])):
                    t = np.array(tri); n = cruz(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
                    if l < 1e-10: continue
                    n = n/l; ref = F[i][j][1]*sg
                    if np.dot(n, ref) < 0: t, n = t[::-1], -n
                    m.cara(t, n, np.clip(np.asarray(c)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat(u, x) if callable(mat) else mat)
def primera(m, p, d, n, L, w=.040, dobla=.20, mat='Metal'):
    """La primera pluma: dorada, con la punta azul. La de los tres."""
    d, n = uni(d), uni(n); s = cruz(n, d); (G0, _, G2, _), (_, B1, B2, *_), (C0, C1, *_) = (DISENO[k] for k in 'GBC'); P = spl([p, p + d*L*.35 + n*dobla*L*.10, p + d*L*.70 + n*dobla*L*.10 + s*dobla*L*.10, p + d*L + s*dobla*L*.34 - n*dobla*L*.05], 9); m.tubo([p - d*L*.16, p - d*L*.05, p + d*L*.05], [.004, .0065, .006], C1, 'Piel', n=5)          # en toda rareza es la misma: la suya
    pluma(m, P, [n]*10, w, lambda u, x: mz(B2, B1, min(1, abs(x))) if u > .74 else mz(G0, B1, .5) if u > .66 else mz(G2, G0, min(1, .35 + .6*u + .2*abs(x))), C0, mat, muescas=((.46, 1), (.60, -1), (.36, -1)), comba=.30)

def falda(E, pe, y0, largo, vuelo, nc=64, nf=13, pl=10, A=.030, k0=.014, vi=V(0, 0, 0), ruedo=None, mg=.024, fase=.9):
    """Una falda que cuelga desde la altura y0 del tronco. ruedo(grados): cuánto más larga en cada lado. No atraviesa las piernas."""
    f = tronco(E); P = np.zeros((nf, nc, 3)); ya = E.giro('Cadera', -Y)
    for j in range(nc):
        u = 360*j/nc; p, n = f(u, y0); D = uni(V(n[0], 0, n[2])); a = math.radians(u); L = largo*(ruedo(u) if ruedo else 1)
        for i in range(nf): t = i/(nf - 1); q = p + n*k0 + mz(ya, -Y, min(1, t*1.4))*L*t + D*(vuelo*t**.85 + A*t**1.15*math.cos(a*pl + fase*math.sin(a*2 + 1))) + vi*t*t; P[i, j] = pe.fuera(q, mg*min(1, .5 + t*2))[0]
    for _ in range(3):
        P[1:] = P[1:]*.70 + (np.roll(P[1:], 1, 1) + np.roll(P[1:], -1, 1))*.15
        for i in range(1, nf):                                                                                        # emparejar los pliegues no puede volver a meter la rodilla en la tela
            for j in range(nc): P[i, j] = pe.fuera(P[i, j], mg)[0]
    return P
def tunica(E, pe, y1, y0=1.372, k=.026, nc=56, nf=15, vuelo=.05, pl=10, A=.012, mg=.0):
    """El cuerpo de la túnica: sigue el tronco y, de la cintura para abajo, se abre."""
    f = tronco(E); P = np.zeros((nf, nc, 3))
    for i in range(nf):
        y = y0 + (y1 - y0)*i/(nf - 1); t = min(1, max(0, (.965 - y)/(.965 - y1)))
        for j in range(nc): u = 360*j/nc; p, n = f(u, y); D = uni(V(n[0], 0, n[2])); q = p + n*k + D*(vuelo*t**.9 + A*(.25 + t)*math.cos(math.radians(u)*pl + .8*math.sin(math.radians(u)*3))*(1 if y < 1.2 else .3)); P[i, j] = pe.fuera(q, mg)[0] if mg else q
    return P
def manga(E, sg, r0=.112, r1=.200, cae=.16, hasta=.86, n=22, nf=13, aprieta=.0, desde=0.0):
    """Una manga del hombro hasta `hasta` del antebrazo. r1: cuánto se abre en la boca; cae: cuánto cuelga por su peso."""
    l = 'D' if sg > 0 else 'I'; H, D, W = E.pos['Brazo' + l], E.pos['Antebrazo' + l], E.pos['Mano' + l]; F_ = mz(D, W, hasta); H0 = H + E.giro('Hombro' + l, V(-sg*.030, .012, 0)); eje = spl([H0, mz(H0, D, .55), D + (D - (H0 + F_)/2)*.10, mz(D, F_, .55), F_], 40); P = np.zeros((nf, n, 3)); dentro = uni(E.giro('Torso', X*sg)); N = None
    for i in range(nf):
        t = desde + (1 - desde)*i/(nf - 1); k = int(round(t*40)); d = uni(eje[min(40, k + 2)] - eje[max(0, k - 2)]); up = Y*1.0 + dentro*.55 - d*np.dot(Y + dentro*.55, d); N = uni(up); S = cruz(N, d); r = r0 + (r1 - r0)*suave(max(0, (t - .30)/.70))**1.2; h = max(0, 1 - abs(d[1])**2)
        for j in range(n): a = 2*math.pi*j/n; ca, sa = math.cos(a), math.sin(a); baja = max(0, -sa); q = eje[k] - N*(r - .075)*(.55*suave(max(0, (t - .25)/.75))) + (S*ca + N*sa)*r*(1 + .05*math.cos(5*a + 2*t)*t); q = q - (Y*.75 + N*.25)*cae*suave(max(0, (t - .30)/.70))*baja**1.3*(.35 + .65*h); P[i, j] = q
    return P, eje
def manga_en(m, E, l, P, eje): m.pieza('Manga' + l, (0, 0, 0)); E.__dict__.setdefault('mangas', {})[l] = (np.array(P), np.array(eje)); return P, eje
def eje_de(eje): Q = np.array(eje); return lambda p: p - Q[np.argmin(((Q - p)**2).sum(1))]
def desde_eje(E): c0, c1 = E.mundo('Cadera', V(0, .60, -.01)), E.mundo('Pecho', V(0, 1.40, 0)); return lambda p: V(*(p - mz(c0, c1, min(1, max(0, (p[1] - c0[1])/max(.1, c1[1] - c0[1])))))*V(1, 0, 1))
def ceñidor(m, E, y, alto, k, col, mat='Tela', nc=48, borde=None):
    f = tronco(E); P = np.array([[f(360*j/nc, y + h*alto)[0] + f(360*j/nc, y + h*alto)[1]*(k - .012*abs(h)) for j in range(nc)] for h in (1, .5, 0, -.5, -1)]); L = Lienzo(P, desde_eje(E), True, .012); L.teje(m, col, mat=mat)
    if borde: [m.tubo(L.fila(v)[0], [.0085]*49, borde, 'Metal', n=5, tapas=(False, False)) for v in (.02, .98)]
    return L


# ------------------------------------------------------------------------------ CLÉRIGO: marfil, oro y azul
def llamita(m, p, h, inc=V(0, 0, 0)):
    """La llama de una vela: tres capas, una dentro de otra."""
    for k, mt, dz in ((1.0, 'LlamaN', .0), (.72, 'LlamaA', .004), (.42, 'LlamaB', .008)): m.loft([ovalo(p + Y*(h*u*k) + inc*u*u*h + V(0, 0, dz), X, Z, h*.27*f*k, h*.27*f*k, n=7, p=2) for u, f in ((0, .30), (.18, .95), (.36, 1.0), (.58, .70), (.80, .34), (1, .02))], V(1, 1, 1), mt, jit=0, jit_p=0)

def aureola(m, E, luz=1.0):
    """CASCO. El aro de la lámpara vieja de la capilla, con sus velitas. Le queda grande: siempre se le va para el lado de la oreja que no oye."""
    m.pieza('Aureola', (0, 0, 0)); q = lambda *x: E.mundo('Cabeza', H_(*x)); g = lambda *x: E.giro('Cabeza', V(*x)); O = q(-.012, .300, -.016); N = uni(g(-.20, 1, .085)); S = uni(cruz(N, g(0, 0, 1))); F = cruz(S, N); ra, rb = .352*KC, .322*KC; E.velas = []
    c = lambda a, r=0.0, h=0.0: O + S*math.cos(a)*(ra + r) + F*math.sin(a)*(rb + r) + N*h; n = 40; an = [2*math.pi*i/n for i in range(n + 1)]
    for h, r in ((.026, .0125), (-.026, .0125)): m.tubo([c(a, 0, h) for a in an], [r]*(n + 1), dorado(), 'Metal', n=6, tapas=(False, False))
    galon(m, ([c(a, -.004, 0) for a in an], [uni(c(a, 1) - c(a)) for a in an]), .024, .004, dorado(-.25), tapas=(False, False))
    for i in range(20): a = 2*math.pi*(i + .5)/20; m.gema(c(a, .004), uni(c(a, 1) - c(a)), .015, .012, B1 if i % 2 else G0, 'Piel' if i % 2 else 'Metal', n=4)
    for i in range(6):                                                                                                 # las velas: ninguna del mismo largo
        a = math.radians(90 + 60*i + (0 if i else 0)); hv = (.120, .086, .104, .074, .098, .082)[i]; b = c(a, .020, .030); aro(m, b, N, .030, .007, G1, n=10, n2=5); disco(m, b - N*.004, N, .028, .005, G2, n=10); m.loft([ovalo(b + N*u, S, F, r, r, n=8, p=2) for u, r in ((0, .026), (hv*.5, .0245), (hv*.92, .024), (hv, .020))], lambda u, k, cc, nn: mz(C1, C0, u), 'Piel', jit=.01)
        for dx, L in ((.7, .045), (2.6, .030), (4.4, .055)): o = S*math.cos(dx) + F*math.sin(dx); m.tubo([b + N*hv*.98 + o*.019, b + N*(hv*.98 - L*.6) + o*.026, b + N*(hv*.98 - L) + o*.026], [.0065, .0072, .0092], C0, 'Piel', n=5)
        t = b + N*hv; m.tubo([t, t + Y*.012], [.0025, .002], U2, 'Pelo', n=4); suelta(m, E, f'Vela{i}', t + Y*.008, 'Aureola'); llamita(m, t + Y*.006, .132*luz); m.en('Aureola'); E.velas.append(t + Y*.05)
    for a, k in ((math.radians(90), 1.0), (math.radians(28), .62), (math.radians(152), .62)):                         # las gotas de vidrio
        b = c(a, .012, -.034); L = .040*k; [bola(m, b - Y*(.012 + .020*j)*k, .0072, G1, 'Metal', n=6) for j in range(3)]; t = b - Y*(.012 + .066*k); m.loft([ovalo(t - Y*u*L*1.9, X, Z, r*k, r*k, n=8, p=2) for u, r in ((-.55, .003), (-.2, .010), (.15, .019), (.48, .024), (.80, .018), (1.0, .004))], lambda u, kk, cc, nn: mz(B3, B0, min(1, max(0, .45 + .5*nn[1] + .2*nn[2]))), 'Piel', jit=.03)

RETAZOS = {(1, 'p', 2): 'cuadros', (-1, 'p', 1): 'rayas', (1, 's', 3): 'lunares', (-1, 's', 1): 'cuadros2', (1, 'c', 5): 'rayas2', (-1, 'c', 3): 'lunares2'}
def retazo(t, u, x):
    if t == 'cuadros': return (R1 if (int(u*11) + int((x + 1)*2.5)) % 2 else rgb('#ffe3d6'))
    if t == 'cuadros2': return (V2 if (int(u*9) + int((x + 1)*2.5)) % 2 else V0)
    if t in ('lunares', 'lunares2'): a, b = (rgb('#fff0c0'), rgb('#c0467f')) if t == 'lunares' else (rgb('#fff6e0'), rgb('#e98a3a')); return a if (int(u*11)*2 + int((x + 1)*2.5)) % 5 == 0 else b
    return (rgb('#f6b64e') if int(u*13) % 2 else rgb('#fff0c8')) if t == 'rayas' else (rgb('#7a55c4') if int(u*9) % 2 else rgb('#d9c8ff'))
def capa_alas(m, E, pe, vi, abre=0.0, k=1.0):
    """La capa: dos alas plegadas de plumas de tela. Cada pluma es un retazo que le regaló alguien a quien sanó; por eso hay unas que no combinan."""
    m.pieza('Capa', (0, 0, 0)); az = random.Random(4); T = lambda x, y, z: E.mundo('Pecho', V(x, y, z)); gi = lambda *x: E.giro('Pecho', V(*x))
    for sg in (1, -1):
        O = V(sg*.030, 1.285, -.232); an = math.radians(abre); ca, sa = math.cos(an), math.sin(an)
        def q(x, y, z): x, y = x*k, y*k; X_, Y_ = x*ca - y*sa, x*sa + y*ca; return T(*(O + V(sg*X_, Y_, -z*k + .55*max(0, X_ - .10)**2*(1 - abre/90)))) + vi*max(0, -Y_)**1.5*.55      # se curva hacia adelante, siguiendo los hombros
        hu = spl([(0, 0, .0), (.070, .066, .022), (.165, .088, .034), (.262, .062, .030), (.318, -.010, .022)], 40)
        def pl(cl, i, u, L, a, w, z, col, cu=.10, pf=None):
            b = hu[int(round(max(0, min(1, u))*40))]; a = math.radians(a); d = V(math.sin(a), -math.cos(a), 0); s_ = V(math.cos(a), math.sin(a), 0); L *= az.uniform(.98, 1.02); P = spl([q(b[0] + d[0]*L*t + s_[0]*cu*L*t*t, b[1] + d[1]*L*t + s_[1]*cu*L*t*t, b[2] + z + .035*math.sin(math.pi*min(1, t*1.1)) + .13*L*t*t) for t in (0, .3, .65, 1)], 10); N = [uni(gi(sg*(.16 + .5*max(0, b[0] - .1)), .06, -1))]*11; re = RETAZOS.get((sg, cl, i))
            pluma(m, P, N, w*k, (lambda u_, x, t=re: retazo(t, u_, x)) if re else col, G1, perfil=((0, .52), (.10, .76), (.30, .95), (.55, 1.0), (.76, .97), (.89, .76), (1, .12)), comba=.15, g=.009, muescas=((.50 + .09*(i % 3), sg), (.68, -sg)) if not re and cl in 'ps' else ())
            if re:                                                                                                    # las puntadas a la vista
                PN = [(a_ + n_*.007, n_, b_ - a_) for a_, b_, n_ in zip(P[1:-2], P[2:-1], N[1:-2])]; costura(m, [(a_ + uni(cruz(n_, d_))*w*k*e*.70, n_, d_) for e in (1, -1) for a_, n_, d_ in PN], .013, .0042, C0, 'Tela')
        lado = lambda x: 1.0 if x*sg > 0 else .88
        for i in range(6): pl('p', i, 1 - i*.062, .88 - .050*i, 15 - 4.2*i, .058, .000 + .007*i, lambda u, x: G1 if u > .925 else mz(B3, mz(B2, B4, max(0, u - .55)*1.6), min(1, u*1.4))*lado(x), .10)      # las largas
        for i in range(6): pl('s', i, .640 - i*.118, .600 - .014*i, -1 - 2.4*i, .058, .042 + .006*i, lambda u, x: G1 if u > .90 else mz(B2, mz(B1, B2, max(0, u - .55)*1.4), min(1, u*1.4))*lado(x), .05)
        for i in range(8): pl('c', i, 1 - i*.133, .345 - .008*i, 17 - 5.4*i, .049, .070 + .004*i, lambda u, x: C0 if u > .86 else mz(B1, B0, min(1, u*1.2))*lado(x), .06)      # las celestes
        for i in range(9): pl('m', i, 1 - i*.118, .195, 20 - 5.6*i, .042, .092 + .003*i, lambda u, x: G0 if u > .86 else mz(C2, C0, min(1, .3 + u))*lado(x), .05)       # las de marfil
        for i in range(8): pl('n', i, .97 - i*.128, .105, 22 - 6.0*i, .036, .108 + .003*i, lambda u, x: mz(C2, C0, min(1, .4 + u))*lado(x), .04)
        P = [q(b[0], b[1] + .006, b[2] + .118) for b in hu]; m.tubo(P, [.0135]*41, dorado(), 'Metal', n=6); [m.gema(P[i] + gi(0, .1, -1)*.012, gi(0, .1, -1), .016, .011, B1 if i % 10 else G0, 'Piel', n=6) for i in range(5, 40, 5)]
def cuerpo_clerigo(m, E, pe, vi, fal, abre=0.0):
    """ARMADURA. Túnica marfil de mangas anchas forradas de azul, la estola con la pata, la capa de alas y la primera pluma de broche."""
    m.pieza('Tunica', (0, 0, 0)); L = Lienzo(tunica(E, pe, .772, vuelo=.085, A=.012), desde_eje(E), True, .012); L.teje(m, lambda u, v, c, n: mz(C2, C0, min(1, max(0, .52 + .30*n[1] + .22*n[2]))), forro=B3, mat='Lino'); galon(m, L.fila(.975), .020, .008, dorado(), tapas=(False, False)); galon(m, L.fila(.915), .006, .007, dorado(-.1), tapas=(False, False))
    for sg, l in ((1, 'D'), (-1, 'I')):
        P, eje = manga_en(m, E, l, *manga(E, sg)); M = Lienzo(P, eje_de(eje), True, .011); M.teje(m, lambda u, v, c, n: mz(C2, C0, min(1, max(0, .50 + .34*n[1] + .16*n[2]))), forro=lambda u, v, c, n: mz(B3, B2, min(1, .3 + .7*v))*.725, mat='Lino'); galon(m, M.fila(.975), .021, .008, dorado(), tapas=(False, False)); galon(m, M.fila(.86), .006, .007, dorado(-.1), tapas=(False, False))
        for i in range(8): q, n = M.f((i + .5)/8, .915); m.gema(q + n*.002, n, .011, .007, B1, 'Piel', n=4)
        c = E.mundo('Hombro' + l, V(sg*.262, 1.330, -.005)); f = superficie(lambda a, b, c=c, l=l, sg=sg: c + E.giro('Hombro' + l, V(sg*math.sin(math.radians(b)), math.cos(math.radians(b))*math.cos(math.radians(a)), math.cos(math.radians(b))*math.sin(math.radians(a))))*.140, c)
    # la estola: dos bandas azules con flecos de oro, que bajan del cuello hasta las rodillas
    f = tronco(E); fa = Lienzo(fal, desde_eje(E), True, .012); m.pieza('Estola', (0, 0, 0))
    for sg in (1, -1):
        cen = []
        for y in np.linspace(1.36, .80, 11): u = sg*float(np.interp(y, (.80, 1.0, 1.20, 1.36), (19, 21, 26, 44))); p, n = f(u, y); t = min(1, max(0, (.965 - y)/.19)); cen.append((p + n*(.046 + .012*t) + uni(V(n[0], 0, n[2]))*.085*t**.9, n))
        for v in np.linspace(.30, .66 if sg > 0 else .60, 6): p, n = fa.f((sg*17/360) % 1, v); cen.append((p + n*(.050 - .02*v), n))
        W_ = .052; P = []
        for i, (p, n) in enumerate(cen): d = uni(cen[min(len(cen) - 1, i + 1)][0] - cen[max(0, i - 1)][0]); s = uni(cruz(d, n)); s = s if np.dot(s, E.giro('Torso', X)) > 0 else -s; P.append([p + s*W_*x for x in (-1, -.5, 0, .5, 1)])
        B = Lienzo(P, desde_eje(E), False, .010); B.teje(m, lambda u, v, c, n: mz(B3, B2, min(1, max(0, .55 + .35*n[1] + .2*n[2]))), forro=B4); largo = sum(np.linalg.norm(cen[i + 1][0] - cen[i][0]) for i in range(len(cen) - 1)); esc = (2*W_, largo)
        for u in (.06, .94): galon(m, B.columna(u, 0, 1, 20), .0075, .006, dorado())
        galon(m, B.fila(.985), .011, .007, dorado()); patita(m, B.f, .5, .905, .030, esc, dora, mat='Metal', du=.12, dv=.02); bordado(m, B.f, [(0, 1), (.28, .28), (1, 0), (.28, -.28), (0, -1), (-.28, -.28), (-1, 0), (-.28, .28)], .5, .815, .021, esc, dora, mat='Metal', du=.12, dv=.02); [bordado(m, B.f, [(0, 1), (1, 0), (0, -1), (-1, 0)], .5, v, .011, esc, dora, mat='Metal', du=.12, dv=.02) for v in (.765, .72, .675)]
        for x in np.linspace(.08, .92, 7): p, n = B.f(x, .998); q, _ = B.f(x, .95); d = uni(p - q); m.mechon(p - n*.006, uni(d + n*.05), .052, .0085, .007, G2, G0, arriba=n, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)), mat='Metal')
    capa_alas(m, E, pe, vi, abre)
    # el broche: la primera pluma
    m.pieza('Broche', (0, 0, 0)); q = lambda *x: E.mundo('HombroD', V(*x)); gi = lambda *x: E.giro('HombroD', V(*x)); b = q(.330, 1.318, .118); e = gi(.45, .30, 1); disco(m, b, e, .040, .010, G1, n=12, col_canto=G2); m.gema(b + uni(e)*.010, e, .023, .014, B1, 'Piel', n=8); suelta(m, E, 'PlumaB', b + uni(e)*.006, 'Broche'); primera(m, b + uni(e)*.006, gi(.62, .80, .06), gi(.10, -.05, 1), .33, .050)
    suelta(m, E, 'Cordon', b + gi(0, -.03, 0), 'Broche')
    for sg in (1, -1): c = b + gi(-.02*sg, -.03, .0); cuerda(m, [c, c + V(-.03*sg, -.07, .02), c + V(-.035*sg, -.15, .015)], .0075, G1, G2, mat='Metal'); t = c + V(-.035*sg, -.155, .015); bola(m, t, .014, G1, 'Metal', n=7); [m.mechon(t - Y*.006, uni(V(math.cos(a)*.18, -1, math.sin(a)*.18)), .055, .006, .005, G2, G0, arriba=X, mat='Metal') for a in np.linspace(0, 2*math.pi, 8)[:-1]]
def piernas_clerigo(m, E, pe, vi, fal):
    """PANTALONES. La falda azul de la túnica, con olas de plumitas en el ruedo, el ceñidor, los frasquitos y el rollo de vendas."""
    m.pieza('Falda', (0, 0, 0)); L = Lienzo(fal, desde_eje(E), True, .012); L.teje(m, lambda u, v, c, n: mz(B4, B2, min(1, max(0, .46 + .30*n[1] + .26*n[2]))) if v < .90 else mz(B2, B1, .4), forro=B4); galon(m, L.fila(.985), .016, .008, dorado(), tapas=(False, False)); galon(m, L.fila(.885), .008, .007, dorado(-.1), tapas=(False, False)); esc = (2.3, .72)
    for i in range(22): u = (i + .5)/22; bordado(m, L.f, [(0, 1.3), (.42, .5), (.36, -.4), (0, -1), (-.36, -.4), (-.42, .5)], u, .835, .030, esc, dora, mat='Metal', du=.02, dv=.03, giro_=0)
    m.pieza('Cenidor', (0, 0, 0)); K_ = ceñidor(m, E, .955, .034, .052, lambda u, v, c, n: mz(B3, B1, min(1, max(0, .5 + .4*n[1] + .1*n[2]))), borde=dorado()); f = K_.f; p, n = f(0, .5); disco(m, p + n*.006, n, .058, .012, G1, n=16, col_canto=G2); disco(m, p + n*.016, n, .046, .006, B3, 'Tela', n=16); up = uni(Y - n*n[1]); s = cruz(up, n); patita(m, superficie(lambda x, y: p + n*.022 + s*x + up*y, lambda x, y: p - n), 0, 0, .036, (1, 1), dora, mat='Metal', du=.02, dv=.02, sube=1.0)
    m.pieza('Colgados', (0, 0, 0)); ang = lambda g: f((g/360) % 1, .9)
    for z, (g, c0, c1, h) in enumerate(((44, R1, R0, .090), (60, rgb('#28b8b0'), rgb('#9af4e4'), .105), (76, rgb('#e8a51e'), rgb('#ffe68a'), .084))):                    # los frasquitos: para el dolor, para la fiebre y para la pena
        p, n = ang(g); suelta(m, E, f'Frasco{z}', p + n*.020, 'Cenidor'); b = p + n*.030 - Y*.040; m.tubo([p + n*.006, p + n*.028 - Y*.012, b], [.006]*3, L1, 'Cuero', n=5); S_ = [(0, .013), (-.012, .013), (-.020, .012), (-.034, .026), (-.055, .031), (-h*.9, .029), (-h, .022)]; m.loft([ovalo(b + Y*u, X, Z, r, r, n=10, p=2) for u, r in S_], lambda u, k, cc, nn: mz(c0, c1, min(1, max(0, .35 + .5*nn[1] + .25*nn[2]))) if u > .34 else mz(B0, C0, .6), 'Piel', jit=.03); m.loft([ovalo(b + Y*u, X, Z, r, r, n=8, p=2) for u, r in ((-.002, .010), (.012, .013), (.024, .012))], L0, 'Cuero'); aro(m, b - Y*.022, Y, .0145, .004, G1, n=10, n2=4); m.gema(b + V(.012, -.045, .026), uni(V(.3, .2, 1)), .006, .003, S0, 'Brillo', n=5)
    p, n = ang(-52); c = p + n*.046 - Y*.062; e = uni(cruz(n, Y)); suelta(m, E, 'Vendas', p + n*.020, 'Cenidor'); m.tubo([p + n*.004, p + n*.040 + Y*.0, c + Y*.045], [.007]*3, L1, 'Cuero', n=5)                             # el rollo de vendas, con la punta suelta
    for r, h in ((.050, .036), (.041, .038), (.031, .040), (.020, .042), (.010, .044)): m.loft([ovalo(c + e*z, n, Y, r, r, n=14, p=2) for z in (-h, h)], C1 if int(r*1000) % 2 else C0, 'Tela', jit=.02)
    P = spl([c + n*.050, c + n*.054 - Y*.05, c + n*.044 - Y*.11, c + n*.052 - Y*.165], 8); Lienzo([[a + e*x*.034 for x in (-1, 0, 1)] for a in P], lambda q: n, False, .006).teje(m, C0)

def pie_de(E, l): sg = 1 if l == 'D' else -1; K = TOBILLO[0]*sg; return (lambda x, y, z: E.mundo('Pie' + l, V(K + sg*x, y, z))), (lambda x, y, z: E.giro('Pie' + l, V(sg*x, y, z)))
def suela(m, q, col, ancho=.098, largo=(-.118, .175), y=.010, alto=.014, z0=.0, mat='Cuero'): m.loft([np.array([q(ancho*fx(math.cos(a), math.sin(a))*k, yy, (largo[0] + largo[1])/2 + (largo[1] - largo[0])/2*math.sin(a)*k) for a in (2*math.pi*i/18 for i in range(18))]) for yy, k in ((y - alto*.7, .95), (y - alto*.2, 1.0), (y + alto*.6, 1.0), (y + alto, .94)) for fx in (lambda c, s: c*(1.0 + .16*max(0, s)),)], col, mat, jit=.02)
def zapatos_clerigo(m, E):
    """ZAPATOS. Vendas bien puestas, sandalia y una tobillera de oro con dos plumitas: por si el ángel vuelve y hay que salir volando."""
    for l in 'DI':
        m.pieza('Zapato' + l, (0, 0, 0)); q, g = pie_de(E, l); suela(m, q, tinta(L2, L0, .5))
        for j, (y, r, zz) in enumerate(((.112, .083, -.026), (.142, .077, -.030), (.172, .073, -.032), (.202, .073, -.033), (.232, .076, -.032))):
            an = np.linspace(0, 2*math.pi, 19); P = [q(math.cos(a)*r, y + .012*math.sin(a + j*1.3), zz + math.sin(a)*r*1.12) for a in an]; N = [g(math.cos(a), .10, math.sin(a)) for a in an]; galon(m, (P, N), .021, .011, tinta(C2, C0, .62), 'Tela', tapas=(False, False))
        for z, y, w in ((.062, .098, .090), (.118, .078, .098)): P = [q(math.cos(a)*w, .016 + math.sin(a)*(y - .012), z) for a in np.linspace(math.radians(4), math.radians(176), 12)]; galon(m, (P, [uni(g(math.cos(a), math.sin(a), 0)) for a in np.linspace(math.radians(4), math.radians(176), 12)]), .015, .008, tinta(L2, L0, .5), 'Cuero')
        m.tubo([q(math.cos(a)*.090, .186 + .010*math.sin(a), -.032 + math.sin(a)*.098) for a in np.linspace(0, 2*math.pi, 21)], [.0105]*21, dorado(), 'Metal', n=6, tapas=(False, False)); b = q(.094, .190, -.040); disco(m, b, g(1, 0, -.1), .021, .007, G1, n=10); m.gema(b + g(.007, 0, 0), g(1, 0, 0), .011, .007, B1, 'Piel', n=6)
        for d, L in (((.45, .75, -.75), .135), ((.55, .35, -.95), .110)): p = b + g(.004, 0, -.004); P = spl([p, p + uni(g(*d))*L*.5, p + uni(g(d[0]*.7, d[1]*1.1, d[2]))*L], 6); pluma(m, P, [uni(g(1, .1, .2))]*7, .022, lambda u, x: mz(C1, C0, u) if u < .8 else B1, G1, comba=.2)

def cayado(m, G_, a, f, k=1.0, base=None, brilla=1.0, E=None):
    """ARMA. El cayado de la estrella: abedul blanco, dos alitas de oro y una estrella que cuelga del gancho. G_: dónde lo agarra; a: hacia arriba; f: hacia dónde abre el gancho."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = cruz(a, f); base = base if base is not None else -1.0; q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Mandoble', (0, 0, 0)); az = random.Random(2); top = .80*k; R_ = .150*k
    P = [q(u, .010*math.sin(u*7), .008*math.cos(u*5)) for u in np.linspace(base, top, 22)]; cx, cu = R_, top; P += [q(cu + R_*math.sin(t)*(1 - .10*s), cx - R_*math.cos(t)*(1 - .10*s), 0) for s, t in ((s, math.pi*s) for s in np.linspace(.08, 1, 11))]; P += [q(cu - R_*.42*math.sin(t) - .0*R_, cx + R_*.48 + R_*.42*math.cos(t), 0) for t in np.linspace(.35, 2.9, 7)]
    K = len(P); r = [(.026 if i < 22 else mz(.026, .011, (i - 22)/(K - 22)))*k*(1 + .10*math.sin(i*2.1)) for i in range(K)]; r[0] = .020*k
    m.tubo(P, r, lambda u, kk, c, nn: (mz(L2, L1, .4) if az.random() < .07 else mz(C2, C0, min(1, max(0, .45 + .35*nn[1] + .3*nn[2])))), 'Piel', n=8, jit=.03)
    for u, w in ((base + .03, .036), (base + .075, .030), (-.12, .031), (.12, .031), (top - .10, .034), (top - .04, .031)): aro(m, q(u), a, w*k*.86, .0095*k, dorado(), n=14, n2=5, arriba=f)
    [aro(m, q(-.105 + .021*i), a, .0265*k, .0095*k, B2 if i % 2 else B3, 'Tela', n=10, n2=5, arriba=f) for i in range(11)]                         # la empuñadura
    for sg in (1, -1):                                                                                                 # las alitas de oro
        for i, (L, an) in enumerate(((.205, 62), (.180, 38), (.145, 14), (.105, -10))): d = uni(n*sg*math.cos(math.radians(an)) + a*math.sin(math.radians(an)) - f*.10); b = q(top - .072, -.012, sg*.022); P2 = spl([b, b + d*L*.5*k, b + (d*.92 + a*.18)*L*k], 7); pluma(m, P2, [uni(-f + a*.05)]*8, .026*k, lambda u, x: mz(G2, G0, min(1, .3 + .7*u)), G0, 'Metal', comba=.25, g=.007)
    c = q(cu - .030*k, cx + .0*k); g0 = q(cu + R_*.86, cx); suelta(m, E, 'Lucero', g0, 'Mandoble'); [aro(m, mz(g0, c + a*.108*k, t), (f if i % 2 else n), .0115*k, .0034*k, G1, n=8, n2=4) for i, t in enumerate(np.linspace(0, 1, 5))]              # la cadenita
    aro(m, c, n, .098*k, .0085*k, dorado(), n=20, n2=5, arriba=a)
    for e in (n, uni(n*.02 + f)): estrella(m, c, .092*k, .034*k, V(1, 1, 1), 'Estrella', 5, .44, eje=e if e is n else n)
    estrella(m, c, .056*k, .046*k, V(1, 1, 1), 'EstrellaC', 5, .46, eje=n); m.luz_arma = c
    b = q(top - .10, .030*k, .0); suelta(m, E, 'Campana', b, 'Mandoble'); cuerda(m, [b, b - Y*.05 + f*.012, b - Y*.10 + f*.010], .006*k, B1, B3, mat='Tela'); t = b - Y*.12 + f*.010; m.loft([ovalo(t + Y*u, X, Z, r, r, n=10, p=2) for u, r in ((.022, .006), (.016, .017), (.0, .022), (-.020, .025), (-.028, .031), (-.032, .029))], dorado(), 'Metal'); bola(m, t - Y*.034, .0085, G2, 'Metal', n=7)         # la campanita
    for d in (V(.5, -1, .3), V(-.6, -1, .2)): PP = spl([b, b + uni(d)*.07, b + uni(d + V(.2, -.3, 0))*.15], 6); Lienzo([[x + uni(cruz(d, Z))*y*.014 for y in (-1, 1)] for x in PP], lambda p_: Z, False, .004).teje(m, B2)
    return c


# ------------------------------------------------------------------------------ MAGO: medio fuego, medio hielo, como sus ojos
def media(u): return u < .5                                                                                          # en los paños cerrados, u de 0 a .5 es su izquierda: el lado del ojo ámbar, el del fuego
def bicolor(v0=.50, k1=.30, k2=.24): return lambda u, v, c, n: (lambda t, q: mz(t[2], t[1], min(1, q*1.6)) if q < .62 else mz(t[1], t[0], (q - .62)*.9))(MF if media(u) else MH, min(1, max(0, v0 + k1*n[1] + k2*n[2])))
LLAMAS = [(0, 1.9), (.26, 1.05), (.52, .62), (.62, -.10), (.44, -.72), (0, -1), (-.46, -.74), (-.62, -.16), (-.40, .30), (-.44, .86), (-.14, .62)]
def copo(m, f, u0, v0, r, esc, col, mat='Tela', alto=.007, **k):
    for i in range(6):
        for P in ([(-.065, .06), (.065, .06), (.05, 1), (-.05, 1)], [(.03, .50), (.34, .80), (.28, .87), (.0, .62)], [(-.03, .50), (-.34, .80), (-.28, .87), (.0, .62)]): bordado(m, f, P, u0, v0, r, esc, col, alto, mat, giro_=60*i, **k)
def carambano(u, n=26): t = (u*n) % 1.0; return max(0, 1 - abs(t - .5)*2)

def sombrero(m, E, vi):
    """CASCO. El sombrero de la noche: la punta quebrada de tanto asomarse a mirar plumas, las orejas afuera y, en la cinta, la primera pluma: con ella escribe."""
    m.pieza('Sombrero', (0, 0, 0)); q = lambda *x: E.mundo('Cabeza', H_(*x)); g = lambda *x: E.giro('Cabeza', V(*x)); O = q(0, .232, -.036); N = uni(g(.075, 1, -.215)); S = uni(cruz(N, g(0, 0, 1))); F = cruz(S, N); nc = 60; k = KC
    P = [[O + (S*math.sin(a)*1.04 + F*math.cos(a))*r*k + N*k*(.052*math.sin(2*a + .7)*s*s - .050*s*s*(1 + .5*math.cos(a - 2.6)) + .012*math.sin(5*a)*s*s) for a in (2*math.pi*j/nc for j in range(nc))] for s, r in ((0, .150), (0, .262), (.10, .306), (.30, .372), (.52, .444), (.76, .516), (1.0, .580))]
    ala = Lienzo(P, lambda p: N, True, .014); ala.teje(m, lambda u, v, c, n: mz(PM[4], PM[2], min(1, max(0, .40 + .45*n[1] + .2*n[2]))), forro=lambda u, v, c, n: mz((MF if media(u) else MH)[2], (MF if media(u) else MH)[1], min(1, .25 + .75*v))); R = ala.fila(.995)[0]; m.tubo(R, [.0135]*len(R), dorado(), 'Metal', n=6, tapas=(False, False)); galon(m, ala.fila(.80), .0055, .006, dorado(-.1), tapas=(False, False))
    eje = spl([O + N*.0, O + N*.150*k, O + (N*.310 - F*.020 + S*.010)*k, O + (N*.440 - F*.085 + S*.055)*k, O + (N*.500 - F*.190 + S*.140)*k, O + (N*.452 - F*.285 + S*.255)*k, O + (N*.335 - F*.325 + S*.340)*k], 30); secs = []; Sx = S
    for i, c in enumerate(eje):
        d = uni(eje[min(30, i + 1)] - eje[max(0, i - 1)]); Sx = uni(Sx - d*np.dot(Sx, d)); T_ = cruz(d, Sx); t = i/30; r = k*float(np.interp(t, (0, .10, .28, .46, .62, .80, .94, 1), (.300, .272, .206, .152, .108, .068, .032, .004)))*(1 + (.075*math.sin(i*2.05) if 4 < i < 29 else 0)); secs.append(np.array([c + (Sx*math.cos(a) + T_*math.sin(a))*r*(1 + .03*math.sin(3*a + i)) for a in (2*math.pi*(j + .5)/18 for j in range(18))]))
    m.loft(secs, lambda u, j, c, n: mz(PM[5] if u > .7 else PM[4], PM[2], min(1, max(0, .36 + .42*n[1] + .22*n[2]))), 'Tela', (False, True), .03, .02)
    def cono(a, t): i = min(29.999, t*30); j = int(i); b = i - j; A, B = secs[j], secs[j + 1]; x = (a % 1)*18; x0 = int(x) % 18; w = x - int(x); f_ = lambda Q: Q[x0]*(1 - w) + Q[(x0 + 1) % 18]*w; p = f_(A)*(1 - b) + f_(B)*b; ce = mz(eje[j], eje[j + 1], b); d = uni(eje[j + 1] - eje[j]); n = p - ce; return p, uni(uni(n - d*np.dot(n, d)) + d*.35)
    for a, t, r in ((.18, .22, .030), (.33, .34, .021), (.10, .40, .018), (.26, .15, .016), (.44, .20, .024), (.62, .30, .022), (.80, .20, .028), (.70, .42, .017), (.95, .32, .020), (.52, .42, .016), (.28, .50, .019), (.05, .22, .015)): p, n = cono(a, t); estrella(m, p + n*.003, r*k, .009, G0 if r > .02 else C0, 'Metal', 5 if r > .02 else 4, .42 if r > .02 else .30, eje=n)                     # las estrellas bordadas
    for h, r, w, col in ((.034, .296, .034, None),):                                                                   # la cinta: su mitad naranja y su mitad celeste
        A_ = [2*math.pi*i/48 for i in range(49)]; P = [O + (S*math.sin(a) + F*math.cos(a))*r*k + N*h*k for a in A_]; Nn = [uni(S*math.sin(a) + F*math.cos(a) + N*.25) for a in A_]; galon(m, (P[:25], Nn[:25]), w*k, .010, tinta(FU[3], FU[1], .45), 'Tela'); galon(m, (P[24:], Nn[24:]), w*k, .010, tinta(HI[3], HI[1], .45), 'Tela')
        for dh in (-.036, .036): m.tubo([x + N*dh*k + n*.003 for x, n in zip(P, Nn)], [.0085]*49, dorado(), 'Metal', n=5, tapas=(False, False))
    b = O + F*.306*k + N*.036*k; e = uni(F + N*.22); disco(m, b, e, .052*k, .011, G1, n=18, col_canto=G2); M_ = lambda x, y: b + e*.012 + S*x*k + uni(N - e*np.dot(N, e))*y*k                                 # la hebilla: medio sol, media luna
    f = superficie(lambda x, y: M_(x, y), lambda x, y: b - e); bordado(m, f, [(math.sin(t)*.95, math.cos(t)*.95) for t in np.linspace(0, math.pi, 12)], 0, 0, .040, (1, 1), FU[2], .009, 'Tela', .02, .02, sube=1.0); bordado(m, f, [(-math.sin(t)*.95, math.cos(t)*.95) for t in np.linspace(0, math.pi, 12)], 0, 0, .040, (1, 1), HI[2], .009, 'Tela', .02, .02, sube=1.0); estrella(m, b + e*.020, .024*k, .010, G0, 'Metal', 4, .34, eje=e)
    p = O + (S*.268 + F*.150)*k + N*.030*k; E.cono = (eje, O, N); suelta(m, E, 'PlumaG', p, 'Sombrero'); primera(m, p, S*.62 + N*.85 - F*.62, S*.72 + F*.60 + N*.1, .56*k, .066*k, .34)                                                          # la pluma
    t = eje[-1]; suelta(m, E, 'Colgante', t, 'Sombrero'); [aro(m, t - Y*(.014 + .016*i), X if i % 2 else Z, .0095, .003, G1, n=8, n2=4) for i in range(3)]; cr = t - Y*.108; doble_cristal(m, cr, Y, S, .046, .024); m.punta = cr

def doble_cristal(m, c, a, s, h, r):
    """Un cristal partido al medio: brasa de un lado, hielo del otro."""
    a, s = uni(a), uni(np.asarray(s, float) - uni(a)*np.dot(s, uni(a))); n = cruz(a, s)
    for sg, (m1, m2) in ((1, ('LlamaN', 'LlamaA')), (-1, ('HieloC', 'Hielo'))):
        an = [math.radians(x)*sg for x in (0, 45, 90, 135, 180)]; q = lambda u, f: [c + a*h*u + (s*math.sin(abs(t))*sg + n*math.cos(t))*r*f for t in an]; F = [q(-1, .02), q(-.35, 1), q(.35, 1), q(1, .02)]
        for i in range(3):
            for j in range(4): Q = np.array([F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]]); nn = np.cross(Q[2] - Q[0], Q[3] - Q[1]); nn = uni(nn); ref = Q.mean(0) - c; Q, nn = (Q, nn) if np.dot(nn, ref) > 0 else (Q[::-1], -nn); m.cara(Q, nn, V(1, 1, 1), (m1, m2)[(i + j) % 2])

def cuerpo_mago(m, E, pe, vi, capa_=True):
    """ARMADURA. La túnica partida en dos: su izquierda, la del ojo ámbar, arde; su derecha, la del azul, se congela. En la espalda, medio sol y media luna con nieve."""
    m.pieza('Tunica', (0, 0, 0)); L = Lienzo(tunica(E, pe, .785, vuelo=.075, A=.011), desde_eje(E), True, .012); L.teje(m, bicolor(), forro=PM[4]); galon(m, L.fila(.978), .017, .008, dorado(), tapas=(False, False)); [galon(m, L.columna(u, .03, .97), .010, .008, dorado()) for u in (.0005, .5)]; esc = (1.35, .60)
    for sg, l in ((1, 'D'), (-1, 'I')):
        P, eje = manga_en(m, E, l, *manga(E, sg, r1=.212, cae=.20)); T_ = MF if sg > 0 else MH; I = FU if sg > 0 else HI; M = Lienzo(P, eje_de(eje), True, .011); M.teje(m, lambda u, v, c, n: mz(T_[2], T_[1], min(1, max(0, .45 + .38*n[1] + .22*n[2]))) if n[1] < .35 else mz(T_[1], T_[0], min(1, max(0, (n[1] - .35)*.8))), forro=lambda u, v, c, n: mz(I[3], I[1], min(1, max(0, v*1.25 - .30)))); galon(m, M.fila(.978), .017, .008, dorado(), tapas=(False, False)); esm = (1.25, .55)
        for i in range(9):                                                                                             # en el puño, llamas de un lado y copos del otro
            u = (i + .5)/9
            if sg > 0: bordado(m, M.f, LLAMAS, u, .890, .036*(1 if i % 2 else .78), esm, FU[2], .006, du=.03, dv=.05); bordado(m, M.f, LLAMAS, u, .905, .020*(1 if i % 2 else .78), esm, FU[0], .010, du=.03, dv=.05)
            elif i % 2 == 0: copo(m, M.f, u, .865, .042, M.esc(u, .865), HI[0], du=.04, dv=.06, alza=.005)
            else: bordado(m, M.f, [(0, 1), (.30, 0), (0, -1), (-.30, 0)], u, .870, .024, esm, HI[1], .006, du=.03, dv=.05)
    if capa_:
        m.pieza('Capa', (0, 0, 0)); E.capa = capa(E, pe, vi=vi); K_ = Lienzo(E.capa, lambda p: E.giro('Pecho', V(0, .1, -1)), False, .013); K_.teje(m, lambda u, v, c, n: mz(PM[5], PM[3], min(1, max(0, .40 + .4*n[1] - .30*n[2]))), forro=lambda u, v, c, n: mz(PM[2], PM[1], .4))
        PN = [K_.columna(0, 0, 1, 16), K_.fila(1, 0, 1, 40), K_.columna(1, 0, 1, 16)]; [galon(m, z, .013, .008, dorado()) for z in PN]; r = .132
        cir = lambda k, a0, a1, n=18: [(math.sin(t)*k, math.cos(t)*k) for t in np.linspace(math.radians(a0), math.radians(a1), n)]
        g = K_.plano(.5, .47, E.giro('Pecho', X), E.giro('Pecho', Y)); kw = dict(du=.022, dv=.022, sube=1.0); un = (1, 1)                    # x > 0 es su izquierda: el lado del fuego
        bordado(m, g, cir(1.0, 0, 360, 33)[:-1], 0, 0, r*1.13, un, dora, .008, 'Metal', **kw); bordado(m, g, cir(1.0, 0, 180), 0, 0, r, un, rgb('#a8246a'), .003, 'Tela', alza=.008, **kw); bordado(m, g, cir(1.0, 180, 360), 0, 0, r, un, rgb('#2b2a9a'), .003, 'Tela', alza=.008, **kw)
        for i in range(5): t = math.radians(18 + 36*i); d = V(math.sin(t), math.cos(t), 0); s2 = V(d[1], -d[0], 0); bordado(m, g, [tuple((d*.52 + s2*.17)[:2]), tuple((d*(.97 if i % 2 == 0 else .86))[:2]), tuple((d*.52 - s2*.17)[:2])], 0, 0, r, un, FU[2] if i % 2 else FU[1], .006, 'Tela', alza=.012, **kw)
        bordado(m, g, cir(.46, 0, 180, 12), 0, 0, r, un, FU[1], .006, 'Tela', alza=.012, **kw); bordado(m, g, cir(.28, 0, 180, 10), 0, 0, r, un, FU[0], .005, 'Tela', alza=.018, **kw)                    # medio sol
        bordado(m, g, cir(.88, 186, 354, 18) + [(x*.52 - .02, y*.86) for x, y in cir(.88, 350, 190, 16)], 0, 0, r, un, HI[0], .006, 'Tela', alza=.012, **kw); copo(m, g, -.25*r, .02*r, r*.30, un, HI[1], du=.02, dv=.02, alza=.013, sube=1.0)                             # media luna, con nieve
        for x, y, k in ((-1.7, .9, 1), (-1.45, -.7, .7), (1.6, .8, .8), (1.75, -.3, 1), (-1.9, .1, .6), (1.35, -1.25, .7), (-1.2, -1.45, .9), (-.55, 1.42, .6), (.62, 1.40, .8)): p, n = g(x*r, y*r); estrella(m, p + n*.002, .019*k, .007, G0, 'Metal', 4, .32, eje=n)

def capa(E, pe, largo=.74, medio=.47, nc=29, nf=15, a0=68, sale=.10, vi=V(0, 0, 0), pl=5, A=.016, mg=.052, y0=1.318):
    """Una capa de cola de golondrina: corta al medio, por donde sale la cola, y larga en las dos puntas."""
    P = np.zeros((nf, nc, 3)); T = lambda *x: E.mundo('Pecho', V(*x)); gi = lambda *x: E.giro('Pecho', V(*x))
    for j in range(nc):
        x = -1 + 2*j/(nc - 1); a = math.radians(180 - a0*x); d = V(math.sin(a), 0, math.cos(a)); p = T(d[0]*.275, y0 + .030*abs(x), -.005 + d[2]*.232); D = uni(gi(d[0]*.55, 0, d[2])); L = medio + (largo - medio)*suave(min(1, abs(x)*1.25)) - .10*max(0, abs(x) - .80)/.20
        for i in range(nf): t = i/(nf - 1); q = p + D*(.020 + sale*t**.9 + A*(.2 + t)*math.cos(x*math.pi*pl)) - Y*L*t + X*x*.05*t + vi*t*t*.8; P[i, j] = pe.fuera(q, mg*min(1, .4 + 2*t))[0]
    for _ in range(2): P[1:, 1:-1] = P[1:, 1:-1]*.6 + (P[1:, 2:] + P[1:, :-2])*.2
    return P

def farolito(m, p, tipo, k=1.0):
    """Un frasco con un elemento adentro: una llama, una nevada o un rayo. De vidrio solo se ven los cantos, si no taparía lo de adentro."""
    h, r = .098*k, .036*k; m.loft([ovalo(p + Y*u, X, Z, rr, rr, n=10, p=2) for u, rr in ((.0, r*.55), (.010, r*1.02), (.020, r*1.02), (.030, r*.8), (.036, r*.3))], dorado(), 'Metal'); b = p - Y*h; m.loft([ovalo(b + Y*u, X, Z, rr, rr, n=10, p=2) for u, rr in ((-.012, r*.86), (-.004, r*1.05), (.006, r*1.02), (.010, r*.9))], dorado(-.1), 'Metal')
    for a in range(6): t = 2*math.pi*(a + .5)/6; e = V(math.cos(t), 0, math.sin(t)); m.tubo([p + e*r*.90, p - Y*h*.5 + e*r*1.06, b + e*r*.92], [.0030*k]*3, HI[0], 'Metal', n=4)
    c = p - Y*h*.5
    if tipo == 'fuego': llamita(m, b + Y*.012*k, .078*k)
    elif tipo == 'hielo':
        for i in range(3): a = math.pi*i/3; m.tubo([c - V(math.cos(a), math.sin(a), .15)*.027*k, c + V(math.cos(a), math.sin(a), .15)*.027*k], [.0042*k]*2, V(1, 1, 1), 'HieloC', n=4)
        [bola(m, c + V(.018*math.sin(i*2.4), -.030 + .011*i, .016*math.cos(i*2.4))*k, .0048*k, V(1, 1, 1), 'LuzB', n=5) for i in range(6)]
    else: m.tubo([c + V(*x)*k for x in ((-.008, .038, 0), (.012, .012, .006), (-.010, .004, .002), (.010, -.036, 0))], [.0052*k, .0062*k, .0062*k, .0010], V(1, 1, 1), 'Chispa', n=4, jit=0)

def piernas_mago(m, E, pe, vi, fal):
    """PANTALONES. La falda de la túnica: el ruedo termina en llamas de un lado y en carámbanos del otro. En el cinto, tres frascos y el cuaderno."""
    m.pieza('Falda', (0, 0, 0)); L = Lienzo(fal, desde_eje(E), True, .012); L.teje(m, lambda u, v, c, n: bicolor(.44)(u, v, c, n) if v < .955 or media(u) else HI[1], forro=PM[4]); esc = (2.3, .74); az = random.Random(6); [galon(m, L.columna(u, .02, .99), .010, .008, dorado()) for u in (.0005, .5)]
    for i in range(13):                                                                                                # llamas que suben desde el ruedo: tres capas de tela
        u = (i + .5)/13*.5; k = (1.0, .66, .86, .58)[i % 4]
        for r, dy, col, al in ((.088, .885, FU[3], .006), (.066, .905, FU[2], .010), (.042, .925, FU[1], .014), (.021, .940, FU[0], .018)): bordado(m, L.f, LLAMAS, u, dy + (1 - k)*.05, r*k, esc, col, al, du=.0125, dv=.04, lado=1 if i % 2 else -1)
    for i in range(5): u_, v_ = .5 + (i + .5)/5*.5, .800 + .04*(i % 2); copo(m, L.f, u_, v_, .056 if i % 2 else .068, L.esc(u_, v_), HI[0], du=.0125, dv=.04, alza=.005)
    for i in range(6): p, n = L.f(.5 + (i + .15)/6*.5, .70 + .06*((i*2) % 3)); m.gema(p, n, .012, .007, HI[1], 'Piel', n=4)
    galon(m, L.fila(.985, 0, .5), .010, .008, tinta(FU[2], FU[0], .5), 'Tela'); m.pieza('Cenidor', (0, 0, 0)); K_ = ceñidor(m, E, .955, .036, .052, lambda u, v, c, n: mz(L3, L1, min(1, max(0, .5 + .4*n[1] + .1*n[2]))), mat='Cuero', borde=dorado()); f = K_.f; p, n = f(0, .5); up = uni(Y - n*n[1]); s = cruz(up, n)
    disco(m, p + n*.006, n, .062, .012, G1, n=18, col_canto=G2); g = superficie(lambda x, y: p + n*.018 + s*x + up*y, lambda x, y: p - n); bordado(m, g, [(math.sin(t), math.cos(t)) for t in np.linspace(0, math.pi, 12)], 0, 0, .048, (1, 1), FU[2], .005, du=.02, dv=.02, sube=1.0); bordado(m, g, [(-math.sin(t), math.cos(t)) for t in np.linspace(0, math.pi, 12)], 0, 0, .048, (1, 1), HI[2], .005, du=.02, dv=.02, sube=1.0); patita(m, g, 0, 0, .030, (1, 1), dora, mat='Metal', du=.02, dv=.02, sube=1.0, alza=.005)
    m.pieza('Colgados', (0, 0, 0)); ang = lambda g_: f((g_/360) % 1, .9)
    for z, (g_, t, k) in enumerate(((40, 'fuego', 1.15), (60, 'rayo', 1.0), (80, 'hielo', 1.1))): p, n = ang(g_); suelta(m, E, f'Frasco{z}', p + n*.024, 'Cenidor'); b = p + n*.040 - Y*.060; m.tubo([p + n*.006, p + n*.034 - Y*.014, b + Y*.030], [.006]*3, L1, 'Cuero', n=5); farolito(m, b, t, k)
    p, n = ang(-48); c = p + n*.046 - Y*.105; e = uni(cruz(Y, n)); suelta(m, E, 'Cuaderno', p + n*.020, 'Cenidor'); m.tubo([p + n*.004, p + n*.036, c + Y*.070], [.006]*3, L1, 'Cuero', n=5)                                                    # el cuaderno, lleno de papelitos
    m.caja(c, e, Y, n, (.058, .074, .020), C1, 'Tela', b=.10); [m.caja(c + n*z, e, Y, n, (.063, .079, .0045), PM[2], 'Cuero', b=.10) for z in (.021, -.021)]; m.caja(c - e*.060, e, Y, n, (.006, .079, .024), PM[3], 'Cuero', b=.10); m.caja(c + e*.030 + n*.024, e, Y, n, (.030, .010, .004), G1, 'Metal'); estrella(m, c + n*.026 + Y*.034 - e*.004, .024, .007, G0, 'Metal', 5, .42, eje=n)
    [m.caja(c + Y*.078 + e*x + n*z, e, Y, n, (.011, .017, .0012), co, 'Tela') for x, z, co in ((-.028, .008, FU[1]), (.004, -.006, HI[1]), (.030, .004, C0))]

def descalza(m):
    """Con el zapato cerrado, los dedos quedan adentro: si no, asoman por la punta."""
    for l in 'DI': m.piezas['Garra' + l]['caras'] = []; m.piezas['Pie' + l]['caras'] = []
def babucha(m, E, l):
    """ZAPATOS. Una babucha de fuego y otra de hielo, con la punta enroscada, y calcetines a rayas."""
    m.pieza('Zapato' + l, (0, 0, 0)); q, g = pie_de(E, l); I = FU if l == 'D' else HI
    for j in range(6): y = .122 + .028*j; an = np.linspace(0, 2*math.pi, 17); r = .066 + .003*(j > 3); galon(m, ([q(math.cos(a)*r, y, -.034 + math.sin(a)*r*1.10) for a in an], [g(math.cos(a), .05, math.sin(a)) for a in an]), .0155, .010, tinta(PM[3], PM[2], .5) if j % 2 == 0 else tinta(C2, C0, .6), 'Tela', tapas=(False, False))
    S_ = [(-.128, .058, .050, .046, .040), (-.105, .066, .078, .062, .056), (-.050, .070, .088, .074, .060), (.020, .064, .098, .070, .055), (.090, .056, .108, .056, .048), (.140, .054, .092, .046, .044), (.176, .062, .058, .034, .034), (.196, .082, .034, .024, .026)]
    m.loft([ovalo(q(0, y, z), g(1, 0, 0), g(0, 1, 0), a, b, c_, n=14, p=2.4, fase=.5) for z, y, a, b, c_ in S_], lambda u, k, c, n: mz(I[3], I[2], min(1, max(0, .45 + .6*n[1]))) if n[1] < .7 else mz(I[2], I[1], .5), 'Tela', (True, True), .03); P = spl([q(0, .078, .186), q(0, .112, .224), q(0, .158, .222), q(0, .178, .186), q(0, .158, .164)], 12); m.tubo(P, [.028*(1 - i/12)**.7 + .009 for i in range(13)], lambda u, k, c, n: mz(I[3], I[1], min(1, .3 + .7*u)), 'Tela', n=8); bola(m, q(0, .150, .158), .0165, G0, 'Metal', n=8)
    suela(m, q, tinta(L3, L1, .5), .104, (-.132, .165)); m.tubo([q(math.cos(a)*.074, .118 + .014*math.cos(a*2), -.030 + math.sin(a)*.090) for a in np.linspace(0, 2*math.pi, 21)], [.0100]*21, dorado(), 'Metal', n=6, tapas=(False, False))
    for sg in (1, -1): p = q(sg*.074, .078, .045); m.gema(p, g(sg*.9, .5, .1), .015, .009, I[0], 'Piel', n=6)

def baston_mago(m, G_, a, f, k=1.0, base=None, brilla=1.0, E=None):
    """ARMA. Dos ramas que crecieron abrazadas y arriba se separan en un aro. Adentro, una brasa y un hielo que no se tocan: entre los dos salta la chispa."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = cruz(a, f); base = base if base is not None else -1.0; q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Mandoble', (0, 0, 0)); az = random.Random(2); top = .56*k; R_ = .172*k; cu = top + R_*.98
    for sg, (co, cl) in ((1, (L3, L1)), (-1, (rgb('#33304f'), rgb('#6d6a9c')))):
        P = [q(u, sg*.0165*math.cos((u - top)*15), sg*.0165*math.sin((u - top)*15)) for u in np.linspace(base, top, 40)]; P += [q(cu - R_*math.cos(t)*1.08, sg*(R_*math.sin(t)*(1 if t < 2.6 else .96) + .0165*(1 - min(1, t*2))), 0) for t in np.linspace(.18, 2.72, 15)]; P += [q(cu + R_*1.12, sg*R_*.52, 0), q(cu + R_*1.36, sg*R_*.60, 0)]; K = len(P); r = [(.0195 if i < 40 else mz(.0215, .012, min(1, (i - 40)/14)))*k*(1 + .10*math.sin(i*1.9 + sg)) for i in range(K)]; r[-1] = .002; r[-2] = .008*k; m.tubo(P, r, lambda u, kk, c, nn: mz(co, cl, min(1, max(0, .45 + .35*nn[1] + .3*nn[2]))), 'Cuero', n=7, jit=.04)
        for t in (.75, 1.45, 2.15): b = q(cu - R_*1.08*math.cos(t), sg*R_*math.sin(t)); m.mechon(b, uni(a*(-math.cos(t)) + f*sg*math.sin(t) + a*.6), .060*k, .013*k, .013*k, co, cl, arriba=n, quilla=.9, mat='Cuero')                                  # espinas
    for u, w in ((base + .03, .042), (base + .075, .038), (-.11, .040), (.11, .040), (top - .02, .043), (top - .06, .040)): aro(m, q(u), a, w*k*.88, .0095*k, dorado(), n=14, n2=5, arriba=f)
    [aro(m, q(-.095 + .021*i), a, .0345*k, .0095*k, PM[2] if i % 2 else PM[3], 'Tela', n=10, n2=5, arriba=f) for i in range(10)]; c = q(cu)
    for sg, (m1, m2, m3) in ((1, ('LlamaN', 'LlamaA', 'LlamaB')), (-1, ('Hielo', 'HieloC', 'LuzB'))):                        # la brasa y el hielo
        suelta(m, E, 'Brasa' if sg > 0 else 'Cristal', c, 'Mandoble')
        for (x, u, h, w, ti) in ((.066, 0, .098, .034, 6), (.112, -.030, .054, .021, 28), (.104, .046, .046, .018, -22)):
            d = uni(a + f*sg*math.sin(math.radians(ti))); p = c + f*sg*x*k + a*u*k; S_, N_ = marco(d, n); an = [2*math.pi*(i + .5)/6 for i in range(6)]; F = [[p + d*h*k*z + (S_*math.cos(t) + N_*math.sin(t))*w*k*e for t in an] for z, e in ((-1, .03), (-.45, 1), (.40, .86), (1, .03))]
            for i in range(3):
                for j in range(6): j2 = (j + 1) % 6; Q = np.array([F[i][j], F[i][j2], F[i + 1][j2], F[i + 1][j]]); nn = uni(np.cross(Q[2] - Q[0], Q[3] - Q[1])); Q, nn = (Q, nn) if np.dot(nn, Q.mean(0) - p) > 0 else (Q[::-1], -nn); m.cara(Q, nn, V(1, 1, 1), (m1, m2, m1, m3)[(j + i*2) % 4])
    suelta(m, E, 'Chispazo', c, 'Mandoble')
    for P, r in ((((.034, .02), (.012, .045), (.004, .008), (-.018, .026), (-.034, -.006)), .0055), (((.030, -.036), (.010, -.022), (.002, -.050), (-.030, -.040)), .0042)): m.tubo([c + f*x*k + a*u*k + n*.004 for x, u in P], [r*k]*len(P), V(1, 1, 1), 'Chispa', n=4, jit=0)
    m.luz_arma = c; return c


# ------------------------------------------------------------------------------ ARQUERO: bosque, cuero y plumas de halcón
HOJA = ((0, .16), (.14, .60), (.32, .94), (.48, 1.0), (.66, .84), (.82, .52), (.93, .22), (1, .03))
PH = tuple(rgb(c) for c in ('#fff4dc', '#e0b67a', '#8a5a34', '#4f301f'))                                             # las plumas que va botando el halcón
AZ = tuple(rgb(c) for c in ('#c3d3e8', '#7d95b8', '#4c6188', '#2c3a5c', '#1a2340'))                                    # el lomo del halcón
DISENO = dict(C=(C0, C1, C2, C3), B=(B0, B1, B2, B3, B4), G=(G0, G1, G2, G3), L=(L0, L1, L2, L3), V=(V0, V1, V2, V3, V4), PM=PM, MF=MF, MH=MH, PH=PH)      # los de «superior», para volver a ellos
def barrada(u, x): return PH[3] if u > .93 else (PH[2] if int(u*7.5 + abs(x)*.9) % 2 else mz(PH[1], PH[0], min(1, .3 + u)))
def hoja(m, P, N, w, a, b, vena=None, **k): pluma(m, P, N, w, lambda u, x: mz(a, b, min(1, .15 + .9*u))*(1.0 if x > 0 else .86), V0 if vena is None else vena, perfil=HOJA, comba=k.pop('comba', .28), g=.008, **k)

def capucha(m, E, vi):
    """CASCO. Capucha de fieltro con el borde cortado en hojas, las orejas afuera y la punta larga, que termina en un cascabel sin bolita: para que suene, pero no espante."""
    m.pieza('Capucha', (0, 0, 0)); q = lambda *x: E.mundo('Cabeza', H_(*x)); g = lambda *x: E.giro('Cabeza', V(*x)); nc, nf = 31, 19; A0 = 118
    ce = spl([(0, .000, .075), (0, .020, -.060), (0, .012, -.210), (.012, -.040, -.340), (.050, -.140, -.440), (.110, -.255, -.500), (.185, -.345, -.500)], 40); P = np.zeros((nf, nc, 3))
    for i in range(nf):
        t = i/(nf - 1); k = t*40; a = int(min(39, k)); c_ = mz(ce[a], ce[a + 1], k - a); d = uni(ce[min(40, a + 2)] - ce[max(0, a - 2)]); up = uni(Y - d*np.dot(Y, d)) if abs(d[1]) < .96 else uni(-Z - d*np.dot(-Z, d)); up = uni(up + (-Z)*max(0, -d[1])*.8); up = uni(up - d*np.dot(up, d)); rx_, ry_ = (float(np.interp(t, (0, .14, .34, .54, .72, .88, 1), z)) for z in ((.352, .372, .350, .235, .120, .055, .012), (.318, .345, .335, .235, .120, .055, .012))); ab = float(np.interp(t, (0, .34, .60, 1), (A0, A0, 175, 180)))
        for j in range(nc): b = math.radians(-ab + 2*ab*j/(nc - 1)); w = c_ + V(1, 0, 0)*math.sin(b)*rx_ + up*math.cos(b)*ry_ + up*(.010*math.sin(7*b + 5*t) if t > .2 else 0); P[i, j] = q(*w)
    cen = np.array([q(*x) for x in ce]); L = Lienzo(P, lambda p: p - cen[np.argmin(((cen - p)**2).sum(1))], False, .014); L.teje(m, lambda u, v, c, n: mz(V4, V2, min(1, max(0, .36 + .42*n[1] + .22*n[2]))), forro=lambda *z: V4, mat='Tela')
    n_ = 17
    for i in range(n_):                                                                                                # el borde, cortado en hojas que se doblan hacia atrás
        u = (i + .5)/n_; p, n = L.f(u, .02); p2, _ = L.f(u, .16); d = uni(p2 - p); P2 = [p + d*.026 + n*.014, p - d*.004 + n*.030, p - d*.040 + n*.046, p - d*.074 + n*.074] if i % 2 else [p - d*.012 + n*.010, p + n*.022 + d*.020, p + n*.026 + d*.070, p + n*.020 + d*.122]; hoja(m, spl(P2, 6), [n]*7, .036, *((V2, V1) if i % 2 else (V3, V2)), V0)
    m.tubo([x + n*.002 for x, n in zip(*L.fila(0, 0, 1, 36))], [.0095]*37, tinta(V3, V1, .5), 'Tela', n=6); [m.gema(L.f(u, .0)[0] + L.f(u, .0)[1]*.012 + g(0, 0, .010), g(0, 0, 1), .0105, .007, G0, 'Metal', n=6) for u in np.linspace(.14, .86, 9)]
    for i in range(9):                                                                                                 # la costura de atrás: una rama con sus hojas, desde la frente hasta la punta
        v0 = .16 + .082*i; p, n = L.f(.5, v0); p1, _ = L.f(.5, min(.98, v0 + .07)); d = uni(p1 - p); s = cruz(n, d); k = 1.0 - .055*i
        for e in (1, -1): D = uni(d*.72 + s*e*.80); hoja(m, spl([p + n*.006, p + D*.075*k + n*.030*k, p + D*.165*k + n*.012*k], 6), [uni(n + s*e*.25)]*7, .046*k, *((V2, V1) if (i + (e > 0)) % 2 else (V1, V0)), V0)
        m.tubo([p + n*.008, p1 + n*.008], [.0085*k, .0080*k], L1, 'Cuero', n=5)
    for sg in (1, -1):                                                                                                 # el ojal de cada oreja
        l = 'D' if sg > 0 else 'I'; b = V(*H_(sg*.170, .178, -.035)); U = uni(V(sg*.20, 1, -.03)); N = uni(V(sg*.34, .02, 1) - U*np.dot(V(sg*.34, .02, 1), U)); W = np.cross(U, N)*sg; o = lambda t, e: E.mundo('Oreja' + l, b + (U*.425*(.27 + .10*math.cos(e)*0) + W*(.150*math.cos(e) + .012) + N*(.050*math.sin(e) - .012))*KC); R = [o(0, e) for e in np.linspace(0, 2*math.pi, 21)]; m.tubo(R, [.0125]*21, tinta(V3, V1, .5), 'Tela', n=6, tapas=(False, False))
    E.punta = cen; suelta(m, E, 'PlumasC', L.f(.715, .11)[0], 'Capucha')
    for (u, v), d, L_ in (((.70, .10), (.75, .85, -.62), .30), ((.735, .13), (.95, .55, -.70), .24)): p, n = L.f(u, v); D = uni(g(*d)); P2 = spl([p + n*.012, p + D*L_*.5 + n*.02, p + D*L_ - n*.02], 7); pluma(m, P2, [uni(g(.2, .3, 1))]*8, .034, barrada, PH[0], comba=.2, muescas=((.5, 1),))                                  # dos plumas de halcón
    t = P[-1, nc//2]; suelta(m, E, 'Cascabel', t, 'Capucha'); bola(m, t - Y*.022, .028, G1, 'Metal', n=9); aro(m, t - Y*.022, Y, .0285, .004, G2, n=10, n2=4); m.gema(t - Y*.045, -Y, .010, .004, U1, 'Piel', n=6)

def carcaj(m, E, tronco_):
    """El carcaj, con flechas emplumadas con lo que fue encontrando. La dorada con la punta azul no la dispara nunca: es la primera."""
    m.pieza('Carcaj', (0, 0, 0)); T = lambda *x: E.mundo('Pecho', V(*x)); a, b = T(.135, .930, -.318), T(-.300, 1.395, -.292); d = uni(b - a); S = uni(cruz(d, Z)); N = cruz(S, d); L_ = float(np.linalg.norm(b - a)); q = lambda u, x=0.0, z=0.0: a + d*u*L_ + S*x + N*z
    m.loft([ovalo(q(u), S, N, r, r*.86, n=12, p=2.2, fase=.5) for u, r in ((-.02, .040), (.02, .062), (.20, .070), (.55, .077), (.90, .088), (1.0, .092))], lambda u, k, c, n: mz(L3, L1, min(1, max(0, .45 + .4*n[1] - .25*n[2]))), 'Cuero', (True, False)); m.loft([ovalo(q(u), S, N, r, r*.86, n=12, p=2.2, fase=.5) for u, r in ((1.0, .090), (.82, .078))], L3*.4, 'Cuero', (False, True), hueco=True)
    for u, r in ((.03, .066), (.24, .074), (.86, .090), (.985, .094)): m.tubo([q(u) + (S*math.cos(t) + N*.86*math.sin(t))*r for t in np.linspace(0, 2*math.pi, 21)], [.0088]*21, dorado(), 'Metal', n=5, tapas=(False, False))
    for x, u0 in ((0, .34), (.0, .52), (.0, .70)): c = q(u0, 0, .073 if N[2] < 0 else -.073); n = uni(N if N[2] < 0 else -N); hoja(m, spl([c, c + d*.045 + n*.006, c + d*.085], 5), [n]*6, .026, G2, G0, G3, mat='Metal', comba=.1)
    az = random.Random(3)
    for i, (x, z, h, tipo) in enumerate(((.034, .022, .20, 0), (-.032, .028, .22, 1), (.006, -.034, .18, 2), (-.040, -.022, .16, 3), (.042, -.018, .15, 1), (.000, .010, .315, 9))):
        o = uni(d + S*x*1.3 + N*z*1.3); p0 = q(.86, x, z); p1 = q(1.0, x*1.15, z*1.15) + o*h; m.tubo([p0, p1], [.0062, .0062], C1 if tipo != 9 else G1, 'Cuero' if tipo != 9 else 'Metal', n=5); m.tubo([p1 - o*.006, p1 + o*.012], [.0085, .0075], G1, 'Metal', n=5); co = ((R1, R0), (V2, V0), (C2, C0), (AZ[2], AZ[0]))[tipo] if tipo != 9 else None
        for k in range(3):
            t = 2*math.pi*k/3 + i; e = S*math.cos(t) + N*math.sin(t); Lf = .135 if tipo != 9 else .185; W_ = .030 if tipo != 9 else .040; P2 = spl([p1 - o*Lf*(1 - u) + e*W_*.55*f for u, f in ((0, .35), (.4, .85), (.75, 1.0), (1.0, .7))], 6); pluma(m, P2, [uni(cruz(o, e))]*7, W_*.62, (lambda u, x_, c_=co: mz(c_[0], c_[1], min(1, .2 + u))) if co else (lambda u, x_: B1 if u > .66 else mz(G2, G0, min(1, .4 + u))), G1 if co else C0, 'Tela' if co else 'Metal', comba=.05, g=.005)
    return q

def cuerpo_arquero(m, E, pe, vi):
    """ARMADURA. Túnica verde, coraza de cuero acordonada, un hombro cubierto con plumas de halcón, el guante de cetrería, la muñequera del arco y el carcaj."""
    f = tronco(E); m.pieza('Tunica', (0, 0, 0)); verde = lambda u, v, c, n: mz(V4, V2, min(1, max(0, .40 + .40*n[1] + .24*n[2]))); L = Lienzo(tunica(E, pe, .800, vuelo=.070, A=.010), desde_eje(E), True, .012); L.teje(m, verde, forro=V4)
    m.pieza('Coraza', (0, 0, 0)); P = np.array([[(lambda p, n: p + n*(.044 + .006*math.sin(math.pi*h)))(*f(360*j/48, 1.265 + (.945 - 1.265)*h)) for j in range(48)] for h in np.linspace(0, 1, 9)]); K_ = Lienzo(P, desde_eje(E), True, .012); K_.teje(m, lambda u, v, c, n: mz(L3, L1, min(1, max(0, .44 + .42*n[1] + .24*n[2]))) if n[1] < .6 else L1, mat='Cuero'); [m.tubo(K_.fila(v)[0], [.0095]*49, dorado(), 'Metal', n=5, tapas=(False, False)) for v in (.01, .99)]
    for sg in (1, -1): galon(m, K_.columna((sg*17/360) % 1, .02, .98), .008, .007, dorado(-.05)); galon(m, K_.columna((sg*58/360) % 1, .02, .98), .006, .006, tinta(L2, L0, .5), 'Cuero')
    for i in range(5):                                                                                                 # el cordón, cruzado
        v0, v1 = .12 + .17*i, .12 + .17*(i + 1)
        for sg in (1, -1): p0, n0 = K_.f((sg*11/360) % 1, v0); p1, n1 = K_.f((-sg*11/360) % 1, min(.97, v1)); m.tubo([p0 + n0*.004, (p0 + p1)/2 + n0*.013, p1 + n1*.004], [.0062]*3, C1, 'Tela', n=5); disco(m, p0 + n0*.003, n0, .0095, .004, G1, n=8)
    m.pieza('Correa', (0, 0, 0)); PN = [f(float(np.interp(t, (0, .5, 1), (-62, -4, 62))), float(np.interp(t, (0, .5, 1), (1.335, 1.165, .985)))) for t in np.linspace(0, 1, 15)]; galon(m, ([p + n*.066 for p, n in PN], [n for _, n in PN]), .026, .010, tinta(L3, L2, .55), 'Cuero'); PN = [f(float(np.interp(t, (0, .5, 1), (62, 120, 160))), float(np.interp(t, (0, .5, 1), (.985, .950, .940)))) for t in np.linspace(0, 1, 9)]; galon(m, ([p + n*.064 for p, n in PN], [n for _, n in PN]), .026, .010, tinta(L3, L2, .55), 'Cuero'); p, n = f(20, 1.095); disco(m, p + n*.080, n, .030, .008, G1, n=6)
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                # mangas cortas, cortadas en hojas
        P, eje = manga_en(m, E, l, *manga(E, sg, r0=.112, r1=.128, cae=.02, hasta=.10, nf=8)); M = Lienzo(P, eje_de(eje), True, .011); M.teje(m, verde, forro=V4)
        for i in range(9): u = (i + .5)/9; p, n = M.f(u, .96); p0, _ = M.f(u, .80); d = uni(p - p0); hoja(m, spl([p - d*.040 + n*.006, p + d*.010 + n*.012, p + d*.075 + n*.012], 5), [n]*6, .038, *((V2, V1) if i % 2 else (V3, V2)), V0)
        m.pieza('Guante' + l, (0, 0, 0)); D_, W_ = E.pos['Antebrazo' + l], E.pos['Mano' + l]; lado = E.giro('Antebrazo' + l, V(0, 0, 1)); d = uni(W_ - D_); S = uni(lado - d*np.dot(lado, d)); N = cruz(d, S); tubo_ = lambda t0, t1, r0, r1, nf=6: Lienzo([[mz(D_, W_, t0 + (t1 - t0)*i/(nf - 1)) + (S*math.cos(a) + N*math.sin(a))*(mz(r0, r1, i/(nf - 1)) + .004*math.sin(i*2.4)) for a in (2*math.pi*j/16 for j in range(16))] for i in range(nf)], eje_de([D_, mz(D_, W_, .5), W_]), True, .010)
        cu = lambda u, v, c, n: mz(L3, L0, min(1, max(0, .40 + .42*n[1] + .22*n[2])))
        if sg > 0:                                                                                                     # el guante del halcón: grueso, largo y todo rasguñado
            G_ = tubo_(.12, 1.06, .098, .072, 8); G_.teje(m, cu, mat='Cuero'); [m.tubo(G_.fila(v)[0], [.009]*17, dorado(), 'Metal', n=5, tapas=(False, False)) for v in (.02,)]; [galon(m, G_.fila(v), .008, .007, tinta(L3, L2, .5), 'Cuero', tapas=(False, False)) for v in (.34, .66)]
            for n_ in ('ManoD', 'DedosD', 'PuntasD', 'PulgarD'):
                for F_ in m.piezas[n_]['caras']: F_[2] = np.asarray(mz(L2, L0, min(1, max(0, .30 + .45*F_[1][1] + .2*F_[1][2])))); F_[3] = 'Cuero'
            for u, v in ((.20, .46), (.26, .50), (.32, .47), (.62, .80), (.68, .84)): m.tubo([G_.f(u, v)[0] + G_.f(u, v)[1]*.002, G_.f(u + .02, v + .12)[0] + G_.f(u, v)[1]*.002], [.0040, .0010], L3*.6, 'Cuero', n=4)
        else:
            G_ = tubo_(.34, .96, .084, .066); G_.teje(m, cu, mat='Cuero'); [m.tubo(G_.fila(v)[0], [.0085]*17, dorado(), 'Metal', n=5, tapas=(False, False)) for v in (.02, .98)]; [galon(m, G_.fila(v), .009, .007, tinta(L3, L2, .5), 'Cuero', tapas=(False, False)) for v in (.34, .66)]; p, n = G_.f(.25, .5); hoja(m, spl([p + n*.006 - d*.05, p + n*.012, p + n*.006 + d*.05], 5), [n]*6, .028, G2, G0, G3, mat='Metal', comba=.1)
    # la capita verde y, en el hombro del arco, las plumas del halcón
    m.pieza('Capa', (0, 0, 0)); E.capa = capa(E, pe, .60, .40, a0=74, sale=.085, vi=vi, A=.013, mg=.050); K2_ = Lienzo(E.capa, lambda p: E.giro('Pecho', V(0, .1, -1)), False, .012); K2_.teje(m, lambda u, v, c, n: mz(V4, V3, min(1, max(0, .45 + .4*n[1] - .35*n[2]))), forro=V2)
    for i in range(15): u = (i + .5)/15; p, n = K2_.f(u, .985); p0, _ = K2_.f(u, .90); d = uni(p - p0); hoja(m, spl([p - d*.055 + n*.004, p + d*.005 + n*.010, p + d*.080 + n*.004], 5), [n]*6, .036, *((V2, V1) if i % 2 else (V3, V2)), V0)
    for u0, gi_ in ((.17, 14), (.83, -14)): bordado(m, K2_.f, [(0, 1.5), (.22, 1.0), (.36, .40), (.34, -.20), (.20, -.62), (.03, -.80), (.03, -1.3), (-.03, -1.3), (-.03, -.80), (-.20, -.62), (-.34, -.20), (-.36, .40), (-.22, 1.0)], u0, .72, .085, K2_.esc(u0, .72), dora, .007, 'Metal', .03, .05, giro_=gi_, alza=.004)
    m.pieza('Hombro', (0, 0, 0)); c = E.mundo('HombroI', V(-.225, 1.345, -.010)); gi = lambda *x: E.giro('HombroI', V(*x)); az = random.Random(5); pp = Peine(capsulas(E))
    for j, (el, n, L_, w) in enumerate(((-4, 9, .235, .042), (20, 9, .215, .040), (46, 7, .180, .037), (70, 4, .140, .033))):
        for i in range(n): a = math.radians(-20 + 220*(i + .5*(j % 2))/(n - .5)); e = math.radians(el); d = uni(gi(-math.sin(a)*math.cos(e) - .12, math.sin(e), math.cos(a)*math.cos(e))); P2, N2 = pp.cae(c + d*.112, uni(d*.45 + gi(-.35, -.8, 0)), d, L_*az.uniform(.94, 1.06), .62, .62, (.052 + .012*j, .074 + .012*j), vi*.4, gi(-.40, -1, 0), .10, 0, K=8); pluma(m, P2, N2, w, barrada, PH[0], comba=.18, g=.007, muescas=((.55, 1),) if i % 3 == 0 else ())
    b = c + gi(.10, .060, .125); disco(m, b, gi(-.1, .3, 1), .034, .010, G1, n=12, col_canto=G2); patita(m, superficie(lambda x, y: b + uni(gi(-.1, .3, 1))*.011 + gi(1, 0, .1)*x + gi(0, 1, -.3)*y, lambda x, y: b - gi(-.1, .3, 1)), 0, 0, .022, (1, 1), V3, mat='Tela', du=.02, dv=.02, sube=1.0)
    carcaj(m, E, f)

def piernas_arquero(m, E, pe, vi):
    """PANTALONES. Una falda de hojas grandes, el cinto con la hebilla de la pata, dos bolsitos y el señuelo con el que llama al halcón."""
    f = tronco(E); m.pieza('Falda', (0, 0, 0)); az = random.Random(9); FT = lambda u, v: f(u, v)
    for j, (n, y, L_, w, mg, cols) in enumerate(((13, .900, .330, .066, .026, ((V4, V3), (V3, V2))), (13, .925, .235, .060, .044, ((V3, V2), (V2, V1))), (13, .945, .130, .050, .060, ((V2, V1), (V3, V1))))):
        for i in range(n):
            u = 360*(i + .5*(j % 2))/n + az.uniform(-2, 2); p, nn = FT(u, y)
            if cerca(u, 180) < 13 and j == 0: continue
            P2, N2 = pe.cae(p + nn*.014, uni(nn*.35 - Y), nn, L_*az.uniform(.93, 1.07), .85, .66, (mg, mg + .034), vi*.5, uni(nn*.18 - Y), .25, 0, K=9); hoja(m, P2, N2, w, *cols[i % 2], V0 if j else V1, muescas=((.42, 1), (.62, -1)) if i % 3 == 0 else ())
    m.pieza('Cenidor', (0, 0, 0)); K_ = ceñidor(m, E, .955, .036, .062, lambda u, v, c, n: mz(L3, L1, min(1, max(0, .5 + .4*n[1] + .1*n[2]))), mat='Cuero', borde=dorado()); g = K_.f; p, n = g(0, .5); up = uni(Y - n*n[1]); s = cruz(up, n); disco(m, p + n*.006, n, .062, .013, G1, n=6, col_canto=G2); disco(m, p + n*.016, n, .046, .006, V3, 'Tela', n=6); patita(m, superficie(lambda x, y: p + n*.022 + s*x + up*y, lambda x, y: p - n), 0, 0, .034, (1, 1), dora, mat='Metal', du=.02, dv=.02, sube=1.0)
    m.pieza('Colgados', (0, 0, 0)); ang = lambda a: g((a/360) % 1, .7)
    for z, (a, k) in enumerate(((44, 1.0), (72, .82))): p, n = ang(a); suelta(m, E, f'Frasco{z}', p + n*.020, 'Cenidor'); e = uni(cruz(Y, n)); c = p + n*.050 - Y*.060; m.caja(c, e, Y, n, (.052*k, .050*k, .034*k), L1, 'Cuero', b=.35); m.caja(c + Y*.026*k + n*.006, e, Y, n, (.056*k, .028*k, .036*k), L2, 'Cuero', b=.35); disco(m, c + n*.044*k + Y*.004, n, .011*k, .005, G1, n=8)
    p, n = ang(-62); c = p + n*.050; suelta(m, E, 'Senuelo', c, 'Cenidor'); m.tubo([p, c, c - Y*.075], [.006]*3, R1, 'Tela', n=5); b = c - Y*.115; bola(m, b, (.028, .044, .028), lambda u, k, cc, nn: L1 if k % 2 else L2, 'Cuero', n=8)                       # el señuelo: un pajarito de cuero y plumas
    for sg in (1, -1):
        for i in range(3): d = uni(uni(cruz(Y, n))*sg*(1 - .22*i) - Y*(.25 + .55*i) + n*.1); pluma(m, spl([b + n*.01, b + d*.06, b + d*.115], 5), [n]*6, .020, (lambda u, x: mz(R1, R0, u)) if i == 1 else barrada, PH[0], comba=.1)

def bota(m, E, l):
    """ZAPATOS. Botas blandas, para no hacer ruido, con la caña doblada y cortada en hojas."""
    m.pieza('Zapato' + l, (0, 0, 0)); q, g = pie_de(E, l); sg = 1 if l == 'D' else -1; cu = lambda u, k, c, n: mz(L3, L1, min(1, max(0, .42 + .45*n[1] + .2*n[2])))
    m.loft([ovalo(q(0, y, z), g(1, 0, 0), g(0, 1, 0), a, b, c_, n=14, p=2.5, fase=.5) for z, y, a, b, c_ in ((-.130, .058, .052, .048, .042), (-.105, .068, .080, .066, .058), (-.045, .074, .092, .084, .064), (.030, .070, .106, .078, .060), (.098, .062, .118, .062, .052), (.146, .058, .102, .050, .046), (.176, .056, .062, .034, .034))], cu, 'Cuero', (True, True), .03); suela(m, q, tinta(L3*.7, L3, .5), .112, (-.138, .180))
    m.loft([ovalo(q(0, y, z), g(1, 0, 0), g(0, 1, 0), a, b, c_, n=14, p=2.5, fase=.5) for z, y, a, b, c_ in ((.112, .060, .117, .060, .050), (.120, .060, .117, .064, .054), (.150, .058, .102, .054, .049), (.180, .056, .063, .037, .037))], dorado(-.1), 'Metal', (True, True), .02)
    R, K = E.pos['Canilla' + l], E.pos['Pie' + l]; d = uni(K - R); S = uni(E.giro('Canilla' + l, X) - d*np.dot(E.giro('Canilla' + l, X), d)); N = cruz(d, S); ani = lambda t, r: np.array([mz(R, K, t) + (S*math.cos(a) + N*math.sin(a))*r for a in (2*math.pi*(i + .5)/14 for i in range(14))])
    m.loft([ani(t, r) for t, r in ((.26, .108), (.40, .102), (.60, .092), (.80, .083), (.98, .082), (1.12, .088))], cu, 'Cuero', (False, False), .03)
    for t in (.52, .72, .92): m.tubo([*ani(t, .098 - .016*(t - .5)), ani(t, .098 - .016*(t - .5))[0]], [.0085]*15, tinta(L3, L0, .55), 'Cuero', n=5, tapas=(False, False))
    for i in range(9):                                                                                                 # la vuelta de la caña
        a = 2*math.pi*(i + .5)/9; e = S*math.cos(a) + N*math.sin(a); p = mz(R, K, .24) + e*.108; hoja(m, spl([p, p + e*.022 + d*.030, p + e*.026 + d*.110], 5), [e]*6, .047, C3, C1, G1)
    m.tubo([*ani(.235, .110), ani(.235, .110)[0]], [.013]*15, tinta(C3, C1, .6), 'Tela', n=6, tapas=(False, False))

def arco(m, G_, a, f, k=1.0, base=None, tensa=0.0, flecha=False, brota=1.0, brilla=0.0):
    """ARMA. Un arco de madera viva: cada pala es un ala. G_: la empuñadura; a: hacia arriba; f: hacia dónde dispara; tensa: de 0 a 1."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = cruz(a, f); q = lambda u, x=0.0, z=0.0: G_ + (a*u + f*x + n*z)*k; m.pieza('Mandoble', (0, 0, 0)); az = random.Random(2); T = .30*tensa; puntas = []
    for sg in (1, -1):
        P = spl([q(0, 0), q(sg*.12, .012), q(sg*.28, .062 - .02*T), q(sg*.47, .045 - .16*T), q(sg*(.64 - .06*T), -.060 - .34*T), q(sg*(.76 - .13*T), -.110 - .42*T), q(sg*(.835 - .16*T), -.070 - .42*T)], 26); r = [float(np.interp(i/26, (0, .12, .40, .75, 1), (.030, .034, .028, .019, .007)))*k*(1 + .09*math.sin(i*2.3)) for i in range(27)]; m.tubo(P, r, lambda u, kk, c, nn: mz(L2, L0, min(1, max(0, .45 + .35*nn[1] + .3*nn[2]))), 'Cuero', n=8, jit=.05, aplana=.8, arriba=n)
        for i, (t, L_, w) in enumerate(((.24, .215, .036), (.36, .245, .038), (.48, .245, .037), (.60, .220, .034), (.72, .180, .030), (.83, .135, .025))):          # las plumas del ala, de tela encerada: verde al nacer y oro en la punta
            j = int(t*26); p = P[j]; d = uni(P[j + 1] - P[j]); o = uni(f - d*np.dot(f, d)); D = uni(d*.92 + o*.62); P2 = spl([p + o*.010*k, p + (D*.5 + o*.05)*L_*k, p + (D*1.0 - o*.10)*L_*k], 7); pluma(m, P2, [n]*8, w*k, lambda u, x: G0 if u > .80 else mz(V3, V1, min(1, u*1.5)) if x < .6 else V0, G1, comba=.12, g=.009)
        for i, t in enumerate((.18, .55, .90)):                                                                      # hojas que le brotan
            j = int(t*26); p = P[j]; d = uni(P[min(26, j + 1)] - P[j]); o = -uni(f - d*np.dot(f, d)); s_ = n*(1 if i % 2 else -1); L_ = (.085 + .02*(i % 2))*brota*k; D = uni(d*.5 + o*.6 + s_*.7); hoja(m, spl([p, p + D*L_*.5 + d*.01, p + D*L_], 5), [uni(cruz(D, d))]*6, .024*k, V2, V0, V3, comba=.2)
        puntas.append(P[-1] - a*sg*.012*k); aro(m, P[-2], P[-1] - P[-2], .015*k, .005*k, G1, n=8, n2=4)
    [aro(m, q(-.075 + .0165*i), a, .0375*k, .0095*k, L3 if i % 2 else L2, 'Cuero', n=10, n2=5, arriba=f) for i in range(10)]; [aro(m, q(u), a, .040*k, .0085*k, dorado(), n=12, n2=5, arriba=f) for u in (-.098, .098)]
    m.gema(q(.0, .034), f, .020*k, .012*k, V1, 'Piel', n=6); nk = q(0, -.115 - .56*tensa) if tensa else None; m.tubo([puntas[0], nk, puntas[1]] if tensa else [puntas[0], (puntas[0] + puntas[1])/2, puntas[1]], [.0038*k]*3, C0, 'Tela', n=4); m.luz_arma = q(0, .5)
    if flecha: flecha_(m, nk, f, .92*k, n, brilla)
    return nk
def flecha_(m, p, d, L_, up, brilla=0.0, tipo='verde'):
    d = uni(d); up = uni(up - d*np.dot(up, d)); s = cruz(d, up); m.tubo([p - d*.01, p + d*L_*.96], [.0072, .0066], C1, 'Cuero', n=6); m.tubo([p - d*.014, p + d*.012], [.010, .009], G1, 'Metal', n=6)
    for k in range(3): t = 2*math.pi*k/3 + .5; e = up*math.cos(t) + s*math.sin(t); pluma(m, spl([p + d*(.035 + .15*u) + e*.026*h for u, h in ((1, .30), (.6, .9), (.25, 1.0), (0, .8))], 6), [uni(cruz(d, e))]*7, .021, lambda u, x: mz(V2, V0, u), G1, comba=.05, g=.005)
    c = p + d*L_; mt = ('Savia', 'SaviaC') if brilla else None; m.loft([ovalo(c + d*u, up, s, r, r*.42, n=6, p=2) for u, r in ((-.030, .010), (-.012, .034), (.012, .026), (.085, .001))], V(1, 1, 1) if mt else tinta(G2, G0, .5), 'Savia' if mt else 'Metal', jit=0)
    if mt:
        for i in range(9): t = i*2.4; e = up*math.cos(t) + s*math.sin(t); b = c - d*(.02 + .045*i); m.mechon(b + e*.022, uni(-d + e*.55), .085 + .01*(i % 3), .011, .008, V(1, 1, 1), arriba=e, mat='SaviaC' if i % 3 == 0 else 'Savia', quilla=.8, jit=0)

# ------------------------------------------------------------------------------ el halcón, dueño de la primera pluma
def ala_halcon(m, W, n, k=1.0):
    """El ala abierta, larga y en punta. W(x, y, z): x hacia afuera, y hacia la cabeza, z hacia el lomo. Diez primarias en abanico desde la mano, las secundarias del antebrazo y, encima, tres filas de cobertoras; por debajo, claras y barradas."""
    eje = spl([(0, 0, 0), (.095, -.006, .002), (.205, .070, .004), (.300, .066, .004), (.345, .046, .002)], 40)
    def fila(n_, u0, u1, a0, a1, L0, L1, w0, w1, z, col, cae=.035, pot=1.0, ultima=1.0, comba=.12):
        for i in range(n_):
            t = i/max(1, n_ - 1); b = eje[int(round((u0 + (u1 - u0)*t)*40))]; a = math.radians(a0 + (a1 - a0)*t**pot); L = (L0 + (L1 - L0)*math.sin(t*math.pi/2))*(ultima if i == n_ - 1 else 1); D = (math.sin(a), -math.cos(a)); zi = z + .0016*(t - .5)
            pluma(m, spl([W(b[0] + D[0]*L*r + .10*L*r*r*math.cos(a), b[1] + D[1]*L*r - .16*L*r*r*math.sin(a), b[2] + zi - (cae if z >= 0 else cae*.6)*L*r*r) for r in (0, .5, 1)], 7), [n]*8, (w0 + (w1 - w0)*t)*k, lambda u, x, i=i: col(u, x, i), AZ[1] if z >= 0 else PH[1], comba=comba if z >= 0 else -comba, g=.004*k)
    canto = lambda c, cl: lambda u, x, i: cl if abs(x) > .78 or u > .93 else c(u, i)
    fila(10, .60, 1.0, 20, 71, .215, .405, .031, .025, .000, lambda u, x, i: AZ[1] if x > .8 and u < .85 else mz(AZ[2], AZ[4], min(1, max(0, 2.4*u - 1.1))), pot=1.15, ultima=.92)
    fila(11, .10, .60, 2, 19, .200, .216, .029, .031, .004, canto(lambda u, i: AZ[3] if int(u*7 + .5) % 2 else AZ[2], AZ[0]))
    fila(4, .0, .10, -14, 0, .120, .185, .027, .029, .008, canto(lambda u, i: AZ[2], AZ[0]))
    fila(18, .02, .97, 0, 62, .098, .135, .021, .019, .012, canto(lambda u, i: mz(AZ[3], AZ[2], min(1, u*1.3)), AZ[0]))
    fila(16, .02, .93, 0, 58, .064, .080, .019, .017, .018, canto(lambda u, i: mz(AZ[3], AZ[1], min(1, u*1.1)), AZ[0]))
    fila(14, .02, .90, 4, 56, .038, .046, .017, .014, .022, canto(lambda u, i: AZ[1], AZ[0]))
    fila(3, .52, .60, 60, 72, .070, .105, .012, .013, .024, canto(lambda u, i: AZ[4], AZ[2]))
    barra = lambda u, x, i: PH[2] if int(u*6 + .4) % 2 and abs(x) < .8 else PH[0]
    fila(15, .02, .95, 0, 60, .110, .150, .023, .021, -.007, barra); fila(13, .02, .90, 2, 56, .050, .062, .019, .016, -.013, lambda u, x, i: C0 if u < .7 else PH[1])
    m.tubo([W(*(np.array(eje[g]) + (0, .004, .004))) for g in (0, 5, 10, 16, 22, 28, 34, 40)], [r*k for r in (.026, .024, .021, .019, .018, .014, .010, .004)], lambda u, kk, c, n_: mz(AZ[2], AZ[0], min(1, max(0, .3 + .5*float(np.dot(n_, n))))) if float(np.dot(n_, n)) > -.2 else C0, 'Pelo', n=8)


def halcon(m, P0, d, up=Y, k=1.0, vuela=0.0, mira=(0, 0), aleteo=0.0, nombre='Halcon', alas=None):
    """P0: donde se para (entre las patas); d: hacia dónde mira. vuela: 0 posado, 1 con las alas abiertas. En la cola, dorada con las puntas azules, le falta una pluma.
    alas: {1: pieza, -1: pieza} si cada ala abierta va en la suya, para batirlas."""
    up = uni(up); d = uni(np.asarray(d, float) - up*np.dot(d, up)); s = cruz(up, d); inc = math.radians(18 + 62*vuela); e = d*math.sin(inc) + up*math.cos(inc); o = d*math.cos(inc) - up*math.sin(inc); m.en(nombre) if nombre in m.piezas else m.pieza(nombre, (0, 0, 0)); az = random.Random(7); alto = .215 if vuela < .5 else .0; C_ = P0 + up*alto*k; q = lambda u, x=0.0, z=0.0: C_ + (e*u + s*x + o*z)*k                       # e: del vientre a la cabeza; o: hacia el pecho
    def col(u, kk, c, n):
        z = float(np.dot(c - C_, o))/k; y = float(np.dot(c - C_, e))/k
        return (mz(PH[0], C0, .5) if y > .075 or (int((y + .3)*62) + (kk % 2)) % 3 else mz(PH[3], PH[2], .5)) if z > .012 else mz(AZ[3], AZ[1], min(1, max(0, .5 + .4*n[1])))
    m.loft([ovalo(q(u, 0, z), s, o, a, b, c_, n=18, p=2.2, fase=.5) for u, z, a, b, c_ in [(u, *[float(np.interp(u, (-.175, -.130, -.060, .020, .085, .130), w)) for w in ((-.030, -.010, .006, .010, .006, .004), (.030, .066, .094, .102, .088, .066), (.026, .064, .092, .098, .080, .060), (.026, .056, .074, .078, .070, .060))]) for u in np.linspace(-.175, .130, 20)]] + [ovalo(q(u, 0, .004 + .10*(u - .13)), s, o, r, r, r*.94, n=18, p=2.2, fase=.5) for u, r in ((.160, .066), (.188, .062))], col, 'Pelo', jit=.03)
    # las plumitas del lomo, en escamas
    for fila, u in enumerate((-.100, -.066, -.032, .002, .036, .070, .102, .132, .160, .186)):
        r_ = [float(np.interp(u, (-.175, -.130, -.060, .020, .085, .130), w)) for w in ((-.030, -.010, .006, .010, .006, .004), (.030, .066, .094, .102, .088, .066), (.026, .056, .074, .078, .070, .060))]
        for i in range(7):
            th = math.radians((i - 3 + .5*(fila % 2))*27); nr = uni(s*math.sin(th) - o*math.cos(th) + e*.10); b = q(u, 0, r_[0]) + s*r_[1]*math.sin(th) - o*r_[2]*math.cos(th) + nr*.004; pluma(m, [b + (-e*L_*t + nr*(.010*math.sin(math.pi*min(1, t*1.2)*.5) - .012*t*t))*k for L_ in (.066,) for t in (0, .25, .5, .75, 1)], [nr]*5, .021*k, lambda u_, x_: AZ[1] if abs(x_) > .8 or u_ > .90 else mz(AZ[4], AZ[2], min(1, .3 + u_)), AZ[2], g=.004*k, comba=.18)
    # cabeza
    hx, hy = mira; H = q(.200 + .02*vuela, 0, .012); fr = uni(mz(d, uni(d*.9 - up*.1), vuela)); fr = eje_giro(up, math.radians(hx)) @ fr; fr = eje_giro(uni(cruz(up, fr)), math.radians(-hy)) @ fr; hu = uni(up - fr*np.dot(up, fr)); hs = cruz(hu, fr); h = lambda x, y, z: H + (hs*x + hu*y + fr*z)*k
    def cc(u, kk, c, n): z = float(np.dot(c - H, fr))/k; y = float(np.dot(c - H, hu))/k; x = abs(float(np.dot(c - H, hs)))/k; return C0 if (z > .012 and y < .004 and not .026 < x < .050) or y < -.052 else mz(AZ[4], AZ[2], min(1, max(0, .45 + .5*n[1])))
    m.loft([ovalo(h(0, y, z), hs, hu, a, b, n=14, p=2.2, fase=.5) for z, y, a, b in ((-.082, .000, .030, .032), (-.062, .004, .062, .064), (-.020, .008, .080, .080), (.026, .004, .076, .072), (.058, -.004, .054, .050), (.074, -.008, .032, .030))], cc, 'Pelo', jit=.03)
    for u_, z_, r1, r2, y_, co in ((0, .060, .026, .024, -.006, G1), (.45, .090, .021, .020, -.010, G1), (.62, .098, .018, .017, -.012, AZ[4])): pass
    m.loft([ovalo(h(0, y, z), hs, hu, a, b, n=8, p=2.2, fase=.5) for z, y, a, b in ((.060, -.004, .027, .025), (.084, -.004, .023, .022))], G1, 'Piel'); m.loft([ovalo(h(0, y, z), hs, uni(hu + fr*t), a, b, n=8, p=2.2, fase=.5) for z, y, a, b, t in ((.082, -.004, .022, .021, 0), (.104, -.012, .016, .016, .5), (.114, -.030, .009, .009, 1.4), (.112, -.044, .001, .001, 2))], AZ[4], 'Piel')
    for sg in (1, -1):                                                                                                 # ojos: ceño de halcón
        c = h(sg*.050, .014, .046); n = uni(hs*sg*.80 + fr*.62 + hu*.05); disco(m, c, n, .026*k, .006*k, G1, 'Piel', n=12); disco(m, c + n*.006*k, n, .0195*k, .004*k, U2, 'Piel', n=12); m.gema(c + n*.012*k + hu*.008*k + hs*.004*k, n, .0062*k, .002*k, S0, 'Brillo', n=6); b0 = h(sg*.016, .024, .072); b1 = h(sg*.074, .046, .022); m.tubo([b0, (b0 + b1)/2 + hu*.006*k + n*.012*k, b1], [.006*k, .011*k, .005*k], AZ[4], 'Pelo', n=6)
    # cola: seis plumas doradas con la punta azul, y el hueco de la que cayó
    for i, x in enumerate((-3, -2, -1, 0, 1, 2, 3)):
        if i == 4: continue
        a = math.radians(x*(6 + 7*vuela)); D = uni(-e*math.cos(a) + s*math.sin(a) + (-o)*.10*(1 - vuela)); b = q(-.150, x*.008, -.022 - .004*abs(x)); L_ = (.250 - .010*abs(x))*k; pluma(m, spl([b, b + D*L_*.5, b + D*L_ + o*.012*k], 7), [uni(-o*(1 if vuela < .5 else 1) + s*x*.03)]*8, .029*k, lambda u, x_: mz(B2, B1, min(1, abs(x_))) if u > .74 else mz(G2, G0, min(1, .35 + .7*u)), C0, 'Metal', comba=.12, g=.006)
    for sg in (1, -1):
        if vuela < .5:                                                                                                # plegadas
            for fila, (n_, L0_, L1_, w, z_) in enumerate(((5, .330, .240, .030, .0), (5, .200, .150, .030, .012), (5, .115, .095, .027, .022))):
                for i in range(n_): b = q(.085 - .012*i, sg*(.084 + z_), .030 - .024*i); D = uni(-e*1.0 - o*(.10 + .10*i) - s*sg*(.16 if fila == 0 else .05)); L_ = (L0_ + (L1_ - L0_)*i/(n_ - 1))*k; pluma(m, spl([b, b + D*L_*.5 + s*sg*.014*k, b + D*L_], 7), [uni(s*sg - o*.25)]*8, w*k, lambda u, x: (AZ[4] if fila == 0 else AZ[0]) if u > (.84 if fila == 0 else .91) else (mz(AZ[3], AZ[1 if fila else 2], min(1, .2 + .6*u)) if abs(x) < .8 else AZ[0]), AZ[1], comba=.16, g=.006)
        else:                                                                                                         # abiertas
            if alas: m.en(alas[sg])
            fl = math.radians(aleteo); xx = uni(s*sg*math.cos(fl) - o*math.sin(fl)); nn = uni(-o*math.cos(fl) - s*sg*math.sin(fl)); ala_halcon(m, lambda x, y, z: q(.056, sg*.066, -.012) + (xx*x + e*y + nn*(z + .10*x*x))*k, nn, k)
            if alas: m.en(nombre)
        x = sg*.036; b = q(-.115, x, .030); t = P0 + (s*x*1.1 + d*.006)*k if vuela < .5 else q(-.235, x*1.2, -.020)                                         # calzas y patas
        m.loft([ovalo(mz(b, t, u), s, d, r*k, r*k, n=9, p=2) for u, r in ((-.1, .030), (.15, .040), (.42, .030), (.60, .016))], lambda u, kk, c, n: C0 if kk % 3 else PH[1], 'Pelo'); m.tubo([mz(b, t, .55), t + up*.010*k], [.0105*k, .0095*k], G1, 'Piel', n=6); aro(m, mz(b, t, .72), t - b, .0135*k, .004*k, L1, 'Cuero', n=8, n2=4)
        for a in (-32, 0, 32, 180): a = math.radians(a); D = d*math.cos(a) + s*math.sin(a) if vuela < .5 else uni(d*math.cos(a) + s*math.sin(a) - up*.9); m.tubo([t + up*.008*k, t + D*.026*k + up*.012*k, t + D*.046*k - up*.002*k], [.0085*k, .0085*k, .006*k], G1, 'Piel', n=5); m.mechon(t + D*.044*k, uni(D - up*.8), .024*k, .0055*k, .006*k, U1, arriba=D, mat='Piel', quilla=1)
    return H


# ------------------------------------------------------------------------------ vestir
def vestir(m, E, d, sin, C):
    """Pone lo que lleva la pose. Devuelve qué pelo queda tapado, el cuerpo ya más grueso (para que la gola caiga encima de la ropa) y los largos del pelo."""
    materiales(m); G.LUCES[:] = list(dict.fromkeys(G.LUCES + LUCES)); t = d['traje']; lleva = [r for r in RANURAS if r not in sin and r not in d.get('quita', ())]; tapa, med, vi = set(), {}, E.vi; pe = Peine(C); on = lambda r: r in lleva
    if t == 'clerigo':
        fal = falda(E, pe, .962, .735, **{**dict(vuelo=.150, vi=vi*.35), **d.get('falda', {})})
        if on('pantalones'): piernas_clerigo(m, E, pe, vi, fal); tapa |= {'caderas', 'muslos', 'canillas'}
        if on('armadura'): cuerpo_clerigo(m, E, pe, vi, fal, d.get('abre', 0.0)); tapa |= {'torso', 'pechera', 'brazos', 'antebrazos', 'alitas', 'caderas', 'atras'}; med['frente'] = .26
        if on('zapatos'): zapatos_clerigo(m, E); tapa |= {'patas'}
        if on('casco'): aureola(m, E); med['nuca'] = .96
        if on('arma') and 'arma' in d: cayado(m, **d['arma'])
    if t == 'mago':
        fal = falda(E, pe, .962, .715, **{**dict(vuelo=.165, nc=104, vi=vi*.35, ruedo=lambda u: 1.0 + (.030*math.sin(math.radians(u)*13) if u < 180 else .125*carambano((u - 180)/180, 13) - .02)), **d.get('falda', {})})
        if on('pantalones'): piernas_mago(m, E, pe, vi, fal); tapa |= {'caderas', 'muslos', 'canillas'}
        if on('armadura'): cuerpo_mago(m, E, pe, vi); tapa |= {'torso', 'pechera', 'brazos', 'antebrazos', 'alitas', 'caderas', 'atras'}; med['frente'] = .26
        if on('zapatos'): [babucha(m, E, l) for l in 'DI']; tapa |= {'patas'}; descalza(m)
        if on('casco'): sombrero(m, E, vi); med['copete'] = .30; med['nuca_filas'] = 3
        if on('arma') and 'arma' in d: baston_mago(m, **d['arma'])
    if t == 'arquero':
        if on('pantalones'): piernas_arquero(m, E, pe, vi); tapa |= {'caderas'}
        if on('armadura'): cuerpo_arquero(m, E, pe, vi); tapa |= {'torso', 'pechera', 'brazos', 'antebrazos', 'alitas', 'atras'}; med['frente'] = .26
        if on('zapatos'): [bota(m, E, l) for l in 'DI']; tapa |= {'patas', 'canillas'}; descalza(m)
        if on('casco'): capucha(m, E, vi); tapa |= {'nuca'}
        if on('arma') and 'arma' in d: arco(m, **d['arma'])
        if d.get('halcon'): halcon(m, **(d['halcon'](E) if callable(d['halcon']) else d['halcon']))
    C2 = [(a, b, ra + (.036 if on('armadura') and 3 <= i else 0), rb + (.036 if on('armadura') and 3 <= i else 0)) for i, (a, b, ra, rb) in enumerate(C)]
    if t == 'mago' and on('armadura'): C2 += [(E.mundo('Pecho', V(x, 1.29, -.075)), E.mundo('Pecho', V(x*1.25, .96, -.105)), .238, .240) for x in (-.13, 0, .13)]      # la melena cae por encima de la capa, no la atraviesa
    return tapa, C2, med
