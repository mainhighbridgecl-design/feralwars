"""Santuarios elementales: mazmorras para grupo al estilo de las del WoW.

Escribe juego/datos/santuarios.json (lo leen el cliente, juego3d/santuarios/, y el servidor,
servidor/modulos/santuarios.lua).

- Un lugar nuevo en el continente central, el Círculo de los Elementos, con un portal por elemento.
- Seis santuarios, uno por elemento, escalonados del nivel 30 al 80. Cada uno tiene los tres jefes
  elementales de su elemento (juego/datos/jefes_elementales.json): dos en el camino y el último.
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
SALAS = {"x": -3072, "z": -3072, "y": 32, "paso": 96, "radio": 15, "max_grupo": 5}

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
            "jefes": salas,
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
