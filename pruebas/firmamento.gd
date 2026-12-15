extends Node3D

const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const Ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd")

func _ready() -> void:
	var ruta := OS.get_environment("CAPTURA")
	var estado := preload("res://juego3d/escenas/principal3d.tscn").get_state()
	var ciclo := Ciclo.new()
	ciclo.sol = DirectionalLight3D.new()
	ciclo.ambiente = WorldEnvironment.new()
	for i in estado.get_node_count():
		if estado.get_node_name(i) not in [&"Sol",&"Ambiente"]:
			continue
		var nodo: Node = ciclo.sol if estado.get_node_name(i)==&"Sol" else ciclo.ambiente
		for j in estado.get_node_property_count(i):
			nodo.set(estado.get_node_property_name(i,j),estado.get_node_property_value(i,j))
		add_child(nodo)
	add_child(ciclo)
	ciclo.set_process(false)
	var cam := Camera3D.new()
	cam.fov = 49
	add_child(cam)
	ciclo._dia_base = 0
	ciclo._fase_base = 0.0
	for nivel in 4:
		ciclo.poner_calidad(nivel)
		assert(ciclo._material.get_shader_parameter("mostrar_nubes")== (nivel<3))
		assert(ciclo._material.get_shader_parameter("detalle")== (nivel<2))
	for i in 96:
		ciclo._fase_fija = i/96.0
		ciclo._actualizar()
		var s: Vector3 = ciclo._material.get_shader_parameter("hacia_sol")
		assert(s.is_normalized() and Engine.get_meta("noche")==(s.y<0))
		var luz: Vector2 = ciclo._material.get_shader_parameter("luz_lunar")
		assert(luz.is_normalized())
		if i==0 or i==48:
			assert(is_equal_approx(ciclo._material.get_shader_parameter("alba"),1.0 if i==0 else 0.0))
	for i in 4:
		ciclo._fase_fija = 0.0
		ciclo._dia_base = i*7
		ciclo._actualizar()
		var luz: Vector2 = ciclo._material.get_shader_parameter("luz_lunar")
		assert(luz.is_equal_approx(Vector2.UP.rotated(i*PI/2)))
	print("OK CIELO · 96 momentos, cuatro fases lunares y cuatro niveles de calidad")
	# Comprobar la animación entre dos actualizaciones del sol, incluso con hora fija.
	for fps in [30,60,120]:
		ciclo._avance_nubes = 0.0
		for i in fps:
			ciclo._process(1.0/fps)
			var avance: float = ciclo._material.get_shader_parameter("fase_viento")
			assert(is_equal_approx(avance,(i+1.0)/fps/250.0))
		ciclo.nubosidad = 1.0
		ciclo._process(1.0/fps)
		assert(is_equal_approx(ciclo._avance_nubes,1.0/250.0+1.0/(140.0*fps)))
		ciclo.nubosidad = 0.0
	ciclo._avance_nubes = 2.0-0.01/250.0
	ciclo._process(0.02)
	assert(is_equal_approx(ciclo._avance_nubes,0.01/250.0))
	print("OK VIENTO · avance continuo a 30, 60 y 120 FPS y cambio de clima")
	var clima := preload("res://juego3d/astra/clima.gd").new()
	clima.objetivo = cam
	clima.ciclo = ciclo
	add_child(clima)
	clima.forzar = "tormenta"
	for i in 36:
		clima._process(0.1)
		ciclo._actualizar()
		if clima.lluvia.emitting:
			assert(ciclo.nubosidad==1.0 and ciclo._env.fog_sun_scatter==0.0)
	assert(clima.lluvia.emitting)
	clima.forzar = "despejado"
	for i in 45:
		clima._process(0.1)
		assert(not clima.lluvia.emitting or ciclo.nubosidad==1.0)
	assert(ciclo.nubosidad==0.0 and not clima.lluvia.emitting)
	clima.free()
	print("OK TORMENTA · cobertura total mientras llueve y despeje al terminar")
	if ruta.is_empty():
		get_tree().quit()
		return
	var mundo := Mundo.new()
	add_child(mundo)
	mundo.set_process(false)
	var c := Vector2i(160,376)
	mundo.preparar(c)
	while not mundo._pendientes.is_empty():
		mundo._armar_trozo(mundo._pendientes.pop_front())
	ciclo.region("","","gatos")
	for i in 20:
		ciclo._actualizar()
	cam.position = Vector3(c.x+0.5,mundo.superficie(c)+2.1,c.y+0.5)
	cam.make_current()
	for toma in [["Alba",0.035,8,0.0],["Dia",0.19,8,0.0],["Ocaso",0.46,8,0.0],["Luna",0.59,6,0.0],["Llena",0.57,14,0.0],["Tormenta",0.14,18,1.0],["TemporalNoche",0.57,14,1.0],["TemporalOcaso",0.46,8,1.0],["TemporalMovil",0.14,18,1.0]]:
		ciclo.poner_calidad(3 if toma[0]=="TemporalMovil" else 0)
		ciclo._fase_fija = toma[1]
		ciclo._dia_base = toma[2]
		ciclo.nubosidad = toma[3]
		ciclo.neblina = 0.34 if ciclo.nubosidad==1.0 else 0.0
		ciclo._actualizar()
		ciclo._material.set_shader_parameter("fase_viento",0.05)
		var mira: Vector3 = ciclo._material.get_shader_parameter("hacia_sol")
		if mira.y<0:
			mira = -mira
		mira.y = 0.145
		cam.look_at(cam.position+mira.rotated(Vector3.UP,0.23))
		await RenderingServer.frame_post_draw
		var foto := get_viewport().get_texture().get_image()
		assert(foto.save_png(ruta.path_join("Cielo"+toma[0]+".png"))==OK)
	mundo.free()
	get_tree().quit()
