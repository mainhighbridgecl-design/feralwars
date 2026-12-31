"""La ropa y las hachas del Rottweiler, de berserker. Todo se pone y se saca por partes, en las cinco ranuras del juego: casco, armadura, pantalones, zapatos y arma.
Todo salió de su propia fragua, y nada lo lleva porque sí:

  Casco        Cuernos de toro de fierro retorcido. Los suyos eran los del toro que arreaba al mercado y que nunca le ganó. Uno todavía tiene la punta al rojo; el otro se le quebró de un
               cabezazo y le puso una bola de bronce, como a los bueyes.
  Armadura     El mandil rojo del herrero. En el pecho, la puerta del horno, con la huella calada: por ahí se le ve el fuego. A la espalda, el fuelle, que respira con él y le sopla las brasas
               por un tubo de cobre. En un hombro, el yunque. Al cuello, la bolsa que nadie se atreve a quitarle.
  Pantalones   Cinto con tenazas y carbón, herraduras, el ruedo del mandil quemado, y un atado de leña: esa no es para él.
  Zapatos      Canilleras a martillo y herraduras en la suela. Por eso retumba.
  Arma         La Yunta: dos hachas que forjó juntas. Por un lado cortan y por el otro son martillo, y el filo tiene los colores del temple.

pal(rareza) cambia los colores: normal (gastado), superior (los de siempre), epico (amatista y oro) y legendario (obsidiana con el fuego por dentro).
"""
import math, random
import numpy as np
import rottweiler as H
from rottweiler import *
GR = copia('golden_retriever_ropa', golden_retriever=G)                                                                 # del Golden, solo los ayudantes: la huella y las telas que siguen al cuerpo
torso_en, PALMA, DEDOS_H = GR.torso_en, GR.PALMA, GR.DEDOS_H

# ------------------------------------------------------------------------------ colores
def pal(r='superior', clase='berserker'):
    """R: el cuero rojo; K: el cuero negro; A: el fierro; B: el acero del filo; O: el bronce; C: el cobre; L: el cuero crudo; M: la madera; T: los colores del temple."""
    g = globals(); g['RAREZA'] = r; q = lambda n, *h: g.update({n + str(i): x for i, x in enumerate(c_(*h))})
    q('R', *dict(normal=('#c79a86', '#96604f', '#6d4338', '#482b25', '#2a1916'), superior=('#ee6f58', '#c4382f', '#912326', '#5f141d', '#340b12'), epico=('#e2b8ff', '#a765e2', '#7438b4', '#4a2280', '#27124a'), legendario=('#fff0b4', '#ffbf4a', '#d47a1c', '#83400f', '#3a1708'))[r])
    q('K', *dict(normal=('#9a948c', '#6b665f', '#4b4743', '#322f2d', '#1e1c1b'), superior=('#8d8896', '#5b5764', '#3d3a45', '#28252e', '#17151b'), epico=('#a79bc2', '#6d6090', '#483c68', '#2e2546', '#1a1429'), legendario=('#8c86a0', '#4e4960', '#2e2a3c', '#1b1826', '#0e0c15'))[r])
    q('A', *dict(normal=('#c4c2be', '#8b8a88', '#625f5e', '#434040', '#282626'), superior=('#eef3f9', '#a9b2c1', '#6c7585', '#444b59', '#262b36'), epico=('#f4eaff', '#c3aae6', '#8a6fb8', '#574381', '#30244b'), legendario=('#b9b3cc', '#55506a', '#2f2b3e', '#1c1927', '#0d0b14'))[r])
    q('B', *dict(normal=('#d9d9d6', '#a3a3a2', '#767678', '#515154', '#333336'), superior=('#f6fbff', '#c2d2ea', '#7e96c4', '#4b6096', '#2a365c'), epico=('#fbf2ff', '#dcbcff', '#a878ec', '#6d44b4', '#3b2368'), legendario=('#fff6dc', '#ffd98a', '#b0642a', '#3a2028', '#1b1220'))[r])
    q('O', *dict(normal=('#d2bb95', '#a88a5e', '#7a6040', '#4d3b27'), superior=('#fff0a8', '#ffc64a', '#cf8826', '#7f4d16'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbd6', '#ffdf6e', '#f2ad32', '#a8681c'))[r])
    q('C', *dict(normal=('#d6b09a', '#a87860', '#785242', '#4a3129'), superior=('#ffd2ae', '#f08e58', '#bb5b34', '#70301e'), epico=('#ffe6b0', '#f2b64e', '#bd7a26', '#6d4014'), legendario=('#fff0b8', '#ffc850', '#e08a24', '#8c4c14'))[r])
    q('L', *dict(normal=('#b49a80', '#85694f', '#5c4736', '#3a2c22'), superior=('#cc9464', '#93603c', '#613d27', '#372117'), epico=('#c9a07e', '#8c6448', '#5a3f33', '#33231f'), legendario=('#b08a70', '#6f4c3c', '#42292a', '#24161a'))[r])
    q('M', *dict(normal=('#c2ab8c', '#8f775a', '#65523c', '#443626', '#2a2118'), superior=('#dfa56a', '#a86f3f', '#74482a', '#4c2e1c', '#2d1a11'), epico=('#d8a884', '#9c6b56', '#694444', '#442b35', '#281922'), legendario=('#8a7a86', '#54475a', '#352c3e', '#221c2b', '#130f1a'))[r])
    q('T', *dict(normal=('#c8bda0', '#94827a', '#6d6f80'), superior=('#d9ad62', '#8a4a5c', '#42639c'), epico=('#ffe39a', '#ff7ad0', '#7a5cff'), legendario=('#fff2b0', '#ffae3c', '#ff5a1e'))[r])
pal()
def materiales_ropa(m): GR.materiales_ropa(m)
rojo = lambda n, a=.46: mz(R3, R1, sube(n, a, .50, .18))
rojo_ = lambda u, k, c, n: rojo(n)
negra = lambda n, a=.44: mz(K3, K1, sube(n, a, .50, .18))
negra_ = lambda u, k, c, n: negra(n)
fierro = lambda n, a=.42: mz(A4, A1, sube(n, a, .52, .16))
fierro_ = lambda u, k, c, n: fierro(n)
cuero = lambda n, a=.46: mz(L3, L1, sube(n, a, .50, .18))
cuero_ = lambda u, k, c, n: cuero(n)
bronce = lambda u, k, c, n: mz(O2, O0, sube(n, .34, .56, .12))
cobre = lambda u, k, c, n: mz(C2, C0, sube(n, .30, .52, .14))
madera = lambda n, a=.46: mz(M3, M1, sube(n, a, .46, .18))
def plancha(base=.42, canto=.009, claro=None): return lambda u, v, p, n, d: (A0 if claro is None else claro) if d < canto else fierro(n, base)
ESC_T = (math.radians(1)*.36, 1.0)

# ------------------------------------------------------------------------------ ayudantes
def correa(m, s, L, w, g, col, mat='Cuero', n=6, canto=None, jit=.05, alza=0.0):
    """Una correa plana que sigue una línea (u, v) de la superficie s."""
    L = linea(L, n=n); S = []
    for i, q in enumerate(L):
        p, nn = s(*q); a, b = s(*L[max(0, i - 1)])[0], s(*L[min(len(L) - 1, i + 1)])[0]; t = uni(b - a); nn = uni(nn - t*np.dot(nn, t)); W = np.cross(nn, t); ww = w(i/(len(L) - 1)) if callable(w) else w; S.append((p + nn*alza, t, nn, W, ww))
    m.loft([np.array([p + W*ww, p + W*ww*.82 + nn*g, p - W*ww*.82 + nn*g, p - W*ww, p - nn*.004]) for p, t, nn, W, ww in S], (lambda u, k, c, nn: canto if canto is not None and k in (0, 2) else col(u, k, c, nn) if callable(col) else col), mat, jit=jit); return S
def remache(m, p, n, r=.013, h=.010, col=None): m.gema(np.asarray(p) + np.asarray(n)*.002, n, r, h, bronce if col is None else col, 'Metal', n=7)
def hebilla(m, p, n, t, w, col=None):
    """Una hebilla de fierro en una correa que va hacia t."""
    n, t = uni(n), uni(t); s = np.cross(n, t); P = [p + (t*x + s*y)*w + n*.014 for x, y in ((-.72, -1.25), (.72, -1.25), (.72, 1.25), (-.72, 1.25), (-.72, -1.25))]; m.tubo(P, [w*.22]*5, bronce if col is None else col, 'Metal', n=6, jit=.03); m.tubo([p + t*w*.72 + n*.016, p - t*w*.95 + n*.022], [w*.14]*2, A1, 'Metal', n=5)
LLAMA = ((0, 1.16), (.20, .62), (.35, .16), (.30, -.20), (.12, -.38), (-.12, -.38), (-.31, -.18), (-.34, .14), (-.13, .50))                   # el dedo de su huella: una llama
def huella_fuego(m, f, u0, v0, r, col, esc=(1, 1), alza=0.0, mat='Metal', alto=.012, mat2=None):
    """Su emblema: la huella de los perros con los cuatro dedos encendidos. mat2: con qué se rellena el medio (la brasa)."""
    q = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in P]; pf = [(0, 0), (.16, alto*.8), (.40, alto)]
    def una(P):
        relieve(m, f, q(P), pf, col, mat, alza, esc=esc)
        if mat2:
            c = np.mean(P, 0)
            for (e, h), mt in zip(((.70, 1.02), (.46, 1.22), (.24, 1.40)), mat2): relieve(m, f, q([tuple(c + (np.array(p) - c)*e) for p in P]), [(0, alto*h), (.25, alto*(h + .16))], V(1, 1, 1), mt, alza, esc=esc, jit=0)
    una([(x*1.06, y*1.0 - .06) for x, y in PALMA])
    for x, y, k, g in ((-.80, .22, .52, 26), (-.29, .62, .66, 8), (.29, .62, .66, -8), (.80, .22, .52, -26)): g = math.radians(g); e = 1 if x > 0 else -1; una([(x + (a*e*math.cos(g) - b*math.sin(g))*k, y + (a*e*math.sin(g) + b*math.cos(g))*k) for a, b in LLAMA][::e])
def plano(c, n, arriba=Y):
    """Un plano para dibujar encima: f(x, y), con x hacia un lado e y hacia arriba."""
    n = uni(n); u = uni(np.asarray(arriba, float) - n*np.dot(arriba, n)); s = np.cross(u, n); c = np.asarray(c, float); return superficie(lambda x, y: c + s*x + u*y, lambda x, y: c + s*x + u*y - n)
def herradura(m, f, r=.060, g=.0165, col=None, abre=52, alza=.010, clavos=True, esc=(1, 1), largo=1.18):
    """Una herradura acostada sobre la superficie f, con la abertura hacia abajo."""
    A = np.radians(np.linspace(-90 + abre, 270 - abre, 17)); P = [f(r*math.cos(a)/esc[0], r*largo*math.sin(a)/esc[1]) for a in A]; X_ = [p + n*alza for p, n in P]; S = []
    for i, (x, (p, n)) in enumerate(zip(X_, P)): d = uni(X_[min(16, i + 1)] - X_[max(0, i - 1)]); s = np.cross(n, d); w = g*(1.0 + .28*math.sin(math.pi*i/16)); S.append(np.array([x + s*w - n*.006, x + s*w*.84 + n*.007, x + n*.004, x - s*w*.84 + n*.007, x - s*w - n*.006]))
    m.loft(S, (lambda u, k, c, n: fierro(n, .50 if k in (1, 2) else .30)) if col is None else col, 'Metal', jit=.05)
    if clavos: [m.gema(X_[i] + P[i][1]*.006, P[i][1], .0062, .005, A0, 'Metal', n=6) for i in (3, 5, 7, 9, 11, 13)]
def cadena(m, pts, r, g, col=None):
    """Eslabones, uno de frente y otro de canto."""
    P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); n = max(1, int(L[-1]/(r*2.5)))
    for i in range(n): a, b = curva(cl, L[-1]*i/n), curva(cl, L[-1]*(i + 1)/n); d = uni(b - a); S, N = marco(d, Z); e = S if i % 2 else N; aro(m, (a + b)/2, e, r*1.55, g, fierro(V(0, .3, .5), .5) if col is None else col, n=10, n2=5, arriba=d, r2=r)

# ============================================================================== CASCO
def cascaron(m, k):
    """La cabeza, k más afuera, para apoyar cosas: a = grados hacia su izquierda, e = 0 adelante, 90 arriba, 180 en la nuca."""
    if 'cascaron' not in m.__dict__:
        TE = V(0, .02, -.02); As, Es = np.arange(-90, 91, 6.0), np.arange(20, 216, 6.0); O, D = [], []
        for e in Es:
            for a in As: r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e))); O.append(HC + TE + r*1.2); D.append(-r)
        L_ = np.array([1.2 - (np.linalg.norm(q[0] - o) if q is not None else .9) for q, o in zip(m.pegar(['Cabeza'], O, D), O)]).reshape(len(Es), len(As)); z = np.pad(L_, 1, 'edge'); L_ = (z[1:-1, 1:-1]*2 + z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:])/6; m.__dict__['cascaron'] = (TE, As, Es, L_)
    TE, As, Es, L_ = m.__dict__['cascaron']
    def p(a, e):
        i = min(len(Es) - 1.001, max(0, (e - 20)/6)); j = min(len(As) - 1.001, max(0, (a + 90)/6)); i0, j0 = int(i), int(j); u, v = i - i0, j - j0; r = (L_[i0, j0]*(1 - v) + L_[i0, j0 + 1]*v)*(1 - u) + (L_[i0 + 1, j0]*(1 - v) + L_[i0 + 1, j0 + 1]*v)*u
        return HC + TE + V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e)))*(r + k)
    return superficie(p, HC + TE, .5, .5)
