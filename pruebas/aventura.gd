extends Node
const Entrada := preload("res://juego3d/escenas/entrada.gd")
var mundo := Node.new()
var lanzador := Lanzador.new()
var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
var camara := preload("res://juego3d/jugador/camara3d.gd").new()
var hud := preload("res://juego/hud/hud.tscn").instantiate()

func _ready() -> void:
	add_child(hud)
	add_child(jugador)
	add_child(camara)
	jugador.camara = camara
	camara.objetivo = jugador
	add_child(mundo)
	jugador.progreso = Progresion.nueva("gato_maine_coon")
	lanzador.jugador = jugador
	lanzador.progreso = jugador.progreso
	jugador.lanzador = lanzador
	add_child(lanzador)
	hud.habilidad.connect(lanzador.lanzar_slot)
	hud.ataque.connect(jugador.atacar)
	var entrada := Entrada.new()
	entrada.raza = "gato_maine_coon"
	entrada._negrita = FontVariation.new()
	entrada._negrita.base_font = ThemeDB.fallback_font
	entrada._inspeccionar()
	assert(entrada.find_children("*","SubViewport",true,false).size() == 1)
	entrada.free()
	var mons := preload("res://juego3d/combate/monstruos.gd").new()
	add_child(mons)
	mons.set_process(false)
	var av := preload("res://juego3d/astra/aventura.gd").new()
	av.juego = self
	av.monstruos = mons
	add_child(av)
	av.set_process(false)
	av.clima = preload("res://juego3d/astra/clima.gd").new()
	var puntos_base: int = mons._puntos.size()
	assert(puntos_base>0)
	av._eventos([true,true,true,true,true,true,true])
	assert(mons._puntos.size()==puntos_base+av.datos.sucesos.size() and not av.clima.frentes.is_empty())
	av._eventos([false,false,false,false,false,false,false])
	assert(av.clima.frentes.is_empty())
	av.clima.free()
	av._refrescar_mapa()
	av.filtro = 1
	assert(av.filtradas().size() == 7)
	for i in av.datos.puertas.size():
		for sala in range(1,4):
			av._ver_sala({"puerta":i+1,"sala":sala,"gen":sala,"cx":-1024})
			var m = av.panel.enemigo
			assert(m.is_in_group("objetivo_combate") and m.jugador==jugador)
			assert(av.panel.sala==sala and not jugador.control_externo and lanzador.mundo==av.panel)
			assert(m.datos.id==av.datos.puertas[i].salas[sala-1])
			if i==0 and sala==1:
				var inicio: Vector3 = jugador.global_position
				var origen: Vector3 = m.global_position
				jugador.entrada = Vector2.RIGHT
				for frame in 14:
					await get_tree().physics_frame
				jugador.entrada = Vector2.ZERO
				assert(jugador.is_on_floor() and jugador.global_position.distance_to(inicio)>0.3)
				assert(m.global_position.distance_to(origen)>0.1)
				jugador.colocar(m.global_position+Vector3(0,0,1.2))
				await get_tree().physics_frame
				await get_tree().physics_frame
				assert(jugador.elegir_objetivo()==m)
				var vida: float=m.vida
				hud.ataque.emit()
				jugador._avanzar_ataque(1.5)
				assert(m.vida<vida)
				var h: Dictionary=jugador.progreso.arbol().ramas[0].habilidades[0]
				jugador.progreso.activas[0]=h.id
				jugador.progreso.rangos[h.id]=1
				lanzador.mana=lanzador.mana_max()
				hud.habilidad.emit(0)
				assert(lanzador.enfriamientos.has(h.id))
				print("Movimiento, persecución, ataque y habilidad ",h.id," OK")
		av._cerrar()
		assert(not jugador.control_externo and lanzador.mundo==mundo and not jugador.has_meta("regreso_caverna"))
	# Reproduce el cambio de sala y una instantánea antigua recibida tarde.
	Red.en_mundo = true
	av._pendiente = true
	Red.partida_id = "prueba"
	av.sesion = Red.partida_id
	var muestra := {"expedicion":101,"version":2,"puerta":1,"sala":1,"gen":101,"cx":-1088,"x":-1088,"z":-1027,"local_ai":true,"hp":3970}
	av._recibir(muestra)
	assert(av.panel.enemigo.impacto_sala.is_valid())
	Red.en_mundo = false
	Red.desconectado.emit()
	assert(av.panel==null and av._reserva==101 and lanzador.mundo==mundo)
	# Verificar la solicitud real de la interfaz con un socket local efímero.
	var servidor := TCPServer.new()
	var err := servidor.listen(0,"127.0.0.1")
	assert(err==OK)
	Red._ws = WebSocketPeer.new()
	err = Red._ws.connect_to_url("ws://127.0.0.1:%d" % servidor.get_local_port())
	assert(err==OK)
	var receptor := WebSocketPeer.new()
	for cuadro in 90:
		if servidor.is_connection_available():
			err = receptor.accept_stream(servidor.take_connection())
			assert(err==OK)
		receptor.poll()
		if Red._ws.get_ready_state()==WebSocketPeer.STATE_OPEN and receptor.get_ready_state()==WebSocketPeer.STATE_OPEN:
			break
		await get_tree().process_frame
	assert(Red._ws.get_ready_state()==WebSocketPeer.STATE_OPEN)
	Red.en_mundo = true
	Red.reconectado.emit()
	var pedidos := []
	for cuadro in 90:
		receptor.poll()
		while receptor.get_available_packet_count():
			var sobre = JSON.parse_string(receptor.get_packet().get_string_from_utf8())
			var mensaje = JSON.parse_string(Marshalls.base64_to_utf8(sobre.match_data_send.data))
			if mensaje.op=="reanudar":
				pedidos.append(int(mensaje.expedicion))
		if not pedidos.is_empty():
			break
		await get_tree().process_frame
	assert(pedidos==[101] and av._pendiente)
	var siguiente := muestra.duplicate()
	siguiente.sala = 2
	siguiente.gen = 102
	siguiente.local_ai = false
	av._recibir(siguiente)
	av._recibir(muestra)
	assert(av.panel.sala==2 and av.panel.enemigo.replica)
	assert(not av._retomando and not av._pendiente and lanzador.mundo==av.panel)
	print("OK interfaz · reserva, solicitud automática y cambio de sala")
	av._recibir({"salida":true})
	Red._ws.close()
	receptor.close()
	servidor.stop()
	Red._ws = null
	Red.en_mundo = false
	assert(av.panel==null and not jugador.has_meta("regreso_caverna"))
	var p := preload("res://juego/hud/panel_progreso.gd").new()
	p.progreso = Progresion.nueva("gato_maine_coon")
	p.progreso.inventario = ["f1_casco_pesado_normal","f8_casco_pesado_legendario"]
	var anterior := p.progreso.rarezas_puestas().duplicate()
	p._ordenar = true
	p._filtro_equipo = "casco"
	assert(p._indices_visibles() == [1,0])
	p._sel_objeto = {"de":"inventario","id":p.progreso.inventario[1],"indice":1}
	assert(p._prueba().casco == "legendario" and p.progreso.rarezas_puestas()==anterior)
	p.free()
	print("OK 21 salas, filtros, previsualización y controles")
	get_tree().quit()
