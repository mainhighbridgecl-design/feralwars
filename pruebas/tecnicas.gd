extends "res://pruebas/leon_alba.gd"
## Sapo Ninja, Lince Comando y Halcón Piloto peleando con sus técnicas (juego3d/combate/criatura_tecnica.gd) en un piso plano.
## Abrir pruebas/tecnicas.tscn y darle F6: 1 a 9 y Q a I hacen un ataque cada una · TAB cambia de monstruo · el resto, igual que en leon_alba.gd.
## Sin mirar: graba_godot.py corre pruebas/tecnicas.tscn PRUEBA=1 QUIEN=lince_comando
##   comprueba que cada ataque pega y pone el estado de la tabla, que se esquiva caminando desde que marca el suelo, que los agarres devuelven al
##   jugador a su lugar, que «elevado» sube y baja, que nadie queda sin mando más de 2 segundos y que pelea solo sin trabarse.
## Fotos: FOTOS=/carpeta "TOMAS=salto:1.8:-60:12:8" (ataque : segundos desde que empieza : giro : altura : distancia de la cámara [: a cuánto está el jugador])

const QUIENES := ["sapo_ninja", "lince_comando", "halcon_piloto"]
const TECLAS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_Q, KEY_W, KEY_E, KEY_R, KEY_T, KEY_Y, KEY_U, KEY_I, KEY_O]
const SIN_MANDO := ["aturdido", "derribado", "elevado", "congelado", "petrificado", "aterrorizado"]

var quien := "lince_comando"
var tabla := {}
var kit: Node = null


func _id() -> String:
	return quien


func _tonos_suelo() -> Array:
	return [Color(0.62, 0.70, 0.46), Color(0.55, 0.63, 0.40)]


func _donde() -> Vector3:
	return Vector3(120, 0, 369)


func _ready() -> void:
	if OS.get_environment("QUIEN") != "":
		quien = OS.get_environment("QUIEN")
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_monstruos.json"))[quien]
	ficha = tabla["ficha"]
	super()
	kit = leon._kit


func _acomodar(d: float) -> void:
	if kit._que != 0:
		kit._soltar()                                      # lo que estuviera haciendo
	leon.global_position = centro
	leon._destino = centro
	leon._estado = "caza"
	leon._angulo = 0.0
	leon._modelo.rotation.y = 0.0
	leon._modelo.position = Vector3.ZERO
	leon.vida = leon.vida_max * 0.35
	kit._vida = leon.vida
	kit._estado = "caza"
	kit._respira = 99.0
	kit._huye = 0.0
	kit._espera.clear()
	actor.ko = false
	actor.colocar(_piso(centro + Vector3(0, 0, d)))
	actor.entrada = Vector2.ZERO
	_limpiar()


func _limpiar() -> void:
	var e := Estados.si_hay(actor)
	if e != null:
		e.quitar_malos()
		e.firme_hasta = 0.0
		e._racha_desde = -1.0
		var a := e.get_node_or_null("Firme")
		if a != null:
			a.free()


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico() or not is_instance_valid(leon) or leon._estado == "ko":
		return
	if not solo:
		kit._respira = maxf(kit._respira, 9.0)
	_mirar((leon.global_position + actor.global_position) * 0.5 + Vector3(0, 1.2, 0), ang, alt, dist)
	var e := Estados.si_hay(actor)
	letrero.text = "%s · vida %d %% · %s\nP pelea solo: %s   TAB otro monstruo   tú: %s" % [tabla["nombre"], int(100.0 * leon.vida / leon.vida_max),
			kit._nombre if kit.ocupado() else leon._estado, "sí" if solo else "no", ", ".join(e.activos.keys()) if e != null else ""]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var ids: Array = tabla["ataques"].keys()
		var k := TECLAS.find(ev.keycode)
		if k >= 0 and k < ids.size() and is_instance_valid(leon) and leon._estado != "ko":
			kit._soltar()
			kit._huye = 0.0
			kit._hacer(ids[k])
			return
		if ev.keycode == KEY_TAB:
			quien = QUIENES[(QUIENES.find(quien) + 1) % 3]
			_nuevo_leon()
			return
	super(ev)


