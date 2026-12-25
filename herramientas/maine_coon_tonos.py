"""De qué es cada mechón del Maine Coon, para que cada jugador lo pinte a su gusto al crearlo: pelaje, rayas, modelo de las rayas, ojos, pecho y patas, y nariz.
Lo que además cambia la forma (cicatriz, oreja mordida, trenzas) son mallas aparte: ver RASGOS_FORMA.

El modelo no cambia: ni una cara ni un color. Lo que se agrega es saber, de cada cara del pelo, qué tan honda está en su degradado, cuánta sombra le toca y
qué es en cada modelo de rayas (pelaje, raya o claro). Con eso juego3d/materiales/personaje.gdshader la vuelve a pintar; el de siempre ni pasa por ahí.

Para saberlo se arma el gato otra vez con una paleta de mentira, donde cada color es una casilla (de O0 a O6, de C0 a C3...): mezclar colores mezcla casillas,
y al final cada cara dice de qué estaba hecha. Va en otro proceso porque hay que cambiar la paleta antes de cargar maine_coon.py.
"""
import hashlib, math, os, pickle, subprocess, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

CASILLAS = ('O0', 'O1', 'O2', 'O3', 'O4', 'O5', 'O6', 'C0', 'C1', 'C2', 'C3', 'K0', 'K1', 'K2', 'U0', 'U1', 'U2', 'otro')
_HEX = dict(O0='#ffd58e', O1='#f9ad4c', O2='#ec8426', O3='#cb5f16', O4='#8d3a10', O5='#5a230d', O6='#29120b', C0='#fff6e6', C1='#fbe6c2', C2='#e8c997', C3='#c39a64', K0='#ffbcae', K1='#ea8d88', K2='#b4585e', U0='#5a4a48', U1='#2c2020', U2='#120c0d')
FUENTES = ('maine_coon', 'maine_coon_vivo', 'maine_coon_pelaje', 'prismas', 'raton_ladron', 'gallo_espartano', 'lobo_feroz', 'placas', 'pano', 'maine_coon_tonos')


LUGARES = ('rayas', 'pelusa', 'ceja', 'oreja', 'melena_viva', 'cola_viva', 'melena_lomo', 'pechera', 'hombro_peludo', 'torso', 'brazos', 'caderas', 'piernas', 'patas', 'jopo', 'brazo', 'pierna', 'mano', 'bigotes_vivos', 'arrugas',
           'cicatriz_viva', 'ojo_vivo', 'trenza_viva', 'trenza_gorda', 'sin_tajos', 'boca', 'nariz', 'cabeza_viva')         # las funciones que hacen cada parte: así cada mechón sabe de dónde es


def _armar_mapa(sal):
    """(en su propio proceso) Arma el gato con la paleta de casillas y guarda, por pieza, de qué está hecha cada cara y a qué mechón pertenece."""
    import prismas; N = len(CASILLAS); real = prismas.rgb; de = {h: CASILLAS.index(k) for k, h in _HEX.items()}
    def rgb(h): v = np.zeros(N + 3); v[de.get(h.lower(), N - 1)] = 1; v[N:] = real(h); return v
    prismas.rgb = rgb; hoy = [None]; MECHONES = []; DE = {}
    loft0, cara0 = prismas.Modelo.loft, prismas.Modelo.cara
    def lugar():
        f = sys._getframe(2)
        while f:
            if f.f_code.co_name in LUGARES: return f.f_code.co_name
            f = f.f_back
        return ''
    def loft(s, secs, *a, **k):
        q = [np.asarray(x, float) for x in secs]; antes = hoy[0]; hoy[0] = len(MECHONES); MECHONES.append((s.act, lugar(), q[0].mean(0), q[-1].mean(0), len(q[0]), float(np.linalg.norm(q[-1] - q[-1].mean(0), axis=1).max()))); r = loft0(s, secs, *a, **k); hoy[0] = antes; return r
    def cara(s, pts, nor, col, mat): cara0(s, pts, nor, col, mat); DE[id(s.piezas[s.act]['caras'][-1])] = -1 if hoy[0] is None else hoy[0]
    prismas.Modelo.loft, prismas.Modelo.cara = loft, cara
    import maine_coon_vivo as G; m = G.construir(False, luz_=0); D = {}
    for n in m.orden:
        F = m.piezas[n]['caras']
        if not F: continue
        W = np.zeros((len(F), N + 3))
        for i, f in enumerate(F):
            c = np.asarray(f[2], float)
            if len(c) == 3: W[i, N - 1] = 1; W[i, N:] = c                                                              # un blanco puesto a mano (las luces)
            else: W[i] = c
        D[n] = dict(casillas=W[:, :N], rgb=W[:, N:], mechon=np.array([DE[id(f)] for f in F]), centro=np.array([f[0].mean(0) for f in F]), mat=[f[3] for f in F])
    pickle.dump(dict(piezas=D, mechones=[dict(pieza=p, lugar=l, raiz=a*G.ESCALA, punta=b*G.ESCALA, lados=k, pelo=k == 4 and r < 1e-6) for p, l, a, b, k, r in MECHONES], escala=G.ESCALA, orden=list(m.orden), pivotes={n: m.piezas[n]['pivote'] for n in m.orden}), open(sal, 'wb'))


