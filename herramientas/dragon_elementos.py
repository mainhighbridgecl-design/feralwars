"""Dragones de cada elemento a partir del Dragón del Trueno (Dragon_Trueno_Vivo.glb): el MISMO modelo (79 piezas,
40 animaciones), con los cambios justos para cada elemento:

  - colores de la armadura (tabla de colores por vértice),
  - materiales que brillan (ojos, vetas, aliento, estallidos, aros),
  - la forma de las descargas en zigzag: luz e hielo = haces rectos; fuego = lenguas onduladas; oscuridad =
    zarcillos curvos; tierra = grietas quebradas (se quedan en zigzag),
  - los dos rayos (emblema del pecho y punta de la cola) cambian por el emblema del elemento: luz = destello de
    cuatro puntas; fuego = llama y antorcha; oscuridad = ojo del abismo con espinas y guadaña; hielo = copo de
    nieve y racimo de cristales; tierra = gema en piedra y maza de roca con cristales.

Uso: python3 herramientas/dragon_elementos.py <Dragon_Trueno_Vivo.glb> <carpeta_salida> [fuego oscuridad hielo tierra luz]
     -> <carpeta_salida>/Dragon_<Elemento>_Vivo.glb
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bloques_3d import Modelo, _lin
import dragon_luz as dl
import alientos

# ---------------------------------------------------------------------------- grupos de descargas del dragón
GRUPOS = {
    "aliento": ["Relampago0", "Relampago1", "Relampago2"],
    "estallido": ["Estallido0", "Estallido1"],
    "remolino": ["Vortice0", "Vortice1", "Vortice2", "Orbita0", "Orbita1"],
    "chispas": ["Chispa0", "Chispa1", "Chispa2"],
    "cuerpo": ["Mandibula_viva", "Astas0", "Astas1", "Garras_D", "Garras_I", "Ala_ion_D", "Ala_ion_I", "Latigo",
               "LabioD", "LabioI", "MascaraD", "MascaraI", "SienD", "SienI", "PechoD", "PechoI", "CrinD", "CrinI",
               "HombroD", "HombroI", "TendonDelanteraD", "TendonDelanteraI", "TendonTraseraD", "TendonTraseraI",
               "Caudal0", "Caudal3", "Caudal6"],
}
AMARILLO, NARANJA = (255, 221, 50), (255, 181, 20)          # colores de los rayos en el Trueno


# ---------------------------------------------------------------------------- emblemas
def _marco(c, eu, ev):
    c, eu, ev = np.array(c, float), np.array(eu, float), np.array(ev, float)
    en = np.cross(eu, ev)
    en /= np.linalg.norm(en)
    return c, eu, ev, en


def _rombo(m, P, a, b, z0, z1, col, mat="Armadura"):
    """Prisma de base rombo (ancho 2a, alto 2b) entre las capas z0 y z1 del marco P(u, v, w)."""
    E = [P(-a, 0, z0), P(0, b, z0), P(a, 0, z0), P(0, -b, z0), P(-a, 0, z1), P(0, b, z1), P(a, 0, z1), P(0, -b, z1)]
    m._caras(E, col, mat)


def llama(m, c, eu, ev, alto, ancho, grueso, lenguas=3):
    """Llama de bloques: lenguas que suben y se curvan hacia adentro, con el corazón amarillo encendido."""
    c, eu, ev, en = _marco(c, eu, ev)
    P = lambda u, v, w=0.0: c + eu * u + ev * v + en * w
    ROJO, NAR, AMA, BRASA = (214, 46, 16), (255, 112, 20), (255, 196, 54), (120, 20, 8)
    base = -alto * 0.45
    lados = [(-1, 0.42, 0.78), (1, 0.42, 0.78)]
    if lenguas >= 5:
        lados += [(-1, 0.8, 0.5), (1, 0.8, 0.5)]
    for s, sep, largo in lados:
        pts = [P(s * ancho * sep * 0.4, base + alto * 0.04), P(s * ancho * sep * 0.95, base + alto * 0.3 * largo),
               P(s * ancho * sep * 0.85, base + alto * 0.62 * largo), P(s * ancho * sep * 0.42, base + alto * largo)]
        m.cuerno(pts, ancho * (0.36 if sep < 0.6 else 0.26), grueso * 0.9, [BRASA, ROJO, NAR], arriba=en)
    pts = [P(0, base), P(ancho * 0.12, base + alto * 0.35), P(-ancho * 0.1, base + alto * 0.7), P(ancho * 0.04, alto * 0.55)]
    m.cuerno(pts, ancho * 0.52, grueso, [ROJO, NAR, NAR], arriba=en)
    pts = [P(0, base + alto * 0.05, grueso * 0.45), P(ancho * 0.07, base + alto * 0.3, grueso * 0.45),
           P(-ancho * 0.05, base + alto * 0.52, grueso * 0.45), P(0, base + alto * 0.7, grueso * 0.45)]
    m.cuerno(pts, ancho * 0.3, grueso * 0.6, [AMA, AMA, AMA], arriba=en)
    m.viga(P(0, base + alto * 0.08, grueso * 0.8), P(0, base + alto * 0.46, grueso * 0.8), ancho * 0.16, grueso * 0.4,
           (255, 240, 180), punta=0.0, arriba=en, mat="Destello")


def ojo_abismo(m, c, eu, ev, alto, ancho, grueso):
    """Ojo del abismo: almendra negra con borde de hueso, la pupila rasgada roja que brilla y espinas alrededor."""
    c, eu, ev, en = _marco(c, eu, ev)
    P = lambda u, v, w=0.0: c + eu * u + ev * v + en * w
    HUESO, NEGRO, VIOLETA = (226, 218, 206), (16, 8, 22), (58, 22, 72)
    W, H = alto * 0.5, alto * 0.24
    _rombo(m, P, W * 1.16, H * 1.36, -grueso * 0.5, grueso * 0.5, HUESO)
    _rombo(m, P, W, H, grueso * 0.2, grueso * 0.75, NEGRO)
    _rombo(m, P, W * 0.55, H * 0.8, grueso * 0.45, grueso * 0.95, VIOLETA)
    _rombo(m, P, W * 0.1, H * 0.92, grueso * 0.7, grueso * 1.2, (255, 60, 60), "Destello")
    for k, ang in enumerate((90, 270, 30, 150, 210, 330)):
        a = math.radians(ang)
        d = eu * math.cos(a) + ev * math.sin(a)
        b0 = P(math.cos(a) * W * 0.85, math.sin(a) * H * 1.15)
        L = alto * (0.42 if k < 2 else 0.3)
        m.viga(b0, b0 + d * L, alto * 0.14, grueso * 0.8, HUESO, punta=0.0, arriba=en)


def guadana(m, c, eu, ev, alto, ancho, grueso):
    """Guadaña en la punta de la cola: mango corto negro y una hoja grande y curva de hueso con el filo rojo."""
    c, eu, ev, en = _marco(c, eu, ev)
    P = lambda u, v, w=0.0: c + eu * u + ev * v + en * w
    HUESO, HUESO_S, NEGRO = (226, 218, 206), (186, 176, 166), (20, 10, 26)
    m.viga(P(0, -alto * 0.2), P(0, alto * 0.22), ancho * 0.26, grueso * 1.3, NEGRO, punta=0.85, arriba=en)
    m.viga(P(0, alto * 0.18), P(0, alto * 0.3), ancho * 0.34, grueso * 1.5, (90, 20, 30), arriba=en)
    hoja = [P(0, alto * 0.24), P(ancho * 0.12, alto * 0.5), P(ancho * 0.55, alto * 0.7), P(ancho * 1.1, alto * 0.7),
            P(ancho * 1.55, alto * 0.5), P(ancho * 1.8, alto * 0.18)]
    m.cuerno(hoja, alto * 0.5, grueso, [HUESO_S, HUESO, HUESO, HUESO, HUESO], arriba=en)
    filo = [P(ancho * 0.1, alto * 0.38, grueso * 0.4), P(ancho * 0.52, alto * 0.56, grueso * 0.4),
            P(ancho * 1.05, alto * 0.55, grueso * 0.4), P(ancho * 1.47, alto * 0.38, grueso * 0.4),
            P(ancho * 1.7, alto * 0.17, grueso * 0.4)]
    m.cuerno(filo, alto * 0.13, grueso * 0.5, (255, 60, 60), arriba=en, mat="Destello")
    for k, (u, v) in enumerate(((-0.1, 0.32), (0.1, 0.62))):              # espinas del lomo de la hoja
        m.viga(P(ancho * u, alto * v), P(ancho * (u - 0.35), alto * (v + 0.22)), alto * 0.12, grueso * 0.8, HUESO,
               punta=0.0, arriba=en)


def copo(m, c, eu, ev, alto, ancho, grueso):
    """Copo de nieve: seis brazos con ramas en punta y el centro de hielo que brilla."""
    c, eu, ev, en = _marco(c, eu, ev)
    R = alto * 0.52
    BLANCO, HIELO, AZUL = (236, 252, 255), (176, 226, 250), (110, 180, 230)
    for k in range(3):
        a = math.radians(30 + k * 60)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c - d * R * 0.24, c + d * R * 0.24, R * 0.27, grueso * 1.1, AZUL, arriba=en)
    for k in range(6):
        a = math.radians(90 + k * 60)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c + d * R * 0.15, c + d * R, R * 0.17, grueso * 0.8, BLANCO, punta=0.0, arriba=en)
        for s in (-1, 1):
            b = math.radians(90 + k * 60 + s * 55)
            bd = eu * math.cos(b) + ev * math.sin(b)
            for t, L in ((0.42, 0.3), (0.7, 0.2)):
                m.viga(c + d * R * t, c + d * R * t + bd * R * L, R * 0.1, grueso * 0.7, HIELO, punta=0.0, arriba=en)
    for k in range(3):
        a = math.radians(30 + k * 60)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c - d * R * 0.13 + en * grueso * 0.6, c + d * R * 0.13 + en * grueso * 0.6, R * 0.15, grueso * 0.5,
               (220, 248, 255), arriba=en, mat="Destello")


def cristales(m, c, eu, ev, alto, ancho, grueso):
    """Racimo de cristales de hielo en la punta de la cola."""
    c, eu, ev, en = _marco(c, eu, ev)
    base = c - ev * alto * 0.12
    cols = [(236, 252, 255), (176, 226, 250), (206, 240, 255), (140, 206, 240), (226, 248, 255)]
    lista = [(0, 0, 1.0, 0.34), (-28, 14, 0.64, 0.26), (30, -10, 0.7, 0.27), (-58, -16, 0.42, 0.2), (60, 16, 0.46, 0.21)]
    for k, (ang, incl, L, w) in enumerate(lista):
        a, b = math.radians(ang), math.radians(incl)
        d = ev * math.cos(a) * math.cos(b) + eu * math.sin(a) * math.cos(b) + en * math.sin(b)
        L *= alto
        w *= ancho
        medio = base + d * L * 0.72
        m.viga(base, medio, w, w, cols[k], punta=0.92, arriba=en)
        m.viga(medio, base + d * L, w * 0.92, w * 0.92, cols[(k + 1) % 5], punta=0.0, arriba=en)
    m.viga(base - ev * alto * 0.05 + en * grueso * 0.2, base + ev * alto * 0.4 + en * grueso * 0.2, ancho * 0.12,
           ancho * 0.12, (220, 248, 255), punta=0.0, arriba=en, mat="Destello")


def gema_tierra(m, c, eu, ev, alto, ancho, grueso):
    """Gema de jade engastada en piedra, con cuatro púas de roca."""
    c, eu, ev, en = _marco(c, eu, ev)
    R = alto * 0.42
    PIEDRA, PIEDRA_S, PIEDRA_C, JADE, JADE_C = (150, 140, 118), (118, 108, 90), (190, 180, 156), (46, 150, 88), (96, 210, 130)
    for k, col in enumerate((PIEDRA_S, PIEDRA)):
        a = math.radians(k * 45)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c - d * R * 0.75, c + d * R * 0.75, R * 1.5, grueso, col, arriba=en)
    for k in range(4):
        a = math.radians(45 + k * 90)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c + d * R * 0.85, c + d * R * 1.55, R * 0.4, grueso * 0.9, PIEDRA_C, punta=0.0, arriba=en)
    for k in range(3):
        a = math.radians(90 + k * 60)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c - d * R * 0.42 + en * grueso * 0.5, c + d * R * 0.42 + en * grueso * 0.5, R * 0.5, grueso * 0.8, JADE, arriba=en)
    for k in range(3):
        a = math.radians(90 + k * 60)
        d = eu * math.cos(a) + ev * math.sin(a)
        m.viga(c - d * R * 0.2 + en * grueso, c + d * R * 0.2 + en * grueso, R * 0.24, grueso * 0.5, JADE_C, arriba=en,
               mat="Destello")


def maza_roca(m, c, eu, ev, alto, ancho, grueso):
    """Maza de roca en la punta de la cola, con cristales de jade que brillan."""
    c, eu, ev, en = _marco(c, eu, ev)
    rnd = random.Random(7)
    ROCAS = [(150, 140, 118), (118, 108, 90), (176, 166, 142), (96, 70, 44)]
    centro = c + ev * alto * 0.22
    for k in range(7):
        d = np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)])
        d /= np.linalg.norm(d)
        p = centro + (eu * rnd.uniform(-0.3, 0.3) * ancho + ev * rnd.uniform(-0.25, 0.3) * alto
                      + en * rnd.uniform(-0.2, 0.2) * ancho)
        s = rnd.uniform(0.22, 0.34) * ancho
        arriba = np.array([rnd.uniform(-1, 1), 1.0, rnd.uniform(-1, 1)])
        m.viga(p - d * s, p + d * s, s * 1.5, s * 1.3, ROCAS[k % 4], punta=rnd.uniform(0.6, 0.9), arriba=arriba)
    for k, (ang, L) in enumerate(((0, 0.75), (-40, 0.55), (42, 0.6), (-80, 0.4), (85, 0.42))):
        a = math.radians(ang)
        d = ev * math.cos(a) + eu * math.sin(a) + en * (0.25 if k % 2 else -0.2)
        d /= np.linalg.norm(d)
        b = centro + d * ancho * 0.35
        w = ancho * (0.26 if k == 0 else 0.2)
        medio = b + d * L * alto * 0.6
        m.viga(b, medio, w, w, (46, 150, 88), punta=0.9, arriba=en)
        m.viga(medio, b + d * L * alto, w * 0.9, w * 0.9, (96, 210, 130), punta=0.0, arriba=en)
        m.viga(b + d * ancho * 0.05, medio, w * 0.35, w * 0.35, (150, 255, 170), punta=0.5, arriba=en, mat="Destello")


def destello_luz(m, c, eu, ev, alto, ancho, grueso, cola=False):
    if cola:
        dl.destello(m, c, eu, ev, arriba=alto * 0.72, abajo=alto * 0.55, lado=ancho * 0.55, diag=ancho * 0.3,
                    grueso=grueso, bisel=0.03)
    else:
        dl.destello(m, c, eu, ev, arriba=alto * 0.56, abajo=alto * 0.5, lado=alto * 0.36, diag=alto * 0.2,
                    grueso=grueso, bisel=0.03)


# ---------------------------------------------------------------------------- los elementos
ELEMENTOS = {
    "fuego": {
        "nodo": "Dragon_de_Fuego", "archivo": "Dragon_Fuego_Vivo.glb", "carpeta": "Fuego",
        "paleta": {
            (255, 255, 255): (255, 232, 200),   # dientes: hueso
            (246, 250, 255): (96, 78, 72),      # placas: obsidiana
            (228, 235, 255): (78, 62, 58),
            (170, 187, 223): (58, 44, 42),
            (100, 127, 169): (128, 62, 40),
            (53, 93, 198): (220, 66, 24),
            (33, 66, 162): (184, 32, 18),       # cuerpo: carmesí
            (16, 36, 98): (112, 16, 10),
            (7, 20, 57): (40, 8, 6),
            (0, 154, 202): (255, 150, 34),      # alas: fuego
            (0, 122, 170): (228, 66, 16),
            (255, 221, 50): (66, 52, 50),       # garras y cuernos: obsidiana
            (255, 181, 20): (255, 120, 20),     # sus puntas: brasa
        },
        "luces": {"Tormenta": ((255, 120, 30), 2.8), "Iris": ((255, 204, 64), 4.5), "Plasma": ((255, 176, 72), 6.5),
                  "Corona": ((255, 84, 20), 3.8), "Iones": ((255, 40, 24), 3.2), "Voltaje": ((255, 150, 40), 5.0)},
        "cielo": ((255, 120, 32), (255, 90, 20), 0.55),
        "destello": ((255, 214, 110), 5.0),
        "suave": {"aliento": 10, "estallido": 10, "remolino": 4, "chispas": 3, "cuerpo": 4},
        "pecho": lambda m, c, eu, ev, alto, ancho: llama(m, c, eu, ev, alto * 1.05, alto * 0.62, 0.6, 3),
        "cola": lambda m, c, eu, ev, alto, ancho: llama(m, c, eu, ev, alto * 1.1, ancho * 1.15, 1.0, 5),
        "texto": "dragón de fuego: armadura de obsidiana sobre un cuerpo carmesí, alas de fuego, garras y cuernos de "
                 "obsidiana con la punta de brasa, todo lo que brillaba ahora es fuego (naranja, amarillo y rojo), las "
                 "descargas ahora son lenguas de fuego onduladas y los rayos ahora son una llama en el pecho y una antorcha "
                 "en la punta de la cola; su aliento es una llamarada de fuego potente (centro amarillo, naranja y rojo)",
    },
    "oscuridad": {
        "nodo": "Dragon_de_Oscuridad", "archivo": "Dragon_Oscuridad_Vivo.glb", "carpeta": "Oscuridad",
        "paleta": {
            (255, 255, 255): (236, 228, 220),
            (246, 250, 255): (74, 66, 82),      # placas: negro violáceo
            (228, 235, 255): (54, 48, 62),
            (170, 187, 223): (38, 34, 46),
            (100, 127, 169): (74, 42, 74),
            (53, 93, 198): (70, 18, 42),
            (33, 66, 162): (32, 16, 42),        # cuerpo: negro con violeta
            (16, 36, 98): (18, 10, 24),
            (7, 20, 57): (8, 4, 10),
            (0, 154, 202): (132, 14, 24),       # alas: sangre oscura
            (0, 122, 170): (62, 8, 22),
            (255, 221, 50): (228, 220, 208),    # garras y cuernos: hueso
            (255, 181, 20): (206, 30, 36),      # sus puntas: rojo sangre
        },
        "luces": {"Tormenta": ((255, 40, 40), 2.8), "Iris": ((255, 40, 40), 5.0), "Plasma": ((255, 80, 80), 5.5),
                  "Corona": ((150, 40, 255), 3.2), "Iones": ((110, 20, 210), 2.8), "Voltaje": ((255, 40, 40), 4.6)},
        "cielo": ((150, 12, 24), (200, 20, 30), 0.45),
        "destello": ((255, 50, 50), 5.0),
        "suave": {"aliento": 8, "estallido": 6, "remolino": 6, "chispas": 4, "cuerpo": 6},
        "pecho": lambda m, c, eu, ev, alto, ancho: ojo_abismo(m, c, eu, ev, alto, ancho, 0.55),
        "cola": lambda m, c, eu, ev, alto, ancho: guadana(m, c, eu, ev, alto * 0.95, ancho * 0.75, 0.9),
        "texto": "dragón de oscuridad: armadura negra con violeta, alas de sangre oscura, cuernos y garras de hueso con "
                 "la punta roja, todo lo que brillaba ahora es rojo fuerte con violeta, las descargas ahora son zarcillos "
                 "curvos de sombra y los rayos ahora son el ojo del abismo con espinas en el pecho y una guadaña de hueso "
                 "con el filo rojo en la punta de la cola; su aliento es la misma llamarada del dragón de fuego, pero morada",
    },
    "hielo": {
        "nodo": "Dragon_de_Hielo", "archivo": "Dragon_Hielo_Vivo.glb", "carpeta": "Hielo",
        "paleta": {
            (255, 255, 255): (250, 254, 255),
            (246, 250, 255): (246, 252, 255),   # placas: escarcha blanca
            (228, 235, 255): (232, 246, 255),
            (170, 187, 223): (196, 226, 246),
            (100, 127, 169): (120, 170, 206),
            (53, 93, 198): (126, 202, 236),
            (33, 66, 162): (92, 152, 206),      # cuerpo: azul acero helado
            (16, 36, 98): (46, 92, 146),
            (7, 20, 57): (20, 44, 80),
            (0, 154, 202): (206, 242, 255),     # alas: escarcha
            (0, 122, 170): (142, 206, 240),
            (255, 221, 50): (228, 250, 255),    # garras y cuernos: cristal
            (255, 181, 20): (120, 216, 255),    # sus puntas: celeste
        },
        "luces": {"Tormenta": ((170, 240, 255), 2.4), "Iris": ((210, 248, 255), 4.0), "Plasma": ((240, 252, 255), 6.0),
                  "Corona": ((96, 184, 255), 3.0), "Iones": ((196, 176, 255), 2.4), "Voltaje": ((170, 238, 255), 4.2)},
        "cielo": ((196, 238, 255), (150, 220, 255), 0.35),
        "destello": ((214, 248, 255), 4.5),
        "suave": {"aliento": 30, "estallido": 30, "remolino": 14, "chispas": 12, "cuerpo": 30},
        "pecho": lambda m, c, eu, ev, alto, ancho: copo(m, c, eu, ev, alto, ancho, 0.55),
        "cola": lambda m, c, eu, ev, alto, ancho: cristales(m, c, eu, ev, alto * 1.0, ancho * 0.9, 0.9),
        "texto": "dragón de hielo: armadura de escarcha blanca sobre un cuerpo azul acero, alas de escarcha, garras y "
                 "cuernos de cristal, todo lo que brillaba ahora es frío (blanco y celeste), las descargas ahora son vetas "
                 "rectas de escarcha y el aliento un haz helado, y los rayos ahora son un copo de nieve en el pecho y un "
                 "racimo de cristales en la punta de la cola; su aliento es aliento helado: bruma fría con copos de nieve, "
                 "hilos de viento que se enroscan y destellos de escarcha (sin bloques de hielo)",
    },
    "tierra": {
        "nodo": "Dragon_de_Tierra", "archivo": "Dragon_Tierra_Vivo.glb", "carpeta": "Tierra",
        "paleta": {
            (255, 255, 255): (240, 232, 214),
            (246, 250, 255): (208, 198, 174),   # placas: piedra arenisca
            (228, 235, 255): (186, 176, 152),
            (170, 187, 223): (150, 140, 118),
            (100, 127, 169): (112, 100, 80),
            (53, 93, 198): (118, 140, 62),
            (33, 66, 162): (100, 72, 44),       # cuerpo: tierra
            (16, 36, 98): (64, 46, 30),
            (7, 20, 57): (30, 22, 14),
            (0, 154, 202): (130, 160, 72),      # alas: musgo
            (0, 122, 170): (84, 112, 46),
            (255, 221, 50): (232, 172, 62),     # garras y cuernos: ámbar
            (255, 181, 20): (170, 96, 30),      # sus puntas: ámbar oscuro
        },
        "luces": {"Tormenta": ((110, 230, 110), 2.4), "Iris": ((255, 192, 60), 4.2), "Plasma": ((220, 255, 200), 5.5),
                  "Corona": ((255, 170, 40), 3.0), "Iones": ((60, 200, 140), 2.6), "Voltaje": ((130, 240, 100), 4.2)},
        "cielo": ((128, 182, 72), (110, 200, 90), 0.25),
        "destello": ((150, 255, 160), 4.5),
        "suave": {"aliento": 14, "estallido": 12, "remolino": 4, "chispas": 3, "cuerpo": 4},
        "pecho": lambda m, c, eu, ev, alto, ancho: gema_tierra(m, c, eu, ev, alto, ancho, 0.6),
        "cola": lambda m, c, eu, ev, alto, ancho: maza_roca(m, c, eu, ev, alto * 0.95, ancho * 0.9, 1.0),
        "texto": "dragón de tierra: armadura de piedra arenisca sobre un cuerpo de tierra, alas de musgo, garras y cuernos "
                 "de ámbar, todo lo que brillaba ahora es jade y ámbar, las descargas se quedan quebradas como grietas de "
                 "energía de la tierra, y los rayos ahora son una gema de jade engastada en piedra en el pecho y una maza "
                 "de roca con cristales en la punta de la cola; su aliento es una llama verde con trozos de roca",
    },
    "luz": {
        "nodo": "Dragon_de_Luz", "archivo": "Dragon_Luz_Vivo.glb", "carpeta": "Luz",
        "paleta": dl.PALETA,
        "luces": dl.LUCES,
        "cielo": ((255, 222, 150), (255, 200, 110), 0.32),
        "destello": ((255, 246, 214), 4.0),
        "suave": {"aliento": 30, "estallido": 24, "remolino": 8, "chispas": 5, "cuerpo": 8},
        "pecho": lambda m, c, eu, ev, alto, ancho: destello_luz(m, c, eu, ev, alto, ancho, 0.55),
        "cola": lambda m, c, eu, ev, alto, ancho: destello_luz(m, c, eu, ev, alto, ancho, 0.9, cola=True),
        "texto": "dragón de luz",
    },
}


# ---------------------------------------------------------------------------- conversión
def convertir(entrada, salida, el):
    cfg = ELEMENTOS[el]
    g, datos = dl.cargar(entrada)
    mats = [m["name"] for m in g["materials"]]
    # --- 1. quitar los dos rayos (antes de cambiar los colores, por sus colores originales)
    torax = next(x for x in g["meshes"] if x["name"] == "Torax")
    p = torax["primitives"][0]
    P = datos[p["attributes"]["POSITION"]].astype(np.float64)
    C = datos[p["attributes"]["COLOR_0"]]
    es = np.zeros(len(P), bool)
    for col in (AMARILLO, NARANJA):
        es |= np.all(np.abs(C[:, :3] - np.array(_lin(col))) < 1e-3, axis=1)
    es &= P[:, 2] > 8.0
    I = datos[p["indices"]].reshape(-1, 3)
    datos[p["indices"]] = I[~np.all(es[I], axis=1)].reshape(-1, 1)
    Q = P[es]
    c_pecho, n_pecho = dl.plano(Q)
    if n_pecho[2] < 0:
        n_pecho = -n_pecho
    alto_pecho = float(np.ptp(Q[:, 1]))
    ancho_pecho = float(np.ptp(Q[:, 0]))
    cola = next(x for x in g["meshes"] if x["name"] == "Rayo_caudal")
    todos = np.concatenate([datos[q["attributes"]["POSITION"]] for q in cola["primitives"]]).astype(np.float64)
    c_cola, n_cola = dl.plano(todos)
    mn, mx = todos.min(0), todos.max(0)
    cola["primitives"] = []
    # --- 2. colores de la armadura
    for m_ in g["meshes"]:
        for q in m_["primitives"]:
            if "COLOR_0" not in q["attributes"] or mats[q.get("material", 0)] != "Armadura":
                continue
            Cq = datos[q["attributes"]["COLOR_0"]]
            for k in range(len(Cq)):
                s = dl.a_srgb(Cq[k])
                if s in cfg["paleta"]:
                    Cq[k, :3] = _lin(cfg["paleta"][s])
    # --- 3. materiales que brillan
    for m_ in g["materials"]:
        nm = m_["name"]
        if nm in cfg["luces"]:
            col, fuerza = cfg["luces"][nm]
            lin = list(_lin(col))
            m_["pbrMetallicRoughness"]["baseColorFactor"] = lin + [1]
            m_["emissiveFactor"] = lin
            m_.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": fuerza}
        elif nm == "Cielo":
            base, emis, k = cfg["cielo"]
            m_["pbrMetallicRoughness"]["baseColorFactor"] = list(_lin(base)) + [1]
            m_["emissiveFactor"] = [x * k for x in _lin(emis)]
    dcol, dfuerza = cfg["destello"]
    g["materials"].append({"name": "Destello", "doubleSided": True,
                           "pbrMetallicRoughness": {"baseColorFactor": list(_lin(dcol)) + [1], "metallicFactor": 0,
                                                    "roughnessFactor": 0.4},
                           "emissiveFactor": list(_lin(dcol)),
                           "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": dfuerza}}})
    idx_destello = len(g["materials"]) - 1
    if "KHR_materials_emissive_strength" not in g.setdefault("extensionsUsed", []):
        g["extensionsUsed"].append("KHR_materials_emissive_strength")
    # --- 4. forma de las descargas
    vueltas = {nm: cfg["suave"][grupo] for grupo, lista in GRUPOS.items() for nm in lista}
    for m_ in g["meshes"]:
        v = vueltas.get(m_["name"], 0)
        if not v:
            continue
        for q in m_["primitives"]:
            Pq = datos[q["attributes"]["POSITION"]]
            if len(Pq) % 36 or "indices" in q:
                continue
            nP, nN = dl.suavizar(Pq.astype(np.float64), v)
            datos[q["attributes"]["POSITION"]] = nP
            datos[q["attributes"]["NORMAL"]] = nN
    # --- 4b. el aliento del elemento (llamarada / llama morada / llama verde / aliento de hielo)
    if el in alientos.COLORES:
        alientos.aplicar(g, datos, el, dl.agregar_geometria)
    # --- 5. emblemas del elemento
    mat_idx = {"Armadura": mats.index("Armadura"), "Destello": idx_destello}
    ev = np.array([0, 1.0, 0]) - n_pecho * n_pecho[1]
    ev /= np.linalg.norm(ev)
    eu = np.cross(ev, n_pecho)
    mo = Modelo("tmp")
    mo.bisel = 0.03
    mo.pieza("Torax", (0, 0, 0))
    cfg["pecho"](mo, c_pecho + n_pecho * 0.15, eu, ev, alto_pecho, ancho_pecho)
    dl.agregar_geometria(g, datos, torax, mo, mat_idx)
    ev = np.array([0, 1.0, 0]) - n_cola * n_cola[1]
    ev /= np.linalg.norm(ev)
    eu = np.cross(ev, n_cola)
    mo = Modelo("tmp")
    mo.bisel = 0.03
    mo.pieza("Rayo_caudal", (0, 0, 0))
    base = np.array([c_cola[0], 0.0, c_cola[2]])
    alto_cola = float(mx[1] - mn[1])
    cfg["cola"](mo, base + ev * (mx[1] * 0.3), eu, ev, alto_cola * 0.8, float(mx[0] - mn[0]))
    capas = mo.piezas["Rayo_caudal"]["mats"]
    t_min = min(float(np.dot(np.asarray(p) - base, ev)) for P_, _, _ in capas.values() for p in P_)
    corre = ev * (mn[1] * 0.85 - t_min)                       # el rayo original bajaba hasta mn[1] (dentro de la cola)
    for P_, _, _ in capas.values():
        for i in range(len(P_)):
            P_[i] = np.asarray(P_[i]) + corre
    dl.agregar_geometria(g, datos, cola, mo, mat_idx)
    # --- 6. nombre y guardar
    for nodo in g["nodes"]:
        if nodo.get("name") == "Dragon_del_Trueno":
            nodo["name"] = cfg["nodo"]
    g["asset"]["generator"] = "gatos-vs-perros dragon_elementos.py (%s, desde el Dragón del Trueno)" % el
    dl.guardar(salida, g, datos)
    return salida


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    pedidos = sys.argv[3:] or ["fuego", "oscuridad", "hielo", "tierra"]
    os.makedirs(carpeta, exist_ok=True)
    for el in pedidos:
        ruta = convertir(entrada, os.path.join(carpeta, ELEMENTOS[el]["archivo"]), el)
        print("ok", el, ruta, os.path.getsize(ruta) // 1024, "KB")
