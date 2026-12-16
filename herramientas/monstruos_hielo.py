"""Monstruos de la zona de hielo (Cumbres Heladas): SOLO DISEÑO para aprobar, todavía no van al juego.

Seis criaturas originales de Feral Wars (seres de hielo y nieve, no animales), en el estilo vóxel de los monstruos
(herramientas/monstruos_diseno.py) y con las herramientas de modelado de los jefes (bola, tubo, cono...).
Más chicos que los personajes. El frente mira a +Z.

Uso: python3 herramientas/monstruos_hielo.py   ->  referencias/monstruos/hielo_diseno.png
"""
import importlib.util, io, contextlib, math, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.argv = sys.argv[:1]
_s = importlib.util.spec_from_file_location("jefes_elementales", os.path.join(AQUI, "jefes_elementales.py"))
je = importlib.util.module_from_spec(_s)
with contextlib.redirect_stdout(io.StringIO()):
    _s.loader.exec_module(je)
from PIL import Image, ImageDraw, ImageFilter
mezcla = je.mezcla

bola, tubo, cono, curva, h = je.bola, je.tubo, je.cono, je.curva, je.h
HIELO = [(250, 255, 255), (206, 246, 255), (134, 220, 252), (76, 170, 236), (40, 110, 200)]
NIEVE = [(250, 252, 255), (232, 238, 248), (212, 222, 238)]
NEGRO, BLANCO = (24, 22, 30), (255, 255, 255)


def nuevo():
    je.ESC = 1.0
    m = je.ModeloEscalado()
    m.pivotes = {}
    return m


def pieza(m, nombre, pivote=None):
    """Lo que se dibuje desde aquí es de la pieza `nombre` (se anima sola en el juego: vida_hielo.gd), que gira
    alrededor de `pivote` (en las medidas del dibujo, antes de ESC). "suelo" = queda en el suelo; "fuera" = no se
    exporta (copos y niebla sueltos: en el juego son partículas)."""
    je.parte(m, nombre)
    if pivote is not None:
        m.pivotes[nombre] = tuple(c * je.ESC for c in pivote)


def ojo(m, x, y, z, col=NEGRO, brillo=True, alto=2):
    m.box(x, y, z, 2, alto, 1, col)
    if brillo:
        m.put(x, y + alto - 1, z + 0.1, BLANCO)


def cristal(m, base, punta, r):
    def f(x, y, z):
        d = math.dist((x, y, z), punta)
        return HIELO[0] if d < r * 0.9 else (HIELO[1] if d < r * 2.2 else HIELO[2] if h(x, y, z, 5) > 0.35 else HIELO[3])
    cono(m, base, punta, r, f, r1=0.4)


# ============================================================================= 1. Escarchito (babosa de aguanieve)
# Una gota grande de aguanieve medio derretida que rebota. Adentro se le ven trocitos de hielo flotando, y arriba le
# crece un cristal como antena. Cara simple y pícara. Débil, salen muchos; al morir se parte en dos chiquitos.
def escarchito():
    m = nuevo()
    def gel(x, y, z):
        if h(x, y, z, 2) > 0.93:
            return HIELO[0]                                                          # trocitos de hielo adentro
        return HIELO[2] if y > 6 + h(x, y, z) * 2 else HIELO[3]
    pieza(m, "cuerpo", (0, 0, 0))
    bola(m, 0, 6, 0, 8, 6.5, 7.5, gel)
    bola(m, 0, 1.2, 0, 9.5, 1.4, 9, lambda x, y, z: HIELO[3])                          # base aplastada
    bola(m, -2.5, 9.5, 2, 2.2, 1.6, 2.2, HIELO[0])                                    # brillo
    pieza(m, "cristal", (0, 12, -1))
    cristal(m, (0, 12, -1), (1, 18, -2), 1.6)
    pieza(m, "ojos", (0, 7, 7.2))
    for sx in (-1, 1):
        m.box(sx * 2.6 - 1, 7, 7.2, 2, 2, 1, NEGRO); m.put(sx * 2.6 - 1, 8, 7.4, BLANCO)
    pieza(m, "cuerpo")
    m.box(-1.5, 4.5, 7.4, 3, 1, 1, (30, 50, 90))                                     # sonrisa pícara
    m.put(2, 5.5, 7.2, (30, 50, 90))
    pieza(m, "suelo")
    for k in range(8):                                                                # charquito congelado
        a = math.tau * k / 8
        m.put(math.cos(a) * 11, 0, math.sin(a) * 10, HIELO[1])
    return m


# ============================================================================= 2. Carámbalo (racimo de carámbanos con un ojo)
# Un racimo de carámbanos que flota boca abajo, como una lámpara de hielo, con un solo ojo grande en el centro.
# Dispara carámbanos desde lejos y se queda flotando fuera de alcance.
def carambalo():
    m = nuevo()
    pieza(m, "nucleo", (0, 22, 0))
    bola(m, 0, 22, 0, 6.5, 5, 6.5, lambda x, y, z: HIELO[1] if h(x, y, z) > 0.4 else HIELO[2])
    for k in range(9):                                                                # carámbanos colgando hacia abajo
        a = math.tau * k / 9
        r = 4.5 + (k % 2) * 1.5
        b = (math.cos(a) * r, 20, math.sin(a) * r)
        pieza(m, "caramb%d" % k, b)
        cristal(m, b, (b[0] * 1.1, 6 + (k % 3) * 3, b[2] * 1.1), 1.5)
    pieza(m, "caramb_c", (0, 18, 0))
    cristal(m, (0, 18, 0), (0, 2, 0), 2.2)
    pieza(m, "nucleo")
    for k in range(6):                                                                # corona de puntas arriba
        a = math.tau * k / 6 + 0.3
        cristal(m, (math.cos(a) * 4, 26, math.sin(a) * 4), (math.cos(a) * 7, 31, math.sin(a) * 7), 1.0)
    # el ojo: blanco, iris azul oscuro y pupila rasgada vertical
    pieza(m, "ojo", (0, 22.5, 5.6))
    bola(m, 0, 22.5, 5.6, 3.4, 3.4, 1.2, BLANCO)
    bola(m, 0, 22.5, 6.4, 2.0, 2.4, 0.6, HIELO[4])
    m.box(-0.5, 21, 7, 1, 3, 1, NEGRO)
    m.put(-1.2, 23.8, 7, BLANCO)
    pieza(m, "nucleo")
    for k in range(10):                                                               # párpado de escarcha arriba
        m.put(-3.5 + k * 0.75, 25.6 - abs(k - 4.5) * 0.25, 6, NIEVE[0])
    return m


