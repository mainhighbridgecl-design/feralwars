extends RefCounted
## El Siamés monje cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd), él y ella: los golpes de siempre y sus quince habilidades.
## Las llaman Recetas.dibujar y personaje_vivo.gd (_pegar), en la pantalla de cada uno. Los alcances, las áreas y el daño son los de habilidades.json.
##
## Es la misma cuenta que filmó su película (herramientas/siames_trucos.py): cada habilidad es una función que, dado el segundo, pone cada pieza en su lugar. Las piezas están en
## arte3d/vivos/gato_siames/efectos.glb. Todo sale de su templo: el elefante de sus puños, la naga de tres cabezas, el loto, los mil brazos de la estatua y las flores de su collar.
## Tres familias, un color para cada una: los puños son de oro, el viento es blanco y el chi es azul zafiro.
##
## Los segundos se cuentan desde que empieza el gesto. Las que pegan de cerca se dibujan recién a los 0,2 s (GolpeArma.PREPARA): por eso parten en 0,2.

const PIEZAS := "res://arte3d/vivos/gato_siames/efectos.glb"
const Yo := preload("res://juego3d/habilidades/recetas_siames.gd")        # la clase de adentro (Obra) solo alcanza las funciones de este archivo por su nombre
const HABILIDADES := ["rafaga_de_punos", "patada_voladora", "codazo", "cien_golpes", "puno_del_dragon", "torbellino", "paso_del_viento", "palmada_de_aire", "remolino", "tornado",
		"meditacion", "palma_interior", "toque_vital", "explosion_de_chi", "mil_palmas"]
const SALE := 0.2
const FUEGO := Color(1.0, 0.72, 0.28)
const AIRE := Color(0.86, 0.96, 1.0)
const CHI := Color(0.30, 0.58, 1.0)
const ARRIBA := Vector3.UP

const DE_BULTO := ["PunoL", "ZarpaL", "AireL", "Escama", "Hoj", "LotoL", "Copia"]        # brillan un poco, pero tienen que verse con sus colores y sus sombras

static var _mallas := {}


static func tiene(id: String, quien) -> bool:
	return id.begins_with("siames__") and id.get_slice("__", 1) in HABILIDADES and es_el(quien)


## Las habilidades del Monje son las mismas para todas las razas que pueden serlo: estas son solo para él.
static func es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).begins_with("gato_siames")


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ piezas

