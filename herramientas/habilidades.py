"""Habilidades de las 14 razas (fuente única). Escribe juego/datos/habilidades.json.

Árbol de talentos como el del WoW (dic 2026): cada raza tiene una pasiva propia + 3 ramas. Cada rama va en 5 filas
(3 columnas); la fila f se abre con 5·f puntos gastados en esa rama (la definitiva, fila 4, pide 20). 1 punto por nivel.
Algunas piden otra de arriba ("requiere": la flecha del árbol). Tipos:
  activa   (rango 1..5, la definitiva 1..3): va en los 4 slots alrededor del botón de ataque
  pasiva   (rango 1..5, sube +15% por rango): va en los 2 slots hexagonales
  mejora   (rango 1..5): siempre puesta, no ocupa slot; sube el daño o baja el enfriamiento de otra habilidad, o un stat
Las ramas de hoy tienen 4 (activa, activa, pasiva, definitiva); el Maine Coon ya tiene 8 (2 activas y 2 mejoras más).
El jugador mezcla ramas como quiera (build). Nivel máximo 80.
Daño en % del ataque. Iconos = arte/hud/habilidad_<icono>.png y pasiva_<icono>.png.
Todo para todo público: sin sangre, los derrotados quedan KO con estrellitas.

python3 herramientas/habilidades.py
OJO (27 dic 2026): habilidades.json tiene cosas puestas a mano que este archivo todavía no conoce ("casteo" de la Esfinge y el
Labrador, el id gato_rubio__pulso_firme). Correrlo las borra: mientras no se traigan acá, cambiar el .json directo.
"""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def A(nombre, icono, mana, enf, texto):
    return {"tipo": "activa", "nombre": nombre, "icono": icono, "mana": mana, "enfriamiento": enf, "texto": texto}


def P(nombre, icono, texto):
    return {"tipo": "pasiva", "nombre": nombre, "icono": icono, "texto": texto}


def M(nombre, icono, texto, mejora, requiere=None):
    """Mejora: por rango, {"habilidad": nombre, "danio": %} o {"habilidad": nombre, "enfriamiento": -s}
    o {"stat": vida|mana|ataque|defensa|velocidad, "pct": %}."""
    d = {"tipo": "mejora", "nombre": nombre, "icono": icono, "texto": texto, "mejora": mejora}
    if requiere:
        d["requiere"] = requiere
    return d


# Dónde va cada una en la rama (fila, columna). Las 4 de siempre en la columna del medio y la de la izquierda;
# las nuevas (n1, n2: activas; m1, m2: mejoras) a los lados.
POS = {"a1": (0, 1), "m1": (0, 2), "a2": (1, 0), "n1": (1, 2), "pas": (2, 1), "m2": (2, 0), "n2": (3, 1), "defin": (4, 1)}
# Stats de raza (aprobados por el dueño el 27 dic 2026; a las 23:01, de +2/-2 a +6/-6 y partiendo de 10): cada raza parte con STAT_BASE en las 6 y suma y resta por igual. STAT_BASE es lo
# neutro: las fórmulas (progresion.gd valores() y gatos_vs_perros.lua) cuentan lo que pasa o falta de ahí.
STAT_BASE = 10
STATS_RAZA = {
    "maine_coon": {"fuerza": 6, "agilidad": -6, "vitalidad": 3, "inteligencia": -3},
    "gato_rubio": {"fuerza": 3, "agilidad": 3, "inteligencia": -6, "destreza": 3, "suerte": -3},
    "siames": {"agilidad": 6, "vitalidad": -3, "inteligencia": 3, "suerte": -6},
    "mau_egipcio": {"agilidad": 3, "vitalidad": -3, "inteligencia": -6, "destreza": 6},
    "gato_negro": {"agilidad": 3, "vitalidad": -6, "destreza": -3, "suerte": 6},
    "esfinge": {"fuerza": -3, "vitalidad": -6, "inteligencia": 6, "suerte": 3},
    "angora": {"fuerza": -6, "inteligencia": 3, "destreza": 6, "suerte": -3},
    "mastin_tibetano": {"fuerza": 3, "agilidad": -6, "vitalidad": 9, "destreza": -3, "suerte": -3},
    "rottweiler": {"fuerza": 9, "agilidad": -3, "vitalidad": 3, "inteligencia": -6, "destreza": -3},
    "pastor_aleman": {"fuerza": 3, "vitalidad": 3, "inteligencia": -3, "destreza": 3, "suerte": -6},
    "golden_retriever": {"fuerza": -3, "agilidad": -3, "vitalidad": 6, "inteligencia": 3, "suerte": -3},
    "labrador": {"fuerza": -3, "agilidad": -3, "vitalidad": 3, "inteligencia": 6, "suerte": -3},
    "beagle": {"fuerza": -3, "agilidad": 3, "vitalidad": -3, "destreza": 6, "suerte": -3},
    "husky_siberiano": {"fuerza": 3, "agilidad": 6, "destreza": -3, "suerte": -6},
}
## La de raza de las que tenían una que solo servía con su clase: esa quedó como "pasiva_clase" (27 dic 2026).
PASIVA_RAZA = {
    "mau_egipcio": {"tipo": "pasiva", "nombre": "Patas del Nilo", "icono": "viento", "texto": "Te mueves 8% más rápido."},
    "angora": {"tipo": "pasiva", "nombre": "Pelaje de seda", "icono": "espiritu", "texto": "Los estados malos (aturdido, veneno, frenado...) te duran 15% menos."},
    "gato_rubio": {"tipo": "pasiva", "nombre": "Gato de la fortuna", "icono": "luz", "texto": "+5% de probabilidad de crítico."},
    "husky_siberiano": {"tipo": "pasiva", "nombre": "Aguante de trineo", "icono": "hielo", "texto": "Recuperas maná 20% más rápido."},
}
# De qué stat salen el poder de las habilidades y el golpe con su arma de cada clase; las que no están, de Fuerza (cuerpo a cuerpo).
STAT_PODER = {"Arquero": "destreza", "Rastreador": "destreza",
              "Mago": "inteligencia", "Clérigo": "inteligencia", "Chamán sanador": "inteligencia", "Brujo": "inteligencia"}
PUNTOS_FILA = 5          # puntos gastados en la rama que pide cada fila
RANGO_MAX = {"activa": 5, "definitiva": 3, "pasiva": 5, "mejora": 5}


def rama(nombre, icono, a1, a2, pas, defin, m1=None, n1=None, m2=None, n2=None):
    defin["definitiva"] = True
    lista = []
    for clave, h in (("a1", a1), ("m1", m1), ("a2", a2), ("n1", n1), ("pas", pas), ("m2", m2), ("n2", n2), ("defin", defin)):
        if h is None:
            continue
        h["fila"], h["col"] = POS[clave]
        h["nivel"] = PUNTOS_FILA * h["fila"] + 1          # el nivel más bajo en que se puede tener (solo informativo)
        h["rango_max"] = RANGO_MAX["definitiva" if h.get("definitiva") else h["tipo"]]
        lista.append(h)
    # la definitiva pide la activa de la fila 3 si la hay; si no, la pasiva de la rama (la de arriba en su columna)
    defin.setdefault("requiere", n2["nombre"] if n2 else pas["nombre"])
    return {"nombre": nombre, "icono": icono, "habilidades": lista}


