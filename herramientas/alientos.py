"""Alientos de cada elemento para los dragones hechos desde el Dragón del Trueno.

El Trueno dispara su aliento con estas piezas de la cabeza (todas en metros, hacia +Z desde la boca):
  Relampago0-2  tres rayos de ~1 m que se turnan para titilar      -> el chorro principal
  Vortice0-2    tres espirales alrededor del rayo                  -> brasas / chispas / copos
  Estallido0-1  estallido que viaja hasta la punta                 -> explosión del elemento
  Nucleo        el núcleo que crece en la boca mientras carga      -> bola del elemento
Las animaciones (Aliento, Aliento_aereo, Descarga) no se tocan: solo cambia la forma de esas piezas, así que
aparecen en el mismo momento y titilan igual. Lo único que se ajusta es cuánto se angostan al titilar (la raíz
de su escala en X e Y), para que el chorro se vea continuo y potente.

  fuego     llamarada de lenguas (centro amarillo, medio naranja, borde rojo)
  oscuridad llama morada con lenguas negras de sombra
  tierra    llama verde con trozos de roca
  hielo     aliento helado: chorro blanco, esquirlas y cristales, copos de nieve y vaho semitransparente
"""
import math, random
import numpy as np

from bloques_3d import Modelo, _lin

COLORES = {   # centro, medio, borde (sRGB, fuerza) y lo que no brilla (humo / roca / vaho)
    "fuego": {"centro": ((255, 232, 140), 6.0), "media": ((255, 116, 20), 5.5), "borde": ((228, 36, 8), 4.8),
              "humo": (34, 22, 18)},
    "oscuridad": {"centro": ((226, 170, 255), 6.5), "media": ((140, 50, 255), 5.0), "borde": ((78, 16, 176), 3.8),
                  "humo": (14, 6, 22)},
    "tierra": {"centro": ((214, 255, 150), 6.0), "media": ((112, 240, 40), 5.0), "borde": ((40, 170, 20), 4.0),
               "humo": (96, 72, 44)},
    "hielo": {"centro": ((236, 252, 255), 6.0), "media": ((164, 232, 255), 4.0), "borde": ((92, 172, 255), 3.0),
              "niebla": (226, 246, 255)},
}

LARGO = 1.45            # metros
RADIO = 0.42


def _perp(d, rnd):
    v = np.array([rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)])
    v -= d * np.dot(v, d)
    n = np.linalg.norm(v)
    return v / n if n > 1e-6 else np.array([0.0, 1.0, 0.0])


def _radio(z):
    return 0.035 + (RADIO - 0.035) * (max(0.0, z) / LARGO) ** 0.85


def _lengua(m, rnd, p0, d, L, w, col, mat):
    """Lengua de fuego: dos tramos que se curvan un poco y terminan en punta."""
    d = d / np.linalg.norm(d)
    lado = _perp(d, rnd)
    p1 = p0 + d * L * 0.5 + lado * L * rnd.uniform(-0.12, 0.12)
    p2 = p0 + d * L + lado * L * rnd.uniform(-0.2, 0.2) + np.array([0, 1.0, 0]) * L * 0.08
    m.cuerno([p0, p1, p2], w, w * 0.75, col, arriba=_perp(d, rnd), mat=mat)


