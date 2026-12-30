"""Pasa un diseño TERMINADO (.glb de arte3d/pruebas, con o sin esqueleto) al formato de los monstruos del juego.

    from diseno_al_juego import Diseno
    d = Diseno('pulga/Pulga_luchadora.glb')
    d.escribir('arte3d/monstruos/pulga_luchadora/modelo.glb', clips={'Golpe': 'Impacto'}, quita=('Duerme_loop',), fuera=('FxMarca*',), niveles=...)

Es para los que no salen de prismas.Modelo.escribir_juego: los de huesos orientados y piel blanda (blando.py) y los que llegaron hechos en un .glb.
Deja lo mismo que escribir_juego: una sola piel con esqueleto por nivel (Piel, PielMedia, PielBaja y PielEfectos), el color de cada cara en COLOR_0
(bytes sRGB, con la base del material) y en el alfa de qué es (1 pelo o tela, 0.8 metal, menos de 0.55 brilla). Lo pinta facetado.gdshader.

Lo que hace por el camino: saca las caras que no se ven nunca, junta caras vecinas del mismo color hasta la cuenta pedida (cada parte suelta por
separado, así ninguna se mezcla con otra), borra las piezas y los huesos que ya no usa nadie, y las claves de animación que una recta reemplaza.
"""
import fnmatch, json, math, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import aligerar, simplifica; simplifica.simplify.lib = simplifica._lib()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

TIPO = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; CUANTOS = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
SIEMPRE = ('Cadera', 'Cabeza', 'Torso', 'Pecho', 'Cuerpo')          # huesos que el juego busca por su nombre


def giro(q):
    """Matrices de cuaterniones (x, y, z, w)."""
    q = np.asarray(q, float); q = q/np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], -1), np.stack([2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], -1), np.stack([2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)], -1)], -2)


def calza(nombre, lista): return any(fnmatch.fnmatchcase(nombre, p) for p in lista)


