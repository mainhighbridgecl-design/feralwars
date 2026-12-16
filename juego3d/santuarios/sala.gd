extends Node3D
## El santuario de un grupo, lejos del mapa (cada grupo tiene el suyo; el servidor da dónde). Del tamaño de una
## mazmorra del WoW: el plano de santuarios.json ("plano": piezas, puertas, arenas, tramos) es un recorrido de unos
## 600 bloques con salas, pasillos con curvas y tres arenas de jefe. Se arma sobre una grilla de 1 bloque: losas
## donde se pisa, muros de roca en el borde (con colisión), puertas de rejas de luz ("E<n>" entrada a la arena n,
## "S<n>" su salida) y adornos del elemento.
## Hace de "mundo" para los monstruos y las habilidades: superficie plana y bordes (es_agua_o_lava).
## Es otro lugar: mientras se está adentro el mundo se esconde (santuarios.gd) y el santuario trae su propio cielo
## (ambiente, para la cámara), su sol y unas islas de roca flotando alrededor.
## Coordenadas locales: las del plano (el centro de la sala de entrada en el suelo, y = 0).

const Lotes := preload("res://juego3d/santuarios/lotes.gd")
const ANCHO_PUERTA := 7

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

## Para el minimapa (juego/hud/mapa.gd dibuja alrededor de "sala" y marca su "enemigo"): santuarios.gd lo pone
## donde está el jugador.
class Foco extends Node3D:
	var enemigo: Node3D

