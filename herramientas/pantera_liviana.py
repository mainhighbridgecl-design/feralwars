"""Le saca al .glb de Nin lo que no se nota: claves de animación que una recta reemplaza sin apartarse (las mismas tolerancias que escribir_juego(ralear=)), y el movimiento de los efectos mientras no se ven.

    python3 herramientas/pantera_liviana.py entrada.glb salida.glb          no cambia la malla ni los nombres; dice cuánto se aparta como máximo
"""
import json, os, struct, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import _claves_utiles
TOL = dict(rotation=.004, translation=.0004, scale=.004); ANCHO = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def abre(ruta): b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def liviana(entra, sale, tol=TOL):
    g, bi = abre(entra); ac, bv = g['accessors'], g['bufferViews']; lee = lambda i: np.frombuffer(bi, np.float32, ac[i]['count']*ANCHO[ac[i]['type']], bv[ac[i]['bufferView']]['byteOffset'] + ac[i].get('byteOffset', 0)).reshape(ac[i]['count'], -1)
    buf = bytearray(); B, A = [], []; ya = {}
    def pone(crudo, d, objetivo=None):
        while len(buf) % 4: buf.append(0)
        B.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(crudo), **({'target': objetivo} if objetivo else {}))); buf.extend(crudo); A.append(dict(d, bufferView=len(B) - 1)); return len(A) - 1
    def copia(i):
        """Las mallas y el esqueleto pasan tal cual."""
        if i not in ya: d = dict(ac[i]); v = bv[d.pop('bufferView')]; d.pop('byteOffset', None); ya[i] = pone(bi[v['byteOffset']:v['byteOffset'] + v['byteLength']], d, v.get('target'))
        return ya[i]
    for m in g['meshes']:
        for p in m['primitives']: p['attributes'] = {k: copia(i) for k, i in p['attributes'].items()}; p['indices'] = copia(p['indices'])
    for s in g.get('skins', []): s['inverseBindMatrices'] = copia(s['inverseBindMatrices'])
    antes = quedan = 0
    for an in g.get('animations', []):
        T = {}; por = {}; CH, SA = [], []
        for c in an['channels']: por.setdefault(c['target']['node'], {})[c['target']['path']] = an['samplers'][c['sampler']]
        def tiempo(ts, q):
            x = ts[list(q)].astype(np.float32); k = x.tobytes()
            if k not in T: T[k] = pone(x.tobytes(), dict(componentType=5126, count=len(x), type='SCALAR', min=[float(x.min())], max=[float(x.max())]))
            return T[k]
        for n, ca in por.items():
            nodo = g['nodes'][n]; rep = dict(rotation=nodo.get('rotation', [0, 0, 0, 1]), translation=nodo.get('translation', [0, 0, 0]), scale=nodo.get('scale', [1, 1, 1])); V = {k: np.array(lee(s['output']), float) for k, s in ca.items()}; TS = {k: lee(s['input'])[:, 0] for k, s in ca.items()}
            if nodo['name'].startswith('Fx') and 'scale' in V:          # mientras no se ve, espera donde va a aparecer (o donde se apagó)
                ve = np.abs(V['scale']).max(1) > .012; ve[:-1] |= ve[1:].copy(); ve[1:] |= ve[:-1].copy(); de = np.where(ve)[0]
                for k in ('rotation', 'translation'):
                    if k in V and len(V[k]) == len(ve): V[k] = V[k][[int(i if ve[i] else de[min(np.searchsorted(de, i), len(de) - 1)]) for i in range(len(ve))]] if len(de) else np.tile(np.asarray(rep[k], float), (len(ve), 1))
            for k, X in V.items():
                antes += len(X); t = tol[k]*(.5 if k == 'rotation' else 1)
                if min(np.abs(X - rep[k]).max(), np.abs(X + rep[k]).max() if k == 'rotation' else 9) < t: continue
                q = (0,) if np.abs(X - X[0]).max() < t else _claves_utiles(X, t); X = X[list(q)].astype(np.float32); quedan += len(X); SA.append(dict(input=tiempo(TS[k], q), output=pone(X.tobytes(), dict(componentType=5126, count=len(X), type='VEC4' if k == 'rotation' else 'VEC3')), interpolation='LINEAR')); CH.append(dict(sampler=len(SA) - 1, target=dict(node=n, path=k)))
        an['channels'], an['samplers'] = CH, SA
    while len(buf) % 4: buf.append(0)
    g.update(accessors=A, bufferViews=B, buffers=[dict(byteLength=len(buf))]); js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(os.path.abspath(sale)), exist_ok=True)
    with open(sale, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
    return dict(claves=(antes, quedan), mb=(round(os.path.getsize(entra)/1e6, 1), round(os.path.getsize(sale)/1e6, 1)))
if __name__ == '__main__': print(liviana(sys.argv[1], sys.argv[2]))
