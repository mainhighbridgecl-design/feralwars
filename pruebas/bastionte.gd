extends "res://pruebas/lumisan.gd"
## Bastionte, el rinoceronte bastión, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/bastionte.tscn y darle F6.
##   1 barrido · 2 estocada · 3 embestida · 4 pisotón · 5 provocación · 6 escudo · 7 interceptar · 8 recibe un golpe · 9 desmayo y levantarse
##   X siguiente animación · G un golpe al escudo · B con o sin el vigía · V cámara del jugador · C calidad
##   WASD mueve al gato: Bastionte lo sigue · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/bastionte.tscn PRUEBA=1   (los 30 clips con sus eventos a tiempo, pies quietos, qué deja al terminar)
## Fotos: graba_godot.py fotos pruebas/bastionte.tscn 1280x720 MUNDO=1 FOTOS=/carpeta "TOMAS=escudo:0.9:60:20:5,idle:0.5:80:8:3"
## Lámina: graba_godot.py fotos pruebas/bastionte.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta   (las fotos; las junta herramientas/bastionte_lamina.py)
## Video: graba_godot.py video pruebas/bastionte.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const Bastionte := preload("res://juego3d/mascotas/bastionte/bastionte.gd")
const V3 := "res://arte3d/pruebas/bastionte/Bastionte_V3.glb"
const RATON := "res://arte3d/monstruos/raton_ladron/modelo.glb"
const TECLAS: Array[StringName] = [&"cuerno_barrido", &"cuerno_estocada", &"embestida", &"pisoton", &"provocacion", &"escudo", &"interceptar", &"recibir_golpe", &"ko"]


## Un Ratón ladrón de utilería: solo su modelo y sus animaciones, sin combate. La película lo mueve a mano.
class Rival:
	var n := Node3D.new()
	var ap: AnimationPlayer
	var v := Vector3.ZERO
	var meta := Vector3.INF
	var rapidez := 2.6
	var mira := 0.0
	var gira := Vector3.ZERO
	var volando := false
	var tumbado := 0.0
	var piso: Callable
	var _m: Node3D

	func _init(donde: Vector3, hacia: float, mundo: Node, suelo: Callable) -> void:
		piso = suelo
		mundo.add_child(n)
		_m = (load(RATON) as PackedScene).instantiate()
		n.add_child(_m)
		var mat := ShaderMaterial.new()
		mat.shader = load("res://juego3d/materiales/facetado.gdshader")
		for q in _m.find_children("*", "MeshInstance3D", true, false):
			q.material_override = mat
			q.visible = str(q.name) == "Piel" or str(q.name) == "PielEfectos"
		ap = _m.find_children("*", "AnimationPlayer", true, false)[0]
		pon(donde, hacia)

	func pon(donde: Vector3, hacia: float) -> void:
		n.global_position = piso.call(donde)
		mira = hacia
		n.rotation = Vector3(0, hacia, 0)
		_m.transform = Transform3D.IDENTITY
		v = Vector3.ZERO
		volando = false
		tumbado = 0.0
		meta = Vector3.INF
		clip("Vigilar", 0.0)
		ap.seek(randf() * 2.0)

	func clip(c: String, mezcla := 0.12, ritmo := 1.0) -> void:
		if ap.current_animation != c or not ap.is_playing() or not ap.get_animation(c).loop_mode:
			ap.play(c, mezcla, ritmo)

	func va(a: Vector3, r := 2.6) -> void:
		meta = a
		rapidez = r

	## Sale despedido: hacia dónde, con cuánta fuerza y cuánto sube.
	func vuela(hacia: Vector3, fuerza: float, sube: float) -> void:
		meta = Vector3.INF
		v = Vector3(hacia.x, 0, hacia.z).normalized() * fuerza + Vector3(0, sube, 0)
		volando = true
		gira = Vector3(-7.5, 0, 2.0) * clampf(fuerza / 5.0, 0.5, 1.4)
		clip("Impacto_fuerte", 0.05)

	## Un empujón sin caer.
	func empuja(hacia: Vector3, fuerza: float) -> void:
		meta = Vector3.INF
		v = Vector3(hacia.x, 0, hacia.z).normalized() * fuerza
		clip("Impacto", 0.04)

	func avanza(dt: float) -> void:
		var p := n.global_position
		if volando:
			v.y -= 13.0 * dt
			p += v * dt
			_m.rotation += gira * dt
			_m.position.y = lerpf(_m.position.y, 0.0, 1.0 - exp(-4.0 * dt))
			var s: float = piso.call(p).y
			if p.y <= s and v.y < 0.0:
				p.y = s
				volando = false
				v *= Vector3(0.45, 0, 0.45)
				tumbado = 1.6
				_m.rotation = Vector3(-PI * 0.5 * 0.92, 0, 0.0)
				_m.position = Vector3(0, 0.20, 0.30)
				clip("Aturdido", 0.1)
			n.global_position = p
			return
		if meta != Vector3.INF:
			var d := meta - p
			d.y = 0.0
			if d.length() > 0.08:
				p += d.normalized() * minf(rapidez * dt, d.length())
				mira = atan2(d.x, d.z)
				clip("Correr" if rapidez > 2.0 else "Caminar", 0.15, rapidez / 3.4)
			else:
				meta = Vector3.INF
				clip("Vigilar", 0.2)
		else:
			p += v * dt
			v = v.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * dt))
		if tumbado > 0.0:
			tumbado -= dt
			if tumbado <= 0.0:
				_m.transform = Transform3D.IDENTITY
				clip("Voltereta", 0.0)
		p.y = piso.call(p).y
		n.global_position = p
		n.rotation.y = lerp_angle(n.rotation.y, mira, 1.0 - exp(-10.0 * dt))

	func guarda(si: bool) -> void:
		n.visible = not si


