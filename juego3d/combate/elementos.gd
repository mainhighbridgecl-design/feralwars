extends RefCounted
## Elementos de las habilidades (decisión del dueño, 12 dic 2026).
##   Ciclo de 4: Agua > Fuego > Naturaleza > Eléctrico > Agua (cada uno le gana a 1 y pierde contra 1).
##   El hielo es parte del agua y la tierra es parte de la naturaleza (15 dic 2026: el elemento se llama solo Naturaleza).
##   Luz y Oscuridad aparte: cada una le gana a la otra.
##   Los estados activos alteran temporalmente la afinidad (2x o 0,5x).
##   Sin elemento = físico (golpes normales y el resto de las habilidades): siempre neutro.
## La habilidad lo trae en "elemento" (juego/datos/habilidades.json). El monstruo lo traerá en "elemento" de
## juego/datos/monstruos.json: por ahora solo la Pantera (eléctrico) y el Tigre Muay Thai (fuego); vendrán el pato de
## fuego, el mono de hielo... Solo contra monstruos y jefes: en PvP no cuenta.

const EstadosH := preload("res://juego3d/habilidades/estados.gd")
const Afinidad := preload("res://juego3d/combate/afinidad_estados.gd")
const EFICAZ := 1.25
const RESISTE := 0.8
const LE_GANA := {
	"agua": ["fuego"],          # apaga el fuego
	"fuego": ["naturaleza"],    # quema las plantas y la tierra
	"naturaleza": ["electrico"],  # la tierra descarga el rayo
	"electrico": ["agua"],      # el agua conduce
	"luz": ["oscuridad"],
	"oscuridad": ["luz"],
}
const PARTE_DE := Afinidad.ALIAS   # el hielo cuenta como agua; la tierra, como naturaleza
const NOMBRE := {"agua": "Agua", "fuego": "Fuego", "electrico": "Eléctrico", "naturaleza": "Naturaleza", "luz": "Luz", "oscuridad": "Oscuridad"}
const COLOR := {
	"agua": Color8(90, 170, 255), "fuego": Color8(255, 130, 50), "electrico": Color8(255, 226, 70),
	"naturaleza": Color8(120, 170, 80),
	"luz": Color8(255, 244, 170), "oscuridad": Color8(170, 110, 230),
}


## Multiplicador del daño de un ataque de `ataque` contra un objetivo de `defensa` ("" = físico).
static func multiplicador(ataque: String, defensa: String) -> float:
	ataque = PARTE_DE.get(ataque, ataque)
	defensa = PARTE_DE.get(defensa, defensa)
	if ataque == "" or defensa == "":
		return 1.0
	if defensa in LE_GANA.get(ataque, []):
		return EFICAZ
	if ataque in LE_GANA.get(defensa, []):
		return RESISTE
	return 1.0


static func nombre(e: String) -> String:
	e = PARTE_DE.get(e, e)
	return str(NOMBRE.get(e, "Físico"))


static func color(e: String) -> Color:
	e = PARTE_DE.get(e, e)
	return COLOR.get(e, Color(0.85, 0.85, 0.85))


## Elemento de un objetivo del mundo: solo los monstruos (y jefes) con "elemento" en sus datos.
## Afinidad temporal del último estado elemental activo, o elemento innato.
static func de_objetivo(o: Object) -> String:
	if o == null or not o.has_method("recibir_golpe"):
		return ""
	var est = EstadosH.si_hay(o as Node3D) if o is Node3D else null
	if est != null:
		var temporal := Afinidad.temporal(est.activos, Time.get_ticks_msec() / 1000.0)
		if temporal != "":
			return temporal
	var d = o.get("datos")
	return str(d.get("elemento", "")) if d is Dictionary else ""

## Daño PvE: los estados temporales sustituyen la afinidad innata, sin multiplicar ambas.
static func multiplicador_objetivo(ataque: String, o: Object) -> float:
	var est = EstadosH.si_hay(o as Node3D) if o is Node3D else null
	if est != null:
		var temporal := Afinidad.temporal(est.activos, Time.get_ticks_msec() / 1000.0)
		if temporal != "":
			return Afinidad.multiplicador(ataque, temporal)
	return multiplicador(ataque, de_objetivo(o))
