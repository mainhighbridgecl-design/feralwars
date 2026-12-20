"""Variantes por elemento del Espectro de Tormenta (Feral Wars).

Misma geometría del cuerpo, mismas piezas y mismas 15 animaciones (los nodos no cambian).
Cambia: la paleta del cuerpo (colores de vértice), los cuatro materiales que brillan y la
forma de los efectos (rayos de las esquirlas, choque, foco, canales y orbe), que se rehacen
siguiendo los mismos trazos del rayo original pero con el aspecto de cada elemento.
"""
import json, struct, math, sys, zlib, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import leer, acc, CT, NC

# ---------------------------------------------------------------- colores
def hex2lin(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)

# 8 tonos del cuerpo original (lineales), de oscuro a claro, en el mismo orden que las paletas
TONOS_ORIG = [
    (0.0, 0.0, 0.007),          # vacío de la cara
    (0.007, 0.003, 0.029),
    (0.017, 0.005, 0.055),
    (0.04, 0.01, 0.114),
    (0.08, 0.018, 0.235),
    (0.142, 0.036, 0.379),
    (0.289, 0.085, 0.554),
    (0.476, 0.231, 0.797),
]

ELEMENTOS = {
    'Fuego': dict(
        nombre='Espectro de Brasas', orbe='Orbe de brasas', estado='Calcinado',
        cuerpo=['#030000', '#0a0302', '#160504', '#280905', '#430f06', '#661708', '#b2340c', '#ff7a1a'],
        mats={1: ((1.0, 0.40, 0.03), 5), 2: ((1.0, 0.08, 0.0), 4), 3: ((1.0, 0.80, 0.32), 7), 4: ((1.0, 0.72, 0.08), 4)},
        pbr=(0.1, 0.72), prision=((1.0, 0.28, 0.02), 0.9), trazos_prision=(5, 1.0, 0.012), puas=True, estilo='fuego', luz='ff7a1a',
        escarcha=[(0.0, '#1a0503'), (0.35, '#7a1806'), (0.7, '#e2560e'), (1.0, '#ffd060')]),
    'Agua': dict(
        nombre='Espectro de la Marea', orbe='Orbe de la marea', estado='Ahogado',
        cuerpo=['#000608', '#011014', '#031d24', '#052f3a', '#074756', '#0a6473', '#13959e', '#6ae6df'],
        mats={1: ((0.02, 0.78, 0.80), 5), 2: ((0.0, 0.20, 0.80), 4), 3: ((0.75, 1.0, 1.0), 7), 4: ((0.15, 1.0, 0.50), 4)},
        pbr=(0.15, 0.32), prision=((0.0, 0.55, 0.65), 0.9), trazos_prision=(10, 1.25, 0.017), puas=False, prision_color=True, estilo='agua', luz='2fe0d0',
        escarcha=[(0.0, '#03304a'), (0.4, '#0a7f98'), (0.8, '#3fe0dc'), (1.0, '#e8ffff')]),
    'Hielo': dict(
        nombre='Espectro de Escarcha', orbe='Orbe de escarcha', estado='Congelado',
        cuerpo=['#02060d', '#0b1628', '#142742', '#213e64', '#355d8e', '#5687ba', '#92c4e6', '#dcf4ff'],
        mats={1: ((0.55, 0.86, 1.0), 5), 2: ((0.18, 0.45, 1.0), 4), 3: ((0.92, 0.98, 1.0), 7), 4: ((0.45, 1.0, 0.92), 4)},
        pbr=(0.2, 0.3), prision=None, estilo='hielo', luz='a8e8ff',
        escarcha=None),  # la escarcha original ya es de hielo
    'Naturaleza': dict(
        nombre='Espectro del Bosque', orbe='Orbe de esporas', estado='Enraizado',
        cuerpo=['#030200', '#0d0904', '#1a1407', '#2a2a0b', '#33470f', '#456616', '#6a9626', '#b4dc5c'],
        mats={1: ((0.30, 1.0, 0.06), 5), 2: ((0.02, 0.42, 0.03), 4), 3: ((0.85, 1.0, 0.25), 7), 4: ((1.0, 0.78, 0.12), 4)},
        pbr=(0.0, 0.85), prision=((0.15, 0.45, 0.02), 0.25), trazos_prision=(6, 0.9, 0.013), puas=True, bordes_prision=2, estilo='naturaleza', luz='8aff3a',
        escarcha=[(0.0, '#2a1a0c'), (0.45, '#5a3a18'), (0.75, '#4f7a1c'), (1.0, '#b6e85a')]),
    'Luz': dict(
        nombre='Espectro del Alba', orbe='Orbe solar', estado='Cegado',
        cuerpo=['#0a0700', '#3a2a0a', '#5e4512', '#8a6a1f', '#bf9338', '#e2bd5e', '#f6dc94', '#fff6d2'],
        mats={1: ((1.0, 0.74, 0.22), 5), 2: ((1.0, 0.45, 0.06), 4), 3: ((1.0, 0.97, 0.86), 7), 4: ((1.0, 0.92, 0.55), 4)},
        pbr=(0.35, 0.45), prision=((1.0, 0.72, 0.25), 1.2), estilo='luz', luz='ffd877',
        escarcha=[(0.0, '#6b4e14'), (0.4, '#d8a83c'), (0.75, '#ffe9a0'), (1.0, '#ffffff')]),
    'Oscuridad': dict(
        nombre='Espectro Carmesí', orbe='Orbe de sangre', estado='Encadenado',
        cuerpo=['#000000', '#040101', '#080102', '#100305', '#1a0507', '#28070b', '#420a10', '#7a1018'],
        mats={1: ((1.0, 0.021, 0.021), 5), 2: ((0.30, 0.0, 0.004), 4), 3: ((1.0, 0.05, 0.04), 7), 4: ((1.0, 0.42, 0.38), 4)},
        pbr=(0.25, 0.55), prision=((1.0, 0.0, 0.0), 0.12), estilo='oscuridad', luz='ff2828',
        escarcha=[(0.0, '#000000'), (0.5, '#140306'), (0.82, '#5a0a10'), (1.0, '#ff2828')]),
    'Sin_elemento': dict(
        nombre='Espectro Pálido', orbe='Orbe de almas', estado='Paralizado',
        cuerpo=['#000000', '#08090b', '#121418', '#1f2228', '#33373f', '#4a505a', '#6f7782', '#b6bec8'],
        mats={1: ((0.80, 0.85, 0.90), 5), 2: ((0.28, 0.32, 0.40), 4), 3: ((1.0, 1.0, 1.0), 7), 4: ((0.55, 1.0, 0.65), 4)},
        pbr=(0.19, 0.66), prision=((0.75, 0.8, 0.85), 0.3), trazos_prision=(7, 1.2, 0.011), puas=False, estilo='neutro', luz='dfe6ef',
        escarcha=[(0.0, '#15171b'), (0.45, '#4a505a'), (0.8, '#a9b1bc'), (1.0, '#f4f7fa')]),
}

