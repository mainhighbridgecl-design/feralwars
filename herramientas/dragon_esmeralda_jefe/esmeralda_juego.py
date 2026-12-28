"""El Dragón Esmeralda para el juego: tres mallas (de cerca, media y de lejos) sobre un mismo esqueleto y las animaciones de la pelea.
    python3 esmeralda_juego.py mallas            construye las tres mallas y las guarda en /tmp (medio minuto)
    python3 esmeralda_juego.py clips [Clip,...]  hornea las animaciones y las guarda en /tmp
    python3 esmeralda_juego.py glb               arma arte3d/monstruos/dragon_esmeralda/modelo.glb con lo guardado, y el vitral al lado
    python3 esmeralda_juego.py                   todo
El color va en el vértice y el alfa dice de qué es la cara (lo pinta juego3d/materiales/esmeralda.gdshader):
    1 = calcita, cuerno, boca · 0.93 = piel entre las escamas (por ahí corre la luz) · 0.80 = escama · 0.70 = esmeralda · 0.58 = vitral del ala · menos de 0.55 = brilla
UV: en el ala, su lugar en el vitral; en lo demás, x = por dónde pasa la luz del corazón a la boca (0 = no pasa, 0.1 = corazón, 0.9 = boca), y = un número al azar por pieza."""
import sys, os, json, math, struct, pickle, time, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQ)); sys.path[:0] = [AQ, os.path.dirname(AQ)]
from concurrent.futures import ProcessPoolExecutor
FPS = 30
#            escamas, esculpido, lados, largo, membrana, ojo, cristales desde (largo), triángulos de la piel
NIVELES = [('Piel', (1.42, .30, .70, .62, (13, 8), 4, 0.0)), ('PielMedia', (2.55, .085, .45, .42, (8, 5), 8, .20)), ('PielBaja', (4.4, .034, .40, .32, (5, 3), 15, .46))]
A_CAL, A_PIEL, A_ESC, A_GEMA, A_VELA = 1.0, .93, .80, .70, .58

