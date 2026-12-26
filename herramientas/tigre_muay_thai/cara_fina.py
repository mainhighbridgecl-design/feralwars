"""La cara de cerca: ojos con fibras y vidrio, nariz de cuero, orejas con pelo, hocico con poros, encías, lengua áspera y los colmillos (uno pegado con oro).

Lo de siempre (dónde va cada cosa y cómo actúa) vive en tigre_cabeza.py; aquí está cómo se ve de cerca."""
from tigre_carne import *
from tigre_huesos import HC, HU
_c = lambda *h: [np.asarray(rgb(x), float) for x in h]
CU0, CU1, CU2, CU3 = _c('#c98d7e', '#a2614f', '#69352f', '#38191a')                             # cuero de la nariz
EN0, EN1, EN2 = _c('#d9636a', '#a83a4a', '#5e1a2b')                                            # encías
def malla_liso(V_, F, col, mat): return Bloque(V_, F, col, mat, True)
def rejilla(P, col, mat, liso=True, cierra=False, vuelta=False, polo=False):
    """Superficie por una rejilla de puntos P (a, b, 3); col: función(centro, normal, i, j) o (a-1, b-1, 3) o un color."""
    P = np.asarray(P, float); a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b if cierra else b - 1), indexing='ij'); k = (j + 1) % b; q = lambda x, y: x*b + y; A, B, C, D = q(i, j), q(i, k), q(i + 1, k), q(i + 1, j); F = np.stack([np.stack([A, B, C], -1), np.stack([A, C, D], -1)], 2).reshape(-1, 3); X = P.reshape(-1, 3)
    if vuelta: F = F[:, ::-1]
    ii, jj = np.repeat(i.ravel(), 2), np.repeat(j.ravel(), 2)
    if polo: F = np.where(F < b, 0, F); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, ii, jj = F[ok], ii[ok], jj[ok]
    c = X[F].mean(1); n = nr(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])); co = col(c, n, ii, jj) if callable(col) else np.broadcast_to(np.asarray(col, float), (len(F), 3)); return Bloque(X, F, np.clip(co, 0, 1), mat, liso)
def tubo_liso(P, r, col, mat, n=8, arriba=Y, aplana=1.0):
    """Tubo parejo y suave por la línea P; r: número o uno por punto."""
    P = np.asarray(P, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); N = np.asarray(arriba, float); R = []
    for i in range(m): S, N = marco(P[min(i + 1, m - 1)] - P[max(i - 1, 0)], N); a = TAU*np.arange(n)/n; R.append(P[i] + (np.cos(a)[:, None]*S + np.sin(a)[:, None]*N*aplana)*r[i])
    return rejilla(np.array(R), col, mat, True, True)
def grano_(c, f, s=0): return ruido(c, f, s)[:, None]

