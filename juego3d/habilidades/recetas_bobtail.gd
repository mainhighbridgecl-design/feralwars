extends RefCounted
## El Bobtail japonés cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd), él y ella: los tres cortes de siempre y sus quince habilidades de Samurái.
## Las llaman Recetas.dibujar y personaje_vivo.gd (_pegar), en la pantalla de cada uno. Los alcances, las áreas y el daño son los de habilidades.json, y las reglas del samurái
## (la serie de cuatro, la guardia, el duelo) siguen en samurai.gd.
##
## Es la misma cuenta que filmó su película (herramientas/bobtail_trucos.py): cada habilidad es una función que, dado el segundo, pone cada pieza en su lugar. Las piezas
## están en arte3d/vivos/gato_gato_rubio/efectos.glb. Todo nace del filo, de los pétalos que lo siguen y de su voluntad: rosado la katana, dorado el ki, rojo el grito, blanca la luna.
##
## Los segundos se cuentan desde que empieza el gesto. Las que pegan con la hoja se dibujan recién a los 0,2 s (GolpeArma.PREPARA), que es cuando entra el corte: por eso parten en 0,2.

const PIEZAS := "res://arte3d/vivos/gato_gato_rubio/efectos.glb"
const Yo := preload("res://juego3d/habilidades/recetas_bobtail.gd")        # la clase de adentro (Obra) solo alcanza las funciones de este archivo por su nombre
const HABILIDADES := ["tajo_del_cerezo", "corte_en_cruz", "corte_ascendente", "hoja_de_luna", "tormenta_de_cerezos", "guardia_de_acero", "kiai", "contragolpe", "postura_de_la_grulla",
		"voluntad_inquebrantable", "paso_fugaz", "onda_de_filo", "filo_de_viento", "mil_filos", "duelo_de_honor"]
const SALE := 0.2
const ROSA := Color(1.0, 0.45, 0.70)
const ORO := Color(1.0, 0.78, 0.28)
const LUNA := Color(0.86, 0.94, 1.0)
const ROJO := Color(1.0, 0.28, 0.15)

const Kit := preload("res://juego3d/habilidades/kit.gd")

static var _mallas := {}


static func tiene(id: String, quien) -> bool:
	return id.begins_with("gato_rubio__") and id.get_slice("__", 1) in HABILIDADES and es_el(quien)


## Las habilidades del Samurái son las mismas para todas las razas que pueden serlo: estas son solo para él y para ella.
static func es_el(quien) -> bool:
	return _con_vivo(quien) and str(quien.vivo.raza).begins_with("gato_gato_rubio") and quien.vivo.clase == ""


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


## Lo que es luz va sin sombra; las estelas y los haces dejan ver lo que hay detrás; lo demás (pétalos, la grulla, el estandarte) recibe la luz del lugar.
static func _material(de: StandardMaterial3D) -> Material:
	var luz := de.emission * de.emission_energy_multiplier if de.emission_enabled else Color.BLACK
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	if de.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true                                 # la neblina le sumaría blanco a lo que es pura luz
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		m.vertex_color_use_as_albedo = false
		m.albedo_color = Color(de.emission.r, de.emission.g, de.emission.b, 0.05 if de.resource_name.begins_with("Haz") else 0.46)      # mezclado y no sumado: de día, sumado se ve blanco
	elif de.resource_name == "Pet":                          # los pétalos, con sus colores y luz propia: a contraluz se veían como hojas secas
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true
	elif maxf(luz.r, maxf(luz.g, luz.b)) > 0.5:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true
		m.vertex_color_use_as_albedo = false
		m.albedo_color = de.emission
	else:
		m.albedo_color = de.albedo_color.lightened(0.35)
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
	func corte(t0: float, x: Vector3, giro: Basis, e: float, malla_ := "LunaR", dura := 0.24) -> void:
		var u := (t - t0) / dura
		if u >= 0.0 and u < 1.0:
			var alto := 1.0 if u < 0.35 else 1.0 - 0.55 * Yo.suave((u - 0.35) / 0.65)
			pon(malla_, x, giro, Vector3(1, alto, 1) * e * (0.82 + 0.26 * Yo.sale(u * 1.5)) * (1.0 if u < 0.6 else 1.0 - Yo.suave((u - 0.6) / 0.4) * 0.6))

	func golpe(tp: float, x: Vector3, k := 0, dest := "DestR", e := 0.6) -> void:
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

	## Pétalos que revientan de c, se frenan en el aire y bajan planeando.
	func lluvia(t0: float, c: Vector3, n := 14, r := 0.8, dura := 1.1, e := 1.0, k := 0, hacia := Vector3.ZERO, sube := 1.0, cae := 1.0) -> void:
		if t <= t0 or t > t0 + dura * 1.3 + 0.05:
			return
		for i in (n / 2 if poco else n):
			var T := dura * Yo.azar(k, i, 0, 0.7, 1.25)
			var w := t - t0 - 0.05 * Yo.azar(k, i, 1)
			var u := w / T
			if u <= 0.0 or u >= 1.0:
				continue
			var g := Yo.azar(k, i, 2, 0.0, TAU)
			var x := c + Vector3(cos(g), Yo.azar(k, i, 3, -0.2, 0.9) * sube, sin(g)) * r * Yo.azar(k, i, 4, 0.35, 1.0) * Yo.sale(u * 1.3) + hacia * Yo.sale(u * 1.3) * Yo.azar(k, i, 5, 0.5, 1.1)
			x += Vector3(sin(5.0 * u + i) * 0.10 * u, -cae * 0.85 * u * u * T, cos(4.0 * u + i) * 0.10 * u)
			pon("Petalo%d" % (i % 3), Vector3(x.x, maxf(0.03, x.y), x.z), Yo.ry(4.0 * w + i) * Yo.rx(5.0 * w + 2.0 * i) * Yo.rz(3.0 * w), e * Yo.azar(k, i, 6, 0.8, 1.35) * Yo.nace(u, 0.08, 0.35))

	## Pétalos en remolino alrededor suyo.
	func ronda(k: float, R: float, n := 26, k0 := 0, v := 3.4, alto := 2.0, e := 1.0) -> void:
		if k < 0.01:
			return
		for i in (n / 2 if poco else n):
			var u := fposmod(t * Yo.azar(k0, i, 0, 0.28, 0.5) + Yo.azar(k0, i, 1), 1.0)
			var g := Yo.azar(k0, i, 2, 0.0, TAU) - v * t * Yo.azar(k0, i, 3, 0.8, 1.2)
			var r := R * (0.30 + 0.70 * u) * Yo.azar(k0, i, 4, 0.8, 1.05)
			pon("Petalo%d" % (i % 3), Vector3(cos(g) * r, 0.10 + alto * u, sin(g) * r), Yo.ry(-g) * Yo.rx(6.0 * t + i) * Yo.rz(4.0 * t), e * k * Yo.azar(k0, i, 5, 0.9, 1.5) * Yo.nace(u, 0.15, 0.25))

	func chispas(t0: float, c: Vector3, n := 14, v := 2.6, dura := 0.55, k := 0, malla_ := "Chispita", e := 1.0, hacia := Vector3.ZERO) -> void:
		var z := t - t0
		if z <= 0.0 or z > dura * 1.2:
			return
		for i in (n / 2 if poco else n):
			var g := Yo.azar(k, i, 0, 0.0, TAU)
			var T := dura * Yo.azar(k, i, 1, 0.6, 1.2)
			if z < T:
				var x := c + (Vector3(cos(g), Yo.azar(k, i, 2, -0.2, 1.2), sin(g)) * v * Yo.azar(k, i, 3, 0.3, 1.0) + hacia) * z * (1.0 - 0.35 * z / T) - Vector3.UP * 4.2 * z * z
				pon(malla_, Vector3(x.x, maxf(0.03, x.y), x.z), Yo.rx(9.0 * z + i), e * Yo.azar(k, i, 4, 0.7, 1.5) * Yo.nace(z / T, 0.05, 0.45))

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

