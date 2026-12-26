"""Manos y pies de cerca: dedos con pelo, almohadillas de cuero, garras con vetas y nudos de soga en los nudillos. Se modelan en las medidas de antes; tigre_cuerpo las agranda."""
from ropa_fina import *
from tigre_huesos import EJES_MANO
def _B(k): from tigre_cuerpo import Bulto_; return Bulto_(k)
def forma(m, q, paso, col, mat='Pelo', liso=False, corte=None):
    """Bulto -> malla fina y pareja. corte: (función > 0, color, material) para una zona de otra cosa. Devuelve los triángulos de lo que queda."""
    import tigre_pintura as TP
    L = [(b[1] - b[3].max(), b[1] + b[3].max()) if b[0] == 0 else (np.minimum(b[1], b[2]) - max(b[4], b[5]), np.maximum(b[1], b[2]) + max(b[4], b[5])) for b in q.A]; lo = np.min([a[0] for a in L], 0) - paso*2.5; hi = np.max([a[1] for a in L], 0) + paso*2.5; T = q.malla((lo, hi), paso=paso, caras=10**7, espejo=False); caras = m.piezas[m.act]['caras']; X, F = suelda(T, 1e-6); T = X[F]
    def pone_(T, col, mat, li):
        n = nr(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); c = T.mean(1); co = col(c, n) if callable(col) else np.broadcast_to(np.asarray(col, float), c.shape); X, F = suelda(T, 1e-6); caras.append(Bloque(X, F, np.clip(co[:len(F)] if len(co) == len(F) else np.broadcast_to(np.mean(co, 0), (len(F), 3)), 0, 1), mat, li))
    if corte:
        g, c2, m2 = corte; s = g(T.mean(1)) > 0; pone_(T[s], c2, m2, True); T = T[~s]
    pone_(T, col, mat, liso); return T
def pela(m, q, T, rumbo, L, paso, claro=False, grueso=.6, semilla=3, menos=None, trazos=(), a_hu=None):
    """Pelo corto sobre los triángulos T de un bulto q."""
    from tigre_cuerpo import Figura
    az = np.random.default_rng(semilla); X, _ = siembra(T, paso, az); e = paso*.35; N = nr(np.stack([q.f(X + d*e) - q.f(X - d*e) for d in np.eye(3)], -1))
    if menos is not None: k = ~menos(X, N); X, N = X[k], N[k]
    d = rumbo(X, N) if callable(rumbo) else np.broadcast_to(np.asarray(rumbo, float), X.shape); Figura.mata(None, m.piezas[m.act]['caras'], X, N, d, L(X) if callable(L) else np.full(len(X), float(L)), claro(X, N) if callable(claro) else claro, az, grueso, trazos=trazos, a_hu=a_hu)
def garra(m, p, d, arriba, L, r, curva_=.42, saca=.15):
    """Garra de gato: chata a los lados, con vetas a lo largo, oscura al nacer y casi blanca en la punta."""
    d = uni(d); u = uni(np.asarray(arriba, float) - d*np.dot(arriba, d)); l = np.cross(d, u); t = np.concatenate([np.linspace(-.12, .9, 14), [.97, 1.0]]); a = TAU*np.arange(18)/18; f = np.interp(t, (-.12, 0, .3, .6, .9, .97, 1), (.95, 1.05, .92, .62, .20, .08, .004)); P = p + np.stack([d*(x*L) - u*(curva_*L*x*x) for x in t])[:, None] + (l*np.cos(a)[:, None]*.62 + u*np.sin(a)[:, None])[None]*(r*f)[:, None, None]
    m.piezas[m.act]['caras'].append(rejilla(P, lambda c, n, i, j: mz(mz(np.asarray(rgb('#6b5242')), np.asarray(DI1), np.clip(i/5, 0, 1)[:, None]), np.asarray(DI0), np.clip(i/10 - .2, 0, 1)[:, None])*(1 - .09*(j % 3 == 0))[:, None], 'Marfil', True, True))
    az = np.random.default_rng(int(abs(p[0]*1e4)) % 97); k = 26; a = az.uniform(0, TAU, k); o = l*np.cos(a)[:, None]*.8 + u*np.sin(a)[:, None]; m.piezas[m.act]['caras'].append(mechones(p + o*r*1.02 - d*r*.6, d + o*.35, o, L*az.uniform(.28, .5, k), r*.17, r*.16, NA3, NA1, mat='Pelo'))