# ------------------------------------------------------------------ comprobación

## A qué distancia se prueba cada uno: al medio de lo que alcanza.
func _lejos(a: Dictionary) -> float:
	return clampf(lerpf(float(a["de"]), float(a["hasta"]), 0.5), 1.3, 5.5)


func _espera_cuadros(n: int) -> void:
	for i in n:
		await ultimo.listo


## esquiva: "" quieto · "si" = 0,35 s después de que fija el lugar, camina hacia afuera · "salta" = salta justo antes de la barrida
func _probar(id: String, esquiva := "", lejos := -1.0) -> Dictionary:
	var a: Dictionary = tabla["ataques"][id]
	_acomodar(_lejos(a) if lejos < 0.0 else lejos)
	await _espera_cuadros(6)
	var v0: float = actor.vida
	kit._que = 0
	var pudo: bool = kit._hacer(id)
	var t := 0.0
	var fijo := -1.0
	var primero := -1.0
	var estados := {}
	var golpes := []
	var ultima: float = actor.vida
	var alto_max := 0.0
	var sin := 0.0
	var sin_max := 0.0
	var pegado := false
	var movio := 0.0
	var sale := Vector3.ZERO
	while (kit._nombre == id or t < 0.1 or sin > 0.0) and t < 12.0:
		if a.has("contra") and esquiva == "" and not pegado and kit._t > float(a["contra"]["desde"]) + 0.05:
			pegado = true
			leon.recibir_golpe(100)
		if fijo < 0.0 and kit._fijo:
			fijo = t
		if esquiva == "si" and fijo >= 0.0 and t > fijo + 0.35 and kit._nombre == id:
			if sale == Vector3.ZERO:
				sale = _afuera(a)
			_andar(sale)
		elif esquiva == "salta" and kit._nombre == id and kit._t > float(a["golpes"][0]["t"]) - 0.16 and actor.is_on_floor():
			actor.saltar()
		else:
			actor.entrada = Vector2.ZERO
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if actor.vida < ultima:
			if primero < 0.0:
				primero = t
			golpes.append([snappedf(t, 0.01), snappedf((ultima - actor.vida) / float(ficha.ataque), 0.01)])
			ultima = actor.vida
		alto_max = maxf(alto_max, actor.modelo.global_position.y - actor.global_position.y)
		movio = maxf(movio, Vector2(actor.modelo.global_position.x - actor.global_position.x, actor.modelo.global_position.z - actor.global_position.z).length())
		var e := Estados.si_hay(actor)
		var manda := true
		if e != null:
			for k in e.activos:
				estados[k] = true
				if k in SIN_MANDO:
					manda = false
		sin = 0.0 if manda else sin + dt
		sin_max = maxf(sin_max, sin)
	actor.entrada = Vector2.ZERO
	await _espera_cuadros(130 if a.has("deja") else 25)
	return {"pudo": pudo, "dur": t, "danio": (v0 - actor.vida) / float(ficha.ataque), "golpes": golpes, "estados": estados.keys(), "alto": alto_max, "sin": sin_max, "primero": primero, "fijo": fijo, "movio": movio}


## Hacia dónde sale un jugador que mira el suelo.
func _afuera(a: Dictionary) -> Vector3:
	var g: Dictionary = a["golpes"][0]
	var d: Vector3 = actor.global_position - leon.global_position
	d.y = 0.0
	d = d.normalized() if d.length() > 0.1 else Vector3.BACK
	if str(g["forma"]) == "propio":
		return d
	if str(g["forma"]) == "franja" or float(a["z"]) > 1.6:
		return d.cross(Vector3.UP)
	return d


