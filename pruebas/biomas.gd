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
	for c in [Vector2i(253,478),Vector2i(2224,484),Vector2i(2278,415),Vector2i(160,376),Vector2i(2224,307),Vector2i(235,235),Vector2i(463,392),Vector2i(1195,-61),Vector2i(1216,8)]:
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
		var nombre := OS.get_environment("TOMA")+str(c.x)+"-"+str(c.y)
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
	var m := Mundo.new()
	add_child(m)
	m.set_process(false)
	var vistos := {}
	var claves := {}
	var cantidades := {}
	var grandes := 0
	var procesados := {}
	var matas := 0
	var detalles := {}
	for parte in m._partes:
		var r: Rect2i = parte.rect
		m._descargar_zonas_lejanas(m._trozo_de(r.get_center()))
		m._asegurar_zonas(r.grow(m.TROZO+3))
		for t in m._cubos_por_trozo:
			var rect := m._rect_trozo(t)
			if procesados.has(t) or not r.intersects(rect) or not m._trozo_valido(t):
				continue
			procesados[t] = true
			var cubos := m._juntar(m._cubos_por_trozo,t)
			var losas := m._juntar(m._losas_por_trozo,t)
			var pasto := {}
			var grupos := m._distribucion.grupos(rect,cubos,losas,m,pasto)
			assert(grupos==m._distribucion.grupos(rect,cubos,losas,m))
			assert(grupos.size()<=8)
			var padre := Node3D.new()
			var lote := m.Decorado.new()
			lote.sembrar(pasto,grupos,m)
			var ubicaciones := {}
			for pieza in lote._hierbas+lote._lotes[0]:
				var punto: Vector3 = pieza[0].origin
				var baldosa := Vector2i(floori(punto.x/3.0),floori(punto.z/3.0))
				assert(pasto.has(baldosa) and not m._distribucion.reservas.has(baldosa))
				ubicaciones[baldosa] = true
				detalles[pieza[1].to_html(false)] = true
			for baldosa in ubicaciones:
				var c: Vector2i = baldosa*3+Vector2i.ONE
				assert(rect.has_point(c) and m.zonas[m.zona_en(c)].bando!="arena")
				# Las Islas Suspendidas flotan sobre el mar: superficie() mide la columna que nace en el suelo.
				assert((m.superficie(c)==pasto[baldosa] or m.zonas[m.zona_en(c)].id=="c_islas") and m.clase_en(c)==0)
			matas += ubicaciones.size()
			m.Distribucion.colocar(lote,padre,grupos)
			lote.free()
			var cuerpos := 0
			for item in grupos:
				var pos: Vector3 = item[1]
				var c := m.celda_de(pos)
				var z: Dictionary = m.zonas[m.zona_en(c)]
				assert(z.bando!="arena" and rect.has_point(c))
				assert(not claves.has(pos))
				claves[pos] = true
				var celda := Vector2i(floori(pos.x/3),floori(pos.z/3))
				assert(not m._distribucion.reservas.has(celda))
				assert((m.superficie(c)==pos.y or z.id=="c_islas") and m.clase_en(c)==0)
				if item[0]==5:
					assert(z.id in ["c_sombra","c_ruinas","c_crater"])
				if item[0]==4:
					assert(z.id in ["montana","p_picos","c_glaciar","c_tormenta","c_volcan","c_espinazo"])
				for punto in m.Distribucion.CLAROS:
					assert(c.distance_to(punto)>=6 and (not item[4] or c.distance_to(punto)>=33))
				if item[4]:
					cuerpos += 1
					assert(item[0] in [1,2,3,4,5] and item[2]>=0.91)
					grandes += 1
				vistos[item[0]] = vistos.get(item[0],0)+1
				cantidades[z.id] = cantidades.get(z.id,0)+1
			assert(padre.get_child_count()==cuerpos)
			padre.free()
	for color in ["684133","ca4940","c28344","ffdb60"]:
		assert(detalles.has(color))
	_verificar_viento(m)
	print("OK VEGETACION ",matas," grupos sobre pasto")
	print(vistos," ",cantidades)
	assert(vistos.size()==12 and grandes>0)
	print("OK BIOMAS ",claves.size()," modelos colocados, ",grandes," rocas sólidas")

func _verificar_viento(m: Node3D) -> void:
	var lote := Mundo.Decorado.new()
	var padre := Node3D.new()
	m.add_child(padre)
	for especie in [1,2,3,3]:
		lote.plantar(Vector3(especie*8,0,0),"bosque",true,6,false,especie)
		assert(lote._petalos.is_empty() if especie!=3 else not lote._petalos.is_empty())
	assert(lote._lotes[0].size()==4 and lote._copas.size()>4)
	lote.terminar(padre)
	lote.poner_calidad(3)
	assert(lote._cerca.multimesh.visible_instance_count==4)
	lote.poner_calidad(0)
	assert(lote._cerca.multimesh.visible_instance_count==16)
	assert(lote.find_children("*","CollisionObject3D",true,false).is_empty())
	padre.free()
