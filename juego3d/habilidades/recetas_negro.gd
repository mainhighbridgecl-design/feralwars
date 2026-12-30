extends RefCounted
## El gato negro cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd), él y ella: los dos tajos de siempre y sus quince habilidades de Asesino.
## Las llaman Recetas.dibujar y personaje_vivo.gd (_pegar), en la pantalla de cada uno. Los alcances, las áreas y el daño son los de habilidades.json.
##
## Es la misma cuenta que filmó su película (herramientas/negro_trucos.py): cada habilidad es una función que, dado el segundo, pone cada pieza en su lugar. Las piezas
## están en arte3d/vivos/gato_gato_negro/efectos.glb. Todo nace de sus dagas, de su sombra o de lo que lleva en el cinto: filos, humo, pimienta, un cascabel y monedas.
##
## Los segundos se cuentan desde que empieza el gesto. Las que pegan de cerca se dibujan recién a los 0,2 s (GolpeArma.PREPARA), que es cuando entra la daga: por eso parten en 0,2.

const PIEZAS := "res://arte3d/vivos/gato_gato_negro/efectos.glb"
const Yo := preload("res://juego3d/habilidades/recetas_negro.gd")        # la clase de adentro (Obra) solo alcanza las funciones de este archivo por su nombre
const HABILIDADES := ["doble_punalada", "abanico_de_dagas", "corte_bajo", "tormenta_de_acero", "danza_de_cuchillas", "paso_sombrio", "invisible", "garra_sombria", "emboscada",
		"mil_sombras", "dagas_envenenadas", "bomba_de_humo", "saco_de_pimienta", "cascabel_trampa", "golpe_de_suerte"]
const SALE := 0.2
const VENENO := "dagas_verdes"         # en el modelo: hasta qué segundo sus tajos van verdes (Dagas envenenadas)
const VIOLETA := Color(0.55, 0.25, 1.0)
const PLATA := Color(0.75, 0.86, 1.0)
const ORO := Color(1.0, 0.76, 0.25)
const VERDE := Color(0.45, 1.0, 0.25)
const FUEGO := Color(1.0, 0.45, 0.2)

static var _mallas := {}


static func tiene(id: String) -> bool:
	return id.begins_with("gato_negro__") and id.get_slice("__", 1) in HABILIDADES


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
			for i in m.get_surface_count():
				var suyo := m.surface_get_material(i) as StandardMaterial3D
				if not hechos.has(suyo.resource_name):
					hechos[suyo.resource_name] = _material(suyo)
				m.surface_set_material(i, hechos[suyo.resource_name])
			_mallas[String(mi.name)] = m
		g.free()
	return _mallas.get(nombre)


## Lo que es luz va sin sombra; las estelas y los haces dejan ver lo que hay detrás; lo demás (humo, sombras, monedas, cuchillos) recibe la luz del lugar.
static func _material(de: StandardMaterial3D) -> Material:
	var luz := de.emission * de.emission_energy_multiplier if de.emission_enabled else Color.BLACK
	if de.resource_name.begins_with("Humo"):
		var h := ShaderMaterial.new()
		h.shader = load("res://juego3d/materiales/humo_suave.gdshader")
		h.set_shader_parameter("tinte", Vector3(de.albedo_color.r, de.albedo_color.g, de.albedo_color.b))
		h.set_shader_parameter("propia", Vector3(luz.r, luz.g, luz.b))
		return h
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	if de.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true                                 # la neblina le sumaría blanco a lo que es pura luz
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		m.vertex_color_use_as_albedo = false
		m.albedo_color = Color(de.emission.r, de.emission.g, de.emission.b, 0.17 if de.resource_name.begins_with("Haz") else 0.50)      # mezclado y no sumado: de día, sumado se ve blanco
	elif maxf(luz.r, maxf(luz.g, luz.b)) > 0.5:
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
				mi.custom_aabb = AABB(Vector3(-12, -4, -12), Vector3(24, 12, 24))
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

	## El tajo: aparece entero en un parpadeo, se abre un poco y se afina hasta borrarse.
	func corte(t0: float, x: Vector3, giro: Basis, e: float, malla_ := "LunaP", dura := 0.24) -> void:
		var u := (t - t0) / dura
		if u >= 0.0 and u < 1.0:
			var alto := 1.0 if u < 0.35 else 1.0 - 0.55 * Yo.suave((u - 0.35) / 0.65)
			pon(malla_, x, giro, Vector3(1, alto, 1) * e * (0.82 + 0.26 * Yo.sale(u * 1.5)) * (1.0 if u < 0.6 else 1.0 - Yo.suave((u - 0.6) / 0.4) * 0.6))

	func golpe(tp: float, x: Vector3, k := 0, dest := "DestP", e := 0.6) -> void:
		var w := (t - tp) / 0.24
		pon(dest, x, Yo.rz(w + k), e * Yo.nace(w, 0.14, 0.7))

	func esquirlas(t0: float, x: Vector3, n := 8, e := 1.0, k := 0, malla_ := "Esquirla", dura := 0.42, v := 1.6, cae := 2.4) -> void:
		var w := t - t0
		if w <= 0.0 or w > dura * 1.2:
			return
		for i in (n / 2 if poco else n):
			var T := dura * Yo.azar(k, i, 0, 0.6, 1.2)
			if w < T:
				var g := Yo.azar(k, i, 1, 0.0, TAU)
				var d := Vector3(cos(g), Yo.azar(k, i, 2, -0.2, 1.0), sin(g)).normalized()
				pon(malla_, x + d * v * Yo.azar(k, i, 3, 0.4, 1.0) * Yo.sale(w / T) * T * 1.6 - Vector3.UP * cae * w * w, Yo.lleva(d) * Yo.rz(9.0 * w), e * Yo.nace(w / T, 0.08, 0.5))

	func humareda(t0: float, c: Vector3, n: int, r: float, dura: float, malla_ := "HumoN", e := 0.42, k := 0, sube := 0.6) -> void:
		for i in (n / 2 + 1 if poco else n):
			var u := (t - t0 - 0.012 * i) / (dura * Yo.azar(k, i, 0, 0.75, 1.15))
			var g := 2.4 * i + k
			if u > 0.0 and u < 1.0:
				pon(malla_, c + Vector3(cos(g), 0, sin(g)) * r * Yo.azar(k, i, 1, 0.25, 1.0) * Yo.sale(u * 1.2) + Vector3.UP * (Yo.azar(k, i, 2, 0.0, 0.5) + sube * u),
						Yo.ry(g + u) * Yo.rx(0.5 * u), e * Yo.azar(k, i, 3, 0.65, 1.25) * Yo.nace(u, 0.14, 0.62))

	## Su sombra, que se abre en el suelo como tinta.
	func charco(t0: float, t1: float, c: Vector3, r := 0.85, k := 0) -> void:
		var a := Yo.suave((t - t0) / 0.09) * (1.0 - Yo.suave((t - t1) / 0.20))
		if t <= t0 or a <= 0.01:
			return
		pon("Charco", c + Vector3.UP * 0.02, Yo.ry(0.8 * t + k), Vector3(r * a, 1, r * a))
		for i in 7:
			var g := 2.4 * i + k
			pon("Jiron%d" % (i % 3), c + Vector3(cos(g), 0, sin(g)) * r * (0.55 + 0.35 * (i % 2)) * a, Yo.ry(g),
					Vector3(0.55, 0.60, 0.55) * a * Yo.nace(fposmod((t - t0) * 2.6 + i / 7.0, 1.0), 0.25, 0.5))

	## Un aro que se abre en el suelo.
	func onda(t0: float, c: Vector3, desde: float, hasta: float, malla_: String, dura := 0.5) -> void:
		var u := (t - t0) / dura
		if u > 0.0 and u < 1.0:
			pon(malla_, c + Vector3.UP * 0.03, Yo.ry(u), Vector3.ONE * (desde + (hasta - desde) * Yo.sale(u)) * Vector3(1, 1.0 - 0.6 * u, 1))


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
	o.poco = _calidad(q) >= 2
	o.position = lugar
	o.rotation.y = atan2(dir.x, dir.z)
	padre.add_child(o)
	return o


