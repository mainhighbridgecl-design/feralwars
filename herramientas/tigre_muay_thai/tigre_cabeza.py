"""La cabeza de Ocho. El cráneo, el hocico y la quijada salen de volúmenes fundidos (como el cuerpo) bajados a pocas caras; los colores se cortan sobre las caras con un borde limpio.

La frente va SIN rayas: es la que le falta, y la tapa el cintillo. Una raya de la mejilla izquierda salió chueca: se rió mientras se la pintaban."""
from tigre_carne import *
import fast_simplification as fs
import tigre_pintura as TP
from skimage.measure import marching_cubes
from tigre_huesos import HC, HU          # centro y medida de la cabeza
def h_(x, y, z): return HC + V(x, y, z)*HU

class Bulto:
    """Volumen por huevos y conos en medidas de la cabeza (hu); resta: lo que ahueca."""
    def __init__(s, k=.055): s.k, s.A, s.R = k, [], []
    def huevo(s, c, r, g=(0, 0, 0), resta=False, par=False):
        for sg in ((1, -1) if par else (1,)): (s.R if resta else s.A).append((0, V(sg*c[0], c[1], c[2]), giro(g[0], sg*g[1], sg*g[2]), np.array(r, float), 0, 0))
    def cono(s, a, ra, b, rb, par=False):
        for sg in ((1, -1) if par else (1,)): s.A.append((1, V(sg*a[0], a[1], a[2]), V(sg*b[0], b[1], b[2]), None, ra, rb))
    @staticmethod
    def _d(q, L, k):
        ac = 0
        for t, a, b, r, ra, rb in L:
            if t == 0: x = (q - a) @ b; k0 = np.sqrt(((x/r)**2).sum(1)) + 1e-9; k1 = np.sqrt(((x/(r*r))**2).sum(1)) + 1e-9; d = k0*(k0 - 1)/k1
            else: ba = b - a; h = np.clip(((q - a) @ ba)/(ba @ ba), 0, 1); d = np.sqrt(((q - a - h[:, None]*ba)**2).sum(1)) - (ra + (rb - ra)*h)
            ac = ac + np.exp(np.clip(-d/k, -60, 60))
        return -k*np.log(np.maximum(ac, 1e-26))
    def f(s, P):
        P = np.asarray(P, float); q = P.reshape(-1, 3); d = s._d(q, s.A, s.k)
        if s.R: e = -s._d(q, s.R, s.k*.5); k = s.k*.7; h = np.clip(.5 - .5*(d - e)/k, 0, 1); d = d*(1 - h) + e*h + k*h*(1 - h)
        return d.reshape(P.shape[:-1])
    def malla(s, caja, paso=.032, caras=900, espejo=True):
        """Triángulos (n, 3, 3) en hu. espejo: se baja media cabeza y se refleja, para que la cara quede pareja."""
        (x0, y0, z0), (x1, y1, z1) = caja; x0 = 0.0 if espejo else x0; n = [int(math.ceil((b - a)/paso)) + 1 for a, b in ((x0, x1), (y0, y1), (z0, z1))]; G = np.stack(np.meshgrid(*(a + np.arange(k)*paso for a, k in zip((x0, y0, z0), n)), indexing='ij'), -1); D = s.f(G)
        v, t, _, _ = marching_cubes(D, 0.0, spacing=(paso,)*3); v = v + V(x0, y0, z0); v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), target_count=caras, agg=4) if caras < len(t) else (v, t); T = v[t].astype(float)
        if espejo: b = np.abs(T[..., 0]) < paso*.25; T[..., 0] = np.where(b, 0, T[..., 0]); E_ = T.copy(); E_[..., 0] *= -1; T = np.concatenate([T, E_[:, ::-1]])
        c = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); e = .01; g = np.stack([s.f(c + d*e) - s.f(c - d*e) for d in I3], -1); mal = (N*g).sum(1) < 0; T[mal] = T[mal][:, ::-1]; return T[np.linalg.norm(N, axis=1) > 1e-7]
    def toca(s, o, d, tope=4.0):
        """Rayo desde afuera (hu): punto y normal en la piel, o None."""
        o, d = np.asarray(o, float), uni(d); t = 0.0
        for _ in range(90):
            p = o + d*t; q = float(s.f(p[None])[0])
            if q < .0015: g = np.array([float(s.f((p + e*.012)[None])[0] - s.f((p - e*.012)[None])[0]) for e in I3]); return p, uni(g)
            t += q*.85
            if t > tope: return None
        return None