# ============================================================================= 5. Gólem de Glaciar (glaciar vivo, irregular)
# Nada de cajas: es un pedazo de glaciar que se levantó. El cuerpo son peñascos de hielo viejo, redondeados por el
# viento y desparejos, más oscuros por dentro y blancos de escarcha arriba. De todas partes le brotan racimos de
# cristales de hielo afilados: del pecho, de la espalda (como una cordillera), de los hombros y de los antebrazos.
# Entre los peñascos tiene gemas de hielo incrustadas que brillan (celestes y una violeta en el pecho, su corazón).
# Encorvado y asimétrico: el brazo derecho es más grande y arrastra un puño de peñasco con cristales. La cabeza es
# un peñasco chico, hundido, con dos ojos de luz fría en una grieta. El vaho le sale por las rajas.
def golem_glaciar():
    m = nuevo()
    je.ESC = 1.3
    rnd = random.Random(71)
    GEMA = [(200, 250, 255), (110, 220, 255), (60, 160, 240)]
    CORAZON = [(240, 220, 255), (190, 150, 255), (130, 90, 230)]

    def roca(x, y, z):
        """Hielo de glaciar: escarcha blanca arriba, azul profundo abajo y por dentro, vetas y grietas que brillan."""
        n = h(x, y, z, 51)
        if h(x, y, z, 52) > 0.95:
            return (160, 238, 255)                                                     # grieta que brilla
        if n > 0.93 or (y > 44 and n > 0.6):
            return NIEVE[0]                                                            # escarcha pegada (más arriba)
        ruido = h(math.floor(x / 3.5), math.floor(y / 3.5), math.floor(z / 3.5), 53)
        return [HIELO[3], HIELO[4], HIELO[4], (24, 60, 130), (16, 40, 96)][int(ruido * 4.99)]

    def penasco(c, r, achata=(1, 1, 1)):
        """Un peñasco irregular: varias bolas desparejas pegadas (no una esfera perfecta)."""
        bola(m, *c, r * achata[0], r * achata[1], r * achata[2], roca)
        for _ in range(3):
            d = (rnd.uniform(-1, 1) * r * 0.55, rnd.uniform(-0.6, 0.8) * r * 0.5, rnd.uniform(-1, 1) * r * 0.55)
            rr = r * rnd.uniform(0.5, 0.75)
            bola(m, c[0] + d[0], c[1] + d[1], c[2] + d[2], rr, rr * 0.9, rr, roca)

    def racimo(c, hacia, n, largo, r):
        """Racimo de cristales que brota de un punto, abiertos en abanico alrededor de la dirección `hacia`."""
        L = math.sqrt(sum(v * v for v in hacia)) or 1
        hx, hy, hz = (v / L for v in hacia)
        for k in range(n):
            j = (rnd.uniform(-0.55, 0.55), rnd.uniform(-0.35, 0.45), rnd.uniform(-0.55, 0.55))
            dx, dy, dz = hx + j[0], hy + j[1], hz + j[2]
            LL = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
            la = largo * rnd.uniform(0.75, 1.2) * (1.35 if k == 0 else 1) * 1.25
            cristal(m, c, (c[0] + dx / LL * la, c[1] + dy / LL * la, c[2] + dz / LL * la), r * rnd.uniform(0.85, 1.15) * (1.4 if k == 0 else 1) * 1.3)

    def gema(c, r, cols):
        bola(m, *c, r, r * 1.2, r, lambda x, y, z: cols[0] if (y - c[1]) > r * 0.3 else (cols[1] if (x - c[0]) > 0 else cols[2]))

    # piernas: dos pilares de peñascos, gruesos y cortos, una más adelantada
    for sx, ad in ((-1, 2), (1, -2)):
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 6.8, 16, ad * 0.5))
        penasco((sx * 7, 4, ad), 5.2, (1.1, 0.9, 1.1))
        penasco((sx * 6.5, 12, ad * 0.5), 5.6)
    # cadera y torso: peñascos grandes desparejos, encorvado hacia adelante
    pieza(m, "torso", (0, 18, 0))
    penasco((0, 20, -1), 9, (1.1, 0.8, 0.9))
    penasco((0, 30, 2), 11.5, (1.15, 0.95, 0.9))
    penasco((-3, 39, 5), 9.5, (1.2, 0.8, 0.95))                                        # joroba hacia adelante
    # hombros desparejos: el derecho más alto y grande
    penasco((-13, 38, 3), 6.5)
    penasco((14, 41, 4), 8.0)
    # cabeza: peñasco chico hundido entre los hombros, muy adelante, con una grieta con dos ojos de luz fría
    pieza(m, "cabeza", (0, 38, 9))
    penasco((0, 40, 13), 5.0, (1.0, 0.85, 1.0))
    for sx in (-1, 1):                                                                 # ojos rasgados y enojados, bajo una ceja de hielo
        for k in range(3):
            m.put(sx * (1.2 + k), 40 + k * 0.5, 18.2, (190, 250, 255) if k else BLANCO)
        cono(m, (sx * 1, 42, 17.5), (sx * 5, 44.5, 16), 1.0, HIELO[1])                  # ceja de cristal, hacia arriba y afuera
    for x in range(-2, 3):                                                             # boca: una raja oscura con colmillitos
        m.put(x, 37.6, 18, (6, 12, 30))
    for x in (-1.5, 1.5):
        m.put(x, 37, 18.2, BLANCO)
    racimo((0, 44, 12), (0, 1, -0.4), 3, 6, 1.0)                                        # cristalitos sobre la cabeza
    pieza(m, "torso")
    # brazos: el izquierdo normal, el derecho enorme, que arrastra un puño de peñasco
    pieza(m, "brazo_i", (-13, 38, 3))
    tubo(m, [(-14, 36, 4), (-17, 27, 7), (-18, 18, 10)], [4.2, 3.6, 3.4], roca)
    penasco((-18, 15, 11), 5.0)
    pieza(m, "brazo_d", (15, 40, 4))
    tubo(m, [(15, 38, 5), (20, 28, 8), (21, 15, 11)], [5.2, 4.6, 4.4], roca)
    penasco((21, 8, 12), 7.5)                                                           # puño enorme, casi en el suelo
    # gemas incrustadas por distintas partes, y el corazón violeta en el pecho
    pieza(m, "torso")
    gema((0, 31, 12.5), 2.6, CORAZON)
    for c in ((-8, 24, 9), (9, 34, 10), (-12, 40, 8), (16, 44, 9), (-17, 25, 11), (20, 22, 13), (4, 18, 8), (-6, 12, 6), (11, 26, 10), (-3, 22, 9), (22, 33, 9)):
        pieza(m, "brazo_i" if c[0] < -14 else "brazo_d" if c[0] > 17 else "pierna_i" if c[1] < 15 else "torso")
        gema(c, rnd.uniform(1.3, 2.0), GEMA)
    pieza(m, "torso")
    # racimos de cristales que le brotan: pecho, espalda (cordillera), hombros, antebrazos, puño y piernas
    racimo((5, 32, 10), (1, 0.4, 1), 4, 9, 1.4)                                         # pecho
    racimo((-6, 27, 9), (-0.8, 0.2, 1), 3, 7, 1.1)
    for k, (x, y, z) in enumerate(((-6, 44, -4), (2, 46, -5), (8, 44, -3), (-2, 40, -8), (5, 37, -9), (-9, 36, -6))):
        racimo((x, y, z), (x * 0.15, 1, -0.9), 3, 9 + (k % 3) * 3, 1.6)                 # cordillera de la espalda
    racimo((-14, 43, 2), (-0.6, 1, -0.2), 4, 9, 1.4)                                    # hombro izquierdo
    racimo((16, 47, 3), (0.5, 1, -0.3), 5, 13, 1.8)                                     # hombro derecho, el más grande
    pieza(m, "brazo_i")
    racimo((-18, 22, 9), (-1, 0.3, 0.3), 3, 6, 1.0)                                     # antebrazo izquierdo
    pieza(m, "brazo_d")
    racimo((22, 18, 10), (1, 0.6, 0), 4, 8, 1.3)                                        # antebrazo derecho
    racimo((21, 12, 17), (0.3, 0.5, 1), 4, 7, 1.3)                                      # puño
    pieza(m, "pierna_i")
    racimo((-9, 13, 2), (-1, 0.5, 0.2), 2, 5, 0.9)                                      # pierna
    # vaho helado por las rajas y escarcha en el suelo
    pieza(m, "fuera")                                                                  # vaho: en el juego es partícula
    for _ in range(50):
        p = rnd.choice(((0, 34, 12), (-12, 40, 6), (15, 44, 6), (21, 12, 14)))
        m.put(p[0] + rnd.uniform(-3, 3), p[1] + rnd.uniform(0, 6), p[2] + rnd.uniform(0, 4), NIEVE[2] if rnd.random() < 0.6 else HIELO[1])
    pieza(m, "suelo")
    for _ in range(220):
        a, r = rnd.uniform(0, math.tau), 20 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r * 0.8, HIELO[1] if rnd.random() < 0.5 else BLANCO)
    return m


SIN_RASTRO = False      # monstruos_hielo_3d.py lo pone en True: en el juego las puntas son un efecto (vida_hielo.gd)