RAZAS = [
    # ================================================================ GATOS (de noche +10%)
    ("gatos", "maine_coon", "Maine Coon", "Guerrero",
     P("Melena de león", "escudo", "+8% vida máxima."),
     [rama("Mandoble", "garras",
           A("Tajo giratorio", "garras", 10, 6, "Gira con el mandoble y golpea a todos alrededor (220% AD)."),
           A("Embestida", "viento", 12, 10, "Corre hasta 5 bloques y golpea al primero (120%); lo derriba 0,5 s."),
           P("Filo del león", "garras", "+12% daño crítico con el mandoble."),
           A("Corte del rey", "garras", 30, 25, "Dos ondas de fuego en X, perforantes, 250% AD por corte."),
           m1=M("Mandoble afilado", "garras", "Tajo giratorio hace +10% de daño por rango.",
                {"habilidad": "Tajo giratorio", "danio": 10}, "Tajo giratorio"),
           n1=A("Estocada del león", "garras", 12, 8, "Estocada larga que atraviesa a todos en línea (170%)."),
           m2=M("Paso firme", "viento", "Embestida se recarga 1 s antes por rango.",
                {"habilidad": "Embestida", "enfriamiento": -1}, "Embestida"),
           n2=A("Golpe partidor", "garras", 18, 14, "Golpe de arriba abajo al enemigo de enfrente (260%); lo derriba 1 s.")),
      rama("Defensa", "escudo",
           A("Grito de guerra", "escudo", 10, 12, "Los enemigos cercanos te atacan a ti 4 s; tú ganas +20% defensa."),
           A("Muro de acero", "escudo", 14, 16, "Bloquea el 60% del daño que recibes por 3 s."),
           P("Piel dura", "escudo", "+10% defensa; +5% más si tienes menos de la mitad de vida."),
           A("Fortaleza", "escudo", 30, 40, "6 s sin ser derribado y recuperas 3% de vida por segundo."),
           m1=M("Coraza del león", "escudo", "+2% de defensa por rango.", {"stat": "defensa", "pct": 2}),
           n1=A("Golpe de pomo", "escudo", 10, 10, "Golpea con el pomo al de enfrente (100%) y lo deja derribado 1,2 s."),
           m2=M("Vigor del león", "escudo", "+2% de vida máxima por rango.", {"stat": "vida", "pct": 2}),
           n2=A("Segundo aliento", "naturaleza", 16, 30, "Recuperas al instante el 20% de tu vida.")),
      rama("Furia", "fuego",
           A("Rugido", "fuego", 8, 14, "+25% velocidad de ataque por 6 s."),
           A("Salto aplastante", "tierra", 14, 12, "Salta 2 bloques y cae golpeando el área (160%)."),
           P("Sangre fría", "fuego", "Cada golpe crítico reduce 1 s el enfriamiento de tus habilidades."),
           A("Furia del bosque", "fuego", 30, 35, "10 s con +40% daño y golpes que alcanzan a 2 enemigos."),
           m1=M("Rugido feroz", "fuego", "Rugido se recarga 1 s antes por rango.",
                {"habilidad": "Rugido", "enfriamiento": -1}, "Rugido"),
           n1=A("Tajo doble", "garras", 10, 6, "Dos tajos rápidos al de enfrente (95% cada uno)."),
           m2=M("Instinto de cazador", "fuego", "+2% de ataque por rango.", {"stat": "ataque", "pct": 2}),
           n2=A("Torbellino de acero", "viento", 22, 16, "Gira cinco veces con el mandoble golpeando alrededor (50% cada vuelta)."))]),

    ("gatos", "esfinge", "Esfinge", "Mago",
     P("Mente antigua", "luz", "+10% maná máximo y +1 maná por segundo."),
     [rama("Fuego", "fuego",
           A("Bola de fuego", "fuego", 10, 3, "Lanza una bola que explota al chocar (150% en área chica)."),
           A("Muro de llamas", "fuego", 16, 14, "Muro de 5 bloques que quema a quien lo cruza (40% por segundo, 5 s)."),
           P("Brasas", "fuego", "Tus hechizos de fuego dejan al enemigo quemándose (30% en 3 s)."),
           A("Lluvia de meteoros", "fuego", 35, 30, "Llueven 6 meteoros, uno tras otro, en puntos al azar de un área grande (110% cada uno en su zona y 25% de aturdir 1 s).")),
      rama("Hielo", "hielo",
           A("Lanza de hielo", "hielo", 10, 4, "Atraviesa la fila de enemigos (120%) y los frena 30% por 2 s."),
           A("Nova helada", "hielo", 18, 15, "Congela a los enemigos alrededor por 2 s."),
           P("Escarcha", "hielo", "+15% daño a enemigos frenados o congelados."),
           A("Ventisca", "hielo", 35, 30, "Torbellino de hielo de 4,5 s: golpea 10 veces (45% cada vez) y sacude a los enemigos; al 3.er golpe quedan congelados 2 s.")),
      rama("Electricidad", "electricidad",
           A("Chispa", "electricidad", 8, 2, "Rayo rápido que salta a 2 enemigos más (90%)."),
           A("Teletransporte", "electricidad", 12, 10, "Aparece hasta 6 bloques adelante, sin ser golpeado."),
           P("Sobrecarga", "electricidad", "Cada 5 hechizos, el siguiente no gasta maná."),
           A("Tormenta eléctrica", "electricidad", 35, 30, "8 rayos caen sobre los enemigos cercanos (120% cada uno)."))]),

    ("gatos", "mau_egipcio", "Mau egipcio", "Arquero",
     P("Ojo de cazador", "flecha", "+2 bloques de alcance con el arco."),
     [rama("Puntería", "flecha",
           A("Disparo cargado", "flecha", 10, 6, "Mantén apretado para tensar el arco: mientras más cargas (hasta 1,5 s), más lejos llega (7 a 15 bloques) y más daño hace (120% a 260%). Atraviesa enemigos; cada uno recibe 15% menos."),
           A("Flecha perforante", "flecha", 12, 8, "Atraviesa a todos los enemigos en línea (140%)."),
           P("Mano firme", "flecha", "+15% probabilidad de crítico si no te mueves 2 s."),
           A("Ojo del halcón", "flecha", 30, 30, "8 s: cada flecha es crítica y llega 4 bloques más lejos.")),
      rama("Lluvia", "viento",
           A("Flecha múltiple", "flecha", 10, 6, "Dispara 5 flechas en abanico (70% cada una)."),
           A("Salto atrás", "viento", 8, 9, "Salta 4 bloques hacia atrás y suelta una flecha (100%)."),
           P("Carcaj ligero", "viento", "+10% velocidad de ataque y de movimiento."),
           A("Lluvia de flechas", "flecha", 32, 28, "Cae una lluvia de flechas 5 s en un área (80% por segundo).")),
      rama("Naturaleza", "naturaleza",
           A("Flecha de enredadera", "naturaleza", 10, 10, "La flecha amarra al enemigo al suelo 2 s (100%)."),
           A("Trampa de espinas", "naturaleza", 12, 12, "Deja una trampa: el primero que la pisa queda enredado 3 s (150%)."),
           P("Hijo del Nilo", "naturaleza", "Recuperas 2% de vida cada vez que derrotas a un enemigo."),
           A("Halcón compañero", "naturaleza", 30, 45, "Llama a un halcón que ataca a tu objetivo 15 s (60% por golpe)."))]),

    ("gatos", "angora", "Angora", "Clérigo",
     P("Pelaje sagrado", "luz", "Tus curaciones son 10% más fuertes."),
     [rama("Sanación", "luz",
           A("Luz curativa", "luz", 12, 5, "Tras cargarla 0,8 s, cura a un aliado o a ti (14% de la vida máxima)."),
           A("Círculo de luz", "luz", 20, 14, "Área que cura 5% de vida por segundo a los aliados, 6 s."),
           P("Gracia", "luz", "Al curar a alguien con poca vida, la curación es 20% más fuerte."),
           A("Renacer", "luz", 40, 90, "Levanta a un aliado KO con 50% de vida.")),
      rama("Protección", "escudo",
           A("Escudo de luz", "escudo", 12, 12, "Escudo que absorbe daño (12% de tu vida máxima) por 6 s."),
           A("Purificar", "agua", 10, 12, "Quita frenos, congelados y veneno a ti y a un aliado."),
           P("Aura serena", "escudo", "Aliados cercanos: +8% defensa."),
           A("Santuario", "escudo", 40, 60, "Burbuja 5 s: nadie adentro puede quedar KO.")),
      rama("Castigo", "luz",
           A("Rayo sagrado", "luz", 10, 3, "Rayo de luz al enemigo (130%); +30% contra jefes."),
           A("Martillo de luz", "luz", 14, 10, "El bastón golpea el suelo: daño en área (120%) y aturde 1 s."),
           P("Luz que pega", "luz", "Cada vez que haces daño, curas 8% de ese daño a ti."),
           A("Juicio", "luz", 35, 30, "Columna de luz del cielo (380%) que también cura a los aliados cerca."))]),

    ("gatos", "gato_negro", "Bombay", "Asesino",
     P("Siete vidas", "sombra", "Una vez cada 3 min, un golpe que te dejaría KO te deja con 1 de vida."),
     [rama("Dagas", "garras",
           A("Doble puñalada", "garras", 8, 4, "Dos golpes rápidos (2 × 90%)."),
           A("Abanico de dagas", "garras", 12, 8, "Lanza 6 dagas alrededor (60% cada una)."),
           P("Puntos débiles", "garras", "+20% daño atacando por la espalda."),
           A("Danza de cuchillas", "garras", 30, 28, "3 s girando entre enemigos: 10 golpes de 50%.")),
      rama("Sombras", "sombra",
           A("Paso sombrío", "sombra", 10, 8, "Aparece detrás del enemigo y lo golpea (130%)."),
           A("Invisible", "sombra", 16, 20, "Te vuelves invisible 5 s; el primer golpe hace +100%."),
           P("Gato de la noche", "sombra", "De noche: +10% velocidad y +10% crítico."),
           A("Mil sombras", "sombra", 32, 40, "3 copias de sombra pelean contigo 8 s (40% de tu daño).")),
      rama("Trucos", "veneno",
           A("Dagas envenenadas", "veneno", 10, 12, "8 s: tus golpes dejan veneno (40% en 4 s)."),
           A("Bomba de humo", "sombra", 12, 16, "Nube 4 s: los enemigos adentro fallan la mitad de sus golpes."),
           P("Manos rápidas", "veneno", "+15% de monedas y de botín al derrotar enemigos."),
           A("Golpe de suerte", "veneno", 30, 35, "Un golpe que siempre es crítico (300%) y roba 10% de vida."))]),

    ("gatos", "siames", "Siamés", "Monje",
     P("Equilibrio", "viento", "+8% esquivar golpes."),
     [rama("Puños", "garras",
           A("Ráfaga de puños", "garras", 8, 4, "5 golpes muy rápidos (5 × 40%)."),
           A("Patada voladora", "viento", 12, 9, "Salta 4 bloques con una patada (140%) que empuja."),
           P("Combo", "garras", "Cada golpe seguido suma +3% daño (hasta +30%)."),
           A("Puño del dragón", "fuego", 32, 30, "Golpe que lanza una onda en línea (400%).")),
      rama("Viento", "viento",
           A("Torbellino", "viento", 12, 10, "Gira como torbellino 2 s y atrae a los enemigos (50% por golpe)."),
           A("Paso del viento", "viento", 8, 7, "Corre 6 bloques muy rápido, esquivando todo."),
           P("Pies ligeros", "viento", "+12% velocidad de movimiento."),
           A("Tornado", "viento", 32, 30, "Tornado que avanza y lanza al aire a los enemigos (250%).")),
      rama("Chi", "agua",
           A("Meditación", "agua", 0, 20, "Quieto 2 s: recuperas 30% de vida y 30% de maná."),
           A("Palma interior", "agua", 12, 10, "Golpe que ignora la defensa del enemigo (150%)."),
           P("Cuerpo templado", "agua", "+10% vida y +10% defensa."),
           A("Mil palmas", "agua", 35, 35, "Lluvia de palmas de energía en área (6 × 80%)."))]),

    # Gato rubio = SAMURÁI (aprobado por el dueño el 14 dic 2026; antes Callejero con garrote).
    # Lo propio de la clase está en juego3d/habilidades/samurai.gd.
    ("gatos", "gato_rubio", "Bobtail japonés", "Samurái",
     P("Camino de la katana", "garras", "Katana de cerca (100%). Cada 4.º golpe seguido al mismo enemigo es un corte "
       "limpio: 180% e ignora 30% de su defensa."),
     [rama("Katana", "garras",
           A("Tajo del cerezo", "garras", 8, 6, "Corte en abanico al frente: 160% a todos en 2,5 bloques."),
           A("Corte en cruz", "garras", 12, 10, "Dos cortes en X (2 × 110%); el segundo le baja 20% la defensa 4 s "
             "(recibe +20% de daño)."),
           P("Filo afilado", "garras", "+10% de probabilidad de crítico con la katana."),
           A("Tormenta de cerezos", "garras", 30, 30, "3 s girando entre pétalos (8 × 65% AD alrededor) y, al envainar, "
             "un último corte de 180% AD a todos.")),
      rama("Guardia", "escudo",
           A("Guardia de acero", "escudo", 8, 10, "2 s en guardia: bloqueas entero el primer golpe (también flechas y "
             "hechizos) y el resto te llega a la mitad."),
           A("Kiai", "escudo", 12, 14, "Grito que aturde 1 s a los enemigos en 2,5 bloques y te da +20% de defensa 4 s."),
           P("Honor", "escudo", "Con menos de 30% de vida, +20% de daño."),
           A("Voluntad inquebrantable", "escudo", 30, 60, "6 s: tu vida no baja de 1 y te curas el 10% del daño que haces.")),
      rama("Ki", "viento",
           A("Paso fugaz", "viento", 6, 7, "Avanzas 4 bloques en un parpadeo y tu próximo golpe hace +50%."),
           A("Onda de filo", "viento", 10, 9, "Corte que vuela 6 bloques y atraviesa enemigos (130%)."),
           P("Mente en calma", "viento", "Tras 8 s sin recibir daño, tu próximo golpe es crítico seguro."),
           A("Duelo de honor", "viento", 30, 45, "Marcas a un enemigo 8 s: le haces +30% de daño y, si cae marcado, "
             "recuperas 30% de vida y de maná."))]),

    # ================================================================ PERROS (de día +10%)
    # Mastín tibetano: estas son las ramas del Tanque, guardadas. Desde el 28 dic 2026 su clase es el Paladín: las pone herramientas/paladin_datos.py en el .json.
    ("perros", "mastin_tibetano", "Mastín tibetano", "Tanque",
     P("Muralla viva", "escudo", "+15% vida máxima."),
     [rama("Escudo", "escudo",
           A("Golpe de escudo", "escudo", 8, 6, "Golpe con el escudo (120%) que aturde 1 s."),
           A("Provocar", "escudo", 10, 12, "Los enemigos cercanos te atacan a ti 5 s."),
           P("Bloqueo", "escudo", "20% de probabilidad de bloquear la mitad de un golpe."),
           A("Bastión", "escudo", 35, 45, "8 s: recibes 50% menos daño y proteges a los aliados detrás de ti.")),
      rama("Maza", "tierra",
           A("Mazazo", "tierra", 10, 5, "Golpe pesado (180%)."),
           A("Temblor", "tierra", 14, 12, "Golpea el suelo: área (110%) y frena 40% por 3 s."),
           P("Peso pesado", "tierra", "Tus golpes no pueden ser esquivados."),
           A("Avalancha", "tierra", 32, 30, "Carga 6 bloques arrastrando a los enemigos (300%).")),
      rama("Montaña", "hielo",
           A("Pelaje de nieve", "hielo", 10, 18, "Escudo que absorbe 25% de tu vida máxima por 6 s."),
           A("Aullido helado", "hielo", 12, 14, "Los enemigos cercanos pegan 20% menos por 5 s."),
           P("Inamovible", "hielo", "No te pueden empujar ni derribar."),
           A("Guardián del Himalaya", "hielo", 35, 60, "Durante 6 s no puedes quedar KO."))]),

    ("perros", "golden_retriever", "Golden retriever", "Chamán sanador",
     P("Buen amigo", "naturaleza", "Los aliados cerca de ti recuperan 1% de vida por segundo."),
     [rama("Tótem", "naturaleza",
           A("Tótem de vida", "naturaleza", 16, 14, "Pone un tótem que cura 4% por segundo a los aliados cerca, 8 s."),
           A("Toque sanador", "naturaleza", 12, 5, "Tras cargarla 1 s, cura a un aliado o a ti (15% de la vida máxima)."),
           P("Raíces", "naturaleza", "Tus tótems duran 3 s más."),
           A("Gran espíritu", "naturaleza", 40, 90, "Levanta a todos los aliados KO cercanos con 30% de vida.")),
      rama("Espíritus", "agua",
           A("Espíritu del río", "agua", 10, 3, "Ola de agua al enemigo (130%) que lo empuja."),
           A("Lluvia sanadora", "agua", 20, 16, "Lluvia 5 s: cura a aliados y moja a los enemigos (frena 20%)."),
           P("Corriente", "agua", "Al curar, el aliado gana +10% velocidad 3 s."),
           A("Tormenta del espíritu", "agua", 35, 30, "Gran ola en área (350%) que cura a los aliados que toca.")),
      rama("Naturaleza", "tierra",
           A("Raíces atrapantes", "naturaleza", 12, 12, "Enreda a los enemigos de un área 2 s (80%)."),
           A("Piel de roble", "tierra", 12, 16, "Tú o un aliado: +30% defensa por 6 s."),
           P("Hermano del bosque", "tierra", "+10% daño de tus hechizos de naturaleza."),
           A("Bosque vivo", "naturaleza", 35, 40, "Crecen árboles que golpean a los enemigos 6 s (100% por segundo)."))]),

    ("perros", "labrador", "Labrador", "Brujo",
     P("Cazador de almas", "alma", "+10% daño a enemigos con control de estado (petrificado, aturdido, congelado...)."),
     [rama("Sombra", "sombra",
           A("Orbe sombrío", "sombra", 10, 3, "Bola de sombra que explota al chocar (150% en área chica)."),
           A("Garras del abismo", "piedra", 16, 14, "Garras salen del suelo en línea de 5 bloques (180%) y petrifican 1 s."),
           P("Oscuridad profunda", "sombra", "+15% probabilidad de crítico con los hechizos de sombra."),
           A("Eclipse", "sombra", 35, 30, "Oscurece un área grande 6 s: 70% por segundo y los de adentro no ven el minimapa.")),
      rama("Maldiciones", "maldicion",
           A("Maldición de pulgas", "maldicion", 8, 6, "40% de daño en 6 s y el enemigo ataca 20% más lento (se rasca)."),
           A("Mirada de piedra", "piedra", 12, 12, "Petrifica 2 s a un enemigo a distancia."),
           P("Contagio", "maldicion", "Cada tic de maldición tiene 15% de petrificar 1 s; al caer un maldito, su maldición salta a otro cercano."),
           A("Maldición ancestral", "maldicion", 35, 35, "Maldice a todos en el área: 300% repartido en 8 s y −30% defensa.")),
      rama("Espíritus", "espiritu",
           A("Hueso fantasma", "espiritu", 10, 4, "Hueso espectral que rebota entre 3 enemigos (90% cada uno)."),
           A("Sello de piedra", "piedra", 14, 15, "Instantáneo: petrifica 1,5 s a todos los enemigos a 3 bloques (80%) y revela a los invisibles."),
           P("Vínculo de almas", "espiritu", "El 10% del daño de tus hechizos te cura."),
           A("Manada espectral", "espiritu", 35, 40, "4 lobos fantasma atacan 12 s; el primer golpe de cada uno aterroriza 1 s."))]),

    # Beagle (dic 2026): las tres ramas son armas de una sola que cambia de forma; usar una habilidad de una rama deja
    # el arma en esa forma y así queda el ataque básico (jugador3d.modo_arma; MODO_ARMA abajo).
    ("perros", "beagle", "Beagle", "Rastreador",
     P("Nariz de oro", "flecha", "Ves a los enemigos invisibles cerca de ti."),
     [rama("Escopeta", "fuego",
           A("Escopetazo", "flecha", 8, 4, "Escopetazo en cono que le pega a todos los de enfrente (170%)."),
           A("Ráfaga", "flecha", 12, 8, "4 escopetazos seguidos al de enfrente (4 × 60%)."),
           P("Ojo de rastreador", "flecha", "+15% daño a enemigos marcados."),
           A("Aliento de dragón", "fuego", 30, 30, "Cartuchos de fuego: cono enorme (400%) que quema 3 s.")),
      rama("Pistolas", "flecha",
           A("Tiro a la rodilla", "flecha", 10, 10, "Balazo (120%) que deja al enemigo sin moverse 1,5 s."),
           A("Lluvia de plomo", "flecha", 12, 12, "Balean un área: 5 × 35% y frena 40% por 2 s."),
           P("Gatillo fácil", "flecha", "Con las pistolas atacas 15% más rápido."),
           A("Danza de plomo", "flecha", 32, 30, "Giras disparando a todos alrededor: 8 × 45%.")),
      rama("Francotirador", "luz",
           A("Mira telescópica", "luz", 6, 10, "Marca al enemigo 8 s: lo ves siempre y recibe +10% daño."),
           A("Tiro de supresión", "flecha", 10, 12, "Disparo lejano (120%) que aturde 1 s."),
           P("Siguiente blanco", "luz", "Al derrotar a un enemigo marcado, se reinicia Mira telescópica."),
           A("Tiro a la cabeza", "flecha", 34, 30, "Apuntas 1 s y disparas lejísimos: 500%."))]),

    ("perros", "rottweiler", "Rottweiler", "Berserker",
     P("Mandíbula de hierro", "garras", "+10% daño cuerpo a cuerpo."),
     [rama("Hachas", "garras",
           A("Doble hachazo", "garras", 8, 4, "Dos hachazos rápidos (2 × 100%)."),
           A("Torbellino de hachas", "garras", 14, 10, "Gira con las hachas golpeando alrededor (3 × 70%)."),
           P("Filo dentado", "garras", "Tus golpes dejan al enemigo 10% más débil 3 s."),
           A("Ejecutar", "garras", 30, 25, "Golpe enorme (300%); el doble a enemigos con menos de 30% de vida.")),
      rama("Furia", "fuego",
           A("Rabia", "fuego", 0, 15, "+30% daño por 8 s, pero recibes 10% más daño."),
           A("Salto furioso", "fuego", 12, 10, "Salta sobre el enemigo (150%) y lo derriba."),
           P("Mientras más duele", "fuego", "Mientras menos vida tengas, más daño haces (hasta +40%)."),
           A("Frenesí", "fuego", 30, 40, "10 s: +50% velocidad de ataque y cada golpe te cura 3%.")),
      rama("Aguante", "escudo",
           A("Gruñido", "escudo", 8, 14, "Los enemigos cercanos pegan 20% menos 5 s."),
           A("Segundo aire", "escudo", 10, 25, "Recuperas 25% de vida al instante."),
           P("Duro de roer", "escudo", "+12% vida máxima."),
           A("Imparable", "escudo", 32, 50, "6 s sin poder ser frenado, aturdido ni derribado; +30% defensa."))]),

    ("perros", "pastor_aleman", "Pastor alemán", "Guardián",
     P("Lealtad", "escudo", "Los aliados cerca de ti: +5% defensa y +5% daño."),
     [rama("Lanza", "flecha",
           A("Estocada", "flecha", 8, 4, "Lanzazo largo de 3 bloques (140%)."),
           A("Barrido", "viento", 12, 8, "Barre en semicírculo (120%) y empuja."),
           P("Alcance", "flecha", "Tus golpes con la lanza llegan 1 bloque más lejos."),
           A("Lanza del guardián", "luz", 30, 28, "Lanza la lanza: atraviesa todo en línea (350%) y vuelve.")),
      rama("Escudo", "escudo",
           A("Cubrir aliado", "escudo", 10, 12, "Salta junto a un aliado: recibes tú la mitad de su daño 5 s."),
           A("Muro de escudos", "escudo", 14, 16, "Bloquea todos los proyectiles de frente por 4 s."),
           P("Formación", "escudo", "Cada aliado cerca te da +3% defensa (hasta +15%)."),
           A("Bandera del bando", "escudo", 32, 60, "Planta una bandera 10 s: aliados cerca +20% defensa y daño.")),
      rama("Policía", "electricidad",
           A("Silbato", "electricidad", 8, 12, "Aturde 1,5 s al enemigo de enfrente."),
           A("Persecución", "viento", 10, 10, "Corre hacia un enemigo y lo frena 40% por 3 s (110%)."),
           P("Disciplina", "electricidad", "-15% enfriamiento de Silbato y Persecución."),
           A("Orden de arresto", "electricidad", 32, 35, "El enemigo queda inmóvil 3 s y recibe +25% daño de todos."))]),

    ("perros", "husky_siberiano", "Husky siberiano", "Ninja",
     P("Maestro de armas", "garras", "Shuriken a distancia (80%, deja una marca de veneno de sapo) y ninjatō de cerca "
       "(90% + hasta 30% según la vida que le falta al enemigo; cada golpe +2% velocidad de ataque, hasta 5). "
       "5 marcas: el veneno estalla de golpe y aturde 1 s."),
     [rama("Veneno de sapo", "veneno",
           A("Abanico de shuriken", "veneno", 10, 8, "5 shuriken en abanico (60% cada uno); cada uno deja una marca."),
           A("Bomba de sapo", "veneno", 14, 14, "Nube de veneno 4 s: 1 marca por segundo a los que estén adentro."),
           P("Veneno concentrado", "veneno", "Las marcas duran 6 s y el estallido de 5 marcas hace +25%."),
           A("Lluvia de mil estrellas", "veneno", 32, 40,
             "3 s lanzando shuriken a todos en rango: 12 × 40%, cada uno deja una marca.")),
      rama("Ninjatō", "garras",
           A("Corte relámpago", "garras", 12, 10,
             "Desliz de 5 bloques atravesando enemigos (150%); si mata a un enemigo, su enfriamiento se reinicia."),
           A("Iaidō", "garras", 16, 14,
             "Guardia 1 s: si te golpean de cerca, contraatacas (250%) y aturdes 1 s; si no, corte de 150%."),
           P("Golpe al indefenso", "garras", "+15% daño a enemigos con control de estado."),
           A("Danza de la luna", "garras", 30, 35,
             "Saltas entre hasta 3 enemigos: 6 cortes de 70% en 2 s; cada corte suma velocidad de ataque.")),
      rama("Sombra", "sombra",
           A("Kawarimi", "sombra", 18, 22,
             "5 s: esquivas el primer golpe físico; dejas un tronco y saltas 3 atrás. El tronco explota (60%) y aturde 1 s."),
           A("Kunai con cuerda", "sombra", 10, 9,
             "Engancha al enemigo y lo jala hasta el alcance de tus shuriken; deja 1 marca."),
           P("Sombra veloz", "sombra", "Tras usar una habilidad de Sombra, +20% velocidad de movimiento 3 s."),
           A("Pacto sombra", "sombra", 30, 40,
             "6 s: tus ataques básicos ejecutan a los enemigos con 10% de vida o menos (cada uno alarga 2 s). "
             "A los jefes, 300%."))]),
]


