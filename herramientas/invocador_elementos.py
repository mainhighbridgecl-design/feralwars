"""Invocadores de luz, fuego, oscuridad, hielo y tierra, hechos desde el Invocador del Trueno (sin versión normal).

El Invocador del Trueno (Invocador_Animado.glb, del usuario) es del mismo autor que el grifo: 90 nodos rígidos,
41 animaciones (con Baile_del_trueno), el cuerpo en "Obsidiana" con 12 colores por vértice (túnica morada, azul
marino y oro) y los mismos materiales que brillan ("Relampago", "Azul", "Ojo"). Tiene:
  - túnica (Manto, Falda0-11, Estola, Pecho, Capa/Cola, Brazo/Manga), Cabeza con capucha y astas de oro, manos y
    Baston con una bola de rayos en la punta (Foco);
  - una nube de tormenta a su lado (Nube, con rayos adentro: Cumulus) que siempre deja caer un rayo (Arco2);
  - una corona de 7 piedras con runas detrás (Sello0-6) unidas por rayos (Puente0-5);
  - rayos que brillan: Mirada (ojos), Lucero (frente), CargaD/CargaI (manos);
  - los mismos efectos de ataque que el grifo (Arco, Orbe, Impacto, Onda, Aguja, Escudo), con las mismas medidas.

Por elemento: colores por zona, brillos, los rayos suavizados en hilos, la bola del bastón cambiada por una bola del
elemento y los efectos de los ataques de grifo_efectos.py.

Uso: python3 herramientas/invocador_elementos.py <Invocador_Animado.glb> <carpeta de salida> [elementos]
"""
import os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import grifo_elementos as ge
import grifo_efectos as gf
from bloques_3d import Modelo, _lin

# los 12 colores del Invocador del Trueno (sRGB) y su papel
ORIGINAL = {
    (7, 7, 31): "E", (19, 20, 50): "D", (32, 34, 65): "A", (52, 50, 76): "S", (2, 2, 19): "J",
    (50, 14, 86): "P0", (87, 31, 140): "P1", (122, 56, 178): "P2",
    (237, 171, 65): "F", (255, 227, 153): "G", (165, 98, 33): "H", (9, 88, 186): "Z",
}
ZONA = {"Nube": "nube", "Baston": "cuerpo", "Cabeza": "cuerpo"}
for _n in ["Manto", "Estola", "Pecho", "BrazoD", "BrazoI", "MangaD", "MangaI", "AntebrazoD", "AntebrazoI", "ManoD",
           "ManoI", "Bota-1", "Bota1"] + ["Falda%d" % i for i in range(12)] + ["Dedo%d" % i for i in range(5)] + \
          ["Capa%d" % i for i in range(7)] + ["Cola%d_%d" % (i, j) for i in range(7) for j in (1, 2)]:
    ZONA[_n] = "cuerpo"
for _i in range(7):
    ZONA["Sello%d" % _i] = "sello"
for _i in range(3):
    ZONA["Impacto%d" % _i] = "escombro"
for _i in range(5):
    ZONA["Aguja%d" % _i] = "dardo"


def _base(e, d, a, s):
    return {"E": e, "D": d, "A": a, "S": s}


