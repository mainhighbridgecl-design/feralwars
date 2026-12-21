"""Castillo real de los perros: El Trono del Alba.
Una fortaleza sobre un peñasco, con cascada, barbacana, dos lobos colosales de guardia,
un gran salón gótico con rosetón del sol, la Torre del Alba y una torre en una aguja de roca
unida por un puente. Todo con cajas, cilindros, conos, prismas y esferas: se puede armar en Godot.
La puerta mira al sur (+y)."""
import numpy as np
import estilo
from estilo import aclarar

PIE, PIE2, PIE3 = 'c2bcb0', 'a39d92', '857f76'      # piedra clara, media y oscura
TECHO, TECHO2 = '9a2f2c', '7d2422'
ORO, ORO2 = 'e3a63e', 'f5c96a'
VENT, HIERRO, ROJO = 'ffbe5c', '33363d', 'b02a28'
ROCA, ROCA2 = '8a8076', '6e655c'
AGUA, ESPUMA = '4aa3d8', 'eaf6ff'
PASTO = '6f8f4e'


# ------------------------------------------------------------------ piezas básicas
def seg(E, a, b, z0, z1, e, col, em=0.0):
    """Muro recto de a a b (x, y), grosor e."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    L = np.hypot(b[0] - a[0], b[1] - a[1])
    ang = np.arctan2(b[1] - a[1], b[0] - a[0])
    t = estilo._girar(estilo._caja(mx - L / 2, mx + L / 2, my - e / 2, my + e / 2, z0, z1), mx, my, ang)
    E._add(t, col, em)


def piramide(E, x0, x1, y0, y1, z, h, col):
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    p = [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]]
    ap = [xm, ym, z + h]
    t = [[p[i], p[(i + 1) % 4], ap] for i in range(4)]
    E._add(t, col)
    E._add([[p[0], p[1], ap]], aclarar(col, -.06))


def muro_almenado(E, puntos, z0, h, e, col, col2=PIE3, cerrado=True):
    n = len(puntos)
    rango = range(n) if cerrado else range(n - 1)
    for i in rango:
        a, b = puntos[i], puntos[(i + 1) % n]
        seg(E, a, b, z0, z0 + h, e, col)
        seg(E, a, b, z0 + h - 1.1, z0 + h - .6, e + .3, col2)
        L = np.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(L / 2.2))
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = -dy, dx
        for j in range(k):
            f = (j + .5) / k
            cx_, cy_ = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            for s in (-1, 1):
                q = (cx_ + nx * s * (e / 2 - .3), cy_ + ny * s * (e / 2 - .3))
                seg(E, (q[0] - dx * .55, q[1] - dy * .55), (q[0] + dx * .55, q[1] + dy * .55), z0 + h, z0 + h + 1.1, .55, col)


def torre(E, x, y, z0, r, h, techo=TECHO, alto_techo=None, almenas=True, banda=ORO, bandera=ROJO, ventanas=3):
    E.cilindro(x, y, r + .8, z0 - 1, z0 + 2.5, PIE3, n=24, r2=r)                   # talud
    E.cilindro(x, y, r, z0 + 2.5, z0 + h, PIE, n=24)
    for k in range(ventanas):
        zz = z0 + 4 + k * (h - 6) / max(ventanas, 1)
        for a in (np.pi / 4, 3 * np.pi / 4, 5 * np.pi / 4, 7 * np.pi / 4):
            aa = a + k * .4
            E.caja(x + r * np.cos(aa) - .35, x + r * np.cos(aa) + .35, y + r * np.sin(aa) - .35,
                   y + r * np.sin(aa) + .35, zz, zz + 1.7, VENT, em=1.3)
    # matacanes: anillo saliente con ménsulas
    E.cilindro(x, y, r + .9, z0 + h, z0 + h + 1.4, PIE2, n=24)
    for k in range(12):
        a = k * np.pi / 6
        E.caja(x + (r + .4) * np.cos(a) - .25, x + (r + .4) * np.cos(a) + .25, y + (r + .4) * np.sin(a) - .25,
               y + (r + .4) * np.sin(a) + .25, z0 + h - 1.2, z0 + h, PIE3)
    E.cilindro(x, y, r + 1.0, z0 + h + 1.1, z0 + h + 1.5, banda, n=24)
    top = z0 + h + 1.5
    if almenas:
        E.anillo(x, y, r + .3, r + 1.0, top, top + 1.0, PIE, n=24, almenas=PIE)
    if techo:
        ht = alto_techo if alto_techo else r * 2.4
        E.cono(x, y, r + .4, top, ht, techo, n=24)
        E.cilindro(x, y, .12, top + ht - .2, top + ht + 2.8, HIERRO, n=6)
        if bandera:
            E.caja(x + .1, x + .22, y - .03, y + 1.8, top + ht + 1.4, top + ht + 2.6, bandera)
        E.esfera(x, y, top + ht + 2.9, .25, col=ORO, sub=0, jit=0)
        top += ht
    E.ocupar(x - r, x + r, y - r, y + r)
    return top


def torre_cuadrada(E, x, y, z0, w, h, alto_techo, techo=TECHO):
    E.caja(x - w / 2 - .8, x + w / 2 + .8, y - w / 2 - .8, y + w / 2 + .8, z0 - 1, z0 + 3, PIE3)
    E.caja(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0 + 3, z0 + h, PIE)
    for zz in np.arange(z0 + 6, z0 + h - 4, 6):          # cornisas
        E.caja(x - w / 2 - .2, x + w / 2 + .2, y - w / 2 - .2, y + w / 2 + .2, zz, zz + .5, PIE2)
    for zz in np.arange(z0 + 7.5, z0 + h - 3, 6):         # ventanas altas en las 4 caras
        for o in (-1, 1):
            E.caja(x - .45, x + .45, y + o * w / 2 - .06, y + o * w / 2 + .06, zz, zz + 2.6, VENT, em=1.3)
            E.caja(x + o * w / 2 - .06, x + o * w / 2 + .06, y - .45, y + .45, zz, zz + 2.6, VENT, em=1.3)
    E.caja(x - w / 2 - .7, x + w / 2 + .7, y - w / 2 - .7, y + w / 2 + .7, z0 + h, z0 + h + 1.2, PIE2)
    E.caja(x - w / 2 - .75, x + w / 2 + .75, y - w / 2 - .75, y + w / 2 + .75, z0 + h + 1.2, z0 + h + 1.6, ORO)
    for o in (-1, 1):                                     # torrecillas en las esquinas
        for t in (-1, 1):
            E.cilindro(x + o * w / 2, y + t * w / 2, .9, z0 + h, z0 + h + 3, PIE, n=10)
            E.cono(x + o * w / 2, y + t * w / 2, 1.2, z0 + h + 3, 3.4, TECHO2, n=10)
    piramide(E, x - w / 2 + .3, x + w / 2 - .3, y - w / 2 + .3, y + w / 2 - .3, z0 + h + 1.6, alto_techo, techo)
    top = z0 + h + 1.6 + alto_techo
    E.cilindro(x, y, .15, top - .4, top + 3.5, HIERRO, n=6)
    E.caja(x + .12, x + .26, y - .03, y + 2.2, top + 2, top + 3.4, ROJO)
    E.esfera(x, y, top + 3.7, .3, col=ORO, sub=0, jit=0)
    E.ocupar(x - w / 2, x + w / 2, y - w / 2, y + w / 2)
    return top


def lobo_sentado(E, x, y, z, k, col='9aa0a8', ojos='ffb02a'):
    """Lobo de piedra sentado, mirando al sur (+y). k=1 mide unas 6,5 de alto."""
    osc = aclarar(col, -.15)
    E.caja(x - 1.8 * k, x + 1.8 * k, y - 2.2 * k, y + 2.0 * k, z, z + .7 * k, PIE3)       # pedestal
    E.caja(x - 1.9 * k, x + 1.9 * k, y - 2.3 * k, y + 2.1 * k, z + .7 * k, z + .9 * k, ORO)
    z += .9 * k
    E.esfera(x, y - .7 * k, z + 1.1 * k, 1.45 * k, 1.6 * k, 1.2 * k, col, sub=1, jit=0)        # ancas
    E.esfera(x, y + .15 * k, z + 2.4 * k, 1.05 * k, .95 * k, 1.75 * k, col, sub=1, jit=0)      # pecho
    E.esfera(x, y + .55 * k, z + 2.6 * k, .85 * k, .6 * k, 1.3 * k, aclarar(col, .12), sub=1, jit=0)
    for o in (-1, 1):
        E.cilindro(x + o * .5 * k, y + .75 * k, .3 * k, z, z + 2.3 * k, col, n=8)            # patas
        E.esfera(x + o * .5 * k, y + 1.05 * k, z + .2 * k, .4 * k, .55 * k, .25 * k, osc, sub=0, jit=0)
        E.esfera(x + o * 1.25 * k, y - .9 * k, z + .45 * k, .55 * k, 1.1 * k, .45 * k, osc, sub=0, jit=0)
    for i in range(6):                                                                         # cola
        f = i / 5
        E.esfera(x + 1.3 * k * f, y - 2.0 * k + .3 * k * f, z + .3 * k, (.45 - .1 * f) * k, col=col, sub=0, jit=0)
    hz = z + 4.4 * k
    E.esfera(x, y + .3 * k, hz, .85 * k, .8 * k, .8 * k, col, sub=1, jit=0)                   # cabeza
    for i in range(5):                                                                         # hocico largo
        f = i / 4
        E.esfera(x, y + (.8 + .8 * f) * k, hz - (.2 + .1 * f) * k, (.5 - .2 * f) * k, .4 * k, (.38 - .1 * f) * k,
                 col, sub=0, jit=0)
    E.esfera(x, y + 1.75 * k, hz - .25 * k, .2 * k, .15 * k, .15 * k, '1d1d22', sub=0, jit=0)
    for o in (-1, 1):
        E.cono(x + o * .45 * k, y + .1 * k, .32 * k, hz + .45 * k, 1.0 * k, col, n=6)            # orejas en punta
        E.esfera(x + o * .36 * k, y + .9 * k, hz + .2 * k, .12 * k, .08 * k, .1 * k, ojos, sub=0, em=2, jit=0)
        E.esfera(x + o * .8 * k, y + .2 * k, hz - .55 * k, .35 * k, .35 * k, .55 * k, aclarar(col, .1), sub=0, jit=0)
    E.cilindro(x, y + .1 * k, .95 * k, z + 3.15 * k, z + 3.45 * k, ROJO, n=14)                 # collar rojo
    E.esfera(x, y + 1.0 * k, z + 3.0 * k, .28 * k, .1 * k, .28 * k, ORO, sub=0, em=.8, jit=0)


def brasero(E, x, y, z, k=1.0):
    E.cilindro(x, y, .3 * k, z, z + 2 * k, HIERRO, n=8)
    E.cilindro(x, y, .9 * k, z + 2 * k, z + 2.6 * k, HIERRO, n=10, r2=1.15 * k)
    E.esfera(x, y, z + 3 * k, .8 * k, .8 * k, 1.1 * k, 'ff8a2a', sub=0, em=1.9, jit=0)
    E.esfera(x, y, z + 3.5 * k, .42 * k, .42 * k, .75 * k, 'ffd65a', sub=0, em=2.1, jit=0)


def estandarte_largo(E, x, y, z_top, largo, ancho, cara=1):
    """Estandarte rojo colgando de una fachada que mira a +y (cara=1)."""
    y0 = y + cara * .05
    E.caja(x - ancho / 2 - .2, x + ancho / 2 + .2, y0, y0 + cara * .25, z_top - .3, z_top + .1, HIERRO)
    E.caja(x - ancho / 2, x + ancho / 2, y0, y0 + cara * .15, z_top - largo, z_top - .3, ROJO)
    E.caja(x - ancho / 2, x + ancho / 2, y0, y0 + cara * .17, z_top - largo, z_top - largo + .4, ORO)
    E.esfera(x, y0 + cara * .3, z_top - largo * .38, ancho * .32, .1, ancho * .32, ORO, sub=0, em=.5, jit=0)
    for k in range(8):                                                        # rayos del sol bordado
        a = k * np.pi / 4
        E.esfera(x + ancho * .45 * np.cos(a), y0 + cara * .3, z_top - largo * .38 + ancho * .45 * np.sin(a),
                 .14, .06, .14, ORO2, sub=0, jit=0)
    for o in (-1, 1):                                                         # punta en cola de golondrina
        E.cono(x + o * ancho / 4, y0 + cara * .08, ancho / 4, z_top - largo, -1.0, ROJO, n=4)


# ------------------------------------------------------------------ terreno
def fortaleza_suelo(E, cx, cy, z0):
    X, Y = E.X, E.Y
    pcx, pcy = cx, cy - 10                   # centro de la meseta
    ang = np.arctan2(Y - pcy, X - pcx)
    ruido = 1.6 * np.sin(ang * 5 + .7) + 1.0 * np.sin(ang * 11) + .6 * np.sin(ang * 17 + 2)
    d = np.hypot((X - pcx) / 40, (Y - pcy) / 30) * 40
    falda = d < 48 + ruido
    E.suelo(falda, z0, PASTO, ROCA2, mat=2)
    hf = np.clip((48 + ruido - d) / 6, 0, 1) * 3
    E.alt[falda] = z0 + np.round(hf[falda] * 2) / 2
    roca = d < 41 + ruido
    E.suelo(roca, z0 + 3, ROCA, ROCA2, mat=0)
    hr = np.clip((41 + ruido - d) / 2.5, 0, 1) * 13 + 3
    E.alt[roca] = z0 + np.round(hr[roca] * 2) / 2
    mes = d < 38 + ruido * .4
    E.suelo(mes, z0 + 16, 'b5ab98', ROCA2, mat=3)
    E.suelo(mes & (d > 30) & (d < 36), z0 + 16, PASTO, ROCA2, mat=2)   # jardín entre muralla y patio
    # terraza alta del salón
    d2 = np.hypot((X - cx) / 22, (Y - (cy - 15)) / 17) * 22
    alta = d2 < 22
    E.suelo(alta, z0 + 22, 'c9bfae', PIE3, mat=3)
    # escalinata entre la meseta y la terraza alta
    e2 = (np.abs(X - cx) < 4) & (Y > cy + 1.5) & (Y < cy + 10)
    E.suelo(e2, z0 + 16, 'd6ccb9', PIE3, mat=3)
    E.alt[e2] = np.clip(z0 + 22 - np.floor((Y[e2] - (cy + 1.5)) / 1.1) * .8, z0 + 16, z0 + 22)
    # río que cruza la meseta por el oeste y cae en cascada
    rio = (np.abs(X - (cx - 30)) < 2.6) & (Y < cy + 9) & mes
    E.suelo(rio, z0 + 14.8, AGUA, PIE3, mat=1)
    poza = np.hypot(X - (cx - 31), Y - (cy + 19)) < 7.5
    E.suelo(poza, z0 - .8, AGUA, ROCA2, mat=1)
    arroyo = (np.abs(X - (cx - 31 + (Y - (cy + 19)) * .25)) < 2.2) & (Y > cy + 19) & (Y < cy + 75)
    E.suelo(arroyo, z0 - .8, AGUA, ROCA2, mat=1)
    # patio de la barbacana al pie del peñasco y escalinata grande
    patio = np.hypot(X - cx, (Y - (cy + 32)) * 1.2) < 15
    E.suelo(patio, z0 + .5, 'b8ad99', ROCA2, mat=3)
    esc = (np.abs(X - cx) < 5) & (Y > cy + 18) & (Y < cy + 33)
    E.suelo(esc, z0, 'd6ccb9', PIE3, mat=3)
    E.alt[esc] = np.clip(z0 + 16 - np.floor((Y[esc] - (cy + 19)) / 1.0) * 1.1, z0 + .5, z0 + 16)
    camino = (np.abs(X - cx) < 4.5) & (Y > cy + 44)
    E.suelo(camino, z0, 'cdbf9f', ROCA2, mat=3)
    # aguja de roca al este
    ag = np.hypot(X - (cx + 52), Y - (cy - 14)) < 7.5 + .8 * np.sin(np.arctan2(Y - (cy - 14), X - (cx + 52)) * 4)
    E.suelo(ag, z0 + 24, ROCA, ROCA2, mat=0)
    E.ocupar(cx - 50, cx + 62, cy - 50, cy + 60)


def _cascada(E, x, y_borde, z_arriba, z_abajo, ancho):
    rng = np.random.default_rng(8)
    for k in range(int((z_arriba - z_abajo) / .9)):
        z = z_arriba - k * .9
        f = k / max((z_arriba - z_abajo) / .9, 1)
        yy = y_borde + 1.2 + 2.2 * f ** .6
        for j in range(5):
            xx = x - ancho / 2 + (j + .5) * ancho / 5 + rng.uniform(-.2, .2)
            c = [AGUA, '7cc3ea', 'a9dcf5'][rng.integers(3)]
            E.esfera(xx, yy, z, ancho / 8, .5, .8, c, sub=0, em=.25, jit=0)
    for j in range(14):                                                       # espuma al caer
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(0, 3.6)
        E.esfera(x + r * np.cos(a), y_borde + 4.5 + r * np.sin(a) * .7, z_abajo + .3, rng.uniform(.8, 1.6),
                 col=ESPUMA, sub=0, em=.4, jit=0)


# ------------------------------------------------------------------ el castillo
def fortaleza_castillo(E, cx, cy, z0, rotulos=True):
    rng = np.random.default_rng(14)
    zm, za = z0 + 16, z0 + 22
    pcx, pcy = cx, cy - 10
    # ---------------- muralla de la meseta, siguiendo el borde del peñasco
    pts = []
    for k in range(28):
        a = k * 2 * np.pi / 28
        ru = 1.6 * np.sin(a * 5 + .7) + 1.0 * np.sin(a * 11) + .6 * np.sin(a * 17 + 2)
        r = (36.5 + ru * .4)
        pts.append((pcx + r * np.cos(a), pcy + r * np.sin(a) * 30 / 40))
    # hueco para la puerta alta (sur) y para el río (oeste)
    tramos, actual = [], []
    for k, p in enumerate(pts):
        a = k * 2 * np.pi / 28
        hueco = abs(((a - np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) < .12
        if hueco:
            if actual:
                tramos.append(actual)
            actual = []
            continue
        actual.append(p)
    if actual:
        tramos[0] = actual + tramos[0] if tramos else actual
    for t in tramos:
        muro_almenado(E, t, zm - .5, 6, 2.2, PIE, cerrado=False)
    # torres de la muralla, de alturas distintas
    for k, h in ((0, 15), (3, 11), (6, 13), (9, 10), (12, 12), (16, 14), (19, 11), (22, 18), (25, 12)):
        a = k * 2 * np.pi / 28
        x, y = pts[k]
        if abs(((a - np.pi / 2 + np.pi) % (2 * np.pi)) - np.pi) < .4:
            continue
        torre(E, x, y, zm, 3.1 + (h > 14) * .6, h, alto_techo=7 + h * .35, ventanas=2)
    # puerta alta: arco con dos torres y un balcón
    gx, gy = pts[7]
    for o in (-1, 1):
        torre(E, gx + o * 6, gy, zm, 3.2, 14, alto_techo=9, ventanas=2)
    E.caja(gx - 4, gx + 4, gy - 2, gy + 2, zm - .5, zm + 11, PIE)
    E.caja(gx - 4.3, gx + 4.3, gy - 2.3, gy + 2.3, zm + 10.4, zm + 11.2, PIE2)
    E.caja(gx - 2.4, gx + 2.4, gy + 2, gy + 2.15, zm, zm + 6, '1c1416')
    E.caja(gx - 2.8, gx + 2.8, gy + 2, gy + 2.3, zm + 6, zm + 6.6, ORO)
    for t in np.arange(-3.6, 3.4, 1.4):
        E.caja(gx + t, gx + t + .8, gy + 1.4, gy + 2.2, zm + 11.2, zm + 12.3, PIE)
    # ---------------- aguas: puente sobre el río y cascada
    E.caja(cx - 34, cx - 26, cy - 3, cy + 1, zm - .2, zm + .4, PIE2)
    for o in (-1, 1):
        E.caja(cx - 34, cx - 26, cy - 1 + o * 2, cy - 1 + o * 2 + .4 * o, zm + .4, zm + 1.4, PIE)
    _cascada(E, cx - 30, cy + 9.5, zm - .2, z0 - .5, 6.5)
    # ---------------- barbacana al pie del peñasco
    bpts = []
    for k in range(15):
        a = np.pi * (.03 + .94 * k / 14)
        bpts.append((cx + 15.5 * np.cos(a), cy + 32 + 13 * np.sin(a)))
    izq, der = bpts[:7], bpts[8:]
    muro_almenado(E, [(cx + 15.6, cy + 22)] + izq, z0, 7, 2, PIE, cerrado=False)
    muro_almenado(E, der + [(cx - 15.6, cy + 22)], z0, 7, 2, PIE, cerrado=False)
    for (x, y) in (bpts[0], bpts[14], bpts[3], bpts[11]):
        torre(E, x, y, z0, 2.6, 10, alto_techo=6, ventanas=1)
    bx, by = cx, cy + 45                       # puerta de la barbacana
    for o in (-1, 1):
        torre(E, bx + o * 5.6, by, z0, 2.8, 13, alto_techo=8, ventanas=2)
    E.caja(bx - 3.6, bx + 3.6, by - 2, by + 2, z0 - .5, z0 + 10, PIE)
    E.caja(bx - 2.2, bx + 2.2, by + 2, by + 2.15, z0, z0 + 5.6, '1c1416')
    for t in range(5):
        E.caja(bx - 2 + t * 1.0, bx - 1.8 + t * 1.0, by + 2.15, by + 2.35, z0 + .3, z0 + 5.4, HIERRO)
    E.caja(bx - 2.6, bx + 2.6, by + 2, by + 2.3, z0 + 5.6, z0 + 6.2, ORO)
    estandarte_largo(E, bx, by + 2, z0 + 9.6, 3.2, 1.6)
    for t in np.arange(-3.3, 3.1, 1.3):
        E.caja(bx + t, bx + t + .7, by + 1.3, by + 2, z0 + 10, z0 + 11, PIE)
    # lobos colosales de guardia
    for o in (-1, 1):
        lobo_sentado(E, cx + o * 13.5, cy + 52, z0, 3.0)
    # braseros a lo largo de la escalinata y del camino
    for yy in (cy + 21, cy + 25, cy + 29):
        for o in (-1, 1):
            brasero(E, cx + o * 5.8, yy, E.z(cx + o * 5.8 - .1, yy), .8)
    for yy in (cy + 56, cy + 62):
        for o in (-1, 1):
            brasero(E, cx + o * 5.5, yy, z0, 1.0)
    # ---------------- patio de la meseta: casas de la guardia, establo y jardín
    for (x0, y0, w, d) in ((cx - 26, cy - 22, 9, 7), (cx - 24, cy - 6, 7, 9), (cx + 17, cy - 4, 8, 8),
                           (cx + 22, cy - 22, 7, 9)):
        E.caja(x0, x0 + w, y0, y0 + d, zm, zm + 6, PIE2)
        E.caja(x0 - .2, x0 + w + .2, y0 - .2, y0 + d + .2, zm + 5.6, zm + 6.1, PIE3)
        for xx in np.arange(x0 + 1.5, x0 + w - 1, 2.4):
            E.caja(xx - .4, xx + .4, y0 + d, y0 + d + .1, zm + 2.2, zm + 3.8, VENT, em=1.3)
        E.tejado(x0, x0 + w, y0, y0 + d, zm + 6.1, TECHO2, PIE2, h=4)
    for k in range(16):                                                       # árboles del jardín
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(30, 34)
        x, y = pcx + r * np.cos(a), pcy + r * np.sin(a) * .75
        if abs(x - cx) < 9 and y > pcy:
            continue
        if abs(x - (cx - 30)) < 4:
            continue
        E.arbol(x, y, rng.uniform(.45, .7), hoja=['3f7f3e', '4a8a40', '356f38'][rng.integers(3)], z0=zm)
    # ---------------- terraza alta: el Gran Salón del Alfa
    sx0, sx1, sy0, sy1 = cx - 9.5, cx + 9.5, cy - 30, cy + 1
    H = 21
    E.caja(sx0 - .6, sx1 + .6, sy0 - .6, sy1 + .6, za - .5, za + 2, PIE3)
    E.caja(sx0, sx1, sy0, sy1, za, za + H, PIE, ocupa=True)
    for zz in (za + 8, za + 15):
        E.caja(sx0 - .2, sx1 + .2, sy0 - .2, sy1 + .2, zz, zz + .5, PIE2)
    # contrafuertes y ventanas góticas en los costados
    for yy in np.arange(sy0 + 3, sy1 - 1, 4.2):
        for o in (-1, 1):
            xw = sx1 if o > 0 else sx0
            E.caja(xw - (o < 0) * 1.6, xw + (o > 0) * 1.6, yy - .7, yy + .7, za, za + H - 2, PIE2)
            E.caja(xw - (o < 0) * 2.6, xw + (o > 0) * 2.6, yy - .8, yy + .8, za, za + 6, PIE3)
            E.cono(xw + o * .8, yy, .7, za + H - 2, 2.4, PIE2, n=6)
            yw = yy + 2.1
            if yw < sy1 - 1:
                E.caja(xw - .06, xw + .06, yw - .55, yw + .55, za + 4, za + 13, VENT, em=1.3)
                E.cono(xw, yw, .55, za + 13, 1.2, VENT, n=4, em=1.3)
    E.tejado(sx0 - .4, sx1 + .4, sy0, sy1, za + H, TECHO, PIE, h=14, vuelo=.9)
    for yy in np.arange(sy0 + 2, sy1 - 1, 3.5):                              # buhardillas
        for o in (-1, 1):
            E.caja(cx + o * 6.2 - .9, cx + o * 6.2 + .9, yy - .9, yy + .9, za + H + 1, za + H + 4.5, PIE)
            E.caja(cx + o * (6.2 + .9) - .05 * o, cx + o * (6.2 + .95), yy - .4, yy + .4, za + H + 2, za + H + 3.6,
                   VENT, em=1.3)
            E.cono(cx + o * 6.2, yy, 1.3, za + H + 4.5, 2.4, TECHO2, n=4)
    for yy in (sy0 + 6, sy0 + 16):                                            # agujas de la cumbrera
        E.cono(cx, yy, .8, za + H + 13.5, 6, ORO, n=8)
    # fachada sur: portada, rosetón del sol y estandartes
    fy = sy1
    E.caja(sx0 - 1, sx1 + 1, fy - .2, fy + 1.2, za, za + H + 1, PIE)
    E.caja(sx0 - 1.2, sx1 + 1.2, fy, fy + 1.4, za + H + 1, za + H + 1.6, ORO)
    # piñón escalonado
    for i, w in enumerate((9.5, 7.6, 5.6, 3.6, 1.8)):
        E.caja(cx - w, cx + w, fy, fy + 1.2, za + H + 1.6 + i * 2.6, za + H + 1.6 + (i + 1) * 2.6, PIE)
    E.caja(cx - 3, cx + 3, fy + 1.2, fy + 1.35, za, za + 8.5, '1c1416')
    for o in (-1, 1):
        E.cilindro(cx + o * 3.6, fy + 1.6, .55, za, za + 9, PIE2, n=10)
    E.cono(cx, fy + 1.6, 4.4, za + 9, 3.4, PIE2, n=4)
    rz = za + 15.5
    E.esfera(cx, fy + 1.3, rz, 5.4, .5, 5.4, PIE2, sub=1, jit=0)
    E.esfera(cx, fy + 1.55, rz, 4.6, .4, 4.6, ORO, sub=1, em=1.4, jit=0)
    E.esfera(cx, fy + 1.9, rz, 1.5, .4, 1.5, 'fff0b0', sub=1, em=2.0, jit=0)
    for k in range(12):
        a = k * np.pi / 6
        for rr in (2.2, 3.0, 3.8):
            E.esfera(cx + rr * np.cos(a), fy + 1.85, rz + rr * np.sin(a), .22, .2, .22, '5a2a1c', sub=0, jit=0)
        E.esfera(cx + 4.9 * np.cos(a + np.pi / 12), fy + 1.7, rz + 4.9 * np.sin(a + np.pi / 12), .55, .3, .55,
                 ORO2, sub=0, em=1.0, jit=0)
    for o in (-1, 1):
        estandarte_largo(E, cx + o * 7.6, fy + 1.2, za + H - .5, 13, 2.4)
    # torres de la fachada con agujas
    for o in (-1, 1):
        torre_cuadrada(E, cx + o * 13.2, fy - 1.5, za, 7.4, 34, 15)
    # ---------------- la Torre del Alba, detrás del salón
    ax, ay = cx, cy - 36
    E.cilindro(ax, ay, 8.6, za - 1, za + 4, PIE3, n=32, r2=7.4)
    zz = za + 4
    for i, (r, h) in enumerate(((7.4, 14), (6.6, 13), (5.8, 12), (5.0, 10))):
        E.cilindro(ax, ay, r, zz, zz + h, PIE if i % 2 == 0 else PIE2, n=32)
        E.cilindro(ax, ay, r + .6, zz + h - .2, zz + h + .8, PIE2, n=32)
        E.cilindro(ax, ay, r + .65, zz + h + .8, zz + h + 1.2, ORO, n=32)
        E.anillo(ax, ay, r - .2, r + .5, zz + h + 1.2, zz + h + 2, PIE, n=32, almenas=PIE)
        for k in range(8):
            a = k * np.pi / 4 + i * .2
            E.caja(ax + r * np.cos(a) - .4, ax + r * np.cos(a) + .4, ay + r * np.sin(a) - .4, ay + r * np.sin(a) + .4,
                   zz + h * .35, zz + h * .35 + 2.6, VENT, em=1.3)
        zz += h + 1.2
    E.cono(ax, ay, 5.2, zz, 17, TECHO, n=32)
    top = zz + 17
    # corona de rayos del sol del Alba
    E.cilindro(ax, ay, .3, top - 1, top + 3.5, ORO, n=8)
    sz = top + 5.2
    E.esfera(ax, ay, sz, 2.3, col='ffd65a', sub=1, em=1.8, jit=0)
    for k in range(16):
        a = k * np.pi / 8
        q = (4.2 if k % 2 == 0 else 3.3) * np.cos(a) / 2 ** .5
        E.esfera(ax + q, ay - q, sz + (4.2 if k % 2 == 0 else 3.3) * np.sin(a), .6, col=ORO2, sub=0, em=1.6, jit=0)
    # ---------------- aguja de roca con su torre y el puente de arcos
    gx2, gy2 = cx + 52, cy - 14
    torre(E, gx2, gy2, z0 + 24, 4.4, 22, alto_techo=13, ventanas=3)
    px0, px1, pz = cx + 37, gx2 - 4.4, zm + 9
    E.caja(px0, px1, gy2 - 1.8, gy2 + 1.8, pz - .8, pz, PIE2)
    for o in (-1, 1):
        E.caja(px0, px1, gy2 + o * 1.8 - .25, gy2 + o * 1.8 + .25, pz, pz + 1.1, PIE)
    for k in range(9):                                                        # arco bajo el puente
        f = k / 8
        x = px0 + (px1 - px0) * f
        hh = 3.5 * np.sin(np.pi * f)
        E.caja(x - .7, x + .7, gy2 - 1.6, gy2 + 1.6, pz - .8 - (4.2 - hh), pz - .8, PIE2)
    E.caja(px0 - 3, px0 + 1, gy2 - 3, gy2 + 3, zm - .5, pz + 2, PIE)          # cabeza de puente
    E.cono(px0 - 1, gy2, 3.4, pz + 2, 5, TECHO2, n=4)
    if rotulos:
        E.rotulo(ax, ay, sz + 4, 'Torre del Alba', dx=-190, dy=-10)
        E.rotulo(cx, fy + 1.5, rz, 'Rosetón del Sol', dx=-250, dy=40)
        E.rotulo(cx, cy - 14, za + H + 8, 'Gran Salón del Alfa Brann', dx=290, dy=-80)
        E.rotulo(gx2, gy2, z0 + 50, 'Torre de la Aguja', dx=160, dy=-60)
        E.rotulo(cx - 30, cy + 12, z0 + 8, 'Cascada', dx=-160, dy=20)
        E.rotulo(cx + 13.5, cy + 52, z0 + 22, 'Lobos de guardia', dx=230, dy=60)
        E.rotulo(bx, by + 2, z0 + 6, 'Barbacana', dx=-230, dy=140)
    return sz + 6
