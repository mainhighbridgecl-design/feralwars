"""Pulpo vanidoso para el juego: escribe arte3d/monstruos/pulpo/modelo.glb y peluca.glb (la que le deja puesta al jugador).

    python3 herramientas/pulpo_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido (entero, unos 10 minutos)
    python3 herramientas/pulpo_juego.py --mallas                        rehace solo las mallas del que ya está, con las mismas animaciones

Se diseña en pulpo.py, se anima en pulpo_clips.py y pulpo_ataques.py, y sus sonidos salen de pulpo_juego_sonido.py. Lo mueve y le pone los
ataques juego3d/combate/pulpo_vanidoso.gd; lo pinta facetado.gdshader, y lo transparente (la nube de perfume y el foco), velo.gdshader.

Además de lo que se ve en su video trae tres golpes cortos, los de todos los días: una bofetada con cada brazo de adelante y un abanicazo.
"""
import json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import simplifica
import pulpo as P, pulpo_clips as PC, pulpo_ataques as A
from pulpo_ataques import *
from pulpo_efectos import VELOS
from aligerar import caras_vistas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CARPETA = os.path.join(RAIZ, 'arte3d/monstruos/pulpo')
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
SIN_CLIPS = ('Derrotado_loop', 'Retrocede_loop')
# lo que pone el juego y no el clip: marcas en el piso, polvo, ondas, el hechizo que le tiran y la peluca del rival (va pegada al jugador)
DEL_JUEGO = ('FxPolvo', 'FxOnda', 'FxMira', 'FxMarca', 'FxHechizo', 'FxPelucaR')

# ------------------------------------------------------------------------------ los golpes de todos los días
T_BOF, PEGA = 1.20, .44
def p_bofetada(s):
    """Una sola, de revés y mirando para otro lado: ni eso merece su atención."""
    n = 'D0' if s > 0 else 'I0'
    def f(t):
        q, w = cachetada(t, PEGA, s, z=1.60, y=.84); go = campana(t, PEGA, .10); ca = pulso(t, .04, .24, .32, .42); sig = pulso(t, .50, .64, .84, 1.08)
        return g_(brazos={n: mez(B_G[n], q, w)}, base=(0, -.06 + .04*ca - .05*go, .04 - .08*ca + .26*go), baseg=(5 - 4*ca + 9*go, s*(12*ca - 20*go), 0), cuello=(2, -s*4*ca, 0), cab=(-4 - 3*ca + 4*go - 6*sig, s*(-8*ca + 6*go + 18*sig), -s*5*sig), mira=(s*20*sig, 0), parp=(.14 + .10*ca + .55*go + .28*sig,)*2, ceno=(14*(1 - sig),)*2, cejas=((.004 + .03*sig, 10 - 18*sig),)*2, boca=5*ca + 14*go,
                  bigote=(-6 + 8*sig, 0), camaron=dict(mira=(0, -8), brazos=((60 + 60*go, 30), (60 + 60*go, 30)), corta=.3 + .7*go, salta=.05*go), viento=.5 + 1.2*go, fx=junta(estrella(t, PEGA, V(-s*.10, .86, 1.64), 0 if s > 0 else 1, 1.0, .2), chispas(t, PEGA, V(0, .86, 1.62), 4, 0, 2.0, .4, .9, .7)))
    return f
def p_abanicazo(t): return p_abanico(t if t < .58 else .58 + .06*(1 - math.exp(-(t - .58)/.06)))
SUYOS = [_g('Bofetada_D', T_BOF, p_bofetada(1), .05, .30), _g('Bofetada_I', T_BOF, p_bofetada(-1), .05, .30), _g('Abanicazo', 1.15, p_abanicazo, .06, .46)] if (_g := A._g) else []
CLIPS = [(NOMBRES.get(n, n), T, f) for n, T, f in A.TODOS if n not in SIN_CLIPS] + SUYOS

