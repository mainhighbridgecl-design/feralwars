"""Lo que cada jugador elige al crear su Angora: pelo, manchas (el gorro, las orejas, la cola, los guantes, las botas y la montura), dónde las lleva, ojos, nariz, y además las formas (angora2_vivo.RASGOS).

Es siames_tonos.py con sus listas. El Angora de siempre es blanco entero: el pelo es PIEL y lo que puede ir manchado es TINTA, que se marca por el lugar del cuerpo y de fábrica es del mismo blanco.
Tiene un ojo de cada color, así que el iris se guarda por separado. El primero de cada lista es el de siempre y ni pasa por ahí. El servidor guarda el número: lo nuevo va AL FINAL.
"""
import numpy as np, esfinge_tonos as ET
from esfinge_tonos import *
par = ET.par
PELOS = [('Nieve', None, None), ('Marfil', par('#b8a88c', '#fff4dc'), par('#c07a74', '#ffc0b4')), ('Crema', par('#b88f5e', '#f8dcae'), par('#b86c58', '#f4b09a')), ('Durazno', par('#b8805e', '#ffd0ac'), par('#c0645c', '#ffb0a0')), ('Rosado', par('#b07888', '#ffd0dc'), par('#c45c7c', '#ffa8c0')),
         ('Celeste', par('#6c88b0', '#c4dcfa'), par('#8a6494', '#d0a4d4')), ('Lavanda', par('#8a78b8', '#dccaff'), par('#a8649c', '#eeb0e0')), ('Perla', par('#80828e', '#d4d6e2'), par('#a87480', '#ecb4bc')), ('Café con leche', par('#7e5c42', '#c8a07c'), par('#96584c', '#d89c8c')), ('Noche', par('#2c2c3a', '#5c5c74'), par('#7a4e5c', '#b8848e'))]
MANCHAS = [('Sin manchas', None), ('Rojizas', par('#b0541c', '#f4a05c')), ('Negras', par('#1c1a20', '#55525e')), ('Grises', par('#5c6070', '#a4aabc')), ('Crema', par('#b88454', '#f4cc9c')), ('Chocolate', par('#5c3420', '#a87050')), ('Azules', par('#3c5c98', '#8cb0ec')), ('Rosadas', par('#b8487c', '#ff9cc8')), ('Lila', par('#77539c', '#c49cec')), ('Doradas', par('#a8741c', '#f0c45c')), ('Turquesa', par('#1c8088', '#6ce0d8'))]
DIBUJOS = [('Gorro y cola', (CARA, COLA)), ('Con guantes y botas', (CARA, BRAZOS, PIERNAS, COLA)), ('Solo la cola', (COLA,)), ('Solo el gorro', (CARA,)), ('Con montura', (CARA, TORSO, BRAZOS, PIERNAS, COLA))]
#        el primero es el del lado D del modelo (ámbar en el de siempre) y el segundo el del lado I (azul)
_AZ, _AM, _VE, _VI, _TU, _RO = ('#1c4fb8', '#3ca4ff', '#a8f4ff'), ('#c46c0c', '#ffbe30', '#fff48c'), ('#1c8a28', '#66dc3c', '#d0ff88'), ('#6a2ad8', '#ac68ff', '#e8c4ff'), ('#0c8f98', '#34e0d4', '#c4fff4'), ('#c81e78', '#ff62b0', '#ffc8e4')
OJOS = [('Ámbar y azul', None), ('Azules', _AZ), ('Ámbar', _AM), ('Verdes', _VE), ('Turquesa', _TU), ('Violeta', _VI), ('Verde y azul', _VE, _AZ), ('Ámbar y verde', _AM, _VE), ('Rosado y turquesa', _RO, _TU), ('Plata', ('#8492ac', '#ccd8ea', '#ffffff'))]
NARICES = [('La de siempre', None), ('Rosada', par('#d8747c', '#ffc0ba')), ('Negra', par('#2c2730', '#6a6070')), ('Café', par('#6a4230', '#ac7c60')), ('Lila', par('#7a5ca4', '#c0a8e0'))]
LISTAS = dict(piel=PELOS, tinta=MANCHAS, dibujo=DIBUJOS, ojo=OJOS, nariz=NARICES)
ET.PIELES, ET.TINTAS, ET.DIBUJOS, ET.OJOS, ET.NARICES, ET.LISTAS = PELOS, MANCHAS, DIBUJOS, OJOS, NARICES, LISTAS
QUIETAS = ('Colmillo', 'Dientes', 'Bigotes', 'Lengua', 'Ojo', 'Pupila', 'Nube', 'Polvo', 'Rubor', 'Garra', 'Mandibula', 'Marcas', 'Ceja', 'Parpado', 'Labio', 'Arrugas', 'Feliz')
IRIS_ = ('Iris', 'IrisMedio', 'IrisLuz', 'IrisB', 'IrisBMedio', 'IrisBLuz')
def lugar(c, pz):
    """Dónde irían las manchas, en la postura quieta: el gorro partido por una raya blanca al medio de la frente, las orejas por fuera, la cola desde su nacimiento, guantes, botas y una montura en la espalda."""
    x, y, zz = c[:, 0], c[:, 1], c[:, 2]; em = lambda *a: np.char.startswith(pz, a[0]) if len(a) == 1 else np.any([np.char.startswith(pz, q) for q in a], 0); o = np.zeros(len(c), np.int8); cab = em('PielCabeza', 'PeloCabeza', 'Jopo')
    o[cab & (y > 1.505 + .10*np.clip((.10 - np.abs(x))/.10, 0, 1) - .12*np.clip(-(zz - .05)/.12, 0, 1)) & (np.abs(x) > .026 + .10*np.clip((zz - .18)/.12, 0, 1))] = CARA; o[em('Oreja')] = CARA; o[em('Cola', 'PielCola', 'PeloCola', 'Pincel')] = COLA
    cu = em('Piel', 'Pelaje') & ~em('PielC') ; o[cu & (np.abs(x) > .39) & (y < .73) & (y > .40)] = BRAZOS; o[em('Mano', 'Dedos', 'Puntas', 'Pulgar')] = BRAZOS; o[(cu & (np.abs(x) < .33) & (y < .27)) | em('Pie', 'PeloPie') & ~em('Piel')] = PIERNAS
    o[cu & (zz < -.015 - .5*np.maximum(0, np.abs(x) - .12)) & (np.abs(x) < .26) & (y > .52) & (y < .98 - .8*np.abs(x))] = TORSO; return o
