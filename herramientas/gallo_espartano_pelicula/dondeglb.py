"""dondeglb.py archivo.glb Clip t Nodo ... : posición y ejes en el mundo de esos nodos (metros)"""
import sys, json, struct, numpy as np
f = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', f[12:16])[0]; g = json.loads(f[20:20 + n]); b = f[20 + n + 8:]
def ac(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(b, np.float32, a['count']*c, o).reshape(-1, c)
an = next(a for a in g['animations'] if a['name'].replace('_loop', '') == sys.argv[2]); t = float(sys.argv[3]); N = [dict(t=np.array(q.get('translation', [0, 0, 0.])), r=np.array(q.get('rotation', [0, 0, 0, 1.])), s=np.array(q.get('scale', [1, 1, 1.]))) for q in g['nodes']]; pa = {c: i for i, q in enumerate(g['nodes']) for c in q.get('children', [])}
for c in an['channels']:
    s = an['samplers'][c['sampler']]; T = ac(s['input'])[:, 0]; V = ac(s['output']); k = {'translation': 't', 'rotation': 'r', 'scale': 's'}.get(c['target']['path'])
    if not k: continue
    i = np.searchsorted(T, t); i = min(max(i, 1), len(T) - 1) if len(T) > 1 else 0
    if len(T) == 1: v = V[0]
    else: u = np.clip((t - T[i - 1])/(T[i] - T[i - 1]), 0, 1); a_, b_ = V[i - 1], V[i]; b_ = -b_ if k == 'r' and a_ @ b_ < 0 else b_; v = a_*(1 - u) + b_*u
    N[c['target']['node']][k] = v/np.linalg.norm(v) if k == 'r' else v
def R(q): x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
def M(i): m = np.eye(4); m[:3, :3] = R(N[i]['r'])*N[i]['s']; m[:3, 3] = N[i]['t']; return (M(pa[i]) @ m) if i in pa else m
for q in sys.argv[4:]:
    for i, nd in enumerate(g['nodes']):
        if nd.get('name') == q: m = M(i); print('%-12s pos %s  x %s  y %s  z %s' % (q, np.round(m[:3, 3], 3), np.round(m[:3, 0], 2), np.round(m[:3, 1], 2), np.round(m[:3, 2], 2)))
