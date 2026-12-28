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
	cam.fov = 43
	var puertas: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json")).puertas
	var carpeta := OS.get_environment("FOTOGRAMAS")
	var frames := 48
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
	var actor := Actor.instantiate()
	add_child(actor)
	# Banco de pruebas de impactos. La cámara encuadra al receptor.
	actor.hide()
	var lz := Lanzador.new()
	lz.jugador = actor
	add_child(lz)
	var titulo := Label.new()
	titulo.add_theme_font_size_override("font_size",26)
	titulo.add_theme_constant_override("outline_size",7)
	titulo.position = Vector2(26,18)
	add_child(titulo)
	var ids := ["esfinge__bola_de_fuego","esfinge__lanza_de_hielo","esfinge__chispa","labrador__garras_del_abismo","angora__rayo_sagrado","labrador__orbe_sombrio","gato_negro__golpe_de_suerte"]
	var sala := preload("res://juego3d/astra/caverna.gd").new()
	add_child(sala)
	sala.construir(puertas[2],2)
	for i in ids.size():
		var id: String = ids[i]
		var raza := id.get_slice("__",0)
		var progreso := Progresion.nueva(("perro_" if raza in ["mastin_tibetano","labrador"] else "gato_")+raza)
		actor.progreso = progreso
		lz.progreso = progreso
		progreso.rangos[id] = 1
		var h := progreso.habilidad(id)
		assert(not h.is_empty())
		titulo.text = h.nombre
		var mob := preload("res://juego3d/combate/monstruo3d.gd").new()
		sala.add_child(mob)
		mob.jugador = actor
		mob.mundo = sala
		mob.preparar(fichas["carnero_rayo"],Vector3.ZERO)
		mob.poner_calidad(0)
		mob._modelo.rotation.y = PI
		mob.set_process(false)
		actor.colocar(Vector3(0,0,-minf(4.4,h.mecanica.get("alcance",3)*0.85)))
		actor._angulo = 0
		actor.modelo.rotation.y = 0
		var visto := false
		for k in frames:
			cam.position = Vector3(4.35,2.32,-2.4+float(k)/frames)
			cam.look_at(Vector3(0,1.04,-0.4))
			if k==6:
				lz.ejecutar(actor,id,h.mecanica,false)
			mob._animar_vida(1.0/48.0)
			for fx in get_tree().get_nodes_in_group("chispas_astra"):
				if not visto:
					print(id," contacto ",k)
				visto = true
				assert(fx.elemento==h.get("elemento",""))
				if h.mecanica.get("critico",false):
					assert(fx.intenso)
			if carpeta.is_empty():
				await get_tree().process_frame
			else:
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(carpeta+"/%04d.png"%(i*frames+k))
		assert(visto and mob.vida<mob.vida_max)
		mob.free()
		await get_tree().create_timer(0.5).timeout
		assert(get_tree().get_node_count_in_group("chispas_astra")==0)
	# Las ráfagas no deben crecer sin límite ni alterar la tirada siguiente.
	const Impacto := preload("res://juego3d/astra/impacto.gd")
	for calidad in 4:
		seed(152)
		var referencia := randf()
		seed(152)
		for j in 12:
			Impacto.emitir(self,Vector3.ZERO,j%2==1,calidad,"fuego")
		assert(randf()==referencia)
		var activos := get_tree().get_nodes_in_group("chispas_astra")
		assert(activos.size()==[4,2,2,0][calidad])
		for fx in activos:
			if calidad==2:
				assert(fx.intenso and fx.onda==null)
			fx.free()
	print("OK 6 elementos, crítico y límites por calidad")
	get_tree().quit()