def _rastro_puntas(m, rnd):
    """Rastro al caminar: a su paso salen PUNTAS DE HIELO del suelo (las más grandes delante, a los lados grandes,
    detrás más chicas y quebradas). Lo usan el Espectro Helado (guardado) y el Errante Glacial."""
    if SIN_RASTRO:
        return
    # rastro al caminar: a su paso salen PUNTAS DE HIELO del suelo, a los dos lados y detrás de él. Las de al lado
    # (recién salidas) son altas y filosas, inclinadas hacia afuera; las de atrás se van achicando y quebrando.
    with je.en_parte(m, "rastro"):
        for z in range(-30, 6):                                                       # escarcha bajo el camino
            for x in range(-4, 5):
                if h(x, 0, z, 12) > 0.35:
                    m.put(x, 0, z, (60, 80, 118) if h(x, 0, z, 13) > 0.4 else HIELO[3])
        # adelante: las más grandes, en abanico, brotando delante de él hacia donde va
        for k in range(5):
            a = math.radians(-50 + k * 25)
            for fila, (dist, alto, r) in enumerate(((10, 30, 4.6), (16, 23, 3.8))):
                x, z = math.sin(a) * dist, 3 + math.cos(a) * dist
                b = (x + rnd.uniform(-0.6, 0.6), 0, z + rnd.uniform(-0.6, 0.6))
                al = alto - abs(k - 2) * 2.5 + rnd.uniform(-1.5, 1.5)
                cristal(m, b, (b[0] + math.sin(a) * 4, al, b[2] + math.cos(a) * 3), r)
                cristal(m, (b[0] - 2.5, 0, b[2] - 1), (b[0] - 4, al * 0.45, b[2] - 0.5), 2.0)
                cristal(m, (b[0] + 2.5, 0, b[2] + 0.5), (b[0] + 4.5, al * 0.4, b[2] + 1.5), 1.8)
        # a los lados y detrás: grandes al lado de él y más chicas y quebradas mientras más atrás
        for lado in (-1, 1):
            for k in range(8):
                z = 2 - k * 4.2 + rnd.uniform(-1, 1)
                t = k / 7.0
                alto = 24 - t * 14 + rnd.uniform(-1.5, 1.5)
                x = lado * (8 + rnd.uniform(-0.8, 0.8))
                base = (x, 0, z)
                punta = (x + lado * (3 + t * 2), alto, z - 1.5)                       # inclinadas hacia afuera y atrás
                cristal(m, base, punta, 3.8 - t * 1.6)
                if k % 2 == 0:
                    cristal(m, (x - lado * 2.6, 0, z + 1.2), (x - lado * 1, alto * 0.5, z + 0.5), 1.8)
                    cristal(m, (x + lado * 2.2, 0, z - 1.5), (x + lado * 4.5, alto * 0.45, z - 2.5), 1.6)
                if t > 0.6:
                    for _ in range(3):
                        m.put(x + rnd.uniform(-2, 2), 0.5, z + rnd.uniform(-2, 2), HIELO[1])


