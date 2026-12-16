extends Node3D
## La sala de un santuario: una arena redonda con el estilo de su elemento, lejos del mapa (cada grupo tiene la
## suya; el servidor da el lugar). Hace de "mundo" para el jefe y las habilidades: superficie plana y bordes.
## Coordenadas locales: el centro de la arena en el suelo (y = 0).
## Es otro lugar: mientras se está adentro el mundo se esconde (santuarios.gd) y la sala trae su propio cielo
## (ambiente, para la cámara), su sol y unas islas de roca flotando alrededor.

const Lotes := preload("res://juego3d/santuarios/lotes.gd")
const RADIO := 15

## cielo arriba, horizonte y niebla de cada elemento
const CIELO := {
	"fuego": ["3a0c08", "d0461c", "6a2010"],
	"agua": ["06142c", "3f8cc4", "1d4a70"],
	"naturaleza": ["0c2412", "7fb455", "2e5a2a"],
	"electrico": ["0e0a24", "6c5fd0", "2a2a5a"],
	"luz": ["8a6a30", "ffe7a8", "c9a868"],
	"oscuridad": ["07020f", "5a2a8a", "1e0f30"],
}

## fondo, piedra, acento, brillo de cada elemento
const PALETA := {
	"fuego": ["2a1714", "5b2c22", "c9572a", "ff9a2e"],
	"agua": ["14263a", "3d6f8f", "9fd8f0", "7fe8ff"],
	"naturaleza": ["1d2a17", "4a5e33", "86a34e", "c8ff6a"],
	"electrico": ["191c2e", "3c4370", "8f9ad8", "ffe23c"],
	"luz": ["4a4030", "b8a77e", "f3e2a8", "fff2b0"],
	"oscuridad": ["120d1c", "3a2a4e", "7a52a8", "c86eff"],
}

var enemigo: Node3D
var ambiente: Environment          # el cielo propio de la sala (santuarios.gd se lo pone a la cámara)
var elemento := "fuego"
var _t := 0.0
## Baldosas que se encienden bajo el jefe: un círculo fijo donde está y ondas que salen de cada paso, de adentro
## hacia afuera (shader sobre el suelo; las ondas se anotan en _process al moverse el jefe).
const ONDAS := 8
const PASO_ONDA := 1.1             # bloques que camina el jefe entre una onda y la siguiente
var _mat_suelo: ShaderMaterial
var _ondas := PackedVector4Array()   # x, z (locales), momento en que nació, fuerza
var _onda_i := 0
var _ultimo_paso := Vector3.INF

