"""Lo que cada jugador elige al crear su Bobtail japonés: pelo, manchas, dibujo de las manchas, ojos, nariz, y además las formas (marca y mechón, en bobtail_vivo.RASGOS).

La cuenta es la de esfinge_tonos.py, y el .glb lleva lo mismo que el Mau: UV.x = clase/8, UV.y = claridad/2,6, UV2.y = zona/8. El pelo es PIEL y las manchas (doradas en él, naranjas y negras en ella) son TINTA
(no se encienden). El primero de cada lista es el de siempre y ni pasa por ahí. El servidor guarda el número: lo nuevo va AL FINAL.
"""
import numpy as np, esfinge_tonos as ET
from esfinge_tonos import *
par = ET.par
PELOS = [('De siempre', None, None), ('Blanco nieve', par('#b4bac8', '#e6e9f2'), par('#d8979a', '#ffd2ce')), ('Crema', par('#d2b088', '#fae6c4'), par('#d08c80', '#ffc8b8')), ('Miel', par('#b87830', '#eebc6c'), par('#c47c68', '#f4b4a0')), ('Canela', par('#8e4c26', '#cc8a54'), par('#a8604c', '#dc9c88')),
         ('Gris', par('#62666e', '#a4a8b2'), par('#94686c', '#d0a0a2')), ('Negro', par('#1c1c22', '#4a4a54'), par('#5c4448', '#9a7a80')), ('Azul', par('#2c4884', '#6c92d0'), par('#7a5c90', '#bc9cd4')), ('Rosado', par('#c87c98', '#f8c4d6'), par('#c05c78', '#f49cb0')), ('Jade', par('#3c7c64', '#84c8a8'), par('#8c7c6c', '#ccb8a4'))]
MANCHAS = [('De siempre', None), ('Doradas', par('#c07818', '#f8c04c')), ('Naranjas', par('#c04c14', '#f49040')), ('Rojas', par('#8c1c1c', '#dc5444')), ('Cafés', par('#5a3420', '#a06c48')), ('Grises', par('#4c505c', '#9296a4')), ('Negras', par('#18181e', '#4c4c58')), ('Azules', par('#24488c', '#6c9ce4')), ('Moradas', par('#5c30a0', '#ac84f0')), ('Rosadas', par('#c04c78', '#f89cb8'))]
DIBUJOS = [('Completo', (CARA, TORSO, BRAZOS, PIERNAS, COLA)), ('Cuerpo liso', (CARA, BRAZOS, PIERNAS, COLA)), ('Solo cara y cola', (CARA, COLA)), ('Solo la cola', (COLA,)), ('Sin manchas', ())]
OJOS = [('Los de siempre', None), ('Oro', ('#c06a08', '#ffb01c', '#ffe880')), ('Turquesa', ('#0c8f98', '#34e0d4', '#c4fff4')), ('Celeste', ('#1c62d8', '#58b8ff', '#c8f0ff')), ('Violeta', ('#6a2ad8', '#ac68ff', '#e8c4ff')), ('Rosado', ('#c81e78', '#ff62b0', '#ffc8e4')), ('Rojo', ('#a40c14', '#ff3a2a', '#ff9c84')), ('Plata', ('#8492ac', '#ccd8ea', '#ffffff')),
        ('Oro y celeste', ('#1c62d8', '#58b8ff', '#c8f0ff'), ('#f0780c', '#ffb01c', '#ffe880')), ('Verde', ('#1c8a28', '#66dc3c', '#d0ff88'))]
