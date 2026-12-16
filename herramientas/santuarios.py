"""Santuarios elementales: mazmorras para grupo al estilo de las del WoW.

Escribe juego/datos/santuarios.json (lo leen el cliente, juego3d/santuarios/, y el servidor,
servidor/modulos/santuarios.lua).

- Un lugar nuevo en el continente central, el Círculo de los Elementos, con un portal por elemento.
- Seis santuarios, uno por elemento, escalonados del nivel 30 al 80. Cada uno tiene los tres jefes
  elementales de su elemento (juego/datos/jefes_elementales.json): dos en el camino y el último.
- Del tamaño de una mazmorra del WoW (plano(), abajo): unos 600 bloques de recorrido, con salas, pasillos y curvas.
  Antes de cada jefe hay un tramo con 5 grupos de esbirros del elemento (monstruos de monstruos.json con la fuerza
  del santuario); al limpiarlo se abre la arena del jefe, y al caer el jefe se abre el tramo siguiente.
- Tres dificultades: Normal, Heroica y Mítica. Cada una pide más nivel y hace a los jefes más duros.
- Botín: cada jefe da su botín una vez por semana por dificultad (se reinicia el miércoles a las
  09:00 de Chile). Se puede volver a entrar, pero sin botín; la experiencia sí se gana siempre.

Las cuentas de vida, ataque y experiencia son las de herramientas/exportar_monstruos.py para un "jefe".

    cd herramientas && python3 santuarios.py
"""
import json
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
JEFES = os.path.join(RAIZ, "juego", "datos", "jefes_elementales.json")
SALIDA = os.path.join(RAIZ, "juego", "datos", "santuarios.json")

# El lugar: una explanada en las Ruinas del Primer Rey, cerca del centro del continente.
# x - 1 y z - 1 son múltiplos de 3 (las celdas del mapa); "medio" = celdas de 3 a cada lado del centro.
LUGAR = {"nombre": "Círculo de los Elementos", "x": 1273, "y": 21, "z": 292, "medio": 7,
         "radio_portales": 13.5}

# Las salas de cada grupo: lejos del mapa (las expediciones usan z = -1024).
# Cada grupo tiene su santuario lejos del mapa, en (x, z) + su plano; los grupos van uno al lado del otro cada "paso".
SALAS = {"x": -3072, "z": -3072, "y": 32, "paso": 480, "max_grupo": 5}

# Reinicio semanal: miércoles 12:00 UTC (09:00 en Chile).
SEMANA = {"desde": 6 * 86400 + 12 * 3600, "largo": 7 * 86400}

DIFICULTADES = {
    "normal":  {"nombre": "Normal",  "nivel": 0,  "vida": 1.0, "ataque": 1.0,  "oro": 1.0, "rareza": "superior",
                "materiales": 2, "esencia": 0, "texto": "Para conocer el santuario."},
    "heroica": {"nombre": "Heroica", "nivel": 5,  "vida": 2.2, "ataque": 1.35, "oro": 1.8, "rareza": "epico",
                "materiales": 4, "esencia": 1, "texto": "Más vida y más daño. Mejor botín."},
    "mitica":  {"nombre": "Mítica",  "nivel": 10, "vida": 4.0, "ataque": 1.7,  "oro": 3.0, "rareza": "legendario",
                "materiales": 6, "esencia": 2, "texto": "Para grupos fuertes. El mejor botín."},
}
ORDEN_DIF = ["normal", "heroica", "mitica"]

# Del nivel 30 al 80. Jefes en orden: el tercero es el último del santuario.
SANTUARIOS = [
    ("naturaleza", "Santuario del Bosque Antiguo", 30, ["floravora", "musgarra", "petrok"]),
    ("agua", "Santuario de las Mareas Heladas", 40, ["nerelia", "glaciarca", "abisalia"]),
    ("electrico", "Santuario de la Tormenta", 50, ["voltacornio", "fulgora", "raiju"]),
    ("fuego", "Templo de las Nueve Llamas", 60, ["kyubira", "solenne", "ignarok"]),
    ("luz", "Santuario del Alba", 70, ["lysandra", "ofaniel", "kirion"]),
    ("oscuridad", "Santuario del Vacío", 80, ["umbrahyd", "mortcervo", "septimora"]),
]