static func malla(nombre: String) -> Mesh:
	if _mallas.is_empty():
		var hechos := {}
		var g: Node = (load(PIEZAS) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			var m := mi.mesh
			if String(mi.name) in ["Polvo", "Nube"]:             # la tierra y las nubes
				m.surface_set_material(0, _humo(Color(0.80, 0.72, 0.60), 0.10) if mi.name == "Polvo" else _humo(Color(0.93, 0.97, 1.0), 0.30))
				_mallas[String(mi.name)] = m
				continue
			for i in m.get_surface_count():
				var suyo := m.surface_get_material(i) as StandardMaterial3D
				if not hechos.has(suyo.resource_name):
					hechos[suyo.resource_name] = _material(suyo)
				m.surface_set_material(i, hechos[suyo.resource_name])
			_mallas[String(mi.name)] = m
		g.free()
	return _mallas.get(nombre)


static func _humo(c: Color, propia: float) -> ShaderMaterial:
	var h := ShaderMaterial.new()
	h.shader = load("res://juego3d/materiales/humo_suave.gdshader")
	h.set_shader_parameter("tinte", Vector3(c.r, c.g, c.b))
	h.set_shader_parameter("propia", Vector3(c.r, c.g, c.b) * propia)
	return h


## Lo que es luz va sin sombra; las cintas y los haces dejan ver lo que hay detrás; lo demás (elefantes, manos, naga, flores) recibe la luz del lugar y suma la suya.
static func _material(de: StandardMaterial3D) -> Material:
	var luz := de.emission * de.emission_energy_multiplier if de.emission_enabled else Color.BLACK
	var n := de.resource_name
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	if de.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true                                 # la neblina le sumaría blanco a lo que es pura luz
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		m.vertex_color_use_as_albedo = false
		m.albedo_color = Color(de.emission.r, de.emission.g, de.emission.b, 0.08 if n.begins_with("Haz") else 0.17 if n == "Domo" else (0.30 if n == "CintaB" else 0.50))      # mezclado y no sumado: de día, sumado se ve blanco
	elif not n in DE_BULTO:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true
		m.vertex_color_use_as_albedo = false
		m.albedo_color = de.emission
	else:
		m.albedo_color = de.albedo_color
		m.roughness = de.roughness
		m.metallic_specular = 0.3
		m.emission_enabled = true
		m.emission = luz
	return m


static func suave(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func nace(u: float, a := 0.15, b := 0.35) -> float:
	return 0.0 if u <= 0.0 or u >= 1.0 else suave(u / a) * suave((1.0 - u) / b)


static func sale(u: float) -> float:
	return 1.0 - pow(1.0 - clampf(u, 0.0, 1.0), 3.0)


## Un número al azar entre a y b que siempre es el mismo para esos tres: así cada pieza sabe en todo momento dónde va.
static func azar(k: float, i: float, j := 0.0, a := 0.0, b := 1.0) -> float:
	return lerpf(a, b, fposmod(sin(k * 12.9898 + i * 78.233 + j * 37.719) * 43758.5453, 1.0))


static func lleva(d: Vector3) -> Basis:
	d = d.normalized()
	return Basis(Vector3.UP, PI) if d.z < -0.9999 else Basis(Quaternion(Vector3.BACK, d))


## Un aro o una medialuna acostados, puestos de cara a d.
static func de_cara(d: Vector3) -> Basis:
	d = d.normalized()
	return Basis(Vector3.RIGHT, PI) if d.y < -0.9999 else Basis(Quaternion(Vector3.UP, d))


## Mira hacia d sin torcerse: la cresta siempre para arriba.
static func derecho(d: Vector3) -> Basis:
	d = d.normalized()
	var s := Vector3.UP.cross(d).normalized()
	return Basis(s, d.cross(s), d)


static func rx(a: float) -> Basis: return Basis(Vector3.RIGHT, a)
static func ry(a: float) -> Basis: return Basis(Vector3.UP, a)
static func rz(a: float) -> Basis: return Basis(Vector3.BACK, a)
static func cara_a(d: Vector3) -> Basis: return Basis(Vector3.UP, atan2(d.x, d.z))


## Una habilidad andando: en cada cuadro llama a su función, que pone las piezas con pon(). Está parada donde se lanzó y mira (+Z) hacia donde se lanzó.
class Obra extends Node3D:
	var t := 0.0
	var dur := 1.0
	var ritmo := 1.0
	var paso: Callable
	var quien: Node3D = null
	var poco := false                       # calidad baja: la mitad de los adornos
	var ella := false                       # sus flores son orquídeas rosadas; las de él, caléndulas
	var _van := {}                          # malla -> [Transform3D...]
	var _mm := {}
	var _luz: OmniLight3D
	var _brillo := 0.0

	func _ready() -> void:
		_dibujar()

	func _process(dt: float) -> void:
		t += dt * ritmo
		if t >= dur:
			queue_free()
			return
		_dibujar()

	func _dibujar() -> void:
		for k in _van:
			(_van[k] as Array).clear()
		_brillo = 0.0
		paso.call(self, t)
		for k: String in _van:
			var l: Array = _van[k]
			if not _mm.has(k):
				_mm[k] = MultiMesh.new()
				_mm[k].transform_format = MultiMesh.TRANSFORM_3D
				_mm[k].mesh = Yo.malla(k)
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = _mm[k]
				mi.lod_bias = 128.0
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.custom_aabb = AABB(Vector3(-14, -4, -14), Vector3(28, 14, 28))
				add_child(mi)
			var mm: MultiMesh = _mm[k]
			if mm.instance_count < l.size():
				mm.instance_count = maxi(l.size(), mm.instance_count * 2)
			mm.visible_instance_count = l.size()
			for i in l.size():
				mm.set_instance_transform(i, l[i])
		if _luz != null:
			_luz.light_energy = _brillo
			_luz.visible = _brillo > 0.01

	func cuantos(n: int) -> int:
		return (n + 1) / 2 if poco else n

	func pon(nombre: String, lugar: Vector3, giro := Basis.IDENTITY, tam = 1.0) -> void:
		var e: Vector3 = tam if tam is Vector3 else Vector3.ONE * float(tam)
		if absf(e.x) < 0.002 or absf(e.y) < 0.002 or absf(e.z) < 0.002:
			return
		if not _van.has(nombre):
			_van[nombre] = []
		_van[nombre].append(Transform3D(giro * Basis.from_scale(e), lugar))

	## Una sola luz por habilidad: la más fuerte del cuadro.
	func alumbra(lugar: Vector3, color: Color, cuanto: float) -> void:
		if poco or cuanto <= _brillo:
			return
		if _luz == null:
			_luz = OmniLight3D.new()
			_luz.omni_range = 4.0
			add_child(_luz)
		_brillo = cuanto
		_luz.light_color = color
		_luz.position = lugar

	func corte(t0: float, x: Vector3, giro: Basis, e: float, malla_: String, dura := 0.24) -> void:
		var u := (t - t0) / dura
		if u >= 0.0 and u < 1.0:
			var alto := 1.0 if u < 0.35 else 1.0 - 0.55 * Yo.suave((u - 0.35) / 0.65)
			pon(malla_, x, giro, Vector3(1, alto, 1) * e * (0.82 + 0.26 * Yo.sale(u * 1.5)) * (1.0 if u < 0.6 else 1.0 - Yo.suave((u - 0.6) / 0.4) * 0.6))

	func golpe(tp: float, x: Vector3, k := 0, dest := "DestO", e := 0.6) -> void:
		var w := (t - tp) / 0.24
		pon(dest, x, Yo.rz(w + k), e * Yo.nace(w, 0.14, 0.7))

	func chispas(t0: float, x: Vector3, n := 8, e := 1.0, k := 0, malla_ := "ChispaO", v := 1.6, dura := 0.42) -> void:
		var w := t - t0
		if w <= 0.0 or w > dura * 1.2:
			return
		for i in cuantos(n):
			var T := dura * Yo.azar(k, i, 0, 0.6, 1.2)
			if w < T:
				var g := Yo.azar(k, i, 1, 0.0, TAU)
				var d := Vector3(cos(g), Yo.azar(k, i, 2, -0.2, 1.0), sin(g)).normalized()
				pon(malla_, x + d * v * Yo.azar(k, i, 3, 0.4, 1.0) * Yo.sale(w / T) * T * 1.6 - Vector3.UP * 2.4 * w * w, Yo.lleva(d) * Yo.rz(9.0 * w), e * Yo.nace(w / T, 0.08, 0.5))

	func humareda(t0: float, c: Vector3, n: int, r: float, dura: float, e := 0.30, k := 0, sube := 0.3) -> void:
		for i in cuantos(n):
			var u := (t - t0 - 0.012 * i) / (dura * Yo.azar(k, i, 0, 0.75, 1.15))
			var g := 2.4 * i + k
			if u > 0.0 and u < 1.0:
				pon("Polvo", c + Vector3(cos(g), 0, sin(g)) * r * Yo.azar(k, i, 1, 0.25, 1.0) * Yo.sale(u * 1.2) + Vector3.UP * (Yo.azar(k, i, 2, 0.0, 0.3) + sube * u),
						Yo.ry(g + u) * Yo.rx(0.5 * u), e * Yo.azar(k, i, 3, 0.65, 1.25) * Yo.nace(u, 0.14, 0.62))

	func terrones(t0: float, c: Vector3, n: int, v := 1.8, k := 0, h := 2.6) -> void:
		var w := t - t0
		if w <= 0.0 or w > 0.75:
			return
		for i in cuantos(n):
			var T := Yo.azar(k, i, 5, 0.4, 0.75)
			if w < T:
				var g := Yo.azar(k, i, 6, 0.0, TAU)
				var r := 0.2 + Yo.azar(k, i, 7, 0.3, 1.0) * v * w
				pon("Terron", c + Vector3(cos(g) * r, maxf(0.02, h * Yo.azar(k, i, 8, 0.4, 1.0) * w - 5.0 * w * w), sin(g) * r), Yo.ry(6.0 * w + i), Yo.azar(k, i, 9, 0.9, 2.0) * Yo.nace(w / T, 0.1, 0.5))

	## Un aro que se abre en el suelo.
	func onda(t0: float, c: Vector3, desde: float, hasta: float, malla_: String, dura := 0.5) -> void:
		var u := (t - t0) / dura
		if u > 0.0 and u < 1.0:
			pon(malla_, c + Vector3.UP * 0.03, Yo.ry(u), Vector3.ONE * (desde + (hasta - desde) * Yo.sale(u)) * Vector3(1, 1.0 - 0.6 * u, 1))

	## Un aro parado, de cara a d, que se abre (y avanza).
	func anillo(t0: float, c: Vector3, d: Vector3, desde: float, hasta: float, malla_: String, dura := 0.32, avanza := 0.0) -> void:
		var u := (t - t0) / dura
		if u > 0.0 and u < 1.0:
			pon(malla_, c + d * avanza * Yo.sale(u), Yo.de_cara(d) * Yo.ry(2.0 * u), Vector3.ONE * (desde + (hasta - desde) * Yo.sale(u)) * Vector3(1, 1.6 * (1.0 - 0.6 * u), 1))

	## Un elefantito de luz sale del puño y embiste.
	func puno(tp: float, a: Vector3, b: Vector3, k := 0, e := 1.0, T := 0.10) -> void:
		var u := (t - tp + T) / (T + 0.05)
		if u <= 0.0 or u >= 1.0 or a.distance_to(b) < 0.01:
			return
		var d := (b - a).normalized()
		var v := minf(1.0, u * (T + 0.05) / T)
		var x := a + (b - a) * v - d * 0.16
		pon("Puno", x, Yo.lleva(d) * Yo.rz(0.3 if k % 2 else -0.3), e * (0.55 + 0.55 * v) * (1.0 if u < 0.75 else 1.0 - Yo.suave((u - 0.75) / 0.25)))
		pon("EstO", x - d * 0.2, Yo.lleva(d), Vector3(3.0, 3.0, 0.35 + 0.55 * v) * e * Yo.nace(u, 0.1, 0.4))

	## Hebras de viento que giran. cono: cuánto más ancho arriba. mete: se van cerrando hacia el centro.
	func vientos(k: float, c: Vector3, R: float, H: float, n: int, vel := 5.0, e := 1.0, cono := 0.0, mete := 0.0) -> void:
		if k <= 0.01:
			return
		for i in cuantos(n):
			var u := fposmod(t * (0.9 if mete > 0.0 else 0.55) + float(i) / n, 1.0)
			var h := fposmod(i * 0.618, 1.0)
			var r := R * (1.0 - mete * u) * (1.0 - cono + cono * h) * (0.80 + 0.20 * fposmod(i * 0.37, 1.0))
			var al := Yo.nace(u, 0.2, 0.3)
			if al > 0.05:
				pon("Hebra%d" % (i % 3), c + Vector3.UP * (H * h + 0.05), Yo.ry(-(vel * t * (1.25 - 0.4 * h) + 2.4 * i)) * Yo.rx(0.10 * sin(3.0 * t + i)), Vector3(r, e * (0.25 + 0.95 * al), r) * (0.55 + 0.45 * k))

	func hoja(i: int) -> String:
		return "Hoja1" if i % 3 == 0 else ("Hoja2" if ella else "Hoja0")

	func hojas(k: float, c: Vector3, R: float, H: float, n: int, vel := 5.0, cono := 0.0, sube := 0.5) -> void:
		if k <= 0.01:
			return
		for i in cuantos(n):
			var u := fposmod(t * sube + float(i) / n, 1.0)
			var r := R * (1.0 - cono + cono * u) * Yo.azar(17, i, 0, 0.55, 1.08)
			var g := -(vel * t * Yo.azar(17, i, 1, 0.8, 1.15) + 2.4 * i)
			pon(hoja(i), c + Vector3(cos(g) * r, 0.15 + H * u + 0.12 * sin(4.0 * t + i), sin(g) * r), Yo.ry(1.0 - g) * Yo.rx(5.0 * t + i) * Yo.rz(3.0 * t), 1.35 * Yo.azar(17, i, 2, 0.8, 1.3) * k * Yo.nace(u, 0.12, 0.25))


## La obra ya puesta en el mundo. ts: en qué segundo parte.
static func obra(ctx: Dictionary, ts: float, dur: float, paso: Callable) -> Obra:
	var q: Node3D = ctx["quien"]
	return _obra_en(ctx["escena"], q.global_position, ctx["dir"], q, ts, dur, paso)


static func _obra_en(padre: Node, lugar: Vector3, dir: Vector3, q: Node3D, ts: float, dur: float, paso: Callable) -> Obra:
	var o := Obra.new()
	o.t = ts
	o.dur = dur
	o.paso = paso
	o.quien = q
	o.poco = _con_vivo(q) and int(q.vivo._calidad) >= 2
	o.ella = _con_vivo(q) and str(q.vivo.raza).ends_with("_hembra")
	o.position = lugar
	o.rotation.y = atan2(dir.x, dir.z)
	padre.add_child(o)
	return o


static func _con_vivo(q) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo)


static func _alto(o) -> float:
	var d = o.get("datos")
	return float(d["alto"]) if d is Dictionary and d.has("alto") else 1.9


static func _vale(o) -> bool:
	return o != null and is_instance_valid(o) and o is Node3D and o.is_inside_tree()


## El pecho del elegido, en las medidas de la obra y donde esté ahora. Si ya no está, donde se lo vio la última vez; si no había nadie, delante de él.
static func _pecho(ob: Obra, quien, antes: Array) -> Vector3:
	if _vale(quien):
		antes[0] = ob.to_local(quien.global_position + Vector3.UP * _alto(quien) * 0.58)
	return antes[0]


## Anota a cada uno al que le entra el golpe, y cuándo (lo avisa Lanzador._golpear_varios): [segundo, lugar del pecho, quién].
static func _anotar(ctx: Dictionary, o: Obra, lista: Array) -> void:
	ctx["al_golpe"] = func(a: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(a):
			lista.append([o.t, o.to_local(a.global_position + Vector3.UP * _alto(a) * 0.58), a])


static func _hacia(x: Vector3) -> Vector3:
	var d := Vector3(x.x, 0, x.z)
	return d.normalized() if d.length() > 0.05 else Vector3.BACK


static func _llegan(ob: Obra, hay: Array, dest: String, chispa: String, e: float, n: int, k := 0) -> void:
	for i in hay.size():
		ob.golpe(hay[i][0], hay[i][1], i, dest, e)
		ob.chispas(hay[i][0], hay[i][1], n, 1.0, k + 30 + i, chispa)


# ------------------------------------------------------------------ los golpes de siempre

## Los dos golpes del ataque básico (personaje_vivo.gd, _pegar), cada uno con su huella: el codo corta, el directo abre un aro, la rodilla empuja para arriba y el remate cae
## con el elefante. Llevan el color de la rareza de sus puños. ritmo: cuánto más rápido va el gesto que en 0,8 s.
static func basico(v: Node3D, q: Node3D, clip: String, ritmo: float) -> void:
	if int(v._calidad) >= 3 or not v.is_inside_tree() or q == null or not is_instance_valid(q) or q.get_parent() == null:
		return
	var r := str(v.equipo.get("arma", "superior"))
	var c := "G" if r == "legendario" else ("V" if r == "epico" else "O")
	var luna := "Luna" + c
	var dest := "Dest" + c
	var antes := [Vector3(0, 1.05, 1.15)]
	var o := _obra_en(q.get_parent(), q.global_position, v.global_transform.basis.z, q, 0.0, 0.95, func(ob: Obra, t: float) -> void:
		if is_instance_valid(v) and is_instance_valid(q):
			var z: Vector3 = v.global_transform.basis.z
			ob.global_position = q.global_position
			ob.rotation.y = atan2(z.x, z.z)
		var x: Vector3 = antes[0]
		var e = v.enemigo_cerca if is_instance_valid(v) else null
		if _vale(e):
			var p := ob.to_local(e.global_position + Vector3.UP * _alto(e) * 0.58)
			if Vector2(p.x, p.z).length() < 3.0 and p.z > 0.0:
				x = p
		var h := _hacia(x)
		var F := cara_a(h)
		var b := x * Vector3(1, 0, 1)
		if clip == "Ataque2":
			var u := (t - 0.135) / 0.24
			if u > 0.0 and u < 1.0:
				for j in 3:
					ob.pon("EstO", x + F * Vector3(0.18 * (j - 1), -0.35 + 0.75 * sale(u), -0.1), lleva(ARRIBA), Vector3(2.2, 2.2, 0.6) * nace(u, 0.12, 0.5))
			ob.corte(0.465, x - h * 0.22, F * rz(1.5) * rx(0.3), 0.62, luna)
		elif clip == "Ataque3":
			ob.anillo(0.145, x, h, 0.12, 0.60, "OndaO", 0.24, 0.5)
			var u := (t - 0.36) / 0.30
			if u > 0.0 and u < 1.0:
				var w := minf(1.0, u / 0.45)
				ob.pon("Puno", x + ARRIBA * 1.15 * (1.0 - w * w) - h * 0.15, F * rx(1.0 * (1.0 - w) + 0.35), 1.25 * suave(u / 0.12) * (1.0 - suave((u - 0.72) / 0.28)))
			ob.onda(0.50, b, 0.2, 1.05, "OndaO", 0.42)
			if _vale(e):
				ob.terrones(0.50, b, 7, 1.6, 7, 2.2)
		else:
			ob.corte(0.115, x - h * 0.25, F * rz(-0.2) * rx(PI / 2.0 - 0.2), 0.55, luna)
			ob.anillo(0.496, x, h, 0.15, 0.66, "OndaO", 0.26, 0.5)
		if _vale(e):
			ob.golpe(0.145, x, 0, dest, 0.48)
			ob.golpe(0.496, x, 1, dest, 1.0 if clip == "Ataque3" else 0.62)
			ob.chispas(0.15, x, 4, 0.8, 5)
			ob.chispas(0.50, x, 12 if clip == "Ataque3" else 6, 1.0, 6))
	o.ritmo = ritmo


# ------------------------------------------------------------------ Puños

## Cinco golpes distintos: los puños dejan un elefantito de oro; los codos, un tajo.
func rafaga_de_punos(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var n := int(ctx["mec"].get("golpes", 5))
	var cada := float(ctx["mec"].get("cada", 0.1))
	var antes := [Vector3(0, 1.05, 1.3)]
	obra(ctx, SALE, SALE + n * cada + 0.6, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		for i in n:
			var tp := SALE + cada * i
			var j := i % 5
			var b := x + F * Vector3([-0.14, 0.16, -0.10, 0.10, 0.0][j], [0.05, 0.10, -0.12, 0.16, 0.02][j], 0)
			ob.golpe(tp, b, i, "DestO", 0.62)
			ob.chispas(tp, b, 5, 0.9, 40 + i)
			ob.alumbra(b, FUEGO, 1.5 * nace((t - tp) / 0.16, 0.15, 0.7))
			if i % 2:
				ob.corte(tp - 0.03, b - h * 0.2, F * rz(-0.5 if i == 1 else 2.2) * rx(PI / 2.0 - 0.4), 0.62, "LunaO", 0.20)
			else:
				ob.puno(tp, h * 0.55 + F * Vector3(-0.2, 1.1 - (0.45 if i == 4 else 0.0), 0), b, i, 1.35 if i == 4 else 1.0)
				ob.anillo(tp, b, (h + ARRIBA * (1.2 if i == 4 else 0.0)).normalized(), 0.10, 0.55, "OndaO", 0.22, 0.3))


## El salto de Hanuman: una media luna de oro que cruza el aire con él y revienta donde cae. El vuelo lo pone Lanzador._mover: las lunas siguen a su rodilla.
func patada_voladora(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("mov", {}).get("dist", 4))
	var R := float(ctx["mec"].get("radio", 1.6))
	var ts := float(ctx["mec"].get("retraso", 0.45))
	var q: Node3D = ctx["quien"]
	var cae := [Vector3(0, 0, D)]                              # donde cayó de verdad: puede haber chocado con algo
	var rastro := []
	var hay := []
	var o := obra(ctx, 0.0, 1.4, func(ob: Obra, t: float) -> void:
		ob.terrones(0.03, Vector3.ZERO, 6, 1.2, 1)
		ob.onda(0.04, Vector3.ZERO, 0.2, 1.1, "OndaO", 0.4)
		var u := t / ts
		if t <= ts and _con_vivo(q):
			cae[0] = ob.to_local(q.global_position)
			if rastro.is_empty() or t - float(rastro[0][1]) > 0.03:
				rastro.push_front([cae[0] + Vector3(0, 0.72 + 1.0 * sin(PI * clampf(u, 0.0, 1.0)), 0.25), t])
		for i in rastro.size():
			var w := (t - float(rastro[i][1])) / 0.36
			if w >= 0.0 and w < 1.0:
				ob.pon("LunaO", rastro[i][0], ry(-PI / 2.0) * rz(-PI / 2.0 + 0.7 * w), 0.95 * (1.0 - 0.45 * w) * (1.0 - suave((w - 0.45) / 0.55)))
			var f := (t - float(rastro[i][1])) / 0.7
			if f > 0.0 and f < 1.0:
				ob.pon(ob.hoja(i), (rastro[i][0] as Vector3) + Vector3(0.35 * sin(2.4 * i), -0.8 * f * f, 0), ry(5.0 * f + i) * rx(7.0 * f), 1.5 * nace(f, 0.1, 0.4))
		var c: Vector3 = cae[0] * Vector3(1, 0, 1)
		var x := c + Vector3(0, 0.55, 0.3)
		ob.golpe(ts, x, 0, "DestO", 1.7)
		ob.onda(ts, c, 0.2, R + 0.15, "OndaO")
		ob.onda(ts + 0.05, c, 0.2, R - 0.2, "OndaO")
		ob.terrones(ts, c, 18, 2.8, 2, 3.4)
		ob.humareda(ts, c + ARRIBA * 0.05, 9, 1.3, 0.7, 0.34, 3, 0.35)
		ob.chispas(ts, x, 14, 1.3, 3, "ChispaO", 2.4)
		_llegan(ob, hay, "DestO", "ChispaO", 0.9, 6)
		ob.alumbra(x, FUEGO, 2.8 * nace((t - ts + 0.02) / 0.4, 0.08, 0.8)))
	_anotar(ctx, o, hay)


## Cae de arriba: tres tajos parados, uno detrás de otro, y el piso que se abre como un coco.
func codazo(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var antes := [Vector3(0, 1.05, 1.3)]
	obra(ctx, 0.15, 1.0, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		var c := x * Vector3(1, 0, 1)
		for j in 3:
			ob.corte(SALE - 0.05 + 0.025 * j, x - h * (0.35 - 0.16 * j) + ARRIBA * 0.12, F * ry(PI / 2.0) * rz(0.55), 1.05 - 0.16 * j, "LunaO", 0.28)
		ob.golpe(SALE, x, 0, "DestO", 1.3)
		ob.chispas(SALE, x, 16, 1.2, 1, "ChispaO", 2.4)
		ob.onda(SALE + 0.04, c, 0.2, 1.25, "OndaO", 0.45)
		ob.terrones(SALE + 0.04, c, 10, 2.0, 3, 2.6)
		ob.humareda(SALE + 0.05, c + ARRIBA * 0.05, 5, 0.7, 0.5, 0.24, 1, 0.2)
		ob.alumbra(x, FUEGO, 2.2 * nace((t - SALE) / 0.25, 0.1, 0.8)))


## Ocho entran, pero se ve una estampida: elefantitos de oro por todos lados y, al final, uno enorme que barrita.
func cien_golpes(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var n := int(ctx["mec"].get("golpes", 8))
	var cada := float(ctx["mec"].get("cada", 0.12))
	var fin := SALE + cada * (n - 1)
	var antes := [Vector3(0, 1.05, 1.3)]
	obra(ctx, SALE, fin + 0.75, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		var s := F * Vector3.RIGHT
		var piso := x * Vector3(1, 0, 1)
		for i in n - 1:
			var tp := SALE + cada * i
			var b := x + s * azar(50, i, 1, -0.22, 0.22) + ARRIBA * azar(50, i, 2, -0.25, 0.30)
			ob.golpe(tp, b, i, "DestO", 0.62)
			ob.chispas(tp, b, 5, 0.9, 50 + i)
			ob.alumbra(b, FUEGO, 1.5 * nace((t - tp) / 0.16, 0.15, 0.7))
			if i % 3 == 0:
				ob.corte(tp - 0.03, b - h * 0.2, F * rz(1.3 * i) * rx(PI / 2.0 - 0.5), 0.60, "LunaO", 0.20)
			else:
				ob.anillo(tp, b, h, 0.10, 0.52, "OndaO", 0.20, 0.3)
		for i in ob.cuantos(26):
			ob.puno(SALE + (fin - SALE - 0.04) * i / float(ob.cuantos(26)), h * 0.40 + s * azar(51, i, 0, -0.9, 0.9) + ARRIBA * azar(51, i, 1, 0.45, 1.55),
					x + s * azar(51, i, 2, -0.45, 0.45) + ARRIBA * azar(51, i, 3, -0.5, 0.5), i, azar(51, i, 4, 0.45, 0.8), 0.14)
		var u := (t - fin + 0.16) / 0.62
		if u > 0.0 and u < 1.0:
			var v := minf(1.0, u / 0.26)
			ob.pon("Puno", h * 0.6 + (x - h * 0.6) * v + ARRIBA * 0.15 * v, F * rx(-0.15 - 0.5 * suave((u - 0.3) / 0.4)), (0.9 + 1.8 * suave(v)) * nace(u, 0.08, 0.30))
		ob.golpe(fin, x, 99, "DestO", 1.8)
		for j in 3:
			ob.anillo(fin + 0.04 * j, x, h, 0.2, 1.5 - 0.3 * j, "OndaO", 0.4, 0.6 + 0.6 * j)
		ob.chispas(fin, x, 18, 1.4, 99, "ChispaO", 2.8)
		ob.onda(fin, piso, 0.2, 1.5, "OndaO")
		ob.terrones(fin, piso, 10, 2.2, 9, 2.8)
		ob.alumbra(x, FUEGO, 2.8 * nace((t - fin) / 0.35, 0.08, 0.8)))


const NAGA := 0.70                         # lo que demora la naga en recorrer sus diez bloques

## Por dónde va su cuerpo: s, bloques desde el gato.
static func _lomo(s: float, t: float) -> Vector3:
	return Vector3(0.62 * sin(1.25 * s - 5.0 * t) * minf(1.0, s / 1.5), 1.15 + 0.42 * sin(1.05 * s - 4.2 * t + 1.1) * minf(1.0, s / 1.5), s)


## Del puño sale la naga del templo con sus tres cabezas: atraviesa a todos los que están en la línea y se deshace en flores.
func puno_del_dragon(ctx: Dictionary) -> void:
	var L := float(ctx["mec"].get("alcance", 10))
	ctx["t_impacto"] = 0.45                                    # el daño entra a todos juntos, cuando va a media calle
	var hay := []
	var o := obra(ctx, 0.0, 1.9, func(ob: Obra, t: float) -> void:
		var w := t - SALE
		var ca := 1.0 + (L - 1.0) * pow(suave(w / NAGA), 0.92) if w > 0.0 else 0.0
		var k := suave(w / 0.10) * (1.0 - suave((w - NAGA - 0.12) / 0.30))
		var ab := suave((w - 0.06) / 0.22)
		var va := func(s: float) -> Vector3: return (_lomo(s + 0.05, t) - _lomo(s - 0.05, t)).normalized()
		var e := 1.25
		ob.golpe(SALE, Vector3(0, 1.15, 1.0), 0, "DestO", 1.6)
		for j in 3:
			ob.anillo(SALE + 0.06 * j, Vector3(0, 1.15, 0.9), Vector3.BACK, 0.2, 1.5 - 0.3 * j, "OndaC" if j == 1 else "OndaO", 0.45, 0.4 + 0.7 * j)
		ob.onda(SALE, Vector3.ZERO, 0.3, 2.2, "OndaO", 0.6)
		ob.terrones(SALE, Vector3.ZERO, 12, 2.4, 1)
		if w > 0.0 and k > 0.01:
			var cuello := func(sg: float, u: float) -> Vector3:
				return _lomo(ca - 1.5 * (1.0 - u), t) + Vector3(sg * 0.78 * ab * sin(PI / 2.0 * u), (-0.10 if sg != 0.0 else 0.22) * ab * u + 0.10 * sin(9.0 * t + 2.0 * sg) * u, -0.30 * absf(sg) * u)
			for sg: float in [0.0, 1.0, -1.0]:                  # los tres cuellos salen del mismo cuerpo
				var d: Vector3 = ((cuello.call(sg, 1.0) - cuello.call(sg, 0.8)).normalized() + va.call(ca) * 2.2).normalized()
				ob.pon("NaCab", cuello.call(sg, 1.0), derecho(d) * rx(0.10 * sin(16.0 * t + sg)), e * (1.30 if sg == 0.0 else 1.0) * k)
				var g := (0.86 if sg == 0.0 else 0.62) * k * e
				for u: float in [0.70, 0.36]:
					ob.pon("NaTr", cuello.call(sg, u), derecho(cuello.call(sg, u + 0.05) - cuello.call(sg, u - 0.05)), Vector3(g, g, 1.05 * e))
			for i in 13:
				var s := ca - 1.45 - 0.47 * i
				if i == 12:
					if s > 0.3:
						ob.pon("NaCola", _lomo(s, t), derecho(va.call(s)), e * k)
					break
				if s < 0.55:
					break
				var r := (1.0 + 0.10 * sin(PI * minf(1.0, i / 5.0)) - 0.55 * maxf(0.0, (i - 5) / 7.0)) * k
				ob.pon("NaTr", _lomo(s, t), derecho(va.call(s)), Vector3(r, r, 1.06) * e)
			for i in ob.cuantos(8):
				var u := fposmod(t * 3.0 + i / 8.0, 1.0)
				var s := maxf(0.6, ca - 6.0 * u)
				ob.pon("EstO" if i % 2 else "EstC", _lomo(s, t) + Vector3(cos(2.4 * i), sin(2.4 * i), 0) * 0.45, lleva(va.call(s)), Vector3(3.2, 3.2, 1.3) * k * nace(u, 0.15, 0.5))
			ob.alumbra(_lomo(ca, t), FUEGO, 3.0 * k)
		for i in ob.cuantos(26):
			var s := 0.8 + (L - 0.6) * i / float(ob.cuantos(26))
			var t0 := SALE + NAGA * maxf(0.0, s - 1.0) / (L - 1.0)
			ob.chispas(t0, Vector3(azar(61, i, 0, -0.7, 0.7), azar(61, i, 1, 0.6, 1.7), s), 1, 1.3, 40 + i, "ChispaO", 1.6, 0.7)
			var u := (t - t0 - 0.10) / 0.9
			if u > 0.0 and u < 1.0:
				ob.pon(ob.hoja(i), Vector3(azar(62, i, 0, -0.9, 0.9), 1.3 + azar(62, i, 1, -0.4, 0.6) + 0.3 * u - 1.1 * u * u, s), ry(4.0 * u + i) * rx(5.0 * u), 1.7 * nace(u, 0.12, 0.4))
		for i in 9:
			var s := 1.2 + (L - 1.0) / 9.0 * 1.05 * i
			ob.onda(SALE + NAGA * (s - 1.0) / (L - 1.0), Vector3(0, 0, s), 0.2, 0.85, "OndaO", 0.45)
		_llegan(ob, hay, "DestO", "ChispaO", 1.5, 12))
	_anotar(ctx, o, hay)


# ------------------------------------------------------------------ Viento

## La pierna deja un aro de tajos y el viento trae todo hacia él, con tres elefantes de aire que corren en ronda. Los aros van de afuera para adentro, porque atrae.
func torbellino(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 3))
	var cada := float(ctx["mec"].get("cada", 0.5))
	var n := int(ctx["mec"].get("golpes", 4))
	var fin := SALE + cada * (n - 1) + 0.25
	var q: Node3D = ctx["quien"]
	var hay := []
	var o := obra(ctx, SALE, fin + 0.6, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.15) / 0.20) * (1.0 - suave((t - fin) / 0.30))
		ob.vientos(k, Vector3.ZERO, R, 1.7, 18, 6.5, 1.5, 0.25, 0.62)
		ob.vientos(k, Vector3.ZERO, 0.95, 1.9, 5, 11.0, 1.2)
		ob.hojas(k, Vector3.ZERO, R * 0.72, 1.9, 20, 5.5, 0.2, 0.6)
		if k > 0.01:
			for j in 3:
				ob.pon("LunaB", ARRIBA * (0.82 + 0.10 * sin(3.0 * t)), ry(-20.4 * (t - 0.1) + 1.05 * j) * rx(PI / 2.0), 1.35 * k * (1.0 - 0.22 * j))
				var u := TAU * j / 3.0 - 3.2 * t
				var r := R * 0.78 - 0.5 * sin(2.2 * t + j)
				ob.pon("ElefB", Vector3(cos(u) * r, 0.55 + 0.18 * sin(5.0 * t + j), sin(u) * r), ry(-u + PI) * rz(0.2), 0.80 * k)
		for j in n:
			var u := (t - SALE - cada * j) / 0.5
			if u > 0.0 and u < 1.0:
				ob.pon("OndaB", ARRIBA * 0.04, ry(-3.0 * t), Vector3(1, 1.2, 1) * R * (1.0 - 0.80 * sale(u)) * (1.0 if u < 0.85 else 1.0 - 0.99 * suave((u - 0.85) / 0.15)))
				ob.alumbra(ARRIBA, AIRE, 1.4 * nace(u, 0.12, 0.7))
		_llegan(ob, hay, "DestB", "ChispaB", 0.75, 4))
	_anotar(ctx, o, hay)


## Surfea la ráfaga: la ola va debajo de él, y atrás quedan sus siluetas de aire dorado.
func paso_del_viento(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("mov", {}).get("dist", 6))
	var T := float(ctx["mec"].get("duracion", 0.5))
	ctx["t_mov"] = T
	var q: Node3D = ctx["quien"]
	var va := [0.0, []]                                        # por dónde va, y cuándo pasó por cada lugar donde queda una copia
	obra(ctx, 0.0, 1.4, func(ob: Obra, t: float) -> void:
		if t <= T + 0.05 and is_instance_valid(q):
			va[0] = maxf(va[0], ob.to_local(q.global_position).z)
		for i in 4:
			var z := D * i / 4.0
			if (va[1] as Array).size() <= i:
				if va[0] < z + 0.35:
					break
				va[1].append(t)
			var w := t - float(va[1][i])
			var k := suave(w / 0.05) * (1.0 - suave((w - 0.18) / 0.34))
			if k > 0.01:
				ob.pon("CopiaB" if i % 2 == 0 else "CopiaA", Vector3(0, 0.12, z), Basis.IDENTITY, Vector3(sqrt(k), 1, 0.35 + 0.65 * k) * (0.80 + 0.20 * k))
		var hecho := clampf(va[0] / D, 0.0, 1.0)
		var o_ := suave((t - 0.02) / 0.08) * (1.0 - suave((t - T - 0.02) / 0.20))
		if o_ > 0.01:
			ob.pon("Ola", Vector3(0, 0.02, va[0] - 0.05), rz(0.10 * sin(14.0 * t)), Vector3(1.25, 1.35, 1.35) * o_)
			for j in ob.cuantos(5):
				ob.pon("Polvo", Vector3(0.25 * sin(5.0 * j), 0.10, va[0] - 0.7 - 0.35 * j), ry(j + 5.0 * t), (0.30 - 0.04 * j) * o_)
		for i in ob.cuantos(14):
			var u := (t - 0.05 - 0.30 * i / 14.0) / 0.34
			if u > 0.0 and u < 1.0:
				ob.pon("EstB", Vector3(azar(71, i, 0, -0.55, 0.55), azar(71, i, 1, 0.15, 1.6), minf(D, 0.6 * D * i / 14.0 + 1.6 * u) * maxf(0.2, hecho)), Basis.IDENTITY, Vector3(1.8, 1.8, 1.5) * nace(u, 0.2, 0.5))
		for i in ob.cuantos(12):
			var u := (t - 0.05 - 0.35 * i / 12.0) / 0.8
			if u > 0.0 and u < 1.0:
				ob.pon(ob.hoja(i), Vector3(azar(72, i, 0, -0.7, 0.7), 0.2 + 1.1 * azar(72, i, 1) + 0.35 * sin(5.0 * u), va[0] * i / 12.0 + 0.9 * u), ry(6.0 * u + i) * rx(9.0 * u), 1.6 * nace(u, 0.12, 0.4))
		ob.onda(0.05, Vector3.ZERO, 0.2, 1.1, "OndaB", 0.4)
		ob.onda(T, Vector3(0, 0, va[0]), 0.2, 1.2, "OndaB", 0.45)
		ob.alumbra(Vector3(0, 1, va[0]), AIRE, 1.2 * nace((t - 0.05) / 0.7, 0.15, 0.6)))


## Dos manos de aire enormes copian la suya: se cierran de golpe y el aplauso sale disparado.
func palmada_de_aire(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("alcance", 6))
	var T := 0.42
	ctx["t_impacto"] = 0.34
	var hay := []
	var o := obra(ctx, 0.0, 1.35, func(ob: Obra, t: float) -> void:
		var u := (t - SALE) / T
		var x := func(v: float) -> Vector3: return Vector3(0, 1.05, 0.9 + (D - 0.9) * v)
		var m := (t - 0.02) / 0.42
		if m > 0.0 and m < 1.0:
			var a := 1.0 - 0.96 * suave((t - 0.08) / 0.12)
			for sg: float in [1.0, -1.0]:
				ob.pon("ZarpaB", Vector3(sg * (0.10 + 1.15 * a), 1.12, 1.35), ry(-sg * (PI / 2.0 - 0.25 * a)), 1.45 * suave(m / 0.15) * (1.0 - suave((m - 0.75) / 0.25)))
		ob.golpe(SALE, x.call(0.08), 0, "DestB", 1.5)
		for j in 7:
			var v := u - 0.09 * j
			if v > 0.0 and v < 1.0:
				ob.pon("OndaB", x.call(minf(1.0, sale(v) * 0.5 + v * 0.5)), rx(PI / 2.0), Vector3(1, 2.2, 1) * (0.35 + 0.85 * v) * (1.0 - 0.07 * j) * (1.0 - suave((v - 0.75) / 0.25)))
		if u > 0.0 and u < 1.2:
			var v := minf(1.0, u)
			for j in 3:
				ob.pon("LunaB", x.call(v * 0.98), rz(TAU * j / 3.0) * rx(PI / 2.0) * rz(PI), (0.55 + 0.65 * v) * (1.0 - suave((u - 0.9) / 0.3)))
		for i in ob.cuantos(14):
			var w := (t - SALE - 0.02 * i) / 0.75
			if w > 0.0 and w < 1.0:
				ob.pon(ob.hoja(i), Vector3(azar(73, i, 0, -0.8, 0.8) * (0.5 + w), 0.3 + 1.5 * azar(73, i, 1) - 0.3 * w * w, 0.8 + (D - 0.4) * sale(w) * azar(73, i, 2, 0.6, 1.05)), ry(9.0 * w + i) * rx(12.0 * w), 1.6 * nace(w, 0.1, 0.4))
		ob.humareda(SALE, Vector3(0, 0.05, 1.0), 6, 0.8, 0.6, 0.22, 2, 0.1)
		_llegan(ob, hay, "DestB", "ChispaB", 0.9, 7)
		ob.alumbra(x.call(0.4), AIRE, 1.8 * nace((t - SALE) / 0.4, 0.1, 0.7)))
	_anotar(ctx, o, hay)


## Baila: cada vuelta abre un abanico de plumas de viento y siembra un anillo de flores.
func remolino(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 3))
	var cada := float(ctx["mec"].get("cada", 0.4))
	var n := int(ctx["mec"].get("golpes", 4))
	var fin := SALE + cada * (n - 1) + 0.22
	var q: Node3D = ctx["quien"]
	var hay := []
	var o := obra(ctx, 0.15, fin + 0.8, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.15) / 0.15) * (1.0 - suave((t - fin) / 0.30))
		ob.vientos(k, Vector3.ZERO, R, 1.9, 18, 5.0, 1.35, -0.25)
		ob.hojas(k, Vector3.ZERO, R * 0.85, 1.8, 26, 4.2, -0.15, 0.7)
		for j in n:
			var tp := SALE + cada * j
			var sg := 1.0 if j % 2 else -1.0
			ob.onda(tp, Vector3.ZERO, 0.5, R, "OndaB", 0.55)
			ob.terrones(tp, Vector3.ZERO, 6, 3.0, j, 2.0)
			ob.alumbra(ARRIBA * 0.8, AIRE, 1.3 * nace((t - tp) / 0.4, 0.12, 0.7))
			var u := (t - tp + 0.05) / 0.42
			if u > 0.0 and u < 1.0:
				for i in 4:
					ob.pon("LunaB", ARRIBA * (0.45 + 0.30 * i), ry(sg * (TAU * sale(u) * 0.6 + 1.57 * i)) * rx(PI / 2.0 - 0.25 * sg), (0.9 + 0.75 * sale(u)) * nace(u, 0.15, 0.5))
			var v := (t - tp - 0.03) / 0.95
			if v > 0.0 and v < 1.0:
				for i in ob.cuantos(9):
					var g := TAU * i / float(ob.cuantos(9)) + 0.35 * j
					ob.pon(ob.hoja(i), Vector3(cos(g), 0, sin(g)) * (0.6 + (R - 0.75) * sale(v)) + ARRIBA * (0.06 + v * (1.0 - v)), ry(g + 5.0 * v), 2.0 * nace(v, 0.1, 0.35))
		_llegan(ob, hay, "DestB", "ChispaB", 0.75, 4))
	_anotar(ctx, o, hay)


