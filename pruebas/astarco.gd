extends "res://pruebas/bastionte.gd"
## Astarco, el gran ciervo; Saeta, la garza arquera que va de pie en su nido; y los polluelos Pin y Pon, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlos y probarlos.
## Abrir pruebas/astarco.tscn y darle F6.
##   1 flecha (el ataque básico: mantener apretado para repetirlo) · 2 abanico · 3 lluvia · 4 marca · 5 raíces · 6 brinco · 7 coz · 8 embestida · 9 vuelo · 0 primavera (con las astas llenas)
##   X siguiente animación · G le llena las astas de savia · H golpe · K desmayo (otra vez: se levanta) · V cámara del jugador · C calidad · WASD mueve al gato: Astarco lo sigue
##
## Sin mirar: graba_godot.py corre pruebas/astarco.tscn PRUEBA=1
## Láminas: graba_godot.py fotos pruebas/astarco.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno (o ataques)   (las junta herramientas/astarco_lamina.py)
## Video: graba_godot.py video pruebas/astarco.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1 PARTE=vida (o ataques)

const Astarco := preload("res://juego3d/mascotas/astarco/astarco.gd")
const GOLPES: Array[StringName] = [&"flecha", &"abanico", &"lluvia", &"marca", &"raices", &"brinco", &"coz", &"embestida", &"vuelo", &"primavera"]
const RAPIDO := {&"caminar": 0.95, &"correr": 3.4, &"sprint": 7.4}      # a cuántos bloques por segundo las patas no patinan
const VIDA := ["presenta", "paseo", "galope", "comida", "vuelito", "lame", "acicala", "siente", "desmayo", "duerme", "saludo"]
const PELEA := ["basico", "abanico", "lluvia", "marca", "raices", "brinco", "coz", "embestida", "vuelo", "primavera", "equipo"]

var ast: Node3D = null                                      # el mismo que mascota, con su nombre


func _id() -> String:
	return "astarco"


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Astarco.new()
	m.calidad = calidad
	arena.add_child(m)
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	ast = m
	m.pega.connect(_pega)
	return m


func _paso(_clip_: StringName, que: StringName) -> void:
	match que:
		&"caida": cam.sacudir(0.06, 0.35)
		&"sale_raices": cam.sacudir(0.07, 0.35)
		&"sale_primavera": cam.sacudir(0.12, 0.5)
		&"topetazo": cam.sacudir(0.14, 0.45)
		&"patada": cam.sacudir(0.10, 0.35)


# ------------------------------------------------------------------ lo que haría el juego cuando llega un golpe: acá solo mueve a los de utilería

func _de(quien: Variant) -> Rival:
	for r in rivales:
		if is_instance_valid(quien) and r.n == quien: return r
	return null


## Cambia de a poco un valor del material del ratón.
func _pinta(r: Rival, que: String, de: Variant, a: Variant, dura: float, espera := 0.0) -> void:
	var ms := []
	for q in r._m.find_children("*", "MeshInstance3D", true, false): ms.append(q.material_override)
	var tw := create_tween()
	if espera > 0.0: tw.tween_interval(espera)
	tw.tween_method(func(u: float) -> void:
		for m in ms: (m as ShaderMaterial).set_shader_parameter(que, lerp(de, a, u)), 0.0, 1.0, maxf(dura, 0.01))


func _limpio(r: Rival) -> void:
	for q in r._m.find_children("*", "MeshInstance3D", true, false):
		for p in [["piedra", 0.0], ["calor", 0.0], ["luz_calida", Vector3.ONE], ["flash_blanco", 0.0]]: (q.material_override as ShaderMaterial).set_shader_parameter(p[0], p[1])
	r.ap.speed_scale = 1.0


func _encogido(r: Rival, f: Vector3, fuerza: float) -> void:
	r.meta = Vector3.INF
	r.ap.play("Impacto", 0.03, 1.5)
	r.ap.seek(0.0)
	r.v = f * fuerza
	_pinta(r, "flash_blanco", 0.8, 0.0, 0.25)


func _pega(ataque: StringName, donde: Vector3, quien: Variant, parte: int) -> void:
	var f: Vector3 = ast.global_basis.z.normalized()
	var r := _de(quien)
	match ataque:
		&"flecha", &"brinco":
			if r != null: _encogido(r, f, 0.9 if ataque == &"flecha" else 1.6)
		&"abanico":
			for q in rivales:
				if q.n.visible and ((q.n.global_position - donde) * Vector3(1, 0, 1)).length() < 0.9: _encogido(q, f, 1.5)
		&"lluvia", &"vuelo":
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and d.length() < (0.75 if ataque == &"lluvia" else 0.5): _encogido(q, d.normalized(), 0.5)
		&"marca":
			if r != null: _encogido(r, f, 0.5)
		&"raices":
			if r != null and parte == 0:                       # queda agarrado: no camina, y tironea
				_encogido(r, f, 0.3)
				var tw := create_tween()
				tw.tween_interval(0.45)
				tw.tween_callback(func() -> void: r.ap.play("Sorpresa", 0.12, 1.5))
				tw.tween_interval(0.9)
				tw.tween_callback(func() -> void: r.ap.play("Impacto", 0.12, 0.9))
			elif r != null: _encogido(r, f, 1.2)
		&"coz":
			for q in rivales:
				var d := (q.n.global_position - ast.global_position) * Vector3(1, 0, 1)
				if q.n.visible and d.length() < 2.0 and d.normalized().dot(-f) > 0.5:
					q.vuela(-f + d.normalized() * 0.3, 7.0, 5.0)
					_pinta(q, "flash_blanco", 1.0, 0.0, 0.3)
		&"embestida":
			cam.sacudir(0.10, 0.4)
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and not q.volando and d.length() < 1.5:
					q.vuela(f + d.normalized() * 0.5, 5.0 + randf() * 2.0, 6.4 + randf() * 1.6)
					_pinta(q, "flash_blanco", 1.0, 0.0, 0.35)
		&"primavera":
			cam.sacudir(0.05 if parte < 90 else 0.16, 0.5)
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and not q.volando and d.length() < (0.8 if parte < 90 else 2.8):
					q.vuela(f * 1.0 + d.normalized() * 0.7, 5.5 + randf() * 2.0, 5.6 + randf() * 1.6)
					_pinta(q, "flash_blanco", 1.0, 0.0, 0.4)