# Ataque especial de cada elemento (juego3d/santuarios/jefe_santuario.gd lo dibuja):
#   circulo: un área bajo el que ataca, avisada antes · onda: un anillo alrededor del jefe (hay que alejarse)
ESPECIAL = {
    "fuego": "Lluvia de brasas", "agua": "Lanzas de hielo", "naturaleza": "Espinas del bosque",
    "electrico": "Descarga del trueno", "luz": "Juicio del alba", "oscuridad": "Pozo del vacío",
}
NIVEL_MAX = 80

# Esbirros de cada elemento (ids de monstruos.json: se usa su modelo y su tono).
ESBIRROS = {
    "naturaleza": ["sapo_venenoso", "caiman"], "agua": ["cabra_hielo", "oso_glacial"],
    "electrico": ["gaviota_tormenta", "carnero_rayo"], "fuego": ["salamandra_ignea", "escorpion_magma"],
    "luz": ["rata_desierto", "escorpion_desierto"], "oscuridad": ["cuervo_sombras", "murcielago_sombrio"],
}

# ------------------------------------------------------------------ el plano (del tamaño de una mazmorra del WoW)
# Recorrido: sala de entrada -> tramo 1 (salas y pasillos con curvas, con grupos de esbirros) -> arena del jefe 1 ->
# tramo 2 -> arena 2 -> tramo 3 -> arena del jefe final. Unos 600 bloques de punta a punta.
# Coordenadas locales (bloques) desde el centro de la sala de entrada; "adelante" es -z.
# Piezas: {"t": "rect", x0, z0, x1, z1} o {"t": "circ", x, z, r}; "clase": entrada, sala, pasillo, arena.
# Puertas: "E<n>" (entrada a la arena n: se abre al limpiar el tramo n) y "S<n>" (salida: se abre al caer el jefe n);
#   {x, z, eje ("x": la reja cruza de oeste a este), ancho}.
ANCHO_PASILLO = 7
DIRS = {"N": (0, -1), "E": (1, 0), "O": (-1, 0)}
RADIO_ARENA = [22, 22, 26]


