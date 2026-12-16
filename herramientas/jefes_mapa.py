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


# ============================================================================= Nevaris, la Pantera Caballero de la Escarcha
# Una pantera de las nieves enorme, de pie, con armadura de acero escarchado. En el pecho le late un corazón de hielo
# que brilla, y sobre la cabeza lleva una corona de cristales de hielo que crecen hacia arriba y hacia atrás. La melena
# es de carámbanos. En la mano derecha empuña un mandoble de hielo puro, largo como ella, y en la izquierda abierta le
# gira una ventisca. Una capa congelada, rota abajo, le cae por la espalda; la cola gruesa de pantera se enrosca. Donde
# pisa el suelo se congela: escarcha, pinchos de hielo que salen del piso y cristales que flotan a su alrededor.
PELO_N = [(240, 242, 248), (222, 226, 236), (200, 206, 220)]
MANCHA = [(72, 78, 94), (52, 58, 74)]
ESCARCHA = [(112, 134, 176), (94, 114, 156), (78, 96, 138), (60, 74, 112)]      # acero azul acerado, escarchado en los filos
FONDO_A = [(54, 64, 96), (40, 48, 76)]                                            # acero oscuro bajo las placas
HIELO = [(250, 255, 255), (206, 246, 255), (134, 220, 252), (76, 170, 236), (40, 110, 200)]
RUNA = (190, 160, 255)                                                            # runas violetas grabadas


def _pelo(x, y, z):
    """Pelaje blanco de pantera de las nieves con rosetas oscuras."""
    gx, gy = math.floor(x / 4.0), math.floor(y / 4.0)
    cx, cy = gx * 4 + 2 + (h(gx, gy, 1) - 0.5) * 1.6, gy * 4 + 2 + (h(gx, gy, 2) - 0.5) * 1.6
    d = math.hypot(x - cx, y - cy)
    if h(gx, gy, math.floor(z / 4.0)) > 0.6 and 1.1 < d < 1.8:
        return MANCHA[int(h(x, y, z) * 1.99)]                     # anillo de la roseta
    return PELO_N[int(h(x, y, z) * 2.99)]


def _acero(x, y, z, borde=False, s=0):
    if borde:
        return HIELO[1] if h(x, y, z, s) > 0.3 else PELO_N[0]       # filos escarchados, casi blancos
    if h(x, y, z, s + 3) > 0.95:
        return HIELO[2]
    return ESCARCHA[int(h(x, y, z, s) * 2.2)]


def _hielo(punta, largo_brillo=4.0):
    def f(x, y, z):
        d = math.dist((x, y, z), punta)
        if d < largo_brillo * 0.4:
            return HIELO[0]
        if d < largo_brillo:
            return HIELO[1]
        return HIELO[2] if h(x, y, z, 5) > 0.35 else HIELO[3]
    return f


def _cristal(m, base, punta, r):
    cono(m, base, punta, r, _hielo(punta, r * 2.2), r1=0.4)