# ------------------------------------------------------------------------------ el ojo
def globo(C, R, n, l, u, N, L, U, pupila, alto=1.0, tonos=None, ri=.640, rp0=.27, borde=.60):
    """Globo, iris con fibras hundido y la córnea de vidrio por encima. n,l,u: el ojo quieto; N,L,U: hacia dónde mira. En el mundo de la cabeza."""
    B = []; an = lambda e, x, y, b, a, r: C + (e*np.cos(b)[..., None] + (x*np.cos(a)[..., None] + y*np.sin(a)[..., None])*np.sin(b)[..., None])*R*np.asarray(r)[..., None]
    b, a = np.meshgrid(np.concatenate([[ri, ri + .025, ri + .05, ri + .09], np.linspace(ri + .16, 1.50, 12)]), np.linspace(0, TAU, 49)[:-1], indexing='ij'); B.append(rejilla(an(N, L, U, b, a, np.ones_like(b)), lambda c, q, i, j: mz(np.asarray(CR0), np.asarray(rgb('#e8c9b0')), np.clip((i[:, None] - 7)/8, 0, 1)*.75 + .10*np.clip(grano_(c, 60, 2), 0, 1))*np.array([.10, .30, .72] + [1.0]*20)[i][:, None], 'Ojo', True, True))
    T0_, T1_, T2_, T3_ = [np.asarray(x, float) for x in (tonos or (IR0, IR1, IR2, rgb('#7a3a04')))]; rp = rp0*pupila; k = 144; nb = 16; t = np.linspace(0, 1, nb); b0 = rp*.96 + (ri - rp*.96)*t; b, a = np.meshgrid(b0, np.linspace(0, TAU, k + 1)[:-1], indexing='ij'); hun = 1.0 - .075*np.sin(np.pi*np.clip(t*.9 + .05, 0, 1))**.8*(1 - t)**.35 - .010*(1 - t); az = np.random.default_rng(4); fib = az.normal(0, 1, k); fib = .5*fib + .5*np.roll(fib, 1); fi2 = az.normal(0, 1, k)
    def ciris(c, q, i, j):
        f = (i + .5)/(nb - 1); f = f[:, None]; x = (fib[j]*.6 + fi2[j]*np.where(i % 3 == 0, .5, .2))[:, None]; base = mz(mz(T0_, T1_, np.clip(f*1.9 - .25, 0, 1)), T2_, np.clip(f*2.4 - 1.35, 0, 1)); base = base*(1 + .17*x); base = mz(base, T3_, np.clip(1 - f*5, 0, 1)*.75)          # corona oscura junto a la pupila
        v = ((c - C) @ U)[:, None]/R; base = base*np.clip(.86 - .62*v, .42, 1.30); return mz(base, np.asarray(NEG), np.clip((f - .90)/.10, 0, 1)*.96)
    B.append(rejilla(an(N, L, U, b, a, np.broadcast_to(hun[:, None], b.shape)), ciris, 'Iris', True, True))
    b, a = np.meshgrid(np.linspace(0, rp*1.02, 5), np.linspace(0, TAU, 49)[:-1], indexing='ij'); B.append(rejilla(an(N, L, U, b, a, np.full(b.shape, hun[0] - .004)), np.asarray(NEG)*.4, 'Pupila', True, True, polo=True))
    b, a = np.meshgrid(np.linspace(0, ri*1.08, 14), np.linspace(0, TAU, 65)[:-1], indexing='ij'); B.append(rejilla(an(N, L, U, b, a, 1.003 + .040*np.cos(np.clip(b/(ri*1.08), 0, 1)*np.pi/2)**1.6), np.ones(3), 'Vidrio', True, True, polo=True)); return B
def _tc(): import tigre_cabeza; return tigre_cabeza
def _mata(*a, **k): from tigre_cuerpo import Figura; return Figura.mata(None, *a, **k)
def viste(m, B, rumbo, L, que='pelo', paso=.0085, az=None, grueso=.8, cols=None, fuera=None):
    """Siembra pelo corto sobre un bloque. rumbo: vector o f(puntos, normales); L: largo o f(puntos). fuera: centro del bulto, para que las normales miren hacia afuera."""
    az = az or np.random.default_rng(3); T = B.V.astype(float)[B.F]; X, i = siembra(T, paso, az); N = nr(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))[i]
    if fuera is not None: N = np.where(((X - fuera)*N).sum(1, keepdims=True) < 0, -N, N)
    d = rumbo(X, N) if callable(rumbo) else np.broadcast_to(np.asarray(rumbo, float), X.shape); _mata(m.piezas[m.act]['caras'], X, N, d, L(X) if callable(L) else np.full(len(X), float(L)), que == 'crema', az, grueso, None if cols is None else (np.broadcast_to(np.asarray(cols[0], float), X.shape)*az.uniform(.88, 1.08, len(X))[:, None], np.broadcast_to(np.asarray(cols[1], float), X.shape)*az.uniform(.90, 1.08, len(X))[:, None]))
def suelda(T, e=1e-5):
    """Triángulos sueltos -> vértices compartidos, para que la luz corra suave."""
    q = np.round(T.reshape(-1, 3)/e).astype(np.int64); _, i, j = np.unique(q, axis=0, return_index=True, return_inverse=True); F = j.reshape(-1, 3); X = T.reshape(-1, 3)[i]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); return X, F[ok]