FILO_C = [(0, 51), (18, 50), (34, 53), (47, 61, 1), (44, 76), (42, 98), (47, 118), (67, 130, 1), (78, 146, 1), (0, 153)]
def casco(m):
    """El Toro: una copa de fierro martillado, con la frente en punta, la nuca de láminas y los cuernos forjados a mano. Las orejas y las cejas quedan afuera."""
    m.pieza('Casco', h_(0, .20, -.05), 'Cabeza'); f = cascaron(m, .024); es = (math.radians(1)*.30, math.radians(1)*.30); B = linea(espejado(FILO_C), cerrada=True, n=4)
    chapa(m, f, B, du=11, dv=10.5, grosor=.022, col=plancha(.24, .010, A2), esc=es, jit=.13)
    for j, (e0, e1, w, k) in enumerate(((146, 166, 79, .040), (160, 180, 77, .052), (174, 194, 72, .064))):          # la nuca: tres láminas que se montan
        g = cascaron(m, k); BL = linea([(-w, e0, 1), (0, e0 - 3), (w, e0, 1), (w*.97, e1 - 4, 1), (w*.5, e1 + 1), (0, e1 + 3), (-w*.5, e1 + 1), (-w*.97, e1 - 4, 1)], cerrada=True, n=4); chapa(m, g, BL, du=12, dv=9, grosor=.014, col=plancha(.26 + .05*j, .008, A2), esc=es, jit=.11); ribete(m, g, linea([(w*.97, e1 - 4, 1), (w*.5, e1 + 1), (0, e1 + 3), (-w*.5, e1 + 1), (-w*.97, e1 - 4, 1)], n=5), .0088, bronce if j == 2 else fierro_, alza=.003, esc=es, paso=.04, n=6); [remache(m, *(lambda q: (q[0] + q[1]*.003, q[1]))(g(a, e0 + 6)), .0115, .009) for a in np.linspace(-w*.84, w*.84, 7)]
    FR = [(-q[0], *q[1:]) for q in FILO_C[1:5][::-1]] + FILO_C[:5]; ribete(m, f, linea(FR, n=5), .0170, bronce, alza=.007, esc=es, paso=.04, n=7)
    es_ = np.linspace(47, 150, 17); S = [[f(x*w, e) for x, w in ((-1, 8.5), (-.55, 8.5), (.55, 8.5), (1, 8.5))] for e in es_]; m.loft([np.array([q[0][0] + q[0][1]*.004, q[1][0] + q[1][1]*(.036 + .014*math.sin(i*.20)), q[2][0] + q[2][1]*(.036 + .014*math.sin(i*.20)), q[3][0] + q[3][1]*.004]) for i, q in enumerate(S)], lambda u, k, c, n: fierro(n, .44), 'Metal', jit=.07); [remache(m, *(lambda q: (q[0] + q[1]*.044, q[1]))(f(0, e)), .0145, .011) for e in es_[5::2]]      # la costilla del medio
    for sg in (1, -1): correa(m, f, [(sg*8, 128), (sg*40, 126), (sg*66, 134)], .017, .016, lambda u, k, c, n: fierro(n, .44), 'Metal', n=5, jit=.07); [remache(m, *(lambda q: (q[0] + q[1]*.016, q[1]))(f(sg*a, 127 + .1*max(0, a - 40))), .0120, .009) for a in (22, 38, 53)]
    g_ = superficie(lambda x, y: (lambda q: q[0] + q[1]*.042)(f(math.degrees(x/.30), 63 + math.degrees(y/.30))), HC); huella_fuego(m, g_, 0, 0, .040, bronce, alto=.010)
    for sg in (1, -1): cuerno(m, sg)
CUERNO = [V(.128, .216, -.014), V(.222, .322, -.012), (V(.336, .392, .002)), V(.458, .432, .028), V(.560, .498, .066), V(.612, .592, .106), V(.606, .690, .138)]
def cuerno(m, sg):
    """Una barra cuadrada, retorcida en caliente y estirada en punta. El izquierdo sigue al rojo; el derecho se quebró y lleva una bola de bronce."""
    m.en('Casco'); quebrado = sg < 0 and RAREZA != 'legendario'; fin = .66 if quebrado else 1.0; cl = [(i/6, q) for i, q in enumerate(CUERNO)]; ce = lambda u: h_(*(curva(cl, u)*V(sg, 1, 1))); r = lambda u: float(np.interp(u, (0, .10, .35, .62, .84, 1), (.064, .062, .054, .043, .026, .002))); K = 40; N = Z; S = []
    for i in range(K + 1):
        u = fin*i/K; d = uni(ce(min(1, u + .03)) - ce(max(0, u - .03))); s_, N = marco(d, N); fi = 2*math.pi*1.15*suave((u - .10)/.56)*sg; a = s_*math.cos(fi) + N*math.sin(fi); b = N*math.cos(fi) - s_*math.sin(fi); w = 1 - suave((u - .64)/.14); S.append((u, ovalo(ce(u), a, b, r(u)*(1 + .10*w), r(u)*(1 + .10*w), n=8, p=2 + 3.4*w, fase=.5)))
    corte = [i for i, (u, _) in enumerate(S) if u <= .70][-1]; m.loft([q for _, q in S[:corte + 1]], lambda u, k, c, n: fierro(n, .42 if k % 2 else .20), 'Metal', (True, quebrado), jit=.06)
    c0 = ce(.055); d0 = uni(ce(.10) - ce(.0)); [aro(m, ce(u), uni(ce(u + .03) - ce(u - .03)), r(u) + .006, g, bronce, n=16, n2=6) for u, g in ((.075, .0175), (.125, .010))]
    if quebrado:
        c, d = ce(fin), uni(ce(fin) - ce(fin - .05)); bola(m, c + d*.026, (.052, .052, .052), bronce, 'Metal', n=12, eje=d, jit=.03); aro(m, c - d*.012, d, r(fin) + .008, .0135, bronce, n=14, n2=6); m.gema(c + d*.076, d, .016, .014, O0, 'Metal', n=7)
    else:
        T_ = S[corte:]; n = len(T_) - 1
        for i in range(n): m.loft([T_[i][1], T_[i + 1][1]], V(1, 1, 1), f'Brasa{min(6, int(7*(i + .4)/n))}', (False, i == n - 1), jit=0, jit_p=0)