## El corte del ataque básico (personaje_vivo.gd, _pegar): uno por gesto y tres pétalos. El de arriba parte el aire de punta a punta. Lleva el color de la rareza de su katana.
## ritmo: cuánto más rápido va el gesto que en 0,8 s.
static func basico(v: Node3D, q: Node3D, clip: String, ritmo: float) -> void:
	if int(v._calidad) >= 3 or not v.is_inside_tree() or q == null or not is_instance_valid(q) or q.get_parent() == null:
		return
	var c := "O" if str(v.equipo.get("arma", "superior")) == "legendario" else ("R" if clip == "Ataque3" else "B")
	var antes := [Vector3(0, 1.05, 1.25)]
	var o := _obra_en(q.get_parent(), q.global_position, v.global_transform.basis.z, q, 0.0, 1.3, func(ob: Obra, t: float) -> void:
		if t < 0.40 and is_instance_valid(v) and is_instance_valid(q):
			var z: Vector3 = v.global_transform.basis.z
			ob.global_position = q.global_position
			ob.rotation.y = atan2(z.x, z.z)
		var x: Vector3 = antes[0]
		var e = v.enemigo_cerca if is_instance_valid(v) else null
		if _vale(e):
			var p := ob.to_local(e.global_position + Vector3.UP * _alto(e) * 0.58)
			if Vector2(p.x, p.z).length() < 3.0 and p.z > 0.0:
				x = p
				antes[0] = p
		var h := _hacia(x)
		var F := cara_a(h)
		var f := x - h * 0.22
		if clip == "Ataque3":
			ob.corte(0.28, f, F * rz(PI / 2.0), 0.98, "Luna" + c, 0.28)
			ob.onda(0.32, Vector3(x.x, 0, x.z), 0.2, 0.95, "OndaO" if c == "O" else "OndaR", 0.34)
		else:
			ob.corte(0.28, f, F * rz(-0.85 if clip == "Ataque1" else 2.25), 0.84, "Luna" + c, 0.24)
		ob.lluvia(0.32, x, 10 if clip == "Ataque3" else 5, 0.55, 0.8, 0.9, 3)
		if _vale(e):
			ob.golpe(0.32, x, 0, "Dest" + c, 0.75 if clip == "Ataque3" else 0.55)
			ob.esquirlas(0.32, x, 6, 0.8, 5, "EsquirlaB"))
	o.ritmo = ritmo


