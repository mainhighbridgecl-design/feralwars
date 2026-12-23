extends "res://pruebas/bastionte.gd"
## Astarco, el ciervo arquero, y Saeta, su garza, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/astarco.tscn y darle F6.
##   1 flecha (el ataque básico: mantener apretado para repetirlo) · 2 abanico · 3 lluvia · 4 brinco · 5 marca · 6 primavera (con los 8 copihues) · 7 estornudo · 8 golpe · 9 desmayo (otra vez: se levanta)
##   X siguiente animación · G le abre todos los copihues · V cámara del jugador · C calidad · WASD mueve al gato: Astarco lo sigue
##
## Sin mirar: graba_godot.py corre pruebas/astarco.tscn PRUEBA=1
## Láminas: graba_godot.py fotos pruebas/astarco.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno (o ataques)   (las junta herramientas/astarco_lamina.py)
## Video: graba_godot.py video pruebas/astarco.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const Astarco := preload("res://juego3d/mascotas/astarco/astarco.gd")
const GOLPES: Array[StringName] = [&"flecha", &"abanico", &"lluvia", &"brinco", &"marca", &"primavera", &"estornudo", &"recibir_golpe", &"ko"]
const TALLA := 0.92

var ast: Node3D = null                                      # el mismo que mascota, con su nombre


func _id() -> String:
	return "astarco"


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Astarco.new()
	m.calidad = calidad
	arena.add_child(m)
	m.scale = Vector3.ONE * TALLA
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	ast = m
	m.pega.connect(_pega)
	return m


func _paso(_clip_: StringName, que: StringName) -> void:
	match que:
		&"caida": cam.sacudir(0.05, 0.3)
		&"estornudo": cam.sacudir(0.05, 0.25)
		&"sale_primavera": cam.sacudir(0.12, 0.5)


# ------------------------------------------------------------------ lo que haría el juego cuando llega una flecha: acá solo mueve a los de utilería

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
		&"lluvia":
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and d.length() < 0.75: _encogido(q, d.normalized(), 0.5)
		&"marca":
			if r != null: _encogido(r, f, 0.5)
		&"primavera":
			cam.sacudir(0.05 if parte < 90 else 0.16, 0.5)
			for q in rivales:
				var d := (q.n.global_position - donde) * Vector3(1, 0, 1)
				if q.n.visible and not q.volando and d.length() < (0.8 if parte < 90 else 2.8):
					q.vuela(f * 1.0 + d.normalized() * 0.7, 5.5 + randf() * 2.0, 5.6 + randf() * 1.6)
					_pinta(q, "flash_blanco", 1.0, 0.0, 0.4)


## Camina a 0,80 bloques por segundo, corre a 2,4 y galopa a 4,6. Mientras ataca se mueve solo.
func _llevar(dt: float) -> void:
	if ast.clip() in Astarco.ATAQUES:
		_vel = Vector3.ZERO
		if not quieto_mira: mira = ast.rotation.y
		return
	if sigue:
		var g: float = actor._angulo
		var meta := actor.global_position + Vector3(cos(g), 0, -sin(g)) * -1.50 + Vector3(sin(g), 0, cos(g)) * 0.35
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
	if sigue and mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint", &"vigilancia", &"olfatear", &"curiosidad", &"estornudo"]:
		if r > 0.4 or mascota.clip() in [&"caminar", &"correr", &"sprint"]: mascota.anima(&"idle" if r < 0.4 else (&"caminar" if r < 1.3 else (&"correr" if r < 3.5 else &"sprint")), 0.2)
		mascota.anim.speed_scale = clampf(r / {&"caminar": 0.80, &"correr": 2.4, &"sprint": 4.6}.get(mascota.clip(), 1.0), 0.8, 1.6) if r > 0.4 else 1.0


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
		_mirar(mascota.global_position + Vector3(0, 0.8, 0), ang, alt, dist)
	letrero.text = "Astarco · %s · copihues %d de 8 · calidad %d\n1 flecha (mantener)  2 abanico  3 lluvia  4 brinco  5 marca  6 primavera%s  7 estornudo  8 golpe  9 desmayo\nX animación   G abre los copihues   V cámara del jugador   C calidad   WASD mueve al gato" % [
			ast.clip(), ast.flores, calidad, "" if ast.primavera_lista() else " (faltan flores)"]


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
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < GOLPES.size():
			if k == 0 or (GOLPES[k] == &"primavera" and not ast.primavera_lista()):
				return
			sigue = false
			ast.anim.speed_scale = 1.0
			ast.enemigo = _cercano()
			ast.anima(&"levantarse" if GOLPES[k] == &"ko" and ast.clip() == &"ko" else GOLPES[k])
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
				ast.poner_flores(8)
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
	ast.anim.speed_scale = 1.0
	ast._clip = &""
	ast.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	ast.rotation.y = mira
	ast._mirada = Vector2.ZERO
	ast._ella = Vector2.ZERO
	ast._ella_meta = Vector2.ZERO
	ast._apunte = Vector2.ZERO
	_con_flores(0)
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


