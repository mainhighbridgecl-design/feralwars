extends RefCounted
## Las esmeraldas que hace brotar el Dragón Esmeralda (dragon_esmeralda.gd): racimos que salen del piso, agujas que caen, el cristal que parte su aliento
## y el que tapa. Son prismas de seis caras con punta, cada cara con su tono; las pinta esmeralda.gdshader, el mismo del dragón. Las mallas se arman una
## sola vez y todo se borra solo.

const PINTA := preload("res://juego3d/materiales/esmeralda.gdshader")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Son := preload("res://juego3d/audio/son.gd")
const VERDE := Color(0.16, 1.0, 0.50)
const CLARO := Color(0.72, 1.0, 0.84)
const GEMA := Color(0.10, 0.74, 0.40)
const TONOS := [0.62, 0.78, 0.92, 1.06, 1.22, 0.84]
const TROZOS := [[0.0, Color(0.55, 1.0, 0.74, 1.0)], [0.35, Color(0.22, 0.95, 0.52, 1.0)], [1.0, Color(0.02, 0.45, 0.24, 0.0)]]
const BRILLO := [[0.0, Color(0.72, 1.0, 0.84, 0.0)], [0.15, Color(0.60, 1.0, 0.78, 1.0)], [0.6, Color(0.16, 0.95, 0.48, 0.8)], [1.0, Color(0.02, 0.45, 0.22, 0.0)]]
const POLVO := [[0.0, Color(0.50, 0.50, 0.47, 0.0)], [0.12, Color(0.52, 0.52, 0.48, 0.50)], [1.0, Color(0.60, 0.61, 0.57, 0.0)]]

static var _mat: ShaderMaterial = null
static var _mallas := {}


static func material() -> ShaderMaterial:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = PINTA
		_mat.set_shader_parameter("rim_color", Color(0.6, 1.0, 0.8))
	return _mat


## racimo (corona de siete, 1 de alto) · aguja (esquirla con dos puntas, 1 de largo hacia +Y) · prisma (uno grueso con cuatro al pie) · muro (tres anchos en fila)
static func malla(cual: String, k: int) -> ArrayMesh:
	var clave := "%s%d" % [cual, k]
	if not _mallas.has(clave):
		var azar := RandomNumberGenerator.new()
		azar.seed = 71 + k * 13 + cual.length()
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		match cual:
			"racimo":
				_cristal(st, azar, Vector3(0, -0.10, 0), Vector3(azar.randf_range(-0.12, 0.12), 1, azar.randf_range(-0.12, 0.12)), 0.17, 1.1)
				for i in 6:
					var a := TAU * (i + azar.randf_range(-0.3, 0.3)) / 6.0
					var l := azar.randf_range(0.36, 0.78)
					_cristal(st, azar, Vector3(cos(a) * 0.17, -0.10, sin(a) * 0.17), Vector3(cos(a) * azar.randf_range(0.35, 0.75), 1, sin(a) * azar.randf_range(0.35, 0.75)), l * 0.17, l)
			"prisma":
				_cristal(st, azar, Vector3(0, -0.08, 0), Vector3(-0.02, 1, 0.02), 0.20, 1.08, 0.24)
				for i in 4:
					var a := [0.6, 2.4, 3.9, 5.3][i] as float
					_cristal(st, azar, Vector3(sin(a) * 0.20, -0.06, cos(a) * 0.17), Vector3(sin(a) * 0.6, 1, cos(a) * 0.6), 0.065, 0.42)
			"muro":
				for i in 3:
					_cristal(st, azar, Vector3((i - 1) * 0.42 + azar.randf_range(-0.05, 0.05), -0.12, azar.randf_range(-0.1, 0.1)), Vector3((i - 1) * 0.16 + azar.randf_range(-0.08, 0.08), 1, azar.randf_range(-0.12, 0.12)),
							azar.randf_range(0.17, 0.23), azar.randf_range(0.72, 1.12), 0.30)
				for i in 3:
					_cristal(st, azar, Vector3(azar.randf_range(-0.6, 0.6), -0.1, 0.18), Vector3(azar.randf_range(-0.4, 0.4), 1, 0.5), 0.09, azar.randf_range(0.3, 0.5))
			_:                                             # aguja
				_cristal(st, azar, Vector3(0, 0.36, 0), Vector3.UP, 0.085, 0.64, 0.75)
				_cristal(st, azar, Vector3(0, 0.36, 0), Vector3.DOWN, 0.085, 0.36, 0.95)
		_mallas[clave] = st.commit()
	return _mallas[clave]


