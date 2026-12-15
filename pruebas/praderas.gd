extends Node3D

const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const Ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd")

func _ready() -> void:
	var ruta := OS.get_environment("CAPTURA")
	if ruta.is_empty():
		await _verificar()
		get_tree().quit()
		return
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
	var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
	add_child(jugador)
	jugador.set_physics_process(false)
	var hombro := preload("res://juego3d/jugador/camara3d.gd").new()
	add_child(hombro)
	hombro.objetivo = jugador
	hombro.set_process(false)
	hombro.poner_vista(hombro.VISTA_DETRAS,false)
	for c in [Vector2i(253,478),Vector2i(2224,484),Vector2i(135,430),Vector2i(232,424),Vector2i(2203,367),Vector2i(2306,372),Vector2i(2152,457),Vector2i(341,453)]:
		var mundo := Mundo.new()
		add_child(mundo)
		mundo.preparar(c)
		mundo.set_process(false)
		while not mundo._pendientes.is_empty():
			mundo._armar_trozo(mundo._pendientes.pop_front())
		ciclo._fase_fija = 0.19 if c.x < 1000 else 0.36
		ciclo.region("","",mundo.zonas[mundo.zona_en(c)].bando)
		for i in 30:
			ciclo._actualizar()
		var centro := Vector3(c.x+0.5,mundo.superficie(c)+1.8,c.y+0.5)
		var nombre := OS.get_environment("TOMA")+str(c.x)
		jugador.mundo = mundo
		jugador.poner_raza("gato_maine_coon" if c.x<1000 else "perro_rottweiler")
		jugador.colocar(centro-Vector3.UP*1.8)
		cam.make_current()
		jugador.modelo.rotation.y = PI
		await _foto(ruta,nombre,cam,centro+Vector3(9,21,26),centro)
		await _foto(ruta,nombre+"Campo",cam,centro+Vector3(4,7,11),centro+Vector3(-2,0,-6))
		await get_tree().physics_frame
		hombro.make_current()
		for k in 1:
			hombro.mirar_giro = k*2.1
			hombro.mirar_incl = -14.0
			jugador.modelo.rotation.y = hombro.mirar_giro+PI
			hombro._seguir_detras(1.0)
			await RenderingServer.frame_post_draw
			var ruta_foto := ruta.path_join(nombre+"Vista"+str(k)+".png")
			get_viewport().get_texture().get_image().save_png(ruta_foto)
		mundo.free()
	hombro.free()
	jugador.free()
	cam.free()
	ciclo.ambiente.free()
	ciclo.sol.free()
	ciclo.free()
	get_tree().quit()

func _foto(ruta: String, nombre: String, cam: Camera3D, desde: Vector3, centro: Vector3) -> void:
	cam.position = desde
	cam.look_at(centro)
	await RenderingServer.frame_post_draw
	assert(get_viewport().get_texture().get_image().save_png(ruta.path_join(nombre+".png"))==OK)

func _verificar() -> void:
	var mundo := Mundo.new()
	add_child(mundo)
	mundo.set_process(false)
	var cantidades := {"gatos":[0,0,0],"perros":[0,0,0]}
	var grandes := 0
	var todos := {}
	for parte in mundo._partes:
		if not mundo._praderas.has(parte.archivo):
			continue
		var plano: Dictionary = mundo._praderas[parte.archivo]
		var texto := FileAccess.get_file_as_string(mundo._carpeta.path_join(parte.archivo))
		assert(texto.replace("\r\n","\n").sha256_text()==plano.sha)
		var tb := mundo._leer_zona(parte)
		assert(tb.arboles.size()*5==plano.plantas.size())
		for i in range(0,plano.plantas.size(),5):
			var centro := Vector2i(plano.plantas[i],plano.plantas[i+1])
			var a: Dictionary = tb.arboles[centro]
			assert(a.especie==plano.plantas[i+3] and a.alto==plano.plantas[i+4])
			var zona: Dictionary = mundo.zonas[mundo.zona_en(centro)]
			cantidades[zona.bando][a.especie-1] += 1
			if a.alto>=10:
				grandes += 1
			var radio: float = 3.12+0.44*(a.alto-6)
			for dx in range(-18,19,3):
				for dz in range(-18,19,3):
					var otro := centro+Vector2i(dx,dz)
					if todos.has(otro):
						var margen := 0 if todos[otro].especie==a.especie else 6
						assert(centro.distance_to(otro)>=radio+todos[otro].radio+margen-0.001)
			todos[centro] = {"especie":a.especie,"radio":radio}
	for lista in cantidades.values():
		assert(lista.min()>0)
	print("Bosques ",cantidades," · grandes ",grandes)
	for centro in [Vector2i(253,478),Vector2i(2224,484)]:
		mundo.preparar(centro)
		while not mundo._pendientes.is_empty():
			mundo._armar_trozo(mundo._pendientes.pop_front())
		var suelo := mundo.superficie(centro)
		assert(suelo==15)
		for x in range(-21,22):
			for z in range(-21,22):
				var c: Vector2i = centro+Vector2i(x,z)
				assert(mundo.superficie(c)==suelo and mundo.clase_en(c)==0)
				assert(not mundo._columnas.has(Vector3i(c.x,c.y,1)))
		await get_tree().physics_frame
		var espacio := get_world_3d().direct_space_state
		for i in range(-21,22,3):
			for eje in [Vector3.RIGHT,Vector3.BACK]:
				var mitad: Vector3 = mundo.centro_celda(centro)+Vector3.UP+i*eje.cross(Vector3.UP)
				var rayo := PhysicsRayQueryParameters3D.create(mitad-eje*21,mitad+eje*21,1)
				assert(espacio.intersect_ray(rayo).is_empty())
				var abajo := PhysicsRayQueryParameters3D.create(mitad,mitad-Vector3.UP*2,1)
				var impacto := espacio.intersect_ray(abajo)
				assert(not impacto.is_empty() and is_equal_approx(impacto.position.y,suelo))
		print("OK pradera libre ",centro)
	print("PRADERAS OK")
