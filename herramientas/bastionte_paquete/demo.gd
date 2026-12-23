extends Node3D
## Demostración de Bastionte V4, a tamaño real junto a su dueño y con cinco ratones de práctica.
## Al abrir pasa solo por todo lo que hace. Después:
##   1 barrido · 2 estocada · 3 embestida · 4 pisotón · 5 provocación · 6 escudo · 7 interceptar · 8 recibe un golpe · 9 cae y se levanta
##   X siguiente animación (las 30) · G un golpe al escudo · B con o sin vigía · Z calidad · R empezar de nuevo
##   flechas: moverlo (Mayús corre) · arrastrar con el mouse: girar la cámara · rueda: acercar
## Los empujones a los ratones son de utilería: acá no hay daño ni reglas, eso lo decide el juego con la señal «evento».
const Bastionte := preload("res://bastionte/bastionte.gd")
const Raton := preload("res://demo/raton.gd")
const VOXEL := preload("res://demo/voxel.gdshader")
const PASTO := preload("res://demo/pasto.gdshader")
const TECLAS: Array[StringName] = [&"cuerno_barrido", &"cuerno_estocada", &"embestida", &"pisoton", &"provocacion", &"escudo", &"interceptar", &"recibir_golpe", &"ko"]
const RECORRIDO: Array[StringName] = [&"vigilancia", &"provocacion", &"escudo", &"interceptar", &"embestida", &"cuerno_barrido", &"cuerno_estocada", &"pisoton",
	&"recibir_golpe", &"ko", &"levantarse", &"alegria", &"miedo", &"aturdido", &"recuperar_aturdimiento", &"afecto", &"dormir", &"despertar"]
const ROTULO := {&"cuerno_barrido": "Barrido de cuerno", &"cuerno_estocada": "Estocada", &"embestida": "Embestida", &"pisoton": "Pisotón", &"provocacion": "Provocación",
	&"escudo": "Escudo", &"interceptar": "Interceptar", &"recibir_golpe": "Recibe un golpe", &"ko": "Cae", &"levantarse": "Se levanta", &"alegria": "Alegría",
	&"miedo": "Miedo", &"aturdido": "Aturdido", &"recuperar_aturdimiento": "Se recupera", &"afecto": "Cariño", &"dormir": "Duerme", &"despertar": "Despierta", &"vigilancia": "Vigila"}
const PUESTOS := [Vector3(0.25, 0, 1.75), Vector3(-0.75, 0, 1.70), Vector3(1.35, 0, 1.30), Vector3(-1.75, 0, 0.30), Vector3(-1.45, 0, -1.10)]
const DUENO := Vector3(2.70, 0, -0.70)
const EN_BUCLE := 2.6                                      # cuánto muestra las animaciones de bucle en el recorrido

var mascota: Node3D
var dueno := Node3D.new()
var ratones: Array[Node3D] = []
var solo := true                                           # va solo por el recorrido
var turno := -1
var acto: StringName = &""
var quieto := 0.0
var lleva := 0.0                                           # segundos desde que empezó el acto
var calidad := 0
var clip_n := -1
var de := Vector3.ZERO
var pega_en := [9.0, 9.0]
var cam := Camera3D.new()
var cam_giro := 0.92
var cam_alto := 0.24
var cam_lejos := 5.9
var foco := Vector3.ZERO
var titulo := Label.new()
var nota := Label.new()
var teclas := Label.new()
# lo que comprueba --test-once
var una_vez := false
var salieron := {}


func _ready() -> void:
	una_vez = "--test-once" in OS.get_cmdline_user_args()
	seed(7)
	_mundo()
	mascota = Bastionte.new()
	add_child(mascota)
	mascota.mira_a = dueno
	mascota.se_entretiene = false
	mascota.evento.connect(_paso)
	for p in PUESTOS:
		var r: Node3D = Raton.new()
		r.puesto = p
		r.a_quien = mascota
		add_child(r)
		ratones.append(r)
	_letras()


# ------------------------------------------------------------------ el escenario
func _mundo() -> void:
	var a := Environment.new()
	a.background_mode = Environment.BG_SKY
	var cielo := ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("#4d83d6")
	cielo.sky_horizon_color = Color("#b9d6f2")
	cielo.ground_horizon_color = Color("#b9d6f2")
	cielo.ground_bottom_color = Color("#6f9f7f")
	a.sky = Sky.new()
	a.sky.sky_material = cielo
	a.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	a.ambient_light_color = Color(0.71, 0.77, 0.97)
	a.ambient_light_energy = 0.49
	a.glow_enabled = true
	a.glow_intensity = 0.35
	a.glow_strength = 0.9
	a.glow_bloom = 0.05
	a.glow_hdr_threshold = 1.1
	a.adjustment_enabled = true
	a.adjustment_contrast = 1.08
	var we := WorldEnvironment.new()
	we.environment = a
	add_child(we)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-46, 32, 0)
	sol.light_color = Color(1.0, 0.88, 0.75)
	sol.light_energy = 0.77
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 30.0
	add_child(sol)
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(160, 160)
	piso.mesh = plano
	var m := ShaderMaterial.new()
	m.shader = PASTO
	piso.material_override = m
	add_child(piso)
	dueno.position = DUENO
	add_child(dueno)
	for parte in ["", "_ojos", "_boca"]:                     # el cuerpo y la cara, como los arma el juego
		dueno.add_child((load("res://demo/gato%s.glb" % parte) as PackedScene).instantiate())
	var mat := ShaderMaterial.new()
	mat.shader = VOXEL
	for q in dueno.find_children("*", "MeshInstance3D", true, false):
		q.material_override = mat
	add_child(cam)
	cam.fov = 45.0
	cam.current = true