## Un prisma de seis caras, un poco más ancho al medio, con la punta tallada. Cada cara va con su tono.
static func _cristal(st: SurfaceTool, azar: RandomNumberGenerator, base: Vector3, dir: Vector3, r: float, largo: float, punta := 0.28) -> void:
	var y := dir.normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	var z := x.cross(y)
	var gira := azar.randf() * TAU
	var tonos := TONOS.duplicate()
	for i in 6:
		var j := azar.randi_range(i, 5)
		var q = tonos[i]
		tonos[i] = tonos[j]
		tonos[j] = q
	var cual := azar.randf()
	var tope := base + y * largo + (x * azar.randf_range(-0.3, 0.3) + z * azar.randf_range(-0.3, 0.3)) * r
	var anillos := [[0.0, 0.82], [1.0 - punta, 1.0]]
	var p := []
	for q in anillos:
		var fila := []
		for i in 6:
			var a := gira + TAU * i / 6.0
			fila.append(base + y * largo * float(q[0]) * (1.0 + (0.06 * sin(a * 2.0) if float(q[0]) > 0.0 else 0.0)) + (x * cos(a) + z * sin(a)) * r * float(q[1]))
		p.append(fila)
	for i in 6:
		var j := (i + 1) % 6
		var t := float(tonos[i])
		_cara(st, [p[0][i], p[1][i], p[1][j]], GEMA * t * 0.92, cual)
		_cara(st, [p[0][i], p[1][j], p[0][j]], GEMA * t * 0.80, cual)
		_cara(st, [p[1][i], tope, p[1][j]], (GEMA * t).lerp(Color(0.50, 0.95, 0.68), 0.30), cual)


static func _cara(st: SurfaceTool, v: Array, c: Color, cual: float) -> void:
	var n: Vector3 = (v[1] - v[0]).cross(v[2] - v[0]).normalized()
	for q in [v[0], v[2], v[1]]:
		st.set_normal(n)
		st.set_color(Color(c.r, c.g, c.b, 0.70))
		st.set_uv(Vector2(0.0, cual))
		st.add_vertex(q)


## Sale del piso de golpe, se queda y al final se quiebra (o se hunde, si es de los chicos).
class Brote extends MeshInstance3D:
	var alto := 1.0
	var ancho := 1.0
	var espera := 0.0
	var dura := 1.0
	var sale := 0.13
	var quiebra := true
	var inclina := Basis.IDENTITY
	var t := 0.0
	var _ido := false

	func _process(dt: float) -> void:
		t += dt
		var k := (t - espera) / sale
		if k <= 0.0:
			visible = false
			return
		visible = true
		var s := 1.0
		if k < 1.0:
			s = 1.0 - pow(1.0 - k, 3.0) * 1.0
		else:
			s = 1.0 + 0.10 * exp(-(k - 1.0) * 1.6) * sin((k - 1.0) * 3.0)
		var queda := espera + dura - t
		if queda < 0.0:
			if quiebra:
				if not _ido:
					_ido = true
					load("res://juego3d/combate/esmeraldas.gd").trozos(get_parent(), global_position + Vector3.UP * alto * 0.4, int(clampf(alto * 6.0, 4, 16)), alto * 1.6, 0.10 + 0.05 * alto)
				queue_free()
				return
			s *= 1.0 + queda / 0.22
			if s <= 0.02:
				queue_free()
				return
		basis = inclina * Basis.from_scale(Vector3(ancho * minf(1.0, 0.35 + 0.65 * s), maxf(0.01, alto * s), ancho * minf(1.0, 0.35 + 0.65 * s)))

	func quebrar() -> void:
		quiebra = true
		dura = t - espera


