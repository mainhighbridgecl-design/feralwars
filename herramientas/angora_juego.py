"""El Angora jugable, listo para el juego: arte3d/vivos/gato_angora/.

    python3 herramientas/angora_juego.py [--horno=/tmp/angora.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos

    modelo.glb    su cuerpo, los ojos, la ropa y el cayado del Clérigo (su clase de siempre) y las animaciones de todos: gestos, dormir, caer...
    mago.glb      la ropa y el bastón del Mago, con sus propias animaciones. Mismo esqueleto: personaje_vivo.gd se lo suma cuando es de esa clase
    arquero.glb   lo mismo del Arquero
    efectos.glb   las piezas de los milagros del Clérigo (angora_milagros.py)
    datos.json    medidas, los colores de cada clase en cada rareza («rampas»), qué suena y qué gestos llevan piezas sueltas

Las mismas mallas y los mismos nombres que los demás (ver maine_coon_juego.py y golden_retriever_juego.py), para que juego3d/jugador/personaje_vivo.gd lo vista igual.
"""
import json, os, pickle, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angora_vivo as G


class Cinta:
    """Una animación ya calculada, apretada: por cuadro y por pieza, giro, lugar y escala. Los cuadros en diccionarios ocupaban veinte veces más."""
    def __init__(s, z, T, reposo):
        s.T, s.n = T, sorted({n for p in z for n in p}); F, N = len(z), len(s.n); s.r, s.t, s.e = np.full((F, N, 3, 3), np.nan, np.float32), np.full((F, N, 3), np.nan, np.float32), np.full((F, N, 3), np.nan, np.float32); ix = {n: i for i, n in enumerate(s.n)}
        for f, p in enumerate(z):
            for n, q in p.items():
                if 'r' in q: s.r[f, ix[n]] = q['r']
                if q.get('t') is not None: s.t[f, ix[n]] = q['t']
                if 's' in q: s.e[f, ix[n]] = q['s']
        s.hay = [~np.isnan(a).reshape(F, N, -1).any(2).any(0) for a in (s.r, s.t, s.e)]                                # la que en algún cuadro no dice nada va con su reposo: abajo se rellena
        for a, h, d in ((s.r, s.hay[0], lambda n: np.eye(3)), (s.t, s.hay[1], lambda n: 0.0), (s.e, s.hay[2], reposo.get)):
            for i in np.where(~h)[0]:
                k = np.isnan(a[:, i]).reshape(F, -1).any(1)
                if not k.all(): a[k, i] = d(s.n[i]); h[i] = True
    def __call__(s, t):
        k = len(s.r) - 1; f = min(k, max(0, int(round(t/s.T*k)))); o = {}
        for i, n in enumerate(s.n):
            q = {}
            if s.hay[0][i]: q['r'] = s.r[f, i]
            if s.hay[1][i]: q['t'] = s.t[f, i]
            if s.hay[2][i]: q['s'] = s.e[f, i]
            if q: o[n] = q
        return o

def hornea(ruta):
    """Arma el modelo, calcula todas las animaciones y guarda solo las animaciones: el modelo se puede cambiar sin volver a calcularlas."""
    t0 = time.time(); m = G.construir(True, luz_=0); L = []; re = {n: q['escala'] for n, q in m.piezas.items()}
    while m.clips: n, T, f, fps = m.clips.pop(0); k = max(1, int(round(T*fps))); L.append((n, T, Cinta([f(T*j/k) for j in range(k + 1)], T, re), fps))
    pickle.dump(dict(clips=L, de_quien=m.de_quien), open(ruta, 'wb')); print(len(L), 'animaciones', '%.1f s' % sum(q[1] for q in L), 'horneadas en %.0f s' % (time.time() - t0), os.path.getsize(ruta)//2**20, 'MB', flush=True); return dict(clips=L, de_quien=m.de_quien)


# ------------------------------------------------------------------------------ qué va en cada archivo, y cuánto detalle lleva
import al_juego as A, angora as AN, angora_adornos as AD, angora_ojos as OJ, angora_ropa as RO
import maine_coon_juego as EL
from maine_coon_juego import color_final
from aligerar import caras_vistas
from prismas import color8
CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'gato_angora'); ARCHIVO = {'clerigo': 'modelo', 'mago': 'mago', 'arquero': 'arquero'}; TONOS = 5; RAREZAS = ('normal', 'superior', 'epico', 'legendario'); NADIE = G.NADIE
# ranura -> triángulos de cada malla (cerca, media, lejos)
BASE = {'': (15600, 6700, 1950), 'sin_armadura': (7000, 2900, 800), 'sin_pantalones': (3000, 1250, 320), 'sin_zapatos': (2300, 900, 150), 'sin_casco': (2300, 950, 270), NADIE: (700, 300, 80)}
CUENTA = {'clerigo': {'armadura': (8400, 3500, 900), 'pantalones': (3500, 1400, 360), 'zapatos': (1300, 480, 90), 'casco': (2000, 800, 230), 'arma': (2100, 820, 260), 'con_armadura': (3000, 1250, 330), 'con_casco': (2100, 900, 260), 'con_zapatos': (1500, 600, 110)},
          'mago': {'armadura': (6200, 2600, 720), 'pantalones': (4700, 1850, 440), 'zapatos': (1300, 500, 110), 'casco': (2700, 1100, 290), 'arma': (1800, 700, 230), 'con_armadura': (3000, 1250, 330), 'con_casco': (1500, 640, 190), 'con_zapatos': (900, 360, 80)},
          'arquero': {'armadura': (9000, 3700, 960), 'pantalones': (3600, 1450, 380), 'zapatos': (1700, 660, 130), 'casco': (3000, 1200, 310), 'arma': (3000, 1150, 330), 'con_armadura': (2100, 880, 240), 'con_casco': (300, 130, 50), 'con_pantalones': (1900, 780, 210)}}