static func _calidad(q) -> int:
	return int(q.vivo._calidad) if _con_vivo(q) else 1


static func _con_vivo(q) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo)


static func _ahora() -> float:
	return Time.get_ticks_msec() / 1000.0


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


# ------------------------------------------------------------------ los golpes de siempre

## Los dos tajos del ataque básico, uno por mano (personaje_vivo.gd, _pegar). En el remate de la seguidilla, el segundo son dos en cruz. Llevan el color de la rareza
## de sus dagas; envenenadas, verdes. ritmo: cuánto más rápido va el gesto que en 0,8 s.
static func basico(v: Node3D, q: Node3D, clip: String, ritmo: float) -> void:
	if int(v._calidad) >= 3 or not v.is_inside_tree() or q == null or not is_instance_valid(q) or q.get_parent() == null:
		return
	var r := str(v.equipo.get("arma", "superior"))
	var c := "G" if float(v.get_meta(VENENO, 0.0)) > _ahora() else ("O" if r == "legendario" else ("V" if r == "epico" else "P"))
	var luna := "Luna" + c
	var dest := "Dest" + c
	var antes := [Vector3(0, 1.05, 1.25)]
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
		var f := x - h * 0.22
		if clip == "Ataque2":
			ob.corte(0.115, f, F * rz(-1.9), 0.62, luna)
			ob.corte(0.466, f, F * rz(0.75), 0.70, luna)
		elif clip == "Ataque3":
			ob.corte(0.115, f, F * rz(1.45), 0.62, luna)
			ob.corte(0.460, f, F * rz(0.80), 0.92, luna, 0.30)
			ob.corte(0.480, f, F * rz(-0.80), 0.92, luna, 0.30)
			if _vale(e):
				ob.golpe(0.49, x, 3, dest, 0.8)
		else:
			ob.corte(0.115, f, F * rz(1.45), 0.62, luna)
			var u := (t - 0.455) / 0.16
			if u > 0.0 and u < 1.0:
				ob.pon("EstP", x + h * (0.25 + 0.3 * u), F, Vector3(1.7, 1.7, 1.1) * nace(u, 0.2, 0.6))
		if _vale(e):
			ob.golpe(0.145, x, 0, dest, 0.46)
			ob.golpe(0.496, x, 1, dest, 0.55)
			ob.esquirlas(0.15, x, 4, 0.7, 5, "EsquirlaP")
			ob.esquirlas(0.50, x, 5, 0.8, 6, "EsquirlaP"))
	o.ritmo = ritmo


# ------------------------------------------------------------------ Dagas

