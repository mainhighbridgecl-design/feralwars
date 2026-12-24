extends Node3D
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const Sala := preload("res://juego3d/astra/caverna.gd")
var cam := Camera3D.new()

func _ready():
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("14203a")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("ced6f0")
	ambiente.environment.ambient_light_energy = 0.35
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-54,-32,0)
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.directional_shadow_blend_splits = true
	sol.directional_shadow_split_1 = 0.1
	sol.directional_shadow_max_distance = 40
	sol.light_color = Color("ffdfba")
	sol.light_energy = 0.65
	add_child(sol)
	add_child(cam)
	cam.fov = 64
	var puertas: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json")).puertas
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
	cam.position = Vector3(1,11,10.5)
	cam.look_at(Vector3(0,0.6,0))
	var sala := Sala.new()
	add_child(sala)
	sala.construir(puertas[1],2)
	var objetivo := Blanco.new()
	sala.add_child(objetivo)
	var grupo := Node3D.new()
	sala.add_child(grupo)
	seed(482)
	var nivel := int(OS.get_environment("NIVEL_ASALTO")) if OS.has_environment("NIVEL_ASALTO") else 1
	Monstruo.calidad_actual = nivel
	sol.shadow_enabled = nivel<2
	for i in 24:
		var m := Monstruo.new()
		grupo.add_child(m)
		m.set_process(false)
		m.mundo = sala
		m.jugador = objetivo
		m.esperando_red = true
		var punto := Vector3((i%6-2.5)*2.4,0,(floori(i/6.0)-1.5)*2.7)
		m.preparar(fichas[["erizo","cuervo","rata_granero"][i%3]],punto)
		m._fase = i*0.4
	var todos := grupo.get_children()
	objetivo.position = todos[8].position
	for vuelta in 4:
		var tiempos := []
		var pico := 0
		var previos := objetivo.golpes
		for m in todos:
			m._atacar()
		for k in 30:
			var inicio := Time.get_ticks_usec()
			for m in todos:
				m._process(1.0/60.0)
				if k<14:
					assert(m._aviso.visible and m._golpe_pendiente)
			pico = maxi(pico,todos.filter(func(m): return m._luz_telegr!=null).size())
			if k<14:
				assert(objetivo.golpes==previos)
			await get_tree().process_frame
			if k<26:
				tiempos.append(Time.get_ticks_usec()-inicio)
			if k==10 and vuelta==0 and OS.get_environment("CAPTURA")!="":
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(OS.get_environment("CAPTURA"))
		tiempos.sort()
		for m in todos:
			assert(not m._aviso.visible and not m._golpe_pendiente and not m._luz_telegr)
		assert(objetivo.golpes==previos+1 and pico==(24 if nivel<2 else 0))
		print("Asalto [vuelta, luces, mediana us, p95 us, golpes] ",[vuelta,pico,tiempos[13],tiempos[24],objetivo.golpes-previos])
	# Cambiar de perfil durante la carga debe preservar el aviso y un solo contacto.
	for m in todos:
		m.poner_calidad(1)
		m._atacar()
		m._actualizar_telegr(0.12)
		assert(m._luz_telegr)
	var golpes := objetivo.golpes
	for m in todos:
		m.poner_calidad(2)
		assert(not m._luz_telegr and m._aviso.visible and m._golpe_pendiente)
		m._actualizar_telegr(0.12)
	assert(objetivo.golpes==golpes)
	for m in todos:
		m._actualizar_telegr(0.02)
		m._actualizar_telegr(0.3)
		assert(not m._aviso.visible)
	assert(objetivo.golpes==golpes+1)
	print("OK asalto")
	get_tree().quit()

class Blanco extends Node3D:
	var golpes := 0
	func recibir_danio(_cantidad: int, _origen: Node) -> void:
		golpes += 1