const SH_SUELO := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
uniform vec3 color : source_color = vec3(1.0, 0.6, 0.2);
uniform vec2 jefe = vec2(0.0);
uniform float radio_jefe = 2.5;
uniform float tiempo = 0.0;
uniform float radio_sala = 15.0;
uniform vec4 ondas[8];
varying vec3 local;
void vertex() { local = VERTEX; }
void fragment() {
	vec2 p = local.xz;
	vec2 celda = floor(p + 0.5);
	vec2 dentro = abs(p - celda);
	float baldosa = 1.0 - smoothstep(0.40, 0.47, max(dentro.x, dentro.y));
	float fuera = 1.0 - smoothstep(radio_sala - 0.5, radio_sala + 0.3, length(celda));
	float luz = 0.0;
	float dj = length(celda - jefe);
	luz += (1.0 - smoothstep(radio_jefe * 0.6, radio_jefe + 0.6, dj)) * (0.55 + 0.15 * sin(tiempo * 4.0 - dj * 1.5));
	for (int i = 0; i < 8; i++) {
		vec4 o = ondas[i];
		float edad = tiempo - o.z;
		if (o.w <= 0.0 || edad < 0.0 || edad > 1.6) continue;
		float r = radio_jefe * 0.5 + edad * 6.5;
		float d = length(celda - o.xy);
		float anillo = 1.0 - smoothstep(0.0, 1.1, abs(d - r));
		luz += anillo * o.w * (1.0 - edad / 1.6);
	}
	luz = clamp(luz, 0.0, 1.4) * baldosa * fuera;
	ALBEDO = color * luz;
	ALPHA = 1.0;
}
"""


func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


func superficie(_c: Vector2i) -> float:
	return global_position.y


func es_agua_o_lava(c: Vector2i) -> bool:
	return Vector2(c.x + 0.5 - global_position.x, c.y + 0.5 - global_position.z).length() > RADIO - 1.2


func construir(s: Dictionary, numero: int) -> void:
	elemento = str(s.get("elemento", "fuego"))
	var p: Array = PALETA.get(elemento, PALETA["fuego"])
	var fondo := Color(p[0])
	var piedra := Color(p[1])
	var acento := Color(p[2])
	var brillo := Color(p[3])
	var l := Lotes.new()
	# suelo: losas en círculos, más oscuras hacia el borde, con un anillo de runas
	l.mover(0, 0, 0)
	l.pieza(0, -0.3, 0, 2 * RADIO + 9, 0.4, 2 * RADIO + 9, fondo.darkened(0.2))
	for x in range(-RADIO, RADIO + 1):
		for z in range(-RADIO, RADIO + 1):
			var r := Vector2(x, z).length()
			if r > RADIO + 0.5:
				continue
			var c := piedra.lerp(fondo, clampf(r / RADIO, 0.0, 1.0) * 0.6)
			if (x * 5 + z * 3) % 7 == 0:
				c = c.lightened(0.07)
			l.pieza(x, -0.1, z, 0.97, 0.2, 0.97, c)
			if absf(r - 6.0) < 0.5 or absf(r - 11.5) < 0.5:
				l.pieza(x, 0.01, z, 0.7, 0.03, 0.7, acento, absf(r - 6.0) < 0.5)
	for i in 6 * numero:
		var a := i * TAU / (6 * numero)
		l.pieza(cos(a) * 9.0, 0.03, sin(a) * 9.0, 0.5, 0.04, 0.5, brillo, true, a + PI / 4)
	l.solido(0, -0.5, 0, 2 * RADIO + 6, 1, 2 * RADIO + 6)
	# muro: columnas y rocas alrededor (tapan el vacío) y una pared invisible
	for i in 40:
		var a := i * TAU / 40.0
		var alto := 6.0 + float((i * 7) % 5) * 1.3
		var r := RADIO + 1.6
		l.mover(cos(a) * r, 0, sin(a) * r, -a - PI / 2)
		l.pieza(0, alto / 2, 0, 2.8, alto, 2.2, fondo.lerp(piedra, 0.25 + 0.1 * (i % 3)))
		l.pieza(0, alto + 0.15, 0, 3.0, 0.3, 2.4, acento.darkened(0.3))
		if i % 5 == 0:
			_columna(l, alto, acento, brillo)
		_adorno(l, i, alto, piedra, acento, brillo)
	l.mover(0, 0, 0)
	for k in 4:
		var a := k * PI / 2
		l.solido(cos(a) * (RADIO + 0.5), 8, sin(a) * (RADIO + 0.5), 1, 18, 2 * RADIO + 4, a)
	for i in 8:
		var a := i * TAU / 8 + PI / 8
		l.solido(cos(a) * (RADIO + 0.5), 8, sin(a) * (RADIO + 0.5), 1, 18, 14, a)
	l.volcar(self)
	# luz del elemento y una más blanca arriba
	var luz := OmniLight3D.new()
	luz.position = Vector3(0, 9, 0)
	luz.omni_range = 30
	luz.light_energy = 1.5
	luz.light_color = brillo.lerp(Color.WHITE, 0.55)
	add_child(luz)
	for k in 3:
		var a := k * TAU / 3
		var l2 := OmniLight3D.new()
		l2.position = Vector3(cos(a) * 11, 3, sin(a) * 11)
		l2.omni_range = 12
		l2.light_energy = 1.2
		l2.light_color = brillo
		add_child(l2)
	_motas(brillo)
	_brillo_suelo(brillo)
	_cielo(brillo)
	_islas(fondo, piedra, brillo)


func _brillo_suelo(brillo: Color) -> void:
	var sh := Shader.new()
	sh.code = SH_SUELO
	_mat_suelo = ShaderMaterial.new()
	_mat_suelo.shader = sh
	_mat_suelo.set_shader_parameter("color", brillo)
	_mat_suelo.set_shader_parameter("radio_sala", float(RADIO))
	_ondas.resize(ONDAS)
	_mat_suelo.set_shader_parameter("ondas", _ondas)
	var plano := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2.ONE * (2 * RADIO + 2)
	plano.mesh = m
	plano.material_override = _mat_suelo
	plano.position.y = 0.025
	plano.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plano)


func _process(delta: float) -> void:
	_t += delta
	if _mat_suelo == null:
		return
	_mat_suelo.set_shader_parameter("tiempo", _t)
	var vivo: bool = is_instance_valid(enemigo) and float(enemigo.get("vida")) > 0.0
	if not vivo:
		_mat_suelo.set_shader_parameter("radio_jefe", 0.0)
		return
	var p := to_local(enemigo.global_position)
	var r := float(enemigo.get("radio")) if enemigo.get("radio") != null else 1.5
	_mat_suelo.set_shader_parameter("jefe", Vector2(p.x, p.z))
	_mat_suelo.set_shader_parameter("radio_jefe", r)
	if _ultimo_paso == Vector3.INF:
		_ultimo_paso = p
	if Vector2(p.x - _ultimo_paso.x, p.z - _ultimo_paso.z).length() >= PASO_ONDA:
		_ultimo_paso = p
		_ondas[_onda_i] = Vector4(p.x, p.z, _t, 1.0)
		_onda_i = (_onda_i + 1) % ONDAS
		_mat_suelo.set_shader_parameter("ondas", _ondas)


## Cielo, niebla y luz propios: así la sala es otro lugar, no un rincón del mapa.
func _cielo(brillo: Color) -> void:
	var c: Array = CIELO.get(elemento, CIELO["fuego"])
	var arriba := Color(c[0])
	var horizonte := Color(c[1])
	var niebla := Color(c[2])
	var mat := ProceduralSkyMaterial.new()
	mat.sky_top_color = arriba
	mat.sky_horizon_color = horizonte
	mat.ground_horizon_color = horizonte.darkened(0.3)
	mat.ground_bottom_color = arriba.darkened(0.5)
	mat.sun_angle_max = 30.0
	var cielo := Sky.new()
	cielo.sky_material = mat
	ambiente = Environment.new()
	ambiente.background_mode = Environment.BG_SKY
	ambiente.sky = cielo
	ambiente.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.ambient_light_color = brillo.lerp(Color.WHITE, 0.6)
	ambiente.ambient_light_energy = 0.6
	ambiente.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	ambiente.fog_enabled = true
	ambiente.fog_light_color = niebla
	ambiente.fog_density = 0.006
	ambiente.glow_enabled = true
	ambiente.glow_intensity = 0.7
	ambiente.glow_bloom = 0.08
	var sol := DirectionalLight3D.new()
	sol.rotation = Vector3(deg_to_rad(-55), deg_to_rad(35), 0)
	sol.light_color = brillo.lerp(Color.WHITE, 0.7)
	sol.light_energy = 0.9
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 60.0
	add_child(sol)


## Islas de roca flotando lejos, con la base encendida del color del elemento.
func _islas(fondo: Color, piedra: Color, brillo: Color) -> void:
	var l := Lotes.new()
	for i in 16:
		var a := i * TAU / 16.0 + 0.3 * sin(i * 2.3)
		var r := 34.0 + float((i * 13) % 5) * 7.0
		var y := -6.0 + float((i * 7) % 6) * 4.0
		var t := 3.0 + float((i * 5) % 4) * 1.5
		l.mover(cos(a) * r, y, sin(a) * r, a)
		for k in 4:
			var w := t * (1.0 - k * 0.22)
			l.pieza(0, -k * t * 0.45, 0, w * 1.6, t * 0.5, w * 1.3, fondo.lerp(piedra, 0.4 - k * 0.1))
		l.pieza(0, -1.9 * t, 0, t * 0.35, t * 0.35, t * 0.35, brillo, true, 0, PI / 4)
		l.pieza(0, t * 0.28, 0, t * 1.5, 0.12, t * 1.2, piedra.lightened(0.1))
	l.volcar(self, false)


## Una columna con un cristal que brilla arriba.
func _columna(l: Lotes, alto: float, acento: Color, brillo: Color) -> void:
	l.pieza(0, alto + 1.4, 0, 1.0, 2.6, 1.0, acento.darkened(0.2))
	l.pieza(0, alto + 3.1, 0, 0.8, 0.8, 0.8, brillo, true, PI / 4, PI / 4)


## Lo propio de cada elemento, apoyado en el muro.
func _adorno(l: Lotes, i: int, alto: float, piedra: Color, acento: Color, brillo: Color) -> void:
	match elemento:
		"fuego":
			if i % 2 == 0:   # lava que cae del muro y corre por el borde
				l.pieza(0, alto * 0.5, -1.15, 0.6, alto, 0.1, brillo, true)
				l.pieza(0, 0.04, -1.8, 0.9, 0.06, 1.4, Color("ff6a1e"), true)
			else:
				l.pieza(0.6, 2.2, -1.5, 0.7, 4.4, 0.7, piedra.darkened(0.5), false, 0.3, 0.25)
		"agua":
			for k in 3:      # cristales de hielo
				l.pieza(-0.8 + k * 0.8, 1.2 + k * 0.6, -1.5, 0.5, 2.4 + k, 0.5, acento.lerp(Color.WHITE, 0.3), k == 1, 0.2 * k, 0.25 - 0.2 * k)
		"naturaleza":
			if i % 3 == 0:   # árbol
				l.pieza(0, 2.0, -1.8, 0.7, 4.0, 0.7, Color("5a3d24"))
				l.pieza(0, 4.6, -1.8, 3.0, 2.0, 3.0, acento)
				l.pieza(0, 5.8, -1.8, 2.0, 1.2, 2.0, acento.lightened(0.15))
			else:            # raíces y musgo
				l.pieza(0, 0.2, -1.6, 2.4, 0.4, 0.5, Color("5a3d24"), false, 0.4)
				l.pieza(0.4, 0.06, -2.0, 1.2, 0.1, 1.2, brillo.darkened(0.3))
		"electrico":
			if i % 2 == 0:   # torre con bobinas
				l.pieza(0, 2.5, -1.6, 0.5, 5.0, 0.5, piedra.darkened(0.3))
				for k in 3:
					l.pieza(0, 1.2 + k * 1.4, -1.6, 1.1, 0.15, 1.1, acento)
				l.pieza(0, 5.3, -1.6, 0.6, 0.6, 0.6, brillo, true, PI / 4, PI / 4)
		"luz":
			if i % 2 == 0:   # estandarte de oro
				l.pieza(0, alto * 0.55, -1.2, 1.6, alto * 0.7, 0.08, Color("f6e6b4"))
				l.pieza(0, alto * 0.55, -1.25, 0.4, 0.4, 0.06, brillo, true, 0, PI / 4)
		"oscuridad":
			if i % 2 == 1:   # obelisco con runa
				l.pieza(0, 2.5, -1.7, 0.9, 5.0, 0.9, Color("1a1226"))
				l.pieza(0, 3.0, -1.24, 0.3, 0.9, 0.05, brillo, true)
				l.pieza(0, 5.2, -1.7, 0.5, 0.6, 0.5, Color("1a1226"), false, PI / 4)


## Motas del elemento que flotan por la arena.
func _motas(color: Color) -> void:
	var p := CPUParticles3D.new()
	p.position = Vector3(0, 0.5, 0)
	p.amount = 90
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(RADIO - 1, 0.3, RADIO - 1)
	p.direction = Vector3.UP
	p.spread = 25.0
	p.gravity = Vector3(0, 0.25 if elemento != "agua" else -0.2, 0)
	p.initial_velocity_min = 0.1
	p.initial_velocity_max = 0.5
	p.scale_amount_min = 0.04
	p.scale_amount_max = 0.09
	var m := BoxMesh.new()
	m.size = Vector3.ONE
	p.mesh = m
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = color
	p.material_override = mat
	if elemento == "agua":
		p.position.y = 9.0
		p.direction = Vector3.DOWN
	add_child(p)
