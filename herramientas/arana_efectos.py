"""Efectos propios de cada araña de elemento (los usa arana_elementos.py). Nada de electricidad:

La Voltiaraña lleva rayos en cuatro lugares: líneas en zigzag en las patas (Ion), descargas del lomo (Corona00-08, que
parpadean con pistas STEP), rayos de 12 cm (Arco0-13, que giran como locos) y chispas. Recolorearlos o suavizarlos NO
alcanza: por la forma y por el parpadeo se siguen leyendo como rayos. Acá se borra toda esa geometría y se rehace:

  fuego      el lomo arde, fogatas en las rodillas y bajo las patas, lenguas de fuego en las patas, brasas que suben
  oscuridad  lomo y rodillas de llama morada, ojos rojos en las patas, brasas moradas y rojas
  luz        corona de rayos rectos, halo de oro que gira sobre el lomo, estrellas que titilan
  hielo      cristales de hielo en el lomo y las patas, copos que caen alrededor
  tierra     rocas, cristales verdes y hojas en el lomo, enredaderas en las patas, hojas y piedras que orbitan

y en las mordidas y el salto, un estallido y un soplo del elemento; en el zarpazo, una estela detrás de la garra.
Las PISTAS de los efectos se calculan desde el movimiento (arana_movimiento.py): lo de los pies va pegado a la punta de cada
pata y se aviva al pisar, lo de la boca sigue a los colmillos, los estallidos salen donde y cuando pega, y el fuego queda
derecho y se inclina con la velocidad. Todo suave, sin parpadeo.
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import grifo_efectos as gf
from bloques_3d import Modelo, _lin
from alientos import _u, _perp
from arana_esqueleto import cuaternio, matriz, paso_suave

LLAMA = ("fuego", "oscuridad")
# seis caras de cada cristal en tonos bien distintos (con un solo color o con brillo se ven planos, como hojas)
CRISTAL = {"hielo": ((236, 250, 255), (120, 196, 246), (52, 128, 214), (190, 232, 255), (84, 164, 234), (30, 92, 178)),
           "tierra": ((170, 255, 150), (64, 206, 80), (22, 124, 46), (110, 240, 110), (40, 164, 62), (14, 92, 36))}
# puntas de llama más oscuras que las del grifo: a este tamaño el degradé es lo que la hace leerse como fuego
PUNTA = {"fuego": ((235, 26, 4), 1.5), "oscuridad": ((96, 6, 176), 1.2)}
PIEDRA = ((142, 116, 82), (170, 146, 108), (112, 92, 66))
HOJA = ((74, 150, 44), (112, 186, 58), (50, 112, 36))
N_AURA = 16
HALO = (0.0, 0.43, 0.02)
FPS = 30


def _modelo():
    mo = Modelo("tmp")
    mo.bisel = 0.0
    mo.pieza("x", (0, 0, 0))
    return mo


def _escalar(mo, s, mueve=(0, 0, 0)):
    mo.piezas[mo.actual]["mats"].pop("Fx_bruma", None)         # velos transparentes: a este tamaño no suman y pesan
    for v in mo.piezas[mo.actual]["mats"].values():
        v[0] = [np.asarray(p, float) * s + np.asarray(mueve, float) for p in v[0]]


# ---------------------------------------------------------------------------- piezas
def _llama(mo, rnd, el, p, r, H, n=12, arriba=(0, 1, 0)):
    """Fogata: lenguas angostas y onduladas que nacen juntas. Cada una cambia de color al subir (clara abajo, viva al
    medio, oscura en la punta); las de afuera son bajas y se abren, las del medio son altas."""
    p, up = np.asarray(p, float), _u(np.asarray(arriba, float))
    u = _perp(up, rnd)
    v = np.cross(up, u)
    n = int(n * 1.5)
    for i in range(n):
        f = i / n                                              # 0 = afuera, 1 = al medio
        a = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        lado = u * math.cos(a) + v * math.sin(a)
        L = H * (0.42 + 0.58 * f ** 1.3) * rnd.uniform(0.82, 1.08)
        b = p + lado * r * (1 - f) ** 0.6
        curva = _perp(up, rnd) * L * 0.12
        abre = 0.32 * (1 - f)
        pts = [b, b + up * L * 0.28 + lado * L * abre * 0.6 + curva, b + up * L * 0.62 + lado * L * abre * 0.75 - curva,
               b + up * L + lado * L * abre * 0.45 + curva]
        w = min(H * 0.155, L * 0.24) * rnd.uniform(0.85, 1.15)
        anchos = [w * 0.75, w, w * 0.55, 0.0]
        capas = ("Fx_centro", "Fx_media", "Fx_borde") if i % 3 else ("Fx_media", "Fx_media", "Fx_borde")
        for k in range(3):
            w0 = anchos[k]
            mo.viga(pts[k], pts[k + 1], w0, w0 * 0.75, gf._c(el, capas[k]), punta=anchos[k + 1] / w0, arriba=lado,
                    mat=capas[k])


def _lengua3(mo, rnd, el, b, d, L, w, capas=("Fx_centro", "Fx_media", "Fx_borde"), curva=0.10):
    """Una lengua de fuego suelta con degradé: clara al nacer, viva al medio y oscura en la punta."""
    b, d = np.asarray(b, float), _u(np.asarray(d, float))
    c = _perp(d, rnd)
    k = c * L * curva
    pts = [b, b + d * L * .26 + k, b + d * L * .60 - k * .8, b + d * L + k * .9]
    anchos = [w * .7, w, w * .55, 0.0]
    for i in range(3):
        mo.viga(pts[i], pts[i + 1], anchos[i], anchos[i] * .75, gf._c(el, capas[i]), punta=anchos[i + 1] / anchos[i], arriba=c, mat=capas[i])


def _cristal(mo, el, p, d, L, w, mat="Cristal"):
    """Prisma de seis caras con punta: cada cara con su normal, así la luz lo talla (con brillo fuerte sale plano)."""
    p, d = np.asarray(p, float), _u(np.asarray(d, float))
    u = _u(np.cross(d, [0.3, 0.2, 0.9]))
    v = np.cross(d, u)
    dest = mo.piezas[mo.actual]["mats"].setdefault(mat, [[], [], []])
    aro = lambda y, r: [p + d * y + (u * math.cos(math.tau * k / 6) + v * math.sin(math.tau * k / 6)) * r for k in range(6)]
    A, B = aro(0, w * 0.42), aro(L * 0.7, w * 0.5)
    punta = p + d * L + u * w * 0.12
    for k in range(6):
        a, b, c, e = A[k], A[(k + 1) % 6], B[(k + 1) % 6], B[k]
        for tri_i, tri in enumerate(((a, b, c), (a, c, e), (e, c, punta))):
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            n = n / (np.linalg.norm(n) or 1)
            if np.dot(n, sum(tri) / 3 - (p + d * np.dot(sum(tri) / 3 - p, d))) < 0:
                n, tri = -n, (tri[0], tri[2], tri[1])
            for q in tri:
                dest[0].append(q); dest[1].append(n); dest[2].append(CRISTAL[el][(k + (3 if tri_i == 2 else 0)) % 6])


def _hoja(mo, rnd, p, d, L, normal=None):
    p, d = np.asarray(p, float), _u(np.asarray(d, float))
    n = _perp(d, rnd) if normal is None else normal
    m = p + d * L * 0.45
    q = p + d * L - n * L * 0.18
    c = HOJA[rnd.randrange(3)]
    mo.viga(m, p, L * 0.5, L * 0.07, c, punta=0.12, arriba=n, mat="Fx_roca")
    mo.viga(m, q, L * 0.5, L * 0.07, c, punta=0.0, arriba=n, mat="Fx_roca")
    mo.viga(p - d * L * 0.15, p + d * L * 0.8, L * 0.06, L * 0.12, (196, 222, 120), punta=0.4, arriba=n, mat="Fx_roca")


def _piedra(mo, rnd, p, s):
    d = gf._dir(rnd)
    p = np.asarray(p, float)
    c = PIEDRA[rnd.randrange(3)]
    mo.viga(p, p + d * s, s * 1.5, s * 1.3, c, punta=0.6, arriba=_perp(d, rnd), mat="Fx_roca")
    mo.viga(p, p - d * s, s * 1.5, s * 1.3, c, punta=0.55, arriba=_perp(d, rnd), mat="Fx_roca")


def _ojo(mo, p, n, eje, r):
    """Ojo rojo con pupila vertical, pegado a la pata."""
    p, n, eje = np.asarray(p, float), _u(np.asarray(n, float)), _u(np.asarray(eje, float))
    for s in (1, -1):
        mo.viga(p, p + eje * r * s, r * 0.95, r * 0.45, (255, 40, 40), punta=0.0, punta_g=0.3, arriba=n, mat="Relampago")
    lado = np.cross(eje, n)
    q = p + n * r * 0.24
    mo.viga(q - lado * r * 0.4, q + lado * r * 0.4, r * 0.2, r * 0.12, (8, 2, 6), arriba=n, mat="Amatista")


# ---------------------------------------------------------------------------- lomo
def lomo(mo, rnd, el, i, T):
    afuera = np.array([T[0], 0.0, T[2] - 0.03])
    centro = max(0.0, 1 - np.linalg.norm(afuera) / 0.13)       # al medio más alto
    d = _u(np.array([0, 1.0, 0]) + afuera * 4)
    if el in LLAMA:
        _llama(mo, rnd, el, (0, -0.045, 0), 0.05, 0.17 + 0.09 * centro, 15, _u(np.array([0, 1.0, -0.12]) + afuera * 1.2))
    elif el == "luz":
        for k in range(3):
            e = _u(d + gf._dir(rnd) * 0.22)
            L = (0.15 + 0.08 * centro) * (1.0 if k == 0 else rnd.uniform(0.5, 0.75))
            capa = "Fx_media" if k else "Fx_centro"
            mo.viga(np.array([0, -0.04, 0]), e * L, 0.014 if k else 0.012, 0.006, gf._c(el, capa), punta=0.0,
                    arriba=_perp(e, rnd), mat=capa)
        gf._destello(mo, rnd, d * (0.17 + 0.09 * centro), 0.022, gf._c(el, "Fx_centro"), "Fx_centro")
    elif el == "hielo":
        for k in range(3):
            e = _u(d + gf._dir(rnd) * (0.08 if k == 0 else 0.6))
            L = (0.17 + 0.07 * centro) * (1.0 if k == 0 else rnd.uniform(0.4, 0.65))
            _cristal(mo, el, (0, -0.045, 0), e, L, 0.06 if k == 0 else 0.038)
        gf._copo_fx(mo, rnd, d * 0.13 + afuera * 0.5, 0.022, gf._c(el, "Fx_centro"), "Fx_centro")
    else:
        for k in range(3):
            e = _u(d + gf._dir(rnd) * (0.15 if k == 0 else 0.6))
            L = (0.14 + 0.07 * centro) * (1.0 if k == 0 else rnd.uniform(0.45, 0.7))
            if (i + k) % 2 == 0:
                _cristal(mo, el, (0, -0.045, 0), e, L, 0.06 if k == 0 else 0.038)
            else:
                c = PIEDRA[(i + k) % 3]
                m = e * L * 0.35
                mo.viga((0, -0.06, 0), m, 0.085, 0.07, c, punta=0.72, arriba=_perp(e, rnd), mat="Fx_roca")
                mo.viga(m - e * 0.004, m + e * L * 0.42 + gf._dir(rnd) * 0.012, 0.055, 0.046, c, punta=0.12,
                        arriba=_perp(e, rnd), mat="Fx_roca")
        for k in range(4):
            a = rnd.uniform(0, math.tau)
            _hoja(mo, rnd, (math.cos(a) * 0.02, -0.02, math.sin(a) * 0.02),
                  (math.cos(a), rnd.uniform(0.5, 1.1), math.sin(a)), rnd.uniform(0.05, 0.075))


# ---------------------------------------------------------------------------- patas
def pata(mo, rnd, el, C, tramo):
    """C = centros de las cajitas del zigzag: dan los lados y el radio donde va el dibujo nuevo."""
    ang = np.arctan2(C[:, 2], C[:, 0])
    rad = np.hypot(C[:, 0], C[:, 2])
    y0, y1 = C[:, 1].min(), C[:, 1].max()
    recta = np.polyfit(C[:, 1], rad, 1)
    R = lambda y: float(np.polyval(recta, y))
    lados = []
    for a in ang:                                              # los lados que tenían líneas
        if all(abs(math.remainder(a - b, math.tau)) > 0.9 for b in lados):
            lados.append(float(a))
    def en(a, y, sube=0.0):
        r = R(y) + sube
        return np.array([math.cos(a) * r, y, math.sin(a) * r])
    for j, a in enumerate(lados):
        n = np.array([math.cos(a), 0, math.sin(a)])
        t = np.array([-math.sin(a), 0, math.cos(a)])
        if el in LLAMA:
            for s, L, w, capa in ((0, 1.0, 0.017, "Fx_media"), (1, 0.55, 0.011, "Fx_borde"), (-1, 0.6, 0.011, "Fx_borde")):
                H = (y1 - y0) * L
                pts = [en(a, y0) + t * s * 0.007, en(a, y0 + H * 0.4, 0.002) + t * (s * 0.013 + 0.003),
                       en(a, y0 + H, 0.004) + t * s * 0.009]
                mo.viga(pts[0], pts[1], w, 0.006, gf._c(el, capa), punta=0.9, arriba=n, mat=capa)
                mo.viga(pts[1], pts[2], w * 0.9, 0.006, gf._c(el, capa), punta=0.0, arriba=n, mat=capa)
        elif el == "luz":
            mo.viga(en(a, y0), en(a, y1), 0.0055, 0.005, gf._c(el, "Fx_media"), arriba=n, mat="Fx_media")
            m = en(a, (y0 + y1) / 2, 0.002)
            for q, l in ((np.array([0, 1.0, 0]), 0.022), (t, 0.013)):
                for s in (1, -1):
                    mo.viga(m, m + q * l * s, 0.012, 0.006, gf._c(el, "Fx_centro"), punta=0.0, arriba=n, mat="Fx_centro")
        elif el == "hielo":
            for k in range(1):
                y = y0 + (y1 - y0) * (0.1 + 0.55 * (j % 2))
                _cristal(mo, el, en(a, y, -0.008), n + np.array([0, 0.9, 0]) + t * rnd.uniform(-0.3, 0.3),
                         rnd.uniform(0.06, 0.085), 0.026)
    if el == "tierra":                                         # enredadera que da la vuelta, con hojas
        pts = [en(math.tau * 1.25 * f + tramo, y0 - 0.01 + (y1 - y0 + 0.02) * f, 0.003) for f in np.linspace(0, 1, 13)]
        for p, q in zip(pts, pts[1:]):
            mo.viga(p, q + (q - p) * 0.15, 0.009, 0.008, (58, 104, 34), arriba=_u(p * [1, 0, 1]), mat="Fx_roca")
        for k in (2, 5, 8, 11):
            n = _u(pts[k] * [1, 0, 1])
            _hoja(mo, rnd, pts[k], n + np.array([0, 0.7, 0]), rnd.uniform(0.034, 0.046))
    if el == "oscuridad" and tramo == 1:
        for a in lados[:4]:
            n = np.array([math.cos(a), 0, math.sin(a)])
            _ojo(mo, en(a, (y0 + y1) / 2 + 0.01, 0.006), n, (0, 1, 0), 0.021)


def rodilla(mo, rnd, el):
    if el in LLAMA:
        _llama(mo, rnd, el, (0, 0.012, 0), 0.026, 0.11, 10)
    elif el == "luz":
        gf._destello(mo, rnd, (0, 0.075, 0), 0.03, gf._c(el, "Fx_centro"), "Fx_centro")
    elif el == "hielo":
        for k in range(3):
            _cristal(mo, el, (0, 0.01, 0), gf._dir(rnd, (0, 2.6, 0)), (0.095, 0.065, 0.055)[k], (0.036, 0.026, 0.024)[k])
    else:
        _cristal(mo, el, (0, 0.01, 0), gf._dir(rnd, (0, 4, 0)), 0.075, 0.022)
        for k in range(4):
            a = math.tau * k / 4 + rnd.uniform(-0.4, 0.4)
            _hoja(mo, rnd, (0, 0.03, 0), (math.cos(a), 0.7, math.sin(a)), 0.05)


# ---------------------------------------------------------------------------- estallidos, soplo, pisadas, partículas
def estallido(mo, rnd, el):
    """Radio ~0,1 y alto ~0,14 (las pistas lo agrandan hasta x2)."""
    if gf.FX[el]["tipo"] == "llama":                           # corona de lenguas que se abre, alta al medio
        for i in range(34):
            f = i / 34
            a, e = i * 2.39996 + rnd.uniform(-.2, .2), math.radians(14 + 66 * f + rnd.uniform(-6, 6))
            d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)])
            L = (.085 + .065 * f) * rnd.uniform(.75, 1.12)
            _lengua3(mo, rnd, el, d * [.02, 0, .02], d + [0, .18, 0], L, L * .21)
        for i in range(12):
            d = gf._dir(rnd, (0, 1.0, 0))
            gf._chispa(mo, rnd, d * rnd.uniform(.07, .15) + [0, .015, 0], .0055, gf._c(el, "Fx_media"), "Fx_media")
    else:
        gf.HACER[gf.FX[el]["tipo"]][2](mo, rnd, el, 0.7, 0.9)
        _escalar(mo, 0.14)
    if el == "tierra":
        for k in range(9):
            d = gf._dir(rnd, (0, 0.8, 0))
            _piedra(mo, rnd, d * rnd.uniform(0.05, 0.11), rnd.uniform(0.009, 0.017))
            _hoja(mo, rnd, gf._dir(rnd, (0, 0.8, 0)) * rnd.uniform(0.06, 0.12), gf._dir(rnd), rnd.uniform(0.03, 0.045))
        for k in range(5):
            _cristal(mo, el, (0, 0, 0), gf._dir(rnd, (0, 1.2, 0)), rnd.uniform(0.07, 0.12), 0.018)


def soplo(mo, rnd, el):
    """Chorro corto del elemento hacia +Z (0,3 m)."""
    if el == "hielo":                                          # solo copos, cada vez más grandes y abiertos
        for k in range(34):
            z = 0.3 * rnd.uniform(0.02, 1.0) ** 0.8
            a, q = rnd.uniform(0, math.tau), (0.008 + 0.05 * z / 0.3) * rnd.random() ** 0.5
            capa = "Fx_centro" if k % 3 else "Fx_media"
            gf._copo_fx(mo, rnd, (math.cos(a) * q, math.sin(a) * q, z), 0.007 + 0.014 * z / 0.3, gf._c(el, capa), capa)
        return
    if gf.FX[el]["tipo"] == "llama":                           # lenguas hacia adelante: claras en la boca, oscuras al final
        for i in range(46):
            z = .24 * (i / 46) ** .9
            a = i * 2.39996 + rnd.uniform(-.3, .3)
            q = (.004 + .030 * z / .24) * rnd.random() ** .5
            lado = np.array([math.cos(a), math.sin(a), 0])
            capas = ("Fx_centro", "Fx_media", "Fx_borde") if z < .13 else ("Fx_media", "Fx_media", "Fx_borde")
            L = rnd.uniform(.055, .095) * (.8 + .5 * z / .24)
            _lengua3(mo, rnd, el, lado * q + [0, 0, z], lado * (.12 + .30 * z / .24) + [0, .06, 1], L, L * .23, capas)
    else:
        gf.HACER[gf.FX[el]["tipo"]][0](mo, rnd, el)
        _escalar(mo, 0.1)
    if el == "tierra":
        for k in range(12):
            z = rnd.uniform(0.05, 0.3)
            p = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), 0]) * 0.05 * z / 0.3 + np.array([0, 0, z])
            (_piedra(mo, rnd, p, rnd.uniform(0.006, 0.012)) if k % 2 else _hoja(mo, rnd, p, gf._dir(rnd), 0.032))


def bocado(mo, rnd, el):
    """Lo que arde o flota entre los colmillos todo el tiempo."""
    if el in LLAMA:
        _llama(mo, rnd, el, (0, -0.025, 0), 0.024, 0.085, 11)
    elif el == "luz":
        gf._destello(mo, rnd, (0, 0, 0), 0.04, gf._c(el, "Fx_centro"), "Fx_centro")
        for k in range(6):
            a = math.tau * k / 6
            d = np.array([math.cos(a), math.sin(a), 0])
            gf._haz(mo, rnd, d * 0.018, d * 0.05, 0.005, gf._c(el, "Fx_media"), "Fx_media")
    elif el == "hielo":
        for k in range(5):
            gf._copo_fx(mo, rnd, gf._dir(rnd) * rnd.uniform(0.01, 0.045), rnd.uniform(0.013, 0.022),
                        gf._c(el, "Fx_centro"), "Fx_centro")
    else:
        _cristal(mo, el, (0, -0.02, 0), (0.2, 1, 0), 0.055, 0.018)
        for k in range(3):
            _hoja(mo, rnd, gf._dir(rnd) * 0.03, gf._dir(rnd), 0.034)
            _piedra(mo, rnd, gf._dir(rnd) * 0.035, 0.007)


def pisada(mo, rnd, el):
    """En la punta de cada pata, a ras del suelo (las pistas la dejan a x0,4)."""
    if el in LLAMA:
        _llama(mo, rnd, el, (0, -0.02, 0), 0.05, 0.15, 9)
    elif el == "luz":
        for k in range(8):
            a = math.tau * k / 8
            d = np.array([math.cos(a), 0.12, math.sin(a)])
            gf._haz(mo, rnd, d * 0.03, d * (0.13 if k % 2 else 0.09), 0.012, gf._c(el, "Fx_media"), "Fx_media")
    elif el == "hielo":
        for k in range(6):
            a = math.tau * k / 6 + rnd.uniform(-0.3, 0.3)
            _cristal(mo, el, (math.cos(a) * 0.03, -0.02, math.sin(a) * 0.03), (math.cos(a), 1.1, math.sin(a)),
                     rnd.uniform(0.09, 0.15), 0.05)
    else:
        for k in range(5):
            a = math.tau * k / 5 + rnd.uniform(-0.3, 0.3)
            d = np.array([math.cos(a), 0, math.sin(a)])
            _piedra(mo, rnd, d * 0.075, 0.024)
            _hoja(mo, rnd, d * 0.04, d + np.array([0, 0.8, 0]), 0.085)


def mota(mo, rnd, el, i, k=1.0):
    if el in LLAMA:
        capa = ("Fx_media", "Fx_borde", "Fx_media", "Fx_centro")[i % 4]
        if el == "oscuridad" and i % 4 == 3:
            _escama = mo.viga((0, -0.007 * k, 0), (0, 0.012 * k, 0), 0.009 * k, 0.007 * k, (255, 40, 40), punta=0.0,
                              arriba=(1, 0, 0), mat="Relampago")
        elif i % 2:
            _llama(mo, rnd, el, (0, -0.012 * k, 0), 0.006 * k, 0.04 * k, 5)
        else:
            gf._chispa(mo, rnd, (0, 0, 0), 0.0085 * k, gf._c(el, capa), capa)
    elif el == "luz":
        gf._destello(mo, rnd, (0, 0, 0), (0.014 + 0.004 * (i % 3)) * k, gf._c(el, "Fx_centro"), "Fx_centro")
    elif el == "hielo":
        capa = "Fx_centro" if i % 3 else "Fx_media"
        gf._copo_fx(mo, rnd, (0, 0, 0), (0.017 + 0.004 * (i % 3)) * k, gf._c(el, capa), capa)
    elif i % 3 == 0:
        _piedra(mo, rnd, (0, 0, 0), 0.012 * k)
    elif i % 6 == 5:
        _cristal(mo, el, (0, -0.015 * k, 0), (0, 1, 0), 0.036 * k, 0.013 * k)
    else:
        _hoja(mo, rnd, (0, 0, 0), gf._dir(rnd), 0.042 * k)


def halo(mo, rnd, el):
    pts = gf._circulo(0.15, 40)
    for k in range(40):
        gf._tramo(mo, pts[k], pts[(k + 1) % 40], 0.009, gf._c(el, "Fx_media"), "Fx_media", rnd)
    for k in range(0, 40, 5):
        d = _u(pts[k])
        L = 0.055 if k % 10 == 0 else 0.034
        mo.viga(pts[k], pts[k] + d * L, 0.014, 0.007, gf._c(el, "Fx_centro"), punta=0.0, arriba=(0, 1, 0), mat="Fx_centro")


# ---------------------------------------------------------------------------- pistas
def _qmul(a, b):
    ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0)
    bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def _eje(ang, eje):
    ang = np.asarray(ang, float)
    s = np.sin(ang / 2)
    return np.stack([s * eje[0], s * eje[1], s * eje[2], np.cos(ang / 2)], -1)


def _pulso(t, en, sube, dura, baja):
    """Sube hasta en, aguanta y baja. Suave en las puntas."""
    return paso_suave((t - (en - sube)) / sube) * (1 - paso_suave((t - (en + dura)) / baja))


def _lento(x, seg, lazo):
    """Sigue a x con atraso (seg), dando la vuelta en los ciclos."""
    k = 1 - math.exp(-1 / (FPS * seg))
    y = np.array(x, float)
    v = y[0].copy() if y.ndim > 1 else float(y[0])
    for _ in range(3 if lazo else 1):
        for i in range(len(y)):
            v = v + (x[i] - v) * k
            y[i] = v
    return y


def _renace(u, esc, lazo):
    """Apaga la partícula en el cuadro en que vuelve a empezar (si no, se la ve cruzar la escena de una punta a la otra)."""
    esc = np.array(esc, float)
    k = np.nonzero(np.diff(u) < -.5)[0]
    esc[k] = esc[k + 1] = 0
    if lazo:
        esc[0] = esc[-1] = min(esc[0], esc[-1])
    return esc


class _Anim:
    """Las pistas de una acción. t va a 30 por segundo; lo que va pegado al cuerpo (fino=True) a 60, como el esqueleto."""

    def __init__(self, g, datos, an, A):
        self.g, self.datos, self.an, self.A = g, datos, an, A
        self.nodo = {n["name"]: i for i, n in enumerate(g["nodes"])}
        self.dur, self.lazo = A.dur, A.lazo
        self.n = (A.n - 1) // 2 + 1
        self.t = A.t[::2]
        self.inp = dl.nuevo_acc(g, datos, self.t.astype(np.float32).reshape(-1, 1), "SCALAR")
        self.canal = {(c["target"]["node"], c["target"]["path"]): c for c in an["channels"]}
        t = self.t
        self.vida = (1 - paso_suave((t - .42) / .95) if A.nombre == "Muerte" else np.zeros(self.n) if A.nombre == "Derrotada"
                     else paso_suave((t - 1.02) / .5) if A.nombre == "Revivir" else np.ones(self.n))
        # viento: hacia dónde se inclina el fuego (la velocidad del cuerpo, con atraso)
        v = np.gradient(A.pos, 1 / 60, axis=0)
        if A.lazo:
            v[0] = v[-1] = (A.pos[1] - A.pos[-2]) * 30
        self.v = _lento((v + A.avance)[::2], .07, A.lazo)

    def poner(self, nombre, camino, v, fino=False):
        v = np.asarray(v, float)
        if camino == "scale":
            v = np.maximum(np.repeat(v.reshape(-1, 1), 3, 1) if v.ndim == 1 else v, 0.001)
        if camino == "rotation":
            v = v.copy()
            for i in range(1, len(v)):
                if np.dot(v[i], v[i - 1]) < 0:
                    v[i] = -v[i]
        assert len(v) == (self.A.n if fino else self.n), (nombre, camino)
        out = dl.nuevo_acc(self.g, self.datos, v.astype(np.float32), "VEC4" if camino == "rotation" else "VEC3")
        self.an["samplers"].append({"input": self.A.ent if fino else self.inp, "output": out, "interpolation": "LINEAR"})
        c = self.canal.get((self.nodo[nombre], camino))
        if c is None:
            c = {"target": {"node": self.nodo[nombre], "path": camino}}
            self.an["channels"].append(c)
            self.canal[(self.nodo[nombre], camino)] = c
        c["sampler"] = len(self.an["samplers"]) - 1

    def onda(self, hz, fase):
        """Seno que cierra justo en la duración (los ciclos no saltan)."""
        return np.sin(math.tau * max(1, round(hz * self.dur)) * self.t / self.dur + fase)

    def fuego(self, i, base):
        """Escala de una llama viva: sube y baja, y se angosta al estirarse. Sin saltos. Al subir la araña se aplasta y al
        caer se estira."""
        s = (1 + 0.16 * self.onda(2.1, i * 1.7) + 0.09 * self.onda(3.7, i * 2.9)) * np.clip(1 - .10 * self.v[:, 1], .72, 1.28)
        ancho = base * (1.12 - 0.2 * (s - 0.8))
        return np.stack([ancho, base * s, ancho], 1)

    def vaiven(self, i, grados, viento=0.0):
        a = math.radians(grados)
        k = math.radians(15) * viento
        lim = math.radians(34)
        x = a * self.onda(1.3, i * 2.1) - lim * np.tanh(k * self.v[:, 2] / lim)
        z = a * self.onda(1.7, i * 1.3) + lim * np.tanh(k * self.v[:, 0] / lim)
        return _qmul(_eje(x, (1, 0, 0)), _eje(z, (0, 0, 1)))


def _pisadas(A, i):
    """Cuánto pisa la pata (0 en el aire, 1 en el piso) y el chispazo de cada pisada, que se apaga solo."""
    y = A.patas[i][0][3][:, 1]
    c = 1 - paso_suave(y / .05)
    e, v, armada = np.zeros(len(y)), 0.0, False
    for _ in range(2 if A.lazo else 1):
        for k in range(len(y)):
            if c[k] < .3:
                armada = True
            elif armada and c[k] > .7:
                v, armada = 1.0, False
            v *= math.exp(-1 / (60 * .17))
            e[k] = v
    return c, e


FUERZA = {"mordida": 1.0, "caida": 1.0, "zarpa": .75, "aura": .75, "despegue": .45, "polvo": .25}
TAMANO = {"mordida": 1.45, "caida": 1.75, "zarpa": 1.15, "despegue": .95, "polvo": .70}
CAE = {"llama": (.9, -.35), "luz": (.7, .25), "nieve": (.7, .9), "tierra": (1.15, 5.2)}   # empuje y gravedad de las chispas


def _punto(A, te, tipo, pata):
    """Dónde ocurre el golpe."""
    k = int(round(te * 60))
    adelante = A.R[k] @ np.array([0, 0, 1.0])
    if tipo == "mordida":
        p = A.boca[k] + adelante * .05
    elif tipo == "zarpa":
        p = A.patas[pata][0][3][k].copy()
    elif tipo == "caida":
        p = A.pos[k] + adelante * [.26, 0, .26]
        p[1] = .015
    elif tipo == "despegue":
        p = np.mean([A.patas[i][0][3][max(0, k - 3)] for i in (4, 5, 6, 7)], 0)
        p[1] = .01
    else:
        p = A.pos[k] * [1, 0, 1] + [0, .01, 0]
    return np.maximum(p, [-9, .01, -9])


def pistas(g, datos, el, hechas):
    rnd0 = random.Random(77)
    azar = [[rnd0.random() for _ in range(6)] for _ in range(N_AURA)]
    llama = el in LLAMA
    tipo_fx = "tierra" if el == "tierra" else gf.FX[el]["tipo"]
    for an in g["animations"]:
        A = hechas[an["name"].replace("_loop", "")]
        P = _Anim(g, datos, an, A)
        t, n = P.t, P.n
        fijos = [ev for ev in A.golpes if ev[1] in TAMANO]
        golpe = np.zeros(n)
        for te, tipo, _ in A.golpes:
            golpe = np.maximum(golpe, FUERZA[tipo] * (_pulso(t, te, .25, .20, .45) if tipo == "aura" else _pulso(t, te, .12, .06, .45)))
        # --- entre los colmillos: sigue a la boca
        lado = A.R[:, :, 0]
        for i in range(2):
            nm = "Arco%d" % i
            P.poner(nm, "translation", A.boca + lado * (.016 if i == 0 else -.016) + [0, .008 * i, 0], True)
            e = (.72 + .10 * i + .80 * golpe) * P.vida
            if llama:
                P.poner(nm, "scale", P.fuego(i, e))
                P.poner(nm, "rotation", P.vaiven(i, 7, 1.0))
            else:
                P.poner(nm, "scale", e)
                P.poner(nm, "rotation", _eje((1 if i else -1) * math.tau * max(1, round(.35 * A.dur)) * t / A.dur, (0, 1, 0)))
        # --- en la punta de cada pata: se achica en el aire y se aviva al pisar
        for i in range(8):
            nm = "Arco%d" % (i + 2)
            c, e = _pisadas(A, i)
            P.poner(nm, "translation", A.patas[i][0][3], True)
            s = (.23 + .15 * c + .24 * e)[::2] * P.vida
            if llama:
                P.poner(nm, "scale", P.fuego(i + 2, s))
                P.poner(nm, "rotation", P.vaiven(i + 2, 7, 1.0))
            else:
                P.poner(nm, "scale", s)
                P.poner(nm, "rotation", np.tile([0, math.sin(i * .7), 0, math.cos(i * .7)], (n, 1)))
        # --- estallidos donde pega
        for j, nm in enumerate(("Arco10", "Arco11")):
            ev = fijos[j % len(fijos)] if fijos else None
            if ev is None:
                P.poner(nm, "translation", np.zeros((n, 3)))
                P.poner(nm, "scale", np.zeros(n))
                P.poner(nm, "rotation", np.tile([0, 0, 0, 1.0], (n, 1)))
                continue
            te, tipo, pata = ev
            solo = len(fijos) == 1 and j == 1                  # con un solo golpe, el segundo estallido lo acompaña
            p = _punto(A, te, tipo, pata) + (np.array([.03, .01, -.04]) if solo else 0)
            s = TAMANO[tipo] * (.72 if solo else 1) * _pulso(t, te + (.045 if solo else 0), .055, .05, .30)
            ancho = 1.2 if tipo in ("caida", "despegue", "polvo") else .95
            P.poner(nm, "translation", np.tile(p, (n, 1)))
            P.poner(nm, "scale", np.stack([s * ancho, s * (.85 if ancho > 1 else 1.05), s * ancho], 1) * P.vida[:, None])
            P.poner(nm, "rotation", np.tile([0, math.sin(j * .8), 0, math.cos(j * .8)], (n, 1)))
        # --- el soplo de la mordida, o la estela de la garra
        soplos = [ev for ev in fijos if ev[1] in ("mordida", "caida", "zarpa")]
        for j, nm in enumerate(("Arco12", "Arco13")):
            if not soplos:
                P.poner(nm, "translation", np.zeros((n, 3)))
                P.poner(nm, "scale", np.zeros(n))
                P.poner(nm, "rotation", np.tile([0, 0, 0, 1.0], (n, 1)))
                continue
            te, tipo, pata = soplos[j % len(soplos)]
            if tipo == "zarpa":                                # detrás de la garra, hacia donde venía
                tip = A.patas[pata][0][3]
                v = np.gradient(tip, 1 / 60, axis=0)
                v = np.stack([np.convolve(np.pad(v[:, c], 3, mode="edge"), np.ones(7) / 7, "valid") for c in range(3)], 1)
                atras = -v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
                P.poner(nm, "translation", np.roll(tip, 2 * j, 0), True)
                s = (1.15 - .3 * j) * _pulso(t, te - .015, .085, .02, .13)
            elif tipo == "caida":                              # dos llamaradas en V que salen del piso
                k = int(round(te * 60))
                M = A.R[k] * 1.0
                atras = np.tile(M @ np.array([(.62, -.62)[j], .55, .62]), (A.n, 1))
                P.poner(nm, "translation", np.tile(_punto(A, te, tipo, pata) + [0, .02, 0], (n, 1)))
                s = 1.5 * _pulso(t, te + .05, .085, .06, .28)
            else:
                abre = 0 if len(soplos) > 1 else (7, -7)[j]
                M = A.R @ matriz(np.array([9.0, abre, 0]))
                atras = M[:, :, 2]
                atras = atras * [1, .5, 1] + [0, -.04, 0]
                P.poner(nm, "translation", A.boca + A.R[:, :, 2] * .02, True)
                s = 1.35 * _pulso(t, te + .03, .075, .09, .24)
            d = atras[::2] / np.linalg.norm(atras[::2], axis=1, keepdims=True)
            rumbo, cab = np.degrees(np.arctan2(d[:, 0], d[:, 2])), -np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1)))
            P.poner(nm, "rotation", cuaternio(matriz(np.stack([cab, np.degrees(np.unwrap(np.radians(rumbo))), 0 * cab], 1))))
            P.poner(nm, "scale", s * P.vida)
        # --- chispas: saltan de los golpes; si no hay golpes, caen de a poco de los colmillos
        empuje, grav = CAE[tipo_fx]
        for i in range(14):
            nm = "Chispa%d" % i
            r = random.Random(900 + i)
            a, w, h = r.uniform(0, math.tau), r.uniform(.35, 1.0), r.uniform(.6, 1.3)
            vel = np.array([math.cos(a) * w, h, math.sin(a) * w]) * empuje
            if fijos:
                te, tipo, pata = fijos[i % len(fijos)]
                p0, nace, vida = _punto(A, te, tipo, pata), te - .01 + .012 * (i % 5), r.uniform(.42, .68)
                tau = np.clip(t - nace, 0, vida)
                u = tau / vida
                s = 1.25 * TAMANO[tipo] ** .5 * np.where((t > nace) & (t < nace + vida), np.minimum(1, u / .12) * (1 - u) ** .6, 0)
                P.poner(nm, "scale", s * P.vida)
                p0 = np.tile(p0, (n, 1))
            else:
                c = max(1, round(.65 * A.dur))
                f = (c * t / A.dur + i / 14) % 1.0
                per = A.dur / c
                nace = (np.round((t - f * per) * 60)).astype(int) % (A.n - 1)
                p0 = A.boca[nace]
                tau = f * per
                vel = vel * [.16, .20, .16]
                s = _renace(f, .62 * np.sin(math.pi * np.clip(f / .85, 0, 1)) ** .7, A.lazo)
                P.poner(nm, "scale", s * P.vida)
            tau = tau[:, None]
            p = p0 + vel * tau * (1 - .35 * tau) - np.array([0, .5 * grav * (1 if fijos else .35), 0]) * tau ** 2
            p[:, 1] = np.maximum(p[:, 1], .012)
            P.poner(nm, "translation", p)
            P.poner(nm, "rotation", _eje(tau[:, 0] * (9 if el == "tierra" else 3) * (1 if i % 2 else -1), _u(np.array([r.random() - .5, 1, r.random() - .5]))))
        # --- lomo: siempre encendido, crece en los ataques; el fuego sube derecho aunque la araña se incline
        Rw = np.einsum("nij,njk->nik", A.R, A.Ra)[::2]
        giro = np.degrees(np.stack([np.arcsin(np.clip(-Rw[:, 1, 2], -1, 1)), np.arctan2(Rw[:, 1, 0], Rw[:, 1, 1])], 1))
        derecho = cuaternio(np.transpose(matriz(np.stack([.75 * giro[:, 0], 0 * giro[:, 0], .75 * giro[:, 1]], 1)), (0, 2, 1)))
        for i in range(9):
            nm = "Corona%02d" % i
            e = (1 + .3 * golpe) * P.vida
            if llama:
                P.poner(nm, "scale", P.fuego(i + 20, e))
                P.poner(nm, "rotation", _qmul(derecho, P.vaiven(i + 20, 6, 1.0)))
            else:
                late = .12 if el == "luz" else .02
                P.poner(nm, "scale", e * (1 + late * P.onda(.8, i * 1.4)))
        # --- rodillas: el efecto queda derecho aunque la pata gire
        for i in range(8):
            nm = "Rodilla%d" % i
            q = cuaternio(np.transpose(A.patas[i][1][1][::2], (0, 2, 1)))
            e = (1 + .25 * golpe) * P.vida
            if llama:
                P.poner(nm, "scale", P.fuego(i + 40, e))
                q = _qmul(q, P.vaiven(i + 40, 8, 1.3))
            else:
                P.poner(nm, "scale", e * (1 + (.25 if el == "luz" else .02) * P.onda(1.1, i * .9)))
            P.poner(nm, "rotation", q)
        if el == "luz":                                        # el halo flota: se queda horizontal y sigue al cuerpo con atraso
            P.poner("Halo", "rotation", _qmul(derecho, _eje(math.tau * max(1, round(.12 * A.dur)) * t / A.dur, (0, 1, 0))))
            P.poner("Halo", "scale", (1 + .2 * golpe + .03 * P.onda(.7, 0)) * P.vida)
            atraso = np.clip(-.028 * (P.v - A.avance), -.04, .04)
            P.poner("Halo", "translation", np.array(HALO) + atraso)
        # --- partículas alrededor
        for i in range(N_AURA):
            r = azar[i]
            nm = "Mota%02d" % i
            ritmo = {"fuego": .75, "oscuridad": .6, "luz": .4, "hielo": .4, "tierra": .35}[el]
            c = max(1, round(ritmo * A.dur))
            u = (c * t / A.dur + i / N_AURA + .03 * r[0]) % 1.0
            a = math.tau * (i * .381966 + r[1] * .1)
            if llama or el == "luz":                           # suben desde el lomo
                rad = (.06 + .16 * r[2]) * (1 - .35 * u) if llama else .16 + .14 * r[2]
                y = .12 + (.42 if llama else .3) * u * (.7 + .5 * r[3])
                a = a + .7 * u + .2 * np.sin(math.tau * u * 1.5)
            elif el == "hielo":                                # caen alrededor
                rad, y, a = .2 + .2 * r[2], .42 - .6 * u, a + 1.6 * u
            else:                                              # orbitan
                rad, y = .32 + .07 * r[2], .1 + .16 * (r[3] - .3) + .03 * np.sin(math.tau * u * 2)
                a = a + math.tau * (u - i / N_AURA)
            esc = _renace(u, np.sin(math.pi * u) ** .6, A.lazo) if el != "tierra" else np.ones(n)
            q = np.stack([np.cos(a) * rad, y * np.ones(n), np.sin(a) * rad], 1)
            if el != "tierra":                                 # se quedan atrás cuando la araña avanza
                q = q - P.v * np.clip([.10, .05, .10], 0, 1) * (u if llama or el == "luz" else .6 * np.ones(n))[:, None]
            P.poner(nm, "translation", q)
            P.poner(nm, "scale", np.maximum(esc, 0) * (1 + .5 * golpe) * P.vida)
            if not llama:
                P.poner(nm, "rotation", _eje(math.tau * u * (2 if el == "tierra" else 1), _u(np.array(r[3:6]) - .5)))


def aplicar(g, datos, el, idx, hechas):
    mats = [m["name"] for m in g["materials"]]
    idx = dict(idx, Relampago=mats.index("Relampago"), Amatista=mats.index("Amatista"))
    if el in PUNTA:
        col, f = PUNTA[el]
        m = g["materials"][idx["Fx_borde"]]
        m["emissiveFactor"] = list(_lin(col))
        m["pbrMetallicRoughness"]["baseColorFactor"] = list(_lin(col)) + [1]
        m["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": f}}
    if el in CRISTAL:
        g["materials"].append({"name": "Cristal", "doubleSided": True,
                               "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0,
                                                        "roughnessFactor": 0.25}})
        idx["Cristal"] = len(g["materials"]) - 1
    malla = {m["name"]: m for m in g["meshes"]}
    nodo = {n["name"]: i for i, n in enumerate(g["nodes"])}
    sem = gf.SEMILLAS[el] if el != "oscuridad" else gf.SEMILLAS["fuego"]

    def rehacer(nm, fn, *a):
        mo = _modelo()
        fn(mo, random.Random("%s-%s" % (sem, nm)), el, *a)
        malla[nm]["primitives"] = [p for p in malla[nm]["primitives"] if mats[p.get("material", 0)] == "Amatista"]
        dl.agregar_geometria(g, datos, malla[nm], mo, idx)

    def nuevo(nm, padre, T, fn, *a):
        mo = _modelo()
        fn(mo, random.Random("%s-%s" % (sem, nm)), el, *a)
        malla[nm] = {"name": nm, "primitives": []}
        g["meshes"].append(malla[nm])
        dl.agregar_geometria(g, datos, malla[nm], mo, idx)
        g["nodes"].append({"name": nm, "mesh": len(g["meshes"]) - 1, "translation": list(T)})
        g["nodes"][nodo[padre]].setdefault("children", []).append(len(g["nodes"]) - 1)

    for i in range(14):
        rehacer("Arco%d" % i, bocado if i < 2 else (pisada if i < 10 else (estallido if i < 12 else soplo)))
        rehacer("Chispa%d" % i, mota, i, 0.9)
    for i in range(9):
        nm = "Corona%02d" % i
        rehacer(nm, lomo, i, g["nodes"][nodo[nm]]["translation"])
    for i in range(8):
        for t in range(3):
            nm = "Pata%d_%d" % (i, t)
            ion = next(p for p in malla[nm]["primitives"] if mats[p["material"]] == "Ion")
            C = np.asarray(datos[ion["attributes"]["POSITION"]], float).reshape(-1, 24, 3).mean(1)
            rehacer(nm, pata, C, t)
        nuevo("Rodilla%d" % i, "Pata%d_1" % i, (0, 0, 0), rodilla)
    for i in range(N_AURA):
        nuevo("Mota%02d" % i, "Abdomen", (0, 0.3, 0), mota, i, 1.0)
    if el == "luz":
        nuevo("Halo", "Abdomen", HALO, halo)
    pistas(g, datos, el, hechas)
