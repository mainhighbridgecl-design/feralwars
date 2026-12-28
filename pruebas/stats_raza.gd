extends Node
## Stats de raza y poder por clase (27 dic 2026): el juego saca las mismas cuentas que pruebas/stats_raza.json (el servidor se prueba con
## python3 pruebas/lua.py stats_raza), los personajes de antes conservan sus puntos, y la pantalla de crear personaje y la de stats los muestran.
## FOTOGRAMAS=<carpeta> guarda fotos de las dos pantallas.
const HUD := preload("res://juego/hud/hud.tscn")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Lanzador := preload("res://juego3d/habilidades/lanzador.gd")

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


## Las cuatro pasivas de raza del 27 dic, donde actúan: moverse, estados (los de monstruos y los que llegan de otro jugador) y maná.
func pasivas() -> void:
	var nuevas := {"gato_mau_egipcio": "Patas del Nilo", "gato_angora": "Pelaje de seda", "gato_gato_rubio": "Gato de la fortuna", "perro_husky_siberiano": "Aguante de trineo"}
	for raza: String in Razas.BANDOS["gatos"] + Razas.BANDOS["perros"]:
		var p := Progresion.nueva(raza, {"nivel": 20})
		revisar((str(p.pasiva_raza()["nombre"]) == nuevas[raza] and not p.pasiva_clase().is_empty()) if nuevas.has(raza) else p.pasiva_clase().is_empty(), raza + ": su pasiva")
		var seda := 0.85 if raza == "gato_angora" else 1.0
		for tipo: String in Estados.MALOS:
			var v := p.valores()
			var stat: float = 1.0 - float(v["resiste_fisicos"]) if tipo in Progresion.ESTADOS_FISICOS else (1.0 - float(v["resiste_mentales"]) if tipo in Progresion.ESTADOS_MENTALES else 1.0)
			revisar(is_equal_approx(p.mult_estado(tipo), stat * seda), "%s: %s le dura ×%.2f" % [raza, tipo, p.mult_estado(tipo)])
		revisar(is_equal_approx(p.mult_estado("empujado"), 1.0), raza + ": un empujón no se acorta")
		var actor := Actor.instantiate()
		add_child(actor)
		actor.poner_raza(raza)
		actor.progreso = p
		var lz := Lanzador.new()
		lz.jugador = actor
		lz.progreso = p
		actor.lanzador = lz
		add_child(lz)
		await espera(1)
		var normal: float = Lanzador.REGEN_BASE + Lanzador.REGEN_POR_NIVEL * 20 + (1.0 if raza == "gato_esfinge" else 0.0) \
				+ float(p.valores()["regen_mana"])
		revisar(is_equal_approx(lz.regen_mana(), normal * (1.2 if raza == "perro_husky_siberiano" else 1.0)), "%s: recupera %.2f de maná por segundo" % [raza, lz.regen_mana()])
		for red in [false, true]:                    # de un monstruo o de otro jugador: dura lo mismo
			var e := Estados.de(actor)
			e.quitar_malos()
			Estados.desde_red = red
			e.aplicar("marcado", 4.0, 20.0)
			Estados.desde_red = false
			revisar(is_equal_approx(float(e.activos["marcado"]["dur"]), 4.0 * seda), "%s: marcado %.2f s (por la red: %s)" % [raza, float(e.activos["marcado"]["dur"]), red])
		if raza == "gato_mau_egipcio":
			var sin := AtaqueBasico.alcance(actor.raza_ataque())
			revisar(is_equal_approx(actor.alcance_ataque(), sin + 2.0), "el Mau sigue con +2 de alcance: %.1f de %.1f" % [actor.alcance_ataque(), sin])
		lz.queue_free()
		actor.queue_free()
		await espera(1)


func _ready() -> void:
	var tabla: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://pruebas/stats_raza.json"))
	for c: Dictionary in tabla["casos"]:
		var que := "%s nivel %d: " % [c["raza"], int(c["nivel"])]
		var p := Progresion.nueva(str(c["raza"]), {"nivel": c["nivel"], "stats": c["stats"], "equipo": c["equipo"]})
		var v := p.valores()
		var q := [p.danio_tras_defensa(300), p.danio_tras_defensa(300, false), p.danio_tras_defensa(300, true, 0.3), p.danio_tras_defensa(20)]
		revisar(q == c["da"]["quedan"].map(func(x: float) -> int: return int(x)), que + "de un golpe le quedan %s y debían ser %s" % [q, c["da"]["quedan"]])
		for k in c["da"]:
			if k == "quedan":
				continue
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

	await pasivas()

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
		for l in hud.find_children("*", "Label", true, false):                  # los textos de cada fila caben en su alto
			if str(l.text).begins_with("Cada punto"):
				revisar(l.get_line_count() <= 2, "%s: «%s…» cabe en dos líneas" % [raza, l.text.left(40)])
		await foto("stats_" + raza)
		if raza == "gato_esfinge":                                              # con puntos libres: +10 y +1, y lo que cambia al ponerlos
			p.puntos_stat = 30
			p.cambio.emit()
			await espera(3)
			(hud.find_child("Mas10_destreza", true, false) as BaseButton).pressed.emit()
			await espera(2)
			(hud.find_child("Mas_destreza", true, false) as BaseButton).pressed.emit()
			await espera(2)
			revisar(p.stats["destreza"] == int(caso["stats"]["destreza"]) + 11 and p.puntos_stat == 19, "los botones +10 y +1 ponen los puntos")
			await foto("stats_repartiendo")
		hud.queue_free()
		await espera(3)
	# pestaña Habilidades: las dos fijas (la de raza y la de su clase) caben en la cinta
	for raza: String in ["gato_mau_egipcio", "gato_angora", "gato_gato_rubio", "perro_husky_siberiano", "gato_maine_coon"]:
		var hud := HUD.instantiate()
		add_child(hud)
		await espera(2)
		hud.poner_progreso(Progresion.nueva(raza, {"nivel": 12}), Razas.retrato(raza, "macho"), Razas.nombre(raza) + " · " + Razas.clase(raza), raza, "macho", {})
		hud.abrir_progreso(1)
		await espera(14)
		var cinta: Control = hud.find_child("CintaClase", true, false)
		var dos: bool = not hud.progreso.pasiva_clase().is_empty()
		revisar((cinta.find_child("Pasiva_raza", true, false) != null and cinta.find_child("Pasiva_clase", true, false) != null) == dos, raza + ": se ven sus pasivas fijas")
		for l in cinta.get_children():
			revisar(l.position.y + l.get_combined_minimum_size().y <= cinta.size.y - 4.0, "%s: «%s» cabe en la cinta" % [raza, str(l.get("text")).left(24)])
		await foto("habilidades_" + raza)
		hud.queue_free()
		await espera(3)
	print("PRUEBA STATS DE RAZA: ", "OK" if fallas == 0 else "%d fallas" % fallas)
	get_tree().quit(0 if fallas == 0 else 1)