def mapa():
    """El mapa de casillas, guardado hasta que cambie el modelo."""
    h = hashlib.md5(b''.join(open(os.path.join(AQUI, f + '.py'), 'rb').read() for f in FUENTES[:-1]) + _armar_mapa.__code__.co_code).hexdigest()[:12]; f = os.path.join(tempfile.gettempdir(), f'maine_coon_mapa_{h}.pkl')
    if not os.path.exists(f): subprocess.run([sys.executable, os.path.abspath(__file__), '--mapa=' + f + '.x'], check=True); os.replace(f + '.x', f)
    return pickle.load(open(f, 'rb'))


# ------------------------------------------------------------------------------ los colores para elegir
# Cada pelaje: seis tonos de la punta a la raíz, cuatro del pecho, los guantes y los calcetines, y tres de la nariz y las almohadillas. Las rayas y los ojos, tres.
# El primero de cada lista es el de siempre. El servidor guarda el número: lo nuevo va AL FINAL.
PELAJES = [
    ('Naranjo', '#ffd58e #f9ad4c #ec8426 #cb5f16 #8d3a10 #5a230d', '#fff6e6 #fbe6c2 #e8c997 #c39a64', '#ffbcae #ea8d88 #b4585e'),
    ('Arena', '#fff3d6 #f9e2b8 #eccd98 #d9b47c #b08a58 #846241', '#ffffff #fdf3e2 #eddcc2 #c9b291', '#ffc4b6 #eb9a92 #b5655f'),
    ('Miel', '#ffef9c #ffd850 #f5b721 #d9930f #9b650e #66400b', '#fffbe8 #fdf0c4 #ecd592 #c4a55e', '#ffbfae #ea9084 #b45c58'),
    ('Fuego', '#ffa56b #f7703d #dd4a21 #b63217 #7f1f11 #52130c', '#fff3e8 #fbdfc9 #e9bd9e #c18a69', '#ffb4a6 #e88178 #a94b4c'),
    ('Chocolate', '#cfa27a #ad7c55 #8c5b39 #6e432a #4a2a19 #301b11', '#fff4e4 #f4dfc4 #dcc09c #b08d67', '#e0a596 #bb7a70 #7f4a48'),
    ('Gris', '#c6cedb #a5afc0 #8590a4 #687388 #495268 #333a4d', '#ffffff #eff2f7 #d5dbe6 #a0a9ba', '#d9b2b5 #ab868d #725a63'),
    ('Negro', '#6d6978 #4f4c5a #3a3743 #2b2932 #1d1b22 #131117', '#ffffff #eaecf3 #cbcfdc #969baf', '#806f76 #5b4e56 #3c323a'),
    ('Blanco', '#ffffff #fbfcff #f0f3fa #dfe4ef #c3cadd #a2aac3', '#ffffff #fdfaf8 #efe9e6 #cdc5c4', '#ffc8c6 #f09ea4 #bd6b77'),
    ('Azul', '#9dbdf5 #6b92e2 #4a6fc8 #3654a3 #243a76 #18264f', '#ffffff #e6eefc #c3d2f0 #8da1cc', '#c7b0d8 #9680b4 #62527f'),
    ('Morado', '#e2c2ff #c296f5 #9f6dde #7f4dbd #573288 #3a205e', '#ffffff #f3e9ff #d9c6f0 #a792c6', '#f3b5dd #c582b4 #83507c'),
    ('Menta', '#c9f5d6 #8fe0ad #5dc48b #3f9f70 #28704e #184a35', '#ffffff #edfbf1 #cbead6 #93bda5', '#f7bfb6 #d18f8a #925c5c'),
    ('Rosado', '#ffe0ec #ffbcd5 #f993ba #df6e9b #a34a70 #702f4c', '#ffffff #fff0f5 #f5d3e0 #cf9fb3', '#ffb3c1 #e87f95 #ab4d65'),
]
RAYAS = [
    ('Tizón', '#8d3a10 #5a230d #29120b'), ('Negro', '#403d49 #26242c #100f13'), ('Blanco', '#ffffff #eef1f8 #cbd1e1'), ('Gris', '#8e98ab #646e82 #3c4456'),
    ('Café', '#80502f #54301c #2d180e'), ('Crema', '#ffedc6 #ecca8c #bb925a'), ('Dorado', '#ffd23f #de9d16 #905d0b'), ('Rojo', '#e64a2d #ac2718 #5e110c'),
    ('Azul', '#5290f2 #2d58bc #172c69'), ('Morado', '#a862f2 #7032b9 #3c1869'), ('Turquesa', '#45d6d3 #21959b #104d57'), ('Rosado', '#ff97c2 #dc5890 #822c53'),
]
#       borde de arriba a la luz de abajo: luz, medio, borde. Dos juegos = un ojo de cada color (el de su izquierda primero)
OJOS = [
    ('Ámbar', '#ffdf62 #ffb72d #fb8c1c'), ('Amarillo', '#fff98c #ffe733 #e0b00c'), ('Verde', '#ccff80 #7fe34d #2fa33b'), ('Turquesa', '#b8fff1 #52e6d2 #149c9a'),
    ('Celeste', '#c2f2ff #67c8ff #2b82e4'), ('Violeta', '#ecc8ff #bc80ff #7c42e4'), ('Rojo', '#ff9f8a #ff4d38 #bc181c'), ('Plata', '#ffffff #d3dce9 #93a1b7'),
    ('Ámbar y celeste', '#c2f2ff #67c8ff #2b82e4', '#ffdf62 #ffb72d #fb8c1c'), ('Celeste y verde', '#ccff80 #7fe34d #2fa33b', '#c2f2ff #67c8ff #2b82e4'),
]
# Pecho, guantes y calcetines: 0 como diga el modelo de rayas (claros, salvo en Antifaz y Mapache), 1 claro, 2 del pelaje, 3 negro, 4 del color de las rayas
CLAROS = [('Claros', (0, 0, 0)), ('Del pelaje', (2, 2, 2)), ('Negros', (3, 3, 3)), ('Solo el pecho', (1, 2, 2)), ('Solo las patas', (2, 1, 1)), ('Patas negras', (1, 3, 3)), ('Patas a rayas', (1, 4, 4))]
NEGRO = '#4f4b5b #393643 #27252e #17151c'
NARICES = [('La de siempre', None), ('Rosada', '#ffbcae #ea8d88 #b4585e'), ('Negra', '#5f5863 #38333c #1c191f'), ('Café', '#b67f60 #84533c #4c2d20'), ('Ladrillo', '#ea8b6e #c25b45 #7c3128'), ('Lila', '#d9c3ee #a98bc9 #6b4f8c')]
# Lo que cambia la forma: qué mallas se ponen (maine_coon_vivo.py las deja en ranuras aparte). La primera es la de siempre
MARCAS = [('Cicatriz y mordisco', ('var_cicatriz', 'sin_armadura_cic', 'var_mordida')), ('Solo cicatriz', ('var_cicatriz', 'sin_armadura_cic', 'var_sana')), ('Solo mordisco', ('sin_armadura_lisa', 'var_mordida')), ('Sin marcas', ('sin_armadura_lisa', 'var_sana'))]
MELENAS = [('Suelta', ()), ('Dos trenzas', ('var_trenzas',)), ('Trenza atrás', ('var_trenza_atras',)), ('Tres trenzas', ('var_trenzas', 'var_trenza_atras'))]
hexa = lambda h: np.array([int(h[i:i + 2], 16)/255 for i in (1, 3, 5)])
tonos = lambda t: np.array([hexa(h) for h in t.split()])