def pantera_escarcha():
    m = je.ModeloEscalado()
    je.ESC = 1.3
    rnd = random.Random(29)

    # ---------------------------------------------------------------- piso congelado
    sello(m, 30, HIELO[3], HIELO[1], 6, salto=2)
    with en_parte(m, "suelo"):
        for _ in range(380):                                                     # escarcha en manchas
            a, r = rnd.uniform(0, math.tau), 24 * math.sqrt(rnd.random())
            m.put(math.cos(a) * r, 0, math.sin(a) * r, HIELO[1] if rnd.random() < 0.4 else (226, 240, 252))
        for i in range(9):                                                       # pinchos de hielo que salen del piso
            a = math.tau * i / 9 + rnd.uniform(-0.15, 0.15)
            r = rnd.uniform(19, 26)
            b = (math.cos(a) * r, 0, math.sin(a) * r)
            alto = rnd.uniform(5, 13)
            _cristal(m, b, (b[0] * 1.15, alto, b[2] * 1.15), rnd.uniform(1.4, 2.6))
            _cristal(m, b, (b[0] * 1.05 + rnd.uniform(-3, 3), alto * 0.6, b[2] * 1.05 + rnd.uniform(-3, 3)), 1.0)

    # ---------------------------------------------------------------- piernas con grebas y escarpes
    parte(m, "cuerpo")
    for sx, adelante in ((-1, 3.0), (1, -2.0)):                                 # una pierna adelantada: postura firme
        x = sx * 6
        tubo(m, [(x, 26, 0), (x * 1.05, 14, adelante + 1.5), (x * 1.05, 3, adelante)], [5.0, 4.0, 3.6], _pelo)
        for y in range(2, 24):                                                    # greba y quijote (placas)
            t = y / 24.0
            r = 3.9 + t * 1.3
            cz = adelante + (1.5 - abs(y - 14) * 0.1)
            for k in range(22):
                a = math.tau * k / 22
                px, pz = x * 1.05 + math.cos(a) * r, cz + math.sin(a) * r
                m.put(px, y, pz, _acero(px, y, pz, y in (2, 12, 13, 23) or k == 5, 1))
        bola(m, x * 1.05, 13, adelante + 5.4, 3.0, 2.6, 2.0, lambda xx, yy, zz: HIELO[2] if yy > 13.5 else ESCARCHA[0])  # rodillera
        _cristal(m, (x * 1.05, 14, adelante + 6.5), (x * 1.05, 18, adelante + 10), 1.1)
        bola(m, x * 1.05, 1.5, adelante + 3, 4.0, 1.8, 6.0, lambda xx, yy, zz: _acero(xx, yy, zz, yy > 2.6, 2))  # escarpe
        for g in (-2, 0, 2):
            cono(m, (x * 1.05 + g, 1.5, adelante + 8.4), (x * 1.05 + g, 0.5, adelante + 10.6), 0.8, HIELO[1])   # garras de hielo
    # faldar: escarcelas en abanico sobre la cadera
    for k in range(9):
        a = math.radians(-100 + k * 25)
        for y in range(20, 28):
            r = 9.5 + (28 - y) * 0.35
            for w in range(-2, 3):
                aa = a + w * 0.045
                px, pz = math.sin(aa) * r, math.cos(aa) * r * 0.8
                m.put(px, y, pz, _acero(px, y, pz, y == 20 or abs(w) == 2, 4))

    # ---------------------------------------------------------------- torso: coraza con el corazón de hielo
    bola(m, 0, 35, 0, 10.5, 10, 7.8, _pelo)
    for y in range(26, 46):
        for x in range(-11, 12):
            t = (y - 26) / 20.0
            ancho = 8.6 + t * 3.2
            if abs(x) > ancho:
                continue
            z = 7.8 - (x / ancho) ** 2 * 4.2 + math.sin(t * math.pi) * 1.4
            borde = abs(x) >= ancho - 1 or y in (26, 45)
            m.put(x, y, z, _acero(x, y, z, borde, 6))
            m.put(x, y, z - 1, FONDO_A[0])
        if y % 4 == 0:                                                             # costillas de la coraza
            for x in range(-6, 7):
                m.put(x, y, 7.8 - (x / 9) ** 2 * 4.2 + 1.6, ESCARCHA[3])
    # corazón de hielo en el pecho, con runas a su alrededor
    bola(m, 0, 37, 10, 3.2, 3.6, 2.4, lambda x, y, z: HIELO[0] if math.dist((x, y, z), (0, 37.5, 11.5)) < 1.8 else HIELO[2])
    for k in range(8):
        a = math.tau * k / 8
        _cristal(m, (math.cos(a) * 3.4, 37 + math.sin(a) * 3.8, 9.6), (math.cos(a) * 6, 37 + math.sin(a) * 6.5, 9.4), 0.8)
    for k in range(16):
        a = math.tau * k / 16
        m.put(math.cos(a) * 7.0, 37 + math.sin(a) * 7.0, 9.0 - abs(math.cos(a)) * 2.6, RUNA if k % 2 else HIELO[1])
    # hombreras enormes con tres cristales cada una
    for sx in (-1, 1):
        bola(m, sx * 12, 44, 0, 6.2, 4.6, 6.4, lambda x, y, z: _acero(x, y, z, y < 41.5, 8))
        for k in range(3):
            _cristal(m, (sx * (11 + k * 2), 47, -2 + k * 2), (sx * (15 + k * 4), 55 - k * 2, -4 + k * 1.5), 1.6 - k * 0.3)

    # ---------------------------------------------------------------- capa congelada (por la espalda, rota abajo)
    with en_parte(m, "tunica"):
        for y in range(6, 46):
            t = (46 - y) / 40.0
            ancho = 11 + t * 7
            for xx in range(int(-ancho), int(ancho) + 1):
                corte = h(xx, 0, 0, 9) * 7 * t
                if y < 6 + corte:
                    continue
                z = -8.5 - t * 5 - math.cos(xx * 0.5) * 0.8
                col = (36, 44, 92) if (xx + y) % 9 else (50, 60, 120)          # índigo profundo
                if y < 10 + corte or abs(xx) >= int(ancho):
                    col = HIELO[1] if h(xx, y, z) > 0.4 else (226, 240, 252)    # borde congelado
                m.put(xx, y, z, col)
                if y < 9 + corte and h(xx, y, 3) > 0.55:
                    _cristal(m, (xx, y, z), (xx, y - 3 - h(xx, y, 4) * 3, z - 0.5), 0.6)   # carámbanos colgando

    # ---------------------------------------------------------------- cola de pantera
    with en_parte(m, "cola"):
        pts = curva((0, 22, -8), (6, 8, -22), (16, 6, -10), 14)
        pts += curva((16, 6, -10), (24, 5, -2), (22, 12, 4), 8)[1:]
        for i, p in enumerate(pts):
            r = 3.6 - i * 0.06
            bola(m, *p, r, r, r, _pelo)
        _cristal(m, pts[-1], (pts[-1][0] - 1, pts[-1][1] + 5, pts[-1][2] + 2), 1.4)

    # ---------------------------------------------------------------- brazo derecho con el mandoble de hielo
    with en_parte(m, "brazo_d"):
        hombro, codo, mano = (13, 42, 1), (16, 32, 6), (14, 26, 14)
        tubo(m, [hombro, codo, mano], [4.2, 3.6, 3.2], _pelo)
        for p, r in ((codo, 3.9), (mano, 3.6)):                                    # codal y guantelete
            bola(m, *p, r, r, r, lambda x, y, z: _acero(x, y, z, h(x, y, z) > 0.8, 10))
        # mandoble: empuñadura en la mano, hoja de hielo larga hacia abajo y adelante, punta cerca del piso
        dir_ = (0.05, -0.62, 0.78)
        n = math.sqrt(sum(c * c for c in dir_)); dir_ = tuple(c / n for c in dir_)
        pom = tuple(mano[j] - dir_[j] * 6 for j in range(3))
        bola(m, *pom, 1.6, 1.6, 1.6, HIELO[1])                                     # pomo
        tubo(m, [pom, mano], [0.9, 0.9], (40, 50, 90))                              # puño envuelto
        guarda = tuple(mano[j] + dir_[j] * 2.2 for j in range(3))
        for sxx in (-1, 1):                                                         # guarda: dos cristales en cruz
            _cristal(m, guarda, (guarda[0] + sxx * 7, guarda[1] + 2.5, guarda[2] - 0.5), 1.3)
        bola(m, *guarda, 1.6, 1.6, 1.6, RUNA)
        punta = tuple(guarda[j] + dir_[j] * 34 for j in range(3))
        L = 34
        for k in range(int(L * 2.5)):                                               # hoja ancha que se afina, filo brillante
            t = k / (L * 2.5)
            c = tuple(guarda[j] + dir_[j] * L * t for j in range(3))
            ancho = 3.0 * (1 - t) + 0.5
            for w in range(-int(ancho * 2), int(ancho * 2) + 1):
                ww = w / 2.0
                p = (c[0] + ww, c[1], c[2])
                filo = abs(ww) > ancho - 0.8
                nucleo = abs(ww) < 0.6
                m.put(*p, HIELO[0] if (filo or t > 0.9) else (HIELO[3] if nucleo else HIELO[2] if h(*p, 7) > 0.3 else HIELO[1]))
                m.put(p[0], p[1] - 0.6, p[2] + 0.5, HIELO[3] if nucleo else HIELO[2])
            if k % 9 == 4:
                m.put(c[0], c[1] + 0.5, c[2] - 0.4, RUNA)                          # runas a lo largo de la hoja
        for k in range(5):                                                          # escarcha que gotea del filo
            t = 0.3 + k * 0.13
            c = tuple(guarda[j] + dir_[j] * L * t for j in range(3))
            _cristal(m, (c[0] + 2.4, c[1], c[2]), (c[0] + 3, c[1] - 2.5, c[2] + 0.5), 0.6)

    # ---------------------------------------------------------------- brazo izquierdo: mano abierta con una ventisca
    with en_parte(m, "brazo_i"):
        hombro, codo, mano = (-13, 42, 1), (-17, 34, 5), (-19, 30, 12)
        tubo(m, [hombro, codo, mano], [4.2, 3.6, 3.2], _pelo)
        for p, r in ((codo, 3.9), (mano, 3.4)):
            bola(m, *p, r, r, r, lambda x, y, z: _acero(x, y, z, h(x, y, z) > 0.8, 12))
        for g in range(4):                                                         # dedos abiertos hacia arriba, con garras
            gx = mano[0] - 2 + g * 1.3
            tubo(m, [(gx, mano[1] + 2, mano[2] + 1), (gx, mano[1] + 5, mano[2] + 2.5)], [0.8, 0.6], ESCARCHA[0])
            cono(m, (gx, mano[1] + 5, mano[2] + 2.5), (gx, mano[1] + 6.8, mano[2] + 3.2), 0.5, HIELO[0])
    with en_parte(m, "orbita"):                                                    # gira sobre sí misma, en la mano
        c = (-19, 40, 14)
        bola(m, *c, 2.2, 2.2, 2.2, lambda x, y, z: HIELO[0] if math.dist((x, y, z), c) < 1.2 else HIELO[1])
        for k in range(70):                                                        # espiral de copos
            a = k * 0.42
            r = 2.5 + k * 0.08
            m.put(c[0] + math.cos(a) * r, c[1] - 3 + k * 0.1, c[2] + math.sin(a) * r, HIELO[1] if k % 3 else PELO_N[0])

    # ---------------------------------------------------------------- cuello y cabeza de pantera, con melena de carámbanos
    with en_parte(m, "melena"):
        for k in range(24):
            a = math.radians(-150 + k * 300 / 23)                                   # alrededor de la cabeza, por detrás
            base = (math.sin(a) * 7.5, 50 + math.cos(a) * 1.5, -1 + math.cos(a) * 3)
            largo = 7 + h(k, 0, 0, 3) * 5
            _cristal(m, base, (base[0] * 1.9, base[1] - largo * 0.7, base[2] - largo * 0.8), 1.4)
    parte(m, "cabeza")
    tubo(m, [(0, 44, 1), (0, 49, 3)], [6.2, 5.8], _pelo)
    HY, HZ = 54, 5
    bola(m, 0, HY, HZ, 7.4, 6.8, 6.8, _pelo)
    bola(m, 0, HY - 2.4, HZ + 6, 4.2, 3.0, 3.2, PELO_N[0])                          # hocico ancho de felino
    bola(m, 0, HY - 0.6, HZ + 8.6, 1.5, 1.0, 0.8, (70, 64, 80))                     # nariz
    m.box(-1, HY - 2, HZ + 8.6, 2, 1, 1, MANCHA[1])
    tubo(m, [(0, HY - 4.8, HZ + 4), (0, HY - 5.6, HZ + 7.4)], [1.6, 1.1], (70, 20, 40))   # boca entreabierta
    for sx in (-1, 1):
        cono(m, (sx * 1.8, HY - 3.6, HZ + 8.2), (sx * 1.6, HY - 7.2, HZ + 8.6), 0.7, HIELO[0])   # colmillos de hielo
        cono(m, (sx * 1.8, HY - 6.6, HZ + 7.4), (sx * 1.7, HY - 4.8, HZ + 7.8), 0.55, (240, 240, 236))
        for b in range(3):                                                          # bigotes de escarcha
            for t in range(8):
                m.put(sx * (3.5 + t), HY - 2.4 + b * 0.9 - t * 0.12 * (b - 1), HZ + 8.2 - t * 0.3, HIELO[1])
    # máscara de guerra en la frente: placa con pico hacia el hocico y marcas violetas
    for z in range(HZ, HZ + 8):
        for x in range(-6, 7):
            t = (z - HZ) / 8.0
            if abs(x) > 6 - t * 4.5:
                continue
            y = HY + 5.2 - t * 3.6 - (x * x) / 16.0
            m.put(x, y, z, _acero(x, y, z, abs(x) >= 5 - t * 4.5, 14))
    for sx in (-1, 1):
        tubo(m, [(sx * 2.2, HY + 4.4, HZ + 6.6), (sx * 4.8, HY + 3.2, HZ + 4.4)], [0.45, 0.45], RUNA)
    with en_parte(m, "ojo"):
        for sx in (-1, 1):                                                          # ojos de hielo rasgados, con llama fría
            x = 2.4 if sx > 0 else -5.4
            m.box(x, HY + 0.8, HZ + 6.4, 3, 2, 1, HIELO[2])
            m.box(x + (1 if sx > 0 else 1), HY + 0.8, HZ + 6.9, 1, 2, 1, PELO_N[0])
            cono(m, (sx * 4.6, HY + 1.8, HZ + 6), (sx * 9.5, HY + 3.4, HZ - 1), 0.6, HIELO[1])   # estela de luz fría
    for sx in (-1, 1):                                                              # orejas redondas de pantera
        bola(m, sx * 5.0, HY + 6.0, HZ - 1, 2.0, 2.4, 1.2, _pelo)
        bola(m, sx * 5.0, HY + 6.0, HZ - 0.2, 1.1, 1.4, 0.5, MANCHA[1])
    # corona de cristales de hielo: un aro de plata con cristales que crecen hacia arriba y hacia atrás
    for k in range(28):
        a = math.tau * k / 28
        m.put(math.cos(a) * 6.6, HY + 4.2 + math.sin(a * 2) * 0.3, HZ - 0.5 + math.sin(a) * 5.6, PELO_N[0] if k % 2 else HIELO[1])
    for k, (ang, alto, atras, r) in enumerate(((0, 16, 4, 2.2), (-22, 13, 6, 1.8), (22, 13, 6, 1.8), (-44, 10, 8, 1.5),
                                               (44, 10, 8, 1.5), (-66, 7, 9, 1.2), (66, 7, 9, 1.2))):
        a = math.radians(ang)
        b = (math.sin(a) * 6.0, HY + 4.5, HZ + 1.5 + math.cos(a) * 3.5 - 3)
        _cristal(m, b, (b[0] * 1.6, b[1] + alto, b[2] - atras), r)
    _cristal(m, (0, HY + 5.5, HZ + 4), (0, HY + 9, HZ + 8), 1.2)                   # cristal central sobre la frente

    # ---------------------------------------------------------------- cristales que flotan y copos
    with en_parte(m, "flotantes"):
        for i in range(6):
            a = math.tau * i / 6 + 0.5
            c = (math.cos(a) * 26, 34 + math.sin(i * 1.7) * 10, math.sin(a) * 22)
            _cristal(m, (c[0], c[1] - 2.5, c[2]), (c[0], c[1] + 3.5, c[2]), 1.3)
            _cristal(m, (c[0], c[1] - 2.5, c[2]), (c[0], c[1] - 5.5, c[2]), 1.0)
    parte(m, "cuerpo")
    je.girar(m, 25)                                                                 # tres cuartos: la espada hacia el que mira
    return m