## El cuarto golpe seguido al mismo enemigo (samurai.gd): una sola línea blanca que lo cruza, un instante de silencio, y se abre en flor.
static func corte_limpio(esc: Node, j: Node3D, obj: Node3D) -> void:
	var d := obj.global_position - j.global_position
	var antes := [Vector3(0, 1.0, maxf(0.4, Vector2(d.x, d.z).length()))]
	_obra_en(esc, j.global_position, Vector3(d.x, 0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.05 else Vector3.BACK, j, 0.0, 1.5, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, obj, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		var u := (t + 0.02) / 0.42
		if u < 1.0:
			ob.pon("Raya", x - h * 0.25, F * rz(-0.62), Vector3(1.75 * sale(u * 4.0), 1.5 * (1.0 - suave((u - 0.3) / 0.7)), 1.5))
		u = (t - 0.12) / 0.36
		ob.pon("Flor", x - h * 0.30, F * rz(0.8 * u), 0.75 * sale(u * 2.0) * nace(u, 0.02, 0.45))
		ob.golpe(0.12, x, 0, "DestB", 1.1)
		ob.lluvia(0.12, x, 16, 0.9, 1.1, 1.1, 9)
		ob.alumbra(x, ROSA, 2.2 * nace(t / 0.4, 0.2, 0.6)))


# ------------------------------------------------------------------ Katana

func tajo_del_cerezo(ctx: Dictionary) -> void:
	var hay := []
	var o := obra(ctx, SALE, 2.1, func(ob: Obra, t: float) -> void:
		for i in 3:
			ob.corte(SALE - 0.05 + [0.0, 0.02, 0.035][i], Vector3.UP * [1.00, 1.10, 0.92][i], rx(PI / 2.0) * rz(0.12 * (1 - i)), [2.35, 1.95, 1.50][i], "LunaB" if i == 1 else "LunaR", 0.36)
		for j in 3:
			var a := deg_to_rad(-46.0 + 46.0 * j)
			var d := Vector3(sin(a), 0, cos(a))
			ob.lluvia(SALE - 0.02 + 0.03 * j, d * 1.3 + Vector3.UP * 1.05, 12, 0.75, 1.4, 1.15, 10 + j, d, 0.8)
		for i in hay.size():
			ob.golpe(hay[i][0], hay[i][1], i, "DestR", 0.85)
			ob.esquirlas(hay[i][0], hay[i][1], 7, 1.0, 20 + i)
		ob.alumbra(Vector3(0, 1, 1.2), ROSA, 2.4 * nace((t - SALE + 0.03) / 0.4, 0.12, 0.7)))
	_anotar(ctx, o, hay)


## Una equis dorada queda escrita sobre el otro, late una vez y se rompe en chispas.
func corte_en_cruz(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var cada := float(ctx["mec"].get("cada", 0.25))
	var antes := [Vector3(0, 1.05, 1.4)]
	obra(ctx, SALE, 1.9, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes) + Vector3.UP * 0.10
		var h := _hacia(x)
		var F := cara_a(h)
		var c := x - h * 0.42
		var tb := SALE + cada + 0.5
		for i in 2:
			var tp := SALE + cada * i
			var a := -0.80 + 1.60 * i
			ob.corte(tp - 0.04, x - h * 0.25, F * rz(a), 1.12, "LunaO", 0.28)
			ob.golpe(tp, x, i, "DestO", 0.80 + 0.3 * i)
			ob.esquirlas(tp, x, 6, 0.9, i, "EsquirlaB")
			var u := (t - tp + 0.02) / 0.10
			if u > 0.0 and t < tb:
				var k := suave(u) * (1.0 + 0.16 * nace((t - tb + 0.31) / 0.20, 0.5, 0.5))
				ob.pon("RayaO", c, F * rz(a), Vector3(1.12 * k, 2.6 * k, 2.0))
		ob.chispas(tb, c, 34, 3.0, 0.7, 1, "Chispita", 1.3)
		ob.golpe(tb, c, 5, "DestO", 1.5)
		var u := (t - tb) / 0.4
		if u > 0.0 and u < 1.0:
			ob.pon("OndaO", c, F * rx(PI / 2.0), (0.3 + 1.0 * sale(u)) * Vector3(1, 1.0 - u, 1))
		ob.lluvia(SALE + cada, x, 8, 0.7, 1.0, 0.9, 4)
		ob.alumbra(c, ORO, 1.6 * suave((t - SALE) / 0.05) * (1.0 - suave((t - tb) / 0.35))))


func corte_ascendente(ctx: Dictionary) -> void:
	var hay := []
	var o := obra(ctx, SALE, 2.2, func(ob: Obra, t: float) -> void:
		for i in 3:
			ob.corte(SALE - 0.05 + 0.035 * i, Vector3(0, 1.0 + 0.12 * i, 1.0 + 0.45 * i), ry(-PI / 2.0 + 0.20 * (i - 1)) * rz(-1.2), 1.35 - 0.12 * i, "LunaB" if i == 1 else "LunaR", 0.40)
		for i in 5:
			var u := (t - SALE - 0.035 * i) / 0.45
			var a := deg_to_rad(-34.0 + 17.0 * i)
			var d := Vector3(sin(a), 0, cos(a))
			if u > 0.0 and u < 1.0:
				ob.pon("EstR", d * (1.0 + 1.3 * sale(u)) + Vector3.UP * (0.2 + 2.6 * sale(u)), lleva(Vector3.UP + d * 0.35), Vector3(1.6, 1.6, 1.0) * nace(u, 0.15, 0.6))
			ob.lluvia(SALE + 0.03 * i, d * (1.1 + 0.35 * (i % 2)) + Vector3.UP * 0.5, 7, 0.45, 1.6, 1.15, 30 + i, Vector3.UP * 1.7 + d * 0.4, 1.0, 0.9)
		for i in (6 if ob.poco else 12):                         # la tierra que levanta
			var a := deg_to_rad(-40.0 + 80.0 * (i + 0.5) / 12.0)
			var w := t - SALE - 0.01 * i
			var T := azar(31, i, 0, 0.35, 0.6)
			if w > 0.0 and w < T:
				ob.pon("Terron", Vector3(sin(a), 0, cos(a)) * (1.0 + 1.6 * azar(31, i, 1)) + Vector3.UP * maxf(0.02, 2.8 * azar(31, i, 2, 0.5, 1.0) * w - 5.0 * w * w), ry(6.0 * w + i), azar(31, i, 3, 0.8, 1.7) * nace(w / T, 0.1, 0.5))
		for i in hay.size():
			ob.golpe(hay[i][0], hay[i][1], i, "DestR", 0.85)
			ob.esquirlas(hay[i][0], hay[i][1], 7, 1.0, 40 + i)
		ob.alumbra(Vector3(0, 1.2, 1.3), ROSA, 2.4 * nace((t - SALE + 0.03) / 0.45, 0.12, 0.7)))
	_anotar(ctx, o, hay)


## Una media luna blanca que atraviesa a todos en línea y deja una alfombra de pétalos.
func hoja_de_luna(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("alcance", 6))
	var hay := []
	var o := obra(ctx, SALE, 2.6, func(ob: Obra, t: float) -> void:
		var u := (t - SALE) / 0.42
		ob.corte(SALE - 0.05, Vector3(0, 1.05, 0.35), rx(PI / 2.0), 1.5, "LunaB", 0.30)
		if u > 0.0 and u < 1.12:
			var x := Vector3(0, 1.10, 0.7 + D * u)
			var k := nace(u / 1.12, 0.08, 0.22)
			for i in 3:
				ob.pon("LunaG", x + Vector3.FORWARD * 0.16 * i, rz(0.42) * rx(PI / 2.0 - 0.10), Vector3(1.45 - 0.15 * i, 1.45 - 0.15 * i, 1.8) * k * (1.0 if i == 0 else 0.9))
				ob.pon("EstB", x + Vector3((i - 1) * 0.95, (i - 1) * 0.42, -0.1), Basis.IDENTITY, Vector3(0.9, 0.9, 1.7) * k * minf(1.0, u * 3.0))
			ob.alumbra(x, LUNA, 2.6 * k)
		for j in 8:
			var f := (j + 0.5) / 8.0
			ob.lluvia(SALE + 0.42 * f, Vector3(0, 1.0, 0.9 + D * f), 7, 0.75, 1.7, 1.15, 50 + j, Vector3.BACK * 0.5, 0.6, 0.9)
		for i in hay.size():                                      # el juego les pega a todos de una vez; aquí se nota cuando les llega la luna
			var x: Vector3 = hay[i][1]
			var tp := maxf(float(hay[i][0]), SALE + 0.42 * clampf(x.z / D, 0.0, 1.0))
			ob.golpe(tp, x, i, "DestB", 1.15)
			ob.esquirlas(tp, x, 10, 1.2, 60 + i, "EsquirlaB")
			var w := (t - tp) / 0.35
			if w > 0.0 and w < 1.0:
				ob.pon("Raya", x + Vector3.FORWARD * 0.2, rz(0.15), Vector3(1.5 * sale(w * 3.0), 1.4 * (1.0 - w), 1)))
	_anotar(ctx, o, hay)


## Tres segundos adentro de un remolino de pétalos. Al envainar, ¡clac!, cada golpeado se abre en una flor de luz (el corte final lo hace samurai.gd en ese mismo instante).
func tormenta_de_cerezos(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 3))
	var cada := float(ctx["mec"].get("cada", 0.375))
	var n := int(ctx["mec"].get("golpes", 8))
	var clac := SALE + float(ctx["mec"].get("duracion", 3)) + 0.1
	var q: Node3D = ctx["quien"]
	var hay := []
	var dicho := [false]
	var o := obra(ctx, SALE, clac + 2.0, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q) and t < clac:
			ob.global_position = q.global_position
		var k := suave((t - 0.08) / 0.25) * (1.0 - suave((t - clac + 0.28) / 0.30))
		ob.ronda(k, R, 54, 1, 3.6, 2.3, 1.35)
		ob.ronda(k, R * 0.62, 22, 2, 5.0, 1.6, 1.1)
		if k > 0.01:
			for i in 7:
				var g := -(7.5 * t + TAU * i / 7.0 * (1.0 if i % 2 == 1 else -1.0))
				ob.pon("LunaR" if i % 3 else "LunaB", Vector3.UP * ([0.55, 1.0, 1.5][i % 3] + 0.10 * sin(9.0 * t + i)), ry(g) * rx(PI / 2.0 + 0.14 * (i % 3 - 1)), R * (0.55 + 0.40 * fposmod(i * 0.37, 1.0)) * (0.35 + 0.65 * k))
			ob.pon("OndaR", Vector3.UP * 0.03, ry(-2.0 * t), Vector3(R * k, 1, R * k))
			ob.alumbra(Vector3.UP * 1.1, ROSA, 1.5 * k)
		for j in n:
			var u := (t - SALE - cada * j + 0.03) / 0.42
			if u > 0.0 and u < 1.0:
				ob.pon("OndaR", Vector3.UP * (0.10 + 0.42 * (j % 3)), ry(3.0 * t + j) * rx(0.10 * (j % 2 - 0.5)), Vector3(1, 1.4 * (1.0 - 0.7 * u), 1) * R * (0.35 + 0.70 * sale(u)))
		var vistos := {}
		for i in hay.size():
			var x: Vector3 = hay[i][1]
			var h := _hacia(x)
			if hay[i][2] != null and float(hay[i][0]) < clac - 0.2:
				vistos[hay[i][2]] = x
			if t - float(hay[i][0]) > 1.2:
				continue
			ob.golpe(hay[i][0], x, i, "DestR", 0.70)
			ob.corte(float(hay[i][0]) - 0.02, x - h * 0.2, cara_a(h) * rz((1.1 if i % 2 == 0 else -1.1) + i), 0.72, "LunaR", 0.22)
			ob.lluvia(hay[i][0], x, 4, 0.6, 0.8, 1.0, 70 + i)
		var z := t - clac
		if z > -0.3:
			var i := 0
			var listas: Array = vistos.values()
			for w in vistos:                                     # las líneas ya estaban ahí: se abren con el clac
				if _vale(w):
					listas[i] = ob.to_local(w.global_position + Vector3.UP * _alto(w) * 0.58)
				i += 1
			for c in mini(6, listas.size()):
				var x: Vector3 = listas[c]
				var h := _hacia(x)
				var F := cara_a(h)
				var a := suave((z + 0.25) / 0.10) * (1.0 - suave((z - 0.10) / 0.25))
				for m in 3:
					ob.pon("Raya", x - h * 0.25, F * rz([-0.7, 0.5, 1.5][m]), Vector3(1.35 * a, (0.35 + (1.4 if z > 0.0 else 0.0)) * a, 1))
				ob.golpe(clac, x, 90 + c, "DestB", 1.7)
				var u := (z - 0.02) / 0.55
				ob.pon("Flor", x - h * 0.30, F * rz(1.2 * u), 0.85 * sale(u * 2.0) * nace(u, 0.02, 0.4))
				ob.lluvia(clac, x, 22, 1.3, 1.5, 1.3, 120 + c, Vector3.ZERO, 1.4)
			ob.lluvia(clac, Vector3.UP * 1.1, 18, 1.6, 1.5, 1.2, 140, Vector3.ZERO, 1.2)
			ob.onda(clac, Vector3.ZERO, 0.3, R, "OndaB", 0.55)
			ob.alumbra(Vector3.UP * 1.2, LUNA, 3.4 * nace(z / 0.45, 0.06, 0.8))
			if z > 0.0 and not dicho[0]:
				dicho[0] = true
				Kit.texto(ob.get_parent(), ob.global_position + Vector3(0, 2.6, 0), "¡Clac!", Color.WHITE, 56, 0.7))
	_anotar(ctx, o, hay)