class Diseno:
    def __init__(s, ruta, fx=('Fx*',), aclara=None):
        """fx: qué piezas son efectos (van en PielEfectos, que el juego muestra solo en los clips que las usan). aclara: (tope, veces): los colores más oscuros que ese tope se multiplican; en la sombra del juego el negro se come la forma."""
        s.es_efecto, s.aclara = fx, aclara
        b = open(ruta if os.path.isabs(ruta) else os.path.join(RAIZ, 'arte3d/pruebas', ruta), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.B = b[28 + n:]; s.N = s.j['nodes']
        s.nombre = [q.get('name', f'n{i}') for i, q in enumerate(s.N)]; s.padre = [-1]*len(s.N)
        for i, q in enumerate(s.N):
            for h in q.get('children', []): s.padre[h] = i
        s.orden = []; pila = [i for i, p in enumerate(s.padre) if p < 0][::-1]
        while pila: i = pila.pop(); s.orden.append(i); pila += s.N[i].get('children', [])[::-1]
        s.T0 = np.array([q.get('translation', [0, 0, 0]) for q in s.N], float); s.R0 = np.array([q.get('rotation', [0, 0, 0, 1]) for q in s.N], float); s.S0 = np.array([q.get('scale', [1, 1, 1]) for q in s.N], float)
        assert not any('matrix' in q for q in s.N), 'nodos con matriz'
        s.clips = {a['name']: {(c['target']['node'], c['target']['path']): (s.leer(a['samplers'][c['sampler']]['input']).reshape(-1).astype(float), s.leer(a['samplers'][c['sampler']]['output']).astype(float)) for c in a['channels']} for a in s.j.get('animations', [])}
        s._geometria()

    def leer(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; t, n = TIPO[a['componentType']], CUANTOS[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); paso = v.get('byteStride', 0)
        if paso and paso != t().nbytes*n: x = np.lib.stride_tricks.as_strided(np.frombuffer(s.B, np.uint8, offset=o)[:], (a['count'], t().nbytes*n), (paso, 1)).copy().view(t)
        else: x = np.frombuffer(s.B, t, a['count']*n, o).reshape(a['count'], n)
        return x.astype(np.float32)/np.iinfo(t).max if a.get('normalized') else x

    def reposo(s):
        """Matrices de reposo sin las escalas: ahí se guardan los vértices (una pieza que en reposo mide cero no se puede guardar en ese lugar)."""
        M = np.tile(np.eye(4), (len(s.N), 1, 1))
        for i in s.orden:
            L = np.eye(4); L[:3, :3] = giro(s.R0[i]); L[:3, 3] = s.T0[i]; M[i] = M[s.padre[i]] @ L if s.padre[i] >= 0 else L
        return M

    def _geometria(s):
        """Todos los triángulos sueltos: lugar (n,3,3), normal, color por cara (n,4), huesos y pesos (n,3,4), y el nodo que manda en cada parte."""
        P, C, J, W, D = [], [], [], [], []; s.B0 = s.reposo()
        for i, q in enumerate(s.N):
            if 'mesh' not in q: continue
            sk = s.j['skins'][q['skin']] if 'skin' in q else None
            if sk: ib = s.leer(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.IB = dict(zip(sk['joints'], ib))
            for pr in s.j['meshes'][q['mesh']]['primitives']:
                a = pr['attributes']; p = s.leer(a['POSITION']).astype(float); ind = (s.leer(pr['indices']).reshape(-1) if 'indices' in pr else np.arange(len(p))).astype(int).reshape(-1, 3)
                mt = s.j['materials'][pr['material']] if 'material' in pr else {}; pb = mt.get('pbrMetallicRoughness', {}); base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3], float); em = np.array(mt.get('emissiveFactor', [0, 0, 0]), float)
                fu = mt.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1.0); c = s.leer(a['COLOR_0'])[:, :3].astype(float) if 'COLOR_0' in a else np.ones((len(p), 3))
                if em.max()*fu > .5 or (em.max() > 0 and base.max() < .2): col = np.tile(srgb(np.clip(em*max(1.0, min(fu, 4)*.35), 0, 1)), (len(p), 1)); al = min(.54, .4*max(.55, fu))
                elif em.max() > 0: col = np.clip(srgb(np.clip(np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)*base + em*fu*.5, 0, 1)), 0, 1); al = 1.0          # brilla apenas (un ojo): color propio con esa luz ya sumada
                else: col = np.clip(c*srgb(base), 0, 1); al = .8 if pb.get('metallicFactor', 1.0) > .2 else 1.0
                if sk: jj = np.asarray(sk['joints'])[s.leer(a['JOINTS_0']).astype(int)]; w = s.leer(a['WEIGHTS_0']).astype(float)
                else: jj = np.zeros((len(p), 4), int); jj[:, 0] = i; w = np.zeros((len(p), 4)); w[:, 0] = 1; p = p @ s.B0[i][:3, :3].T + s.B0[i][:3, 3]
                w = w/np.maximum(w.sum(1, keepdims=True), 1e-9); jj = np.where(w > 0, jj, jj[:, :1]); P.append(p[ind]); C.append(np.concatenate([col[ind].mean(1), np.full((len(ind), 1), al)], 1)); J.append(jj[ind]); W.append(w[ind])
        if s.aclara:
            for c in C: m = (c[:, :3].max(1) < s.aclara[0]) & (c[:, 3] > .55); c[m, :3] = np.minimum(c[m, :3]*s.aclara[1] + .02, 1)
        if not hasattr(s, 'IB'): s.IB = {i: np.linalg.inv(s.B0[i]) for i in range(len(s.N))}
        s.P, s.C, s.J, s.W = (np.concatenate(q) for q in (P, C, J, W))
        ar = np.linalg.norm(np.cross(s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]), axis=1); ok = ar > 1e-10; s.P, s.C, s.J, s.W = (q[ok] for q in (s.P, s.C, s.J, s.W))
        # partes sueltas: triángulos que comparten puntos y el mismo hueso (en los rígidos) o la misma piel; manda el hueso que más pesa
        v = np.unique(np.concatenate([np.round(s.P.reshape(-1, 3)*2e4), s.C[:, 3:].repeat(3, 0)*0], 1), axis=0, return_inverse=True)[1].reshape(-1); f = v.reshape(-1, 3); n = v.max() + 1
        g = coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)); parte = connected_components(g, directed=False)[1][f[:, 0]]
        H = np.zeros((parte.max() + 1, len(s.N))); np.add.at(H, (np.repeat(parte, 12), s.J.reshape(-1)), s.W.reshape(-1)); s.parte = parte; s.manda = H.argmax(1)[parte]
        s.fx = np.array([calza(n, s.es_efecto) for n in s.nombre]); s.es_fx = s.fx[s.manda]

    # -------------------------------------------------------------------------- posar
    def pose(s, clip, t):
        """Matrices de todos los nodos en el segundo t."""
        T, R, S = s.T0.copy(), s.R0.copy(), s.S0.copy()
        for (i, k), (x, y) in s.clips[clip].items():
            j = int(np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 1)); j1 = min(j + 1, len(x) - 1); f = 0 if j1 == j else np.clip((t - x[j])/(x[j1] - x[j]), 0, 1); a, b = y[j], y[j1]
            if k == 'rotation' and a @ b < 0: b = -b
            v = a + (b - a)*f; (T if k == 'translation' else S if k == 'scale' else R)[i] = v
        G = giro(R)*S[:, None, :]; M = np.tile(np.eye(4), (len(s.N), 1, 1))
        for i in s.orden:
            L = np.eye(4); L[:3, :3] = G[i]; L[:3, 3] = T[i]; M[i] = M[s.padre[i]] @ L if s.padre[i] >= 0 else L
        return M

    def dura(s, clip): return max(float(x[-1]) for x, _ in s.clips[clip].values())

    def piel(s, M, cual):
        """Los triángulos `cual` con las matrices M."""
        K = np.zeros((len(s.N), 3, 4))
        for i, ib in s.IB.items(): K[i] = (M[i] @ ib)[:3]
        p = np.concatenate([s.P[cual], np.ones((*s.P[cual].shape[:2], 1))], 2); return np.einsum('ntk,ntkab,ntb->nta', s.W[cual], K[s.J[cual]], p)

    def se_ven(s, clips, cada=.35, lados=26, W=440):
        """Qué caras del cuerpo asoman alguna vez, desde algún lado (aligerar.py)."""
        k = np.where(~s.es_fx)[0]; V = np.zeros(len(k), np.uint8); L = aligerar._lib(); D = aligerar.lados(lados); g = 0
        for c in clips:
            d = s.dura(c)
            for t in np.linspace(0, d, max(2, int(round(d/cada)) + 1)):
                T = s.piel(s.pose(c, t), k); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ve = ar > 1e-8
                if not ve.any(): continue
                q = np.ascontiguousarray(T[ve].astype(np.float32)); ce = ((q.min((0, 1)) + q.max((0, 1)))/2).astype(np.float32); e = float(np.linalg.norm(q - ce, axis=2).max())*1.02; u = V[ve].copy(); g += 1; a = g*.7
                R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); d_ = np.ascontiguousarray((D.reshape(-1, 3) @ R.T).reshape(-1, 9).astype(np.float32)); L.mirar(len(q), q.ctypes.data, len(d_), d_.ctypes.data, ce.ctypes.data, e, W, u.ctypes.data); V[ve] = u
        r = np.ones(len(s.P), bool); r[k] = V > 0; return r

    # -------------------------------------------------------------------------- aligerar
    def aligera(s, cual, total, peso, tono=40, poda=0.0):
        """Los triángulos `cual` reducidos a unos `total`. peso: {nombre de hueso (con *): cuánto cuidarlo; 0 = no va}. poda: borra las partes más chicas que eso (bloques, por su peso)."""
        w = np.ones(len(s.N))
        for n, x in peso.items():
            for i, q in enumerate(s.nombre):
                if fnmatch.fnmatchcase(q, n): w[i] = x
        k = cual[w[s.manda[cual]] > 0]; P, C, pa, W_ = s.P[k], np.round(s.C[k]*255), s.parte[k], w[s.manda[k]]
        if poda:
            for q in np.unique(pa):
                m = pa == q
                if np.ptp(P[m].reshape(-1, 3), axis=0).max()*W_[m][0] < poda: W_[m] = 0
            m = W_ > 0; k, P, C, pa, W_ = k[m], P[m], C[m], pa[m], W_[m]
        if len(k) <= total: n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); return P, n/np.linalg.norm(n, axis=1)[:, None], C, s.J[k], s.W[k]
        ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); zona = np.zeros(len(k), int); z = 0
        for q in np.unique(pa):                                                       # zonas de color parecido dentro de cada parte
            m = np.where(pa == q)[0]; falta = m[np.argsort(-ar[m])]
            while len(falta): c = C[falta[0]]; d = np.abs(C[falta] - c).max(1) < tono; d &= C[falta][:, 3] == c[3]; zona[falta[d]] = z; z += 1; falta = falta[~d]
        v = P.reshape(-1, 3); clave = np.concatenate([np.round(v*1e4), np.repeat(zona, 3)[:, None]], 1); _, de, f = np.unique(clave, axis=0, return_index=True, return_inverse=True); f = f.reshape(-1, 3); X = v[de]
        orden = np.argsort(pa, kind='stable'); corte = np.where(np.diff(pa[orden], prepend=-1, append=-2))[0]; G = []
        for a, b in zip(corte[:-1], corte[1:]):
            t = f[orden[a:b]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            if len(t): u, ii = np.unique(t, return_inverse=True); x = X[u]; G.append((u, ii.astype(np.uint32).reshape(-1), np.ascontiguousarray(((x - x.mean(0))*W_[orden[a]]).astype(np.float32))))
        def con(e):
            R = []
            for u, ii, x in G: sal = np.zeros(len(ii), np.uint32); n = simplifica.simplify(sal, ii, x, target_error=float(e)); R.append(u[sal[:n]].reshape(-1, 3))
            return np.concatenate(R)
        a, b = 1e-5, .3
        for _ in range(15):
            e = math.sqrt(a*b)
            if len(con(e)) > total: a = e
            else: b = e
        t = con(b); Q = X[t]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); la = np.linalg.norm(n, axis=1); ok = la > 1e-10; t, Q, n, la = t[ok], Q[ok], n[ok]/la[ok, None], la[ok]; zt = zona[de[t[:, 0]]//3]; ce = P.mean(1); no = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])/np.maximum(ar, 1e-12)[:, None]; c2 = np.zeros((len(t), 4)); cm = Q.mean(1)
        for q in np.unique(zt):                                                       # color: el promedio de las caras viejas de su zona que tenía cerca
            m, o = np.where(zt == q)[0], np.where(zona == q)[0]; nk = min(16, len(o)); d, i = cKDTree(ce[o]).query(cm[m], nk); d, i = d.reshape(len(m), nk), i.reshape(len(m), nk); o_ = o[i]
            w_ = np.exp(-d**2/(la[m]*.5 + 1e-7)[:, None])*np.clip((n[m][:, None]*no[o_]).sum(-1) + .3, .02, None)*ar[o_] + 1e-14; c2[m] = (w_[..., None]*C[o_]).sum(1)/w_.sum(1)[:, None]; c2[m, 3] = C[o[0], 3]
        r = de[t]; return Q, n, np.round(c2), s.J[k][r//3, r % 3], s.W[k][r//3, r % 3]

    # -------------------------------------------------------------------------- animaciones
    @staticmethod
    def rala(x, y, tol):
        """Los cuadros que hacen falta para no apartarse de `tol` uniendo con rectas."""
        if np.abs(y - y[0]).max() < tol*.5: return np.array([0])
        q = [0, len(x) - 1]; pila = [(0, len(x) - 1)]
        while pila:
            a, b = pila.pop()
            if b - a < 2: continue
            f = ((x[a + 1:b] - x[a])/(x[b] - x[a]))[:, None]; e = np.abs(y[a + 1:b] - (y[a] + (y[b] - y[a])*f)).max(1); j = int(e.argmax())
            if e[j] > tol: j += a + 1; q.append(j); pila += [(a, j), (j, b)]
        return np.array(sorted(q))

    def escribir(s, ruta, clips={}, copias={}, quita=(), solo=None, fuera=(), niveles=None, entera=(40000, {}, 30), efectos=(20000, {}, 46), guarda=(), error=.0035, error_fx=.010, flojos={}, estiran=(), ver=True, cambia=None):
        """clips: nombres nuevos. copias: {nombre: clip} para los que le faltan y hacen otro parecido. quita: clips que no van. fuera: piezas que no van, con lo que cuelga de ellas. entera / efectos: (triángulos, {pieza: peso}, tono). niveles: [(malla, triángulos, {pieza: peso}, tono, poda)].
        guarda: huesos que quedan aunque no muevan nada. error, error_fx: cuánto se puede apartar un punto al ralear las animaciones (bloques): un dedo aguanta más grados que el torso; flojos = {pieza: error} para la tela y las antenas.
        estiran: piezas que el juego corre hasta el blanco (`estira` en la tabla): llevan siempre su pista de lugar, porque el juego la lee y la cambia en cada cuadro.
        cambia(clip, pistas) puede retocar las pistas de un clip."""
        for n, c in copias.items(): s.clips[n] = s.clips[c]
        van = [c for c in s.clips if c not in quita and (solo is None or c in solo)]; no = np.zeros(len(s.N), bool)
        for i in s.orden: no[i] = calza(s.nombre[i], fuera) or (s.padre[i] >= 0 and no[s.padre[i]])
        if cambia:
            for c in van: cambia(c, s.clips[c])
        # lo que nunca se muestra en los clips que van
        alto = np.zeros(len(s.N))
        for c in van:
            D = s.clips[c]; E = np.array([np.abs(D[(i, 'scale')][1]).max() if (i, 'scale') in D else np.abs(s.S0[i]).max() for i in range(len(s.N))]); T = np.zeros(len(s.N))
            for i in s.orden: T[i] = E[i]*(T[s.padre[i]] if s.padre[i] >= 0 else 1)
            alto = np.maximum(alto, T)
        vive = ~no & (alto > .02); cual = np.where(vive[s.manda])[0]; n0 = len(s.P)
        if ver: ve = s.se_ven(van); cual = cual[ve[cual]]
        cu, fx = cual[~s.es_fx[cual]], cual[s.es_fx[cual]]; M = [('Piel', *s.aligera(cu, *entera))]
        for nom, tot, pe, *mas in niveles or []: M.append((nom, *s.aligera(cu, tot, pe, *mas)))
        if len(fx): M.append(('PielEfectos', *s.aligera(fx, *efectos)))
        usa = np.zeros(len(s.N), bool)
        for _, p, n, c, j, w in M: usa[np.unique(j[w > 0])] = True
        for i in range(len(s.N)): usa[i] |= s.nombre[i] in SIEMPRE or calza(s.nombre[i], guarda)
        for i in s.orden[::-1]:
            if usa[i] and s.padre[i] >= 0: usa[s.padre[i]] = True
        H = [i for i in s.orden if usa[i] and 'mesh' not in s.N[i] or usa[i]]; ix = {i: k for k, i in enumerate(H)}; raiz = H[0]
        buf = bytearray(); bv, ac = [], []
        def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
            while len(buf) % 4: buf.append(0)
            a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
            ac.append(d); return len(ac) - 1
        lleva = [i for i in H if calza(s.nombre[i], estiran)]; T0 = s.T0.copy(); T0[lleva] += (0, 0, .004)          # corrido del reposo: Godot borra las pistas que son iguales a él
        for c in van:
            for i in lleva: s.clips[c].setdefault((i, 'translation'), (np.zeros(1), s.T0[i][None].copy()))
        nodos = []
        for i in H:
            d = dict(name=s.nombre[i], translation=[float(x) for x in T0[i]]); hijos = [ix[h] for h in s.N[i].get('children', []) if h in ix]
            if hijos: d['children'] = hijos
            if np.abs(s.R0[i] - [0, 0, 0, 1]).max() > 1e-7: d['rotation'] = [float(x) for x in s.R0[i]]
            if np.abs(s.S0[i] - 1).max() > 1e-7: d['scale'] = [float(x) for x in s.S0[i]]
            nodos.append(d)
        mallas = []; cuenta = {}
        for nom, p, n, c, j, w in M:
            jj = np.vectorize(lambda q: ix.get(q, 0))(np.where(w > 0, j, j[:, :, :1])).reshape(-1, 4); ww = np.round(w.reshape(-1, 4)*255).astype(int); k = ww.argmax(1); ww[np.arange(len(ww)), k] += 255 - ww.sum(1); jj = np.where(ww > 0, jj, 0); T_ = np.uint8 if len(H) <= 256 else np.uint16
            V = np.concatenate([p.reshape(-1, 3).astype(np.float32).view(np.uint32), np.repeat(np.round(n*127).astype(int), 3, 0), np.repeat(c.astype(int), 3, 0), jj, ww], 1); _, de, inv = np.unique(V, axis=0, return_index=True, return_inverse=True)          # las esquinas iguales se comparten
            at = dict(POSITION=dato(p.reshape(-1, 3)[de].astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.repeat(n, 3, 0)[de].astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(np.repeat(c, 3, 0)[de].astype(np.uint8), 'VEC4', 5121, 34962, norm=True),
                      JOINTS_0=dato(jj[de].astype(T_), 'VEC4', 5121 if T_ is np.uint8 else 5123, 34962), WEIGHTS_0=dato(ww[de].astype(np.uint8), 'VEC4', 5121, 34962, norm=True))
            corto = len(de) < 65536; nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=dato(inv.reshape(-1).astype(np.uint16 if corto else np.uint32), 'SCALAR', 5123 if corto else 5125, 34963), material=0)])); cuenta[nom] = len(p)
        largo = np.full(len(s.N), .03)                                                  # hasta dónde llega lo que mueve cada hueso
        for i in H:
            q = ((s.J[cual] == i) & (s.W[cual] > .1)).any(2)
            if q.any(): largo[i] = max(largo[i], float(np.linalg.norm(s.P[cual][q] - np.linalg.inv(s.IB[i])[:3, 3], axis=1).max()))
        for i in s.orden[::-1]:
            if i in ix and s.padre[i] >= 0: largo[s.padre[i]] = max(largo[s.padre[i]], largo[i] + float(np.linalg.norm(s.T0[i])))
        ib = np.array([s.IB.get(i, np.linalg.inv(s.B0[i])).T for i in H], np.float32); skins = [dict(joints=list(range(len(H))), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=0)]; anims = []; cl = 0; tiempos = {}
        for c in van:
            ch, sa = [], []
            for (i, k), (x, y) in s.clips[c].items():
                if i not in ix: continue
                y = y.copy(); f_ = s.fx[i]; e_ = next((v for n, v in flojos.items() if fnmatch.fnmatchcase(s.nombre[i], n)), error_fx if f_ else error); tol = {'rotation': min(.06, e_/largo[i]*.5), 'translation': e_, 'scale': min(.08, e_/largo[i])}[k]; rep = {'translation': T0, 'rotation': s.R0, 'scale': s.S0}[k][i]
                if k == 'rotation':
                    for a in range(1, len(y)):
                        if y[a] @ y[a - 1] < 0: y[a] = -y[a]
                if f_ and k != 'scale' and (i, 'scale') in s.clips[c] and len(y) > 1:          # mientras no se ve, espera donde va a aparecer: el juego no lo dibuja viajando
                    xs, ys = s.clips[c][(i, 'scale')]; g = np.interp(x, xs, np.abs(ys).max(1)) > .02; v = np.where(g)[0]
                    if len(v):
                        sig = np.searchsorted(v, np.arange(len(x))); y = np.where(g[:, None], y, y[v[np.minimum(sig, len(v) - 1)]])
                if min(np.abs(y - rep).max(), np.abs(y + rep).max() if k == 'rotation' else 9) < tol*.25 and not (k == 'translation' and i in lleva): continue
                q = s.rala(x, y, tol); kx, ky = x[q].astype(np.float32), y[q].astype(np.float32); cl += len(q); h = kx.tobytes()
                if h not in tiempos: tiempos[h] = dato(kx, 'SCALAR', 5126, mm=True)
                sa.append(dict(input=tiempos[h], output=dato(ky, 'VEC4' if k == 'rotation' else 'VEC3', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[i], path=k)))
            d = np.float32(s.dura(c)); h = np.array([0, d], np.float32).tobytes()                 # que el clip dure lo mismo aunque nada llegue al final
            if h not in tiempos: tiempos[h] = dato(np.array([0, d], np.float32), 'SCALAR', 5126, mm=True)
            if not any(q['target']['node'] == ix[raiz] and q['target']['path'] == 'scale' for q in ch): sa.append(dict(input=tiempos[h], output=dato(np.tile(s.S0[raiz], (2, 1)).astype(np.float32), 'VEC3', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[raiz], path='scale')))
            anims.append(dict(name=clips.get(c, c), channels=ch, samplers=sa))
        while len(buf) % 4: buf.append(0)
        g = dict(asset=dict(version='2.0', generator='diseno_al_juego.py'), scene=0, scenes=[dict(nodes=[0] + list(range(len(H), len(nodos))))], nodes=nodos, meshes=mallas, materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0.0, roughnessFactor=.8))], skins=skins, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))], animations=anims)
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); ruta = ruta if os.path.isabs(ruta) else os.path.join(RAIZ, ruta); os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        s.quedan = [s.nombre[i] for i in H]; return dict(huesos=len(H), triangulos=cuenta, de=n0, clips=len(anims), claves=cl, MB=round(os.path.getsize(ruta)/1e6, 1))


