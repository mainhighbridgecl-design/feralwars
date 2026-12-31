"""Lo que cada jugador elige al crear su Labrador: pelo, manchas (el hocico y las cejas, el pecho, las manos, los pies y la punta de la cola: los «fuegos» de los perros de dos colores), dónde las
lleva, ojos, nariz, y además las formas (labrador_vivo.RASGOS).

Es angora2_tonos.py con sus listas. El Labrador de siempre es de un solo color, chocolate él y canela rosado ella: el pelo es PIEL y lo que puede ir manchado es TINTA, que se marca por el lugar del
cuerpo y de fábrica tiene el color del modelo. El primero de cada lista es el de siempre y ni pasa por ahí. El servidor guarda el número: lo nuevo va AL FINAL.
"""
import numpy as np, esfinge_tonos as ET
from esfinge_tonos import *
par = ET.par
PELOS = [('De siempre', None, None), ('Negro', par('#1e1c22', '#58546a'), par('#221e24', '#5a5260')), ('Amarillo', par('#a8743c', '#f0c484'), par('#38241e', '#765448')), ('Crema', par('#ac9068', '#f6e2ba'), par('#463430', '#866c62')), ('Rojo zorro', par('#843c18', '#d8823c'), par('#3c2018', '#7a4c3c')),
         ('Chocolate', par('#472616', '#925c38'), par('#341c14', '#6c4434')), ('Plata', par('#5c5c68', '#aeb0c0'), par('#2c2a32', '#66626e')), ('Carbón', par('#34363e', '#74788a'), par('#222228', '#5a5a66')), ('Lavanda', par('#6a5890', '#baa4e4'), par('#382a4c', '#74609c')), ('Azul noche', par('#24305c', '#5c74bc'), par('#1a1e38', '#4c5488'))]          # el tercero es el de la nariz y el revés de las orejas: oscuro, como en los labradores
