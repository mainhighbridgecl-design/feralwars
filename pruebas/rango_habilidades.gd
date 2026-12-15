extends Node
## Prueba: las pasivas equipables suben con su rango (Progresion.PASIVAS_RANGO) y la ficha de habilidades muestra
## el efecto en tu rango y en el siguiente. FOTOGRAMAS=<carpeta> guarda fotos del panel (PC y celular).
const HUD := preload("res://juego/hud/hud.tscn")
const Controles := preload("res://juego/hud/hud.gd")
const PanelP := preload("res://juego/hud/panel_progreso.gd")


func _ready() -> void:
	var p := Progresion.nueva("gato_siames")
	p.nivel = 30
	# rango 1 de Pies ligeros: +12% como antes; rango 5: ×1,6
	p.rangos["siames__pies_ligeros"] = 1
	p.pasivas[0] = "siames__pies_ligeros"
	var v1 := float(p.valores()["velocidad"])
	assert(is_equal_approx(p.pasiva("pies_ligeros"), 12.0))
	p.rangos["siames__pies_ligeros"] = 5
	var v5 := float(p.valores()["velocidad"])
	assert(is_equal_approx(p.pasiva("pies_ligeros"), 19.2))
	assert(v5 > v1 and is_equal_approx(v5 / v1, 1.192 / 1.12), str(v1, " ", v5))
	# Cuerpo templado: vida
	p.rangos["siames__cuerpo_templado"] = 1
	p.pasivas[1] = "siames__cuerpo_templado"
	var vida1 := int(p.valores()["vida_max"])
	p.rangos["siames__cuerpo_templado"] = 3
	var vida3 := int(p.valores()["vida_max"])
	assert(vida3 > vida1, str(vida1, " ", vida3))
	# la pasiva de raza no cambia (no tiene rango)
	assert(Progresion.texto_pasiva_en("siames__equilibrio", 3) == "")
	# las que bajan y las enteras
	assert(Progresion.valor_pasiva_en("sobrecarga", 1) == 5.0 and Progresion.valor_pasiva_en("sobrecarga", 5) == 3.0)
	assert(is_equal_approx(Progresion.valor_pasiva_en("mente_en_calma", 5), 5.0))
	# los números del rango 1 son los mismos de PASIVAS_STATS
	for slug in Progresion.PASIVAS_STATS:
		if Progresion.PASIVAS_RANGO.has(slug):
			var st: Dictionary = Progresion.PASIVAS_STATS[slug]
			var vals := []
			for k in st:
				vals.append(float(st[k]))
			for k in Progresion.PASIVAS_RANGO[slug]["v"]:
				assert(float(Progresion.PASIVAS_RANGO[slug]["v"][k]) in vals, slug)
	# todas las pasivas de PASIVAS_RANGO existen en habilidades.json y sus números salen en su texto
	var textos := {}
	for r in Progresion.datos()["razas"]:
		for rama in r["ramas"]:
			for h in rama["habilidades"]:
				if h["tipo"] == "pasiva":
					textos[Progresion.slug_pasiva(h["id"])] = str(h["texto"])
	for slug in Progresion.PASIVAS_RANGO:
		assert(textos.has(slug), slug)
		for k in Progresion.PASIVAS_RANGO[slug]["v"]:
			assert(textos[slug].contains(Progresion.numero_corto(Progresion.PASIVAS_RANGO[slug]["v"][k])), slug)
	# Lanzador: lo que usa en combate
	var lz := Lanzador.new()
	lz.progreso = p
	assert(is_equal_approx(lz._pv("pies_ligeros"), 19.2) and lz._pv("combo") == 0.0)
	assert(Lanzador._mult_red(true) == 1.0 and Lanzador._mult_red(1.3) == 1.3 and Lanzador._mult_red(null) == 0.0)
	lz.free()
	# la ficha
	var tor := p.habilidad("siames__torbellino")
	print(PanelP.linea_rango(tor, 1))
	print(PanelP.linea_rango(tor, 0))
	print(PanelP.linea_rango(tor, 5))
	print(PanelP.linea_rango(p.habilidad("siames__pies_ligeros"), 2))
	print(PanelP.linea_rango(p.habilidad("siames__combo"), 2), "<- combo")
	print(PanelP.linea_rango(p.habilidad("siames__meditacion"), 3))
	assert(PanelP.linea_rango(tor, 1).replace("\u00a0", " ") == "Rango 1: 50% por golpe · atrae 0,4 s  →  rango 2: 57,5% por golpe · atrae 0,46 s")
	for r in Progresion.datos()["razas"]:
		for rama in r["ramas"]:
			for h in rama["habilidades"]:
				print(h["id"], " | ", PanelP.efecto_en_rango(h, 1), " | ", PanelP.efecto_en_rango(h, 5))
				for rg in [1, 4]:
					if PanelP.linea_rango(h, rg).length() > 100:
						print("LARGA ", PanelP.linea_rango(h, rg).length(), " ", PanelP.linea_rango(h, rg))

	var carpeta := OS.get_environment("FOTOGRAMAS")
	if carpeta != "":
		await _fotos(p, carpeta)
		await _foto_larga(carpeta)
	print("OK rango_habilidades")
	get_tree().quit()


