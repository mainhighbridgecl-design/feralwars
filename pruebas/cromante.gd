extends "res://pruebas/bastionte.gd"
## Cromante, el camaleón mago, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/cromante.tscn y darle F6.
##   1 lengüetazo · 2 brasa · 3 copo · 4 centella · 5 prisma (con las tres gemas) · 6 camuflaje · 7 reaparecer · 8 golpe · 9 desmayo (otra vez: se levanta)
##   X siguiente animación · G prende las tres gemas · B con o sin Chispa · V cámara del jugador · C calidad · WASD mueve al gato: Cromante lo sigue
##
## Sin mirar: graba_godot.py corre pruebas/cromante.tscn PRUEBA=1
## Láminas: graba_godot.py fotos pruebas/cromante.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno (o habilidades)   (las junta herramientas/cromante_lamina.py)
## Video: graba_godot.py video pruebas/cromante.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const Cromante := preload("res://juego3d/mascotas/cromante/cromante.gd")
const CONJUROS: Array[StringName] = [&"lenguetazo", &"brasa", &"copo", &"centella", &"prisma", &"camuflaje", &"reaparecer", &"recibir_golpe", &"ko"]
const TALLA := 0.82

var cromo: Node3D = null                                    # el mismo que mascota, con su nombre


func _id() -> String:
	return "cromante"


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Cromante.new()
	m.calidad = calidad
	arena.add_child(m)
	m.scale = Vector3.ONE * TALLA
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	cromo = m
	m.pega.connect(_pega)
	return m


func _paso(_clip_: StringName, que: StringName) -> void:
	match que:
		&"caida": cam.sacudir(0.05, 0.3)
		&"estornudo": cam.sacudir(0.05, 0.3)


# ------------------------------------------------------------------ lo que haría el juego cuando algo suyo llega: acá solo mueve a los de utilería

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


func _pega(hechizo: StringName, donde: Vector3, quien: Variant, parte: int) -> void:
	var f: Vector3 = cromo.global_basis.z.normalized()
	match hechizo:
		&"lenguetazo":
			var r := _de(quien)
			if r == null: return
			r.meta = Vector3.INF
			r.clip("Impacto", 0.04)
			r.v = -f * 2.2
			_pinta(r, "piedra", 0.0, 0.72, 0.25)
			_pinta(r, "luz_calida", Vector3.ONE, Vector3(1.5, 1.5, 1.6), 0.25)
		&"brasa":
			cam.sacudir(0.10, 0.45)
			for r in rivales:
				var d := (r.n.global_position - donde) * Vector3(1, 0, 1)
				if r.n.visible and d.length() < 1.75:
					r.vuela(d.normalized() * 0.6 + f, 3.8 + randf() * 1.4, 4.8 + randf())
					_pinta(r, "calor", 1.0, 0.0, 2.6)
		&"copo":
			cam.sacudir(0.04, 0.25)
			for r in rivales:
				if r.n.visible and ((r.n.global_position - donde) * Vector3(1, 0, 1)).length() < 1.35:
					r.clip("Impacto", 0.04)
					r.v = f * (1.6 if parte == 0 else -1.0)
					r.rapidez *= 0.45
					r.ap.speed_scale = 0.35
					_pinta(r, "luz_calida", Vector3(0.55, 0.95, 1.7), Vector3(0.80, 1.02, 1.32), 0.5)
		&"centella":
			cam.sacudir(0.06, 0.3)
			var r := _de(quien)
			if r == null: return
			r.meta = Vector3.INF
			r.clip("Impacto_fuerte", 0.02, 1.3)
			_pinta(r, "flash_blanco", 0.9, 0.0, 0.5)
			var tw := create_tween()
			tw.tween_interval(0.62)
			tw.tween_callback(func() -> void: r.vuela(f, 1.2, 2.2))
		&"prisma":
			if parte < 9:
				cam.sacudir(0.035, 0.28)
				for r in rivales:
					if r.n.visible and ((r.n.global_position - donde) * Vector3(1, 0, 1)).length() < 0.9:
						r.meta = Vector3.INF
						r.ap.play("Impacto", 0.03, 1.8)
						r.ap.seek(0.0)
						r.v = f * 0.9
						_pinta(r, "flash_blanco", 0.7, 0.0, 0.22)
			else:
				cam.sacudir(0.15, 0.65)
				for r in rivales:
					var d := (r.n.global_position - donde) * Vector3(1, 0, 1)
					if r.n.visible and d.length() < 2.7:
						r.vuela(d.normalized() + f * 0.8, 5.6 + randf() * 2.0, 6.2 + randf() * 1.6)


