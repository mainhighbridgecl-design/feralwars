"""Revisa un modelo de piel suave (.glb con esqueleto): si algo se mete bajo el piso, si los bucles cierran y si hay saltos bruscos entre cuadros.

Uso: python3 herramientas/revisa_suave.py modelo.glb [clip,clip]
"""
import json, struct, sys
import numpy as np

def leer(ruta):
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0); w = np.dtype(t).itemsize*k
        x = np.frombuffer(B, t, a['count']*k, o).reshape(-1, k) if s in (0, w) else np.stack([np.frombuffer(B, t, k, o + s*i) for i in range(a['count'])])
        x = x.astype(np.float64); return x/{'u1': 255., 'u2': 65535.}.get(t, 1.) if a.get('normalized') else x
    return j, acc
def mat(t, q, s):
    x, y, z, w = q; R = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]]); M = np.eye(4); M[:3, :3] = R*np.asarray(s); M[:3, 3] = t; return M
def revisa(ruta, solo=None, paso=2, partes=False):          # partes=True: además, lo más bajo de cada hueso en el último cuadro
    j, acc = leer(ruta); N = j['nodes']; madre = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; sk = j['skins'][0]; J = sk['joints']; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); nodo = next(n for n in N if 'mesh' in n and 'skin' in n and 'Baja' not in n.get('name', '')); P, JO, WE = [], [], []
    for p in j['meshes'][nodo['mesh']]['primitives']: a = p['attributes']; P.append(acc(a['POSITION'])); JO.append(acc(a['JOINTS_0']).astype(int)); WE.append(acc(a['WEIGHTS_0']))
    P = np.concatenate(P); JO = np.concatenate(JO); WE = np.concatenate(WE); PH = np.concatenate([P, np.ones((len(P), 1))], 1); orden = []; [orden.append(i) for i in range(len(N))]; sale = []
    for an in j['animations']:
        if solo and an['name'] not in solo: continue
        cu = {}; T = 0
        for c in an['channels']: s = an['samplers'][c['sampler']]; t = acc(s['input'])[:, 0]; cu.setdefault(c['target']['node'], {})[c['target']['path']] = (t, acc(s['output'])); T = max(T, t[-1])
        n = int(round(T*30)) + 1; peor = (9, '', 0); tope = (0, '', 0); ult = None; prim = None
        for f in range(n):
            t = T if f == n - 1 else min(T, f/30); W = {}; L = {}
            def loc(i):
                q = N[i]; r = {'translation': q.get('translation', [0, 0, 0]), 'rotation': q.get('rotation', [0, 0, 0, 1]), 'scale': q.get('scale', [1, 1, 1])}
                for k, (tt, v) in cu.get(i, {}).items():
                    a = min(len(tt) - 1, int(np.searchsorted(tt, t + 1e-6))); b_ = max(0, a - 1); u = 0 if a == b_ else np.clip((t - tt[b_])/(tt[a] - tt[b_]), 0, 1); x, y = v[b_], v[a]
                    if k == 'rotation' and np.dot(x, y) < 0: y = -y
                    r[k] = x + (y - x)*u
                r['rotation'] = np.asarray(r['rotation'])/np.linalg.norm(r['rotation']); return r
            def mundo(i):
                if i not in W: L[i] = loc(i); m = mat(L[i]['translation'], L[i]['rotation'], L[i]['scale']); W[i] = mundo(madre[i]) @ m if i in madre else m
                return W[i]
            G = np.array([mundo(i) for i in J])
            if ult is not None:
                for i in J:
                    d = 2*np.degrees(np.arccos(min(1, abs(float(np.dot(L[i]['rotation'], ult[i]['rotation']))))))
                    if d > tope[0] and 'Ala' not in N[i]['name'] and N[i]['name'] not in ('Prisma', 'Aro', 'Chispa'): tope = (d, N[i]['name'], t)
            ult = dict(L)
            if prim is None: prim = G.copy()
            if f % paso == 0 or f == n - 1:
                S = G @ IB; y = sum(np.einsum('ij,ij->i', S[JO[:, k], 1, :], PH)*WE[:, k] for k in range(4)); k = int(np.argmin(y))
                if y[k] < peor[0]: peor = (float(y[k]), N[J[JO[k, int(np.argmax(WE[k]))]]]['name'], t)
        if partes:
            q = JO[np.arange(len(JO)), np.argmax(WE, 1)]; print('   ', '  '.join(f"{N[J[k]]['name']} {y[q == k].min():+.3f}" for k in sorted(set(q), key=lambda k: y[q == k].min())[:14]))
        sale.append((an['name'], peor, tope, float(np.abs(G - prim).max()))); print(f"{an['name']:24s} más bajo {peor[0]:+.3f} {peor[1]:14s} a los {peor[2]:.2f}   giro por cuadro {tope[0]:5.1f}° {tope[1]:14s} a los {tope[2]:.2f}   principio y final {sale[-1][3]:.3f}", flush=True)
    return sale

if __name__ == '__main__': revisa(sys.argv[1], set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None, partes=len(sys.argv) > 3)