# ------------------------------------------------------------------ Guardia

## El aro dorado, plantado delante de él mientras dure la guardia. Cuando algo lo toca, saltan chispas (toca(), desde samurai.gd).
func guardia_de_acero(ctx: Dictionary) -> void:
	var ve := float(ctx["mec"].get("duracion", 2))
	var q: Node3D = ctx["quien"]
	var o := obra(ctx, 0.0, ve + 0.7, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
			if _con_vivo(q):
				var z: Vector3 = q.vivo.global_transform.basis.z
				ob.rotation.y = atan2(z.x, z.z)
		var k := suave((t - 0.08) / 0.16) * (1.0 - suave((t - ve) / 0.25))
		var c := Vector3(0, 1.10, 0.95)
		var b := 0.0
		for tp: float in ob.get_meta("toques", []):
			b = maxf(b, nace((t - tp) / 0.30, 0.1, 0.8))
			ob.golpe(tp, c + Vector3.BACK * 0.05, 1, "DestO", 1.5)
			ob.chispas(tp, c + Vector3.BACK * 0.1, 30, 3.0, 0.6, int(tp * 10.0), "Chispita", 1.3, Vector3.BACK * 1.2)
			var u := (t - tp) / 0.35
			if u > 0.0 and u < 1.0:
				ob.pon("OndaO", c, rx(PI / 2.0), (0.4 + 1.1 * sale(u)) * Vector3(1, 1.0 - u, 1))
		if k > 0.01:
			ob.pon("Escudo", c, rz(0.8 * t), 0.92 * k * (1.0 + 0.12 * b))
			ob.pon("FlorO", c, rz(-0.6 * t), 0.34 * k * (1.0 + 0.5 * b))
			ob.pon("OndaO", Vector3.UP * 0.02, ry(t), 0.95 * k)
			for i in 6:
				var g := 2.4 * t + TAU * i / 6.0
				ob.pon("Chispita", c + Vector3(sin(g) * 0.95, cos(g) * 0.95, 0), rx(5.0 * t + i), 0.9 * k)
			ob.alumbra(c, ORO, (1.0 + 2.2 * b) * k))
	o.set_meta("toques", [])
	o.set_meta("de", q)
	o.add_to_group("guardia_bobtail")


