"""Criaturas de piel blanda (Lumisán): lo que le falta a prismas.py para un cuerpo que se dobla como goma.

    m = Suave("Lumisan")
    with m.con(peso=f, suav=.7, grupo='cuerpo', col=g, canta=.4, vuela=.02, par=1, largo=h):     # todo lo que se dibuje adentro
        m.loft(...)
    m.escribir_suave("Lumisan.glb", ejes={hueso: matriz 3x3})

peso   f(puntos) -> (huesos, pesos por punto): una misma forma repartida entre varios huesos. Sin esto, la cara sigue a su pieza.
suav   0 = facetado, 1 = liso. grupo: las formas del mismo grupo comparten la luz donde se tocan. pliegue: ángulo desde el que se nota el canto.
col    f(puntos, normales) -> color por punto, en vez de un tono por cara.
Para el sombreador (piel_lumisan.gdshader): UV = (largo: 0 en la nariz, 1 en la punta de la cola; canta: cuánto se enciende con el canto),
UV2 = (vuela: cuánto ondea sola, en bloques; par: 0 el cuerpo, 1 a 3 su par de branquias). El alfa del color es el de facetado.gdshader:
1 = piel, 0.9 = mojado (ojos), 0.8 = metal, menos de 0.55 = brilla.
nor    (normal o f(puntos), cuánto): mezcla la luz de esas caras con la de un punto de la piel (mechones de pelo: si no, parecen hojas de plástico).
ejes: hacia dónde mira cada hueso en reposo. Se modela sin giros; al escribir se le ponen los del esqueleto original, así todo lo que ya
usaba ese esqueleto (enganches, animaciones ajenas) sigue sirviendo.
"""
import contextlib, json, math, os, struct
import numpy as np
from prismas import Modelo, color8, cuat, uni


