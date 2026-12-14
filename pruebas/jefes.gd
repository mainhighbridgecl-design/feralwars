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
	var frames := 54
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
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
		var d: Dictionary = fichas[puertas[i].salas[2]].duplicate()
		d.rango = "jefe"
		d.agresivo = true
		titulo.text = d.nombre
		var jefe := preload("res://juego3d/combate/monstruo3d.gd").new()
		sala.add_child(jefe)
		jefe.mundo = sala
		jefe.jugador = actor
		jefe.preparar(d,Vector3.ZERO)
		jefe.poner_calidad(0)
		jefe.set_process(false)
		var radio: float = d.alcance*1.25
		var distancia := maxf(radio,3.35 if d.get("modelo","")=="buho" else 2.6)
		actor.colocar(Vector3(0,0,d.alcance*0.98))
		actor.vida = 100000
		actor._angulo = PI
		actor.modelo.rotation.y = PI
		jefe._angulo = 0
		jefe._modelo.rotation.y = 0
		jefe._enfriamiento = 0.2
		for k in frames:
			var t := float(k)/frames
			cam.position = Vector3(-1.72+0.32*t,1.12,1.08)*distancia
			cam.look_at(Vector3(0,distancia*(0.48 if d.get("modelo","")=="buho" else 0.31),0))
			jefe._process(1.0/48.0)
			if k==21:
				assert(jefe._aviso.visible and is_equal_approx(jefe._aviso.radio,radio))
				assert(actor.vida==100000)
			if carpeta.is_empty():
				await get_tree().process_frame
			else:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(carpeta+"/%04d.png"%(i*frames+k))
		assert(actor.vida<100000 and not jefe._aviso.visible)
		var vida: float = actor.vida
		jefe._atacar()
		actor.colocar(Vector3(0,0,radio+0.1))
		jefe._actualizar_telegr(0.5)
		assert(actor.vida==vida)
		jefe._terminar_telegr()
		assert(not jefe._aviso.visible)
		jefe.free()
		for indice in 2:
			var mob := preload("res://juego3d/combate/monstruo3d.gd").new()
			sala.add_child(mob)
			mob.mundo = sala
			mob.jugador = actor
			mob.preparar(fichas[puertas[i].salas[indice]],Vector3.ZERO)
			mob.poner_calidad(3)
			mob._atacar()
			mob._actualizar_telegr(0.12)
			assert(mob._aviso.visible and mob._aviso.fragmentos==null)
			mob.aplicar_red({"gen":3,"local_ai":false,"x":0,"z":0,"hp":mob.vida})
			assert(not mob._aviso.visible and not mob._golpe_pendiente)
			mob.poner_calidad(0)
			mob.free()
		sala.free()
	print("OK 7 jefes, alcance, impacto, esquiva y 14 monstruos en calidad baja con cambio a réplica")
	get_tree().quit()
