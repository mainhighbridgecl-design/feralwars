"""León del Alba en el estilo de BLOQUES (el del Dragón del Trueno): prueba para comparar.

Armadura blanca de placas, cuerpo azul real, oro en la melena, las garras y los ribetes, y la luz del sol que brilla
sola (ojos, gema de la frente, núcleo del pecho, rayos del sol de la espalda, llama de la cola y el rugido de luz).
Piezas rígidas con sus animaciones grabadas dentro del .glb, como el dragón.

Uso: python3 herramientas/leon_bloques.py  ->  arte3d/pruebas/leon_bloques/Leon_del_Alba.glb
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloques_3d import Modelo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BLANCO = (238, 240, 248)
BLANCO_S = (198, 204, 224)       # placas en segundo plano
PERLA = (220, 224, 238)
AZUL = (34, 50, 124)
AZUL_O = (18, 26, 74)
AZUL_N = (8, 12, 38)             # cuencas y boca
ORO = (255, 202, 58)
ORO_O = (222, 140, 26)
ORO_C = (255, 232, 130)
BRONCE = (170, 98, 26)


def leon():
    m = Modelo("Leon_del_Alba", escala=1 / 24)
    m.luz("Sol", (255, 206, 84), 5.0)
    m.luz("Alba", (255, 250, 228), 7.0)

    # ================================================================== tórax y cuerpo
    m.pieza("Torax", (0, 50, 6))
    m.bloque((0, 48, -6), (20, 19, 62), AZUL, ahusa=(0.92, 0.96))                        # núcleo
    m.bloque((0, 45, 23), (22, 24, 16), AZUL)                                            # pecho
    m.bloque((0, 40, -6), (16, 6, 40), AZUL_O)                                           # panza
    # peto blanco con ribete de oro y el núcleo del sol
    m.bloque((0, 43, 31.5), (22, 24, 5), BLANCO, rot=(-8, 0, 0), ahusa=(0.78, 1.0))
    m.bloque((0, 31.4, 33.2), (14, 2, 4.4), ORO, rot=(-8, 0, 0))
    for sx in (-1, 1):
        m.viga((sx * 10.6, 54, 32.4), (sx * 7.2, 32, 34.8), 1.8, 4.6, ORO)
    m.bloque((0, 43, 34.6), (10, 10, 1.6), ORO_O, rot=(-8, 0, 45))
    m.bloque((0, 43, 35.4), (6, 6, 1.6), (255, 220, 100), rot=(-8, 0, 45), mat="Sol")
    # placas del lomo, superpuestas, con crestas de oro (como las púas del dragón)
    for i in range(6):
        z = 24 - i * 10.5
        y = 58.6 + 0.6 * math.sin(i * 0.9)
        m.bloque((0, y, z), (24 - i * 0.6, 4.6, 12), BLANCO if i % 2 == 0 else PERLA, rot=(-7, 0, 0), ahusa=(0.84, 0.86))
        for sx in (-1, 1):
            m.bloque((sx * (11.6 - i * 0.3), y - 3.2, z), (1.6, 4, 11), ORO_O, rot=(-7, 0, 0))
        m.viga((0, y + 2, z + 3), (0, y + 7.5 - i * 0.4, z - 3), 3.4, 2.2, ORO, punta=0.15)
    # placas de los flancos con un rombo de luz
    for sx in (-1, 1):
        for z, alto in ((8, 15), (-14, 13)):
            m.bloque((sx * 10.6, 49, z), (2.4, alto, 18), BLANCO_S, ahusa=(1, 0.86))
            m.bloque((sx * 11.9, 49, z), (0.8, alto - 3, 1.6), ORO)
        # anca blanca con el sol de luz
        m.bloque((sx * 11.6, 49, -32), (4, 20, 22), BLANCO, rot=(0, 0, sx * -4), ahusa=(1, 0.82))
        m.bloque((sx * 13.8, 49, -32), (1.6, 9, 9), ORO_O, rot=(45, 0, 0))
        m.bloque((sx * 14.5, 49, -32), (1.2, 5.4, 5.4), (255, 220, 100), rot=(45, 0, 0), mat="Sol")

    # ================================================================== cuello, cabeza y mandíbula
    m.pieza("Cuello", (0, 56, 26), padre="Torax")
    m.viga((0, 52, 22), (0, 70, 38), 15, 15, AZUL, punta=0.85)
    m.bloque((0, 64, 36), (14, 8, 10), BLANCO_S, rot=(-40, 0, 0))

    m.pieza("Cabeza", (0, 74, 40), padre="Cuello")
    m.bloque((0, 76, 40), (18, 14, 16), BLANCO, ahusa=(0.82, 0.9))                       # cráneo
    m.bloque((0, 70.5, 50.5), (13, 8, 12), BLANCO, ahusa=(0.84, 0.86))                   # hocico
    m.bloque((0, 75.6, 50), (7, 5, 11), BLANCO, ahusa=(0.8, 1.0))                        # puente de la nariz
    m.bloque((0, 74.4, 56.4), (6.4, 3, 2.4), ORO_O, ahusa=(0.6, 1.0))                    # nariz
    m.bloque((0, 67.6, 55.2), (11, 2.4, 3), PERLA)                                       # labio de arriba
    for sx in (-1, 1):
        # cuenca oscura y ojo de luz rasgado (más bajo hacia la nariz: mirada fiera)
        m.bloque((sx * 5.2, 77, 47.8), (7, 3.4, 1.4), AZUL_N, rot=(0, sx * 14, sx * 12))
        m.bloque((sx * 5.2, 77, 48.5), (5, 1.6, 1.0), (255, 248, 220), rot=(0, sx * 14, sx * 12), mat="Alba")
        # ceño en cuña que baja hacia el centro
        m.bloque((sx * 5.4, 80.2, 47.0), (8.4, 2.8, 4.4), BLANCO_S, rot=(0, sx * 14, sx * 16))
        # pómulos: placas que se abren hacia atrás, como las del dragón
        m.viga((sx * 7.4, 72, 49), (sx * 13.5, 69, 36), 6.5, 3.0, BLANCO_S, punta=0.35)
        m.viga((sx * 8.0, 75.5, 45), (sx * 13.0, 76, 35), 3.6, 2.4, ORO, punta=0.2)
        # orejas
        m.viga((sx * 7, 82, 38), (sx * 9.6, 89, 35.5), 4.6, 2.2, BLANCO, punta=0.3)
        m.viga((sx * 7, 82.4, 38.8), (sx * 9.2, 87.4, 36.6), 2.4, 1.0, AZUL_O, punta=0.3)
        # colmillos de arriba
        m.viga((sx * 3.2, 67, 56), (sx * 3.2, 63.4, 56.4), 1.6, 1.6, ORO_C, punta=0.15)
        # bigotes de luz
        for k in range(2):
            m.viga((sx * 6.2, 70 - k * 1.6, 55), (sx * 15, 71 - k * 3.4, 52.5), 0.7, 0.7, (255, 240, 200), punta=0.4, mat="Alba")
    # diadema del sol: una banda de oro y cinco rayos sobre la frente, con la gema del alba
    m.bloque((0, 82.4, 44.5), (16, 2.2, 3.4), ORO, rot=(-12, 0, 0))
    for k in range(5):
        a = math.radians(-50 + k * 25)
        b = (math.sin(a) * 7, 83.4, 44 - abs(math.sin(a)) * 2)
        m.viga(b, (math.sin(a) * 11, 90 - abs(k - 2) * 1.6, 40 - abs(math.sin(a)) * 3), 2.4, 1.6, ORO_C if k == 2 else ORO, punta=0.15)
    m.bloque((0, 84.2, 46.0), (4.6, 4.6, 1.6), ORO_O, rot=(-12, 0, 45))
    m.bloque((0, 84.2, 46.8), (2.8, 2.8, 1.4), (255, 250, 230), rot=(-12, 0, 45), mat="Alba")

    m.pieza("Mandibula", (0, 68, 44), padre="Cabeza")
    m.bloque((0, 65.2, 50.2), (11, 3.6, 12), BLANCO, ahusa=(1, 1), base=(0.8, 0.86))
    m.bloque((0, 66.9, 50.6), (8, 1.0, 9), AZUL_N)
    for sx in (-1, 1):
        m.viga((sx * 2.8, 66, 55), (sx * 2.8, 69, 55.4), 1.4, 1.4, ORO_C, punta=0.15)

    m.pieza("Fulgor", (0, 67.5, 52), padre="Cabeza")                                     # luz dentro de la boca
    m.bloque((0, 67.5, 52), (6.4, 1.6, 7), (255, 236, 160), mat="Sol")

    m.pieza("Rayo_solar", (0, 67.5, 57), padre="Cabeza")                                 # el rugido de luz
    m.viga((0, 67.5, 57), (0, 67.5, 130), 9, 9, (255, 236, 150), punta=2.4, mat="Sol")
    m.viga((0, 67.5, 57), (0, 67.5, 130), 4, 4, (255, 255, 240), punta=2.0, mat="Alba")
    for k in range(6):                                                                    # anillos que avanzan
        z = 66 + k * 11
        r = 6 + k * 1.6
        for j in range(8):
            a = math.tau * j / 8
            m.bloque((math.cos(a) * r, 67.5 + math.sin(a) * r, z), (r * 0.8, 1.2, 1.2), (255, 220, 110),
                     rot=(0, 0, math.degrees(a) + 90), mat="Sol")

    # ================================================================== melena de hojas de oro y el sol de la espalda
    MC = (0, 72, 34)
    m.pieza("Melena", MC, padre="Cuello")
    capas = ((10, 7, 21, 10.5, 3.4, ORO_O, 0, -4), (12, 9, 26, 9.0, 2.8, ORO, -3, -7), (14, 11, 30, 7.2, 2.2, ORO_C, -6, -10))
    for c, (n, r0, r1, ancho, grosor, col, z0, dz) in enumerate(capas):
        for i in range(n):
            a = math.tau * (i + 0.5 * c) / n + math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            k = 0.72 if sa < -0.35 else 1.0                     # abajo, sobre el pecho, más corta
            a0 = (MC[0] + ca * r0, MC[1] + sa * r0, MC[2] + z0)
            a1 = (MC[0] + ca * r1 * k, MC[1] + sa * r1 * k - (3 if sa < -0.35 else 0), MC[2] + z0 + dz)
            m.viga(a0, a1, ancho, grosor, col, punta=0.42, arriba=(0, 0, 1))
            if c == 2 and sa > -0.35:                           # puntas que brillan
                p = (MC[0] + ca * (r1 + 4), MC[1] + sa * (r1 + 4), MC[2] + z0 + dz - 1.2)
                m.viga(a1, p, ancho * 0.25, grosor, (255, 236, 150), punta=0.1, arriba=(0, 0, 1), mat="Sol")

    SC = (0, 72, 22)
    m.pieza("Sol", SC, padre="Cuello")
    n = 40
    for i in range(n):                                                                    # aro de oro en segmentos
        a = math.tau * i / n
        r = 33
        m.bloque((math.cos(a) * r, SC[1] + math.sin(a) * r, SC[2]), (r * math.tau / n + 0.4, 2.6, 2.2),
                 ORO if i % 2 else ORO_O, rot=(0, 0, math.degrees(a) + 90))
    for i in range(32):
        a = math.tau * i / 32 + math.pi / 2
        if math.sin(a) < -0.42:
            continue
        largo = 13 if i % 2 == 0 else 7
        b = (math.cos(a) * 35, SC[1] + math.sin(a) * 35, SC[2])
        p = (math.cos(a) * (35 + largo), SC[1] + math.sin(a) * (35 + largo), SC[2])
        m.viga(b, p, 3.4 if i % 2 == 0 else 2.4, 1.6, (255, 226, 120), punta=0.1, arriba=(0, 0, 1), mat="Sol")

    # ================================================================== patas
    def zarpa(x, y, z):
        m.bloque((x, y + 2.4, z), (11, 5.4, 12), BLANCO, ahusa=(0.86, 0.78))
        for k, dx in enumerate((-3.6, -1.2, 1.2, 3.6)):
            m.bloque((x + dx, y + 1.6, z + 6.6), (2.5, 3.4, 3.8), PERLA)
            m.viga((x + dx, y + 2.2, z + 8.2), (x + dx * 1.05, y - 1.4, z + 10.6), 2.0, 2.0, ORO, punta=0.1)
        m.bloque((x, y + 2.4, z - 6.6), (5, 3.4, 2.4), PERLA)

    for sx in (-1, 1):
        L = "D" if sx > 0 else "I"
        # delanteras
        m.pieza("Brazo_Delantera_" + L, (sx * 12, 52, 22), padre="Torax")
        m.viga((sx * 12, 54, 22), (sx * 12, 34, 18), 9, 10.5, AZUL, punta=0.85)
        m.bloque((sx * 13.4, 54, 22), (7, 13, 15), BLANCO, rot=(0, 0, sx * 12), ahusa=(0.7, 0.86))       # hombrera
        m.bloque((sx * 15.8, 54, 22), (1.2, 7, 7), ORO_O, rot=(45, 0, 0))
        m.bloque((sx * 16.3, 54, 22), (1.0, 4, 4), (255, 220, 100), rot=(45, 0, 0), mat="Sol")
        m.pieza("Codo_Delantera_" + L, (sx * 12, 34, 18), padre="Brazo_Delantera_" + L)
        m.viga((sx * 12, 35, 18), (sx * 12, 13, 22), 8, 8.4, AZUL, punta=0.86)
        m.bloque((sx * 12, 24, 23.2), (8.4, 16, 3.2), BLANCO, ahusa=(0.84, 1))                          # canillera
        m.bloque((sx * 12, 16.2, 21.6), (9.8, 3, 9.8), ORO)                                             # brazalete
        m.pieza("Muneca_Delantera_" + L, (sx * 12, 13, 22), padre="Codo_Delantera_" + L)
        m.viga((sx * 12, 14, 22), (sx * 12, 6, 24), 7, 7, AZUL_O, punta=0.95)
        m.pieza("Garra_Delantera_" + L, (sx * 12, 6, 24), padre="Muneca_Delantera_" + L)
        zarpa(sx * 12, 0.4, 26)
        # traseras
        m.pieza("Brazo_Trasera_" + L, (sx * 12, 48, -30), padre="Torax")
        m.viga((sx * 12, 50, -30), (sx * 12, 28, -22), 10, 13, AZUL, punta=0.8)
        m.pieza("Codo_Trasera_" + L, (sx * 12, 28, -22), padre="Brazo_Trasera_" + L)
        m.viga((sx * 12, 29, -22), (sx * 12, 15, -38), 7.4, 7.4, AZUL, punta=0.86)
        m.bloque((sx * 12, 22, -30.6), (8, 12, 3), BLANCO, rot=(-48, 0, 0))
        m.pieza("Muneca_Trasera_" + L, (sx * 12, 15, -38), padre="Codo_Trasera_" + L)
        m.viga((sx * 12, 16, -38), (sx * 12, 6, -33), 6.6, 6.6, AZUL_O, punta=0.95)
        m.bloque((sx * 12, 11, -35.8), (8, 2.4, 8), ORO, rot=(-25, 0, 0))
        m.pieza("Garra_Trasera_" + L, (sx * 12, 6, -33), padre="Muneca_Trasera_" + L)
        zarpa(sx * 12, 0.4, -31)

    # ================================================================== cola con la llama del sol
    pts = [(0, 51, -37), (0, 47, -47), (0, 41, -56), (0, 37, -65), (0, 37, -74), (0, 41, -82), (0, 48, -87)]
    padre = "Torax"
    for i in range(6):
        nm = "Cola_%02d" % i
        m.pieza(nm, pts[i], padre=padre)
        g = 7.0 - i * 0.8
        m.viga(pts[i], pts[i + 1], g, g, AZUL if i % 2 == 0 else AZUL_O, punta=0.88)
        mid = tuple((pts[i][j] + pts[i + 1][j]) / 2 for j in range(3))
        m.viga((mid[0], mid[1] + g * 0.45, mid[2]), (mid[0], mid[1] + g * 0.45 + 3.2 - i * 0.3, mid[2] - 3), 2.6, 1.6,
               ORO if i % 2 == 0 else BLANCO, punta=0.15)
        padre = nm
    m.pieza("Llama", pts[6], padre="Cola_05")
    t = pts[6]
    m.bloque((t[0], t[1] + 1, t[2]), (5.6, 4, 5.6), ORO)
    for k in range(7):
        a = math.tau * k / 7
        m.viga((t[0] + math.cos(a) * 1.8, t[1] + 2.5, t[2] + math.sin(a) * 1.8),
               (t[0] + math.cos(a) * 4.5, t[1] + 12 + (k % 3) * 2.5, t[2] + math.sin(a) * 4.5 - 2.5), 2.8, 1.6,
               (255, 224, 120), punta=0.1, mat="Sol")
    m.viga((t[0], t[1] + 2, t[2]), (t[0], t[1] + 15, t[2] - 2), 2.4, 2.4, (255, 252, 236), punta=0.1, mat="Alba")
    return m


# ====================================================================== animaciones
def _s(x):
    return math.sin(x)


def _env(t, a, b):
    """0 antes de a, sube a 1 en el medio y baja a 0 en b (suave)."""
    if t <= a or t >= b:
        return 0.0
    u = (t - a) / (b - a)
    return math.sin(math.pi * u)


def _rampa(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def base(t, pulso=1.0):
    """Lo que siempre está vivo: rayo apagado, fulgor y llama que laten, sol que respira, cola que ondula."""
    w = math.tau * t
    d = {"Rayo_solar": ((0, 0, 0), (0, 0, 0), (0.001, 0.001, 0.001)),
         "Fulgor": ((0, 0, 0), (0, 0, 0), 1 + 0.12 * _s(w * 2.5)),
         "Llama": ((0, 6 * _s(w * 1.7), 4 * _s(w * 3.1)), (0, 0, 0), (1 + 0.08 * _s(w * 4), 1 + 0.14 * _s(w * 3.3), 1 + 0.08 * _s(w * 4))),
         "Sol": ((0, 0, 1.5 * _s(w * 0.5)), (0, 0, 0), 1 + 0.03 * _s(w) * pulso)}
    return d


def idle(T):
    def f(t):
        w = math.tau * t / T
        d = base(t)
        d["Torax"] = ((0, 0, 0), (0, 0.5 * _s(w), 0), (1, 1 + 0.018 * _s(w), 1 + 0.01 * _s(w)))
        d["Cuello"] = ((2 * _s(w + 0.6), 0, 0),)
        d["Cabeza"] = ((-2 * _s(w + 1.2), 9 * _s(w * 0.5 + 0.4) if False else 7 * _s(w), 1.5 * _s(w * 2)),)
        d["Mandibula"] = ((3 + 2 * _s(w * 2), 0, 0),)
        d["Melena"] = ((0, 0, 2 * _s(w)), (0, 0, 0), 1 + 0.025 * _s(w + 0.5))
        for i in range(6):
            d["Cola_%02d" % i] = ((4 * _s(w * 2 - i * 0.7), 9 * _s(w - i * 0.6), 0),)
        return d
    return f


def andar(T, amp=22.0, salto=0.8):
    def f(t):
        w = math.tau * t / T
        d = base(t)
        d["Torax"] = ((0, 0, 1.2 * _s(w)), (0, salto * math.cos(2 * w), 0))
        d["Cuello"] = ((-3 * math.cos(2 * w), 0, 0),)
        d["Cabeza"] = ((2.5 * math.cos(2 * w), 3 * _s(w), 0),)
        d["Melena"] = ((0, 0, -3 * _s(w)), (0, 0, 0), 1 + 0.03 * math.cos(2 * w))
        d["Mandibula"] = ((4, 0, 0),)
        for L, fd, ft in (("D", 0.0, math.pi), ("I", math.pi, 0.0)):
            fa = w + fd
            d["Brazo_Delantera_" + L] = ((-amp * _s(fa), 0, 0),)
            d["Codo_Delantera_" + L] = ((34 * max(0.0, math.cos(fa)) ** 1.5, 0, 0),)
            d["Muneca_Delantera_" + L] = ((-12 * max(0.0, math.cos(fa)), 0, 0),)
            d["Garra_Delantera_" + L] = ((30 * max(0.0, math.cos(fa)) - 8 * max(0.0, -math.cos(fa)) * max(0.0, _s(fa)), 0, 0),)
            fb = w + ft
            d["Brazo_Trasera_" + L] = ((-amp * 0.9 * _s(fb), 0, 0),)
            d["Codo_Trasera_" + L] = ((-26 * max(0.0, math.cos(fb)) ** 1.5, 0, 0),)
            d["Muneca_Trasera_" + L] = ((30 * max(0.0, math.cos(fb)), 0, 0),)
            d["Garra_Trasera_" + L] = ((14 * max(0.0, math.cos(fb)), 0, 0),)
        for i in range(6):
            d["Cola_%02d" % i] = ((6 + 3 * _s(w * 2 - i * 0.6), 10 * _s(w - i * 0.5), 0),)
        return d
    return f


def zarpazo(T):
    def f(t):
        u = t / T
        alza = _rampa(u, 0.05, 0.42) * (1 - _rampa(u, 0.5, 0.62))           # sube y se queda arriba
        golpe = _rampa(u, 0.5, 0.62) * (1 - _rampa(u, 0.7, 1.0))             # baja con fuerza
        d = base(t)
        d["Torax"] = ((-8 * alza + 6 * golpe, 0, -4 * alza), (0, 2.5 * alza - 1.5 * golpe, -2 * alza + 3 * golpe))
        d["Cuello"] = ((-6 * alza + 8 * golpe, 0, 0),)
        d["Cabeza"] = ((-6 * alza + 4 * golpe, -6 * alza, 0),)
        d["Mandibula"] = ((5 + 18 * golpe, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 + 0.08 * golpe)
        d["Brazo_Delantera_D"] = ((-95 * alza - 10 * golpe, 0, 8 * alza),)
        d["Codo_Delantera_D"] = ((50 * alza - 20 * golpe, 0, 0),)
        d["Muneca_Delantera_D"] = ((-30 * alza + 10 * golpe, 0, 0),)
        d["Garra_Delantera_D"] = ((-35 * alza - 20 * golpe, 0, 0),)
        d["Brazo_Delantera_I"] = ((8 * alza, 0, 0),)
        d["Brazo_Trasera_D"] = ((10 * alza, 0, 0),)
        d["Brazo_Trasera_I"] = ((10 * alza, 0, 0),)
        d["Codo_Trasera_D"] = ((-10 * alza, 0, 0),)
        d["Codo_Trasera_I"] = ((-10 * alza, 0, 0),)
        for i in range(6):
            d["Cola_%02d" % i] = ((-8 * alza, 14 * golpe * _s(u * 9 - i * 0.6), 0),)
        return d
    return f


def rugido(T):
    def f(t):
        u = t / T
        carga = _rampa(u, 0.0, 0.32) * (1 - _rampa(u, 0.34, 0.42))
        sale = _rampa(u, 0.34, 0.42) * (1 - _rampa(u, 0.78, 0.95))
        d = base(t, pulso=0)
        temblor = 0.7 * _s(t * 90) * sale
        d["Torax"] = ((-10 * carga + 4 * sale, 0, 0), (0, 1.5 * carga, -4 * carga + 3 * sale + temblor))
        d["Cuello"] = ((-16 * carga + 12 * sale, 0, 0),)
        d["Cabeza"] = ((-14 * carga + 6 * sale, 0, 0),)
        d["Mandibula"] = ((8 * carga + 34 * sale, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 + 0.1 * carga + 0.18 * sale)
        d["Sol"] = ((0, 0, 0), (0, 0, 0), 1 + 0.12 * carga + 0.22 * sale)
        d["Fulgor"] = ((0, 0, 0), (0, 0, 0), 1 + 1.4 * carga + 0.8 * sale)
        largo = max(0.001, sale)
        d["Rayo_solar"] = ((0, 0, 0), (0, 0, 0), (max(0.001, sale * (1 + 0.1 * _s(t * 70))),
                                                   max(0.001, sale * (1 + 0.1 * _s(t * 70))), largo))
        for L in ("D", "I"):
            d["Brazo_Delantera_" + L] = ((-10 * carga + 6 * sale, 0, 0),)
            d["Codo_Delantera_" + L] = ((8 * carga, 0, 0),)
            d["Brazo_Trasera_" + L] = ((8 * carga - 4 * sale, 0, 0),)
            d["Codo_Trasera_" + L] = ((-12 * carga, 0, 0),)
        for i in range(6):
            d["Cola_%02d" % i] = ((-10 * carga - 6 * sale, 5 * _s(t * 20 - i), 0),)
        return d
    return f


def muerte(T):
    def f(t):
        u = t / T
        cae = _rampa(u, 0.12, 0.62)
        lado = _rampa(u, 0.4, 0.8)
        apaga = _rampa(u, 0.5, 1.0)
        d = base(t)
        d["Torax"] = ((6 * _env(u, 0, 0.2), 0, 62 * lado), (2 * lado, -24 * cae - 4 * lado, 0))
        d["Cuello"] = ((-10 * _env(u, 0, 0.25) + 20 * cae, 0, 0),)
        d["Cabeza"] = ((-20 * _env(u, 0, 0.25) + 14 * cae, 0, -10 * lado),)
        d["Mandibula"] = ((30 * _env(u, 0, 0.3) + 12 * cae, 0, 0),)
        d["Melena"] = ((0, 0, 0), (0, 0, 0), 1 - 0.1 * apaga)
        d["Sol"] = ((0, 0, 40 * apaga), (0, 0, 0), max(0.001, 1 - apaga))
        d["Fulgor"] = ((0, 0, 0), (0, 0, 0), max(0.001, 1 - apaga))
        d["Llama"] = ((0, 0, 0), (0, 0, 0), max(0.001, 1 - apaga))
        for L, s in (("D", 1), ("I", -1)):
            d["Brazo_Delantera_" + L] = ((-50 * cae, 0, s * 20 * lado),)
            d["Codo_Delantera_" + L] = ((90 * cae, 0, 0),)
            d["Garra_Delantera_" + L] = ((-40 * cae, 0, 0),)
            d["Brazo_Trasera_" + L] = ((-40 * cae, 0, s * 20 * lado),)
            d["Codo_Trasera_" + L] = ((-50 * cae, 0, 0),)
            d["Muneca_Trasera_" + L] = ((70 * cae, 0, 0),)
        for i in range(6):
            d["Cola_%02d" % i] = ((10 * cae, 10 * lado, 0),)
        return d
    return f


ANIMS = [("Idle_loop", 3.2, idle), ("Caminar_loop", 1.12, lambda T: andar(T, 22, 0.8)),
         ("Correr_loop", 0.66, lambda T: andar(T, 38, 2.2)), ("Zarpazo_D", 0.78, zarpazo),
         ("Rugido", 1.83, rugido), ("Muerte", 2.5, muerte)]


def main():
    m = leon()
    for nombre, dur, fab in ANIMS:
        m.animacion(nombre, dur, fab(dur))
    carpeta = os.path.join(RAIZ, "arte3d", "pruebas", "leon_bloques")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, "Leon_del_Alba.glb")
    caras = m.escribir(ruta)
    print("ok", ruta, "triángulos:", caras, "piezas:", len(m.orden), "animaciones:", len(m.anims))


if __name__ == "__main__":
    main()
