"""Astrava con relieve (propuesta del mapa de dic 2026): forma, regiones y relieve del continente central y de las
tierras nuevas que nacen de la Herida del Cielo (Espinazo del Titán al norte y Cañón de la Cicatriz al sur).

Lo usa herramientas/generar_mundo_v2.py (continente "centro"): el generador pone su estilo de siempre (terrazas,
caminos, árboles, flores, mazmorras, terreno fino de 1 bloque); acá solo se decide DÓNDE hay tierra, de qué región es
cada celda y los rasgos grandes del relieve: el Cráter de la Amatista con la Amatista Caída, las Mesetas Colgantes de la
selva, las mesas del desierto, el Pico Bigote Blanco, la garganta del Valle de las Sombras, las agujas de la Tormenta,
el Volcán Carbón, la cordillera del Espinazo del Titán y el cañón con su río.

Coordenadas: celdas finas del MUNDO (1 celda = 1 cubo grande = 3 bloques), x al este y z al sur. Alturas en cubos.
Las Islas Suspendidas de la Herida flotan y no son columnas desde el suelo: las arma herramientas/islas_suspendidas.py.
"""
import math
import numpy as np

# centro de Astrava = la Amatista Caída. El Círculo de los Elementos (juego/datos/santuarios.json, x 1273 z 292 en
# bloques = celda 424, 97) queda en la hondonada del cráter, a los pies de la Amatista.
CX, CZ = 412.0, 102.0
CIRCULO = (424.3, 97.3, 7.0)        # centro y radio (celdas) del Círculo: sin esquirlas encima
SUELO_CRATER = 7                    # cubos: 21 bloques, la altura del Círculo (santuarios.json "y": 21)