def llamarada(m, rnd, el, n=110):
    c = COLORES[el]
    capas = (("Llama_centro", c["centro"][0], 0.0, 0.32), ("Llama_media", c["media"][0], 0.3, 0.68),
             ("Llama_borde", c["borde"][0], 0.62, 1.0))
    # chorro continuo desde la boca
    for k in range(4):
        a = math.tau * k / 4 + rnd.uniform(-0.3, 0.3)
        q = np.array([math.cos(a), math.sin(a), 0.0]) * 0.012
        m.cuerno([q, np.array([q[0] * 2, q[1] * 2, LARGO * 0.45]), np.array([q[0] * 3, q[1] * 3 + 0.03, LARGO * 0.8])],
                 0.075, 0.06, c["centro"][0], mat="Llama_centro")
    for i in range(n):
        nombre, col, f0, f1 = capas[0 if i < n * 0.3 else (1 if i < n * 0.68 else 2)]
        z = LARGO * rnd.uniform(0.02, 0.82) ** (1.3 if nombre == "Llama_centro" else 0.9)
        a = rnd.uniform(0, math.tau)
        f = rnd.uniform(f0, f1)
        r = _radio(z) * f
        p0 = np.array([math.cos(a) * r, math.sin(a) * r, z])
        abre = 0.25 + 0.6 * f                                  # los de afuera se abren más
        d = np.array([math.cos(a) * abre * 0.5, math.sin(a) * abre * 0.5 + 0.08, 1.0])
        L = rnd.uniform(0.16, 0.34) * (1.3 if nombre == "Llama_centro" else 1.0) * (0.7 + z / LARGO)
        w = rnd.uniform(0.05, 0.09) * (0.6 + 1.1 * z / LARGO)
        _lengua(m, rnd, p0, d, L, w, col, nombre)
    if el == "oscuridad":                                       # lenguas negras de sombra por fuera
        for i in range(36):
            z = LARGO * rnd.uniform(0.15, 0.95)
            a = rnd.uniform(0, math.tau)
            r = _radio(z) * rnd.uniform(0.75, 1.1)
            p0 = np.array([math.cos(a) * r, math.sin(a) * r, z])
            d = np.array([math.cos(a) * 0.45, math.sin(a) * 0.45 + 0.1, 1.0])
            _lengua(m, rnd, p0, d, rnd.uniform(0.16, 0.3), rnd.uniform(0.07, 0.12), c["humo"], "Humo")
    if el == "fuego_con_humo":                                  # (humo en la punta: parecía piedras negras)
        for i in range(10):
            z = LARGO * rnd.uniform(0.85, 1.05)
            a = rnd.uniform(0, math.tau)
            r = _radio(z) * rnd.uniform(0.3, 0.9)
            p = np.array([math.cos(a) * r, math.sin(a) * r + 0.05, z])
            s = rnd.uniform(0.05, 0.1)
            d = _perp(np.array([0, 0, 1.0]), rnd)
            m.viga(p - d * s, p + d * s, s * 1.4, s * 1.3, c["humo"], punta=0.8, arriba=_perp(d, rnd), mat="Humo")
    if el == "tierra":                                          # trozos de roca que vuelan en la llama
        for i in range(12):
            z = LARGO * rnd.uniform(0.2, 0.95)
            a = rnd.uniform(0, math.tau)
            r = _radio(z) * rnd.uniform(0.2, 0.9)
            p = np.array([math.cos(a) * r, math.sin(a) * r, z])
            s = rnd.uniform(0.025, 0.05)
            d = _perp(np.array([0, 0, 1.0]), rnd)
            col = ((96, 72, 44), (128, 112, 88), (150, 140, 118))[i % 3]
            m.viga(p - d * s, p + d * s, s * 1.5, s * 1.3, col, punta=0.75, arriba=_perp(d, rnd), mat="Humo")


def _cristal(m, rnd, p, d, L, w, col, mat):
    """Cristal de hielo alargado con las dos puntas afiladas."""
    d = d / np.linalg.norm(d)
    arriba = _perp(d, rnd)
    m.viga(p, p + d * L * 0.62, w, w, col, punta=0.0, arriba=arriba, mat=mat)
    m.viga(p, p - d * L * 0.38, w, w, col, punta=0.0, arriba=arriba, mat=mat)


def _copo(m, p, r, col, mat, giro):
    for k in range(3):
        a = giro + k * math.pi / 3
        d = np.array([math.cos(a), math.sin(a), 0.0])
        m.viga(p - d * r, p + d * r, r * 0.22, r * 0.12, col, punta=1.0, arriba=np.array([0, 0, 1.0]), mat=mat)