def clases(z, ranuras):
    MN, RA, hu = ([str(x) for x in z[k]] for k in ('MN', 'RA', 'hu')); C = np.clip(srgb(z['C'].astype(float)), 0, 1); n = len(C); lu = C @ LUZ; r, zo, k = np.zeros(n, np.int8), np.zeros(n, np.int8), np.zeros(n, np.float32); mat = np.array(MN)[z['MT']]; pz = np.array(hu)[z['PZ']]
    libre = ~np.isin(z['R'], [i for i, x in enumerate(RA) if x.split('_')[0] in ranuras]); em = lambda *a: np.array([x.startswith(a) for x in hu])[z['PZ']]; quieta = em(*QUIETAS); rosa = em('Dedos', 'Puntas', 'Pulgar', 'Mano', 'Pie') & ~em('Piel') & (C[:, 0] > C[:, 1]*1.16) & (lu > .30); T = z['T']; c = T.mean(1)
    p = libre & np.isin(mat, ('Piel', 'Pelaje')) & ~quieta; r[p] = PIEL; lug = lugar(c, pz); dm = z['MI'][:, None] + np.arange(36); lug[dm.ravel()] = np.repeat(lug[dm[:, 0]], 36); r[p & (lug > 0)] = TINTA; r[libre & ~quieta & ((mat == 'OrejaLuz') | em('Nariz') & (mat != 'Brillo') & (lu > .2) | p & rosa)] = ROSADO; r[np.isin(mat, IRIS_) & em('Ojo')] = IRIS
    zo[r == TINTA] = lug[r == TINTA]; zo[(r == IRIS) & (pz == 'OjoI')] = 8; zo[(r == ROSADO) & (pz == 'Nariz')] = 1; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); med = {}
    for v in (PIEL, TINTA, ROSADO): q = np.nonzero(r == v)[0]; o = q[np.argsort(lu[q])]; w = np.cumsum(ar[o]); med[v] = float(lu[o[np.searchsorted(w, w[-1]/2)]]); k[q] = lu[q]/med[v]
    for i, m in enumerate(IRIS_): k[(mat == m) & (r == IRIS)] = (i % 3)*1.3
    med[IRIS] = 1.0; return r, k, zo, med
def colorea(z, cl, E, **t): z = {**z, 'TI': np.zeros(len(z['C']), np.float32), 'ceja': np.zeros(len(z['C']), bool)}; C, E, ti = ET.colorea(z, cl, E, **t); return C, E, ti
def colorea_actor(a, **t):
    import angora2_juego as J
    if not hasattr(a, 'zt'): a.zt = dict(np.load(f'{J.DATOS}/piel_{a.q}.npz')); a.zt['nariz'] = np.array([str(x) for x in a.zt['hu']])[a.zt['PZ']] == 'Nariz'; a.clt = clases(a.zt, J.RANURAS)
    return colorea(a.zt, a.clt, a.E, **t)
def listas():
    d = lambda t: dict(medio=list(t[0]), claro=list(t[1])) if t else {}
    return dict(piel=[dict(n=n, **d(a), **({'rosado': d(b)} if b else {})) for n, a, b in PELOS], tinta=[dict(n=n, **d(a)) for n, a in MANCHAS], dibujo=[dict(n=n, z=list(z)) for n, z in DIBUJOS],
                ojo=[dict(n=q[0], **({'c': [[list(ET.hexa(x)) for x in t] for t in (q[1], q[-1])]} if q[1] else {})) for q in OJOS], nariz=[dict(n=n, **d(a)) for n, a in NARICES])
