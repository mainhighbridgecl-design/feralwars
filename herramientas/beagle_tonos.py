"""Lo que cada jugador elige al crear su Beagle: el color del pelo (el fuego), el del manto (la silla, las orejas y la cola), dónde lleva manto, ojos, nariz, y además las formas (beagle_vivo.RASGOS).

Es labrador_tonos.py con sus listas. Un beagle es de tres colores: el fuego es PIEL, lo oscuro es TINTA y lo blanco (el hocico, la raya, el pecho, los guantes y la punta de la cola) no cambia nunca: es lo que
lo hace beagle. Sin manto queda de dos colores, como los beagles limón. El primero de cada lista es el de siempre y ni pasa por ahí. El servidor guarda el número: lo nuevo va AL FINAL.
"""
import numpy as np, esfinge_tonos as ET
from esfinge_tonos import *
par = ET.par; _N = par('#221e24', '#5a5260')
PELOS = [('De siempre', None, None), ('Limón', par('#b88a34', '#f2d488'), par('#4a3028', '#86604e')), ('Canela', par('#a04c1c', '#ea9650'), _N), ('Rojo', par('#842c14', '#d0603a'), _N), ('Chocolate', par('#54301c', '#9c6846'), par('#402018', '#7a4c3c')), ('Crema', par('#b4946c', '#f2dcb4'), par('#5a3c34', '#98705f')),
         ('Gris', par('#62666e', '#a4a8b2'), _N), ('Lavanda', par('#6a5890', '#baa4e4'), par('#382a4c', '#74609c')), ('Azul', par('#2c4884', '#6c92d0'), par('#1a1e38', '#4c5488')), ('Verde bosque', par('#2c6038', '#78b878'), _N), ('Rosado', par('#a85878', '#f0a8c4'), par('#6a3448', '#a86a80'))]