def aliento_hielo(m, rnd, n=80):
    c = COLORES["hielo"]
    for k in range(5):                                         # chorro helado desde la boca
        a = math.tau * k / 5
        q = np.array([math.cos(a), math.sin(a), 0.0]) * 0.015
        m.viga(q, np.array([q[0] * 4, q[1] * 4, LARGO * (0.7 + 0.06 * k)]), 0.05, 0.05, c["centro"][0], punta=0.0,
               arriba=np.array([0, 1.0, 0]), mat="Llama_centro")
    for i in range(n):                                         # esquirlas y cristales
        z = LARGO * rnd.uniform(0.05, 0.98) ** 0.85
        a = rnd.uniform(0, math.tau)
        f = rnd.uniform(0, 1)
        r = _radio(z) * f
        p = np.array([math.cos(a) * r, math.sin(a) * r, z])
        d = np.array([math.cos(a) * 0.35 * f, math.sin(a) * 0.35 * f, 1.0])
        if f < 0.4:
            nombre, col = "Llama_centro", c["centro"][0]
        elif f < 0.75:
            nombre, col = "Llama_media", c["media"][0]
        else:
            nombre, col = "Llama_borde", c["borde"][0]
        _cristal(m, rnd, p, d, rnd.uniform(0.07, 0.16) * (0.7 + z / LARGO), rnd.uniform(0.018, 0.035), col, nombre)
    for i in range(16):                                        # copos de nieve
        z = LARGO * rnd.uniform(0.2, 1.0)
        a = rnd.uniform(0, math.tau)
        r = _radio(z) * rnd.uniform(0.3, 1.0)
        _copo(m, np.array([math.cos(a) * r, math.sin(a) * r, z]), rnd.uniform(0.025, 0.045), c["centro"][0],
              "Llama_centro", rnd.uniform(0, math.pi))
    for i in range(26):                                        # vaho helado (semitransparente)
        z = LARGO * rnd.uniform(0.1, 1.02)
        a = rnd.uniform(0, math.tau)
        r = _radio(z) * rnd.uniform(0.0, 0.85)
        p = np.array([math.cos(a) * r, math.sin(a) * r, z])
        s = 0.04 + 0.12 * z / LARGO
        d = _perp(np.array([0, 0, 1.0]), rnd)
        m.viga(p - d * s, p + d * s, s * 1.8, s * 1.6, c["niebla"], punta=0.85, arriba=_perp(d, rnd), mat="Niebla")


def brasas(m, rnd, el, mat):
    """Lo que acompaña al chorro (reemplaza las espirales): brasas, chispas o copos y trocitos de hielo."""
    col = COLORES[el]["media"][0]
    for i in range(46):
        z = LARGO * rnd.uniform(0.05, 1.0)
        a = rnd.uniform(0, math.tau)
        r = _radio(z) * rnd.uniform(0.6, 1.25)
        p = np.array([math.cos(a) * r, math.sin(a) * r + 0.03, z])
        if el == "hielo":
            if i % 3 == 0:
                _copo(m, p, rnd.uniform(0.018, 0.03), col, mat, rnd.uniform(0, math.pi))
            else:
                _cristal(m, rnd, p, np.array([math.cos(a) * 0.3, math.sin(a) * 0.3, 1.0]), rnd.uniform(0.04, 0.08),
                         rnd.uniform(0.012, 0.02), col, mat)
            continue
        s = rnd.uniform(0.01, 0.022)
        d = np.array([math.cos(a) * 0.3, math.sin(a) * 0.3 + 0.25, 1.0])
        d /= np.linalg.norm(d)
        m.viga(p, p + d * s * rnd.uniform(2.5, 5.0), s, s, col, punta=0.0, arriba=_perp(d, rnd), mat=mat)


def estallido(m, rnd, el, n=44):
    """Explosión del elemento en la punta: lenguas (o cristales) en todas direcciones."""
    c = COLORES[el]
    for i in range(n):
        d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)])
        d /= np.linalg.norm(d)
        capa = ("Llama_centro", "Llama_media", "Llama_borde")[i % 3]
        col = c[{"Llama_centro": "centro", "Llama_media": "media", "Llama_borde": "borde"}[capa]][0]
        L = rnd.uniform(0.1, 0.24) * (0.7 if capa == "Llama_centro" else 1.0)
        p0 = d * rnd.uniform(0.0, 0.04)
        if el == "hielo":
            _cristal(m, rnd, p0 + d * L * 0.45, d, L, rnd.uniform(0.02, 0.035), col, capa)
        else:
            _lengua(m, rnd, p0, d, L, rnd.uniform(0.04, 0.07), col, capa)
    if el == "hielo":
        for i in range(10):
            d = _perp(np.array([0, 0, 1.0]), rnd)
            p = np.array([rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(-0.06, 0.06)])
            s = rnd.uniform(0.05, 0.09)
            m.viga(p - d * s, p + d * s, s * 1.7, s * 1.5, c["niebla"], punta=0.85, arriba=_perp(d, rnd), mat="Niebla")