# ============================================================================== QUE NADA SE ATRAVIESE
def fuera(m, piezas, P, n, hueco=.006, lejos=.5):
    """Cuánto hay que correr estos puntos hacia n para que queden por delante de esas piezas (negativo: ya están libres)."""
    n = uni(n); r = m.pegar([q for q in piezas if q in m.piezas], [np.asarray(p, float) + n*lejos for p in P], [-n]*len(P)); return max([float(np.dot(q[0] - p, n)) for p, q in zip(P, r) if q is not None] + [-9.0]) + hueco
def cae(m, a, sale, L, w, g, piezas, tope=62):
    """Algo duro que cuelga de a: se abre y se corre lo justo para apoyarse en la pierna sin meterse. Devuelve (de dónde cuelga, costado, hacia abajo, hacia afuera)."""
    d = uni(np.asarray(sale, float)*V(1, 0, 1)); s = uni(np.cross(Y, d)); me = None
    for gr in range(2, tope, 3):
        t = math.radians(gr); v = -Y*math.cos(t) + d*math.sin(t); o = d*math.cos(t) + Y*math.sin(t); k = max(0.0, fuera(m, piezas, [a + v*L*u + s*w*x - o*g for u in (.12, .25, .38, .5, .62, .75, .88, 1.0) for x in (-1, 0, 1)], o, .004)); me = min(me or (9,), (k + .0020*gr, gr, a + o*k, s, v, o), key=lambda z: z[0])
    return me[2:]

# ============================================================================== ARMADURA
def cupo(E): return torso_en(E)
def mandil(m, E, d):
    """El peto del mandil: cuero grueso, rojo de tanto fuego, con sus quemaduras de chispa."""
    f = torso_en(E); m.pieza('Mandil', (0, 0, 0)); s0 = superficie(lambda g, y: f(g, y, .046), lambda g, y: f(g, y, -.25)); L = [(0, 1.366), (22, 1.374), (36, 1.392, 1), (45, 1.310), (60, 1.205), (82, 1.100), (99, 1.0), (103, .900, 1), (55, .886), (0, .882)]; B = linea(espejado(L), cerrada=True, n=5)
    chapa(m, s0, B, du=7.5, dv=.044, grosor=.022, col=lambda u, v, p, n, dd: R3 if dd < .012 else rojo(n, .44 - .10*gau(v, .92, .05)), mat='Cuero', esc=ESC_T, jit=.06)
    ribete(m, s0, linea(L[:8], n=5) if False else linea([(-q[0], *q[1:]) for q in L[1:8][::-1]] + L[:8], n=5), .0125, lambda u, k, c, n: negra(n, .5), 'Cuero', alza=.004, esc=ESC_T, paso=.05, n=6); IN = linea([(-q[0]*.92, q[1] - (.024 if q[1] > 1.36 else 0), *q[2:]) for q in L[1:8][::-1]] + [(q[0]*.92, q[1] - (.024 if q[1] > 1.36 else 0), *q[2:]) for q in L[:8]], n=6)
    costura(m, [(*(lambda q: (q[0] + q[1]*.002, q[1]))(s0(*a)), uni(s0(*b)[0] - s0(*a)[0])) for a, b in zip(IN[:-1], IN[1:])][::2], .017, .0036, O2, 'Tela')
    az = random.Random(12)
    for g, y, r in ((46, 1.03, .017), (-52, 1.10, .013), (24, .965, .012), (-28, .945, .019), (62, 1.07, .010), (-66, .985, .012), (12, 1.045, .009)): p, n = s0(g, y); m.gema(p + n*.002, n, r*1.35, .0035, R4, 'Cuero', n=9, jit_p=0); m.gema(p + n*.0045, n, r*.80, .0030, K4, 'Cuero', n=8, jit_p=0)
def tirantes(m, E):
    f = torso_en(E); m.pieza('Tirantes', (0, 0, 0)); s0 = superficie(lambda g, y: f(g, y, .050), lambda g, y: f(g, y, -.25))
    for sg in (1, -1): correa(m, s0, [(sg*36, 1.372), (sg*46, 1.440), (sg*66, 1.492), (sg*98, 1.500), (sg*130, 1.462), (sg*152, 1.390), (sg*166, 1.300)], .034, .022, negra_, 'Cuero', n=5, canto=K2); p, n = s0(sg*37, 1.384); hebilla(m, p + n*.012, n, s0(sg*46, 1.44)[0] - p, .036)
    correa(m, s0, [(103, 1.150), (112, 1.188), (122, 1.224), (136, 1.258), (150, 1.284), (166, 1.300)], .030, .024, negra_, 'Cuero', n=5, canto=R3); p, n = s0(126, 1.236); hebilla(m, p + n*.012, n, s0(136, 1.258)[0] - p, .032)          # la que sujeta el yunque: sale del aro del hombro y se pierde debajo del fuelle
def puerta(m, E, viva=False):
    """La puerta del horno, en medio del pecho. La huella está calada: lo que se ve adentro es el fuego. Es su corazón."""
    f = torso_en(E); m.pieza('Puerta', (0, 0, 0)); s0 = superficie(lambda g, y: f(g, y, .060), lambda g, y: f(g, y, -.25)); c, n = s0(0, 1.196); n = uni(n + E.giro('Pecho', Y)*.06); c = c + n*.022; F = plano(c, n, E.giro('Pecho', Y)); q = lambda x, y, h=0.0: F(x, y)[0] + n*h
    disco(m, c - n*.012, n, .150, .020, A3, n=22, col_canto=A2); aro(m, c + n*.010, n, .130, .0215, lambda u, k, cc, nn: fierro(nn, .60), n=26, n2=7); [remache(m, q(.130*math.cos(a), .130*math.sin(a), .026), n, .0125, .010) for a in np.linspace(0, 2*math.pi, 9)[:-1] + .39]
    aro(m, c + n*.012, n, .1035, .0060, V(1, 1, 1), 'Brasa3', n=26, n2=5)
    if viva:                                                                                                             # viva: la hoja es una pieza aparte, con su bisagra, y adentro está el horno
        az = random.Random(6); R_ = lambda r, k=22: np.array([q(r*math.cos(a), r*math.sin(a), .009) for a in np.linspace(0, 2*math.pi, k + 1)[:-1]]); m.loft([R_(.097), R_(.070), R_(.042), R_(.014)], V(1, 1, 1), 'Brasa4', (False, True), jit=0)
        for _ in range(16): a, r = az.uniform(0, 6.28), .078*math.sqrt(az.random()); m.gema(q(r*math.cos(a), r*math.sin(a)*.8 - .018, .012), uni(n + V(az.uniform(-.6, .6), az.uniform(-.6, .6), 0)), az.uniform(.012, .022), .010, V(1, 1, 1), f'Brasa{az.choice((1, 2, 2, 3, 5))}', n=6, jit=.1)
        m.pieza('PuertaH', q(.112, 0, .014), 'Puerta'); m.en('PuertaH')
    m.loft([np.array([q(r*math.cos(a), r*math.sin(a), h) for a in np.linspace(0, 2*math.pi, 23)[:-1]]) for r, h in ((.099, .004), (.096, .020), (.070, .027), (.030, .030), (.004, .031))], lambda u, k, cc, nn: mz(A4, A3, sube(nn, .5, .5)), 'Metal', (False, True), jit=.06)
    P_ = superficie(lambda x, y: F(x, y)[0] + n*(.031 - .75*(x*x + y*y)), lambda x, y: F(x, y)[0] - n); huella_fuego(m, P_, 0, -.006, .070, lambda i, j, cc, nn: mz(A2, A0, sube(nn, .5)), alto=.009, mat2=('Brasa0', 'Brasa1', 'Brasa2') if RAREZA == 'normal' else ('Brasa3', 'Brasa4', 'Brasa6'))
    for y in (.050, -.050): m.caja(q(.118, y, .022), E.giro('Pecho', X), uni(E.giro('Pecho', Y)), n, (.026, .017, .013), fierro_, 'Metal', b=.3); remache(m, q(.140, y, .036), n, .0085, .007)
    m.tubo([q(-.105, .040, .026), q(-.128, .010, .046), q(-.122, -.035, .046), q(-.104, -.052, .028)], [.0095, .0110, .0110, .0095], bronce, 'Metal', n=7)
    return dict(c=c, n=n, x=uni(q(1, 0) - q(0, 0)), y=uni(q(0, 1) - q(0, 0)))
def tubo_cobre(m, E, ini):
    """Del fuelle a la puerta, por debajo del brazo derecho: por ahí respira el fuego."""
    f = torso_en(E); m.pieza('Tubo', (0, 0, 0)); k = .092; P = [ini[0], ini[0] + ini[1]*.060] + [f(g, y, kk) for g, y, kk in ((-146, .950, .140), (-126, .962, .114), (-104, .985, .100), (-80, 1.040, .094), (-58, 1.100, .090), (-40, 1.150, .092))] + [f(-24, 1.180, .096)]
    L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 64; X_ = [curva(cl, i/K) for i in range(K + 1)]; m.tubo(X_, [.0275 + (.0045 if i % 2 else 0) for i in range(K + 1)], cobre, 'Metal', n=9, jit=.04)
    for u in (.02, .26, .52, .78, .985): i = int(u*K); d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); aro(m, X_[i], d, .031, .0115, bronce, n=14, n2=6)