var rivales: Array[Rival] = []
var _corre := 0.0


func _id() -> String:
	return "bastionte"


func _ready() -> void:
	seed(11)
	_luz()
	if OS.get_environment("MUNDO") != "":
		_mundo_real()
	else:
		_suelo()
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.fov = 50
	cam.make_current()
	add_child(capa)
	control.set_anchors_preset(Control.PRESET_FULL_RECT)
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(control)
	letrero.position = Vector2(24, 18)
	letrero.add_theme_font_size_override("font_size", 24)
	letrero.add_theme_constant_override("outline_size", 8)
	letrero.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	capa.add_child(letrero)
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.mundo = arena
	actor.colocar(_piso(centro + Vector3(-1.6, 0, 0)))
	mascota = _nueva_mascota(centro)
	mascota.mira_a = actor
	mascota.evento.connect(_paso)
	aliados.append(Aliado.new("gato_gato_rubio", "Luna", _piso(centro + Vector3(-3, 0, -2)), 0.9, arena, control))
	aliados[0].guarda(true)
	for k in 5:
		rivales.append(Rival.new(centro + Vector3(4.0 + k, 0, -3.0 + 1.6 * k), -PI * 0.5, arena, _piso))
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
		return
	if OS.get_environment("PELICULA") != "":
		await _pelicula()
		get_tree().quit()
		return
	if OS.get_environment("LAMINA") != "":
		await _lamina(OS.get_environment("LAMINA"))
		get_tree().quit()
		return
	if OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
		get_tree().quit()


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Bastionte.new()
	m.calidad = calidad
	arena.add_child(m)
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	return m


## Lo que haría el juego con cada evento: acá solo mueve a los de utilería y sacude la cámara.
func _paso(_clip_: StringName, que: StringName) -> void:
	var p := mascota.global_position
	var f := mascota.global_basis.z
	match que:
		&"impacto_pisoton":
			cam.sacudir(0.10, 0.45)
			for r in rivales:
				var d: Vector3 = r.n.global_position - p
				if r.n.visible and d.length() < 2.45:
					r.vuela(d, 3.4 + randf() * 1.2, 5.2 + randf())
		&"impacto_cuerno", &"impacto_embestida":
			var gr := que == &"impacto_embestida"
			cam.sacudir(0.09 if gr else 0.04, 0.35)
			for r in rivales:
				var d: Vector3 = r.n.global_position - p
				if r.n.visible and d.length() < (2.4 if gr else 1.9) and d.normalized().dot(f) > 0.25:
					r.vuela(d.normalized() + f * 1.4, 7.0 + randf() * 1.5 if gr else 3.6, 4.8 + randf() if gr else 3.2)
		&"caida":
			cam.sacudir(0.08, 0.4)
		&"impacto_salto":
			cam.sacudir(0.06, 0.3)


