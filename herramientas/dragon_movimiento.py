"""Movimiento fluido para los dragones hechos desde el Dragón del Trueno (los 6 comparten cuerpo y animaciones).

El usuario dijo que el dragón se movía "tosco", y que al correr "parecía un perro robótico". Causas en los clips
originales: las patas giraban en bloque con senos (los pies resbalaban y no pisaban), el cuello no se movía al andar,
la cola giraba entera de un lado a otro (sin onda), el cuerpo casi no subía ni se mecía y todo iba al mismo ritmo.

Esta herramienta REHACE las animaciones de andar y le agrega movimiento secundario al vuelo y a la espera:

  - Pisadas reales: cada pie sigue un camino (apoyo pegado al suelo, que va hacia atrás a la velocidad del paso, y vuelo
    con curva de Hermite que sale y llega a la misma velocidad que el suelo, así no resbala), y la pata se calcula con
    cinemática inversa (hombro, codo, muñeca y garra; la garra queda plana en el suelo, se despega de talón al final
    del apoyo y se encoge en el aire).
  - Andares de verdad: caminar en secuencia lateral (trasera, delantera del mismo lado, la otra trasera...), correr al
    galope (las traseras juntas empujan, el cuerpo se estira, las delanteras caen y hay un tramo en el aire),
    acechar agachado y lento, retroceder al revés, y girar en el sitio con pasos cruzados.
  - El cuerpo sube, baja, se mece y se inclina según qué patas lo cargan; el cuello y la cabeza compensan con retraso
    (la cabeza se queda estable), la cola es una onda que viaja de la base a la punta, y las alas plegadas rebotan con
    retraso.
  - Vuelo (Vuelo_loop, Suspendido_loop, Planeo_loop) y espera (Idle_loop): se dejan las alas y lo demás como estaba y
    se agrega encima el rebote del cuerpo con cada aletazo, el cuello que compensa, la cola en onda y las patas
    colgando con retraso.

Los clips mantienen su nombre y su duración (el juego y sonido.gd los usan por nombre). Solo se cambian las pistas de
los huesos del cuerpo; las de efectos (Chispa, Fulgor, Rayo_caudal, Mandíbula...) quedan como estaban.

Uso: python3 herramientas/dragon_movimiento.py <entrada.glb> <salida.glb>
     (los 6 dragones: python3 herramientas/dragon_movimiento.py --todos)
"""
import json, math, os, struct, sys
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
FPS = 30

# ----------------------------------------------------------------------------------------------- glb
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def leer(f):
    d = open(f, 'rb').read()
    jl = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + jl])
    o = 20 + jl
    bl = struct.unpack('<I', d[o:o + 4])[0]
    return j, bytearray(d[o + 8:o + 8 + bl])


