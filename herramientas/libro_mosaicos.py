#!/usr/bin/env python3
"""Láminas en mosaico del libro de la historia (intro de Feral Wars).

Cada lámina se pinta primero como una escena sencilla de formas y degradados, y después se pasa a MOSAICO:
teselas de Voronoi (más chicas en los bordes de las formas, para que se lean las siluetas), cada una con su
color medio, una variación leve de tono, un brillo de esmalte arriba a la izquierda y juntas oscuras de
argamasa entre ellas. Las teselas de oro brillan más, como el esmalte dorado de los mosaicos antiguos.

    python3 herramientas/libro_mosaicos.py            # todas
    python3 herramientas/libro_mosaicos.py guerra     # una

Salen en juego3d/historia/laminas/<id>.jpg (900 x 1200) más la tapa del libro (tapa.jpg) y el pergamino (papel.jpg).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, "juego3d", "historia", "laminas")
FUENTES = os.path.join(RAIZ, "juego", "fuentes")
W, H = 900, 1200

# paleta de esmaltes
ORO = (232, 178, 62)
ORO_CLARO = (255, 222, 120)
ORO_OSCURO = (150, 98, 30)
NARANJA = (226, 120, 40)       # gatos
AZUL = (52, 104, 196)          # perros
AZUL_NOCHE = (18, 24, 58)
AMATISTA = (150, 70, 220)
AMATISTA_CLARA = (214, 160, 255)
AMATISTA_OSCURA = (70, 26, 120)
ROJO = (178, 36, 34)
CREMA = (238, 224, 190)
NEGRO = (22, 18, 24)


# ---------------------------------------------------------------- pintura base

class Lienzo:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w, h), (0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def degradado(self, arriba, abajo, y0=0, y1=None, x0=0, x1=None):
        y1 = self.h if y1 is None else y1
        x1 = self.w if x1 is None else x1
        a = np.array(self.img).astype(np.float32)
        t = np.linspace(0, 1, y1 - y0)[:, None, None]
        col = np.array(arriba, np.float32) * (1 - t) + np.array(abajo, np.float32) * t
        a[y0:y1, x0:x1] = col
        self.img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        self.d = ImageDraw.Draw(self.img)

    def resplandor(self, cx, cy, r, color, fuerza=1.0):
        """Halo radial que se suma (luna, meteorito, cristal)."""
        a = np.array(self.img).astype(np.float32)
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        k = np.clip(1 - dist, 0, 1) ** 2 * fuerza
        a += k[..., None] * np.array(color, np.float32)[None, None, :]
        self.img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        self.d = ImageDraw.Draw(self.img)

    def poly(self, pts, col):
        self.d.polygon([(float(x), float(y)) for x, y in pts], fill=col)

    def elipse(self, cx, cy, rx, ry, col):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)

    def linea(self, pts, col, ancho):
        self.d.line([(float(x), float(y)) for x, y in pts], fill=col, width=int(ancho), joint="curve")

    def estrellas(self, n, y_max, rnd, tam=(2, 5), cols=(CREMA, ORO_CLARO, (200, 210, 255))):
        for _ in range(n):
            x, y = rnd.uniform(0, self.w), rnd.uniform(0, y_max)
            r = rnd.uniform(*tam)
            self.elipse(x, y, r, r, cols[rnd.integers(len(cols))])


def figura(L, fn, *args, contorno=(34, 22, 20), grosor=5, **kw):
    """Dibuja una figura en su propia capa y la pega con un contorno oscuro alrededor, como la fila de
    teselas negras que rodea a las figuras en los mosaicos antiguos (así se leen de lejos)."""
    T = Lienzo(L.w, L.h)
    T.img = Image.new("RGBA", (L.w, L.h), (0, 0, 0, 0))
    T.d = ImageDraw.Draw(T.img)
    fn(T, *args, **kw)
    alfa = T.img.split()[3]
    borde = alfa.filter(ImageFilter.MaxFilter(grosor * 2 + 1))
    L.img.paste(Image.new("RGB", (L.w, L.h), contorno), (0, 0), borde)
    L.img.paste(T.img.convert("RGB"), (0, 0), alfa)
    L.d = ImageDraw.Draw(L.img)


def capa(L, cx, cuello, alto, col, lado=1):
    """Capa de campeón que cae detrás del cuerpo."""
    s = alto / 100.0
    L.poly([(cx - 20 * s, cuello), (cx + 20 * s, cuello), (cx + 48 * s * -lado + 40 * s, cuello + 96 * s),
            (cx - 60 * s * lado, cuello + 104 * s), (cx - 44 * s * lado, cuello + 70 * s)], col)
    L.linea([(cx - 20 * s, cuello), (cx + 20 * s, cuello)], ORO, 6 * s)


def silueta_costa(cx, cy, ancho, alto, rnd, picos=7):
    """Isla vista de lejos: base recta en el mar y cerros encima."""
    pts = [(cx - ancho / 2, cy)]
    for i in range(1, picos * 4):
        t = i / (picos * 4)
        x = cx - ancho / 2 + ancho * t
        envol = math.sin(math.pi * t) ** 0.7
        y = cy - alto * envol * (0.55 + 0.45 * abs(math.sin(t * picos * math.pi + rnd.uniform(-.3, .3))))
        pts.append((x, y))
    pts.append((cx + ancho / 2, cy))
    return pts


def ondas(L, y0, y1, colores, rnd, filas=9):
    """Mar en bandas onduladas (como las filas de teselas de un mosaico romano)."""
    for i in range(filas):
        t = i / filas
        y = y0 + (y1 - y0) * t
        col = colores[i % len(colores)]
        pts = []
        fase = rnd.uniform(0, 6)
        for x in range(0, L.w + 30, 30):
            pts.append((x, y + 10 * math.sin(x / 55 + fase)))
        pts += [(L.w, y1), (0, y1)]
        L.poly(pts, col)


def _aclarar(col, k=1.25):
    return tuple(min(255, int(c * k)) for c in col)


def gato(L, cx, base, alto, col, ojo=ORO_CLARO, mirando=1, oscuro=None, collar=None):
    """Gato sentado de perfil: lomo curvo, pecho con gorguera clara, orejas en punta, ojo almendrado
    con la pupila en raya, bigotes y la cola enroscada delante de las patas."""
    s = alto / 100.0
    m = mirando
    oscuro = oscuro or tuple(int(c * 0.6) for c in col)
    claro = _aclarar(col)
    X = lambda dx: cx + dx * s * m
    Y = lambda dy: base - dy * s
    # cuerpo (gota: anca atrás, pecho adelante)
    cuerpo = [(X(-30), Y(0)), (X(-38), Y(14)), (X(-36), Y(34)), (X(-24), Y(52)), (X(-6), Y(62)), (X(10), Y(66)),
              (X(20), Y(56)), (X(22), Y(30)), (X(26), Y(0))]
    L.poly(cuerpo, col)
    # anca marcada
    L.elipse(X(-22), Y(18), 17 * s, 18 * s, oscuro)
    L.elipse(X(-20), Y(20), 14 * s, 15 * s, col)
    # pecho claro
    L.poly([(X(8), Y(64)), (X(22), Y(54)), (X(24), Y(30)), (X(14), Y(26)), (X(6), Y(44))], claro)
    # patas delanteras
    L.poly([(X(10), Y(0)), (X(24), Y(0)), (X(22), Y(34)), (X(12), Y(34))], col)
    L.elipse(X(20), Y(2), 7 * s, 4 * s, claro)
    L.linea([(X(16), Y(0)), (X(16), Y(28))], oscuro, 2.5 * s)
    # cola enroscada por delante
    L.linea([(X(-32), Y(4)), (X(-12), Y(-3)), (X(14), Y(-2)), (X(32), Y(6)), (X(36), Y(16))], col, 9 * s)
    L.elipse(X(36), Y(17), 5 * s, 5 * s, oscuro)
    # cabeza
    hx, hy = X(14), Y(80)
    L.elipse(hx, hy, 18 * s, 16 * s, col)
    # orejas
    for dx, alto_o in ((-10, 36), (6, 34)):
        bx = hx + dx * s * m
        L.poly([(bx - 8 * s, hy - 8 * s), (bx + 1 * s * m, hy - alto_o * s), (bx + 9 * s, hy - 9 * s)], col)
        L.poly([(bx - 4 * s, hy - 10 * s), (bx + 1 * s * m, hy - (alto_o - 9) * s), (bx + 5 * s, hy - 11 * s)], oscuro)
    # mejilla y hocico
    L.elipse(hx + 12 * s * m, hy + 6 * s, 10 * s, 8 * s, col)
    L.elipse(hx + 11 * s * m, hy + 9 * s, 7 * s, 5 * s, claro)
    L.elipse(hx + 21 * s * m, hy + 3 * s, 2.6 * s, 2.2 * s, (210, 110, 120))
    # ojo almendrado con pupila en raya
    ex, ey = hx + 9 * s * m, hy - 3 * s
    L.poly([(ex - 7 * s, ey), (ex, ey - 4.5 * s), (ex + 7 * s, ey), (ex, ey + 4 * s)], ojo)
    L.poly([(ex - 1.2 * s, ey - 4 * s), (ex + 1.2 * s, ey - 4 * s), (ex + 1.2 * s, ey + 3.5 * s), (ex - 1.2 * s, ey + 3.5 * s)], NEGRO)
    # bigotes
    for k in (-1, 0, 1):
        L.linea([(hx + 18 * s * m, hy + 7 * s), (hx + 40 * s * m, hy + (4 + k * 5) * s)], CREMA, max(1, 1.5 * s))
    if collar:
        L.linea([(hx - 10 * s * m, hy + 14 * s), (hx + 12 * s * m, hy + 16 * s)], collar, 5 * s)
        L.elipse(hx + 2 * s * m, hy + 19 * s, 4 * s, 4 * s, collar)


def perro(L, cx, base, alto, col, ojo=ORO_CLARO, mirando=1, oscuro=None, collar=None):
    """Perro sentado de perfil: pecho hondo, cuello fuerte, hocico largo, oreja caída y cola alzada."""
    s = alto / 100.0
    m = mirando
    oscuro = oscuro or tuple(int(c * 0.6) for c in col)
    claro = _aclarar(col, 1.22)
    X = lambda dx: cx + dx * s * m
    Y = lambda dy: base - dy * s
    # cola alzada atrás
    L.linea([(X(-30), Y(14)), (X(-46), Y(26)), (X(-52), Y(46)), (X(-48), Y(58))], oscuro, 9 * s)
    cuerpo = [(X(-34), Y(0)), (X(-42), Y(18)), (X(-36), Y(40)), (X(-18), Y(58)), (X(2), Y(74)), (X(18), Y(76)),
              (X(28), Y(60)), (X(30), Y(30)), (X(32), Y(0))]
    L.poly(cuerpo, col)
    L.elipse(X(-24), Y(20), 19 * s, 20 * s, oscuro)
    L.elipse(X(-22), Y(22), 16 * s, 17 * s, col)
    L.poly([(X(10), Y(74)), (X(28), Y(62)), (X(30), Y(30)), (X(18), Y(24)), (X(8), Y(48))], claro)
    L.poly([(X(14), Y(0)), (X(30), Y(0)), (X(28), Y(38)), (X(16), Y(38))], col)
    L.elipse(X(26), Y(2), 8 * s, 4.5 * s, claro)
    L.linea([(X(21), Y(0)), (X(21), Y(32))], oscuro, 2.5 * s)
    # cabeza
    hx, hy = X(18), Y(88)
    L.elipse(hx, hy, 18 * s, 17 * s, col)
    # hocico largo y nariz
    L.poly([(hx + 6 * s * m, hy - 8 * s), (hx + 34 * s * m, hy - 3 * s), (hx + 37 * s * m, hy + 6 * s),
            (hx + 32 * s * m, hy + 12 * s), (hx + 6 * s * m, hy + 13 * s)], col)
    L.poly([(hx + 8 * s * m, hy + 6 * s), (hx + 34 * s * m, hy + 8 * s), (hx + 30 * s * m, hy + 13 * s), (hx + 8 * s * m, hy + 13 * s)], claro)
    L.elipse(hx + 35 * s * m, hy - 1 * s, 4.5 * s, 4 * s, NEGRO)
    # ceja y ojo
    L.linea([(hx + 2 * s * m, hy - 10 * s), (hx + 14 * s * m, hy - 8 * s)], oscuro, 3 * s)
    L.elipse(hx + 9 * s * m, hy - 4 * s, 4.2 * s, 3.6 * s, ojo)
    L.elipse(hx + 10 * s * m, hy - 4 * s, 1.8 * s, 2.4 * s, NEGRO)
    # oreja caída
    L.poly([(hx - 12 * s * m, hy - 14 * s), (hx + 2 * s * m, hy - 17 * s), (hx - 2 * s * m, hy + 4 * s),
            (hx - 8 * s * m, hy + 20 * s), (hx - 18 * s * m, hy + 14 * s)], oscuro)
    if collar:
        L.linea([(hx - 14 * s * m, hy + 18 * s), (hx + 12 * s * m, hy + 22 * s)], collar, 6 * s)
        L.elipse(hx, hy + 26 * s, 4.5 * s, 4.5 * s, collar)


def alce(L, cx, base, alto, mirando=1):
    """Alce gigante guerrero, de frente: cornamenta de palas, yelmo, hombreras, peto y faldón de placas,
    capa verde musgo y un hacha de dos filos alzada. No es de ningún bando: es uno de los otros pueblos."""
    s = alto / 112.0
    m = mirando
    X = lambda dx: cx + dx * s * m
    Y = lambda dy: base - dy * s
    P = lambda pts: [(X(a), Y(b)) for a, b in pts]
    PIEL, PIEL_O, PIEL_C = (112, 70, 40), (66, 40, 24), (150, 100, 62)
    ACERO, ACERO_O, ACERO_C = (150, 156, 168), (86, 90, 104), (205, 210, 222)
    HUESO, HUESO_O = (226, 206, 160), (160, 136, 96)
    CAPA, CAPA_O = (44, 84, 58), (26, 52, 36)
    # capa que cae detrás de los hombros
    L.poly(P([(-26, 72), (26, 72), (36, 40), (40, 6), (22, 12), (0, 4), (-22, 12), (-40, 6), (-36, 40)]), CAPA)
    L.poly(P([(-30, 60), (-36, 40), (-40, 6), (-28, 9), (-26, 40)]), CAPA_O)
    L.poly(P([(30, 60), (36, 40), (40, 6), (28, 9), (26, 40)]), CAPA_O)
    # piernas con grebas y pezuñas
    for lado in (-1, 1):
        L.poly(P([(lado * 3, 40), (lado * 17, 40), (lado * 16, 4), (lado * 5, 4)]), PIEL)
        L.poly(P([(lado * 4, 24), (lado * 17, 24), (lado * 16, 6), (lado * 5, 6)]), ACERO)
        L.poly(P([(lado * 4, 24), (lado * 17, 24), (lado * 17, 21), (lado * 4, 21)]), ORO)
        L.linea(P([(lado * 10.5, 21), (lado * 10.5, 7)]), ACERO_O, 2 * s)
        L.poly(P([(lado * 3, 6), (lado * 18, 6), (lado * 19, 0), (lado * 2, 0)]), NEGRO)
        L.linea(P([(lado * 10.5, 5), (lado * 10.5, 0)]), PIEL_O, 1.6 * s)
    # faldón de placas
    L.poly(P([(-24, 48), (24, 48), (27, 30), (-27, 30)]), (84, 52, 30))
    for i in range(5):
        x0 = -27 + i * 10.8
        L.poly(P([(x0 + 1, 46), (x0 + 10, 46), (x0 + 10.5, 31), (x0 + 0.5, 31)]), ACERO if i % 2 == 0 else ACERO_O)
        L.linea(P([(x0 + 0.8, 31.5), (x0 + 10.2, 31.5)]), ORO, 1.8 * s)
    # cinturón
    L.poly(P([(-25, 51), (25, 51), (25, 46), (-25, 46)]), (60, 36, 22))
    L.poly(P([(-4, 52), (4, 52), (4, 45), (-4, 45)]), ORO)
    # torso: pelaje y peto
    L.poly(P([(-24, 72), (24, 72), (22, 50), (-22, 50)]), PIEL)
    L.poly(P([(-17, 70), (17, 70), (15, 52), (0, 49), (-15, 52)]), ACERO)
    L.poly(P([(0, 70), (17, 70), (15, 52), (0, 49)]), ACERO_O)
    L.linea(P([(-17, 70), (-15, 52), (0, 49), (15, 52), (17, 70)]), ORO, 2.4 * s)
    # brazo izquierdo colgando, puño cerrado con guantelete
    L.poly(P([(-24, 72), (-32, 70), (-36, 50), (-30, 46), (-25, 56)]), PIEL)
    L.poly(P([(-36, 52), (-29, 48), (-31, 40), (-38, 42)]), ACERO)
    L.elipse(X(-34), Y(39), 5 * s, 4.5 * s, ACERO_O)
    # brazo derecho alzado con el hacha
    L.linea(P([(24, 68), (40, 72), (47, 82)]), PIEL, 10 * s)
    L.poly(P([(41, 74), (47, 79), (50, 86), (44, 84)]), ACERO)
    # hacha: mango largo y dos filos en media luna
    L.linea(P([(40, 56), (52, 110)]), (90, 56, 28), 3.6 * s)
    L.linea(P([(42.8, 68.6), (43.6, 72.2)]), ORO, 4.2 * s)
    hx, hy = 50.6, 103.5
    for lado in (-1, 1):
        L.poly(P([(hx, hy + 5), (hx + lado * 6, hy + 8), (hx + lado * 15, hy + 13), (hx + lado * 13, hy + 2),
                  (hx + lado * 15, hy - 9), (hx + lado * 6, hy - 4), (hx, hy - 4)]), ACERO)
        L.linea(P([(hx + lado * 15, hy + 13), (hx + lado * 13, hy + 2), (hx + lado * 15, hy - 9)]), ACERO_C, 2.2 * s)
    L.elipse(X(hx), Y(hy + 0.5), 3 * s, 4 * s, ORO)
    # hombreras
    for lado in (-1, 1):
        L.elipse(X(lado * 25), Y(70), 11 * s, 7.5 * s, ORO_OSCURO)
        L.elipse(X(lado * 25), Y(70.6), 9.8 * s, 6.4 * s, ACERO)
        L.elipse(X(lado * 23), Y(72), 4 * s, 2.4 * s, ACERO_C)
    # cuello y papada (la "campana" del alce)
    L.poly(P([(-9, 80), (9, 80), (10, 70), (-10, 70)]), PIEL)
    # cornamenta de palas con puntas
    for lado in (-1, 1):
        pala = [(lado * 7, 88), (lado * 16, 90), (lado * 26, 91), (lado * 38, 93), (lado * 42, 100),
                (lado * 38, 101), (lado * 36, 108), (lado * 33, 101), (lado * 30, 106), (lado * 27, 100),
                (lado * 24, 104), (lado * 21, 98), (lado * 17, 100), (lado * 14, 95), (lado * 8, 93)]
        L.poly(P(pala), HUESO)
        L.poly(P([(lado * 9, 89), (lado * 26, 91), (lado * 36, 94), (lado * 26, 94), (lado * 12, 92)]), HUESO_O)
        # púa de abajo hacia adelante
        L.poly(P([(lado * 12, 89), (lado * 19, 84), (lado * 16, 89)]), HUESO)
    # orejas
    for lado in (-1, 1):
        L.poly(P([(lado * 7, 86), (lado * 19, 88), (lado * 22, 85), (lado * 10, 82)]), PIEL_O)
    # cabeza larga de frente: frente ancha, hocico que cae y nariz abultada
    # campana bajo el hocico
    L.poly(P([(-3.5, 60), (3.5, 60), (2.6, 50), (0, 46), (-2.6, 50)]), PIEL_O)
    L.poly(P([(-9, 90), (9, 90), (10, 83), (7.5, 74), (6.5, 67), (8.5, 62), (6.5, 56.5), (-6.5, 56.5), (-8.5, 62),
              (-6.5, 67), (-7.5, 74), (-10, 83)]), PIEL)
    L.poly(P([(-3, 88), (3, 88), (2.4, 67), (-2.4, 67)]), PIEL_C)
    L.poly(P([(-6.8, 66), (6.8, 66), (8.6, 62), (6.6, 56.5), (-6.6, 56.5), (-8.6, 62)]), PIEL_O)
    L.elipse(X(-3.6), Y(60.5), 1.6 * s, 2.2 * s, NEGRO)
    L.elipse(X(3.6), Y(60.5), 1.6 * s, 2.2 * s, NEGRO)
    # yelmo: frontal de acero con borde de oro y una gema verde
    L.poly(P([(-8.5, 89.5), (8.5, 89.5), (8, 83.5), (0, 81), (-8, 83.5)]), ACERO)
    L.linea(P([(-8, 83.5), (0, 81), (8, 83.5)]), ORO, 1.8 * s)
    L.poly(P([(-2.4, 94), (2.4, 94), (1.6, 89), (-1.6, 89)]), ACERO_O)
    L.elipse(X(0), Y(86), 1.8 * s, 1.8 * s, (70, 200, 120))
    # ojos fieros bajo el yelmo
    for lado in (-1, 1):
        L.poly(P([(lado * 2.6, 81), (lado * 8.6, 82.4), (lado * 7.8, 78.4), (lado * 3.2, 78.6)]), (255, 214, 90))
        L.elipse(X(lado * 5.8), Y(80.2), 1.1 * s, 1.3 * s, NEGRO)


def caido(L, cx, base, largo):
    """Un guerrero caído boca abajo, con el yelmo puesto (no se sabe de qué pueblo era), la espada rota a un lado
    y el escudo volcado."""
    s = largo / 100.0
    X = lambda dx: cx + dx * s
    Y = lambda dy: base - dy * s
    P = lambda pts: [(X(a), Y(b)) for a, b in pts]
    ACERO, ACERO_O = (170, 176, 190), (104, 110, 126)
    TELA, TELA_O = (176, 40, 40), (104, 24, 28)
    # capa desparramada en el suelo
    L.poly(P([(-26, 12), (8, 16), (30, 8), (34, 0), (-10, -2), (-34, 2)]), TELA_O)
    # piernas
    L.poly(P([(14, 10), (44, 9), (50, 3), (46, 0), (14, 2)]), (120, 124, 138))
    L.poly(P([(14, 4), (40, 14), (46, 12), (44, 7), (16, -1)]), (96, 100, 116))
    L.poly(P([(44, 9), (52, 8), (52, 2), (46, 1)]), NEGRO)
    L.poly(P([(40, 14), (47, 16), (48, 11), (44, 9)]), NEGRO)
    # torso con cota y tabardo
    L.poly(P([(-18, 14), (16, 15), (18, 2), (-18, 0)]), ACERO)
    L.poly(P([(-10, 14), (8, 15), (9, 2), (-10, 1)]), TELA)
    L.linea(P([(-18, 14), (16, 15)]), ORO_OSCURO, 2.2 * s)
    # brazo estirado hacia la espada
    L.linea(P([(-14, 12), (-30, 20), (-40, 18)]), ACERO_O, 6 * s)
    L.elipse(X(-42), Y(18), 3.6 * s, 3 * s, ACERO_O)
    # yelmo cerrado, ladeado sobre el suelo
    L.elipse(X(-25), Y(8), 10 * s, 8.5 * s, ACERO)
    L.poly(P([(-33, 9), (-17, 10), (-17, 7.5), (-33, 6.5)]), NEGRO)
    L.linea(P([(-25, 16.5), (-22, 23), (-17, 25)]), (150, 34, 34), 3 * s)
    # espada rota y escudo volcado
    L.linea(P([(-46, 18), (-56, 30)]), (205, 210, 222), 3 * s)
    L.linea(P([(-62, 4), (-74, 10)]), (205, 210, 222), 3 * s)
    L.linea(P([(-44.5, 15), (-49, 21)]), ORO, 4 * s)
    L.elipse(X(58), Y(6), 13 * s, 6 * s, ACERO_O)
    L.elipse(X(58), Y(6.5), 10.5 * s, 4.6 * s, (96, 70, 46))
    L.elipse(X(58), Y(6.5), 2.6 * s, 1.6 * s, ORO_OSCURO)


def estandarte(L, x, y_suelo, alto, col, emblema, rnd):
    """Asta con bandera de cola de golondrina y el emblema del bando (huella o colmillo)."""
    L.linea([(x, y_suelo), (x, y_suelo - alto)], ORO_OSCURO, 7)
    top = y_suelo - alto
    w, h = 90, 120
    L.poly([(x, top + 6), (x + w, top + 6), (x + w, top + h), (x + w / 2, top + h - 26), (x, top + h)], col)
    L.linea([(x, top + 6), (x + w, top + 6)], ORO, 6)
    cx, cy = x + w / 2, top + 50
    if emblema == "huella":
        L.elipse(cx, cy + 10, 16, 13, ORO_CLARO)
        for dx, dy in [(-16, -10), (-6, -20), (6, -20), (16, -10)]:
            L.elipse(cx + dx, cy + dy, 6, 7, ORO_CLARO)
    else:  # colmillo
        L.poly([(cx - 16, cy - 20), (cx + 16, cy - 20), (cx, cy + 26)], CREMA)
        L.poly([(cx - 9, cy - 20), (cx + 9, cy - 20), (cx, cy + 8)], ORO_CLARO)


def espada(L, x0, y0, x1, y1, ancho=8):
    L.linea([(x0, y0), (x1, y1)], (205, 210, 222), ancho)
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    gx, gy = x0 + ux * 26, y0 + uy * 26
    L.linea([(gx - uy * 22, gy + ux * 22), (gx + uy * 22, gy - ux * 22)], ORO, 9)
    L.elipse(x0, y0, 8, 8, ORO)


def grieta(L, pts, rnd, ancho=30):
    """La Herida del Cielo: grieta irregular con otro cielo violeta y dorado adentro."""
    izq, der = [], []
    for i, (x, y) in enumerate(pts):
        t = i / (len(pts) - 1)
        w = ancho * math.sin(math.pi * t) ** 0.8 + 2
        izq.append((x - w * rnd.uniform(.6, 1.2), y - w * .25))
        der.append((x + w * rnd.uniform(.6, 1.2), y + w * .25))
    forma = izq + der[::-1]
    L.poly(forma, AMATISTA_OSCURA)
    interior = [((a[0] * .6 + b[0] * .4), (a[1] * .6 + b[1] * .4)) for a, b in zip(izq, der)]
    interior2 = [((a[0] * .4 + b[0] * .6), (a[1] * .4 + b[1] * .6)) for a, b in zip(izq, der)]
    L.poly(interior + interior2[::-1], AMATISTA)
    L.linea(pts, ORO_CLARO, 5)
    for i in range(1, len(pts) - 1, 2):
        x, y = pts[i]
        L.elipse(x + rnd.uniform(-8, 8), y + rnd.uniform(-8, 8), 3, 3, CREMA)
    L.linea(izq, (255, 236, 255), 3)
    L.linea(der, (255, 236, 255), 3)


def camino_grieta(x0, y0, x1, y1, rnd, n=14, desvio=26):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t + (rnd.uniform(-desvio, desvio) if 0 < i < n else 0)
        y = y0 + (y1 - y0) * t + (rnd.uniform(-desvio * .5, desvio * .5) if 0 < i < n else 0)
        pts.append((x, y))
    return pts


def cristal(L, cx, base, alto, ancho, rnd):
    """La Amatista Caída: un colmillo de cristal morado con caras de luz."""
    punta = (cx + ancho * 0.08, base - alto)
    caras = [
        ([(cx - ancho / 2, base), (cx - ancho * 0.22, base - alto * 0.62), punta, (cx - ancho * 0.05, base)], AMATISTA_OSCURA),
        ([(cx - ancho * 0.05, base), punta, (cx + ancho * 0.2, base - alto * 0.66), (cx + ancho * 0.24, base)], AMATISTA),
        ([(cx + ancho * 0.24, base), (cx + ancho * 0.2, base - alto * 0.66), punta, (cx + ancho / 2, base - alto * 0.18), (cx + ancho / 2, base)],
         (120, 52, 190)),
        ([(cx - ancho * 0.18, base - alto * 0.55), punta, (cx - ancho * 0.02, base - alto * 0.5)], AMATISTA_CLARA),
    ]
    for pts, col in caras:
        L.poly(pts, col)
    L.linea([(cx - ancho * 0.05, base), punta], (240, 210, 255), 4)
    # esquirlas a los lados
    for lado in (-1, 1):
        for k in range(2):
            x = cx + lado * ancho * (0.6 + 0.25 * k)
            h = alto * (0.28 - 0.1 * k)
            L.poly([(x - 18, base), (x + lado * 6, base - h), (x + 20, base)], AMATISTA if k == 0 else AMATISTA_OSCURA)


def marco(L, rnd, col_banda=(70, 30, 22), grosor=46):
    """Marco del mosaico: banda oscura con cuadros de oro y una línea de esmalte claro."""
    g = grosor
    for x0, y0, x1, y1 in [(0, 0, L.w, g), (0, L.h - g, L.w, L.h), (0, 0, g, L.h), (L.w - g, 0, L.w, L.h)]:
        L.d.rectangle([x0, y0, x1, y1], fill=col_banda)
    paso = 46
    for x in range(0, L.w, paso):
        for y in (g / 2, L.h - g / 2):
            L.d.regular_polygon((x + paso / 2, y, 11), 4, rotation=45, fill=ORO)
    for y in range(0, L.h, paso):
        for x in (g / 2, L.w - g / 2):
            L.d.regular_polygon((x, y + paso / 2, 11), 4, rotation=45, fill=ORO)
    L.d.rectangle([g, g, L.w - g, L.h - g], outline=ORO_CLARO, width=6)
    L.d.rectangle([g + 6, g + 6, L.w - g - 6, L.h - g - 6], outline=(40, 18, 14), width=4)


# ---------------------------------------------------------------- las láminas

def lamina_prologo(rnd):
    """El cielo entero: noche de luna llena sobre el mar y las dos islas lejanas."""
    L = Lienzo()
    L.degradado(AZUL_NOCHE, (52, 62, 120), 0, 760)
    L.estrellas(140, 700, rnd, (2, 5))
    L.resplandor(450, 260, 260, (90, 90, 60), 0.8)
    L.elipse(450, 260, 92, 92, (246, 236, 196))
    L.elipse(430, 240, 22, 18, (226, 214, 170))
    L.elipse(478, 290, 14, 12, (226, 214, 170))
    L.poly(silueta_costa(190, 760, 330, 130, rnd), (30, 34, 60))
    L.poly(silueta_costa(720, 760, 300, 110, rnd, 6), (26, 32, 66))
    # luces de los pueblos
    for x in (130, 170, 230, 660, 700, 760):
        L.elipse(x, 742 + rnd.uniform(-6, 6), 4, 4, NARANJA if x < 450 else (140, 180, 255))
    ondas(L, 760, 1200, [(30, 48, 104), (40, 64, 130), (24, 40, 90)], rnd, 10)
    # el reflejo de la luna
    for i in range(9):
        y = 790 + i * 42
        w = 70 - i * 6
        L.poly([(450 - w, y), (450 + w, y), (450 + w * .7, y + 12), (450 - w * .7, y + 12)], (210, 200, 160))
    # dos viejos, un gato y un perro, miran el cielo desde la orilla
    L.poly([(60, 1200), (60, 1080), (300, 1050), (420, 1110), (420, 1200)], (40, 30, 34))
    figura(L, gato, 200, 1074, 210, (92, 76, 96), mirando=1, oscuro=(54, 42, 60))
    L.poly([(560, 1200), (580, 1100), (840, 1070), (840, 1200)], (40, 30, 34))
    figura(L, perro, 700, 1094, 200, (104, 84, 74), mirando=-1, oscuro=(62, 48, 44))
    marco(L, rnd)
    return L.img


def lamina_guerra(rnd):
    """La Guerra de los Tres Siglos: cielo de sangre, gatos contra perros, espadas cruzadas, y en medio un alce
    gigante de otro pueblo con su hacha alzada sobre un guerrero caído (otras razas también pelearon)."""
    L = Lienzo()
    L.degradado((120, 24, 24), (230, 120, 50), 0, 820)
    L.resplandor(450, 640, 420, (120, 50, 10), 0.9)
    # humo y cerros quemados
    L.poly(silueta_costa(450, 830, 1100, 220, rnd, 3), (80, 28, 24))
    L.poly(silueta_costa(260, 860, 700, 140, rnd, 2), (60, 22, 20))
    L.degradado((70, 30, 24), (40, 18, 18), 820, 1200)
    # huesos en el campo
    for _ in range(14):
        x, y = rnd.uniform(80, 820), rnd.uniform(1050, 1150)
        L.linea([(x - 16, y), (x + 16, y + rnd.uniform(-6, 6))], CREMA, 6)
    # estandartes
    estandarte(L, 76, 900, 380, NARANJA, "huella", rnd)
    estandarte(L, 734, 900, 380, AZUL, "colmillo", rnd)
    # los dos ejércitos (filas de siluetas)
    for i in range(5):
        figura(L, gato, 80 + i * 56, 990 + (i % 2) * 22, 120 - i * 8, (60, 34, 36), ojo=(255, 190, 60), mirando=1,
               oscuro=(36, 20, 22), grosor=3)
        figura(L, perro, 830 - i * 56, 992 + (i % 2) * 22, 124 - i * 8, (40, 38, 60), ojo=(255, 230, 120), mirando=-1,
               oscuro=(24, 22, 40), grosor=3)
    # los dos campeones al centro, espadas cruzadas sobre ellos
    espada(L, 330, 400, 570, 150, 14)
    espada(L, 570, 400, 330, 150, 14)
    L.resplandor(450, 275, 90, (255, 220, 120), 1.0)
    # el alce gigante de otro pueblo, con el hacha alzada sobre un guerrero caído
    L.resplandor(450, 760, 300, (90, 40, 10), 0.7)
    figura(L, alce, 440, 1092, 540, grosor=6)
    figura(L, caido, 440, 1138, 270, grosor=4)
    figura(L, capa, 196, 1150 - 240 * 0.82, 240, (150, 30, 30), lado=1)
    figura(L, gato, 196, 1150, 240, NARANJA, ojo=ORO_CLARO, mirando=1, oscuro=(140, 64, 20), collar=ORO)
    figura(L, capa, 722, 1150 - 240 * 0.86, 240, (30, 40, 110), lado=-1)
    figura(L, perro, 722, 1150, 240, AZUL, ojo=ORO_CLARO, mirando=-1, oscuro=(28, 56, 120), collar=ORO)
    marco(L, rnd)
    return L.img


def lamina_reparto(rnd):
    """El Reparto: el mapa del mundo dividido sobre la mesa y las dos patas que lo firman."""
    L = Lienzo()
    L.degradado((52, 30, 24), (30, 18, 16))
    # velas
    for x in (130, 770):
        L.d.rectangle([x - 18, 140, x + 18, 330], fill=CREMA)
        L.resplandor(x, 110, 120, (200, 140, 40), 1.0)
        L.poly([(x, 70), (x - 12, 120), (x + 12, 120)], ORO_CLARO)
    # pergamino del mapa
    L.poly([(110, 360), (790, 340), (810, 980), (90, 1000)], (214, 190, 140))
    L.d.rectangle([90, 990, 810, 1010], fill=(170, 140, 96))
    # mar del mapa
    L.poly([(150, 400), (750, 390), (760, 940), (140, 950)], (120, 150, 170))
    # tierra de los gatos (naranja) y de los perros (azul): todo el mapa con dueño
    L.poly([(170, 430), (440, 420), (420, 600), (380, 760), (430, 920), (160, 920)], (214, 128, 52))
    L.poly([(470, 420), (730, 410), (740, 910), (470, 920), (510, 760), (470, 600)], (64, 112, 190))
    # la línea del Reparto, en oro
    L.linea([(450, 380), (445, 600), (452, 760), (448, 950)], ORO, 9)
    # huellas sobre cada mitad (las firmas)
    for cx, col in ((300, (120, 50, 20)), (600, (20, 40, 100))):
        cy = 690
        L.elipse(cx, cy + 14, 30, 24, col)
        for dx, dy in [(-30, -16), (-11, -36), (11, -36), (30, -16)]:
            L.elipse(cx + dx, cy + dy, 11, 13, col)
    # pluma y tintero
    L.elipse(680, 1080, 46, 30, (30, 26, 40))
    L.linea([(680, 1060), (800, 860)], CREMA, 12)
    L.linea([(800, 860), (830, 800)], ORO_CLARO, 8)
    # dos patas en el borde: la de gato y la de perro, que firman
    for cx, col, osc in ((230, NARANJA, (140, 64, 20)), (620, AZUL, (28, 56, 120))):
        L.elipse(cx, 1130, 92, 70, col)
        L.elipse(cx, 1140, 34, 26, osc)
        for dx in (-50, -18, 18, 50):
            L.elipse(cx + dx, 1088 - (12 if abs(dx) < 30 else 0), 15, 17, osc)
    # sello de cera
    L.elipse(450, 1080, 54, 54, ROJO)
    L.elipse(450, 1080, 36, 36, (210, 60, 50))
    marco(L, rnd)
    return L.img


def lamina_paz(rnd):
    """Cien años de paz: sol, el paso de la frontera hecho mercado, una caravana y fieras en el bosque."""
    L = Lienzo()
    L.degradado((120, 190, 230), (250, 226, 170), 0, 700)
    L.resplandor(700, 200, 260, (120, 90, 30), 1.0)
    L.elipse(700, 200, 70, 70, ORO_CLARO)
    for i in range(16):
        a = i / 16 * math.tau
        L.poly([(700 + math.cos(a) * 82, 200 + math.sin(a) * 82), (700 + math.cos(a + .1) * 130, 200 + math.sin(a + .1) * 130),
                (700 + math.cos(a + .2) * 82, 200 + math.sin(a + .2) * 82)], ORO)
    # cerros verdes
    L.poly(silueta_costa(250, 720, 760, 240, rnd, 5), (70, 130, 70))
    L.poly(silueta_costa(700, 740, 700, 190, rnd, 4), (90, 150, 80))
    L.degradado((120, 170, 80), (90, 130, 60), 700, 1200)
    # bosque oscuro a la izquierda con ojos de fieras
    for i in range(7):
        x = 70 + i * 40
        L.poly([(x - 40, 820), (x, 560 + (i % 3) * 30), (x + 40, 820)], (34, 70, 40))
    for x, y, col in ((120, 760, (255, 220, 80)), (200, 790, (255, 120, 60))):
        L.elipse(x, y, 7, 5, col)
        L.elipse(x + 22, y, 7, 5, col)
    # camino
    L.poly([(400, 1200), (520, 700), (560, 700), (760, 1200)], (210, 180, 120))
    # el viejo fuerte de la frontera, ahora mercado con toldos
    L.d.rectangle([520, 560, 700, 720], fill=(170, 150, 130))
    for i, col in enumerate((NARANJA, AZUL, NARANJA, AZUL)):
        x = 520 + i * 45
        L.poly([(x, 600), (x + 45, 600), (x + 22, 570)], col)
        L.d.rectangle([x + 4, 520, x + 41, 540], fill=(150, 130, 110))
    L.d.rectangle([590, 650, 630, 720], fill=(60, 40, 30))
    # caravana
    L.d.rectangle([450, 930, 650, 1030], fill=(150, 90, 40))
    L.poly([(440, 930), (660, 930), (620, 860), (480, 860)], CREMA)
    for x in (490, 610):
        L.elipse(x, 1040, 34, 34, (60, 40, 30))
        L.elipse(x, 1040, 12, 12, ORO)
    # un gato y un perro que comercian
    figura(L, gato, 250, 1130, 210, NARANJA, mirando=1, oscuro=(150, 70, 24))
    figura(L, perro, 760, 1136, 210, AZUL, mirando=-1, oscuro=(30, 60, 130))
    L.elipse(450, 1120, 26, 26, ORO_CLARO)  # una moneda entre los dos
    marco(L, rnd)
    return L.img


def lamina_estrella(rnd):
    """La noche en que cayó la estrella: la Amatista Caída cruza el cielo y lo deja herido."""
    L = Lienzo()
    L.degradado((10, 10, 34), (44, 28, 84), 0, 860)
    L.estrellas(160, 820, rnd, (2, 4))
    L.resplandor(380, 380, 460, (70, 30, 110), 1.0)
    # el meteorito arrastra su cola de fuego violeta...
    hx, hy = 660, 660
    L.poly([(hx - 30, hy - 10), (40, 60), (110, 40), (hx + 14, hy - 36)], (110, 40, 170))
    L.poly([(hx - 14, hy - 14), (150, 150), (190, 130), (hx + 8, hy - 26)], AMATISTA)
    L.poly([(hx - 6, hy - 12), (330, 340), (350, 326), (hx + 2, hy - 18)], AMATISTA_CLARA)
    # ...y donde pasó, el cielo quedó roto: la Herida del Cielo, con otro cielo adentro
    pts = camino_grieta(70, 230, 600, 560, rnd, 14, 34)
    grieta(L, pts, rnd, 62)
    for x, y in pts[2:-2]:
        L.elipse(x + rnd.uniform(-12, 12), y + rnd.uniform(-8, 8), 4, 4, ORO_CLARO)
    L.resplandor(hx, hy, 240, (170, 100, 220), 1.2)
    L.elipse(hx, hy, 46, 46, (250, 230, 255))
    L.elipse(hx, hy, 26, 26, (255, 255, 255))
    # el mar que espera abajo y la costa con un gato y un perro asustados
    ondas(L, 860, 1200, [(30, 26, 70), (48, 34, 96), (24, 20, 56)], rnd, 9)
    for i in range(6):
        y = 880 + i * 40
        L.poly([(660 - 60 + i * 8, y), (660 + 60 - i * 8, y), (660 + 40, y + 10), (660 - 40, y + 10)], (150, 90, 200))
    L.poly([(40, 1200), (40, 1090), (320, 1070), (380, 1200)], (34, 24, 40))
    figura(L, gato, 140, 1100, 170, (96, 80, 120), ojo=AMATISTA_CLARA, mirando=1, oscuro=(58, 46, 76))
    figura(L, perro, 300, 1108, 170, (90, 84, 124), ojo=AMATISTA_CLARA, mirando=1, oscuro=(52, 48, 78))
    marco(L, rnd, (34, 18, 50))
    return L.img


def lamina_astrava(rnd):
    """Astrava: la isla nueva con la Amatista clavada al centro, ruinas, plantas raras y monstruos."""
    L = Lienzo()
    L.degradado((40, 24, 80), (210, 140, 170), 0, 760)
    pts = camino_grieta(150, 110, 770, 230, rnd, 12, 22)
    grieta(L, pts, rnd, 40)
    L.estrellas(60, 400, rnd, (1.5, 3.5))
    ondas(L, 760, 1200, [(40, 60, 120), (60, 80, 150), (30, 46, 100)], rnd, 9)
    # la isla
    L.poly(silueta_costa(450, 900, 760, 230, rnd, 5), (60, 70, 60))
    L.poly([(90, 900), (810, 900), (760, 960), (140, 960)], (40, 50, 44))
    # vetas de luz en las piedras
    for _ in range(9):
        x = rnd.uniform(160, 740)
        y = rnd.uniform(760, 900)
        L.linea([(x, y), (x + rnd.uniform(-40, 40), y + rnd.uniform(10, 40))], AMATISTA_CLARA, 4)
    # ruinas antiguas
    for x, h in ((200, 160), (250, 110), (650, 140), (700, 90)):
        L.d.rectangle([x - 16, 860 - h, x + 16, 880], fill=(150, 140, 160))
        L.d.rectangle([x - 22, 860 - h, x + 22, 870 - h], fill=(180, 170, 190))
    L.d.rectangle([184, 690, 266, 706], fill=(180, 170, 190))
    # la Amatista Caída
    L.resplandor(450, 560, 380, (90, 40, 140), 1.2)
    cristal(L, 450, 870, 560, 210, rnd)
    # plantas raras de hojas luminosas
    for x in (120, 330, 580, 800):
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.45
            L.linea([(x, 900), (x + math.cos(a) * 70, 900 + math.sin(a) * 70)], (80, 220, 180), 7)
            L.elipse(x + math.cos(a) * 74, 900 + math.sin(a) * 74, 8, 8, (170, 255, 220))
    # monstruos nuevos: sombras con ojos de colores en la orilla
    for x, col in ((150, (255, 90, 60)), (330, (120, 220, 255)), (600, (255, 230, 90)), (780, (255, 60, 60))):
        L.poly([(x - 50, 1200), (x - 40, 1050), (x - 10, 990), (x + 30, 1000), (x + 52, 1060), (x + 60, 1200)], (24, 20, 34))
        L.poly([(x - 30, 1000), (x - 44, 950), (x - 10, 994)], (24, 20, 34))
        L.poly([(x + 20, 998), (x + 40, 946), (x + 34, 1006)], (24, 20, 34))
        L.elipse(x - 8, 1030, 8, 6, col)
        L.elipse(x + 18, 1030, 8, 6, col)
    marco(L, rnd, (34, 18, 50))
    return L.img


def lamina_presente(rnd):
    """Los reinos se preparan: los dos estandartes frente a frente y la Herida brillando en el horizonte."""
    L = Lienzo()
    L.degradado((24, 20, 46), (120, 70, 110), 0, 820)
    L.estrellas(60, 600, rnd)
    pts = camino_grieta(110, 250, 790, 320, rnd, 12, 22)
    L.resplandor(450, 300, 360, (80, 30, 120), 1.0)
    grieta(L, pts, rnd, 52)
    ondas(L, 700, 1200, [(40, 40, 90), (56, 50, 110), (34, 34, 80)], rnd, 12)
    # Astrava lejos con la Amatista
    L.poly(silueta_costa(450, 720, 220, 50, rnd, 3), (40, 34, 60))
    cristal(L, 450, 714, 120, 46, rnd)
    L.resplandor(450, 660, 120, (140, 70, 200), 1.0)
    # las dos orillas
    L.poly([(0, 1200), (0, 860), (330, 880), (420, 1200)], (60, 40, 34))
    L.poly([(900, 1200), (900, 860), (570, 880), (480, 1200)], (34, 40, 66))
    estandarte(L, 120, 940, 400, NARANJA, "huella", rnd)
    estandarte(L, 690, 940, 400, AZUL, "colmillo", rnd)
    # el campeón de cada bando mira hacia Astrava, con la espada en alto
    L.poly([(0, 1200), (0, 1080), (450, 1050), (900, 1080), (900, 1200)], (46, 36, 40))
    figura(L, capa, 250, 1160 - 280 * 0.82, 280, (150, 30, 30), lado=1)
    figura(L, gato, 250, 1160, 280, NARANJA, mirando=1, oscuro=(140, 64, 20), collar=ORO)
    figura(L, capa, 650, 1160 - 280 * 0.86, 280, (30, 40, 110), lado=-1)
    figura(L, perro, 650, 1160, 280, AZUL, mirando=-1, oscuro=(28, 56, 120), collar=ORO)
    marco(L, rnd)
    return L.img


LAMINAS = {
    "prologo": lamina_prologo,
    "guerra": lamina_guerra,
    "reparto": lamina_reparto,
    "paz": lamina_paz,
    "estrella": lamina_estrella,
    "astrava": lamina_astrava,
    "presente": lamina_presente,
}


# ---------------------------------------------------------------- de pintura a mosaico

# zonas de teselas finas por lámina (la cara del alce y el guerrero caído de la guerra)
FINAS = {
    "guerra": [(330, 600, 560, 860, 6.5), (300, 1050, 620, 1150, 7)],
}


def mosaico(img, rnd, paso=13, paso_borde=6, junta=1.7, finas=()):
    """Pasa una pintura a teselas: Voronoi con más teselas en los bordes, color medio, esmalte y juntas.
    finas: zonas (x0, y0, x1, y1, paso) con teselas más chicas, para caras y detalles que deben leerse."""
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    gris = a.mean(axis=2)
    gx = np.abs(np.diff(gris, axis=1, prepend=gris[:, :1]))
    gy = np.abs(np.diff(gris, axis=0, prepend=gris[:1, :]))
    borde = np.asarray(Image.fromarray(np.clip((gx + gy) * 3, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))
    # semillas: rejilla movida en toda la lámina y más densa donde hay borde
    pts = []
    for y in np.arange(paso / 2, h, paso):
        for x in np.arange(paso / 2 + (paso / 2 if int(y / paso) % 2 else 0), w, paso):
            pts.append((x + rnd.uniform(-paso * .3, paso * .3), y + rnd.uniform(-paso * .3, paso * .3)))
    for y in np.arange(paso_borde / 2, h, paso_borde):
        for x in np.arange(paso_borde / 2, w, paso_borde):
            if borde[int(y), int(x)] > 40:
                pts.append((x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)))
    for x0, y0, x1, y1, pf in finas:
        for y in np.arange(y0 + pf / 2, y1, pf):
            for x in np.arange(x0 + pf / 2, x1, pf):
                pts.append((x + rnd.uniform(-pf * .3, pf * .3), y + rnd.uniform(-pf * .3, pf * .3)))
    pts = np.array(pts)
    yy, xx = np.mgrid[0:h, 0:w]
    pix = np.stack([xx.ravel(), yy.ravel()], 1).astype(np.float32)
    # dos vueltas de Lloyd: teselas más parejas
    for _ in range(2):
        _, idx = cKDTree(pts).query(pix, k=1)
        cnt = np.bincount(idx, minlength=len(pts)).astype(np.float32)
        sx = np.bincount(idx, weights=pix[:, 0], minlength=len(pts))
        sy = np.bincount(idx, weights=pix[:, 1], minlength=len(pts))
        ok = cnt > 0
        pts[ok, 0] = sx[ok] / cnt[ok]
        pts[ok, 1] = sy[ok] / cnt[ok]
    dist, idx = cKDTree(pts).query(pix, k=2)
    i0 = idx[:, 0]
    flat = a.reshape(-1, 3)
    cnt = np.bincount(i0, minlength=len(pts)).astype(np.float32).clip(1)
    col = np.stack([np.bincount(i0, weights=flat[:, c], minlength=len(pts)) for c in range(3)], 1) / cnt[:, None]
    # cada tesela con un tono propio (esmalte hecho a mano)
    jit = rnd.normal(1.0, 0.055, (len(pts), 1))
    col = col * jit + rnd.normal(0, 4, (len(pts), 3))
    # el oro brilla más y varía más
    oro = (col[:, 0] > 180) & (col[:, 1] > 130) & (col[:, 2] < 120)
    col[oro] *= rnd.uniform(0.92, 1.18, (oro.sum(), 1))
    out = col[i0]
    # brillo de esmalte: más claro arriba a la izquierda de cada tesela
    dx = pix[:, 0] - pts[i0, 0]
    dy = pix[:, 1] - pts[i0, 1]
    luz = 1.0 + (-dx - dy) / (paso * 2.4) * 0.16
    out *= luz.clip(0.82, 1.2)[:, None]
    # juntas de argamasa donde las dos teselas más cercanas están a la misma distancia
    gap = dist[:, 1] - dist[:, 0]
    jm = np.clip(1 - gap / junta, 0, 1)[:, None]
    argamasa = np.array([46, 36, 30], np.float32)
    out = out * (1 - jm) + argamasa * jm
    # sombra suave de la junta hacia adentro (relieve)
    js = np.clip(1 - gap / (junta * 3.2), 0, 1)[:, None] * 0.22
    out *= (1 - js)
    out = out.reshape(h, w, 3).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out)


def envejecer(img, rnd):
    """Un velo de los años: viñeta cálida y algunas teselas gastadas."""
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    vig = 1 - np.clip(r - 0.75, 0, 1) * 0.45
    a *= vig[..., None]
    a = a * 0.92 + np.array([24, 16, 6], np.float32) * 0.08 * 3
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ---------------------------------------------------------------- pergamino y tapa

def papel(rnd, w=1024, h=1400):
    """Hoja de pergamino: tono crema con manchas, fibras y bordes tostados."""
    base = np.zeros((h, w, 3), np.float32) + np.array([232, 214, 172], np.float32)
    ruido = np.zeros((h, w), np.float32)
    for esc, peso in ((256, 0.5), (64, 0.3), (16, 0.15), (4, 0.05)):
        chico = rnd.random((h // esc + 2, w // esc + 2)).astype(np.float32)
        grande = np.asarray(Image.fromarray((chico * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
        ruido += grande * peso
    base *= (0.86 + 0.22 * ruido)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.maximum(np.abs(xx - w / 2) / (w / 2), np.abs(yy - h / 2) / (h / 2))
    borde = np.clip((r - 0.82) / 0.18, 0, 1) ** 1.6
    base = base * (1 - borde[..., None] * 0.45) + np.array([120, 76, 36], np.float32) * borde[..., None] * 0.2
    # manchas de té
    img = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    capa = Image.new("L", (w, h), 0)
    dd = ImageDraw.Draw(capa)
    for _ in range(7):
        x, y, rr = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(40, 140)
        dd.ellipse([x - rr, y - rr, x + rr, y + rr], outline=60, width=int(rnd.uniform(2, 5)))
        dd.ellipse([x - rr * .9, y - rr * .9, x + rr * .9, y + rr * .9], fill=14)
    capa = capa.filter(ImageFilter.GaussianBlur(3))
    m = np.asarray(capa).astype(np.float32)[..., None] / 255
    a = np.asarray(img).astype(np.float32) * (1 - m * 0.5) + np.array([150, 100, 50], np.float32) * m * 0.5
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def tapa(rnd, w=1024, h=1400):
    """Tapa de cuero rojo oscuro con esquineras de oro, el título grabado y la Amatista en mosaico al centro."""
    a = np.zeros((h, w, 3), np.float32) + np.array([96, 28, 26], np.float32)
    chico = rnd.random((h // 6, w // 6)).astype(np.float32)
    grano = np.asarray(Image.fromarray((chico * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    a *= (0.8 + 0.3 * grano)[..., None]
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([50, 50, w - 50, h - 50], outline=ORO, width=10)
    d.rectangle([76, 76, w - 76, h - 76], outline=ORO_OSCURO, width=4)
    for cx, cy in ((50, 50), (w - 50, 50), (50, h - 50), (w - 50, h - 50)):
        d.regular_polygon((cx, cy, 70), 4, rotation=45, fill=ORO)
        d.regular_polygon((cx, cy, 40), 4, rotation=45, fill=ORO_OSCURO)
    # medallón con la Amatista en mosaico
    L = Lienzo(520, 520)
    L.degradado((30, 16, 50), (80, 40, 110))
    L.resplandor(260, 300, 300, (120, 60, 170), 1.2)
    cristal(L, 260, 450, 380, 150, rnd)
    medal = mosaico(L.img, rnd, paso=13, paso_borde=7)
    mask = Image.new("L", (520, 520), 0)
    ImageDraw.Draw(mask).ellipse([10, 10, 510, 510], fill=255)
    d.ellipse([w / 2 - 280, 470 - 280 + 260, w / 2 + 280, 470 + 280 + 260], fill=ORO)
    img.paste(medal, (int(w / 2 - 260), 470), mask)
    try:
        f1 = ImageFont.truetype(os.path.join(FUENTES, "Cardo-Bold.ttf"), 120)
        f2 = ImageFont.truetype(os.path.join(FUENTES, "CrimsonText-Italic.ttf"), 64)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    for txt, f, y in (("FERAL WARS", f1, 200), ("Crónica de las Bestias", f2, 360), ("Libro primero", f2, 1110)):
        tw = d.textlength(txt, font=f)
        d.text(((w - tw) / 2 + 4, y + 4), txt, font=f, fill=(40, 10, 10))
        d.text(((w - tw) / 2, y), txt, font=f, fill=ORO_CLARO)
    return img


def main():
    os.makedirs(SALIDA, exist_ok=True)
    pedidos = sys.argv[1:] or list(LAMINAS) + ["papel", "tapa"]
    for i, nombre in enumerate(LAMINAS):
        if nombre not in pedidos:
            continue
        rnd = np.random.default_rng(1000 + i)
        pintura = LAMINAS[nombre](rnd)
        img = envejecer(mosaico(pintura, rnd, finas=FINAS.get(nombre, ())), rnd)
        img.save(os.path.join(SALIDA, nombre + ".jpg"), quality=90)
        print("lámina", nombre)
    if "papel" in pedidos:
        papel(np.random.default_rng(7)).save(os.path.join(SALIDA, "papel.jpg"), quality=88)
        print("papel")
    if "tapa" in pedidos:
        tapa(np.random.default_rng(8)).save(os.path.join(SALIDA, "tapa.jpg"), quality=90)
        print("tapa")


if __name__ == "__main__":
    main()