func _comprobar() -> void:
	_mirar(centro + Vector3(0, 1.4, 0), 0.0, 0.5, 14.0)
	await _espera_cuadros(3)
	print("== ", tabla["nombre"])
	_ok(kit != null and kit.anim != null and kit.esq != null, "tiene su script, su esqueleto (%d huesos) y sus animaciones (%d)" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size()])
	for c in kit.gestos.keys() + kit.con_efectos + ["Idle", "Caminar", "Correr", "Impacto", "Impacto_fuerte", "Aturdido", "Muerte", "Te_vio", "Victoria"]:
		if not kit.anim.has_animation(c):
			_ok(false, "falta la animación " + c)
	var solo_uno := OS.get_environment("SOLO")
	print("cada ataque, con el jugador quieto:")
	for id in tabla["ataques"]:
		if solo_uno != "" and id not in solo_uno.split("+"):
			continue
		var a: Dictionary = tabla["ataques"][id]
		var r: Dictionary = await _probar(id)
		if r.golpes.is_empty():
			r = await _probar(id)                          # el jugador esquiva solo de vez en cuando (Agilidad): una segunda oportunidad
		var faltan := []
		for g in a["golpes"]:
			for e in g["estados"]:
				if str(e["tipo"]) not in r.estados:
					faltan.append(e["tipo"])
		if a.has("agarre") and str(a["agarre"]["estado"]) not in r.estados:
			faltan.append(a["agarre"]["estado"])
		var total := 0.0
		for g in r.golpes:
			total += float(g[1])
		_ok(r.pudo and total > float(a["total"]) * 0.75 and faltan.is_empty() and r.sin <= 2.1,
				"%-14s avisa %.2f s (tabla %.2f) · dura %.2f · quita %.2f (tabla %.2f) en %d · deja %s%s · sin mando %.2f s%s" % [id, r.primero, a["aviso"], r.dur, total, a["total"], r.golpes.size(),
				", ".join(r.estados), " · sube %.2f" % r.alto if r.alto > 0.2 else "", r.sin, " · FALTA " + str(faltan) if not faltan.is_empty() else ""])
		var p: Vector3 = actor.modelo.position
		_ok(p.length() < 0.1 and absf(actor.modelo.rotation.z) < 0.08 and leon._modelo.position.length() < 0.2, "               quedan en su lugar (gato %v, giro %.2f; él %v)" % [p, actor.modelo.rotation.z, leon._modelo.position]) if p.length() >= 0.1 or absf(actor.modelo.rotation.z) >= 0.08 or leon._modelo.position.length() >= 0.2 else null
	print("los mismos, si se corre 0,35 s después de que marca el lugar:")
	for id in tabla["ataques"]:
		if solo_uno != "" and id not in solo_uno.split("+"):
			continue
		var r: Dictionary = await _probar(id, "si")
		_ok(r.golpes.is_empty() and r.sin == 0.0, "%-14s fija a los %.2f s · %s" % [id, r.fijo, "no le pasa nada" if r.golpes.is_empty() else "LE PEGA " + str(r.golpes)])
	if solo_uno != "":
		_fin()
		return
	if tabla["ataques"].has("barrida"):
		var r: Dictionary = await _probar("barrida", "salta")
		_ok(r.golpes.is_empty(), "barrida: saltando no le pega %s" % str(r.golpes))
	if tabla["ataques"].has("defensa"):
		_acomodar(1.6)
		kit._hacer("defensa")
		var t := 0.0
		while kit._nombre == "defensa" and t < 6.0:
			await ultimo.listo
			t += get_process_delta_time()
		_ok(t < 2.2 and kit._nombre == "", "defensa: si no le pegan, baja los brazos a los %.2f s" % t)
	for id in tabla["ataques"]:
		if not tabla["ataques"][id].has("reaccion"):
			continue
		_acomodar(1.8)
		await _espera_cuadros(4)
		var v: float = leon.vida
		leon.recibir_golpe(int(leon.vida_max * 0.10))
		await _espera_cuadros(3)
		_ok(kit._nombre == id and v - leon.vida < leon.vida_max * 0.03, "%s: responde a un golpe fuerte y recibe un cuarto (%.0f de %.0f)" % [id, v - leon.vida, leon.vida_max * 0.10])
		await _espera_cuadros(120)
	await _prueba_elevado()
	await _prueba_firme()
	await _prueba_cortes()
	await _prueba_copia()
	await _pelea_sola(75.0)
	_fin()