def manos(s):
    for l, sg in (('D', 1), ('I', -1)):
        d, n, t = EJES_MANO[l]; W_ = K0['Mano' + l]; at = lambda a, b, c: W_ + d*a + n*b + t*c; M3 = np.stack([d, n, t], 1); m = s.pieza('Mano' + l); q = _B(.010); q.cono(at(-.012, 0, 0), .030, at(.030, -.002, 0), .036); q.huevo(at(.062, 0, 0), (.040, .030, .046), M3); q.huevo(at(.080, .004, .024), (.026, .024, .024), M3); q.huevo(at(.080, .004, -.022), (.026, .024, .024), M3); q.huevo(at(.046, .012, .040), (.030, .022, .022), M3)
        T = forma(m, q, .0048, lambda c, nn: np.where(((c - W_) @ n > .010)[:, None], CR2*.8, NA2*.72)); pela(m, q, T, d, .013, .0054, claro=lambda X, N: (X - W_) @ n > .010, grueso=.50, semilla=4)
        # la almohadilla grande de la palma: tres lóbulos
        g = _B(.006); [g.huevo(at(.058, .031, c), (r, .0075, .0125), M3) for c, r in ((-.018, .0155), (0, .0185), (.018, .0155))]; g.huevo(at(.045, .0295, 0), (.013, .0075, .024), M3); forma(m, g, .0034, lambda c, nn: mz(CU2, CU1, np.clip(.6 + .5*(nn @ n), 0, 1)[:, None]), 'Cuero', True)
        for i, c in enumerate((.0425, .0145, -.0142, -.0415)):
            r = (.0152, .0162, .0158, .0142)[i]; f0, f1 = K0['Dedos' + l], K0['Puntas' + l]; b0 = f0 + t*c + n*.002; b1 = f1 + t*c*.96 + n*.002; md = s.pieza('Dedos' + l); mp_ = s.pieza('Puntas' + l); L = .050 - .004*(i in (0, 3)); e = b1 + d*L
            q = _B(.004); q.cono(b0 - d*.012, r*.98, b1, r*.98); q.huevo(b0 - n*r*.12, (r*1.10, r*1.05, r*1.06), M3); q.huevo(b1 - n*r*.10, (r*1.02, r*1.06, r*1.05), M3); T = forma(md, q, .0036, NA2*.70); pela(md, q, T, d + t*(c*3), .0108, .0040, grueso=.40, semilla=20 + i, claro=lambda X, N: N @ n > .55)
            q = _B(.004); q.cono(b1 - d*.004, r*.96, b1 + d*L*.62, r*.92); q.huevo(b1 + d*L*.55, (L*.34, r*1.06, r*1.05), M3); T = forma(mp_, q, .0036, NA2*.70); pela(mp_, q, T, d + t*(c*3), .0108, .0040, grueso=.40, semilla=30 + i, claro=lambda X, N: N @ n > .55, menos=lambda X, N: (N @ n > .45) & ((X - b1) @ d > L*.30))
            g = _B(.003); g.huevo(b1 + d*L*.60 + n*r*.62, (L*.22, r*.48, r*.70), M3); forma(mp_, g, .0026, lambda c_, nn: mz(CU2, CU1, np.clip(.6 + .5*(nn @ n), 0, 1)[:, None]), 'Cuero', True); garra(mp_, b1 + d*L*.86 - n*r*.18, d - n*.05, -n, .030, .0062)
        b = K0['Pulgar' + l]; dt = uni(t*.75 + d*.75 + n*.25); mt = s.pieza('Pulgar' + l); q = _B(.005); q.cono(b - dt*.012, .0180, b + dt*.036, .0175); q.cono(b + dt*.036, .0172, b + dt*.058, .0145); q.huevo(b + dt*.034, (.0185, .0180, .0180)); T = forma(mt, q, .0038, NA2*.70); pela(mt, q, T, dt, .0115, .0044, grueso=.44, semilla=40, claro=lambda X, N: N @ n > .6); garra(mt, b + dt*.066, dt, -n, .026, .0060)