## Hace brotar uno. `inclina`: hacia dónde se acuesta. Devuelve el nodo por si hay que quebrarlo antes.
static func brota(padre: Node, donde: Vector3, alto: float, dura: float, d := {}) -> Brote:
	var q := Brote.new()
	q.mesh = malla(str(d.get("malla", "racimo")), int(d.get("cual", randi())) % 4)
	q.material_override = d.get("mat", material())
	q.alto = alto
	q.ancho = float(d.get("ancho", alto))
	q.dura = dura
	q.espera = float(d.get("espera", 0.0))
	q.quiebra = bool(d.get("quiebra", false))
	q.sale = float(d.get("sale", 0.13))
	var hacia: Vector3 = d.get("inclina", Vector3.ZERO)
	var gira := Basis(Vector3.UP, float(d.get("gira", randf() * TAU)))
	if hacia.length() > 0.01:
		gira = Basis(Vector3.UP.cross(hacia).normalized(), atan(hacia.length())) * gira
	q.inclina = gira
	q.visible = false
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.position = donde
	padre.add_child(q)
	q.global_position = donde
	return q


## Aguja que cae del cielo y queda clavada un momento.
class Aguja extends MeshInstance3D:
	var desde := Vector3.ZERO
	var hasta := Vector3.ZERO
	var espera := 0.0
	var cae := 0.26
	var queda := 1.1
	var largo := 2.8
	var t := 0.0
	var _cinta: Node3D = null

	func _ready() -> void:
		var y := (desde - hasta).normalized()
		var x := y.cross(Vector3.FORWARD).normalized()
		global_transform = Transform3D(Basis(x, y, x.cross(y)) * Basis.from_scale(Vector3(largo, largo, largo)), desde)
		visible = false

	func _process(dt: float) -> void:
		t += dt
		if t < espera:
			return
		visible = true
		var k := (t - espera) / cae
		global_position = desde.lerp(hasta, minf(1.0, k))
		if k > 1.0 + queda / cae:
			load("res://juego3d/combate/esmeraldas.gd").trozos(get_parent(), global_position + Vector3.UP * largo * 0.4, 7, 2.6, 0.16)
			queue_free()


static func aguja(padre: Node, donde: Vector3, espera: float, d := {}) -> Aguja:
	var q := Aguja.new()
	q.mesh = malla("aguja", randi() % 4)
	q.material_override = d.get("mat", material())
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.largo = float(d.get("largo", 2.8))
	q.cae = float(d.get("cae", 0.26))
	q.queda = float(d.get("queda", 1.1))
	q.espera = maxf(0.0, espera - q.cae)
	q.hasta = donde + Vector3.DOWN * q.largo * 0.16
	q.desde = q.hasta + (Vector3(-0.10, 1.0, -0.16)).normalized() * 15.0
	padre.add_child(q)
	return q


## Trozos de esmeralda que saltan y caen.
static func trozos(padre: Node, donde: Vector3, n: int, vel := 4.0, tam := 0.16, dir := Vector3.UP, abre := 75.0) -> void:
	Luz.soltar(padre, donde, {"tex": "destello", "tapa": 0.55, "n": n, "vida": 0.75, "r": 0.25, "abre": abre, "dir": dir, "vel": [vel * 0.45, vel * 1.2], "freno": 0.6,
			"grav": Vector3(0, -11, 0), "tam": [tam, tam * 2.1], "curva": "baja", "gira": 420.0, "color": TROZOS})


## Polvo de la roca que se parte.
static func polvareda(padre: Node, donde: Vector3, n: int, r: float, tam := 1.0) -> void:
	Luz.soltar(padre, donde + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": n, "vida": 1.25, "forma": "anillo", "hueco": 0.2, "r": r * 0.5, "afuera": true, "alza": 0.45, "vel": [r * 0.6, r * 1.8],
			"freno": 3.0, "grav": Vector3(0, 0.6, 0), "tam": [0.7 * tam, 1.6 * tam], "curva": "crece", "gira": 25.0, "color": POLVO})


static func chispas(padre: Node, donde: Vector3, n: int, vel := 5.0, d := {}) -> void:
	var q := {"tex": "chispa", "n": n, "vida": 0.6, "r": 0.3, "abre": 80.0, "vel": [vel * 0.3, vel], "freno": 2.6, "grav": Vector3(0, -4, 0), "tam": [0.10, 0.30], "curva": "brilla", "color": BRILLO}
	q.merge(d, true)
	Luz.soltar(padre, donde, q)