MANCHAS = [('De siempre', None), ('Fuego', par('#8c4818', '#e08a3c')), ('Blancas', par('#a09c98', '#f0ece6')), ('Negras', par('#1a181e', '#524e5a')), ('Crema', par('#a88454', '#f0cc98')), ('Chocolate', par('#442414', '#8c5634')), ('Grises', par('#565a68', '#a0a6b8')), ('Doradas', par('#98681c', '#e8b850')), ('Moradas', par('#54307c', '#a474d8')), ('Verdes', par('#20643c', '#64c478')), ('Rosadas', par('#a04470', '#f090bc'))]
DIBUJOS = [('Hocico y pecho', (CARA, TORSO)), ('Con guantes y botas', (CARA, TORSO, BRAZOS, PIERNAS)), ('Todas', (CARA, TORSO, BRAZOS, PIERNAS, COLA)), ('Solo el pecho', (TORSO,)), ('Solo el hocico', (CARA,)), ('Sin manchas', ())]
_VE, _MI, _AM, _AV, _CE, _VI, _RO, _RJ = ('#1c8a28', '#66dc3c', '#d0ff88'), ('#8a4a10', '#d88c2c', '#ffd884'), ('#c46c0c', '#ffbe30', '#fff48c'), ('#5a3418', '#a4703c', '#e4bc84'), ('#1c62d8', '#58b8ff', '#c8f0ff'), ('#6a2ad8', '#ac68ff', '#e8c4ff'), ('#c81e78', '#ff62b0', '#ffc8e4'), ('#a40c14', '#ff3a2a', '#ff9c84')
OJOS = [('Verdes', None), ('Miel', _MI), ('Ámbar', _AM), ('Café', _AV), ('Celestes', _CE), ('Violeta', _VI), ('Rosados', _RO), ('Rojos', _RJ), ('Plata', ('#8492ac', '#ccd8ea', '#ffffff')), ('Verde y ámbar', _VE, _AM), ('Celeste y miel', _CE, _MI)]
NARICES = [('La de siempre', None), ('Café', par('#4a2a20', '#7e5444')), ('Rosada', par('#b45c66', '#f0a8a6')), ('Gris', par('#4a4c58', '#8a8e9e')), ('Lila', par('#64488c', '#a488d0'))]
LISTAS = dict(piel=PELOS, tinta=MANCHAS, dibujo=DIBUJOS, ojo=OJOS, nariz=NARICES)
ET.PIELES, ET.TINTAS, ET.DIBUJOS, ET.OJOS, ET.NARICES, ET.LISTAS = PELOS, MANCHAS, DIBUJOS, OJOS, NARICES, LISTAS
QUIETAS = ('Colmillo', 'Dientes', 'Bigotes', 'Lengua', 'Ojo', 'Pupila', 'Nube', 'Polvo', 'Rubor', 'Mandibula', 'Marcas', 'Labio', 'Arrugas', 'Sello', 'Huesito', 'HuesoG', 'Terron', 'Polilla', 'Pulguita', 'Lobito')
IRIS_ = ('Iris', 'IrisMedio', 'IrisLuz')
def lugar(c, pz):
    """Dónde irían las manchas, en la postura quieta: el hocico con las mejillas y una mota sobre cada ojo, el pecho hasta la panza, los guantes, las botas y la punta de la cola."""
    x, y, zz = np.abs(c[:, 0]), c[:, 1], c[:, 2]; em = lambda *a: np.any([np.char.startswith(pz, q) for q in a], 0); o = np.zeros(len(c), np.int8); cab = em('PielCabeza', 'PeloCabeza', 'Mejillas')
    HO, CE = MEDIDAS['hocico'], MEDIDAS['ceja']; o[cab & (y < HO[0]) & (zz > HO[1] + .55*np.maximum(0, x - .12))] = CARA; o[cab & (((x - CE[0])/.052)**2 + ((y - CE[1])/.036)**2 < 1) & (zz > .1)] = CARA
    cu = em('Piel', 'Pelaje', 'Gola') & ~em('PielC'); o[cu & (zz > .02 + .5*np.maximum(0, x - .10)) & (x < .20 - .10*np.clip((.72 - y)/.3, 0, 1)) & (y > .44) & (y < 1.06)] = TORSO
    o[em('Gola') & (zz > .04) & (x < .30)] = TORSO; o[cu & (x > .40) & (y < .70) & (y > .36)] = BRAZOS; o[em('Mano', 'Dedos', 'Puntas', 'Pulgar')] = BRAZOS; o[(cu & (x < .36) & (y < .20)) | (em('Pie', 'PeloPie', 'Garra') & ~em('Piel'))] = PIERNAS; o[em('ColaE6', 'ColaE7', 'ColaE8', 'Pincel')] = COLA; q = em('PeloCola', 'PielCola'); o[q & (zz < np.quantile(zz[q], .16) if q.any() else q)] = COLA; return o
MEDIDAS = dict(hocico=(1.42, .20), ceja=(.10, 1.62))                                                                    # se miden en el modelo (mide): hasta dónde sube el hocico y desde dónde sale; el centro de la mota de la ceja
def mide(z):
    hu = [str(x) for x in z['hu']]; pz = np.array(hu)[z['PZ']]; c = z['T'].mean(1); e = c[np.char.startswith(pz, 'OjoD') | np.char.startswith(pz, 'OjoI')]; n = c[pz == 'Nariz']; oy, oz, ox = np.median(e[:, 1]), np.median(e[:, 2]), np.median(np.abs(e[:, 0])); MEDIDAS.update(hocico=(float(oy - .035), float(oz - .06)), ceja=(float(ox*.82), float(np.quantile(e[:, 1], .99) + .052))); return MEDIDAS