## Camina, trota y galopa detrás de su dueño. Mientras ataca se mueve solo.
func _llevar(dt: float) -> void:
	if ast.clip() in Astarco.ATAQUES:
		_vel = Vector3.ZERO
		if not quieto_mira: mira = ast.rotation.y
		return
	if sigue:
		var g: float = actor._angulo
		var meta := actor.global_position + Vector3(cos(g), 0, -sin(g)) * -2.0 + Vector3(sin(g), 0, cos(g)) * 0.15
		var d := (meta - mascota.global_position) * Vector3(1, 0, 1)
		_vel = _vel.lerp((d * 3.0).limit_length(8.0), 1.0 - exp(-5.0 * dt))
		if _vel.length() < 0.25: _vel = Vector3.ZERO
	else: _vel = _vel.lerp(Vector3.ZERO, 1.0 - exp(-7.0 * dt))
	var p: Vector3 = mascota.global_position + _vel * dt
	p.y = lerpf(mascota.global_position.y, _piso(p).y, 1.0 - exp(-12.0 * dt))
	mascota.global_position = p
	var r := _vel.length()
	var hacia: float = atan2(_vel.x, _vel.z) if r > 0.5 else (mira if quieto_mira else float(actor._angulo))
	mascota.rotation.y = lerp_angle(mascota.rotation.y, hacia, 1.0 - exp(-5.0 * dt))
	if sigue and (mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint"] or Astarco.RATOS.has(mascota.clip())):
		if r > 0.4 or RAPIDO.has(mascota.clip()): mascota.anima(&"idle" if r < 0.4 else (&"caminar" if r < 1.8 else (&"correr" if r < 5.2 else &"sprint")), 0.2)
		mascota.anim.speed_scale = clampf(r / float(RAPIDO.get(mascota.clip(), 1.0)), 0.7, 1.7) if r > 0.4 else 1.0


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if mascota == null:
		return
	if OS.get_environment("FOTOS") == "":
		_llevar(delta)
	for a in aliados:
		a.avanza(delta, _piso)
	for r in rivales:
		r.avanza(delta)
	if _automatico():
		return
	if Input.is_key_pressed(KEY_1): _apretado()
	if not del_jugador:
		_mirar(mascota.global_position + Vector3(0, 1.2, 0), ang, alt, dist)
	letrero.text = "Astarco · %s · savia %d de 8 · calidad %d\n1 flecha (mantener)  2 abanico  3 lluvia  4 marca  5 raíces  6 brinco  7 coz  8 embestida  9 vuelo  0 primavera%s\nX animación   G llena las astas   H golpe   K desmayo   V cámara del jugador   C calidad   WASD mueve al gato" % [
			ast.clip(), ast.savia, calidad, "" if ast.primavera_lista() else " (falta savia)"]


func _cercano() -> Node3D:
	var cerca := rivales.filter(func(r: Rival) -> bool: return r.n.visible)
	cerca.sort_custom(func(a: Rival, b: Rival) -> bool: return a.n.global_position.distance_to(ast.global_position) < b.n.global_position.distance_to(ast.global_position))
	return cerca[0].n if not cerca.is_empty() else null


func _apretado() -> void:
	if ast.puede_atacar():
		sigue = false
		ast.anim.speed_scale = 1.0
		ast.enemigo = _cercano()
		ast.basico()


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = 9 if ev.keycode == KEY_0 else ev.keycode - KEY_1
		if k >= 0 and k < GOLPES.size():
			if k == 0 or (GOLPES[k] == &"primavera" and not ast.primavera_lista()) or not ast.puede_atacar():
				return
			sigue = false
			ast.anim.speed_scale = 1.0
			ast.enemigo = _cercano()
			ast.otros = rivales.filter(func(r: Rival) -> bool: return r.n.visible).map(func(r: Rival) -> Node3D: return r.n)
			ast.anima(GOLPES[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Astarco.Eventos.CLIPS.keys()
				_clip = (_clip + 1) % l.size()
				sigue = false
				ast.anim.speed_scale = 1.0
				ast.anima(l[_clip])
				return
			KEY_G:
				ast.poner_savia(8)
				return
			KEY_H:
				ast.anima(&"recibir_golpe")
				return
			KEY_K:
				ast.anima(&"levantarse" if ast.clip() == &"ko" else &"ko")
				return
	super(ev)


# ------------------------------------------------------------------ lugares

func _poner(l: Array, d: Array, r: Array, seguir := false) -> void:
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	ast.fx.limpia()
	ast.enemigo = null
	ast.otros = []
	ast.anim.speed_scale = 1.0
	ast._clip = &""
	ast.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	ast.rotation.y = mira
	ast._mirada = Vector2.ZERO
	ast._ella = Vector2.ZERO
	ast._ella_meta = Vector2.ZERO
	ast._apunte = Quaternion.IDENTITY
	ast._agacha = 0.0
	ast._marca_queda = 0.0
	ast._chicos.fill(0.0)
	ast._chicos_meta.fill(0.0)
	_con_savia(0)
	for q in ast._v: ast._v[q] = {"pupila": 0.70, "cuerda_luz": 0.25}.get(q, 0.0)
	ast.anim.stop()
	ast.anima(&"idle", 0.0)
	ast.anim.seek(randf() * 0.3, true)
	actor.entrada = Vector2.ZERO
	if is_instance_valid(actor._ocio):                        # que no se siente a lamerse en medio de la toma
		actor._ocio.queue_free()
		actor._ocio = null
	actor.colocar(_piso(centro + Vector3(d[0], 0, d[1])))
	actor._angulo = deg_to_rad(d[2])
	actor.modelo.rotation.y = actor._angulo
	for k in rivales.size():
		rivales[k].guarda(k >= r.size())
		if k < r.size():
			rivales[k].pon(centro + Vector3(r[k][0], 0, r[k][1]), deg_to_rad(r[k][2]))
			rivales[k].rapidez = 2.6
			_limpio(rivales[k])


## La savia ya arriba, sin la animación ni el sonido.
func _con_savia(n: int) -> void:
	var a: bool = ast.con_efectos
	var s: bool = ast.con_sonido
	ast.con_efectos = false
	ast.con_sonido = false
	ast.savia = n
	ast.con_efectos = a
	ast.con_sonido = s
	ast._v.savia = 1.10 * n / 8.0


func _h(n: String, mas := Vector3.ZERO) -> Vector3:
	return ast.hueso(n, mas)


## Él y un rival adelante, para las fotos.
func _duelo() -> void:
	_poner([-1.6, 0, 90], [-30, -1.5, 90], [[3.0, 0, -90]])
	_con_savia(3)
	ast.enemigo = rivales[0].n


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	ast.se_entretiene = false
	ast.vuelve = false
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		calidad = int(q[5]) if q.size() > 5 else 0
		_duelo()
		ast.poner_calidad(calidad)
		for k in 8:
			await get_tree().process_frame
		if q[0] == "primavera": _con_savia(8)
		ast.anima(StringName(q[0]), 0.0)
		var t := 0.0
		for s in q[1].split("+", false):
			await _pasa(float(s) - t)
			t = float(s)
			cam.fov = 46
			_mirar(centro + Vector3(float(q[6]) if q.size() > 6 else 0.0, float(q[7]) if q.size() > 7 else 1.2, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
			await ultimo.listo
			await _sacar("%s/f_%03d.png" % [carpeta, n])
			n += 1


# ------------------------------------------------------------------ láminas

func _lamina(d: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	ast.se_entretiene = false
	ast.vuelve = false
	ast.mira_a = null
	await call("_lamina_" + (OS.get_environment("PARTE") if OS.get_environment("PARTE") != "" else "diseno"), d)


## Con SOLO=nombre+nombre saca nada más que esas fotos.
func _foto(ruta: String, foco: Vector3, giro: float, altura: float, d: float, y: float, campo: float, espera := 0.3) -> void:
	var solo := OS.get_environment("SOLO")
	await super(ruta if solo == "" or ruta.get_file() in solo.split("+") else "", foco, giro, altura, d, y, campo, espera)


func _lamina_diseno(d: String) -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_savia(5)
	await _foto(d + "/ahora", centro + Vector3(0.10, 0, 0), 146, 4, 5.5, 1.44, 40, 1.5)
	await _foto(d + "/cara", centro + Vector3(0.40, 0, 0), 100, 3, 5.1, 1.46, 40, 0.6)
	await _foto(d + "/lado", centro + Vector3(0.10, 0, 0), 178, 4, 5.4, 1.35, 40, 0.2)
	await _foto(d + "/atras", centro + Vector3(-0.05, 0, 0), 224, 12, 5.3, 1.32, 40, 0.2)
	_poner([-0.10, 1.05, 82], [0.35, -0.95, 88], [])
	_con_savia(5)
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.15), 92, 5, 6.2, 1.34, 40, 1.5)
	# la familia, de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_savia(3)
	await _pasa(0.6)
	await _foto(d + "/rostro", _h("Cabeza", Vector3(0, 0.08, 0.10)), 126, 3, 1.75, 0.0, 40, 0.42)
	await _foto(d + "/saeta", _h("G_Cabeza") + Vector3(-0.02, -0.27, 0), 176, 4, 1.62, 0.0, 40, 0.1)
	await _foto(d + "/nido", _h("Nido") + Vector3(0, 0.12, 0), 168, 13, 1.15, 0.0, 38, 0.1)
	for q in [["comida", &"comida", 1.04, 160, 14, 2.5, 1.72, -0.10], ["vuelito", &"primer_vuelo", 1.62, 150, 8, 2.1, 1.72, -0.12], ["lame", &"lame", 1.16, 216, 14, 2.3, 1.68, 0.05]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		ast.anima(q[1], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[7], 0, 0), q[3], q[4], q[5], q[6], 39, q[2])
	# la savia que sube por las astas
	for q in [["savia_1", 0], ["savia_2", 3], ["savia_3", 6], ["savia_4", 8]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_savia(q[1])
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(0.42, 0, 0), 126, 2, 2.6, 2.20, 40, 1.5)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_savia(3)
	await _pasa(0.6)
	await _foto(d + "/pechera", _h("Pecho", Vector3(0, 0.16, 0.24)), 132, 6, 1.35, 0.0, 40, 0.1)
	await _foto(d + "/montura", _h("Cuerpo", Vector3(0.18, -0.02, -0.04)), 176, 10, 1.45, 0.0, 40, 0.1)
	await _foto(d + "/trenza", _h("Trenza_R_2", Vector3(0, 0.06, 0)), 168, 4, 0.85, 0.0, 40, 0.1)
	await _foto(d + "/ala", _h("G_Ante_R", Vector3(0, -0.06, 0)), 186, 4, 1.05, 0.0, 40, 0.1)
	await _foto(d + "/pintas", _h("Cadera", Vector3(0.10, 0.02, -0.02)), 206, 22, 1.35, 0.0, 40, 0.1)
	ast.anima(&"flecha_1", 0.0)
	await _pasa(0.34)
	await _foto(d + "/arco", _h("Arco", Vector3(-0.06, 0.02, 0)), 164, 3, 1.55, 0.0, 40, 0.02)
	# lo que sienten
	for q in [[&"victoria", 1.10, 118, 0, 5.6, 1.85], [&"reverencia", 1.20, 124, 6, 4.9, 1.10], [&"enojo", 1.14, 122, 5, 4.6, 1.30], [&"miedo", 0.60, 134, 4, 4.2, 1.60], [&"alegria", 0.92, 124, 4, 4.7, 1.45], [&"tristeza", 1.35, 148, 8, 3.9, 1.45],
			[&"afecto", 0.92, 148, 6, 2.7, 1.72], [&"sorpresa", 0.30, 128, 4, 4.6, 1.55], [&"acicala", 2.90, 156, 5, 2.2, 2.25], [&"dormir", 1.90, 138, 11, 3.9, 0.98], [&"ko", 2.20, 84, 13, 4.3, 0.72], [&"recuperar_aturdimiento", 0.32, 150, 8, 3.6, 1.75]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_savia(3)
		ast.anima(q[0], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3({&"ko": 0.35, &"acicala": -0.15, &"dormir": 0.42, &"afecto": 0.22}.get(q[0], 0.08), 0, -0.45 if q[0] == &"ko" else 0.0), q[2], q[3], q[4], q[5], 41, q[1])
	# el equipo: los cinco
	_poner([-0.9, 0.95, 58], [0.55, -0.30, 90], [])
	_con_savia(6)
	var c := _companeros([["bastionte", -0.55, -2.95, 102, 0.95], ["cromante", 0.95, -1.45, 97, 0.82], ["lumisan", -0.55, 3.85, 70, 0.92], ["zarpamiel", 0.95, 2.15, 80, 0.90]])
	await _foto(d + "/equipo", centro + Vector3(0, 0, 0.45), 92, 6, 7.5, 1.36, 45, 1.2)
	for m in c.values(): m.queue_free()


func _lamina_ataques(d: String) -> void:
	var uno := [[2.6, 0, -90]]
	var tres := [[2.6, 0, -90], [2.3, -1.45, -78], [2.3, 1.45, -102]]
	var grupo := [[2.2, 0, -90], [1.3, 0.9, -110], [3.0, -0.8, -70], [1.5, -1.0, -60], [3.1, 0.8, -120]]
	var trio := [[1.4, 0.4, -90], [2.2, -0.6, -80], [2.8, 0.6, -100]]
	for q in [["flecha_1", &"flecha_1", 0.36, [-2.6, 0, 90], uno, 3, -2.45, 156, 4, 3.1, 1.92, 44], ["flecha_2", &"flecha_1", 0.50, [-2.6, 0, 90], uno, 3, -0.40, 166, 8, 6.2, 1.12, 46], ["flecha_3", &"flecha_1", 0.72, [-2.6, 0, 90], uno, 3, 2.10, 158, 8, 3.2, 0.62, 44],
			["abanico_1", &"abanico", 0.78, [-2.7, 0, 90], tres, 4, -2.45, 156, 9, 2.9, 2.02, 45], ["abanico_2", &"abanico", 1.02, [-2.7, 0, 90], tres, 4, 0.05, 206, 17, 6.4, 0.95, 48],
			["lluvia_1", &"lluvia", 1.06, [-3.1, 0, 90], grupo, 4, -2.8, 146, -5, 5.0, 2.40, 47], ["lluvia_2", &"lluvia", 2.05, [-3.1, 0, 90], grupo, 4, 0.95, 156, 15, 6.4, 1.05, 49],
			["marca_1", &"marca", 0.30, [-2.6, 0, 90], uno, 5, -2.35, 158, 4, 3.2, 2.02, 45], ["marca_2", &"marca", 1.42, [-2.6, 0, 90], uno, 5, 1.95, 160, 7, 3.4, 0.86, 45],
			["raices_1", &"raices", 1.36, [-3.0, 0, 90], [[1.6, 0, -90]], 5, -2.70, 156, 4, 3.8, 1.72, 44], ["raices_2", &"raices", 1.78, [-3.0, 0, 90], [[1.6, 0, -90]], 5, 1.45, 158, 13, 3.4, 0.66, 44], ["raices_3", &"raices", 2.75, [-3.0, 0, 90], [[1.6, 0, -90]], 5, 1.55, 168, 13, 2.6, 0.56, 42],
			["brinco", &"brinco", 0.62, [0.9, 0, 90], [[2.35, 0, -90]], 5, 0.55, 162, 3, 6.0, 1.78, 48], ["coz", &"coz", 0.52, [0, 0, 90], [[-1.35, 0.1, 90]], 5, -0.75, 192, 4, 5.5, 1.45, 46],
			["embestida_1", &"embestida", 0.72, [-7.2, 0, 90], [[1.8, 0, -90], [2.2, 0.75, -100], [2.4, -0.7, -80]], 7, -6.7, 134, 4, 4.4, 1.12, 45], ["embestida_2", &"embestida", 1.38, [-7.2, 0, 90], [[1.8, 0, -90], [2.2, 0.75, -100], [2.4, -0.7, -80]], 7, -1.9, 156, 5, 5.6, 1.10, 47], ["embestida_3", &"embestida", 1.82, [-7.2, 0, 90], [[1.8, 0, -90], [2.2, 0.75, -100], [2.4, -0.7, -80]], 7, 1.0, 164, 7, 5.6, 1.20, 48],
			["vuelo_1", &"vuelo", 1.10, [-2.4, 0, 90], trio, 7, 0.10, 160, 4, 5.8, 1.72, 48], ["vuelo_2", &"vuelo", 1.62, [-2.4, 0, 90], trio, 7, 0.75, 172, 8, 6.0, 1.50, 47]]:
		_poner(q[3], [-30, 0, 90], q[4])
		seed(21)
		_con_savia(q[5])
		for r in rivales: r.ap.seek(0.4, true)
		ast.enemigo = rivales[0].n
		if q[1] in [&"abanico", &"vuelo"]: ast.otros = [rivales[2].n, rivales[1].n]
		ast.anima(q[1], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[7], q[8], q[9], q[10], q[11], q[2])
	# la flecha que dobla: con la marca puesta
	_poner([-2.6, 0, 90], [-30, 0, 90], uno)
	seed(5)
	_con_savia(5)
	ast.enemigo = rivales[0].n
	ast.avisa(&"marca", ast.punto(ast.enemigo), ast.enemigo)
	ast.fx._huella([ast.enemigo])
	await _pasa(0.6)
	ast.anima(&"flecha_1", 0.0)
	await _foto(d + "/marca_3", centro + Vector3(-0.35, 0, 0), 192, 18, 6.4, 1.10, 46, 0.58)
	# la primavera, contra un jefe
	for q in [["primavera_1", 1.70, -3.15, 154, 3, 4.6, 1.72, 46], ["primavera_2", 2.36, 0.1, 172, 9, 7.6, 1.35, 50], ["primavera_3", 2.86, 1.7, 180, 13, 8.8, 1.10, 50], ["primavera_4", 3.34, 2.2, 160, 17, 6.6, 0.75, 49]]:
		_poner([-3.4, 0, 90], [-30, 0, 90], [])
		seed(21)
		_con_savia(8)
		var j := _jefe(centro + Vector3(4.6 if q[1] < 2.5 else 6.6, 0, 0), deg_to_rad(-90))
		(j[1] as AnimationPlayer).play("Guardia" if q[1] < 2.5 else "Embestida_frena", 0.0)
		(j[1] as AnimationPlayer).seek(0.0 if q[1] < 2.5 else 0.3, true)
		var pecho := Node3D.new()
		arena.add_child(pecho)
		pecho.global_position = _piso(centro + Vector3(2.9, 0, 0)) + Vector3.UP * 0.35
		ast.enemigo = pecho
		ast.anima(&"primavera", 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[2], 0, 0), q[3], q[4], q[5], q[6], q[7], q[1])
		(j[0] as Node3D).queue_free()
		pecho.queue_free()


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(54)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 56)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ast.se_entretiene = false
	for k in 4:
		await get_tree().process_frame
	var solo_ := OS.get_environment("SOLO")
	var parte := OS.get_environment("PARTE")
	var lista: Array = VIDA + PELEA if parte == "" else (VIDA if parte == "vida" else PELEA)
	for q in lista:
		if solo_ == "" or solo_.split("+").has(q):
			await call("_toma_" + q)


static func _pul(t: float, a: float, b: float, c: float, d: float) -> float: return smoothstep(a, b, t) * (1.0 - smoothstep(c, d, t))


## Un gesto cualquiera, quieto en su lugar, con la cámara que se mueve despacio.
func _gesto(clip: StringName, dura: float, llaves: Array, foco := Vector3.ZERO, savia := 0, desde := 0.0) -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_savia(savia)
	ast.mira_a = null
	ast.anima(clip, 0.0)
	if desde > 0.0: ast.anim.seek(desde, true)
	await _rodar(dura, func(t: float) -> void: _camara(centro + foco, t, llaves))


func _toma_presenta() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	ast.mira_a = null
	_dice("Astarco, el gran ciervo")
	var cosas := _una_vez([[1.75, func() -> void: _dice("Saeta, la garza arquera")], [3.35, func() -> void: _dice("Y en el nido, sus polluelos:\nPin y Pon")]])
	await _rodar(5.4, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(1.45, 2.2, t)
		var w := smoothstep(3.1, 3.8, t)
		_camara((centro + Vector3(0.35, 0, 0)).lerp(centro + Vector3(-0.22, 0, 0), u).lerp(centro + Vector3(-0.20, 0, 0.05), w), t, [[0.0, 112, 1, 4.6, 1.05, 42], [1.45, 124, 3, 3.9, 1.35, 42], [2.2, 136, 4, 2.6, 2.20, 40], [3.1, 142, 5, 2.4, 2.22, 40], [3.8, 158, 15, 1.55, 1.42, 38], [5.4, 167, 13, 1.30, 1.40, 38]]))


func _toma_paseo() -> void:
	_poner([-6.6, 1.9, 90], [-6.4, 0, 90], [], true)
	quieto_mira = false
	ast.mira_a = null
	ast.anima(&"correr", 0.0)
	_dice("Acompaña a su dueño a todas partes")
	await _rodar(3.6, func(t: float) -> void:
		_andar(Vector3(1, 0, 0))
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.1, 0)).lerp(ast.global_position, 0.62)
		_camara(medio, t, [[0.0, 48, 6, 6.6, 1.25, 45], [3.6, 78, 5, 5.2, 1.30, 45]]))


## Galope tendido, y un salto por encima de lo que haya.
func _toma_galope() -> void:
	_poner([-10.0, 0, 90], [-30, 0, 90], [])
	ast.mira_a = null
	ast.vuelve = false
	ast.anima(&"sprint", 0.0)
	_dice("Galopa... y salta con toda la familia encima")
	var cosas := _una_vez([[1.90, func() -> void: ast.anima(&"salto", 0.10)], [2.98, func() -> void: ast.anima(&"sprint", 0.16)]])
	await _rodar(3.9, func(t: float) -> void:
		cosas.call(t)
		var v := 7.4 if ast.clip() == &"sprint" else 5.6
		ast.global_position = _piso(ast.global_position + Vector3(v * get_process_delta_time(), 0, 0))
		_camara(ast.global_position + Vector3(0.3, 0, 0), t, [[0.0, 142, 7, 6.2, 1.20, 46], [1.7, 168, 5, 5.4, 1.20, 46], [2.5, 176, 4, 5.6, 1.45, 47], [3.9, 206, 7, 6.0, 1.30, 46]]))
	ast.vuelve = true


func _toma_comida() -> void:
	_dice("Saeta les da de comer, uno por uno")
	await _gesto(&"comida", 3.5, [[0.0, 150, 13, 3.2, 1.85, 40], [0.9, 160, 17, 2.35, 1.72, 38], [2.3, 170, 18, 2.15, 1.68, 38], [3.5, 164, 13, 2.6, 1.80, 39]], Vector3(-0.12, 0, 0))


func _toma_vuelito() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	ast.mira_a = null
	_dice("Pin quiere volar como su mamá...")
	ast.anima(&"primer_vuelo", 0.0)
	var cosas := _una_vez([[2.02, func() -> void: _dice("...y ella siempre lo ataja")]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.10, 0, 0.10), t, [[0.0, 148, 14, 2.3, 1.62, 38], [0.9, 146, 9, 2.1, 1.70, 38], [2.0, 150, 8, 2.2, 1.80, 39], [3.6, 156, 12, 2.0, 1.70, 38]]))


