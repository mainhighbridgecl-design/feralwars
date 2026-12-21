"""Mantis de cada elemento (luz, fuego, oscuridad, hielo, tierra) y la mantis normal, hechas desde la Mantis Eléctrica V4.

La Mantis Eléctrica (Mantis_Animado.glb, del usuario) tiene 74 nodos rígidos y 30 animaciones a 60 muestras por segundo,
con más vida que los anteriores: respira (Abdomen crece y se encoge), mueve la cabeza, las pupilas miran a los lados
(PupilaD/I se corren dentro del ojo), las antenas y sus puntas (Antena, Sensor) se mecen, las cuatro alas (AlaD0/D1,
AlaI0/I1) tiemblan y se abren, las mandíbulas (Pinza) se mueven y la "piel" de las patas (PielTibia) se estira con el paso.
  - cuerpo en "Obsidiana" con 12 colores por vértice (morado, azul marino y oro);
  - brillan "Relampago", "Azul" y "Ojo": ojos (OjoD/I con su pupila), la vena del tórax (Vena), los rayos de las alas
    (IrisD0..I1), el filo de las hoces (FiloD0/D1, FiloI0/I1), los rayos que rodean cada hoz (CoronaD/I) y 8 chispas que
    saltan de la punta de cada hoz (ChispaD0-7, ChispaI0-7);
  - Impacto0/1: estallido en el suelo (escala 0 fuera del golpe), con escombros en "Obsidiana".
El sonido.gd del paquete agrega por código una luz y partículas azules en cada hoz, que se prenden con la escala del
filo: mantis_paquete.py les cambia el color en cada elemento (y en la normal no las pone).

Por elemento: colores por zona (cuerpo, alas, hoces, ojos), brillos, rayos suavizados en hilos, llamas/luz/copos
alrededor de las hoces, chispas del elemento y el impacto del elemento. La normal: mantis verde, nada brilla (ojos con
un reflejo suave), sin rayos ni chispas, y el impacto es polvo con piedritas. La hembra: igual que la normal pero x1,4
y con los colores de la mantis orquídea (blanco perla, rosado, fucsia y morado).

Uso: python3 herramientas/mantis_elementos.py <Mantis_Animado.glb> <carpeta de salida> [elementos]
"""
import math, os, random, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragon_luz as dl
import grifo_elementos as ge
import grifo_efectos as gf
from bloques_3d import Modelo, _lin

# los 12 colores de la mantis eléctrica (sRGB) y su papel
ORIGINAL = {
    (7, 7, 31): "E", (19, 20, 50): "D", (32, 34, 65): "A", (2, 2, 19): "J", (9, 88, 186): "Z",
    (54, 30, 87): "P0", (87, 50, 133): "P1", (129, 71, 192): "P2", (177, 91, 228): "P3",
    (237, 171, 65): "F", (255, 227, 153): "G", (165, 98, 33): "H",
}


def zona(nombre):
    if nombre.startswith("Ala"):
        return "alas"
    if nombre.startswith("Hoz"):
        return "hoz"
    if nombre.startswith(("Ojo", "Pupila")):
        return "ojos"
    if nombre.startswith("Impacto"):
        return "escombro"
    return "cuerpo"


def _paleta(e, d, a, p0, p1, p2, p3, f, g, h):
    return {"E": e, "D": d, "A": a, "P0": p0, "P1": p1, "P2": p2, "P3": p3, "F": f, "G": g, "H": h}


