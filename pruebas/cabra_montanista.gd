extends "res://pruebas/raton_ladron.gd"
## La Cabra montañista (Nv 17) en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/cabra_montanista.tscn y darle F6.
##   1 cabezazo · 2 gancho de piolet · 3 garfio · 4 salto de cumbre · 7 le pegan · 8 la aturden · 9 gana · 0 la derrota (vuelve sola)
##   P  pelea sola (sí / no)      C  calidad (0 máxima … 3 celular viejo)      G  hace un gesto
##   WASD  mueve al gato (para esquivar) · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/cabra_montanista.tscn PRUEBA=1 (golpes, garfio, salto, que no encierre, gestos, mallas, muerte,
## y que la Cabra de hielo y el Carnero del rayo sigan con el modelo de antes).
## Fotos: graba_godot.py fotos pruebas/cabra_montanista.tscn 1280x720 FOTOS=/carpeta "TOMAS=salto:1.0:-60:10:5,Cabezazo:0.4:-50:8:3"

const CGOLPES := ["Cabezazo", "Gancho"]
const CACCIONES := ["garfio", "salto", "sorpresa", "gana", "burla"]


func _init() -> void:
	quien = "cabra_montes"


func _acomodar(d: float) -> void:
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	raton._kit._estado = "caza"
	raton._kit._soltar()
	raton._kit._garfio = 99.0
	raton._kit._salto = 99.0
	raton._kit._antes = centro
	raton._enfriamiento = 99.0
	raton._terminar_telegr()
	raton._angulo = 0.0
	raton._modelo.rotation.y = 0.0
	raton.vida = raton.vida_max
	raton._kit._vida = raton.vida
	for quien_ in [raton, actor]:                           # a los dos los aturden con el reloj de la escena
		var e: Node = quien_.get_node_or_null("Estados")
		if e == null:
			e = EstadosReloj.new()
			e.name = "Estados"
			e.objetivo = quien_
			quien_.add_child(e)
		for q in e.activos.keys():
			e.activos[q]["hasta"] = -1.0
	raton.puede_atacar_estados = true
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(raton) and raton._estado != "ko":
		if not solo and not raton._kit.ocupado():
			raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
			raton._kit._garfio = 9.0
			raton._kit._salto = 9.0
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 0.6, 0), ang, alt, dist)
		letrero.text = "Cabra montañista · vida %d %% · calidad %d · %s\n1 cabezazo  2 gancho  3 garfio  4 salto  7 le pegan  8 aturdida  9 gana  0 derrota  G gesto\nP pelea sola: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, raton._kit._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and is_instance_valid(raton) and raton._estado != "ko":
		match ev.keycode:
			KEY_1, KEY_2:
				_golpe(CGOLPES[ev.keycode - KEY_1])
				return
			KEY_3:
				raton._kit._hacer("garfio")
				return
			KEY_4:
				raton._kit._hacer("salto")
				return
			KEY_5, KEY_6:
				return
	super(ev)


## Cuántos segundos pasan hasta que el jugador pierde vida (-1 = no la pierde), haciendo `hacer(t)` cada cuadro.
func _cuando_pega(s: float, hacer := Callable()) -> Array:
	var v0: float = actor.vida
	var cuando := [-1.0, 0.0]
	await _espera(s, func(t: float) -> void:
		if hacer.is_valid():
			hacer.call(t)
		if cuando[0] < 0.0 and actor.vida < v0:
			cuando[0] = t)
	cuando[1] = (v0 - actor.vida) / float(ficha.ataque)
	return cuando