def ojo(m, s, abre=1.0, abajo=.62, inclina=14, mira=(0, 0), pupila=1.0, lloroso=False, feliz=False):
    TC = _tc(); caras = m.piezas[m.act]['caras']; n, l, u = TC.eje_ojo(s); C = HC + V(s*TC.OJO_C[0], TC.OJO_C[1], TC.OJO_C[2])*HU; R = TC.OJO_R*HU; rr = eje_giro(n, math.radians(s*inclina)); l2, u2 = rr @ l, rr @ u; az = np.random.default_rng(6 + s)
    esf = lambda a, b, r=1.0, L=l2, U=u2: C + (n*(np.cos(b)*np.cos(a))[..., None] + L*(np.cos(b)*np.sin(a))[..., None] + U*np.sin(b)[..., None])*R*r
    if feliz:
        a = np.linspace(0, TAU, 45)[:-1]; b = np.linspace(.03, 1.45, 12); bb, aa = np.meshgrid(b, a, indexing='ij'); B = rejilla(C + (n*np.cos(bb)[..., None] + (l*np.cos(aa)[..., None] + u*np.sin(aa)[..., None])*np.sin(bb)[..., None])*R*1.05, np.asarray(NA2)*.8, 'Pelo', True, True); caras.append(B); viste(m, B, lambda X, N: u*1.0 + l*s*.55, .017, paso=.0068, az=az, grueso=.62, fuera=C)
        x = np.linspace(-1.08, 1.08, 34); arco = esf(x, -.16 + .62*np.maximum(0, np.cos(x*1.28)), 1.125); caras.append(tubo_liso(arco, HU*(.018 + .036*np.maximum(0, np.cos(x*1.35))), np.asarray(TI2), 'Encia', 10))
        if lloroso: [caras.append(gota_(esf(np.array(a_*s), np.array(b_), 1.13), n, r_*HU)) for a_, b_, r_ in ((1.02, -.34, .068), (1.10, -.66, .046))]
        return
    g = eje_giro(u, math.radians(mira[0])) @ eje_giro(l, -math.radians(mira[1])); N, L, U = g @ n, g @ l, g @ u; caras.extend(globo(C, R, n, l, u, N, L, U, pupila))
    for a, b, r in ((-.24, .27, .105), (.20, -.20, .045)): m.gema(C + (N*math.cos(math.hypot(a, b)) + L*a*s*-1 + U*b)*R*1.048, N, r*R, r*R*.22, V(1, 1, 1), 'Brillo', n=12)
    A = np.linspace(-1.24, 1.24, 41)
    for arr in (True, False):
        borde = ((-.10 + .72*abre)*np.maximum(0, 1 - (A/1.32)**2)**.62 - .03) if arr else (-(.02 + .62*abajo)*np.maximum(0, 1 - (A/1.30)**2)**.60 - .02); w = np.linspace(0, 1, 12)[:, None]; b = borde + (1.38*(1 if arr else -1) - borde)*w; sale = 1.062 + .040*np.minimum(1, w/.10)**.6 - .010*w; P = C + (n*(np.cos(b)*np.cos(A))[..., None] + l2*(np.cos(b)*np.sin(A))[..., None] + u2*np.sin(b)[..., None])*(R*sale)[..., None]
        B = rejilla(P, lambda c, q, i, j: np.where((i < 1)[:, None], np.asarray(TI2), np.asarray(NA2 if arr else CR2)*.74), 'Pelo', True); caras.append(B); f = B.F[np.repeat(np.arange(11), 2*40) >= 2]; viste(m, Bloque(B.V, f, np.zeros((len(f), 3)), 'x'), (lambda X, N_: u2*.8 + nr(X - C)*.25 + l*s*.75) if arr else (lambda X, N_: -u2*.75 + nr(X - C)*.2 + l*s*.8), .0140, 'pelo' if arr else 'crema', .0050, az, .50, fuera=C)
        filo = C + (n*(np.cos(borde)*np.cos(A))[..., None] + l2*(np.cos(borde)*np.sin(A))[..., None] + u2*np.sin(borde)[..., None])*R*1.090; caras.append(tubo_liso(filo, HU*(.0155 if arr else .0095)*(1 - .4*np.abs(A)/1.24), np.asarray(TI2), 'Tinta', 10))          # borde fino y opaco: grueso y brillante parecía maquillaje
        hum = C + (n*(np.cos(borde)*np.cos(A))[..., None] + l2*(np.cos(borde)*np.sin(A))[..., None] + u2*np.sin(borde + (-.055 if arr else .050))[..., None])*R*1.040; caras.append(tubo_liso(hum[6:-6], HU*.0055, mz(EN2, TI2, .55), 'Piel', 7))          # la carnecita húmeda
    ci = esf(np.array(-s*1.16), np.array(-.045), 1.05); m.gema(ci, uni(n - l*s*.6), .040*HU, .022*HU, EN0, 'Encia', n=10)          # el lagrimal
    if lloroso: [caras.append(gota_(esf(np.array(a_), np.array(-(.02 + .62*abajo)*.8), 1.12), n, .055*HU*k)) for a_, k in ((-.5, .9), (.45, 1.2))]
