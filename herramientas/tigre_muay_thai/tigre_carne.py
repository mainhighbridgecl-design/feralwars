"""El cuerpo de Ocho, esculpido por músculos: cada uno es un huevo o un cono pegado a su hueso, se funden entre sí y de ahí salen anillos que calzan justo.

Se esculpe YA en la postura: por eso el bíceps se hincha al doblar el codo y la rodilla no se aplasta. Un Tubo es una parte (tronco, brazo, pierna, cola): sabe dónde queda su piel en (u, ángulo),
y con eso se dibujan la malla, las rayas y los mechones."""
from tigre_huesos import *
from tigre_huesos import _hueso, _d_tronco

class Musculos:
    def __init__(s, H): s.H = H; s.G = {}
    def huevo(s, g, h, c, r, R=I3, niv=1, inch=1.0):
        """g: grupo · h: hueso · c, R: en reposo · r: radios · inch: cuánto se hincha."""
        W = s.H.W[h]; R = np.asarray(R, float); s.G.setdefault((g, niv), []).append((0, s.H.lleva(h, mapa(h, c)), W @ R, np.asarray(r, float)*np.ones(3)*inch*crece(h, c, R), 0, 0))
    def cono(s, g, a, b, niv=0):
        (ha, pa, ra), (hb, pb, rb) = a, b; g_ = lambda h, p: (lambda q: q[4] if q else float(np.sqrt(np.prod(_d_tronco(p[1])[[0, 2]]))))(_hueso(h)); s.G.setdefault((g, niv), []).append((1, s.H.lleva(ha, mapa(ha, pa)), s.H.lleva(hb, mapa(hb, pb)), None, ra*g_(ha, pa), rb*g_(hb, pb)))
    def f(s, P, grupos, k=(.028, .0100, .013)):
        """Distancia con signo a la piel: base blanda, músculos marcados encima."""
        P = np.asarray(P, float); q = P.reshape(-1, 3); D = {}
        for niv in (0, 1):
            kk = k[niv]; ac = None
            for g in grupos:
                for t, a, b, r, ra, rb in s.G.get((g, niv), ()):
                    if t == 0: x = (q - a) @ b; k0 = np.sqrt(((x/r)**2).sum(1)) + 1e-9; k1 = np.sqrt(((x/(r*r))**2).sum(1)) + 1e-9; d = k0*(k0 - 1)/k1
                    else: ba = b - a; h = np.clip(((q - a) @ ba)/max(1e-9, ba @ ba), 0, 1); d = np.sqrt(((q - a - h[:, None]*ba)**2).sum(1)) - (ra + (rb - ra)*h)
                    e = np.exp(np.clip(-d/kk, -60, 60)); ac = e if ac is None else ac + e
            if ac is not None: D[niv] = -kk*np.log(np.maximum(ac, 1e-26))
        if len(D) == 2: h = np.clip(.5 + .5*(D[0] - D[1])/k[2], 0, 1); d = D[0]*(1 - h) + D[1]*h - k[2]*h*(1 - h)
        else: d = next(iter(D.values()))
        return d.reshape(P.shape[:-1])
    def grad(s, P, grupos, e=.004):
        P = np.asarray(P, float); G = np.stack([s.f(P + d*e, grupos) - s.f(P - d*e, grupos) for d in I3], -1); return G/np.maximum(1e-9, np.linalg.norm(G, axis=-1, keepdims=True))