func _llevar(dt: float) -> void:
	if sigue:
		var g: float = actor._angulo
		var meta := actor.global_position + Vector3(cos(g), 0, -sin(g)) * -1.55 + Vector3(sin(g), 0, cos(g)) * 0.5
		var d := meta - mascota.global_position
		d.y = 0.0
		_vel = _vel.lerp((d * 3.0).limit_length(5.0), 1.0 - exp(-5.0 * dt))
		if _vel.length() < 0.25:
			_vel = Vector3.ZERO
	else:
		_vel = _vel.lerp(Vector3.ZERO, 1.0 - exp(-7.0 * dt))
	var p: Vector3 = mascota.global_position + _vel * dt
	p.y = lerpf(mascota.global_position.y, _piso(p).y, 1.0 - exp(-12.0 * dt))
	mascota.global_position = p
	var r := _vel.length()
	var hacia: float = atan2(_vel.x, _vel.z) if r > 0.7 else (mira if quieto_mira else float(actor._angulo))
	mascota.rotation.y = lerp_angle(mascota.rotation.y, hacia, 1.0 - exp(-7.0 * dt))
	if sigue and mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint", &"vigilancia", &"olfatear", &"curiosidad"]:
		mascota.anima(&"idle" if r < 0.4 else (&"caminar" if r < 1.3 else (&"correr" if r < 4.2 else &"sprint")), 0.2)
		mascota.anim.speed_scale = clampf(r / {&"caminar": 0.9, &"correr": 2.5, &"sprint": 4.4}.get(mascota.clip(), 1.0), 0.8, 1.5) if r > 0.4 else 1.0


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
	letrero.text = "Bastionte · %s · calidad %d\n1 barrido  2 estocada  3 embestida  4 pisotón  5 provocación  6 escudo (G le pega)  7 interceptar  8 golpe  9 desmayo\nX animación   B vigía   V cámara del jugador   C calidad   WASD mueve al gato" % [mascota.clip(), calidad]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < TECLAS.size():
			sigue = false
			mascota.anim.speed_scale = 1.0
			mascota.anima(&"levantarse" if TECLAS[k] == &"ko" and mascota.clip() == &"ko" else TECLAS[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Bastionte.Eventos.CLIPS.keys()
				_clip = (_clip + 1) % l.size()
				sigue = false
				mascota.anim.speed_scale = 1.0
				mascota.anima(l[_clip])
			KEY_G: mascota.escudo_golpe(mascota.global_transform * Vector3(0.25, 0.7, 1.3))
			KEY_B: mascota.con_vigia = not mascota.con_vigia
			KEY_V:
				del_jugador = not del_jugador
				_desde_el_jugador(del_jugador)
				sigue = true
			KEY_C:
				calidad = (calidad + 1) % 4
				mascota.poner_calidad(calidad)
			KEY_SPACE: actor.saltar()
			KEY_W, KEY_A, KEY_S, KEY_D: sigue = true
	else:
		super(ev)


# ------------------------------------------------------------------ comprobación

func _comprobar() -> void:
	print("Bastionte")
	sigue = false
	mascota.se_entretiene = false
	mascota.mira_a = null
	for r in rivales:
		r.guarda(true)
	var CL: Dictionary = Bastionte.Eventos.CLIPS
	var salio := []
	mascota.evento.connect(func(c: StringName, q: StringName) -> void: salio.append([c, q, mascota._t]))
	_ok(mascota.anim.get_animation_list().size() == 32 and CL.size() == 32, "tiene las 30 animaciones del V3 y las dos cornadas del ataque básico")
	var viejo: Node3D = (load(V3) as PackedScene).instantiate()
	arena.add_child(viejo)
	var va: AnimationPlayer = viejo.find_children("*", "AnimationPlayer", true, false)[0]
	var tarde := 0.0
	var mal := []
	for c in CL:
		if va.has_animation(c): _ok(is_equal_approx(snappedf(mascota.anim.get_animation(c).length, 0.01), snappedf(float(CL[c].dura), 0.01)) and absf(va.get_animation(c).length - float(CL[c].dura)) < 0.02, "%s dura %.2f s, como en el V3" % [c, CL[c].dura]) if absf(mascota.anim.get_animation(c).length - float(CL[c].dura)) > 0.01 else null
		salio.clear()
		mascota.vuelve = false
		mascota.anima(c, 0.0)
		await _pasa(float(CL[c].dura) + 0.12)
		var ev: Array = CL[c].eventos
		for i in ev.size():
			if i >= salio.size() or salio[i][1] != ev[i][1]:
				mal.append("%s/%s" % [c, ev[i][1]])
			else:
				tarde = maxf(tarde, absf(float(salio[i][2]) - float(ev[i][0])))
	_ok(mal.is_empty(), "todos los eventos salen, y en orden %s" % [mal])
	_ok(tarde < 0.05, "a lo más %.3f s después de su momento (un cuadro)" % tarde)
	# los pies no resbalan mientras está quieto en el lugar
	for c in [&"idle", &"vigilancia", &"escudo", &"provocacion", &"olfatear", &"afecto"]:
		mascota.anima(c, 0.0)
		await _pasa(0.05)
		var de := _pie()
		var corre := 0.0
		for k in 40:
			await get_tree().process_frame
			corre = maxf(corre, _pie().distance_to(de))
		_ok(corre < 0.065, "en %s el pie se corre a lo más %.3f" % [c, corre])
	# mirar a alguien no le toca el cuerpo ni se acumula cuando la animación ya terminó
	mascota.anima(&"idle", 0.0)
	mascota.mira_a = actor
	actor.colocar(_piso(mascota.global_position + mascota.global_basis * Vector3(2.0, 0, 2.0)))
	await _pasa(1.5)
	var g1: Quaternion = mascota.esqueleto.get_bone_global_pose(mascota.esqueleto.find_bone("Rig_Cabeza")).basis.get_rotation_quaternion()
	var pie := _pie()
	await _pasa(1.5)
	var g2: Quaternion = mascota.esqueleto.get_bone_global_pose(mascota.esqueleto.find_bone("Rig_Cabeza")).basis.get_rotation_quaternion()
	_ok(g1.angle_to(g2) < 0.25 and _pie().distance_to(pie) < 0.03, "sigue a su dueño con la cabeza sin torcerse (%.2f) y sin mover los pies" % g1.angle_to(g2))
	mascota.mira_a = null
	# el mareo: tres estrellas mientras dura, ninguna después
	mascota.vuelve = true
	mascota.anima(&"aturdido", 0.0)
	await _pasa(3.0)
	_ok(mascota.fx.stun_active() and mascota.fx._stun_stars.size() == 3, "aturdido: tres estrellas, también en la segunda vuelta")
	mascota.anima(&"recuperar_aturdimiento")
	await _pasa(0.4)
	_ok(mascota.fx.stun_active(), "al recuperarse siguen hasta que se sacude")
	await _pasa(0.6)
	_ok(not mascota.fx.stun_active(), "y se van en el segundo 0,70")
	mascota.anima(&"aturdido", 0.0)
	await _pasa(0.4)
	mascota.anima(&"idle", 0.0)
	_ok(not mascota.fx.stun_active(), "si el aturdimiento se corta, las estrellas también")
	# el escudo recibe golpes solo mientras está levantado
	mascota.anima(&"escudo", 0.0)
	await _pasa(0.3)
	_ok(not mascota.fx.shield_hit(Vector3.ZERO), "antes de levantarlo no hay a qué pegarle")
	await _pasa(0.5)
	_ok(mascota.fx.shield_hit(mascota.global_position + Vector3(0, 0.7, 1.3)), "levantado, la muralla responde al golpe")
	await _pasa(4.0)
	_ok(mascota.clip() == &"idle" and mascota.fx.active_effect_count() == 0 and mascota.fx.get_child_count() == 0, "al terminar vuelve a la espera y no queda nada en el mundo (%d nodos)" % mascota.fx.get_child_count())
	var antes := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	var sueltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	for k in 40:
		mascota.fx.play_effect(Bastionte.Efectos.EFFECTS[k % 21], mascota.global_position, Vector3.BACK)
	_ok(mascota.fx.active_effect_count() <= 18, "nunca más de 18 efectos a la vez (%d)" % mascota.fx.active_effect_count())
	await _pasa(2.2)
	var ahora := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	_ok(ahora <= antes and mascota.fx.get_child_count() == 0 and Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) <= sueltos, "y todos se borran solos (%d nodos antes, %d después)" % [antes, ahora])
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _pie() -> Vector3:
	return mascota.esqueleto.global_transform * mascota.esqueleto.get_bone_global_pose(mascota.esqueleto.find_bone("Rig_RL_Pie")).origin


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	var n := 0
	sigue = false
	mascota.se_entretiene = false
	mascota.vuelve = false
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		calidad = int(q[5]) if q.size() > 5 else 0
		_poner([0, 0, 90], [-1.8, 0.9, 100], [])
		mascota.poner_calidad(calidad)
		for k in 12:
			await get_tree().process_frame
		mascota.anima(StringName(q[0]), 0.0)
		await _pasa(float(q[1]))
		_mirar(mascota.global_position + Vector3(0, 0.6, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
		mascota.fx.clear_effects()


# ------------------------------------------------------------------ película

## Deja a todos en su lugar para la toma que sigue. l, d: [x, z, hacia dónde mira en grados], desde el centro. r: los ratones, igual.
func _poner(l: Array, d: Array, r: Array, seguir := false) -> void:
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	mascota.fx.clear_effects()
	mascota.anim.speed_scale = 1.0
	mascota.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	mascota.rotation.y = mira
	mascota._antes = Vector3.INF
	mascota._rastro.clear()
	mascota._mirada = Vector2.ZERO
	mascota.anima(&"idle", 0.0)
	mascota.anim.seek(randf() * 0.8, true)
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(d[0], 0, d[1])))
	actor._angulo = deg_to_rad(d[2])
	actor.modelo.rotation.y = actor._angulo
	for k in rivales.size():
		rivales[k].guarda(k >= r.size())
		if k < r.size():
			rivales[k].pon(centro + Vector3(r[k][0], 0, r[k][1]), deg_to_rad(r[k][2]))


## Igual que siempre, pero contando los cuadros que se van en sacar cada foto del guion: si no, las animaciones se adelantan a la cámara.
func _rodar(s: float, hacer := Callable()) -> void:
	var t := 0.0
	var cada := int(OS.get_environment("CADA")) if OS.get_environment("CADA") != "" else 15
	var f := Engine.get_process_frames()
	while t < s:
		await ultimo.listo
		var g := Engine.get_process_frames()
		t += get_process_delta_time() * (g - f)
		f = g
		if hacer.is_valid():
			hacer.call(t)
		cuadros += 1
		if guion != "" and cuadros % cada == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / cada])


