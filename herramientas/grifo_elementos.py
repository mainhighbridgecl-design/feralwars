"""Grifos de cada elemento (luz, fuego, oscuridad, hielo, tierra) y el grifo normal, hechos desde el Grifo eléctrico V2.

El grifo eléctrico (Grifo_Animado.glb, del usuario) tiene 91 nodos rígidos y 40 animaciones:
  - cuerpo en el material "Obsidiana" con 12 colores por vértice (todo azul marino, con oro en el pico y las garras);
  - adornos de rayo que brillan (Cicatriz, Fuga, Arista, Garra, Centella, Hombro, Dorso, Tormenta, Pluma, Filo,
    Reverso, Corona, Sien, Crin, Nervio0-6, ColaRayo, ColaRama, ColaPunta): cadenas de cajitas en los materiales
    "Relampago" (azul), "Azul" (chispas) y "Ojo" (el centro blanco; también los ojos);
  - efectos de los ataques, hijos de la raíz y escondidos con escala 0,0002: Arco0-2 (rayo de 3 m hacia +Z: los ojos
    en Mirada_del_trueno, desde el cielo en Tempestad), Orbe0-2 (bola), Impacto0-2 (estallido en el suelo),
    Onda (aro en el suelo), Aguja0-4 (plumas que dispara) y Escudo (esfera de rayos de Barrera).

Por elemento se cambia lo justo, con las mismas piezas y animaciones:
  1. colores del cuerpo por zona (cabeza y cuello de plumas, cuerpo de león, alas, patas de ave, pies);
  2. color y fuerza de los materiales que brillan;
  3. los adornos de rayo se suavizan en hilos (más vueltas = más rectos) o, en el grifo normal, se quitan;
  4. los efectos de los ataques se rehacen del elemento (llamas, luz, nieve, rocas, viento).

Uso: python3 herramientas/grifo_elementos.py <Grifo_Animado.glb> <carpeta de salida> [elementos]
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
from bloques_3d import Modelo, _lin

# ---------------------------------------------------------------------------- 1. colores del cuerpo
# Los 12 colores del grifo eléctrico (sRGB) y su papel.
ORIGINAL = {
    (7, 7, 31): "E", (19, 20, 50): "D", (32, 34, 65): "A", (44, 49, 85): "B", (63, 70, 104): "C",
    (85, 91, 124): "I", (210, 155, 77): "F", (255, 221, 135): "G", (159, 102, 46): "H", (2, 2, 19): "J",
    (120, 31, 60): "K", (199, 79, 96): "L",
}
ZONA = {"Cabeza": "cabeza", "Cuello": "cabeza", "Mandibula": "cabeza", "Lomo": "cuerpo", "AlaD": "alas",
        "AlaI": "alas", "RemigesD": "alas", "RemigesI": "alas", "PielTibiaFrenteD": "patas",
        "PielTibiaFrenteI": "patas", "PieFrenteD": "manos", "PieFrenteI": "manos", "PieTraseraD": "pies",
        "PieTraseraI": "pies", "Cola7": "borla"}
for _n in ("PielMusloFrenteD", "PielMusloFrenteI", "PielMusloTraseraD", "PielMusloTraseraI",
           "PielTibiaTraseraD", "PielTibiaTraseraI") + tuple("Cola%d" % i for i in range(7)):
    ZONA[_n] = "cuerpo"
for _n in ("Impacto0", "Impacto1", "Impacto2"):
    ZONA[_n] = "escombro"
for _n in ("Aguja0", "Aguja1", "Aguja2", "Aguja3", "Aguja4"):
    ZONA[_n] = "dardo"


def _tonos(e, d, a, b, c, i, j=None):
    t = {"E": e, "D": d, "A": a, "B": b, "C": c, "I": i}
    if j:
        t["J"] = j
    return t


GRIFOS = {
    "normal": {
        "nombre": "Grifo", "texto": "grifo normal, sin elemento",
        "cabeza": _tonos((112, 96, 84), (176, 166, 150), (226, 220, 206), (242, 238, 228), (252, 250, 244), (255, 255, 255), (150, 138, 122)),
        "cuerpo": _tonos((70, 44, 20), (118, 78, 36), (164, 114, 56), (188, 138, 70), (208, 162, 94), (224, 184, 118)),
        "alas": _tonos((44, 28, 16), (78, 52, 30), (110, 76, 44), (134, 94, 56), (164, 124, 80), (196, 162, 118)),
        "patas": {"B": (236, 228, 210), "A": (214, 204, 184), "D": (150, 138, 120), "H": (204, 150, 36), "F": (232, 186, 60)},
        "manos": {"A": (214, 166, 52), "B": (188, 142, 40), "F": (46, 38, 32), "G": (84, 74, 64)},
        "pies": {"A": (164, 114, 56), "B": (140, 96, 46), "F": (46, 38, 32), "G": (84, 74, 64)},
        "borla": _tonos((30, 18, 10), (46, 30, 16), (64, 42, 22), (78, 52, 28), (96, 66, 36), (120, 86, 50)),
        "oro": {"F": (226, 170, 40), "G": (250, 212, 96), "H": (180, 128, 30)},
        "alas_oro": {"F": (176, 132, 84), "G": (214, 184, 140)},
        "escombro": {"E": (104, 86, 66)}, "dardo": {"G": (214, 186, 140)},
    },
    "luz": {
        "nombre": "Grifo de luz", "texto": "grifo de luz: plumas blancas, cuerpo marfil, alas blancas con oro y "
                                          "brillo dorado",
        "cabeza": _tonos((176, 160, 132), (222, 210, 184), (246, 240, 226), (255, 252, 244), (255, 255, 252), (255, 248, 230), (206, 186, 146)),
        "cuerpo": _tonos((150, 126, 84), (204, 186, 148), (234, 222, 196), (246, 238, 218), (252, 248, 236), (255, 244, 214)),
        "alas": _tonos((168, 140, 92), (222, 206, 168), (246, 240, 226), (255, 252, 244), (255, 255, 255), (255, 240, 200)),
        "patas": {"B": (250, 246, 236), "A": (236, 226, 204), "D": (190, 172, 136), "H": (200, 150, 70), "F": (236, 192, 96)},
        "manos": {"A": (236, 192, 96), "B": (212, 166, 76), "F": (255, 222, 140), "G": (255, 244, 200)},
        "pies": {"A": (234, 222, 196), "B": (214, 198, 164), "F": (236, 192, 96), "G": (255, 232, 164)},
        "borla": _tonos((200, 150, 70), (226, 182, 96), (240, 204, 124), (250, 222, 150), (255, 236, 180), (255, 246, 214)),
        "oro": {"F": (232, 188, 96), "G": (255, 226, 150), "H": (196, 150, 70)},
        "alas_oro": {"F": (240, 196, 100), "G": (255, 226, 150)},
        "escombro": {"E": (240, 222, 176)}, "dardo": {"G": (255, 230, 160)},
    },
    "fuego": {
        "nombre": "Grifo de fuego", "texto": "grifo de fuego: plumas de llama en la cabeza, cuerpo de obsidiana con "
                                            "brasas, alas carmesí y anaranjadas y vetas de lava",
        "cabeza": _tonos((64, 10, 6), (124, 22, 10), (180, 40, 14), (214, 70, 20), (240, 118, 34), (255, 168, 60), (30, 6, 4)),
        "cuerpo": _tonos((12, 8, 8), (28, 18, 16), (46, 28, 24), (64, 36, 28), (92, 44, 30), (130, 52, 30)),
        "alas": _tonos((40, 8, 6), (96, 16, 10), (150, 30, 14), (190, 54, 18), (226, 96, 28), (250, 150, 50)),
        "patas": {"B": (180, 40, 14), "A": (124, 22, 10), "D": (64, 10, 6), "H": (40, 30, 28), "F": (70, 52, 46)},
        "manos": {"A": (46, 34, 32), "B": (30, 22, 22), "F": (255, 136, 40), "G": (255, 196, 90)},
        "pies": {"A": (46, 28, 24), "B": (30, 18, 16), "F": (255, 136, 40), "G": (255, 196, 90)},
        "borla": _tonos((80, 12, 6), (150, 30, 10), (210, 66, 18), (240, 112, 30), (255, 160, 50), (255, 200, 90)),
        "oro": {"F": (52, 40, 38), "G": (255, 150, 50), "H": (30, 22, 22)},
        "alas_oro": {"F": (255, 170, 40), "G": (255, 214, 110)},
        "escombro": {"E": (38, 28, 26)}, "dardo": {"G": (255, 150, 40)},
    },
    "oscuridad": {
        "nombre": "Grifo de oscuridad", "texto": "grifo de oscuridad: negro con violeta, alas de sangre, pico y garras "
                                                "de hueso y vetas rojas y violetas",
        "cabeza": _tonos((6, 4, 10), (16, 10, 24), (28, 18, 40), (40, 26, 58), (60, 38, 86), (90, 56, 120)),
        "cuerpo": _tonos((6, 5, 8), (14, 12, 18), (24, 20, 30), (34, 28, 42), (48, 40, 60), (70, 58, 86)),
        "alas": _tonos((20, 4, 8), (50, 8, 16), (84, 12, 24), (112, 18, 32), (140, 28, 44), (170, 40, 60)),
        "patas": {"B": (40, 26, 58), "A": (28, 18, 40), "D": (16, 10, 24), "H": (150, 140, 124), "F": (214, 206, 190)},
        "manos": {"A": (34, 28, 42), "B": (24, 20, 30), "F": (220, 212, 196), "G": (255, 60, 60)},
        "pies": {"A": (24, 20, 30), "B": (14, 12, 18), "F": (220, 212, 196), "G": (255, 60, 60)},
        "borla": _tonos((20, 4, 8), (60, 8, 18), (110, 14, 28), (150, 22, 38), (190, 32, 48), (230, 50, 60)),
        "oro": {"F": (214, 206, 190), "G": (236, 230, 218), "H": (150, 140, 124)},
        "alas_oro": {"F": (96, 14, 28), "G": (210, 40, 52)},
        "escombro": {"E": (30, 22, 38)}, "dardo": {"G": (70, 40, 100)},
    },
    "hielo": {
        "nombre": "Grifo de hielo", "texto": "grifo de hielo: plumas de nieve en la cabeza, cuerpo azul acero y "
                                            "escarcha, alas celestes y blancas, garras de cristal",
        "cabeza": _tonos((96, 120, 150), (170, 196, 220), (214, 232, 246), (232, 244, 252), (246, 252, 255), (255, 255, 255), (150, 180, 210)),
        "cuerpo": _tonos((30, 46, 70), (60, 88, 120), (96, 130, 166), (126, 160, 194), (160, 192, 220), (196, 220, 240)),
        "alas": _tonos((60, 90, 130), (120, 160, 200), (170, 206, 236), (200, 226, 248), (226, 242, 255), (246, 252, 255)),
        "patas": {"B": (232, 244, 252), "A": (214, 232, 246), "D": (170, 196, 220), "H": (110, 170, 220), "F": (170, 226, 255)},
        "manos": {"A": (170, 210, 240), "B": (130, 176, 214), "F": (190, 236, 255), "G": (240, 252, 255)},
        "pies": {"A": (96, 130, 166), "B": (60, 88, 120), "F": (190, 236, 255), "G": (240, 252, 255)},
        "borla": _tonos((120, 160, 200), (170, 206, 236), (206, 230, 250), (226, 242, 255), (240, 250, 255), (255, 255, 255)),
        "oro": {"F": (170, 226, 255), "G": (226, 248, 255), "H": (110, 170, 220)},
        "alas_oro": {"F": (150, 220, 255), "G": (214, 246, 255)},
        "escombro": {"E": (222, 238, 252)}, "dardo": {"G": (226, 246, 255)},
    },
    "tierra": {
        "nombre": "Grifo de tierra", "texto": "grifo de tierra: plumas de arenisca, cuerpo de tierra, alas de musgo, "
                                             "pico y garras de ámbar y vetas de jade",
        "cabeza": _tonos((70, 52, 30), (120, 92, 56), (166, 132, 84), (190, 156, 104), (212, 182, 130), (230, 206, 160), (96, 72, 44)),
        "cuerpo": _tonos((36, 24, 14), (62, 42, 24), (90, 62, 36), (112, 80, 46), (138, 102, 60), (164, 128, 80)),
        "alas": _tonos((24, 36, 16), (44, 64, 28), (66, 92, 40), (86, 116, 52), (110, 142, 66), (140, 170, 90)),
        "patas": {"B": (190, 156, 104), "A": (166, 132, 84), "D": (120, 92, 56), "H": (160, 100, 30), "F": (214, 140, 32)},
        "manos": {"A": (120, 92, 56), "B": (90, 68, 40), "F": (214, 140, 32), "G": (250, 196, 80)},
        "pies": {"A": (90, 62, 36), "B": (62, 42, 24), "F": (214, 140, 32), "G": (250, 196, 80)},
        "borla": _tonos((24, 36, 16), (44, 64, 28), (70, 98, 42), (92, 124, 54), (120, 150, 70), (150, 180, 96)),
        "oro": {"F": (214, 140, 32), "G": (250, 196, 80), "H": (160, 100, 30)},
        "alas_oro": {"F": (220, 150, 40), "G": (250, 200, 90)},
        "escombro": {"E": (110, 92, 70)}, "dardo": {"G": (120, 160, 60)},
    },
}

# ---------------------------------------------------------------------------- 2. lo que brilla
# (sRGB, fuerza). El visor del paquete usa el renderer Mobile (color lineal × fuerza) y el juego el Compatibility
# (color sRGB × fuerza, recortado): con fuerzas bajas y los canales que no mandan chicos, el color es el mismo en los
# dos. Con fuerza alta, en el juego el rojo sale rosado, el morado fucsia y el oro blanco.
BRILLOS = {
    "luz": {"Relampago": ((255, 160, 50), 2.5), "Azul": ((255, 120, 30), 2.2), "Ojo": ((255, 250, 232), 6.0)},
    "fuego": {"Relampago": ((255, 51, 4), 3.0), "Azul": ((255, 20, 4), 2.5), "Ojo": ((255, 200, 120), 4.0)},
    "oscuridad": {"Relampago": ((255, 12, 16), 2.5), "Azul": ((110, 40, 255), 1.8), "Ojo": ((255, 20, 24), 3.0)},
    "hielo": {"Relampago": ((110, 210, 255), 2.2), "Azul": ((60, 140, 255), 2.0), "Ojo": ((236, 250, 255), 6.0)},
    "tierra": {"Relampago": ((30, 255, 40), 2.2), "Azul": ((255, 100, 10), 2.2), "Ojo": ((210, 255, 170), 5.0)},
}
VUELTAS = {"luz": 30, "fuego": 8, "oscuridad": 8, "hielo": 22, "tierra": 12}   # suavizado de los adornos de rayo
ADORNOS = ("Cicatriz", "FugaD", "FugaI", "AristaD", "AristaI", "GarraD", "GarraI", "Centella", "HombroD", "HombroI",
           "DorsoD", "DorsoI", "TormentaD", "TormentaI", "PlumaD", "PlumaI", "FiloD", "FiloI", "ReversoD", "ReversoI",
           "CoronaD", "CoronaI", "SienD", "SienI", "CrinD", "CrinI", "ColaRayo", "ColaRama", "ColaPunta") + \
          tuple("Nervio%d" % i for i in range(7))


def a_srgb(c):
    c = np.clip(np.asarray(c, float)[:3], 0, 1)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return tuple(int(round(x * 255)) for x in s)


def recolorear(g, datos, el):
    cfg = GRIFOS[el]
    mats = [m["name"] for m in g["materials"]]
    for m in g["meshes"]:
        zona = ZONA.get(m["name"])
        if zona is None:
            continue
        tabla = dict(cfg.get(zona, {}))
        if zona == "alas":
            tabla.update(cfg["alas_oro"])
        elif zona in ("cabeza", "cuerpo", "borla"):
            tabla = dict(cfg["oro"], **tabla)
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"] or mats[p.get("material", 0)] != "Obsidiana":
                continue
            C = datos[p["attributes"]["COLOR_0"]]
            for k in range(len(C)):
                papel = ORIGINAL.get(a_srgb(C[k]))
                if papel in tabla:
                    C[k, :3] = _lin(tabla[papel])


def brillos(g, el):
    if el == "normal":                                         # nada brilla: los ojos de ámbar en su material
        for m in g["materials"]:
            if m["name"] in ("Relampago", "Azul"):
                lin = list(_lin((60, 50, 44)))
                m["pbrMetallicRoughness"] = {"baseColorFactor": lin + [1], "metallicFactor": 0.1, "roughnessFactor": 0.6}
                m.pop("emissiveFactor", None)
                m.pop("extensions", None)
            elif m["name"] == "Ojo":
                lin = list(_lin((255, 168, 30)))
                m["pbrMetallicRoughness"] = {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.3}
                m["emissiveFactor"] = lin
                m["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": 1.6}}
        return
    for m in g["materials"]:
        if m["name"] in BRILLOS[el]:
            col, fuerza = BRILLOS[el][m["name"]]
            lin = list(_lin(col))
            m["pbrMetallicRoughness"]["baseColorFactor"] = lin + [1]
            m["emissiveFactor"] = lin
            m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": fuerza}


def _poner(g, datos, prim, P, N):
    """Reemplaza la geometría de un primitivo por triángulos sueltos (sin índices)."""
    prim["attributes"] = {"POSITION": dl.nuevo_acc(g, datos, np.asarray(P, np.float32), "VEC3"),
                          "NORMAL": dl.nuevo_acc(g, datos, np.asarray(N, np.float32), "VEC3")}
    prim.pop("indices", None)


def adornos(g, datos, el):
    """Suaviza las cadenas de cajitas de los adornos de rayo (o los quita en el grifo normal)."""
    if el == "normal":
        quitar = set(ADORNOS)
        for n in g["nodes"]:
            if n.get("name") in quitar and "mesh" in n:
                del n["mesh"]
        return
    for m in g["meshes"]:
        if m["name"] not in ADORNOS:
            continue
        for p in m["primitives"]:
            P = datos[p["attributes"]["POSITION"]]
            if "indices" in p:
                P = P[datos[p["indices"]].ravel()]
            Q, N = dl.suavizar(np.asarray(P, np.float64), VUELTAS[el])
            _poner(g, datos, p, Q, N)


def convertir(entrada, salida, el, efectos=None):
    g, datos = dl.cargar(entrada)
    recolorear(g, datos, el)
    brillos(g, el)
    adornos(g, datos, el)
    if efectos:
        efectos(g, datos, el)
    g["nodes"][g["scenes"][0]["nodes"][0]]["name"] = GRIFOS[el]["nombre"].replace(" de ", "_").replace(" ", "_")
    g["asset"]["generator"] = "gatos-vs-perros grifo_elementos.py (%s)" % el
    dl.guardar(salida, g, datos)
    return salida


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    for el in (sys.argv[3:] or list(GRIFOS)):
        try:
            import grifo_efectos
            fx = grifo_efectos.aplicar
        except ImportError:
            fx = None
        nombre = "Grifo_%s_Animado.glb" % el.capitalize()
        r = convertir(entrada, os.path.join(carpeta, nombre), el, fx)
        print("ok", el, r, os.path.getsize(r) // 1024, "KB")