class Tubo:
    def __init__(s, M, grupos, claves, rmax, n=16, fase=.5):
        """claves: [(u, centro, ex, ey)] en el mundo; rmax: tope del radio, número o [(u, r)]."""
        s.M, s.g, s.n, s.fase = M, grupos, n, fase; s.U = np.array([c[0] for c in claves], float); s.C = np.array([c[1] for c in claves], float); s.EX = np.array([c[2] for c in claves], float); s.EY = np.array([c[3] for c in claves], float); s.rm = rmax
    def _en(s, u):
        u = np.asarray(u, float); f = lambda A: np.stack([np.interp(u, s.U, A[:, i]) for i in range(3)], -1); ex, ey = f(s.EX), f(s.EY); nr = lambda v: v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True)); ex = nr(ex); ey = nr(ey - ex*(ex*ey).sum(-1, keepdims=True)); return f(s.C), ex, ey
    def _rm(s, u): return np.full(np.shape(u), s.rm, float) if np.isscalar(s.rm) else np.interp(u, [q[0] for q in s.rm], [q[1] for q in s.rm])
    def punto(s, u, a, normal=False):
        """El punto de la piel en u (0 a 1 a lo largo) y ángulo a (radianes: 0 = ex, pi/2 = ey)."""
        u, a = np.broadcast_arrays(np.asarray(u, float), np.asarray(a, float)); C, ex, ey = s._en(u); d = ex*np.cos(a)[..., None] + ey*np.sin(a)[..., None]; rm = s._rm(u); r = np.full(u.shape, .004)
        for _ in range(46): q = s.M.f(C + d*r[..., None], s.g); r = np.minimum(rm, r + np.clip(-q*.92, 0, .06))
        P = C + d*r[..., None]
        if not normal: return P
        N = s.M.grad(P, s.g); mal = (N*d).sum(-1) < .1; N = np.where(mal[..., None], d, N); return P, N
    def malla(s, m, U, col, mat='Pelo', tapas=(True, True), jit=.035, n=None):
        n = n or s.n; A = TAU*(np.arange(n) + s.fase)/n; uu, aa = np.meshgrid(U, A, indexing='ij'); P = s.punto(uu, aa); k_ = len(U) - 1
        m.loft(list(P), lambda u, k, c, nn: col(float(np.interp(u, (np.arange(k_) + .5)/k_, (np.array(U)[1:] + np.array(U)[:-1])/2)) if k >= 0 else (U[0] if k == -1 else U[-1]), TAU*((k + .5 + s.fase) % n)/n if k >= 0 else 0.0, c, nn), mat, tapas, jit=jit, jit_p=.015); return P
    def raya(s, m, puntos, ancho, alto=.0045, col=TI1, mat='Tinta', perfil=None, pasos=14, puntitos=0, sube=.0015):
        """Trazo de pincel por [(u, a)...]: nace gordo, se afina y deja unas gotas al final."""
        Q = np.array(puntos, float); t = np.linspace(0, 1, len(Q)); x = np.linspace(0, 1, pasos); u, a = (curva_(t, Q[:, i], x) for i in (0, 1)); P, N = s.punto(u, a, True); P = P + N*sube
        m.trazo(list(zip(P, N)), ancho, alto, col, mat, perfil or PINCEL)
        if puntitos:
            du, da = u[-1] - u[-3], a[-1] - a[-3]; L = max(1e-6, float(np.linalg.norm(P[-1] - P[-3])))
            for i in range(puntitos): e = (ancho*1.5 + i*ancho*1.55)/L; p, n_ = s.punto(np.array([u[-1] + du*e]), np.array([a[-1] + da*e]), True); m.gema(p[0] + n_[0]*sube, n_[0], ancho*(.52 - .11*i), alto*.9, col, mat, n=6)
    def mechas(s, m, filas, d, L, w, cols, hunde=.012, sube=.35, mat='Pelo', az=None, dobla=(0, 0, 0)):
        """Mechones que nacen en la piel: filas = [(u, a)...]; d: hacia dónde caen; sube: cuánto se separan."""
        az = az or random.Random(5); Q = np.array(filas, float); P, N = s.punto(Q[:, 0], Q[:, 1], True)
        for i, (p, n) in enumerate(zip(P, N)): dd = d(n) if callable(d) else np.asarray(d, float); dd = uni(dd - n*np.dot(dd, n) + n*sube); l = L*az.uniform(.8, 1.15); m.mechon(p - n*hunde, dd, l, w*az.uniform(.9, 1.1), w*.42, cols[i % len(cols)][0], cols[i % len(cols)][1], arriba=n, dobla=np.asarray(dobla, float), mat=mat, quilla=.45, perfil=MECHA)