## Hace cada cosa una sola vez, cuando le toca. cosas: [[segundo, función], ...]
func _una_vez(cosas: Array) -> Callable:
	var i := [0]
	return func(t: float) -> void:
		while i[0] < cosas.size() and t >= float(cosas[i[0]][0]):
			(cosas[i[0]][1] as Callable).call()
			i[0] += 1


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(58)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 60)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	mascota.se_entretiene = false
	for k in 4:
		await get_tree().process_frame
	var solo_ := OS.get_environment("SOLO")
	for q in ["antes", "paseo", "vigia", "provocacion", "escudo", "interceptar", "embestida", "cuerno", "pisoton", "caida", "gestos"]:
		if solo_ == "" or solo_.split("+").has(q):
			await call("_toma_" + q)


## El de antes y el de ahora, lado a lado, haciendo lo mismo.
func _toma_antes() -> void:
	_poner([0, -1.05, 90], [-30, 0, 90], [])
	mascota.mira_a = null
	mascota.con_efectos = false
	var viejo: Node3D = (load(V3) as PackedScene).instantiate()
	arena.add_child(viejo)
	viejo.global_position = _piso(centro + Vector3(0, 0, 1.05))
	viejo.rotation.y = PI * 0.5
	var va: AnimationPlayer = viejo.find_children("*", "AnimationPlayer", true, false)[0]
	va.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
	va.play("idle")
	mascota.anim.seek(0.0, true)
	var l1 := _letra(72)
	l1.text = "Antes"
	var l2 := _letra(72)
	l2.text = "Ahora"
	_dice("")
	var cosas := _una_vez([[1.35, func() -> void:
		va.play("alegria", 0.2)
		mascota.anima(&"alegria", 0.2)]])
	await _rodar(4.3, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.1, 0, 0), t, [[0.0, 76, 9, 4.3, 0.62, 40], [4.3, 102, 12, 4.0, 0.66, 40]])
		_bajo(l1, viejo.global_position + Vector3(0.5, -0.06, 0))
		_bajo(l2, mascota.global_position + Vector3(0.5, -0.06, 0)))
	l1.queue_free()
	l2.queue_free()
	viejo.queue_free()
	mascota.con_efectos = true


