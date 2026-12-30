extends Node3D

const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const Ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd")
const Accesos := preload("res://juego3d/mundo/accesos_astrava.gd")
var mundo: Node3D
var jugador
var camara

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
	jugador = preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
	add_child(jugador)
	jugador.set_physics_process(false)
	var hombro := preload("res://juego3d/jugador/camara3d.gd").new()
	add_child(hombro)
	hombro.objetivo = jugador
	hombro.set_process(false)
	hombro.poner_vista(hombro.VISTA_DETRAS,false)
	camara = hombro
	jugador.camara = hombro
	jugador.poner_raza("gato_maine_coon")
	var av := preload("res://juego3d/astra/aventura.gd").new()
	av.juego = self
	av.ciclo = ciclo
	add_child(av)
	av.set_process(false)
	hombro.set_process(false)
	var filtro := OS.get_environment("ENTRADAS").split(",",false)
	var indice := 0
	for p in av.datos.puertas:
		indice += 1
		var id := str(p.estilo)
		if not filtro.is_empty() and not filtro.has(id):
			continue
		mundo = Mundo.new()
		add_child(mundo)
		mundo.set_process(false)
		var centro := Accesos.centro(p)
		var c := Vector2i(int(p.x),int(p.z))
		mundo.preparar(c+Vector2i(0,8))
		while not mundo._pendientes.is_empty():
			mundo._armar_trozo(mundo._pendientes.pop_front())
		jugador.mundo = mundo
		mundo.objetivo = jugador
		var pos := centro+Vector3(0,0,8)
		jugador.colocar(pos)
		jugador.modelo.rotation.y = PI
		ciclo.direccion_solar_actualizada.connect(mundo.actualizar_sol_del_agua)
		ciclo._fase_fija = .22
		ciclo.region("","","neutral")
		for j in 20:
			ciclo._actualizar()
		await get_tree().physics_frame
		var modelos := mundo.find_children("Entrada_"+id,"Node3D",true,false)
		assert(modelos.size()==1,id)
		var edificio := modelos[0] as Node3D
		assert(edificio.global_position.is_equal_approx(centro),id)
		assert(edificio.has_node("Umbral") and edificio.has_node("Fachada"),id)
		for z in range(0,13):
			var celda := c+Vector2i(0,z)
			assert(not mundo.es_agua_o_lava(celda) and mundo.superficie(celda)==p.y,id)
		for local in [Vector3(0,0,-2),Vector3(0,6,4),Vector3(0,0,10),Vector3(5,0,4)]:
			jugador.colocar(centro+local)
			av._sitios(Vector2(jugador.position.x,jugador.position.z))
			assert(not av.interactuar.visible,id)
		jugador.colocar(pos)
		av._sitios(Vector2(pos.x,pos.z))
		assert(av.interactuar.visible and av.objetivo.i==indice and av.objetivo.p.nombre==p.nombre,id)
		var punto := av.puntos["mazmorra"+str(indice-1)] as Node3D
		assert(punto.global_position.is_equal_approx(centro),id)
		assert(not punto.get_node("Leyenda").visible,id)
		var espacio := get_world_3d().direct_space_state
		var rayo := PhysicsRayQueryParameters3D.create(pos+Vector3.UP*1.4,centro+Vector3(0,1.4,.14))
		rayo.exclude = [jugador.get_rid()]
		assert(espacio.intersect_ray(rayo).is_empty(),id)
		if ruta.is_empty():
			# Cruzar el límite de interacción con la locomoción y el cuerpo del jugador.
			hombro.mirar_giro = 0
			hombro.mirar_incl = -5
			jugador.colocar(centro+Vector3(0,0,12))
			hombro._seguir_detras(1.)
			jugador.entrada = Vector2.UP
			jugador.set_physics_process(true)
			var activo := false
			for k in 212:
				await get_tree().physics_frame
				var local: Vector3 = jugador.global_position-centro
				assert(absf(local.y)<.16 and absf(local.x)<.12,id)
				if k%10==0:
					av._sitios(Vector2(jugador.position.x,jugador.position.z))
					assert(av.interactuar.visible == (local.z<=9.),id)
					assert(punto.get_node("Leyenda").visible != av.interactuar.visible,id)
					activo = activo or av.interactuar.visible
					hombro._seguir_detras(.16)
			jugador.entrada = Vector2.ZERO
			jugador.set_physics_process(false)
			assert(activo and jugador.is_on_floor() and jugador.global_position.distance_to(centro)<2.1,id)
			print("Marcha ",id,"  ",jugador.global_position-centro)
		print("OK ",id,"  ",centro,"  ",av.interactuar.text)
		if not ruta.is_empty():
			jugador.colocar(pos+Vector3.LEFT*1.8)
			hombro.make_current()
			hombro.mirar_giro = 0
			hombro.mirar_incl = -1.
			hombro._seguir_detras(1.)
			await _foto(ruta,id+"_juego")
			av.capa.hide()
			punto.hide()
			cam.make_current()
			cam.fov=52.
			cam.position=centro+Vector3(5.2,4.5,16.)
			cam.look_at(centro+Vector3(0,3.65,-1))
			await _foto(ruta,id+"_cerca")
			cam.position=centro+Vector3(-5,9,15.25)
			cam.look_at(centro+Vector3(0,5.,-1))
			await _foto(ruta,id+"_general")
			av.capa.show()
		jugador.colocar(centro+Vector3(0,7,2))
		av._usar()
		assert(av.objetivo.is_empty() and not av.interactuar.visible,id)
		for nodo in av.puntos.values():
			nodo.free()
		av.puntos.clear()
		mundo.free()
	av.free()
	print("Accesos de Astrava verificados")
	get_tree().quit()

func _foto(ruta: String,id: String) -> void:
	await RenderingServer.frame_post_draw
	var foto := get_viewport().get_texture().get_image()
	var error := foto.save_png(ruta.path_join(id+".png"))
	assert(error==OK)