# --------------------------------------------------------------- geometría
def caja(c, d, L, w, h, ref=None):
    """Caja orientada: centro c, eje d (largo L), ancho w y alto h. 24 vértices, 12 triángulos."""
    d = np.asarray(d, float); n = np.linalg.norm(d)
    d = d/n if n > 1e-9 else np.array([0, 1.0, 0])
    if ref is None:
        ref = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, ref); u /= np.linalg.norm(u)
    v = np.cross(u, d)
    ax = [d*L/2, u*w/2, v*h/2]
    P, N, I = [], [], []
    for k in range(3):
        a = ax[k]; b = ax[(k+1) % 3]; e = ax[(k+2) % 3]
        nrm = a/np.linalg.norm(a)
        for sgn in (1, -1):
            base = len(P)
            cf = np.asarray(c) + sgn*a
            quad = [cf - b - e, cf + b - e, cf + b + e, cf - b + e]
            if sgn < 0: quad = quad[::-1]
            P += quad; N += [sgn*nrm]*4
            I += [base, base+1, base+2, base, base+2, base+3]
    return np.array(P), np.array(N), np.array(I)

def perp(d, rnd=None):
    d = d/np.linalg.norm(d)
    r = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(d, r); a /= np.linalg.norm(a)
    b = np.cross(d, a)
    return a, b