## Algo pegó en su guardia: devuelve si había un aro que lo mostrara.
static func toca(q: Node3D) -> bool:
	if q == null or not q.is_inside_tree():
		return false
	for o in q.get_tree().get_nodes_in_group("guardia_bobtail"):
		if o.get_meta("de") == q:
			(o.get_meta("toques") as Array).append(o.t)
			return true
	return false


## El sol naciente se dibuja en el suelo y el grito sale en ondas rojas.
func kiai(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 2.5))
	var s := float(ctx["mec"].get("estado", {}).get("s", 1.0))
	ctx["t_impacto"] = 0.20
	var hay := []
	var o := obra(ctx, 0.0, 0.4 + maxf(1.2, s + 0.5), func(ob: Obra, t: float) -> void:
		var u := (t - SALE) / 0.95
		if u > 0.0 and u < 1.0:
			var k := R * sale(u * 2.2) * (1.0 - suave((u - 0.62) / 0.38))
			ob.pon("Sol", Vector3.UP * 0.03, ry(0.5 * u), Vector3(k, 1, k))
		for j in 4:
			var w := (t - SALE - 0.10 * j) / 0.52
			if w > 0.0 and w < 1.0:
				ob.pon("OndaK", Vector3.UP * (0.05 + 0.32 * j), ry(w), Vector3(1, 1.8 * (1.0 - 0.7 * w), 1) * (0.35 + R * sale(w)) * (1.0 - 0.12 * j))
		for i in 12:
			var g := TAU * i / 12.0
			var w := (t - SALE - 0.02 * (i % 3)) / 0.62
			ob.pon("LlamaK%d" % (i % 3), Vector3(cos(g), 0, sin(g)) * (0.5 + 1.7 * sale(w)), ry(g), Vector3(1.6, 1.5 + 0.5 * (i % 2), 1.6) * nace(w, 0.15, 0.6))
		ob.chispas(SALE, Vector3.UP * 0.9, 30, 3.4, 0.8, 2, "ChispitaK", 1.3)
		ob.golpe(SALE, Vector3(0, 1.55, 0.55), 0, "DestK", 1.0)
		var w0 := (t - SALE) / 0.5
		ob.pon("HazK", Vector3.ZERO, Basis.IDENTITY, Vector3(1.1, 2.6, 1.1) * nace(w0, 0.1, 0.7))
		for i in hay.size():
			ob.golpe(hay[i][0], hay[i][1], 3 + i, "DestK", 0.75)
			if _vale(hay[i][2]):                                 # las chispas que le dan vueltas a la cabeza
				var w := t - float(hay[i][0])
				var k := suave((w - 0.1) / 0.12) * (1.0 - suave((w - s) / 0.15))
				var c := ob.to_local(hay[i][2].global_position + Vector3.UP * (_alto(hay[i][2]) + 0.22))
				for j in 4:
					var g := 5.0 * t + TAU * j / 4.0
					ob.pon("Chispita", c + Vector3(cos(g), 0.08 * sin(2.0 * g), sin(g)) * 0.34, ry(g), 1.8 * k)
		ob.alumbra(Vector3.UP, ROJO, 3.2 * nace((t - SALE) / 0.7, 0.08, 0.8)))
	_anotar(ctx, o, hay)