def acc(j, b, i):
    a = j['accessors'][i]
    bv = j['bufferViews'][a['bufferView']]
    dt = np.dtype(CT[a['componentType']])
    n = NC[a['type']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    st = bv.get('byteStride', 0) or dt.itemsize * n
    if st == dt.itemsize * n:
        arr = np.frombuffer(bytes(b[o:o + a['count'] * st]), dtype=dt).reshape(a['count'], n)
    else:
        arr = np.stack([np.frombuffer(bytes(b[o + k * st:o + k * st + dt.itemsize * n]), dtype=dt) for k in range(a['count'])])
    arr = arr.astype(np.float64)
    if a.get('normalized'):
        arr = arr / float(np.iinfo(dt).max)
    return arr


def escribir(f, j, b):
    j['buffers'][0]['byteLength'] = len(b)
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    b = bytes(b) + b'\0' * ((4 - len(b) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(b)
    with open(f, 'wb') as o:
        o.write(struct.pack('<III', 0x46546C67, 2, total))
        o.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
        o.write(struct.pack('<II', len(b), 0x004E4942) + b)


def agregar_accessor(j, b, arr, tipo):
    arr = np.ascontiguousarray(arr, dtype=np.float32)
    while len(b) % 4:
        b.append(0)
    off = len(b)
    b.extend(arr.tobytes())
    j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes})
    a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': int(arr.shape[0]), 'type': tipo}
    if tipo == 'SCALAR':
        a['min'] = [float(arr.min())]
        a['max'] = [float(arr.max())]
    j['accessors'].append(a)
    return len(j['accessors']) - 1


# ----------------------------------------------------------------------------------------------- cuaterniones
def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qeje(eje, ang):
    s = math.sin(ang / 2)
    return np.array([eje[0] * s, eje[1] * s, eje[2] * s, math.cos(ang / 2)])


def qx(a): return qeje((1, 0, 0), a)
def qy(a): return qeje((0, 1, 0), a)
def qz(a): return qeje((0, 0, 1), a)


def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def qnorm(q):
    return q / np.linalg.norm(q)


def qmedia(qs):
    """Promedio de cuaterniones cercanos (alineando el signo)."""
    r = qs[0].copy()
    acu = np.zeros(4)
    for q in qs:
        acu += q if np.dot(q, r) >= 0 else -q
    return qnorm(acu)


def ypr(yaw=0.0, pitch=0.0, roll=0.0):
    """Giro en grados: yaw en Y, pitch en X (positivo = hacia adelante/abajo), roll en Z."""
    return qmul(qy(math.radians(yaw)), qmul(qx(math.radians(pitch)), qz(math.radians(roll))))


# ----------------------------------------------------------------------------------------------- esqueleto
PATAS = {
    'DD': ['Brazo_Delantera_D', 'Codo_Delantera_D', 'Muneca_Delantera_D', 'Garra_Delantera_D'],
    'DI': ['Brazo_Delantera_I', 'Codo_Delantera_I', 'Muneca_Delantera_I', 'Garra_Delantera_I'],
    'TD': ['Brazo_Trasera_D', 'Codo_Trasera_D', 'Muneca_Trasera_D', 'Garra_Trasera_D'],
    'TI': ['Brazo_Trasera_I', 'Codo_Trasera_I', 'Muneca_Trasera_I', 'Garra_Trasera_I'],
}
COLA = ['Cola_%02d' % i for i in range(9)]


class Esqueleto:
    def __init__(s, j, b):
        s.j, s.b = j, b
        s.idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
        s.anims = {a['name']: a for a in j['animations']}
        s.T = {}
        for n in j['nodes']:
            s.T[n.get('name')] = np.array(n.get('translation', [0, 0, 0]), float)

    def pista(s, clip, nodo, path):
        a = s.anims[clip]
        for ch in a['channels']:
            if ch['target']['node'] == s.idx[nodo] and ch['target']['path'] == path:
                sm = a['samplers'][ch['sampler']]
                return acc(s.j, s.b, sm['input'])[:, 0], acc(s.j, s.b, sm['output'])
        return None

    def valor(s, clip, nodo, path, t):
        p = s.pista(clip, nodo, path)
        n = s.j['nodes'][s.idx[nodo]]
        if p is None:
            if path == 'rotation':
                return np.array(n.get('rotation', [0, 0, 0, 1]), float)
            if path == 'translation':
                return np.array(n.get('translation', [0, 0, 0]), float)
            return np.array(n.get('scale', [1, 1, 1]), float)
        ti, va = p
        t = min(max(t, ti[0]), ti[-1])
        k = int(np.searchsorted(ti, t))
        if k <= 0:
            return va[0]
        if k >= len(ti):
            return va[-1]
        u = (t - ti[k - 1]) / max(ti[k] - ti[k - 1], 1e-9)
        v0, v1 = va[k - 1], va[k]
        if path == 'rotation':
            if np.dot(v0, v1) < 0:
                v1 = -v1
            return qnorm(v0 * (1 - u) + v1 * u)
        return v0 * (1 - u) + v1 * u

    def media(s, clip, nodo):
        p = s.pista(clip, nodo, 'rotation')
        if p is None:
            return s.valor(clip, nodo, 'rotation', 0)
        return qmedia(p[1])

    def largo(s, clip):
        a = s.anims[clip]
        return max(acc(s.j, s.b, sm['input'])[-1, 0] for sm in a['samplers'])


def matriz(t, q):
    M = np.eye(4)
    M[:3, :3] = qmat(q)
    M[:3, 3] = t
    return M


# ----------------------------------------------------------------------------------------------- pata (FK + IK)
class Pata:
    """Cadena hombro-codo-muñeca-garra en el marco del Tórax. Variables: [hombro_x, codo_x, muneca_x, garra_x, hombro_z]."""

    def __init__(s, esq, nombres, base):
        s.n = nombres
        s.t = [esq.T[n] for n in nombres]
        s.q0 = [base[n] for n in nombres]
        # punto de apoyo: los vóxeles más bajos de la garra en la pose base (marco de la garra)
        g = esq.j['nodes'][esq.idx['P_' + nombres[3]]]
        prim = esq.j['meshes'][g['mesh']]['primitives'][0]
        P = acc(esq.j, esq.b, prim['attributes']['POSITION'])
        # la malla cuelga de P_<garra> con su propia escala (0,035): pasarla al marco de la garra
        Mp = matriz(np.array(g.get('translation', [0, 0, 0]), float), np.array(g.get('rotation', [0, 0, 0, 1]), float))
        Mp[:3, :3] = Mp[:3, :3] * np.array(g.get('scale', [1, 1, 1]), float)[None, :]
        s.P = (Mp @ np.c_[P, np.ones(len(P))].T).T[:, :3]
        s.apoyo = None

    def cadena(s, d):
        qs = [qmul(qx(d[0]), qmul(qz(d[4]), s.q0[0])), qmul(qx(d[1]), s.q0[1]), qmul(qx(d[2]), s.q0[2]),
              qmul(qx(d[3]), s.q0[3])]
        M = np.eye(4)
        for t, q in zip(s.t, qs):
            M = M @ matriz(t, q)
        return M  # marco de la garra en el marco del Tórax

    def punto(s, d):
        M = s.cadena(d)
        return (M @ np.r_[s.apoyo, 1])[:3], M[:3, :3]


def resolver(pata, Mtor, obj, pitch_obj, d0, pesos):
    """Mínimos cuadrados amortiguados: el punto de apoyo al objetivo (marco del mundo) y la garra con su inclinación."""
    d = d0.copy()
    Rt, tt = Mtor[:3, :3], Mtor[:3, 3]

    def res(dd):
        p, R = pata.punto(dd)
        pw = Rt @ p + tt
        Rw = Rt @ R
        fz = Rw[:, 2]
        pit = math.atan2(-fz[1], math.hypot(fz[0], fz[2]))
        r = [(pw[0] - obj[0]) * 6.0, (pw[1] - obj[1]) * 10.0, (pw[2] - obj[2]) * 10.0, (pit - pitch_obj) * 0.35]
        r += list(np.sqrt(pesos) * (dd - REF))
        return np.array(r)

    def lm(d):
        lam = 1e-2
        r = res(d)
        c = float(r @ r)
        for _ in range(60):
            J = np.zeros((len(r), 5))
            for k in range(5):
                e = np.zeros(5)
                e[k] = 1e-5
                J[:, k] = (res(d + e) - r) / 1e-5
            g = J.T @ r
            A = J.T @ J
            while True:
                paso = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g)
                dn = d - paso
                rn = res(dn)
                cn = float(rn @ rn)
                if cn < c:
                    d, r, c = dn, rn, cn
                    lam = max(lam / 3, 1e-7)
                    break
                lam *= 4
                if lam > 1e6:
                    return d, c
            if np.abs(paso).max() < 1e-7:
                break
        return d, c

    mejor = None
    for ini in (d0, np.zeros(5), d0 * 0.5):
        dd, c = lm(ini.copy())
        if mejor is None or c < mejor[1]:
            mejor = (dd, c)
    d = mejor[0]
    p, R = pata.punto(d)
    err = np.linalg.norm(Rt @ p + tt - obj)
    return d, err