# ------------------------------------------------------------------------------ de qué es cada cara
FIJO, PELO, PIEL, IRIS_D, IRIS_I = range(5)                      # clases
MANTO, RAYA, CLARO = 1, 2, 3                                    # papeles del pelo
PECHO, GUANTES, CALCETINES = 1, 2, 3                            # zonas de lo claro que se eligen aparte. En la piel: 1 nariz y almohadillas, 0 el lado de adentro de las orejas
SIN = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'OvilloG', 'Hebra')
srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
LUM = np.array([.30, .59, .11])


def zonas(m, M=None):
    """Por pieza: clase de cada cara, qué tan honda está en su degradado (0 punta, 1 raíz), cuánta luz le toca, cuánto tiene de claro y su papel en cada modelo de rayas."""
    M = M or mapa(); T = M['mechones']; D = {}
    for n in m.orden:
        F = m.piezas[n]['caras']; d = M['piezas'].get(n)
        if d is None or n.startswith(SIN): continue
        assert len(F) == len(d['mat']), n
        w = d['casillas']/np.maximum(1e-9, d['casillas'].sum(1, keepdims=True)); rr = d['rgb']/np.maximum(1e-9, d['casillas'].sum(1, keepdims=True)); k = len(F); O, C, K, U = w[:, :7].sum(1), w[:, 7:11].sum(1), w[:, 11:14].sum(1), w[:, 14:17].sum(1)
        ho = (w[:, :7] @ np.arange(7))/np.maximum(1e-9, O); hc = (w[:, 7:11] @ np.arange(4))/np.maximum(1e-9, C); cl = np.zeros(k, int); t = np.zeros(k); wc = np.zeros(k); pa = np.zeros((k, len(DIBUJOS)), int); zo = np.zeros(k, int)
        base = [q.split('|')[0] for q in d['mat']]; ran = [(q.split('|') + [''])[1] for q in d['mat']]; c = np.array([f[2] for f in F], float); s = np.clip((srgb(c) @ LUM)/np.maximum(1e-3, srgb(rr) @ LUM), .05, 1.98)
        for i in range(k):
            b, r, j = base[i], ran[i], d['mechon'][i]; q = T[j] if j >= 0 else None; lu = q['lugar'] if q else ''
            if r and not r.startswith(('sin_', 'var_')) and not (r == 'pantalones' and b == 'Pelo' and n.startswith('Canilla') and O[i] > .5): continue            # lo que se equipa no cambia (salvo el pelo que asoma entre las grebas)
            if b.startswith('Iris'): cl[i] = IRIS_D if n == 'OjoD' else IRIS_I; t[i] = ('IrisLuz', 'IrisMedio', 'Iris').index(b)/2; s[i] = 1; continue
            if K[i] > .5 and (n.startswith(('Nariz', 'Oreja', 'Pie', 'Mano', 'Garra')) and lu != 'cicatriz_viva'): cl[i] = PIEL; t[i] = (w[i, 11:14] @ np.arange(3))/K[i]/2; zo[i] = 0 if n.startswith('Oreja') else 1; continue
            if b != 'Pelo': continue
            if U[i] > .5 and (n.startswith(('Oreja', 'Cola'))): cl[i] = PELO; t[i] = 1.0; pa[i] = RAYA; continue
            if O[i] + C[i] < .5: continue
            cl[i] = PELO; wc[i] = C[i]/(O[i] + C[i])
            if wc[i] > .02:
                pa[i] = CLARO; t[i] = hc[i]/3*wc[i] + min(1, ho[i]/5)*(1 - wc[i]); bajo = d['centro'][i][1]/M['escala'] < .55
                zo[i] = PECHO if n.startswith(('Torso', 'Pecho', 'Cadera', 'Gola', 'Gorja', 'Cuello')) else CALCETINES if n.startswith(('Pie', 'Canilla', 'Muslo')) or (n.startswith('Garra') and bajo) else GUANTES if n.startswith(('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Garra', 'Antebrazo')) else 0
                continue
            pa[i] = RAYA if ho[i] >= 3.5 else MANTO; t[i] = ho[i]
        # un mechón entero es de una sola cosa: lo dice su punta
        for j in np.unique(d['mechon']):
            if j < 0: continue
            e = np.where((d['mechon'] == j) & (cl == PELO))[0]
            if not len(e): continue
            q = T[j]; ej = q['punta'] - q['raiz']; L2 = max(1e-9, ej @ ej); u = np.clip((d['centro'][e] - q['raiz']) @ ej/L2, 0, 1); solo = np.all(pa[e, 0] != CLARO)
            if solo and q['pelo'] and U[e].max() < .5: pa[e] = RAYA if ho[e][u.argmax()] >= 3.5 else MANTO
            if solo and q['lugar'] == 'rayas': pa[e] = RAYA
        h = t.copy(); o = (cl == PELO) & (pa[:, 0] != CLARO) & (U < .5); t[o] = np.where(pa[o, 0] == RAYA, np.clip((h[o] - 4)/2, 0, 1), np.clip(h[o]/5, 0, 1))
        D[n] = dict(clase=cl, t=t, luz=s, claro=wc, papel=pa, zona=zo, mechon=d['mechon'], centro=d['centro'])
    # los demás modelos de rayas: se decide mechón por mechón, mirando dónde está
    Q = _lugares(D, M)
    for x, (_, f) in enumerate(DIBUJOS):
        if f:
            r = f(Q)
            for n, (a, b) in Q['de'].items(): D[n]['papel'][:, x] = np.where(D[n]['clase'] == PELO, r[a:b], 0)
    return D