func _aturdido() -> bool:
	var e = Estados.si_hay(actor)
	return e != null and e.tiene("aturdido")


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + ["Idle", "Guardia", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"]:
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
	_ok(not ResourceLoader.exists("res://arte3d/monstruos_bajo/cabra_montes/modelo.glb"), "no quedó el modelo viejo de celular")

	print("golpes normales, con el jugador quieto:")
	for g in CGOLPES:
		_acomodar(1.2)
		await _espera(0.3)
		_golpe(g)
		var en_pega := [0.0]
		var r: Array = await _cuando_pega(1.3, func(_t: float) -> void:
			if en_pega[0] == 0.0 and kit._pega == INF and kit._que == kit.GOLPE:
				en_pega[0] = kit._t)
		_ok(r[1] >= 0.84 and r[1] <= 1.16 and absf(r[0] - 0.2475) < 0.06, "%-9s pega a los %.2f s (en su segundo %.2f) y quita %.2f veces su ataque" % [g, r[0], float(kit.golpes[g][0]), r[1]])

	print("garfio:")
	for esquiva in [false, true]:
		_acomodar(2.1)
		await _espera(0.3)
		var d0: float = (actor.global_position - raton.global_position).length()
		var plantado: bool = kit._hacer("garfio") and kit.ocupado()
		var aturde := [-1.0, -1.0]
		var r: Array = await _cuando_pega(3.0, func(t: float) -> void:
			actor.entrada = Vector2.ZERO
			if esquiva and t > 0.65 and t < 1.05:
				_andar(Vector3.RIGHT)
			if _aturdido() and aturde[0] < 0.0:
				aturde[0] = t
			if not _aturdido() and aturde[0] >= 0.0 and aturde[1] < 0.0:
				aturde[1] = t)
		var d1: float = (actor.global_position - raton.global_position).length()
		if esquiva:
			_ok(plantado and r[1] == 0.0 and aturde[0] < 0.0, "saliendo de la marca a los 0,2 s de verla se esquiva (quita %.2f)" % r[1])
		else:
			_ok(plantado and absf(r[0] - 1.10) < 0.07 and r[1] > 0.8 and r[1] < 1.2, "engancha a los %.2f s y quita %.2f veces su ataque" % [r[0], r[1]])
			_ok(aturde[0] >= 0.0 and aturde[1] > 0.0 and aturde[1] - aturde[0] < 1.0 and not _aturdido(),
					"lo aturde %.2f s y se suelta solo (no lo encierra)" % (aturde[1] - aturde[0]))
			_ok(d0 - d1 > 0.5 and d0 - d1 < 1.4 and not kit.ocupado(), "lo acerca %.2f bloques de dos tirones (de %.1f a %.1f) y después sigue" % [d0 - d1, d0, d1])

	print("salto de cumbre:")
	for esquiva in [false, true]:
		_acomodar(1.55)
		await _espera(0.3)
		var plantado: bool = kit._hacer("salto") and kit.ocupado()
		var alto := [0.0]
		var r: Array = await _cuando_pega(3.0, func(t: float) -> void:
			actor.entrada = Vector2.ZERO
			alto[0] = maxf(alto[0], kit.sube)
			if esquiva and t > 0.85 and t < 1.30:
				_andar(Vector3.BACK))
		if esquiva:
			_ok(plantado and r[1] == 0.0 and not _aturdido(), "con un paso atrás se esquiva (quita %.2f)" % r[1])
		else:
			_ok(plantado and absf(r[0] - 1.38) < 0.07 and r[1] > 0.8 and r[1] < 1.2 and not _aturdido() and alto[0] > 1.0 and not kit.ocupado(),
					"cae a los %.2f s, quita %.2f, no aturde, el nombre sube con ella %.2f bloques y después sigue" % [r[0], r[1], alto[0]])

	print("pelea entera contra un jugador que se queda, 40 segundos:")
	var cuenta := {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 2.0)))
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
		kit._vida = raton.vida
		raton.origen = raton.global_position)
	var golpeo := int(round((v0 - actor.vida) / ataque))
	_ok(vio[0] == "Te_vio", "primero se sorprende (%s)" % vio[0])
	_ok(golpeo >= 20 and golpeo <= 27, "le quitó %d veces su ataque (uno cada 1,6 s son 25, igual que antes)" % golpeo)
	var propios: int = int(cuenta.get("Garfio", 0)) + int(cuenta.get("Salto_cumbre", 0))
	_ok(propios >= 2 and propios <= 7 and cuenta.size() >= 4, "usó %s" % str(cuenta))

	print("quieta, 90 segundos (sin nadie a la vista: es agresiva y si no, sale a pelear):")
	cuenta = {}
	_nuevo()
	kit = raton._kit
	actor.set("invisible", true)
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.5, 12.0)
	var lejos := [0.0]
	await _espera(90.0, func(_t: float) -> void:
		cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01)
		lejos[0] = maxf(lejos[0], Vector2(raton.global_position.x - centro.x, raton.global_position.z - centro.z).length()))
	_ok(cuenta.has("Caminar") and cuenta.has("Idle") and cuenta.size() >= 4 and not cuenta.has("Correr") and lejos[0] < 6.5, "segundos en cada animación: %s" % str(cuenta))

	print("le pegan, la frenan:")
	_acomodar(3.0)
	actor.colocar(_piso(centro + Vector3(0, 0, 3.0)))
	raton._estado = "paseo"
	raton._espera = 99.0
	kit._estado = "paseo"
	kit._soltar()
	kit._descanso = 99.0
	await _espera(0.4)
	raton._estado = "caza"
	kit._estado = "caza"
	raton._enfriamiento = 99.0
	raton.puede_mover_estados = false
	actor.set("invisible", false)
	raton.recibir_golpe(10)
	await _espera(0.1)
	_ok(kit._clip == "Impacto", "un golpe: %s" % kit._clip)
	await _espera(0.8)
	raton.recibir_golpe(int(raton.vida_max * 0.45))
	await _espera(0.1)
	_ok(kit._clip == "Impacto_fuerte", "uno grande: %s" % kit._clip)
	await _espera(1.5)
	_ok(kit._clip == "Guardia", "y vuelve a estar en guardia (%s)" % kit._clip)
	for q in ["aturdido", "congelado"]:
		for cual in ["garfio", "salto"]:
			_acomodar(1.8)
			var e: Node = raton.get_node("Estados")
			kit._hacer(cual)
			await _espera(0.5)
			var iba: bool = kit.ocupado()
			var v1: float = actor.vida
			e.aplicar(q, 0.9, 0.0, actor.global_position)
			await _espera(2.0)
			_ok(iba and not kit.ocupado() and actor.vida == v1 and not _aturdido() and kit.sube == 0.0, "%s en pleno %s: lo pierde y no pega (%s)" % [q, cual, kit._clip])
	raton.puede_mover_estados = true

	print("la persigue y se rinde:")
	_acomodar(1.2)
	actor.colocar(_piso(centro + Vector3(0, 0, 8)))
	var corrio := [false]
	await _espera(1.5, func(_t: float) -> void: corrio[0] = corrio[0] or kit._clip == "Correr")
	_ok(corrio[0], "corre con su animación (velocidad %.2f de la que calza)" % kit.anim.speed_scale)
	seed(3)
	var burla := false
	for k in 8:
		_acomodar(1.2)
		await _espera(0.2)
		actor.ko = k % 2 == 0
		actor.set("invisible", k % 2 == 1)
		await _espera(0.3)
		if k == 0:
			_ok(kit._clip == "Baila" and kit.ocupado(), "derrotó al jugador: %s" % kit._clip)
		elif k % 2 == 1 and kit._clip == "Cumbre":
			burla = true
		actor.ko = false
		actor.set("invisible", false)
	_ok(burla, "si se le escapa, clava la banderita y canta")

	print("como la ven los demás jugadores (réplica):")
	_nuevo()
	kit = raton._kit
	raton.replica = true
	actor.colocar(_piso(centro + Vector3(0, 0, 4)))
	var vistos := {}
	await _espera(5.0, func(t: float) -> void:
		raton.destino_red = centro + Vector3(0, 0, minf(t * 2.6, 9.0))
		vistos[kit._clip] = true)
	_ok(vistos.has("Correr"), "se mueve con sus animaciones: %s" % str(vistos.keys()))
	actor.colocar(_piso(centro + Vector3(0, 0, 1.8)))
	raton.global_position = centro
	raton.destino_red = centro
	var v2: float = actor.vida
	kit.acto_red("salto", [])
	await _espera(2.0)
	_ok(actor.vida == v2 and not _aturdido(), "en las copias el salto no daña a quien mira")

	print("qué malla se dibuja (mide 1,07: de lejos se ve más grande que el ratón):")
	_nuevo()
	kit = raton._kit
	raton._espera = 999.0
	kit._descanso = 999.0
	actor.set("invisible", true)
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [1.6, 4.0, 14.0, 30.0]:
			cam.position = centro + Vector3(0, 0.6, -d)
			cam.look_at(centro + Vector3(0, 0.4, 0))
			await _espera(0.8)                          # de lejos se mira la cámara cada cinco cuadros atendidos: el salto de 30 a 1,6 bloques tarda en verse
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[0].begins_with("Media" if q == 3 else "Entera") and ve[3].begins_with("Baja") and not ve[2].begins_with("Entera"), "calidad %d: a 1,6 · 4 · 14 · 30 bloques se ve %s" % [q, str(ve)])
	calidad = 0
	raton.poner_calidad(0)
	actor.set("invisible", false)
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)

	print("muere:")
	await _espera(0.5)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var t := 0.0
	var hizo := ""
	while is_instance_valid(raton) and t < 8.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > 1.0 and hizo == "":
			hizo = kit._clip
	_ok(hizo == "Muerte" and t > 2.9 and t < 4.0, "hace %s y desaparece a los %.1f s" % [hizo, t])
	await _espera(3.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)

	print("la Cabra de hielo y el Carnero del rayo siguen como eran:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id in ["cabra_hielo", "carnero_rayo"]:
			raton = _otro(Vector3.ZERO, f)
			var malla := raton._escena_modelo.resource_path as String
			_ok(raton._kit == null and malla.contains("/cabra_antigua/") and str(f.modelo) == "cabra_montes", "%s: %s" % [f.nombre, malla])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/cabra_antigua/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
			raton.free()
	print("OK Cabra montañista" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


# ------------------------------------------------------------------ fotos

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
		_acomodar(1.8 if cual in ["garfio", "salto"] else 1.25)
		await _espera(0.5)
		if CGOLPES.has(cual):
			_golpe(cual)
		elif CACCIONES.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		else:
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar(raton.global_position + Vector3(0, 0.6, 0.6), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