# ------------------------------------------------------------------------------ cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va)
CARA = {**{f'Nav{i}': 2.0 for i in range(P.NAV)}, 'Cabeza': 2.0, 'Peluca': .75, 'Barco': 1.3, 'LabioA': 2.0, 'LabioB': 2.0, 'Trompa': 1.6, 'Camafeo': .6, 'Gorguera': .7, 'Vidrio': 1.2, 'Espejo': .9, 'Peine': .8, 'PezGlobo': .9, **{f'{p}{q}': 2.0 for p in ('Ojo', 'Globo', 'Pupila', 'Ceja', 'Bigote') for q in 'DI'}, **{f'{p}{q}': 1.5 for p in ('Parpado', 'Bajo', 'Risa', 'Equis', 'Mareo', 'Pepino') for q in 'DI'}, 'Camaron': 1.6, 'CamaronCab': 1.8, 'TijeraD': 1.4, 'TijeraI': 1.4}
MEDIA = {**CARA, 'Vidrio': 2.0, 'Peine': 1.3, 'Espejo': 1.1}
NO_BAJA = ('Antenas', 'Grietas', 'Destello', 'EquisD', 'EquisI', 'RisaD', 'RisaI', 'PepinoD', 'PepinoI', 'BajoD', 'BajoI', 'MareoD', 'MareoI', 'Lengua', 'Pelada', 'HojaDA', 'HojaDB', 'HojaIA', 'HojaIB', 'Bandera')
BAJA = {**CARA, 'Peluca': .6, 'Gorguera': .5, 'Camafeo': .4, 'Espejo': .7, **{n: 0 for n in NO_BAJA}}
N_ENTERA, N_MEDIA, N_BAJA, N_EFECTOS = 49000, 20000, 6000, 24000


def horneado(solo=None, procesos=4):
    PC.PARA_JUEGO = A.PARA_JUEGO = True; m = P.construir(False); A.PC.animar(m, solo, CLIPS, procesos); return m


def preparar(m):
    """Saca lo que el juego no usa: piezas que no aparecen en ningún clip y las caras que no se ven nunca. Devuelve (no van, efectos, caras vistas)."""
    fx = [n for n in m.orden if n.startswith(('Fx', 'Tono'))]; usa = {n: set() for n in fx}
    for nombre, dur, pose, fps in m.clips:
        for k in range(int(dur*fps) + 1):
            p = pose(k/fps)
            for n in fx:
                if n in p and 's' in p[n] and np.abs(np.asarray(p[n]['s'], float)).max() > .03: usa[n].add(nombre.replace('_loop', ''))
    van = [n for n in fx if usa[n] and not n.startswith(DEL_JUEGO)]; con = set().union(*(usa[n] for n in van)); print('no salen nunca:', [n for n in fx if not usa[n] and not n.startswith(DEL_JUEGO)]); print('sin efectos:', sorted({c[0].replace('_loop', '') for c in m.clips} - con))
    return [n for n in fx if n not in van], van, caras_vistas(m, fuera=fx, cada=.45, n_lados=22)


def pesos(fx):
    """Cuánto cuidar cada efecto al aligerarlo: los espejos y el foco pierden la forma enseguida, las nubes aguantan mucho."""
    P_ = ((('FxFoco', 'FxPista'), 6.0), (('FxEstrella', 'FxTajo', 'FxBrillo', 'FxChispa', 'FxVidrio'), 3.0), (('FxLuna', 'FxRosa', 'FxPlumon'), 2.2), (('FxTrazo', 'FxBeso', 'FxDevuelto', 'FxCalavera', 'FxHipno', 'FxReflejo'), 1.6), (('FxTinta', 'FxCharco', 'FxFalda'), .8), (('FxNube', 'FxHumo'), .55))
    return {n: next((w for q, w in P_ if n.startswith(q)), 0 if n.startswith(('TonoG', 'TonoP')) else 1.0) for n in fx}