FUELLE = [(0, -.335, 1), (.062, -.292), (.140, -.196), (.222, -.070), (.274, .056), (.276, .160), (.228, .242), (.146, .276), (.064, .254), (0, .204, 1)]
def fuelle(m, E, abre=1.0, tau=-13, viva=None):
    """El fuelle, a la espalda. Respira cuando él respira: si se enoja, se abre entero y le sopla las brasas. Por algo tiene esa forma."""
    m.pieza('Fuelle', (0, 0, 0)); pasa = lambda q: viva is not None and m.en(q); ex, ey, n = E.giro('Pecho', X), E.giro('Pecho', Y), -E.giro('Pecho', Z); n = uni(n - ey*.02); t = math.radians(tau); ax, ay = ex*math.cos(t) + ey*math.sin(t), ey*math.cos(t) - ex*math.sin(t); o = E.mundo('Pecho', V(-.004, 1.258, -.312)); n = uni(np.cross(ay, ax)*(1 if np.dot(np.cross(ay, ax), n) > 0 else -1)); B = linea(FUELLE + [(-q[0], *q[1:]) for q in FUELLE[1:-1][::-1]], cerrada=True, n=5)
    alto = lambda y: .030 + abre*mz(.040, .185, suave((y + .33)/.56)); pt = lambda x, y, h: o + ax*x + ay*y + n*h; fo = superficie(lambda x, y: pt(x, y, alto(y)), lambda x, y: pt(x, y, -1)); fi = superficie(lambda x, y: pt(x, y, .026), lambda x, y: pt(x, y, -1))
    tabla_ = lambda u, v, p, nn, d: M3 if d < .010 else mz(madera(nn, .40 + .10*((int((u + .5)/.092) % 3) - 1)), M4, .75*(abs(((u + .5)/.092) % 1 - .5) > .455)); us = np.linspace(-.29, .29, 14); vs = np.linspace(-.335, .276, 12)
    if viva is not None: viva.update(o=o, n=n, ax=ax, ay=ay, alto=alto); m.pieza('FuelleT', pt(0, -.345, .046), 'Fuelle'); m.pieza('FuelleP', (0, 0, 0), 'Fuelle')          # la tabla de afuera gira en la punta de abajo; el cuero, entre las dos
    pasa('FuelleT'); chapa(m, fo, B, du=.046, dv=.062, grosor=.026, col=tabla_, mat='Cuero', jit=.07); pasa('Fuelle'); chapa(m, fi, B, du=.09, dv=.09, grosor=.022, col=lambda u, v, p, nn, d: madera(nn, .30), mat='Cuero', jit=.05)
    N_ = 8; R_ = []                                                                                                      # los pliegues de cuero
    for j in range(N_ + 1): u = j/N_; k = (1.035 if j % 2 else .905) if 0 < j < N_ else .945; R_.append(np.array([pt(x*k, (y + .02)*k - .02, mz(.028, alto(y) - .024, u)) for x, y in B]))
    pasa('FuelleP'); m.loft(R_, lambda u, k, c, nn: mz(rojo(nn, .52), R4, .35*(int(u*N_) % 2)), 'Cuero', (False, False), jit=.05); pasa('FuelleT')
    for F_, h in ((fo, .004),):
        L_ = [0]; Q = np.vstack([B, B[:1]])
        for a, b in zip(Q[:-1], Q[1:]): L_.append(L_[-1] + np.linalg.norm(b - a))
        for l in np.arange(.02, L_[-1], .062): i = max(0, np.searchsorted(L_, l) - 1); w = (l - L_[i])/max(1e-9, L_[i + 1] - L_[i]); x, y = Q[i]*(1 - w) + Q[i + 1]*w; p, nn = F_(x*.925, (y + .02)*.925 - .02); remache(m, p + nn*h, nn, .0125, .009)
    correa(m, fo, [(0, .196), (0, -.300)], .026, .013, fierro_, 'Metal', n=6, canto=A1); correa(m, fo, [(-.262, .078), (0, .092), (.262, .078)], .024, .014, fierro_, 'Metal', n=6, canto=A1)
    p, nn = fo(0, .036); disco(m, p + nn*.018, nn, .128, .012, A3, n=22, col_canto=A2); aro(m, p + nn*.026, nn, .118, .0125, bronce, n=26, n2=6); huella_fuego(m, plano(p + nn*.030, nn, ay), 0, -.012, .082, lambda i, j, c, q: mz(O2, O0, sube(q, .40, .5)), alto=.014)
    pasa('Fuelle'); b = pt(0, -.322, .026 + .5*(alto(-.32) - .026)); dn = -ay; S_, N__ = marco(dn, n); m.loft([ovalo(b + dn*h, S_, N__, r, r*.86, n=12, p=2.2, fase=.5) for h, r in ((-.040, .060), (.000, .058), (.020, .046), (.044, .036), (.058, .034))], cobre, 'Metal', jit=.04); [aro(m, b + dn*h, dn, r, .0105, bronce, n=16, n2=6, r2=r*.86) for h, r in ((.004, .058), (.050, .035))]
    f = torso_en(E); s0 = superficie(lambda g, y: f(g, y, .054), lambda g, y: f(g, y, -.25))
    return b + dn*.054, uni(dn*.35 - ex*.9 + n*.2)
def collar(m, E):
    """Collar de cuero con púas. De ahí cuelga la bolsa: en su pueblo se la confían a él, porque nadie se la va a quitar."""
    m.pieza('Collar', (0, 0, 0)); q = lambda g, y=0.0, k=0.0: E.mundo('Cuello', V(math.sin(math.radians(g))*(.312 + k), 1.492 + y - .034*math.cos(math.radians(g)), .010 + math.cos(math.radians(g))*((.236 if math.cos(math.radians(g)) > 0 else .262) + k))); s = superficie(lambda g, y: q(g, y), lambda g, y: q(g, y, -.2)); gs = np.linspace(0, 360, 41)[:-1]
    m.loft([np.array([q(g, y, k) for g in gs]) for y, k in ((-.036, -.004), (-.032, .020), (.032, .020), (.036, -.004))], negra_, 'Cuero', (False, False), jit=.05)
    for g in range(75, 316, 30):                                                                                          # adelante no lleva: ahí apoya la mandíbula
        p, n = s(g, 0); p = p + n*.018; S_, N_ = marco(n, Y); disco(m, p, n, .024, .006, A2, n=10); m.loft([ovalo(p + n*h, S_, N_, r, r, n=7, p=2, fase=.5) for h, r in ((.004, .0185), (.030, .0125), (.060, .0015))], lambda u, k, c, nn: fierro(nn, .60), 'Metal', jit=.04)
    return s(45, 0)
def bolsa(m, E, p, n):
    """La bolsa de la plata: cuelga del collar y se apoya en lo que haya debajo."""
    m.pieza('Bolsa', (0, 0, 0)); n = uni(n*V(1, 0, 1)); p = p + n*.020; aro(m, p - Y*.030, uni(np.cross(n, Y)), .026, .0075, bronce, n=14, n2=6, arriba=Y); a = p - Y*.050; sd = uni(np.cross(Y, n)); c = a - Y*.092 + n*.030
    k = fuera(m, ('Mandil', 'Tirantes', 'Pecho', 'HombreraD', 'HombroD'), [c + Y*y + sd*w*x - n*t for y, w, t in ((-.078, .062, .046), (-.046, .080, .060), (-.004, .080, .058), (.034, .060, .044)) for x in (-1, -.5, 0, .5, 1)], n); c = c + n*max(0, k)
    m.loft([ovalo(c + Y*y, sd, n, w, t, n=14, p=2.4, fase=.5) for y, w, t in ((-.086, .030, .022), (-.078, .062, .046), (-.046, .080, .060), (-.004, .080, .058), (.034, .060, .044), (.056, .036, .028), (.068, .034, .026), (.086, .054, .040))], cuero_, 'Cuero', jit=.05); cuerda(m, [c + (sd*math.cos(t)*.040 + n*math.sin(t)*.032 + Y*.060) for t in np.linspace(0, 2*math.pi, 17)], .0085, O1, O2)
    disco(m, c + n*.058 - Y*.022, n, .030, .006, bronce(0, 0, 0, n), n=14, col_canto=O2); m.tubo([a + Y*.022, c + Y*.060], [.0075]*2, L2, 'Cuero', n=5); [disco(m, c + sd*x + Y*.090 + n*z, uni(Y + sd*x*8 + n*z*6), .022, .005, O1, n=11, col_canto=O2) for x, z in ((-.016, .006), (.018, .010), (.002, -.012))]

def yunque_en(m, q, b, up, w):
    """El yunque solo: q(x, y, z) lo ubica; b = a qué altura va la base."""
    sec = lambda y, x0, x1, z: np.array([q(x, b + y, zz) for x, zz in ((x1, z*.72), (x1 - .012, z), (x0 + .012, z), (x0, z*.72), (x0, -z*.72), (x0 + .012, -z), (x1 - .012, -z), (x1, -z*.72))]); out = uni(q(1, 0, 0) - q(0, 0, 0))
    m.loft([sec(0, -.112, .112, .092), sec(.020, -.112, .112, .092), sec(.030, -.098, .098, .080), sec(.052, -.062, .060, .050), sec(.076, -.056, .054, .046), sec(.098, -.078, .076, .056), sec(.112, -.112, .104, .064)], fierro_, 'Metal', jit=.07)      # pie, cintura
    m.loft([sec(.108, -.120, .100, .064), sec(.114, -.126, .104, .068), sec(.166, -.126, .104, .068), sec(.173, -.120, .098, .063)], lambda u, k, c, n: mz(A2, A0, sube(n, .35, .6)) if np.dot(n, up) > .7 else fierro(n, .50), 'Metal', jit=.05)      # la mesa, gastada de tanto martillo
    m.loft([ovalo(q(x, b + y), w, up, rz_, ru, rd, n=12, p=2.5, fase=.5) for x, y, rz_, ru, rd in ((.092, .130, .060, .032, .034), (.120, .131, .058, .031, .038), (.170, .134, .050, .029, .034), (.225, .141, .038, .024, .026), (.280, .153, .023, .016, .017), (.326, .168, .004, .004, .004))], lambda u, k, c, n: mz(A3, A0, sube(n, .34, .6)), 'Metal', jit=.05)      # el cuerno
    m.caja(q(-.092, b + .174), out, w, up, (.011, .011, .002), K4, 'Metal', b=.1); [remache(m, q(x, b + .024, z), up, .0125, .010) for x in (-.092, .092) for z in (.066, -.066)]
