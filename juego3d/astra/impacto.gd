extends MultiMeshInstance3D
## Destello puramente visual. La distribución fija evita consumir el azar del combate.
var edad := 0.0
var intenso := false
var elemento := ""
var detalle := 0
var onda: MeshInstance3D
static var _caja: BoxMesh
static var _anillos := {}

static func emitir(escena: Node, punto: Vector3, critico: bool, calidad: int, tipo := "") -> void:
	if calidad >= 3 or (calidad == 2 and not critico) or not is_instance_valid(escena) or not escena.is_inside_tree():
		return
	if escena.get_tree().get_node_count_in_group("chispas_astra") >= (4 if calidad==0 else 2):
		return
	var fx := new()
	fx.intenso = critico
	fx.elemento = tipo
	fx.detalle = calidad
	escena.add_child(fx)
	fx.global_position = punto
	fx.add_to_group("chispas_astra")

func _ready() -> void:
	var tono := preload("res://juego3d/combate/elementos.gd").color(elemento) if elemento!="" else Color("73e6ff")
	if not _caja:
		var material := StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.vertex_color_use_as_albedo = true
		_caja = BoxMesh.new()
		_caja.material = material
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = _caja
	var cantidad := 16 if intenso else (12 if elemento!="" else 7)
	multimesh.instance_count = cantidad if detalle==0 else mini(8,cantidad)
	for i in multimesh.instance_count:
		var color := Color("ffab31") if intenso and i%2==0 else tono
		multimesh.set_instance_color(i,Color.WHITE if i%5==1 else color)
	if detalle<2 and (intenso or elemento!=""):
		_anillo(Color("ffb530") if intenso else tono)
	_process(0)

func _anillo(tono: Color) -> void:
	if not _anillos.has(tono):
		var aro := TorusMesh.new()
		aro.rings = 40
		aro.ring_segments = 6
		aro.inner_radius = 0.94
		aro.outer_radius = 1.0
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = tono
		aro.material = mat
		_anillos[tono] = aro
	onda = MeshInstance3D.new()
	onda.mesh = _anillos[tono]
	onda.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(onda)

func _process(delta: float) -> void:
	edad += delta
	var t := edad/(0.43 if intenso else (0.36 if elemento!="" else 0.23))
	if t>=1.0:
		queue_free()
		return
	var avance := t*(2.0-t)
	var r := 0.16+avance*(1.42 if intenso else 1.03)
	if onda:
		var radio := r if elemento!="oscuridad" else 1.25-avance
		onda.scale = Vector3(radio,1.0-t,radio)
		onda.rotation.x = (0.45 if intenso else 0.16)*(1.0-t)
		onda.position.y = t*0.24
		onda.visible = t<0.74
	for i in multimesh.instance_count:
		var a := i*2.4
		var dir := Vector3(cos(a),sin(a),sin(4.1*i)*0.65).normalized()
		var lateral := Vector3(cos(a),0,sin(a))
		var salto := 4.0*t*(1.0-t)*(0.45+0.18*(i%4))
		var pos := dir*r*(1.0-0.09*(i%4))+Vector3.UP*(0.27*t-0.46*t*t)
		var forma := Vector3(0.055,0.055,0.42 if intenso else 0.22)
		match elemento:
			"fuego":
				dir = (lateral+Vector3.UP*(1.0+i%3)).normalized()
				pos = lateral*r*0.82+Vector3.UP*avance*(0.35+0.38*(i%4))
				forma = Vector3(0.11,0.11,0.46)
			"agua","hielo":
				pos = lateral*r+Vector3.UP*(salto-t*0.35)
				dir = (lateral+Vector3.UP*(1.0-2.0*t)).normalized()
				forma = Vector3(0.105,0.105,0.33)
			"tierra","naturaleza":
				pos = lateral*r+Vector3.UP*(salto*0.76-t*0.55)
				dir = lateral.rotated(Vector3.UP,t*4.0)
				forma = Vector3(0.21,0.19,0.24)
			"electrico":
				var par := i/2
				var eje := Vector3(cos(par*2.4),0,sin(par*2.4))
				var signo := 1.0 if i%2==0 else -1.0
				dir = (eje+Vector3.UP*signo).normalized()
				pos = eje*(r-signo*0.21*(1.0-t))+Vector3.UP*(0.2+0.2*(par%3))
				forma.z = 0.63
			"luz":
				forma.z = 0.82 if i%2==0 else 0.38
				pos += Vector3.UP*t*0.52
			"oscuridad":
				dir = lateral.rotated(Vector3.UP,t*3.5)
				pos = dir*(1.24-avance)+Vector3.UP*(t+0.23*sin(a))
				dir = dir.rotated(Vector3.UP,1.25)
				forma = Vector3(0.13,0.12,0.52)
		if intenso and i%2==0:
			dir = Vector3(cos(a),sin(a),0.3).normalized()
			pos = dir*r
			forma = Vector3(0.082,0.082,0.66)
		multimesh.set_instance_transform(i,Transform3D(Basis.looking_at(dir).scaled_local(forma*(1.0-t)),pos))
