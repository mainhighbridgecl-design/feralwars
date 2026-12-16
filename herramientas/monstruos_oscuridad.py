"""Monstruos de la zona de oscuridad (c_sombra, Nv 70-79): DISEÑO para aprobar (dic 2026).

Ocho criaturas originales de sombra, abismo y obsidiana (no animales), con el mismo concepto que las de hielo
(herramientas/monstruos_hielo.py): mezcla de cuerpo a cuerpo y de distancia, tres minijefes, y cada una ya dividida
en piezas con su pivote (pieza()) para animarla viva en el juego. Modelos nuevos: no reutilizan los de hielo.
El frente mira a +Z.

Uso: python3 herramientas/monstruos_oscuridad.py   ->  referencias/monstruos/oscuridad_diseno.png
"""
import importlib.util, io, contextlib, math, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]
_s = importlib.util.spec_from_file_location("monstruos_hielo", os.path.join(AQUI, "monstruos_hielo.py"))
mh = importlib.util.module_from_spec(_s)
with contextlib.redirect_stdout(io.StringIO()):
    _s.loader.exec_module(mh)
je = mh.je
from PIL import Image, ImageDraw, ImageFilter

bola, tubo, cono, curva, h = je.bola, je.tubo, je.cono, je.curva, je.h
nuevo, pieza, escalar = mh.nuevo, mh.pieza, mh.escalar

SOMBRA = [(22, 14, 34), (32, 20, 48), (46, 28, 66), (14, 8, 22)]
VIOLETA = [(250, 225, 255), (222, 150, 255), (176, 86, 244), (112, 44, 186), (70, 24, 120)]
ROJO = [(255, 90, 90), (220, 30, 60), (130, 10, 36)]
HUESO = [(236, 228, 214), (200, 190, 174), (150, 140, 128)]
OBSIDIANA = [(14, 12, 20), (26, 22, 36), (40, 34, 56), (58, 50, 80)]
NEGRO, BLANCO = (8, 6, 12), (255, 255, 255)


def sombra_fn(semilla=0, brillo=0.94):
    """Sombra espesa con reflejos violeta."""
    def f(x, y, z):
        if h(x, y, z, 40 + semilla) > brillo:
            return VIOLETA[3]
        return SOMBRA[int(h(x, y, z, semilla) * 3.99)]
    return f


def amatista(m, base, punta, r):
    def f(x, y, z):
        d = math.dist((x, y, z), punta)
        return VIOLETA[0] if d < r * 0.9 else (VIOLETA[1] if d < r * 2.2 else VIOLETA[2] if h(x, y, z, 5) > 0.35 else VIOLETA[3])
    cono(m, base, punta, r, f, r1=0.4)


def ojo_brillante(m, x, y, z, r, iris=VIOLETA[1], pupila=NEGRO):
    bola(m, x, y, z, r, r, r * 0.6, lambda a, b, c: iris if math.dist((a, b), (x, y)) > r * 0.35 else pupila)
    m.put(x - r * 0.3, y + r * 0.3, z + r * 0.55, BLANCO)


# ============================================================================= 1. Brea Ojosa (cuerpo a cuerpo)
# Un charco de brea viva que se junta en un montículo y gotea hacia arriba, lleno de ojos de distintos tamaños que
# miran cada uno para su lado. Una boca torcida con dientes de hueso. Lenta, pegajosa: donde pasa deja manchas negras.
def brea_ojosa():
    m = nuevo()
    rnd = random.Random(3)
    brea = sombra_fn(1, 0.9)
    pieza(m, "cuerpo", (0, 0, 0))
    bola(m, 0, 6, 0, 8.5, 6.5, 8, brea)
    bola(m, 0, 1.6, 0, 11, 1.8, 10, brea)                                          # la base que se desparrama
    for _ in range(9):                                                                # gotas que suben y caen
        a = rnd.uniform(0, math.tau); r = rnd.uniform(2, 6)
        b = (math.cos(a) * r, 10 + rnd.uniform(-1, 1), math.sin(a) * r * 0.9)
        tubo(m, [b, (b[0] * 1.1, b[1] + rnd.uniform(2, 5), b[2] * 1.1)], [1.2, 0.5], brea)
        bola(m, b[0] * 1.1, b[1] + rnd.uniform(4, 6), b[2] * 1.1, 0.9, 1.1, 0.9, SOMBRA[2])
    pieza(m, "ojos", (0, 7, 6))
    for (x, y, z, r, col) in ((-3.2, 8.5, 6.6, 2.0, VIOLETA[1]), (2.6, 9.4, 6.0, 1.6, ROJO[0]), (0.2, 11.6, 4.2, 1.2, VIOLETA[1]),
                              (5.4, 6.6, 5.2, 1.3, VIOLETA[2]), (-6.0, 5.6, 4.6, 1.1, ROJO[0]), (-1.0, 5.4, 7.6, 0.9, VIOLETA[0]),
                              (4.0, 11.0, 2.2, 0.9, ROJO[1])):
        ojo_brillante(m, x, y, z, r, col)
    pieza(m, "cuerpo")
    for x in range(-4, 5):                                                            # boca torcida con dientes
        y = 3.4 + abs(x) * 0.25 + (0.5 if x > 1 else 0)
        m.put(x, y, 7.9, ROJO[2])
        if x % 2 == 0:
            m.put(x, y + 1, 7.9, HUESO[0]); m.put(x + 0.5, y - 1, 7.9, HUESO[1])
    pieza(m, "suelo")
    for _ in range(40):                                                               # manchas negras alrededor
        a = rnd.uniform(0, math.tau); r = rnd.uniform(11, 15)
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[3])
    return m


# ============================================================================= 2. Linterna Hueca (distancia pura)
# Un farol de hierro negro, roto, que flota solo. Adentro arde una llama violeta con la cara de alguien que grita.
# Del fondo le cuelgan cadenas cortadas que se mecen. Se queda lejos y escupe bolas de fuego de sombra.
def linterna_hueca():
    m = nuevo()
    je.ESC = 1.2
    rnd = random.Random(8)
    HIERRO = [(34, 30, 40), (50, 44, 58), (22, 20, 28)]
    hierro = lambda x, y, z: HIERRO[int(h(x, y, z, 2) * 2.99)]
    pieza(m, "nucleo", (0, 20, 0))
    for y in (10, 11, 25, 26):                                                        # aros de arriba y abajo
        for k in range(36):
            a = math.tau * k / 36
            m.put(math.cos(a) * 5.2, y, math.sin(a) * 5.2, hierro(k, y, 0))
    for k in range(6):                                                                # barrotes (dos rotos)
        a = math.tau * k / 6
        alto = 26 if k not in (1, 4) else 18
        tubo(m, [(math.cos(a) * 5, 10, math.sin(a) * 5), (math.cos(a) * 5, alto, math.sin(a) * 5)], [0.7, 0.7], hierro)
    cono(m, (0, 26, 0), (0, 31, 0), 5.5, hierro, r1=1.0)                              # techito
    tubo(m, [(0, 31, 0), (0, 33.5, 0)], [0.9, 0.9], hierro)
    for k in range(12):                                                               # gancho
        a = math.pi * k / 11
        m.put(math.cos(a) * 1.8, 34 + math.sin(a) * 1.8, 0, HIERRO[1])
    for _ in range(14):                                                               # vidrios rotos violeta
        a = rnd.uniform(0, math.tau); y = rnd.uniform(11, 24)
        if h(a * 10, y, 0, 9) > 0.4:
            m.box(math.cos(a) * 4.6 - 1, y, math.sin(a) * 4.6 - 1, 2, 2, 1, VIOLETA[3])
    bola(m, 0, 9.4, 0, 5.4, 1.2, 5.4, hierro)                                        # fondo
    pieza(m, "llama", (0, 12, 0))
    bola(m, 0, 16, 0, 3.4, 5.5, 3.4, lambda x, y, z: VIOLETA[0] if math.dist((x, z), (0, 0)) < 1.6 else VIOLETA[1] if y < 18 else VIOLETA[2])
    cono(m, (0, 19, 0), (0.6, 25, 0), 2.4, VIOLETA[2], r1=0.3)
    for sx in (-1, 1):                                                                # la cara que grita
        m.box(sx * 1.2 - 0.5, 17, 3.0, 1, 1.4, 1, VIOLETA[4])
    m.box(-0.6, 14, 3.1, 1.2, 2.2, 1, VIOLETA[4])
    for i in range(3):
        pieza(m, "cadena%d" % i, (math.cos(i * 2.1) * 3, 9, math.sin(i * 2.1) * 3))
        b = (math.cos(i * 2.1) * 3, 9, math.sin(i * 2.1) * 3)
        for k in range(5 + i):
            if k % 2:
                m.box(b[0] - 0.5, b[1] - 1.4 - k * 1.4, b[2], 1, 1.4, 0.6, HIERRO[1])
            else:
                m.box(b[0] - 0.8, b[1] - 1.4 - k * 1.4, b[2] - 0.3, 1.6, 1, 1, HIERRO[0])
    pieza(m, "fuera")
    for _ in range(18):                                                               # chispas de sombra (partículas en el juego)
        m.put(rnd.uniform(-7, 7), rnd.uniform(14, 36), rnd.uniform(-7, 7), VIOLETA[2])
    return m


# ============================================================================= 3. Sombrajo (cuerpo a cuerpo, rápido)
# Un diablillo de sombra encorvado, flaco y nervioso, con cuernos torcidos, una sonrisa enorme de dientes que brillan
# y ojos rojos. Brazos larguísimos con garras que arrastra por el suelo; cola con punta de flecha. Ataca en grupo.
def sombrajo():
    m = nuevo()
    je.ESC = 1.3
    rnd = random.Random(21)
    piel = sombra_fn(4, 0.95)
    for sx in (-1, 1):                                                                # patas flacas, rodilla hacia atrás
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 2.2, 9, 0))
        tubo(m, [(sx * 2.2, 9, 0), (sx * 2.6, 5, -2), (sx * 2.6, 1, 0.5)], [1.3, 1.0, 0.9], piel)
        for g in (-1, 0, 1):
            cono(m, (sx * 2.6, 0.6, 1), (sx * 2.6 + g * 0.9, 0.3, 3.2), 0.5, HUESO[1], r1=0.2)
    pieza(m, "torso", (0, 9, 0))
    tubo(m, [(0, 9, 0), (0, 13, 1.2), (0, 16, 3.2)], [2.6, 3.0, 2.6], piel)              # espalda encorvada
    for k in range(5):                                                                # púas en el lomo
        cono(m, (0, 11 + k * 1.3, -1.6 + k * 0.9), (0, 13.5 + k * 1.4, -3.6 + k * 0.6), 0.6, SOMBRA[2], r1=0.2)
    pieza(m, "cola", (0, 9.5, -1.5))
    pts = curva((0, 9.5, -1.5), (0, 6, -9), (0, 12, -13), 10)
    tubo(m, pts, [1.0 - i * 0.07 for i in range(len(pts))], piel)
    cono(m, (0, 12, -13), (0, 13.5, -15.5), 1.4, ROJO[1], r1=0.2)
    pieza(m, "cabeza", (0, 16.5, 3.5))
    bola(m, 0, 18.5, 5, 3.6, 3.2, 3.4, piel)
    for sx in (-1, 1):                                                                # cuernos torcidos
        tubo(m, curva((sx * 2.2, 21, 4), (sx * 5, 24, 3), (sx * 4, 27, 0.5), 8), [0.9 - i * 0.09 for i in range(9)], HUESO[2])
        m.box(sx * 1.6 - 0.6, 19.4, 7.9, 1.4, 1, 1, ROJO[0])                          # ojos rojos rasgados
    for x in range(-3, 4):                                                            # sonrisa enorme
        y = 16.4 + (x * x) * 0.12
        m.put(x, y, 8.0, ROJO[2])
        m.put(x, y + 0.8, 8.1, HUESO[0] if x % 2 else VIOLETA[0])
    for sx in (-1, 1):                                                                # brazos larguísimos con garras
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 2.8, 15, 2.6))
        mano = (sx * 5.5, 1.5, 6)
        tubo(m, [(sx * 2.8, 15, 2.6), (sx * 5.5, 9, 3), mano], [1.0, 0.8, 0.8], piel)
        for g in range(3):
            a = math.radians(-30 + g * 30)
            cono(m, mano, (mano[0] + sx * math.sin(a) * 2.5, 0.2, mano[2] + 2 + math.cos(a)), 0.5,
                 lambda x, y, z: VIOLETA[1] if y < 0.8 else HUESO[0], r1=0.15)
    return m