REF = np.zeros(5)


# ----------------------------------------------------------------------------------------------- andares
def hermite(p0, p1, m0, m1, u, D):
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    return h00 * p0 + h10 * D * m0 + h01 * p1 + h11 * D * m1


def suave(u):
    return u * u * (3 - 2 * u)


# Cada andar: período (el del clip original), fase de cada pie, fracción de apoyo, largo del apoyo (m), alto del
# paso (m), velocidad (+ adelante, - atrás) y lo que hacen cuerpo, cuello y cola.
ANDARES = {
    'Caminar_loop': dict(fase={'TI': 0.0, 'DI': 0.25, 'TD': 0.5, 'DD': 0.75}, apoyo=0.64, largo=0.30, alto=0.07,
                         dir=1, alto_cuerpo=None, bote=0.010, bote_f=2, cabeceo=1.6, balanceo=2.6, guinada=2.2,
                         vaiven=0.010, cuello=(5.0, 10.0), cola=(9.0, 3.0, 1), alas=3.0, adelanto=0.015, bajar=0.028,
                         centro_del=-0.015, centro_tras=-0.01),
    'Correr_loop': dict(fase={'TD': 0.0, 'TI': 0.09, 'DD': 0.44, 'DI': 0.53}, apoyo=0.36, largo=0.42, alto=0.12,
                        dir=1, alto_cuerpo=None, galope=True, bote=0.028, cabeceo=7.5, balanceo=2.0, guinada=1.5,
                        vaiven=0.006, cuello=(8.0, 18.0), cola=(5.0, 12.0, 1), alas=7.0, adelanto=0.03, bajar=0.03,
                        centro_del=-0.03, centro_tras=-0.02),
    'Acecho_loop': dict(fase={'TI': 0.0, 'DI': 0.25, 'TD': 0.5, 'DD': 0.75}, apoyo=0.74, largo=0.20, alto=0.05,
                        dir=1, alto_cuerpo='clip', bote=0.005, bote_f=2, cabeceo=1.0, balanceo=3.2, guinada=2.8,
                        vaiven=0.012, cuello=(3.0, 0.0), cola=(7.0, 2.0, 1), alas=1.5, adelanto=0.0),
    'Retroceder_loop': dict(fase={'TI': 0.0, 'DD': 0.25, 'TD': 0.5, 'DI': 0.75}, apoyo=0.66, largo=0.18, alto=0.06,
                            dir=-1, alto_cuerpo=None, bote=0.008, bote_f=2, cabeceo=1.4, balanceo=2.4, guinada=1.6,
                            vaiven=0.008, cuello=(4.0, 0.0), cola=(7.0, 2.5, 1), alas=2.0, adelanto=-0.01, bajar=0.012),
    'Girar_D': dict(fase={'DD': 0.0, 'TI': 0.0, 'DI': 0.5, 'TD': 0.5}, apoyo=0.58, largo=0.0, alto=0.06, dir=1,
                    alto_cuerpo=None, giro=34.0, bote=0.008, bote_f=2, cabeceo=1.0, balanceo=3.0, guinada=0.0,
                    vaiven=0.006, cuello=(3.0, 0.0), cola=(10.0, 2.0, 1), alas=2.0, adelanto=0.0, mirar=18.0),
    'Girar_I': dict(fase={'DI': 0.0, 'TD': 0.0, 'DD': 0.5, 'TI': 0.5}, apoyo=0.58, largo=0.0, alto=0.06, dir=1,
                    alto_cuerpo=None, giro=-34.0, bote=0.008, bote_f=2, cabeceo=1.0, balanceo=3.0, guinada=0.0,
                    vaiven=0.006, cuello=(3.0, 0.0), cola=(10.0, 2.0, 1), alas=2.0, adelanto=0.0, mirar=-18.0),
}