## Igual que Bastionte, con sus velocidades: camina a 0,58 bloques por segundo, corre a 2 y vuela bajito a 3,6.
func _llevar(dt: float) -> void:
	if sigue:
		var g: float = actor._angulo
		var meta := actor.global_position + Vector3(cos(g), 0, -sin(g)) * -1.45 + Vector3(sin(g), 0, cos(g)) * 0.35
		var d := (meta - mascota.global_position) * Vector3(1, 0, 1)
		_vel = _vel.lerp((d * 3.0).limit_length(5.0), 1.0 - exp(-5.0 * dt))
		if _vel.length() < 0.25: _vel = Vector3.ZERO
	else: _vel = _vel.lerp(Vector3.ZERO, 1.0 - exp(-7.0 * dt))
	var p: Vector3 = mascota.global_position + _vel * dt
	p.y = lerpf(mascota.global_position.y, _piso(p).y, 1.0 - exp(-12.0 * dt))
	mascota.global_position = p
	var r := _vel.length()
	var hacia: float = atan2(_vel.x, _vel.z) if r > 0.5 else (mira if quieto_mira else float(actor._angulo))
	mascota.rotation.y = lerp_angle(mascota.rotation.y, hacia, 1.0 - exp(-7.0 * dt))
	if sigue and mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint", &"vigilancia", &"olfatear", &"curiosidad", &"antojo", &"estornudo"]:
		if r > 0.4 or mascota.clip() in [&"caminar", &"correr", &"sprint"]: mascota.anima(&"idle" if r < 0.4 else (&"caminar" if r < 0.95 else (&"correr" if r < 2.9 else &"sprint")), 0.2)
		mascota.anim.speed_scale = clampf(r / {&"caminar": 0.58, &"correr": 2.05, &"sprint": 3.6}.get(mascota.clip(), 1.0), 0.8, 1.6) if r > 0.4 else 1.0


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
	if not del_jugador:
		_mirar(mascota.global_position + Vector3(0, 0.6, 0), ang, alt, dist)
	letrero.text = "Cromante · %s · %s · calidad %d\n1 lengua  2 brasa  3 copo  4 centella  5 prisma%s  6 camuflaje  7 reaparecer  8 golpe  9 desmayo\nX animación   G gemas   B Chispa   V cámara del jugador   C calidad   WASD mueve al gato" % [
			cromo.clip(), cromo.color(), calidad, "" if cromo.gemas_listas() else " (faltan gemas)"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < CONJUROS.size():
			if CONJUROS[k] == &"prisma" and not cromo.gemas_listas():
				return
			sigue = false
			cromo.anim.speed_scale = 1.0
			var cerca := rivales.filter(func(r: Rival) -> bool: return r.n.visible)
			cromo.enemigo = cerca[0].n if not cerca.is_empty() else null
			cromo.encadena = cerca.slice(1).map(func(r: Rival) -> Node3D: return r.n)
			cromo.anima(&"levantarse" if CONJUROS[k] == &"ko" and cromo.clip() == &"ko" else CONJUROS[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Cromante.Eventos.CLIPS.keys()
				_clip = (_clip + 1) % l.size()
				sigue = false
				cromo.anim.speed_scale = 1.0
				cromo.anima(l[_clip])
				return
			KEY_G:
				for q in [&"fuego", &"hielo", &"rayo"]: cromo.prende(q)
				return
			KEY_B:
				cromo.con_chispa = not cromo.con_chispa
				return
	super(ev)


# ------------------------------------------------------------------ lugares

func _poner(l: Array, d: Array, r: Array, seguir := false) -> void:
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	cromo.fx.limpia()
	cromo.enemigo = null
	cromo.encadena = []
	cromo.anim.speed_scale = 1.0
	cromo.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	cromo.rotation.y = mira
	cromo._mirada = Vector2.ZERO
	cromo._oculto = false
	cromo._v.camufla = 0.0
	cromo._v.brasa = 0.0
	cromo.apaga_gemas()
	cromo.tinie(&"perla", 0.02)
	cromo.anima(&"idle", 0.0)
	cromo.anim.seek(randf() * 0.6, true)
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


func _h(n: String, mas := Vector3.ZERO) -> Vector3:
	return cromo.hueso(n, mas)


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(54)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 56)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	cromo.se_entretiene = false
	for k in 4:
		await get_tree().process_frame
	var solo_ := OS.get_environment("SOLO")
	for q in ["paseo", "lengua", "brasa", "copo", "centella", "prisma", "camuflaje", "estornudo", "antojo", "siente", "caida", "trio"]:
		if solo_ == "" or solo_.split("+").has(q):
			await call("_toma_" + q)


## Anda y se para en su lugar, sin el código de seguir al dueño.
func _camina_a(p: Vector3, seg: float, clip := &"correr") -> void:
	var de: Vector3 = cromo.global_position
	var a := _piso(p)
	mira = atan2(a.x - de.x, a.z - de.z)
	cromo.anima(clip, 0.12)
	var tw := create_tween()
	tw.tween_method(func(u: float) -> void: cromo.global_position = _piso(de.lerp(a, u)), 0.0, 1.0, seg)


func _toma_paseo() -> void:
	_poner([-6.3, 1.5, 90], [-6.6, 0, 90], [[3, 9, 0]], true)
	quieto_mira = false
	cromo.mira_a = actor
	cromo.anima(&"correr", 0.0)
	rivales[0].guarda(true)
	_dice("Cromante, el camaleón mago")
	await _rodar(3.4, func(t: float) -> void:
		_andar(Vector3(1, 0, 0))
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.15, 0)).lerp(cromo.global_position, 0.62)
		_camara(medio, t, [[0.0, 50, 8, 4.4, 0.62, 45], [3.4, 74, 7, 3.7, 0.60, 45]]))
	# de frente: cada ojo por su lado
	_poner([-0.2, 0, 90], [0.55, 1.75, -128], [[0.70, -1.80, -52]])
	cromo.mira_a = actor
	cromo.enemigo = rivales[0].n
	_dice("Un ojo cuida a su dueño\ny el otro no pierde de vista al enemigo")
	await _rodar(3.4, func(t: float) -> void: _camara(centro + Vector3(-0.05, 0, 0.0), t, [[0.0, 90, 6, 2.95, 0.68, 46], [3.4, 90, 5, 1.95, 0.66, 44]]))


