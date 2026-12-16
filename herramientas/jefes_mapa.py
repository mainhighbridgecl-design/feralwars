"""Jefes del mapa (los grandes del mundo abierto, uno por zona): diseños vóxel originales de Feral Wars.

Mismo estilo, escala y herramientas que los jefes elementales (herramientas/jefes_elementales.py): el frente mira a
+Z, las partes se marcan con parte(m, "nombre") para animarlas en el juego (herramientas/exportar_jefes.py las
exporta y juego3d/jefes/jefe_elemental.gd los arma).

Uso: python3 herramientas/jefes_mapa.py
Escribe referencias/jefes_mapa/<id>.png (lámina por jefe, para aprobar).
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

bola, tubo, cono, curva, h, parte, en_parte = je.bola, je.tubo, je.cono, je.curva, je.h, je.parte, je.en_parte
zigzag, sello, mezcla, degradado = je.zigzag, je.sello, je.mezcla, je.degradado
RAYO_E, NUBE_E = je.RAYO_E, je.NUBE_E


# ============================================================================= Borrascar, el Lobo Caballero de la Tempestad
# Un lobo enorme con barda de guerra (armadura de caballo de batalla) de acero oscuro con bordes de cobre verde y
# remaches de oro. Entre las placas le sale la tormenta: su melena y su cola son nubes negras con rayos adentro, y los
# ojos brillan por las rendijas del yelmo. Cuatro pararrayos de cobre le giran alrededor, y sobre la cabeza le flota
# una corona de nubes que suelta rayos. Pisa un sello de tormenta.
ACERO = [(52, 56, 66), (40, 44, 52), (66, 72, 84), (30, 32, 40)]
COBRE = [(96, 176, 150), (70, 140, 118), (130, 200, 172), (176, 116, 64)]   # verdín de cobre y cobre sin oxidar
ORO_R = (236, 196, 92)
PIEL = [(48, 46, 52), (38, 36, 42), (62, 58, 66)]
OJO = (255, 244, 150)


def _placa(x, y, z, borde, s=0):
    """Acero con vetas: más claro arriba (luz) y un borde de cobre verde."""
    if borde:
        return COBRE[int(h(x, y, z, s) * 2.99)]
    if h(x, y, z, s + 7) > 0.93:
        return ACERO[2]
    return ACERO[int(h(x, y, z, s) * 1.99)]


def lobo_tempestad():
    m = je.ModeloEscalado()
    je.ESC = 1.4
    rnd = random.Random(17)

    def pelaje(x, y, z):
        return PIEL[int(h(x, y, z) * 2.99)]

    # ---------------------------------------------------------------- piso: sello de tormenta y nubes bajas
    sello(m, 30, RAYO_E[3], RAYO_E[1], 8, salto=3)
    with en_parte(m, "nubes"):
        for i in range(9):
            a = math.tau * i / 9 + 0.2
            je._nube(m, (math.cos(a) * 20, 2, math.sin(a) * 16), rnd.uniform(3.5, 5.5))

    # ---------------------------------------------------------------- cuerpo con la barda
    parte(m, "cuerpo")
    # tronco del lobo (pecho alto, cadera más baja): plantado, una pata adelantada
    bola(m, 0, 27, 6, 10.5, 10, 11, pelaje)
    bola(m, 0, 25, -9, 9.5, 9, 10, pelaje)
    # flanchards: placas a los costados, en bandas con borde de cobre
    for sx in (-1, 1):
        for k, (z0, z1) in enumerate(((10, 16), (2, 10), (-6, 2), (-14, -6))):
            for z in range(z0, z1):
                for y in range(21, 33):
                    r = 10.2 + (0.6 if k % 2 == 0 else 0.0)
                    ry = (y - 26) / 9.5
                    if abs(ry) > 1:
                        continue
                    x = sx * r * math.sqrt(max(0.0, 1 - ry * ry)) * (1.0 if z > -2 else 0.92)
                    borde = z in (z0, z1 - 1) or y in (21, 22)
                    m.put(x, y, z, _placa(x, y, z, borde, k))
                    m.put(x - sx, y, z, ACERO[3])
            m.put(sx * 10.6, 23, (z0 + z1) / 2, ORO_R)                    # remache de oro abajo de cada placa
    # silla y gualdrapa: una tela roja oscura que cuelga a los costados bajo la armadura (estandarte del caballero)
    for sx in (-1, 1):
        for z in range(-8, 6):
            for y in range(12, 19):
                ondula = math.sin(z * 0.7 + y * 0.3) * 0.6
                m.put(sx * (9.6 + ondula), y, z, (120, 26, 34) if (y + z) % 5 else (156, 40, 44))
            m.put(sx * 9.6, 12, z, ORO_R if z % 2 else (190, 150, 60))      # fleco dorado
    # placa del lomo (crupera) con una cresta de cobre a lo largo
    for z in range(-18, 14):
        for x in range(-6, 7):
            y = 34.5 - (x * x) / 14 + (0.8 if z > 0 else 0)
            m.put(x, y, z, _placa(x, y, z, abs(x) >= 5, 3))
        if z % 3 == 0:
            cono(m, (0, 35.5, z), (0, 39 + (2 if -4 < z < 8 else 0), z - 1.5), 0.9, COBRE[2])   # cresta de aletas
    # peto (peytral): placa redonda en el pecho con el emblema del rayo
    for y in range(17, 34):
        for x in range(-9, 10):
            d = (x / 9.0) ** 2 + ((y - 25.5) / 8.5) ** 2
            if d <= 1:
                z = 16.5 - d * 3
                m.put(x, y, z, _placa(x, y, z, d > 0.82, 5))
    zigzag(m, (-2, 31, 17), (2, 20, 17), OJO, rnd, 4, 0.6, 1.4)                 # emblema: rayo de oro brillante
    for a in range(0, 360, 30):
        m.put(math.cos(math.radians(a)) * 7.6, 25.5 + math.sin(math.radians(a)) * 7.2, 15.2, ORO_R)

    # ---------------------------------------------------------------- patas: grebas de acero, garras de cobre
    PATAS = [(-1, 12, 0.0), (1, 12, 4.0), (-1, -12, 0.0), (1, -12, 0.0)]       # la delantera derecha adelantada
    for sx, zz, adelanta in PATAS:
        z0 = zz + adelanta
        tubo(m, [(sx * 7, 22, zz), (sx * 8, 13, z0 + 1), (sx * 8.2, 5, z0 + 2), (sx * 8.2, 1.5, z0 + 3)],
             [4.6, 3.8, 3.2, 3.2], pelaje)
        for y in range(3, 15):                                                 # greba: cilindro de placas
            for k in range(20):
                a = math.tau * k / 20
                t = (y - 3) / 12
                cz = z0 + 2 - t * 1.0
                m.put(sx * 8.2 + math.cos(a) * 3.9, y, cz + math.sin(a) * 3.9,
                      _placa(a, y, cz, y in (3, 4, 14) or k in (0, 10), 9))
        bola(m, sx * 8.2, 13.5, z0 + 3.5, 3.2, 2.6, 2.6, lambda x, y, z: COBRE[0] if y > 13.5 else ACERO[2])   # rodillera
        cono(m, (sx * 8.2, 15, z0 + 4), (sx * 8.2, 17, z0 + 8), 1.2, COBRE[2])                              # púa de la rodillera
        bola(m, sx * 8.2, 1.6, z0 + 5, 4, 1.8, 4.6, ACERO[1])                                                # pie
        for g in (-2.4, 0, 2.4):
            tubo(m, [(sx * 8.2 + g, 2, z0 + 8.6), (sx * 8.2 + g * 1.1, 0.6, z0 + 11)], [0.9, 0.4], COBRE[3])   # garras de cobre

    # ---------------------------------------------------------------- melena de tormenta (sale entre las placas)
    with en_parte(m, "melena"):
        for i in range(18):
            a = rnd.uniform(-1.3, 1.3)
            y = rnd.uniform(34, 48)
            c = (math.sin(a) * 9, y, 16 - abs(math.sin(a)) * 5 + rnd.uniform(-4, 1))
            r = rnd.uniform(2.8, 4.6)
            bola(m, *c, r, r * 0.8, r, lambda x, yy, z, cy=c[1]: NUBE_E[4] if yy < cy - 1 else (NUBE_E[0] if h(x, yy, z) > 0.4 else NUBE_E[1]))
        for i in range(7):                                                     # rayos adentro de la melena
            a = rnd.uniform(-1.0, 1.0)
            p0 = (math.sin(a) * 8, rnd.uniform(36, 46), 14)
            zigzag(m, p0, (p0[0] * 1.5, p0[1] + rnd.uniform(4, 8), p0[2] - rnd.uniform(4, 9)), RAYO_E[1], rnd, 3, 0.5, 1.2)

    # ---------------------------------------------------------------- cuello con crinet (placas superpuestas)
    with en_parte(m, "cuello"):
        tubo(m, [(0, 32, 12), (0, 40, 19), (0, 45, 24)], [7.5, 6.6, 6.2], pelaje)
        for k in range(5):
            cy, cz = 36 + k * 2.0, 13 + k * 2.4
            for a in range(-80, 81, 8):
                r = 7.4 - k * 0.25
                x, y = math.sin(math.radians(a)) * r, cy + math.cos(math.radians(a)) * r * 0.85
                m.put(x, y, cz, _placa(x, y, cz, k == 4 or abs(a) > 70, 11))
                m.put(x * 0.92, y - 0.5, cz + 1, ACERO[3])

    # ---------------------------------------------------------------- cabeza con el yelmo (testera) y la boca abierta
    parte(m, "cabeza")
    HY, HZ = 47, 28
    bola(m, 0, HY, HZ, 8.2, 7.4, 8.0, pelaje)
    # hocico largo de lobo, boca entreabierta con colmillos
    tubo(m, [(0, HY - 1, HZ + 4), (0, HY - 2, HZ + 11), (0, HY - 2.5, HZ + 14)], [4.4, 3.4, 2.8], pelaje)
    tubo(m, [(0, HY - 6, HZ + 4), (0, HY - 7.5, HZ + 10), (0, HY - 8, HZ + 12.5)], [3.2, 2.4, 1.8], PIEL[1])    # mandíbula
    tubo(m, [(0, HY - 4.6, HZ + 5), (0, HY - 5.4, HZ + 11)], [2.2, 1.4], (110, 24, 40))                        # boca
    for sx in (-1, 1):
        for zc in (HZ + 12, HZ + 9.5):
            cono(m, (sx * 1.6, HY - 3.6, zc), (sx * 1.4, HY - 6.2, zc + 0.4), 0.7, (240, 236, 220))           # colmillos de arriba
        cono(m, (sx * 1.4, HY - 7, HZ + 11), (sx * 1.3, HY - 4.8, HZ + 11.6), 0.6, (240, 236, 220))         # de abajo
    zigzag(m, (0, HY - 5, HZ + 10), (0, HY - 9, HZ + 17), RAYO_E[1], rnd, 3, 0.6, 0.8)                       # chispa en la boca
    bola(m, 0, HY - 2, HZ + 14.8, 1.4, 1.1, 0.9, (20, 18, 22))                                                 # nariz
    # testera: placa que cubre la frente y el lomo del hocico, con una cresta y dos rendijas para los ojos
    for z in range(int(HZ - 5), int(HZ + 13)):
        t = (z - (HZ - 5)) / 18.0
        ancho = 6.2 - t * 3.2
        for x in range(-7, 8):
            if abs(x) > ancho:
                continue
            y = HY + 5.4 - t * 6.2 - (x * x) / 14.0
            borde = abs(x) >= ancho - 1 or z in (int(HZ - 5), int(HZ + 12))
            m.put(x, y, z, _placa(x, y, z, borde, 13))
            m.put(x, y - 1, z, ACERO[3])
    for sx in (-1, 1):                                                         # carrilleras a los costados de la cara
        for z in range(int(HZ - 3), int(HZ + 5)):
            for y in range(int(HY - 5), int(HY + 3)):
                m.put(sx * 7.2, y, z, _placa(sx, y, z, y == HY - 5 or z == HZ - 3, 15))
    with en_parte(m, "ojo"):
        for sx in (-1, 1):
            m.box(sx * 3.2 - 1, HY + 1.5, HZ + 6.2, 3, 1, 1, OJO)               # rendija del yelmo con el ojo encendido
            m.put(sx * 3.2 - (0 if sx > 0 else 0), HY + 1.5, HZ + 6.8, (255, 255, 255))
    # cuerno-pararrayos de cobre en la frente, y las orejas que salen por aberturas del yelmo
    cono(m, (0, HY + 5, HZ + 3), (0, HY + 13, HZ + 8), 1.6, lambda x, y, z: OJO if y > HY + 11.5 else COBRE[0])
    for k in range(3):
        for a in range(0, 360, 40):
            m.put(math.cos(math.radians(a)) * 1.8, HY + 6.5 + k * 1.8, HZ + 4 + k * 1.1, ORO_R)              # anillos de oro
    for sx in (-1, 1):
        tubo(m, [(sx * 4, HY + 4, HZ - 2), (sx * 6.5, HY + 10, HZ - 4), (sx * 7.5, HY + 14, HZ - 6)], [2.6, 1.6, 0.6], PIEL[2])
        tubo(m, [(sx * 4.4, HY + 5, HZ - 1.4), (sx * 6.6, HY + 9.4, HZ - 3.2)], [1.2, 0.6], (140, 70, 70))
        cono(m, (sx * 6.5, HY + 3, HZ - 4), (sx * 12, HY + 6, HZ - 12), 1.4, COBRE[1])                         # alas del yelmo, hacia atrás

    # ---------------------------------------------------------------- cola de nube con rayos
    with en_parte(m, "cola"):
        pts = curva((0, 28, -18), (0, 40, -30), (0, 30, -42), 12)
        for i, p in enumerate(pts):
            r = 4.8 - i * 0.22
            bola(m, *p, r, r * 0.85, r, lambda x, y, z, cy=p[1]: NUBE_E[3] if y > cy + r * 0.3 else NUBE_E[int(h(x, y, z) * 1.99)])
        for i in range(4):
            p = pts[rnd.randint(2, 11)]
            zigzag(m, p, (p[0] + rnd.uniform(-6, 6), p[1] - rnd.uniform(4, 9), p[2] - rnd.uniform(1, 5)), RAYO_E[0], rnd, 3, 0.5, 1)

    # ---------------------------------------------------------------- corona de nubes que flota sobre la cabeza
    with en_parte(m, "flotantes"):
        CY, CZ = HY + 22, HZ - 2
        for i in range(8):
            a = math.tau * i / 8
            je._nube(m, (math.cos(a) * 7, CY + math.sin(i * 2.1) * 1.2, CZ + math.sin(a) * 6), 2.8)
        for i in range(4):
            a = math.tau * i / 4 + 0.4
            p0 = (math.cos(a) * 7, CY - 1, CZ + math.sin(a) * 6)
            zigzag(m, p0, (p0[0] * 0.4, HY + 9, p0[2] * 0.3 + HZ * 0.7), RAYO_E[1], rnd, 4, 0.5, 1.4)

    # ---------------------------------------------------------------- cuatro pararrayos de cobre que le giran alrededor
    with en_parte(m, "orbita"):
        for i in range(4):
            a = math.tau * i / 4 + math.pi / 4
            cx, cz, base = math.cos(a) * 22, math.sin(a) * 18 - 2, 22 + (i % 2) * 6
            tubo(m, [(cx, base, cz), (cx, base + 14, cz)], [1.0, 0.7], lambda x, y, z: COBRE[0] if int(y) % 4 else ORO_R)
            cono(m, (cx, base + 14, cz), (cx, base + 18, cz), 1.2, OJO)
            for k in range(2):                                                 # bobinas
                for b in range(0, 360, 30):
                    m.put(cx + math.cos(math.radians(b)) * 1.8, base + 4 + k * 5, cz + math.sin(math.radians(b)) * 1.8, COBRE[3])
            zigzag(m, (cx, base + 18, cz), (cx * 0.55, base + 10, cz * 0.55), RAYO_E[1], rnd, 4, 0.5, 1.6)   # arco hacia el lobo

    # ---------------------------------------------------------------- rayos sueltos y chispas en el aire
    with en_parte(m, "arcos"):
        for i in range(10):
            a = rnd.uniform(0, math.tau); r = rnd.uniform(14, 26)
            p0 = (math.cos(a) * r, rnd.uniform(6, 50), math.sin(a) * r * 0.8)
            zigzag(m, p0, (p0[0] + rnd.uniform(-3, 3), p0[1] + rnd.uniform(2, 5), p0[2]), RAYO_E[0], rnd, 2, 0.5, 1)
    parte(m, "cuerpo")
    je.girar(m, 28)                                                            # tres cuartos: se lucen la cara, el peto y el costado
    return m


# ============================================================================= lista y láminas
# (id, nombre, zona, elemento para los efectos, función, habilidades, color de luz, color de fondo)
JEFES = [
    ("borrascar", "Borrascar, el Lobo Caballero de la Tempestad", "Cumbres de la Tormenta", "electrico",
     lobo_tempestad,
     ["Carga de caballero: embiste en línea y cada placa suelta un rayo a los lados",
      "Llama a la tormenta: los cuatro pararrayos giran y caen rayos donde marcan",
      "Aullido del trueno: la corona estalla y aturde a todos cerca",
      "Con poca vida se le cae la barda: más rápido, pero recibe más daño"],
     (255, 226, 60), (6, 8, 28)),
]


def lamina(jid, nombre, zona, fn, habilidades, luz, oscuro, carpeta, ref):
    jefe = je.vx.render(fn(), seed=3)
    je.ESC = 1.0
    f = min(1.0, 700 / jefe.height, 920 / jefe.width)
    if f < 1.0:
        jefe = jefe.resize((int(jefe.width * f), int(jefe.height * f)), Image.LANCZOS)
    W, H = 1600, 1000
    img = je._fondo(W, H, luz, oscuro)
    suelo = 830
    # nubarrones arriba y lluvia en diagonal: la zona del jefe es un pico con tormenta permanente
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    rnd = random.Random(4)
    for _ in range(40):
        x, y, r = rnd.uniform(-100, W + 100), rnd.uniform(-60, 220), rnd.uniform(80, 200)
        d.ellipse((x - r, y - r * 0.45, x + r, y + r * 0.45), fill=(14, 16, 30, 120))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(24)))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(420):
        x, y = rnd.uniform(-200, W), rnd.uniform(0, H)
        d.line((x, y, x + 9, y + 34), fill=(180, 200, 255, rnd.randint(30, 80)), width=1)
    img.alpha_composite(capa)
    # silueta de montañas
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    pts, x = [(0, suelo)], 0
    while x < W:
        x += rnd.uniform(60, 140)
        pts.append((x, suelo - rnd.uniform(120, 300)))
    pts += [(W, suelo), (0, suelo)]
    d.polygon(pts, fill=(18, 20, 36, 255))
    img.alpha_composite(capa)
    som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(som).ellipse((560 - jefe.width * 0.55, suelo - 40, 560 + jefe.width * 0.55, suelo + 40), fill=(0, 0, 0, 130))
    img.alpha_composite(som.filter(ImageFilter.GaussianBlur(10)))
    je._efectos(img, "Eléctrico", luz, (60, 140, 1100, suelo), (560, suelo - jefe.height * 0.62), 7)
    je._particulas(img, (190, 230, 255), 60, 9, (80, 120, 1040, suelo))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = jefe.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    tinte = Image.new("RGBA", jefe.size, (120, 170, 255, 0))
    tinte.putalpha(a.point(lambda v: v // 2))
    halo.alpha_composite(tinte, (560 - jefe.width // 2, suelo - jefe.height))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
    img.alpha_composite(jefe, (560 - jefe.width // 2, suelo - jefe.height))
    img.alpha_composite(je._brillo(jefe, W, H, (560 - jefe.width // 2, suelo - jefe.height)))
    sombra = ref.resize((int(ref.width * 0.5 * f), int(ref.height * 0.5 * f)), Image.LANCZOS)
    sombra.putalpha(sombra.getchannel("A").point(lambda v: int(v * 0.6)))
    img.alpha_composite(sombra, (1220, suelo - sombra.height))
    d = ImageDraw.Draw(img)
    f_t = je._fuente("cardo/Cardo-Bold.ttf", 52)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 24)
    f_h = je._fuente("crimsontext/CrimsonText-SemiBold.ttf", 30)
    f_c = je._fuente("crimsontext/CrimsonText-Italic.ttf", 24)
    d.text((1220 + sombra.width // 2, suelo + 26), "Maine Coon a escala", font=f_c, fill=(220, 220, 220), anchor="mm")
    d.text((60, 50), nombre, font=f_t, fill=mezcla(luz, (255, 255, 255), 0.55))
    d.text((62, 120), ("JEFE DEL MAPA  ·  " + zona + "  ·  ELÉCTRICO").upper(), font=f_e, fill=luz)
    px, py = 1180, 140
    caja = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(caja).rounded_rectangle((px - 20, py - 20, W - 40, py + 360), 18, fill=(0, 0, 0, 120), outline=luz + (170,), width=2)
    img.alpha_composite(caja)
    d = ImageDraw.Draw(img)
    d.text((px, py), "Lo que hace", font=f_h, fill=luz)
    y = py + 50
    for t in habilidades:
        palabras, lineas, actual = t.split(), [], ""
        for p in palabras:
            if f_c.getlength(actual + " " + p) > W - 40 - px - 30:
                lineas.append(actual); actual = p
            else:
                actual = (actual + " " + p).strip()
        lineas.append(actual)
        d.rectangle((px, y + 10, px + 8, y + 18), fill=luz)
        for j, l in enumerate(lineas):
            d.text((px + 20, y + j * 27), l, font=f_c, fill=(236, 232, 220))
        y += len(lineas) * 27 + 16
    d.text((W - 40, H - 30), "diseño para aprobar", font=f_c, fill=(170, 170, 180), anchor="rs")
    img.convert("RGB").save(os.path.join(carpeta, jid + ".png"))
    return img


def main():
    carpeta = os.path.join(RAIZ, "referencias", "jefes_mapa")
    os.makedirs(carpeta, exist_ok=True)
    ref = je.vx.render(je.md.maine_coon(), seed=3)
    for jid, nombre, zona, el, fn, hab, luz, oscuro in JEFES:
        lamina(jid, nombre, zona, fn, hab, luz, oscuro, carpeta, ref)
        print("ok", jid)


if __name__ == "__main__":
    main()