NARICES = [('La de siempre', None), ('Rosada', par('#d8747c', '#ffc0ba')), ('Negra', par('#2c2730', '#6a6070')), ('Café', par('#6a4230', '#ac7c60')), ('Lila', par('#7a5ca4', '#c0a8e0'))]
LISTAS = dict(piel=PELOS, tinta=MANCHAS, dibujo=DIBUJOS, ojo=OJOS, nariz=NARICES)
ET.PIELES, ET.TINTAS, ET.DIBUJOS, ET.OJOS, ET.NARICES, ET.LISTAS = PELOS, MANCHAS, DIBUJOS, OJOS, NARICES, LISTAS
QUIETAS = ('Colmillo', 'Dientes', 'Bigotes', 'Lengua', 'Ojo', 'Pupila', 'Nube', 'Polvo', 'Rubor', 'Garra', 'Mandibula', 'Hoja', 'Moneda', 'Cascabel', 'Petalo', 'Te', 'Vapor', 'Pano', 'Sol', 'Fulgor')
def clases(z, ranuras):
    MN, RA, hu = ([str(x) for x in z[k]] for k in ('MN', 'RA', 'hu')); C = np.clip(srgb(z['C'].astype(float)), 0, 1); n = len(C); lu = C @ LUZ; r, zo, k = np.zeros(n, np.int8), np.zeros(n, np.int8), np.zeros(n, np.float32); mat = np.array(MN)[z['MT']]; pz = np.array(hu)[z['PZ']]
    libre = ~np.isin(z['R'], [i for i, x in enumerate(RA) if x.split('_')[0] in ranuras]); em = lambda *a: np.array([x.startswith(a) for x in hu])[z['PZ']]; mx, mi = C.max(1), C.min(1); sa = (mx - mi)/np.maximum(1e-6, mx); quieta = em(*QUIETAS); rosa = (C[:, 0] > C[:, 1]*1.32) & (C[:, 2] > C[:, 1]*.86) & (lu > .2)
    tin = (sa > .34) | (lu < .27); p = libre & np.isin(mat, ('Piel', 'Pelaje')) & ~quieta; r[p & ~tin] = PIEL; r[p & tin] = TINTA; r[libre & ~quieta & ((mat == 'OrejaLuz') | em('Nariz') & (mat != 'Brillo') & (C[:, 0] > C[:, 1]*1.32) | p & rosa)] = ROSADO; r[p & em('Labio')] = 0; dm = (z['MI'][:, None] + np.arange(36)); mk = np.repeat(tin[z['MI'][:, None] + np.arange(36)].mean(1) > .5, 36); dm = dm.ravel(); dm_ = p[dm]; r[dm[dm_ & mk]] = TINTA; r[dm[dm_ & ~mk]] = PIEL; r[np.isin(mat, ('Iris', 'IrisMedio', 'IrisLuz')) & em('Ojo')] = IRIS
    zo = zona_de(hu)[z['B'].reshape(n, 3, -1)[:, 0, 0]].copy(); zo[em('Oreja', 'Ceja')] = CARA; zo[r != TINTA] = 0; zo[(r == IRIS) & (pz == 'OjoI')] = 8; zo[(r == ROSADO) & (pz == 'Nariz')] = 1; T = z['T']; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); med = {}
    for v in (PIEL, TINTA, ROSADO): q = np.nonzero(r == v)[0]; o = q[np.argsort(lu[q])]; w = np.cumsum(ar[o]); med[v] = float(lu[o[np.searchsorted(w, w[-1]/2)]]); k[q] = lu[q]/med[v]
    for i, m in enumerate(('Iris', 'IrisMedio', 'IrisLuz')): k[(mat == m) & (r == IRIS)] = i*1.3
    med[IRIS] = 1.0; return r, k, zo, med
def colorea(z, cl, E, **t): z = {**z, 'TI': np.zeros(len(z['C']), np.float32), 'ceja': np.zeros(len(z['C']), bool)}; C, E, ti = ET.colorea(z, cl, E, **t); return C, E, ti
def colorea_actor(a, **t):
    import bobtail_juego as J
    if not hasattr(a, 'zt'): a.zt = dict(np.load(f'{J.DATOS}/piel_{a.q}.npz')); a.zt['nariz'] = np.array([str(x) for x in a.zt['hu']])[a.zt['PZ']] == 'Nariz'; a.clt = clases(a.zt, J.RANURAS)
    return colorea(a.zt, a.clt, a.E, **t)
def listas():
    d = lambda t: dict(medio=list(t[0]), claro=list(t[1])) if t else {}
    return dict(piel=[dict(n=n, **d(a), **({'rosado': d(b)} if b else {})) for n, a, b in PELOS], tinta=[dict(n=n, **d(a)) for n, a in MANCHAS], dibujo=[dict(n=n, z=list(z)) for n, z in DIBUJOS],
                ojo=[dict(n=q[0], **({'c': [[list(ET.hexa(x)) for x in t] for t in (q[1], q[-1])]} if q[1] else {})) for q in OJOS], nariz=[dict(n=n, **d(a)) for n, a in NARICES])