## El tornado es la trompa: lo empuja un elefante de aire del tamaño de una carreta, con las orejas abiertas. Camina diez bloques con todo el que se le cruza.
func tornado(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("alcance", 10))
	var T := 1.1
	ctx["t_impacto"] = 0.55                                    # el daño entra a todos juntos, cuando va a media calle
	var hay := []
	var o := obra(ctx, 0.0, 1.9, func(ob: Obra, t: float) -> void:
		var w := t - SALE
		var z := 1.0 + (D - 1.0) * clampf(w / T, 0.0, 1.0)
		var k := suave(w / 0.22) * (1.0 - suave((w - T - 0.05) / 0.40))
		var c := Vector3(0, 0, z)
		var H := 4.0
		ob.golpe(SALE, Vector3(0, 1.1, 0.9), 0, "DestB", 1.2)
		if w > 0.0 and k > 0.01:
			var n := ob.cuantos(30)
			for i in n:
				var u := i / float(n)
				var r := (0.32 + 1.35 * pow(u, 1.25)) * k
				ob.pon("Hebra%d" % (i % 3), c + Vector3(sin(3.2 * t + 2.2 * u) * 0.26 * u, H * u * (0.15 + 0.85 * k) + 0.05, cos(2.7 * t + 2.0 * u) * 0.22 * u - 0.75 * u * u), ry(-(13.0 - 6.0 * u) * t - 2.1 * i) * rx(0.10), Vector3(r, (1.0 + 0.8 * u) * k, r))
			for i in ob.cuantos(9):
				var u := i / 9.0
				var g := -(9.0 * t + TAU * u * 2.0)
				var r := 0.45 + 1.1 * u
				ob.pon("Nube", c + Vector3(cos(g) * r * 0.55, 0.25 + H * 0.92 * u, sin(g) * r * 0.55 - 0.75 * u * u), ry(g), (0.26 + 0.40 * u) * k)
			ob.hojas(k, c, 1.6, H * 0.95, 24, 9.0, 0.72, 0.8)
			for i in ob.cuantos(12):
				var u := fposmod(t * 1.6 + i / 12.0, 1.0)
				var g := -(8.0 * t + 2.4 * i)
				ob.pon("Terron", c + Vector3(cos(g), 0, sin(g)) * (0.5 + 0.8 * u) + ARRIBA * 2.2 * u, ry(g), 2.0 * k * nace(u, 0.15, 0.4))
			for i in ob.cuantos(8):
				var u := fposmod(t * 2.2 + i / 8.0, 1.0)
				ob.pon("Polvo", c + Vector3(cos(2.4 * i), 0, sin(2.4 * i)) * (0.3 + u) + ARRIBA * 0.08, ry(2.4 * i), 0.34 * k * nace(u, 0.2, 0.5))
			var y := Vector3(0, 1.55 + 0.10 * sin(9.0 * t), z - 0.55)
			ob.pon("ElefB", y, rx(-0.30 + 0.16 * sin(7.0 * t)) * rz(0.08 * sin(5.0 * t)), 3.1 * k)
			for j in 6:
				ob.pon("EstB", y + Vector3(cos(1.05 * j) * 1.1, sin(1.05 * j) * 0.9, -0.5), Basis.IDENTITY, Vector3(3, 3, 1.8) * k)
			ob.alumbra(c + ARRIBA * 1.5, AIRE, 1.6 * k)
		for j in 8:
			var s := 1.0 + (D - 1.0) * j / 7.8
			ob.onda(SALE + T * (s - 1.0) / (D - 1.0), Vector3(0, 0, s), 0.3, 1.4, "OndaB")
		_llegan(ob, hay, "DestB", "ChispaB", 1.2, 8))
	_anotar(ctx, o, hay)


