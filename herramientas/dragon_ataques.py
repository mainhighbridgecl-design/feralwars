"""Ataques extra para los dragones hechos desde el Dragón del Trueno (se prueban primero en el Trueno y después se pasan
a los 6, que comparten cuerpo).

Coletazo_giratorio (2,35 s, versión 5: la punta de la cola se queda atrás con el viento al girar), rehecho como lo pidió el usuario (más lento, avanza en el aire, cola casi recta con algo de vida): "primero el dragón tiene que salir hacia adelante
golpeando, tiene que avanzar, y la cola tiene que tratar de no doblarse tanto para que pegue directamente con la cola".

  0,00-0,40  carga: se agacha, se tuerce 25° al revés y la cola se empieza a enderezar
  0,40-0,70  embestida: sale hacia adelante (28 cm) con las garras delanteras estiradas y la boca abierta, las
             traseras empujan desde el suelo
  0,70-1,75  salto y vuelta en el aire SIN DEJAR DE AVANZAR (de 25 cm a 1 m, sube 15 cm); frena la vuelta cuando la
             cola pasa por delante, para que se lea el golpe. La cola va casi recta (cada segmento se acerca a la
             dirección del anterior, 80 %), a la altura de la cadera, pero no tiesa: lleva una onda leve que corre
             hacia la punta. Al acelerar queda un poco atrás y al pegar se adelanta
  1,75-2,35  cae 1 m más adelante, se hunde, se pasa unos grados y vuelve; la cola recupera su curva y ondea
El juego tiene que mover al dragón AVANCE metros hacia adelante al terminar (el clip termina con el cuerpo adelantado).
El golpe (la cola pasa por delante) y el avance quedan guardados en asset.extras del GLB.
Las descargas del cuerpo (las del Coletazo original) se encienden en la carga y se apagan al caer.

Uso: python3 herramientas/dragon_ataques.py [--rehacer]  (solo el Dragón del Trueno; --rehacer cambia el que ya tiene)
     python3 herramientas/dragon_ataques.py --todos      (los 6 dragones)
"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_movimiento as dm
from dragon_movimiento import qmul, qx, ypr, matriz, suave, PATAS, COLA

RAIZ = dm.RAIZ
NOMBRE = 'Coletazo_giratorio'
# tiempos (s): carga, embestida hacia adelante, vuelta en el aire, caída
T_CARGA, T_EMB, T_GIRO, LARGO = 0.40, 0.70, 1.75, 2.35
AVANCE = 1.00            # metros que avanza (el juego tiene que mover al dragón esto al terminar)
GIRO_INI, GIRO_FIN = -25.0, 360.0
GOLPE, BARRIDO = None, None   # los calcula calcular(): cuándo la cola pasa por delante


def _c(u):
    return min(1.0, max(0.0, u))


def _ease(u):
    u = _c(u)
    return 0.5 - 0.5 * math.cos(math.pi * u)


def _rapido(u):
    """Arranca rápido y frena al final (para el empujón hacia adelante)."""
    u = _c(u)
    return 1 - (1 - u) ** 2.2


_U = np.linspace(0, 1, 2001)
# velocidad del giro: arranca, FRENA cuando la cola pasa por delante (para que se vea el golpe) y vuelve a acelerar
_V = np.sin(np.pi * _U) * (1 - 0.72 * np.exp(-((_U - 0.52) / 0.14) ** 2))
_F = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2)])
_F /= _F[-1]


def _vuelta(u):
    return float(np.interp(_c(u), _U, _F))


def pose(t):
    """yaw, avance, alto extra, cabeceo, alabeo (grados y metros)."""
    if t < T_CARGA:
        u = _ease(t / T_CARGA)
        return GIRO_INI * u, -0.03 * u, -0.045 * u, 8.0 * u, 0.0
    if t < T_EMB:
        u = (t - T_CARGA) / (T_EMB - T_CARGA)
        yaw = GIRO_INI + 15.0 * _ease(u)
        z = -0.03 + 0.28 * u ** 1.3
        y = -0.045 + 0.09 * math.sin(0.5 * math.pi * u)
        return yaw, z, y, 8.0 - 12.0 * u, 0.0
    if t < T_GIRO:
        u = (t - T_EMB) / (T_GIRO - T_EMB)
        yaw = GIRO_INI + 15.0 + (GIRO_FIN - GIRO_INI - 15.0) * _vuelta(u)
        z = 0.25 + (AVANCE - 0.25) * (1 - (1 - u) ** 1.4)      # sigue avanzando en el aire, sin frenar de golpe
        y = 0.045 * (1 - u) - 0.035 * u + 0.15 * math.sin(math.pi * u)
        return yaw, z, y, -4.0 * (1 - u) + 3.0 * math.sin(math.pi * u), -12.0 * math.sin(math.pi * u)
    v = (t - T_GIRO) / (LARGO - T_GIRO)
    yaw = GIRO_FIN + 8.0 * math.sin(math.pi * _c(v * 1.4)) * (1 - v)
    y = -0.035 * (1 - suave(v)) - 0.012 * math.sin(math.pi * _c(v * 2)) * (1 - v)
    return yaw, AVANCE, y, 7.0 * math.sin(math.pi * _c(v * 1.8)) * (1 - v), 0.0


def aire(t, delantera):
    """0 = pie en el suelo, 1 = pie pegado al cuerpo. Las delanteras salen antes (golpean al avanzar)."""
    a0, a1 = (T_CARGA + 0.02, T_CARGA + 0.10) if delantera else (T_EMB - 0.08, T_EMB + 0.02)
    b0, b1 = T_GIRO - 0.10, T_GIRO + 0.01
    if t < a0 or t >= b1:
        return 0.0
    if t < a1:
        return suave((t - a0) / (a1 - a0))
    if t < b0:
        return 1.0
    return 1 - suave((t - b0) / (b1 - b0))


def recta(t):
    """Cuánto se endereza la cola (0 = su curva de siempre, 1 = recta como un garrote)."""
    if t < T_CARGA:
        return 0.55 * _ease(t / T_CARGA)
    if t < T_GIRO:
        return 0.50 + 0.30 * _ease((t - T_CARGA) / 0.25)
    return 0.80 * (1 - _ease((t - T_GIRO) / 0.40))


def retraso_cola(t):
    """Giro de toda la cola respecto del cuerpo (grados): atrás al acelerar, adelante de golpe al pegar."""
    if t < T_CARGA:
        return 14.0 * _ease(t / T_CARGA)
    if t < T_EMB:
        return 14.0 * (1 - _ease((t - T_CARGA) / (T_EMB - T_CARGA)))
    if t < T_GIRO:
        u = (t - T_EMB) / (T_GIRO - T_EMB)
        return -18.0 * math.sin(math.pi * _c(u / 0.55)) + 16.0 * math.sin(math.pi * _c((u - 0.45) / 0.55))
    return 0.0


def viento_punta():
    """La punta de la cola contra el aire: un resorte amortiguado que se va hacia atrás según la velocidad del giro
    (más rápido, más atrás) y rebota cuando el giro frena. Devuelve el ángulo (grados) en función del tiempo."""
    dt = 1.0 / 600
    ts = np.arange(0, LARGO + dt, dt)
    yaw = np.array([pose(t)[0] for t in ts])
    w = np.gradient(yaw, dt)                       # grados por segundo
    th, v = 0.0, 0.0
    f0, zeta, a = 3.8, 0.18, 0.024                 # 4,2 Hz, poco amortiguado, 0,024 s de arrastre
    k, c = (2 * math.pi * f0) ** 2, 2 * zeta * (2 * math.pi * f0)
    out = []
    for wi in w:
        eq = -a * wi
        acc_ = -k * (th - eq) - c * v
        v += acc_ * dt
        th += v * dt
        out.append(th)
    out = np.array(out)
    return lambda t: float(np.interp(t, ts, out)), lambda t: float(np.interp(t, ts, np.abs(w)))


PESO_PUNTA = [0, 0, 0, 0, 0.15, 0.30, 0.50, 0.75, 1.0]   # la base no se mueve con el viento, la punta sí


def _alinear(a, b):
    """Cuaternión que lleva la dirección a a la b."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    c = np.cross(a, b)
    d = float(np.dot(a, b))
    if d < -0.9999:
        return dm.qeje((0, 1, 0), math.pi)
    q = np.array([c[0], c[1], c[2], 1 + d])
    return q / np.linalg.norm(q)


