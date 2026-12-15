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
ESC = 1.0      # escala del jefe que se está armando: >1 lo hace más grande con más vóxeles (mismo tamaño de cubo)


class VoxConPartes(dict):
    """Diccionario de vóxeles que anota a qué parte del jefe pertenece cada uno (para animarlo en el juego)."""

    def __init__(self, *a):
        super().__init__(*a)
        self.parte = "cuerpo"
        self.partes = {}

    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        self.partes[k] = self.parte


def parte(m, nombre):
    """Lo que se dibuje desde aquí es de la parte `nombre` (ala_i, cola, cabeza, anillo...). Ver exportar_jefes.py."""
    if isinstance(m.v, VoxConPartes):
        m.v.parte = nombre


class en_parte:
    """with en_parte(m, "sello"): ... dibuja en esa parte y después vuelve a la que estaba."""

    def __init__(self, m, nombre):
        self.m, self.nombre = m, nombre

    def __enter__(self):
        self.antes = getattr(self.m.v, "parte", None)
        parte(self.m, self.nombre)

    def __exit__(self, *a):
        if self.antes is not None:
            parte(self.m, self.antes)


class ModeloEscalado(vx.Model):
    """Modelo cuyos box/put se agrandan por ESC (bola, tubo y cono también lo respetan)."""

    def __init__(self):
        super().__init__()
        self.v = VoxConPartes()

    def box(self, x, y, z, w, h_, d, col):
        x0, y0, z0 = math.floor(x * ESC), math.floor(y * ESC), math.floor(z * ESC)
        x1, y1, z1 = math.floor((x + w) * ESC), math.floor((y + h_) * ESC), math.floor((z + d) * ESC)
        for i in range(x0, max(x1, x0 + 1)):
            for j in range(y0, max(y1, y0 + 1)):
                for k in range(z0, max(z1, z0 + 1)):
                    self.v[(i, j, k)] = col

    def put(self, x, y, z, col):
        self.box(x, y, z, 1, 1, 1, col)


def h(x, y, z, s=0):
    """Ruido fijo 0..1 por vóxel (sirve para manchas, grietas y vetas)."""
    x, y, z = math.floor(x), math.floor(y), math.floor(z)
    n = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (s * 2654435761)
    return ((n * 2654435761) & 0xFFFFFFFF) / 0xFFFFFFFF


def bola(m, cx, cy, cz, rx, ry, rz, fn, solo_si=None):
    e = ESC
    cx, cy, cz, rx, ry, rz = cx * e, cy * e, cz * e, rx * e, ry * e, rz * e
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if d <= 1:
                    ux, uy, uz = (x / e, y / e, z / e) if e != 1.0 else (x, y, z)
                    if solo_si is None or solo_si(ux, uy, uz):
                        m.v[(x, y, z)] = fn(ux, uy, uz) if callable(fn) else fn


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


def girar(m, grados):
    """Gira el modelo entero alrededor del eje vertical (muestreo inverso, sin huecos)."""
    m.giro = getattr(m, "giro", 0.0) + grados                     # el juego lo usa para saber hacia dónde mira el frente
    a = math.radians(grados)
    ca, sa = math.cos(a), math.sin(a)
    viejo = m.v
    xs = [p[0] for p in viejo]; zs = [p[2] for p in viejo]
    r = int(max(max(abs(v) for v in xs), max(abs(v) for v in zs)) * 1.45) + 2
    nuevo = VoxConPartes() if isinstance(viejo, VoxConPartes) else {}
    ys = sorted(set(p[1] for p in viejo))
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            sx = round(x * ca + z * sa)
            sz = round(-x * sa + z * ca)
            for y in ys:
                c = viejo.get((sx, y, sz))
                if c is not None:
                    if isinstance(nuevo, VoxConPartes):
                        nuevo.parte = viejo.partes.get((sx, y, sz), "cuerpo")
                    nuevo[(x, y, z)] = c
    if isinstance(nuevo, VoxConPartes):
        nuevo.parte = viejo.parte
    m.v = nuevo
    return m


def sello(m, r, linea, brillo, puntas=6, y=0, cz=0, salto=2):
    """Círculo mágico en el suelo: dos anillos, estrella de `puntas` y marcas de runas, del color del elemento."""
    with en_parte(m, "sello"):
        _sello(m, r, linea, brillo, puntas, y, cz, salto)


def _sello(m, r, linea, brillo, puntas=6, y=0, cz=0, salto=2):
    n = int(r * 9)
    for k in range(n):
        a = math.tau * k / n
        for rr in (r, r + 0.6):
            m.put(math.cos(a) * rr, y, cz + math.sin(a) * rr, linea)
        if k % 11 < 5:
            m.put(math.cos(a) * (r - 2.4), y, cz + math.sin(a) * (r - 2.4), brillo)
    for k in range(puntas):
        a0, a1 = math.tau * k / puntas, math.tau * (k + salto) / puntas
        tubo(m, [(math.cos(a0) * (r - 3), y, cz + math.sin(a0) * (r - 3)), (math.cos(a1) * (r - 3), y, cz + math.sin(a1) * (r - 3))], [0.5, 0.5], brillo, paso=0.4)
        m.put(math.cos(a0) * (r + 2.2), y, cz + math.sin(a0) * (r + 2.2), brillo)


def ojo_brillante(m, x, y, z, col, alto=2, ancho=2):
    m.box(x, y, z, ancho, alto, 1, col)
    m.put(x, y + alto - 1, z, (255, 255, 250))


# ============================================================================= 1. FUEGO · Tigre de Magma
def _viejo_tigre_magma():
    global ESC
    ESC = 1.6
    m = ModeloEscalado()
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
    sello(m, 30, LAVA[3], LAVA[1], 5, cz=0)
    # collar de oro con gema de rubí y hombreras de obsidiana con púas
    for k in range(60):
        a = math.tau * k / 60
        m.put(math.cos(a) * 9.5, 29 + math.sin(a) * 2, 22 + math.sin(a) * 6, (240, 190, 70) if k % 3 else (190, 130, 40))
    bola(m, 0, 27, 29, 1.8, 2, 1.2, (220, 30, 60))
    for sx in (-1, 1):
        bola(m, sx * 10, 30, 12, 4.5, 3, 6, (30, 24, 28))
        for k in range(3):
            cono(m, (sx * 11, 32, 8 + k * 4), (sx * 15, 38, 6 + k * 4), 1.4, (60, 50, 56))
    return m


# ============================================================================= 2. AGUA · Tortuga Marea
def tortuga_marea():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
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
    sello(m, 34, (60, 150, 230), (170, 235, 255), 8, salto=3)
    for k in range(24):                                          # collar de perlas
        a = math.pi * (0.15 + 0.7 * k / 23)
        bola(m, math.cos(a) * 7.5, 18 + math.sin(a) * -1, 34 + math.sin(a) * 3, 0.9, 0.9, 0.9, (246, 240, 236))
    return m


# ============================================================================= 3. HIELO · Mamut de Escarcha
def mamut_escarcha():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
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
    parte(m, "cabeza")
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
    parte(m, "trompa")
    # trompa levantada
    pts = curva((0, HY - 3, HZ + 8), (0, HY - 18, HZ + 18), (0, HY - 6, HZ + 25), 16)
    tubo(m, pts, [4.2 - i * 0.14 for i in range(len(pts))], lambda x, y, z: degradado(PELO, 0.45 + h(x, y, z) * 0.2))
    parte(m, "cabeza")
    # colmillos de hielo enormes y curvos
    for sx in (-1, 1):
        pts = curva((sx * 5, HY - 6, HZ + 6), (sx * 12, HY - 22, HZ + 24), (sx * 6, HY - 4, HZ + 34), 18)
        tubo(m, pts, [2.6 - i * 0.12 for i in range(len(pts))], lambda x, y, z: degradado(HIELO, 0.1 + h(x, y, z) * 0.5))
    parte(m, "cuerpo")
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
    sello(m, 32, (110, 200, 245), (230, 250, 255), 6)
    parte(m, "cabeza")
    for k in range(7):                                           # corona de hielo
        a = math.pi * (0.1 + 0.8 * k / 6)
        cono(m, (math.cos(a) * 7, HY + 10, HZ - 2 + math.sin(a) * 4), (math.cos(a) * 9, HY + 17 + (k % 2) * 4, HZ - 3 + math.sin(a) * 5), 1.6,
             lambda x, y, z: degradado(HIELO, (y - HY - 10) / 10))
    rnd3 = random.Random(19)
    parte(m, "suelo")
    # suelo de hielo agrietado
    for x in range(-34, 35):
        for z in range(-34, 35):
            if (x / 34) ** 2 + (z / 34) ** 2 < 1 and h(x, 0, z) > 0.08:
                grieta = abs(math.sin(x * 0.3 + z * 0.17) + math.sin(z * 0.29 - x * 0.11)) < 0.07
                m.put(x, -1, z, (90, 170, 230) if grieta else ((214, 236, 250) if h(x // 3, 0, z // 3) > 0.5 else (190, 220, 244)))
    parte(m, "cabeza")
    # armadura de hielo en la frente y en el lomo
    bola(m, 0, HY + 4, HZ + 5, 7, 4, 3, lambda x, y, z: degradado(HIELO, 0.2 + h(x, y, z) * 0.4))
    parte(m, "cuerpo")
    for sx in (-1, 1):
        for i in range(4):
            bola(m, sx * 13, 34 + i * 2, 12 - i * 9, 3, 6, 5, lambda x, y, z: degradado(HIELO, 0.3 + h(x, y, z) * 0.4))
    # carámbanos colgando del pelo de la panza
    for i in range(26):
        x, z = rnd3.uniform(-12, 12), rnd3.uniform(-16, 16)
        cono(m, (x, 16, z), (x, 16 - rnd3.uniform(3, 7), z), 0.9, HIELO[1])
    parte(m, "aliento")
    # aliento congelado que sale de la trompa
    for k in range(18):
        c = (rnd3.uniform(-4, 4), HY - 6 + rnd3.uniform(-3, 3) - k * 0.4, HZ + 26 + k * 0.9)
        r = 1.2 + k * 0.18
        bola(m, *c, r, r, r, lambda x, y, z: HIELO[0] if h(x, y, z) > 0.4 else HIELO[1], solo_si=lambda x, y, z, k=k: h(x, y, z, 5) > k / 26)
    parte(m, "ventisca")
    # ventisca: copos girando alrededor
    for k in range(160):
        t = k / 160
        a = t * math.tau * 3
        r = 26 + math.sin(t * 9) * 4
        m.put(math.cos(a) * r + rnd3.uniform(-5, 5), 6 + t * 60 + rnd3.uniform(-4, 4), math.sin(a) * r + rnd3.uniform(-5, 5), HIELO[0] if k % 3 else HIELO[1])
    return m


# ============================================================================= 4. TIERRA · Rinoceronte Monolito
def rinoceronte_monolito():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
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
    sello(m, 32, AMBAR[3], AMBAR[1], 4, cz=2, salto=1)
    for k in range(3):                                           # anillos de oro en el cuerno
        y0 = HY + 6 + k * 5
        bola(m, 0, y0, HZ + 15 + k * 2, 4.6 - k, 0.8, 4.6 - k, (240, 200, 90))
    return m


# ============================================================================= 5. NATURALEZA · Ciervo Ancestral
def ciervo_ancestral():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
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
    sello(m, 28, (70, 140, 60), (200, 255, 150), 5)
    for k in range(40):                                          # flores en el anillo
        a = math.tau * k / 40
        m.put(math.cos(a) * 30.5, 1, math.sin(a) * 30.5, FLOR[k % 4])
    rnd2 = random.Random(55)
    for i in range(22):                                          # luciérnagas
        bola(m, rnd2.uniform(-24, 24), rnd2.uniform(10, 70), rnd2.uniform(-22, 24), 0.7, 0.7, 0.7, (230, 255, 140))
    bola(m, 0, HY + 3, HZ + 7, 1, 1.5, 0.6, (160, 255, 160))   # runa en la frente
    return m


# ============================================================================= 6. ELÉCTRICO · Pantera del Trueno
def pantera_trueno():
    global ESC
    ESC = 1.55
    m = ModeloEscalado()
    PIEL = [(46, 54, 86), (34, 40, 66), (62, 72, 108)]
    RAYO = [(255, 255, 250), (220, 245, 255), (120, 220, 255), (70, 150, 255)]
    NUBE = [(30, 32, 46), (50, 54, 72), (82, 88, 112)]
    ACERO = [(180, 188, 206), (130, 138, 160)]
    rnd = random.Random(41)

    def piel(x, y, z):
        # venas de rayo que recorren el cuerpo como cicatrices brillantes
        zz = (z + 100) % 11
        zig = abs(zz - 5.5) * 0.9
        if abs((y + zig + x * 0.3) % 10 - 5) < 0.45 and y > 14:
            return RAYO[2] if h(x, y, z) > 0.3 else RAYO[1]
        return PIEL[int(h(x, y, z) * 2.9)]

    # suelo: roca partida y sello
    sello(m, 32, RAYO[3], RAYO[1], 6, cz=4)
    for i in range(9):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(14, 26)
        bola(m, math.cos(a) * r, 1.5, 4 + math.sin(a) * r, rnd.uniform(2, 3.5), rnd.uniform(1.5, 3), rnd.uniform(2, 3.5), (36, 34, 46))
    # cuerpo poderoso: pecho alto, lomo que baja
    bola(m, 0, 27, -6, 10, 9.5, 17, piel)
    bola(m, 0, 31, 10, 12, 12, 10, piel)
    bola(m, 0, 26, -18, 9.5, 9, 7.5, piel)
    # patas gruesas con garras de acero
    for sx, zz in ((-1, 14), (1, 14), (-1, -17), (1, -17)):
        tubo(m, [(sx * 8, 26, zz), (sx * 9.5, 13, zz + 2), (sx * 9.5, 3, zz + 3)], [5.2, 4.3, 4], piel)
        bola(m, sx * 9.5, 2, zz + 5, 4.6, 2.2, 5.2, PIEL[1])
        for g in (-2.4, 0, 2.4):
            tubo(m, [(sx * 9.5 + g, 2.5, zz + 9), (sx * 9.5 + g, 1.5, zz + 12), (sx * 9.5 + g, 0, zz + 13)], [0.9, 0.7, 0.4], ACERO[0])
    # melena de nubes de tormenta sobre lomo y hombros, con rayos adentro
    for i in range(16):
        t = i / 15
        c = (rnd.uniform(-7, 7), 38 + math.sin(t * math.pi) * 6 + rnd.uniform(-1, 2), 16 - t * 32)
        r = rnd.uniform(5, 8) * (1.2 if t < 0.4 else 1)
        bola(m, *c, r * 1.15, r * 0.85, r, lambda x, y, z, cy=c[1]: RAYO[2] if h(x, y, z, 6) > 0.95 else
             (NUBE[2] if y > cy + 2.5 else NUBE[int(h(x, y, z) * 1.99)]))
    for i in range(9):
        p0 = (rnd.uniform(-8, 8), rnd.uniform(40, 48), rnd.uniform(-16, 18))
        zigzag(m, p0, (p0[0] * 2.2 + (6 if p0[0] > 0 else -6), p0[1] + rnd.uniform(2, 5), p0[2] - rnd.uniform(3, 7)), RAYO[0], rnd, 4, 0.7, 1.6)
    # cabeza enorme rugiendo, con máscara de acero y cuchillas hacia atrás
    HY, HZ = 40, 24
    bola(m, 0, HY, HZ, 9, 8.5, 8.5, piel)
    bola(m, 0, HY - 2, HZ + 8, 6, 4, 4.5, PIEL[2])                        # hocico
    m.box(-1, HY + 1, HZ + 12, 3, 1, 1, (16, 16, 26))                     # nariz
    # mandíbula abierta con lengua y brasa eléctrica
    bola(m, 0, HY - 9, HZ + 6, 5.5, 2.2, 5, PIEL[1])
    m.box(-4, HY - 8, HZ + 4, 8, 3, 7, (70, 14, 30))
    m.box(-3, HY - 7, HZ + 5, 6, 1, 5, RAYO[2])
    # colmillos de sable enormes
    for sx in (-1, 1):
        tubo(m, [(sx * 3.5, HY - 4, HZ + 10), (sx * 3.6, HY - 11, HZ + 11), (sx * 3.2, HY - 16, HZ + 10)], [1.4, 1, 0.4], (246, 244, 236))
    # ojos furiosos blancos con ceja de acero
    for sx in (-1, 1):
        x = 4 if sx > 0 else -7
        m.box(x, HY + 2, HZ + 8, 3, 2, 1, RAYO[0])
        m.box(x + (2 if sx > 0 else 0), HY + 2, HZ + 8, 1, 1, 1, RAYO[2])
        cono(m, (sx * 3, HY + 5, HZ + 8), (sx * 9, HY + 8, HZ + 3), 1.4, ACERO[1])
    # máscara: placa de acero en la frente con cuchillas que salen hacia atrás (corona de trueno)
    bola(m, 0, HY + 6, HZ + 4, 5, 2.4, 5, ACERO[0])
    for i in range(7):
        a = (i - 3) * 0.32
        cono(m, (math.sin(a) * 5, HY + 7, HZ + 2), (math.sin(a) * 13, HY + 14 + (3 - abs(i - 3)) * 2.2, HZ - 12), 1.6,
             lambda x, y, z: RAYO[1] if y > HY + 16 else ACERO[int(h(x, y, z) * 1.99)])
    # orejas rasgadas
    for sx in (-1, 1):
        cono(m, (sx * 7, HY + 5, HZ - 1), (sx * 11, HY + 12, HZ - 5), 2.4, piel)
    # cola larga que termina en hoja de rayo
    cola = curva((0, 28, -25), (0, 34, -42), (0, 48, -46), 16)
    tubo(m, cola, [2.6 - k * 0.1 for k in range(len(cola))], piel)
    zigzag(m, cola[-1], (0, 62, -50), RAYO[0], rnd, 4, 1.4, 2)
    return m


# ============================================================================= 7. LUZ · Águila del Alba
def aguila_alba():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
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
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    ESCAM = [(56, 34, 78), (40, 24, 58), (70, 44, 100), (28, 18, 40)]
    VIENTRE = (120, 80, 150)
    RUNA = [(255, 200, 255), (236, 110, 255), (170, 60, 230)]

    def escamas(x, y, z):
        if (round(x) + round(y) * 2 + round(z)) % 11 == 0 and h(x, y, z, 3) > 0.35:
            return RUNA[2] if h(x, y, z, 4) > 0.3 else RUNA[1]            # rombos de runas que brillan entre las escamas
        k = (x * 3 + y * 5 + z * 7) % 6
        if k == 0 and h(x, y, z) > 0.6:
            return ESCAM[2]
        return ESCAM[int(h(x // 2, y // 2, z // 2) * 1.99) + (1 if k > 3 else 0)]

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
        ux, uy, uz = x / ESC, y / ESC, z / ESC
        if uz > HZ + 2 and 14 < uy < HY - 12 and abs(ux) < 3:
            m.v[(x, y, z)] = VIENTRE if y % 2 else vx.shade(VIENTRE, 0.85)
    # orbes de vacío flotando alrededor
    for i in range(5):
        a = math.tau * i / 5 + 0.4
        c = (math.cos(a) * 22, 26 + (i % 2) * 10, math.sin(a) * 18)
        bola(m, *c, 2.6, 2.6, 2.6, lambda x, y, z, c=c: RUNA[0] if math.dist((x, y, z), c) < 1.2 else (10, 4, 18))
        for k in range(16):
            b = math.tau * k / 16
            m.put(round(c[0] + math.cos(b) * 4), round(c[1] + math.sin(b) * 4), round(c[2]), RUNA[2])
    sello(m, 28, RUNA[2], RUNA[0], 5, salto=2)
    for k in range(5):                                           # corona oscura sobre la cabeza
        a = math.pi * (0.15 + 0.7 * k / 4)
        cono(m, (math.cos(a) * 4, HY + 11, HZ + 5 + math.sin(a) * 2), (math.cos(a) * 5, HY + 16 + (k % 2) * 3, HZ + 4), 1, (200, 170, 230))
    return m


def triangulo(m, a, b, c, fn, grosor=1):
    """Rellena un triángulo (membranas de alas, pétalos, velos). El grosor va a lo largo de la normal del triángulo
    (no solo en z) y es de al menos 2: así la membrana tiene cuerpo y se ve también de canto, desde cualquier lado."""
    n = int(max(math.dist(a, b), math.dist(a, c), math.dist(b, c)) * 2) + 2
    e1 = tuple(b[k] - a[k] for k in range(3)); e2 = tuple(c[k] - a[k] for k in range(3))
    nr = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
    ln = math.sqrt(sum(k * k for k in nr)) or 1.0
    nr = tuple(k / ln for k in nr)
    T = max(float(grosor), 2.0)
    capas = [(-T / 2 + 0.5 * i) for i in range(int(T / 0.5) + 1)]
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = i / n, j / n
            w = 1 - u - v
            p = tuple(a[k] * w + b[k] * u + c[k] * v for k in range(3))
            for g in capas:
                q = (round(p[0] + nr[0] * g), round(p[1] + nr[1] * g), round(p[2] + nr[2] * g))
                m.put(*q, fn(*q))


# ============================================================================= 2b. AGUA (otra) · Orca de la Marejada
def orca_marejada():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    NEGRO, NEGRO2, BLANCO, GRIS = (30, 34, 46), (44, 50, 66), (240, 246, 250), (150, 160, 176)
    AGUA = [(250, 255, 255), (170, 232, 255), (90, 190, 250), (44, 130, 220), (24, 80, 170)]
    # columna vertebral: sale del agua en diagonal, la cabeza arriba y adelante
    espina = curva((0, 6, -26), (0, 14, -2), (0, 52, 14), 30)
    radios = [2.5 + 9.5 * math.sin(math.pi * min(1, 0.15 + i / 30 * 0.95)) for i in range(31)]
    for i, (c, r) in enumerate(zip(espina, radios)):
        def piel(x, y, z, c=c, r=r, i=i):
            arriba = (y - c[1]) + (z - c[2]) * 0.35
            if arriba < -r * 0.25:
                return BLANCO                                   # vientre blanco
            if 10 < i < 17 and arriba > r * 0.55 and abs(x) < 5:
                return GRIS                                     # silla gris detrás de la aleta
            return NEGRO2 if h(x, y, z) < 0.2 else NEGRO
        bola(m, c[0], c[1], c[2], r, r * 0.92, r * 1.1, piel)
    hx, hy, hz = espina[-4]
    # mancha blanca detrás del ojo, ojo y boca con dientes
    for sx in (-1, 1):
        bola(m, sx * 7.5, hy + 3, hz - 2, 1.5, 2.2, 4, BLANCO)
        ojo_brillante(m, sx * 8 - (1 if sx < 0 else 0), hy + 1, hz + 3, (120, 230, 255), 2, 1)
    for z in range(round(hz + 2), round(hz + 8)):                # boca: línea oscura con dientes blancos
        d = (z - hz - 2) * 0.5
        for sx in (-1, 1):
            m.put(sx * (6 - d) - (1 if sx < 0 else 0), hy - 3 - d * 0.5, z, (90, 20, 40))
            if z % 2 == 0:
                m.put(sx * (6 - d) - (1 if sx < 0 else 0), hy - 2 - d * 0.5, z, BLANCO)
    # aleta dorsal alta y curva
    base = espina[14]
    aleta = curva((0, base[1] + 9, base[2] + 3), (0, base[1] + 22, base[2] - 1), (0, base[1] + 30, base[2] - 10), 14)
    tubo(m, aleta, [3.5 - k * 0.2 for k in range(len(aleta))], NEGRO)
    # aletas pectorales
    for sx in (-1, 1):
        p0 = espina[19]
        tubo(m, [(sx * 9, p0[1] - 5, p0[2]), (sx * 20, p0[1] - 12, p0[2] + 4)], [3, 1.4], NEGRO2)
    # cola con aletas horizontales (bajo el agua, asomando)
    for sx in (-1, 1):
        tubo(m, [(0, 9, -33), (sx * 9, 13, -40), (sx * 14, 17, -42)], [2.5, 2, 1], NEGRO)
    # ola gigante detrás: media luna que sube y se curva hacia adelante, con espuma en la cresta
    for k in range(120):
        a = math.pi * (0.05 + 0.9 * k / 119)                    # de un lado a otro, por detrás
        x, zb = math.cos(a) * 30, -10 - math.sin(a) * 16
        alto = 22 + 18 * math.sin(a)                             # más alta al medio
        for y in range(0, round(alto)):
            t = y / alto
            z = zb + (t ** 3) * 12                               # se curva hacia adelante arriba
            for g in range(3):
                q = (round(x), y, round(z - g))
                m.put(*q, degradado(AGUA, 0.95 - t * 0.85 + h(*q) * 0.12))
        for g in range(3):                                       # cresta de espuma colgando
            m.put(round(x), round(alto) - g, round(zb + 12 + g), AGUA[0])
    # agua a los pies: charco revuelto alrededor
    for x in range(-24, 25):
        for z in range(-28, 22):
            if (x / 24) ** 2 + ((z + 3) / 25) ** 2 < 1:
                m.put(x, 0, z, degradado(AGUA, 0.55 + h(x, 0, z) * 0.45))
                if h(x, 1, z) > 0.965:
                    m.put(x, 1, z, AGUA[0])
    rnd = random.Random(3)
    for i in range(40):                                          # salpicaduras
        a = rnd.uniform(0, math.tau); r = rnd.uniform(18, 34)
        m.put(round(math.cos(a) * r), round(rnd.uniform(10, 30)), round(-6 + math.sin(a) * r), AGUA[rnd.randint(0, 1)])
    return m


# ============================================================================= 8b. OSCURIDAD (otra) · Murciélago del Eclipse
def murcielago_eclipse():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    PELO = [(58, 40, 80), (46, 30, 66), (72, 52, 98)]
    RUFF = [(120, 96, 150), (100, 78, 130)]
    MEMB = [(70, 30, 96), (52, 20, 76), (90, 40, 120)]
    BRILLO = [(255, 210, 255), (236, 110, 255), (170, 60, 230)]
    HUESO = (36, 24, 50)

    def pelo(x, y, z):
        return PELO[int(h(x, y, z) * 2.9)]

    # roca de cristal negro donde se para
    bola(m, 0, 3, 0, 12, 4, 10, lambda x, y, z: (30, 22, 40) if h(x, y, z) > 0.2 else (60, 40, 80))
    for i in range(6):
        a = math.tau * i / 6 + 0.3
        cono(m, (math.cos(a) * 8, 4, math.sin(a) * 7), (math.cos(a) * 12, 12 + (i % 2) * 4, math.sin(a) * 10), 2,
             lambda x, y, z: degradado(BRILLO, 0.4 + (12 - y) / 14))
    # patas traseras con garras agarrando la roca
    for sx in (-1, 1):
        tubo(m, [(sx * 4, 20, 0), (sx * 5, 13, 2), (sx * 5, 8, 3)], [3, 2.4, 2], pelo)
        for g in (-1, 0, 1):
            m.box(sx * 5 + g, 6, 5, 1, 2, 2, (230, 220, 240))
    # cuerpo erguido con gorguera de pelo claro en el pecho
    bola(m, 0, 28, 0, 8, 11, 7, pelo)
    bola(m, 0, 33, 4, 7.5, 6, 4.5, lambda x, y, z: RUFF[int(h(x, y // 2, z) * 1.9)])
    # cabeza con orejas enormes
    HY, HZ = 44, 2
    bola(m, 0, HY, HZ, 7, 6.5, 6.5, pelo)
    bola(m, 0, HY - 2, HZ + 6, 3.5, 2.6, 2, PELO[2])            # hocico
    m.box(-1, HY - 1, HZ + 8, 3, 2, 1, (200, 120, 160))         # nariz de hoja
    for x in (-5, 3):
        ojo_brillante(m, x, HY + 1, HZ + 6, BRILLO[1], 2, 3)
    for x in (-3, 2):
        m.box(x, HY - 5, HZ + 7, 1, 2, 1, (250, 244, 255))       # colmillos
    m.box(-3, HY - 4, HZ + 7, 6, 1, 1, (40, 10, 30))
    for sx in (-1, 1):
        oreja = [(sx * 4, HY + 4, HZ - 1), (sx * 8, HY + 12, HZ - 2), (sx * 10, HY + 20, HZ - 4)]
        tubo(m, oreja, [3.2, 2.4, 0.8], pelo)
        tubo(m, [(sx * 4.5, HY + 6, HZ + 1), (sx * 8, HY + 13, HZ)], [1.4, 0.8], (190, 110, 170))   # interior rosado
    # alas abiertas como una capa: brazo, dedos y membrana con estrellas
    def membrana(x, y, z):
        k = h(x, y, z, 5)
        if k > 0.965:
            return BRILLO[0]                                    # estrellas en la membrana
        return MEMB[int(h(x // 3, y // 3, z, 1) * 2.9)]
    for sx in (-1, 1):
        hombro, codo, muneca = (sx * 7, 34, -1), (sx * 17, 44, -2), (sx * 26, 50, -3)
        tubo(m, [hombro, codo, muneca], [2.4, 1.8, 1.5], HUESO)
        m.box(round(muneca[0]) - 1, round(muneca[1]) + 1, round(muneca[2]), 2, 3, 1, (230, 220, 240))   # garra del pulgar
        dedos = [(sx * 46, 52, -6), (sx * 48, 36, -6), (sx * 42, 20, -5), (sx * 30, 10, -4)]
        anterior = muneca
        borde = [(sx * 46, 52, -6)]
        for d in dedos:
            tubo(m, [muneca, d], [1.2, 0.7], HUESO)
        puntos = [codo, muneca] + dedos + [(sx * 10, 12, -2), (sx * 6, 22, -1), hombro]
        # membrana: abanico de triángulos entre la muñeca y cada par de dedos, y entre el último dedo y el cuerpo
        triangulo(m, hombro, codo, muneca, membrana, 2)
        for a, b in zip(dedos, dedos[1:]):
            # borde festoneado: el punto medio se mete hacia la muñeca
            medio = tuple(a[k] * 0.5 + b[k] * 0.5 + (muneca[k] - (a[k] * 0.5 + b[k] * 0.5)) * 0.18 for k in range(3))
            triangulo(m, muneca, a, medio, membrana, 2)
            triangulo(m, muneca, medio, b, membrana, 2)
        triangulo(m, muneca, dedos[-1], (sx * 6, 22, -1), membrana, 2)
        triangulo(m, muneca, (sx * 6, 22, -1), hombro, membrana, 2)
    # eclipse detrás: disco negro con corona violeta
    for y in range(28, 76):
        for x in range(-24, 25):
            d = math.dist((x, y), (0, 54))
            if d < 15:
                m.put(x, y, -14, (8, 4, 14))
            elif d < 17.5:
                m.put(x, y, -14, BRILLO[0] if d < 16 else BRILLO[1])
            elif d < 21 and h(x, y, 0) > 0.55 - (21 - d) * 0.1:
                m.put(x, y, -14, BRILLO[2])
    sello(m, 22, BRILLO[2], BRILLO[0], 5)
    return m


def base_orto(d):
    """Dos vectores perpendiculares a d (para armar anillos alrededor de una dirección)."""
    n = math.sqrt(sum(c * c for c in d)); d = tuple(c / n for c in d)
    a = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
    u = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    nu = math.sqrt(sum(c * c for c in u)); u = tuple(c / nu for c in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    return d, u, v


def zigzag(m, a, b, col, rnd, saltos=7, r=0.8, desvio=3.0):
    """Rayo quebrado de a a b."""
    pts = [a]
    for i in range(1, saltos):
        t = i / saltos
        pts.append(tuple(a[k] + (b[k] - a[k]) * t + rnd.uniform(-desvio, desvio) for k in range(3)))
    pts.append(b)
    tubo(m, pts, [r] * len(pts), col, paso=0.3)


LAVA = [(255, 250, 210), (255, 220, 80), (255, 150, 30), (230, 70, 20), (150, 30, 20)]
LLAMAS = [(255, 252, 225), (255, 228, 100), (255, 160, 40), (230, 70, 30), (170, 30, 40)]


# ============================================================================= FUEGO 2 · Gólem Volcán
def _viejo_golem_volcan():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    OBS = [(46, 38, 44), (62, 50, 56), (34, 28, 34), (80, 64, 66)]

    def roca(x, y, z):
        f = math.sin(x * 0.45 + y * 0.32) + math.sin(z * 0.55 - y * 0.41) + math.sin((x + z) * 0.3)
        if abs(f) < 0.22:
            return degradado(LAVA, 0.2 + abs(f) * 2.5)        # grietas de lava
        return OBS[int(h(x // 2, y // 2, z // 2) * 3.99)]

    # piernas
    for sx in (-1, 1):
        tubo(m, [(sx * 8, 32, 0), (sx * 11, 17, 3), (sx * 11, 4, 2)], [7, 6, 6.5], roca)
        bola(m, sx * 11, 2.5, 5, 7.5, 3, 8.5, OBS[2])
        for t in (-4, 0, 4):
            m.box(sx * 11 + t - 1, 0, 12, 2, 3, 2, LAVA[2])
    # torso macizo con núcleo de magma en el pecho
    bola(m, 0, 44, 0, 15, 14, 11, roca)
    bola(m, 0, 34, 0, 11, 6, 9, roca)
    for k in range(80):
        a = math.tau * k / 80
        for rr in (4.5, 5.2):
            m.put(math.cos(a) * rr, 46 + math.sin(a) * rr, 11, LAVA[3])
    bola(m, 0, 46, 10, 4, 4, 2, lambda x, y, z: degradado(LAVA, math.dist((x, y), (0, 46)) / 4.5))
    # hombros-volcán con cráteres en erupción
    for sx in (-1, 1):
        bola(m, sx * 17, 54, 0, 9, 7, 9, roca)
        for y in range(56, 70):                                   # cono de volcán macizo con cráter
            t = (y - 56) / 14
            rr = 10 - t * 5.5
            bola(m, sx * 17, y, 0, rr, 0.6, rr, roca, solo_si=lambda x, yy, z, rr=rr, sx=sx: math.dist((x, z), (sx * 17, 0)) > rr - 3.2 or yy < 66)
        bola(m, sx * 17, 68, 0, 5.6, 1.6, 5.6, lambda x, y, z: degradado(LAVA, 0.1 + h(x, y, z) * 0.4))   # lava en el cráter
        for k in range(6):                                          # ríos de lava bajando por la ladera
            ang = math.tau * k / 6 + 0.4
            for y in range(57, 68):
                rr = 10 - (y - 56) / 14 * 5.5
                m.put(sx * 17 + math.cos(ang) * rr, y, math.sin(ang) * rr, LAVA[2 if y % 3 else 1])
        # erupción: chorro de lava, bombas de lava y humo
        rnd = random.Random(30 + sx)
        tubo(m, [(sx * 17, 70, 0), (sx * 18, 80, -1), (sx * 20, 87, -3)], [2.4, 1.8, 1.2], lambda x, y, z: degradado(LAVA, (y - 68) / 22))
        for i in range(9):
            c = (sx * 17 + rnd.uniform(-9, 9), rnd.uniform(74, 94), rnd.uniform(-8, 6))
            bola(m, *c, 1.4, 1.4, 1.4, LAVA[rnd.randint(1, 3)])
        for i in range(7):
            c = (sx * (16 + i * 1.5) + rnd.uniform(-3, 3), 90 + i * 3, -4 - i * 1.5)
            r = 2.5 + i * 0.5
            bola(m, *c, r, r * 0.8, r, lambda x, y, z: (90, 84, 88) if h(x, y, z) > 0.35 else (120, 112, 116))
    # brazos colgando con puños de magma
    for sx in (-1, 1):
        tubo(m, [(sx * 20, 52, 2), (sx * 25, 38, 4), (sx * 25, 26, 8)], [6, 5.5, 5.5], roca)
        bola(m, sx * 25, 20, 9, 7.5, 7, 7.5, lambda x, y, z: degradado(LAVA, 0.15 + h(x, y, z) * 0.35) if z > 12 else roca(x, y, z))
    # cabeza hundida entre los hombros: ojos y boca de fuego
    bola(m, 0, 60, 7, 7, 6, 6, roca)
    m.box(-5, 61, 13, 3, 2, 1, LAVA[0]); m.box(2, 61, 13, 3, 2, 1, LAVA[0])
    m.box(-6, 63, 13, 4, 1, 1, OBS[2]); m.box(2, 63, 13, 4, 1, 1, OBS[2])
    m.box(-4, 56, 13, 8, 2, 1, LAVA[2])
    for x in (-3, -1, 1, 3):
        m.put(x, 57, 13, (240, 236, 220))
    # cuernos de obsidiana
    for sx in (-1, 1):
        cono(m, (sx * 5, 64, 5), (sx * 10, 72, 2), 2.2, OBS[3])
    # charco de lava a los pies
    for x in range(-24, 25):
        for z in range(-14, 22):
            if (x / 24) ** 2 + ((z - 4) / 18) ** 2 < 1 and h(x, 0, z) > 0.15:
                m.v[(round(x * ESC), 0, round(z * ESC))] = degradado(LAVA, 0.3 + h(x, 1, z) * 0.6)
    return m


# ============================================================================= FUEGO 3 · Fénix Carmesí
def _viejo_fenix_carmesi():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    ROJO = [(210, 44, 44), (180, 30, 40), (236, 80, 50)]
    ORO = (255, 206, 80)

    def plumaje(x, y, z):
        return ROJO[int(h(x, y, z) * 2.9)]

    # cuerpo erguido, pecho dorado
    bola(m, 0, 34, 0, 7, 10, 7, plumaje)
    bola(m, 0, 33, 4, 5, 7, 4, lambda x, y, z: ORO if y % 2 else (255, 230, 140))
    # cuello y cabeza
    tubo(m, [(0, 42, 1), (0, 48, 4)], [5, 4.2], plumaje)
    HY, HZ = 51, 5
    bola(m, 0, HY, HZ, 5, 5, 5.5, plumaje)
    tubo(m, [(0, HY - 1, HZ + 4), (0, HY - 2, HZ + 8), (0, HY - 4, HZ + 9)], [2, 1.4, 0.6], ORO)
    for x in (-4, 3):
        ojo_brillante(m, x, HY + 1, HZ + 3, (255, 250, 200), 2, 2)
        m.box(x, HY + 3, HZ + 3, 2, 1, 1, (255, 140, 30))
    # cresta de llamas en la cabeza
    for i in range(7):
        b = (0, HY + 3, HZ - 1 - i * 0.8)
        cono(m, b, (0, HY + 10 + (3 - abs(i - 3)) * 2, HZ - 5 - i * 1.6), 2, lambda x, y, z, by=HY + 3: degradado(LLAMAS, (y - by) / 12))
    # alas de fuego levantadas: plumas que pasan de rojo a llama blanca en la punta
    for sx in (-1, 1):
        brazo = [(sx * 6, 38, -1), (sx * 16, 48, -3), (sx * 26, 58, -5), (sx * 32, 68, -7)]
        tubo(m, brazo, [2.8, 2.4, 2, 1.4], plumaje)
        for i in range(20):
            t = i / 19
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 14 + t * 14
            ang = math.radians(-60 + t * 95)
            punta = (base[0] + sx * math.cos(ang) * largo * 0.8, base[1] + math.sin(ang) * largo, base[2] - 3 - t * 3)
            tubo(m, [base, punta], [1.6, 0.8],
                 lambda x, y, z, b=base, p=punta: degradado(LLAMAS, 1.0 - min(1, math.dist((x, y, z), b) / max(1, math.dist(b, p)))))
    # cola de plumas largas que cae en curva y termina en llamas
    for i in range(5):
        dx = (i - 2) * 4
        pts = curva((dx * 0.3, 27, -5), (dx, 14, -20), (dx * 1.6, 4 + abs(i - 2) * 3, -34), 14)
        tubo(m, pts, [1.8 - k * 0.07 for k in range(len(pts))], lambda x, y, z: degradado(LLAMAS, 0.85 - (z + 34) / 60))
        cono(m, pts[-1], (dx * 1.8, 14 + abs(i - 2) * 3, -38), 2.8, lambda x, y, z: degradado(LLAMAS, (y - 4) / 14))
    # patas con garras doradas y un anillo de fuego debajo (vuela sobre él)
    for sx in (-1, 1):
        tubo(m, [(sx * 3, 25, 1), (sx * 3, 19, 3)], [1.6, 1.2], ORO)
        for g in (-1, 0, 1):
            m.box(sx * 3 + g, 18, 4, 1, 1, 2, (120, 60, 20))
    for k in range(14):                                         # estallido de llamas debajo: vuela sobre su propio fuego
        a = math.tau * k / 14
        base = (math.cos(a) * 3, 14, math.sin(a) * 3)
        punta = (math.cos(a) * 11, 3 + (k % 3) * 2, math.sin(a) * 11)
        cono(m, base, punta, 2.4, lambda x, y, z: degradado(LLAMAS, 0.15 + (14 - y) / 16))
    cono(m, (0, 16, 0), (0, 2, 0), 4, lambda x, y, z: degradado(LLAMAS, (16 - y) / 16))
    sello(m, 20, (230, 90, 30), (255, 220, 110), 5)
    return m


# ============================================================================= ELÉCTRICO 2 · Dragón de la Tormenta
def dragon_tormenta():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    ESCAMA = [(46, 60, 130), (36, 46, 110), (60, 80, 160)]
    VIENTRE = (240, 214, 90)
    RAYO = [(255, 255, 240), (255, 246, 150), (255, 222, 60), (130, 220, 255)]
    NUBE = [(70, 76, 96), (96, 102, 124), (130, 136, 156), (56, 60, 78)]
    rnd = random.Random(12)
    # nubes de tormenta abajo
    for i in range(10):
        c = (rnd.uniform(-22, 22), rnd.uniform(3, 8), rnd.uniform(-18, 14))
        r = rnd.uniform(4, 7)
        bola(m, *c, r * 1.3, r * 0.7, r, lambda x, y, z, cy=c[1]: NUBE[2] if y > cy + 2 else (NUBE[3] if y < cy - 2 else NUBE[int(h(x, y, z) * 1.99)]))
    # cuerpo de serpiente que serpentea por el aire saliendo de las nubes
    ctrl = [(-12, 6, -10), (-20, 22, 6), (-4, 32, 14), (14, 40, 0), (10, 58, -14), (-6, 66, -4), (2, 76, 10)]
    pts = []
    for i in range(len(ctrl) - 2):
        a = ctrl[i] if i == 0 else tuple((ctrl[i][k] + ctrl[i + 1][k]) / 2 for k in range(3))
        c = tuple((ctrl[i + 1][k] + ctrl[i + 2][k]) / 2 for k in range(3)) if i < len(ctrl) - 3 else ctrl[-1]
        pts += curva(a, ctrl[i + 1], c, 14)[:-1]
    pts.append(ctrl[-1])
    n = len(pts)
    for i, p in enumerate(pts):
        r = 2 + 4.2 * math.sin(math.pi * min(1, 0.1 + i / n))
        def piel(x, y, z, p=p, r=r):
            if y < p[1] - r * 0.45:
                return VIENTRE if (round(z) % 2) else (220, 190, 70)
            return ESCAMA[int(h(x, y, z) * 2.9)]
        bola(m, p[0], p[1], p[2], r, r, r, piel)
        if i % 3 == 0 and 4 < i < n - 8:                                   # aletas dorsales eléctricas
            cono(m, (p[0], p[1] + r - 0.5, p[2]), (p[0], p[1] + r + 4, p[2] - 1), 1.4, lambda x, y, z: RAYO[3] if y % 2 else RAYO[0])
    # patas pequeñas con garras
    for idx in (n // 4, n // 2 + 6):
        p = pts[idx]
        for sx in (-1, 1):
            tubo(m, [p, (p[0] + sx * 6, p[1] - 5, p[2] + 2)], [1.6, 1.2], ESCAMA[1])
            m.box(p[0] + sx * 6 - 1, p[1] - 6, p[2] + 2, 2, 1, 2, RAYO[2])
    # cabeza de dragón oriental
    hx, hy, hz = pts[-1]
    bola(m, hx, hy, hz + 2, 5.5, 4.5, 6, lambda x, y, z: ESCAMA[int(h(x, y, z) * 2.9)])
    bola(m, hx, hy - 1.5, hz + 8, 4, 2.6, 4, ESCAMA[2])
    m.box(hx - 3, hy - 4, hz + 6, 6, 1, 5, (110, 20, 40))
    for x in (-3, 2):
        m.box(hx + x, hy - 4, hz + 11, 1, 2, 1, WHITE)
    for x in (-4, 3):
        ojo_brillante(m, hx + x, hy + 1, hz + 6, RAYO[1], 2, 2)
    for sx in (-1, 1):                                                    # cuernos y bigotes largos
        tubo(m, [(hx + sx * 3, hy + 3, hz), (hx + sx * 6, hy + 9, hz - 4), (hx + sx * 7, hy + 13, hz - 9)], [1.4, 1, 0.6], (230, 220, 200))
        bigote = curva((hx + sx * 3, hy - 1, hz + 10), (hx + sx * 14, hy - 2, hz + 12), (hx + sx * 18, hy - 10, hz + 2), 12)
        tubo(m, bigote, [0.6] * len(bigote), RAYO[2])
    # melena de rayos en la nuca
    for i in range(8):
        a = math.pi * (0.1 + 0.8 * i / 7)
        zigzag(m, (hx + math.cos(a) * 4, hy + math.sin(a) * 3, hz - 2), (hx + math.cos(a) * 12, hy + math.sin(a) * 9, hz - 10), RAYO[0], rnd, 4, 0.6, 1.5)
    # rayos que caen de las nubes al suelo
    for i in range(4):
        a = (rnd.uniform(-28, 28), 8, rnd.uniform(-20, 16))
        zigzag(m, a, (a[0] + rnd.uniform(-4, 4), -2, a[2] + rnd.uniform(-4, 4)), RAYO[0], rnd, 5, 0.7, 2)
    # orbe de trueno entre las garras delanteras
    p = pts[n // 2 + 6]
    c = (p[0] + 2, p[1] - 9, p[2] + 6)
    bola(m, *c, 3, 3, 3, lambda x, y, z: RAYO[0] if math.dist((x, y, z), c) < 1.8 else RAYO[3])
    return m


# ============================================================================= ELÉCTRICO 3 · Coloso Tesla
def coloso_tesla():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    METAL = [(84, 94, 120), (64, 72, 96), (108, 120, 150), (36, 40, 54)]
    COBRE = [(176, 104, 54), (140, 80, 42), (206, 136, 76)]
    AZUL = [(255, 255, 255), (200, 245, 255), (110, 220, 255), (50, 140, 255), (30, 70, 200)]
    rnd = random.Random(99)

    def blindaje(x, y, z):
        if round(y) % 6 == 0 and h(x, 0, z) > 0.3:
            return METAL[3]                                               # juntas entre placas
        if h(x // 2, y // 2, z // 2, 3) > 0.93:
            return AZUL[2]                                                # remaches que brillan
        return METAL[int(h(x // 2, y // 2, z // 2) * 2.99)]

    def cobre(x, y, z):
        return COBRE[int(h(x, y, z) * 2.9)]

    def esfera(c, r):
        bola(m, *c, r, r, r, lambda x, y, z: degradado(AZUL[:4], (math.dist((x, y, z), c) / (r + 0.3)) ** 2.2))

    def bobina(c, r0, pisos, alto=2.0):
        """Torre Tesla: anillos de cobre que se achican hacia arriba y una esfera de energía arriba."""
        for i in range(pisos):
            y = c[1] + i * alto
            rr = r0 - i * (r0 * 0.6 / pisos)
            n = int(rr * 8) + 4
            for k in range(n):
                ang = math.tau * k / n
                m.put(c[0] + math.cos(ang) * rr, y, c[2] + math.sin(ang) * rr, COBRE[i % 2])
            bola(m, c[0], y + 1, c[2], max(1, rr * 0.35), 1, max(1, rr * 0.35), METAL[1])
        top = (c[0], c[1] + pisos * alto + r0 * 0.5, c[2])
        esfera(top, r0 * 0.75)
        return top

    # --- suelo: grietas de energía que salen del coloso y sello
    sello(m, 34, AZUL[4], AZUL[1], 8, salto=3)
    for k in range(10):
        a = math.tau * k / 10 + 0.2
        p = (0, 0, 0)
        for j in range(6):
            q = (p[0] + math.cos(a) * 4 + rnd.uniform(-1.5, 1.5), 0, p[2] + math.sin(a) * 4 + rnd.uniform(-1.5, 1.5))
            tubo(m, [p, q], [0.6, 0.6], AZUL[2] if j % 2 else AZUL[1], paso=0.4)
            p = q
    # --- piernas digitígradas blindadas
    for sx in (-1, 1):
        tubo(m, [(sx * 9, 34, 0), (sx * 12, 22, 6)], [6.5, 5.5], blindaje)
        bola(m, sx * 12.5, 22, 7, 5, 5, 5, cobre)                         # rodilla de cobre
        tubo(m, [(sx * 12, 22, 6), (sx * 12, 10, -2)], [4.5, 4], blindaje)
        tubo(m, [(sx * 12, 10, -2), (sx * 12, 3, 2)], [3.6, 3.4], (170, 178, 196))   # pistón cromado
        bola(m, sx * 12, 2, 5, 6, 2.4, 8, METAL[1])
        for g in (-3.5, 0, 3.5):
            cono(m, (sx * 12 + g, 2, 11), (sx * 12 + g * 1.2, 0, 16), 1.3, METAL[2])
        cono(m, (sx * 13, 24, 8), (sx * 16, 30, 14), 1.6, METAL[2])         # púa en la rodilla
    bola(m, 0, 36, 0, 11, 6, 8, blindaje)                                 # pelvis
    # --- torso: pecho enorme con jaula de costillas y una tormenta atrapada adentro
    bola(m, 0, 54, -2, 18, 14, 11, blindaje, solo_si=lambda x, y, z: not (z > 1 and abs(x) < 10 and 43 < y < 61))
    nucleo = (0, 52, 6)
    esfera(nucleo, 7)
    for i in range(4):                                                    # costillas de acero sobre el núcleo
        y = 45 + i * 4.5
        pts = [(-11, y, 2), (-7, y - 1, 11), (0, y - 1.5, 13.5), (7, y - 1, 11), (11, y, 2)]
        tubo(m, pts, [0.9] * 5, METAL[2] if i % 2 else METAL[0])
    for i in range(8):                                                    # rayos adentro de la jaula
        a = math.tau * i / 8
        zigzag(m, nucleo, (math.cos(a) * 10, nucleo[1] + math.sin(a) * 8, 11), AZUL[1], rnd, 3, 0.55, 1.2)
    # --- hombreras gigantes con púas
    for sx in (-1, 1):
        bola(m, sx * 21, 62, -1, 9, 7, 9, blindaje)
        for k in range(4):
            cono(m, (sx * (19 + k * 2), 67, -5 + k * 3), (sx * (24 + k * 2.5), 77 + (k % 2) * 3, -8 + k * 3), 2, METAL[2])
        bola(m, sx * 21, 60, 7, 4, 4, 1.5, cobre)
    # --- torres Tesla en la espalda
    torres = [bobina((sx * 9, 62, -11), 6, 10, 2.4) for sx in (-1, 1)]
    # --- cabeza: yelmo hundido entre los hombros, cuernos y visor
    HY, HZ = 72, 9
    bola(m, 0, HY, HZ, 7, 6.5, 7, blindaje)
    bola(m, 0, HY - 3, HZ + 4, 5.5, 3.5, 4, METAL[1])                     # mandíbula de rejilla
    for x in range(-4, 5, 2):
        m.box(x, HY - 6, HZ + 8, 1, 4, 1, METAL[3])
    m.box(-5, HY + 1, HZ + 7, 10, 2, 1, AZUL[1])                          # visor
    m.box(-4, HY + 1, HZ + 7, 2, 2, 1, AZUL[0]); m.box(2, HY + 1, HZ + 7, 2, 2, 1, AZUL[0])
    for sx in (-1, 1):                                                    # cuernos curvos hacia adelante
        cuerno = curva((sx * 6, HY + 3, HZ), (sx * 14, HY + 9, HZ - 4), (sx * 13, HY + 17, HZ + 6), 12)
        tubo(m, cuerno, [2.2 - k * 0.15 for k in range(len(cuerno))], METAL[2])
    for k in range(5):                                                    # corona de mini bobinas
        a = math.pi * (0.15 + 0.7 * k / 4)
        c = (math.cos(a) * 5, HY + 6, HZ + math.sin(a) * 3 - 2)
        cono(m, c, (c[0] * 1.2, c[1] + 5 + (k == 2) * 3, c[2] - 1), 1, COBRE[2])
        esfera((c[0] * 1.2, c[1] + 6 + (k == 2) * 3, c[2] - 1), 1.1)
    # --- brazo derecho: martillo-bobina
    tubo(m, [(20, 58, 1), (27, 45, 5), (28, 34, 10)], [5.5, 5, 4.8], blindaje)
    bola(m, 28, 31, 11, 5, 5, 5, METAL[1])
    tubo(m, [(28, 31, 11), (28, 14, 16)], [1.4, 1.4], (170, 178, 196))   # mango
    for i in range(9):                                                    # cabeza del martillo: bobina horizontal
        x = 21 + i * 1.8
        for k in range(28):
            a = math.tau * k / 28
            m.put(x, 12 + math.sin(a) * 5.5, 16 + math.cos(a) * 5.5, COBRE[i % 2])
        bola(m, x, 12, 16, 0.9, 4, 4, METAL[1])
    esfera((19, 12, 16), 3.6)
    esfera((37, 12, 16), 3.6)
    # --- brazo izquierdo: garra abierta con arcos entre los dedos
    tubo(m, [(-20, 58, 1), (-27, 45, 6), (-27, 34, 12)], [5.5, 5, 4.8], blindaje)
    mano = (-27, 31, 14)
    bola(m, *mano, 4.6, 4.2, 4.6, METAL[0])
    puntas = []
    for k in range(4):
        a = math.radians(-40 + k * 27)
        p1 = (mano[0] + math.sin(a) * 5, mano[1] - 3, mano[2] + 5)
        p2 = (mano[0] + math.sin(a) * 8, mano[1] - 7, mano[2] + 9)
        tubo(m, [mano, p1, p2], [1.4, 1.1, 0.6], METAL[2])
        puntas.append(p2)
    for a, b in zip(puntas, puntas[1:]):
        zigzag(m, a, b, AZUL[0], rnd, 3, 0.5, 1)
    esfera((mano[0], mano[1] - 9, mano[2] + 11), 2.4)                     # bola de rayo en la garra
    # --- arcos: núcleo a torres, entre torres, torres al martillo y del martillo al suelo
    for t in torres:
        zigzag(m, nucleo, t, AZUL[1], rnd, 7, 0.7, 2.4)
    zigzag(m, torres[0], torres[1], AZUL[0], rnd, 10, 0.9, 3.5)
    zigzag(m, torres[0], torres[1], AZUL[2], rnd, 10, 0.6, 4.5)
    zigzag(m, torres[1], (37, 12, 16), AZUL[1], rnd, 9, 0.6, 3)
    zigzag(m, (28, 7, 16), (30, 0, 24), AZUL[0], rnd, 4, 0.7, 1.5)
    for t in torres:                                                      # chispas hacia el cielo
        for k in range(3):
            zigzag(m, t, (t[0] + rnd.uniform(-10, 10), t[1] + rnd.uniform(8, 16), t[2] + rnd.uniform(-8, 6)), AZUL[1], rnd, 4, 0.55, 2)
    return m


# ============================================================================= LUZ 2 · Guardiana Celestial
def guardiana_celestial():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    BLANCO = [(250, 250, 246), (232, 232, 224), (214, 212, 204)]
    ORO = [(255, 246, 190), (255, 214, 96), (226, 166, 48), (180, 116, 30)]
    LUZ = [(255, 255, 255), (255, 250, 210), (255, 226, 130)]

    CIELO = [(120, 180, 255), (80, 140, 236)]

    def armadura(x, y, z):
        if round(y) % 6 == 0:
            return ORO[2]
        if abs(x) < 1.5 and z > 0:
            return CIELO[0]
        return BLANCO[int(h(x, y, z) * 2.9)]

    # falda de luz que se afina hacia abajo (flota, sin piernas)
    for y in range(8, 34):
        t = (y - 8) / 26
        r = 2 + t * 10
        for a in range(int(r * 7) + 4):
            ang = math.tau * a / (int(r * 7) + 4)
            for g in range(2):
                q = (math.cos(ang) * (r - g), y, math.sin(ang) * (r - g) * 0.85)
                col = ORO[1] if (a % 6 == 0) else (degradado(LUZ, 1 - t) if y < 14 else (CIELO[1] if y % 5 == 0 else BLANCO[int(h(*q) * 2.9)]))
                m.put(*q, col)
    for i in range(10):                                                     # gotas de luz debajo
        m.put(math.cos(i) * 2, 6 - i * 0.6, math.sin(i) * 2, LUZ[1])
    # torso de armadura y peto con sol
    bola(m, 0, 41, 0, 9, 9, 7, armadura)
    bola(m, 0, 42, 6, 4, 4, 1.5, lambda x, y, z: degradado(LUZ, math.dist((x, y), (0, 42)) / 4.5))
    for sx in (-1, 1):                                                      # hombreras doradas
        bola(m, sx * 10, 48, 0, 5, 3.5, 5, ORO[1])
        cono(m, (sx * 12, 50, 0), (sx * 16, 54, -1), 1.6, ORO[0])
    # yelmo sin cara con visor en T de luz y penacho
    bola(m, 0, 56, 1, 5.5, 6, 5.5, armadura)
    m.box(-4, 57, 6, 8, 1, 1, LUZ[0]); m.box(-1, 53, 6, 2, 4, 1, LUZ[0])
    for i in range(6):
        cono(m, (0, 61, 1 - i), (0, 66 + i * 0.6, -4 - i * 2), 1.2, ORO[1])
    # halo
    for k in range(120):
        a = math.tau * k / 120
        for rr in (8.5, 9.2):
            m.put(math.cos(a) * rr, 64 + math.sin(a) * rr * 0.3, -4 + math.sin(a) * rr, ORO[0])
    # brazo con la lanza de luz (diagonal) y escudo con sol en el otro
    tubo(m, [(10, 46, 1), (15, 38, 6), (14, 32, 10)], [2.6, 2.2, 2.4], armadura)
    tubo(m, [(14, 10, 4), (14, 70, 18)], [0.9, 0.9], ORO[1])
    cono(m, (14, 70, 18), (14, 84, 21), 2.6, lambda x, y, z: degradado(LUZ, (y - 70) / 14))
    tubo(m, [(-10, 46, 1), (-15, 38, 5), (-15, 32, 8)], [2.6, 2.2, 2.4], armadura)
    for y in range(22, 44):
        for x in range(-6, 7):
            if (x / 6.5) ** 2 + ((y - 33) / 11) ** 2 < 1:
                d = math.dist((x, y), (0, 33))
                m.put(-17 + x * 0.25, y, 10 + x * 0.6, ORO[1] if d > 9 else (LUZ[0] if d < 3 else ORO[0] if d % 2 < 1 else BLANCO[0]))
    # seis alas en abanico detrás
    for sx in (-1, 1):
        for par, (alto, largo, giro) in enumerate(((60, 34, 45), (50, 38, 5), (40, 28, -35))):
            base = (sx * 5, alto - 8, -6)
            for i in range(9):
                ang = math.radians(giro - 20 + i * 5)
                punta = (sx * (6 + math.cos(ang) * largo), alto - 8 + math.sin(ang) * largo, -8 - par * 3)
                tubo(m, [base, punta], [1.4, 0.6], lambda x, y, z, p=punta: ORO[1] if math.dist((x, y, z), p) < 4 else BLANCO[int(h(x, y, z) * 2.9)])
    # runas flotando en anillo
    for k in range(8):
        a = math.tau * k / 8
        c = (math.cos(a) * 24, 30 + math.sin(a * 2) * 4, math.sin(a) * 18)
        m.box(c[0] - 1, c[1] - 1, c[2], 3, 3, 1, ORO[0])
        m.put(c[0], c[1], c[2] + 1, LUZ[0])
    sello(m, 22, ORO[2], LUZ[1], 8, salto=3)
    return m


# ============================================================================= LUZ 3 · Esfinge del Sol (gata)
def esfinge_sol():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    ARENA = [(232, 196, 120), (214, 176, 100), (240, 210, 140)]
    ORO = [(255, 240, 170), (255, 208, 84), (220, 160, 40)]
    LAPIS = (40, 74, 170)
    LUZ = [(255, 255, 255), (255, 248, 200), (255, 224, 120)]

    def piel(x, y, z):
        return ARENA[int(h(x, y, z) * 2.9)]

    # pedestal escalonado con jeroglíficos
    for k, (w, y0) in enumerate(((26, 0), (23, 4), (20, 8))):
        m.box(-w, y0, -w - 6, 2 * w, 4, 2 * w + 12, (200, 170, 110) if k % 2 else (186, 156, 98))
    for x in range(-22, 23, 4):
        m.box(x, 5, 17, 2, 2, 1, LAPIS if (x // 4) % 2 else ORO[2])
    # cuerpo de gata echada: patas delanteras estiradas al frente
    bola(m, 0, 20, -4, 11, 8, 18, piel)
    bola(m, 0, 22, 8, 10, 9, 8, piel)
    for sx in (-1, 1):
        tubo(m, [(sx * 7, 16, 8), (sx * 7, 14, 24)], [4, 3.6], piel)
        for g in (-2, 0, 2):
            m.box(sx * 7 + g, 12, 27, 1, 2, 1, ORO[1])
        bola(m, sx * 8, 17, -14, 6, 5, 7, piel)                                # ancas
    tubo(m, [(0, 18, -20), (6, 14, -16), (12, 13, -6)], [2, 1.8, 1.4], piel)  # cola alrededor
    # pecho con collar ancho de oro y lapislázuli
    for y in range(24, 33):
        for x in range(-9, 10):
            if (x / 9.5) ** 2 + ((y - 24) / 9) ** 2 < 1:
                m.put(x, y, 15 - (y - 24) * 0.3, LAPIS if (y % 3 == 0) else ORO[1])
    # cabeza de gata con tocado (nemes) a rayas
    HY, HZ = 38, 10
    bola(m, 0, HY, HZ, 7, 7, 6.5, piel)
    for y in range(HY - 10, HY + 8):
        for x in range(-11, 12):
            for z in range(HZ - 6, HZ + 1):
                ancho = 8 + (HY + 8 - y) * 0.25
                if abs(x) <= ancho and abs(x) > 5.5 and y < HY + 7 and (x * x / (ancho * ancho) + ((z - HZ + 3) / 4) ** 2) < 1.2:
                    m.put(x, y, z, LAPIS if (y % 3 == 0) else ORO[1])
    m.box(-7, HY + 6, HZ - 6, 14, 2, 8, ORO[1])
    m.box(-7, HY + 7, HZ - 6, 14, 1, 8, LAPIS)
    for sx in (-1, 1):                                                           # orejas
        cono(m, (sx * 5, HY + 7, HZ - 1), (sx * 7, HY + 14, HZ - 2), 2.4, piel)
        m.put(sx * 7, HY + 12, HZ - 1, (236, 150, 160))
    bola(m, 0, HY - 3, HZ + 6, 3.5, 2.6, 2, ARENA[2])
    m.box(-1, HY - 2, HZ + 8, 2, 1, 1, (200, 120, 120))
    for x in (-5, 3):
        ojo_brillante(m, x, HY + 1, HZ + 6, (90, 220, 255), 2, 2)
        m.box(x - (1 if x < 0 else 0), HY + 1, HZ + 6, 1, 1, 1, (30, 30, 60))      # delineado
        m.box(x + (2 if x > 0 else -1), HY, HZ + 6, 1, 1, 1, (30, 30, 60))
    m.box(-1, HY + 6, HZ + 2, 2, 4, 2, ORO[0])                                    # uraeus
    # disco solar sobre la cabeza con rayos
    for y in range(HY + 10, HY + 36):
        for x in range(-13, 14):
            d = math.dist((x, y), (0, HY + 23))
            if d < 9:
                m.put(x, y, HZ - 8, degradado(LUZ, d / 9.5))
            elif d < 10:
                m.put(x, y, HZ - 8, ORO[2])
    for k in range(16):
        a = math.tau * k / 16
        cono(m, (math.cos(a) * 10, HY + 23 + math.sin(a) * 10, HZ - 8), (math.cos(a) * (16 if k % 2 else 20), HY + 23 + math.sin(a) * (16 if k % 2 else 20), HZ - 8), 1.2, ORO[1] if k % 2 else LUZ[2])
    # obeliscos de luz a los lados
    for sx in (-1, 1):
        m.box(sx * 22 - 2, 12, 10, 4, 18, 4, ARENA[1])
        cono(m, (sx * 22, 30, 12), (sx * 22, 35, 12), 2, ORO[1])
        bola(m, sx * 22, 38, 12, 1.6, 1.6, 1.6, LUZ[0])
    return m


# ============================================================================= OSCURIDAD 3 · Segador del Vacío
def segador_vacio():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    TELA = [(34, 24, 46), (26, 18, 36), (44, 32, 60)]
    BORDE = (120, 60, 170)
    HUESO = [(214, 206, 220), (180, 172, 190)]
    BRILLO = [(255, 210, 255), (236, 110, 255), (170, 60, 230), (90, 30, 140)]
    rnd = random.Random(17)

    def tela(x, y, z):
        return TELA[int(h(x, y // 2, z) * 2.9)]

    # capa: cono hueco desde los hombros hasta jirones que flotan
    for y in range(10, 52):
        t = (52 - y) / 42
        r = 7 + t * 11
        n = int(r * 7) + 6
        for a in range(n):
            ang = math.tau * a / n
            if y < 18 and h(a, 0, 0) < (18 - y) / 9:                       # bordes deshilachados
                continue
            for g in range(2):
                q = (math.cos(ang) * (r - g), y, math.sin(ang) * (r - g) * 0.9)
                m.put(*q, BORDE if (y < 20 and h(a, y, 0) > 0.7) else tela(*q))
    for i in range(12):                                                      # jirones que se deshacen en humo
        a = math.tau * i / 12
        x0, z0 = math.cos(a) * 17, math.sin(a) * 15
        pts = [(x0, 12, z0), (x0 * 1.2, 6, z0 * 1.2), (x0 * 1.3 + rnd.uniform(-3, 3), 1, z0 * 1.3)]
        tubo(m, pts, [1.4, 1, 0.6], lambda x, y, z: TELA[0] if y > 5 else BRILLO[3])
    # hombros y capucha
    bola(m, 0, 52, 0, 11, 5, 8, tela)
    bola(m, 0, 60, 1, 8, 8.5, 8, tela, solo_si=lambda x, y, z: not (z > 3 and abs(x) < 5.5 and 53 < y < 64))
    cono(m, (0, 66, -2), (0, 72, -10), 3, tela)
    # vacío dentro de la capucha: negro con dos ojos y una sonrisa de luz
    for x in range(-5, 6):
        for y in range(54, 64):
            if (x / 5.5) ** 2 + ((y - 59) / 5.5) ** 2 < 1:
                m.put(x, y, 4, (6, 2, 10))
    m.box(-4, 60, 5, 2, 2, 1, BRILLO[0]); m.box(2, 60, 5, 2, 2, 1, BRILLO[0])
    m.box(-4, 62, 5, 2, 1, 1, BRILLO[1]); m.box(2, 62, 5, 2, 1, 1, BRILLO[1])
    # manos huesudas y guadaña enorme
    for sx, mano in ((1, (14, 40, 10)), (-1, (-12, 30, 8))):
        tubo(m, [(sx * 9, 50, 2), mano], [3, 2.6], tela)
        bola(m, *mano, 2, 2, 2, HUESO[0])
        for g in range(3):
            tubo(m, [mano, (mano[0] + sx * 1 + g - 1, mano[1] - 3, mano[2] + 2)], [0.6, 0.5], HUESO[1])
    asta = [(-16, 14, 4), (17, 68, 12)]
    tubo(m, asta, [1.1, 1.1], (60, 44, 70))
    for k in range(8):                                                       # anillos de plata en el asta
        t = k / 8
        p = tuple(asta[0][j] + (asta[1][j] - asta[0][j]) * t for j in range(3))
        bola(m, *p, 1.6, 0.8, 1.6, HUESO[1])
    # hoja curva: arco grande desde la punta del asta, con filo brillante
    for k in range(60):
        t = k / 59
        ang = math.radians(100 - t * 150)
        rr = 24
        c = (17 + math.cos(ang) * rr - rr * math.cos(math.radians(100)), 68 + math.sin(ang) * rr * 0.6 - rr * 0.6 * math.sin(math.radians(100)), 12 - t * 6)
        ancho = 4.5 * math.sin(math.pi * min(1, t * 1.1)) + 0.6
        for w in range(int(ancho * 2) + 1):
            q = (c[0], c[1] - w * 0.5, c[2])
            m.put(*q, BRILLO[1] if w == 0 else ((60, 56, 76) if w > 2 else (120, 110, 140)))
    # almas (orbes) en espiral
    for k in range(9):
        a = math.tau * k / 9
        c = (math.cos(a) * 26, 20 + k * 4.5, math.sin(a) * 22)
        bola(m, *c, 1.8, 1.8, 1.8, lambda x, y, z, c=c: BRILLO[0] if math.dist((x, y, z), c) < 1 else BRILLO[2])
        tubo(m, [c, (c[0] * 0.9, c[1] - 4, c[2] * 0.9)], [1, 0.4], BRILLO[3])
    sello(m, 26, BRILLO[2], BRILLO[0], 7, salto=3)
    return m


# ============================================================================= TIERRA 3 · Devorador de las Dunas
def devorador_dunas():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    PLACA = [(170, 130, 86), (150, 112, 72), (188, 150, 100)]
    PIEL = [(120, 84, 58), (100, 70, 48)]
    ARENA = [(226, 192, 130), (206, 170, 110), (186, 150, 96)]
    ROCA = [(130, 116, 100), (110, 98, 86)]
    # cráter de arena con rocas partidas
    for x in range(-34, 35):
        for z in range(-34, 30):
            d = math.dist((x, z * 1.1), (0, -4))
            if d < 33:
                alto = max(0, int(5 - abs(d - 20) * 0.45))
                for y in range(0, alto + 1):
                    m.v[(round(x * ESC), y, round(z * ESC))] = ARENA[int(h(x, y, z) * 2.9)]
    rnd = random.Random(4)
    for i in range(14):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(12, 26)
        c = (math.cos(a) * r, rnd.uniform(4, 9), -4 + math.sin(a) * r)
        bola(m, *c, rnd.uniform(2, 4), rnd.uniform(2, 3.5), rnd.uniform(2, 4), lambda x, y, z: ROCA[int(h(x, y, z) * 1.99)])
    for i in range(10):                                                     # rocas volando
        c = (rnd.uniform(-26, 26), rnd.uniform(30, 60), rnd.uniform(-20, 10))
        bola(m, *c, 1.6, 1.4, 1.6, ROCA[0])
    # cuerpo segmentado que sale del cráter en arco
    pts = curva((-4, -4, -12), (-6, 60, -18), (14, 48, 18), 40)
    n = len(pts)
    for i, p in enumerate(pts):
        r = 10.5 - i * 0.04
        anillo = (i % 4 == 0)
        def piel(x, y, z, p=p, r=r, anillo=anillo):
            if anillo:
                return PIEL[1]
            if h(x, y, z, 9) > 0.975:
                return (255, 196, 80)                                      # gemas de ámbar incrustadas
            return PLACA[int(h(x // 2, y // 2, z // 2) * 2.9)]
        bola(m, p[0], p[1], p[2], r, r, r, piel)
        if i % 4 == 2 and 4 < i < n - 4:                                     # púas en el lomo
            d, u, v = base_orto(tuple(pts[min(i + 1, n - 1)][k] - p[k] for k in range(3)))
            arriba = v if v[1] > 0 else tuple(-c for c in v)
            cono(m, tuple(p[k] + arriba[k] * (r - 1) for k in range(3)), tuple(p[k] + arriba[k] * (r + 6) - d[k] * 3 for k in range(3)), 1.8, ARENA[2])
    # boca circular al frente: anillos de dientes y garganta brillante
    p, q = pts[-3], pts[-1]
    d, u, v = base_orto(tuple(q[k] - p[k] for k in range(3)))
    centro = tuple(q[k] + d[k] * 2 for k in range(3))
    for anillo, (rr, prof) in enumerate(((10, 0), (7.5, -2), (5, -4))):
        nd = int(rr * 2.4)
        for k in range(nd):
            a = math.tau * k / nd
            b = tuple(centro[j] + d[j] * prof + (u[j] * math.cos(a) + v[j] * math.sin(a)) * rr for j in range(3))
            punta = tuple(centro[j] + d[j] * (prof - 1) + (u[j] * math.cos(a) + v[j] * math.sin(a)) * (rr - 3.5) for j in range(3))
            cono(m, b, punta, 1.1, (244, 236, 214))
    for rr in range(0, 5):
        for k in range(max(1, rr * 7)):
            a = math.tau * k / max(1, rr * 7)
            b = tuple(centro[j] - d[j] * 5 + (u[j] * math.cos(a) + v[j] * math.sin(a)) * rr for j in range(3))
            m.put(*b, degradado([(255, 220, 120), (230, 120, 40), (120, 30, 30)], rr / 5))
    # cuatro mandíbulas-pétalo abiertas alrededor de la boca
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        dirr = tuple(u[j] * math.cos(a) + v[j] * math.sin(a) for j in range(3))
        b = tuple(centro[j] + dirr[j] * 9 for j in range(3))
        c = tuple(centro[j] + dirr[j] * 18 + d[j] * 8 for j in range(3))
        tubo(m, [b, c], [4.2, 1.4], lambda x, y, z: PLACA[int(h(x, y, z) * 2.9)])
        cono(m, c, tuple(c[j] + d[j] * 4 - dirr[j] * 2 for j in range(3)), 1, (244, 236, 214))
    return m


# ============================================================================= LUZ 1 · León Alado del Sol
def leon_solar():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    MARMOL = [(252, 250, 244), (238, 234, 224), (224, 218, 206)]
    ORO = [(255, 246, 190), (255, 214, 90), (232, 168, 44), (186, 120, 30)]
    PRISMA = [(255, 176, 206), (255, 214, 160), (255, 246, 170), (186, 250, 206), (166, 220, 255), (206, 186, 255)]
    LUZ = [(255, 255, 255), (255, 252, 226), (255, 232, 150)]
    rnd = random.Random(77)

    def marmol(x, y, z):
        # mármol blanco con vetas de oro (como cerámica reparada con oro)
        f = math.sin(x * 0.42 + y * 0.27 + math.sin(z * 0.3) * 2) + math.sin(z * 0.37 - y * 0.33)
        if abs(f) < 0.09:
            return ORO[1]
        return MARMOL[int(h(x // 2, y // 2, z // 2) * 2.9)]

    # círculo de runas de luz en el suelo
    for k in range(260):
        a = math.tau * k / 260
        for rr in (27, 27.6):
            m.put(math.cos(a) * rr, 0, 2 + math.sin(a) * rr, ORO[1])
        if k % 13 < 6:
            m.put(math.cos(a) * 24.5, 0, 2 + math.sin(a) * 24.5, LUZ[2])
    for k in range(6):                                                   # estrella de seis puntas
        a0, a1 = math.tau * k / 6, math.tau * (k + 2) / 6
        tubo(m, [(math.cos(a0) * 24, 0, 2 + math.sin(a0) * 24), (math.cos(a1) * 24, 0, 2 + math.sin(a1) * 24)], [0.5, 0.5], ORO[2], paso=0.4)
    # cuerpo de león: pecho alto, lomo, cadera
    bola(m, 0, 27, -4, 12, 11, 20, marmol)
    bola(m, 0, 31, 11, 13, 13, 11, marmol)
    bola(m, 0, 27, -17, 11, 10.5, 9, marmol)
    # patas con brazaletes de oro y garras doradas; una delantera levantada
    for sx, zz, alzada in ((-1, 12, False), (1, 12, True), (-1, -16, False), (1, -16, False)):
        if alzada:
            tubo(m, [(sx * 7, 26, zz), (sx * 8, 18, zz + 8), (sx * 8, 14, zz + 13)], [4.5, 3.8, 3.8], marmol)
            pie = (sx * 8, 13, zz + 15)
        else:
            tubo(m, [(sx * 7, 24, zz), (sx * 8, 12, zz + 1), (sx * 8, 3, zz + 2)], [4.8, 4, 4], marmol)
            pie = (sx * 8, 2, zz + 4)
        bola(m, *pie, 4.2, 2.4, 4.6, MARMOL[1])
        bola(m, pie[0], pie[1] + 5, pie[2] - 1, 4.6, 1.2, 4.6, ORO[1])            # brazalete
        for g in (-2, 0, 2):
            m.box(pie[0] + g, pie[1] - 1, pie[2] + 4, 1, 2, 2, ORO[0])
    # cabeza de león
    HY, HZ = 44, 20
    bola(m, 0, HY, HZ, 9, 9, 8.5, marmol)
    bola(m, 0, HY - 3, HZ + 7, 6, 4.6, 4.6, MARMOL[0])
    m.box(-2, HY - 1, HZ + 9, 4, 2, 1, ORO[2])                                  # nariz de oro
    m.box(-3, HY - 6, HZ + 8, 6, 1, 1, ORO[3])
    for x in (-6, 3):
        ojo_brillante(m, x, HY + 1, HZ + 7, (120, 230, 255), 2, 3)
        m.box(x, HY + 3, HZ + 7, 3, 1, 1, ORO[2])
    # diadema con gema en la frente
    for k in range(40):
        a = math.pi * (0.1 + 0.8 * k / 39)
        m.put(math.cos(a) * 7.5, HY + 5 + math.sin(a) * 1.5, HZ + math.sin(a) * 6.5, ORO[1])
    bola(m, 0, HY + 6, HZ + 7, 1.5, 1.8, 1, (120, 230, 255))
    # melena-sol: volumen dorado y un disco de rayos alrededor de la cabeza
    bola(m, 0, HY + 1, HZ - 4, 12, 12, 6, lambda x, y, z: degradado(ORO, 0.1 + h(x, y, z) * 0.5 + max(0, (HZ - 4 - z)) * 0.05))
    bola(m, 0, HY + 1, HZ - 9, 15, 15, 1.2, lambda x, y, z: degradado([LUZ[1], ORO[0], ORO[1], ORO[2]], math.dist((x, y), (0, HY + 1)) / 15))
    for k in range(20):
        a = math.tau * k / 20
        largo = 26 if k % 2 == 0 else 20
        base = (math.cos(a) * 13, HY + 1 + math.sin(a) * 13, HZ - 9)
        punta = (math.cos(a) * largo, HY + 1 + math.sin(a) * largo, HZ - 10)
        cono(m, base, punta, 3.2 if k % 2 == 0 else 2.4,
             lambda x, y, z, b=base, l=largo: degradado([ORO[2], ORO[1], ORO[0], LUZ[0]], math.dist((x, y), (b[0], b[1])) / (l - 12)))
    # alas de cristal prismático: fragmentos alargados que se abren hacia arriba y atrás
    for sx in (-1, 1):
        brazo = [(sx * 10, 38, 4), (sx * 18, 48, -4), (sx * 26, 56, -10), (sx * 30, 64, -14)]
        tubo(m, brazo, [3, 2.6, 2.2, 1.6], ORO[1])
        for i in range(15):
            t = i / 14
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 12 + t * 14
            ang = math.radians(-75 + t * 100)
            punta = (base[0] + sx * math.cos(ang) * largo * 0.9, base[1] + math.sin(ang) * largo, base[2] - 4 - t * 6)
            col = PRISMA[i % len(PRISMA)]
            cono(m, base, punta, 2.8 - t * 0.6,
                 lambda x, y, z, b=base, p=punta, c=col: mezcla(c, LUZ[0], math.dist((x, y, z), b) / max(1, math.dist(b, p)) * 0.8))
    # cola con un pequeño sol en la punta
    cola = curva((0, 28, -23), (0, 40, -34), (0, 50, -28), 14)
    tubo(m, cola, [2 - k * 0.07 for k in range(len(cola))], marmol)
    c = cola[-1]
    bola(m, *c, 3.2, 3.2, 3.2, lambda x, y, z: degradado(LUZ + [ORO[1]], math.dist((x, y, z), c) / 3.4))
    for k in range(8):
        a = math.tau * k / 8
        cono(m, (c[0] + math.cos(a) * 3, c[1] + math.sin(a) * 3, c[2]), (c[0] + math.cos(a) * 7, c[1] + math.sin(a) * 7, c[2]), 0.9, ORO[1])
    # fragmentos de cristal flotando alrededor
    for i in range(12):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(22, 30)
        p0 = (math.cos(a) * r, rnd.uniform(12, 58), 2 + math.sin(a) * r * 0.8)
        p1 = (p0[0] + rnd.uniform(-1, 1), p0[1] + rnd.uniform(4, 7), p0[2] + rnd.uniform(-1, 1))
        col = PRISMA[i % len(PRISMA)]
        cono(m, p0, p1, 1.4, lambda x, y, z, c=col: mezcla(c, LUZ[0], 0.35))
    return m


# ============================================================================= ELÉCTRICO 2 · Ave del Trueno
def ave_trueno():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    PLUMA = [(58, 70, 108), (44, 54, 88), (76, 92, 136)]
    FILO = [(150, 200, 255), (110, 160, 240)]
    RAYO = [(255, 255, 250), (220, 245, 255), (120, 220, 255), (70, 150, 255), (255, 240, 150)]
    NUBE = [(46, 50, 70), (70, 74, 98), (100, 106, 130)]
    rnd = random.Random(23)

    def plumaje(x, y, z):
        f = (round(y) * 3 + abs(round(x)) * 5 + round(z)) % 13
        if f == 0 and h(x, y, z) > 0.55:
            return RAYO[2]                                         # venas eléctricas bajo las plumas
        return PLUMA[int(h(x, y, z) * 2.9)]

    def cuchilla(base, punta, ancho, col_fn):
        """Pluma en forma de hoja afilada: gruesa en la base, filo celeste y punta blanca."""
        cono(m, base, punta, ancho, lambda x, y, z: RAYO[0] if math.dist((x, y, z), punta) < 2.2 else
             (FILO[0] if math.dist((x, y, z), punta) < 6 else col_fn(x, y, z)))

    # pináculo de roca negra con nube de tormenta y rayos
    for y in range(0, 16):
        r = 9 - y * 0.45
        bola(m, 0, y, 0, r, 0.6, r * 0.8, lambda x, yy, z: (34, 32, 42) if h(x, yy, z) > 0.25 else (56, 52, 66))
    for i in range(10):
        a = math.tau * i / 10
        c = (math.cos(a) * 15, rnd.uniform(4, 9), math.sin(a) * 12)
        r = rnd.uniform(4, 6.5)
        bola(m, *c, r * 1.3, r * 0.6, r, lambda x, y, z, cy=c[1]: NUBE[2] if y > cy + 1.5 else NUBE[int(h(x, y, z) * 1.99)])
    for i in range(6):
        a = math.tau * i / 6 + 0.3
        zigzag(m, (math.cos(a) * 15, 6, math.sin(a) * 12), (math.cos(a) * 24, -1, math.sin(a) * 20), RAYO[0], rnd, 5, 0.9, 2)
    sello(m, 26, RAYO[3], RAYO[1], 6)
    # garras enormes clavadas en la roca
    for sx in (-1, 1):
        tubo(m, [(sx * 4, 26, 0), (sx * 5, 20, 3), (sx * 5, 16, 5)], [2.4, 2, 1.8], (30, 30, 40))
        for g in (-1.5, 0, 1.5):
            tubo(m, [(sx * 5 + g, 16, 5), (sx * 5 + g * 1.4, 15, 9), (sx * 5 + g * 1.4, 12, 10)], [0.9, 0.7, 0.4], (220, 226, 240))
    # cuerpo encorvado hacia adelante (al acecho)
    bola(m, 0, 32, 2, 8, 10, 8, plumaje)
    bola(m, 0, 34, 7, 6, 7, 4, lambda x, y, z: RAYO[2] if (round(y) % 3 == 0 and abs(x) < 4) else PLUMA[2])
    tubo(m, [(0, 40, 6), (0, 45, 12), (0, 47, 17)], [5.5, 4.8, 4.4], plumaje)
    HY, HZ = 48, 20
    bola(m, 0, HY, HZ, 7, 6.2, 7, plumaje)
    # pico ganchudo y abierto, chillando
    tubo(m, [(0, HY + 1, HZ + 4), (0, HY + 1, HZ + 9), (0, HY - 1, HZ + 13), (0, HY - 4, HZ + 14)], [2.4, 1.9, 1.3, 0.6], (196, 202, 218))
    tubo(m, [(0, HY - 3, HZ + 4), (0, HY - 6, HZ + 9), (0, HY - 7, HZ + 11)], [1.8, 1.3, 0.7], (160, 166, 184))
    tubo(m, [(0, HY - 2, HZ + 5), (0, HY - 4, HZ + 9)], [1.2, 0.8], (140, 20, 40))     # garganta
    zigzag(m, (0, HY - 3, HZ + 10), (0, HY - 8, HZ + 22), RAYO[1], rnd, 4, 0.8, 1.2)     # chillido eléctrico
    # ojos furiosos con ceja de púas
    for sx in (-1, 1):
        x = 4 if sx > 0 else -6
        m.box(x, HY + 1, HZ + 5, 4, 2, 1, RAYO[0])
        m.box(x + (3 if sx > 0 else 0), HY + 1, HZ + 5, 1, 1, 1, RAYO[2])
        cono(m, (sx * 3, HY + 4, HZ + 5), (sx * 8, HY + 8, HZ - 2), 1.3, PLUMA[1])        # ceja que sube hacia atrás
    # cresta de púas hacia atrás
    for i in range(7):
        a = (i - 3) * 0.22
        cuchilla((math.sin(a) * 3, HY + 3, HZ - 2), (math.sin(a) * 9, HY + 12 + (3 - abs(i - 3)) * 2, HZ - 16 - (3 - abs(i - 3)) * 2), 1.6, plumaje)
    # alas abiertas en cruz, hacia adelante, hechas de cuchillas
    for sx in (-1, 1):
        brazo = [(sx * 6, 38, 2), (sx * 16, 52, 2), (sx * 26, 66, -1), (sx * 34, 80, -5)]
        tubo(m, brazo, [3.2, 2.6, 2, 1.4], plumaje)
        for i in range(22):
            t = i / 21
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 14 + t * 14
            ang = math.radians(-100 + t * 60)                      # cuelgan hacia abajo y afuera, como sierra
            punta = (base[0] + sx * math.cos(ang) * -largo * 0.5 * (-1), base[1] + math.sin(ang) * largo, base[2] - 4 - t * 4)
            punta = (base[0] + sx * abs(math.cos(ang)) * largo * 0.55, base[1] + math.sin(ang) * largo, base[2] - 3 - t * 3)
            cuchilla(base, punta, 2.2 - t * 0.4, plumaje)
        for k in range(6):                                         # púas en el borde de ataque del ala
            t = (k + 0.5) / 6
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            cuchilla(base, (base[0] + sx * 3, base[1] + 6 + k * 0.6, base[2] + 2), 1.3, plumaje)
        cuchilla(brazo[-1], (sx * 40, 94, -8), 2, plumaje)          # garfio en la punta del ala
    # cola de cuchillas en abanico
    for i in range(7):
        a = math.radians(-54 + i * 18)
        cuchilla((0, 28, -5), (math.sin(a) * 16, 18 - abs(i - 3) * 1.5, -22 - math.cos(a) * 6), 2, plumaje)
    # arcos que saltan entre las puntas de las alas y la cabeza
    zigzag(m, (-34, 80, -5), (34, 80, -5), RAYO[1], rnd, 12, 0.8, 3)           # arco entre las puntas de las alas
    for i in range(10):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(18, 32)
        p0 = (math.cos(a) * r, rnd.uniform(26, 76), math.sin(a) * r * 0.8)
        zigzag(m, p0, (p0[0] + rnd.uniform(-3, 3), p0[1] + rnd.uniform(2, 5), p0[2]), RAYO[0], rnd, 2, 0.6, 1)
    return m


VACIO = [(255, 220, 255), (236, 120, 255), (176, 70, 236), (110, 40, 170), (60, 20, 100)]
NEGRO_V = [(26, 18, 38), (18, 12, 28), (38, 26, 54), (10, 6, 16)]


def _humo(m, rnd, n, zona, col=(30, 18, 44)):
    with en_parte(m, "humo"):
        return __humo_(m, rnd, n, zona, col)


def __humo_(m, rnd, n, zona, col=(30, 18, 44)):
    x0, x1, y0, y1, z0, z1 = zona
    for i in range(n):
        c = (rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1))
        r = rnd.uniform(1.5, 3.5)
        bola(m, *c, r, r * 0.7, r, lambda x, y, z: col if h(x, y, z) > 0.3 else NEGRO_V[3])


# ============================================================================= OSCURIDAD 1 · Reina Araña del Abismo
def arana_abismo():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(66)
    SEDA = (220, 206, 236)

    def caparazon(x, y, z):
        if h(x // 2, y // 2, z // 2, 8) > 0.94:
            return VACIO[2]
        return NEGRO_V[int(h(x, y, z) * 2.99)]

    # telaraña en el suelo y sello
    sello(m, 36, VACIO[3], VACIO[1], 7, salto=3)
    for k in range(12):
        a = math.tau * k / 12
        tubo(m, [(0, 0.5, -2), (math.cos(a) * 34, 0.5, -2 + math.sin(a) * 30)], [0.4, 0.4], SEDA, paso=0.5)
    for rr in (9, 16, 23, 30):
        for k in range(12):
            a0, a1 = math.tau * k / 12, math.tau * (k + 1) / 12
            tubo(m, [(math.cos(a0) * rr, 0.5, -2 + math.sin(a0) * rr * 0.88), (math.cos(a1) * rr * 0.94, 0.5, -2 + math.sin(a1) * rr * 0.83)],
                 [0.35, 0.35], SEDA, paso=0.5)
    # abdomen enorme con el ojo del eclipse en el lomo y púas
    bola(m, 0, 30, -16, 14, 13, 17, caparazon)
    for y in range(36, 44):                                       # dibujo en el lomo: ojo violeta rasgado
        for z in range(-28, -4):
            for x in range(-9, 10):
                d = ((x / 8.5) ** 2 + ((z + 16) / 11) ** 2)
                if d < 1 and (x, y, z) and h(0, 0, 0) >= 0:
                    yy = 30 + 13 * math.sqrt(max(0, 1 - (x / 14) ** 2 - ((z + 16) / 17) ** 2))
                    if abs(y - round(yy)) < 1:
                        col = VACIO[1] if 0.62 < d < 0.85 else (VACIO[0] if (abs(x) < 1.2 and abs(z + 16) < 6) else (NEGRO_V[3] if d < 0.62 else None))
                        if col:
                            m.put(x, round(yy) + 1, z, col)
    for i in range(10):
        a = rnd.uniform(-0.9, 0.9); zz = rnd.uniform(-28, -6)
        b = (math.sin(a) * 9, 38, zz)
        cono(m, b, (math.sin(a) * 15, 50 + rnd.uniform(0, 4), zz - 3), 1.6, lambda x, y, z: VACIO[2] if y > 47 else NEGRO_V[2])
    # cefalotórax y cabeza con 8 ojos
    bola(m, 0, 24, 8, 10, 8, 10, caparazon)
    bola(m, 0, 26, 17, 7, 6, 5, caparazon)
    for (x, y, r) in ((-3.2, 28, 1.6), (3.2, 28, 1.6), (-6, 29.5, 1), (6, 29.5, 1), (-1.6, 31, 0.9), (1.6, 31, 0.9), (-5, 26, 0.9), (5, 26, 0.9)):
        bola(m, x, y, 21.5, r, r, 0.8, lambda xx, yy, zz, x=x, y=y, r=r: VACIO[0] if math.dist((xx, yy), (x + 0.4, y + 0.4)) < r * 0.5 else VACIO[1])
    # corona de púas negras sobre la cabeza
    for k in range(7):
        a = math.pi * (0.12 + 0.76 * k / 6)
        cono(m, (math.cos(a) * 6, 29, 15 + math.sin(a) * 2), (math.cos(a) * 8, 37 + (k == 3) * 5 + (k % 2) * 2, 13), 1.2, NEGRO_V[2])
    # quelíceros: colmillos curvos que gotean luz violeta
    for sx in (-1, 1):
        q = curva((sx * 3, 22, 20), (sx * 5, 16, 26), (sx * 2, 10, 24), 10)
        tubo(m, q, [2.2 - k * 0.15 for k in range(len(q))], NEGRO_V[0])
        cono(m, q[-1], (sx * 1, 7, 23), 0.9, VACIO[1])
        m.put(sx * 1, 4, 23, VACIO[0]); m.put(sx * 1, 2, 23, VACIO[1])
    # 8 patas largas y articuladas, con anillos violetas y garras
    for sx in (-1, 1):
        for i, (z0, dz) in enumerate(((14, 10), (9, 4), (3, -4), (-3, -12))):
            p0 = (sx * 8, 24, z0)
            rodilla = (sx * (22 + i * 1.5), 44 - i * 2, z0 + dz * 0.6)
            pie = (sx * (36 + i * 2), 0, z0 + dz * 1.5)
            tubo(m, [p0, rodilla], [2.6, 2], caparazon)
            tubo(m, [rodilla, pie], [2, 0.8], caparazon)
            bola(m, *rodilla, 2.4, 2.4, 2.4, NEGRO_V[2])
            cono(m, rodilla, (rodilla[0] + sx * 2, rodilla[1] + 6, rodilla[2]), 1.1, VACIO[2])
            for t in (0.3, 0.6):
                c = tuple(rodilla[j] + (pie[j] - rodilla[j]) * t for j in range(3))
                bola(m, *c, 1.9, 1.2, 1.9, VACIO[3])
            if i % 2 == 0:                                         # hilos de seda de la pata al suelo
                tubo(m, [rodilla, (rodilla[0] * 1.1, 0.5, rodilla[2] + 4)], [0.3, 0.3], SEDA, paso=0.5)
    # almas flotando
    for i in range(8):
        c = (rnd.uniform(-30, 30), rnd.uniform(40, 66), rnd.uniform(-30, 20))
        bola(m, *c, 1.4, 1.4, 1.4, lambda x, y, z, c=c: VACIO[0] if math.dist((x, y, z), c) < 0.8 else VACIO[2])
    return m


# ============================================================================= OSCURIDAD 2 · Dragón de Hueso del Vacío
def dragon_vacio():
    global ESC
    ESC = 1.35
    m = ModeloEscalado()
    rnd = random.Random(13)
    HUESO = [(232, 226, 240), (206, 198, 218), (176, 166, 192)]
    MEMB = [(44, 24, 66), (32, 16, 50), (60, 34, 86)]

    def hueso(x, y, z):
        return HUESO[int(h(x, y, z) * 2.9)]

    sello(m, 36, VACIO[3], VACIO[1], 5, salto=2)
    _humo(m, rnd, 14, (-30, 30, 0, 4, -30, 26), (70, 44, 100))
    # columna en S: de la cola (atrás, abajo) al cuello alzado
    columna = curva((0, 6, -40), (0, 20, -6), (0, 30, 10), 22) + curva((0, 30, 10), (0, 44, 18), (0, 56, 24), 14)[1:]
    for i, p in enumerate(columna):
        r = 1.6 + (2.2 if 8 < i < 24 else 0.6)
        bola(m, *p, r, r, r, hueso)
        if i % 2 == 0:
            cono(m, p, (p[0], p[1] + r + 3.5, p[2] - 1.5), 1, HUESO[2])     # apófisis: púas por el lomo
    # costillas que encierran un fuego de alma violeta
    alma = (0, 22, 2)
    bola(m, *alma, 6, 6, 8, lambda x, y, z: degradado(VACIO, (math.dist((x, y, z), alma) / 8) ** 1.4))
    for i in range(7):
        z = -8 + i * 3.2
        yc = 27 + i * 0.4
        for sx in (-1, 1):
            q = curva((0, yc + 2, z), (sx * 13, yc - 2, z + 1), (sx * 6, 12, z + 3), 10)
            tubo(m, q, [1.1] * len(q), hueso)
    for i in range(6):                                            # llamas de alma que suben entre las costillas
        a = math.tau * i / 6
        cono(m, (math.cos(a) * 3, 26, 2 + math.sin(a) * 4), (math.cos(a) * 5, 34 + i % 2 * 3, 1 + math.sin(a) * 5), 1.6,
             lambda x, y, z: degradado(VACIO, (y - 24) / 14))
    # patas de hueso con garras
    for sx, zz in ((-1, 10), (1, 10), (-1, -14), (1, -14)):
        tubo(m, [(sx * 5, 20, zz), (sx * 12, 14, zz + 3), (sx * 12, 2, zz + 5)], [2, 1.6, 1.4], hueso)
        for g in (-1.5, 0, 1.5):
            tubo(m, [(sx * 12 + g, 2, zz + 5), (sx * 12 + g, 0.5, zz + 9)], [0.8, 0.4], NEGRO_V[0])
    # cráneo con cuernos, cuencas encendidas y fauces abiertas escupiendo vacío
    HY, HZ = 58, 28
    bola(m, 0, HY, HZ, 6.5, 5.5, 7, hueso)
    tubo(m, [(0, HY - 1, HZ + 4), (0, HY - 2, HZ + 13)], [4.4, 2.8], hueso)            # hocico
    tubo(m, [(0, HY - 6, HZ + 2), (0, HY - 10, HZ + 11)], [3, 2], hueso)               # mandíbula abierta
    for z in range(int(HZ + 6), int(HZ + 13), 2):
        for sx in (-1, 1):
            m.put(sx * 2, HY - 4 - (z - HZ) * 0.15, z, (250, 248, 255)); m.put(sx * 2, HY - 7 - (z - HZ) * 0.3, z, (250, 248, 255))
    for sx in (-1, 1):
        bola(m, sx * 3.8, HY + 1.5, HZ + 4.5, 1.8, 1.6, 1.4, (8, 4, 14))
        bola(m, sx * 4.2, HY + 1.5, HZ + 5.2, 0.9, 0.9, 0.9, VACIO[0])
        cuerno = curva((sx * 4, HY + 4, HZ - 2), (sx * 12, HY + 10, HZ - 10), (sx * 8, HY + 18, HZ - 18), 12)
        tubo(m, cuerno, [2 - k * 0.13 for k in range(len(cuerno))], HUESO[2])
        cuerno2 = curva((sx * 5, HY + 1, HZ - 4), (sx * 13, HY + 1, HZ - 10), (sx * 15, HY + 6, HZ - 17), 10)
        tubo(m, cuerno2, [1.4 - k * 0.1 for k in range(len(cuerno2))], HUESO[2])
    aliento = curva((0, HY - 6, HZ + 14), (0, HY - 14, HZ + 24), (0, HY - 30, HZ + 30), 14)
    for k, p in enumerate(aliento):
        r = 1.4 + k * 0.55
        bola(m, *p, r, r * 0.8, r, lambda x, y, z, k=k: degradado(VACIO, 0.05 + k / 18 + h(x, y, z) * 0.3),
             solo_si=lambda x, y, z, k=k: h(x, y, z, 7) > k / 22)             # se deshace en chispas hacia el final
    # alas de hueso con membrana rasgada
    for sx in (-1, 1):
        hombro, codo, muneca = (sx * 5, 34, 4), (sx * 18, 52, -2), (sx * 28, 64, -8)
        tubo(m, [hombro, codo, muneca], [2, 1.6, 1.3], hueso)
        dedos = [(sx * 52, 70, -14), (sx * 54, 50, -14), (sx * 48, 30, -12), (sx * 34, 14, -8)]
        for d in dedos:
            tubo(m, [muneca, d], [1, 0.5], hueso)

        def membrana(x, y, z):
            return MEMB[int(h(x // 2, y // 2, z, 1) * 2.9)]

        bordes = [codo] + dedos + [(sx * 10, 18, 0)]
        for a, b in zip(bordes, bordes[1:]):
            medio = tuple(a[k] * 0.5 + b[k] * 0.5 + (muneca[k] - (a[k] * 0.5 + b[k] * 0.5)) * 0.25 for k in range(3))
            for tri in ((muneca, a, medio), (muneca, medio, b)):
                n = int(max(math.dist(tri[0], tri[1]), math.dist(tri[0], tri[2])) * 2) + 2
                for ii in range(n + 1):
                    for jj in range(n + 1 - ii):
                        u, v = ii / n, jj / n
                        w = 1 - u - v
                        p = tuple(tri[0][k] * w + tri[1][k] * u + tri[2][k] * v for k in range(3))
                        if h(round(p[0] / 3), round(p[1] / 3), 0, 4) > 0.12 or w > 0.5:      # agujeros en la membrana
                            m.put(round(p[0]), round(p[1]), round(p[2]), membrana(*p))
    # cola que termina en hoja de cristal violeta
    cono(m, columna[0], (0, 3, -50), 1.8, lambda x, y, z: VACIO[2] if z < -45 else HUESO[1])
    return m


# ============================================================================= OSCURIDAD 3 · El Rey del Vacío
def rey_vacio():
    global ESC
    ESC = 1.35
    m = ModeloEscalado()
    rnd = random.Random(31)
    ARM = [(34, 28, 46), (24, 20, 34), (50, 42, 66)]
    PLATA = (150, 140, 170)

    def armadura(x, y, z):
        if round(y) % 5 == 0:
            return VACIO[3]
        return ARM[int(h(x // 2, y // 2, z // 2) * 2.9)]

    sello(m, 34, VACIO[3], VACIO[1], 9, salto=4)
    # manos de espectro que salen del suelo
    for i in range(8):
        a = math.tau * i / 8 + 0.2
        b = (math.cos(a) * 24, 0, math.sin(a) * 22)
        tubo(m, [b, (b[0] * 0.95, 4, b[2] * 0.95)], [1.4, 1.2], (200, 186, 226))
        for g in range(4):
            gg = (g - 1.5) * 0.9
            tubo(m, [(b[0] * 0.95, 4, b[2] * 0.95), (b[0] * 0.9 + gg, 7 + (g % 2), b[2] * 0.9 + gg * 0.4)], [0.5, 0.35], (226, 214, 246))
    # capa hecha jirones que flota (no tiene piernas)
    for y in range(8, 46):
        t = (46 - y) / 38
        r = 8 + t * 12
        n = int(r * 7) + 8
        for k in range(n):
            ang = math.tau * k / n
            if y < 16 and h(k, 0, 0, 2) < (16 - y) / 8:
                continue
            for g in range(2):
                m.put(math.cos(ang) * (r - g), y, math.sin(ang) * (r - g) * 0.85, VACIO[3] if (y < 14 and h(k, y, 1) > 0.6) else NEGRO_V[int(h(k, y // 2, g) * 2.9)])
    # torso con armadura, cinturón y gema
    bola(m, 0, 50, 0, 11, 10, 8, armadura)
    bola(m, 0, 42, 0, 9, 3, 7, PLATA)
    bola(m, 0, 52, 7.5, 2.2, 2.8, 1.2, VACIO[1])
    # hombreras con púas en abanico
    for sx in (-1, 1):
        bola(m, sx * 13, 58, 0, 7, 5, 7, armadura)
        for k in range(5):
            cono(m, (sx * (11 + k * 1.6), 62, -4 + k * 2), (sx * (16 + k * 2.4), 74 + (2 - abs(k - 2)) * 3, -6 + k * 2), 1.5, ARM[2])
    # cabeza: capucha bajo una corona de púas y un rostro de vacío
    HY = 66
    bola(m, 0, HY, 1, 7, 7, 7, NEGRO_V[0], solo_si=lambda x, y, z: not (z > 3 and abs(x) < 4.5 and HY - 5 < y < HY + 4))
    for x in range(-4, 5):
        for y in range(HY - 5, HY + 4):
            if (x / 4.6) ** 2 + ((y - HY) / 4.6) ** 2 < 1:
                m.put(x, y, 4, (4, 2, 8))
    m.box(-3, HY, 5, 2, 1, 1, VACIO[0]); m.box(2, HY, 5, 2, 1, 1, VACIO[0])
    for k in range(9):                                            # corona alta de púas negras con llamas violetas
        a = math.pi * (0.0 + k / 8)
        c = (math.cos(a) * 6, HY + 6, math.sin(a) * 3 - 1)
        alto = 9 + (4 - abs(k - 4)) * 2.5
        cono(m, c, (c[0] * 1.3, c[1] + alto, c[2] - 1), 1.3, ARM[2])
        cono(m, (c[0] * 1.3, c[1] + alto, c[2] - 1), (c[0] * 1.35, c[1] + alto + 4, c[2] - 1), 1, lambda x, y, z: degradado(VACIO, 0.1 + h(x, y, z) * 0.3))
    # brazos y gran espada clavada en el suelo frente a él
    for sx in (-1, 1):
        tubo(m, [(sx * 12, 55, 2), (sx * 9, 44, 9), (sx * 2.5, 40, 12)], [3, 2.6, 2.4], armadura)
        bola(m, sx * 2, 40, 12.5, 2.4, 2.4, 2.4, PLATA)
    tubo(m, [(0, 47, 14), (0, 38, 14)], [1.3, 1.3], PLATA)                                 # empuñadura
    m.box(-8, 36, 13, 17, 2, 2, PLATA)                                                     # guarda
    for sx in (-1, 1):
        cono(m, (sx * 8, 37, 14), (sx * 11, 41, 14), 1, PLATA)
    bola(m, 0, 48.5, 14, 1.8, 1.8, 1.8, VACIO[1])                                          # pomo con gema
    for y in range(1, 36):                                                                 # hoja enorme con filo encendido
        ancho = 4.2 if y > 7 else 4.2 * y / 7
        for x in range(-5, 6):
            if abs(x) <= ancho:
                col = VACIO[1] if abs(x) >= ancho - 0.8 else (VACIO[0] if (x == 0 and y % 4 == 0) else NEGRO_V[0])
                m.put(x, y, 14, col); m.put(x, y, 13, NEGRO_V[1])
    for k in range(8):                                                                     # grietas donde clava la espada
        a = math.tau * k / 8
        p = (0, 0.5, 13)
        for j in range(4):
            q = (p[0] + math.cos(a) * 3 + rnd.uniform(-1, 1), 0.5, p[2] + math.sin(a) * 3 + rnd.uniform(-1, 1))
            tubo(m, [p, q], [0.5, 0.5], VACIO[1], paso=0.4)
            p = q
    # orbes de vacío
    for i in range(6):
        a = math.tau * i / 6 + 0.3
        c = (math.cos(a) * 30, 54 + (i % 2) * 8, math.sin(a) * 25)
        bola(m, *c, 2.4, 2.4, 2.4, lambda x, y, z, c=c: VACIO[0] if math.dist((x, y, z), c) < 1 else (6, 2, 12))
        for k in range(14):
            b = math.tau * k / 14
            m.put(c[0] + math.cos(b) * 3.6, c[1] + math.sin(b) * 3.6, c[2], VACIO[1])
    return m




OBSID = [(40, 30, 34), (28, 20, 24), (58, 42, 44), (18, 12, 16)]
FUEGO_C = [(255, 255, 235), (255, 236, 130), (255, 176, 50), (240, 96, 30), (180, 36, 26), (110, 20, 20)]


def _llama(m, base, punta, r, invertir=False):
    """Lengua de fuego: blanca en la raíz, roja en la punta."""
    largo = max(1.0, math.dist(base, punta))
    cono(m, base, punta, r, lambda x, y, z: degradado(FUEGO_C, math.dist((x, y, z), base) / largo * 0.95))


def _suelo_lava(m, rnd, r, cz=0):
    """Costra de obsidiana partida con ríos de lava entre las placas."""
    with en_parte(m, "suelo"):
        return __suelo_lava_(m, rnd, r, cz)


def __suelo_lava_(m, rnd, r, cz=0):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if (x / r) ** 2 + (z / r) ** 2 < 1:
                celda = h(x // 5, 0, z // 5, 2)
                borde = (x % 5 == 0) or (z % 5 == 0)
                if borde and h(x, 0, z, 3) > 0.25:
                    m.put(x, 0, cz + z, degradado(FUEGO_C, 0.25 + h(x, 1, z) * 0.45))
                elif celda > 0.2:
                    m.put(x, 0, cz + z, OBSID[int(h(x, 0, z) * 2.9)])
    for i in range(30):                                        # brasas sueltas en el aire
        m.put(rnd.uniform(-r, r), rnd.uniform(6, 70), cz + rnd.uniform(-r, r), FUEGO_C[rnd.randint(1, 3)])


# ============================================================================= FUEGO 1 · Ígnaro, la Bestia de Magma
def tigre_magma():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(5)

    def piel(x, y, z):
        f = math.sin(z * 0.5 + math.sin(y * 0.35) * 1.4 + h(x // 2, y // 3, 0) * 1.3)
        if f > 0.8 and y > 14:
            return degradado(FUEGO_C, 0.15 + (1 - f) * 2.2)       # rayas de lava
        return OBSID[int(h(x, y, z) * 2.9)]

    _suelo_lava(m, rnd, 34, 2)
    sello(m, 30, FUEGO_C[4], FUEGO_C[2], 5, cz=2)
    bola(m, 0, 27, -6, 10.5, 9.5, 17, piel)
    bola(m, 0, 31, 10, 12.5, 12, 10, piel)
    bola(m, 0, 26, -18, 10, 9, 7.5, piel)
    for sx, zz in ((-1, 14), (1, 14), (-1, -17), (1, -17)):
        tubo(m, [(sx * 8, 26, zz), (sx * 10, 13, zz + 2), (sx * 10, 3, zz + 3)], [5.4, 4.4, 4.1], piel)
        bola(m, sx * 10, 2, zz + 5, 4.8, 2.2, 5.4, OBSID[1])
        for g in (-2.4, 0, 2.4):
            tubo(m, [(sx * 10 + g, 2.5, zz + 9), (sx * 10 + g, 1.5, zz + 12), (sx * 10 + g, 0, zz + 13)], [0.9, 0.7, 0.4], FUEGO_C[1])
    # placas de obsidiana en hombros y lomo con costuras de lava
    for sx in (-1, 1):
        for i in range(3):
            c = (sx * 9, 37 - i * 2, 12 - i * 9)
            bola(m, *c, 5, 3, 5, lambda x, y, z: FUEGO_C[2] if h(x, y, z, 5) > 0.8 else OBSID[2])
            cono(m, (c[0] * 1.1, c[1] + 2, c[2]), (c[0] * 1.6, c[1] + 9, c[2] - 3), 1.6, OBSID[3])
    # melena de fuego: tres capas de lenguas, la de adentro más caliente
    HY, HZ = 40, 24
    for capa, (rad, largo, n) in enumerate(((10, 18, 22), (8.5, 14, 18), (7, 10, 14))):
        for k in range(n):
            a = math.pi * (-0.15 + 1.3 * k / (n - 1))
            b = (math.cos(a) * rad, HY + math.sin(a) * rad * 0.9, HZ - 4 - capa)
            p = (b[0] * 1.6, b[1] + largo * 0.7, b[2] - largo * 0.6)
            _llama(m, b, p, 2.8 - capa * 0.4)
    for z in range(-18, 10, 3):                                  # cresta de fuego por el lomo
        _llama(m, (0, 36, z), (rnd.uniform(-2, 2), 48 + rnd.uniform(0, 6), z - 5), 2.2)
    # cabeza rugiendo
    bola(m, 0, HY, HZ, 9, 8.5, 8.5, piel)
    bola(m, 0, HY - 2, HZ + 8, 6, 4, 4.5, OBSID[2])
    m.box(-1, HY + 1, HZ + 12, 3, 1, 1, OBSID[3])
    bola(m, 0, HY - 9, HZ + 6, 5.5, 2.2, 5, OBSID[1])
    m.box(-4, HY - 8, HZ + 4, 8, 3, 7, FUEGO_C[4])
    m.box(-3, HY - 7, HZ + 5, 6, 1, 5, FUEGO_C[1])
    for sx in (-1, 1):                                           # colmillos de sable y lava que gotea
        tubo(m, [(sx * 3.5, HY - 4, HZ + 10), (sx * 3.6, HY - 11, HZ + 11), (sx * 3.2, HY - 16, HZ + 10)], [1.4, 1, 0.4], (250, 240, 220))
        cono(m, (sx * 1.5, HY - 9, HZ + 10), (sx * 1.5, HY - 15, HZ + 10), 0.8, FUEGO_C[2])
        x = 4 if sx > 0 else -7
        m.box(x, HY + 2, HZ + 8, 3, 2, 1, FUEGO_C[0])
        m.box(x + (2 if sx > 0 else 0), HY + 2, HZ + 8, 1, 1, 1, FUEGO_C[2])
        cono(m, (sx * 3, HY + 5, HZ + 8), (sx * 9, HY + 8, HZ + 3), 1.4, OBSID[3])
        cuerno = curva((sx * 6, HY + 5, HZ + 2), (sx * 14, HY + 10, HZ - 4), (sx * 12, HY + 18, HZ - 14), 12)
        tubo(m, cuerno, [2.2 - k * 0.15 for k in range(len(cuerno))], lambda x, y, z: FUEGO_C[2] if h(x, y, z, 6) > 0.85 else OBSID[0])
    # cola de fuego
    cola = curva((0, 28, -25), (0, 34, -42), (0, 46, -48), 16)
    tubo(m, cola, [2.6 - k * 0.1 for k in range(len(cola))], piel)
    _llama(m, cola[-1], (0, 64, -50), 4.2)
    return m


# ============================================================================= FUEGO 2 · Volcarón, el Titán Volcán
def golem_volcan():
    global ESC
    ESC = 1.35
    m = ModeloEscalado()
    rnd = random.Random(30)

    def roca(x, y, z):
        f = math.sin(x * 0.45 + y * 0.32) + math.sin(z * 0.55 - y * 0.41) + math.sin((x + z) * 0.3)
        if abs(f) < 0.2:
            return degradado(FUEGO_C, 0.15 + abs(f) * 2.5)
        return OBSID[int(h(x // 2, y // 2, z // 2) * 3.99) % 4]

    _suelo_lava(m, rnd, 36, 2)
    sello(m, 32, FUEGO_C[4], FUEGO_C[2], 7, salto=3, cz=2)
    # piernas macizas
    for sx in (-1, 1):
        tubo(m, [(sx * 9, 34, 0), (sx * 12, 18, 4), (sx * 12, 4, 3)], [7.5, 6.5, 7], roca)
        bola(m, sx * 12, 2.5, 6, 8, 3, 9, OBSID[1])
        for t in (-4.5, 0, 4.5):
            cono(m, (sx * 12 + t, 2, 13), (sx * 12 + t * 1.2, 0, 18), 1.4, FUEGO_C[2])
    # torso con jaula de magma abierta en el pecho
    bola(m, 0, 50, 0, 17, 15, 12, roca, solo_si=lambda x, y, z: not (z > 2 and abs(x) < 9 and 42 < y < 58))
    nucleo = (0, 50, 6)
    bola(m, *nucleo, 7, 7, 6, lambda x, y, z: degradado(FUEGO_C, (math.dist((x, y, z), nucleo) / 7.2) ** 1.6))
    for i in range(4):
        y = 43 + i * 4.5
        tubo(m, [(-10, y, 2), (-6, y - 1, 11), (0, y - 1.5, 13), (6, y - 1, 11), (10, y, 2)], [1.1] * 5, OBSID[2])
    # hombreras-volcán con lava que se derrama
    for sx in (-1, 1):
        bola(m, sx * 19, 58, 0, 9, 7, 9, roca)
        for y in range(62, 74):
            rr = 9 - (y - 62) * 0.5
            bola(m, sx * 19, y, 0, rr, 0.6, rr, roca, solo_si=lambda x, yy, z, rr=rr, sx=sx: math.dist((x, z), (sx * 19, 0)) > rr - 3 or yy < 70)
        bola(m, sx * 19, 72, 0, 4.4, 1.4, 4.4, lambda x, y, z: degradado(FUEGO_C, 0.1 + h(x, y, z) * 0.4))
        for k in range(5):
            a = math.tau * k / 5 + sx
            for y in range(62, 73):
                rr = 9 - (y - 62) * 0.5 + 0.4
                m.put(sx * 19 + math.cos(a) * rr, y, math.sin(a) * rr, FUEGO_C[2 if y % 3 else 1])
    # cabeza: un cráter con ojos de fuego y la erupción saliendo de él
    HY = 66
    bola(m, 0, HY, 5, 8, 7, 7, roca)
    for y in range(HY + 4, HY + 12):
        rr = 7 - (y - HY - 4) * 0.45
        bola(m, 0, y, 4, rr, 0.6, rr, roca, solo_si=lambda x, yy, z, rr=rr: math.dist((x, z), (0, 4)) > rr - 2.6 or yy < HY + 9)
    bola(m, 0, HY + 10, 4, 3.2, 1.2, 3.2, FUEGO_C[1])
    for sx in (-1, 1):
        m.box(sx * 3 - (2 if sx < 0 else 0), HY, 11, 3, 2, 1, FUEGO_C[0])
        cono(m, (sx * 2, HY + 2, 11), (sx * 6, HY + 3, 10), 1.1, OBSID[3])
    m.box(-4, HY - 5, 11, 8, 2, 1, FUEGO_C[2])
    for x in (-3, -1, 1, 3):
        m.put(x, HY - 4, 12, (250, 236, 210))
    # erupción: columna, bombas de lava y humo
    tubo(m, [(0, HY + 11, 4), (1, HY + 22, 2), (3, HY + 32, -2)], [2.6, 2, 1.4], lambda x, y, z: degradado(FUEGO_C, (y - HY - 10) / 26))
    for i in range(12):
        c = (rnd.uniform(-14, 14), rnd.uniform(HY + 18, HY + 40), rnd.uniform(-10, 8))
        bola(m, *c, 1.5, 1.5, 1.5, FUEGO_C[rnd.randint(1, 3)])
        tubo(m, [c, (c[0] * 0.8, c[1] - 4, c[2] * 0.8)], [0.6, 0.3], FUEGO_C[3])
    for i in range(8):
        c = (rnd.uniform(-4, 6) + i, HY + 34 + i * 3.5, -4 - i * 1.6)
        r = 3 + i * 0.6
        bola(m, *c, r, r * 0.8, r, lambda x, y, z: (84, 78, 84) if h(x, y, z) > 0.4 else (116, 108, 114))
    # brazos con puños de magma que gotean
    for sx in (-1, 1):
        tubo(m, [(sx * 21, 54, 2), (sx * 27, 40, 5), (sx * 27, 28, 9)], [6.5, 6, 6], roca)
        bola(m, sx * 27, 21, 10, 8, 7.5, 8, lambda x, y, z: degradado(FUEGO_C, 0.2 + h(x, y, z) * 0.35) if h(x // 2, y // 2, z // 2, 4) > 0.5 else OBSID[2])
        for k in range(4):
            c = (sx * 27 + rnd.uniform(-5, 5), 13, 10 + rnd.uniform(-5, 5))
            cono(m, c, (c[0], c[1] - rnd.uniform(4, 9), c[2]), 1.1, FUEGO_C[2])
    return m


# ============================================================================= FUEGO 3 · Pyrael, el Fénix del Infierno
def fenix_carmesi():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(8)
    PLUMA = [(176, 34, 30), (140, 22, 24), (206, 60, 36)]

    def plumaje(x, y, z):
        if h(x, y, z, 2) > 0.9:
            return FUEGO_C[2]
        return PLUMA[int(h(x, y, z) * 2.9)]

    # torbellino de fuego que lo sostiene
    sello(m, 26, FUEGO_C[4], FUEGO_C[1], 5)
    for k in range(34):
        t = k / 33
        a = t * math.tau * 2.2
        r = 5 + t * 11
        c = (math.cos(a) * r, 1 + t * 14, math.sin(a) * r)
        _llama(m, c, (c[0] * 1.2 + math.sin(a) * 3, c[1] + 4 + t * 2, c[2] * 1.2 - math.cos(a) * 3), 1 + t * 0.5)
    # cuerpo y cabeza al frente
    bola(m, 0, 34, 1, 7.5, 10, 7, plumaje)
    bola(m, 0, 33, 5, 5, 7, 4, lambda x, y, z: FUEGO_C[1] if round(y) % 2 else FUEGO_C[2])
    tubo(m, [(0, 42, 3), (0, 47, 9), (0, 49, 14)], [5.2, 4.6, 4.2], plumaje)
    HY, HZ = 51, 17
    bola(m, 0, HY, HZ, 6, 5.4, 6.2, plumaje)
    tubo(m, [(0, HY + 1, HZ + 4), (0, HY + 1, HZ + 9), (0, HY - 1, HZ + 12), (0, HY - 3, HZ + 13)], [2.3, 1.8, 1.2, 0.5], (40, 26, 26))
    tubo(m, [(0, HY - 3, HZ + 4), (0, HY - 6, HZ + 9)], [1.7, 1], (40, 26, 26))
    aliento = curva((0, HY - 3, HZ + 11), (0, HY - 8, HZ + 20), (0, HY - 18, HZ + 26), 12)
    for k, p in enumerate(aliento):
        r = 1.2 + k * 0.45
        bola(m, *p, r, r, r, lambda x, y, z, k=k: degradado(FUEGO_C, 0.05 + k / 14 + h(x, y, z) * 0.2), solo_si=lambda x, y, z, k=k: h(x, y, z, 7) > k / 24)
    for sx in (-1, 1):
        x = 4 if sx > 0 else -6
        m.box(x, HY + 1, HZ + 5, 3, 2, 1, FUEGO_C[0])
        cono(m, (sx * 3, HY + 4, HZ + 5), (sx * 8, HY + 7, HZ - 2), 1.2, (60, 20, 20))
    for i in range(9):                                           # corona de fuego
        a = (i - 4) * 0.25
        _llama(m, (math.sin(a) * 3, HY + 4, HZ - 2), (math.sin(a) * 10, HY + 16 + (4 - abs(i - 4)) * 2.4, HZ - 14), 1.6)
    # alas en V de cuchillas de fuego
    for sx in (-1, 1):
        brazo = [(sx * 6, 38, 1), (sx * 16, 52, 0), (sx * 27, 66, -3), (sx * 35, 80, -7)]
        tubo(m, brazo, [3, 2.6, 2.2, 1.6], plumaje)
        for i in range(22):
            t = i / 21
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 14 + t * 16
            ang = math.radians(-100 + t * 60)
            punta = (base[0] + sx * abs(math.cos(ang)) * largo * 0.55, base[1] + math.sin(ang) * largo, base[2] - 3 - t * 3)
            medio = tuple(base[j] + (punta[j] - base[j]) * 0.45 for j in range(3))
            cono(m, base, medio, 2.2 - t * 0.3, plumaje)
            _llama(m, medio, punta, 1.8 - t * 0.3)
        _llama(m, brazo[-1], (sx * 42, 98, -10), 2.2)
    # cola de estelas de fuego
    for i in range(5):
        dx = (i - 2) * 5
        pts = curva((dx * 0.3, 27, -6), (dx, 18, -22), (dx * 1.8, 14 + abs(i - 2) * 3, -40), 14)
        tubo(m, pts, [1.8 - k * 0.07 for k in range(len(pts))], plumaje)
        _llama(m, pts[-1], (dx * 2.2, 22 + abs(i - 2) * 3, -48), 2.4)
    for i in range(20):
        m.put(rnd.uniform(-34, 34), rnd.uniform(20, 96), rnd.uniform(-40, 20), FUEGO_C[rnd.randint(1, 3)])
    return m




MAR = [(240, 252, 255), (150, 228, 255), (70, 170, 235), (30, 100, 180), (14, 50, 110), (8, 24, 60)]
BIOLUZ = [(240, 255, 255), (130, 250, 255), (60, 200, 255)]


def _remolino(m, rnd, r, cz=0):
    """Remolino de agua oscura con crestas de espuma en espiral."""
    with en_parte(m, "suelo"):
        return __remolino_(m, rnd, r, cz)


def __remolino_(m, rnd, r, cz=0):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.dist((x, z), (0, 0))
            if d < r:
                ang = math.atan2(z, x)
                f = math.sin(ang * 3 + d * 0.35)
                col = MAR[0] if f > 0.93 else (MAR[1] if f > 0.75 else degradado(MAR[2:], 1 - d / r * 0.8 + h(x, 0, z) * 0.15))
                m.put(x, 0, cz + z, col)
                if f > 0.9 and h(x, 1, z) > 0.5:
                    m.put(x, 1, cz + z, MAR[0])
    for i in range(30):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(r * 0.5, r)
        m.put(math.cos(a) * rr, rnd.uniform(2, 12), cz + math.sin(a) * rr, MAR[rnd.randint(0, 1)])


# ============================================================================= AGUA 1 · Leviatán del Abismo
def leviatan_abismo():
    global ESC
    ESC = 1.35
    m = ModeloEscalado()
    rnd = random.Random(14)
    ESCAMA = [(24, 74, 96), (18, 56, 78), (34, 96, 120)]
    VIENTRE = [(200, 236, 230), (170, 214, 210)]

    _remolino(m, rnd, 34)
    sello(m, 36, MAR[3], MAR[1], 8, salto=3)
    parte(m, "cuerpo")
    # jorobas del cuerpo que asoman del agua (es enorme: la mayor parte está abajo)
    for (cx, cz, r, alto) in ((-20, -14, 4.5, 9), (18, -20, 4, 8)):
        arco = curva((cx - 7, -2, cz), (cx, alto * 2, cz), (cx + 7, -2, cz + 2), 12)
        tubo(m, arco, [r] * len(arco), lambda x, y, z: ESCAMA[int(h(x, y, z) * 2.9)])
        for p in arco[3:-3:2]:
            cono(m, (p[0], p[1] + r - 1, p[2]), (p[0], p[1] + r + 4, p[2] - 1.5), 1.2, BIOLUZ[2])
    parte(m, "torso")
    # cuerpo principal que se alza en S
    ruta = curva((-6, -2, -8), (12, 26, -10), (0, 34, 4), 18) + curva((0, 34, 4), (-10, 42, 14), (0, 54, 22), 16)[1:]
    n = len(ruta)
    for i, p in enumerate(ruta):
        r = 6.8 - i * 0.07
        siguiente = ruta[min(i + 1, n - 1)]
        def piel(x, y, z, p=p, r=r):
            if y < p[1] - r * 0.35:
                return VIENTRE[(round(y) + round(z)) % 2]                   # placas del vientre
            if abs(abs(x - p[0]) - r * 0.8) < 0.7 and round(z) % 3 == 0:
                return BIOLUZ[1]                                            # manchas que brillan en los costados
            return ESCAMA[int(h(x, y, z) * 2.9)]
        bola(m, *p, r, r, r, piel)
        if i % 2 == 0 and i < n - 4:                                       # aleta dorsal continua
            d, u, v = base_orto(tuple(siguiente[k] - p[k] for k in range(3)))
            arriba = v if v[1] > 0 else tuple(-c for c in v)
            alto = 5 + 3 * math.sin(i * 0.4)
            b = tuple(p[k] + arriba[k] * (r - 0.5) for k in range(3))
            t = tuple(p[k] + arriba[k] * (r + alto) - d[k] * 2 for k in range(3))
            tubo(m, [b, t], [1.1, 0.4], lambda x, y, z: BIOLUZ[1] if y > b[1] + alto * 0.7 else (40, 140, 170))
    parte(m, "cabeza")
    # cabeza de dragón marino
    hx, hy, hz = ruta[-1]
    bola(m, hx, hy, hz + 1, 7, 6, 7.5, lambda x, y, z: ESCAMA[int(h(x, y, z) * 2.9)])
    tubo(m, [(hx, hy, hz + 5), (hx, hy - 1, hz + 15)], [5, 3.2], ESCAMA[2])         # hocico
    tubo(m, [(hx, hy - 6, hz + 4), (hx, hy - 10, hz + 13)], [3.6, 2.4], ESCAMA[1])  # mandíbula abierta
    tubo(m, [(hx, hy - 4, hz + 5), (hx, hy - 6, hz + 12)], [2.4, 1.4], (90, 16, 40))
    for z in range(int(hz + 6), int(hz + 15), 2):
        for sx in (-1, 1):
            m.put(hx + sx * 2.5, hy - 3 - (z - hz) * 0.08, z, (250, 250, 245))
            m.put(hx + sx * 2, hy - 7 - (z - hz) * 0.3, z, (250, 250, 245))
    for sx in (-1, 1):
        m.box(hx + (3 if sx > 0 else -6), hy + 1, hz + 6, 3, 2, 1, BIOLUZ[0])
        cono(m, (hx + sx * 3, hy + 4, hz + 6), (hx + sx * 8, hy + 6, hz), 1.2, ESCAMA[1])
        cuerno = curva((hx + sx * 4, hy + 4, hz - 2), (hx + sx * 9, hy + 10, hz - 10), (hx + sx * 7, hy + 14, hz - 20), 12)
        tubo(m, cuerno, [1.8 - k * 0.12 for k in range(len(cuerno))], (210, 230, 236))
        for k in range(5):                                                 # aletas-abanico a los lados de la cabeza
            a = math.radians(-30 + k * 22)
            tubo(m, [(hx + sx * 6, hy, hz), (hx + sx * (6 + math.cos(a) * 11), hy + math.sin(a) * 9, hz - 4)], [0.7, 0.4], BIOLUZ[2])
        triangulo(m, (hx + sx * 6, hy, hz), (hx + sx * 16, hy - 5, hz - 4), (hx + sx * 13, hy + 8, hz - 4),
                  lambda x, y, z: (40, 150, 190) if h(x, y, z) > 0.2 else BIOLUZ[2])
        bigote = curva((hx + sx * 3, hy - 2, hz + 13), (hx + sx * 13, hy - 4, hz + 16), (hx + sx * 16, hy - 14, hz + 8), 12)
        tubo(m, bigote, [0.6] * len(bigote), BIOLUZ[1])
    parte(m, "polvo")
    # chorros de agua que caen del cuerpo al salir
    for i in range(40):                                                    # gotas que caen del cuerpo al salir
        p = ruta[rnd.randint(4, n - 6)]
        m.put(p[0] + rnd.uniform(-8, 8), rnd.uniform(2, p[1]), p[2] + rnd.uniform(-8, 8), MAR[rnd.randint(0, 1)])
    return m


# ============================================================================= AGUA 2 · Medusa Abisal
def medusa_abisal():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(52)
    CAMPANA = [(110, 200, 240), (150, 150, 250), (200, 140, 240), (240, 200, 255)]

    _remolino(m, rnd, 30)
    sello(m, 30, (120, 90, 220), BIOLUZ[1], 6)
    parte(m, "campana")
    # campana: domo con nervaduras, de cian a violeta, con borde claro
    CY = 52
    for x in range(-20, 21):
        for z in range(-20, 21):
            d = math.dist((x, z), (0, 0))
            if d < 19:
                top = CY + 14 * math.sqrt(max(0, 1 - (d / 19) ** 2))
                for y in range(int(top) - 1, int(top) + 1):
                    ang = math.atan2(z, x)
                    nervio = abs(math.sin(ang * 8)) < 0.12
                    col = BIOLUZ[0] if nervio and d > 4 else degradado(CAMPANA, d / 19 + h(x, y, z) * 0.1)
                    m.put(x, y, z, col)
    for k in range(240):                                                   # borde ondulado
        a = math.tau * k / 240
        r = 19 + math.sin(a * 12) * 1.2
        for g in range(3):
            m.put(math.cos(a) * r, CY - g * 0.8 + math.sin(a * 12) * 0.8, math.sin(a) * r, CAMPANA[3] if g == 0 else CAMPANA[2])
    # corazón brillante adentro y anillo de ojos alrededor (lo que la hace tétrica)
    bola(m, 0, CY + 6, 0, 7, 5, 7, lambda x, y, z: degradado([(255, 240, 255), (255, 150, 230), (200, 80, 220)], math.dist((x, y, z), (0, CY + 6, 0)) / 7))
    for k in range(10):
        a = math.tau * k / 10
        c = (math.cos(a) * 15.5, CY + 6, math.sin(a) * 15.5)
        bola(m, *c, 1.5, 1.2, 1.5, (250, 250, 230))
        m.put(c[0] * 1.08, c[1], c[2] * 1.08, (20, 10, 30))
    parte(m, "volantes")
    # cortinas de volantes bajo la campana
    for k in range(36):
        a = math.tau * k / 36
        for y in range(int(CY - 10), int(CY)):
            r = 17 - (CY - y) * 0.4 + math.sin(y * 0.8 + k) * 1.2
            m.put(math.cos(a) * r, y, math.sin(a) * r, CAMPANA[2] if (y + k) % 3 else CAMPANA[3])
    parte(m, "brazos")
    # brazos orales gruesos que se retuercen
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        pts = [(math.cos(a + t * 0.7) * (5 + t * 4), CY - 4 - t * 9, math.sin(a + t * 0.7) * (5 + t * 4)) for t in range(6)]
        tubo(m, pts, [3, 2.6, 2.2, 1.8, 1.3, 0.8], lambda x, y, z: CAMPANA[3] if h(x, y, z) > 0.6 else CAMPANA[1])
    parte(m, "tentaculos")
    # tentáculos largos con nudos de luz que llegan al agua
    for k in range(22):
        a = math.tau * k / 22
        r0 = 17
        pts = []
        for t in range(9):
            y = CY - 2 - t * 6.2
            if y < 1:
                break
            r = r0 + math.sin(t * 0.8 + k) * 4 + t * 0.6
            pts.append((math.cos(a + math.sin(t * 0.5 + k) * 0.15) * r, y, math.sin(a + math.sin(t * 0.5 + k) * 0.15) * r))
        tubo(m, pts, [0.6] * len(pts), CAMPANA[1])
        for p in pts[1::2]:
            bola(m, *p, 1, 1, 1, BIOLUZ[1])
    parte(m, "flotantes")
    # medusas pequeñas y burbujas
    for i in range(6):
        c = (rnd.uniform(-30, 30), rnd.uniform(20, 70), rnd.uniform(-30, 26))
        bola(m, *c, 2.4, 1.6, 2.4, CAMPANA[rnd.randint(0, 2)], solo_si=lambda x, y, z, c=c: y >= c[1])
        for t in range(3):
            m.put(c[0] + rnd.uniform(-1.5, 1.5), c[1] - 1.5 - t * 1.4, c[2] + rnd.uniform(-1.5, 1.5), BIOLUZ[2])
    return m




ORO_F = [(255, 236, 160), (240, 190, 70), (190, 130, 40)]


def _poligono(m, centro, borde, fn, grosor=1):
    """Rellena un abanico desde `centro` hasta los puntos del `borde` (alas, velos)."""
    for a, b in zip(borde, borde[1:]):
        triangulo(m, centro, a, b, fn, grosor)


# ============================================================================= FUEGO 1 · Polilla de Brasas
def polilla_brasas():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(3)
    CARBON = [(40, 30, 32), (28, 20, 22), (58, 44, 44)]
    sello(m, 26, FUEGO_C[4], FUEGO_C[2], 5)
    for i in range(60):                                          # ceniza y brasas cayendo
        m.put(rnd.uniform(-40, 40), rnd.uniform(2, 80), rnd.uniform(-20, 24), FUEGO_C[rnd.randint(1, 3)] if i % 3 else (120, 110, 110))

    def ala(raiz, puntos, ojo, r_ojo, sx):
        def color(x, y, z):
            d = math.dist((x, y), (raiz[0], raiz[1]))
            do = math.dist((x, y), (ojo[0], ojo[1]))
            if do < r_ojo:                                         # ocelo: el "ojo" del ala que mira
                if do < r_ojo * 0.18:
                    return (20, 8, 8)
                if do < r_ojo * 0.4:
                    return FUEGO_C[0]
                if do < r_ojo * 0.7:
                    return FUEGO_C[1]
                if do < r_ojo * 0.85:
                    return (24, 12, 12)
                return FUEGO_C[3]
            ang = math.atan2(y - raiz[1], (x - raiz[0]) * sx)
            if abs(math.sin(ang * 9)) < 0.08 and d > 4:
                return (30, 14, 12)                                # venas negras
            lejos = max(math.dist((p[0], p[1]), (raiz[0], raiz[1])) for p in puntos)
            t = d / lejos
            if t > 0.86:
                return (30, 14, 12) if h(x, y, z) > 0.35 else FUEGO_C[1]       # borde oscuro con chispas
            return degradado([FUEGO_C[5], FUEGO_C[4], FUEGO_C[3], FUEGO_C[2], FUEGO_C[1]], t * 1.1)
        _poligono(m, raiz, puntos, color, 2)

    for sx in (-1, 1):
        # ala delantera grande, hacia arriba y afuera
        borde = [(sx * 4, 44, -1)] + [(sx * (6 + math.sin(t) * 40 * (0.55 + 0.45 * math.sin(t))), 44 + math.cos(t) * 30 + 6, -3 - math.sin(t) * 3)
                                      for t in [k / 14 * math.pi * 0.95 for k in range(15)]] + [(sx * 6, 36, -1)]
        ala((sx * 4, 42, -1), borde, (sx * 22, 58), 7.5, sx)
        # ala trasera, más baja y redondeada, con cola
        borde2 = [(sx * 5, 36, -1)] + [(sx * (6 + math.sin(t) * 26), 36 - (1 - math.cos(t)) * 14, -2 - math.sin(t) * 2)
                                       for t in [k / 12 * math.pi * 0.9 for k in range(13)]] + [(sx * 12, 12, -2), (sx * 5, 32, -1)]
        ala((sx * 5, 35, -1), borde2, (sx * 17, 27), 4.5, sx)
    # cuerpo: tórax peludo, abdomen anillado, cabeza con ojos compuestos
    bola(m, 0, 40, 1, 5.5, 6.5, 5.5, lambda x, y, z: FUEGO_C[2] if h(x, y, z) > 0.82 else CARBON[int(h(x, y, z) * 2.9)])
    for i in range(8):
        y = 33 - i * 2.6
        r = 4.6 - i * 0.45
        bola(m, 0, y, -1 - i * 0.6, r, 1.6, r, FUEGO_C[3] if i % 2 else CARBON[1])
    bola(m, 0, 48, 3, 4, 3.6, 4, CARBON[0])
    for sx in (-1, 1):
        bola(m, sx * 3, 48.5, 5.5, 2.2, 2.4, 2, lambda x, y, z: FUEGO_C[1] if h(x, y, z) > 0.5 else FUEGO_C[3])
        antena = curva((sx * 1.5, 51, 4), (sx * 8, 62, 8), (sx * 14, 66, 2), 14)
        tubo(m, antena, [0.5] * len(antena), CARBON[2])
        for k, p in enumerate(antena[2::2]):                           # antenas plumosas de chispas
            tubo(m, [p, (p[0] + sx * 1.5, p[1] + 2.5, p[2] + 1)], [0.35, 0.3], FUEGO_C[1 if k % 2 else 2])
        for j in range(3):                                             # patas
            tubo(m, [(sx * 3, 38 - j * 2, 3), (sx * 8, 32 - j * 3, 6), (sx * 9, 26 - j * 3, 7)], [0.6, 0.5, 0.4], CARBON[0])
    # estela de ceniza ardiente bajo el abdomen
    for k in range(14):
        c = (rnd.uniform(-2, 2), 12 - k * 0.6, -6 - k * 0.5)
        bola(m, *c, 1 + k * 0.1, 1, 1 + k * 0.1, FUEGO_C[2] if k % 2 else (90, 70, 70))
    return m


# ============================================================================= FUEGO 2 · Genio de las Brasas
def genio_brasas():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(12)
    PIEL = [(196, 60, 34), (170, 44, 28), (220, 84, 44)]
    _suelo_lava(m, rnd, 30)
    sello(m, 28, FUEGO_C[4], ORO_F[0], 8, salto=3)

    def piel(x, y, z):
        if abs(math.sin(x * 0.7 + y * 0.35) * math.cos(z * 0.6 - y * 0.2)) > 0.93:
            return ORO_F[0]                                            # runas doradas en la piel
        return PIEL[int(h(x, y, z) * 2.9)]

    # lámpara de bronce en el suelo
    bola(m, 0, 4, 0, 9, 3.6, 6, ORO_F[1])
    bola(m, 0, 7, 0, 4, 1.4, 3, ORO_F[0])
    tubo(m, [(0, 4, 6), (0, 6, 12), (0, 9, 15)], [2.2, 1.4, 1], ORO_F[1])     # pico de la lámpara
    tubo(m, [(0, 4, -6), (0, 9, -10), (0, 5, -12)], [1, 1, 1], ORO_F[2])      # asa
    # cola de humo y fuego que sale del pico y sube en espiral hasta la cintura
    for k in range(40):
        t = k / 39
        a = t * math.tau * 1.6
        c = (math.cos(a) * (6 - t * 3), 10 + t * 22, 12 - t * 12 + math.sin(a) * (6 - t * 3))
        r = 2.2 + t * 5
        bola(m, *c, r, r * 0.85, r, lambda x, y, z, t=t: degradado(FUEGO_C, 0.55 - t * 0.45 + h(x, y, z) * 0.25) if h(x, y, z, 3) > 0.12 else (90, 60, 50))
    # torso musculoso
    bola(m, 0, 40, 0, 10, 9, 7, piel)
    bola(m, 0, 47, 0, 12, 6, 7.5, piel)
    for sx in (-1, 1):
        bola(m, sx * 4.5, 46, 5.5, 4, 3, 2, piel)                     # pectorales
    bola(m, 0, 44, 7.5, 2, 2.4, 1.2, (120, 230, 255))                   # gema en el pecho
    bola(m, 0, 33, 0, 8.5, 1.2, 6.5, ORO_F[1])                          # faja dorada
    # cabeza: llama en la coronilla, cuernos, ojos, barba de fuego
    HY = 58
    bola(m, 0, HY, 1, 6, 6.5, 6, piel)
    for sx in (-1, 1):
        m.box(sx * 2.5 - (2 if sx < 0 else 0), HY + 1, 6, 2, 1, 1, FUEGO_C[0])
        cono(m, (sx * 2, HY + 2.5, 6), (sx * 5, HY + 3.5, 5), 0.8, (60, 16, 16))
        cuerno = curva((sx * 5, HY + 3, 0), (sx * 11, HY + 6, -2), (sx * 10, HY + 13, -6), 12)
        tubo(m, cuerno, [1.8 - k * 0.12 for k in range(len(cuerno))], (40, 26, 24))
        bola(m, sx * 6.2, HY - 1, 1, 1, 1.6, 1, ORO_F[0])                 # aros
    m.box(-2, HY - 3, 6, 4, 1, 1, (60, 16, 16))
    for i in range(6):                                                 # barba de fuego
        _llama(m, ((i - 2.5) * 1.3, HY - 4, 5), ((i - 2.5) * 1.8, HY - 13 - (2.5 - abs(i - 2.5)) * 1.5, 7), 1.2)
    for i in range(7):                                                 # moño de llamas
        a = (i - 3) * 0.3
        _llama(m, (math.sin(a) * 2, HY + 5, 0), (math.sin(a) * 7, HY + 18 + (3 - abs(i - 3)) * 2.5, -4), 1.8)
    # cuatro brazos: los de arriba sostienen soles de fuego, los de abajo una cimitarra y un orbe
    for sx in (-1, 1):
        bola(m, sx * 12, 49, 0, 4.5, 4, 4.5, piel)
        tubo(m, [(sx * 13, 50, 0), (sx * 22, 58, 2), (sx * 24, 69, 4)], [3.2, 2.8, 2.6], piel)
        bola(m, sx * 22, 58, 2, 3, 0.9, 3, ORO_F[1])
        c = (sx * 26, 77, 5)
        bola(m, *c, 6.5, 6.5, 6.5, lambda x, y, z, c=c: degradado(FUEGO_C, (math.dist((x, y, z), c) / 6.6) ** 3 * 0.55 + h(x, y, z) * 0.12))
        for k in range(12):
            a = math.tau * k / 12
            _llama(m, (c[0] + math.cos(a) * 6, c[1] + math.sin(a) * 6, c[2]), (c[0] + math.cos(a) * 12, c[1] + math.sin(a) * 12 + 2, c[2] - 1), 1.4)
        tubo(m, [(sx * 11, 44, 1), (sx * 18, 38, 6), (sx * 16, 32, 11)], [2.8, 2.5, 2.4], piel)
        bola(m, sx * 18, 38, 6, 2.6, 0.9, 2.6, ORO_F[1])
    # cimitarra (derecha) y orbe (izquierda)
    tubo(m, [(16, 32, 11), (16, 30, 14)], [0.9, 0.9], ORO_F[2])
    filo = curva((16, 30, 14), (22, 18, 22), (20, 4, 18), 16)
    for k, p in enumerate(filo):
        ancho = 4.2 * math.sin(math.pi * min(1, k / 14)) + 0.6
        for w in range(int(ancho * 2) + 1):
            for g in range(2):
                m.put(p[0] - g, p[1] + w * 0.5, p[2] - w * 0.4, FUEGO_C[1] if w <= 1 else (226, 222, 234))
    c = (-16, 30, 13)
    bola(m, *c, 3, 3, 3, lambda x, y, z: degradado(FUEGO_C, (math.dist((x, y, z), c) / 3.2) ** 3 * 0.5))
    return m


# ============================================================================= FUEGO 3 · Escorpión de Magma
def escorpion_magma():
    global ESC
    ESC = 1.35
    m = ModeloEscalado()
    rnd = random.Random(21)

    def caparazon(x, y, z):
        if round(z) % 5 == 0 and h(x, 0, z) > 0.25:
            return degradado(FUEGO_C, 0.2 + h(x, y, z) * 0.4)        # juntas de lava entre placas
        return OBSID[int(h(x // 2, y // 2, z // 2) * 3.99) % 4]

    _suelo_lava(m, rnd, 36, 2)
    sello(m, 34, FUEGO_C[4], FUEGO_C[2], 6, cz=2)
    # cuerpo: cefalotórax y abdomen de placas
    bola(m, 0, 14, 8, 11, 6, 10, caparazon)
    for i in range(5):
        bola(m, 0, 14 - i * 0.3, -4 - i * 5.5, 12 - i * 0.6, 5.5, 4, caparazon)
    # ocho patas articuladas
    for sx in (-1, 1):
        for i, zz in enumerate((12, 6, 0, -6)):
            rod = (sx * (19 + i), 22 - i, zz + 2 - i)
            pie = (sx * (27 + i * 1.5), 0, zz + 4 - i * 2)
            tubo(m, [(sx * 9, 13, zz), rod, pie], [2, 1.6, 0.8], caparazon)
            cono(m, rod, (rod[0] + sx * 1, rod[1] + 4, rod[2]), 0.9, FUEGO_C[2])
    # pinzas enormes levantadas al frente, con filo de magma
    for sx in (-1, 1):
        brazo = [(sx * 9, 15, 15), (sx * 18, 22, 22), (sx * 15, 26, 32)]
        tubo(m, brazo, [3.2, 2.8, 3], caparazon)
        pinza = (sx * 15, 27, 36)
        bola(m, *pinza, 5, 4.5, 6, caparazon)
        for dedo, dy in ((1, 2.5), (-1, -2.5)):
            pts = curva((pinza[0], pinza[1] + dy, pinza[2] + 4), (pinza[0] + sx * 2, pinza[1] + dy * 2.2, pinza[2] + 10), (pinza[0], pinza[1] + dy * 0.6, pinza[2] + 15), 10)
            tubo(m, pts, [2.4 - k * 0.2 for k in range(len(pts))], lambda x, y, z: FUEGO_C[1] if h(x, y, z) > 0.6 else OBSID[2])
    # cabeza: racimo de ojos encendidos y quelíceros
    for (x, y, r) in ((-2.5, 19, 1.3), (2.5, 19, 1.3), (-5, 18, 0.9), (5, 18, 0.9), (-1, 21, 0.8), (1, 21, 0.8)):
        bola(m, x, y, 18, r, r, 0.8, FUEGO_C[0])
    # cola: segmentos que suben en arco sobre el lomo y aguijón incandescente
    cola = curva((0, 14, -28), (0, 52, -38), (0, 54, 4), 14)
    for k, p in enumerate(cola):
        r = 4.4 - k * 0.18
        bola(m, *p, r, r, r, caparazon)
        if k % 2 == 0:
            cono(m, p, (p[0], p[1] + r + 2.5, p[2] - 1), 0.9, OBSID[2])
    punta = cola[-1]
    bola(m, punta[0], punta[1] - 2, punta[2] + 3, 4.6, 4.2, 5, lambda x, y, z: degradado(FUEGO_C, 0.1 + h(x, y, z) * 0.3))
    aguijon = curva((punta[0], punta[1] - 4, punta[2] + 7), (punta[0], punta[1] - 10, punta[2] + 12), (punta[0], punta[1] - 16, punta[2] + 10), 10)
    tubo(m, aguijon, [1.8 - k * 0.16 for k in range(len(aguijon))], lambda x, y, z: FUEGO_C[0] if y < punta[1] - 12 else FUEGO_C[1])
    for k in range(5):                                                   # gotas de magma cayendo del aguijón
        m.put(punta[0] + rnd.uniform(-1, 1), punta[1] - 20 - k * 5, punta[2] + 10, FUEGO_C[2])
    return m




ORO_L = [(255, 248, 200), (255, 220, 110), (230, 170, 50), (180, 120, 30)]
BLANCO_L = [(255, 255, 255), (244, 242, 236), (226, 224, 218)]
PRISMA_L = [(255, 186, 214), (255, 222, 170), (255, 250, 180), (196, 250, 214), (176, 226, 255), (214, 196, 255)]


def _ojo(m, c, r, iris=(80, 170, 255), centro=None):
    """Ojo que mira hacia afuera (desde `centro`, o desde el eje del cuerpo): blanco, iris y pupila según hacia dónde
    da cada vóxel. Así se ve bien desde cualquier lado y gira con el jefe (antes miraba fijo a la cámara de la lámina)."""
    o = centro if centro is not None else (0.0, c[1], 0.0)
    vista = (c[0] - o[0], (c[1] - o[1]) * 0.5, c[2] - o[2])
    ln = math.sqrt(sum(k * k for k in vista)) or 1.0
    vista = tuple(k / ln for k in vista) if ln > 0.5 else (0.0, 0.0, 1.0)
    def col(x, y, z):
        d = (x - c[0], y - c[1], z - c[2])
        n = math.sqrt(sum(k * k for k in d)) or 1
        dot = sum(d[k] / n * vista[k] for k in range(3))
        if dot > 0.86:
            return (14, 10, 24)
        if dot > 0.55:
            return iris
        return BLANCO_L[0]
    bola(m, *c, r, r, r, col)


# ============================================================================= LUZ 1 · El Ángel de los Mil Ojos
def angel_mil_ojos():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(4)
    C = (0, 48, 0)
    sello(m, 28, ORO_L[2], ORO_L[0], 12, salto=5)
    parte(m, "cuerpo")
    # el corazón del ángel: un ojo enorme, abierto, que mira al frente y a veces parpadea (párpados = partes animadas)
    RO = 10.5
    parte(m, "ojo")

    def globo(x, y, z):
        d = (x - C[0], y - C[1], z - C[2])
        n = math.sqrt(sum(k * k for k in d)) or 1.0
        f = d[2] / n                                                   # cuánto mira hacia adelante (+z)
        if f > 0.93 and abs(d[0] / n) < 0.13:
            return (255, 255, 255) if (0.05 < d[0] / n and d[1] / n > 0.18) else (8, 4, 12)   # pupila rasgada con un brillo
        if f > 0.84:
            return degradado([(255, 252, 214), (255, 214, 90), (240, 150, 40), (200, 70, 30)], (1.0 - f) / 0.16)   # iris de luz
        if f > 0.8:
            return (120, 60, 20)                                       # aro oscuro del iris
        if h(x, y, z, 7) > 0.93 and f > 0.2:
            return (210, 70, 70)                                       # venitas
        return (250, 246, 236) if h(x, y, z) > 0.3 else (236, 230, 216)
    bola(m, *C, RO, RO, RO, globo)
    # párpados de marfil con borde de oro: arriba y abajo dejan una ranura abierta al frente
    for nombre, signo in (("parpado_sup", 1), ("parpado_inf", -1)):
        parte(m, nombre)

        def parpado(x, y, z, signo=signo):
            d = (x - C[0], y - C[1], z - C[2])
            n = math.sqrt(sum(k * k for k in d)) or 1.0
            borde = abs(d[1] / n * signo - 0.47) < 0.07
            return ORO_L[1] if borde else (BLANCO_L[1] if h(x, y, z) > 0.4 else (232, 222, 200))

        def es_parpado(x, y, z, signo=signo):
            d = (x - C[0], y - C[1], z - C[2])
            n = math.sqrt(sum(k * k for k in d)) or 1.0
            return n > RO + 0.4 and d[1] / n * signo > 0.42 and d[2] / n > -0.15
        bola(m, *C, RO + 1.6, RO + 1.6, RO + 1.6, parpado, solo_si=es_parpado)
        for k in range(7):                                             # pestañas de oro
            a = math.radians(-54 + k * 18)
            base = (C[0] + math.sin(a) * RO * 0.9, C[1] + signo * RO * 0.5, C[2] + math.cos(a) * RO * 0.86)
            punta = (base[0] + math.sin(a) * 2.0, base[1] + signo * 3.0, base[2] + math.cos(a) * 2.4)
            cono(m, base, punta, 0.5, ORO_L[1], 0.2)
    parte(m, "cuerpo")

    def piel_atras(x, y, z):
        # la nuca del ojo: placas de marfil con nervaduras de oro que brillan (desde atrás también se luce)
        d = (x - C[0], y - C[1], z - C[2])
        ang = math.atan2(d[1], d[0])
        if abs(math.sin(ang * 6)) < 0.12 or abs(math.dist((x, y, z), C) - (RO + 1.2)) < 0.3 and h(x, y, z, 4) > 0.85:
            return ORO_L[0]
        return BLANCO_L[1] if h(x, y, z) > 0.4 else (232, 222, 200)
    bola(m, *C, RO + 1.6, RO + 1.6, RO + 1.6, piel_atras,
         solo_si=lambda x, y, z: math.dist((x, y, z), C) > RO + 0.4 and (z - C[2]) / (math.dist((x, y, z), C) or 1) <= -0.15)
    # los mil ojos también miran hacia atrás: seis ojos en la nuca, mirando hacia afuera
    for k in range(6):
        a = math.tau * k / 6 + 0.5
        d = (math.cos(a) * 0.62, math.sin(a) * 0.62, -0.78)
        p = tuple(C[i] + d[i] * (RO + 1.8) for i in range(3))
        _ojo(m, p, 1.9, [(255, 190, 80), (120, 200, 255)][k % 2], centro=C)
    # tres anillos de oro entrelazados, cubiertos de ojos
    anillos = [(17, (1, 0, 0), (0, 1, 0)), (20.5, (1, 0, 0), (0, 0, 1)), (24, (0.7, 0, 0.7), (0.0, 0.5, -0.86))]
    for j, (r, u, v) in enumerate(anillos):
        parte(m, "anillo_%d" % j)
        nu = math.sqrt(sum(k * k for k in u)); u = tuple(k / nu for k in u)
        nv = math.sqrt(sum(k * k for k in v)); v = tuple(k / nv for k in v)
        n = int(r * 7)
        for k in range(n):
            a = math.tau * k / n
            p = tuple(C[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * r for i in range(3))
            bola(m, *p, 1.6, 1.6, 1.6, ORO_L[1] if k % 4 else ORO_L[2])
        for k in range(9 + j * 2):
            a = math.tau * (k + 0.5) / (9 + j * 2)
            p = tuple(C[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * r for i in range(3))
            _ojo(m, p, 2.2 + (j == 0) * 0.3, [(80, 170, 255), (255, 190, 80), (170, 120, 255)][j], centro=C)
    # alas: tres pares de alas blancas de puntas doradas alrededor del núcleo
    for sx in (-1, 1):
        for par, (giro, largo) in enumerate(((50, 30), (10, 34), (-35, 26))):
            parte(m, "ala_i" if sx < 0 else "ala_d")
            base = (sx * 7, C[1] + 2 - par * 3, -8)
            th = math.radians(28 + par * 14)                           # las alas se abren en V hacia atrás: tienen
            for i in range(10):                                        # volumen visto de costado y dejan ver la nuca
                ang = math.radians(giro - 22 + i * 5)
                rx = math.cos(ang) * largo
                punta = (sx * (7 + rx * math.cos(th)), C[1] + math.sin(ang) * largo, -10 - par * 2 - abs(rx) * math.sin(th))
                tubo(m, [base, punta], [1.6, 0.6], lambda x, y, z, p=punta: ORO_L[1] if math.dist((x, y, z), p) < 4 else BLANCO_L[int(h(x, y, z) * 2.9)])
    parte(m, "rayos")
    # rayos que salen del núcleo y polvo de luz
    for k in range(12):
        a = math.tau * k / 12
        tubo(m, [(C[0] + math.cos(a) * 11, C[1] + math.sin(a) * 11, -1), (C[0] + math.cos(a) * 16, C[1] + math.sin(a) * 16, -1)], [0.6, 0.3], BLANCO_L[0])
    parte(m, "polvo")
    for i in range(40):
        m.put(rnd.uniform(-34, 34), rnd.uniform(6, 86), rnd.uniform(-26, 26), ORO_L[rnd.randint(0, 1)])
    parte(m, "haz")
    # haz de luz que baja del núcleo al sello
    for y in range(1, 40, 2):
        for k in range(10):
            a = math.tau * k / 10 + y * 0.2
            m.put(math.cos(a) * 2.2, y, math.sin(a) * 2.2, ORO_L[0] if k % 2 else BLANCO_L[0])
    return m


# ============================================================================= LUZ 2 · Mantis Orquídea del Alba
def mantis_alba():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(9)
    PETALO = [(255, 240, 246), (255, 214, 232), (250, 190, 220), (255, 250, 230)]

    def petalo(x, y, z):
        return PETALO[int(h(x, y, z) * 3.99)]

    sello(m, 26, ORO_L[2], ORO_L[0], 6)
    parte(m, "suelo")
    for i in range(10):                                            # flores de cristal en el suelo
        a = math.tau * i / 10 + 0.3; r = rnd.uniform(14, 24)
        c = (math.cos(a) * r, 0, math.sin(a) * r)
        for k in range(5):
            b = math.tau * k / 5
            cono(m, c, (c[0] + math.cos(b) * 3, 2.5, c[2] + math.sin(b) * 3), 1, PRISMA_L[(i + k) % 6])
        m.put(c[0], 2, c[2], ORO_L[1])
    parte(m, "cuerpo")
    # abdomen en forma de pétalo, curvado hacia arriba atrás
    for i in range(14):
        t = i / 13
        c = (0, 22 + t * 8, -4 - t * 16)
        r = 4 + 8 * math.sin(math.pi * min(1, t * 1.1 + 0.05))
        bola(m, *c, r, r * 0.5, 2.4, lambda x, y, z, t=t: PETALO[3] if (round(z) % 3 == 0) else petalo(x, y, z))
    # tórax largo y erguido
    tubo(m, [(0, 24, 0), (0, 40, 6), (0, 56, 10)], [4.2, 3.4, 3.2], petalo)
    parte(m, "cabeza")
    # cabeza triangular con ojos dorados enormes
    HY, HZ = 60, 13
    bola(m, 0, HY, HZ, 7, 4.5, 4, petalo)
    for sx in (-1, 1):
        bola(m, sx * 7, HY + 1.5, HZ, 3.4, 3.6, 3.4, lambda x, y, z: ORO_L[0] if h(x, y, z) > 0.5 else ORO_L[1])
        m.put(sx * 7.5, HY + 2, HZ + 3.2, (30, 20, 10))
        antena = curva((sx * 1.5, HY + 3, HZ), (sx * 8, HY + 14, HZ + 2), (sx * 16, HY + 18, HZ - 6), 14)
        tubo(m, antena, [0.4] * len(antena), ORO_L[1])
    cono(m, (0, HY - 2, HZ + 1), (0, HY - 6, HZ + 2), 1.4, PETALO[2])
    # patas raptoras levantadas con hojas-guadaña de cristal prismático
    for sx in (-1, 1):
        parte(m, "brazo_i" if sx < 0 else "brazo_d")
        hombro = (sx * 3, 50, 9)
        codo = (sx * 13, 56, 17)
        tubo(m, [hombro, codo], [2.2, 2], petalo)
        bola(m, sx * 8, 53, 13, 3.4, 1.4, 3.4, PETALO[2])                # lóbulo de pétalo
        hoja = curva(codo, (sx * 17, 70, 22), (sx * 10, 78, 30), 18)
        for k, p in enumerate(hoja):
            ancho = 4.4 * math.sin(math.pi * min(1, k / 15)) + 0.6
            for w in range(int(ancho * 2) + 1):
                for g in range(2):
                    m.put(p[0] + sx * w * 0.5 + g * sx, p[1] - w * 0.3, p[2] - w * 0.4, PRISMA_L[k % 6] if w > 1 else BLANCO_L[0])
        for k in range(6):                                              # dientes de la guadaña
            p = hoja[2 + k * 2]
            cono(m, p, (p[0] - sx * 1.5, p[1] - 2, p[2] + 1.5), 0.6, ORO_L[0])
    parte(m, "cuerpo")
    # cuatro patas para caminar, con lóbulos de pétalo
    for sx in (-1, 1):
        for zz in (3, -3):
            rod = (sx * 10, 26, zz * 2)
            pie = (sx * 15, 0, zz * 3)
            tubo(m, [(sx * 2, 26, zz), rod, pie], [1.2, 1, 0.6], petalo)
            bola(m, *[(a + b) / 2 for a, b in zip((sx * 2, 26, zz), rod)], 2.6, 1, 2, PETALO[1])
    # alas de cristal abiertas detrás, como un abanico de vitral
    for sx in (-1, 1):
        parte(m, "ala_i" if sx < 0 else "ala_d")
        raiz = (sx * 1.5, 34, -3)
        for i in range(8):
            ang = math.radians(10 + i * 14)
            largo = 18 + (4 - abs(i - 4)) * 2
            punta = (sx * math.cos(ang) * largo * 1.1, 34 + math.sin(ang) * largo * 0.8, -8 - i * 0.8)
            col = PRISMA_L[i % 6]
            triangulo(m, raiz, punta, (sx * math.cos(ang + 0.1) * largo * 1.05, 34 + math.sin(ang + 0.1) * largo * 0.77, -8 - i * 0.8),
                      lambda x, y, z, c=col, r=raiz, l=largo: mezcla(c, BLANCO_L[0], math.dist((x, y), (r[0], r[1])) / l * 0.7))
            tubo(m, [raiz, punta], [0.4, 0.3], ORO_L[1])
    girar(m, -32)                                                # de frente a la cámara: se le ven los ojos y las dos guadañas
    return m


# ============================================================================= LUZ 3 · Ballena del Alba
def ballena_alba():
    global ESC
    ESC = 1.25
    m = ModeloEscalado()
    rnd = random.Random(15)

    def piel(x, y, z):
        if h(x, y, z, 3) > 0.985:
            return ORO_L[0]                                          # estrellas en la piel
        return BLANCO_L[int(h(x // 2, y // 2, z // 2) * 2.9)] if y > 36 else (214, 226, 240)

    sello(m, 34, ORO_L[2], ORO_L[0], 8, salto=3)
    # cuerpo: flota en diagonal, cabeza alta al frente
    eje = curva((0, 34, -40), (0, 40, -6), (0, 52, 30), 30)
    for i, p in enumerate(eje):
        r = 2.4 + 12 * math.sin(math.pi * min(1, 0.12 + i / 30 * 0.9))
        bola(m, *p, r * 0.92, r * 0.85, r * 0.9, piel)
        if 10 < i < 28:                                              # surcos dorados del vientre
            for k in range(-3, 4):
                m.put(k * 2, p[1] - r * 0.82, p[2], ORO_L[2] if k % 2 else ORO_L[1])
    # constelaciones doradas que le recorren el lomo
    for k in range(5):
        pts = [eje[6 + k * 4 + j] for j in range(4)]
        pts = [(rnd.uniform(-6, 6), p[1] + 10 + rnd.uniform(0, 2), p[2]) for p in pts]
        tubo(m, pts, [0.5] * len(pts), ORO_L[1])
        for p in pts:
            bola(m, *p, 1.1, 1.1, 1.1, BLANCO_L[0])
    hx, hy, hz = eje[-3]
    for sx in (-1, 1):
        _ojo(m, (sx * 8.5, hy - 1, hz - 3), 1.6, (255, 200, 90))
    # aletas largas de ballena jorobada, con borde de luz
    for sx in (-1, 1):
        p0 = eje[20]
        aleta = curva((sx * 10, p0[1] - 6, p0[2]), (sx * 28, p0[1] - 16, p0[2] - 4), (sx * 40, p0[1] - 10, p0[2] - 16), 14)
        tubo(m, aleta, [3.6 - k * 0.22 for k in range(len(aleta))], lambda x, y, z: ORO_L[0] if h(x, y, z) > 0.75 else BLANCO_L[1])
    # cola con aletas que dejan estela
    for sx in (-1, 1):
        tubo(m, [(0, 34, -40), (sx * 10, 37, -48), (sx * 18, 42, -50)], [3, 2.2, 1], piel)
    for i in range(50):                                              # estela de polvo de estrellas
        t = rnd.uniform(0, 1)
        m.put(rnd.uniform(-14, 14) * t, 34 + rnd.uniform(-6, 10), -48 - t * 26, ORO_L[rnd.randint(0, 1)] if i % 3 else BLANCO_L[0])
    # templo pequeño de oro sobre el lomo, con un sol en la cúpula
    t = eje[16]
    base_y = t[1] + 12
    m.box(-6, base_y, t[2] - 6, 12, 1, 12, ORO_L[2])
    for x in (-5, 4):
        for z in (-5, 4):
            m.box(x, base_y + 1, t[2] + z, 1, 7, 1, BLANCO_L[0])
    bola(m, 0, base_y + 9, t[2], 6, 3, 6, ORO_L[1], solo_si=lambda x, y, z: y >= base_y + 9)
    bola(m, 0, base_y + 4, t[2], 2, 2, 2, lambda x, y, z: degradado([BLANCO_L[0], ORO_L[0]], math.dist((x, y, z), (0, base_y + 4, t[2])) / 2.2))
    # cascada de luz que cae de su vientre al suelo
    for k in range(14):
        a = math.tau * k / 14
        x0, z0 = math.cos(a) * 6, math.sin(a) * 6
        for y in range(2, 26, 2):
            m.put(x0 * (1 + (26 - y) * 0.02), y, z0 * (1 + (26 - y) * 0.02), ORO_L[0] if (y + k) % 4 else BLANCO_L[0])
    return m




# ============================================================================= FUEGO A · Dragón de Magma
def dragon_magma():
    global ESC
    ESC = 1.3
    m = ModeloEscalado()
    rnd = random.Random(2)

    def escama(x, y, z):
        f = math.sin(x * 0.5 + y * 0.3) + math.sin(z * 0.45 - y * 0.35) + math.sin((x - z) * 0.33)
        if abs(f) < 0.18:
            return degradado(FUEGO_C, 0.2 + abs(f) * 3)             # grietas de lava entre las escamas
        return OBSID[int(h(x // 2, y // 2, z // 2) * 2.99)]

    def vientre(x, y, z):
        return FUEGO_C[2] if round(z) % 3 else FUEGO_C[3]

    _suelo_lava(m, rnd, 36, 2)
    sello(m, 32, FUEGO_C[4], FUEGO_C[2], 5, cz=2)
    parte(m, "cuerpo")
    # cuerpo y patas
    bola(m, 0, 26, -2, 11, 10, 17, escama)
    bola(m, 0, 21, 0, 8, 4, 13, vientre)
    for sx, zz in ((-1, 10), (1, 10), (-1, -13), (1, -13)):
        tubo(m, [(sx * 9, 24, zz), (sx * 12, 13, zz + 3), (sx * 12, 3, zz + 4)], [5, 4, 3.8], escama)
        bola(m, sx * 12, 2, zz + 6, 4.6, 2.2, 5.4, OBSID[1])
        for g in (-2.4, 0, 2.4):
            tubo(m, [(sx * 12 + g, 2.5, zz + 10), (sx * 12 + g, 0.5, zz + 13)], [1, 0.4], FUEGO_C[1])
    parte(m, "cabeza")
    # cuello alzado
    cuello = curva((0, 32, 12), (0, 46, 16), (0, 54, 26), 14)
    for k, p in enumerate(cuello):
        bola(m, *p, 6 - k * 0.2, 6 - k * 0.2, 6 - k * 0.2, escama)
        if k % 2 == 0:
            cono(m, (p[0], p[1] + 5, p[2] - 2), (p[0], p[1] + 10, p[2] - 5), 1.4, lambda x, y, z: FUEGO_C[1] if y > p[1] + 8 else OBSID[3])
    # cabeza con fauces abiertas, cuernos y aliento de fuego
    HY, HZ = 56, 30
    bola(m, 0, HY, HZ, 6.5, 5.5, 7, escama)
    tubo(m, [(0, HY, HZ + 4), (0, HY - 1, HZ + 14)], [4.6, 3], escama)
    tubo(m, [(0, HY - 5, HZ + 3), (0, HY - 9, HZ + 12)], [3.4, 2.2], OBSID[1])
    tubo(m, [(0, HY - 3, HZ + 4), (0, HY - 5, HZ + 11)], [2.4, 1.4], FUEGO_C[1])
    for z in range(int(HZ + 6), int(HZ + 14), 2):
        for sx in (-1, 1):
            m.put(sx * 2.4, HY - 3 - (z - HZ) * 0.08, z, (250, 244, 230))
            m.put(sx * 1.8, HY - 7 - (z - HZ) * 0.3, z, (250, 244, 230))
    for sx in (-1, 1):
        m.box(sx * 3.5 - (2 if sx < 0 else 0), HY + 1.5, HZ + 6, 2.5, 1.5, 1, FUEGO_C[0])
        cono(m, (sx * 3, HY + 3.5, HZ + 6), (sx * 7, HY + 5, HZ + 1), 1.2, OBSID[3])
        cuerno = curva((sx * 4, HY + 4, HZ - 2), (sx * 10, HY + 8, HZ - 12), (sx * 8, HY + 16, HZ - 22), 14)
        tubo(m, cuerno, [2.2 - k * 0.14 for k in range(len(cuerno))], lambda x, y, z: FUEGO_C[2] if h(x, y, z, 5) > 0.8 else OBSID[0])
        cuerno2 = curva((sx * 5, HY + 1, HZ - 3), (sx * 11, HY, HZ - 9), (sx * 13, HY + 4, HZ - 16), 10)
        tubo(m, cuerno2, [1.4 - k * 0.1 for k in range(len(cuerno2))], OBSID[2])
    parte(m, "aliento")
    aliento = curva((0, HY - 4, HZ + 15), (0, HY - 8, HZ + 26), (0, HY - 20, HZ + 36), 16)
    for k, p in enumerate(aliento):
        r = 1.2 + k * 0.42
        bola(m, *p, r, r * 0.85, r, lambda x, y, z, k=k: degradado(FUEGO_C, k / 30 + h(x, y, z) * 0.2), solo_si=lambda x, y, z, k=k: h(x, y, z, 7) > k / 22)
    # alas de membrana encendida, levantadas
    for sx in (-1, 1):
        parte(m, "ala_i" if sx < 0 else "ala_d")
        hombro, codo, muneca = (sx * 8, 34, 4), (sx * 20, 50, 0), (sx * 30, 64, -4)
        tubo(m, [hombro, codo, muneca], [2.6, 2.2, 1.8], escama)
        cono(m, muneca, (muneca[0] + sx * 2, muneca[1] + 6, muneca[2]), 1.2, OBSID[3])
        dedos = [(sx * 54, 70, -10), (sx * 56, 50, -10), (sx * 48, 30, -8), (sx * 32, 18, -4)]
        for d in dedos:
            tubo(m, [muneca, d], [1.2, 0.6], OBSID[0])

        def membrana(x, y, z, mu=muneca):
            dd = math.dist((x, y), (mu[0], mu[1]))
            ang = math.atan2(y - mu[1], x - mu[0])
            if abs(math.sin(ang * 7)) < 0.06:
                return FUEGO_C[1]                                    # venas de fuego
            return degradado([FUEGO_C[3], FUEGO_C[4], FUEGO_C[5], (60, 12, 14)], dd / 32)

        bordes = [codo] + dedos + [(sx * 10, 22, 0)]
        for a, b in zip(bordes, bordes[1:]):
            medio = tuple(a[k] * 0.5 + b[k] * 0.5 + (muneca[k] - (a[k] * 0.5 + b[k] * 0.5)) * 0.2 for k in range(3))
            triangulo(m, muneca, a, medio, membrana, 2)
            triangulo(m, muneca, medio, b, membrana, 2)
        triangulo(m, hombro, codo, muneca, membrana, 2)
    parte(m, "cola")
    # cola larga con púas y llama al final
    cola = curva((0, 24, -18), (0, 18, -40), (14, 22, -52), 18)
    for k, p in enumerate(cola):
        r = 4.6 - k * 0.22
        bola(m, *p, r, r, r, escama)
        if k % 3 == 0:
            cono(m, (p[0], p[1] + r - 0.5, p[2]), (p[0], p[1] + r + 3.5, p[2] - 1), 1, FUEGO_C[2])
    _llama(m, cola[-1], (cola[-1][0] + 4, cola[-1][1] + 14, cola[-1][2] - 2), 3.4)
    girar(m, -28)
    return m


# ============================================================================= FUEGO B · Kitsune de las Nueve Llamas
def kitsune_llamas():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(6)
    PELO = [(255, 250, 238), (248, 238, 220), (236, 222, 200)]
    ROJO = (214, 40, 46)

    def pelo(x, y, z):
        return PELO[int(h(x, y, z) * 2.9)]

    sello(m, 28, FUEGO_C[4], FUEGO_C[1], 9, salto=4)
    parte(m, "colas")
    # nueve colas en abanico detrás, de blanco a llama
    for i in range(9):
        a = math.radians(-80 + i * 20)
        base = (0, 20, -12)
        medio = (math.sin(a) * 16, 30 + math.cos(a) * 10, -24)
        punta = (math.sin(a) * 30, 44 + math.cos(a) * 22, -26 - abs(math.sin(a)) * 4)
        pts = curva(base, medio, punta, 16)
        for k, p in enumerate(pts):
            t = k / 15
            r = 3 + math.sin(math.pi * min(1, t * 1.2)) * 3.2
            bola(m, *p, r, r, r, lambda x, y, z, t=t: degradado([PELO[0], PELO[1], FUEGO_C[1], FUEGO_C[2], FUEGO_C[3]], max(0, t - 0.35) * 1.5 + h(x, y, z) * 0.1))
        _llama(m, pts[-1], (punta[0] * 1.15, punta[1] + 9, punta[2] - 2), 3)
    parte(m, "cuerpo")
    # cuerpo sentado, elegante
    bola(m, 0, 20, -6, 9, 9, 11, pelo)
    bola(m, 0, 28, 4, 8, 11, 7, pelo)
    bola(m, 0, 30, 9, 5.5, 7, 3, PELO[0])                                   # pecho blanco
    for sx in (-1, 1):
        tubo(m, [(sx * 4, 24, 8), (sx * 4.5, 12, 11), (sx * 4.5, 2, 12)], [2.6, 2.2, 2.2], pelo)
        m.box(sx * 4.5 - 1, 6, 13, 2, 3, 1, ROJO)                           # marcas rojas en las patas
        bola(m, sx * 4.5, 1.5, 14, 2.6, 1.5, 3, PELO[1])
        bola(m, sx * 8, 12, -8, 5, 7, 7, pelo)                              # ancas
    # collar de cuerda sagrada con borlas
    for k in range(50):
        a = math.tau * k / 50
        m.put(math.cos(a) * 6.5, 36 + math.sin(a) * 1.5, 5 + math.sin(a) * 4.5, ROJO if k % 2 else (240, 200, 90))
    for sx in (-1, 0, 1):
        tubo(m, [(sx * 3, 35, 10), (sx * 3, 31, 11)], [0.7, 0.9], (240, 200, 90))
    parte(m, "cabeza")
    # cabeza de zorro
    HY, HZ = 44, 8
    bola(m, 0, HY, HZ, 6.5, 6, 6, pelo)
    tubo(m, [(0, HY - 1, HZ + 4), (0, HY - 2.5, HZ + 12)], [3.6, 1.6], pelo)
    m.box(-1, HY - 2, HZ + 12, 2, 2, 1, (30, 20, 24))                       # nariz
    for sx in (-1, 1):
        oreja = [(sx * 3.5, HY + 4, HZ), (sx * 6, HY + 12, HZ - 1), (sx * 7, HY + 17, HZ - 2)]
        tubo(m, oreja, [2.8, 1.8, 0.6], pelo)
        tubo(m, [(sx * 3.8, HY + 5, HZ + 1.5), (sx * 6, HY + 12, HZ + 0.5)], [1.4, 0.6], ROJO)
        x = 2.4 if sx > 0 else -4.4
        m.box(x, HY + 1, HZ + 5.5, 2, 1, 1, FUEGO_C[1])                     # ojos rasgados dorados
        m.box(x + (2 if sx > 0 else -1), HY + 2, HZ + 5, 1, 1, 1, ROJO)     # delineado rojo
        tubo(m, [(sx * 2, HY - 1, HZ + 6), (sx * 5, HY - 3, HZ + 4)], [0.5, 0.4], ROJO)   # marcas en las mejillas
    tubo(m, [(0, HY + 4, HZ + 5), (0, HY + 7, HZ + 3)], [0.6, 0.5], ROJO)  # marca en la frente
    parte(m, "fuegos")
    # fuegos fatuos (kitsunebi) flotando alrededor
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        c = (math.cos(a) * 24, 20 + (i % 3) * 9, math.sin(a) * 20)
        bola(m, *c, 2, 2.4, 2, lambda x, y, z, c=c: degradado([(255, 255, 250), (200, 240, 255), (120, 200, 255)], math.dist((x, y, z), c) / 2.4))
        _llama(m, (c[0], c[1] + 1.5, c[2]), (c[0], c[1] + 6, c[2]), 1.2)
    girar(m, -30)
    return m


# ============================================================================= FUEGO C · Fénix del Alba Roja
def fenix_real():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(10)
    CALIDO = [(255, 252, 230), (255, 230, 120), (255, 170, 50), (236, 80, 34), (170, 26, 30)]

    sello(m, 26, FUEGO_C[4], FUEGO_C[1], 5)
    parte(m, "llamas")
    for k in range(48):                                               # corona de llamitas en el suelo
        a = math.tau * k / 48
        _llama(m, (math.cos(a) * 20, 0, math.sin(a) * 20), (math.cos(a) * 20.5, 3 + (k % 3) * 1.5, math.sin(a) * 20.5), 0.9)
    parte(m, "cuerpo")
    # cuerpo esbelto y cuello en S
    bola(m, 0, 34, 0, 8, 11, 8, lambda x, y, z: degradado(CALIDO, 0.1 + (40 - y) / 34))
    cuello = curva((0, 40, 2), (0, 50, -2), (0, 56, 6), 12)
    tubo(m, cuello, [5.2 - k * 0.15 for k in range(len(cuello))], lambda x, y, z: degradado(CALIDO, 0.1 + h(x, y, z) * 0.2))
    parte(m, "cabeza")
    HY, HZ = 58, 9
    bola(m, 0, HY, HZ, 5.5, 5, 6, CALIDO[1])
    tubo(m, [(0, HY - 0.5, HZ + 4), (0, HY - 1.5, HZ + 8), (0, HY - 3, HZ + 9)], [1.6, 1, 0.5], (90, 40, 30))
    for sx in (-1, 1):
        m.box(sx * 2.5 - (1 if sx < 0 else 0), HY + 1, HZ + 3.5, 1.5, 1, 1, (255, 255, 255))
        m.box(sx * 3.5 - (1 if sx < 0 else 0), HY + 1, HZ + 3, 1, 1, 1, CALIDO[4])
    # cresta larga que cae hacia atrás como cabellera de fuego
    for i in range(7):
        a = (i - 3) * 0.2
        pts = curva((math.sin(a) * 2, HY + 3, HZ - 1), (math.sin(a) * 6, HY + 12, HZ - 10), (math.sin(a) * 8, HY + 8, HZ - 22 - abs(i - 3) * 2), 12)
        tubo(m, pts, [1.2 - k * 0.06 for k in range(len(pts))], lambda x, y, z: degradado(CALIDO, 0.4 + h(x, y, z) * 0.4))
    # alas grandes y elegantes: plumas que van de blanco ardiente en la raíz a rojo en la punta
    for sx in (-1, 1):
        parte(m, "ala_i" if sx < 0 else "ala_d")
        brazo = [(sx * 5, 38, 0), (sx * 16, 50, -2), (sx * 28, 62, -5), (sx * 38, 74, -8)]
        tubo(m, brazo, [2.4, 2, 1.6, 1.2], CALIDO[1])
        for i in range(26):
            t = i / 25
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 16 + t * 18
            ang = math.radians(-95 + t * 75)
            punta = (base[0] + sx * abs(math.cos(ang)) * largo * 0.6, base[1] + math.sin(ang) * largo, base[2] - 3 - t * 3)
            tubo(m, [base, punta], [1.5 - t * 0.3, 0.5],
                 lambda x, y, z, b=base, p=punta: degradado(CALIDO, 0.05 + math.dist((x, y, z), b) / max(1, math.dist(b, p))))
    parte(m, "cola")
    # cola: cinco plumas larguísimas que caen y se enroscan, con un ojo de fuego al final
    for i in range(5):
        dx = (i - 2) * 6
        pts = curva((dx * 0.2, 28, -4), (dx * 1.6, 6, 0), (dx * 2.6, 2, 14), 18)
        tubo(m, pts, [1.4 - k * 0.04 for k in range(len(pts))], lambda x, y, z: degradado(CALIDO, 0.3 + h(x, y, z) * 0.3))
        c = pts[-1]
        bola(m, *c, 2.6, 3.4, 1.4, lambda x, y, z, c=c: (255, 255, 240) if math.dist((x, y), (c[0], c[1])) < 1 else (CALIDO[2] if math.dist((x, y), (c[0], c[1])) < 2 else CALIDO[4]))
    parte(m, "polvo")
    for i in range(40):
        m.put(rnd.uniform(-40, 40), rnd.uniform(4, 90), rnd.uniform(-44, 20), CALIDO[rnd.randint(0, 3)])
    girar(m, -25)
    return m




def _charco_sombra(m, rnd, r):
    """Charco de sombra líquida con ondas violetas."""
    with en_parte(m, "suelo"):
        return __charco_sombra_(m, rnd, r)


def __charco_sombra_(m, rnd, r):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.dist((x, z), (0, 0))
            if d < r:
                onda = abs(math.sin(d * 0.55)) < 0.12
                m.put(x, 0, z, VACIO[3] if onda else (NEGRO_V[3] if h(x, 0, z) > 0.3 else NEGRO_V[1]))
    for i in range(16):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(4, r)
        cono(m, (math.cos(a) * rr, 0, math.sin(a) * rr), (math.cos(a) * rr, rnd.uniform(3, 7), math.sin(a) * rr), 0.9, NEGRO_V[0])


# ============================================================================= OSCURIDAD A · Nekomata del Eclipse
def nekomata_eclipse():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(7)
    PELO = [(30, 24, 40), (22, 18, 30), (44, 34, 60)]

    def pelo(x, y, z):
        if h(x, y, z, 2) > 0.95:
            return VACIO[3]                                          # brillos violetas en el pelaje
        return PELO[int(h(x, y // 2, z) * 2.9)]

    sello(m, 28, VACIO[3], VACIO[1], 5)
    # luna creciente enorme detrás
    for y in range(20, 92):
        for x in range(-36, 37):
            d1 = math.dist((x, y), (0, 56))
            d2 = math.dist((x, y), (10, 62))
            if d1 < 32 and d2 > 27:
                m.put(x, y, -26, (236, 226, 255) if d1 < 30 else (190, 160, 240))
    # cuerpo sentado
    bola(m, 0, 18, -4, 11, 11, 12, pelo)
    bola(m, 0, 28, 3, 9, 12, 8, pelo)
    for sx in (-1, 1):
        tubo(m, [(sx * 5, 24, 8), (sx * 5.5, 12, 11), (sx * 5.5, 2, 12)], [3.2, 2.8, 2.8], pelo)
        bola(m, sx * 5.5, 1.5, 14, 3.2, 1.6, 3.4, PELO[1])
        for g in (-1.5, 0, 1.5):
            m.put(sx * 5.5 + g, 1, 17, (240, 230, 250))
        bola(m, sx * 9, 12, -6, 6, 8, 8, pelo)
    # collar con cascabel
    for k in range(56):
        a = math.tau * k / 56
        m.put(math.cos(a) * 7.5, 36 + math.sin(a) * 1.5, 4 + math.sin(a) * 5.5, (130, 30, 60))
    bola(m, 0, 33, 10, 2, 2, 2, (200, 196, 214))
    m.put(0, 32, 12, VACIO[1])
    # cabeza grande con ojos de eclipse y sonrisa de colmillos
    HY, HZ = 46, 6
    bola(m, 0, HY, HZ, 9, 8, 8, pelo)
    bola(m, 0, HY - 3, HZ + 6, 4, 3, 3, PELO[2])
    m.box(-1, HY - 2, HZ + 9, 2, 1, 1, (200, 120, 170))
    for sx in (-1, 1):
        cx = sx * 4.2
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    col = (255, 236, 110) if abs(dx) > 0 or abs(dy) == 2 else (20, 8, 24)   # pupila rasgada vertical
                    if dx * dx + dy * dy >= 4:
                        col = VACIO[1]
                    m.put(cx + dx, HY + 1 + dy, HZ + 7.5, col)
        oreja = [(sx * 5, HY + 6, HZ), (sx * 8, HY + 14, HZ - 1), (sx * 9, HY + 18, HZ - 2)]
        tubo(m, oreja, [3.4, 2.2, 0.6], pelo)
        tubo(m, [(sx * 5.4, HY + 7, HZ + 2), (sx * 8, HY + 13, HZ + 1)], [1.6, 0.6], (120, 50, 110))
        m.put(sx * 8.6, HY + 15, HZ - 1, (0, 0, 0))                    # muesca en la oreja
        for k in range(2):                                            # bigotes
            for t in range(9):
                m.put(sx * (5 + t), HY - 3 + k * 1.5 + t * 0.15 * (k * 2 - 1), HZ + 8.5, (210, 200, 230))
    for x in range(-5, 6):                                             # sonrisa ancha
        y = HY - 5 + abs(x) * 0.35
        m.put(x, y, HZ + 8, VACIO[1])
        if x in (-4, -2, 2, 4):
            m.put(x, y - 1, HZ + 8, (250, 244, 255))
    # dos colas que suben y terminan en fuego fatuo violeta
    for sx in (-1, 1):
        cola = curva((sx * 4, 10, -14), (sx * 24, 30, -18), (sx * 14, 66, -12), 22)
        tubo(m, cola, [3 - k * 0.08 for k in range(len(cola))], pelo)
        c = cola[-1]
        bola(m, *c, 3.2, 3.6, 3.2, lambda x, y, z, c=c: degradado(VACIO, math.dist((x, y, z), c) / 3.6))
        cono(m, (c[0], c[1] + 2, c[2]), (c[0] + sx * 2, c[1] + 11, c[2]), 2.4, lambda x, y, z, c=c: degradado(VACIO, (y - c[1]) / 12))
    for i in range(6):                                                 # fuegos fatuos flotando
        a = math.tau * i / 6 + 0.5
        c = (math.cos(a) * 24, 14 + (i % 3) * 10, math.sin(a) * 20)
        bola(m, *c, 1.6, 2, 1.6, VACIO[1])
        cono(m, (c[0], c[1] + 1.5, c[2]), (c[0], c[1] + 5, c[2]), 1, VACIO[0])
    girar(m, -28)
    return m


# ============================================================================= OSCURIDAD B · Hidra de Sombra
def hidra_sombra():
    global ESC
    ESC = 1.75
    m = ModeloEscalado()
    rnd = random.Random(19)

    def escama(x, y, z):
        if round(y) % 4 == 0 and h(x, 0, z) > 0.5:
            return VACIO[3]
        return NEGRO_V[int(h(x // 2, y // 2, z // 2) * 2.99)]

    _charco_sombra(m, rnd, 32)
    sello(m, 34, VACIO[3], VACIO[1], 7, salto=3)
    parte(m, "cuerpo")
    bola(m, 0, 8, -6, 16, 11, 14, escama)                              # cuerpo que asoma del charco
    for z in range(-18, 8, 3):                                         # púas del lomo
        cono(m, (0, 17, z), (0, 25 + (z % 2) * 2, z - 2), 1.6, VACIO[2])
    for sx in (-1, 1):                                                 # garras delanteras saliendo de la sombra
        tubo(m, [(sx * 12, 8, 6), (sx * 16, 4, 12), (sx * 16, 0, 16)], [3, 2.4, 2], escama)
        for g in (-1.5, 0, 1.5):
            cono(m, (sx * 16 + g, 0.5, 17), (sx * 16 + g, 0, 21), 0.8, (220, 210, 236))
    cabezas = [(-30, 36, 4), (-20, 50, 10), (-10, 60, 15), (0, 70, 18), (10, 60, 15), (20, 50, 10), (30, 36, 4)]
    for i, (hx, hy, hz) in enumerate(cabezas):
        parte(m, "cuello_%d" % i)
        central = i == 3
        cuello = curva((hx * 0.3, 10, -2), (hx * 1.1, hy * 0.5, hz - 14), (hx, hy, hz - 4), 18)
        for k, p in enumerate(cuello):
            r = (4.6 if central else 3.8) - k * 0.1
            bola(m, *p, r, r, r, escama)
            if k % 3 == 0:
                cono(m, (p[0], p[1] + r - 0.5, p[2] - 1), (p[0], p[1] + r + 3, p[2] - 3), 0.9, VACIO[2])
        s = 1.3 if central else 1.0
        cabeza = lambda x, y, z: (66, 46, 94) if h(x, y, z) > 0.45 else (50, 34, 72)
        bola(m, hx, hy, hz, 4.6 * s, 3.8 * s, 5 * s, cabeza)
        tubo(m, [(hx, hy - 0.5 * s, hz + 3 * s), (hx, hy - 1 * s, hz + 10 * s)], [3.2 * s, 2 * s], cabeza)
        tubo(m, [(hx, hy - 4 * s, hz + 2 * s), (hx, hy - 8 * s, hz + 8 * s)], [2.4 * s, 1.4 * s], NEGRO_V[1])
        tubo(m, [(hx, hy - 2.5 * s, hz + 3 * s), (hx, hy - 4.5 * s, hz + 8 * s)], [1.6 * s, 1], VACIO[1])
        for sx in (-1, 1):
            m.box(hx + sx * 2.5 * s - (2.5 if sx < 0 else 0), hy + 0.8 * s, hz + 4.5 * s, 2.5 * s, 2 * s, 1, VACIO[1])
            m.box(hx + sx * 2.5 * s - (1.5 if sx < 0 else 0), hy + 1.2 * s, hz + 5 * s, 1.2, 1.2, 1, VACIO[0])
            for k in range(3):                                        # gola de púas a los lados de la cabeza
                cono(m, (hx + sx * 3.5 * s, hy - k * 1.5, hz - 1), (hx + sx * 9 * s, hy + 2 - k * 3, hz - 5), 0.8, VACIO[2])
            for z in range(int(hz + 4 * s), int(hz + 10 * s), 2):
                m.put(hx + sx * 1.6 * s, hy - 2.4 * s, z, (240, 232, 250))
            cuerno = curva((hx + sx * 3 * s, hy + 3 * s, hz - 1), (hx + sx * 7 * s, hy + 7 * s, hz - 6), (hx + sx * 6 * s, hy + 12 * s, hz - 12), 10)
            tubo(m, cuerno, [1.2 * s - k * 0.08 for k in range(len(cuerno))], (190, 170, 220))
        if central:                                                    # corona sobre la cabeza central
            for k in range(5):
                a = math.pi * (0.15 + 0.7 * k / 4)
                cono(m, (hx + math.cos(a) * 5, hy + 5, hz - 2), (hx + math.cos(a) * 6, hy + 12 + (k == 2) * 4, hz - 4), 1.1, VACIO[1])
        for k in range(4):                                             # gotas de sombra que caen de las fauces
            m.put(hx, hy - 10 * s - k * 4, hz + 9 * s, VACIO[2] if k % 2 else NEGRO_V[0])
    # --- la espalda también asusta: dos colas con púas que salen del charco y una cresta de runas encendidas
    parte(m, "cola")
    for sx in (-1, 1):
        cola = curva((sx * 7, 5, -16), (sx * 20, 10, -36), (sx * 12, 34, -46), 20)
        tubo(m, cola, [5.2 - k * 0.22 for k in range(len(cola))], escama)
        for k in range(2, len(cola) - 1, 2):
            p = cola[k]
            r = 5.2 - k * 0.22
            cono(m, (p[0], p[1] + r * 0.7, p[2]), (p[0] + sx * 1.5, p[1] + r + 4.5, p[2] - 2), 1.3, VACIO[2], 0.3)
        f = cola[-1]
        cono(m, f, (f[0] - sx * 2, f[1] + 10, f[2] - 4), 2.6, lambda x, y, z, f=f: degradado(VACIO, (y - f[1]) / 11), 0.3)
    parte(m, "cuerpo")
    for z in range(-20, 8, 2):                                         # grieta de luz a lo largo del lomo
        for sx in (-1, 1):
            m.put(sx * 3 + h(z, 0, 0) * 2 - 1, 17.5 - abs(z + 6) * 0.08, z, VACIO[1])
    for k in range(6):                                                 # runas en los flancos de atrás
        a = math.radians(120 + k * 24)
        c = (math.cos(a) * 15.5, 10 + (k % 2) * 3, -6 + math.sin(a) * 13.5)
        bola(m, *c, 1.2, 1.6, 1.2, VACIO[0] if k % 2 else VACIO[1])
    girar(m, -30)                                                # el abanico de cabezas de frente
    return m


# ============================================================================= OSCURIDAD C · La Dama del Velo
def dama_velo():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(23)
    VELO = [(236, 228, 250), (200, 186, 236), (150, 120, 210), (90, 60, 150), (40, 24, 70)]
    PELO = (16, 10, 22)

    sello(m, 26, VACIO[3], VACIO[1], 5)
    # vestido-velo flotante que se deshace en jirones hacia abajo
    for y in range(8, 52):
        t = (52 - y) / 44
        r = 4 + t * 13
        n = int(r * 7) + 8
        for k in range(n):
            ang = math.tau * k / n
            if y < 18 and h(k, 0, 0, 3) < (18 - y) / 10:
                continue
            for g in range(2):
                m.put(math.cos(ang) * (r - g), y + math.sin(ang * 5 + y * 0.3) * 0.8, math.sin(ang) * (r - g) * 0.9,
                      degradado(VELO, t * 0.9 + h(k, y, g) * 0.15))
    for i in range(14):                                                # jirones que se vuelven humo
        a = math.tau * i / 14
        p0 = (math.cos(a) * 16, 10, math.sin(a) * 14)
        tubo(m, [p0, (p0[0] * 1.2, 4, p0[2] * 1.2), (p0[0] * 1.4 + rnd.uniform(-3, 3), 0.5, p0[2] * 1.4)], [1.2, 0.9, 0.5], VELO[3])
    # torso y brazos abiertos con dedos largos
    bola(m, 0, 54, 0, 5, 6, 4, VELO[0])
    for sx in (-1, 1):
        brazo = [(sx * 4, 57, 0), (sx * 13, 60, 4), (sx * 22, 64, 6)]
        tubo(m, brazo, [1.8, 1.4, 1.1], VELO[1])
        manga = curva((sx * 5, 57, 0), (sx * 14, 52, 2), (sx * 20, 46, 4), 10)    # mangas que cuelgan
        for k, p in enumerate(manga):
            bola(m, *p, 1 + k * 0.25, 2 + k * 0.4, 1 + k * 0.2, VELO[2])
        for g in range(4):
            tubo(m, [brazo[-1], (sx * (26 + g * 0.5), 66 + g * 1.6 - 1, 7 + g * 0.6), (sx * (29 + g * 0.6), 64 + g * 2, 8)], [0.5, 0.4, 0.3], (230, 224, 240))
        for k in range(5):                                             # cadena rota colgando de la muñeca
            m.put(sx * 22, 62 - k * 1.6, 6, (150, 140, 170) if k % 2 else (110, 100, 130))
    # cabeza pálida, cabello negro larguísimo que cae y cubre media cara
    HY = 66
    bola(m, 0, HY, 1, 4.5, 5.5, 4.5, (244, 240, 250))
    for sx in (-1, 1):
        m.box(sx * 1.8 - (1 if sx < 0 else 0), HY + 1, 5, 1.2, 2, 1, (20, 10, 30))         # cuencas oscuras
        m.put(sx * 1.8 - (0.5 if sx < 0 else -0.2), HY + 1.6, 5.6, VACIO[0])             # brillo en el fondo de los ojos
    m.box(-1, HY - 3, 5, 2, 1, 1, (60, 30, 70))
    for i in range(16):                                                # mechones
        a = math.pi * (-0.1 + 1.2 * i / 15)
        base = (math.cos(a) * 4.5, HY + 3 + math.sin(a) * 2, -1 + math.sin(a) * 2)
        pts = curva(base, (base[0] * 1.6, HY - 6, base[2] - 3), (base[0] * 2.2 + rnd.uniform(-2, 2), HY - 24 - rnd.uniform(0, 8), base[2] - 4), 12)
        tubo(m, pts, [1.2] * len(pts), PELO)
    for x in (-3, -2, 1):                                              # mechones delante de la cara
        tubo(m, [(x, HY + 4, 4.6), (x - 0.5, HY - 2, 5.2), (x - 1, HY - 10, 5)], [0.6, 0.6, 0.5], PELO)
    for k in range(9):                                                 # corona de espinas negras
        a = math.tau * k / 9
        cono(m, (math.cos(a) * 4.6, HY + 5, 1 + math.sin(a) * 4.6), (math.cos(a) * 6.5, HY + 10 + (k % 2) * 2, 1 + math.sin(a) * 6.5), 0.7, (30, 20, 40))
    # velas flotando alrededor con llama violeta
    for i in range(7):
        a = math.tau * i / 7 + 0.2
        c = (math.cos(a) * 26, 20 + (i % 3) * 12, math.sin(a) * 22)
        m.box(c[0] - 1, c[1], c[2] - 1, 2, 5, 2, (230, 224, 210))
        cono(m, (c[0], c[1] + 5, c[2]), (c[0], c[1] + 9, c[2]), 1, lambda x, y, z: degradado(VACIO, (y - c[1] - 5) / 4))
    girar(m, -20)
    return m




# ============================================================================= OSCURIDAD C · Búho del Vacío
def buho_vacio():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(29)
    PLUMA = [(44, 32, 62), (32, 22, 48), (60, 44, 84), (22, 14, 34)]
    MADERA = [(46, 36, 40), (34, 26, 30)]

    def plumaje(x, y, z):
        if (round(y) + abs(round(x))) % 5 == 0 and h(x, y, z) > 0.55:
            return VACIO[3]                                          # escamas de pluma con borde violeta
        return PLUMA[int(h(x, y // 2, z) * 2.9)]

    sello(m, 26, VACIO[3], VACIO[1], 6, salto=2)
    # árbol muerto retorcido donde se posa
    tronco = curva((0, 0, -4), (-4, 12, -2), (0, 20, 0), 12)
    tubo(m, tronco, [4 - k * 0.1 for k in range(len(tronco))], lambda x, y, z: MADERA[int(h(x, y, z) * 1.99)])
    for sx in (-1, 1):
        rama = curva((0, 19, 0), (sx * 10, 22, 2), (sx * 18, 18, 4), 10)
        tubo(m, rama, [2.2 - k * 0.12 for k in range(len(rama))], MADERA[0])
        tubo(m, [rama[-1], (sx * 22, 24, 3)], [0.8, 0.4], MADERA[1])
    for i in range(5):                                                # raíces
        a = math.tau * i / 5
        tubo(m, [(0, 1, -4), (math.cos(a) * 10, 0, -4 + math.sin(a) * 9)], [2, 0.8], MADERA[1])
    # garras sobre la rama
    for sx in (-1, 1):
        for g in (-1.5, 0, 1.5):
            tubo(m, [(sx * 4 + g, 22, 2), (sx * 4 + g, 20, 5)], [0.8, 0.5], (200, 190, 214))
    # cuerpo redondo con pecho de plumas escamadas
    bola(m, 0, 33, 0, 10, 12, 9, plumaje)
    bola(m, 0, 32, 6, 7, 9, 4, lambda x, y, z: (40, 28, 56) if round(y) % 3 == 0 else (66, 48, 92))
    # cabeza ancha con disco facial y ojos enormes
    HY, HZ = 48, 4
    bola(m, 0, HY, HZ, 10, 8, 8, plumaje)
    for sx in (-1, 1):
        c = (sx * 4.6, HY + 0.5, HZ + 6.5)
        bola(m, c[0], c[1], c[2] - 0.5, 4.6, 4.6, 1.4, (70, 54, 96))            # disco facial
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                d = dx * dx + dy * dy
                if d <= 10:
                    col = VACIO[1] if d > 6 else (VACIO[0] if d > 2 else (10, 4, 16))
                    if d <= 2 and dx == -1 and dy == 1:
                        col = (255, 255, 255)                               # brillo en la pupila
                    m.put(c[0] + dx, c[1] + dy, c[2] + 1, col)
        cono(m, (sx * 6, HY + 6, HZ), (sx * 10, HY + 15, HZ - 3), 2.2, plumaje)  # penachos como cuernos
        cono(m, (sx * 1.5, HY + 3.5, HZ + 7.5), (sx * 9, HY + 7, HZ + 6), 1.2, PLUMA[3])   # ceja fruncida
    tubo(m, [(0, HY - 1, HZ + 8), (0, HY - 4, HZ + 9.5)], [1.3, 0.6], (200, 190, 214))  # pico ganchudo
    # alas abiertas: plumas que se deshacen en humo y estrellas en las puntas
    for sx in (-1, 1):
        brazo = [(sx * 8, 40, 0), (sx * 18, 54, -2), (sx * 28, 68, -5), (sx * 36, 82, -8)]
        tubo(m, brazo, [3, 2.6, 2, 1.4], plumaje)
        for i in range(22):
            t = i / 21
            seg = min(2, int(t * 3)); u = t * 3 - seg
            a0, a1 = brazo[seg], brazo[seg + 1]
            base = tuple(a0[j] + (a1[j] - a0[j]) * u for j in range(3))
            largo = 14 + t * 14
            ang = math.radians(-100 + t * 60)
            punta = (base[0] + sx * abs(math.cos(ang)) * largo * 0.5, base[1] + math.sin(ang) * largo, base[2] - 2 - t * 2)
            medio = tuple(base[j] + (punta[j] - base[j]) * 0.6 for j in range(3))
            tubo(m, [base, medio], [1.6 - t * 0.3, 1.1], plumaje)
            for k in range(4):                                         # la punta se vuelve humo y estrellas
                q = tuple(medio[j] + (punta[j] - medio[j]) * (k / 3) for j in range(3))
                if h(round(q[0]), round(q[1]), i, 3) > 0.25:
                    m.put(*q, VACIO[2] if k < 2 else (VACIO[0] if k == 3 else NEGRO_V[2]))
    # cola corta
    for i in range(5):
        tubo(m, [(0, 26, -6), ((i - 2) * 2.5, 18, -12)], [1.4, 0.8], plumaje)
    # polillas pálidas revoloteando y estrellas
    for i in range(6):
        c = (rnd.uniform(-30, 30), rnd.uniform(20, 70), rnd.uniform(-20, 24))
        for sx in (-1, 1):
            m.box(c[0] + (0 if sx > 0 else -2), c[1], c[2], 2, 2, 1, (214, 200, 236))
    girar(m, -30)
    return m




# ============================================================================= OSCURIDAD A · Ciervo Cráneo del Vacío
def ciervo_craneo():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(31)
    PELO = [(28, 20, 36), (20, 14, 28), (40, 28, 54)]
    HUESO = [(236, 230, 240), (212, 204, 222), (180, 170, 194)]
    ASTA = [(40, 30, 44), (30, 22, 34)]

    def pelo(x, y, z):
        if h(x, y, z, 2) > 0.94:
            return VACIO[3]
        return PELO[int(h(x, y // 2, z) * 2.9)]

    _charco_sombra(m, rnd, 30)
    sello(m, 30, VACIO[3], VACIO[1], 7, salto=3)
    parte(m, "cuerpo")
    # cuerpo de pelo largo y oscuro; las patas se deshacen en humo
    bola(m, 0, 30, -4, 9, 9, 16, pelo)
    bola(m, 0, 33, 10, 9.5, 10, 8, pelo)
    parte(m, "mechones")
    for i in range(24):                                               # mechones largos colgando del lomo y el pecho
        x, z = rnd.uniform(-8, 8), rnd.uniform(-16, 16)
        largo = rnd.uniform(5, 10)
        tubo(m, [(x, 24, z), (x * 1.1, 24 - largo, z)], [1, 0.5], PELO[1])
    parte(m, "cuerpo")
    for sx, zz in ((-1, 11), (1, 11), (-1, -14), (1, -14)):
        pata = [(sx * 6, 26, zz), (sx * 6.5, 14, zz + 1), (sx * 6.5, 4, zz)]
        tubo(m, pata, [3.2, 2.2, 1.8], pelo)
        for k in range(6):                                            # humo donde deberían estar los cascos
            m.put(sx * 6.5 + rnd.uniform(-2.5, 2.5), rnd.uniform(0, 5), zz + rnd.uniform(-2.5, 2.5), VACIO[3] if k % 2 else NEGRO_V[2])
    # costillas que asoman por un costado con luz de alma adentro
    bola(m, 4, 31, 4, 4, 5, 6, lambda x, y, z: degradado(VACIO, 0.2 + h(x, y, z) * 0.3))
    for i in range(5):
        z = -1 + i * 2.5
        tubo(m, [(8.5, 36, z), (10, 31, z + 0.5), (8.5, 26, z + 1)], [0.7] * 3, HUESO[1])
    parte(m, "cabeza")
    # cuello alzado y cráneo de ciervo
    tubo(m, [(0, 38, 14), (0, 46, 20), (0, 52, 22)], [6, 5, 4.5], pelo)
    HY, HZ = 55, 24
    bola(m, 0, HY, HZ, 5.5, 5, 6, HUESO[0])
    tubo(m, [(0, HY - 1, HZ + 4), (0, HY - 3, HZ + 13)], [4.2, 2.2], HUESO[0])       # hueso del hocico
    for sx in (-1, 1):
        bola(m, sx * 3.2, HY + 1, HZ + 4, 1.9, 2.2, 1.4, (8, 4, 14))                # cuencas vacías
        bola(m, sx * 3.4, HY + 1, HZ + 4.8, 0.9, 0.9, 0.9, VACIO[0])                # llama del ojo
        cono(m, (sx * 3.4, HY + 2, HZ + 5), (sx * 4, HY + 8, HZ + 3), 0.7, VACIO[1])
    m.box(-1, HY - 2, HZ + 12, 2, 1, 1, (8, 4, 14))                                  # fosas nasales
    for z in range(int(HZ + 6), int(HZ + 13), 2):
        m.put(-1.5, HY - 5, z, HUESO[1]); m.put(1.5, HY - 5, z, HUESO[1])          # dientes
    for sx in (-1, 1):                                                               # orejas raídas
        cono(m, (sx * 4.5, HY + 3, HZ - 2), (sx * 10, HY + 4, HZ - 4), 1.6, pelo)
    # cornamenta enorme de ramas negras con faroles de alma colgando
    def rama(p, d, largo, r, nivel):
        q = tuple(p[k] + d[k] * largo for k in range(3))
        tubo(m, [p, q], [r, r * 0.7], lambda x, y, z: ASTA[int(h(x, y, z) * 1.99)])
        if nivel == 0:
            cono(m, q, (q[0] + d[0] * 3, q[1] + 3, q[2]), r * 0.6, ASTA[0])
            return
        for k in range(2 if nivel > 1 else 3):
            ab = (k - (0.5 if nivel > 1 else 1)) * 0.55
            nd = (d[0] + ab * (1 if d[0] >= 0 else -1), d[1] + 0.1, d[2] + (k - 1) * 0.35)
            n = math.sqrt(sum(c * c for c in nd))
            rama(q, tuple(c / n for c in nd), largo * 0.75, r * 0.72, nivel - 1)
        if nivel == 1:                                                # farol que cuelga
            f = (q[0], q[1] - 5, q[2])
            tubo(m, [q, f], [0.4, 0.4], (110, 100, 130))
            bola(m, *f, 1.4, 1.9, 1.4, lambda x, y, z, f=f: VACIO[0] if math.dist((x, y, z), f) < 0.9 else VACIO[2])
    for sx in (-1, 1):
        rama((sx * 3.5, HY + 4, HZ - 2), (sx * 0.45, 0.88, -0.15), 10, 1.8, 3)
    # --- espalda: columna de vértebras que asoman con luz de alma entre ellas, y cola de humo con brasa
    parte(m, "cuerpo")
    for i in range(13):
        z = 16 - i * 2.6
        y = 39.5 - abs(z - 2) * 0.12
        bola(m, 0, y, z, 1.6, 1.3, 1.1, HUESO[i % 3])
        cono(m, (0, y + 1, z), (0, y + 4 - (i % 2), z - 1.5), 0.9, HUESO[1], 0.2)
        if i % 2:
            bola(m, 0, y - 0.8, z - 1.3, 0.9, 0.9, 0.9, VACIO[1])
    for sx in (-1, 1):                                                 # grietas de alma en las ancas
        for k in range(5):
            m.put(sx * 8.6, 33 - k * 1.5, -12 - k * 0.8, VACIO[1])
    parte(m, "cola")
    cola = curva((0, 32, -20), (0, 30, -28), (0, 38, -34), 12)
    tubo(m, cola, [2.6 - k * 0.15 for k in range(len(cola))], lambda x, y, z: PELO[int(h(x, y, z) * 2.9)])
    bola(m, *cola[-1], 2, 2.4, 2, lambda x, y, z, c=cola[-1]: VACIO[0] if math.dist((x, y, z), c) < 1.2 else VACIO[2])
    parte(m, "humo")
    # niebla violeta a los pies y almas que suben
    for i in range(20):
        c = (rnd.uniform(-24, 24), rnd.uniform(1, 4), rnd.uniform(-24, 24))
        bola(m, *c, 3, 1, 3, lambda x, y, z: (60, 36, 90) if h(x, y, z) > 0.5 else (44, 26, 66))
    parte(m, "almas")
    for i in range(8):
        c = (rnd.uniform(-26, 26), rnd.uniform(30, 80), rnd.uniform(-22, 22))
        bola(m, *c, 1, 1.4, 1, VACIO[1])
    girar(m, -30)
    return m




# ============================================================================= OSCURIDAD C · Rape del Vacío
def rape_vacio():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(41)
    PIEL = [(36, 24, 48), (26, 16, 36), (50, 34, 66)]
    DIENTE = [(246, 240, 252), (214, 204, 228)]
    MEMB = [(120, 70, 190), (90, 50, 150), (160, 100, 220)]

    def piel(x, y, z):
        if h(x, y, z, 4) > 0.975:
            return VACIO[1]                                           # manchas bioluminiscentes
        return PIEL[int(h(x // 2, y // 2, z // 2) * 2.9)]

    _charco_sombra(m, rnd, 30)
    sello(m, 32, VACIO[3], VACIO[1], 6)
    C = (0, 46, 0)
    # cuerpo enorme y redondo que flota
    bola(m, *C, 15, 13, 17, piel, solo_si=lambda x, y, z: not (z > 4 and abs(x) < 12.5 and C[1] - 12 < y < C[1] + 2))
    # interior de la boca abierta, que brilla
    bola(m, 0, C[1] - 5, 5, 11.5, 7, 7, lambda x, y, z: degradado([VACIO[0], VACIO[1], VACIO[3], (30, 10, 40)], math.dist((x, y), (0, C[1] - 5)) / 11))
    # mandíbula inferior que sobresale
    bola(m, 0, C[1] - 13, 9, 14, 3, 12, piel)
    # colmillos: cortos arriba, largos y torcidos abajo, con huecos entre ellos
    for k in range(9):
        x = -11 + k * 2.75
        zt = 14 + math.cos(x / 12 * 1.3) * 3
        cono(m, (x, C[1] + 1.5, zt), (x, C[1] - 2.5 - h(k, 1, 0) * 2, zt + 0.5), 0.7, DIENTE[0])
        largo = 6 + h(k, 0, 0) * 4 + (2 if k % 3 == 0 else 0)
        cono(m, (x * 1.05, C[1] - 11, zt + 4), (x * 1.15 + rnd.uniform(-1, 1), C[1] - 11 + largo, zt + 6.5), 0.75, DIENTE[1])
    # ojos pequeños y fríos
    for sx in (-1, 1):
        bola(m, sx * 9, C[1] + 6, 11, 1.6, 1.6, 1.2, (240, 236, 200))
        m.put(sx * 9, C[1] + 6, 12.5, (10, 4, 14))
    # el señuelo: tallo que sale de la frente y se curva hacia adelante con una luz colgando
    tallo = curva((0, C[1] + 12, 6), (0, C[1] + 50, 10), (0, C[1] + 42, 30), 24)
    tubo(m, tallo, [1.3 - k * 0.03 for k in range(len(tallo))], PIEL[2])
    L = (tallo[-1][0], tallo[-1][1] - 3, tallo[-1][2])
    bola(m, *L, 3.4, 3.8, 3.4, lambda x, y, z: degradado([(255, 255, 255), VACIO[0], VACIO[1]], math.dist((x, y, z), L) / 3.8))
    for k in range(10):                                                 # rayitos de la luz
        a = math.tau * k / 10
        tubo(m, [(L[0] + math.cos(a) * 4.5, L[1] + math.sin(a) * 4.5, L[2]), (L[0] + math.cos(a) * 7, L[1] + math.sin(a) * 7, L[2])], [0.4, 0.3], VACIO[0])
    # aletas pectorales de membrana translúcida
    for sx in (-1, 1):
        raiz = (sx * 13, C[1] - 2, 0)
        for i in range(9):
            ang = math.radians(-60 + i * 15)
            punta = (sx * (13 + math.cos(ang) * 10), C[1] - 2 + math.sin(ang) * 9, -3 - i * 0.4)
            tubo(m, [raiz, punta], [0.6, 0.4], MEMB[2])
            if i < 8:
                ang2 = math.radians(-60 + (i + 1) * 15)
                punta2 = (sx * (13 + math.cos(ang2) * 10), C[1] - 2 + math.sin(ang2) * 9, -3 - (i + 1) * 0.4)
                triangulo(m, raiz, punta, punta2, lambda x, y, z: MEMB[int(h(x, y, z) * 1.99)])
    # púas dorsales y aleta de cola en abanico
    for k in range(6):
        z = 4 - k * 4
        cono(m, (0, C[1] + 12 - k * 0.5, z), (0, C[1] + 20 - k, z - 4), 1.1, lambda x, y, z: VACIO[1] if y > C[1] + 17 - k else PIEL[2])
    cola0 = (0, C[1], -17)
    for i in range(9):
        a = math.radians(-60 + i * 15)
        p = (0 + math.sin(a) * 2, C[1] + math.sin(a) * 14, -32 - math.cos(a) * 3)
        tubo(m, [cola0, p], [1, 0.5], MEMB[1])
        if i < 8:
            a2 = math.radians(-60 + (i + 1) * 15)
            p2 = (math.sin(a2) * 2, C[1] + math.sin(a2) * 14, -32 - math.cos(a2) * 3)
            triangulo(m, cola0, p, p2, lambda x, y, z: MEMB[int(h(x, y, z) * 1.99)])
    # partículas y pececillos atraídos por la luz
    for i in range(10):
        c = (L[0] + rnd.uniform(-14, 14), L[1] + rnd.uniform(-10, 10), L[2] + rnd.uniform(-4, 10))
        m.box(c[0], c[1], c[2], 2, 1, 1, (200, 190, 230))
    for i in range(30):
        m.put(rnd.uniform(-34, 34), rnd.uniform(6, 80), rnd.uniform(-30, 36), VACIO[rnd.randint(0, 2)])
    girar(m, -30)
    return m




# ============================================================================= OSCURIDAD C · La Parca de las Siete Vidas
def parca_siete_vidas():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(77)
    TELA = [(30, 20, 42), (22, 14, 32), (42, 28, 58)]
    HUESO = [(238, 232, 242), (214, 206, 226), (184, 174, 198)]

    def tela(x, y, z):
        return TELA[int(h(x, y // 2, z) * 2.9)]

    _charco_sombra(m, rnd, 28)
    sello(m, 30, VACIO[3], VACIO[1], 7, salto=3)
    parte(m, "tunica")
    # túnica flotante con capucha, el borde se deshace en jirones
    for y in range(12, 50):
        t = (50 - y) / 38
        r = 6 + t * 10
        n = int(r * 7) + 8
        for k in range(n):
            ang = math.tau * k / n
            if y < 20 and h(k, 0, 0, 2) < (20 - y) / 9:
                continue
            for g in range(2):
                q = (math.cos(ang) * (r - g), y, math.sin(ang) * (r - g) * 0.85)
                m.put(*q, VACIO[3] if (y < 22 and h(k, y, 1) > 0.65) else tela(*q))
    for i in range(12):
        a = math.tau * i / 12
        p0 = (math.cos(a) * 15, 14, math.sin(a) * 13)
        tubo(m, [p0, (p0[0] * 1.15, 8, p0[2] * 1.15), (p0[0] * 1.3 + rnd.uniform(-2, 2), 3, p0[2] * 1.3)], [1.2, 0.9, 0.5], NEGRO_V[2])
    parte(m, "cola")
    # cola de esqueleto que sale por debajo de la túnica
    cola = curva((0, 16, -10), (-10, 6, -22), (-4, 18, -32), 16)
    for k, p in enumerate(cola):
        bola(m, *p, 1.2 - k * 0.03, 1.2, 1.2, HUESO[1] if k % 2 else HUESO[2])
    parte(m, "cuerpo")
    # hombros y capucha
    bola(m, 0, 50, 0, 10, 4.5, 8, tela)
    bola(m, 0, 58, 1, 8, 8.5, 8, tela, solo_si=lambda x, y, z: not (z > 2 and abs(x) < 6 and 51 < y < 63))
    cono(m, (0, 64, -2), (0, 70, -10), 3, tela)
    for k in range(40):                                               # borde violeta de la capucha
        a = math.pi * (0.0 + k / 39)
        m.put(math.cos(a) * 6.5, 57 + math.sin(a) * 6.5, 6, VACIO[2])
    parte(m, "cabeza")
    # cráneo de gato dentro de la capucha
    CY, CZ = 57, 4
    bola(m, 0, CY, CZ, 5, 4.5, 4.5, HUESO[0])
    tubo(m, [(0, CY - 1.5, CZ + 3), (0, CY - 2.5, CZ + 7)], [2.6, 1.8], HUESO[0])
    for sx in (-1, 1):
        bola(m, sx * 2.2, CY + 0.5, CZ + 3.8, 1.5, 1.7, 1, (8, 4, 14))                # cuencas
        bola(m, sx * 2.3, CY + 0.6, CZ + 4.4, 0.7, 0.9, 0.7, VACIO[0])                # luz en el fondo
        cono(m, (sx * 3, CY + 3, CZ), (sx * 5, CY + 8, CZ - 1), 1.3, HUESO[1])          # orejas de hueso
        for k in range(3):
            m.put(sx * 1.2 * (k + 1) * 0.6, CY - 4, CZ + 6.5 - k * 0.3, HUESO[1])     # dientes
        cono(m, (sx * 1.2, CY - 3, CZ + 6.5), (sx * 1.3, CY - 6, CZ + 6.8), 0.6, HUESO[0])   # colmillos
    m.put(0, CY - 1, CZ + 7.5, (8, 4, 14))                                              # nariz
    # patas de hueso con garras: una sostiene la guadaña, otra el farol
    for sx, mano in ((1, (13, 42, 9)), (-1, (-13, 38, 9))):
        parte(m, "brazo_i" if sx < 0 else "brazo_d")
        tubo(m, [(sx * 8, 50, 2), (sx * 12, 46, 6)], [3, 2.6], tela)                  # manga
        tubo(m, [(sx * 12, 46, 6), mano], [1, 0.9], HUESO[1])
        bola(m, *mano, 1.6, 1.4, 1.6, HUESO[0])
        for g in range(4):
            gg = (g - 1.5) * 0.8
            tubo(m, [mano, (mano[0] + gg, mano[1] - 2, mano[2] + 2)], [0.5, 0.4], HUESO[0])
            cono(m, (mano[0] + gg, mano[1] - 2, mano[2] + 2), (mano[0] + gg, mano[1] - 3.5, mano[2] + 3.2), 0.4, (40, 30, 50))
    parte(m, "brazo_d")
    # guadaña: asta de hueso y hoja de luna creciente
    asta = [(15, 8, 8), (12, 76, 12)]
    tubo(m, asta, [1, 1], (70, 56, 80))
    for k in range(6):
        t = k / 6
        p = tuple(asta[0][j] + (asta[1][j] - asta[0][j]) * t for j in range(3))
        bola(m, *p, 1.4, 0.6, 1.4, HUESO[2])
    hoja = curva((12, 76, 12), (2, 82, 14), (-12, 72, 17), 24)     # hoja curva de luna creciente
    for k, c in enumerate(hoja):
        ancho = 4.5 * math.sin(math.pi * min(1, k / 22)) + 0.5
        for w in range(int(ancho * 2) + 1):
            for g in range(2):
                m.put(c[0], c[1] - w * 0.5, c[2] - g, VACIO[0] if w == 0 else (VACIO[1] if w == 1 else (76, 68, 92)))
    parte(m, "brazo_i")
    # farol con siete llamas (las siete vidas)
    F = (-13, 30, 10)
    tubo(m, [(-13, 37, 9), F], [0.4, 0.4], (120, 110, 140))
    m.box(F[0] - 3, F[1] - 7, F[2] - 3, 6, 1, 6, (90, 80, 110))
    m.box(F[0] - 3, F[1] - 1, F[2] - 3, 6, 1, 6, (90, 80, 110))
    for dx, dz in ((-3, -3), (2, -3), (-3, 2), (2, 2)):
        m.box(F[0] + dx, F[1] - 6, F[2] + dz, 1, 5, 1, (90, 80, 110))
    for k in range(7):
        a = math.tau * k / 7
        b = (F[0] + math.cos(a) * 1.4, F[1] - 6, F[2] + math.sin(a) * 1.4)
        cono(m, b, (b[0], b[1] + 3 + (k % 3) * 0.6, b[2]), 0.6, lambda x, y, z, b=b: degradado(VACIO, (y - b[1]) / 4))
    # --- espalda de la túnica: sello bordado que brilla (un gato con sus siete llamas) y capucha larga
    parte(m, "tunica")

    def en_tela(x, y):
        r = 6 + (50 - y) / 38 * 10
        z = -math.sqrt(max(r * r - x * x, 0.0)) * 0.85 - 0.6
        return (x, y, z)
    for k in range(80):                                                # aro
        a = math.tau * k / 80
        m.put(*en_tela(math.cos(a) * 6.5, 33 + math.sin(a) * 6.5), VACIO[1])
    for k in range(7):                                                 # siete llamas alrededor
        a = math.tau * k / 7 + math.pi / 2
        x0, y0 = math.cos(a) * 6.5, 33 + math.sin(a) * 6.5
        for t in range(4):
            m.put(*en_tela(x0 + math.cos(a) * t * 0.7, y0 + math.sin(a) * t * 0.7 + t * 0.3), VACIO[0] if t < 2 else VACIO[1])
    for x in range(-3, 4):                                             # cara de gato en el centro
        for y in range(-2, 3):
            if x * x / 9 + y * y / 4 <= 1:
                m.put(*en_tela(x, 32 + y), VACIO[2])
    for sx in (-1, 1):
        for t in range(3):
            m.put(*en_tela(sx * (2 + t * 0.4), 34 + t), VACIO[2])        # orejas
        m.put(*en_tela(sx * 1.2, 32.4), VACIO[0])                       # ojos
    parte(m, "cuerpo")
    cono(m, (0, 66, -8), (0, 58, -20), 2.4, tela)                      # la punta de la capucha cae por la espalda
    parte(m, "almas")
    # almas de gato (orbes con orejitas) girando alrededor
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        c = (math.cos(a) * 24, 30 + math.sin(a * 2) * 8 + k * 2, math.sin(a) * 20)
        bola(m, *c, 1.8, 1.8, 1.8, lambda x, y, z, c=c: VACIO[0] if math.dist((x, y, z), c) < 1 else VACIO[2])
        for sx in (-1, 1):
            m.put(c[0] + sx * 1.2, c[1] + 2, c[2], VACIO[1])
        tubo(m, [c, (c[0] * 0.92, c[1] - 4, c[2] * 0.92)], [1, 0.3], VACIO[3])
    girar(m, -25)
    return m




RAYO_E = [(255, 255, 250), (220, 248, 255), (120, 220, 255), (70, 150, 255), (255, 236, 110)]
NUBE_E = [(70, 76, 104), (98, 104, 134), (136, 142, 170), (186, 192, 214), (50, 54, 78)]


def _nube(m, c, r, rnd=None):
    bola(m, *c, r * 1.25, r * 0.75, r, lambda x, y, z: NUBE_E[3] if y > c[1] + r * 0.35 else (NUBE_E[2] if y > c[1] else NUBE_E[int(h(x, y, z) * 1.99)]))


# ============================================================================= ELÉCTRICO A · Raijú, el Gato del Trueno
def raiju_gato():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(5)
    PELO = [(40, 50, 92), (30, 38, 74), (56, 68, 120)]

    def pelo(x, y, z):
        zz = (z + 100) % 9
        zig = abs(zz - 4.5) * 0.9
        if abs((y + zig) % 8 - 4) < 0.45 and y > 10:
            return RAYO_E[4]                                         # rayas en zigzag de rayo
        return PELO[int(h(x, y, z) * 2.9)]

    sello(m, 30, RAYO_E[3], RAYO_E[1], 6)
    parte(m, "nubes")
    for i in range(7):                                               # nubes bajo sus patas
        a = math.tau * i / 7
        _nube(m, (math.cos(a) * 12, 3, math.sin(a) * 10), rnd.uniform(4, 6))
    parte(m, "anillo")
    # anillo de tambores de trueno detrás
    R, CY, CZ = 30, 46, -16
    for k in range(200):
        a = math.tau * k / 200
        m.put(math.cos(a) * R, CY + math.sin(a) * R, CZ, (200, 160, 70) if k % 4 else (150, 110, 40))
    for k in range(8):
        a = math.tau * k / 8 + math.pi / 8
        c = (math.cos(a) * R, CY + math.sin(a) * R, CZ)
        bola(m, *c, 4.5, 4.5, 3, lambda x, y, z: (180, 40, 40) if abs(z - c[2]) < 2 else (240, 232, 214))
        for j in range(12):
            b = math.tau * j / 12
            m.put(c[0] + math.cos(b) * 4.6, c[1] + math.sin(b) * 4.6, c[2], (230, 190, 80))
        m.put(c[0], c[1], c[2] + 3, (120, 30, 30))
        zigzag(m, c, (c[0] * 0.55, CY + (c[1] - CY) * 0.55, CZ + 4), RAYO_E[1], rnd, 4, 0.5, 1.2)
    parte(m, "cuerpo")
    # cuerpo agazapado, listo para saltar
    bola(m, 0, 22, -4, 9, 8.5, 15, pelo)
    bola(m, 0, 25, 9, 10, 10, 8, pelo)
    bola(m, 0, 24, -14, 9, 9, 7, pelo)
    for sx, zz in ((-1, 12), (1, 12), (-1, -14), (1, -14)):
        tubo(m, [(sx * 7, 20, zz), (sx * 8.5, 10, zz + 3), (sx * 8.5, 3, zz + 5)], [4.4, 3.5, 3.4], pelo)
        bola(m, sx * 8.5, 2, zz + 7, 4, 2, 4.4, PELO[1])
        for g in (-2, 0, 2):
            tubo(m, [(sx * 8.5 + g, 2.5, zz + 11), (sx * 8.5 + g, 0.5, zz + 13)], [0.8, 0.4], RAYO_E[0])
    # pelo erizado de electricidad por el lomo
    for z in range(-18, 14, 3):
        for sx in (-1, 0, 1):
            cono(m, (sx * 3, 30, z), (sx * 6, 36 + h(sx, 0, z) * 5, z - 3), 1.3, lambda x, y, z: RAYO_E[1] if y > 34 else PELO[2])
    parte(m, "cabeza")
    # cabeza de gato con ojos de rayo
    HY, HZ = 34, 20
    bola(m, 0, HY, HZ, 8.5, 7.5, 7.5, pelo)
    bola(m, 0, HY - 3, HZ + 6, 4.4, 3, 3, PELO[2])
    m.box(-1, HY - 1, HZ + 9, 2, 1, 1, (20, 20, 30))
    for sx in (-1, 1):
        x = 3 if sx > 0 else -6
        m.box(x, HY + 1, HZ + 7, 3, 2, 1, RAYO_E[4])
        m.box(x + 1, HY + 1, HZ + 7.5, 1, 2, 1, (20, 20, 30))          # pupila rasgada
        oreja = [(sx * 4.5, HY + 5, HZ), (sx * 7.5, HY + 13, HZ - 1), (sx * 8, HY + 16, HZ - 2)]
        tubo(m, oreja, [3, 1.8, 0.6], pelo)
        zigzag(m, (sx * 8, HY + 16, HZ - 2), (sx * 10, HY + 22, HZ - 4), RAYO_E[0], rnd, 3, 0.5, 1)
        for k in range(2):
            for t in range(8):
                m.put(sx * (4 + t), HY - 3 + k * 1.4 + t * 0.15 * (k * 2 - 1), HZ + 7, RAYO_E[1])   # bigotes de chispa
    m.box(-3, HY - 5, HZ + 7, 6, 1, 1, (20, 20, 30))
    for x in (-2, 2):
        m.put(x, HY - 6, HZ + 7, (250, 250, 255))
    parte(m, "cola")
    # cola de rayo
    zigzag(m, (0, 26, -20), (0, 56, -30), RAYO_E[4], rnd, 6, 1.6, 3)
    zigzag(m, (0, 26, -20), (0, 56, -30), RAYO_E[0], rnd, 6, 0.7, 3)
    girar(m, -30)
    return m


# ============================================================================= ELÉCTRICO B · Nimbo, la Nube Viviente
def nube_viviente():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(9)
    sello(m, 34, RAYO_E[3], RAYO_E[1], 8, salto=3)
    C = (0, 50, 0)
    # cuerpo: un nubarrón enorme hecho de muchas nubes, con luz de tormenta adentro
    for i in range(26):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 14)
        c = (math.cos(a) * r * 1.3, C[1] + rnd.uniform(-6, 9), math.sin(a) * r)
        rr = rnd.uniform(6, 10)
        bola(m, *c, rr * 1.15, rr * 0.8, rr, lambda x, y, z, c=c, rr=rr: RAYO_E[2] if h(x, y, z, 3) > 0.985 else
             (NUBE_E[3] if y > c[1] + rr * 0.4 else (NUBE_E[2] if y > c[1] else NUBE_E[int(h(x, y, z) * 1.99)])))
    # cara al frente: columnas en z para que aflore siempre en la superficie de la nube
    frente = {}
    for (i, j, k) in m.v:
        if k > frente.get((i, j), -999):
            frente[(i, j)] = k

    def cara(x, y, col, relieve=1):
        for i in range(math.floor(x * ESC), math.floor((x + 1) * ESC)):
            for j in range(math.floor(y * ESC), math.floor((y + 1) * ESC)):
                k = frente.get((i, j))
                if k is None:
                    continue
                for d in range(-2, relieve + 1):
                    m.v[(i, j, k + d)] = col
    for sx in (-1, 1):
        cx = sx * 8
        for dx in range(-5, 6):
            for dy in range(-4, 5):
                if dx * dx / 25 + dy * dy / 12 <= 1:
                    cara(cx + dx, C[1] + 6 + dy, RAYO_E[0] if dx * dx + dy * dy < 7 else RAYO_E[2])
        for t in range(9):                                           # ceja furiosa de nubarrón negro
            for g in range(3):
                cara(cx + sx * (t - 4), C[1] + 11 + g - (t - 4) * 0.7, (30, 34, 70), 2)
    for x in range(-12, 13):                                         # boca dentada que brilla
        y = C[1] - 1 + (abs(x) % 4) * 1.0 - abs(x) * 0.12
        for g in range(4):
            cara(x, y - g, RAYO_E[1] if g == 0 else (RAYO_E[2] if g < 3 else (20, 26, 60)))
    # brazos de rayo que golpean el suelo
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        base = (math.cos(a) * 14, C[1] - 6, math.sin(a) * 12)
        fin = (math.cos(a) * 26, 0, math.sin(a) * 22)
        zigzag(m, base, fin, RAYO_E[4] if i % 2 else RAYO_E[1], rnd, 8, 1.4, 3)
        zigzag(m, base, fin, RAYO_E[0], rnd, 8, 0.6, 3)
        for k in range(8):                                           # chispas donde pega el rayo
            m.put(fin[0] + rnd.uniform(-3, 3), rnd.uniform(0, 3), fin[2] + rnd.uniform(-3, 3), RAYO_E[0])
    # lluvia
    for i in range(35):
        x, z = rnd.uniform(-22, 22), rnd.uniform(-18, 18)
        y = rnd.uniform(4, 40)
        m.put(x, y, z, (150, 190, 240))
        m.put(x, y - 1, z, (120, 160, 220))
    # nubecitas que la rodean
    for i in range(5):
        a = math.tau * i / 5 + 0.6
        _nube(m, (math.cos(a) * 32, 60 + (i % 2) * 8, math.sin(a) * 26), 3.6)
    girar(m, -30)
    return m


# ============================================================================= ELÉCTRICO C · Escarabajo del Trueno
def escarabajo_trueno():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(12)
    CAPA = [(30, 44, 96), (22, 32, 76), (44, 64, 130)]
    ORO = (230, 190, 80)

    def caparazon(x, y, z):
        if abs(x) < 0.8:
            return RAYO_E[2]                                          # línea central que brilla
        if round(z) % 6 == 0 and h(x, 0, z) > 0.3:
            return ORO
        f = (math.sin(x * 0.4 + z * 0.2) + 1) / 2
        return mezcla(CAPA[1], CAPA[2], f * 0.8) if h(x, y, z) > 0.2 else CAPA[0]

    sello(m, 34, RAYO_E[3], RAYO_E[1], 6, cz=4)
    parte(m, "suelo")
    for i in range(8):                                               # rocas partidas
        a = rnd.uniform(0, math.tau); r = rnd.uniform(16, 28)
        bola(m, math.cos(a) * r, 1.5, 4 + math.sin(a) * r, rnd.uniform(2, 3.5), rnd.uniform(1.5, 3), rnd.uniform(2, 3.5), (44, 46, 60))
    parte(m, "cuerpo")
    # caparazón abovedado y élitros un poco abiertos mostrando alas de energía
    bola(m, 0, 22, -4, 15, 13, 19, caparazon, solo_si=lambda x, y, z: y >= 14)
    bola(m, 0, 14, -4, 13, 3, 17, CAPA[1])
    for sx in (-1, 1):
        parte(m, "ala_i" if sx < 0 else "ala_d")
        raiz = (sx * 6, 30, -4)
        for i in range(6):
            ang = math.radians(15 + i * 9)
            punta = (sx * (8 + math.cos(ang) * 17), 28 + math.sin(ang) * 12, -14 - i * 1.4)
            punta2 = (sx * (8 + math.cos(ang + 0.16) * 17), 28 + math.sin(ang + 0.16) * 12, -14 - (i + 1) * 1.4)
            triangulo(m, raiz, punta, punta2, lambda x, y, z: RAYO_E[2] if h(x, y, z) > 0.75 else (110, 190, 255))
            tubo(m, [raiz, punta], [0.4, 0.3], RAYO_E[0])
    parte(m, "cabeza")
    # cabeza con el gran cuerno que se curva hacia arriba, cargado de rayos
    bola(m, 0, 18, 15, 9, 7, 7, caparazon)
    for sx in (-1, 1):
        m.box(sx * 6 - (2 if sx < 0 else 0), 19, 20, 2.5, 2, 1, RAYO_E[0])
        antena = curva((sx * 4, 20, 21), (sx * 9, 26, 26), (sx * 12, 24, 30), 10)
        tubo(m, antena, [0.5] * len(antena), (60, 70, 100))
        for k in range(3):
            cono(m, antena[-1], (antena[-1][0] + sx * (1 + k), antena[-1][1] + 2 - k, antena[-1][2] + 1), 0.4, RAYO_E[1])
    cuerno = curva((0, 20, 20), (0, 30, 38), (0, 56, 34), 22)
    tubo(m, cuerno, [4.4 - k * 0.15 for k in range(len(cuerno))], lambda x, y, z: RAYO_E[2] if h(x, y, z) > 0.85 else ((250, 214, 110) if h(x, y, z, 1) > 0.4 else (214, 166, 66)))
    for k in range(0, len(cuerno) - 4, 4):                            # dientes del cuerno
        p = cuerno[k]
        cono(m, p, (p[0], p[1] - 1, p[2] + 4), 0.9, CAPA[0])
    cuerno2 = curva((0, 30, 8), (0, 40, 14), (0, 42, 24), 12)         # cuerno del tórax, más chico
    tubo(m, cuerno2, [2.6 - k * 0.15 for k in range(len(cuerno2))], (214, 166, 66))
    O = (0, 60, 33)
    bola(m, *O, 5.5, 5.5, 5.5, lambda x, y, z: degradado(RAYO_E[:4], (math.dist((x, y, z), O) / 5.7) ** 2.5))
    zigzag(m, (0, 44, 24), O, RAYO_E[0], rnd, 5, 0.6, 2)              # arco entre los dos cuernos
    for k in range(5):
        a = math.tau * k / 5
        zigzag(m, O, (O[0] + math.cos(a) * 12, O[1] + 6 + math.sin(a) * 5, O[2] + math.sin(a) * 8), RAYO_E[1], rnd, 4, 0.5, 1.6)
    parte(m, "cuerpo")
    # seis patas articuladas con garras
    for sx in (-1, 1):
        for i, zz in enumerate((10, 0, -12)):
            rod = (sx * (19 + i), 20 - i, zz + 3)
            pie = (sx * (26 + i), 0, zz + 6 - i * 3)
            tubo(m, [(sx * 11, 15, zz), rod, pie], [2, 1.6, 0.9], CAPA[0])
            for g in (-1, 1):
                cono(m, pie, (pie[0] + sx * 1.5, 0, pie[2] + g * 2), 0.5, ORO)
    girar(m, 35)                                                 # de perfil: se ve la curva del cuerno
    return m




# ----------------------------------------------------------------------------- láminas
# ============================================================================= ELÉCTRICO B · Fulgora, la Anguila de la Tormenta
def anguila_tormenta():
    """Una anguila-serpiente gigante que sube en espiral alrededor de una columna de rayos y se asoma con las fauces abiertas."""
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(21)
    sello(m, 30, RAYO_E[3], RAYO_E[1], 8, salto=3)
    PIEL = [(22, 28, 66), (30, 38, 84), (16, 20, 50)]
    VIENTRE = (70, 96, 150)

    parte(m, "columna")
    # columna central: un rayo grueso que nace del suelo y sube por dentro de la espiral
    for k in range(3):
        zigzag(m, (rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1)), (rnd.uniform(-2, 2), 64, rnd.uniform(-2, 2)),
               RAYO_E[2] if k else RAYO_E[0], rnd, 14, 1.6 if k == 0 else 0.8, 2.5)
    bola(m, 0, 1, 0, 6, 1.5, 6, lambda x, y, z: RAYO_E[1] if h(x, y, z) > 0.4 else RAYO_E[2])

    parte(m, "torso")
    # camino del cuerpo: espiral que sube, luego el cuello se arquea hacia la cámara
    camino = []
    N = 90
    for i in range(N):
        t = i / (N - 1)
        a = -0.6 + t * math.tau * 1.55
        r = 17 - t * 6
        camino.append((math.cos(a) * r, 4 + t * 50, math.sin(a) * r))
    fin = camino[-1]
    cuello = curva(fin, (fin[0] + 6, fin[1] + 16, fin[2] + 2), (4, 74, 10), 16)[1:]
    camino += cuello
    total = len(camino)

    def radio(i):
        t = i / (total - 1)
        if t < 0.12:
            return 2 + t / 0.12 * 3.2                                 # cola fina
        return 5.2 - (t - 0.12) * 1.6

    for i, p in enumerate(camino):
        r = radio(i)
        anillo = i % 7 == 0 and 0.1 < i / total < 0.95
        def col(x, y, z, p=p, r=r, anillo=anillo):
            abajo = y < p[1] - r * 0.45
            if anillo:
                return RAYO_E[4] if h(x, y, z) > 0.25 else RAYO_E[0]  # anillos dorados que brillan
            if abajo:
                return VIENTRE
            if h(x, y, z, 2) > 0.93:
                return RAYO_E[2]                                     # puntos de luz en la piel
            return PIEL[int(h(x, y, z) * 2.99)]
        bola(m, *p, r, r, r, col)

    parte(m, "aleta")
    # aleta dorsal de electricidad a lo largo del lomo
    for i in range(10, total - 10, 2):
        p, q = camino[i], camino[i + 2]
        r = radio(i)
        alto = 3.5 + 2.5 * math.sin(i * 0.5) ** 2
        a = (p[0], p[1] + r * 0.8, p[2]); b = (q[0], q[1] + r * 0.8, q[2])
        c = (p[0] * 1.08, p[1] + r + alto, p[2] * 1.08)
        triangulo(m, a, b, c, lambda x, y, z, c=c: RAYO_E[0] if y > c[1] - 1.2 else (RAYO_E[2] if h(x, y, z) > 0.35 else RAYO_E[3]))

    parte(m, "cabeza")
    # cabeza de perfil hacia la izquierda: cráneo largo, fauces muy abiertas con un orbe de rayo
    H = cuello[-1]
    dn = math.sqrt(0.55 ** 2 + 0.85 ** 2)
    dirc = (-0.55 / dn, 0, 0.85 / dn)                                 # hacia la izquierda de la pantalla
    lado = (dirc[2], 0, -dirc[0])
    F = 1.3                                                          # cabeza más grande que el cuerpo: imponente

    def en(base, adelante, arriba=0.0, costado=0.0):
        adelante, arriba, costado = adelante * F, arriba * F, costado * F
        return (base[0] + dirc[0] * adelante + lado[0] * costado, base[1] + arriba, base[2] + dirc[2] * adelante + lado[2] * costado)

    def piel_cabeza(x, y, z):
        if h(x, y, z, 5) > 0.9:
            return RAYO_E[2]
        return PIEL[int(h(x, y, z) * 2.99)]
    bola(m, *H, 7.5 * F, 6.5 * F, 7.5 * F, piel_cabeza)
    # mandíbula de arriba, que sube un poco
    punta_sup = en(H, 15, 5)
    tubo(m, [en(H, 2, 1.5), en(H, 9, 3.5), punta_sup], [6 * F, 4.2 * F, 2.2 * F], piel_cabeza)
    # cresta dorada sobre el hocico
    for k in range(5):
        c0 = en(H, 3 + k * 2.6, 5.5 + k * 0.4)
        cono(m, c0, (c0[0] - dirc[0] * 2, c0[1] + 3.5 - k * 0.4, c0[2] - dirc[2] * 2), 1.2, RAYO_E[4], 0.3)
    # mandíbula de abajo, que cae
    punta_inf = en(H, 13, -12)
    tubo(m, [en(H, 1, -4), en(H, 7, -8), punta_inf], [4.8 * F, 3.4 * F, 1.8 * F], lambda x, y, z: VIENTRE if h(x, y, z) > 0.45 else PIEL[0])
    # garganta encendida: membrana de luz entre las mandíbulas, se ve la boca abierta
    for s_ in (-1.2, 0, 1.2):
        triangulo(m, en(H, 1, -1, s_), en(H, 14, 3.5, s_ * 0.5), en(H, 12, -11, s_ * 0.5),
                  lambda x, y, z: RAYO_E[0] if h(x, y, z) > 0.55 else RAYO_E[1], 2)
    for k in range(7):
        t = (k + 1) / 8
        sup = en(H, 2 + t * 12, 1.5 + t * 2.5)
        inf = en(H, 1 + t * 11, -4 - t * 7)
        for s_ in (-1, 1):                                            # colmillos arriba y abajo, a los dos lados
            cs = en(sup, 0, -2.5, s_ * (2.6 - t * 1.4))
            cono(m, cs, (cs[0], cs[1] - 3.5, cs[2]), 0.9, (240, 244, 255), 0.25)
            ci = en(inf, 0, 2, s_ * (2.2 - t * 1.2))
            cono(m, ci, (ci[0], ci[1] + 3, ci[2]), 0.8, (240, 244, 255), 0.25)
    O = en(H, 9, -3.5)
    bola(m, *O, 4.2 * F, 4.2 * F, 4.2 * F, lambda x, y, z: degradado(RAYO_E[:4], (math.dist((x, y, z), O) / (4.4 * F)) ** 2))
    for k in range(6):                                               # chispas que escapan de la boca
        d = en(O, rnd.uniform(6, 14), rnd.uniform(-8, 6), rnd.uniform(-6, 6))
        zigzag(m, O, d, RAYO_E[0], rnd, 5, 0.5, 1.5)
    for s_ in (-1, 1):
        _ojo(m, en(H, 3.5, 3.2, s_ * 4.6), 2.0, RAYO_E[4])
        base = en(H, -2, 5, s_ * 3)
        cuerno = curva(base, en(base, -6, 7, s_ * 1), en(base, -15, 9, s_ * 4), 14)
        tubo(m, cuerno, [2 - k * 0.11 for k in range(len(cuerno))], lambda x, y, z: RAYO_E[4] if h(x, y, z) > 0.3 else (214, 166, 66))
        zigzag(m, cuerno[-1], en(cuerno[-1], -5, 7, s_ * 2), RAYO_E[1], rnd, 4, 0.5, 1.5)

    parte(m, "arcos")
    # arcos de rayo que saltan entre las vueltas de la espiral
    for k in range(7):
        i = rnd.randrange(12, 60)
        p, q = camino[i], camino[i + 28]
        zigzag(m, p, q, RAYO_E[0] if k % 2 else RAYO_E[2], rnd, 6, 0.6, 2.5)
    # rayos que caen alrededor
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        pie = (math.cos(a) * 26, 0, math.sin(a) * 22)
        zigzag(m, (pie[0] * 0.8, 40 + k * 6, pie[2] * 0.8), pie, RAYO_E[1], rnd, 8, 0.7, 3)
        for j in range(6):
            m.put(pie[0] + rnd.uniform(-2, 2), rnd.uniform(0, 2), pie[2] + rnd.uniform(-2, 2), RAYO_E[0])
    return m


# ============================================================================= NATURALEZA · paletas comunes
HOJA_N = [(196, 244, 130), (140, 210, 84), (90, 166, 66), (56, 118, 54), (36, 82, 42)]
BIOV_N = [(246, 255, 214), (190, 255, 130), (110, 232, 110), (50, 170, 96)]
CORTEZA_N = [(118, 84, 56), (94, 66, 44), (72, 50, 34), (50, 34, 24)]
AMBAR_N = [(255, 240, 180), (255, 200, 90), (230, 146, 40), (164, 92, 30)]
PETALO_N = [(255, 190, 226), (250, 120, 190), (214, 64, 150), (140, 34, 104)]


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1
    return tuple(c / n for c in v)


def _suelo_raices(m, rnd, r, cz=0, brillo=BIOV_N[2]):
    """Claro del bosque: musgo, pasto, flores y raíces que se arrastran desde el centro."""
    with en_parte(m, "suelo"):
        return __suelo_raices_(m, rnd, r, cz, brillo)


def __suelo_raices_(m, rnd, r, cz=0, brillo=BIOV_N[2]):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.dist((x, z), (0, 0))
            if d < r - 3 and h(x, 0, z, 9) > 0.45:
                m.put(x, 0, z + cz, HOJA_N[3] if h(x, 1, z) > 0.4 else HOJA_N[4])
                if h(x, 2, z, 3) > 0.93:
                    m.put(x, 1, z + cz, HOJA_N[1])
                    m.put(x, 2, z + cz, HOJA_N[0])
                elif h(x, 2, z, 4) > 0.975:
                    m.put(x, 1, z + cz, PETALO_N[1] if h(x, 0, z, 5) > 0.5 else (255, 240, 140))
    for k in range(9):
        a = math.tau * k / 9 + rnd.uniform(-0.2, 0.2)
        pts = []
        for i in range(12):
            t = i / 11
            rr = 4 + t * (r - 2)
            pts.append((math.cos(a + math.sin(t * 5) * 0.25) * rr, 0.6 + math.sin(t * 9) * 0.6, cz + math.sin(a + math.sin(t * 5) * 0.25) * rr))
        tubo(m, pts, [2.2 - 1.7 * i / 11 for i in range(12)], lambda x, y, z: brillo if h(x, y, z, 7) > 0.93 else CORTEZA_N[int(h(x, y, z) * 3.99)])


def _luciernagas(m, rnd, n, zona, cols=BIOV_N[:2]):
    with en_parte(m, "polvo"):
        return __luciernagas_(m, rnd, n, zona, cols)


def __luciernagas_(m, rnd, n, zona, cols=BIOV_N[:2]):
    x0, x1, y0, y1, z0, z1 = zona
    for i in range(n):
        p = (rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1))
        m.put(*p, cols[i % len(cols)])


def _arbolito(m, rnd, base, alto, copa, fruto=AMBAR_N[1]):
    tope = (base[0] + rnd.uniform(-1, 1), base[1] + alto, base[2] + rnd.uniform(-1, 1))
    tubo(m, [base, ((base[0] + tope[0]) / 2 + rnd.uniform(-1, 1), base[1] + alto * 0.5, (base[2] + tope[2]) / 2), tope],
         [1.4, 1.0, 0.7], lambda x, y, z: CORTEZA_N[int(h(x, y, z) * 3.99)])
    for k in range(3):
        c = (tope[0] + rnd.uniform(-copa * 0.5, copa * 0.5), tope[1] + rnd.uniform(-1, copa * 0.4), tope[2] + rnd.uniform(-copa * 0.5, copa * 0.5))
        bola(m, *c, copa, copa * 0.75, copa,
             lambda x, y, z: fruto if h(x, y, z, 6) > 0.95 else (HOJA_N[0] if y > c[1] + copa * 0.3 else HOJA_N[1 + int(h(x, y, z) * 2.99)]))


# ============================================================================= NATURALEZA A · Pétrok, el Rinoceronte Monolito (mejorado)
def rinoceronte_coloso():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(8)
    ROCA = [(158, 148, 134), (132, 122, 110), (108, 100, 92), (82, 74, 70)]
    MUSGO = [(126, 176, 78), (96, 148, 62), (70, 118, 52)]

    def roca(x, y, z):
        cx, cy, cz = (x + 100) % 6, (y + 100) % 5, (z + 100 + ((y + 100) // 5) * 3) % 7
        k = h((x + 100) // 6, (y + 100) // 5, (z + 100) // 7)
        if cx == 0 or cy == 0 or cz == 0:
            return AMBAR_N[1] if k > 0.72 else ROCA[3]             # grietas con ámbar encendido adentro
        if y > 33 and k > 0.6:
            return MUSGO[int(h(x, y, z) * 2.99)]
        if k > 0.94:
            return (190, 180, 160)                                 # liquen claro
        return ROCA[int(k * 2.99)]

    _suelo_raices(m, rnd, 34, 2, AMBAR_N[1])
    sello(m, 34, AMBAR_N[3], AMBAR_N[1], 4, cz=2, salto=1)
    parte(m, "suelo")
    # grietas encendidas que salen de las patas
    for sx in (-1, 1):
        for zz in (12, -14):
            for k in range(3):
                a = rnd.uniform(0, math.tau)
                zigzag(m, (sx * 11, 0.2, zz), (sx * 11 + math.cos(a) * 16, 0.2, zz + math.sin(a) * 16), AMBAR_N[1], rnd, 6, 0.6, 2)
            for k in range(4):                                     # piedras que saltan del golpe
                p = (sx * 11 + rnd.uniform(-8, 8), rnd.uniform(1, 6), zz + rnd.uniform(-8, 8))
                bola(m, *p, 1.2, 1, 1.2, ROCA[int(rnd.random() * 3)])
    parte(m, "cuerpo")
    bola(m, 0, 28, -2, 16, 15, 24, roca)
    bola(m, 0, 31, 13, 15, 14, 12, roca)
    bola(m, 0, 40, 6, 11, 6, 9, roca)                              # joroba de los hombros
    for sx in (-1, 1):
        for zz in (12, -14):
            tubo(m, [(sx * 10, 24, zz), (sx * 11.5, 12, zz), (sx * 11.5, 3, zz)], [7, 6, 6.5], roca)
            bola(m, sx * 11.5, 2, zz + 1, 7, 2.2, 7, ROCA[3])
            for t in (-3, 0, 3):
                cono(m, (sx * 11.5 + t, 1.5, zz + 6), (sx * 11.5 + t, 0.5, zz + 9), 1.3, AMBAR_N[2], 0.4)   # uñas de ámbar
            # brazaletes de piedra con runas que brillan
            bola(m, sx * 11.5, 15, zz, 7.4, 1.4, 7.4, lambda x, y, z: AMBAR_N[0] if h(x, y, z, 3) > 0.75 else ROCA[3])
            # enredaderas con flores que cuelgan de la panza
            for v in range(2):
                x0 = sx * (6 + v * 4)
                pts = [(x0, 20, zz * 0.5 + v * 3), (x0 + sx * 1, 14, zz * 0.5 + v * 3 + 1), (x0, 9 + v * 2, zz * 0.5 + v * 3)]
                tubo(m, pts, [0.6, 0.6, 0.5], HOJA_N[3])
                m.put(*pts[-1], PETALO_N[1])
    # placas de armadura en los costados con runas encendidas
    for sx in (-1, 1):
        for zz in (-16, -4, 8):
            m.box(sx * 16 - (2 if sx > 0 else 0), 21, zz, 2, 14, 10, ROCA[1])
            m.box(sx * 16 - (2 if sx > 0 else 0) + (1 if sx > 0 else 0), 24, zz + 4, 1, 8, 1, AMBAR_N[1])
            m.box(sx * 16 - (2 if sx > 0 else 0) + (1 if sx > 0 else 0), 27, zz + 2, 1, 1, 5, AMBAR_N[1])
    parte(m, "cabeza")
    # cabeza: frente acorazada, ojos de ámbar, hocico con aliento de polvo dorado
    HZ, HY = 31, 29
    bola(m, 0, HY, HZ, 13, 11, 11, roca)
    bola(m, 0, HY - 3, HZ + 10, 10, 7.5, 8, roca)
    bola(m, 0, HY + 8, HZ + 1, 12, 3, 7, ROCA[2])                  # ceja de piedra
    m.box(-6, HY - 7, HZ + 14, 12, 2, 2, ROCA[3])
    for sx in (-1, 1):
        _ojo(m, (sx * 7.5, HY + 3, HZ + 8), 1.9, AMBAR_N[1])
        bola(m, sx * 9, HY + 8, HZ - 4, 2.5, 4.5, 2.2, roca)        # orejas
    # cuerno gigante de ámbar con núcleo de luz y anillos de oro
    base_c, punta_c = (0, HY + 2, HZ + 15), (0, HY + 28, HZ + 26)
    largo = math.dist(base_c, punta_c)
    cono(m, base_c, punta_c, 7, lambda x, y, z: degradado(AMBAR_N, 0.92 - math.dist((x, y, z), base_c) / largo * 0.9), 0.6)
    cono(m, (0, HY + 8, HZ + 6), (0, HY + 18, HZ + 9), 3.6, lambda x, y, z: degradado(AMBAR_N, 0.9 - (y - HY - 8) / 12))
    for k in range(4):
        t = 0.18 + k * 0.17
        c = tuple(base_c[j] + (punta_c[j] - base_c[j]) * t for j in range(3))
        bola(m, *c, 6.4 * (1 - t) + 0.8, 0.8, 6.4 * (1 - t) + 0.8, (250, 214, 100))
    for k in range(6):                                             # chispas de ámbar en la punta
        p = (rnd.uniform(-6, 6), punta_c[1] + rnd.uniform(-2, 8), punta_c[2] + rnd.uniform(-4, 6))
        m.put(*p, AMBAR_N[0])
    parte(m, "cuerpo")
    # lomo: un pequeño bosque, cristales de ámbar y un menhir
    for i in range(7):
        z = -20 + i * 6
        cono(m, (rnd.uniform(-5, 5), 39, z), (rnd.uniform(-8, 8), 48 + rnd.uniform(0, 4), z - 2), 2.4,
             lambda x, y, z: degradado(AMBAR_N, 1 - (y - 39) / 13))
    for p in ((-7, 40, -12), (6, 41, -2), (-3, 43, 4), (8, 38, -18)):
        _arbolito(m, rnd, p, rnd.uniform(6, 9), 3.2)
    parte(m, "orbita")
    # anillo de rocas que orbitan sobre el lomo, unidas por hilos de polvo de ámbar
    prev = None
    for i in range(11):
        a = math.tau * i / 11
        p = (math.cos(a) * 24, 58 + math.sin(a * 2) * 3, -2 + math.sin(a) * 26)
        r = rnd.uniform(2.6, 4.4)
        bola(m, *p, r, r * 0.8, r, lambda xx, yy, zz: AMBAR_N[1] if h(xx, yy, zz) > 0.84 else
             (MUSGO[1] if yy > p[1] + r * 0.4 else ROCA[int(h(xx, yy, zz) * 2.99)]))
        if prev and i % 2:
            tubo(m, [prev, p], [0.3, 0.3], AMBAR_N[0], paso=0.7)
        prev = p
    parte(m, "cola")
    tubo(m, [(0, 30, -25), (0, 24, -31), (0, 22, -33)], [2.4, 1.4, 1], roca)
    _luciernagas(m, rnd, 60, (-34, 34, 2, 70, -34, 38), [AMBAR_N[0], AMBAR_N[1], BIOV_N[1]])
    return m


# ============================================================================= NATURALEZA B · Floravora, la Reina Carnívora
def _trampa(m, H, D, esc, rnd, fuera=None, dentro=None, diente=(236, 250, 214), garganta=None, vena_col=(170, 40, 60)):
    """Boca de planta carnívora: dos lóbulos abiertos hacia D, con dientes largos y la garganta encendida."""
    D = _norm(D)
    lado = _norm((D[2], 0, -D[0]))
    up = _norm((D[1] * lado[2] - D[2] * lado[1], D[2] * lado[0] - D[0] * lado[2], D[0] * lado[1] - D[1] * lado[0]))
    if up[1] < 0:
        up = tuple(-c for c in up)
    L, W = 13 * esc, 8 * esc
    for signo in (1, -1):
        ang = math.radians(38) * signo
        Dl = _norm(tuple(D[k] * math.cos(ang) + up[k] * math.sin(ang) for k in range(3)))
        N = _norm(tuple(up[k] * math.cos(ang) - D[k] * math.sin(ang) for k in range(3)))
        N = tuple(c * signo for c in N)                            # normal hacia afuera del lóbulo
        paso = 0.45
        t = 0.0
        while t <= L:
            e_t = (t - L / 2) / (L / 2)
            wmax = W * math.sqrt(max(0.0, 1 - e_t * e_t))
            s = -wmax
            while s <= wmax:
                e = (s / W) ** 2 + e_t ** 2
                bulto = 2.6 * esc * (1 - e)
                base = tuple(H[k] + lado[k] * s + Dl[k] * t + N[k] * bulto for k in range(3))
                adentro = tuple(base[k] - N[k] * 0.9 for k in range(3))
                vena = abs(math.sin(s * 0.9 + t * 0.2)) < 0.12
                m.put(*base, (fuera or HOJA_N[3]) if not vena else vena_col)
                m.put(*adentro, degradado(dentro or [(255, 200, 220), PETALO_N[1], PETALO_N[2], (120, 20, 60)], 1 - e))
                if e > 0.86 and t > L * 0.25:
                    if rnd.random() < 0.22:                        # dientes del borde
                        out = tuple(base[k] - N[k] * 2.5 * esc + (base[k] - H[k] - Dl[k] * L * 0.5) * 0.25 for k in range(3))
                        cono(m, base, out, 0.7 * esc, diente, 0.25)
                    else:
                        m.put(*base, vena_col if fuera else HOJA_N[1])
                s += paso
            t += paso
    # garganta: orbe de polen que brilla y gotas de néctar ácido
    O = tuple(H[k] + D[k] * 3 * esc for k in range(3))
    gc = garganta or BIOV_N
    bola(m, *O, 3 * esc, 3 * esc, 3 * esc, lambda x, y, z: degradado(gc, (math.dist((x, y, z), O) / (3.1 * esc)) ** 2))
    for k in range(4):
        g = tuple(H[k2] + D[k2] * rnd.uniform(4, 9) * esc + lado[k2] * rnd.uniform(-4, 4) * esc for k2 in range(3))
        tubo(m, [g, (g[0], g[1] - 4 * esc, g[2])], [0.5, 0.3], gc[1])
    return lado, up


def flor_carnivora():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(31)
    _suelo_raices(m, rnd, 34)
    sello(m, 34, HOJA_N[3], BIOV_N[2], 7, salto=3)
    CAM = (0.62, 0.15, 0.66)

    def tallo_col(x, y, z):
        if h(x, y, z, 2) > 0.9:
            return BIOV_N[2]
        return HOJA_N[2 + int(h(x, y // 2, z) * 2.99)]

    # bulbo y hojas gigantes en la base
    bola(m, 0, 6, 0, 11, 7, 11, lambda x, y, z: PETALO_N[3] if h(x, y, z, 4) > 0.85 else HOJA_N[3 + int(h(x, y, z) * 1.99)])
    for k in range(7):
        a = math.tau * k / 7 + 0.2
        punta = (math.cos(a) * 30, 1 + (k % 2) * 3, math.sin(a) * 30)
        medio = (math.cos(a) * 16, 9, math.sin(a) * 16)
        lado = (-math.sin(a) * 6, 0, math.cos(a) * 6)
        _poligono(m, (math.cos(a) * 6, 7, math.sin(a) * 6),
                  [tuple(medio[j] + lado[j] for j in range(3)), punta, tuple(medio[j] - lado[j] for j in range(3))],
                  lambda x, y, z: HOJA_N[1] if h(x, y, z) > 0.75 else HOJA_N[2], 2)
        tubo(m, [(math.cos(a) * 6, 8, math.sin(a) * 6), medio, punta], [0.7, 0.6, 0.4], HOJA_N[0])
    # tallo grueso y retorcido con espinas
    tallo = curva((0, 8, 0), (-6, 30, -6), (2, 48, 2), 16)
    tubo(m, tallo, [6.5 - k * 0.18 for k in range(len(tallo))], tallo_col)
    for i in range(2, len(tallo) - 2):
        p = tallo[i]
        a = i * 2.1
        d = (math.cos(a), 0.3, math.sin(a))
        r = 6.5 - i * 0.18
        cono(m, tuple(p[k] + d[k] * r * 0.8 for k in range(3)), tuple(p[k] + d[k] * (r + 4) for k in range(3)), 1.1, (230, 220, 170), 0.2)
    # halo de pétalos enormes detrás de la boca, abiertos hacia la cámara
    H = (4, 54, 5)
    CAMn = _norm(CAM)
    ladoC = _norm((CAMn[2], 0, -CAMn[0]))
    upC = _norm((CAMn[1] * ladoC[2] - CAMn[2] * ladoC[1], CAMn[2] * ladoC[0] - CAMn[0] * ladoC[2], CAMn[0] * ladoC[1] - CAMn[1] * ladoC[0]))
    if upC[1] < 0:
        upC = tuple(-c for c in upC)
    centro = tuple(H[j] - CAMn[j] * 4 for j in range(3))

    def petalo(x, y, z):
        d = math.dist((x, y, z), centro) / 28
        if abs(math.sin(math.atan2(y - centro[1], x - centro[0]) * 9)) < 0.08 and d > 0.3:
            return PETALO_N[3]                                       # vena
        return degradado([PETALO_N[3], PETALO_N[2], PETALO_N[1], PETALO_N[0]], d)
    for k in range(10):
        a = math.tau * k / 10 + 0.15
        d = tuple(ladoC[j] * math.cos(a) + upC[j] * math.sin(a) for j in range(3))
        perp = tuple(ladoC[j] * -math.sin(a) + upC[j] * math.cos(a) for j in range(3))
        atras = -CAMn[0] * 5, -CAMn[1] * 5, -CAMn[2] * 5
        medio = tuple(centro[j] + d[j] * 16 + atras[j] * 0.5 for j in range(3))
        punta = tuple(centro[j] + d[j] * 28 + atras[j] for j in range(3))
        _poligono(m, centro, [tuple(medio[j] + perp[j] * 7 for j in range(3)), tuple(punta[j] + perp[j] * 2 for j in range(3)),
                              punta, tuple(punta[j] - perp[j] * 2 for j in range(3)), tuple(medio[j] - perp[j] * 7 for j in range(3))], petalo, 2)
    bola(m, *H, 7, 6, 7, tallo_col)                                  # cabeza
    _trampa(m, tuple(H[j] + CAM[j] * 5 for j in range(3)), CAM, 1.35, rnd)
    # cuatro lianas con bocas más chicas que se enroscan alrededor
    for k in range(4):
        a = math.tau * k / 4 + 0.9
        base = (math.cos(a) * 7, 8, math.sin(a) * 7)
        fin = (math.cos(a) * 22, 26 + (k % 2) * 10, math.sin(a) * 22)
        ctrl = (math.cos(a + 0.9) * 26, 6 + k * 3, math.sin(a + 0.9) * 26)
        pts = curva(base, ctrl, fin, 14)
        tubo(m, pts, [2.6 - i * 0.08 for i in range(len(pts))], tallo_col)
        for i in range(1, len(pts), 3):
            m.put(pts[i][0], pts[i][1] + 2.4, pts[i][2], (230, 220, 170))
        dir_boca = _norm((math.cos(a) * 0.5 + CAM[0], 0.25, math.sin(a) * 0.5 + CAM[2]))
        bola(m, *fin, 3.4, 3, 3.4, tallo_col)
        _trampa(m, tuple(fin[j] + dir_boca[j] * 2 for j in range(3)), dir_boca, 0.55, rnd)
    # esporas brillantes y polen flotando
    for i in range(18):
        p = (rnd.uniform(-30, 30), rnd.uniform(20, 80), rnd.uniform(-30, 30))
        bola(m, *p, 0.9, 0.9, 0.9, BIOV_N[1] if i % 3 else AMBAR_N[0])
    _luciernagas(m, rnd, 80, (-34, 34, 2, 85, -34, 34), [BIOV_N[0], BIOV_N[1], (255, 240, 150)])
    return m


# ============================================================================= NATURALEZA C · Musgarra, el Oso del Bosque Viejo
def oso_bosque():
    global ESC
    ESC = 1.4
    m = ModeloEscalado()
    rnd = random.Random(12)
    _suelo_raices(m, rnd, 32)
    sello(m, 32, HOJA_N[3], BIOV_N[2], 5, salto=2)
    MUSGO = [(132, 186, 82), (100, 156, 64), (74, 122, 54)]
    HUESO = [(236, 226, 200), (210, 198, 170), (170, 158, 132)]

    PELO = [(98, 60, 40), (82, 50, 34), (66, 40, 28), (44, 26, 20)]
    TRONCO = [(132, 122, 104), (110, 100, 86), (88, 80, 70)]

    def corteza(x, y, z):
        surco = (x * 1.3 + z * 0.4 + h(0, y // 3, 0) * 2) % 4
        k = h(x, y, z)
        if y > 44 and h(x // 4, y // 3, z // 4, 3) > 0.45 and z < 4:
            return MUSGO[int(k * 2.99)]                              # manto de musgo sobre los hombros
        if surco < 0.9:
            return BIOV_N[2] if h(x, y, z, 7) > 0.985 else PELO[3]  # surcos de corteza, a veces con savia que brilla
        return PELO[int(k * 2.99)]

    def cara(x, y, z):
        return (150, 104, 68) if h(x, y, z) > 0.3 else (128, 88, 58)

    # patas traseras plantadas, con raíces que se clavan en el suelo
    for sx in (-1, 1):
        tubo(m, [(sx * 8, 20, -3), (sx * 10, 10, 0), (sx * 10, 3, 3)], [8, 6.5, 6.5], corteza)
        bola(m, sx * 10, 2, 5, 6.5, 2.5, 8, CORTEZA_N[3])
        for k in range(4):
            a = rnd.uniform(-1.2, 1.2) + (0 if sx > 0 else math.pi)
            pts = [(sx * 10, 2, 3), (sx * 10 + math.cos(a) * 8, 0.5, 3 + math.sin(a) * 8), (sx * 10 + math.cos(a) * 15, 0.3, 3 + math.sin(a) * 15)]
            tubo(m, pts, [2, 1.4, 0.6], lambda x, y, z: CORTEZA_N[int(h(x, y, z) * 3.99)])
        for t in (-3, 0, 3):
            cono(m, (sx * 10 + t, 1.5, 11), (sx * 10 + t, 0.3, 15), 1.2, HUESO[0], 0.3)
    # cuerpo erguido
    bola(m, 0, 20, -2, 13, 10, 11, corteza)                           # cadera
    bola(m, 0, 33, 0, 14, 12, 11, corteza)                            # vientre
    bola(m, 0, 47, 3, 19, 11, 13, corteza)                            # hombros anchos
    bola(m, 0, 30, 8, 8, 10, 4, lambda x, y, z: (128, 88, 58) if h(x, y, z) > 0.3 else PELO[1])   # pecho más claro
    # brazos alzados con garras de hueso
    for sx in (-1, 1):
        brazo = [(sx * 15, 49, 3), (sx * 23, 58, 8), (sx * 25, 71, 12)]
        tubo(m, brazo, [7.5, 6, 5], corteza)
        mano = brazo[-1]
        bola(m, *mano, 5, 4, 5, corteza)
        for k in range(4):
            b = (mano[0] + sx * (k - 1.5) * 1.8, mano[1] + 2, mano[2] + 3)
            punta = (b[0] + sx * 1.5, b[1] + 5, b[2] + 7)
            tubo(m, curva(b, (b[0], b[1] + 5, b[2] + 2), punta, 6), [1.3, 1.2, 1.0, 0.8, 0.6, 0.4, 0.2],
                 lambda x, y, z: HUESO[int(h(x, y, z) * 2.99)])
        for v in range(1):                                           # liana que cuelga del brazo
            p0 = brazo[1][0] + sx * (v - 1) * 2, brazo[1][1] - 3, brazo[1][2] + v
            fin = (p0[0], p0[1] - 10 - v * 4, p0[2] + 1)
            tubo(m, [p0, ((p0[0] + fin[0]) / 2 + sx, (p0[1] + fin[1]) / 2, p0[2]), fin], [0.6, 0.6, 0.5], HOJA_N[2])
            m.put(*fin, HOJA_N[0] if v != 1 else PETALO_N[1])
        # repisas de hongos que brillan en los costados
        for k in range(4):
            c = (sx * (13 - k * 0.5), 24 + k * 5, -4 + k * 2)
            bola(m, c[0] + sx * 2, c[1], c[2], 3.2, 1, 3, lambda x, y, z: BIOV_N[1] if y > c[1] else (60, 120, 110))
    # cabeza de oso rugiendo: orejas redondas, hocico largo con placa de hueso
    HC = (0, 61, 7)
    bola(m, *HC, 10, 9, 9.5, corteza)
    bola(m, 0, 60, 11, 8, 7, 5, cara)                                                                       # cara más clara
    bola(m, 0, 66, 9, 8, 3, 6, CORTEZA_N[3])                                                                 # ceño
    tubo(m, [(0, 60, 12), (0, 59, 22)], [6, 4.6], cara)                                                     # hocico largo
    tubo(m, [(0, 62.5, 13), (0, 61.5, 21)], [3.4, 2.6], lambda x, y, z: HUESO[int(h(x, y, z) * 2.99)])     # placa de hueso
    bola(m, 0, 61, 23, 2.4, 1.8, 1.6, (34, 24, 20))                                                          # nariz
    tubo(m, [(0, 54, 12), (0, 50, 21)], [4.6, 3.4], cara)                                                # mandíbula muy abierta
    bola(m, 0, 56, 18, 3.6, 2.6, 3.4, (70, 16, 24))
    bola(m, 0, 56, 17, 2, 1.5, 2, BIOV_N[1])                                                                # garganta encendida
    for sx in (-1, 1):
        cono(m, (sx * 3, 57.5, 21), (sx * 3, 53.5, 22), 1.0, HUESO[0], 0.25)                                # colmillos
        cono(m, (sx * 2.6, 51.5, 20), (sx * 2.6, 55, 21), 0.9, HUESO[0], 0.25)
        _ojo(m, (sx * 5, 65, 14), 2.1, BIOV_N[1])
        bola(m, sx * 5, 67.5, 14, 3, 0.8, 1.5, (236, 226, 200))                                             # ceja de hueso
        bola(m, sx * 8.5, 70, 4, 3.6, 3.6, 2.4, corteza)                                                    # orejas redondas
        bola(m, sx * 8.5, 70, 5.6, 2, 2, 1, MUSGO[2])
        # cuernos-rama que salen de la cabeza
        rama = [(sx * 5, 68, 4), (sx * 11, 76, 2), (sx * 15, 83, -2)]
        tubo(m, rama, [1.7, 1.3, 0.9], lambda x, y, z: TRONCO[int(h(x, y, z) * 2.99)])
        tubo(m, [rama[1], (sx * 17, 78, 5)], [1, 0.6], CORTEZA_N[1])
        bola(m, *rama[2], 2.4, 1.8, 2.4, lambda x, y, z: HOJA_N[int(h(x, y, z) * 2.99)])
    for k in range(7):                                                # aliento de esporas que sale del rugido
        p = (rnd.uniform(-3, 3), 55 + rnd.uniform(-2, 2), 22 + k * 2.2)
        bola(m, *p, 0.8 + k * 0.25, 0.8 + k * 0.25, 0.8 + k * 0.25, BIOV_N[1] if k % 2 else BIOV_N[0])
    # árbol viejo que le crece en la espalda, con frutos de ámbar
    tronco = [(0, 46, -8), (-2, 60, -16), (1, 74, -20), (0, 84, -21)]
    tubo(m, tronco, [5, 4, 3, 2], lambda x, y, z: TRONCO[int(h(x, y, z) * 2.99)])
    for k in range(5):
        a = math.tau * k / 5 + 0.4
        p0 = tronco[2 if k % 2 else 1]
        p1 = (p0[0] + math.cos(a) * 12, p0[1] + 7, p0[2] + math.sin(a) * 9)
        tubo(m, [p0, p1], [1.6, 0.9], TRONCO[1])
        bola(m, *p1, 6, 4.5, 6, lambda x, y, z, p1=p1: AMBAR_N[1] if h(x, y, z, 6) > 0.95 else
             (HOJA_N[0] if y > p1[1] + 2 else HOJA_N[1 + int(h(x, y, z) * 2.99)]))
    bola(m, 0, 88, -21, 8, 5, 7, lambda x, y, z: AMBAR_N[1] if h(x, y, z, 6) > 0.95 else
         (HOJA_N[0] if y > 90 else HOJA_N[1 + int(h(x, y, z) * 2.99)]))
    for k in range(10):                                               # hojas que caen
        p = (rnd.uniform(-28, 28), rnd.uniform(5, 80), rnd.uniform(-26, 26))
        m.put(*p, HOJA_N[1] if k % 2 else AMBAR_N[2])
    _luciernagas(m, rnd, 70, (-32, 32, 2, 92, -32, 32))
    girar(m, -20)
    return m



# ============================================================================= NATURALEZA · paleta sombría
ACIDO = [(236, 255, 170), (190, 255, 90), (120, 220, 60), (60, 140, 40)]
CARNE = [(150, 34, 62), (110, 22, 50), (70, 12, 36), (34, 6, 20)]
TALLO_S = [(78, 92, 58), (62, 74, 48), (46, 56, 38), (30, 36, 26)]
HUESO_N = [(232, 222, 192), (204, 192, 160), (160, 148, 118)]


def _craneo_animal(m, c, esc, mira):
    """Cráneo de animal (presa) tirado en el suelo."""
    bola(m, *c, 1.6 * esc, 1.3 * esc, 1.8 * esc, lambda x, y, z: HUESO_N[int(h(x, y, z) * 2.99)])
    hoc = (c[0] + mira[0] * 2.4 * esc, c[1] - 0.3, c[2] + mira[1] * 2.4 * esc)
    tubo(m, [c, hoc], [1.1 * esc, 0.6 * esc], HUESO_N[1])
    for sx in (-1, 1):
        m.put(c[0] + mira[0] * 1.2 * esc - mira[1] * sx * 0.8 * esc, c[1] + 0.4, c[2] + mira[1] * 1.2 * esc + mira[0] * sx * 0.8 * esc, (20, 14, 14))


def _suelo_podrido(m, rnd, r, brillo=ACIDO[2]):
    """Suelo de bosque muerto: tierra negra, raíces, huesos, charcos de ácido y niebla."""
    with en_parte(m, "suelo"):
        return __suelo_podrido_(m, rnd, r, brillo)


def __suelo_podrido_(m, rnd, r, brillo=ACIDO[2]):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.dist((x, z), (0, 0))
            if d < r - 2 and h(x, 0, z, 9) > 0.3:
                m.put(x, 0, z, TALLO_S[3] if h(x, 1, z) > 0.5 else (30, 24, 22))
                if h(x, 2, z, 3) > 0.95:
                    m.put(x, 1, z, TALLO_S[1])
    for k in range(10):
        a = math.tau * k / 10 + rnd.uniform(-0.2, 0.2)
        pts = []
        for i in range(12):
            t = i / 11
            rr = 4 + t * (r - 2)
            pts.append((math.cos(a + math.sin(t * 5) * 0.3) * rr, 0.6 + abs(math.sin(t * 7)) * 1.4, math.sin(a + math.sin(t * 5) * 0.3) * rr))
        tubo(m, pts, [2.4 - 2.0 * i / 11 for i in range(12)], lambda x, y, z: brillo if h(x, y, z, 7) > 0.95 else TALLO_S[2 + int(h(x, y, z) * 1.99)])
    for k in range(5):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(12, r - 4)
        _craneo_animal(m, (math.cos(a) * rr, 1.4, math.sin(a) * rr), 1.2, (math.cos(a + 1), math.sin(a + 1)))
        for j in range(3):                                           # huesos sueltos
            b = (math.cos(a) * rr + rnd.uniform(-4, 4), 0.6, math.sin(a) * rr + rnd.uniform(-4, 4))
            tubo(m, [b, (b[0] + rnd.uniform(-3, 3), 0.6, b[2] + rnd.uniform(-3, 3))], [0.5, 0.5], HUESO_N[1])
    for k in range(4):                                               # charcos de ácido que brillan
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(6, 18)
        bola(m, math.cos(a) * rr, 0.3, math.sin(a) * rr, rnd.uniform(2.5, 4.5), 0.5, rnd.uniform(2.5, 4.5),
             lambda x, y, z: ACIDO[1] if h(x, y, z) > 0.4 else ACIDO[2])
    for k in range(24):                                              # niebla verdosa a ras del suelo
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(8, r)
        c = (math.cos(a) * rr, rnd.uniform(1, 3), math.sin(a) * rr)
        bola(m, *c, rnd.uniform(2, 3.5), 1.2, rnd.uniform(2, 3.5), lambda x, y, z: (52, 70, 56) if h(x, y, z) > 0.5 else (40, 56, 46))


# ============================================================================= NATURALEZA B · Floravora, la Reina Carnívora (sombría)
def flor_sombria():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(31)
    _suelo_podrido(m, rnd, 34)
    sello(m, 34, CARNE[2], ACIDO[2], 7, salto=3)
    CAM = _norm((0.62, 0.1, 0.66))

    def tallo_col(x, y, z):
        if h(x, y, z, 2) > 0.94:
            return ACIDO[2]                                          # venas que laten
        if abs(math.sin(y * 0.7 + x * 0.3)) < 0.15:
            return CARNE[2]
        return TALLO_S[int(h(x, y // 2, z) * 2.99)]

    parte(m, "cuerpo")
    # bulbo podrido con venas y hojas muertas, dentadas, que se arrastran
    bola(m, 0, 6, 0, 12, 7, 12, lambda x, y, z: ACIDO[2] if h(x, y, z, 4) > 0.92 else (CARNE[3] if h(x, y, z) > 0.6 else TALLO_S[2]))
    for k in range(6):
        a = math.tau * k / 6 + 0.5
        punta = (math.cos(a) * 30, 1, math.sin(a) * 30)
        medio = (math.cos(a) * 17, 6, math.sin(a) * 17)
        lado = (-math.sin(a), 0, math.cos(a))
        borde = []
        for j in range(7):                                           # borde aserrado
            t = j / 6
            q = tuple(medio[i] * (1 - t) + punta[i] * t for i in range(3))
            w = 6 * (1 - t) * (1.0 if j % 2 else 0.6)
            borde.append(tuple(q[i] + lado[i] * w for i in range(3)))
        borde += [tuple(punta[i] for i in range(3))]
        for j in range(6, -1, -1):
            t = j / 6
            q = tuple(medio[i] * (1 - t) + punta[i] * t for i in range(3))
            w = 6 * (1 - t) * (1.0 if j % 2 else 0.6)
            borde.append(tuple(q[i] - lado[i] * w for i in range(3)))
        _poligono(m, (math.cos(a) * 7, 6, math.sin(a) * 7), borde,
                  lambda x, y, z: CARNE[2] if h(x, y, z) > 0.85 else TALLO_S[1 + int(h(x, y, z) * 1.99)], 2)
        tubo(m, [(math.cos(a) * 7, 7, math.sin(a) * 7), medio, punta], [0.8, 0.6, 0.4], CARNE[1])
    parte(m, "cuello")
    # cuello grueso en S, como una cobra que se inclina hacia ti, lleno de espinas
    cuello = curva((0, 8, 0), (-10, 34, -12), (5, 50, 7), 18)
    tubo(m, cuello, [7 - k * 0.17 for k in range(len(cuello))], tallo_col)
    for i in range(2, len(cuello) - 1):
        p = cuello[i]
        for j in range(2):
            a = i * 2.3 + j * math.pi
            d = (math.cos(a), 0.45, math.sin(a))
            r = 7 - i * 0.17
            cono(m, tuple(p[k] + d[k] * r * 0.8 for k in range(3)), tuple(p[k] + d[k] * (r + 5) for k in range(3)), 1.2, HUESO_N[1], 0.2)
    for i in (5, 8, 11, 14):                                         # ojos amarillos que se abren por el tallo
        p = cuello[i]
        r = 7 - i * 0.17
        _ojo(m, tuple(p[k] + CAM[k] * (r - 0.6) for k in range(3)), 1.3, (250, 220, 60))
    parte(m, "cabeza")
    # capucha de pétalos negros y carmesí, largos y ganchudos, caídos hacia atrás
    H = (6, 54, 8)
    lado = _norm((CAM[2], 0, -CAM[0]))
    up = (0, 1, 0)
    centro = tuple(H[j] - CAM[j] * 6 for j in range(3))

    def petalo(x, y, z):
        d = math.dist((x, y, z), centro) / 30
        if abs(math.sin(math.atan2(y - centro[1], (x - centro[0]) * lado[0] + (z - centro[2]) * lado[2]) * 11)) < 0.16 and d > 0.2:
            return ACIDO[2] if d > 0.5 else ACIDO[3]                 # venas de ácido que brillan
        return degradado([(20, 8, 14), CARNE[3], CARNE[1], CARNE[0], (190, 60, 90)], d * 1.1)
    for k in range(9):
        a = math.radians(-30 + k * 30)                                # abanico arriba y a los costados
        d = tuple(lado[j] * math.cos(a) + up[j] * math.sin(a) - CAM[j] * 0.45 for j in range(3))
        d = _norm(d)
        perp = _norm((lado[0] * -math.sin(a), math.cos(a), lado[2] * -math.sin(a)))
        medio = tuple(centro[j] + d[j] * 15 for j in range(3))
        punta = tuple(centro[j] + d[j] * 29 + CAM[j] * 6 - up[j] * 5 for j in range(3))   # la punta se curva como garra
        _poligono(m, centro, [tuple(medio[j] + perp[j] * 6 for j in range(3)), tuple(centro[j] + d[j] * 24 + perp[j] * 2.5 for j in range(3)),
                              punta, tuple(centro[j] + d[j] * 24 - perp[j] * 2.5 for j in range(3)), tuple(medio[j] - perp[j] * 6 for j in range(3))], petalo, 2)
        cono(m, punta, tuple(punta[j] + CAM[j] * 3 - up[j] * 3 for j in range(3)), 0.8, HUESO_N[0], 0.2)
    bola(m, *H, 7.5, 6.5, 7.5, tallo_col)
    _trampa(m, tuple(H[j] + CAM[j] * 5 for j in range(3)), CAM, 1.45, rnd, fuera=TALLO_S[1],
            dentro=[(60, 220, 90), CARNE[0], CARNE[2], (20, 4, 10)], diente=HUESO_N[0], garganta=ACIDO, vena_col=CARNE[1])
    parte(m, "baba")
    # baba de ácido que cuelga de la boca y forma un charco
    for k in range(6):
        g = (H[0] + CAM[0] * 14 + rnd.uniform(-5, 5), H[1] - 6, H[2] + CAM[2] * 14 + rnd.uniform(-5, 5))
        largo = rnd.uniform(8, 22)
        tubo(m, [g, (g[0], g[1] - largo, g[2])], [0.6, 0.35], ACIDO[1])
        m.put(g[0], g[1] - largo - 1, g[2], ACIDO[0])
    parte(m, "suelo")
    bola(m, H[0] + CAM[0] * 14, 0.4, H[2] + CAM[2] * 14, 6, 0.6, 6, lambda x, y, z: ACIDO[1] if h(x, y, z) > 0.35 else ACIDO[2])
    parte(m, "lianas")
    # cuatro lianas espinosas con bocas, que se arrastran y se alzan para morder
    for k in range(4):
        a = math.tau * k / 4 + 0.9
        base = (math.cos(a) * 8, 6, math.sin(a) * 8)
        fin = (math.cos(a) * 24, 24 + (k % 2) * 12, math.sin(a) * 24)
        ctrl = (math.cos(a + 0.7) * 30, 2, math.sin(a + 0.7) * 30)
        pts = curva(base, ctrl, fin, 16)
        tubo(m, pts, [2.8 - i * 0.08 for i in range(len(pts))], tallo_col)
        for i in range(1, len(pts), 2):
            cono(m, (pts[i][0], pts[i][1] + 2, pts[i][2]), (pts[i][0] + rnd.uniform(-1, 1), pts[i][1] + 4.5, pts[i][2] + rnd.uniform(-1, 1)), 0.6, HUESO_N[1], 0.15)
        dir_boca = _norm((math.cos(a) * 0.4 + CAM[0], 0.2, math.sin(a) * 0.4 + CAM[2]))
        bola(m, *fin, 3.4, 3, 3.4, tallo_col)
        _trampa(m, tuple(fin[j] + dir_boca[j] * 2 for j in range(3)), dir_boca, 0.6, rnd, fuera=TALLO_S[1],
                dentro=[(60, 220, 90), CARNE[0], CARNE[2], (20, 4, 10)], diente=HUESO_N[0], garganta=ACIDO, vena_col=CARNE[1])
    parte(m, "polvo")
    # esporas enfermas que flotan
    for i in range(22):
        p = (rnd.uniform(-32, 32), rnd.uniform(14, 85), rnd.uniform(-32, 32))
        r = rnd.uniform(0.6, 1.3)
        bola(m, *p, r, r, r, ACIDO[1] if i % 3 else (250, 220, 60))
    _luciernagas(m, rnd, 70, (-34, 34, 2, 85, -34, 34), [ACIDO[0], ACIDO[1], (250, 220, 60)])
    return m


# ============================================================================= NATURALEZA C · Musgarra, el Oso del Bosque Muerto
def oso_terror():
    global ESC
    ESC = 1.45
    m = ModeloEscalado()
    rnd = random.Random(12)
    _suelo_podrido(m, rnd, 34)
    sello(m, 34, TALLO_S[0], ACIDO[2], 5, salto=2)
    PELO = [(76, 58, 46), (62, 47, 38), (48, 36, 30), (30, 22, 19)]
    MUSGO = [(64, 92, 52), (48, 72, 42), (36, 54, 34)]

    def pelo(x, y, z):
        k = h(x, y, z)
        mech = (y * 0.8 + h(x // 2, 0, z // 2) * 6) % 3          # mechones de pelo apelmazado
        if y > 44 and h(x // 4, y // 3, z // 4, 3) > 0.6 and z < 2:
            return MUSGO[int(k * 2.99)]
        if k > 0.985:
            return ACIDO[2]                                          # hongos que brillan entre el pelo
        if mech < 0.7:
            return PELO[3]
        return PELO[int(k * 2.99)]

    parte(m, "cuerpo")
    # patas traseras enormes, con garras que arañan el suelo
    for sx in (-1, 1):
        tubo(m, [(sx * 9, 22, -5), (sx * 12, 11, -2), (sx * 12, 3, 2)], [9, 7.5, 7], pelo)
        bola(m, sx * 12, 2, 4, 7, 2.6, 8.5, PELO[3])
        for t in (-4, -1.3, 1.3, 4):
            cono(m, (sx * 12 + t, 2, 10), (sx * 12 + t * 1.2, 0.3, 17), 1.3, HUESO_N[1], 0.25)
            zigzag(m, (sx * 12 + t * 1.2, 0.2, 18), (sx * 12 + t * 1.6, 0.2, 28), ACIDO[2], rnd, 3, 0.4, 0.6)   # zarpazos que brillan en el suelo
    # cuerpo erguido y jorobado: caderas, vientre con costillas al aire, joroba enorme
    bola(m, 0, 21, -4, 14, 11, 12, pelo)
    bola(m, 0, 34, -1, 15, 12, 12, pelo)
    bola(m, 0, 52, -2, 23, 14, 15, pelo)                              # joroba de hombros gigante
    bola(m, 0, 33, 8, 8, 9, 4, (30, 60, 34))                          # hueco del pecho
    bola(m, 0, 33, 7, 5, 6, 3, lambda x, y, z: degradado(ACIDO, (math.dist((x, y, z), (0, 33, 7)) / 6) ** 1.5))   # luz enferma adentro
    for k in range(5):                                               # costillas de hueso que se salen del pecho
        y = 26 + k * 3.4
        for sx in (-1, 1):
            arco = curva((sx * 1, y + 1, 11), (sx * 9, y + 2, 12), (sx * 12, y - 1, 6), 8)
            tubo(m, arco, [0.9] * len(arco), HUESO_N[int(k % 3)])
    tubo(m, [(0, 24, 11), (0, 42, 12)], [1.1, 1.1], HUESO_N[1])      # esternón
    # púas de madera rota y huesos que salen de la joroba
    for k in range(11):
        a = math.radians(-160 + k * 14)
        base = (math.cos(a) * 14, 56 + math.sin(a) * 4 + 4, -4 + math.sin(a) * 6 - 4)
        punta = (base[0] * 1.5, base[1] + rnd.uniform(9, 17), base[2] - rnd.uniform(6, 12))
        cono(m, base, punta, rnd.uniform(1.6, 2.6), lambda x, y, z: (90, 72, 56) if h(x, y, z) > 0.5 else (64, 50, 40), 0.3)
        if k % 3 == 0:
            bola(m, *punta, 1.2, 1.2, 1.2, ACIDO[1])                 # hongo brillante en la punta
    parte(m, "cabeza")
    # cabeza baja y adelantada bajo la joroba, con un cráneo de oso como máscara
    HC = (0, 49, 15)
    bola(m, *HC, 10, 9, 10, pelo)
    craneo = lambda x, y, z: HUESO_N[int(h(x, y, z) * 2.99)] if h(x, y, z, 4) > 0.08 else (110, 96, 70)
    bola(m, 0, 52, 19, 8, 6, 7, craneo)
    tubo(m, [(0, 51, 22), (0, 48, 35)], [5.4, 3.6], craneo)           # hocico de hueso largo
    bola(m, 0, 48.5, 36, 2.2, 1.6, 1.2, (20, 14, 14))
    for sx in (-1, 1):                                                # cuencas negras con una brasa verde al fondo
        bola(m, sx * 3.6, 54, 24.5, 2.4, 2, 1.4, (10, 8, 8))
        bola(m, sx * 3.6, 54, 25, 0.9, 0.9, 0.9, ACIDO[0])
        bola(m, sx * 3.6, 56.5, 24, 3, 0.9, 1.6, HUESO_N[2])          # ceño de hueso
        bola(m, sx * 8, 58, 12, 2.6, 3.2, 1.6, pelo)                  # orejas desgarradas
        m.put(sx * 8, 60, 13, (10, 8, 8))
    tubo(m, [(0, 43, 17), (0, 37, 29)], [5, 3.6], pelo)               # mandíbula colgando, muy abierta
    bola(m, 0, 43, 27, 3.8, 3.6, 3.8, (60, 10, 18))
    bola(m, 0, 43.5, 26, 2, 2, 2, ACIDO[1])
    for k in range(4):                                                # colmillos largos arriba y abajo
        t = k / 3
        for sx in (-1, 1):
            xa = sx * (3.2 - t * 1.4)
            cono(m, (xa, 47, 25 + t * 6), (xa, 41 - (2 if k == 0 else 0), 26 + t * 6), 1.0 if k else 1.3, HUESO_N[0], 0.2)
            cono(m, (xa * 0.9, 38.5, 24 + t * 5), (xa * 0.9, 43, 25 + t * 5), 0.8, HUESO_N[0], 0.2)
    for k in range(5):                                                # baba que cuelga
        g = (rnd.uniform(-2.5, 2.5), 38, rnd.uniform(25, 29))
        tubo(m, [g, (g[0], g[1] - rnd.uniform(5, 12), g[2])], [0.45, 0.3], ACIDO[1])
    parte(m, "aliento")
    for k in range(14):                                               # aliento de esporas
        m.put(rnd.uniform(-4, 4) * (1 + k * 0.1), 41 + rnd.uniform(-3, 3), 33 + k * 1.6, ACIDO[k % 2])
    # brazos: uno en alto a punto de golpear, el otro adelante; garras largas y curvas
    for sx, brazo in ((-1, [(-19, 54, 0), (-28, 64, 6), (-30, 77, 12)]), (1, [(19, 52, 0), (28, 47, 12), (29, 39, 22)])):
        parte(m, "brazo_i" if sx < 0 else "brazo_d")
        tubo(m, brazo, [8.5, 7, 6], pelo)
        mano = brazo[-1]
        d = _norm(tuple(brazo[2][j] - brazo[1][j] for j in range(3)))
        bola(m, *mano, 6, 5, 6, pelo)
        lado = _norm((d[2], 0, -d[0])) if abs(d[1]) < 0.9 else (1, 0, 0)
        for k in range(5):
            b = tuple(mano[j] + d[j] * 4 + lado[j] * (k - 2) * 2.2 for j in range(3))
            p1 = tuple(b[j] + d[j] * 6 + (0, 0, 3)[j] for j in range(3))
            p2 = tuple(b[j] + d[j] * 9 + (0, -3, 7)[j] for j in range(3))
            tubo(m, curva(b, p1, p2, 7), [1.5, 1.35, 1.2, 1, 0.8, 0.55, 0.35, 0.2], lambda x, y, z: HUESO_N[int(h(x, y, z) * 2.99)])
        for v in range(2):                                            # musgo podrido colgando del brazo
            p0 = tuple(brazo[1][j] + (0, -6, v * 3 - 1)[j] for j in range(3))
            tubo(m, [p0, (p0[0] + sx, p0[1] - 7 - v * 5, p0[2])], [0.9, 0.5], MUSGO[2])
    parte(m, "cuerpo")
    # cornamenta de ramas muertas, retorcidas, saliendo de la cabeza y la joroba
    def rama(p, d, largo, r, nivel):
        q = tuple(p[j] + d[j] * largo for j in range(3))
        tubo(m, [p, q], [r, r * 0.7], lambda x, y, z: (60, 52, 46) if h(x, y, z) > 0.4 else (44, 38, 34))
        if nivel == 0:
            if rnd.random() < 0.4:
                bola(m, *q, 1, 1, 1, ACIDO[1])
            return
        for k in range(2):
            nd = _norm((d[0] + (0.5 if k else -0.4) * (1 if d[0] >= 0 else -1) + rnd.uniform(-0.2, 0.2), d[1] + 0.1, d[2] + rnd.uniform(-0.5, 0.3)))
            rama(q, nd, largo * 0.7, r * 0.7, nivel - 1)
    for sx in (-1, 1):
        rama((sx * 6, 58, 12), _norm((sx * 0.5, 0.85, -0.2)), 9, 1.8, 3)
        rama((sx * 9, 62, -6), _norm((sx * 0.4, 0.9, -0.3)), 11, 2.2, 3)
    # --- espalda: espinazo de hueso, hongos que brillan y lanzas rotas de los que intentaron cazarlo
    parte(m, "cuerpo")
    espinazo = [(0, 22, -16.5), (0, 34, -14), (0, 46, -17), (0, 56, -16), (0, 63, -10)]
    pts = []
    for a_, b_ in zip(espinazo, espinazo[1:]):
        for t in range(4):
            pts.append(tuple(a_[k] + (b_[k] - a_[k]) * t / 4 for k in range(3)))
    for i, p in enumerate(pts):
        bola(m, *p, 2.2, 1.4, 1.6, HUESO_N[i % 3])
        cono(m, (p[0], p[1], p[2] - 1), (p[0], p[1] + 1.5, p[2] - 5 - (i % 2) * 2), 1.0, HUESO_N[0], 0.2)
        if i % 3 == 1:
            for sx in (-1, 1):
                bola(m, p[0] + sx * 3.5, p[1], p[2] + 1.5, 1.6, 0.7, 1.4, lambda x, y, z: ACIDO[1] if h(x, y, z) > 0.4 else (60, 120, 110))
    for k in range(7):                                                 # grietas de savia que brillan
        a = rnd.uniform(-1.2, 1.2)
        c = (math.sin(a) * 15, rnd.uniform(26, 54), -math.cos(a) * 14)
        zigzag(m, c, (c[0] + rnd.uniform(-3, 3), c[1] - rnd.uniform(4, 7), c[2]), ACIDO[2], rnd, 3, 0.5, 1)
    for k, (bx, by, bz, dx, dy, dz) in enumerate(((-7, 44, -17, -0.4, 0.5, -0.8), (6, 36, -14, 0.5, 0.2, -0.85), (2, 52, -18, 0.1, 0.7, -0.7))):
        largo = 13 - k * 2
        fin = (bx + dx * largo, by + dy * largo, bz + dz * largo)
        tubo(m, [(bx, by, bz), fin], [0.7, 0.6], (120, 90, 60))       # asta quebrada
        tubo(m, [(fin[0] - dx, fin[1] - dy, fin[2] - dz), (fin[0] + dx * 1.5 + 1, fin[1] + dy * 1.5, fin[2] + dz * 1.5)], [0.8, 0.3], (90, 70, 50))
        m.put(bx - dx, by - dy, bz - dz, (90, 20, 26))                  # herida
    _luciernagas(m, rnd, 60, (-34, 34, 2, 95, -34, 34), [ACIDO[0], ACIDO[1]])
    girar(m, -22)
    return m


# ============================================================================= LUZ C · Kirion, el Kirin de la Aurora
def kirin_aurora():
    global ESC
    ESC = 1.5
    m = ModeloEscalado()
    rnd = random.Random(77)
    ORO = ORO_L
    PERLA = [(255, 253, 246), (242, 238, 226), (222, 216, 200)]
    JADE = [(190, 255, 236), (130, 230, 210), (80, 190, 180)]
    CRIST = [(255, 255, 255), (220, 250, 255), (170, 230, 255), (200, 190, 255)]

    def escamas(x, y, z):
        # escamas de oro con borde de perla; algunas brillan en jade
        u, v = (x * 0.7 + z * 0.7), y
        fila = math.floor(v / 2.2)
        cu = (u + (fila % 2) * 1.4) % 2.8
        cv = v % 2.2
        k = h(math.floor((u + (fila % 2) * 1.4) / 2.8), fila, 0, 3)
        if cv < 0.5 or cu < 0.4:
            return ORO[1] if k > 0.3 else ORO[2]                     # borde de oro de cada escama
        if k > 0.93:
            return JADE[0]
        return PERLA[0] if cv > 1.3 else PERLA[1]

    def vientre(x, y, z):
        return PERLA[0] if (y % 2.4) > 0.6 else PERLA[2]

    def llama(base, punta, r):
        largo = max(1.0, math.dist(base, punta))
        cono(m, base, punta, r, lambda x, y, z: degradado([ORO[2], ORO[1], ORO[0], PERLA[0]],
                                                       math.dist((x, y, z), base) / largo), 0.3)

    parte(m, "suelo")
    # ---------- suelo: sello solar, flores de loto de luz y nubes a los pies
    sello(m, 34, ORO[2], ORO[0], 12, salto=5)
    sello(m, 22, ORO[3], PERLA[0], 8, salto=3)
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        c = (math.cos(a) * 27, 0.5, math.sin(a) * 27)
        for j in range(6):                                           # loto de pétalos de luz
            b = math.tau * j / 6
            cono(m, (c[0], 0.6, c[2]), (c[0] + math.cos(b) * 3.2, 2.6, c[2] + math.sin(b) * 3.2), 1.1, PRISMA_L[(k + j) % 6], 0.4)
        bola(m, c[0], 1.6, c[2], 1, 1, 1, ORO[0])
    for k in range(7):
        a = rnd.uniform(0, math.tau); rr = rnd.uniform(4, 16)
        c = (math.cos(a) * rr, rnd.uniform(1, 3), math.sin(a) * rr - 6)
        bola(m, *c, rnd.uniform(2, 3.2), rnd.uniform(1, 1.6), rnd.uniform(2, 3.2),
             lambda x, y, z, c=c: PERLA[0] if y > c[1] else (PRISMA_L[5] if h(x, y, z) > 0.7 else PERLA[2]))

    parte(m, "cuerpo")
    # ---------- patas traseras de ciervo, plantadas
    for sx, dz in ((-1, 5), (1, -6)):                                # una pata adelante y otra atrás, bien plantadas
        pata = [(sx * 6, 26, -12), (sx * 7, 16, -16 + dz), (sx * 7, 8, -11 + dz), (sx * 7, 2, -12 + dz)]
        tubo(m, pata, [5.5, 3.6, 2.4, 2.2], escamas)
        bola(m, sx * 7, 1.2, -11.5 + dz, 2.6, 1.4, 3, ORO[3])          # pezuña de oro
        for k in range(3):                                           # mechones de llama en los tobillos
            llama((sx * 7, 8, -12 + dz), (sx * (7 + rnd.uniform(1, 3)), 5 + k, -18 - k + dz), 1.2)
    # ---------- cuerpo encabritado
    torso = [(0, 25, -12), (0, 37, -6), (0, 49, 1)]
    tubo(m, torso, [8.5, 9, 8.5], escamas)
    tubo(m, [(0, 23, -9), (0, 35, -2), (0, 46, 4.5)], [5.5, 6, 5.5], vientre)    # vientre de perla
    # ---------- patas delanteras alzadas, dobladas
    for sx in (-1, 1):
        parte(m, "brazo_i" if sx < 0 else "brazo_d")
        pata = [(sx * 5.5, 49, 3), (sx * 7, 54, 12), (sx * 7, 47, 17), (sx * 7, 43, 21)]
        tubo(m, pata, [4.2, 3, 2.3, 2.1], escamas)
        bola(m, sx * 7, 42.5, 21.5, 2.5, 2, 2.4, ORO[3])
        for k in range(2):
            llama((sx * 7, 47, 17), (sx * (7 + rnd.uniform(1, 3)), 41 + k, 14 - k * 1.5), 1.1)
    parte(m, "cuerpo")
    # ---------- cuello largo y cabeza de dragón-ciervo
    cuello = curva((0, 51, 2), (0, 64, 1), (0, 72, 9), 12)
    tubo(m, cuello, [6.5 - k * 0.22 for k in range(len(cuello))], escamas)
    # la cabeza se arma aparte un poco más grande y se pega en su lugar (más presencia)
    m_cuerpo, m = m, ModeloEscalado()
    parte(m, "cabeza")
    ESC_c, ESC = ESC, ESC * 1.3
    HC = (0, 74, 11)
    bola(m, *HC, 5.5, 5, 6, escamas)
    tubo(m, [(0, 74, 14), (0, 72.5, 22)], [4, 2.6], escamas)          # hocico
    tubo(m, [(0, 70.5, 14), (0, 68.5, 20.5)], [2.8, 1.8], vientre)    # mandíbula entreabierta
    bola(m, 0, 63.4, 24, 1.6, 1, 2, (120, 68, 35))
    for sx in (-1, 1):
        cono(m, (sx * 1.6, 71.6, 21), (sx * 1.6, 70, 21.4), 0.5, PERLA[0], 0.2)     # colmillitos
        _ojo(m, (sx * 3.7, 75.6, 15.5), 1.5, JADE[1])
        bola(m, sx * 3.6, 69.6, 20, 2.4, 0.8, 1.6, ORO[1])            # ceja de oro
        # bigotes de dragón: dos hilos de luz que flotan hacia atrás
        bigote = curva((sx * 2.2, 72.5, 21), (sx * 9, 74, 25), (sx * 14, 68, 13), 14)
        bigote += curva(bigote[-1], (sx * 18, 62, 5), (sx * 16, 66, -3), 10)[1:]
        tubo(m, bigote, [0.55] * len(bigote), lambda x, y, z: ORO[0] if h(x, y, z) > 0.5 else JADE[0], paso=0.4)
        # astas de oro hacia atrás
        asta = curva((sx * 3, 78, 8), (sx * 8, 84, 3), (sx * 10, 87, -5), 10)
        tubo(m, asta, [1.4 - k * 0.09 for k in range(len(asta))], ORO[2])
        for t in (3, 6):
            p = asta[t]
            cono(m, p, (p[0] + sx * 1.5, p[1] + 4, p[2] + 1), 0.7, ORO[1], 0.2)
        # orejas
        cono(m, (sx * 4.2, 77, 8), (sx * 8, 78, 5), 1.3, PERLA[1], 0.3)
    # ---------- el cuerno: un cristal en espiral, el más alto, con el núcleo de luz
    base_c, punta_c = (0, 78, 13), (0, 104, 22)
    largo = math.dist(base_c, punta_c)
    cono(m, base_c, punta_c, 3.4, lambda x, y, z: degradado(CRIST, 0.15 + 0.85 * (math.dist((x, y, z), base_c) / largo)), 0.3)
    for k in range(40):                                              # espiral de oro alrededor
        t = k / 40
        a = t * math.tau * 4
        c = tuple(base_c[j] + (punta_c[j] - base_c[j]) * t for j in range(3))
        rr = 3.5 * (1 - t) + 0.4
        m.put(c[0] + math.cos(a) * rr, c[1], c[2] + math.sin(a) * rr, ORO[1])
    for k in range(10):                                              # destellos en la punta
        a = math.tau * k / 10
        cono(m, punta_c, (punta_c[0] + math.cos(a) * 5, punta_c[1] + math.sin(a) * 5, punta_c[2]), 0.5, PERLA[0], 0.1)
    bola(m, *punta_c, 1.6, 1.6, 1.6, CRIST[0])
    corr = tuple(round(c * (ESC_c - ESC)) for c in (0, 74, 11))
    for (x, y, z), col in m.v.items():
        parte(m_cuerpo, m.v.partes.get((x, y, z), "cabeza"))
        m_cuerpo.v[(x + corr[0], y + corr[1], z + corr[2])] = col
    m, ESC = m_cuerpo, ESC_c
    parte(m, "melena")
    # ---------- melena de llamas de luz por el cuello y el lomo
    for k in range(len(cuello)):
        p = cuello[k]
        if k % 2:
            continue
        for sx in (-1, 1):
            b = (p[0] + sx * 2.5, p[1] + 3, p[2] - 3)
            llama(b, (b[0] + sx * rnd.uniform(3, 6), b[1] + rnd.uniform(4, 9), b[2] - rnd.uniform(6, 11)), 1.8)
    for k in range(6):
        t = k / 5
        p = tuple(torso[0][j] + (torso[2][j] - torso[0][j]) * t for j in range(3))
        b = (p[0], p[1] + 7, p[2] - 3)
        llama(b, (b[0] + rnd.uniform(-2, 2), b[1] + rnd.uniform(4, 8), b[2] - rnd.uniform(7, 12)), 2.0)
    parte(m, "cola")
    # ---------- cola larga de llamas que sube como una aurora
    cola = curva((0, 25, -17), (0, 14, -34), (0, 36, -42), 16)
    cola += curva(cola[-1], (0, 52, -46), (4, 60, -36), 10)[1:]
    tubo(m, cola, [2.6 - k * 0.08 for k in range(len(cola))], escamas)
    for i in range(4, len(cola), 2):
        p = cola[i]
        for sx in ((-1, 1) if i % 4 == 0 else (1,)):
            llama(p, (p[0] + sx * rnd.uniform(3, 6), p[1] + rnd.uniform(2, 6), p[2] - rnd.uniform(3, 7)), 1.8)
    parte(m, "polvo")
    # ---------- polvo de luz y prismas flotando
    for i in range(14):
        p = (rnd.uniform(-30, 30), rnd.uniform(10, 90), rnd.uniform(-30, 30))
        cono(m, (p[0], p[1] - 2, p[2]), (p[0], p[1] + 2, p[2]), 1, PRISMA_L[i % 6], 0.2)
    _luciernagas(m, rnd, 80, (-34, 34, 2, 105, -34, 34), [ORO[0], PERLA[0], JADE[0]])
    girar(m, 35)                                                     # de perfil: se ve encabritado
    parte(m, "sol")
    # ---------- sol detrás: disco con rayos, de cara a la cámara
    cam = _norm((0.62, 0.0, 0.66))
    S = (-cam[0] * 16, 60, -cam[2] * 16)
    ladoS = _norm((cam[2], 0, -cam[0]))
    # aros gruesos (tubos), así de canto también se ven; un segundo aro cruzado le da volumen de esfera armilar
    def aro(rr, grosor, u, v, col, n=96):
        pts = [tuple(S[j] + u[j] * math.cos(math.tau * k / n) * rr + v[j] * math.sin(math.tau * k / n) * rr for j in range(3))
               for k in range(n + 1)]
        tubo(m, pts, [grosor] * len(pts), col)
    aro(29.3, 1.7, ladoS, (0, 1, 0), lambda x, y, z: ORO[1] if h(x, y, z) > 0.25 else ORO[2])
    aro(22, 1.1, ladoS, (0, 1, 0), ORO[0])
    aro(25.5, 0.9, cam, (0, 1, 0), lambda x, y, z: ORO[1] if h(x, y, z) > 0.3 else PERLA[0])
    for k in range(24):
        a = math.tau * k / 24
        largo = 40 if k % 2 == 0 else 34
        p0 = tuple(S[j] + ladoS[j] * math.cos(a) * 30.5 + (0, 1, 0)[j] * math.sin(a) * 30.5 for j in range(3))
        p1 = tuple(S[j] + ladoS[j] * math.cos(a) * largo + (0, 1, 0)[j] * math.sin(a) * largo for j in range(3))
        cono(m, p0, p1, 2.0 if k % 2 == 0 else 1.3, lambda x, y, z: ORO[0] if h(x, y, z) > 0.4 else ORO[1], 0.3)
    for k in range(12):                                              # runas (gemas) dentro del disco
        a = math.tau * k / 12
        p = tuple(S[j] + ladoS[j] * math.cos(a) * 25.8 + (0, 1, 0)[j] * math.sin(a) * 25.8 for j in range(3))
        bola(m, *p, 1.7, 1.7, 1.7, JADE[1] if k % 2 else PERLA[0])

    return m


ELEMENTOS = [
    ("fuego", "Fuego", (255, 120, 40), (20, 6, 6), [
        ("Ignarok, el Dragón de Magma", dragon_magma,
         ["Aliento de magma: un río de fuego en línea", "Vuela y cae en picada dejando un cráter de lava",
          "Sus alas encendidas levantan una tormenta de brasas"]),
        ("Kyubira, la Kitsune de las Nueve Llamas", kitsune_llamas,
         ["Cada una de sus nueve colas lanza una llama distinta", "Fuegos fatuos que confunden: crea copias falsas de sí misma",
          "Al perder una cola se vuelve más rápida y más fuerte"]),
        ("Solenne, el Fénix del Alba Roja", fenix_real,
         ["Barrido de alas: plumas de fuego que cruzan la arena", "Los ojos de su cola estallan como soles pequeños",
          "Renace una vez de sus cenizas, más grande y luminosa"]),
    ]),
    ("agua", "Agua (y hielo)", (70, 180, 255), (4, 16, 40), [
        ("Abisalia, el Leviatán del Abismo", leviatan_abismo,
         ["Se hunde y sale bajo tus pies desde el remolino", "Rugido de marea: una ola barre la arena",
          "El remolino crece y arrastra a todos hacia su boca"]),
        ("Nerelia, la Medusa Abisal", medusa_abisal,
         ["Sus tentáculos paralizan al que los toca", "Los diez ojos de la campana disparan rayos de luz fría",
          "Suelta medusas pequeñas que explotan en veneno"]),
        ("Glaciarca, el Mamut de la Ventisca", mamut_escarcha,
         ["Pisotón: congela el suelo y deja a todos lentos", "Aliento helado: un cono que congela",
          "Ventisca: copos que giran y cortan alrededor"]),
    ]),
    ("naturaleza", "Naturaleza", (150, 200, 90), (10, 24, 14), [
        ("Pétrok, el Rinoceronte Monolito", rinoceronte_coloso,
         ["Carga en línea recta que parte el suelo", "Lanza las rocas que orbitan sobre su lomo",
          "Clava el cuerno: quien queda cerca se petrifica"]),
        ("Floravora, la Reina Carnívora", flor_sombria,
         ["Muerde con su boca gigante y traga al que atrapa", "Sus cuatro lianas con bocas atacan por todos lados",
          "Suelta esporas que envenenan y duermen"]),
        ("Musgarra, el Oso del Bosque Muerto", oso_terror,
         ["Zarpazo con garras de hueso que parte el suelo", "Rugido de esporas: el grupo queda aturdido y envenenado",
          "Furia: se pone en cuatro patas y embiste sin parar"]),
    ]),
    ("electrico", "Eléctrico", (255, 226, 60), (6, 8, 28), [
        ("Raijú, el Gato del Trueno", raiju_gato,
         ["Toca sus tambores: cada golpe es un rayo que cae", "Salto relámpago de un extremo a otro de la arena",
          "Si rompes los ocho tambores, pierde su tormenta"]),
        ("Fulgora, la Anguila de la Tormenta", anguila_tormenta,
         ["Se enrosca en su columna y la descarga en todo el anillo", "Muerde con las fauces cargadas: el orbe estalla en cadena",
          "Se suelta de la columna y repta electrificando el suelo"]),
        ("Voltacornio, el Escarabajo del Trueno", escarabajo_trueno,
         ["Embestida de cuerno cargado que lanza lejos", "El orbe de su cuerno suelta rayos en cadena",
          "Abre los élitros y vuela soltando chispas"]),
    ]),
    ("luz", "Luz", (255, 214, 130), (16, 22, 64), [
        ("Ofaniel, el Ángel de los Mil Ojos", angel_mil_ojos,
         ["Los anillos giran: cada ojo que te ve dispara un rayo", "Seis alas que barren la arena con luz cegadora",
          "Si cierras los ojos (te das vuelta) no te ve, pero no puedes atacar"]),
        ("Lysandra, la Mantis Orquídea del Alba", mantis_alba,
         ["Guadañas de cristal que cortan en cruz", "Se disfraza entre las flores y ataca de sorpresa",
          "Sus alas de vitral parten la luz en seis rayos de colores"]),
        ("Kirion, el Kirin de la Aurora", kirin_aurora,
         ["Se encabrita y su cuerno de cristal lanza un rayo que cruza la arena", "El sol a su espalda gira: cada rayo que apunta al suelo quema",
          "Galope de aurora: corre en círculo dejando un rastro de llamas de luz"]),
    ]),
    ("oscuridad", "Oscuridad", (200, 110, 255), (10, 4, 18), [
        ("Mortcervo, el Ciervo Cráneo del Vacío", ciervo_craneo,
         ["Embestida de cornamenta que lanza a todos por el aire", "Sus faroles de alma se encienden y drenan vida",
          "Se disuelve en niebla y reaparece detrás del más débil"]),
        ("Umbrahyd, la Hidra de Sombra", hidra_sombra,
         ["Siete cabezas atacan a la vez en abanico", "Cortas una cabeza y salen dos (hasta que destruyes la corona)",
          "El charco de sombra se traga a quien se queda quieto"]),
        ("Septimora, la Parca de las Siete Vidas", parca_siete_vidas,
         ["Guadaña de luna: cada golpe le quita una vida a su blanco", "Su farol roba las vidas perdidas y la cura",
          "Si apagas las siete llamas, por fin puede morir"]),
    ]),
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
    if luz == (255, 226, 60):                                   # eléctrico: cielo de tormenta azul, no amarillo
        luz = (70, 100, 210)
    elif luz == (255, 214, 130):                                # luz: cielo azul del alba, para que el oro y el blanco resalten
        luz = (70, 96, 180)
    elif luz == (150, 200, 90):                                 # naturaleza: bosque de noche, para que el verde y el ámbar resalten
        luz = (44, 96, 60)
    elif luz == (255, 120, 40):                                 # fuego: noche de brasas, para que la lava resalte
        luz = (170, 50, 20)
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


def _efectos(img, elemento, luz, zona, centro, seed=1):
    """Efectos de fondo del elemento (detrás del jefe): brasas, cáusticas, polvo, rayos, humo, rayos de sol."""
    W, H = img.size
    x0, y0, x1, y1 = zona
    cx, cy = centro
    rnd = random.Random(seed)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    e = elemento.lower()
    if e.startswith("fuego"):
        suelo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(suelo).ellipse((cx - 520, y1 - 90, cx + 520, y1 + 140), fill=(255, 110, 30, 60))   # calor del suelo
        img.alpha_composite(suelo.filter(ImageFilter.GaussianBlur(50)))
        for _ in range(90):                                                                   # brasas que suben
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            r = rnd.choice((2, 3, 4, 5))
            d.rectangle((x, y, x + r, y + r * 1.6), fill=(255, rnd.randint(120, 220), 40, rnd.randint(120, 230)))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(2)))
    elif e.startswith("agua"):
        for k in range(60):                                                                   # cáusticas
            yy = y0 + (y1 - y0) * k / 60
            pts = [(x, yy + math.sin(x * 0.012 + k * 1.7) * 18 + math.sin(x * 0.031 + k) * 7) for x in range(int(x0), int(x1), 12)]
            d.line(pts, fill=(170, 230, 255, 22), width=3)
        for _ in range(40):                                                                   # burbujas
            x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(3, 11)
            d.ellipse((x - r, y - r, x + r, y + r), outline=(200, 240, 255, 120), width=2)
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1.5)))
    elif e.startswith("naturaleza"):
        suelo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(suelo).ellipse((cx - 560, y1 - 60, cx + 560, y1 + 120), fill=(140, 220, 110, 45))
        img.alpha_composite(suelo.filter(ImageFilter.GaussianBlur(50)))
        for k in range(14):                                                                   # rayos de sol entre los árboles
            x = rnd.uniform(x0 - 200, x1)
            d.polygon([(x, y0 - 100), (x + 50, y0 - 100), (x + 380, y1), (x + 300, y1)], fill=(230, 255, 180, 10))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(18)))
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for _ in range(110):                                                                  # luciérnagas y polen
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            r = rnd.uniform(1.5, 4.5)
            d.ellipse((x, y, x + r, y + r), fill=rnd.choice(((200, 255, 140), (255, 240, 150), (150, 240, 120))) + (rnd.randint(70, 200),))
        for _ in range(26):                                                                   # hojas que caen
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            a = rnd.uniform(0, math.tau)
            pts = [(x + math.cos(a + k * math.pi / 2) * (9 if k % 2 == 0 else 4), y + math.sin(a + k * math.pi / 2) * (9 if k % 2 == 0 else 4)) for k in range(4)]
            d.polygon(pts, fill=rnd.choice(((120, 190, 70), (90, 160, 60), (220, 160, 60))) + (150,))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1.5)))
    elif e.startswith("tierra"):
        suelo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(suelo).ellipse((cx - 560, y1 - 60, cx + 560, y1 + 120), fill=(220, 170, 90, 50))
        img.alpha_composite(suelo.filter(ImageFilter.GaussianBlur(50)))
        for _ in range(140):                                                                  # polvo y piedritas
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            r = rnd.uniform(1.5, 5)
            d.rectangle((x, y, x + r, y + r), fill=(230, 200, 140, rnd.randint(40, 140)))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(2.5)))
    elif e.startswith("eléctrico"):
        for k in range(4):                                                                    # rayos lejanos en el cielo
            x = rnd.uniform(x0, x1); y = y0 - 40
            pts = [(x, y)]
            while y < y1 - 120:
                x += rnd.uniform(-60, 60); y += rnd.uniform(40, 90)
                pts.append((x, y))
            d.line(pts, fill=(255, 250, 200, 90), width=4)
            d.line(pts, fill=(255, 255, 255, 150), width=1)
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(6)))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1)))
    elif e.startswith("oscuridad"):
        for _ in range(26):                                                                   # humo de sombra
            x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0 + 200, y1 + 60), rnd.uniform(60, 160)
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(8, 2, 16, 70))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(30)))
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        for _ in range(120):                                                                  # estrellas
            x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.7)
            d.point((x, y), fill=(240, 220, 255, rnd.randint(80, 220)))
        img.alpha_composite(capa)
    elif e.startswith("luz"):
        for k in range(18):
            a = math.tau * k / 18 + 0.1
            a2 = a + 0.07
            d.polygon([(cx, cy), (cx + math.cos(a) * 1600, cy + math.sin(a) * 1600), (cx + math.cos(a2) * 1600, cy + math.sin(a2) * 1600)],
                      fill=(255, 236, 170, 22 if k % 2 else 12))
        img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(8)))


def _brillo(jefe, W, H, pos):
    """Capa de resplandor: solo lo que es muy brillante y saturado (lava, rayos, cristales, runas) emite luz."""
    import numpy as np
    a = np.asarray(jefe.convert("RGBA")).astype(np.float32)
    rgb, al = a[:, :, :3], a[:, :, 3]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    luz = (mx > 225) & (sat > 0.4) & (al > 0)
    luz |= (mx > 248) & (mn > 200) & (al > 0) & (sat > 0.04)     # núcleos casi blancos (centro de la lava, rayos)
    capa = np.zeros_like(a)
    capa[luz, :3] = rgb[luz]
    capa[luz, 3] = 255
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(Image.fromarray(capa.astype(np.uint8)), pos)
    g1 = im.filter(ImageFilter.GaussianBlur(4))
    g2 = im.filter(ImageFilter.GaussianBlur(14))
    g3 = im.filter(ImageFilter.GaussianBlur(34))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for g, f in ((g3, 1.0), (g2, 0.9), (g1, 0.6)):
        g.putalpha(g.getchannel("A").point(lambda v, f=f: int(min(255, v * f))))
        out.alpha_composite(g)
    return out


def lamina(archivo, nombre, elemento, fn, luz, oscuro, habilidades, carpeta, ref):
    global ESC
    jefe = vx.render(fn(), seed=3)
    original = jefe
    ESC = 1.0
    f = min(1.0, 690 / jefe.height, 900 / jefe.width)          # si no cabe, se achica todo (también el gato)
    if f < 1.0:
        jefe = jefe.resize((int(jefe.width * f), int(jefe.height * f)), Image.LANCZOS)
    W, H = 1600, 1000
    img = _fondo(W, H, luz, oscuro)
    suelo = 820
    # sombra / plataforma
    som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(som).ellipse((560 - jefe.width * 0.55, suelo - 40, 560 + jefe.width * 0.55, suelo + 40), fill=(0, 0, 0, 120))
    img.alpha_composite(som.filter(ImageFilter.GaussianBlur(10)))
    _efectos(img, elemento, luz, (60, 140, 1100, suelo), (560, suelo - jefe.height * 0.62), len(archivo))
    _particulas(img, luz, 70, len(archivo), (80, 120, 1040, suelo))
    # resplandor del propio jefe
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = jefe.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    tinte = Image.new("RGBA", jefe.size, luz + (0,))
    tinte.putalpha(a.point(lambda v: v // 2))
    halo.alpha_composite(tinte, (560 - jefe.width // 2, suelo - jefe.height))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
    img.alpha_composite(jefe, (560 - jefe.width // 2, suelo - jefe.height))
    img.alpha_composite(_brillo(jefe, W, H, (560 - jefe.width // 2, suelo - jefe.height)))
    # Maine Coon de escala
    sombra = ref.resize((int(ref.width * 0.5 * f), int(ref.height * 0.5 * f)), Image.LANCZOS)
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
    return img, original


def hoja_elemento(nombre_el, luz, oscuro, jefes, carpeta, archivo):
    """Los 3 jefes de un elemento lado a lado (cada uno a su tamaño relativo)."""
    W, H = 2400, 1000
    img = _fondo(W, H, luz, oscuro)
    f = min(1.0, min(700 / j.height for _, j in jefes), min(740 / j.width for _, j in jefes))
    f_t = _fuente("cardo/Cardo-Bold.ttf", 60)
    f_n = _fuente("cardo/Cardo-Bold.ttf", 36)
    f_e = _fuente("montserrat/Montserrat[wght].ttf", 22)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 64), nombre_el.upper(), font=f_t, fill=mezcla(luz, (255, 255, 255), 0.5), anchor="mm")
    d.text((W // 2, 112), "JEFES ELEMENTALES  ·  DISEÑO PARA APROBAR", font=f_e, fill=luz, anchor="mm")
    suelo = 860
    _efectos(img, nombre_el, luz, (0, 140, W, suelo), (W // 2, suelo - 420), len(archivo))
    _particulas(img, luz, 90, len(archivo) * 7, (40, 160, W - 40, suelo))
    for i, (nombre, jefe) in enumerate(jefes):
        j = jefe.resize((int(jefe.width * f), int(jefe.height * f)), Image.LANCZOS)
        cx = 400 + i * 800
        som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse((cx - j.width * 0.5, suelo - 30, cx + j.width * 0.5, suelo + 30), fill=(0, 0, 0, 110))
        img.alpha_composite(som.filter(ImageFilter.GaussianBlur(10)))
        pos = (cx - j.width // 2, suelo - j.height)
        img.alpha_composite(j, pos)
        img.alpha_composite(_brillo(j, W, H, pos))
        d = ImageDraw.Draw(img)
        d.text((cx, suelo + 60), nombre.split(",")[0], font=f_n, fill=mezcla(luz, (255, 255, 255), 0.55), anchor="mm")
        d.text((cx, suelo + 100), nombre.split(", ")[1] if ", " in nombre else "", font=_fuente("crimsontext/CrimsonText-Italic.ttf", 26), fill=(230, 226, 216), anchor="mm")
    img.convert("RGB").save(os.path.join(carpeta, archivo))


def main():
    carpeta = os.path.join(RAIZ, "referencias", "jefes_elementales")
    os.makedirs(carpeta, exist_ok=True)
    for viejo in os.listdir(carpeta):
        if viejo.endswith(".png"):
            os.remove(os.path.join(carpeta, viejo))
    ref = vx.render(md.maine_coon(), seed=3)
    filas = []
    for n_el, (clave, nombre_el, luz, oscuro, jefes) in enumerate(ELEMENTOS, start=1):
        hechos = []
        for k, (nombre, fn, hab) in enumerate(jefes):
            archivo = "%d%s_%s_%d" % (n_el, "abc"[k], clave, k + 1)
            img, jefe = lamina(archivo, nombre, nombre_el, fn, luz, oscuro, hab, carpeta, ref)
            hechos.append((nombre, jefe))
            print("ok", archivo, jefe.size)
        hoja_elemento(nombre_el, luz, oscuro, hechos, carpeta, "%d_%s_los_3.png" % (n_el, clave))
        filas.append((nombre_el, luz, oscuro, hechos))
    # vista general: una fila por elemento
    CW, CH = 560, 520
    todo = Image.new("RGBA", (CW * 3, CH * len(filas)), (14, 14, 22, 255))
    f_n = _fuente("cardo/Cardo-Bold.ttf", 28)
    f_e = _fuente("montserrat/Montserrat[wght].ttf", 17)
    for r, (nombre_el, luz, oscuro, hechos) in enumerate(filas):
        for c, (nombre, jefe) in enumerate(hechos):
            celda = _fondo(CW, CH, luz, oscuro)
            esc = min(480 / jefe.width, 400 / jefe.height, 1.0)
            j = jefe.resize((int(jefe.width * esc), int(jefe.height * esc)), Image.LANCZOS)
            pos = ((CW - j.width) // 2, 440 - j.height)
            celda.alpha_composite(j, pos)
            celda.alpha_composite(_brillo(j, CW, CH, pos))
            dc = ImageDraw.Draw(celda)
            dc.text((CW // 2, 470), nombre.split(",")[0], font=f_n, fill=mezcla(luz, (255, 255, 255), 0.5), anchor="mm")
            dc.text((CW // 2, 502), nombre_el.upper(), font=f_e, fill=luz, anchor="mm")
            todo.alpha_composite(celda, (c * CW, r * CH))
            ImageDraw.Draw(todo).rectangle((c * CW, r * CH, c * CW + CW - 1, r * CH + CH - 1), outline=(0, 0, 0), width=3)
    todo.convert("RGB").save(os.path.join(carpeta, "0_todos.png"))
    print("ok 0_todos")


if __name__ == "__main__":
    main()
