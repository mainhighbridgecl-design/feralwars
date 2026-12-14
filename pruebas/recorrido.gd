extends Node3D
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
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
	cam.fov = 55
	var puertas: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json")).puertas
	var carpeta := OS.get_environment("FOTOGRAMAS")
	var frames := maxi(1,int(OS.get_environment("DURACION")))
	var actor := Actor.instantiate()
	add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.poner_equipo({"casco":"legendario","armadura":"legendario","pantalones":"legendario","zapatos":"legendario","arma":"legendario"})
	var titulo := Label.new()
	titulo.add_theme_font_size_override("font_size",24)
	titulo.add_theme_constant_override("outline_size",7)
	titulo.position = Vector2(28,22)
	add_child(titulo)
	for i in puertas.size():
		var sala := preload("res://juego3d/astra/caverna.gd").new()
		add_child(sala)
		sala.construir(puertas[i],3)
		assert(sala.find_children("*","StaticBody3D",true,false).size()==5)
		assert(sala.find_children("*","MultiMeshInstance3D",true,false).size()==3)
		titulo.text = puertas[i].nombre
		actor.colocar(Vector3(0,0,0))
		for k in frames:
			var t := float(k)/frames
			cam.position = Vector3(-3.5+6*t,3.4-1.1*t,6.4-2.0*t)
			cam.look_at(Vector3(0,2.45,-6))
			if carpeta.is_empty():
				await get_tree().process_frame
			else:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(carpeta+"/%04d.png"%(i*frames+k))
		sala.free()
	get_tree().quit()