def curva_(t, y, x):
    """Curva suave que pasa por los puntos."""
    n = len(t)
    if n == 2: return np.interp(x, t, y)
    d = np.gradient(y, t); i = np.clip(np.searchsorted(t, x, 'right') - 1, 0, n - 2); h = t[i + 1] - t[i]; s = (x - t[i])/h
    return (2*s**3 - 3*s**2 + 1)*y[i] + (s**3 - 2*s**2 + s)*h*d[i] + (3*s**2 - 2*s**3)*y[i + 1] + (s**3 - s**2)*h*d[i + 1]
def PINCEL(u): return float(np.interp(u, (0, .05, .22, .55, .85, 1), (.25, .72, 1.0, .82, .38, .06)))

# ------------------------------------------------------------------------------ los músculos
def musculos(H):
    M = Musculos(H); h = M.huevo; c = M.cono; ro = lambda x=0, y=0, z=0: giro(x, y, z)
    # tronco: la base chica y los músculos encima, bien marcados
    h('T', 'Cadera', (0, .945, -.006), (.138, .090, .100), niv=0); h('T', 'Abdomen', (0, 1.085, -.006), (.106, .130, .070), niv=0); h('T', 'Torso', (0, 1.270, -.022), (.172, .160, .104), niv=0); h('T', 'Torso', (0, 1.380, -.022), (.225, .070, .088), niv=0)
    c('T', ('Torso', (0, 1.415, -.020), .112), ('Cogote', (0, 1.560, .022), .112))
    for l, s in (('D', 1), ('I', -1)):
        e = lambda x, y, z: V(s*x, y, z)
        h('T', 'Torso', e(.110, 1.330, .066), (.118, .076, .064), ro(z=-s*16, x=-10)); h('T', 'Torso', e(.066, 1.298, .082), (.066, .044, .046), ro(z=s*12))                                   # pectoral
        for y, z, r, b in ((1.212, .078, 1.0, 'Torso'), (1.138, .074, 1.02, 'Abdomen'), (1.064, .070, .98, 'Abdomen'), (.990, .066, .86, 'Cadera')): h('T', b, e(.040*r, y, z), (.038*r, .034, .030))      # abdominales
        h('T', 'Abdomen', e(.108, 1.092, .022), (.032, .100, .054), ro(z=s*8)); h('T', 'Torso', e(.160, 1.292, -.056), (.066, .142, .070), ro(z=-s*20, x=6))                               # oblicuo y dorsal
        for i, (y, x) in enumerate(((1.262, .158), (1.222, .148), (1.184, .135))): h('T', 'Torso', e(x, y, .044 - .004*i), (.036, .0165, .034), ro(z=s*28, y=-s*30))                          # serrato
        c('T', ('Cogote', e(.040, 1.545, -.034), .062), ('Torso', e(.215, 1.448, -.030), .050), niv=1); h('T', 'Torso', e(.112, 1.352, -.104), (.074, .084, .040), ro(z=s*18))                  # trapecio y omóplato
        c('T', ('Cadera', e(.036, .985, -.080), .030), ('Torso', e(.036, 1.290, -.104), .034), niv=1); h('T', 'Nalga' + l, e(.080, .915, -.080), (.084, .086, .068), niv=1)
        c('T', ('Cogote', e(.056, 1.560, .020), .034), ('Torso', e(.024, 1.418, .066), .024), niv=1)                                                                                        # cuello
        # brazo
        B, A, W_ = 'Brazo' + l, 'Antebrazo' + l, 'Mano' + l; S, E, F = K0[B], K0[A], K0[W_]; u = uni(E - S); v = uni(F - E); q = float(np.clip(H.dobla['codo' + l]/110, 0, 1)); fr = uni(Z - u*np.dot(Z, u)); f2 = uni(Z - v*np.dot(Z, v)); ou = uni(np.cross(u, fr))*s*-1; RU, RV = np.stack([fr, u, np.cross(fr, u)], 1), np.stack([f2, v, np.cross(f2, v)], 1)
        c('B' + l, (B, S + u*.01, .050), (B, E, .036)); c('B' + l, (A, E, .040), (A, F, .036)); h('B' + l, 'Deltoide' + l, e(.322, 1.410, -.012), (.078, .096, .082), ro(z=s*38), niv=1); h('B' + l, 'Hombro' + l, e(.255, 1.432, -.012), (.070, .050, .062), niv=0)
        h('B' + l, B, S + u*.158 + fr*.028, (.040 + .012*q, .080 - .010*q, .040 + .010*q), RU); h('B' + l, B, S + u*.130 - fr*.030, (.036, .096, .040), RU); h('B' + l, B, S + u*.146 - fr*.012 + ou*.026, (.028, .084, .026), RU)
        h('B' + l, A, E + v*.078 + f2*.016 + ou*.018, (.046, .092, .040), RV); h('B' + l, A, E + v*.086 - f2*.013 - ou*.015, (.042, .096, .040), RV); h('B' + l, 'Codo' + l, E - fr*.024, (.026, .026, .024), niv=1)
        # pierna
        Mu, Ca, Pi = 'Muslo' + l, 'Canilla' + l, 'Pie' + l; S, E, F = K0[Mu], K0[Ca], K0[Pi]; u = uni(E - S); v = uni(F - E); q = float(np.clip(H.dobla['rodilla' + l]/110, 0, 1)); fr = uni(Z - u*np.dot(Z, u)); f2 = uni(Z - v*np.dot(Z, v)); la = X*s; la = uni(la - u*np.dot(la, u)); l2 = uni(X*s - v*np.dot(X*s, v)); RU, RV = np.stack([la, u, fr], 1), np.stack([l2, v, f2], 1)
        c('P' + l, (Mu, S, .084), (Mu, E, .048)); c('P' + l, (Ca, E, .048), (Ca, F, .037)); h('P' + l, 'Nalga' + l, S + V(s*.020, -.010, -.040), (.090, .095, .080), niv=0)
        h('P' + l, Mu, S + u*.205 + fr*.046, (.054, .150, .050), RU); h('P' + l, Mu, S + u*.210 + la*.050 + fr*.014, (.044, .150, .054), RU); h('P' + l, Mu, S + u*.338 - la*.038 + fr*.028, (.036, .056, .036), RU); h('P' + l, Mu, S + u*.352 + la*.034 + fr*.026, (.030, .050, .032), RU)          # cuádriceps
        h('P' + l, Mu, S + u*.215 - fr*.046 + la*.018, (.042, .150, .046), RU); h('P' + l, Mu, S + u*.215 - fr*.044 - la*.028, (.040, .150, .044), RU); h('P' + l, Mu, S + u*.120 - la*.046, (.048, .110, .062), RU)
        h('P' + l, 'Rodilla' + l, E + f2*.032, (.038, .044, .032), niv=1)
        h('P' + l, Ca, E + v*.118 - f2*.036 + l2*.024, (.040, .094, .046 + .008*q), RV); h('P' + l, Ca, E + v*.128 - f2*.034 - l2*.026, (.040, .102, .044 + .008*q), RV); h('P' + l, Ca, E + v*.116 + l2*.030 + f2*.010, (.030, .104, .032), RV)
        c('P' + l, (Ca, E + v*.045 + f2*.030, .031), (Ca, F - v*.020 + f2*.016, .025), niv=1); h('P' + l, Ca, F + l2*.028, (.015, .019, .017)); h('P' + l, Ca, F - l2*.028, (.015, .019, .017))
    return M