# ============================================================================= 4. Espectro Helado (sombrío; antes Espectro de Ventisca)
# Una figura alta y flaca que flota, envuelta en un manto negro azulado rígido de escarcha, roto en jirones que se
# deshacen en niebla helada. Bajo la capucha no hay cara: solo oscuridad y dos puntos de luz fría muy pequeños.
# Del borde de la capucha y de las mangas cuelgan carámbanos. Las manos son huesudas, de hielo, con dedos largos como
# agujas; con una sostiene un farol congelado donde late una llama pálida que tiene una carita atrapada adentro (un
# alma que se robó). Donde pasa, el aire se congela. Te va robando el calor si te quedas cerca.
def espectro_ventisca():
    m = nuevo()
    je.ESC = 1.4
    rnd = random.Random(5)
    MANTO = [(26, 32, 50), (18, 22, 36), (36, 44, 66), (12, 14, 24)]

    def manto(x, y, z):
        if h(x, y, z, 6) > 0.9:
            return (110, 140, 180)                                                    # escarcha pegada al manto
        return MANTO[int(h(x, y, z) * 3.99)]

    # manto largo que cae en pliegues y se rompe en jirones abajo
    pieza(m, "faldon", (0, 14, 0))
    pieza(m, "manto", (0, 29, 0))
    for y in range(3, 30):
        pieza(m, "faldon" if y < 14 else "manto")
        r = 3.4 + (30 - y) * 0.24
        n = int(r * 8)
        for k in range(n):
            a = math.tau * k / n
            pliegue = math.sin(a * 6) * 0.5
            if y < 11 and h(k, y // 2, 0, 3) > 0.45 - (11 - y) * 0.04:
                continue                                                              # jirones rotos
            col = manto(a * 10, y, k)
            if y < 13 and h(k, y, 1) > 0.7:
                col = (150, 180, 214)                                                 # bordes escarchados
            m.put(math.cos(a) * (r + pliegue), y, math.sin(a) * (r + pliegue) * 0.85, col)
    pieza(m, "fuera")
    for _ in range(70):                                                               # niebla helada que se cae del manto
        a, r = rnd.uniform(0, math.tau), rnd.uniform(3, 10)
        m.put(math.cos(a) * r, rnd.uniform(0, 6) * rnd.random(), math.sin(a) * r, NIEVE[2] if rnd.random() < 0.6 else HIELO[2])
    # hombros angostos y capucha alta y puntiaguda, inclinada hacia adelante
    pieza(m, "cuerpo", (0, 29, 0))
    bola(m, 0, 29, 0, 5, 2.6, 4, manto)
    pieza(m, "cabeza", (0, 31, 0))
    bola(m, 0, 33.5, 1.2, 4.2, 4.6, 4.2, manto)
    cono(m, (0, 36, -1), (0, 42, -5), 2.4, manto)
    bola(m, 0, 33, 3.6, 2.9, 3.4, 1.6, (2, 3, 8))                                     # vacío: ni una cara
    m.put(-1.2, 33.6, 5.0, (200, 250, 255)); m.put(1.2, 33.6, 5.0, (200, 250, 255))   # dos puntitos de luz fría
    for k in range(9):                                                                # carámbanos del borde de la capucha
        a = math.radians(-70 + k * 17.5)
        b = (math.sin(a) * 3.8, 30.5, 2.2 + math.cos(a) * 3.4)
        cristal(m, b, (b[0], b[1] - 2 - (k % 3) * 1.2, b[2]), 0.5)
    # brazos: mangas anchas con carámbanos, manos de hielo huesudas con dedos de aguja
    for sx, lleva in ((-1, False), (1, True)):
        pieza(m, "brazo_d" if lleva else "brazo_i", (sx * 4, 28, 0))
        codo = (sx * 7, 23, 3)
        mano = (sx * 8, 17, 8) if lleva else (sx * 9, 21, 7)
        tubo(m, [(sx * 4, 28, 0), codo], [2.0, 2.2], manto)
        tubo(m, [codo, (codo[0] + sx * 0.5, codo[1] - 2, codo[2] + 2)], [2.6, 2.6], manto)   # boca de la manga
        for k in range(4):
            cristal(m, (codo[0] + sx * (k - 1.5) * 0.9, codo[1] - 3.5, codo[2] + 2.5), (codo[0] + sx * (k - 1.5) * 0.9, codo[1] - 6.5 - k % 2, codo[2] + 2.5), 0.4)
        tubo(m, [(codo[0], codo[1] - 1.5, codo[2] + 2), mano], [0.8, 0.7], HIELO[1])  # antebrazo de hielo, flaco
        for g in range(4):                                                            # dedos largos como agujas
            a = math.radians(-30 + g * 22)
            punta = (mano[0] + sx * math.sin(a) * 1.5, mano[1] - (3.5 if lleva else 1), mano[2] + 2.8 + math.cos(a))
            if not lleva:
                punta = (mano[0] + sx * (1.5 + g * 0.4), mano[1] + 1.5 - g * 0.8, mano[2] + 3.5)
            cono(m, mano, punta, 0.4, lambda x, y, z, p=punta: BLANCO if math.dist((x, y, z), p) < 0.8 else HIELO[1], r1=0.2)
        if lleva:                                                                     # farol congelado con un alma adentro
            pieza(m, "farol", mano)
            cadena = (mano[0], mano[1] - 3, mano[2] + 1)
            tubo(m, [mano, cadena], [0.3, 0.3], (90, 100, 120))
            cy = cadena[1] - 4.5
            for y in range(int(cy - 3), int(cy + 4)):
                for dx in (-2.2, 2.2):
                    for dz in (-2.2, 2.2):
                        m.put(cadena[0] + dx, y, cadena[2] + dz, (60, 66, 84))
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    m.put(cadena[0] + dx, cy + 4, cadena[2] + dz, (60, 66, 84))
                    m.put(cadena[0] + dx, cy - 3, cadena[2] + dz, (60, 66, 84))
            bola(m, cadena[0], cy, cadena[2], 1.7, 2.6, 1.7, lambda x, y, z: (230, 255, 255) if y > cy else (130, 220, 250))
            m.put(cadena[0] - 0.6, cy + 0.6, cadena[2] + 1.8, (20, 40, 70))            # la carita del alma atrapada
            m.put(cadena[0] + 0.6, cy + 0.6, cadena[2] + 1.8, (20, 40, 70))
            m.put(cadena[0], cy - 0.6, cadena[2] + 1.8, (20, 40, 70))
            for k in range(3):
                cristal(m, (cadena[0] - 1 + k, cy - 3, cadena[2]), (cadena[0] - 1 + k, cy - 5.5 - k % 2, cadena[2]), 0.4)
    pieza(m, "fuera")
    for _ in range(26):                                                               # copos que se arremolinan alrededor
        a, r = rnd.uniform(0, math.tau), rnd.uniform(6, 12)
        m.put(math.cos(a) * r, rnd.uniform(8, 40), math.sin(a) * r, HIELO[1] if rnd.random() < 0.5 else BLANCO)
    # solo el espectro, sin puntas de hielo abajo (las puntas son del Errante Glacial)
    return m


# Cómo se ve el rastro del Espectro Helado en el juego (para cuando pase a 3D):
#   mientras se mueve, cada 0,3 s brotan del suelo puntas de hielo: las más grandes (hasta 2 bloques de alto y bien anchas) DELANTE de él,
#   en abanico hacia donde va, y otras a cada lado (a 1 bloque), con 1 o 2 chicas al lado de cada una. Salen rápido desde el suelo (0,15 s), inclinadas hacia afuera, con un crujido y polvo
#   de escarcha; se quedan 2 s y después se quiebran en trozos que se derriten. Queda escarcha en el suelo del camino.
#   Los jugadores que tocan una punta al salir reciben un poco de daño y quedan lentos (20%) por 1 s.
RASTRO_ESPECTRO = {"cada": 0.3, "puntas_por_lado": 1, "chicas": 2, "sale_en": 0.15, "dura": 2.0, "lento_pct": 20, "lento_s": 1.0}


# ============================================================================= 4b. Errante Glacial (un hombre entero de hielo)
# Un hombre alto hecho completamente de hielo: el cuerpo son bloques y facetas de hielo macizo, más claro en los filos
# y azul profundo por dentro, con grietas que brillan. No tiene boca: la cara es una sola pieza tallada con dos ojos de
# luz fría. De los hombros y la espalda le salen esquirlas de hielo como una armadura natural, y en el pecho, bajo el
# hielo, le late un núcleo celeste. Las manos terminan en dedos de carámbano. Camina despacio y a su paso el suelo
# revienta en puntas de hielo (el mismo rastro del Espectro Helado).
def errante_glacial():
    m = nuevo()
    je.ESC = 1.4
    rnd = random.Random(61)
    sube = 7                                                                           # se ve por encima de las puntas

    def hielo(x, y, z):
        if h(x, y, z, 21) > 0.95:
            return (170, 240, 255)                                                     # grietas que brillan
        f = (math.floor(x / 3) * 5 + math.floor((y - sube) / 3) * 3 + math.floor(z / 3) * 7) % 4   # facetas
        # hielo más profundo que las puntas (azul oscuro con filos claros) para que se lo distinga entre ellas
        return [HIELO[3], HIELO[4], (30, 80, 160), HIELO[2]][f] if h(x, y, z, 22) > 0.12 else HIELO[1]

    Y = sube
    for sx in (-1, 1):                                                                 # piernas de bloques de hielo
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 3.4, Y + 19, 0))
        tubo(m, [(sx * 3.4, Y + 18, 0), (sx * 3.8, Y + 9, 1.2), (sx * 3.8, Y + 1, 0.5)], [2.6, 2.2, 2.2], hielo)
        bola(m, sx * 3.8, Y + 0.8, 1.6, 2.4, 1.2, 3.2, HIELO[2])
    pieza(m, "torso", (0, Y + 20, 0))
    bola(m, 0, Y + 21, 0, 6, 4, 4, hielo)                                              # cadera
    bola(m, 0, Y + 29, 0, 8, 7, 5.2, hielo)                                            # pecho ancho
    bola(m, 0, Y + 29.5, 4.4, 2.4, 2.6, 1.4, lambda x, y, z: BLANCO if math.dist((x, y), (0, Y + 30)) < 1.2 else (150, 230, 255))   # núcleo
    for k in range(6):                                                                 # grietas que salen del núcleo
        a = math.tau * k / 6
        for t in range(2, 7):
            m.put(math.cos(a) * t, Y + 29.5 + math.sin(a) * t * 0.8, 4.8 - t * 0.2, (170, 240, 255))
    for sx in (-1, 1):                                                                 # hombros de esquirlas
        bola(m, sx * 8, Y + 33, 0, 3.2, 2.6, 3, hielo)
        for k in range(3):
            cristal(m, (sx * (7 + k), Y + 35, -1 + k), (sx * (10 + k * 2.5), Y + 42 - k * 2, -3 + k), 1.4 - k * 0.2)
    for k in range(5):                                                                 # esquirlas en la espalda
        cristal(m, ((k - 2) * 2.4, Y + 32, -4), ((k - 2) * 3.4, Y + 40 + (2 - abs(k - 2)) * 1.5, -9), 1.3)
    for sx, alto in ((-1, 1), (1, 0)):                                                 # brazos; uno algo levantado
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 8, Y + 32, 0))
        codo = (sx * 10, Y + 25 + alto * 3, 2)
        mano = (sx * 11, Y + 17 + alto * 8, 5 + alto * 3)
        tubo(m, [(sx * 8, Y + 32, 0), codo, mano], [2.2, 1.9, 1.7], hielo)
        for g in range(4):                                                             # dedos de carámbano
            a = math.radians(-35 + g * 23)
            cristal(m, mano, (mano[0] + sx * math.sin(a) * 2.2, mano[1] - 4.5, mano[2] + 1 + math.cos(a)), 0.6)
    pieza(m, "cabeza", (0, Y + 34, 0))
    tubo(m, [(0, Y + 34, 0), (0, Y + 36, 0.6)], [2.4, 2.4], hielo)                     # cuello
    bola(m, 0, Y + 39.5, 0.8, 3.6, 4.2, 3.6, hielo)                                    # cabeza tallada, sin boca
    for sx in (-1, 1):
        m.box(sx * 1.6 - 0.8, Y + 40, 4.0, 1.6, 1, 1, BLANCO)                          # ojos de luz fría
        m.put(sx * 1.5 - 0.5, Y + 40, 4.4, (200, 250, 255))
    for k in range(5):                                                                 # corona de esquirlas que le nacen de la cabeza
        a = math.radians(-60 + k * 30)
        cristal(m, (math.sin(a) * 2.6, Y + 42, 0), (math.sin(a) * 5, Y + 48 - abs(k - 2) * 1.5, -2), 0.9)
    pieza(m, "fuera")
    for _ in range(50):                                                                # escarcha que le cae del cuerpo
        a, r = rnd.uniform(0, math.tau), rnd.uniform(1, 6)
        m.put(math.cos(a) * r, rnd.uniform(1, Y), math.sin(a) * r, NIEVE[2] if rnd.random() < 0.6 else HIELO[2])
    # los pies fundidos a las puntas: el hielo del suelo le sube por las piernas y lo une a ellas
    for sx in (-1, 1):
        pieza(m, "pierna_i" if sx < 0 else "pierna_d")
        px, pz = sx * 3.8, 1.2
        cono(m, (px, 0, pz), (px, Y + 2, pz), 3.4, lambda x, y, z: HIELO[2] if h(x, y, z, 31) > 0.4 else HIELO[3], r1=2.4)   # columna bajo el pie
        for k in range(7):                                                             # puntas que trepan por la pierna
            a = math.tau * k / 7 + sx
            b = (px + math.cos(a) * 3.2, 0, pz + math.sin(a) * 3.2)
            alto = Y + 4 + (k % 3) * 2.5
            cristal(m, b, (px + math.cos(a) * 2.2, alto, pz + math.sin(a) * 2.2), 1.6)
        for k in range(5):                                                             # esquirlas pegadas a la canilla
            a = math.tau * k / 5
            cristal(m, (px + math.cos(a) * 2, Y + 2 + k, pz + math.sin(a) * 2), (px + math.cos(a) * 3.6, Y + 6 + k, pz + math.sin(a) * 3.6), 0.8)
    pieza(m, "suelo")
    bola(m, 0, 2, 1, 9, 3, 6, lambda x, y, z: HIELO[3] if h(x, y, z, 33) > 0.5 else HIELO[2])               # base de hielo que une las dos
    _rastro_puntas(m, rnd)
    return m


