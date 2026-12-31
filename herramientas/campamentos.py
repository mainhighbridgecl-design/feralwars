"""Campamentos de monstruos extra para farmear (cuenta-b).

Uso:  python3 herramientas/campamentos.py

Con un solo jugador alcanzaban los campamentos del mapa, pero con varios jugadores (y los bots) farmeando había que
pelearse los monstruos. Esto agrega en cada zona tantos campamentos nuevos como ya tenía (más o menos el doble),
con los mismos monstruos comunes de la zona y 3 monstruos por campamento, como los del generador del mundo.

No toca el mapa (eso es de cuenta-a): no cambia el terreno, las zonas ni juego/datos/mundo/. Arma cada continente en
memoria con herramientas/generar_mundo_v2.py, sin escribir nada, solo para saber qué celdas se pisan (las mismas
reglas que usa el generador para sus campamentos: se llega caminando, sin agua, lava, casas, caminos ni puentes, lejos
de las bases, el muñeco y el pueblo). Escribe juego/datos/campamentos.json ({"monstruos": [{tipo, x, z}]}), que
juego3d/combate/monstruos.gd suma a los puntos de juego/datos/mundo/indice.json.

Al final agrega, sueltos, los minijefes de las monturas (lince salvaje, jabalí bravo y lobo alfa; ver
herramientas/minijefes_monturas.py): uno de cada uno por isla, en su zona y lejos de los jefes. Usan su propio azar,
así que los campamentos de antes quedan en el mismo lugar.

Si cuenta-a vuelve a generar un continente, hay que correr esto otra vez para que los campamentos sigan en el suelo.

    python3 herramientas/campamentos.py --agrega

Solo pone, al final del archivo, los jefes con modelo propio ("kit" en monstruos.json) que todavía no están, en el lugar más
abierto y parejo de su zona (necesitan espacio para saltar y correr). No mueve ningún punto de los que ya había: los índices
de la red siguen siendo los mismos. También pone los SUELTOS que falten. Correr esto (y no el sorteo completo) cuando se suma un jefe: el mapa cambió desde el último
sorteo (ciudades y castillos), así que repetirlo movería cientos de campamentos.
"""
import contextlib, importlib.util, io, json, math, os, random

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDICE = os.path.join(RAIZ, "juego", "datos", "mundo", "indice.json")
DATOS = os.path.join(RAIZ, "juego", "datos", "monstruos.json")
SALIDA = os.path.join(RAIZ, "juego", "datos", "campamentos.json")
EQUIVALENTE = {"bosque": "p_prado", "pueblo": "p_villa", "pantano": "p_cienaga", "puerto": "p_puerto",
               "montana": "p_picos", "fort": "p_fort"}

SEPARACION = 8          # celdas (24 bloques) entre un campamento nuevo y cualquier monstruo o campamento
LEJOS_JEFE = 10         # celdas entre un campamento nuevo y un jefe o minijefe
LEJOS_MAZMORRA = 6      # celdas entre un campamento nuevo y la entrada de una mazmorra
LEJOS_BASE = 12         # celdas entre un campamento nuevo y una base, el muñeco o el pueblo (como el generador)
MINIMO = 4              # campamentos nuevos por zona, como mínimo (si caben)
POR_CAMPAMENTO = 3
LEJOS_MINIJEFE = 6      # celdas entre un minijefe de montura y cualquier otro monstruo (tiene espacio para pelear)
# Puestos a mano: el Cangrejo gigante, el maestro, entre tres Cangrejos boxeadores de cada puerto, en terreno parejo (los buscó
# pruebas/cangrejo_maestro.tscn con LUGARES=...). Sus zonas van en VISITA de exportar_monstruos.py.
SUELTOS = [("cangrejo_gigante", 577.5, 269.5), ("cangrejo_gigante", 2125.5, 499.5),
           # dos Halcones Piloto cuidan el campamento de cada Lince Comando (los buscó pruebas/campamento_soldados.tscn con LUGARES=1)
           ("halcon_piloto", 312.5, 436.5), ("halcon_piloto", 307.5, 430.5), ("halcon_piloto", 2182.5, 542.5), ("halcon_piloto", 2180.5, 548.5),
           # y un Bisonte Blindado, donde tiene espacio para correr (los buscó pruebas/bisonte_campamento.tscn con LUGARES=1)
           ("bisonte_blindado", 315.5, 431.5), ("bisonte_blindado", 2178.5, 555.5),
           # y un Zorrillo Granadero, donde tiene campo para tirar (pruebas/zorrillo_granadero.tscn con LUGARES=1 MUNDO=1)
           ("zorrillo_granadero", 316.5, 444.5), ("zorrillo_granadero", 2184.5, 537.5),
           # una Hiena Punk en cada fortaleza, en terreno parejo y lejos de los jefes (los buscó pruebas/hiena_punk.tscn con LUGARES=1 MUNDO=1)
           ("hiena_punk", 456.5, 164.5), ("hiena_punk", 1800.5, 324.5),
           # dos claros de la Selva Esmeralda para el Tigre Muay Thai, uno al norte y otro al sur (los buscó pruebas/tigre_muay_thai.tscn con LUGARES=1 MUNDO=1)
           ("tigre_muay_thai", 916.5, 235.5), ("tigre_muay_thai", 909.5, 617.5)]