def nudo(caras, c, eje, R, r, cols):
    """El nudo de caracol sobre cada nudillo: la misma soga enrollada."""
    S, N = marco(eje); a = np.linspace(0, TAU*2.35, 60); f = 1 - a/a[-1]; rad = r*.75 + (R - r*.75)*f**.85; h = r*1.9*(1 - f)**1.2; cuerda(caras, np.asarray(c, float) + (S*np.cos(a)[:, None] + N*np.sin(a)[:, None])*rad[:, None] + np.asarray(uni(eje))*h[:, None], r, cols, 'Soga', hilos=4, pelusa=.7)
def pies(s):
    for l, sg in (('D', 1), ('I', -1)):
        P = K0['Pie' + l]; x = P[0]; at = lambda a, b, c: V(x + sg*a, b, c); q = _B(.009); q.cono(P + V(0, .020, .002), .035, at(0, .055, -.020), .039); q.huevo(at(0, .036, -.052), (.038, .035, .040)); q.cono(at(0, .078, .000), .037, at(.003, .040, .080), .037); q.huevo(at(.003, .033, .082), (.057, .031, .044)); m = s.pieza('Pie' + l)
        for a, z in ((-.030, .06), (0, .075), (.030, .058)): q.cono(at(a*.55, .062, z - .045), .010, at(a, .046, z + .040), .011)          # tendones del empeine
        T = forma(m, q, .0062, lambda c, nn: np.where((c[:, 1] < .026)[:, None], CR2*.8, NA2*.70)); rum = lambda X, N: V(0, -.25, 1) + X_(sg, x, X)
        pela(m, q, T, rum, lambda X: np.interp(X[:, 2], (-.07, .0, .08), (.026, .022, .017)), .0062, claro=lambda X, N: X[:, 1] < .024 + .006*np.sin(X[:, 2]*160), grueso=.60, semilla=50, menos=lambda X, N: N[:, 1] < -.6)
        g = s.pieza('Garra' + l)
        for i, (a, z, r) in enumerate(((-.043, .118, .0195), (-.016, .132, .0215), (.016, .132, .0215), (.045, .116, .0195))):
            q = _B(.006); q.huevo(at(a, .025, z), (r, .024, .032)); q.huevo(at(a*1.03, .023, z + .022), (r*.88, .020, .018)); q.huevo(at(a, .034, z + .002), (r*.72, .017, .016)); T = forma(g, q, .0046, lambda c, nn: np.where((c[:, 1] < .020)[:, None], CR2*.8, NA2*.70)); pela(g, q, T, V(sg*a*3, -.30, 1), .0150, .0052, claro=lambda X, N: X[:, 1] < .018 + .005*np.sin(X[:, 0]*300), grueso=.52, semilla=60 + i, menos=lambda X, N: N[:, 1] < -.55)
            garra(g, at(a*1.05, .0245, z + .036), (sg*a*2, -.10, 1), (0, 1, 0), .034, .0086, .40)
            p_ = _B(.003); p_.huevo(at(a, .0045, z + .006), (r*.72, .0062, .017)); forma(g, p_, .0036, lambda c, nn: mz(CU2, CU1, np.clip(.4 - .5*nn[:, 1], 0, 1)[:, None]), 'Cuero', True)
        for a in (-.030, 0, .030):          # el pelo que asoma entre los dedos
            az = np.random.default_rng(7); k = 26; r0 = at(a, .022, .118) + az.normal(0, 1, (k, 3))*V(.0035, .008, .010); g.piezas['x']['caras'].append(mechones(r0, V(0, .10, 1) + az.normal(0, .22, (k, 3)), np.broadcast_to(Y, (k, 3)), .022*az.uniform(.7, 1.3, k), .0020, .0020, CR2, CR0))
        p_ = _B(.006); p_.huevo(at(.003, .0055, .070), (.030, .0075, .020)); [p_.huevo(at(a, .0055, .056), (.016, .0072, .016)) for a in (-.022, .028)]; forma(m, p_, .0050, lambda c, nn: mz(CU2, CU1, np.clip(.4 - .5*nn[:, 1], 0, 1)[:, None]), 'Cuero', True)
        for q in (m, g): cada(q.piezas['x']['caras'], lambda q_: V(K['Pie' + l][0], 0, K['Pie' + l][2]) + (V(x, 0, -.012) + (q_ - V(x, 0, -.012))*V(1.22, 1.06, 1.13) - V(x, 0, P[2]))*GF)
