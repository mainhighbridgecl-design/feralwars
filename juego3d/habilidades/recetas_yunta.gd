extends RefCounted
## La Yunta son las dos hachas del Rottweiler, y acá está el fuego que dejan: sus golpes normales y sus quince habilidades de Berserker cuando lleva su modelo con esqueleto
## (juego3d/jugador/personaje_vivo.gd). Mismas medidas y mismos tiempos que las de recetas_perros.gd. Las llama Recetas.dibujar, en la pantalla de cada uno.
##
## Todo sale de él: los filos que pone al rojo, el piso que pisa con su herradura, el horno que lleva en el pecho, su yunque y las planchas que forjó.
##   Filos    sigue las dos hojas por donde pasan de verdad y les deja el fuego del Cangrejo boxeador (luces_suaves.gd, cinta de fuego). El color es el de la rareza de sus hachas:
##            en el épico arde violeta
##   piezas   las lajas, la herradura, la huella y las planchas las hace herramientas/rottweiler_efectos.py (arte3d/vivos/perro_rottweiler/efectos.glb)

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")      # el polvo, las chispas, las grietas y las cuentas de siempre
const Son := preload("res://juego3d/audio/son.gd")
const PERSONAJE := preload("res://juego3d/materiales/personaje.gdshader")
const PIEZAS := "res://arte3d/vivos/perro_rottweiler/efectos.glb"
const HABILIDADES := ["doble_hachazo", "torbellino_de_hachas", "hachazo_de_lado", "hacha_voladora", "ejecutar", "rabia", "salto_furioso", "cabezazo", "pisoton_furioso", "frenesi",
		"grunido", "segundo_aire", "rugido_de_reto", "aguante_de_hierro", "imparable"]

## Por dónde deja fuego cada hoja: animación -> [mano, desde qué segundo, hasta cuál, cuánto]. Los mismos de herramientas/rottweiler_pelea.py (RASTROS).
const FILOS := {
	"Ataque1": [["I", 0.085, 0.185, 1.0], ["D", 0.420, 0.545, 1.0]], "Ataque2": [["I", 0.082, 0.200, 0.9], ["D", 0.082, 0.200, 0.9], ["I", 0.415, 0.540, 1.0], ["D", 0.415, 0.540, 1.0]],
	"Ataque3": [["I", 0.085, 0.200, 0.9], ["D", 0.085, 0.200, 0.9], ["I", 0.405, 0.520, 1.15], ["D", 0.405, 0.520, 1.15]],
	"Doble_hachazo": [["I", 0.130, 0.245, 1.1], ["D", 0.315, 0.430, 1.3]], "Torbellino": [["I", 0.110, 0.800, 1.15], ["D", 0.110, 0.800, 1.15]],
	"De_lado": [["I", 0.130, 0.315, 1.15], ["D", 0.130, 0.315, 1.15]], "Voladora": [["I", 0.130, 0.200, 1.0]], "Ejecutar": [["I", 0.385, 0.470, 1.4], ["D", 0.385, 0.470, 1.4]],
	"Salto_furioso": [["I", 0.300, 0.470, 1.35], ["D", 0.300, 0.470, 1.35]],
}
const PEGA := [0.144, 0.496]            # cuándo pega cada golpe normal (los dos de la seguidilla)
const FREN := [0.18, 0.40, 0.58, 0.72, 0.84, 0.94]      # el Frenesí: cada martillazo contra la otra hacha
const HOLLIN := [[0.0, Color(0.13, 0.10, 0.09, 0.0)], [0.14, Color(0.16, 0.12, 0.11, 0.50)], [0.55, Color(0.21, 0.17, 0.16, 0.28)], [1.0, Color(0.30, 0.26, 0.25, 0.0)]]
const VAPOR := [[0.0, Color(0.92, 0.88, 0.86, 0.0)], [0.15, Color(0.92, 0.88, 0.86, 0.55)], [1.0, Color(1.0, 1.0, 1.0, 0.0)]]

## De qué color arde según la rareza de sus hachas: [lo más claro, el medio, lo oscuro, las chispas, el resplandor]
const ARDE := {
	"normal": [Color(1.0, 0.76, 0.40), Color(0.92, 0.32, 0.07), Color(0.52, 0.07, 0.02), Luz.CHISPA, Color(1.0, 0.42, 0.12)],
	"superior": [Color(1.0, 0.86, 0.45), Color(1.0, 0.42, 0.07), Color(0.80, 0.09, 0.02), Luz.CHISPA, Color(1.0, 0.46, 0.12)],
	"epico": [Color(0.96, 0.84, 1.0), Color(0.62, 0.20, 1.0), Color(0.26, 0.04, 0.66), [[0.0, Color(1.0, 0.92, 1.0, 1.0)], [0.4, Color(0.78, 0.40, 1.0, 1.0)], [1.0, Color(0.30, 0.04, 0.80, 0.0)]], Color(0.66, 0.28, 1.0)],
	"legendario": [Color(1.0, 0.97, 0.78), Color(1.0, 0.60, 0.12), Color(0.95, 0.18, 0.02), [[0.0, Color(1.0, 1.0, 0.92, 1.0)], [0.4, Color(1.0, 0.82, 0.32, 1.0)], [1.0, Color(1.0, 0.30, 0.03, 0.0)]], Color(1.0, 0.62, 0.20)],
}

const VIOLETA := {"Furia": [0.34, 0.08, 0.72]}           # sus brasas, con las hachas épicas
## Las llamas del lomo: [la punta, la de afuera, la del medio, la de adentro]. En el superior son las del modelo.
const LOMO := {
	"normal": [Color(0.86, 0.22, 0.05), Color(0.96, 0.42, 0.12), Color(1.0, 0.62, 0.22), Color(1.0, 0.80, 0.45)],
	"epico": [Color(0.66, 0.17, 0.98), Color(0.82, 0.36, 1.0), Color(0.93, 0.64, 1.0), Color(1.0, 0.93, 1.0)],
	"legendario": [Color(1.0, 0.54, 0.10), Color(1.0, 0.72, 0.22), Color(1.0, 0.88, 0.46), Color(1.0, 0.98, 0.86)],
}

static var _mallas := {}
static var _mate: ShaderMaterial = null


## Del Berserker, y solo si quien la lanza es el Rottweiler nuevo.
static func tiene(id: String, quien) -> bool:
	return id.begins_with("rottweiler__") and id.get_slice("__", 1) in HABILIDADES and _es_el(quien)


static func _es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).begins_with("perro_rottweiler") and str(quien.vivo.clase) == ""


static func dibujar(id: String, ctx: Dictionary) -> void:
	filos(ctx["quien"].vivo)
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ piezas

## c: los colores de su fuego (ARDE). En el épico lo encendido de cada pieza es violeta.
static func malla(nombre: String, c := []) -> Mesh:
	if _mallas.is_empty():
		var g: Node = (load(PIEZAS) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			_mallas[String(mi.name)] = mi.mesh
		g.free()
	if c.is_empty() or c[4] != ARDE["epico"][4]:
		return _mallas.get(nombre)
	if not _mallas.has(nombre + " épica"):
		var a := (_mallas[nombre] as Mesh).surface_get_arrays(0)
		var col: PackedColorArray = a[Mesh.ARRAY_COLOR]
		for i in col.size():
			if col[i].a < 0.55:                              # menos de 0,55 en el alfa: brilla
				var u := clampf(col[i].g * 1.25 + col[i].b * 0.35, 0.0, 1.0)
				var x := ((c[2] as Color).lerp(c[1], u * 2.0) if u < 0.5 else (c[1] as Color).lerp(c[0], u * 2.0 - 1.0)).srgb_to_linear()
				col[i] = Color(x, col[i].a)
		a[Mesh.ARRAY_COLOR] = col
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		_mallas[nombre + " épica"] = m
	return _mallas[nombre + " épica"]


## Las llamas del lomo y de los filos cuando está furioso (llamas_vivas.gdshader): también, del color de sus hachas.
static func tenir(m: ShaderMaterial, rareza: String) -> void:
	if not LOMO.has(rareza):
		return
	var v := []
	for x: Color in LOMO[rareza]:
		var y := x.srgb_to_linear()
		v.append(Vector3(y.r, y.g, y.b))
	m.set_shader_parameter("tenidas", true)
	m.set_shader_parameter("punta", v[0])
	m.set_shader_parameter("capas", PackedVector3Array([v[1], v[2], v[3]]))


static func mate() -> ShaderMaterial:
	if _mate == null:
		_mate = ShaderMaterial.new()
		_mate.shader = PERSONAJE
		_mate.set_shader_parameter("fuerza_luz", 1.35)
	return _mate


const NADA := Transform3D(Basis(Vector3(0.001, 0, 0), Vector3(0, 0.001, 0), Vector3(0, 0, 0.001)), Vector3(0, -4, 0))

## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borra a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, c: Array, donde: Callable) -> Kit.Animado:
	var a := Kit.animado(padre, pos, dur)
	if a.is_inside_tree() and padre is CharacterBody3D == false:
		a.global_position = pos
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre, c)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-7, -2, -7), Vector3(14, 10, 14))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