func _toma_lame() -> void:
	_dice("Astarco los cuida a su modo: a lengüetazos")
	await _gesto(&"lame", 3.3, [[0.0, 196, 12, 3.3, 1.75, 41], [1.0, 214, 15, 2.35, 1.66, 39], [2.1, 222, 17, 2.05, 1.60, 38], [3.3, 216, 13, 2.5, 1.70, 40]], Vector3(0.05, 0, 0))


func _toma_acicala() -> void:
	_dice("Ella se peina pluma por pluma...\nhasta que se da cuenta de que la miran")
	await _gesto(&"acicala", 3.30, [[0.0, 146, 5, 2.9, 2.15, 40], [2.2, 152, 5, 2.4, 2.20, 39], [2.55, 156, 5, 1.7, 2.40, 38], [3.30, 156, 5, 1.45, 2.44, 38]], Vector3(-0.18, 0, 0))


func _toma_siente() -> void:
	for q in [["enojo", 2.05, "Se enojan,", [[0.0, 128, 5, 4.9, 1.30, 42], [0.9, 120, 4, 4.5, 1.30, 42], [2.05, 112, 4, 4.2, 1.35, 42]]], ["miedo", 1.95, "se asustan,", [[0.0, 128, 4, 4.4, 1.60, 42], [1.95, 138, 5, 3.9, 1.65, 42]]],
			["alegria", 2.10, "se alegran,", [[0.0, 116, 4, 4.9, 1.45, 42], [2.10, 132, 5, 4.6, 1.45, 42]]], ["tristeza", 2.15, "se consuelan", [[0.0, 140, 6, 4.4, 1.50, 42], [2.15, 150, 8, 3.7, 1.45, 42]]], ["victoria", 2.45, "¡y celebran!", [[0.0, 124, 4, 5.0, 1.50, 43], [0.7, 118, -3, 5.2, 1.85, 45], [2.45, 110, -4, 5.4, 1.85, 45]]]]:
		_dice(q[2])
		await _gesto(StringName(q[0]), q[1], q[3], Vector3(0.10, 0, 0))


