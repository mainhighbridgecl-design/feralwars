extends "res://pruebas/bastionte.gd"
## Zarpamiel, el tejón de la miel, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/zarpamiel.tscn y darle F6.
##   1 zarpazos · 2 salto zarpa · 3 molinete · 4 excavada · 5 furia (con la franja llena) · 6 provoca · 7 siesta · 8 golpe · 9 desmayo (otra vez: se levanta)
##   X siguiente animación · G le llena la franja · V cámara del jugador · C calidad · WASD mueve al gato: Zarpamiel lo sigue
##
## Sin mirar: graba_godot.py corre pruebas/zarpamiel.tscn PRUEBA=1
## Láminas: graba_godot.py fotos pruebas/zarpamiel.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno (o ataques)   (las junta herramientas/zarpamiel_lamina.py)
## Video: graba_godot.py video pruebas/zarpamiel.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const Zarpamiel := preload("res://juego3d/mascotas/zarpamiel/zarpamiel.gd")
const GOLPES: Array[StringName] = [&"zarpazos", &"salto_zarpa", &"molinete", &"excavada", &"furia", &"provoca", &"siesta", &"recibir_golpe", &"ko"]
const TALLA := 0.90

var zar: Node3D = null                                      # el mismo que mascota, con su nombre


func _id() -> String:
	return "zarpamiel"


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Zarpamiel.new()
	m.calidad = calidad
	arena.add_child(m)
	m.scale = Vector3.ONE * TALLA
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	zar = m
	m.pega.connect(_pega)
	return m


func _paso(_clip_: StringName, que: StringName) -> void:
	match que:
		&"caida": cam.sacudir(0.06, 0.3)
		&"golpe_suelo": cam.sacudir(0.05, 0.25)
		&"brama": cam.sacudir(0.10, 0.6)
		&"sale": cam.sacudir(0.12, 0.45)
		&"remata": cam.sacudir(0.18, 0.7)


# ------------------------------------------------------------------ lo que haría el juego cuando un golpe suyo llega: acá solo mueve a los de utilería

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


func _pega(ataque: StringName, donde: Vector3, quien: Variant, parte: int) -> void:
	var f: Vector3 = zar.global_basis.z.normalized()
	var r := _de(quien)
	match ataque:
		&"zarpazos":
			if r == null: return
			_pinta(r, "flash_blanco", 0.8, 0.0, 0.25)
			if parte < 2:
				r.meta = Vector3.INF
				r.ap.play("Impacto", 0.03, 1.5)
				r.ap.seek(0.0)
				r.v = f * 0.5 + f.cross(Vector3.UP) * (-0.6 if parte == 0 else 0.6)
			else:
				cam.sacudir(0.08, 0.35)
				r.vuela(f, 4.2, 4.2)
		&"salto_zarpa":
			if r == null: return
			if parte < 9:
				r.meta = Vector3.INF
				r.ap.play("Impacto_fuerte" if parte == 0 else "Impacto", 0.03, 1.7)
				r.ap.seek(0.0)
				_pinta(r, "flash_blanco", 0.7, 0.0, 0.18)
				cam.sacudir(0.03, 0.15)
			else:
				cam.sacudir(0.10, 0.4)
				r.vuela(f, 5.0, 3.4)
		&"molinete":
			cam.sacudir(0.05, 0.25)
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and d.length() < 1.7:
					_pinta(q, "flash_blanco", 0.8, 0.0, 0.25)
					if parte < 2:
						q.meta = Vector3.INF
						q.ap.play("Impacto", 0.03, 1.5)
						q.ap.seek(0.0)
						q.v = d.normalized() * 0.5
					else: q.vuela(d.normalized(), 4.6 + randf(), 3.8 + randf())
		&"excavada":
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and d.length() < 1.1:
					_pinta(q, "flash_blanco", 0.9, 0.0, 0.3)
					q.vuela(f, 1.5, 8.6)
		&"furia":
			if parte < 90:
				if r == null: return
				r.meta = Vector3.INF
				r.ap.play("Impacto", 0.02, 2.0)
				r.ap.seek(0.0)
				r.v = f * 0.35 + f.cross(Vector3.UP) * (0.8 if parte % 2 else -0.8)
				_pinta(r, "flash_blanco", 0.7, 0.0, 0.12)
				cam.sacudir(0.035, 0.14)
			else:
				for q in rivales:
					var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
					if q.n.visible and d.length() < 2.9:
						q.vuela(d.normalized() * 0.8 + f * 0.6, 6.0 + randf() * 2.0, 6.4 + randf() * 1.6)
						_pinta(q, "calor", 1.0, 0.0, 2.2)


