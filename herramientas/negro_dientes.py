"""Los dientes del gato negro, adentro de la boca (Rober, 29-dic-2026: «los dientes están como afuera de la boca»).

El hocico y los dientes son los del Esfinge (esfinge_cuerpo.boca), pero en esta cara los incisivos quedaban por delante del labio y los colmillos en su borde, asomados siempre. Acá los de
arriba van detrás del labio, con la raíz en el paladar, y los colmillos aparecen recién cuando abre la boca o gruñe.

    python3 herramientas/negro_dientes.py --horneado carpeta otra      # a lo ya horneado, para películas y retratos
    python3 herramientas/negro_dientes.py entrada.glb salida.glb       # se lo hace a un archivo ya escrito, sin tocar nada más. Sirve para modelo.glb y para el de otra clase (monje.glb)

negro_cuerpo.py llama a acomoda() y negro_huesos.py a colmillo(): un modelo horneado de nuevo ya sale así.
"""
import json, math, struct, sys
import numpy as np
ATRAS = dict(Dientes=-.050, ColmilloD=-.025, ColmilloI=-.025, DientesB=-.022)      # en bloques, ya a la escala del juego (.78)
MUELA = .016                                                      # las muelas, hacia adentro
BAJA, RAIZ = -.006, -.004      # los incisivos: cuánto bajan, y cuánto más se mueve la raíz

def lugar(n, P, k=1.0):
    """Los puntos de esa pieza, en su lugar nuevo. k: la escala en que vienen (1 = la del juego). Las muelas (las otras piezas de Dientes, más atrás) solo se entran un poco hacia el medio."""
    P = np.array(P, float); q = np.ones(len(P), bool)
    if n == 'Dientes': q = P[:, 2] > .30*k; alto = P[:, 1] > 1.290*k; P[q, 1] += np.where(alto, BAJA + RAIZ, BAJA)[q]*k
    P[~q, 0] -= np.sign(P[~q, 0])*MUELA*k; P[q, 2] += ATRAS[n]*k; return P
def colmillo(abre, grune):
    """Cuánto se ven los colmillos de arriba: nada con la boca cerrada, y no más largos que lo que se abre. abre: grados de la quijada; grune: de 0 a 1."""
    u = min(1, max(0, (abre - 2.0)/14.0)); return max(.002, min(1, max(u*u*(3 - 2*u), (grune - .156)*1.6)))
def acomoda(m, k):
    """En el modelo recién armado (negro_cuerpo.armar). k: sus medidas son k veces las del juego."""
    for n in ATRAS: m.piezas[n]['caras'] = [(lugar(n, c[0], k),) + tuple(c[1:]) for c in m.piezas[n]['caras']]

