"""Lo que Ocho lleva puesto, visto de cerca: sogas hechas de hilos, seda con pliegues y bordado de oro puntada por puntada, faja tejida, collares con costura y hebilla, flores con pétalos.

Todo sale en Bloques (fino.py): se arma de una vez con numpy y se agrega a la pieza activa."""
from cara_fina import *
def remuestrea(P, ds, cerrada=False):
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(5, int(L[-1]/ds) + 1); s = np.linspace(0, L[-1], n); return np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1), s
def suaviza(P, k=2, cerrada=False):
    """Redondea una línea quebrada sin mover las puntas."""
    P = np.asarray(P, float)
    for _ in range(k):
        Q = P.copy(); Q[1:-1] = P[1:-1]*.5 + (P[:-2] + P[2:])*.25
        if cerrada: Q[0] = Q[-1] = P[0]*.5 + (P[1] + P[-2])*.25
        P = Q
    return P
def marcos(P, arriba=Y):
    """Tangente y dos ejes en cada punto, sin que giren de golpe."""
    T = nr(np.gradient(P, axis=0)); S = np.empty_like(T); a = np.asarray(arriba, float); a = a if abs(a @ T[0]) < .95 else X
    s = uni(np.cross(T[0], a)); 
    for i in range(len(P)): s = s - T[i]*(s @ T[i]); s = s/max(1e-9, np.linalg.norm(s)); S[i] = s
    return T, S, np.cross(S, T)
def tubos(Q, r, C, mat, lados=4, liso=True, puntas=False):
    """Muchos tubos a la vez: Q (h, n, 3) líneas, r radio (h, n) o número, C (h, n, 3) o (h, 3) color. Vértices compartidos."""
    Q = np.asarray(Q, float); h, n = Q.shape[:2]; r = np.broadcast_to(np.asarray(r, float), (h, n)); T = nr(np.gradient(Q, axis=1)); a = np.where(np.abs(T[..., 1:2]) < .9, Y, X); S = nr(np.cross(T, a)); N = np.cross(S, T); th = TAU*np.arange(lados)/lados; V_ = Q[:, :, None] + (S[:, :, None]*np.cos(th)[None, None, :, None] + N[:, :, None]*np.sin(th)[None, None, :, None])*r[..., None, None]
    i, j, k = np.meshgrid(np.arange(h), np.arange(n - 1), np.arange(lados), indexing='ij'); q = lambda a, b, c: (a*n + b)*lados + c % lados; A, B, D, E_ = q(i, j, k), q(i, j, k + 1), q(i, j + 1, k + 1), q(i, j + 1, k); F = np.stack([np.stack([A, D, B], -1), np.stack([A, E_, D], -1)], 3).reshape(-1, 3); C = np.asarray(C, float); C = np.broadcast_to(C[:, None] if C.ndim == 2 else C, (h, n, 3)); co = np.repeat(np.broadcast_to(C[:, :-1, None], (h, n - 1, lados, 3)).reshape(-1, 3), 2, 0); return Bloque(V_, F, np.clip(co, 0, 1), mat, liso)