def corta(T, g):
    """Parte los triángulos por donde g cambia de signo: el borde del color queda limpio. Devuelve (los de g > 0, los de g <= 0)."""
    si, no = [], []; G = g(T.reshape(-1, 3)).reshape(-1, 3)
    for t, v in zip(T, G):
        p = v > 0; n = int(p.sum())
        if n == 3: si.append(t)
        elif n == 0: no.append(t)
        else:
            solo = int(np.argmax(p)) if n == 1 else int(np.argmin(p)); a, b, c = (t[(solo + i) % 3] for i in range(3)); va, vb, vc = (v[(solo + i) % 3] for i in range(3)); ab = a + (b - a)*(va/(va - vb)); ac = a + (c - a)*(va/(va - vc)); x, y = [np.array([a, ab, ac])], [np.array([ab, b, c]), np.array([ab, c, ac])]
            (si if n == 1 else no).extend(x); (no if n == 1 else si).extend(y)
    return np.array(si).reshape(-1, 3, 3), np.array(no).reshape(-1, 3, 3)
def pone(m, T, col, mat='Pelo', az=None, jit=.045):
    """Triángulos en hu -> caras del modelo."""
    az = az or random.Random(4)
    for t in T:
        p = HC + t*HU; n = np.cross(p[1] - p[0], p[2] - p[0]); a = np.linalg.norm(n)
        if a < 1e-10: continue
        n = n/a; m.cara(p, n, np.clip(np.asarray(col(t.mean(0), n) if callable(col) else col)*(1 + az.uniform(-jit, jit)), 0, 1), mat)

CARA = Bulto(.055); q = CARA                                                                  # cráneo y hocico
q.huevo((0, .22, -.06), (.93, .78, .78)); q.huevo((0, .50, .40), (.64, .42, .46)); q.huevo((.45, .44, .72), (.36, .150, .22), (0, 8, 15), par=True); q.huevo((.67, -.02, .50), (.34, .33, .40), par=True); q.huevo((.68, -.42, .14), (.34, .42, .48), par=True)
q.cono((0, .30, .84), .24, (0, -.08, 1.34), .155); q.huevo((0, .06, 1.04), (.25, .20, .42)); q.huevo((.235, -.42, 1.12), (.335, .275, .40), (0, 6, 0), par=True); q.huevo((0, -.34, 1.36), (.20, .19, .17)); q.huevo((0, -.12, 1.42), (.215, .125, .11))
q.huevo((.445, .170, 1.03), (.265, .180, .22), (0, 16, 12), resta=True, par=True); q.huevo((0, -.80, .92), (.30, .17, .52), resta=True)
QUIJ = Bulto(.05); q = QUIJ
q.huevo((0, -.80, .84), (.36, .155, .46)); q.huevo((0, -.83, 1.13), (.255, .165, .20)); q.cono((.56, -.62, .10), .20, (.30, -.80, .82), .13, par=True); q.huevo((0, -.60, .92), (.25, .115, .40), resta=True)
OJO_C, OJO_R = V(.425, .168, .670), .310                                                     # globo del ojo, en hu
def eje_ojo(s): n = uni(V(s*.30, .02, 1)); l = uni(np.cross(Y, n)); return n, l, np.cross(n, l)

def g_crema(p):
    """> 0 donde el pelo es crema: hocico, mejillas de abajo, garganta y la mancha sobre los ojos."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; hoc = 1 - ((x/.60)**2 + ((y + .52)/.36)**2 + (np.maximum(0, .95 - z)/.62)**2); mej = -(y + .30 + .55*np.maximum(0, x - .45) - .10*np.sin(9*x)) - .30*np.maximum(0, .1 - z); ce = 1 - (((x - .50)/.27)**2 + ((y - .47 + .22*(x - .5))/.115)**2); return np.maximum(np.maximum(hoc, mej*2.2), ce)
def g_delineado(p):
    r = None
    for s in (1, -1):
        n, l, u = eje_ojo(s); q_ = p - V(s*.468, .170, .9); x, y = q_ @ l, q_ @ u; v = 1 - ((x/.262)**2 + ((y - .05*s*x)/.170)**2) - 9*np.maximum(0, .35 - p[:, 2]); r = v if r is None else np.maximum(r, v)
    return r
def color_cara(c, n):
    b = pelo(n); lomo = lim(1 - abs(c[0])/.20)*lim((c[2] - .7)/.4); return mz(b, NA0, .55*lomo)
def craneo(m):
    T = CARA.malla(((-1.2, -1.0, -1.25), (1.2, 1.15, 1.70)), paso=.026, caras=5600); az = random.Random(4); N_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); aba = N_[:, 1] < -.30*np.linalg.norm(N_, axis=1); bo, T1 = corta(T[aba], lambda p: 1 - ((p[:, 0]/.44)**2 + ((p[:, 1] + .82)/.30)**2 + ((p[:, 2] - .62)/.84)**2)); T = np.concatenate([T1, T[~aba]]); b2, T = corta(T, lambda p: 1 - ((p[:, 0]/.350)**2 + ((p[:, 1] + .80)/.330)**2 + ((p[:, 2] - .74)/.60)**2)); bo = np.concatenate([bo, b2]); pone(m, bo, lambda c, n: mz(BO1, BO0, lim(.3 + c[2]*.4)), 'Piel', az)
    ne, T = corta(T, g_delineado); pone(m, ne, TI2, 'Piel', az); tr_ = rayas_cara(); T, R = TP.pinta(T, tr_, .05)          # borde de los ojos, como delineado; y las rayas
    for t in R: pone(m, t, lambda c, n: TI2, 'Tinta', az, .02)
    cr, na = corta(T, g_crema); pone(m, cr, lambda c, n: crema(n)*.78, 'Pelo', az); pone(m, na, lambda c, n: color_cara(c, n)*.76, 'Pelo', az); pelo_cara(m, np.concatenate(R + [cr, na]), trazos=[(q, False) for q in tr_]); pelo_cara(m, ne, semilla=8, tinta=True)
def largo_cara(p):
    """Largo del pelo en la cara (hu): cortito en el hocico y el puente, largo en la mejilla y la coronilla."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; L = np.interp(z, (-.6, 0, .5, .85, 1.15, 1.5), (.30, .24, .165, .110, .078, .066)); return L*np.where((y > .55) & (z > .2), .92, 1.0)