func _toma_lengua() -> void:
	_poner([-1.5, 0, 90], [-3.1, -1.3, 82], [[1.6, 0, -90]])
	cromo.mira_a = actor
	cromo.enemigo = rivales[0].n
	cromo.color_robado = Color("#8f7be0")
	_dice("Lengüetazo\nLe roba el color al enemigo")
	var cosas := _una_vez([[0.35, func() -> void: cromo.anima(&"lenguetazo", 0.1)], [1.55, func() -> void: rivales[0].clip("Sorpresa", 0.1, 1.2)], [1.95, func() -> void: cromo.anima(&"curiosidad", 0.2)]])
	await _rodar(3.7, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.95, 1.6, t)
		_camara((centro + Vector3(0.05, 0, 0)).lerp(centro + Vector3(-0.75, 0, 0), u), t, [[0.0, 146, 8, 4.1, 0.55, 46], [0.8, 142, 8, 3.9, 0.55, 46], [1.7, 128, 8, 3.2, 0.56, 45], [3.7, 118, 8, 3.1, 0.56, 45]]))


func _toma_brasa() -> void:
	_poner([-2.1, 0, 90], [-3.7, -1.4, 84], [[2.0, -0.30, -90], [2.75, 0.65, -98]])
	cromo.mira_a = actor
	cromo.enemigo = rivales[0].n
	_dice("Brasa\nSe le enciende la garganta y escupe fuego")
	var cosas := _una_vez([[0.20, func() -> void: cromo.anima(&"brasa", 0.12)], [2.9, func() -> void: cromo.anima(&"idle", 0.2)]])
	await _rodar(4.0, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.85, 1.35, t)
		_camara((centro + Vector3(-1.85, 0, 0)).lerp(centro + Vector3(0.95, 0, 0), u), t, [[0.0, 124, 6, 2.6, 0.66, 45], [0.85, 128, 7, 2.35, 0.70, 45], [1.40, 142, 11, 6.0, 0.62, 48], [4.4, 146, 13, 5.7, 0.60, 48]]))


func _toma_copo() -> void:
	_poner([-2.0, 0, 90], [-3.6, -1.4, 84], [[4.2, 0.1, -90], [4.9, -0.8, -90]])
	cromo.mira_a = actor
	cromo.enemigo = _piso(centro + Vector3(2.0, 0, 0.0)) + Vector3(0, 0.42, 0)
	_dice("Copo\nVa, pega, vuelve a su mano y los deja lentos")
	rivales[0].va(_piso(centro + Vector3(-0.6, 0, 0.1)), 1.9)
	rivales[1].va(_piso(centro + Vector3(-0.3, 0, -0.8)), 1.9)
	var cosas := _una_vez([[0.15, func() -> void: cromo.anima(&"copo", 0.12)]])
	await _rodar(4.7, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.72, 1.10, t) * (1.0 - smoothstep(1.55, 2.05, t))
		_camara((centro + Vector3(-1.75, 0, 0)).lerp(centro + Vector3(0.35, 0, 0), u), t, [[0.0, 136, 9, 3.0, 0.62, 46], [0.70, 138, 10, 3.0, 0.68, 46], [1.10, 142, 14, 5.6, 0.55, 48], [1.55, 140, 13, 5.2, 0.55, 48], [2.05, 106, 7, 2.45, 0.60, 44], [2.75, 102, 7, 2.30, 0.60, 44], [4.7, 122, 9, 3.6, 0.58, 46]]))


func _toma_centella() -> void:
	_poner([-2.3, 0.2, 90], [-3.6, 1.6, 90], [[1.5, 0.35, -90], [2.7, -1.35, -70], [3.7, 0.95, -100], [4.9, -0.5, -85]])
	cromo.mira_a = null
	cromo.enemigo = rivales[0].n
	cromo.encadena = [rivales[1].n, rivales[2].n, rivales[3].n]
	_dice("Centella\nSalta de un enemigo a otro")
	var cosas := _una_vez([[0.15, func() -> void: cromo.anima(&"centella", 0.12)], [2.6, func() -> void: cromo.anima(&"alegria", 0.2)]])
	await _rodar(4.2, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.35, 0, 0), t, [[0.0, 226, 11, 4.4, 0.66, 48], [0.85, 222, 12, 4.7, 0.66, 48], [2.0, 214, 14, 5.4, 0.60, 48], [4.2, 206, 13, 5.2, 0.60, 48]]))


func _toma_prisma() -> void:
	_poner([-2.4, 0, 90], [-3.4, 3.4, 110], [[2.3, 0, -90], [3.2, -1.05, -80], [3.3, 1.05, -100], [2.2, -1.55, -60], [2.0, 1.55, -120]])
	cromo.mira_a = null
	cromo.enemigo = rivales[0].n
	_dice("Cada hechizo le prende una gema")
	var cosas := _una_vez([[0.30, func() -> void: cromo.prende(&"fuego")], [0.65, func() -> void: cromo.prende(&"hielo")], [1.00, func() -> void: cromo.prende(&"rayo")], [1.45, func() -> void:
		_dice("Prisma\nCon las tres prendidas, todos los colores a la vez")
		cromo.anima(&"prisma", 0.12)], [4.95, func() -> void: cromo.anima(&"victoria", 0.2)]])
	await _rodar(7.0, func(t: float) -> void:
		cosas.call(t)
		if t < 2.70:
			var u := smoothstep(1.30, 1.90, t)
			_camara((centro + Vector3(-2.12, 0, 0)).lerp(centro + Vector3(-2.15, 0, 0), u), t, [[0.0, 96, 8, 1.75, 0.74, 40], [1.30, 100, 7, 1.60, 0.76, 40], [1.95, 126, 7, 3.0, 0.80, 45], [2.70, 134, 8, 3.0, 0.80, 45]])
		else:
			_camara((centro + Vector3(-0.9, 0, 0)).lerp(centro + Vector3(0.3, 0, 0), smoothstep(2.7, 4.3, t)), t, [[2.70, 238, 11, 4.4, 0.80, 50], [4.0, 226, 13, 5.3, 0.75, 50], [5.2, 216, 16, 6.2, 0.70, 50], [7.0, 208, 13, 5.6, 0.70, 50]]))