# La Pantera Muay Thai del continente vive al lado del Tigre del norte, a 10 bloques y en piso parejo: cuando se ven, se desafían (muay_thai.gd)
JUNTO = {"pantera_selva": (906.5, 235.5)}
SOLO_SUELTOS = {"halcon_piloto", "bisonte_blindado", "zorrillo_granadero"}         # comunes que viven solo donde se los puso: el sorteo no los reparte por su zona


def _generador():
    spec = importlib.util.spec_from_file_location("generar_mundo_v2", os.path.join(RAIZ, "herramientas", "generar_mundo_v2.py"))
    gm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gm)
    return gm


def _continente(gm, que):
    """Arma el continente en memoria (no escribe nada) y devuelve las tablas del generador que hacen falta."""
    S = dict(gm.ESPECS[que]) if que != "centro" else gm._centro(gm.SALIDA)
    if S["origen"] is None:
        S["origen"] = gm._origen(que)
    with contextlib.redirect_stdout(io.StringIO()):
        armar, validar, monstruos, _est = gm.generar(S)
        armar()
        validar()
    return dict(zip(monstruos.__code__.co_freevars, (c.cell_contents for c in monstruos.__closure__)))


def _campamentos(puntos, rangos):
    """Agrupa los puntos comunes que ya hay en campamentos (mismo tipo, a menos de 15 bloques): [(tipo, x, z)]."""
    grupos = []
    for p in puntos:
        if rangos.get(p["tipo"]) != "normal":
            continue
        for g in grupos:
            if g["tipo"] == p["tipo"] and any(math.hypot(p["x"] - q["x"], p["z"] - q["z"]) < 15 for q in g["pts"]):
                g["pts"].append(p)
                break
        else:
            grupos.append({"tipo": p["tipo"], "pts": [p]})
    return [(g["tipo"], sum(q["x"] for q in g["pts"]) / len(g["pts"]), sum(q["z"] for q in g["pts"]) / len(g["pts"])) for g in grupos]


def _modulo(nombre):
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(RAIZ, "herramientas", nombre + ".py"))
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def _minijefes(T, que, existentes, salida, celda, lejos_de, mazmorras, jefes, r, E, OX, OZ, lista=None):
    """Un Lince salvaje, un Jabalí bravo y un Lobo alfa (herramientas/minijefes_monturas.py) en cada isla, en su zona.
    Van al final del archivo: los campamentos de arriba no cambian (los índices de la red siguen siendo los mismos).
    `lista`: [(id, zona)] (por omisión los de las monturas). Las zonas del continente central no tienen equivalente."""
    if lista is None:
        lista = [(mid, zona) for mid, _nombre, _base, zona, *_ in _modulo("minijefes_monturas").MINIJEFES]
    VIS, camino, puente, lava, zona_de_celda = T["VISIBLES"], T["camino"], T["puente"], T["lava"], T["zona_de_celda"]
    ocupadas = [celda(p["x"], p["z"]) for p in existentes + salida]
    puestos = []
    for mid, zona in lista:
        k = zona if que != "perros" else EQUIVALENTE.get(zona)
        if k not in T["ZONAS"]:
            continue
        cand = []
        for holgura, lejos in ((2, LEJOS_MINIJEFE), (1, LEJOS_MINIJEFE - 2)):   # si no cabe, se conforma con menos espacio
            cand = [c for c in VIS if zona_de_celda(*c) == k and not camino[c[1], c[0]] and not puente[c[1], c[0]] and not lava[c[1], c[0]]
                    and all((c[0] + dx, c[1] + dz) in VIS and not lava[c[1] + dz, c[0] + dx]
                            for dx in range(-holgura, holgura + 1) for dz in range(-holgura, holgura + 1))
                    and min(abs(c[0] - a) + abs(c[1] - b) for (a, b) in lejos_de) > LEJOS_BASE
                    and all(abs(c[0] - a) + abs(c[1] - b) >= LEJOS_MAZMORRA for (a, b) in mazmorras)
                    and all(math.hypot(c[0] - a, c[1] - b) >= LEJOS_JEFE for (a, b) in jefes + puestos)
                    and all(math.hypot(c[0] - a, c[1] - b) >= lejos for (a, b) in ocupadas)]
            if cand:
                break
        if not cand:
            print("sin lugar para", mid, "en", k)
            continue
        cand.sort()
        c = r.choice(cand)
        puestos.append(c)
        yield {"tipo": mid, "x": round(c[0] * E + E / 2.0 + OX, 2), "z": round(c[1] * E + E / 2.0 + OZ, 2)}
        print(f"{k:14s} minijefe {mid} en la celda {c}")