# ============================================================================= 3. Cristarácnido (araña de hielo negro, la diabólica; antes Cristálido)
# Una araña de hielo negro con venas rojas que brillan por dentro, como si tuviera sangre helada. El abdomen es un
# bulbo de hielo oscuro cubierto de púas blancas y azules, con una grieta roja en forma de marca. Tiene ocho ojos
# rojos en dos filas, colmillos de hielo enormes y patas largas y quebradas, con codos de púas y puntas de cristal.
# Teje telarañas de escarcha. Se entierra en la nieve y salta encima del que pasa.
NEGRO_H = [(18, 20, 30), (28, 30, 44), (10, 10, 16), (40, 46, 66)]
ROJO = [(255, 60, 50), (200, 20, 30), (120, 10, 20)]


def cristalido(cria=False):
    """cria=True: las crías (Cristalitos), con menos púas, sin cresta y el hielo más claro."""
    m = nuevo()
    je.ESC = 1.5                                                                    # más vóxeles: más detalle
    rnd = random.Random(13)

    def hielo_negro(x, y, z):
        if cria and h(x, y, z, 9) > 0.55:
            return HIELO[3] if h(x, y, z, 4) > 0.5 else HIELO[2]                      # crías: medio transparentes
        if h(x, y, z, 7) > 0.96:
            return ROJO[1]                                                           # venas rojas
        if h(x, y, z, 3) > 0.9:
            return HIELO[3]                                                          # reflejos de hielo azul
        return NEGRO_H[int(h(x, y, z) * 3.99)]

    def punta_hielo(punta, r):
        def f(x, y, z):
            d = math.dist((x, y, z), punta)
            return BLANCO if d < r * 0.8 else (HIELO[1] if d < r * 2.0 else (HIELO[3] if d < r * 3.2 else NEGRO_H[0]))
        return f

    def pua(base, punta, r):
        cono(m, base, punta, r, punta_hielo(punta, r), r1=0.35)

    # abdomen: bulbo grande de hielo negro detrás, con púas y la marca roja
    pieza(m, "abdomen", (0, 12, -2))
    bola(m, 0, 12, -9, 7.5, 6.5, 8.5, hielo_negro)
    for k in range(9):                                                               # grieta roja en forma de marca
        t = k / 8
        for dx in (-1, 1):
            m.put(dx * (3.5 - abs(t - 0.5) * 6), 17.6 - t * 1.2, -12 + t * 8, ROJO[0])
    for k in range(5):
        m.put(0, 18.2 - k * 0.2, -12 + k * 2, ROJO[0])
    for k in range(6 if cria else 22):                                               # púas de hielo en el abdomen
        a = rnd.uniform(0, math.tau); el = rnd.uniform(0.15, 1.1)
        b = (math.cos(a) * 6.5 * math.cos(el), 12 + math.sin(el) * 6, -9 + math.sin(a) * 7.5 * math.cos(el))
        n = (b[0], b[1] - 12, b[2] + 9)
        L = math.sqrt(sum(c * c for c in n)) or 1
        pua(b, (b[0] + n[0] / L * 6, b[1] + n[1] / L * 6 + 1, b[2] + n[2] / L * 6), 1.0)
    bola(m, 0, 9, -16.5, 2, 2, 1.6, ROJO[1])                                         # hileras (la seda)
    # cefalotórax y cabeza
    pieza(m, "cuerpo", (0, 11, 2))
    bola(m, 0, 11, 3, 5.6, 4.6, 6.0, hielo_negro)
    for k in range(0 if cria else 5):                                                # cresta de púas sobre la cabeza
        pua((0, 14.5, 0 + k * 1.6), (0, 19 + (2 - abs(k - 2)) * 1.5, -2 + k * 1.2), 0.9)
    # ocho ojos rojos en dos filas, que brillan
    for (x, y, z) in ((-1.4, 12.5, 8.6), (1.4, 12.5, 8.6), (-3.2, 13, 7.8), (3.2, 13, 7.8),
                      (-1.0, 14.6, 8.0), (1.0, 14.6, 8.0), (-2.6, 15.0, 7.2), (2.6, 15.0, 7.2)):
        m.box(x - 0.6, y, z, 1.2, 1.2, 1, ROJO[0])
    # quelíceros: dos colmillos de hielo enormes, curvos, que brillan
    for sx in (-1, 1):
        pieza(m, "queli_i" if sx < 0 else "queli_d", (sx * 1.8, 10, 7.5))
        tubo(m, [(sx * 1.8, 10, 7.5), (sx * 2.2, 8, 9.5)], [1.4, 1.2], NEGRO_H[1])
        cono(m, (sx * 2.2, 8, 9.5), (sx * 1.2, 3.5, 11.5), 1.1, punta_hielo((sx * 1.2, 3.5, 11.5), 0.9), r1=0.3)
        m.put(sx * 1.4, 4.6, 11.4, ROJO[0])                                         # gota roja en la punta
    # ocho patas largas y quebradas, bien abiertas en abanico (cuatro por lado, cada una con su ángulo): muslo negro que
    # sube alto, codo con púa, y la pierna de hielo puro que baja hasta el suelo lejos del cuerpo
    for lado in (-1, 1):
        for i, ang in enumerate((35, 72, 108, 145)):                                # grados desde el frente (+z)
            a = math.radians(ang)
            d = (lado * math.sin(a), math.cos(a))                                     # dirección en el suelo
            base = (lado * 4.2, 11, 3 - i * 1.6)
            pieza(m, "pata_%s%d" % ("i" if lado < 0 else "d", i), base)
            rodilla = (base[0] + d[0] * 9, 21 - abs(i - 1.5) * 1.0, base[2] + d[1] * 9)
            pie = (base[0] + d[0] * 18, 0, base[2] + d[1] * 18)
            tubo(m, [base, rodilla], [1.8, 1.4], hielo_negro)
            bola(m, *rodilla, 2.0, 2.0, 2.0, NEGRO_H[3])
            pua(rodilla, (rodilla[0] + d[0] * 1.5, rodilla[1] + 4.5, rodilla[2] + d[1] * 1.5), 0.7)   # púa del codo
            cono(m, rodilla, pie, 1.6, lambda x, y, z, p=pie: BLANCO if math.dist((x, y, z), p) < 2 else
                 (HIELO[1] if h(x, y, z, 2) > 0.55 else HIELO[2] if h(x, y, z, 2) > 0.2 else HIELO[3]), r1=0.4)   # pierna de hielo puro
            for t in (0.35, 0.65):                                                    # anillos rojos en la pierna
                c = tuple(rodilla[j] + (pie[j] - rodilla[j]) * t for j in range(3))
                m.put(*c, ROJO[1])
    # escarcha en el suelo bajo la araña (sin anillos de telaraña: tapaban las patas)
    pieza(m, "suelo")
    for _ in range(160):
        a, r = rnd.uniform(0, math.tau), 12 * math.sqrt(rnd.random())
        m.put(math.cos(a) * r, 0, math.sin(a) * r, HIELO[1] if rnd.random() < 0.5 else BLANCO)
    return m


