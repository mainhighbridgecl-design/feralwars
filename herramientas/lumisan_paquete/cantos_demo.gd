extends Node3D
## Demostración de Lumisán V10: los tres cantos con su alcance de verdad (4 bloques), los ataques y el movimiento, a tamaño real junto a un gato.
## Al abrir pasa sola por los tres cantos. Después:
##   1 Vida · 2 Maná · 3 Viento · Q coletazo · W burbuja · F reposo · V vuelo · C caminata · X siguiente animación
##   flechas: mover a Lumisán (la zona va con él) · arrastrar con el mouse: girar la cámara · rueda: acercar · Z calidad · R empezar de nuevo
## Las reglas son las del V9, sin tocar (habilidades/tres_cantos.gd y ataques_lumisan.gd).
const SongLogic := preload("res://habilidades/tres_cantos.gd")
const SongFX := preload("res://efectos/lumisan_song_vfx.gd")
const Attacks := preload("res://habilidades/ataques_lumisan.gd")
const AttackFX := preload("res://efectos/ataques_vfx.gd")
const Lumisan := preload("res://lumisan/lumisan.gd")
const VOXEL := preload("res://demo/voxel.gdshader")
const PASTO := preload("res://demo/pasto.gdshader")
const SONGS: Array[StringName] = [&"canto_verde", &"canto_azul", &"canto_morado"]
const TITLES := {&"canto_verde": "Canto de Vida", &"canto_azul": "Canto de Maná", &"canto_morado": "Canto del Viento"}
const COLORS := {&"canto_verde": Color("#57e98e"), &"canto_azul": Color("#6fb0ff"), &"canto_morado": Color("#c79bff")}
const TAMANO := 0.62                                      # el de una mascota al lado de un gato
const DONDE := {"owner": Vector3(2.76, 0, 0.53), "ally": Vector3(-2.9, 0, -0.8), "outsider": Vector3(-1.1, 0, 3.3), "edge": Vector3(4.46, 0, -1.3), "close": Vector3(0.80, 0, -1.09), "ranged": Vector3(-1.9, 0, -4.4)}
const NOMBRES := {"owner": "Dueño", "ally": "Aliado", "outsider": "De otro grupo", "edge": "Aliado en el borde", "close": "Enemigo cerca", "ranged": "Enemigo lejos"}

var lumisan: Node3D
var effects: Node3D
var attack_fx: Node3D
var state = SongLogic.new()
var attacks = Attacks.new()
var markers := {}
var candidates := []
var enemy_hp := {"close": 200.0, "ranged": 200.0}
var selected: StringName = &""
var locomotion: StringName = &"flotar"
var demo_age := 0.0
var auto_demo := true
var auto_index := 0
var auto_move_stage := 0
var stage_attack_sent := false
var gesture_remaining := 0.0
var attack_name: StringName = &""
var attack_charged := false
var speed_ids := []
var angle := 0.0
var clip := -1
var calidad := 0
var cam: Camera3D
var cam_giro := 0.42
var cam_alto := 0.46
var cam_lejos := 11.4
var arrastra := false
var song_sound := AudioStreamPlayer.new()
var pulse_sound := AudioStreamPlayer.new()
var attack_sound := AudioStreamPlayer.new()
var title := Label.new()
var info := Label.new()
var golpes := Label.new()
var barras := {}
# lo que comprueba --test-once
var test_once := false
var done := false
var purple_seen := false
var tail_during_aura := false
var bubble_during_aura := false
var flight_during_aura := false
var walk_during_aura := false
var edge_inside_seen := false
var edge_outside_seen := false


func _ready() -> void:
	test_once = "--test-once" in OS.get_cmdline_user_args()
	_mundo()
	lumisan = Lumisan.new()
	add_child(lumisan)
	lumisan.scale = Vector3.ONE * TAMANO
	effects = SongFX.new()
	add_child(effects)
	effects.singer = lumisan.boca
	attack_fx = AttackFX.new()
	add_child(attack_fx)
	for id in DONDE:
		_muneco(id)
	_vidas()
	for s in [song_sound, pulse_sound, attack_sound]:
		add_child(s)
	pulse_sound.volume_db = -5.0
	_letras()
	_start(SONGS[0])


# ------------------------------------------------------------------ el escenario

