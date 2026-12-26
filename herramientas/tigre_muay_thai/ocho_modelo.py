"""Ocho armado para el juego: una malla con huesos. construir() -> Modelo con sus piezas (huesos), y MALLA = (P, N, C, J, I) de cerca.

Todo sale en reposo (brazos abiertos en A). Lo rígido va con su hueso; la piel, la ropa y lo que cuelga reparten su peso (blandas)."""
import ocho_lod as O
from ocho_lod import *
O.usar()
import fast_simplification as fs
from bipedo import Bipedo
S_ = lambda x, a, b: (lambda t: t*t*(3 - 2*t))(np.clip((np.asarray(x, float) - a)/(b - a), 0, 1))
def reposo():
    """El esqueleto sin girar nada: cada hueso donde nació."""
    H = Hueso_({}, {n: I3 for n in K}, {n: v.copy() for n, v in K.items()}, None); ex = {'Abdomen': tronco_(V(0, 1.10, 0)), 'Cogote': tronco_(V(0, 1.50, 0))}
    for l in 'DI': ex.update({'Rodilla' + l: K['Canilla' + l], 'Codo' + l: K['Antebrazo' + l], 'Deltoide' + l: K['Brazo' + l], 'Nalga' + l: K['Muslo' + l]})
    for n, p in ex.items(): H.pone(n, p, I3, p)
    H.dobla = {n + l: float(np.degrees(np.arccos(np.clip(np.dot(uni(K[b + l] - K[a + l]), uni(K[c + l] - K[b + l])), -1, 1)))) for l in 'DI' for n, a, b, c in (('codo', 'Brazo', 'Antebrazo', 'Mano'), ('rodilla', 'Muslo', 'Canilla', 'Pie'))}; return H
# ------------------------------------------------------------------------------ la cabeza, por piezas que actúan
def aligera(B, n, k=1.0):
    X, F = cara_fina.suelda(B.V.astype(float)[B.F], 1e-6); v, t = fs.simplify(X.astype(np.float32), F.astype(np.int32), target_count=n, agg=5); T = v[t].astype(float); _, i = cKDTree(B.V[B.F].mean(1)).query(T.mean(1), k=5); return O._b(T.reshape(-1, 3), np.arange(len(T)*3).reshape(-1, 3), B.C[i].mean(1)*k, B.mat)
CO = {l: HC + V(s*tigre_cabeza.OJO_C[0], tigre_cabeza.OJO_C[1], tigre_cabeza.OJO_C[2])*HU for l, s in (('D', 1), ('I', -1))}; RO = tigre_cabeza.OJO_R*HU
def _casco(C, n, l, u, b, a, r): bb, aa = np.meshgrid(b, a, indexing='ij'); return C + (n*(np.cos(bb)*np.cos(aa))[..., None] + l*(np.cos(bb)*np.sin(aa))[..., None] + u*np.sin(bb)[..., None])*RO*r
def _disco(C, n, l, u, b, k, r, cols, mats): a = TAU*np.arange(k)/k; bb, aa = np.meshgrid(b, a, indexing='ij'); G = C + (n*np.cos(bb)[..., None] + (l*np.cos(aa)[..., None] + u*np.sin(aa)[..., None])*np.sin(bb)[..., None])*RO*r; return O.FINA['rejilla'](G, lambda c, q, i, j: np.asarray(cols, float)[i]*(1 if len(cols) < 4 else 1), mats, False, True, True)
def fuera(B, c):
    T = B.V.astype(float)[B.F]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = (nn*(T.mean(1) - c)).sum(1) < 0; B.F[m] = B.F[m][:, ::-1]; ok = np.linalg.norm(nn, axis=1) > 1e-10; B.F, B.C = B.F[ok], B.C[ok]; B.tag = None; return B
