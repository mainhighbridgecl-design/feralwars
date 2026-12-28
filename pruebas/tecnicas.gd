extends "res://pruebas/leon_alba.gd"
## Sapo Ninja, Lince Comando y Halcón Piloto peleando con sus técnicas (juego3d/combate/criatura_tecnica.gd) en un piso plano.
## Abrir pruebas/tecnicas.tscn y darle F6: 1 a 9 y Q a I hacen un ataque cada una · TAB cambia de monstruo · el resto, igual que en leon_alba.gd.
## Sin mirar: graba_godot.py corre pruebas/tecnicas.tscn PRUEBA=1 QUIEN=lince_comando
##   comprueba que cada ataque pega y pone el estado de la tabla, que se esquiva caminando desde que marca el suelo, que los agarres devuelven al
##   jugador a su lugar, que «elevado» sube y baja, que nadie queda sin mando más de 2 segundos y que pelea solo sin trabarse.
## Los tres modelos no están en el repositorio mientras no entren al juego (pesan 48 MB sin aligerar): se arman con
##   python3 herramientas/tecnicas_juego.py sapo_ninja|lince_comando|halcon_piloto
## Fotos: FOTOS=/carpeta "TOMAS=salto:0.4+1.2+1.8:-60:12:8,..." (ataque : en qué segundos, contando desde que empieza : giro : altura : distancia de la
##   cámara [: a cuánto está el jugador]). MUNDO=1 lo hace en la pradera del juego.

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


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		_nuevo_leon()
		await ultimo.listo
		_acomodar(float(q[5]) if q.size() > 5 else _lejos(tabla["ataques"][q[0]]))
		await _espera_cuadros(12)
		kit._hacer(q[0])
		var t := 0.0
		var a: Dictionary = tabla["ataques"][q[0]]
		var medio: Vector3 = (leon.global_position + actor.global_position) * 0.5 + Vector3(0, 1.0, 0)
		for s in q[1].split("+"):
			while t < float(s) - 0.001:
				await ultimo.listo
				t += get_process_delta_time()
				if a.has("contra") and t > 0.8 and not kit._contesta and kit._t < 0.5:
					leon.recibir_golpe(50)
			medio = (leon.global_position + actor.global_position) * 0.5 + Vector3(0, 1.0, 0)
			_mirar(medio, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
			await _sacar("%s/%s_%s_%s.jpg" % [carpeta, quien, q[0], s])
			t += get_process_delta_time() * 2.0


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
	kit._respira = 99.0                                    # que no ataque por su cuenta mientras se mira cómo quedó todo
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
	e.firme_hasta = 0.0
	e._racha_desde = -1.0
	Estados.desde_red = true                               # y lo mismo si se los pone otro jugador
	e.aplicar("derribado", 1.6, 0.0, leon.global_position)
	e.aplicar("aturdido", 5.0, 0.0, leon.global_position)
	Estados.desde_red = false
	_ok(e.tiene("aturdido") and float(e.activos["aturdido"]["dur"]) <= 2.001, "de otro jugador tampoco pasa de 2 s")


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
			actor.colocar(_piso(centro))                          # se salió del territorio del monstruo: vuelve al medio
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


# ------------------------------------------------------------------ película: qué hace cada ataque

const Placa := preload("res://juego/hud/placa_rival.gd")
## Las tomas: [quién, ataque, a cuánto está el jugador, qué hace el jugador, giro, altura y distancia de la cámara, a qué altura mira, título, qué te hace,
## segundos de más al final, true = desde la cámara del jugador]. Qué hace el jugador: "" quieto · "sale:segundo:lado" (u otro) · "salta" · "pega".
const TOMAS := [
	["lince_comando", "combo", 1.9, "", -62, 9, 6.2, 1.5, "Combo de combate", "El último golpe te eleva", 0.3],
	["lince_comando", "cadera", 1.8, "", -70, 10, 6.4, 1.3, "Lanzamiento de cadera", "Te agarra, te lanza y quedas derribado", 0.3],
	["lince_comando", "barrida", 1.9, "salta", -66, 9, 6.6, 1.3, "Barrida y hachazo", "Saltando a tiempo no te toca", 0.0],
	["lince_comando", "defensa", 1.8, "pega", -62, 10, 6.4, 1.3, "Defensa 360", "Si le pegas, te contesta y quedas débil", 0.2],
	["lince_comando", "tacle", 5.0, "", -74, 10, 8.2, 1.2, "Tacle", "Te derriba y te pega en el suelo", 0.2],
	["lince_comando", "salto", 5.6, "sale:0.95:lado", -58, 15, 9.0, 1.7, "Salto de lince", "Sal del círculo antes de que caiga", 0.0],
	["sapo_ninja", "lenguetazo", 4.2, "", -66, 9, 6.8, 1.2, "Lengüetazo", "Te trae y te aturde", 0.3],
	["sapo_ninja", "kunai", 3.8, "", -62, 11, 8.0, 1.6, "Kunai explosivo", "Explota y te eleva", 0.2],
	["sapo_ninja", "lluvia", 4.0, "", -60, 11, 7.4, 1.5, "Lluvia de shurikens", "Te envenena 3 segundos", 0.5],
	["sapo_ninja", "emboscada", 2.6, "", -64, 10, 6.4, 1.2, "Bomba de humo", "Sale por tu espalda y te ciega", 0.2],
	["sapo_ninja", "rueda", 3.4, "sale:0.40:otro", -62, 14, 7.4, 1.1, "Rueda de cuchillas", "Si la esquivas queda mareado: pégale", 0.0],
	["sapo_ninja", "invocacion", 2.6, "", -60, 13, 9.6, 2.3, "Gran Ancestro", "Su golpe más fuerte: te eleva", 0.3],
	["halcon_piloto", "rizo", 1.8, "", -66, 9, 7.0, 1.7, "Rizo y patada", "Te eleva de una patada", 0.2],
	["halcon_piloto", "rafaga", 4.6, "sale:0.45:otro", -40, 15, 8.8, 1.3, "Ráfaga de plumas", "Camina sin parar: vuelve a apuntar", -0.4],
	["halcon_piloto", "vendaval", 2.6, "", -66, 10, 8.4, 1.3, "Vendaval", "Te empuja lejos", 0.0],
	["halcon_piloto", "desde_el_sol", 5.0, "", -60, 13, 9.4, 2.2, "Desde el sol", "Te ciega y te derriba", -0.6, true],
	["halcon_piloto", "agarra", 1.9, "", -64, 8, 9.6, 2.4, "Agarra y suelta", "Te sube y te deja caer", 0.0],
	["halcon_piloto", "barrera", 3.4, "", -58, 12, 10.6, 2.3, "Barrera del sonido", "Tres pasadas y una caída que te eleva", -0.3],
]
var detalle := Label.new()
var fichas := VBoxContainer.new()
var _ultimas := {}


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	_textos()
	suave = 1.0
	await _escena(["lince_comando", "combo", 1.9, "", -62, 9, 6.2, 1.5, "", "", -9.0])      # deja todo cargado: la primera toma parte pareja
	cuadros = 0
	var cuales := OS.get_environment("SOLO").split("+", false)
	for q in TOMAS:
		if cuales.is_empty() or q[1] in cuales:
			await _escena(q)
	if cuales.is_empty() or "firme" in cuales:
		await _escena_firme()


func _textos() -> void:
	var caja := VBoxContainer.new()
	caja.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 40)
	caja.grow_vertical = Control.GROW_DIRECTION_BEGIN
	caja.add_theme_constant_override("separation", -6)
	capa.add_child(caja)
	for l in [[rotulo, 60, Color(1.0, 0.9, 0.66), 16], [detalle, 40, Color.WHITE, 12]]:
		l[0].add_theme_font_size_override("font_size", l[1])
		l[0].add_theme_color_override("font_color", l[2])
		l[0].add_theme_constant_override("outline_size", l[3])
		l[0].add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
		caja.add_child(l[0])
	fichas.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 32)
	fichas.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	fichas.alignment = BoxContainer.ALIGNMENT_BEGIN
	fichas.add_theme_constant_override("separation", 8)
	capa.add_child(fichas)