ARENA = 6               # celdas (18 bloques) de terreno parejo alrededor de un jefe con ataques de salto y embestida
LEJOS_CAMINO = 8        # celdas entre un jefe con ataques propios y el camino más cercano


def agregar_jefes():
    """Suma al final del archivo los jefes con "kit" que falten (ver arriba)."""
    gm = _generador()
    E = gm.E
    lista = json.load(open(DATOS, encoding="utf-8"))["monstruos"]
    rangos = {m["id"]: m["rango"] for m in lista}
    datos = json.load(open(SALIDA, encoding="utf-8"))
    salida = datos["monstruos"]
    existentes = json.load(open(INDICE, encoding="utf-8"))["monstruos"]
    sueltos = [s for s in SUELTOS if all(p["tipo"] != s[0] or math.hypot(p["x"] - s[1], p["z"] - s[2]) > 1 for p in salida)]
    salida += [{"tipo": t, "x": x, "z": z} for (t, x, z) in sueltos]
    if sueltos:
        with open(SALIDA, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
        print("sueltos:", sueltos)
    faltan = [m for m in lista if m.get("kit") and m["rango"] != "normal" and all(p["tipo"] != m["id"] for p in salida)]
    if not faltan:
        print("no falta ningún jefe")
        return
    S = gm._centro(gm.SALIDA)
    if S["origen"] is None:
        S["origen"] = gm._origen("centro")
    with contextlib.redirect_stdout(io.StringIO()):
        armar, validar, monstruos, _est = gm.generar(S)
        armar()
        validar()
    T = {}
    for f in (validar, monstruos):
        T.update(zip(f.__code__.co_freevars, (c.cell_contents for c in f.__closure__)))
    OX, OZ, VIS, alto = T["OX"], T["OZ"], T["VISIBLES"], T["HB"]
    celda = lambda x, z: (int((x - OX) // E), int((z - OZ) // E))
    mazmorras = [c for (c, _t, _n, _v) in T["MAZMORRAS"]]
    lejos_de = [c for c in (T["APAR_G"], T["APAR_P"], T["MUNECO"], T["PUEBLO"]) if c]
    caminos = [(x, z) for z, x in zip(*T["camino"].nonzero())]
    disco = [(dx, dz) for dx in range(-ARENA, ARENA + 1) for dz in range(-ARENA, ARENA + 1) if dx * dx + dz * dz <= ARENA * ARENA]
    for m in faltan:
        todos = existentes + salida
        comunes = [celda(p["x"], p["z"]) for p in todos if rangos.get(p["tipo"]) == "normal"]
        jefes = [celda(p["x"], p["z"]) for p in todos if rangos.get(p["tipo"]) != "normal"]
        mejor = None
        for c in sorted(VIS):
            if (T["zona_de_celda"](*c) != m["zona"] or T["camino"][c[1], c[0]] or T["puente"][c[1], c[0]] or T["lava"][c[1], c[0]]
                    or any(abs(c[0] - a) + abs(c[1] - b) <= LEJOS_BASE for (a, b) in lejos_de)
                    or any(abs(c[0] - a) + abs(c[1] - b) < LEJOS_MAZMORRA + 4 for (a, b) in mazmorras)
                    or any(math.hypot(c[0] - a, c[1] - b) < LEJOS_JEFE + 4 for (a, b) in jefes)
                    or any(math.hypot(c[0] - a, c[1] - b) < LEJOS_MINIJEFE for (a, b) in comunes)
                    or any(math.hypot(c[0] - a, c[1] - b) < LEJOS_CAMINO for (a, b) in caminos)):       # que no ataque al que va de paso
                continue
            h = alto[c[1], c[0]]
            libre = sum({0: 1.0, 1: 0.7}.get(abs(int(alto[c[1] + dz, c[0] + dx]) - int(h)), 0.0) for (dx, dz) in disco
                        if (c[0] + dx, c[1] + dz) in VIS and not T["lava"][c[1] + dz, c[0] + dx])
            if mejor is None or libre > mejor[0]:
                mejor = (libre, c)
        if mejor is None:
            print("sin lugar para", m["id"], "en", m["zona"])
            continue
        c = mejor[1]
        salida.append({"tipo": m["id"], "x": round(c[0] * E + E / 2.0 + OX, 2), "z": round(c[1] * E + E / 2.0 + OZ, 2)})
        print(m["id"], "en", salida[-1], "· terreno parejo alrededor: %d %%" % round(100.0 * mejor[0] / len(disco)))
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def main():
    gm = _generador()
    E = gm.E
    lista = json.load(open(DATOS, encoding="utf-8"))["monstruos"]
    rangos = {m["id"]: m["rango"] for m in lista}
    existentes = json.load(open(INDICE, encoding="utf-8"))["monstruos"]
    salida, resumen, minijefes, nuevos_mj = [], [], [], []
    import sys
    argv, sys.argv = sys.argv, sys.argv[:1]
    mn = _modulo("minijefes_nuevos")                       # águila, hiena, armadillo, cangrejo ermitaño, pantera
    sys.argv = argv
    lista_nuevos = [(mid, zona) for mid, _n, _b, zona, *_ in mn.NUEVOS]
    for que in ("gatos", "perros", "centro"):
        T = _continente(gm, que)
        OX, OZ, SEM = T["OX"], T["OZ"], T["SEM"]
        VIS, camino, puente, lava = T["VISIBLES"], T["camino"], T["puente"], T["lava"]
        zona_de_celda, APAR_P = T["zona_de_celda"], T["APAR_P"]
        celda = lambda x, z: (int((x - OX) // E), int((z - OZ) // E))
        r = random.Random(900 + SEM)
        lejos_de = [c for c in (T["APAR_G"], APAR_P, T["MUNECO"], T["PUEBLO"]) if c]
        mazmorras = [c for (c, _t, _n, _v) in T["MAZMORRAS"]]
        ocupadas = [celda(p["x"], p["z"]) for p in existentes]                       # todo monstruo que ya hay
        jefes = [celda(p["x"], p["z"]) for p in existentes if rangos.get(p["tipo"]) != "normal"]
        for k in T["ZONAS"]:
            comunes = sorted((m for m in lista if k in m.get("zonas", [m["zona"]]) and k not in m.get("visita", []) and m["rango"] == "normal"
                              and m["id"] not in SOLO_SUELTOS), key=lambda m: m["nivel"])
            if not comunes:
                continue
            ids = {m["id"] for m in comunes}
            en_zona = [p for p in existentes if zona_de_celda(*celda(p["x"], p["z"])) == k]
            antes = [c for c in _campamentos(en_zona, rangos) if c[0] in ids]
            cand = [c for c in VIS if zona_de_celda(*c) == k and not camino[c[1], c[0]] and not puente[c[1], c[0]] and not lava[c[1], c[0]]
                    and min(abs(c[0] - a) + abs(c[1] - b) for (a, b) in lejos_de) > LEJOS_BASE
                    and all(abs(c[0] - a) + abs(c[1] - b) >= LEJOS_MAZMORRA for (a, b) in mazmorras)
                    and (max(m["nivel"] for m in comunes) <= 10 or not APAR_P
                         or math.hypot(c[0] - APAR_P[0], c[1] - APAR_P[1]) > gm.INICIO_PERROS + 10)]
            cand.sort()
            r.shuffle(cand)
            meta = max(MINIMO, len(antes))
            cerca_de = ocupadas                                                       # también las de zonas vecinas
            nuevos = []
            for c in cand:
                if len(nuevos) >= meta:
                    break
                if any(math.hypot(c[0] - a, c[1] - b) < LEJOS_JEFE for (a, b) in jefes):
                    continue
                if all(math.hypot(c[0] - a, c[1] - b) >= SEPARACION for (a, b) in cerca_de + nuevos):
                    nuevos.append(c)
            # tipo de cada campamento nuevo: el que menos campamentos tiene en la zona (parejo entre los comunes)
            cuenta = {m["id"]: sum(1 for t, _x, _z in antes if t == m["id"]) for m in comunes}
            nuevos.sort(key=lambda c: (c[1], c[0]))
            hechos = {}
            for c in nuevos:
                tipo = min(comunes, key=lambda m: (cuenta[m["id"]], m["nivel"]))["id"]
                cuenta[tipo] += 1
                hechos[tipo] = hechos.get(tipo, 0) + 1
                vecinas = [v for v in ((c[0] + dx, c[1] + dz) for dx in range(-2, 3) for dz in range(-2, 3)) if v in VIS and not lava[v[1], v[0]]]
                for v in r.sample(vecinas, min(POR_CAMPAMENTO, len(vecinas))):
                    salida.append({"tipo": tipo, "x": round(v[0] * E + r.uniform(0.6, 2.4) + OX, 2),
                                   "z": round(v[1] * E + r.uniform(0.6, 2.4) + OZ, 2)})
            resumen.append((k, len(antes), len(nuevos), hechos))
        if que != "centro":
            rm = random.Random(4200 + SEM)                                           # su propio azar: no mueve los campamentos
            minijefes.extend(_minijefes(T, que, existentes, salida + minijefes, celda, lejos_de, mazmorras, jefes, rm, E, OX, OZ))
        # los minijefes nuevos (Nv 38–57) van después de todo, con su propio azar: nada de lo anterior se mueve
        T_ = (T, celda, lejos_de, mazmorras, jefes, E, OX, OZ, SEM)
        nuevos_mj.append((que, T_))
    salida += minijefes
    for que, (T, celda, lejos_de, mazmorras, jefes, E, OX, OZ, SEM) in nuevos_mj:
        rn = random.Random(5300 + SEM)
        salida += list(_minijefes(T, que, existentes, salida, celda, lejos_de, mazmorras, jefes, rn, E, OX, OZ, lista_nuevos))
    # los minijefes de hielo del Glaciar (Cristarácnido, Gólem de Glaciar, Vigía Sin Rostro; dic 2026), con su azar
    hielo = [(m["id"], "c_glaciar") for m in lista if m.get("hielo") and m["rango"] != "normal"]
    for que, (T, celda, lejos_de, mazmorras, jefes, E, OX, OZ, SEM) in nuevos_mj:
        if que == "centro" and hielo:
            rh = random.Random(6100 + SEM)
            salida += list(_minijefes(T, que, existentes, salida, celda, lejos_de, mazmorras, jefes, rh, E, OX, OZ, hielo))
    # los minijefes de la Sombra (Ojo del Abismo, Gólem Abismal, Engendro del Velo; dic 2026), al final, con su azar
    sombra = [(m["id"], "c_sombra") for m in lista if m.get("sombra") and m["rango"] != "normal"]
    for que, (T, celda, lejos_de, mazmorras, jefes, E, OX, OZ, SEM) in nuevos_mj:
        if que == "centro" and sombra:
            rs = random.Random(6200 + SEM)
            salida += list(_minijefes(T, que, existentes, salida, celda, lejos_de, mazmorras, jefes, rs, E, OX, OZ, sombra))
    for p in salida:
        if p["tipo"] in JUNTO:
            p["x"], p["z"] = JUNTO[p["tipo"]]
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump({"nota": "Campamentos extra para farmear (herramientas/campamentos.py). Se suman a los de mundo/indice.json.",
                   "monstruos": salida}, f, ensure_ascii=False, indent=1)
    for k, a, n, h in resumen:
        print(f"{k:14s} campamentos antes {a:3d}  nuevos {n:3d}  {h}")
    print("campamentos antes", sum(a for _k, a, _n, _h in resumen), " nuevos", sum(n for _k, _a, n, _h in resumen),
          " monstruos nuevos", len(salida))


if __name__ == "__main__":
    import sys
    if set(sys.argv[1:]) - {"--agrega"}:
        sys.exit(__doc__)                    # un argumento que no conoce no puede terminar en el sorteo completo
    agregar_jefes() if "--agrega" in sys.argv[1:] else main()