def saca_pieles(m):
    """De las pieles de color deja solo los adornos (los anillos azules): la piel misma se hace de la malla del juego, en `pieles`."""
    m.de_color = {}
    for n in [n for n in m.orden if n.startswith('Tono')]:
        T, de = n[4], n.split('_', 1)[1]; k = sum(f[3] == 'Piel' for f in m.piezas[de]['caras']); c = m.piezas[n]['caras']; m.de_color[n] = c[:k]; m.piezas[n]['caras'] = c[k:]


def escribir(m, ruta, no_van, fx, ve):
    simplifica.usar(); saca_pieles(m); madres = {q['padre'] for q in m.piezas.values()}
    def fino(n):
        """Cuánto se puede apartar cada pieza al borrar claves (giro, lugar, escala)."""
        if n.startswith(('FxPetalo', 'FxVidrio', 'FxChispa', 'FxGota', 'FxNube', 'FxHumo')): return .05, .008, .04
        if n in fx: return .020, .004, .015
        if n.startswith('Br'): return .006, .0016, .008
        return (.0045, .0007, .006) if n in madres else (.010, .0014, .012)
    r = m.escribir_juego(ruta, fuera=no_van, sueltas=fx, niveles=NIVELES(), efectos=(N_EFECTOS, pesos(fx), 40), ralear=fino, ve=ve); arregla(ruta, m); return r
NIVELES = lambda: [('PielEntera', N_ENTERA, CARA, 30), ('PielMedia', N_MEDIA, MEDIA, 40), ('PielBaja', N_BAJA, BAJA, 80)]
def solo_mallas(ruta):
    """Rehace las mallas del modelo ya grabado, sin tocar sus animaciones (dos minutos en vez de diez)."""
    simplifica.usar(); m = horneado({'Idle_loop', 'Guardia_loop', 'Abanico', 'Pirueta', 'Falda', 'Berrinche', 'Cachetadas', 'Celebra', 'Muerte'}); fx = [n for n in m.orden if n.startswith(('Fx', 'Tono'))]; ve = caras_vistas(m, fuera=fx, cada=.45, n_lados=22); saca_pieles(m); nom = {n['name'] for n in leer(ruta)[0]['nodes']}; t = ruta + '.tmp'; m.clips = []
    print(m.escribir_juego(t, fuera=[n for n in fx if n not in nom], sueltas=[n for n in fx if n in nom], niveles=NIVELES(), efectos=(N_EFECTOS, pesos([n for n in fx if n in nom]), 40), ve=ve)); arregla(ruta, m, t); os.remove(t)

