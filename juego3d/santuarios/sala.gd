extends Node3D
## El lugar de un santuario, lejos del mapa (cada grupo tiene el suyo; el servidor da dónde): como en el WoW, tres
## arenas redondas en fila (hacia -z, cada SEP) unidas por dos pasillos. Puertas: "A<n>" a la salida de la arena n
## (se abre al caer su jefe) y "B<n>" a la entrada de la arena n + 1 (se abre al limpiar los esbirros del pasillo n).
## Hace de "mundo" para los monstruos y las habilidades: superficie plana y bordes (es_agua_o_lava).
## Es otro lugar: mientras se está adentro el mundo se esconde (santuarios.gd) y la sala trae su propio cielo
## (ambiente, para la cámara), su sol y unas islas de roca flotando alrededor.
## Coordenadas locales: el centro de la arena 1 en el suelo (y = 0).

const Lotes := preload("res://juego3d/santuarios/lotes.gd")
const RADIO := 15
const PASILLO := 16                # largo de cada pasillo (de borde a borde de las arenas)
const ANCHO := 7                   # ancho del pasillo
const SEP := 2 * RADIO + PASILLO   # de un centro de arena al siguiente
const ARENAS := 3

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

## Para el minimapa (juego/hud/mapa.gd dibuja alrededor de "sala" y marca su "enemigo"): uno por arena.
class Foco extends Node3D:
	var enemigo: Node3D

