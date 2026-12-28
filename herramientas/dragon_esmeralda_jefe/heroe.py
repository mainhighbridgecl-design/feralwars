"""El Maine Coon que juega Rober, sacado de su .glb con todas sus animaciones: gato(clip, segundo) -> vértices en su lugar."""
import json, struct, numpy as np
from forma import uni
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class Glb:
    def __init__(s, ruta):
        b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.nod = s.j['nodes']; s.padre = {h: i for i, q in enumerate(s.nod) for h in q.get('children', [])}; s.orden = []; pila = [i for i in range(len(s.nod)) if i not in s.padre]
        while pila: i = pila.pop(); s.orden.append(i); pila += s.nod[i].get('children', [])
        s.an = {a['name']: a for a in s.j.get('animations', [])}; s.cache = {}
    def ac(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); t = CT[a['componentType']]; k = NC[a['type']]; st = v.get('byteStride', 0) or k*t().itemsize
        x = np.frombuffer(s.b, t, a['count']*k, o).reshape(-1, k) if st == k*t().itemsize else np.stack([np.frombuffer(s.b, t, k, o + st*q) for q in range(a['count'])])
        if a.get('normalized'): x = x.astype(np.float32)/np.iinfo(t).max
        return x
    def pistas(s, n):
        if n not in s.cache: a = s.an[n]; s.cache[n] = [(c['target']['node'], c['target']['path'], s.ac(a['samplers'][c['sampler']]['input'])[:, 0], s.ac(a['samplers'][c['sampler']]['output']).astype(np.float32), a['samplers'][c['sampler']].get('interpolation', 'LINEAR')) for c in a['channels']]
        return s.cache[n]
    def dura(s, n): return max(p[2][-1] for p in s.pistas(n))
    def mundo(s, n, t):
        T = {i: np.array(q.get('translation', (0, 0, 0)), float) for i, q in enumerate(s.nod)}; R = {i: np.array(q.get('rotation', (0, 0, 0, 1)), float) for i, q in enumerate(s.nod)}; E = {i: np.array(q.get('scale', (1, 1, 1)), float) for i, q in enumerate(s.nod)}
        for nd, pa, ts, v, it in s.pistas(n):
            k = int(np.clip(np.searchsorted(ts, t) - 1, 0, max(0, len(ts) - 2))); u = 0 if len(ts) < 2 or it == 'STEP' else float(np.clip((t - ts[k])/max(1e-6, ts[k + 1] - ts[k]), 0, 1)); a = v[k]; b = v[min(k + 1, len(v) - 1)]
            if pa == 'rotation': b = -b if np.dot(a, b) < 0 else b; R[nd] = uni(a*(1 - u) + b*u)
            elif pa == 'translation': T[nd] = a*(1 - u) + b*u
            elif pa == 'scale': E[nd] = a*(1 - u) + b*u
        M = {}
        for i in s.orden: x, y, z, w = R[i]; m = np.eye(4); m[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)], [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)], [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])*E[i]; m[:3, 3] = T[i]; M[i] = M[s.padre[i]] @ m if i in s.padre else m
        return M
class Gato:
    def __init__(s, ruta=__import__('os').environ.get('MAINE_COON', __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/../../arte3d/vivos/gato_maine_coon/modelo.glb'), piezas=('cuerpo_0', 'armadura_0', 'pantalones_0', 'zapatos_0', 'casco_0', 'arma_0')):
        s.g = g = Glb(ruta); P, C, J, W, T = [], [], [], [], []; n = 0
        for i, q in enumerate(g.nod):
            if 'mesh' not in q or g.j['meshes'][q['mesh']]['name'] not in piezas: continue
            for pr in g.j['meshes'][q['mesh']]['primitives']:
                a = pr['attributes']; p = g.ac(a['POSITION']); P.append(p); C.append(g.ac(a['COLOR_0'])[:, :3] if 'COLOR_0' in a else np.ones((len(p), 3))); J.append(g.ac(a['JOINTS_0'])); W.append(g.ac(a['WEIGHTS_0']).astype(float)); T.append(g.ac(pr['indices']).reshape(-1, 3).astype(int) + n); n += len(p)
        s.sk = g.j['skins'][0]; s.ib = g.ac(s.sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.P = np.concatenate(P).astype(float); C = np.concatenate(C); C = C if C.max() <= 1.01 else C/255.; s.C = np.where(C <= .04045, C/12.92, ((C + .055)/1.055)**2.4); s.J = np.concatenate(J).astype(int); s.W = np.concatenate(W); s.W /= s.W.sum(1, keepdims=True); s.T = np.concatenate(T)
        s.grupo = dict(P=s.P, T=s.T, col=s.C[s.T].mean(1), br=np.zeros(len(s.T)), ex=np.zeros((len(s.P), 3)))
    def __call__(s, clip, t, R=np.eye(3), x=(0, 0, 0), e=1.0):
        M = s.g.mundo(clip, t); B = np.stack([M[j] for j in s.sk['joints']]) @ s.ib; H = np.concatenate([s.P, np.ones((len(s.P), 1))], 1); o = np.zeros((len(s.P), 3))
        for k in range(4): w = s.W[:, k]; q = w > 1e-4; o[q] += w[q, None]*np.einsum('nij,nj->ni', B[s.J[q, k]][:, :3], H[q])
        return o*e @ np.asarray(R).T + np.asarray(x, float)