# ------------------------------------------------------------------------------ la tabla de ataques y los sonidos, iguales para todos los que entran por acá
def de_tabla(q, golpes, *, z, de, hasta, peso, corta, **k):
    """Un ataque con lo que ya decía la tabla del diseño (nombre, espera, desde qué vida, cómo se esquiva y cuánto queda abierto después). El aviso, si no se dice, es el del clip."""
    from ataques_monstruos import ataque
    fin = golpes[-1]['t']; e = q['esquiva'][0].upper() + q['esquiva'][1:] + '.'
    if q['abre'] and 'abierto' not in k: k['abierto'] = [round(fin + .35, 2), round(min(corta, fin + .35 + q['abre']), 2)]
    return ataque(q['clip'], q['nombre'], golpes, z=z, de=de, hasta=hasta, peso=peso, espera=k.pop('espera', q['espera']), aviso=k.pop('aviso', golpes[0]['t']), corta=corta, esquiva=e, vida=q['vida'], **k)

def estados(q):
    """Los estados de la tabla del diseño como los pide ataques_monstruos.g. extra = veces su ataque que quita en total el veneno o el fuego."""
    return [(e['estado'], {'empujado': .3, 'atraido': .35}.get(e['estado'], e['dura']), q['extra'] if e['estado'] in ('quemado', 'veneno') else e['valor']) for e in q['estados']]

