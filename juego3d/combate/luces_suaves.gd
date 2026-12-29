extends RefCounted
## Efectos de luz con textura para las criaturas facetadas (León del Alba y las que vengan): fuego, humo, chispas, destellos,
## anillos y marcas en el suelo, cintas (estelas), haces y columnas. Es la versión para el juego de lo que dibujan los videos
## (herramientas/espectro_elementos/vfx.py). Todo se crea en `padre`, se anima solo y se borra solo.
## Medidas en bloques, tiempos en segundos. Texturas: arte/efectos/ (blancas; el color lo pone cada efecto).

const TEX := {
	"suave": preload("res://arte/efectos/suave.png"), "llama": preload("res://arte/efectos/llama.png"),
	"humo": preload("res://arte/efectos/humo.png"), "chispa": preload("res://arte/efectos/chispa.png"),
	"destello": preload("res://arte/efectos/destello.png"), "trazo": preload("res://arte/efectos/trazo.png"),
	"onda": preload("res://arte/efectos/onda.png"), "anillo": preload("res://arte/efectos/anillo.png"),
	"runas": preload("res://arte/efectos/runas.png"),
	"fogata": preload("res://arte/efectos/fogata.png"), "gotita": preload("res://arte/efectos/gotita.png"),
	"salpica": preload("res://arte/efectos/salpica.png"), "salpica2": preload("res://arte/efectos/salpica2.png"),
	"burbuja": preload("res://arte/efectos/burbuja.png"), "carril": preload("res://arte/efectos/carril.png"),
	"chorro": preload("res://arte/efectos/chorro.png"), "mancha": preload("res://arte/efectos/mancha.png"),
}
const PARTICULA := preload("res://juego3d/materiales/particula_luz.gdshader")
const PLANO := preload("res://juego3d/materiales/plano_luz.gdshader")
const LARGA := preload("res://juego3d/materiales/chispa_larga.gdshader")
const CINTA_LUZ := preload("res://juego3d/materiales/cinta_luz.gdshader")
const CINTA_FUEGO := preload("res://juego3d/materiales/cinta_fuego.gdshader")
const HAZ := preload("res://juego3d/materiales/haz_luz.gdshader")

## Rampas de color: [momento de su vida 0..1, color]
const FUEGO := [[0.0, Color(1.0, 0.86, 0.46, 0.0)], [0.10, Color(1.0, 0.78, 0.32, 0.85)], [0.35, Color(1.0, 0.44, 0.07, 0.80)],
	[0.70, Color(0.86, 0.16, 0.03, 0.55)], [1.0, Color(0.30, 0.04, 0.02, 0.0)]]
const FURIA := [[0.0, Color(1.0, 0.60, 0.40, 0.0)], [0.10, Color(1.0, 0.48, 0.24, 0.90)], [0.40, Color(1.0, 0.13, 0.05, 0.75)],
	[1.0, Color(0.35, 0.01, 0.02, 0.0)]]
const ORO := [[0.0, Color(1.0, 0.85, 0.45, 0.0)], [0.18, Color(1.0, 0.82, 0.40, 1.0)], [0.6, Color(1.0, 0.54, 0.12, 0.9)],
	[1.0, Color(0.8, 0.22, 0.03, 0.0)]]