func doble_punalada(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var antes := [Vector3(0, 1.05, 1.4)]
	obra(ctx, SALE, 1.0, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		for i in 2:
			var tp := 0.20 + 0.15 * i
			ob.corte(tp - 0.02, x - h * 0.20, F * rz(0.80 - 1.60 * i), 1.02, "LunaV", 0.34)
			ob.golpe(tp, x, i, "DestV", 0.85)
			ob.esquirlas(tp, x, 8, 1.0, i)
			var u := (t - tp + 0.05) / 0.17
			if u > 0.0 and u < 1.0:
				ob.pon("EstV", x + h * (0.1 + 0.5 * u), F, Vector3(1.9, 1.9, 1.15) * nace(u, 0.2, 0.6))
			ob.alumbra(x, VIOLETA, 1.7 * nace((t - tp) / 0.22, 0.15, 0.7)))


## Los cuchillos de la bandolera en estrella: se abren girando hasta el borde y se clavan en el suelo.
func abanico_de_dagas(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 4))
	ctx["t_impacto"] = 0.38
	var hay := []
	var o := obra(ctx, 0.0, 1.9, func(ob: Obra, t: float) -> void:
		var va := func(g: float, v: float) -> Vector3:
			var a := g + 0.55 * (1.0 - v)
			return Vector3(sin(a), 0, cos(a)) * (0.45 + (R - 0.55) * v) + Vector3.UP * (1.05 - 0.15 * v)
		for i in 12:
			var g := TAU * i / 12.0
			var w := t - SALE - (i % 2) * 0.05
			var u := w / 0.36
			if u >= 0.0 and u < 1.0:
				var x: Vector3 = va.call(g, u)
				var d: Vector3 = ((va.call(g, u + 0.02) as Vector3) - x).normalized()
				ob.pon("Cuchillo", x, lleva(d) * rz(26.0 * t))
				ob.pon("EstP", x - d * 0.2, lleva(d), Vector3(1.2, 1.2, minf(1.1, 0.3 + u * 2.0)))
			w -= 0.36
			var k := suave(w / 0.04) * (1.0 - suave((w - 0.75) / 0.2))
			if w > 0.0 and k > 0.01:
				var x := Vector3(sin(g), 0, cos(g)) * (R + 0.15)
				ob.pon("Cuchillo", x + Vector3.UP * 0.17, lleva(Vector3(sin(g), -1.25, cos(g))) * rz(0.25 * sin(44.0 * w) * exp(-9.0 * w)), k)
				if not ob.poco:
					ob.pon("Terron", x, ry(i), 0.9 * k)
		ob.onda(SALE, Vector3.ZERO, 0.4, R, "OndaP")
		var v := (t - SALE) / 0.26
		for i in 3:
			ob.pon("LunaP", Vector3.UP * 1.05, ry(TAU * i / 3.0 + 7.0 * t) * rx(PI / 2.0), Vector3(1.4, 1.4, 1) * (0.7 + 0.5 * v) * nace(v, 0.1, 0.6))
		for i in hay.size():
			ob.golpe(hay[i][0], hay[i][1], i, "DestP", 0.8)
			ob.esquirlas(hay[i][0], hay[i][1], 6, 0.9, 20 + i, "EsquirlaP")
		ob.alumbra(Vector3.UP * 1.1, PLATA, 2.2 * nace((t - SALE) / 0.35, 0.12, 0.7)))
	_anotar(ctx, o, hay)


## A ras del suelo. Al que le llega le quedan dos aros pesándole en los tobillos mientras dura el freno.
func corte_bajo(ctx: Dictionary) -> void:
	var s := float(ctx["mec"].get("estado", {}).get("s", 2.0))
	var hay := []
	var o := obra(ctx, SALE, SALE + maxf(0.9, s + 0.5), func(ob: Obra, t: float) -> void:
		for i in 2:
			ob.corte(SALE - 0.035 + 0.02 * i, Vector3.UP * [0.16, 0.24][i], rx(PI / 2.0), [1.95, 1.45][i], "LunaP", 0.34)
		for i in (7 if ob.poco else 14):                         # la tierra que levanta el filo
			var a := deg_to_rad(-70.0 + 140.0 * (i + 0.5) / 14.0)
			var w := t - SALE - 0.004 * i
			var T := azar(31, i, 0, 0.35, 0.6)
			if w > 0.0 and w < T:
				var x := Vector3(sin(a), 0, cos(a)) * (1.5 + 0.5 * azar(31, i, 1) + 0.8 * w)
				x.y = maxf(0.02, 2.2 * azar(31, i, 2, 0.4, 1.0) * w - 5.0 * w * w)
				ob.pon("Terron", x, ry(6.0 * w + i), azar(31, i, 3, 0.8, 1.7) * nace(w / T, 0.1, 0.5))
		for q in hay:
			var c := ob.to_local(q[2].global_position) if _vale(q[2]) else (q[1] as Vector3) * Vector3(1, 0, 1)
			ob.golpe(q[0], c + Vector3.UP * 0.22, 0, "DestP", 0.8)
			var w := t - float(q[0])
			var k := suave((w - 0.05) / 0.12) * (1.0 - suave((w - s) / 0.25))
			for i in 2:
				ob.pon("OndaP", c + Vector3.UP * (0.05 + 0.11 * i), ry((1 - 2 * i) * 2.2 * t), Vector3(1, 1.2, 1) * (0.42 - 0.06 * i) * k)
			ob.alumbra(c + Vector3.UP * 0.4, PLATA, 1.4 * nace(w / 0.3, 0.12, 0.7)))
	_anotar(ctx, o, hay)


func tormenta_de_acero(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 2.4))
	var q: Node3D = ctx["quien"]
	var hay := []
	var o := obra(ctx, SALE, 1.7, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.12) / 0.10) * (1.0 - suave((t - 1.08) / 0.18))
		for i in 9:
			var g := -(16.0 * t + TAU * i / 9.0 * (1.0 if i % 2 == 1 else -1.0))
			ob.pon("LunaP", Vector3.UP * ([0.55, 1.0, 1.45][i % 3] + 0.10 * sin(9.0 * t + i)), ry(g) * rx(PI / 2.0 + 0.16 * (i % 3 - 1)),
					0.0 if k <= 0.01 else R * (0.62 + 0.30 * fposmod(i * 0.37, 1.0)) * (0.35 + 0.65 * k))
		for j in 4:
			var u := (t - 0.17 - 0.25 * j) / 0.42
			if u > 0.0 and u < 1.0:
				ob.pon("OndaP", Vector3.UP * (0.10 + 0.42 * (j % 3)), ry(3.0 * t + j) * rx(0.10 * (j % 2 - 0.5)), Vector3(1, 1.4 * (1.0 - 0.6 * u), 1) * R * (0.35 + 0.70 * sale(u)))
				ob.alumbra(Vector3.UP, PLATA, 1.5 * nace(u, 0.12, 0.7))
		for i in (0 if ob.poco else 12):
			var u := fposmod(t * 1.7 + i / 12.0, 1.0)
			var g := TAU * i / 12.0 + 9.0 * t
			ob.pon("Terron", Vector3(cos(g), 0, sin(g)) * R * (0.6 + 0.45 * u) + Vector3.UP * (0.05 + 0.5 * u), ry(g), 1.4 * k * nace(u, 0.2, 0.5))
		for i in hay.size():
			var x: Vector3 = hay[i][1]
			var h := _hacia(x)
			ob.golpe(hay[i][0], x, i, "DestP", 0.75)
			ob.esquirlas(hay[i][0], x, 5, 0.9, 30 + i, "EsquirlaP")
			ob.corte(float(hay[i][0]) - 0.02, x - h * 0.2, cara_a(h) * rz((1.2 if i % 2 == 0 else -1.2) + i), 0.62, "LunaP", 0.2))
	_anotar(ctx, o, hay)


