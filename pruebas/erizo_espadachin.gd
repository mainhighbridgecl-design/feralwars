extends "res://pruebas/raton_ladron.gd"
## El Erizo espadachín (107) en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/erizo_espadachin.tscn y darle F6.
##   1 a 5 sus golpes normales · 6 alfileres · 7 bola · 8 se eriza · 9 gana · 0 lo derrota (vuelve a aparecer solo)
##   T le pegan · Y lo aturden · P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
## Sin mirar: PRUEBA=1. Fotos: FOTOS= y TOMAS= (ver pruebas/raton_ladron.gd).

const SUYOS := ["Estocada", "Triple_estocada", "Tajo_doble", "Golpe_de_boton", "Giro_de_capa"]
const TRUCOS := ["alfileres", "bola", "erizarse"]


func _init() -> void:
	quien = "erizo"
	dist = 4.5


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(raton) and raton._estado != "ko":
		if not solo and not raton._kit.ocupado():
			raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
			raton._kit._truco = 9.0
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 0.6, 0), ang, alt, dist)
		letrero.text = "Erizo espadachín · vida %d %% · calidad %d · %s\n1 a 5 golpes  6 alfileres  7 bola  8 se eriza  9 gana  0 derrota  T le pegan  Y aturdido  G gesto\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, raton._kit._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and is_instance_valid(raton) and raton._estado != "ko":
		var n: int = ev.keycode - KEY_1
		if n >= 0 and n < 5:
			_golpe(SUYOS[n])
			return
		if n >= 5 and n < 8:
			raton._estado = "caza"
			_truco(TRUCOS[n - 5])
			return
		if ev.keycode == KEY_T or ev.keycode == KEY_Y:
			if ev.keycode == KEY_T:
				raton.recibir_golpe(20)
			else:
				Estados.de(raton).aplicar("aturdido", 2.0)
			return
	super(ev)


func _truco(cual: String) -> bool:
	return raton._kit._hacer(cual)