# ------------------------------------------------------------------------------ las partes
def doblada(H, pts, R0, ex0, ey0, cuantos=26, curva_en=(.5,), suave=.16):
    """Claves de un Tubo por una línea quebrada [(hueso, punto en reposo, hueso que da el giro)], redondeando la coyuntura."""
    P = np.array([H.lleva(h, p) for h, p, _ in pts]); L = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(L)]); tot = s[-1]; cl = []
    Rs = [H.W[g] for _, _, g in pts]
    for i in range(cuantos):
        u = i/(cuantos - 1); x = u*tot; k = min(len(L) - 1, int(np.searchsorted(s, x, 'right')) - 1); f = (x - s[k])/L[k]; c = P[k] + (P[k + 1] - P[k])*f; R = mezcla_giro(Rs[k], Rs[k + 1], suave_(f)) if len(Rs) > k + 1 else Rs[k]
        for j in range(1, len(P) - 1):                      # la línea dobla en curva, no en punta
            d = (x - s[j])/(suave*tot/2)
            if abs(d) < 1: t = (d + 1)/2; a = P[j] + (P[j - 1] - P[j])*(suave*tot/2)/L[j - 1]; b = P[j] + (P[j + 1] - P[j])*(suave*tot/2)/L[j]; c = a*(1 - t)**2 + P[j]*2*t*(1 - t) + b*t*t
        cl.append([u, c, R])
    out = []
    for i, (u, c, R) in enumerate(cl): d = uni(cl[min(i + 1, len(cl) - 1)][1] - cl[max(i - 1, 0)][1]); ex = R @ ex0; ex = uni(ex - d*np.dot(ex, d)); ey = np.cross(d, ex); ey = ey if np.dot(ey, R @ ey0) > 0 else -ey; out.append((u, c, ex, ey))
    return out