## Camina a 0,83 bloques por segundo, corre a 2,2 y galopa a 3,9. Mientras ataca se mueve solo.
func _llevar(dt: float) -> void:
	if zar.clip() in Zarpamiel.ATAQUES:
		_vel = Vector3.ZERO
		if not quieto_mira: mira = zar.rotation.y
		return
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
	if sigue and mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint", &"vigilancia", &"olfatear", &"curiosidad", &"miel"]:
		if r > 0.4 or mascota.clip() in [&"caminar", &"correr", &"sprint"]: mascota.anima(&"idle" if r < 0.4 else (&"caminar" if r < 1.3 else (&"correr" if r < 3.1 else &"sprint")), 0.2)
		mascota.anim.speed_scale = clampf(r / {&"caminar": 0.83, &"correr": 2.2, &"sprint": 3.9}.get(mascota.clip(), 1.0), 0.8, 1.6) if r > 0.4 else 1.0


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
	letrero.text = "Zarpamiel · %s · franja %d%% · calidad %d\n1 zarpazos  2 salto  3 molinete  4 excavada  5 furia%s  6 provoca  7 siesta  8 golpe  9 desmayo\nX animación   G llena la franja   V cámara del jugador   C calidad   WASD mueve al gato" % [
			zar.clip(), roundi(zar.furia * 100.0), calidad, "" if zar.furia_lista() else " (falta rabia)"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < GOLPES.size():
			if GOLPES[k] == &"furia" and not zar.furia_lista():
				return
			sigue = false
			zar.anim.speed_scale = 1.0
			var cerca := rivales.filter(func(r: Rival) -> bool: return r.n.visible)
			cerca.sort_custom(func(a: Rival, b: Rival) -> bool: return a.n.global_position.distance_to(zar.global_position) < b.n.global_position.distance_to(zar.global_position))
			zar.enemigo = cerca[0].n if not cerca.is_empty() else null
			zar.anima(&"levantarse" if GOLPES[k] == &"ko" and zar.clip() == &"ko" else GOLPES[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Zarpamiel.Eventos.CLIPS.keys()
				_clip = (_clip + 1) % l.size()
				sigue = false
				zar.anim.speed_scale = 1.0
				zar.anima(l[_clip])
				return
			KEY_G:
				zar.poner_furia(1.0)
				return
	super(ev)


# ------------------------------------------------------------------ lugares

func _poner(l: Array, d: Array, r: Array, seguir := false) -> void:
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	zar.fx.limpia()
	zar.enemigo = null
	zar.anim.speed_scale = 1.0
	zar._clip = &""
	zar.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	zar.rotation.y = mira
	zar._modelo.visible = true
	zar._mirada = Vector2.ZERO
	zar._cobra = Vector2.ZERO
	zar.poner_furia(0.0)
	zar._f = 0.0
	for q in zar._v: zar._v[q] = 0.62 if q == "pupila" else 0.0
	zar.anim.stop()
	zar.anima(&"idle", 0.0)
	zar.anim.seek(randf() * 0.6, true)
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
	return zar.hueso(n, mas)


## Él y un rival adelante, para las fotos.
func _duelo() -> void:
	_poner([-1.0, 0, 90], [-2.6, -1.5, 90], [[1.3, 0, -90]])
	zar.enemigo = rivales[0].n
	zar.mira_a = actor


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	zar.se_entretiene = false
	zar.vuelve = false
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		calidad = int(q[5]) if q.size() > 5 else 0
		_duelo()
		zar.poner_calidad(calidad)
		for k in 8:
			await get_tree().process_frame
		if q[0] == "furia": zar.poner_furia(1.0)
		zar.anima(StringName(q[0]), 0.0)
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
	zar.se_entretiene = false
	zar.vuelve = false
	zar.mira_a = null
	await call("_lamina_" + (OS.get_environment("PARTE") if OS.get_environment("PARTE") != "" else "diseno"), d)


func _lamina_diseno(d: String) -> void:
	var f := centro + Vector3(0.02, 0, 0)
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _foto(d + "/ahora", f, 130, 7, 3.15, 0.60, 40, 1.15)
	await _foto(d + "/cara", f + Vector3(0.35, 0, 0), 88, 4, 2.5, 0.62, 40, 0.2)
	await _foto(d + "/lado", f, 178, 6, 3.3, 0.54, 40, 0.2)
	await _foto(d + "/atras", f + Vector3(-0.10, 0, 0), 222, 18, 3.3, 0.52, 40, 0.2)
	_poner([0.30, 1.35, 80], [0, 0, 84], [])
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.60), 78, 8, 4.9, 0.84, 40, 1.15)
	# la franja que se llena
	for q in [["franja_1", 0.0], ["franja_2", 0.38], ["franja_3", 0.72], ["franja_4", 1.0]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		zar.poner_furia(q[1])
		zar._f = q[1]
		await _foto("%s/%s" % [d, q[0]], f + Vector3(-0.05, 0, 0), 196, 17, 3.0, 0.56, 40, 1.15)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _pasa(0.30)
	await _foto(d + "/hocico", _h("Cabeza", Vector3(0, 0.05, 0.30)), 118, 4, 1.15, 0.0, 40, 0.42)
	await _foto(d + "/oreja", _h("Oreja_L") + Vector3(0.02, 0.015, 0.035), 56, 10, 0.60, 0.0, 40, 0.75)
	await _foto(d + "/bufanda", _h("Cobra_Cabeza") + Vector3(0.05, -0.03, 0), 128, 4, 0.72, 0.0, 40, 0.1)
	await _foto(d + "/jarro", _h("Jarro", Vector3(0, -0.08, 0)), 172, 14, 0.86, 0.0, 40, 0.1)
	await _foto(d + "/garras", _h("Mano_R") + Vector3(0.12, 0.02, 0), 128, 16, 0.95, 0.0, 40, 0.1)
	await _foto(d + "/pelo", _h("Cuerpo") + Vector3(0, 0.12, 0.10), 200, 34, 1.15, 0.0, 40, 0.1)
	# lo que siente
	for q in [[&"enojo", 1.00, 122, 5, 2.7, 0.60], [&"alegria", 0.86, 118, 5, 2.7, 0.62], [&"miedo", 0.95, 118, 6, 2.6, 0.62], [&"afecto", 1.10, 118, 5, 2.6, 0.62], [&"tristeza", 1.10, 122, 7, 2.6, 0.50], [&"victoria", 1.30, 108, 3, 3.3, 0.86],
			[&"dormir", 1.5, 126, 13, 2.6, 0.40], [&"ko", 1.85, 140, 13, 2.8, 0.34], [&"miel", 1.22, 116, 4, 3.0, 0.72], [&"miel", 3.42, 104, 4, 2.2, 0.90], [&"sorpresa", 0.30, 118, 5, 2.8, 0.66], [&"provoca", 1.20, 122, 4, 3.0, 0.74]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		if q[0] == &"enojo": zar.poner_furia(0.6)
		zar._f = zar.furia
		zar.anima(q[0], 0.0)
		await _foto("%s/%s%s" % [d, q[0], "_2" if q[1] > 3.0 else ""], centro + Vector3(0.12, 0, 0), q[2], q[3], q[4], q[5], 40, q[1])
	# el equipo
	_poner([0.75, 1.05, 80], [-1.55, 0.05, 90], [])
	var b: Node3D = preload("res://juego3d/mascotas/bastionte/bastionte.gd").new()
	var c: Node3D = preload("res://juego3d/mascotas/cromante/cromante.gd").new()
	var u: Node3D = preload("res://juego3d/mascotas/lumisan/lumisan.gd").new()
	for q in [[b, -0.20, -2.35, 102, 0.95], [c, 0.75, -0.72, 94, 0.82], [u, -0.95, 2.55, 70, 0.92]]:
		arena.add_child(q[0])
		q[0].scale = Vector3.ONE * float(q[4])
		q[0].global_position = _piso(centro + Vector3(q[1], 0, q[2]))
		q[0].rotation.y = deg_to_rad(q[3])
		if "se_entretiene" in q[0]: q[0].se_entretiene = false
	await _foto(d + "/equipo", centro + Vector3(0, 0, 0.12), 89, 6, 6.6, 0.98, 40, 1.3)
	b.queue_free()
	c.queue_free()
	u.queue_free()


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(54)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 56)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	zar.se_entretiene = false
	for k in 4:
		await get_tree().process_frame
	var solo_ := OS.get_environment("SOLO")
	for q in ["paseo", "bufanda", "zarpazos", "salto", "molinete", "excavada", "rabia", "jefe", "siesta", "miel", "siente", "equipo"]:
		if solo_ == "" or solo_.split("+").has(q):
			await call("_toma_" + q)


func _toma_paseo() -> void:
	_poner([-6.3, 1.5, 90], [-6.6, 0, 90], [[3, 9, 0]], true)
	quieto_mira = false
	zar.mira_a = actor
	zar.anima(&"correr", 0.0)
	rivales[0].guarda(true)
	_dice("Zarpamiel, el tejón de la miel")
	await _rodar(3.3, func(t: float) -> void:
		_andar(Vector3(1, 0, 0))
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.15, 0)).lerp(zar.global_position, 0.62)
		_camara(medio, t, [[0.0, 52, 8, 4.4, 0.62, 45], [3.3, 78, 7, 3.6, 0.60, 45]]))


