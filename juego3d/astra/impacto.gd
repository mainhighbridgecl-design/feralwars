extends MultiMeshInstance3D
## Destello puramente visual. La distribución fija evita consumir el azar del combate.
var edad := 0.0
var intenso := false

static func emitir(escena: Node, punto: Vector3, critico: bool, calidad: int) -> void:
	if calidad >= 3 or (calidad == 2 and not critico) or escena == null:
		return
	if escena.get_tree().get_node_count_in_group("chispas_astra") >= 4:
		return
	var fx := new()
	fx.intenso = critico
	escena.add_child(fx)
	fx.global_position = punto
	fx.add_to_group("chispas_astra")

func _ready() -> void:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	var caja := BoxMesh.new()
	caja.material = material
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = caja
	multimesh.instance_count = 16 if intenso else 7
	for i in multimesh.instance_count:
		var color := Color("ff9838") if intenso else Color("73e6ff")
		multimesh.set_instance_color(i,Color.WHITE if i%3==0 else color)
	_process(0)

func _process(delta: float) -> void:
	edad += delta
	var t := edad/(0.38 if intenso else 0.23)
	if t>=1.0:
		queue_free()
		return
	for i in multimesh.instance_count:
		var a := i*2.4
		var dir := Vector3(cos(a),sin(a),sin(4.1*i)*0.65).normalized()
		var radio := (0.17 + t*(2.0-t)*(0.9 if intenso else 0.54))*(1.0-0.09*(i%4))
		var pos := dir*radio + Vector3.UP*(0.27*t-0.46*t*t)
		var forma := Vector3(0.052,0.052,0.34 if intenso else 0.19)*(1.0-t)
		multimesh.set_instance_transform(i,Transform3D(Basis.looking_at(dir).scaled_local(forma),pos))