# ============================================================================= 4. Doliente (distancia pura)
# Una figura alta que flota, cubierta por un velo larguísimo negro y violeta que se arrastra y se deshace en humo.
# Con las dos manos huesudas se tapa la cara; entre los dedos le corren lágrimas negras que brillan. Llora sin parar,
# y su llanto lanza orbes de pena que ciegan al que tocan.
def doliente():
    m = nuevo()
    je.ESC = 1.35
    rnd = random.Random(31)
    VELO = [(26, 16, 40), (40, 24, 60), (18, 10, 28), (60, 34, 88)]
    velo = lambda x, y, z: (VIOLETA[3] if h(x, y, z, 7) > 0.93 else VELO[int(h(x, y, z, 3) * 3.99)])
    pieza(m, "cuerpo", (0, 26, 0))
    bola(m, 0, 26, 0, 4.2, 2.6, 3.4, velo)                                           # hombros caídos
    pieza(m, "faldon", (0, 13, 0))
    pieza(m, "manto", (0, 26, 0))
    for y in range(2, 27):                                                            # velo largo que se deshace
        pieza(m, "faldon" if y < 13 else "manto")
        r = 3.2 + (27 - y) * 0.27
        n = int(r * 8)
        for k in range(n):
            a = math.tau * k / n
            if y < 10 and h(k, y // 2, 1, 4) > 0.42 - (10 - y) * 0.05:
                continue
            pl = math.sin(a * 7) * 0.6
            m.put(math.cos(a) * (r + pl), y, math.sin(a) * (r + pl) * 0.8, velo(a * 9, y, k))
    pieza(m, "cabeza", (0, 28, 0))
    bola(m, 0, 31, 0.4, 3.6, 4.4, 3.4, velo)                                         # cabeza velada, gacha
    cono(m, (0, 34, -0.5), (0, 37, -2.5), 2.2, velo, r1=0.5)
    for y in range(26, 34):                                                           # lágrimas negras que brillan
        for x in (-1.4, 1.2):
            if h(x, y, 0, 11) > 0.35:
                m.put(x, y - 4 + (y - 26) * 0.2, 4.0, VIOLETA[2] if y % 3 == 0 else NEGRO)
    for sx in (-1, 1):                                                                # brazos que suben a taparse la cara
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 3.6, 26, 0.5))
        codo = (sx * 5, 22, 3.5)
        mano = (sx * 1.6, 30, 4.2)
        tubo(m, [(sx * 3.6, 26, 0.5), codo], [1.6, 1.8], velo)                         # manga
        tubo(m, [codo, mano], [0.7, 0.6], HUESO[1])                                    # antebrazo de hueso
        bola(m, mano[0], mano[1], mano[2], 1.4, 1.8, 0.8, HUESO[0])                    # mano sobre la cara
        for g in range(4):
            m.box(mano[0] - 0.4 + sx * (g - 1.5) * 0.7, mano[1] + 1.2, mano[2] + 0.4, 0.5, 2.6, 0.5, HUESO[0])
    pieza(m, "cuerpo")
    for k in range(9):                                                                # rosario de cuentas violeta
        a = math.radians(200 + k * 16)
        m.put(math.cos(a) * 3.0, 24 - abs(k - 4) * 0.6, 3.0 + math.sin(a) * 0.4, VIOLETA[1] if k % 3 else HUESO[0])
    pieza(m, "fuera")
    for _ in range(60):                                                               # humo que se cae del velo
        a, r = rnd.uniform(0, math.tau), rnd.uniform(4, 11)
        m.put(math.cos(a) * r, rnd.uniform(0, 5) * rnd.random(), math.sin(a) * r, VELO[3])
    return m


# ============================================================================= 5. Acechador del Umbral (cuerpo a cuerpo + garras desde el suelo)
# Alto, flaquísimo y encorvado, con cuatro brazos (dos largos de garra y dos cortos pegados al pecho). No tiene cara:
# la cabeza es un domo liso; la boca está en el pecho, vertical, llena de dientes y con luz roja adentro.
# Patas de rodilla invertida. Clava las garras en el suelo y le salen garras de sombra bajo los pies del jugador.
def acechador():
    m = nuevo()
    je.ESC = 1.3
    piel = sombra_fn(6, 0.96)
    for sx in (-1, 1):                                                                # patas de rodilla invertida
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 3, 24, 0))
        tubo(m, [(sx * 3, 24, 0), (sx * 3.6, 15, 3.5), (sx * 3.6, 7, -2.5), (sx * 3.4, 1, 0.5)], [2.0, 1.5, 1.2, 1.0], piel)
        for g in (-1, 0, 1):
            cono(m, (sx * 3.4, 0.8, 1), (sx * 3.4 + g * 1.0, 0.3, 4), 0.6, HUESO[1], r1=0.2)
    pieza(m, "torso", (0, 24, 0))
    tubo(m, [(0, 24, -0.5), (0, 31, 0.5), (0, 38, 3.5), (0, 42, 7)], [3.2, 3.8, 3.6, 2.6], piel)   # tronco encorvado
    for k in range(7):                                                                # espinazo de púas
        cono(m, (0, 28 + k * 2, -2.8 + k * 1.0), (0, 30 + k * 2.4, -6.5 + k * 0.9), 0.8, SOMBRA[2], r1=0.2)
    for y in range(28, 38):                                                           # boca vertical en el pecho
        ancho = 1.6 * math.sin((y - 28) / 10 * math.pi)
        for x in range(-2, 3):
            if abs(x) <= ancho:
                m.put(x, y, 3.7 + (y - 28) * 0.3, ROJO[2] if abs(x) < ancho * 0.5 else ROJO[1])
        if y % 2 == 0:
            m.put(-ancho - 0.6, y, 4.0 + (y - 28) * 0.3, HUESO[0]); m.put(ancho + 0.2, y, 4.0 + (y - 28) * 0.3, HUESO[0])
    pieza(m, "cabeza", (0, 42, 7))
    bola(m, 0, 45, 9, 3.0, 3.6, 3.4, lambda x, y, z: SOMBRA[2] if h(x, y, z, 3) > 0.7 else SOMBRA[1])   # domo sin cara
    for sx in (-1, 1):                                                                # brazos largos con garras
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 3.6, 39, 4))
        codo = (sx * 7, 30, 6)
        mano = (sx * 7.5, 18, 9)
        tubo(m, [(sx * 3.6, 39, 4), codo, mano], [1.4, 1.1, 1.0], piel)
        for g in range(4):
            a = math.radians(-45 + g * 30)
            cono(m, mano, (mano[0] + sx * math.sin(a) * 2, mano[1] - 5.5, mano[2] + 1.5 + math.cos(a)), 0.55,
                 lambda x, y, z, ym=mano[1]: VIOLETA[1] if y < ym - 4 else HUESO[0], r1=0.15)
        pieza(m, "brazo2_i" if sx < 0 else "brazo2_d", (sx * 2.8, 33, 4.5))            # brazos cortos del pecho
        tubo(m, [(sx * 2.8, 33, 4.5), (sx * 4.5, 30, 7), (sx * 2.5, 28, 8)], [0.8, 0.7, 0.6], piel)
        for g in range(3):
            cono(m, (sx * 2.5, 28, 8), (sx * (2.0 - g * 0.6), 26.5, 9.5), 0.35, HUESO[0], r1=0.12)
    return m


# ============================================================================= 6. Ojo del Abismo (minijefe, rayo)
# Un ojo gigante que flota, metido en una jaula de costillas negras. El blanco del ojo es violeta oscuro con venas
# rojas; el iris, magenta encendido con la pupila en rendija. Debajo le cuelgan seis tentáculos. Te sigue con la mirada
# y te dispara un rayo de abismo.
def ojo_abismo():
    VIOLETA = [(255, 200, 170), (255, 40, 40), (220, 24, 30), (150, 12, 20), (90, 6, 12)]   # aquí el brillo es el rojo del sello
    m = nuevo()
    je.ESC = 1.4
    rnd = random.Random(44)
    COST = [(20, 16, 28), (34, 28, 44), (12, 10, 18)]
    costilla = lambda x, y, z: (VIOLETA[4] if h(x, y, z, 5) > 0.92 else COST[int(h(x, y, z, 2) * 2.99)])
    pieza(m, "nucleo", (0, 26, 0))
    for k in range(8):                                                                # jaula de costillas
        a = math.tau * k / 8 + 0.2
        if k == 2:
            continue                                                                  # el hueco por donde mira
        pts = curva((math.cos(a) * 3, 15, math.sin(a) * 3), (math.cos(a) * 13, 26, math.sin(a) * 13),
                    (math.cos(a) * 3, 37, math.sin(a) * 3), 14)
        tubo(m, pts, [1.4] * len(pts), costilla)
        cono(m, pts[7], (math.cos(a) * 16, 27, math.sin(a) * 16), 1.1, costilla, r1=0.2)   # púa
    bola(m, 0, 15, 0, 4, 2, 4, costilla); bola(m, 0, 37, 0, 4, 2, 4, costilla)
    cono(m, (0, 38, 0), (0, 45, -1), 2.4, costilla, r1=0.3)
    pieza(m, "ojo", (0, 26, 0))

    def globo(x, y, z):
        d = math.dist((x, y), (0, 26))                                                # el iris mira a +z
        if z > 6:
            if abs(x) < 0.9 and d < 4.6:
                return NEGRO                                                          # pupila en rendija
            if d < 3.6:
                return (255, 220, 190) if d < 1.6 else (255, 40, 40)
            if d < 4.8:
                return (170, 14, 22)
        if h(x, y, z, 13) > 0.86:
            return (255, 40, 40)                                                            # venas
        return (64, 40, 84) if h(x, y, z, 6) > 0.5 else (52, 32, 70)
    bola(m, 0, 26, 0, 8.5, 8.5, 8.5, globo)
    PULPO = [(40, 22, 58), (56, 30, 80), (30, 16, 44), (72, 40, 100)]
    # muchos tentáculos grandes y gordos que salen por los COSTADOS del ojo y se quedan en el aire, ondulando hacia
    # afuera como los de un alien (ninguno sale por abajo ni toca el suelo; ninguno sale por delante: el ojo se ve).
    TENT = [(-70, 31), (-90, 25), (-110, 19), (-130, 28), (-150, 22), (70, 31), (90, 25), (110, 19), (130, 28),
            (150, 22), (180, 27)]                                                     # (ángulo desde el frente, altura)
    for k, (ang, alt) in enumerate(TENT):
        a = math.radians(90 - ang)                                                    # 0° = frente (+Z)
        dx, dz = math.cos(a), math.sin(a)
        b = (dx * 9.5, alt, dz * 9.5)
        pieza(m, "tent%d" % k, b)
        alcance = 19 + (k % 3) * 3
        ola = 4.5 if k % 2 else -4.5                                                  # unos ondulan hacia arriba, otros hacia abajo
        p1 = (dx * alcance * 0.55, alt + ola, dz * alcance * 0.55)
        p2 = (dx * alcance, alt - ola * 0.6 + 1.5, dz * alcance)
        abajo = 0
        largo = 1.0
        pts = curva(b, p1, p2, 22)
        n = len(pts)
        radios = [3.2 * (1 - i / n) ** 0.8 + 0.5 for i in range(n)]
        lado = (0, -1, 0)                                                              # las ventosas miran hacia abajo
        sube = False

        def piel(x, y, z, a=a):
            return PULPO[3] if h(x, y, z, 70) > 0.9 else PULPO[int(h(x, y, z, 71) * 2.99)]
        tubo(m, pts, radios, piel)
        for i in range(3, n - 2, 2):                                                  # ventosas violetas en hilera
            p, r = pts[i], radios[i]
            for t in (-0.5, 0.5):
                q = (p[0] + t * dz * r * 0.9, p[1] - r * 0.8, p[2] - t * dx * r * 0.9)     # por debajo, en dos hileras
                bola(m, q[0], q[1], q[2], max(0.5, r * 0.35), max(0.5, r * 0.35), max(0.5, r * 0.35),
                     lambda x, y, z: VIOLETA[1] if h(x, y, z, 72) > 0.4 else VIOLETA[2])
    pieza(m, "suelo")
    for _ in range(90):                                                               # su sombra en el suelo: flota alto
        a, r = rnd.uniform(0, math.tau), 9 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[3])
    pieza(m, "fuera")
    for _ in range(30):
        m.put(rnd.uniform(-14, 14), rnd.uniform(10, 46), rnd.uniform(-14, 14), VIOLETA[2])
    return m


# ============================================================================= 7. Coloso de Obsidiana (minijefe, orbe en arco)
# Un gigante de bloques de obsidiana con runas violetas que laten. Tiene el pecho abierto y adentro gira un orbe de
# vacío. Los brazos llevan grilletes con cadenas rotas; en la espalda le crecen racimos de amatista. Cabeza chica,
# con cuernos y un visor de luz. Arranca pedazos del vacío y los tira en arco.
def coloso_obsidiana():
    m = nuevo()
    je.ESC = 1.3
    rnd = random.Random(52)

    def obs(x, y, z):
        if h(x, y, z, 23) > 0.95:
            return VIOLETA[1]                                                         # runas que laten
        f = (math.floor(x / 3) * 5 + math.floor(y / 3) * 3 + math.floor(z / 3) * 7) % 4
        return OBSIDIANA[f]

    for sx in (-1, 1):                                                                # piernas de bloques
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 6, 17, 0))
        bola(m, sx * 6, 10, 0, 4.6, 7, 4.6, obs)
        bola(m, sx * 6.4, 2.4, 1.2, 5, 2.6, 6, obs)
    pieza(m, "torso", (0, 18, 0))
    bola(m, 0, 20, -0.5, 9, 4.5, 6, obs)                                              # cadera
    bola(m, 0, 30, 0, 12, 9, 8, obs)                                                  # pecho
    for y in range(26, 35):                                                           # pecho abierto: el hueco
        for x in range(-4, 5):
            if (x / 4.5) ** 2 + ((y - 30.5) / 4.6) ** 2 < 1:
                m.put(x, y, 7.6, NEGRO)
    bola(m, 0, 30.5, 6.6, 2.8, 2.8, 2.0, lambda x, y, z: VIOLETA[0] if math.dist((x, y), (0, 30.5)) < 1.2 else (30, 6, 50))   # orbe de vacío
    for k in range(20):
        a = math.tau * k / 20
        m.put(math.cos(a) * 3.8, 30.5 + math.sin(a) * 3.8, 7.8, VIOLETA[2])
    for sx in (-1, 1):                                                                # hombros
        bola(m, sx * 12, 35, 0, 5.2, 4.4, 5, obs)
    for k in range(6):                                                                # racimos de amatista en la espalda
        b = ((k - 2.5) * 3.4, 33 + (k % 2) * 3, -6.5)
        for j in range(3):
            amatista(m, b, (b[0] + (j - 1) * 2.5, b[1] + 8 + rnd.uniform(-1, 3), b[2] - 5 - j), 1.3)
    pieza(m, "cabeza", (0, 38, 2))
    bola(m, 0, 41, 3, 4, 3.6, 4, obs)
    m.box(-2.6, 41.2, 6.8, 5.2, 1, 1, VIOLETA[1])                                     # visor de luz
    for sx in (-1, 1):
        tubo(m, curva((sx * 3, 43, 2), (sx * 7, 46, 1), (sx * 6.5, 50, -2), 8), [1.4 - i * 0.14 for i in range(9)], OBSIDIANA[3])
    for sx in (-1, 1):                                                                # brazos con grilletes y cadenas
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 13, 36, 1))
        tubo(m, [(sx * 14, 34, 1), (sx * 17, 24, 4), (sx * 17.5, 14, 7)], [4, 3.6, 3.4], obs)
        bola(m, sx * 17.5, 10, 8, 4.4, 4.4, 4.4, obs)                                 # puño
        for k in range(24):                                                           # grillete
            a = math.tau * k / 24
            m.put(sx * 17.4 + math.cos(a) * 4, 17, 6.4 + math.sin(a) * 4, (90, 84, 110))
        for k in range(7):                                                            # cadena rota que cuelga
            y = 15.5 - k * 1.5
            if k % 2:
                m.box(sx * 21 - 0.5, y, 6.5, 1, 1.5, 0.7, (80, 74, 96))
            else:
                m.box(sx * 21 - 0.9, y, 6.2, 1.8, 1, 1.2, (100, 94, 120))
    pieza(m, "suelo")
    for _ in range(140):
        a, r = rnd.uniform(0, math.tau), 18 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[0] if rnd.random() < 0.7 else VIOLETA[3])
    return m