# ------------------------------------------------------------------ el fuego de los filos

## El nodo que sigue las dos hojas. Uno por personaje; se arma la primera vez que pega.
static func filos(v: Node3D) -> Node3D:
	var f := v.get_node_or_null("Filos") as Filos
	if f == null and v.is_inside_tree() and v._d.has("hachas"):
		f = Filos.new()
		f.name = "Filos"
		f.v = v
		v.add_child(f)
	return f


class Filos extends Node3D:
	var v: Node3D
	var _cinta := {}                     # mano -> [fuego, hilo claro del canto]
	var _antes := {}                     # mano -> dónde estaba la hoja en el cuadro anterior
	var _ancla := {}                     # mano -> el nodo del que saltan las ascuas
	var _t := 0.0

	func _init() -> void:
		process_priority = 110             # después de que se movieron los huesos, y antes de que se dibujen las cintas

	func _exit_tree() -> void:
		for l in _cinta.keys():
			_suelta(l)

	func _process(dt: float) -> void:
		if not is_instance_valid(v) or v._d == null or not v.con_arma:
			return
		var va := {}
		if int(v._que) == int(v.GOLPE) and int(v._calidad) < 3 and float(v._tam) > 0.045 and v._se_ve:
			for q: Array in FILOS.get(v._clip, []):
				if float(v._t) >= float(q[1]) and float(v._t0) <= float(q[2]):
					va[q[0]] = float(q[3])
		for l: String in ["I", "D"]:
			var h: Dictionary = v._d["hachas"][l]
			var tr: Transform3D = v.lugar(str(h["hueso"]))
			if va.has(l):
				_pasa(l, h, tr, float(va[l]), dt)
			elif _cinta.has(l):
				_suelta(l)
			_antes[l] = tr

	func _pasa(l: String, h: Dictionary, tr: Transform3D, k: float, dt: float) -> void:
		var mundo: Node = v._quien.get_parent() if v._quien != null and is_instance_valid(v._quien) and v._quien.get_parent() != null else v.get_parent()
		var a0: Transform3D = _antes.get(l, tr)
		if a0.origin.distance_to(tr.origin) > 3.5:
			a0 = tr
		if not _cinta.has(l):
			var c: Array = ARDE.get(str(v.equipo.get("arma", "superior")), ARDE["superior"])
			var fu := Luz.cinta(mundo, true, 0.30, 0.0, Color(1, 1, 1, 0.96))
			var m := fu.material_override as ShaderMaterial
			m.set_shader_parameter("claro", c[0])
			m.set_shader_parameter("medio", c[1])
			m.set_shader_parameter("oscuro", c[2])
			m.set_shader_parameter("escala", 1.15)
			var hilo: Luz.Cinta = null
			if int(v._calidad) < 2:
				hilo = Luz.cinta(mundo, false, 0.11, 0.0, Color(c[0], 0.95))
				var q := Node3D.new()
				q.top_level = true
				add_child(q)
				q.global_position = tr * v._v(h["medio"])
				_ancla[l] = q
				Luz.soltar(q, q.global_position, {"tex": "chispa", "tapa": 0.25, "n": 22, "vida": 0.55, "dura": 0.14, "color": c[3], "tam": [0.05, 0.13], "forma": "esfera", "r": 0.16 * float(v.porte), "dir": Vector3.UP, "abre": 70.0, "vel": [0.6, 2.2], "grav": Vector3(0, 0.6, 0), "freno": 1.2})
			_cinta[l] = [fu, hilo]
		var abajo: Vector3 = v._v(h["abajo"])
		var arriba: Vector3 = v._v(h["arriba"])
		arriba = abajo + (arriba - abajo) * (1.0 + 0.55 * k)              # las lenguas se salen del canto
		var giro := acos(clampf(a0.basis.orthonormalized().get_rotation_quaternion().dot(tr.basis.orthonormalized().get_rotation_quaternion()) * 1.0, -1.0, 1.0)) * 2.0
		var n := clampi(int(ceil(maxf(minf(giro, TAU - giro) / 0.17, a0.origin.distance_to(tr.origin) / 0.10))), 1, 12)
		for i in range(1, n + 1):
			var f := float(i) / n
			var x := a0.interpolate_with(tr, f)
			var hace := dt * (1.0 - f)
			(_cinta[l][0] as Luz.Cinta).agregar(x * abajo, x * arriba, hace)
			if _cinta[l][1] != null:
				(_cinta[l][1] as Luz.Cinta).agregar(x * abajo.lerp(arriba, 0.45), x * abajo.lerp(arriba, 0.70), hace)
		if _ancla.has(l) and is_instance_valid(_ancla[l]):
			(_ancla[l] as Node3D).global_position = tr * v._v(h["medio"])

	func _suelta(l: String) -> void:
		for c in _cinta[l]:
			if c != null and is_instance_valid(c):
				c.sigue = false
		_cinta.erase(l)
		if _ancla.has(l) and is_instance_valid(_ancla[l]):
			var q: Node3D = _ancla[l]
			q.create_tween().tween_callback(q.queue_free).set_delay(1.0)
		_ancla.erase(l)


# ------------------------------------------------------------------ ayudas

static func _calidad(q: Node3D) -> int:
	return Leon._calidad(q)


static func _porte(q: Node3D) -> float:
	return Leon._porte(q)


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	Leon._tras(ctx, t, f)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Vector3(p.x, ctx["lanzador"]._suelo(p, p.y), p.z)


static func _frente(q: Node3D) -> Vector3:
	return Leon._frente(q)


static func colores(q: Node3D) -> Array:
	var r := str(q.vivo.equipo.get("arma", "superior")) if _es_el(q) else "superior"
	return ARDE.get(r, ARDE["superior"])


## El medio del filo de esa mano ("I" la derecha, "D" la izquierda), en el mundo.
static func filo(v: Node3D, l: String) -> Vector3:
	var h: Dictionary = v._d["hachas"][l]
	return v.lugar(str(h["hueso"])) * v._v(h["medio"])


static func _pecho(o: Node3D, alto := 0.55) -> Vector3:
	return Leon._pecho_de(o, alto)


## A quién le pega: el cuerpo del que tiene adelante o, si no hay nadie, donde queda el filo.
static func _donde(ctx: Dictionary, alto := 0.55, lejos := 1.25) -> Vector3:
	var o = ctx.get("principal")
	var q: Node3D = ctx["quien"]
	if o != null and is_instance_valid(o) and (o as Node3D).global_position.distance_to(q.global_position) < float(ctx["mec"].get("alcance", 3.0)) + 1.6:
		return _pecho(o, alto)
	return q.global_position + (ctx["dir"] as Vector3) * lejos * _porte(q) + Vector3.UP * 0.75 * _porte(q)