def cuerda(caras, P, r, cols, mat='Soga', paso=1.6, cabos=3, hilos=5, pelusa=1.0, az=None, ds=.62, suelta=.0, lados=4):
    """Soga de verdad: cabos que giran, cada uno hecho de hilos que giran al revés, y fibras que se escapan."""
    az = az or np.random.default_rng(int(abs(np.sum(P))*997) % 9973); Q, s = remuestrea(P, r*ds); n = len(Q); T, S, N = marcos(Q); h = []; co = []; f0 = az.uniform(0, TAU)
    for j in range(cabos):
        a = f0 + TAU*(j/cabos + s/(r*TAU*paso)); rad = S*np.cos(a)[:, None] + N*np.sin(a)[:, None]; tan = np.cross(T, rad); c = Q + rad*(r*.52); t2 = nr(T + tan*(.52/paso)); e1 = rad; e2 = np.cross(t2, e1); col = np.asarray(cols[j % len(cols)], float)
        for k in range(hilos): b = -TAU*(s/(r*TAU*1.15)) + TAU*k/hilos; o = e1*np.cos(b)[:, None] + e2*np.sin(b)[:, None]; h.append(c + o*(r*.335)); w = (o*rad).sum(1); co.append(np.asarray(col)[None]*(.80 + .22*w)[:, None]*(1 + az.normal(0, .045))*(1 + .05*np.sin(s/(r*3.1) + k))[:, None])
    caras.append(tubos(np.array(h), r*.265, np.array(co), mat, lados))
    m = int(pelusa*s[-1]/r*1.25)
    if m > 3:
        i = az.integers(0, n, m); a = az.uniform(0, TAU, m); o = S[i]*np.cos(a)[:, None] + N[i]*np.sin(a)[:, None]; c = np.asarray(cols[0], float); caras.append(mechones(Q[i] + o*r*.90, o*az.uniform(.25, .9, m)[:, None] + T[i]*az.choice([-1, 1], m)[:, None], o, r*az.uniform(.7, 2.6, m), r*.045, r*.045, c*.92, np.minimum(1, c*1.1), g=az.normal(0, .35, (m, 3)), U=(0, .5), perfil=(1, .8), mat=mat))
def deshilacha(caras, p, d, r, L, cols, mat='Soga', n=34, az=None):
    """La punta suelta de una soga: se abre en hilos."""
    az = az or np.random.default_rng(5); d = uni(d); S, N = marco(d); a = az.uniform(0, TAU, n); q = np.sqrt(az.random(n)); o = S*np.cos(a)[:, None] + N*np.sin(a)[:, None]; c = np.array([cols[i] for i in az.integers(0, len(cols), n)], float); x = np.linspace(0, 1, 7); ab = az.uniform(.25, .75, n)[:, None]; ln = L*az.uniform(.6, 1.1, n); on = az.normal(0, .12, (n, 3)); caras.append(tubos(np.stack([p + o*(q*r*.8)[:, None] + (d*u + o*(ab*u*u*.8) + on*math.sin(u*5)*.35 + V(0, -.12, 0)*u*u)*ln[:, None] for u in x], 1), r*.13*(1 - .5*x), c*az.uniform(.85, 1.1, n)[:, None], mat, 3))

# ------------------------------------------------------------------------------ telas
yn_ = lambda n: n[:, 1:2]
def seda_v(c, n, *_):
    y = yn_(n); return mz(mz(np.asarray(MA3), np.asarray(MA1), np.clip(.60 + .55*y + .12*n[:, 2:3], 0, 1)), np.asarray(MA0), .22*np.clip(1.6*y - .5, 0, 1))
def oro_v(c, n, *_): y = yn_(n); return mz(mz(np.asarray(OR2), np.asarray(OR1), np.clip(.55 + .7*y, 0, 1)), np.asarray(OR0), .5*np.clip(2*y - 1, 0, 1))
class Tela:
    """Una superficie por rejilla que se puede preguntar en cualquier punto: en(j, q) -> punto y normal (j = fila, q = columna, con decimales; la columna da la vuelta)."""
    def __init__(s, G, cierra=True, afuera=None):
        s.G = np.asarray(G, float); s.cierra = cierra; a = np.gradient(s.G, axis=0); g = np.concatenate([s.G[:, -1:], s.G, s.G[:, :1]], 1) if cierra else s.G; b = np.gradient(g, axis=1); b = b[:, 1:-1] if cierra else b; N = nr(np.cross(b, a)); o = s.G - (s.G.mean(1, keepdims=True) if afuera is None else np.asarray(afuera, float)); s.N = np.where((N*o).sum(-1, keepdims=True) < 0, -N, N) if cierra else N
    def en(s, j, q):
        m, n = s.G.shape[:2]; j = np.clip(np.asarray(j, float), 0, m - 1.0001); q = np.asarray(q, float); q = q % n if s.cierra else np.clip(q, 0, n - 1.0001); j0, q0 = j.astype(int), q.astype(int); q0 = np.minimum(q0, n - 1); fj, fq = (j - j0)[..., None], (q - q0)[..., None]; q1 = (q0 + 1) % n if s.cierra else q0 + 1; f = lambda A: (A[j0, q0]*(1 - fq) + A[j0, q1]*fq)*(1 - fj) + (A[j0 + 1, q0]*(1 - fq) + A[j0 + 1, q1]*fq)*fj; return f(s.G), nr(f(s.N))