MANTIS = {
    "normal": {
        "nombre": "Mantis", "texto": "mantis sin elemento: verde hoja, alas verde pálido con venas oliva, hoces verdes "
                                     "con el borde de espinas claro y ojos oliva; nada brilla",
        "cuerpo": _paleta((22, 36, 14), (38, 60, 24), (58, 88, 34), (74, 112, 40), (100, 146, 52), (134, 182, 70),
                          (184, 212, 136), (206, 200, 112), (234, 232, 176), (120, 96, 50)),
        "alas": {"P0": (120, 150, 80), "P1": (160, 186, 110), "P2": (196, 214, 150), "P3": (214, 226, 176),
                 "F": (150, 160, 90)},
        "hoz": {"P0": (60, 96, 32), "P1": (88, 132, 46), "P2": (120, 170, 64), "F": (196, 206, 120), "G": (236, 236, 190)},
        "ojos": {"Z": (170, 186, 80), "J": (40, 30, 14)},
        "escombro": {"E": (120, 100, 72)},
    },
    "hembra": {
        "nombre": "Mantis Hembra", "escala": 1.4,
        "texto": "mantis hembra sin elemento, más grande que la normal (x1,4) y con los colores de la mantis orquídea "
                 "real (Hymenopus coronatus), cuya hembra mide más del doble que el macho: cuerpo rosado y blanco perla "
                 "con fucsia y lila, articulaciones moradas, alas rosa pálido con venas moradas, hoces que van del "
                 "morado al fucsia y al rosado con el borde de espinas blanco, y ojos rosa pálido con la pupila morada; "
                 "nada brilla",
        "cuerpo": _paleta((64, 22, 78), (118, 44, 140), (196, 120, 214), (222, 74, 168), (246, 156, 208),
                          (252, 204, 230), (255, 230, 242), (255, 244, 250), (255, 255, 255), (190, 110, 176)),
        "alas": {"P0": (236, 150, 204), "P1": (246, 186, 222), "P2": (252, 216, 236), "P3": (255, 234, 246),
                 "F": (170, 70, 170)},
        "hoz": {"P0": (176, 76, 186), "P1": (230, 96, 180), "P2": (250, 180, 220), "F": (255, 244, 250),
                "G": (255, 255, 255)},
        "ojos": {"Z": (250, 200, 226), "J": (70, 24, 70)},
        "escombro": {"E": (120, 100, 72)},
        "venas": (124, 52, 140), "borde_ojo": (236, 160, 206), "reflejo": ((255, 214, 236), 1.3),
    },
    "fuego": {
        "nombre": "Mantis de Fuego", "texto": "mantis de fuego: cuerpo carmesí y obsidiana con oro de brasa, alas de "
                                             "fuego, hoces de obsidiana con el filo encendido y ojos de brasa",
        "cuerpo": _paleta((12, 8, 8), (28, 16, 14), (48, 28, 24), (96, 14, 10), (156, 26, 14), (206, 58, 20),
                          (255, 120, 40), (255, 160, 40), (255, 214, 120), (190, 90, 20)),
        "alas": {"P0": (120, 20, 10), "P1": (190, 46, 14), "P2": (236, 96, 24), "P3": (255, 150, 50),
                 "F": (255, 200, 90)},
        "hoz": {"P0": (30, 18, 16), "P1": (52, 30, 26), "P2": (86, 40, 30), "F": (255, 140, 30), "G": (255, 214, 120)},
        "ojos": {"Z": (255, 120, 20), "J": (20, 4, 4)},
        "escombro": {"E": (38, 28, 26)},
    },
    "luz": {
        "nombre": "Mantis de Luz", "texto": "mantis de luz: cuerpo blanco y marfil con oro, alas blancas con venas de oro "
                                           "y rayos de luz, hoces de marfil con filo de oro",
        "cuerpo": _paleta((96, 70, 36), (150, 116, 64), (198, 162, 98), (236, 208, 146), (250, 246, 236),
                          (255, 255, 250), (255, 244, 214), (226, 170, 60), (255, 226, 140), (176, 120, 40)),
        "alas": {"P0": (240, 220, 170), "P1": (252, 246, 230), "P2": (255, 252, 240), "P3": (255, 248, 226),
                 "F": (232, 180, 70)},
        "hoz": {"P0": (214, 180, 110), "P1": (240, 228, 200), "P2": (255, 250, 236), "F": (226, 170, 60),
                "G": (255, 236, 170)},
        "ojos": {"Z": (255, 200, 90), "J": (110, 84, 50)},
        "escombro": {"E": (240, 222, 176)},
    },
    "oscuridad": {
        "nombre": "Mantis de la Oscuridad", "texto": "mantis de la oscuridad: cuerpo negro y violeta con ribetes rojos, "
                                                    "alas violeta oscuro con venas rojas, hoces negras de filo rojo y "
                                                    "llama morada",
        "cuerpo": _paleta((6, 4, 8), (14, 10, 18), (24, 18, 30), (20, 8, 24), (44, 14, 52), (78, 24, 92),
                          (110, 32, 124), (200, 24, 36), (255, 64, 64), (120, 12, 24)),
        "alas": {"P0": (24, 8, 28), "P1": (48, 14, 56), "P2": (84, 22, 96), "P3": (120, 30, 132), "F": (220, 30, 40)},
        "hoz": {"P0": (14, 10, 18), "P1": (30, 22, 38), "P2": (52, 30, 62), "F": (220, 30, 40), "G": (255, 80, 80)},
        "ojos": {"Z": (255, 30, 40), "J": (4, 2, 6)},
        "escombro": {"E": (30, 22, 38)},
    },
    "hielo": {
        "nombre": "Mantis de Hielo", "texto": "mantis de hielo: cuerpo azul hielo y blanco con escarcha, pecho y patas azul "
                                             "profundo, alas de escarcha, hoces de hielo y copos de nieve",
        "cuerpo": _paleta((22, 40, 74), (40, 74, 122), (66, 114, 172), (110, 172, 226), (170, 210, 240),
                          (212, 234, 252), (236, 248, 255), (168, 226, 255), (240, 252, 255), (84, 146, 206)),
        "alas": {"P0": (150, 200, 240), "P1": (200, 230, 250), "P2": (230, 246, 255), "P3": (244, 252, 255),
                 "F": (120, 206, 250)},
        "hoz": {"P0": (120, 170, 220), "P1": (180, 220, 248), "P2": (226, 244, 255), "F": (240, 252, 255),
                "G": (255, 255, 255)},
        "ojos": {"Z": (110, 220, 255), "J": (20, 34, 62)},
        "escombro": {"E": (222, 238, 252)},
    },
    "tierra": {
        "nombre": "Mantis de Tierra", "texto": "mantis de tierra: cuerpo verde musgo y café con ámbar, alas de musgo con "
                                              "venas de ámbar, hoces de arenisca con filo de ámbar y llama verde",
        "cuerpo": _paleta((30, 22, 12), (52, 38, 22), (78, 58, 34), (40, 64, 26), (74, 112, 44), (112, 152, 64),
                          (150, 186, 90), (214, 140, 32), (250, 196, 80), (150, 94, 28)),
        "alas": {"P0": (60, 90, 36), "P1": (96, 136, 56), "P2": (136, 176, 80), "P3": (176, 206, 120),
                 "F": (214, 160, 60)},
        "hoz": {"P0": (90, 70, 46), "P1": (130, 104, 72), "P2": (170, 142, 104), "F": (214, 140, 32), "G": (250, 196, 80)},
        "ojos": {"Z": (80, 230, 90), "J": (20, 14, 8)},
        "escombro": {"E": (110, 92, 70)},
    },
}
ADORNOS = ("IrisD0", "IrisD1", "IrisI0", "IrisI1", "FiloD0", "FiloD1", "FiloI0", "FiloI1", "CoronaD", "CoronaI",
           "AlaD0", "AlaD1", "AlaI0", "AlaI1")                    # se suavizan sus primitivas que brillan