func _toma_bufanda() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	var ojo := Node3D.new()                                  # los dos miran a la cámara
	arena.add_child(ojo)
	zar.mira_a = ojo
	zar.anim.seek(0.9, true)
	zar._t = 0.9
	_dice("Una cobra lo mordió una vez.\nDesde entonces es su bufanda")
	await _rodar(3.7, func(t: float) -> void:
		_camara((centro + Vector3(0.05, 0, 0)).lerp(centro + Vector3(0.30, 0, -0.16), smoothstep(0.6, 3.0, t)), t, [[0.0, 116, 6, 3.0, 0.64, 45], [3.0, 134, 5, 1.55, 0.80, 42], [3.7, 135, 5, 1.50, 0.80, 42]])
		ojo.global_position = cam.global_position - Vector3.UP * 0.95)
	zar.mira_a = null
	ojo.queue_free()


func _toma_zarpazos() -> void:
	_poner([-1.5, 0, 90], [-3.2, -1.3, 82], [[0.9, 0, -90]])
	zar.mira_a = actor
	zar.enemigo = rivales[0].n
	_dice("Zarpazos\nDerecha, izquierda y las dos en cruz")
	var cosas := _una_vez([[0.45, func() -> void: zar.anima(&"zarpazos", 0.1)], [1.95, func() -> void: zar.anima(&"alegria", 0.25)]])
	await _rodar(3.3, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.35 + 0.15 * smoothstep(0.4, 1.0, t), 0, 0), t, [[0.0, 150, 8, 3.7, 0.60, 46], [1.1, 144, 9, 3.4, 0.60, 46], [3.3, 126, 8, 3.6, 0.60, 46]]))