def nucleo(m, rnd, el):
    """La bola que crece en la boca mientras carga."""
    c = COLORES[el]
    m.bloque((0, 0, 0), (0.05, 0.05, 0.05), c["centro"][0], rot=(45, 45, 0), mat="Llama_centro", bisel=0)
    for i in range(18):
        d = np.array([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)])
        d /= np.linalg.norm(d)
        capa = "Llama_media" if i % 2 else "Llama_borde"
        col = c["media" if i % 2 else "borde"][0]
        if el == "hielo":
            _cristal(m, rnd, d * 0.03, d, rnd.uniform(0.04, 0.07), 0.014, col, capa)
        else:
            _lengua(m, rnd, d * 0.01, d, rnd.uniform(0.04, 0.07), 0.025, col, capa)


# ---------------------------------------------------------------------------- aplicar al glb
def materiales(g, el):
    """Agrega los materiales del aliento y devuelve {nombre: índice}."""
    c = COLORES[el]
    idx = {}
    for nombre, clave in (("Llama_centro", "centro"), ("Llama_media", "media"), ("Llama_borde", "borde")):
        col, fuerza = c[clave]
        lin = list(_lin(col))
        g["materials"].append({"name": nombre, "doubleSided": True,
                               "pbrMetallicRoughness": {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.5},
                               "emissiveFactor": lin,
                               "extensions": {"KHR_materials_emissive_strength": {"emissiveStrength": fuerza}}})
        idx[nombre] = len(g["materials"]) - 1
    if "humo" in c:
        g["materials"].append({"name": "Humo", "doubleSided": True,
                               "pbrMetallicRoughness": {"baseColorFactor": list(_lin(c["humo"])) + [1], "metallicFactor": 0,
                                                        "roughnessFactor": 0.9}})
        idx["Humo"] = len(g["materials"]) - 1
    if "niebla" in c:
        lin = list(_lin(c["niebla"]))
        g["materials"].append({"name": "Niebla", "doubleSided": True, "alphaMode": "BLEND",
                               "pbrMetallicRoughness": {"baseColorFactor": lin + [0.32], "metallicFactor": 0, "roughnessFactor": 0.9},
                               "emissiveFactor": [x * 0.45 for x in lin]})
        idx["Niebla"] = len(g["materials"]) - 1
    return idx


def aplicar(g, datos, el, agregar_geometria):
    """Cambia las piezas del aliento del glb por las del elemento."""
    idx = materiales(g, el)
    mats = [m["name"] for m in g["materials"]]
    semilla = {"fuego": 11, "oscuridad": 23, "tierra": 37, "hielo": 53}[el]
    hechas = []
    for k, nm in enumerate(("Relampago0", "Relampago1", "Relampago2", "Vortice0", "Vortice1", "Vortice2",
                            "Estallido0", "Estallido1", "Nucleo")):
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mat_original = malla["primitives"][0].get("material", 0)
        rnd = random.Random(semilla * 100 + k)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        if nm.startswith("Relampago"):
            if el == "hielo":
                aliento_hielo(mo, rnd)
            else:
                llamarada(mo, rnd, el)
        elif nm.startswith("Vortice"):
            brasas(mo, rnd, el, "Original")
        elif nm.startswith("Estallido"):
            estallido(mo, rnd, el)
        else:
            nucleo(mo, rnd, el)
        malla["primitives"] = []
        agregar_geometria(g, datos, malla, mo, dict(idx, Original=mat_original))
        hechas.append(nm)
    # que el chorro no se angoste tanto al titilar: raíz de la escala en X e Y (Z, el largo, igual)
    nodos = {i: n.get("name") for i, n in enumerate(g["nodes"])}
    tocados = set()
    for an in g["animations"]:
        if an["name"] not in ("Aliento", "Aliento_aereo", "Descarga"):
            continue
        for ch in an["channels"]:
            nm = nodos.get(ch["target"]["node"], "")
            if ch["target"]["path"] != "scale" or not (nm.startswith("Relampago") or nm.startswith("Vortice")):
                continue
            out = an["samplers"][ch["sampler"]]["output"]
            if out in tocados:
                continue
            tocados.add(out)
            S = datos[out]
            for i in range(len(S)):
                for j in (0, 1):
                    if S[i, j] > 1e-4:
                        S[i, j] = math.sqrt(S[i, j])
    return hechas