## Fierro contra fierro: el fogonazo y el chorro de chispas. k: cuánto.
static func fierro(e: Node, p: Vector3, k: float, c: Array, hacia := Vector3.ZERO, calidad := 1) -> void:
	Luz.destello(e, p, 1.05 * k, 0.15, Color(c[0], 1.0))
	Leon.chispas(e, p, int((16 if calidad < 2 else 8) * k), 6.5 + 2.0 * k, c[3], hacia, 62.0, 0.085)
	if calidad < 2:
		Luz.soltar(e, p, {"tex": "llama", "n": int(7 * k), "vida": 0.34, "color": _rampa(c), "tam": [0.35 * k, 0.75 * k], "curva": "baja", "forma": "esfera", "r": 0.12, "afuera": true, "alza": 0.5, "vel": [0.8, 2.6 * k], "freno": 3.0})


static func _rampa(c: Array) -> Array:
	return [[0.0, Color(c[0], 0.0)], [0.10, Color(c[0], 0.90)], [0.38, Color(c[1], 0.82)], [0.72, Color(c[2], 0.55)], [1.0, Color((c[2] as Color).darkened(0.6), 0.0)]]


## Una cinta de fuego del color de sus hachas. viva: 0 = pareja, 1 = puras lenguas sueltas.
static func fuego(e: Node, dura: float, grosor: float, c: Array, viva := 0.0, alfa := 0.95) -> Luz.Cinta:
	var x := Luz.cinta(e, true, dura, grosor, Color(1, 1, 1, alfa))
	var m := x.material_override as ShaderMaterial
	m.set_shader_parameter("claro", c[0])
	m.set_shader_parameter("medio", c[1])
	m.set_shader_parameter("oscuro", c[2])
	m.set_shader_parameter("viva", viva)
	return x


## Un muro de llamas en redondo que brota del piso y se deshilacha para arriba. Dos o tres, una dentro de otra, son un chorro de fuego.
static func corona(e: Node, p: Vector3, r: float, alto: float, dur: float, c: Array, viva := 0.60, sube := 2.2, abre := 1.25) -> void:
	var x := fuego(e, dur * 1.15, 0.0, c, viva)
	x.empuje = Vector3.UP * sube
	var g0 := randf() * TAU
	var n := 28
	for i in n + 1:
		var g := g0 + TAU * i / n
		var d := Vector3(sin(g), 0, cos(g))
		var pico := 0.55 + 0.45 * absf(sin(g * 4.0 + g0)) + 0.18 * sin(g * 9.0)      # nunca un borde parejo: son lenguas
		x.agregar(p + d * r - Vector3.UP * 0.05, p + d * r * lerpf(1.0, abre, pico) + Vector3.UP * alto * pico, dur * (0.15 + 0.10 * sin(g * 5.0)))
	x.sigue = false


## Una llamarada que sale para arriba.
static func llamarada(e: Node, p: Vector3, r: float, n: int, sube: float, c: Array, dura := 0.0, vida := 0.62) -> void:
	Luz.soltar(e, p, {"tex": "llama", "n": n, "vida": vida, "dura": dura, "color": _rampa(c), "tam": [0.55 * r + 0.20, 1.05 * r + 0.35], "curva": "baja", "forma": "anillo", "r": r, "hueco": 0.25, "dir": Vector3.UP, "abre": 16.0, "vel": [sube * 0.5, sube], "freno": 1.4, "gira": 90.0})


## Ascuas que suben flotando.
static func ascuas(e: Node, p: Vector3, r: float, n: int, c: Array, dura := 0.0, sube := 1.5, vida := 1.3) -> void:
	Luz.soltar(e, p, {"tex": "chispa", "tapa": 0.25, "n": n, "vida": vida, "dura": dura, "color": c[3], "tam": [0.05, 0.13], "forma": "esfera", "r": r, "dir": Vector3.UP, "abre": 34.0, "vel": [sube * 0.4, sube], "grav": Vector3(0, 0.5, 0), "gira": 160.0})


static func hollin(e: Node, p: Vector3, r: float, n := 14, sube := 0.35, tam := 0.65) -> void:
	Luz.soltar(e, p + Vector3.UP * (0.10 + 0.42 * tam), {"tex": "humo", "tapa": 1.0, "n": n, "vida": 0.95, "color": HOLLIN, "tam": [tam * 0.5, tam * 0.9], "curva": "crece", "forma": "anillo", "r": r * 0.35, "afuera": true, "alza": sube, "vel": [r * 1.2, r * 2.1], "freno": r * 2.2, "gira": 40.0})


## Lo que salta: escoria negra con el corazón al rojo. Rebota una vez y se achica.
static func escorias(e: Node, centro: Vector3, n: int, fuerza: float, tam: float, c: Array, dur := 1.15) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0)
		v.append([d * 0.25, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.7, 1.25), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 13.0), tam * randf_range(0.45, 1.0)])
	muchas(e, centro, "Escoria%d" % (randi() % 3), n, dur, c, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var cae := 2.0 * v0.y / 15.0
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.4)
		p.y = v0.y * t - 7.5 * t * t if t < cae else maxf(0.0, v0.y * 0.30 * (t - cae) - 7.5 * (t - cae) * (t - cae))
		var x: float = float(q[4]) * (1.0 - smoothstep(0.72, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * Basis.from_scale(Vector3.ONE * maxf(0.001, x)), p + Vector3.UP * x * 0.35))


## El piso que revienta: lajas al rojo que se levantan en una ola que se abre, se quedan paradas un momento y se hunden. lugares: [posición, hacia dónde se acuesta, tamaño, atraso].
static func lajas(e: Node, centro: Vector3, lugares: Array, c: Array, dur := 1.15) -> void:
	for k in 3:
		var L := []
		for i in lugares.size():
			if i % 3 == k:
				L.append(lugares[i] + [randf_range(0.0, TAU), randf_range(0.45, 0.95)])
		if L.is_empty():
			continue
		muchas(e, centro, "Laja%d" % k, L.size(), dur, c, func(i: int, t: float) -> Transform3D:
			var q: Array = L[i]
			var s := t - float(q[3])
			if s <= 0.0:
				return NADA
			var x := float(q[2])
			var sale := clampf(s / 0.075, 0.0, 1.0)
			var y := lerpf(-0.60 * x, 0.16 * x, 1.0 - pow(1.0 - sale, 2.0)) + 0.20 * x * sin(minf(PI, s * 15.0)) - 0.85 * x * smoothstep(dur - 0.42, dur, t)
			var d: Vector3 = q[1]
			var eje := Vector3.UP.cross(d).normalized() if d.length() > 0.01 else Vector3.RIGHT
			return Transform3D(Basis(eje, -float(q[5]) * sale) * Basis(Vector3.UP, float(q[4])) * Basis.from_scale(Vector3.ONE * x), (q[0] as Vector3) + Vector3.UP * y))


## Una vuelta de lajas alrededor. vel: a qué velocidad corre la ola (0 = todas juntas).
static func vuelta(r: float, n: int, tam: float, vel := 11.0, corre := 0.0, atraso := 0.0) -> Array:
	var L := []
	for i in n:
		var a := TAU * (i + corre) / n + randf_range(-0.12, 0.12)
		var x := Vector3(sin(a), 0, cos(a))
		var r1 := r * randf_range(0.90, 1.08)
		L.append([x * r1, x, tam * randf_range(0.75, 1.20), atraso + (r1 / vel if vel > 0.0 else 0.0)])
	return L


