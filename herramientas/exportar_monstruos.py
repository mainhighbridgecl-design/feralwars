"""Monstruos para farmear: modelos 3D + datos de juego.

python3 herramientas/exportar_monstruos.py               (modelos + datos)
python3 herramientas/exportar_monstruos.py --solo-datos  (solo juego/datos/monstruos.json; no reescribe los modelos)

- Modelos: los diseños vóxel de herramientas/monstruos_diseno.py (y el Dragón Esmeralda de
  herramientas/dragon_esmeralda.py) exportados igual que los personajes a arte3d/monstruos/<id>/modelo.glb
  (frente hacia +Z, centrado en x/z, apoyado en y = 0, 1 vóxel = 1/24 de bloque).
- Datos: juego/datos/monstruos.json con nivel (1..15), vida, ataque, velocidad, experiencia, alto del modelo,
  si es agresivo y si es mini-jefe o jefe. Los puntos de aparición los pone generar_mundo_v2.py en indice.json.
- "zonas": dónde vive cada uno (el servidor solo da la experiencia ahí). Los de la isla de los gatos viven también en
  la zona equivalente de la isla de los perros (mismo bioma y nivel).
- Continente central (Nv 50–80): por ahora versiones más fuertes de los existentes: "modelo" (el de otro monstruo),
  "escala" y "tinte" (tono de la luz sobre el modelo). Ver CENTRO.
"""
import importlib.util, json, os, runpy, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
SOLO_DATOS = "--solo-datos" in sys.argv[1:]
sys.argv = sys.argv[:1]