# ============================================================================= 8. Engendro del Velo (minijefe, manos del abismo)
# Una masa enorme de sombra que se arrastra apoyada en dos brazos larguísimos. De la espalda le brotan muchos brazos
# chicos que manotean hacia arriba. Corona de cuernos; una boca enorme de lado a lado y una docena de ojos rojos.
# Hace salir manos del abismo bajo el jugador.
def engendro_velo():
    m = nuevo()
    je.ESC = 1.25
    rnd = random.Random(66)
    piel = sombra_fn(9, 0.93)
    for sx in (-1, 1):                                                                # patas cortas y gruesas
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 7, 14, -6))
        tubo(m, [(sx * 7, 14, -6), (sx * 8.5, 7, -4), (sx * 8.5, 1, -2)], [4, 3.4, 3], piel)
        for g in (-1, 0, 1):
            cono(m, (sx * 8.5, 1, 0), (sx * 8.5 + g * 1.6, 0.3, 3.4), 0.9, HUESO[1], r1=0.25)
    pieza(m, "torso", (0, 16, -4))
    bola(m, 0, 20, -6, 11, 9, 10, piel)                                               # masa del cuerpo
    bola(m, 0, 27, 1, 9.5, 8, 8, piel)                                                # pecho echado adelante
    pieza(m, "espalda", (0, 28, -8))
    for k in range(9):                                                                # brazos chicos que manotean
        a = rnd.uniform(-1.2, 1.2)
        b = (math.sin(a) * 8, 26 + rnd.uniform(0, 4), -10 + rnd.uniform(-2, 2))
        p1 = (b[0] * 1.3, b[1] + rnd.uniform(6, 10), b[2] - rnd.uniform(2, 4))
        p2 = (p1[0] * 1.15 + rnd.uniform(-2, 2), p1[1] + rnd.uniform(4, 7), p1[2] + rnd.uniform(-2, 2))
        tubo(m, [b, p1, p2], [1.3, 1.0, 0.8], piel)
        for g in range(3):
            cono(m, p2, (p2[0] + (g - 1) * 1.2, p2[1] + 2.4, p2[2] + 0.6), 0.4,
                 lambda x, y, z, yy=p2[1]: VIOLETA[1] if y > yy + 1.6 else SOMBRA[2], r1=0.12)
    pieza(m, "cabeza", (0, 30, 6))
    bola(m, 0, 32, 10, 7, 6, 5.5, piel)
    for k in range(7):                                                                # corona de cuernos
        a = math.radians(-70 + k * 23)
        tubo(m, curva((math.sin(a) * 5.5, 37, 9 - abs(k - 3) * 0.6), (math.sin(a) * 8, 42, 8), (math.sin(a) * 7, 46 + (3 - abs(k - 3)), 5), 8),
             [1.2 - i * 0.12 for i in range(9)], HUESO[2] if k % 2 else HUESO[1])
    for x in range(-6, 7):                                                            # boca enorme de lado a lado
        y = 29 + abs(x) * 0.35
        for dy in (0, 1, 2):
            m.put(x, y - dy, 14.8, ROJO[2] if dy == 1 else NEGRO)
        if x % 2 == 0:
            cono(m, (x, y + 0.5, 15), (x, y - 1.8, 15.3), 0.5, HUESO[0], r1=0.15)
            cono(m, (x + 1, y - 2.6, 15), (x + 1, y - 0.6, 15.3), 0.45, HUESO[0], r1=0.15)
    for (x, y) in ((-4.5, 35), (-2, 36.2), (1, 36.4), (4, 35.2), (-5.5, 33), (5.6, 33.2), (-3, 33.6), (2.6, 34), (0, 34.2),
                   (-6.4, 36.4), (6.2, 36.6), (-0.6, 37.8)):
        m.box(x - 0.5, y, 13.8 - abs(x) * 0.2, 1, 1, 1, ROJO[0])                     # una docena de ojos rojos
    for sx in (-1, 1):                                                                # brazos larguísimos de apoyo
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 9, 28, 2))
        codo = (sx * 15, 18, 6)
        mano = (sx * 14, 1.5, 12)
        tubo(m, [(sx * 9, 28, 2), codo, mano], [3.4, 2.8, 2.6], piel)
        for g in range(4):
            a = math.radians(-50 + g * 33)
            cono(m, mano, (mano[0] + sx * math.sin(a) * 4, 0.3, mano[2] + 3 + math.cos(a) * 2), 0.9,
                 lambda x, y, z: VIOLETA[1] if y < 1 else HUESO[0], r1=0.2)
    pieza(m, "suelo")
    for _ in range(120):                                                              # la sombra que deja en el suelo
        a, r = rnd.uniform(0, math.tau), 20 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[3])
    return m