suave_ = lambda f: f*f*(3 - 2*f)
def partes(H, M):
    """Tubos: T tronco (ex = su izquierda en x+, ey = adelante), BD/BI brazos (ey = afuera y atrás), PD/PI piernas (ex = afuera, ey = adelante)."""
    T = {}
    pts = [('Cadera', (0, .850, 0), 'Cadera'), ('Cadera', (0, .945, 0), 'Cadera'), ('Abdomen', (0, 1.090, 0), 'Abdomen'), ('Torso', (0, 1.250, -.010), 'Torso'), ('Torso', (0, 1.400, -.018), 'Torso'), ('Cogote', (0, 1.490, 0), 'Cogote'), ('Cogote', (0, 1.590, .030), 'Cabeza')]
    cl = []
    for i, (h, p, g) in enumerate(pts): cl.append((i/(len(pts) - 1), H.lleva(h, tronco_(p)), H.W[g] @ X, H.W[g] @ Z))
    T['T'] = Tubo(M, ['T'], cl, .46, n=34)
    for l, s in (('D', 1), ('I', -1)):
        B, A, W_ = 'Brazo' + l, 'Antebrazo' + l, 'Mano' + l; u = uni(K[A] - K[B]); at = uni(-Z + V(s*.75, .75, 0)); at = uni(at - u*np.dot(at, u)); T['B' + l] = Tubo(M, ['B' + l], doblada(H, [('Hombro' + l, K[B] - u*.028 + V(-s*.028, .017, 0), 'Hombro' + l), (B, K[B] + u*.07, 'Deltoide' + l), (A, K[A], 'Codo' + l), (A, K[W_] + uni(K[W_] - K[A])*.018, A)], None, uni(np.cross(u, at))*s, at), [(0, .180), (.22, .170), (.42, .125), (.55, .118), (.75, .118), (1, .096)], n=18)
        Mu, Ca, Pi = 'Muslo' + l, 'Canilla' + l, 'Pie' + l; T['P' + l] = Tubo(M, ['P' + l], doblada(H, [('Nalga' + l, K[Mu] + V(0, .060, 0), 'Nalga' + l), (Ca, K[Ca], 'Rodilla' + l), (Ca, K[Pi] + V(0, -.020, 0), Ca)], None, X*s, Z), [(0, .215), (.30, .195), (.50, .150), (.62, .140), (.80, .125), (1, .092)], n=20)
    return T