def _agregar(r, extra):
    """Pone en la rama r las nuevas m1, n1, m2, n2 (fila, columna, rango máximo) y la definitiva pide n2."""
    lista = r["habilidades"]
    for clave in ("m1", "n1", "m2", "n2"):
        h = dict(extra[clave])
        h["fila"], h["col"] = POS[clave]
        h["nivel"] = PUNTOS_FILA * h["fila"] + 1
        h["rango_max"] = RANGO_MAX[h["tipo"]]
        lista.append(h)
    defin = next(h for h in lista if h.get("definitiva"))
    defin["requiere"] = extra["n2"]["nombre"]
    lista.sort(key=lambda h: (h["fila"], h["col"]))


## Habilidades renombradas que guardan su id viejo (así los rangos ya aprendidos siguen valiendo).
ID_FIJO = {"Lluvia de meteoros": "meteoro", "Trueno de Júpiter": "descarga", "Lord of Vermilion": "campo_estatico",
           # Beagle (dic 2026): sus ramas pasaron a ser escopeta, pistolas y fusil; guardan los ids de antes
           "Escopetazo": "virote_certero", "Cartucho pesado": "virote_pesado", "Doble cañón": "disparo_doble",
           "Bala perforante": "virote_perforante", "Aliento de dragón": "disparo_de_caceria",
           "Tiro a la rodilla": "cepo", "Punta hueca": "cepo_de_hierro", "Lluvia de plomo": "red", "Doble Eagle": "boleadora",
           "Pulso firme": "manoso", "Gatillo fácil": "cazador_astuto", "Bala cegadora": "trampa_de_humo",
           "Danza de plomo": "campo_minado",
           "Mira telescópica": "marcar_presa", "Mira ajustada": "olfato_fino", "Tiro de supresión": "aullido_de_caceria",
           "Culatazo": "mordisco", "Paso de francotirador": "patas_veloces", "Siguiente blanco": "sigue_el_rastro",
           "Bala de alto calibre": "persecucion_salvaje", "Tiro a la cabeza": "jauria"}
