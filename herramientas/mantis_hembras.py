"""Mantis hembra de cada elemento (luz, fuego, oscuridad, hielo, tierra), hechas desde la Mantis Eléctrica V4.

La hembra no es el macho recoloreado: como la hembra de la mantis orquídea real (Hymenopus coronatus), es más grande
(x1,4, igual que la Mantis Hembra normal), tiene colores propios y lleva:
  - un pétalo grande en el muslo de cada pata (las patas de la orquídea parecen pétalos), con el borde que brilla
    del color del elemento;
  - una corona de cinco pétalos en la cabeza, con una gema que brilla;
y efectos más fuertes que los del macho:
  - más llamas, luz o copos alrededor de las hoces;
  - el elemento también en las alas (chispas, destellos o copos sobre los rayos de las alas);
  - de la punta de las hoces saltan pétalos del elemento;
  - donde pega, el impacto florece: una flor de pétalos del elemento se abre en el suelo, junto al estallido;
  - (en el paquete) la luz y las partículas de las hoces son más grandes y más fuertes.
Las 30 acciones no se tocan (mismas curvas): respira, mira con las pupilas, mueve antenas, mandíbulas y alas.

Uso: python3 herramientas/mantis_hembras.py <Mantis_Animado.glb> <carpeta de salida> [elementos]
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import grifo_elementos as ge
import grifo_efectos as gf
import mantis_elementos as me
from bloques_3d import Modelo, _lin

ESCALA = 1.4


def _p(e, d, a, p0, p1, p2, p3, f, g, h):
    return me._paleta(e, d, a, p0, p1, p2, p3, f, g, h)


HEMBRAS = {
    "fuego": {
        "nombre": "Mantis Hembra de Fuego",
        "texto": "mantis hembra de fuego: más grande que el macho (x1,4) y de colores encendidos, naranja, ámbar y "
                 "oro crema (el macho es carmesí y obsidiana), hoces que van del carmesí al naranja, alas de fuego "
                 "con venas rojas, pétalos de llama en las patas y una corona de llamas",
        "cuerpo": _p((60, 14, 8), (120, 28, 12), (190, 60, 20), (226, 84, 24), (250, 140, 40), (255, 190, 80),
                     (255, 226, 150), (255, 236, 190), (255, 250, 230), (170, 70, 20)),
        "alas": {"P0": (240, 96, 30), "P1": (255, 150, 50), "P2": (255, 196, 90), "P3": (255, 226, 140),
                 "F": (200, 40, 20)},
        "hoz": {"P0": (150, 24, 14), "P1": (220, 60, 20), "P2": (255, 130, 40), "F": (255, 236, 190),
                "G": (255, 250, 230)},
        "ojos": {"Z": (255, 200, 80), "J": (90, 10, 6)},
        "escombro": {"E": (38, 28, 26)},
        "petalo": ((220, 50, 16), (255, 130, 36), (255, 214, 110)),
        "corona": ((200, 40, 14), (255, 150, 40), (255, 236, 160)),
        "borde": "Fx_media",
    },
    "luz": {
        "nombre": "Mantis Hembra de Luz",
        "texto": "mantis hembra de luz, como la aurora: más grande que el macho (x1,4), blanco perla con oro rosado "
                 "y rosa (el macho es marfil y oro), alas blancas con venas de oro, hoces de oro rosado, pétalos de "
                 "aurora en las patas y una corona de oro",
        "cuerpo": _p((120, 70, 60), (178, 120, 104), (222, 172, 152), (238, 180, 160), (252, 226, 214),
                     (255, 246, 240), (255, 240, 232), (240, 196, 110), (255, 236, 170), (200, 140, 90)),
        "alas": {"P0": (252, 212, 200), "P1": (255, 234, 224), "P2": (255, 246, 240), "P3": (255, 250, 246),
                 "F": (236, 180, 90)},
        "hoz": {"P0": (220, 150, 120), "P1": (246, 206, 180), "P2": (255, 240, 228), "F": (240, 196, 110),
                "G": (255, 240, 190)},
        "ojos": {"Z": (255, 226, 150), "J": (150, 90, 60)},
        "escombro": {"E": (240, 222, 176)},
        "petalo": ((236, 160, 150), (255, 222, 210), (255, 226, 150)),
        "corona": ((226, 160, 80), (255, 226, 150), (255, 250, 230)),
        "borde": "Fx_media",
    },
    "oscuridad": {
        "nombre": "Mantis Hembra de la Oscuridad",
        "texto": "mantis hembra de la oscuridad, como una orquídea negra: más grande que el macho (x1,4), cuerpo "
                 "negro con vino y carmesí (el macho es negro y violeta), alas violeta oscuro con venas rojas, hoces "
                 "negras de filo rojo, pétalos negros y violeta con el borde rojo encendido y una corona de sangre",
        "cuerpo": _p((8, 2, 8), (24, 6, 22), (44, 10, 40), (90, 10, 40), (140, 16, 56), (190, 30, 80),
                     (120, 30, 120), (255, 40, 40), (255, 120, 120), (120, 10, 30)),
        "alas": {"P0": (40, 8, 40), "P1": (70, 14, 70), "P2": (100, 20, 100), "P3": (130, 30, 130),
                 "F": (255, 40, 40)},
        "hoz": {"P0": (20, 6, 20), "P1": (50, 10, 46), "P2": (110, 14, 50), "F": (255, 40, 40), "G": (255, 140, 140)},
        "ojos": {"Z": (255, 40, 40), "J": (8, 0, 8)},
        "escombro": {"E": (30, 22, 38)},
        "petalo": ((26, 6, 30), (84, 14, 84), (190, 24, 60)),
        "corona": ((30, 6, 30), (120, 16, 60), (255, 60, 60)),
        "borde": "Relampago",                                  # el rojo del sello (al usuario le encanta)
    },
    "hielo": {
        "nombre": "Mantis Hembra de Hielo",
        "texto": "mantis hembra de hielo, como un lirio de escarcha: más grande que el macho (x1,4), blanco y lavanda "
                 "con cian (el macho es azul hielo y azul profundo), alas de escarcha, hoces lavanda y blancas, pétalos "
                 "de escarcha con el borde celeste encendido y una corona de hielo",
        "cuerpo": _p((40, 40, 90), (90, 90, 160), (160, 160, 220), (180, 210, 245), (220, 236, 255), (240, 248, 255),
                     (230, 240, 255), (150, 230, 255), (255, 255, 255), (120, 140, 210)),
        "alas": {"P0": (200, 220, 250), "P1": (226, 238, 255), "P2": (240, 248, 255), "P3": (250, 252, 255),
                 "F": (120, 200, 255)},
        "hoz": {"P0": (150, 170, 230), "P1": (200, 224, 250), "P2": (236, 248, 255), "F": (255, 255, 255),
                "G": (255, 255, 255)},
        "ojos": {"Z": (180, 240, 255), "J": (40, 50, 110)},
        "escombro": {"E": (222, 238, 252)},
        "petalo": ((170, 190, 245), (222, 238, 255), (160, 236, 255)),
        "corona": ((150, 170, 235), (214, 236, 255), (255, 255, 255)),
        "borde": "Fx_media",
    },
    "tierra": {
        "nombre": "Mantis Hembra de Tierra",
        "texto": "mantis hembra de tierra, como una orquídea de la selva: más grande que el macho (x1,4), verde lima y "
                 "amarillo con ámbar (el macho es verde musgo y café), alas verde claro con venas de ámbar, hoces del "
                 "verde al amarillo, pétalos de hoja con el borde verde encendido y una corona de ámbar",
        "cuerpo": _p((40, 50, 10), (80, 100, 20), (140, 170, 40), (170, 200, 60), (200, 226, 90), (226, 240, 140),
                     (236, 246, 170), (250, 190, 60), (255, 236, 150), (170, 110, 30)),
        "alas": {"P0": (180, 210, 90), "P1": (210, 232, 130), "P2": (232, 244, 170), "P3": (244, 250, 200),
                 "F": (200, 140, 40)},
        "hoz": {"P0": (110, 140, 30), "P1": (170, 200, 60), "P2": (220, 236, 120), "F": (250, 190, 60),
                "G": (255, 236, 150)},
        "ojos": {"Z": (220, 255, 120), "J": (50, 40, 10)},
        "escombro": {"E": (110, 92, 70)},
        "petalo": ((90, 160, 40), (190, 226, 100), (255, 206, 80)),
        "corona": ((110, 150, 30), (230, 200, 70), (255, 240, 160)),
        "borde": "Fx_media",
    },
}
for _el, _cfg in HEMBRAS.items():                              # así recolorear() de mantis_elementos las encuentra
    me.MANTIS["hembra_" + _el] = dict(_cfg, elemento=_el, escala=ESCALA)


# ---------------------------------------------------------------------------- pétalos
def _mezcla(a, b, t):
    return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))


def _tri(dest, a, b, c, ca, cb, cc, invertir=False):
    if invertir:
        b, c, cb, cc = c, b, cc, cb
    n = np.cross(b - a, c - a)
    n = n / (np.linalg.norm(n) or 1)
    for p, col in ((a, ca), (b, cb), (c, cc)):
        dest[0].append(p)
        dest[1].append(n)
        dest[2].append(col)


def petalo(mo, base, eje, ancho, normal, L, W, cols, mat="Obsidiana", grosor=0.018, copa=0.35, alza=0.0,
           forma=0.85, n_t=14, n_v=5, borde=None, rnd=None):
    """Pétalo de dos caras: nervio por 'eje' (largo L), mitades de ancho W por 'ancho', curvado hacia 'normal'
    (copa: los bordes suben; alza: la punta sube). cols = (centro de la base, medio, borde y punta) en sRGB.
    borde = (material, color, grosor): un hilo que brilla por todo el contorno."""
    base, eje, ancho, normal = (np.asarray(x, float) for x in (base, eje, ancho, normal))
    filas = []
    for i in range(n_t + 1):
        t = i / n_t
        w = W * math.sin(math.pi * t ** forma) ** 0.7
        fila = []
        for j in range(-n_v, n_v + 1):
            v = j / n_v
            p = base + eje * L * t + ancho * w * v + normal * (copa * w * v * v + alza * L * t * t)
            orilla = max(0.0, (abs(v) - 0.55) / 0.45) ** 1.4 + max(0.0, t - 0.82) * 4.0
            c = _mezcla(_mezcla(cols[0], cols[1], min(1.0, t * 1.3 + abs(v) * 0.4)), cols[2], min(1.0, orilla))
            fila.append((p, c))
        filas.append(fila)
    dest = mo.piezas[mo.actual]["mats"].setdefault(mat, [[], [], []])
    abajo = normal * grosor
    for f0, f1 in zip(filas, filas[1:]):
        for j in range(len(f0) - 1):
            (a, ca), (b, cb) = f0[j], f0[j + 1]
            (c, cc), (d, cd) = f1[j + 1], f1[j]
            for cara in (0, 1):                                # cara de arriba y de abajo
                o = 0 if cara == 0 else -abajo
                _tri(dest, a + o, b + o, c + o, ca, cb, cc, invertir=cara == 1)
                _tri(dest, a + o, c + o, d + o, ca, cc, cd, invertir=cara == 1)
    if borde:
        mat_b, col_b, g = borde
        contorno = [f[0][0] for f in filas] + [filas[-1][n_v][0]] + [f[-1][0] for f in reversed(filas)]
        for a, b in zip(contorno, contorno[1:]):
            if np.linalg.norm(b - a) > 1e-4:
                mo.viga(a, b, g, g, col_b, punta=1.0, arriba=normal, mat=mat_b, bisel=0)


def _mundo(g, i):
    """Rotación del nodo i en el mundo (en reposo), componiendo las de sus padres."""
    padre = {h: k for k, n in enumerate(g["nodes"]) for h in n.get("children", [])}
    R = np.eye(3)
    cadena = []
    while i is not None:
        cadena.append(i)
        i = padre.get(i)
    for k in reversed(cadena):
        x, y, z, w = g["nodes"][k].get("rotation", [0, 0, 0, 1])
        R = R @ np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    return R


def _borde(cfg, el):
    mat = cfg["borde"]
    col = gf._c(el, mat) if mat.startswith("Fx_") else (255, 255, 255)
    return mat, col


def petalos_y_corona(g, datos, el, idx):
    cfg = HEMBRAS[el]
    mats = [m["name"] for m in g["materials"]]
    idx = dict(idx, Obsidiana=mats.index("Obsidiana"), Relampago=mats.index("Relampago"))
    mat_b, col_b = _borde(cfg, el)
    rnd = random.Random(gf.SEMILLAS[el] * 31)
    # un pétalo grande en el muslo de cada pata: nervio por el muslo (+Y de la piel), plano lo más horizontal posible
    for lado in "DI":
        for pata in ("Frente", "Atras"):
            nm = "PielMuslo%s%s" % (pata, lado)
            k = next(i for i, n in enumerate(g["nodes"]) if n.get("name") == nm)
            R = _mundo(g, k)
            f = R @ np.array([0, 1.0, 0])
            h = np.cross(f, [0, 1.0, 0])
            h /= np.linalg.norm(h)
            n = np.cross(h, f)
            if n[1] < 0:
                n = -n
            malla = g["meshes"][g["nodes"][k]["mesh"]]
            mo = Modelo("tmp")
            mo.bisel = 0.0
            mo.pieza(nm, (0, 0, 0))
            # la piel del muslo ya es ancha (~0,6): el pétalo tiene que pasarla bien para que se lea desde arriba
            largo = 1.3 if pata == "Atras" else 1.2
            hx = h * (1 if h[0] * (1 if lado == "D" else -1) >= 0 else -1)      # hacia afuera del cuerpo
            a = math.radians(25)
            ancho_m = hx * math.cos(a) - np.array([0, 1.0, 0]) * math.sin(a)
            ancho_m /= np.linalg.norm(ancho_m)
            n = np.cross(ancho_m, f)
            if n[1] < 0:
                n = -n
            nl = R.T @ n
            petalo(mo, nl * 0.06 + np.array([0.0, 0.06, 0.0]), (0, 1.0, 0), R.T @ ancho_m, nl, largo,
                   0.86 if pata == "Atras" else 0.78, cfg["petalo"], copa=0.22, alza=0.06, forma=0.75,
                   borde=(mat_b, col_b, 0.026), rnd=rnd)
            dl.agregar_geometria(g, datos, malla, mo, idx)
    # corona de cinco pétalos en la cabeza (atrás de las antenas), con una gema al frente
    k = next(i for i, n in enumerate(g["nodes"]) if n.get("name") == "Cabeza")
    malla = g["meshes"][g["nodes"][k]["mesh"]]
    mo = Modelo("tmp")
    mo.bisel = 0.0
    mo.pieza("Cabeza", (0, 0, 0))
    for j, (x, ang, L, W) in enumerate(((-0.26, 38, 0.34, 0.1), (-0.13, 19, 0.44, 0.12), (0.0, 0, 0.56, 0.14),
                                        (0.13, -19, 0.44, 0.12), (0.26, -38, 0.34, 0.1))):
        a = math.radians(ang)
        eje = np.array([-math.sin(a), math.cos(a), -0.28])
        eje /= np.linalg.norm(eje)
        ancho = np.array([math.cos(a), math.sin(a), 0.0])
        normal = np.cross(ancho, eje)
        if normal[2] < 0:
            normal = -normal
        petalo(mo, (x, 0.5, -0.04), eje, ancho, normal, L, W, cfg["corona"], copa=0.25, alza=-0.08,
               borde=(mat_b, col_b, 0.016), rnd=rnd)
    gf._bola1(mo, (0.0, 0.58, 0.06), 0.065, "Fx_centro", gf._c(el, "Fx_centro"))
    dl.agregar_geometria(g, datos, malla, mo, idx)


# ---------------------------------------------------------------------------- efectos más fuertes
def _particula(mo, rnd, el, p, k, escala=1.0):
    tipo = gf.FX[el]["tipo"]
    d = gf._dir(rnd)
    if tipo == "llama":
        capa = ("Fx_media", "Fx_borde", "Fx_centro")[k % 3]
        gf._lengua(mo, rnd, p, d, rnd.uniform(0.14, 0.26) * escala, rnd.uniform(0.035, 0.055) * escala,
                   gf._c(el, capa), capa)
    elif tipo == "luz":
        if k % 2 == 0:
            gf._destello(mo, rnd, p, rnd.uniform(0.045, 0.075) * escala, gf._c(el, "Fx_centro"), "Fx_centro")
        else:
            gf._haz(mo, rnd, p, p + d * rnd.uniform(0.14, 0.24) * escala, 0.014 * escala, gf._c(el, "Fx_media"),
                    "Fx_media")
    else:
        capa = "Fx_centro" if k % 3 else "Fx_media"
        gf._copo_fx(mo, rnd, p, rnd.uniform(0.05, 0.08) * escala, gf._c(el, capa), capa)


def _centros(datos, malla, mats, salto):
    pts = []
    for p in malla["primitives"]:
        if mats[p.get("material", 0)] == "Obsidiana":
            continue
        Q = np.asarray(datos[p["attributes"]["POSITION"]], np.float64)
        if len(Q) % 36 == 0 and "indices" not in p:
            pts += list(Q.reshape(-1, 36, 3).mean(axis=1)[::salto])
    return pts


def impacto_florece(mo, rnd, el, R=0.7, H=0.9):
    """El estallido del elemento y, en el suelo, una flor que se abre: 9 pétalos largos y 7 cortos del elemento."""
    gf.HACER[gf.FX[el]["tipo"]][2](mo, rnd, el, R, H)
    for anillo, (n, L, W, giro) in enumerate(((9, 0.62, 0.13, 0.0), (7, 0.36, 0.1, 0.5))):
        for k in range(n):
            a = math.tau * (k + giro) / n + rnd.uniform(-0.08, 0.08)
            eje = np.array([math.cos(a), 0.0, math.sin(a)])
            ancho = np.array([-math.sin(a), 0.0, math.cos(a)])
            petalo(mo, eje * 0.06 + np.array([0, 0.03 + 0.02 * anillo, 0]), eje, ancho, np.array([0, 1.0, 0]),
                   L * rnd.uniform(0.9, 1.1), W, [gf._c(el, "Fx_media")] * 3, mat="Fx_media", grosor=0.01,
                   copa=0.2, alza=0.35, n_t=8, n_v=3, borde=("Fx_centro", gf._c(el, "Fx_centro"), 0.018))


def efectos_hembra(g, datos, el):
    idx = gf.materiales(g, el)
    mats = [m["name"] for m in g["materials"]]
    obs = mats.index("Obsidiana")
    semilla = gf.SEMILLAS[el] + 1000
    for k, nm in enumerate(("Impacto0", "Impacto1")):            # el impacto florece
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        impacto_florece(mo, random.Random(semilla * 100 + k), el)
        malla["primitives"] = [p for p in malla["primitives"] if p.get("material") == obs]
        dl.agregar_geometria(g, datos, malla, mo, idx)
    for lado in "DI":
        for i in range(8):                                     # pétalos del elemento que saltan de la punta
            nm = "Chispa%s%d" % (lado, i)
            malla = next(x for x in g["meshes"] if x["name"] == nm)
            rnd = random.Random(semilla * 1000 + i * 7 + (lado == "I"))
            mo = Modelo("tmp")
            mo.bisel = 0.0
            mo.pieza(nm, (0, 0, 0))
            d = gf._dir(rnd, (0, 1.0, 0))
            q = gf._perp(d, rnd)
            petalo(mo, (0, 0, 0), d, q, np.cross(d, q), 0.12, 0.045,
                   [gf._c(el, "Fx_media")] * 3, mat="Fx_media", grosor=0.006, copa=0.2, n_t=5, n_v=2)
            if i % 2 == 0:
                me._chispa_del_elemento(mo, rnd, el, i % 3 == 0)
            malla["primitives"] = []
            dl.agregar_geometria(g, datos, malla, mo, idx)
        corona = next(x for x in g["meshes"] if x["name"] == "Corona" + lado)
        tipo = gf.FX[el]["tipo"]
        pts = _centros(datos, corona, mats, 1 if tipo == "llama" else 2)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza("Corona" + lado, (0, 0, 0))
        rnd = random.Random(semilla * 10 + (lado == "I"))
        for k, p in enumerate(pts):                            # aura de la hoz: más densa y más grande que el macho
            _particula(mo, rnd, el, p, k)
        dl.agregar_geometria(g, datos, corona, mo, idx)
    for nm in ("IrisD0", "IrisD1", "IrisI0", "IrisI1"):          # el elemento también sobre los rayos de las alas
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        rnd = random.Random(semilla * 7 + len(nm) + ord(nm[-2]) + int(nm[-1]))
        for k, p in enumerate(_centros(datos, malla, mats, 4)):
            _particula(mo, rnd, el, p, k, escala=0.75)
        dl.agregar_geometria(g, datos, malla, mo, idx)
    return idx


def convertir(entrada, salida, el):
    clave = "hembra_" + el
    g, datos = dl.cargar(entrada)
    me.recolorear(g, datos, clave)
    ge.brillos(g, el)
    me.adornos(g, datos, el)                                   # rayos suavizados (las vueltas del elemento)
    idx = efectos_hembra(g, datos, el)
    petalos_y_corona(g, datos, el, idx)
    me.escalar(g, datos, ESCALA)
    g["nodes"][g["scenes"][0]["nodes"][0]]["name"] = HEMBRAS[el]["nombre"].replace(" ", "_")
    g["asset"]["generator"] = "gatos-vs-perros mantis_hembras.py (%s)" % el
    dl.guardar(salida, g, datos)
    return salida


def archivo(el):
    return "Mantis_Hembra_%s_Animado.glb" % el.capitalize()


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    for el in (sys.argv[3:] or list(HEMBRAS)):
        r = convertir(entrada, os.path.join(carpeta, archivo(el)), el)
        print("ok", el, r, os.path.getsize(r) // 1024, "KB")
