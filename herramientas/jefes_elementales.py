"""Jefes elementales: SOLO DISEÑO para aprobar (todavía no hay modelos 3D en el juego).

Uno por elemento del juego (juego3d/combate/elementos.gd): Fuego, Agua, Hielo, Tierra, Naturaleza, Eléctrico,
Luz y Oscuridad. Todos animales (como el resto de los monstruos), en el mismo estilo vóxel y escala que los
personajes (herramientas/voxel_base.py). El frente mira a +Z.

Uso: python3 herramientas/jefes_elementales.py
Escribe referencias/jefes_elementales/<n>_<elemento>.png (lámina por jefe) y 0_todos.png.
"""
import importlib.util, io, contextlib, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]
_s = importlib.util.spec_from_file_location("md", os.path.join(AQUI, "monstruos_diseno.py"))
md = importlib.util.module_from_spec(_s)
with contextlib.redirect_stdout(io.StringIO()):
    _s.loader.exec_module(md)
vx = md.vx
WHITE, BLACK = (250, 250, 250), (22, 18, 22)


# ----------------------------------------------------------------------------- herramientas de modelado
def h(x, y, z, s=0):
    """Ruido fijo 0..1 por vóxel (sirve para manchas, grietas y vetas)."""
    n = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (s * 2654435761)
    return ((n * 2654435761) & 0xFFFFFFFF) / 0xFFFFFFFF


def bola(m, cx, cy, cz, rx, ry, rz, fn, solo_si=None):
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if d <= 1 and (solo_si is None or solo_si(x, y, z)):
                    m.v[(x, y, z)] = fn(x, y, z) if callable(fn) else fn


def tubo(m, puntos, radios, fn, paso=0.5):
    """Tubo por una línea quebrada, con el radio interpolado entre puntos."""
    for i in range(len(puntos) - 1):
        a, b = puntos[i], puntos[i + 1]
        ra, rb = radios[i], radios[i + 1]
        largo = math.dist(a, b)
        n = max(1, int(largo / paso))
        for k in range(n + 1):
            t = k / n
            c = [a[j] + (b[j] - a[j]) * t for j in range(3)]
            r = ra + (rb - ra) * t
            bola(m, c[0], c[1], c[2], max(r, 0.6), max(r, 0.6), max(r, 0.6), fn)