## Al lado de su dueño, y después de cerca: la cara, el cuerno pegado con oro y el vigía.
func _toma_paseo() -> void:
	_poner([-6.4, 1.6, 90], [-6.8, 0, 90], [], true)
	quieto_mira = false
	mascota.mira_a = actor
	mascota.anima(&"correr", 0.0)
	_dice("Bastionte, el rinoceronte bastión")
	var cosas := _una_vez([[3.0, func() -> void: sigue = false], [3.5, func() -> void:
		_dice("Cada veta de oro es un golpe\nque recibió por su dueño")]])
	await _rodar(6.4, func(t: float) -> void:
		if t < 2.4:
			_andar(Vector3(1, 0, 0))
		else:
			actor.entrada = Vector2.ZERO
		cosas.call(t)
		var u := smoothstep(2.2, 3.5, t)
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.15, 0)).lerp(mascota.global_position, 0.6)
		_camara(medio.lerp(mascota.global_position, u), t, [[0.0, 44, 9, 5.2, 0.70, 45], [2.2, 62, 8, 4.9, 0.70, 45], [3.6, 84, 6, 2.7, 0.70, 40], [6.4, 58, 10, 2.25, 0.76, 40]]))


## Su vigía, bien de cerca: avisa antes de que él mire.
func _toma_vigia() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	mascota.mira_a = null
	_dice("En la torre vive su vigía: avisa antes que nadie")
	var cosas := _una_vez([[0.25, func() -> void: mascota.anima(&"vigilancia", 0.2)]])
	await _rodar(2.7, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(-0.10, 0, 0), t, [[0.0, 62, 6, 0.98, 1.20, 38], [2.7, 90, 9, 1.42, 1.13, 38]]))


## Tres ratones van por el gato; el rugido los da vuelta.
func _toma_provocacion() -> void:
	_poner([1.1, 2.3, 60], [-1.9, -1.3, 70], [[3.8, -2.4, -100], [4.4, -0.9, -95], [3.3, -3.9, -75]])
	mascota.mira_a = null
	for k in 3:
		rivales[k].va(_piso(centro + [Vector3(-0.6, 0, -1.6), Vector3(-0.5, 0, -0.5), Vector3(-1.2, 0, -2.6)][k]), 2.5)
	_dice("Provocación\nLos enemigos lo miran a él")
	var cosas := _una_vez([[0.55, func() -> void: mascota.anima(&"provocacion", 0.12)], [1.35, func() -> void:
		for k in 3:
			rivales[k].meta = Vector3.INF
			rivales[k].clip("Sorpresa", 0.08, 1.7)
			var d: Vector3 = mascota.global_position - rivales[k].n.global_position
			rivales[k].mira = atan2(d.x, d.z)], [2.15, func() -> void:
		for k in 3:
			var d: Vector3 = (rivales[k].n.global_position - mascota.global_position).normalized()
			rivales[k].va(_piso(mascota.global_position + d.rotated(Vector3.UP, 0.25 * (k - 1)) * 1.55), 3.0)]])
	await _rodar(3.5, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.75, 0, 1.15), t, [[0.0, 26, 14, 5.7, 0.55, 48], [0.9, 34, 15, 5.0, 0.58, 48], [3.5, 52, 20, 5.3, 0.50, 48]]))