def _lugares(D, M):
    """Todas las caras juntas, cada una con el punto donde se la mira (el de su mechón entero), en medidas del modelo sin achicar."""
    from maine_coon import HOMBRO, CODO, MUNECA, INGLE, RODILLA, TOBILLO
    e = M['escala']; T = M['mechones']; L = []; de = {}; k = 0
    for n, z in D.items(): de[n] = (k, k + len(z['t'])); k += len(z['t'])
    j = np.concatenate([z['mechon'] for z in D.values()]); ce = np.concatenate([z['centro'] for z in D.values()])/e; pieza = np.concatenate([[n]*len(z['t']) for n, z in D.items()]); R = np.array([q['raiz'] for q in T] + [[0, 0, 0]])/e; P = np.array([q['punta'] for q in T] + [[0, 0, 0]])/e
    pelo = np.array([q['pelo'] for q in T] + [False])[j]; lu = np.array([q['lugar'] for q in T] + [''])[j]; ej = P[j] - R[j]; u = np.clip(((ce - R[j])*ej).sum(1)/np.maximum(1e-9, (ej*ej).sum(1)), 0, 1); p = np.where(pelo[:, None], R[j]*.40 + P[j]*.60, ce)
    q = dict(de=de, j=j, pieza=pieza, lugar=lu, pelo=pelo, u=u, p=p, raiz=np.where(pelo[:, None], R[j], ce), p0=np.concatenate([z['papel'][:, 0] for z in D.values()]), t=np.concatenate([z['t'] for z in D.values()]))
    q['atras'] = np.degrees(np.abs(np.arctan2(p[:, 0], -(p[:, 2] - .005))))                                             # 0 en el espinazo, 180 en el pecho
    def tramo(A, B, C):
        """A lo largo de un brazo o una pierna: 0 arriba, 1 en el codo, 2 en la muñeca; y hacia dónde mira ese lado."""
        o = np.zeros(len(p)); w = np.zeros((len(p), 3)); m = np.full(len(p), 9.0)
        for sg in (1, -1):
            S = np.array([sg, 1, 1.0])
            for i, (a, b) in enumerate(((A*S, B*S), (B*S, C*S))): v = b - a; x = np.clip(((q['raiz'] - a) @ v)/(v @ v), 0 if i else -.3, 1 if not i else 1.3); g = q['raiz'] - a - x[:, None]*v; h = np.linalg.norm(g, axis=1); z = h < m; m[z] = h[z]; o[z] = i + x[z]; w[z] = g[z]/np.maximum(1e-6, h[z, None])
        return o, w
    q['brazo'], q['mira_b'] = tramo(HOMBRO, CODO, MUNECA); q['pierna'], q['mira_p'] = tramo(INGLE, RODILLA, TOBILLO)
    from maine_coon_vivo import curva_cola; f = curva_cola(); X = np.array([f(x) for x in np.linspace(0, 1, 120)]); q['cola'] = np.linspace(0, 1, 120)[((q['raiz'][:, None] - X[None])**2).sum(-1).argmin(1)] if len(p) < 40000 else np.concatenate([np.linspace(0, 1, 120)[((x[:, None] - X[None])**2).sum(-1).argmin(1)] for x in np.array_split(q['raiz'], 12)])
    es = lambda *a: np.array([x.startswith(a) for x in pieza]); q['es'] = dict(cola=es('Cola'), cabeza=es('Cabeza', 'Hocico', 'Mandibula', 'Parpado', 'Feliz', 'Ceja', 'Cuello', 'Arrugas'), oreja=es('Oreja'), melena=es('Gola', 'Gorja', 'Nuca', 'Patilla'), jopo=es('Copete'), brazo=es('Brazo', 'Antebrazo'), hombro=es('Hombr'), mano=es('Mano', 'Dedos', 'Puntas', 'Garra', 'Pulgar'),
                   pierna=es('Muslo', 'Canilla'), pie=es('Pie'), torso=es('Torso', 'Pecho', 'Cadera'), trenza=es('Trenza')); q['es']['garra_pie'] = es('Garra') & (p[:, 1] < .3); return q


