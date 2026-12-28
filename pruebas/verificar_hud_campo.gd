extends Node
## Verificación local sin conexión, sin partidas y sin escribir inventarios.
const Numero := preload("res://juego/combate/numero_flotante.gd")
const HUD := preload("res://juego/hud/hud.tscn")
const H := preload("res://juego/hud/hud.gd")
var hud
var activaciones := []
var usos: Array[String] = []
var vp := SubViewport.new()
var objetivo := Vector2(845,500)

func usar_cosa(id: String) -> void:
	usos.append(id)

func _ready() -> void:
	add_child(vp)
	vp.size = Vector2i(1920,1080)
	add_to_group("usar_cosa")
	for tactil in [false,true]:
		H.forzar_botones_celular = tactil
		hud = HUD.instantiate()
		vp.add_child(hud)
		var p := Progresion.nueva("gato_maine_coon")
		p.nivel = 45
		p.bolsa = {"pocion_3":3,"pocion_5":5,"pergamino_regreso":2}
		p.activas[0] = "maine_coon__tajo_giratorio"
		hud.poner_progreso(p,null,"Guerrero","gato_maine_coon")
		hud.poner_jugador("Mynekun","Maine Coon · Guerrero")
		hud.poner_vida(1840,2000)
		hud.poner_mana(330,440)
		hud.poner_exp(48,100)
		assert(is_equal_approx(hud.campo.ficha._vida,0.92))
		assert(hud.campo.ficha.nivel==45)
		assert(hud.campo.barra._items==["pocion_5","pocion_3","pergamino_regreso"])
		hud.habilidad.connect(func(i): activaciones.append(i))
		hud.habilidad_soltada.connect(func(i): activaciones.append(i+4))
		for tam in [Vector2i(1920,1080),Vector2i(2304,1080),Vector2i(1920,1440)]:
			vp.size = tam
			await get_tree().process_frame
			await get_tree().process_frame
			var limite := Rect2(Vector2.ZERO, Vector2(tam))
			var rects: Array[Rect2] = []
			for n in hud.slots_activas+[hud.boton_ataque,hud.campo.ficha,hud.campo.mapa]:
				var r: Rect2 = n.get_global_rect()
				assert(limite.encloses(r) and r.has_area(),str(n.name,r))
				for o in rects: assert(not o.intersects(r),str(o,r))
				rects.append(r)
			assert(limite.encloses(hud.chat._panel.get_global_rect()))
			assert(absf(hud.campo.barra.global_position.x-tam.x*0.5)<1)
			assert(absf(hud.campo.barra.global_position.y-tam.y)<1)
			assert(absf(hud.campo.superior.global_position.x-tam.x)<1)
			var barra = hud.campo.barra
			assert(barra.get_node("Bandeja").z_index < hud.slots_activas[0].z_index)
			hud.poner_mana(0,440)
			assert(barra._agotadas[0] and not barra._agotadas[1])
			if not tactil:
				var mover := InputEventMouseMotion.new()
				mover.position = rects[0].get_center()
				vp.push_input(mover,true)
				await get_tree().process_frame
				assert(barra._ficha.visible and barra._nombre.text.contains("Tajo giratorio"))
				assert(barra._recursos.text.contains("Falta SP"))
				assert(limite.encloses(barra._ficha.get_global_rect()) and barra._ficha.size.y <= 160)
				assert(not barra._ficha.get_global_rect().intersects(hud.chat._panel.get_global_rect()))
				assert(not barra._ficha.get_global_rect().intersects(rects[0]))
				hud._relojes[0].poner(1.8,3.5)
				await get_tree().process_frame
				await get_tree().process_frame
				assert(barra._recursos.text.contains("Recarga"))
				mover.position = Vector2(618,483)
				vp.push_input(mover,true)
				assert(not barra._ficha.visible)
				hud._relojes[0].poner(0,3.5)
			else:
				assert(barra._ficha == null)
			hud.poner_mana(330,440)
			assert(not barra._agotadas[0])
			activaciones.clear()
			for i in 4:
				for down in [true,false]:
					var ev := InputEventScreenTouch.new()
					ev.position = rects[i].position+Vector2(6,6)
					ev.index = 1
					ev.pressed = down
					vp.push_input(ev,true)
			assert(activaciones == [0,4,1,5,2,6,3,7],str(activaciones))
		var panel := PanelContainer.new()
		var pista := Label.new()
		pista.text = "Sigue el marcador del mapa."
		panel.add_child(pista)
		add_child(panel)
		hud.campo.conectar_mision(panel,pista)
		assert(not pista.visible)
		_pulsar(hud.campo.lateral.get_node("Misiones"))
		assert(pista.visible)
		_pulsar(hud.campo.superior.get_node("Misiones"))
		assert(not pista.visible)
		_pulsar(hud.campo.inferior.get_node("Ocultar"))
		assert(not hud.chat.visible and not panel.is_visible_in_tree())
		_pulsar(hud.campo.inferior.get_node("Ocultar"))
		assert(hud.chat.visible and panel.is_visible_in_tree())
		usos.clear()
		for b in hud.campo.barra._rapidos: _pulsar(b)
		assert(usos==["pocion_5","pocion_3","pergamino_regreso"],str(usos))
		p.bolsa.clear()
		p.cambio.emit()
		_pulsar(hud.campo.barra._rapidos[0])
		assert(usos.size()==3)
		hud.chat.abrir(true)
		hud.chat._entrada.text = "Borrador"
		hud.chat._agregar({"canal":"party","nombre":"Sol","texto":"Grupo activo"})
		assert(not "Grupo activo" in hud.chat._log.get_parsed_text())
		_pulsar(hud.chat._pestanas.todo)
		assert("Grupo activo" in hud.chat._log.get_parsed_text() and hud.chat.canal=="global")
		_pulsar(hud.chat._pestanas.party)
		assert(hud.chat.canal=="party" and hud.chat._entrada.text.is_empty())
		hud.chat._entrada.text = "Texto de grupo"
		_pulsar(hud.chat._pestanas.global)
		assert(hud.chat.canal=="global" and hud.chat._entrada.text=="Borrador")
		hud.chat.sistema("[b]Prueba[/b]")
		assert("[b]Prueba[/b]" in hud.chat._log.get_parsed_text())
		for j in 128: hud.chat._agregar({"canal":"global","nombre":"Sol","texto":"línea_%d" % j})
		assert(hud.chat._mensajes.size()==120 and "línea_127" in hud.chat._log.get_parsed_text())
		assert(not "línea_0" in hud.chat._log.get_parsed_text())
		if tactil: hud.chat.abrir(false)
		_pulsar(hud.campo.lateral.get_node("Mochila"))
		await get_tree().process_frame
		assert(is_instance_valid(hud.panel_progreso) and hud.panel_progreso._pestana==2)
		hud.panel_progreso.cerrar_panel()
		await get_tree().process_frame
		_pulsar(hud.campo.inferior.get_node("Skills"))
		await get_tree().process_frame
		assert(hud.panel_progreso._pestana==1)
		hud.panel_progreso.cerrar_panel()
		await get_tree().process_frame
		var mini := preload("res://juego/hud/mapa.gd").Minimapa.new()
		hud.get_node("Raiz/Minimapa").add_child(mini)
		hud.minimapa = mini
		_pulsar(hud.campo.superior.get_node("Mas"))
		assert(is_equal_approx(mini.zoom,2.0))
		_pulsar(hud.campo.superior.get_node("Menos"))
		assert(is_equal_approx(mini.zoom,1.6))
		print("Controles, barra, chat, misiones, mochila, habilidades y zoom OK. Táctil ", tactil)
		hud.queue_free()
		await get_tree().process_frame
	_danio()
	print("HUD CAMPO OK")
	get_tree().quit()