## Beagle: la forma que toma el arma al usar una activa de cada rama (va en su mecánica como "arma").
MODO_ARMA = {("beagle", "Escopeta"): "escopeta", ("beagle", "Pistolas"): "pistolas", ("beagle", "Francotirador"): "rifle"}


def main():
    salida = []
    import re, unicodedata
    def slug(t):
        if t in ID_FIJO:
            return ID_FIJO[t]
        t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    import habilidades_extra as hx
    for (bando, rid, nombre, clase, pas, ramas) in RAZAS:
        assert len(ramas) == 3
        for r, extra in zip(ramas, hx.EXTRAS.get(rid, [])):   # las 4 nuevas de cada rama (habilidades_extra.py)
            _agregar(r, extra)
        pas["id"] = rid + "__" + slug(pas["nombre"])
        for r in ramas:
            if (rid, r["nombre"]) in MODO_ARMA:
                for h in r["habilidades"]:
                    if h["tipo"] == "activa":
                        h["mecanica"] = dict(h.get("mecanica", {}), arma=MODO_ARMA[(rid, r["nombre"])])
        for r in ramas:
            for h in r["habilidades"]:
                h["id"] = rid + "__" + slug(h["nombre"])
            for h in r["habilidades"]:                     # nombres -> ids (la flecha del árbol y lo que mejora)
                if "requiere" in h:
                    h["requiere"] = rid + "__" + slug(h["requiere"])
                if "habilidad" in h.get("mejora", {}):
                    h["mejora"]["habilidad"] = rid + "__" + slug(h["mejora"]["habilidad"])
        salida.append({"bando": bando, "id": rid, "nombre": nombre, "clase": clase, "stats": STATS_RAZA[rid],
                       "stat_poder": STAT_PODER.get(clase, "fuerza"), **({"pasiva_raza": dict(PASIVA_RAZA[rid], id=rid + "__" + slug(PASIVA_RAZA[rid]["nombre"])), "pasiva_clase": pas} if rid in PASIVA_RAZA else {"pasiva_raza": pas}), "ramas": ramas})
    reglas = {
        "slots_activas": 4, "slots_pasivas": 2,
        "nivel_max": 80, "puntos_por_nivel": 1, "rango_max": RANGO_MAX, "puntos_fila": PUNTOS_FILA,
        "mejora_por_rango": "+15% del efecto por rango (daño, curación, duración o escudo)",
        "arbol": "5 filas por rama; la fila f pide 5·f puntos gastados en esa rama; 'requiere' = la de arriba (flecha)",
        "efectos_pasivas": PASIVAS_EFECTO,
        "elementos": REGLA_ELEMENTOS,
        "stats_raza": 'Cada raza parte con 10 en cada stat (stats.base) más o menos su "stats" (suman 0). 10 es lo neutro: cada punto sobre 10 suma y cada punto bajo 10 resta. No se guardan con el personaje: salen de su raza.',
        "stat_poder": "El stat de la clase: Fuerza cuerpo a cuerpo, Destreza tiro (Arquero, Rastreador), Inteligencia magia. De ahí sale el poder de las habilidades y, con el arma de la clase puesta, el golpe básico.",
        "pasiva_clase": "Las razas que traen también \"pasiva_clase\" tienen dos fijas: la de raza (del cuerpo, sirve con cualquier clase) y la de su clase.",
    }
    ruta = os.path.join(RAIZ, "juego", "datos", "habilidades.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        from rediseno_mago import aplicar
        from rediseno_arquero import aplicar as aplicar_arquero
        json.dump(aplicar_arquero(aplicar({"reglas": reglas, "razas": salida})), f, ensure_ascii=False, indent=1)
    n = sum(len(r["habilidades"]) for x in salida for r in x["ramas"]) + len(salida)
    print("razas", len(salida), "habilidades", n, "->", ruta)


# ----------------------------------------------------------------------------- efectos visuales (uno propio por activa)
# Todo en el estilo del juego: cubitos y partículas cuadradas, colores del elemento, sin sangre.
EFECTOS = {
    # Maine Coon
    "Tajo giratorio": "Media luna plateada que da una vuelta completa alrededor del gato, con chispitas blancas.",
    "Embestida": "Estela de cubitos de polvo detrás y un destello dorado al chocar.",
    "Corte del rey": "Dos hojas de fuego diagonales viajan seis bloques y cruzan sus estelas.",
    "Grito de guerra": "Onda roja que sale del pecho en anillo y un signo de exclamación rojo sobre cada enemigo.",
    "Muro de acero": "Escudo cuadrado de placas grises translúcidas frente al gato; chispas al recibir golpes.",
    "Fortaleza": "Cúpula de bloques de piedra transparentes y cubitos verdes que suben mientras cura.",
    "Rugido": "Cabeza de león hecha de cubitos naranjas que ruge y se desarma; aura naranja que titila.",
    "Estocada del león": "Una franja recta de luz plateada que sale de la punta del mandoble y se deshace en cubitos.",
    "Golpe partidor": "El mandoble cae de arriba con un arco dorado y salta un anillo de cubitos de tierra al chocar.",
    "Golpe de pomo": "Destello blanco corto en el pecho del enemigo y estrellitas que le giran sobre la cabeza.",
    "Segundo aliento": "Hojas verdes que suben en espiral alrededor del gato y un brillo verde en el pecho.",
    "Tajo doble": "Dos medias lunas plateadas cruzadas, una tras otra, frente al gato.",
    "Torbellino de acero": "Anillo plateado que gira cinco veces alrededor del gato soltando chispas.",
    "Salto aplastante": "Sombra que crece en el suelo y al caer un anillo de bloques de tierra que saltan y se hunden.",
    "Furia del bosque": "Melena en llamas naranjas, hojas verdes girando alrededor y el arma con borde de fuego.",
    # Esfinge
    "Bola de fuego": "Esfera de cubitos naranjas y amarillos con cola de humo; al chocar, estallido de cubos rojos.",
    "Muro de llamas": "Fila de 5 columnas de fuego de vóxeles que suben y bajan como olas.",
    "Lluvia de meteoros": "Círculo mágico rojo girando en el suelo y cielo rojizo; caen 6 rocas en llamas en diagonal, cada una con su aviso, y estallan en fuego, humo y escombros dejando el suelo quemado.",
    "Lanza de hielo": "Carámbano celeste largo que atraviesa en línea dejando escarcha blanca en el suelo.",
    "Nova helada": "Anillo de cristales de hielo que se expande; los enemigos quedan dentro de un cubo de hielo.",
    "Ventisca": "Torbellino de viento helado que gira sobre el área: astillas de hielo y nieve dando vueltas, niebla blanca y suelo escarchado; los congelados quedan en un bloque de hielo.",
    "Chispa": "Rayo amarillo en zigzag que salta de enemigo en enemigo con un chasquido azul.",
    "Teletransporte": "El gato se deshace en cubitos violetas y se rearma en el destino con un destello.",
    "Tormenta eléctrica": "Nubes negras chicas sobre cada enemigo y rayos verticales amarillos con destello blanco.",
    # Mau egipcio
    "Disparo cargado": "La flecha va en el arco del gato y brilla cada vez más mientras tensa; sale con estela verde y un anillo de viento más grande cuanto más cargó.",
    "Flecha perforante": "Flecha con punta de luz que deja un túnel de anillos blancos en su camino.",
    "Ojo del halcón": "Ojo dorado gigante sobre el gato por un instante; flechas con estela dorada todo el rato.",
    "Flecha múltiple": "Abanico de 5 flechas con estelas verdes claras.",
    "Salto atrás": "Remolino de hojas en el lugar donde estaba y flecha que sale en el aire.",
    "Lluvia de flechas": "Flechas que suben al cielo y caen como lluvia en un círculo marcado en verde.",
    "Flecha de enredadera": "Flecha con hojas; al pegar brotan enredaderas de cubitos verdes que amarran al enemigo.",
    "Trampa de espinas": "Flor de espinas escondida en el pasto que se abre de golpe con espinas marrones.",
    "Halcón compañero": "Halcón de vóxeles que baja en picada del cielo y vuela en círculos sobre el objetivo.",
    # Angora
    "Luz curativa": "Columna de luz dorada suave sobre el aliado y cruces doradas chicas que suben.",
    "Círculo de luz": "Círculo dorado en el suelo con runas cuadradas que giran y chispitas que suben.",
    "Renacer": "Alas de luz blancas que envuelven al aliado KO; las estrellitas de KO se vuelven doradas y se elevan.",
    "Escudo de luz": "Burbuja dorada transparente con borde de cubitos brillantes que se agrieta al gastarse.",
    "Purificar": "Gotas de agua celeste que caen y lavan; los efectos malos salen como humito gris.",
    "Santuario": "Gran cúpula blanca con un pilar de luz al centro; plumas blancas cayendo.",
    "Rayo sagrado": "Rayo blanco y dorado recto desde el bastón, con destello en forma de estrella al pegar.",
    "Martillo de luz": "Martillo dorado de luz que baja del cielo y golpea el suelo con onda dorada.",
    "Juicio": "Columna gigante de luz blanca desde el cielo y anillo dorado que sana a los aliados.",
    # Gato negro
    "Doble puñalada": "Dos cortes cruzados en X de color violeta oscuro.",
    "Abanico de dagas": "Seis dagas plateadas que salen en estrella girando.",
    "Danza de cuchillas": "El gato se vuelve una silueta negra que salta entre enemigos dejando cortes violetas.",
    "Paso sombrío": "Charco negro bajo el gato, desaparece y sale del charco que aparece detrás del enemigo.",
    "Invisible": "El gato se vuelve casi transparente con borde violeta; solo se ven sus ojos amarillos.",
    "Mil sombras": "Tres copias negras con ojos amarillos que se despegan de su sombra.",
    "Dagas envenenadas": "Las dagas gotean cubitos verdes y dejan burbujas verdes en el enemigo.",
    "Bomba de humo": "Nube gris de cubos que se infla; adentro los enemigos tienen signos de pregunta.",
    "Golpe de suerte": "Trébol de cuatro hojas dorado que aparece y estalla en monedas.",
    # Siamés
    "Ráfaga de puños": "Muchos puños fantasma naranjas al frente, uno tras otro.",
    "Patada voladora": "Estela naranja en arco y círculo de impacto con cubitos blancos.",
    "Puño del dragón": "Dragón chino de cubitos naranjas que sale del puño y avanza en línea.",
    "Torbellino": "Remolino de viento blanco con hojas que gira alrededor del monje.",
    "Paso del viento": "El monje deja copias transparentes celestes detrás al correr.",
    "Tornado": "Tornado alto de cubitos grises y blancos que avanza levantando a los enemigos.",
    "Meditación": "El monje flota en posición de loto con aura celeste y círculos de agua bajo él.",
    "Palma interior": "Huella de una palma azul que atraviesa al enemigo y sale por detrás.",
    "Mil palmas": "Lluvia de palmas azules que caen desde arriba sobre el área.",
    # Gato rubio (Samurái)
    "Tajo del cerezo": "Arco rosado que sigue el filo y suelta pétalos de cerezo de cubitos.",
    "Corte en cruz": "Una X dorada queda marcada en el aire sobre el enemigo y se rompe en chispas.",
    "Tormenta de cerezos": "Remolino de pétalos rosados alrededor del samurái; al envainar, un «¡clac!» y un destello blanco en cada golpeado.",
    "Guardia de acero": "Katana horizontal en guardia con un aro dorado; chispas doradas al bloquear.",
    "Kiai": "Ondas rojas de sol naciente que salen del suelo alrededor del samurái.",
    "Voluntad inquebrantable": "Aura dorada que sube y la armadura brilla con un borde rojo.",
    "Paso fugaz": "Estela de pétalos y una silueta dorada que queda donde estaba el samurái.",
    "Onda de filo": "Hoja de energía dorada que vuela recta dejando pétalos.",
    "Duelo de honor": "Círculo de sol naciente rojo y blanco bajo el marcado y un estandarte sobre su cabeza.",
    # Mastín tibetano
    "Golpe de escudo": "Destello cuadrado blanco al frente del escudo y estrellitas sobre el enemigo.",
    "Provocar": "Ondas rojas del mastín y una flecha roja apuntándolo sobre cada enemigo.",
    "Bastión": "Muralla de bloques de piedra translúcidos detrás del mastín y bandera del bando arriba.",
    "Mazazo": "La maza baja con estela gris y deja una grieta en el suelo.",
    "Temblor": "Anillo de bloques de tierra que se levantan y caen en ola.",
    "Avalancha": "Rocas de vóxeles ruedan con el mastín levantando una nube de nieve y polvo.",
    "Pelaje de nieve": "El pelaje se cubre de escarcha blanca y copos que caen alrededor.",
    "Aullido helado": "Onda celeste con copos que sale de la boca en cono.",
    "Guardián del Himalaya": "Montaña de vóxeles fantasma detrás del mastín y aura blanca muy brillante.",
    # Golden retriever
    "Tótem de vida": "Tótem de madera tallada que brota del suelo; sus ojos brillan verdes y sueltan hojas.",
    "Toque sanador": "Patita verde brillante que toca al aliado y deja hojas que giran.",
    "Gran espíritu": "Espíritu de perro gigante verde y translúcido que aúlla al cielo.",
    "Espíritu del río": "Ola de cubitos azules con forma de pez que choca al enemigo.",
    "Lluvia sanadora": "Nube azul pequeña con gotas cuadradas; las gotas son verdes sobre los aliados.",
    "Tormenta del espíritu": "Remolino de agua en el área que se levanta como ola y cae.",
    "Raíces atrapantes": "Raíces cafés de vóxeles que salen del suelo y amarran.",
    "Piel de roble": "Corteza café cubre el cuerpo en placas y salen hojitas.",
    "Bosque vivo": "Brotan 3 arbolitos de vóxeles que mueven las ramas golpeando.",
    # Labrador (Brujo)
    "Orbe sombrío": "Esfera de cubitos morados con chispas verdes y estela de humo negro; al chocar, estallido morado.",
    "Garras del abismo": "Garras negras con borde morado salen del suelo en fila y se hunden; los tocados quedan de piedra gris.",
    "Eclipse": "Disco de sombra en el suelo, el cielo del área se oscurece y una luna negra con aro verde flota encima.",
    "Maldición de pulgas": "Nubecita de pulguitas verdes que salta sobre el enemigo y lo hace rascarse.",
    "Mirada de piedra": "Los ojos del brujo brillan verde y un rayo gris va al enemigo, que queda de piedra.",
    "Maldición ancestral": "Runas moradas giran en el suelo del área y suben calaveritas verdes de cada enemigo.",
    "Hueso fantasma": "Hueso translúcido celeste que salta de enemigo en enemigo dejando estela de espíritus.",
    "Sello de piedra": "Golpe del báculo al suelo: anillo de runas grises que estalla alrededor y deja a todos de piedra.",
    "Manada espectral": "Cuatro lobos de cubitos celestes translúcidos salen de un remolino verde y aúllan.",
    # Beagle
    "Escopetazo": "Fogonazo grande, anillo de humo y una nube de perdigones que abre en cono.",
    "Ráfaga": "Cuatro escopetazos seguidos, cada uno con su fogonazo y su nube de perdigones.",
    "Aliento de dragón": "La escopeta brilla naranja y escupe un cono de fuego y chispas que deja el suelo quemado.",
    "Tiro a la rodilla": "Balazo bajo con estela dorada y un anillo de chispas a los pies del enemigo.",
    "Lluvia de plomo": "Las dos pistolas disparan sin parar sobre el área marcada; polvo y chispas en el suelo.",
    "Danza de plomo": "El Beagle gira dos vueltas disparando con las dos pistolas a todos lados.",
    "Mira telescópica": "El láser rojo de la mira va al enemigo y le queda una cruz roja encima.",
    "Tiro de supresión": "Trazo blanco del fusil y la bala que llega al instante.",
    "Tiro a la cabeza": "El láser se fija, estampido enorme, trazo dorado que cruza el campo y \"¡A LA CABEZA!\".",
    # Rottweiler
    "Doble hachazo": "Dos cortes rojos oscuros en V.",
    "Torbellino de hachas": "Remolino de hachas con chispas naranjas.",
    "Ejecutar": "Las hachas se ponen rojas brillantes y bajan juntas con destello rojo.",
    "Rabia": "Ojos rojos brillantes, vapor rojo saliendo de las orejas y aura roja.",
    "Salto furioso": "Salto con estela roja y cráter de cubitos al caer.",
    "Frenesí": "Aura roja que late como corazón y huellas rojas al caminar.",
    "Gruñido": "Ondas oscuras desde la boca y los enemigos se encogen un poco.",
    "Segundo aire": "Gran respiro: aire blanco que entra y destello verde.",
    "Imparable": "Armadura de cubos de hierro aparece sobre el cuerpo y pisadas que hacen temblar.",
    # Pastor alemán
    "Estocada": "Estela recta azul de la lanza con destello en la punta.",
    "Barrido": "Media luna azul en el suelo con polvo.",
    "Lanza del guardián": "La lanza brilla blanca, vuela en línea y vuelve girando a la mano.",
    "Cubrir aliado": "Escudo azul translúcido une al pastor con el aliado con una línea de luz.",
    "Muro de escudos": "Pared de escudos azules translúcidos al frente; las flechas rebotan.",
    "Bandera del bando": "Bandera roja con huella de perro que se clava con un destello y ondea.",
    "Silbato": "Silbato con notas musicales azules y estrellitas sobre el enemigo.",
    "Persecución": "Luces azul y roja intermitentes y líneas de velocidad.",
    "Orden de arresto": "Esposas de luz azul alrededor del enemigo y un círculo azul en el suelo.",
    # Husky siberiano
    "Abanico de shuriken": "Cinco estrellas plateadas que giran en abanico y dejan una gotita verde de sapo al pegar.",
    "Bomba de sapo": "Bolita verde con cara de sapo que revienta en una nube verde de burbujas cuadradas.",
    "Lluvia de mil estrellas": "El ninja salta y desde el aire caen shuriken plateados sobre todos los enemigos cerca.",
    "Corte relámpago": "El ninja se vuelve una línea negra con borde rojo; los cortados quedan con un tajo blanco.",
    "Iaidō": "Pose de guardia con la mano en la empuñadura y un aro blanco; el corte sale como una media luna blanca.",
    "Danza de la luna": "Luna llena pálida detrás; el ninja salta entre enemigos dejando medias lunas blancas.",
    "Kawarimi": "Humo gris de cubitos y un tronco de madera donde estaba el ninja; el tronco revienta en astillas.",
    "Kunai con cuerda": "Kunai negro con cuerda roja que vuela, engancha y tira al enemigo hacia el ninja.",
    "Pacto sombra": "Ojos rojos y un aura negra con humo; cada ejecución deja un sello rojo en el suelo.",
}


# ----------------------------------------------------------------------------- mecánica (campos estructurados)
# Lo que hace cada activa en números, para el juego (juego3d/habilidades/) y para el servidor (daño en PvP).
# Distancias en bloques, tiempos en segundos, porcentajes enteros. Todo sale del texto de la habilidad.
#   forma:     circulo (alrededor del que lanza) | cono (adelante) | linea (adelante, ancho 1) | proyectil (al primero
#              en línea; con radio explota en área) | area (zona a `alcance` adelante) | objetivo (el enemigo más cercano
#              en `alcance`) | cadena (salta entre enemigos) | carga (corre y golpea al primero) | muro (fila
#              perpendicular a `alcance` adelante) | trampa (se deja en el suelo) | propio | aliado | invocar
#   pct: daño por golpe en % de "poder"   golpes / cada: varios golpes   duracion: lo que dura el área o la mejora
#   retraso: espera antes del primer golpe   perfora / rebotes: atraviesa o salta   critico: siempre crítico
#   estado: {tipo: frenado|congelado|aturdido|derribado|enredado|quemado|veneno|cegado|empujado|atraido, s, valor}
#   cura: % de vida máxima (al instante)   cura_s: % por segundo durante `duracion`   escudo: % de vida máxima
#   mana: % de maná máximo que devuelve   mejora: {velocidad_ataque|defensa|danio|velocidad|esquivar|critico|alcance|
#   bloqueo|objetivos_extra|primer_golpe|inderribable|invulnerable|sin_ko|veneno_golpes|...: valor}
#   mov: {tipo: adelante|atras|detras|salto, dist}   invoca: {tipo, n, pct, cada}   robo: % del daño que cura
#   aliados: también afecta a aliados   jefes: % extra contra jefes   quita_estados: limpia estados malos
#   estado2: segundo estado   ejecuta: % de vida bajo el cual hace el doble   trampas: cuántas pone alrededor
#   estados nuevos: debilitado (pega valor% menos), marcado (recibe valor% más daño)
MECANICA = {
    # Maine Coon
    "Tajo giratorio": {"forma": "circulo", "radio": 2.2, "pct": 220},
    "Estocada del león": {"forma": "linea", "alcance": 4, "pct": 170, "perfora": True},
    "Golpe partidor": {"forma": "objetivo", "alcance": 2.5, "pct": 260, "estado": {"tipo": "derribado", "s": 1}},
    "Golpe de pomo": {"forma": "objetivo", "alcance": 2, "pct": 100, "estado": {"tipo": "derribado", "s": 1.2}},
    "Segundo aliento": {"forma": "propio", "cura": 20},
    "Tajo doble": {"forma": "objetivo", "alcance": 2.5, "pct": 95, "golpes": 2, "cada": 0.2},
    "Torbellino de acero": {"forma": "circulo", "radio": 2.6, "pct": 50, "golpes": 5, "cada": 0.3},
    "Embestida": {"forma": "carga", "alcance": 5, "pct": 120, "estado": {"tipo": "derribado", "s": 0.5}},
    "Corte del rey": {"forma": "linea", "alcance": 6, "ancho": 2.2, "pct": 250, "golpes": 2, "cada": 0.28, "perfora": True, "vel_onda": 12, "escala_ad": 1.0},
    "Grito de guerra": {"forma": "circulo", "radio": 5, "pct": 0, "estado": {"tipo": "provocado", "s": 4},
                        "duracion": 4, "mejora": {"defensa": 20}},
    "Muro de acero": {"forma": "propio", "duracion": 3, "mejora": {"bloqueo": 60}},
    "Fortaleza": {"forma": "propio", "duracion": 6, "cura_s": 3, "mejora": {"inderribable": 1}},
    "Rugido": {"forma": "propio", "duracion": 6, "mejora": {"velocidad_ataque": 25}},
    "Salto aplastante": {"forma": "circulo", "radio": 2.5, "pct": 160, "mov": {"tipo": "salto", "dist": 2}, "retraso": 0.5},
    "Furia del bosque": {"forma": "propio", "duracion": 10, "mejora": {"danio": 40, "objetivos_extra": 1}},
    # Esfinge
    "Bola de fuego": {"forma": "proyectil", "alcance": 8, "radio": 1.5, "pct": 150},
    "Muro de llamas": {"forma": "muro", "alcance": 3, "largo": 5, "pct": 40, "cada": 1, "duracion": 5},
    "Lluvia de meteoros": {"forma": "area", "alcance": 7, "radio": 3.5, "pct": 110, "retraso": 0.8, "meteoros": 6,
                           "cada": 0.4, "radio_golpe": 2, "duracion": 3, "estado": {"tipo": "aturdido", "s": 1, "prob": 25}},
    "Lanza de hielo": {"forma": "linea", "alcance": 8, "pct": 120, "perfora": True,
                       "estado": {"tipo": "frenado", "s": 2, "valor": 30}},
    "Nova helada": {"forma": "circulo", "radio": 3, "pct": 0, "estado": {"tipo": "congelado", "s": 2}},
    "Ventisca": {"forma": "area", "alcance": 7, "radio": 3.5, "pct": 45, "cada": 0.45, "duracion": 4.5, "empuja": 0.7,
                 "congela_al": 3, "congela_s": 2},
    "Chispa": {"forma": "cadena", "alcance": 7, "rebotes": 2, "pct": 90},
    "Teletransporte": {"forma": "propio", "mov": {"tipo": "adelante", "dist": 6}, "duracion": 0.4, "mejora": {"invulnerable": 1}},
    "Tormenta eléctrica": {"forma": "circulo", "radio": 6, "pct": 120, "golpes": 8, "cada": 0.25, "reparte": True},
    # Mau egipcio
    "Disparo cargado": {"forma": "linea", "alcance": 15, "pct": 260, "perfora": True, "ancho": 0.9,   # como la Q de Varus
                        "carga": {"max": 1.5, "tope": 4.0, "alcance_min": 7, "pct_min": 120, "cae": 15, "lento": 35}},
    "Flecha perforante": {"forma": "linea", "alcance": 10, "pct": 140, "perfora": True},
    "Ojo del halcón": {"forma": "propio", "duracion": 8, "mejora": {"critico": 100, "alcance": 4}},
    "Flecha múltiple": {"forma": "cono", "alcance": 8, "angulo": 60, "pct": 70, "flechas": 5},
    "Salto atrás": {"forma": "proyectil", "alcance": 8, "pct": 100, "mov": {"tipo": "atras", "dist": 4}},
    "Lluvia de flechas": {"forma": "area", "alcance": 7, "radio": 3, "pct": 80, "cada": 1, "duracion": 5},
    "Flecha de enredadera": {"forma": "proyectil", "alcance": 9, "pct": 100, "estado": {"tipo": "enredado", "s": 2}},
    "Trampa de espinas": {"forma": "trampa", "alcance": 2, "radio": 1, "pct": 150, "duracion": 30,
                          "estado": {"tipo": "enredado", "s": 3}},
    "Halcón compañero": {"forma": "invocar", "alcance": 8, "duracion": 15,
                         "invoca": {"tipo": "halcon", "n": 1, "pct": 60, "cada": 1}},
    # Angora
    "Luz curativa": {"forma": "aliado", "alcance": 6, "cura": 14, "casteo": 0.8},
    "Círculo de luz": {"forma": "circulo", "radio": 3, "duracion": 6, "cura_s": 5, "aliados": True},
    "Renacer": {"forma": "aliado", "alcance": 5, "revive": 50},
    "Escudo de luz": {"forma": "propio", "duracion": 6, "escudo": 12},
    "Purificar": {"forma": "aliado", "alcance": 6, "quita_estados": True},
    "Santuario": {"forma": "circulo", "radio": 4, "duracion": 5, "aliados": True, "mejora": {"sin_ko": 1}},
    "Rayo sagrado": {"forma": "linea", "alcance": 8, "pct": 130, "jefes": 30},
    "Martillo de luz": {"forma": "area", "alcance": 2, "radio": 2.5, "pct": 120, "retraso": 0.4,
                        "estado": {"tipo": "aturdido", "s": 1}},
    "Juicio": {"forma": "area", "alcance": 5, "radio": 3, "pct": 380, "retraso": 0.5, "cura": 15, "aliados": True},
    # Gato negro
    "Doble puñalada": {"forma": "objetivo", "alcance": 2, "pct": 90, "golpes": 2, "cada": 0.15},
    "Abanico de dagas": {"forma": "circulo", "radio": 4, "pct": 60},
    "Danza de cuchillas": {"forma": "circulo", "radio": 5, "pct": 50, "golpes": 10, "cada": 0.3, "reparte": True},
    "Paso sombrío": {"forma": "objetivo", "alcance": 6, "pct": 130, "mov": {"tipo": "detras", "dist": 1}},
    "Invisible": {"forma": "propio", "duracion": 5, "mejora": {"invisible": 1, "primer_golpe": 100}},
    "Mil sombras": {"forma": "invocar", "alcance": 6, "duracion": 8, "invoca": {"tipo": "sombra", "n": 3, "pct": 40, "cada": 1}},
    "Dagas envenenadas": {"forma": "propio", "duracion": 8, "mejora": {"veneno_golpes": 40},
                          "estado": {"tipo": "veneno", "s": 4, "valor": 40}},
    "Bomba de humo": {"forma": "circulo", "radio": 3, "pct": 0, "duracion": 4, "cada": 1,
                      "estado": {"tipo": "cegado", "s": 1.2, "valor": 50}},
    "Golpe de suerte": {"forma": "objetivo", "alcance": 2, "pct": 300, "critico": True, "robo": 10},
    # Siamés
    "Ráfaga de puños": {"forma": "objetivo", "alcance": 2, "pct": 40, "golpes": 5, "cada": 0.1},
    "Patada voladora": {"forma": "circulo", "radio": 1.6, "pct": 140, "mov": {"tipo": "salto", "dist": 4},
                        "retraso": 0.45, "estado": {"tipo": "empujado", "s": 0.3, "valor": 2}},
    "Puño del dragón": {"forma": "linea", "alcance": 10, "pct": 400, "perfora": True},
    "Torbellino": {"forma": "circulo", "radio": 3, "pct": 50, "golpes": 4, "cada": 0.5, "duracion": 2,
                   "estado": {"tipo": "atraido", "s": 0.4, "valor": 1}},
    "Paso del viento": {"forma": "propio", "mov": {"tipo": "adelante", "dist": 6}, "duracion": 0.5, "mejora": {"invulnerable": 1}},
    "Tornado": {"forma": "linea", "alcance": 10, "pct": 250, "perfora": True, "ancho": 2,
                "estado": {"tipo": "derribado", "s": 1}},
    "Meditación": {"forma": "propio", "duracion": 2, "cura": 30, "mana": 30, "canaliza": True},
    "Palma interior": {"forma": "objetivo", "alcance": 2, "pct": 150, "ignora_defensa": True},
    "Mil palmas": {"forma": "area", "alcance": 5, "radio": 3, "pct": 80, "golpes": 6, "cada": 0.25},
    # Gato rubio (Samurái): lo propio (guardia, robo de vida, duelo, corte final) en juego3d/habilidades/samurai.gd
    "Tajo del cerezo": {"forma": "cono", "alcance": 2.5, "angulo": 120, "pct": 160},
    "Corte en cruz": {"forma": "objetivo", "alcance": 2, "pct": 110, "golpes": 2, "cada": 0.25,
                      "estado_ultimo": {"tipo": "marcado", "s": 4, "valor": 20}},
    "Tormenta de cerezos": {"forma": "circulo", "radio": 3, "pct": 65, "golpes": 8, "cada": 0.375, "duracion": 3,
                            "final": 180},
    "Guardia de acero": {"forma": "propio", "duracion": 2, "mejora": {"guardia": 1}},
    "Kiai": {"forma": "circulo", "radio": 2.5, "pct": 0, "duracion": 4, "estado": {"tipo": "aturdido", "s": 1},
             "mejora": {"defensa": 40}},
    "Voluntad inquebrantable": {"forma": "propio", "duracion": 6, "mejora": {"sin_ko": 1, "robo_vida": 10}},
    "Paso fugaz": {"forma": "propio", "mov": {"tipo": "adelante", "dist": 4}, "duracion": 4, "mejora": {"primer_golpe": 50}},
    "Onda de filo": {"forma": "linea", "alcance": 6, "ancho": 1.0, "perfora": True, "pct": 130, "retraso": 0.25},
    "Duelo de honor": {"forma": "objetivo", "alcance": 6, "pct": 0, "duelo": 8, "bonus": 30, "recupera": 30},
    # Mastín tibetano
    "Golpe de escudo": {"forma": "objetivo", "alcance": 2, "pct": 120, "estado": {"tipo": "aturdido", "s": 1}},
    "Provocar": {"forma": "circulo", "radio": 5, "pct": 0, "estado": {"tipo": "provocado", "s": 5}},
    "Bastión": {"forma": "propio", "duracion": 8, "mejora": {"bloqueo": 50}},
    "Mazazo": {"forma": "objetivo", "alcance": 2, "pct": 180},
    "Temblor": {"forma": "circulo", "radio": 3, "pct": 110, "retraso": 0.25, "estado": {"tipo": "frenado", "s": 3, "valor": 40}},
    "Avalancha": {"forma": "carga", "alcance": 6, "pct": 300, "arrastra": True, "estado": {"tipo": "empujado", "s": 0.4, "valor": 2}},
    "Pelaje de nieve": {"forma": "propio", "duracion": 6, "escudo": 25},
    "Aullido helado": {"forma": "cono", "alcance": 4, "angulo": 90, "pct": 0, "estado": {"tipo": "debilitado", "s": 5, "valor": 20}},
    "Guardián del Himalaya": {"forma": "propio", "duracion": 6, "mejora": {"sin_ko": 1}},
    # Golden retriever
    "Tótem de vida": {"forma": "area", "alcance": 1.5, "radio": 4, "duracion": 8, "cura_s": 4, "aliados": True},
    "Toque sanador": {"forma": "aliado", "alcance": 6, "cura": 15, "casteo": 1.0},
    "Gran espíritu": {"forma": "aliado", "alcance": 6, "revive": 30, "todos": True},
    "Espíritu del río": {"forma": "proyectil", "alcance": 7, "pct": 130, "estado": {"tipo": "empujado", "s": 0.4, "valor": 2}},
    "Lluvia sanadora": {"forma": "area", "alcance": 4, "radio": 3, "duracion": 5, "cada": 1, "pct": 0, "cura_s": 3,
                        "aliados": True, "estado": {"tipo": "frenado", "s": 1.2, "valor": 20}},
    "Tormenta del espíritu": {"forma": "area", "alcance": 5, "radio": 3, "pct": 350, "retraso": 0.6, "cura": 10, "aliados": True},
    "Raíces atrapantes": {"forma": "area", "alcance": 5, "radio": 2.5, "pct": 80, "retraso": 0.3, "estado": {"tipo": "enredado", "s": 2}},
    "Piel de roble": {"forma": "propio", "duracion": 6, "mejora": {"defensa": 30}},
    "Bosque vivo": {"forma": "area", "alcance": 4, "radio": 3, "pct": 100, "cada": 1, "duracion": 6, "retraso": 0.6},
    # Labrador (Brujo)
    "Orbe sombrío": {"forma": "proyectil", "alcance": 8, "radio": 1.5, "pct": 150},
    "Garras del abismo": {"forma": "linea", "alcance": 5, "ancho": 1.2, "pct": 180, "perfora": True, "retraso": 0.35,
                          "estado": {"tipo": "petrificado", "s": 1}},
    "Eclipse": {"forma": "area", "alcance": 6, "radio": 4, "pct": 70, "cada": 1, "duracion": 6, "retraso": 0.4,
                "estado": {"tipo": "eclipsado", "s": 1.3}},
    "Maldición de pulgas": {"forma": "objetivo", "alcance": 7, "pct": 0, "estado": {"tipo": "maldito", "s": 6, "valor": 40},
                            "estado2": {"tipo": "pulgas", "s": 6, "valor": 20}},
    "Mirada de piedra": {"forma": "objetivo", "alcance": 8, "pct": 0, "retraso": 0.25, "estado": {"tipo": "petrificado", "s": 2}},
    "Maldición ancestral": {"forma": "area", "alcance": 6, "radio": 3.5, "pct": 0, "retraso": 0.5,
                            "estado": {"tipo": "maldito", "s": 8, "valor": 300}, "estado2": {"tipo": "marcado", "s": 8, "valor": 30}},
    "Hueso fantasma": {"forma": "cadena", "alcance": 6, "rebotes": 2, "pct": 90},
    "Sello de piedra": {"forma": "circulo", "radio": 3, "pct": 80, "estado": {"tipo": "petrificado", "s": 1.5}, "revela": True},
    "Manada espectral": {"forma": "invocar", "alcance": 8, "duracion": 12,
                         "invoca": {"tipo": "lobo", "n": 4, "pct": 40, "cada": 1, "aterroriza": 1}},
    # Beagle ("arma": la forma que toma el arma al usarla, MODO_ARMA)
    "Escopetazo": {"forma": "cono", "alcance": 4.5, "angulo": 70, "pct": 170},
    "Ráfaga": {"forma": "objetivo", "alcance": 5, "pct": 60, "golpes": 4, "cada": 0.15, "retraso": 0.15},
    "Aliento de dragón": {"forma": "cono", "alcance": 6, "angulo": 80, "pct": 400, "retraso": 0.3,
                          "estado": {"tipo": "quemado", "s": 3, "valor": 20}},
    "Tiro a la rodilla": {"forma": "proyectil", "alcance": 7.5, "pct": 120, "estado": {"tipo": "enredado", "s": 1.5}},
    "Lluvia de plomo": {"forma": "area", "alcance": 7, "radio": 2.5, "pct": 35, "golpes": 5, "cada": 0.2, "retraso": 0.2,
                        "estado": {"tipo": "frenado", "s": 2, "valor": 40}},
    "Danza de plomo": {"forma": "circulo", "radio": 5, "pct": 45, "golpes": 8, "cada": 0.25},
    "Mira telescópica": {"forma": "objetivo", "alcance": 16, "pct": 0, "estado": {"tipo": "marcado", "s": 8, "valor": 10}},
    "Tiro de supresión": {"forma": "objetivo", "alcance": 14, "pct": 120, "estado": {"tipo": "aturdido", "s": 1}},
    "Tiro a la cabeza": {"forma": "objetivo", "alcance": 18, "pct": 500, "casteo": 1.0},
    # Rottweiler
    "Doble hachazo": {"forma": "objetivo", "alcance": 2, "pct": 100, "golpes": 2, "cada": 0.2},
    "Torbellino de hachas": {"forma": "circulo", "radio": 2.3, "pct": 70, "golpes": 3, "cada": 0.25},
    "Ejecutar": {"forma": "objetivo", "alcance": 2, "pct": 300, "ejecuta": 30, "retraso": 0.25},
    "Rabia": {"forma": "propio", "duracion": 8, "mejora": {"danio": 30, "defensa": -20}},
    "Salto furioso": {"forma": "objetivo", "alcance": 5, "pct": 150, "mov": {"tipo": "al_objetivo", "dist": 5}, "retraso": 0.45,
                      "estado": {"tipo": "derribado", "s": 1}},
    "Frenesí": {"forma": "propio", "duracion": 10, "mejora": {"velocidad_ataque": 50, "cura_golpe": 3}},
    "Gruñido": {"forma": "circulo", "radio": 4, "pct": 0, "estado": {"tipo": "debilitado", "s": 5, "valor": 20}},
    "Segundo aire": {"forma": "propio", "cura": 25},
    "Imparable": {"forma": "propio", "duracion": 6, "mejora": {"defensa": 30, "inderribable": 1, "inmune": 1}},
    # Pastor alemán
    "Estocada": {"forma": "linea", "alcance": 3, "pct": 140, "perfora": True},
    "Barrido": {"forma": "cono", "alcance": 2.5, "angulo": 180, "pct": 120, "estado": {"tipo": "empujado", "s": 0.3, "valor": 2}},
    "Lanza del guardián": {"forma": "linea", "alcance": 10, "pct": 350, "perfora": True, "retraso": 0.2},
    "Cubrir aliado": {"forma": "aliado", "alcance": 6, "duracion": 5, "cubre": 50, "mov": {"tipo": "al_aliado", "dist": 6}},
    "Muro de escudos": {"forma": "propio", "duracion": 4, "mejora": {"bloqueo": 50}},
    "Bandera del bando": {"forma": "area", "alcance": 1.5, "radio": 4, "duracion": 10, "aliados": True,
                          "mejora": {"defensa": 20, "danio": 20}},
    "Silbato": {"forma": "objetivo", "alcance": 3, "pct": 0, "estado": {"tipo": "aturdido", "s": 1.5}},
    "Persecución": {"forma": "carga", "alcance": 6, "pct": 110, "estado": {"tipo": "frenado", "s": 3, "valor": 40}},
    "Orden de arresto": {"forma": "objetivo", "alcance": 6, "pct": 0, "estado": {"tipo": "enredado", "s": 3},
                         "estado2": {"tipo": "marcado", "s": 3, "valor": 25}},
    # Husky siberiano
    # Husky siberiano (Ninja). "marca": marcas de veneno de sapo que deja cada golpe (juego3d/habilidades/ninja.gd)
    "Abanico de shuriken": {"forma": "cono", "alcance": 5.4, "angulo": 60, "pct": 60, "marca": 1, "shuriken": 5},
    "Bomba de sapo": {"forma": "area", "alcance": 4, "radio": 2.5, "pct": 0, "duracion": 4, "cada": 1, "marca": 1},
    "Lluvia de mil estrellas": {"forma": "circulo", "radio": 5.4, "pct": 40, "golpes": 12, "cada": 0.25,
                                "reparte": True, "marca": 1},
    "Corte relámpago": {"forma": "carga", "alcance": 5, "pct": 150, "perfora": True, "reinicia_al_matar": True},
    "Iaidō": {"forma": "propio", "duracion": 1, "mejora": {"iaido": 1}, "pct": 150, "contra": 250,
              "estado": {"tipo": "aturdido", "s": 1}},
    "Danza de la luna": {"forma": "circulo", "radio": 5, "pct": 70, "golpes": 6, "cada": 0.33, "reparte": True,
                         "max_objetivos": 3, "carga_velocidad": True},
    "Kawarimi": {"forma": "propio", "duracion": 5, "mejora": {"kawarimi": 1}, "pct": 60, "radio": 2,
                 "estado": {"tipo": "aturdido", "s": 1}},
    "Kunai con cuerda": {"forma": "proyectil", "alcance": 8, "pct": 20, "marca": 1, "jala": 3.5},
    "Pacto sombra": {"forma": "propio", "duracion": 6, "mejora": {"pacto": 1}},
}

# ----------------------------------------------------------------------------- elementos (decisión del dueño, dic 2026)
# Ciclo Agua > Fuego > Tierra > Eléctrico > Agua; el hielo es parte del agua y la naturaleza de la tierra; Luz y
# Oscuridad se ganan entre sí. Las que no están aquí son físicas (neutras). Tabla: juego3d/combate/elementos.gd
REGLA_ELEMENTOS = ("Ciclo: Agua > Fuego > Naturaleza > Eléctrico > Agua (el hielo es parte del agua; la tierra, de la "
                   "naturaleza). Luz y Oscuridad se ganan entre sí. Un objetivo petrificado cuenta como Naturaleza. Eficaz +25%, "
                   "resistido -20%. Solo contra monstruos (\"elemento\" en monstruos.json); en PvP no cuenta. Sin "
                   "\"elemento\": físico (neutro). Tabla: juego3d/combate/elementos.gd")
ELEMENTOS = {
    "fuego": ["Bola de fuego", "Muro de llamas", "Lluvia de meteoros", "Aliento de dragón", "Corte del rey"],
    "electrico": ["Chispa", "Tormenta eléctrica"],
    "luz": ["Rayo sagrado", "Martillo de luz", "Juicio"],
    "agua": ["Espíritu del río", "Lluvia sanadora", "Tormenta del espíritu", "Lanza de hielo", "Nova helada", "Ventisca"],
    "oscuridad": ["Orbe sombrío", "Eclipse", "Maldición ancestral"],
    "tierra": ["Temblor", "Avalancha", "Garras del abismo", "Mirada de piedra", "Sello de piedra", "Raíces atrapantes",
               "Bosque vivo", "Flecha de enredadera"],
}

PASIVAS_EFECTO = "Las pasivas no tienen animación propia: cuando se activan, su icono hexagonal brilla un instante sobre la cabeza."


def _con_efectos():
    for (_b, _r, _n, _c, _p, ramas) in RAZAS:
        for r in ramas:
            for h in r["habilidades"]:
                if h["tipo"] == "activa" and "mecanica" in h:
                    continue                                 # las de habilidades_extra.py traen todo
                if h["tipo"] == "activa":
                    assert h["nombre"] in EFECTOS, h["nombre"]
                    h["efecto"] = EFECTOS[h["nombre"]]
                    if h["nombre"] in MECANICA:
                        h["mecanica"] = MECANICA[h["nombre"]]
                    for elem, nombres in ELEMENTOS.items():
                        if h["nombre"] in nombres:
                            h["elemento"] = elem


_con_efectos()


if __name__ == "__main__":
    main()