def en(x, z, Z, e): return [round(x*e, 2), round((z - Z)*e, 2)]          # un círculo medido desde donde apuntó


def tabla(M, nombres={}, fuera=(), cadera=None, con_efectos=None):
    """Escribe juego/datos/ataques_<id>.json con ataques_monstruos.arma (que revisa que todo se pueda esquivar) y le agrega a cada golpe `s`: los segundos entre que fija el lugar y que pega.
    nombres: clips que cambian de nombre. fuera: clips que no van. cadera: qué pieza hace de cadera si el modelo no tiene una.
    con_efectos: los clips que muestran efectos, si sus piezas no se llaman Fx."""
    import ataques_monstruos as AM
    if cadera:
        class G(AM.Glb):
            def mundo(s, clip, pieza, t): return super().mundo(clip, cadera if pieza == 'Cadera' else pieza, t)
        viejo, AM.Glb = AM.Glb, G
    if callable(M['rival']):                                                         # el rival del diseño no es un .glb: una función segundo -> (lugar de la cadera, giro)
        real, f_ = AM.Glb, M['rival']; M = dict(M, rival='rival')
        class R:
            def mundo(s, clip, pieza, t): p, q = f_(clip, t); W = np.eye(4); W[:3, :3] = giro(q); W[:3, 3] = p; return W
        AM.Glb = lambda ruta: R() if ruta == 'rival' else real(ruta)
    AM._ATAQUES = {M['id']: [a['clip'] for a in M['ataques'].values()]}; J = AM.arma(M); no = {c.replace('_loop', '') for c in fuera}; nom = {k.replace('_loop', ''): v.replace('_loop', '') for k, v in nombres.items()}
    if cadera: AM.Glb = viejo
    if M['rival'] == 'rival': AM.Glb = real
    J['con_efectos'] = sorted({nom.get(c, c) for c in J['con_efectos'] if c not in no})
    if con_efectos is not None: J['con_efectos'] = sorted(con_efectos)
    for a in J['ataques'].values():
        rel = AM.Reloj([tuple(q) for q in a['ritmos']]); f = -1
        for i, q in enumerate(a['golpes']):
            if f + 1 < len(a['fijas']) and a['fijas'][f + 1]['golpe'] == i: f += 1
            q['s'] = round(rel.real(q['t']) - rel.real(a['fijas'][f]['t']), 2)
    r = os.path.join(RAIZ, f"juego/datos/ataques_{M['id']}.json"); json.dump({M['id']: J}, open(r, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(os.path.relpath(r, RAIZ), J['ficha']); return J


def sonidos(quien, llama, duras, gestos, sueltos, corta={}, otros={}, tope=2.6):
    """Los sonidos del juego, desde el cero de cada clip y a la velocidad del juego: <quien>_<ataque>.ogg, _gesto_<clip>, _te_vio, _victoria, _muere y los sueltos.
    llama(p, clip): pone los del clip con p(sonido, segundo, volumen, lado, eco). duras: {clip: segundos}. corta: {clip: desde qué segundo sonaba el golpe al rival}. otros: {nombre: (clip, hasta, dB)}. sueltos: {nombre: (onda, dB)}."""
    from sinte import SR, guardar
    from ataques_monstruos import Reloj
    J = json.load(open(os.path.join(RAIZ, f'juego/datos/ataques_{quien}.json'), encoding='utf-8'))[quien]; X = {}
    def pista(clip, rel, hasta, no=99.0):
        y = np.zeros(int((rel.real(hasta) + .5)*SR))
        def p(x, t, v=.5, pan=0.0, eco=.18):
            if t > hasta or t >= no: return
            i = int(rel.real(max(0.0, t))*SR); x = np.asarray(x, float)*v; x = x[:max(0, len(y) - i)]; y[i:i + len(x)] += x
        llama(p, clip); k = int(.4*SR); y[-k:] *= np.linspace(1, 0, k)**1.5; return y*min(.85/max(np.abs(y).max(), 1e-6), tope)
    for n, a in J['ataques'].items(): X[n] = (pista(a['clip'], Reloj([tuple(q) for q in a['ritmos']]), a['corta'], corta.get(a['clip'], 99.0)), -10)
    R1 = Reloj([(0.0, 1.0)])
    for c in gestos: X['gesto_' + c.lower()] = (pista(c, R1, duras[c]), -15)
    for n, (c, hasta, db) in otros.items(): X[n] = (pista(c, R1, hasta), db)
    X.update(sueltos); d_ = os.path.join(RAIZ, 'juego/audio/efectos'); ind = os.path.join(d_, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n, (x, db) in X.items():
        x = np.asarray(x, float); guardar(x, os.path.join(d_, f'{quien}_{n}.ogg')); d['volumen_db'][f'{quien}_{n}'] = db; r = float(np.sqrt((x**2).mean())); assert r > 1e-4, f'{n} salió mudo'
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1)); print(len(X), 'sonidos de', quien)