# ------------------------------------------------------------------ mallas
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4) - .055)
def cielo(P, T, dist=1.5, dirs=90):
    """Cuánto cielo ve cada cara: oscurece entre las escamas, bajo la panza y detrás de los cristales."""
    import prismas; L = prismas._lib(); tri = np.ascontiguousarray(P[T].reshape(-1, 3, 3), np.float32); n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    g = math.pi*(3 - math.sqrt(5)); D = np.array([(math.sqrt(1 - y*y)*math.cos(g*i), y, math.sqrt(1 - y*y)*math.sin(g*i)) for i in range(dirs) for y in (1 - 2*(i + .5)/dirs,)], np.float32); C = np.ascontiguousarray(tri.mean(1), np.float32); N = np.ascontiguousarray(n, np.float32); o = np.zeros(len(T), np.float32)
    L.preparar(tri.ctypes.data, len(tri)); L.ao(len(C), C.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar(); return o
def podar(g, queda, chico=0.0, minimo=8):
    """Aligera pieza por pieza (una placa, un dedo, un cuerno): deja `queda` de sus triángulos y bota las más chicas que `chico`. Cada cara toma el color de la que tenía más cerca."""
    import fast_simplification as fs; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    P, T = g['P'], g['T']; n = len(P); _, pz = connected_components(coo_matrix((np.ones(2*len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(n, n)), directed=False); de = pz[T[:, 0]]; o = np.argsort(de, kind='stable'); c0 = np.searchsorted(de[o], np.arange(pz.max() + 2)); cen = P[T].mean(1); S = {k: [] for k in g}; b = 0
    for i in range(len(c0) - 1):
        f = o[c0[i]:c0[i + 1]]
        if not len(f): continue
        v, t = np.unique(T[f], return_inverse=True); t = t.reshape(-1, 3); p = P[v]; porte = np.linalg.norm(np.ptp(p, axis=0))
        if porte < chico: continue
        meta = max(minimo, int(len(f)*(queda(porte, len(f)) if callable(queda) else queda))); cf = f; q, tt, iv = p, t, v
        if meta < len(f) and len(f) > minimo:
            q, tt = fs.simplify(p.astype(np.float32), t.astype(np.int32), target_reduction=float(1 - meta/len(f)), agg=8.0)
            if len(tt) < 3: q, tt = p, t
            else: q = q.astype(float); cf = f[cKDTree(cen[f]).query(q[tt].mean(1))[1]]; iv = v[cKDTree(p).query(q)[1]]
        S['P'].append(q); S['T'].append(tt + b); S['col'].append(g['col'][cf]); S['br'].append(g['br'][cf]); S['J'].append(g['J'][iv]); S['W'].append(g['W'][iv]); S['ex'].append(g['ex'][iv]); b += len(q)
    return {k: np.concatenate(v) for k, v in S.items() if v}
def nivel(k):
    """Una malla: posiciones, normales de cara, color y clase, UV, cuatro huesos por vértice."""
    import esmeralda as e; from forma import fino, ss
    fino.simple = True; fino.escamas, fino.malla, fino.lados, fino.largo, fino.grilla, fino.ojo, fino.chico = NIVELES[k][1]; cache = f'/tmp/esmj_g{k}.pkl'
    if '--rapido' in sys.argv and os.path.exists(cache): g, CUE = pickle.load(open(cache, 'rb'))      # sólo se cambió la poda o el color
    else: D = e.construir(); g, CUE = {q: dict(v) for q, v in D.g.items()}, (e.CUE0, e.CUED, e.CUEL); pickle.dump((g, CUE), open(cache, 'wb'))
    G = []
    if k == 1: g['cuerpo'] = podar(g['cuerpo'], lambda x, n: .42 if n > 40 else .60 if n > 12 else 1, .07); g['ojos'] = podar(g['ojos'], .5); g['gemas'] = podar(g['gemas'], .8, minimo=12)
    if k == 2: g['cuerpo'] = podar(g['cuerpo'], lambda x, n: .14 if n > 100 else .20 if n > 40 else .30 if n > 12 else 1, .26, 6); g['ojos'] = podar(g['ojos'], .22, .05); g['gemas'] = podar(g['gemas'], .5, .30, 8); g['costura'] = podar(g['costura'], .5, .25, 6)
    from esmeralda_glb import uv_alas
    esp = np.array([n in e.ESPINA for n in e.NOM]); rg = np.random.default_rng(3); todo = dict(P=[], T=[], C=[], U=[], J=[], W=[]); b = 0; PO, TO = [], []; bo = 0
    for q in ('cuerpo', 'piel', 'vela', 'gemas', 'ojos', 'costura', 'corazon'): PO.append(g[q]['P']); TO.append(g[q]['T'] + bo); bo += len(g[q]['P'])
    luz = cielo(np.concatenate(PO), np.concatenate(TO)); o0 = 0
    for q in ('cuerpo', 'piel', 'vela', 'gemas', 'ojos', 'costura', 'corazon'):
        P, T, col, br = g[q]['P'], g[q]['T'], np.clip(g[q]['col'], 0, 1), g[q]['br']; ao = luz[o0:o0 + len(T)]; o0 += len(T); tri = P[T]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; T, col, br, ao, n = T[ok], col[ok], br[ok], ao[ok], n[ok]/l[ok, None]
        c = P[T].mean(1); s = np.clip((c - CUE[0]) @ CUE[1]/CUE[2], -.25, 1.05); paso = .1 + .8*np.clip((s + .10)/1.10, 0, 1); J1 = g[q]['J'][T[:, 0], np.argmax(g[q]['W'][T[:, 0]], 1)]; u = np.zeros((len(T), 2)); u[:, 1] = rg.random(len(T)); verde = col[:, 1] > col[:, 0]*1.12; col = np.where(verde[:, None], col*[1.06, 1.04, .74], col); k_ = .42 + .58*np.clip(ao, 0, 1)**.80
        if q == 'cuerpo': a = np.where(verde | (col[:, 0] > col[:, 2]*4), A_ESC, A_CAL); f = ~verde & esp[J1] & (c[:, 2] > 1.0); u[f, 0] = paso[f]
        elif q == 'piel': a = np.full(len(T), A_PIEL); u[:, 0] = np.where(esp[J1], paso, .10); col = col*1.5
        elif q == 'gemas': a = np.full(len(T), A_GEMA); k_ = .62 + .38*k_; w = np.cumsum(np.concatenate([[0], np.linalg.norm(np.diff(P[T[:, 0]], axis=0), axis=1) > 1.6])); u[:, 1] = (w*.618) % 1
        elif q == 'ojos': a = np.where(br > .3, np.where(br > 1, .50, .40), 1.0)
        elif q == 'costura': a = np.full(len(T), .46); u[:, 1] = .5; col = np.tile([.03, .82, .30], (len(T), 1)); k_ = 1.0
        elif q == 'corazon': a = np.full(len(T), .53); col = np.tile([.10, 1.0, .42], (len(T), 1))*np.clip(.72 + .5*n[:, 1:2], .5, 1.2); k_ = 1.0; u[:, 0] = .1
        else: a = np.full(len(T), A_VELA)
        base = 1.0 if q in ('ojos', 'costura', 'corazon') else (.92 if q == 'gemas' else .80); C = np.concatenate([np.clip(srgb(col*(k_[:, None] if np.ndim(k_) else k_))*base, 0, 1), a[:, None]], 1); Tf = T.reshape(-1); Pv = P[Tf]; Nv = np.repeat(n, 3, 0); Cv = np.repeat(C, 3, 0); Uv = np.repeat(u, 3, 0); Jv, Wv = g[q]['J'][Tf], g[q]['W'][Tf]
        if q == 'vela':
            Uv = np.where((g[q]['ex'][Tf, 0] > -1)[:, None], uv_alas(P)[Tf], 0); Cv[:, :3] = np.repeat(np.clip(.55 + .45*ao, 0, 1), 3)[:, None]; ex = g[q]['ex'][Tf]; pu = np.mod(ex[:, 0], 8) - 6; pw = ex[:, 1]; Cv[:, 1] = np.where((ex[:, 0] > -1) & (ex[:, 0] < 15.9) & (pu >= 0), ss(.02, .16, pu)*(1 - ss(.75, .95, pu))*ss(.04, .25, pw), 0)      # verde: cuánto se adelanta el paño del flanco (esmeralda.gdshader), que si no, plegada, el antebrazo lo atraviesa
            iv = np.arange(len(Tf)).reshape(-1, 3)[:, ::-1].reshape(-1)      # el ala tiene dos caras: la misma vuelta al revés
            Pv, Nv, Cv, Uv, Jv, Wv = (np.concatenate([x, y]) for x, y in ((Pv, Pv[iv]), (Nv, -Nv[iv]), (Cv, Cv[iv]), (Uv, Uv[iv]), (Jv, Jv[iv]), (Wv, Wv[iv])))
        o = np.argsort(-Wv, 1)[:, :4]; Wv = np.take_along_axis(Wv, o, 1); Jv = np.take_along_axis(Jv, o, 1); Wv = Wv/Wv.sum(1, keepdims=True); W8 = np.round(Wv*255).astype(int); W8[:, 0] += 255 - W8.sum(1); Jv = np.where(W8 > 0, Jv, 0)
        G.append((Pv, Nv, np.round(Cv*255).astype(np.uint8), Uv, Jv, W8))
    P, N, C, U, J, W = (np.concatenate([x[i] for x in G]) for i in range(6)); cl = np.concatenate([np.round(P*1e4), np.round(N*200), C, np.round(U*4096), J, W], 1).astype(np.int64); _, un, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True)
    r = dict(nombre=NIVELES[k][0], P=P[un].astype(np.float32), N=N[un].astype(np.float32), C=C[un], U=U[un].astype(np.float32), J=J[un], W=W[un], I=np.asarray(inv).reshape(-1).astype(np.uint32)); print(r['nombre'], len(r['I'])//3, 'triángulos', len(un), 'vértices', {q: len(v['T']) for q, v in g.items()}, flush=True); return r

# ------------------------------------------------------------------ animaciones
def corre(P, z):
    """La misma postura, `z` más atrás: lo que avanza en el juego lo mueve su script, no la animación."""
    from esmeralda_huesos import BASE, PIE0, _pie0; P = {**BASE, **P}; return {**P, 'raiz': (P['raiz'][0], P['raiz'][1] - z), 'pies': {p: (f[0], f[1] - z, *f[2:]) for p, f in P['pies'].items()}}
def tabla():
    """Las del juego: nombre -> (segundos, bucle, postura, de qué reposo sale, a cuál llega)."""
    import esmeralda_clips as C; from esmeralda_huesos import ks, V; from esmeralda_clips import con, suma, vivo, GUARDIA, ALAS, TOMA_AIRE, pulso; K = C.CLIPS; o = {}
    # en el juego pelea con la cabeza baja: la cámara va detrás del jugador y con el cuello en alto sólo se le vería el pecho
    GUARDIA = C.GUARDIA = con(C.GUARDIA, cad=(0, -.30, -.10), cab=(0, 3.10, 4.15), mira=(9, 0, 0), lomo=(8, 0, 0), base=(34, 0))
    IDLE = ('Abre_las_alas', 'Ternura', 'Orgullo', 'Pena', 'Desprecio')
    for n, (d, b, f) in K.items():
        if n in ('Volar', 'Planear'): continue
        o[n] = (d, b, f, 'Idle' if n in IDLE else 'Dormido' if n == 'Despierta' else 'Guardia', 'Idle' if n in IDLE + ('Despierta',) else None if n == 'Muerte' else 'Guardia')
    ze = lambda q: 11.6 if q >= 2.4 else ks(q, (0, 0), (1.05, -.35), (2.0, 10.5, 'l'), (2.4, 11.6, 'd')); fe = K['Embestida'][2]; o['Embestida'] = (3.2, False, lambda t: corre(fe(t), ze(t)), 'Guardia', 'Guardia')
    zp = lambda t: ks(t, (0, 0), (.7, 0), (2.4, 6.5)); fp = K['Picada'][2]; o['Picada'] = (4.2, False, lambda t: corre(fp(t), zp(t)), 'Guardia', 'Guardia')
    # los golpes de siempre, más cortos que un ataque: un manotazo con la izquierda y un mordisco
    a = con(GUARDIA, cad=(.32, -.20, -.22), cadg=(0, 0, 4), lomo=(-4, -13, 6), cab=(.45, 4.6, 3.8), mira=(18, -6, 6), pies={'DI': (-2.35, 1.35, -34, 2.15, 34)}, oreja=(24, -6)); b = con(GUARDIA, cad=(.05, -.45, .22), lomo=(9, 8, -5), cab=(.25, 3.7, 4.4), mira=(22, 4, -6), pies={'DI': (-.55, 3.70, 12, .06, -6)}, boca=16, ceja=(16, 16), oreja=(30, -6))
    o['Manotazo'] = (1.7, False, lambda t: vivo(ks(t, (0, GUARDIA), (.42, a), (.52, a), (.66, b, 'l'), (.92, b), (1.7, GUARDIA)), t, 1.7), 'Guardia', 'Guardia')
    c = con(GUARDIA, cad=(0, -.25, -.35), lomo=(-6, 5, 0), base=(48, 0), cab=(.3, 4.9, 2.7), mira=(20, 6, 0), boca=12, oreja=(-12, 8), ceja=(14, 14)); d = con(GUARDIA, cad=(0, -.60, .45), lomo=(13, 0, 0), base=(-2, 0), cab=(0, 2.35, 4.95), mira=(30, 0, 0), boca=44, oreja=(34, -8), ceja=(18, 18)); e = con(d, boca=0, cab=(-.1, 2.2, 4.8), mira=(36, -4, -8))
    o['Mordisco'] = (1.6, False, lambda t: vivo(ks(t, (0, GUARDIA), (.40, c), (.50, c), (.60, d, 'l'), (.66, e, 'l'), (.88, e), (1.6, GUARDIA)), t, 1.6), 'Guardia', 'Guardia')
    # de cerca la boca tiene que mirar al piso: el cuello se arquea y sopla hacia abajo (la puntería fina la da el juego girando la cabeza)
    S = con(GUARDIA, cad=(0, -.35, .05), lomo=(4, 0, 0), base=(48, 0), nuca=1.15, cab=(0, 5.05, 3.55), mira=(44, 0, 0), boca=46, lengua=(-6, 0), oreja=(34, 2), ceja=(16, 16), parp=(.35, .05), alas=con(ALAS, abre=.85, sube=20, barre=10)); aire = con(TOMA_AIRE, cab=(0, 6.0, 2.2), mira=(4, 0, 0))
    def sopla(t, y, f): return suma(con(S, mira=(44, y, 0), cab=(.030*y, 5.05, 3.55)), cab=(.02*math.sin(t*70)*f, .03*math.sin(t*61)*f, 0))
    def aliento(t): s = sopla(t, ks(t, (1.25, 26), (2.85, -26)), pulso(t, 1.3, 1.45, 2.7, 2.9)); return vivo(ks(t, (0, GUARDIA), (.95, aire), (1.1, aire), (1.32, s, 'd'), (2.85, s), (3.2, con(s, boca=10)), (4.2, GUARDIA)), t, 4.2)
    def prisma(t): s = sopla(t, 0, pulso(t, 1.5, 1.65, 2.7, 2.9)); p = con(GUARDIA, lomo=(8, 0, 0), cab=(0, 4.0, 4.6), mira=(30, 0, 0), oreja=(26, 0)); return vivo(ks(t, (0, GUARDIA), (.40, p), (.70, p), (1.2, aire), (1.32, aire), (1.55, s, 'd'), (2.8, s), (3.1, con(s, boca=8)), (4.0, GUARDIA)), t, 4)
    o['Aliento'] = (4.2, False, aliento, 'Guardia', 'Guardia'); o['Prisma'] = (4.0, False, prisma, 'Guardia', 'Guardia'); del o['Reflejo']      # el reflejo es su Zarpazo dos veces: el juego lo toca con la misma animación
    return o
def hornea(nom):
    from esmeralda_huesos import Actor, a_cuat; dur, bucle, f, _, _ = tabla()[nom]; A = Actor(datos=ESQ()); H, NOM = A.H, A.NOM; ix = A.ix; pad = [ix[H[n]['padre']] if H[n]['padre'] else -1 for n in NOM]; nb = len(NOM); n = int(round(dur*FPS)); v = 3 if bucle else 1
    R, X = A.hornea(f, dur*v + 2/FPS, FPS, 1.0 if bucle else .6); k = int(round(dur*(v - 1)*FPS)); R, X = np.asarray(R[k:k + n + 1], float), np.asarray(X[k:k + n + 1], float)
    if bucle: av = X[-1, 0] - X[0, 0]; X = X - X[0, 0]*[1, 0, 1] - np.linspace(0, 1, n + 1)[:, None, None]*av
    Q, L = np.zeros((n + 1, nb, 4)), np.zeros((n + 1, nb, 3))
    for i in range(nb):
        p = pad[i]; Rl = np.einsum('tji,tjk->tik', R[:, p], R[:, i]) if p >= 0 else R[:, i]; L[:, i] = np.einsum('tji,tj->ti', R[:, p], X[:, i] - X[:, p]) if p >= 0 else X[:, i]; q = np.array([a_cuat(r) for r in Rl])[:, [1, 2, 3, 0]]; Q[:, i] = q*np.cumprod(np.concatenate([[1], np.where((q[1:]*q[:-1]).sum(1) < 0, -1, 1)]))[:, None]
    if bucle: u = np.linspace(0, 1, n + 1)[:, None, None]; sg = np.where((Q[-1]*Q[0]).sum(-1) < 0, -1, 1)[:, None]; Q = Q + u*(Q[0]*sg - Q[-1]); Q /= np.linalg.norm(Q, axis=-1, keepdims=True); L = L + u*(L[0] - L[-1])
    return nom, n, bucle, Q, L
def ESQ():
    """El esqueleto (las velas de las alas quedan en su lugar recién cuando se arma la membrana de la película, no la liviana)."""
    f = '/tmp/esm_h.pkl'
    if not os.path.exists(f): import esmeralda as e; D = e.construir(); pickle.dump(dict(H=e.H, NOM=e.NOM, anclas=D.anclas, EJE=e.EJE), open(f, 'wb'))
    return f
def clips(cuales=None, procesos=4):
    T = tabla(); ref = [n for n in ('Idle', 'Guardia', 'Dormido')]; todos = list(T) if not cuales else ref + [c for c in cuales if c not in ref]; ESQ()
    with ProcessPoolExecutor(procesos) as ex: LOC = {r[0]: list(r[1:]) for r in ex.map(hornea, sorted(todos, key=lambda n: -T[n][0]))}
    ss = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1))
    for nom, (n, bucle, Q, L) in LOC.items():
        if bucle: continue
        t = np.arange(n + 1)/FPS
        for r, w in ((T[nom][3], 1 - ss(t/.35)), (T[nom][4], 1 - ss((t[-1] - t)/.60))):
            if r is None: continue
            q0, l0 = LOC[r][2][0], LOC[r][3][0]; w = w[:, None, None]; sg = np.where((Q[:, 1:]*q0[None, 1:]).sum(-1, keepdims=True) < 0, -1, 1); Q[:, 1:] = Q[:, 1:]*(1 - w) + q0[None, 1:]*sg*w; Q[:, 1:] /= np.linalg.norm(Q[:, 1:], axis=-1, keepdims=True); L[:, 1:] = L[:, 1:]*(1 - w) + l0[None, 1:]*w
    return LOC

# ------------------------------------------------------------------ el archivo
def glb(ruta, MA, LOC):
    from prismas import _claves_utiles; d = pickle.load(open(ESQ(), 'rb')); H, NOM = d['H'], d['NOM']; ix = {n: i for i, n in enumerate(NOM)}; piv = np.array([H[n]['p'] for n in NOM]); pad = [ix[H[n]['padre']] if H[n]['padre'] else -1 for n in NOM]; nb = len(NOM); buf, bv, ac = bytearray(), [], []
    def mete(x, tipo, comp, obj=None, norm=False, mm=False):
        x = np.asarray(x, dtype={5126: np.float32, 5125: np.uint32, 5121: np.uint8}[comp]); (buf.extend(b'\0'*(-len(buf) % 4))); b = np.ascontiguousarray(x).tobytes(); v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b)); (v.update(target=obj) if obj else None); buf.extend(b); bv.append(v); a = dict(bufferView=len(bv) - 1, componentType=comp, count=len(x), type=tipo); (a.update(normalized=True) if norm else None); (a.update(min=np.atleast_1d(x.min(0)).tolist(), max=np.atleast_1d(x.max(0)).tolist()) if mm else None); ac.append(a); return len(ac) - 1
    NJ = {'cabeza': 'Cabeza', 'pecho': 'Pecho'}; nodos = [dict(name=NJ.get(n, n), translation=(piv[i] - (piv[pad[i]] if pad[i] >= 0 else 0)).tolist()) for i, n in enumerate(NOM)]
    for i, p in enumerate(pad): (nodos[p].setdefault('children', []).append(i) if p >= 0 else None)
    mallas = []
    for r in MA: at = dict(POSITION=mete(r['P'], 'VEC3', 5126, 34962, mm=True), NORMAL=mete(r['N'], 'VEC3', 5126, 34962), COLOR_0=mete(r['C'], 'VEC4', 5121, 34962, True), TEXCOORD_0=mete(r['U'], 'VEC2', 5126, 34962), JOINTS_0=mete(r['J'], 'VEC4', 5121, 34962), WEIGHTS_0=mete(r['W'], 'VEC4', 5121, 34962, True)); nodos.append(dict(name=r['nombre'], mesh=len(mallas), skin=0)); mallas.append(dict(name=r['nombre'], primitives=[dict(attributes=at, indices=mete(r['I'], 'SCALAR', 5125, 34963), material=0)]))
    ibm = np.tile(np.eye(4), (nb, 1, 1)); ibm[:, 3, :3] = -piv; piel = dict(inverseBindMatrices=mete(ibm.reshape(-1, 16), 'MAT4', 5126), joints=list(range(nb)), skeleton=0); an = []; claves = 0
    for nom, (n, bucle, Q_, L_) in LOC.items():
        ts = np.arange(n + 1)/FPS; tiempos = {}; cs, sa = [], []
        for i in range(nb):
            for camino, v, tp, tol in (('rotation', Q_[:, i], 'VEC4', .0022), ('translation', L_[:, i], 'VEC3', .006)):
                rep = np.array([0, 0, 0, 1.0]) if camino == 'rotation' else np.array(nodos[i]['translation'])
                if np.abs(v - rep).max() < tol*.5: continue
                q = (0,) if np.abs(v - v[0]).max() < tol*.5 else _claves_utiles(v, tol)
                if q not in tiempos: tiempos[q] = mete(ts[list(q)], 'SCALAR', 5126, mm=True)
                claves += len(q); sa.append(dict(input=tiempos[q], output=mete(v[list(q)], tp, 5126), interpolation='LINEAR')); cs.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=camino)))
        an.append(dict(name=nom + ('_loop' if bucle else ''), channels=cs, samplers=sa))
    buf.extend(b'\0'*(-len(buf) % 4)); J = dict(asset=dict(version='2.0', generator='esmeralda_juego.py'), scene=0, scenes=[dict(nodes=[0] + list(range(nb, nb + len(MA))))], nodes=nodos, meshes=mallas, skins=[piel], materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))], animations=an, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); os.makedirs(os.path.dirname(ruta), exist_ok=True); open(ruta, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)); print(ruta, round(os.path.getsize(ruta)/1e6, 1), 'MB', [len(r['I'])//3 for r in MA], 'triángulos', nb, 'huesos', len(an), 'animaciones', claves, 'claves')

if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else 'todo'; t0 = time.time(); D = f'{RAIZ}/arte3d/monstruos/dragon_esmeralda'
    if q in ('mallas', 'todo'):
        import prismas; prismas._lib()      # que se compile una sola vez, no una por proceso
        with ProcessPoolExecutor(3) as ex: pickle.dump(list(ex.map(nivel, range(3))), open('/tmp/esmj_mallas.pkl', 'wb'))
    if q in ('clips', 'todo'):
        c = sys.argv[2].split(',') if len(sys.argv) > 2 else None; L = clips(c); f = '/tmp/esmj_clips.pkl'; V_ = pickle.load(open(f, 'rb')) if c and os.path.exists(f) else {}; V_.update({k: v for k, v in L.items()}); pickle.dump(V_, open(f, 'wb'))
    if q in ('glb', 'todo', 'clips', 'mallas') and all(os.path.exists(f'/tmp/esmj_{x}.pkl') for x in ('mallas', 'clips')): glb(f'{D}/modelo.glb', pickle.load(open('/tmp/esmj_mallas.pkl', 'rb')), pickle.load(open('/tmp/esmj_clips.pkl', 'rb')))
    print(f'{time.time() - t0:.0f} s')