def curva(p0, p1, p2, n=12):
    """Puntos de una curva cuadrática de Bézier."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple((1 - t) ** 2 * p0[j] + 2 * (1 - t) * t * p1[j] + t * t * p2[j] for j in range(3)))
    return out


def cono(m, base, punta, r0, fn, r1=0.5):
    tubo(m, [base, punta], [r0, r1], fn, paso=0.4)


def mezcla(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def degradado(cols, t):
    t = max(0.0, min(0.999, t)) * (len(cols) - 1)
    i = int(t)
    return mezcla(cols[i], cols[i + 1], t - i)


def ojo_brillante(m, x, y, z, col, alto=2, ancho=2):
    m.box(x, y, z, ancho, alto, 1, col)
    m.put(x, y + alto - 1, z, (255, 255, 250))


# ============================================================================= 1. FUEGO · Tigre de Magma
def tigre_magma():
    m = vx.Model()
    BAS, BAS2, BAS3 = (48, 34, 34), (66, 44, 40), (34, 24, 26)
    LAVA = [(255, 250, 200), (255, 214, 70), (255, 140, 30), (230, 60, 24)]
    LLAMA = [(255, 252, 220), (255, 226, 90), (255, 150, 40), (220, 56, 30), (150, 24, 24)]

    def piel(x, y, z):
        # rayas de tigre hechas de lava: bandas que cruzan el lomo, con algo de ruido
        f = math.sin(z * 0.55 + math.sin(y * 0.4) * 1.3 + h(x // 2, y // 3, 0) * 1.2)
        if f > 0.72 and y > 18:
            return degradado(LAVA, 1.0 - (f - 0.72) / 0.28)
        k = h(x, y, z)
        return BAS2 if k < 0.25 else (BAS3 if k > 0.85 else BAS)

    # cuerpo largo y bajo (al acecho), patas gruesas
    bola(m, 0, 24, 0, 11, 9, 21, piel)
    bola(m, 0, 27, 14, 12, 10, 10, piel)                       # pecho
    bola(m, 0, 25, -14, 10.5, 9, 9, piel)                      # cadera
    for sx in (-1, 1):
        for zz, alto in ((15, 0), (-15, 0)):
            tubo(m, [(sx * 8, 26, zz), (sx * 9, 14, zz + 3), (sx * 9, 4, zz + 4)], [5.5, 4.5, 4], piel)
            bola(m, sx * 9, 2.5, zz + 6, 4.5, 2.5, 5, BAS3)          # pata
            for g in (-2, 0, 2):                                     # garras de obsidiana con filo de lava
                m.put(sx * 9 + g, 1, zz + 11, LAVA[1]); m.put(sx * 9 + g, 2, zz + 11, (30, 24, 28))
    # cabeza
    HZ, HY = 30, 34
    bola(m, 0, HY, HZ, 9, 8, 8, piel)
    bola(m, 0, HY - 3, HZ + 7, 6, 4.5, 4, BAS2)                # hocico
    m.box(-2, HY - 1, HZ + 11, 4, 2, 1, (24, 18, 20))           # nariz
    # boca rugiendo: mandíbula abierta con brasas dentro y colmillos
    bola(m, 0, HY - 8, HZ + 6, 5, 2.2, 4.5, BAS3)
    m.box(-4, HY - 7, HZ + 4, 8, 2, 6, (120, 20, 16))
    m.box(-3, HY - 6, HZ + 5, 6, 1, 4, LAVA[2])
    for x in (-4, 3):
        m.box(x, HY - 6, HZ + 9, 1, 3, 1, (252, 240, 210)); m.box(x, HY - 9, HZ + 9, 1, 2, 1, (252, 240, 210))
    # ojos de fuego, cejas de piedra
    for x in (-7, 4):
        ojo_brillante(m, x, HY + 1, HZ + 7, LAVA[1], 3, 4)
        m.box(x - (1 if x < 0 else -1) * 0, HY + 3, HZ + 7, 3, 1, 1, BAS3)
    # orejas
    for sx in (-1, 1):
        cono(m, (sx * 6, HY + 6, HZ - 2), (sx * 8, HY + 12, HZ - 3), 3, BAS)
        m.put(sx * 8, HY + 11, HZ - 2, LAVA[2])
    # melena de llamas: conos hacia atrás y arriba alrededor de la cabeza y el cuello
    rnd = random.Random(4)
    for i in range(26):
        ang = -math.pi * 0.1 + math.pi * 1.2 * i / 25
        bx = math.cos(ang) * 9.5
        by = HY + math.sin(ang) * 9 - 1
        largo = rnd.uniform(9, 15)
        punta = (bx * 1.5, by + largo * 0.75, HZ - 8 - rnd.uniform(2, 7))
        llama = lambda x, y, z, by=by, largo=largo: degradado(LLAMA, (y - by) / (largo * 0.8))
        cono(m, (bx, by, HZ - 3), punta, 3.2, llama)
    for z in range(-12, 22, 4):                                  # cresta de fuego por el lomo
        cono(m, (0, 31, z), (0, 39 + (z % 8 == 0) * 3, z - 3), 2.5, lambda x, y, z: degradado(LLAMA, (y - 31) / 9))
    # cola que termina en llama
    pts = curva((0, 27, -22), (0, 36, -38), (0, 50, -34), 14)
    tubo(m, pts, [3.2 - i * 0.12 for i in range(len(pts))], piel)
    cono(m, (0, 48, -34), (0, 62, -30), 4.5, lambda x, y, z: degradado(LLAMA, (y - 47) / 15))
    return m


# ============================================================================= 2. AGUA · Tortuga Marea
def tortuga_marea():
    m = vx.Model()
    CAP, CAP2, CAP3, BORDE = (34, 120, 140), (46, 150, 168), (24, 86, 112), (222, 206, 150)
    PIEL, PIEL2 = (82, 170, 156), (60, 140, 132)
    CORAL = [(255, 120, 140), (255, 160, 90), (190, 110, 255), (255, 220, 120)]
    AGUA = [(240, 252, 255), (160, 226, 255), (80, 180, 250), (40, 120, 220)]

    def caparazon(x, y, z):
        # placas hexagonales: bordes claros entre placas
        u, v = (x + 100) / 7.0, (z + 100) / 7.0 + ((x + 100) // 7 % 2) * 0.5
        bx, bz = u - math.floor(u), v - math.floor(v)
        if bx < 0.14 or bz < 0.14:
            return BORDE if y > 26 else (190, 176, 126)
        k = h(int(u), 0, int(v))
        return CAP2 if k < 0.33 else (CAP3 if k > 0.75 else CAP)

    # caparazón: domo alto
    bola(m, 0, 20, 0, 22, 17, 24, caparazon, solo_si=lambda x, y, z: y >= 14)
    bola(m, 0, 15, 0, 23.5, 2.2, 25.5, BORDE)                     # reborde
    bola(m, 0, 12, 0, 20, 3, 22, (214, 196, 140))                # peto
    # aletas
    def piel(x, y, z):
        return PIEL2 if h(x, y, z) < 0.3 else PIEL
    for sx in (-1, 1):
        tubo(m, [(sx * 18, 12, 14), (sx * 30, 8, 22), (sx * 38, 6, 20)], [5, 4, 2], piel)
        tubo(m, [(sx * 18, 11, -14), (sx * 27, 6, -20), (sx * 31, 5, -24)], [4.5, 3.5, 2], piel)
    # cuello y cabeza con barba de algas
    tubo(m, [(0, 16, 22), (0, 20, 30), (0, 24, 36)], [7, 6.5, 6], piel)
    HZ, HY = 40, 26
    bola(m, 0, HY, HZ, 8, 7, 8, piel)
    bola(m, 0, HY - 2, HZ + 6, 6, 4, 4, PIEL2)                   # pico
    m.box(-5, HY - 4, HZ + 8, 10, 1, 2, (40, 60, 70))            # boca
    for x in (-6, 4):
        ojo_brillante(m, x, HY + 1, HZ + 6, (120, 240, 255), 2, 3)
    for x in (-4, -1, 2, 5):                                     # barba de algas finas
        tubo(m, [(x, HY - 5, HZ + 5), (x * 1.1, HY - 9, HZ + 7), (x * 1.3, HY - 12, HZ + 6)], [0.7, 0.6, 0.5],
             lambda xx, yy, zz: (70, 170, 90) if yy % 2 else (50, 130, 70))
    m.box(-3, HY + 7, HZ - 1, 6, 1, 3, (230, 210, 120))          # corona de concha
    for x in (-3, 0, 3):
        m.box(x, HY + 8, HZ, 1, 3 - abs(x) // 3, 1, (250, 236, 170))
    # arrecife sobre el caparazón: corales ramificados, anémonas y percebes
    rnd = random.Random(11)
    for i in range(14):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(4, 17)
        x0, z0 = math.cos(a) * r, math.sin(a) * r * 1.05
        y0 = 20 + 17 * math.sqrt(max(0, 1 - (x0 / 22) ** 2 - (z0 / 24) ** 2)) - 1
        col = rnd.choice(CORAL)
        alto = rnd.uniform(5, 10)
        tubo(m, [(x0, y0, z0), (x0, y0 + alto, z0)], [1.3, 1], col)
        for rama in range(2):
            dx, dz = rnd.uniform(-4, 4), rnd.uniform(-4, 4)
            tubo(m, [(x0, y0 + alto * 0.5, z0), (x0 + dx, y0 + alto + rnd.uniform(-1, 3), z0 + dz)], [1, 0.8], col)
            m.put(round(x0 + dx), round(y0 + alto + 2), round(z0 + dz), vx.shade(col, 1.25))
    for i in range(18):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(6, 20)
        x0, z0 = math.cos(a) * r, math.sin(a) * r
        y0 = 20 + 17 * math.sqrt(max(0, 1 - (x0 / 22) ** 2 - (z0 / 24) ** 2))
        bola(m, x0, y0, z0, 1.4, 1, 1.4, (236, 230, 214))        # percebes
    # géiser: columna de agua que sale del caparazón, corona de espuma arriba y gotas cayendo
    for y in range(36, 60):
        r = 3.2 - (y - 36) * 0.03 + math.sin(y * 0.7) * 0.4
        bola(m, 0, y, -4, r, 0.6, r, lambda x, yy, z: degradado(AGUA, 0.85 - (yy - 36) / 30 + h(x, yy, z) * 0.2))
    bola(m, 0, 61, -4, 6, 2.5, 6, lambda x, y, z: AGUA[0] if h(x, y, z) > 0.4 else AGUA[1])
    rnd2 = random.Random(9)
    for i in range(10):                                           # chorros que se abren desde la corona
        a = math.tau * i / 10
        pts = curva((math.cos(a) * 4, 61, -4 + math.sin(a) * 4), (math.cos(a) * 12, 66, -4 + math.sin(a) * 12),
                    (math.cos(a) * 17, 50, -4 + math.sin(a) * 17), 10)
        tubo(m, pts, [1.4 - k * 0.08 for k in range(len(pts))], lambda x, y, z: degradado(AGUA, 0.15 + h(x, y, z) * 0.4))
        for k in range(3):                                        # gotas sueltas debajo de cada chorro
            m.put(round(math.cos(a) * 18), round(46 - k * 5 - rnd2.uniform(0, 2)), round(-4 + math.sin(a) * 18), AGUA[1])
    return m


# ============================================================================= 3. HIELO · Mamut de Escarcha
def mamut_escarcha():
    m = vx.Model()
    PELO = [(236, 244, 255), (206, 222, 240), (172, 196, 224), (140, 166, 204)]
    HIELO = [(250, 255, 255), (200, 246, 255), (120, 214, 250), (70, 160, 226)]
    PIEL = (110, 120, 150)

    def pelaje(x, y, z):
        # pelo largo: mechones verticales (bandas en x/z) más oscuros abajo
        k = h(x, y // 3, z)
        base = degradado(PELO, 0.15 + (30 - y) / 40 + k * 0.25)
        return base

    bola(m, 0, 30, -2, 15, 15, 21, pelaje)                         # cuerpo
    bola(m, 0, 38, 8, 14, 12, 12, pelaje)                          # joroba / hombros
    for sx in (-1, 1):
        for zz in (11, -13):
            tubo(m, [(sx * 9, 24, zz), (sx * 9.5, 10, zz), (sx * 9.5, 3, zz)], [6.5, 5.8, 5.5], pelaje)
            bola(m, sx * 9.5, 2, zz, 5.8, 2, 5.8, (90, 100, 130))     # pie
            for t in (-3, 0, 3):
                m.put(round(sx * 9.5 + t), 1, zz + 6, (220, 230, 245))  # uñas
    # flecos de pelo colgando bajo la panza
    for x in range(-13, 14, 2):
        for z in range(-18, 18, 3):
            largo = 3 + int(h(x, 0, z) * 4)
            if x * x / 196 + z * z / 400 < 1:
                m.box(x, 17 - largo, z, 1, largo, 1, PELO[2])
    # cabeza con domo
    HZ, HY = 24, 40
    bola(m, 0, HY, HZ, 10, 11, 9, pelaje)
    bola(m, 0, HY + 8, HZ - 2, 8, 6, 7, pelaje)
    for x in (-6, 4):
        ojo_brillante(m, x, HY + 1, HZ + 8, (110, 230, 255), 2, 3)
        m.box(x, HY + 3, HZ + 8, 3, 1, 1, (120, 150, 190))
    # orejas
    for sx in (-1, 1):
        bola(m, sx * 10, HY + 1, HZ - 2, 2, 6, 5, pelaje)
    # trompa levantada
    pts = curva((0, HY - 3, HZ + 8), (0, HY - 18, HZ + 18), (0, HY - 6, HZ + 25), 16)
    tubo(m, pts, [4.2 - i * 0.14 for i in range(len(pts))], lambda x, y, z: degradado(PELO, 0.45 + h(x, y, z) * 0.2))
    # colmillos de hielo enormes y curvos
    for sx in (-1, 1):
        pts = curva((sx * 5, HY - 6, HZ + 6), (sx * 12, HY - 22, HZ + 24), (sx * 6, HY - 4, HZ + 34), 18)
        tubo(m, pts, [2.6 - i * 0.12 for i in range(len(pts))], lambda x, y, z: degradado(HIELO, 0.1 + h(x, y, z) * 0.5))
    # cristales de hielo por el lomo
    rnd = random.Random(5)
    for i in range(15):
        z = -18 + i * 2.6
        ybase = 30 + 15 * math.sqrt(max(0, 1 - ((z + 2) / 21) ** 2)) + (6 if z > 0 else 0)
        alto = rnd.uniform(6, 13) * (1.2 if 0 < z < 14 else 1)
        for sx in (-1, 1) if i % 2 else (0,):
            cono(m, (sx * 4, ybase - 2, z), (sx * 9, ybase + alto, z - 3), 2.6,
                 lambda x, y, z, yb=ybase, a=alto: degradado(HIELO, (y - yb) / (a + 1)))
    # escarcha en los hombros
    for i in range(30):
        x, z = rnd.uniform(-14, 14), rnd.uniform(-6, 18)
        m.put(round(x), round(46 - abs(x) * 0.4), round(z), HIELO[0])
    return m


# ============================================================================= 4. TIERRA · Rinoceronte Monolito
def rinoceronte_monolito():
    m = vx.Model()
    ROCA = [(150, 140, 128), (128, 118, 108), (104, 96, 90), (84, 76, 72)]
    AMBAR = [(255, 236, 170), (255, 196, 90), (220, 140, 40), (160, 90, 30)]
    MUSGO = (98, 132, 66)

    def roca(x, y, z):
        # bloques de piedra con grietas: celdas de 5x4x5 separadas por juntas oscuras
        cx, cy, cz = (x + 100) % 6, (y + 100) % 5, (z + 100 + ((y + 100) // 5) * 3) % 7
        if cx == 0 or cy == 0 or cz == 0:
            return ROCA[3]
        k = h((x + 100) // 6, (y + 100) // 5, (z + 100) // 7)
        if y > 34 and k > 0.78:
            return MUSGO
        return ROCA[int(k * 2.99)]

    bola(m, 0, 27, -2, 15, 14, 23, roca)
    bola(m, 0, 30, 13, 14, 13, 12, roca)                           # hombros macizos
    for sx in (-1, 1):
        for zz in (12, -14):
            tubo(m, [(sx * 10, 24, zz), (sx * 11, 12, zz), (sx * 11, 3, zz)], [6.5, 5.6, 6], roca)
            bola(m, sx * 11, 2, zz + 1, 6.5, 2, 6.5, ROCA[3])
            for t in (-3, 0, 3):
                m.box(sx * 11 + t, 0, zz + 6, 2, 3, 2, AMBAR[2])            # uñas de ámbar
    # placas de armadura en los costados (como un monolito tallado)
    for sx in (-1, 1):
        for zz in (-14, -2, 10):
            m.box(sx * 15 - (2 if sx > 0 else 0), 22, zz, 2, 12, 9, ROCA[1])
            m.box(sx * 15 - (2 if sx > 0 else 0) + (1 if sx > 0 else 0), 27, zz + 3, 1, 3, 3, AMBAR[1])   # runas
    # cabeza y cuernos
    HZ, HY = 30, 28
    bola(m, 0, HY, HZ, 12, 10, 11, roca)
    bola(m, 0, HY - 3, HZ + 10, 9, 7, 7, roca)
    m.box(-5, HY - 6, HZ + 13, 10, 2, 2, ROCA[3])
    for x in (-8, 6):
        ojo_brillante(m, x, HY + 2, HZ + 6, AMBAR[1], 2, 2)
        m.box(x - 1, HY + 4, HZ + 6, 4, 1, 2, ROCA[3])
    cono(m, (0, HY + 2, HZ + 14), (0, HY + 22, HZ + 22), 5.5, lambda x, y, z: degradado(AMBAR, 0.9 - (y - HY) / 24))   # cuerno de ámbar
    cono(m, (0, HY + 7, HZ + 6), (0, HY + 15, HZ + 8), 3.2, lambda x, y, z: degradado(AMBAR, 0.95 - (y - HY) / 20))
    for sx in (-1, 1):
        bola(m, sx * 8, HY + 7, HZ - 3, 2, 4, 2, roca)            # orejas
    # rocas flotando sobre el lomo (con vetas de ámbar)
    rnd = random.Random(8)
    for i in range(7):
        x, z = rnd.uniform(-9, 9), -16 + i * 5
        y = 47 + rnd.uniform(0, 6) + (4 if i % 2 else 0)
        r = rnd.uniform(2.5, 4.5)
        bola(m, x, y, z, r, r * 0.8, r, lambda xx, yy, zz: AMBAR[1] if h(xx, yy, zz) > 0.86 else ROCA[int(h(xx, yy, zz) * 2.9)])
    # cristales de ámbar saliendo del lomo
    for i in range(6):
        z = -18 + i * 6
        cono(m, (rnd.uniform(-4, 4), 38, z), (rnd.uniform(-7, 7), 46, z - 2), 2.2, lambda x, y, z: degradado(AMBAR, 1 - (y - 38) / 10))
    # cola corta
    tubo(m, [(0, 30, -24), (0, 24, -30)], [2, 1.2], roca)
    return m


# ============================================================================= 5. NATURALEZA · Ciervo Ancestral
def ciervo_ancestral():
    m = vx.Model()
    PELO = [(186, 132, 84), (160, 108, 66), (132, 86, 52)]
    MUSGO = [(130, 190, 80), (96, 160, 62), (70, 128, 50)]
    MADERA = [(140, 100, 64), (112, 78, 48), (86, 58, 36)]
    HOJAS = [(170, 226, 110), (120, 196, 80), (80, 160, 70), (56, 124, 60)]
    FLOR = [(255, 160, 200), (255, 236, 120), (255, 255, 255), (200, 150, 255)]

    def pelo(x, y, z):
        if y > 33 + (h(x, 0, z) * 3) and z < 9 and y < 46:   # manto de musgo por el lomo
            return MUSGO[int(h(x, y, z) * 2.9)]
        if y < 27 and abs(x) < 6 and z > -4:
            return (232, 214, 186)                # panza clara
        return PELO[int(h(x, y // 2, z) * 2.9)]

    bola(m, 0, 32, 0, 10, 9, 18, pelo)
    bola(m, 0, 34, 12, 10, 10, 9, pelo)
    # patas largas y finas con enredaderas
    for sx in (-1, 1):
        for zz in (12, -12):
            tubo(m, [(sx * 6, 30, zz), (sx * 6.5, 16, zz + (2 if zz > 0 else -2)), (sx * 6.5, 3, zz)], [3.6, 2.4, 2.2], pelo)
            m.box(round(sx * 6.5) - 2, 0, zz - 2, 4, 3, 4, (60, 44, 36))          # pezuña
            for y in range(4, 26, 2):
                ang = y * 0.9
                m.put(round(sx * 6.5 + math.cos(ang) * 2.4), y, round(zz + math.sin(ang) * 2.4), MUSGO[1])
    # cuello alzado y cabeza noble
    tubo(m, [(0, 38, 14), (0, 47, 21), (0, 54, 24)], [6.5, 5, 4.6], pelo)
    HZ, HY = 26, 57
    bola(m, 0, HY, HZ, 7, 7, 8, pelo)
    bola(m, 0, HY - 3, HZ + 7, 4.6, 4, 4.6, PELO[0])
    m.box(-2, HY - 3, HZ + 10, 4, 2, 1, (40, 30, 26))
    for x in (-5, 4):
        ojo_brillante(m, x, HY + 1, HZ + 5, (140, 255, 140), 2, 2)
    for sx in (-1, 1):
        cono(m, (sx * 5, HY + 3, HZ - 2), (sx * 11, HY + 5, HZ - 4), 2.2, pelo)
    # cornamenta de árbol: ramas que se abren con copas de hojas y flores
    rnd = random.Random(21)

    def rama(p, d, largo, r, nivel):
        q = (p[0] + d[0] * largo, p[1] + d[1] * largo, p[2] + d[2] * largo)
        tubo(m, [p, q], [r, r * 0.7], lambda x, y, z: MADERA[int(h(x, y, z) * 2.9)])
        if nivel == 0:
            bola(m, q[0], q[1] + 1, q[2], 2.6, 2.2, 2.6, lambda x, y, z: (FLOR[int(h(x, y, z, 2) * 3.99)] if h(x, y, z, 1) > 0.9 else HOJAS[int(h(x, y, z) * 3.99)]))
            return
        for k in range(3 if nivel >= 2 else 2):
            abre = (k - 1) * 0.55 if nivel >= 2 else (0.45 if k else -0.35)
            nd = (d[0] + abre * (1 if d[0] >= 0 else -1), d[1] + 0.15, d[2] + (k - 1) * 0.45 + rnd.uniform(-0.2, 0.2))
            n = math.sqrt(sum(c * c for c in nd))
            rama(q, tuple(c / n for c in nd), largo * 0.72, r * 0.72, nivel - 1)

    for sx in (-1, 1):
        rama((sx * 3, HY + 5, HZ - 1), (sx * 0.38, 0.92, -0.1), 8, 1.9, 3)
    # hongos y flores en el lomo
    for i in range(8):
        x, z = rnd.uniform(-6, 6), rnd.uniform(-14, 10)
        y = 41 + rnd.uniform(-1, 1)
        m.box(round(x), round(y), round(z), 1, 2, 1, (240, 230, 210))
        bola(m, x, y + 2.5, z, 2, 1, 2, (220, 60, 50) if i % 2 else (250, 200, 80))
    for i in range(14):
        x, z = rnd.uniform(-8, 8), rnd.uniform(-16, 18)
        m.put(round(x), round(43 + rnd.uniform(-1, 1)), round(z), FLOR[i % 4])
    # cola de hojas
    bola(m, 0, 36, -19, 3, 3, 3, HOJAS[1])
    return m


# ============================================================================= 6. ELÉCTRICO · Pantera del Trueno
def pantera_trueno():
    m = vx.Model()
    PIEL = [(40, 44, 78), (30, 32, 60), (52, 58, 100)]
    RAYO = [(255, 255, 240), (255, 246, 140), (255, 222, 60), (120, 210, 255)]

    def piel(x, y, z):
        # marcas en zigzag (rayos) por el cuerpo
        zz = (z + 100) % 10
        zig = abs(zz - 5) * 0.8
        if abs((y + zig) % 9 - 4) < 0.7 and y > 16:
            return RAYO[2]
        return PIEL[int(h(x, y, z) * 2.9)]

    # agazapada a punto de saltar: lomo arqueado, cabeza baja y adelante
    bola(m, 0, 24, -2, 9, 9, 19, piel)
    bola(m, 0, 28, -12, 9.5, 9.5, 9, piel)                         # cadera alta
    bola(m, 0, 21, 12, 10, 8, 9, piel)                             # pecho bajo
    for sx in (-1, 1):
        tubo(m, [(sx * 7, 22, 14), (sx * 9, 10, 20), (sx * 9, 3, 25)], [4.5, 3.6, 3.2], piel)     # patas delanteras estiradas
        tubo(m, [(sx * 7, 26, -14), (sx * 9, 14, -8), (sx * 9, 3, -14)], [5.5, 4, 3.5], piel)     # traseras recogidas
        for zz in (27, -11):
            for g in (-2, 0, 2):
                m.put(sx * 9 + g, 1, zz, RAYO[1])
    HZ, HY = 27, 22
    bola(m, 0, HY, HZ, 9, 8, 8.5, piel)
    bola(m, 0, HY - 3, HZ + 7, 5.6, 4, 4, PIEL[2])
    m.box(-2, HY - 1, HZ + 9, 4, 1, 1, (16, 16, 26))
    for x in (-7, 4):
        ojo_brillante(m, x, HY + 1, HZ + 7, RAYO[3], 2, 4)
        m.box(x, HY + 3, HZ + 7, 4, 1, 1, RAYO[2])
    # boca mostrando colmillos
    m.box(-3, HY - 6, HZ + 7, 6, 1, 2, (90, 20, 40))
    for x in (-3, 2):
        m.box(x, HY - 6, HZ + 9, 1, 2, 1, WHITE)
    # orejas con puntas de rayo
    for sx in (-1, 1):
        cono(m, (sx * 5, HY + 5, HZ - 1), (sx * 7, HY + 12, HZ - 3), 2.6, piel)
        m.put(sx * 7, HY + 12, HZ - 3, RAYO[0])
    # aletas dorsales de energía (como pararrayos) por el lomo
    for i, z in enumerate(range(-18, 18, 4)):
        ybase = 30 + (2 if z < -6 else 0) - max(0, z) * 0.25
        cono(m, (0, ybase, z), (0, ybase + 8 + (i % 2) * 4, z - 4), 2, lambda x, y, z, yb=ybase: degradado(RAYO, (y - yb) / 12 + 0.1))
    # cola en forma de rayo
    zig = [(0, 28, -21), (0, 35, -26), (0, 32, -29), (0, 40, -33), (0, 37, -35), (0, 47, -38)]
    tubo(m, zig, [2.6, 2.4, 2.2, 2, 1.8, 1], lambda x, y, z: degradado(RAYO, 0.4 + (y - 28) / 60))
    # arcos eléctricos saltando entre las patas y el suelo
    rnd = random.Random(2)
    for arco in range(0):
        p = (rnd.choice((-12, 12)), rnd.uniform(6, 26), rnd.uniform(-18, 22))
        for k in range(10):
            q = (p[0] + rnd.choice((-1, 1)) * rnd.uniform(1, 2.5), p[1] - rnd.uniform(0.5, 2.5), p[2] + rnd.uniform(-2, 2))
            tubo(m, [p, q], [0.9, 0.9], RAYO[0] if k % 3 else RAYO[3], paso=0.3)
            p = q
            if p[1] < 1:
                break
    return m


# ============================================================================= 7. LUZ · Águila del Alba
def aguila_alba():
    m = vx.Model()
    BLANCO = [(255, 255, 250), (236, 236, 226), (214, 212, 200)]
    ORO = [(255, 246, 190), (255, 216, 100), (232, 170, 50), (190, 120, 30)]

    def pluma(x, y, z):
        return BLANCO[int(h(x, y, z) * 2.9)]

    # roca-pedestal dorada (es parte del jefe: se posa en un trono de cristal de sol)
    bola(m, 0, 4, 0, 13, 5, 11, lambda x, y, z: ORO[2 + int(h(x, y, z) * 1.9)])
    for i in range(7):
        a = math.tau * i / 7
        cono(m, (math.cos(a) * 9, 4, math.sin(a) * 8), (math.cos(a) * 13, 16 + (i % 3) * 3, math.sin(a) * 11), 2.2,
             lambda x, y, z: degradado(ORO, (16 - y) / 14))
    # cuerpo erguido
    bola(m, 0, 24, 0, 8, 12, 8, pluma)
    bola(m, 0, 22, 4, 6.5, 9, 5, lambda x, y, z: ORO[0] if (y % 3 == 0) else BLANCO[0])    # pecho con plumas doradas
    for sx in (-1, 1):                                              # garras doradas agarrando la roca
        tubo(m, [(sx * 4, 14, 2), (sx * 4, 9, 4)], [2.2, 1.8], ORO[1])
        for g in (-1, 0, 1):
            m.box(sx * 4 + g, 8, 5, 1, 1, 2, ORO[3])
    # cabeza
    HY, HZ = 40, 3
    bola(m, 0, HY, HZ, 6, 6, 6, pluma)
    for i in range(8):                                              # penacho de plumas doradas hacia atrás
        cono(m, ((i - 3.5) * 1.2, HY + 4, HZ - 2), ((i - 3.5) * 2, HY + 10 - abs(i - 3.5), HZ - 10), 1.4, ORO[1])
    # pico curvo dorado
    tubo(m, [(0, HY, HZ + 5), (0, HY - 1, HZ + 9), (0, HY - 4, HZ + 10)], [2.6, 1.8, 0.8], ORO[2])
    for x in (-5, 4):
        ojo_brillante(m, x, HY + 1, HZ + 4, (90, 200, 255), 2, 2)
        m.box(x, HY + 3, HZ + 4, 2, 1, 1, ORO[2])
    # alas abiertas a los lados: hueso del ala que sube, plumas que cuelgan (con huecos) y primarias doradas
    for sx in (-1, 1):
        brazo = [(sx * 7, 30, -1), (sx * 18, 40, -3), (sx * 30, 46, -5), (sx * 40, 50, -6)]
        tubo(m, brazo, [3, 2.6, 2.2, 1.6], pluma)
        for i in range(22):
            t = i / 21
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 12 + t * 16
            punta = (base[0] + sx * t * 6, base[1] - largo, base[2] - 1 - t * 2)
            if t > 0.7:                                   # primarias: apuntan hacia afuera y arriba
                punta = (base[0] + sx * (6 + (t - 0.7) * 30), base[1] - largo * 0.35 + (t - 0.7) * 20, base[2] - 2)
            tubo(m, [base, punta], [1.5, 0.7],
                 lambda x, y, z, pt=punta: ORO[1] if math.dist((x, y, z), pt) < 4 else (ORO[0] if math.dist((x, y, z), pt) < 7 else pluma(x, y, z)))
    # halo solar detrás de la cabeza: anillo grueso con rayos
    for k in range(160):
        a = math.tau * k / 160
        for rr in (13, 13.8, 14.6):
            m.put(round(math.cos(a) * rr), round(HY + 3 + math.sin(a) * rr), HZ - 12, ORO[0] if rr < 14 else ORO[1])
    for k in range(16):
        a = math.tau * k / 16
        largo = 21 if k % 2 == 0 else 18
        cono(m, (math.cos(a) * 15, HY + 3 + math.sin(a) * 15, HZ - 12), (math.cos(a) * largo, HY + 3 + math.sin(a) * largo, HZ - 12), 1.4, ORO[1] if k % 2 else ORO[0])
    # cola en abanico
    for i in range(7):
        a = math.radians(-60 + i * 20)
        tubo(m, [(0, 16, -5), (math.sin(a) * 9, 7, -12 - math.cos(a) * 4)], [2, 1.2], lambda x, y, z: ORO[1] if y < 9 else BLANCO[1])
    return m


# ============================================================================= 8. OSCURIDAD · Cobra del Eclipse
def cobra_eclipse():
    m = vx.Model()
    ESC = [(56, 34, 78), (40, 24, 58), (70, 44, 100), (28, 18, 40)]
    VIENTRE = (120, 80, 150)
    RUNA = [(255, 200, 255), (236, 110, 255), (170, 60, 230)]

    def escamas(x, y, z):
        k = (x * 3 + y * 5 + z * 7) % 6
        if k == 0 and h(x, y, z) > 0.6:
            return ESC[2]
        return ESC[int(h(x // 2, y // 2, z // 2) * 1.99) + (1 if k > 3 else 0)]

    # anillos enroscados en el suelo
    pts = []
    for i in range(80):
        t = i / 79
        a = t * math.tau * 2.1
        r = 18 - t * 9
        pts.append((math.cos(a) * r, 4 + t * 7, math.sin(a) * r))
    tubo(m, pts, [3 + (1 - i / 79) * 2.8 + 1 for i in range(80)], escamas, paso=0.8)
    # cuerpo que se alza
    alza = curva(pts[-1], (0, 30, -6), (0, 44, 2), 16)
    tubo(m, alza, [5.6 - i * 0.08 for i in range(len(alza))], escamas)
    # capucha ancha con ojos-runa (el "eclipse")
    HY, HZ = 50, 4
    for y in range(HY - 14, HY + 6):
        t = (y - (HY - 14)) / 20
        ancho = 4 + math.sin(t * math.pi) * 13
        for x in range(-round(ancho), round(ancho) + 1):
            for z in (HZ - 2, HZ - 1):
                m.put(x, y, z, escamas(x, y, z))
            # dibujo delantero de la capucha: anillo de eclipse y marcas
            d = math.dist((x, y), (0, HY - 5))
            if 7.5 < d < 9.2:
                m.put(x, y, HZ, RUNA[1])
            elif d <= 7.5:
                m.put(x, y, HZ, (14, 8, 22))
            elif abs(x) > ancho - 2:
                m.put(x, y, HZ, RUNA[2])
    for x in (-3, 2):                                              # "ojo" del eclipse dentro del anillo
        m.box(x, HY - 6, HZ + 1, 2, 2, 1, RUNA[0])
    # cabeza
    bola(m, 0, HY + 7, HZ + 5, 6, 4.5, 7, escamas)
    bola(m, 0, HY + 6, HZ + 11, 4.5, 3, 4, escamas)
    for x in (-5, 3):
        ojo_brillante(m, x, HY + 8, HZ + 9, RUNA[1], 2, 3)
    m.box(-4, HY + 3, HZ + 9, 8, 1, 4, (30, 10, 30))              # boca
    for x in (-3, 2):
        m.box(x, HY + 3, HZ + 13, 1, 3, 1, (240, 230, 250))         # colmillos
    tubo(m, [(0, HY + 3, HZ + 14), (0, HY + 2, HZ + 18), (-1, HY + 1, HZ + 20)], [0.7, 0.6, 0.6], (220, 60, 120))   # lengua
    tubo(m, [(0, HY + 2, HZ + 18), (1, HY + 1, HZ + 20)], [0.6, 0.6], (220, 60, 120))
    # vientre claro en la parte que se alza
    for (x, y, z) in list(m.v):
        if z > HZ + 2 and 14 < y < HY - 12 and abs(x) < 3:
            m.v[(x, y, z)] = VIENTRE if y % 2 else vx.shade(VIENTRE, 0.85)
    # orbes de vacío flotando alrededor
    for i in range(5):
        a = math.tau * i / 5 + 0.4
        c = (math.cos(a) * 22, 26 + (i % 2) * 10, math.sin(a) * 18)
        bola(m, *c, 2.6, 2.6, 2.6, lambda x, y, z, c=c: RUNA[0] if math.dist((x, y, z), c) < 1.2 else (10, 4, 18))
        for k in range(16):
            b = math.tau * k / 16
            m.put(round(c[0] + math.cos(b) * 4), round(c[1] + math.sin(b) * 4), round(c[2]), RUNA[2])
    return m


# ----------------------------------------------------------------------------- láminas
JEFES = [
    ("1_fuego", "Ígnaro, el Tigre de Magma", "Fuego", tigre_magma, (255, 120, 40), (60, 14, 10),
     ["Rugido de lava: cono de fuego al frente", "Lomo en llamas: quema al que lo toca", "Bajo 30%: la melena explota y crece"]),
    ("2_agua", "Abisalia, la Tortuga Marea", "Agua", tortuga_marea, (70, 180, 255), (6, 30, 56),
     ["Géiser: chorros que caen en círculo", "Se esconde en el caparazón y se cura", "Marea: empuja a todos hacia afuera"]),
    ("3_hielo", "Glaciarca, el Mamut de Escarcha", "Hielo (cuenta como Agua)", mamut_escarcha, (130, 220, 255), (14, 34, 60),
     ["Pisotón: congela el suelo alrededor", "Embestida con colmillos de hielo", "Lluvia de cristales del lomo"]),
    ("4_tierra", "Pétrok, el Rinoceronte Monolito", "Tierra", rinoceronte_monolito, (230, 170, 70), (40, 28, 18),
     ["Carga en línea recta que derriba", "Lanza las rocas que flotan en su lomo", "Petrifica a quien queda en su cuerno"]),
    ("5_naturaleza", "Silvano, el Ciervo Ancestral", "Naturaleza (cuenta como Tierra)", ciervo_ancestral, (130, 220, 100), (14, 40, 20),
     ["Raíces: atrapan los pies del grupo", "Esporas de sus hongos que envenenan", "Florece: cura a sí mismo y a los aliados"]),
    ("6_electrico", "Voltara, la Pantera del Trueno", "Eléctrico", pantera_trueno, (255, 226, 60), (16, 18, 46),
     ["Salto relámpago de un extremo al otro", "Cadena: el rayo salta entre jugadores", "Tormenta: rayos caen donde estás parado"]),
    ("7_luz", "Solarion, el Águila del Alba", "Luz", aguila_alba, (255, 230, 140), (60, 46, 24),
     ["Destello: ciega si lo miras de frente", "Plumas de sol que caen como lanzas", "Amanecer: aura que quita las sombras"]),
    ("8_oscuridad", "Umbra, la Cobra del Eclipse", "Oscuridad", cobra_eclipse, (200, 110, 255), (16, 6, 26),
     ["Mirada del eclipse: aterra (no puedes atacar)", "Orbes de vacío que persiguen", "Se funde en sombra y aparece detrás"]),
]

F = "/usr/share/fonts/truetype/google-fonts/ofl/"


def _fuente(nombre, tam):
    try:
        f = ImageFont.truetype(F + nombre, tam)
        if "Montserrat" in nombre:
            f.set_variation_by_name("Bold")
        return f
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", tam)


def _fondo(W, H, luz, oscuro):
    img = Image.new("RGB", (W, H), oscuro)
    d = ImageDraw.Draw(img)
    for r in range(max(W, H), 0, -8):                       # resplandor radial del color del elemento
        t = r / max(W, H)
        col = mezcla(mezcla(luz, oscuro, 0.35), oscuro, t ** 0.7)
        d.ellipse((W * 0.36 - r, H * 0.52 - r * 0.8, W * 0.36 + r, H * 0.52 + r * 0.8), fill=col)
    return img.convert("RGBA")


def _particulas(img, col, n, seed, zona):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    rnd = random.Random(seed)
    x0, y0, x1, y1 = zona
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice((3, 4, 5, 6, 8))
        d.rectangle((x, y, x + r, y + r), fill=col + (rnd.randint(110, 230),))
    glow = capa.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(glow)
    img.alpha_composite(capa)


def lamina(archivo, nombre, elemento, fn, luz, oscuro, habilidades, carpeta, ref):
    jefe = vx.render(fn(), seed=3)
    W, H = 1600, 1000
    img = _fondo(W, H, luz, oscuro)
    suelo = 820
    # sombra / plataforma
    som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(som).ellipse((560 - jefe.width * 0.55, suelo - 40, 560 + jefe.width * 0.55, suelo + 40), fill=(0, 0, 0, 120))
    img.alpha_composite(som.filter(ImageFilter.GaussianBlur(10)))
    _particulas(img, luz, 70, len(archivo), (80, 120, 1040, suelo))
    # resplandor del propio jefe
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = jefe.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    tinte = Image.new("RGBA", jefe.size, luz + (0,))
    tinte.putalpha(a.point(lambda v: v // 2))
    halo.alpha_composite(tinte, (560 - jefe.width // 2, suelo - jefe.height))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
    img.alpha_composite(jefe, (560 - jefe.width // 2, suelo - jefe.height))
    # Maine Coon de escala
    sombra = ref.resize((ref.width // 2, ref.height // 2), Image.LANCZOS)
    sombra.putalpha(sombra.getchannel("A").point(lambda v: int(v * 0.6)))
    img.alpha_composite(sombra, (1200, suelo - sombra.height))
    ref = sombra
    d = ImageDraw.Draw(img)
    f_t = _fuente("cardo/Cardo-Bold.ttf", 54)
    f_e = _fuente("montserrat/Montserrat[wght].ttf", 24)
    f_h = _fuente("crimsontext/CrimsonText-SemiBold.ttf", 30)
    f_c = _fuente("crimsontext/CrimsonText-Italic.ttf", 24)
    d.text((1200 + ref.width // 2, suelo + 26), "Maine Coon a escala (el jefe va al doble)", font=f_c, fill=(220, 220, 220), anchor="mm")
    d.text((60, 54), nombre, font=f_t, fill=mezcla(luz, (255, 255, 255), 0.55))
    d.text((62, 126), ("JEFE ELEMENTAL  ·  " + elemento).upper(), font=f_e, fill=luz)
    # panel de habilidades
    px, py = 1180, 140
    caja = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(caja).rounded_rectangle((px - 20, py - 20, W - 40, py + 260), 18, fill=(0, 0, 0, 110), outline=luz + (170,), width=2)
    img.alpha_composite(caja)
    d = ImageDraw.Draw(img)
    d.text((px, py), "Lo que hace", font=f_h, fill=luz)
    for i, t in enumerate(habilidades):
        palabras, lineas, actual = t.split(), [], ""
        for p in palabras:
            if f_c.getlength(actual + " " + p) > W - 40 - px - 20:
                lineas.append(actual); actual = p
            else:
                actual = (actual + " " + p).strip()
        lineas.append(actual)
        y = py + 50 + i * 70
        d.rectangle((px, y + 10, px + 8, y + 18), fill=luz)
        for j, l in enumerate(lineas):
            d.text((px + 20, y + j * 28), l, font=f_c, fill=(236, 232, 220))
    d.text((W - 40, H - 30), "diseño para aprobar · todavía no está en el juego", font=f_c, fill=(170, 170, 180), anchor="rs")
    img.convert("RGB").save(os.path.join(carpeta, archivo + ".png"))
    return img, jefe


def main():
    carpeta = os.path.join(RAIZ, "referencias", "jefes_elementales")
    os.makedirs(carpeta, exist_ok=True)
    ref = vx.render(md.maine_coon(), seed=3)
    solo = [a for a in sys.argv[1:]]
    miniaturas = []
    for archivo, nombre, elemento, fn, luz, oscuro, hab in JEFES:
        if solo and not any(s in archivo for s in solo):
            continue
        img, jefe = lamina(archivo, nombre, elemento, fn, luz, oscuro, hab, carpeta, ref)
        miniaturas.append((nombre, elemento, luz, oscuro, jefe))
        print("ok", archivo, jefe.size)
    if len(miniaturas) == len(JEFES):
        W, H = 2400, 1300
        todo = Image.new("RGBA", (W, H), (14, 14, 22, 255))
        d = ImageDraw.Draw(todo)
        f_n = _fuente("cardo/Cardo-Bold.ttf", 30)
        f_e = _fuente("montserrat/Montserrat[wght].ttf", 18)
        for i, (nombre, elemento, luz, oscuro, jefe) in enumerate(miniaturas):
            cx, cy = (i % 4) * 600, (i // 4) * 650
            celda = _fondo(600, 650, luz, oscuro)
            esc = min(520 / jefe.width, 470 / jefe.height, 1.0)
            j = jefe.resize((int(jefe.width * esc), int(jefe.height * esc)), Image.LANCZOS)
            celda.alpha_composite(j, ((600 - j.width) // 2, 540 - j.height))
            dc = ImageDraw.Draw(celda)
            dc.text((300, 580), nombre.split(",")[0], font=f_n, fill=mezcla(luz, (255, 255, 255), 0.5), anchor="mm")
            dc.text((300, 618), elemento.split(" (")[0].upper(), font=f_e, fill=luz, anchor="mm")
            todo.alpha_composite(celda, (cx, cy))
            d.rectangle((cx, cy, cx + 599, cy + 649), outline=(0, 0, 0), width=3)
        todo.convert("RGB").save(os.path.join(carpeta, "0_todos.png"))
        print("ok 0_todos")


if __name__ == "__main__":
    main()
