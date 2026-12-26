"""Los efectos de Ocho para el juego: todo es tinta dorada a pincelazos. Piezas sueltas que las animaciones ponen, giran y agrandan (de a pozos: el mismo pincelazo sirve para todos los golpes)."""
from ocho_huesos import *
import rayas2d, cv2, mapbox_earcut
O0, O1, O2 = V(1, .72, .20), V(1, .37, .016), V(.62, .075, .004); POLVO = V(.60, .50, .34)
def une(*B): B = [b for b in B if len(b.F)]; k = np.cumsum([0] + [len(b.V) for b in B]); return O._b(np.concatenate([b.V for b in B]), np.concatenate([b.F + i for b, i in zip(B, k)]), np.concatenate([b.C for b in B]), B[0].mat)
def brocha(P, N, hw, th, col, mat='Brillo'):
    """Una pincelada: rombo que recorre P; N hacia dónde es ancha; hw, th: medio ancho y medio grosor en cada punto; col(u) -> color."""
    P = np.asarray(P, float); k = len(P); T = nr(np.gradient(P, axis=0)); N = nr(np.broadcast_to(np.asarray(N, float), P.shape) - T*(np.broadcast_to(np.asarray(N, float), P.shape)*T).sum(1, keepdims=True)); B = np.cross(T, N); hw = np.broadcast_to(np.asarray(hw, float), (k,))[:, None]; th = np.broadcast_to(np.asarray(th, float), (k,))[:, None]
    V_ = np.stack([P - N*hw, P + B*th, P + N*hw, P - B*th], 1).reshape(-1, 3); F, C = [], []; u = np.linspace(0, 1, k)
    for i in range(k - 1):
        for j in range(4): a, b = 4*i + j, 4*i + (j + 1) % 4; F += [(a, b, b + 4), (a, b + 4, a + 4)]; c = np.asarray(col((u[i] + u[i + 1])/2), float)*(1.0 if j in (0, 1) else .86); C += [c, c*.95]
    V_ = V_ ; F = np.array(F); X = V_[F]; nn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ce = np.repeat((P[:-1] + P[1:])/2, 8, 0)
    m = (nn*(X.mean(1) - ce)).sum(1) < 0; F[m] = F[m][:, ::-1]; ok = np.linalg.norm(nn, axis=1) > 1e-9; return O._b(V_, F[ok], np.clip(np.array(C), 0, 1)[ok], mat)
fuego_ = lambda v: mz(O2, O1, max(0, v)*2) if v < .5 else mz(O1, O0, min(1, v*2 - 1))
tinta_ = lambda u, a=.0: mz(mz(O0, O1, np.clip((u - a)*2.6, 0, 1)), O2, np.clip(u*1.5 - .55, 0, 1))
def dab(az, seco=False):
    """Un tramo de pincelada: largo 1 en z (la cabeza adelante), ancho 1 en x."""
    L = []; n = 6 if seco else 4
    for i in range(n):
        x = (i + .5)/n - .5; z0, z1 = (.5 - az.uniform(0, .10), -.5 + az.uniform(0, .55 if seco else .22)); w = (.050 if seco else .155)*az.uniform(.8, 1.15); z = np.array([z0, mz(z0, z1, .3), mz(z0, z1, .72), z1]); L.append(brocha(np.stack([x*np.array([.80, 1, 1.02, 1.05]), np.array([0, .02, .01, 0]) + .05*math.sin(i*2.1), z], 1), X, w*np.array([.35, 1, .8, .06]), w*np.array([.10, .30, .25, .03]), lambda u: tinta_(u*.95, .10)))
    return une(*L)
