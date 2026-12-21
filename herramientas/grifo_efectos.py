"""Efectos de los ataques de cada grifo (los usa grifo_elementos.py).

Piezas del grifo eléctrico (hijas de la raíz, escondidas con escala 0,0002; las animaciones las agrandan y mueven):
  Arco0-2    rayo de 3 m hacia +Z, radio ~0,2 (Mirada_del_trueno: sale de los ojos; Tempestad: cae del cielo)
  Orbe0-2    bola de radio ~0,3 que viaja y gira (Orbe, Triple_descarga)
  Impacto0-2 estallido en el suelo (+Y arriba), radio ~0,7 y alto ~0,9; trae escombros en "Obsidiana" (se dejan)
  Onda       aro en el suelo de radio 1,21 (crece hasta x4 en X y Z: Aletazo, Barrido, Sobrecarga, Pulso)
  Aguja0-4   pluma que dispara (la pluma en "Obsidiana" se deja; la estela de atrás, en -Z, se cambia)
  Escudo     esfera de radio 0,55 (Barrera; crece x5,85 y gira)
Cada elemento rehace esas piezas con sus materiales Fx_*: llamas (fuego, oscuridad, tierra), luz, nieve (hielo) y
viento (el grifo normal).
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
from bloques_3d import Modelo, _lin
from alientos import _u, _perp, _lengua, _copo, _chispa, _destello, _haz, _caras_suaves, _bola1, _tramo

# (sRGB, fuerza) de los efectos; "bruma", "viento" y "polvo" son velos sin luz propia (color, alfa)
FX = {
    # Fuerzas bajas y canales chicos: así el color es el mismo en el visor (Mobile: lineal × fuerza) y en el juego
    # (Compatibility: sRGB × fuerza, recortado). Con fuerza alta el juego los vuelve blancos, amarillos o rosados.
    "fuego": {"tipo": "llama", "centro": ((255, 230, 140), 5.0), "media": ((255, 70, 6), 3.2),
              "borde": ((230, 40, 8), 3.5)},
    "oscuridad": {"tipo": "llama", "centro": ((200, 170, 255), 2.5), "media": ((110, 40, 255), 1.8),
                  "borde": ((70, 10, 230), 1.6)},
    "tierra": {"tipo": "llama", "centro": ((220, 255, 160), 5.0), "media": ((60, 255, 20), 2.5),
               "borde": ((20, 150, 8), 2.2), "roca": True},
    "luz": {"tipo": "luz", "centro": ((255, 250, 232), 4.5), "media": ((255, 150, 40), 2.2),
            "borde": ((255, 110, 20), 2.0), "bruma": ((255, 220, 140), 0.045)},
    "hielo": {"tipo": "nieve", "centro": ((242, 252, 255), 3.0), "media": ((80, 200, 255), 1.6),
              "borde": ((60, 150, 255), 1.5), "bruma": ((214, 240, 255), 0.08)},
    "normal": {"tipo": "viento", "viento": ((236, 242, 248), 0.13), "polvo": ((170, 140, 104), 0.24),
               "pluma": True},
}
BLANCO = (255, 255, 255)
PLUMA = ((120, 84, 50), (150, 108, 66), (226, 214, 190))     # plumas sueltas del grifo normal


def _c(el, capa):
    return FX[el][{"Fx_centro": "centro", "Fx_media": "media", "Fx_borde": "borde"}[capa]][0]


def _capa(i):
    return ("Fx_centro", "Fx_media", "Fx_borde")[i % 3]


def _dir(rnd, sesgo=(0, 0, 0)):
    return _u(np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)]) + np.asarray(sesgo, float))


def _circulo(R, n, plano="xz"):
    pts = []
    for k in range(n):
        a = math.tau * k / n
        pts.append(np.array([math.cos(a) * R, 0.0, math.sin(a) * R]) if plano == "xz"
                   else np.array([math.cos(a) * R, math.sin(a) * R, 0.0]))
    return pts


def _gran_circulo(R, n, inclina, gira):
    """Círculo de radio R alrededor del centro, inclinado (grados en X) y girado (grados en Y)."""
    ci, si = math.cos(math.radians(inclina)), math.sin(math.radians(inclina))
    cg, sg = math.cos(math.radians(gira)), math.sin(math.radians(gira))
    out = []
    for k in range(n):
        a = math.tau * k / n
        p = np.array([math.cos(a) * R, math.sin(a) * R, 0.0])
        p = np.array([p[0], ci * p[1] - si * p[2], si * p[1] + ci * p[2]])
        p = np.array([cg * p[0] + sg * p[2], p[1], -sg * p[0] + cg * p[2]])
        out.append(p)
    return out


def _cono(m, mat, col, largo, r0, r1, lados=12, anillos=8, rnd=None):
    """Cono suave (velo) hacia +Z, en capas cada vez más angostas."""
    for k in range(3):
        f = 1 - 0.3 * k
        filas = []
        fase = rnd.uniform(0, math.tau) if rnd else 0.0
        for j in range(anillos + 1):
            z = largo * (0.02 + 0.96 * j / anillos) * (1 - 0.05 * k)
            r = (r0 + (r1 - r0) * (z / largo) ** 0.85) * f
            fila = []
            for i in range(lados):
                a = math.tau * i / lados
                rr = r * (1 + 0.1 * math.sin(3 * a + fase + z * 3))
                fila.append(np.array([math.cos(a) * rr, math.sin(a) * rr, z]))
            filas.append(fila)
        _caras_suaves(m, mat, col, filas, lambda p: np.array([0, 0, p[2]]))


def _cinta(m, pts, ancho, mat, col, normal_fn):
    """Cinta plana por una línea de puntos (viento): una sola tira de triángulos, sin cajas que se pisen (con
    transparencia, las partes pisadas se ven como rayas)."""
    n = len(pts)
    bordes = []
    for k in range(n):
        p = pts[k]
        t = _u(pts[min(k + 1, n - 1)] - pts[max(k - 1, 0)])
        lado = _u(np.cross(t, normal_fn(p)))
        w = ancho * 0.5 * math.sin(math.pi * (k + 0.5) / n) ** 0.6
        bordes.append((p - lado * w, p + lado * w))
    dest = m.piezas[m.actual]["mats"].setdefault(mat, [[], [], []])
    for k in range(n - 1):
        (a0, a1), (b0, b1) = bordes[k], bordes[k + 1]
        nrm = normal_fn(pts[k])
        for tri in ((a0, a1, b1), (a0, b1, b0)):
            for q in tri:
                dest[0].append(q)
                dest[1].append(nrm)
                dest[2].append(col)


def _pluma(m, rnd, p, d, L, cols):
    """Pluma suelta: raquis fino y la lámina ancha que se afina."""
    d = _u(d)
    arriba = _perp(d, rnd)
    m.viga(p, p + d * L, L * 0.26, 0.006, cols[0], punta=0.25, arriba=arriba, mat="Fx_pluma")
    m.viga(p - d * L * 0.15, p + d * L * 1.02, L * 0.035, 0.012, cols[2], punta=0.4, arriba=arriba, mat="Fx_pluma")


# ---------------------------------------------------------------------------- llamas
def arco_llama(m, rnd, el, L=3.0, r0=0.07, r1=0.28, n=90):
    for k in range(3):
        a = math.tau * k / 3
        q = np.array([math.cos(a), math.sin(a), 0.0]) * 0.015
        m.cuerno([q, q * 2 + np.array([0, 0, L * 0.4]), q * 3 + np.array([0, 0.03, L * 0.8])], 0.1, 0.08,
                 _c(el, "Fx_centro"), mat="Fx_centro")
    for i in range(n):
        capa = "Fx_centro" if i < n * 0.25 else ("Fx_media" if i < n * 0.65 else "Fx_borde")
        f0, f1 = {"Fx_centro": (0.0, 0.35), "Fx_media": (0.3, 0.7), "Fx_borde": (0.6, 1.0)}[capa]
        z = L * rnd.uniform(0.02, 0.95)
        a = rnd.uniform(0, math.tau)
        f = rnd.uniform(f0, f1)
        r = (r0 + (r1 - r0) * (z / L) ** 0.85) * f
        p0 = np.array([math.cos(a) * r, math.sin(a) * r, z])
        abre = 0.2 + 0.5 * f
        d = np.array([math.cos(a) * abre * 0.5, math.sin(a) * abre * 0.5, 1.0])
        _lengua(m, rnd, p0, d, rnd.uniform(0.18, 0.4) * (0.7 + z / L), rnd.uniform(0.05, 0.09) * (0.7 + 0.8 * z / L),
                _c(el, capa), capa)
    if FX[el].get("roca"):
        for i in range(10):
            z = L * rnd.uniform(0.2, 0.95)
            p = np.array([rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), z])
            s = rnd.uniform(0.04, 0.07)
            d = _dir(rnd)
            m.viga(p - d * s, p + d * s, s * 1.5, s * 1.3, ((96, 72, 44), (128, 112, 88))[i % 2], punta=0.75,
                   arriba=_perp(d, rnd), mat="Fx_roca")


def orbe_llama(m, rnd, el, R=0.3):
    _bola1(m, (0, 0, 0), R * 0.42, "Fx_centro", _c(el, "Fx_centro"))
    for i in range(46):
        d = _dir(rnd)
        capa = _capa(i)
        _lengua(m, rnd, d * R * 0.25, d, R * rnd.uniform(0.5, 0.95) * (0.8 if capa == "Fx_centro" else 1.0),
                R * rnd.uniform(0.18, 0.3), _c(el, capa), capa)
    if FX[el].get("roca"):
        for i in range(8):
            d = _dir(rnd)
            s = R * rnd.uniform(0.18, 0.28)
            p = d * R * 0.35
            m.viga(p - d * s, p + d * s, s * 1.6, s * 1.4, ((110, 86, 56), (140, 120, 92))[i % 2], punta=0.8,
                   arriba=_perp(d, rnd), mat="Fx_roca")


def impacto_llama(m, rnd, el, R=0.7, H=0.9):
    for i in range(44):
        a = rnd.uniform(0, math.tau)
        r = R * rnd.uniform(0.0, 0.65)
        p0 = np.array([math.cos(a) * r, 0.02, math.sin(a) * r])
        sale = rnd.uniform(0.15, 0.9)
        d = np.array([math.cos(a) * sale, 1.0, math.sin(a) * sale])
        capa = _capa(i)
        L = H * rnd.uniform(0.35, 0.85) * (1 - 0.4 * r / R) * (0.8 if capa == "Fx_centro" else 1.0)
        _lengua(m, rnd, p0, d, L, rnd.uniform(0.07, 0.12), _c(el, capa), capa)
    for i in range(16):                                        # brasas que saltan
        d = _dir(rnd, (0, 1.2, 0))
        p = d * rnd.uniform(0.2, 0.8) * R + np.array([0, 0.1, 0])
        s = rnd.uniform(0.015, 0.03)
        m.viga(p, p + d * s * 4, s, s, _c(el, "Fx_media"), punta=0.0, arriba=_perp(d, rnd), mat="Fx_media")


def estela_llama(m, rnd, el):
    for i in range(5):
        p0 = np.array([rnd.uniform(-0.015, 0.015), rnd.uniform(-0.015, 0.015), -0.05])
        d = np.array([rnd.uniform(-0.25, 0.25), rnd.uniform(-0.1, 0.3), -1.0])
        capa = _capa(i)
        _lengua(m, rnd, p0, d, rnd.uniform(0.1, 0.18), 0.03, _c(el, capa), capa)


def _aro_de_fuego(m, rnd, el, pts, ancho, lenguas_cada, largo_lengua, fuera_fn):
    n = len(pts)
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        _tramo(m, a, b, ancho, _c(el, "Fx_media"), "Fx_media", rnd)
        _tramo(m, a, b, ancho * 0.5, _c(el, "Fx_centro"), "Fx_centro", rnd)
        if k % lenguas_cada == 0:
            t = _u(b - a)
            d = _u(fuera_fn(a) + t * rnd.uniform(-0.4, 0.4))
            capa = ("Fx_media", "Fx_borde")[(k // lenguas_cada) % 2]
            _lengua(m, rnd, a, d, largo_lengua * rnd.uniform(0.7, 1.2), ancho * 1.6, _c(el, capa), capa)


def escudo_llama(m, rnd, el, R=0.55):
    for c, (inc, gir) in enumerate(((90, 0), (30, 60), (-35, -50))):
        _aro_de_fuego(m, rnd, el, _gran_circulo(R, 36, inc, gir), R * 0.05, 2, R * 0.2, lambda p: _u(p + 1e-6))


def onda_llama(m, rnd, el, R=1.21):
    _aro_de_fuego(m, rnd, el, _circulo(R, 56), 0.028, 2, 0.22, lambda p: _u(np.array([p[0] * 0.3, 1.0, p[2] * 0.3])))


# ---------------------------------------------------------------------------- luz
def arco_luz(m, rnd, el, L=3.0, r0=0.04, r1=0.22):
    _haz(m, rnd, (0, 0, -0.02), (0, 0, L), 0.06, _c(el, "Fx_centro"), "Fx_centro")
    _cono(m, "Fx_bruma", BLANCO, L, r0, r1 * 0.9, rnd=rnd)
    for i in range(16):
        a = math.tau * (i + rnd.uniform(-0.3, 0.3)) / 16
        f = rnd.uniform(0.45, 1.0)
        z0 = L * rnd.uniform(0.05, 0.4)
        z1 = min(L * 1.03, z0 + L * rnd.uniform(0.35, 0.7))
        ra, rb = (r0 + (r1 - r0) * (z0 / L)) * f, (r0 + (r1 - r0) * (z1 / L)) * f
        p0 = np.array([math.cos(a) * ra, math.sin(a) * ra, z0])
        p1 = np.array([math.cos(a) * rb, math.sin(a) * rb, z1])
        capa = ("Fx_centro", "Fx_media", "Fx_borde", "Fx_media")[i % 4]
        _haz(m, rnd, p0, p1, rnd.uniform(0.016, 0.028), _c(el, capa), capa)
    for i in range(7):
        z = L * rnd.uniform(0.15, 1.0)
        a = rnd.uniform(0, math.tau)
        r = (r0 + (r1 - r0) * z / L) * rnd.uniform(0.3, 1.1)
        _destello(m, rnd, (math.cos(a) * r, math.sin(a) * r, z), rnd.uniform(0.05, 0.1), _c(el, "Fx_centro"), "Fx_centro")


def orbe_luz(m, rnd, el, R=0.3):
    _bola1(m, (0, 0, 0), R * 0.35, "Fx_centro", _c(el, "Fx_centro"))
    _bola(m, (0, 0, 0), R * 0.75)
    _destello(m, rnd, (0, 0, 0), R * 1.15, _c(el, "Fx_centro"), "Fx_centro")
    for i in range(14):
        d = _dir(rnd)
        _haz(m, rnd, d * R * 0.3, d * R * rnd.uniform(0.75, 1.1), R * 0.06, _c(el, "Fx_media"), "Fx_media")
    pts = _circulo(R * 0.9, 20, "xy")
    for k in range(20):
        _tramo(m, pts[k], pts[(k + 1) % 20], R * 0.05, _c(el, "Fx_borde"), "Fx_borde", rnd)


def impacto_luz(m, rnd, el, R=0.7, H=0.9):
    _haz(m, rnd, (0, 0.0, 0), (0, H * 1.4, 0), 0.09, _c(el, "Fx_centro"), "Fx_centro")
    _bola(m, (0, 0.18, 0), 0.32)
    _destello(m, rnd, (0, 0.25, 0), 0.32, _c(el, "Fx_centro"), "Fx_centro")
    for i in range(14):
        a = math.tau * (i + rnd.uniform(-0.2, 0.2)) / 14
        d = np.array([math.cos(a), rnd.uniform(0.05, 0.6), math.sin(a)])
        capa = ("Fx_media", "Fx_borde")[i % 2]
        _haz(m, rnd, d * 0.05, _u(d) * R * rnd.uniform(0.6, 1.0), 0.03, _c(el, capa), capa)
    for i in range(6):
        d = _dir(rnd, (0, 1.0, 0))
        _destello(m, rnd, d * R * rnd.uniform(0.3, 0.8) + np.array([0, 0.2, 0]), rnd.uniform(0.05, 0.09),
                  _c(el, "Fx_centro"), "Fx_centro")


def onda_luz(m, rnd, el, R=1.21, n=48):
    pts = _circulo(R, n)
    for k in range(n):
        _tramo(m, pts[k], pts[(k + 1) % n], 0.022, _c(el, "Fx_media"), "Fx_media", rnd)
    for k in range(0, n, 3):
        p = pts[k]
        _haz(m, rnd, p, p + np.array([p[0] * 0.04, rnd.uniform(0.12, 0.26), p[2] * 0.04]), 0.018,
             _c(el, "Fx_centro"), "Fx_centro")
    for k in range(0, n, 8):
        _destello(m, rnd, pts[k] + np.array([0, 0.05, 0]), 0.05, _c(el, "Fx_centro"), "Fx_centro")


def estela_luz(m, rnd, el):
    for i in range(3):
        p0 = np.array([(i - 1) * 0.012, rnd.uniform(-0.01, 0.01), -0.04])
        _haz(m, rnd, p0, p0 + np.array([rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), -rnd.uniform(0.16, 0.26)]),
             0.012, _c(el, ("Fx_centro", "Fx_media", "Fx_borde")[i]), ("Fx_centro", "Fx_media", "Fx_borde")[i])


def escudo_luz(m, rnd, el, R=0.55):
    for c, (inc, gir) in enumerate(((90, 0), (30, 60), (-35, -50))):
        pts = _gran_circulo(R, 28, inc, gir)
        for k in range(28):
            _tramo(m, pts[k], pts[(k + 1) % 28], R * 0.035, _c(el, ("Fx_media", "Fx_borde", "Fx_media")[c]),
                   ("Fx_media", "Fx_borde", "Fx_media")[c], rnd)
        for k in range(0, 28, 7):
            _destello(m, rnd, pts[k], R * 0.12, _c(el, "Fx_centro"), "Fx_centro")
    _bola1(m, (0, 0, 0), R * 0.98, "Fx_bruma", BLANCO, lados=24, pisos=14)


# ---------------------------------------------------------------------------- nieve
def _copo_fx(m, rnd, p, r, col, mat):
    """Copo de seis brazos (3 barras) girado al azar; desde r 0,045 con una V en cada brazo."""
    n = _dir(rnd)
    u = _perp(n, rnd)
    v = np.cross(n, u)
    p = np.asarray(p, float)
    for k in range(3):
        a = k * math.pi / 3
        d = u * math.cos(a) + v * math.sin(a)
        m.viga(p - d * r, p + d * r, r * 0.17, r * 0.08, col, punta=1.0, arriba=n, mat=mat)
    if r >= 0.045:
        for k in range(6):
            a = k * math.pi / 3
            d = u * math.cos(a) + v * math.sin(a)
            q = p + d * r * 0.58
            for s_ in (-1, 1):
                b = a + s_ * math.pi / 3
                m.viga(q, q + (u * math.cos(b) + v * math.sin(b)) * r * 0.32, r * 0.1, r * 0.07, col, punta=0.3,
                       arriba=n, mat=mat)


def _copos_en(m, rnd, el, puntos, r0, r1):
    for i, p in enumerate(puntos):
        capa = "Fx_centro" if i % 3 else "Fx_media"
        _copo_fx(m, rnd, p, rnd.uniform(r0, r1), _c(el, capa), capa)


def arco_nieve(m, rnd, el, L=3.0, r0=0.05, r1=0.24):
    _cono(m, "Fx_bruma", BLANCO, L, r0, r1, rnd=rnd)
    pts = []
    for i in range(22):
        z = L * rnd.uniform(0.04, 1.0) ** 0.8
        a = rnd.uniform(0, math.tau)
        r = (r0 + (r1 - r0) * z / L) * rnd.uniform(0, 1.05)
        pts.append(np.array([math.cos(a) * r, math.sin(a) * r, z]))
    _copos_en(m, rnd, el, pts, 0.03, 0.075)
    for i in range(4):                                         # hilos de viento que se enroscan
        a = rnd.uniform(0, math.tau)
        gira = rnd.choice((-1, 1)) * rnd.uniform(1.0, 1.8)
        f = rnd.uniform(0.5, 1.0)
        z0 = L * rnd.uniform(0, 0.3)
        lin = []
        for t in np.linspace(0, 1, 7):
            z = z0 + (L - z0) * t
            r = (r0 + (r1 - r0) * z / L) * f
            lin.append(np.array([math.cos(a + gira * t) * r, math.sin(a + gira * t) * r, z]))
        m.cuerno(lin, 0.016, 0.01, _c(el, "Fx_borde"), mat="Fx_borde", final=0.4)
    for i in range(16):
        z = L * rnd.uniform(0.05, 1.0)
        a = rnd.uniform(0, math.tau)
        r = (r0 + (r1 - r0) * z / L) * rnd.uniform(0, 1.2)
        _chispa(m, rnd, (math.cos(a) * r, math.sin(a) * r, z), rnd.uniform(0.012, 0.02), _c(el, "Fx_centro"), "Fx_centro")


def orbe_nieve(m, rnd, el, R=0.3):
    _bola1(m, (0, 0, 0), R * 0.3, "Fx_centro", _c(el, "Fx_centro"))
    _bola(m, (0, 0, 0), R * 0.85)
    _copos_en(m, rnd, el, [_dir(rnd) * R * rnd.uniform(0.35, 0.95) for _ in range(10)], R * 0.12, R * 0.24)
    for i in range(10):
        _chispa(m, rnd, _dir(rnd) * R * rnd.uniform(0.4, 1.1), R * 0.05, _c(el, "Fx_centro"), "Fx_centro")


def impacto_nieve(m, rnd, el, R=0.7, H=0.9):
    for k in range(4):
        a = rnd.uniform(0, math.tau)
        _bola(m, (math.cos(a) * R * 0.3, H * rnd.uniform(0.15, 0.35), math.sin(a) * R * 0.3), R * rnd.uniform(0.3, 0.45))
    pts = []
    for i in range(14):
        d = _dir(rnd, (0, 1.3, 0))
        pts.append(d * rnd.uniform(0.15, 1.0) * np.array([R, H, R]) + np.array([0, 0.05, 0]))
    _copos_en(m, rnd, el, pts, 0.04, 0.09)
    for i in range(14):
        d = _dir(rnd, (0, 1.0, 0))
        _chispa(m, rnd, d * rnd.uniform(0.1, 0.9) * R + np.array([0, 0.1, 0]), 0.018, _c(el, "Fx_centro"), "Fx_centro")


def onda_nieve(m, rnd, el, R=1.21, n=18):
    aro = _circulo(R, 48)
    for k in range(48):
        _tramo(m, aro[k], aro[(k + 1) % 48], 0.02, _c(el, "Fx_media"), "Fx_media", rnd)
    pts = _circulo(R, n)
    _copos_en(m, rnd, el, [p + np.array([0, rnd.uniform(0.04, 0.12), 0]) for p in pts], 0.035, 0.06)
    for k in range(n * 2):
        a = rnd.uniform(0, math.tau)
        r = R * rnd.uniform(0.92, 1.08)
        _chispa(m, rnd, (math.cos(a) * r, rnd.uniform(0.01, 0.08), math.sin(a) * r), 0.012, _c(el, "Fx_centro"), "Fx_centro")


def estela_nieve(m, rnd, el):
    for i in range(4):
        p = np.array([rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), -0.06 - 0.05 * i])
        _copo_fx(m, rnd, p, 0.02 + 0.005 * (3 - i), _c(el, "Fx_centro"), "Fx_centro")


def escudo_nieve(m, rnd, el, R=0.55):
    for c, (inc, gir) in enumerate(((90, 0), (30, 60), (-35, -50))):
        _copos_en(m, rnd, el, _gran_circulo(R, 10, inc, gir), R * 0.06, R * 0.11)
    for i in range(20):
        _chispa(m, rnd, _dir(rnd) * R * rnd.uniform(0.9, 1.1), R * 0.025, _c(el, "Fx_centro"), "Fx_centro")
    _bola1(m, (0, 0, 0), R * 0.98, "Fx_bruma", BLANCO, lados=24, pisos=14)


# ---------------------------------------------------------------------------- viento (grifo normal)
def _espiral(L, R0, R1, giros, a0, n=16, eje="z"):
    pts = []
    for t in np.linspace(0, 1, n):
        a = a0 + giros * math.tau * t
        r = R0 + (R1 - R0) * t
        pts.append(np.array([math.cos(a) * r, math.sin(a) * r, L * t]))
    return pts


def arco_viento(m, rnd, el, L=3.0):
    for k in range(4):
        pts = _espiral(L, 0.04, 0.22, rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1), rnd.uniform(0, math.tau))
        _cinta(m, pts, rnd.uniform(0.08, 0.14), "Fx_viento", BLANCO, lambda p: _u(np.array([p[0], p[1], 0]) + 1e-6))
    for i in range(6):
        z = L * rnd.uniform(0.2, 1.0)
        p = np.array([rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), z])
        _pluma(m, rnd, p, _dir(rnd, (0, 0, 1.5)), rnd.uniform(0.12, 0.2), PLUMA)


def orbe_viento(m, rnd, el, R=0.3):
    for c, (inc, gir) in enumerate(((90, 0), (30, 60), (-35, -50), (0, 90))):
        pts = _gran_circulo(R * rnd.uniform(0.6, 0.95), 18, inc, gir)
        _cinta(m, pts[:14], R * 0.35, "Fx_viento", BLANCO, lambda p: _u(p + 1e-6))
    for i in range(4):
        d = _dir(rnd)
        _pluma(m, rnd, d * R * 0.5, _perp(d, rnd), R * 0.5, PLUMA)


def impacto_viento(m, rnd, el, R=0.7, H=0.9):
    for k in range(5):
        a = rnd.uniform(0, math.tau)
        r = R * rnd.uniform(0.1, 0.6)
        _bola1(m, (math.cos(a) * r, H * rnd.uniform(0.15, 0.4), math.sin(a) * r), R * rnd.uniform(0.28, 0.42),
               "Fx_polvo", BLANCO)
    for i in range(5):
        d = _dir(rnd, (0, 1.2, 0))
        _pluma(m, rnd, d * R * rnd.uniform(0.3, 0.8) + np.array([0, 0.2, 0]), _perp(d, rnd), rnd.uniform(0.12, 0.18), PLUMA)


def _elipsoide(m, c, radios, mat, col, lados=10, pisos=6):
    c = np.asarray(c, float)
    rx, ry, rz = radios
    filas = []
    for k in range(pisos + 1):
        th = math.pi * k / pisos
        filas.append([c + np.array([rx * math.sin(th) * math.cos(math.tau * j / lados), ry * math.cos(th),
                                    rz * math.sin(th) * math.sin(math.tau * j / lados)]) for j in range(lados)])
    _caras_suaves(m, mat, col, filas, lambda p: c)


def onda_viento(m, rnd, el, R=1.21, n=44):
    for k in range(n):
        a = math.tau * (k + rnd.uniform(-0.3, 0.3)) / n
        r = R * rnd.uniform(0.96, 1.04)
        _elipsoide(m, (math.cos(a) * r, 0.05, math.sin(a) * r), (rnd.uniform(0.1, 0.15), rnd.uniform(0.08, 0.14),
                   rnd.uniform(0.1, 0.15)), "Fx_polvo", BLANCO)
    pts = _circulo(R * 0.98, 40)
    _cinta(m, pts + [pts[0]], 0.08, "Fx_viento", BLANCO, lambda p: np.array([0, 1.0, 0]))


def estela_viento(m, rnd, el):
    m.viga(np.array([0, 0, -0.05]), np.array([0, 0, -0.26]), 0.03, 0.004, BLANCO, punta=0.0, mat="Fx_viento")


def escudo_viento(m, rnd, el, R=0.55):
    for c, (inc, gir) in enumerate(((90, 0), (30, 60), (-35, -50), (60, -20))):
        pts = _gran_circulo(R * rnd.uniform(0.85, 1.0), 26, inc, gir)
        _cinta(m, pts[:20], R * 0.12, "Fx_viento", BLANCO, lambda p: _u(p + 1e-6))
    for i in range(8):
        d = _dir(rnd)
        _pluma(m, rnd, d * R * 0.95, _perp(d, rnd), R * 0.25, PLUMA)


def _bola(m, c, r, capas=3):
    for k in range(capas):
        _bola1(m, c, r * (1 - 0.28 * k), "Fx_bruma", BLANCO)


HACER = {   # tipo: (arco, orbe, impacto, onda, estela de la pluma, escudo)
    "llama": (arco_llama, orbe_llama, impacto_llama, onda_llama, estela_llama, escudo_llama),
    "luz": (arco_luz, orbe_luz, impacto_luz, onda_luz, estela_luz, escudo_luz),
    "nieve": (arco_nieve, orbe_nieve, impacto_nieve, onda_nieve, estela_nieve, escudo_nieve),
    "viento": (arco_viento, orbe_viento, impacto_viento, onda_viento, estela_viento, escudo_viento),
}
SEMILLAS = {"normal": 3, "luz": 7, "fuego": 11, "oscuridad": 11, "hielo": 53, "tierra": 37}   # oscuridad = forma del fuego


# ---------------------------------------------------------------------------- materiales y aplicar
def materiales(g, el):
    c = FX[el]
    idx = {}

    def nuevo(nombre, d):
        g["materials"].append(dict(d, name=nombre))
        idx[nombre] = len(g["materials"]) - 1

    for nombre, clave in (("Fx_centro", "centro"), ("Fx_media", "media"), ("Fx_borde", "borde")):
        if clave in c:
            col, fuerza = c[clave]
            lin = list(_lin(col))
            nuevo(nombre, {"doubleSided": True, "emissiveFactor": lin,
                           "pbrMetallicRoughness": {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.5},
                           "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": fuerza}}})
    for nombre in ("bruma", "viento", "polvo"):
        if nombre in c:
            col, alfa = c[nombre]
            nuevo("Fx_" + nombre, {"doubleSided": True, "alphaMode": "BLEND",
                                   "pbrMetallicRoughness": {"baseColorFactor": list(_lin(col)) + [alfa], "metallicFactor": 0,
                                                            "roughnessFactor": 1},
                                   "extensions": {"KHR_materials_unlit": {}}})
    for nombre in ("roca", "pluma"):
        if c.get(nombre):
            nuevo("Fx_" + nombre, {"doubleSided": True,     # el color va por vértice
                                   "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0,
                                                            "roughnessFactor": 0.8}})
    ext = g.setdefault("extensionsUsed", [])
    for e in ("KHR_materials_emissive_strength", "KHR_materials_unlit"):
        if e not in ext:
            ext.append(e)
    return idx


def aplicar(g, datos, el):
    idx = materiales(g, el)
    arco, orbe, impacto, onda, estela, escudo = HACER[FX[el]["tipo"]]
    semilla = SEMILLAS[el]
    obs = next(i for i, m in enumerate(g["materials"]) if m["name"] == "Obsidiana")
    piezas = [("Arco%d" % k, arco) for k in range(3)] + [("Orbe%d" % k, orbe) for k in range(3)] + \
             [("Impacto%d" % k, impacto) for k in range(3)] + [("Onda", onda), ("Escudo", escudo)] + \
             [("Aguja%d" % k, estela) for k in range(5)]
    for k, (nm, fn) in enumerate(piezas):
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        fn(mo, random.Random(semilla * 100 + k), el)
        # se quedan los escombros de los impactos y la pluma de las agujas (en Obsidiana, ya recoloreados)
        malla["primitives"] = [p for p in malla["primitives"] if p.get("material") == obs]
        dl.agregar_geometria(g, datos, malla, mo, idx)