def de_cara(zi):
    """Lo de una cara, para maine_coon_juego.py: (mechón, [hondura, luz, claro], [clase, zona, papel en cada modelo de rayas...])."""
    if zi is None: return -1, (0, 1, 0), (0,)*(2 + len(DIBUJOS))
    z, i = zi; return int(z['mechon'][i]), (z['t'][i], z['luz'][i], z['claro'][i]), (z['clase'][i], z['zona'][i], *z['papel'][i])
def ojo_lejos(n, l, iris):
    """Los ojos de la malla de lejos, que van dibujados aparte."""
    v = np.zeros((n, 2 + len(DIBUJOS)), int); v[:, 0] = (IRIS_D if l == 'D' else IRIS_I) if iris else FIJO; return np.repeat([[.5, 1, 0]], n, 0), v
def empacar(x, v):
    """UV2 de cada vértice: en x, su papel en cada modelo de rayas (dos bits cada uno, hasta nueve modelos) y la zona (dos bits); en y, hondura (8 bits), luz (8), clase (3) y cuánto
    tiene de claro (4). Un número de 32 bits con coma guarda enteros exactos hasta 16 millones, así que no se pierde nada."""
    assert len(DIBUJOS) <= 9
    q = lambda a, k: np.clip(np.round(a), 0, k).astype(np.int64); a = sum(v[:, 2 + k].astype(np.int64) << 2*k for k in range(len(DIBUJOS))) | v[:, 1].astype(np.int64) << 18; b = q(x[:, 0]*255, 255) | q(x[:, 1]*127.5, 255) << 8 | v[:, 0].astype(np.int64) << 16 | q(x[:, 2]*15, 15) << 19
    a[v[:, 0] == FIJO] = 0; b[v[:, 0] == FIJO] = 0; return np.stack([a, b], 1).astype(np.float32)