# ============================================================================= 1b. Umbrito (el tierno: el "Poring" de la sombra)
# El primer monstruo de cada zona es el tierno (como el Escarchito en el hielo). Una bolita de sombra blanda, violeta
# oscuro y brillante como gelatina, con ojazos enormes y brillosos, cachetes rosados y una sonrisita. Tiene dos
# alitas de murciélago chiquititas en vez de orejas (las agita cuando está contento) y arriba un mechón de humo violeta
# que se le enrosca. Rebota. No ataca si no lo molestan.
def umbrito():
    m = nuevo()
    rnd = random.Random(7)
    PIEL = [(92, 54, 150), (74, 42, 126), (110, 68, 176), (60, 34, 104)]

    def piel(x, y, z):
        if math.dist((x, y, z), (-3, 11, 4)) < 2.2:
            return (236, 214, 255)                                                    # el brillo de gelatina
        if math.dist((x, y, z), (-3.5, 10.2, 4.6)) < 3.4:
            return (170, 128, 226)
        if y < 3:
            return PIEL[3]                                                            # más oscuro abajo
        return PIEL[2] if y > 9 else (PIEL[0] if h(x, y, z, 1) > 0.15 else PIEL[1])   # liso, como gelatina
    pieza(m, "cuerpo", (0, 0, 0))
    bola(m, 0, 6.6, 0, 7.6, 6.8, 7.2, piel)
    bola(m, 0, 2.2, 0, 8.2, 2.4, 7.8, piel)                                         # base blandita
    pieza(m, "ojos", (0, 7.5, 6.5))
    def pintar(x, y, col):
        """Pinta el vóxel de la piel que da al frente en (x, y) (así la cara queda pegada a la bolita)."""
        X, Y = math.floor(x), math.floor(y)
        zs = [k[2] for k in m.v if k[0] == X and k[1] == Y]
        if zs:
            m.v[(X, Y, max(zs))] = col
    for sx in (-1, 1):                                                                # ojazos: grandes, oscuros y brillosos
        cx = 3 if sx > 0 else -4
        for x in range(0, 3):
            for y in range(5, 10):
                if (x in (0, 2)) and y in (5, 9):
                    continue                                                          # esquinas redondeadas
                pintar(cx + x, y, (36, 14, 62))
        pintar(cx, 8, BLANCO); pintar(cx, 7, BLANCO); pintar(cx + 1, 8, BLANCO)       # brillito grande
        pintar(cx + 2, 6, (200, 170, 255))                                            # brillito chico
    pieza(m, "cuerpo")
    for sx in (-1, 1):                                                                # cachetes rosados
        for x in (0, 1):
            pintar((6 if sx > 0 else -7) + x, 4, (240, 130, 200))
    for x, y in ((-2, 3), (-1, 2), (0, 2), (1, 3)):                                   # sonrisita
        pintar(x, y, (40, 16, 60))
    for sx in (-1, 1):                                                                # alitas de murciélago
        pieza(m, "oreja_i" if sx < 0 else "oreja_d", (sx * 5.2, 11, 0))
        for i in range(5):
            for j in range(4 - i // 2):
                y = 11 + j + i * 0.6
                col = (150, 90, 210) if (i + j) % 3 else (50, 28, 84)
                m.put(sx * (5.2 + i), y, -0.5 + (i % 2) * 0.5, col)
        for i in range(3):                                                            # la "punta" de cada dedo del ala
            m.put(sx * (6.0 + i * 1.6), 14 + i * 0.4 - (i % 2), -0.5, (50, 28, 84))
    pieza(m, "mechon", (0, 13, 0))
    pts = curva((0, 13, 0), (2.4, 16.5, -1), (-0.6, 19, 0.6), 10)                     # mechón de humo que se enrosca
    tubo(m, pts, [1.6 - i * 0.12 for i in range(len(pts))], lambda x, y, z: (200, 150, 255) if y > 16.5 else (140, 90, 220))
    pieza(m, "suelo")
    for _ in range(26):                                                               # sombrita que deja
        a, r = rnd.uniform(0, math.tau), rnd.uniform(7, 10)
        m.put(math.cos(a) * r, 0, math.sin(a) * r * 0.9, (40, 22, 64))
    return m


# ============================================================================= 4b. Doliente (rediseño: segador de almas, estilo dementor)
# Una aparición alta que flota, envuelta en una túnica podrida hecha jirones que flamean hacia atrás como si siempre
# hubiera viento; los jirones se deshacen en humo negro. La capucha es enorme y profunda: adentro no hay cara, solo
# oscuridad, dos puntitos de luz muy al fondo y una mandíbula de hueso que asoma. Una mano larguísima, gris y podrida,
# se estira hacia adelante con dedos que parecen ramas (te chupa el alma); con la otra lleva una guadaña negra con el
# filo violeta. Donde pasa se apaga la luz. Lanza orbes de pena que ciegan.
def doliente_segador():
    VIOLETA = [(255, 200, 170), (255, 40, 40), (220, 24, 30), (150, 12, 20), (90, 6, 12)]   # aquí el brillo es el rojo del sello
    m = nuevo()
    je.ESC = 1.4
    rnd = random.Random(33)
    TUN = [(22, 18, 28), (32, 26, 40), (14, 12, 20), (44, 36, 54)]

    def tunica(x, y, z):
        if h(x, y, z, 17) > 0.95:
            return (120, 10, 20)                                                      # manchas de sangre seca
        if h(x, y, z, 18) > 0.93:
            return (60, 58, 66)                                                       # polvo gris
        return TUN[int(h(x, y, z, 3) * 3.99)]
    PODRIDO = [(110, 112, 104), (84, 86, 80), (132, 130, 120), (64, 66, 62)]
    podrido = lambda x, y, z: PODRIDO[int(h(x, y, z, 6) * 3.99)]
    pieza(m, "cuerpo", (0, 30, 0))
    bola(m, 0, 30, -0.5, 5.2, 3.4, 4.0, tunica)                                      # hombros huesudos, encorvado
    bola(m, 0, 26, -1, 4.4, 4.0, 3.4, tunica)
    pieza(m, "manto", (0, 30, 0))
    for y in range(14, 31):                                                           # túnica: cae y se ensancha
        r = 3.6 + (31 - y) * 0.23
        n = int(r * 8)
        for k in range(n):
            a = math.tau * k / n
            pl = math.sin(a * 6 + y * 0.2) * 0.5
            m.put(math.cos(a) * (r + pl), y, math.sin(a) * (r + pl) * 0.85 - (31 - y) * 0.12, tunica(a * 9, y, k))
    pieza(m, "faldon", (0, 14, -2))
    for k in range(26):                                                               # jirones que flamean hacia atrás
        a = math.tau * k / 26
        if math.cos(a - math.pi / 2) > 0.55 and k % 2:
            continue                                                                  # adelante, menos jirones
        b = (math.cos(a) * 6.6, 14, math.sin(a) * 5.6 - 2)
        largo = rnd.uniform(8, 16)
        atras = (b[0] * 1.3 + rnd.uniform(-2, 2), rnd.uniform(1, 6), b[2] - largo * 0.8 - 3)
        medio = (b[0] * 1.15, b[1] - 4, (b[2] + atras[2]) / 2 + rnd.uniform(-1, 2))
        pts = curva(b, medio, atras, 12)
        for i, p in enumerate(pts):
            if i > 8 and h(k, i, 0, 21) > 0.55:
                continue                                                              # se deshacen en la punta
            ancho = 1.1 - i * 0.06
            for t in (-1, 0, 1):
                m.put(p[0] + t * ancho * math.sin(a), p[1], p[2] - t * ancho * math.cos(a) * 0.3, tunica(p[0], p[1], k * 3 + t))
    pieza(m, "cabeza", (0, 32, 0))
    bola(m, 0, 35, 0.8, 4.8, 5.2, 4.6, tunica)                                       # capucha enorme
    cono(m, (0, 38, -1), (0, 41, -5.5), 3.0, tunica, r1=0.6)                          # punta caída hacia atrás
    for k in range(14):                                                               # borde deshilachado de la capucha
        a = math.radians(-80 + k * 12.3)
        b = (math.sin(a) * 4.4, 31.5 - abs(math.sin(a)) * 1.2, 4.6 + math.cos(a) * 1.4)
        m.put(b[0], b[1], b[2], TUN[3]); m.put(b[0], b[1] - 1 - (k % 3), b[2], TUN[0])
    bola(m, 0, 34.5, 3.6, 3.2, 3.8, 2.6, (2, 2, 4))                                  # el vacío
    m.put(-1.1, 35.6, 5.0, (255, 40, 40)); m.put(1.0, 35.4, 5.0, (255, 40, 40))   # dos puntitos al fondo
    for x in range(-2, 3):                                                            # mandíbula de hueso que asoma
        m.put(x, 32.0, 5.4, HUESO[1])
        if x % 2 == 0:
            m.put(x, 32.8, 5.5, HUESO[0])
    # brazo izquierdo: se estira hacia adelante con la mano podrida de dedos larguísimos
    pieza(m, "brazo_i", (-4.4, 30, 0.5))
    codo = (-6.6, 28, 6)
    mano = (-5.4, 28.5, 13)
    tubo(m, [(-4.4, 30, 0.5), codo, (codo[0] + 0.4, codo[1], codo[2] + 2.5)], [2.0, 2.4, 2.6], tunica)   # manga ancha
    for k in range(6):                                                                # jirones que cuelgan de la manga
        cono(m, (codo[0] - 1.5 + k * 0.6, codo[1] - 1.5, codo[2] + 2), (codo[0] - 2 + k * 0.8, codo[1] - 6 - k % 3, codo[2] + 0.5), 0.5, TUN[k % 4], r1=0.2)
    tubo(m, [(codo[0] + 0.4, codo[1], codo[2] + 2.5), mano], [0.8, 0.7], podrido)
    bola(m, mano[0], mano[1], mano[2], 1.3, 0.8, 1.2, podrido)
    for g in range(5):                                                                # dedos-rama de tres falanges
        a = math.radians(-50 + g * 25)
        p1 = (mano[0] + math.sin(a) * 2.2, mano[1] + 0.3 - abs(g - 2) * 0.2, mano[2] + 1 + math.cos(a) * 1.6)
        p2 = (p1[0] + math.sin(a) * 1.6, p1[1] - 0.8, p1[2] + 1.8)
        p3 = (p2[0] + math.sin(a) * 0.8, p2[1] - 1.6, p2[2] + 1.0)
        tubo(m, [mano, p1, p2, p3], [0.45, 0.4, 0.32, 0.2], podrido)
        m.put(*p3, (40, 36, 40))                                                      # uña negra
    # brazo derecho: sostiene la guadaña
    pieza(m, "brazo_d", (4.4, 30, 0.5))
    codo = (7, 24, 3)
    mano = (7.4, 20, 6)
    tubo(m, [(4.4, 30, 0.5), codo, (codo[0], codo[1] - 1.5, codo[2] + 1.5)], [2.0, 2.4, 2.6], tunica)
    tubo(m, [(codo[0], codo[1] - 1.5, codo[2] + 1.5), mano], [0.8, 0.7], podrido)
    bola(m, mano[0], mano[1], mano[2], 1.2, 1.2, 1.1, podrido)
    pieza(m, "guadana", mano)
    MAD = [(30, 22, 26), (44, 32, 36), (20, 14, 18)]
    asta_a, asta_b = (7.4, 3, 7.5), (7.4, 44, 3)
    tubo(m, curva(asta_a, (7.8, 24, 7.6), asta_b, 20), [0.7] * 21, lambda x, y, z: (VIOLETA[2] if h(x, y, z, 30) > 0.9 else MAD[int(h(x, y, z, 31) * 2.99)]))
    hoja = curva(asta_b, (7.4, 49, -8), (7.4, 37, -19), 26)                           # hoja curva hacia atrás
    for i, p in enumerate(hoja):
        ancho = 3.6 * math.sin(i / 26 * math.pi) + 0.4
        for t in range(int(ancho * 2) + 1):
            q = (p[0], p[1] - t * 0.5, p[2] + t * 0.15)
            filo = t == 0
            m.put(*q, VIOLETA[1] if filo else ((70, 68, 80) if h(i, t, 0, 7) > 0.5 else (50, 48, 60)))
    pieza(m, "fuera")
    for _ in range(140):                                                              # humo negro que se le cae y se arrastra
        a, r = rnd.uniform(0, math.tau), rnd.uniform(5, 14)
        y = rnd.uniform(0, 12) * rnd.random()
        m.put(math.cos(a) * r, y, math.sin(a) * r - 4, TUN[3] if rnd.random() < 0.7 else (110, 10, 18))
    for _ in range(40):                                                               # motas de alma que le giran alrededor
        a = rnd.uniform(0, math.tau); r = rnd.uniform(7, 12)
        m.put(math.cos(a) * r, rnd.uniform(16, 42), math.sin(a) * r, (255, 40, 40) if rnd.random() < 0.5 else (150, 12, 20))
    return m


# ============================================================================= 7b. Gólem Abismal (rediseño del gólem de oscuridad)
# Un gólem hecho de rocas de obsidiana que NO se tocan: cada pedazo flota separado de los otros y los une energía del
# abismo (hilos y cadenas de luz violeta) que se ve por las rendijas. En el pecho, entre las placas, gira un agujero
# negro con un anillo de luz. Los hombros son enormes, con púas de obsidiana; los antebrazos llevan grilletes de
# energía y terminan en garras. La cabeza es un monolito hundido entre los hombros con una sola rendija de luz y una
# corona de esquirlas que flotan. De la espalda le salen crestas de obsidiana como una cordillera. El suelo se le
# agrieta en violeta. Muy lento y muy pesado.
def golem_abismal():
    VIOLETA = [(255, 200, 170), (255, 40, 40), (220, 24, 30), (150, 12, 20), (90, 6, 12)]   # aquí el brillo es el rojo del sello
    m = nuevo()
    je.ESC = 1.5
    rnd = random.Random(77)

    def obs(x, y, z):
        if h(x, y, z, 23) > 0.995:
            return VIOLETA[2]                                                         # vetas que brillan
        f = (math.floor(x / 3) * 5 + math.floor(y / 3) * 3 + math.floor(z / 3) * 7) % 4
        return [OBSIDIANA[1], OBSIDIANA[2], (34, 30, 52), (52, 46, 74)][f]            # facetas de obsidiana

    def bloque(cx, cy, cz, rx, ry, rz, fn=None, p=3.0):
        """Bloque de piedra de cantos gastados (superelipsoide) con los filos mordidos."""
        e = je.ESC
        fn = fn or obs
        cx, cy, cz, rx, ry, rz = cx * e, cy * e, cz * e, rx * e, ry * e, rz * e
        for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
            for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
                for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                    d = abs((x - cx) / rx) ** p + abs((y - cy) / ry) ** p + abs((z - cz) / rz) ** p
                    if d <= 1 - 0.18 * h(x // 2, y // 2, z // 2, 60):
                        m.v[(x, y, z)] = fn(x / e, y / e, z / e)

    def roca(c, r, esc=(1, 1, 1)):
        """Pedazo irregular: dos o tres bloques apretados y torcidos."""
        for i in range(3):
            o = (rnd.uniform(-0.3, 0.3) * r, rnd.uniform(-0.25, 0.25) * r, rnd.uniform(-0.3, 0.3) * r)
            k = rnd.uniform(0.65, 0.9)
            bloque(c[0] + o[0], c[1] + o[1], c[2] + o[2], r * k * esc[0], r * k * esc[1], r * k * esc[2])

    def energia(a, b, r=0.45):
        tubo(m, [a, b], [r, r], lambda x, y, z: VIOLETA[0] if h(x, y, z, 50) > 0.6 else VIOLETA[2])

    def runa(cx, cy, z, tam):
        for (dx, dy) in ((0, 0), (0, 1), (0, 2), (1, 2), (-1, 1)):
            m.put(cx + dx * tam * 0.5, cy + dy * tam * 0.5, z, VIOLETA[0] if dy % 2 else VIOLETA[1])

    for sx in (-1, 1):                                                                # piernas: tres pedazos que flotan
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 7, 18, 0))
        roca((sx * 7.5, 14, 0.5), 4.6, (1, 1.1, 1))                                   # muslo
        roca((sx * 7.8, 6.6, 1.5), 4.0, (1, 1.0, 1))                                  # canilla
        bloque(sx * 7.8, 1.8, 2.5, 4.6, 1.8, 6.0, p=4)                               # pie losa
        for g in (-1, 0, 1):
            cono(m, (sx * 7.8 + g * 2.2, 1.2, 7), (sx * 7.8 + g * 2.8, 0.5, 10.5), 1.0, OBSIDIANA[3], r1=0.2)
        energia((sx * 7.5, 10.4, 0.8), (sx * 7.8, 9.6, 1.4)); energia((sx * 7.8, 3.6, 2), (sx * 7.8, 2.9, 2.2))
    pieza(m, "torso", (0, 20, 0))
    roca((0, 21.5, -0.5), 6.5, (1.4, 0.7, 1.0))                                       # cadera
    energia((-3, 24.5, 0), (-3, 26.5, 0)); energia((3, 24.5, 0), (3, 26.5, 0))
    # pecho: placas separadas alrededor del agujero negro
    for (cx, cy, rx, ry) in ((-7.4, 34.5, 5, 4.6), (7.4, 34.5, 5, 4.6), (-6.2, 27.8, 4.6, 3), (6.2, 27.8, 4.6, 3), (0, 40.6, 7, 2.6)):
        bloque(cx, cy, 2, rx, ry, 5.2)
    bloque(0, 32, -3.5, 10, 8, 4.6)                                                   # espalda maciza
    bola(m, 0, 32.5, 4.5, 3.8, 3.8, 2.8, lambda x, y, z: (250, 240, 255) if math.dist((x, y), (0, 32.5)) < 1.0 else (6, 0, 12))   # agujero negro
    for k in range(64):                                                               # anillo de luz que gira (el disco)
        a = math.tau * k / 64
        r = 5.2 + (k % 2) * 0.6
        m.put(math.cos(a) * r, 32.5 + math.sin(a) * r * 0.45, 5.5 + math.sin(a) * 1.2, (255, 200, 170) if k % 3 == 0 else (255, 40, 40))
    for (a, b) in (((-3.5, 31, 5), (-1.8, 32, 4.5)), ((3.5, 31, 5), (1.8, 32, 4.5)), ((0, 37.5, 5), (0, 35.5, 4.6)), ((0, 26, 5), (0, 29.5, 4.6))):
        energia(a, b, 0.4)                                                            # hilos que lo sujetan
    for k in range(7):                                                                # crestas de obsidiana en la espalda
        x = (k - 3) * 2.8
        cono(m, (x, 36 - abs(k - 3) * 1.5, -6), (x * 1.2, 48 - abs(k - 3) * 3, -11), 2.0 - abs(k - 3) * 0.2,
             lambda xx, yy, zz, top=48 - abs(k - 3) * 3: VIOLETA[2] if yy > top - 1.5 else OBSIDIANA[2], r1=0.3)
    for sx in (-1, 1):                                                                # hombreras enormes con púas
        roca((sx * 13.5, 40, 0), 5.6, (1.1, 0.9, 1.1))
        for j in range(3):
            cono(m, (sx * (12 + j * 1.8), 44, -1 + j), (sx * (14 + j * 3.2), 52 - j * 2.5, -3 + j * 0.5), 1.5,
                 lambda xx, yy, zz: VIOLETA[1] if yy > 48 else OBSIDIANA[3], r1=0.25)
    pieza(m, "cabeza", (0, 41, 4))
    bloque(0, 44.5, 5.5, 4.2, 5.0, 4.0, p=4)                                         # monolito hundido
    bloque(0, 40.2, 7.2, 3.2, 1.5, 2.6, p=4)                                         # mandíbula
    for sx in (-1, 1):
        cono(m, (sx * 3.6, 46, 5), (sx * 6.5, 49, 3), 1.2, OBSIDIANA[3], r1=0.3)      # cuernos cortos
    m.box(-3.2, 45, 9.4, 6.4, 1.2, 1, VIOLETA[0])                                     # rendija de luz
    m.box(-1.6, 45, 9.8, 3.2, 1.2, 1, BLANCO)
    pieza(m, "corona", (0, 52, 4))
    for k in range(9):                                                                # esquirlas que flotan sobre la cabeza
        a = math.radians(-160 + k * 40)
        b = (math.cos(a) * 5, 51 + math.sin(a) * 1.5, 4 + math.sin(a) * 3)
        cono(m, b, (b[0] * 1.2, b[1] + 3 + (k % 3), b[2] - 0.5), 0.9, lambda xx, yy, zz: VIOLETA[1] if yy > 53 else OBSIDIANA[3], r1=0.2)
    for sx in (-1, 1):                                                                # brazos: tres pedazos + garras
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 14, 38, 1))
        roca((sx * 16, 31, 2), 4.0, (0.9, 1.2, 0.9))                                  # brazo
        energia((sx * 14.6, 36, 1.5), (sx * 15.4, 34.5, 1.8))
        energia((sx * 16.4, 26.4, 3), (sx * 16.8, 24.6, 3.6))
        roca((sx * 17.5, 18.5, 5), 5.2, (1.0, 1.25, 1.0))                             # antebrazo macizo
        for k in range(30):                                                           # grillete de energía (muñeca)
            a = math.tau * k / 30
            m.put(sx * 17.5 + math.cos(a) * 4.0, 13.5, 6 + math.sin(a) * 4.0, VIOLETA[1] if k % 2 else VIOLETA[3])
        for k in range(6):                                                            # cadena de luz rota que cuelga
            m.box(sx * 22.6 - 0.5, 19 - k * 1.6, 5, 1, 1.2, 1, VIOLETA[2] if k % 2 else VIOLETA[1])
        runa(sx * 17.5 - 1, 16, 10.3, 2.4)
        mano = (sx * 17.5, 10, 7)
        bloque(mano[0], mano[1], mano[2], 3.4, 2.6, 3.4)
        for g in range(4):                                                            # garras de obsidiana
            a = math.radians(-45 + g * 30)
            cono(m, (mano[0] + sx * math.sin(a) * 2.4, mano[1] - 1.5, mano[2] + math.cos(a) * 2.4),
                 (mano[0] + sx * math.sin(a) * 3.8, mano[1] - 6.5, mano[2] + 2 + math.cos(a) * 3.4), 1.1,
                 lambda xx, yy, zz, yb=mano[1] - 5: VIOLETA[1] if yy < yb else OBSIDIANA[3], r1=0.2)
    SANGRE = [(255, 40, 40), (220, 24, 30), (170, 14, 22)]

    def chorro(x, y, z, largo, pieza_de):
        """Un hilo de sangre que chorrea hacia abajo y termina en una gota."""
        pieza(m, pieza_de)
        for t in range(int(largo / 0.6)):
            m.put(x + math.sin(t * 0.9) * 0.15, y - t * 0.6, z, SANGRE[0] if t % 3 else SANGRE[1])
        bola(m, x, y - largo - 0.4, z, 0.6, 0.8, 0.6, SANGRE[1])
    for (x, y, z, largo) in ((-3.2, 30.2, 7.2, 6), (2.6, 29.8, 7.0, 8), (0, 28.4, 6.6, 5), (-6.2, 31.4, 7.4, 4),
                             (5.8, 31.2, 7.4, 6), (-1.4, 38.6, 7.6, 3), (3.0, 39.0, 7.6, 4)):
        chorro(x, y, z, largo, "torso")                                               # le chorrea del pecho y del agujero
    chorro(-1.8, 44.4, 9.4, 3, "cabeza"); chorro(1.8, 44.4, 9.4, 4.5, "cabeza")         # lágrimas de sangre de la rendija
    for sx in (-1, 1):
        for g in range(4):                                                            # gotea de las garras
            a = math.radians(-45 + g * 30)
            chorro(sx * 17.5 + sx * math.sin(a) * 3.8, 3.6, 9 + math.cos(a) * 3.4, 2.2, "brazo_i" if sx < 0 else "brazo_d")
        chorro(sx * 16.6, 26, 5.8, 4, "brazo_i" if sx < 0 else "brazo_d")              # por las rendijas del brazo
        chorro(sx * 8.4, 10.4, 5.4, 4, "pierna_i" if sx < 0 else "pierna_d")
    pieza(m, "suelo")
    for k in range(7):                                                                # charcos de sangre en el suelo
        a = rnd.uniform(0, math.tau); r = rnd.uniform(3, 14)
        bola(m, math.cos(a) * r, 0.1, math.sin(a) * r, rnd.uniform(1.4, 3.0), 0.3, rnd.uniform(1.4, 3.0),
             lambda x, y, z: SANGRE[2] if h(x, y, z, 62) > 0.4 else SANGRE[1])
    for k in range(10):                                                               # grietas rojas en el suelo
        a = math.tau * k / 10 + rnd.uniform(-0.2, 0.2)
        r0 = rnd.uniform(4, 8)
        for t in range(int(rnd.uniform(8, 16))):
            r = r0 + t * 0.9
            m.put(math.cos(a + math.sin(t * 0.7) * 0.15) * r, 0, math.sin(a + math.sin(t * 0.7) * 0.15) * r, VIOLETA[2] if t % 3 else VIOLETA[1])
    for _ in range(120):
        a, r = rnd.uniform(0, math.tau), 20 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, OBSIDIANA[0])
    pieza(m, "fuera")
    for _ in range(8):                                                                # esquirlas y motas del abismo alrededor
        a = rnd.uniform(0, math.tau); r = rnd.uniform(16, 24)
        m.put(math.cos(a) * r, rnd.uniform(6, 50), math.sin(a) * r, VIOLETA[2] if rnd.random() < 0.6 else OBSIDIANA[3])
    return m