const CHISPA := [[0.0, Color(1.0, 0.95, 0.75, 1.0)], [0.4, Color(1.0, 0.66, 0.20, 1.0)], [1.0, Color(0.8, 0.12, 0.02, 0.0)]]
const POLVO := [[0.0, Color(0.72, 0.60, 0.48, 0.0)], [0.12, Color(0.72, 0.60, 0.48, 0.42)], [1.0, Color(0.74, 0.64, 0.54, 0.0)]]
const HUMO := [[0.0, Color(0.16, 0.11, 0.10, 0.0)], [0.2, Color(0.17, 0.12, 0.11, 0.36)], [1.0, Color(0.30, 0.25, 0.24, 0.0)]]
## Agua (con tapa 1: es pintura). gotita, chorro y salpica ya traen su color, celeste con el borde de espuma: la rampa solo las tiñe apenas
const AGUA := [[0.0, Color(1, 1, 1, 0.0)], [0.08, Color(1, 1, 1, 0.95)], [0.6, Color(0.92, 0.98, 1.0, 0.85)], [1.0, Color(1, 1, 1, 0.0)]]
const ESPUMA := [[0.0, Color(0.90, 0.98, 1.0, 0.0)], [0.12, Color(0.90, 0.98, 1.0, 0.80)], [1.0, Color(0.96, 1.0, 1.0, 0.0)]]
const GOTA := [[0.0, Color(1, 1, 1, 1.0)], [0.85, Color(1, 1, 1, 0.9)], [1.0, Color(1, 1, 1, 0.0)]]
const BURBUJA := [[0.0, Color(0.86, 0.97, 1.0, 0.0)], [0.15, Color(0.86, 0.97, 1.0, 0.9)], [0.9, Color(0.86, 0.97, 1.0, 0.8)], [1.0, Color(1, 1, 1, 0.0)]]
const NIEBLA := [[0.0, Color(0.78, 0.92, 1.0, 0.0)], [0.25, Color(0.78, 0.92, 1.0, 0.30)], [1.0, Color(0.9, 0.97, 1.0, 0.0)]]
const LUZ_AGUA := [[0.0, Color(0.5, 0.9, 1.0, 0.0)], [0.2, Color(0.55, 0.92, 1.0, 0.95)], [1.0, Color(0.15, 0.55, 1.0, 0.0)]]

static var _mats := {}
static var _curvas := {}
static var _rampas := {}
static var _plano: QuadMesh = null
static var _suelo: PlaneMesh = null
static var _tubo: CylinderMesh = null


static func quad() -> QuadMesh:
	if _plano == null:
		_plano = QuadMesh.new()
	return _plano


static func _piso() -> PlaneMesh:
	if _suelo == null:
		_suelo = PlaneMesh.new()
		_suelo.size = Vector2(2, 2)
	return _suelo


static func _cilindro() -> CylinderMesh:
	if _tubo == null:
		_tubo = CylinderMesh.new()                      # radio 1, alto 1, sin tapas: se estira con la escala del nodo
		_tubo.top_radius = 1.0
		_tubo.bottom_radius = 1.0
		_tubo.height = 1.0
		_tubo.radial_segments = 20
		_tubo.rings = 1
		_tubo.cap_top = false
		_tubo.cap_bottom = false
	return _tubo


## Material de partícula: mira a la cámara y gira. tapa: 0 = pura luz (se suma) · 1 = pintura (humo, polvo). El fuego va en el
## medio: así se ve naranja también sobre la arena al sol, no blanco.
static func mat_particula(tex: String, tapa: float) -> ShaderMaterial:
	var k := "p_%s_%.2f" % [tex, tapa]
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = PARTICULA
		m.set_shader_parameter("textura", TEX[tex])
		m.set_shader_parameter("tapa", tapa)
		_mats[k] = m
	return _mats[k]


static func mat_larga(tex: String, largo: float, tapa := 0.35) -> ShaderMaterial:
	var k := "l_%s_%.1f_%.2f" % [tex, largo, tapa]
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = LARGA
		m.set_shader_parameter("textura", TEX[tex])
		m.set_shader_parameter("largo", largo)
		m.set_shader_parameter("tapa", tapa)
		_mats[k] = m
	return _mats[k]


## Material de una marca en el suelo o de un fogonazo (propio de cada uno, porque se anima su color).
static func _mat_plano(tex: String, color: Color, mira: bool, tapa: float) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = PLANO
	m.set_shader_parameter("textura", TEX[tex])
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("mira", mira)
	m.set_shader_parameter("tapa", tapa)
	return m