def leer(ruta):
    d = open(ruta, 'rb').read(); nj = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + nj]); b = d[28 + nj:]
    def lee(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(b, t, a['count']*n, v.get('byteOffset', 0)).reshape(-1, n)
    return g, lee

def sin_esquirlas(at, I):
    """Saca lo que al aligerar quedó en una o tres caras sueltas (ventosas, perlas): de lejos no se nota y de cerca parecían astillas."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q = np.concatenate([np.round(at['POSITION'], 3)*1e3, at['JOINTS_0'][:, :1]], 1).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); f = inv.reshape(-1)[I]; e = np.concatenate([f[:, :2], f[:, 1:]]); c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),)*2), directed=False)[1][f[:, 0]]
    return at, I[np.bincount(c)[c] > 3]
def pieles(m, at, I, nom):
    """Las tres pieles de color (roja, dorada y pálida) sacadas de la malla mediana, apenas más grandes: así tapan justo la piel, a manchas al
    crecer, y no asoma la de abajo. Devuelve los datos de esas caras, listos para sumar a los de «PielEfectos»."""
    P_, J, C = at['POSITION'], at['JOINTS_0'][:, 0], at['COLOR_0']; ix = {n: i for i, n in enumerate(nom)}; R = {k: [] for k in at}
    for n in sorted({n.split('_', 1)[1] for n in m.de_color if n in ix}):
        t = I[J[I[:, 0]] == ix[n]]
        if not len(t): continue
        cs = m.piezas[n]['caras']; ce = np.array([np.mean(f[0], 0) for f in cs]); nr = np.array([f[1] for f in cs]); es = np.array([f[3] == 'Piel' for f in cs]); cual = np.cumsum(es) - 1; c = P_[t].mean(1); nn = np.cross(P_[t[:, 1]] - P_[t[:, 0]], P_[t[:, 2]] - P_[t[:, 0]]); nn /= np.maximum(1e-12, np.linalg.norm(nn, axis=1))[:, None]
        d = ((c[:, None] - ce[None])**2).sum(-1) + .004*(1 - nn @ nr.T); k = d.argmin(1); piel = es[k]; t, k, nn = t[piel], cual[k[piel]], nn[piel]
        if not len(t): continue
        q = np.round(P_[t].reshape(-1, 3), 4); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); s_ = np.zeros((len(u), 3)); np.add.at(s_, inv, np.repeat(nn, 3, 0)); s_ /= np.maximum(1e-9, np.linalg.norm(s_, axis=1))[:, None]
        g = .012 if not n.startswith('Br') else (.009 if int(n.split('_')[1]) < 6 else .005); p = (P_[t].reshape(-1, 3) + s_[inv]*g).astype(np.float32)
        for T in 'RGP':
            nt = f'Tono{T}_{n}'
            if nt not in ix: continue
            mt = m.mats[m.de_color[nt][0][3]]; co = np.array([np.clip(np.asarray(color8([(*m.de_color[nt][j][2], 1.0)])[0][:3], float)/255*srgb_(np.array(mt['base'])), 0, 1) for j in range(len(m.de_color[nt]))]); col = np.concatenate([np.round(co[k]*255), np.full((len(k), 1), 255)], 1).astype(np.uint8)
            j4 = np.zeros((len(p), 4), np.uint16); j4[:, 0] = ix[nt]; w4 = np.zeros((len(p), 4), np.uint8); w4[:, 0] = 255
            for a_, v in (('POSITION', p), ('NORMAL', np.repeat(nn, 3, 0).astype(np.float32)), ('COLOR_0', np.repeat(col, 3, 0)), ('JOINTS_0', j4), ('WEIGHTS_0', w4)): R[a_].append(v)
    return {k: np.concatenate(v) for k, v in R.items()}
def srgb_(c): c = np.asarray(c, float); return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055)


def arregla(ruta, m, otra=None):
    """Deja de «Piel» la aligerada (la entera del diseño pesa casi el doble y no se distingue) y pasa lo transparente a otra malla, «PielVelos»,
    con cuánto tapa cada pieza en el alfa. Suma las pieles de color. otra = de donde sacar las mallas (solo_mallas)."""
    g, lee = leer(ruta)
    nom = [n['name'] for n in g['nodes']]; malla = {m_['name']: m_ for m_ in g['meshes']}; nuevas = []; buf = bytearray(); bv, ac = [], []
    def dato(a, viejo, mm=False, comp=None):
        while len(buf) % 4: buf.append(0)
        a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': viejo['t']} if viejo.get('t') else {}))); buf.extend(a.tobytes()); q = dict(bufferView=len(bv) - 1, componentType=viejo['componentType'], count=len(a), type=viejo['type'])
        if viejo.get('normalized'): q['normalized'] = True
        if 'min' in viejo: q['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; q['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
        ac.append(q); return len(ac) - 1
    def info(i): a = dict(g['accessors'][i]); a['t'] = g['bufferViews'][a['bufferView']].get('target'); return a
    def datos(p, l=lee): return {k: l(i) for k, i in p['attributes'].items()}, l(p['indices']).reshape(-1, 3)
    def copia(p, cara=None, alfa=None, de=None):
        at, I = de or datos(p)
        if cara is not None: I = I[cara(at['JOINTS_0'][I[:, 0], 0])]
        if not len(I): return None, 0
        u, inv = np.unique(I.reshape(-1), return_inverse=True); at = {k: v[u].copy() for k, v in at.items()}
        if alfa is not None: at['COLOR_0'][:, 3] = np.round(alfa[at['JOINTS_0'][:, 0]]*255)
        return dict(attributes={k: dato(v, info(p['attributes'][k])) for k, v in at.items()}, indices=dato(inv.reshape(-1, 1).astype(np.uint32), info(p['indices'])), material=0), len(I)
    velo = np.array([next((v for k, v in VELOS.items() if n.startswith(k) and k != 'FxReflejo'), 0.0) for n in nom]); cuenta = {}
    dat = {n: datos(q['primitives'][0]) for n, q in malla.items()}
    if otra:
        g2, l2 = leer(otra); assert [n['name'] for n in g2['nodes'] if 'mesh' not in n] == [n['name'] for n in g['nodes'] if 'mesh' not in n]; dat = {q['name']: datos(q['primitives'][0], l2) for q in g2['meshes']}; malla['PielEntera'] = malla['Piel']
    for n in ('PielMedia', 'PielBaja'): dat[n] = sin_esquirlas(*dat[n])
    fx = dat['PielEfectos']; co = pieles(m, *dat['PielMedia'], nom); n0 = len(fx[0]['POSITION']); fx = ({k: np.concatenate([v, co[k].astype(v.dtype)]) for k, v in fx[0].items()}, np.concatenate([fx[1], np.arange(n0, n0 + len(co['POSITION'])).reshape(-1, 3)]).astype(np.uint32))
    for a, b_ in (('PielEntera', 'Piel'), ('PielMedia', 'PielMedia'), ('PielBaja', 'PielBaja')): q, cuenta[b_] = copia(malla[a]['primitives'][0], de=dat[a]); nuevas.append(dict(name=b_, primitives=[q]))
    for b_, f, al in (('PielEfectos', lambda j: velo[j] == 0, None), ('PielVelos', lambda j: velo[j] > 0, velo)): q, cuenta[b_] = copia(malla['PielEfectos']['primitives'][0], f, al, fx); nuevas.append(dict(name=b_, primitives=[q]))
    otros = {}
    def pasa(i):
        if i not in otros: otros[i] = dato(lee(i), info(i))
        return otros[i]
    for s in g['skins']: s['inverseBindMatrices'] = pasa(s['inverseBindMatrices'])
    for an in g.get('animations', []):
        for s in an['samplers']: s['input'], s['output'] = pasa(s['input']), pasa(s['output'])
    k = next(i for i, n in enumerate(g['nodes']) if 'mesh' in n); g['nodes'] = g['nodes'][:k] + [dict(name=m_['name'], mesh=i, skin=0) for i, m_ in enumerate(m_ for m_ in nuevas if cuenta[m_['name']])]; raiz = [i for i in g['scenes'][0]['nodes'] if i < k]; g['scenes'][0]['nodes'] = raiz + list(range(k, len(g['nodes'])))
    while len(buf) % 4: buf.append(0)
    g.update(meshes=[m_ for m_ in nuevas if cuenta[m_['name']]], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))]); js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf)
    print('mallas:', cuenta, 'MB:', round((len(js) + len(buf))/1e6, 1))


def peluca(m, ruta):
    """La peluca con que deja al jugador: suelta, apoyada en el origen (el juego se la pone en la cabeza)."""
    from prismas import Modelo
    q = Modelo('peluca'); q.mats = dict(m.mats); q.pieza('Peluca', (0, 0, 0)); c = m.piezas['FxPelucaR']['caras']; o = m.piezas['FxPelucaR']['pivote']; q.piezas['Peluca']['caras'] = [(np.asarray(f[0]) - o, *f[1:]) for f in c]; return q.escribir_juego(ruta, bajo=0)


if __name__ == '__main__':
    if sys.argv[1:] == ['--mallas']: solo_mallas(os.path.join(CARPETA, 'modelo.glb')); sys.exit()
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m = horneado(set(a[1].split(',')) if len(a) > 1 else None); print(escribir(m, ruta, *preparar(m)))
    if len(a) < 2: print('peluca', peluca(m, os.path.join(os.path.dirname(ruta), 'peluca.glb')))