func _mundo() -> void:
	var a := Environment.new()
	a.background_mode = Environment.BG_SKY
	var cielo := ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("#4d83d6")
	cielo.sky_horizon_color = Color("#b9d6f2")
	cielo.ground_horizon_color = Color("#b9d6f2")
	cielo.ground_bottom_color = Color("#6f9f7f")
	cielo.sun_angle_max = 12.0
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
	sol.directional_shadow_max_distance = 40.0
	add_child(sol)
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(160, 160)
	piso.mesh = plano
	var m := ShaderMaterial.new()
	m.shader = PASTO
	piso.material_override = m
	add_child(piso)
	cam = Camera3D.new()
	add_child(cam)
	cam.fov = 42.0
	cam.current = true
	_camara()


func _camara() -> void:
	var foco := (lumisan.position if lumisan != null else Vector3.ZERO) * 0.6 + Vector3(0.35, 1.15, 0)
	cam.look_at_from_position(foco + Vector3(sin(cam_giro) * cos(cam_alto), sin(cam_alto), cos(cam_giro) * cos(cam_alto)) * cam_lejos, foco)


func _muneco(id: String) -> void:
	var malo := id in ["close", "ranged"]
	var n := Node3D.new()
	n.position = DONDE[id]
	add_child(n)
	markers[id] = n
	var m := Node3D.new()
	n.add_child(m)
	for parte in ["", "_ojos", "_boca"]:                     # el cuerpo y la cara, como los arma el juego
		m.add_child((load("res://demo/%s%s.glb" % ["perro" if malo else "gato", parte]) as PackedScene).instantiate())
	var mat := ShaderMaterial.new()
	mat.shader = VOXEL
	if id == "outsider":
		mat.set_shader_parameter("saturacion", 0.25)
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.material_override = mat
	n.look_at(Vector3.ZERO, Vector3.UP, true)
	var t := Label3D.new()
	t.text = NOMBRES[id]
	t.position.y = 2.25
	t.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	t.font_size = 44
	t.outline_size = 14
	t.pixel_size = 0.0048
	t.modulate = Color("#ffb3a6") if malo else (Color("#c9ccd4") if id == "outsider" else Color("#fff6e4"))
	n.add_child(t)


func _vidas() -> void:
	candidates = [
		{"id": "owner", "party_id": "P", "alive": true, "hp": 50.0, "max_hp": 100.0, "mp": 40.0, "max_mp": 100.0, "distance": 0.0},
		{"id": "ally", "party_id": "P", "alive": true, "hp": 60.0, "max_hp": 100.0, "mp": 55.0, "max_mp": 100.0, "distance": 0.0},
		{"id": "outsider", "party_id": "X", "alive": true, "hp": 45.0, "max_hp": 100.0, "mp": 35.0, "max_mp": 100.0, "distance": 0.0},
		{"id": "edge", "party_id": "P", "alive": true, "hp": 40.0, "max_hp": 100.0, "mp": 40.0, "max_mp": 100.0, "distance": 0.0}]


func _distancia(id: String) -> float:
	var d: Vector3 = markers[id].global_position - lumisan.global_position
	return Vector2(d.x, d.z).length()                      # sin escalas: el alcance de la regla es el que se ve


# ------------------------------------------------------------------ cantos

func _start(song: StringName) -> void:
	for row in candidates:
		row.distance = _distancia(str(row.id))
	var r: Dictionary = state.cast(song, "owner", "P", candidates)
	if not r.accepted:
		golpes.text = "Todavía no: %s" % str(r.reason).replace("_", " ")
		return
	selected = song
	demo_age = 0.0
	stage_attack_sent = false
	auto_move_stage = 0
	if attacks.pending.is_empty() and locomotion == &"flotar":      # quieto, además hace su gesto; en movimiento solo canta
		gesture_remaining = 0.85
		lumisan.anima(song, 0.1)
	effects.start_song(song, lumisan, SongLogic.RANGE, SongLogic.DURATION + 0.15)
	lumisan.cantar(song, SongLogic.DURATION)
	song_sound.stream = load("res://sonidos/%s.wav" % song)
	song_sound.play()
	pulse_sound.stream = load("res://sonidos/pulso_%s.wav" % String(song).get_slice("_", 1))
	_apply(r, true)
	print("CANTO ", song, " reciben=", r.speed_ids, " cura inicial=", r.heal)