## Mientras él baila en el centro, su sombra salta de uno a otro: aparece, corta y ya está en el siguiente.
func danza_de_cuchillas(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 5))
	var cada := float(ctx["mec"].get("cada", 0.3))
	var n := int(ctx["mec"].get("golpes", 10))
	var fin := SALE + cada * (n - 1)
	var q: Node3D = ctx["quien"]
	ctx["t_impacto"] = SALE
	var hay := []                                                # los golpes que entraron; si no hay a quién, corta el aire
	var o := obra(ctx, 0.0, fin + 1.0, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.05) / 0.25) * (1.0 - suave((t - fin - 0.15) / 0.30))
		ob.pon("PisoV", Vector3.UP * 0.02, ry(-0.7 * t), Vector3(R * k, 1.0, R * k))
		var j_va := int((t - SALE - 0.05) / cada)
		if t > SALE + 0.05 and j_va < n and hay.size() <= j_va:
			var g := 2.2 * j_va + 0.6
			hay.append([t, Vector3(sin(g) * R * 0.55, 1.0, cos(g) * R * 0.55), null])
		for j in hay.size():
			var tp: float = hay[j][0]
			if t - tp > 0.9:
				continue
			var p: Vector3 = hay[j][1]
			var g := 2.2 * j + 0.6
			var d := -Vector3(sin(g), 0, cos(g))
			var x := Vector3(p.x, 0, p.z) - d * 0.95
			var w := t - tp + 0.03
			var a := suave(w / 0.04) * (1.0 - suave((w - 0.17) / 0.12))
			if a > 0.01:
				ob.pon("Sombra" + "ABC"[j % 3], x + d * 0.45 * suave(w / 0.10), cara_a(d), Vector3(1, 0.25 + 0.75 * a, 1) * (0.60 + 0.40 * a) * 0.85)
			if j > 0:
				var p0: Vector3 = hay[j - 1][1]
				var dd := Vector3(p.x - p0.x, 0, p.z - p0.z)
				var v := (w + 0.02) / 0.12
				if v > 0.0 and v < 1.0 and dd.length() > 0.3:
					ob.pon("EstV", Vector3(p0.x, 0.75, p0.z) + dd * v, lleva(dd), Vector3(3.2, 3.2, 1.0) * nace(v, 0.3, 0.5))
			for i in 1 + j % 2:
				ob.corte(tp - 0.01 + 0.03 * i, p - d * 0.22, cara_a(d) * rz((1 - 2 * i) * (0.5 + 0.37 * (j % 4))), 1.0, "LunaV", 0.30)
			if hay[j][2] != null:
				ob.golpe(tp, p, j, "DestV", 0.85)
				ob.esquirlas(tp, p, 6, 1.0, 60 + j)
			ob.alumbra(p, VIOLETA, 1.8 * nace((t - tp) / 0.22, 0.12, 0.7))
			ob.humareda(tp + 0.10, x + Vector3.UP * 0.4, 3, 0.3, 0.5, "HumoN", 0.30, 70 + j)
		ob.onda(fin + 0.20, Vector3.ZERO, 0.4, R, "OndaV", 0.6))
	_anotar(ctx, o, hay)


# ------------------------------------------------------------------ Sombras

## Se hunde en su sombra; la sombra corre por el suelo y él sale detrás del otro. Lo mueve Lanzador._mover en t_mov.
func paso_sombrio(ctx: Dictionary) -> void:
	ctx["t_mov"] = 0.185
	var p = ctx.get("principal")
	var hay := _vale(p)
	var antes := [Vector3(0, 1.05, 1.3)]
	var b := [Vector3.ZERO]
	var o := obra(ctx, 0.0, 1.2, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(b[0]) if hay else Vector3.BACK
		ob.charco(0.0, 0.26, Vector3.ZERO, 0.85, 0)
		ob.humareda(0.04, Vector3.UP * 0.1, 6, 0.6, 0.6, "HumoN", 0.34, 1)
		if hay:
			ob.charco(0.13, 0.50, b[0], 0.85, 1)
			var u := (t - 0.09) / 0.10
			if u > 0.0 and u < 1.0:
				ob.pon("Charco", (b[0] as Vector3) * u + Vector3.UP * 0.025, cara_a(h), Vector3(0.34, 1, 0.9) * (0.5 + 0.5 * sin(PI * u)))
				ob.pon("EstV", (b[0] as Vector3) * minf(1.0, u + 0.1) + Vector3.UP * 0.06, cara_a(h), Vector3(4, 1, 1.5) * nace(u, 0.3, 0.4))
			ob.humareda(0.17, b[0] + Vector3.UP * 0.1, 8, 0.7, 0.7, "HumoN", 0.38, 2, 0.9)
		ob.corte(0.21, x + (h if hay else -h) * 0.22, cara_a(-h if hay else h) * rz(-1.75), 0.95, "LunaV", 0.30)
		if hay:
			ob.golpe(0.23, x, 0, "DestV", 0.9)
			ob.esquirlas(0.23, x, 9, 1.0, 1)
		ob.alumbra(x, VIOLETA, 1.9 * nace((t - 0.21) / 0.3, 0.12, 0.7)))
	if hay:
		b[0] = o.to_local(ctx.get("destino", p.global_position))