func _fin() -> void:
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _prueba_elevado() -> void:
	print("elevado:")
	_acomodar(6.0)
	await _espera_cuadros(5)
	var e := Estados.de(actor)
	e.aplicar("elevado", 1.0, 2.0, leon.global_position, leon)
	var alto_max := 0.0
	var puede := false
	var t := 0.0
	while e.tiene("elevado") and t < 3.0:
		puede = puede or actor.puede_mover_estados or actor.puede_atacar_estados
		_andar(Vector3.RIGHT)
		await ultimo.listo
		t += get_process_delta_time()
		alto_max = maxf(alto_max, actor.modelo.position.y)
	actor.entrada = Vector2.ZERO
	_ok(absf(alto_max - 2.0) < 0.2 and absf(t - 1.0) < 0.12 and not puede, "sube %.2f bloques, dura %.2f s, sin moverse ni atacar" % [alto_max, t])
	await _espera_cuadros(20)
	_ok(actor.modelo.position.length() < 0.05 and actor.puede_mover_estados and (actor.modelo.scale - Vector3.ONE).length() < 0.01, "cae en su lugar y recupera el mando (%v, tamaño %v)" % [actor.modelo.position, actor.modelo.scale])


func _prueba_firme() -> void:
	print("la regla para no aturdir sin parar:")
	_acomodar(6.0)
	await _espera_cuadros(5)
	var e := Estados.de(actor)
	var sin := 0.0
	var libre := 0.0
	var t := 0.0
	var maximo := 0.0
	var tramos := []
	while t < 14.0:                                        # tres monstruos que no paran de aturdir, elevar y derribar
		if int(t * 30.0) % 6 == 0:
			e.aplicar(["aturdido", "elevado", "derribado"][randi() % 3], 1.2, 0.0, leon.global_position, leon)
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if actor.puede_mover_estados:
			if sin > 0.0:
				tramos.append("%.2f s sin mando" % sin)
			sin = 0.0
			libre += dt
		else:
			if libre > 0.0 and sin == 0.0 and t > 1.0:
				tramos.append("%.2f s libre" % libre)
			libre = 0.0
			sin += dt
			maximo = maxf(maximo, sin)
	_ok(maximo <= 2.1 and maximo > 1.5, "aturdiendo sin parar, lo peor son %.2f s seguidos: %s" % [maximo, " · ".join(tramos)])
	_limpiar()
	await _espera_cuadros(5)
	e.aplicar("derribado", 1.6, 0.0, leon.global_position, actor)
	await _espera_cuadros(60)
	e.aplicar("aturdido", 1.0, 0.0, leon.global_position, actor)
	_ok(e.tiene("aturdido"), "entre jugadores no cambia nada")


