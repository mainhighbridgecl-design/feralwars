"""Los 8 monstruos de la Sombra (c_sombra, Nv 70-79) al juego, por piezas (dic 2026).

Toma los diseños aprobados de herramientas/monstruos_oscuridad.py (a su tamaño en gatos, TAMANO) y escribe, igual que
monstruos_hielo_3d.py (de donde usa glb_piezas, mitad_piezas, mitad y medidas):
  arte3d/monstruos/<id>/modelo.glb        el modelo POR PIEZAS (un nodo por pieza, origen en su pivote, PADRES)
  arte3d/monstruos_bajo/<id>/modelo.glb   el modelo liviano de una pieza (lejos, celular)
En el juego los mueve juego3d/combate/cuerpo_sombra.gd (vida, espera, pasos, ataques, muerte propia de cada uno), los
adorna vida_sombra.gd (partículas, luces, sonidos, muerte) y los que atacan de lejos usan tiro_hielo.gd.
Datos: exportar_monstruos.py lee OSCURIDAD, DISTANCIA y medidas_de().
"""
import importlib.util, io, contextlib, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


ex = _cargar("exportar_3d", "exportar_3d.py")
mh3 = _cargar("monstruos_hielo_3d", "monstruos_hielo_3d.py")
mo = _cargar("monstruos_oscuridad", "monstruos_oscuridad.py")

# id, nombre del diseño, nivel, rango, agresivo, velocidad (bloques/s), tipo de cuerpo (cuerpo_sombra.gd), especial
OSCURIDAD = [
    ("lunito", "Lunito", 70, "normal", False, 2.0, "nube", ""),
    ("sombrajo", "Sombrajo", 72, "normal", True, 3.6, "diablillo", ""),
    ("heraldo_cabrio", "Heraldo Cabrío", 74, "normal", True, 1.8, "heraldo", ""),
    ("doliente", "Doliente", 75, "normal", True, 2.2, "segador", ""),
    ("acechador_umbral", "Acechador del Umbral", 76, "normal", True, 2.6, "acechador", ""),
    ("ojo_abismo", "Ojo del Abismo", 77, "minijefe", True, 1.6, "ojo", "aullido"),
    ("golem_abismal", "Gólem Abismal", 78, "minijefe", True, 1.4, "golem_abismo", "embestida"),
    ("engendro_velo", "Engendro del Velo", 79, "minijefe", True, 1.8, "engendro", "salto"),
]

# Ataques a distancia (tiro_hielo.gd). "lejos" > 0: distancia pura, se queda a esa distancia.
DISTANCIA = {
    "heraldo_cabrio": {"tipo": "sello", "alcance": 8.0, "minimo": 1.5, "lejos": 5.5, "cada": 3.6, "mult": 1.0},
    "doliente": {"tipo": "pena", "alcance": 8.0, "minimo": 2.0, "lejos": 5.0, "cada": 3.2, "mult": 1.0},
    "acechador_umbral": {"tipo": "garras", "alcance": 7.0, "minimo": 2.5, "cada": 5.5, "mult": 1.0},
    "ojo_abismo": {"tipo": "rayo_sangre", "alcance": 10.0, "minimo": 2.5, "cada": 6.0, "mult": 1.0},
    "golem_abismal": {"tipo": "vacio", "alcance": 9.0, "minimo": 3.5, "cada": 7.5, "mult": 1.0},
    "engendro_velo": {"tipo": "manos", "alcance": 9.0, "minimo": 3.0, "cada": 7.0, "mult": 1.0},
}

PADRES = {
    "lunito": {"ojos": "cuerpo", "brazo_i": "cuerpo", "brazo_d": "cuerpo", "gorro": "cuerpo"},
    "sombrajo": {"cabeza": "torso", "ala_i": "torso", "ala_d": "torso", "cola": "torso"},
    "heraldo_cabrio": {"faldon": "cuerpo", "cadena0": "cuerpo", "cadena1": "cuerpo", "cadena2": "cuerpo", "cabeza": "cuerpo",
                       "halo": "cabeza", "brazo_i": "cuerpo", "brazo_d": "cuerpo"},
    "doliente": {"manto": "cuerpo", "faldon": "manto", "cabeza": "cuerpo", "brazo_i": "cuerpo", "brazo_d": "cuerpo",
                 "guadana": "brazo_d"},
    "acechador_umbral": {"boca": "torso", "cabeza": "torso", "brazo_i": "torso", "brazo_d": "torso", "brazo2_i": "torso",
                         "brazo2_d": "torso"},
    "ojo_abismo": dict({"ojo": "nucleo"}, **{"tent%d" % i: "nucleo" for i in range(11)}),
    "golem_abismal": {"cabeza": "torso", "corona": "cabeza", "brazo_i": "torso", "brazo_d": "torso"},
    "engendro_velo": {"cabeza": "torso", "espalda": "torso"},
}

GRUESO = {"ojo_abismo": 2, "golem_abismal": 2, "engendro_velo": 3}


def modelo_de(nombre):
    """El diseño a su tamaño, apoyado en y = 0, sin lo que es partícula ("fuera"). (vóxeles, pieza, pivotes)."""
    gato = mo.je.md.maine_coon()
    ys = [k[1] for k in gato.v]
    alto_gato = max(ys) - min(ys) + 1
    fn = dict((n, f) for n, _, _, f in mo.MONSTRUOS)[nombre]
    m = mo.con_tamano(nombre, fn, alto_gato)
    piezas = getattr(m.v, "partes", {})
    y0 = min(k[1] for k in m.v if piezas.get(k, "cuerpo") != "fuera")
    vox, de = {}, {}
    for (x, y, z), c in m.v.items():
        p = piezas.get((x, y, z), "cuerpo")
        if p == "fuera":
            continue
        vox[(x, y - y0, z)] = c
        de[(x, y - y0, z)] = p
    piv = {n: (p[0], p[1] - y0, p[2]) for n, p in getattr(m, "pivotes", {}).items()}
    return vox, de, piv


def exportar(solo=None):
    for mid, nombre, *_ in OSCURIDAD:
        if solo and mid not in solo:
            continue
        base, de, piv = modelo_de(nombre)
        alto, radio, centro = mh3.medidas(base)
        carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
        os.makedirs(carpeta, exist_ok=True)
        k = GRUESO.get(mid, 1)
        v, d = mh3.mitad_piezas(base, de, k)
        caras, piezas = mh3.glb_piezas(os.path.join(carpeta, "modelo.glb"), mid, v, d, piv, centro, k, PADRES.get(mid, {}))
        bajo = os.path.join(RAIZ, "arte3d", "monstruos_bajo", mid)
        os.makedirs(bajo, exist_ok=True)
        kb = k * 2
        P, N, T, C, I = ex.malla(mh3.mitad(base, kb), (centro[0] / kb, centro[1] / kb), escala=ex.VOXEL * kb)
        ex.escribir_glb(os.path.join(bajo, "modelo.glb"), mid, P, N, T, C, I)
        print("ok", mid, "alto", round(alto, 2), "radio", round(radio, 2), "caras", caras, "liviano", len(I) // 6, "piezas", piezas)


def medidas_de(mid):
    nombre = dict((i, n) for i, n, *_ in OSCURIDAD)[mid]
    alto, radio, _ = mh3.medidas(modelo_de(nombre)[0])
    return alto, radio


if __name__ == "__main__":
    exportar(set(ARGS) if ARGS else None)