INVOCADORES = {
    "fuego": {
        "nombre": "Invocador del Fuego", "texto": "invocador del fuego: túnica carmesí y anaranjada con oro de brasa, "
                                                  "nube de humo y brasas, piedras de obsidiana con runas encendidas",
        "base": _base((12, 8, 8), (26, 16, 14), (44, 26, 22), (70, 46, 40)),
        "tunica": {"P0": (96, 14, 10), "P1": (168, 30, 16), "P2": (220, 70, 24)},
        "oro": {"F": (255, 160, 40), "G": (255, 214, 120), "H": (190, 90, 20)}, "Z": (255, 80, 20), "J": (10, 4, 4),
        "nube": _base((20, 14, 14), (34, 26, 24), (52, 40, 36), (80, 62, 54)),
        "sello": {"A": (36, 22, 20), "S": (60, 40, 34), "G": (255, 150, 40), "F": (255, 100, 20)},
        "escombro": {"E": (38, 28, 26)}, "dardo": {"G": (255, 150, 40)},
    },
    "luz": {
        "nombre": "Invocador de la Luz", "texto": "invocador de la luz: túnica blanca y marfil con paneles de oro "
                                                  "pálido, pecho y guantes dorados, nube de luz y piedras de mármol "
                                                  "con runas de oro",
        "base": _base((96, 70, 36), (150, 116, 64), (198, 162, 98), (222, 198, 150)),
        "tunica": {"P0": (236, 208, 146), "P1": (250, 246, 236), "P2": (255, 255, 250)},
        "oro": {"F": (226, 170, 60), "G": (255, 226, 140), "H": (176, 120, 40)}, "Z": (255, 200, 90), "J": (110, 84, 50),
        "nube": _base((196, 180, 150), (230, 220, 198), (248, 242, 230), (255, 252, 244)),
        "sello": {"A": (242, 236, 222), "S": (222, 212, 192), "G": (226, 170, 60), "F": (206, 150, 44)},
        "escombro": {"E": (240, 222, 176)}, "dardo": {"G": (255, 230, 160)},
    },
    "oscuridad": {
        "nombre": "Invocador de la Oscuridad", "texto": "invocador de la oscuridad: túnica negra y violeta con ribetes "
                                                        "de sangre, nube negra, piedras negras con runas rojas",
        "base": _base((6, 4, 8), (14, 10, 18), (24, 18, 30), (40, 30, 50)),
        "tunica": {"P0": (20, 8, 24), "P1": (44, 14, 52), "P2": (78, 24, 92)},
        "oro": {"F": (200, 24, 36), "G": (255, 64, 64), "H": (120, 12, 24)}, "Z": (255, 30, 40), "J": (4, 2, 6),
        "nube": _base((8, 6, 12), (18, 12, 24), (30, 22, 40), (50, 36, 64)),
        "sello": {"A": (20, 14, 26), "S": (36, 26, 46), "G": (255, 50, 50), "F": (200, 24, 36)},
        "escombro": {"E": (30, 22, 38)}, "dardo": {"G": (70, 40, 100)},
    },
    "hielo": {
        "nombre": "Invocador del Hielo", "texto": "invocador del hielo: túnica de paneles azul hielo y blancos con "
                                                  "ribetes de escarcha, pecho y guantes azul profundo, nube de nieve y "
                                                  "piedras de hielo con runas blancas",
        "base": _base((22, 40, 74), (40, 74, 122), (66, 114, 172), (108, 156, 206)),
        "tunica": {"P0": (110, 172, 226), "P1": (212, 234, 252), "P2": (246, 252, 255)},
        "oro": {"F": (168, 226, 255), "G": (240, 252, 255), "H": (84, 146, 206)}, "Z": (110, 220, 255), "J": (20, 34, 62),
        "nube": _base((150, 172, 200), (196, 214, 234), (226, 238, 250), (246, 250, 255)),
        "sello": {"A": (164, 206, 238), "S": (206, 232, 250), "G": (255, 255, 255), "F": (120, 206, 250)},
        "escombro": {"E": (222, 238, 252)}, "dardo": {"G": (226, 246, 255)},
    },
    "tierra": {
        "nombre": "Invocador de la Tierra", "texto": "invocador de la tierra: túnica verde musgo y café con ámbar, "
                                                     "nube de polvo, piedras de arenisca con runas de jade",
        "base": _base((30, 22, 12), (52, 38, 22), (78, 58, 34), (112, 88, 58)),
        "tunica": {"P0": (40, 64, 26), "P1": (74, 112, 44), "P2": (112, 152, 64)},
        "oro": {"F": (214, 140, 32), "G": (250, 196, 80), "H": (150, 94, 28)}, "Z": (60, 255, 90), "J": (20, 14, 8),
        "nube": _base((90, 70, 46), (130, 104, 72), (170, 142, 104), (200, 176, 136)),
        "sello": {"A": (120, 96, 66), "S": (150, 124, 88), "G": (150, 236, 110), "F": (214, 140, 32)},
        "escombro": {"E": (110, 92, 70)}, "dardo": {"G": (120, 160, 60)},
    },
}
ADORNOS = ("Mirada", "Lucero", "CargaD", "CargaI", "Cumulus") + tuple("Puente%d" % i for i in range(6))