def plano(semilla):
    import random
    rnd = random.Random(semilla)
    piezas, puertas, arenas, tramos = [], [], [], []

    def rect(cx, cz, w, d, clase):
        piezas.append({"t": "rect", "x0": round(cx - w / 2, 2), "z0": round(cz - d / 2, 2),
                       "x1": round(cx + w / 2, 2), "z1": round(cz + d / 2, 2), "clase": clase})

    def pasillo(p, dire, largo):
        dx, dz = DIRS[dire]
        fin = (p[0] + dx * largo, p[1] + dz * largo)
        cx, cz = (p[0] + fin[0]) / 2, (p[1] + fin[1]) / 2
        if dx:
            rect(cx, cz, abs(fin[0] - p[0]) + 1, ANCHO_PASILLO, "pasillo")
        else:
            rect(cx, cz, ANCHO_PASILLO, abs(fin[1] - p[1]) + 1, "pasillo")
        return fin

    def sala(p, dire, w, d, sale):
        """Sala que se entra yendo hacia dire (w: ancho de costado, d: largo); sale hacia "sale". Devuelve (centro, salida)."""
        dx, dz = DIRS[dire]
        c = (p[0] + dx * d / 2, p[1] + dz * d / 2)
        if dx:
            rect(c[0], c[1], d, w, "sala")
            mitad = {"N": w / 2, "E": d / 2, "O": d / 2}
        else:
            rect(c[0], c[1], w, d, "sala")
            mitad = {"N": d / 2, "E": w / 2, "O": w / 2}
        sx, sz = DIRS[sale]
        return c, (c[0] + sx * mitad[sale], c[1] + sz * mitad[sale])

    # sala de entrada
    rect(0, 0, 22, 22, "entrada")
    p = (0, -11)
    lado = rnd.choice(["E", "O"])
    for n in range(1, 4):
        grupos_en = []              # centros (x, z, w, d) donde va un grupo
        inicio = (p[0], p[1] + 3) if n == 1 else (p[0], p[1] + 4)
        p = pasillo(p, "N", rnd.randint(16, 22))
        c, p = sala(p, "N", rnd.randint(22, 28), rnd.randint(20, 24), lado)
        grupos_en.append(c)
        p = pasillo(p, lado, rnd.randint(22, 30))
        c, p = sala(p, lado, rnd.randint(20, 24), rnd.randint(22, 28), "N")
        grupos_en.append(c)
        mid = pasillo(p, "N", rnd.randint(24, 30))
        grupos_en.append(((p[0] + mid[0]) / 2, (p[1] + mid[1]) / 2))        # uno en el pasillo largo
        p = mid
        vuelta = "O" if lado == "E" else "E"
        c, p = sala(p, "N", rnd.randint(24, 30), rnd.randint(22, 26), vuelta)
        grupos_en.append(c)
        p = pasillo(p, vuelta, rnd.randint(18, 26))
        c, p = sala(p, vuelta, rnd.randint(20, 24), rnd.randint(20, 24), "N")
        grupos_en.append(c)
        p = pasillo(p, "N", rnd.randint(14, 18))
        # arena del jefe n
        r = RADIO_ARENA[n - 1]
        centro = (p[0], p[1] - r)
        piezas.append({"t": "circ", "x": centro[0], "z": centro[1], "r": r, "clase": "arena", "jefe": n})
        puertas.append({"id": "E%d" % n, "x": p[0], "z": p[1] + 0.5, "eje": "x", "ancho": ANCHO_PASILLO})
        arenas.append({"x": centro[0], "z": centro[1], "r": r, "entrada": {"x": p[0], "z": p[1] - 3}})
        tramos.append({"inicio": {"x": inicio[0], "z": inicio[1]}, "grupos": grupos_en})
        p = (centro[0], centro[1] - r)
        if n < 3:
            puertas.append({"id": "S%d" % n, "x": p[0], "z": p[1] - 0.5, "eje": "x", "ancho": ANCHO_PASILLO})
        lado = vuelta
    xs = [q.get("x0", q.get("x", 0) - q.get("r", 0)) for q in piezas]
    xe = [q.get("x1", q.get("x", 0) + q.get("r", 0)) for q in piezas]
    zs = [q.get("z0", q.get("z", 0) - q.get("r", 0)) for q in piezas]
    ze = [q.get("z1", q.get("z", 0) + q.get("r", 0)) for q in piezas]
    caja = {"x0": min(xs), "z0": min(zs), "x1": max(xe), "z1": max(ze)}
    return {"piezas": piezas, "puertas": puertas, "arenas": arenas, "tramos": tramos, "caja": caja}


def poblar(tramos, elemento, nivel, semilla):
    """Los grupos de esbirros de cada tramo, con la fuerza del santuario (un poco más que el jefe anterior)."""
    import random
    rnd = random.Random(semilla * 7 + 1)
    tipos = ESBIRROS[elemento]
    for n, t in enumerate(tramos, start=1):
        nv = min(NIVEL_MAX, nivel + 2 * (n - 1))
        t.update({"nivel": nv, "vida": int(round((120 + 70 * nv) * 2.0)), "ataque": int(round((10 + 6 * nv) * 1.2)),
                  "exp": int(round((20 + 12 * nv + 0.6 * nv * nv) * 2.0))})
        esb = []
        for g, (gx, gz) in enumerate(t.pop("grupos")):
            cuantos = 3 if g < 4 else 4
            for k in range(cuantos):
                a = k * 2 * math.pi / cuantos + rnd.random() * 0.5
                esb.append({"tipo": tipos[(k + g) % len(tipos)], "grupo": g + 1,
                            "x": round(gx + math.cos(a) * 2.2, 2), "z": round(gz + math.sin(a) * 2.2, 2)})
        t["esbirros"] = esb