def pie(clip, cfg, nombre, fi, T, reposo):
    """Objetivo del punto de apoyo de un pie (mundo, cuerpo quieto en el origen) y su inclinación extra."""
    b = cfg['apoyo']
    L = cfg['largo'] * cfg['dir']
    v = L / (b * T)                       # velocidad del suelo bajo el cuerpo (m/s)
    giro = math.radians(cfg.get('giro', 0.0))
    w = giro / (b * T)                   # rad/s del suelo alrededor del cuerpo al girar
    x0, y0, z0 = reposo
    if fi < b:                            # apoyo: el pie queda en el suelo y el suelo corre hacia atrás
        u = fi / b
        z = z0 + L / 2 - L * u
        a = giro / 2 - giro * u
        x, zz = x0 * math.cos(a) + (z - z0 + z0) * math.sin(a), -x0 * math.sin(a) + z * math.cos(a)
        y = y0
        pit = 0.0
        if u > 0.72:                      # se despega de talón
            pit = math.radians(26.0) * suave((u - 0.72) / 0.28)
        if u < 0.08:                      # recibe el peso
            pit = math.radians(-6.0) * (1 - u / 0.08)
        return np.array([x, y, zz]), pit
    u = (fi - b) / (1 - b)                # en el aire
    D = (1 - b) * T
    z = hermite(z0 - L / 2, z0 + L / 2, -v, -v, u, D)
    a = hermite(-giro / 2, giro / 2, -w, -w, u, D)
    x, zz = x0 * math.cos(a) + z * math.sin(a), -x0 * math.sin(a) + z * math.cos(a)
    h = cfg['alto'] * math.sin(math.pi * min(1.0, u ** 0.85)) ** 1.2
    pit = math.radians(26.0) * (1 - suave(min(1, u / 0.35))) + math.radians(38.0) * math.sin(math.pi * u) ** 2
    if u > 0.8:
        pit = pit * (1 - (u - 0.8) / 0.2) + math.radians(-6.0) * ((u - 0.8) / 0.2)
    return np.array([x, y0 + h, zz]), pit


def onda(t, T, a, fase):
    return a * math.sin(2 * math.pi * (t / T) + fase)