def puntadas(caras, A, B, N, r=.0011, alto=.0016, cols=(OR1, OR0, OR2), mat='HiloOro', az=None, k=5):
    """Hilos tendidos de A a B, arqueados sobre la tela: el relleno del bordado."""
    az = az or np.random.default_rng(1); x = np.linspace(0, 1, k)[None, :, None]; Q = A[:, None]*(1 - x) + B[:, None]*x + N[:, None]*(alto*np.sin(np.pi*x)**.6 + r*.2); c = np.array([cols[i] for i in az.choice(len(cols), len(A), p=np.array([.62, .22, .16][:len(cols)])/sum([.62, .22, .16][:len(cols)]))], float)*az.uniform(.90, 1.08, len(A))[:, None]; caras.append(tubos(Q, r, c, mat, 3))
def bordado(caras, donde, W, paso=.0021, sesgo=.55, r=.00115, alto=.0022, cols=(OR1, OR0, OR2), cordon=.0018, col_c=OR2, mat='HiloOro', az=None, n=60):
    """Una figura bordada: donde(v en 0..1) -> puntos y normales del eje; W(v): medio ancho. Puntadas sesgadas y un cordón por el borde."""
    v = np.linspace(0, 1, n); P, N = donde(v); T = nr(np.gradient(P, axis=0)); S = nr(np.cross(N, T)); w = np.array([W(x) for x in v]); L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); k = max(6, int(L/paso)); x = np.linspace(.004, .996, k); f = lambda A, x: np.stack([np.interp(x, v, A[:, i]) for i in range(3)], 1); wk = np.interp(x, v, w); d = np.minimum(wk*sesgo/L, .08)
    lado = lambda x, sg: f(P, np.clip(x, 0, 1)) + nr(f(S, np.clip(x, 0, 1)))*(sg*np.interp(np.clip(x, 0, 1), v, w))[:, None]; Nk = nr(f(N, x)); ok = wk > r*.8; puntadas(caras, lado(x - d, 1)[ok], lado(x + d, -1)[ok], Nk[ok], r, alto, cols, mat, az)
    if cordon: I_ = P + S*w[:, None] + N*cordon*.6; D = P - S*w[:, None] + N*cordon*.6; caras.append(tubos(np.concatenate([I_, D[::-1]])[None], cordon, np.asarray(col_c)[None], mat, 6))
def florcita(caras, P, N, T, r, az, cols=(MA0, V(1, .86, .93)), centro=OR1):
    """Flor de cuatro pétalos bordada en la misma seda: el brocado."""
    m = len(P); S = nr(np.cross(N, T)); T = np.cross(S, N)
    for k in range(4):
        a = TAU*k/4 + math.pi/4; d = T*math.cos(a) + S*math.sin(a); l = np.cross(N, d)
        for h in np.linspace(-1, 1, 4): puntadas(caras, P + d*r*.22, P + d*r*(1 - .28*abs(h)) + l*r*.34*h, N, r*.085, r*.10, cols, 'Seda', az, 4)
    a = TAU*np.arange(7)/7; V_ = np.concatenate([(P[:, None] + (T[:, None]*np.cos(a)[None, :, None] + S[:, None]*np.sin(a)[None, :, None])*r*.17 + N[:, None]*.0006), (P + N*r*.16)[:, None]], 1); F = np.array([(i, (i + 1) % 7, 7) for i in range(7)]); caras.append(Bloque(V_, F[None] + (np.arange(m)*8)[:, None, None], np.broadcast_to(np.asarray(centro), (m*7, 3)), 'Oro'))