# ------------------------------------------------------------------ Chi

## El cuenco canta: de él salen aros parejos, y debajo se abre el loto sobre la rueda del templo. Dura lo que dura la habilidad.
func meditacion(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("duracion", 2))
	var q: Node3D = ctx["quien"]
	obra(ctx, 0.0, D + 0.7, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.25) / 0.30) * (1.0 - suave((t - D - 0.12) / 0.28))
		if k > 0.01:
			ob.pon("Loto", ARRIBA * (0.14 + 0.05 * sin(3.3 * (t - 0.3))), ry(0.5 * t), Vector3(k, 0.35 + 0.65 * k, k) * 0.98)
			ob.pon("PisoC", ARRIBA * 0.02, ry(-0.5 * t), 1.55 * k)
			ob.pon("HazC", Vector3.ZERO, Basis.IDENTITY, Vector3(0.95 * k, 2.5, 0.95 * k) * (1.0 + 0.05 * sin(6.0 * t)))
			for i in ob.cuantos(16):
				var u := fposmod(t * 0.75 + i / 16.0, 1.0)
				var g := 2.4 * i + 1.5 * u
				var r := azar(81, i, 0, 0.5, 1.25)
				ob.pon(["Cruz", "PerlaO", "Perla", "ChispaC"][i % 4], Vector3(cos(g) * r, 0.15 + 2.1 * u, sin(g) * r), ry(3.0 * u + i), 1.25 * k * nace(u, 0.15, 0.4))
			ob.alumbra(ARRIBA * 0.6, CHI, 1.6 * k * (1.0 + 0.15 * sin(6.0 * t)))
		for j in int((D - 0.3) / 0.26) + 1:
			var u := (t - 0.40 - 0.26 * j) / 0.85
			if u > 0.0 and u < 1.0:
				ob.pon("OndaC" if j % 2 else "OndaO", Vector3(0, 1.02, 0.42), ry(u), Vector3(1, 1.2 * (1.0 - 0.85 * suave(u)), 1) * (0.12 + 1.75 * sale(u)))
		for j in 4:
			ob.onda(D * (0.25 + 0.25 * j), Vector3.ZERO, 0.4, 1.9, "OndaC", 0.8))