def stats_jefe(nivel, ultimo):
    """Las de un jefe de herramientas/exportar_monstruos.py; los dos primeros, un poco menos de vida."""
    vida = (120 + 70 * nivel) * 14.0 * (1.0 if ultimo else 0.7)
    ataque = (10 + 6 * nivel) * 1.7
    exp = (20 + 12 * nivel + 0.6 * nivel * nivel) * 20.0 * (1.0 if ultimo else 0.6)
    return int(round(vida)), int(round(ataque)), int(round(exp))


def main():
    jefes = {d["id"]: d for d in json.load(open(JEFES, encoding="utf-8"))["jefes"]}
    lista = []
    n = len(SANTUARIOS)
    for i, (elemento, nombre, nivel, ids) in enumerate(SANTUARIOS):
        angulo = -math.pi / 2 + i * 2 * math.pi / n           # el primero, al norte
        r = LUGAR["radio_portales"]
        tramo = math.ceil(nivel / 10)
        salas = []
        for k, jid in enumerate(ids):
            j = jefes[jid]
            ultimo = k == len(ids) - 1
            nv = min(NIVEL_MAX, nivel + 2 * k)
            vida, ataque, exp = stats_jefe(nv, ultimo)
            alto, radio = float(j["alto"]), float(j["radio"])
            salas.append({
                "id": jid, "nombre": j["nombre"], "titulo": j["titulo"], "nivel": nv,
                "vida": vida, "ataque": ataque, "exp": exp, "oro": nv * (30 if ultimo else 15),
                "alto": round(alto, 3), "radio": round(radio, 3),
                "alcance": round(radio + 1.6, 2), "velocidad": 2.4 if ultimo else 2.6,
                "enfriamiento": 2.2, "especial_cada": 7.0 if ultimo else 8.5, "ultimo": ultimo,
                "especial_texto": (j.get("habilidades") or [ESPECIAL[elemento]])[0].split(":")[0].strip(),
            })
        c = jefes[ids[0]]["color"]
        pl = plano(i + 11)
        poblar(pl["tramos"], elemento, nivel, i + 11)
        lista.append({
            "id": elemento, "nombre": nombre, "elemento": elemento,
            "nombre_elemento": jefes[ids[0]]["nombre_elemento"], "nivel": nivel, "tramo": tramo,
            "color": "%02x%02x%02x" % tuple(int(round(min(1.0, float(v)) * 255)) for v in c[:3]),
            "especial": ESPECIAL[elemento],
            "portal": {"x": round(LUGAR["x"] + 0.5 + math.cos(angulo) * r, 2),
                       "z": round(LUGAR["z"] + 0.5 + math.sin(angulo) * r, 2),
                       "angulo": round(angulo, 4)},
            "materiales": ["mat_%d_a" % tramo, "mat_%d_b" % tramo],
            "esencia": "mat_%d_esencia" % tramo, "nucleo": "mat_%d_nucleo" % tramo,
            "jefes": salas, "plano": pl,
        })
    datos = {
        "_nota": "Generado por herramientas/santuarios.py. Mazmorras de grupo (como las del WoW): "
                 "3 jefes por santuario, 3 dificultades, botín una vez por semana por jefe y dificultad.",
        "lugar": LUGAR, "salas": SALAS, "semana": SEMANA, "nivel_max": NIVEL_MAX,
        "dificultades": DIFICULTADES, "orden_dificultades": ORDEN_DIF, "santuarios": lista,
    }
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print("escrito", SALIDA)
    for s in lista:
        print(" ", s["nivel"], s["nombre"], [(j["nombre"], j["nivel"], j["vida"], j["ataque"]) for j in s["jefes"]])


if __name__ == "__main__":
    main()