QUITAR_NORMAL = ("IrisD0", "IrisD1", "IrisI0", "IrisI1", "FiloD0", "FiloD1", "FiloI0", "FiloI1", "CoronaD", "CoronaI",
                 "Vena") + tuple("Chispa%s%d" % (l, i) for l in "DI" for i in range(8))
SIN_ELEMENTO = ("normal", "hembra")                            # nada brilla
# la mantis normal y la hembra: polvo y piedritas (sin plumas como el grifo)
gf.FX.setdefault("mantis_normal", {"tipo": "polvo", "polvo": ((176, 152, 116), 0.15), "roca": True})
gf.SEMILLAS.setdefault("mantis_normal", 5)


def recolorear(g, datos, el):
    cfg = MANTIS[el]
    mats = [m["name"] for m in g["materials"]]
    for m in g["meshes"]:
        z = zona(m["name"])
        tabla = dict(cfg["cuerpo"])
        tabla.update(cfg.get(z, {}) if z != "cuerpo" else {})
        tabla.setdefault("Z", cfg["ojos"]["Z"])
        tabla.setdefault("J", cfg["ojos"]["J"])
        for p in m["primitives"]:
            if "COLOR_0" not in p["attributes"] or mats[p.get("material", 0)] != "Obsidiana":
                continue
            C = datos[p["attributes"]["COLOR_0"]]
            for k in range(len(C)):
                papel = ORIGINAL.get(ge.a_srgb(C[k]))
                if papel in tabla:
                    C[k, :3] = _lin(tabla[papel])


