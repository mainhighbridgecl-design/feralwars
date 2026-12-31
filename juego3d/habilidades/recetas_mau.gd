extends RefCounted
## Las flechas del Mau egipcio cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd), él y ella: el tiro de siempre y sus quince habilidades de Arquero.
## Las llaman Recetas.dibujar y AtaqueBasico.disparar, en la pantalla de cada uno. Los alcances, las áreas y el daño son los de habilidades.json.
##
## Es la misma cuenta que filmó su película (herramientas/mau_disparos.py): cada habilidad es una función que, dado el segundo, pone cada pieza en su lugar. Las piezas
## están en arte3d/vivos/gato_mau_egipcio/efectos.glb. Todo nace del arco, de su mano, del suelo o del cielo: flechas, hojas, ramas, escarabajos y un halcón.
##
## Los segundos se cuentan desde que empieza el gesto. Las que disparan se dibujan recién a los 0,2 s (GolpeArma.PREPARA), que es cuando el arco suelta: por eso parten en 0,2.

const PIEZAS := "res://arte3d/vivos/gato_mau_egipcio/efectos.glb"
const Estados := preload("res://juego3d/habilidades/estados.gd")
const Yo := preload("res://juego3d/habilidades/recetas_mau.gd")          # la clase de adentro (Obra) solo alcanza las funciones de este archivo por su nombre
const HABILIDADES := ["disparo_cargado", "flecha_perforante", "tiro_rapido", "flecha_explosiva", "ojo_del_halcon", "flecha_multiple", "salto_atras", "disparo_de_retirada",
		"tormenta_de_flechas", "lluvia_de_flechas", "flecha_de_enredadera", "trampa_de_espinas", "flecha_de_savia", "enjambre_de_escarabajos", "halcon_companero"]
const SALE := 0.2
const V_TENSA := 30.0                  # Lanzador.VEL_FLECHA_TENSA
const V_LINEA := 24.0                  # las que atraviesan y las de abanico: el golpe entra cuando la flecha llega
const OLAS := [0.20, 0.50, 0.80, 1.10, 1.40]
const DORADAS := "flechas_doradas"     # en el modelo: hasta qué segundo sus flechas van doradas (Ojo del halcón)
const AMARRA := "amarra_propia"        # en el que amarra: hasta cuándo estados.gd no le pone sus cubitos, porque las ramas las dibuja esto
const VERDE := Color(0.40, 1.0, 0.45)
const ORO := Color(1.0, 0.76, 0.25)
const FUEGO := Color(1.0, 0.45, 0.12)
const CLARO := Color(0.85, 1.0, 0.95)

static var _mallas := {}


static func tiene(id: String) -> bool:
	return id.begins_with("mau_egipcio__") and id.get_slice("__", 1) in HABILIDADES


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(str(ctx["mec"].get("receta", id.get_slice("__", 1))), ctx)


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


## Lo que es luz va sin sombra; las estelas y los haces dejan ver lo que hay detrás; lo demás (madera, plumas, hojas, ramas) recibe la luz del lugar.
static func _material(de: StandardMaterial3D) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	var luz := de.emission * de.emission_energy_multiplier if de.emission_enabled else Color.BLACK
	if de.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true                                 # la neblina le sumaría blanco a lo que es pura luz
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		m.vertex_color_use_as_albedo = false
		if de.albedo_color.a > 0.01:
			m.albedo_color = Color(luz.r, luz.g, luz.b, de.albedo_color.a)
		else:
			var tapa := 0.17 if de.resource_name.begins_with("Haz") else (0.45 if de.resource_name == "Ala" else 0.62)
			m.albedo_color = Color(de.emission.r, de.emission.g, de.emission.b, tapa)      # mezclado y no sumado: de día, sumado se ve blanco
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
		m.emission = Color(0.10, 0.09, 0.07) + luz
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