func _toma_camuflaje() -> void:
	_poner([-0.9, 0, 90], [-3.7, 1.2, 100], [[4.6, 0.10, -90], [5.3, 0.75, -95]])
	cromo.mira_a = null
	cromo.enemigo = rivales[0].n
	_dice("Camuflaje\nDeja la piel vacía y se escapa")
	var cosas := _una_vez([[0.10, func() -> void: cromo.anima(&"camuflaje", 0.1)], [0.30, func() -> void:
		rivales[0].va(_piso(centro + Vector3(0.55, 0, -0.10)), 3.4)
		rivales[1].va(_piso(centro + Vector3(0.40, 0, 0.72)), 3.4)], [1.40, func() -> void:
		cromo.enemigo = null
		cromo.vuelve = false
		_camina_a(centro + Vector3(-0.2, 0, 1.95), 0.85)], [2.25, func() -> void: _camina_a(centro + Vector3(2.35, 0, 1.85), 1.15)], [1.75, func() -> void:
		rivales[0].meta = Vector3.INF
		rivales[0].mira = deg_to_rad(-88)
		rivales[0].clip("Punalada", 0.08, 1.2)], [1.95, func() -> void:
		rivales[1].meta = Vector3.INF
		rivales[1].mira = deg_to_rad(-125)
		rivales[1].clip("Tajo_doble", 0.08, 1.2)], [2.70, func() -> void: rivales[0].clip("Punalada", 0.08, 1.2)], [3.40, func() -> void:
		mira = deg_to_rad(-146)
		cromo.anima(&"idle", 0.1)], [3.80, func() -> void:
		cromo.vuelve = true
		cromo.anima(&"reaparecer", 0.08)
		_dice("¡Tará!")], [4.02, func() -> void:
		for k in 2:
			var d: Vector3 = cromo.global_position - rivales[k].n.global_position
			rivales[k].mira = atan2(d.x, d.z)
			rivales[k].clip("Sorpresa", 0.06, 1.4)]])
	await _rodar(5.5, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.35 + 0.65 * smoothstep(2.8, 4.0, t), 0, 0.35), t, [[0.0, 158, 9, 4.4, 0.58, 46], [1.4, 156, 10, 4.3, 0.55, 46], [3.4, 152, 11, 4.5, 0.55, 46], [5.5, 146, 9, 4.1, 0.62, 46]]))


func _toma_estornudo() -> void:
	_poner([-0.4, 0, 90], [-2.9, 1.3, 95], [])
	cromo.mira_a = null
	cromo.color_estornudo = &"carino"
	_dice("A veces estornuda y queda de cualquier color")
	var cosas := _una_vez([[0.10, func() -> void: cromo.anima(&"estornudo", 0.1)]])
	seed(5)
	await _rodar(3.2, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.10 + 0.35 * smoothstep(1.0, 1.4, t), 0, 0), t, [[0.0, 134, 7, 2.7, 0.60, 45], [1.0, 136, 7, 2.5, 0.62, 45], [1.4, 142, 14, 3.5, 0.40, 46], [3.2, 136, 13, 3.3, 0.40, 46]]))


func _toma_antojo() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	cromo.mira_a = null
	_dice("Chispa le da la luz...\ny él siempre está a punto de comérsela")
	cromo.color_estornudo = &""
	var cosas := _una_vez([[0.05, func() -> void: cromo.anima(&"antojo", 0.1)]])
	await _rodar(4.2, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.25, 0, 0), t, [[0.0, 132, 6, 2.6, 0.60, 43], [2.0, 128, 5, 2.15, 0.62, 43], [4.2, 122, 5, 2.25, 0.62, 43]]))


func _toma_siente() -> void:
	cromo.mira_a = null
	_dice("Lo que siente se le nota en la piel")
	for q in [["enojo", 1.8, 118, 6, 2.7, 0.58], ["alegria", 2.0, 124, 6, 2.7, 0.62], ["afecto", 2.0, 112, 5, 2.4, 0.60], ["dormir", 2.0, 124, 11, 2.5, 0.38]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		cromo.anima(StringName(q[0]), 0.0)
		if q[0] == "dormir": cromo.anim.seek(1.1, true)
		await _rodar(q[1], func(t: float) -> void:
			_camara(centro + Vector3(0.1, 0, 0), t, [[0.0, q[2], q[3], q[4], q[5], 42], [q[1], q[2] + 10, q[3], q[4] - 0.2, q[5], 42]]))


func _toma_caida() -> void:
	_poner([0, 0, 90], [-2.4, -1.4, 80], [[1.9, 0, -90]])
	cromo.mira_a = null
	_dice("Si cae, pierde el color")
	var cosas := _una_vez([[0.0, func() -> void: rivales[0].clip("Punalada", 0.05, 1.3)], [0.18, func() -> void: cromo.anima(&"recibir_golpe", 0.06)], [0.75, func() -> void:
		cromo.anima(&"ko", 0.10)
		rivales[0].va(_piso(centro + Vector3(7.0, 0, 4.0)), 3.4)], [3.35, func() -> void:
		cromo.anima(&"levantarse", 0.12)
		_dice("y al levantarse, le vuelve")]])
	await _rodar(5.7, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.12, 0, -0.05), t, [[0.0, 136, 9, 3.6, 0.55, 45], [1.5, 130, 12, 3.0, 0.38, 45], [3.2, 126, 15, 2.35, 0.32, 42], [4.3, 122, 10, 3.0, 0.52, 45], [5.7, 114, 8, 2.8, 0.58, 45]]))