# ============================================================================= 6. Medusa de Aurora (la más bonita de la zona)
# Una medusa de hielo transparente que flota en el aire. Adentro le late un núcleo que cambia de color como la aurora
# boreal, y de la campana le cuelgan cintas largas de luz (verde, celeste, violeta y rosado) que ondulan. Cura a los
# otros monstruos con su luz, y sus cintas dejan quieto al que las toca.
AURORA = [(120, 255, 190), (90, 230, 255), (150, 150, 255), (220, 130, 255), (255, 140, 210)]


def medusa_aurora():
    m = nuevo()
    je.ESC = 1.25
    rnd = random.Random(31)
    CY = 22                                                                           # altura de la campana (flota)

    def campana(x, y, z):
        d = math.hypot(x, z)
        if (round(math.atan2(z, x) * 8 / math.pi) % 2 == 0) and y > CY + 1:
            return AURORA[int((y - CY) / 2) % 5]                                      # nervaduras de aurora
        return HIELO[2] if h(x, y, z) > 0.35 else HIELO[1]

    for y in range(CY, CY + 9):                                                       # campana: cáscara de hielo
        t = (y - CY) / 9.0
        r = 9.5 * math.sqrt(max(0.0, 1 - t * t))
        for k in range(max(8, int(r * 7))):
            a = math.tau * k / max(8, int(r * 7))
            m.put(math.cos(a) * r, y, math.sin(a) * r, campana(math.cos(a) * r, y, math.sin(a) * r))
    for x in range(-9, 10):                                                           # tapa de arriba
        for z in range(-9, 10):
            if x * x + z * z < 12:
                m.put(x, CY + 9, z, AURORA[1] if x * x + z * z < 4 else HIELO[1])
    # núcleo de aurora adentro: bandas de colores que suben
    for y in range(CY + 1, CY + 7):
        col = AURORA[(y - CY - 1) % len(AURORA)]
        bola(m, 0, y, 0, 4.2 - abs(y - CY - 4) * 0.5, 0.6, 4.2 - abs(y - CY - 4) * 0.5, col)
    # borde con volantes ondulados (faldón)
    for k in range(64):
        a = math.tau * k / 64
        ond = math.sin(a * 8) * 1.2
        for dr in range(3):
            r = 9.5 + dr * 0.8
            m.put(math.cos(a) * r, CY - dr * 0.7 + ond * 0.4, math.sin(a) * r, AURORA[(k // 8) % 5] if dr == 2 else HIELO[1])
    # carita tierna al frente
    for sx in (-1, 1):
        m.box(sx * 2.6 - 1, CY + 3, 9.0, 2, 2, 1, (30, 40, 90))
        m.put(sx * 2.6 - (1 if sx < 0 else 0), CY + 4, 9.2, BLANCO)
        m.put(sx * 4.6 - 0.5, CY + 2, 8.6, AURORA[4])                                 # mejillas rosadas
    m.box(-1, CY + 1.5, 9.2, 2, 1, 1, (30, 40, 90))
    # cintas de luz que cuelgan y ondulan (de colores de aurora, más oscuras abajo)
    for k in range(10):
        a = math.tau * k / 10 + 0.15
        col = AURORA[k % 5]
        r0 = 6 + (k % 2) * 2.5
        largo = 15 + (k % 3) * 3
        for i in range(int(largo * 2)):
            t = i / (largo * 2)
            y = CY - 1 - t * largo
            off = math.sin(t * 7 + k) * 2.2 * t
            px, pz = math.cos(a) * (r0 + off), math.sin(a) * (r0 + off)
            c = mezcla(col, (60, 80, 160), t * 0.7)
            m.put(px, y, pz, c)
            m.put(px + math.cos(a + math.pi / 2) * 0.7, y, pz + math.sin(a + math.pi / 2) * 0.7, c)
    for k in range(5):                                                                # brazos orales de cristal al centro
        a = math.tau * k / 5
        cristal(m, (math.cos(a) * 1.5, CY, math.sin(a) * 1.5), (math.cos(a) * 3, CY - 10 - k % 2 * 2, math.sin(a) * 3), 1.0)
    for _ in range(46):                                                               # chispitas de colores alrededor
        a, r = rnd.uniform(0, math.tau), rnd.uniform(11, 16)
        m.put(math.cos(a) * r, rnd.uniform(4, 34), math.sin(a) * r, rnd.choice(AURORA + [BLANCO]))
    return m


# ============================================================================= 6b. Sierpe Gélida (serpiente de cristal que nada en la nieve)
# Una serpiente larga hecha de placas hexagonales de hielo, que nada bajo la nieve como si fuera agua: se le ven
# arcos del lomo saliendo y hundiéndose. La cabeza tiene una corona de aletas de cristal y ojos de luz fría, y
# echa vaho helado. Se mueve bajo el suelo y sale a morder; donde emerge deja un anillo de hielo quebrado.
def sierpe_gelida():
    m = nuevo()
    je.ESC = 1.15
    rnd = random.Random(41)

    def escamas(x, y, z, cen):
        # placas hexagonales: borde blanco-escarcha, centro celeste, y una línea brillante por el lomo
        if y > cen[1] + 2.2:
            return HIELO[0]
        k = (round(x * 0.9) + round(z * 0.9) * 2 + round(y)) % 5
        return HIELO[1] if k == 0 else (HIELO[2] if h(x, y, z) > 0.35 else HIELO[3])

    # cuerpo: arcos que salen y se hunden en la nieve, de la cola (atrás) a la cabeza (adelante)
    pts = []
    for i in range(120):
        t = i / 119.0
        z = -26 + t * 40
        x = math.sin(t * 5.2) * 5
        y = max(-3.0, math.sin(t * math.pi * 3 - 0.4) * 7.5 + 2) if t < 0.85 else 2 + (t - 0.85) / 0.15 * 12
        pts.append((x, y, z))
    for i, p in enumerate(pts):
        r = 1.2 + 2.6 * min(1.0, i / 40.0)
        if p[1] + r < 0.2:
            continue                                                                  # bajo la nieve: no se ve
        bola(m, *p, r, r, r, lambda x, y, z, c=p: escamas(x, y, z, c), solo_si=lambda x, y, z: y >= 0)
        if i % 6 == 0 and p[1] > 1.5:
            cristal(m, (p[0], p[1] + r - 0.5, p[2]), (p[0], p[1] + r + 3.5, p[2] - 2.5), 0.9)   # aletas del lomo
    for i in range(1, len(pts)):                                                      # anillos de hielo quebrado donde entra y sale
        a, b = pts[i - 1], pts[i]
        if (a[1] - 0.5) * (b[1] - 0.5) < 0:
            for k in range(18):
                ang = math.tau * k / 18
                rr = 4.6 + (k % 3) * 0.6
                m.put(b[0] + math.cos(ang) * rr, 0, b[2] + math.sin(ang) * rr, HIELO[1] if k % 2 else NIEVE[0])
                if k % 4 == 0:
                    cristal(m, (b[0] + math.cos(ang) * rr, 0, b[2] + math.sin(ang) * rr),
                            (b[0] + math.cos(ang) * (rr + 2), 2.5, b[2] + math.sin(ang) * (rr + 2)), 0.7)
    # cabeza alzada
    cab = pts[-1]
    HX, HY, HZ = cab[0], cab[1] + 1, cab[2] + 2
    bola(m, HX, HY, HZ, 4.2, 3.4, 5.2, lambda x, y, z: escamas(x, y, z, (HX, HY, HZ)))
    tubo(m, [(HX, HY - 0.5, HZ + 4), (HX, HY - 1, HZ + 8)], [2.8, 2.0], HIELO[2])       # hocico
    tubo(m, [(HX, HY - 3, HZ + 3), (HX, HY - 4.2, HZ + 7)], [2.0, 1.4], HIELO[3])        # mandíbula abierta
    m.box(HX - 1.5, HY - 2.6, HZ + 5, 3, 1, 3, (30, 40, 90))                            # boca
    for sx in (-1, 1):
        cono(m, (HX + sx * 1.2, HY - 1.8, HZ + 7.5), (HX + sx * 1.1, HY - 3.8, HZ + 7.8), 0.5, BLANCO)   # colmillos
        m.box(HX + sx * 2.6 - 1, HY + 0.8, HZ + 3.6, 2, 1, 2, (190, 250, 255))          # ojos de luz fría
        m.put(HX + sx * 2.6 - (1 if sx < 0 else 0), HY + 1.4, HZ + 4.4, BLANCO)
        for k in range(3):                                                            # corona de aletas de cristal
            cristal(m, (HX + sx * 2, HY + 2, HZ - k * 1.6), (HX + sx * (6 + k), HY + 7 - k, HZ - 4 - k * 2.5), 1.1 - k * 0.15)
    cristal(m, (HX, HY + 3, HZ + 1), (HX, HY + 10, HZ - 3), 1.4)
    for k in range(30):                                                               # vaho helado saliendo de la boca
        t = k / 30.0
        m.put(HX + rnd.uniform(-1.5, 1.5) * (1 + t * 2), HY - 3 + rnd.uniform(-1, 1), HZ + 9 + t * 8,
              BLANCO if rnd.random() < 0.5 else HIELO[1])
    je.girar(m, 90)                                                                   # de perfil en la lámina: se ven los arcos
    return m


# ============================================================================= 6c. Vigía Sin Rostro (el gigante que da miedo)
# Un gigante flaco y encorvado, el doble de alto que un gato, hecho de piedra negra congelada. No tiene cara: donde
# debería estar hay una máscara de hielo rajada con una sola rendija vertical de luz fría. Detrás de la cabeza le
# crece un halo roto de carámbanos negros. Los brazos son larguísimos y llegan al suelo, terminan en garras de hielo
# que arrastra dejando surcos. Por el pecho abierto se le ven costillas de hielo y un corazón pálido que late lento.
# De los hombros le cuelgan cadenas de hielo. No corre: camina hacia ti sin parar, y si te agarra te congela.
def vigia_sin_rostro():
    m = nuevo()
    rnd = random.Random(55)
    PIEDRA = [(30, 34, 46), (22, 26, 36), (40, 46, 60)]
    piedra = lambda x, y, z: (HIELO[3] if h(x, y, z, 4) > 0.94 else PIEDRA[int(h(x, y, z) * 2.99)])
    NEGRO_H = [(24, 40, 70), (14, 26, 50), (40, 70, 110)]                           # hielo negro del halo

    def hielo_negro(punta):
        return lambda x, y, z: (HIELO[2] if math.dist((x, y, z), punta) < 1.6 else NEGRO_H[int(h(x, y, z) * 2.99)])

    # piernas largas y flacas, rodillas hacia adelante
    for sx, ad in ((-1, 2.0), (1, -1.5)):
        pieza(m, "pierna_i" if sx < 0 else "pierna_d", (sx * 3.5, 26, 0))
        tubo(m, [(sx * 3.5, 26, 0), (sx * 4, 15, ad + 3), (sx * 4.2, 3, ad), (sx * 4.2, 1, ad + 1)], [2.4, 1.9, 1.6, 1.6], piedra)
        bola(m, sx * 4.2, 1, ad + 2, 2.2, 1.2, 3.2, PIEDRA[1])
        for g in (-1, 1):
            cristal(m, (sx * 4.2 + g, 0.8, ad + 4.5), (sx * 4.2 + g * 1.4, 0.4, ad + 7), 0.6)
    # torso encorvado hacia adelante, con el pecho abierto
    pieza(m, "torso", (0, 25, -1))
    tubo(m, [(0, 26, -1), (0, 34, 0), (0, 41, 3)], [4.6, 5.2, 4.8], piedra, )
    for y in range(29, 39):                                                           # hueco del pecho: costillas de hielo
        for x in range(-3, 4):
            m.put(x, y, 5.0 + (y - 29) * 0.3, (8, 10, 18))
    for k in range(4):
        y = 30 + k * 2.2
        tubo(m, [(-4, y, 4.2 + k * 0.6), (0, y - 0.6, 6.6 + k * 0.6), (4, y, 4.2 + k * 0.6)], [0.6, 0.5, 0.6], HIELO[1])
    bola(m, 0, 33.5, 5.4, 1.7, 1.9, 1.3, lambda x, y, z: BLANCO if math.dist((x, y), (0, 34)) < 0.9 else (200, 230, 255))   # corazón pálido
    # hombros altos y huesudos con cadenas de hielo colgando
    for sx in (-1, 1):
        pieza(m, "torso")
        bola(m, sx * 6, 41, 2, 3.2, 2.6, 3, piedra)
        pieza(m, "cadena_i" if sx < 0 else "cadena_d", (sx * 7.2, 40, 1))
        for k in range(10):                                                           # cadena: eslabones alternados
            y = 39 - k * 1.6
            if k % 2:
                m.box(sx * 7.2 - 0.5, y, 1, 1, 1.4, 1, HIELO[2])
            else:
                m.box(sx * 7.2 - 1, y, 0.5, 2, 1, 1, HIELO[1])
    # brazos larguísimos que llegan al suelo, con garras de hielo
    for sx in (-1, 1):
        pieza(m, "brazo_i" if sx < 0 else "brazo_d", (sx * 6.5, 40, 2))
        codo = (sx * 9, 30, 5)
        mano = (sx * 9.5, 5, 9)
        tubo(m, [(sx * 6.5, 40, 2), codo, mano], [1.9, 1.5, 1.4], piedra)
        bola(m, *codo, 2, 2, 2, PIEDRA[2])
        for g in range(4):                                                            # dedos larguísimos de hielo
            a = math.radians(-50 + g * 33)
            cristal(m, mano, (mano[0] + math.sin(a) * 3.2 * sx, 0.5, mano[2] + 3 + math.cos(a) * 2.5), 0.7)
        pieza(m, "suelo")
        for k in range(7):                                                            # surcos que va dejando
            m.put(mano[0] - sx * 0.5 + (k % 2), 0, mano[2] - 3 - k * 1.6, HIELO[1])
    # cuello y cabeza colgando hacia adelante
    pieza(m, "cabeza", (0, 42, 3))
    tubo(m, [(0, 42, 3), (0, 45, 6)], [2.4, 2.4], piedra)
    bola(m, 0, 46.5, 8, 4.4, 5.2, 4.2, piedra)
    # máscara de hielo rajada, sin cara, con una sola rendija vertical de luz
    for y in range(42, 52):
        for x in range(-4, 5):
            d = (x / 4.4) ** 2 + ((y - 46.8) / 5.3) ** 2
            if d <= 1:
                z = 12.0 - d * 2.2
                raja = abs(x - (y - 47) * 0.35 - 1.5) < 0.5 and y > 44
                m.put(x, y, z, (120, 150, 190) if raja else (HIELO[1] if h(x, y, z) > 0.3 else HIELO[2]))
    for y in range(44, 50):                                                           # la rendija de luz fría
        m.put(0, y, 12.6, BLANCO if 46 <= y <= 47 else (190, 250, 255))
    # halo roto de carámbanos negros detrás de la cabeza
    pieza(m, "halo", (0, 47, 4))
    for k in range(13):
        a = math.radians(-160 + k * 26)
        if k in (4, 9):
            continue                                                                  # huecos: el halo está roto
        b = (math.cos(a) * 6.5, 47 + math.sin(a) * 6.5, 4)
        largo = 6 + (k % 3) * 3
        punta = (math.cos(a) * (6.5 + largo), 47 + math.sin(a) * (6.5 + largo), 2)
        cono(m, b, punta, 1.2, hielo_negro(punta), r1=0.4)
    # jirones de niebla helada que lo envuelven
    pieza(m, "fuera")
    for _ in range(90):
        a, r = rnd.uniform(0, math.tau), rnd.uniform(5, 12)
        m.put(math.cos(a) * r, rnd.uniform(0, 8) * rnd.random(), math.sin(a) * r, NIEVE[1] if rnd.random() < 0.6 else HIELO[1])
    for _ in range(20):
        m.put(rnd.uniform(-10, 10), rnd.uniform(20, 55), rnd.uniform(-6, 10), HIELO[1])
    return m


# La Sierpe Gélida (sierpe_gelida) quedó fuera de la lista; se guarda por si sirve en otra zona.
# La Medusa de Aurora (medusa_aurora) gustó, pero no como monstruo de hielo: queda guardada para otro elemento.
# Altura de cada uno respecto al Maine Coon (la pidió el diseño: 16 dic 2026).
TAMANO = {"Escarchito": 0.43, "Carámbalo": 0.68, "Cristarácnido": 3.0, "Cristalito": 0.35, "Errante Glacial": 2.2,
          "Espectro Helado": 1.5, "Gólem de Glaciar": 3.5, "Vigía Sin Rostro": 4.3}


def escalar(m, f):
    """Agranda (o achica) el modelo entero por f, muestreando el original (sin huecos)."""
    if abs(f - 1.0) < 0.02:
        return m
    viejo = m.v
    xs = [k[0] for k in viejo]; ys = [k[1] for k in viejo]; zs = [k[2] for k in viejo]
    y0 = min(ys)
    nuevo_v = {}
    for x in range(math.floor(min(xs) * f), math.ceil((max(xs) + 1) * f)):
        for y in range(0, math.ceil((max(ys) - y0 + 1) * f)):
            for z in range(math.floor(min(zs) * f), math.ceil((max(zs) + 1) * f)):
                c = viejo.get((math.floor(x / f), math.floor(y / f) + y0, math.floor(z / f)))
                if c is not None:
                    nuevo_v[(x, y, z)] = c
    piezas = getattr(viejo, "partes", None)
    if piezas is not None:
        con = je.VoxConPartes()
        for k, c in nuevo_v.items():
            con.parte = piezas.get((math.floor(k[0] / f), math.floor(k[1] / f) + y0, math.floor(k[2] / f)), "cuerpo")
            con[k] = c
        nuevo_v = con
    if getattr(m, "pivotes", None):
        m.pivotes = {n: (p[0] * f, (p[1] - y0) * f, p[2] * f) for n, p in m.pivotes.items()}
    m.v = nuevo_v
    return m


def con_tamano(nombre, fn, alto_gato):
    """El monstruo a la altura de TAMANO (en Maine Coons)."""
    m = fn()
    ys = [k[1] for k in m.v]
    return escalar(m, TAMANO[nombre] * alto_gato / (max(ys) - min(ys) + 1))


# Escarchito, Espectro Helado y Gólem de Glaciar son las bases que se repiten (con cambios) en los otros
# elementos: no cambiarlos sin avisar.
def cristalito():
    return cristalido(cria=True)


MONSTRUOS = [
    ("Escarchito", "aguanieve viva · débil, salen muchos", "Al morir se parte en dos chiquitos", escarchito),
    ("Carámbalo", "racimo de carámbanos · tirador", "Flota lejos y dispara carámbanos", carambalo),
    ("Cristarácnido", "araña de hielo negro · emboscada", "Se entierra en la nieve y salta encima", cristalido),
    ("Cristalito", "cría de Cristarácnido · en enjambre", "Salen en montón del nido de la madre", cristalito),
    ("Errante Glacial", "hombre de hielo · mago", "Camina y el suelo revienta en puntas de hielo", errante_glacial),
    ("Espectro Helado", "fantasma de hielo · mago", "Flota sin hacer ruido; su farol te roba el calor", espectro_ventisca),
    ("Vigía Sin Rostro", "gigante de hielo negro · raro", "Camina hacia ti sin parar; si te agarra, te congela", vigia_sin_rostro),
    ("Gólem de Glaciar", "roca y hielo · tanque", "Golpea el piso y suelta una onda de escarcha", golem_glaciar),
]


def main():
    """Todos en fila, de menor a mayor, a la MISMA escala que el Maine Coon (los tamaños de TAMANO)."""
    carpeta = os.path.join(RAIZ, "referencias", "monstruos")
    os.makedirs(carpeta, exist_ok=True)
    f_t = je._fuente("cardo/Cardo-Bold.ttf", 52)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 20)
    f_n = je._fuente("cardo/Cardo-Bold.ttf", 30)
    f_c = je._fuente("crimsontext/CrimsonText-Italic.ttf", 22)
    gato_m = je.md.maine_coon()
    ys = [k[1] for k in gato_m.v]
    alto_gato = max(ys) - min(ys) + 1
    figs = [("Maine Coon", "el gato de referencia", "1 gato", je.vx.render(gato_m, seed=3))]
    for nombre, tipo, hace, fn in sorted(MONSTRUOS, key=lambda t: TAMANO[t[0]]):
        m = con_tamano(nombre, fn, alto_gato)
        je.girar(m, -70)                                       # tres cuartos con la cara hacia el que mira
        figs.append((nombre, tipo, ("%.2g gatos" % TAMANO[nombre]).replace(".", ","), je.vx.render(m, seed=3)))
    sep = 70
    alto = max(f.height for *_, f in figs)
    ancho = sum(max(f.width, 320) for *_, f in figs) + sep * (len(figs) + 1)
    esc = min(1.0, 2600 / ancho, 900 / alto)
    anchos = [max(int(f.width * esc), int(f_n.getlength(n)) + 10) for n, _, _, f in figs]
    W, H = sum(anchos) + int(sep * esc) * (len(figs) + 1) + 80, int(alto * esc) + 380
    img = je._fondo(W, H, (120, 210, 255), (6, 12, 30))
    rnd = random.Random(2)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(900):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1.5, 2, 2.5, 3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 245, 255, rnd.randint(50, 170)))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 60), "Monstruos de las Cumbres Heladas", font=f_t, fill=(220, 240, 255), anchor="mm")
    d.text((W // 2, 112), "8 CRIATURAS ORIGINALES  ·  TODOS A LA MISMA ESCALA QUE EL GATO  ·  DISEÑO PARA APROBAR",
           font=f_e, fill=(130, 210, 255), anchor="mm")
    suelo = H - 190
    x = 40 + sep * esc
    for nombre, tipo, tam, fig in figs:
        f2 = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
        if nombre == "Maine Coon":
            f2.putalpha(f2.getchannel("A").point(lambda v: int(v * 0.75)))
        w = max(f2.width, int(f_n.getlength(nombre)) + 10)
        cx = x + w / 2
        som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse((cx - f2.width * 0.5, suelo - 14, cx + f2.width * 0.5, suelo + 14), fill=(0, 0, 0, 110))
        img.alpha_composite(som.filter(ImageFilter.GaussianBlur(8)))
        pos = (int(cx - f2.width / 2), suelo - f2.height)
        img.alpha_composite(f2, pos)
        img.alpha_composite(je._brillo(f2, W, H, pos))
        d = ImageDraw.Draw(img)
        d.text((cx, suelo + 34), nombre, font=f_n, fill=(232, 244, 255) if nombre != "Maine Coon" else (200, 210, 225), anchor="mm")
        d.text((cx, suelo + 68), tam, font=f_e, fill=(255, 220, 120), anchor="mm")
        x += w + sep * esc
    img.convert("RGB").save(os.path.join(carpeta, "hielo_diseno.png"))
    print("ok hielo_diseno", img.size)


if __name__ == "__main__":
    main()