func _toma_salto() -> void:
	_poner([-2.9, 0, 90], [-4.4, -1.4, 84], [[1.9, 0, -90]])
	zar.mira_a = actor
	zar.enemigo = rivales[0].n
	_dice("Salto zarpa\nSe le cuelga, lo muele y se va con una voltereta")
	var cosas := _una_vez([[0.30, func() -> void: zar.anima(&"salto_zarpa", 0.12)], [2.95, func() -> void: zar.anima(&"provoca", 0.25)]])
	await _rodar(4.3, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.55, 1.05, t)
		var w := smoothstep(1.70, 2.35, t)
		_camara((centro + Vector3(-2.3, 0, 0)).lerp(centro + Vector3(1.05, 0, 0), u).lerp(centro + Vector3(0.35, 0, 0), w), t, [[0.0, 142, 6, 3.4, 0.56, 46], [0.55, 146, 7, 3.7, 0.62, 46], [1.10, 158, 8, 3.7, 0.78, 46], [1.70, 162, 9, 3.7, 0.78, 46], [2.4, 146, 9, 4.5, 0.66, 46], [4.3, 126, 7, 3.5, 0.66, 46]]))


func _toma_molinete() -> void:
	_poner([0, 0, 90], [-3.0, 2.9, 100], [[2.9, 0.4, -90], [1.2, 2.7, -160], [1.3, -2.7, -25], [-2.4, -1.7, 60], [-2.6, 1.3, 110]])
	zar.mira_a = null
	zar.enemigo = null
	_dice("Molinete\nPara cuando lo rodean")
	for k in 5:
		var d: Vector3 = (rivales[k].n.global_position - zar.global_position) * Vector3(1, 0, 1)
		rivales[k].va(_piso(zar.global_position + d.normalized() * 1.22), 2.3)
	var cosas := _una_vez([[0.55, func() -> void: zar.anima(&"molinete", 0.12)]])
	await _rodar(2.9, func(t: float) -> void:
		cosas.call(t)
		_camara(centro, t, [[0.0, 118, 20, 4.4, 0.50, 47], [0.8, 126, 21, 4.1, 0.50, 47], [2.0, 138, 18, 4.6, 0.50, 47], [3.2, 134, 11, 3.5, 0.50, 46]]))


func _toma_excavada() -> void:
	_poner([-2.4, 0, 90], [-4.0, -1.4, 84], [[2.1, 0, -90]])
	zar.mira_a = actor
	zar.enemigo = rivales[0].n
	_dice("Excavada\nSe mete bajo tierra y le sale por abajo")
	var cosas := _una_vez([[0.30, func() -> void: zar.anima(&"excavada", 0.12)], [1.00, func() -> void: rivales[0].clip("Sorpresa", 0.1, 1.3)]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.80, 1.55, t)
		_camara((centro + Vector3(-1.95, 0, 0)).lerp(centro + Vector3(1.55, 0, 0), u), t, [[0.0, 142, 10, 3.3, 0.45, 46], [0.80, 146, 13, 3.5, 0.42, 46], [1.50, 152, 12, 4.0, 0.62, 48], [2.1, 150, 9, 4.4, 0.95, 48], [3.6, 134, 9, 3.6, 0.62, 46]]))


## Entre dos lo agarran a golpes, y cada golpe le sube la miel por la franja.
func _toma_rabia() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [[1.12, 0.42, -110], [0.62, 1.15, -152]])
	zar.mira_a = null
	zar.enemigo = null
	_dice("Mientras más le pegan, más se enoja")
	var pum := func(k: int) -> void:
		rivales[k].clip("Punalada" if k == 0 else "Tajo_doble", 0.05, 1.5)
	var ay := func(n: float) -> void:
		zar.anima(&"recibir_golpe", 0.04)
		zar.golpe_en(zar.global_transform * Vector3(0.05, 0.64, 0.80))
		zar.poner_furia(n)
	var cosas := _una_vez([[0.15, pum.bind(0)], [0.45, ay.bind(0.34)], [0.95, pum.bind(1)], [1.25, ay.bind(0.67)], [1.75, pum.bind(0)], [2.05, ay.bind(1.0)], [2.15, func() -> void: _dice("Cuando la franja se llena, hierve")],
		[2.30, func() -> void:
			for k in 2: rivales[k].clip("Sorpresa", 0.06, 1.1)], [2.75, func() -> void: zar.anima(&"enojo", 0.12)], [3.50, func() -> void:
			rivales[0].va(_piso(centro + Vector3(7.0, 0, 3.4)), 4.2)
			rivales[1].va(_piso(centro + Vector3(5.0, 0, 6.5)), 4.2)]])
	await _rodar(4.9, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.02, 0, 0), t, [[0.0, 206, 21, 3.5, 0.50, 45], [2.0, 196, 18, 3.1, 0.52, 45], [2.7, 170, 12, 3.1, 0.55, 45], [3.4, 140, 7, 3.2, 0.56, 45], [4.9, 130, 6, 3.3, 0.56, 45]]))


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