## Los tres juntos, con su dueño.
func _toma_trio() -> void:
	_poner([1.05, 0.10, 82], [0.0, -1.35, 88], [])
	cromo.mira_a = null
	var b: Node3D = preload("res://juego3d/mascotas/bastionte/bastionte.gd").new()
	arena.add_child(b)
	b.se_entretiene = false
	b.scale = Vector3.ONE * 0.95
	b.global_position = _piso(centro + Vector3(0.70, 0, -2.75))
	b.rotation.y = deg_to_rad(100)
	var l: Node3D = preload("res://juego3d/mascotas/lumisan/lumisan.gd").new()
	arena.add_child(l)
	l.scale = Vector3.ONE * 0.62
	l.global_position = _piso(centro + Vector3(0.0, 0, 1.45))
	l.rotation.y = deg_to_rad(70)
	_dice("El tanque, el sanador y el mago")
	var cosas := _una_vez([[0.35, func() -> void: b.anima(&"victoria", 0.15)], [0.55, func() -> void: cromo.anima(&"victoria", 0.15)]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.4, 0, -0.72), t, [[0.0, 92, 8, 5.0, 0.86, 44], [3.6, 88, 7, 5.6, 0.90, 44]]))
	b.queue_free()
	l.queue_free()


# ------------------------------------------------------------------ fotos: TOMAS=clip:segundo+segundo+...:giro:altura:distancia[:calidad][:corrido],...