## Deja al erizo quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	raton.global_position = centro
	raton._destino = centro
	raton.origen = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._soltar()
	kit._truco = 999.0
	kit._paro = 999.0
	kit._antes = centro
	raton._enfriamiento = 999.0
	raton._terminar_telegr()
	raton._angulo = 0.0
	raton._modelo.rotation.y = 0.0
	raton.vida = raton.vida_max
	kit._vida = raton.vida
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.5, 0), -0.8, 0.3, 4.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var usa: Array = ["Idle", "Guardia", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte", "Parada", "Rodar", "Salir_de_bola"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := [kit.paso_sonido, "erizo_rueda", "erizo_sale", "erizo_para"]
	for a in kit.acciones.values():
		usa.append(a[0])
		sonidos.append(a[3])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	var faltan := []
	for c in usa + kit.con_efectos:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	var mudos := []
	for s in sonidos:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	var sin_uso := []
	for c in kit.anim.get_animation_list():
		if c not in usa:
			sin_uso.append(c)
	_ok(faltan.is_empty() and mudos.is_empty() and sin_uso.is_empty(), "no le falta ninguna animación %s ni sonido %s, y las usa todas %s" % [str(faltan), str(mudos), str(sin_uso)])
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/erizo/modelo.glb"), "no quedó el modelo viejo de celular")

	print("golpes normales, con el jugador quieto:")
	for g in SUYOS:
		_acomodar(1.0)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0, 0.0]
		_golpe(g)
		await _espera(1.5, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				cuando[1] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.2475) < 0.06, "%-15s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], cuando[1], float(kit.golpes[g][0]), q])

	print("trucos: al que se queda quieto le quitan lo mismo que un golpe; el que ve la marca se corre")
	for truco in [["alfileres", 3.0, Vector3.RIGHT, 0.7], ["bola", 4.0, Vector3.RIGHT, 0.6], ["erizarse", 1.0, Vector3.BACK, 0.6]]:
		var linea := ""
		var bien := true
		for corre in [false, true]:
			_acomodar(truco[1])
			await _espera(0.3)
			raton.global_position = centro
			var v0: float = actor.vida
			var empezo := _truco(truco[0])
			var fijo := 0.17 if truco[0] == "alfileres" else 0.06
			var t := 0.0
			var desde := -1.0
			var primero := -1.0
			while kit._que == kit.ACCION and t < 6.0:
				await get_tree().process_frame
				t += get_process_delta_time()
				actor.entrada = Vector2.ZERO
				if corre and desde < 0.0 and kit._t >= fijo:
					desde = t + 0.25
				if corre and desde > 0.0 and t >= desde and t < desde + float(truco[3]):
					_andar(truco[2])
				if primero < 0.0 and actor.vida < v0:
					primero = t
			actor.entrada = Vector2.ZERO
			var q: float = (v0 - actor.vida) / ataque
			if corre:
				bien = bien and q == 0.0
				linea += " · corriéndose %.2f" % q
			else:
				bien = bien and empezo and q >= 0.84 and q <= 1.16 and kit._clip in ["Guardia", "Correr", "Caminar"]
				linea += "dura %.2f s, pega a los %.2f y quita %.2f; queda a %.1f bloques y sigue en %s" % [t, primero, q, kit._plano(raton.global_position - centro).length(), kit._clip]
		_ok(bien, "%-10s %s" % [truco[0], linea])

	print("parada:")
	seed(5)
	var paradas := 0
	for k in 60:
		_acomodar(1.0)
		await _espera(0.1)
		kit._paro = -99.0
		var v1: float = raton.vida
		raton.recibir_golpe(60)
		if v1 - float(raton.vida) == 30.0:
			paradas += 1
			if paradas == 1:
				await _espera(0.1)
				_ok(kit._clip == "Parada", "desvía el golpe (%s) y le entra la mitad" % kit._clip)
	_ok(paradas > 12 and paradas < 32, "para %d de 60 (cuando le toca: una cada 8 segundos)" % paradas)

	print("pelea entera contra un jugador que se queda, 40 segundos:")
	var cuenta := {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 2.5)))
	await _espera(0.5)
	raton.recibir_golpe(5)
	var antes := [""]
	var vio := [""]
	var v0: float = actor.vida
	await _espera(40.0, func(_t: float) -> void:
		if kit._que >= kit.GOLPE and kit._clip != antes[0]:
			cuenta[kit._clip] = int(cuenta.get(kit._clip, 0)) + 1
			if vio[0] == "":
				vio[0] = kit._clip
		antes[0] = kit._clip if kit._que >= kit.GOLPE else ""
		raton.vida = raton.vida_max
		kit._vida = raton.vida)
	var golpeo := int(round((v0 - actor.vida) / ataque))
	_ok(vio[0] == "Sorpresa", "primero se sorprende (%s)" % vio[0])
	_ok(golpeo >= 19 and golpeo <= 27, "le quitó %d veces su ataque (uno cada 1,6 s son 25, igual que antes)" % golpeo)
	_ok(cuenta.get("Erizarse", 0) >= 2 and cuenta.get("Erizarse", 0) <= 6 and cuenta.size() >= 6, "usó %s" % str(cuenta))

	print("quieto, 90 segundos:")
	cuenta = {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 26)))
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.5, 12.0)
	var lejos := [0.0]
	await _espera(90.0, func(_t: float) -> void:
		cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01)
		lejos[0] = maxf(lejos[0], Vector2(raton.global_position.x - centro.x, raton.global_position.z - centro.z).length()))
	_ok(cuenta.has("Caminar") and cuenta.has("Idle") and cuenta.size() >= 5 and not cuenta.has("Correr") and lejos[0] < 6.5, "segundos en cada animación: %s" % str(cuenta))

	print("lo frenan en pleno truco:")
	for como in ["aturdido", "congelado", "petrificado", "derribado"]:
		for truco in ["bola", "alfileres"]:
			_acomodar(3.6)
			var e: Node = raton.get_node("Estados")
			e._sin_petrificar_hasta = -1.0                    # (después de una, por tres segundos no lo petrifica otra)
			_truco(truco)
			await _espera(0.75 if truco == "bola" else 0.4)
			var iba: bool = kit.ocupado()
			var v1: float = actor.vida
			e.aplicar(como, 0.9, 0.0, actor.global_position)
			await _espera(0.2)
			var clip: String = kit._clip
			await _espera(2.0, func(_t: float) -> void: kit._truco = 99.0)
			_ok(iba and not kit._rueda and actor.vida == v1 and kit._que == kit.NADA and kit._clip in ["Guardia", "Correr", "Caminar"] and absf(raton._modelo.rotation.z) < 0.05,
					"%s en plena %s: la pierde, hace %s y después sigue (%s)" % [como, truco, clip, kit._clip])

	print("qué malla se dibuja:")
	_nuevo()
	kit = raton._kit
	raton._espera = 999.0
	kit._descanso = 999.0
	actor.colocar(_piso(centro + Vector3(0, 0, 26)))
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [1.6, 4.5, 16.0, 34.0]:
			cam.position = centro + Vector3(0, 0.6, -d)
			cam.look_at(centro + Vector3(0, 0.45, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[0].begins_with("Media" if q == 3 else "Entera") and ve[3].begins_with("Baja") and ve[2].begins_with("Baja") and ve[1].count("/") == 0, "calidad %d: a 1,6 · 4,5 · 16 · 34 bloques se ve %s" % [q, str(ve)])
	calidad = 0
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)

	print("reaparece y muere:")
	raton.free()
	raton = _otro(Vector3.ZERO, {}, true)
	kit = raton._kit
	_ok(kit._clip == "Aparecer", "vuelve rodando (%s)" % kit._clip)
	await _espera(1.8)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var t := 0.0
	var hizo := ""
	while is_instance_valid(raton) and t < 8.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > 1.0 and hizo == "":
			hizo = raton._kit._clip
	_ok(hizo == "Muerte" and t > 3.4 and t < 4.3, "hace %s y desaparece a los %.1f s" % [hizo, t])
	await _espera(3.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)
	print("OK Erizo espadachín" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		_mirar(centro + Vector3(0, 0.45, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(float(q[6]) if q.size() > 6 else 1.2)
		await _espera(0.5)
		if cual in SUYOS:
			_golpe(cual)
		elif cual in TRUCOS:
			_truco(cual)
		elif raton._kit.acciones.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre":
			raton._estado = "vuelta"
			raton.origen = centro + Vector3(0, 0, 30)
		elif cual != "Guardia":
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar(raton.global_position.lerp(actor.global_position, 0.0 if cual in ["corre", "muerte"] or raton._kit.gestos.has(cual) else 0.4) + Vector3(0, 0.5, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