static func _alfa(m: ShaderMaterial, color: Color, a: float) -> void:
	m.set_shader_parameter("color", Color(color, a))


static func _curva(nombre: String) -> Curve:
	if _curvas.has(nombre):
		return _curvas[nombre]
	var puntos := {
		"llama": [[0.0, 0.45], [0.2, 1.0], [0.7, 0.75], [1.0, 0.2]], "crece": [[0.0, 0.35], [0.3, 0.85], [1.0, 1.5]],
		"baja": [[0.0, 1.0], [1.0, 0.1]], "brilla": [[0.0, 0.3], [0.2, 1.0], [0.8, 0.9], [1.0, 0.1]],
	}
	var c := Curve.new()
	c.max_value = 1.6
	for p in puntos.get(nombre, puntos["baja"]):
		c.add_point(Vector2(float(p[0]), float(p[1])))
	_curvas[nombre] = c
	return c


static func _rampa(r: Array) -> Gradient:
	var k := hash(r)
	if _rampas.has(k):
		return _rampas[k]
	var g := Gradient.new()
	var t := PackedFloat32Array()
	var c := PackedColorArray()
	for p in r:
		t.append(float(p[0]))
		c.append(p[1])
	g.offsets = t
	g.colors = c
	_rampas[k] = g
	return g


## Partículas que se cortan y se borran solas (sin temporizadores sueltos: si su padre desaparece, se van con él).
class Chorro extends CPUParticles3D:
	var corta := INF                                     # segundo en que deja de soltar
	var fin := INF                                       # segundo en que se borra
	var t := 0.0

	func _process(dt: float) -> void:
		t += dt
		if emitting and t >= corta:
			emitting = false
		if t >= fin:
			queue_free()

	## Deja de soltar ya; lo que está en el aire termina de apagarse.
	func apagar() -> void:
		emitting = false
		corta = t
		fin = t + lifetime * 1.3 + 0.1