def gota_(c, n, r): a = np.linspace(0, TAU, 21)[:-1]; b = np.linspace(.02, math.pi - .02, 12); S, N = marco(n, Y); bb, aa = np.meshgrid(b, a, indexing='ij'); return rejilla(np.asarray(c) + (S*(np.cos(aa)*np.sin(bb))[..., None] + Y*(np.cos(bb)*(1 + .45*(np.cos(bb) > 0)))[..., None] + n*(np.sin(aa)*np.sin(bb)*.75)[..., None])*r, np.asarray(rgb('#d9f1ff')), 'Ojo', True, True)
def ceja(m, s, alza=0.0, inclina=0.0):
    TC = _tc(); ce = V(s*.47, .43 + alza, .93); r = eje_giro(V(0, 0, 1), math.radians(s*inclina)); f = lambda x, y, z=0: HC + (ce + r @ V(s*x, y, 0) + V(0, 0, z - .30*max(0, x + .02)**1.5 + .02))*HU; X = np.linspace(-.28, .33, 15); yc = np.interp(X, (-.27, -.18, -.05, .10, .21, .32), (-.060, -.040, -.010, .020, .040, .070)); h = np.interp(X, (-.28, -.27, -.18, -.05, .10, .21, .33), (.004, .022, .050, .068, .070, .050, .006))
    B = rejilla([[f(x, y + b*q*.92, .030*(1 - b*b*.8)) for b in np.linspace(-1, 1, 9)] for x, y, q in zip(X, yc, h)], CR2*.86, 'Pelo'); m.piezas[m.act]['caras'].append(B); az = np.random.default_rng(12); c = f(0, 0, -.5); d = r @ V(s*1, .30, -.25)
    viste(m, B, d, lambda P: .034*np.ones(len(P)), 'crema', .0056, az, .66, cols=(CR1*.80, CR0), fuera=c); viste(m, B, r @ V(s*.9, .55, .25), .046, 'crema', .0135, az, .85, cols=(CR1*.86, V(1, 1, 1)), fuera=c)

NARIZ = None; NZC = V(0, -.060, 1.44)
def nariz(m):
    """Cuero húmedo: puente ancho, dos alas, los agujeros en coma y el surco que baja a la boca."""
    global NARIZ; TC = _tc()
    if NARIZ is None:
        q = TC.Bulto(.017); q.huevo((0, -.035, 1.485), (.200, .078, .125)); q.huevo((.150, -.080, 1.470), (.098, .080, .118), par=True); q.huevo((0, -.095, 1.540), (.098, .078, .076)); q.cono((0, -.12, 1.535), .040, (0, -.215, 1.490), .018); q.huevo((.118, -.124, 1.592), (.044, .030, .070), (0, 14, -26), resta=True, par=True); q.huevo((.185, -.108, 1.560), (.058, .0135, .060), (0, 40, 14), resta=True, par=True); q.huevo((0, -.175, 1.600), (.008, .075, .050), resta=True)
        NARIZ = suelda(q.malla(((-.30, -.27, 1.28), (.30, .08, 1.68)), paso=.0095, caras=60000)) + (q,)
    X, F, q = NARIZ; c = X[F].mean(1); n = nr(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])); hoyo = 1.15 - np.abs(q._d(c, q.R[:4], .0085))/.011
    k = np.clip(.52 + .55*n[:, 1] + .16*n[:, 2] + .20*ruido(c, 4.5, 3), 0, 1)[:, None]; co = mz(CU2, CU0, k); co = mz(co, CU3, np.clip(ruido(c, 16, 8) - .55, 0, 1)[:, None]*1.1*np.clip(.6 - n[:, 1], 0, 1)[:, None]); borde = np.clip((1.475 - c[:, 2])/.06, 0, 1)[:, None]; co = mz(co, CU3, borde*.8); co = mz(co, np.asarray(BO1)*.35, np.clip(hoyo*2.2, 0, 1)[:, None]); m.piezas[m.act]['caras'].append(Bloque(HC + (NZC + (X - NZC)*V(1.24, 1.18, 1.10))*HU, F, np.clip(co, 0, 1), 'Cuero', True))          # ancha y pesada, de macho