ADORNOS = {'armadura_epico': (320, 200, 100), 'casco_epico': (190, 120, 60), 'arma_epico': (240, 130, 60), 'armadura_legendario': (2920, 1150, 640), 'casco_legendario': (1500, 640, 200), 'zapatos_legendario': (288, 140, 60)}
PESO_OJOS = {n + l: w for n, w in (('Pupila', 3.0), ('PupilaG', 2.6), ('Ojo', 2.6), ('Parpado', 2.0), ('ParpadoB', 1.6), ('Feliz', 1.8), ('Sereno', 1.8), ('Ceja', 1.4)) for l in 'DI'}
QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'ManoD', 'ManoI', 'MusloD', 'MusloI', 'AlaD', 'AlaI', 'AlaPD', 'AlaPI', 'Lucero', 'Brasa', 'Cristal', 'Chispazo', 'Arco', 'Flecha', 'DedosD', 'DedosI')      # huesos que el juego busca por su nombre

def ranura(r, c):
    """El nombre que esa ranura del modelo lleva en el juego para la clase c, o None si esa clase no la usa. «con_armadura» y «con_armadura_mago» son una sola malla: con_armadura_mago."""
    x = G.SUF[c]; q = r.split('_')
    if r in ('', NADIE) or q[0] == 'sin': return r if c == 'clerigo' else None
    de = next((k for k in ('mago', 'arquero', 'suya') if k in q), None); base = '_'.join(k for k in q if k not in ('mago', 'arquero', 'suya'))
    if q[0] == 'con': return base + x if de is None or de == (c if c != 'clerigo' else 'suya') else None
    if (de or 'clerigo') != c: return None
    a = next((k for k in ('_epico', '_legendario') if base.endswith(k)), ''); return base[:len(base) - len(a)] + x + a
def cuentas(c): x = G.SUF[c]; return {**(BASE if c == 'clerigo' else {}), **{k + x: v for k, v in CUENTA[c].items()}, **{(lambda p: p[0] + x + '_' + p[1])(k.split('_')): v for k, v in ADORNOS.items()}}

# ------------------------------------------------------------------------------ las rarezas
def _srgb(c): return [round(float(x), 4) for x in np.asarray(color8([(*c, 1.0)])[0][:3], float)/255*EL.srgb(np.array([.57]*3))]
def rampas():
    """{clase: {rareza: 40 colores}}: ocho familias de cinco tonos, como quedan en el juego. Las que una clase no usa van repetidas."""
    L = {}
    for c in G.CLASES:
        for r in RAREZAS:
            RO.pal(r, c); q = []
            for f, n in RO.FAMILIAS[c].items():
                T = np.array(getattr(RO, f) if len(f) > 1 else [getattr(RO, f'{f}{i}') for i in range(n)], float); q += [_srgb(t) for t in np.stack([np.interp(np.linspace(0, n - 1, TONOS), np.arange(n), T[:, k]) for k in range(3)], 1)]
            L.setdefault(c, {})[r] = q + q[-5:]*(8 - len(RO.FAMILIAS[c]))
    RO.pal(); return L