func _toma_desmayo() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	ast.mira_a = null
	ast.anima(&"ko", 0.0)
	_dice("Si cae, se desmaya con estilo...")
	var cosas := _una_vez([[1.55, func() -> void: _dice("...y toda la familia lo cuida")], [3.05, func() -> void: ast.anima(&"levantarse", 0.12)]])
	await _rodar(4.9, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(0.10, 0, 0)).lerp(centro + Vector3(0.35, 0, -0.45), _pul(t, 0.9, 1.7, 3.3, 4.1)), t, [[0.0, 116, 4, 5.6, 1.50, 43], [0.9, 108, 6, 5.6, 1.45, 43], [1.9, 88, 13, 4.3, 0.72, 42], [3.1, 76, 14, 3.9, 0.70, 42], [4.0, 100, 6, 5.4, 1.45, 43], [4.9, 112, 5, 5.4, 1.45, 43]]))


func _toma_duerme() -> void:
	_dice("Y duermen todos juntos")
	await _gesto(&"dormir", 3.6, [[0.0, 128, 12, 4.4, 0.95, 42], [3.6, 146, 11, 3.5, 0.98, 41]], Vector3(0.05, 0, 0), 0, 0.5)


func _toma_saludo() -> void:
	_dice("Astarco y Saeta")
	await _gesto(&"reverencia", 2.55, [[0.0, 126, 5, 5.0, 1.35, 43], [0.8, 122, 6, 4.8, 1.15, 43], [2.55, 116, 6, 4.4, 1.15, 43]], Vector3(0.25, 0, 0))