def yunque(m):
    """El yunque, amarrado al hombro izquierdo. El cuerno hace de púa. Cuando para a descansar lo baja y se arregla el filo."""
    sg = 1; H_ = HOMBRO.copy(); m.pieza('HombreraD', H_, 'HombroD'); up = uni(V(.40, .91, -.03)); out = uni(V(.91, -.40, .02)); w = np.cross(up, out); w = w if w[2] > 0 else -w; q = lambda x, y, z=0.0: H_ + out*x + up*y + w*z
    perf = [(-.075, .186), (.010, .194), (.075, .176), (.122, .134), (.146, .070)]; an = lambda h, r: np.array([H_ + up*h + (out*math.cos(a) + w*math.sin(a))*r for a in (2*math.pi*(i + .5)/22 for i in range(22))])
    m.loft([an(h, r) for h, r in perf], lambda u, k, c, n: negra(n, .46), 'Cuero', (False, True), jit=.05); m.loft([an(h, r*.92) for h, r in perf[:3]], lambda *a: K4, 'Cuero', (False, False), hueco=True, jit=.02); m.tubo([H_ + up*-.072 + (out*math.cos(a) + w*math.sin(a))*.190 for a in np.linspace(0, 2*math.pi, 31)], [.0135]*31, lambda u, k, c, n: rojo(n, .5), 'Cuero', n=6, tapas=(False, False)); [remache(m, H_ + up*-.030 + (out*math.cos(a) + w*math.sin(a))*.192, out*math.cos(a) + w*math.sin(a), .0125, .009) for a in np.linspace(0, 2*math.pi, 15)[:-1]]
    yunque_en(m, q, .140, up, w)
    fb, *_ = musculos(1); m.en('BrazoD'); s = superficie(lambda g, t: fb(g, t)[0] + uni(fb(g, t)[0] - mz(HOMBRO, CODO, t))*.018, lambda g, t: mz(HOMBRO, CODO, t))
    for t in (.50, .64): correa(m, s, [(g, t) for g in range(0, 361, 24)], .0165, .013, negra_ if t < .6 else rojo_, 'Cuero', n=2, canto=K2 if t < .6 else R3)
    p, n = s(15, .50); hebilla(m, p + n*.006, n, s(30, .50)[0] - p, .022)
def guante(m):
    """El guante de fragua, en la derecha: cuero crudo, con la boca chamuscada."""
    sg = -1; l = 'I'; _, fa, *_ = musculos(sg); C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); k = lambda t: .024 + .062*(1 - suave((t - .04)/.30)); fg = superficie(lambda g, t: fa(g, t)[0] + uni(fa(g, t)[0] - mz(C, W, t))*k(t), lambda g, t: mz(C, W, t)); m.en('Antebrazo' + l); an = lambda t, e=0.0: np.array([fg(g, t)[0] + fg(g, t)[1]*e for g in np.linspace(0, 360, 25)[:-1]])
    m.loft([an(t) for t in (.04, .10, .20, .32, .46, .60, .74, .88, 1.0)], lambda u, kk, c, n: mz(cuero(n, .50), L3*.55, max(0, 1 - u*6.5)), 'Cuero', (False, False), jit=.06); m.loft([an(t, -.014) for t in (.32, .20, .10, .04)], lambda *a: L3*.6, 'Cuero', (False, False), hueco=True, jit=.02); m.tubo([fg(g, .04)[0] for g in np.linspace(0, 360, 31)], [.0135]*31, lambda u, kk, c, n: L3*.7, 'Cuero', n=6, tapas=(False, False))
    s = superficie(lambda g, t: fg(g, t)[0] + fg(g, t)[1]*.002, lambda g, t: mz(C, W, t))
    for t in (.44, .78): correa(m, s, [(g, t) for g in range(0, 361, 24)], .0185, .012, rojo_, 'Cuero', n=2, canto=R3); p, n = s(20, t); hebilla(m, p + n*.006, n, s(36, t)[0] - p, .024)
    costura(m, [(*(lambda q: (q[0] + q[1]*.002, q[1]))(s(-62, t)), s(-62, t + .05)[0] - s(-62, t)[0]) for t in np.arange(.14, .40, .045)], .015, .0038, O2, 'Tela')
    for pz in ('Mano', 'Dedos', 'Puntas', 'Pulgar'):
        Fs = m.piezas[pz + l]['caras']
        if pz == 'Mano': u_ = max(i for i, q in enumerate(Fs) if q[3] == 'Piel'); Fs = Fs[:u_ + 1]                             # sin los mechones del dorso
        for q in Fs:
            if q[3] == 'Pelo': v = float(np.clip((float(q[2][0]) - .02)/.75, 0, 1)); q[2] = mz(L3, L1, .25 + .75*v**.6)*(1 + m.az.uniform(-.05, .05)); q[3] = 'Cuero'
        m.piezas[pz + l]['caras'] = Fs
    d, n, s_ = EJES_MANO[l]; k_ = KM; m.en('Mano' + l); fp = superficie(lambda x, y: W + (d*(.040 + y) + s_*x - n*(.078 - 2.2*x*x - .6*max(0, y - .05)))*k_, lambda x, y: W + d*(.04 + y)*k_ + s_*x*k_); B = linea([(-.080, -.060, 1), (0, -.070), (.080, -.060, 1), (.088, .040), (.074, .084, 1), (0, .092), (-.074, .084, 1), (-.088, .040)], cerrada=True, n=4); chapa(m, fp, B, du=.030, dv=.030, grosor=.012, col=lambda u, v, p, nn, dd: L3 if dd < .007 else cuero(nn, .52), mat='Cuero', esc=(k_, k_), jit=.06); [remache(m, *(lambda q: (q[0] + q[1]*.002, q[1]))(fp(x, .062)), .0135, .012, A1) for x in (-.052, 0, .052)]
def munequera(m):
    """En la izquierda, una herradura doblada en frío alrededor de la muñeca. Es para que se note."""
    sg = 1; l = 'D'; _, fa, *_ = musculos(sg); C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); s = superficie(lambda g, t: fa(g, t)[0] + uni(fa(g, t)[0] - mz(C, W, t))*.020, lambda g, t: mz(C, W, t)); an = lambda t, e: np.array([s(g, t)[0] + s(g, t)[1]*e for g in np.linspace(0, 360, 25)[:-1]])
    m.loft([an(.40, -.006), an(.42, .006), an(.58, .006), an(.74, .006), an(.92, .006), an(.94, -.006)], negra_, 'Cuero', (False, False), jit=.05); L_ = np.linalg.norm(W - C); es = (math.radians(1)*.125, L_); h = superficie(lambda x, y: s(8 + math.degrees(x/.125), .66 - y/L_)[0], lambda x, y: mz(C, W, .66 - y/L_)); herradura(m, h, .078, .0205, alza=.018, largo=1.12); [correa(m, s, [(g, t) for g in range(0, 361, 24)], .0125, .014, rojo_, 'Cuero', n=2, canto=R3) for t in (.45, .88)]

# ============================================================================== PANTALONES
def pantalon(m):
    """Cuero negro, metido en las botas. En la rodilla izquierda, el parche rojo."""
    m.en('Cadera'); an = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 41)[:-1]]); m.loft([an(y, k) for y, k in ((.602, .018), (.640, .026), (.700, .030), (.760, .032), (.820, .032), (.880, .030), (.915, .024))], negra_, 'Cuero', (True, False), jit=.05)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; _, _, fm, fc = musculos(sg); R, K_ = RODILLA*V(sg, 1, 1), TOBILLO*V(sg, 1, 1); I_ = INGLE*V(sg, 1, 1); gs = np.linspace(0, 360, 25)[:-1]; ar = lambda f, t, k, fa=0.0: np.array([f(g, t)[0] + f(g, t)[1]*(k + .0075*math.sin(math.radians(g*5) + fa)) for g in gs])
        m.en('Muslo' + l); m.loft([ar(fm, t, k, t*9) for t, k in ((-.08, .022), (.06, .030), (.20, .034), (.36, .034), (.52, .032), (.68, .032), (.84, .034), (.96, .038), (1.05, .036))], negra_, 'Cuero', jit=.05); m.en('Canilla' + l); m.loft([ar(fc, t, k, t*13) for t, k in ((-.06, .036), (.06, .044), (.16, .050), (.26, .054), (.33, .048), (.37, .030))], negra_, 'Cuero', jit=.05)
    _, _, fm, _ = musculos(1); m.en('MusloD'); L_ = np.linalg.norm(RODILLA - INGLE); ga = max(range(-180, 180, 5), key=lambda g: float(np.dot(fm.e(g), uni(V(.42, 0, 1))))); s_ = 1 if fm.e(ga + 20)[0] > fm.e(ga)[0] else -1
    F = superficie(lambda x, y: (lambda q: q[0] + q[1]*.043)(fm(ga + s_*math.degrees(x/.17), .80 - y/L_)), lambda x, y: mz(INGLE, RODILLA, .80 - y/L_)); B = [(-.066, -.062), (.060, -.070), (.070, .056), (-.056, .066)]; chapa(m, F, B, du=.034, dv=.034, grosor=.014, col=lambda u, v, p, n, d: rojo(n, .36), mat='Cuero', jit=.07); costura(m, [(*(lambda q: (q[0] + q[1]*.002, q[1]))(F(*c)), F(*(np.array(c)*.6))[0] - F(*c)[0]) for i in range(4) for u in (.14, .38, .62, .86) for c in [(np.array(B[i])*(1 - u) + np.array(B[(i + 1) % 4])*u)*.94]], .0085, .0036, O2, 'Tela')
def cinto(m):
    """Ancho y de fierro adelante. Todo lo que cuelga de ahí lo usa."""
    m.pieza('Cinto', (0, .885, -.005), 'Cadera'); an = lambda y, k: np.array([P_C(g, y, k) for g in np.linspace(0, 360, 45)[:-1]]); m.loft([an(.822, .044), an(.830, .064), an(.926, .064), an(.934, .046)], cuero_, 'Cuero', (False, False), jit=.05)
    for y in (.838, .918): m.tubo([P_C(g, y, .066) for g in np.linspace(0, 360, 45)], [.0080]*45, L3, 'Cuero', n=5, tapas=(False, False))
    [remache(m, P_C(g, .878, .066), polar(g), .0140, .011) for g in range(30, 336, 18)]