## Los copihues ya abiertos, sin la animación de abrirse ni su sonido.
func _con_flores(n: int) -> void:
	var a: bool = ast.con_efectos
	var s: bool = ast.con_sonido
	ast.con_efectos = false
	ast.con_sonido = false
	ast.flores = n
	ast.con_efectos = a
	ast.con_sonido = s
	for k in 8:
		ast._flor[k] = 1.0 if k < n else 0.0
		ast._flor_v[k] = 0.0
		ast._punta[k] = Vector3.INF


func _h(n: String, mas := Vector3.ZERO) -> Vector3:
	return ast.hueso(n, mas)


## Él y un rival adelante, para las fotos.
func _duelo() -> void:
	_poner([-1.6, 0, 90], [-3.4, -1.5, 90], [[2.4, 0, -90]])
	_con_flores(3)
	ast.enemigo = rivales[0].n
	ast.mira_a = actor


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
		if q[0] == "primavera": _con_flores(8)
		ast.anima(StringName(q[0]), 0.0)
		var t := 0.0
		for s in q[1].split("+", false):
			await _pasa(float(s) - t)
			t = float(s)
			cam.fov = 46
			_mirar(centro + Vector3(float(q[6]) if q.size() > 6 else 0.0, float(q[7]) if q.size() > 7 else 0.85, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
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


func _lamina_diseno(d: String) -> void:
	var f := centro + Vector3(0.05, 0, 0)
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_flores(5)
	await _foto(d + "/ahora", f, 130, 6, 3.9, 0.86, 40, 1.15)
	await _foto(d + "/cara", f + Vector3(0.35, 0, 0), 90, 4, 3.1, 0.90, 40, 1.0)
	await _foto(d + "/lado", f, 178, 5, 3.9, 0.80, 40, 0.2)
	await _foto(d + "/atras", f + Vector3(-0.10, 0, 0), 222, 16, 3.9, 0.78, 40, 0.2)
	_poner([0.30, 1.35, 80], [0, 0, 84], [])
	_con_flores(5)
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.60), 78, 8, 5.2, 0.92, 40, 1.15)
	# los copihues que se abren
	for q in [["flores_1", 0], ["flores_2", 3], ["flores_3", 6], ["flores_4", 8]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_flores(q[1])
		await _foto("%s/%s" % [d, q[0]], f + Vector3(0.22, 0, 0), 112, 6, 2.5, 1.18, 40, 1.15)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_flores(5)
	await _pasa(0.30)
	await _foto(d + "/rostro", _h("Cabeza", Vector3(0, 0.03, 0.16)), 122, 3, 1.45, 0.0, 40, 0.42)
	await _foto(d + "/saeta", _h("G_Cabeza") + Vector3(0.02, -0.06, 0), 124, 5, 0.95, 0.0, 40, 0.1)
	await _foto(d + "/copihue", _h("Flor_R_1") + Vector3(0, -0.04, 0), 150, -4, 0.62, 0.0, 40, 0.1)
	await _foto(d + "/pechera", _h("Pechera") + Vector3(0.0, -0.10, 0), 118, 6, 1.25, 0.0, 40, 0.1)
	await _foto(d + "/brazal", _h("Cana_R") + Vector3(0.0, 0.0, 0), 158, 10, 0.95, 0.0, 40, 0.1)
	await _foto(d + "/pintas", _h("Cadera") + Vector3(0, 0.10, 0.10), 206, 28, 1.35, 0.0, 40, 0.1)
	# cómo dispara
	for q in [["tira_1", 0.09, 128, 9, 2.35, 1.16], ["tira_2", 0.36, 128, 9, 2.35, 1.10], ["tira_3", 0.36, 98, 5, 2.9, 1.02]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_flores(5)
		ast.enemigo = _piso(centro + Vector3(7, 0, 0)) + Vector3.UP * 0.9
		ast.anima(&"flecha", 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(0.28, 0, 0), q[2], q[3], q[4], q[5], 40, q[1])
	# lo que siente
	for q in [[&"victoria", 1.10, 112, 3, 4.4, 1.12], [&"reverencia", 1.10, 128, 7, 3.4, 0.66], [&"miedo", 0.60, 112, 5, 3.3, 0.92], [&"estornudo", 1.22, 126, 4, 3.4, 0.98], [&"enojo", 1.05, 122, 6, 3.3, 0.78], [&"afecto", 1.10, 118, 5, 3.2, 0.86], [&"tristeza", 1.35, 124, 7, 3.2, 0.70], [&"alegria", 0.92, 118, 5, 3.4, 0.92],
			[&"dormir", 1.5, 132, 12, 3.0, 0.54], [&"ko", 1.75, 120, 14, 3.4, 0.42], [&"recuperar_aturdimiento", 0.24, 120, 5, 3.1, 0.98], [&"curiosidad", 0.80, 116, 4, 3.2, 0.92]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_flores(8 if q[0] in [&"victoria", &"estornudo"] else 4)
		ast.anima(q[0], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(0.12, 0, 0), q[2], q[3], q[4], q[5], 40, q[1])
	# el equipo: los cinco
	_poner([0.35, 1.55, 78], [-1.95, 0.10, 90], [])
	_con_flores(6)
	var l := []
	for q in [["bastionte", -0.55, -2.70, 104, 0.95], ["cromante", 0.95, -1.15, 96, 0.82], ["lumisan", -1.15, 3.15, 68, 0.92], ["zarpamiel", 1.15, 0.30, 88, 0.90]]:
		var m: Node3D = load("res://juego3d/mascotas/%s/%s.gd" % [q[0], q[0]]).new()
		arena.add_child(m)
		m.scale = Vector3.ONE * float(q[4])
		m.global_position = _piso(centro + Vector3(q[1], 0, q[2]))
		m.rotation.y = deg_to_rad(q[3])
		if "se_entretiene" in m: m.se_entretiene = false
		l.append(m)
	await _foto(d + "/equipo", centro + Vector3(0, 0, 0.15), 89, 7, 7.4, 1.02, 40, 0.8)
	for m in l: m.queue_free()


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
	for q in ["paseo", "arco", "basico", "abanico", "lluvia", "brinco", "marca", "primavera", "estornudo", "desmayo", "siente", "equipo"]:
		if solo_ == "" or solo_.split("+").has(q):
			await call("_toma_" + q)


func _toma_paseo() -> void:
	_poner([-6.3, 1.5, 90], [-6.6, 0, 90], [], true)
	_con_flores(3)
	quieto_mira = false
	ast.mira_a = null
	ast.anima(&"correr", 0.0)
	_dice("Astarco, el ciervo arquero,\ny Saeta, la garza que vive en sus astas")
	await _rodar(3.6, func(t: float) -> void:
		_andar(Vector3(1, 0, 0))
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.15, 0)).lerp(ast.global_position, 0.66)
		_camara(medio, t, [[0.0, 50, 7, 4.9, 0.86, 45], [3.6, 80, 6, 3.7, 0.92, 45]]))


func _toma_arco() -> void:
	_poner([-1.2, 0, 90], [-30, 0, 90], [[4.6, 0, -90]])
	_con_flores(3)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Las astas son el arco.\nLas flechas, las plumas de ella")
	var cosas := _una_vez([[0.55, func() -> void:
		ast.anima(&"flecha", 0.15)
		ast.anim.speed_scale = 0.24], [2.36, func() -> void: ast.anim.speed_scale = 1.0]])
	await _rodar(3.5, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.72, 0, 0), t, [[0.0, 128, 7, 3.1, 0.98, 43], [1.0, 134, 7, 2.55, 0.98, 42], [2.25, 142, 6, 2.40, 0.96, 42], [2.7, 150, 8, 3.6, 0.92, 45], [3.5, 150, 8, 3.9, 0.90, 45]]))