# ------------------------------------------------------------------ los ataques

## El básico: una tras otra, sin espera. Cada una que acierta hace subir la savia.
func _toma_basico() -> void:
	_poner([-2.9, 0, 90], [-30, 0, 88], [[2.6, 0, -90]])
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Flecha\nSu ataque básico: sin espera, una tras otra")
	var cosas := _una_vez([[2.45, func() -> void: _dice("Cada ataque que acierta\nle hace subir la savia por las astas")]])
	await _rodar(5.2, func(t: float) -> void:
		cosas.call(t)
		if t > 0.35 and t < 4.6: ast.basico()
		if fmod(t, 0.7) > 0.5 and rivales[0].meta == Vector3.INF: rivales[0].va(_piso(centro + Vector3(1.2, 0, 0)), 0.8)
		_camara((centro + Vector3(-0.60, 0, 0)).lerp(centro + Vector3(-2.65, 0, 0), smoothstep(2.1, 3.1, t)), t, [[0.0, 168, 7, 6.6, 1.15, 46], [2.0, 162, 7, 6.4, 1.15, 46], [3.1, 162, 4, 3.9, 1.80, 43], [5.2, 154, 3, 3.6, 1.88, 43]]))


func _toma_abanico() -> void:
	_poner([-2.7, 0, 90], [-30, 0, 88], [[2.6, 0, -90], [2.3, -1.45, -78], [2.3, 1.45, -102]])
	_con_savia(3)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	ast.otros = [rivales[2].n, rivales[1].n]
	_dice("Abanico\nTres plumas en la misma cuerda")
	var cosas := _una_vez([[0.20, func() -> void: ast.anima(&"abanico", 0.12)]])
	await _rodar(2.9, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-2.5, 0, 0)).lerp(centro + Vector3(-0.10, 0, 0), smoothstep(0.85, 1.20, t)), t, [[0.0, 150, 6, 3.4, 2.05, 45], [0.85, 160, 8, 3.0, 2.08, 45], [1.20, 204, 18, 6.8, 0.95, 48], [2.9, 200, 15, 6.6, 0.90, 48]]))


func _toma_lluvia() -> void:
	_poner([-3.1, 0, 90], [-30, 0, 88], [[2.2, 0, -90], [1.3, 0.9, -110], [3.0, -0.8, -70], [1.5, -1.0, -60], [3.1, 0.8, -120]])
	_con_savia(4)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Lluvia de plumas\nUna sube... y caen muchas")
	var cosas := _una_vez([[0.15, func() -> void: ast.anima(&"lluvia", 0.12)], [1.45, func() -> void:
		for r in rivales: r.clip("Sorpresa", 0.1, 1.0)], [3.15, func() -> void:
			for k in rivales.size(): rivales[k].va(_piso(centro + Vector3(5.5 + 0.7 * k, 0, [0.0, 2.6, -2.4, -3.4, 3.2][k])), 4.6)]])
	await _rodar(4.1, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(1.32, 1.85, t)
		_camara((centro + Vector3(-2.9, 0, 0)).lerp(centro + Vector3(1.55, 0, 0), u), t, [[0.0, 134, 4, 5.2, 1.60, 46], [1.10, 140, -4, 5.2, 2.30, 47], [1.32, 142, -4, 5.2, 2.35, 47], [1.85, 152, 17, 6.2, 0.85, 48], [4.1, 162, 15, 5.6, 0.70, 48]]))


func _toma_marca() -> void:
	_poner([-2.6, 0, 90], [-30, 0, 88], [[2.6, 0, -90]])
	_con_savia(5)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Marca\nSaeta elige a uno...")
	var cosas := _una_vez([[0.15, func() -> void: ast.anima(&"marca", 0.12)], [1.75, func() -> void:
		_dice("...y las flechas doblan en el aire para darle")
		rivales[0].va(_piso(centro + Vector3(2.4, 0, 3.2)), 2.7)], [1.95, func() -> void: ast.basico()], [2.85, func() -> void:
			rivales[0].va(_piso(centro + Vector3(3.2, 0, -1.4)), 3.0)
			ast.basico()], [3.55, func() -> void: ast.basico()]])
	await _rodar(4.7, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-2.3, 0, 0)).lerp(centro + Vector3(0.4, 0, 0.3), smoothstep(0.85, 1.4, t)), t, [[0.0, 152, 4, 3.4, 2.00, 45], [0.85, 160, 5, 3.4, 2.00, 45], [1.4, 166, 10, 6.4, 1.20, 47], [4.7, 198, 17, 6.6, 0.95, 47]]))