## Un chispazo donde desvió, y la estocada que lo atraviesa de lado a lado.
func contragolpe(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var antes := [Vector3(0, 1.05, 1.4)]
	obra(ctx, SALE, 1.5, func(ob: Obra, t: float) -> void:
		var x := _pecho(ob, p, antes)
		var h := _hacia(x)
		var F := cara_a(h)
		var u := (t - SALE + 0.05) / 0.24
		if u > 0.0 and u < 1.0:
			for i in 3:
				ob.pon("EstO", x + h * (0.2 + 1.2 * u) + F * Vector3(0.10 * (i - 1), 0.06 * (i % 2), 0), F, Vector3(2.4 - absi(i - 1), 2.4 - absi(i - 1), 1.6) * nace(u, 0.15, 0.6))
		ob.golpe(SALE, x, 1, "DestO", 1.45)
		ob.golpe(SALE + 0.03, x + h * 0.5, 2, "DestB", 0.9)
		ob.chispas(SALE, x, 30, 3.0, 0.7, 2, "Chispita", 1.3, h * 1.6)
		u = (t - SALE) / 0.36
		if u > 0.0 and u < 1.0:
			for j in 2:
				ob.pon("OndaO", x + h * (0.15 + 0.45 * j), F * rx(PI / 2.0), (0.15 + (0.85 - 0.25 * j) * sale(u)) * Vector3(1, 1.0 - 0.6 * u, 1))
		ob.onda(SALE + 0.32, Vector3(x.x, 0, x.z) + h * 0.7, 0.2, 1.3, "OndaO", 0.5)
		ob.alumbra(x, ORO, 2.6 * nace((t - SALE) / 0.35, 0.1, 0.7)))


## Aparece una grulla de cubitos, da una vuelta alrededor suyo batiendo las alas y se va para arriba. El aura blanca queda lo que dure la postura.
func postura_de_la_grulla(ctx: Dictionary) -> void:
	var ve := float(ctx["mec"].get("duracion", 5))
	var q: Node3D = ctx["quien"]
	obra(ctx, 0.0, ve + 0.5, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - 0.10) / 0.25) * (1.0 - suave((t - ve) / 0.35))
		if k > 0.01:
			ob.pon("HazB", Vector3.ZERO, Basis.IDENTITY, Vector3(0.72, 2.3, 0.72) * k)
			ob.pon("OndaB", Vector3.UP * 0.02, ry(0.7 * t), 0.92 * k)
			ob.pon("OndaB", Vector3.UP * 0.02, ry(-0.7 * t), 0.70 * k)
			for i in (5 if ob.poco else 10):
				var u := fposmod(t * 0.55 + i / 10.0, 1.0)
				var g := 2.4 * i - 0.8 * t
				ob.pon("EsquirlaB", Vector3(cos(g) * 0.75, 0.1 + 2.0 * u, sin(g) * 0.75), ry(g) * rx(PI / 2.0), 0.9 * k * nace(u, 0.2, 0.4))
		var u := (t - 0.22) / 2.6
		if u > 0.0 and u < 1.0:
			var va := func(a: float) -> Vector3:
				var r := 1.60 + 1.5 * maxf(0.0, a - 0.7)
				return Vector3(sin(TAU * 1.15 * a + 2.4) * r, 0.80 + 1.95 * suave(a * 1.25) + 7.8 * pow(maxf(0.0, a - 0.72), 1.4), cos(TAU * 1.15 * a + 2.4) * r)
			var x: Vector3 = va.call(u)
			var d: Vector3 = ((va.call(u + 0.02) as Vector3) - x).normalized()
			var G := cara_a(d) * rx(-asin(clampf(d.y, -0.7, 0.7)) * 0.6) * rz(0.25)
			var e := 1.05 * nace(u, 0.10, 0.16)
			var al := 0.55 * sin(TAU * t * 2.3)
			ob.pon("GrullaC", x, G, e)
			ob.pon("GrullaA", x + G * Vector3(0.10, 0.06, 0.02) * e, G * rz(al), e)
			ob.pon("GrullaA2", x + G * Vector3(-0.10, 0.06, 0.02) * e, G * rz(-al), e)
		ob.alumbra(Vector3.UP * 1.2, LUNA, 1.3 * k))


## Clava la katana y del suelo sube un fuego dorado con el borde rojo que no lo suelta.
func voluntad_inquebrantable(ctx: Dictionary) -> void:
	var ve := float(ctx["mec"].get("duracion", 6))
	var q: Node3D = ctx["quien"]
	obra(ctx, 0.0, ve + 0.5, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var k := suave((t - SALE) / 0.35) * (1.0 - suave((t - ve) / 0.4))
		var g0 := nace((t - 0.42) / 0.36, 0.5, 0.5)
		ob.golpe(SALE, Vector3(0, 0.06, 0.62), 0, "DestO", 1.0)
		if k > 0.01:
			var f := 1.0 if t < 1.6 else lerpf(1.0, 0.72, suave((t - 1.6) / 0.6))      # después del arranque se calma, para que se vea quién está adentro
			ob.pon("HazO", Vector3.ZERO, Basis.IDENTITY, Vector3(0.80, 2.6 + 0.5 * g0, 0.80) * k)
			ob.pon("SolO", Vector3.UP * 0.02, ry(-0.25 * t), Vector3(1, 1, 1) * 1.25 * k * (1.0 + 0.15 * g0))
			for i in 12:
				var u := fposmod(t * 1.25 + i * 0.31, 1.0)
				var g := TAU * i / 12.0 + 0.2 * t
				ob.pon("Llama%d" % (i % 3), Vector3(cos(g), 0, sin(g)) * (0.78 - 0.12 * u) + Vector3.UP * 0.5 * u, ry(g), Vector3(1.2, 1.0 + 0.6 * (i % 2) + 0.8 * g0, 1.2) * k * f * nace(u, 0.25, 0.5))
			for i in 10:
				var u := fposmod(t * 1.05 + i * 0.41, 1.0)
				var g := TAU * (i + 0.5) / 10.0 - 0.2 * t
				ob.pon("LlamaK%d" % (i % 3), Vector3(cos(g), 0.2 * u, sin(g)), ry(g), Vector3(1.3, 0.9 + 0.5 * g0, 1.3) * k * f * nace(u, 0.25, 0.5))
			for i in (0 if ob.poco else 14):
				var u := fposmod(t * 0.7 + i / 14.0, 1.0)
				var g := 2.4 * i + t
				ob.pon("Chispita" if i % 3 else "ChispitaK", Vector3(cos(g), 0, sin(g)) * (0.55 + 0.3 * sin(i)) + Vector3.UP * (0.1 + 2.7 * u), rx(4.0 * t + i), 1.1 * k * nace(u, 0.15, 0.4))
		ob.onda(0.52, Vector3.ZERO, 0.4, 2.4, "OndaO", 0.6)
		ob.onda(0.52, Vector3.ZERO, 0.4, 1.9, "OndaK", 0.6)
		ob.alumbra(Vector3.UP * 1.1, ORO, (1.3 + 1.6 * g0) * k))


# ------------------------------------------------------------------ Ki