## El ataque básico: una tras otra, sin espera. Cada una que acierta le abre un copihue.
func _toma_basico() -> void:
	_poner([-2.3, 0, 90], [-30, 0, 88], [[2.3, 0, -90]])
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Flecha\nSu ataque básico: sin espera, una tras otra")
	var cosas := _una_vez([[2.35, func() -> void: _dice("Cada ataque que acierta\nle abre un copihue en las astas")]])
	await _rodar(5.0, func(t: float) -> void:
		cosas.call(t)
		if t > 0.35 and t < 4.4: ast.basico()
		if fmod(t, 0.7) > 0.5 and rivales[0].meta == Vector3.INF: rivales[0].va(_piso(centro + Vector3(0.9, 0, 0)), 0.8)
		_camara((centro + Vector3(-0.30, 0, 0)).lerp(centro + Vector3(-1.95, 0, 0), smoothstep(2.1, 3.1, t)), t, [[0.0, 172, 8, 5.0, 0.72, 46], [2.0, 168, 8, 4.9, 0.72, 46], [3.1, 122, 5, 2.8, 0.98, 43], [5.0, 116, 5, 2.6, 1.02, 43]]))


func _toma_abanico() -> void:
	_poner([-2.4, 0, 90], [-30, 0, 88], [[2.4, 0, -90], [2.1, -1.35, -78], [2.1, 1.35, -102]])
	_con_flores(3)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	ast.otros = [rivales[2].n, rivales[1].n]
	_dice("Abanico\nTres plumas en la misma cuerda")
	var cosas := _una_vez([[0.25, func() -> void: ast.anima(&"abanico", 0.12)]])
	await _rodar(2.9, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-1.9, 0, 0)).lerp(centro + Vector3(-0.10, 0, 0), smoothstep(0.75, 1.10, t)), t, [[0.0, 128, 9, 3.0, 0.98, 45], [0.75, 134, 10, 3.0, 1.00, 45], [1.10, 200, 17, 5.7, 0.62, 48], [2.9, 196, 14, 5.5, 0.60, 48]]))
	ast.otros = []


