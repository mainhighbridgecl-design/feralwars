extends Node
## Refinado (+1..+10), sacar cartas pagando, barras de carta y Libro de monstruos en el cliente (sin conexión).
## godot --path . pruebas/botin_ragnarok.tscn   (FOTOGRAMAS=carpeta guarda capturas de la ficha y del libro)

var hud := preload("res://juego/hud/hud.tscn").instantiate()
const CASCO := "f1_casco_pesado_epico"


func _ready() -> void:
	var p := Progresion.nueva("gato_maine_coon")
	p.nivel = 12
	# --- piezas: refinado y cartas en el mismo texto
	var pieza := Progresion.armar_pieza(CASCO, 3, ["carta_cuervo"])
	assert(pieza == CASCO + "|+3|carta_cuervo")
	assert(Progresion.refinado_de(pieza) == 3 and Progresion.cartas_de(pieza) == ["carta_cuervo"])
	assert(Progresion.base_de(pieza) == CASCO and Progresion.objeto(pieza).get("slot") == "casco")
	assert(Progresion.nombre_pieza(pieza).ends_with(" +3"))
	# bonos: cada nivel +10% (redondeado), igual que el servidor
	var b: Dictionary = Progresion.objeto(CASCO)["bonos"]
	var rb := Progresion.bonos_de(pieza)
	for s in b:
		var v := int(b[s])
		assert(int(rb[s]) == v + int(floor(v * 0.3 + 0.5)), "bono refinado de " + s)
	p.equipo["casco"] = pieza
	var sin := p.stats_totales()
	p.equipo["casco"] = CASCO + "|carta_cuervo"
	var con_base := p.stats_totales()
	for s in b:
		var k: String = Progresion.STAT_VIEJA.get(s, s)
		assert(int(sin[k]) - int(con_base[k]) == int(rb[s]) - int(b[s]), "stats_totales con refinado")
	# poner carta en una pieza refinada: el refinado queda antes de las cartas
	p.inventario = [Progresion.armar_pieza(CASCO, 2, [])]
	p.bolsa = {"carta_raton_ladron": 1, "mat_1_a": 200, "mat_1_esencia": 20}
	assert(p.poner_carta("inventario", 0, "carta_raton_ladron"))
	assert(p.inventario[0] == CASCO + "|+2|carta_raton_ladron")
	# costo: 10 x nivel x tramo de oro, 2 x nivel de comunes, esencia desde +6
	var c := Progresion.costo_refinar(CASCO + "|+5")
	assert(int(c["oro"]) == 60 and int(c["materiales"]["mat_1_a"]) == 12 and int(c["materiales"]["mat_1_esencia"]) == 1)
	assert(is_equal_approx(float(c["prob"]), 0.75))
	c = Progresion.costo_refinar(CASCO)
	assert(int(c["oro"]) == 10 and not c["materiales"].has("mat_1_esencia") and float(c["prob"]) == 1.0)
	assert(p.motivo_no_refinar(CASCO + "|+10") != "")
	# limpiar al cargar conserva el refinado
	assert(Progresion._limpiar_cartas(CASCO + "|+4|carta_raton_ladron|no_existe") == CASCO + "|+4|carta_raton_ladron")
	# --- Red sin conexión: refinar y sacar carta cobran el oro aquí
	Red.progreso = p
	Red.oro = 1000
	Red.sin_conexion = true
	var resultados := []
	Red.refinado.connect(func(d): resultados.append(d))
	assert(Red.refinar("inventario", 0))
	assert(p.inventario[0] == CASCO + "|+3|carta_raton_ladron" and Red.oro == 970 and p.cuantos("mat_1_a") == 194)
	assert(resultados.size() == 1 and bool(resultados[0]["ok"]) and int(resultados[0]["nivel"]) == 3)
	# hasta +10 (al fallar baja uno, nunca se rompe)
	seed(11)
	var vueltas := 0
	while Progresion.refinado_de(str(p.inventario[0])) < 10:
		p.bolsa["mat_1_a"] = 200
		p.bolsa["mat_1_esencia"] = 20
		Red.oro = 100000
		var antes := Progresion.refinado_de(str(p.inventario[0]))
		assert(Red.refinar("inventario", 0))
		var ahora := Progresion.refinado_de(str(p.inventario[0]))
		assert(ahora == antes + 1 or ahora == antes - 1)
		assert(Progresion.cartas_de(str(p.inventario[0])) == ["carta_raton_ladron"])
		vueltas += 1
		assert(vueltas < 2000)
	assert(not Red.refinar("inventario", 0), "+10 es el tope")
	Red.oro = 9
	p.inventario.append(CASCO)
	assert(not Red.refinar("inventario", 1) and p.inventario[1] == CASCO, "sin oro no refina")
	# sacar carta: 50 x tramo, la carta vuelve a la bolsa y la pieza conserva el refinado
	Red.oro = 120
	assert(Progresion.costo_sacar_carta(str(p.inventario[0]), 0) == 50)
	assert(Red.sacar_carta("inventario", 0, 0))
	assert(p.inventario[0] == CASCO + "|+10" and p.cuantos("carta_raton_ladron") == 1 and Red.oro == 70)
	Red.oro = 10
	p.inventario[0] = CASCO + "|+10|carta_raton_ladron"
	assert(not Red.sacar_carta("inventario", 0, 0), "sin oro no saca")
	# --- barra de carta: un normal pide 500 derrotas, un jefe 15
	assert(Progresion.derrotas_barra("normal") == 500 and Progresion.derrotas_barra("jefe") == 15)
	p.barras = {}
	var llena := false
	for i in 499:
		llena = p.sumar_barra("raton_ladron", "normal") or llena
	assert(not llena and p.barra("raton_ladron") > 0.99)
	assert(p.sumar_barra("raton_ladron", "normal") and not p.barras.has("raton_ladron"), "500 derrotas = carta")
	for i in 14:
		assert(not p.sumar_barra("cuervo", "jefe"))
	assert(p.sumar_barra("cuervo", "jefe"))
	assert(not p.sumar_barra("no_existe", "jefe"), "sin carta no hay barra")
	p.sumar_barra("raton_ladron", "normal")
	var copia := Progresion.nueva("gato_maine_coon", p.a_diccionario())
	assert(copia.barras == {"raton_ladron": 2} and copia.inventario[0] == p.inventario[0], "barras y refinado se guardan")
	copia.desde_diccionario({"nivel": 3, "barras": []})          # vacía puede llegar del servidor como lista
	assert(copia.barras.is_empty())
	# --- botín que sorteó el servidor (OP_BOTIN): la bolsa y la barra quedan como las tiene él, y avisa qué entró
	var avisos := []
	Red.botin_servidor.connect(func(cosas: Array, llenas: Array) -> void: avisos.append([cosas, llenas]))
	var rev := Red.revision_bolsa
	Red._al_botin({"cosas": [{"id": "mat_1_a", "n": 3}], "llenas": ["mat_1_b"], "bolsa": {"mat_1_a": 7, "mat_1_b": 999},
		"barras": {"raton_ladron": 0, "cuervo": 40}, "revision_bolsa": rev + 1})
	assert(p.cuantos("mat_1_a") == 7 and p.cuantos("mat_1_b") == 999 and Red.revision_bolsa == rev + 1)
	assert(not p.barras.has("raton_ladron") and int(p.barras["cuervo"]) == 40, "barras del servidor")
	assert(avisos.size() == 1 and avisos[0][0][0].id == "mat_1_a" and avisos[0][1] == ["mat_1_b"])
	Red._al_botin({"cosas": {}, "llenas": {}, "bolsa": {}, "barras": {}, "revision_bolsa": rev + 2})   # vacías como {}
	assert(avisos.size() == 2 and avisos[1][0].is_empty() and Red.revision_bolsa == rev + 2)
	# --- interfaz: ficha con Refinar y Sacar pagando, y el Libro de monstruos en la Forja
	add_child(hud)
	Red.oro = 500
	p.inventario = [CASCO + "|+4|carta_raton_ladron", CASCO]
	p.equipo = {}
	p.bolsa = {"mat_1_a": 30, "mat_1_esencia": 2}
	p.barras = {"raton_ladron": 640, "ardilla_bellotera": 120}
	hud.poner_progreso(p, null, "Guerrero", "gato_maine_coon")
	hud.abrir_progreso(2)
	var panel = hud.panel_progreso
	panel._sel_objeto = {"id": p.inventario[0], "de": "inventario", "indice": 0}
	panel._ranura = 0
	panel._redibujar()
	await get_tree().process_frame
	var ficha: Control = panel._contenido.get_node("FichaObjeto")
	var br: Button = ficha.get_node("BotonRefinar")
	assert(br.text == "Refinar a +5" and not br.disabled)
	assert(str(ficha.get_node("CostoRefinar").text).begins_with("50 oro"))
	var bs: Button = ficha.get_node("SacarCarta")
	assert(bs.text == "Sacar (50 oro)" and not bs.disabled)
	assert(panel._contenido.get_node("Inv_0").get_node("Refinado").text == "+4")
	await foto("ficha_refinado")
	seed(3)
	br.pressed.emit()
	await get_tree().process_frame
	assert(Progresion.refinado_de(str(p.inventario[0])) != 4 and Red.oro == 450)
	assert(str(panel._sel_objeto["id"]) == str(p.inventario[0]), "la ficha sigue en la pieza refinada")
	hud.abrir_progreso(4)
	panel._tramo = 1
	panel._contenido.get_node("LibroMonstruos").pressed.emit()
	await get_tree().process_frame
	var libro: Control = panel._contenido.get_node("VentanaLibro")
	var fila: Control = libro.get_node("Libro_raton_ladron")
	assert(fila != null)
	var textos := []
	for n in fila.get_children():
		if n is Label:
			textos.append(n.text)
	assert("Barra 64%" in textos and "de 500 derrotas" in textos, str(textos))
	await foto("libro_monstruos")
	libro.get_node("CerrarLibro").pressed.emit()
	await get_tree().process_frame
	assert(not panel._contenido.has_node("VentanaLibro"))
	print("OK botin ragnarok")
	get_tree().quit()


func foto(clave: String) -> void:
	for i in 10:
		await get_tree().process_frame
	var carpeta := OS.get_environment("FOTOGRAMAS")
	if carpeta != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta + "/" + clave + ".png")