## Ya no está: queda su silueta de oro, que se deshace en chispas, y un camino de pétalos hasta donde apareció. Lo mueve Lanzador._mover.
func paso_fugaz(ctx: Dictionary) -> void:
	ctx["t_mov"] = 0.20
	var D := float(ctx["mec"].get("mov", {}).get("dist", 4))
	var q: Node3D = ctx["quien"]
	var llega := [D]
	var suya := _porte(q)
	obra(ctx, 0.0, 2.0, func(ob: Obra, t: float) -> void:
		if t > 0.18 and t < 0.36 and is_instance_valid(q):
			llega[0] = clampf(ob.to_local(q.global_position).z, 0.3, D + 0.5)      # si chocó con algo, hasta ahí
		var h: float = llega[0]
		var k := suave((t - 0.06) / 0.03) * (1.0 - suave((t - 0.42) / 0.35))
		if k > 0.01:
			ob.pon("Silueta", Vector3.ZERO, Basis.IDENTITY, suya * (0.55 + 0.45 * k if t > 0.42 else 1.0))
		ob.chispas(0.45, Vector3.UP, 26, 1.6, 0.8, 1, "Chispita", 1.2)
		var u := (t - 0.06) / 0.20
		if u > 0.0 and u < 1.4:
			var e := nace(u / 1.4, 0.1, 0.5)
			for i in 4:
				ob.pon(["EstR", "EstO", "EstR", "EstB"][i], Vector3([-0.22, 0.20, 0.05, 0.0][i], [0.7, 1.0, 1.45, 0.35][i], h * minf(1.0, u)), Basis.IDENTITY, Vector3(2.6, 2.6, 2.4 * minf(1.0, u * 1.6) + 0.1) * e)
		for j in 7:
			var f := (j + 0.5) / 7.0
			ob.lluvia(0.06 + 0.20 * f, Vector3(0, 0.95, h * f), 8, 0.55, 1.4, 1.15, 200 + j, Vector3.BACK * 0.7, 0.7, 0.8)
		ob.onda(0.24, Vector3(0, 0, h), 0.3, 1.3, "OndaO", 0.4)
		ob.alumbra(Vector3.UP, ORO, 1.8 * k))


static func _porte(q) -> float:
	return 0.95 if _con_vivo(q) and str(q.vivo.raza).ends_with("_hembra") else 1.0


## Una hoja de oro parada, del alto de él, que corre rasando el suelo.
func onda_de_filo(ctx: Dictionary) -> void:
	var D := float(ctx["mec"].get("alcance", 6))
	var ts := SALE + float(ctx["mec"].get("retraso", 0.25))
	var hay := []
	var o := obra(ctx, SALE, ts + 1.9, func(ob: Obra, t: float) -> void:
		var u := (t - ts) / 0.48
		ob.corte(ts - 0.05, Vector3(0, 1.1, 0.4), ry(-PI / 2.0) * rz(-1.1), 1.2, "LunaO", 0.30)
		if u > 0.0 and u < 1.12:
			var x := Vector3(0, 0.95, 0.7 + D * u)
			var k := nace(u / 1.12, 0.08, 0.22)
			for i in 3:
				ob.pon("LunaO", x + Vector3.FORWARD * (0.75 + 0.20 * i), ry(-PI / 2.0) * rz(-PI / 2.0), Vector3(1.15 - 0.16 * i, 1.05 - 0.16 * i, 1.8) * k)
				ob.pon("EstO", x + Vector3(0, 0.75 * (i - 1), -0.25), Basis.IDENTITY, Vector3(1.9, 1.9, 1.7) * k * minf(1.0, u * 3.0))
			for i in 8:
				ob.pon("Terron", Vector3(azar(i, int(t * 30.0), 1, -0.3, 0.3), 0.05 + 0.35 * azar(i, int(t * 30.0), 2), x.z - 0.35 * azar(i, int(t * 30.0), 3)), ry(i + 9.0 * t), 1.3 * k)
			ob.alumbra(x, ORO, 2.4 * k)
		for j in 7:
			var f := (j + 0.5) / 7.0
			ob.lluvia(ts + 0.48 * f, Vector3(0, 0.9, 0.8 + D * f), 6, 0.45, 1.4, 1.05, 230 + j, Vector3.BACK * 0.4, 0.8, 0.8)
		for i in hay.size():
			var x: Vector3 = hay[i][1]
			var tp := maxf(float(hay[i][0]), ts + 0.48 * clampf(x.z / D, 0.0, 1.0))
			ob.golpe(tp, x, i, "DestO", 1.05)
			ob.chispas(tp, x, 12, 2.4, 0.5, 10 + i, "Chispita", 1.0, Vector3.BACK))
	_anotar(ctx, o, hay)