func _toma_lluvia() -> void:
	_poner([-2.9, 0, 90], [-30, 0, 88], [[2.2, 0, -90], [1.3, 0.9, -110], [3.0, -0.8, -70], [1.5, -1.0, -60], [3.1, 0.8, -120]])
	_con_flores(4)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Lluvia de plumas\nUna sube... y caen muchas")
	var cosas := _una_vez([[0.20, func() -> void: ast.anima(&"lluvia", 0.12)], [1.25, func() -> void:
		for r in rivales: r.clip("Sorpresa", 0.1, 1.0)], [2.95, func() -> void:
			for k in rivales.size(): rivales[k].va(_piso(centro + Vector3(5.5 + 0.7 * k, 0, [0.0, 2.6, -2.4, -3.4, 3.2][k])), 4.6)]])
	await _rodar(3.9, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(1.12, 1.65, t)
		_camara((centro + Vector3(-2.5, 0, 0)).lerp(centro + Vector3(1.75, 0, 0), u), t, [[0.0, 136, 7, 3.7, 1.05, 46], [1.10, 142, 3, 3.9, 1.30, 47], [1.65, 150, 17, 5.6, 0.75, 48], [3.9, 160, 15, 5.0, 0.60, 48]]))


func _toma_brinco() -> void:
	_poner([0.9, 0, 90], [-30, 0, 88], [[3.9, 0, -90]])
	_con_flores(5)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Brinco\nSi se le acercan, salta hacia atrás y dispara en el aire")
	rivales[0].va(_piso(centro + Vector3(1.9, 0, 0)), 3.0)
	var cosas := _una_vez([[0.62, func() -> void: rivales[0].clip("Punalada", 0.05, 1.3)], [0.72, func() -> void: ast.anima(&"brinco", 0.08)]])
	await _rodar(3.0, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(1.2, 0, 0)).lerp(centro + Vector3(-0.25, 0, 0), smoothstep(0.75, 1.5, t)), t, [[0.0, 156, 8, 3.7, 0.78, 46], [0.75, 158, 8, 3.8, 0.85, 46], [1.35, 164, 7, 5.0, 1.10, 48], [3.0, 158, 8, 4.7, 0.85, 47]]))


func _toma_marca() -> void:
	_poner([-2.2, 0, 90], [-30, 0, 88], [[2.4, 0, -90]])
	_con_flores(6)
	ast.mira_a = null
	ast.enemigo = rivales[0].n
	_dice("Marca\nSaeta va y elige a uno...")
	var cosas := _una_vez([[0.20, func() -> void: ast.anima(&"marca", 0.12)], [2.10, func() -> void:
		_dice("...y las flechas doblan en el aire para darle")
		rivales[0].va(_piso(centro + Vector3(2.2, 0, 3.2)), 2.7)], [2.25, func() -> void: ast.anima(&"flecha", 0.1)], [3.25, func() -> void:
			rivales[0].va(_piso(centro + Vector3(3.0, 0, -1.2)), 2.9)
			ast.anima(&"flecha", 0.1)]])
	await _rodar(4.9, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(-1.2, 0, 0)).lerp(centro + Vector3(0.6, 0, 0.2), smoothstep(0.35, 0.95, t)), t, [[0.0, 146, 7, 4.2, 1.00, 46], [0.95, 154, 8, 4.7, 0.95, 46], [2.0, 168, 11, 5.4, 0.85, 47], [4.9, 196, 16, 5.6, 0.75, 47]]))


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
	_poner([-3.0, 0, 90], [-30, 1.9, 92], [])
	_con_flores(7)
	ast.mira_a = null
	var j := _jefe(centro + Vector3(4.6, 0, 0), deg_to_rad(-90))
	var ap: AnimationPlayer = j[1]
	var pecho := Node3D.new()
	arena.add_child(pecho)
	pecho.global_position = _piso(centro + Vector3(2.9, 0, 0)) + Vector3.UP * 0.35
	ast.enemigo = pecho
	ap.play("Rugido", 0.0, 1.25)
	ap.seek(0.30, true)
	_dice("Con los ocho copihues abiertos...")
	var cosas := _una_vez([[0.30, _suena_jefe.bind("jefe_rugido", -5.0, 0.92)], [0.95, func() -> void: ast.florece()], [2.05, func() -> void:
		_dice("Primavera\nToda la fuerza de sus flores en una sola flecha")
		ast.anima(&"primavera", 0.14)], [2.20, func() -> void: ap.play("Guardia", 0.3)], [4.36, func() -> void:
		_suena_jefe("jefe_rugido", -8.0, 1.12)
		ap.play("Embestida_frena", 0.08, 0.9)
		var tw := create_tween()
		tw.tween_property(j[0], "global_position", _piso(centro + Vector3(7.6, 0, 0)), 0.85).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)], [5.5, func() -> void: ap.play("Guardia", 0.3)]])
	await _rodar(6.6, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(4.02, 4.36, t)
		_camara((centro + Vector3(-2.65, 0, 0)).lerp(centro + Vector3(1.75, 0, 0), u), t, [[0.0, 234, 9, 6.2, 1.25, 52], [0.75, 230, 8, 5.8, 1.22, 52], [1.6, 150, 5, 3.1, 1.02, 46], [2.6, 140, 6, 3.2, 0.96, 46], [3.9, 124, 5, 2.9, 0.98, 45], [4.05, 130, 6, 3.4, 0.98, 46], [4.42, 184, 13, 8.8, 1.00, 50], [5.2, 180, 16, 8.4, 0.85, 50], [6.6, 172, 14, 7.6, 0.75, 49]]))
	(j[0] as Node3D).queue_free()
	pecho.queue_free()