def generar(esq, clip, cfg, base, apoyo_y, reposo_pies, pitch_garra):
    T = esq.largo(clip)
    n = max(8, int(round(T * FPS)))
    tiempos = np.linspace(0, T, n + 1)
    out = {}

    def pon(nodo, path, k, v):
        out.setdefault(nodo, {}).setdefault(path, [None] * (n + 1))[k] = np.array(v, float)

    t_tor0 = esq.valor('Idle_loop', 'Torax', 'translation', 0)
    if cfg['alto_cuerpo'] == 'clip':
        tr = esq.pista(clip, 'Torax', 'translation')
        alto = float(tr[1][:, 1].mean())
    else:
        alto = float(t_tor0[1]) - cfg.get('bajar', 0.0)
    base_cuello = esq.media(clip, 'Cuello')
    base_cabeza = esq.media(clip, 'Cabeza')
    base_alas = {a: esq.media(clip, a) for a in ('Ala_D', 'Ala_I', 'Abanico_D', 'Abanico_I')}
    pesos = np.array([0.02, 0.02, 0.06, 0.004, 0.08])
    patas = {k: Pata(esq, v, base) for k, v in PATAS.items()}
    for k, p in patas.items():
        p.apoyo = APOYO[k]
    d_prev = {k: np.zeros(5) for k in patas}
    errores = []
    for k, t in enumerate(tiempos):
        f = (t / T) % 1.0
        if k == n:
            f = 0.0
        tt = f * T
        # ---------------------------------------------------------------- cuerpo
        if cfg.get('galope'):
            # galope: las traseras empujan (0-0.35), el cuerpo se estira; las delanteras reciben (0.44-0.8); al aire
            y = alto + cfg['bote'] * (0.55 * math.cos(2 * math.pi * (f - 0.92)) + 0.45 * math.cos(4 * math.pi * (f - 0.2)))
            cab = cfg['cabeceo'] * math.cos(2 * math.pi * (f - 0.70))
            bal = cfg['balanceo'] * math.sin(2 * math.pi * (f - 0.1))
            gui = cfg['guinada'] * math.sin(2 * math.pi * (f - 0.25))
            x = cfg['vaiven'] * math.sin(2 * math.pi * (f - 0.1))
        else:
            ff = cfg.get('bote_f', 2)
            y = alto + cfg['bote'] * math.cos(2 * math.pi * ff * (f - 0.12))
            cab = cfg['cabeceo'] * math.sin(2 * math.pi * ff * (f - 0.05))
            # se mece hacia el lado de la trasera que carga
            bal = cfg['balanceo'] * math.sin(2 * math.pi * (f - 0.06))
            gui = cfg['guinada'] * math.sin(2 * math.pi * (f + 0.18))
            x = cfg['vaiven'] * math.sin(2 * math.pi * (f - 0.02))
        zc = cfg['adelanto']
        q_tor = ypr(gui, cab, bal)
        pon('Torax', 'translation', k, [x, y, zc])
        pon('Torax', 'rotation', k, q_tor)
        Mtor = matriz(np.array([x, y, zc]), q_tor)
        # ---------------------------------------------------------------- patas
        for nom, p in patas.items():
            fi = (f + cfg['fase'][nom]) % 1.0
            rp = reposo_pies[nom].copy()
            rp[2] += cfg.get('centro_del', -0.04) if nom[0] == 'D' else cfg.get('centro_tras', 0.0)
            obj, pit = pie(clip, cfg, nom, fi, T, rp)
            obj[1] = apoyo_y[nom] + (obj[1] - reposo_pies[nom][1])
            d, err = resolver(p, Mtor, obj, pitch_garra[nom] + pit, d_prev[nom], pesos)
            d_prev[nom] = d
            errores.append(err)
            qs = [qmul(qx(d[0]), qmul(qz(d[4]), p.q0[0])), qmul(qx(d[1]), p.q0[1]), qmul(qx(d[2]), p.q0[2]),
                  qmul(qx(d[3]), p.q0[3])]
            for nn, q in zip(p.n, qs):
                pon(nn, 'rotation', k, q)
        # ---------------------------------------------------------------- cuello y cabeza (compensan con retraso)
        a_cue, inc = cfg['cuello']
        f_l = (f - 0.06) % 1.0
        if cfg.get('galope'):
            cab_l = cfg['cabeceo'] * math.cos(2 * math.pi * (f_l - 0.70))
            sube = a_cue * math.cos(2 * math.pi * (f_l - 0.35))
        else:
            cab_l = cfg['cabeceo'] * math.sin(2 * math.pi * cfg.get('bote_f', 2) * (f_l - 0.05))
            sube = a_cue * math.sin(2 * math.pi * cfg.get('bote_f', 2) * (f_l - 0.15))
        mirar = cfg.get('mirar', 0.0) * (0.75 + 0.25 * math.sin(2 * math.pi * f))
        gui_l = cfg['guinada'] * math.sin(2 * math.pi * (f_l + 0.18))
        q_cue = qmul(ypr(-0.6 * gui_l + mirar * 0.6, -0.55 * cab_l + sube * 0.5 + inc, 0.0), base_cuello)
        q_cab = qmul(ypr(mirar * 0.4 - 0.3 * gui_l, -0.45 * cab_l - sube * 0.6 - 0.8 * inc, -0.4 * bal), base_cabeza)
        pon('Cuello', 'rotation', k, q_cue)
        pon('Cabeza', 'rotation', k, q_cab)
        # ---------------------------------------------------------------- cola: onda que viaja hacia la punta
        a_y, a_p, frec = cfg['cola']
        for i, c in enumerate(COLA):
            r = i / (len(COLA) - 1)
            amp = 0.35 + 0.65 * r
            fase = -0.55 * i
            yaw = a_y * amp * math.sin(2 * math.pi * frec * f + fase) - (gui * 0.35 if i == 0 else 0.0)
            if cfg.get('galope'):
                pit = a_p * amp * math.cos(2 * math.pi * (f - 0.70) - 0.5 * i) * 0.6
            else:
                pit = a_p * amp * math.sin(2 * math.pi * cfg.get('bote_f', 2) * f - 0.5 * i - 1.0)
            if cfg.get('giro'):
                yaw += -0.35 * cfg['giro'] * (0.2 + 0.8 * r) * (0.8 + 0.2 * math.sin(2 * math.pi * f - 0.5 * i)) / 9
            q0 = base[c]
            pon(c, 'rotation', k, qmul(ypr(yaw, pit, 0.0), q0))
        # ---------------------------------------------------------------- alas plegadas: rebote con retraso
        reb = cfg['alas'] * math.cos(2 * math.pi * cfg.get('bote_f', 1 if cfg.get('galope') else 2) * (f - 0.2))
        pon('Ala_D', 'rotation', k, qmul(ypr(0, 0, -reb), base_alas['Ala_D']))
        pon('Ala_I', 'rotation', k, qmul(ypr(0, 0, reb), base_alas['Ala_I']))
        pon('Abanico_D', 'rotation', k, qmul(ypr(0, 0, -0.5 * reb), base_alas['Abanico_D']))
        pon('Abanico_I', 'rotation', k, qmul(ypr(0, 0, 0.5 * reb), base_alas['Abanico_I']))
    # bucle perfecto: el último cuadro = el primero
    for nodo in out:
        for path in out[nodo]:
            out[nodo][path][-1] = out[nodo][path][0]
    return tiempos, out, max(errores)