def X_(sg, x, P): return np.stack([(P[:, 0] - x)*4.5, 0*P[:, 0], 0*P[:, 0]], 1)
class Franjas:
    """Rayas de la cola: anillos por el largo. Sirve como un Trazo para pintar encima del pelo."""
    def __init__(s, C, us, w, L, desde): s.C, s.us, s.w, s.L, s.desde = C, us, w, L, desde; s.t = cKDTree(C); s.c = C.mean(0); s.r = 9.0
    def g(s, q):
        q = np.asarray(q, float)[..., :3]; _, i = s.t.query(q, k=2); a, b = s.C[i[:, 0]], s.C[i[:, 1]]; ab = b - a; f = np.clip(((q - a)*ab).sum(1)/np.maximum(1e-9, (ab*ab).sum(1)), 0, 1); u = (i[:, 0]*(1 - f) + i[:, 1]*f)/(len(s.C) - 1); v = q - (a + ab*f[:, None]); on = np.sin(np.arctan2(v[:, 1], v[:, 0] + v[:, 2])*2 + u*20); g = u - s.desde + .008*on
        for x in s.us: g = np.maximum(g, s.w*(1 + .32*on) - np.abs(u - x))
        return g*s.L
def cola(s):
    H = s.H; b = H.lleva('Cadera', tronco_(V(0, 1.000, -.085))); P = s.pts_cola; caras = s.m.piezas['mundo']['caras']; az = np.random.default_rng(17)
    if P is None: R = H.W['Cadera']; P = [b + R @ V(*q)*1.18 for q in ((0, -.03, -.16), (.10, -.16, -.30), (.30, -.22, -.38), (.52, -.06, -.40), (.58, .18, -.34), (.46, .34, -.28))]
    P = np.array([b] + [np.asarray(q, float) for q in P]); t = np.linspace(0, 1, len(P)); x = np.linspace(0, 1, 121); C = np.stack([curva_(t, P[:, i], x) for i in range(3)], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); Lt = L[-1]; C = np.stack([np.interp(x, L/Lt, C[:, i]) for i in range(3)], 1); s.linea_cola = np.stack([np.interp(np.linspace(0, 1, 46), x, C[:, i]) for i in range(3)], 1)
    rad = np.interp(x, (0, .12, .5, .80, .88, .95, 1), (.058, .047, .039, .044, .046, .040, .016)); T_, S, N = marcos(C); a = TAU*np.arange(28)/28; Q = C[:, None] + (S[:, None]*np.cos(a)[None, :, None] + N[:, None]*np.sin(a)[None, :, None])*rad[:, None, None]; B = rejilla(Q, NA2*.70, 'Pelo', False, True); caras.append(B); T = B.V.astype(float)[B.F]; us = (.20, .32, .44, .56, .67, .77); fr = Franjas(C, us, .0165, Lt, .845); en = s.encendida('cola')
    X, _ = siembra(T, .0128, az); arb = cKDTree(C); _, i = arb.query(X); i = np.clip(i, 1, 119); Nn = nr(X - C[i] - T_[i]*((X - C[i])*T_[i]).sum(1, keepdims=True)); k = x[i] < .868; s.mata(caras, X[k], Nn[k], T_[i][k], np.interp(x[i][k], (0, .5, .85), (.046, .042, .036)), False, az, trazos=[(fr, en)])
    # la virola: hilo morado de Tinta y un aro de oro, como en un pincel de verdad
    for u0, u1, r, col, mat, h in ((.846, .872, .0052, AN1, 'Seda', 7),):
        th = np.linspace(0, TAU*h, 190); u = np.linspace(u0, u1, 190); c = np.stack([np.interp(u, x, C[:, q]) for q in range(3)], 1); S2, N2 = (np.stack([np.interp(u, x, A[:, q]) for q in range(3)], 1) for A in (S, N)); caras.append(tubos((c + (S2*np.cos(th)[:, None] + N2*np.sin(th)[:, None])*(np.interp(u, x, rad) + .016)[:, None])[None], r, np.asarray(col)[None], mat, 7))
    for u, r in ((.838, .0062), (.880, .0066)): i = int(u*120); th = np.linspace(0, TAU, 41); caras.append(tubos((C[i] + (S[i]*np.cos(th)[:, None] + N[i]*np.sin(th)[:, None])*(rad[i] + .017))[None], r, np.asarray(OR1)[None], 'Oro', 8))
    # el pincel: cientos de cerdas, negras y mojadas en oro desde la mitad
    d = uni(C[-1] - C[-8]); i0 = 106; n = 620; q = np.sqrt(az.random(n)); a = az.uniform(0, TAU, n); o = S[i0]*np.cos(a)[:, None] + N[i0]*np.sin(a)[:, None]; rb = rad[i0] + .002; r0 = C[i0] + o*(q*rb)[:, None]; Lp = np.linalg.norm(C[-1] - C[i0]) + .230; ln = Lp*(1.0 - .30*q**2.2)*az.uniform(.93, 1.03, n); v = np.linspace(0, 1, 11); dd = uni(C[-1] - C[i0]); pun = az.uniform(0, 1, n)[:, None]
    gor = np.interp(v, (0, .12, .30, .50, .70, .86, .95, 1), (.040, .054, .063, .057, .040, .019, .007, .0008)); lin = np.stack([C[i0] + dd*(w*ln)[:, None]*.62 + d*(w*ln)[:, None]*.38 + o*(q*R_)[:, None] + az.normal(0, .0011, (n, 3))*w*(1 - w) for w, R_ in zip(v, gor)], 1); wet = np.clip((v[None] - .54 + .10*np.sin(a*3)[:, None]*q[:, None])/.05, 0, 1); ne = mz(np.asarray(TI2), np.asarray(TI0), pun); oro_ = mz(np.asarray(OR2), np.asarray(OR0), pun*.8); r = np.interp(v, (0, .5, .85, 1), (.0032, .0036, .0024, .0004))
    B = tubos(lin, r, ne[:, None]*(1 - wet[..., None]) + oro_[:, None]*wet[..., None], 'x', 3); k = np.repeat(np.broadcast_to(wet[:, :-1, None] > .5, (n, 10, 3)).reshape(-1), 2); caras.append(Bloque(B.V, B.F[~k], B.C[~k], 'TintaLuz' if en else 'Tinta', True) if not en else Bloque(B.V, B.F[~k], np.broadcast_to(np.asarray(OR1), (int((~k).sum()), 3)), 'TintaLuz', True)); caras.append(Bloque(B.V, B.F[k], B.C[k], 'OroLiquido', True))
    pu = C[i0] + dd*Lp*.62 + d*Lp*.38; s.punta_cola = pu; s.dir_cola = d; caras.append(gota_oro(lin[int(np.argmin(lin[:, 7, 1])), 7] + V(0, -.012, 0), .0105)); caras.append(gota_oro(lin[int(np.argmin(lin[:, 9, 1])), 9] + V(0, -.009, 0), .0080))
def gota_oro(c, r):
    b, a = np.meshgrid(np.linspace(.02, math.pi - .02, 14), TAU*np.arange(18)/18, indexing='ij'); return rejilla(np.asarray(c, float) + np.stack([np.cos(a)*np.sin(b), np.cos(b)*(1 + .9*(np.cos(b) > 0)*np.cos(b)), np.sin(a)*np.sin(b)], -1)*r, np.asarray(OR1), 'OroLiquido', True, True)
