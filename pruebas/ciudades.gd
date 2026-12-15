extends Node3D
const Mundo := preload("res://juego3d/mundo/mundo_zonas.gd")
const Bases := preload("res://juego3d/red/bases.gd")
var mundo := Mundo.new()
var cam := Camera3D.new()
var camara := preload("res://juego3d/jugador/camara3d.gd").new()
var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
var hud := preload("res://juego/hud/hud.tscn").instantiate()
var av := preload("res://juego3d/astra/aventura.gd").new()

func _ready() -> void:
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("89cde1")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("c8d7ff")
	ambiente.environment.ambient_light_energy = 0.52
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-48,-34,0)
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 65
	sol.light_color = Color("ffdfa9")
	sol.light_energy = 1.0
	add_child(sol)
	add_child(cam)
	add_child(mundo)
	add_child(camara)
	camara.set_process(false)
	add_child(jugador)
	jugador.set_physics_process(false)
	jugador.mundo = mundo
	jugador.camara = camara
	camara.objetivo = jugador
	add_child(hud)
	var foto := preload("res://arte/personajes/gato_maine_coon/gato_maine_coon_frente_izq_quieto.png")
	jugador.progreso = Progresion.nueva("gato_maine_coon")
	hud.poner_progreso(jugador.progreso,foto,"Guerrero","gato_maine_coon")
	hud.hide()
	av.juego = self
	av.ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd").new()
	av.ciclo.hora_mundo = 12
	add_child(av)
	av.set_process(false)
	av.hide()
	cam.make_current()
	for bando in ["gatos","perros"]:
		var p := Bases.base(bando)
		mundo.preparar(mundo.celda_de(p))
		var ciudad := mundo.capital
		assert(ciudad.vecinos.size()==4 and ciudad.global_position==p)
		assert(ciudad.guardias.size()==2)
		var marcas := preload("res://juego/hud/mapa_dibujo.gd").marcas()
		assert(marcas.any(func(m): return m.tipo=="base" and m.nombre==ciudad.NOMBRES[bando]))
		assert(ciudad.entrada_libre(p)==p)
		assert(ciudad.entrada_libre(p+Vector3(10,0,6))==p)
		var entrenamiento := mundo.centro_celda(Bases.muneco(bando))
		assert(ciudad.entrada_libre(entrenamiento)==entrenamiento)
		var muneco := preload("res://juego3d/combate/muneco3d.tscn").instantiate()
		add_child(muneco)
		muneco.mundo = mundo
		muneco.colocar(Bases.muneco(bando))
		assert(muneco.global_position==entrenamiento)
		jugador.poner_raza("gato_maine_coon" if bando=="gatos" else "perro_rottweiler")
		jugador.colocar(p)
		av._sitios(Vector2(p.x,p.z))
		await get_tree().physics_frame
		var espacio := get_world_3d().direct_space_state
		for dir in [Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
			var salida := p+Vector3.UP*1.3
			if dir==Vector3.BACK:
				salida.x += 1.98
			if dir==Vector3.RIGHT:
				salida.z -= 1.4
			assert(espacio.intersect_ray(PhysicsRayQueryParameters3D.create(salida,salida+dir*13.2,1,[jugador.get_rid()])).is_empty())
		for i in 4:
			var pos := ciudad.vecinos[i].global_position
			pos.x -= signf(pos.x-p.x)*1.1
			jugador.colocar(pos)
			av._sitios(Vector2(pos.x,pos.z))
			assert(av.objetivo.get("pestana")==[4,6,7,1][i])
			av.interactuar.pressed.emit()
			assert(hud.panel_progreso._pestana==[4,6,7,1][i])
			hud.panel_progreso.cerrar_panel()
			await get_tree().process_frame
		jugador.colocar(p)
		av._sitios(Vector2(p.x,p.z))
		for i in range(-13,14):
			for j in range(-13,14):
				assert(mundo.superficie(mundo.celda_de(p)+Vector2i(i,j))==p.y)
		if OS.get_environment("CAPTURA")!="":
			for t in mundo._pendientes:
				mundo._armar_trozo(t)
			await _foto(bando,p+Vector3(12,25,-21),p+Vector3.UP*1.9,54)
			await _foto(bando+"-plaza",p+Vector3(1.05,2.3,-4.5),p+Vector3(0,2.65,8),65)
			var pos := p+Vector3(-4.7,0,-3.25)
			jugador.colocar(pos)
			jugador.modelo.rotation.y = PI+0.43
			av._sitios(Vector2(pos.x,pos.z))
			av.show()
			await _foto(bando+"-oficios",p+Vector3(-6.14,1.8,-0.75),p+Vector3(-5.2,1.4,-5.2),58)
			av.hide()
		muneco.free()
		print("OK ",bando," · plaza y cuatro servicios")
	av.ciclo.free()
	mundo._actualizar_capital(Vector2i(100,100))
	assert(mundo.capital==null)
	get_tree().quit()


func _foto(id: String, desde: Vector3, hacia: Vector3, fov: float) -> void:
	cam.fov = fov
	cam.position = desde
	cam.look_at(hacia)
	for k in 4:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("CAPTURA")+"/"+id+".png")