def rumbo_cara(p):
    """Hacia dónde corre el pelo: sale de la nariz, sube por la frente, rodea los ojos y se va hacia atrás."""
    d = p - V(0, -.08, 1.72); d[:, 1] -= .35*np.clip(-p[:, 1] - .15, 0, 1)*np.clip(p[:, 2] - .3, 0, 1)
    for s in (1, -1): e = V(s*.47, .17, .92); v = p - e; r = np.linalg.norm(v*V(1, 1.25, .8), axis=1); d += (v*V(1.0, 1.35, .2))*(3.2*np.exp(-(r/.36)**2))[:, None]
    return d
def pelo_cara(m, T, forma=CARA, rumbo=rumbo_cara, largo=largo_cara, paso=.0092, semilla=5, trazos=(), tinta=False, claro=None):
    from tigre_cuerpo import Figura
    if not len(T): return
    az = np.random.default_rng(semilla); c = T.mean(1); r = paso*np.interp(c[:, 2], (-.2, .5, 1.1, 1.5), (1.18, 1.0, .72, .62)); X, i = siembra(T*HU, r, az); p = X/HU; e = .012; N = nr(np.stack([forma.f(p + q*e) - forma.f(p - q*e) for q in I3], -1)); L = largo(p)*HU*(.55 if tinta else 1)
    Figura.mata(None, m.piezas[m.act]['caras'], HC + X, N, rumbo(p), L, (g_crema(p) > 0) if claro is None else claro, az, grueso=.80*(r[i]/paso)**1.25, trazos=trazos, a_hu=lambda q: ((q - HC)/HU, HU), **(dict(cols=(np.broadcast_to(np.asarray(TI2, float), X.shape), mz(np.asarray(TI1, float), np.asarray(TI0, float), az.random(len(X))[:, None])), mat='Tinta') if tinta else {}))
def raya_cara(m, P, ancho, col=TI1, mat='Tinta', desde=None, alto=.018, perfil=PINCEL, pasos=12, puntitos=0, sobre=CARA):
    """Trazo por puntos (x, y) mirando la cara de frente (o de costado si se da 'desde'); todo en hu."""
    Q = np.array(P, float); t = np.linspace(0, 1, len(Q)); x = np.linspace(0, 1, pasos); Q = np.stack([curva_(t, Q[:, i], x) for i in range(Q.shape[1])], 1); L = []
    for q_ in Q:
        o = V(q_[0], q_[1], 2.2) if desde is None else np.asarray(desde(q_)[0], float); d = V(0, 0, -1) if desde is None else desde(q_)[1]; r = sobre.toca(o, d)
        if r is not None: L.append((HC + (r[0] + r[1]*.006)*HU, r[1]))
    m.trazo(L, ancho*HU, alto*HU, col, mat, perfil)
    if puntitos and len(L) > 3:
        d = uni(L[-1][0] - L[-3][0])
        for i in range(puntitos): m.gema(L[-1][0] + d*ancho*HU*(1.6 + 1.7*i), L[-1][1], ancho*HU*(.60 - .12*i), alto*HU, col, mat, n=6)
