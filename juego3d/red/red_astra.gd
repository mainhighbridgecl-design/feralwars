extends "res://juego3d/red/red.gd"
## Extiende el transporte existente y conserva los mensajes del protocolo base.
signal fauna(datos: Dictionary)
signal premio_fauna(datos: Dictionary)

signal aventura(datos: Dictionary)
signal sede(datos: Dictionary)
## Santuarios elementales (servidor/modulos/santuarios.lua): lo que manda el servidor (op 81).
signal santuario(datos: Dictionary)
signal bendicion_estado(datos: Dictionary)
signal cadaveres_estado(datos: Dictionary)
var bendicion_actual: Dictionary = {}

func cadaveres_enviar(op: String, detalles := {}) -> void:
	if en_mundo and not en_batalla:
		var d := {"op": op}
		d.merge(detalles)
		_enviar_dato(84, d)

func bendicion_enviar(op: String, detalles := {}) -> void:
	if en_mundo and not en_batalla:
		var d := {"op": op}
		d.merge(detalles)
		_enviar_dato(82, d)

## Santuarios elementales: entrar, salir, golpes al jefe, su posición y sus especiales (op 80).
func santuario_enviar(op: String, detalles := {}) -> void:
	if en_mundo and not en_batalla:
		var d := {"op": op}
		d.merge(detalles)
		_enviar_dato(80, d)

func visitar(op: String, direccion := Vector2.ZERO) -> void:
	if en_mundo and not en_batalla:
		_enviar_dato(79,{"op":op,"x":direccion.x,"z":direccion.y})


func expedicion(op: String, i := 0, detalles := {}) -> void:
	if en_mundo and not en_batalla:
		var d := {"op":op,"i":i,"version":2}
		d.merge(detalles)
		_enviar_dato(74,d)

func consultar_fauna(n: int, zona: Array) -> void:
	_enviar_dato(70, {"v": 1, "n": n, "zona": zona})

func golpear_fauna(i: int, gen: int, dano: int) -> void:
	_enviar_dato(71, {"i": i, "gen": gen, "dano": dano})

## Un monstruo compartido me pegó: el servidor lo anota para "quién aguantó más" (minijefes y jefes).
func danio_fauna(i: int, gen: int, dano: int) -> void:
	_enviar_dato(77, {"i": i, "gen": gen, "d": dano})

func _recibir(m: Dictionary) -> void:
	var md: Dictionary = m.get("match_data", {})
	var op := int(md.get("op_code", 0))
	if op != 72 and op != 73 and op != 75 and op != 78 and op != 81 and op != 83 and op != 85:
		super._recibir(m)
		return
	if str(md.get("match_id", "")) != partida_id or en_batalla or not en_mundo:
		return
	var datos = JSON.parse_string(Marshalls.base64_to_utf8(str(md.get("data", ""))))
	if datos is Dictionary:
		if op == 85:
			cadaveres_estado.emit(datos)
		elif op == 83:
			bendicion_actual = datos
			bendicion_estado.emit(datos)
		elif op == 81:
			santuario.emit(datos)
		elif op == 78:
			sede.emit(datos)
		elif op == 75:
			aventura.emit(datos)
		elif op == 72:
			fauna.emit(datos)
		else:
			premio_fauna.emit(datos)