## Una habilidad andando: en cada cuadro llama a su función, que pone las piezas con pon(). Está parada donde se lanzó y mira (+Z) hacia donde se lanzó.
class Obra extends Node3D:
	var t := 0.0
	var dur := 1.0
	var paso: Callable
	var quien: Node3D = null
	var oro := false                        # sus flechas van doradas
	var poco := false                       # calidad baja: la mitad de los adornos
	var golpes := []                        # [segundo, lugar, malla, tamaño]
	var _mu := {}
	var _van := {}                          # malla -> [Transform3D...]
	var _mm := {}
	var _luz: OmniLight3D
	var _brillo := 0.0

	func _ready() -> void:
		_dibujar()

	func _process(dt: float) -> void:
		t += dt
		if t >= dur:
			queue_free()
			return
		_dibujar()

	func _dibujar() -> void:
		for k in _van:
			(_van[k] as Array).clear()
		_brillo = 0.0
		paso.call(self, t)
		for g in golpes:
			var w := (t - float(g[0])) / 0.26
			if w > 0.0 and w < 1.0:
				pon(g[2], g[1], Basis(Vector3.BACK, w), float(g[3]) * Yo.suave(w / 0.14) * Yo.suave((1.0 - w) / 0.7))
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
				mi.custom_aabb = AABB(Vector3(-18, -4, -18), Vector3(36, 24, 36))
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

	## De dónde sale la flecha que parte en ese segundo: de la cuerda de su arco. Una vez que salió, queda anotado.
	func mu(ts := SALE) -> Vector3:
		if _mu.has(ts):
			return _mu[ts]
		var p := Vector3(0, 1.1, 0.5)
		if is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo):
			p = to_local(quien.vivo.punta_arma())
		if t >= ts - 0.001:
			_mu[ts] = p
		return p

	func golpe(cuando: float, lugar: Vector3, malla_ := "DestB", tam := 0.7) -> void:
		golpes.append([cuando, lugar, malla_, tam])

	## Una flecha de a hasta b, que sale en ts y llega en tp.
	func vuela(ts: float, tp: float, a: Vector3, b: Vector3, flecha := "FlechaP", estela := "EstC", tam := 1.0, arco := 0.0, gira := 6.0) -> void:
		var u := (t - ts) / maxf(0.02, tp - ts)
		if u < 0.0 or u >= 1.0:
			return
		if oro and flecha in ["FlechaP", "FlechaL"]:
			flecha = "FlechaO"
			estela = "EstO"
		var x := a.lerp(b, u) + Vector3.UP * arco * 4.0 * u * (1.0 - u)
		var d := (b - a + Vector3.UP * arco * 4.0 * (1.0 - 2.0 * u)).normalized()
		var r := Yo.lleva(d) * Yo.rz(gira * t)
		pon(flecha, x, r, tam)
		pon(estela, x - d * 0.35 * tam, r, Vector3(1, 1, minf(1.0, 0.25 + u * a.distance_to(b) / 1.2)) * tam)
		alumbra(x, ORO if flecha == "FlechaO" else (FUEGO if flecha == "FlechaF" else VERDE), 1.1 * tam if flecha != "FlechaP" else 0.0)

	## Hojitas que saltan y caen meciéndose.
	func hojas(t0: float, c: Vector3, n := 10, r := 0.7, k0 := 0, sube := 1.6, vive := 1.0) -> void:
		for i in n:
			if poco and i % 2 == 1:
				continue
			var w := t - t0 - Yo.azar(k0, i, 1, 0.0, 0.08)
			var largo := vive * Yo.azar(k0, i, 2, 0.7, 1.15)
			if w <= 0.0 or w >= largo:
				continue
			var g := Yo.azar(k0, i, 3, 0.0, TAU)
			var v := r * Yo.azar(k0, i, 4, 0.6, 1.4) * Yo.sale(w / largo * 1.3)
			var x := c + Vector3(cos(g) * v + 0.10 * sin(7.0 * w + i), sube * Yo.azar(k0, i, 5, 0.5, 1.1) * w - 0.8 * w * w, sin(g) * v + 0.08 * cos(6.0 * w + i))
			x.y = maxf(0.03, x.y)
			pon("Hoja%d" % (i % 3), x, Yo.ry(g + 4.0 * w) * Yo.rx(3.0 * sin(5.0 * w + i)) * Yo.rz(2.0 * w), 0.85 * Yo.nace(w / largo, 0.10, 0.35))

	## Una flecha que cae del cielo en x en el segundo tp y queda clavada un rato.
	func cae(tp: float, x: Vector3, k: int, tam := 1.1, vive := 0.75, flecha := "FlechaP") -> void:
		var d := Vector3(0.10, -1.0, 0.16).normalized()
		var w := (t - tp) / 0.26 + 1.0
		if w > 0.0 and w < 1.0:
			var y := x - d * 5.4 * (1.0 - w)
			var r := Yo.lleva(d) * Yo.rz(k)
			pon("FlechaO" if oro else flecha, y + Vector3.UP * 0.12, r, tam * Yo.suave(w * 6.0))
			pon("EstO" if oro else "EstV", y - d * 0.3, r, tam * 1.1)
		w = t - tp
		var q := Yo.suave(w / 0.03) * (1.0 - Yo.suave((w - vive) / 0.25))
		if w >= 0.0 and q > 0.01:
			pon("Clavada", x, Yo.ry(k * 1.3) * Yo.rx(0.12 * sin(42.0 * w) * exp(-9.0 * w)), tam * q)
			if not poco:
				pon("Terron", x, Yo.ry(k), 1.2 * tam * q)
		var u := w / 0.22
		if u > 0.0 and u < 1.0:
			pon("DestV", x + Vector3.UP * 0.08, Yo.ry(k), 0.40 * tam * Yo.nace(u, 0.12, 0.7))

	## Reventón de fuego: la corona de llamas que se abre, las brasas, el humo y la mancha que queda.
	func llamarada(t0: float, c: Vector3, r: float, n := 14, vive := 0.66) -> void:
		var u := (t - t0) / vive
		if u > 0.0 and u < 1.0:
			if u < 0.5:
				pon("DestF", c + Vector3.UP * 0.12, Yo.ry(2.0 * u), r * 1.05 * Yo.nace(u * 2.0, 0.18, 0.55))
			for i in n:
				var g := TAU * i / n + Yo.azar(7, i, 0, -0.2, 0.2)
				var d := Vector3(cos(g), 0, sin(g))
				pon("Llama%d" % (i % 3), c + d * r * Yo.azar(7, i, 1, 0.75, 1.1) * 0.62 * Yo.sale(u * 1.3),
						Basis(Quaternion(Vector3.UP, (Vector3.UP + d * (0.95 - 0.5 * u)).normalized())) * Yo.ry(g), r * Yo.azar(7, i, 2, 0.62, 1.0) * Yo.nace(u, 0.16, 0.62))
			pon("Llama0", c, Basis.IDENTITY, r * 1.25 * Yo.nace(u, 0.14, 0.60))
		u = (t - t0) / 0.55
		if u > 0.0 and u < 1.0:
			pon("OndaF", c + Vector3.UP * 0.02, Yo.ry(u), Vector3(1, 1, 1) * r * (0.25 + 0.95 * Yo.sale(u)) * Yo.suave((1.0 - u) / 0.3))
		for i in (4 if poco else 9):
			u = (t - t0 - 0.10 - 0.03 * i) / 1.1
			if u > 0.0 and u < 1.0:
				var g := 2.4 * i
				pon("Humo0", c + Vector3(cos(g) * r * 0.45, 0.25 + 1.3 * u, sin(g) * r * 0.45), Yo.ry(g + u), (0.28 + 0.34 * u) * r * 0.55 * Yo.nace(u, 0.2, 0.6))
		u = (t - t0) / 2.2
		if u > 0.0 and u < 1.0:
			pon("Quemado0", c + Vector3.UP * 0.01, Basis.IDENTITY, r * 0.9 * Yo.nace(u, 0.05, 0.3))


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
	o.oro = _doradas(q)
	o.poco = _calidad(q) >= 2
	o.position = lugar
	o.rotation.y = atan2(dir.x, dir.z)
	padre.add_child(o)
	return o


static func _calidad(q) -> int:
	return int(q.vivo._calidad) if is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo) else 1


static func _ahora() -> float:
	return Time.get_ticks_msec() / 1000.0


static func _doradas(q) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo) and float(q.vivo.get_meta(DORADAS, 0.0)) > _ahora()


static func _alto(o) -> float:
	var d = o.get("datos")
	return float(d["alto"]) if d is Dictionary and d.has("alto") else 1.9


static func _vale(o) -> bool:
	return o != null and is_instance_valid(o) and o is Node3D


## A dónde apunta, en las medidas de la obra: al pecho del elegido o, si no hay, adonde llega la flecha.
static func _blanco(ctx: Dictionary, o: Obra) -> Vector3:
	var p = ctx.get("principal")
	if _vale(p):
		return o.to_local(p.global_position + Vector3.UP * _alto(p) * 0.55)
	return o.to_local((ctx["punto"] as Vector3) + Vector3.UP * 0.9)