def marcas():
    """El modelo armado con una paleta que en vez de colores trae marcas: (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature."""
    pal = RO.pal
    def pinta(r='superior', clase=None):
        pal()
        if clase:
            q = {k: RO.DISENO[k] for k in RO.DISENO}
            for i, (f, n) in enumerate(RO.FAMILIAS[clase].items()): q[f] = tuple(.5*np.array([k/(n - 1), (i + 1)/8, 1.0]) for k in range(n))
            RO.pone(q, G)
    RO.pal = pinta
    try: return G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
def roles(m):
    """{cara: (familia, tono de 0 a 1)} de todo lo que se equipa. m: el modelo recién armado, antes de juntar piezas."""
    q = marcas(); L = {}; tot = {}; mal = []
    for n in m.orden:
        a, b = m.piezas[n]['caras'], q.piezas[n]['caras']
        if len(a) != len(b): mal.append(n); continue
        for f, g in zip(a, b):
            r = G.ranura_de(f[3])
            if not r or r.startswith(('sin_', 'con_')) or r.endswith(('_epico', '_legendario')): continue
            c = np.asarray(g[2], float); ar = np.linalg.norm(np.cross(np.asarray(f[0][1]) - f[0][0], np.asarray(f[0][-1]) - f[0][0])); cl = next((k for k in ('mago', 'arquero') if k in r), 'clerigo')
            if m.mats[f[3]]['emis'] is not None or c[2] < .04: tot['luz'] = tot.get('luz', 0) + ar; continue
            t, k = c[0]/c[2], c[1]/c[2]*8; ro = int(round(k))
            if abs(k - ro) > .10 or not 1 <= ro <= len(RO.FAMILIAS[cl]) or not -.03 <= t <= 1.03 or not .04 <= c[2] <= .62: tot['fijo'] = tot.get('fijo', 0) + ar; continue
            L[id(f)] = (ro, float(np.clip(t, 0, 1))); tot[(cl, ro)] = tot.get((cl, ro), 0) + ar
    s = sum(tot.values()); print('familias', {k: f'{100*v/s:.1f}%' for k, v in sorted(tot.items(), key=str)}, 'piezas que no calzan:', mal); return L