def boca_linea(m):
    TC = _tc(); caras = m.piezas[m.act]['caras']
    def linea(P, ancho, perfil, k=40):
        Q = np.array(P, float); t = np.linspace(0, 1, len(Q)); x = np.linspace(0, 1, k); Q = np.stack([curva_(t, Q[:, i], x) for i in (0, 1)], 1); L = []
        for a in Q: r = TC.CARA.toca(V(a[0], a[1], 2.4), V(0, 0, -1)); L.append(HC + (r[0] + r[1]*.010)*HU if r else None)
        ok = [i for i, q in enumerate(L) if q is not None]; caras.append(tubo_liso([L[i] for i in ok], [ancho*HU*perfil(x[i]) for i in ok], np.asarray(TI2), 'Encia', 8))
    linea([(0, -.215), (0, -.36), (0, -.475)], .013, lambda u: .8 + .4*u)
    for s in (1, -1): linea([(s*x, y) for x, y in ((.0, -.47), (.10, -.575), (.26, -.615), (.42, -.575), (.55, -.465))], .021, lambda u: 1.15 - .75*u**2)
    az = random.Random(3)
    for s in (1, -1):
        for f, (y, x0, x1, k) in enumerate(((-.290, .17, .43, 5), (-.365, .15, .48, 6), (-.440, .17, .50, 6), (-.512, .23, .47, 4))):
            for i in range(k):
                x = x0 + (x1 - x0)*i/(k - 1) + az.uniform(-.008, .008); r = TC.CARA.toca(V(s*x, y - .05*(x - .3) + az.uniform(-.006, .006), 2.4), V(0, 0, -1))
                if r: m.gema(HC + r[0]*HU + r[1]*.0012, r[1], .0125*HU, .0085*HU, TI2, 'Encia', n=9)
def bigotes(m, s, sube=0.0):
    """Nueve por lado, cada uno desde su poro: gruesos y oscuros al nacer, blancos y finos al final."""
    TC = _tc(); caras = m.piezas[m.act]['caras']; az = random.Random(8 + s)
    for x, y, d, L in ((.43, -.31, (1, .30, .16), .98), (.47, -.365, (1, .16, .08), 1.22), (.38, -.35, (1, .22, .30), .86), (.49, -.42, (1, .03, .02), 1.32), (.40, -.43, (1, .02, .30), .92), (.49, -.475, (1, -.11, -.02), 1.22), (.42, -.505, (1, -.20, .16), .98), (.46, -.525, (1, -.27, .0), .98), (.34, -.515, (1, -.36, .30), .62)):
        r = TC.CARA.toca(V(s*x, y, 2.4), V(0, 0, -1))
        if not r: continue
        d = uni(V(s*d[0], d[1] + sube, d[2])); t = np.linspace(0, 1, 20)[:, None]; P = HC + (r[0] + (d*t + V(0, -.26, -.42)*t*t + V(0, .03, 0)*np.sin(t*5 + az.random()*6)*t)*L)*HU; caras.append(tubo_liso(P, .0025*(1 - t[:, 0])**.8 + .0003, lambda c, n, i, j: mz(CR3*.8, np.asarray(CR0), np.clip(i/4, 0, 1)[:, None]), 'Diente', 6))
def diente(c, r, L, d, g=0, k=20, s=1, raiz=1.0, oro=False, hondo=.05):
    """Un diente: surcos a lo largo, raíz amarilla, punta blanca. En medidas de la cabeza."""
    S, N = marco(d); a = np.linspace(0, TAU, k + 1)[:-1]; t = np.concatenate([[-.16], np.linspace(0, .93, 15), [.975, 1.0]]); f = np.interp(t, (-.16, 0, .25, .55, .80, .93, .975, 1), (.98, 1.04, .98, .76, .42, .175, .085, .004)); su = 1 + hondo*np.cos(a*5)[None]*np.clip(1 - np.abs(t - .3)/.75, 0, 1)[:, None]; e = np.asarray(c, float) + uni(d)*(L*t)[:, None] + V(0, 0, 1)*(g*t*t)[:, None]
    P = HC + (e[:, None] + (S*np.cos(a)[:, None] + N*np.sin(a)[:, None])[None]*(r*f[:, None]*su)[..., None])*HU; am = np.asarray(rgb('#d9b878')); co = lambda c_, n, i, j: mz(mz(np.asarray(am), np.asarray(DI1), np.clip(i/4.5, 0, 1)[:, None]), np.asarray(DI0), np.clip(i/9 - .15, 0, 1)[:, None])*(1 - .05*(np.sin(j*2.1)[:, None] > .5) + .03*ruido(c_, 40, 3)[:, None]); return P, rejilla(P, co, 'Marfil', True, True)