## Los jirones le suben desde los pies y lo borran: quedan el borde violeta y los dos ojos. Borrarlo lo hace su modelo (personaje_vivo.gd, borrado).
func invisible(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var sigue: bool = not ctx["solo_visual"]                       # a los del otro bando no se les muestra para dónde se fue
	obra(ctx, 0.0, 1.0, func(ob: Obra, t: float) -> void:
		if sigue and is_instance_valid(q):
			ob.global_position = q.global_position
		ob.charco(0.0, 0.75, Vector3.ZERO, 0.75, 0)
		for i in 16:
			var w := (t - 0.04 - 0.025 * i) / 0.55
			var g := 2.4 * i + 5.0 * w
			ob.pon("Jiron%d" % (i % 3), Vector3(cos(g), 0, sin(g)) * (0.62 - 0.18 * w) + Vector3.UP * 1.75 * w, ry(g), Vector3(0.7, 0.75, 0.7) * nace(w, 0.18, 0.5))
		for j in 2:
			var w := (t - 0.08 - 0.16 * j) / 0.5
			ob.pon("OndaV", Vector3.UP * (0.1 + 1.7 * w), ry(3.0 * w), 0.62 * nace(w, 0.15, 0.5))
		ob.alumbra(Vector3.UP, VIOLETA, 1.7 * nace((t - 0.05) / 0.8, 0.15, 0.6)))


## Tres zarpazos morados, más grandes que él, y el humo negro que les queda en los ojos.
func garra_sombria(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var s := float(ctx["mec"].get("estado", {}).get("s", 1.5))
	var antes := [Vector3(0, 1.05, 1.6)]
	var hay := []
	var o := obra(ctx, SALE, SALE + s + 0.4, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes) + Vector3.UP * 0.12
		var h := _hacia(x)
		var F := cara_a(h)
		for i in 3:
			ob.corte(SALE - 0.03 + 0.022 * i, x - h * 0.28 + F.x * 0.30 * (i - 1) + Vector3.UP * 0.10 * (1 - absi(i - 1)), F * rz(-1.95 + 0.10 * (i - 1)), 1.18 - 0.12 * absi(i - 1), "Rasguño", 0.42)
		ob.alumbra(x, VIOLETA, 2.2 * nace((t - SALE + 0.02) / 0.35, 0.12, 0.7))
		for q in hay:
			ob.golpe(q[0], q[1], 0, "DestV", 1.0)
			ob.esquirlas(q[0], q[1], 12, 1.2, 2)
			ob.humareda(q[0], q[1], 9, 0.55, 0.7, "HumoN", 0.36, 3, 0.3)
			if _vale(q[2]):                                      # la venda de humo: ciego
				var w := t - float(q[0])
				var k := suave((w - 0.1) / 0.15) * (1.0 - suave((w - s) / 0.2))
				var c := ob.to_local(q[2].global_position + Vector3.UP * _alto(q[2]) * 0.86)
				for i in 5:
					ob.pon("HumoN", c + Vector3(cos(3.0 * t + TAU * i / 5.0) * 0.26, 0.05 * sin(5.0 * t + i), sin(3.0 * t + TAU * i / 5.0) * 0.26), ry(3.0 * t + i), 0.17 * k * (1.0 + 0.15 * sin(6.0 * t + i))))
	_anotar(ctx, o, hay)


## Se deshace en humo y le cae encima por la espalda con las dos dagas.
func emboscada(ctx: Dictionary) -> void:
	ctx["t_mov"] = 0.15
	var p = ctx.get("principal")
	var hay := _vale(p)
	var antes := [Vector3(0, 1.05, 1.3)]
	var b := [Vector3(0, 0, 0)]
	var o := obra(ctx, 0.0, 1.2, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(b[0]) if hay else Vector3.BACK
		var F := cara_a(-h if hay else h)
		ob.humareda(0.03, Vector3.UP * 0.3, 14, 0.75, 0.75, "HumoN", 0.50, 1, 0.8)
		ob.charco(0.0, 0.20, Vector3.ZERO, 0.7, 0)
		if hay:
			ob.humareda(0.13, b[0] + Vector3.UP * 1.5, 10, 0.6, 0.55, "HumoN", 0.44, 2, 0.2)
		for i in 2:
			var sg := 1.0 - 2.0 * i
			ob.corte(0.185 + 0.02 * i, x + (h if hay else -h) * 0.24, F * rz(PI + sg * 0.42), 1.30, "LunaV", 0.38)
			var u := (t - 0.15) / 0.12
			if hay and u > 0.0 and u < 1.0:
				ob.pon("EstV", (b[0] as Vector3) * (1.0 - 0.35 * u) + Vector3(x.x, 0, x.z) * 0.35 * u + Vector3.UP * (2.2 - 1.6 * u) + F.x * 0.2 * sg,
						lleva(Vector3(0, -1, 0) - h * 0.45), Vector3(2.2, 2.2, 1.0) * nace(u, 0.2, 0.5))
		if hay:
			ob.golpe(0.215, x, 0, "DestV", 1.35)
			ob.esquirlas(0.215, x, 16, 1.3, 4, "Esquirla", 0.42, 2.2)
			ob.onda(0.24, Vector3(x.x, ob.to_local(ctx["punto"]).y, x.z), 0.3, 1.8, "OndaV")
		ob.alumbra(x, VIOLETA, 3.0 * nace((t - 0.2) / 0.4, 0.1, 0.7)))
	if hay:
		b[0] = o.to_local(ctx.get("destino", p.global_position))


## Tres sombras se despegan del suelo, con sus ojos amarillos, y salen a cortar por su cuenta. Dónde andan y cuándo pegan lo lleva Lanzador._invocar.
func mil_sombras(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dura := float(ctx["mec"].get("duracion", 8))
	obra(ctx, 0.0, 1.4, func(ob: Obra, t: float) -> void:
		ob.charco(0.06, 1.0, Vector3.ZERO, 1.3, 0)
		ob.humareda(0.16, Vector3.UP * 0.1, 8, 1.0, 0.8, "HumoN", 0.36, 5, 0.5)
		ob.onda(SALE, Vector3.ZERO, 0.3, 2.5, "OndaV", 0.6)
		ob.alumbra(Vector3.UP, VIOLETA, 2.4 * nace((t - SALE) / 0.7, 0.1, 0.7)))
	ctx["crear_invocacion"] = func(i: int) -> Node3D:
		var nodo := Node3D.new()
		var ob := Obra.new()
		var antes := [Vector3.INF, Vector3(sin(TAU * i / 3.0), 0, cos(TAU * i / 3.0)), 0.0]      # dónde estaba, hacia dónde mira y cuánto corre
		var golpes := []
		ob.dur = 60.0
		ob.poco = _calidad(q) >= 2
		ob.top_level = true
		ob.set_meta("golpes", golpes)
		ob.paso = func(o: Obra, t: float) -> void:
			if not nodo.is_inside_tree():
				return
			var va := nodo.global_position
			o.global_transform = Transform3D(Basis.IDENTITY, va)
			if antes[0] != Vector3.INF:
				var v: Vector3 = (va - antes[0]) * Vector3(1, 0, 1)
				antes[2] = lerpf(antes[2], 1.0 if v.length() > 0.015 else 0.0, 0.25)
				if v.length() > 0.015:
					antes[1] = v.normalized()
			antes[0] = va
			var k := suave((t - SALE - 0.06 * i) / 0.32) * (1.0 - suave((t - dura + 0.35) / 0.3))
			if k <= 0.01:
				return
			var lado := Vector3(cos(TAU * i / 3.0), 0, sin(TAU * i / 3.0)) * 0.55 * suave((t - 0.45) / 0.6)      # abiertas alrededor del otro, y no una encima de otra
			var pose := "C"
			var salta := 0.0
			for j in golpes.size():
				var w: float = t - float(golpes[j][0])
				if w > 1.0:
					continue
				var p: Vector3 = o.to_local(golpes[j][1])
				var d := _hacia(p - lado)
				if w < 0.34:
					antes[1] = d
					pose = "A" if (j + i) % 2 == 0 else "B"
					salta = 0.28 * sin(PI * w / 0.34)
				o.corte(float(golpes[j][0]) + 0.01, p - d * 0.2, cara_a(d) * rz((1.0 if (j + i) % 2 == 0 else -1.0) * (0.8 + 0.3 * i)), 0.80, "LunaV", 0.26)
				o.golpe(golpes[j][0], p, j, "DestV", 0.6)
				o.esquirlas(golpes[j][0], p, 4, 0.8, 100 + i * 8 + j)
			var di: Vector3 = antes[1]
			o.pon("Sombra" + pose, lado + di * salta + Vector3.UP * (0.015 * sin(5.0 * t + i) + 0.10 * antes[2] * absf(sin(9.0 * t + i))), cara_a(di), Vector3(1, k, 1) * (0.55 + 0.45 * k) * 0.82)
			for j in 3:
				ob.pon("Jiron%d" % j, lado + Vector3(cos(2.1 * j + i), 0, sin(2.1 * j + i)) * 0.24, ry(j), Vector3(0.45, 0.5, 0.45) * k * nace(fposmod(t * 1.5 + j / 3.0 + i * 0.21, 1.0), 0.25, 0.5))
			if antes[2] > 0.3:
				o.pon("EstV", lado + Vector3.UP * 0.6 - di * 0.2, cara_a(di), Vector3(3, 3, 0.8) * antes[2] * k)
		nodo.add_child(ob)
		nodo.set_meta("obra", ob)
		return nodo
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		var ob: Obra = nodo.get_meta("obra")
		ob.get_meta("golpes").append([ob.t, obj.global_position + Vector3.UP * _alto(obj) * 0.58])


# ------------------------------------------------------------------ Trucos

## El verde corre por las dos hojas y gotea mientras dure. Los tajos de esos segundos salen verdes (basico).
func dagas_envenenadas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dura := float(ctx["mec"].get("duracion", 8))
	q.vivo.set_meta(VENENO, _ahora() + dura)
	var gotas := []                                              # [cuándo, de dónde, a qué altura está el suelo]
	var manda := [0.30]
	obra(ctx, 0.0, dura + 0.6, func(ob: Obra, t: float) -> void:
		if not _con_vivo(q) or not q.vivo.con_arma:
			return
		ob.global_position = q.global_position
		var filo := {}
		for l in ["D", "I"]:
			filo[l] = ob.to_local(q.vivo.filo(l))
		for j in 2:
			ob.golpe(0.20 + 0.20 * j, filo["D"], j, "DestG", 0.55)
		var k := suave((t - 0.18) / 0.2) * (1.0 - suave((t - dura) / 0.3))
		for l in filo:
			ob.pon("DestG", filo[l], rz(4.0 * t), 0.15 * k * (1.0 + 0.2 * sin(14.0 * t)))
		ob.alumbra(filo["D"], VERDE, 0.8 * k)
		if t > float(manda[0]) and t < dura:
			manda[0] = t + (0.12 if t < 2.0 else 0.30) * (2.0 if ob.poco else 1.0)
			var l := "D" if gotas.size() % 2 == 0 else "I"
			gotas.append([t, ob.to_global(filo[l]), q.global_position.y])
		for i in range(maxi(0, gotas.size() - 14), gotas.size()):
			var w: float = t - float(gotas[i][0])
			var de: Vector3 = gotas[i][1]
			var piso: float = float(gotas[i][2]) + 0.03
			var y := de.y - 4.9 * w * w
			if y > piso:
				ob.pon("Veneno", ob.to_local(Vector3(de.x, y, de.z)), Basis.IDENTITY, Vector3(1, 1.0 + 1.2 * w, 1) * 1.15 * suave(w / 0.08))
			else:
				var v := w - sqrt(maxf(0.0, de.y - piso) / 4.9)
				if v < 0.5:
					ob.pon("Mancha", ob.to_local(Vector3(de.x, piso - 0.01, de.z)), ry(i), 0.13 * sale(v * 5.0) * (1.0 - suave((v - 0.25) / 0.25)))
		ob.onda(0.20, Vector3.ZERO, 0.25, 1.0, "OndaG", 0.7))


## Estalla a sus pies y la nube llena el círculo: gris, lenta, con él adentro. Si camina, la nube lo sigue de a poco, porque ciega a los que tiene cerca.
func bomba_de_humo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var R := float(ctx["mec"].get("radio", 3))
	var D := float(ctx["mec"].get("duracion", 4)) + 0.22
	var c := Vector3(0, 0, 0.95)
	obra(ctx, SALE, D + 1.1, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q) and t > 0.8:
			ob.global_position = ob.global_position.lerp(q.global_position, 1.0 - exp(-3.0 * ob.get_process_delta_time()))
		ob.golpe(0.22, c + Vector3.UP * 0.12, 0, "DestP", 1.1)
		ob.esquirlas(0.22, c + Vector3.UP * 0.1, 10, 1.1, 0, "EsquirlaP", 0.4, 2.4)
		ob.onda(0.22, Vector3.ZERO, 0.3, R, "OndaP")
		var n := 36 if ob.poco else 64
		for i in n:
			var g := 2.4 * i
			var r := R * sqrt((i + 0.5) / n) * 0.94
			var w := t - 0.22 - 0.10 * (r / R) - 0.02 * azar(41, i)
			var k := suave(w / 0.38) * (1.0 - suave((t - D - 0.008 * i) / 0.55))
			if w <= 0.0 or k <= 0.01:
				continue
			var g2 := g + 0.16 * t * (1.0 if i % 2 == 1 else -1.0)
			var x := c.lerp(Vector3(cos(g2), 0, sin(g2)) * r, sale(w / 0.55))
			var e := 1.0 - 0.30 * r / R
			if i % 3 != 0:
				ob.pon("HumoG", x + Vector3.UP * (0.10 + 0.22 * azar(41, i, 1) + 0.05 * sin(1.7 * t + i)), ry(g + 0.3 * t) * rx(0.2 * sin(t + i)), Vector3(1.15, 0.85, 1.15) * (0.60 + 0.34 * azar(41, i, 2)) * e * k)
			else:
				var u := fposmod(t * 0.42 + azar(41, i, 3), 1.0)
				ob.pon("HumoG", x + Vector3.UP * (0.30 + 1.05 * e * u), ry(g + 0.8 * t), (0.62 + 0.30 * azar(41, i, 4)) * e * k * nace(u, 0.30, 0.55))
		ob.alumbra(c + Vector3.UP * 0.4, PLATA, 2.6 * nace((t - 0.22) / 0.3, 0.08, 0.8)))


## Una nube roja en abanico y, al rato, todos estornudan.
func saco_de_pimienta(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("alcance", 3))
	var abre := deg_to_rad(float(ctx["mec"].get("angulo", 80)) / 2.0)
	var q: Node3D = ctx["quien"]
	var a := [Vector3(0.2, 1.05, 0.6)]
	var hay := []
	ctx["t_impacto"] = 0.12
	var o := obra(ctx, SALE, 2.4, func(ob: Obra, t: float) -> void:
		for i in (16 if ob.poco else 30):
			var an := abre * azar(51, i, 0, -1.0, 1.0)
			var d := Vector3(sin(an), azar(51, i, 1, -0.10, 0.16), cos(an))
			var w := (t - SALE - 0.10 * azar(51, i, 2)) / azar(51, i, 3, 0.8, 1.35)
			if w > 0.0 and w < 1.0:
				var s := sale(w * 1.5)
				var x: Vector3 = a[0] + d * R * azar(51, i, 4, 0.35, 1.0) * s
				x.y = maxf(0.12, x.y - 0.25 * w - 0.50 * s)
				ob.pon("HumoR", x, ry(i + w) * rx(w), (0.16 + 0.44 * sale(w)) * azar(51, i, 5, 0.7, 1.15) * nace(w, 0.10, 0.60))
		for i in (0 if ob.poco else 56):
			var an := abre * azar(52, i, 0, -1.0, 1.0)
			var T := azar(52, i, 1, 0.5, 0.95)
			var w := t - SALE - 0.08 * azar(52, i, 2)
			if w > 0.0 and w < T:
				var x: Vector3 = a[0] + Vector3(sin(an), 0, cos(an)) * R * azar(52, i, 3, 0.4, 1.05) * sale(w / T * 1.1)
				x.y = maxf(0.04, x.y + 1.3 * azar(52, i, 4, -0.2, 1.0) * w - 2.2 * w * w)
				ob.pon("Grano" if i % 3 != 0 else "Grano1", x, rx(9.0 * w + i) * ry(7.0 * w), azar(52, i, 5, 0.8, 1.7) * nace(w / T, 0.06, 0.4))
		for n in hay.size():
			ob.golpe(hay[n][0], hay[n][1], n, "DestR", 0.55)
			var de = hay[n][2]
			if not _vale(de):
				continue
			for j in 2:                                          # ¡achís!
				var w := (t - float(hay[n][0]) - 0.55 - 0.62 * j) / 0.42
				if w > 0.0 and w < 1.0:
					var b := ob.to_local(de.global_position + Vector3.UP * _alto(de) * 0.82)
					var h := _hacia(b)
					for i in 4:
						ob.pon("HumoR", b - h * (0.30 + 0.75 * sale(w)) + Vector3(0.18 * (i - 1.5) * w, 0.12 * sin(i * 2.0) * w, 0), ry(i), 0.16 * nace(w, 0.15, 0.6))
		ob.alumbra(a[0], FUEGO, 1.4 * nace((t - SALE) / 0.3, 0.1, 0.8)))
	if _con_vivo(q):
		a[0] = o.to_local(q.vivo.palma("D")) + Vector3.UP * 0.05
	_anotar(ctx, o, hay)


## Sale rodando de su mano y se queda ahí, brillando apenas. El primero que lo toca se lleva la sorpresa.
func cascabel_trampa(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var dir: Vector3 = ctx["dir"]
	var rueda := func(ob: Obra, t: float) -> void:
		var w := t - 0.23
		var k := 1.0 - suave((t - ob.dur + 0.4) / 0.4)
		if w <= 0.0 or k <= 0.01:
			return
		var u := minf(1.0, w / 0.42)
		var x := ob.global_transform.basis.inverse() * (-dir * 0.95 * (1.0 - sale(u))) + Vector3.UP * (0.32 * (1.0 - u) * absf(cos(PI * 1.5 * u)) + 0.01)
		ob.pon("Cascabel", x, rz(exp(-3.0 * w) * sin(30.0 * w) * 0.35) * ry(0.4), k)
		var p := fposmod(w * 0.8, 1.0)
		ob.pon("OndaO", x * Vector3(1, 0, 1) + Vector3.UP * 0.02, ry(0.4 * t), (0.22 + 0.55 * sale(p)) * nace(p, 0.1, 0.6) * k * (1.0 if w > 0.42 else 0.0))
		ob.pon("DestO", x + Vector3.UP * 0.3, rz(w), 0.35 * nace((w - 0.42) / 0.3, 0.2, 0.6))
	if ctx["solo_visual"]:                                       # la de otro: se ve que tira algo, pero no dónde quedó
		_obra_en(ctx["escena"], q.global_position + dir * float(ctx["mec"].get("alcance", 2)), dir, q, 0.0, 1.2, rueda)
		return
	var m := Obra.new()
	m.dur = float(ctx["mec"].get("duracion", 20)) + 5.0
	m.paso = rueda
	m.poco = _calidad(q) >= 2
	ctx["modelo_trampa"] = m
	var escena: Node = ctx["escena"]
	var R := float(ctx["mec"].get("radio", 1.5))
	ctx["al_activar_trampa"] = func(pos: Vector3, _obj: Node3D, modelo: Node3D) -> void:
		modelo.visible = false
		if is_instance_valid(escena):
			_obra_en(escena, pos, Vector3.BACK, null, 0.0, 1.2, _cascabelazo.bind(R)).poco = m.poco


static func _cascabelazo(ob: Obra, z: float, R: float) -> void:
	ob.golpe(0.0, Vector3.UP * 0.45, 1, "DestO", 1.75)
	ob.onda(0.0, Vector3.ZERO, 0.25, R + 0.25, "OndaO", 0.55)
	for j in 3:
		var u := (z - 0.05 * j) / 0.40
		if u > 0.0 and u < 1.0:
			ob.pon("OndaO", Vector3.UP * (0.35 + 0.30 * j), rx(0.5 * (j - 1)) * ry(u), Vector3(1, 1.3, 1) * (0.2 + 1.1 * sale(u)) * (1.0 - 0.5 * u))
	for i in (17 if ob.poco else 34):
		var g := azar(61, i, 0, 0.0, TAU)
		var v := azar(61, i, 1, 0.6, 2.1)
		var T := azar(61, i, 2, 0.6, 1.1)
		if z > 0.0 and z < T:
			ob.pon("Chispita", Vector3(cos(g) * v * z, maxf(0.04, 0.3 + azar(61, i, 3, 1.6, 4.4) * z - 4.9 * z * z), sin(g) * v * z), rx(8.0 * z + i), azar(61, i, 4, 0.9, 1.9) * nace(z / T, 0.05, 0.4))
	ob.alumbra(Vector3.UP * 0.6, ORO, 3.2 * nace(z / 0.5, 0.08, 0.8))


## El trébol dorado se estampa en el otro, gira una vez y revienta en monedas que saltan y rebotan.
func golpe_de_suerte(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var antes := [Vector3(0, 1.05, 1.4)]
	var piso := [Vector3.ZERO]
	obra(ctx, SALE, 2.2, func(ob: Obra, t: float) -> void:
		if t < SALE + 0.28 or piso[0] == Vector3.ZERO:
			_pecho(ob, p, antes)
			piso[0] = ob.to_local(p.global_position) if _vale(p) else Vector3(0, 0, 1.4)
		var x: Vector3 = antes[0]
		var c: Vector3 = piso[0]
		var h := _hacia(x)
		ob.golpe(SALE, x, 0, "DestO", 1.4)
		ob.corte(SALE - 0.02, x - h * 0.2, cara_a(h) * rz(0.8), 1.1, "LunaO", 0.30)
		ob.corte(SALE, x - h * 0.2, cara_a(h) * rz(-0.8), 1.1, "LunaO", 0.30)
		var u := (t - SALE) / 0.30
		if u > 0.0 and u < 1.0:
			ob.pon("Trebol", x - h * 0.30 + Vector3.UP * 0.15, cara_a(-h) * rz(1.6 * (1.0 - sale(u))), 1.55 * (0.35 + 0.65 * sale(u * 2.0)) * (1.0 + 0.10 * sin(PI * u)) * (1.0 - suave((u - 0.88) / 0.12)))
		var tb := SALE + 0.28
		var z := t - tb
		ob.golpe(tb, x + Vector3.UP * 0.15, 1, "DestO", 1.7)
		ob.onda(tb, c, 0.3, 2.0, "OndaO")
		for i in (13 if ob.poco else 26):
			var T := azar(71, i, 0, 1.0, 1.6)
			if z <= 0.0 or z >= T:
				continue
			var g := azar(71, i, 1, 0.0, TAU)
			var v := azar(71, i, 2, 0.5, 1.9)
			var vy := azar(71, i, 3, 2.0, 4.6)
			var y0 := x.y - c.y + 0.1
			var t1 := (vy + sqrt(vy * vy + 19.6 * maxf(0.0, y0 - 0.11))) / 9.8
			var y := y0 + vy * z - 4.9 * z * z
			var r := v * z
			if z >= t1:
				y = 0.11 + maxf(0.0, 1.7 * (z - t1) - 4.9 * (z - t1) * (z - t1))
				r = v * (t1 + 0.35 * (z - t1))
			ob.pon("Moneda", c + Vector3(cos(g) * r, y, sin(g) * r), ry(g + 3.0 * z) * rx(13.0 * minf(z, t1) + i), azar(71, i, 4, 0.85, 1.25) * suave(z / 0.05) * (1.0 - suave((z - T + 0.15) / 0.15)))
		for i in 12:
			var d := Vector3(cos(2.4 * i), 0.6, sin(2.4 * i)).normalized()
			ob.pon("EstO", x + d * (0.3 + 1.5 * sale(z / 0.6)), lleva(d), 0.7 * nace(z / 0.6, 0.1, 0.6))
		ob.alumbra(x, ORO, 3.0 * nace((t - SALE) / 0.7, 0.1, 0.7)))