## Una media luna de viento que gira sobre sí misma, con los pétalos atrapados adentro.
func filo_de_viento(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	var T := maxf(0.10, float(ctx["t_impacto"]))
	var antes := [Vector3.ZERO]
	var o := obra(ctx, SALE, SALE + T + 1.5, func(ob: Obra, t: float) -> void:
		var x1 := _pecho(ob, p, antes)
		var h := _hacia(x1)
		var F := cara_a(h)
		var x0 := h * 0.8 + Vector3.UP * 1.15
		ob.corte(SALE - 0.04, h * 0.35 + Vector3.UP * 1.15, F * rx(PI / 2.0) * rz(-0.4), 1.25, "LunaB", 0.26)
		var u := (t - SALE) / T
		var tp := SALE + T
		if u > 0.0 and u < 1.0:
			var x := x0.lerp(x1, u)
			var k := suave(u * 6.0)
			for i in 3:
				ob.pon("LunaB", x - h * 0.12 * i, F * rx(PI / 2.0 - 0.25) * rz(0.35 * (i - 1)), Vector3(0.88 - 0.14 * i, 0.88 - 0.14 * i, 1.6) * k)
				var a := 14.0 * t + TAU * i / 3.0
				ob.pon("EstB", x + F * Vector3(cos(a), sin(a), 0) * 0.42, F, Vector3(1.3, 1.3, 1.1) * k)
			for i in 8:
				var a := 12.0 * t + TAU * i / 8.0
				ob.pon("Petalo%d" % (i % 3), x - h * (0.15 + 0.09 * i) + F * Vector3(cos(a), sin(a), 0) * (0.26 + 0.03 * i), rx(9.0 * t + i) * ry(i), 1.1 * k)
			ob.alumbra(x, LUNA, 1.5 * k)
		if p != null:
			ob.golpe(tp, x1, 0, "DestB", 1.0)
			ob.esquirlas(tp, x1, 10, 1.1, 1, "EsquirlaB")
			var w := (t - tp) / 0.4
			if w > 0.0 and w < 1.0:
				ob.pon("OndaB", x1, F * rx(PI / 2.0), (0.2 + 0.95 * sale(w)) * Vector3(1, 1.0 - w, 1))
		ob.lluvia(tp, x1, 16, 0.95, 1.2, 1.15, 5, h * 0.5))
	antes[0] = o.to_local(ctx["punto"]) * Vector3(1, 0, 1) + Vector3.UP * 1.05
	if (antes[0] as Vector3).length() < 1.3:
		antes[0] = Vector3(0, 1.05, 1.5)


## Las líneas blancas cruzan el lugar una tras otra; se quedan un instante en el aire y después se cierran de golpe.
func mil_filos(ctx: Dictionary) -> void:
	var R := float(ctx["mec"].get("radio", 2.5))
	var cada := float(ctx["mec"].get("cada", 0.25))
	var n := int(ctx["mec"].get("golpes", 5))
	var fin := SALE + cada * (n - 1)
	var c := [Vector3.ZERO]
	var hay := []
	var o := obra(ctx, SALE, fin + 1.4, func(ob: Obra, t: float) -> void:
		var ce: Vector3 = c[0]
		var k := suave((t - 0.10) / 0.15) * (1.0 - suave((t - fin - 0.35) / 0.25))
		ob.pon("OndaB", ce + Vector3.UP * 0.03, ry(0.6 * t), Vector3(R * k, 1, R * k))
		for j in n:
			var tp := SALE + cada * j
			var ult := j == n - 1
			for i in (3 if ob.poco else 5) * (2 if ult else 1):
				var a := azar(j, i, 0, 0.0, PI)
				var de := azar(j, i, 1, -0.75, 0.75) * R * 0.7
				var w := (t - tp + 0.05 + 0.012 * i) / (0.55 if ult else 0.40)
				if w > 0.0 and w < 1.0:
					ob.pon("Raya" if i % 3 else "RayaR", ce + Vector3(-sin(a), 0, cos(a)) * de + Vector3.UP * azar(j, i, 2, 0.35, 1.7), ry(-a) * rz(azar(j, i, 3, -0.38, 0.38)),
							Vector3(sqrt(maxf(0.1, R * R - de * de)) * 1.12 * sale(w * 5.0), 1.5 * (1.0 - suave((w - 0.35) / 0.65)), 1.5))
			var u := (t - tp) / 0.22
			ob.alumbra(ce + Vector3.UP * 1.1, LUNA, (3.2 if ult else 1.6) * nace(u, 0.12, 0.7))
		for i in hay.size():
			if t - float(hay[i][0]) < 1.1:
				ob.golpe(hay[i][0], hay[i][1], i, "DestB", 1.15 if float(hay[i][0]) > fin - 0.05 else 0.75)
				ob.esquirlas(hay[i][0], hay[i][1], 4, 0.9, 80 + i, "EsquirlaB")
				ob.lluvia(hay[i][0], hay[i][1], 4, 0.6, 0.9, 1.0, 300 + i)
		ob.onda(fin, ce, 0.4, R * 1.05 + 0.4, "OndaB", 0.5))
	c[0] = o.to_local(ctx["punto"])
	_anotar(ctx, o, hay)


## El sol rojo se enciende debajo del elegido y el estandarte cae del cielo y se clava a su lado. Lo siguen mientras dure el duelo.
func duelo_de_honor(ctx: Dictionary) -> void:
	var p = ctx.get("principal")
	if not _vale(p):
		return
	var ve := float(ctx["mec"].get("duelo", 8))
	var c := [Vector3.ZERO, 0.0]
	var o := obra(ctx, 0.0, ve + 0.6, func(ob: Obra, t: float) -> void:
		var fin := ve
		if _vale(p) and p.get("ko") != true:
			c[0] = ob.to_local(p.global_position)
		elif float(c[1]) == 0.0:
			c[1] = t                                             # cayó: el duelo se termina ahí
		if float(c[1]) > 0.0:
			fin = minf(fin, float(c[1]) + 0.25)
			if t > fin + 0.45:
				return
		var x: Vector3 = c[0]
		var F := Basis.IDENTITY
		var k := suave((t - SALE) / 0.30) * (1.0 - suave((t - fin) / 0.4))
		var pie := x + F * Vector3(-1.05, 0, 0.30)
		if k > 0.01:
			ob.pon("Sol", x + Vector3.UP * 0.03, ry(0.30 * t), Vector3(1, 1, 1) * 1.25 * k * (1.0 + 0.04 * sin(4.0 * t)))
			ob.pon("OndaB", x + Vector3.UP * 0.04, ry(-0.5 * t), 1.32 * k)
			ob.pon("HazK", x, Basis.IDENTITY, Vector3(1.0, 1.9, 1.0) * k * 0.9)
			for i in (0 if ob.poco else 12):
				var u := fposmod(t * 0.6 + i / 12.0, 1.0)
				var g := 2.4 * i + 0.5 * t
				ob.pon("ChispitaK", x + Vector3(cos(g) * 1.1, 0.1 + 1.6 * u, sin(g) * 1.1), rx(4.0 * t + i), 1.1 * k * nace(u, 0.2, 0.4))
			ob.alumbra(x + Vector3.UP * 0.5, ROJO, 1.5 * k)
			var w := (t - 0.62) / 0.16
			if w > 0.0:
				var b := maxf(0.0, t - 0.78)
				ob.pon("Estandarte", pie + Vector3.UP * 5.0 * (1.0 - minf(1.0, w)), ry(PI) * F * rz(0.10 * sin(26.0 * b) * exp(-5.0 * b)) * ry(0.10 * sin(2.6 * t)), minf(1.0, k * 1.2))
		ob.golpe(0.78, pie + Vector3.UP * 0.1, 1, "DestK", 0.9)
		ob.chispas(0.78, pie, 16, 2.2, 0.6, 3, "ChispitaK", 1.1)
		ob.onda(0.78, pie, 0.2, 1.7, "OndaK", 0.5)
		ob.onda(SALE, x, 0.3, 1.9, "OndaK", 0.5))
	c[0] = o.to_local(p.global_position)
	Kit.texto(ctx["escena"], p.global_position + Vector3(0, 2.6, 0), "¡Duelo!", ROJO, 48, 0.9)