## Suelta partículas. d (todo es opcional):
##   tex, tapa (0 luz .. 1 pintura), n, vida, dura (0 = de una vez; < 0 = para siempre), color (rampa), tam [min, max], curva
##   forma: punto · esfera · caja · anillo · bola (sobre la superficie) ; r (radio) o caja (Vector3)
##   dir, abre (grados), vel [min, max], afuera (true = la velocidad sale del centro hacia afuera; alza la inclina hacia arriba)
##   grav (Vector3), freno, gira, larga (> 0: se estira hacia donde va)
static func soltar(padre: Node, pos: Vector3, d: Dictionary) -> Chorro:
	var p := Chorro.new()
	var tam: Array = d.get("tam", [0.2, 0.4])
	var vel: Array = d.get("vel", [0.5, 1.5])
	var dura := float(d.get("dura", 0.0))
	var r := float(d.get("r", 0.2))
	p.amount = maxi(1, int(d.get("n", 20)))
	p.lifetime = maxf(0.05, float(d.get("vida", 0.6)))
	p.one_shot = dura == 0.0
	p.explosiveness = 0.95 if dura == 0.0 else 0.0
	p.lifetime_randomness = 0.25
	p.local_coords = false
	p.mesh = quad()
	var larga := float(d.get("larga", 0.0))
	if larga > 0.0:
		p.material_override = mat_larga(str(d.get("tex", "trazo")), larga, float(d.get("tapa", 0.35)))
		p.particle_flag_align_y = true
	else:
		p.material_override = mat_particula(str(d.get("tex", "suave")), float(d.get("tapa", 0.8 if str(d.get("tex", "")) == "llama" else 0.45)))
		p.angle_min = -180.0 if bool(d.get("rueda", true)) else 0.0
		p.angle_max = 180.0 if bool(d.get("rueda", true)) else 0.0
		p.angular_velocity_min = -float(d.get("gira", 60.0))
		p.angular_velocity_max = float(d.get("gira", 60.0))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.direction = d.get("dir", Vector3.UP)
	p.spread = float(d.get("abre", 30.0))
	p.initial_velocity_min = float(vel[0])
	p.initial_velocity_max = float(vel[1])
	p.gravity = d.get("grav", Vector3.ZERO)
	p.damping_min = float(d.get("freno", 0.0)) * 0.8
	p.damping_max = float(d.get("freno", 0.0)) * 1.2
	p.scale_amount_min = float(tam[0])
	p.scale_amount_max = float(tam[1])
	p.scale_amount_curve = _curva(str(d.get("curva", "baja")))
	p.color_ramp = _rampa(d.get("color", FUEGO))
	var forma := str(d.get("forma", "esfera"))
	if bool(d.get("afuera", false)):
		# puntos con su dirección: la velocidad (eje Z del emisor) sale por la normal de cada punto
		var pts := PackedVector3Array()
		var nor := PackedVector3Array()
		var alza := float(d.get("alza", 0.0))
		for i in 48:
			var v := Vector3.ZERO
			if forma == "anillo":
				var a := TAU * i / 48.0
				v = Vector3(cos(a), 0, sin(a))
			else:
				var y := 1.0 - 2.0 * (i + 0.5) / 48.0
				var g := i * 2.39996
				v = Vector3(cos(g) * sqrt(1.0 - y * y), y, sin(g) * sqrt(1.0 - y * y))
			pts.append(v * r)
			nor.append((v + Vector3.UP * alza).normalized())
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_DIRECTED_POINTS
		p.emission_points = pts
		p.emission_normals = nor
		p.direction = Vector3(0, 0, 1)
	else:
		match forma:
			"punto":
				p.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINT
			"caja":
				p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
				p.emission_box_extents = d.get("caja", Vector3.ONE * r)
			"bola":
				p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE_SURFACE
				p.emission_sphere_radius = r
			"anillo":
				p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
				p.emission_ring_axis = Vector3.UP
				p.emission_ring_radius = r
				p.emission_ring_inner_radius = r * float(d.get("hueco", 0.9))
				p.emission_ring_height = 0.1
			_:
				p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
				p.emission_sphere_radius = r
	# en su lugar ANTES de entrar al árbol: Godot suelta la primera tanda apenas entra (si no, todo nace en el centro del mapa)
	var n3 := padre as Node3D
	p.position = n3.global_transform.affine_inverse() * pos if n3 != null and n3.is_inside_tree() else pos
	p.emitting = true
	padre.add_child(p)
	p.reset_physics_interpolation()
	if dura >= 0.0:
		p.corta = dura if dura > 0.0 else INF
		p.fin = dura + p.lifetime * 1.3 + 0.2
	return p


## Igual que soltar, pero pegado a un nodo (un hueso): sale de donde esté mientras dura.
static func soltar_en(nodo: Node3D, desfase: Vector3, d: Dictionary) -> Chorro:
	return soltar(nodo, nodo.global_transform * desfase, d)


# ------------------------------------------------------------------ planos: anillos, marcas y destellos

