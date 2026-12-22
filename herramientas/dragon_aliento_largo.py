"""Aliento más largo para los dragones (primero el Dragón del Trueno).

Cambia dos animaciones: Aliento (en tierra) y Aliento_aereo (atacando en vuelo).

  - DURA MÁS: el chorro salía 0,45 s. Ahora sale FUEGO segundos. La carga (antes del chorro) queda igual.
      * el chorro, los remolinos, los aros, el estallido y la onda repiten su parte del medio sin cortes
        (los giros siguen girando: cada vuelta parte donde terminó la anterior);
      * los brillos del cuerpo (chispas, fulgor, órbitas...) repiten la ventana del chorro;
      * el cuerpo hace su misma pose de tiro, más lenta, y el cuello barre de un lado a otro (el chorro barre);
      * en vuelo las alas siguen aleteando como en Suspendido_loop (si no, se quedarían casi quietas).
  - LLEGA MÁS LEJOS: en tierra el chorro pasa de 1,45 m a 1,45 * LARGO_TIERRA. En vuelo el chorro se levanta un poco
    para pegar en el suelo más adelante (a ALCANCE_AEREO m de la boca, en horizontal) y se alarga hasta el suelo.

Uso: python3 herramientas/dragon_aliento_largo.py [glb ...]   (sin argumentos: el Dragón del Trueno)
     --todos   los seis dragones
"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_movimiento as dm

FUEGO = 2.40            # segundos que sale el chorro (antes 0,45)
ENTRA, SALE = 0.10, 0.10  # lo que tarda en encenderse y en apagarse (se toma del original)
LARGO_TIERRA = 1.70     # el chorro en tierra: 1,45 m -> 2,47 m
ANCHO = 1.12            # un poco más grueso, para que no se vea flaco al alargarlo
ESTALLIDO = 1.25        # el estallido y la onda, un poco más grandes
ALCANCE_AEREO = 2.10    # en vuelo, metros (en horizontal) de la boca a donde pega en el suelo
HUNDE = 1.10            # el chorro entra un poco en el suelo
BARRIDO = (8.0, 6.0)    # grados de barrido del cuello (tierra, vuelo)
BOCA = np.array([0.0, -0.02695, 0.2835])
FPS = 60

CHORRO = ("Relampago", "Vortice", "Estallido", "Onda", "Pulso", "Nucleo")
BRILLOS = ("Chispa", "Fulgor", "Orbita", "Astas", "Caudal", "Latigo", "Ala_ion", "Mandibula_viva", "Garras_")
ALAS = ("Ala_D", "Ala_I", "Abanico_D", "Abanico_I")
DRAGONES = ["arte3d/pruebas/dragones_elementos/Dragon_%s_Vivo.glb" % e for e in ("Trueno", "Fuego", "Oscuridad", "Hielo", "Tierra")] + \
           ["arte3d/pruebas/dragon_luz/Dragon_Luz_Vivo.glb"]


def es(nm, pref):
    return any(nm.startswith(p) for p in pref)


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qpot(q, k):
    """q elevado a k (k entero >= 0)."""
    r = np.array([0.0, 0.0, 0.0, 1.0])
    for _ in range(k):
        r = dm.qmul(q, r)
    return r


def slerp(a, b, u):
    if np.dot(a, b) < 0:
        b = -b
    return dm.qnorm(a * (1 - u) + b * u)


def quat_x(g):
    a = math.radians(g) / 2
    return np.array([math.sin(a), 0.0, 0.0, math.cos(a)])


def rot_x(v, g):
    a = math.radians(g)
    c, s = math.cos(a), math.sin(a)
    return np.array([v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]])


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


class Mundo:
    """Matriz de mundo de un nodo en un instante de un clip (para medir dónde pega el chorro)."""

    def __init__(s, esq):
        s.esq = esq
        s.padre = {c: i for i, n in enumerate(esq.j['nodes']) for c in n.get('children', [])}

    def M(s, clip, nombre, t):
        i = s.esq.idx[nombre]
        cad = []
        while i is not None:
            cad.append(i)
            i = s.padre.get(i)
        M = np.eye(4)
        for i in reversed(cad):
            nm = s.esq.j['nodes'][i]['name']
            L = dm.matriz(s.esq.valor(clip, nm, 'translation', t), s.esq.valor(clip, nm, 'rotation', t))
            L[:3, :3] = L[:3, :3] * np.array(s.esq.valor(clip, nm, 'scale', t), float)[None, :]
            M = M @ L
        return M


def ventana(esq, clip):
    ti, va = esq.pista(clip, 'Relampago0', 'scale')
    on = np.where(np.abs(va).max(1) > 1e-3)[0]
    return float(ti[on[0]]), float(ti[min(on[-1] + 1, len(ti) - 1)])


def encendido(esq, clip, nombre):
    p = esq.pista(clip, nombre, 'scale')
    if p is None:
        return None
    on = np.where(np.abs(p[1]).max(1) > 1e-3)[0]
    return float(p[0][on[0]]) if len(on) else None


def hacer(j, b, clip):
    esq = dm.Esqueleto(j, b)
    mundo = Mundo(esq)
    aereo = clip == 'Aliento_aereo'
    an = esq.anims[clip]
    L = esq.largo(clip)
    F0, F1 = ventana(esq, clip)
    E = F0 + FUEGO                       # nuevo fin del chorro
    extra = E - F1
    L0, L1 = F0 + ENTRA, F1 - SALE       # parte del medio que se repite
    P = L1 - L0
    nuevoL = L + extra
    T = np.round(np.arange(0, nuevoL + 1e-6, 1.0 / FPS), 6)
    if T[-1] < nuevoL - 1e-6:
        T = np.append(T, nuevoL)

    # el cuerpo: entra a velocidad real, se queda en la pose de la mitad del tiro (casi quieto) y sale a velocidad real
    a_, c_ = 0.12, 0.15
    tm = (F0 + F1) / 2

    def t_cuerpo(tau):
        if tau <= F0 + a_:
            return tau
        if tau >= E:
            return tau - extra
        if tau >= E - c_:
            return F1 - (E - tau)
        u = (tau - F0 - a_) / (E - c_ - F0 - a_)
        if u < 0.15:
            return F0 + a_ + (tm - 0.04 - F0 - a_) * suave(u / 0.15)
        if u > 0.85:
            return tm + 0.04 + (F1 - c_ - tm - 0.04) * suave((u - 0.85) / 0.15)
        return tm - 0.04 + 0.08 * (u - 0.15) / 0.7

    def t_ciclo(tau, base, per, fin_rep):
        """Tiempo original y vueltas dadas, para una pista que repite [base, base+per] hasta fin_rep."""
        if tau < base:
            return tau, 0
        if tau >= fin_rep:
            # después de la última vuelta sigue el final original (se apaga), sin saltos
            n = int(round((fin_rep - base) / per))
            return min(base + per + (tau - fin_rep), L), n - 1
        k = int((tau - base) // per)
        return base + (tau - base) - k * per, k

    # alas en vuelo: siguen aleteando como en Suspendido_loop (con la fase más parecida al empezar el chorro)
    if aereo:
        Ls = esq.largo('Suspendido_loop')
        ala0 = [esq.valor(clip, a, 'rotation', F0) for a in ALAS]
        mejor = min(np.linspace(0, Ls, 120, endpoint=False),
                    key=lambda ts: sum(1 - abs(np.dot(a, esq.valor('Suspendido_loop', n, 'rotation', ts))) for a, n in zip(ala0, ALAS)))
        susp_dy = esq.valor('Suspendido_loop', 'Torax', 'translation', 0)
        ys = [esq.valor('Suspendido_loop', 'Torax', 'translation', x)[1] for x in np.linspace(0, Ls, 60)]
        y_media = float(np.mean(ys))

    def peso_alas(tau):
        return suave((tau - F0) / 0.18) * suave((E - tau) / 0.18)

    # cuánto se levanta y se alarga el chorro en vuelo (medido con la pose real a mitad del tiro)
    giro, k_largo = 0.0, LARGO_TIERRA
    if aereo:
        Mh = mundo.M(clip, 'Cabeza', tm)
        q_rel = esq.valor(clip, 'Relampago0', 'rotation', tm)
        boca = (Mh @ np.r_[BOCA, 1])[:3]
        suelo_y = 0.0

        def pega(dg):
            d = Mh[:3, :3] @ dm.qmat(dm.qmul(quat_x(dg), q_rel)) @ np.array([0, 0, 1.0])
            d = d / np.linalg.norm(d)
            if d[1] >= -1e-3:
                return 1e9, 1e9
            s = (suelo_y - boca[1]) / d[1]
            return math.hypot(s * d[0], s * d[2]), s
        h0, s0 = pega(0.0)
        lo, hi = -60.0, 0.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if pega(mid)[0] > ALCANCE_AEREO:
                lo = mid
            else:
                hi = mid
        giro = (lo + hi) / 2
        h1, s1 = pega(giro)
        k_largo = s1 / s0
        info = (h0, s0, h1, s1, giro, boca[1])
    else:
        info = None

    sw_g = BARRIDO[1 if aereo else 0]
    nuevos = []
    for ch in an['channels']:
        nm = j['nodes'][ch['target']['node']]['name']
        path = ch['target']['path']
        vals = []
        es_chorro, es_brillo = es(nm, CHORRO), es(nm, BRILLOS)
        base = L0
        if nm.startswith('Pulso'):
            e0 = encendido(esq, clip, nm)
            base = e0 if e0 is not None and F0 - 1e-6 <= e0 < L0 else L0
        for tau in T:
            if es_chorro:
                t0, k = t_ciclo(tau, base, P, base + P * max(1, int((E - SALE - base) // P)))
                v = np.array(esq.valor(clip, nm, path, t0), float)
                if path == 'rotation' and k:
                    # solo el giro sobre su propio eje (Z, el del chorro): así sigue girando sin cambiar de dirección
                    d = dm.qmul(qinv(esq.valor(clip, nm, path, base)), esq.valor(clip, nm, path, base + P))
                    th = 2 * math.atan2(d[2], d[3])
                    v = dm.qmul(v, dm.qz(th * k))
            elif es_brillo:
                t0, k = t_ciclo(tau, F0, F1 - F0, E)
                v = np.array(esq.valor(clip, nm, path, t0), float)
            else:
                v = np.array(esq.valor(clip, nm, path, t_cuerpo(tau)), float)
                if aereo and nm in ALAS and path == 'rotation' and F0 < tau < E:
                    w = peso_alas(tau)
                    vs = esq.valor('Suspendido_loop', nm, 'rotation', (mejor + tau - F0) % Ls)
                    v = slerp(v, vs, w)
                if aereo and nm == 'Torax' and path == 'translation' and F0 < tau < E:
                    ys = esq.valor('Suspendido_loop', 'Torax', 'translation', (mejor + tau - F0) % Ls)[1]
                    v = v + np.array([0, (ys - y_media) * peso_alas(tau), 0])
                if nm == 'Cuello' and path == 'rotation' and F0 < tau < E:
                    u = (tau - F0) / (E - F0)
                    yaw = sw_g * math.sin(2 * math.pi * u) * math.sin(math.pi * u)
                    v = dm.qmul(v, dm.qy(math.radians(yaw)))
            # largo y alcance
            if es_chorro and nm != 'Nucleo':
                if path == 'translation':
                    k_t = k_largo
                    v = BOCA + rot_x(v - BOCA, giro) * k_t
                elif path == 'rotation' and aereo and not nm.startswith(('Estallido', 'Onda')):
                    v = dm.qmul(quat_x(giro), v)
                elif path == 'scale':
                    if nm.startswith(('Relampago', 'Vortice')):
                        v = v * np.array([ANCHO, ANCHO, k_largo])
                    elif nm.startswith(('Estallido', 'Onda')):
                        v = v * ESTALLIDO
            vals.append(v)
        arr = np.array(vals)
        if path == 'rotation':
            for i in range(1, len(arr)):
                if np.dot(arr[i], arr[i - 1]) < 0:
                    arr[i] = -arr[i]
        nuevos.append((ch, arr, path))

    acc_t = dm.agregar_accessor(j, b, T.reshape(-1, 1), 'SCALAR')
    for ch, arr, path in nuevos:
        s = an['samplers'][ch['sampler']]
        # cada canal con su propio sampler, para no tocar dos veces una salida compartida
        an['samplers'].append({'input': acc_t, 'output': dm.agregar_accessor(j, b, arr, 'VEC4' if path == 'rotation' else 'VEC3'),
                               'interpolation': 'LINEAR'})
        ch['sampler'] = len(an['samplers']) - 1
    usados = {ch['sampler'] for ch in an['channels']}
    viejo_a_nuevo = {}
    sam = []
    for i, s in enumerate(an['samplers']):
        if i in usados:
            viejo_a_nuevo[i] = len(sam)
            sam.append(s)
    an['samplers'] = sam
    for ch in an['channels']:
        ch['sampler'] = viejo_a_nuevo[ch['sampler']]
    return dict(chorro_antes=round(F1 - F0, 2), chorro_ahora=FUEGO, largo_clip=round(nuevoL, 2), info=info)


def aplicar(ruta):
    j, b = dm.leer(ruta)
    b = bytearray(b)
    ex = j.setdefault('asset', {}).setdefault('extras', {})
    if ex.get('aliento_largo'):
        sys.exit('%s ya tiene el aliento largo; para rehacerlo vuelve el archivo a como estaba antes' % ruta)
    res = {}
    for clip in ('Aliento', 'Aliento_aereo'):
        res[clip] = hacer(j, b, clip)
    ex['aliento_largo'] = {'segundos_de_chorro': FUEGO, 'largo_en_tierra_m': round(1.45 * LARGO_TIERRA, 2),
                           'alcance_en_vuelo_m': ALCANCE_AEREO}
    b = dm.compactar(j, b)
    dm.escribir(ruta, j, b)
    return res


if __name__ == '__main__':
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--todos' in sys.argv:
        args = [os.path.join(raiz, d) for d in DRAGONES]
    elif not args:
        args = [os.path.join(raiz, DRAGONES[0])]
    for r in args:
        res = aplicar(r)
        for clip, d in res.items():
            txt = '%s: chorro %.2f s -> %.2f s, clip %.2f s' % (clip, d['chorro_antes'], d['chorro_ahora'], d['largo_clip'])
            if d['info']:
                h0, s0, h1, s1, g, by = d['info']
                txt += ', en vuelo pegaba a %.2f m (chorro %.2f m), ahora a %.2f m (chorro %.2f m), se levanta %.1f°, boca a %.2f m' % (h0, s0, h1, s1, -g, by)
            print(os.path.basename(r), txt)