func _pulsar(b: Control) -> void:
	for down in [true,false]:
		var ev := InputEventMouseButton.new()
		ev.position = b.get_global_rect().get_center()
		ev.global_position = ev.position
		ev.pressed = down
		ev.button_index = MOUSE_BUTTON_LEFT
		vp.push_input(ev,true)

func _danio() -> void:
	var capa := Control.new()
	vp.add_child(capa)
	var a := Node.new()
	var b := Node.new()
	add_child(a)
	add_child(b)
	for n in [249,118,120,252,239]: Numero.crear(capa,objetivo,n,n>=200,a,func():return objetivo)
	for n in [58,58,60]: Numero.crear(capa,objetivo,n,false,b)
	Numero.crear(capa,objetivo,0,true,b)
	var columnas := get_tree().get_nodes_in_group("numeros_danio")
	assert(columnas.size()==2)
	var primero = columnas[0]
	assert(primero.cantidad==5 and primero.total==978 and primero.golpes[0].fuerte)
	assert(columnas[1].cantidad==3 and columnas[1].total==176)
	assert(primero.position.x != columnas[1].position.x)
	objetivo.x += 12
	primero._process(0.03)
	assert(primero.position.x == objetivo.x)
	for i in 9: Numero.crear(capa,objetivo,7,false,a)
	assert(primero.golpes.size()==5 and primero.total==1041)
	primero._process(Numero.PAUSA)
	Numero.crear(capa,objetivo,23,false,a)
	assert(get_tree().get_nodes_in_group("numeros_danio").back().total==23)
	for i in 40: Numero.crear(capa,objetivo,33,false,str(i))
	assert(get_tree().get_node_count_in_group("numeros_danio")==32)
	print("Golpes, acumulados, límite y reinicio OK")