## La mano de oro toca por delante; la cabeza de la naga, de luz, sale por la espalda sin tocar la armadura.
func palma_interior(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var antes := [Vector3(0, 1.05, 1.3)]
	obra(ctx, 0.15, 1.0, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		var a := h * 0.95 + ARRIBA * 1.12
		var u := (t - SALE + 0.05) / 0.40
		if u > 0.0 and u < 1.0:
			var v := sale(u)
			ob.pon("ZarpaC", a + (x - h * 0.28 - a) * v, F, (0.55 + 0.65 * v) * nace(u, 0.12, 0.45))
		u = (t - SALE) / 0.62
		if u > 0.0 and u < 1.0:
			var v := sale(u)
			var y := x + h * (0.15 + 1.75 * v)
			var e := (0.75 + 0.55 * v) * nace(u, 0.10, 0.40)
			ob.pon("NaCab", y, derecho(h) * rx(0.15 * sin(12.0 * t)), e)
			for j in 3:
				var r := 0.8 - 0.2 * j
				ob.pon("NaTr", x + h * maxf(0.0, 0.15 + 1.75 * v - 0.45 * e * (j + 1)), derecho(h), Vector3(r, r, 1) * e)
			for j in 5:
				ob.pon("EstC", y + F * Vector3(cos(1.26 * j), sin(1.26 * j), 0) * 0.45 * e, F, Vector3(2.4, 2.4, 1.4 * v + 0.1) * nace(u, 0.15, 0.5))
		ob.golpe(SALE, x, 0, "DestC", 1.15)
		for j in 4:
			ob.anillo(SALE + 0.07 * j, x + h * 0.35 * j, h, 0.15, 1.0 - 0.12 * j, "OndaC", 0.42, 0.3)
		ob.chispas(SALE, x, 12, 1.2, 1, "ChispaC", 2.0)
		ob.chispas(SALE + 0.08, x + h * 0.5, 12, 1.2, 2, "ChispaO", 2.4)
		ob.alumbra(x, CHI, 2.4 * nace((t - SALE + 0.02) / 0.4, 0.1, 0.7)))


## El toquecito en la nariz: una perla va derecho al compañero y le florece un collar de flores, con el loto a los pies. Si no hay nadie cerca, se lo da él mismo.
func toque_vital(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var am = ctx.get("aliado")
	var solo: bool = not _vale(am) or am == q
	var antes := [Vector3(0, 1.05, 0.0)]
	obra(ctx, 0.0, 2.0, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, q if solo else am, antes)
		var b := x * Vector3(1, 0, 1)
		if _vale(am) and not solo:
			b.y = ob.to_local(am.global_position).y
		var h := _hacia(x)
		var a := h * 0.95 + ARRIBA * 1.4
		var T := 0.10 if solo else 0.22 + 0.03 * b.length()
		var tb := SALE + T
		var w := t - tb
		var k := suave(w / 0.22) * (1.0 - suave((w - 0.95) / 0.35))
		ob.golpe(SALE, a, 0, "DestC", 0.60)
		if not solo:
			for i in 10:
				var u := (t - SALE - 0.035 * i) / T
				if u > 0.0 and u < 1.0:
					ob.pon("PerlaO" if i % 2 else "Perla", a + (x - a) * u + ARRIBA * 1.32 * u * (1.0 - u) + cara_a(h) * Vector3.RIGHT * 0.16 * sin(6.0 * u + 2.1 * i), Basis.IDENTITY, 1.7 * (1.0 - 0.05 * i) * nace(u, 0.1, 0.15))
		if w > 0.0 and k > 0.01:
			ob.pon("Loto", b + ARRIBA * 0.04, ry(0.8 * t), Vector3(k, 0.3 + 0.7 * k, k) * 0.85)
			ob.pon("PisoC", b + ARRIBA * 0.02, ry(-0.8 * t), 1.05 * k)
			ob.pon("HazC", b, Basis.IDENTITY, Vector3(0.6 * k, 2.2, 0.6 * k))
			var al: float = (x.y - b.y) / 0.58
			var r := 0.62 * (1.0 + 0.5 * (1.0 - suave(w / 0.25)))
			for i in 14:
				var g := TAU * i / 14.0 + 1.6 * t
				ob.pon(ob.hoja(i), b + Vector3(cos(g) * r, al * 0.62 + 0.06 * sin(3.0 * g + 4.0 * t), sin(g) * r), ry(-g) * rz(0.6), 1.8 * k)
			for i in ob.cuantos(12):
				var u := fposmod(w * 1.1 + i / 12.0, 1.0)
				var g := 2.4 * i + 5.0 * u
				ob.pon("Cruz" if i % 2 else "PerlaO", b + Vector3(cos(g) * 0.55, 0.1 + 1.9 * u, sin(g) * 0.55), ry(4.0 * u + i), (1.3 if i % 2 else 0.9) * k * nace(u, 0.15, 0.35))
			ob.alumbra(x, CHI, 2.0 * k)
		ob.golpe(tb, x, 1, "DestC", 0.9)
		ob.onda(tb, b, 0.2, 1.4, "OndaC", 0.6))


## Los puños rompen el piso y de la grieta sale un loto tan ancho como el golpe, que se abre y se deshoja.
func explosion_de_chi(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 3.5))
	var ts := SALE + float(ctx["mec"].get("retraso", 0.4))
	var hay := []
	var o := obra(ctx, SALE, ts + 1.25, func(ob: Obra, t: float) -> void:
		var w := t - ts
		for i in ob.cuantos(22):
			var u := (t - 0.02 - 0.20 * azar(91, i, 0)) / 0.40
			var d := Vector3(cos(2.4 * i), azar(91, i, 1, -0.2, 0.9), sin(2.4 * i)).normalized()
			if u > 0.0 and u < 1.0:
				ob.pon(["EstC", "Perla", "PerlaO"][i % 3], ARRIBA * 1.55 + d * 2.0 * (1.0 - suave(u)), lleva(-d), (1.6 if i % 3 == 0 else 1.2) * nace(u, 0.25, 0.15))
		ob.golpe(ts, ARRIBA * 0.35, 0, "DestC", 2.6)
		var u := w / 0.55
		if u > 0.0 and u < 0.8:
			ob.pon("Domo", ARRIBA * 0.02, ry(1.2 * u), Vector3(1, 0.70, 1) * (0.4 + (R - 0.4) * sale(u)))
		var v := w / 0.88
		if v > 0.0 and v < 1.0:
			var q := sale(minf(1.0, v * 1.7))
			var f := 1.0 - suave((v - 0.62) / 0.38)
			var an := 0.6 + (R - 0.75) * q
			ob.pon("Loto", ARRIBA * (0.05 - 0.25 * (1.0 - f)), ry(0.5 * w), Vector3(an, (0.35 + 1.55 * suave(v * 3.2)) * maxf(0.02, f) * (1.0 - 0.35 * q), an) * (0.55 + 0.45 * f))
			ob.pon("PisoC", ARRIBA * 0.02, ry(-0.6 * w), R * minf(1.0, q) * maxf(0.01, f))
			ob.pon("HazC", Vector3.ZERO, Basis.IDENTITY, Vector3(1.3, 4.2, 1.3) * f)
		for j in 3:
			ob.onda(ts + 0.06 * j, Vector3.ZERO, 0.3, R * (1.0 - 0.16 * j), "OndaO" if j == 1 else "OndaC", 0.6)
		for i in ob.cuantos(20):
			var z := (w - 0.10) / azar(92, i, 0, 0.7, 0.95)
			var g := 2.4 * i
			if z > 0.0 and z < 1.0:
				ob.pon("Petalo", Vector3(cos(g), 0, sin(g)) * R * azar(92, i, 1, 0.4, 0.95) * sale(z) + ARRIBA * (0.7 + 1.5 * z - 1.8 * z * z), ry(g + 4.0 * z) * rx(5.0 * z), 1.5 * nace(z, 0.1, 0.4))
		ob.terrones(ts, Vector3.ZERO, 16, 4.0, 1, 3.2)
		ob.chispas(ts, ARRIBA * 0.4, 16, 1.4, 70, "ChispaO", 3.6)
		_llegan(ob, hay, "DestC", "ChispaC", 0.9, 7)
		ob.alumbra(ARRIBA, CHI, 3.4 * nace((w + 0.02) / 0.5, 0.08, 0.8)))
	_anotar(ctx, o, hay)