## Algo pesado que llega al suelo. r: hasta dónde se rompe.
static func piso(e: Node, p: Vector3, r: float, k: float, c: Array, calidad: int, dur := 1.2) -> void:
	Luz.onda(e, p + Vector3.UP * 0.06, 0.3, r * 1.25, 0.42, Color(c[1], 0.95))
	Leon.grietas(e, p, r * 0.95, 7 if calidad < 2 else 4, c[0], dur + 0.4)
	if calidad < 3:
		lajas(e, p, vuelta(r * 0.42, 5, 0.62 * k, 11.0, 0.3) + (vuelta(r * 0.80, 9 if calidad < 2 else 6, 0.82 * k, 11.0) if r > 1.3 else []), c, dur)
		escorias(e, p, int((9 if calidad < 2 else 5) * k), 5.2 * k, 0.20 * k, c)
	hollin(e, p, r, 14 if calidad < 2 else 7, 0.35, 0.55 + 0.25 * k)
	Leon.chispas(e, p + Vector3.UP * 0.15, int((22 if calidad < 2 else 10) * k), 7.5 * k, c[3])
	if calidad < 2:
		llamarada(e, p + Vector3.UP * 0.10, r * 0.38, int(12 * k), 2.6 * k, c)
		Luz.relampago(e, p + Vector3.UP * 0.6, c[4], 2.4 * k, 4.5 * k, 0.30)


## La herradura de su pata, marcada al rojo en el piso: se queda un rato y se hunde.
static func herradura(e: Node, p: Vector3, d: Vector3, tam: float, dur: float, c: Array) -> void:
	var g := atan2(d.x, d.z)
	muchas(e, p, "Herradura", 1, dur, c, func(_i: int, t: float) -> Transform3D:
		var u := clampf(t / 0.07, 0.0, 1.0)
		return Transform3D(Basis(Vector3.UP, g) * Basis.from_scale(Vector3(tam, tam * 0.8, tam) * lerpf(1.35, 1.0, u)), Vector3(0, 0.02 - 0.11 * tam * smoothstep(dur * 0.62, dur, t), 0)))


## Mientras dura, cada paso deja su herradura encendida.
static func pisadas(q: Node3D, e: Node, dur: float, c: Array, tam := 0.24, pesa := false) -> void:
	const CAPA := 14
	const VIDA := 1.7
	var L := []
	for i in CAPA:
		L.append([Vector3.ZERO, 0.0, -9.0])
	var va := [q.global_position, 0, 0.0]
	var ultimo := {"p": q.global_position}
	muchas(e, Vector3.ZERO, "Herradura", CAPA, dur + VIDA, c, func(i: int, t: float) -> Transform3D:
		if i == 0:
			va[2] = t
			if is_instance_valid(q) and t < dur and q.is_inside_tree():
				var x: Vector3 = q.global_position
				var m := x - (ultimo["p"] as Vector3)
				var alto := absf(m.y)
				m.y = 0.0
				if m.length() > 0.62 and m.length() < 3.0 and alto < 0.30:
					var d := m.normalized()
					var lado := Vector3(d.z, 0, -d.x) * (0.20 if int(va[1]) % 2 == 0 else -0.20) * Leon._porte(q)
					L[int(va[1]) % CAPA] = [x - d * 0.12 + lado, atan2(d.x, d.z), t]
					va[1] = int(va[1]) + 1
					ultimo["p"] = x
					if pesa:
						Leon.polvo(e, x + lado, 0.55, 5, 0.3, 0.32)
						Leon.chispas(e, x + lado + Vector3.UP * 0.05, 4, 3.0)
				elif m.length() >= 3.0:
					ultimo["p"] = x
		var h: Array = L[i]
		var s := t - float(h[2])
		if s < 0.0 or s > VIDA or float(h[2]) < 0.0:
			return NADA
		return Transform3D(Basis(Vector3.UP, float(h[1])) * Basis.from_scale(Vector3.ONE * tam), (h[0] as Vector3) + Vector3.UP * (0.035 - 0.05 * smoothstep(VIDA * 0.55, VIDA, s))))


## La cámara de quien juega se sacude un poco (solo la suya).
static func sacude(q: Node3D, k: float, dur := 0.25) -> void:
	if q.get("camara") != null and is_instance_valid(q.camara) and q.camara.has_method("sacudir"):
		q.camara.sacudir(k, dur)


# ------------------------------------------------------------------ los golpes de siempre

## Ataque normal (personaje_vivo.gd, _pegar): el fuego de los filos lo pone Filos; acá, lo que salta cuando llegan.
static func basico(v: Node3D, q: Node3D, clip: String, ritmo: float) -> void:
	if int(v._calidad) >= 3 or not v.is_inside_tree() or q == null or not is_instance_valid(q) or q.get_parent() == null or not v._d.has("hachas"):
		return
	filos(v)
	var e: Node = q.get_parent()
	var c := colores(q)
	var cual := int(v.golpes)
	for i in 2:
		var tiempo := v.get_tree().create_timer(float(PEGA[i]) / maxf(0.1, ritmo))
		tiempo.timeout.connect(func() -> void:
			if not is_instance_valid(v) or not is_instance_valid(q) or not is_instance_valid(e) or v._clip != clip or int(v.golpes) != cual:
				return
			var p := filo(v, "I" if clip != "Ataque1" or i == 0 else "D")
			if clip != "Ataque1":
				p = p.lerp(filo(v, "D"), 0.5)
			var o = v.enemigo_cerca if is_instance_valid(v.enemigo_cerca) else null
			var cerca: bool = o != null and (o as Node3D).global_position.distance_to(q.global_position) < 3.2
			if cerca:
				p = p.lerp(_pecho(o), 0.45)
				fierro(e, p, 0.85 if i == 0 else 1.05, c, Vector3.ZERO, int(v._calidad))
			if clip == "Ataque3" and i == 1:                     # el tercero remata contra el piso
				var s := q.global_position + _frente(q) * 1.15 * float(v.porte)
				Luz.onda(e, s + Vector3.UP * 0.06, 0.2, 1.35, 0.32, Color(c[1], 0.8))
				Leon.polvo(e, s, 0.9, 8, 0.35, 0.42)
				Leon.chispas(e, s + Vector3.UP * 0.12, 10, 5.0, c[3]))


# ------------------------------------------------------------------ Hachas

## Dos golpes del mismo martillo, cada vez más adentro: tac… ¡TAC!
func doble_hachazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	fierro(e, _donde(ctx, 0.62), 1.1, c, Vector3.ZERO, _calidad(q))
	Son.ef("rw_fierro1", q.global_position + Vector3.UP, -2.0)
	_tras(ctx, 0.20, func() -> void:
		var p := _donde(ctx, 0.50)
		fierro(e, p, 1.7, c, Vector3.ZERO, _calidad(q))
		Luz.aro(e, p, ctx["dir"], 0.25, 1.9, 0.30, Color(c[1], 1.0))
		var s := _suelo(ctx, Vector3(p.x, q.global_position.y, p.z))
		Leon.grietas(e, s, 1.0, 4, c[0], 1.0)
		escorias(e, s, 6, 4.2, 0.15, c)
		hollin(e, s, 0.8, 8, 0.4, 0.5)
		Son.ef("rw_fierro2", p, 0.0)
		sacude(q, 0.05, 0.18))


