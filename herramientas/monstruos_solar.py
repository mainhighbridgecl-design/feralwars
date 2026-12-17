"""Monstruos del Santuario Solar (Santuario del Alba, elemento luz): SOLO DISEÑO para aprobar, todavía no van al juego.

Se diseñan directo a su tamaño real (1 vóxel = 1/24 de bloque, como los personajes: el Maine Coon mide 44), sin
agrandar un dibujo chico: así cada pluma, cada borde de oro y cada grabado de la armadura es un vóxel propio.
Herramientas de modelado: las de los jefes (herramientas/jefes_elementales.py). El frente mira a +Z.

Uso: python3 herramientas/monstruos_solar.py   ->  referencias/monstruos/solar_arcangel.png
"""
import importlib.util, io, contextlib, math, os, random, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys_args = sys.argv[1:]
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


# ----------------------------------------------------------------------------- el Heraldo del Cénit
# El mensajero del sol en su punto más alto: un ser enorme (4,4 gatos) que FLOTA, sin pies, envuelto en un manto
# blanco de pliegues que se deshace en luz hacia el suelo. Seis alas de sol (blancas en la raíz y doradas en la punta):
# el par alto, alzado; el del medio, abierto; el de abajo, caído junto al manto (como un serafín). Rostro: una máscara
# de oro serena, de ojos cerrados, bajo un velo blanco y una corona de rayos. Detrás, la Rueda del Cénit: un sol
# con 32 rayos y dos aros que se cruzan (un astrolabio). En la derecha, el Estandarte del Cénit (lanza alta con punta
# alada y un estandarte con el sol); en la izquierda, alzada, una esfera de sol con sus anillos: con ella ataca de lejos.

