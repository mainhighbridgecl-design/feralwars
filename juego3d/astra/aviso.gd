extends Node3D
## La orilla fija representa el alcance horizontal. La onda interior marca el tiempo.
const TONOS := {
	"lagarto_arena":"ffbb48","buho_nival":"62edff","buho_del_rey":"ffdb68",
	"dragon_esmeralda_anciano":"40ff9f","mapache_espectral":"df74ff",
	"carnero_rayo":"fff453","dragon_fuego_anciano":"ff5726",
	"lince_salvaje":"c4ff56","bisonte_blindado":"ff5a3c","lobo_alfa":"ff9628","jabali_bravo":"ff462e",
	"aguila_cumbres":"ffbe28","hiena_carronera":"ffd63c","hiena_punk":"c8f02e","tigre_muay_thai":"ffb41e","armadillo_acorazado":"ff7832",
	"cangrejo_ermitano":"78f0ff","pantera_selva":"96ff5a","leon_alba":"ffb23c"
}
var material := ShaderMaterial.new()
var fragmentos: MultiMeshInstance3D
var radio: float
var id: String
var tono: Color

func preparar(tipo: String, alcance: float) -> void:
	id = tipo
	tono = Color(TONOS.get(id,"ff802e"))
	radio = alcance
	var aro := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE*radio*2.0
	material.shader = preload("res://juego3d/astra/aviso.gdshader")
	material.set_shader_parameter("tinte",tono)
	plano.material = material
	aro.mesh = plano
	aro.position.y = 0.045
	aro.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(aro)

func _crear_fragmentos() -> void:
	fragmentos = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var caja := BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	caja.material = mat
	mm.mesh = caja
	mm.instance_count = 32
	for i in mm.instance_count:
		mm.set_instance_color(i,tono.lightened(0.7 if i%3==0 else 0.0))
	fragmentos.multimesh = mm
	fragmentos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fragmentos)

func actualizar(carga: float, salida: float, detalle: bool) -> void:
	show()
	material.set_shader_parameter("avance",carga)
	material.set_shader_parameter("salida",salida)
	if not detalle:
		if fragmentos:
			fragmentos.hide()
		return
	if not fragmentos:
		_crear_fragmentos()
	fragmentos.show()
	var mm := fragmentos.multimesh
	var brillo := (0.35+0.65*carga)*(1.0-salida)
	for i in mm.instance_count:
		var ang := TAU*i/mm.instance_count
		var dist := 0.93-0.28*carga+0.33*salida
		var alto := 0.12+0.28*carga+sin(salida*PI)*0.72
		var giro := ang
		var forma := Vector3(0.065,0.19,0.065)
		var inclinacion := 0.36
		match id:
			"buho_nival":
				forma.y = 0.35+0.45*(i%2)
				alto += forma.y*0.45
			"carnero_rayo":
				inclinacion = 0.63 if i%2==0 else -0.63
				forma = Vector3(0.055,0.48,0.055)
				giro = TAU*floorf(i/2.0)/16.0
				alto += (i%2)*0.36
			"dragon_fuego_anciano","lagarto_arena":
				alto *= 0.6+0.65*sin(ang*7+carga*5.0)+0.6
				forma.y = alto
				forma.x = 0.16
			_:
				giro += carga*1.45+salida
				alto += 0.25*(1.0+sin(ang*4+carga*TAU))
				inclinacion = 1.15
				forma.y = 0.35
		var eje := Basis(Vector3.UP,giro)
		var pos := eje*Vector3(0,alto,radio*dist)
		var rot := eje*Basis(Vector3.BACK,inclinacion)
		mm.set_instance_transform(i,Transform3D(rot.scaled_local(forma*brillo),pos))