func _apply(r: Dictionary, inicial := false) -> void:
	var van := []
	for row in candidates:
		var id := str(row.id)
		if r.heal.has(id):
			row.hp += float(r.heal[id])
			van.append(id)
		if r.mana.has(id):
			row.mp += float(r.mana[id])
			van.append(id)
	speed_ids = r.speed_ids
	if speed_ids.has("owner"):
		purple_seen = true
	if selected == &"canto_morado" and (r.pulses > 0 or inicial):
		van = speed_ids.duplicate()
	for id in van:
		effects.pulse_at(markers[id].global_position, markers[id])
	if r.pulses > 0 or (inicial and selected == &"canto_verde"):
		pulse_sound.play()
		print("PULSO ", selected, " #", state.next_tick - 1, " dueño hp=", candidates[0].hp, " mp=", candidates[0].mp, " velocidad=", r.speed_multiplier)


func _marcar_pies() -> void:
	if state.active == &"":
		return
	var van := []
	for row in state._eligible(candidates):
		van.append(markers[str(row.id)])
	effects.set_recipients(van)


# ------------------------------------------------------------------ ataques

func _targets() -> Array:
	var r := []
	for id in ["close", "ranged"]:
		r.append({"id": id, "hostile": true, "alive": float(enemy_hp[id]) > 0.0, "distance": _distancia(id)})
	return r


func _attack(id: StringName) -> void:
	var a_quien := "close" if id == &"coletazo" else "ranged"
	for t in _targets():
		if t.id != a_quien:
			continue
		var r: Dictionary = attacks.try_attack(id, t, 100.0, 120.0)
		if not r.accepted:
			golpes.text = "No se puede: %s" % str(r.reason).replace("_", " ")
			return
	attack_name = id
	gesture_remaining = 0.0
	attack_charged = false
	lumisan.anima(id, 0.09)
	attack_sound.stream = load("res://sonidos/anim_%s.wav" % id)
	attack_sound.play()
	print("ATAQUE ", id, " mientras canta ", state.active)


func _update_attack(delta: float) -> void:
	if not attacks.pending.is_empty():
		var m: Vector3 = markers["close" if attack_name == &"coletazo" else "ranged"].global_position - lumisan.global_position
		lumisan.rotation.y = lerp_angle(lumisan.rotation.y, atan2(m.x, m.z), 1.0 - exp(-9.0 * delta))
	else:
		lumisan.rotation.y = lerp_angle(lumisan.rotation.y, 0.0, 1.0 - exp(-3.0 * delta))
	if not attacks.pending.is_empty() and attack_name == &"proyectil_agua" and not attack_charged and float(attacks.pending.age) + delta >= 0.36:
		attack_charged = true
		attack_fx.play_effect(&"water_charge", lumisan.global_position, lumisan.global_basis.z, markers.ranged.global_position + Vector3.UP * 0.9, lumisan.cabeza)
	for e in attacks.advance(delta, _targets()):
		match e.type:
			"projectile":
				attack_fx.play_effect(&"bubble", lumisan.global_position, lumisan.global_basis.z, markers[str(e.target)].global_position + Vector3.UP * 0.9, lumisan.cabeza)
			"impact":
				var a := str(e.target)
				enemy_hp[a] = maxf(0.0, float(enemy_hp[a]) - float(e.raw_damage))
				if e.id == &"coletazo":
					attack_fx.play_effect(&"tail_swat", lumisan.global_position, lumisan.global_basis.z, markers[a].global_position)
					tail_during_aura = state.active != &""
				else:
					bubble_during_aura = state.active != &""
				golpes.text = "%s: %.0f de daño" % ["Coletazo" if e.id == &"coletazo" else "Burbuja", float(e.raw_damage)]
				print("PEGA ", e.id, " daño=", e.raw_damage, " mientras canta ", state.active)
			"miss":
				golpes.text = "Falló: el enemigo quedó fuera de alcance"
			"finish":
				attack_name = &""
				_play_locomotion()


# ------------------------------------------------------------------ movimiento

func _play_locomotion() -> void:
	if attacks.pending.is_empty() and clip < 0:
		lumisan.anima(locomotion, 0.18)


func _set_locomotion(cual: StringName) -> void:
	locomotion = cual
	clip = -1
	gesture_remaining = 0.0
	_play_locomotion()