def para_el_juego(base):
    """Los colores para elegir, como los usa el juego. base: cuánto se oscurece el pelo por su material."""
    r = lambda t, k=1.0: [[round(float(x)*k, 4) for x in c] for c in tonos(t)]
    return dict(pelaje=[dict(n=n, c=r(a, base) + r(b, base) + r(c, base), muestra=r(a)[2]) for n, a, b, c in PELAJES], raya=[dict(n=n, c=r(a, base), muestra=r(a)[1]) for n, a in RAYAS], dibujo=[dict(n=n) for n, _ in DIBUJOS], ojo=[dict(n=q[0], c=r(q[1]) + r(q[-1]), muestra=[r(q[1])[1], r(q[-1])[1]]) for q in OJOS],
                claro=[dict(n=n, z=list(z)) for n, z in CLAROS], negro=r(NEGRO, base), nariz=[dict(n=n, **(dict(c=r(a, base)) if a else {})) for n, a in NARICES], marca=[dict(n=n, v=list(v)) for n, v in MARCAS], melena=[dict(n=n, v=list(v)) for n, v in MELENAS])


def escala_de(A, t): x = np.clip(t, 0, 1)*(len(A) - 1); i = np.minimum(np.asarray(x).astype(int), len(A) - 2); f = np.asarray(x - i)[..., None]; return A[i]*(1 - f) + A[i + 1]*f
def paleta_zona(que, man, cla, ray):
    """Los cuatro tonos de una zona según lo que se eligió (CLAROS)."""
    return cla if que == 1 else escala_de(man, np.array([.14, .32, .50, .70])) if que == 2 else tonos(NEGRO) if que == 3 else escala_de(ray, np.array([0, .33, .67, 1]))
def pintar(z, pelaje=0, raya=0, dibujo=0, ojo=0, claro=0, nariz=0):
    """El color (sRGB, sin la base del material) de cada cara, como lo hace el juego. z: lo de una pieza en zonas()."""
    P, R, J = PELAJES[pelaje], RAYAS[raya], OJOS[ojo]; man, cla, pie, ray, iris = tonos(P[1]), tonos(P[2]), tonos(P[3]), tonos(R[1]), [tonos(J[1]), tonos(J[-1])]; esc = escala_de
    t = z['t'].copy(); pa = z['papel'][:, dibujo]; p0 = z['papel'][:, 0]; k = (p0 == RAYA) & (pa != RAYA); t[k] = .10 + .60*t[k]
    m = esc(man, t); c = np.where((pa == RAYA)[:, None], esc(ray, t), m); w = z['claro'][:, None]; c = np.where((pa == CLARO)[:, None], m*(1 - w) + esc(cla, t)*w, c)
    for q, que in zip((PECHO, GUANTES, CALCETINES), CLAROS[claro][1]):
        if que: c = np.where(((z['zona'] == q) & (z['clase'] == PELO))[:, None], m*(1 - w) + esc(paleta_zona(que, man, cla, ray), t)*w, c)
    for q, A in ((PIEL, pie), (IRIS_D, iris[0]), (IRIS_I, iris[1])): c = np.where((z['clase'] == q)[:, None], esc(A, t), c)
    if nariz: c = np.where(((z['clase'] == PIEL) & (z['zona'] == 1))[:, None], esc(tonos(NARICES[nariz][1]), t), c)
    return c*z['luz'][:, None]