func _camara(dt: float) -> void:
	foco = foco.lerp(mascota.position * 0.8 + Vector3(0.20, 0.62, 0.35), 1.0 - exp(-4.0 * dt))
	cam.look_at_from_position(foco + Vector3(sin(cam_giro) * cos(cam_alto), sin(cam_alto), cos(cam_giro) * cos(cam_alto)) * cam_lejos, foco)


# ------------------------------------------------------------------ lo que hace
func _hace(c: StringName) -> void:
	acto = c
	de = mascota.position
	quieto = 0.0
	lleva = 0.0
	pega_en = [9.0, 9.0]
	mascota.anim.speed_scale = 1.0
	mascota.anima(c, 0.12)
	match c:
		&"escudo":
			for k in 2:
				ratones[k].hace("Punalada" if k == 0 else "Tajo_doble", 1.6, 1.2)
			pega_en = [0.80, 1.14]
		&"embestida":                                         # los de adelante arrancan a correr, y no les alcanza
			for k in 3:
				ratones[k].va(mascota.transform * Vector3([0.10, -0.60, 0.80][k], 0, 5.0), 3.4, 1.4)
		&"interceptar":
			ratones[2].va(DUENO + Vector3(0.05, 0, 2.15), 3.0, 1.2)
		&"pisoton":
			for k in 5:
				ratones[k].hace("Punalada", 1.2)


## La señal de Bastionte: en ese instante el juego haría el daño. Acá solo salen volando los de utilería.
func _paso(c: StringName, que: StringName) -> void:
	salieron["%s/%s" % [c, que]] = true
	var frente: Vector3 = mascota.global_basis.z
	for r in ratones:
		var d: Vector3 = r.position - mascota.position
		d.y = 0.0
		match que:
			&"impacto_pisoton":
				if d.length() < 2.45:
					r.vuela(d, 3.2 + randf(), 5.0 + randf())
			&"impacto_cuerno", &"impacto_embestida":
				var fuerte := que == &"impacto_embestida"
				if d.length() < (2.6 if fuerte else 2.0) and d.normalized().dot(frente) > 0.3:
					r.vuela(d.normalized() + frente * 1.4, 7.0 if fuerte else 3.4, 4.8 if fuerte else 3.2)
			&"impacto_intercepcion":
				if d.length() < 2.0 and d.normalized().dot(frente) > 0.5:
					r.vuela(frente, 3.2, 3.4)
			&"rugido":
				r.hace("Sorpresa", 1.0, 1.5)


func _process(dt: float) -> void:
	dt = minf(dt, 0.1)
	var t: float = mascota._t
	var frente: Vector3 = mascota.global_basis.z
	if acto == &"embestida" and mascota.clip() == acto:
		mascota.position = de + frente * (3.35 * pow(clampf((t - 0.62) / 0.83, 0.0, 1.0), 1.55) + 0.45 * (1.0 - exp(-maxf(t - 1.45, 0.0) * 5.0)))
	elif acto == &"interceptar" and mascota.clip() == acto:
		var u := smoothstep(0.36, 0.69, t)
		mascota.position = de.lerp(DUENO + Vector3(0, 0, 1.05), u)
	elif acto == &"escudo" and mascota.clip() == acto:
		for k in 2:
			if t >= float(pega_en[k]):
				pega_en[k] = 9.0
				mascota.escudo_golpe(ratones[k].position + Vector3(0, 0.7, -0.35))
				ratones[k].empuja(ratones[k].position - mascota.position, 5.0)
	else:
		_camina(dt)
	_camara(dt)
	_que_sigue(dt)
	_escribe()


## Con las flechas, o de vuelta a su lugar cuando va solo.
func _camina(dt: float) -> void:
	var libre: bool = mascota.clip() in [&"idle", &"caminar", &"correr", &"sprint"]
	var d := Vector3.ZERO
	var r := 0.0
	if not solo:
		d = Vector3(Input.get_axis(&"ui_left", &"ui_right"), 0, Input.get_axis(&"ui_up", &"ui_down")).rotated(Vector3.UP, cam_giro)
		r = (4.4 if Input.is_key_pressed(KEY_SHIFT) else 2.2) if d.length() > 0.1 else 0.0
	elif libre and mascota.position.length() > 0.08:
		d = -mascota.position
		r = minf(2.4, d.length() * 3.0 + 0.4)
	if not libre and r > 0.0 and mascota.clip() in [&"ko", &"dormir", &"aturdido"]:
		return
	if r > 0.0:
		mascota.position += d.normalized() * r * dt
		mascota.rotation.y = lerp_angle(mascota.rotation.y, atan2(d.x, d.z), 1.0 - exp(-8.0 * dt))
		mascota.anima(&"caminar" if r < 1.4 else (&"correr" if r < 4.0 else &"sprint"), 0.18)
		mascota.anim.speed_scale = clampf(r / {&"caminar": 0.9, &"correr": 2.5, &"sprint": 4.4}[mascota.clip()], 0.8, 1.5)
		acto = &""
	elif mascota.clip() in [&"caminar", &"correr", &"sprint"]:
		mascota.anim.speed_scale = 1.0
		mascota.anima(&"idle", 0.2)
	elif solo and libre:
		mascota.rotation.y = lerp_angle(mascota.rotation.y, 0.0, 1.0 - exp(-6.0 * dt))