func _toma_jefe() -> void:
	_poner([-1.9, 0, 90], [-5.2, 1.9, 92], [])
	zar.mira_a = null
	var j := _jefe(centro + Vector3(3.9, 0, 0), deg_to_rad(-90))
	var ap: AnimationPlayer = j[1]
	var pata := Node3D.new()
	arena.add_child(pata)
	pata.global_position = _piso(centro + Vector3(1.40, 0, 0.0))
	zar.enemigo = pata
	zar.con_efectos = false                                  # ya venía lleno
	zar.con_sonido = false
	zar.poner_furia(1.0)
	zar.con_efectos = true
	zar.con_sonido = true
	zar._f = 1.0
	ap.play("Rugido", 0.0, 1.35)
	ap.seek(0.35, true)
	_dice("No le tiene miedo a nadie")
	var cosas := _una_vez([[0.36, _suena_jefe.bind("jefe_rugido", -3.0, 0.92)], [1.55, func() -> void: zar.anima(&"provoca", 0.15)], [2.05, func() -> void: ap.play("Guardia", 0.3)], [3.55, func() -> void:
		_dice("Furia\nSuelta toda la miel de una vez")
		zar.anima(&"furia", 0.12)], [4.95, func() -> void: ap.play("Sacudir_melena", 0.2, 0.8)], [6.54, func() -> void:
		ap.play("Embestida_frena", 0.10, 0.9)
		_suena_jefe("jefe_rugido", -9.0, 1.12)
		var tw := create_tween()
		tw.tween_property(j[0], "global_position", _piso(centro + Vector3(6.4, 0, 0)), 0.75).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)], [7.5, func() -> void: ap.play("Guardia", 0.3)]])
	await _rodar(8.3, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(3.3, 4.2, t)
		_camara((centro + Vector3(-0.9, 0, 0)).lerp(centro + Vector3(-1.0, 0, 0), u).lerp(centro + Vector3(0.75, 0, 0), smoothstep(4.75, 5.15, t)), t, [[0.0, 246, 4, 5.8, 1.60, 54], [1.5, 236, 4, 5.3, 1.50, 54], [3.2, 226, 5, 5.0, 1.35, 54], [4.0, 186, 7, 4.3, 0.85, 48], [4.75, 180, 8, 4.3, 0.85, 48], [5.2, 184, 9, 4.6, 0.95, 48], [6.3, 178, 10, 4.7, 0.95, 48], [6.9, 172, 13, 5.8, 0.95, 50], [8.3, 160, 9, 4.6, 0.80, 48]]))
	(j[0] as Node3D).queue_free()
	pata.queue_free()


func _toma_siesta() -> void:
	_poner([-0.7, 0, 90], [-30, 0, 92], [])
	zar.mira_a = null
	var j := _jefe(centro + Vector3(2.9, 0, 0.35), deg_to_rad(-90))
	var ap: AnimationPlayer = j[1]
	zar.enemigo = centro + Vector3(1.6, 1.6, 0)
	ap.play("Zarpazo_D", 0.0, 1.0)
	_dice("Si lo tumban, duerme dos segundos...")
	var cosas := _una_vez([[0.0, _suena_jefe.bind("lince_rugido", -7.0, 0.74)], [0.42, func() -> void:
		_suena_jefe("impacto_corte", -7.0, 0.8)
		zar.golpe_en(zar.global_transform * Vector3(0.05, 0.64, 0.80))
		zar.anima(&"siesta", 0.05)], [0.98, func() -> void: ap.play("Vigilar", 0.4)], [2.90, func() -> void: _dice("...y se levanta como si nada")]])
	await _rodar(4.7, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.35, 0, 0), t, [[0.0, 190, 5, 5.0, 1.10, 52], [0.45, 186, 6, 4.8, 1.05, 52], [1.3, 172, 8, 3.1, 0.52, 46], [2.5, 160, 8, 2.4, 0.42, 45], [3.0, 158, 8, 2.8, 0.52, 45], [4.7, 152, 7, 3.2, 0.62, 45]]))
	(j[0] as Node3D).queue_free()


func _toma_miel() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	zar.mira_a = null
	_dice("Su momento favorito...")
	var cosas := _una_vez([[0.05, func() -> void: zar.anima(&"miel", 0.1)], [2.75, func() -> void: _dice("...hasta que Bufanda se lo quita")]])
	await _rodar(4.5, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.08, 0, 0), t, [[0.0, 128, 6, 2.9, 0.62, 43], [1.6, 120, 4, 2.35, 0.76, 43], [3.0, 112, 4, 2.35, 0.78, 43], [4.5, 108, 5, 2.55, 0.68, 43]]))