def dientes(m, abajo=False, chicos=False):
    caras = m.piezas[m.act]['caras']
    def pone_(c, r, L, d, g=0, k=14, enc=1.30, negra=False):
        P, B = diente(c, r, L, d, g, k); caras.append(B); S, N = marco(d); a = np.linspace(0, TAU, 21)[:-1]; b = np.linspace(-1.2, 1.5, 7); e0 = np.asarray(c, float); caras.append(rejilla(HC + (e0 + (S*np.cos(a)[:, None] + N*np.sin(a)[:, None])[None]*(r*(1.0 + (enc - 1)*np.cos(np.clip(b, -1.5, 1.5))))[:, None, None] + uni(d)*(r*.55*np.sin(b))[:, None, None])*HU, lambda c_, n, i, j: np.broadcast_to(np.asarray(TI2), n.shape) if negra else mz(EN1, EN0, (i/5)[:, None]), 'Encia', True, True)); return P
    if not abajo:
        for s in (1, -1):
            P = pone_((s*.240, -.58, 1.29), .069, .45, (s*.03, -1, .06), -.06, 30, 1.24)
            if s < 0: grieta(m, P)
            if chicos: [pone_((s*x, -.600, 1.36 - x*.35), .026, .085, (0, -1, .05)) for x in (.032, .090, .150)]; [pone_((s*(.29 + .02*i), -.60, 1.12 - .13*i), .038, .115 - .012*i, (0, -1, 0)) for i in range(4)]
    elif chicos:
        for s in (1, -1): pone_((s*.200, -.72, 1.25), .058, .34, (s*.10, 1, .06), -.03, 24, 1.10, True); [pone_((s*x, -.685, 1.29 - x*.3), .023, .072, (0, 1, .05)) for x in (.028, .082, .135)]; [pone_((s*(.25 + .022*i), -.70, 1.08 - .13*i), .036, .105 - .010*i, (s*.05, 1, 0)) for i in range(4)]
def grieta(m, P):
    """Este colmillo se le quebró en una pelea y Tinta se lo pegó con oro: la rotura se nota y es lo más lindo que tiene."""
    a, b = P.shape[:2]; caras = m.piezas[m.act]['caras']; ce = P.mean(1, keepdims=True); jf = int(np.argmax((P[8] - ce[8])[:, 2]))          # jf: la columna que mira hacia adelante
    def en(i, j): i = np.clip(i, 0, a - 1.001); i0 = i.astype(int); f = (i - i0)[:, None]; j0 = np.floor(j).astype(int); g = (j - j0)[:, None]; q = lambda x, y: P[x, y % b]; p = (q(i0, j0)*(1 - g) + q(i0, j0 + 1)*g)*(1 - f) + (q(i0 + 1, j0)*(1 - g) + q(i0 + 1, j0 + 1)*g)*f; c = ce[i0, 0]*(1 - f) + ce[i0 + 1, 0]*f; return p + nr(p - c)*.0005
    az = np.random.default_rng(2); q = np.linspace(-.46, .50, 15); j = jf + q*b; i = 8.6 + 5.2*q + np.where(np.arange(15) % 2, .62, -.62)*az.uniform(.55, 1.25, 15)          # cruza el frente en diagonal, a los saltos, como se quiebra un diente
    def raya(i, j, r): k = np.linspace(0, len(i) - 1, len(i)*4); caras.append(tubo_liso(en(np.interp(k, np.arange(len(i)), i), np.interp(k, np.arange(len(j)), j)), r*(1 + .35*np.sin(k*2.3)), np.asarray(OR1), 'Oro', 7))
    raya(i, j, .0016)
    for k0, L in ((4, ((-1.3, .5), (-2.0, 1.6), (-3.3, 1.2), (-4.3, 2.4))), (8, ((1.4, -.9), (2.2, -.3), (3.4, -1.3))), (10, ((-1.2, .8), (-2.1, .2), (-3.2, 1.2)))): raya(np.array([i[k0]] + [i[k0] + q[0] for q in L]), np.array([j[k0]] + [j[k0] + q[1] for q in L]), .0011)
    for k0 in (4, 8, 10): p = en(np.array([i[k0]]), np.array([j[k0]]))[0]; caras.append(rejilla(p + np.stack([np.stack([np.cos(t)*np.sin(b_), np.sin(t)*np.sin(b_), np.full_like(t, np.cos(b_))*.35], -1) for b_ in np.linspace(.05, 1.5, 5) for t in [TAU*np.arange(10)/10]])*.0030, np.asarray(OR1), 'Oro', True, True))          # donde se juntan las rajas quedó una gotita