# ----------------------------------------------------------------------------------------------- vuelo y espera
def capa(esq, clip, base):
    """Encima del clip original: rebote del cuerpo con los aletazos, cuello que compensa, cola en onda y patas que
    cuelgan con retraso. Lo demás (alas, efectos) queda igual."""
    T = esq.largo(clip)
    n = max(8, int(round(T * FPS)))
    tiempos = np.linspace(0, T, n + 1)
    vuelo = clip != 'Idle_loop'
    ala = np.array([esq.valor(clip, 'Ala_D', 'rotation', t) for t in tiempos])
    # ángulo del ala en Z (aletazo) normalizado de -1 a 1
    ang = np.array([math.atan2(2 * (q[3] * q[2] + q[0] * q[1]), 1 - 2 * (q[1] ** 2 + q[2] ** 2)) for q in ala])
    rng = ang.max() - ang.min()
    alet = (ang - ang.mean()) / (rng / 2) if rng > math.radians(6) else np.zeros_like(ang)
    plano = rng <= math.radians(6)
    out = {}

    def pon(nodo, path, k, v):
        out.setdefault(nodo, {}).setdefault(path, [None] * (n + 1))[k] = np.array(v, float)

    def alet_en(t):
        return float(np.interp((t % T), tiempos, alet))

    retraso = 0.18 * T
    medias = {c: esq.media(clip, c) for c in COLA}
    for k, t in enumerate(tiempos):
        f = t / T
        if vuelo and not plano:
            s = alet_en(t - retraso)      # alas abajo (s<0 en el ala D) -> el cuerpo sube después
            dy, dp = -0.035 * s, 3.5 * s
        elif vuelo:                        # planeo: ondea despacio con el aire
            s = math.sin(2 * math.pi * f)
            dy, dp = 0.012 * s, 1.5 * math.sin(2 * math.pi * f + 1.0)
        else:                              # espera: respira
            s = math.sin(2 * math.pi * f)
            dy, dp = 0.0, 0.0
        tr = esq.valor(clip, 'Torax', 'translation', t)
        q = esq.valor(clip, 'Torax', 'rotation', t)
        pon('Torax', 'translation', k, tr + np.array([0, dy, 0]))
        pon('Torax', 'rotation', k, qmul(ypr(0, dp, 0), q))
        lag = (t - 0.08 * T)
        s2 = alet_en(lag) if (vuelo and not plano) else math.sin(2 * math.pi * lag / T)
        qc = esq.valor(clip, 'Cuello', 'rotation', t)
        qh = esq.valor(clip, 'Cabeza', 'rotation', t)
        if vuelo:
            pon('Cuello', 'rotation', k, qmul(ypr(2.0 * math.sin(2 * math.pi * f * (1 if plano else 1)), -2.6 * s2, 0), qc))
            pon('Cabeza', 'rotation', k, qmul(ypr(0, 3.2 * s2 - dp * 0.6, 0), qh))
        else:
            pon('Cuello', 'rotation', k, qmul(ypr(2.5 * math.sin(2 * math.pi * f + 0.6), 0, 0), qc))
        # cola: onda; en vuelo sobre todo de arriba abajo, en la espera de lado a lado
        for i, c in enumerate(COLA):
            r = i / (len(COLA) - 1)
            amp = 0.3 + 0.7 * r
            if vuelo:
                fase = 2 * math.pi * f - 0.6 * i
                yaw = 4.0 * amp * math.sin(fase * (1 if plano else 1) + 0.8)
                pit = (6.0 if not plano else 3.0) * amp * math.sin(fase)
            else:
                yaw = 7.0 * amp * math.sin(2 * math.pi * f - 0.5 * i)
                pit = 1.5 * amp * math.sin(4 * math.pi * f - 0.5 * i)
            # el original movía toda la cola igual: se usa solo su pose media y se agrega la onda
            pon(c, 'rotation', k, qmul(ypr(yaw, pit, 0), medias[c]))
        if vuelo:
            for nom, cad in PATAS.items():
                for j2, nn in enumerate(cad):
                    q = esq.valor(clip, nn, 'rotation', t)
                    cuelga = (3.0 + 2.0 * j2) * alet_en(t - (0.22 + 0.07 * j2) * T) if not plano else \
                        (2.0 + j2) * math.sin(2 * math.pi * f - 0.5 * j2)
                    pon(nn, 'rotation', k, qmul(qx(math.radians(cuelga)), q))
    for nodo in out:
        for path in out[nodo]:
            out[nodo][path][-1] = out[nodo][path][0]
    return tiempos, out


