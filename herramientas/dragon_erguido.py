"""Aliento de pie: en tierra el dragón se para en las patas traseras para lanzar el aliento (primero el Trueno).

Encima del clip Aliento (ya con el aliento largo de dragon_aliento_largo.py):
  1. se levanta sobre las patas traseras (el tórax gira hacia arriba sobre la cadera), abre las alas como al despegar,
     encoge las patas delanteras con las garras afuera y apoya la cola en el suelo;
  2. mientras carga, echa la cabeza un poco hacia atrás;
  3. al disparar, baja la cabeza hacia el frente: el chorro largo sale de arriba y pega en el suelo;
  4. al terminar el chorro, baja y vuelve a las cuatro patas (el clip dura EXTRA s más).
Las patas traseras quedan clavadas en el suelo (IK). Los efectos del aliento no se tocan (van en la cabeza).

Uso: python3 herramientas/dragon_erguido.py [glb ...]   (sin argumentos: el Dragón del Trueno);  --todos: los seis
     Deja dos clips: Aliento (en cuatro patas, agachado) y Aliento_de_pie (en dos patas, aleteando).
"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_movimiento as dm

CLIP = 'Aliento'
MODO = 'pie'             # 'pie': se para en dos patas;  'agachado': en cuatro patas, agachado hacia adelante
ALETEO = True            # de pie: aletea para mantener el equilibrio
VEL_ALETEO = 1.35        # el aleteo de Suspendido_loop, un poco más rápido
BOTE = 0.8               # cuánto sube y baja el cuerpo con cada aletazo (del de Suspendido_loop)
AGACHA = 7.0             # grados que baja el pecho en el modo agachado
ALZA = 58.0               # grados que se levanta el tórax
SUBE = (0.08, 0.68)       # se levanta entre estos segundos
BAJA = (3.34, 3.95)       # vuelve a las cuatro patas
EXTRA = 0.50              # el clip se alarga esto (para bajar)
ATRAS = 7.0               # grados que echa el cuerpo atrás mientras carga
DISPARO = (0.98, 1.16)    # baja la cabeza hacia el frente
LARGO_CHORRO = 1.45 * 1.70
FPS = 60
ALAS = ('Ala_D', 'Ala_I', 'Abanico_D', 'Abanico_I')
DRAGONES = dm.DRAGONES


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def campana(u):
    u = min(max(u, 0.0), 1.0)
    return math.sin(math.pi * u) ** 2


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def slerp(a, b, u):
    if np.dot(a, b) < 0:
        b = -b
    return dm.qnorm(a * (1 - u) + b * u)


class FK:
    def __init__(s, esq):
        s.esq = esq
        s.padre = {c: i for i, n in enumerate(esq.j['nodes']) for c in n.get('children', [])}
        s.cache = {}

    def cadena(s, nombre):
        if nombre not in s.cache:
            i = s.esq.idx[nombre]
            c = []
            while i is not None:
                c.append(s.esq.j['nodes'][i]['name'])
                i = s.padre.get(i)
            s.cache[nombre] = c[::-1]
        return s.cache[nombre]

    def M(s, nombre, t, pose):
        M = np.eye(4)
        for nm in s.cadena(nombre):
            tr = pose.get((nm, 'translation'))
            q = pose.get((nm, 'rotation'))
            if tr is None:
                tr = s.esq.valor(CLIP, nm, 'translation', t)
            if q is None:
                q = s.esq.valor(CLIP, nm, 'rotation', t)
            L = dm.matriz(np.array(tr, float), np.array(q, float))
            sc = s.esq.valor(CLIP, nm, 'scale', t)
            L[:3, :3] = L[:3, :3] * np.array(sc, float)[None, :]
            M = M @ L
        return M


def apoyos(esq):
    """Punto de apoyo de cada garra (marco de la garra) en la pose de espera, como dragon_movimiento."""
    base = {n: esq.valor('Idle_loop', n, 'rotation', 0) for v in dm.PATAS.values() for n in v}
    Mtor = dm.matriz(esq.valor('Idle_loop', 'Torax', 'translation', 0), esq.valor('Idle_loop', 'Torax', 'rotation', 0))
    out = {}
    for k, cad in dm.PATAS.items():
        p = dm.Pata(esq, cad, base)
        M = Mtor @ p.cadena(np.zeros(5))
        Pw = (M @ np.c_[p.P, np.ones(len(p.P))].T).T[:, :3]
        sel = Pw[:, 1] < Pw[:, 1].min() + 0.004
        out[k] = (np.linalg.inv(M) @ np.r_[Pw[sel].mean(0), 1])[:3]
    return out


def hacer(j, b):
    esq = dm.Esqueleto(j, b)
    fk = FK(esq)
    L = esq.largo(CLIP)
    Ln = L + EXTRA
    T = np.round(np.arange(0, Ln + 1e-6, 1.0 / FPS), 6)
    if T[-1] < Ln - 1e-6:
        T = np.append(T, Ln)
    ap = apoyos(esq)
    patas = {k: dm.Pata(esq, v, {n: esq.valor(CLIP, n, 'rotation', 0) for n in v}) for k, v in dm.PATAS.items()}
    for k in patas:
        patas[k].apoyo = ap[k]
    cadera = np.mean([esq.T['Brazo_Trasera_D'], esq.T['Brazo_Trasera_I']], axis=0)
    alas_arriba = {a: esq.valor('Despegue', a, 'rotation', 0.40) for a in ALAS}
    Ls = esq.largo('Suspendido_loop')
    media_susp = {a: esq.media('Suspendido_loop', a) for a in ALAS}
    y_susp = float(np.mean([esq.valor('Suspendido_loop', 'Torax', 'translation', x)[1] for x in np.linspace(0, Ls, 90)]))

    def fase_aleteo(tau):
        return ((tau - SUBE[0]) * VEL_ALETEO) % Ls
    cola = dm.COLA
    pesos = np.array([0.02, 0.02, 0.06, 0.004, 0.08])
    d_prev = {k: np.zeros(5) for k in patas}
    giro_cola_prev = 0.0
    pistas = {}
    errores, pegas = [], []

    def pon(nodo, path, v):
        pistas.setdefault((nodo, path), []).append(np.array(v, float))

    abrir = {}

    def abrir_ala(a, pose, t, q_tor):
        """Giro extra del ala (en el marco del tórax) para que el abanico quede a los lados y arriba, con el
        tórax ya alzado del todo."""
        lado = 1 if a.endswith('D') else -1
        ab = 'Abanico_' + a[-1]
        p_full = dict(pose)
        Tb = np.array(esq.valor(CLIP, 'Torax', 'translation', t), float)
        qb = np.array(esq.valor(CLIP, 'Torax', 'rotation', t), float)
        qf = dm.qmul(dm.ypr(0, -ALZA, 0), qb)
        p_full[('Torax', 'rotation')] = qf
        p_full[('Torax', 'translation')] = Tb + dm.qmat(qb) @ cadera - dm.qmat(qf) @ cadera
        base_ala = slerp(np.array(esq.valor(CLIP, a, 'rotation', t), float), alas_arriba[a], 0.85)
        p_full[(ab, 'rotation')] = slerp(np.array(esq.valor(CLIP, ab, 'rotation', t), float), alas_arriba[ab], 0.85)
        Mt = fk.M('Torax', t, p_full)
        hombro = fk.M(a, t, p_full)[:3, 3]
        r = np.linalg.norm(fk.M(ab, t, p_full)[:3, 3] - hombro)
        dirw = np.array([lado * 0.80, 0.60, 0.05])
        obj = hombro + dirw / np.linalg.norm(dirw) * r
        mejor = None
        for yw in range(-60, 61, 10):
            for pt in range(-80, 81, 10):
                for rl in range(-80, 81, 10):
                    qe = dm.ypr(yw, pt, rl)
                    p_full[(a, 'rotation')] = dm.qmul(qe, base_ala)
                    dd = np.linalg.norm(fk.M(ab, t, p_full)[:3, 3] - obj)
                    if mejor is None or dd < mejor[0]:
                        mejor = (dd, qe)
        return mejor[1]

    for tau in T:
        t = min(tau, L)
        w = suave((tau - SUBE[0]) / (SUBE[1] - SUBE[0])) * (1 - suave((tau - BAJA[0]) / (BAJA[1] - BAJA[0])))
        atras = ATRAS * campana((tau - 0.55) / (DISPARO[1] - 0.55)) * w
        th = ALZA * w + atras if MODO == 'pie' else -AGACHA * w
        pose = {}
        # ---------------------------------------------------------------- tórax: gira hacia arriba sobre la cadera
        Tb = np.array(esq.valor(CLIP, 'Torax', 'translation', t), float)
        qb = np.array(esq.valor(CLIP, 'Torax', 'rotation', t), float)
        q = dm.qmul(dm.ypr(0, -th, 0), qb)
        sube_y = np.array([0, 0.03 * w, 0]) if MODO == 'pie' else np.array([0, -0.05 * w, 0.03 * w])
        if MODO == 'pie' and ALETEO:
            # cada aletazo lo sostiene: el cuerpo sube y baja con el aleteo (como al quedarse en el aire)
            dy = esq.valor('Suspendido_loop', 'Torax', 'translation', fase_aleteo(tau))[1] - y_susp
            sube_y = sube_y + np.array([0, BOTE * dy * w, 0])
        Tn = Tb + dm.qmat(qb) @ cadera - dm.qmat(q) @ cadera + sube_y
        pose[('Torax', 'translation')] = Tn
        pose[('Torax', 'rotation')] = q
        Mtor_b = dm.matriz(Tb, qb)
        Mtor = dm.matriz(Tn, q)
        # ---------------------------------------------------------------- patas traseras clavadas donde estaban
        for k in ('TD', 'TI'):
            p = patas[k]
            p.q0 = [np.array(esq.valor(CLIP, n, 'rotation', t), float) for n in p.n]
            Mg = Mtor_b @ p.cadena(np.zeros(5))
            obj = (Mg @ np.r_[p.apoyo, 1])[:3]
            fz = Mg[:3, 2]
            pit = math.atan2(-fz[1], math.hypot(fz[0], fz[2]))
            d, err = dm.resolver(p, Mtor, obj, pit, d_prev[k], pesos)
            d_prev[k] = d
            errores.append(err)
            qs = [dm.qmul(dm.qx(d[0]), dm.qmul(dm.qz(d[4]), p.q0[0])), dm.qmul(dm.qx(d[1]), p.q0[1]),
                  dm.qmul(dm.qx(d[2]), p.q0[2]), dm.qmul(dm.qx(d[3]), p.q0[3])]
            for nn, qq in zip(p.n, qs):
                pose[(nn, 'rotation')] = qq
        # ---------------------------------------------------------------- patas delanteras
        f_fu = suave((tau - 1.0) / 0.3) * (1 - suave((tau - 3.15) / 0.3))
        aprieta = campana((tau - 0.62) / 0.55)
        for k in ('DD', 'DI'):
            p = patas[k]
            lado = 1 if k == 'DD' else -1
            p.q0 = [np.array(esq.valor(CLIP, n, 'rotation', t), float) for n in p.n]
            if MODO == 'pie':
                # de pie: al subir se encogen, al cargar aprietan las garras y al disparar quedan firmes, abiertas
                # hacia adelante y a los lados (pecho abierto), con la respiración y un temblor leve por el chorro
                recog = np.array([-1.15, 1.55, -0.6, -0.4, lado * 0.12])
                firme = np.array([-0.95, 0.95, -0.20, 0.35, lado * 0.28])
                d = recog * (1 - f_fu) + firme * f_fu
                d = d + np.array([0.2, 0.15, -0.3, -0.5, 0.0]) * aprieta
                d = d + f_fu * np.array([0.04 * math.sin(2 * math.pi * 0.9 * tau), 0.03 * math.sin(2 * math.pi * 0.9 * tau - 0.6),
                                         0.0, 0.0, 0.0])
                d = d + f_fu * np.array([0.02 * math.sin(2 * math.pi * 9 * tau + lado), 0.02 * math.sin(2 * math.pi * 11 * tau),
                                         0.015 * math.sin(2 * math.pi * 13 * tau + 2 * lado), 0.0, 0.0])
                d = d * w
            else:
                # agachado: las delanteras se abren un poco y quedan clavadas en el suelo (IK)
                Mg = Mtor_b @ p.cadena(np.zeros(5))
                obj = (Mg @ np.r_[p.apoyo, 1])[:3] + np.array([lado * 0.08, 0.0, 0.06]) * w
                fz = Mg[:3, 2]
                pit = math.atan2(-fz[1], math.hypot(fz[0], fz[2]))
                d, err = dm.resolver(p, Mtor, obj, pit, d_prev[k], pesos)
                d_prev[k] = d
                errores.append(err)
            q0 = p.q0
            qs = [dm.qmul(dm.qx(d[0]), dm.qmul(dm.qz(d[4]), q0[0])), dm.qmul(dm.qx(d[1]), q0[1]),
                  dm.qmul(dm.qx(d[2]), q0[2]), dm.qmul(dm.qx(d[3]), q0[3])]
            for nn, qq in zip(p.n, qs):
                pose[(nn, 'rotation')] = qq
        # ---------------------------------------------------------------- alas abiertas hacia los lados y arriba
        for a in ALAS:
            qa = np.array(esq.valor(CLIP, a, 'rotation', t), float)
            lado = 1 if a.endswith('D') else -1
            ab = slerp(qa, alas_arriba[a], (0.85 if MODO == 'pie' else 0.45) * w)
            if a.startswith('Ala') and MODO == 'pie':
                if a not in abrir:
                    abrir[a] = abrir_ala(a, pose, t, q)
                ab = dm.qmul(slerp(np.array([0, 0, 0, 1.0]), abrir[a], w), ab)
                if not ALETEO:
                    ab = dm.qmul(dm.ypr(0, 0, -lado * 4.0 * w * math.sin(2 * math.pi * 1.3 * tau)), ab)
            if MODO == 'pie' and ALETEO:
                dq = dm.qmul(esq.valor('Suspendido_loop', a, 'rotation', fase_aleteo(tau)), qinv(media_susp[a]))
                ab = dm.qmul(slerp(np.array([0, 0, 0, 1.0]), dq, w), ab)
            pose[(a, 'rotation')] = ab
        # ---------------------------------------------------------------- cuello y cabeza
        qc = np.array(esq.valor(CLIP, 'Cuello', 'rotation', t), float)
        qh = np.array(esq.valor(CLIP, 'Cabeza', 'rotation', t), float)
        # compensa parte del alzado (mira al cielo mientras carga)
        comp = 0.45 * ALZA * w if MODO == 'pie' else 12.0 * w - 2.0 * ATRAS * campana((tau - 0.55) / (DISPARO[1] - 0.55)) * w
        reparto = (0.35, 0.65) if MODO == 'pie' else (0.6, 0.4)

        def con_pitch(phi):
            pose[('Cuello', 'rotation')] = dm.qmul(dm.ypr(0, comp + reparto[0] * phi, 0), qc)
            pose[('Cabeza', 'rotation')] = dm.qmul(dm.ypr(0, reparto[1] * phi, 0), qh)

        def chorro():
            Mh = fk.M('Relampago0', t, pose)
            d = Mh[:3, :3] @ np.array([0, 0, 1.0])
            d = d / np.linalg.norm(d)
            return Mh[:3, 3], d

        a_fuego = suave((tau - DISPARO[0]) / (DISPARO[1] - DISPARO[0])) * (1 - suave((tau - BAJA[0] + 0.05) / 0.3))
        phi = 0.0
        if a_fuego > 0:
            # baja la cabeza hasta que la punta del chorro toque el suelo
            def error(ph):
                con_pitch(ph)
                o, d = chorro()
                return o[1] + d[1] * LARGO_CHORRO * 0.97
            lo, hi = -40.0, 110.0
            if error(lo) * error(hi) < 0:
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if error(lo) * error(mid) <= 0:
                        hi = mid
                    else:
                        lo = mid
                phi = a_fuego * (lo + hi) / 2
        con_pitch(phi)
        if a_fuego > 0.99:
            o, d = chorro()
            pegas.append((o[1], math.degrees(math.asin(-d[1]))))
        # ---------------------------------------------------------------- cola apoyada en el suelo
        qcol = [np.array(esq.valor(CLIP, c, 'rotation', t), float) for c in cola]

        def cola_con(g):
            pose[(cola[0], 'rotation')] = dm.qmul(dm.ypr(0, g, 0), qcol[0])
            for i in range(1, len(cola)):
                pose[(cola[i], 'rotation')] = dm.qmul(dm.ypr(0, -g * 0.10 * (1 if i < 4 else 0), 0), qcol[i])
            return min(fk.M(c, t, pose)[1, 3] for c in cola[1:] + ['Rayo_caudal'])

        g = giro_cola_prev
        if w > 1e-3 and MODO == 'pie':
            lo, hi = -90.0, 90.0
            # el lado que sube la cola: el que deja el punto más bajo más alto
            sube = 1.0 if cola_con(20) > cola_con(-20) else -1.0
            lo, hi = 0.0, 90.0
            for _ in range(30):
                mid = (lo + hi) / 2
                if cola_con(sube * mid) < 0.05:
                    lo = mid
                else:
                    hi = mid
            g = sube * hi
        else:
            g = 0.0
        cola_con(g)
        giro_cola_prev = g
        # ---------------------------------------------------------------- guardar
        for (nm, path), v in pose.items():
            pon(nm, path, v)
    return T, pistas, max(errores), pegas


def aplicar(ruta):
    j, b = dm.leer(ruta)
    ex = j.setdefault('asset', {}).setdefault('extras', {})
    if not ex.get('aliento_largo'):
        sys.exit('%s: primero el aliento largo (dragon_aliento_largo.py)' % ruta)
    clips_hechos = ex.setdefault('aliento_de_pie', {})
    if CLIP in clips_hechos:
        sys.exit('%s: %s ya está hecho; vuelve el archivo a como estaba antes para rehacerlo' % (ruta, CLIP))
    esq = dm.Esqueleto(j, b)
    L = esq.largo(CLIP)
    T, pistas, err, pegas = hacer(j, b)
    an = esq.anims[CLIP]
    idx = esq.idx
    # todas las pistas al tiempo nuevo (las que no se tocan siguen igual y se quedan quietas al final)
    acc_t = dm.agregar_accessor(j, b, T.reshape(-1, 1), 'SCALAR')
    hechos = set()
    nuevos_s = []
    for ch in an['channels']:
        nm = j['nodes'][ch['target']['node']]['name']
        path = ch['target']['path']
        if (nm, path) in pistas:
            arr = np.array(pistas[(nm, path)])
        else:
            arr = np.array([esq.valor(CLIP, nm, path, min(t, L)) for t in T], float)
        if path == 'rotation':
            for i in range(1, len(arr)):
                if np.dot(arr[i], arr[i - 1]) < 0:
                    arr[i] = -arr[i]
        nuevos_s.append({'input': acc_t, 'output': dm.agregar_accessor(j, b, arr, 'VEC4' if path == 'rotation' else 'VEC3'),
                         'interpolation': 'LINEAR'})
        ch['sampler'] = len(nuevos_s) - 1
        hechos.add((nm, path))
    for (nm, path), vals in pistas.items():
        if (nm, path) in hechos:
            continue
        arr = np.array(vals)
        if path == 'rotation':
            for i in range(1, len(arr)):
                if np.dot(arr[i], arr[i - 1]) < 0:
                    arr[i] = -arr[i]
        nuevos_s.append({'input': acc_t, 'output': dm.agregar_accessor(j, b, arr, 'VEC4' if path == 'rotation' else 'VEC3'),
                         'interpolation': 'LINEAR'})
        an['channels'].append({'sampler': len(nuevos_s) - 1, 'target': {'node': idx[nm], 'path': path}})
    an['samplers'] = nuevos_s
    clips_hechos[CLIP] = {'modo': MODO, 'aleteo': ALETEO and MODO == 'pie', 'largo_clip': round(float(T[-1]), 2)}
    nb = dm.compactar(j, b)
    dm.escribir(ruta, j, nb)
    return T[-1], err, pegas


def copiar_clip(ruta, de, a):
    """Agrega el clip `a` como copia de `de` (mismas pistas), si no está."""
    import copy
    j, b = dm.leer(ruta)
    if any(x['name'] == a for x in j['animations']):
        return
    nuevo = copy.deepcopy(next(x for x in j['animations'] if x['name'] == de))
    nuevo['name'] = a
    j['animations'].append(nuevo)
    dm.escribir(ruta, j, b)


def ambos(ruta):
    """Las dos formas de lanzar el aliento en tierra:
    Aliento         -> en cuatro patas, agachado hacia adelante (modo agachado)
    Aliento_de_pie  -> de pie en dos patas, aleteando para mantener el equilibrio (modo pie)"""
    global CLIP, MODO
    copiar_clip(ruta, 'Aliento', 'Aliento_de_pie')
    res = []
    for clip, modo in (('Aliento', 'agachado'), ('Aliento_de_pie', 'pie')):
        CLIP, MODO = clip, modo
        res.append((clip, modo) + tuple(aplicar(ruta)))
    return res


if __name__ == '__main__':
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--todos' in sys.argv:
        args = [os.path.join(raiz, d) for d in DRAGONES]
    elif not args:
        args = [os.path.join(raiz, DRAGONES[0])]
    for r in args:
        for clip, modo, Lf, err, pegas in ambos(r):
            ys = [p[0] for p in pegas]
            an = [p[1] for p in pegas]
            print('%s: %s (%s), clip %.2f s, error máx. de las patas %.1f mm, boca a %.2f-%.2f m del suelo, '
                  'chorro %.0f-%.0f° hacia abajo' % (os.path.basename(r), clip, modo, Lf, err * 1000, min(ys), max(ys), min(an), max(an)))
