extends Node3D
const TemaUI := preload("res://juego/hud/tema_ui.gd")
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
var cam := Camera3D.new()
var fotograma := 0
var hud := preload("res://juego/hud/hud.tscn").instantiate()

func _ready():
	if OS.get_environment("TEMA_PRUEBA") in ["oscuro","pergamino"]:
		TemaUI.cargar()
		TemaUI.oscuro = OS.get_environment("TEMA_PRUEBA")=="oscuro"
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
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
	var actor := Actor.instantiate()
	add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.poner_equipo({"casco":"legendario","armadura":"legendario","pantalones":"legendario","zapatos":"legendario","arma":"legendario"})
	var sala := preload("res://juego3d/astra/caverna.gd").new()
	add_child(sala)
	sala.construir(puertas[3],3)
	var jefe := preload("res://juego3d/combate/monstruo3d.gd").new()
	sala.add_child(jefe)
	var d: Dictionary = fichas[puertas[3].salas[2]].duplicate()
	d.rango = "jefe"
	jefe.preparar(d,Vector3.ZERO)
	jefe.set_process(false)
	jefe._modelo.rotation.y = 0
	actor.colocar(Vector3(0,0,4))
	actor._angulo = PI
	actor.modelo.rotation.y = PI
	cam.position = Vector3(-8,5.3,7.4)
	cam.look_at(Vector3(0,1.8,1.4))
	add_child(hud)
	var p := Progresion.nueva("gato_maine_coon")
	p.nivel = 45
	var objetos: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/equipo.json")).objetos
	for o in objetos:
		if "maine_coon" in o.get("razas",[]) and o.rareza=="legendario":
			p.equipo[o.slot]=o.id
		if p.inventario.size()<14 and o.rareza in ["normal","superior","epico","legendario"]:
			p.inventario.append(o.id)
	var i := 0
	for rama in p.arbol().ramas:
		for h in rama.habilidades:
			if i<4 and h.tipo=="activa":
				p.activas[i]=h.id
				p.rangos[h.id]=1
				i+=1
	var foto := preload("res://arte/personajes/gato_maine_coon/gato_maine_coon_frente_izq_quieto.png")
	hud.poner_progreso(p,foto,"Guerrero","gato_maine_coon")
	hud.poner_retrato(foto)
	hud.poner_jugador("Nicolás","Guerrero")
	hud.poner_vida(1820,2400)
	hud.poner_mana(325,500)
	hud.poner_exp(64,100)
	jefe.vida = jefe.vida_max*0.63
	sala.enemigo = jefe
	hud.poner_mundo(actor,cam,sala)
	hud.minimapa.sala = sala
	hud.astra.enfocar(jefe,50)
	var salir := sala.boton("Sala 3 / 3    ·    Salir de la mazmorra",570,68)
	hud.add_child(salir)
	salir.set_anchors_preset(Control.PRESET_CENTER_TOP)
	salir.offset_left = -285
	salir.offset_right = 285
	salir.offset_top = 18
	salir.offset_bottom = 86
	hud.astra._process(5.0)
	assert(hud.astra._panel.visible and not salir.get_global_rect().intersects(hud.astra._panel.get_global_rect()))
	hud.set_process(false)
	hud._relojes[0].poner(3.4,6)
	hud._relojes[1].poner(0.6,5)
	# Datos de demostración locales. No se envían mensajes ni se otorgan premios.
	var chat = hud.chat
	chat._mensajes.clear()
	chat._redibujar_log()
	chat._agregar({"canal":"global","nombre":"Luna","bando":"gatos","texto":"¿Quién viene a la torre?"})
	chat._agregar({"canal":"global","nombre":"Atlas","bando":"perros","texto":"Voy en camino."})
	chat._agregar({"canal":"party","nombre":"Luna","texto":"Entramos juntos."})
	assert(chat._pendientes.get("party")==1)
	hud.avisar_botin("+125 de oro",Color("ffcf74"),hud.ICONO_ORO)
	hud.avisar_botin("+2 Esencia de viento",Color("73e9ca"),Progresion.icono("mat_6_esencia"))
	var numeros := preload("res://juego/combate/numero_flotante.gd")
	numeros.crear(hud.get_node("Raiz"),Vector2(940,488),370)
	numeros.crear(hud.get_node("Raiz"),Vector2(940,488),1284,true)
	await foto_de(carpeta,"combate")
	chat._entrada.text = "Borrador local"
	chat._elegir("party")
	assert(chat._entrada.text=="")
	assert(chat._nuevos==0)
	chat._elegir("global")
	assert(chat._entrada.text=="Borrador local")
	chat._entrada.clear()
	for j in 128:
		chat._agregar({"canal":"global","nombre":"Prueba","texto":"línea_%d"%j})
	assert(chat._mensajes.size()==120 and not chat._log.get_parsed_text().contains("línea_0"))
	assert(chat._log.get_parsed_text().contains("línea_127"))
	chat._mensajes.clear()
	chat._redibujar_log()
	for j in 7:
		hud.avisar_botin("Prueba %d"%j,Color.WHITE)
	assert(hud._botin.get_child_count()==5)
	hud._botin.hide()
	salir.hide()
	hud.abrir_progreso(2)
	await get_tree().process_frame
	var celda = hud.panel_progreso._contenido.get_node("Inv_3")
	for pulsado in [true,false]:
		var evento := InputEventMouseButton.new()
		evento.position = celda.get_global_rect().get_center()
		evento.pressed = pulsado
		evento.button_index = MOUSE_BUTTON_LEFT
		get_viewport().push_input(evento,true)
	assert(hud.panel_progreso._sel_objeto.get("indice")==3)
	await foto_de(carpeta,"equipo")
	hud.abrir_progreso(1)
	await foto_de(carpeta,"habilidades")
	hud.abrir_progreso(3)
	await foto_de(carpeta,"opciones")
	var panel = hud.panel_progreso
	hud.abrir_progreso(0)
	await foto_de(carpeta,"atributos")
	hud.abrir_progreso(4)
	panel._contenido.get_node("Forja_casco").pressed.emit()
	assert(Progresion.objeto(panel._sel_forja).get("rareza","normal")=="normal")
	var receta: Dictionary = Progresion.objeto(panel._sel_forja).receta
	var indice := 0
	for mat in receta:
		p.bolsa[mat] = int(receta[mat]) if indice==0 else int(receta[mat]*0.5)
		indice+=1
	panel._redibujar()
	await foto_de(carpeta,"forja")
	hud.abrir_progreso(7)
	var lista: Array = panel._contenido.get_children()
	for b in lista:
		if b.name.begins_with("Montura_") and b.name.contains("dragon"):
			b.pressed.emit()
			break
	await foto_de(carpeta,"monturas")
	hud.abrir_progreso(5)
	await foto_de(carpeta,"batalla")
	hud.abrir_progreso(6)
	await foto_de(carpeta,"mercado")
	hud.panel_progreso.cerrar_panel()
	var movil := preload("res://juego/hud/chat.gd").new()
	movil.celular = true
	hud.add_child(movil)
	movil._agregar({"canal":"gremio","nombre":"Atlas","texto":"Listo"})
	movil.abrir(true)
	assert(movil._nuevos==1)
	movil._elegir("gremio")
	assert(movil._nuevos==0)
	movil.free()
	print("OK interfaz")
	get_tree().quit()

func foto_de(carpeta:String,clave:String):
	for i in (4 if clave=="combate" else 14):
		await get_tree().process_frame
	if carpeta!="":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta+"/"+clave+".png")
		if OS.get_environment("VIDEO_UI")=="1":
			for k in (60 if clave=="combate" else 36):
				if clave=="combate":
					hud._relojes[0].poner(maxf(0,3.4-k/24.0),6)
					hud._relojes[1].poner(maxf(0,0.6-k/24.0),5)
					if k==27:
						preload("res://juego/combate/numero_flotante.gd").crear(hud.get_node("Raiz"),Vector2(950,486),860,true)
						hud.avisar_botin("+1 Núcleo de oro",Color("d5a5ff"),Progresion.icono("mat_5_nucleo"))
					if k==21:
						hud.astra.objetivo.vida *= 0.7
						hud.poner_vida(1120,2400)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(carpeta+"/%04d.png"%fotograma)
				fotograma += 1