# ------------------------------------------------------------------------------ los modelos de rayas
def _pone(Q, si, tambien_claro=None):
    """Raya donde `si`; lo demás, pelaje. Lo claro (pecho, hocico, guantes, calcetines) queda claro, salvo donde se diga."""
    r = np.where(si | ((Q['lugar'] == 'trenza_gorda') & (Q['p0'] == RAYA)), RAYA, MANTO); c = Q['p0'] == CLARO; r[c] = CLARO
    if tambien_claro is not None: r[c & tambien_claro] = RAYA
    return r

def _hacia(Q, w):
    """Cuánto mira un mechón de brazo o pierna hacia afuera y atrás: 1 de lleno, -1 hacia el cuerpo."""
    p = Q['raiz']; v = w[:, 0]*np.sign(p[:, 0])*.80 - w[:, 2]*.60; return np.clip(v, -1, 1)

def tigre(Q):
    """Rayas de tigre: nacen en el espinazo y bajan en punta por los costados; en brazos y piernas van por fuera y no dan la vuelta; y le cruzan la melena."""
    E, p, a = Q['es'], Q['raiz'], Q['atras']; fr = lambda x: x - np.floor(x); y = p[:, 1]; lado = np.degrees(np.arctan2(p[:, 0], -p[:, 2])); osc = Q['p0'] == RAYA
    hasta = np.interp(y, (.74, .80, .87, .93, .99, 1.06, 1.14, 1.22), (70, 105, 80, 118, 95, 112, 90, 80)); si = E['torso'] & osc & (a < hasta); si |= E['torso'] & (a < 8)
    si |= (E['brazo'] | E['hombro']) & osc & (_hacia(Q, Q['mira_b']) > -.15); si |= E['pierna'] & osc & (_hacia(Q, Q['mira_p']) > -.15); si |= E['hombro'] & Q['pelo'] & (np.abs(fr(Q['p'][:, 2]/.130 + .5) - .5) < .16)
    si |= E['cola'] & ((fr(Q['cola']*7.2 + .02) > .70) | (Q['cola'] > .90)); si |= E['melena'] & (Q['p0'] != CLARO) & (np.abs(fr(lado/36 + .5) - .5) < .20); si |= E['jopo'] & (np.abs(p[:, 0]) < .030)
    si |= (Q['lugar'] == 'rayas') | (Q['lugar'] == 'ceja') | (E['oreja'] & osc); si |= E['cabeza'] & (Q['lugar'] == 'pelusa') & osc; return _pone(Q, si)

def leopardo(Q):
    """Manchas: mechones oscuros sueltos y bien repartidos. Se eligen al azar, pero nunca dos pegados."""
    E = Q['es']; import random as _r; az = _r.Random(12); lejos = np.where(E['cabeza'], .098, np.where(E['cola'], .128, np.where(E['melena'] | E['jopo'], .150, .138))); usa = {}
    for i in np.where(Q['pelo'] & (Q['p0'] != CLARO) & (Q['p0'] > 0))[0]: usa.setdefault(int(Q['j'][i]), i)
    L = list(usa.items()); az.shuffle(L); P = np.zeros((0, 3)); van = []
    for j, i in L:
        if len(P) and np.linalg.norm(P - Q['p'][i], axis=1).min() < lejos[i]: continue
        P = np.vstack([P, Q['p'][i]]); van.append(j)
    return _pone(Q, np.isin(Q['j'], van) | (Q['lugar'] == 'ceja') | (E['cola'] & (Q['cola'] > .93)) | (E['oreja'] & (Q['p0'] == RAYA)))

# dónde va cada parche: (centro, radio), en medidas del modelo. En el pecho, ninguno
PARCHES = [((.24, 1.84, .22), .255), ((.24, 2.02, .02), .20), ((-.30, 1.42, -.20), .30), ((.30, 1.12, -.16), .26), ((-.55, 1.08, .00), .16), ((.66, .92, .02), .13), ((-.10, .86, -.22), .17), ((.24, .58, .08), .20), ((-.24, .42, .02), .15), ((.06, .66, -.46), .17), ((.60, .92, -.66), .20), ((-.22, 1.72, -.22), .17), ((-.36, 1.34, .10), .13)]
def parches(Q):
    """Parches grandes, como una vaca: uno le cubre un ojo y la oreja."""
    p = Q['p']; E = Q['es']; si = np.zeros(len(p), bool); ojo = np.linalg.norm(p - np.array(PARCHES[0][0]), axis=1) < PARCHES[0][1]
    for c, r in PARCHES: si |= np.linalg.norm(p - np.array(c), axis=1) < r
    muzzle = np.array([x.startswith(('Hocico', 'Mandibula', 'Bigotes')) for x in Q['pieza']]); si |= E['cola'] & (Q['cola'] > .90); return _pone(Q, si | (E['oreja'] & (Q['p0'] == RAYA)), E['cabeza'] & ojo & ~muzzle & (Q['lugar'] != 'ojo_vivo') & (p[:, 0] > .07))