## Detrás de él se abre el abanico de brazos de oro de la estatua, y del cielo caen sus manos: tandas que caen sobre el círculo, y la última es una sola, del tamaño del área. Cada una deja su huella.
func mil_palmas(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 3))
	var cada := float(ctx["mec"].get("cada", 0.25))
	var n := int(ctx["mec"].get("golpes", 6))
	ctx["t_impacto"] = SALE
	var fin := SALE + cada * (n - 1)
	var c_ := [Vector3(0, 0, float(ctx["mec"].get("alcance", 5)))]
	var hay := []
	var o := obra(ctx, 0.0, fin + 1.05, func(ob: Obra, t: float) -> void:
		var c: Vector3 = c_[0]
		var k := suave((t - 0.05) / 0.2) * (1.0 - suave((t - fin - 0.30) / 0.35))
		var abajo := rx(PI / 2.0)
		if k > 0.01:
			ob.pon("PisoC", c + ARRIBA * 0.03, ry(0.6 * t), R * k)
			ob.pon("HazC", c, Basis.IDENTITY, Vector3(R * 0.96, 1.1, R * 0.96) * k)
		var ab := suave((t - 0.06) / 0.22) * (1.0 - suave((t - fin - 0.40) / 0.35))
		if ab > 0.01:
			var la := 0.0
			for j in n:
				la = maxf(la, exp(-pow((t - SALE - cada * j - 0.02) / 0.07, 2.0)))
			ob.pon("Manos", Vector3(0, 1.18, -0.42), rz(0.10 * sin(2.2 * t)), 1.75 * ab * (1.0 + 0.07 * la))
			ob.pon("Manos", Vector3(0, 1.18, -0.55), rz(-0.10 * sin(2.2 * t) + 0.12), 1.35 * ab * (1.0 - 0.05 * la))
		for j in n - 1:
			var tp := SALE + cada * j
			if t < tp - 0.2 or t > tp + 0.8:
				continue
			for i in ob.cuantos(7):
				var g := TAU * i / 7.0 + 1.3 * j + azar(95, j, i, -0.3, 0.3)
				var r := R * (0.18 if i == 0 else azar(96, j, i, 0.45, 0.88))
				var b := c + Vector3(cos(g), 0, sin(g)) * r
				var t1 := tp + 0.16 * i / 7.0
				var w := t - t1 + 0.17
				if w > 0.0 and w < 0.40:
					var v := minf(1.0, w / 0.17)
					var y := 4.4 * (1.0 - v * v) + 0.22
					ob.pon("ZarpaC", b + ARRIBA * y, ry(g) * abajo, azar(97, j, i, 1.0, 1.35) * suave(w / 0.05) * Vector3(1, 1, 1.0 if w < 0.17 else 0.45) * (1.0 - suave((w - 0.24) / 0.15)))
					ob.pon("EstC", b + ARRIBA * (y - 0.1), lleva(Vector3.DOWN), Vector3(6, 6, 2.0) * nace(w / 0.2, 0.2, 0.3))
				ob.onda(t1, b, 0.15, 0.85, "OndaC", 0.32)
				if t > t1 and t < t1 + 0.55:
					ob.pon("Huella", b + ARRIBA * 0.03, ry(g), azar(98, j, i, 1.05, 1.35) * (1.0 - suave((t - t1 - 0.3) / 0.25)))
				ob.golpe(t1, b + ARRIBA * 0.25, i, "DestC", 0.5)
			ob.alumbra(c + ARRIBA, CHI, 1.6 * nace((t - tp) / 0.22, 0.12, 0.7))
		var w := t - fin + 0.24
		if w > 0.0 and w < 0.85:
			var v := minf(1.0, w / 0.24)
			ob.pon("ZarpaC", c + ARRIBA * (6.5 * (1.0 - v * v) + 0.35), abajo, 1.73 * R * suave(w / 0.08) * Vector3(1, 1, 1.0 if w < 0.24 else 0.55) * (1.0 - suave((w - 0.40) / 0.16)))
		if t > fin + 0.05 and t < fin + 0.83:
			ob.pon("Huella", c + ARRIBA * 0.05, Basis.IDENTITY, Vector3(1.8 * R, 2.0, 1.8 * R) * (1.0 - suave((t - fin - 0.55) / 0.25)))
		for j in 3:
			ob.onda(fin + 0.07 * j, c, 0.5, R * (1.15 - 0.15 * j), "OndaC", 0.6)
		ob.golpe(fin, c + ARRIBA * 0.6, 99, "DestC", 3.0)
		ob.terrones(fin, c, 24, 4.2, 5, 3.6)
		ob.chispas(fin, c + ARRIBA * 0.5, 22, 1.5, 99, "ChispaC", 3.4, 0.7)
		_llegan(ob, hay, "DestC", "ChispaC", 0.8, 3)
		ob.alumbra(c + ARRIBA, CHI, 3.4 * nace((t - fin) / 0.5, 0.07, 0.8)))
	c_[0] = o.to_local(ctx["punto"])
	_anotar(ctx, o, hay)