func _movement(delta: float) -> void:
	if auto_demo and state.active != &"" and demo_age >= 2.68 and demo_age < 4.9:
		if auto_move_stage == 0:
			auto_move_stage = 1
			_set_locomotion(&"caminar" if selected == &"canto_azul" else &"volar")
		lumisan.position.x = 0.87 * sin(PI * clampf((demo_age - 2.68) / 2.22, 0.0, 1.0))
		if lumisan.anim.current_animation == &"volar":
			flight_during_aura = true
		if lumisan.anim.current_animation == &"caminar":
			walk_during_aura = true
	elif auto_demo and auto_move_stage == 1:
		auto_move_stage = 2
		lumisan.position.x = 0.0
		_set_locomotion(&"flotar")
	elif not auto_demo:
		var d := Vector3(Input.get_axis(&"ui_left", &"ui_right"), 0, Input.get_axis(&"ui_up", &"ui_down")).rotated(Vector3.UP, cam_giro)
		if d.length_squared() > 0.01 and attacks.pending.is_empty():
			if locomotion == &"flotar" or clip >= 0:
				_set_locomotion(&"volar")
			lumisan.position += d.normalized() * delta * (1.2 if locomotion == &"caminar" else 3.0)
			lumisan.rotation.y = lerp_angle(lumisan.rotation.y, atan2(d.x, d.z), 1.0 - exp(-10.0 * delta))


func _process(delta: float) -> void:
	if done or selected == &"":
		return
	demo_age += delta
	if gesture_remaining > 0.0:
		gesture_remaining -= delta
		if gesture_remaining <= 0.0:
			_play_locomotion()
	_update_attack(delta)
	_movement(delta)
	if auto_demo and not stage_attack_sent and demo_age >= 1.35:
		stage_attack_sent = true
		if selected == &"canto_verde":
			_attack(&"coletazo")
		elif selected == &"canto_azul":
			_attack(&"proyectil_agua")
	for row in candidates:
		row.distance = _distancia(str(row.id))
	if selected == &"canto_verde":
		var adentro: bool = float(candidates[3].distance) <= SongLogic.RANGE
		if adentro:
			edge_inside_seen = true
		elif edge_inside_seen:
			edge_outside_seen = true
	_apply(state.advance(delta, candidates))
	_marcar_pies()
	for s in SONGS:                                        # la punta de sus branquias dice si ese canto ya está listo
		lumisan.recarga(s, 1.0 - float(state.cooldowns[s]) / float(SongLogic.COOLDOWNS[s]))
	if selected == &"canto_morado" and speed_ids.has("owner"):
		angle += delta * 0.65 * SongLogic.SPEED
		var p := Vector3(cos(angle + 0.19), 0, sin(angle + 0.19)) * 2.81
		markers.owner.look_at(p * 2.0 - markers.owner.position, Vector3.UP, true)
		markers.owner.position = p + Vector3.UP * absf(sin(demo_age * 9.0)) * 0.10
	_camara()
	_numeros()
	if state.active == &"" and demo_age >= 6.9 and auto_demo:
		if auto_index < 2:
			auto_index += 1
			_start(SONGS[auto_index])
		elif test_once:
			await _comprobar()
		else:
			auto_demo = false


func _comprobar() -> void:
	done = true
	var bien := is_equal_approx(float(candidates[0].hp), 61.0) and is_equal_approx(float(candidates[0].mp), 52.0) and purple_seen
	bien = bien and is_equal_approx(float(candidates[2].hp), 45.0) and is_equal_approx(float(candidates[2].mp), 35.0)
	bien = bien and is_equal_approx(float(candidates[3].hp), 41.0) and edge_inside_seen and edge_outside_seen
	bien = bien and tail_during_aura and bubble_during_aura and flight_during_aura and walk_during_aura
	bien = bien and is_equal_approx(float(enemy_hp.close), 140.0) and is_equal_approx(float(enemy_hp.ranged), 80.0)
	effects.stop_song(true)
	attack_fx.clear_effects()
	for s in [song_sound, pulse_sound, attack_sound]:
		s.stop()
		s.stream = null
	await get_tree().create_timer(0.4).timeout
	print("COMPLETO · dueño HP=", candidates[0].hp, " MP=", candidates[0].mp, " · aliado del borde HP=", candidates[3].hp, " · enemigos ", enemy_hp, " · bien=", bien)
	if not bien:
		push_error("La demostración no dio lo esperado")
	get_tree().quit(0 if bien else 1)


# ------------------------------------------------------------------ letras y teclas