def heraldo_del_cenit():
    m = nuevo()
    rnd = random.Random(11)
    TELA = [(255, 254, 250), (244, 240, 232), (226, 220, 208), (200, 192, 180)]

    def tela(x, y, z):
        return TELA[0] if h(x // 4, y // 5, z // 4, 5) > 0.5 else TELA[1]

    # --------------------------------------------------------------- manto: cono de pliegues que se deshace en luz
    pieza(m, "manto", (0, 78, 0))
    for y in range(12, 80):
        t = (80 - y) / 68.0                                  # 0 arriba (cintura), 1 abajo (ruedo)
        r0 = 11.5 + 16 * t ** 1.3
        pasos = int(r0 * 7.5)
        for k in range(pasos):
            a = math.tau * k / pasos
            pl = 1.0 + 0.09 * math.sin(a * 11 + t * 2.0) * (0.3 + t)        # pliegues
            r = r0 * pl
            # bordado: dos líneas de oro al frente, una greca en el ruedo y una banda celeste
            frente = abs(math.sin(a)) > 0.985 and math.sin(a) > 0
            if y < 18:
                col = ORO[1] if (k + y) % 4 else LUZ[2]
            elif y < 21:
                col = CELESTE[2]
            elif frente or (abs(abs(a - math.pi / 2) - 0.32) < 0.03):
                col = ORO[1]
            else:
                sombra = math.sin(a * 11 + t * 2.0) < -0.4
                col = TELA[2] if sombra else tela(math.cos(a) * r, y, math.sin(a) * r)
            for g in (0, 1):
                punto(m, (math.cos(a) * (r - g), y, math.sin(a) * (r - g) * 0.8), col)
    # el ruedo se deshace en luz: hilos que bajan al suelo
    for k in range(40):
        a = math.tau * k / 40 + rnd.uniform(-0.05, 0.05)
        r = 27.0 * rnd.uniform(0.95, 1.05)
        largo = rnd.uniform(4, 11)
        for i in range(int(largo)):
            col = LUZ[1] if i < largo * 0.5 else (LUZ[2] if i % 2 else ORO[0])
            punto(m, (math.cos(a) * r, 11 - i, math.sin(a) * r * 0.8), col)

    # --------------------------------------------------------------- torso: coraza de oro con el sol, estola y cinto
    pieza(m, "cuerpo", (0, 80, 0))

    def coraza(x, y, z, u):
        if u[2] > 0.3:
            d = math.hypot(x, y - 98)
            if d < 2.6:
                return LUZ[0]
            if d < 4.2:
                return LUZ[2]
            if d < 9.5 and abs(((math.degrees(math.atan2(y - 98, x)) + 11.25) % 22.5) - 11.25) < 11.25 * (1 - (d - 4.2) / 5.3):
                return ORO[1]                                # rayos del sol grabado
            if d < 9.5:
                return ORO[3]
        if abs(u[1]) > 0.8:
            return ORO[2]
        return ORO[2] if h(x // 3, y // 3, z // 3, 2) > 0.5 else ORO[1]
    caparazon(m, (0, 96, 0), (13.0, 16.0, 9.5), coraza, grosor=2.6, solo_si=lambda x, y, z, u: y > 80)
    lleno(m, (0, 82, 0), (12.5, 3.0, 9.5), lambda x, y, z, u: ORO[3] if (x + z) % 3 else ORO[1])        # cinto
    for sx in (-1, 1):                                       # estola celeste cruzada con flecos de oro
        for i in range(36):
            t = i / 35
            y = 110 - t * 46
            x = sx * (6 + math.sin(t * 2.2) * 2)
            for w in range(-2, 3):
                col = ORO[1] if abs(w) == 2 else (CELESTE[2] if (i // 4) % 2 else CELESTE[3])
                punto(m, (x + w, y, 10.5 - t * 0.5 + (0 if y > 80 else 3 * (80 - y) / 30)), col)
        je.cono(m, (sx * 6, 64, 14), (sx * 6, 58, 15), 1.2, lambda x, y, z: ORO[1])
    # cuello alto de tela
    je.tubo(m, [(0, 110, 0), (0, 116, 0)], [7.0, 6.2], lambda x, y, z: TELA[1])

    # --------------------------------------------------------------- hombreras de sol (rayos hacia arriba)
    for sx in (-1, 1):
        lado = "d" if sx > 0 else "i"
        pieza(m, "hombro_" + lado, (sx * 15, 108, 0))
        c = (sx * 16, 108, 0)
        caparazon(m, c, (8.5, 6.0, 8.0), lambda x, y, z, u: ORO[1] if u[1] > 0.35 else ORO[2], grosor=2.0,
                  solo_si=lambda x, y, z, u: u[1] > -0.5)
        for k in range(7):
            a = math.radians(10 + k * 22)
            b = (c[0] + sx * math.cos(a) * 6, c[1] + 3 + math.sin(a) * 4, c[2] - 1)
            L = 11 if k % 2 == 0 else 7
            je.cono(m, b, (b[0] + sx * math.cos(a) * L, b[1] + math.sin(a) * L + 2, b[2] - 2), 1.6 if k % 2 == 0 else 1.1,
                    lambda x, y, z: LUZ[2] if k % 2 == 0 else ORO[1], r1=0.3)

    # --------------------------------------------------------------- brazos con mangas anchas
    def manga(hom, codo, mano, lado):
        pieza(m, "brazo_" + lado, hom)
        je.tubo(m, [hom, codo], [5.0, 5.4], lambda x, y, z: tela(x, y, z))
        pieza(m, "antebrazo_" + lado, codo)
        # manga acampanada con el borde de oro
        eje = norm(V(mano, codo))
        for i in range(14):
            t = i / 13
            cen = suma(codo, V(mano, codo), t * 0.85)
            r = 5.4 + t * 3.0
            anillo(m, cen, r, norm(cruz(eje, (0, 1, 0.001))), norm(cruz(eje, cruz(eje, (0, 1, 0.001)))),
                   lambda a, d, t=t: ORO[1] if t > 0.86 else (TELA[0] if math.sin(a * 6) > -0.3 else TELA[2]),
                   grosor=0.5, ancho=1.2)
        lleno(m, mano, (3.0, 3.4, 3.0), lambda x, y, z, u: ORO[2])               # guante de oro
    # derecha (+x): sostiene el estandarte a su lado
    manga((16, 104, 0), (25, 90, 6), (25, 80, 12), "d")
    # izquierda (-x): alza la esfera de sol hacia adelante
    manga((-16, 104, 0), (-27, 100, 10), (-26, 112, 20), "i")

    # --------------------------------------------------------------- el Estandarte del Cénit (lanza alta)
    pieza(m, "lanza", (25, 80, 12))
    base, punta = (27, 24, 13), (27, 192, 13)
    je.tubo(m, [base, punta], [1.1, 1.1], lambda x, y, z: ORO[2] if y % 9 else ORO[0])
    je.cono(m, base, (27, 16, 13), 1.8, lambda x, y, z: ORO[1])
    for yy in (60, 120):
        lleno(m, (27, yy, 13), (2.0, 1.6, 2.0), lambda x, y, z, u: ORO[1])
    # punta alada de luz
    je.cono(m, (27, 192, 13), (27, 212, 13), 2.6, lambda x, y, z: LUZ[0] if y > 200 else LUZ[2], r1=0.3)
    for sx in (-1, 1):
        for k in range(4):
            je.cono(m, (27 + sx * 1.5, 190 - k * 1.5, 13), (27 + sx * (7 + k * 1.4), 197 - k * 4.5, 12), 1.0,
                    lambda x, y, z, k=k: ORO[1] if k % 2 == 0 else LUZ[2], r1=0.3)
    je.tubo(m, [(13, 182, 13), (41, 182, 13)], [1.0, 1.0], lambda x, y, z: ORO[2])          # travesaño
    for sx in (-1, 1):
        lleno(m, (27 + sx * 14, 182, 13), (1.6, 1.6, 1.6), lambda x, y, z, u: LUZ[2])
    pieza(m, "estandarte", (27, 182, 13))

    def bandera(i, j, k):
        # 26 de ancho, cuelga del travesaño 52 hacia abajo, con cola de golondrina; dibujo a escala 1,4
        if i < -13 or i > 13 or j > 0 or j < -52:
            return None
        if j < -40 and abs(abs(i) - 6.5) > 6.5 - (-40 - j) * 0.55:
            return None                                      # cola de golondrina (dos puntas)
        if abs(k) > 1.0:
            return None
        i, j = i / 1.4, j / 1.4
        d = math.hypot(i, j + 16)
        if abs(i) > 7.6 or j > -1.6:
            return ORO[1]
        if d < 2.4:
            return LUZ[0]
        if d < 4.2:
            return LUZ[2]
        if d < 8.5 and abs(((math.degrees(math.atan2(j + 16, i)) + 15) % 30) - 15) < 15 * (1 - (d - 4.2) / 4.3):
            return ORO[1]
        if j < -30 and j > -32:
            return ORO[2]
        return CELESTE[3] if (abs(i) > 6 or j < -26) else TELA[0]
    placa_local(m, (27, 182, 14), (1, 0, 0.0), (0, 1, 0), 54, bandera)

    # --------------------------------------------------------------- la esfera de sol en la mano izquierda
    pieza(m, "orbe", (-26, 118, 22))
    oc = (-26, 120, 22)
    lleno(m, oc, (4.6, 4.6, 4.6), lambda x, y, z, u: LUZ[0] if math.dist((x, y, z), oc) < 3 else LUZ[2])
    anillo(m, oc, 8.0, (1, 0, 0), norm((0, 0.4, 1)), lambda a, d: ORO[1], grosor=0.5, ancho=0.8)
    anillo(m, oc, 7.0, norm((0, 1, 0.3)), (0, 0, 1), lambda a, d: ORO[2], grosor=0.5, ancho=0.6)
    for k in range(12):
        a = math.tau * k / 12
        punto(m, (oc[0] + math.cos(a) * 10.5, oc[1] + math.sin(a) * 10.5, oc[2]), LUZ[2])

    # --------------------------------------------------------------- cabeza: máscara de oro bajo el velo, corona
    pieza(m, "cabeza", (0, 116, 0))
    hc = (0, 126, 1)

    def mascara(x, y, z, u):
        rx, ry = x - hc[0], y - hc[1]
        if abs(ry - 1.5) < 0.6 and 1.2 < abs(rx) < 4.0:
            return ORO[4]                                    # ojos cerrados (dos rayas)
        if abs(ry - 2.6) < 0.5 and 1.4 < abs(rx) < 3.6 and u[2] > 0.5:
            return ORO[3]                                    # párpados
        if abs(rx) < 0.8 and -3.5 < ry < 1.0:
            return ORO[0]                                    # nariz
        if abs(ry + 4.5) < 0.5 and abs(rx) < 1.8:
            return ORO[3]                                    # labios cerrados
        if abs(ry - 6) < 0.5 and abs(rx) < 3.0:
            return LUZ[2]                                    # la marca del sol en la frente
        return ORO[1] if u[2] > 0.6 else ORO[2]
    lleno(m, hc, (5.6, 7.4, 5.8), lambda x, y, z, u: ORO[3])
    caparazon(m, (hc[0], hc[1], hc[2] + 0.6), (6.2, 8.2, 6.0), mascara, grosor=1.8)
    # (la máscara es serena: oro liso, ojos cerrados, nariz recta y labios cerrados; nada de huecos oscuros)
    lleno(m, (0, 134, 0.5), (1.6, 1.6, 1.0), lambda x, y, z, u: LUZ[0])          # la gema de la frente

    def velo(x, y, z, u):
        if u[2] > 0.45 and y < 133:
            return None                                      # abierto por delante: se ve la máscara
        return TELA[0] if u[1] > 0.3 else (TELA[1] if h(x // 3, y // 3, z // 3, 7) > 0.4 else TELA[2])
    caparazon(m, (0, 127, -0.5), (8.4, 10.4, 8.4), velo, grosor=1.6, solo_si=lambda x, y, z, u: y > 118 or u[2] < -0.2)
    # el velo cae por la espalda hasta la cintura
    pieza(m, "velo", (0, 122, -7))
    for k in range(11):
        sx = (k - 5) / 5
        pts = je.curva((sx * 7, 124, -6), (sx * 10, 104, -12), (sx * 9, 84, -11), 14)
        je.tubo(m, pts, [1.8] * len(pts), lambda x, y, z: TELA[0] if (k % 2) else TELA[1], paso=0.6)
    # corona de rayos
    pieza(m, "corona", (0, 136, 0))
    for k in range(11):
        a = math.radians(180 * k / 10)
        b = (math.cos(a) * 7.5, 134 + math.sin(a) * 2.5, math.sin(a) * 2.0 - 1)
        L = 9 if k % 2 == 0 else 6
        je.cono(m, b, (b[0] * 1.5, b[1] + L, b[2] - 1.5), 1.3 if k % 2 == 0 else 0.9,
                lambda x, y, z, k=k: LUZ[2] if k % 2 == 0 else ORO[1], r1=0.3)
    anillo(m, (0, 134, -0.5), 7.8, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[1], grosor=1.0, ancho=1.2)

    # --------------------------------------------------------------- la Rueda del Cénit (halo-astrolabio)
    pieza(m, "halo", (0, 128, -18))
    hc2 = (0, 128, -18)
    anillo(m, hc2, 25.0, (1, 0, 0), (0, 1, 0), lambda a, d: ORO[1] if int(a * 40) % 4 else LUZ[2], grosor=1.0, ancho=2.0)
    anillo(m, hc2, 20.5, (1, 0, 0), (0, 1, 0), lambda a, d: ORO[2], grosor=0.6, ancho=0.8)
    for k in range(16):                                      # runas entre los dos aros
        a = math.tau * (k + 0.5) / 16
        for t in (-1, 0, 1):
            punto(m, (hc2[0] + math.cos(a) * (22.7 + t * 0.6), hc2[1] + math.sin(a) * (22.7 + t * 0.6), hc2[2]),
                  CELESTE[1] if t == 0 else LUZ[2])
    for k in range(32):                                      # 32 rayos: largos y cortos
        a = math.tau * k / 32
        L = 12 if k % 4 == 0 else (7 if k % 2 == 0 else 4)
        b = (hc2[0] + math.cos(a) * 26, hc2[1] + math.sin(a) * 26, hc2[2])
        je.cono(m, b, (hc2[0] + math.cos(a) * (26 + L), hc2[1] + math.sin(a) * (26 + L), hc2[2]),
                1.4 if k % 4 == 0 else 0.9, lambda x, y, z, k=k: LUZ[2] if k % 4 == 0 else ORO[1], r1=0.2)
    # dos aros que se cruzan (el astrolabio): inclinados
    anillo(m, hc2, 17.0, norm((1, 0.35, 0)), norm((0, 0.2, 1)), lambda a, d: ORO[1], grosor=0.6, ancho=0.9)
    anillo(m, hc2, 15.0, norm((1, -0.4, 0)), norm((0, 0.3, 1)), lambda a, d: ORO[2], grosor=0.6, ancho=0.7)

    # --------------------------------------------------------------- seis alas de sol
    for sx in (-1, 1):
        lado = "d" if sx > 0 else "i"
        pieza(m, "ala_baja_" + lado, (sx * 7, 92, -11))
        ala(m, sx, rnd, raiz=(sx * 7, 92, -11), esc=0.85, giro=-100, inclina=18, tema="oro")
        pieza(m, "ala_media_" + lado, (sx * 7, 100, -11))
        ala(m, sx, rnd, raiz=(sx * 7, 100, -11), esc=0.95, giro=-42, inclina=32, tema="oro")
        pieza(m, "ala_" + lado, (sx * 7, 108, -10))
        ala(m, sx, rnd, raiz=(sx * 7, 108, -10), esc=1.12, giro=4, inclina=26, tema="oro")

    # --------------------------------------------------------------- motas de luz (partículas en el juego)
    pieza(m, "fuera")
    for k in range(110):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(12, 55)
        q = (math.cos(a) * r, rnd.uniform(4, 170), math.sin(a) * r * 0.6)
        punto(m, q, LUZ[0] if k % 3 == 0 else (LUZ[2] if k % 3 == 1 else ORO[0]))
        if k % 5 == 0:
            for dd in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                punto(m, suma(q, dd), LUZ[1])

    # --------------------------------------------------------------- el sello del sol en el suelo (flota sobre él)
    pieza(m, "suelo")
    anillo(m, (0, 0.2, 0), 30.0, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[1], grosor=0.4, ancho=1.4)
    anillo(m, (0, 0.2, 0), 24.0, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[2], grosor=0.4, ancho=0.8)
    for k in range(16):
        a = math.tau * k / 16
        for rr in range(18, 30):
            if abs(((math.degrees(a) + 11.25) % 22.5) - 11.25) < 1 and rr < 24:
                pass
        b = (math.cos(a) * 24, 0, math.sin(a) * 24)
        for i in range(7):
            punto(m, (math.cos(a) * (24 + i), 0, math.sin(a) * (24 + i)), LUZ[2] if k % 2 == 0 else ORO[1])
    pieza(m, "cuerpo")
    return m


# ----------------------------------------------------------------------------- el León del Alba
# Reemplaza al Escarabajo del Alba. El león del sol de los escudos antiguos, en pose heráldica (una zarpa delantera
# alzada, la cabeza en alto). Cuerpo modelado por secciones como un león de verdad: pecho hondo, cintura recogida,
# hombros y ancas con músculo, patas gruesas con zarpas de cuatro dedos y garras de oro. La melena es de cientos de
# mechones curvos que se abren hacia atrás y caen sobre el pecho; detrás, un sol: aro de oro y rayos de luz. Diadema
# con la gema del alba, ojos de luz ámbar, la boca entreabierta que ruge luz. Un sol grabado en cada anca, brazaletes
# de oro, un medallón del sol en el pecho y la cola que termina en una llama.
PIEL = [(255, 251, 240), (249, 240, 220), (238, 224, 196), (220, 200, 166), (196, 172, 134)]


def _suave(keys, z):
    """Interpola tuplas (z, a, b, c...) con una curva suave (coseno) entre claves."""
    if z <= keys[0][0]:
        return keys[0][1:]
    for k0, k1 in zip(keys, keys[1:]):
        if k0[0] <= z <= k1[0]:
            t = (z - k0[0]) / (k1[0] - k0[0])
            t = (1 - math.cos(math.pi * t)) / 2
            return tuple(a + (b - a) * t for a, b in zip(k0[1:], k1[1:]))
    return keys[-1][1:]


def leon_del_alba():
    m = nuevo()
    rnd = random.Random(23)

    def pelaje(x, y, z):
        """Pelaje claro arriba y más dorado abajo, en vetas grandes (nada de ruido por vóxel)."""
        t = max(0.0, min(1.0, (62 - y) / 40))
        base = 0 if h(x // 5, y // 4, z // 5, 7) > 0.5 else 1
        return PIEL[min(4, base + int(t * 2.6))]

    # --------------------------------------------------------------- cuerpo por secciones (de la grupa al pecho)
    pieza(m, "cuerpo", (0, 48, 0))
    #        z     yc    rx    ry
    claves = [(-50, 49, 5.0, 6.0), (-44, 48, 11.5, 12.0), (-34, 47.5, 14.0, 14.5), (-20, 48.5, 12.0, 11.5),
              (-6, 48, 13.0, 13.5), (8, 48, 14.5, 15.8), (20, 49, 15.0, 16.5), (29, 48, 13.0, 15.0), (35, 47, 8.0, 10.0)]
    for z in range(-51, 37):
        yc, rx, ry = _suave(claves, z + 0.5)
        for x in range(-17, 18):
            for y in range(int(yc - ry) - 1, int(yc + ry) + 2):
                dx, dy = abs(x + 0.5) / rx, abs(y + 0.5 - yc) / ry
                if dx ** 2.3 + dy ** 2.3 <= 1.0:
                    m.v[(x, y, z)] = pelaje(x, y, z)
    lleno(m, (0, 44, 30), (12.5, 14.0, 8.5), lambda x, y, z, u: pelaje(x, y, z))           # pecho (quilla)
    for sx in (-1, 1):
        lleno(m, (sx * 9.5, 57, 19), (6.5, 7.0, 10.0), lambda x, y, z, u: pelaje(x, y, z))  # escápulas
        lleno(m, (sx * 9.0, 49, -34), (7.5, 12.5, 12.5), lambda x, y, z, u: pelaje(x, y, z))  # ancas

    # --------------------------------------------------------------- patas
    def zarpa(c, abajo=True):
        """Zarpa de cuatro dedos con garras de oro. c = centro de la palma."""
        lleno(m, c, (6.6, 4.0, 7.0), lambda x, y, z, u: PIEL[1] if u[1] > -0.2 else PIEL[3])
        for k, dx in enumerate((-4.2, -1.4, 1.4, 4.2)):
            dz = 5.8 if abs(dx) < 2 else 4.6
            dedo = (c[0] + dx, c[1] - 0.6, c[2] + dz)
            lleno(m, dedo, (2.0, 2.8, 2.4), lambda x, y, z, u: PIEL[1] if u[1] > -0.3 else PIEL[3])
            je.cono(m, (dedo[0], dedo[1] - 0.8, dedo[2] + 1.6), (dedo[0], dedo[1] - 3.4 if abs(dx) < 2 else dedo[1] - 3.0,
                    dedo[2] + 3.6), 0.9, lambda x, y, z: ORO[1], r1=0.3)
        lleno(m, (c[0], c[1] + 0.5, c[2] - 6.0), (3.0, 3.2, 2.6), lambda x, y, z, u: PIEL[1])  # espolón de atrás

    def brazalete(c, r):
        lleno(m, c, (r + 0.9, 1.6, r + 0.9), lambda x, y, z, u: ORO[1] if u[1] > 0 else ORO[3])
        lleno(m, (c[0], c[1], c[2] + r + 0.4), (1.4, 1.4, 1.0), lambda x, y, z, u: LUZ[0])      # gema

    f_piel = lambda x, y, z: pelaje(x, y, z)
    # delantera izquierda (-x): apoyada
    pieza(m, "pata_di", (-10, 52, 22))
    je.tubo(m, [(-10, 52, 22), (-10.5, 33, 17), (-10, 18, 21), (-10, 9, 24)], [9.0, 7.8, 6.2, 5.6], f_piel)
    lleno(m, (-10.5, 34, 16), (6.5, 5.0, 5.0), lambda x, y, z, u: pelaje(x, y, z))           # codo
    brazalete((-10, 17, 21), 6.2)
    zarpa((-10, 4, 26))
    # delantera derecha (+x): alzada, la muñeca doblada (pose heráldica "pasante")
    pieza(m, "pata_dd", (10, 52, 22))
    je.tubo(m, [(10, 52, 22), (10.5, 36, 22), (10, 27, 33), (10, 24, 38)], [9.0, 7.8, 6.2, 5.6], f_piel)
    lleno(m, (10.5, 37, 20), (6.5, 5.0, 5.0), lambda x, y, z, u: pelaje(x, y, z))
    brazalete((10, 29, 31), 6.0)
    zarpa((10, 19.5, 39))
    # traseras: muslo, rodilla adelante, corvejón atrás
    for sx in (-1, 1):
        lado = "d" if sx > 0 else "i"
        pieza(m, "pata_t" + lado, (sx * 10, 48, -34))
        je.tubo(m, [(sx * 10, 46, -34), (sx * 10.5, 30, -26), (sx * 10, 17, -40), (sx * 10, 7, -36)],
                [9.5, 7.0, 4.8, 5.2], f_piel)
        lleno(m, (sx * 10.5, 30, -28), (6.0, 5.0, 5.5), lambda x, y, z, u: pelaje(x, y, z))      # rodilla
        zarpa((sx * 10, 4, -32))

    # --------------------------------------------------------------- cola con llama de sol
    pieza(m, "cola", (0, 54, -48))
    pts = je.curva((0, 53, -48), (0, 30, -64), (5, 16, -58), 10) + je.curva((5, 16, -58), (8, 12, -50), (10, 22, -46), 6)[1:]
    radios = [3.6 - 1.4 * i / (len(pts) - 1) for i in range(len(pts))]
    je.tubo(m, pts, radios, lambda x, y, z: PIEL[2] if y > 20 else PIEL[1])
    fin = pts[-1]
    lleno(m, fin, (3.2, 2.2, 3.2), lambda x, y, z, u: ORO[2])
    lleno(m, (fin[0], fin[1] + 3.5, fin[2]), (4.0, 4.2, 4.0), lambda x, y, z, u: LUZ[2] if u[1] < 0.3 else LUZ[1])
    for k in range(9):
        a = math.tau * k / 9
        je.cono(m, (fin[0] + math.cos(a) * 2.5, fin[1] + 5, fin[2] + math.sin(a) * 2.5),
                (fin[0] + math.cos(a) * 5.5, fin[1] + 12 + (k % 3) * 2.5, fin[2] + math.sin(a) * 5.5 - 2), 1.7,
                lambda x, y, z: LUZ[0] if y > fin[1] + 11 else (LUZ[2] if y > fin[1] + 7 else ORO[1]), r1=0.3)

    # --------------------------------------------------------------- cabeza (alta, ancha, de planos firmes)
    HY, HZ = 75, 43
    pieza(m, "cabeza", (0, 64, 30))
    je.tubo(m, [(0, 52, 24), (0, 66, 34), (0, 72, 40)], [12.0, 10.5, 9.5],
            lambda x, y, z: ORO[2] if h(x // 2, y // 3, z // 2, 9) > 0.5 else ORO[3])     # cuello (cubierto de melena)
    # Cabeza esculpida: formas que se funden (unión suave de elipsoides con distancia), no bloques pegados.
    def elip(p, c, r):
        q = ((p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2])
        return (math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - 1.0) * min(r)

    def smin(a, b, k=2.6):
        hh = max(k - abs(a - b), 0.0) / k
        return min(a, b) - hh * hh * k / 4

    FORMAS = [((0, 0, 0), (11.0, 10.0, 10.5)),               # cráneo
              ((0, 3.4, 7.0), (10.0, 3.6, 4.8)),             # ceño
              ((0, -0.6, 12.0), (4.8, 4.4, 7.6)),            # puente de la nariz
              ((0, -5.6, 12.4), (7.8, 5.2, 7.6)),            # hocico
              ((0, -2.8, 18.6), (3.6, 2.4, 2.4)),            # almohadilla de la nariz
              ((-3.9, -8.0, 16.4), (4.4, 3.4, 3.8)), ((3.9, -8.0, 16.4), (4.4, 3.4, 3.8)),   # bigoteras
              ((-7.6, -4.6, 3.6), (6.0, 6.6, 7.2)), ((7.6, -4.6, 3.6), (6.0, 6.6, 7.2))]     # pómulos
    MAND = [((0, -11.8, 12.0), (4.8, 2.6, 5.6))]                                         # mentón

    def color_cara(x, y, z):
        yp = y - 0.6 * (z - 14)                              # proyectado como lo ve la cámara
        ax = abs(x)
        if z < 3.5 - max(0.0, 6 - y) * 0.4 and y > 1:
            return ORO[2] if (round(x) + round(z)) % 3 else ORO[3]          # la melena cubre la nuca y la coronilla
        if z > 3:
            # ojo fiero: el párpado de arriba es una línea recta que baja hacia la nariz, el de abajo una curva
            ex = ax - 5.2
            arriba = 2.6 + 0.38 * ex
            abajo = arriba - 3.4 * max(0.0, 1 - (ex / 3.6) ** 2)
            if abs(ex) < 3.6 and abajo < yp < arriba:
                medio = (arriba + abajo) / 2
                return LUZ[0] if (-1.4 < ex < 1.0 and abs(yp - medio) < 0.9) else LUZ[3]
            if abs(ex) < 4.4 and arriba <= yp < arriba + 1.3:
                return ORO[5]                                # párpado y ceño oscuro
            if abs(ex) < 3.8 and abajo - 0.9 < yp <= abajo:
                return ORO[4]                                # borde de abajo
            if 6.0 < yp < 7.6 and ax < 9.5:
                return ORO[1] if (x + 50) % 3 else ORO[0]    # diadema
            d = math.hypot(x, yp - 9.3)
            if d < 1.5:
                return LUZ[0]
            if d < 2.6:
                return ORO[2]
        if z > 18 and -4.6 < y < -1.2 and ax < 3.6 - (-1.2 - y) * 0.95:
            return ORO[5] if (-4.0 < y < -3.0 and 0.6 < ax < 2.2) else ORO[4]               # nariz
        if y < -4 and z > 8:
            return PIEL[0]
        if y < -12:
            return PIEL[2]
        return PIEL[0] if yp > 2 else PIEL[1]

    for x in range(-14, 15):
        for y in range(HY - 17, HY + 12):
            for z in range(HZ - 12, HZ + 23):
                p = (x + 0.5, y + 0.5 - HY, z + 0.5 - HZ)
                dm = MAND and elip(p, *MAND[0])
                d = 99.0
                for c, r in FORMAS:
                    d = smin(d, elip(p, c, r))
                if d <= 0:
                    m.v[(x, y, z)] = color_cara(*p)
                elif dm <= 0:
                    m.v[(x, y, z)] = color_cara(*p)
                    m.v.partes[(x, y, z)] = "mandibula"
    m.pivotes["mandibula"] = (0, HY - 10, HZ + 2)
    # boca entreabierta: luz adentro
    lleno(m, (0, HY - 10.6, HZ + 15.0), (4.2, 1.0, 3.0), lambda x, y, z, u: LUZ[0] if u[2] > 0.2 else LUZ[3])
    for sx in (-1, 1):
        for k in range(3):                                                              # bigotes de luz
            je.cono(m, (sx * 7.5, HY - 7.6 - k * 1.3, HZ + 17.0), (sx * 16, HY - 6 - k * 3.2, HZ + 14.5), 0.55,
                    lambda x, y, z: LUZ[1], r1=0.3)
        je.cono(m, (sx * 3.0, HY - 9.6, HZ + 18.0), (sx * 3.0, HY - 12.8, HZ + 17.6), 1.0, lambda x, y, z: ORO[0], r1=0.3)
    for sx in (-1, 1):                                                                  # orejas redondas
        lleno(m, (sx * 8.6, HY + 9.0, HZ - 1.5), (3.8, 4.0, 2.4), lambda x, y, z, u: ORO[3] if u[2] > 0.4 else PIEL[1])

    # --------------------------------------------------------------- melena: cientos de mechones curvos
    pieza(m, "melena", (0, 68, 32))
    MC = (0, HY - 3, HZ - 6)                                 # centro de la melena (detrás de la cara)
    capas = ((260, 10.5, 0.0, ORO[4], ORO[2]), (220, 12.0, -3.0, ORO[3], ORO[1]), (170, 13.0, -6.0, ORO[2], ORO[0]))
    for n, r0, zr, c_raiz, c_punta in capas:
        for i in range(n):
            a = rnd.uniform(0, math.tau)
            sa, ca = math.sin(a), math.cos(a)
            if sa < -0.55 and abs(ca) < 0.6 and zr == 0.0:
                continue                                     # bajo el mentón va el babero, aparte
            raiz = (MC[0] + ca * r0, MC[1] + sa * r0 * 1.05, MC[2] + zr + rnd.uniform(-2, 2))
            largo = rnd.uniform(15, 23) * (1.15 if sa < 0 else 1.0)
            # afuera + atrás; los de abajo caen con el peso; la punta se riza
            d = norm((ca, sa * 0.9 - 0.25, -0.55 + zr * 0.05))
            p1 = suma(raiz, d, largo * 0.55)
            p2 = suma(suma(raiz, d, largo), (ca * 0.3, -0.35 - max(0, -sa) * 0.6, -0.4), largo * 0.35)
            pts = je.curva(raiz, p1, p2, 6)
            grosor = rnd.uniform(2.3, 3.2)
            oscuro = rnd.random() < 0.28
            def col(x, y, z, raiz=raiz, largo=largo, oscuro=oscuro, c_raiz=c_raiz, c_punta=c_punta):
                t = min(1.0, math.dist((x, y, z), raiz) / (largo * 1.1))
                if oscuro:
                    return mezcla(ORO[4], ORO[3], t)
                return mezcla(c_raiz, c_punta, t) if t < 0.82 else LUZ[2]
            je.tubo(m, pts, [grosor] + [grosor * (1 - k / 6) ** 0.7 + 0.4 for k in range(1, 7)], col)
    # mechones sobre la cruz (detrás de la cabeza, hacia el lomo): tapan el hueco por donde se veía la espalda
    for i in range(90):
        x = rnd.uniform(-11, 11)
        raiz = (x, HY + rnd.uniform(-4, 6), HZ - 12 + rnd.uniform(-3, 3))
        largo = rnd.uniform(14, 22)
        p1 = (x * 1.2, raiz[1] - 3, raiz[2] - largo * 0.6)
        p2 = (x * 1.35, raiz[1] - 9, raiz[2] - largo)
        osc = rnd.random() < 0.3
        je.tubo(m, je.curva(raiz, p1, p2, 6), [3.0, 2.8, 2.5, 2.1, 1.7, 1.2, 0.6],
                lambda x, y, z, raiz=raiz, largo=largo, osc=osc:
                (ORO[3] if osc else mezcla(ORO[2], ORO[0], (raiz[2] - z) / largo)) if (raiz[2] - z) < largo * 0.85 else LUZ[2])
    # mechones sobre la coronilla, hacia atrás
    for i in range(40):
        x = rnd.uniform(-8, 8)
        raiz = (x, HY + 8 + rnd.uniform(-1, 2) - abs(x) * 0.25, HZ + 2 + rnd.uniform(-2, 1))
        largo = rnd.uniform(10, 16)
        pts = je.curva(raiz, (x * 1.15, raiz[1] + 4, raiz[2] - largo * 0.5), (x * 1.3, raiz[1] + 1, raiz[2] - largo), 5)
        je.tubo(m, pts, [2.6, 2.4, 2.0, 1.5, 1.0, 0.5],
                lambda x, y, z, raiz=raiz, largo=largo: mezcla(ORO[2], ORO[0], (raiz[2] - z) / largo))
    # babero: mechones que caen del mentón sobre el pecho
    for i in range(70):
        x = rnd.uniform(-10, 10)
        raiz = (x, HY - 14 + rnd.uniform(-2, 2), HZ + 2 + rnd.uniform(-3, 4) - abs(x) * 0.3)
        largo = rnd.uniform(12, 20) * (1 - abs(x) / 22)
        p1 = (x * 1.1, raiz[1] - largo * 0.6, raiz[2] + 3)
        p2 = (x * 1.15, raiz[1] - largo, raiz[2] + 1)
        pts = je.curva(raiz, p1, p2, 6)
        osc = rnd.random() < 0.3
        je.tubo(m, pts, [2.8, 2.6, 2.3, 2.0, 1.6, 1.1, 0.6],
                lambda x, y, z, raiz=raiz, largo=largo, osc=osc:
                (ORO[3] if osc else mezcla(ORO[2], ORO[0], (raiz[1] - y) / largo)) if (raiz[1] - y) < largo * 0.85 else LUZ[2])

    # --------------------------------------------------------------- el sol detrás: aro de oro y rayos de luz
    pieza(m, "sol", (0, HY, HZ - 14))
    SC = (0, HY - 2, HZ - 16)
    anillo(m, SC, 33, (1, 0, 0), (0, 1, 0), lambda a, d: LUZ[0] if (a * 32 / math.tau) % 1 < 0.12 else ORO[1], grosor=1.0, ancho=1.6)
    anillo(m, SC, 30.5, (1, 0, 0), (0, 1, 0), lambda a, d: ORO[3], grosor=0.5, ancho=0.6)
    for k in range(32):
        a = math.tau * k / 32 + math.pi / 2
        if math.sin(a) < -0.45:
            continue                                         # nada hacia abajo: ahí está el cuerpo
        largo = k % 2 == 0
        d = (math.cos(a), math.sin(a), 0.0)
        lado = (-math.sin(a), math.cos(a), 0.0)
        b = suma(SC, d, 34.0)
        hoja(m, b, d, lado, 15.0 if largo else 8.0, 2.6 if largo else 1.8,
             lambda t, s: ORO[2] if abs(s) > 0.7 and t < 0.5 else (LUZ[0] if t > 0.65 else (LUZ[2] if t > 0.3 else ORO[1])),
             grosor=0.6, perfil=lambda t: (1 - t) ** 0.9)

    # --------------------------------------------------------------- oro: medallón del pecho y soles en las ancas
    pieza(m, "cuerpo")
    def sol_grabado(i, j, k, R=6.5):
        if abs(k) > 1.0:
            return None
        d = math.hypot(i, j)
        if d > R:
            return None
        if d < 1.6:
            return LUZ[0]
        if d < 2.8:
            return LUZ[2]
        ang = (math.degrees(math.atan2(j, i)) + 15) % 30 - 15
        if d < R - 1.0:
            return ORO[1] if abs(ang) < 15 * (1 - (d - 2.8) / (R - 3.8)) else ORO[3]
        return ORO[2]
    # medallón colgando de una cadena bajo el babero
    placa_local(m, (0, 37, 40.5), (1, 0, 0), (0, 0.96, 0.28), 8, sol_grabado)
    for sx in (-1, 1):
        for i in range(10):
            t = i / 9
            punto(m, (sx * (5 + t * 7), 43.5 + t * 10, 39.5 - t * 5), ORO[1] if i % 2 else ORO[3])
    # sol en cada anca (marca de luz)
    for sx in (-1, 1):
        placa_local(m, (sx * 16.8, 50, -34), (0, 0, -sx), (0, 1, 0), 9,
                    lambda i, j, k: sol_grabado(i, j, k, 8.0) if abs(k) <= 1.0 else None)

    # --------------------------------------------------------------- motas de luz y sello solar
    pieza(m, "fuera")
    for _ in range(80):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(36, 50)
        if math.sin(a) > -0.4:
            punto(m, (SC[0] + math.cos(a) * r, SC[1] + math.sin(a) * r, SC[2] + rnd.uniform(-6, 6)), rnd.choice(LUZ[:3]))
    for _ in range(26):
        punto(m, (fin[0] + rnd.uniform(-6, 6), fin[1] + rnd.uniform(14, 26), fin[2] + rnd.uniform(-6, 6)), rnd.choice(LUZ[:3]))
    pieza(m, "suelo")
    anillo(m, (0, 0, -4), 40, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[2], grosor=0.4, ancho=0.8)
    anillo(m, (0, 0, -4), 37.5, (1, 0, 0), (0, 0, 1), lambda a, d: ORO[3], grosor=0.4, ancho=0.6)
    for k in range(24):
        a = math.tau * k / 24
        for i in range(4 if k % 2 else 7):
            punto(m, (math.cos(a) * (35 - i), 0.2, -4 + math.sin(a) * (35 - i)), ORO[3] if i < 4 else ORO[1])
    return m


PLUMA_ORO = [(255, 250, 230), (255, 240, 196), (252, 222, 150), (238, 192, 96), (206, 150, 60)]


def ala(m, sx, rnd, raiz=None, esc=1.0, giro=0.0, inclina=28.0, tema="blanco"):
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

        def col_oro(t, s):
            """Plumas de sol (Heraldo): blancas en la raíz y doradas hacia la punta, con el filo de luz."""
            fuera = s > 0.7 if sx > 0 else s < -0.7
            dentro = s < -0.66 if sx > 0 else s > 0.66
            if tipo == "primaria" and t > 0.9:
                return LUZ[1]                                   # punta encendida
            if tipo == "primaria" and fuera and t > 0.3:
                return LUZ[2]
            if dentro:
                return (206, 160, 92)
            if abs(s) < 0.09 and t < 0.86:
                return ORO[2]
            k = min(4, int(t * 4.2 + (0 if tono else 0.5)))
            return PLUMA_ORO[k if tipo != "cobertora" else min(k, 2)]

        def col(t, s):
            if tema == "oro":
                return col_oro(t, s)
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

def laminas(titulo, fn, archivo, cerca_sin=("ala", "fuera"), texto_cerca="SIN LAS ALAS PARA VER EL DETALLE"):
    """Las dos láminas de la skill: a escala del gato (tres cuartos, de frente, de espalda) y de cerca."""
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
        m = fn()
        if giro == -70:
            ys = [k[1] for k in m.v if m.v.partes.get(k) != "fuera"]
            print(titulo, "vóxeles", len(m.v), "alto", max(ys) - min(ys) + 1, "=",
                  round((max(ys) - min(ys) + 1) / alto_gato, 2), "gatos")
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
    d.text((W // 2, 58), titulo, font=f_t, fill=(255, 244, 214), anchor="mm")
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
    salida = os.path.join(carpeta, archivo + ".png")
    img.convert("RGB").save(salida)
    print("ok", salida, img.size)
    cerca = []
    for giro in (-70, -45):
        m = fn()
        for k in [k for k, p in m.v.partes.items() if any(p.startswith(c) for c in cerca_sin)]:
            del m.v[k]
        je.girar(m, giro)
        cerca.append(je.vx.render(m, seed=3))
    Wc = sum(f.width for f in cerca) + 3 * sep
    Hc = max(f.height for f in cerca) + 220
    img2 = je._fondo(Wc, Hc, (255, 214, 130), (24, 14, 40))
    d = ImageDraw.Draw(img2)
    d.text((Wc // 2, 56), titulo + "  ·  de cerca", font=f_t, fill=(255, 244, 214), anchor="mm")
    d.text((Wc // 2, 104), texto_cerca, font=f_e, fill=(255, 210, 120), anchor="mm")
    x = sep
    for f in cerca:
        pos = (x, Hc - 60 - f.height)
        img2.alpha_composite(f, pos)
        img2.alpha_composite(je._brillo(f, Wc, Hc, pos))
        x += f.width + sep
    salida2 = os.path.join(carpeta, archivo + "_cerca.png")
    img2.convert("RGB").save(salida2)
    print("ok", salida2, img2.size)


MONSTRUOS = {
    "arcangel": ("Arcángel Guerrera", lambda: arcangel_guerrera(), "solar_arcangel",
                 "SIN LAS ALAS PARA VER LA ARMADURA, EL YELMO, LA ESPADA Y EL ESCUDO"),
    "heraldo": ("Heraldo del Cénit", lambda: heraldo_del_cenit(), "solar_heraldo",
                "SIN LAS ALAS PARA VER LA MÁSCARA, EL MANTO, EL ESTANDARTE Y EL SOL EN LA MANO"),
    "leon": ("León del Alba", lambda: leon_del_alba(), "solar_leon",
             "SIN EL SOL NI LAS MOTAS, PARA VER LA CARA, LA MELENA Y EL ORO"),
}


def main():
    """python3 monstruos_solar.py [arcangel] [heraldo]   (sin nada: todos)"""
    pedidos = [a for a in sys_args if a in MONSTRUOS] or list(MONSTRUOS)
    for k in pedidos:
        titulo, fn, archivo, texto = MONSTRUOS[k]
        laminas(titulo, fn, archivo, texto_cerca=texto,
                cerca_sin=("sol", "fuera") if k == "leon" else ("ala", "fuera"))


if __name__ == "__main__":
    main()