## Lo que se ve en cada uno al que le entra el golpe (lo avisa Lanzador._golpear_varios).
static func _al_golpear(ctx: Dictionary, o: Obra, destello: String, tam: float, con_hojas := false) -> void:
	ctx["al_golpe"] = func(a: Node3D) -> void:
		if is_instance_valid(o) and is_instance_valid(a):
			var p := o.to_local(a.global_position + Vector3.UP * _alto(a) * 0.55)
			o.golpe(o.t, p, destello, tam)
			if con_hojas:
				var t0 := o.t
				var antes := o.paso
				o.paso = func(ob: Obra, t: float) -> void:
					antes.call(ob, t)
					ob.hojas(t0, p, 7, 0.8, int(t0 * 97.0) % 50, 1.5, 0.7)


# ------------------------------------------------------------------ el tiro de siempre

## La flecha del ataque básico (AtaqueBasico.disparar). La tercera de cada seguidilla sale más grande y verde; con el Ojo del halcón, todas doradas.
static func tiro(padre: Node, q: Node3D, hasta: Vector3, tarda: float) -> void:
	var de: Vector3 = q.vivo.punta_arma()
	var grande: bool = q.vivo._clip == "Ataque3"
	var o := _obra_en(padre, de, hasta - de, q, 0.0, tarda + 0.3, func(ob: Obra, _t: float) -> void:
		ob.vuela(0.0, tarda, Vector3.ZERO, ob.to_local(hasta), "FlechaL" if grande else "FlechaP", "EstV" if grande else "EstC", 1.25 if grande else 1.0))
	o.golpe(tarda, o.to_local(hasta), "DestO" if o.oro else ("DestV" if grande else "DestB"), 0.85 if grande or o.oro else 0.48)


# ------------------------------------------------------------------ Puntería

