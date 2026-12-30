extends Node3D

const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const Ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd")

func _ready() -> void:
	var ruta := OS.get_environment("CAPTURA")
	if ruta.is_empty():
		_verificar()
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
	var datos: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json"))
	for c in [Vector2i(166,555),Vector2i(2227,516),Vector2i(202,496),Vector2i(2278,466),Vector2i(1174,274),Vector2i(964,40)]:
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
		var ciudad: bool = c.y in [496,466]
		var puerta: bool = c.y in [274,40]
		var nombre := OS.get_environment("TOMA")+str(c.x)
		jugador.mundo = mundo
		jugador.poner_raza("gato_maine_coon" if c.x<1000 else "perro_rottweiler")
		jugador.colocar(centro-Vector3.UP*1.8)
		jugador.hide()
		cam.make_current()
		cam.fov = 49
		if puerta:
			for p in datos.puertas:
				if p.x==c.x:
					var arco := Mundo.Paisaje.new()
					arco.sitio("mazmorra",p.color)
					arco.position = centro-Vector3.UP*1.8
					arco.terminar(mundo)
		await _foto(ruta,nombre,cam,centro+(Vector3(6,15,25) if ciudad else Vector3(7,9,13)),centro)
		jugador.show()
		jugador.modelo.rotation.y = 0.32
		if ciudad:
			await _foto(ruta,nombre+"Plaza",cam,centro+Vector3(0.4,1.17,-6.5),centro+Vector3(0,0.75,5))
			await _foto(ruta,nombre+"Aerea",cam,centro+Vector3(9,22,-20),centro)
		await get_tree().physics_frame
		hombro.make_current()
		for k in 3:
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
	var fondo := preload("res://juego3d/escenas/fondo_entrada.gd").new()
	add_child(fondo)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ruta.path_join(OS.get_environment("TOMA")+"Entrada.png"))
	get_tree().quit()

func _foto(ruta: String, nombre: String, cam: Camera3D, desde: Vector3, centro: Vector3) -> void:
	cam.position = desde
	cam.look_at(centro)
	await RenderingServer.frame_post_draw
	assert(get_viewport().get_texture().get_image().save_png(ruta.path_join(nombre+".png"))==OK)

# En sectores cubiertos por losas puede no quedar ninguna cara expuesta
# del terreno de cubos. Comprobar el cuerpo efectivo de uno u otro suelo.
func _hay_suelo(trozo: Node) -> bool:
	for cuerpo in trozo.get_children():
		if cuerpo is StaticBody3D and cuerpo.collision_layer != 0:
			for forma in cuerpo.get_children():
				if forma is CollisionShape3D and not forma.disabled and forma.shape is ConcavePolygonShape3D:
					if not forma.shape.get_faces().is_empty():
						return true
	return false

func _verificar() -> void:
	var mundo := Mundo.new()
	add_child(mundo)
	mundo.set_process(false)
	var vistos := {}
	var total := 0
	for parte in mundo._partes:
		var tablas := mundo._leer_zona(parte)
		if tablas.ocupado.is_empty():
			assert(parte.id.begins_with("c_") and tablas.losas.is_empty())
			continue
		total += tablas.arboles.size()
		for centro in tablas.arboles:
			assert(tablas.ocupado.has(Vector4i(centro.x,tablas.arboles[centro].y,centro.y,1)))
		var celda: Vector2i = parte.rect.get_center()
		var t := mundo._trozo_de(celda)
		if not tablas.cubos.has(t):
			t = tablas.cubos.keys()[0]
		mundo._juntar_zona(parte,tablas)
		mundo._armar_trozo(t)
		var trozo: Node = mundo._trozos[t]
		assert(_hay_suelo(trozo),str(parte.id))
		vistos[mundo.zona_en(celda)] = true
		trozo.free()
		mundo._trozos.erase(t)
		mundo._descargar_zonas_lejanas(Vector2i(-999,-999))
		assert(mundo._arboles.is_empty())
	var plantados := 0
	for plano in mundo._praderas.values():
		plantados += plano.plantas.size()/5
	# Recuento del mapa V44 sin las portadas de Astrava (35aae48).
	assert(vistos.size()==mundo.zonas.size() and plantados>0 and total==7437+plantados)
	print("OK %d zonas, %d partes, %d árboles" % [vistos.size(),mundo._partes.size(),total])