## Arriba a la derecha: qué estados tiene el jugador y cuánto les queda.
func _poner_fichas() -> void:
	var e := Estados.si_hay(actor)
	var hay := {}
	if e != null:
		for k in e.activos:
			if Placa.ESTADOS.has(k):
				hay[k] = [Placa.ESTADOS[k][0], Placa.ESTADOS[k][1], float(e.activos[k]["hasta"]) - e._ahora()]
			elif k in ["empujado", "atraido"]:
				hay[k] = ["Empujado" if k == "empujado" else "Atraído", Color("ffb347"), float(e.activos[k]["hasta"]) - e._ahora()]
		if e.firme_hasta > e._ahora():
			hay["firme"] = ["Firme", Color("ffd866"), e.firme_hasta - e._ahora()]
	for k in _ultimas.keys():
		if not hay.has(k):
			_ultimas[k].queue_free()
			_ultimas.erase(k)
	for k in hay:
		if not _ultimas.has(k):
			var p := PanelContainer.new()
			var s := StyleBoxFlat.new()
			s.bg_color = Color(0.08, 0.06, 0.09, 0.78)
			s.border_color = hay[k][1]
			s.set_border_width_all(4)
			s.set_corner_radius_all(12)
			s.content_margin_left = 20
			s.content_margin_right = 20
			s.content_margin_top = 4
			s.content_margin_bottom = 6
			p.add_theme_stylebox_override("panel", s)
			p.size_flags_horizontal = Control.SIZE_SHRINK_END
			var t := Label.new()
			t.add_theme_font_size_override("font_size", 50)
			t.add_theme_color_override("font_color", hay[k][1])
			p.add_child(t)
			fichas.add_child(p)
			_ultimas[k] = p
		(_ultimas[k].get_child(0) as Label).text = "%s %.1f s" % [hay[k][0], maxf(0.0, hay[k][2])]