def para_el_juego(modelo=None):
    """Lo que se elige, como va en datos.json: con los nombres de rasgo del Maine Coon (el número guardado es el mismo lugar de la lista), «c» y «muestra» para la pantalla de
    personalizar, y medio y claro para el sombreador (personaje.gdshader, por_clase). modelo: el modelo.glb ya escrito, de donde salen los colores de siempre."""
    import bobtail_vivo as G; o = listas(); m = medidos(modelo) if modelo else {}; L = lambda t: [round(float(x)*.774, 4) for x in t]; me = lambda a, b, k: [a[i] + (b[i] - a[i])*k for i in range(3)]                    # la pantalla los aclara en 1/0,774, como los del Maine Coon
    baja = lambda q: dict(q, medio=[round(x*min(1, .70/max(q['medio'])), 4) for x in q['medio']], claro=[round(x*min(1, .775/max(q['claro'])), 4) for x in q['claro']]) if 'medio' in q else q; o['piel'], o['tinta'] = [baja(q) for q in o['piel']], [baja(q) for q in o['tinta']]          # más claro que esto, al sol del juego se quema entero (el Blanco del Maine Coon llega a lo mismo)
    pelo = lambda q, r: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .75), me(q['medio'], q['claro'], .30), q['medio'], me(q['medio'], (0, 0, 0), .25), me(q['medio'], (0, 0, 0), .45), q['claro'], me(q['medio'], q['claro'], .8), me(q['medio'], q['claro'], .6), q['medio'], r['claro'], me(r['medio'], r['claro'], .5), r['medio'])]
    tres = lambda q: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .3), q['medio'])]; mu = lambda q: [round(float(x), 4) for x in me(q['medio'], q['claro'], .35)]; pi, ti, ro = m.get('pelo', o['piel'][1]), m.get('mancha', o['tinta'][1]), m.get('rosado', o['piel'][1].get('rosado'))
    iris = m.get('iris', [[.2, .5, .1], [.4, .8, .2], [.8, 1, .5]]); ojos = [dict(n=q['n'], c=[list(x) for t in q.get('c', [iris, iris]) for x in t[::-1]]) for q in o['ojo']]
    return dict(base=pi['medio'], nombres=dict(pelaje=['Pelaje', 'Color del pelo'], raya=['Manchas', 'Color de las manchas'], dibujo=['Dibujo', 'Dónde lleva manchas'], nariz=['Nariz', 'Color de la nariz'], marca=['Marcas', 'Cicatriz y oreja mordida'], melena=['Mechón', 'Jopo y patillas']),
                pelaje=[dict(q, c=pelo(q if 'medio' in q else pi, q.get('rosado', ro)), muestra=mu(q if 'medio' in q else pi)) for q in o['piel']], raya=[dict(q, c=tres(q if 'medio' in q else ti), muestra=mu(q if 'medio' in q else ti)) for q in o['tinta']], dibujo=o['dibujo'],
                ojo=[dict(q, muestra=[q['c'][1], q['c'][4]]) for q in ojos], nariz=[dict(q, **({'c': tres(q)} if 'medio' in q else {})) for q in o['nariz']], marca=[dict(n=n, v=list(v)) for n, v in zip(('Sin marca', 'Oreja mordida', 'Cicatriz', 'Las dos'), G.RASGOS['marca'].values())], melena=[dict(n=n, v=list(v)) for n, v in zip(('Liso', 'Jopo', 'Patillas', 'Los dos'), G.RASGOS['mechon'].values())])
def medidos(ruta):
    """El tono del medio y el de los cantos claros de cada clase en el modelo de siempre."""
    import json, struct; b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5121: 'u1'}[a['componentType']]; c = {'VEC2': 2, 'VEC4': 4}[a['type']]; return np.frombuffer(bi, t, a['count']*c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    U, C = [], []
    for m in j['meshes']:
        if m['name'] in ('cuerpo_0', 'sin_armadura_0', 'sin_casco_0'): at = m['primitives'][0]['attributes']; U.append(acc(at['TEXCOORD_0'])); C.append(acc(at['COLOR_0'])[:, :3]/255)
    U, C = np.concatenate(U), np.concatenate(C); r, k = np.round(U[:, 0]*8), U[:, 1]*2.6; f = lambda v, a, b: [round(float(x), 4) for x in np.median(C[(r == v) & (k > a) & (k < b)], 0)]; q = lambda v: dict(medio=f(v, .94, 1.06), claro=f(v, 1.40, 1.75)); return dict(pelo=q(PIEL), mancha=q(TINTA), rosado=dict(medio=f(ROSADO, .9, 1.1), claro=f(ROSADO, 1.15, 1.6)), iris=[f(IRIS, a, b) for a, b in ((-1, .5), (1, 1.6), (2, 3))])