# ============================================================================= 3b. Marioneta Sin Dueño (distancia pura; reemplaza a la Linterna Hueca)
# Una muñeca de porcelana rota que flota colgando de hilos que suben hasta perderse en la oscuridad, como si alguien
# invisible la manejara desde arriba. La cabeza es enorme y está trizada; le falta un pedazo y adentro solo hay negro.
# Los ojos son dos huecos negros con un puntito rojo al fondo, y le chorrean lágrimas negras. La boca, cosida de oreja a
# oreja en una sonrisa. Pelo negro largo y lacio. Vestido negro de encaje hecho jirones. Brazos y piernas de porcelana
# con articulaciones de bola que cuelgan sueltos; le falta un zapato. Ladea la cabeza y te lanza agujas negras.
def marioneta():
    m = nuevo()
    je.ESC = 1.35
    rnd = random.Random(91)
    PORC = [(238, 232, 226), (222, 214, 208), (204, 196, 192)]
    porcelana = lambda x, y, z: PORC[int(h(x, y, z, 12) * 2.99)]
    ENC = [(18, 14, 22), (30, 24, 36), (12, 10, 16), (54, 40, 66)]
    encaje = lambda x, y, z: ENC[3] if h(x, y, z, 14) > 0.92 else ENC[int(h(x, y, z, 15) * 2.99)]
    HILO = (120, 112, 140)
    Y0 = 9                                                                            # flota: los pies no tocan el suelo
    for sx in (-1, 1):                                                                # piernas que cuelgan sueltas
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 1.6, Y0 + 9, 0))
        rod = (sx * 1.9, Y0 + 4.6, 0.6 + (0.8 if sx > 0 else 0))
        tubo(m, [(sx * 1.6, Y0 + 9, 0), rod], [0.9, 0.75], porcelana)
        bola(m, rod[0], rod[1], rod[2], 0.95, 0.95, 0.95, PORC[2])                    # rodilla de bola
        pie = (sx * 2.0, Y0 + 0.4, rod[2] - 0.4)
        tubo(m, [rod, pie], [0.7, 0.6], porcelana)
        if sx < 0:
            bola(m, pie[0], pie[1], pie[2] + 0.6, 0.9, 0.7, 1.4, (10, 8, 12))         # un zapato negro; el otro le falta
    pieza(m, "cuerpo", (0, Y0 + 12, 0))
    for y in range(int(Y0 + 7), int(Y0 + 15)):                                         # vestido: falda de jirones
        r = 1.6 + (Y0 + 15 - y) * 0.55
        n = int(r * 9)
        for k in range(n):
            a = math.tau * k / n
            if y < Y0 + 9 and h(k, y, 0, 16) > 0.55:
                continue
            m.put(math.cos(a) * r, y, math.sin(a) * r, encaje(a * 7, y, k))
    tubo(m, [(0, Y0 + 14, 0), (0, Y0 + 19, 0.2)], [2.0, 2.2], encaje)                   # torso de encaje
    for k in range(10):                                                               # cuello de encaje blanco sucio
        a = math.tau * k / 10
        m.put(math.cos(a) * 2.2, Y0 + 19.5, math.sin(a) * 2.2 + 0.2, (170, 160, 150) if k % 2 else (120, 112, 104))
    m.box(-0.5, Y0 + 17, 2.0, 1, 1, 1, ROJO[2])                                       # lazo rojo oscuro
    pieza(m, "cabeza", (0, Y0 + 20, 0.3))
    CAB = (0, Y0 + 25, 0.6)
    bola(m, CAB[0], CAB[1], CAB[2], 5.4, 5.6, 5.0, porcelana)                          # cabeza enorme de porcelana
    def pintar(x, y, col):
        """Pinta la porcelana que da al frente en (x, y) (medidas del dibujo): la cara queda pegada a la cabeza."""
        X, Y = math.floor(x * je.ESC), math.floor(y * je.ESC)
        zs = [k[2] for k in m.v if k[0] == X and k[1] == Y]
        if zs:
            m.v[(X, Y, max(zs))] = col
    PELO = [(14, 10, 16), (24, 18, 28), (8, 6, 10)]
    pelo = lambda x, y, z: PELO[int(h(x, y, z, 17) * 2.99)]
    bola(m, CAB[0], CAB[1] + 2.4, CAB[2] - 1.4, 5.5, 4.0, 4.4, pelo)                  # casco de pelo (atrás y arriba)
    for k in range(18):                                                               # pelo largo y lacio que cae por detrás
        a = math.radians(-100 + k * (200 / 17))
        base = (math.sin(a) * 5.0, CAB[1] + 2.0, CAB[2] - 1.6 - math.cos(a) * 3.0)
        largo = rnd.uniform(10, 16)
        tubo(m, [base, (base[0] * 1.15, base[1] - largo * 0.5, base[2] - 1.0), (base[0] * 1.1, base[1] - largo, base[2] - 0.6)],
             [0.8, 0.7, 0.5], pelo)
    for x in range(-4, 5):                                                            # flequillo recto
        m.box(x * 0.9 - 0.5, CAB[1] + 3.4, 4.0 - abs(x) * 0.25, 1, 1.6 + (x % 2) * 0.6, 1, PELO[x % 2])
    # la cara, pintada sobre la porcelana
    for (cx, cy) in ((3.2, CAB[1] + 1.6), (3.6, CAB[1] + 0.8), (2.8, CAB[1] + 0.8), (3.2, CAB[1]), (3.6, CAB[1] + 1.6)):
        pintar(cx, cy, NEGRO)                                                         # el pedazo que le falta
    for t in range(9):                                                                # grietas
        pintar(2.4 - t * 0.5, CAB[1] + 1.8 - t * 0.6 + (t % 2) * 0.3, (60, 54, 62))
    for sx in (-1, 1):                                                                # ojos: huecos negros con un puntito rojo
        ox = sx * 1.9
        for x in (-0.6, 0.4):
            for y in (-0.6, 0.4, 1.2):
                pintar(ox + x, CAB[1] + 0.4 + y, NEGRO)
        pintar(ox, CAB[1] + 0.6, ROJO[0])
        for y in range(5):                                                            # lágrimas negras que chorrean
            pintar(ox + (0.4 if sx > 0 else -0.4), CAB[1] - 0.8 - y * 0.75, NEGRO if y % 2 == 0 else (50, 16, 60))
    for x in range(-4, 5):                                                            # boca cosida de oreja a oreja
        y = CAB[1] - 2.8 + (x * x) * 0.08
        pintar(x * 0.8, y, (110, 14, 30))
        if x % 2 == 0:                                                                # puntadas
            pintar(x * 0.8, y + 0.75, (30, 20, 30)); pintar(x * 0.8, y - 0.75, (30, 20, 30))
    for sx in (-1, 1):                                                                # brazos de porcelana que cuelgan
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 2.4, Y0 + 18.4, 0.2))
        codo = (sx * 3.6, Y0 + 14.6, 1.0)
        mano = (sx * 4.2, Y0 + 10.6, 1.8)
        tubo(m, [(sx * 2.4, Y0 + 18.4, 0.2), codo], [0.7, 0.6], porcelana)
        bola(m, codo[0], codo[1], codo[2], 0.8, 0.8, 0.8, PORC[2])                    # codo de bola
        tubo(m, [codo, mano], [0.55, 0.5], porcelana)
        bola(m, mano[0], mano[1], mano[2], 0.8, 1.0, 0.6, porcelana)
        for g in range(3):                                                            # agujas negras entre los dedos
            cono(m, (mano[0], mano[1] - 0.5, mano[2]), (mano[0] + sx * (g - 1) * 0.8, mano[1] - 5.5, mano[2] + 1.5 + g * 0.4),
                 0.3, lambda x, y, z: VIOLETA[2] if h(x, y, z, 19) > 0.7 else (20, 18, 26), r1=0.1)
    pieza(m, "hilos", (0, Y0 + 40, 0))
    for p in ((-4.2, Y0 + 11.4, 1.8), (4.2, Y0 + 11.4, 1.8), (0, CAB[1] + 5.8, -1), (1.9, Y0 + 4.6, 1.4)):
        tope = (p[0] * 0.6 + rnd.uniform(-1, 1), Y0 + 44, p[2] * 0.5)                 # hilos que suben a la oscuridad
        for t in range(int((tope[1] - p[1]) / 0.6)):
            u = t * 0.6 / (tope[1] - p[1])
            q = (p[0] + (tope[0] - p[0]) * u, p[1] + (tope[1] - p[1]) * u, p[2] + (tope[2] - p[2]) * u)
            if u < 0.85 or h(t, 0, 0, 20) > 0.5:
                m.put(q[0], q[1], q[2], HILO if u < 0.5 else (96, 86, 116))
    pieza(m, "suelo")
    for _ in range(60):                                                               # su sombra en el suelo
        a, r = rnd.uniform(0, math.tau), 5 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[3])
    pieza(m, "fuera")
    for _ in range(16):                                                               # motas de sombra que caen de los hilos
        m.put(rnd.uniform(-6, 6), rnd.uniform(12, 50), rnd.uniform(-4, 4), VIOLETA[3])
    return m


