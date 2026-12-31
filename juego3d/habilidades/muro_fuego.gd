extends Node3D
## Barrera horizontal temporal. Se comprueba el segmento entero de movimiento para no atravesarla en un salto de cuadro.
const GRUPO := "muro_fuego_temporal"
var contra_local := false
var normal := Vector3.FORWARD
var largo := 5.0
var vence := 0.0

static func crear(ctx: Dictionary, jugador: Node3D) -> void:
	var q: Node3D = ctx["quien"]
	var m: Dictionary = ctx["mec"]
	var muro := new()
	muro.contra_local = q != jugador and q.is_in_group("objetivo_combate")
	muro.normal = Vector3(ctx["dir"].x, 0, ctx["dir"].z).normalized()
	muro.largo = float(m.get("largo", 5))
	muro.vence = Time.get_ticks_msec() / 1000.0 + float(m.get("duracion", 5))
	ctx["escena"].add_child(muro)
	muro.global_position = ctx["punto"]
	muro.add_to_group(GRUPO)

func _process(_dt: float) -> void:
	if Time.get_ticks_msec() / 1000.0 >= vence:
		queue_free()

static func bloquea(actor: Node3D, desde: Vector3, hasta: Vector3, local: bool, radio := 0.4) -> bool:
	if not actor.is_inside_tree():
		return false
	for m in actor.get_tree().get_nodes_in_group(GRUPO):
		if m.vence <= Time.get_ticks_msec() / 1000.0:
			continue
		# Al jugador local lo bloquea únicamente el muro rival. Monstruos/bots hostiles: los muros de su enemigo.
		if local:
			if not m.contra_local:
				continue
		elif m.contra_local or not actor.is_in_group("objetivo_combate"):
			continue
		if cruza(desde - m.global_position, hasta - m.global_position, m.normal, m.largo * 0.5 + radio, 0.45 + radio):
			return true
	return false

static func cruza(a: Vector3, b: Vector3, n: Vector3, mitad: float, ancho: float) -> bool:
	var lado := Vector3(n.z, 0, -n.x)
	var z0 := a.dot(n)
	var z1 := b.dot(n)
	var x0 := a.dot(lado)
	var x1 := b.dot(lado)
	# Si nace dentro, puede salir hacia su lado sin atravesar el centro.
	if absf(z0) <= ancho and absf(x0) <= mitad:
		return (z0 > 0.0 and z1 < z0 or z0 < 0.0 and z1 > z0) and absf(x1) <= mitad
	var entrada := 0.0
	var salida := 1.0
	for eje in [[x0, x1, mitad], [z0, z1, ancho]]:
		var a0: float = eje[0]
		var d: float = eje[1] - a0
		var limite: float = eje[2]
		if absf(d) < 0.00001:
			if absf(a0) > limite:
				return false
			continue
		var t0 := (-limite - a0) / d
		var t1 := (limite - a0) / d
		entrada = maxf(entrada, minf(t0, t1))
		salida = minf(salida, maxf(t0, t1))
		if entrada > salida:
			return false
	return true