def rot_aleatoria(rnd):
    q = rnd.normal(size=4); q /= np.linalg.norm(q)
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

# ---------------------------------------------- trazos del rayo original
def cajas_de(P):
    """Segmentos (p0, p1, grosor) de una primitiva hecha de cajas de 24 vértices; None si no lo es."""
    if len(P) % 24: return None
    out = []
    for k in range(0, len(P), 24):
        Q = np.unique(np.round(P[k:k+24], 6), axis=0)
        if len(Q) != 8: return None
        c = Q.mean(0)
        _, _, Vt = np.linalg.svd(Q - c)
        pr = (Q - c) @ Vt[0]; L = pr.max() - pr.min()
        o1 = (Q - c) @ Vt[1]; o2 = (Q - c) @ Vt[2]
        g = (o1.max() - o1.min() + o2.max() - o2.min())/2
        out.append([c - Vt[0]*L/2, c + Vt[0]*L/2, g])
    return out

def separar(P):
    """Busca cajas de 24 vértices seguidos. Devuelve (segmentos, máscara de vértices que no son caja)."""
    resto = np.ones(len(P), bool); segs = []
    k = 0
    while k + 24 <= len(P):
        s = cajas_de(P[k:k+24])
        if s:
            segs += s; resto[k:k+24] = False; k += 24
        else:
            k += 1
    return segs, resto

def componentes(segs):
    """Agrupa segmentos que se tocan (cada rama del rayo)."""
    n = len(segs); par = list(range(n))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    E = np.array([[s[0], s[1]] for s in segs])  # n,2,3
    for i in range(n):
        tol = max(2.5*segs[i][2], 0.004)
        d = np.linalg.norm(E[:, :, None, :] - E[i][None, None, :, :], axis=-1).min(axis=(1, 2))
        for j in np.nonzero(d < tol)[0]:
            a, b = f(i), f(j)
            if a != b: par[b] = a
    grupos = {}
    for i in range(n): grupos.setdefault(f(i), []).append(segs[i])
    return list(grupos.values())

# ------------------------------------------------- estilos por elemento
class Cubo:
    """Acumula cajas para dos materiales (1 = brillo principal, 2 = secundario)."""
    def __init__(self):
        self.b = {1: [], 2: []}
    def add(self, mat, *args, **kw):
        self.b[mat].append(caja(*args, **kw))

def _cubo_girado(out, mat, c, s, rnd):
    R = rot_aleatoria(rnd)
    out.add(mat, c, R[:, 0], s, s, s, ref=R[:, 1])