class Suave(Modelo):
    BASE = dict(peso=None, suav=0.0, grupo=None, pliegue=70.0, col=None, canta=0.0, vuela=0.0, par=0, largo=0.0, mezcla=0.0, nor=None)

    def __init__(s, nombre, semilla=7): super().__init__(nombre, semilla); s.ctx = dict(s.BASE)

    @contextlib.contextmanager
    def con(s, **k):
        viejo = s.ctx; s.ctx = {**viejo, **k}
        try: yield s
        finally: s.ctx = viejo

    def _tris(s, nombres=None, sin=()):          # pegar() se llama cientos de veces sobre las mismas piezas: se guardan sus triángulos mientras no cambien
        if not nombres or len(nombres) > 2 or sin: return super()._tris(nombres, sin)
        k = (tuple(nombres), tuple(len(s.piezas[n]['caras']) for n in nombres)); g = s.__dict__.setdefault('_guarda', {})
        if k not in g: g.clear(); g[k] = super()._tris(nombres, sin)
        return g[k]

    def cara(s, pts, nor, col, mat): super().cara(pts, nor, col, mat); q = s.piezas[s.act]; q.setdefault('ctx', []).append(s.ctx); q.setdefault('c0', []).append(np.linalg.norm(col))

    def manto(s, G, col, mat='Piel', fuera=None, cerrado=False, jit=None):
        """Superficie de una cuadrícula de puntos G[i][k]. fuera(p) -> punto del que se aleja la cara (para saber cuál es el lado de afuera)."""
        G = np.asarray(G, float); a, b = G.shape[:2]; jit = s.jit if jit is None else jit
        for i in range(a - 1):
            for k in range(b if cerrado else b - 1):
                k2 = (k + 1) % b; q = [G[i, k], G[i, k2], G[i + 1, k2], G[i + 1, k]]; p = [q[0]]
                for x in q[1:]:
                    if np.linalg.norm(x - p[-1]) > 1e-6: p.append(x)
                if len(p) > 1 and np.linalg.norm(p[0] - p[-1]) < 1e-6: p.pop()
                if len(p) < 3: continue
                p = np.array(p); n = s._normal(p); l = np.linalg.norm(n)
                if l < 1e-11: continue
                n = n/l; c = p.mean(0)
                if fuera is not None and np.dot(n, c - np.asarray(fuera(c), float)) < 0: p = p[::-1]; n = -n
                f = col((i + .5)/(a - 1), k, c, n) if callable(col) else col
                s.cara(p, n, np.clip(np.asarray(f)*(1 + s.az.uniform(-jit, jit)), 0, 1), mat)

    # -------------------------------------------------------------- triángulos con todo puesto
    def _armar(s, nombres, ix):
        P, N, C, J, W, U, V2, I = [], [], [], [], [], [], [], []; G = {}; b = 0; luz = []
        for n in nombres:
            for (p, nor, c, mt), x, c0 in zip(s.piezas[n]['caras'], s.piezas[n].get('ctx') or [], s.piezas[n].get('c0') or []):
                q = s.mats[mt]; m = len(p); nn = np.repeat(nor[None], m, 0)
                if q['emis'] is not None: cc = np.repeat(np.asarray(q['emis'], float)[None], m, 0); al = min(.54, .4*q['fuerza'])
                else:
                    cc = np.repeat(np.asarray(c, float)[None], m, 0); al = q.get('alfa', 1.0)
                    if x['col'] is not None: cc = x['col'](p, nn)*(np.linalg.norm(c)/max(1e-6, c0))          # la sombra horneada, sobre el color de cada punto
                    cc = np.clip(cc, 0, 1)*np.asarray(q['base'])
                f = lambda v: np.asarray(v(p) if callable(v) else np.full(m, float(v)), float)
                U.append(np.stack([f(x['largo']), f(x['canta'])], 1)); V2.append(np.stack([f(x['vuela']), f(x['par'])], 1))
                if x['peso'] is None: j = np.zeros((m, 4), int); w = np.zeros((m, 4)); j[:, 0] = ix[n]; w[:, 0] = 1
                else:
                    B, w0 = x['peso'](p); B = np.array([ix[h] for h in B]); w0 = np.atleast_2d(np.asarray(w0, float)); k = np.argsort(-w0, 1)[:, :4]; j = np.zeros((m, 4), int); w = np.zeros((m, 4)); j[:, :k.shape[1]] = B[k]; w[:, :k.shape[1]] = np.take_along_axis(w0, k, 1)
                    w /= np.maximum(1e-9, w.sum(1, keepdims=True)); j[w < 1e-4] = 0
                P.append(p); N.append(nn); C.append(np.concatenate([cc, np.full((m, 1), al)], 1)); J.append(j); W.append(w)
                if x['grupo'] is not None: G.setdefault(x['grupo'], []).append((b, m, x['suav'], x['pliegue'], x['mezcla']))
                if x['nor'] is not None: luz.append((b, m, x['nor']))
                if m == 4 and np.linalg.norm(p[0] - p[2]) > np.linalg.norm(p[1] - p[3]): I += [(b, b + 1, b + 3), (b + 1, b + 2, b + 3)]          # por la diagonal corta
                else: I += [(b, b + a, b + a + 1) for a in range(1, m - 1)]
                b += m
        P, N, C, J, W, U, V2 = (np.concatenate(q) for q in (P, N, C, J, W, U, V2)); I = np.array(I, np.uint32); plano = N.copy(); C0 = C.copy()
        for g, F in G.items():                                                      # la luz se reparte entre las caras que comparten un punto, salvo en los cantos
            sel = np.concatenate([np.arange(a, a + m) for a, m, *_ in F]); su = np.concatenate([np.full(m, q) for _, m, q, _, _ in F]); co = np.cos(np.radians(np.concatenate([np.full(m, q) for _, m, _, q, _ in F]))); me = np.concatenate([np.full(m, q) for *_, m, _, _, q in [(0, *f) for f in F]])
            area = np.concatenate([np.full(m, np.linalg.norm(Modelo._normal(P[a:a + m]))) for a, m, *_ in F])
            _, inv = np.unique(np.round(P[sel], 4), axis=0, return_inverse=True); inv = inv.reshape(-1); orden = np.argsort(inv, kind='stable'); cortes = np.flatnonzero(np.diff(inv[orden])) + 1
            for t in np.split(orden, cortes):
                if len(t) < 2: continue
                k = sel[t]; D = plano[k] @ plano[k].T; M = (D > co[t][:, None])*area[t][None]; S = M @ plano[k]; S /= np.maximum(1e-9, np.linalg.norm(S, axis=1, keepdims=True)); q = plano[k]*(1 - su[t][:, None]) + S*su[t][:, None]; N[k] = q/np.maximum(1e-9, np.linalg.norm(q, axis=1, keepdims=True))
                if me[t].max() > 0: K = M/np.maximum(1e-9, M.sum(1, keepdims=True)); C[k, :3] = C0[k, :3]*(1 - me[t][:, None]) + (K @ C0[k, :3])*me[t][:, None]
        for a, m, (n0, k) in luz:
            n0 = n0(P[a:a + m]) if callable(n0) else np.asarray(n0, float)
            if n0 is not None: q = N[a:a + m]*(1 - k) + n0*k; N[a:a + m] = q/np.maximum(1e-9, np.linalg.norm(q, axis=1, keepdims=True))          # el pelo recibe la luz de la piel donde nace
        W8 = np.floor(W*255 + .5).astype(int); W8[:, 0] += 255 - W8.sum(1)
        # puntos iguales en todo, una sola vez
        c8 = color8(C); T = np.concatenate([np.round(P*2e4), np.round(N*400), c8, J, W8, np.round(U*2000), np.round(V2*2e4)], 1).astype(np.int64); _, pri, inv = np.unique(T, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        return P[pri], N[pri], c8[pri], J[pri], W8[pri].astype(np.uint8), U[pri], V2[pri], inv[I].astype(np.uint32)

    def escribir_suave(s, ruta, ejes=None, fuera=(), fps=30, otras=(), ralear=(.0012, .0004, .001)):
        """Una sola malla con esqueleto. otras: [(nombre, Suave con las mismas piezas)] = mallas más livianas. ralear: cuánto se puede apartar una clave
        borrada (giro en radianes, lugar en bloques, escala). Los clips son pose(t) -> {pieza: dict(r=, t=, s=)} o (tiempos, [poses])."""
        from prismas import _claves_utiles
        orden = [n for n in s.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; ejes = ejes or {}; E = {n: np.asarray(ejes.get(n, np.eye(3)), float) for n in orden}
        buf = bytearray(); bv, ac = [], []
        def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
            while len(buf) % 4: buf.append(0)
            a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
            ac.append(d); return len(ac) - 1
        nodos = []
        for n in orden:
            pa = s.piezas[n]['padre']; Ap = E[pa] if pa else np.eye(3); d = dict(name=n, translation=[float(x) for x in Ap.T @ s.reposo(n)], rotation=[float(x) for x in cuat(Ap.T @ E[n])]); hijos = [ix[h] for h in orden if s.piezas[h]['padre'] == n]
            if hijos: d['children'] = hijos
            if s.piezas[n]['escala'] != 1.0: d['scale'] = [s.piezas[n]['escala']]*3
            nodos.append(d)
        mallas, cuenta = [], []
        for nom, m in [('Piel', s), *otras]:
            p, nr, c, j, w, u, v, ind = m._armar([n for n in orden if m.piezas[n]['caras']], ix); cuenta.append(len(ind))
            at = dict(POSITION=dato(p.astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(nr.astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(c, 'VEC4', 5121, 34962, norm=True), TEXCOORD_0=dato(u.astype(np.float32), 'VEC2', 5126, 34962), TEXCOORD_1=dato(v.astype(np.float32), 'VEC2', 5126, 34962),
                      JOINTS_0=dato(j.astype(np.uint8), 'VEC4', 5121, 34962), WEIGHTS_0=dato(w, 'VEC4', 5121, 34962, norm=True))
            nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=dato(ind.reshape(-1), 'SCALAR', 5125, 34963), material=0)]))
        ib = np.zeros((len(orden), 4, 4), np.float32)
        for n in orden:
            M = np.eye(4); M[:3, :3] = E[n].T; M[:3, 3] = -E[n].T @ np.asarray(s.piezas[n]['pivote'], float); ib[ix[n]] = M.T
        piel = dict(joints=list(range(len(orden))), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=ix[orden[0]]); anims = []
        # Primero se calculan todos los clips: lo que alguno mueve, lo llevan todos. Si a uno le faltara, ese hueso se quedaría como lo dejó la animación
        # anterior (una boca abierta que no se cierra más). Y va corrido un pelo del reposo, porque al abrir un .glb en marcha (GLTFDocument) Godot borra las iguales.
        ref, TODO, mueve = {}, [], set()
        for n in orden:
            pa = s.piezas[n]['padre']; Ap = E[pa] if pa else np.eye(3); ref[n] = dict(rotation=(cuat(Ap.T @ E[n]), ralear[0]*.5), translation=(Ap.T @ s.reposo(n), ralear[1]), scale=(np.ones(3)*s.piezas[n]['escala'], ralear[2]))
        for nombre, dur, pose, f0 in s.clips:
            k = max(2, int(round(dur*fps)) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; A_ = {}
            for n in orden:
                pa = s.piezas[n]['padre']; Ap = E[pa] if pa else np.eye(3); r0 = s.reposo(n); e0 = np.ones(3)*s.piezas[n]['escala']
                Q = np.array([cuat(Ap.T @ (p[n]['r'] if n in p and 'r' in p[n] else np.eye(3)) @ E[n]) for p in pp])
                for i in range(1, k):
                    if np.dot(Q[i], Q[i - 1]) < 0: Q[i] = -Q[i]
                X = np.array([Ap.T @ (r0 + (np.asarray(p[n]['t'], float) if n in p and 't' in p[n] else 0)) for p in pp]); S = np.array([np.asarray(p[n]['s'], float)*np.ones(3) if n in p and 's' in p[n] else e0 for p in pp])
                for path, A in (('rotation', Q), ('translation', X), ('scale', S)):
                    rep, tol = ref[n][path]; A_[n, path] = A
                    if min(np.abs(A - rep).max(), np.abs(A + rep).max() if path == 'rotation' else 9) >= tol: mueve.add((n, path))
            TODO.append((nombre, dur, ts, A_))
        fijos, tipos = {}, dict(rotation='VEC4', translation='VEC3', scale='VEC3')
        for nombre, dur, ts, A_ in TODO:
            ch, sa, tiempos = [], [], {}
            for n in orden:
                for path in ('rotation', 'translation', 'scale'):
                    if (n, path) not in mueve: continue
                    rep, tol = ref[n][path]; A = A_[n, path]; quieto = min(np.abs(A - rep).max(), np.abs(A + rep).max() if path == 'rotation' else 9) < tol
                    if quieto:
                        if (n, path) not in fijos:
                            c = np.asarray(rep, float) + (1.5e-4 if path != 'rotation' else 0)
                            if path == 'rotation': c = np.asarray(rep, float).copy(); c[int(np.abs(c).argmin())] += 1.5e-4; c /= np.linalg.norm(c)
                            fijos[n, path] = dato(c[None].astype(np.float32), tipos[path], 5126)
                        q = (0,); sal = fijos[n, path]
                    elif np.abs(A - A[0]).max() < tol: q = (0,); sal = dato(A[:1].astype(np.float32), tipos[path], 5126)
                    else: q = _claves_utiles(A, tol); sal = dato(A[list(q)].astype(np.float32), tipos[path], 5126)
                    if q not in tiempos: tiempos[q] = dato(ts[list(q)].astype(np.float32), 'SCALAR', 5126, mm=True)
                    sa.append(dict(input=tiempos[q], output=sal, interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[n], path=path)))
            if not any(max(ac[x['input']]['max']) >= dur - 1e-4 for x in sa): ti = dato(np.array([0, dur], np.float32), 'SCALAR', 5126, mm=True); sa.append(dict(input=ti, output=dato(np.tile(cuat(E[orden[0]]), (2, 1)).astype(np.float32), 'VEC4', 5126), interpolation='LINEAR')); ch = [c for c in ch if c['target'] != dict(node=0, path='rotation')]; ch.append(dict(sampler=len(sa) - 1, target=dict(node=0, path='rotation')))
            anims.append(dict(name=nombre, channels=ch, samplers=sa))
        while len(buf) % 4: buf.append(0)
        g = dict(asset=dict(version='2.0', generator='piel_suave.py'), scene=0, scenes=[dict(nodes=[ix[n] for n in orden if not s.piezas[n]['padre']] + list(range(len(orden), len(nodos))))], nodes=nodos, meshes=mallas, skins=[piel],
                 materials=[dict(name='Piel', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.55))], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
        if anims: g['animations'] = anims
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        return dict(huesos=len(orden), triangulos=cuenta, clips=len(anims), kb=(28 + len(js) + len(buf))//1024)


# ------------------------------------------------------------------ pesos a lo largo de una línea de huesos
def cadena(huesos, cortes, eje=2, sube=False):
    """f(puntos) -> pesos: cada hueso manda en su tramo y se funde con el de al lado. cortes: dónde está el centro de cada uno sobre el eje."""
    h = list(huesos); c = np.asarray(cortes, float); c = c if sube else -c
    def f(P):
        x = np.asarray(P)[:, eje]; x = x if sube else -x; W = np.zeros((len(P), len(h))); i = np.clip(np.searchsorted(c, x) - 1, 0, len(h) - 2); u = np.clip((x - c[i])/(c[i + 1] - c[i]), 0, 1); u = u*u*(3 - 2*u); r = np.arange(len(P)); W[r, i] = 1 - u; W[r, i + 1] = u; return h, W
    return f


def linea(huesos, pts, centros, mezcla=None):
    """Igual, pero siguiendo una línea de puntos cualquiera (una branquia, una pata). centros: en qué parte del largo (0 a 1) manda cada hueso."""
    pts = np.asarray(pts, float); d = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)])/d.sum(); c = np.asarray(centros, float); h = list(huesos)
    def largo(P):
        P = np.asarray(P, float); mejor = np.full(len(P), 1e9); u = np.zeros(len(P))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; t = np.clip(((P - a) @ (b - a))/max(1e-12, (b - a) @ (b - a)), 0, 1); q = np.linalg.norm(P - (a + t[:, None]*(b - a)), axis=1); m = q < mejor; mejor[m] = q[m]; u[m] = (s[i] + (s[i + 1] - s[i])*t)[m]
        return u
    def reparte(x):
        x = np.atleast_1d(np.asarray(x, float)); W = np.zeros((len(x), len(h))); i = np.clip(np.searchsorted(c, x) - 1, 0, len(h) - 2); u = np.clip((x - c[i])/(c[i + 1] - c[i]), 0, 1); u = u*u*(3 - 2*u); r = np.arange(len(x)); W[r, i] = 1 - u; W[r, i + 1] = u; return h, W
    f = lambda P: reparte(largo(P)); f.largo = largo; f.reparte = reparte; return f
