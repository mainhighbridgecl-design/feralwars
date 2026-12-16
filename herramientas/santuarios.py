"""Santuarios elementales: mazmorras para grupo al estilo de las del WoW.

Escribe juego/datos/santuarios.json (lo leen el cliente, juego3d/santuarios/, y el servidor,
servidor/modulos/santuarios.lua).

- Un lugar nuevo en el continente central, el Círculo de los Elementos, con un portal por elemento.
- Seis santuarios, uno por elemento, escalonados del nivel 30 al 80. Cada uno tiene los tres jefes
  elementales de su elemento (juego/datos/jefes_elementales.json): dos en el camino y el último.
- Como en el WoW, se camina de un jefe al siguiente: tres arenas en fila unidas por dos pasillos. Al caer un jefe
  se abre la puerta al pasillo, donde esperan esbirros del elemento (monstruos de monstruos.json con la fuerza del
  santuario); al limpiarlos se abre la puerta de la arena siguiente y aparece su jefe.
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
# Cada grupo: arena 1 en (x, z), las otras hacia -z cada "sep" (2 radios + el largo del pasillo). Coordenadas de los
# esbirros: relativas al centro de la arena 1.
RADIO, PASILLO, ANCHO = 15, 16, 7
SALAS = {"x": -3072, "z": -3072, "y": 32, "paso": 96, "radio": RADIO, "pasillo": PASILLO, "ancho": ANCHO,
         "sep": 2 * RADIO + PASILLO, "max_grupo": 5}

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
# dónde esperan en el pasillo (x, z respecto del centro del pasillo; z negativa = más adelante)
LUGARES = [(-1.8, 4.5), (1.8, 2.5), (-1.5, -1.5), (1.6, -4.5)]


def pasillos(elemento, nivel):
    out = []
    tipos = ESBIRROS[elemento]
    for n in range(1, 3):                                  # pasillo 1: entre los jefes 1 y 2; pasillo 2: entre 2 y 3
        nv = min(NIVEL_MAX, nivel + 2 * n - 1)
        centro = -(n - 1) * SALAS["sep"] - RADIO - PASILLO / 2
        puntos = [{"tipo": tipos[(k + n) % len(tipos)], "x": x, "z": round(centro + z, 2)}
                  for k, (x, z) in enumerate(LUGARES)]
        out.append({"nivel": nv, "vida": int(round((120 + 70 * nv) * 2.0)), "ataque": int(round((10 + 6 * nv) * 1.2)),
                    "exp": int(round((20 + 12 * nv + 0.6 * nv * nv) * 2.0)), "esbirros": puntos})
    return out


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
            "jefes": salas, "pasillos": pasillos(elemento, nivel),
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
