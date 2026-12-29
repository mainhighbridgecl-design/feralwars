extends "res://pruebas/maine_coon.gd"
## El Chamán del Mastín tibetano: que cada habilidad haga lo que dice su texto, con el jugador y el motor de verdad. Lo hace juego3d/habilidades/chaman.gd, y los números los pone
## herramientas/mastin_chaman_datos.py. Lo que decide el servidor se prueba en pruebas/lua.py (chaman_mastin).
##   PRUEBA=1 [SEXO=hembra]: revisa y termina; ella todavía es de vóxeles.
##   PRUEBA=1 HUD=/carpeta [MOVIL=1]: fotos de la pantalla de juego (el contador de caras, los botones) y del panel de habilidades.
##   PRUEBA=1 VER=/carpeta TOMAS="totem_de_agua:0.8:-30:20:9,...": fotos (habilidad : segundo : giro : altura : distancia de la cámara).
## Sin PRUEBA se juega como pruebas/maine_coon.tscn: WASD, J pega, 1 … 0, U, I, O, P, L las quince habilidades.

const Chaman := preload("res://juego3d/habilidades/chaman.gd")
const Mal := preload("res://juego3d/habilidades/recetas_maldicion.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
const Hud := preload("res://juego/hud/panel_progreso.gd")
const RAZA := "perro_mastin_tibetano"


class LanzaReloj extends Lanzador:       # el mismo reloj que los estados: la prueba corre más rápido que la vida
	func _ahora() -> float:
		return EstadosReloj.reloj


## Uno que recibe y anota: [segundo, cuánto]. Con `_t_telegr` hace de monstruo que ataca.
class Blanco extends Node3D:
	var radio := 0.4
	var golpes := []
	var datos := {"alto": 1.6, "rango": "normal"}
	var vida := 1.0e7
	var ko := false
	var reloj := 0.0
	var _t_telegr := -1.0
	var puede_atacar_estados := true
	var puede_mover_estados := true
	var mult_estados := 1.0
	var _modelo := Node3D.new()

	func _init(p: Vector3) -> void:
		position = p
		add_to_group("objetivo_combate")
		add_child(_modelo)
		var e := EstadosReloj.new()
		e.name = "Estados"
		e.objetivo = self
		add_child(e)

	func _process(dt: float) -> void:
		reloj += dt

	func recibir_golpe(d: int, _critico := false) -> void:
		golpes.append([reloj, d])
		vida -= d


class Amigo extends Node3D:
	var id := ""
	var vida := 1000.0
	var ko := false
	var radio := 0.4

	func _init(n: String, p: Vector3, v := 1000.0) -> void:
		id = n
		position = p
		vida = v
		add_to_group("aliado_combate")

	func vida_max() -> int:
		return 1000

	func poner_ko(si: bool) -> void:
		ko = si


var _hay := []


func _init() -> void:
	raza = RAZA
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Chamán"
	sexo = OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho"
	clase_ = "chaman"
	habs = ["totem_de_agua", "totem_de_fuego", "totem_de_tierra", "totem_de_tormenta", "gran_espiritu", "zorro_de_fuego", "yak_de_tierra", "ballena", "aguila_del_trueno", "estampida",
			"cuervo_en_la_cabeza", "vuelvete_raton", "sombra_clavada", "hilo_maldito", "ojos_de_la_lechuza"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Se_rasca", "Se_estira"]
	var ap: bool = Progresion.datos_raza("mastin_chaman").get("apagado", false)
	_ok(ap == ("perro_mastin_tibetano__chaman" in Vivo.clases_apagadas) or OS.get_environment("PRUEBA") == "", "los dos interruptores dicen lo mismo: el modelo y las habilidades (%s)" % ("apagado" if ap else "prendido"))
	Vivo.clases_apagadas = []
	Clases.prender_arbol("mastin_chaman")


func _id(h: String) -> String:
	return "mastin_chaman__" + h


func _mec(h: String) -> Dictionary:
	return actor.progreso.habilidad(_id(h))["mecanica"]


func _lanzar(h: String, con := true) -> void:
	lanza.ejecutar(actor, _id(h), _mec(h), not con)


## Deja el campo vacío, con él al centro mirando al frente (+Z).
func _limpio(caras := 0) -> void:
	Chaman.deja(actor)
	await _espera(0.1)
	for n in _hay:
		if is_instance_valid(n):
			n.free()
	_hay.clear()
	lanza.mejoras.clear()
	lanza.enfriamientos.clear()
	lanza.chaman = {"caras": caras}
	var e := Estados.si_hay(actor)
	e.quitar_malos()
	e.escudo_resto = 0.0
	actor.control_externo = false
	actor.poner_ko(false)
	actor.entrada = Vector2.ZERO
	actor.colocar(Vector3.ZERO)
	actor._angulo = 0.0
	actor.modelo.rotation.y = 0.0
	actor.vida = float(actor.vida_max())
	lanza.mana = lanza.mana_max()
	await _espera(0.15)


func _blanco(p: Vector3, datos := {}) -> Blanco:
	var b := Blanco.new(p)
	b.datos.merge(datos, true)
	arena.add_child(b)
	_hay.append(b)
	return b


func _amigo(n: String, p: Vector3, v := 1000.0) -> Amigo:
	var a := Amigo.new(n, p, v)
	arena.add_child(a)
	_hay.append(a)
	return a


func _tiene(o: Node3D, t: String) -> bool:
	return Estados.de(o).tiene(t)


func _pasivas(l: Array) -> void:
	for x in l:
		actor.progreso.rangos[_id(x)] = 1
	actor.progreso.pasivas = l.map(func(x: String) -> String: return _id(x))


func _suma(b: Blanco) -> int:
	return b.golpes.reduce(func(s: int, g: Array) -> int: return s + int(g[1]), 0)


## Planta uno y espera a que caiga.
func _planta(h: String) -> void:
	_lanzar(h)
	await _espera(0.62)


func _comprobar() -> void:
	if muneco != null:
		muneco.queue_free()
	var l := LanzaReloj.new()
	l.jugador = actor
	l.progreso = actor.progreso
	l.mundo = arena
	actor.lanzador = l
	add_child(l)
	lanza.queue_free()
	lanza = l
	_mirar(Vector3(0, 0.95, 0), 0.5, 0.2, 7.0)
	actor.progreso.nivel = 60
	await _espera(0.4)
	if OS.get_environment("VER") != "":
		await _ver(OS.get_environment("VER"), OS.get_environment("TOMAS"))
		get_tree().quit()
		return
	if OS.get_environment("HUD") != "":
		await _pantalla(OS.get_environment("HUD"))
		get_tree().quit()
		return
	print("El Chamán con esqueleto" if actor.vivo != null else "El Chamán de vóxeles")
	_datos()
	await _totem()
	await _elementos_()
	await _mezclas()
	await _animales()
	await _definitivas()
	await _maldiciones()
	await _pasivas_()
	await _de_otro()
	await _limpio()
	await _espera(3.0)
	_ok(_restos() == "", "no queda nada dando vueltas" + _restos())
	print("chaman_mastin: ", "OK" if fallos == 0 else "%d FALLAS" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _restos() -> String:
	var r := ""
	for n in get_tree().current_scene.get_children():
		if String(n.name).begins_with("Marca_") or String(n.name).begins_with("Totem"):
			r += " " + String(n.name)
	return r


func _ver(carpeta: String, tomas: String) -> void:
	letrero.hide()
	var i := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		await _limpio(3)
		for x in [_blanco(Vector3(0, 0, 3.6)), _blanco(Vector3(1.8, 0, 4.4)), _amigo("uno", Vector3(-1.8, 0, 1.4), 300)]:
			var caja := MeshInstance3D.new()
			caja.mesh = BoxMesh.new()
			caja.position.y = 0.6
			caja.scale = Vector3(0.6, 1.2, 0.6)
			(x._modelo if x is Blanco else x).add_child(caja)
		for h in q[0].split("+"):
			_lanzar(h)
			if h != q[0].split("+")[-1]:
				await _espera(1.0)
		await _espera(float(q[1]))
		_mirar(Vector3(0, 0.9, 1.6), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await _sacar("%s/%02d_%s_%s.jpg" % [carpeta, i, q[0].replace("+", "_y_"), q[1]])
		i += 1
		await _espera(1.6)


func _pantalla(carpeta: String) -> void:
	letrero.hide()
	var guion := load("res://juego/hud/hud.gd")
	guion.forzar_botones_celular = OS.get_environment("MOVIL") == "1"
	var hud: Node = load("res://juego/hud/hud.tscn").instantiate()
	add_child(hud)
	var p: Progresion = actor.progreso
	p.puntos_habilidad = 20
	for h in habs.slice(0, 12):
		p.rangos[_id(h)] = 1
	p.activas = [_id("totem_de_agua"), _id("zorro_de_fuego"), _id("aguila_del_trueno"), _id("estampida")]
	hud.poner_progreso(p, load("res://arte3d/vivos/perro_mastin_tibetano/retrato.png"), "Chamán", RAZA)
	hud.poner_jugador("Tenzin", "Chamán")
	hud.poner_vida(1920, 2400)
	hud.poner_mana(432, 500)
	hud.poner_exp(74, 100)
	hud.lanzador = lanza
	_mirar(Vector3(0, 0.9, 2.0), deg_to_rad(205), deg_to_rad(28), 9.0)
	_blanco(Vector3(0, 0, 5))
	await _espera(1.0)
	await _sacar(carpeta + "/1_nada.jpg")
	lanza.lanzar_slot(0)
	await _espera(1.4)
	lanza.lanzar_slot(1)
	await _espera(1.6)
	await _sacar(carpeta + "/2_una_cara_y_el_totem_plantado.jpg")
	lanza.chaman["caras"] = 3
	await _espera(0.2)
	await _sacar(carpeta + "/3_se_encienden.jpg")
	await _espera(1.0)
	await _sacar(carpeta + "/4_listas.jpg")
	lanza.lanzar_slot(3)
	await _espera(5.0)
	await _sacar(carpeta + "/5_duermen.jpg")
	hud.abrir_progreso(1)
	for x in [["totem_de_agua", 0, "6_panel_totem"], ["zorro_de_fuego", 1, "7_panel_zorro"], ["vuelvete_raton", 2, "8_panel_raton"], ["estampida", 1, "9_panel_estampida"], ["vuelta_del_otro_lado", 0, "10_panel_pasiva"]]:
		hud.panel_progreso._rama_vista = x[1]
		hud.panel_progreso._seleccion = _id(x[0])
		hud.panel_progreso._redibujar()
		await _espera(0.4)
		await _sacar(carpeta + "/%s.jpg" % x[2])


func _datos() -> void:
	print("los datos:")
	var p := Progresion.nueva(RAZA, {"nivel": 40, "clase": "chaman", "rangos": {"golden_retriever__totem_de_vida": 5, "golden_retriever__ola": 3}, "puntos_habilidad": 32, "activas": ["golden_retriever__ola", "", "", ""]})
	_ok(str(p.arbol()["id"]) == "mastin_chaman" and p.casa() == "golden_retriever" and p.clase() == "Chamán", "sus habilidades son las suyas; el arma y la ropa, las de su clase")
	_ok(p.puntos_habilidad == 40 and p.rangos.is_empty() and p.activas[0] == "", "los puntos que tenía en las de antes le vuelven (%d de 40)" % p.puntos_habilidad)
	var otro := Progresion.nueva("perro_golden_retriever", {"clase": "chaman"})
	var labrador := Progresion.nueva("perro_labrador", {"clase": "chaman"})
	_ok(str(otro.arbol()["id"]) == "golden_retriever" and str(labrador.arbol()["id"]) == "golden_retriever", "el Golden y el Labrador siguen con las suyas")
	var prest := Clases.prestado("chaman", 30, "mastin_tibetano")
	p.rangos = prest["rangos"]
	_ok(p.arbol_valido() and (prest["activas"] as Array).all(func(a) -> bool: return str(a).begins_with("mastin_chaman__")), "el prestado de la misión trae un árbol válido: %s" % str(prest["activas"]))
	var falta := []
	for rama in p.arbol()["ramas"]:
		for h in rama["habilidades"]:
			var tipo := "pasiva" if h["tipo"] == "pasiva" else "habilidad"
			if not ResourceLoader.exists("res://arte/hud/%s_%s.png" % [tipo, h["dibujo"]]):
				falta.append(h["dibujo"])
			if h["tipo"] == "activa" and (Hud.efecto_en_rango(h, 2) == "" or Hud.efecto_en_rango(h, 1) == Hud.efecto_en_rango(h, 5)):
				falta.append("números de " + str(h["nombre"]))
			if h["tipo"] == "activa" and actor.vivo != null:
				actor.vivo._que = 0
				actor.vivo._clip = ""
				actor.vivo.habilidad(str(h["id"]))
				if actor.vivo._clip == "":
					falta.append("gesto de " + str(h["nombre"]))
	_ok(falta.is_empty(), "todas tienen su dibujo, sus números y su gesto %s" % str(falta))
	for x in ["vuelta_del_otro_lado", "paso_de_espiritu", "maldicion_sobre_maldicion"]:
		var t := str(Progresion.habilidad_de(_id(x))["texto"])
		_ok(Progresion.numero_corto(Progresion.valor_pasiva_en(x, 1)) + "%" in t, "el número de «%s» es el de su texto" % x)


func _totem() -> void:
	print("el tótem va y vuelve:")
	await _limpio()
	var p: Progresion = actor.progreso
	p.activas = [_id("totem_de_agua"), _id("totem_de_tierra"), _id("zorro_de_fuego"), _id("estampida")]
	for a in p.activas:
		p.rangos[a] = 1
	var b := _blanco(Vector3(0, 0, 6))
	var lado := _blanco(Vector3(4.5, 0, 2))
	var mana: float = lanza.mana
	_ok(lanza.lanzar_slot(0), "lo planta")
	var gasto: float = mana - lanza.mana
	await _espera(0.3)
	_ok(not lanza.lanzar_slot(0) and not lanza.lanzar_slot(1), "mientras va por el aire no se le puede pedir nada")
	await _espera(0.35)
	var t = Chaman.totem_de(actor)
	_ok(t != null and absf(t.lugar.z - 4.9) < 0.4, "queda a los pies del enemigo (%s)" % str(t.lugar if t != null else null))
	if actor.vivo != null:
		_ok(actor.vivo._esq.get_bone_pose_scale(actor.vivo._h["Mandoble"]).x < 0.01, "y en la mano ya no lo tiene")
	_ok(gasto > 5.0 and lanza.enfriamientos.has(_id("totem_de_agua")) and lanza.vuelve_slot(0) and lanza.enfriamiento_slot(0)[0] == 0.0, "gasta su maná y su espera, y el botón queda listo para llamarlo")
	mana = lanza.mana
	_ok(lanza.lanzar_slot(1), "otro tótem: le cambia el elemento")
	await _espera(0.3)
	_ok(Chaman.totem_de(actor) == t and t.elem == "tierra" and lanza.vuelve_slot(1) and not lanza.vuelve_slot(0), "ahí mismo, y ahora lo llama el otro botón")
	_ok(not lanza.lanzar_slot(0), "el de agua está recargando")
	mana = lanza.mana
	var iban: int = b.golpes.size()
	_ok(lanza.lanzar_slot(1), "lo llama")
	_ok(lanza.mana >= mana - 0.01, "gratis")
	await _espera(1.5)
	_ok(Chaman.totem_de(actor) == null and not actor.has_meta("totem"), "le vuelve a la mano")
	if actor.vivo != null:
		_ok(actor.vivo._esq.get_bone_pose_scale(actor.vivo._h["Mandoble"]).x > 0.99, "y lo tiene de nuevo")
	_ok(b.golpes.size() == iban and lado.golpes.is_empty(), "al que está detrás del tótem no lo cruza, y al del costado tampoco")
	_ok(not lanza.lanzar_slot(1), "el de tierra también quedó recargando")
	await _limpio()
	var L := []
	for x in [Vector3(-2, 0, 4), Vector3(2, 0, 4.4), Vector3(0, 0, 6.6), Vector3(9, 0, 5)]:
		L.append(_blanco(x))
	await _planta("totem_de_agua")
	t = Chaman.totem_de(actor)
	_ok(t.lugar.distance_to(Vector3(0, 0, 5)) < 0.7 and L.slice(0, 3).all(func(x: Blanco) -> bool: return _tiene(x, "mojado")) and not _tiene(L[3], "mojado"), "con varios juntos, cae en el medio de ellos (%s)" % str(t.lugar))
	await _limpio()
	_lanzar("totem_de_fuego")
	await _espera(0.7)
	actor.colocar(Vector3(0, 0, -24))
	await _espera(1.6)
	_ok(not actor.has_meta("totem"), "si se va muy lejos, vuelve solo")
	await _limpio()
	_lanzar("totem_de_agua")
	await _espera(12.6 + 1.2)
	_ok(not actor.has_meta("totem"), "y a los 12 segundos también")


func _elementos_() -> void:
	print("lo que hace cada tótem:")
	await _limpio()
	var b := _blanco(Vector3(0, 0, 3))
	var lejos := _blanco(Vector3(0, 0, 12))
	actor.vida = actor.vida_max() * 0.4
	await _planta("totem_de_agua")
	_ok(_tiene(b, "mojado") and not _tiene(lejos, "mojado"), "agua: moja al que está cerca")
	var v0: float = actor.vida
	await _espera(3.0)
	var sube: float = (actor.vida - v0) / actor.vida_max() * 100.0
	_ok(sube > 9.0 and sube < 24.0, "agua: lo cura de a poco (%.1f%% en 3 s)" % sube)
	v0 = actor.vida
	_lanzar("totem_de_agua")
	await _espera(1.3)
	sube = (actor.vida - v0) / actor.vida_max() * 100.0
	_ok(sube > 9.0 and sube < 20.0, "agua: y al volver, un golpe de cura (%.1f%%)" % sube)

	await _limpio()
	b = _blanco(Vector3(0, 0, 3))
	await _planta("totem_de_fuego")
	_ok(lanza.mejora_valor("arde") >= 25.0, "fuego: le enciende los golpes")
	lanza.al_atacar(b, 100)
	_ok(_tiene(b, "quemado"), "fuego: y el que los recibe se quema")
	var c := _blanco(Vector3(0, 0, 1.2))
	_lanzar("totem_de_fuego")
	await _espera(0.9)
	c.golpes.clear()
	await _espera(3.4)
	var fuertes: int = c.golpes.filter(func(g: Array) -> bool: return g[1] > lanza._poder() * 0.2).size()      # lo demás es que se quema
	_ok(fuertes >= 5 and fuertes <= 7, "fuego: el camino le sigue pegando al que se queda ahí (%d veces)" % fuertes)
	_ok(lanza.mejora_valor("arde") == 0.0, "fuego: sin el tótem, los golpes ya no queman")

	await _limpio()
	b = _blanco(Vector3(0, 0, 7.6))
	await _planta("totem_de_tierra")
	_ok(Estados.de(actor).escudo_resto <= 0.0, "tierra: lejos del tótem no hay escudo")
	var L := []
	for x in [Vector3(0.3, 0, 5.6), Vector3(-0.3, 0, 4.4), Vector3(0.2, 0, 3.0), Vector3(3.4, 0, 3.0)]:
		L.append(_blanco(x))
	_lanzar("totem_de_tierra")
	await _espera(1.5)
	_ok(L.slice(0, 3).all(func(x: Blanco) -> bool: return x.position.length() < 2.9 and x.golpes.size() == 1), "tierra: al volver los trae arrastrando (quedan a %s)" % str(L.map(func(x: Blanco) -> String: return "%.1f" % x.position.length())))
	_ok(L[3].golpes.is_empty() and L[3].position.distance_to(Vector3(3.4, 0, 3.0)) < 0.1 and b.golpes.is_empty(), "tierra: al del costado y al que quedó atrás, no")
	await _limpio()
	b = _blanco(Vector3(0, 0, 3))
	await _planta("totem_de_tierra")
	var esc: float = Estados.de(actor).escudo_resto / actor.vida_max() * 100.0
	_ok(esc > 9.0 and esc < 11.5, "tierra: escudo de piedra (%.1f%% de su vida)" % esc)
	var c2 := _blanco(Vector3(0, 0, 4))
	var viejo = actor.get_meta("totem")
	lanza.ejecutar(actor, _id("totem_de_fuego"), _mec("totem_de_fuego"), false, Vector3(0, 0, 1), Vector3(0, 0, 5), 1)
	await _espera(0.7)
	_ok(actor.has_meta("totem") and is_instance_valid(viejo) and actor.get_meta("totem") == viejo and c2.golpes.is_empty(), "y nunca hay dos: es el mismo, con otro elemento")

	await _limpio()
	b = _blanco(Vector3(0, 0, 3))
	c = _blanco(Vector3(1.4, 0, 2.2))
	await _planta("totem_de_tormenta")
	await _espera(5.6)
	_ok(b.golpes.size() + c.golpes.size() in [5, 6, 7] and absi(b.golpes.size() - c.golpes.size()) <= 1, "tormenta: un rayo por segundo, repartidos (%d y %d)" % [b.golpes.size(), c.golpes.size()])
	b.position = Vector3(0, 0, 1.0)
	_lanzar("totem_de_tormenta")
	await _espera(0.9)
	_ok(_tiene(b, "aturdido"), "tormenta: al volver aturde al que cruza")


func _mezclas() -> void:
	print("las seis mezclas:")
	var con := {"corriente": ["totem_de_agua", "aguila_del_trueno"], "barro": ["totem_de_agua", "yak_de_tierra"], "vapor": ["totem_de_agua", "zorro_de_fuego"], "lava": ["totem_de_fuego", "yak_de_tierra"],
			"estallido": ["totem_de_fuego", "aguila_del_trueno"], "iman": ["totem_de_tormenta", "yak_de_tierra"]}
	var deja := {"corriente": "paralizado", "barro": "enredado", "vapor": "cegado", "estallido": "elevado", "iman": "aturdido"}
	for m: String in con:
		await _limpio()
		var b := _blanco(Vector3(2.4, 0, 5.6))                       # adentro de la mezcla, y fuera del camino de los animales
		var lejos := _blanco(Vector3(0, 0, 20))
		var guia := _blanco(Vector3(0, 0, 5.4))
		await _planta(con[m][0])
		b.golpes.clear()
		_lanzar(con[m][1])
		var vio := false
		for i in 40:
			await _espera(0.05)
			vio = vio or not deja.has(m) or _tiene(b, deja[m])
		if m == "lava":
			await _espera(2.6)
		_ok(vio and b.golpes.size() >= 1 and lejos.golpes.is_empty() and Chaman.caras(lanza) == 1, "%s: %d golpes%s, y enciende una cara" % [m, b.golpes.size(), (" y queda " + deja[m]) if deja.has(m) else ""])
		if m == "iman":
			_ok(b.position.distance_to(Chaman.totem_de(actor).lugar) < 1.6, "iman: lo trae al medio (%s)" % str(b.position))
		if m == "lava":
			var hierve: int = b.golpes.filter(func(g: Array) -> bool: return g[1] < lanza._poder() * 0.6).size()      # el otro es el del yak
			_ok(hierve == 7, "lava: hierve siete veces (%d)" % hierve)
		guia.position.x = 9.0
	await _limpio()
	var cerca := _blanco(Vector3(0, 0, 4))
	var mojado := _blanco(Vector3(5.6, 0, 7.6))
	var seco := _blanco(Vector3(-5.6, 0, 7.6))
	Estados.de(mojado).aplicar("mojado", 9.0)
	await _planta("totem_de_agua")
	_lanzar("aguila_del_trueno")
	await _espera(1.3)
	_ok(mojado.golpes.size() == 1 and seco.golpes.is_empty() and cerca.golpes.size() >= 2, "la corriente alcanza al mojado que ya se había alejado, y al seco no")
	await _limpio()
	var g := _blanco(Vector3(0, 0, 4))
	_lanzar("ballena")
	await _espera(1.6)
	var normal: int = _suma(g)
	await _limpio()
	g = _blanco(Vector3(0, 0, 4))
	await _planta("totem_de_agua")
	g.golpes.clear()
	seed(7)
	_lanzar("ballena")
	await _espera(1.6)
	_ok(Chaman.caras(lanza) == 0 and _suma(g) > normal * 0.95, "el mismo elemento dos veces: gigante, y no enciende caras (%d contra %d)" % [_suma(g), normal])


func _animales() -> void:
	print("los animales:")
	await _limpio()
	var L := [_blanco(Vector3(0, 0, 3)), _blanco(Vector3(2.5, 0, 5)), _blanco(Vector3(-1.5, 0, 7)), _blanco(Vector3(0, 0, 9.5))]
	_lanzar("zorro_de_fuego")
	await _espera(2.2)
	var dio := L.filter(func(x: Blanco) -> bool: return not x.golpes.is_empty())
	_ok(dio.size() == 3 and dio.all(func(x: Blanco) -> bool: return _tiene(x, "quemado")) and L[0] in dio, "el zorro salta a tres y los deja quemándose (%d)" % dio.size())
	await _limpio()
	L = [_blanco(Vector3(0, 0, 3)), _blanco(Vector3(0.6, 0, 7)), _blanco(Vector3(4, 0, 5)), _blanco(Vector3(0, 0, -3))]
	_lanzar("yak_de_tierra")
	await _espera(1.8)
	_ok(L[0].golpes.size() == 1 and L[1].golpes.size() == 1 and L[2].golpes.is_empty() and L[3].golpes.is_empty() and L[0].position.z > 3.8, "el yak choca a los del camino una vez, y los empuja (%.1f)" % L[0].position.z)
	await _limpio()
	L = [_blanco(Vector3(0, 0, 5)), _blanco(Vector3(2, 0, 6)), _blanco(Vector3(0, 0, 11))]
	actor.vida = actor.vida_max() * 0.5
	var v0: float = actor.vida
	_lanzar("ballena")
	await _espera(1.7)
	_ok(L[0].golpes.size() == 1 and L[1].golpes.size() == 1 and L[2].golpes.is_empty() and _tiene(L[0], "mojado"), "la ballena les cae encima y los moja")
	_ok(actor.vida - v0 < actor.vida_max() * 0.04, "a él, que está lejos de donde cae, no lo cura")
	await _limpio()
	actor.vida = actor.vida_max() * 0.5
	v0 = actor.vida
	_lanzar("ballena")
	await _espera(1.7)
	var sube: float = (actor.vida - v0) / actor.vida_max() * 100.0
	_ok(sube > 11.0 and sube < 22.0, "sin enemigos, cae sobre el que esté peor y lo cura (%.1f%%)" % sube)
	await _limpio()
	var b := _blanco(Vector3(0, 0, 6))
	_lanzar("aguila_del_trueno")
	await _espera(0.5)
	b.position.x = 1.5                                               # camina mientras baja: lo sigue
	await _espera(0.7)
	_ok(b.golpes.size() == 1 and _tiene(b, "aturdido"), "el águila lo encuentra aunque camine, y lo aturde")


func _definitivas() -> void:
	print("las definitivas:")
	await _limpio(2)
	var p: Progresion = actor.progreso
	p.activas = [_id("estampida"), _id("gran_espiritu"), _id("ojos_de_la_lechuza"), _id("aguila_del_trueno")]
	for a in p.activas:
		p.rangos[a] = 1
	var L := [_blanco(Vector3(0, 0, 4)), _blanco(Vector3(2.2, 0, 8)), _blanco(Vector3(6, 0, 6)), _blanco(Vector3(0, 0, -5))]
	_ok(not lanza.lanzar_slot(0), "con dos caras no sale")
	Chaman.suma_cara(lanza)
	_ok(Chaman.caras(lanza) == 3 and lanza.lanzar_slot(0), "con tres, sí")
	_ok(Chaman.caras(lanza) == 0 and Chaman.duermen(lanza) > 14.0, "y las gasta: ahora duermen")
	Chaman.suma_cara(lanza)
	_ok(Chaman.caras(lanza) == 0, "dormidas no se encienden")
	await _espera(2.6)
	_ok(L[0].golpes.size() >= 4 and L[1].golpes.size() >= 4 and L[2].golpes.is_empty() and L[3].golpes.is_empty(), "la estampida les da cuatro veces a los de adelante (%d y %d)" % [L[0].golpes.size(), L[1].golpes.size()])
	await _limpio(3)
	var b := _blanco(Vector3(0, 0, 5))
	await _planta("totem_de_agua")
	b.golpes.clear()
	_lanzar("estampida")
	await _espera(3.6)
	_ok(b.golpes.size() >= 7, "con el tótem plantado, además reacciona con los otros tres (%d golpes)" % b.golpes.size())
	_ok(Chaman.caras(lanza) == 0, "y esas mezclas no encienden caras")

	await _limpio(3)
	var caido := _amigo("caido", Vector3(2, 0, 2))
	caido.ko = true
	var lejos := _amigo("lejos", Vector3(0, 0, 14))
	lejos.ko = true
	_lanzar("gran_espiritu")
	await _espera(1.4)
	_ok(not caido.ko and lejos.ko, "el Gran espíritu levanta al caído que está cerca")
	_ok(lanza.mejora_valor("sin_ko") > 0.0, "y protege a los suyos")
	actor.vida = 50.0
	actor.recibir_danio(100000, null)
	_ok(actor.vida >= 1.0 and not actor.ko, "ni con un golpe enorme cae")
	await _espera(4.0)
	_ok(lanza.mejora_valor("sin_ko") == 0.0, "por unos segundos, nada más")


func _maldiciones() -> void:
	print("las maldiciones:")
	await _limpio()
	actor.progreso.pasivas = []
	var b := _blanco(Vector3(0, 0, 4))
	_lanzar("cuervo_en_la_cabeza")
	await _espera(1.2)
	_ok(_tiene(b, "cuervo") and b.golpes.size() == 1, "el cuervo se le para encima")
	await _espera(1.0)
	_ok(b.golpes.size() == 1, "si no ataca, no lo pica")
	for i in 3:
		b._t_telegr = 0.1
		await _espera(0.4)
		b._t_telegr = -1.0
		await _espera(0.7)
	_ok(b.golpes.size() == 4, "ataca tres veces: tres picotazos (%d)" % (b.golpes.size() - 1))
	await _espera(5.0)
	b.golpes.clear()
	b._t_telegr = 0.1
	await _espera(0.5)
	_ok(not _tiene(b, "cuervo") and b.golpes.is_empty(), "a los 8 segundos se va")

	await _limpio()
	b = _blanco(Vector3(0, 0, 4))
	_lanzar("vuelvete_raton")
	await _espera(0.8)
	_ok(_tiene(b, "raton") and not b.puede_atacar_estados and b.puede_mover_estados and not b._modelo.visible, "de ratón camina, pero no ataca, y no se ve el de antes")
	await _espera(3.0)
	_ok(not _tiene(b, "raton") and b.puede_atacar_estados and b._modelo.visible, "a los 3 segundos vuelve a ser él")
	_lanzar("vuelvete_raton")
	await _espera(0.9)
	b.golpes.clear()
	var z0: float = b.position.z
	_lanzar("yak_de_tierra")
	var subio := false
	for i in 30:
		await _espera(0.05)
		subio = subio or _tiene(b, "elevado")
	_ok(subio and b.golpes.size() == 1 and b.position.z > z0 + 3.0, "el yak lo patea como pelota (%.1f bloques)" % (b.position.z - z0))
	await _limpio()
	var jefe := _blanco(Vector3(0, 0, 4), {"rango": "jefe", "alto": 4.0})
	_lanzar("vuelvete_raton")
	await _espera(0.8)
	_ok(not _tiene(jefe, "raton") and _tiene(jefe, "debilitado") and jefe._modelo.visible, "a un jefe no lo cambia: lo deja más débil")

	await _limpio()
	b = _blanco(Vector3(0, 0, 4))
	_lanzar("sombra_clavada")
	await _espera(1.0)
	_ok(_tiene(b, "clavado") and b.golpes.size() == 3, "tres clavos (%d)" % b.golpes.size())
	var mas := 0.0
	var mareo := false
	for i in 150:                                                    # corre siempre hacia el mismo lado
		if Estados.de(b).puede_mover():
			b.position += Vector3(1, 0, 0) * 3.5 / 60.0
		await _espera(1.0 / 60.0)
		mas = maxf(mas, b.position.distance_to(Vector3(0, 0, 4)))
		mareo = mareo or _tiene(b, "aturdido")
	_ok(mas < 3.2 and mareo, "corriendo no pasa de %.1f bloques, y la sombra lo trae de vuelta" % mas)
	await _espera(4.5)
	_ok(not _tiene(b, "clavado"), "después queda libre")

	await _limpio()
	var L := [_blanco(Vector3(0, 0, 4)), _blanco(Vector3(3, 0, 5)), _blanco(Vector3(-3, 0, 5)), _blanco(Vector3(0, 0, 8)), _blanco(Vector3(1, 0, 9.5))]
	_lanzar("hilo_maldito")
	await _espera(1.0)
	var con := L.filter(func(x: Blanco) -> bool: return _tiene(x, "hilo"))
	_ok(con.size() == 4, "ata a cuatro (%d)" % con.size())
	for x in L:
		x.golpes.clear()
	var ctx := {"id": _id("aguila_del_trueno"), "mec": {}, "quien": actor, "solo_visual": false, "lanzador": lanza}
	Chaman.golpea(lanza, ctx, [con[0]], 100.0)
	var d: int = con[0].golpes[0][1]
	_ok(con.slice(1).all(func(x: Blanco) -> bool: return x.golpes.size() == 1 and absf(x.golpes[0][1] - d * 0.35) <= 1.0), "lo que le hacen a uno les llega a los otros (%d y %d)" % [d, con[1].golpes[0][1] if not con[1].golpes.is_empty() else 0])
	_ok(L.filter(func(x: Blanco) -> bool: return not x in con).all(func(x: Blanco) -> bool: return x.golpes.is_empty()), "al que no está atado, no")

	await _limpio()
	b = _blanco(Vector3(0, 0, 4))
	var uno := _blanco(Vector3(3, 0, 5))
	_lanzar("cuervo_en_la_cabeza")
	await _espera(1.1)
	_ok(Chaman.caras(lanza) == 0, "una maldición sola no enciende nada")
	_lanzar("sombra_clavada")
	await _espera(0.9)
	_ok(Chaman.cuantas(b, actor) == 2 and Chaman.caras(lanza) == 1, "la segunda distinta en el mismo enemigo enciende una cara")
	_lanzar("sombra_clavada")
	await _espera(0.9)
	_ok(Chaman.caras(lanza) == 1, "repetir la misma, no")
	_lanzar("vuelvete_raton")
	await _espera(0.8)
	_ok(Chaman.cuantas(b, actor) == 3 and Chaman.caras(lanza) == 2, "y la tercera, otra")
	Estados.de(uno).aplicar("hilo", 8.0, 0.0, Vector3.ZERO, actor)
	b.golpes.clear()
	uno.golpes.clear()
	lanza.chaman["caras"] = 3
	_lanzar("ojos_de_la_lechuza")
	await _espera(2.0)
	_ok(b.golpes.size() == 3 and uno.golpes.size() == 1 and Chaman.cuantas(b, actor) == 0 and Chaman.cuantas(uno, actor) == 0, "la lechuza las revienta: un golpe por cada una (%d y %d)" % [b.golpes.size(), uno.golpes.size()])
	_ok(_suma(b) > _suma(uno) * 3.6, "y con más encima duele más (%d y %d)" % [_suma(b), _suma(uno)])
	lanza.chaman = {"caras": 3}
	_ok(Chaman.puede(lanza, _id("ojos_de_la_lechuza"), _mec("ojos_de_la_lechuza"), false) == -1, "sin nadie maldito no se gasta")


func _pasivas_() -> void:
	print("las pasivas:")
	await _limpio()
	_pasivas(["vuelta_del_otro_lado"])
	var perdio := [0]
	actor.derrotado.connect(func() -> void: perdio[0] += 1)
	var b := _blanco(Vector3(0, 0, 1.6))
	actor.vida = 30.0
	actor.recibir_danio(100000, b)
	_ok(actor.ko and perdio[0] == 0, "cae, pero no pierde")
	await _espera(1.0)
	actor.recibir_danio(100000, b)
	await _espera(1.2)
	var con: float = actor.vida / actor.vida_max() * 100.0
	_ok(not actor.ko and con > 34.0 and con < 38.0 and perdio[0] == 0, "y se levanta solo con %.0f%% de su vida" % con)
	_ok(b.golpes.size() == 1 and b.position.z > 2.4, "al volver aparta al que tenía encima")
	await _espera(1.2)
	actor.vida = 30.0
	actor.recibir_danio(100000, b)
	_ok(actor.ko and perdio[0] == 1, "la segunda vez seguida, no")
	await _limpio()
	_pasivas(["paso_de_espiritu"])
	actor.vida = actor.vida_max() * 0.30
	await _espera(0.1)
	_ok(lanza.mult_movimiento() > 1.4 and absf(Chaman.al_recibir(lanza, 100.0) - 50.0) < 0.1, "con poca vida se vuelve luz: más rápido, y le hacen la mitad")
	await _espera(4.3)
	_ok(lanza.mult_movimiento() < 1.05 and Chaman.al_recibir(lanza, 100.0) > 99.0, "a los 4 segundos se le pasa, y no vuelve a empezar enseguida")
	await _limpio()
	_pasivas(["maldicion_sobre_maldicion"])
	b = _blanco(Vector3(0, 0, 4))
	_ok(is_equal_approx(Chaman.mult(lanza, b), 1.0), "sin maldiciones, le hace lo de siempre")
	for t in ["cuervo", "hilo", "clavado"]:
		Estados.de(b).aplicar(t, 5.0, 9.0, b.position, actor)
	_ok(absf(Chaman.mult(lanza, b) - 1.18) < 0.001, "con tres encima, 18%% más (%.2f)" % Chaman.mult(lanza, b))
	_pasivas([])


## En la pantalla de otro: se ve todo, a los monstruos les quedan los estados, y nadie recibe daño de más.
func _de_otro() -> void:
	print("en la pantalla de los demás:")
	await _limpio(3)
	actor.colocar(Vector3(0, 0, -12))
	var r := Remoto.new()
	arena.add_child(r)
	r.iniciar({"id": "otro", "nombre": "Otro", "bando": "perros", "raza": RAZA, "clase": "chaman", "sexo": sexo, "x": 0, "y": 0, "z": 0, "a": 0.0, "vida": 900, "vm": 2000, "eq": {"arma": "epico", "armadura": "epico"}}, "perros", control)
	_hay.append(r)
	await _espera(0.3)
	_ok((r.vivo != null) == (actor.vivo != null), "el otro es el mismo Mastín")
	var b := _blanco(Vector3(0, 0, 5))
	var c := _blanco(Vector3(1.6, 0, 5.6))
	var ve := func(h: String, p: Vector3, v: int) -> void: lanza.ejecutar(r, _id(h), _mec(h), true, Vector3(0, 0, 1), p, v)
	ve.call("totem_de_agua", Vector3(0, 0, 4), 1)
	await _espera(0.9)
	_ok(Chaman.totem_de(r) != null and Chaman.totem_de(actor) == null and _tiene(b, "mojado"), "planta el suyo, y moja")
	ve.call("aguila_del_trueno", Vector3(0, 0, 4), Chaman.MEZCLAS.find("corriente"))
	await _espera(1.2)
	_ok(_tiene(b, "paralizado"), "la mezcla le deja su estado al monstruo")
	ve.call("totem_de_tormenta", Vector3(0, 0, 4), 2)
	await _espera(0.6)
	_ok(Chaman.totem_de(r) != null and Chaman.totem_de(r).elem == "rayo", "le cambia el elemento")
	ve.call("totem_de_tormenta", Vector3(0, 0, 4), 3)
	await _espera(1.3)
	_ok(not r.has_meta("totem"), "y lo llama de vuelta")
	ve.call("cuervo_en_la_cabeza", b.position, 0)
	ve.call("sombra_clavada", b.position, 0)
	ve.call("hilo_maldito", b.position, 0)
	await _espera(1.3)
	_ok(Chaman.cuantas(b, r) == 3 and Chaman.cuantas(c, r) == 1, "las maldiciones se ven (%d y %d)" % [Chaman.cuantas(b, r), Chaman.cuantas(c, r)])
	b._t_telegr = 0.2
	await _espera(0.5)
	ve.call("vuelvete_raton", b.position, 0)
	await _espera(0.8)
	ve.call("ojos_de_la_lechuza", b.position, 0)
	await _espera(2.0)
	_ok(Chaman.cuantas(b, r) == 0, "la lechuza las revienta")
	for h in ["zorro_de_fuego", "yak_de_tierra", "ballena", "estampida", "gran_espiritu"]:
		ve.call(h, Vector3(0, 0, 5), 0)
		await _espera(0.5)
	await _espera(2.5)
	_ok(b.golpes.is_empty() and c.golpes.is_empty(), "y en todo eso no hizo daño acá (%d y %d)" % [b.golpes.size(), c.golpes.size()])
	_ok(Chaman.caras(lanza) == 3, "ni tocó mis caras")
	lanza.ejecutar(r, _id("vuelta_del_otro_lado"), Progresion.habilidad_de(_id("vuelta_del_otro_lado"))["mecanica"], true, Vector3(0, 0, 1), Vector3(0, 0, 1), 0)
	r.actualizar({"id": "otro", "raza": RAZA, "clase": "chaman", "x": 0, "y": 0, "z": 0, "vida": 1, "vm": 2000, "ko": false})
	_ok(r.ko, "si cae y vuelve, también se ve")
	await _espera(2.2)
	r.poner_ko(false)
	_ok(not r.ko, "y se levanta")
	# a mí, de otro: lo que llega por la red
	var enemigo := Estados.de(actor)
	Estados.desde_red = true
	enemigo.aplicar("raton", 3.0, 0.0, Vector3.ZERO, r)
	Estados.desde_red = false
	_ok(enemigo.tiene("raton") and not actor.puede_atacar_estados, "si me vuelven ratón, no puedo atacar")
	await _espera(2.3)
	_ok(not enemigo.tiene("raton") and actor.modelo.visible, "entre jugadores dura como mucho 2 segundos")
	enemigo.quitar_malos()
	Estados.desde_red = true
	enemigo.aplicar("clavado", 6.0, 2.4, actor.global_position, r)
	Estados.desde_red = false
	var ancla: Vector3 = actor.global_position
	var mas := 0.0
	for i in 120:
		actor.entrada = Vector2(1, 0)
		await _espera(1.0 / 60.0)
		mas = maxf(mas, actor.global_position.distance_to(ancla))
	actor.entrada = Vector2.ZERO
	_ok(mas > 1.0 and mas < 3.3, "si me clavan la sombra, no paso de ahí (%.1f)" % mas)
	enemigo.quitar_malos()