def clases(z, ranuras):
    MN, RA, hu = ([str(x) for x in z[k]] for k in ('MN', 'RA', 'hu')); C = np.clip(srgb(z['C'].astype(float)), 0, 1); n = len(C); lu = C @ LUZ; r, zo, k = np.zeros(n, np.int8), np.zeros(n, np.int8), np.zeros(n, np.float32); mat = np.array(MN)[z['MT']]; pz = np.array(hu)[z['PZ']]; mide(z)
    libre = ~np.isin(z['R'], [i for i, x in enumerate(RA) if x.split('_')[0] in ranuras]); em = lambda *a: np.array([x.startswith(a) for x in hu])[z['PZ']]; quieta = em(*QUIETAS); T = z['T']; c = T.mean(1); negra = em('Ceja', 'Parpado', 'Feliz', 'Piel') & (lu < .062) & (mat == 'Piel'); morada = (C[:, 2] > C[:, 1]*1.25) & em('Parpado', 'Ceja', 'Feliz')          # la raya de los ojos, el lápiz de ella y la sombra morada no son pelo
    p = libre & np.isin(mat, ('Piel', 'Pelaje')) & ~quieta & ~negra & ~morada; r[p] = PIEL; lug = lugar(c, pz); dm = z['MI'][:, None] + np.arange(36); lug[dm.ravel()] = np.repeat(lug[dm[:, 0]], 36); r[p & (lug > 0)] = TINTA; r[libre & ~quieta & ((mat == 'OrejaLuz') | (pz == 'Nariz') & (mat != 'Brillo'))] = ROSADO; r[np.isin(mat, IRIS_) & em('Ojo')] = IRIS
    zo[r == TINTA] = lug[r == TINTA]; zo[(r == IRIS) & (pz == 'OjoI')] = 8; zo[(r == ROSADO) & (pz == 'Nariz')] = 1; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); med = {}; me = lambda q: (lambda o: float(lu[o[np.searchsorted(np.cumsum(ar[o]), ar[o].sum()/2)]]))(q[np.argsort(lu[q])])
    for v in (PIEL, TINTA): med[v] = me(np.nonzero((r == PIEL) | (r == TINTA))[0]); q = r == v; k[q] = lu[q]/med[v]          # las dos con la misma vara: sin elegir nada, el hocico más claro sigue siéndolo
    med[ROSADO] = me(np.nonzero((r == ROSADO) & (zo == 0))[0]); med['nariz'] = max(.05, float(np.quantile(lu[(r == ROSADO) & (zo == 1)], .60))); q = r == ROSADO; k[q] = lu[q]/np.where(zo[q] == 1, med['nariz'], med[ROSADO]); k[q & (zo == 1)] = np.clip(k[q & (zo == 1)], .72, 1.6)
    for i, m in enumerate(IRIS_): k[(mat == m) & (r == IRIS)] = i*1.3
    med[IRIS] = 1.0; return r, k, zo, med
def colorea(z, cl, E, **t): z = {**z, 'TI': np.zeros(len(z['C']), np.float32), 'ceja': np.zeros(len(z['C']), bool)}; C, E, ti = ET.colorea(z, cl, E, **t); return C, E, ti
def colorea_actor(a, **t):
    import labrador_juego as J
    if not hasattr(a, 'zt'): a.zt = dict(np.load(f'{J.DATOS}/piel_{a.q}.npz')); a.zt['nariz'] = np.array([str(x) for x in a.zt['hu']])[a.zt['PZ']] == 'Nariz'; a.clt = clases(a.zt, J.RANURAS)
    return colorea(a.zt, a.clt, a.E, **t)
def listas():
    d = lambda t: dict(medio=list(t[0]), claro=list(t[1])) if t else {}
    return dict(piel=[dict(n=n, **d(a), **({'rosado': d(b)} if b else {})) for n, a, b in PELOS], tinta=[dict(n=n, **d(a)) for n, a in MANCHAS], dibujo=[dict(n=n, z=list(z)) for n, z in DIBUJOS],
                ojo=[dict(n=q[0], **({'c': [[list(ET.hexa(x)) for x in t] for t in (q[1], q[-1])]} if q[1] else {})) for q in OJOS], nariz=[dict(n=n, **d(a)) for n, a in NARICES])