# ----------------------------------------------------------------------------------------------- escribir clips
def reemplazar(j, b, clip, tiempos, pistas, idx):
    a = next(x for x in j['animations'] if x['name'] == clip)
    acc_t = agregar_accessor(j, b, tiempos.reshape(-1, 1), 'SCALAR')
    for nodo, paths in pistas.items():
        for path, vals in paths.items():
            arr = np.array(vals)
            if path == 'rotation':
                for i in range(1, len(arr)):
                    if np.dot(arr[i], arr[i - 1]) < 0:
                        arr[i] = -arr[i]
            acc_v = agregar_accessor(j, b, arr, 'VEC4' if path == 'rotation' else 'VEC3')
            ni = idx[nodo]
            canal = next((ch for ch in a['channels'] if ch['target']['node'] == ni and ch['target']['path'] == path), None)
            a['samplers'].append({'input': acc_t, 'output': acc_v, 'interpolation': 'LINEAR'})
            si = len(a['samplers']) - 1
            if canal is None:
                a['channels'].append({'sampler': si, 'target': {'node': ni, 'path': path}})
            else:
                canal['sampler'] = si
    # quitar samplers que ya nadie usa (renumerar)
    usados = sorted({ch['sampler'] for ch in a['channels']})
    nuevo = {old: i for i, old in enumerate(usados)}
    a['samplers'] = [a['samplers'][i] for i in usados]
    for ch in a['channels']:
        ch['sampler'] = nuevo[ch['sampler']]


