extends Node3D
## Prueba de los Colmillos de Luna (vida y maná del HUD). CELULAR=1 arma el HUD de celular.
## FOTOGRAMAS=<carpeta> guarda fotos (calma, golpe, curación, vida baja, sin maná) y, con VIDEO=1, cuadros seguidos.
const Controles := preload("res://juego/hud/hud.gd")
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
var cam := Camera3D.new()
var hud: Node

func _ready():
	var celular := OS.get_environment("CELULAR") == "1"
	Controles.forzar_botones_celular = celular
	hud = preload("res://juego/hud/hud.tscn").instantiate()
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("14203a")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("ced6f0")
	ambiente.environment.ambient_light_energy = 0.35
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-54, -32, 0)
	sol.shadow_enabled = true
	sol.light_color = Color("ffdfba")
	sol.light_energy = 0.65
	add_child(sol)
	add_child(cam)
	cam.fov = 55
	var puertas: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json")).puertas
	var fichas := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[ficha.id] = ficha
	var actor := Actor.instantiate()
	add_child(actor)
	actor.poner_raza("gato_maine_coon")
	var sala := preload("res://juego3d/astra/caverna.gd").new()
	add_child(sala)
	sala.construir(puertas[3], 3)
	var jefe := preload("res://juego3d/combate/monstruo3d.gd").new()
	sala.add_child(jefe)
	var d: Dictionary = fichas[puertas[3].salas[2]].duplicate()
	d.rango = "jefe"
	jefe.preparar(d, Vector3.ZERO)
	jefe.set_process(false)
	jefe._modelo.rotation.y = 0
	actor.colocar(Vector3(0, 0, 4))
	actor._angulo = PI
	actor.modelo.rotation.y = PI
	cam.position = Vector3(-8, 5.3, 7.4)
	cam.look_at(Vector3(0, 1.8, 1.4))
	hud.interfaz_compacta = false
	add_child(hud)
	assert(hud.colmillos != null and not hud.get_node("Raiz/PanelJugador").visible)
	assert(hud.nombre.get_parent() == hud._ficha_colmillos)
	var cfg: Dictionary = Controles.COLMILLOS_CELULAR if celular else Controles.COLMILLOS_PC
	if celular:
		assert(hud.colmillos.position == cfg.pos)
	else:
		# PC: abajo al centro, con el ataque y las habilidades alrededor, sin tocarse entre sí
		await cuadros(2)
		var pantalla := get_viewport().get_visible_rect()
		var rc: Rect2 = hud.colmillos.get_global_rect()
		assert(absf(rc.position.x + 300.0 * hud.colmillos.scale.x - pantalla.size.x / 2.0) < 2.0)
		var botones: Array = [hud.boton_ataque] + hud.slots_activas
		for a in botones:
			assert(pantalla.encloses(a.get_global_rect()), str(a.name))
			for b in botones:
				if a != b:
					assert(not a.get_global_rect().intersects(b.get_global_rect()), str(a.name, b.name))
	var p := Progresion.nueva("gato_maine_coon")
	p.nivel = 20
	var foto := preload("res://arte/personajes/gato_maine_coon/gato_maine_coon_frente_izq_quieto.png")
	hud.poner_progreso(p, foto, "Maine Coon · Monje", "gato_maine_coon")
	hud.poner_retrato(foto)
	hud.poner_jugador("Mishi", "Maine Coon · Monje")
	hud.poner_vida(1820, 2400)
	hud.poner_mana(325, 500)
	hud.poner_exp(64, 100)
	assert(hud.colmillos.texto_vida.text == "1.820" and hud.colmillos.texto_nivel.text == "Nv 20")
	hud.poner_mundo(actor, cam, sala)
	hud.minimapa.sala = sala
	hud.astra.enfocar(jefe, 50)
	hud.set_process(false)
	var carpeta := OS.get_environment("FOTOGRAMAS")
	var pre := "celular_" if celular else "pc_"
	await cuadros(20)
	await foto_de(carpeta, pre + "1_calma")
	# golpe: baja la vida y queda la franja dorada
	hud.poner_vida(1010, 2400)
	assert(hud.colmillos._golpe == 1.0 and hud.colmillos._rastro > 0.7)
	await cuadros(1)
	await foto_de(carpeta, pre + "2_golpe")
	await cuadros(70)
	assert(hud.colmillos._rastro <= hud.colmillos._vida + 0.001)
	# curación
	hud.poner_vida(1700, 2400)
	assert(hud.colmillos._cura == 1.0)
	await cuadros(6)
	await foto_de(carpeta, pre + "3_curacion")
	# vida baja
	hud.poner_vida(330, 2400)
	await cuadros(60)
	assert(hud.colmillos._baja > 0.9)
	await foto_de(carpeta, pre + "4_vida_baja")
	# sin maná: falla un slot con una habilidad que cuesta más que lo que queda
	var i := 0
	for rama in p.arbol().ramas:
		for h in rama.habilidades:
			if i < 4 and h.tipo == "activa":
				p.activas[i] = h.id
				p.rangos[h.id] = 1
				i += 1
	hud.poner_vida(1820, 2400)
	await cuadros(40)
	hud.poner_mana(2, 500)
	hud.sacudir_slot(0)
	assert(hud.colmillos._sin_mana == 1.0)
	await cuadros(3)
	await foto_de(carpeta, pre + "5_sin_mana")
	# bando perro: orejas de perro
	hud.colmillos.poner_bando("perro_husky")
	assert(hud.colmillos.bando == "perro")
	assert(hud.colmillos._frente.texture.resource_path.ends_with("frente_liso.png"))
	hud.poner_mana(325, 500)
	await cuadros(40)
	await foto_de(carpeta, pre + "6_perro")
	hud.colmillos.poner_bando("gato_maine_coon")
	# celular: tocar el colmillo de la vida muestra "actual / máximo" y vuelve solo al número
	var toque: Control = hud.colmillos.get_node_or_null("ToqueVida")
	assert((toque != null) == celular)
	if celular:
		for pulsado in [true, false]:
			var e := InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = pulsado
			e.position = toque.get_global_rect().get_center()
			get_viewport().push_input(e, true)
		await cuadros(2)
		assert(hud.colmillos._panel_detalle.visible and hud.colmillos.texto_detalle.text.contains("1.820 / 2.400"), hud.colmillos.texto_detalle.text)
		await foto_de(carpeta, pre + "7_detalle")
		hud.colmillos._detalle = 0.01
		await cuadros(2)
		assert(not hud.colmillos._panel_detalle.visible and hud.colmillos.texto_vida.text == "1.820")
	# placa del rival: nombre, rango, nivel, vida con herida dorada, escudo y estados
	var placa: Control = hud.astra.placa
	assert(placa != null and placa.nombre.text == str(jefe.datos.nombre) and placa.rango.text == "JEFE")
	jefe.vida = jefe.vida_max * 0.63
	await cuadros(3)
	assert(placa.porcentaje.text == "63%")
	jefe.vida = jefe.vida_max * 0.41
	await cuadros(1)
	assert(placa._rastro > 0.6)
	await foto_de(carpeta, pre + "8_rival_golpe")
	await cuadros(60)
	var est := Estados.de(jefe)
	est.aplicar("quemado", 6.0, 120.0)
	est.aplicar("congelado", 4.0)
	est.aplicar("marcado", 5.0, 15.0)
	est.escudo(jefe.vida_max * 0.12, 8.0)
	await cuadros(5)
	assert(placa._estados.get_child_count() == 3)
	await foto_de(carpeta, pre + "9_rival_estados")
	jefe.vida = jefe.vida_max * 0.14
	await cuadros(40)
	await foto_de(carpeta, pre + "10_rival_baja")
	if carpeta != "" and OS.get_environment("VIDEO") == "1":
		hud.poner_vida(2100, 2400)
		await cuadros(30)
		for k in 150:
			if k == 25: hud.poner_vida(1150, 2400)
			if k == 60: hud.poner_mana(120, 500)
			if k == 75: hud.poner_vida(1900, 2400)
			if k == 105: hud.poner_vida(420, 2400)
			if k == 140: hud.poner_mana(10, 500); hud.sacudir_slot(0)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(carpeta + "/video_%s%04d.png" % [pre, k])
	print("OK colmillos ", "celular" if celular else "pc")
	get_tree().quit()

func cuadros(n: int):
	for k in n:
		await get_tree().process_frame

func foto_de(carpeta: String, clave: String):
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta + "/" + clave + ".png")