def para_el_juego(modelo=None):
    """Lo que se elige, como va en datos.json: con los nombres de rasgo del Maine Coon (el número guardado es el mismo lugar de la lista), «c» y «muestra» para la pantalla de
    personalizar, y medio y claro para el sombreador (personaje.gdshader, por_clase). modelo: el modelo.glb ya escrito, de donde salen los colores de siempre."""
    import labrador_vivo as G; o = listas(); m = medidos(modelo) if modelo else {}; L = lambda t: [round(float(x)*.774, 4) for x in t]; me = lambda a, b, k: [a[i] + (b[i] - a[i])*k for i in range(3)]                    # la pantalla los aclara en 1/0,774, como los del Maine Coon
    baja = lambda q: dict(q, medio=[round(x*min(1, .70/max(q['medio'])), 4) for x in q['medio']], claro=[round(x*min(1, .775/max(q['claro'])), 4) for x in q['claro']]) if 'medio' in q else q; o['piel'], o['tinta'] = [baja(q) for q in o['piel']], [baja(q) for q in o['tinta']]          # más claro que esto, al sol del juego se quema entero (el Blanco del Maine Coon llega a lo mismo)
    pelo = lambda q, r: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .75), me(q['medio'], q['claro'], .30), q['medio'], me(q['medio'], (0, 0, 0), .25), me(q['medio'], (0, 0, 0), .45), q['claro'], me(q['medio'], q['claro'], .8), me(q['medio'], q['claro'], .6), q['medio'], r['claro'], me(r['medio'], r['claro'], .5), r['medio'])]
    tres = lambda q: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .3), q['medio'])]; mu = lambda q: [round(float(x), 4) for x in me(q['medio'], q['claro'], .35)]; pi, ti, ro = m.get('pelo', o['piel'][1]), m.get('mancha', o['tinta'][1]), m.get('rosado', o['piel'][1].get('rosado'))
    iris = m.get('iris', [[.11, .54, .16], [.40, .86, .24], [.82, 1, .53]]*2); ojos = [dict(n=q['n'], c=[list(x) for t in q.get('c', [iris[:3], iris[3:]]) for x in t[::-1]]) for q in o['ojo']]
    return dict(base=pi['medio'], nombres=dict(pelaje=['Pelaje', 'Color del pelo'], raya=['Manchas', 'Color de las manchas'], dibujo=['Dibujo', 'Dónde lleva manchas'], nariz=['Nariz', 'Color de la nariz'], marca=['Marcas', 'Cicatriz en la cara'], melena=['Mechón', 'Jopo y patillas']),
                pelaje=[dict(q, c=pelo(q if 'medio' in q else pi, q.get('rosado', ro)), muestra=mu(q if 'medio' in q else pi)) for q in o['piel']], raya=[dict(q, c=tres(q if 'medio' in q else ti), muestra=mu(q if 'medio' in q else ti)) for q in o['tinta']], dibujo=o['dibujo'],
                ojo=[dict(q, muestra=[q['c'][1], q['c'][4]]) for q in ojos], nariz=[dict(q, **({'c': tres(q)} if 'medio' in q else {})) for q in o['nariz']], marca=[dict(n='Sin marca', v=[]), dict(n='Cicatriz', v=['var_cicatriz'])], melena=[dict(n=n, v=list(v)) for n, v in zip(('Liso', 'Jopo', 'Patillas', 'Los dos'), G.RASGOS['mechon'].values())])
def medidos(ruta):
    """El tono del medio y el de los cantos claros de cada clase en el modelo de siempre."""
    import json, struct; b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5121: 'u1'}[a['componentType']]; c = {'VEC2': 2, 'VEC4': 4}[a['type']]; return np.frombuffer(bi, t, a['count']*c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    U, C, U2 = [], [], []
    for m in j['meshes']:
        if m['name'] in ('cuerpo_0', 'sin_armadura_0', 'sin_casco_0'): at = m['primitives'][0]['attributes']; U.append(acc(at['TEXCOORD_0'])); U2.append(acc(at['TEXCOORD_1']) if 'TEXCOORD_1' in at else np.zeros_like(U[-1])); C.append(acc(at['COLOR_0'])[:, :3]/255)
    U, C, zi = np.concatenate(U), np.concatenate(C), np.concatenate(U2)[:, 1] > .9; r, k = np.round(U[:, 0]*8), U[:, 1]*2.6; g = lambda v, a, b: (lambda s: s if s.any() else (r == v) & (k >= np.quantile(k[r == v], .96)))((r == v) & (k > a) & (k < b)); f = lambda v, a, b, z_=None: [round(float(x), 4) for x in np.median(C[g(v, a, b) & (True if z_ is None else zi == bool(z_))], 0)]; q = lambda v: dict(medio=f(v, .94, 1.06), claro=f(v, 1.40, 1.75)); return dict(pelo=q(PIEL), mancha=q(TINTA), rosado=dict(medio=f(ROSADO, .9, 1.1), claro=f(ROSADO, 1.15, 1.6)), iris=[f(IRIS, a, b, z_) for z_ in (0, 1) for a, b in ((-1, .5), (1, 1.6), (2, 3))])