def lengua(m):
    """Áspera de gato: ganchitos que miran hacia la garganta, un surco al medio y mojada."""
    caras = m.piezas[m.act]['caras']; z = np.array([.42, .56, .70, .84, .96, 1.06, 1.14, 1.20, 1.235, 1.250, 1.254]); an = np.interp(z, (.42, .70, .95, 1.12, 1.21, 1.250, 1.254), (.150, .185, .190, .160, .100, .030, .001)); al = np.interp(z, (.42, .6, .8, 1.0, 1.15, 1.25), (-.695, -.640, -.612, -.615, -.622, -.650)); a = np.linspace(0, TAU, 41)[:-1]
    P = np.array([[h__(w*math.cos(t), y + (.045*math.sin(t) if math.sin(t) > 0 else .055*math.sin(t)) - .016*math.exp(-(w*math.cos(t)/.030)**2)*(math.sin(t) > 0), q) for t in a] for q, w, y in zip(z, an, al)]); co = lambda c, n, i, j: mz(mz(np.asarray(NZ2), np.asarray(rgb('#e8807c')), np.clip(.55 + .6*n[:, 1], 0, 1)[:, None]), EN1, np.clip(.5 - i/9, 0, 1)[:, None]*.7)*(1 + .07*ruido(c, 40, 5)[:, None]); B = rejilla(P, co, 'Lengua', True, True); T = B.V.astype(float)[B.F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (n[:, 1]*(T.mean(1)[:, 1] - P[..., 1].mean())).sum() < 0: B.F = B.F[:, ::-1]; n = -n
    caras.append(B); ar = nr(n)[:, 1] > .55; az = np.random.default_rng(7); X, _ = siembra(T[ar], .0044, az); caras.append(mechones(X - V(0, .0008, 0), np.broadcast_to(V(0, .55, -1), X.shape), np.broadcast_to(Y, X.shape), .0040*az.uniform(.7, 1.2, len(X)), .0011, .0014, rgb('#f0a49b'), rgb('#ffd2c8'), g=V(0, .25, 0), U=(0, .5), perfil=(1, .7), mat='Lengua'))
def h__(x, y, z): return HC + V(x, y, z)*HU
def paladar(m):
    """Las costillas del paladar y la encía de arriba: se ven cuando ruge."""
    TC = _tc(); caras = m.piezas[m.act]['caras']
    ys = np.linspace(-.80, -.40, 81)
    for q in np.linspace(.62, 1.24, 8):
        L = []
        for x in np.linspace(-.25, .25, 21):
            P = np.stack([np.full(81, x), ys, np.full(81, q - .10*(x/.25)**2)], 1); d = TC.CARA.f(P); k = np.nonzero(d <= 0)[0]
            if len(k) and k[0] > 0: L.append(HC + (P[k[0]] - V(0, .012, 0))*HU)
        if len(L) > 6: caras.append(tubo_liso(suaviza3(L), .020*HU*np.sin(np.linspace(.25, math.pi - .25, len(L))), mz(EN1, EN0, .35), 'Encia', 9))
def oreja(m, s, corte=False):
    """Copa con grosor: por atrás negra con su mancha blanca, el filo naranjo, por dentro piel rosada y pelos largos y claros. corte: la que le remendó Tinta con hilo de oro."""
    c = h__(s*.70, .86, -.08); d = uni(V(s*.46, 1, -.06)); n = uni(V(s*.36, -.02, 1)); n = uni(n - d*np.dot(n, d)); l = np.cross(d, n); R = .40*HU; pt = lambda x, y, z: c + (l*np.asarray(x)[..., None] + d*np.asarray(y)[..., None] + n*np.asarray(z)[..., None])*R; caras = m.piezas[m.act]['caras']; az = np.random.default_rng(20 + s)
    th = np.linspace(-1.95, 1.95, 61); ro = np.linspace(0, 1, 15); T_, Q = np.meshgrid(th, ro); mella = 1 - (.20*np.exp(-((T_ - .62*s)/.085)**2) if corte else 0); X_ = np.sin(T_)*1.0*Q*mella; Y_ = (np.cos(T_)*1.02 + .02)*Q*mella - .10*(1 - Q); den = pt(X_, Y_, -.30*(1 - Q**2.4) + .015); atr = pt(X_*1.03, Y_*1.03, -.42*(1 - Q**2.2) - .045*(1 - Q**8))
    D = rejilla(den, lambda q, k, i, j: mz(mz(EN0, np.asarray(NZ1), .4), np.asarray(CR3), np.clip(i/13 - .25, 0, 1)[:, None])*(1 + .10*ruido(q, 14, 4)[:, None]), 'Piel', True); A = rejilla(atr, np.asarray(TI1), 'Pelo', True); caras += [D, A]; fi = np.stack([den[-1], atr[-1]*.5 + den[-1]*.5 + (pt(X_[-1]*1.04, Y_[-1]*1.04, 0*X_[-1]) - den[-1])*.6, atr[-1]]); caras.append(rejilla(fi, np.asarray(NA2)*.7, 'Pelo', True))
    T = A.V.astype(float)[A.F]; N = nr(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); N = np.where((N @ n)[:, None] > 0, -N, N); X, i = siembra(T, .0082, az); N = N[i]; y = ((X - c) @ d)/R; x = ((X - c) @ l)/R; bl = ((x/.36)**2 + ((y - .42)/.27)**2 < 1 + .15*ruido(X, 40, 2))[:, None]; rim = (np.hypot(x, y) > .86)[:, None]; c0 = np.where(bl, CR2, np.where(rim, NA3, TI2)); c1 = np.where(bl, CR0, np.where(rim, NA1, TI0)); _mata(caras, X, N, np.broadcast_to(d*.9, X.shape) + l*(x*.6)[:, None], .024 + .012*np.clip(y, 0, 1), False, az, .9, (c0, c1))
    k = 330; t = az.uniform(-1.9, 1.9, k); me = 1 - (.20*np.exp(-((t - .62*s)/.085)**2) if corte else 0); q = az.uniform(.93, 1.02, k); r0 = pt(np.sin(t)*q*me, (np.cos(t)*1.02 + .02)*q*me, az.uniform(-.06, .03, k)); sale = l*np.sin(t)[:, None] + d*np.cos(t)[:, None]; b = mz(np.asarray(NA2), np.asarray(NA0), az.random(k)[:, None]); caras.append(mechones(r0, sale + n*az.uniform(-.1, .55, k)[:, None] + l*az.normal(0, .18, k)[:, None], np.broadcast_to(n, (k, 3)), .030*az.uniform(.7, 1.3, k), .0042, .004, b*.7, b, g=d*.12))
    k = 420; t = az.uniform(-1.9, 1.9, k); q = az.uniform(.66, .95, k); r0 = pt(np.sin(t)*q, (np.cos(t)*1.02 + .02)*q - .10*(1 - q), -.30*(1 - q**2.4) + .03); caras.append(mechones(r0, -(l*np.sin(t)[:, None] + d*np.cos(t)[:, None])*.55 + d*.75 + n*.55 + l*az.normal(0, .15, k)[:, None], np.broadcast_to(n, (k, 3)), .032*az.uniform(.6, 1.4, k), .0032, .003, CR2, CR0, g=d*.2 - n*.15))
    for x, y, L, w in ((-.62, -.10, .74, .10), (-.46, -.20, .95, .13), (-.30, -.24, 1.08, .13), (-.12, -.26, 1.18, .14), (.06, -.26, 1.12, .13), (.24, -.25, 1.10, .13), (.42, -.20, .92, .12), (.60, -.10, .70, .10)): m.mechon(pt(x, y, -.02), d*1 + l*x*.42 + n*.26, L*R*az.uniform(.9, 1.1), w*R, .07*R, CR1, CR0, arriba=n, dobla=n*-.10, quilla=.4, perfil=MECHA)
    if corte:          # el tajo, cosido con hilo de oro
        for i, t in enumerate(np.linspace(.44, .80, 5)): a = pt(np.sin(t*s - .07)*.93, np.cos(t*s - .07)*.95, .035); b = pt(np.sin(t*s + .07)*.90, np.cos(t*s + .07)*.92, .035); x = np.linspace(0, 1, 9)[:, None]; caras.append(tubo_liso(a + (b - a)*x + n*(.012*np.sin(x*math.pi)), .0020, np.asarray(OR1), 'Oro', 7))
def labios(m, boca):
    """El borde negro de abajo y las comisuras: tapa la raíz de los colmillos de abajo y cierra la boca por los lados."""
    TC = _tc(); caras = m.piezas[m.act]['caras']; L = []
    for x in np.linspace(-.285, .285, 27):
        r = TC.QUIJ.toca(V(x, -.752 + .10*(abs(x)/.285)**3, 2.4), V(0, 0, -1))
        if r: L.append(HC + (r[0] + r[1]*.012)*HU)
    if len(L) > 8: caras.append(tubo_liso(suaviza3(L), .0235*HU*(1 - .35*np.abs(np.linspace(-1, 1, len(L)))**3), np.asarray(TI2), 'Encia', 10))
def suaviza3(P):
    P = np.asarray(P, float)
    for _ in range(4): P[1:-1] = P[1:-1]*.5 + (P[:-2] + P[2:])*.25
    return P