def ojo_j(m, l, s):
    n, la, u = tigre_cabeza.eje_ojo(s); C = CO[l]; p = lambda q: m.piezas[q + l]['caras']
    p('Ojo').append(fuera(_disco(C, n, la, u, np.array([.05, .60, 1.05, 1.50]), 14, 1.0, [CR0, CR0, CR0*.92], 'Ojo'), C))
    p('Pupila').append(fuera(_disco(C, n, la, u, np.array([.01, .15, .25, .27, .42, .58, .68]), 16, 1.018, [NEG, NEG, IR2*.55, IR0, IR1, IR2*.75], 'Iris'), C)); q = C + (n*.955 + la*-s*.24 + u*.27)*RO*1.05; S, N = marco(n, Y); a = TAU*np.arange(6)/6; V_ = np.concatenate([[q + n*.0012], q + (S*np.cos(a)[:, None] + N*np.sin(a)[:, None])*RO*.115]); p('Pupila').append(fuera(O._b(V_, np.array([(0, i + 1, (i + 1) % 6 + 1) for i in range(6)]), np.ones((6, 3)), 'Brillo'), C))
    A = np.linspace(-1.28, 1.28, 9); f = np.maximum(0, 1 - (A/1.42)**2)**.5; b = .60*f; W = np.array([0, .06, .45, 1.0])[:, None]; G = _casco(C, n, la, u, np.zeros(1), A, 1.0); bb = b + (2.0 - b)*W; aa = np.broadcast_to(A, bb.shape); G = C + (n*(np.cos(bb)*np.cos(aa))[..., None] + la*(np.cos(bb)*np.sin(aa))[..., None] + u*np.sin(bb)[..., None])*RO*np.array([1.085, 1.10, 1.09, 1.05])[:, None, None]; p('Parpado').append(fuera(O.FINA['rejilla'](G, lambda c, q, i, j: np.where((i < 1)[:, None], np.asarray(TI2), np.asarray(NA1)*.92), 'Pelo', False), C))
    b = -.36*f - .02; bb = b + (-1.45 - b)*W; G = C + (n*(np.cos(bb)*np.cos(aa))[..., None] + la*(np.cos(bb)*np.sin(aa))[..., None] + u*np.sin(bb)[..., None])*RO*np.array([1.06, 1.09, 1.08, 1.03])[:, None, None]; m.piezas['Cabeza']['caras'].append(fuera(O.FINA['rejilla'](G, lambda c, q, i, j: np.where((i < 1)[:, None], np.asarray(TI2), np.asarray(CR1)*.95), 'Pelo', False), C))
def boca_j(m):
    caras = m.piezas['Cabeza']['caras']
    def linea(P, an, k):
        Q = np.array(P, float); t = np.linspace(0, 1, len(Q)); x = np.linspace(0, 1, k); Q = np.stack([curva_(t, Q[:, i], x) for i in (0, 1)], 1); L = []
        for a in Q:
            r = tigre_cabeza.CARA.toca(V(a[0], a[1], 2.4), V(0, 0, -1))
            if r: L.append(HC + (r[0] + r[1]*.030)*HU)
        caras.append(tubos(np.array(L)[None], an*HU, TI2[None], 'Piel', 4))
    linea([(0, -.215), (0, -.36), (0, -.475)], .020, 4); [linea([(s*x, y) for x, y in ((.0, -.47), (.10, -.575), (.26, -.615), (.42, -.575), (.55, -.465))], .026, 9) for s in (1, -1)]
    for s in (1, -1):
        for x, y in ((.20, -.31), (.31, -.30), (.41, -.33), (.18, -.40), (.29, -.40), (.40, -.42), (.24, -.49), (.35, -.50)):
            r = tigre_cabeza.CARA.toca(V(s*x, y, 2.4), V(0, 0, -1)); q = HC + r[0]*HU + r[1]*.006; S, N = marco(r[1]); caras.append(fuera(O._b(np.array([q + (S*math.cos(a) + N*math.sin(a))*.0052 for a in (0, 2.1, 4.2)]), np.array([(0, 1, 2)]), TI2[None], 'Piel'), q - r[1]))
def bigotes_j(m, l, s):
    Q = []
    for x, y, d, L in ((.43, -.31, (1, .30, .16), .98), (.47, -.365, (1, .14, .08), 1.22), (.49, -.42, (1, .02, .02), 1.30), (.49, -.475, (1, -.12, -.02), 1.20), (.45, -.525, (1, -.28, .0), .98)): r = tigre_cabeza.CARA.toca(V(s*x, y, 2.4), V(0, 0, -1)); d = uni(V(s*d[0], d[1], d[2])); Q.append([HC + (r[0] + (d*t + V(0, -.26, -.42)*t*t)*L)*HU for t in (0, .30, .65, 1)])
    m.piezas['Bigote' + l]['caras'].append(O.tubos_(np.array(Q), np.array([[.0042, .0034, .0024, .0004]]*5), CR0[None], 'Diente'))
