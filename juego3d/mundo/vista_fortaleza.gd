extends SubViewportContainer
## Maqueta 3D local. Cámara independiente de la partida y del mundo físico.
const Mapa := preload("res://juego3d/mundo/fortaleza.gd")
var mapa: Mapa
var visor := SubViewport.new()
var camara := Camera3D.new()
var angulo := 0.33
var cerca := false
var siguiendo := false
var foco := Vector3.ZERO
var distancia := 0.0
var altura := 0.0

func preparar(reino: String, etapa: int, figura: Array, color: String, detalle := false) -> void:
	cerca = detalle
	var lunar := reino=="gatos"
	visor.own_world_3d = true
	visor.size = Vector2i(size)
	visor.gui_disable_input = true
	visor.msaa_3d = Viewport.MSAA_2X if not OS.has_feature("mobile") else Viewport.MSAA_DISABLED
	add_child(visor)
	stretch = true
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	var cupula := MeshInstance3D.new()
	var esfera := SphereMesh.new()
	esfera.radius = 210
	esfera.height = 420
	cupula.mesh = esfera
	cupula.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	camara.add_child(cupula)
	var cielo := ShaderMaterial.new()
	cielo.shader = preload("res://juego3d/mundo/cielo_fortaleza.gdshader")
	cielo.set_shader_parameter("lunar",lunar)
	cupula.material_override = cielo
	e.background_color = Color("888cce" if lunar else "ffc995")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("b9baff" if lunar else "c0d6ff")
	e.ambient_light_energy = 0.47
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_depth_begin = 52
	e.fog_depth_end = 94
	e.fog_density = 0.96
	e.fog_light_color = e.background_color
	e.fog_sky_affect = 0.0
	camara.environment = e
	visor.add_child(camara)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-46,-36,0)
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 84
	sol.light_color = Color("f0d5ff" if lunar else "ffcd93")
	sol.light_energy = 0.63
	visor.add_child(sol)
	mapa = Mapa.new()
	visor.add_child(mapa)
	mapa.generar(reino,etapa,figura,color)
	encuadrar()


func encuadrar() -> void:
	var n := Mapa.ETAPAS.find(mapa.grado)
	var panoramica := size.x/size.y>2
	camara.fov = 48 if not panoramica else 40
	if cerca:
		camara.fov = 57 if n==2 else 49
		foco = Vector3(0,[1.45,4.1,6.1][n],-5)
		distancia = 19.2
		altura = 4.25
		angulo = 0.045
		camara.environment.fog_depth_begin = 20
		camara.environment.fog_depth_end = 74
	else:
		foco = Vector3(0,[1.0,2.7,4.3][n],-1)
		distancia = [35,40,44][n] * (1.13 if panoramica else 1.0)
		altura = [21,26,28][n] * (1.13 if panoramica else 1.0)
	_actualizar()


func _actualizar() -> void:
	camara.position = Vector3(sin(angulo)*distancia,altura,foco.z+cos(angulo)*distancia)
	camara.look_at(foco)


func _gui_input(event: InputEvent) -> void:
	if siguiendo:
		return
	var dx := 0.0
	if event is InputEventScreenDrag:
		dx = event.relative.x
	elif event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT:
		dx = event.relative.x
	if dx!=0:
		angulo -= dx*0.005
		if cerca:
			angulo = clampf(angulo,-0.165,0.165)
		_actualizar()
		accept_event()
