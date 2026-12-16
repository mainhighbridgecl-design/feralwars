"""Monstruos del Santuario Solar (Santuario del Alba, elemento luz): SOLO DISEÑO para aprobar, todavía no van al juego.

Se diseñan directo a su tamaño real (1 vóxel = 1/24 de bloque, como los personajes: el Maine Coon mide 44), sin
agrandar un dibujo chico: así cada pluma, cada borde de oro y cada grabado de la armadura es un vóxel propio.
Herramientas de modelado: las de los jefes (herramientas/jefes_elementales.py). El frente mira a +Z.

Uso: python3 herramientas/monstruos_solar.py   ->  referencias/monstruos/solar_arcangel.png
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

h, mezcla, degradado = je.h, je.mezcla, je.degradado

# ----------------------------------------------------------------------------- paleta
MARMOL = [(252, 250, 244), (240, 236, 226), (224, 218, 206), (204, 196, 184), (176, 168, 158)]
ORO = [(255, 248, 206), (255, 226, 128), (246, 190, 70), (214, 146, 40), (164, 100, 26), (112, 64, 20)]
CELESTE = [(226, 244, 255), (170, 214, 255), (110, 168, 246), (66, 112, 214), (40, 66, 160), (26, 36, 96)]
LUZ = [(255, 255, 255), (255, 252, 226), (255, 238, 160), (255, 214, 96)]
PLUMA = [(255, 255, 252), (250, 247, 238), (238, 232, 218), (220, 212, 196), (196, 186, 170)]
SOMBRA = (70, 58, 64)


def nuevo():
    je.ESC = 1.0
    m = je.ModeloEscalado()
    m.pivotes = {}
    return m


def pieza(m, nombre, pivote=None):
    je.parte(m, nombre)
    if pivote is not None:
        m.pivotes[nombre] = tuple(pivote)


def V(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def suma(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def norm(a):
    l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def punto(m, p, col):
    m.v[(math.floor(p[0]), math.floor(p[1]), math.floor(p[2]))] = col


def caparazon(m, c, r, fn, grosor=1.6, solo_si=None):
    """Elipsoide hueco (una placa de armadura): fn(x, y, z, u) con u = (nx, ny, nz) la dirección desde el centro."""
    cx, cy, cz = c
    rx, ry, rz = r
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                dx, dy, dz = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry, (z + 0.5 - cz) / rz
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                if d <= 1.0 and d >= 1.0 - grosor / min(rx, ry, rz):
                    if solo_si is None or solo_si(x, y, z, (dx, dy, dz)):
                        col = fn(x, y, z, (dx, dy, dz))
                        if col is None:
                            m.v.pop((x, y, z), None)            # None = tallado (visores, ranuras)
                        else:
                            m.v[(x, y, z)] = col


def lleno(m, c, r, fn, solo_si=None):
    caparazon(m, c, r, fn, grosor=99, solo_si=solo_si)


def hoja(m, base, eje, ancho_dir, largo, ancho, fn, grosor=1.2, perfil=None, curva=0.0, normal=None):
    """Una lámina (pluma, placa, hoja de espada): va de base a lo largo de eje, ancho a los lados (ancho_dir), con
    grosor en la normal. perfil(t) da la mitad del ancho (0..1) en cada punto t del largo. curva: se dobla hacia la
    normal (como una pluma). fn(t, s) con s = -1..1 de un borde al otro."""
    eje, ancho_dir = norm(eje), norm(ancho_dir)
    n = norm(normal or cruz(eje, ancho_dir))
    perfil = perfil or (lambda t: math.sin(math.pi * min(1.0, t * 1.15)) ** 0.6)
    pasos = max(2, int(largo * 2.2))
    for i in range(pasos + 1):
        t = i / pasos
        w = ancho * perfil(t)
        if w <= 0.05:
            continue
        cen = suma(suma(base, eje, t * largo), n, curva * (t * t))
        cols = max(1, int(w * 2.4))
        for j in range(-cols, cols + 1):
            s = j / cols
            p = suma(cen, ancho_dir, s * w)
            col = fn(t, s)
            for g in range(int(grosor * 2) + 1):
                punto(m, suma(p, n, -g * 0.5), col)


def placa_local(m, cen, eu, ev, radio, fn):
    """Lámina maciza en un marco propio (eu, ev en el plano; la normal sale de eu × ev hacia adelante). Recorre los
    vóxeles de la caja y le pregunta a fn(i, j, k) (coordenadas locales) por el color, o None si no va: así no quedan
    huecos aunque la lámina esté girada o curvada."""
    eu, ev = norm(eu), norm(ev)
    en = norm(cruz(eu, ev))
    for x in range(math.floor(cen[0] - radio), math.ceil(cen[0] + radio) + 1):
        for y in range(math.floor(cen[1] - radio), math.ceil(cen[1] + radio) + 1):
            for z in range(math.floor(cen[2] - radio), math.ceil(cen[2] + radio) + 1):
                d = (x + 0.5 - cen[0], y + 0.5 - cen[1], z + 0.5 - cen[2])
                i = d[0] * eu[0] + d[1] * eu[1] + d[2] * eu[2]
                j = d[0] * ev[0] + d[1] * ev[1] + d[2] * ev[2]
                k = d[0] * en[0] + d[1] * en[1] + d[2] * en[2]
                c = fn(i, j, k)
                if c is not None:
                    m.v[(x, y, z)] = c


def anillo(m, c, r, eje_a, eje_b, fn, grosor=1.0, ancho=1.0):
    """Aro: centro c, radio r, en el plano de eje_a y eje_b."""
    pasos = int(r * 9) + 8
    for i in range(pasos):
        a = math.tau * i / pasos
        for dr in [k * 0.5 for k in range(int(ancho * 2) + 1)]:
            for dg in [k * 0.5 for k in range(int(grosor * 2) + 1)]:
                rr = r - ancho / 2 + dr
                p = (c[0] + (math.cos(a) * eje_a[0] + math.sin(a) * eje_b[0]) * rr,
                     c[1] + (math.cos(a) * eje_a[1] + math.sin(a) * eje_b[1]) * rr,
                     c[2] + (math.cos(a) * eje_a[2] + math.sin(a) * eje_b[2]) * rr)
                n = norm(cruz(eje_a, eje_b))
                punto(m, suma(p, n, dg - grosor / 2), fn(a, dr / max(ancho, 0.5)))


# ----------------------------------------------------------------------------- la Arcángel Guerrera
# Una guerrera celestial de mármol blanco y oro, sin rostro: un yelmo cerrado con el visor en T de luz pura. Dos
# grandes alas arqueadas hacia arriba, pluma por pluma (huesos, cobertoras en tres filas, secundarias y primarias
# largas con las puntas de oro y un filo celeste que brilla). Hombreras en forma de sol con rayos, peto con filigrana
# y la gema del alba en el pecho, faldar de placas con un tabardo celeste bordado, grebas con rodilleras de oro.
# En la mano derecha, la Espada del Cénit (hoja de luz cristalina con guarda de alas); en la izquierda, un escudo de
# cometa con el sol en relieve. Un halo de rayos flota detrás de la cabeza y su cabello de luz cae por la espalda.

def arcangel_guerrera():
    m = nuevo()
    rnd = random.Random(7)

    def marmol(x, y, z, u=None):
        v = h(x // 4, y // 4, z // 4, 3)                         # vetas grandes y suaves, no ruido
        return MARMOL[1] if v > 0.8 else MARMOL[0]

    def placa(borde=0.8, linea=None, fondo=marmol, oro=ORO[2]):
        """Placa de armadura: mármol con el borde de oro (u: la dirección, |u.y| grande = arriba/abajo)."""
        def f(x, y, z, u):
            if linea and linea(x, y, z, u):
                return ORO[1] if h(x, y, z, 9) > 0.5 else ORO[2]
            return fondo(x, y, z)
        return f

    # --------------------------------------------------------------- piernas: grebas, rodilleras y escarpes
    for sx, adelante in ((-1, 3.0), (1, -1.0)):           # contrapposto: la izquierda adelanta un poco
        cad = (sx * 6.5, 50, 0)
        rod = (sx * 7.5, 28, 2 + adelante)
        tob = (sx * 7.5, 7, adelante * 0.6)
        lado = "d" if sx > 0 else "i"
        # muslo (pieza pierna_*, gira en la cadera) con la malla celeste
        pieza(m, "pierna_" + lado, cad)
        je.tubo(m, [cad, rod], [6.2, 4.6], lambda x, y, z: CELESTE[3] if h(x, y, z, 4) > 0.5 else CELESTE[4], paso=0.5)
        # greba, rodillera y escarpe (pieza canilla_*, gira en la rodilla: dobla la pierna al caminar)
        pieza(m, "canilla_" + lado, rod)
        je.tubo(m, [rod, tob], [4.4, 3.0], lambda x, y, z: marmol(x, y, z), paso=0.5)
        # filigrana: una línea de oro por delante de la greba y aros en el tobillo
        for i in range(30):
            t = i / 29
            p = suma(rod, V(tob, rod), t)
            punto(m, (p[0], p[1], p[2] + 3.9 - t * 1.1), ORO[1] if i % 5 else LUZ[2])
            punto(m, (p[0] + 0.6, p[1], p[2] + 3.6 - t * 1.1), ORO[2])
        for yy in (9, 10):
            je.tubo(m, [(tob[0] - 0.1, yy, tob[2]), (tob[0] + 0.1, yy, tob[2])], [3.6, 3.6],
                    lambda x, y, z: ORO[2], paso=0.5)
        # rodillera de oro con una puntita de sol
        caparazon(m, (rod[0], rod[1] + 1, rod[2] + 2.5), (4.2, 4.6, 3.2),
                  lambda x, y, z, u: ORO[1] if u[2] > 0.6 else ORO[3], grosor=2.2,
                  solo_si=lambda x, y, z, u: u[2] > -0.1)
        je.cono(m, (rod[0], rod[1] + 4, rod[2] + 4.5), (rod[0], rod[1] + 9, rod[2] + 6), 1.4, lambda x, y, z: ORO[1])
        punto(m, (rod[0], rod[1] + 1, rod[2] + 5.6), CELESTE[1])
        # escarpe puntiagudo (pies largos de guerrera celestial)
        je.tubo(m, [(tob[0], 4.5, tob[2] - 2), (tob[0], 3, tob[2] + 4), (tob[0], 1.5, tob[2] + 10)],
                [3.4, 2.8, 1.0], lambda x, y, z: MARMOL[1] if z < tob[2] + 6 else ORO[2], paso=0.4)
        je.tubo(m, [(tob[0] - 3, 0.8, tob[2] - 1), (tob[0] + 3, 0.8, tob[2] - 1)], [1.0, 1.0], lambda x, y, z: ORO[3])
        # ala chiquita de oro en el talón
        for k in range(4):
            je.cono(m, (tob[0] + sx * 2.5, 7 - k, tob[2] - 2), (tob[0] + sx * 6, 11 - k * 1.6, tob[2] - 6 - k), 0.9,
                    lambda x, y, z: ORO[1])

    # --------------------------------------------------------------- faldar de placas y tabardo celeste
    pieza(m, "cuerpo", (0, 50, 0))
    for fila in range(4):                                    # cuatro filas de lamas que se abren hacia abajo
        y0 = 54 - fila * 4.2
        r = 9.0 + fila * 1.6
        n_lamas = 14
        for k in range(n_lamas):
            a0 = math.tau * k / n_lamas
            if abs(math.sin(a0)) > 0.93 and math.sin(a0) > 0 and fila > 0:
                continue                                     # abertura delante para el tabardo
            for aa in [a0 + d * 0.02 for d in range(-10, 11)]:
                for dy in range(6):
                    rr = r + dy * 0.35
                    p = (math.cos(aa) * rr, y0 - dy, math.sin(aa) * rr * 0.82)
                    borde = abs(aa - a0) > 0.17 or dy == 5
                    punto(m, p, ORO[2] if borde else (MARMOL[1] if (k + fila) % 2 else MARMOL[2]))
                    punto(m, (p[0] * 0.94, p[1], p[2] * 0.94), MARMOL[3])
    # cinturón de oro con la hebilla del sol
    je.tubo(m, [(-9.6, 56, 0), (9.6, 56, 0)], [0.1, 0.1], ORO[2])
    caparazon(m, (0, 56, 0), (9.8, 2.2, 7.4), lambda x, y, z, u: ORO[1] if (x + y) % 3 else ORO[3], grosor=1.8)
    lleno(m, (0, 56, 7.2), (2.6, 2.6, 1.0), lambda x, y, z, u: LUZ[1] if abs(x) + abs(y - 56) < 2 else ORO[1])

    def tabardo(t, s):
        if abs(s) > 0.86 or t > 0.97:
            return ORO[1] if h(t * 40, s * 9, 0, 2) > 0.3 else ORO[2]
        if abs(s) > 0.74:
            return CELESTE[1]
        # sol bordado
        d = math.hypot(s * 4.5, (t - 0.42) * 30)
        if d < 2.0:
            return LUZ[1]
        if d < 3.4 and int(math.degrees(math.atan2(s, t - 0.42)) / 30) % 2 == 0:
            return ORO[1]
        return CELESTE[3] if h(t * 50, s * 10, 1, 3) > 0.25 else CELESTE[4]
    pieza(m, "tabardo", (0, 54, 8.2))                        # se mece al caminar
    hoja(m, (0, 54, 8.2), (0, -1, 0.12), (1, 0, 0), 44, 5.4, tabardo, grosor=1.0,
         perfil=lambda t: 1.0 - 0.15 * t + (0.25 if t > 0.94 else 0), normal=(0, 0, 1))
    pieza(m, "capa", (0, 54, -8.0))
    hoja(m, (0, 54, -8.0), (0, -1, -0.2), (1, 0, 0), 50, 7.5, tabardo, grosor=1.0,
         perfil=lambda t: 1.0 + 0.2 * t, normal=(0, 0, -1))
    pieza(m, "cuerpo")

    # --------------------------------------------------------------- torso: cintura, peto con filigrana, gola
    def peto(x, y, z, u):
        # vena central de oro, dos curvas de filigrana bajo el pecho y el borde
        if abs(x) < 0.8 and u[2] > 0.3:
            return ORO[1]
        if u[2] > 0.2 and abs(y - (64 - 0.08 * x * x)) < 0.6:
            return ORO[2]
        if u[2] > 0.2 and abs(math.hypot(x, (y - 70) * 1.2) - 6.5) < 0.55:
            return ORO[1]
        if abs(u[1]) > 0.86:
            return ORO[3]
        return marmol(x, y, z)
    je.tubo(m, [(0, 56, 0), (0, 62, 0)], [6.4, 7.0], lambda x, y, z: CELESTE[4])
    caparazon(m, (0, 63, 0), (8.0, 7.5, 6.0), peto, grosor=2.4)
    caparazon(m, (0, 72, 0), (12.0, 8.5, 7.6), peto, grosor=2.6)
    for sx in (-1, 1):                                       # el pecho (dos domos suaves)
        caparazon(m, (sx * 4.6, 72, 4.2), (4.6, 4.4, 3.6), peto, grosor=2.0, solo_si=lambda x, y, z, u: u[2] > 0.0)
    # la gema del alba en el pecho, con sus rayos grabados
    lleno(m, (0, 70, 8.6), (2.2, 2.6, 1.4), lambda x, y, z, u: LUZ[0] if abs(x) < 1 and abs(y - 70) < 1.2 else LUZ[2])
    for k in range(12):
        a = math.tau * k / 12
        for rr in range(3, 6 + (k % 2) * 2):
            punto(m, (math.cos(a) * rr, 70 + math.sin(a) * rr, 8.3 - rr * 0.15), ORO[1] if rr < 5 else ORO[2])
    # gola de oro
    for yy in range(80, 85):
        anillo(m, (0, yy, 0), 5.4 - (yy - 80) * 0.3, (1, 0, 0), (0, 0, 1),
               lambda a, d: ORO[1] if (int(a * 8) + yy) % 2 else ORO[2], grosor=0.5, ancho=1.5)

    # --------------------------------------------------------------- hombreras de sol (tres placas y rayos)
    for sx in (-1, 1):
        pieza(m, "hombro_%s" % ("d" if sx > 0 else "i"), (sx * 13, 78, 0))
        c = (sx * 14.5, 78, 0)
        for capa, (dy, r) in enumerate(((4.0, (7.0, 5.0, 6.6)), (1.4, (8.0, 5.2, 7.4)), (-1.4, (8.8, 5.0, 8.0)))):
            def lama(x, y, z, u, capa=capa):
                if u[1] < -0.12:
                    return ORO[1] if u[1] > -0.4 else ORO[2]       # filo de oro abajo de cada lama
                if abs(u[0]) > 0.9 and u[1] < 0.3:
                    return ORO[1]
                if capa == 0 and u[1] > 0.55:
                    return ORO[1]
                return MARMOL[0] if u[1] > 0.1 else MARMOL[1]
            caparazon(m, (c[0] + sx * capa * 1.0, c[1] + dy, c[2]), r, lama, grosor=1.6,
                      solo_si=lambda x, y, z, u: u[1] > -0.7)
        # medallón del sol en la cara de afuera de la hombrera
        def medallon(i, j, k):
            d = math.hypot(i, j)
            if d > 4.6:
                return None
            relieve = 1.4 if d < 1.6 else (1.0 if d < 2.8 else (0.6 if int(math.degrees(math.atan2(j, i)) / 30) % 2 == 0 else 0.2))
            if not (-0.8 <= k <= relieve):
                return None
            return CELESTE[1] if d < 1.6 else (LUZ[2] if d < 2.8 else (ORO[1] if d > 4 else ORO[2]))
        afuera = (sx, 0.25, 0.15)
        placa_local(m, (c[0] + sx * 9.0, c[1] + 0.5, c[2] + 1.0), norm(cruz((0, 1, 0), afuera)), (0, 1, 0), 7, medallon)
        for k in range(6):                                   # rayos de sol hacia arriba y afuera
            a = math.radians(15 + k * 22)
            base = (c[0] + sx * math.cos(a) * 5, c[1] + 4 + math.sin(a) * 3, c[2] - 2 + k * 0.4)
            largo = 9 if k % 2 == 0 else 6
            punta = (base[0] + sx * math.cos(a) * largo, base[1] + math.sin(a) * largo, base[2] - 2)
            je.cono(m, base, punta, 1.5 if k % 2 == 0 else 1.1, lambda x, y, z: ORO[1], r1=0.3)

    # --------------------------------------------------------------- brazos: derecho alza la espada, izquierdo el escudo
    def brazal(x, y, z):
        return ORO[2] if (y % 5 == 0) else marmol(x, y, z)
    # derecho (+x): la espada en alto, por delante, en diagonal
    pieza(m, "brazo_d", (14, 76, 0))
    hom_d, codo_d, mano_d = (14, 75, 0), (21, 64, 7), (19, 62, 17)
    je.tubo(m, [hom_d, codo_d], [4.0, 3.4], lambda x, y, z: CELESTE[3])
    pieza(m, "antebrazo_d", codo_d)
    je.tubo(m, [codo_d, mano_d], [3.4, 3.0], brazal)
    caparazon(m, codo_d, (3.8, 3.8, 3.8), lambda x, y, z, u: ORO[2], grosor=1.4)
    je.cono(m, codo_d, suma(codo_d, (2, -1, -5)), 1.3, lambda x, y, z: ORO[1])
    lleno(m, mano_d, (3.2, 3.4, 3.2), lambda x, y, z, u: ORO[2] if h(x, y, z) > 0.4 else ORO[3])
    # la Espada del Cénit: puño, guarda de alas y hoja de luz cristalina, apuntando arriba y adelante
    pieza(m, "espada", mano_d)
    eje = norm((0.28, 1.0, 0.55))
    lado = lado_espada = norm(cruz(eje, (0, 0, 1)))
    je.tubo(m, [suma(mano_d, eje, -7), suma(mano_d, eje, 4)], [1.0, 1.0],
            lambda x, y, z: ORO[3] if (x + y + z) % 2 else ORO[2])
    lleno(m, suma(mano_d, eje, -8.5), (1.8, 1.8, 1.8), lambda x, y, z, u: CELESTE[1])
    guarda = suma(mano_d, eje, 5)
    for sx in (-1, 1):                                       # guarda: dos alas de oro
        for k in range(5):
            b = suma(guarda, lado, sx * (1 + k * 1.6))
            je.cono(m, b, suma(b, suma(lado, eje, 0.0), sx * 0.0) if False else suma(suma(b, eje, 2.5 + k * 0.9), lado, sx * 2.2),
                    1.0, lambda x, y, z: ORO[1] if k % 2 == 0 else ORO[2], r1=0.3)
        je.tubo(m, [guarda, suma(guarda, lado, sx * 8)], [1.4, 0.8], lambda x, y, z: ORO[2])
    lleno(m, guarda, (2.0, 2.0, 2.0), lambda x, y, z, u: LUZ[2])

    def filo(t, s):
        if abs(s) < 0.18:
            return LUZ[0]                                    # el alma de luz
        if abs(s) > 0.82:
            return CELESTE[0] if t > 0.1 else LUZ[1]         # filo celeste
        return LUZ[1] if h(t * 80, s * 10, 0, 5) > 0.3 else CELESTE[0]
    hoja(m, suma(guarda, eje, 1), eje, lado, 50, 2.8, filo, grosor=1.0,
         perfil=lambda t: (1.0 if t < 0.86 else (1 - t) / 0.14) * (0.85 + 0.15 * math.cos(t * 9)),
         normal=norm(cruz(eje, lado)))
    # izquierdo (-x): el escudo por delante
    pieza(m, "brazo_i", (-14, 76, 0))
    hom_i, codo_i, mano_i = (-14, 75, 0), (-22, 64, 4), (-20, 60, 12)
    je.tubo(m, [hom_i, codo_i], [4.0, 3.4], lambda x, y, z: CELESTE[3])
    pieza(m, "antebrazo_i", codo_i)
    je.tubo(m, [codo_i, mano_i], [3.4, 3.0], brazal)
    caparazon(m, codo_i, (3.8, 3.8, 3.8), lambda x, y, z, u: ORO[2], grosor=1.4)
    lleno(m, mano_i, (3.2, 3.4, 3.2), lambda x, y, z, u: ORO[3])
    pieza(m, "escudo", (-24, 60, 15))
    cen = (-25, 58, 18)
    frente = norm((-0.15, 0.0, 1.0))                        # mira adelante y apenas afuera
    ancho_e = norm(cruz((0, 1, 0), frente))

    def escudo(i, j, k):
        i, j = i / 1.3, j / 1.3                              # escudo grande: 27 x 48 vóxeles
        # cometa: ancho arriba con hombros redondeados, punta abajo; combado (los bordes van más atrás)
        if j > 11:
            w = 10.5 - (j - 11) ** 2 * 0.35
        else:
            w = 10.5 * max(0.0, (j + 21) / 32) ** 0.75
        if abs(i) > w or j < -21 or w <= 0:
            return None
        atras = 0.012 * i * i
        borde = abs(i) > w - 1.5 or j > 14.5 or j < -19
        d = math.hypot(i, j - 1.5)
        ang = math.degrees(math.atan2(j - 1.5, i)) % 360
        # dibujo plano y fuerte (los relieves escalonados se ven como rayas en la vista): borde de oro, banda celeste,
        # sol grande de oro con rayos en punta sobre el mármol y la gema al centro
        rayo = 6.0 < d < 10.5 and abs(((ang + 15) % 30) - 15) < 15 * (1 - (d - 6.0) / 4.5)
        if borde:
            relieve, col = 1.0, (ORO[1] if (round(i) + round(j)) % 5 else LUZ[2])
        elif abs(i) > w - 3.0 or j > 12.5:
            relieve, col = 0.6, CELESTE[3]
        elif d < 2.2:
            relieve, col = 1.6, CELESTE[1]
        elif d < 3.2:
            relieve, col = 1.2, LUZ[1]
        elif d < 6.0:
            relieve, col = 1.0, ORO[1] if d < 5.2 else ORO[3]
        elif rayo:
            relieve, col = 0.8, ORO[1]
        else:
            relieve, col = 0.4, MARMOL[0]
        kk = k + atras
        if -0.6 <= kk <= relieve * 0.8:
            return col
        if -1.8 <= kk < -0.6:
            return ORO[3]
        return None
    placa_local(m, (cen[0] - 2, cen[1] - 2, cen[2] + 2), ancho_e, (0, 1, 0), 34, escudo)

    # --------------------------------------------------------------- cabeza: yelmo sin rostro con visor en T de luz
    pieza(m, "cabeza", (0, 84, 0))
    def visor(x, y, z):
        return (abs(x + 0.5) < 1.2 and 86 <= y <= 96) or (95 <= y <= 96.5 and abs(x + 0.5) < 6.2)

    def cerca_visor(x, y, z):
        return any(visor(x + dx, y + dy, z) for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    def yelmo(x, y, z, u):
        if u[2] > 0.3 and visor(x, y, z):
            return LUZ[0] if (abs(x + 0.5) < 1.2 and y > 94) else CELESTE[0]   # la luz del visor en T
        if u[2] > 0.3 and cerca_visor(x, y, z):
            return (34, 26, 52)                              # el hueco oscuro alrededor de la luz
        if u[2] > 0.25 and (abs(abs(x + 0.5) - 2.6) < 0.7 and 86 <= y <= 92 or 97.5 <= y <= 98.4 and abs(x + 0.5) < 7):
            return ORO[1]                                    # marco de oro del visor y las mejillas
        if abs(u[0]) < 0.13 and u[1] > -0.1 and u[2] < 0.6:
            return ORO[1]                                    # cresta central
        if u[1] < -0.6:
            return ORO[2]                                    # borde de la nuca
        return MARMOL[0] if u[1] > 0.2 else MARMOL[1]

    lleno(m, (0, 94, 0.5), (6.0, 8.2, 6.8), lambda x, y, z, u: (24, 18, 40))       # adentro: oscuro
    caparazon(m, (0, 94, 0.5), (7.4, 9.6, 8.2), yelmo, grosor=2.4)
    # la luz de adentro: se ve por el visor
    for x in range(-6, 6):
        for y in range(86, 97):
            if visor(x, y, 0) or (abs(abs(x + 0.5) - 2.4) < 0.6 and 92.5 <= y <= 94.5):
                m.v[(x, y, 5)] = LUZ[0] if abs(x + 0.5) < 3 and y > 92 else CELESTE[0]
    # alas del yelmo (dos por lado, hacia atrás y arriba)
    for sx in (-1, 1):
        for k in range(5):
            b = (sx * 6.5, 96 - k * 1.3, -1 - k * 0.6)
            p = (sx * (11 + k * 1.6), 104 - k * 2.6, -9 - k * 1.5)
            je.cono(m, b, p, 1.3 if k == 0 else 1.0, lambda x, y, z, k=k: ORO[1] if k % 2 == 0 else LUZ[2], r1=0.3)
    # penacho de luz que cae hacia atrás
    for k in range(9):
        ang = (k - 4) * 0.12
        pts = je.curva((math.sin(ang) * 2, 103, -1), (math.sin(ang) * 8, 110, -12), (math.sin(ang) * 14, 92, -22), 14)
        je.tubo(m, pts, [1.4] + [1.4 - i * 0.07 for i in range(len(pts) - 1)],
                lambda x, y, z: LUZ[1] if h(x, y, z, 8) > 0.4 else LUZ[2], paso=0.5)
    # cabello de luz por la espalda: mechones largos que se abren
    pieza(m, "cabello", (0, 92, -6))
    for k in range(15):
        sx = (k - 7) / 7
        pts = je.curva((sx * 5, 92, -6), (sx * 9, 74, -12 - abs(sx) * 2), (sx * 7 + rnd.uniform(-2, 2), 52 - (k % 3) * 4, -10), 18)
        def mechon(x, y, z, k=k):
            return LUZ[1] if y > 74 else (LUZ[2] if y > 62 else (CELESTE[0] if (k + y) % 3 else LUZ[2]))
        je.tubo(m, pts, [1.7 - i * 0.05 for i in range(len(pts))], mechon, paso=0.6)

    # --------------------------------------------------------------- halo de rayos detrás de la cabeza
    pieza(m, "halo", (0, 98, -12))
    hc = (0, 98, -12.5)
    anillo(m, hc, 15.0, (1, 0, 0), (0, 1, 0), lambda a, d: ORO[1] if int(a * 30) % 3 else LUZ[2], grosor=1.0, ancho=1.6)
    anillo(m, hc, 11.5, (1, 0, 0), (0, 1, 0), lambda a, d: ORO[2], grosor=0.5, ancho=0.6)
    for k in range(24):
        a = math.tau * k / 24
        largo = 6 if k % 2 == 0 else 3.5
        b = (hc[0] + math.cos(a) * 16, hc[1] + math.sin(a) * 16, hc[2])
        p = (hc[0] + math.cos(a) * (16 + largo), hc[1] + math.sin(a) * (16 + largo), hc[2])
        je.cono(m, b, p, 1.1 if k % 2 == 0 else 0.8, lambda x, y, z: LUZ[2] if k % 2 == 0 else ORO[1], r1=0.2)
    for k in range(12):                                      # runas celestes en el aro de adentro
        a = math.tau * (k + 0.5) / 12
        punto(m, (hc[0] + math.cos(a) * 13.2, hc[1] + math.sin(a) * 13.2, hc[2]), CELESTE[1])

    # --------------------------------------------------------------- las alas, pluma por pluma
    for sx in (-1, 1):
        lado = "d" if sx > 0 else "i"
        # cuatro alas de ángel: el par grande alzado y el par de abajo, más chico, que se abre hacia abajo y afuera
        pieza(m, "ala_baja_" + lado, (sx * 6, 68, -10))
        ala(m, sx, rnd, raiz=(sx * 6, 68, -10), esc=0.74, giro=-58, inclina=36)
        pieza(m, "ala_" + lado, (sx * 6, 78, -9))
        ala(m, sx, rnd)

    # --------------------------------------------------------------- plumas sueltas y motas (partículas en el juego)
    # (en el juego son partículas: plumas que caen girando, motas de luz que suben y chispas en el filo)
    pieza(m, "fuera")
    for k in range(0):                                       # (las plumas que caen van como partícula en el juego)
        lado = -1 if k % 2 else 1
        b = (lado * rnd.uniform(26, 62), rnd.uniform(30, 92), rnd.uniform(-30, -10))
        d = norm((rnd.uniform(-0.6, 0.6), -1, rnd.uniform(-0.3, 0.3)))
        hoja(m, b, d, norm(cruz(d, (0, 0, 1))), rnd.uniform(6, 9), 1.6,
             lambda t, s: ORO[1] if t > 0.82 else (PLUMA[3] if s < -0.6 else PLUMA[0]), grosor=0.5, normal=(0, 0, 1))
    for k in range(70):                                      # motas de luz alrededor del cuerpo y de las alas
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(10, 40)
        q = (math.cos(a) * r, rnd.uniform(6, 120), math.sin(a) * r * 0.6)
        col = LUZ[0] if k % 3 == 0 else (LUZ[2] if k % 3 == 1 else CELESTE[0])
        punto(m, q, col)
        if k % 4 == 0:                                       # destello en cruz
            for dd in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                punto(m, suma(q, dd), LUZ[1])
    for k in range(16):                                      # chispas que suelta el filo de la espada
        t = rnd.uniform(0.2, 1.0)
        q = suma(suma(guarda, eje, 4 + t * 46), lado_espada, rnd.choice((-1, 1)) * rnd.uniform(3.5, 6))
        punto(m, q, LUZ[0] if k % 2 else CELESTE[0])
    pieza(m, "suelo")
    anillo(m, (0, 0.2, 0), 21.0, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[1], grosor=0.4, ancho=1.0)
    anillo(m, (0, 0.2, 0), 17.0, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[2], grosor=0.4, ancho=0.6)
    for k in range(12):                                      # runas entre los dos aros
        a = math.tau * k / 12
        for t in range(-2, 3):
            punto(m, (math.cos(a + t * 0.02) * 19, 0, math.sin(a + t * 0.02) * 19), LUZ[2] if t == 0 else ORO[1])
        punto(m, (math.cos(a) * 18, 0, math.sin(a) * 18), LUZ[2])
        punto(m, (math.cos(a) * 20, 0, math.sin(a) * 20), LUZ[2])
    pieza(m, "cuerpo")
    return m


def ala(m, sx, rnd, raiz=None, esc=1.0, giro=0.0, inclina=28.0):
    """Un ala abierta y alzada, como en los escudos de armas. Se arma en el plano del ala (u hacia afuera, v hacia
    arriba, desde el hombro) y se lleva al cuerpo inclinada hacia atrás (INCLINA). Hueso en tres tramos (hombro,
    codo, muñeca, punta); primarias largas que salen de la mano en abanico (de hacia arriba a hacia afuera),
    secundarias del antebrazo que bajan formando el borde de atrás, terciarias junto al cuerpo y tres filas de
    cobertoras redondeadas que tapan las raíces, como escamas. Cada pluma es una lámina blanca con su borde en
    sombra (para que se lea sola), su raquis y la punta de oro; las primarias, con un filo celeste que brilla.
    Las capas se escalonan en profundidad: cobertoras adelante, luego secundarias y primarias."""
    INCLINA = math.radians(inclina)
    raiz = raiz or (sx * 7, 79, -8)
    G = math.radians(giro)

    def a3(u, v, prof=0.0):
        """del plano del ala al cuerpo (girada "giro" grados y a escala "esc"): prof > 0 = más adelante (encima)."""
        u, v = (u * math.cos(G) - v * math.sin(G)) * esc, (u * math.sin(G) + v * math.cos(G)) * esc
        x = raiz[0] + sx * u * math.cos(INCLINA)
        z = raiz[2] - u * math.sin(INCLINA) + prof
        return (x, raiz[1] + v, z)

    normal = norm((sx * math.sin(INCLINA), 0, math.cos(INCLINA)))
    hombro, codo, muneca, mano = (0, 0), (22, 17), (40, 32), (50, 45)

    def lerp2(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def dir3(ang):
        ang += G
        u, v = math.cos(ang), math.sin(ang)
        return norm((sx * u * math.cos(INCLINA), v, -u * math.sin(INCLINA)))

    def pluma(p2, ang_deg, largo, ancho, tipo, prof, tono):
        largo, ancho = largo * esc, ancho * (0.55 + 0.45 * esc)
        base = a3(p2[0], p2[1], prof)
        dire = dir3(math.radians(ang_deg))
        lado = norm(cruz(dire, normal))

        claro, medio = (PLUMA[0], PLUMA[1]) if tono else (PLUMA[1], PLUMA[2])

        def col(t, s):
            fuera = s > 0.7 if sx > 0 else s < -0.7             # borde de ataque de la pluma
            dentro = s < -0.66 if sx > 0 else s > 0.66          # borde que queda bajo la pluma vecina: sombra
            if tipo == "primaria":
                if t > 0.9:
                    return ORO[0]                               # apenas la punta de oro pálido
                if fuera and 0.3 < t < 0.85:
                    return CELESTE[0]                           # un filo de luz celeste muy suave
            elif tipo in ("secundaria", "terciaria"):
                if t > 0.93:
                    return ORO[0]
            if dentro:
                return (196, 186, 176)                          # sombra suave entre plumas
            if abs(s) < 0.09 and t < 0.84:
                return PLUMA[2]                                 # raquis
            return claro if t < 0.6 else medio

        def perfil(t):
            if tipo == "cobertora":
                return 0.75 + 0.25 * math.sin(math.pi * min(1, t * 1.4)) if t < 0.75 else math.sqrt(max(0.0, 1 - ((t - 0.75) / 0.25) ** 2))
            if tipo == "primaria":                             # se afina hacia la punta: quedan huecos entre plumas
                return (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 2.2))) * (1.0 - 0.55 * max(0.0, t - 0.4)) \
                    * (1 if t < 0.9 else max(0.0, (1 - t) / 0.1) ** 0.5)
            ancho_t = 0.75 + 0.25 * math.sin(math.pi * min(1.0, t * 1.3))
            return ancho_t if t < 0.8 else ancho_t * math.sqrt(max(0.0, 1 - ((t - 0.8) / 0.2) ** 2))
        hoja(m, base, dire, lado, largo, ancho, col, grosor=1.0, perfil=perfil, curva=0.0, normal=normal)

    # primarias: de la mano, en abanico de hacia arriba (afuera) a hacia afuera-abajo (adentro)
    n = 9
    for i in range(n):
        t = i / (n - 1)
        p2 = lerp2(mano, muneca, t)
        ang = 74 - 88 * t
        largo = 46 - 8 * t + 3 * math.sin(math.pi * t)
        pluma(p2, ang, largo, 4.6, "primaria", -2.4 + t * 1.0, i % 2 == 0)
    # secundarias: del antebrazo, bajando; forman el borde de atrás del ala
    n = 11
    for i in range(n):
        t = i / (n - 1)
        p2 = lerp2(muneca, codo, t)
        ang = -26 - 54 * t
        pluma(p2, ang, 36 - 5 * t, 4.4, "secundaria", -1.2 + t * 0.3, i % 2 == 1)
    # terciarias: junto al cuerpo, hacia abajo
    n = 7
    for i in range(n):
        t = i / (n - 1)
        p2 = lerp2(codo, hombro, 0.08 + t * 0.8)
        pluma(p2, -82 - 8 * t, 30 - 14 * t, 4.0, "terciaria", -0.6, i % 2 == 0)
    # cobertoras en tres filas sobre el hueso (escamas): cada fila más corta y más adelante
    for fila, (largo, ancho, baja, prof) in enumerate(((17, 3.6, 3.0, 0.6), (11, 3.2, 1.5, 1.4), (6.5, 2.8, 0.0, 2.2))):
        for a, b, cuantas, ang0, ang1 in ((hombro, codo, 7, -86, -70), (codo, muneca, 8, -70, -30), (muneca, mano, 5, -30, 20)):
            for i in range(cuantas):
                t = (i + 0.5) / cuantas
                p2 = lerp2(a, b, t)
                p2 = (p2[0], p2[1] - baja)
                ang = ang0 + (ang1 - ang0) * t
                pluma(p2, ang, largo, ancho, "cobertora", prof, (i + fila) % 2 == 0)
    # el hueso: borde de ataque blanco y redondeado
    pts = [a3(*hombro, 2.6), a3(*codo, 2.6), a3(*muneca, 2.6), a3(*mano, 2.4)]
    je.tubo(m, pts, [3.4 * esc, 2.8 * esc, 2.4 * esc, 1.4 * esc], lambda x, y, z: PLUMA[0], paso=0.5)
    # (alas de ángel: el hueso queda blanco y suave, sin vena, nudillos ni garra)


# ----------------------------------------------------------------------------- vista para aprobar

def main():
    carpeta = os.path.join(RAIZ, "referencias", "monstruos")
    os.makedirs(carpeta, exist_ok=True)
    f_t = je._fuente("cardo/Cardo-Bold.ttf", 56)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 20)
    f_n = je._fuente("cardo/Cardo-Bold.ttf", 30)
    gato = je.md.maine_coon()
    ys = [k[1] for k in gato.v]
    alto_gato = max(ys) - min(ys) + 1
    figs = [("Maine Coon", "1 gato", je.vx.render(gato, seed=3))]
    for giro, nombre in ((-70, "tres cuartos"), (-45, "de frente"), (135, "de espalda")):
        m = arcangel_guerrera()
        if giro == -70:
            ys = [k[1] for k in m.v if m.v.partes.get(k) != "fuera"]
            print("vóxeles", len(m.v), "alto", max(ys) - min(ys) + 1, "=", round((max(ys) - min(ys) + 1) / alto_gato, 2), "gatos")
        je.girar(m, giro)
        figs.append((nombre, "", je.vx.render(m, seed=3)))
    sep = 60
    alto = max(f.height for *_, f in figs)
    esc = min(1.0, 1100 / alto)
    anchos = [int(f.width * esc) for *_, f in figs]
    W, H = sum(anchos) + sep * (len(figs) + 1) + 40, int(alto * esc) + 300
    img = je._fondo(W, H, (255, 214, 130), (24, 14, 40))
    rnd = random.Random(2)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(700):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1.5, 2, 2.5))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 220, rnd.randint(40, 160)))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 58), "Arcángel Guerrera", font=f_t, fill=(255, 244, 214), anchor="mm")
    d.text((W // 2, 108), "SANTUARIO SOLAR  ·  NUEVO DISEÑO, DIRECTO A SU TAMAÑO  ·  A LA MISMA ESCALA QUE EL GATO",
           font=f_e, fill=(255, 210, 120), anchor="mm")
    suelo = H - 120
    x = 20 + sep
    for nombre, tam, fig in figs:
        f2 = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
        cx = x + f2.width / 2
        som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse((cx - f2.width * 0.4, suelo - 12, cx + f2.width * 0.4, suelo + 12), fill=(0, 0, 0, 100))
        img.alpha_composite(som.filter(ImageFilter.GaussianBlur(8)))
        pos = (int(cx - f2.width / 2), suelo - f2.height)
        img.alpha_composite(f2, pos)
        img.alpha_composite(je._brillo(f2, W, H, pos))
        d = ImageDraw.Draw(img)
        d.text((cx, suelo + 36), nombre, font=f_n, fill=(255, 244, 226), anchor="mm")
        if tam:
            d.text((cx, suelo + 70), tam, font=f_e, fill=(255, 220, 120), anchor="mm")
        x += f2.width + sep
    salida = os.path.join(carpeta, "solar_arcangel.png")
    img.convert("RGB").save(salida)
    print("ok", salida, img.size)
    # de cerca: busto y armas, sin las alas para que se vea el detalle (tres cuartos y de frente)
    cerca = []
    for giro in (-70, -45):
        m = arcangel_guerrera()
        for k in [k for k, p in m.v.partes.items() if p.startswith("ala") or p == "fuera"]:
            del m.v[k]
        je.girar(m, giro)
        cerca.append(je.vx.render(m, seed=3))
    Wc = sum(f.width for f in cerca) + 3 * sep
    Hc = max(f.height for f in cerca) + 220
    img2 = je._fondo(Wc, Hc, (255, 214, 130), (24, 14, 40))
    d = ImageDraw.Draw(img2)
    d.text((Wc // 2, 56), "Arcángel Guerrera  ·  de cerca", font=f_t, fill=(255, 244, 214), anchor="mm")
    d.text((Wc // 2, 104), "SIN LAS ALAS PARA VER LA ARMADURA, EL YELMO, LA ESPADA Y EL ESCUDO", font=f_e, fill=(255, 210, 120), anchor="mm")
    x = sep
    for f in cerca:
        pos = (x, Hc - 60 - f.height)
        img2.alpha_composite(f, pos)
        img2.alpha_composite(je._brillo(f, Wc, Hc, pos))
        x += f.width + sep
    salida2 = os.path.join(carpeta, "solar_arcangel_cerca.png")
    img2.convert("RGB").save(salida2)
    print("ok", salida2, img2.size)


if __name__ == "__main__":
    main()