def estilizar(estilo, comp, out, rnd, escala=1.0, suavizar=True):
    """Rehace una rama de rayo (lista de segmentos) con el aspecto del elemento."""
    pts = np.array([p for s in comp for p in (s[0], s[1])])
    g = float(np.median([s[2] for s in comp]))*escala
    root = pts[np.argmin(np.linalg.norm(pts, axis=1))]
    tip = pts[np.argmax(np.linalg.norm(pts - root, axis=1))]
    eje = tip - root; largo = float(np.linalg.norm(eje))
    if largo < 1e-6:
        eje = np.array([1.0, 0, 0]); largo = 1e-6
    a = eje/largo
    n1, n2 = perp(a)
    k = {'fuego': 0.55, 'agua': 0.22, 'hielo': 0.45, 'naturaleza': 0.30, 'luz': 0.0, 'oscuridad': 1.25, 'neutro': 0.35}[estilo]
    if not suavizar: k = 1.0
    fase = rnd.uniform(0, 2*math.pi)

    def s_de(p):
        return float(np.clip((p - root) @ a/largo, 0, 1))

    def deformar(p):
        rel = p - root; t = rel @ a
        q = root + a*t + (rel - a*t)*k
        s = np.clip(t/largo, 0, 1)
        if not suavizar:
            return q
        if estilo == 'naturaleza':
            th = s*2*math.pi*1.5 + fase
            q = q + (math.cos(th)*n1 + math.sin(th)*n2)*g*2.8*math.sin(math.pi*s)
        elif estilo == 'neutro':
            q = q + n1*math.sin(s*2*math.pi + fase)*g*3.0*math.sin(math.pi*s)
        elif estilo == 'agua':
            q = q + n1*math.sin(s*math.pi + fase)*g*1.2
        return q

    segs = [(deformar(s[0]), deformar(s[1]), s[2]*escala) for s in comp]
    for i, (p0, p1, gi) in enumerate(segs):
        d = p1 - p0; L = float(np.linalg.norm(d))
        if L < 1e-6: continue
        m = (p0 + p1)/2; s = s_de(m)
        u1, u2 = perp(d)
        if estilo == 'fuego':
            sz = g*(4.6 - 2.6*s)*rnd.uniform(0.8, 1.2)
            off = (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*0.9
            _cubo_girado(out, 2, m + off, sz, rnd)                       # llama roja
            _cubo_girado(out, 1, p0 + d*0.15 - off*0.6, sz*0.62, rnd)     # núcleo amarillo
            if rnd.random() < 0.35:
                _cubo_girado(out, 1, m + (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*3.2, g*1.1, rnd)  # chispa
        elif estilo == 'agua':
            out.add(1, m, d, L*1.08, gi*2.2, gi*2.2)                     # chorro
            if rnd.random() < 0.55:
                c = m + (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*2.6
                out.add(2, c, a, g*2.6, g*2.2, g*2.2)                     # gota
        elif estilo == 'hielo':
            w = gi*(2.9 - 1.5*s)
            out.add(1, m, d, L*1.12, w, w, ref=(u1 + u2))                 # aguja (sección en rombo)
            if i % 2 == 0:
                c = p1 + (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*2.2
                R = rot_aleatoria(rnd)
                out.add(2, c, R[:, 0], g*3.2, g*1.3, g*1.3, ref=R[:, 1])   # cristalito
        elif estilo == 'naturaleza':
            out.add(2, m, d, L*1.1, gi*2.1, gi*2.1)                       # tallo
            if i % 2 == 1:
                lado = 1 if (i//2) % 2 else -1
                dirh = (u1*math.cos(fase + i) + u2*math.sin(fase + i))*lado
                c = p1 + dirh*g*3.2
                out.add(1, c, dirh + d/L*0.6, g*7.0, g*4.2, g*0.9, ref=d)  # hoja
        elif estilo == 'luz':
            out.add(1, m, d, L*1.02, gi*1.5, gi*1.5)                      # haz recto
        elif estilo == 'oscuridad':
            out.add(1, m, d, L*1.1, gi*1.7, gi*1.7)                       # rayo rojo dentado
            if i % 2 == 0:
                sale = (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))
                sale /= max(np.linalg.norm(sale), 1e-6)
                es = sale*0.8 - d/L*0.6
                out.add(2, p0 + es*g*2.0, es, g*4.5, g*1.1, g*1.1)         # espina
            if rnd.random() < 0.3:
                _cubo_girado(out, 2, m + (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*3.0, g*1.8, rnd)
        elif estilo == 'neutro':
            out.add(1, m, d, L*1.05, gi*1.2, gi*1.2)                      # hilo de alma
            _cubo_girado(out, 2, m + (u1*rnd.uniform(-1, 1) + u2*rnd.uniform(-1, 1))*g*1.4,
                         g*(1.8 + 3.2*s)*rnd.uniform(0.8, 1.15), rnd)     # bocanada de niebla
    # remate en la punta
    t = deformar(tip)
    if estilo == 'fuego':
        for _ in range(2):
            _cubo_girado(out, 1, t + a*g*rnd.uniform(1.5, 4) + (n1*rnd.uniform(-1, 1) + n2*rnd.uniform(-1, 1))*g*2, g*1.2, rnd)
    elif estilo == 'agua':
        for _ in range(3):
            out.add(2, t + a*g*rnd.uniform(1, 5) + (n1*rnd.uniform(-1, 1) + n2*rnd.uniform(-1, 1))*g*3, a, g*2.2, g*1.8, g*1.8)
    elif estilo == 'hielo':
        out.add(1, t + a*g*2.0, a, g*6.0, g*2.6, g*2.6, ref=n1 + n2)
    elif estilo == 'naturaleza':
        _cubo_girado(out, 1, t, g*3.0, rnd)
    elif estilo == 'luz':
        for f in (0.45, 1.0):
            c = deformar(root + eje*f)
            sz = g*(7.5 if f == 1.0 else 5.0)
            for ax in (a, n1, n2):
                out.add(2, c, ax, sz, g*0.9, g*0.9)                        # destello en cruz
    elif estilo == 'oscuridad':
        _cubo_girado(out, 2, t, g*2.6, rnd)
    elif estilo == 'neutro':
        _cubo_girado(out, 2, t + a*g*2, g*5.0, rnd)

def helices(n=6, vueltas=1.1, pasos=14, g=0.012, r0=0.33, r1=0.22, alto=0.76, rnd=None, cruzadas=True):
    """Hebras en espiral alrededor del blanco (misma zona que ocupaban las púas de escarcha)."""
    comps = []
    for k in range(n):
        a0 = 2*math.pi*k/n + (rnd.uniform(-0.2, 0.2) if rnd is not None else 0)
        sen = -1 if (cruzadas and k % 2) else 1
        pts = []
        for i in range(pasos + 1):
            f = i/pasos
            r = r0 + (r1 - r0)*f
            th = a0 + sen*2*math.pi*vueltas*f
            pts.append(np.array([r*math.cos(th), 0.02 + alto*f, r*math.sin(th)]))
        comps.append([[pts[i], pts[i+1], g] for i in range(pasos)])
    return comps

# ------------------------------------------------------- escritura del glb
class Escritor:
    def __init__(self):
        self.bin = bytearray(); self.views = []; self.accs = []
    def _vista(self, data, target=None):
        while len(self.bin) % 4: self.bin.append(0)
        off = len(self.bin); self.bin += data
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
        if target: v['target'] = target
        self.views.append(v); return len(self.views) - 1
    def nuevo(self, arr, tipo, comp, target=None, minmax=False):
        arr = np.ascontiguousarray(arr.astype(CT[comp]))
        vi = self._vista(arr.tobytes(), target)
        a = {'bufferView': vi, 'componentType': comp, 'count': int(arr.shape[0]), 'type': tipo}
        if minmax:
            a['min'] = [float(x) for x in arr.reshape(arr.shape[0], -1).min(0)]
            a['max'] = [float(x) for x in arr.reshape(arr.shape[0], -1).max(0)]
        self.accs.append(a); return len(self.accs) - 1
    def copiar(self, j, b, i):
        a = dict(j['accessors'][i]); bv = j['bufferViews'][a['bufferView']]
        n = NC[a['type']]*np.dtype(CT[a['componentType']]).itemsize*a['count']
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        vi = self._vista(bytes(b[o:o+n]), bv.get('target'))
        a['bufferView'] = vi; a.pop('byteOffset', None)
        self.accs.append(a); return len(self.accs) - 1

def primitiva(w, P, N, I, mat, C=None):
    p = {'attributes': {'POSITION': w.nuevo(np.asarray(P, np.float32), 'VEC3', 5126, 34962, True),
                        'NORMAL': w.nuevo(np.asarray(N, np.float32), 'VEC3', 5126, 34962)},
         'mode': 4, 'material': mat}
    if C is not None:
        p['attributes']['COLOR_0'] = w.nuevo(np.asarray(C, np.float32), 'VEC3', 5126, 34962)
    comp = 5123 if len(P) < 65536 else 5125
    p['indices'] = w.nuevo(np.asarray(I).reshape(-1), 'SCALAR', comp, 34963)
    return p

def juntar(lista):
    P, N, I = [], [], []; base = 0
    for p, n, i in lista:
        P.append(p); N.append(n); I.append(i + base); base += len(p)
    return np.concatenate(P), np.concatenate(N), np.concatenate(I)

EFECTOS = ('Rayo', 'Choque', 'Foco', 'Canal', 'Orbe', 'Nucleo')
NO_RECOLOREAR = ('Blanco',)

def gradiente(stops, t):
    t = np.clip(t, 0, 1)
    ts = [s[0] for s in stops]; cs = [hex2lin(s[1]) for s in stops]
    out = np.zeros((len(t), 3))
    for ch in range(3):
        out[:, ch] = np.interp(t, ts, [c[ch] for c in cs])
    return out

def variante(origen, destino, elem, semilla=7):
    cfg = ELEMENTOS[elem]
    j, b = leer(origen)
    j = json.loads(json.dumps(j))
    w = Escritor()
    tabla = {tuple(np.round(TONOS_ORIG[i], 3)): hex2lin(cfg['cuerpo'][i]) for i in range(8)}
    mesh_nodo = {}
    for n in j['nodes']:
        if 'mesh' in n: mesh_nodo[n['mesh']] = n['name']
    nuevas_mallas = []
    for mi, me in enumerate(j['meshes']):
        nombre = mesh_nodo.get(mi, '')
        prims = []
        es_efecto = nombre.startswith(EFECTOS) and not nombre.startswith('Esquirla')
        cubos = Cubo() if es_efecto else None
        rnd = np.random.default_rng(zlib.crc32(f'{nombre}|{elem}|{semilla}'.encode()))
        originales = me['primitives']
        if nombre == 'Escarcha' and cfg.get('trazos_prision'):
            cubos = Cubo()
            n, vueltas, g = cfg['trazos_prision']
            for comp in helices(n=n, vueltas=vueltas, g=g, rnd=rnd):
                estilizar(cfg['estilo'], comp, cubos, rnd, suavizar=False)
            if not cfg.get('puas', True):
                originales = []
        for p in originales:
            att = p['attributes']
            P = acc(j, b, att['POSITION']).astype(np.float64)
            mat = p.get('material')
            segs, resto = (separar(P) if (es_efecto and mat in (1, 2)) else ([], None))
            if segs and nombre.startswith('Canal') and len(segs) == 1:
                segs, resto = [], None  # línea central fina: se queda
            if segs:
                for comp in componentes(segs):
                    estilizar(cfg['estilo'], comp, cubos, rnd, escala=1.0 if mat == 1 else 0.8)
                if not resto.any():
                    continue
                # lo que no era caja (facetas del cristal del núcleo) se conserva
                I = acc(j, b, p['indices']).reshape(-1, 3)
                tri = I[resto[I].all(1)]
                usados = np.unique(tri)
                mapa = -np.ones(len(P), int); mapa[usados] = np.arange(len(usados))
                N = acc(j, b, att['NORMAL'])
                prims.append(primitiva(w, P[usados], N[usados], mapa[tri], mat))
                continue
            # primitiva que se conserva (copiando o recoloreando)
            q = {'attributes': {}, 'mode': p.get('mode', 4)}
            if mat is not None: q['material'] = mat
            if nombre in NO_RECOLOREAR:
                q['material'] = 'GATO'
            for k_, ai in att.items():
                if k_ == 'COLOR_0' and nombre not in NO_RECOLOREAR:
                    C = acc(j, b, ai)[:, :3].astype(np.float64)
                    if nombre.startswith('Escarcha'):
                        if cfg['escarcha'] is None:
                            q['attributes'][k_] = w.copiar(j, b, ai); continue
                        Pp = acc(j, b, att['POSITION'])
                        t = (Pp[:, 1] - Pp[:, 1].min())/max(np.ptp(Pp[:, 1]), 1e-6)
                        luz = C.sum(1) > 1.5           # caras claras del original
                        nuevo = gradiente(cfg['escarcha'], t*0.85 + luz*0.15)
                        q['material'] = 5
                    else:
                        nuevo = np.array([tabla.get(tuple(np.round(c, 3)), c) for c in C])
                    q['attributes'][k_] = w.nuevo(nuevo.astype(np.float32), 'VEC3', 5126, 34962)
                else:
                    q['attributes'][k_] = w.copiar(j, b, ai)
            if 'indices' in p: q['indices'] = w.copiar(j, b, p['indices'])
            if nombre == 'Escarcha' and mat == 1 and cfg.get('bordes_prision') is not None:
                q['material'] = cfg['bordes_prision']
            prims.append(q)
        if cubos is not None:
            for mat in (1, 2):
                if cubos.b[mat]:
                    P_, N_, I_ = juntar(cubos.b[mat])
                    if nombre == 'Escarcha' and mat == 1 and cfg.get('prision_color'):
                        t = np.clip((P_[:, 1] - 0.0)/0.8, 0, 1)
                        C_ = gradiente(cfg['escarcha'], t)
                        prims.append(primitiva(w, P_, N_, I_, 5, C_))
                    else:
                        prims.append(primitiva(w, P_, N_, I_, mat))
        if not prims:  # nunca dejar una malla vacía
            P_, N_, I_ = caja((0, 0, 0), (1, 0, 0), 1e-4, 1e-4, 1e-4)
            prims.append(primitiva(w, P_, N_, I_, 1))
        nuevas_mallas.append({'name': me.get('name', nombre), 'primitives': prims})
    j['meshes'] = nuevas_mallas
    # animaciones: se copian tal cual
    for a in j['animations']:
        for s in a['samplers']:
            s['input'] = w.copiar(j, b, s['input']); s['output'] = w.copiar(j, b, s['output'])
    # materiales del elemento
    mats = j['materials']
    met, rug = cfg['pbr']
    mats[0]['pbrMetallicRoughness'] = {'metallicFactor': met, 'roughnessFactor': rug}
    for mi, (col, fuerza) in cfg['mats'].items():
        m = mats[mi]
        m['emissiveFactor'] = [float(x) for x in col]
        m['pbrMetallicRoughness']['baseColorFactor'] = [float(x) for x in col] + [1]
        m.setdefault('extensions', {})['KHR_materials_emissive_strength'] = {'emissiveStrength': fuerza}
    if cfg['escarcha'] is not None:
        col, fuerza = cfg['prision']
        mats.append({'name': 'Prision', 'emissiveFactor': [float(x) for x in col],
                     'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.5},
                     'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': fuerza}}, 'doubleSided': True})
        assert len(mats) == 6
    # el gato de prueba conserva su material original
    gato = None
    for me in j['meshes']:
        for p in me['primitives']:
            if p.get('material') == 'GATO':
                if gato is None:
                    orig = leer(origen)[0]['materials'][0]
                    mats.append(dict(orig, name='Gato')); gato = len(mats) - 1
                p['material'] = gato
    j['accessors'] = w.accs; j['bufferViews'] = w.views
    while len(w.bin) % 4: w.bin.append(0)
    j['buffers'] = [{'byteLength': len(w.bin)}]
    j.setdefault('asset', {})['generator'] = 'Feral Wars · variantes del Espectro (%s)' % elem
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    total = 12 + 8 + len(js) + 8 + len(w.bin)
    with open(destino, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(w.bin), 0x004E4942)); f.write(w.bin)
    ntri = 0
    for me in j['meshes']:
        for p in me['primitives']:
            ntri += j['accessors'][p['indices']]['count']//3
    return ntri

if __name__ == '__main__':
    # uso: python3 elementos.py <carpeta con Espectro.glb y Demo.glb> <carpeta de salida> [Elemento ...]
    import time
    origen, salida = sys.argv[1], sys.argv[2]
    os.makedirs(salida, exist_ok=True)
    for e in sys.argv[3:] or list(ELEMENTOS):
        for base in ('Espectro', 'Demo'):
            src = os.path.join(origen, base + '.glb')
            if not os.path.exists(src): continue
            t0 = time.time()
            dst = os.path.join(salida, f'{base}_{e}.glb')
            n = variante(src, dst, e)
            print(e, base, n, 'triángulos', round(time.time()-t0, 1), 's')