# ============================================================================= 1c. Lunito (el tierno de la Sombra; reemplaza al Umbrito)
# Una nubecita de noche, chiquita y esponjosa, color índigo, con estrellitas que le brillan adentro. Duerme siempre:
# lleva un gorro de dormir a rayas, caído hacia un lado, con una estrella de pompón. Ojazos brillosos, cachetes rosados
# y una sonrisa con un colmillito violeta (es de la oscuridad, pero no muerde fuerte). Bracitos de nube. Flota un
# poquito sobre el suelo y deja caer polvito de estrellas. Solo ataca si lo molestan: un cabezazo.
def lunito():
    m = nuevo()
    je.ESC = 1.4
    rnd = random.Random(17)
    Y0 = 3.0

    def nube(x, y, z):
        if h(x, y, z, 30) > 0.985:
            return (255, 246, 200)                                                    # estrellitas adentro
        if y > Y0 + 10.5:
            return (104, 94, 186)                                                     # arriba más claro
        return (72, 62, 150) if y > Y0 + 4 else (56, 46, 122)
    pieza(m, "cuerpo", (0, Y0, 0))
    bola(m, 0, Y0 + 6.6, 0.8, 6.6, 5.2, 5.8, nube)                                    # el cuerpo (la cara va aquí)
    for (x, y, z, r) in ((-5.6, 5.0, -0.2, 3.4), (5.6, 5.0, -0.2, 3.4), (-3.4, 10.6, -0.8, 3.6), (1.4, 12.0, -1.0, 3.8),
                         (5.0, 10.0, -0.8, 2.8), (-6.4, 8.6, -1.2, 2.6), (0, 3.0, 0, 4.4)):
        bola(m, x, Y0 + y, z, r, r * 0.92, r, nube)                                    # los bultitos de nube

    def pintar(x, y, col):
        """Pinta la piel que da al frente en la celda (x, y) del dibujo (todos los vóxeles que le tocan)."""
        e = je.ESC
        for X in range(math.floor(x * e), max(math.floor(x * e) + 1, math.floor((x + 1) * e))):
            for Y in range(math.floor((y + Y0) * e), max(math.floor((y + Y0) * e) + 1, math.floor((y + Y0 + 1) * e))):
                zs = [k[2] for k in m.v if k[0] == X and k[1] == Y]
                if zs:
                    m.v[(X, Y, max(zs))] = col
    pieza(m, "ojos", (0, Y0 + 7.5, 6))
    for sx in (-1, 1):                                                                # ojazos brillosos (3 x 4)
        cx = 1 if sx > 0 else -4
        for x in range(0, 3):
            for y in range(5, 9):
                if x in (0, 2) and y in (5, 8):
                    continue
                pintar(cx + x, y, (20, 12, 46))
        pintar(cx, 7, BLANCO)                                                         # brillito
        pintar(cx + 2, 5, (190, 170, 255))                                            # reflejo
    pieza(m, "cuerpo")
    pintar(-6, 4, (244, 140, 200)); pintar(4, 4, (244, 140, 200))                     # cachetes
    for x, y in ((-2, 3), (-1, 2), (0, 2), (1, 3)):                                   # sonrisa
        pintar(x, y, (26, 14, 56))
    pintar(0, 1, (220, 180, 255))                                                     # colmillito violeta
    for sx in (-1, 1):                                                                # bracitos de nube
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 7.4, Y0 + 4.2, 1))
        bola(m, sx * 8.8, Y0 + 3.0, 1.8, 1.9, 1.7, 1.9, nube)
    pieza(m, "gorro", (1.0, Y0 + 14.2, -0.8))
    pts = curva((1.0, Y0 + 14.2, -0.8), (3.0, Y0 + 20.0, -1.4), (8.4, Y0 + 18.4, -1.0), 16)   # gorro de dormir caído
    def raya(x, y, z):
        i = min(range(len(pts)), key=lambda k: (pts[k][0] - x) ** 2 + (pts[k][1] - y) ** 2 + (pts[k][2] - z) ** 2)
        return (120, 88, 196) if (i // 3) % 2 == 0 else (204, 182, 246)
    for i, p in enumerate(pts):
        r = 3.2 * (1 - i / 17) + 0.4
        bola(m, p[0], p[1], p[2], r, r, r, raya)                                     # a rayas
    for k in range(24):                                                               # borde peludito del gorro
        a = math.tau * k / 24
        m.put(1.0 + math.cos(a) * 3.6, Y0 + 14.0 + math.sin(a * 3) * 0.3, -0.8 + math.sin(a) * 3.3, (236, 228, 250))
    for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (0, 2), (-2, 0), (0, -2)):
        if abs(dx) + abs(dy) <= 2 and not (abs(dx) == 1 and abs(dy) == 1 and (dx + dy) == 0):
            m.put(9.2 + dx * 0.6, Y0 + 17.6 + dy * 0.6, -1.0, (255, 230, 120))        # estrella de pompón
    pieza(m, "suelo")
    for _ in range(50):                                                               # su sombrita (flota)
        a, r = rnd.uniform(0, math.tau), 6.5 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, (36, 28, 70))
    pieza(m, "fuera")
    for _ in range(10):                                                               # polvito de estrellas que cae
        m.put(rnd.uniform(-6, 6), rnd.uniform(0.5, 2.5), rnd.uniform(-4, 4), (255, 244, 190))
    return m


# ============================================================================= 3c. Heraldo Cabrío (distancia pura; reemplaza a la Marioneta)
# El sacerdote del abismo. Flaco, altísimo, flota sobre un sello de cinco puntas que arde en rojo en el suelo.
# En vez de cabeza tiene un cráneo de macho cabrío, largo y pelado, con cuernos enormes enroscados, las cuencas
# vacías con un puntito rojo al fondo y los dientes al aire. Detrás del cráneo, una corona de clavos oxidados como un
# sol negro. Túnica negra con forros rojo sangre, rota en jirones abajo; por la abertura del pecho se le ven las
# costillas. Brazos largos y grises, de dedos larguísimos: en cada mano una vela negra que arde con fuego negro de centro
# rojo. Del cinto le cuelgan cadenas con ganchos. No camina: se desliza, rezando. Desde lejos te marca un sello en el
# suelo y de ahí sale una columna de fuego negro.
def heraldo_cabrio():
    m = nuevo()
    je.ESC = 1.35
    rnd = random.Random(666)
    NEGRO_T = [(16, 10, 14), (26, 16, 22), (10, 6, 10), (40, 22, 30)]
    tunica = lambda x, y, z: NEGRO_T[int(h(x, y, z, 40) * 3.99)]
    SANGRE = [(120, 10, 24), (86, 6, 18), (150, 20, 30)]
    sangre = lambda x, y, z: SANGRE[int(h(x, y, z, 41) * 2.99)]
    HUESO_V = [(214, 204, 182), (184, 172, 150), (150, 138, 118), (110, 100, 86)]
    hueso = lambda x, y, z: HUESO_V[int(h(x, y, z, 42) * 2.99)]
    GRIS = [(120, 124, 130), (98, 102, 108), (140, 142, 146)]
    piel = lambda x, y, z: GRIS[int(h(x, y, z, 43) * 2.99)]
    Y0 = 2.5                                                                          # flota sobre el sello
    pieza(m, "cuerpo", (0, Y0 + 22, 0))
    pieza(m, "faldon", (0, Y0 + 12, 0))
    for y in range(int(Y0), int(Y0 + 25)):                                             # túnica larga, rota abajo
        pieza(m, "faldon" if y < Y0 + 12 else "cuerpo")
        r = 3.4 + (Y0 + 25 - y) * 0.2
        n = int(r * 8)
        for k in range(n):
            a = math.tau * k / n
            if y < Y0 + 6 and h(k, y, 0, 44) > 0.5 - (Y0 + 6 - y) * 0.06:
                continue                                                              # jirones
            frente = math.cos(a - math.pi / 2)                                        # 1 = adelante (+Z)
            if frente > 0.93 and y > Y0 + 6:
                col = sangre(a, y, k)                                                 # la abertura forrada en rojo
            else:
                col = tunica(a * 9, y, k)
            m.put(math.cos(a) * r, y, math.sin(a) * r * 0.85, col)
    pieza(m, "cuerpo")
    for y in range(int(Y0 + 22), int(Y0 + 29)):                                        # costillas a la vista en el pecho
        for x in range(-2, 3):
            m.put(x, y, 3.2, hueso(x, y, 0) if y % 2 == 0 else (30, 10, 16))
    bola(m, 0, Y0 + 29.5, -0.5, 5.6, 2.8, 4.0, tunica)                                # hombros huesudos con capa
    for sx in (-1, 1):
        cono(m, (sx * 5, Y0 + 30.5, -0.5), (sx * 7.4, Y0 + 33.5, -1.5), 1.2, (54, 40, 40), r1=0.2)   # púas de los hombros
    for k in range(18):                                                               # cinto con cadenas y ganchos
        a = math.tau * k / 18
        m.put(math.cos(a) * 3.9, Y0 + 20.5, math.sin(a) * 3.4, (70, 62, 66))
    for i, (sx, largo) in enumerate(((-1, 9), (1, 12), (-0.4, 7))):
        pieza(m, "cadena%d" % i, (sx * 3.6, Y0 + 20, 2.4))
        for k in range(largo):
            y = Y0 + 19.4 - k * 1.2
            if k % 2:
                m.box(sx * 3.6 - 0.4, y, 2.6, 0.8, 1.2, 0.5, (88, 80, 84))
            else:
                m.box(sx * 3.6 - 0.6, y, 2.4, 1.2, 0.8, 0.9, (66, 60, 64))
        b = (sx * 3.6, Y0 + 19.4 - largo * 1.2, 2.6)                                  # gancho
        tubo(m, curva(b, (b[0], b[1] - 2.4, b[2] + 1.5), (b[0], b[1] - 1, b[2] + 2.6), 6), [0.5] * 7, (110, 96, 92))
    pieza(m, "cabeza", (0, Y0 + 31, 0.5))
    CR = (0, Y0 + 34.5, 2.6)
    bola(m, CR[0], CR[1], CR[2], 2.6, 2.6, 3.0, hueso)                                # cráneo de macho cabrío
    tubo(m, [(0, CR[1] - 0.3, CR[2] + 1.5), (0, CR[1] - 1.8, CR[2] + 6.4)], [2.0, 1.2], hueso)   # hocico largo
    for sx in (-1, 1):
        bola(m, sx * 1.3, CR[1] + 0.4, CR[2] + 2.2, 0.9, 1.0, 0.6, NEGRO)             # cuencas vacías
        m.put(sx * 1.3, CR[1] + 0.3, CR[2] + 2.9, ROJO[0])                            # el puntito rojo al fondo
        m.put(sx * 0.4, CR[1] - 1.6, CR[2] + 6.3, NEGRO)                              # fosas
    for k in range(6):                                                                # dientes al aire
        m.put(-1.0 + k * 0.4, CR[1] - 2.4 - (k % 2) * 0.4, CR[2] + 5.4 - k * 0.1, HUESO_V[0])
    for sx in (-1, 1):                                                                # cuernos enormes enroscados
        pts = []
        for t in range(30):
            u = t / 29
            ang = u * math.pi * 1.7
            r = 4.2 * (1 - u * 0.45)
            pts.append((sx * (2.0 + u * 4.0 + math.sin(ang) * 0.6 * r * 0.3), CR[1] + 1.6 + math.sin(ang) * r,
                        CR[2] - 1.0 - math.cos(ang) * r + r))
        tubo(m, pts, [1.5 - i * 0.045 for i in range(30)],
             lambda x, y, z: (40, 30, 26) if h(x, y, z, 45) > 0.75 else ((150, 130, 104) if (int(y * 2) % 2) else (120, 104, 84)))
    pieza(m, "halo", (0, CR[1], -2))
    for k in range(16):                                                               # corona de clavos oxidados (sol negro)
        a = math.tau * k / 16
        b = (math.cos(a) * 3.0, CR[1] + math.sin(a) * 3.0, -2.0)
        cono(m, b, (math.cos(a) * (7.5 + (k % 2) * 2), CR[1] + math.sin(a) * (7.5 + (k % 2) * 2), -2.6), 0.55,
             lambda x, y, z: (110, 50, 30) if h(x, y, z, 46) > 0.6 else (70, 34, 24), r1=0.15)
    for k in range(28):
        a = math.tau * k / 28
        m.put(math.cos(a) * 3.0, CR[1] + math.sin(a) * 3.0, -2.0, (60, 30, 22))
    for sx, alza in ((-1, True), (1, False)):                                         # brazos largos con velas negras
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 4.6, Y0 + 29, 0))
        if alza:
            codo, mano = (sx * 8, Y0 + 25, 3), (sx * 8.5, Y0 + 31, 6.5)                # una vela alzada
        else:
            codo, mano = (sx * 7, Y0 + 22, 2), (sx * 7.5, Y0 + 15, 5)                  # la otra abajo
        tubo(m, [(sx * 4.6, Y0 + 29, 0), codo], [1.8, 1.6], tunica)                    # manga
        tubo(m, [codo, mano], [0.6, 0.5], piel)
        for g in range(4):                                                            # dedos larguísimos
            m.box(mano[0] - 0.3 + (g - 1.5) * 0.5, mano[1] - 2.6, mano[2] + 0.3, 0.4, 2.8, 0.4, GRIS[1])
        vela = (mano[0], mano[1] + 0.4, mano[2] + 0.6)
        tubo(m, [vela, (vela[0], vela[1] + 3.6, vela[2])], [0.7, 0.7], (14, 10, 14))  # vela negra
        for d in range(4):                                                            # cera roja que chorrea
            m.put(vela[0] + (d - 1.5) * 0.4, vela[1] + 3.0 - d * 0.7, vela[2] + 0.7, SANGRE[0])
        bola(m, vela[0], vela[1] + 4.8, vela[2], 0.8, 1.4, 0.8, lambda x, y, z, yy=vela[1] + 4.8: (255, 60, 50) if y < yy else (10, 4, 12))
        cono(m, (vela[0], vela[1] + 5.4, vela[2]), (vela[0] + 0.3, vela[1] + 7.4, vela[2]), 0.6, (20, 6, 24), r1=0.1)   # fuego negro
    pieza(m, "suelo")
    SELLO = (255, 40, 40)
    for k in range(120):                                                              # el sello de cinco puntas que arde
        a = math.tau * k / 120
        m.put(math.cos(a) * 10, 0, math.sin(a) * 10, SELLO if k % 3 else ROJO[2])
        m.put(math.cos(a) * 8.6, 0, math.sin(a) * 8.6, ROJO[1])
    puntas = [(math.cos(math.pi / 2 + math.tau * k / 5) * 8.6, math.sin(math.pi / 2 + math.tau * k / 5) * 8.6) for k in range(5)]
    for k in range(5):                                                                # la estrella (de punta a punta salteada)
        a, b = puntas[k], puntas[(k + 2) % 5]
        for t in range(40):
            u = t / 39
            m.put(a[0] + (b[0] - a[0]) * u, 0, a[1] + (b[1] - a[1]) * u, SELLO)
    for k in range(12):                                                               # runas entre los círculos
        a = math.tau * k / 12
        m.put(math.cos(a) * 9.3, 0, math.sin(a) * 9.3, (255, 160, 120))
    pieza(m, "fuera")
    for _ in range(30):                                                               # brasas que suben del sello
        a, r = rnd.uniform(0, math.tau), rnd.uniform(3, 10)
        m.put(math.cos(a) * r, rnd.uniform(1, 18), math.sin(a) * r, (255, 80, 40) if rnd.random() < 0.6 else (60, 10, 14))
    return m