# ============================================================================= lista y láminas
# (id, nombre, zona, elemento para los efectos, función, habilidades, color de luz, color de fondo)
JEFES = [
    ("nevaris", "Nevaris, la Pantera Caballero de la Escarcha", "Cumbres Heladas", "agua",
     pantera_escarcha,
     ["Tajo glacial: un barrido del mandoble que congela el suelo en abanico",
      "Clava la espada: brotan pinchos de hielo en línea hasta el más lejano",
      "Ventisca: la mano izquierda suelta un remolino que te deja lento y te va congelando",
      "Corazón helado: con poca vida el pecho estalla y todo el campo se vuelve escarcha"],
     (120, 210, 255), (6, 12, 30)),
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
    # nubarrones arriba y nevada: la zona del jefe es un pico con ventisca permanente
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    rnd = random.Random(4)
    for _ in range(40):
        x, y, r = rnd.uniform(-100, W + 100), rnd.uniform(-60, 220), rnd.uniform(80, 200)
        d.ellipse((x - r, y - r * 0.45, x + r, y + r * 0.45), fill=(14, 16, 30, 120))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(24)))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(520):                                          # nevada
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1.5, 2, 2.5, 3.5))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 245, 255, rnd.randint(60, 200)))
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
    je._efectos(img, "Agua", luz, (60, 140, 1100, suelo), (560, suelo - jefe.height * 0.62), 7)
    je._particulas(img, (190, 230, 255), 60, 9, (80, 120, 1040, suelo))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = jefe.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    tinte = Image.new("RGBA", jefe.size, (150, 220, 255, 0))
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
    d.text((62, 120), ("JEFE DEL MAPA  ·  " + zona + "  ·  HIELO").upper(), font=f_e, fill=luz)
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