func _toma_raices() -> void:
	_poner([-3.0, 0, 90], [-30, 0, 88], [[2.4, 0, -90]])
	_con_savia(5)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Raíces\nLa flecha pesada: donde da, brota\nuna enredadera que no lo suelta")
	rivales[0].va(_piso(centro + Vector3(0.6, 0, 0)), 0.85)
	var cosas := _una_vez([[0.10, func() -> void: ast.anima(&"raices", 0.12)]])
	await _rodar(4.3, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-2.75, 0, 0)).lerp(centro + Vector3(0.95, 0, 0), smoothstep(1.52, 1.86, t)), t, [[0.0, 146, 5, 4.8, 1.55, 45], [1.0, 154, 4, 3.7, 1.80, 44], [1.52, 156, 4, 3.6, 1.80, 44], [1.86, 158, 12, 4.0, 0.80, 45], [4.3, 178, 13, 3.0, 0.62, 44]]))


func _toma_brinco() -> void:
	_poner([1.0, 0, 90], [-30, 0, 88], [[4.4, 0, -90]])
	_con_savia(6)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Brinco\nSi se le acercan, salta hacia atrás\ny ella dispara en el aire")
	rivales[0].va(_piso(centro + Vector3(2.35, 0, 0)), 3.0)
	var cosas := _una_vez([[0.66, func() -> void: rivales[0].clip("Punalada", 0.05, 1.3)], [0.74, func() -> void: ast.anima(&"brinco", 0.08)]])
	await _rodar(2.8, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(1.4, 0, 0)).lerp(centro + Vector3(-0.35, 0, 0), smoothstep(0.75, 1.5, t)), t, [[0.0, 158, 6, 5.2, 1.20, 46], [0.75, 160, 5, 5.2, 1.25, 46], [1.35, 166, 4, 6.4, 1.65, 48], [2.8, 160, 6, 6.2, 1.30, 47]]))


func _toma_coz() -> void:
	_poner([0, 0, 90], [-30, 0, 88], [[-3.6, 0.2, 90]])
	_con_savia(6)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Coz\nPara el que se le pone atrás")
	rivales[0].va(_piso(centro + Vector3(-1.35, 0, 0)), 2.6)
	var cosas := _una_vez([[0.80, func() -> void: ast.anima(&"coz", 0.08)]])
	await _rodar(2.5, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-0.6, 0, 0)).lerp(centro + Vector3(-1.5, 0, 0), smoothstep(1.2, 1.8, t)), t, [[0.0, 196, 7, 5.4, 1.10, 45], [1.0, 192, 5, 5.0, 1.10, 45], [1.6, 188, 6, 6.2, 1.25, 47], [2.5, 184, 7, 6.4, 1.15, 47]]))


func _toma_embestida() -> void:
	_poner([-7.2, 0, 90], [-30, 0, 88], [[1.8, 0, -90], [2.2, 0.75, -100], [2.4, -0.7, -80]])
	_con_savia(7)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Embestida\nAgacha las astas encendidas\ny se lleva todo por delante")
	var cosas := _una_vez([[0.10, func() -> void: ast.anima(&"embestida", 0.12)], [0.95, func() -> void:
		for r in rivales: r.clip("Sorpresa", 0.1, 1.0)]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		var f: Vector3 = ast.global_position + Vector3(0.5, 0, 0)
		_camara(f, t, [[0.0, 118, 5, 4.6, 1.15, 45], [0.85, 126, 4, 4.4, 1.10, 45], [1.45, 158, 6, 6.0, 1.10, 48], [2.0, 168, 7, 6.8, 1.35, 49], [3.6, 160, 8, 6.4, 1.25, 47]]))


func _toma_vuelo() -> void:
	_poner([-2.4, 0, 90], [-30, 0, 88], [[1.4, 0.4, -90], [2.2, -0.6, -80], [2.8, 0.6, -100]])
	_con_savia(7)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	ast.otros = [rivales[1].n, rivales[2].n]
	_dice("Vuelo rasante\nPasa por encima lanzando sus plumas")
	var cosas := _una_vez([[0.10, func() -> void: ast.anima(&"vuelo", 0.12)], [0.8, func() -> void:
		for r in rivales: r.clip("Sorpresa", 0.1, 0.9)]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		var g := ast.hueso("Garza") * Vector3(1, 0, 1) as Vector3 + Vector3(0, _piso(centro).y, 0)
		var f := (centro + Vector3(-1.9, 0, 0)).lerp(g.lerp(centro + Vector3(1.9, 0, 0), 0.45), smoothstep(0.30, 0.80, t)).lerp(centro + Vector3(-1.4, 0, 0), smoothstep(2.3, 3.1, t))
		_camara(f, t, [[0.0, 148, 5, 5.2, 1.75, 46], [0.55, 152, 3, 5.6, 2.00, 48], [1.1, 162, 3, 5.7, 1.75, 49], [2.0, 176, 6, 5.9, 1.65, 49], [2.9, 160, 5, 6.0, 1.75, 48], [3.6, 154, 5, 5.4, 1.70, 47]]))


## El León del Alba, de utilería: solo su modelo y sus animaciones.
func _jefe(donde: Vector3, hacia: float) -> Array:
	var n := Node3D.new()
	arena.add_child(n)
	var m: Node3D = (load("res://arte3d/monstruos/leon_alba/modelo.glb") as PackedScene).instantiate()
	n.add_child(m)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://juego3d/materiales/facetado.gdshader")
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = mat
		q.visible = str(q.name) == "Piel"
	n.global_position = _piso(donde)
	n.rotation.y = hacia
	return [n, m.find_children("*", "AnimationPlayer", true, false)[0]]


func _suena_jefe(nombre: String, db: float, tono: float) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = load("res://juego/audio/efectos/%s.ogg" % nombre)
	p.volume_db = db
	p.pitch_scale = tono
	p.finished.connect(p.queue_free)
	add_child(p)
	p.play()


func _toma_primavera() -> void:
	_poner([-3.4, 0, 90], [-30, 1.9, 92], [])
	_con_savia(7)
	ast.mira_a = null
	var j := _jefe(centro + Vector3(4.6, 0, 0), deg_to_rad(-90))
	var ap: AnimationPlayer = j[1]
	var pecho := Node3D.new()
	arena.add_child(pecho)
	pecho.global_position = _piso(centro + Vector3(2.9, 0, 0)) + Vector3.UP * 0.35
	ast.enemigo = pecho
	ap.play("Rugido", 0.0, 1.25)
	ap.seek(0.30, true)
	_dice("Con las astas llenas de savia...")
	var cosas := _una_vez([[0.30, _suena_jefe.bind("jefe_rugido", -5.0, 0.92)], [0.95, func() -> void: ast.sube_savia()], [2.05, func() -> void:
		_dice("Primavera\nToda la fuerza del bosque en una sola flecha")
		ast.anima(&"primavera", 0.14)], [2.20, func() -> void: ap.play("Guardia", 0.3)], [4.62, func() -> void:
		_suena_jefe("jefe_rugido", -8.0, 1.12)
		ap.play("Embestida_frena", 0.08, 0.9)
		var tw := create_tween()
		tw.tween_property(j[0], "global_position", _piso(centro + Vector3(7.6, 0, 0)), 0.85).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)], [5.8, func() -> void: ap.play("Guardia", 0.3)]])
	await _rodar(7.0, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(4.28, 4.62, t)
		_camara((centro + Vector3(-3.0, 0, 0)).lerp(centro + Vector3(1.55, 0, 0), u), t, [[0.0, 232, 8, 7.6, 1.70, 52], [0.75, 228, 7, 7.0, 1.70, 52], [1.6, 156, 3, 4.0, 1.95, 46], [2.7, 150, 3, 4.6, 1.70, 46], [4.1, 140, 3, 4.0, 1.75, 45], [4.3, 146, 4, 4.4, 1.75, 46], [4.68, 182, 12, 9.6, 1.25, 50], [5.5, 180, 15, 9.2, 1.10, 50], [7.0, 172, 13, 8.8, 1.10, 50]]))
	(j[0] as Node3D).queue_free()
	pecho.queue_free()


## Los otros cuatro, parados donde les toca. Devuelve los nodos por nombre.
func _companeros(l: Array) -> Dictionary:
	var r := {}
	for q in l:
		var m: Node3D = load("res://juego3d/mascotas/%s/%s.gd" % [q[0], q[0]]).new()
		arena.add_child(m)
		m.scale = Vector3.ONE * float(q[4])
		m.global_position = _piso(centro + Vector3(q[1], 0, q[2]))
		m.rotation.y = deg_to_rad(q[3])
		if "se_entretiene" in m: m.se_entretiene = false
		r[q[0]] = m
	return r


## Los cinco juntos, con su dueño.
func _toma_equipo() -> void:
	_poner([-0.9, 0.95, 58], [0.55, -0.30, 90], [])
	_con_savia(8)
	ast.mira_a = null
	var c := _companeros([["bastionte", -0.55, -2.95, 102, 0.95], ["cromante", 0.95, -1.45, 97, 0.82], ["lumisan", -0.55, 3.85, 70, 0.92], ["zarpamiel", 0.95, 2.15, 80, 0.90]])
	_dice("El equipo completo:\nsanador, luchador, arquera, mago y tanque")
	var cosas := _una_vez([[0.30, func() -> void: c.bastionte.anima(&"victoria", 0.15)], [0.50, func() -> void: c.cromante.anima(&"victoria", 0.15)], [0.70, func() -> void: c.zarpamiel.anima(&"victoria", 0.15)], [0.60, func() -> void: ast.anima(&"victoria", 0.15)], [1.1, func() -> void: c.lumisan.anima(&"alegria", 0.2)]])
	await _rodar(4.4, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0, 0, 0.45), t, [[0.0, 96, 7, 7.0, 1.30, 45], [4.4, 88, 6, 7.4, 1.36, 45]]))
	for m in c.values(): m.queue_free()