# ============================================================================= 2b. Sombrajo (rediseño): diablillo que corre en cuatro patas
# Un diablillo del tamaño de un perro chico que corre en cuatro patas como una araña con forma de hombre. La piel es
# carbón agrietado con brasas violeta-rojas en las grietas. No tiene ojos donde deberían estar: en la frente le brillan
# siete ojitos rojos en racimo. La boca se le abre de lado a lado y hacia los costados, con mandíbulas partidas y dientes
# como agujas. El espinazo le sobresale en una cresta de huesos; alitas de murciélago rotas; una cola larga como látigo
# con púas. Garras larguísimas. Andan en manada y chillan.
def sombrajo_v2():
    m = nuevo()
    je.ESC = 1.45
    rnd = random.Random(23)

    def carbon(x, y, z):
        v = h(x * 3.1, y * 3.1, z * 3.1, 50)
        if v > 0.95:
            return (255, 40, 40) if h(x, y, z, 51) > 0.35 else (255, 120, 80)          # grietas de brasa roja
        if v > 0.91:
            return (150, 14, 20)
        return [(26, 20, 26), (36, 28, 34), (18, 14, 18)][int(h(x, y, z, 52) * 2.99)]
    HUESO_S = [(200, 190, 170), (160, 150, 132)]
    for sx in (-1, 1):                                                                # patas de atrás, flexionadas
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 2.6, 8, -4))
        tubo(m, [(sx * 2.6, 8, -4), (sx * 4.4, 9.5, -7), (sx * 4.2, 4, -8), (sx * 4.0, 0.8, -6)], [1.5, 1.2, 0.9, 0.8], carbon)
        for g in (-1, 0, 1):
            cono(m, (sx * 4.0, 0.8, -5.5), (sx * 4.0 + g * 0.9, 0.2, -3.4), 0.45, HUESO_S[0], r1=0.12)
    pieza(m, "torso", (0, 8.5, -2))
    tubo(m, [(0, 8.5, -4.5), (0, 10, -1), (0, 10.8, 2.5)], [2.6, 2.9, 2.5], carbon)     # cuerpo bajo, encorvado
    for k in range(9):                                                                # cresta de huesos del espinazo
        z = -5 + k * 0.95
        cono(m, (0, 11.6 + math.sin(k / 8 * math.pi) * 1.2, z), (0, 13.4 + math.sin(k / 8 * math.pi) * 1.2, z - 1.0),
             0.45 + (k % 2) * 0.15, [(80, 70, 66), (60, 52, 50)][k % 2], r1=0.1)
    for sx in (-1, 1):                                                                # alitas de murciélago rotas
        pieza(m, "ala_i" if sx < 0 else "ala_d", (sx * 1.8, 12, -1))
        tubo(m, [(sx * 1.8, 12, -1), (sx * 5, 15.5, -2.5), (sx * 8, 14, -4)], [0.45, 0.4, 0.3], (40, 30, 36))
        for i in range(4):
            dedo = (sx * (5 + i * 1.0), 15.4 - i * 0.6, -2.5 - i * 0.5)
            fin = (sx * (5.5 + i * 1.4), 10 + i * 0.2, -3 - i * 0.6)
            tubo(m, [dedo, fin], [0.25, 0.2], (40, 30, 36))
            for t in range(8):                                                        # membrana con agujeros
                u = t / 7
                p = (dedo[0] + (fin[0] - dedo[0]) * u - sx * 0.7, dedo[1] + (fin[1] - dedo[1]) * u, dedo[2] + (fin[2] - dedo[2]) * u)
                if h(i, t, 0, 53) > 0.3:
                    m.put(p[0], p[1], p[2], (70, 30, 50))
    pieza(m, "cola", (0, 9, -5.5))
    pts = curva((0, 9, -5.5), (0, 13, -12), (3, 7, -17), 14)                            # cola látigo con púas
    tubo(m, pts, [0.9 - i * 0.045 for i in range(15)], carbon)
    for i in range(2, 14, 3):
        cono(m, pts[i], (pts[i][0], pts[i][1] + 1.2, pts[i][2] - 0.4), 0.3, HUESO_S[1], r1=0.1)
    cono(m, pts[-1], (4.2, 6, -19), 0.9, (255, 40, 40), r1=0.15)
    pieza(m, "cabeza", (0, 10.5, 3))
    bola(m, 0, 11.4, 6.4, 3.4, 3.0, 3.6, carbon)                                      # cabezota
    for sx in (-1, 1):                                                                # cuernos torcidos hacia atrás
        tubo(m, curva((sx * 1.8, 13.6, 5.4), (sx * 3.6, 16, 4.0), (sx * 3.0, 17.4, 1.6), 7), [0.8 - i * 0.08 for i in range(8)], (190, 180, 160))
    for (x, y) in ((0, 13.4), (-0.9, 13.0), (0.9, 13.0), (-1.6, 12.4), (1.6, 12.4), (-0.5, 14.0), (0.5, 14.0)):
        m.put(x, y, 9.6 - abs(x) * 0.6, ROJO[0])                                      # siete ojitos en racimo
    for x10 in range(-30, 31, 5):                                                     # sonrisa de oreja a oreja con agujas
        x = x10 / 10
        z = 9.4 - x * x * 0.35
        m.put(x, 10.2 - x * x * 0.05, z, (255, 40, 40))
        m.put(x, 10.9 - x * x * 0.05, z, (230, 222, 205))
        m.put(x, 9.5 - x * x * 0.05, z, (230, 222, 205))
    for sx in (-1, 1):                                                                # brazos de adelante con garras
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 2.4, 9.5, 2))
        codo = (sx * 5, 8.5, 3.5)
        mano = (sx * 4.4, 0.8, 5.5)
        tubo(m, [(sx * 2.4, 9.5, 2), codo, mano], [1.1, 0.9, 0.8], carbon)
        for g in range(4):
            a = math.radians(-40 + g * 27)
            cono(m, mano, (mano[0] + sx * math.sin(a) * 2.6, 0.2, mano[2] + 2.2 + math.cos(a) * 0.8), 0.4,
                 lambda x, y, z: (255, 40, 40) if y < 0.6 else HUESO_S[0], r1=0.1)
    pieza(m, "fuera")
    for _ in range(10):                                                               # chispas de brasa
        m.put(rnd.uniform(-4, 4), rnd.uniform(9, 16), rnd.uniform(-6, 4), (255, 40, 40))
    return m


# ============================================================================= 5b. Acechador del Umbral (rediseño)
# Altísimo y consumido, camina en pezuñas con las rodillas al revés. El cuello se le dobla hacia atrás y la cabeza es
# una máscara lisa de porcelana gris, sin cara, rajada al medio. La boca verdadera está en el pecho: se abre vertical
# como una flor, con hileras de dientes y una lengua larga que cuelga. Cuatro brazos: dos larguísimos que se arrastran,
# con dedos como hoces; dos chicos que se le abren el pecho. Le cuelgan tiras de piel y le gotea sombra.
# Clava las hoces en el suelo y te salen garras de sombra bajo los pies.
def acechador_v2():
    m = nuevo()
    je.ESC = 1.3
    rnd = random.Random(29)

    def piel(x, y, z):
        v = h(x, y, z, 54)
        if v > 0.95:
            return (255, 40, 40) if h(x, y, z, 57) > 0.4 else (170, 14, 22)           # grietas al rojo vivo
        return [(34, 28, 38), (46, 38, 52), (26, 20, 30), (58, 48, 64)][int(h(x, y, z, 55) * 3.99)]
    HUESO_A = [(210, 200, 182), (170, 160, 142)]
    for sx in (-1, 1):                                                                # patas de rodilla al revés con pezuña
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 3, 24, -1))
        tubo(m, [(sx * 3, 24, -1), (sx * 3.6, 16, 3.6), (sx * 3.4, 8, -3), (sx * 3.2, 1.6, 0)], [2.0, 1.4, 1.1, 1.0], piel)
        bola(m, sx * 3.2, 1.0, 0.6, 1.4, 1.1, 1.9, (20, 16, 20))                       # pezuña partida
        m.box(sx * 3.2 - 0.2, 0, 1, 0.4, 2, 1.6, (8, 6, 10))
    pieza(m, "torso", (0, 24, -1))
    tubo(m, [(0, 24, -1.5), (0, 31, -0.5), (0, 38, 1.5), (0, 43, 3)], [3.0, 3.8, 3.9, 3.0], piel)   # tronco consumido
    for y in range(26, 37, 2):                                                        # costillas marcadas a los lados
        for sx in (-1, 1):
            tubo(m, [(sx * 1.2, y, 3.0), (sx * 3.8, y - 0.6, 1.2), (sx * 3.4, y - 1, -2.2)], [0.4, 0.4, 0.35], HUESO_A[1])
    for k in range(8):                                                                # espinazo de púas
        cono(m, (0, 27 + k * 2, -3.2 + k * 0.6), (0, 29 + k * 2.4, -7.5 + k * 0.6), 0.8, HUESO_A[k % 2], r1=0.2)
    pieza(m, "boca", (0, 32, 4))
    for y in range(26, 40):                                                           # la boca del pecho, vertical
        t = (y - 26) / 13
        ancho = 2.6 * math.sin(t * math.pi)
        for x in range(-3, 4):
            if abs(x) <= ancho:
                z = 3.6 + math.sin(t * math.pi) * 0.8
                m.put(x, y, z, (255, 40, 40) if abs(x) < ancho * 0.45 else (170, 14, 22))
        for sx in (-1, 1):                                                            # labios abiertos como pétalos
            m.put(sx * (ancho + 0.8), y, 4.0 + math.sin(t * math.pi) * 1.2, (120, 10, 18))
        if y % 2 == 0:
            for sx in (-1, 1):                                                        # dos hileras de dientes
                cono(m, (sx * (ancho + 0.4), y, 4.6), (sx * (ancho * 0.2), y - 0.3, 5.0), 0.35, HUESO_A[0], r1=0.08)
    pts = curva((0, 28, 4.6), (0.6, 22, 7), (-0.4, 15, 6), 12)                        # lengua larga que cuelga
    tubo(m, pts, [0.9 - i * 0.05 for i in range(13)], (220, 30, 36))
    pieza(m, "cabeza", (0, 43, 3))
    tubo(m, [(0, 43, 3), (0, 45.5, 1.5)], [1.6, 1.4], piel)                            # cuello doblado hacia atrás
    bola(m, 0, 47.5, 0.2, 3.0, 3.8, 2.8, lambda x, y, z: (150, 146, 140) if h(x, y, z, 56) > 0.2 else (128, 124, 120))   # máscara lisa
    for t in range(12):                                                               # la raja al medio
        m.put(0.3 * math.sin(t), 44.5 + t * 0.55, 3.0 - abs(t - 6) * 0.12, (255, 40, 40) if 3 < t < 9 else (14, 8, 12))
    for sx in (-1, 1):                                                                # brazos largos con dedos-hoz
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 3.8, 40, 2))
        codo = (sx * 8, 30, 4)
        mano = (sx * 8.6, 15, 7)
        tubo(m, [(sx * 3.8, 40, 2), codo, mano], [1.5, 1.2, 1.0], piel)
        for g in range(3):
            pts = curva(mano, (mano[0] + sx * (g - 1) * 1.4, mano[1] - 6, mano[2] + 3), (mano[0] + sx * (g - 1) * 2.2, mano[1] - 12, mano[2] + 1), 12)
            tubo(m, pts, [0.6 - i * 0.04 for i in range(13)], lambda x, y, z, ym=mano[1]: (255, 40, 40) if y < ym - 9 else HUESO_A[0])
        for k in range(3):                                                            # tiras de piel que cuelgan
            b = (codo[0] + sx * 0.6, codo[1] - k * 2.5, codo[2] - 0.8)
            tubo(m, [b, (b[0], b[1] - 4 - k, b[2] - 0.5)], [0.4, 0.2], (60, 40, 56))
        pieza(m, "brazo2_i" if sx < 0 else "brazo2_d", (sx * 3, 36, 3.5))             # bracitos que abren el pecho
        tubo(m, [(sx * 3, 36, 3.5), (sx * 5, 33, 6), (sx * 3.6, 31, 5.2)], [0.7, 0.6, 0.5], piel)
        for g in range(3):
            cono(m, (sx * 3.6, 31, 5.2), (sx * (3.2 - g * 0.3), 29.6 + g * 1.2, 4.6), 0.3, HUESO_A[0], r1=0.1)
    pieza(m, "fuera")
    for _ in range(40):                                                               # sombra que gotea
        m.put(rnd.uniform(-9, 9), rnd.uniform(0, 30) * rnd.random(), rnd.uniform(-4, 8), (30, 20, 40) if rnd.random() < 0.6 else (200, 20, 28))
    return m