def pincho(d, L, w, c0, c1, arriba, r0=.10): d = uni(d); S = uni(np.cross(d, arriba)); return brocha(np.array([d*r0*L, d*L*.34, d*L]), S, np.array([w*.5, w, w*.03]), np.array([w*.4, w*.6, w*.03]), lambda u: mz(np.asarray(c0), np.asarray(c1), u))
def estrella(az, n=13): 
    L = [pincho(V(math.cos(a), math.sin(a), az.uniform(-.25, .25)), az.uniform(.62, 1.0)*(1.15 if i % 3 == 0 else .75), .085, O0, O1, Z) for i, a in enumerate(TAU*(np.arange(n) + np.array([az.uniform(-.25, .25) for _ in range(n)]))/n)]
    return une(*L, *[pincho(V(math.cos(a), math.sin(a), .1), .40, .11, V(1, .99, .92), V(1, .92, .62), Z, .02) for a in TAU*np.arange(7)/7])
def gota(az): return brocha(np.array([(0, 0, -1.0), (0, 0, -.2), (0, 0, .45), (0, 0, .72)]), X, np.array([.02, .26, .40, .05]), np.array([.02, .26, .40, .05]), lambda u: fuego_(u))
def nube(az):
    t = (1 + 5**.5)/2; v = nr(np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)); f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); L = []
    for c, r in (((0, 0, 0), .62), ((.42, -.12, .1), .42), ((-.40, -.10, -.14), .46), ((.05, .32, -.05), .38)): k = v*r*np.array([1 + az.uniform(-.14, .14) for _ in range(12)])[:, None] + np.array(c); L.append(O._b(k, f, np.array([POLVO*az.uniform(.82, 1.12) for _ in f]), 'Tela'))
    return une(*L)
def aro(az, n=30):
    """Onda en el piso: un reborde con puntas, de radio 1."""
    a = TAU*np.arange(n)/n; R1 = np.array([1 + (.10 if i % 2 else -.02) + az.uniform(-.03, .03) for i in range(n)]); d = np.stack([np.sin(a), 0*a, np.cos(a)], 1); G = np.stack([d*.84, d*.93 + V(0, .085, 0), d*R1[:, None]], 0); return fuera_(G, lambda i: (O0, O1)[i])
def fuera_(G, col):
    n = G.shape[1]; F, C = [], []
    for i in range(len(G) - 1):
        for j in range(n): a, b = i*n + j, i*n + (j + 1) % n; F += [(a, b, b + n), (a, b + n, a + n)]; C += [col(i)*(.9 if j % 2 else 1)]*2
    V_ = G.reshape(-1, 3); F = np.array(F); X_ = V_[F]; nn = np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]); m = nn[:, 1] < 0; F[m] = F[m][:, ::-1]; return O._b(V_, F, np.array(C), 'Brillo')
def luna(az):
    """La Raya alta: tres rayas de tigre arqueadas, una sobre otra, que vuelan de frente."""
    L = []
    for y, w, k, z0 in ((.40, .095, .78, -.10), (0, .150, 1.0, 0), (-.40, .095, .78, -.10)):
        a = np.linspace(-1.15, 1.15, 10); P = np.stack([np.sin(a)*k/.913, y + .10*np.cos(a)*(1 if y >= 0 else -1)*(y != 0) - .02, z0 + .46*(np.cos(a) - 1)*k], 1); f = np.clip(np.cos(a*1.32), .02, 1)**.6; L.append(brocha(P, Y, w*f, .060*f + .004, lambda u: mz(O0, O1, abs(2*u - 1)**1.4)))
        for s in (.42, -.42): L.append(brocha(P*V(.96, 1, 1) + V(0, s*w*2.1, -.10), Y, w*.20*f, .018*f + .002, lambda u: mz(O1, O2, abs(2*u - 1))))
        for x in (-.62, -.30, .06, .34, .66): L.append(brocha(np.array([(x*k, y, z0 + .46*(math.cos(x*1.15) - 1)*k - .04), (x*k*.98, y + .02, z0 - .42), (x*k*.96, y + .04, z0 - .80 - az.uniform(0, .25))]), Y, np.array([.035, .028, .002]), np.array([.020, .014, .002]), lambda u: tinta_(u, 0)))
    return une(*L)