def _ruido(X, Z, escala, semilla):
    rng = np.random.default_rng(abs(int(semilla)))
    x0, z0 = X.min(), Z.min()
    gx = int((X.max() - x0) / escala) + 3
    gz = int((Z.max() - z0) / escala) + 3
    lat = rng.random((gz, gx))
    fx = (X - x0) / escala
    fz = (Z - z0) / escala
    ix = fx.astype(int); iz = fz.astype(int)
    tx = fx - ix; tz = fz - iz
    tx = tx * tx * (3 - 2 * tx); tz = tz * tz * (3 - 2 * tz)
    a = lat[iz, ix]; b = lat[iz, ix + 1]; c = lat[iz + 1, ix]; d = lat[iz + 1, ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz


def fbm(X, Z, escala, semilla, oct=4):
    s = 0; amp = 1; tot = 0
    for o in range(oct):
        s = s + amp * _ruido(X, Z, escala / (2 ** o), semilla + o * 17)
        tot += amp; amp *= 0.5
    return s / tot


def ridged(X, Z, escala, semilla, oct=4):
    s = 0; amp = 1; tot = 0
    for o in range(oct):
        n = 1 - abs(_ruido(X, Z, escala / (2 ** o), semilla + o * 31) * 2 - 1)
        s = s + amp * n * n; tot += amp; amp *= 0.5
    return s / tot


# ------------------------------------------------------------------------------------------------ forma
def cuello_norte(X, Z):
    return (np.abs(X - 410 - 6 * np.sin(Z / 10)) < 12) & (Z > -128) & (Z < -36)


def cuello_sur(X, Z):
    return (np.abs(X - 408 - 5 * np.sin(Z / 8)) < 13) & (Z > 256) & (Z < 296)


def partes(X, Z):
    """Máscaras de tierra: Astrava (con sus istmos), el Espinazo y el Cañón (con sus cuellos)."""
    cn = fbm(X, Z, 40, 3)
    dx, dz = X - 402, Z - 110
    astrava = (np.hypot(dx / 160, dz / 156) + (cn - 0.5) * 0.14) < 1.0
    istmo_o = (X >= 214) & (X < 250) & (np.abs(Z - 96 - 5 * np.sin(X / 9)) < 11 + 4 * cn)      # hasta la isla de los gatos
    istmo_e = (X > 554) & (X < 576) & (np.abs(Z - 78 - 4 * np.sin(X / 7)) < 6 + 3 * cn)        # hasta la de los perros
    astrava |= istmo_o | istmo_e
    esp = (np.hypot((X - 410) / 150, (Z + 198) / 76) + (fbm(X, Z, 36, 8) - 0.5) * 0.22) < 1.0
    can = (np.hypot((X - 440) / 118, (Z - 336) / 52) + (fbm(X, Z, 30, 12) - 0.5) * 0.2) < 1.0
    esp |= (np.abs(X - 410) < 4) & (Z >= -292) & (Z < -250)          # cabo norte: de aquí sale el Puente del Cielo
    return astrava, esp | cuello_norte(X, Z), can | cuello_sur(X, Z)


def tierra(X, Z):
    a, e, c = partes(X, Z)
    return a | e | c


# ------------------------------------------------------------------------------------------------ regiones
REGIONES = ["c_paso_oeste", "c_paso_este", "c_selva", "c_desierto", "c_ruinas", "c_crater", "c_glaciar", "c_sombra",
            "c_tormenta", "c_volcan", "c_espinazo", "c_canon"]
BIOMAS = {"c_paso_oeste": "pradera", "c_paso_este": "pradera", "c_selva": "selva", "c_desierto": "desierto",
          "c_ruinas": "ruinas", "c_crater": "amatista", "c_glaciar": "nieve", "c_sombra": "sombra",
          "c_tormenta": "tormenta", "c_volcan": "volcan", "c_espinazo": "cordillera", "c_canon": "canon"}


def regiones(X, Z):
    """Región de cada celda (clave de REGIONES, "" en el mar)."""
    astrava, esp, can = partes(X, Z)
    dx, dz = X - CX, Z - CZ
    dist = np.hypot(dx, dz)
    theta = (np.degrees(np.arctan2(-dz, dx)) + 360) % 360
    thw = (theta + 36 * (fbm(X, Z, 30, 14) - 0.5)) % 360
    dw = dist + 14 * (fbm(X, Z, 18, 15) - 0.5)
    reg = np.full(X.shape, "", dtype=object)
    def put(m, k):
        reg[m & (reg == "")] = k
    put(astrava & (dist < 35), "c_crater")
    put(astrava & (dw < 72), "c_ruinas")
    put(astrava & (X + 16 * (fbm(X, Z, 20, 16) - 0.5) < 272), "c_paso_oeste")
    put(astrava & (X + 16 * (fbm(X, Z, 20, 17) - 0.5) > 538), "c_paso_este")
    t = thw.copy(); t[t < 10] += 360
    for k, a0, a1 in [("c_tormenta", 10, 70), ("c_sombra", 70, 112), ("c_glaciar", 112, 168), ("c_selva", 168, 242),
                      ("c_volcan", 242, 298), ("c_desierto", 298, 370)]:
        put(astrava & (t >= a0) & (t < a1), k)
    put(esp & ~astrava, "c_espinazo")
    put(can & ~astrava, "c_canon")
    return reg


# ------------------------------------------------------------------------------------------------ hitos
GLACIAR = (CX + 110 * math.cos(math.radians(140)), CZ - 110 * math.sin(math.radians(140)))
VOLCAN = (CX + 108 * math.cos(math.radians(266)), CZ - 108 * math.sin(math.radians(266)))
SOMBRAS = (CX + 2, CZ - 114)
AGUJA_RAYO = (CX + 120 * math.cos(math.radians(40)), CZ - 120 * math.sin(math.radians(40)))
TEPUIS = [(300, 80, 13, 17), (288, 136, 11, 14), (322, 172, 10, 19), (268, 106, 7, 11), (332, 118, 8, 15), (302, 206, 8, 13)]
MESAS = [(482, 198, 9, 10), (510, 160, 6, 8), (456, 232, 6, 11), (530, 202, 5, 7), (497, 232, 4, 9), (438, 214, 4, 7),
         (466, 168, 4, 6)]
PICOS = [(412, -214, 36, 32), (342, -196, 28, 25), (482, -190, 30, 27), (300, -214, 22, 20), (532, -214, 24, 22),
         (377, -232, 26, 18), (450, -236, 27, 18)]
PICO_TITAN = PICOS[0]


def camino_canon(X):
    return 336 + 12 * np.sin((X - 330) / 22) + 4 * np.sin(X / 7.3)


# mazmorras: (celda del mundo, estilo, nombre, nivel) — los nombres y niveles de siempre (juego/datos/aventura.json)
MAZMORRAS = [((382, 128), "cripta", "Cripta del Primer Rey", "Nv 55"),
             ((314, 150), "nido", "Nido del Dragón Esmeralda", "Nv 65"),
             ((478, 214), "piramide", "Pirámide del Faraón Gato", "Nv 62"),
             ((352, 52), "cueva", "Cueva de Hielo Eterno", "Nv 68"),
             ((int(AGUJA_RAYO[0]), int(AGUJA_RAYO[1]) + 13), "torre_rayo", "Torre del Rayo", "Nv 70"),
             ((int(VOLCAN[0]) + 14, int(VOLCAN[1]) - 12), "volcan", "Corazón del Volcán", "Nv 80"),
             ((416, -22), "abismo", "Abismo de las Sombras", "Nv 80")]


# ------------------------------------------------------------------------------------------------ relieve
def relieve(H, X, Z, tierra_, reg):
    """Pone los rasgos grandes sobre el relieve del generador (H en cubos). Devuelve (H, máscaras), con
    máscaras: fijo (paredes que no se suavizan), cristal (cubos de amatista), lava, agua (río del cañón)."""
    H = H.astype(float).copy()
    R = lambda k: (reg == k)
    fijo = np.zeros(H.shape, bool)
    cristal = np.zeros(H.shape, bool)
    lava = np.zeros(H.shape, bool)
    agua = np.zeros(H.shape, bool)
    dist = np.hypot(X - CX, Z - CZ)
    dwarp = dist + 12 * (fbm(X, Z, 18, 15) - 0.5)
    base = H.copy()

    # colinas de los pasos: riscos de 2 cubos sobre las lomas
    rid = ridged(X, Z, 26, 22)
    pasos = R("c_paso_oeste") | R("c_paso_este")
    risco = pasos & (rid > 0.66) & (base >= 3)
    H[risco] += 2

    # selva: mesetas colgantes (paredes rectas, cima plana)
    for (tx, tz, r, top) in TEPUIS:
        dd = np.hypot((X - tx) / r, (Z - tz) / (r * 1.15)) + (fbm(X, Z, 6, tx) - 0.5) * 0.35
        m = (dd < 1) & tierra_
        H[m] = np.maximum(H[m], top + np.floor(1.4 * fbm(X, Z, 5, tz))[m])
        fijo |= (dd < 1.25) & tierra_

    # desierto: mesas de arenisca con hombros escalonados
    for (tx, tz, r, top) in MESAS:
        dd = np.hypot(X - tx, Z - tz) / r + (fbm(X, Z, 5, tx + 7) - 0.5) * 0.4
        m = (dd < 1) & tierra_
        esc = np.floor(top - np.clip(dd - 0.55, 0, 1) * 8)
        H[m] = np.maximum(H[m], esc[m])
        fijo |= (dd < 1.2) & tierra_

    # Pico Bigote Blanco (laderas de 1 cubo: se suben caminando, resbalan de nieve)
    gd = np.hypot(X - GLACIAR[0], Z - GLACIAR[1])
    pico = base + 20 * np.clip(1 - gd / 54, 0, 1) ** 1.2 + 4 * ridged(X, Z, 14, 71) * np.clip(1 - gd / 60, 0, 1)
    H = np.where(tierra_ & (gd < 60), np.maximum(H, np.floor(pico)), H)

    # Valle de las Sombras: meseta de 11 cubos partida por una garganta que baja hacia el Espinazo
    sd = np.hypot((X - SOMBRAS[0]) / 46, (Z - SOMBRAS[1]) / 34) + (fbm(X, Z, 10, 83) - 0.5) * 0.35
    meseta = (sd < 1) & tierra_
    H[meseta] = np.maximum(H[meseta], np.floor(10 + fbm(X, Z, 10, 82) * 2)[meseta])
    fijo |= (sd > 0.86) & (sd < 1.12) & tierra_
    linea = 412 + 8 * np.sin(Z / 11) + 3 * np.sin(Z / 4.3)
    garganta = (np.abs(X - linea) < (4 + 1.5 * fbm(X, Z, 6, 81))) & (Z < CZ - 62) & (Z > -40) & tierra_
    H[garganta] = np.minimum(H[garganta], 3)
    fijo |= garganta | ((np.abs(X - linea) < 7) & (Z < CZ - 62) & (Z > -40) & tierra_)

    # Cumbres de la Tormenta: agujas de roca
    rng = np.random.default_rng(92)
    agujas = []
    for _ in range(64):
        a = math.radians(rng.uniform(16, 64)); r = rng.uniform(82, 150)
        agujas.append((CX + r * math.cos(a), CZ - r * math.sin(a), rng.uniform(2.5, 5.5), rng.uniform(8, 17)))
    agujas.append((AGUJA_RAYO[0], AGUJA_RAYO[1], 7, 22))
    for (nx, nz, nr, nh) in agujas:
        dd = np.hypot(X - nx, Z - nz) / nr
        m = (dd < 1) & tierra_
        H[m] = np.maximum(H[m], np.floor(nh * (1 - dd[m]) ** 0.6 + 3))
        fijo |= (dd < 1.15) & tierra_

    # Volcán Carbón: cono con ríos de lava (la caldera la arma el generador con su "volcan")
    vd = np.hypot(X - VOLCAN[0], Z - VOLCAN[1])
    cono = base + 22 * np.clip(1 - vd / 48, 0, 1) ** 1.3 + 2 * fbm(X, Z, 6, 101) * np.clip(1 - vd / 48, 0, 1)
    H = np.where(tierra_ & (vd < 50), np.maximum(H, np.floor(cono)), H)
    for ang in (200, 245, 300, 340, 20):
        a = math.radians(ang)
        for t in np.linspace(9, 44, 160):
            px = VOLCAN[0] + t * math.cos(a) + 2.5 * math.sin(t / 5); pz = VOLCAN[1] + t * math.sin(a)
            lava |= (np.abs(X - px) < 1.0) & (np.abs(Z - pz) < 1.0) & tierra_

    # Ruinas: terrazas de 1 cubo que suben hacia el cráter
    ter = 4 + np.floor(np.clip(72 - dwarp, 0, 40) / 7.0)
    anillo = tierra_ & (dist < 72) & (dist >= 30)
    H[anillo] = np.maximum(H[anillo], ter[anillo])

    # Cráter de la Amatista: muralla, repisas interiores de 3 cubos, hondonada y la Amatista Caída
    borde = 30 + (fbm(X, Z, 8, 61) - 0.5) * 3
    muralla = tierra_ & (dist >= borde) & (dist < borde + 2.5)
    H[muralla] = 15
    dentro = tierra_ & (dist < borde)
    rep = np.clip(15 - np.floor((borde - dist) / 2.0) * 3, SUELO_CRATER, 15)
    H[dentro] = rep[dentro]
    fijo |= tierra_ & (dist < borde + 4)
    aguja = dist < 5
    H[aguja] = np.floor(SUELO_CRATER + 23 * np.clip(1 - dist[aguja] / 5, 0, 1) ** 0.55)
    cristal |= aguja
    rng = np.random.default_rng(7)
    for _ in range(46):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(8, 21)
        sx, sz, sr, sh = CX + r * math.cos(a), CZ + r * math.sin(a), rng.uniform(1.2, 2.4), rng.uniform(2, 6)
        if math.hypot(sx - CIRCULO[0], sz - CIRCULO[1]) < CIRCULO[2] + sr + 1:
            continue
        dd = np.hypot(X - sx, Z - sz)
        m = (dd < sr) & dentro & ~aguja
        H[m] = np.maximum(H[m], np.floor(SUELO_CRATER + sh * (1 - dd[m] / sr) ** 0.6))
        cristal |= m & (H > SUELO_CRATER)

    # Espinazo del Titán: cordillera; la cara que mira a Astrava baja en repisas de 3 cubos (la Gran Escalera)
    esp = R("c_espinazo")
    cresta = -205 + 16 * np.sin((X - 280) / 34) + 6 * np.sin(X / 11)
    rdz = np.abs(Z - cresta)
    largo = np.clip(1 - np.abs(X - 410) / 165, 0, 1) ** 0.5
    eh = base + (3 + 12 * ridged(X, Z, 18, 111)) * np.exp(-(rdz / 28) ** 2) * largo
    for (px, pz, ph, pr) in PICOS:
        pd = np.hypot(X - px, Z - pz)
        eh = np.maximum(eh, base + ph * np.clip(1 - pd / pr, 0, 1) ** 0.85 * (0.85 + 0.15 * ridged(X, Z, 6, px)))
    sur = Z > cresta
    escalera = esp & sur & (eh > 10)
    eh = np.where(escalera, np.floor(eh / 3) * 3, np.floor(eh))
    H[esp] = np.maximum(H[esp], eh[esp])
    fijo |= escalera

    # Cañón de la Cicatriz: mesas rojas escalonadas (de 3 en 3) y el cañón con su río
    can = R("c_canon")
    costa = np.clip(base - 1, 0, 6) / 6
    mesas = 5 + np.floor((3 + 9 * fbm(X, Z, 22, 125)) * costa / 3) * 3
    cp = camino_canon(X)
    ancho = 5 + 2.5 * fbm(X, Z, 10, 122)
    rio = (np.abs(Z - cp) < ancho) & (X > 338) & (X < 548)
    ramal = (np.abs(X - 380 - 5 * np.sin(Z / 6)) < 3) & (Z > 296) & (Z < cp)
    ramal2 = (np.abs(X - 492 - 4 * np.sin(Z / 5)) < 3) & (Z > cp) & (Z < 374)
    corte = (rio | ramal | ramal2) & can
    repisa = (np.abs(Z - cp) < ancho + 3) & can & ~corte
    ch = np.where(repisa, np.minimum(mesas, 8), mesas)
    H[can] = np.where(corte[can], 1, np.maximum(H[can], ch[can]))
    agua |= rio & can
    fijo |= can & ~agua & (np.abs(Z - cp) < ancho + 6)
    rng = np.random.default_rng(130)
    for _ in range(22):
        t = rng.uniform(345, 540)
        sx, sz = t, 336 + 12 * math.sin((t - 330) / 22) + rng.choice([-1, 1]) * rng.uniform(7, 9)
        dd = np.hypot(X - sx, Z - sz); sr = rng.uniform(1.1, 2.0)
        m = (dd < sr) & can & ~corte
        H[m] = np.maximum(H[m], np.floor(2 + rng.uniform(4, 8) * (1 - dd[m] / sr) ** 0.6))
        cristal |= m

    H = np.where(tierra_, np.maximum(H, 1), 0)
    return H.astype(int), dict(fijo=fijo & tierra_, cristal=cristal & tierra_, lava=lava & tierra_, agua=agua & tierra_)