def colmillo(q, an, la, arriba):
    """Los colmillos, más gruesos y largos que en el dibujo: de lejos se perdían."""
    if not isinstance(q, Bloque) or q.mat != 'Marfil' or not len(q.F) or np.ptp(q.V[:, 1]) < .09: return
    v = q.V.astype(float); y = v[:, 1]; y0 = y.max() if arriba > 0 else y.min(); r = np.abs(y - y0) < .02; c = v[r].mean(0); q.V = np.stack([c[0] + (v[:, 0] - c[0])*an, y0 + (y - y0)*la, c[2] + (v[:, 2] - c[2])*an], 1).astype(q.V.dtype); q.C = np.clip(q.C*1.22, 0, 1)
def cabeza_j(m):
    en = m.en; en('Cabeza'); craneo(m); boca_j(m); dientes(m, chicos=True); melena(m); T_ = m.piezas['Cabeza']['caras']
    m.pieza('_n', (0, 0, 0)); nariz(m); m.piezas['Nariz']['caras'].append(aligera(m.piezas['_n']['caras'][0], 150)); del m.piezas['_n']; m.orden.remove('_n')
    for l, s in (('D', 1), ('I', -1)): en('Oreja' + l); oreja(m, s, s > 0); en('Ceja' + l); ceja(m, s, 0, 8); ojo_j(m, l, s); bigotes_j(m, l, s)
    for q in m.piezas['Cabeza']['caras']: colmillo(q, 1.55, 1.30, 1)
    en('Mandibula'); n0 = len(m.piezas['Mandibula']['caras']); quijada(m, True); cada(m.piezas['Mandibula']['caras'][n0:], lambda q: q + V(0, .080*HU, 0))
    for q in m.piezas['Mandibula']['caras']: colmillo(q, 1.40, 1.22, -1)
# ------------------------------------------------------------------------------ el modelo
CADENAS = dict(Cola=('Cadera', 9), CintaD=('Cabeza', 3), CintaI=('Cabeza', 3), SogaD=('AntebrazoD', 2), SogaI=('AntebrazoI', 2), LazoD=('BrazoD', 2), LazoI=('BrazoI', 2), Faja=('Cadera', 3), Colgante=('Torso', 2))
def pesos_tronco(P): y = P[:, 1]; a = S_(y, .76, 1.00); c = S_(y, 1.235, 1.40); return ['Cadera', 'Torso', 'Cuello'], np.stack([1 - a, a*(1 - c), a*c], 1)
def pesos_brazo(l):
    A, B, C = K['Brazo' + l], K['Antebrazo' + l], K['Mano' + l]; L1, L2 = np.linalg.norm(B - A), np.linalg.norm(C - B); u, v = (B - A)/L1, (C - B)/L2
    def f(P): s = (P - A) @ u; s2 = L1 + (P - B) @ v; s = np.where((P - B) @ (u + v) > 0, s2, s); h = 1 - S_(s, -.09, .10); e = S_(s, L1 - .085, L1 + .085); w = S_(s, L1 + L2 - .04, L1 + L2 + .02)*.8; return ['Hombro' + l, 'Brazo' + l, 'Antebrazo' + l, 'Mano' + l], np.stack([h, (1 - h)*(1 - e), (1 - h)*e*(1 - w), (1 - h)*e*w], 1)
    return f
def pesos_pierna(l, ropa=False):
    A, B, C = K['Muslo' + l], K['Canilla' + l], K['Pie' + l]
    def f(P): y = P[:, 1]; h = S_(y, A[1] - .06, A[1] + (.13 if not ropa else .10)); e = S_(-y, -B[1] - .075, -B[1] + .075)*(0 if ropa else 1); w = S_(-y, -C[1] - .05, -C[1] + .03)*(0 if ropa else 1); return ['Cadera', 'Muslo' + l, 'Canilla' + l, 'Pie' + l], np.stack([h, (1 - h)*(1 - e), (1 - h)*e*(1 - w), (1 - h)*e*w], 1)
    return f