def lado_(s): return lambda q_: (V(s*2.4, q_[1], q_[0]), V(-s, 0, 0))                         # para rayas vistas de costado: (z, y)
def ANCHA(u): return float(np.interp(u, (0, .05, .20, .48, .80, 1), (.05, .55, 1.0, .88, .40, .03)))          # raya gorda de tigre: panza cerca del nacimiento y cola larga
def CUNA(u): return float(np.interp(u, (0, .12, .5, .88, 1), (.05, .70, 1.0, .70, .05)))
def trazo_cara(P, w, perfil=ANCHA, desde=None, pasos=16, nombre=''):
    """Puntos (x, y) de frente, o (z, y) de costado con desde=lado_(s) -> Trazo en hu."""
    Q = np.array(P, float); t = np.linspace(0, 1, len(Q)); x = np.linspace(0, 1, pasos); Q = np.stack([curva_(t, Q[:, i], x) for i in range(Q.shape[1])], 1); L, W_ = [], []
    for u, q_ in zip(x, Q):
        o, d = (V(q_[0], q_[1], 2.4), V(0, 0, -1)) if desde is None else desde(q_); r = CARA.toca(o, d)
        if r is not None: L.append(r[0]); W_.append(w*perfil(u))
    return Trazo_(L, W_, nombre)
Trazo_ = lambda L, W_, n='': TP.Trazo(L, W_, n)
def rayas_cara():
    R = []
    for s in (1, -1):
        D = lambda P, w, p=ANCHA, **k: R.append(trazo_cara([(s*x, y) for x, y in P], w, p, **k)); L = lambda P, w, p=ANCHA, **k: R.append(trazo_cara(P, w, p, desde=lado_(s), **k))
        D([(.86, .40), (.80, .62), (.62, .78), (.40, .80)], .072); D([(.93, .16), (.95, .34), (.90, .50)], .050, CUNA)                                       # sobre la ceja: la frente queda libre
        L([(.80, .10), (.58, .02), (.28, .06), (-.10, .22)], .082)
        if s > 0: L([(.92, -.12), (.66, -.25), (.32, -.22), (-.08, -.06)], .088)
        else: L([(.94, -.10), (.80, -.27), (.68, -.08), (.54, -.32), (.40, -.10), (.26, -.31), (.10, -.10), (-.10, -.14)], .066, lambda u: ANCHA(u)*.6 + .42, pasos=34)          # la chueca: se rió
        L([(.78, -.40), (.52, -.52), (.22, -.50), (-.06, -.36)], .076); L([(.16, .58), (-.10, .72), (-.40, .68), (-.62, .52)], .086); L([(-.16, .36), (-.42, .42), (-.68, .30)], .080)
    return R
def nariz(m):
    z = 1.56; P = [(0, .050), (.135, .056), (.240, .012), (.250, -.055), (.172, -.112), (.066, -.160), (0, -.196)]; F = P + [(-x, y) for x, y in P[-2:0:-1]]; cc = lambda u, k, c, n: mz(NZ2, NZ0, lim(.45 + .75*float(n[1]) + .15*float(n[2])))
    m.loft([np.array([h_(x*f, -.055 + (y + .06)*f, zz + (.05*(1 - abs(x)/.21) if i else 0)) for x, y in F]) for i, (f, zz) in enumerate(((.92, z - .16), (1.06, z - .05), (1.0, z + .005), (.62, z + .045)))], cc, 'Piel', jit=.03)
    for s in (1, -1): m.loft([np.array([h_(s*(.130 + .056*math.cos(a)*f), -.100 + (.026*math.sin(a) - .010*math.cos(a))*f, z + .020 + dz) for a in (TAU*k/8 for k in range(8))]) for f, dz in ((1.0, -.02), (.95, .024), (.5, .026))], BO1, 'Piel', jit=0)
def boca_linea(m):
    raya_cara(m, [(0, -.235), (0, -.36), (0, -.47)], .020, TI2, 'Piel', alto=.010, perfil=lambda u: 1, pasos=6)
    for s in (1, -1):
        raya_cara(m, [(s*x, y) for x, y in ((.0, -.47), (.10, -.575), (.26, -.615), (.42, -.575), (.54, -.47))], .024, TI2, 'Piel', alto=.012, perfil=lambda u: 1 - .4*u, pasos=12)
        for x, y in ((.20, -.36), (.30, -.40), (.40, -.38), (.24, -.47), (.35, -.49), (.46, -.45)):
            r = CARA.toca(V(s*x, y, 2.4), V(0, 0, -1))
            if r: m.gema(HC + r[0]*HU, r[1], .016*HU, .012*HU, TI2, 'Piel', n=5)