def _slerp_id(q, s):
    """Mezcla entre la identidad y q."""
    if q[3] < 0:
        q = -q
    ang = 2 * math.acos(min(1.0, q[3]))
    if ang < 1e-8:
        return np.array([0, 0, 0, 1.0])
    eje = q[:3] / math.sin(ang / 2)
    return dm.qeje(eje, ang * s)


def calcular(trueno):
    j, b = dm.leer(trueno)
    esq = dm.Esqueleto(j, b)
    base = {}
    for n in [x for v in PATAS.values() for x in v] + ['Cuello', 'Cabeza']:
        base[n] = esq.valor('Idle_loop', n, 'rotation', 0)
    for n in COLA:
        base[n] = esq.media('Idle_loop', n)
    alas = {a: esq.valor('Idle_loop', a, 'rotation', 0) for a in ('Ala_D', 'Ala_I', 'Abanico_D', 'Abanico_I')}
    t_tor = esq.valor('Idle_loop', 'Torax', 'translation', 0)
    Mtor0 = matriz(t_tor, esq.valor('Idle_loop', 'Torax', 'rotation', 0))
    reposo, pitch_g, patas = {}, {}, {}
    for k, cad in PATAS.items():
        p = dm.Pata(esq, cad, base)
        M = Mtor0 @ p.cadena(np.zeros(5))
        Pw = (M @ np.c_[p.P, np.ones(len(p.P))].T).T[:, :3]
        sel = Pw[:, 1] < Pw[:, 1].min() + 0.004
        cw = Pw[sel].mean(0)
        p.apoyo = (np.linalg.inv(M) @ np.r_[cw, 1])[:3]
        patas[k] = p
        reposo[k] = cw
        fz = M[:3, 2]
        pitch_g[k] = math.atan2(-fz[1], math.hypot(fz[0], fz[2]))
    n = int(round(LARGO * dm.FPS))
    tiempos = np.linspace(0, LARGO, n + 1)
    out = {}

    def pon(nodo, path, k, v):
        out.setdefault(nodo, {}).setdefault(path, [None] * (n + 1))[k] = np.array(v, float)

    pesos = np.array([0.02, 0.02, 0.06, 0.004, 0.08])
    d_prev = {k: np.zeros(5) for k in patas}
    err_max = 0.0
    golpe, barrido = None, []
    punta, giro_v = viento_punta()
    for k, t in enumerate(tiempos):
        yaw, z, dy, cab, bal = pose(t)
        q_tor = ypr(yaw, cab, bal)
        tr = t_tor + np.array([0.0, dy, z])
        pon('Torax', 'translation', k, tr)
        pon('Torax', 'rotation', k, q_tor)
        Mtor = matriz(tr, q_tor)
        # ---------------------------------------------------------------- patas
        for nom, p in patas.items():
            delantera = nom[0] == 'D'
            w = aire(t, delantera)
            suelo = reposo[nom] + np.array([0.0, 0.0, 0.0 if t < T_EMB else AVANCE])
            loc = (np.linalg.inv(Mtor0) @ np.r_[reposo[nom], 1])[:3]
            if delantera and t < T_EMB + 0.12:
                # al salir, las delanteras se estiran hacia adelante con las garras (golpean)
                g = math.sin(math.pi * _c((t - T_CARGA) / (T_EMB + 0.12 - T_CARGA)))
                loc = loc + np.array([-0.02 * np.sign(loc[0]), 0.08 + 0.06 * g, -0.03 + 0.16 * g])
            else:
                loc = loc + np.array([-0.03 * np.sign(loc[0]), 0.13, -0.05 * np.sign(loc[2])])
            pegado = (Mtor @ np.r_[loc, 1])[:3]
            obj = suelo * (1 - w) + pegado * w
            pit = pitch_g[nom] + math.radians(35.0) * w
            d, err = dm.resolver(p, Mtor, obj, pit, d_prev[nom], pesos)
            d_prev[nom] = d
            if w < 0.01:
                err_max = max(err_max, err)
            qs = [qmul(qx(d[0]), qmul(dm.qz(d[4]), p.q0[0])), qmul(qx(d[1]), p.q0[1]), qmul(qx(d[2]), p.q0[2]),
                  qmul(qx(d[3]), p.q0[3])]
            for nn, q in zip(p.n, qs):
                pon(nn, 'rotation', k, q)
        # ---------------------------------------------------------------- cuello y cabeza
        if t < T_CARGA:
            u = _ease(t / T_CARGA)
            cy, hy, cp = -0.75 * yaw, -0.25 * yaw, 6.0 * u
        elif t < T_EMB:
            u = (t - T_CARGA) / (T_EMB - T_CARGA)
            cy, hy, cp = -0.75 * yaw, -0.25 * yaw, 6.0 + 8.0 * math.sin(math.pi * u)   # muerde el aire al avanzar
        elif t < T_GIRO:
            u = (t - T_EMB) / (T_GIRO - T_EMB)
            cy = 7.5 * (1 - _ease(u / 0.3)) - 22.0 * math.sin(math.pi * u) + 6.0 * math.sin(math.pi * _c((u - 0.6) / 0.4))
            hy = 2.5 * (1 - _ease(u / 0.3)) - 9.0 * math.sin(math.pi * u)
            cp = 6.0 * (1 - u) - 6.0 * math.sin(math.pi * u)
        else:
            v = (t - T_GIRO) / (LARGO - T_GIRO)
            cy = -9.0 * math.exp(-3 * v) * math.sin(math.pi * _c(v * 1.6))
            hy = 0.5 * cy
            cp = 8.0 * math.sin(math.pi * _c(v * 1.5)) * (1 - v)
        pon('Cuello', 'rotation', k, qmul(ypr(cy, cp - 0.5 * cab, 0), base['Cuello']))
        pon('Cabeza', 'rotation', k, qmul(ypr(hy, -0.5 * cp - 0.3 * cab, -0.5 * bal), base['Cabeza']))
        # ---------------------------------------------------------------- cola: se endereza como un garrote
        s = recta(t)
        lag = retraso_cola(t)
        elev = math.radians(6.0 + 6.0 * s)
        d_tor = qmat_v(ypr(lag, 0, 0), np.array([0.0, math.sin(elev), -math.cos(elev)]))
        d_mundo = Mtor[:3, :3] @ d_tor
        M = Mtor
        for i, c in enumerate(COLA):
            if t >= T_GIRO:
                v = (t - T_GIRO) / (LARGO - T_GIRO)
                r = i / (len(COLA) - 1)
                ond = (0.3 + 0.7 * r) * 10.0 * math.exp(-3.0 * v) * math.sin(2 * math.pi * 1.3 * v - 0.5 * i) * suave(_c(v / 0.12))
                q = qmul(ypr(ond, 0, 0), base[c])
            else:
                q = base[c].copy()
            Mi = M @ matriz(esq.T[c], q)
            if i + 1 < len(COLA) and s > 0:
                sig = esq.T[COLA[i + 1]]
                act = Mi[:3, :3] @ sig
                al = _slerp_id(_alinear(act, d_mundo), s)
                Rp = M[:3, :3]
                Rl = Rp.T @ dm.qmat(al) @ Rp
                q = qmul(rot_a_q(Rl), q)
                Mi = M @ matriz(esq.T[c], q)
            if t < T_GIRO:
                # la cola no queda tiesa: una onda leve que corre hacia la punta (más en la punta que en la base)
                r = i / (len(COLA) - 1)
                vida = (0.25 + 0.75 * r) * (0.6 + 0.4 * s)
                q = qmul(ypr(4.5 * vida * math.sin(2 * math.pi * 1.6 * t - 0.7 * i),
                             3.0 * vida * math.sin(2 * math.pi * 1.1 * t - 0.6 * i + 1.0), 0), q)
            # viento: la punta se queda atrás al girar, flamea y rebota cuando el giro frena
            pp = PESO_PUNTA[i]
            if pp:
                fl = 3.5 * pp * min(1.0, giro_v(t) / 400.0) * math.sin(2 * math.pi * 7.0 * t - 0.9 * i)
                q = qmul(ypr(pp * punta(t - 0.012 * i) + fl, 0, 0), q)
            if t < T_GIRO or pp:
                Mi = M @ matriz(esq.T[c], q)
            pon(c, 'rotation', k, q)
            M = Mi
        # dónde apunta la cola (para marcar el golpe): ángulo respecto del frente del dragón al empezar
        ang = math.degrees(math.atan2(d_mundo[0], d_mundo[2]))
        if T_EMB <= t < T_GIRO:
            if abs(ang) < 60:
                barrido.append(t)
            if golpe is None and abs(ang) < 12:
                golpe = t
        # ---------------------------------------------------------------- alas
        abre = 14.0 * math.sin(math.pi * _c((t - T_CARGA) / (T_GIRO - T_CARGA))) if T_CARGA <= t < T_GIRO else 0.0
        pon('Ala_D', 'rotation', k, qmul(ypr(0, 0, -abre), alas['Ala_D']))
        pon('Ala_I', 'rotation', k, qmul(ypr(0, 0, abre), alas['Ala_I']))
        pon('Abanico_D', 'rotation', k, qmul(ypr(0, 0, -0.6 * abre), alas['Abanico_D']))
        pon('Abanico_I', 'rotation', k, qmul(ypr(0, 0, 0.6 * abre), alas['Abanico_I']))
    global GOLPE, BARRIDO
    GOLPE = round(golpe, 2) if golpe else None
    BARRIDO = (round(min(barrido), 2), round(max(barrido), 2)) if barrido else None
    # efectos: las descargas del Coletazo original, estiradas a los tiempos nuevos
    co = esq.anims['Coletazo']
    cuerpo = set(out.keys())
    marcas_n = [0.0, T_CARGA, T_GIRO, LARGO]
    marcas_v = [0.0, 0.25, 0.85, esq.largo('Coletazo')]
    for ch in co['channels']:
        nodo = j['nodes'][ch['target']['node']].get('name')
        if nodo in cuerpo:
            continue
        path = ch['target']['path']
        for k, t in enumerate(tiempos):
            tv = float(np.interp(t, marcas_n, marcas_v))
            pon(nodo, path, k, esq.valor('Coletazo', nodo, path, tv))
    return tiempos, out, err_max