## Onda que se abre en el suelo.
static func onda(padre: Node, pos: Vector3, r0: float, r1: float, dur: float, color: Color, tex := "onda") -> Node3D:
	var m := _mat_plano(tex, color, false, 0.75)
	var a := Kit.animado(padre, pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _piso()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var r := lerpf(r0, r1, 1.0 - pow(1.0 - f, 2.2))
		mi.scale = Vector3(r, 1.0, r)
		_alfa(m, color, color.a * (1.0 - f) * minf(1.0, f * 12.0))
	mi.scale = Vector3(r0, 1.0, r0)
	return a


## Marca que avisa dónde va a caer algo: aparece, gira y late hasta que cae.
static func marca(padre: Node, pos: Vector3, r: float, dur: float, color: Color, tex := "anillo", gira := 0.0) -> Node3D:
	var m := _mat_plano(tex, color, false, 0.75)
	var a := Kit.animado(padre, pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _piso()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	var t := [0.0]
	a.paso = func(_n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var sale := clampf(float(t[0]) / 0.22, 0.0, 1.0)
		var k := r * (1.0 + 0.35 * (1.0 - sale) * (1.0 - sale))
		mi.scale = Vector3(k, 1.0, k)
		mi.rotation.y += gira * dt
		_alfa(m, color, color.a * sale * (0.85 + 0.15 * sin(float(t[0]) * 16.0)) * minf(1.0, (1.0 - f) * 10.0))
	mi.scale = Vector3(r, 1.0, r)
	return a


## Franja en el suelo que se va llenando (por dónde va a correr).
static func franja(padre: Node, desde: Vector3, hasta: Vector3, ancho: float, dur: float, color: Color) -> Node3D:
	var m := _mat_plano("suave", color, false, 0.75)
	var a := Kit.animado(padre, desde.lerp(hasta, 0.5), dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _piso()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	var d := hasta - desde
	mi.rotation.y = atan2(d.x, d.z)
	var largo := d.length() * 0.62
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		mi.scale = Vector3(ancho, 1.0, largo * minf(1.0, 0.25 + f * 1.4))
		_alfa(m, color, color.a * minf(1.0, f * 5.0) * (0.75 + 0.25 * sin(f * 26.0)) * minf(1.0, (1.0 - f) * 8.0))
	return a


## Piso mojado, quemado...: aparece de golpe y se va secando.
static func mancha(padre: Node, pos: Vector3, r: float, dur: float, color: Color) -> Node3D:
	var m := _mat_plano("mancha", color, false, 1.0)
	var a := Kit.animado(padre, pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _piso()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.rotation.y = randf() * TAU
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var k := r * (0.55 + 0.45 * minf(1.0, f * 14.0))
		mi.scale = Vector3(k, 1.0, k)
		_alfa(m, color, color.a * minf(1.0, f * 20.0) * (1.0 - smoothstep(0.45, 1.0, f)))
	mi.scale = Vector3(r * 0.5, 1.0, r * 0.5)
	return a


## Aro parado en el aire, de frente a `dir`: lo que deja atrás algo que pasa muy rápido.
static func aro(padre: Node, pos: Vector3, dir: Vector3, r0: float, r1: float, dur: float, color: Color, tex := "onda", tapa := 0.35) -> Node3D:
	var m := _mat_plano(tex, color, false, tapa)
	var a := Kit.animado(padre, pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _piso()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	var y := dir.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
	var base := Basis(x, y, x.cross(y))
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var r := lerpf(r0, r1, 1.0 - pow(1.0 - f, 2.2))
		mi.basis = base * Basis.from_scale(Vector3(r, 1.0, r))
		_alfa(m, color, color.a * pow(1.0 - f, 1.5))
	mi.basis = base * Basis.from_scale(Vector3(r0, 1.0, r0))
	return a


## Fogonazo que mira a la cámara.
static func destello(padre: Node, pos: Vector3, tam: float, dur: float, color: Color, tex := "destello") -> Node3D:
	var m := _mat_plano(tex, color, true, 0.25)
	var a := Kit.animado(padre, pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = quad()
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		mi.scale = Vector3.ONE * tam * (0.55 + 0.45 * minf(1.0, f * 6.0))
		_alfa(m, color, color.a * (1.0 - f))
	mi.scale = Vector3.ONE * tam * 0.55
	return a


## Luz que se prende de golpe y se apaga.
static func relampago(padre: Node, pos: Vector3, color: Color, energia: float, alcance: float, dur: float) -> void:
	var a := Kit.animado(padre, pos, dur)
	var l := OmniLight3D.new()
	l.light_color = color
	l.light_energy = energia
	l.omni_range = alcance
	l.shadow_enabled = false
	a.add_child(l)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		l.light_energy = energia * (1.0 - f) * (1.0 - f)


# ------------------------------------------------------------------ haces y columnas

## Un haz entre dos puntos (los rayos de los ojos). Se mueve con apuntar().
class Haz extends Node3D:
	var malla := MeshInstance3D.new()
	var brillo := MeshInstance3D.new()

	func _init(color: Color, nucleo: Color) -> void:
		for q in [[malla, 0.9, 1.0], [brillo, 2.2, 0.5]]:
			var mi: MeshInstance3D = q[0]
			var m := ShaderMaterial.new()
			m.shader = HAZ
			m.set_shader_parameter("color", color)
			m.set_shader_parameter("nucleo", nucleo if mi == malla else color)
			m.set_shader_parameter("filo", q[1])
			m.set_shader_parameter("alfa", q[2])
			m.set_shader_parameter("vetas", 0.25)
			m.set_shader_parameter("corre", 14.0)
			mi.material_override = m
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 4.0
			add_child(mi)
		top_level = true

	func _ready() -> void:
		var tubo: CylinderMesh = load("res://juego3d/combate/luces_suaves.gd")._cilindro()
		malla.mesh = tubo
		brillo.mesh = tubo

	func apuntar(desde: Vector3, hasta: Vector3, ancho: float, fuerza := 1.0) -> void:
		var d := hasta - desde
		var largo := d.length()
		visible = largo > 0.05 and fuerza > 0.01
		if not visible:
			return
		var y := d / largo
		var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
		var base := Basis(x, y, x.cross(y))
		global_transform = Transform3D(base, desde + d * 0.5)
		malla.scale = Vector3(ancho, largo, ancho)
		brillo.scale = Vector3(ancho * 3.6, largo, ancho * 3.6)
		(malla.material_override as ShaderMaterial).set_shader_parameter("alfa", fuerza)
		(brillo.material_override as ShaderMaterial).set_shader_parameter("alfa", fuerza * 0.55)


## Columna de luz que cae del cielo: se abre de golpe, aguanta y se adelgaza hasta irse.
static func columna(padre: Node, pos: Vector3, r: float, alto: float, dur: float, color: Color, nucleo: Color) -> Node3D:
	var a := Kit.animado(padre, pos, dur)
	var capas := []
	for q in [[1.0, 1.1, 0.75, color, color], [0.62, 1.4, 0.8, color, nucleo], [0.30, 1.2, 1.0, nucleo, Color(1, 1, 1)]]:
		var m := ShaderMaterial.new()
		m.shader = HAZ
		m.set_shader_parameter("color", q[3])
		m.set_shader_parameter("nucleo", q[4])
		m.set_shader_parameter("filo", q[1])
		m.set_shader_parameter("vetas", 0.45)
		m.set_shader_parameter("corre", 9.0)
		m.set_shader_parameter("desvanece", 0.45)
		var mi := MeshInstance3D.new()
		mi.mesh = _cilindro()
		mi.material_override = m
		mi.position.y = alto * 0.5
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.add_child(mi)
		capas.append([mi, m, float(q[0]), float(q[2])])
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var w := 1.18 - 0.18 * clampf((t - 0.05) / 0.08, 0.0, 1.0) if t > 0.05 else lerpf(0.2, 1.18, t / 0.05)
		w *= 1.0 - pow(clampf((f - 0.62) / 0.38, 0.0, 1.0), 2.0)
		for c in capas:
			var ancho := r * float(c[2]) * w
			(c[0] as MeshInstance3D).scale = Vector3(maxf(0.01, ancho), alto, maxf(0.01, ancho))
			(c[1] as ShaderMaterial).set_shader_parameter("alfa", float(c[3]) * (1.0 - pow(clampf((f - 0.55) / 0.45, 0.0, 1.0), 1.5)))
	for c in capas:
		(c[0] as MeshInstance3D).scale = Vector3(0.01, alto, 0.01)
	return a


# ------------------------------------------------------------------ cintas

## Estela: recuerda por dónde pasó y dibuja una cinta que se desvanece. Con dos puntos (a, b) es una lámina entre los dos (la
## barrida de la cola); con uno solo, una cinta de `ancho` que mira a la cámara (ojos, garras, lanzas).
class Cinta extends MeshInstance3D:
	const PASOS := 3                                     # en cuántos pedacitos parte cada tramo para que la curva sea suave
	var dura := 0.3
	var ancho := 0.1
	var color := Color(1, 1, 1, 1)
	var sigue := true                                    # false: ya no agrega puntos; cuando se gasta, se borra
	var empuje := Vector3.ZERO                           # hacia dónde se corre la estela con el tiempo
	var punta := 0.0                                     # si es más de 0, también se afina adelante: en qué parte de su vida llega a su grosor
	var _p := []                                         # [segundo, a, b, color]
	var _t := 0.0
	var _im := ImmediateMesh.new()

	func _init(sombreador: Shader, segundos: float, grosor: float, c: Color) -> void:
		dura = segundos
		ancho = grosor
		color = c
		var m := ShaderMaterial.new()
		m.shader = sombreador
		material_override = m
		mesh = _im
		top_level = true
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		process_priority = 120

	func _ready() -> void:
		global_transform = Transform3D.IDENTITY

	func limpiar() -> void:
		_p.clear()

	## hace: hace cuántos segundos pasó por ahí (para meter puntos intermedios de algo que gira muy rápido).
	func agregar(a: Vector3, b := Vector3.INF, hace := 0.0) -> void:
		if not sigue:
			return
		_p.append([_t - hace, a, b, color])

	func _process(dt: float) -> void:
		_t += dt
		while not _p.is_empty() and _t - float(_p[0][0]) > dura:
			_p.pop_front()
		_im.clear_surfaces()
		var n := _p.size()
		if n < 2:
			if not sigue:
				queue_free()
			return
		var cam := get_viewport().get_camera_3d()
		var ojo := cam.global_position if cam != null else Vector3(0, 5, 10)
		_im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in range(n - 1, 0, -1):
			for k in PASOS:
				_tramo(i, float(k) / PASOS, n, ojo)
		_tramo(1, 1.0, n, ojo)
		_im.surface_end()

	## Un borde y el otro de la cinta entre el punto i y el anterior (f de 0 a 1), por una curva suave que pasa por todos.
	func _tramo(i: int, f: float, n: int, ojo: Vector3) -> void:
		var p0: Array = _p[mini(i + 1, n - 1)]
		var p1: Array = _p[i]
		var p2: Array = _p[i - 1]
		var p3: Array = _p[maxi(i - 2, 0)]
		var seg := lerpf(float(p1[0]), float(p2[0]), f)
		var edad := clampf((_t - seg) / dura, 0.0, 1.0)
		var lejos := empuje * (_t - seg)
		var a: Vector3 = (p1[1] as Vector3).cubic_interpolate(p2[1], p0[1], p3[1], f)
		var b: Vector3 = p1[2]
		if b == Vector3.INF:
			var va: Vector3 = p2[1] - p0[1]
			var vb: Vector3 = p3[1] - p1[1]
			var lado := va.lerp(vb, f).cross(ojo - a).normalized() * ancho * (1.0 - edad * 0.85) * (1.0 if punta <= 0.0 else smoothstep(0.0, punta, edad))
			b = a - lado
			a = a + lado
		else:
			b = b.cubic_interpolate(p2[2], p0[2], p3[2], f)
		var c: Color = (p1[3] as Color).lerp(p2[3], f)
		_im.surface_set_color(c)
		_im.surface_set_uv(Vector2(edad, 0.0))
		_im.surface_add_vertex(a + lejos)
		_im.surface_set_color(c)
		_im.surface_set_uv(Vector2(edad, 1.0))
		_im.surface_add_vertex(b + lejos)


static func cinta(padre: Node, fuego: bool, segundos: float, grosor: float, c: Color) -> Cinta:
	var q := Cinta.new(CINTA_FUEGO if fuego else CINTA_LUZ, segundos, grosor, c)
	padre.add_child(q)
	return q