func _letras() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	for q in [[title, Vector2(28, 18), 38], [info, Vector2(28, 70), 19], [golpes, Vector2(28, 236), 19]]:
		q[0].position = q[1]
		q[0].add_theme_font_size_override("font_size", q[2])
		q[0].add_theme_constant_override("outline_size", 8)
		q[0].add_theme_color_override("font_outline_color", Color(0.12, 0.10, 0.18))
		c.add_child(q[0])
	var y := 132.0
	for q in [["owner", "Dueño"], ["ally", "Aliado"], ["edge", "Aliado en el borde"]]:
		var l := Label.new()
		l.text = q[1]
		l.position = Vector2(28, y)
		l.add_theme_font_size_override("font_size", 17)
		l.add_theme_constant_override("outline_size", 7)
		l.add_theme_color_override("font_outline_color", Color(0.12, 0.10, 0.18))
		c.add_child(l)
		barras[q[0]] = [_barra(c, Vector2(200, y + 3), Color("#43d681")), _barra(c, Vector2(200, y + 14), Color("#609cff"))]
		y += 33.0
	var fila := HBoxContainer.new()
	fila.position = Vector2(28, 660)
	fila.add_theme_constant_override("separation", 10)
	c.add_child(fila)
	for i in 3:
		var b := Button.new()
		b.text = "%d · %s" % [i + 1, TITLES[SONGS[i]]]
		b.custom_minimum_size = Vector2(190, 42)
		b.modulate = COLORS[SONGS[i]]
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_manual.bind(SONGS[i]))
		fila.add_child(b)
	for q in [["Q · Coletazo", _attack.bind(&"coletazo")], ["W · Burbuja", _attack.bind(&"proyectil_agua")], ["X · Animaciones", _otra], ["R · De nuevo", _reset]]:
		var b := Button.new()
		b.text = q[0]
		b.custom_minimum_size = Vector2(132, 42)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(q[1])
		fila.add_child(b)


func _barra(c: CanvasLayer, p: Vector2, col: Color) -> ColorRect:
	var f := ColorRect.new()
	f.color = Color(0.1, 0.1, 0.16, 0.6)
	f.position = p
	f.size = Vector2(170, 9)
	c.add_child(f)
	var b := ColorRect.new()
	b.color = col
	b.size = Vector2(0, 9)
	f.add_child(b)
	return b


func _numeros() -> void:
	title.text = TITLES[selected]
	title.modulate = COLORS[selected]
	var queda := maxf(0.0, SongLogic.DURATION - state.elapsed) if state.active != &"" else 0.0
	info.text = "Alcance 4 bloques · quedan %.1f s · el del borde está %s\n%s · flechas mueven · F reposo  V vuelo  C caminata · Z calidad %d" % [
			queda, "adentro" if float(candidates[3].distance) <= SongLogic.RANGE else "afuera", lumisan.anim.current_animation, calidad]
	for row in candidates:
		if barras.has(row.id):
			barras[row.id][0].size.x = 1.7 * float(row.hp)
			barras[row.id][1].size.x = 1.7 * float(row.mp)


func _manual(song: StringName) -> void:
	auto_demo = false
	_start(song)


func _otra() -> void:
	auto_demo = false
	var l: PackedStringArray = lumisan.anim.get_animation_list()
	clip = (clip + 1) % l.size()
	gesture_remaining = 0.0
	lumisan.anima(StringName(l[clip]))


func _reset() -> void:
	state = SongLogic.new()
	attacks = Attacks.new()
	enemy_hp = {"close": 200.0, "ranged": 200.0}
	attack_fx.clear_effects()
	effects.stop_song(true)
	lumisan.callar()
	attack_name = &""
	_vidas()
	for id in DONDE:
		markers[id].position = DONDE[id]
	markers.owner.look_at(Vector3.ZERO, Vector3.UP, true)
	lumisan.position = Vector3.ZERO
	angle = 0.0
	auto_index = 0
	auto_demo = true
	_set_locomotion(&"flotar")
	_start(SONGS[0])


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_1: _manual(SONGS[0])
			KEY_2: _manual(SONGS[1])
			KEY_3: _manual(SONGS[2])
			KEY_Q: _attack(&"coletazo")
			KEY_W: _attack(&"proyectil_agua")
			KEY_R: _reset()
			KEY_X: _otra()
			KEY_F, KEY_V, KEY_C:
				auto_demo = false
				_set_locomotion({KEY_F: &"flotar", KEY_V: &"volar", KEY_C: &"caminar"}[e.keycode])
			KEY_Z:
				calidad = (calidad + 1) % 4
				lumisan.poner_calidad(calidad)
				effects.calidad = calidad
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			arrastra = e.pressed
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_lejos = maxf(2.2, cam_lejos * 0.92)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_lejos = minf(22.0, cam_lejos * 1.08)
	elif e is InputEventMouseMotion and arrastra:
		cam_giro -= e.relative.x * 0.008
		cam_alto = clampf(cam_alto + e.relative.y * 0.006, 0.04, 1.45)