# ------------------------------------------------------------------ en un glb ya escrito
def _gira_x(q): return math.degrees(2*math.atan2(q[0], q[3])) if q[3] >= 0 else math.degrees(2*math.atan2(-q[0], -q[3]))
def arregla(entra, sale):
    b = open(entra, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bn = bytearray(b[28 + n:28 + n + struct.unpack('<I', b[20 + n:24 + n])[0]]); nm = [x.get('name') for x in g['nodes']]
    TI = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}; CU = dict(SCALAR=1, VEC3=3, VEC4=4)
    def ve(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; return np.frombuffer(bn, TI[a['componentType']], a['count']*CU[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1).copy()
    def dato(A, tp, mm=False):
        while len(bn) % 4: bn.append(0)
        A = np.asarray(A, np.float32); g['bufferViews'].append(dict(buffer=0, byteOffset=len(bn), byteLength=A.nbytes)); bn.extend(A.tobytes()); d = dict(bufferView=len(g['bufferViews']) - 1, componentType=5126, count=len(A), type=tp)
        if mm: d.update(min=[float(A.min())], max=[float(A.max())])
        g['accessors'].append(d); return len(g['accessors']) - 1
    movidos = 0
    for x in g['nodes']:
        if 'mesh' not in x or 'skin' not in x or not x['name'].startswith('cuerpo_'): continue
        ju = [nm[j] for j in g['skins'][x['skin']]['joints']]
        for p in g['meshes'][x['mesh']]['primitives']:
            p = p['attributes']; J = ve(p['JOINTS_0'])[:, 0]; P = ve(p['POSITION']).copy()
            for d in ATRAS: q = J == ju.index(d); P[q] = lugar(d, P[q]) if q.any() else P[q]; movidos += int(q.sum())
            a = g['accessors'][p['POSITION']]; o = g['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0); P = P.astype(np.float32); bn[o:o + P.nbytes] = P.tobytes(); a['min'], a['max'] = P.min(0).tolist(), P.max(0).tolist()
    asoman = {}
    for an in g['animations']:
        pi = {(nm[c['target']['node']], c['target']['path']): an['samplers'][c['sampler']] for c in an['channels']}
        def lee(h, v, f, falta):
            s = pi.get((h, v)); return (np.zeros(1), np.array([falta])) if s is None else (ve(s['input'])[:, 0].astype(float), np.array([f(y) for y in ve(s['output'])]))
        ta, ab = lee('Mandibula', 'rotation', _gira_x, 0.0); tg, gr = lee('Arrugas', 'scale', lambda y: (y[0] + .25)/1.6 if y[0] > .003 else 0.0, 0.0); fin = max(ve(s['input'])[-1, 0] for s in an['samplers'])
        ts = sorted({round(float(t), 5) for t in (*ta, *tg)} | {0.0}); ts = [0.0] if len(ts) == 1 else sorted(set(ts) | {round(float(t), 5) for a, z in zip(ts, ts[1:]) for t in np.linspace(a, z, max(2, int((z - a)*30) + 1))})
        k = np.array([colmillo(np.interp(t, ta, ab), np.interp(t, tg, gr)) for t in ts]); ts = np.array(ts); sirve = np.ones(len(ts), bool)
        if np.ptp(k) < .004: ts, k, sirve = ts[:1]*0, k[:1], sirve[:1]
        else: sirve[1:-1] = (np.abs(k[1:-1] - k[:-2]) > .003) | (np.abs(k[1:-1] - k[2:]) > .003)
        ts, k = ts[sirve], k[sirve]; asoman[an['name']] = float(k.max()); it = dato(ts, 'SCALAR', True); ot = dato(np.c_[np.ones(len(k)), k, np.ones(len(k))], 'VEC3')
        for l in 'DI':
            an['channels'] = [c for c in an['channels'] if (nm[c['target']['node']], c['target']['path']) != ('Colmillo' + l, 'scale')]; an['samplers'].append(dict(input=it, output=ot, interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=nm.index('Colmillo' + l), path='scale')))
    while len(bn) % 4: bn.append(0)
    g['buffers'][0]['byteLength'] = len(bn); j = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' '*(-len(j) % 4)
    open(sale, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(bn)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(bn), b'BIN\0') + bn); return movidos, asoman

def horneado(entra, sale):
    """Lo mismo en lo ya horneado (piel_, H_ y base_ de él y de ella), para las películas y los retratos."""
    import os, pickle, shutil
    os.makedirs(sale, exist_ok=True)
    for f in sorted(os.listdir(entra)):
        a, b = f'{entra}/{f}', f'{sale}/{f}'
        if f.startswith('piel_'):
            z = dict(np.load(a)); hu = [str(x) for x in z['hu']]; T = z['T'].copy()
            for d in ATRAS: q = z['PZ'] == hu.index(d); T[q] = lugar(d, T[q].reshape(-1, 3)).reshape(-1, 3, 3)
            z['T'] = T; np.savez(b, **z)
        elif f[:2] == 'H_' or f[:5] == 'base_':
            H = pickle.load(open(a, 'rb'))
            for P in (next(y for y in x if isinstance(y, list)) for x in H.values()):
                for p in P:
                    M = p['Mandibula']['r'] if 'Mandibula' in p else np.eye(3); g = float(np.ravel(p['Arrugas']['s'])[0]) if 'Arrugas' in p else 1.0; k = colmillo(math.degrees(math.atan2(M[2][1], M[1][1])), (g + .25)/1.6 if g > .003 else 0.0)
                    for l in 'DI': p['Colmillo' + l] = dict(p.get('Colmillo' + l, dict(r=np.eye(3))), s=(1, k, 1))
            pickle.dump(H, open(b, 'wb'), -1)
        elif os.path.isfile(a) and f[:5] in ('ejes_', 'sale_'): shutil.copy(a, b)

if __name__ == '__main__':
    if sys.argv[1] == '--horneado': horneado(*sys.argv[2:4]); sys.exit()
    v, a = arregla(*sys.argv[1:3]); print(v, 'vértices de dientes; con los colmillos a la vista en algún momento:', sorted(n for n, k in a.items() if k > .05))