var enemigo: Node3D                # el jefe que toca (las baldosas se encienden bajo él)
var ambiente: Environment          # el cielo propio (santuarios.gd se lo pone a la cámara)
var elemento := "fuego"
var plano := {}
var foco: Foco
var puertas := {}                  # "E1" -> {nodo, rejas: Node3D, cuerpo: StaticBody3D, abierta}
var _t := 0.0
# grilla: 1 = se pisa, 2 = se pisa y es arena; _cerradas: celdas tapadas por una puerta cerrada
var _origen := Vector2i.ZERO
var _tam := Vector2i.ONE
var _grilla := PackedByteArray()
var _cerradas := {}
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
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 color : source_color = vec3(1.0, 0.6, 0.2);
uniform vec2 jefe = vec2(0.0);
uniform float radio_jefe = 2.5;
uniform float tiempo = 0.0;
uniform vec2 centro_plano = vec2(0.0);
uniform vec2 origen = vec2(0.0);
uniform vec2 tam = vec2(1.0);
uniform sampler2D mascara : filter_nearest;
uniform vec4 ondas[8];
varying vec3 local;
void vertex() { local = VERTEX + vec3(centro_plano.x, 0.0, centro_plano.y); }
void fragment() {
	vec2 p = local.xz;
	vec2 celda = floor(p + 0.5);
	vec2 dentro = abs(p - celda);
	float baldosa = 1.0 - smoothstep(0.40, 0.47, max(dentro.x, dentro.y));
	float pisa = texture(mascara, (floor(p) - origen + 0.5) / tam).r;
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
	luz = clamp(luz, 0.0, 1.4) * baldosa * step(0.5, pisa);
	ALBEDO = color * luz;
	ALPHA = 1.0;
}
"""


# ------------------------------------------------------------------ grilla y consultas

func _celda(x: int, z: int) -> int:
	var i := x - _origen.x
	var k := z - _origen.y
	if i < 0 or k < 0 or i >= _tam.x or k >= _tam.y:
		return 0
	return _grilla[k * _tam.x + i]


func _armar_grilla() -> void:
	var caja: Dictionary = plano.caja
	_origen = Vector2i(floori(float(caja.x0)) - 3, floori(float(caja.z0)) - 3)
	_tam = Vector2i(ceili(float(caja.x1)) + 3, ceili(float(caja.z1)) + 3) - _origen
	_grilla.resize(_tam.x * _tam.y)
	_grilla.fill(0)
	for q in plano.piezas:
		var arena := str(q.get("clase", "")) == "arena"
		var x0: float
		var x1: float
		var z0: float
		var z1: float
		if str(q.t) == "circ":
			x0 = float(q.x) - float(q.r)
			x1 = float(q.x) + float(q.r)
			z0 = float(q.z) - float(q.r)
			z1 = float(q.z) + float(q.r)
		else:
			x0 = float(q.x0)
			x1 = float(q.x1)
			z0 = float(q.z0)
			z1 = float(q.z1)
		for z in range(floori(z0), ceili(z1)):
			for x in range(floori(x0), ceili(x1)):
				var cx := x + 0.5
				var cz := z + 0.5
				var dentro := false
				if str(q.t) == "circ":
					dentro = Vector2(cx - float(q.x), cz - float(q.z)).length() <= float(q.r) - 0.3
				else:
					dentro = cx > x0 and cx < x1 and cz > z0 and cz < z1
				if dentro:
					var i := (z - _origen.y) * _tam.x + (x - _origen.x)
					_grilla[i] = maxi(_grilla[i], 2 if arena else 1)


## Una puerta cerrada tapa sus celdas (para los monstruos; al jugador lo para su colisión).
func _cerrar_celdas(x: float, z: float, cerrada: bool) -> void:
	for dx in range(-ANCHO_PUERTA, ANCHO_PUERTA + 1):
		for dz in range(-1, 1):
			var c := Vector2i(floori(x + dx * 0.5), floori(z) + dz)
			if cerrada:
				_cerradas[c] = true
			else:
				_cerradas.erase(c)


## ¿Se puede pisar este punto local? margen > 0: también hace falta piso a esa distancia (los monstruos se quedan
## más adentro).
func pisable(x: float, z: float, margen := 0.0) -> bool:
	for o in ([Vector2.ZERO] if margen <= 0.0 else [Vector2.ZERO, Vector2(margen, 0), Vector2(-margen, 0), Vector2(0, margen), Vector2(0, -margen)]):
		var c := Vector2i(floori(x + o.x), floori(z + o.y))
		if _celda(c.x, c.y) == 0 or _cerradas.has(c):
			return false
	return true


func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


func superficie(_c: Vector2i) -> float:
	return global_position.y


func es_agua_o_lava(c: Vector2i) -> bool:
	return not pisable(c.x + 0.5 - global_position.x, c.y + 0.5 - global_position.z, 0.9)


## Dónde empieza (local) la fase: el comienzo del tramo n o la entrada de la arena n.
func inicio(fase: String, n: int) -> Vector3:
	var p: Dictionary = plano.tramos[n - 1].inicio if fase == "tramo" else plano.arenas[n - 1].entrada
	return Vector3(float(p.x), 0, float(p.z))


# ------------------------------------------------------------------ armar

func construir(s: Dictionary) -> void:
	elemento = str(s.get("elemento", "fuego"))
	plano = s.plano
	var p: Array = PALETA.get(elemento, PALETA["fuego"])
	var fondo := Color(p[0])
	var piedra := Color(p[1])
	var acento := Color(p[2])
	var brillo := Color(p[3])
	_armar_grilla()
	var l := Lotes.new()
	_suelo(l, fondo, piedra, acento, brillo)
	_muros(l, fondo, piedra, acento, brillo)
	l.volcar(self)
	for q in plano.puertas:
		_puerta(str(q.id), float(q.x), float(q.z), acento, brillo)
	_luces(brillo)
	_brillo_suelo(brillo)
	_cielo(brillo)
	_islas(fondo, piedra, brillo)
	foco = Foco.new()
	add_child(foco)


## Losas en cada celda que se pisa (más claras en las arenas), runas en el centro de cada sala y anillos en las
## arenas, y el piso de colisión de cada pieza.
func _suelo(l: Lotes, fondo: Color, piedra: Color, acento: Color, brillo: Color) -> void:
	l.mover(0, 0, 0)
	for k in _tam.y:
		for i in _tam.x:
			var v := _grilla[k * _tam.x + i]
			if v == 0:
				continue
			var x := i + _origen.x
			var z := k + _origen.y
			var col := piedra.lerp(fondo, 0.15 if v == 2 else 0.4)
			if (x * 5 + z * 3) % 7 == 0:
				col = col.lightened(0.07)
			l.pieza(x + 0.5, -0.1, z + 0.5, 0.97, 0.2, 0.97, col)
	for q in plano.piezas:
		if str(q.t) == "circ":
			var r := float(q.r)
			l.mover(float(q.x), 0, float(q.z))
			l.solido(0, -0.5, 0, 2 * r + 4, 1, 2 * r + 4)
			for anillo in [r * 0.4, r * 0.78]:
				var n := int(anillo * 5)
				for i in n:
					var a := i * TAU / n
					l.pieza(cos(a) * anillo, 0.01, sin(a) * anillo, 0.6, 0.03, 0.6, acento, anillo < r * 0.5, a + PI / 4)
			for i in 6 * int(q.jefe):
				var a := i * TAU / (6 * int(q.jefe))
				l.pieza(cos(a) * r * 0.6, 0.03, sin(a) * r * 0.6, 0.5, 0.04, 0.5, brillo, true, a + PI / 4)
		else:
			var cx := (float(q.x0) + float(q.x1)) * 0.5
			var cz := (float(q.z0) + float(q.z1)) * 0.5
			l.mover(cx, 0, cz)
			l.solido(0, -0.5, 0, float(q.x1) - float(q.x0) + 4, 1, float(q.z1) - float(q.z0) + 4)
			if str(q.clase) != "pasillo":
				for i in 16:
					var a := i * TAU / 16
					l.pieza(cos(a) * 4.0, 0.01, sin(a) * 4.0, 0.55, 0.03, 0.55, acento, i % 4 == 0, a + PI / 4)
				l.pieza(0, 0.02, 0, 1.0, 0.04, 1.0, brillo, true, PI / 4)
			else:
				# la línea del medio del pasillo
				var largo := maxf(float(q.x1) - float(q.x0), float(q.z1) - float(q.z0))
				var a_lo_largo := (float(q.x1) - float(q.x0)) > (float(q.z1) - float(q.z0))
				for t in range(-int(largo / 2) + 1, int(largo / 2), 2):
					if a_lo_largo:
						l.pieza(t, 0.01, 0, 0.8, 0.03, 0.25, acento.darkened(0.2))
					else:
						l.pieza(0, 0.01, t, 0.25, 0.03, 0.8, acento.darkened(0.2))


## Muros: una roca en cada celda del borde (la que no se pisa y toca una que sí), de alto variable, con columnas y
## adornos del elemento hacia adentro. Colisión: tramos seguidos de cada fila en una sola caja.
func _muros(l: Lotes, fondo: Color, piedra: Color, acento: Color, brillo: Color) -> void:
	var borde := {}
	for k in _tam.y:
		for i in _tam.x:
			var x := i + _origen.x
			var z := k + _origen.y
			if _celda(x, z) != 0:
				continue
			var adentro := Vector2.ZERO
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if _celda(x + d.x, z + d.y) != 0:
					adentro += Vector2(d)
			if adentro != Vector2.ZERO:
				borde[Vector2i(x, z)] = adentro.normalized()
	var n := 0
	for c in borde:
		var dentro: Vector2 = borde[c]
		var x: int = c.x
		var z: int = c.y
		var h := 6.0 + float(posmod(x * 7 + z * 13, 5)) * 1.1
		var arena := false
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if _celda(x + d.x, z + d.y) == 2:
				arena = true
		if arena:
			h += 2.0
		# el marco mira hacia adentro con su -z
		var ang := atan2(-dentro.x, -dentro.y)
		l.mover(x + 0.5, 0, z + 0.5, ang)
		l.pieza(0, h / 2, 0.4, 1.05, h, 1.9, fondo.lerp(piedra, 0.22 + 0.08 * (n % 3)))
		l.pieza(0, h + 0.12, 0.4, 1.1, 0.24, 2.0, acento.darkened(0.3))
		if posmod(x * 3 + z * 5, 9) == 0:
			_columna(l, h, acento, brillo)
		if posmod(x + z * 2, 4) == 0:
			_adorno(l, n, h, piedra, acento, brillo)
		n += 1
	# colisión por filas
	l.mover(0, 0, 0)
	for k in _tam.y:
		var i := 0
		while i < _tam.x:
			if not borde.has(Vector2i(i + _origen.x, k + _origen.y)):
				i += 1
				continue
			var ini := i
			while i < _tam.x and borde.has(Vector2i(i + _origen.x, k + _origen.y)):
				i += 1
			l.solido((ini + i) * 0.5 + _origen.x, 8, k + _origen.y + 0.5, i - ini, 16, 1)


func _luces(brillo: Color) -> void:
	for q in plano.piezas:
		var clase := str(q.clase)
		if clase == "pasillo":
			continue
		var luz := OmniLight3D.new()
		if str(q.t) == "circ":
			luz.position = Vector3(float(q.x), 10, float(q.z))
			luz.omni_range = float(q.r) * 1.9
			luz.light_energy = 1.6
			luz.light_color = brillo.lerp(Color.WHITE, 0.5)
			_motas(brillo, Vector3(float(q.x), 0, float(q.z)), float(q.r))
		else:
			luz.position = Vector3((float(q.x0) + float(q.x1)) * 0.5, 6, (float(q.z0) + float(q.z1)) * 0.5)
			luz.omni_range = 18
			luz.light_energy = 1.2
			luz.light_color = brillo
		add_child(luz)


## Una puerta: arco fijo y rejas de luz que bajan al abrirse (con su colisión).
func _puerta(nombre: String, x: float, z: float, acento: Color, brillo: Color) -> void:
	var nodo := Node3D.new()
	nodo.position = Vector3(x, 0, z)
	add_child(nodo)
	var l := Lotes.new()
	for lado in [-1, 1]:
		l.pieza(lado * (ANCHO_PUERTA * 0.5 + 0.6), 3.5, 0, 1.4, 7.0, 1.6, acento.darkened(0.45))
		l.pieza(lado * (ANCHO_PUERTA * 0.5 + 0.6), 7.1, 0, 1.6, 0.3, 1.8, brillo, true)
	l.pieza(0, 7.6, 0, ANCHO_PUERTA + 3.0, 1.0, 1.6, acento.darkened(0.35))
	l.pieza(0, 7.6, 0.82, 1.0, 0.6, 0.06, brillo, true, 0, PI / 4)
	l.volcar(nodo)
	var rejas := Node3D.new()
	nodo.add_child(rejas)
	var lr := Lotes.new()
	for i in 9:
		lr.pieza(-ANCHO_PUERTA * 0.5 + 0.35 + i * (ANCHO_PUERTA - 0.7) / 8.0, 3.4, 0, 0.18, 6.6, 0.18, brillo, true)
	for y in [1.2, 3.6, 6.0]:
		lr.pieza(0, y, 0, ANCHO_PUERTA, 0.14, 0.14, brillo.lerp(Color.WHITE, 0.3), true)
	lr.volcar(rejas, false)
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(ANCHO_PUERTA, 8, 0.8)
	forma.shape = caja
	forma.position.y = 4
	cuerpo.add_child(forma)
	nodo.add_child(cuerpo)
	puertas[nombre] = {"nodo": nodo, "rejas": rejas, "cuerpo": cuerpo, "abierta": false}
	_cerrar_celdas(x, z, true)


## Abre (o cierra) una puerta. suave: las rejas bajan al suelo con sonido; si no, al tiro (al entrar a mitad).
func poner_puerta(nombre: String, abierta: bool, suave := true) -> void:
	var p: Dictionary = puertas.get(nombre, {})
	if p.is_empty() or bool(p.abierta) == abierta:
		return
	p.abierta = abierta
	_cerrar_celdas(p.nodo.position.x, p.nodo.position.z, not abierta)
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
	var img := Image.create(_tam.x, _tam.y, false, Image.FORMAT_R8)
	for k in _tam.y:
		for i in _tam.x:
			if _grilla[k * _tam.x + i] != 0:
				img.set_pixel(i, k, Color(1, 0, 0))
	var sh := Shader.new()
	sh.code = SH_SUELO
	_mat_suelo = ShaderMaterial.new()
	_mat_suelo.shader = sh
	var centro := Vector2(_origen) + Vector2(_tam) * 0.5
	_mat_suelo.set_shader_parameter("color", brillo)
	_mat_suelo.set_shader_parameter("mascara", ImageTexture.create_from_image(img))
	_mat_suelo.set_shader_parameter("origen", Vector2(_origen))
	_mat_suelo.set_shader_parameter("tam", Vector2(_tam))
	_mat_suelo.set_shader_parameter("centro_plano", centro)
	_ondas.resize(ONDAS)
	_mat_suelo.set_shader_parameter("ondas", _ondas)
	var plano_m := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2(_tam)
	plano_m.mesh = m
	plano_m.material_override = _mat_suelo
	plano_m.position = Vector3(centro.x, 0.025, centro.y)
	plano_m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plano_m)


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
	var centro := Vector2(_origen) + Vector2(_tam) * 0.5
	var rx := _tam.x * 0.5 + 30.0
	var rz := _tam.y * 0.5 + 30.0
	for i in 40:
		var a := i * TAU / 40.0 + 0.3 * sin(i * 2.3)
		var y := -6.0 + float((i * 7) % 6) * 4.0
		var t := 3.0 + float((i * 5) % 4) * 1.8
		var r := 1.0 + float((i * 13) % 5) * 0.12
		l.mover(centro.x + cos(a) * rx * r, y, centro.y + sin(a) * rz * r, a)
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
func _motas(color: Color, centro: Vector3, radio: float) -> void:
	var p := CPUParticles3D.new()
	p.position = centro + Vector3(0, 0.5, 0)
	p.amount = 70
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(radio - 1, 0.3, radio - 1)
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