def compactar(j, b):
    """Rehace el buffer con solo los accessors en uso (los de las pistas viejas se van)."""
    usados = set()
    for m in j['meshes']:
        for p in m['primitives']:
            usados.update(p['attributes'].values())
            if 'indices' in p:
                usados.add(p['indices'])
    for a in j['animations']:
        for s in a['samplers']:
            usados.update([s['input'], s['output']])
    for sk in j.get('skins', []):
        if 'inverseBindMatrices' in sk:
            usados.add(sk['inverseBindMatrices'])
    orden = sorted(usados)
    mapa_acc = {o: i for i, o in enumerate(orden)}
    vistas_usadas = sorted({j['accessors'][i]['bufferView'] for i in orden if 'bufferView' in j['accessors'][i]}
                           | {im['bufferView'] for im in j.get('images', []) if 'bufferView' in im})
    mapa_bv = {o: i for i, o in enumerate(vistas_usadas)}
    nb = bytearray()
    nuevas = []
    for o in vistas_usadas:
        bv = dict(j['bufferViews'][o])
        while len(nb) % 4:
            nb.append(0)
        off = bv.get('byteOffset', 0)
        nb.extend(b[off:off + bv['byteLength']])
        bv['byteOffset'] = len(nb) - bv['byteLength']
        nuevas.append(bv)
    accs = []
    for o in orden:
        a = dict(j['accessors'][o])
        if 'bufferView' in a:
            a['bufferView'] = mapa_bv[a['bufferView']]
        accs.append(a)
    j['accessors'] = accs
    j['bufferViews'] = nuevas
    for im in j.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = mapa_bv[im['bufferView']]
    for m in j['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: mapa_acc[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = mapa_acc[p['indices']]
    for a in j['animations']:
        for s in a['samplers']:
            s['input'] = mapa_acc[s['input']]
            s['output'] = mapa_acc[s['output']]
    for sk in j.get('skins', []):
        if 'inverseBindMatrices' in sk:
            sk['inverseBindMatrices'] = mapa_acc[sk['inverseBindMatrices']]
    return nb


APOYO = {}
CLIPS_ANDAR = ['Caminar_loop', 'Correr_loop', 'Acecho_loop', 'Retroceder_loop', 'Girar_D', 'Girar_I']
CLIPS_CAPA = ['Vuelo_loop', 'Suspendido_loop', 'Planeo_loop', 'Idle_loop']


def calcular(trueno):
    """Calcula las pistas nuevas desde el Dragón del Trueno (el cuerpo es el mismo en los 6)."""
    j, b = leer(trueno)
    if ya_tiene(j):
        sys.exit('%s ya tiene el movimiento nuevo: hay que partir de los .glb originales (git checkout 0345d7e0 -- <archivo>)' % trueno)
    esq = Esqueleto(j, b)
    base = {}
    for n in [x for v in PATAS.values() for x in v] + ['Cuello', 'Cabeza']:
        base[n] = esq.valor('Idle_loop', n, 'rotation', 0)
    for n in COLA:
        base[n] = esq.media('Idle_loop', n)
    # punto de apoyo de cada pata: los vóxeles más bajos de la garra en la pose de espera
    t_tor = esq.valor('Idle_loop', 'Torax', 'translation', 0)
    q_tor = esq.valor('Idle_loop', 'Torax', 'rotation', 0)
    Mtor = matriz(t_tor, q_tor)
    reposo, apoyo_y, pitch_g = {}, {}, {}
    for k, cad in PATAS.items():
        p = Pata(esq, cad, base)
        M = Mtor @ p.cadena(np.zeros(5))
        Pw = (M @ np.c_[p.P, np.ones(len(p.P))].T).T[:, :3]
        ymin = Pw[:, 1].min()
        sel = Pw[:, 1] < ymin + 0.004
        cw = Pw[sel].mean(0)
        APOYO[k] = (np.linalg.inv(M) @ np.r_[cw, 1])[:3]
        reposo[k] = cw
        apoyo_y[k] = cw[1]
        fz = M[:3, 2]
        pitch_g[k] = math.atan2(-fz[1], math.hypot(fz[0], fz[2]))
    resultado = {}
    for clip in CLIPS_ANDAR:
        t, pistas, err = generar(esq, clip, ANDARES[clip], base, apoyo_y, reposo, pitch_g)
        print('  %-16s %3d cuadros  error máx. del pie %.1f mm' % (clip, len(t), err * 1000))
        resultado[clip] = (t, pistas)
    for clip in CLIPS_CAPA:
        t, pistas = capa(esq, clip, base)
        resultado[clip] = (t, pistas)
    return resultado


def ya_tiene(j):
    return bool(j.get('asset', {}).get('extras', {}).get('movimiento_fluido'))


def aplicar(resultado, entrada, salida):
    j, b = leer(entrada)
    if ya_tiene(j):
        sys.exit('%s ya tiene el movimiento nuevo: hay que partir de los .glb originales (git checkout 0345d7e0 -- <archivo>)' % entrada)
    j.setdefault('asset', {}).setdefault('extras', {})['movimiento_fluido'] = True
    idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    for clip, (t, pistas) in resultado.items():
        reemplazar(j, b, clip, t, pistas, idx)
    nb = compactar(j, b)
    escribir(salida, j, nb)


DRAGONES = ['arte3d/pruebas/dragones_elementos/Dragon_%s_Vivo.glb' % e for e in
            ('Trueno', 'Fuego', 'Oscuridad', 'Hielo', 'Tierra')] + ['arte3d/pruebas/dragon_luz/Dragon_Luz_Vivo.glb']

if __name__ == '__main__':
    if sys.argv[1:] == ['--todos']:
        trueno = os.path.join(RAIZ, DRAGONES[0])
        print('Calculando desde', DRAGONES[0])
        res = calcular(trueno)
        for d in DRAGONES:
            aplicar(res, os.path.join(RAIZ, d), os.path.join(RAIZ, d))
            print('  escrito', d)
    else:
        res = calcular(sys.argv[1])
        aplicar(res, sys.argv[1], sys.argv[2])
        print('escrito', sys.argv[2])