## El escudo desde la cámara del jugador, con su dueño detrás.
func _toma_escudo() -> void:
	_poner([0.4, 0, 90], [-1.5, 0.35, 90], [[4.6, 0.5, -95], [5.4, -0.9, -80], [6.2, 0.9, -100]])
	mascota.mira_a = null
	_dice("Escudo\nLas losas de su lomo, en grande")
	var pega := func(k: int) -> Callable: return func() -> void:
		var r := rivales[k]
		mascota.escudo_golpe(r.n.global_position + Vector3(-0.35, 0.75, 0))
		r.empuja(r.n.global_position - mascota.global_position, 5.5)
	var cosas := _una_vez([[0.05, func() -> void:
		rivales[0].va(_piso(centro + Vector3(2.05, 0, 0.30)), 2.9)
		rivales[1].va(_piso(centro + Vector3(2.0, 0, -0.55)), 3.2)], [0.15, func() -> void: mascota.anima(&"escudo", 0.12)], [0.86, func() -> void:
		rivales[0].meta = Vector3.INF
		rivales[0].clip("Punalada", 0.06, 1.5)], [1.10, pega.call(0)], [1.06, func() -> void:
		rivales[1].meta = Vector3.INF
		rivales[1].clip("Tajo_doble", 0.06, 1.6)], [1.32, pega.call(1)], [2.2, func() -> void: mascota.anima(&"enojo", 0.2)]])
	await _rodar(2.6, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.7, 0, 0), t, [[0.0, 310, 15, 5.0, 0.62, 50], [0.75, 318, 14, 4.5, 0.66, 50], [1.6, 342, 13, 4.3, 0.66, 50], [2.6, 362, 12, 4.4, 0.62, 48]]))
	_poner([0, 0, 90], [-2.2, -0.9, 90], [])
	mascota.mira_a = null
	mascota.anima(&"escudo", 0.0)
	mascota.anim.seek(0.18, true)
	await _rodar(1.75, func(t: float) -> void: _camara(centro + Vector3(0.5, 0, 0), t, [[0.0, 62, 9, 4.0, 0.62, 48], [1.75, 78, 12, 4.2, 0.62, 48]]))


## Un ratón le salta al dueño y Bastionte se cruza: brota la muralla.
func _toma_interceptar() -> void:
	_poner([0.2, 2.6, 60], [-2.2, 0, 90], [[4.4, 0.1, -90]])
	mascota.mira_a = null
	_dice("Interceptar\nSe pone adelante de quien protege")
	var de := _piso(centro + Vector3(0.2, 0, 2.6))
	var a := _piso(centro + Vector3(-0.55, 0, 0.05))
	var cosas := _una_vez([[0.05, func() -> void: rivales[0].va(_piso(centro + Vector3(0.95, 0, 0.05)), 3.6)], [0.30, func() -> void:
		mascota.anima(&"interceptar", 0.08)], [1.04, func() -> void:
		rivales[0].vuela(Vector3(1, 0, -0.10), 3.4, 3.6)
		cam.sacudir(0.07, 0.35)]])
	await _rodar(2.6, func(t: float) -> void:
		cosas.call(t)
		var u := smoothstep(0.50, 0.99, t)
		if t > 0.3 and t < 1.05:
			mascota.global_position = de.lerp(a, u)
			mira = lerp_angle(deg_to_rad(60), deg_to_rad(90), u)
			mascota.rotation.y = mira
		_camara(centro + Vector3(0.1, 0, 0.3), t, [[0.0, 304, 14, 5.8, 0.72, 48], [0.9, 328, 12, 4.8, 0.66, 48], [2.6, 388, 12, 4.6, 0.60, 48]]))


## Corre en línea recta y se los lleva puestos.
func _toma_embestida() -> void:
	_poner([-7.0, 0, 90], [-8.6, 1.9, 95], [[2.10, -0.50, -90], [2.35, 0.52, -100], [2.80, 0.02, -85]])
	mascota.mira_a = null
	_dice("Embestida")
	var de := _piso(centro + Vector3(-7.0, 0, 0))
	var cosas := _una_vez([[0.25, func() -> void: mascota.anima(&"embestida", 0.12)], [0.9, func() -> void:
		for k in 3:
			rivales[k].clip("Sorpresa", 0.1, 1.4)]])
	await _rodar(2.9, func(t: float) -> void:
		cosas.call(t)
		var s := t - 0.25
		var x := 7.6 * clampf(pow(clampf((s - 0.62) / 0.83, 0.0, 1.0), 1.55), 0.0, 1.0) + 0.55 * (1.0 - exp(-maxf(s - 1.45, 0.0) * 5.0))
		if s > 0.6:
			var p := _piso(de + Vector3(x, 0, 0))
			mascota.global_position = Vector3(p.x, mascota.global_position.y, p.z)
		_camara(mascota.global_position + Vector3(0.5 + 0.9 * smoothstep(1.3, 1.9, t), 0, 0), t, [[0.0, 60, 7, 3.7, 0.60, 50], [0.85, 46, 7, 4.0, 0.62, 50], [1.6, 28, 9, 5.0, 0.66, 52], [2.9, 38, 12, 5.8, 0.75, 50]]))