def aleta(az):
    """La Raya rasante: garras de tinta que corren por el piso, encorvadas hacia adelante, con sus cerdas sueltas atrás."""
    L = []; u = np.linspace(0, 1, 8); an = np.array([.55, .95, 1.0, .88, .68, .44, .20, .02]); a = -.62 + 2.35*u
    for x, h, w in ((-.50, .66, .075), (-.02, 1.0, .110), (.48, .72, .080)):
        P = np.stack([x*(1.08 - .16*u) + .03*np.sin(u*5), -.05 + h*np.sin(np.clip(a + .62, 0, 1.9)*.83), -.46*h + h*1.12*u**1.7 + .10*u], 1); L.append(brocha(P, X, w*an, w*.62*an, lambda v: fuego_(min(1, .10 + v*1.10))))
        for k, (dx, dz, q) in enumerate(((.10, -.14, .66), (-.11, -.20, .54), (.03, -.30, .42))): L.append(brocha(P*V(1, q, 1) + V(dx, 0, dz), X, w*.34*an, w*.20*an, lambda v: fuego_(v*.8)))
    return une(*L)
def zarpa(az, i):
    """Una de las garras del Zarpazo: arco de radio 1 alrededor de él, de punta a punta en 100 grados."""
    a = np.radians(np.linspace(60, -50, 13)); q = np.linspace(0, 1, 13); f = np.minimum(1, q/.14)**.7*(1 - q)**.55*1.25; P = np.stack([np.sin(a), .02*np.cos(a*3), np.cos(a)], 1); L = [brocha(P, Y, .040*f, .022*f + .002, lambda u: mz(O0, O1, u))]
    for s, k in ((1.5, .20), (-1.5, .16)): L.append(brocha(P*V(.985, 1, .985) + V(0, s*.040, 0)*f[:, None], Y, .045*k*f, .012*f + .001, lambda u: mz(O1, O2, u)))
    return une(*L)
def llama(az):
    """Lengua de tinta que sube del piso (alto 1)."""
    L = []; s = az.choice((1, -1))
    for x, h, w in ((0, 1.0, .050), (.11, .74, .034), (-.10, .82, .038), (.20, .48, .024), (-.19, .55, .026)): u = np.linspace(0, 1, 6); L.append(brocha(np.stack([x*(1 - .15*u) + s*.08*np.sin(u*4.2 + x*5), u*h, .05*np.sin(x*40)*np.cos(u*3)], 1), X, w*np.array([.04, .62, 1, .85, .46, .02]), w*np.array([.02, .20, .30, .25, .13, .01]), lambda v: fuego_(.18 + .82*v)))
    return une(*L)