# ============================================================================= 8b. Engendro del Velo (rediseño, minijefe)
# Una cabeza gigante tapada por un velo negro, que se arrastra apoyada en cuatro brazos humanos larguísimos. El velo
# está rasgado al frente y por el hueco se ve una boca redonda enorme, como de lamprea, con anillos de dientes que van
# hacia adentro y un brillo rojo al fondo. Alrededor de la boca, una docena de ojos rojos asoman por los agujeros del
# velo. Cuernos negros le atraviesan el velo como una corona. De la espalda le brotan brazos flacos que manotean hacia
# arriba como si quisieran salir. El velo arrastra por el suelo. Hace salir manos del abismo bajo el jugador.
def engendro_v2():
    m = nuevo()
    je.ESC = 1.2
    rnd = random.Random(61)
    VELO = [(16, 12, 18), (26, 20, 28), (10, 8, 12), (36, 28, 40)]
    velo = lambda x, y, z: ((255, 40, 40) if h(x * 2.7, y * 2.7, z * 2.7, 57) > 0.965 else VELO[int(h(x, y, z, 58) * 3.99)])   # venas rojas en el velo
    CARNE = [(74, 70, 82), (58, 54, 66), (92, 86, 98)]                                # carne gris azulada, de muerto
    carne = lambda x, y, z: CARNE[int(h(x, y, z, 59) * 2.99)]
    HUESO_E = [(220, 210, 190), (180, 168, 150)]
    for (sx, sz, nombre) in ((-1, 1, "brazo_i"), (1, 1, "brazo_d"), (-1, -1, "pierna_i"), (1, -1, "pierna_d")):
        b = (sx * 10, 26, sz * 6 - 2)                                                  # cuatro brazos humanos larguísimos
        pieza(m, nombre, b)
        codo = (sx * 19, 30, sz * 11 - 2)
        mano = (sx * 18, 1.5, sz * 15 - 1)
        tubo(m, [b, codo, mano], [2.2, 1.7, 1.4], carne)
        bola(m, codo[0], codo[1], codo[2], 2.0, 2.0, 2.0, carne)
        for g in range(5):                                                            # dedos abiertos en el suelo
            a = math.radians(-70 + g * 35) + (0 if sz > 0 else math.pi)
            p = (mano[0] + math.sin(a) * 3.6 * sx, 0.6, mano[2] + math.cos(a) * 3.6)
            tubo(m, [mano, p], [0.9, 0.6], carne)
            m.put(p[0], 0.4, p[2], (60, 50, 50))
    pieza(m, "torso", (0, 20, 0))
    bola(m, 0, 26, -2, 13, 11, 13, velo)                                              # la cabeza gigante bajo el velo
    for y in range(4, 20):                                                            # el velo que cae y arrastra
        r = 13.5 + (20 - y) * 0.35
        n = int(r * 7)
        for k in range(n):
            a = math.tau * k / n
            if math.cos(a - math.pi / 2) > 0.7:
                continue                                                              # adelante no cae (está rasgado)
            if y < 8 and h(k, y, 0, 60) > 0.55:
                continue
            m.put(math.cos(a) * r, y, math.sin(a) * r * 0.9 - 2, velo(a * 9, y, k))
    pieza(m, "cabeza", (0, 24, 8))
    for anillo in range(5):                                                           # boca de lamprea con anillos de dientes
        r = 7.0 - anillo * 1.3
        z = 10.8 - anillo * 1.2
        n = int(r * 7)
        for k in range(n):
            a = math.tau * k / n
            p = (math.cos(a) * r, 24 + math.sin(a) * r, z)
            m.put(*p, (200, 16, 24) if anillo else (255, 40, 40))
            if k % 2 == 0:
                cono(m, p, (math.cos(a) * (r - 1.4), 24 + math.sin(a) * (r - 1.4), z - 0.8), 0.35, HUESO_E[anillo % 2], r1=0.08)
    bola(m, 0, 24, 5.0, 4.2, 4.2, 1.4, lambda x, y, z: (255, 200, 160) if math.dist((x, y), (0, 24)) < 1.0 else ((255, 40, 40) if math.dist((x, y), (0, 24)) < 3.0 else (200, 16, 24)))   # la garganta al rojo vivo
    for k in range(32):                                                               # borde rasgado del velo alrededor
        a = math.tau * k / 32
        r = 8.0 + h(k, 0, 0, 61) * 1.6
        m.put(math.cos(a) * r, 24 + math.sin(a) * r, 11.4 - h(k, 1, 0, 61) * 0.8, VELO[3])
    for k in range(12):                                                               # una docena de ojos rojos por los agujeros
        a = math.tau * k / 12 + 0.13
        r = 10 + (k % 3) * 0.9
        p = (math.cos(a) * r, 24 + math.sin(a) * r * 0.85, 0)
        z = math.sqrt(max(0.0, 13 ** 2 - p[0] ** 2 - (p[1] - 26) ** 2 * (13 / 11) ** 2)) - 2 + 0.6
        m.box(p[0] - 0.6, p[1] - 0.6, z, 1.2, 1.2, 1, (10, 4, 8))
        m.put(p[0], p[1], z + 0.6, (255, 40, 40))
    for k in range(7):                                                                # cuernos que atraviesan el velo
        a = math.radians(-72 + k * 24)
        b = (math.sin(a) * 9, 34, math.cos(a) * 6 - 2)
        tubo(m, curva(b, (b[0] * 1.3, 42, b[2] - 1), (b[0] * 1.1, 48 + (3 - abs(k - 3)) * 1.5, b[2] - 4), 9),
             [1.6 - i * 0.15 for i in range(10)], lambda x, y, z: (14, 10, 14) if y < 44 else (40, 30, 34))
    pieza(m, "espalda", (0, 32, -8))
    for k in range(11):                                                               # brazos flacos que brotan y manotean
        a = rnd.uniform(-1.3, 1.3)
        b = (math.sin(a) * 9, 30 + rnd.uniform(0, 5), -9 + rnd.uniform(-3, 2))
        p1 = (b[0] * 1.35, b[1] + rnd.uniform(7, 11), b[2] - rnd.uniform(2, 4))
        p2 = (p1[0] * 1.1 + rnd.uniform(-2, 2), p1[1] + rnd.uniform(4, 7), p1[2] + rnd.uniform(-1, 2))
        tubo(m, [b, p1, p2], [1.1, 0.8, 0.6], carne)
        for g in range(4):
            cono(m, p2, (p2[0] + (g - 1.5) * 0.9, p2[1] + 2.2, p2[2] + 0.4), 0.3, CARNE[1], r1=0.1)
    pieza(m, "suelo")
    for _ in range(140):                                                              # la mancha que deja el velo
        a, r = rnd.uniform(0, math.tau), 22 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, SOMBRA[3])
    for k in range(8):                                                                # grietas rojas que se abren en el suelo
        a = math.tau * k / 8 + rnd.uniform(-0.2, 0.2)
        for t in range(int(rnd.uniform(10, 18))):
            r = 14 + t * 0.8
            m.put(math.cos(a + math.sin(t * 0.8) * 0.12) * r, 0, math.sin(a + math.sin(t * 0.8) * 0.12) * r, (255, 40, 40) if t % 4 else (200, 16, 24))
    pieza(m, "fuera")
    for _ in range(20):
        m.put(rnd.uniform(-18, 18), rnd.uniform(4, 40), rnd.uniform(-14, 14), (255, 40, 40))
    return m


# Altura de cada uno respecto al Maine Coon (propuesta; la decide el usuario).
TAMANO = {"Lunito": 0.45, "Sombrajo": 0.65, "Heraldo Cabrío": 1.4, "Doliente": 1.8, "Acechador del Umbral": 2.4,
          "Ojo del Abismo": 3.2, "Gólem Abismal": 3.8, "Engendro del Velo": 4.2}

# Guardados sin usar (primeras versiones): sombrajo, acechador, engendro_velo, brea_ojosa, umbrito, linterna_hueca, marioneta, doliente (la que llora), coloso_obsidiana.
MONSTRUOS = [
    ("Lunito", "nubecita dormilona · el tierno de la zona", "Flota; un cabezazo si lo molestan", lunito),
    ("Sombrajo", "diablillo en cuatro patas · rápido, en manada", "Salta y desgarra con garras y dientes", sombrajo_v2),
    ("Heraldo Cabrío", "sacerdote del abismo · tirador", "Sello en el suelo y columna de fuego negro", heraldo_cabrio),
    ("Doliente", "segador de almas · tirador", "Orbes de pena que ciegan · guadaña", doliente_segador),
    ("Acechador del Umbral", "máscara sin cara, boca en el pecho", "Hoces y garras de sombra bajo tus pies", acechador_v2),
    ("Ojo del Abismo", "minijefe · ojo en jaula, muchos tentáculos", "Rayo de abismo · latigazos de tentáculos", ojo_abismo),
    ("Gólem Abismal", "minijefe · rocas que flotan unidas por el abismo", "Tira orbes de vacío en arco", golem_abismal),
    ("Engendro del Velo", "minijefe · cabeza velada con boca de lamprea", "Manos del abismo bajo el jugador", engendro_v2),
]


def con_tamano(nombre, fn, alto_gato):
    m = fn()
    ys = [k[1] for k in m.v]
    return escalar(m, TAMANO[nombre] * alto_gato / (max(ys) - min(ys) + 1))


def main():
    """Todos en fila, de menor a mayor, a la MISMA escala que el Maine Coon."""
    carpeta = os.path.join(RAIZ, "referencias", "monstruos")
    os.makedirs(carpeta, exist_ok=True)
    f_t = je._fuente("cardo/Cardo-Bold.ttf", 52)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 20)
    f_n = je._fuente("cardo/Cardo-Bold.ttf", 30)
    f_c = je._fuente("crimsontext/CrimsonText-Italic.ttf", 22)
    gato_m = je.md.maine_coon()
    ys = [k[1] for k in gato_m.v]
    alto_gato = max(ys) - min(ys) + 1
    figs = [("Maine Coon", "el gato de referencia", "1 gato", je.vx.render(gato_m, seed=3), "")]
    for nombre, tipo, hace, fn in sorted(MONSTRUOS, key=lambda t: TAMANO[t[0]]):
        m = con_tamano(nombre, fn, alto_gato)
        je.girar(m, -70)
        figs.append((nombre, tipo, ("%.2g gatos" % TAMANO[nombre]).replace(".", ","), je.vx.render(m, seed=3), hace))
    sep = 70
    alto = max(f.height for *_, f, _ in figs)
    ancho = sum(max(f.width, 320) for *_, f, _ in figs) + sep * (len(figs) + 1)
    esc = min(1.0, 2600 / ancho, 900 / alto)
    anchos = [max(int(f.width * esc), int(f_n.getlength(n)) + 10, int(f_c.getlength(hc)) + 10, int(f_e.getlength(t)) + 10)
              for n, t, _, f, hc in figs]
    W, H = sum(anchos) + int(sep * esc) * (len(figs) + 1) + 80, int(alto * esc) + 400
    img = je._fondo(W, H, (150, 90, 220), (6, 2, 14))
    rnd = random.Random(2)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(500):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1.5, 2, 2.5))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 140, 255, rnd.randint(40, 140)))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 60), "Monstruos de la Sombra", font=f_t, fill=(235, 215, 255), anchor="mm")
    d.text((W // 2, 112), "8 CRIATURAS ORIGINALES  ·  ZONA DE SOMBRA NV 70-79  ·  TODOS A LA MISMA ESCALA QUE EL GATO  ·  DISEÑO PARA APROBAR",
           font=f_e, fill=(200, 150, 255), anchor="mm")
    suelo = H - 210
    x = 40 + sep * esc
    for (nombre, tipo, tam, fig, hace), w in zip(figs, anchos):
        f2 = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
        if nombre == "Maine Coon":
            f2.putalpha(f2.getchannel("A").point(lambda v: int(v * 0.75)))
        cx = x + w / 2
        som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse((cx - f2.width * 0.5, suelo - 14, cx + f2.width * 0.5, suelo + 14), fill=(0, 0, 0, 120))
        img.alpha_composite(som.filter(ImageFilter.GaussianBlur(8)))
        img.alpha_composite(f2, (int(cx - f2.width / 2), suelo - f2.height))
        d.text((cx, suelo + 40), nombre, font=f_n, fill=(240, 225, 255), anchor="mm")
        d.text((cx, suelo + 78), tipo, font=f_e, fill=(190, 150, 240), anchor="mm")
        d.text((cx, suelo + 108), hace, font=f_c, fill=(220, 200, 245), anchor="mm")
        d.text((cx, suelo + 140), tam, font=f_e, fill=(255, 140, 160), anchor="mm")
        x += w + sep * esc
    ruta = os.path.join(carpeta, "oscuridad_diseno.png")
    img.convert("RGB").save(ruta)
    print(ruta, img.size)
    detalle(carpeta)


def detalle(carpeta):
    """Cada uno de cerca (no a escala), para ver los detalles."""
    f_n = je._fuente("cardo/Cardo-Bold.ttf", 34)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 19)
    f_c = je._fuente("crimsontext/CrimsonText-Italic.ttf", 22)
    CW, CH = 620, 700
    W, H = CW * 4, CH * 2
    img = je._fondo(W, H, (150, 90, 220), (6, 2, 14))
    d = ImageDraw.Draw(img)
    for i, (nombre, tipo, hace, fn) in enumerate(sorted(MONSTRUOS, key=lambda t: TAMANO[t[0]])):
        m = fn()
        je.girar(m, -70)
        fig = je.vx.render(m, seed=3)
        k = min((CW - 60) / fig.width, (CH - 190) / fig.height)
        f2 = fig.resize((max(1, int(fig.width * k)), max(1, int(fig.height * k))), Image.LANCZOS)
        cx, y0 = (i % 4) * CW + CW // 2, (i // 4) * CH
        img.alpha_composite(f2, (int(cx - f2.width / 2), y0 + CH - 170 - f2.height))
        d.text((cx, y0 + CH - 130), nombre, font=f_n, fill=(240, 225, 255), anchor="mm")
        d.text((cx, y0 + CH - 92), tipo, font=f_e, fill=(190, 150, 240), anchor="mm")
        d.text((cx, y0 + CH - 62), hace, font=f_c, fill=(220, 200, 245), anchor="mm")
    ruta = os.path.join(carpeta, "oscuridad_detalle.png")
    img.convert("RGB").save(ruta)
    print(ruta, img.size)


if __name__ == "__main__":
    main()