def broche(m, E):
    """La hebilla con la huella. Se acomoda entre el peto y el ruedo, por delante de los dos."""
    m.pieza('Broche', (0, 0, 0)); ex, c0 = E.giro('Cadera', X), E.mundo('Cadera', P_C(0, .876, .070)); q = lambda c, ey, x, y: c + ex*x + ey*y; me = None
    for g in range(-27, 28, 3):
        n = E.giro('Cadera', V(0, math.sin(math.radians(g)), math.cos(math.radians(g)))); ey = uni(np.cross(n, ex)); k = max(0.0, fuera(m, ('Mandil', 'Ruedo', 'Cinto'), [q(c0, ey, r*math.cos(t), r*math.sin(t)) for r in (.104, .075, .04) for t in np.linspace(0, 2*math.pi, 17)[:-1]], n, .003)); me = min(me or (9,), (k + .0016*abs(g), g, k, n, ey), key=lambda z: z[0])
    _, _, k, n, ey = me; c = c0 + n*k; k > .012 and m.loft([ovalo(c0 + (c - c0)*u - n*.01, ex, ey, .066, .066, n=14, p=2, fase=.5) for u in (0, 1)], A3, 'Metal', (False, False)); disco(m, c, n, .100, .018, A3, n=22, col_canto=A2); aro(m, c + n*.018, n, .088, .0145, lambda u, k, cc, nn: fierro(nn, .60), n=24, n2=7); huella_fuego(m, plano(c + n*.018, n, ey), 0, -.008, .060, lambda i, j, cc, nn: mz(O2, O0, sube(nn, .42, .5)), alto=.014)
def tenazas(m, E, g=60):
    """Cuelgan del cinto, por fuera del muslo."""
    a = E.mundo('Cadera', P_C(g, .846, .074)); m.pieza('Tenazas', (0, 0, 0)); a0 = a; a, s, v, o = cae(m, a, E.giro('Cadera', polar(g)), .330, .046, -.006, ('MusloD', 'CanillaD', 'Cinto', 'Cadera')); aro(m, a + v*.006 + o*.010, s, .030, .0080, bronce, n=12, n2=5); P0 = a + o*.030 + v*.096; m.gema(P0 + o*.016, o, .020, .014, bronce, 'Metal', n=8)
    for e in (1, -1): m.tubo([P0 + (s*x*e - v*y + o*(.007*e + z)) for x, y, z in ((.012, .104, -.006), (.034, .080, .0), (.038, .046, .0), (.014, .014, .0), (-.008, -.010, .0), (-.022, -.080, .004), (-.030, -.150, .008), (-.028, -.220, .012))], [.0125, .0130, .0130, .0150, .0150, .0110, .0100, .0105], lambda u, k, c, n: fierro(n, .52), 'Metal', n=7, jit=.05)
def carbon(m, E, g=-56):
    """Un saquito con carbones. Uno que otro sigue prendido."""
    a = E.mundo('Cadera', P_C(g, .846, .068)); m.pieza('Carbon', (0, 0, 0)); a, s, v, d = cae(m, a, E.giro('Cadera', polar(g)), .182, .072, .016, ('MusloI', 'CanillaI', 'Cinto', 'Cadera')); up = -v; c = a + v*.090 + d*.052; m.loft([ovalo(c + up*y, s, d, w, t, n=14, p=2.6, fase=.5) for y, w, t in ((-.086, .050, .036), (-.078, .082, .058), (-.030, .092, .066), (.030, .084, .060), (.060, .080, .056), (.066, .088, .062))], cuero_, 'Cuero', jit=.06); m.tubo([c + (s*math.cos(t)*.088 + d*math.sin(t)*.062 + up*.064) for t in np.linspace(0, 2*math.pi, 21)], [.0095]*21, L3, 'Cuero', n=5, tapas=(False, False)); az = random.Random(8)
    for i in range(11): p = c + s*az.uniform(-.058, .058) + d*az.uniform(-.036, .036) + up*az.uniform(.058, .092); r = az.uniform(.018, .028); br = i in (2, 5, 9); m.gema(p, uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), r, r*.85, V(1, 1, 1) if br else mz(N6, N4, az.random()), f'Brasa{2 + i % 3}' if br else 'Piel', n=6, jit=.12)
    correa(m, plano(c + d*.066 - up*.010, d, up), [(0, .074), (0, -.040)], .020, .008, rojo_, 'Cuero', n=4, canto=R3); remache(m, c + d*.074 - up*.036, d, .0125, .010)
def lena(m, E, g=222):
    """El atado de leña, atrás a la derecha. No es para su fragua: es para la puerta de alguien."""
    d = E.giro('Cadera', polar(g)); a = E.mundo('Cadera', P_C(g, .782, .110)); s = uni(np.cross(Y, d)); m.pieza('Lena', (0, 0, 0)); az = random.Random(5); ej = uni(s + Y*.16)
    k = fuera(m, ('MusloI', 'CanillaI', 'MusloD', 'Cadera', 'Cinto', 'Tubo'), [a + ej*.17*x + Y*y + d*(.020 - (.092 if abs(y) < .05 else .060)) for x in (-1, -.6, -.2, .2, .6, 1) for y in (-.070, -.03, .02, .070)], d); a = a + d*max(0, k)
    for x, y, r, L in ((0, 0, .032, .175), (.052, .006, .028, .160), (-.050, .010, .030, .168), (.026, .050, .029, .172), (-.026, .052, .027, .158), (.002, -.046, .028, .150)):
        c = a + d*(.020 + x) + Y*(y - .02); S_, N_ = marco(ej, Y); de = az.uniform(-.012, .012); q = lambda t, k: ovalo(c + ej*(L*t + de), S_, N_, r*k, r*k*.92, n=8, p=2.2, fase=.5); m.loft([q(-1, .92), q(-.96, 1), q(-.3, .95), q(.4, 1.03), q(.96, 1), q(1, .92)], lambda u, k, cc, n: M0 if k < 0 else madera(n, .30 + .10*(k % 2)), 'Cuero', jit=.09)
    for t in (-.52, .48): cuerda(m, [a + ej*(.165*t) + d*(.020 + .094*math.cos(b)) + Y*(.090*math.sin(b) - .016) for b in np.linspace(0, 2*math.pi, 19)], .0105, L0, L2, n=6)
    for t in (-.52, .48):                                                                                                 # dos tirantes: salen del cinto y abrazan el atado por arriba
        a0 = E.mundo('Cadera', P_C(g - math.degrees(.165*t/.33), .850, .070)); b0 = a + ej*(.165*t) + d*.020 + Y*.078; ce = [a0, mz(a0, b0, .5) + d*.012, b0]; m.loft([ovalo(p, ej, uni(np.cross(b0 - a0, ej)), .017, .0065, n=8, p=4, fase=.5) for p in ce], cuero_, 'Cuero', jit=.04); remache(m, a0 + d*.006, uni(d), .0110, .009)

def cuelga(E, p0, L, sale, n=9, viento=V(0, 0, 0), k=.055):
    """Una tira que cae de p0 y se acomoda sobre las piernas como estén. Devuelve sus puntos."""
    ca = []
    for l in 'DI': a, b, c = E.pos['Muslo' + l], E.pos['Canilla' + l], E.pos['Pie' + l]; ca += [(a, b, G.RM), (b, c, G.RC)]
    P = [np.asarray(p0, float)]; sale = uni(np.asarray(sale, float)*V(1, 0, 1)); vi = np.asarray(viento, float); d0 = uni(-Y + sale*.16)
    for i in range(1, n):
        u = i/(n - 1); p = P[-1] + uni(d0 + vi*u*1.6 - Y*.25)*L/(n - 1)
        for _ in range(3):
            for a, b, R in ca:
                t = float(np.clip(np.dot(p - a, b - a)/np.dot(b - a, b - a), 0, 1)); q = a + (b - a)*t; e = p - q; r = R(t) + k; dd = np.linalg.norm(e)
                if dd < r: e2 = uni(e + sale*.6*r); p = q + e2*r
        P.append(P[-1] + uni(p - P[-1])*L/(n - 1))
    return P
def despega(E, C, fr, k, vueltas=10):
    """La tela ya cosida contra las piernas: lo que quedó adentro sale por delante, y las costuras vecinas lo acompañan. C[columna, alto]."""
    C = np.array(C, float); ca = []
    for l in 'DI': a, b, c = E.pos['Muslo' + l], E.pos['Canilla' + l], E.pos['Pie' + l]; ca += [(a, b, G.RM), (b, c, G.RC)]
    for v in range(vueltas):
        if v < vueltas - 2: M = C.copy(); C[1:-1, 1:] = M[1:-1, 1:]*.64 + (M[:-2, 1:] + M[2:, 1:])*.18
        for a, b, R in ca:
            ax = uni(b - a); L2 = float(np.dot(b - a, b - a)); f = uni(fr + Y*.25); f = f - ax*np.dot(f, ax); f = uni(f) if np.linalg.norm(f) > .2 else fr
            for i in range(C.shape[0]):
                for j in range(1, C.shape[1]):
                    for _ in range(3):
                        p = C[i, j]; t = float(np.clip(np.dot(p - a, b - a)/L2, 0, 1)); e = p - (a + (b - a)*t); dd = np.linalg.norm(e); r = R(t) + k
                        if dd >= r: break
                        C[i, j] = p + uni(e/max(dd, 1e-6)*.45 + f)*(r - dd + .002)
    return C