func _fotos(p: Progresion, carpeta: String) -> void:
	p.nivel = 20
	p.puntos_habilidad = 2
	for id in ["siames__rafaga_de_punos", "siames__torbellino", "siames__meditacion", "siames__paso_del_viento",
			"siames__patada_voladora", "siames__palma_interior"]:
		p.rangos[id] = 1
	p.rangos["siames__torbellino"] = 2
	p.rangos["siames__pies_ligeros"] = 3
	p.rangos.erase("siames__cuerpo_templado")
	p.activas = ["siames__rafaga_de_punos", "siames__torbellino", "siames__meditacion", ""]
	p.pasivas = ["siames__pies_ligeros", ""]
	var foto := load("res://arte/personajes/gato_siames/gato_siames_frente_izq_quieto.png")
	for celular in [false, true]:
		Controles.forzar_botones_celular = celular
		var pantalla := SubViewport.new()
		var tam := Vector2i(2340, 1080) if celular else Vector2i(1920, 1080)
		var escala := minf(tam.x / 1920.0, tam.y / 1080.0)
		pantalla.size = tam
		pantalla.size_2d_override = Vector2i((Vector2(tam) / escala).round())
		pantalla.size_2d_override_stretch = true
		pantalla.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(pantalla)
		var hud := HUD.instantiate()
		pantalla.add_child(hud)
		await get_tree().process_frame
		hud.poner_progreso(p, foto, "Monje", "gato_siames")
		hud.abrir_progreso(1)
		for sel in ["siames__torbellino", "siames__pies_ligeros"]:
			hud.panel_progreso._seleccion = sel
			hud.panel_progreso._redibujar()
			for i in 12:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img := pantalla.get_texture().get_image()
			img.save_png("%s/%s_%s.png" % [carpeta, "celular" if celular else "pc", sel.get_slice("__", 1)])
		pantalla.queue_free()
		await get_tree().process_frame


## La línea más larga (dos efectos): que no tape "Se ve" ni se salga de la ficha.
func _foto_larga(carpeta: String) -> void:
	var p := Progresion.nueva("perro_golden_retriever")
	p.nivel = 20
	for r in p.arbol()["ramas"]:
		for h in r["habilidades"]:
			if int(h["nivel"]) <= 20:
				p.rangos[h["id"]] = 2
	var pantalla := SubViewport.new()
	pantalla.size = Vector2i(1920, 1080)
	pantalla.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(pantalla)
	var hud := HUD.instantiate()
	pantalla.add_child(hud)
	await get_tree().process_frame
	hud.poner_progreso(p, load("res://arte/personajes/perro_golden_retriever/perro_golden_retriever_frente_izq_quieto.png"), "Druida", "perro_golden_retriever")
	hud.abrir_progreso(1)
	hud.panel_progreso._seleccion = "golden_retriever__lluvia_sanadora" 
	hud.panel_progreso._redibujar()
	for i in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	pantalla.get_texture().get_image().save_png(carpeta + "/pc_lluvia_sanadora.png")
	pantalla.queue_free()
