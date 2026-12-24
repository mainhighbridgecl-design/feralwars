extends "res://pruebas/raton_ladron.gd"
## La Gaviota chillona (Puerto Sardina, Nv 15) en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/gaviota.tscn y darle F6.
##   1 picotazo · 2 aletazo · 3 el grito · 4 la bandada · 5 la picada
##   7 le pegan · 8 la aturden · 9 gana · 0 la derrota (vuelve a aparecer sola)
##   P  pelea sola (sí / no)      C  calidad (0 máxima … 3 celular viejo)      G  hace un gesto
##   WASD  mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (herramientas/graba_godot.py corre pruebas/gaviota.tscn PRUEBA=1): comprueba los golpes, cada ataque propio (cuánto quita y que se
## esquive saliendo de la marca), que el aturdido del grito sea corto y se suelte solo, la pelea entera, la malla que toca y que muera bien.
## Fotos: graba_godot.py fotos pruebas/gaviota.tscn 1280x720 FOTOS=/carpeta "TOMAS=grito:1.2:-60:10:4,Idle:1:0:8:2.4"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).

const GOLPES_G := ["Picotazo", "Aletazo"]
const PROPIOS := ["grito", "bandada", "picada"]
## ataque: [a qué distancia se para el jugador, hacia dónde se esquiva, desde qué segundo corre, hasta cuál]
const ESQUIVA := {"grito": [1.4, Vector3.RIGHT, 0.35, 1.1], "bandada": [1.7, Vector3.BACK, 0.75, 1.65], "picada": [0.9, Vector3.BACK, 0.45, 1.1]}


func _init() -> void:
	quien = "gaviota"