## Lo aturden, el jugador cae o él desaparece justo cuando lo tiene agarrado.
func _prueba_cortes() -> void:
	var cual := ""
	for id in tabla["ataques"]:
		if tabla["ataques"][id].has("agarre"):
			cual = id
	if cual == "":
		return
	print("cortes en pleno agarre (%s):" % cual)
	var a: Dictionary = tabla["ataques"][cual]
	for modo in ["lo aturden", "el jugador cae", "el jugador se libera", "desaparece"]:
		_acomodar(_lejos(a) if float(a["de"]) > 1.0 else 1.8)
		await _espera_cuadros(5)
		kit._hacer(cual)
		var t := 0.0
		while kit._presa == null and t < 4.0:
			await ultimo.listo
			t += get_process_delta_time()
		var tenia: bool = kit._presa != null
		await _espera_cuadros(6)
		match modo:
			"lo aturden":
				var e := EstadosReloj.new()
				e.name = "Estados"
				e.objetivo = leon
				leon.add_child(e)
				e.aplicar("aturdido", 0.8, 0.0, actor.global_position)
			"el jugador cae":
				actor.vida = 5.0
				actor.recibir_danio(50, leon)
			"el jugador se libera":
				Estados.si_hay(actor).quitar_malos()
			"desaparece":
				leon.queue_free()
		await _espera_cuadros(40)
		var p: Vector3 = actor.modelo.position
		_ok(tenia and p.length() < 0.35 and (modo == "desaparece" or kit._presa == null), "%s: lo suelta y vuelve a su lugar (%v)" % [modo, p])
		actor.vida = 100000000.0
		if actor.ko:
			actor.poner_ko(false)
		if modo == "desaparece" or modo == "lo aturden":
			_nuevo_leon()
			await _espera_cuadros(4)


## En el juego de otro jugador: se ve el ataque, pero a este no le hace nada.
func _prueba_copia() -> void:
	_acomodar(1.8)
	await _espera_cuadros(4)
	leon.replica = true
	leon._blanco = actor
	leon._blanco_hasta = 1e9
	leon.destino_red = leon.global_position
	var v: float = actor.vida
	var vistos := 0
	for id in tabla["ataques"]:
		kit.acto_red(id, [])
		if kit._nombre == id:
			vistos += 1
		var t := 0.0
		while kit._nombre == id and t < 9.0:
			await ultimo.listo
			t += get_process_delta_time()
	var e := Estados.si_hay(actor)
	_ok(vistos == tabla["ataques"].size() and actor.vida == v and (e == null or e.activos.is_empty()), "en el juego de los demás se ven los %d y no le hacen nada al que mira" % vistos)
	leon.replica = false
	_nuevo_leon()
	await _espera_cuadros(4)


func _pelea_sola(dura: float) -> void:
	_nuevo_leon()
	_limpiar()
	actor.colocar(_piso(centro + Vector3(0, 0, 5)))
	await _espera_cuadros(3)
	var v0: float = actor.vida
	var t := 0.0
	var sin := 0.0
	var racha := 0.0
	var peor := 0.0
	var usados := {}
	var antes := ""
	while t < dura:
		var a := t * 0.35
		_andar(Vector3(cos(a), 0, sin(a)) if fmod(t, 5.0) < 1.6 else Vector3.ZERO)      # camina un rato, pelea otro
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if fmod(t, 0.9) < dt:
			leon.recibir_golpe(2)
			leon.vida = maxf(leon.vida, leon.vida_max * 0.3)
		if t > dura * 0.45:
			leon.vida = minf(leon.vida, leon.vida_max * 0.35)      # la segunda mitad, con poca vida: salen los más fuertes
		if actor.global_position.distance_to(centro) > 12.0:
			actor.colocar(_piso(leon.global_position + Vector3(0, 0, 4)))
		if kit._nombre != antes:
			antes = kit._nombre
			if antes != "":
				usados[antes] = int(usados.get(antes, 0)) + 1
		if not actor.puede_mover_estados:
			sin += dt
			racha += dt
			peor = maxf(peor, racha)
		else:
			racha = 0.0
	actor.entrada = Vector2.ZERO
	var n := 0
	for k in usados:
		n += int(usados[k])
	_ok(peor <= 2.1 and n > dura / 7.0 and leon._estado == "caza", "pelea sola %.0f s: %d ataques de %d tipos · sin mando %.0f%% del tiempo, lo peor %.2f s seguidos · quita %.2f veces su ataque por segundo" % [
			dura, n, usados.size(), 100.0 * sin / t, peor, (v0 - actor.vida) / float(ficha.ataque) / t])
	print("    ", usados)
	leon.recibir_golpe(int(leon.vida_max * 2))
	await _espera_cuadros(30)
	_ok(leon._estado == "ko" and kit._clip == "Muerte", "muere con su animación")