# ------------------------------------------------------------------ comprobación

func _listo_para(lejos: float) -> void:
	_poner([0, 0, 90], [-30, 0, 90], [[lejos, 0, -90]])
	rivales[0].ap.pause()
	ast.enemigo = rivales[0].n
	ast.vuelve = true


func _comprobar() -> void:
	print("Astarco")
	sigue = false
	ast.se_entretiene = false
	ast.mira_a = null
	var CL: Dictionary = Astarco.Eventos.CLIPS
	for r in rivales: r.guarda(true)
	_ok(ast.anim.get_animation_list().size() == 41 and CL.size() == 41, "tiene sus 41 animaciones (%d)" % ast.anim.get_animation_list().size())
	var faltan := []
	for c in CL:
		for e in CL[c].get("sonidos", []):
			if ast._sonido(e[1]) == null: faltan.append(e[1])
		for e in CL[c].get("efectos", []):
			if not ast.fx.has_method("_" + str(e[1])): faltan.append(e[1])
		if absf(ast.anim.get_animation(c).length - float(CL[c].dura)) > 0.02: faltan.append("%s dura %.2f y no %.2f" % [c, ast.anim.get_animation(c).length, CL[c].dura])
	for q in [&"clava", &"clava_suelo", &"florece", &"se_llena", &"florota", &"enreda", &"marca", &"coz"]:
		if ast._sonido(q) == null: faltan.append(q)
	_ok(faltan.is_empty(), "están todos los sonidos y efectos que piden %s" % [faltan])
	# los eventos, en orden y a tiempo
	var salio := []
	ast.evento.connect(func(c: StringName, q: StringName) -> void: salio.append([c, q, ast._t]))
	var mal := []
	var tarde := 0.0
	ast.vuelve = false
	for c in CL:
		salio.clear()
		ast._cerca = ast.global_position + ast.global_basis.z * 30.0
		ast.anima(c, 0.0)
		await _pasa(float(CL[c].dura) + (0.12 if not c in [&"embestida_carga", &"embestida_corre"] else -0.08))
		var ev: Array = CL[c].eventos
		var hay := salio.filter(func(q: Array) -> bool: return q[0] == c and q[1] != &"savia_llena")
		for i in ev.size():
			if i >= hay.size() or hay[i][1] != ev[i][1]: mal.append("%s/%s" % [c, ev[i][1]])
			else: tarde = maxf(tarde, absf(float(hay[i][2]) - float(ev[i][0])))
	_ok(mal.is_empty(), "todos los eventos salen, y en orden %s" % [mal])
	_ok(tarde < 0.05, "a lo más %.3f s después de su momento (un cuadro)" % tarde)
	# los pies plantados
	_poner([0, 0, 90], [-30, 0, 90], [])
	ast.vuelve = false
	for c in [&"idle", &"vigilancia", &"miedo", &"enojo", &"afecto", &"tristeza", &"comida", &"lame"]:
		ast.anima(c, 0.0)
		await _pasa(0.6)
		var de: Vector3 = ast.hueso("Pata_L")
		var corre := 0.0
		for k in 30:
			await get_tree().process_frame
			corre = maxf(corre, ast.hueso("Pata_L").distance_to(de))
		_ok(corre < 0.03, "en %s la pata se corre a lo más %.3f" % [c, corre])
	# los ataques: apuntan justo y le avisan al juego
	ast.vuelve = true
	ast.anima(&"idle", 0.0)
	var pegas := []
	ast.pega.connect(func(h: StringName, p: Vector3, q: Variant, n: int) -> void: pegas.append([h, p, q, n, ast._t]))
	for q in [[&"flecha", 1, 5.0], [&"abanico", 3, 4.5], [&"lluvia", 10, 5.0], [&"marca", 1, 4.5], [&"raices", 1, 5.0], [&"brinco", 1, 1.8], [&"coz", 1, 1.3], [&"embestida", 1, 6.0], [&"vuelo", 10, 3.5], [&"primavera", 5, 6.0], [&"flecha", 1, 2.2], [&"flecha", 1, 8.0]]:
		_listo_para(q[2])
		if q[0] == &"primavera": _con_savia(8)
		ast.anima(q[0], 0.05)
		pegas.clear()
		var t := 0.0
		var error := 99.0
		var cuando: float = {&"flecha": 0.40, &"abanico": 0.81, &"marca": 1.03, &"raices": 1.43, &"brinco": 0.54, &"primavera": 2.19}.get(q[0], 0.0)
		var alto := 0.0
		var espalda := 9.0
		var estaba: Vector3 = rivales[0].n.global_position
		var dura: float = 3.6 if q[0] == &"embestida" else float(CL[&"flecha_1" if q[0] == &"flecha" else q[0]].dura) + 0.7
		while t < dura:
			await get_tree().process_frame
			t += get_process_delta_time()
			if cuando > 0.0 and ast._t <= cuando and ast.clip() in Astarco.ATAQUES: error = rad_to_deg(ast.punteria().angle_to(ast.punto(ast.enemigo) - ast.hueso("Flecha")))
			if ast.clip() == &"coz" and ast._t > 0.40 and ast._t < 0.55: espalda = minf(espalda, ast.global_basis.z.dot(Vector3.RIGHT))
			alto = maxf(alto, absf(ast.global_position.y - _piso(ast.global_position).y))
		_ok(pegas.size() == q[1], "%s a %.1f bloques: llegan %d" % [q[0], q[2], pegas.size()])
		if cuando > 0.0: _ok(error < 6.0, "   apunta con %.1f grados de error" % error)
		if q[0] in [&"flecha", &"marca", &"raices", &"brinco"] and not pegas.is_empty():
			var a: Vector3 = pegas[0][1] - rivales[0].n.global_position
			_ok(Vector2(a.x, a.z).length() < 0.6, "   y le da (a %.2f de su centro)" % Vector2(a.x, a.z).length())
		if q[0] == &"brinco": _ok(absf(ast.global_position.x - centro.x + ast.retrocede) < 0.15 and alto < 0.05, "   retrocede %.2f bloques, sin despegarse del suelo" % (centro.x - ast.global_position.x))
		if q[0] == &"embestida" and not pegas.is_empty(): _ok(((pegas[0][1] - estaba) * Vector3(1, 0, 1)).length() < 0.9 and ast.global_position.x < estaba.x - 0.9, "   corre %.2f bloques, le da (a %.2f) y no se le mete adentro" % [ast.global_position.x - centro.x, ((pegas[0][1] - estaba) * Vector3(1, 0, 1)).length()])
		if q[0] == &"coz": _ok(espalda < -0.9, "   le da la espalda para pegarle (%.2f)" % espalda)
	_ok(ast.savia == 1, "cada ataque que acierta sube la savia (%d)" % ast.savia)
	# el básico: sin espera, y no se pisa solo
	_listo_para(4.0)
	pegas.clear()
	var si := 0
	for k in 150:
		if ast.basico(): si += 1
		await get_tree().process_frame
	await _pasa(0.8)
	_ok(si >= 8 and pegas.size() == si and pegas.all(func(p: Array) -> bool: return p[0] == Astarco.BASICO), "básico: pidiéndolo todo el rato tira %d en 5 segundos, y llegan %d" % [si, pegas.size()])
	ast.anima(&"ko", 0.05)
	await _pasa(0.5)
	_ok(not ast.basico() and ast.clip() == &"ko", "desmayado no tira")
	ast.anima(&"levantarse", 0.05)
	await _pasa(2.2)
	# la savia
	_listo_para(4.0)
	var llenas := [0]
	ast.savia_llena.connect(func() -> void: llenas[0] += 1)
	var tiros := 0
	while not ast.primavera_lista() and tiros < 20:
		if ast.basico(): tiros += 1
		await get_tree().process_frame
	_ok(tiros >= 8 and tiros <= 9 and llenas[0] == 1, "se llena con %d flechas y avisa una sola vez" % tiros)
	await _pasa(1.6)
	_ok(ast._v.savia > 0.95 and ast._v.savia_f > 0.5, "llenas: la luz llega a las puntas de las astas")
	ast.anima(&"primavera", 0.05)
	await _pasa(2.5)
	_ok(ast.savia == 0, "la primavera la gasta")
	await _pasa(1.8)
	# la marca
	_listo_para(4.5)
	ast.anima(&"marca", 0.05)
	await _pasa(1.8)
	_ok(ast.esta_marcado(ast.enemigo) and not ast.esta_marcado(actor), "queda marcado ese y no otro")
	await _pasa(6.0)
	_ok(not ast.esta_marcado(ast.enemigo), "y a los seis segundos se le pasa")
	# las raíces atraviesan al que está en el medio
	_poner([0, 0, 90], [-30, 0, 90], [[5.0, 0, -90], [3.0, 0.1, -90]])
	ast.enemigo = rivales[0].n
	ast.otros = [rivales[0].n, rivales[1].n]
	pegas.clear()
	ast.anima(&"raices", 0.05)
	await _pasa(2.4)
	_ok(pegas.any(func(p: Array) -> bool: return p[3] == 0 and p[2] == rivales[0].n), "las raíces agarran al principal (%d golpes)" % pegas.size())
	ast.otros = []
	# si lo cortan
	_listo_para(4.0)
	ast.anima(&"primavera", 0.05)
	await _pasa(1.2)
	pegas.clear()
	ast.anima(&"recibir_golpe", 0.05)
	await _pasa(2.0)
	_ok(pegas.is_empty(), "si le pegan antes de soltar, esa flecha no sale")
	_listo_para(6.0)
	pegas.clear()
	ast.anima(&"lluvia", 0.05)
	await _pasa(1.35)
	ast.anima(&"recibir_golpe", 0.05)
	await _pasa(2.0)
	_ok(pegas.size() == 10, "si ya la soltó, llueve igual (%d)" % pegas.size())
	_listo_para(7.0)
	pegas.clear()
	ast.anima(&"embestida", 0.05)
	await _pasa(1.0)
	ast.anima(&"recibir_golpe", 0.05)
	await _pasa(1.6)
	_ok(pegas.is_empty() and ast.clip() == &"idle", "si lo frenan corriendo, no embiste")
	# mirar: no se acumula ni le mueve los pies
	ast.vuelve = false
	ast.anima(&"idle", 0.0)
	ast.mira_a = actor
	ast.enemigo = rivales[0].n
	actor.colocar(_piso(ast.global_position + ast.global_basis * Vector3(2.0, 0, 1.5)))
	await _pasa(1.4)
	var g1: Quaternion = ast.esqueleto.get_bone_pose_rotation(ast._h["Cabeza"])
	var pie: Vector3 = ast.hueso("Pata_R")
	await _pasa(2.0)
	var g2: Quaternion = ast.esqueleto.get_bone_pose_rotation(ast._h["Cabeza"])
	_ok(g1.angle_to(g2) < 0.45 and ast.hueso("Pata_R").distance_to(pie) < 0.03, "mira a su dueño y ella al enemigo, sin torcerse (%.2f) ni mover las patas" % g1.angle_to(g2))
	# sin enemigo, y con el enemigo que desaparece con la flecha en el aire
	ast.vuelve = true
	for c in [&"flecha", &"abanico", &"lluvia", &"marca", &"raices", &"brinco", &"coz", &"embestida", &"vuelo", &"primavera"]:
		var k: StringName = &"flecha_1" if c == &"flecha" else (&"embestida_carga" if c == &"embestida" else c)
		ast.enemigo = null
		ast.anima(&"idle", 0.0)
		ast.anima(c, 0.0)
		await _pasa(float(CL[k].dura) * 0.9)
		var fantasma := Node3D.new()
		arena.add_child(fantasma)
		ast.global_position = _piso(centro)
		fantasma.global_position = _piso(centro + Vector3(7, 0, 0))
		ast.anima(&"idle", 0.0)
		ast.enemigo = fantasma
		ast.otros = [fantasma]
		ast.anima(c, 0.0)
		await _pasa(minf(float(Astarco.SIGUE[k]), float(CL[k].dura)) + 0.08)
		fantasma.free()
		await _pasa(float(CL[k].dura))
		ast.enemigo = null
		ast.otros = []
	await _pasa(2.0)
	_ok(ast.global_position.distance_to(centro) < 20.0 and ast.clip() == &"idle", "sin enemigo, o si desaparece, los ataques siguen sin errores")
	# todo se limpia solo, en las cuatro calidades
	ast.se_carga = false
	for n in 4:
		ast.poner_calidad(n)
		await _pasa(0.2)
		var van := 0
		for c in [&"flecha_1", &"abanico", &"lluvia", &"raices", &"vuelo", &"primavera", &"alegria"]:
			_con_savia(8 if c == &"primavera" else 2)
			ast.enemigo = rivales[0].n
			ast.anima(c, 0.0)
			await _pasa(float(CL[c].dura) * 0.75)
			van = maxi(van, ast.fx.cuantos())
		_con_savia(0)
		ast.anima(&"idle", 0.0)
		ast.anim.pause()
		await _pasa(4.8)
		_ok(van > 0 and ast.fx.cuantos() == 0 and ast.fx.get_child_count() == 0, "calidad %d: hasta %d efectos a la vez, y no queda ninguno (%d)" % [n, van, ast.fx.cuantos()])
	ast.poner_calidad(0)
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_ok(sueltos < 3, "no quedan nodos perdidos (%d)" % sueltos)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)