def antifaz(Q):
    """Oscuro solo en las puntas, como un siamés: careta, orejas, manos, pies y cola."""
    E, p = Q['es'], Q['p']; cara = np.linalg.norm((p - np.array([0, 1.745, .40]))/np.array([.275, .185, .24]), axis=1) < 1
    si = E['cola'] | E['oreja'] | (E['brazo'] & (Q['brazo'] > 1.10)) | (E['pierna'] & (Q['pierna'] > 1.05)) | (E['cabeza'] & cara) | (Q['lugar'] == 'ceja'); return _pone(Q, si, E['mano'] | E['garra_pie'] | E['pie'] | (E['brazo'] & (Q['brazo'] > 1.10)) | (E['pierna'] & (Q['pierna'] > 1.05)) | (E['cabeza'] & cara & (p[:, 1] > 1.675)))

def mapache(Q):
    """De ahí les viene el nombre: a los Maine Coon los creían hijos de gato y mapache. Antifaz de bandido, cola de anillos anchos, guantes y botas oscuros."""
    E, p = Q['es'], Q['p']; fr = lambda x: x - np.floor(x); x = np.abs(p[:, 0]); ban = E['cabeza'] & (np.abs(p[:, 1] - (1.795 - .16*np.maximum(0, x - .16))) < .098 - .05*np.clip((x - .26)/.12, 0, 1)) & (p[:, 2] > .10) & (x > .055)
    si = ban | (E['cola'] & ((fr(Q['cola']*4.6 + .10) < .50) | (Q['cola'] > .92))) | (E['brazo'] & (Q['brazo'] > 1.45)) | (E['pierna'] & (Q['pierna'] > 1.38)) | (E['oreja'] & (Q['p0'] == RAYA)) | (E['jopo'] & (np.abs(p[:, 0]) < .026)) | (E['torso'] & (Q['atras'] < 14))
    return _pone(Q, si, E['mano'] | E['garra_pie'] | E['pie'] | (E['brazo'] & (Q['brazo'] > 1.45)) | (E['pierna'] & (Q['pierna'] > 1.38)) | (ban & (Q['lugar'] != 'ojo_vivo')))

def espinazo(Q):
    """Una franja ancha de la frente a la punta de la cola."""
    E, p, a = Q['es'], Q['p'], Q['atras']; x = np.abs(p[:, 0]); si = E['jopo'] & (x < .085) | (E['melena'] & (a < 30) & (p[:, 2] < 0)) | (E['torso'] & (a < 30)) | ((Q['lugar'] == 'melena_lomo') & (a < 30)) | (E['cabeza'] & (x < .075) & (p[:, 1] > 1.88))
    from maine_coon_vivo import curva_cola; f = curva_cola(); arriba = np.array([0, .75, -.66]); eje = np.array([f(c) for c in np.round(Q['cola'], 2)]) if False else None
    return _pone(Q, si | (E['cola'] & (((Q['raiz'] - _eje_cola(Q)) @ arriba) > .012)) | (E['cola'] & (Q['cola'] > .90)))
def _eje_cola(Q):
    from maine_coon_vivo import curva_cola; f = curva_cola(); X = np.array([f(x) for x in np.linspace(0, 1, 120)]); return X[np.clip(np.round(Q['cola']*119).astype(int), 0, 119)]

def ahumado(Q):
    """Cada mechón, claro en la raíz y oscuro en la punta."""
    return _pone(Q, (Q['pelo'] & (Q['u'] > .52)) | (Q['lugar'] == 'ceja') | (Q['es']['oreja'] & (Q['p0'] == RAYA)))

def liso(Q): r = _pone(Q, np.zeros(len(Q['j']), bool)); r[r == RAYA] = MANTO; return r

DIBUJOS = [('Atigrado', None), ('Tigre', tigre), ('Leopardo', leopardo), ('Parches', parches), ('Antifaz', antifaz), ('Mapache', mapache), ('Espinazo', espinazo), ('Ahumado', ahumado), ('Liso', liso)]


if __name__ == '__main__':
    a = next((q for q in sys.argv[1:] if q.startswith('--mapa=')), None)
    if a: _armar_mapa(a[7:])
