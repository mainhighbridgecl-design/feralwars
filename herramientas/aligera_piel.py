"""Menos triángulos para un .glb de piel_suave.py, sin que se note: junta los que están casi planos y casi del mismo color.
Cuida también el brillo (normales), el color, el dibujo del pelo (UV) y cómo se dobla (pesos). Necesita: pip install meshoptimizer

    python3 herramientas/aligera_piel.py entrada.glb salida.glb [error en bloques = .0010] [quieto]
    quieto: el modelo no se mueve; se guarda sin pesos de huesos (pesa menos)
"""
import ctypes, json, struct, sys
import numpy as np
import meshoptimizer as mo
from meshoptimizer.simplifier import lib as _mo

TIPO = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}; CUANTOS = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def abre(ruta): b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def lee(g, d, i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = CUANTOS[a['type']]; return np.frombuffer(d, TIPO[a['componentType']], a['count']*k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
def simplifica(A, I, error, pesos=(.35, .55, .10, .30), menos=0, traba=None, poda=False):
    """A: atributos de la malla (nombre -> arreglo). pesos: cuánto cuidar normales, color, UV y huesos. traba: puntos que no se tocan (ojos, párpados). poda: también saca las piezas sueltas más chicas que el error. Devuelve los índices nuevos."""
    P = np.ascontiguousarray(A['POSITION'].astype(np.float32)); n = len(P); at = [A['NORMAL']*1.0, A['COLOR_0'][:, :4]/255.0, A['TEXCOORD_0']*1.0, A['TEXCOORD_1']*1.0]; w = [pesos[0]]*3 + [pesos[1]]*3 + [8.0] + [pesos[2]]*2 + [pesos[2], .25]
    if 'JOINTS_0' in A and A['JOINTS_0'].max() > 0:          # los cuatro huesos, resumidos en un punto: así dos puntos que se mueven distinto no se juntan
        g = np.random.default_rng(1); M = g.uniform(-1, 1, (256, 4)); H = np.zeros((n, 4))
        for j in range(4): H += M[A['JOINTS_0'][:, j]]*(A['WEIGHTS_0'][:, j:j + 1]/255.0)
        at.append(H); w += [pesos[3]]*4
    V = np.ascontiguousarray(np.concatenate(at, 1).astype(np.float32)); w = np.array(w, np.float32); I = np.ascontiguousarray(I.astype(np.uint32)); out = np.zeros(len(I), np.uint32); traba = None if traba is None else np.ascontiguousarray(traba.astype(np.uint8)); p = lambda a: ctypes.c_void_p(a.ctypes.data); z = ctypes.c_size_t
    f = _mo.meshopt_simplifyWithAttributes; f.restype = z; f.argtypes = None          # se llama directo: la envoltura de Python pasa mal un argumento
    k = f(p(out), p(I), z(len(I)), p(P), z(n), z(12), p(V), z(V.shape[1]*4), p(w), z(len(w)), None if traba is None else p(traba), z(menos*3), ctypes.c_float(error), ctypes.c_uint(mo.SIMPLIFY_ERROR_ABSOLUTE | (8 if poda else 0)), None); return out[:k].copy()
def guarda(ruta, g, mallas, d0, quieto=False):
    """mallas: [(primitiva del json, atributos, índices)]. Reescribe solo las mallas; lo demás queda igual."""
    buf = bytearray(); bv, ac = [], []; usa = {}
    def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
        while len(buf) % 4: buf.append(0)
        a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        ac.append(d); return len(ac) - 1
    for pr, A, I in mallas:
        u, inv = np.unique(I, return_inverse=True); inv = inv.astype(np.uint32); inv = mo_orden(inv.reshape(-1), len(u)); f = {}; pr['attributes'] = f
        for k, x in A.items():
            if quieto and k in ('JOINTS_0', 'WEIGHTS_0'): continue
            x = x[u]; f[k] = dato(x, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[x.shape[1]], {'f': 5126, 'u': 5121}[x.dtype.kind] if x.dtype.itemsize != 2 else 5123, 34962, k == 'POSITION', k in ('COLOR_0', 'WEIGHTS_0'))
        pr['indices'] = dato(inv.reshape(-1, 1), 'SCALAR', 5125, 34963)
    def pasa(i):
        if i not in usa: a = g['accessors'][i]; x = lee(g, d0, i); usa[i] = dato(x, a['type'], a['componentType'], None, 'min' in a, a.get('normalized', False))
        return usa[i]
    if quieto: g.pop('skins', None); g.pop('animations', None); [n.pop('skin', None) for n in g['nodes']]
    for s in g.get('skins', []): s['inverseBindMatrices'] = pasa(s['inverseBindMatrices'])
    for a in g.get('animations', []):
        for x in a['samplers']: x['input'], x['output'] = pasa(x['input']), pasa(x['output'])
    while len(buf) % 4: buf.append(0)
    g['accessors'], g['bufferViews'], g['buffers'] = ac, bv, [dict(byteLength=len(buf))]; js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as h: h.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); h.write(struct.pack('<II', len(js), 0x4E4F534A)); h.write(js); h.write(struct.pack('<II', len(buf), 0x004E4942)); h.write(buf)
    return (28 + len(js) + len(buf))//1024
def mo_orden(I, n): out = np.zeros(len(I), np.uint32); mo.optimize_vertex_cache(out, np.ascontiguousarray(I), len(I), n); return out
def aligera(entrada, salida, error=.0010, quieto=False):
    g, d = abre(entrada); M, antes, ahora = [], 0, 0
    for m in g['meshes']:
        for pr in m['primitives']: A = {k: lee(g, d, i) for k, i in pr['attributes'].items()}; I = lee(g, d, pr['indices']).reshape(-1); J = simplifica(A, I, error); antes += len(I)//3; ahora += len(J)//3; M.append((pr, A, J))
    return dict(antes=antes, ahora=ahora, kb=guarda(salida, g, M, d, quieto))


if __name__ == '__main__': a = sys.argv; print(aligera(a[1], a[2], float(a[3]) if len(a) > 3 else .0010, 'quieto' in a[4:]))
