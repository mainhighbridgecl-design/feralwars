"""Ataques extra para los dragones hechos desde el Dragón del Trueno (se prueban primero en el Trueno y después se pasan
a los 6, que comparten cuerpo).

Coletazo_giratorio (1,4 s): el dragón se agacha y se tuerce hacia atrás cargando las descargas, salta y da una vuelta
entera en el aire con la cola estirada como un látigo (la cola se queda atrás al empezar el giro y después se adelanta
de golpe), y cae con las patas abiertas, con un rebote y la cola que sigue el impulso. Golpea alrededor: la cola pasa
por delante a los 0,68 s (GOLPE) y barre todo el círculo entre 0,50 s y 0,92 s (BARRIDO).

  0,00-0,38  carga: se agacha, tuerce el cuerpo 30° al revés, la cabeza sigue mirando al frente, la cola se recoge
  0,38-0,95  salto y giro de 390°: el cuerpo sube 15 cm y se inclina hacia la vuelta, patas recogidas, alas un poco
             abiertas para equilibrar, el cuello se queda atrás y la cabeza busca al objetivo
  0,95-1,40  caída: las patas pisan donde estaban, el cuerpo se hunde, se pasa unos grados y vuelve; la cola sigue
             ondeando y se calma
Las descargas del cuerpo (las del Coletazo original) se encienden en la carga y se apagan al caer.

Uso: python3 herramientas/dragon_ataques.py              (solo el Dragón del Trueno)
     python3 herramientas/dragon_ataques.py --todos      (los 6 dragones)
"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_movimiento as dm
from dragon_movimiento import qmul, qx, ypr, matriz, suave, PATAS, COLA

RAIZ = dm.RAIZ
NOMBRE = 'Coletazo_giratorio'
LARGO = 1.40
T_CARGA, T_SALTO, T_CAIDA = 0.38, 0.95, 1.40
GOLPE = 0.68
BARRIDO = (0.50, 0.92)


def _c(u):
    return min(1.0, max(0.0, u))


def _ease(u):
    u = _c(u)
    return 0.5 - 0.5 * math.cos(math.pi * u)


def pose(t):
    """Cuerpo en el tiempo t: yaw, alto extra, cabeceo, alabeo (grados y metros) y el peso del aire (0 suelo, 1 aire)."""
    if t < T_CARGA:
        u = t / T_CARGA
        yaw = -30.0 * _ease(u)
        dy = -0.04 * _ease(u)
        cab = 6.0 * _ease(u)
        bal = 0.0
        u_giro = 0.0
    elif t < T_SALTO:
        u = (t - T_CARGA) / (T_SALTO - T_CARGA)
        yaw = -30.0 + 390.0 * _ease(u)
        dy = -0.04 * (1 - u) - 0.03 * u + 0.19 * math.sin(math.pi * u)
        cab = 6.0 * (1 - u) + 3.0 * math.sin(math.pi * u)
        bal = -11.0 * math.sin(math.pi * u)
        u_giro = u
    else:
        v = (t - T_SALTO) / (T_CAIDA - T_SALTO)
        yaw = 360.0 + 9.0 * math.sin(math.pi * _c(v * 1.4)) * (1 - v)
        dy = -0.03 * (1 - suave(v)) - 0.015 * math.sin(math.pi * _c(v * 2)) * (1 - v)
        cab = 7.0 * math.sin(math.pi * _c(v * 1.8)) * (1 - v)
        bal = 0.0
        u_giro = 1.0
    if t < T_CARGA + 0.06:
        aire = 0.0
    elif t < T_CARGA + 0.14:
        aire = suave((t - T_CARGA - 0.06) / 0.08)
    elif t < T_SALTO - 0.08:
        aire = 1.0
    elif t < T_SALTO + 0.02:
        aire = 1 - suave((t - (T_SALTO - 0.08)) / 0.10)
    else:
        aire = 0.0
    return yaw, dy, cab, bal, aire, u_giro


def cola(t, i):
    r = i / (len(COLA) - 1)
    amp = 0.3 + 0.7 * r
    retraso = 0.05 * i
    if t < T_CARGA:
        u = _ease(t / T_CARGA)
        return 16.0 * amp * u, -2.0 * amp * u
    if t < T_SALTO:
        u = _c((t - T_CARGA) / (T_SALTO - T_CARGA) - retraso * 0.5)
        yaw = 16.0 * amp * (1 - _ease(u / 0.25)) if u < 0.25 else 0.0
        yaw += amp * (-30.0 * math.sin(math.pi * _c(u / 0.6)) + 34.0 * math.sin(math.pi * _c((u - 0.45) / 0.55)))
        pit = 7.0 * amp * math.sin(math.pi * u)
        return yaw, pit
    v = (t - T_SALTO) / (T_CAIDA - T_SALTO)
    ent = suave(_c(v / 0.15))
    yaw = amp * 14.0 * math.exp(-3.2 * v) * math.sin(2 * math.pi * 1.4 * v - 0.5 * i) * ent
    pit = -3.0 * amp * math.sin(math.pi * v) * (1 - v)
    return yaw, pit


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
    reposo, pitch_g = {}, {}
    patas = {}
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
    for k, t in enumerate(tiempos):
        yaw, dy, cab, bal, aire, u = pose(t)
        q_tor = ypr(yaw, cab, bal)
        tr = t_tor + np.array([0.0, dy, 0.0])
        pon('Torax', 'translation', k, tr)
        pon('Torax', 'rotation', k, q_tor)
        Mtor = matriz(tr, q_tor)
        for nom, p in patas.items():
            suelo = reposo[nom].copy()
            # en el aire el pie va pegado al cuerpo: recogido 14 cm hacia arriba y 5 cm hacia el centro
            loc = (np.linalg.inv(Mtor0) @ np.r_[reposo[nom], 1])[:3]
            loc = loc + np.array([-0.03 * np.sign(loc[0]), 0.14, -0.05 * np.sign(loc[2])])
            pegado = (Mtor @ np.r_[loc, 1])[:3]
            obj = suelo * (1 - aire) + pegado * aire
            pit = pitch_g[nom] + math.radians(35.0) * aire
            d, err = dm.resolver(p, Mtor, obj, pit, d_prev[nom], pesos)
            d_prev[nom] = d
            err_max = max(err_max, err if aire < 0.01 else 0.0)
            qs = [qmul(qx(d[0]), qmul(dm.qz(d[4]), p.q0[0])), qmul(qx(d[1]), p.q0[1]), qmul(qx(d[2]), p.q0[2]),
                  qmul(qx(d[3]), p.q0[3])]
            for nn, q in zip(p.n, qs):
                pon(nn, 'rotation', k, q)
        # cuello y cabeza: en la carga miran al frente; en el giro el cuello se queda atrás y la cabeza busca
        if t < T_CARGA:
            cy = -0.75 * yaw
            hy = -0.25 * yaw
            cp = 4.0 * _ease(t / T_CARGA)
        elif t < T_SALTO:
            cy = 22.0 * (1 - _ease(u / 0.3)) - 24.0 * math.sin(math.pi * u) + 6.0 * math.sin(math.pi * _c((u - 0.6) / 0.4))
            hy = 7.5 * (1 - _ease(u / 0.3)) - 10.0 * math.sin(math.pi * u)
            cp = 4.0 * (1 - u) - 6.0 * math.sin(math.pi * u)
        else:
            v = (t - T_SALTO) / (T_CAIDA - T_SALTO)
            cy = -10.0 * math.exp(-3 * v) * math.sin(math.pi * _c(v * 1.6))
            hy = 0.5 * cy
            cp = 8.0 * math.sin(math.pi * _c(v * 1.5)) * (1 - v)
        pon('Cuello', 'rotation', k, qmul(ypr(cy, cp - 0.5 * cab, 0), base['Cuello']))
        pon('Cabeza', 'rotation', k, qmul(ypr(hy, -0.5 * cp - 0.3 * cab, -0.5 * bal), base['Cabeza']))
        for i, c in enumerate(COLA):
            cy2, cp2 = cola(t, i)
            pon(c, 'rotation', k, qmul(ypr(cy2, cp2, 0), base[c]))
        abre = 14.0 * math.sin(math.pi * u) if T_CARGA <= t < T_SALTO else 0.0
        pon('Ala_D', 'rotation', k, qmul(ypr(0, 0, -abre), alas['Ala_D']))
        pon('Ala_I', 'rotation', k, qmul(ypr(0, 0, abre), alas['Ala_I']))
        pon('Abanico_D', 'rotation', k, qmul(ypr(0, 0, -0.6 * abre), alas['Abanico_D']))
        pon('Abanico_I', 'rotation', k, qmul(ypr(0, 0, 0.6 * abre), alas['Abanico_I']))
    # efectos: las descargas del Coletazo original, estiradas a los tiempos nuevos
    co = esq.anims['Coletazo']
    cuerpo = set(out.keys())
    marcas_n = [0.0, T_CARGA, T_CAIDA - 0.40, LARGO]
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


def agregar(tiempos, pistas, entrada, salida):
    j, b = dm.leer(entrada)
    extras = j.setdefault('asset', {}).setdefault('extras', {})
    if NOMBRE in extras.get('ataques_extra', []) or any(a['name'] == NOMBRE for a in j['animations']):
        sys.exit('%s ya tiene %s' % (entrada, NOMBRE))
    j['animations'].append({'name': NOMBRE, 'channels': [], 'samplers': []})
    idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    dm.reemplazar(j, b, NOMBRE, tiempos, pistas, idx)
    extras.setdefault('ataques_extra', []).append(NOMBRE)
    extras['golpe_' + NOMBRE] = {'golpe': GOLPE, 'barrido': list(BARRIDO), 'alcance': 'círculo completo con la cola'}
    nb = dm.compactar(j, b)
    dm.escribir(salida, j, nb)


if __name__ == '__main__':
    lista = dm.DRAGONES if sys.argv[1:] == ['--todos'] else dm.DRAGONES[:1]
    t, pistas, err = calcular(os.path.join(RAIZ, dm.DRAGONES[0]))  # el cálculo no usa el clip nuevo, sirve igual
    print('%s: %d cuadros, error máx. de los pies en el suelo %.1f mm' % (NOMBRE, len(t), err * 1000))
    for d in lista:
        jj, _ = dm.leer(os.path.join(RAIZ, d))
        if any(a['name'] == NOMBRE for a in jj['animations']):
            print('  ya lo tiene', d)
            continue
        agregar(t, pistas, os.path.join(RAIZ, d), os.path.join(RAIZ, d))
        print('  agregado a', d)