func _toma_siente() -> void:
	zar.mira_a = null
	for q in [["miedo", 2.1, 116, 6, 2.6, 0.64, "¿Miedo? Él no. La que tiembla es ella"], ["afecto", 1.9, 112, 5, 2.5, 0.60, "También es cariñoso,"], ["victoria", 1.7, 108, 3, 3.1, 0.80, "un poco creído,"], ["dormir", 2.0, 124, 11, 2.5, 0.38, "y cuando duerme, ronca"]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_dice(q[6])
		zar.anima(StringName(q[0]), 0.0)
		if q[0] == "dormir": zar.anim.seek(0.6, true)
		await _rodar(q[1], func(t: float) -> void:
			_camara(centro + Vector3(0.1, 0, 0), t, [[0.0, q[2], q[3], q[4], q[5], 42], [q[1], q[2] + 10, q[3], q[4] - 0.2, q[5], 42]]))


## Los cuatro juntos, con su dueño.
func _toma_equipo() -> void:
	_poner([0.85, 1.00, 80], [-1.45, 0.05, 90], [])
	zar.mira_a = null
	var b: Node3D = preload("res://juego3d/mascotas/bastionte/bastionte.gd").new()
	var c: Node3D = preload("res://juego3d/mascotas/cromante/cromante.gd").new()
	var l: Node3D = preload("res://juego3d/mascotas/lumisan/lumisan.gd").new()
	for q in [[b, -0.15, -2.35, 102, 0.95], [c, 0.80, -0.72, 94, 0.82], [l, -0.95, 2.45, 70, 0.80]]:
		arena.add_child(q[0])
		q[0].scale = Vector3.ONE * float(q[4])
		q[0].global_position = _piso(centro + Vector3(q[1], 0, q[2]))
		q[0].rotation.y = deg_to_rad(q[3])
		if "se_entretiene" in q[0]: q[0].se_entretiene = false
	_dice("El sanador, el luchador, el mago y el tanque")
	var cosas := _una_vez([[0.30, func() -> void: b.anima(&"victoria", 0.15)], [0.50, func() -> void: c.anima(&"victoria", 0.15)], [0.70, func() -> void: zar.anima(&"victoria", 0.15)]])
	await _rodar(4.0, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0, 0, 0.12), t, [[0.0, 92, 7, 5.7, 0.95, 44], [4.0, 88, 6, 6.3, 1.00, 44]]))
	b.queue_free()
	c.queue_free()
	l.queue_free()




# ------------------------------------------------------------------ la lámina de los ataques

func _lamina_ataques(d: String) -> void:
	var uno := [[1.2, 0, -90]]
	var lejos := [[2.2, 0, -90]]
	var cinco := [[1.15, 0.2, -95], [0.40, 1.15, -160], [0.45, -1.12, -22], [-0.95, -0.75, 55], [-1.0, 0.65, 120]]
	for q in [["zarpazos_1", &"zarpazos", 0.235, [-0.6, 0, 90], uno, 0.0, 0.25, 148, 8, 3.1, 0.62, 44], ["zarpazos_2", &"zarpazos", 0.41, [-0.6, 0, 90], uno, 0.0, 0.25, 148, 8, 3.1, 0.62, 44], ["zarpazos_3", &"zarpazos", 0.74, [-0.6, 0, 90], uno, 0.2, 0.30, 148, 9, 3.4, 0.62, 44],
			["salto_1", &"salto_zarpa", 0.52, [-1.6, 0, 90], [[1.9, 0, -90]], 0.2, 0.30, 152, 6, 4.3, 0.75, 46], ["salto_2", &"salto_zarpa", 1.13, [-1.6, 0, 90], [[1.9, 0, -90]], 0.3, 1.45, 154, 8, 3.3, 0.82, 46], ["salto_3", &"salto_zarpa", 1.60, [-1.6, 0, 90], [[1.9, 0, -90]], 0.3, 1.00, 154, 8, 4.2, 0.90, 46],
			["molinete", &"molinete", 0.66, [0, 0, 90], cinco, 0.3, 0.0, 124, 19, 5.1, 0.52, 46],
			["excavada_1", &"excavada", 0.42, [-1.9, 0, 90], lejos, 0.1, -1.75, 146, 12, 3.0, 0.35, 46], ["excavada_2", &"excavada", 1.02, [-1.9, 0, 90], lejos, 0.1, 0.60, 152, 14, 4.1, 0.35, 46], ["excavada_3", &"excavada", 1.36, [-1.9, 0, 90], lejos, 0.1, 1.70, 152, 9, 4.4, 0.85, 46],
			["provoca", &"provoca", 1.10, [0, 0, 90], [], 0.3, 0.05, 120, 4, 3.0, 0.72, 44], ["siesta", &"siesta", 1.12, [0, 0, 90], [], 0.0, 0.18, 126, 9, 2.3, 0.34, 44], ["despierta", &"siesta", 3.20, [0, 0, 90], [], 0.0, 0.15, 126, 7, 2.6, 0.58, 44]]:
		_poner(q[3], [-30, 0, 90], q[4])
		seed(21)
		zar.poner_furia(q[5])
		zar._f = q[5]
		for r in rivales: r.ap.seek(0.4, true)
		if not q[4].is_empty() and q[1] != &"molinete": zar.enemigo = rivales[0].n
		zar.anima(q[1], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[7], q[8], q[9], q[10], q[11], q[2])
	# la furia, contra un jefe
	for q in [["furia_1", 0.66, -1.75, 150, 7, 3.0, 0.62, 44], ["furia_2", 0.98, -0.75, 176, 8, 4.6, 0.95, 48], ["furia_3", 1.95, 0.75, 180, 8, 4.4, 0.95, 48], ["furia_4", 3.10, 0.95, 174, 13, 5.2, 0.85, 50], ["furia_5", 3.55, 0.80, 164, 15, 5.2, 0.60, 50]]:
		_poner([-1.9, 0, 90], [-30, 0, 90], [])
		seed(21)
		zar.con_efectos = false
		zar.poner_furia(1.0)
		zar.con_efectos = true
		zar._f = 1.0
		var j := _jefe(centro + Vector3(3.9, 0, 0), deg_to_rad(-90))
		(j[1] as AnimationPlayer).play("Guardia" if q[1] < 1.5 else "Sacudir_melena", 0.0)
		(j[1] as AnimationPlayer).seek(0.0 if q[1] < 3.0 else 0.4, true)
		var pata := Node3D.new()
		arena.add_child(pata)
		pata.global_position = _piso(centro + Vector3(1.40, 0, 0.0))
		zar.enemigo = pata
		zar.anima(&"furia", 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[2], 0, 0), q[3], q[4], q[5], q[6], q[7], q[1])
		(j[0] as Node3D).queue_free()
		pata.queue_free()