func _toma_estornudo() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	_con_flores(8)
	ast._v.flor_luz = 0.6
	ast.mira_a = null
	_dice("Lo malo: es alérgico a sus propias flores")
	var cosas := _una_vez([[0.05, func() -> void: ast.anima(&"estornudo", 0.1)]])
	await _rodar(3.2, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.30, 0, 0.05), t, [[0.0, 118, 4, 3.0, 0.96, 43], [1.2, 122, 3, 3.0, 1.00, 43], [1.5, 126, 5, 3.8, 1.02, 45], [3.2, 128, 7, 3.7, 0.80, 45]]))


func _toma_desmayo() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [[1.5, 0.2, -95]])
	_con_flores(4)
	ast.mira_a = null
	_dice("Si cae, se desmaya con estilo...")
	var cosas := _una_vez([[0.15, func() -> void: rivales[0].clip("Punalada", 0.05, 1.4)], [0.42, func() -> void:
		ast.golpe_en(ast.global_transform * Vector3(0, 0.66, 0.5))
		ast.anima(&"ko", 0.06)], [1.0, func() -> void: rivales[0].va(_piso(centro + Vector3(6.0, 0, 3.0)), 4.0)], [1.75, func() -> void: _dice("...y ella lo abanica")]])
	await _rodar(3.6, func(t: float) -> void:
		cosas.call(t)
		_camara((centro + Vector3(0.05, 0, 0.05)).lerp(centro + Vector3(0.05, 0, -0.26), smoothstep(0.9, 1.7, t)), t, [[0.0, 126, 7, 3.9, 0.90, 45], [1.2, 122, 10, 3.6, 0.62, 45], [1.9, 118, 13, 2.95, 0.46, 43], [3.6, 112, 13, 2.85, 0.46, 43]]))


func _toma_siente() -> void:
	ast.mira_a = null
	for q in [["reverencia", 2.1, 126, 6, 3.2, 0.72, "Saluda como corresponde,", 4], ["afecto", 1.9, 116, 5, 2.9, 0.90, "es cariñoso con los suyos,", 5], ["dormir", 2.0, 130, 12, 2.7, 0.50, "y duermen juntos", 3]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		_con_flores(q[7])
		_dice(q[6])
		ast.anima(StringName(q[0]), 0.0)
		if q[0] == "dormir": ast.anim.seek(0.6, true)
		await _rodar(q[1], func(t: float) -> void:
			_camara(centro + Vector3(0.1, 0, 0), t, [[0.0, q[2], q[3], q[4], q[5], 42], [q[1], q[2] + 10, q[3], q[4] - 0.2, q[5], 42]]))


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
	_poner([0.60, 1.95, 80], [-0.75, 0.10, 90], [])
	_con_flores(8)
	ast.mira_a = null
	var c := _companeros([["bastionte", -0.35, -2.45, 102, 0.95], ["cromante", 1.15, -0.95, 96, 0.82], ["lumisan", -0.85, 3.80, 66, 0.92], ["zarpamiel", 1.45, 0.70, 86, 0.90]])
	_dice("El equipo completo:\nsanador, arquero, luchador, mago y tanque")
	var cosas := _una_vez([[0.30, func() -> void: c.bastionte.anima(&"victoria", 0.15)], [0.50, func() -> void: c.cromante.anima(&"victoria", 0.15)], [0.70, func() -> void: c.zarpamiel.anima(&"victoria", 0.15)], [0.90, func() -> void: ast.anima(&"victoria", 0.15)], [1.1, func() -> void: c.lumisan.anima(&"alegria", 0.2)]])
	await _rodar(4.4, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0, 0, 0.45), t, [[0.0, 95, 8, 6.3, 0.90, 44], [4.4, 87, 7, 6.8, 0.96, 44]]))
	for m in c.values(): m.queue_free()