def dientes(m, abajo=False, chicos=False):
    def col(c, r, L, d, g=0): S, N = marco(d); m.loft([np.array([HC + (V(*c) + uni(d)*L*t + V(0, 0, g*t*t) + (S*math.cos(a) + N*math.sin(a))*r*f)*HU for a in (TAU*(k + .5)/6 for k in range(6))]) for t, f in ((-.15, 1), (.25, .95), (.65, .60), (1, .05))], [DI1, DI0, DI0], 'Diente', jit=.02)
    if not abajo:
        for s in (1, -1): col((s*.240, -.58, 1.29), .066, .44, (s*.03, -1, .06), -.06); [col((s*x, -.60, 1.36 - x*.35), .026, .085, (0, -1, 0)) for x in (.035, .095, .155) if chicos]; [col((s*(.29 + .02*i), -.60, 1.12 - .13*i), .036, .11 - .012*i, (0, -1, 0)) for i in range(3) if chicos]
    else:
        for s in (1, -1): (col((s*.200, -.72, 1.25), .056, .34, (s*.10, 1, .06), -.03), [col((s*x, -.68, 1.29 - x*.3), .022, .07, (0, 1, 0)) for x in (.03, .085)]) if chicos else None
def quijada(m, chicos=False):
    T = QUIJ.malla(((-1.0, -1.15, -.25), (1.0, -.45, 1.45)), paso=.024, caras=2200); N_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); arr = N_[:, 1] > .20*np.linalg.norm(N_, axis=1); bo, T1 = corta(T[arr], lambda p: 1 - ((p[:, 0]/.335)**2 + ((p[:, 1] + .62)/.150)**2 + ((p[:, 2] - .84)/.50)**2)); T = np.concatenate([T1, T[~arr]]); pone(m, bo, lambda c, n: mz(BO1, BO0, lim(.2 + c[2]*.6)), 'Piel'); pone(m, T, lambda c, n: crema(n)*.78); pelo_cara(m, T, QUIJ, lambda p: p*V(.8, .3, .2) + V(0, -.55, -.75), lambda p: np.interp(p[:, 2], (.2, .9, 1.3), (.20, .13, .080)), semilla=9, claro=True); dientes(m, True, chicos)
    lengua(m); labios(m, chicos)
    az = random.Random(9)
    for i, (x, z, L) in enumerate(((0, 1.16, .26), (.13, 1.10, .24), (-.13, 1.10, .24), (.06, 1.00, .30), (-.08, .98, .30), (.22, .92, .26), (-.22, .92, .26), (0, .80, .30))): m.mechon(h_(x, -.90, z), (x*.7, -1, -.25), L*HU, .125*HU, .06*HU, CR1, CR0, arriba=(x, .2, 1), dobla=(0, 0, -.45), quilla=.45, perfil=MECHA)
def fondo_boca(m, boca):
    """La bolsa oscura entre las dos quijadas: sin esto, al abrir la boca se ve el pelo claro de la garganta."""
    pm, Rb = K['Mandibula'], giro(x=boca); A = np.radians(np.linspace(-104, 104, 49)); caras = m.piezas[m.act]['caras']; ar = np.array([h_(.40*math.sin(a), -.565 + .24*max(0, math.cos(a)), .94 - .47*math.cos(a)) for a in A]); ab = np.array([pm + Rb @ (h_(.330*math.sin(a), -.600, .92 - .42*math.cos(a)) - pm) for a in A]); f = np.linspace(0, 1, 26)[:, None, None]
    G = ar[None]*(1 - f) + ab[None]*f - V(0, 0, 1)*(.03*HU*np.sin(f*math.pi)*np.cos(A)[None, :, None]) + V(1, 0, 0)*(np.sin(A)[None, :, None]*HU*(.012*np.sin(f*22 + np.abs(A)[None, :, None]*3) + .050*np.sin(f*math.pi)))          # los cachetes por dentro: con pliegues y un poco hacia afuera
    from cara_fina import rejilla, tubo_liso, EN2
    caras.append(rejilla(G, lambda c, n, i, j: mz(BO1*.50, np.asarray(EN2), np.clip(np.abs(np.sin(A[j]))**3*.95, 0, 1)[:, None])*(1 + .10*np.sin(i*2.2))[:, None], 'Encia', True))
    if boca > 7:
        for q in (0, -1): caras.append(tubo_liso(G[:, q] + V(0, 0, .010*HU), HU*(.014 + .020*np.sin(np.linspace(0, math.pi, 26))**.5), np.asarray(TI2), 'Encia', 10))