def _cargar(nombre, archivo):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(AQUI, archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ex = _cargar("exportar_3d", "exportar_3d.py")
md = _cargar("monstruos_diseno", "monstruos_diseno.py")
mj = _cargar("minijefes_monturas", "minijefes_monturas.py")
mn = _cargar("minijefes_nuevos", "minijefes_nuevos.py")          # águila, hiena, armadillo, cangrejo ermitaño, pantera
mh3 = _cargar("monstruos_hielo_3d", "monstruos_hielo_3d.py")
mo3 = _cargar("monstruos_oscuridad_3d", "monstruos_oscuridad_3d.py")  # los 8 de la Sombra (c_sombra); modelos: ese script    # los 8 de hielo del Glaciar (c_glaciar); modelos: ese script

# id, nombre, función del diseño, zona, nivel (1..20: dic 2026, en las islas iniciales no pasan del 20), rango ("normal" | "minijefe" | "jefe"), agresivo, velocidad (bloques/s)
MONSTRUOS = [
    ("raton_ladron", "Ratón ladrón", md.raton_ladron, "bosque", 1, "normal", False, 2.6),
    ("ardilla_bellotera", "Ardilla bellotera", md.ardilla_bellotera, "bosque", 3, "normal", False, 2.8),
    ("erizo", "Erizo espadachín", md.erizo, "bosque", 6, "normal", True, 1.8),
    ("buho", "Búho hechicero", md.buho, "bosque", 10, "minijefe", True, 2.2),
    ("cuervo", "Cuervo", md.cuervo, "pueblo", 5, "normal", True, 2.8),
    ("rata_granero", "Rata de granero", md.rata_granero, "pueblo", 8, "normal", True, 2.6),
    ("mapache", "Mapache Chatarrero", md.mapache, "pueblo", 12, "normal", True, 2.4),
    ("gallo_bravo", "Gallo espartano", md.gallo_bravo, "pueblo", 15, "minijefe", True, 2.6),
    ("sapo", "Sapo Ninja", md.sapo, "pantano", 15, "normal", True, 2.0),
    ("pulga_gigante", "Pulga gigante", md.pulga_gigante, "pantano", 17, "normal", True, 3.0),
    ("caracol_barro", "Caracol de barro", md.caracol_barro, "pantano", 18, "normal", True, 1.2),
    ("cocodrilo", "Cocodrilo tirano", md.cocodrilo, "pantano", 19, "jefe", True, 2.0),
    ("cangrejo", "Cangrejo boxeador", md.cangrejo, "puerto", 13, "normal", True, 2.2),
    ("gaviota", "Gaviota chillona", md.gaviota, "puerto", 15, "normal", True, 3.0),
    ("pulpo", "Pulpo vanidoso", md.pulpo, "puerto", 17, "jefe", True, 1.8),
    ("cabra_montes", "Cabra montañista", md.cabra_montes, "montana", 17, "normal", True, 2.8),
    ("oso_nieves", "Oso forzudo", md.oso_nieves, "montana", 19, "normal", True, 2.2),
    ("dragon_esmeralda", "Dragón Esmeralda", None, "montana", 20, "jefe", True, 2.0),
    ("escorpion", "Escorpiona sobreprotectora", md.escorpion, "fort", 18, "normal", True, 2.4),
    ("murcielago", "Murciélago dramático", md.murcielago, "fort", 19, "normal", True, 3.2),
    ("salamandra_lava", "Salamandra de lava", md.salamandra_lava, "fort", 20, "normal", True, 2.6),
    ("dragon_fuego", "Dragón de Fuego", md.dragon_fuego, "fort", 20, "jefe", True, 2.0),
]

# Los de la lista de arriba que ya tienen modelo facetado con animaciones propias ("kit": lo mueve juego3d/combate/<id>.gd): su modelo no sale de acá
# ni de monstruos_hd.py. id: alto del modelo nuevo, o (alto, radio, impulso) si además cambia de ancho o tiene ataques que lo mueven rápido, y al
# final el alcance de su golpe normal si pega de más lejos; lo demás (vida, ataque) sigue igual.
CON_KIT = {
    "raton_ladron": 0.86,                                   # herramientas/raton_ladron_juego.py
    "ardilla_bellotera": (1.15, 0.4, 9.0),                  # herramientas/ardilla_juego.py
    "mapache": (1.15, 0.42, 9.0),                           # herramientas/mapache_juego.py (Mapache Chatarrero; lo mueve ardilla_bellotera.gd)
    "erizo": (0.95, 0.36, 9.0),                             # herramientas/erizo_espadachin_juego.py (Erizo espadachín)
    "buho": (2.75, 0.6, 9.0, 2.1),                          # herramientas/buho_hechicero_juego.py (el Búho hechicero, primer élite)
    "cangrejo": (1.3, 0.45, 9.0),                           # herramientas/cangrejo_juego.py (Cangrejo boxeador)
    "gallo_bravo": (3.66, 1.0, 9.0, 2.4),                   # herramientas/gallo_espartano_juego.py (el Gallo espartano y sus cinco pollitos)
    "lobo_alfa": (3.66, 1.2, 9.0, 2.6),                     # herramientas/lobo_feroz_juego.py (el Lobo feroz; está en la lista de minijefes_monturas.py)
    "pulpo": (2.9, 0.8, 9.0, 1.9),                          # herramientas/pulpo_juego.py (Pulpo vanidoso; el alto cuenta la peluca con su velero)
    "oso_nieves": (1.72, 0.625, 9.0),                       # herramientas/oso_juego.py (Oso forzudo; lo mueve oso_forzudo.gd)
    "gaviota": (1.06, 0.45, 9.0),                           # herramientas/gaviota_juego.py (Gaviota chillona)
    "cocodrilo": (2.45, 0.8, 9.0, 2.6),                     # herramientas/tirano_juego.py (el Cocodrilo tirano, jefe del Pantano Pulga)
    "cabra_montes": (1.07, 0.5, 9.0),                       # herramientas/cabra_juego.py (Cabra montañista)
    "murcielago": (1.18, 0.583, 9.0),                       # herramientas/murcielago_juego.py (Murciélago dramático; lo mueve murcielago_dramatico.gd)
    "aguila_cumbres": (2.6, 0.95, 9.0, 2.4),               # herramientas/valkiria_juego.py (Águila valkiria; la mueve aguila_valkiria.gd; está en la lista de minijefes_nuevos.py)
    "escorpion": (1.98, 0.60, 9.0),                         # herramientas/escorpiona_juego.py (Escorpiona sobreprotectora; el alto cuenta la cola)
    "dragon_esmeralda": (6.6, 3.4, 12.0, 4.85),              # herramientas/dragon_esmeralda_jefe/esmeralda_juego.py (Dragón Esmeralda; la embestida y la picada necesitan el impulso)
}

# zona de la isla de los gatos -> la equivalente en la isla de los perros (mismo bioma y nivel)
EQUIVALENTE = {"bosque": "p_prado", "pueblo": "p_villa", "pantano": "p_cienaga", "puerto": "p_puerto",
               "montana": "p_picos", "fort": "p_fort"}

# Variantes que guardan su propio modelo porque el de su base cambió: el espectral sigue siendo el mapache de cajas de antes
# (arte3d/monstruos/mapache_espectral/), ahora que el mapache es el Chatarrero.
MODELO_PROPIO = {"mapache_espectral": "mapache_espectral"}
# Lo mismo sin cambiar qué sueltan: "modelo" sigue diciendo de quién es variante (de ahí sale su material) y "malla" con qué se ve.
MALLA_PROPIA = {"dragon_esmeralda_anciano": "dragon_esmeralda_antiguo", "buho_del_rey": "buho_antiguo", "buho_nival": "buho_antiguo",      # el búho de cajas de antes
                "escorpion_antiguo": "escorpion_cajas", "escorpion_magma": "escorpion_cajas",      # el escorpión de cajas de antes
                "escorpion_desierto": "escorpion_desierto",                        # el suyo, facetado (ver CENTRO_KIT)
                "caiman": "cocodrilo_antiguo",                                     # y el cocodrilo de antes
                "cangrejo_gigante": "cangrejo_gigante",                            # el suyo, facetado (ver CENTRO_KIT)
                "oso_glacial": "oso_antiguo",                                      # el oso de cajas de antes
                "gaviota_marina": "gaviota_antiguo", "gaviota_tormenta": "gaviota_antiguo",       # la gaviota de cajas de antes
                "cabra_hielo": "cabra_antigua", "carnero_rayo": "cabra_antigua",                  # la cabra de cajas de antes
                "murcielago_cripta": "murcielago_antiguo", "murcielago_electrico": "murcielago_antiguo", "murcielago_sombrio": "murcielago_antiguo"}      # y el murciélago
# Variantes del continente con modelo facetado y animaciones propias: (alto en el juego, radio, impulso, alcance de su golpe normal, kit, cuánto se
# agranda el modelo). La vida, el ataque y lo que suelta siguen saliendo de su nivel y de su base; el tinte no va: trae sus colores.
CENTRO_KIT = {"cangrejo_gigante": (2.6, 0.8, 9.0, 2.5, "cangrejo_maestro", 2.0),   # herramientas/cangrejo_maestro_juego.py (el maestro del boxeador)
              "escorpion_desierto": (2.04, 0.60, 9.0, 1.6, "escorpion_pistolero", 1.0)}   # herramientas/pistolero_juego.py (Escorpión pistolero; el alto cuenta la cola)
# Zonas donde hay alguno suelto sin ser un monstruo de ahí (los pone SUELTOS, en campamentos.py). Van en "zonas" porque el servidor solo da la
# experiencia ahí, y en "visita" para que los sorteos de campamentos no lo repartan por esas zonas.
VISITA = {"cangrejo_gigante": ["puerto", "p_puerto"]}                              # el maestro, entre sus alumnos

# continente central: id, nombre, modelo (de otro monstruo), zona, nivel, rango, agresivo, velocidad, escala, tinte
CENTRO = [
    # pasos (istmos y puentes) Nv 50–55
    ("cangrejo_gigante", "Cangrejo gigante", "cangrejo", "c_paso_oeste", 20, "normal", True, 2.2, 1.4, (1.2, 0.85, 0.75)),
    ("gaviota_marina", "Gaviota marina", "gaviota", "c_paso_este", 24, "normal", True, 3.0, 1.3, (0.9, 0.95, 1.15)),
    # Ruinas del Primer Rey Nv 50–60
    ("rata_ruinas", "Rata de las ruinas", "rata_granero", "c_ruinas", 22, "normal", True, 2.6, 1.3, (0.95, 0.95, 0.8)),
    ("murcielago_cripta", "Murciélago de la cripta", "murcielago", "c_ruinas", 28, "normal", True, 3.2, 1.25, (0.9, 0.85, 1.0)),
    ("escorpion_antiguo", "Escorpión antiguo", "escorpion", "c_ruinas", 34, "normal", True, 2.4, 1.3, (1.1, 1.05, 0.8)),
    ("buho_del_rey", "Búho del Rey", "buho", "c_ruinas", 40, "minijefe", True, 2.2, 1.5, (1.2, 1.1, 0.7)),
    # Selva Esmeralda Nv 55–65
    ("sapo_venenoso", "Sapo venenoso", "sapo", "c_selva", 30, "normal", True, 2.0, 1.3, (0.8, 1.2, 0.8)),
    ("pulga_selva", "Pulga de la selva", "pulga_gigante", "c_selva", 36, "normal", True, 3.0, 1.3, (0.85, 1.15, 0.85)),
    ("caiman", "Caimán de la selva", "cocodrilo", "c_selva", 42, "normal", True, 2.0, 1.2, (0.9, 1.1, 0.85)),
    ("dragon_esmeralda_anciano", "Dragón Esmeralda Anciano", "dragon_esmeralda", "c_selva", 50, "jefe", True, 2.0, 1.35, (0.85, 1.2, 0.9)),
    # Desierto de los Arenales Nv 55–65
    ("rata_desierto", "Rata del desierto", "rata_granero", "c_desierto", 30, "normal", True, 2.8, 1.25, (1.2, 1.05, 0.75)),
    ("escorpion_desierto", "Escorpión pistolero", "escorpion", "c_desierto", 38, "normal", True, 2.4, 1.3, (1.25, 1.1, 0.7)),
    ("lagarto_arena", "Lagarto de arena", "salamandra_lava", "c_desierto", 46, "minijefe", True, 2.6, 1.4, (1.2, 1.1, 0.75)),
    # Glaciar Bigote Blanco Nv 60–70
    ("cabra_hielo", "Cabra de hielo", "cabra_montes", "c_glaciar", 40, "normal", True, 2.8, 1.25, (0.85, 1.0, 1.25)),
    ("oso_glacial", "Oso glacial", "oso_nieves", "c_glaciar", 48, "normal", True, 2.2, 1.3, (0.85, 1.0, 1.3)),
    ("buho_nival", "Búho nival", "buho", "c_glaciar", 60, "jefe", True, 2.2, 1.8, (0.9, 1.05, 1.3)),
    # Cumbres de la Tormenta Nv 60–70
    ("gaviota_tormenta", "Gaviota de la tormenta", "gaviota", "c_tormenta", 42, "normal", True, 3.2, 1.3, (0.8, 0.85, 1.1)),
    ("carnero_rayo", "Carnero del rayo", "cabra_montes", "c_tormenta", 50, "normal", True, 2.8, 1.35, (1.15, 1.1, 0.7)),
    ("murcielago_electrico", "Murciélago eléctrico", "murcielago", "c_tormenta", 58, "minijefe", True, 3.2, 1.6, (1.2, 1.15, 0.6)),
    # Volcán Carbón Nv 70–80
    ("salamandra_ignea", "Salamandra ígnea", "salamandra_lava", "c_volcan", 62, "normal", True, 2.6, 1.3, (1.3, 0.85, 0.6)),
    ("escorpion_magma", "Escorpión de magma", "escorpion", "c_volcan", 70, "normal", True, 2.4, 1.35, (1.3, 0.75, 0.55)),
    ("dragon_fuego_anciano", "Dragón de Fuego Anciano", "dragon_fuego", "c_volcan", 80, "jefe", True, 2.0, 1.35, (1.3, 0.8, 0.6)),
    # Valle de las Sombras Nv 70–80
    ("murcielago_sombrio", "Murciélago sombrío", "murcielago", "c_sombra", 62, "normal", True, 3.2, 1.3, (0.8, 0.6, 1.15)),
    ("cuervo_sombras", "Cuervo de las sombras", "cuervo", "c_sombra", 68, "normal", True, 2.8, 1.5, (0.8, 0.6, 1.2)),
    ("mapache_espectral", "Mapache espectral", "mapache", "c_sombra", 76, "minijefe", True, 2.4, 1.6, (0.75, 0.75, 1.25)),
]

# Minijefes basados en las monturas (Lince salvaje, Lobo feroz, Jabalí bravo): sus modelos y cuadros de animación los
# hace herramientas/minijefes_monturas.py (este script solo escribe sus datos). "cuadros": tiene camina1/2, carga, golpe
# y especial; "especial": su ataque especial (juego3d/combate/especial_animal.gd).
ESPECIAL = {"lince_salvaje": "salto", "jabali_bravo": "embestida"}

# Criaturas facetadas con esqueleto y animaciones propias (modelos hechos con herramientas/prismas.py; este script solo escribe
# sus datos). "kit" dice qué script las mueve y qué ataques tienen (KITS en juego3d/combate/monstruo3d.gd). Para que una
# deje de ser jefe basta con cambiar su rango acá (y correr esto y campamentos.py).
# id, nombre, zona, nivel, rango, velocidad, alto (hasta la punta del halo), radio, alcance del golpe normal, impulso (lo más rápido
# que se mueve al saltar o embestir, en bloques por segundo: el servidor lo deja moverse hasta eso; fauna_astra.lua)
FACETADOS = [
    ("leon_alba", "León del Alba", "c_desierto", 50, "jefe", 3.8, 5.0, 1.3, 2.9, 20.0),     # leon_alba_juego.py · leon_alba.gd
]

# Los que pelean con una tabla de técnicas (juego/datos/ataques_monstruos.json, de herramientas/ataques_monstruos.py; los mueve criatura_tecnica.gd).
# De la ficha de esa tabla salen su nombre, tamaño, velocidad e impulso. El Sapo Ninja, el Lince Comando y el Jabalí Rockero reemplazan
# a los de antes sin cambiarles el id: conservan sus campamentos, lo que sueltan y su carta, y el modelo viejo sigue sirviendo al Sapo venenoso y a la montura.
# La Hiena Carroñera también reemplaza a la suya, en su misma carpeta (el modelo lo escribe carronera_juego.py, no las herramientas de los de cajas).
TECNICOS = {"sapo": "sapo_ninja", "lince_salvaje": "lince_comando", "jabali_bravo": "jabali_rockero", "hiena_carronera": "hiena_carronera",
            "salamandra_lava": "salamandra_malabarista", "cuervo": "cuervo_agorero", "rata_granero": "rata_granjera", "pulga_gigante": "pulga_luchadora",
            "caracol_barro": "caracol_ermitano", "armadillo_acorazado": "armadillo_caballero", "heraldo_cabrio": "heraldo_abismo",
            "pantera_selva": "pantera_muay_thai"}                                   # Nin, el invicto: su tabla y la del Tigre salen de muay_thai_tecnicas.py
# Los que no estaban: id, zona. En el mapa van solo donde dice SUELTOS (campamentos.py).
TECNICOS_NUEVOS = [("halcon_piloto", "bosque"),                                    # el compañero de aire del lince, en su campamento
                   ("bisonte_blindado", "bosque"),                                 # el tanque de ese mismo pelotón
                   ("zorrillo_granadero", "bosque"),                               # y el artillero
                   ("hiena_punk", "fort"),                                         # vive en las dos fortalezas, lejos de la Hiena Carroñera
                   ("tigre_muay_thai", "c_selva")]                                 # Ocho, el rival de la Pantera: en dos claros de la Selva Esmeralda


def ficha_tecnica(cual):
    """La ficha de su tabla. Las dos hienas, el Jabalí Rockero y el Zorrillo Granadero, entre otros, tienen la suya aparte (herramientas/punk_tecnicas.py, carronera_tecnicas.py...)."""
    propia = os.path.join(RAIZ, "juego", "datos", "ataques_%s.json" % cual)
    with open(propia if os.path.exists(propia) else os.path.join(RAIZ, "juego", "datos", "ataques_monstruos.json"), encoding="utf-8") as f:
        return json.load(f)[cual]["ficha"]


def tecnico(d, cual):
    f = ficha_tecnica(cual)
    assert not d or (d["nivel"], d["rango"]) == (f["nivel"], f["rango"]), "la tabla de %s está hecha para otro nivel o rango" % cual
    for k in ("cuadros", "especial", "sombra", "distancia"):
        d.pop(k, None)
    for k in ("nombre", "nivel", "rango", "agresivo", "velocidad", "alto", "radio", "alcance", "enfriamiento", "reaparece", "escala", "impulso"):
        d[k] = f[k]
    if f.get("elemento"):                                # el que lo trae pega y recibe con la tabla de elementos.gd
        d["elemento"] = f["elemento"]
    d["kit"] = d["malla"] = cual
    return d


# cuánto pesa cada rango sobre la base del nivel
MULT = {"normal": (1.0, 1.0, 1.0), "minijefe": (4.0, 1.3, 5.0), "jefe": (14.0, 1.7, 20.0)}
REAPARECE = {"normal": 25, "minijefe": 120, "jefe": 600}     # segundos


def modelo(mid, fn):
    if fn is None:
        return runpy.run_path(os.path.join(AQUI, "dragon_esmeralda.py"))["m"]
    return fn()


def stats(nivel, rango):
    mv, ma, me = MULT[rango]
    return {
        "vida": int(round((120 + 70 * nivel) * mv)),
        "ataque": int(round((10 + 6 * nivel) * ma)),
        "exp": int(round((20 + 12 * nivel + 0.6 * nivel * nivel) * me)),
    }


def main():
    solo_datos = SOLO_DATOS
    datos = []
    medidas = {}
    for (mid, nombre, fn, zona, nivel, rango, agresivo, vel) in MONSTRUOS:
        m = modelo(mid, fn)
        xs = [k[0] for k in m.v]; ys = [k[1] for k in m.v]; zs = [k[2] for k in m.v]
        y0 = min(ys)
        alto = (max(ys) - y0 + 1) * ex.VOXEL
        radio = max(max(xs) - min(xs) + 1, max(zs) - min(zs) + 1) * ex.VOXEL / 2.0
        medidas[mid] = (alto, radio)
        if not solo_datos and mid not in CON_KIT:
            vox = {(x, y - y0, z): c for (x, y, z), c in m.v.items()} if y0 else m.v
            centro = ((min(xs) + max(xs) + 1) / 2.0, (min(zs) + max(zs) + 1) / 2.0)
            P, N, T, C, I = ex.malla(vox, centro)
            carpeta = os.path.join(RAIZ, "arte3d", "monstruos", mid)
            os.makedirs(carpeta, exist_ok=True)
            ex.escribir_glb(os.path.join(carpeta, "modelo.glb"), mid, P, N, T, C, I)
            print("ok", mid, "caras", len(I) // 6, "alto", round(alto, 2), "radio", round(radio, 2))
        d = {"id": mid, "nombre": nombre, "zona": zona, "zonas": [zona, EQUIVALENTE[zona]], "nivel": nivel, "rango": rango,
             "agresivo": agresivo, "velocidad": vel, "alto": round(alto, 3), "radio": round(radio, 3),
             "alcance": round(max(1.2, radio + 0.9), 2), "enfriamiento": 1.6 if rango == "normal" else 2.0,
             "reaparece": REAPARECE[rango]}
        if mid in CON_KIT:
            q = CON_KIT[mid]
            if isinstance(q, tuple):
                d["alto"], d["radio"], d["impulso"] = q[:3]
                if len(q) > 3:
                    d["alcance"] = q[3]
            else:
                d["alto"] = q
            d["kit"] = mid
        d.update(stats(nivel, rango))
        datos.append(d)
    for (mid, nombre, base, zona, nivel, rango, agresivo, vel, escala, tinte) in CENTRO:
        alto, radio = medidas[base][0] * escala, medidas[base][1] * escala
        d = {"id": mid, "nombre": nombre, "zona": zona, "zonas": [zona], "nivel": nivel, "rango": rango, "agresivo": agresivo,
             "velocidad": vel, "alto": round(alto, 3), "radio": round(radio, 3), "alcance": round(max(1.2, radio + 0.9), 2),
             "enfriamiento": 1.6 if rango == "normal" else 2.0, "reaparece": REAPARECE[rango],
             "modelo": MODELO_PROPIO.get(mid, base), "escala": escala, "tinte": list(tinte)}
        if mid in MALLA_PROPIA:
            d["malla"] = MALLA_PROPIA[mid]
        if mid in CENTRO_KIT:
            d["alto"], d["radio"], d["impulso"], d["alcance"], d["kit"], d["escala"] = CENTRO_KIT[mid]
            del d["tinte"]
        if mid in VISITA:
            d["zonas"] += VISITA[mid]
            d["visita"] = VISITA[mid]
        d.update(stats(nivel, rango))
        datos.append(d)
    for (mid, nombre, base, zona, nivel, vel, escala) in mj.MINIJEFES:
        alto, radio = mj.medidas(base, escala)
        d = {"id": mid, "nombre": nombre, "zona": zona, "zonas": [zona, EQUIVALENTE[zona]], "nivel": nivel,
             "rango": "minijefe", "agresivo": True, "velocidad": vel, "alto": round(alto, 3), "radio": round(radio, 3),
             "alcance": round(max(1.2, radio + 0.9), 2), "enfriamiento": 2.0, "reaparece": REAPARECE["minijefe"],
             "escala": escala, "cuadros": True, "especial": ESPECIAL.get(mid)}
        if mid in CON_KIT:                                   # ya no es el de cajas: ni poses, ni escala, ni el especial de antes
            d["alto"], d["radio"], d["impulso"], d["alcance"] = CON_KIT[mid]
            d["kit"] = mid
            del d["escala"], d["cuadros"], d["especial"]
        d.update(stats(nivel, "minijefe"))
        datos.append(d)
    for (mid, nombre, base, zona, nivel, vel, escala, especial) in mn.NUEVOS:     # isla Nv 19–20; continente Nv 53–57
        alto, radio = mn.medidas(base, escala)
        d = {"id": mid, "nombre": nombre, "zona": zona, "zonas": [zona] + ([EQUIVALENTE[zona]] if zona in EQUIVALENTE else []),
             "nivel": nivel, "rango": "minijefe", "agresivo": True, "velocidad": vel, "alto": round(alto, 3),
             "radio": round(radio, 3), "alcance": round(max(1.2, radio + 0.9), 2), "enfriamiento": 2.0,
             "reaparece": REAPARECE["minijefe"], "escala": escala, "cuadros": True, "especial": especial}
        if mid in CON_KIT:                                   # ya no es la de cajas
            d["alto"], d["radio"], d["impulso"], d["alcance"] = CON_KIT[mid]
            d["kit"] = mid
            del d["escala"], d["cuadros"], d["especial"]
        d.update(stats(nivel, "minijefe"))
        datos.append(d)
    # Monstruos de hielo del Glaciar (diseños de monstruos_hielo.py, modelos y poses de monstruos_hielo_3d.py):
    # "hielo" dice qué efecto vivo les pone juego3d/combate/vida_hielo.gd (partículas, luces, puntas, flotar...).
    for (mid, nombre, nivel, rango, agresivo, vel, efecto, especial) in mh3.HIELO:
        alto, radio = mh3.medidas_de(mid)
        d = {"id": mid, "nombre": nombre, "zona": "c_glaciar", "zonas": ["c_glaciar"], "nivel": nivel, "rango": rango,
             "agresivo": agresivo, "velocidad": vel, "alto": round(alto, 3), "radio": round(min(radio, 2.2), 3),
             "alcance": round(max(1.2, min(radio, 2.2) + 0.9), 2), "enfriamiento": 1.6 if rango == "normal" else 2.0,
             "reaparece": REAPARECE[rango] * (3 if mid == "vigia_sin_rostro" else 1), "hielo": efecto}
        if especial:
            d["especial"] = especial
        if mid in mh3.DISTANCIA:
            d["distancia"] = mh3.DISTANCIA[mid]                  # ataque a distancia (tiro_hielo.gd)
        d.update(stats(nivel, rango))
        datos.append(d)
    # Monstruos de la Sombra (diseños de monstruos_oscuridad.py, modelos de monstruos_oscuridad_3d.py): "sombra" dice qué
    # cuerpo vivo les pone juego3d/combate/cuerpo_sombra.gd y qué efectos vida_sombra.gd.
    for (mid, nombre, nivel, rango, agresivo, vel, tipo, especial) in mo3.OSCURIDAD:
        alto, radio = mo3.medidas_de(mid)
        r = min(radio, 2.4)
        d = {"id": mid, "nombre": nombre, "zona": "c_sombra", "zonas": ["c_sombra"], "nivel": nivel, "rango": rango,
             "agresivo": agresivo, "velocidad": vel, "alto": round(alto, 3), "radio": round(r, 3),
             "alcance": round(max(1.2, r + 0.9), 2), "enfriamiento": 1.3 if mid == "sombrajo" else (1.6 if rango == "normal" else 2.0),
             "reaparece": REAPARECE[rango] * (3 if mid == "engendro_velo" else 1), "sombra": tipo}
        if especial:
            d["especial"] = especial
        if mid in mo3.DISTANCIA:
            d["distancia"] = mo3.DISTANCIA[mid]
        d.update(stats(nivel, rango))
        datos.append(d)
    for (mid, nombre, zona, nivel, rango, vel, alto, radio, alcance, impulso) in FACETADOS:
        d = {"id": mid, "nombre": nombre, "zona": zona, "zonas": [zona], "nivel": nivel, "rango": rango, "agresivo": True,
             "velocidad": vel, "alto": alto, "radio": radio, "alcance": alcance, "enfriamiento": 1.6 if rango == "normal" else 2.0,
             "reaparece": REAPARECE[rango], "kit": mid, "impulso": impulso}
        d.update(stats(nivel, rango))
        datos.append(d)
    for d in datos:
        if d["id"] in TECNICOS:
            st = {k: d.pop(k) for k in ("vida", "ataque", "exp")}
            tecnico(d, TECNICOS[d["id"]]).update(st)
    for (mid, zona) in TECNICOS_NUEVOS:
        d = {"id": mid, "zona": zona, "zonas": [zona] + ([EQUIVALENTE[zona]] if zona in EQUIVALENTE else [])}
        f = ficha_tecnica(mid)
        d.update(nivel=f["nivel"], rango=f["rango"])
        tecnico(d, mid).update(stats(d["nivel"], d["rango"]))
        datos.append(d)
    ruta = os.path.join(RAIZ, "juego", "datos", "monstruos.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"monstruos": datos}, f, ensure_ascii=False, indent=1)
    print(len(datos), "monstruos ->", ruta)


if __name__ == "__main__":
    main()