## Gira con las dos abiertas: el fuego de los filos se cierra en un remolino hasta donde alcanza.
func torbellino_de_hachas(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var r := float(ctx["mec"].get("radio", 2.3))
	var cal := _calidad(q)
	var dur := 0.62
	# dos lenguas bajas que corren por el borde del alcance, del mismo lado que giran las hachas
	var L := []
	for k in (3 if cal < 2 else 2):
		L.append(fuego(e, 0.26, 0.0, c, 0.15, 0.92))
	var antes := [0.0]
	var a := Kit.animado(e, q.global_position, dur)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q):
			return
		n.global_position = q.global_position
		var t := f * dur
		var pasos := maxi(1, int(ceil((t - float(antes[0])) / 0.010)))
		for i in range(1, pasos + 1):
			var s: float = lerpf(float(antes[0]), t, float(i) / pasos)
			for k in L.size():
				var g := TAU * (s * 4.6 + float(k) / L.size())
				var d := Vector3(sin(g), 0, cos(g))
				var ra := r * lerpf(0.55, 1.0, smoothstep(0.0, 0.18, s)) * (1.0 - 0.10 * k)
				var y := 0.10 + 0.34 * k
				if is_instance_valid(L[k]):
					(L[k] as Luz.Cinta).agregar(q.global_position + d * ra * 0.86 + Vector3.UP * y, q.global_position + d * ra * 1.02 + Vector3.UP * (y + 0.62 + 0.12 * k), t - s)
		antes[0] = t
	a.al_final = func(_n: Node3D) -> void:
		for x in L:
			if is_instance_valid(x):
				x.sigue = false
	ascuas(e, q.global_position + Vector3.UP * 0.5, r * 0.7, 26 if cal < 2 else 10, c, dur, 2.6, 0.9)
	Son.ef("rw_torbellino", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	for i in 3:
		_tras(ctx, 0.25 * i, func() -> void:
			Luz.onda(e, q.global_position + Vector3.UP * 0.07, r * 0.4, r * 1.08, 0.30, Color(c[1], 0.75))
			Leon.polvo(e, q.global_position, r * 0.7, 10, 0.3, 0.5)
			Leon.chispas(e, q.global_position + Vector3.UP * 0.9 * _porte(q), 14 if cal < 2 else 7, 8.0, c[3]))
	_tras(ctx, 0.612, func() -> void:                            # frena clavando un hacha
		var p := _suelo(ctx, q.global_position + _frente(q) * 0.95 * _porte(q))
		Leon.grietas(e, p, 1.1, 5, c[0], 1.1)
		escorias(e, p, 7, 4.4, 0.16, c)
		fierro(e, p + Vector3.UP * 0.15, 1.2, c, Vector3.UP, cal)
		sacude(q, 0.05, 0.18))


## Como segar: una media luna de fuego baja que sale barriendo hasta donde llega el golpe.
func hachazo_de_lado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var c := colores(q)
	var alcance := float(ctx["mec"].get("alcance", 3.0))
	var abre := deg_to_rad(float(ctx["mec"].get("angulo", 120)))
	var cal := _calidad(q)
	var s := q.global_position
	Leon.arco(e, s + Vector3.UP * 0.42, d, 1.1, alcance, abre, 0.36, c[4], 0.0, 0.34, false, 1.0, false, 0.20)
	# la ola: una cinta de fuego por todo el frente, que avanza
	for k in (2 if cal < 2 else 1):
		var x := fuego(e, 0.46 - 0.10 * k, 0.0, c, 0.45)
		x.empuje = d * 2.0 + Vector3.UP * 0.9
		for i in 25:
			var u := i / 24.0
			var h := d.rotated(Vector3.UP, lerpf(0.5, -0.5, u) * abre)
			var alto := (0.52 - 0.14 * k) * sin(PI * clampf(u * 0.90 + 0.05, 0.0, 1.0)) + 0.10 * sin(u * 23.0 + 2.0 * k) + 0.12
			x.agregar(s + h * alcance * (0.76 - 0.20 * k) - Vector3.UP * 0.04, s + h * alcance * (0.86 - 0.20 * k) + Vector3.UP * alto, 0.12 * (1.0 - u))
		x.sigue = false
	var L := []
	for i in (7 if cal < 2 else 4):                              # y el piso cede por donde pasó
		var h := d.rotated(Vector3.UP, (float(i) / (6 if cal < 2 else 3) - 0.5) * abre * 0.92)
		L.append([h * alcance * randf_range(0.66, 0.90), h, randf_range(0.46, 0.70), 0.03 + 0.012 * i])
	lajas(e, _suelo(ctx, s), L, c, 0.95)
	Luz.soltar(e, s + d * alcance * 0.62 + Vector3.UP * 0.25, {"tex": "trazo", "larga": 5.0, "tapa": 0.3, "n": 24 if cal < 2 else 10, "vida": 0.45, "color": c[3], "tam": [0.05, 0.11], "forma": "caja", "caja": Vector3(1.1, 0.1, 1.1), "dir": d + Vector3.UP * 0.25, "abre": 48.0, "vel": [4.0, 9.0], "grav": Vector3(0, -6.0, 0)})
	hollin(e, s + d * alcance * 0.55, 1.4, 10 if cal < 2 else 5, 0.4, 0.55)
	if cal < 2:                                                  # y queda ardiendo un rato por donde pasó
		for i in 5:
			llamarada(e, s + d.rotated(Vector3.UP, (i / 4.0 - 0.5) * abre * 0.85) * alcance * 0.74, 0.16, 5, 1.5, c, 0.22, 0.48)
	Son.ef("rw_siega", s + Vector3.UP, 0.0, 1.0, 0.03)


## Lanza un hacha: gira, prende todo a su paso, revienta donde pega y vuelve sola a la mano.
func hacha_voladora(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var v: Node3D = q.vivo
	var c := colores(q)
	var cal := _calidad(q)
	var k0 := _porte(q)
	var h: Dictionary = v._d["hachas"]["I"]
	var sale: Vector3 = v.lugar("ManoI").origin
	var ida := maxf(0.14, float(ctx["t_impacto"]))
	var total := maxf(0.73, ida + 0.26)                          # en la animación la ataja a los 0,93
	var o = ctx.get("principal")
	var lejos: Vector3 = _pecho(o, 0.5) if o != null and is_instance_valid(o) else Vector3((ctx["punto"] as Vector3).x, sale.y - 0.15, (ctx["punto"] as Vector3).z)
	v.esconder("Mandoble", total)
	var a := Kit.animado(e, sale, total)
	var eje := Node3D.new()
	a.add_child(eje)
	var suya: Node3D = v.suelta(["Mandoble"])
	suya.scale = Vector3.ONE * k0
	suya.position = -v._v(h["medio"]) * k0 * 0.62                # gira sobre la cabeza del hacha, no sobre el cabo
	eje.add_child(suya)
	eje.basis = Basis(Vector3.UP, atan2(d.x, d.z))
	var base := eje.basis
	var fu := fuego(e, 0.34, 0.0, c, 0.0, 0.96)
	if cal < 2:
		Luz.soltar(a, sale, {"tex": "llama", "n": 26, "vida": 0.34, "dura": total, "color": _rampa(c), "tam": [0.30, 0.62], "curva": "baja", "forma": "esfera", "r": 0.20, "vel": [0.1, 0.6]})
		Luz.soltar(a, sale, {"tex": "chispa", "tapa": 0.25, "n": 24, "vida": 0.7, "dura": total, "color": c[3], "tam": [0.05, 0.12], "forma": "esfera", "r": 0.25, "vel": [0.4, 1.6], "grav": Vector3(0, -1.5, 0)})
	var lado := Vector3(d.z, 0, -d.x)
	var t := [0.0, 0.0]
	var en := func(s: float) -> Vector3:
		if s < ida:
			var u := s / ida
			return sale.lerp(lejos, u) + lado * 0.45 * sin(PI * u) + Vector3.UP * 0.18 * sin(PI * u)
		var u2 := clampf((s - ida) / (total - ida), 0.0, 1.0)
		var mano: Vector3 = v.lugar("ManoI").origin if is_instance_valid(v) and v.is_inside_tree() else sale
		return lejos.lerp(mano, u2) - lado * 0.70 * sin(PI * u2) + Vector3.UP * 0.30 * sin(PI * u2)
	a.paso = func(n: Node3D, _f: float, dt: float) -> void:
		var s0 := float(t[0])
		t[0] = minf(total, s0 + dt)
		var pasos := maxi(1, int(ceil(dt / 0.007)))
		for i in range(1, pasos + 1):
			var s: float = lerpf(s0, float(t[0]), float(i) / pasos)
			var p: Vector3 = en.call(s)
			var b := base * Basis(Vector3.RIGHT, s * 34.0)
			var x := Transform3D(b, p) * Transform3D(Basis.from_scale(Vector3.ONE * k0), -v._v(h["medio"]) * k0 * 0.62)
			if is_instance_valid(fu):
				fu.agregar(x * v._v(h["abajo"]), x * (v._v(h["abajo"]).lerp(v._v(h["arriba"]), 1.35)), float(t[0]) - s)
		n.global_position = en.call(float(t[0]))
		eje.basis = base * Basis(Vector3.RIGHT, float(t[0]) * 34.0)
	a.paso.call(a, 0.0, 0.0)
	a.al_final = func(_n: Node3D) -> void:
		if is_instance_valid(fu):
			fu.sigue = false
		if is_instance_valid(q) and is_instance_valid(v) and v.is_inside_tree():
			fierro(e, v.lugar("ManoI").origin, 0.8, c, Vector3.UP, cal)          # clac: a la mano
			Son.ef("rw_ataja", q.global_position + Vector3.UP, -1.0)
	fierro(e, sale + d * 0.3, 0.8, c, d, cal)
	Son.ef("rw_vuela", sale, 0.0, 1.0, 0.0)
	_tras(ctx, ida, func() -> void:
		fierro(e, lejos, 2.0, c, Vector3.ZERO, cal)
		Luz.aro(e, lejos, d, 0.3, 2.3, 0.34, Color(c[1], 1.0))
		var s := _suelo(ctx, Vector3(lejos.x, lejos.y, lejos.z))
		if lejos.y - s.y < 2.2:
			piso(e, s, float(ctx["mec"].get("radio", 1.2)), 0.80, c, cal, 1.0)
		Son.ef("rw_fierro2", lejos, 0.0))


## Las dos arriba. Los filos pasan de rojo a blanco... y baja.
func ejecutar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var v: Node3D = q.vivo
	var espera := float(ctx["t_impacto"])
	if cal < 2:                                                  # el aire se junta en los filos
		for l in ["I", "D"]:
			var p := filo(v, l)
			Luz.destello(e, p, 1.5, espera + 0.05, Color(c[0], 0.9))
			ascuas(e, p, 0.35, 10, c, espera, 1.2, 0.5)
	Son.ef("rw_calienta", q.global_position + Vector3.UP * 2.0, -2.0, 1.0, 0.0)
	_tras(ctx, espera, func() -> void:
		var o = ctx.get("principal")
		var p := _donde(ctx, 0.45, 1.35)
		var s := _suelo(ctx, Vector3(p.x, q.global_position.y, p.z))
		var poca: bool = o != null and is_instance_valid(o) and o.get("vida") != null and o.get("vida_max") != null and not (o.vida_max is Callable) and float(o.vida) < 0.30 * float(o.vida_max)
		Leon.arco(e, q.global_position + Vector3.UP * _porte(q), ctx["dir"], 1.6 * _porte(q), 1.9 * _porte(q), 2.5, 0.32, c[4], 0.0, 0.50, false, 1.0, true)
		fierro(e, p, 2.3, c, Vector3.UP, cal)
		piso(e, s, 2.0 if not poca else 2.8, 1.25 if not poca else 1.6, c, cal, 1.5)
		var k := 1.0 if not poca else 1.55                       # el piso se abre y sale el fuego de abajo
		corona(e, s, 0.26 * k, 3.1 * k, 0.56, c, 0.40, 3.2, 1.9)
		corona(e, s, 0.62 * k, 1.9 * k, 0.64, c, 0.55, 2.6, 1.45)
		if cal < 2:
			corona(e, s, 1.15 * k, 0.95 * k, 0.58, c, 0.70, 1.8, 1.25)
			llamarada(e, s + Vector3.UP * 0.3, 0.45 * k, int(20 * k), 6.0 * k, c, 0.16, 0.70)
			ascuas(e, s + Vector3.UP * 0.6, 0.6 * k, int(30 * k), c, 0.20, 5.0 * k, 1.2)
		Son.ef("rw_ejecuta", p, 1.0, 1.0, 0.0)
		sacude(q, 0.16, 0.38))


# ------------------------------------------------------------------ Furia

## Se encoge sobre el fuelle, aspira... y ruge. Ahí se le encienden todas las brasas, y arden mientras dura.
func rabia(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var dur := float(ctx["mec"].get("duracion", 8.0))
	if cal < 2:                                                  # aspira: las ascuas van hacia él
		_aspira(q, e, c, 0.46)
	Son.ef("rw_aspira", q.global_position + Vector3.UP, -2.0, 1.0, 0.0)
	_tras(ctx, 0.50, func() -> void:
		q.vivo.furia(dur - 0.5)
		q.vivo.encender(dur - 0.5, 0.55)
		var s := q.global_position
		piso(e, s, 1.9, 0.95, c, cal, 1.25)
		llamarada(e, s + Vector3.UP * 0.2, 0.75, 22 if cal < 2 else 9, 4.6, c, 0.18, 0.75)
		corona(e, s, 0.95 * _porte(q), 1.5 * _porte(q), 0.62, c, 0.70, 2.4, 1.35)
		Luz.onda(e, s + Vector3.UP * 0.08, 0.4, 3.6, 0.55, Color(c[1], 0.9))
		ascuas(e, s + Vector3.UP * 1.2, 0.7, 34 if cal < 2 else 12, c, 0.5, 3.4, 1.4)
		sacude(q, 0.10, 0.45))
	_arde_encima(q, dur, c, cal)


## Mientras dura, le salen ascuas del lomo.
static func _arde_encima(q: Node3D, dur: float, c: Array, cal: int) -> void:
	if cal >= 2:
		return
	var k := _porte(q)
	Luz.soltar(q, q.global_position + Vector3.UP * 1.25 * k, {"tex": "chispa", "tapa": 0.25, "n": 16, "vida": 1.1, "dura": dur, "color": c[3], "tam": [0.04, 0.11], "forma": "esfera", "r": 0.42 * k, "dir": Vector3.UP, "abre": 30.0, "vel": [0.6, 1.9], "grav": Vector3(0, 0.6, 0), "gira": 160.0})


## Lo que junta antes de soltarlo: chispas que vuelan hacia su pecho.
static func _aspira(q: Node3D, e: Node, c: Array, dur: float) -> void:
	var L := []
	for i in 12:
		var g := TAU * i / 12.0 + randf() * 0.4
		var x := Luz.cinta(e, false, 0.12, 0.035, Color(c[1], 0.85))
		L.append([x, Vector3(sin(g), randf_range(-0.35, 0.75), cos(g)) * randf_range(1.5, 2.3), randf_range(0.0, 0.35)])
	var a := Kit.animado(e, q.global_position, dur)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q):
			return
		var pe := q.global_position + Vector3.UP * 1.05 * _porte(q) + _frente(q) * 0.35
		for h in L:
			var u := clampf((f - float(h[2])) / (1.0 - float(h[2])), 0.0, 1.0)
			if u > 0.0 and is_instance_valid(h[0]):
				(h[0] as Luz.Cinta).agregar(pe + (h[1] as Vector3).rotated(Vector3.UP, 1.6 * u) * (1.0 - u * u))
	a.al_final = func(_n: Node3D) -> void:
		for h in L:
			if is_instance_valid(h[0]):
				h[0].sigue = false


## Se hunde, sube y cae con las dos al rojo. El piso ya lo sabe.
func salto_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var t := maxf(0.30, float(ctx["t_impacto"]))
	Leon.polvo(e, q.global_position, 0.9, 8, 0.4, 0.5)
	var L := []                                                  # el cometa que deja al volar: dos cintas de fuego en los hombros
	if cal < 3:
		for k in 2:
			L.append(fuego(e, 0.34, 0.24 * _porte(q), c, 0.4, 0.92))
	var a := Kit.animado(e, q.global_position, t)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if f < 0.22 or not is_instance_valid(q) or not is_instance_valid(q.vivo):
			return
		for k in L.size():
			if is_instance_valid(L[k]):
				(L[k] as Luz.Cinta).agregar(q.vivo.lugar("BrazoD" if k == 0 else "BrazoI").origin)
	a.al_final = func(_n: Node3D) -> void:
		for x in L:
			if is_instance_valid(x):
				x.sigue = false
	Son.ef("rw_salta", q.global_position + Vector3.UP, -1.0, 1.0, 0.0)
	_tras(ctx, t, func() -> void:
		var s := _suelo(ctx, q.global_position + _frente(q) * 0.85 * _porte(q))
		piso(e, s, 2.3, 1.25, c, cal, 1.45)
		Luz.destello(e, s + Vector3.UP * 0.6, 3.2, 0.20, Color(c[0], 1.0))
		corona(e, s, 0.80, 1.55, 0.55, c, 0.60, 2.0, 1.55)
		if cal < 2:
			corona(e, s, 1.70, 0.80, 0.58, c, 0.75, 1.4, 1.30)
		Luz.onda(e, s + Vector3.UP * 0.08, 0.4, 3.8, 0.50, Color(c[1], 0.95))
		Son.ef("rw_cae_todo", s, 1.0, 1.0, 0.0)
		sacude(q, 0.15, 0.38))


## La cornada: entra con los dos cuernos y levanta.
func cabezazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var c := colores(q)
	var p := _donde(ctx, 0.62, 1.0)
	fierro(e, p, 1.8, c, Vector3.ZERO, _calidad(q))
	for k in 3:
		_tras(ctx, 0.03 * k, func() -> void: Luz.aro(e, p + d * 0.22 * k, d, 0.25, 1.7 - 0.35 * k, 0.30, Color(c[0 if k == 0 else 1], 1.0)))
	Luz.soltar(e, p, {"tex": "destello", "tapa": 0.25, "n": 8, "vida": 0.55, "color": Luz.ORO, "tam": [0.18, 0.36], "forma": "esfera", "r": 0.2, "afuera": true, "alza": 0.6, "vel": [2.0, 4.2], "grav": Vector3(0, -6.0, 0)})
	hollin(e, q.global_position + d * 0.4, 0.8, 8, 0.4, 0.5)
	Son.ef("rw_cornada", p, 0.0)
	sacude(q, 0.07, 0.20)


## Baja la pata como un martinete: la herradura queda marcada al rojo y el piso se levanta hasta donde alcanza.
func pisoton_furioso(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var r := float(ctx["mec"].get("radio", 3.0))
	var v: Node3D = q.vivo
	var s := _suelo(ctx, v.lugar("PieD").origin)
	herradura(e, s, _frente(q), 0.95, 1.9, c)
	piso(e, s, r * 0.62, 1.10, c, cal, 1.3)
	if cal < 3:
		lajas(e, s, vuelta(r * 0.88, 13 if cal < 2 else 8, 0.80, 13.0, 0.5), c, 1.35)
	Luz.onda(e, s + Vector3.UP * 0.08, 0.5, r * 1.12, 0.42, Color(c[1], 1.0))
	Luz.onda(e, s + Vector3.UP * 0.10, 0.3, r * 0.75, 0.55, Color(c[0], 0.8), "anillo")
	Son.ef("rw_martinete", s, 1.0, 1.0, 0.0)
	sacude(q, 0.14, 0.35)


## Golpea un hacha con el martillo de la otra, cada vez más rápido, hasta que las dos quedan blancas. Mientras dura, pisa y deja la herradura encendida.
func frenesi(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var dur := float(ctx["mec"].get("duracion", 10.0))
	for i in FREN.size():
		_tras(ctx, float(FREN[i]), func() -> void:
			if q.vivo._clip == "Frenesi":
				fierro(e, filo(q.vivo, "D").lerp(filo(q.vivo, "I"), 0.4), 0.75 + 0.18 * i, c, Vector3.UP, cal))
	Son.ef("rw_frenesi", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	_tras(ctx, 1.08, func() -> void:
		q.vivo.furia(dur - 1.08)
		q.vivo.encender(dur - 1.08, 0.75)
		Luz.onda(e, q.global_position + Vector3.UP * 0.08, 0.4, 2.8, 0.45, Color(c[1], 0.95))
		llamarada(e, q.global_position + Vector3.UP * 0.2, 0.6, 14 if cal < 2 else 6, 3.6, c)
		ascuas(e, q.global_position + Vector3.UP * 1.3, 0.6, 24 if cal < 2 else 8, c, 0.35, 3.0, 1.2)
		if cal < 3:
			pisadas(q, e, dur - 1.08, c)
		sacude(q, 0.08, 0.30))
	_arde_encima(q, dur, c, cal)


# ------------------------------------------------------------------ Aguante

## Gruñe desde el fuelle: el hollín sale rodando por el piso hasta donde llega, y a los demás se les quitan las ganas.
func grunido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var r := float(ctx["mec"].get("radio", 4.0))
	Son.ef("rw_grune", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	for i in 3:
		_tras(ctx, 0.16 + 0.24 * i, func() -> void:
			var s := q.global_position
			Luz.onda(e, s + Vector3.UP * 0.07, 0.5, r * 1.02, 0.62, Color(c[2], 0.95))
			Luz.soltar(e, s + Vector3.UP * 0.22, {"tex": "humo", "tapa": 1.0, "n": 22 if cal < 2 else 9, "vida": 0.85, "color": HOLLIN, "tam": [0.7, 1.25], "curva": "crece", "forma": "anillo", "r": 0.5, "afuera": true, "alza": 0.05, "vel": [r * 1.0, r * 1.7], "freno": r * 1.4, "gira": 50.0})
			ascuas(e, s + Vector3.UP * 0.2 + _frente(q) * 0.6, 0.8, 8, c, 0.0, 1.2, 0.8))
	for o in ctx["lanzador"].en_circulo(q.global_position, r, q):      # el que lo oyó queda tiznado un rato
		_tras(ctx, 0.35, func() -> void:
			if is_instance_valid(o):
				Luz.soltar(o, _pecho(o, 0.9), {"tex": "humo", "tapa": 1.0, "n": 7, "vida": 1.0, "dura": 1.6, "color": HOLLIN, "tam": [0.25, 0.5], "curva": "crece", "forma": "esfera", "r": 0.3, "dir": Vector3.DOWN, "abre": 30.0, "vel": [0.2, 0.7]}))


## Le echa un carbón al horno, cierra de un palmazo y el fuelle hace el resto.
func segundo_aire(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var k := _porte(q)
	Son.ef("rw_carbon", q.global_position + Vector3.UP, -1.0, 1.0, 0.0)
	var horno := func() -> Vector3: return q.vivo.lugar("Puerta").origin + _frente(q) * 0.06
	_tras(ctx, 0.30, func() -> void:                             # con la puerta abierta se le ve el fuego
		if cal < 2:
			Luz.relampago(e, horno.call() + _frente(q) * 0.4, c[4], 1.6, 2.6, 0.85))
	_tras(ctx, 0.93, func() -> void: fierro(e, horno.call(), 0.8, c, _frente(q) + Vector3.UP, cal))
	_tras(ctx, 1.18, func() -> void: Luz.destello(e, horno.call(), 0.9, 0.15, Color(c[0], 1.0)))
	_tras(ctx, 1.44, func() -> void:
		q.vivo.encender(1.6, 1.0)
		var s := q.global_position
		Luz.onda(e, s + Vector3.UP * 0.08, 0.3, 1.9, 0.50, Color(1.0, 0.80, 0.34, 0.95))
		llamarada(e, s + Vector3.UP * 1.0 * k, 0.35, 12 if cal < 2 else 5, 3.0, c)
		Luz.soltar(e, s + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.2, "n": 22 if cal < 2 else 9, "vida": 1.15, "dura": 0.35, "color": [[0.0, Color(0.86, 1.0, 0.55, 0.0)], [0.2, Color(0.72, 1.0, 0.42, 0.95)], [1.0, Color(0.95, 0.62, 0.12, 0.0)]],
				"tam": [0.10, 0.22], "forma": "anillo", "r": 0.75 * k, "hueco": 0.3, "dir": Vector3.UP, "abre": 8.0, "vel": [1.1, 2.4]}))


## Clang, clang en su yunque, y te apunta: a cada enemigo le queda su huella encendida encima de la cabeza.
func rugido_de_reto(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var r := float(ctx["mec"].get("radio", 4.0))
	var dur := float(ctx["mec"].get("duracion", 3.0))
	Son.ef("rw_reto", q.global_position + Vector3.UP, 1.0, 1.0, 0.0)
	for t in [0.22, 0.43]:
		_tras(ctx, t, func() -> void:
			var p: Vector3 = q.vivo.lugar("HombreraD").origin + Vector3.UP * 0.24 * _porte(q)
			fierro(e, p, 1.2, c, Vector3.UP, cal)
			Luz.aro(e, p, Vector3.UP, 0.3, r * 0.9, 0.42, Color(c[0], 0.9)))
	_tras(ctx, 0.74, func() -> void:
		Luz.onda(e, q.global_position + Vector3.UP * 0.08, 0.5, r * 1.05, 0.50, Color(1.0, 0.16, 0.05, 1.0))
		hollin(e, q.global_position, r * 0.5, 10, 0.2, 0.6)
		for o in ctx["lanzador"].en_circulo(q.global_position, r, q):
			_marcar(o, dur - 0.6, c))


## Su huella al rojo encima de alguien.
static func _marcar(o: Node3D, dur: float, c: Array) -> void:
	var d = o.get("datos")
	var alto: float = float(d["alto"]) if d is Dictionary and d.has("alto") else 1.9
	var a := Kit.animado(o, o.global_position, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = malla("Huella", c)
	mi.material_override = mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var cam := n.get_viewport().get_camera_3d()
		if cam != null and is_instance_valid(o):
			n.global_position = o.global_position + Vector3.UP * (alto + 0.55 + 0.05 * sin(t * 5.0))
			var h := cam.global_position - n.global_position
			mi.rotation.y = atan2(h.x, h.z) - n.global_rotation.y
		var u := clampf(t / 0.10, 0.0, 1.0)
		mi.scale = Vector3.ONE * maxf(0.001, (0.85 + 0.55 * (1.0 - u) + 0.05 * sin(t * 9.0)) * u * (1.0 - smoothstep(dur - 0.22, dur, t)))
	a.paso.call(a, 0.0, 0.0)


## Cruza las hachas y clava los pies: tres planchas se le vienen encima, clanc, clanc, clanc, y se quedan rondándolo mientras dura.
func aguante_de_hierro(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var dur := float(ctx["mec"].get("duracion", 6.0))
	var k := _porte(q)
	hollin(e, q.global_position, 1.0, 10, 0.3, 0.55)
	Leon.grietas(e, q.global_position, 1.0, 4, c[0], 1.2)
	Son.ef("rw_planchas", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	const LLEGA := [0.42, 0.67, 0.89, 0.55, 0.78, 0.99]
	for z in 2:
		muchas(q, q.global_position, "Placa%d" % z, 3, dur, c, func(i: int, t: float) -> Transform3D:
			var j := i * 2 + z
			var ll: float = LLEGA[j]
			var u := clampf((t - ll + 0.24) / 0.24, 0.0, 1.0)
			if u <= 0.0:
				return NADA
			var g := TAU * j / 6.0 + 0.9 * t
			var d := Vector3(sin(g), 0, cos(g))
			var golpe := maxf(0.0, 1.0 - absf(t - ll) / 0.10) if t >= ll else 0.0
			var ra := lerpf(2.6, 0.86, u * u) * k + 0.10 * golpe
			var fin := smoothstep(dur - 0.40, dur, t)
			var y := lerpf(2.1, 0.62 + 0.07 * sin(t * 2.4 + j * 1.7), u) * k - 1.1 * k * fin * fin
			var b := Basis(Vector3.UP, g) * Basis(Vector3.RIGHT, -0.20 + 1.6 * fin) * Basis(Vector3.BACK, (1.0 - u) * 3.0)
			return Transform3D(b * Basis.from_scale(Vector3.ONE * k * 0.76 * (1.0 - 0.9 * smoothstep(dur - 0.12, dur, t))), d * ra + Vector3.UP * y))
	for i in 6:
		_tras(ctx, float(LLEGA[i]), func() -> void:
			var g := TAU * i / 6.0 + 0.9 * float(LLEGA[i])
			fierro(e, q.global_position + Vector3(sin(g), 0, cos(g)) * 0.9 * k + Vector3.UP * 0.66 * k, 0.8, c, Vector3.UP, maxi(cal, 1)))
	if cal < 2:
		_tras(ctx, 1.1, func() -> void:
			Luz.soltar(q, q.global_position + Vector3.UP * 0.25, {"tex": "destello", "tapa": 0.2, "n": 10, "vida": 1.1, "dura": dur - 1.5, "color": [[0.0, Color(0.86, 1.0, 0.55, 0.0)], [0.2, Color(0.72, 1.0, 0.42, 0.85)], [1.0, Color(0.95, 0.62, 0.12, 0.0)]],
					"tam": [0.07, 0.15], "forma": "anillo", "r": 0.7 * k, "hueco": 0.3, "dir": Vector3.UP, "abre": 8.0, "vel": [0.8, 1.7]}))


## Escarba el piso como toro, resopla, y ya no lo frena nadie: mientras dura, cada paso pesa.
func imparable(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var c := colores(q)
	var cal := _calidad(q)
	var dur := float(ctx["mec"].get("duracion", 6.0))
	Son.ef("rw_toro", q.global_position + Vector3.UP, 0.0, 1.0, 0.0)
	for t in [0.20, 0.45]:
		_tras(ctx, t, func() -> void:
			var p := _suelo(ctx, q.vivo.lugar("PieI").origin)
			Leon.chispas(e, p + Vector3.UP * 0.05, 12, 6.0, c[3], -_frente(q) + Vector3.UP * 0.4, 30.0)
			Luz.soltar(e, p, {"tex": "humo", "tapa": 0.9, "n": 7, "vida": 0.7, "color": Leon.TIERRA, "tam": [0.3, 0.6], "curva": "crece", "dir": -_frente(q) + Vector3.UP * 0.35, "abre": 24.0, "vel": [1.6, 3.2], "freno": 3.0}))
	for t in [0.28, 0.53]:
		_tras(ctx, t, func() -> void: _resopla(q, e))
	_tras(ctx, 0.79, func() -> void:
		q.vivo.furia(dur - 0.8)
		q.vivo.encender(dur - 0.8, 0.9)
		piso(e, q.global_position, 2.1, 1.10, c, cal, 1.3)
		Luz.onda(e, q.global_position + Vector3.UP * 0.08, 0.4, 3.4, 0.55, Color(c[1], 0.95))
		llamarada(e, q.global_position + Vector3.UP * 0.2, 0.7, 18 if cal < 2 else 7, 4.2, c)
		corona(e, q.global_position, 1.00 * _porte(q), 1.1 * _porte(q), 0.58, c, 0.70, 2.0, 1.45)
		if cal < 3:
			pisadas(q, e, dur - 0.8, c, 0.27, true)
		sacude(q, 0.12, 0.40))


## Los dos chorros de vapor por la nariz.
static func _resopla(q: Node3D, e: Node) -> void:
	var d := _frente(q)
	var lado := Vector3(d.z, 0, -d.x)
	var n: Vector3 = q.vivo.lugar("Nariz").origin
	for s in [-1.0, 1.0]:
		Luz.soltar(e, n + lado * 0.05 * s, {"tex": "humo", "tapa": 0.9, "n": 8, "vida": 0.55, "color": VAPOR, "tam": [0.16, 0.42], "curva": "crece", "forma": "punto", "dir": d * 0.8 + lado * 0.6 * s + Vector3.DOWN * 0.35, "abre": 10.0, "vel": [1.8, 3.2], "freno": 4.5})
