"""vecino.py: el Maine Coon del juego con sus ojos puestos. Los ojos viven aparte (ojos.glb), así que se les pasa la misma postura, hueso por hueso, por nombre."""
import json, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'golden_retriever_boceto'))
import gato as G
DIR = os.path.dirname(G.RUTA)
def lee(r):
    b = open(r, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; sz = np.dtype(T).itemsize; st = v.get('byteStride', k*sz); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        q = np.lib.stride_tricks.as_strided(np.frombuffer(B, np.uint8, offset=o, count=st*(a['count'] - 1) + k*sz), (a['count'], k*sz), (st, 1)).copy().view(T).reshape(a['count'], k); return q.astype(np.float32)/{np.uint8: 255, np.uint16: 65535, np.int8: 127, np.int16: 32767}[T] if a.get('normalized') else q
    return j, acc
def mundo(j, acc, clip, t):
    N = j['nodes']; tr = [[np.array(x.get('translation', (0, 0, 0)), float), np.array(x.get('rotation', (0, 0, 0, 1)), float), np.array(x.get('scale', (1, 1, 1)), float)] for x in N]; A = next((a for a in j.get('animations', []) if a['name'] == clip), None) or (j.get('animations') or [None])[0]
    for c in (A['channels'] if A else ()):
        s = A['samplers'][c['sampler']]; ti, va = acc(s['input'])[:, 0], acc(s['output']); i = min(len(ti) - 1, int(np.searchsorted(ti, t))); k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(c['target']['path'])
        if k is not None: tr[c['target']['node']][k] = va[i].astype(float)
    def M(p, q, s): x, y, z, w = q/np.linalg.norm(q); m = np.eye(4); m[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*s; m[:3, 3] = p; return m
    W = {}
    def baja(i, P): W[N[i].get('name', i)] = q = P @ (np.array(N[i]['matrix']).reshape(4, 4).T if 'matrix' in N[i] else M(*tr[i])); [baja(h, q) for h in N[i].get('children', ())]
    [baja(i, np.eye(4)) for i in j['scenes'][j.get('scene', 0)]['nodes']]; return W
def con_ojos(clip='Idle_loop', t=0.0, malla='ojos_siempre_0'):
    cuerpo = G.para_foto(G.RUTA, clip=clip, t=t); W = mundo(*lee(G.RUTA), clip, t); j, acc = lee(os.path.join(DIR, 'ojos.glb')); T, C = [], []
    for x in j['nodes']:
        if 'mesh' not in x or j['meshes'][x['mesh']].get('name') != malla: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']; P = acc(a['POSITION']).astype(float); P = np.c_[P, np.ones(len(P))]; sk = j['skins'][x['skin']]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = np.array([W[j['nodes'][q]['name']] @ IB[k] for k, q in enumerate(sk['joints'])]); ju, we = acc(a['JOINTS_0']).astype(int), acc(a['WEIGHTS_0']).astype(float); Q = np.einsum('nk,nkij,nj->ni', we, J[ju], P)[:, :3]; I = acc(p['indices']).reshape(-1, 3).astype(int) if 'indices' in p else np.arange(len(P)).reshape(-1, 3); c = acc(a['COLOR_0']).astype(np.float32); c = c/255 if c.max() > 1.5 else c; T.append(Q[I]); C.append(c[I].mean(1))
    T, C = np.concatenate(T).astype(np.float32), np.concatenate(C); a = C[:, 3]; c = np.where(C[:, :3] <= .04045, C[:, :3]/12.92, ((C[:, :3] + .055)/1.055)**2.4); br = (a < .55)[:, None]; o = (T, np.where(br, c*.17, c*.62).astype(np.float32), np.where(br, c*(a[:, None]/.4), 0).astype(np.float32), np.zeros(len(T), np.float32)); return tuple(np.concatenate([u, v]) for u, v in zip(cuerpo, o))
