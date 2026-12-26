"""Las mismas formas de Ocho con pocas caras, para el juego: cambia los ladrillos (rejilla, tubos, mechones, cuerda...) por versiones gruesas y arma al tigre en reposo, separado por huesos.

El dibujo (colores, rayas, bordado) sale del mismo código que el póster: acá solo se decide cuántas caras gasta cada cosa."""
import os
os.environ.setdefault('MOTOR', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fino, tigre_formas, tigre_huesos, tigre_carne, tigre_cabeza, tigre_cuerpo, cara_fina, ropa_fina, patas_finas, pantalon_fino, adornos_finos
import tigre_pintura as TP
from tigre_cuerpo import *
from adornos_finos import *
from tigre_huesos import _hueso
MODS = [fino, tigre_formas, tigre_huesos, tigre_carne, tigre_cabeza, tigre_cuerpo, cara_fina, ropa_fina, patas_finas, pantalon_fino, adornos_finos]
FINA = dict(rejilla=cara_fina.rejilla, siembra=fino.siembra, malla=tigre_cabeza.Bulto.malla)
PR, KS, GR, TAG = [.052], [2.16], [1.0], [None]          # lado de una cara (bloques), cuánto más ralo va el pelo, y a qué cadena de huesos va lo que se dibuja ahora
def pon(**k):
    for n, f in k.items(): [setattr(q, n, f) for q in MODS if hasattr(q, n)]
def _b(V_, F, C, mat): B = Bloque(V_, F, np.clip(C, 0, 1), mat); B.tag = TAG[0]; return B
NADA = lambda: _b(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3)), 'Pelo')
def doble(B): return _b(B.V, np.concatenate([B.F, B.F[:, ::-1]]), np.concatenate([B.C, B.C]), B.mat)
def rejilla(P, col, mat, liso=True, cierra=False, vuelta=False, polo=False, paso=None):
    if mat == 'Vidrio' or (vuelta and not cierra): return NADA()
    P = np.asarray(P, float); a, b = P.shape[:2]; pr = paso or PR[0]; t0 = TAG[0]
    if mat == 'Tejido' and (a, b) == (60, 34): t0 = ULT[0] = ('Faja', P.mean(1))
    if mat == 'Tela' and (a, b) == (12, 288):          # la cinturilla: elástico fruncido, con sus canales
        k = 44; q = np.round(np.arange(k)*b/k).astype(int); G = P[[0, 2, 9, 11]][:, q].copy(); ce = P.mean(1)[[0, 2, 9, 11]]; ab = np.where(np.arange(k) % 2, .965, 1.02)[None, :, None]; G[1:3] = ce[1:3, None] + (G[1:3] - ce[1:3, None])*ab[:]; C_ = np.where((np.arange(k) % 2)[None, :, None] > 0, np.asarray(CR2)*.60, np.asarray(CR0)*.98)*np.ones((4, 1, 1)); return _arma(G, C_.reshape(-1, 3), mat, True, False)
    la = float(np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).mean()); X = np.concatenate([P, P[:, :1]], 1) if cierra else P; an = np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1); lb = float(an.max()); punta = an[0] < .25*lb and an[-1] < .25*lb
    na = int(np.clip(round(la/pr), (2 if la < .07 else 3) if punta else 1, a - 1)); nb = int(np.clip(round(lb/pr), (4 if lb < .10 else 5 if lb < .20 else 6) if cierra else 1, b if cierra else b - 1)); ia = np.unique(np.round(np.linspace(0, a - 1, na + 1)).astype(int)); ib = np.unique(np.round(np.linspace(0, b, nb + 1)[:-1] if cierra else np.linspace(0, b - 1, nb + 1)).astype(int))
    if callable(col) or np.ndim(col) > 1:
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b if cierra else b - 1), indexing='ij'); f = FINA['rejilla'](P, col, mat, True, cierra, vuelta, False); ii, jj = np.repeat(i.ravel(), 2), np.repeat(j.ravel(), 2); ci = np.clip(np.searchsorted(ia, ii, 'right') - 1, 0, len(ia) - 2); cj = np.clip(np.searchsorted(ib, jj, 'right') - 1, 0, len(ib) - (1 if cierra else 2)); k = ci*len(ib) + cj; s = np.zeros((len(ia)*len(ib), 3)); w = np.zeros(len(s)); np.add.at(s, k, f.C); np.add.at(w, k, 1); C = s/np.maximum(1, w)[:, None]
        if mat == 'Tejido': m0 = {}; [m0.setdefault(int(q), []).append(r) for r, q in enumerate(k)]; C = np.array([f.C[m0[q][len(m0[q])//2]] if q in m0 else C[q] for q in range(len(C))])
    else: C = np.broadcast_to(np.asarray(col, float), (len(ia)*len(ib), 3))
    v0, TAG[0] = TAG[0], t0
    try: return _arma(P[ia][:, ib], C, mat, cierra, vuelta)
    finally: TAG[0] = v0
def _arma(Q, C, mat, cierra, vuelta):
    m, n = Q.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(n if cierra else n - 1), indexing='ij'); q = lambda x, y: (x*n + y % n).ravel(); A, B_, D, E_ = q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j); F = np.concatenate([np.stack([A, B_, D], -1), np.stack([A, D, E_], -1)]); c = np.concatenate([C[(i*n + j).ravel()]]*2); X = Q.reshape(-1, 3); T = X[F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(nn, axis=1) > 1e-10; F, c, nn, T = F[ok], c[ok], nn[ok], T[ok]
    if cierra:
        ce = Q.mean(1); fila = np.concatenate([i.ravel()]*2)[ok]; eje = (ce[fila] + ce[fila + 1])/2; s = float((nn*(T.mean(1) - eje)).sum())
        if (s < 0) != vuelta: F = F[:, ::-1]
        return _b(X, F, c, mat)
    return doble(_b(X, F, c, mat))
def tubos(Q, r, C, mat, lados=4, liso=True, puntas=False):
    Q = np.asarray(Q, float); h, n = Q.shape[:2]; r = np.broadcast_to(np.asarray(r, float), (h, n)); C = np.asarray(C, float); C = np.broadcast_to(C[:, None] if C.ndim == 2 else C, (h, n, 3)); rm = float(r.max())
    if not O_min[0] and (rm < .00235 and h < 24) or (rm < .0016 and mat in ('Tela', 'Seda') and h > 24): return NADA()
    if h >= 24: k = np.linspace(0, h - 1, max(6, h//9)).round().astype(int); Q, r, C = Q[k], r[k]*(2.9 if rm < .004 else 1.9), C[k]; h = len(Q); m = 2 if len(k) > 40 else 3; lados = 3
    else: L = float(np.linalg.norm(np.diff(Q, axis=1), axis=2).sum(1).mean()); m = int(np.clip(round(L/max(.034, rm*4)), 2, n - 1)) + 1; lados = 3 if rm < .006 else 4
    i = np.unique(np.linspace(0, n - 1, m).round().astype(int)); Q, r, C = Q[:, i], r[:, i], C[:, i]; n = len(i); T = nr(np.gradient(Q, axis=1)); a = np.where(np.abs(T[..., 1:2]) < .9, Y, X); S = nr(np.cross(T, a)); N = np.cross(S, T); th = TAU*np.arange(lados)/lados; V_ = Q[:, :, None] + (S[:, :, None]*np.cos(th)[None, None, :, None] + N[:, :, None]*np.sin(th)[None, None, :, None])*np.maximum(r, .0007)[..., None, None]
    g = np.meshgrid(np.arange(h), np.arange(n - 1), np.arange(lados), indexing='ij'); q = lambda a, b, c: ((a*n + b)*lados + c % lados).ravel(); a, b, c = g; F = np.concatenate([np.stack([q(a, b, c), q(a, b, c + 1), q(a, b + 1, c + 1)], -1), np.stack([q(a, b, c), q(a, b + 1, c + 1), q(a, b + 1, c)], -1)]); X_ = V_.reshape(-1, 3); T_ = X_[F]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); ce = np.concatenate([((Q[a, b] + Q[a, b + 1])/2).reshape(-1, 3)]*2)
    if (nn*(T_.mean(1) - ce)).sum() < 0: F = F[:, ::-1]
    return _b(X_, F, np.concatenate([C[a, b].reshape(-1, 3)]*2), mat)
def cuerda(caras, P, r, cols, mat='Soga', paso=1.6, cabos=3, hilos=5, pelusa=1.0, az=None, ds=.62, suelta=.0, lados=4):
    """Un tubo de cuatro lados con los colores en diagonal: de lejos se lee trenzado."""
    if r < .0036: return
    t0 = TAG[0]
    if mat == 'Soga' and len(P) == 7 and abs(r - .0110) < 1e-6: TAG[0] = ULT[0] = ('SogaD' if P[0][0] > 0 else 'SogaI', np.asarray(P, float))
    _cuerda(caras, P, r, cols, mat); TAG[0] = t0
def _cuerda(caras, P, r, cols, mat):
    Q, s = ropa_fina.remuestrea(P, r*(2.7 if r > .008 else 5.5)); n = len(Q); T, S, N = ropa_fina.marcos(Q); k = 4 if r > .008 else 3; th = TAU*(np.arange(k) + .5)/k; X_ = (Q[:, None] + (S[:, None]*np.cos(th)[None, :, None] + N[:, None]*np.sin(th)[None, :, None])*r*1.02).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'); q = lambda a, b: (a*k + b % k).ravel(); F = np.concatenate([np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1)], -1), np.stack([q(i, j), q(i + 1, j + 1), q(i + 1, j)], -1)]); T_ = X_[F]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); ce = np.concatenate([((Q[i] + Q[i + 1])/2).reshape(-1, 3)]*2)
    if (nn*(T_.mean(1) - ce)).sum() < 0: F = F[:, ::-1]
    c = np.asarray(cols, float); ix = (i + j).ravel() % len(c); C = c[ix]*(1 - .16*((i + j).ravel() % 2))[:, None]; C2 = c[(i + j + 1).ravel() % len(c)]*(.93); caras.append(_b(X_, F, np.concatenate([C, C2]), mat))
def deshilacha(caras, p, d, r, L, cols, mat='Soga', n=34, az=None): TAG[0] = ULT[0]; _desh(caras, p, d, r, L, cols, mat); TAG[0] = None
def _desh(caras, p, d, r, L, cols, mat): d = uni(d); S, N = marco(d); [caras.append(tubos(np.array([p, p + (d + (S*math.cos(a) + N*math.sin(a))*.45)*L])[None], np.array([[r*.42, r*.10]]), np.asarray(cols[i % len(cols)], float)[None], mat)) for i, a in enumerate((0, 2.1, 4.2))]
def nudo(caras, c, eje, R, r, cols): t0 = TAG[0]; TAG[0] = ULT[0] if r > .008 else t0; _nudo(caras, c, eje, R, r, cols); TAG[0] = t0
def _nudo(caras, c, eje, R, r, cols): S, N = marco(eje); a = TAU*np.arange(6)/6; o = S*np.cos(a)[:, None] + N*np.sin(a)[:, None]; e = uni(eje); G = np.array([c + o*R*1.06, c + o*R*.86 + e*r*1.9, c + o*R*.05 + e*r*2.4]); caras.append(rejilla(G, lambda q, n, i, j: np.asarray(cols[0], float)*np.where((i + j) % 2, .84, 1.02)[:, None], 'Soga', cierra=True, paso=.012))
def siembra(T, r, az, factor=3.0): return FINA['siembra'](T, np.asarray(r)*KS[0], az, factor)
def hoja2(P, d, N, L, w, C, mat, alza=.17):
    """Un mechón de dos caras: una hoja doblada por el lomo."""
    m = len(P); S = nr(np.cross(d, N)); L = np.asarray(L, float).reshape(-1, 1); w = np.asarray(w, float).reshape(-1, 1); a, b, c, e = P - d*L*.12 + N*.004, P + d*L*.40 - S*w - N*.002, P + d*L*.40 + S*w - N*.002, P + d*L + N*L*alza; V_ = np.stack([a, b, c, e], 1).reshape(-1, 3); F = (np.array([(0, 1, 3), (0, 3, 2)])[None] + np.arange(m)[:, None, None]*4).reshape(-1, 3); T = V_[F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); mal = (nn*np.repeat(N, 2, 0)).sum(1) < 0; F[mal] = F[mal][:, ::-1]; return _b(V_, F, np.repeat(C, 2, 0)*np.tile([.95, 1.05], m)[:, None], mat)
def mata(s, donde, P, N, d, L, claro, az, grueso=1.0, cols=None, trazos=(), a_hu=None, mat='Pelo', hondo=None):
    n = len(P)
    if not n: return
    d = fino.gira(fino.tangente(d, N), N, az.normal(0, .15, n) + .20*fino.ruido(P, 3.1, 1)); ma = fino.ruido(P, 4.2, 5) + az.normal(0, .55, n); y = N[:, 1:2]; cl = np.broadcast_to(claro, (n,))[:, None]
    if cols is not None: C = np.asarray(cols[0])*.35 + np.asarray(cols[1])*.65
    else: b = mz(mz(CR2, CR1, np.clip(.62 + .3*y + .30*ma[:, None], 0, 1)), CR0, np.clip(.20 + .20*ma[:, None], 0, 1)); e = mz(mz(NA3, NA1, np.clip(.62 + .30*y + .24*ma[:, None], 0, 1)), NA0, np.clip(.10 + .15*ma[:, None], 0, .5)); C = np.where(cl, b, e)
    if hondo is not None: C = C*(.55 + .45*hondo**1.3)[:, None]
    gr = np.broadcast_to(np.asarray(grueso, float), (n,)); L = L*1.30*np.clip(1 + az.normal(0, .15, n), .6, 1.5); w = .0158*GR[0]*gr*np.clip(1 + az.normal(0, .18, n), .6, 1.5); si = np.zeros(n, bool); lu = np.zeros(n, bool); q = P + d*L[:, None]*.36
    if trazos:
        if a_hu is not None: q, _ = a_hu(q)
        for tr, l in trazos: k = tr.g(q) > -.002/(HU if a_hu is not None else 1); si |= k; lu |= k & l
    C = np.where(si[:, None], mz(np.asarray(TI2), np.asarray(TI0), .30 + .60*az.random(n)[:, None]), C); donde.append(hoja2(P, d, N, L, w, np.asarray(C, float), mat))
def mechones(p, d, n, L, w, t, c0, c1, g=0.0, U=(0, .34, .70), perfil=(.72, 1.0, .62), mat='Pelo', luz=.05):
    m = len(p); p = np.broadcast_to(np.asarray(p, float), (m, 3)); k = np.linspace(0, m - 1, max(4, m//8)).round().astype(int); f = lambda x: np.broadcast_to(np.asarray(x, float).reshape(-1, 1) if np.ndim(x) == 1 and np.shape(x)[0] == m else np.asarray(x, float), (m, 1))[k]; v = lambda x: np.broadcast_to(np.asarray(x, float), (m, 3))[k]; return hoja2(p[k], nr(v(d) + .5*v(g)), nr(v(n)), f(L)*1.15, f(w)*3.0, v(c0)*.3 + v(c1)*.7, mat, .05)
def peinado(p0, d, L, w, t, c0, c1, arriba, dobla, perfil, az, mat='Pelo', hebras=None, suelto=.10):
    """El mechón grande en tres a cinco hojas de seis caras, cada una con su punta."""
    m = 5 if w > .042 else 4 if w > .026 else 3; d = uni(d); g = np.asarray(dobla, float); p0 = np.asarray(p0, float); V_, F, C = [], [], []
    for h, x in enumerate(np.linspace(-.72, .72, m)):
        l = L*(1 - .26*abs(x))*az.uniform(.86, 1.05); ww = w*1.45/m*az.uniform(.9, 1.15); to = 1 + az.normal(0, .10); b = len(V_)
        for u, f in ((.0, .75), (.46, 1.0)): S, N = marco(d + 2*g*u, arriba); c = p0 + (d*u + g*u*u)*l + S*x*w*(1 - .25*u) + N*t*(1 - x*x)*.9; V_ += [c - S*ww*f, c + N*ww*.75*f, c + S*ww*f]
        S, N = marco(d + 2*g, arriba); V_.append(p0 + (d + g)*l + S*x*w*.62); F += [(b, b + 1, b + 4), (b, b + 4, b + 3), (b + 1, b + 2, b + 5), (b + 1, b + 5, b + 4), (b + 3, b + 4, b + 6), (b + 4, b + 5, b + 6)]; k0, k1, k2 = np.asarray(c0)*.80, mz(np.asarray(c0), np.asarray(c1), .55), np.asarray(c1)*1.04; C += [k0*to*.95, k0*to*.95, k0*to*1.03, k0*to*1.03, k2*to*.96, k2*to*1.05]; C[-6:-2] = [mz(q, k1*to, .45) for q in C[-6:-2]]
    V_ = np.array(V_); F = np.array(F); T = V_[F]; S, N = marco(d, arriba); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (nn @ N).sum() < 0: F = F[:, ::-1]
    return doble(_b(V_, F, np.array(C), mat)) if mat in ('Tela', 'Seda') else _b(V_, F, np.array(C), mat)
def mechon_(s, p0, d, L, w, t, c0, c1=None, arriba=(0, 1, 0), dobla=(0, 0, 0), mat='Pelo', quilla=0.5, perfil=((0, .6), (.3, 1.0), (.66, .74), (1, 0)), punta=None, ladeo=0.0, jit=None, jit_p=0.09, liso_=False): c1 = c0 if c1 is None else c1; b = 1 + s.az.uniform(-jit_p, jit_p); s.piezas[s.act]['caras'].append(peinado(p0, d, L, w, t, np.asarray(c0)*b, np.asarray(c1)*b, arriba, dobla, perfil, s.az2, mat))
def bordado(caras, donde, W, paso=.0021, sesgo=.55, r=.00115, alto=.0022, cols=(OR1, OR0, OR2), cordon=.0018, col_c=OR2, mat='HiloOro', az=None, n=60):
    if mat == 'Seda' or W(.3) < .0045: return
    k = 15 if n > 80 else 6; v = np.linspace(0, 1, k); P, N = donde(v); T = nr(np.gradient(P, axis=0)); S = nr(np.cross(N, T)); w = np.array([max(.0006, W(x)*1.25) for x in v])[:, None]; V_ = np.stack([P - S*w + N*.0015, P + N*.0075, P + S*w + N*.0015], 1).reshape(-1, 3); F, C = [], []
    for i in range(k - 1): a, b = 3*i, 3*i + 3; F += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]; C += [OR1, OR1, OR2, OR2]
    F = np.array(F); T_ = V_[F]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])
    if (nn*np.repeat(N[:-1], 4, 0)).sum() < 0: F = F[:, ::-1]
    caras.append(_b(V_, F, np.array(C, float), 'HiloOro'))
def florcita(caras, P, N, T, r, az, cols=None, centro=OR1):
    m = len(P); S = nr(np.cross(N, T)); T = np.cross(S, N); r = r*1.25; V_ = np.stack([P + T*r + N*.0015, P + S*r + N*.0015, P - T*r + N*.0015, P - S*r + N*.0015], 1).reshape(-1, 3); F = (np.array([(0, 1, 2), (0, 2, 3)])[None] + np.arange(m)[:, None, None]*4).reshape(-1, 3); X_ = V_[F]; nn = np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]); mal = (nn*np.repeat(N, 2, 0)).sum(1) < 0; F[mal] = F[mal][:, ::-1]; caras.append(_b(V_, F, np.broadcast_to(mz(np.asarray(MA0), V(1, 1, 1), .35), (2*m, 3)), 'Seda'))
def calendula(caras, c, n, r, az):
    S, N = marco(n); n = uni(n)
    for q, ab, L, col in ((8, .15, 1.0, CA2), (7, .75, .70, CA1), (4, 1.7, .42, CA0)): a = az.uniform(0, 6) + TAU*np.arange(q)/q; d = nr(S*np.cos(a)[:, None] + N*np.sin(a)[:, None] + n*ab); caras.append(hoja2(np.broadcast_to(np.asarray(c, float), (q, 3)), d, nr(n - d*(d @ n)[:, None]*.9 + n*.05), np.full(q, r*L), np.full(q, r*.34), np.broadcast_to(np.asarray(col, float), (q, 3)), 'Flor', .05))
def boton(caras, P, D, r, az):
    k = np.arange(0, len(P), 2) if len(P) > 40 else np.arange(len(P)); P, D = np.asarray(P)[k], nr(np.asarray(D)[k]); m = len(P); r = r*1.45; a_ = np.where(np.abs(D[:, 1:2]) < .9, Y, X); S = nr(np.cross(D, a_)); N = np.cross(S, D); V_ = np.stack([P] + [P + D*r*1.5 + (S*math.cos(t) + N*math.sin(t))*r for t in (0, 2.09, 4.19)] + [P + D*r*2.6], 1).reshape(-1, 3); F = (np.array([(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)])[None] + np.arange(m)[:, None, None]*5).reshape(-1, 3); T = V_[F]; ce = np.repeat(P + D*r*1.3, 6, 0); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if (nn*(T.mean(1) - ce)).sum() < 0: F = F[:, ::-1]
    caras.append(_b(V_, F, np.tile(np.array([rgb('#b9d79a')]*3 + [JA0]*3, float), (m, 1)), 'Flor'))
def malla_j(s, caja, paso=.032, caras=900, espejo=True):
    n = {5600: 1050, 2200: 330}.get(caras, caras); return FINA['malla'](s, caja, paso, n, espejo)
def pinta_j(T, trazos, h=.012):
    out = []
    for tr in trazos: k = tr.g(T[..., :3].mean(1)) > 0 if len(T) else np.zeros(0, bool); out.append(T[k]); T = T[~k]
    return T, out
def corta_j(T, G): k = G.mean(1) > 0; return T[k], T[~k]
def forma(m, q, paso, col, mat='Pelo', liso=False, corte=None):
    L = [(b[1] - b[3].max(), b[1] + b[3].max()) if b[0] == 0 else (np.minimum(b[1], b[2]) - max(b[4], b[5]), np.maximum(b[1], b[2]) + max(b[4], b[5])) for b in q.A]; lo = np.min([a[0] for a in L], 0) - paso*2.5; hi = np.max([a[1] for a in L], 0) + paso*2.5; T = FINA['malla'](q, (lo, hi), paso, 10**7, False); A = float(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum()/2); n = int(np.clip(A/(.021**2)*1.5, 26 if mat != 'Cuero' else 16, 330 if mat != 'Cuero' else 26)); T = FINA['malla'](q, (lo, hi), paso, n, False); nn = nr(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); co = col(T.mean(1), nn) if callable(col) else np.broadcast_to(np.asarray(col, float), (len(T), 3)); m.piezas[m.act]['caras'].append(_b(T.reshape(-1, 3), np.arange(len(T)*3).reshape(-1, 3), co*(1.25 if mat == 'Pelo' else 1), mat)); return T
def cola(s):
    H = s.H; b = H.lleva('Cadera', tronco_(V(0, 1.000, -.085))); P = s.pts_cola; caras = s.m.piezas['mundo']['caras']; az = np.random.default_rng(17)
    if P is None: P = [b + H.W['Cadera'] @ V(*q)*1.18 for q in ((0, -.04, -.16), (0, -.17, -.31), (0, -.24, -.49), (0, -.19, -.67), (0, -.03, -.80), (0, .17, -.86))]
    P = np.array([b] + [np.asarray(q, float) for q in P]); t = np.linspace(0, 1, len(P)); x = np.linspace(0, 1, 121); C = np.stack([curva_(t, P[:, i], x) for i in range(3)], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); Lt = L[-1]; C = np.stack([np.interp(x, L/Lt, C[:, i]) for i in range(3)], 1); s.linea_cola = C; TAG[0] = ('Cola', C)
    rad = np.interp(x, (0, .12, .5, .80, .88, .95, 1), (.058, .047, .039, .044, .046, .040, .016)); T_, S, N = ropa_fina.marcos(C); a = TAU*np.arange(28)/28; Q = C[:, None] + (S[:, None]*np.cos(a)[None, :, None] + N[:, None]*np.sin(a)[None, :, None])*rad[:, None, None]; fr = patas_finas.Franjas(C, (.20, .32, .44, .56, .67, .77), .0165, Lt, .845); B = rejilla(Q[:106], lambda c, n, i, j: np.where((fr.g(c) > 0)[:, None], np.asarray(TI1), NA2*.95), 'Pelo', cierra=True, paso=.062); caras.append(B); T = B.V.astype(float)[B.F]; X, _ = siembra(T, .0135, az); arb = cKDTree(C); _, i = arb.query(X); i = np.clip(i, 1, 119); Nn = nr(X - C[i] - T_[i]*((X - C[i])*T_[i]).sum(1, keepdims=True)); k = x[i] < .85; mata(s, caras, X[k], Nn[k], T_[i][k], np.full(int(k.sum()), .040), False, az, trazos=[(fr, False)])
    th = np.linspace(0, TAU, 13)
    for u, r, col, mat in ((.838, .0080, OR1, 'Oro'), (.859, .0150, AN1, 'Seda'), (.880, .0085, OR1, 'Oro')): i = int(u*120); caras.append(tubos((C[i] + (S[i]*np.cos(th)[:, None] + N[i]*np.sin(th)[:, None])*(rad[i] + .010))[None], r, np.asarray(col, float)[None], mat, 4))
    i0 = 105; d = uni(C[-1] - C[-8]); dd = uni(C[-1] - C[i0]); Lp = float(np.linalg.norm(C[-1] - C[i0])) + .235; v = np.array([0, .14, .34, .55, .75, 1]); g = np.array([.040, .058, .063, .050, .030, .001]); a = TAU*np.arange(8)/8; G = np.stack([C[i0] + dd*(w*Lp*.62) + d*(w*Lp*.38) + (S[i0]*np.cos(a)[:, None] + N[i0]*np.sin(a)[:, None])*(r*(1 + .10*(np.arange(8) % 2)))[:, None] for w, r in zip(v, g)]); caras.append(FINA['rejilla'](G, lambda c, n, i, j: np.where((i > 2)[:, None], np.asarray(OR1), np.asarray(TI1))*(1 - .10*(j % 2))[:, None], 'Tinta', False, True)); caras[-1].tag = TAG[0]; B = caras[-1]; T = B.V[B.F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ce = B.V.mean(0)
    if (nn*(T.mean(1) - ce)).sum() < 0: B.F = B.F[:, ::-1]
    s.punta_cola = C[i0] + dd*Lp*.62 + d*Lp*.38; s.dir_cola = d; TAG[0] = None
def tubos_(Q, r, C, mat, lados=3):
    v = O_min[0]; O_min[0] = True
    try: return tubos(Q, r, C, mat, lados)
    finally: O_min[0] = v
_AN = [0]
def cinta_(caras, C, la, w, col, *a, **k):
    """Las cintas cuelgan de su propia cadena de huesos: la de la cabeza o la del brazo."""
    C = np.asarray(C, float); p = C[0]; n = ('CintaD', 'CintaI')[_AN[0] % 2] if p[1] > 1.45 else ('LazoD' if p[0] > 0 else 'LazoI'); _AN[0] += p[1] > 1.45; TAG[0] = (n, C); VIEJA['cinta'](caras, C, la, w, col, *a, **k); TAG[0] = None
VIEJA = {}; ULT = [None]
def collar_(caras, c, la, ab, *a, **k): TAG[0] = (f'Collar{_NC[0]}', c - ab*.075); _NC[0] += 1; O_min[0] = True; VIEJA['collar'](caras, c, la, ab, *a, **k); O_min[0] = False; TAG[0] = None
_NC = [0]; O_min = [False]
def flecos_(caras, *a, **k):
    t = TAG[0]; TAG[0] = t or (ULT[0] if k.get('mat', a[6] if len(a) > 6 else '') == 'Tejido' else None); VIEJA['flecos'](caras, *a, **k); TAG[0] = t
def usar():
    """Cambia los ladrillos en todos los módulos."""
    pon(rejilla=rejilla, tubos=tubos, cuerda=cuerda, deshilacha=deshilacha, nudo=nudo, siembra=siembra, mechones=mechones, peinado=peinado, bordado=bordado, florcita=florcita, calendula=calendula, boton=boton, forma=forma, puntadas=lambda *a, **k: None, graba=lambda *a, **k: None, gota_oro=lambda c, r: NADA())
    patas_finas.cola = cola
    VIEJA.update(cinta=ropa_fina.cinta, collar=adornos_finos.collar, flecos=ropa_fina.flecos, cuadros=ropa_fina.cuadros); pon(cinta=cinta_, collar=collar_, flecos=flecos_, cuadros=lambda a, b, p, *q: VIEJA['cuadros'](a, b, p*4.1, *q))
    Figura.mata = mata; fino.ModeloFino.mechon = mechon_; tigre_cabeza.Bulto.malla = malla_j; TP.pinta = pinta_j; TP.corta = corta_j
    p0 = Figura.parte_; Figura.parte_ = lambda s, k, U, n, c, r: p0(s, k, np.linspace(U[0], U[-1], 19 if k == 'T' else 15 if k[0] == 'B' else 17), 15 if k == 'T' else 9 if k[0] == 'B' else 10, c, r)