func _acomodar(d: float) -> void:
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	raton._kit._estado = "caza"
	raton._kit._soltar()
	raton._kit._especial = 99.0
	raton._kit._antes = centro
	raton._enfriamiento = 99.0
	raton._terminar_telegr()
	raton._angulo = 0.0
	raton._modelo.rotation.y = 0.0
	raton.vida = raton.vida_max
	raton._kit._vida = raton.vida
	actor.entrada = Vector2.ZERO
	var e := Estados.si_hay(actor)
	if e != null:
		e.quitar_malos()
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if not is_instance_valid(raton) or raton._estado == "ko":
			return
		var kit: Node3D = raton._kit
		match ev.keycode:
			KEY_1, KEY_2:
				_golpe(GOLPES_G[ev.keycode - KEY_1])
			KEY_3, KEY_4, KEY_5:
				raton._estado = "caza"
				kit._estado = "caza"
				kit._hacer(PROPIOS[ev.keycode - KEY_3])
			KEY_7:
				raton.recibir_golpe(5)
			KEY_8:
				Estados.de(raton).aplicar("aturdido", 2.0)
			KEY_9:
				kit._hacer("gana")
			KEY_0:
				raton.recibir_golpe(int(raton.vida_max))
			KEY_G:
				kit._descanso = 0.0
				raton._estado = "paseo"
				raton._espera = 6.0
			KEY_P:
				solo = not solo
			KEY_C:
				calidad = (calidad + 1) % 4
				raton.poner_calidad(calidad)
			KEY_SPACE:
				actor.saltar()
		return
	super(ev)


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + ["Idle", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"]:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	for a in kit.acciones.values():
		if not kit.anim.has_animation(a[0]):
			faltan.append(a[0])
	var mudos := []
	var sonidos := []
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for a in kit.acciones.values():
		sonidos.append(a[3])
	for v in kit.voz.values():
		sonidos.append_array(v)
	for s in sonidos + [kit.paso_sonido]:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/gaviota/modelo.glb"), "no quedó el modelo viejo de celular")

	print("golpes normales, con el jugador quieto:")
	for g in GOLPES_G:
		_acomodar(1.0)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0]
		_golpe(g)
		await _espera(1.3, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.2475) < 0.06, "%-9s pega a los %.2f s y quita %.2f veces su ataque" % [g, cuando[0], q])

	for a in PROPIOS:
		print("%s:" % a)
		var e: Array = ESQUIVA[a]
		for corre in [false, true]:
			_acomodar(float(e[0]))
			await _espera(0.3)
			var v0: float = actor.vida
			var cuando := [-1.0]
			var aturdido := [0.0]
			var plantado: bool = kit._hacer(a) and kit.ocupado()
			await _espera(3.6, func(t: float) -> void:
				actor.entrada = Vector2.ZERO
				if corre and t > float(e[2]) and t < float(e[3]):
					_andar(e[1])
				if cuando[0] < 0.0 and actor.vida < v0:
					cuando[0] = t
				var est := Estados.si_hay(actor)
				if est != null and est.tiene("aturdido"):
					aturdido[0] += get_process_delta_time())
			var q: float = (v0 - actor.vida) / ataque
			if corre:
				_ok(plantado and q == 0.0, "saliendo de la marca se esquiva (quita %.2f)" % q)
			else:
				_ok(plantado and q > 0.8 and q < 1.25 and not kit.ocupado(), "pega a los %.2f s, quita %.2f veces su ataque y después sigue" % [cuando[0], q])
				if a == "grito":
					_ok(aturdido[0] > 0.5 and aturdido[0] < 1.1, "el aturdido dura %.2f s y se suelta solo" % aturdido[0])

	print("pelea entera contra un jugador que se queda, 40 segundos:")
	var cuenta := {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 1.6)))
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
	_ok(vio[0] == "Te_vio", "primero se asusta (%s)" % vio[0])
	_ok(golpeo >= 20 and golpeo <= 27, "le quitó %d veces su ataque (uno cada 1,6 s son 25, igual que antes)" % golpeo)
	var propios: int = int(cuenta.get("Grito", 0)) + int(cuenta.get("Bandada", 0)) + int(cuenta.get("Picada", 0))
	_ok(propios >= 2 and propios <= 5 and cuenta.has("Picotazo") and cuenta.has("Aletazo"), "usó %s" % str(cuenta))

	print("le pegan, la frenan:")
	_acomodar(3.0)                                         # ya en pelea (es agresiva: si estuviera paseando, primero se asusta)
	raton.puede_mover_estados = false
	kit._descanso = 99.0
	await _espera(0.4)
	raton._enfriamiento = 99.0
	raton.recibir_golpe(10)
	await _espera(0.1)
	_ok(kit._clip == "Impacto", "un golpe: %s" % kit._clip)
	await _espera(0.8)
	raton.recibir_golpe(int(raton.vida_max * 0.45))
	await _espera(0.1)
	_ok(kit._clip == "Impacto_fuerte", "uno grande: %s" % kit._clip)
	await _espera(1.5)
	_ok(kit._clip == "Idle", "y vuelve a esperar (%s)" % kit._clip)
	for q in ["aturdido", "congelado"]:
		_acomodar(1.4)
		var e: Node = raton.get_node("Estados")
		kit._hacer("grito")
		await _espera(0.5)
		var iba: bool = kit.ocupado()
		var v1: float = actor.vida
		e.aplicar(q, 0.9, 0.0, actor.global_position)
		await _espera(2.2)
		_ok(iba and not kit.ocupado() and actor.vida == v1 and kit._clip == "Idle", "%s en pleno grito: lo pierde y no pega (%s)" % [q, kit._clip])
	raton.puede_mover_estados = true

	print("lo persigue:")
	_acomodar(1.2)
	actor.colocar(_piso(centro + Vector3(0, 0, 8)))
	var corrio := [false]
	await _espera(1.5, func(_t: float) -> void: corrio[0] = corrio[0] or kit._clip == "Correr")
	_ok(corrio[0], "corre con su animación (velocidad %.2f de la que calza)" % kit.anim.speed_scale)
	_acomodar(1.2)
	await _espera(0.2)
	actor.ko = true
	await _espera(0.3)
	_ok(kit._clip == "Baila" and kit.ocupado(), "derrotó al jugador: %s" % kit._clip)
	actor.ko = false

	print("qué malla se dibuja:")
	_nuevo()
	kit = raton._kit
	raton._espera = 999.0
	kit._descanso = 999.0
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [1.6, 4.0, 14.0, 30.0]:
			cam.position = centro + Vector3(0, 0.6, -d)
			cam.look_at(centro + Vector3(0, 0.4, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[3].begins_with("Baja"), "calidad %d: a 1,6 · 4 · 14 · 30 bloques se ve %s" % [q, str(ve)])
	calidad = 0
	raton.poner_calidad(0)
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)

	print("muere:")
	_acomodar(1.6)
	await _espera(0.5)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var t := 0.0
	var hizo := ""
	while is_instance_valid(raton) and t < 8.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > 1.0 and hizo == "":
			hizo = kit._clip
	_ok(hizo == "Muerte" and t > 2.9 and t < 3.8, "hace %s y desaparece a los %.1f s" % [hizo, t])
	print("las gaviotas de antes (marina y de la tormenta) siguen con su modelo:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id in ["gaviota_marina", "gaviota_tormenta"]:
			raton = _otro(Vector3(4, 0, 0), f)
			var malla: String = raton._escena_modelo.resource_path if raton.get("_escena_modelo") != null else ""
			_ok(raton._kit == null and malla.contains("/gaviota_antiguo/") and str(f.modelo) == "gaviota", "%s: %s" % [f.nombre, malla])
			raton.free()
	await _espera(3.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)
	print("OK Gaviota chillona" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		_mirar(centro + Vector3(0, 0.45, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(1.4)
		await _espera(0.5)
		var kit = raton._kit
		if kit.golpes.has(cual):
			_golpe(cual)
		elif kit.acciones.has(cual):
			kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		else:
			kit._una_vez(cual, kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar(raton.global_position + Vector3(0, 0.45, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