def pesos_ropa(P):
    """El pantalón: arriba con la cadera, cada pernera con su muslo."""
    a, w1 = pesos_pierna('D', True)(P); b, w2 = pesos_pierna('I', True)(P); d = S_(P[:, 0], -.03, .03); t = S_(P[:, 1], .80, 1.02); return ['Cadera', 'MusloD', 'MusloI', 'Torso'], np.stack([(w1[:, 0]*d + w2[:, 0]*(1 - d))*(1 - t), w1[:, 1]*d, w2[:, 1]*(1 - d), (w1[:, 0]*d + w2[:, 0]*(1 - d))*t], 1)
def pesos_cadena(n, C):
    ma, k = CADENAS[n]; C = np.asarray(C, float); arb = cKDTree(C); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); L /= L[-1]; H = [ma] + [f'{n}{i}' for i in range(k)]
    def f(P): _, i = arb.query(P); u = L[i]*k; W = np.zeros((len(P), k + 1)); j = np.clip(u, 0, k - .001); a = np.floor(j).astype(int); fr = S_(j - a, .55, 1.0); W[np.arange(len(P)), a + 1] = 1 - fr; b = np.minimum(a + 2, k); W[np.arange(len(P)), b] += fr; z = S_(u, 0, .30); W = W*z[:, None]; W[:, 0] += 1 - z; return H, W
    return f
def construir():
    m = ModeloFino('Ocho', 8); materiales(m); m.material('Brillo', (1, 1, 1), (1, 1, 1), 1.2); q = {n: v.copy() for n, v in K.items()}
    for l, s in (('D', 1), ('I', -1)): q.update({n + l: CO[l] for n in ('Ojo', 'Pupila', 'Parpado')}); q['Ceja' + l] = HC + V(s*.47, .43, .93)*HU; q['Oreja' + l] = h_(s*.70, .86, -.08); q['Bigote' + l] = h_(s*.44, -.42, 1.20)
    for n in ORDEN: m.pieza(n, q[n], PADRE[n])
    f = Figura.__new__(Figura); f.cintas = None; f.p = None; f.luz = (); f.g = {}; f.viento = np.zeros(3); f.sin = (); f.H = reposo(); f.M = musculos(f.H); f.T = partes(f.H, f.M); f.m = ModeloFino('ocho', 5); materiales(f.m); f.m.pieza('mundo', (0, 0, 0)); f.rig = {}; f.az = random.Random(5); f.pts_cola = None; G = {}; mu = f.m.piezas['mundo']
    def saca(n, fn): O.ULT[0] = None; mu['caras'] = []; fn(); G.setdefault(n, []).extend(mu['caras'])
    p0 = f.parte_
    def por_parte(k, *a): mu['caras'] = []; p0(k, *a); G.setdefault('Piel_' + k, []).extend(mu['caras'])
    f.parte_ = por_parte; f.piel(); f.manos(); f.pies(); saca('Cola', f.cola); saca('Ropa', f.pantalon); saca('Brazaletes', f.brazaletes); saca('Sogas', f.sogas); saca('Tobilleras', f.tobilleras); f.manos_grandes(); saca('Trofeos', f.trofeos); saca('Guirnalda', f.guirnalda); saca('Pechera', f.pechera)
    mu['caras'] = []; cz = f.pieza('Cabeza'); f.cintillo(cz); G['Cintas'] = mu['caras']; cabeza_j(m); m.piezas['Cabeza']['caras'] += cz.piezas['x']['caras']
    for h, (b, r) in f.rig.items():
        if h != 'Cabeza': m.piezas[b]['caras'] += r.piezas['x']['caras']
    # ---- lo blando: cada grupo es una pieza sin movimiento propio que reparte su peso
    R = lambda n, w: (m.pieza('_' + n, (0, 0, 0), 'Ocho'), m.blandas.__setitem__('_' + n, w))[0]; caminos = {}
    for B in G.get('Guirnalda', []):          # la flor grande y la borla cuelgan sueltas del pecho
        if isinstance(B, Bloque) and len(B.F) and not getattr(B, 'tag', None):
            c = B.V.mean(0)
            if abs(c[0]) < .06 and c[2] > .15 and c[1] < 1.12: B.tag = ('Colgante', np.array([(0, 1.135, .205), (0, 1.0, .232), (0, .80, .245)]))
    for n, L in G.items():
        for B in L:
            t = getattr(B, 'tag', None) if isinstance(B, Bloque) else None
            if t: caminos.setdefault(t[0], [t[1], []])[1].append(B)
    for n, (C, L) in caminos.items():
        if n.startswith('Collar'): m.pieza(n, C, 'Cadera'); m.piezas[n]['caras'] = L; continue
        ma, k = CADENAS[n]; C = np.asarray(C, float); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); pa = ma
        for i in range(k): u = s_[-1]*i/k; m.pieza(f'{n}{i}', np.array([np.interp(u, s_, C[:, j]) for j in range(3)]), pa); pa = f'{n}{i}'
        w = '_' + n; R(n, pesos_cadena(n, C)); m.piezas[w]['caras'] = L; m.caminos = getattr(m, 'caminos', {}); m.caminos[n] = C
    Gsin = lambda *N: [B for n in N for B in G.get(n, []) if not (isinstance(B, Bloque) and getattr(B, 'tag', None))]
    R('T', pesos_tronco); m.piezas['_T']['caras'] = Gsin('Piel_T', 'Pechera', 'Guirnalda'); R('R', pesos_ropa); m.piezas['_R']['caras'] = Gsin('Ropa', 'Trofeos')
    for l, s in (('D', 1), ('I', -1)):
        lado = lambda L: [B for B in L if (float((B.V if isinstance(B, Bloque) else B[0])[:, 0].mean()) > 0) == (s > 0)]; R('B' + l, pesos_brazo(l)); m.piezas['_B' + l]['caras'] = Gsin('Piel_B' + l) + lado(Gsin('Brazaletes', 'Sogas')); R('P' + l, pesos_pierna(l)); m.piezas['_P' + l]['caras'] = Gsin('Piel_P' + l) + lado(Gsin('Tobilleras'))
    m.figura = f; return m
