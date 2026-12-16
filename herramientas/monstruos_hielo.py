"""Monstruos de la zona de hielo (Cumbres Heladas): SOLO DISEÑO para aprobar, todavía no van al juego.

Seis criaturas originales de Feral Wars, todas animales del frío, en el estilo vóxel de los monstruos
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

bola, tubo, cono, curva, h = je.bola, je.tubo, je.cono, je.curva, je.h
HIELO = [(250, 255, 255), (206, 246, 255), (134, 220, 252), (76, 170, 236), (40, 110, 200)]
NIEVE = [(250, 252, 255), (232, 238, 248), (212, 222, 238)]
NEGRO, BLANCO = (24, 22, 30), (255, 255, 255)


def nuevo():
    je.ESC = 1.0
    return je.ModeloEscalado()


def ojo(m, x, y, z, col=NEGRO, brillo=True, alto=2):
    m.box(x, y, z, 2, alto, 1, col)
    if brillo:
        m.put(x, y + alto - 1, z + 0.1, BLANCO)


def cristal(m, base, punta, r):
    def f(x, y, z):
        d = math.dist((x, y, z), punta)
        return HIELO[0] if d < r * 0.9 else (HIELO[1] if d < r * 2.2 else HIELO[2] if h(x, y, z, 5) > 0.35 else HIELO[3])
    cono(m, base, punta, r, f, r1=0.4)


# ============================================================================= 1. Picofrío (pingüino patinador)
# Un pingüino panzón que se tira de guata y patina hacia ti. Lleva una costra de hielo como casco con un pico de
# carámbano, y la panza es una bola de nieve compacta. Débil, viene en grupos.
def picofrio():
    m = nuevo()
    AZ = [(46, 62, 100), (36, 50, 84), (58, 76, 120)]
    plumas = lambda x, y, z: AZ[int(h(x, y, z) * 2.99)]
    bola(m, 0, 9, 0, 6.5, 8, 6, plumas)
    bola(m, 0, 8, 2.2, 5, 6.5, 4.2, lambda x, y, z: NIEVE[int(h(x, y, z) * 2.99)])        # panza
    bola(m, 0, 18, 1, 5, 4.6, 4.6, plumas)                                                   # cabeza
    for k in range(5):                                                                       # costra de hielo en la cabeza
        a = math.radians(-60 + k * 30)
        cristal(m, (math.sin(a) * 3, 21, -1 + math.cos(a)), (math.sin(a) * 4.5, 25 + (2 - abs(k - 2)), -3), 1.2)
    cono(m, (0, 17.5, 5), (0, 16.6, 9), 1.4, lambda x, y, z: HIELO[0] if z > 7.8 else (250, 180, 60))   # pico con punta de hielo
    for sx in (-1, 1):
        ojo(m, sx * 2.2 - (1 if sx > 0 else 0) - 0.5, 18.5, 5.0)
        m.put(sx * 2.5 - 0.5, 21, 4.6, NEGRO)                                                # ceja enojada
        tubo(m, [(sx * 6, 12, 0), (sx * 8.5, 6, 1), (sx * 9, 3, 3)], [1.6, 1.3, 1.0], plumas)  # aletas
        bola(m, sx * 2.6, 0.8, 2.5, 2, 0.8, 3, (240, 160, 50))                               # patas
    bola(m, 0, 4, -5.5, 2.5, 1.4, 2, AZ[1])                                                  # colita
    for k in range(10):                                                                      # rayitas de patinar
        m.put(-3 + (k % 5) * 1.5, 0, -6 - (k // 5) * 2, HIELO[1])
    return m


# ============================================================================= 2. Zorrina de Escarcha (zorro de la ventisca)
# Zorra ártica rápida y esquiva. La cola es una nube de nieve en polvo que deja una estela, y en el lomo le crecen
# escamas de escarcha. Ataca y se esconde en la ventisca.
def zorrina():
    m = nuevo()
    pelo = lambda x, y, z: NIEVE[int(h(x, y, z) * 2.99)]
    bola(m, 0, 11, 0, 4.6, 4.4, 9, pelo)
    for sx, zz, ad in ((-1, 6, 2), (1, 6, -1), (-1, -6, -1), (1, -6, 2)):                    # patas en carrera
        tubo(m, [(sx * 3, 9, zz), (sx * 3.2, 4, zz + ad), (sx * 3.2, 1, zz + ad * 1.4)], [1.7, 1.3, 1.2], pelo)
        bola(m, sx * 3.2, 0.8, zz + ad * 1.4 + 1, 1.6, 0.8, 2, (190, 206, 226))
    for z in range(-7, 7, 2):                                                                # escamas de escarcha en el lomo
        cristal(m, (0, 14.5, z), (0, 17.5 - abs(z) * 0.15, z - 2), 1.0)
    tubo(m, [(0, 13, 7), (0, 16, 10)], [3.4, 3.2], pelo)
    bola(m, 0, 17, 12, 4, 3.6, 3.8, pelo)
    cono(m, (0, 16, 14), (0, 15, 19), 2.0, pelo)                                             # hocico fino
    bola(m, 0, 15.4, 19, 0.9, 0.8, 0.6, NEGRO)
    for sx in (-1, 1):
        ojo(m, sx * 2.2 - (1 if sx > 0 else 0) - 0.5, 17.5, 15.4, HIELO[3])
        cono(m, (sx * 2.4, 20, 11.5), (sx * 3.4, 25, 10), 1.6, lambda x, y, z: HIELO[1] if y > 23 else NIEVE[1])   # orejas con punta helada
    with je.en_parte(m, "cola"):
        pts = curva((0, 12, -9), (0, 18, -16), (0, 24, -13), 10)                             # cola de nieve en polvo, alta
        for i, p in enumerate(pts):
            r = 2.4 + i * 0.25
            bola(m, *p, r, r, r, lambda x, y, z: NIEVE[0] if h(x, y, z) > 0.3 else HIELO[1])
        rnd = random.Random(3)
        for _ in range(40):                                                                  # estela de copos
            p = pts[rnd.randint(4, 10)]
            m.put(p[0] + rnd.uniform(-6, 6), p[1] + rnd.uniform(-5, 5), p[2] - rnd.uniform(2, 9), HIELO[1] if rnd.random() < 0.5 else BLANCO)
    return m


# ============================================================================= 3. Colmorsa (morsa de colmillos de hielo)
# Morsa gorda y pesada, el tanque de la zona. Sus colmillos son dos carámbanos enormes y en la espalda carga un
# bloque de iceberg que la protege. Lenta, pero golpea fuerte con los colmillos y hace temblar el hielo.
def colmorsa():
    m = nuevo()
    PIEL = [(150, 110, 96), (128, 92, 80), (170, 128, 110)]
    piel = lambda x, y, z: PIEL[int(h(x, y, z) * 2.99)]
    bola(m, 0, 9, -2, 11, 9, 13, piel)
    bola(m, 0, 13, 9, 8.5, 8, 6.5, piel)                                                     # cabeza grande
    bola(m, 0, 10, 14, 6.4, 4, 3.6, (186, 150, 130))                                         # morro
    for sx in (-1, 1):
        for k in range(4):
            m.put(sx * (2 + k), 10 + (k % 2), 17.4, (80, 60, 52))                           # bigotes gruesos
        ojo(m, sx * 3.5 - (1 if sx > 0 else 0) - 0.5, 15.5, 14.6, NEGRO)
        cristal(m, (sx * 2.6, 8, 15), (sx * 3.6, -3, 19), 1.6)                               # colmillos de carámbano
        tubo(m, [(sx * 9, 5, 6), (sx * 13, 1, 9)], [2.6, 1.8], piel)                         # aletas delanteras
    tubo(m, [(0, 4, -14), (0, 2, -20)], [4, 2], piel)
    for sx in (-1, 1):
        cono(m, (sx * 1, 2, -20), (sx * 6, 1, -23), 1.8, piel)                               # aletas de atrás
    # iceberg en la espalda (su escudo)
    for k in range(7):
        a = math.tau * k / 7
        b = (math.cos(a) * 5, 16, -3 + math.sin(a) * 6)
        cristal(m, b, (b[0] * 1.2, 24 + h(k, 0, 0) * 6, b[2] * 1.1), 2.6)
    cristal(m, (0, 16, -3), (0, 30, -4), 3.4)
    return m


# ============================================================================= 4. Yetín (mono de las nieves)
# Mono de pelo largo, de pie y con los brazos muy largos. Tiene las manos metidas en dos bloques de hielo que usa
# como mazos, y la cara azul con los ojos chicos y furiosos. Grita y aplasta.
def yetin():
    m = nuevo()
    PELO = [(226, 232, 244), (204, 214, 232), (184, 196, 220)]
    pelo = lambda x, y, z: PELO[int(h(x, y, z) * 2.99)]
    CARA = (110, 150, 200)
    for sx in (-1, 1):                                                                       # piernas cortas y anchas
        tubo(m, [(sx * 3.5, 10, 0), (sx * 4, 3, 1), (sx * 4, 1, 2)], [3, 2.6, 2.6], pelo)
        bola(m, sx * 4, 0.8, 3, 2.6, 1, 3.4, CARA)
    bola(m, 0, 17, 0, 8, 9, 6.5, pelo)                                                       # torso peludo
    for y in range(9, 24):                                                                   # mechones que cuelgan
        for x in range(-8, 9, 2):
            if h(x, y, 0, 2) > 0.7:
                m.put(x, y - 1, 6.4 - abs(x) * 0.2, PELO[2])
    bola(m, 0, 27, 2, 5.4, 5, 5, pelo)
    bola(m, 0, 26, 6, 3.8, 3.2, 1.6, CARA)                                                   # cara azul
    for sx in (-1, 1):
        m.box(sx * 1.8 - (1 if sx > 0 else 0) - 0.5, 27, 7.4, 2, 1, 1, HIELO[0])            # ojitos furiosos
        m.put(sx * 2.4 - 0.5, 28.4, 7.4, (60, 80, 120))
        cono(m, (sx * 4, 30, 1), (sx * 7, 33, -1), 1.3, PELO[2])                             # pelo de punta
        tubo(m, [(sx * 8, 23, 0), (sx * 12, 16, 3), (sx * 12.5, 8, 5)], [2.8, 2.4, 2.2], pelo)   # brazos largos
        bola(m, sx * 12.5, 5, 6, 3.8, 3.8, 3.8, lambda x, y, z: HIELO[1] if h(x, y, z) > 0.45 else HIELO[2])   # puño de hielo
        for k in range(3):
            cristal(m, (sx * 12.5, 5, 6), (sx * (14 + k), 3 + k * 2.5, 10 - k), 1.0)
    m.box(-1.5, 24, 7.4, 3, 1, 1, (40, 30, 50))                                              # boca gritando
    m.box(-1, 23, 7.4, 2, 1, 1, BLANCO)
    return m


# ============================================================================= 5. Polilla Cristal (mariposa nocturna de hielo)
# Polilla grande y peluda, blanca, con alas de cristal escarchado que tienen dibujos de copo. Vuela despacio y suelta
# un polvo de escarcha que adormece. Ataca desde lejos.
def polilla_cristal():
    m = nuevo()
    PELO = [(240, 238, 246), (220, 216, 232), (200, 194, 220)]
    pelo = lambda x, y, z: PELO[int(h(x, y, z) * 2.99)]
    tubo(m, [(0, 16, -6), (0, 17, 0), (0, 18, 4)], [2.6, 3.2, 3.0], pelo)
    bola(m, 0, 19, 7, 3, 3, 2.8, pelo)
    for sx in (-1, 1):
        bola(m, sx * 1.6, 19.5, 9, 1.4, 1.6, 1, HIELO[2])                                   # ojos compuestos
        m.put(sx * 1.6, 20.5, 9.8, BLANCO)
        tubo(m, [(sx * 1, 21.5, 8), (sx * 3, 26, 9), (sx * 5, 28, 7)], [0.5, 0.4, 0.3], PELO[2])   # antenas plumosas
        for k in range(5):
            m.put(sx * (2 + k * 0.6), 26 + k * 0.4, 8.6 - k * 0.3, PELO[1])
    with je.en_parte(m, "ala_i"):
        pass
    for sx in (-1, 1):
        with je.en_parte(m, "ala_d" if sx > 0 else "ala_i"):
            for (cx, cy, rx, ry) in ((9, 22, 9, 8), (7, 11, 6, 5)):                           # ala de arriba y de abajo
                for x in range(0, int(rx * 2) + 1):
                    for y in range(-int(ry), int(ry) + 1):
                        dx, dy = (x - rx) / rx, y / ry
                        if dx * dx + dy * dy > 1:
                            continue
                        px, py = sx * (cx - rx + x + 1.5), cy + y
                        borde = dx * dx + dy * dy > 0.8
                        copo = (abs(dx) < 0.08 or abs(dy) < 0.08 or abs(abs(dx) - abs(dy)) < 0.08) and dx * dx + dy * dy < 0.35
                        col = HIELO[0] if copo else (HIELO[3] if borde else (HIELO[1] if h(px, py, 0) > 0.4 else HIELO[2]))
                        m.put(px, py, 0, col)
    rnd = random.Random(8)
    for _ in range(36):                                                                      # polvo de escarcha cayendo
        m.put(rnd.uniform(-12, 12), rnd.uniform(0, 12), rnd.uniform(-3, 5), BLANCO if rnd.random() < 0.5 else HIELO[1])
    return m


# ============================================================================= 6. Lobo Carámbano (el cazador de la manada)
# Lobo flaco y gris azulado, de los que cazan en manada. Por el lomo y la cola le salen carámbanos afilados como una
# cresta, y respira niebla helada. El más peligroso de los comunes: muerde y deja congelado.
def lobo_carambano():
    m = nuevo()
    PELO = [(130, 146, 170), (108, 124, 150), (156, 172, 196)]
    pelo = lambda x, y, z: PELO[int(h(x, y, z) * 2.99)]
    bola(m, 0, 13, 0, 5, 5, 10, pelo)
    bola(m, 0, 12, 4, 5.4, 5.6, 5, lambda x, y, z: NIEVE[1] if y < 11 and z > 5 else pelo(x, y, z))   # pecho claro
    for sx, zz in ((-1, 6), (1, 6), (-1, -7), (1, -7)):
        tubo(m, [(sx * 3, 11, zz), (sx * 3.2, 5, zz + 1), (sx * 3.2, 1, zz + 1.5)], [2, 1.5, 1.4], pelo)
        bola(m, sx * 3.2, 0.8, zz + 2.6, 1.8, 0.8, 2.2, PELO[1])
    for z in range(-9, 8, 2):                                                                # cresta de carámbanos
        cristal(m, (0, 17, z), (0, 21.5 - abs(z) * 0.12, z - 2.5), 1.3)
    tubo(m, [(0, 15, 8), (0, 18, 12)], [3.6, 3.4], pelo)
    bola(m, 0, 19, 13, 4.2, 3.8, 4, pelo)
    tubo(m, [(0, 18, 15), (0, 17, 20)], [2.4, 1.8], pelo)                                    # hocico
    bola(m, 0, 17.4, 20.2, 1, 0.8, 0.6, NEGRO)
    m.box(-1.5, 15.6, 19.2, 3, 1, 1, (70, 24, 40))                                           # boca entreabierta
    for sx in (-1, 1):
        m.put(sx * 1.2 - 0.5, 15.4, 19.9, HIELO[0])                                          # colmillos de hielo
        ojo(m, sx * 2.3 - (1 if sx > 0 else 0) - 0.5, 19.8, 16.6, HIELO[2], alto=1)
        m.put(sx * 2.6 - 0.5, 21, 16.4, PELO[1])
        cono(m, (sx * 2.4, 22, 12), (sx * 3, 26.5, 11), 1.5, pelo)                           # orejas
    with je.en_parte(m, "cola"):
        tubo(m, [(0, 14, -10), (0, 12, -15), (0, 9, -19)], [2, 1.8, 1.4], pelo)
        for k in range(3):
            cristal(m, (0, 13 - k * 2, -12 - k * 3), (0, 16 - k * 2, -15 - k * 3), 1.0)
    for k in range(14):                                                                      # aliento de niebla helada
        m.put(rnd_x := (k % 5) - 2, 16 + (k % 3), 22 + k * 0.5, NIEVE[0] if k % 2 else HIELO[1])
    return m


MONSTRUOS = [
    ("Picofrío", "pingüino patinador · débil, viene en grupo", "Se tira de guata y patina hacia ti", picofrio),
    ("Zorrina de Escarcha", "zorra de la ventisca · rápida", "Muerde y se esconde en la nieve en polvo", zorrina),
    ("Yetín", "mono de las nieves · fuerte", "Aplasta con sus puños de hielo", yetin),
    ("Polilla Cristal", "polilla de hielo · ataca de lejos", "Su polvo de escarcha da sueño", polilla_cristal),
    ("Lobo Carámbano", "lobo de manada · peligroso", "Su mordida te deja congelado", lobo_carambano),
    ("Colmorsa", "morsa con iceberg · tanque", "Lenta; sus colmillos hacen temblar el hielo", colmorsa),
]


def main():
    carpeta = os.path.join(RAIZ, "referencias", "monstruos")
    os.makedirs(carpeta, exist_ok=True)
    f_t = je._fuente("cardo/Cardo-Bold.ttf", 52)
    f_e = je._fuente("montserrat/Montserrat[wght].ttf", 20)
    f_n = je._fuente("cardo/Cardo-Bold.ttf", 34)
    f_c = je._fuente("crimsontext/CrimsonText-Italic.ttf", 23)
    ref = je.vx.render(je.md.maine_coon(), seed=3)
    CW, CH, COLS = 620, 560, 3
    W, H = CW * COLS, 170 + CH * 2
    img = je._fondo(W, H, (120, 210, 255), (6, 12, 30))
    rnd = random.Random(2)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(700):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1.5, 2, 2.5, 3))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 245, 255, rnd.randint(50, 170)))
    img.alpha_composite(capa)
    d = ImageDraw.Draw(img)
    d.text((W // 2, 62), "Monstruos de las Cumbres Heladas", font=f_t, fill=(220, 240, 255), anchor="mm")
    d.text((W // 2, 116), "6 CRIATURAS ORIGINALES  ·  DISEÑO PARA APROBAR",
           font=f_e, fill=(130, 210, 255), anchor="mm")
    esc = 1.0
    figs = []
    for nombre, tipo, hace, fn in MONSTRUOS:
        m = fn()
        je.girar(m, 30)
        figs.append(je.vx.render(m, seed=3))
    esc = min(1.0, min(min((CW - 160) / f.width, (CH - 190) / f.height) for f in figs), (CH - 190) / ref.height)
    for i, ((nombre, tipo, hace, _), fig) in enumerate(zip(MONSTRUOS, figs)):
        cx, cy = (i % COLS) * CW, 160 + (i // COLS) * CH
        suelo = cy + CH - 140
        f2 = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
        som = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(som).ellipse((cx + CW / 2 - f2.width * 0.5, suelo - 16, cx + CW / 2 + f2.width * 0.5, suelo + 16), fill=(0, 0, 0, 110))
        img.alpha_composite(som.filter(ImageFilter.GaussianBlur(8)))
        pos = (int(cx + CW / 2 - f2.width / 2), suelo - f2.height)
        img.alpha_composite(f2, pos)
        img.alpha_composite(je._brillo(f2, W, H, pos))
        d = ImageDraw.Draw(img)
        d.text((cx + CW / 2, suelo + 36), nombre, font=f_n, fill=(232, 244, 255), anchor="mm")
        d.text((cx + CW / 2, suelo + 72), tipo, font=f_e, fill=(130, 210, 255), anchor="mm")
        d.text((cx + CW / 2, suelo + 104), hace, font=f_c, fill=(220, 224, 232), anchor="mm")
    # una sola referencia de tamaño, arriba a la izquierda, a la misma escala que los monstruos
    k = min(1.0, 130 / (ref.height * esc))
    r2 = ref.resize((max(1, int(ref.width * esc * k)), max(1, int(ref.height * esc * k))), Image.LANCZOS)
    img.alpha_composite(r2, (40, 18))
    d.text((40 + r2.width + 14, 18 + r2.height - 30), "Maine Coon (a escala %d%%)" % round(k * 100), font=f_c, fill=(200, 210, 225))
    img.convert("RGB").save(os.path.join(carpeta, "hielo_diseno.png"))
    print("ok hielo_diseno", img.size)


if __name__ == "__main__":
    main()