def oreja(m, s):
    """Redonda, negra por atrás con una mancha blanca: parece un ojo que mira hacia atrás."""
    c = h_(s*.70, .86, -.08); d = uni(V(s*.46, 1, -.06)); n = uni(V(s*.36, -.02, 1)); n = uni(n - d*np.dot(n, d)); l = np.cross(d, n); R = .40*HU; F = [(-.95, -.35), (-1.02, .10), (-.86, .56), (-.48, .90), (0, 1.02), (.48, .90), (.86, .56), (1.02, .10), (.95, -.35)]
    pt = lambda x, y, z: c + (l*x + d*y + n*z)*R
    for i in range(len(F) - 1):
        (x0, y0), (x1, y1) = F[i], F[i + 1]; b0, b1 = pt(x0, y0, 0), pt(x1, y1, 0); at = pt(0, .12, -.42); a0, a1 = pt(x0*.80, y0*.80, .045), pt(x1*.80, y1*.80, .045); f0, f1 = pt(x0*.44, y0*.46 + .02, -.20), pt(x1*.44, y1*.46 + .02, -.20)
        for tri, co in (([b1, b0, at], TI0 if 1 else 0), ([b0, b1, a1], NA2), ([b0, a1, a0], NA1), ([a0, a1, f1], CR2), ([a0, f1, f0], CR3), ([f0, f1, pt(0, -.1, -.24)], NZ1)):
            p = np.array(tri); q_ = np.cross(p[1] - p[0], p[2] - p[0]); fr = co is not TI0
            if (np.dot(q_, n) > 0) != fr: p = p[::-1]; q_ = -q_
            if np.linalg.norm(q_) > 1e-10: m.cara(p, uni(q_), co, 'Pelo')
    m.gema(pt(0, .40, -.235), uni(-n + d*.42), .30*R, .05*R, CR0, 'Pelo', n=9)
    az = random.Random(12)
    for x, y, L in ((-.35, -.2, .70), (-.12, -.24, .92), (.12, -.24, .88), (.35, -.2, .66)): m.mechon(pt(x, y, .02), d*1 + l*x*.35 + n*.22, L*R, .16*R, .07*R, CR1, CR0, arriba=n, quilla=.4, perfil=MECHA)
def ojo(m, s, abre=1.0, abajo=.62, inclina=14, mira=(0, 0), pupila=1.0, lloroso=False, feliz=False):
    """abre: cuánto sube el párpado de arriba (0 cerrado, 1 bien abierto); abajo: cuánto baja el de abajo; inclina: + enojado, - triste."""
    n, l, u = eje_ojo(s); C = V(s*OJO_C[0], OJO_C[1], OJO_C[2]); R = OJO_R; rr = eje_giro(n, math.radians(s*inclina)); l2, u2 = rr @ l, rr @ u
    esf = lambda a, b, r=1.0, L=l, U=u, N=n: C + (N*math.cos(b)*math.cos(a) + L*math.cos(b)*math.sin(a) + U*math.sin(b))*R*r
    if feliz:          # cerrados de risa: el párpado entero y un arco hacia arriba
        m.loft([np.array([C + (n*math.cos(b) + (l*math.cos(a) + u*math.sin(a))*math.sin(b))*R*1.05 for a in (TAU*k/18 for k in range(18))])*HU + HC for b in np.linspace(.02, 1.42, 7)], lambda uu, k, c, nn: pelo(nn), 'Pelo', (False, False), .03); arco = [HC + esf(a, -.16 + .62*max(0, math.cos(a*1.28)), 1.13, l2, u2)*HU for a in np.linspace(-1.05, 1.05, 15)]; m.tubo(arco, [HU*(.022 + .036*max(0, math.cos(a*1.35))) for a in np.linspace(-1.05, 1.05, 15)], TI2, 'Piel', n=7, jit=0)
        for k in (.86, 1.02): m.mechon(HC + esf(s*k, -.10 + .25*(k < 1), 1.12, l2, u2)*HU, l2*s + u2*(.55 if k < 1 else .05), .085*HU, .022*HU, .012*HU, TI2, TI2, arriba=n, mat='Piel')
        if lloroso: [m.gema(HC + (esf(a*s, b, 1.13))*HU, uni(n - Y*.5), .060*HU*q, .045*HU*q, rgb('#bfe6ff'), 'Ojo', n=8, aplana=1.3) for a, b, q in ((1.02, -.34, 1.15), (1.10, -.62, .8))]
        return
    m.loft([np.array([C + (n*math.cos(b) + (l*math.cos(a) + u*math.sin(a))*math.sin(b))*R for a in (TAU*k/20 for k in range(20))])*HU + HC for b in np.linspace(.02, 1.45, 8)], lambda *_: CR0, 'Ojo', (False, False), 0, 0)
    g = eje_giro(u, math.radians(mira[0])) @ eje_giro(l, -math.radians(mira[1])); N, L, U = g @ n, g @ l, g @ u; casq = lambda b0, b1, r, col, mat, k=20, nn=3: m.loft([np.array([C + (N*math.cos(b) + (L*math.cos(a) + U*math.sin(a))*math.sin(b))*R*r for a in (TAU*q_/k for q_ in range(k))])*HU + HC for b in np.linspace(max(.012, b0), b1, nn)], col, mat, (False, False), 0, 0)
    ri, rp = .66, .27*pupila
    casq(ri*.94, ri*1.06, 1.018, NEG, 'Ojo'); casq(rp*.9, ri*.96, 1.022, lambda uu, k, c, nn: mz(mz(IR2, IR1, lim(uu*1.8)), mz(IR1, IR0, .5 + .5*math.sin(k*2.4)), .30 + .35*lim((c - HC)[1]/HU - .16 < 0)), 'Iris', nn=5); casq(0, rp, 1.030, NEG, 'Ojo')
    for a, b, r in ((-.24, .27, .105), (.20, -.20, .050)): q_ = C + (N*math.cos(math.hypot(a, b)) + L*a*s*-1 + U*b)*R*1.045; m.gema(HC + q_*HU, N, r*R*HU, r*R*.25*HU, V(1, 1, 1), 'Brillo', n=8)
    # párpados: cáscaras que siguen el globo; el borde es una curva de almendra
    A = np.linspace(-1.22, 1.22, 15)
    for arr in (True, False):
        borde = (lambda a: (-.10 + .72*abre)*max(0, 1 - (a/1.32)**2)**.62 - .03) if arr else (lambda a: -(.02 + .62*abajo)*max(0, 1 - (a/1.30)**2)**.60 - .02)
        S = []
        for j, w in enumerate(np.linspace(0, 1, 5)): S.append([HC + esf(a, borde(a) + (1.35*(1 if arr else -1) - borde(a))*w, 1.075 - .02*(j == 0), l2, u2)*HU for a in A])
        for j in range(4):
            for i in range(14):
                p = np.array([S[j][i], S[j][i + 1], S[j + 1][i + 1], S[j + 1][i]]); q_ = m._normal(p)
                if np.dot(q_, n) < 0: p = p[::-1]; q_ = -q_
                if np.linalg.norm(q_) > 1e-10: m.cara(p, uni(q_), (TI2 if j == 0 else (NA2 if arr else CR1)), 'Piel' if j == 0 else 'Pelo')
        ng = lambda a, k=1.0: HC + esf(a, borde(a), 1.10*k, l2, u2)*HU
        m.tubo([ng(a) for a in A], [HU*(.030 if arr else .017)*(1 - .55*abs(a)/1.22) for a in A], TI2, 'Piel', n=6, jit=0)
    if lloroso: [m.gema(HC + (esf(a, -(.02 + .62*abajo)*.8, 1.12))*HU, uni(n - Y*.6), .055*HU*k, .04*HU*k, rgb('#bfe6ff'), 'Ojo', n=8) for a, k in ((-.5, .9), (.45, 1.2))]