func _toma_cuerno() -> void:
	_dice("Cuerno: barrido y estocada")
	_poner([0, 0, 90], [-30, 0, 90], [[1.55, -0.75, -90], [1.65, 0.65, -110]])
	mascota.mira_a = null
	var uno := _una_vez([[0.10, func() -> void: mascota.anima(&"cuerno_barrido", 0.1)]])
	await _rodar(1.45, func(t: float) -> void:
		uno.call(t)
		_camara(centro + Vector3(0.7, 0, 0), t, [[0.0, 66, 20, 4.4, 0.55, 48], [1.45, 88, 22, 4.5, 0.55, 48]]))
	_poner([0, 0, 90], [-30, 0, 90], [[1.65, 0, -90]])
	var dos := _una_vez([[0.05, func() -> void: mascota.anima(&"cuerno_estocada", 0.1)]])
	await _rodar(1.45, func(t: float) -> void:
		dos.call(t)
		_camara(centro + Vector3(0.9, 0, 0), t, [[0.0, 14, 9, 4.3, 0.62, 48], [1.45, 4, 11, 4.6, 0.66, 48]]))


## Rodeado: los levanta a todos.
func _toma_pisoton() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [[1.15, -1.35, -45], [-0.35, -1.75, 10], [-1.65, -0.55, 70], [-1.35, 1.15, 130], [0.15, 1.80, 185]])
	mascota.mira_a = null
	_dice("Pisotón")
	for k in 5:
		rivales[k].clip("Vigilar", 0.0)
	var cosas := _una_vez([[0.10, func() -> void: mascota.anima(&"pisoton", 0.1)], [0.35, func() -> void:
		rivales[0].clip("Punalada", 0.1, 1.2)
		rivales[3].clip("Tajo_doble", 0.1, 1.2)]])
	await _rodar(2.5, func(t: float) -> void:
		cosas.call(t)
		_camara(centro, t, [[0.0, 72, 17, 4.9, 0.48, 50], [0.75, 66, 19, 4.9, 0.48, 50], [2.5, 48, 32, 6.4, 0.30, 50]]))


## Si cae, el vigía baja a cuidarlo. Después el oro le vuelve.
func _toma_caida() -> void:
	_poner([0, 0, 90], [-2.4, -1.1, 90], [[2.0, 0, -90]])
	mascota.mira_a = null
	_dice("Si cae, el vigía baja a cuidarlo")
	var cosas := _una_vez([[0.0, func() -> void: rivales[0].clip("Punalada", 0.05, 1.3)], [0.18, func() -> void: mascota.anima(&"recibir_golpe", 0.06)], [0.80, func() -> void:
		mascota.anima(&"ko", 0.10)
		rivales[0].va(_piso(centro + Vector3(7.0, 0, 5.0)), 3.4)], [3.6, func() -> void:
		mascota.anima(&"levantarse", 0.12)
		_dice("y cuando se levanta, el oro le vuelve")]])
	await _rodar(6.1, func(t: float) -> void:
		cosas.call(t)
		_camara(centro + Vector3(0.15, 0, 0) + Vector3(0.10, 0, 0.26) * smoothstep(0.8, 2.2, t) * (1.0 - smoothstep(3.6, 4.6, t)), t, [[0.0, 128, 11, 4.1, 0.55, 45], [1.5, 128, 13, 3.6, 0.44, 45], [3.5, 117, 17, 2.75, 0.44, 42], [4.6, 118, 12, 3.7, 0.58, 45], [6.1, 108, 9, 3.5, 0.62, 45]]))


func _toma_gestos() -> void:
	_poner([0, 0, 90], [-30, 0, 90], [])
	mascota.mira_a = null
	_dice("Conserva sus 30 animaciones")
	for q in [["aturdido", 1.9, 62, 9, 3.5, 0.78], ["dormir", 2.3, 58, 13, 3.0, 0.50], ["afecto", 2.1, 84, 6, 2.6, 0.70]]:
		mascota.anima(StringName(q[0]), 0.0)
		mascota.rotation.y = PI * 0.5
		await _rodar(q[1], func(t: float) -> void:
			_camara(mascota.global_position + Vector3(0.1, 0, 0), t, [[0.0, q[2], q[3], q[4], q[5], 40], [q[1], q[2] + 10, q[3], q[4] - 0.25, q[5], 40]]))


# ------------------------------------------------------------------ las fotos de la lámina