def qmat_v(q, v):
    return dm.qmat(q) @ v


def rot_a_q(R):
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, 0.25 * s]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        q = [0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        q = [(R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        q = [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s, (R[1, 0] - R[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def agregar(tiempos, pistas, entrada, salida, rehacer=False):
    j, b = dm.leer(entrada)
    extras = j.setdefault('asset', {}).setdefault('extras', {})
    if any(a['name'] == NOMBRE for a in j['animations']):
        if not rehacer:
            sys.exit('%s ya tiene %s (usar --rehacer)' % (entrada, NOMBRE))
        j['animations'] = [a for a in j['animations'] if a['name'] != NOMBRE]
    j['animations'].append({'name': NOMBRE, 'channels': [], 'samplers': []})
    idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    dm.reemplazar(j, b, NOMBRE, tiempos, pistas, idx)
    if NOMBRE not in extras.setdefault('ataques_extra', []):
        extras['ataques_extra'].append(NOMBRE)
    extras['golpe_' + NOMBRE] = {'golpe': GOLPE, 'barrido_frente': list(BARRIDO) if BARRIDO else None,
                                 'avance_m': AVANCE, 'alcance': 'la cola recta barre el círculo entero'}
    nb = dm.compactar(j, b)
    dm.escribir(salida, j, nb)


if __name__ == '__main__':
    args = sys.argv[1:]
    rehacer = '--rehacer' in args
    lista = dm.DRAGONES if '--todos' in args else dm.DRAGONES[:1]
    t, pistas, err = calcular(os.path.join(RAIZ, dm.DRAGONES[0]))  # el cálculo no usa el clip nuevo, sirve igual
    print('%s: %d cuadros, error máx. de los pies en el suelo %.1f mm, golpe %s s, cola por delante %s' % (
        NOMBRE, len(t), err * 1000, GOLPE, BARRIDO))
    for d in lista:
        jj, _ = dm.leer(os.path.join(RAIZ, d))
        if any(a['name'] == NOMBRE for a in jj['animations']) and not rehacer:
            print('  ya lo tiene', d)
            continue
        agregar(t, pistas, os.path.join(RAIZ, d), os.path.join(RAIZ, d), rehacer)
        print('  agregado a', d)