def ceja(m, s, alza=0.0, inclina=0.0):
    """La mancha clara sobre el ojo y su trazo: es lo que más actúa."""
    n, l, u = eje_ojo(s); ce = V(s*.47, .43 + alza, .93); r = eje_giro(V(0, 0, 1), math.radians(s*inclina)); f = lambda x, y, z=0: HC + (ce + r @ V(s*x, y, 0) + V(0, 0, z - .30*max(0, x + .02)**1.5 + .02))*HU
    m.loft([np.array([f(x, yc + b*h, .035*(1 - b*b*.6)) for b in (-1, -.4, .4, 1)] + [f(x, yc, -.10)]) for x, yc, h in ((-.27, -.060, .022), (-.18, -.040, .050), (-.05, -.010, .068), (.10, .020, .070), (.21, .040, .050), (.32, .070, .014))], lambda uu, k, c, nn: mz(CR0, CR1, .3), 'Pelo', jit=.03)
def bigotes(m, s, sube=0.0):
    for i, (x, y, z, d, L) in enumerate(((.40, -.36, 1.27, (1, .16, .10), 1.12), (.45, -.41, 1.22, (1, .02, .02), 1.24), (.46, -.47, 1.18, (1, -.12, -.02), 1.15), (.42, -.53, 1.18, (1, -.28, .02), .94))): d = uni(V(s*d[0], d[1] + sube, d[2])); P = [h_(s*x, y, z) + (d*t + V(0, -.16*t*t, -.30*t*t))*L*HU for t in (0, .3, .65, 1)]; m.tubo(P, [.0030, .0026, .0018, .0006], CR0, 'Diente', n=4, jit=0)