def brillos(g, el):
    if el not in SIN_ELEMENTO:
        ge.brillos(g, el)
        return
    cfg = MANTIS[el]
    venas = cfg.get("venas", (52, 70, 30))
    reflejo, fuerza = cfg.get("reflejo", ((236, 226, 140), 1.3))
    for m in g["materials"]:                                    # nada brilla: venas de las alas y borde del ojo
        if m["name"] in ("Relampago", "Azul"):            # Relampago queda solo en el borde del ojo
            lin = list(_lin(cfg.get("borde_ojo", venas) if m["name"] == "Relampago" else venas))
            m["pbrMetallicRoughness"] = {"baseColorFactor": lin + [1], "metallicFactor": 0.1, "roughnessFactor": 0.6}
            m.pop("emissiveFactor", None)
            m.pop("extensions", None)
        elif m["name"] == "Ojo":                                # el reflejo del ojo, apenas
            lin = list(_lin(reflejo))
            m["pbrMetallicRoughness"] = {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.25}
            m["emissiveFactor"] = lin
            m["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": fuerza}}


def _sin_indices(datos, p):
    P = datos[p["attributes"]["POSITION"]]
    if "indices" in p:
        P = P[datos[p["indices"]].ravel()]
    return np.asarray(P, np.float64)


def adornos(g, datos, el):
    """Suaviza los rayos (cadenas de cajas) de las alas, los filos y las coronas; en la normal los quita."""
    mats = [m["name"] for m in g["materials"]]
    if el in SIN_ELEMENTO:
        for n in g["nodes"]:
            if n.get("name") in QUITAR_NORMAL and "mesh" in n:
                del n["mesh"]                                  # el nodo queda (sus pistas y el sonido.gd lo usan)
        return
    for m in g["meshes"]:
        if m["name"] not in ADORNOS:
            continue
        for p in m["primitives"]:
            if mats[p.get("material", 0)] == "Obsidiana":
                continue
            Q, N = dl.suavizar(_sin_indices(datos, p), ge.VUELTAS[el])
            ge._poner(g, datos, p, Q, N)


# ---------------------------------------------------------------------------- efectos
def impacto_polvo(m, rnd, el, R=0.7, H=0.9):
    """Impacto de la mantis normal: polvo que se levanta (velos suaves, abiertos) y piedritas que saltan."""
    for k in range(4):
        a = math.tau * k / 4 + rnd.uniform(-0.4, 0.4)
        r = R * rnd.uniform(0.25, 0.6)
        gf._bola1(m, (math.cos(a) * r, H * rnd.uniform(0.12, 0.3), math.sin(a) * r), R * rnd.uniform(0.24, 0.36),
                  "Fx_polvo", gf.BLANCO)
    gf._bola1(m, (0, H * 0.22, 0), R * 0.3, "Fx_polvo", gf.BLANCO)
    for i in range(10):
        d = gf._dir(rnd, (0, 1.1, 0))
        p = d * R * rnd.uniform(0.35, 1.0) + np.array([0, 0.06, 0])
        s = rnd.uniform(0.014, 0.03)
        m.viga(p - d * s, p + d * s, s * 1.5, s * 1.3, ((92, 76, 56), (128, 108, 82))[i % 2], punta=0.6,
               arriba=gf._perp(d, rnd), mat="Fx_roca")


def _chispa_del_elemento(m, rnd, el, centro):
    tipo = gf.FX[el]["tipo"]
    capa = "Fx_centro" if centro else "Fx_media"
    if tipo == "llama":                                        # brasa con una lengüita
        gf._chispa(m, rnd, (0, 0.03, 0), 0.03, gf._c(el, capa), capa)
        gf._lengua(m, rnd, (0, 0.02, 0), (0, 1, 0), 0.09, 0.028, gf._c(el, "Fx_media"), "Fx_media")
    elif tipo == "luz":                                        # destello de seis puntas
        gf._destello(m, rnd, (0, 0.035, 0), 0.05, gf._c(el, "Fx_centro"), "Fx_centro")
    else:                                                      # copo de nieve
        gf._copo_fx(m, rnd, (0, 0.035, 0), 0.055, gf._c(el, capa), capa)


def _alrededor_de_la_hoz(m, rnd, el, puntos):
    tipo = gf.FX[el]["tipo"]
    for i, p in enumerate(puntos):
        d = gf._dir(rnd)
        if tipo == "llama":
            capa = ("Fx_media", "Fx_borde", "Fx_centro")[i % 3]
            gf._lengua(m, rnd, p, d, rnd.uniform(0.11, 0.2), rnd.uniform(0.03, 0.05), gf._c(el, capa), capa)
        elif tipo == "luz":
            if i % 2 == 0:
                gf._destello(m, rnd, p, rnd.uniform(0.035, 0.06), gf._c(el, "Fx_centro"), "Fx_centro")
            else:
                gf._haz(m, rnd, p, p + d * rnd.uniform(0.1, 0.18), 0.012, gf._c(el, "Fx_media"), "Fx_media")
        else:
            capa = "Fx_centro" if i % 3 else "Fx_media"
            gf._copo_fx(m, rnd, p, rnd.uniform(0.04, 0.065), gf._c(el, capa), capa)