# ------------------------------------------------------------------ la lámina de los ataques

func _lamina_ataques(d: String) -> void:
	var uno := [[2.2, 0, -90]]
	var tres := [[2.4, 0, -90], [2.1, -1.35, -78], [2.1, 1.35, -102]]
	var grupo := [[2.2, 0, -90], [1.3, 0.9, -110], [3.0, -0.8, -70], [1.5, -1.0, -60], [3.1, 0.8, -120]]
	for q in [["flecha_1", &"flecha", 0.33, [-2.2, 0, 90], uno, 3, -1.75, 138, 8, 2.9, 1.02, 44], ["flecha_2", &"flecha", 0.52, [-2.2, 0, 90], uno, 3, -0.05, 158, 9, 4.9, 0.80, 46], ["flecha_3", &"flecha", 0.66, [-2.2, 0, 90], uno, 3, 1.80, 158, 8, 3.2, 0.62, 44],
			["abanico_1", &"abanico", 0.70, [-2.4, 0, 90], tres, 4, -1.95, 132, 10, 2.9, 1.04, 45], ["abanico_2", &"abanico", 0.90, [-2.4, 0, 90], tres, 4, 0.35, 206, 17, 5.6, 0.62, 48],
			["lluvia_1", &"lluvia", 0.88, [-2.9, 0, 90], grupo, 4, -2.5, 142, 3, 3.9, 1.28, 47], ["lluvia_2", &"lluvia", 1.86, [-2.9, 0, 90], grupo, 4, 1.75, 152, 17, 5.3, 0.72, 48],
			["brinco_1", &"brinco", 0.47, [0.6, 0, 90], [[1.9, 0, -90]], 5, 0.35, 160, 8, 4.4, 1.05, 47], ["brinco_2", &"brinco", 0.68, [0.6, 0, 90], [[1.9, 0, -90]], 5, 0.05, 162, 7, 4.9, 1.05, 47],
			["marca_1", &"marca", 0.86, [-2.2, 0, 90], uno, 5, 1.45, 156, 8, 3.3, 0.95, 46], ["marca_2", &"marca", 1.30, [-2.2, 0, 90], uno, 5, 0.75, 158, 8, 4.4, 1.00, 46],
			["estornudo", &"estornudo", 1.43, [0, 0, 90], [], 8, 0.25, 124, 5, 3.6, 1.10, 45], ["llenas", &"idle", 0.9, [0, 0, 90], [], 8, 0.15, 116, 5, 2.5, 1.18, 43]]:
		_poner(q[3], [-30, 0, 90], q[4])
		seed(21)
		_con_flores(q[5])
		for r in rivales: r.ap.seek(0.4, true)
		ast.otros = []
		if not q[4].is_empty(): ast.enemigo = rivales[0].n
		if q[1] == &"abanico": ast.otros = [rivales[2].n, rivales[1].n]
		if q[1] != &"idle": ast.anima(q[1], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[7], q[8], q[9], q[10], q[11], q[2])
	ast.otros = []
	# la flecha que dobla: con la marca puesta
	_poner([-2.2, 0, 90], [-30, 0, 90], uno)
	seed(5)
	_con_flores(5)
	ast.enemigo = rivales[0].n
	ast.fx._huella()
	await _pasa(0.6)
	ast.anima(&"flecha", 0.0)
	await _foto(d + "/marca_3", centro + Vector3(0.30, 0, 0), 192, 22, 5.0, 0.70, 46, 0.56)
	# la primavera, contra un jefe
	for q in [["primavera_1", 1.30, -2.75, 132, 7, 2.9, 1.08, 45], ["primavera_2", 2.14, 0.2, 172, 10, 6.6, 1.05, 50], ["primavera_3", 2.62, 1.9, 180, 14, 8.3, 0.95, 50], ["primavera_4", 3.10, 2.2, 160, 17, 6.6, 0.75, 49]]:
		_poner([-3.0, 0, 90], [-30, 0, 90], [])
		seed(21)
		_con_flores(8)
		var j := _jefe(centro + Vector3(4.6 if q[1] < 2.3 else 6.6, 0, 0), deg_to_rad(-90))
		(j[1] as AnimationPlayer).play("Guardia" if q[1] < 2.3 else "Embestida_frena", 0.0)
		(j[1] as AnimationPlayer).seek(0.0 if q[1] < 2.3 else 0.3, true)
		var pecho := Node3D.new()
		arena.add_child(pecho)
		pecho.global_position = _piso(centro + Vector3(2.9, 0, 0)) + Vector3.UP * 0.35
		ast.enemigo = pecho
		ast.anima(&"primavera", 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[2], 0, 0), q[3], q[4], q[5], q[6], q[7], q[1])
		(j[0] as Node3D).queue_free()
		pecho.queue_free()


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
	_ok(ast.anim.get_animation_list().size() == 31 and CL.size() == 31, "tiene sus 31 animaciones")
	var faltan := []
	for c in CL:
		for e in CL[c].get("sonidos", []):
			if ast._sonido(e[1]) == null: faltan.append(e[1])
		for e in CL[c].get("efectos", []):
			if not ast.fx.has_method("_" + str(e[1])): faltan.append(e[1])
		if absf(ast.anim.get_animation(c).length - float(CL[c].dura)) > 0.012: faltan.append("%s dura %.2f y no %.2f" % [c, ast.anim.get_animation(c).length, CL[c].dura])
	for q in [&"clava", &"clava_suelo", &"florece", &"se_llena", &"florota"]:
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
		ast.anima(c, 0.0)
		await _pasa(float(CL[c].dura) + 0.12)
		var ev: Array = CL[c].eventos
		var hay := salio.filter(func(q: Array) -> bool: return q[0] == c and q[1] != &"flores_llenas")
		for i in ev.size():
			if i >= hay.size() or hay[i][1] != ev[i][1]: mal.append("%s/%s" % [c, ev[i][1]])
			else: tarde = maxf(tarde, absf(float(hay[i][2]) - float(ev[i][0])))
	_ok(mal.is_empty(), "todos los eventos salen, y en orden %s" % [mal])
	_ok(tarde < 0.05, "a lo más %.3f s después de su momento (un cuadro)" % tarde)
	# los pies plantados
	for c in [&"idle", &"vigilancia", &"miedo", &"enojo", &"afecto", &"tristeza"]:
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
	var pegas := []
	ast.pega.connect(func(h: StringName, p: Vector3, q: Variant, n: int) -> void: pegas.append([h, p, q, n, ast._t]))
	for q in [[&"flecha", 1, 5.0], [&"abanico", 3, 4.5], [&"lluvia", 10, 5.0], [&"brinco", 1, 1.6], [&"marca", 1, 4.5], [&"primavera", 5, 6.0], [&"flecha", 1, 2.0], [&"flecha", 1, 8.0]]:
		_listo_para(q[2])
		if q[0] == &"primavera": _con_flores(8)
		ast.anima(q[0], 0.05)
		pegas.clear()
		var t := 0.0
		var error := 99.0
		var cuando: float = {&"flecha": 0.40, &"abanico": 0.71, &"brinco": 0.54, &"primavera": 1.99}.get(q[0], 0.0)
		var alto := 0.0
		while t < float(CL[q[0]].dura) + 0.5:
			await get_tree().process_frame
			t += get_process_delta_time()
			if cuando > 0.0 and ast._t <= cuando and ast.clip() == q[0]: error = rad_to_deg(ast.punteria().angle_to(ast.punto(ast.enemigo) - ast.hueso("Flecha")))
			alto = maxf(alto, absf(ast.global_position.y - _piso(ast.global_position).y))
		_ok(pegas.size() == q[1], "%s a %.0f bloques: llegan %d" % [q[0], q[2], pegas.size()])
		if cuando > 0.0: _ok(error < 6.0, "   apunta con %.1f grados de error" % error)
		if q[0] not in [&"lluvia", &"primavera", &"abanico"]:
			var a: Vector3 = pegas[0][1] - rivales[0].n.global_position
			_ok(Vector2(a.x, a.z).length() < 0.6, "   y le da (a %.2f de su centro)" % Vector2(a.x, a.z).length())
		if q[0] == &"brinco": _ok(absf(ast.global_position.x - centro.x + ast.retrocede) < 0.15 and alto < 0.05, "   retrocede %.2f bloques, sin despegarse del suelo" % (centro.x - ast.global_position.x))
	_ok(ast.flores == 1, "cada ataque que acierta abre un copihue (%d)" % ast.flores)
	# el básico: sin espera, y no se pisa solo
	_listo_para(4.0)
	pegas.clear()
	var si := 0
	for k in 150:
		if ast.basico(): si += 1
		await get_tree().process_frame
	await _pasa(0.8)
	_ok(si >= 7 and pegas.size() == si, "básico: pidiéndolo todo el rato tira %d en 5 segundos, y llegan %d" % [si, pegas.size()])
	ast.anima(&"ko", 0.05)
	await _pasa(0.5)
	_ok(not ast.basico() and ast.clip() == &"ko", "desmayado no tira")
	ast.anima(&"levantarse", 0.05)
	await _pasa(2.0)
	# los copihues
	_listo_para(4.0)
	var llenas := [0]
	ast.flores_llenas.connect(func() -> void: llenas[0] += 1)
	var tiros := 0
	while not ast.primavera_lista() and tiros < 20:
		if ast.basico(): tiros += 1
		await get_tree().process_frame
	_ok(tiros >= 8 and tiros <= 9 and llenas[0] == 1, "se llena con %d flechas y avisa una sola vez" % tiros)
	await _pasa(1.2)
	_ok(ast._v.savia_f > 0.3 and ast._flor.min() > 0.9, "llenos: los ocho abiertos y la savia encendida")
	ast.anima(&"primavera", 0.05)
	await _pasa(2.3)
	_ok(ast.flores == 0 and ast._flor.max() < 0.1, "la primavera los gasta")
	await _pasa(1.6)
	# la marca: Saeta va de verdad, y vuelve
	_listo_para(4.5)
	ast.anima(&"marca", 0.05)
	var junto := 9.0
	for k in 60:
		await get_tree().process_frame
		junto = minf(junto, ast.hueso("Garza").distance_to(ast.punto(ast.enemigo, 1.0)))
	_ok(junto < 0.75, "Saeta llega hasta el enemigo (a %.2f)" % junto)
	var casa: Vector3 = ast.esqueleto.get_bone_pose_position(ast._h["Garza"])
	_ok(casa.distance_to(ast.esqueleto.get_bone_rest(ast._h["Garza"]).origin) < 0.12, "y vuelve a las astas")
	_ok(ast.esta_marcado(ast.enemigo) and not ast.esta_marcado(actor), "queda marcado ese y no otro")
	await _pasa(5.0)
	_ok(not ast.esta_marcado(ast.enemigo), "y a los seis segundos se le pasa")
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
	await _pasa(1.15)
	ast.anima(&"recibir_golpe", 0.05)
	await _pasa(2.0)
	_ok(pegas.size() == 10, "si ya la soltó, llueve igual (%d)" % pegas.size())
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
	_ok(g1.angle_to(g2) < 0.35 and ast.hueso("Pata_R").distance_to(pie) < 0.03, "mira a su dueño y ella al enemigo, sin torcerse (%.2f) ni mover las patas" % g1.angle_to(g2))
	# sin enemigo, y con el enemigo que desaparece con la flecha en el aire
	ast.vuelve = true
	for c in Astarco.ATAQUES:
		ast.enemigo = null
		ast.anima(&"idle", 0.0)
		ast.anima(c, 0.0)
		await _pasa(float(CL[c].dura) * 0.9)
		var fantasma := Node3D.new()
		arena.add_child(fantasma)
		ast.global_position = _piso(centro)
		fantasma.global_position = _piso(centro + Vector3(7, 0, 0))
		ast.anima(&"idle", 0.0)
		ast.enemigo = fantasma
		ast.anima(c, 0.0)
		await _pasa(float(Astarco.SIGUE[c]) + 0.08)
		fantasma.free()
		await _pasa(float(CL[c].dura))
		ast.enemigo = null
	_ok(ast.global_position.distance_to(centro) < 9.0, "sin enemigo, o si desaparece, los ataques siguen sin errores")
	# todo se limpia solo, en las cuatro calidades
	ast.se_florece = false
	for n in 4:
		ast.poner_calidad(n)
		await _pasa(0.2)
		var van := 0
		for c in [&"flecha", &"abanico", &"lluvia", &"primavera", &"estornudo"]:
			_con_flores(8 if c == &"primavera" else 2)
			ast.enemigo = rivales[0].n
			ast.anima(c, 0.0)
			await _pasa(float(CL[c].dura) * 0.75)
			van = maxi(van, ast.fx.cuantos())
		_con_flores(0)
		ast.anima(&"idle", 0.0)
		await _pasa(4.6)
		_ok(van > 0 and ast.fx.cuantos() == 0 and ast.fx.get_child_count() == 0, "calidad %d: hasta %d efectos a la vez, y no queda ninguno" % [n, van])
	ast.poner_calidad(0)
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	_ok(sueltos < 3, "no quedan nodos perdidos (%d)" % sueltos)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)
