extends Node3D
## Efecto cosmético. Una sola malla de instancias por lanzamiento.
const Elementos := preload("res://juego3d/combate/elementos.gd")
var piezas := MultiMesh.new()
var edad := 0.0
var frente := Vector3.FORWARD
var radial := false
var radio := 1.0

static func lanzar(ctx: Dictionary, elemento: String, nivel: int) -> void:
	var escena: Node = ctx.escena
	if not is_instance_valid(escena) or nivel >= 3:
		return
	if escena.get_tree().get_node_count_in_group("astra_pulso") >= (8 if nivel < 2 else 3):
		return
	var p := new()
	escena.add_child(p)
	p.add_to_group("astra_pulso")
	p.frente = ctx.dir
	p.radial = str(ctx.mec.get("forma", "")) in ["circulo", "propio", "area", "aliado", "invocar"]
	p.radio = clampf(float(ctx.mec.get("radio", 1.2)), 0.7, 3.8)
	p.global_position = ctx.punto if ctx.mec.get("forma") in ["area", "aliado", "invocar"] else ctx.desde
	p.armar(Elementos.color(elemento) if elemento != "" else Color("ffcf77"), 24 if nivel < 2 else 12)

func armar(tinte: Color, cantidad: int) -> void:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	var caja := BoxMesh.new()
	caja.material = m
	piezas.transform_format = MultiMesh.TRANSFORM_3D
	piezas.use_colors = true
	piezas.mesh = caja
	piezas.instance_count = cantidad
	for i in cantidad:
		piezas.set_instance_color(i, tinte.lerp(Color.WHITE, 0.58 if i % 3 == 0 else 0.0))
	var nodo := MultiMeshInstance3D.new()
	nodo.multimesh = piezas
	nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nodo)
	_process(0.0)

func _process(delta: float) -> void:
	edad += delta
	if edad >= 0.45:
		queue_free()
		return
	var t := edad / 0.45
	var avance := 1.0 - (1.0 - t) * (1.0 - t)
	for i in piezas.instance_count:
		var u := float(i) / piezas.instance_count
		var a := TAU * u + t * 0.48 if radial else (u - 0.5) * 1.35
		var dir := frente.rotated(Vector3.UP, a)
		var pos := dir * ((0.28 + avance * 0.72) * radio if radial else 0.48 + avance * (1.1 + 0.3 * (i % 3)))
		pos.y = 0.12 + t * t * 0.45 if radial else 0.83 + sin(t * PI) * 0.32 + (u - 0.5) * 0.65
		var tam := Vector3(0.17, 0.06, 0.056) if radial else Vector3(0.044, 0.048, 0.24)
		var base := Basis(Vector3.UP, atan2(dir.x, dir.z)) * Basis.from_scale(tam * (1.0 - t))
		piezas.set_instance_transform(i, Transform3D(base, pos))