## Cada habilidad en su mejor momento: [animación, segundo, giro, altura, distancia, a qué alto mira, cuánto se corre el centro hacia adelante,
## y para el de antes, cuánto después de su efecto se veía mejor]
const MOMENTOS := [[&"provocacion", 1.00, 60, 21, 6.4, 0.35, 0.0, 0.25], [&"escudo", 0.98, 60, 11, 4.3, 0.62, 0.35, 0.11], [&"interceptar", 0.98, 48, 15, 4.1, 0.50, 0.45, 0.40],
	[&"embestida", 1.56, 38, 13, 5.0, 0.52, 0.70, 0.05], [&"cuerno_barrido", 0.655, 62, 17, 4.1, 0.56, 0.45, 0.05], [&"pisoton", 1.06, 60, 27, 6.2, 0.18, 0.0, 0.16]]
const GESTOS := [[&"dormir", 1.55, 56, 12, 2.9, 0.46, 0.15], [&"afecto", 1.43, 76, 6, 2.7, 0.72, 0.15], [&"alegria", 0.74, 74, 5, 3.0, 0.78, 0.10], [&"enojo", 0.52, 62, 7, 3.0, 0.60, 0.15],
	[&"miedo", 0.62, 66, 7, 3.0, 0.62, 0.15], [&"aturdido", 1.35, 66, 8, 3.2, 0.76, 0.10], [&"ko", 1.58, 122, 16, 3.1, 0.42, 0.15], [&"levantarse", 1.14, 64, 13, 3.6, 0.50, 0.10]]


func _hueso(h: String) -> Vector3:
	return mascota.esqueleto.global_transform * mascota.esqueleto.get_bone_global_pose(mascota.esqueleto.find_bone(h)).origin


func _lamina(d: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	mascota.se_entretiene = false
	mascota.vuelve = false
	mascota.mira_a = null
	# el de antes y el de ahora, haciendo lo mismo y desde el mismo lugar
	var viejo: Node3D = (load(V3) as PackedScene).instantiate()
	arena.add_child(viejo)
	viejo.rotation.y = PI * 0.5
	viejo.global_position = _piso(centro)
	var va: AnimationPlayer = viejo.find_children("*", "AnimationPlayer", true, false)[0]
	_poner([-30, 0, 90], [-30, 3, 90], [])
	va.play("idle")
	await _foto(d + "/antes", centro + Vector3(0.12, 0, 0), 54, 9, 3.3, 0.66, 40, 0.9)
	# los efectos de antes, si están a mano (el archivo del V3 no va en el juego)
	var v: Node3D = null
	if ResourceLoader.exists("res://_v3/bastionte_vfx.gd"):
		v = load("res://_v3/bastionte_vfx.gd").new()
		arena.add_child(v)
	for q in MOMENTOS:
		va.play(q[0])
		va.seek(0.0, true)
		var t := 0.0
		for e in Bastionte.Eventos.CLIPS[q[0]].efectos:
			await _pasa(float(e[0]) - t)
			t = float(e[0])
			if v:
				v.play_effect(e[1], viejo.global_position, Vector3.RIGHT)
		await _foto("%s/antes_%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[2], q[3], q[4], q[5], 48, q[7])
		if v:
			v.clear_effects()
	viejo.hide()
	# él
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _foto(d + "/ahora", centro + Vector3(0.12, 0, 0), 54, 9, 3.3, 0.66, 40, 0.9)
	await _foto(d + "/cara", centro + Vector3(0.45, 0, 0), 88, 5, 2.35, 0.72, 40, 0.2)
	await _foto(d + "/lado", centro + Vector3(0.02, 0, 0), 176, 7, 3.45, 0.62, 40, 0.2)
	await _foto(d + "/atras", centro + Vector3(-0.10, 0, 0), -36, 22, 3.6, 0.58, 40, 0.2)
	_poner([0.35, 1.30, 78], [0, 0, 84], [])
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.55), 78, 8, 4.9, 0.86, 40, 0.9)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	mascota.anima(&"idle", 0.0)
	await _foto(d + "/cuerno", _hueso("Cuerno"), 44, 12, 0.98, 0.20, 40, 0.5)
	var or_ := _hueso("Oreja_Punta_R") if _hueso("Oreja_Punta_R").z > centro.z else _hueso("Oreja_Punta_L")
	await _foto(d + "/oreja", or_, 66, 10, 0.66, -0.05, 40, 0.1)
	await _foto(d + "/losas", centro + Vector3(-0.10, 0, 0.30), 14, 20, 1.45, 0.78, 40, 0.1)
	await _foto(d + "/llave", _hueso("Llave"), 74, -4, 0.72, -0.02, 40, 0.1)
	mascota.anima(&"vigilancia", 0.0)
	await _foto(d + "/vigia", _hueso("Vigia"), 58, 8, 0.72, 0.09, 40, 0.45)
	# lo que hace
	for q in MOMENTOS + GESTOS:
		_poner([0, 0, 90], [-30, 0, 90], [])
		mascota.anima(q[0], 0.0)
		if q[0] == &"levantarse":
			mascota.anima(&"ko", 0.0)
			await _pasa(1.7)
			mascota.anima(&"levantarse", 0.1)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(q[6], 0, 0), q[2], q[3], q[4], q[5], 48 if q in MOMENTOS else 40, q[1])