func _colocar_escena(q: Array) -> void:
	if quien != q[0]:
		quien = q[0]
		_nuevo_leon()
		await ultimo.listo
	_acomodar(float(q[2]))
	leon.vida = leon.vida_max * (0.38 if float(tabla["ataques"][q[1]]["vida"]) < 1.0 else 0.8)
	kit._vida = leon.vida
	kit._que = 0
	kit._tocar(str(kit.espera_pelea[0]), 0.0, float(kit.espera_pelea[1]))
	kit._antes = leon.global_position
	kit._v = 0.0
	actor._angulo = PI
	actor.modelo.rotation.y = PI
	actor.modelo.position = Vector3.ZERO
	actor.modelo.scale = Vector3.ONE
	rotulo.text = str(q[8])
	detalle.text = str(q[9])
	_desde_el_jugador(q.size() > 11)
	_toma(float(q[4]), float(q[5]), float(q[6]) * 0.86, 0.5, float(q[7]))
	_seguir(0.0, true)


func _de_pie() -> void:
	actor.entrada = Vector2.ZERO
	if actor._ocio != null:                                # peleando no se sienta a lamerse
		actor._ocio.animar(0.0, false, actor)


func _escena(q: Array) -> void:
	await _colocar_escena(q)
	var a: Dictionary = tabla["ataques"][q[1]]
	var hace := str(q[3]).split(":")
	leon._estado = "paseo"                                 # quieto y mirando hasta que empieza
	leon._espera = 9.0
	kit._estado = "caza"
	var lleva := [false, false]
	await _rodar(0.35, func(_t: float) -> void:
		_de_pie()
		_poner_fichas())
	leon._estado = "caza"
	kit._hacer(q[1])
	await _rodar(float(a["dura"]) + 0.35 + float(q[10]), func(t: float) -> void:
		_de_pie()
		kit._respira = 9.0
		kit._huye = 0.0
		if kit._nombre == "" and not leon._estado == "ko":
			leon._estado = "paseo"                         # terminó: se queda en guardia
			leon._espera = 9.0
			kit._estado = "caza"
			kit._pelea = kit._reloj
		match hace[0]:
			"sale":
				if t > float(hace[1]) and kit._nombre != "" and kit._t < float(a["golpes"][-1]["t"]):
					if lleva[0] == false:
						lleva[0] = true
						lleva[1] = _afuera(a) if str(hace[2]) == "lado" else _afuera(a) * -1.0
					_andar(lleva[1])
				elif q[1] == "rueda" and kit._t > 1.7 and actor.global_position.distance_to(leon.global_position) > 1.9:
					_andar((leon.global_position - actor.global_position).normalized())
				elif q[1] == "rueda" and kit._t > 1.7:
					actor.atacar()
			"salta":
				if kit._t > float(a["golpes"][0]["t"]) - 0.16 and kit._t < float(a["golpes"][0]["t"]) and actor.is_on_floor():
					actor.saltar()
			"pega":
				if t > 0.75 and not lleva[0]:
					lleva[0] = true
					actor.atacar()
				if t > 0.98 and not lleva[1]:
					lleva[1] = true
					leon.recibir_golpe(80)
		_poner_fichas())
	_limpiar()
	_poner_fichas()


## La regla: dos controles seguidos nunca pasan de 2 segundos, y después queda firme.
func _escena_firme() -> void:
	await _colocar_escena(["lince_comando", "rodillazos", 1.8, "", -66, 10, 6.6, 1.4, "Máximo 2 segundos sin moverte", "Después quedas firme: te pegan, pero no te aturden"])
	kit._hacer("rodillazos")
	var fase := [0]
	await _rodar(7.0, func(t: float) -> void:
		_de_pie()
		kit._respira = 9.0
		kit._huye = 0.0
		if kit._nombre == "" and fase[0] == 0:
			fase[0] = 1
			kit._hacer("codo")
		elif kit._nombre == "" and fase[0] == 1 and t > 4.0:
			fase[0] = 2
			kit._hacer("combo")
		_poner_fichas())
