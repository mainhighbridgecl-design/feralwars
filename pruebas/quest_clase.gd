extends Node3D
## La quest «El arma que te elige» entera en el mundo de verdad, sin conexión: esperar el nivel 10, el capitán, las 3 armas prestadas del maestro contra
## el muñeco, la cacería, el juramento con sus dos confirmaciones y el sabio. RAZA=gato_siames, ELIGE=clerigo. FOTOGRAMAS=<carpeta> guarda fotos.
const Principal := preload("res://juego3d/escenas/principal3d.tscn")
const E := preload("res://juego3d/historia/estado_historia.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")

var fallas := 0
var juego: Node
var h: Node
var pj: Progresion
var n_foto := 0


func revisar(si: bool, que: String) -> void:
	if not si:
		fallas += 1
	print("  OK    " if si else "  FALLA ", que)


func espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func foto(nombre: String) -> void:
	var carpeta := OS.get_environment("FOTOGRAMAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	n_foto += 1
	get_viewport().get_texture().get_image().save_png("%s/q%02d_%s.png" % [carpeta, n_foto, nombre])


func ir_a(p: Vector3) -> void:
	juego.jugador.colocar(p)
	await espera(0.4)


func lugar(quien: String) -> Vector3:
	var n: Node3D = h._npcs[quien]["raiz"] if h._npcs.has(quien) else h._capital.vecinos[3]
	return n.global_position + n.global_basis.z.normalized() * 2.0


func leer_todo(que := "") -> void:
	var i := 0
	while not h._dialogo.abierto() and i < 200:
		i += 1
		await get_tree().process_frame
	await espera(1.0)
	while h._dialogo.abierto():
		h._dialogo._texto.visible_ratio = 1.0
		if que != "":
			await foto(que)
		h._dialogo._seguir()
		await get_tree().process_frame
	await espera(0.6)


func toca(nombre: String) -> bool:
	var b = h._elegir.find_child(nombre, true, false)
	if b == null or (b as Button).disabled:
		return false
	(b as Button).pressed.emit()
	return true


func _ready() -> void:
	var raza := OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_siames"
	var elige := OS.get_environment("ELIGE") if OS.get_environment("ELIGE") != "" else str(Clases.de_raza(raza)[1])
	var bando := "gatos" if raza.begins_with("gato") else "perros"
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	var prog := {"nivel": 9, "exp": 0, "stats": {"fuerza": 12}, "puntos_stat": Progresion.puntos_de_nivel(9) - 12, "puntos_habilidad": 9}
	Red.personaje = {"bando": bando, "raza": raza, "sexo": OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho", "nivel": 9, "oro": 0, "progreso": prog}
	E.marcar_visto()
	E.poner_paso(17)
	juego = Principal.instantiate()
	add_child(juego)
	pj = Red.progreso
	var arma := ""
	for o in Progresion.forja()["piezas"]:
		if pj.raza in o["razas"] and str(o["slot"]) == "arma" and str(o["rareza"]) == "normal" and int(o["nivel"]) <= 9:
			arma = str(o["id"])
	pj.equipo = {"arma": arma}
	pj.equipo_cambiado.emit()
	h = juego.get_node("Historia")
	var i := 0
	while not h._listo and i < 1200:
		i += 1
		await get_tree().process_frame
	revisar(h._listo, "la capital y sus personajes están")
	if not h._listo:
		get_tree().quit(1)
		return
	for m in ["Monstruos"]:                                  # que nadie moleste
		juego.get_node(m).process_mode = Node.PROCESS_MODE_DISABLED
	await espera(1.0)
	print("18. El llamado")
	revisar(str(h._mision()["id"]) == "llamado" and "Llega al nivel 10" in h._seg_objetivo.text, "antes del nivel 10 dice: " + h._seg_objetivo.text)
	revisar(not h._npcs["capitan"]["aviso"].visible, "el capitán todavía no llama")
	revisar(Red.clase("prestar", elige) != "", "antes del nivel 10 no se puede probar")
	pj.sumar_exp(Progresion.exp_para_nivel(9))
	await espera(0.8)
	revisar(pj.nivel == 10 and h._npcs["capitan"]["aviso"].visible, "al llegar al nivel 10, el capitán llama")
	await ir_a(lugar("capitan"))
	h._hablar()
	await leer_todo("capitan")
	await espera(1.0)
	print("19. Tres armas prestadas")
	revisar(str(h._mision()["id"]) == "prestadas", "sigue la de las armas prestadas")
	revisar(h._avisos_oficio.has(3) and h._avisos_oficio[3].visible, "el maestro llama")
	await ir_a(lugar("maestro"))
	revisar(h._cerca == "maestro" and h._boton.visible, "se puede hablar con el maestro: " + h._boton.text)
	h._hablar()
	await leer_todo("maestro")
	revisar(h._elegir.abierto(), "se abren las 3 clases")
	await espera(1.2)
	await foto("tres_armas")
	var lista := Clases.de_raza(raza)
	for k in 3:
		var id: String = lista[k]
		revisar(await _espera_abierto(), "la pantalla está abierta para probar " + id)
		revisar(toca("Elegir_" + id), "toma prestada: " + id)
		await espera(1.6)
		revisar(pj.prestada() and pj.clase_id == id and juego.jugador.clase_id == id and pj.equipo.has("arma"), "lleva la de %s: %s" % [id, pj.equipo.get("arma", "")])
		revisar(Clases.nombre(id) in juego._raza_clase(), "el HUD dice " + juego._raza_clase())
		revisar(not juego.jugador.control_externo, "vuelve a mandar el jugador")
		var mu: Node3D = juego.muneco
		await ir_a(mu.global_position + Vector3(0, 0, 1.3))
		var antes := E.cuenta()
		var ataques := 0
		while ataques < 6 and not _hizo(id, 0):
			ataques += 1
			juego.jugador.mirar_a(mu.global_position, 2.0)
			juego.jugador.atacar()
			await espera(0.35)
			if ataques == 1: await foto("golpe_" + id)
			await espera(0.9)
		if not _hizo(id, 0): _por_que()
		revisar(_hizo(id, 0), "le pegó al muñeco con %s (ataque %d)" % [id, ataques])
		for slot in 4:
			juego.lanzador.lanzar_slot(slot)
			await espera(0.5)
			for x in 20:                                      # las del Brujo se cargan un rato
				if _hizo(id, 1): break
				await espera(0.25)
				if x > 4 and not juego.lanzador.casteando(): break
			if _hizo(id, 1): break
		await foto("habilidad_" + id)
		if not _hizo(id, 1): _por_que()
		revisar(_hizo(id, 1), "usó una habilidad con %s (%d -> %d)" % [id, antes, E.cuenta()])
		if k == 0:
			await foto("seguimiento")
			print("   ", h._seg_objetivo.text.replace("\n", " | "))
		await espera(2.4)
	print("20. Un muñeco no muerde")
	await espera(1.0)
	revisar(str(h._mision()["id"]) == "cazar_prestada", "sigue la cacería: " + h._seg_objetivo.text)
	h._al_derrotar_monstruo("lobo_feroz")
	revisar(E.cuenta() == 0, "sin hablar con el maestro la cacería no cuenta")
	await ir_a(lugar("maestro"))
	h._hablar()
	await leer_todo()
	await _espera_abierto()
	revisar(toca("Elegir_" + elige), "se lleva la de " + elige)
	await espera(1.8)
	revisar(E.base() == 1 and pj.clase_id == elige, "a cazar: " + h._seg_objetivo.text)
	var datos: Dictionary = juego.get_node("Monstruos")._datos
	var chico := ""
	var grande := ""
	for t in datos:
		if int(datos[t].get("nivel", 0)) >= 8 and int(datos[t]["nivel"]) <= 11: grande = t
		elif int(datos[t].get("nivel", 0)) == 3: chico = t
	h._al_derrotar_monstruo(chico)
	revisar(E.cuenta() == 0, "uno de nivel 3 no cuenta (%s)" % chico)
	for k in 7: h._al_derrotar_monstruo(grande)
	await espera(0.5)
	revisar(E.cuenta() == 7 and "7 / 8" in h._seg_objetivo.text, "van 7: " + h._seg_objetivo.text)
	await foto("caza")
	h._al_derrotar_monstruo(grande)
	await espera(1.0)
	print("21. El juramento")
	revisar(str(h._mision()["id"]) == "juramento", "de vuelta con el capitán")
	await ir_a(lugar("capitan"))
	h._hablar()
	await leer_todo()
	await _espera_abierto()
	await espera(0.8)
	await foto("juramento")
	revisar(toca("Elegir_" + elige), "elige " + elige)
	await espera(0.3)
	await foto("confirmar_1")
	revisar(not pj.jurada and h._elegir.find_child("Confirmar1", true, false) != null, "pregunta la primera vez")
	revisar(toca("Volver"), "se puede arrepentir")
	await espera(0.3)
	toca("Elegir_" + elige)
	await espera(0.3)
	toca("Si")
	await espera(0.3)
	revisar(not pj.jurada and not toca("Si"), "la segunda pregunta espera un momento: no se jura por apretar dos veces")
	await foto("confirmar_2")
	await espera(1.4)
	revisar(toca("Si"), "lo jura")
	await espera(0.5)
	revisar(pj.jurada and pj.clase_id == elige and not pj.prestada(), "queda jurado como " + pj.clase())
	revisar(pj.puntos_stat == Progresion.puntos_de_nivel(pj.nivel) and pj.puntos_habilidad == pj.nivel, "todos sus puntos libres")
	revisar(arma in pj.inventario or pj.equipo["arma"] == arma, "conserva su arma de antes (puesta, si su clase también la usa)")
	await leer_todo("juramento_fin")
	await espera(1.2)
	print("22. Tinta buena")
	revisar(str(h._mision().get("id", "")) == "volver_tinta", "a contarle al sabio")
	revisar(Red.clase("jurar", lista[2]) != "" and Red.clase("prestar", lista[2]) != "", "la clase es para siempre: " + Red.clase("jurar", lista[2]))
	await ir_a(lugar("sabio"))
	h._hablar()
	await leer_todo("sabio")
	await espera(1.2)
	await foto("fin")
	revisar(h._mision().is_empty(), "termina la quest")
	revisar(h._cartel_texto.text == "Mishi, %s de %s" % [pj.clase(), E.texto("{capital}")], "el cartel: " + h._cartel_texto.text)
	# en otro equipo, con la clase ya jurada, las de elegir se dan por hechas
	h._p = 17
	E.poner_paso(17)
	await espera(2.0)
	revisar(str(h._mision().get("id", "")) == "volver_tinta", "ya jurado, no se la vuelven a pedir")
	print("QUEST DE LA CLASE: ", "OK" if fallas == 0 else "%d FALLAS" % fallas)
	get_tree().quit(1 if fallas > 0 else 0)


func _por_que() -> void:
	var j = juego.jugador
	var lz = juego.lanzador
	print("     en ", j.global_position, " y el muñeco en ", juego.muneco.global_position)
	print("     enfriamiento %.2f · control %s · casteando %s · puede atacar %s · objetivo %s · a %.2f · maná %.0f de %.0f · botones %s · enfriando %s · ko %s" % [j._enfriamiento, j.control_externo,
			lz.casteando(), j.puede_atacar_estados, j.elegir_objetivo(), j.global_position.distance_to(juego.muneco.global_position), lz.mana, lz.mana_max(), pj.activas, lz.enfriamientos.keys(), j.ko])


## ¿Ya quedó marcado? Con la última, la misión se cumple y las marcas parten de cero para la siguiente.
func _hizo(id: String, que: int) -> bool:
	return str(h._mision()["id"]) != "prestadas" or h._marcada(id, que)


func _espera_abierto() -> bool:
	for k in 240:
		if h._elegir.abierto():
			await espera(0.4)
			return true
		await get_tree().process_frame
	return false