RUEDO = {}
def ruedo(m, E, d):
    """El ruedo del mandil: cae entre las piernas, con la orilla comida por el fuego."""
    m.pieza('Ruedo', (0, 0, 0)); xs = np.linspace(-1, 1, 11); vi = d.get('viento', V(0, 0, 0)); az = random.Random(21); C = []
    for x in xs: g = x*40; p0 = E.mundo('Cadera', P_C(g, .846, .060)); C.append(cuelga(E, p0, .395 + .030*math.cos(x*5) + az.uniform(-.022, .022), E.giro('Cadera', polar(g*.8)), 10, vi, .072))
    C = despega(E, C, E.giro('Cadera', Z), .072); RUEDO['C'] = C.copy(); f = lambda i, j: C[j, i]; n_ = lambda i, j: (lambda a, b: uni(np.cross(a, b)))(C[min(10, j + 1), i] - C[max(0, j - 1), i], C[j, max(0, i - 1)] - C[j, min(9, i + 1)]); fr = E.giro('Cadera', Z)
    M_ = [[(lambda nn: (C[j, i], nn if np.dot(nn, fr) > 0 else -nn))(n_(i, j)) for j in range(11)] for i in range(10)]; tela(m, M_, .016, lambda u, v, c, n: mz(rojo(n, .44), K4, suave((u - .80)/.16)), 'Cuero', jit=.07)
    for j in range(0, 10): a, b = C[j, 9], C[j + 1, 9]; w = az.random(); w < .72 and m.tubo([a, mz(a, b, .5) + Y*.006, b], [.0065]*3, V(1, 1, 1), f'Brasa{1 + int(3*az.random())}', n=5, jit=0)
    for i in range(1, 7): [costura(m, [(M_[i][j][0] + M_[i][j][1]*.017, M_[i][j][1], -Y)], .016, .0036, O2, 'Tela') for j in (1, 9)]
    for i, j, r, br in ((6, 3, .024, 1), (4, 7, .017, 0), (7, 7, .030, 1), (3, 4, .012, 0), (5, 5, .014, 0)):               # quemaduras: algunas todavía prendidas
        p, nn = M_[i][j]; p = p + nn*.018; S_, N_ = marco(nn, Y); az2 = random.Random(i*7 + j); P = [p + (S_*math.cos(t) + N_*math.sin(t))*r*az2.uniform(.78, 1.22) for t in np.linspace(0, 2*math.pi, 12)[:-1]]; m.loft([np.array([p + (x - p)*k + nn*h for x in P]) for k, h in ((1.28, -.002), (1.12, .003))], R4, 'Cuero', (False, False), jit=.04); m.loft([np.array([p + (x - p)*k + nn*h for x in P]) for k, h in ((1.0, .003), (.98, .004))], K4, 'Cuero', (False, True), jit=.04); br and m.tubo(P + [P[0]], [.0032]*12, V(1, 1, 1), 'Brasa3', n=5, tapas=(False, False), jit=0)
    def en_tela(x, t):
        u, v = min(9.999, max(0, (x + 1)*5)), min(8.999, max(0, t*9)); i, j = int(v), int(u); a, b = v - i, u - j; me = lambda k: (M_[i][j][k]*(1 - b) + M_[i][j + 1][k]*b)*(1 - a) + (M_[i + 1][j][k]*(1 - b) + M_[i + 1][j + 1][k]*b)*a; return me(0) + uni(me(1))*.017
    bz = superficie(en_tela, lambda x, t: en_tela(x, t) - fr); B = linea([(-.46, .26, 1), (.46, .26, 1), (.42, .60, 1), (0, .67), (-.42, .60, 1)], cerrada=True, n=4)
    chapa(m, bz, B, du=.115, dv=.075, grosor=.010, col=lambda u, v, p, n, dd: rojo(n, .20), mat='Cuero', esc=(.16, .40), alza=.012, jit=.05); ribete(m, bz, [*B, B[0]], .0050, R4, 'Cuero', alza=.012, n=5); B2 = B*np.array([.86, 1]) + (np.array([0, .455]) - B*np.array([0, 1]))*.14; costura(m, [(*(lambda q: (q[0] + q[1]*.012, q[1]))(bz(*a)), bz(*b)[0] - bz(*a)[0]) for a, b in zip(B2, np.roll(B2, -1, 0)) if abs(a[1] - b[1]) + abs(a[0] - b[0])*.4 > .012][::2], .013, .0034, O2, 'Tela')      # el bolsillo
def herraduras(m, E, d):
    """Tiras de cuero con una herradura al final. Suenan al andar, y él no se molesta en que no suenen."""
    for i, (g, L) in enumerate(((88, .190), (118, .175), (-92, .190))):
        m.pieza(f'Tira{i}', (0, 0, 0)); p0 = E.mundo('Cadera', P_C(g, .836, .062)); sa = E.giro('Cadera', polar(g)); P = cuelga(E, p0, L, sa, 6, d.get('viento', V(0, 0, 0)), .078); s = uni(np.cross(Y, sa)); F = [[(p + s*.032*x + sa*.004, sa) for x in (-1, -.4, .4, 1)] for p in P]; tela(m, F, .012, lambda u, v, c, n, i=i: negra(n, .5) if i % 2 else rojo(n, .44), 'Cuero', jit=.05); c = P[-1] - Y*.045 + sa*.020; remache(m, P[-2] + sa*.018, sa, .0125, .010); herradura(m, plano(c, uni(sa + Y*.10)), .056, .0165, alza=.006)

# ============================================================================== ZAPATOS
def bota(m, sg):
    """Cañas de cuero con una canillera martillada; los dedos quedan afuera y la suela es una herradura."""
    l = 'D' if sg > 0 else 'I'; _, _, _, fc = musculos(sg); R, K_ = RODILLA*V(sg, 1, 1), TOBILLO*V(sg, 1, 1); x = K_[0]; gs = np.linspace(0, 360, 25)[:-1]; ar = lambda t, k: np.array([fc(g, t)[0] + fc(g, t)[1]*k for g in gs]); m.en('Canilla' + l)
    m.loft([ar(t, k) for t, k in ((.36, .034), (.40, .044), (.54, .036), (.70, .030), (.86, .030), (1.04, .036))], cuero_, 'Cuero', jit=.06); m.loft([ar(t, k) for t, k in ((.335, .034), (.35, .056), (.43, .056), (.445, .038))], rojo_, 'Cuero', jit=.05)
    gf = 90 if fc.e(90)[2] > 0 else -90; f = superficie(lambda u, t: (lambda q: q[0] + q[1]*(.050 - .010*t))(fc(gf + u, t)), lambda u, t: mz(R, K_, t)); es = (math.radians(1)*.125, .28); B = linea([(-52, .36, 1), (-26, .30), (0, .14, 1), (26, .30), (52, .36, 1), (58, .62), (44, .92, 1), (0, 1.0), (-44, .92, 1), (-58, .62)], cerrada=True, n=4); chapa(m, f, B, du=13, dv=.10, grosor=.016, col=plancha(.40, .008), esc=es, jit=.10); ribete(m, f, linea([(-52, .36, 1), (-26, .30), (0, .14, 1), (26, .30), (52, .36, 1)], n=5), .0110, bronce, alza=.004, esc=es, paso=.03, n=6)
    ribete(m, f, linea([(0, .16), (0, .96)], n=8), .0110, lambda u, k, c, n: fierro(n, .56), alza=-.003, esc=es, n=6); [remache(m, *(lambda q: (q[0] + q[1]*.002, q[1]))(f(u, t)), .0115, .009) for u in (-40, 40) for t in (.46, .66, .84)]
    m.en('Pie' + l); bo = lambda z, y, a, b, q_, k=.016: ovalo(V(x + sg*.004, y, z), X, Y, a + k, b + k, q_ + k*.6, n=16, p=2.5, fase=.5); m.loft([bo(-.158, .074, .070, .056, .064), bo(-.122, .084, .106, .078, .072), bo(-.026, .094, .130, .094, .080), bo(.060, .088, .144, .083, .074), bo(.098, .082, .147, .074, .068)], cuero_, 'Cuero', jit=.06); m.loft([ovalo(V(x, y, z), X, Z, a, b, n=16, p=2.2, fase=.5) for y, z, a, b in ((.250, -.034, .122, .128), (.170, -.030, .122, .132), (.100, -.012, .130, .148))], cuero_, 'Cuero', jit=.06)
    fp = superficie(lambda u, z: V(x + sg*.004 + math.sin(math.radians(u))*.160, .088 + math.cos(math.radians(u))*(.108 - .06*max(0, z)), z), lambda u, z: V(x, .05, z)); correa(m, fp, [(u, .040) for u in range(-96, 97, 24)], .024, .014, negra_, 'Cuero', n=2, canto=K2); p, n = fp(sg*-18, .040); hebilla(m, p + n*.008, n, X, .026)
    m.loft([np.array([V(x + sg*.004 + (sx*a)*k, y, -.03 + (z + .03)*k) for sx, a, z in ((1, .146, .112), (1, .156, .050), (1, .149, -.030), (1, .123, -.105), (1, .068, -.158), (-1, .068, -.158), (-1, .123, -.105), (-1, .149, -.030), (-1, .156, .050), (-1, .146, .112))][::-1]) for y, k in ((.012, .97), (.018, 1.0), (.052, 1.0), (.070, .95))], lambda u, k, c, n: L3*.55 if n[1] < -.5 else mz(L3, L3*.6, .5), 'Cuero', jit=.05)          # la suela, gruesa, metida en la herradura
    P = [V(x + sg*.004 + sx*a, .020, z) for sx, a, z in ((1, .150, .112), (1, .160, .050), (1, .152, -.030), (1, .126, -.105), (1, .070, -.160), (0, 0, -.178), (-1, .070, -.160), (-1, .126, -.105), (-1, .152, -.030), (-1, .160, .050), (-1, .150, .112))]; m.tubo([curva([(i/10, q) for i, q in enumerate(P)], u) for u in np.linspace(0, 1, 27)], [.0215]*27, lambda u, k, c, n: fierro(n, .50), 'Metal', n=6, jit=.05); [m.gema(q + uni((q - V(x, .02, -.03))*V(1, 0, 1))*.018, uni((q - V(x, .02, -.03))*V(1, 0, 1)), .0080, .006, A0, 'Metal', n=6) for q in P[1:-1]]