var enemigo: Node3D                # el jefe que toca (las baldosas se encienden bajo él)
var ambiente: Environment          # el cielo propio de la sala (santuarios.gd se lo pone a la cámara)
var elemento := "fuego"
var focos: Array[Foco] = []
var puertas := {}                  # "A1" -> {nodo, rejas: Node3D, cuerpo: StaticBody3D, abierta}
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
uniform float sep = 46.0;
uniform float ancho = 7.0;
uniform vec4 ondas[8];
varying vec3 local;
void vertex() { local = VERTEX + vec3(0.0, 0.0, -sep); }   // el plano está centrado en la arena 2
float pisable(vec2 c) {
	float a = 0.0;
	for (int n = 0; n < 3; n++) {
		a = max(a, 1.0 - smoothstep(radio_sala - 0.5, radio_sala + 0.3, length(c - vec2(0.0, -float(n) * sep))));
	}
	float pas = step(abs(c.x), ancho * 0.5) * step(c.y, -radio_sala + 0.5) * step(-2.0 * sep + radio_sala - 0.5, c.y);
	return max(a, pas);
}
void fragment() {
	vec2 p = local.xz;
	vec2 celda = floor(p + 0.5);
	vec2 dentro = abs(p - celda);
	float baldosa = 1.0 - smoothstep(0.40, 0.47, max(dentro.x, dentro.y));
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
	luz = clamp(luz, 0.0, 1.4) * baldosa * pisable(celda);
	ALBEDO = color * luz;
	ALPHA = 1.0;
}
"""


static func centro_arena(n: int) -> Vector3:
	return Vector3(0, 0, -(n - 1) * SEP)


## ¿Se puede pisar este punto local? margen: cuánto antes del borde (los monstruos se quedan más adentro).
func pisable(x: float, z: float, margen := 0.3) -> bool:
	for n in range(1, ARENAS + 1):
		if Vector2(x, z - centro_arena(n).z).length() <= RADIO - margen:
			return true
	for n in range(1, ARENAS):
		var z0 := -(n - 1) * SEP - RADIO + 0.5          # borde norte de la arena n
		var z1 := -n * SEP + RADIO - 0.5                # borde sur de la arena n + 1
		if absf(x) <= ANCHO * 0.5 - margen and z <= z0 and z >= z1:
			# el pasillo solo se pisa con sus dos puertas abiertas (los monstruos no lo cruzan antes)
			return bool(puertas.get("A%d" % n, {}).get("abierta", false))
	return false


func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


func superficie(_c: Vector2i) -> float:
	return global_position.y


func es_agua_o_lava(c: Vector2i) -> bool:
	return not pisable(c.x + 0.5 - global_position.x, c.y + 0.5 - global_position.z, 1.2)


func construir(s: Dictionary) -> void:
	elemento = str(s.get("elemento", "fuego"))
	var p: Array = PALETA.get(elemento, PALETA["fuego"])
	var fondo := Color(p[0])
	var piedra := Color(p[1])
	var acento := Color(p[2])
	var brillo := Color(p[3])
	var l := Lotes.new()
	for n in range(1, ARENAS + 1):
		_arena(l, n, fondo, piedra, acento, brillo)
	for n in range(1, ARENAS):
		_pasillo(l, n, fondo, piedra, acento, brillo)
	l.volcar(self)
	for n in range(1, ARENAS):
		_puerta("A%d" % n, -(n - 1) * SEP - RADIO - 0.2, acento, brillo)
		_puerta("B%d" % n, -n * SEP + RADIO + 0.2, acento, brillo)
	for n in range(1, ARENAS + 1):
		var f := Foco.new()
		f.position = centro_arena(n)
		add_child(f)
		focos.append(f)
		var luz := OmniLight3D.new()
		luz.position = centro_arena(n) + Vector3(0, 9, 0)
		luz.omni_range = 30
		luz.light_energy = 1.5
		luz.light_color = brillo.lerp(Color.WHITE, 0.55)
		add_child(luz)
		for k in 2:
			var a := PI / 4 + k * PI
			var l2 := OmniLight3D.new()
			l2.position = centro_arena(n) + Vector3(cos(a) * 11, 3, sin(a) * 11)
			l2.omni_range = 12
			l2.light_energy = 1.2
			l2.light_color = brillo
			add_child(l2)
		_motas(brillo, centro_arena(n))
	_brillo_suelo(brillo)
	_cielo(brillo)
	_islas(fondo, piedra, brillo)


## Una arena: losas en círculos con dos anillos de runas, el muro de rocas con columnas (abierto donde llegan los
## pasillos) y sus colisiones. La última (el jefe final) lleva más runas.
func _arena(l: Lotes, n: int, fondo: Color, piedra: Color, acento: Color, brillo: Color) -> void:
	var c := centro_arena(n)
	l.mover(c.x, 0, c.z)
	l.pieza(0, -0.3, 0, 2 * RADIO + 9, 0.4, 2 * RADIO + 9, fondo.darkened(0.2))
	for x in range(-RADIO, RADIO + 1):
		for z in range(-RADIO, RADIO + 1):
			var r := Vector2(x, z).length()
			if r > RADIO + 0.5:
				continue
			var col := piedra.lerp(fondo, clampf(r / RADIO, 0.0, 1.0) * 0.6)
			if (x * 5 + z * 3) % 7 == 0:
				col = col.lightened(0.07)
			l.pieza(x, -0.1, z, 0.97, 0.2, 0.97, col)
			if absf(r - 6.0) < 0.5 or absf(r - 11.5) < 0.5:
				l.pieza(x, 0.01, z, 0.7, 0.03, 0.7, acento, absf(r - 6.0) < 0.5)
	for i in 6 * n:
		var a := i * TAU / (6 * n)
		l.pieza(cos(a) * 9.0, 0.03, sin(a) * 9.0, 0.5, 0.04, 0.5, brillo, true, a + PI / 4)
	l.solido(0, -0.5, 0, 2 * RADIO + 6, 1, 2 * RADIO + 6)
	for i in 40:
		var a := i * TAU / 40.0
		var r := RADIO + 1.6
		var x := cos(a) * r
		var z := sin(a) * r
		if absf(x) < ANCHO * 0.5 + 1.3 and ((z < 0.0 and n < ARENAS) or (z > 0.0 and n > 1)):
			continue                                      # hueco del pasillo
		var alto := 6.0 + float((i * 7 + n) % 5) * 1.3 + (2.0 if n == ARENAS else 0.0)
		l.mover(c.x + x, 0, c.z + z, -a - PI / 2)
		l.pieza(0, alto / 2, 0, 2.8, alto, 2.2, fondo.lerp(piedra, 0.25 + 0.1 * (i % 3)))
		l.pieza(0, alto + 0.15, 0, 3.0, 0.3, 2.4, acento.darkened(0.3))
		l.solido(0, 9, 0, 2.8, 18, 2.2)
		if i % 5 == 0:
			_columna(l, alto, acento, brillo)
		_adorno(l, i, alto, piedra, acento, brillo)


## El pasillo tras la arena n: losas, muros con faroles del elemento y arcos en las dos puertas.
func _pasillo(l: Lotes, n: int, fondo: Color, piedra: Color, acento: Color, brillo: Color) -> void:
	var z0 := -(n - 1) * SEP - RADIO + 1.0
	var z1 := -n * SEP + RADIO - 1.0
	var medio := (z0 + z1) * 0.5
	var largo := z0 - z1
	l.mover(0, 0, medio)
	l.pieza(0, -0.3, 0, ANCHO + 6, 0.4, largo + 2, fondo.darkened(0.2))
	l.solido(0, -0.5, 0, ANCHO + 4, 1, largo + 2)
	for x in range(-int(ANCHO / 2), int(ANCHO / 2) + 1):
		for z in range(-int(largo / 2), int(largo / 2) + 1):
			var col := piedra.lerp(fondo, 0.35)
			if x == 0:
				col = acento.darkened(0.25)
			l.pieza(x, -0.1, z, 0.97, 0.2, 0.97, col)
	for lado in [-1, 1]:
		var x: float = lado * (ANCHO * 0.5 + 0.7)
		l.solido(x, 6, 0, 1.4, 12, largo + 2)
		var k := 0
		for z in range(-int(largo / 2), int(largo / 2) + 1, 2):
			var alto := 5.0 + float((k * 3 + n) % 3) * 0.8
			l.pieza(x, alto / 2, z, 1.4, alto, 2.0, fondo.lerp(piedra, 0.3 + 0.08 * (k % 2)))
			l.pieza(x, alto + 0.12, z, 1.6, 0.24, 2.1, acento.darkened(0.3))
			if k % 2 == 0:
				l.pieza(x - lado * 0.75, 2.6, z, 0.22, 0.9, 0.5, brillo, true)
			k += 1
	for k in 2:
		var luz := OmniLight3D.new()
		luz.position = Vector3(0, 3, medio + (k - 0.5) * largo * 0.5)
		luz.omni_range = 10
		luz.light_energy = 1.3
		luz.light_color = brillo
		add_child(luz)


## Una puerta: arco fijo y rejas de luz que bajan al abrirse (con su colisión).
func _puerta(nombre: String, z: float, acento: Color, brillo: Color) -> void:
	var nodo := Node3D.new()
	nodo.position = Vector3(0, 0, z)
	add_child(nodo)
	var l := Lotes.new()
	for lado in [-1, 1]:
		l.pieza(lado * (ANCHO * 0.5 + 0.6), 3.5, 0, 1.4, 7.0, 1.6, acento.darkened(0.45))
		l.pieza(lado * (ANCHO * 0.5 + 0.6), 7.1, 0, 1.6, 0.3, 1.8, brillo, true)
	l.pieza(0, 7.6, 0, ANCHO + 3.0, 1.0, 1.6, acento.darkened(0.35))
	l.pieza(0, 7.6, 0.82, 1.0, 0.6, 0.06, brillo, true, 0, PI / 4)
	l.volcar(nodo)
	var rejas := Node3D.new()
	nodo.add_child(rejas)
	var lr := Lotes.new()
	for i in 9:
		lr.pieza(-ANCHO * 0.5 + 0.35 + i * (ANCHO - 0.7) / 8.0, 3.4, 0, 0.18, 6.6, 0.18, brillo, true)
	for y in [1.2, 3.6, 6.0]:
		lr.pieza(0, y, 0, ANCHO, 0.14, 0.14, brillo.lerp(Color.WHITE, 0.3), true)
	lr.volcar(rejas, false)
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(ANCHO, 8, 0.8)
	forma.shape = caja
	forma.position.y = 4
	cuerpo.add_child(forma)
	nodo.add_child(cuerpo)
	puertas[nombre] = {"nodo": nodo, "rejas": rejas, "cuerpo": cuerpo, "abierta": false}


## Abre (o cierra) una puerta. suave: las rejas bajan al suelo con sonido; si no, al tiro (al entrar a mitad).
func poner_puerta(nombre: String, abierta: bool, suave := true) -> void:
	var p: Dictionary = puertas.get(nombre, {})
	if p.is_empty() or bool(p.abierta) == abierta:
		return
	p.abierta = abierta
	var cuerpo: StaticBody3D = p.cuerpo
	if abierta:
		cuerpo.process_mode = Node.PROCESS_MODE_DISABLED
		cuerpo.get_child(0).disabled = true
	else:
		cuerpo.process_mode = Node.PROCESS_MODE_INHERIT
		cuerpo.get_child(0).disabled = false
	var rejas: Node3D = p.rejas
	var y := -7.0 if abierta else 0.0
	if suave:
		var tw := rejas.create_tween()
		tw.tween_property(rejas, "position:y", y, 1.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		preload("res://juego3d/audio/son.gd").ef("hab_cargar", rejas.global_position, -2.0, 0.6)
	else:
		rejas.position.y = y
	rejas.visible = true
	if abierta:
		get_tree().create_timer(1.5 if suave else 0.0).timeout.connect(func(): if is_instance_valid(rejas) and bool(p.abierta): rejas.visible = false)


func _brillo_suelo(brillo: Color) -> void:
	var sh := Shader.new()
	sh.code = SH_SUELO
	_mat_suelo = ShaderMaterial.new()
	_mat_suelo.shader = sh
	_mat_suelo.set_shader_parameter("color", brillo)
	_mat_suelo.set_shader_parameter("radio_sala", float(RADIO))
	_mat_suelo.set_shader_parameter("sep", float(SEP))
	_mat_suelo.set_shader_parameter("ancho", float(ANCHO))
	_ondas.resize(ONDAS)
	_mat_suelo.set_shader_parameter("ondas", _ondas)
	var plano := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2(2 * RADIO + 2, 2 * SEP + 2 * RADIO + 2)
	plano.mesh = m
	plano.material_override = _mat_suelo
	plano.position = Vector3(0, 0.025, -SEP)
	plano.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plano.extra_cull_margin = 4.0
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
	for i in 22:
		var a := i * TAU / 22.0 + 0.3 * sin(i * 2.3)
		var r := 44.0 + float((i * 13) % 5) * 8.0
		var y := -6.0 + float((i * 7) % 6) * 4.0
		var t := 3.0 + float((i * 5) % 4) * 1.6
		l.mover(cos(a) * r * 0.75, y, -SEP + sin(a) * r * 1.6, a)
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


## Motas del elemento que flotan por una arena.
func _motas(color: Color, centro: Vector3) -> void:
	var p := CPUParticles3D.new()
	p.position = centro + Vector3(0, 0.5, 0)
	p.amount = 70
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
