"""gato.py: el Maine Coon del juego, leído de su propio .glb (malla con piel) y parado en el primer cuadro de una animación, para comparar tamaños."""
import json, os, struct, sys
import numpy as np
ROPA = ('cuerpo_0', 'armadura_0', 'pantalones_0', 'zapatos_0', 'casco_0', 'arma_0')
def gato(ruta, clip='Idle_loop', t=0.0, solo=ROPA):
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); sz = np.dtype(T).itemsize; st = v.get('byteStride') or k*sz
        q = np.lib.stride_tricks.as_strided(np.frombuffer(B, np.uint8, offset=o, count=st*(a['count'] - 1) + k*sz), (a['count'], k*sz), (st, 1)).copy().view(T).reshape(a['count'], k)
        return q.astype(np.float32)/{np.uint8: 255, np.uint16: 65535, np.int8: 127, np.int16: 32767}[T] if a.get('normalized') else q
    N = j['nodes']; tr = [[np.array(x.get('translation', (0, 0, 0)), float), np.array(x.get('rotation', (0, 0, 0, 1)), float), np.array(x.get('scale', (1, 1, 1)), float)] for x in N]; A = next((a for a in j.get('animations', []) if a['name'] == clip), j['animations'][0])
    for c in A['channels']:
        s = A['samplers'][c['sampler']]; ti, va = acc(s['input'])[:, 0], acc(s['output']); i = min(len(ti) - 1, int(np.searchsorted(ti, t))); k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(c['target']['path'])
        if k is not None: tr[c['target']['node']][k] = va[i].astype(float)
    def M(p, q, s): x, y, z, w = q/np.linalg.norm(q); R = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]]); m = np.eye(4); m[:3, :3] = R*s; m[:3, 3] = p; return m
    G = [None]*len(N)
    def baja(i, P): G[i] = P @ (np.array(N[i]['matrix']).reshape(4, 4).T if 'matrix' in N[i] else M(*tr[i])); [baja(h, G[i]) for h in N[i].get('children', ())]
    [baja(i, np.eye(4)) for i in j['scenes'][j.get('scene', 0)]['nodes']]; T, C, E, ME = [], [], [], []; nombres = []
    for i, x in enumerate(N):
        if 'mesh' not in x: continue
        nm = j['meshes'][x['mesh']].get('name', x.get('name', '')); nombres.append(nm)
        if solo and nm not in solo: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']; P = acc(a['POSITION']).astype(float); P = np.c_[P, np.ones(len(P))]
            if 'skin' in x: sk = j['skins'][x['skin']]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = np.array([G[q] @ IB[k] for k, q in enumerate(sk['joints'])]); ju, we = acc(a['JOINTS_0']).astype(int), acc(a['WEIGHTS_0']).astype(float); we = we/np.maximum(1e-9, we.sum(1, keepdims=True)); W = sum((J[ju[:, k]] @ P[:, :, None])[:, :3, 0]*we[:, k:k + 1] for k in range(4))
            else: W = (P @ G[i].T)[:, :3]
            I = acc(p['indices']).reshape(-1, 3).astype(int) if 'indices' in p else np.arange(len(P)).reshape(-1, 3); c = acc(a['COLOR_0']).astype(np.float32) if 'COLOR_0' in a else np.ones((len(P), 4), np.float32); c = c/255 if c.max() > 1.5 else c; T.append(W[I]); C.append(c[I].mean(1)); 
    T, C = np.concatenate(T).astype(np.float32), np.concatenate(C); return T, C, nombres
def para_foto(ruta, **k):
    """Como los lee foto.py. El alfa dice de qué es cada cara: 1 = pelo, 0,8 = metal, menos de 0,55 = brilla."""
    T, C, _ = gato(ruta, **k); a = C[:, 3]; c = np.where(C[:, :3] <= .04045, C[:, :3]/12.92, ((C[:, :3] + .055)/1.055)**2.4); br = (a < .55)[:, None]; return T, np.where(br, c*.17, c*.62).astype(np.float32), np.where(br, c*(a[:, None]/.4), 0).astype(np.float32), ((a < .9) & (a >= .55)).astype(np.float32)
RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'arte3d', 'vivos', 'gato_maine_coon', 'modelo.glb')
if __name__ == '__main__': T, C, n = gato(RUTA); T1 = gato(RUTA, solo=('cuerpo_0',))[0]; print(len(T), T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0), 'cuerpo', T1.reshape(-1, 3).max(0))