## Mientras tira de la cuerda (Lanzador._empezar_tension): el viento y las hojas se juntan alrededor de la flecha.
static func tension(q: Node3D) -> Node3D:
	var o := Obra.new()
	o.dur = 999.0
	o.top_level = true
	o.poco = _calidad(q) >= 2
	o.paso = func(ob: Obra, t: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		var d: Vector3 = q.frente_modelo()
		ob.global_transform = Transform3D(lleva(d), q.vivo.punta_arma())
		var k := suave((t - 0.10) / 1.3)
		var x := Vector3(0, 0, 0.62)
		for i in 12:
			var w := fposmod(t * 1.7 + i / 12.0, 1.0)
			var r := 0.85 * (1.0 - w) * (0.5 + 0.5 * k)
			var g := TAU * (i / 12.0 * 5.0 + w * 0.8)
			var p := x + Vector3(cos(g) * r, sin(g) * r, -0.3 + 0.5 * w)
			if i % 3 == 0:
				ob.pon("Hoja%d" % (i % 3), p, ry(g) * rx(3.0 * w), 0.6 * nace(w, 0.2, 0.25) * k)
			else:
				ob.pon("EstC", p, lleva(Vector3(-sin(g), cos(g), 0.5)), 0.55 * nace(w, 0.2, 0.25) * k)
		ob.pon("AnilloV", x + Vector3(0, 0, 0.25), rz(6.0 * t), Vector3(0.34, 0.34, 0.5) * (1.25 - 0.35 * k) * k)
		if t > 1.5 and t < 1.76:                                 # cargada entera
			ob.pon("DestV", x, rz(t), 0.8 * nace((t - 1.5) / 0.26, 0.14, 0.7))
		ob.alumbra(x, VERDE, 1.3 * k)
	return o


## Sale con todo lo que cargó: más larga, más gruesa y con más anillos.
func disparo_cargado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var p: Vector3 = (ctx["punto"] as Vector3) - q.global_position      # los demás jugadores saben cuánto cargó por el punto que llega de la red
	var largo := Vector2(p.x, p.z).length()
	if largo < 1.0:
		largo = float(ctx["mec"].get("alcance", 10))
	var f := clampf((largo - 7.0) / 8.0, 0.0, 1.0)
	var e := 1.15 + 0.60 * f
	var o := obra(ctx, SALE, SALE + largo / V_TENSA + 1.0, func(ob: Obra, t: float) -> void:
		var a := ob.mu()
		var w := t - SALE
		var u := w * V_TENSA / largo
		if u < 1.0:
			var x := a + Vector3(0, 0, largo * u)
			ob.pon("FlechaO" if ob.oro else "FlechaL", x, rz(14.0 * t), e)
			ob.pon("EstO" if ob.oro else "EstV", x - Vector3(0, 0, 0.5), rz(9.0 * t), Vector3(1.9, 1.9, 1.9 * minf(1.0, u * 4.0 + 0.2)) * (0.6 + 0.4 * f))
			ob.pon("AnilloV", x, rz(11.0 * t), Vector3(0.36, 0.36, 0.9))
			ob.alumbra(x, VERDE, 2.2)
		for i in 2 + int(round(2.0 * f)):
			var v := (w - 0.045 * i) / 0.40
			if v > 0.0 and v < 1.0:
				var r := (0.40 + 0.75 * sale(v)) * nace(v, 0.1, 0.7) * (0.7 + 0.3 * f)
				ob.pon("AnilloV", a + Vector3(0, 0, 1.0 + 1.9 * i), rz(3.0 * v + i), Vector3(r, r, 0.25)))
	_al_golpear(ctx, o, "DestV", 0.8 + 0.35 * f, true)


## Con punta de luz: deja un túnel de anillos blancos en su camino.
func flecha_perforante(ctx: Dictionary) -> void:
	var largo := float(ctx["mec"].get("alcance", 10))
	if _vale(ctx["principal"]):
		ctx["t_impacto"] = (ctx["principal"].global_position as Vector3).distance_to(ctx["quien"].global_position) / V_LINEA
	var o := obra(ctx, SALE, SALE + largo / V_LINEA + 0.8, func(ob: Obra, t: float) -> void:
		var a := ob.mu()
		var u := (t - SALE) * V_LINEA / largo
		if u < 1.0:
			var x := a + Vector3(0, 0, largo * u)
			ob.pon("FlechaO" if ob.oro else "FlechaB", x, rz(10.0 * t), 1.35)
			ob.pon("EstO" if ob.oro else "EstB", x - Vector3(0, 0, 0.4), Basis.IDENTITY, Vector3(1.7, 1.7, 2.2 * minf(1.0, u * 4.0 + 0.15)))
			ob.alumbra(x, CLARO, 1.7)
		for i in int(largo) - 1:
			var z := 1.0 + 1.05 * i
			var w := (t - SALE - z / V_LINEA) / 0.55
			if w > 0.0 and w < 1.0:
				ob.pon("AnilloB", a + Vector3(0, 0, z), rz(0.5 * i + 1.2 * w), (0.20 + 0.26 * sale(w * 1.4)) * nace(w, 0.10, 0.65)))
	_al_golpear(ctx, o, "DestB", 0.95)


func tiro_rapido(ctx: Dictionary) -> void:
	if not ctx["mec"].get("triple_flecha", false):
		_flecha_suelta(ctx, "FlechaP", "EstB", 1.1, "DestB", 0.7)
		return
	var cada := float(ctx["mec"].get("cada", 0.18))
	var n := int(ctx["mec"].get("golpes", 3))
	var tp := SALE + maxf(0.05, float(ctx["t_impacto"]))
	var blanco := [Vector3.ZERO]
	var o := obra(ctx, SALE, tp + (n - 1) * cada + 0.5, func(ob: Obra, _t: float) -> void:
		for i in n:
			ob.vuela(SALE + i * cada, tp + i * cada, ob.mu(SALE + i * cada), blanco[0], "FlechaP", "EstB", 1.1))
	blanco[0] = _blanco(ctx, o)
	for i in n:
		o.golpe(tp + i * cada, blanco[0], "DestB", 0.7)


## La que va derecho al elegido y llega justo cuando entra el golpe.
static func _flecha_suelta(ctx: Dictionary, flecha: String, estela: String, tam: float, destello: String, golpe_: float, dura := 0.4, arco := 0.0, ademas := Callable()) -> Obra:
	var tp := SALE + maxf(0.05, float(ctx["t_impacto"]))
	var b := [Vector3.ZERO]
	var o := obra(ctx, SALE, tp + dura, func(ob: Obra, t: float) -> void:
		ob.vuela(SALE, tp, ob.mu(), b[0], flecha, estela, tam, arco)
		if ademas.is_valid():
			ademas.call(ob, t, tp, b[0]))
	b[0] = _blanco(ctx, o)
	o.golpe(tp, b[0], "DestO" if o.oro and destello in ["DestB", "DestV"] else destello, golpe_)
	return o


## Va encendida, soltando brasas, y al chocar revienta en llamas y cubitos naranjas.
func flecha_explosiva(ctx: Dictionary) -> void:
	var r := float(ctx["mec"].get("radio", 2.0))
	var piso: float = (ctx["punto"] as Vector3).y - ctx["quien"].global_position.y
	_flecha_suelta(ctx, "FlechaF", "EstF", 1.3, "DestF", 0.5, 2.3, 0.12, func(ob: Obra, t: float, tp: float, b: Vector3) -> void:
		var u := (t - SALE) / (tp - SALE)
		var a := ob.mu()
		if u < 1.0:
			for i in 12:
				var v := u - 0.035 * (i + 1)
				if v > 0.0:
					ob.pon("Brasa%d" % (i % 3), a.lerp(b, v) + Vector3(0.06 * sin(9.0 * i + 8.0 * t), 0.05 * cos(7.0 * i) - 0.008 * i, 0), rx(9.0 * t + i), 1.5 * (1.0 - i / 13.0))
			return
		var c := Vector3(b.x, piso + 0.05, b.z)
		ob.llamarada(tp, c, r * 0.92)
		for i in (17 if ob.poco else 34):
			var w := (t - tp) / azar(3, i, 0, 0.55, 0.90)
			if w >= 1.0:
				continue
			var y := 1.0 - 2.0 * (i + 0.5) / 34.0
			var s := sqrt(1.0 - y * y)
			var x := c + Vector3.UP * 0.30 + Vector3(s * cos(2.4 * i), absf(y) * 0.9 + 0.1, s * sin(2.4 * i)) * r * azar(3, i, 1, 0.55, 1.0) * sale(w * 1.35) - Vector3.UP * 1.6 * w * w
			x.y = maxf(piso + 0.06, x.y)
			ob.pon("Cubo%d" % (i % 3), x, rx(7.0 * w + i) * ry(5.0 * w + i), azar(3, i, 2, 1.1, 2.2) * nace(w, 0.07, 0.55))
		ob.alumbra(c + Vector3.UP, FUEGO, 3.6 * (1.0 - (t - tp) / 0.5)))


## El ojo dorado se abre sobre él un instante y su luz le baja al arco: mientras dure, sus flechas son doradas.
func ojo_del_halcon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	q.vivo.set_meta(DORADAS, _ahora() + float(ctx["mec"].get("duracion", 8)))
	obra(ctx, 0.0, 2.7, func(ob: Obra, t: float) -> void:
		if is_instance_valid(q):
			ob.global_position = q.global_position
		var c := Vector3(0, 2.95, 0.10)
		var ab := suave((t - 0.20) / 0.22) * (1.0 - suave((t - 1.20) / 0.25))
		var k := suave((t - 0.08) / 0.14) * (1.0 - suave((t - 1.30) / 0.20))
		if k > 0.01:
			var y := 0.06 + 0.94 * ab * (1.0 - 0.92 * pow(maxf(0.0, 1.0 - absf(t - 0.86) / 0.07), 1.5))
			ob.pon("OjoH", c, Basis.IDENTITY, Vector3(0.95, 0.95 * maxf(0.10, y), 0.95) * (0.55 + 0.45 * k) * k)
			ob.pon("Iris", c + Vector3(0.10 * sin(3.2 * t) * ab, 0, 0.04), Basis.IDENTITY, Vector3(0.95, 0.95 * maxf(0.02, y), 0.95) * k * (1.0 + 0.06 * sin(TAU * t * 6.0)))
			ob.alumbra(c, ORO, 2.4 * k)
		var w := (t - 0.24) / 0.5
		ob.pon("DestO", c, rz(w), 1.5 * nace(w, 0.10, 0.75))
		w = (t - 0.30) / 0.7
		if w > 0.0 and w < 1.0:
			ob.pon("HazO", Vector3.ZERO, Basis.IDENTITY, Vector3(0.62, 2.9, 0.62) * nace(w, 0.15, 0.6))
			ob.pon("OndaO", Vector3.UP * 0.02, ry(w), (0.3 + 1.5 * sale(w)) * suave((1.0 - w) / 0.3))
		if t > 0.35:
			for i in 12:
				w = fposmod((t - 0.35) * 0.9 + i / 12.0, 1.0)
				var g := TAU * (i / 12.0 * 3.0 + w * 0.5)
				ob.pon("EstO", Vector3(cos(g) * 0.55, 0.1 + 1.9 * w, sin(g) * 0.55), lleva(Vector3.UP), 0.30 * nace(w, 0.2, 0.4) * (1.0 - suave((t - 2.2) / 0.4))))


# ------------------------------------------------------------------ Lluvia

## Un abanico de flechas. La que no le pega a nadie queda clavada en el suelo.
static func _abanico(ctx: Dictionary, n: int, flecha: String, estela: String, tam: float, ademas := Callable()) -> void:
	var q: Node3D = ctx["quien"]
	var alc := float(ctx["mec"].get("alcance", 8))
	var ang := deg_to_rad(float(ctx["mec"].get("angulo", 60)))
	if _vale(ctx["principal"]):
		ctx["t_impacto"] = (ctx["principal"].global_position as Vector3).distance_to(q.global_position) / V_LINEA
	var van := []
	var o := obra(ctx, SALE, SALE + alc / V_LINEA + 2.0, func(ob: Obra, t: float) -> void:
		var a := ob.mu()
		for i in van.size():
			var b: Vector3 = van[i][0]
			var tp := SALE + Vector2(b.x, b.z).length() / V_LINEA
			ob.vuela(SALE + 0.006 * absi(i - n / 2), tp, a, b, flecha, estela, tam)
			if not van[i][1]:
				var w := t - tp
				var k := suave(w / 0.04) * (1.0 - suave((w - 1.4) / 0.3))
				if w > 0.0 and k > 0.01:
					ob.pon("Clavada", b, ry(atan2(b.x, b.z)) * rx(0.10 * sin(40.0 * w) * exp(-9.0 * w)), 1.1 * k)
					ob.pon("Terron", b, ry(i), 1.2 * k)
		if ademas.is_valid():
			ademas.call(ob, t))
	var hay := []
	if q.is_inside_tree():
		for e in q.get_tree().get_nodes_in_group("objetivo_combate"):
			if _vale(e) and e != q and e.get("ko") != true:
				hay.append([o.to_local(e.global_position), _alto(e)])
	for i in n:
		var g := (-0.5 + float(i) / (n - 1)) * ang * 0.92
		var d := Vector3(sin(g), 0, cos(g))
		var b := [d * alc, false]
		var cerca := alc
		for e in hay:
			var p: Vector3 = e[0]
			var l := p.dot(d)
			if l > 0.3 and l < cerca and Vector2(p.x - d.x * l, p.z - d.z * l).length() < 0.55:
				cerca = l
				b = [Vector3(d.x * l, p.y + float(e[1]) * 0.55, d.z * l), true]
		van.append(b)
	_al_golpear(ctx, o, "DestV", 0.75)


func flecha_multiple(ctx: Dictionary) -> void:
	_abanico(ctx, int(ctx["mec"].get("flechas", 5)), "FlechaL", "EstV", 1.1)


## Tres flechas y un soplo de polvo a los pies.
func disparo_de_retirada(ctx: Dictionary) -> void:
	_abanico(ctx, int(ctx["mec"].get("flechas", 3)), "FlechaP", "EstB", 1.15, func(ob: Obra, t: float) -> void:
		for i in 12:
			var u := (t - SALE - 0.015 * i) / 0.7
			if u > 0.0 and u < 1.0:
				var g := PI * (i + azar(5, i, 0, -0.6, 0.6)) / 11.0
				ob.pon("Humo0", Vector3(cos(g) * 0.5, 0.10, 0.35) + Vector3(cos(g), 0.28, 0.85 * sin(g) + 0.3) * sale(u) * azar(5, i, 1, 0.55, 1.25), ry(i + u),
						(0.16 + 0.20 * u) * azar(5, i, 2, 0.5, 1.35) * nace(u, 0.15, 0.6)))


## Salta hacia atrás (lo mueve el juego); las hojas quedan girando donde estaba y la flecha sale en el aire.
func salto_atras(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	ctx["t_impacto"] = maxf(float(ctx["t_impacto"]), SALE + q.global_position.distance_to(ctx["punto"]) / V_LINEA)
	var tp := float(ctx["t_impacto"])
	var b := [Vector3.ZERO]
	var o := obra(ctx, 0.0, maxf(tp + 0.3, 1.4), func(ob: Obra, t: float) -> void:
		if t >= SALE:
			ob.vuela(SALE, tp, ob.mu(), b[0], "FlechaL", "EstV", 1.2)
		var w := t - 0.04
		var k := suave(w / 0.12) * (1.0 - suave((w - 0.75) / 0.35))
		if w > 0.0 and k > 0.01:
			ob.pon("Remolino", Vector3.ZERO, ry(-11.0 * t), Vector3(0.85, 1.15, 0.85) * k * (0.7 + 0.5 * sale(w)))
			ob.pon("Remolino", Vector3.UP * 0.2, ry(-8.0 * t + 2.0), Vector3(0.55, 1.35, 0.55) * k)
		for i in (12 if ob.poco else 24):
			var u := w / azar(6, i, 0, 0.9, 1.25)
			if u > 0.0 and u < 1.0:
				var g := TAU * (i / 24.0 * 5.0) - 9.0 * w * azar(6, i, 1, 0.7, 1.2)
				var r := (0.35 + 0.75 * u) * azar(6, i, 2, 0.6, 1.1)
				ob.pon("Hoja%d" % (i % 3), Vector3(cos(g) * r, 0.08 + azar(6, i, 3, 0.4, 1.7) * sale(u * 1.2), sin(g) * r), ry(-g) * rx(6.0 * w + i), azar(6, i, 4, 0.7, 1.1) * nace(u, 0.10, 0.35)))
	b[0] = _blanco(ctx, o)
	o.golpe(tp, b[0], "DestO" if o.oro else "DestV", 0.8)


## Cinco oleadas: dispara al cielo y caen sobre el círculo, cada una cuando entra su golpe.
func tormenta_de_flechas(ctx: Dictionary) -> void:
	var r := float(ctx["mec"].get("radio", 2.5))
	ctx["t_impacto"] = 0.42
	var c := [Vector3.ZERO]
	var o := obra(ctx, SALE, 3.0, func(ob: Obra, t: float) -> void:
		var k := suave((t - 0.18) / 0.25) * (1.0 - suave((t - 2.27) / 0.35))
		if k > 0.01:
			ob.pon("PisoV", c[0] + Vector3.UP * 0.03, ry(0.6 * t), Vector3(r * k, 1.0, r * k))
			ob.alumbra(c[0] + Vector3.UP * 0.6, VERDE, 0.9 * k)
		for j in OLAS.size():
			var ola: float = OLAS[j]
			var w := (t - ola) / 0.30
			if w >= 0.0 and w < 1.0:
				var a := ob.mu(ola)
				for i in 3:
					var d := Vector3(0.10 * (i - 1), 0.80, 0.62).normalized()
					var e := 1.0 - suave((w - 0.8) / 0.2)
					ob.pon("FlechaO" if ob.oro else "FlechaL", a + d * (0.5 + 5.6 * w), lleva(d), e)
					ob.pon("EstO" if ob.oro else "EstV", a + d * (0.1 + 5.6 * w), lleva(d), 0.9 * minf(1.0, w * 5.0) * e)
			for i in 7:
				var g := azar(8 + j, i, 0, 0.0, TAU)
				var s := r * sqrt(azar(8 + j, i, 1)) * 0.92
				ob.cae(ola + 0.42 + 0.02 * i, c[0] + Vector3(cos(g) * s, 0, sin(g) * s), 100 + j * 20 + i))
	c[0] = o.to_local(ctx["punto"])


## Suben al cielo y caen como lluvia en un círculo marcado en verde.
func lluvia_de_flechas(ctx: Dictionary) -> void:
	var r := float(ctx["mec"].get("radio", 3.0))
	var dura := float(ctx["mec"].get("duracion", 5))
	ctx["t_impacto"] = 0.60
	var t0 := SALE + 0.50
	var c := [Vector3.ZERO]
	var o := obra(ctx, SALE, t0 + dura + 1.4, func(ob: Obra, t: float) -> void:
		var k := suave((t - 0.30) / 0.4) * (1.0 - suave((t - t0 - dura) / 0.4))
		var w := t - SALE
		if w < 0.6:
			var a := ob.mu()
			for i in 9:
				var u := (w - 0.012 * i) / 0.42
				if u >= 0.0 and u < 1.0:
					var d := Vector3(0.16 * sin(2.4 * i) * (i / 9.0 + 0.3), 1.0, 0.30 + 0.14 * cos(2.4 * i)).normalized()
					var e := 1.0 - suave((u - 0.85) / 0.15)
					ob.pon("FlechaO" if ob.oro else "FlechaL", a + d * (0.4 + 7.5 * u), lleva(d), 1.05 * e)
					ob.pon("EstO" if ob.oro else "EstV", a + d * 7.5 * u, lleva(d), minf(1.0, u * 5.0) * e)
		if k > 0.01:
			ob.pon("PisoV", c[0] + Vector3.UP * 0.03, ry(0.5 * t), Vector3(r * k, 1.0, r * k))
			ob.pon("PisoV", c[0] + Vector3.UP * 0.04, ry(-0.8 * t), Vector3(r * 0.55 * k, 1.0, r * 0.55 * k))
			ob.pon("HazV", c[0], Basis.IDENTITY, Vector3(r * 0.98, 0.9 * k, r * 0.98))
			ob.alumbra(c[0] + Vector3.UP, VERDE, 1.6 * k)
		var cada := 1.0 / (9.0 if ob.poco else 15.0)
		var ya := int((t - t0 - 1.3) / cada)
		for i in range(maxi(0, ya), mini(int(dura / cada), int((t - t0 + 0.3) / cada) + 1)):
			var g := azar(20, i, 0, 0.0, TAU)
			var s := r * sqrt(azar(20, i, 1)) * 0.94
			ob.cae(t0 + 0.10 + i * cada, c[0] + Vector3(cos(g) * s, 0, sin(g) * s), 200 + i % 60, 1.1, 0.7, "FlechaL" if i % 4 == 0 else "FlechaP")
		for j in int(dura):
			var u := (t - t0 - 0.10 - j) / 0.6
			if u > 0.0 and u < 1.0:
				ob.pon("OndaV", c[0] + Vector3.UP * 0.03, ry(j), r * sale(u) * suave((1.0 - u) / 0.3)))
	c[0] = o.to_local(ctx["punto"])
	_al_golpear(ctx, o, "DestV", 0.6)


# ------------------------------------------------------------------ Naturaleza

## La flecha florece al pegar: del suelo salen raíces y tres ramas que lo amarran hasta que se suelta.
func flecha_de_enredadera(ctx: Dictionary) -> void:
	var tp := SALE + maxf(0.05, float(ctx["t_impacto"]))
	_flecha_suelta(ctx, "FlechaH", "EstS", 1.25, "DestS", 0.8, 0.4, 0.0, func(ob: Obra, t: float, tp_: float, b: Vector3) -> void:
		var u := (t - SALE) / (tp_ - SALE)
		for i in 7:
			var v := u - 0.06 * (i + 1)
			if v > 0.0 and u < 1.0:
				ob.pon("Hoja%d" % (i % 3), ob.mu().lerp(b, v) + Vector3(0.10 * sin(5.0 * i + 6.0 * t), 0.10 * cos(4.0 * i), 0), ry(5.0 * t + i) * rx(3.0 * t), 0.7 * (1.0 - i / 8.0)))
	var p = ctx["principal"]
	if _vale(p):
		_amarrar(ctx["escena"], p, tp - SALE, float(ctx["mec"].get("estado", {}).get("s", 2.0)))


## Las ramas lo siguen y duran lo que dura el amarre. tarda: segundos hasta que lo agarran.
static func _amarrar(escena: Node, p: Node3D, tarda: float, dura: float) -> void:
	p.set_meta(AMARRA, _ahora() + tarda + 0.6)
	var h := _alto(p)
	var r := 0.30 * h + 0.16
	var fin := [tarda + dura]
	var suelto := [false]
	_obra_en(escena, p.global_position, Vector3.BACK, null, 0.0, tarda + dura * 2.0 + 1.6, func(ob: Obra, t: float) -> void:
		var w := t - tarda
		if w <= 0.0:
			return
		if not is_instance_valid(p):
			ob.queue_free()
			return
		ob.global_position = p.global_position
		if not suelto[0]:
			var e = Estados.si_hay(p)
			var sigue: bool = e != null and e.tiene("enredado")
			if sigue:
				fin[0] = maxf(fin[0], t)                     # con más rango dura más: hasta que se suelte
			if (w > 0.35 and e != null and not sigue) or (e == null and t > fin[0]) or p.get("ko") == true:
				fin[0] = t
				suelto[0] = true
		var k := 1.0 - suave((t - float(fin[0])) / 0.35) if suelto[0] else 1.0
		if k <= 0.01:
			ob.hojas(fin[0], Vector3.UP * h * 0.4, 12, 0.8, 4, 1.4, 0.8)
			return
		ob.pon("Raices", Vector3.ZERO, ry(0.3), Vector3(r * 1.6, 1.0, r * 1.6) * suave(w / 0.16) * k)
		var ap := 1.0 - 0.06 * suave((w - 0.10) / 0.10) - 0.05 * exp(-3.0 * w) * sin(12.0 * w)
		for i in 3:
			var e := suave((w - 0.05 * i) / 0.26)
			var a := r * ap * (1.25 - 0.25 * e)
			ob.pon("Amarra%d" % i, Vector3.ZERO, ry(-1.6 * (1.0 - e)), Vector3(a, h * 0.86 * e, a) * (0.55 + 0.45 * k) * minf(1.0, k / 0.3))
		ob.hojas(tarda, Vector3.UP * h * 0.5, 12, 0.9, 3, 1.8, 1.0))


## Una semilla escondida en el pasto. El primero que la pisa abre la flor de golpe.
func trampa_de_espinas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var semilla := func(ob: Obra, t: float) -> void:
		var w := t - SALE
		var k := suave(w / 0.18) * (1.0 - suave((t - ob.dur + 0.4) / 0.4))
		if w <= 0.0 or k <= 0.01:
			return
		ob.pon("Semilla", Vector3.ZERO, ry(0.4 + 0.1 * sin(3.0 * t)), 0.95 * k * (1.0 + 0.06 * sin(TAU * t * 1.2)))
		var r := k * (0.86 + 0.14 * exp(-3.0 * w)) * (1.0 - 0.72 * suave((w - 0.5) / 0.5))
		ob.pon("PisoV", Vector3.UP * 0.02, ry(0.4 * t), Vector3(r, 1.0, r))
		var u := w / 0.4
		if u < 1.0:
			ob.pon("OndaV", Vector3.UP * 0.02, Basis.IDENTITY, (0.2 + 0.9 * sale(u)) * suave((1.0 - u) / 0.3))
	if ctx["solo_visual"]:                                       # la de otro: se ve que planta algo, pero no dónde quedó
		_obra_en(ctx["escena"], q.global_position + (ctx["dir"] as Vector3) * float(ctx["mec"].get("alcance", 2)), ctx["dir"], q, 0.0, 1.4, semilla)
		return
	var m := Obra.new()
	m.dur = float(ctx["mec"].get("duracion", 30)) + 5.0
	m.paso = semilla
	m.poco = _calidad(q) >= 2
	ctx["modelo_trampa"] = m
	var escena: Node = ctx["escena"]
	var poco := m.poco
	var dura := float(ctx["mec"].get("estado", {}).get("s", 3.0))
	ctx["al_activar_trampa"] = func(pos: Vector3, obj: Node3D, modelo: Node3D) -> void:
		modelo.visible = false
		if not is_instance_valid(escena):
			return
		var o := _obra_en(escena, pos, Vector3.BACK, null, 0.0, dura + 0.6, func(ob: Obra, t: float) -> void:
			var z := suave(t / 0.10)
			var f := 1.0 - suave((t - dura) / 0.35)
			for i in 7:
				var g := TAU * i / 7.0
				var a := lerpf(1.35, 0.42, z * (1.0 + 0.25 * exp(-9.0 * t) * sin(26.0 * t)))
				ob.pon("Petalo%d" % i, Vector3(cos(g) * 0.16, 0.03, sin(g) * 0.16), ry(-g + PI / 2.0) * rx(-a), 1.45 * z * f)
			ob.pon("Puas", Vector3.ZERO, ry(0.2), Vector3(0.95, sale(t / 0.14) * (1.0 + 0.2 * exp(-8.0 * t)), 0.95) * f)
			ob.hojas(0.0, Vector3.UP * 0.3, 16, 1.1, 7, 2.6, 1.1)
			ob.alumbra(Vector3.UP * 0.5, VERDE, 1.6 * exp(-3.0 * t)))
		o.poco = poco
		o.golpe(0.03, Vector3.UP * 0.6, "DestV", 1.0)
		if is_instance_valid(obj):
			_amarrar(escena, obj, 0.0, dura)


## Una flecha de savia por lo alto que se deshace en hojitas sobre el aliado.
func flecha_de_savia(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var a: Node3D = ctx["aliado"] if _vale(ctx.get("aliado")) else q
	var h := _alto(a)
	var mio := a == q
	var tp := SALE + (0.55 if mio else maxf(0.25, a.global_position.distance_to(q.global_position) / 12.0))
	var o := obra(ctx, 0.0, tp + 1.8, func(ob: Obra, t: float) -> void:
		var c := ob.to_local(a.global_position) if is_instance_valid(a) else Vector3.ZERO
		var b := c + Vector3.UP * h * 1.05
		if t >= SALE:
			ob.vuela(SALE, tp, ob.mu(), b, "FlechaH", "EstS", 1.2, 2.2 if mio else 1.1, 3.0)
		var w := t - tp
		if w <= 0.0:
			return
		for i in (13 if ob.poco else 26):
			var u := (w - 0.02 * i) / 1.5
			if u > 0.0 and u < 1.0:
				var g := TAU * (i / 26.0 * 4.0) + 3.0 * w
				var r := (0.65 - 0.15 * u) * azar(9, i, 0, 0.7, 1.1)
				ob.pon("Hoja%d" % (i % 2), c + Vector3(cos(g) * r, h * 1.05 * (1.05 - 0.95 * u) + 0.06 * sin(6.0 * w + i), sin(g) * r), ry(-g) * rx(2.0 * w + i) * rz(w), azar(9, i, 1, 0.6, 1.0) * nace(u, 0.12, 0.3))
		var u := (w - 0.1) / 1.2
		if u > 0.0 and u < 1.0:
			ob.pon("HazS", c, Basis.IDENTITY, Vector3(0.60, 1.2 * h + 0.2, 0.60) * nace(u, 0.2, 0.5))
			ob.pon("OndaV", c + Vector3.UP * 0.02, ry(u), (0.25 + 0.75 * sale(u)) * suave((1.0 - u) / 0.3))
			ob.alumbra(c + Vector3.UP * 0.8, VERDE, 1.6 * nace(u, 0.2, 0.5))
		for i in 6:
			u = (w - 0.15 - 0.10 * i) / 0.8
			ob.pon("EstS", c + Vector3(cos(2.4 * i) * 0.42, 0.2 + 1.5 * u, sin(2.4 * i) * 0.42), lleva(Vector3.UP), 0.35 * nace(u, 0.2, 0.4)))
	o.golpe(tp, o.to_local(a.global_position) + Vector3.UP * h * 1.05, "DestS", 1.0)


## Escarabajos dorados que salen de su mano y zumban en círculo sobre el lugar.
func enjambre_de_escarabajos(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var r := float(ctx["mec"].get("radio", 2.5))
	var dura := float(ctx["mec"].get("duracion", 4))
	ctx["t_impacto"] = 0.45
	var c := [Vector3.ZERO]
	var de := [Vector3(0, 1.2, 0.4)]
	var fin0 := SALE + 0.45 + dura - 0.4
	var o := obra(ctx, SALE, fin0 + 1.6, func(ob: Obra, t: float) -> void:
		var k := suave((t - 0.40) / 0.4) * (1.0 - suave((t - fin0) / 0.4))
		if k > 0.01:
			ob.pon("PisoO", c[0] + Vector3.UP * 0.03, ry(-0.5 * t), Vector3(r * k, 1.0, r * k))
			ob.alumbra(c[0] + Vector3.UP * 0.8, ORO, 1.0 * k)
		for i in (15 if ob.poco else 30):
			var t0 := SALE + 0.010 * i
			var tarda := azar(11, i, 0, 0.32, 0.45)
			var u := (t - t0) / tarda
			var fin := suave((t - fin0 - 0.02 * i) / 0.45)
			if u <= 0.0 or fin >= 1.0:
				continue
			var donde := func(tt: float) -> Vector3:
				var g := azar(11, i, 1, 0.0, TAU) + (1.0 if i % 4 != 0 else -1.0) * azar(11, i, 2, 3.6, 5.6) * tt
				var s := r * (0.30 + 0.62 * sqrt(azar(11, i, 3)))
				var y: Vector3 = c[0] + Vector3(cos(g) * s * (1.0 + 0.12 * sin(3.0 * tt + i)), azar(11, i, 4, 0.35, 1.45) + 0.22 * sin(5.0 * tt + i), sin(g) * s * (1.0 + 0.12 * cos(2.6 * tt + i)))
				var v := (tt - t0) / tarda
				return y if v >= 1.0 else (de[0] as Vector3).lerp(y, suave(v)) + Vector3(0.25 * sin(7.0 * tt + i), 0.15 * cos(9.0 * tt + i), 0) * minf(1.0, v * 3.0) * (1.0 - v)
			var x: Vector3 = donde.call(t)
			var d: Vector3 = donde.call(t + 0.02) - x + Vector3(0, 0, 0.00001)
			x += Vector3.UP * 2.6 * fin * fin
			var e := (0.72 if i % 3 != 0 else 1.0) * suave(u * 6.0) * (1.0 - fin)
			var gi := lleva(d * Vector3(1, 0.4, 1))
			ob.pon("Escar", x, gi, e)
			var al := 0.85 * sin(TAU * t * 17.0 + i)
			ob.pon("AlaED", x + gi * Vector3(0, 0.03, 0) * e, gi * rz(0.35 + al * 0.8), e)
			ob.pon("AlaEI", x + gi * Vector3(0, 0.03, 0) * e, gi * rz(-(0.35 + al * 0.8)), e))
	c[0] = o.to_local(ctx["punto"])
	if is_instance_valid(q.vivo):
		de[0] = o.to_local(q.vivo.lugar("DedosI").origin)
	_al_golpear(ctx, o, "DestO", 0.55)


## Baja en picada del cielo y le da vueltas al objetivo; cada golpe es otra picada. Dónde anda y cuándo pega lo lleva Lanzador._invocar.
func halcon_companero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var baja := [-9.0, null]                                       # la picada: cuándo empezó y a quién
	var plumas := []
	ctx["crear_invocacion"] = func(_i: int) -> Node3D:
		var nodo := Node3D.new()
		var antes := [Vector3.INF, Vector3.BACK]
		var ob := Obra.new()
		ob.dur = 60.0
		ob.poco = _calidad(q) >= 2
		ob.top_level = true
		ob.paso = func(o: Obra, t: float) -> void:
			var centro := nodo.global_position
			o.global_transform = Transform3D(Basis.IDENTITY, centro)
			var x := Vector3.ZERO
			var u := (t - float(baja[0])) / 0.34
			if u < 1.0 and _vale(baja[1]):
				x = (baja[1].global_position + Vector3.UP * _alto(baja[1]) * 0.85 - centro) * sin(PI * u)
			var va := centro + x
			if antes[0] != Vector3.INF and t > 0.0:
				var v: Vector3 = va - antes[0]
				if v.length() > 0.004:
					antes[1] = (antes[1] as Vector3).slerp(v.normalized(), 0.35).normalized() if (antes[1] as Vector3).dot(v.normalized()) > -0.95 else v.normalized()
			antes[0] = va
			var d: Vector3 = antes[1]
			var lado := Vector3.UP.cross(d).normalized() if absf(d.y) < 0.97 else Vector3.RIGHT
			var pica := suave((-d.y - 0.35) / 0.35)
			var g := Basis(lado, d.cross(lado), d) * rz(0.40 * (1.0 - pica))
			var e := 1.15 * suave(t / 0.12)
			o.pon("Halcon", x, g, e)
			var al := lerpf(0.62 * sin(TAU * t * 3.4) + 0.12, 0.30, pica)
			o.pon("AlaHD", x + g * Vector3(0.085, 0.045, 0.02) * e, g * ry(0.95 * pica) * rz(al), e)
			o.pon("AlaHI", x + g * Vector3(-0.085, 0.045, 0.02) * e, g * ry(-0.95 * pica) * rz(-al), e)
			if pica > 0.3:
				o.pon("EstO", x - d * 0.35, lleva(d), Vector3(1.6, 1.6, 1.3))
			for p in plumas:
				var w: float = t - float(p[0])
				for i in 5:
					var largo := azar(p[0], i, 0, 0.6, 1.0)
					if w > 0.0 and w < largo:
						var a := azar(p[0], i, 1, 0.0, TAU)
						o.pon("Hoja2", (p[1] as Vector3) - centro + Vector3(cos(a) * 0.6 * sale(w), 0.5 * w - 0.9 * w * w, sin(a) * 0.6 * sale(w)), ry(a + 5.0 * w) * rx(3.0 * w), 0.7 * nace(w / largo, 0.1, 0.4))
				o.pon("DestO", (p[1] as Vector3) - centro, rz(w), 0.95 * nace(w / 0.26, 0.14, 0.7))
		nodo.add_child(ob)
		nodo.set_meta("obra", ob)
		return nodo
	ctx["golpe_invocacion"] = func(nodo: Node3D, obj: Node3D) -> void:
		var ob: Obra = nodo.get_meta("obra")
		baja[0] = ob.t
		baja[1] = obj
		plumas.append([ob.t + 0.15, obj.global_position + Vector3.UP * _alto(obj) * 0.8])
		if plumas.size() > 2:
			plumas.pop_front()