func _que_sigue(dt: float) -> void:
	lleva += dt
	if not solo:
		return
	var bucle: bool = mascota.anim.get_animation(mascota.clip()).loop_mode != Animation.LOOP_NONE
	if mascota.clip() == &"idle":
		var listos := mascota.position.length() < 0.12 and absf(wrapf(mascota.rotation.y, -PI, PI)) < 0.06
		for r in ratones:
			listos = listos and r.en_pie() and r.position.distance_to(r.puesto) < 0.15
		quieto = quieto + dt if listos else 0.0
		if quieto < 0.45:
			return
	elif mascota.clip() == &"ko":                            # se queda en el suelo un rato, con el vigía al lado
		quieto = quieto + dt if not mascota.anim.is_playing() else 0.0
		if quieto < 1.5:
			return
	elif not bucle or mascota.clip() in [&"caminar", &"correr", &"sprint"] or lleva < EN_BUCLE:
		return
	turno += 1
	if turno >= RECORRIDO.size():
		if una_vez:
			_termina()
			return
		solo = false
		mascota.anima(&"idle")
		mascota.se_entretiene = true
		return
	_hace(RECORRIDO[turno])


## Lo que comprueba: que en el recorrido hayan salido todos los eventos de esas animaciones y que no quede nada dando vueltas.
func _termina() -> void:
	solo = false
	mascota.anima(&"idle")
	await get_tree().create_timer(2.5).timeout
	var faltan := []
	for c in RECORRIDO:
		for e in Bastionte.Eventos.CLIPS[c].eventos:
			if not salieron.has("%s/%s" % [c, e[1]]):
				faltan.append("%s/%s" % [c, e[1]])
	var bien: bool = faltan.is_empty() and mascota.fx.active_effect_count() == 0 and not mascota.fx.stun_active()
	print("COMPLETO · ", RECORRIDO.size(), " animaciones · faltan=", faltan, " · bien=", bien)
	get_tree().quit(0 if bien else 1)


# ------------------------------------------------------------------ letras y teclas
func _letras() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	for q in [[titulo, Vector2(28, 18), 38], [nota, Vector2(28, 72), 18], [teclas, Vector2(28, 640), 17]]:
		q[0].position = q[1]
		q[0].add_theme_font_size_override("font_size", q[2])
		q[0].add_theme_constant_override("outline_size", 8)
		q[0].add_theme_color_override("font_outline_color", Color(0.12, 0.10, 0.18))
		c.add_child(q[0])
	titulo.modulate = Color("#ffcf62")
	teclas.text = "1 barrido   2 estocada   3 embestida   4 pisotón   5 provocación   6 escudo (G le pega)   7 interceptar   8 golpe   9 cae y se levanta\nX las 30 animaciones   B vigía   Z calidad   flechas mover   Mayús correr   R de nuevo   mouse: cámara"


func _escribe() -> void:
	titulo.text = ROTULO.get(mascota.clip(), "Bastionte")
	nota.text = "%s · %.2f s · calidad %d%s" % [mascota.clip(), fmod(mascota._t, maxf(0.01, float(Bastionte.Eventos.CLIPS[mascota.clip()].dura))), calidad, " · recorrido" if solo else ""]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_lejos = maxf(2.2, cam_lejos * 0.92)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_lejos = minf(16.0, cam_lejos * 1.08)
	elif ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_LEFT:
		cam_giro -= ev.relative.x * 0.006
		cam_alto = clampf(cam_alto + ev.relative.y * 0.005, 0.03, 1.4)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < TECLAS.size():
			_a_mano()
			_hace(&"levantarse" if TECLAS[k] == &"ko" and mascota.clip() == &"ko" else TECLAS[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Bastionte.Eventos.CLIPS.keys()
				clip_n = (clip_n + 1) % l.size()
				_a_mano()
				_hace(l[clip_n])
			KEY_G: mascota.escudo_golpe(mascota.global_transform * Vector3(randf_range(-0.6, 0.6), randf_range(0.4, 1.0), 1.25))
			KEY_B: mascota.con_vigia = not mascota.con_vigia
			KEY_Z:
				calidad = (calidad + 1) % 4
				mascota.poner_calidad(calidad)
			KEY_R: get_tree().reload_current_scene()
			KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT: _a_mano()


func _a_mano() -> void:
	solo = false
	mascota.se_entretiene = true
