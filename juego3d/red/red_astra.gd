extends "res://juego3d/red/red.gd"
## Extiende el transporte existente y conserva los mensajes del protocolo base.
signal fauna(datos: Dictionary)
signal premio_fauna(datos: Dictionary)
## El jugador que maneja a un monstruo compartido empezó con él un ataque especial, o se lo cortaron (op 85): {i, gen, a, x, z, p, de}.
signal acto_fauna(datos: Dictionary)
## Mascotas (servidor/modulos/mascotas.lua; juego3d/mascotas/): cambió cuáles tiene mi cuenta o cuál llevo.
signal mascotas_cambio
## La mascota de otro empezó un ataque (op 87): {id: su dueño, a: cuál, o: contra quién}.
signal mascota_vista(datos: Dictionary)
## Me llega el canto de la mascota de uno de mi grupo (op 87): {de, a, cura, mana, vel, limpia}.
signal canto_recibido(datos: Dictionary)
var mascotas := {"tiene": [], "elegida": ""}
var mascota_estado := {}               # va en cada movimiento: {pt: la mascota que llevo, pe: contra quién pelea}
var es_de_mascota := false             # el golpe que se está mandando lo dio la mascota...
var mascota_provoca := false           # ...y además atrae al monstruo hacia su dueño (Bastionte)
var aguanto_mascota := -1               # el cuadro en que un golpe de un monstruo lo aguantó la mascota: ese no cuenta para mí

signal aventura(datos: Dictionary)
signal sede(datos: Dictionary)
## Santuarios elementales (servidor/modulos/santuarios.lua): lo que manda el servidor (op 81).
signal santuario(datos: Dictionary)
signal bendicion_estado(datos: Dictionary)
var bendicion_actual: Dictionary = {}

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
	var d := {"i": i, "gen": gen, "dano": dano}
	if es_de_mascota:
		d.m = true                     # cuenta para derrotarlo, no para los premios de los jefes
		if mascota_provoca:
			d.p = true
	_enviar_dato(71, d)

## Un monstruo compartido me pegó: el servidor lo anota para "quién aguantó más" (minijefes y jefes).
func danio_fauna(i: int, gen: int, dano: int) -> void:
	if aguanto_mascota == Engine.get_process_frames():
		return
	_enviar_dato(77, {"i": i, "gen": gen, "d": dano})


## Mascotas: elegir cuál llevo ("" = ninguna), pedir cuáles tengo.
func mascota_elegir(id: String) -> void:
	if sin_conexion or not en_mundo:
		if id == "" or id in mascotas.tiene:
			mascotas.elegida = id
			mascotas_cambio.emit()
		return
	_enviar_dato(86, {"que": "elegir", "id": id})

## La mía empezó un ataque: los que están cerca lo ven. contra: "m12" un monstruo, "j<id>" un jugador, "" nadie.
func mascota_ataca(ataque: String, contra: String) -> void:
	_enviar_dato(86, {"que": "ataca", "a": ataque, "o": contra})

## La mía le pegó a otro jugador: el servidor revisa que la lleve, que estén cerca y el tope de ese ataque.
func golpe_mascota(id: String, dano: int, ataque: String) -> void:
	_enviar_dato(86, {"que": "golpe", "objetivo": id, "danio": dano, "a": ataque})

## Un compás del canto de la mía (k: 0 el primero) les llegó a estos de mi grupo. Cuánto les da, lo dice el servidor.
func canto_mascota(ataque: String, k: int, quienes: Array) -> void:
	_enviar_dato(86, {"que": "canto", "a": ataque, "k": k, "para": quienes})

func _enviar_dato(op: int, datos: Dictionary) -> void:
	if op == OP_MOVER and not mascota_estado.is_empty():
		datos.merge(mascota_estado)
	super(op, datos)

## Un monstruo compartido que manejo yo empezó un ataque especial: el servidor se lo pasa a los que lo tienen cerca y así lo ven todos.
## acto: cuál ("" = se lo cortaron; "+..." = algo que pasó en ese ataque). dura: segundos en que no se lo puede llevar otro. puntos: lo
## que hace falta para que salga igual (dónde cae, el azar). corta: no lo manejo yo, pero lo aturdí: le corto el ataque y me lo quedo.
func avisar_acto(i: int, gen: int, acto: String, dura: float, lugar: Vector3, puntos: Array, corta: bool) -> void:
	var d := {"i": i, "gen": gen, "a": acto, "s": snappedf(dura, 0.1), "x": snappedf(lugar.x, 0.01), "z": snappedf(lugar.z, 0.01)}
	if not puntos.is_empty():
		d.p = puntos
	if corta:
		d.corta = true
	_enviar_dato(84, d)

func _recibir(m: Dictionary) -> void:
	var md: Dictionary = m.get("match_data", {})
	var op := int(md.get("op_code", 0))
	if op != 72 and op != 73 and op != 75 and op != 78 and op != 81 and op != 83 and op != 85 and op != 87:
		super._recibir(m)
		return
	if op == 87:                                             # cuáles tengo llega pegado a la entrada, antes de que en_mundo valga
		var suyo = JSON.parse_string(Marshalls.base64_to_utf8(str(md.get("data", "")))) if str(md.get("match_id", "")) == partida_id else null
		if suyo is Dictionary:
			_de_mascotas(suyo)
		return
	if str(md.get("match_id", "")) != partida_id or en_batalla or not en_mundo:
		return
	var datos = JSON.parse_string(Marshalls.base64_to_utf8(str(md.get("data", ""))))
	if datos is Dictionary:
		if op == 83:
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
		elif op == 85:
			acto_fauna.emit(datos)
		else:
			premio_fauna.emit(datos)


func _de_mascotas(d: Dictionary) -> void:
	match str(d.get("que", "")):
		"mias":
			mascotas = {"tiene": d.get("tiene", []) if d.get("tiene") is Array else [], "elegida": str(d.get("elegida", ""))}
			mascotas_cambio.emit()
		"ataca":
			mascota_vista.emit(d)
		"canto":
			canto_recibido.emit(d)