MANCHAS = [('De siempre', None), ('Negro', par('#1a181e', '#524e5a')), ('Chocolate', par('#3c2014', '#80503a')), ('Gris azulado', par('#3c4456', '#7c88a0')), ('Rojizo', par('#6a2414', '#b45438')), ('Dorado', par('#8a5c18', '#dca844')), ('Morado', par('#442668', '#8c60c0')), ('Azul noche', par('#1c2850', '#4c68a8')), ('Verde oscuro', par('#163c28', '#3e8058')), ('Vino', par('#4c1424', '#9c3c54'))]
DIBUJOS = [('Manto, orejas y cola', (CARA, TORSO, BRAZOS, PIERNAS, COLA)), ('Orejas y cola', (CARA, COLA)), ('Solo las orejas', (CARA,)), ('Solo el manto', (TORSO, BRAZOS, PIERNAS, COLA)), ('Dos colores', ())]
_MI, _VE, _AM, _AV, _CE, _VI, _RO, _RJ = ('#8a4a10', '#d88c2c', '#ffd884'), ('#1c8a28', '#66dc3c', '#d0ff88'), ('#c46c0c', '#ffbe30', '#fff48c'), ('#5a3418', '#a4703c', '#e4bc84'), ('#1c62d8', '#58b8ff', '#c8f0ff'), ('#6a2ad8', '#ac68ff', '#e8c4ff'), ('#c81e78', '#ff62b0', '#ffc8e4'), ('#a40c14', '#ff3a2a', '#ff9c84')
OJOS = [('Miel', None), ('Verdes', _VE), ('Ámbar', _AM), ('Café', _AV), ('Celestes', _CE), ('Violeta', _VI), ('Rosados', _RO), ('Rojos', _RJ), ('Plata', ('#8492ac', '#ccd8ea', '#ffffff')), ('Miel y celeste', _MI, _CE), ('Verde y ámbar', _VE, _AM)]
NARICES = [('La de siempre', None), ('Café', par('#4a2a20', '#7e5444')), ('Rosada', par('#b45c66', '#f0a8a6')), ('Gris', par('#4a4c58', '#8a8e9e')), ('Lila', par('#64488c', '#a488d0'))]
LISTAS = dict(piel=PELOS, tinta=MANCHAS, dibujo=DIBUJOS, ojo=OJOS, nariz=NARICES)
ET.PIELES, ET.TINTAS, ET.DIBUJOS, ET.OJOS, ET.NARICES, ET.LISTAS = PELOS, MANCHAS, DIBUJOS, OJOS, NARICES, LISTAS
QUIETAS = ('Colmillo', 'Dientes', 'Bigotes', 'Lengua', 'Ojo', 'Pupila', 'Nube', 'Polvo', 'Rubor', 'Mandibula', 'Marcas', 'Labio', 'Arrugas', 'Hoja', 'GalletaG', 'Migaja', 'Pista', 'PetaloG', 'BellotaG', 'Garra')
IRIS_ = ('Iris', 'IrisMedio', 'IrisLuz')
def clases(z, ranuras):
    """Por el color: lo oscuro es el manto, lo desteñido es lo blanco (y no se toca) y lo demás, el fuego. Cada mechón se decide entero, por su color de en medio."""
    MN, RA, hu = ([str(x) for x in z[k]] for k in ('MN', 'RA', 'hu')); C = np.clip(srgb(z['C'].astype(float)), 0, 1); n = len(C); lu = C @ LUZ; r, zo, k = np.zeros(n, np.int8), np.zeros(n, np.int8), np.zeros(n, np.float32); mat = np.array(MN)[z['MT']]; pz = np.array(hu)[z['PZ']]; mx, mi = C.max(1), C.min(1); sa = (mx - mi)/np.maximum(1e-6, mx)
    libre = ~np.isin(z['R'], [i for i, x in enumerate(RA) if x.split('_')[0] in ranuras]); em = lambda *a: np.array([x.startswith(a) for x in hu])[z['PZ']]; quieta = em(*QUIETAS); T = z['T']; raya = em('Ceja', 'Parpado', 'Feliz', 'PielC') & (lu < .085) & (mat == 'Piel')          # la raya de los ojos no es pelo
    p = libre & np.isin(mat, ('Piel', 'Pelaje')) & ~quieta & ~raya & ~em('Nariz'); osc = (lu < .30) & (sa < .50); bla = ~osc & (sa < .40); que = np.where(osc, TINTA, np.where(bla, 0, PIEL)); dm = z['MI'][:, None] + np.arange(36); L_, S_ = lu[dm].mean(1), sa[dm].mean(1); qm = np.where((L_ < .30) & (S_ < .52), TINTA, np.where(S_ < .42, 0, PIEL)); que[dm.ravel()] = np.repeat(qm, 36); r[p] = que[p]
    r[libre & (pz == 'Nariz') & (mat != 'Brillo')] = ROSADO; r[np.isin(mat, IRIS_) & em('Ojo')] = IRIS; zn = zona_de(hu)[z['B'].reshape(n, 3, -1)[:, 0, 0]].copy(); zn[em('Oreja', 'Ceja', 'PielCabeza', 'PeloCabeza', 'Mejillas')] = CARA; zn[em('Cola', 'PielCola', 'PeloCola', 'Pincel')] = COLA; zn[dm.ravel()] = np.repeat(zn[dm[:, 0]], 36)
    q = r == TINTA; zo[q] = zn[q]; zo[(r == IRIS) & (pz == 'OjoI')] = 8; zo[r == ROSADO] = 1; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); med = {}
    for v in (PIEL, TINTA): q = np.nonzero(r == v)[0]; o = q[np.argsort(lu[q])]; med[v] = float(lu[o[np.searchsorted(np.cumsum(ar[o]), ar[o].sum()/2)]]); k[q] = lu[q]/med[v]
    med[ROSADO] = med['nariz'] = max(.05, float(np.quantile(lu[r == ROSADO], .60))); q = r == ROSADO; k[q] = np.clip(lu[q]/med['nariz'], .72, 1.6)
    for i, m in enumerate(IRIS_): k[(mat == m) & (r == IRIS)] = i*1.3
    med[IRIS] = 1.0; return r, k, zo, med
def colorea(z, cl, E, **t): z = {**z, 'TI': np.zeros(len(z['C']), np.float32), 'ceja': np.zeros(len(z['C']), bool)}; C, E, ti = ET.colorea(z, cl, E, **t); return C, E, ti
def colorea_actor(a, **t):
    import beagle_juego as J
    if not hasattr(a, 'zt'): a.zt = dict(np.load(f'{J.DATOS}/piel_{a.q}.npz')); a.zt['nariz'] = np.array([str(x) for x in a.zt['hu']])[a.zt['PZ']] == 'Nariz'; a.clt = clases(a.zt, J.RANURAS)
    return colorea(a.zt, a.clt, a.E, **t)
def listas():
    d = lambda t: dict(medio=list(t[0]), claro=list(t[1])) if t else {}
    return dict(piel=[dict(n=n, **d(a), **({'rosado': d(b)} if b else {})) for n, a, b in PELOS], tinta=[dict(n=n, **d(a)) for n, a in MANCHAS], dibujo=[dict(n=n, z=list(z)) for n, z in DIBUJOS],
                ojo=[dict(n=q[0], **({'c': [[list(ET.hexa(x)) for x in t] for t in (q[1], q[-1])]} if q[1] else {})) for q in OJOS], nariz=[dict(n=n, **d(a)) for n, a in NARICES])