def para_el_juego(modelo=None):
    """Lo que se elige, como va en datos.json: con los nombres de rasgo del Maine Coon (el número guardado es el mismo lugar de la lista), «c» y «muestra» para la pantalla de
    personalizar, y medio y claro para el sombreador (personaje.gdshader, por_clase). modelo: el modelo.glb ya escrito, de donde salen los colores de siempre."""
    import angora2_vivo as G; o = listas(); m = medidos(modelo) if modelo else {}; L = lambda t: [round(float(x)*.774, 4) for x in t]; me = lambda a, b, k: [a[i] + (b[i] - a[i])*k for i in range(3)]                    # la pantalla los aclara en 1/0,774, como los del Maine Coon
    baja = lambda q: dict(q, medio=[round(x*min(1, .70/max(q['medio'])), 4) for x in q['medio']], claro=[round(x*min(1, .775/max(q['claro'])), 4) for x in q['claro']]) if 'medio' in q else q; o['piel'], o['tinta'] = [baja(q) for q in o['piel']], [baja(q) for q in o['tinta']]          # más claro que esto, al sol del juego se quema entero (el Blanco del Maine Coon llega a lo mismo)
    pelo = lambda q, r: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .75), me(q['medio'], q['claro'], .30), q['medio'], me(q['medio'], (0, 0, 0), .25), me(q['medio'], (0, 0, 0), .45), q['claro'], me(q['medio'], q['claro'], .8), me(q['medio'], q['claro'], .6), q['medio'], r['claro'], me(r['medio'], r['claro'], .5), r['medio'])]
    tres = lambda q: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .3), q['medio'])]; mu = lambda q: [round(float(x), 4) for x in me(q['medio'], q['claro'], .35)]; pi, ti, ro = m.get('pelo', o['piel'][1]), m.get('mancha', o['tinta'][1]), m.get('rosado', o['piel'][1].get('rosado'))
    iris = m.get('iris', [[.77, .42, .05], [1, .74, .19], [1, .97, .56], [.11, .31, .72], [.23, .65, 1], [.65, .97, 1]]); ojos = [dict(n=q['n'], c=[list(x) for t in q.get('c', [iris[:3], iris[3:]]) for x in t[::-1]]) for q in o['ojo']]
    return dict(base=pi['medio'], nombres=dict(pelaje=['Pelaje', 'Color del pelo'], raya=['Manchas', 'Color de las manchas'], dibujo=['Dibujo', 'Dónde lleva manchas'], nariz=['Nariz', 'Color de la nariz'], marca=['Marcas', 'Cicatriz y oreja mordida'], melena=['Mechón', 'Jopo y patillas']),
                pelaje=[dict(q, c=pelo(q if 'medio' in q else pi, q.get('rosado', ro)), muestra=mu(q if 'medio' in q else pi)) for q in o['piel']], raya=[dict(q, c=tres(q if 'medio' in q else ti), muestra=mu(q if 'medio' in q else ti)) for q in o['tinta']], dibujo=o['dibujo'],
                ojo=[dict(q, muestra=[q['c'][1], q['c'][4]]) for q in ojos], nariz=[dict(q, **({'c': tres(q)} if 'medio' in q else {})) for q in o['nariz']], marca=[dict(n=n, v=list(v)) for n, v in zip(('Sin marca', 'Oreja mordida', 'Cicatriz', 'Las dos'), G.RASGOS['marca'].values())], melena=[dict(n=n, v=list(v)) for n, v in zip(('Liso', 'Jopo', 'Patillas', 'Los dos'), G.RASGOS['mechon'].values())])
def medidos(ruta):
    """El tono del medio y el de los cantos claros de cada clase en el modelo de siempre."""
    import json, struct; b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5121: 'u1'}[a['componentType']]; c = {'VEC2': 2, 'VEC4': 4}[a['type']]; return np.frombuffer(bi, t, a['count']*c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    U, C, U2 = [], [], []
    for m in j['meshes']:
        if m['name'] in ('cuerpo_0', 'sin_armadura_0', 'sin_casco_0'): at = m['primitives'][0]['attributes']; U.append(acc(at['TEXCOORD_0'])); U2.append(acc(at['TEXCOORD_1']) if 'TEXCOORD_1' in at else np.zeros_like(U[-1])); C.append(acc(at['COLOR_0'])[:, :3]/255)
    U, C, zi = np.concatenate(U), np.concatenate(C), np.concatenate(U2)[:, 1] > .9; r, k = np.round(U[:, 0]*8), U[:, 1]*2.6; g = lambda v, a, b: (lambda s: s if s.any() else (r == v) & (k >= np.quantile(k[r == v], .96)))((r == v) & (k > a) & (k < b)); f = lambda v, a, b, z_=None: [round(float(x), 4) for x in np.median(C[g(v, a, b) & (True if z_ is None else zi == bool(z_))], 0)]; q = lambda v: dict(medio=f(v, .94, 1.06), claro=f(v, 1.40, 1.75)); return dict(pelo=q(PIEL), mancha=q(TINTA), rosado=dict(medio=f(ROSADO, .9, 1.1), claro=f(ROSADO, 1.15, 1.6)), iris=[f(IRIS, a, b, z_) for z_ in (0, 1) for a, b in ((-1, .5), (1, 1.6), (2, 3))])