def efectos(g, datos, el):
    fx = "mantis_normal" if el in SIN_ELEMENTO else el
    idx = gf.materiales(g, fx)
    mats = [m["name"] for m in g["materials"]]
    obs = mats.index("Obsidiana")
    semilla = gf.SEMILLAS[fx]
    impacto = impacto_polvo if el in SIN_ELEMENTO else gf.HACER[gf.FX[el]["tipo"]][2]
    for k, nm in enumerate(("Impacto0", "Impacto1")):            # estallidos en el suelo (quedan los escombros)
        malla = next(x for x in g["meshes"] if x["name"] == nm)
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza(nm, (0, 0, 0))
        impacto(mo, random.Random(semilla * 100 + k), fx)
        malla["primitives"] = [p for p in malla["primitives"] if p.get("material") == obs]
        dl.agregar_geometria(g, datos, malla, mo, idx)
    if el in SIN_ELEMENTO:
        return
    for lado in "DI":
        for i in range(8):                                     # chispas que saltan de la punta de cada hoz
            nm = "Chispa%s%d" % (lado, i)
            malla = next(x for x in g["meshes"] if x["name"] == nm)
            centro = mats[malla["primitives"][0].get("material", 0)] == "Ojo"
            mo = Modelo("tmp")
            mo.bisel = 0.0
            mo.pieza(nm, (0, 0, 0))
            _chispa_del_elemento(mo, random.Random(semilla * 1000 + i * 7 + (lado == "I")), el, centro)
            malla["primitives"] = []
            dl.agregar_geometria(g, datos, malla, mo, idx)
        corona = next(x for x in g["meshes"] if x["name"] == "Corona" + lado)
        puntos = []
        for p in corona["primitives"]:                         # centros de las cajitas de los rayos ya suavizados
            Q = datos[p["attributes"]["POSITION"]]
            paso = 2 if gf.FX[el]["tipo"] == "llama" else 3
            puntos += list(np.asarray(Q, np.float64).reshape(-1, 36, 3).mean(axis=1)[::paso])
        mo = Modelo("tmp")
        mo.bisel = 0.0
        mo.pieza("Corona" + lado, (0, 0, 0))
        _alrededor_de_la_hoz(mo, random.Random(semilla * 10 + (lado == "I")), el, puntos)
        dl.agregar_geometria(g, datos, corona, mo, idx)


def escalar(g, datos, s):
    """Agranda todo x s sin dejar una escala en la raíz: vértices, posiciones de los nodos y pistas de traslación
    (los saltos y las marchas también avanzan x s, como corresponde a un bicho más grande). Los giros y las escalas
    de las pistas no cambian."""
    for i in {p["attributes"]["POSITION"] for m in g["meshes"] for p in m["primitives"]}:
        datos[i] = datos[i] * s
    for n in g["nodes"]:
        if "translation" in n:
            n["translation"] = [float(x) * s for x in n["translation"]]
    usos = {}
    for an in g["animations"]:
        for ch in an["channels"]:
            usos.setdefault(an["samplers"][ch["sampler"]]["output"], set()).add(ch["target"]["path"])
    for i, caminos in usos.items():
        if caminos == {"translation"}:
            datos[i] = datos[i] * s
        else:
            assert "translation" not in caminos, "salida compartida entre traslación y otra cosa"


def convertir(entrada, salida, el):
    g, datos = dl.cargar(entrada)
    recolorear(g, datos, el)
    brillos(g, el)
    adornos(g, datos, el)
    efectos(g, datos, el)
    if MANTIS[el].get("escala"):
        escalar(g, datos, MANTIS[el]["escala"])
    g["nodes"][g["scenes"][0]["nodes"][0]]["name"] = MANTIS[el]["nombre"].replace(" ", "_")
    g["asset"]["generator"] = "gatos-vs-perros mantis_elementos.py (%s)" % el
    dl.guardar(salida, g, datos)
    return salida


def archivo(el):
    return "Mantis_%s_Animado.glb" % el.capitalize()


if __name__ == "__main__":
    entrada, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    for el in (sys.argv[3:] or list(MANTIS)):
        r = convertir(entrada, os.path.join(carpeta, archivo(el)), el)
        print("ok", el, r, os.path.getsize(r) // 1024, "KB")