def para_el_juego(modelo=None):
    """Lo que se elige, como va en datos.json: con los nombres de rasgo del Maine Coon (el número guardado es el mismo lugar de la lista), «c» y «muestra» para la pantalla de
    personalizar, y medio y claro para el sombreador (personaje.gdshader, por_clase). modelo: el modelo.glb ya escrito, de donde salen los colores de siempre."""
    import beagle_vivo as G; o = listas(); m = medidos(modelo) if modelo else {}; L = lambda t: [round(float(x)*.774, 4) for x in t]; me = lambda a, b, k: [a[i] + (b[i] - a[i])*k for i in range(3)]                    # la pantalla los aclara en 1/0,774, como los del Maine Coon
    baja = lambda q: dict(q, medio=[round(x*min(1, .70/max(q['medio'])), 4) for x in q['medio']], claro=[round(x*min(1, .775/max(q['claro'])), 4) for x in q['claro']]) if 'medio' in q else q; o['piel'], o['tinta'] = [baja(q) for q in o['piel']], [baja(q) for q in o['tinta']]          # más claro que esto, al sol del juego se quema entero (el Blanco del Maine Coon llega a lo mismo)
    pelo = lambda q, r: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .75), me(q['medio'], q['claro'], .30), q['medio'], me(q['medio'], (0, 0, 0), .25), me(q['medio'], (0, 0, 0), .45), q['claro'], me(q['medio'], q['claro'], .8), me(q['medio'], q['claro'], .6), q['medio'], r['claro'], me(r['medio'], r['claro'], .5), r['medio'])]
    tres = lambda q: [L(x) for x in (q['claro'], me(q['medio'], q['claro'], .3), q['medio'])]; mu = lambda q: [round(float(x), 4) for x in me(q['medio'], q['claro'], .35)]; pi, ti, ro = m.get('pelo', o['piel'][1]), m.get('mancha', o['tinta'][1]), m.get('rosado', o['piel'][1].get('rosado'))
    iris = m.get('iris', [[.52, .27, .05], [.88, .54, .13], [1, .77, .35]]*2); ojos = [dict(n=q['n'], c=[list(x) for t in q.get('c', [iris[:3], iris[3:]]) for x in t[::-1]]) for q in o['ojo']]
    return dict(base=pi['medio'], nombres=dict(pelaje=['Pelaje', 'Color del pelo'], raya=['Manto', 'Color del manto y las orejas'], dibujo=['Dibujo', 'Dónde lleva manto'], nariz=['Nariz', 'Color de la nariz'], marca=['Marcas', 'Cicatriz en la cara'], melena=['Mechón', 'Jopo y patillas']),
                pelaje=[dict(q, c=pelo(q if 'medio' in q else pi, q.get('rosado', ro)), muestra=mu(q if 'medio' in q else pi)) for q in o['piel']], raya=[dict(q, c=tres(q if 'medio' in q else ti), muestra=mu(q if 'medio' in q else ti)) for q in o['tinta']], dibujo=o['dibujo'],
                ojo=[dict(q, muestra=[q['c'][1], q['c'][4]]) for q in ojos], nariz=[dict(q, **({'c': tres(q)} if 'medio' in q else {})) for q in o['nariz']], marca=[dict(n='Sin marca', v=[]), dict(n='Cicatriz', v=['var_cicatriz'])], melena=[dict(n=n, v=list(v)) for n, v in zip(('Liso', 'Jopo', 'Patillas', 'Los dos'), G.RASGOS['mechon'].values())])
def medidos(ruta):
    """El tono del medio y el de los cantos claros de cada clase en el modelo de siempre."""
    import json, struct; b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5121: 'u1'}[a['componentType']]; c = {'VEC2': 2, 'VEC4': 4}[a['type']]; return np.frombuffer(bi, t, a['count']*c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    U, C, U2 = [], [], []
    for m in j['meshes']:
        if m['name'] in ('cuerpo_0', 'sin_armadura_0', 'sin_casco_0'): at = m['primitives'][0]['attributes']; U.append(acc(at['TEXCOORD_0'])); U2.append(acc(at['TEXCOORD_1']) if 'TEXCOORD_1' in at else np.zeros_like(U[-1])); C.append(acc(at['COLOR_0'])[:, :3]/255)
    U, C, zi = np.concatenate(U), np.concatenate(C), np.concatenate(U2)[:, 1] > .9; r, k = np.round(U[:, 0]*8), U[:, 1]*2.6; g = lambda v, a, b: (lambda s: s if s.any() else (r == v) & (k >= np.quantile(k[r == v], .96)))((r == v) & (k > a) & (k < b)); f = lambda v, a, b, z_=None: [round(float(x), 4) for x in np.median(C[g(v, a, b) & (True if z_ is None else zi == bool(z_))], 0)]; q = lambda v: dict(medio=f(v, .94, 1.06), claro=f(v, 1.40, 1.75)); return dict(pelo=q(PIEL), mancha=q(TINTA), rosado=dict(medio=f(ROSADO, .8, 1.1), claro=f(ROSADO, 1.10, 1.7)), iris=[f(IRIS, a, b, z_) for z_ in (0, 1) for a, b in ((-1, .5), (1, 1.6), (2, 3))])
