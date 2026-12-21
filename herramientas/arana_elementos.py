"""Arañas de cada elemento (luz, fuego, oscuridad, hielo, tierra) y la araña normal, hechas desde la Voltiaraña V2.

La Voltiaraña (Voltiarana.glb, del usuario) mide ~55 cm, tiene 71 nodos rígidos y 25 animaciones a 60 muestras por
segundo. Mira hacia +Z. Piezas: Torax, Abdomen (con las púas de oro y una runa del rayo en la cara de adelante y en la
de atrás), Cabeza con Ojos y dos Quelicero (colmillos) con su gota de Veneno, 8 patas de 3 tramos (Pata0_0..Pata7_2).
Materiales: "Amatista" (cuerpo, 10 colores por vértice: azul marino, morado y oro) y cinco que brillan: "Relampago"
(cejas, ojos, rayos), "Azul" (ramas de los rayos grandes), "Ojo" (centro de ojos, veneno y descargas), "Oro" (la runa
del abdomen y la mitad de las chispas) e "Ion" (las líneas de las patas y parte de las descargas del lomo).
Efectos (escala 0,001 cuando no se ven):
  - Arco0-13: rayos de 12 cm hacia +Y (cadenas de 8 cajas); Arco0/1 entre los colmillos todo el tiempo, Arco2/3 de las
    patas de adelante al suelo, y los demás en los ataques (crecen hasta x2,4 en las mordidas);
  - Chispa0-13: chispitas que saltan;
  - Corona00-08 (hijas de Carga, sobre el lomo): descargas cortas entre las púas.
El sonido.gd del paquete pone dos luces por código (Ojos 4bcfff y Carga 7dccff, la de Carga sigue la escala de las
Corona): arana_paquete.py les cambia el color en cada elemento y en la normal no las pone.

Por elemento: colores, brillos, el EMBLEMA del elemento en el abdomen en vez de la runa del rayo (llama, sol, ojo del
abismo, copo, gema; con el marco de arriba y de abajo como el original; en la de luz y la de hielo, con un borde
oscuro para que se lea sobre el cuerpo claro), los rayos del lomo suavizados con chispas del
elemento, y los rayos y chispas de los ataques cambiados por llamas, luz o copos. La normal: colores de tarántula
(negra con bandas anaranjadas en las patas), ojos negros con un reflejo, manchas claras en el abdomen (chevrones y
puntos, como la araña de jardín) y sin rayos ni chispas.

Uso: python3 herramientas/arana_elementos.py <Voltiarana.glb> <carpeta de salida> [elementos]
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import grifo_elementos as ge
import grifo_efectos as gf
from bloques_3d import Modelo, _lin

# los 10 colores de la Voltiaraña (sRGB) y su papel
ORIGINAL = {
    (7, 7, 31): "E", (19, 20, 50): "D", (32, 34, 65): "A",
    (54, 30, 87): "P0", (111, 42, 158): "P1", (147, 53, 211): "P2",
    (237, 171, 65): "F", (255, 227, 153): "G", (165, 98, 33): "H", (9, 88, 186): "Z",
}


def _pal(e, d, a, p0, p1, p2, f, g, h, z):
    return {"E": e, "D": d, "A": a, "P0": p0, "P1": p1, "P2": p2, "F": f, "G": g, "H": h, "Z": z}


ARANAS = {
    "normal": {
        "nombre": "Araña", "emblema": "manchas",
        "texto": "araña sin elemento, como una tarántula: negra y café oscuro, patas con bandas anaranjadas, púas "
                 "anaranjadas, colmillos negros, ojos negros con un reflejo y manchas claras en el abdomen (chevrones y puntos, como "
                 "la araña de jardín); nada brilla",
        "colores": _pal((12, 8, 6), (28, 20, 14), (46, 32, 22), (60, 40, 28), (88, 58, 38), (120, 80, 50),
                        (214, 120, 40), (240, 180, 110), (150, 80, 30), (24, 18, 14)),
    },
    "fuego": {
        "nombre": "Araña de Fuego", "emblema": "llama",
        "texto": "araña de fuego: obsidiana y carmesí, púas y bandas de brasa, líneas de fuego en las patas, una llama "
                 "encendida en el abdomen, ojos y veneno de brasa",
        "colores": _pal((12, 8, 8), (28, 16, 14), (48, 28, 24), (96, 14, 10), (160, 28, 16), (214, 64, 22),
                        (255, 160, 40), (255, 214, 120), (190, 90, 20), (255, 120, 20)),
        "oro": ((255, 150, 40), 2.2), "ion": ((255, 51, 4), 3.0),
    },
    "luz": {
        "nombre": "Araña de Luz", "emblema": "sol",
        "texto": "araña de luz: blanca y marfil con oro, líneas de luz dorada en las patas, un sol encendido en el "
                 "abdomen y ojos blancos",
        "colores": _pal((96, 70, 36), (150, 116, 64), (198, 162, 98), (236, 208, 146), (250, 246, 236),
                        (255, 255, 250), (226, 170, 60), (255, 226, 140), (176, 120, 40), (255, 200, 90)),
        "oro": ((255, 170, 50), 2.4), "ion": ((255, 120, 30), 2.2),
        "contorno": (92, 58, 20),                              # sobre el marfil el sol se pierde: borde de bronce
    },
    "oscuridad": {
        "nombre": "Araña de la Oscuridad", "emblema": "ojo",
        "texto": "araña de la oscuridad: negra y violeta con púas y bandas rojas, líneas moradas en las patas, el ojo "
                 "del abismo en rojo en el abdomen, ojos y veneno rojos y llama morada",
        "colores": _pal((6, 4, 8), (14, 10, 18), (24, 18, 30), (20, 8, 24), (44, 14, 52), (78, 24, 92),
                        (200, 24, 36), (255, 64, 64), (120, 12, 24), (255, 30, 40)),
        "oro": ((255, 12, 16), 2.5), "ion": ((110, 40, 255), 1.8),
    },
    "hielo": {
        "nombre": "Araña de Hielo", "emblema": "copo",
        "texto": "araña de hielo: azul profundo con escarcha blanca, púas de hielo, líneas celestes en las patas, un "
                 "copo de nieve en el abdomen y copos en vez de chispas",
        "colores": _pal((22, 40, 74), (40, 74, 122), (66, 114, 172), (110, 172, 226), (170, 210, 240),
                        (212, 234, 252), (168, 226, 255), (240, 252, 255), (84, 146, 206), (110, 220, 255)),
        "oro": ((110, 210, 255), 2.2), "ion": ((60, 140, 255), 2.0),
        "contorno": (14, 36, 84),                              # sobre el celeste el copo se pierde: borde azul marino
    },
    "tierra": {
        "nombre": "Araña de Tierra", "emblema": "gema",
        "texto": "araña de tierra: café de arenisca y verde musgo con púas de ámbar, líneas de ámbar en las patas, una "
                 "gema verde en el abdomen y llama verde",
        "colores": _pal((30, 22, 12), (52, 38, 22), (78, 58, 34), (40, 64, 26), (74, 112, 44), (112, 152, 64),
                        (214, 140, 32), (250, 196, 80), (150, 94, 28), (80, 230, 90)),
        "oro": ((60, 255, 20), 2.5), "ion": ((255, 100, 10), 2.2),
    },
}
ARCOS = tuple("Arco%d" % i for i in range(14))
CHISPAS = tuple("Chispa%d" % i for i in range(14))
CORONAS = tuple("Corona%02d" % i for i in range(9))


def recolorear(g, datos, el):
    tabla = ARANAS[el]["colores"]
    mats = [m["name"] for m in g["materials"]]
    for m in g["meshes"]:
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"] or mats[p.get("material", 0)] != "Amatista":
                continue
            C = datos[p["attributes"]["COLOR_0"]]
            for k in range(len(C)):
                papel = ORIGINAL.get(ge.a_srgb(C[k]))
                if papel:
                    C[k, :3] = _lin(tabla[papel])


def _emisivo(m, col, fuerza):
    lin = list(_lin(col))
    m["pbrMetallicRoughness"] = {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.5}
    m["emissiveFactor"] = lin
    m["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": fuerza}}


def _mate(m, col, rugosidad=0.6):
    m["pbrMetallicRoughness"] = {"baseColorFactor": list(_lin(col)) + [1], "metallicFactor": 0.05,
                                 "roughnessFactor": rugosidad}
    m.pop("emissiveFactor", None)
    m.pop("extensions", None)


def brillos(g, el):
    if el == "normal":                                         # nada brilla
        for m in g["materials"]:
            if m["name"] == "Relampago":                       # ojos y cejas: negro brillante
                _mate(m, (14, 10, 8), 0.2)
            elif m["name"] in ("Azul",):
                _mate(m, (40, 26, 18))
            elif m["name"] == "Ion":                           # líneas de las patas: pelos anaranjados
                _mate(m, (196, 110, 44), 0.8)
            elif m["name"] == "Oro":                           # las manchas del abdomen
                _mate(m, (236, 222, 190), 0.7)
            elif m["name"] == "Ojo":                           # el reflejo de los ojos y la gota de veneno
                _emisivo(m, (236, 230, 214), 1.2)
        return
    ge.brillos(g, el)
    cfg = ARANAS[el]
    for m in g["materials"]:
        if m["name"] == "Oro":
            _emisivo(m, *cfg["oro"])
        elif m["name"] == "Ion":
            _emisivo(m, *cfg["ion"])


def _sin_indices(datos, p):
    P = datos[p["attributes"]["POSITION"]]
    if "indices" in p:
        P = P[datos[p["indices"]].ravel()]
    return np.asarray(P, np.float64)


# ---------------------------------------------------------------------------- emblema del abdomen
def _trazos(tipo):
    """Trazos del emblema en coordenadas -1..1 (x a la derecha, y arriba)."""
    T = []
    if tipo == "llama":
        T.append([(0, -0.95), (-0.5, -0.55), (-0.62, -0.05), (-0.38, 0.35), (-0.3, 0.05), (-0.12, 0.25),
                  (-0.22, 0.62), (0, 1.0), (0.2, 0.62), (0.16, 0.3), (0.34, 0.42), (0.38, 0.05), (0.62, -0.05),
                  (0.5, -0.55), (0, -0.95)])
        T.append([(0, -0.6), (-0.24, -0.3), (-0.12, 0.05), (0, 0.38), (0.12, 0.05), (0.24, -0.3), (0, -0.6)])
    elif tipo == "sol":
        T.append([(0.42 * math.cos(a), 0.42 * math.sin(a)) for a in np.linspace(0, math.tau, 17)])
        for k in range(8):
            a = math.tau * k / 8 + math.pi / 8
            r1 = 0.98 if k % 2 == 0 else 0.78
            T.append([(0.58 * math.cos(a), 0.58 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))])
        T.append([(-0.12, 0), (0.12, 0)])
        T.append([(0, -0.12), (0, 0.12)])
    elif tipo == "ojo":
        arriba = [(x, 0.55 * math.cos(x * math.pi / 2) ** 0.9) for x in np.linspace(-1, 1, 13)]
        abajo = [(x, -0.55 * math.cos(x * math.pi / 2) ** 0.9) for x in np.linspace(1, -1, 13)]
        T.append(arriba + abajo[1:])
        T.append([(0.33 * math.cos(a), 0.33 * math.sin(a)) for a in np.linspace(0, math.tau, 13)])
        T.append([(0, -0.3), (0, 0.3)])
        for x0, d in ((-0.45, -1), (0.0, -1), (0.45, -1), (-0.45, 1), (0.0, 1), (0.45, 1)):
            y0 = 0.55 * math.cos(x0 * math.pi / 2) ** 0.9 * (-d)
            T.append([(x0, y0), (x0 * 1.2, y0 - d * 0.32)])
    elif tipo == "copo":
        for k in range(6):
            a = math.tau * k / 6 + math.pi / 2
            u = (math.cos(a), math.sin(a))
            T.append([(0, 0), (0.95 * u[0], 0.95 * u[1])])
            for s in (1, -1):
                b = a + s * math.radians(42)
                p = (0.5 * u[0], 0.5 * u[1])
                T.append([p, (p[0] + 0.32 * math.cos(b), p[1] + 0.32 * math.sin(b))])
    elif tipo == "gema":
        T.append([(-0.42, 0.72), (0.42, 0.72), (0.78, 0.3), (0, -0.98), (-0.78, 0.3), (-0.42, 0.72)])
        T.append([(-0.78, 0.3), (0.78, 0.3)])
        T.append([(-0.42, 0.72), (-0.22, 0.3), (0, -0.98)])
        T.append([(0.42, 0.72), (0.22, 0.3), (0, -0.98)])
        T.append([(-0.22, 0.3), (0, 0.72), (0.22, 0.3)])
    elif tipo == "manchas":                                     # la normal: dibujo de araña de jardín (chevrones y puntos)
        for k, (y, a) in enumerate(((0.55, 0.62), (0.1, 0.5), (-0.32, 0.38))):
            T.append([(-a, y + 0.22), (0, y - 0.12), (a, y + 0.22)])
        for x, y in ((-0.5, -0.75), (0.5, -0.75), (0, -0.78), (-0.78, 0.2), (0.78, 0.2)):
            T.append([(x - 0.06, y), (x + 0.06, y)])
    return T


def emblema(g, datos, el, idx):
    """Cambia la runa del rayo (material Oro, en la cara de adelante y la de atrás del abdomen) por el emblema del
    elemento, sobre la misma superficie (z = f(x, y) ajustada a las cajitas de la runa)."""
    mats = [m["name"] for m in g["materials"]]
    abd = next(x for x in g["meshes"] if x["name"] == "Abdomen")
    oro = next(p for p in abd["primitives"] if mats[p.get("material", 0)] == "Oro")
    C = np.asarray(datos[oro["attributes"]["POSITION"]], np.float64).reshape(-1, 24, 3).mean(1)
    abd["primitives"] = [p for p in abd["primitives"] if p is not oro]
    tipo = ARANAS[el]["emblema"]
    contorno = ARANAS[el].get("contorno")
    mo = Modelo("tmp")
    mo.bisel = 0.0
    mo.pieza("Abdomen", (0, 0, 0))
    for signo in (1, -1):                                      # cara de adelante (+z) y de atrás (-z)
        D = C[C[:, 2] * signo > 0]
        X, Y, Z = D[:, 0], D[:, 1], D[:, 2]
        A = np.c_[np.ones_like(X), X, Y, X * X, Y * Y, X * Y]
        k, *_ = np.linalg.lstsq(A, Z, rcond=None)

        def sup(x, y):
            z = k[0] + k[1] * x + k[2] * y + k[3] * x * x + k[4] * y * y + k[5] * x * y
            dzdx = k[1] + 2 * k[3] * x + k[5] * y
            dzdy = k[2] + 2 * k[4] * y + k[5] * x
            n = np.array([-dzdx, -dzdy, 1.0]) * signo
            return np.array([x, y, z]), n / np.linalg.norm(n)

        def viga(a, b, ancho, col, alto, grosor, mat):
            pa, na = sup(*a)
            pb, nb = sup(*b)
            n = (na + nb) / 2
            pa, pb = pa + na * alto, pb + nb * alto
            d = pb - pa
            if np.linalg.norm(d) < 1e-5:
                return
            e = d / np.linalg.norm(d) * ancho * 0.5               # se alarga medio grosor: sin huecos en las uniones
            mo.viga(pa - e, pb + e, ancho, grosor, col, punta=1.0, arriba=n, mat=mat, bisel=0)

        def poner(a, b, ancho, col):
            viga(a, b, ancho, col, 0.0035, 0.007, "Oro")
            if contorno:                                       # borde oscuro, más ancho y más bajo que el trazo
                viga(a, b, ancho + 0.0075, contorno, 0.0022, 0.0048, "Amatista")

        if tipo != "manchas":                                  # el marco de arriba y de abajo, como la runa original
            for y in (0.034, 0.172):
                poner((-0.098, y), (0.098, y), 0.009, (255, 255, 255))
                for x in (-0.098, 0.098):
                    poner((x, y), (x, y - 0.016 if y > 0.1 else y + 0.016), 0.009, (255, 255, 255))
        cx, cy, s = 0.0, 0.103, 0.058
        for trazo in _trazos(tipo):
            pts = [(cx + u * s * (1.25 if tipo in ("ojo", "copo") else 1.0) * signo, cy + v * s) for u, v in trazo]
            for a, b in zip(pts, pts[1:]):
                poner(a, b, 0.0105 if tipo != "manchas" else 0.015, (255, 255, 255))
    dl.agregar_geometria(g, datos, abd, mo, idx)


# ---------------------------------------------------------------------------- efectos
def _particula(mo, rnd, el, p, k, escala=1.0):
    tipo = gf.FX[el]["tipo"]
    d = gf._dir(rnd)
    if tipo == "llama":
        capa = ("Fx_media", "Fx_borde", "Fx_centro")[k % 3]
        gf._lengua(mo, rnd, p, d, rnd.uniform(0.022, 0.04) * escala, rnd.uniform(0.006, 0.01) * escala,
                   gf._c(el, capa), capa)
    elif tipo == "luz":
        if k % 2 == 0:
            gf._destello(mo, rnd, p, rnd.uniform(0.008, 0.014) * escala, gf._c(el, "Fx_centro"), "Fx_centro")
        else:
            gf._haz(mo, rnd, p, p + d * rnd.uniform(0.02, 0.035) * escala, 0.0032 * escala, gf._c(el, "Fx_media"),
                    "Fx_media")
    else:
        capa = "Fx_centro" if k % 3 else "Fx_media"
        gf._copo_fx(mo, rnd, p, rnd.uniform(0.009, 0.015) * escala, gf._c(el, capa), capa)


def _chorro(mo, rnd, el, ramas):
    """Lo que reemplaza a un rayo de 12 cm hacia +Y: llamas que suben, un rayo de luz o una ráfaga de copos."""
    tipo = gf.FX[el]["tipo"]
    if tipo == "llama":
        for k in range(5):
            y = 0.012 + 0.022 * k
            capa = ("Fx_media", "Fx_borde", "Fx_centro")[k % 3]
            d = np.array([rnd.uniform(-0.35, 0.35), 1.0, rnd.uniform(-0.35, 0.35)])
            gf._lengua(mo, rnd, (rnd.uniform(-0.004, 0.004), y, rnd.uniform(-0.004, 0.004)), d / np.linalg.norm(d),
                       rnd.uniform(0.03, 0.05), rnd.uniform(0.008, 0.013), gf._c(el, capa), capa)
        if ramas:
            for k in range(3):
                d = gf._dir(rnd, (0, 1.0, 0))
                gf._lengua(mo, rnd, (0, 0.04 + 0.025 * k, 0), d, 0.03, 0.008, gf._c(el, "Fx_borde"), "Fx_borde")
    elif tipo == "luz":
        gf._haz(mo, rnd, (0, 0, 0), (0, 0.122, 0), 0.0045, gf._c(el, "Fx_centro"), "Fx_centro")
        gf._haz(mo, rnd, (0, 0.01, 0), (0, 0.11, 0), 0.009, gf._c(el, "Fx_media"), "Fx_media")
        gf._destello(mo, rnd, (0, 0.122, 0), 0.016, gf._c(el, "Fx_centro"), "Fx_centro")
        if ramas:
            for k in range(3):
                p = np.array([0, 0.03 + 0.03 * k, 0])
                gf._haz(mo, rnd, p, p + gf._dir(rnd, (0, 0.6, 0)) * 0.035, 0.003, gf._c(el, "Fx_media"), "Fx_media")
    else:
        for k in range(5):
            capa = "Fx_centro" if k % 2 else "Fx_media"
            gf._copo_fx(mo, rnd, (rnd.uniform(-0.01, 0.01), 0.012 + 0.026 * k, rnd.uniform(-0.01, 0.01)),
                        rnd.uniform(0.011, 0.018), gf._c(el, capa), capa)
        gf._haz(mo, rnd, (0, 0, 0), (0, 0.11, 0), 0.003, gf._c(el, "Fx_media"), "Fx_media")
        if ramas:
            for k in range(3):
                gf._copo_fx(mo, rnd, gf._dir(rnd) * 0.02 + np.array([0, 0.05 + 0.02 * k, 0]), 0.01,
                            gf._c(el, "Fx_centro"), "Fx_centro")


def efectos(g, datos, el, idx):
    mats = [m["name"] for m in g["materials"]]
    semilla = gf.SEMILLAS[el]
    for i, nm in enumerate(ARCOS):                             # rayos de los colmillos, las patas y los ataques
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        ramas = any(mats[p.get("material", 0)] == "Azul" for p in malla["primitives"])
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        _chorro(mo, random.Random(semilla * 100 + i), el, ramas)
        malla["primitives"] = []
        dl.agregar_geometria(g, datos, malla, mo, idx)
    for i, nm in enumerate(CHISPAS):                           # chispitas: brasas, destellos o copos
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        rnd = random.Random(semilla * 1000 + i)
        tipo = gf.FX[el]["tipo"]
        capa = "Fx_centro" if i % 2 else "Fx_media"
        if tipo == "llama":
            gf._chispa(mo, rnd, (0, 0, 0), 0.006, gf._c(el, capa), capa)
            gf._lengua(mo, rnd, (0, -0.002, 0), (0, 1.0, 0), 0.016, 0.005, gf._c(el, "Fx_media"), "Fx_media")
        elif tipo == "luz":
            gf._destello(mo, rnd, (0, 0, 0), 0.011, gf._c(el, "Fx_centro"), "Fx_centro")
        else:
            gf._copo_fx(mo, rnd, (0, 0, 0), 0.012, gf._c(el, capa), capa)
        malla["primitives"] = []
        dl.agregar_geometria(g, datos, malla, mo, idx)
    for i, nm in enumerate(CORONAS):                           # descargas del lomo: hilos suavizados y chispas
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        pts = []
        for p in malla["primitives"]:
            if mats[p.get("material", 0)] == "Relampago":
                Q, N = dl.suavizar(_sin_indices(datos, p), ge.VUELTAS[el])
                ge._poner(g, datos, p, Q, N)
                pts += list(Q.reshape(-1, 36, 3).mean(1)[::2])
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        rnd = random.Random(semilla * 10 + i)
        for k, p in enumerate(pts):
            _particula(mo, rnd, el, np.asarray(p), k)
        dl.agregar_geometria(g, datos, malla, mo, idx)


def quitar_efectos(g):
    for n in g["nodes"]:
        if n.get("name", "") in ARCOS + CHISPAS + CORONAS and "mesh" in n:
            del n["mesh"]                                      # el nodo queda: sus pistas y el sonido.gd lo usan


def convertir(entrada, salida, el):
    g, datos = dl.cargar(entrada)
    recolorear(g, datos, el)
    brillos(g, el)
    mats = [m["name"] for m in g["materials"]]
    idx = {"Oro": mats.index("Oro"), "Amatista": mats.index("Amatista")}
    if el == "normal":
        quitar_efectos(g)
    else:
        idx.update(gf.materiales(g, el))
        efectos(g, datos, el, idx)
    emblema(g, datos, el, idx)
    g["nodes"][g["scenes"][0]["nodes"][0]]["name"] = ARANAS[el]["nombre"].replace(" ", "_").replace("ñ", "n")
    g["asset"]["generator"] = "gatos-vs-perros arana_elementos.py (%s)" % el
    dl.guardar(salida, g, datos)
    return salida


def archivo(el):
    return "Arana_%s.glb" % el.capitalize()


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    for el in (sys.argv[3:] or list(ARANAS)):
        r = convertir(entrada, os.path.join(carpeta, archivo(el)), el)
        print("ok", el, r, os.path.getsize(r) // 1024, "KB")