def recolorear(g, datos, el):
    cfg = INVOCADORES[el]
    general = dict(cfg["base"], **cfg["tunica"], **cfg["oro"], Z=cfg["Z"], J=cfg["J"])
    mats = [m["name"] for m in g["materials"]]
    for m in g["meshes"]:
        zona = ZONA.get(m["name"])
        if zona is None:
            continue
        tabla = dict(general)
        if zona in ("nube", "sello", "escombro", "dardo"):
            tabla.update(cfg[zona])
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"] or mats[p.get("material", 0)] != "Obsidiana":
                continue
            C = datos[p["attributes"]["COLOR_0"]]
            for k in range(len(C)):
                papel = ORIGINAL.get(ge.a_srgb(C[k]))
                if papel in tabla:
                    C[k, :3] = _lin(tabla[papel])


def adornos(g, datos, el):
    for m in g["meshes"]:
        if m["name"] not in ADORNOS:
            continue
        for p in m["primitives"]:
            P = datos[p["attributes"]["POSITION"]]
            if "indices" in p:
                P = P[datos[p["indices"]].ravel()]
            Q, N = dl.suavizar(np.asarray(P, np.float64), ge.VUELTAS[el])
            ge._poner(g, datos, p, Q, N)


def _bola_del_baston(mo, rnd, el):
    """Bola de la punta del bastón: centro blanco del tamaño del original y, alrededor, lenguas de llama cortas, rayos
    de luz con un destello o copos en una bruma (según el elemento)."""
    tipo = gf.FX[el]["tipo"]
    c = lambda capa: gf._c(el, capa)
    gf._bola1(mo, (0, 0, 0), 0.21, "Fx_centro", c("Fx_centro"))
    if tipo == "llama":
        for i in range(40):
            d = gf._dir(rnd)
            capa = ("Fx_media", "Fx_borde")[i % 2]
            gf._lengua(mo, rnd, d * 0.12, d, rnd.uniform(0.18, 0.3), rnd.uniform(0.05, 0.08), c(capa), capa)
    elif tipo == "luz":
        gf._bola(mo, (0, 0, 0), 0.36)
        gf._destello(mo, rnd, (0, 0, 0), 0.52, c("Fx_centro"), "Fx_centro")
        for i in range(18):
            d = gf._dir(rnd)
            gf._haz(mo, rnd, d * 0.16, d * rnd.uniform(0.4, 0.52), 0.028, c("Fx_media"), "Fx_media")
    else:                                                        # nieve
        gf._bola(mo, (0, 0, 0), 0.38)
        gf._copos_en(mo, rnd, el, [gf._dir(rnd) * rnd.uniform(0.27, 0.42) for _ in range(10)], 0.06, 0.1)
        for i in range(12):
            gf._chispa(mo, rnd, gf._dir(rnd) * rnd.uniform(0.25, 0.45), 0.02, c("Fx_media"), "Fx_media")


def foco(g, datos, el):
    """La bola de la punta del bastón pasa al elemento. La original es un disco plano (centro "Ojo", aro "Azul" y
    rayitos "Relampago"); acá se cambia toda por una bola redonda del elemento del mismo tamaño."""
    idx = {m["name"]: i for i, m in enumerate(g["materials"]) if m["name"].startswith("Fx_")}
    malla = next(x for x in g["meshes"] if x["name"] == "Foco")
    malla["primitives"] = []
    mo = Modelo("tmp")
    mo.bisel = 0.0
    mo.pieza("Foco", (0, 0, 0))
    _bola_del_baston(mo, random.Random(gf.SEMILLAS[el] * 100 + 77), el)
    dl.agregar_geometria(g, datos, malla, mo, idx)


def convertir(entrada, salida, el):
    g, datos = dl.cargar(entrada)
    recolorear(g, datos, el)
    ge.brillos(g, el)
    adornos(g, datos, el)
    gf.aplicar(g, datos, el)                                   # efectos de los ataques (agrega los materiales Fx_*)
    foco(g, datos, el)
    g["nodes"][g["scenes"][0]["nodes"][0]]["name"] = INVOCADORES[el]["nombre"].replace(" ", "_")
    g["asset"]["generator"] = "gatos-vs-perros invocador_elementos.py (%s)" % el
    dl.guardar(salida, g, datos)
    return salida


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    for el in (sys.argv[3:] or list(INVOCADORES)):
        r = convertir(entrada, os.path.join(carpeta, "Invocador_%s_Animado.glb" % el.capitalize()), el)
        print("ok", el, r, os.path.getsize(r) // 1024, "KB")
