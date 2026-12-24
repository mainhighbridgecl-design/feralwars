extends Node3D
## --fixed-fps 60. Una vuelta de calentamiento y tres medidas. Cada monstruo
## espera a la red y se actualiza manualmente una vez por cuadro.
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
	sol.directional_shadow_max_distance = 22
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
	var tiempos := []
	for i in 84:
		var instancia := Sala.new()
		add_child(instancia)
		var inicio := Time.get_ticks_usec()
		instancia.construir(puertas[i%7],1+i%3)
		if i>=21:
			tiempos.append(Time.get_ticks_usec()-inicio)
		instancia.free()
	tiempos.sort()
	print("Sala mediana us ",tiempos[31])
	var sala := Sala.new()
	add_child(sala)
	sala.construir(puertas[1],2)
	for pasada in 4:
		seed(123)
		Monstruo.calidad_actual = 3
		var grupo := Node3D.new()
		sala.add_child(grupo)
		var mem := OS.get_static_memory_usage()
		var inicio := Time.get_ticks_usec()
		for i in 36:
			var m := Monstruo.new()
			grupo.add_child(m)
			m.mundo = sala
			m.esperando_red = true
			m.set_process(false)
			m.preparar(fichas[["erizo","cuervo","rata_granero"][i%3]],Vector3((i%6-2.5)*2.25,0,(floori(i/6.0)-2.5)*2.25))
		print("Grupo us y bytes al crear ",[Time.get_ticks_usec()-inicio,OS.get_static_memory_usage()-mem])
		for m in grupo.get_children():
			assert(m._pivote.get_child_count()==1)
			assert(m._modelo.get_meta("es_bajo"))
		assert(grupo.get_child(0)._escena_modelo==grupo.get_child(3)._escena_modelo)
		assert(grupo.get_child(0)._modelo!=grupo.get_child(3)._modelo)
		await get_tree().process_frame
		var costos := []
		for k in 30:
			inicio = Time.get_ticks_usec()
			for m in grupo.get_children():
				m._process(1.0/60.0)
			costos.append(Time.get_ticks_usec()-inicio)
			await get_tree().process_frame
		costos.sort()
		print("Actualización visual en espera us ",costos[15])
		if pasada==1 and OS.get_environment("CAPTURA")!="":
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(OS.get_environment("CAPTURA"))
		var primero = grupo.get_child(0)
		assert(primero._modelo.get_meta("es_bajo"))
		primero.poner_calidad(0)
		assert(not primero._modelo.get_meta("es_bajo"))
		primero.poner_calidad(3)
		assert(primero._modelo.get_meta("es_bajo"))
		grupo.free()
		await get_tree().process_frame
	print("OK multitud")
	get_tree().quit()
