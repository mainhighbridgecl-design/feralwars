"""Revisa las animaciones de un .glb por piezas sin abrir Godot, y avisa lo que a simple vista se escapa:

  calce     cuánto difieren el primer y el último cuadro de cada bucle (tiene que dar 0)
  empalme   de qué bucle sale y a cuál llega cada acción (Idle, Guardia, Flotar...), y cuánto le falta para calzar justo: si no da casi 0,
            pega un salto; dice qué pieza. Solo cuenta lo que se ve: las piezas escondidas (achicadas a casi nada) no molestan
  tirones   las piezas con el cambio de velocidad más brusco y en qué segundo (sirve para comparar entre acciones: una que se sale
            mucho del resto casi siempre es un giro que pasó por cero o una cola que se dio vuelta)
  pies      en las marchas, a qué velocidad va el pie apoyado (lo que tiene que avanzar el cuerpo) y cuánto patina

Uso: python3 herramientas/revisar_movimiento.py <modelo.glb> [--pies GarraD,GarraI] [--piso 0.02] [--sin Humo,Moneda] [Clip ...]
"""
import json, struct, sys
import numpy as np

def leer(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def ac(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(bi, dt, a['count']*t, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, t)
    return g, ac

def girar(q):
    """Cuaterniones (n, 4) -> matrices (n, 3, 3)."""
    q = q/np.linalg.norm(q, axis=1, keepdims=True); x, y, z, w = q.T
    return np.stack([1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w), 2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w), 2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)], 1).reshape(-1, 3, 3)

class Glb:
    def __init__(s, f):
        s.g, s.ac = leer(f); s.N = s.g['nodes']; s.nom = [n.get('name', str(i)) for i, n in enumerate(s.N)]; s.pa = {c: i for i, n in enumerate(s.N) for c in n.get('children', [])}; s.orden = []
        def baja(i):
            s.orden.append(i)
            for c in s.N[i].get('children', []): baja(c)
        for r in s.g['scenes'][s.g.get('scene', 0)]['nodes']: baja(r)
        s.clips = {a['name']: a for a in s.g['animations']}
    def mundo(s, nombre):
        """Segundos y, por nodo, origen y un punto a 5 cm (para notar también los giros): (k, nodos, 2, 3)."""
        a = s.clips[nombre]; T = {}; largo = max(range(len(a['samplers'])), key=lambda i: s.g['accessors'][a['samplers'][i]['input']]['count']); t = s.ac(a['samplers'][largo]['input'])[:, 0].astype(float); K = len(t)
        for c in a['channels']:
            sm = a['samplers'][c['sampler']]; v = s.ac(sm['output']).astype(float); u = s.ac(sm['input'])[:, 0]
            if len(u) != K: v = np.stack([np.interp(t, u, v[:, j]) for j in range(v.shape[1])], 1)
            T.setdefault(c['target']['node'], {})[c['target']['path']] = v
        M, P = {}, np.zeros((K, len(s.N), 2, 3)); uno = np.ones((K, 1))
        for i in s.orden:
            q, n = T.get(i, {}), s.N[i]; p = q.get('translation', uno*np.array(n.get('translation', [0, 0, 0.]))); r = girar(q.get('rotation', uno*np.array(n.get('rotation', [0, 0, 0, 1.])))); e = q.get('scale', uno*np.array(n.get('scale', [1, 1, 1.])))
            A = np.zeros((K, 4, 4)); A[:, :3, :3] = r*e[:, None, :]; A[:, :3, 3] = p; A[:, 3, 3] = 1; M[i] = M[s.pa[i]] @ A if i in s.pa else A; P[:, i, 0] = M[i][:, :3, 3]; P[:, i, 1] = M[i][:, :3, 3] + M[i][:, :3, :3] @ np.array([.05, .05, .05])
        return t, P

def revisar(f, pies=(), piso=.02, sin=(), solo=()):
    G = Glb(f); I = None; quieto = next((n for n in G.clips if n.replace('_loop', '') == 'Idle'), None); ve = [i for i in range(len(G.N)) if not G.nom[i].startswith(tuple(sin) or ('\0',))]
    if quieto: I = G.mundo(quieto)[1][0]
    bases = {n.replace('_loop', ''): G.mundo(n)[1][0] for n in G.clips if n.endswith('_loop')}; ve_ = lambda X: np.linalg.norm(X[:, 1] - X[:, 0], axis=-1) > .0017
    def cerca(X):
        L = []
        for b, Y in bases.items(): d = (np.linalg.norm(X - Y, axis=-1).max(-1)*(ve_(X) | ve_(Y)))[ve]; i = int(d.argmax()); L.append((float(np.minimum(d, .3).mean()), b, float(d[i]), G.nom[ve[i]]))
        return min(L)[1:]                                                                                              # la base es la que calza en más piezas; lo que sobra suele ser una chispa que quedó en el aire
    for n in solo or G.clips:
        t, P = G.mundo(n); dt = t[1] - t[0]; bu = n.endswith('_loop'); Q = np.concatenate([P, P[1:3]]) if bu else P; ac = np.linalg.norm(np.diff(Q, 2, axis=0), axis=-1).max(-1)/dt**2; L = sorted(((float(ac[:, i].max()), G.nom[i], float(t[min(len(t) - 1, int(ac[:, i].argmax()) + 1)])) for i in ve), reverse=True)[:3]; r = '%-18s %5.2f s ' % (n.replace('_loop', ''), t[-1])
        if bu: r += 'calce %.4f ' % np.linalg.norm(P[0] - P[-1], axis=-1).max()
        elif I is not None: (b0, d0, n0), (b1, d1, n1) = cerca(P[0]), cerca(P[-1]); r += '%s %.3f%s -> %s %.3f%s ' % (b0, d0, ' (%s)' % n0 if d0 > .01 else '', b1, d1, ' (%s)' % n1 if d1 > .01 else '')
        for p in pies if bu else ():
            X = P[:, G.nom.index(p), 0]; v = np.diff(X, axis=0)/dt; a = (X[:-1, 1] < piso) & (X[1:, 1] < piso)
            if a.sum() > 2: m = np.median(v[a][:, [0, 2]], axis=0); r += '%s %.2f m/s patina %.2f ' % (p, -m[1] if abs(m[1]) > abs(m[0]) else -m[0], np.percentile(np.linalg.norm(v[a][:, [0, 2]] - m, axis=1), 90))
        print(r + ' tirones: ' + ' '.join('%s@%.2f %.0f' % (b, c, a) for a, b, c in L) + ('  ¡NaN!' if np.isnan(P).any() else ''))

if __name__ == '__main__':
    ar = sys.argv[1:]; op = {}
    while any(a.startswith('--') for a in ar): i = next(i for i, a in enumerate(ar) if a.startswith('--')); op[ar[i][2:]] = ar[i + 1]; del ar[i:i + 2]
    revisar(ar[0], [q for q in op.get('pies', '').split(',') if q], float(op.get('piso', .02)), [q for q in op.get('sin', '').split(',') if q], ar[1:])