ALFA = dict(Oro=.8, HiloOro=.8, Lame=.8, Plata=.8, OroLiquido=.8, Brillo=.5)
HONDO = dict(Pelo=(.47, 1.20), Soga=(.44, 1.10), Marfil=(.62, 1.05), Piel=(.56, 1.10), Diente=(.62, 1), Ojo=(.66, 1), Iris=(.74, 1.05), Oro=(.66, 1.05), HiloOro=(.62, 1.08), Lame=(.62, 1.05), Flor=(.60, 1.08), Tinta=(.50, 1.05), Brillo=(1, 1))
def grada(c, mt, nn):
    """El sol del juego quema los claros (el blanco salía sin dibujo, el naranjo amarillo y la seda fosforescente): cada material va más hondo de lo que lleva
    el dibujo, y el pelo que mira hacia abajo, un poco más oscuro."""
    k, sa = HONDO.get(mt, (.56, 1.05)); g = c @ np.array([.30, .59, .11]); q = np.clip(g[:, None] + (c - g[:, None])*sa, 0, 1)*k
    if mt in ('Pelo', 'Soga', 'Piel'): q = q*(1 + .10*np.clip(nn[:, 1]/np.maximum(1e-9, np.linalg.norm(nn, axis=1)), -1, .4))[:, None]
    return q
def malla(m, nombres=None):
    """(P, N, C, J, I) de las piezas: caras planas, color por cara y en el alfa de qué es."""
    P, C, J = [], [], []; ix = {n: i for i, n in enumerate(m.orden)}
    for n in nombres or m.orden:
        for q in m.piezas[n]['caras']:
            if isinstance(q, Bloque): T, c, mt = q.V.astype(float)[q.F], q.C, q.mat
            else: p = np.asarray(q[0]); T = np.array([(p[0], p[a], p[a + 1]) for a in range(1, len(p) - 1)]); c = np.broadcast_to(q[2], (len(T), 3)); mt = q[3]
            if not len(T): continue
            nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.linalg.norm(nn, axis=1) > 1e-9; c = grada(np.asarray(c, float), mt, nn); P.append(T[k]); C.append(np.concatenate([color8(np.concatenate([np.clip(c[k], 0, 1), np.ones((k.sum(), 1))], 1))[:, :3], np.full((k.sum(), 1), round(ALFA.get(mt, 1.0)*255))], 1)); J.append(np.full(k.sum(), ix[n]))
    P, C, J = np.concatenate(P), np.concatenate(C), np.concatenate(J); N = nr(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); return P.reshape(-1, 3).astype(np.float32), np.repeat(N, 3, 0).astype(np.float32), np.repeat(C, 3, 0).astype(np.uint8), np.repeat(J, 3), np.arange(len(P)*3, dtype=np.uint32).reshape(-1, 3)