# ============================================================================== ARMA
HOJA = [(-.300, .200, .238, .003), (-.262, .150, .292, .010), (-.200, .105, .334, .015), (-.125, .070, .360, .019), (-.045, .050, .372, .021), (.035, .050, .370, .021), (.105, .074, .354, .018), (.165, .112, .328, .014), (.215, .160, .298, .009), (.250, .206, .264, .003)]      # (alto, donde nace, filo, grosor)
def hacha(m, Q, a, d, k=1.0, pz='Hacha', rojo_vivo=0.0, cual=0):
    """Una de las dos de la Yunta: por delante corta, por detrás es martillo. El filo guarda los colores del temple. rojo_vivo: 0 fría, 1 recién sacada del fuego."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); w = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (d*x + a*y + w*z)*k; m.pieza(pz, (0, 0, 0)); T_ = .500
    m.loft([ovalo(q(.014*math.sin((y + .22)*3.6), y), d, w, r*1.18*k, r*k, n=9, p=2.8, fase=.5) for y, r in ((-.262, .020), (-.250, .033), (-.215, .032), (-.190, .026), (.08, .0255), (.34, .028), (T_ + .100, .029), (T_ + .118, .022))], lambda u, kk, c, n: madera(n, .40), 'Cuero', jit=.08)
    for i in range(13): c = q(.014*math.sin((-.150 + .023*i + .22)*3.6), -.150 + .023*i); m.tubo([c + (d*math.cos(t)*.0325 + w*math.sin(t)*.0290)*k for t in np.linspace(0, 2*math.pi, 13)], [.0125*k]*13, (R1, R2, R2)[i % 3], 'Cuero', n=5, tapas=(False, False))
    c = q(0, -.272); aro(m, c - a*.012*k, w, .024*k, .0090*k, fierro(V(0, .4, .4), .5), n=14, n2=6)
    if cual == 1:                                                                                                        # el cencerro del toro que nunca le ganó
        la = uni((d if a[1] < -.3 else -d)*V(1, 0, 1)); e = c - a*.030*k; e2 = e + (la*.074 + Y*.004)*k*(1 if abs(a[1]) > .3 else 0); cadena(m, [e, (e + e2)/2 + Y*.004*k, e2, e2 - Y*.036*k], .0085*k, .0032*k); c2 = e2 - Y*.056*k; S_, N_ = d, w; m.loft([biselada(c2 - Y*y*k, X, Z, hx*k, hz*k, .3) for y, hx, hz in ((-.010, .016, .011), (.0, .030, .020), (.030, .036, .025), (.066, .044, .031), (.074, .049, .035), (.080, .047, .033))], bronce, 'Metal', (True, True), jit=.05); m.gema(c2 - Y*.086*k, Y, .012*k, .012*k, A2, 'Metal', n=7)
    m.loft([ovalo(q(0, y), d, w, .058*k*r, .050*k*r, n=8, p=4.0, fase=.5) for y, r in ((T_ - .088, .84), (T_ - .078, 1), (T_ + .078, 1), (T_ + .088, .84))], lambda u, kk, c, n: fierro(n, .42), 'Metal', jit=.06); [m.tubo([q(.062*math.cos(t), T_ + y, .054*math.sin(t)) for t in np.linspace(0, 2*math.pi, 17)], [.0095*k]*17, bronce, 'Metal', n=6, tapas=(False, False)) for y in (-.066, .066)]
    BA = (0, None, None, .094, .060, .050, .041, 0); cols = [lambda n: fierro(n, .30)]*3 + [lambda n: mz(T2, A2, .30)*(.72 + .45*sube(n)), lambda n: T1*(.80 + .40*sube(n)), lambda n: T0*(.82 + .36*sube(n)), lambda n: mz(B2, B0, sube(n, .46, .5))]; ro = (None, None, 0, 2, 3, 4, 6); az = random.Random(40 + cual); NB = 7
    hu = {(i, j, l): az.uniform(-.0032, .0032) for i in range(len(HOJA)) for j in range(NB + 1) for l in (1, -1)}                    # las huellas del martillo
    def pto(i, j, lado):
        y, x0, x1, g = HOJA[i]; an = x1 - x0; bo = i in (0, len(HOJA) - 1); xi = max(x0 + .20*an, x1 - .094*min(1, an/.17)); x = x0 if j == 0 else mz(x0, xi, j/3) if j < 3 else max(x0 + .20*an, x1 - BA[j]*min(1, an/.17)); gr = 0 if j == NB else g*(1.0 - .05*j if j < 4 else .74 - .10*(j - 4)) + (hu[i, j, lado] if 0 < j < 4 and not bo else 0); return q(x, T_ + y, lado*gr)
    for lado in (1, -1):
        for i in range(len(HOJA) - 1):
            for b in range(NB):
                X_ = np.array([pto(i, b, lado), pto(i, b + 1, lado), pto(i + 1, b + 1, lado), pto(i + 1, b, lado)])
                for tri in ((0, 1, 2), (0, 2, 3)):
                    Y_ = X_[list(tri)]; nn = np.cross(Y_[1] - Y_[0], Y_[2] - Y_[0]); l = np.linalg.norm(nn)
                    if l < 1e-10: continue
                    nn = nn/l
                    if np.dot(nn, w*lado) < 0: Y_, nn = Y_[::-1], -nn
                    if rojo_vivo and ro[b] is not None: m.cara(Y_, nn, V(1, 1, 1), f'Brasa{min(6, max(0, int(round(ro[b]*rojo_vivo + az.uniform(-.3, .3)))))}')
                    else: m.cara(Y_, nn, np.clip(cols[b](nn)*(1 + az.uniform(-.09, .09)), 0, 1), 'Metal')
    m.tubo([q(x0 + .002, T_ + y, 0) for y, x0, x1, g in HOJA[1:-1]], [(g*.95 + .003)*k for y, x0, x1, g in HOJA[1:-1]], lambda u, kk, c, n: fierro(n, .5), 'Metal', n=6, jit=.05)      # el lomo de la hoja
    for lado in (1, -1):                                                                                                 # la huella encendida, en bronce, y tres golpes de martillo
        f = superficie(lambda x, y, lado=lado: q(.158 + x, T_ - .010 + y, lado*(.0215 - .03*abs(x))), lambda x, y: q(.158 + x, T_ + y, 0)); e_ = lambda x, y, lado=lado: f(x*lado, y); huella_fuego(m, superficie(lambda x, y, lado=lado: q(.158 + x*lado, T_ - .010 + y, lado*.0205), lambda x, y: q(.158, T_, 0)), 0, 0, .052, lambda i, j, c, n: mz(O2, O0, sube(n, .42, .5)), alto=.008)
    P_ = ((-.030, .046), (-.060, .044), (-.082, .036), (-.100, .036), (-.122, .054), (-.166, .058), (-.186, .058), (-.196, .050)); m.loft([ovalo(q(x, T_), a, w, r*k, r*k, n=8, p=3.2, fase=.5) for x, r in P_], lambda u, kk, c, n: mz(A2, A0, sube(n, .5)) if np.dot(n, -d) > .8 else fierro(n, .46), 'Metal', jit=.06); aro(m, q(-.091, T_), d, .040*k, .0095*k, bronce, n=16, n2=6)      # el martillo
    for y in (.108,): m.gema(q(0, T_ + y), a, .026*k, .030*k, bronce, 'Metal', n=8)
    if rojo_vivo: az = random.Random(3 + cual); [m.gema(q(x1 + abs(az.gauss(0, .06)), T_ + y + az.gauss(0, .05), az.gauss(0, .05)), uni(d + a*az.uniform(-1, 1)), .0055*k, .017*k, V(1, 1, 1), f'Brasa{az.choice((4, 5, 6))}', n=4) for y, x0, x1, g in HOJA for _ in range(4)]

# ============================================================================== lo que se pone
def vestir(m, t):
    """Lo rígido: sigue a cada pieza del cuerpo."""
    H.pelaje_torso(m, lambda a, y: a < float(np.interp(y, (.90, 1.0, 1.10, 1.205, 1.31, 1.39), (108, 104, 88, 66, 51, 42))) or y < .94); H.hombro_peludo(m, -1); H.hombro_peludo(m, 1) if GESTO.get('sin_yunque') else yunque(m); H.pelaje_brazo(m, 1, ante=.36); H.pelaje_brazo(m, -1, ante=.0); guante(m); munequera(m); pantalon(m); cinto(m); [bota(m, s) for s in (1, -1)]; (H.copete(m) if GESTO.get('sin_casco') else (H.copete(m, 196), casco(m), RAREZA == 'legendario' and lava(m, None)))
def lava(m, E):
    """Solo en el legendario: grietas de lava en el fierro y un fuego bajo que no se le apaga en los hombros ni en la nuca."""
    import rottweiler_poses as PO
    az = random.Random(31); f = cascaron(m, .028); m.en('Casco')
    for _ in range(11):
        a, e = az.uniform(-50, 50), az.uniform(70, 142); P = [f(a, e)]
        for _ in range(4): a += az.uniform(-9, 9); e += az.uniform(-9, 9); P.append(f(a, e))
        m.trazo([(E.mundo('Casco', p) if False else p, n) for p, n in P], .0055, .006, V(1, 1, 1), f'Brasa{az.choice((3, 4, 5))}')
def telas(m, E, t, d):
    """Lo blando y las hachas: se hacen con la postura ya puesta."""
    p, n = collar(m, E); mandil(m, E, d); tirantes(m, E); bolsa(m, E, p, n); ini = fuelle(m, E, d.get('fuelle', 1.0)); puerta(m, E); tubo_cobre(m, E, ini); ruedo(m, E, d); broche(m, E); tenazas(m, E); carbon(m, E); lena(m, E); herraduras(m, E, d)
    for i, (l, c_a, c_m) in enumerate((('I', 'arma', 'mira'), ('D', 'arma2', 'mira2'))):
        if d.get(c_a) is not None: Q, a, de = E.agarre(l); piso_ = .80 if RAREZA == 'legendario' else 0.0; hacha(m, Q, d[c_a], d.get(c_m, V(0, 0, 1)), d.get('esc', 1.20), 'Hacha' + l, max(piso_, d.get('rojo2', d.get('rojo_vivo', 0.0)) if i else d.get('rojo_vivo', 0.0)), i)