# ------------------------------------------------------------------ comprobación

func _comprobar() -> void:
	print("Zarpamiel")
	sigue = false
	zar.se_entretiene = false
	zar.mira_a = null
	var CL: Dictionary = Zarpamiel.Eventos.CLIPS
	for r in rivales: r.guarda(true)
	_ok(zar.anim.get_animation_list().size() == 33 and CL.size() == 33, "tiene sus 33 animaciones")
	var faltan := []
	for c in CL:
		for e in CL[c].get("sonidos", []):
			if zar._sonido(e[1]) == null: faltan.append(e[1])
		for e in CL[c].get("efectos", []):
			if not zar.fx.has_method("_" + str(e[1])): faltan.append(e[1])
		if absf(zar.anim.get_animation(c).length - float(CL[c].dura)) > 0.012: faltan.append("%s dura %.2f y no %.2f" % [c, zar.anim.get_animation(c).length, CL[c].dura])
	for q in [&"tajo_1", &"tajo_2", &"tajo_3", &"tajo_cruz", &"se_llena"]:
		if zar._sonido(q) == null: faltan.append(q)
	_ok(faltan.is_empty(), "están todos los sonidos y efectos que piden %s" % [faltan])
	# los eventos, en orden y a tiempo
	var salio := []
	zar.evento.connect(func(c: StringName, q: StringName) -> void: salio.append([c, q, zar._t]))
	var mal := []
	var tarde := 0.0
	zar.vuelve = false
	for c in CL:
		salio.clear()
		zar.anima(c, 0.0)
		await _pasa(float(CL[c].dura) + 0.12)
		var ev: Array = CL[c].eventos
		var hay := salio.filter(func(q: Array) -> bool: return q[0] == c and q[1] != &"furia_llena")
		for i in ev.size():
			if i >= hay.size() or hay[i][1] != ev[i][1]: mal.append("%s/%s" % [c, ev[i][1]])
			else: tarde = maxf(tarde, absf(float(hay[i][2]) - float(ev[i][0])))
	_ok(mal.is_empty(), "todos los eventos salen, y en orden %s" % [mal])
	_ok(tarde < 0.05, "a lo más %.3f s después de su momento (un cuadro)" % tarde)
	# los pies plantados
	for c in [&"idle", &"vigilancia", &"provoca", &"enojo", &"afecto", &"miel"]:
		zar.anima(c, 0.0)
		await _pasa(0.6)
		var de: Vector3 = zar.hueso("Pie_R")
		var corre := 0.0
		for k in 30:
			await get_tree().process_frame
			corre = maxf(corre, zar.hueso("Pie_R").distance_to(de))
		_ok(corre < 0.03, "en %s el pie se corre a lo más %.3f" % [c, corre])
	# los ataques: lo llevan hasta el enemigo y le avisan al juego
	zar.vuelve = true
	var pegas := []
	zar.pega.connect(func(h: StringName, p: Vector3, q: Variant, n: int) -> void: pegas.append([h, p, q, n, 9.0 if q == null else ((p - zar.punto(q)) * Vector3(1, 0, 1)).length(), zar._t]))
	for q in [[&"zarpazos", 3, 2.3], [&"salto_zarpa", 6, 4.8], [&"molinete", 3, 1.9], [&"excavada", 1, 6.0], [&"furia", 11, 5.0]]:
		_listo_para(q[2])
		if q[0] == &"furia": zar.poner_furia(1.0)
		zar.anima(q[0], 0.05)
		pegas.clear()
		var garra := 9.0
		var alto := 0.0
		var t := 0.0
		var donde := Vector3.ZERO
		while t < float(CL[q[0]].dura) + 0.3:
			await get_tree().process_frame
			t += get_process_delta_time()
			for h in ["Garras_R", "Garras_L"]:
				if rivales[0].v.length() < 1.0 and not rivales[0].volando: garra = minf(garra, ((zar.hueso(h, Vector3(0, 0, 0.12)) - rivales[0].n.global_position) * Vector3(1, 0, 1)).length())
			if t < float(Zarpamiel.SIGUE[q[0]]) + 0.75: donde = zar.global_position
			alto = maxf(alto, absf(zar.global_position.y - _piso(zar.global_position).y))
		var cerca := 0.0
		for p in pegas: cerca = maxf(cerca, p[4])
		_ok(pegas.size() == q[1] and (cerca < 0.6 or q[0] == &"molinete"), "%s avisa %d veces%s" % [q[0], pegas.size(), "" if q[0] == &"molinete" else ", a lo más a %.2f del enemigo" % cerca])
		_ok(garra < 0.42, "   las garras le llegan (a %.2f de su centro)" % garra)
		_ok(alto < 0.05 and (zar.global_position - donde).length() < (0.05 if q[0] != &"excavada" and q[0] != &"salto_zarpa" else 2.2), "   y queda parado en el suelo, sin irse detrás del que salió volando (%.2f)" % (zar.global_position - donde).length())
	_ok(zar.furia < 0.05, "la furia gasta la franja")
	# la rabia
	_listo_para(3.0)
	zar.enemigo = null
	var llenas := [0]
	zar.furia_llena.connect(func() -> void: llenas[0] += 1)
	zar.poner_furia(0.0)
	var golpes := 0
	while not zar.furia_lista() and golpes < 20:
		zar.anima(&"recibir_golpe", 0.04)
		await _pasa(0.75)
		golpes += 1
	_ok(golpes == 5 and llenas[0] == 1, "se llena con %d golpes y avisa una sola vez" % golpes)
	await _pasa(1.5)
	_ok(zar._v.hierve > 0.95 and zar._luz.visible, "llena, hierve y alumbra")
	zar.anima(&"ko", 0.05)
	await _pasa(1.2)
	_ok(zar.furia == 0.0, "si cae, la pierde")
	# si lo cortan
	_listo_para(4.0)
	zar.anima(&"salto_zarpa", 0.05)
	await _pasa(0.95)
	pegas.clear()
	zar.anima(&"recibir_golpe", 0.05)
	await _pasa(1.4)
	_ok(pegas.is_empty(), "si le pegan mientras muele, los golpes que faltaban no llegan")
	_listo_para(4.0)
	zar.anima(&"excavada", 0.05)
	await _pasa(0.9)
	_ok(not zar._modelo.visible, "bajo tierra no se ve")
	zar.anima(&"recibir_golpe", 0.05)
	await _pasa(0.2)
	_ok(zar._modelo.visible, "y si lo sacan, vuelve a verse")
	# mirar: no se acumula ni le mueve los pies
	await _pasa(1.0)
	zar.vuelve = false
	zar.anima(&"idle", 0.0)
	zar.mira_a = actor
	zar.enemigo = rivales[0].n
	actor.colocar(_piso(zar.global_position + zar.global_basis * Vector3(2.0, 0, 1.5)))
	await _pasa(1.2)
	var g1: Quaternion = zar.esqueleto.get_bone_pose_rotation(zar._h["Cabeza"])
	var pie: Vector3 = zar.hueso("Mano_R")
	await _pasa(2.0)
	var g2: Quaternion = zar.esqueleto.get_bone_pose_rotation(zar._h["Cabeza"])
	_ok(g1.angle_to(g2) < 0.35 and zar.hueso("Mano_R").distance_to(pie) < 0.03, "mira a su dueño y al enemigo sin torcerse (%.2f) ni mover las manos" % g1.angle_to(g2))
	# sin enemigo, y con el enemigo que desaparece a mitad del ataque
	zar.vuelve = true
	for c in Zarpamiel.ATAQUES:
		zar.enemigo = null
		zar.anima(&"idle", 0.0)
		zar.anima(c, 0.0)
		await _pasa(float(CL[c].dura) * 0.8)
		var fantasma := Node3D.new()
		arena.add_child(fantasma)
		fantasma.global_position = _piso(centro + Vector3(2, 0, 0))
		zar.global_position = _piso(centro)
		zar.anima(&"idle", 0.0)
		zar.enemigo = fantasma
		zar.anima(c, 0.0)
		await _pasa(0.35 if c != &"furia" else 1.6)
		fantasma.free()
		await _pasa(float(CL[c].dura))
		zar.enemigo = null
	_ok(zar.global_position.distance_to(centro) < 9.0, "sin enemigo, o si desaparece, los ataques siguen sin errores")
	# todo se limpia solo, en las cuatro calidades
	zar.se_enfurece = false                                  # tantos golpes juntos lo dejan hirviendo, y eso no se apaga
	zar.poner_furia(0.0)
	for n in 4:
		zar.poner_calidad(n)
		await _pasa(0.2)
		var van := 0
		var junto := 0
		for c in CL:
			for e in CL[c].get("efectos", []):
				zar.fx.efecto(e[1])
				van += 1
			await get_tree().process_frame
			junto = maxi(junto, zar.fx.cuantos())
		await _pasa(6.5)
		_ok(junto <= 26 and zar.fx.cuantos() == 0 and zar.fx.get_child_count() == 0, "calidad %d: %d efectos seguidos, a lo más %d a la vez, y se borran solos" % [n, van, junto])
	zar.poner_calidad(0)
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_ok(sueltos < 3, "no quedan nodos perdidos (%d)" % sueltos)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Un ratón delante, a esa distancia.
func _listo_para(lejos: float) -> void:
	zar.anima(&"idle", 0.0)
	zar.fx.limpia()
	zar.poner_furia(0.0)
	zar.global_position = _piso(centro + Vector3(-2, 0, 0))
	mira = deg_to_rad(90)
	quieto_mira = true
	zar.rotation.y = mira
	rivales[0].guarda(false)
	rivales[0].pon(centro + Vector3(-2 + lejos, 0, 0), -PI * 0.5)
	_limpio(rivales[0])
	zar.enemigo = rivales[0].n