def melena(m):
    """Las patillas: cuatro vueltas de mechones que enmarcan la cara y corren hacia atrás; atrás la nuca, que baja hasta el cuello."""
    az = random.Random(21); PF = ((0, .62), (.24, 1.0), (.58, .78), (1, 0))
    for s in (1, -1):
        for r0, L0, w0, nn, a0, a1, zc, at, col in ((.90, .84, .25, 9, 48, -66, -.44, .90, ((NA3, NA1), (TI1, TI0), (NA2, NA0))), (.90, .98, .25, 10, 54, -74, -.24, .56, ((TI1, TI0), (NA2, NA0), (NA3, NA1))), (.90, .90, .23, 10, 48, -80, -.02, .30, ((NA2, NA0), (NA2, NA0), (TI1, TI0))), (.88, .64, .19, 10, 26, -86, .20, .12, ((CR1, CR0), (NA1, CR1), (CR2, CR0)))):
            for i in range(nn):
                f = i/(nn - 1); a = math.radians(a0 + (a1 - a0)*f) + az.uniform(-.04, .04); o = V(s*math.cos(a), math.sin(a), 0); r = CARA.toca(V(s*math.cos(a)*2.4, -.05 + math.sin(a)*2.2, zc), -o); p = r[0] if r else V(s*math.cos(a)*r0, -.05 + math.sin(a)*r0*.8, zc)
                L = L0*(.60 + .52*math.sin(math.pi*min(1, .20 + f*.80)))*az.uniform(.88, 1.14); d = uni(o + V(0, -.30 - .34*f, -at)); c0, c1 = col[(i + (s > 0)) % len(col)]; m.mechon(HC + (p - o*.10)*HU, d, L*HU, w0*HU, .095*HU, c0, c1, arriba=uni(o*.75 + V(0, .15, .75)), dobla=(-o[0]*.10, -.24, -.08), quilla=.45, perfil=PF)
    for fila, (y, z, L, n_, ab) in enumerate(((.84, -.42, .46, 5, .62), (.58, -.66, .52, 6, .74), (.28, -.78, .58, 6, .80), (-.04, -.76, .62, 6, .80), (-.34, -.62, .60, 5, .72))):
        for i in range(n_):
            x = ab*(2*(i + .5*(fila % 2)*.6)/(n_ - 1) - 1) if n_ > 1 else 0; x = max(-ab, min(ab, x)); c0, c1 = ((NA3, NA1), (NA2, NA0), (TI1, TI0))[(i + fila*2) % 3] if abs(x) < .5 else ((NA3, NA1), (NA2, NA0))[i % 2]
            m.mechon(h_(x, y, z*(1 - .30*(x/ab)**2) + .08), (x*.75, -.75, -.62), L*HU*az.uniform(.9, 1.1), .20*HU, .085*HU, c0, c1, arriba=(x*.6, .5, -1), dobla=(0, -.35, .16), quilla=.45, perfil=PF)
    for x, y, z, d, L, w in ((0, 1.00, .12, (0, .62, .85), .34, .13), (.15, .98, .06, (.40, .75, .6), .30, .12), (-.15, .98, .06, (-.5, .75, .5), .35, .12), (.06, 1.02, -.14, (.1, 1, -.1), .36, .14), (-.10, 1.00, -.16, (-.2, 1, -.2), .34, .14), (.10, .96, -.36, (.2, .9, -.8), .38, .15), (-.12, .96, -.36, (-.2, .9, -.8), .38, .15)): m.mechon(h_(x, y - .08, z), d, L*HU, w*HU, .06*HU, NA3, NA1, arriba=(0, .4, 1), dobla=(0, -.3, -.2), quilla=.45, perfil=MECHA)

from cara_fina import labios, ojo, ceja, nariz, boca_linea, bigotes, dientes, lengua, paladar, oreja          # de cerca: cada pieza con su versión fina
def cabeza(m, gesto=None):
    """Arma la cabeza entera en reposo: piezas Cabeza y Mandibula."""
    g = dict(abre=.62, abajo=.42, inclina=15, mira=(0, 0), pupila=1.0, alza=0.0, ceno=15, sube=0.0, lloroso=False, feliz=False, boca=0.0); g.update(gesto or {})
    m.pieza('Cabeza_', K['Cabeza']); craneo(m); fondo_boca(m, g['boca']); nariz(m); boca_linea(m); dientes(m, chicos=g['boca'] > 7); [paladar(m)] if g['boca'] > 7 else None
    for s in (1, -1): oreja(m, s, s > 0); ojo(m, s, g['abre'] if not isinstance(g['abre'], tuple) else g['abre'][0 if s > 0 else 1], g['abajo'], g['inclina'], g['mira'], g['pupila'], g['lloroso'], g['feliz']); ceja(m, s, g['alza'] if not isinstance(g['alza'], tuple) else g['alza'][0 if s > 0 else 1], g['ceno']); bigotes(m, s, g['sube'])
    melena(m); m.pieza('Mandibula_', K['Mandibula']); quijada(m, g['boca'] > 7)
    cada(m.piezas['Mandibula_']['caras'], lambda q: q + V(0, .080*HU, 0))          # cerrada, el labio de arriba tapa los dientes chicos y deja ver los colmillos