def flecos(caras, P, d, L, cols, az, r=.0012, mat='HiloOro', cae=.35, cada_=1, nudo_=0.0):
    """Hilos que cuelgan del borde: P nacimiento, d hacia dónde (n, 3)."""
    n = len(P); x = np.linspace(0, 1, 6); ln = L*az.uniform(.86, 1.10, n)[:, None]; dd = nr(d + az.normal(0, .10, (n, 3))); on = az.normal(0, .10, (n, 3)); Q = np.stack([P + (dd*u + V(0, -cae, 0)*u*u + on*math.sin(u*4)*.4)*ln for u in x], 1); c = np.array([cols[i] for i in az.integers(0, len(cols), n)], float)*az.uniform(.85, 1.1, n)[:, None]; caras.append(tubos(Q, r*(1 - .35*x), c, mat, 3))
def cuadros(a, b, paso, c0=CR0, c1=AN1, c2=AN3, hilo=OR1):
    """Paño a cuadros tejido: a y b en unidades de tela; donde se cruzan dos franjas, más oscuro, y un hilo de oro cada tanto."""
    fa, fb = (np.floor(a/paso) % 2 == 0), (np.floor(b/paso) % 2 == 0); c = np.where((fa & fb)[:, None], np.asarray(c2), np.where((fa | fb)[:, None], mz(np.asarray(c1), np.asarray(AN0), .18), np.asarray(c0))); h = (np.abs((a/paso) % 4 - 1.5) < .10) | (np.abs((b/paso) % 4 - 1.5) < .10); return np.where(h[:, None], np.asarray(hilo), c)*(1 + .05*np.sin(a/paso*19)*np.sin(b/paso*19))[:, None]
def cinta(caras, C, la, w, col, mat='Seda', arriba=None, orilla=OR1, flecos_=None, az=None, grosor=.0012, n=None):
    """Cinta de tela por la línea C; la: hacia qué lado es ancha (uno o por punto); w: medio ancho (número o por punto). Con orilla cosida y flecos."""
    az = az or np.random.default_rng(9); C, s = remuestrea(suaviza(C, 1), .006 if n is None else 1.0/n); m = len(C); T = nr(np.gradient(C, axis=0)); la = np.asarray(la, float); la = np.broadcast_to(la, C.shape) if la.ndim == 1 else np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(la)), la[:, i]) for i in range(3)], 1); la = nr(la - T*(la*T).sum(1, keepdims=True)); no = np.cross(T, la); w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(w)), np.atleast_1d(w)); x = np.linspace(-1, 1, 9)
    G = C[:, None] + la[:, None]*(x[None, :, None]*w[:, None, None]) + no[:, None]*((.10*np.sin(x*2.6 + s[:, None]*21)*w[:, None]*np.clip(s[:, None]/.05, 0, 1))[..., None])
    for sg in (1, -1): caras.append(rejilla(G + no[:, None]*sg*grosor*.5, col, mat, True, vuelta=sg < 0))
    for i in (0, -1): caras.append(tubos(G[:, i][None], .0016, np.asarray(orilla)[None], 'HiloOro', 5))
    if flecos_: k = flecos_; q = az.uniform(-1, 1, k); flecos(caras, C[-1] + la[-1]*(q*w[-1])[:, None], np.broadcast_to(T[-1], (k, 3)) + la[-1]*(q*.25)[:, None], .034, (OR1, OR0, OR2), az)
    return G