def dibujo(A, ancho, domo=.30, tol=2.2, col=None):
    """Un dibujo de tinta (imagen) hecho placa: contornos, triángulos y un poco de domo. Se ve por los dos lados."""
    A = cv2.GaussianBlur(A, (0, 0), 3); B = (A > 90).astype(np.uint8); K_, J_ = cv2.findContours(B, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); n = A.shape[0]; V_, F, b = [], [], 0
    for i, c in enumerate(K_):
        if J_[0][i][3] >= 0 or cv2.contourArea(c) < 90: continue
        R = [cv2.approxPolyDP(c, tol, True)[:, 0]]; h = J_[0][i][2]
        while h >= 0:
            if cv2.contourArea(K_[h]) > 160: R.append(cv2.approxPolyDP(K_[h], tol, True)[:, 0])
            h = J_[0][h][0]
        R = [r for r in R if len(r) > 2]
        if not R: continue
        P = np.concatenate(R).astype(np.float64); t = mapbox_earcut.triangulate_float64(P, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3).astype(int); V_.append(P); F.append(t + b); b += len(P)
    P = np.concatenate(V_); F = np.concatenate(F); x, y = (P[:, 0]/n - .5)*ancho, (.5 - P[:, 1]/n)*ancho; z = domo*ancho*(1 - ((x*x + y*y)/(ancho*.5)**2)); Q = np.stack([x, y, z], 1); c = Q[F].mean(1); r = np.hypot(c[:, 0], c[:, 1])/(ancho*.5); C = np.where(r[:, None] < .5, mz(O0, O1, .35), O1) if col is None else np.broadcast_to(col, (len(F), 3)); T = Q[F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = nn[:, 2] < 0; F[k] = F[k][:, ::-1]; ok = np.linalg.norm(nn, axis=1) > 1e-9; return O.doble(O._b(Q, F[ok], C[ok], 'Brillo'))
def luces(m):
    """Las rayas de cada parte del cuerpo, repetidas en oro y apenas por fuera del pelo: al agrandarse tapan a las negras y parece que se encienden."""
    G = {}
    for p in [n for n in m.orden if n.startswith('_') and n[1] in 'TBP' and len(n) <= 3]:
        L = [q for q in m.piezas[p]['caras'] if isinstance(q, Bloque) and q.mat == 'Pelo' and len(q.F)]
        for q in L:
            T = q.V.astype(float)[q.F]; k = (q.C.max(1) < .075) & (q.C[:, 2] >= q.C[:, 0]*.8)
            if not k.any(): continue
            T = T[k]; pz, w = m.blandas[p](T.mean(1)); j = w.argmax(1); fu = w.max(1) > .80
            for i, h in enumerate(pz):
                s = fu & (j == i)
                if s.any(): G.setdefault(h, []).append(T[s])
    for h, L in G.items():
        T = np.concatenate(L)
        if len(T) < 6: continue
        n = nr(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); T = T + n[:, None]*.006; N_ = 'FxLuz' + h; m.pieza(N_, m.piezas[h]['pivote'].copy(), h, .002); m.piezas[N_]['caras'].append(O._b(T.reshape(-1, 3), np.arange(len(T)*3).reshape(-1, 3), np.where((np.arange(len(T)) % 2)[:, None] > 0, O0, O1), 'Brillo'))
    return [f'FxLuz{h}' for h in G if f'FxLuz{h}' in m.piezas]
def efectos(m):
    az = random.Random(12)
    def p(n, B, pad='Ocho'): m.pieza(n, (0, 0, 0), pad, .002); m.piezas[n]['caras'].append(B)
    for i in range(22): p(f'FxT{i}', dab(az))
    for i in range(14): p(f'FxS{i}', dab(az, True))
    for i in range(3): p(f'FxEst{i}', estrella(az))
    for i in range(16): p(f'FxG{i}', gota(az))
    for i in range(9): p(f'FxP{i}', nube(az))
    for i in range(2): p(f'FxAro{i}', aro(az))
    p('FxLuna', luna(az)); [p(f'FxAleta{i}', aleta(az)) for i in range(4)]; [p(f'FxZ{i}', zarpa(az, i)) for i in range(8)]; [p(f'FxLl{i}', llama(az)) for i in range(8)]
    Q = []                                                       # la raya que le falta en la frente: aparece cuando pierde
    for y in np.linspace(.27, .66, 6): r = tigre_cabeza.CARA.toca(V(.03*math.sin(y*16), y, 2.4), V(0, 0, -1)); Q.append(HC + (r[0] + r[1]*.17)*HU)
    p('FxFrente', brocha(np.array(Q), X, np.array([.006, .026, .036, .032, .020, .003]), np.array([.003, .012, .015, .012, .008, .001]), lambda u: O0 if u > .3 else O1), 'Cabeza')
    R, _ = rayas2d.cara_de_rayas(900); p('FxCara', dibujo(R, 2.4)); m.luces = luces(m); return [n for n in m.orden if n.startswith('Fx')]
def todo(): m = construir(); m.fx = efectos(m); return m