# ------------------------------------------------------------------------------ qué se cuida
def pesos():
    """Lo que hay que cuidar más al aligerar: la cara, lo que hace su silueta (orejas, cola, melena) y lo que se reconoce de cada clase."""
    la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor', 'Manta'))}
    P.update({**la(1.6, 'Sereno'), **la(1.45, 'Oreja'), **la(1.0, 'Patilla', 'Rubor'), **PESO_OJOS}, Dientes=4.0, DientesB=3.0, Nariz=3.0, CapaC=1.25, CapaM=1.5, CapaA=1.3, FaldaC=1.5, FaldaM=1.35, FaldaA=1.25, EstolaC=1.5, SombreroM=1.6, PlumaG=2.2, PlumaB=2.2, CapuchaA=1.4, Aureola=1.4, Lucero=1.8, Mandoble=1.35, Hombro=1.2, Carcaj=1.2, Flecha=1.4, Brasa=2.0, Cristal=2.0, Chispazo=2.0, Copete=1.1,
             **{f'Vela{i}': 1.6 for i in range(6)}, **la(1.5, 'Ala', 'AlaP'), **{f'Pala{k}{i}': 1.3 for k in 'AB' for i in range(2)})
    M = {**P, 'Arrugas': .8, 'Copete': 1.3, **la(1.9, 'Oreja'), **{f'Cola{i}': 1.5 for i in range(9)}, **{f'ColaE{i}': .5 for i in range(1, 9)}, **{f'Nuca{a}{i}': 1.3 for a in 'AB' for i in range(5)}}
    L = {**M, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .6, 'BigotesD': 0, 'BigotesI': 0, 'BocaO': 0, 'Cabeza': 1.6, 'Nariz': 2.2, 'Campana': 0, 'Cordon': 0, 'Colgante': 0, 'Raices': 0, 'FlechaL': 0, 'PalaTA': 4.0, 'PalaTB': 4.0, 'Copete': 1.5, **{f'Pala{k}{i}': .7 for k in 'AB' for i in range(2)}, 'Mandoble': 1.9, **la(1.9, 'Oreja', 'Hocico'), **la(1.7, 'Pie'), **la(1.3, 'Garra'), **{f'ColaE{i}': .7 for i in range(1, 9)}, **{f'{n}{i}': 1.25 for n in ('Gola', 'Gorja') for i in range(8)}, **{f'Vela{i}': 1.2 for i in range(6)},
         **la(0, 'Rubor', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB', 'Feliz', 'Sereno', 'Comisura', 'Colmillo', 'Mejilla')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); gola = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)); nuca = tuple(f'Nuca{a}{i}' for a in 'AB' for i in range(5)) + la('Patilla', 'PatillaB') + ('Copete',)
    D = {'': gola + nuca + tuple(f'Cola{i}' for i in range(9)), 'sin_armadura': gola + ('Pecho', 'Torso') + la('Hombro', 'Brazo', 'Antebrazo'), 'sin_pantalones': ('Cadera',) + la('Muslo'), 'sin_zapatos': la('Canilla', 'Pie'), 'sin_casco': nuca, NADIE: ('Cadera',)}
    for c in G.CLASES: x = G.SUF[c]; D.update({'con_armadura' + x: gola + la('Antebrazo'), 'con_casco' + x: nuca, 'con_zapatos' + x: la('Canilla', 'Pie'), 'con_pantalones' + x: la('Muslo'), 'armadura' + x: ('Hombro', 'Capa' + G.LETRA[c]), 'pantalones' + x: ('Falda' + G.LETRA[c],), 'casco' + x: ()})
    return D

def quietas(m, menos, tol=(.0025, .0008, .004)):
    """Las piezas que en ninguna animación se mueven respecto de su madre pasan a ser parte de ella: menos huesos y menos pistas."""
    mueve = set(menos)
    for _, _, z, _ in m.clips:
        for a, k, re in ((z.r - np.eye(3, dtype=np.float32), 0, z.hay[0]), (z.t, 1, z.hay[1]), (z.e - np.array([m.piezas[n]['escala'] for n in z.n], np.float32)[None, :, None], 2, z.hay[2])):
            q = np.abs(a).reshape(len(a), len(z.n), -1).max((0, 2)); mueve |= {n for n, x, h in zip(z.n, q, re) if h and x > tol[k]}
    van = [n for n in m.orden if n not in mueve and m.piezas[n]['padre'] and m.piezas[n]['escala'] == 1.0 and n not in m.blandas and n != G.NOMBRE]; de = {b for f in m.blandas for b in m.blandas[f](np.zeros((1, 3)))[0]}; van = [n for n in van if n not in de]
    for n in van:
        q = m.piezas[n]; m.piezas[q['padre']]['caras'] += q['caras']
        for h in m.piezas.values():
            if h['padre'] == n: h['padre'] = q['padre']
        del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; return van
def usados(m, fx):
    """{efecto: animaciones en que se ve}"""
    usa = {n: set() for n in fx}
    for nombre, _, z, _ in m.clips:
        ix = {n: i for i, n in enumerate(z.n)}
        for n in fx:
            q = n
            while q in fx and m.piezas[q]['escala'] == 1.0: q = m.piezas[q]['padre']                                   # las alas del halcón se ven cuando se ve el halcón
            if q in ix and z.hay[2][ix[q]] and np.abs(z.e[:, ix[q]]).max() > .03: usa[n].add(nombre.replace('_loop', ''))
    return usa
def a_la_vista(m, guarda, fxs, cache, fresco):
    """Qué caras se ven alguna vez: con la ropa de cada clase en lo que esa clase hace, y sin nada."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    ve = {n: [False]*len(guarda[n]) for n in m.orden}; todos = m.clips
    for c in (*G.CLASES, None):
        t0 = time.time(); va = G.se_ven({r: 'superior' for r in G.RANURAS} if c else {}, c); I_ = {n: [k for k, f in enumerate(guarda[n]) if G.ranura_de(f[3]) in va] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        m.clips = [q for q in todos if m.de_quien[q[0]] in ('todos', c)]; v = caras_vistas(m, fuera=fxs, cada=1.4, n_lados=16)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
        print('  a la vista', c or 'sin nada', '%.0f s' % (time.time() - t0), flush=True)
    m.clips = todos
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    np.save(cache, ve, allow_pickle=True); return ve

BULTOS = tuple((n + l, (n + l,)) for n in ('Brazo', 'Antebrazo', 'Mano', 'Canilla', 'Pie', 'Muslo', 'Hombro', 'Oreja') for l in 'DI') + (('Torso', ('Torso',)), ('Cadera', ('Cadera',)), ('Cabeza', (*(f'Nuca{a}{i}' for a in 'AB' for i in range(5)), 'PatillaD', 'PatillaI', 'PatillaBD', 'PatillaBI')))      # (hueso, piezas): de lejos, un solo bulto. La melena, toda junta
GOLA = ('Cuello', ('Cuello', *(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8))))
def bulto(P, N, C, t):
    """Para verlo de lejos: una pieza hecha de cien mechones, en un solo bulto de unas veinte caras que la envuelve, cada una del color de lo que tiene debajo (el del Golden Retriever)."""
    from scipy.spatial import ConvexHull
    D_ = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0) and abs(x) + abs(y) + abs(z) != 2], float); D_ /= np.linalg.norm(D_, axis=1)[:, None]; V_ = P[t].reshape(-1, 3).astype(float); ej = np.linalg.svd(V_ - V_.mean(0), full_matrices=False)[2]; Q = V_[np.unique((V_ @ (D_ @ ej).T).argmax(0))]
    if len(Q) < 5 or np.ptp(V_, axis=0).max() < .05: return None
    h = ConvexHull(Q, qhull_options='QJ'); ce = P[t].mean(1); ar = np.linalg.norm(np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]), axis=1) + 1e-9; nf = N[t[:, 0]]; cf = C[t[:, 0]].astype(float); T = []; medio = Q.mean(0)
    for f in h.simplices:
        x = Q[f]; no = np.cross(x[1] - x[0], x[2] - x[0]); L = np.linalg.norm(no)
        if L < 1e-9: continue
        no /= L
        if no @ (x.mean(0) - medio) < 0: x, no = x[::-1], -no
        w = ar*np.maximum(0, nf @ no)**2/(.0004 + ((ce - x.mean(0))**2).sum(1)); w = w if w.sum() > 1e-9 else ar; al = np.array([w[cf[:, 3] == a].sum() for a in np.unique(cf[:, 3])]); a = np.unique(cf[:, 3])[al.argmax()]; k = cf[:, 3] == a; T.append((x, no, (*np.round((cf[k, :3]*w[k, None]).sum(0)/w[k].sum()), a)))
    return T
def ojos_lejos(m, ix):
    """De lejos los ojos se perdían: van dibujados con unos pocos triángulos. El borde ciruela, el color de cada uno (ámbar y azul), la pupila y el brillo."""
    T = []
    for l, (c0, n0, s0, u0, R0) in AN.EJE_OJO.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala; hacia = 1 if s0[0] > 0 else -1
        for a_, b_, h_, k_, tono, x_, y_ in ((.90, .74, .95, 10, (40, 26, 52, 255), 0, .02), (.72, .60, 1.02, 10, (214, 108, 16, 255) if l == 'D' else (34, 112, 208, 255), 0, -.03), (.21, .50, 1.07, 6, (18, 10, 26, 255), 0, -.02), (.16, .16, 1.11, 5, (255, 255, 255, 255), .22*hacia, .24)):
            an = np.arange(k_)*2*np.pi/k_ + np.pi/k_; ce = c0 + n0*R0*h_ + s0*R0*x_ + u0*R0*y_; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza']), np.zeros(3*k_, int), np.zeros(3*k_)))
    return T

# ------------------------------------------------------------------------------ lo que el juego lee de datos.json
def _cadena(m, n):
    q = []
    while n: q.append(n); n = m.piezas[n]['padre']
    return q[::-1]
def en_el_mundo(m, z, n):
    """(giros, lugares) de un hueso en cada cuadro de una animación."""
    F = len(z.r); W, x = np.repeat(np.eye(3)[None], F, 0), np.zeros((F, 3)); ix = {k: i for i, k in enumerate(z.n)}; pa = None
    for h in _cadena(m, n):
        i = ix.get(h); d = np.asarray(m.piezas[h]['pivote'], float) - (np.asarray(m.piezas[pa]['pivote'], float) if pa else 0); t = z.t[:, i] if i is not None and z.hay[1][i] else 0.0; x = x + np.einsum('fij,fj->fi', W, np.broadcast_to(d + t, (F, 3)))
        if i is not None and z.hay[0][i]: W = np.einsum('fij,fjk->fik', W, z.r[:, i].astype(float))
        pa = h
    return W, x
def apoyos(m, tol=.05):
    """Cuánto lleva cada mano apoyada en el arma parada en el suelo, en los gestos de todos: {clip: [[segundo, izquierda, derecha]...]}. Sin arma, esa mano quedaría en el aire, y el juego
    cuelga ese brazo como en Libre (personaje_vivo.gd, _soltar_brazos). Y las animaciones en que el arma no está en la mano: de ahí el juego la pasa a la mano sin cruzarle el pecho."""
    suave = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1)); g, a, *_ = G._ejes_arma(); esc = m.escala; piv = np.asarray(m.piezas['Mandoble']['pivote'], float); pie = np.asarray(g)*esc - np.asarray(a)*.94*esc - piv; pu = {l: np.asarray(v, float)*esc for l, v in palmas().items()}; sal, suelta = {}, []
    for nombre, T, z, fps in m.clips:
        n = nombre.replace('_loop', ''); W, x = en_el_mundo(m, z, 'Mandoble'); y = (x + W @ pie)[:, 1]; de_pie = suave((.13 - y)/.08)*suave(((W @ np.asarray(a))[:, 1] - .80)/.12); w = {}
        i = z.n.index('Mandoble') if 'Mandoble' in z.n else None
        if i is not None and z.hay[1][i]:                                                                              # suelta: no está en la palma (correr la mano por la vara no cuenta)
            t = z.t[:, i].astype(float); t = t - (t @ np.asarray(a))[:, None]*np.asarray(a)
            if np.linalg.norm(t, axis=1).max() > .07*esc: suelta.append(n)
        if m.de_quien[nombre] != 'todos' or n in ('Libre', 'Guardia_libre', 'Caminar_libre', 'Correr_libre'): continue
        for l in 'DI': Wh, xh = en_el_mundo(m, z, 'Mano' + l); v = xh + Wh @ pu[l] - x; e = W @ np.asarray(a); d = np.linalg.norm(v - e*(v*e).sum(1)[:, None], axis=1); w[l] = de_pie*suave(1.35 - d/.15)
        ts = np.arange(len(z.r))/max(1, len(z.r) - 1)*T; V_ = np.stack([ts, w['D'], w['I']], 1)
        if V_[:, 1:].max() < .03: continue
        def ralea(i, j):
            if j - i < 2: return [i]
            k = (V_[i:j + 1, 0] - V_[i, 0])/(V_[j, 0] - V_[i, 0]); q = np.abs(V_[i:j + 1, 1:] - (V_[i, 1:] + (V_[j, 1:] - V_[i, 1:])*k[:, None])).max(1); b = int(q.argmax()); return [i] if q[b] < tol else ralea(i, i + b) + ralea(i + b, j)
        sal[n] = [[round(float(q), 3) for q in V_[j]] for j in ralea(0, len(V_) - 1) + [len(V_) - 1]]
    return sal, suelta
def palmas(): W0 = np.asarray(G.NUEVO['mapa']['ManoI'][1], float); p = np.asarray(G._ejes_arma()[0], float) - W0; return {'I': p, 'D': p*np.array([-1.0, 1, 1])}

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); solo = next((a[7:].split(',') for a in sys.argv if a.startswith('--solo=')), G.CLASES); t0 = time.time(); H = pickle.load(open(horno, 'rb')) if horno and os.path.exists(horno) else hornea(horno or '/tmp/angora_clips.pkl')
    m = G.construir(False); m.clips = list(H['clips']); m.de_quien = H['de_quien']; fx = G.efectos_de(m); fxs = set(fx); esc = m.escala; print('armado %.0f s' % (time.time() - t0), flush=True); TR = roles(m); print('roles %.0f s' % (time.time() - t0), flush=True)
    ap, clavado = apoyos(m); print('fundidas', quietas(m, fxs | set(QUEDAN))); usa = usados(m, fx); fuera = [n for n in fx if not usa[n]]; print('efectos sin usar', fuera, '%.0f s' % (time.time() - t0), flush=True)
    orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; guarda = {n: m.piezas[n]['caras'] for n in m.orden}; mejor = horno or '/tmp/angora'
    ve = a_la_vista(m, guarda, fxs, mejor + '.ve.npy', os.path.getmtime(horno) if horno else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    from scipy.spatial import cKDTree
    PL = pesos(); GR = pelo_grueso(); MA = {c: [] for c in G.CLASES}; cu = {}
    for c in G.CLASES:
        if c not in solo: continue
        B = {}                                                                                                          # las mallas de esta clase: por ranura
        for n in orden:
            if n in fxs: continue
            for k, f in enumerate(guarda[n]):
                p, nor, co, mt = f; r = G.ranura_de(mt); s = ranura(r, c)
                if s is None or (not ve[n][k] and not r.endswith(('_epico', '_legendario'))): continue
                col, al = color_final(m, co, mt); ro, t = TR.get(id(f), (0, 0.0)); p = np.asarray(p, float); D = B.setdefault(s, [[] for _ in range(7)]); b = len(D[0])
                for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(ro); D[6].append(t)
                for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
        CU = cuentas(c); print(c, 'caras a la vista', {s or 'cuerpo': len(D[5]) for s, D in B.items()}, 'sin cuenta:', [s for s in B if s not in CU]); ropa = {r + G.SUF[c] for r in G.RANURAS}
        for nivel in range(3):
            for s, cuenta in CU.items():
                if s not in B: continue
                P, N, C, J, Ro, I, TO = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - Ro*4                          # la familia, metida en el alfa: así no se mezcla oro con tela
                cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, Ro)}; pe = {ix[n]: w for n, w in PL[nivel].items() if n in ix}; hechos = []; I0 = I
                if nivel == 2 and not s.endswith(('_epico', '_legendario')):
                    for ns in BULTOS + ((GOLA,) if s == '' else ()):
                        n = ns[0]; k = np.isin(J[I[:, 0]], [ix[q] for q in ns[1] if q in ix])
                        if n not in ix or k.sum() < 24: continue
                        b_ = bulto(P, N, c8, I[k])
                        if b_: hechos += [(x, no, co, ix[n]) for x, no, co in b_]; I = I[~k]
                if len(I) and cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
                else: q = I[[pe.get(int(j), 1.0) > 0 for j in J[I[:, 0]]]] if len(I) else I; p, nr, co, jo, ind = P, N, c8, J, q
                if hechos: b_ = len(p); p, nr, co, jo = np.concatenate([p, np.array([h[0] for h in hechos], np.float32).reshape(-1, 3)]), np.concatenate([nr, np.repeat(np.array([h[1] for h in hechos], np.float32), 3, 0)]), np.concatenate([co, np.repeat(np.array([h[2] for h in hechos], np.uint8), 3, 0)]), np.concatenate([jo, np.repeat([h[3] for h in hechos], 3)]); ind = np.concatenate([ind, b_ + np.arange(3*len(hechos), dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
                if nivel == 2 and s == '': T = ojos_lejos(m, ix); b_ = len(p); p, nr, co, jo = (np.concatenate([a, *(q[k] for q in T)]) for k, a in enumerate((p, nr, co, jo))); ind = np.concatenate([ind, b_ + np.arange(len(p) - b_, dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
                cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); uv = np.zeros((len(p), 2), np.float32)
                if s in ropa:                                                                                          # el tono de cada cara: el de la cara vieja de su familia más parecida, entre las que le quedan cerca
                    cen, coF, vf = P[I0].mean(1), c8[I0[:, 0], :3]/255.0, Ro[I0[:, 0]]; cn, k0 = p[ind].mean(1), ind[:, 0]
                    for r in np.unique(ro):
                        if r == 0: continue
                        va, nu = np.where(vf == r)[0], np.where(ro[k0] == r)[0]
                        if not len(va) or not len(nu): continue
                        kk = min(12, len(va)); d, j = cKDTree(cen[va]).query(cn[nu], kk); d, j = d.reshape(-1, kk), j.reshape(-1, kk); q_ = (np.abs(coF[va[j]] - (co[k0[nu], :3]/255.0)[:, None]).sum(2) + d*.6).argmin(1); t = TO[I0[va[j[np.arange(len(nu)), q_]], 0]]
                        for z in range(3): uv[ind[nu, z], 0] = r/8; uv[ind[nu, z], 1] = t
                co = co.copy(); co[:, 3] = al; usa_ = np.unique(ind); nn_ = np.zeros(len(p), np.uint32); nn_[usa_] = np.arange(len(usa_)); MA[c].append((f"{s or 'cuerpo'}_{nivel}", p[usa_], nr[usa_], co[usa_], jo[usa_], nn_[ind], *((uv[usa_],) if s in ropa else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
        print(c, 'mallas %.0f s' % (time.time() - t0), flush=True)
    print(cu)
    for c in solo: x = G.SUF[c]; print('vestido de', c, [sum(cu.get(s, [0]*3)[k] for s in ('cuerpo', *(r + x for r in G.RANURAS), *('con_' + r + x for r in G.RANURAS))) for k in range(3)])
    # lo que flota: cada clase trae lo de todos y lo suyo
    de = m.de_quien; clase_de = lambda n: {de.get(n, de.get(n + '_loop'))}
    for c in solo:
        van = [n for n in orden if n in fxs and any(k in ('todos', c) for q in usa[n] for k in clase_de(q))]; D = [[], [], [], []]; I = []
        for n in van:
            for p, nor, co, mt in guarda[n]:
                col, al = color_final(m, co, mt); b = len(D[0])
                for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
                for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
        q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); hal = {n for n in van if n.startswith(('Vuela', 'Posado', 'AlaLuz'))}; pe = {ix[n]: 1.0 if n in hal else 2.2 for n in van}; tot = {'clerigo': 6600, 'mago': 4600, 'arquero': 9400}[c]; print('efectos de', c, len(q[4]), van)
        MA[c].append(('efectos_0' if c == 'clerigo' else f'efectos_{c}_0', *m._aligerar(*q, tot, pe, 46)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    invis = {}
    for c in G.CLASES[1:]:                                                                                              # lo que esa clase no lleva puesto no se mueve en sus animaciones
        va = {r for r in {G.ranura_de(f[3]) for n in orden for f in guarda[n]} if ranura(r, c) or r in ('', NADIE) or r.startswith('sin_')}; hay = {n for n in orden if n in fxs or n in QUEDAN or any(G.ranura_de(f[3]) in va for f in guarda[n])}
        for b, f_ in m.blandas.items():
            if b in ix and any(G.ranura_de(f[3]) in va for f in guarda[b]): hay |= set(f_(np.concatenate([np.asarray(f[0]) for f in guarda[b][::7]])/esc)[0])
        for n in list(hay):
            while n: hay.add(n); n = m.piezas[n]['padre'] if n in m.piezas else None
        invis[c] = {n for n in orden if n not in hay}; print('sin mover en', c, len(invis[c]))
    def ajusta(q, sin=()): n, T, p, f = q; g = (lambda t: p(t/2)) if f == 60 else p; h = (lambda t: {k: v for k, v in g(t).items() if k not in sin}) if sin else g; return (n.replace('_loop', '_x2_loop') if '_loop' in n and f == 60 else n + '_x2' if f == 60 else n, T*(2 if f == 60 else 1), h, 30)
    por = {c: [ajusta(q, invis.get(c, ())) for q in H['clips'] if de[q[0]] in ((c, 'todos') if c == 'clerigo' else (c,))] for c in G.CLASES}
    _, a, f, _ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; hoja = lambda desde, punta: dict(eje=vec(a), filo=vec(f), desde=round(desde*esc, 5), punta=round(punta*esc, 5))
    D_ = dict(escala=esc, hoja=hoja(.40, .86), hojas=dict(mago=hoja(.40, .787), arquero=hoja(-.5, .5)), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in AN.EJE_OJO.items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in palmas().items()}, rampas=rampas(), apoya=ap, clavado=clavado,
              clips={q[0].replace('_loop', '').replace('_x2', ''): dict(t=round(q[1]/(2 if '_x2' in q[0] else 1), 4), x2='_x2' in q[0], bucle='_loop' in q[0]) for c in por for q in por[c]}, con_efectos=sorted({q for n in fx for q in usa[n]}))
    os.makedirs(CARPETA, exist_ok=True); json.dump(D_, open(os.path.join(CARPETA, 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Gola', 'Gorja', 'Nuca', 'Patilla', 'Falda', 'Manto', 'Capa', 'Boca', 'Copete', 'Frasco', 'Vendas', 'Vela', 'Gorro', 'Punta', 'Cascabel', 'Colgante', 'Campana', 'Cordon', 'PlumaB', 'PlumaG', 'Lengua1', 'Senuelo')
    for c in solo: m.clips = por[c]; r = m.escribir_juego(os.path.join(CARPETA, ARCHIVO[c] + '.glb'), fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=MA[c], ralear=A.fino(m, fxs, suelto)); print(ARCHIVO[c], r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0), flush=True)
    import angora_milagros as MI; q = MI.mallas(); q.escribir(os.path.join(CARPETA, 'efectos.glb')); print('efectos.glb', os.path.getsize(os.path.join(CARPETA, 'efectos.glb'))//1024, 'KB')

def suenan():
    """En qué segundo de cada animación entra cada sonido (herramientas/angora_sonidos.py). El Clérigo lo lleva en datos.json; las otras clases, en su propio archivo."""
    import angora_sonidos as AS; f = os.path.join(CARPETA, 'datos.json'); d = json.load(open(f)); d['suena'] = AS.con_nombre({**AS.SUENA, **AS.CLERIGO}); json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    for c, q in (('mago', AS.MAGO), ('arquero', AS.ARQUERO)): json.dump({'suena': AS.con_nombre({**AS.SUENA, **q})}, open(os.path.join(CARPETA, c + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    if '--suena' not in sys.argv: main()          # --suena: solo los sonidos
    suenan()
