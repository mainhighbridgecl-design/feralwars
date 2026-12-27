extends Node
## Stats de raza y poder por clase (27 dic 2026): el juego saca las mismas cuentas que pruebas/stats_raza.json (el servidor se prueba con
## python3 pruebas/lua.py stats_raza), los personajes de antes conservan sus puntos, y la pantalla de crear personaje y la de stats los muestran.
## FOTOGRAMAS=<carpeta> guarda fotos de las dos pantallas.
const HUD := preload("res://juego/hud/hud.tscn")
const Razas := preload("res://juego3d/jugador/razas.gd")

var fallas := 0


func revisar(si: bool, que: String) -> void:
	if not si:
		print("  FALLA ", que)
		fallas += 1


func espera(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func foto(nombre: String) -> void:
	var carpeta := OS.get_environment("FOTOGRAMAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta + "/" + nombre + ".png")


func _ready() -> void:
	var tabla: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://pruebas/stats_raza.json"))
	for c: Dictionary in tabla["casos"]:
		var que := "%s nivel %d: " % [c["raza"], int(c["nivel"])]
		var p := Progresion.nueva(str(c["raza"]), {"nivel": c["nivel"], "stats": c["stats"], "equipo": c["equipo"]})
		var v := p.valores()
		for k in c["da"]:
			revisar(is_equal_approx(float(v[k]), float(c["da"][k])), que + "%s da %s y debía ser %s" % [k, str(v[k]), str(c["da"][k])])
		for s in Progresion.STATS:
			revisar(int(p.stats[s]) == int(c["stats"][s]), que + "conserva sus puntos de " + s)
			revisar(p.stat_inicial(s) == int(c["inicial"][s]), que + "parte con %d de %s" % [p.stat_inicial(s), s])
		revisar(not p.a_diccionario().has("raza") and p.puntos_puestos() == c["stats"].values().reduce(func(a, b): return a + b, 0), que + "lo de la raza no cuenta como puntos puestos")
		revisar(float(v["salto"]) >= 2.0, que + "salta 2 bloques")
	# nadie se llama como antes
	revisar(Razas.nombre("gato_gato_negro") == "Bombay" and Razas.nombre("gato_gato_rubio") == "Bobtail japonés", "nombres nuevos")
	for r in Progresion.datos()["razas"]:
		revisar(str(r["nombre"]) == Razas.nombre(str(r["bando"]).trim_suffix("s") + "_" + str(r["id"])), "el mismo nombre en los dos lados: " + str(r["id"]))

	# crear personaje: los stats de cada raza caben al lado del nombre
	var entrada: Control = load("res://juego3d/escenas/entrada.tscn").instantiate()
	add_child(entrada)
	await espera(3)
	entrada.caja_cuenta.visible = false
	entrada.abrir_creador()
	for bando: String in Razas.BANDOS:
		entrada.elegir_bando(bando)
		for sexo: String in Razas.SEXOS:
			entrada.elegir_sexo(sexo)
			for r: String in Razas.BANDOS[bando]:
				entrada.elegir_raza(r)
				await espera(2)
				var fila: HBoxContainer = entrada._stats_raza
				revisar(fila.get_child_count() == 6 and fila.position.x + fila.size.x <= 1380.0, "%s %s: los stats caben (%d de 1380)" % [r, sexo, int(fila.position.x + fila.size.x)])
	entrada.elegir_bando("gatos")
	entrada.elegir_raza("gato_gato_rubio")
	await espera(4)
	await foto("crear_personaje")
	entrada.queue_free()
	await espera(3)

	# pantalla de stats
	for raza: String in ["gato_maine_coon", "gato_mau_egipcio", "gato_esfinge"]:
		var caso: Dictionary = tabla["casos"].filter(func(c: Dictionary) -> bool: return c["raza"] == raza and int(c["nivel"]) == 40)[0]
		var p := Progresion.nueva(raza, {"nivel": 40, "stats": caso["stats"], "equipo": caso["equipo"]})
		var hud := HUD.instantiate()
		add_child(hud)
		await espera(2)
		hud.poner_progreso(p, Razas.retrato(raza, "macho"), "", raza, "macho", {})
		hud.abrir_progreso(0)
		await espera(14)
		revisar(hud.find_child("Raza_fuerza", true, false) != null or p.stat_raza("fuerza") == 0, raza + ": la fila dice lo que le da su raza")
		await foto("stats_" + raza)
		hud.queue_free()
		await espera(3)
	print("PRUEBA STATS DE RAZA: ", "OK" if fallas == 0 else "%d fallas" % fallas)
	get_tree().quit(0 if fallas == 0 else 1)