func _duelo() -> void:
	_poner([-1.9, 0, 90], [-3.4, -1.3, 78], [[2.2, 0, -90], [3.5, -1.5, -75], [3.7, 1.4, -105]])
	cromo.mira_a = actor
	cromo.enemigo = rivales[0].n
	cromo.encadena = [rivales[1].n, rivales[2].n]


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	cromo.se_entretiene = false
	cromo.vuelve = false
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		calidad = int(q[5]) if q.size() > 5 else 0
		_duelo()
		cromo.poner_calidad(calidad)
		for k in 8:
			await get_tree().process_frame
		if q[0] == "prisma":
			for g in [&"fuego", &"hielo", &"rayo"]: cromo.prende(g)
		cromo.anima(StringName(q[0]), 0.0)
		var t := 0.0
		for s in q[1].split("+", false):
			await _pasa(float(s) - t)
			t = float(s)
			cam.fov = 46
			_mirar(centro + Vector3(float(q[6]) if q.size() > 6 else 0.0, 0.62, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
			await ultimo.listo
			await _sacar("%s/f_%03d.png" % [carpeta, n])
			n += 1


# ------------------------------------------------------------------ láminas

func _lamina(d: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	cromo.se_entretiene = false
	cromo.vuelve = false
	cromo.mira_a = null
	await call("_lamina_" + (OS.get_environment("PARTE") if OS.get_environment("PARTE") != "" else "diseno"), d)


func _lamina_diseno(d: String) -> void:
	var f := centro + Vector3(-0.02, 0, 0)
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _foto(d + "/ahora", f + Vector3(-0.02, 0, 0), 132, 7, 2.95, 0.62, 40, 1.15)
	await _foto(d + "/cara", f + Vector3(0.35, 0, 0), 86, 5, 2.2, 0.66, 40, 0.2)
	await _foto(d + "/lado", f, 178, 6, 3.0, 0.56, 40, 0.2)
	await _foto(d + "/atras", f + Vector3(-0.15, 0, 0), -38, 20, 3.1, 0.56, 40, 0.2)
	_poner([0.30, 1.25, 80], [0, 0, 84], [])
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.55), 78, 8, 4.7, 0.84, 40, 1.15)
	# los colores que le prestan
	for q in [&"fuego", &"hielo", &"rayo", &"prisma"]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		cromo.tinie(q, 0.02)
		cromo.dura_color = 60.0
		for g in ([&"fuego", &"hielo", &"rayo"] if q == &"prisma" else [q]):
			cromo.prende(g)
		await _foto("%s/color_%s" % [d, q], f + Vector3(0.04, 0, 0), 48, 8, 3.0, 0.60, 40, 1.15)
	# cambiando de color, a mitad de camino
	_poner([0, 0, 90], [-30, 0, 90], [])
	cromo.tinie(&"hielo", 0.02)
	await _pasa(1.0)
	cromo.tinie(&"fuego", 1.6, 1.0)
	await _foto(d + "/cambiando", f + Vector3(-0.08, 0, 0), 132, 9, 2.95, 0.58, 40, 0.84)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _pasa(0.30)
	for q in [["R", 0.75], ["L", -0.55]]:
		cromo._ojo_w[q[0]] = 0.0
	await _foto(d + "/ojos", _h("Cabeza") + Vector3(0.20, 0, 0), 88, 6, 1.35, 0.10, 40, 0.42)
	await _foto(d + "/gemas", _h("Sombrero"), 84, 10, 0.95, 0.12, 40, 0.2)
	await _foto(d + "/prisma_cola", _h("Prisma"), 158, 6, 0.78, 0.0, 40, 0.2)
	await _foto(d + "/libro", _h("Libro"), 180, 4, 0.80, -0.05, 40, 0.1)
	await _foto(d + "/frascos", _h("Frascos"), 0, 4, 0.80, -0.05, 40, 0.1)
	await _foto(d + "/chispa", _h("Chispa"), 66, 6, 0.52, 0.0, 40, 0.1)
	await _foto(d + "/mano", _h("Mano_R") + Vector3(0.05, 0, 0), 40, 22, 0.70, 0.0, 40, 0.1)
	# lo que siente
	for q in [[&"enojo", 0.95, 62, 6, 2.6, 0.62], [&"miedo", 0.75, 60, 8, 2.5, 0.50], [&"afecto", 1.10, 66, 5, 2.4, 0.64], [&"tristeza", 1.35, 58, 6, 2.5, 0.50], [&"alegria", 0.86, 60, 6, 2.7, 0.66], [&"sorpresa", 0.30, 58, 5, 2.7, 0.70],
			[&"dormir", 1.5, 56, 11, 2.4, 0.40], [&"antojo", 1.80, 66, 4, 2.4, 0.64], [&"estornudo", 1.12, 60, 6, 2.6, 0.56], [&"ko", 1.85, 128, 15, 2.55, 0.26]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		cromo.anima(q[0], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(0.12, 0, 0), q[2], q[3], q[4], q[5], 40, q[1])
	# los tres juntos
	_poner([1.05, 0.10, 78], [0.0, -1.35, 88], [])
	var b: Node3D = preload("res://juego3d/mascotas/bastionte/bastionte.gd").new()
	arena.add_child(b)
	b.se_entretiene = false
	b.scale = Vector3.ONE * 0.95
	b.global_position = _piso(centro + Vector3(0.70, 0, -2.75))
	b.rotation.y = deg_to_rad(100)
	var l: Node3D = preload("res://juego3d/mascotas/lumisan/lumisan.gd").new()
	arena.add_child(l)
	l.scale = Vector3.ONE * 0.62
	l.global_position = _piso(centro + Vector3(0.0, 0, 1.45)) + Vector3(0, 0.0, 0)
	l.rotation.y = deg_to_rad(70)
	await _foto(d + "/trio", centro + Vector3(0.4, 0, -0.72), 89, 7, 5.45, 0.90, 44, 1.2)


## Cada hechizo en su mejor momento.
func _lamina_habilidades(d: String) -> void:
	cromo.dura_color = 60.0
	var uno := [[1.6, 0, -90]]
	var dos := [[2.0, -0.30, -90], [2.75, 0.65, -98]]
	var cuatro := [[1.5, 0.35, -90], [2.7, -1.35, -70], [3.7, 0.95, -100], [4.9, -0.5, -85]]
	var cinco := [[2.3, 0, -90], [3.2, -1.05, -80], [3.3, 1.05, -100], [2.2, -1.55, -60], [2.0, 1.55, -120]]
	for q in [["lengua_1", &"lenguetazo", 0.375, [-1.3, 0, 90], [-30, 0, 90], uno, 0.10, 146, 8, 3.7, 0.52, 44], ["lengua_2", &"lenguetazo", 0.98, [-1.3, 0, 90], [-30, 0, 90], uno, 0.05, 140, 8, 3.7, 0.52, 44],
			["brasa_1", &"brasa", 0.93, [-2.0, 0, 90], [-30, 0, 90], dos, -1.72, 126, 7, 2.5, 0.60, 44], ["brasa_2", &"brasa", 1.10, [-2.0, 0, 90], [-30, 0, 90], dos, 0.15, 140, 9, 4.6, 0.58, 46], ["brasa_3", &"brasa", 1.52, [-2.0, 0, 90], [-30, 0, 90], dos, 1.25, 140, 12, 5.7, 0.60, 48],
			["copo_1", &"copo", 0.70, [-2.0, 0, 90], [-30, 0, 90], uno, -1.95, 134, 10, 2.7, 0.70, 44], ["copo_2", &"copo", 1.12, [-2.0, 0, 90], [-30, 0, 90], uno, 0.5, 142, 14, 4.6, 0.50, 46], ["copo_3", &"copo", 2.02, [-2.0, 0, 90], [-30, 0, 90], [], -1.85, 104, 6, 2.25, 0.60, 44],
			["centella_1", &"centella", 0.70, [-2.3, 0.2, 90], [-30, 0, 90], cuatro, -2.2, 140, 8, 3.0, 0.78, 44], ["centella_2", &"centella", 0.955, [-2.3, 0.2, 90], [-30, 0, 90], cuatro, -0.10, 214, 12, 5.5, 0.62, 48],
			["prisma_1", &"prisma", 1.18, [-2.4, 0, 90], [-30, 0, 90], cinco, -2.25, 128, 7, 3.1, 0.82, 44], ["prisma_2", &"prisma", 1.95, [-2.4, 0, 90], [-30, 0, 90], cinco, -0.50, 222, 12, 5.4, 0.74, 50], ["prisma_3", &"prisma", 2.86, [-2.4, 0, 90], [-30, 0, 90], cinco, 0.35, 208, 14, 6.6, 0.75, 50],
			["camuflaje", &"camuflaje", 1.35, [-0.3, 0, 90], [-30, 0, 90], [], -0.25, 134, 9, 2.9, 0.55, 44], ["reaparecer", &"reaparecer", 0.36, [0, 0, 90], [-30, 0, 90], [], 0.05, 124, 7, 3.2, 0.72, 44], ["estornudo_2", &"estornudo", 1.16, [-0.4, 0, 90], [-30, 0, 90], [], 0.15, 138, 10, 3.0, 0.48, 46],
			["charco", &"ko", 1.88, [0, 0, 90], [-30, 0, 90], [], 0.12, 126, 15, 2.6, 0.26, 44], ["revive", &"levantarse", 1.02, [0, 0, 90], [-30, 0, 90], [], 0.10, 122, 10, 2.9, 0.52, 44]]:
		_poner(q[3], q[4], q[5])
		seed(21)
		for r in rivales:
			r.ap.seek(0.4, true)
		cromo.color_robado = Color("#8f7be0")
		cromo.color_estornudo = &"carino"
		if not q[5].is_empty():
			cromo.enemigo = rivales[0].n
			cromo.encadena = []
			for k in range(1, q[5].size()): cromo.encadena.append(rivales[k].n)
		if q[1] == &"prisma":
			for g in [&"fuego", &"hielo", &"rayo"]: cromo.prende(g)
		if q[1] == &"levantarse":
			cromo.anima(&"ko", 0.0)
			await _pasa(1.88)
		cromo.anima(q[1], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[7], q[8], q[9], q[10], q[11], q[2])


# ------------------------------------------------------------------ comprobación

func _comprobar() -> void:
	print("Cromante")
	sigue = false
	cromo.se_entretiene = false
	cromo.mira_a = null
	var CL: Dictionary = Cromante.Eventos.CLIPS
	for r in rivales: r.guarda(true)
	_ok(cromo.anim.get_animation_list().size() == 34 and CL.size() == 34, "tiene sus 34 animaciones")
	var faltan := []
	for c in CL:
		for e in CL[c].get("sonidos", []):
			if cromo._sonido(e[1]) == null: faltan.append(e[1])
		for e in CL[c].get("efectos", []):
			if not cromo.fx.has_method("_" + str(e[1])): faltan.append(e[1])
		for e in CL[c].get("colores", []):
			if not Cromante.Colores.TABLA.has(e[1]) and not e[1] in [&"robado", &"azar"]: faltan.append(e[1])
		if absf(cromo.anim.get_animation(c).length - float(CL[c].dura)) > 0.012: faltan.append("%s dura %.2f y no %.2f" % [c, cromo.anim.get_animation(c).length, CL[c].dura])
	_ok(faltan.is_empty(), "están todos los sonidos, efectos y colores que piden %s" % [faltan])
	# los eventos, en orden y a tiempo
	var salio := []
	cromo.evento.connect(func(c: StringName, q: StringName) -> void: salio.append([c, q, cromo._t]))
	var mal := []
	var tarde := 0.0
	cromo.vuelve = false
	for c in CL:
		salio.clear()
		cromo.anima(c, 0.0)
		await _pasa(float(CL[c].dura) + 0.12)
		var ev: Array = CL[c].eventos
		var hay := salio.filter(func(q: Array) -> bool: return q[0] == c and q[1] != &"gemas_listas")
		for i in ev.size():
			if i >= hay.size() or hay[i][1] != ev[i][1]: mal.append("%s/%s" % [c, ev[i][1]])
			else: tarde = maxf(tarde, absf(float(hay[i][2]) - float(ev[i][0])))
	_ok(mal.is_empty(), "todos los eventos salen, y en orden %s" % [mal])
	_ok(tarde < 0.05, "a lo más %.3f s después de su momento (un cuadro)" % tarde)
	# los pies plantados
	for c in [&"idle", &"vigilancia", &"brasa", &"centella", &"enojo", &"afecto"]:
		cromo.anima(c, 0.0)
		await _pasa(0.05)
		var de: Vector3 = cromo.hueso("Pie_R")
		var corre := 0.0
		for k in 40:
			await get_tree().process_frame
			corre = maxf(corre, cromo.hueso("Pie_R").distance_to(de))
		_ok(corre < 0.03, "en %s el pie se corre a lo más %.3f" % [c, corre])
	# los hechizos le avisan al juego en el lugar justo
	cromo.vuelve = true
	var pegas := []
	cromo.pega.connect(func(h: StringName, p: Vector3, q: Variant, n: int) -> void: pegas.append([h, p, q, n, 0.0 if q == null else ((p - cromo.punto(q)) * Vector3(1, 0, 1)).length()]))
	cromo.apaga_gemas()
	for q in [[&"lenguetazo", 1, 2.4], [&"brasa", 1, 4.5], [&"copo", 2, 4.5], [&"centella", 3, 4.5], [&"prisma", 6, 5.0]]:
		if q[0] == &"prisma": _ok(cromo.gemas_listas(), "con los tres elementos usados, las tres gemas están prendidas")
		_poner_sin_tocar(q[2])
		cromo.anima(&"idle", 0.0)
		cromo.anima(q[0], 0.05)
		pegas.clear()
		var punta := 9.0
		var t := 0.0
		while t < float(CL[q[0]].dura) + 1.2:
			await get_tree().process_frame
			t += get_process_delta_time()
			if q[0] == &"lenguetazo": punta = minf(punta, cromo.hueso("Lengua_Punta").distance_to(cromo.punto(rivales[0].n)))
		var cerca := 0.0
		for p in pegas: cerca = maxf(cerca, p[4])
		_ok(pegas.size() == q[1] and cerca < 0.6, "%s avisa %d veces, a lo más a %.2f de su blanco" % [q[0], pegas.size(), cerca])
		if q[0] == &"lenguetazo": _ok(punta < 0.25, "la lengua llega al enemigo (a %.2f)" % punta)
		if q[0] == &"centella": _ok(pegas[0][2] == rivales[0].n and pegas[1][2] == rivales[1].n and pegas[2][2] == rivales[2].n, "y salta en el orden que le dieron")
	_ok(not cromo.gemas_listas(), "el prisma gasta las gemas")
	# si le cortan el rayo por la mitad
	_poner_sin_tocar(5.0)
	for g in [&"fuego", &"hielo", &"rayo"]: cromo.prende(g)
	cromo.anima(&"prisma", 0.05)
	await _pasa(1.75)
	pegas.clear()
	cromo.anima(&"recibir_golpe", 0.05)
	await _pasa(1.6)
	_ok(pegas.is_empty() and cromo.gemas_listas() and cromo.fx._vivos.filter(func(b: Dictionary) -> bool: return b.has("rayo")).is_empty(), "si le pegan a mitad del prisma, el rayo se apaga, no revienta y le quedan las gemas")
	cromo.apaga_gemas()
	# y si el enemigo camina mientras lo quema, el rayo va con él
	_poner_sin_tocar(5.0)
	cromo.pega.disconnect(_pega)
	pegas.clear()
	cromo.anima(&"prisma", 0.05)
	rivales[0].va(rivales[0].n.global_position + Vector3(0, 0, 3.4), 1.0)
	await _pasa(3.3)
	var lejos := 0.0
	for p in pegas: lejos = maxf(lejos, p[4])
	_ok(pegas.size() == 6 and lejos < 0.35, "si el enemigo camina, el rayo lo sigue (a lo más a %.2f)" % lejos)
	cromo.pega.connect(_pega)
	# el color
	cromo.anima(&"brasa", 0.05)
	await _pasa(1.0)
	_ok(cromo.color() == &"fuego" and cromo._cambia >= 1.0, "con la brasa se pone de fuego")
	await _pasa(4.6)
	_ok(cromo.color() == &"perla", "y a los segundos vuelve a quedar sin color")
	cromo.color_robado = Color(0.2, 0.7, 0.3)
	cromo.anima(&"lenguetazo", 0.05)
	await _pasa(0.9)
	_ok(str(cromo.color()).begins_with("robado_"), "la lengua le deja el color del enemigo (%s)" % cromo.color())
	# esconderse
	cromo.anima(&"camuflaje", 0.05)
	await _pasa(2.4)
	_ok(cromo._oculto and cromo._v.camufla > 0.95 and cromo.clip() == &"idle", "escondido sigue escondido mientras espera")
	cromo.anima(&"caminar", 0.05)
	await _pasa(0.3)
	_ok(cromo._oculto, "y mientras camina")
	cromo.anima(&"brasa", 0.05)
	await _pasa(0.4)
	_ok(not cromo._oculto and cromo._v.camufla < 0.1, "pero si ataca, se le ve")
	# mirar: no se acumula ni le mueve los pies
	await _pasa(2.0)
	cromo.vuelve = false
	cromo.anima(&"vigilancia", 0.0)
	await _pasa(3.4)
	cromo.anima(&"idle", 0.0)
	cromo.mira_a = actor
	cromo.enemigo = rivales[0].n
	actor.colocar(_piso(cromo.global_position + cromo.global_basis * Vector3(2.0, 0, 1.5)))
	await _pasa(1.2)
	var g1: Quaternion = cromo.esqueleto.get_bone_pose_rotation(cromo._h["Cabeza"])
	var pie: Vector3 = cromo.hueso("Mano_R")
	await _pasa(2.0)
	var g2: Quaternion = cromo.esqueleto.get_bone_pose_rotation(cromo._h["Cabeza"])
	_ok(g1.angle_to(g2) < 0.35 and cromo.hueso("Mano_R").distance_to(pie) < 0.03, "mira a su dueño y al enemigo sin torcerse (%.2f) ni mover las manos" % g1.angle_to(g2))
	# sin enemigo, y con el enemigo que desaparece a mitad del hechizo
	cromo.vuelve = true
	cromo.enemigo = null
	cromo.encadena = []
	for c in [&"lenguetazo", &"brasa", &"copo", &"centella", &"prisma"]:
		cromo.anima(&"idle", 0.0)
		cromo.anima(c, 0.0)
		await _pasa(1.4)
		var fantasma := Node3D.new()
		arena.add_child(fantasma)
		fantasma.global_position = _piso(centro + Vector3(3, 0, 0))
		cromo.anima(&"idle", 0.0)
		cromo.enemigo = fantasma
		cromo.encadena = [fantasma]
		cromo.anima(c, 0.0)
		await _pasa(0.86 if c != &"prisma" else 1.6)
		fantasma.free()
		await _pasa(1.0)
		cromo.enemigo = null
		cromo.encadena = []
	_ok(true, "sin enemigo, o si desaparece, los hechizos siguen sin errores")
	# todo se limpia solo, en las cuatro calidades
	for n in 4:
		cromo.poner_calidad(n)
		await _pasa(0.2)
		var van := 0
		var junto := 0
		for c in CL:
			for e in CL[c].get("efectos", []):
				cromo.fx.efecto(e[1])
				van += 1
			await get_tree().process_frame
			junto = maxi(junto, cromo.fx.cuantos())
		await _pasa(6.5)
		_ok(junto <= 26 and cromo.fx.cuantos() == 0 and cromo.fx.get_child_count() == 0, "calidad %d: %d efectos seguidos, a lo más %d a la vez, y se borran solos" % [n, van, junto])
	cromo.poner_calidad(0)
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_ok(sueltos < 3, "no quedan nodos perdidos (%d)" % sueltos)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Tres ratones delante, a esa distancia, sin apagarle las gemas.
func _poner_sin_tocar(lejos: float) -> void:
	cromo.fx.limpia()
	cromo.global_position = _piso(centro + Vector3(-2, 0, 0))
	mira = deg_to_rad(90)
	quieto_mira = true
	cromo.rotation.y = mira
	for k in 3:
		rivales[k].guarda(false)
		rivales[k].pon(centro + Vector3(-2 + lejos + [0.0, 1.2, 1.6][k], 0, [0.0, -1.3, 1.1][k]), -PI * 0.5)
		_limpio(rivales[k])
	cromo.enemigo = rivales[0].n
	cromo.encadena = [rivales[1].n, rivales[2].n]
