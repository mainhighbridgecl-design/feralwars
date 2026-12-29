extends RefCounted
## CÓMO SE VE el Chamán del Mastín tibetano: el tótem que va y vuelve, los animales de luz, las seis mezclas, el Gran espíritu y sus dos pasivas que se notan. Lo que pasa de verdad
## (a quién le pega, cuándo y cuánto) lo decide chaman.gd, que llama a estas funciones en la pantalla de cada uno. Las maldiciones están en recetas_maldicion.gd.
##
## Los animales (arte3d/vivos/espiritus) los hace herramientas/chaman_animales.py. Sirve igual para el que tiene esqueleto y para la hembra, que todavía es de vóxeles: el que no tiene
## `vivo` no hace los gestos, pero el tótem, los animales y las mezclas son los mismos.

const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Son := preload("res://juego3d/audio/son.gd")
const ANIMAL := "res://arte3d/vivos/espiritus/%s.glb"
const UP := Vector3.UP
const COL := {"agua": [Color(0.16, 0.56, 1.0), Color(0.80, 0.96, 1.0)], "fuego": [Color(1.0, 0.33, 0.06), Color(1.0, 0.86, 0.42)], "tierra": [Color(0.86, 0.55, 0.20), Color(1.0, 0.90, 0.62)],
		"rayo": [Color(1.0, 0.80, 0.10), Color(1.0, 0.98, 0.74)], "sombra": [Color(0.80, 0.16, 0.72), Color(1.0, 0.72, 0.98)]}
const CHISPA_RAYO := [[0.0, Color(1.0, 1.0, 0.9, 1.0)], [0.4, Color(1.0, 0.88, 0.25, 1.0)], [1.0, Color(1.0, 0.6, 0.0, 0.0)]]
const BARRO := Color(0.36, 0.20, 0.08)
const IDA := 0.34                      # lo que tarda en caer el tótem
const SUBE := 0.16                     # y al volver: se desclava, y vuela
const BAJA_AGUILA := 0.52
const SALTA_BALLENA := 1.15            # cae a los 0,99
const CORRE_ZORRO := 9.5               # bloques por segundo
const CORRE_YAK := 9.0


# ------------------------------------------------------------------ de quién sale todo

static func con_vivo(q) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo)


## 0 alta .. 3 celular viejo.
static func cal(q) -> int:
	if q is int:                                             # ya la preguntaron: lo que sigue corriendo cuando él ya no está
		return q
	if con_vivo(q):
		return int(q.vivo._calidad)
	return int(q.get("_calidad_visual")) if is_instance_valid(q) and q.get("_calidad_visual") != null else 1


## Cuántas partículas: menos en los equipos más lentos.
static func nn(q, n: int) -> int:
	return maxi(3, int(n * [1.0, 0.85, 0.5, 0.26][clampi(cal(q), 0, 3)]))


static func frente(q: Node3D) -> Vector3:
	if con_vivo(q):
		return A.frente(q)
	var a: float = q.angulo() if q.has_method("angulo") else 0.0
	return Vector3(sin(a), 0, cos(a))


static func porte(q: Node3D) -> float:
	return A.porte(q) if con_vivo(q) else 1.0


static func palma(q: Node3D) -> Vector3:
	return A.palma(q) if con_vivo(q) else q.global_position + UP * 1.05 + frente(q) * 0.45


static func mano_totem(q: Node3D) -> Vector3:
	return q.vivo.lugar("ManoI").origin if con_vivo(q) else q.global_position + UP * 1.0 + frente(q) * 0.35


## La lucecita del tótem, si lo lleva en la mano; si lo tiene plantado, la palma.
static func farol(q: Node3D) -> Vector3:
	if q.has_meta("totem") and is_instance_valid(q.get_meta("totem")):
		return palma(q)
	return q.vivo.farol_totem() if con_vivo(q) else q.global_position + UP * 1.75 + frente(q) * 0.4


static func pecho(o, alto := 0.55) -> Vector3:
	return Leon._pecho_de(o, alto)


## El suelo de ahí, sin subirse a los árboles ni bajar a los hoyos de un salto.
static func pisa(lz, p: Vector3, y: float) -> Vector3:
	var h: float = lz._suelo(p, y)
	return Vector3(p.x, h if absf(h - y) <= 1.6 else y, p.z)


# ------------------------------------------------------------------ rayos

class Rayo extends MeshInstance3D:
	var de: Callable
	var a: Callable
	var dur := 0.3
	var grueso := 0.06
	var color := Color(1.0, 0.82, 0.16)
	var t := 0.0
	var prox := 0.0
	var ramas := []
	var im := ImmediateMesh.new()
	static var _mat: StandardMaterial3D = null

	func _init(desde: Callable, hasta: Callable, segundos: float, ancho: float, c: Color) -> void:
		de = desde
		a = hasta
		dur = segundos
		grueso = ancho
		color = c
		if _mat == null:
			_mat = StandardMaterial3D.new()
			_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_mat.vertex_color_use_as_albedo = true
			_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
			_mat.disable_fog = true
		material_override = _mat
		mesh = im
		top_level = true
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	func _ready() -> void:
		global_transform = Transform3D.IDENTITY

	func _quiebra(x: Vector3, y: Vector3, n: int, amplio: float) -> PackedVector3Array:
		var o := PackedVector3Array()
		var d := (y - x)
		if d.length() < 0.01:
			d = Vector3(0.01, 0.01, 0.0)
		var u := d.cross(Vector3.UP if absf(d.normalized().y) < 0.9 else Vector3.RIGHT).normalized()
		var v := d.cross(u).normalized()
		for i in n + 1:
			var f := float(i) / n
			var k := amplio * d.length() * (0.0 if i == 0 or i == n else 1.0)
			o.append(x + d * f + u * randf_range(-k, k) + v * randf_range(-k, k))
		return o

	func _process(dt: float) -> void:
		t += dt
		if t >= dur:
			queue_free()
			return
		prox -= dt
		if prox <= 0.0:
			prox = 0.05
			var x: Vector3 = de.call()
			var y: Vector3 = a.call()
			var tronco := _quiebra(x, y, 9, 0.055)
			ramas = [[tronco, 1.0]]
			for i in 3:
				var q: Vector3 = tronco[randi_range(2, 7)]
				ramas.append([_quiebra(q, q + (y - x) * randf_range(0.10, 0.22) + Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * (y - x).length() * 0.28, 4, 0.08), 0.5])
		im.clear_surfaces()
		var cam := get_viewport().get_camera_3d()
		if cam == null:
			return
		var ve := (1.0 - smoothstep(dur * 0.6, dur, t)) * (0.75 + 0.25 * randf())
		for capa in [[3.4, Color(color, 0.30 * ve)], [1.5, Color(color, 0.95 * ve)], [0.62, Color(1.0, 1.0, 0.94, ve)]]:
			for r in ramas:
				var pts: PackedVector3Array = r[0]
				im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
				for i in pts.size():
					var d := pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]
					var l := d.cross(cam.global_position - pts[i]).normalized() * grueso * float(capa[0]) * float(r[1])
					if float(r[1]) < 1.0:
						l *= 1.0 - float(i) / (pts.size() - 1)
					im.surface_set_color(capa[1])
					im.surface_add_vertex(pts[i] + l)
					im.surface_set_color(capa[1])
					im.surface_add_vertex(pts[i] - l)
				im.surface_end()


static func rayo(e: Node, a: Vector3, b: Vector3, dur: float, ancho := 0.06, color := Color(1.0, 0.82, 0.16)) -> void:
	e.add_child(Rayo.new(func() -> Vector3: return a, func() -> Vector3: return b, dur, ancho, color))


static func rayo_entre(e: Node, a: Node3D, b: Node3D, dur: float, ancho := 0.05) -> void:
	e.add_child(Rayo.new(sigue(a, pecho), sigue(b, pecho), dur, ancho, Color(1.0, 0.84, 0.20)))


## donde(o), aunque se mueva; si desaparece, donde estaba. Va en una caja porque una función suelta que guarda un nodo que ya no está llena el registro de avisos.
static func sigue(o: Node3D, donde: Callable) -> Callable:
	var s := [o, donde.call(o)]
	return func() -> Vector3:
		if is_instance_valid(s[0]) and (s[0] as Node3D).is_inside_tree():
			s[1] = donde.call(s[0])
		return s[1]


static func pies(o: Node3D) -> Vector3:
	return o.global_position


# ------------------------------------------------------------------ el tótem

static var _de_repuesto := []          # [malla, material, cómo se para]: para el que no tiene esqueleto

## El tótem suelto, parado, con el pie en el origen y las caras hacia +Z.
static func tallado(q: Node3D) -> Node3D:
	var n := Node3D.new()
	var k0 := porte(q)
	if con_vivo(q) and str(q.vivo.clase) == "chaman" and not q.vivo._dc.is_empty():
		n.transform = q.vivo.parada().scaled(Vector3.ONE * 1.08 * k0)
		n.add_child(q.vivo.suelta(["Mandoble", "FarolT"]))
		return n
	if _de_repuesto.is_empty():                              # se arma uno entero, una vez, solo para sacarle el tótem
		var lugar := Node3D.new()
		q.add_child(lugar)
		var Vivo = load("res://juego3d/jugador/personaje_vivo.gd")
		var v: Node3D = Vivo.de(Vivo.montar("perro_mastin_tibetano", lugar, {"arma": "normal"}, {}, "macho", "chaman"))
		v._nivel = 0
		var suelto: Node3D = v.suelta(["Mandoble", "FarolT"])
		for mi: MeshInstance3D in suelto.get_children():
			_de_repuesto.append([mi.mesh, mi.material_override, v.parada()])
		suelto.free()
		lugar.queue_free()
	for r in _de_repuesto:
		var mi := MeshInstance3D.new()
		mi.mesh = r[0]
		mi.material_override = r[1]
		mi.lod_bias = 128.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(mi)
		n.transform = (r[2] as Transform3D).scaled(Vector3.ONE * 1.08)
	return n


## Mientras lo tiene plantado, en la mano no lleva nada. si = false: lo tiene de nuevo.
static func mano_vacia(q: Node3D, si := true) -> void:
	if con_vivo(q):
		q.vivo.esconder("Mandoble", 0.35 if si else 0.0)
		if si:
			q.vivo._pelea_hasta = maxf(q.vivo._pelea_hasta, q.vivo._reloj + 0.5)      # en guardia: el descanso lo hace apoyado en el tótem
		return
	for c in (q.get("_modelos") if q.get("_modelos") is Array else []):
		if is_instance_valid(c):
			for p in (c as Node3D).get_children():
				if str(p.name).begins_with("arma"):
					(p as Node3D).visible = not si


static func cae_totem(e: Node, q: Node3D, c: Vector3, elem: String) -> void:
	Leon.polvo(e, c, 0.9, nn(q, 14), 0.4, 0.6)
	Leon.piedras(e, c, nn(q, 7), 3.6, 0.13)
	Leon.grietas(e, c, 1.0, 7, Color(COL[elem][0], 1.0), 1.4)
	Son.ef("mt_totem", c)


static func _farol_de(c: Vector3) -> Vector3:
	return c + UP * 1.95


## El elemento que tiene: el círculo en el suelo, la luz del farol y lo que le sale alrededor. Vive en un nodo aparte, para cambiarlo ahí mismo.
static func aura(e: Node, q: Node3D, c: Vector3, elem: String, R: float) -> Node3D:
	var n := Node3D.new()
	e.add_child(n)
	var col: Color = COL[elem][0]
	var bor: Color = COL[elem][1]
	Luz.marca(n, c + UP * 0.06, R, 90.0, Color(col, 0.95), "runas", 0.14)
	Luz.marca(n, c + UP * 0.05, R * 1.03, 90.0, Color(col, 0.85), "anillo", 0.0)
	Luz.onda(e, c + UP * 0.08, 0.4, R * 1.15, 0.5, Color(bor, 1.0))
	Luz.destello(e, _farol_de(c), 2.6, 0.40, Color(bor, 1.0))
	Luz.destello(e, _farol_de(c), 2.0, 0.55, Color(col, 0.9), "suave")
	if cal(q) < 2:
		Luz.relampago(e, _farol_de(c), col, 3.0, 6.0, 0.6)
	Luz.soltar(n, _farol_de(c), {"tex": "suave", "tapa": 0.2, "n": 6, "vida": 0.7, "dura": -1.0, "color": [[0.0, Color(col, 0.0)], [0.5, Color(col, 0.55)], [1.0, Color(col, 0.0)]], "tam": [0.7, 1.1],
			"forma": "punto", "vel": [0.0, 0.05]})
	match elem:
		"agua":
			Luz.mancha(n, c + UP * 0.02, R * 0.98, 90.0, Color(0.03, 0.16, 0.42, 0.55))
			Luz.soltar(n, c + UP * 0.1, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": nn(q, 46), "vida": 0.75, "dura": -1.0, "color": Luz.GOTA, "tam": [0.05, 0.11], "forma": "anillo", "r": R * 0.92,
					"hueco": 0.0, "dir": UP, "abre": 14.0, "vel": [1.6, 3.0], "grav": Vector3(0, -7, 0)})
			A.salpica(e, c, 0.8, cal(q))
			Son.ef("hab_agua", c)
		"fuego":
			Luz.mancha(n, c + UP * 0.02, R * 0.95, 90.0, Color(0.30, 0.06, 0.02, 0.35))
			Luz.soltar(n, c + UP * 0.12, {"tex": "llama", "n": nn(q, 34), "vida": 0.55, "dura": -1.0, "color": Luz.FUEGO, "tam": [0.24, 0.52], "curva": "llama", "forma": "anillo", "r": 0.42, "hueco": 0.6,
					"dir": UP, "abre": 10.0, "vel": [0.7, 1.7]})
			Luz.soltar(n, c + UP * 0.10, {"tex": "llama", "n": nn(q, 50), "vida": 0.50, "dura": -1.0, "color": Luz.FUEGO, "tam": [0.14, 0.32], "curva": "llama", "forma": "anillo", "r": R * 0.99, "hueco": 0.97,
					"dir": UP, "abre": 8.0, "vel": [0.4, 1.0]})
			Luz.soltar(n, c + UP * 0.2, {"tex": "chispa", "tapa": 0.25, "n": nn(q, 26), "vida": 1.3, "dura": -1.0, "color": Luz.CHISPA, "tam": [0.05, 0.10], "forma": "anillo", "r": R * 0.9, "hueco": 0.0,
					"dir": UP, "abre": 20.0, "vel": [0.7, 1.9]})
			Son.ef("hab_fuego", c)
		"tierra":
			Luz.mancha(n, c + UP * 0.02, R * 0.95, 90.0, Color(0.24, 0.13, 0.04, 0.42))
			for k in 3:
				Leon.muchas(n, c, "Piedra%d" % k, 3, 90.0, func(i: int, t: float) -> Transform3D:
					var a := TAU * (i / 3.0 + k / 9.0) + t * 1.1
					var s := 0.52 * minf(1.0, t / 0.35)
					return Transform3D(Basis(Vector3(1, 2, 1).normalized(), t * 1.6 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), Vector3(cos(a) * 0.95, 0.75 + 0.22 * sin(t * 2.0 + i * 2.1 + k), sin(a) * 0.95)))
			Leon.grietas(n, c, R * 0.9, 11, Color(1.0, 0.62, 0.22, 0.9), 88.0)
			Luz.soltar(n, c + UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": nn(q, 14), "vida": 1.2, "dura": -1.0, "color": Luz.POLVO, "tam": [0.4, 0.8], "curva": "crece", "forma": "anillo", "r": R * 0.9, "hueco": 0.4,
					"dir": UP, "abre": 20.0, "vel": [0.2, 0.6]})
			Son.ef("hab_tierra", c)
		"rayo":
			Luz.mancha(n, c + UP * 0.02, R * 0.95, 90.0, Color(0.20, 0.16, 0.02, 0.30))
			var nu := Kit.animado(n, c + UP * 3.0, 90.0)
			var nube := A.pieza("NubeN")
			nu.add_child(nube)
			var prox := [0.25]
			var cada := [0.22, 0.45] if cal(q) < 2 else [0.7, 1.1]
			nu.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
				nube.scale = Vector3(1.0, 0.8, 1.0) * maxf(0.001, 0.98 * minf(1.0, x.t / 0.3) * (1.0 + 0.04 * sin(x.t * 3.0)))
				if x.t > float(prox[0]):
					prox[0] = x.t + randf_range(cada[0], cada[1])
					var g := randf() * TAU
					rayo(e, c + UP * 3.0, c + Vector3(cos(g), 0, sin(g)) * randf_range(0.6, R * 0.8), 0.14, 0.028)
			Son.ef("hab_electricidad", c)
	return n


## El rayo de la nube, a uno.
static func trueno(e: Node, q: Node3D, c: Vector3, o: Node3D) -> void:
	var p := o.global_position
	rayo(e, c + UP * 3.0, p + UP * 0.1, 0.30, 0.075)
	Luz.destello(e, pecho(o), 2.4, 0.26, Color(1.0, 0.97, 0.70, 1.0))
	if cal(q) < 2:
		Luz.relampago(e, p + UP, Color(1.0, 0.88, 0.40), 4.0, 6.0, 0.25)
	Luz.onda(e, p + UP * 0.07, 0.2, 1.3, 0.35, Color(1.0, 0.90, 0.35, 1.0))
	Leon.chispas(e, p + UP * 0.4, nn(q, 18), 6.5, CHISPA_RAYO)
	Son.ef("valkiria_rayo", p, -4.0, 1.15)


## Los escudos de piedra del tótem de tierra: piedras que le dan vueltas.
static func piedras_de(o: Node3D, dur: float) -> void:
	for k in 2:
		Leon.muchas(o, o.global_position, "Piedra%d" % k, 3, dur, func(i: int, t: float) -> Transform3D:
			var a := TAU * (i / 3.0 + k / 6.0) + t * 2.4
			var s := 0.30 * minf(1.0, t / 0.25) * (1.0 - smoothstep(dur - 0.3, dur, t))
			return Transform3D(Basis(Vector3(1, 1, 0).normalized(), t * 3.0 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), Vector3(cos(a) * 0.85, 0.75 + 0.35 * k + 0.12 * sin(t * 3.0 + i), sin(a) * 0.85)))
	Son.ef("hab_escudo", o.global_position, -5.0, 0.8)


## Las manos encendidas de los que pelean cerca del tótem de fuego.
static func manos_de_fuego(o: Node3D, q: Node3D, dur: float) -> void:
	Luz.soltar(o, o.global_position + UP * 0.9, {"tex": "llama", "n": nn(q, 12), "vida": 0.42, "dura": dur, "color": Luz.FUEGO, "tam": [0.14, 0.30], "curva": "llama", "forma": "anillo", "r": 0.5, "hueco": 0.7, "dir": UP,
			"abre": 14.0, "vel": [0.5, 1.3]})


## Se desclava: lo que tenía alrededor se junta y sale.
static func desclava(e: Node, q: Node3D, c: Vector3, elem: String, R: float) -> void:
	Luz.onda(e, c + UP * 0.08, R, 0.3, 0.35, Color(COL[elem][0], 0.9))
	Leon.polvo(e, c, 0.9, nn(q, 12), 0.5, 0.6)
	Son.ef("mt_vuela", c)


static func cintas_de(e: Node, elem: String) -> Array:
	return [Luz.cinta(e, elem == "fuego", 0.55, 0.36, Color(COL[elem][0], 0.95)), Luz.cinta(e, false, 0.22, 0.10, Color(COL[elem][1], 1.0))]


static func suelta_cintas(l: Array) -> void:
	for k in l:
		if is_instance_valid(k):
			k.sigue = false


static func ataja(e: Node, q: Node3D, elem: String) -> void:
	var m := mano_totem(q)
	Luz.destello(e, m, 1.8, 0.25, Color(COL[elem][1], 1.0))
	Son.ef("mt_toc", m)


## Al que cruza cuando vuelve.
static func lo_cruza(e: Node, q: Node3D, o: Node3D, elem: String) -> void:
	var p := pecho(o)
	Luz.destello(e, p, 1.5, 0.22, Color(COL[elem][1], 1.0))
	if elem == "agua":
		A.salpica(e, o.global_position + UP * 0.3, 0.5, maxi(1, cal(q)), false)
	elif elem == "rayo":
		rayo(e, p + UP * 2.6, o.global_position, 0.22, 0.05)
		Leon.chispas(e, p, nn(q, 14), 6.0, CHISPA_RAYO)
	else:
		Leon.chispas(e, p, nn(q, 10), 5.0, Luz.CHISPA)
	Son.ef("impacto_contundente", p, -4.0)


## El camino de fuego que deja al volver.
static func camino(e: Node, q: Node3D, de: Vector3, a: Vector3, ancho: float, dur: float) -> void:
	var v := a - de
	v.y = 0.0
	var largo := maxf(0.5, v.length())
	var d := v / largo
	var n := clampi(int(largo / 1.1), 2, 9)
	var ca := cal(q)
	for i in n:
		var c := de + d * largo * (i + 0.5) / n
		c.y = lerpf(de.y, a.y, (i + 0.5) / n)
		var aca := Kit.animado(e, c, 0.10 * i + dur + 0.1)
		aca.get_tree().create_timer(0.09 * i + 0.001).timeout.connect(func() -> void:
			if not is_instance_valid(aca):
				return
			Luz.mancha(aca, c + UP * 0.03, ancho * 0.62, dur, Color(0.42, 0.10, 0.02, 0.60))
			Luz.soltar(aca, c + UP * 0.08, {"tex": "llama", "n": nn(ca, 16), "vida": 0.55, "dura": dur - 0.3, "color": Luz.FUEGO, "tam": [0.24, 0.56], "curva": "llama", "forma": "anillo", "r": ancho * 0.5, "hueco": 0.0, "dir": UP,
					"abre": 10.0, "vel": [0.6, 1.7]}))
	if ca < 2:
		Luz.relampago(e, (de + a) * 0.5 + UP * 0.8, Color(1.0, 0.45, 0.10), 3.0, 7.0, dur)


# ------------------------------------------------------------------ los animales

static func animal(nombre: String, elem: String, esc: float, clip: String) -> Dictionary:
	var g := (load(ANIMAL % nombre) as PackedScene).instantiate() as Node3D
	var m := A.de_luz(Color(0.70, 0.36, 0.12) if elem == "tierra" else (COL[elem][0] as Color).lerp(COL[elem][1], 0.22), COL[elem][1], 0.94, 0.72 if elem == "tierra" else 0.50)
	m.set_shader_parameter("cuerpo", 0.88 if elem == "tierra" else 0.62)
	m.set_shader_parameter("realce", 1.15 if elem == "tierra" else 1.0)
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.lod_bias = 128.0
		for i in mi.mesh.get_surface_count():
			var mt := mi.mesh.surface_get_material(i)
			mi.set_surface_override_material(i, _ojos() if mt != null and mt.resource_name == "Ojo" else m)
	g.scale = Vector3.ONE * esc
	var ap := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
	for n in ap.get_animation_list():
		if n in ["Corre", "Vuela", "Picada", "Nada"]:
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	ap.play(clip)
	return {"n": g, "ap": ap, "m": m}


static var _ojo: StandardMaterial3D = null

static func _ojos() -> StandardMaterial3D:
	if _ojo == null:
		_ojo = StandardMaterial3D.new()
		_ojo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_ojo.albedo_color = Color(1, 1, 1)
	return _ojo


static func mira(d: Vector3) -> Basis:
	return Basis.looking_at(d.normalized(), UP if absf(d.normalized().y) < 0.97 else Vector3.RIGHT, true)


static func deshace(m: ShaderMaterial, f: float) -> void:
	m.set_shader_parameter("abre", clampf(f, 0.0, 1.0))


## Va de un enemigo a otro a saltos. metas: a dónde salta cada vez (Callable -> Vector3, para seguir al que se mueve); la última es adonde se va. llega(i): cayó en la i.
static func zorro(lz, q: Node3D, ini: Vector3, metas: Array, k0: float, llega: Callable) -> void:
	var e: Node = lz._escena()
	var esc := 1.55 * k0
	var x := animal("zorro", "fuego", esc, "Corre")
	var T := [0.0]
	var p := ini
	for m: Callable in metas:
		var h: Vector3 = m.call()
		T.append(float(T[-1]) + maxf(0.14, p.distance_to(h) / CORRE_ZORRO))
		p = h
	var total: float = T[-1]
	var n := Kit.animado(e, ini, total + 0.05)
	n.add_child(x["n"])
	var cin := [Luz.cinta(e, true, 0.45, 0.34 * k0, Color(1.0, 0.35, 0.06, 0.9))]
	Luz.soltar_en(n, UP * 0.5, {"tex": "llama", "n": nn(q, 60), "vida": 0.42, "dura": total, "color": Luz.FUEGO, "tam": [0.20 * k0, 0.50 * k0], "curva": "llama", "forma": "esfera", "r": 0.35 * k0, "dir": UP, "abre": 40.0,
			"vel": [0.3, 1.2]})
	Son.ef("hab_fuego", ini)
	var s := [1, ini]                                          # en qué salto va, y de dónde partió
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		while int(s[0]) < T.size() and k.t >= float(T[s[0]]):
			s[1] = (metas[int(s[0]) - 1] as Callable).call()
			s[0] = int(s[0]) + 1
			if int(s[0]) - 2 < metas.size() - 1:
				llega.call(int(s[0]) - 2)
		var i: int = s[0]
		if i < T.size():
			var a: Vector3 = s[1]
			var b: Vector3 = (metas[i - 1] as Callable).call()
			var u := clampf((k.t - float(T[i - 1])) / maxf(0.01, float(T[i]) - float(T[i - 1])), 0.0, 1.0)
			k.global_position = a.lerp(b, u) + UP * 0.85 * sin(PI * u)
			var v := (b - a)
			v.y = 0.0
			if v.length() > 0.05:
				v = v.normalized()
				v.y = 0.55 * cos(PI * u)
				k.basis = mira(v)
		(x["n"] as Node3D).scale = Vector3.ONE * esc * minf(1.0, 0.25 + k.t / 0.16)
		if is_instance_valid(cin[0]):
			cin[0].agregar(k.global_position + UP * 0.6 * k0)
		deshace(x["m"], (k.t - total + 0.22) / 0.22)
	n.tree_exiting.connect(func() -> void: suelta_cintas(cin))


static func muerde_zorro(e: Node, q: Node3D, c: Vector3) -> void:
	Luz.destello(e, c + UP * 0.5, 2.0, 0.22, Color(1.0, 0.8, 0.45, 1.0))
	Luz.soltar(e, c + UP * 0.3, {"tex": "llama", "n": nn(q, 26), "vida": 0.5, "color": Luz.FUEGO, "tam": [0.3, 0.7], "curva": "llama", "forma": "esfera", "r": 0.3, "afuera": true, "alza": 0.8, "vel": [1.0, 2.8], "freno": 2.0})
	Son.ef("impacto_magia", c, -2.0)


## Embiste derecho. pasa(dónde va, segundo): lo llama en cada cuadro.
static func yak(lz, q: Node3D, de: Vector3, d: Vector3, largo: float, k0: float, pasa: Callable) -> void:
	var e: Node = lz._escena()
	var esc := 1.25 * k0
	var x := animal("yak", "tierra", esc, "Corre")
	var total := largo / CORRE_YAK
	var n := Kit.animado(e, de, total)
	n.add_child(x["n"])
	n.basis = mira(d)
	Son.ef("mt_alud", de)
	Luz.soltar_en(n, UP * 0.2, {"tex": "humo", "tapa": 0.9, "n": nn(q, 50), "vida": 0.8, "dura": total, "color": Luz.POLVO, "tam": [0.6 * k0, 1.3 * k0], "curva": "crece", "forma": "caja", "caja": Vector3(0.6, 0.1, 0.8) * k0,
			"dir": UP, "abre": 50.0, "vel": [0.4, 1.4]})
	var paso := [0.0]
	var ca := cal(q)
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		var pos := pisa(lz, de + d * CORRE_YAK * k.t, k.global_position.y)
		k.global_position = Vector3(pos.x, lerpf(k.global_position.y, pos.y, 0.35), pos.z)
		(x["n"] as Node3D).scale = Vector3.ONE * esc * minf(1.0, 0.25 + k.t / 0.18)
		if k.t > float(paso[0]):
			paso[0] = k.t + 0.10
			Leon.piedras(e, pos, 3 if ca < 2 else 1, 3.2, 0.15 * k0)
		pasa.call(pos, k.t)
		deshace(x["m"], (k.t - total + 0.28) / 0.28)


static func choca_yak(e: Node, o: Node3D) -> void:
	Luz.destello(e, pecho(o), 1.8, 0.22, Color(1.0, 0.9, 0.65, 1.0))
	Leon.piedras(e, o.global_position, 5, 4.0, 0.15)
	Son.ef("impacto_contundente", o.global_position)


## Sale del suelo como si fuera el mar, y cae encima. c: dónde (Callable, para seguirlo). cae(): cayó.
static func ballena(lz, q: Node3D, c: Callable, d: Vector3, k0: float, cae: Callable) -> void:
	var e: Node = lz._escena()
	var x := animal("ballena", "agua", 1.05 * k0, "Salta")
	var ini: Vector3 = c.call()
	var de := pisa(lz, ini - d * 3.4 * k0, ini.y)
	var salta := SALTA_BALLENA
	var n := Kit.animado(e, de - UP * 3.0, salta + 0.55)
	n.add_child(x["n"])
	(x["ap"] as AnimationPlayer).speed_scale = 1.5 / salta
	Luz.mancha(e, de + UP * 0.02, 1.7 * k0, 1.5, Color(0.03, 0.16, 0.42, 0.6))
	Luz.onda(e, de + UP * 0.07, 0.4, 2.4 * k0, 0.6, Color(0.6, 0.92, 1.0, 1.0))
	A.salpica(e, de, 1.3 * k0, cal(q))
	Son.ef("mt_rio", de)
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": nn(q, 90), "vida": 0.7, "dura": salta, "color": Luz.GOTA, "tam": [0.06, 0.16], "forma": "caja", "caja": Vector3(0.7, 0.4, 1.4) * k0, "dir": -UP,
			"abre": 40.0, "vel": [0.3, 1.6], "grav": Vector3(0, -8, 0)})
	var s := [false, de, ini]
	var ca := cal(q)
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		var u := k.t / salta
		if not s[0]:
			s[2] = c.call()
		var fin: Vector3 = s[2]
		var pos := de.lerp(fin + d * 0.4, u) + UP * (-2.2 + 6.4 * sin(PI * minf(1.0, u * 0.98 + 0.02))) * lerpf(1.0, k0, 0.5)
		var v: Vector3 = pos - (s[1] as Vector3)
		s[1] = pos
		k.global_position = pos
		if v.length() > 0.005:
			k.basis = mira(v)
		if u >= 0.86 and not s[0]:
			s[0] = true
			for i in (3 if ca < 2 else 1):
				A.salpica(e, fin + Vector3(randf() - 0.5, 0, randf() - 0.5) * 1.6, (1.9 - 0.4 * i) * lerpf(1.0, k0, 0.6), ca)
			Luz.onda(e, fin + UP * 0.08, 0.5, 4.2 * k0, 0.6, Color(0.6, 0.92, 1.0, 1.0))
			Luz.onda(e, fin + UP * 0.07, 0.2, 3.0 * k0, 0.8, Color(1, 1, 1, 0.9))
			Son.ef("tirano_marea", fin)
			cae.call(fin)
		deshace(x["m"], (u - 0.90) / 0.22)


## Baja del cielo en picada, frena con las alas abiertas y se deshace.
static func aguila(lz, q: Node3D, c: Callable, d: Vector3, k0: float, cae: Callable) -> void:
	var e: Node = lz._escena()
	var esc := 1.55 * k0
	var x := animal("aguila", "rayo", esc, "Picada")
	var ini: Vector3 = q.global_position - d * 3.0 + UP * 9.0
	var n := Kit.animado(e, ini, 1.45)
	n.add_child(x["n"])
	var s := [false, ini, c.call()]
	var cin := [Luz.cinta(e, false, 0.30, 0.16 * k0, Color(COL["rayo"][0], 0.9)), Luz.cinta(e, false, 0.30, 0.16 * k0, Color(COL["rayo"][0], 0.9))]
	Son.ef("hab_viento", ini, 0.0, 1.25)
	var ca := cal(q)
	n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		var t := k.t
		if not s[0]:
			s[2] = c.call()
		var suelo: Vector3 = s[2]
		var fin := suelo + UP * 1.25 * k0
		if t < BAJA_AGUILA:
			var u := pow(t / BAJA_AGUILA, 1.45)
			var pos := ini.lerp(fin, u) + UP * (-2.2 * sin(PI * u)) + d * 0.8 * sin(PI * u)
			var v: Vector3 = pos - (s[1] as Vector3)
			s[1] = pos
			k.global_position = pos
			if v.length() > 0.01:
				k.basis = mira(v)
			for i in 2:
				if is_instance_valid(cin[i]):
					cin[i].agregar(k.global_transform * (Vector3([1.15, -1.15][i], 0.05, -0.55) * esc))
			return
		if not s[0]:
			s[0] = true
			(x["ap"] as AnimationPlayer).play("Frena")
			k.basis = mira(d)
			suelta_cintas(cin)
			rayo(e, suelo + UP * 9.0 - d * 0.8, suelo, 0.34, 0.085 * k0)
			Luz.destello(e, suelo + UP * 0.6, 4.2 * k0, 0.24, Color(1.0, 0.98, 0.80, 1.0))
			if ca < 2:
				Luz.relampago(e, suelo + UP * 1.5, Color(1.0, 0.88, 0.40), 5.0, 9.0, 0.35)
			Luz.onda(e, suelo + UP * 0.08, 0.3, 2.6 * k0, 0.4, Color(COL["rayo"][0], 1.0))
			Leon.chispas(e, suelo + UP * 0.4, nn(ca, 30), 8.0, CHISPA_RAYO)
			Son.ef("valkiria_rayo", suelo, 2.0)
			cae.call(suelo)
		var z := t - BAJA_AGUILA
		k.global_position = fin + UP * (0.35 * minf(1.0, z / 0.25) + 0.9 * maxf(0.0, z - 0.45))
		deshace(x["m"], (z - 0.26) / 0.40)
	n.tree_exiting.connect(func() -> void: suelta_cintas(cin))


## Pasan los cuatro juntos. pasa(dónde va el yak): lo llama en cada cuadro.
static func estampida(lz, q: Node3D, d: Vector3, largo: float, pasa: Callable) -> void:
	var e: Node = lz._escena()
	var l := Vector3(d.z, 0, -d.x)
	var rap := 9.5
	var total := (largo + 4.5) / rap
	var o0 := q.global_position
	# salen al lado de él y no de más atrás: ahí está la cámara de quien juega. [cuál, elemento, porte, animación, al lado, alto, cuánto más adelante parte]
	var L := [["yak", "tierra", 1.35, "Corre", 1.75, 0.0, 0.0], ["zorro", "fuego", 1.40, "Corre", -1.9, 0.0, 1.8], ["ballena", "agua", 1.05, "Nada", -2.7, 3.2, 1.6], ["aguila", "rayo", 1.7, "Vuela", 2.3, 4.2, 1.2]]
	Son.ef("mt_alud", o0, 3.0)
	Son.ef("mt_aullido", o0)
	var ca := cal(q)
	for q0 in L:
		var x := animal(str(q0[0]), str(q0[1]), float(q0[2]), str(q0[3]))
		var de: Vector3 = o0 - d * (4.5 - float(q0[6])) + l * float(q0[4]) + UP * float(q0[5])
		var n := Kit.animado(e, de, total)
		n.add_child(x["n"])
		n.basis = mira(d)
		var tx := "humo" if q0[1] == "tierra" else "llama" if q0[1] == "fuego" else "gotita" if q0[1] == "agua" else "chispa"
		Luz.soltar_en(n, UP * (0.3 if float(q0[5]) == 0.0 else 0.0), {"tex": tx, "tapa": 0.9 if tx != "chispa" else 0.25, "n": nn(q, 80), "vida": 0.6, "dura": total - 0.2,
				"color": Luz.POLVO if tx == "humo" else Luz.FUEGO if tx == "llama" else Luz.GOTA if tx == "gotita" else CHISPA_RAYO,
				"tam": [0.5, 1.1] if tx == "humo" else [0.25, 0.6] if tx == "llama" else [0.08, 0.20], "curva": "crece" if tx == "humo" else "llama" if tx == "llama" else "baja", "forma": "caja", "caja": Vector3(0.6, 0.25, 1.0),
				"dir": -d, "abre": 40.0, "vel": [0.4, 2.0], "grav": Vector3(0, -6, 0) if tx == "gotita" else Vector3.ZERO})
		var cin := [Luz.cinta(e, q0[1] == "fuego", 0.40, 0.30, Color(COL[q0[1]][0], 0.85))]
		var s := [0.0, o0.y]
		n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
			var pos: Vector3 = de + d * rap * k.t
			var piso := pisa(lz, pos, s[1])
			s[1] = lerpf(s[1], piso.y, 0.3)
			pos.y = float(s[1]) + float(q0[5]) + (0.45 * absf(sin(k.t * 7.0)) if q0[0] == "zorro" else 0.25 * sin(k.t * 3.0) if float(q0[5]) > 0.0 else 0.0)
			k.global_position = pos
			if is_instance_valid(cin[0]):
				cin[0].agregar(pos + UP * 0.7)
			if q0[1] == "rayo" and k.t > float(s[0]):
				s[0] = k.t + (0.13 if ca < 2 else 0.35)
				rayo(e, pos, piso + Vector3(randf() - 0.5, 0, randf() - 0.5) * 2.4, 0.16, 0.045)
			(x["n"] as Node3D).scale = Vector3.ONE * float(q0[2]) * minf(1.0, 0.15 + k.t / 0.22)
			if q0[0] == "yak":
				pasa.call(pos)
			deshace(x["m"], (k.t - total + 0.30) / 0.30)
		n.tree_exiting.connect(func() -> void: suelta_cintas(cin))


## Le caen los cuatro elementos a la vez.
static func revienta(e: Node, q: Node3D, o: Node3D) -> void:
	var c := o.global_position
	Luz.destello(e, c + UP * 0.5, 3.4, 0.25, Color(1.0, 0.98, 0.85, 1.0))
	Luz.onda(e, c + UP * 0.08, 0.3, 2.4, 0.45, Color(1.0, 0.75, 0.25, 1.0))
	Luz.soltar(e, c + UP * 0.3, {"tex": "llama", "n": nn(q, 26), "vida": 0.55, "color": Luz.FUEGO, "tam": [0.35, 0.8], "curva": "llama", "forma": "esfera", "r": 0.3, "afuera": true, "alza": 0.9, "vel": [1.5, 4.0], "freno": 2.0})
	A.salpica(e, c, 0.9, maxi(1, cal(q)))
	Leon.piedras(e, c, nn(q, 8), 5.0, 0.17)
	rayo(e, c + UP * 8.0, c, 0.28, 0.09)
	Son.ef("valkiria_rayo", c, -3.0, 1.1)


# ------------------------------------------------------------------ las seis mezclas. c: el tótem; R: hasta dónde llega; L: a quiénes les toca

static func mezcla(e: Node, q: Node3D, cual: String, c: Vector3, R: float, L: Array, dur: float) -> void:
	var ca := cal(q)
	var fino := ca < 2
	match cual:
		"corriente":                                             # el agua lleva el rayo a todos los mojados
			Luz.onda(e, c + UP * 0.09, 0.4, R * 1.05, 0.45, Color(1.0, 0.95, 0.55, 1.0))
			for k in (5 if fino else 2):                          # corre por el suelo, a cada rato por otro lado
				_en(e, 0.30 * k + 0.01, func() -> void:
					for i in (6 if fino else 3):
						var g := TAU * i / 6.0 + randf() * 1.0
						rayo(e, c + UP * 0.12, c + UP * 0.10 + Vector3(cos(g), 0, sin(g)) * R * 0.92, 0.36, 0.040)
					Luz.onda(e, c + UP * 0.09, 0.3, R, 0.40, Color(1.0, 0.90, 0.35, 0.8)))
			for i in L.size():
				var o: Node3D = L[i]
				var otro: Node3D = L[(i + 1) % L.size()]
				Luz.destello(e, pecho(o), 2.4, 0.3, Color(1.0, 0.96, 0.6, 1.0))
				if L.size() == 1:
					rayo(e, c + UP * 1.9, pecho(o), 0.40, 0.08)
				var par := [o, otro]
				for k in (3 if fino else 1):
					_en(e, 0.02 + 0.40 * k, func() -> void:
						if is_instance_valid(par[0]) and is_instance_valid(par[1]) and par[0] != par[1]:
							rayo_entre(e, par[0], par[1], 0.40, 0.085)
							Luz.destello(e, pecho(par[0]), 1.5, 0.25, Color(1.0, 0.95, 0.55, 1.0)))
			for k in 3:
				_en(e, 0.4 * k, func() -> void: Son.ef("hab_electricidad", c, -2.0, 1.0 + 0.08 * k))
		"estallido":                                             # el rayo enciende el fuego: revienta
			Luz.destello(e, c + UP * 0.8, 6.5, 0.30, Color(1.0, 0.92, 0.70, 1.0))
			Luz.destello(e, c + UP * 0.8, 5.0, 0.50, Color(1.0, 0.45, 0.10, 0.9), "suave")
			if fino:
				Luz.relampago(e, c + UP, Color(1.0, 0.5, 0.15), 6.0, 10.0, 0.5)
			for k in 2:
				Luz.onda(e, c + UP * (0.08 + 0.02 * k), 0.4, R * (0.85 + 0.25 * k), 0.45 + 0.15 * k, Color(1.0, 0.55 + 0.3 * k, 0.15 + 0.4 * k, 1.0))
			Luz.soltar(e, c + UP * 0.5, {"tex": "llama", "n": nn(ca, 110), "vida": 0.75, "color": Luz.FUEGO, "tam": [0.6, 1.5], "curva": "llama", "forma": "esfera", "r": 0.6, "afuera": true, "alza": 0.7, "vel": [3.0, 8.0], "freno": 4.0})
			Luz.soltar(e, c + UP * 0.6, {"tex": "humo", "tapa": 0.9, "n": nn(ca, 34), "vida": 1.5, "color": Luz.HUMO, "tam": [0.8, 1.9], "curva": "crece", "forma": "esfera", "r": 0.8, "afuera": true, "alza": 1.0, "vel": [1.0, 3.0],
					"freno": 1.5})
			Leon.chispas(e, c + UP * 0.5, nn(ca, 60), 11.0, Luz.CHISPA)
			Leon.piedras(e, c, nn(ca, 18), 7.5, 0.2)
			Leon.grietas(e, c, R * 0.65, 12, Color(1.0, 0.45, 0.10, 1.0), 2.2)
			Son.ef("mt_cae_cumbre", c, 2.0)
		"iman":                                                  # la piedra se carga y los tira hacia el medio
			for k in 3:
				_en(e, 0.10 * k, func() -> void: Luz.onda(e, c + UP * 0.08, R, 0.4, 0.40, Color(1.0, 0.82, 0.25, 1.0)))
			for k in 3:
				Leon.muchas(e, c, "Piedra%d" % k, 5, 1.1, func(i: int, t: float) -> Transform3D:
					var a := TAU * (i / 5.0 + k / 15.0) + t * 5.0
					var u := clampf(t / 0.55, 0.0, 1.0)
					var rr := lerpf(R * 0.8, 0.75, u * u)
					return Transform3D(Basis(Vector3(1, 1, 0).normalized(), t * 9.0 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, 0.46 * (1.0 - smoothstep(0.85, 1.1, t)))),
							Vector3(cos(a) * rr, 0.35 + 0.9 * u + 0.12 * k, sin(a) * rr)))
			for k in (8 if fino else 4):
				var a0 := TAU * k / 8.0
				A.hilo(e, 0.02 * k, 0.55, func(u: float) -> Vector3:
					var rr := lerpf(R * 0.9, 0.35, u)
					return c + UP * (0.25 + 0.9 * u) + Vector3(cos(a0 + u * 3.4), 0, sin(a0 + u * 3.4)) * rr, 0.25, 0.07, Color(1.0, 0.84, 0.25, 0.95))
			Son.ef("hab_tierra", c, 1.0, 0.85)
			Son.ef("hab_electricidad", c, -3.0, 0.8)
			_en(e, 0.60, func() -> void:
				Luz.destello(e, c + UP * 0.7, 3.2, 0.25, Color(1.0, 0.95, 0.7, 1.0))
				Leon.polvo(e, c, 1.4, nn(ca, 20), 0.5, 0.8)
				Son.ef("impacto_contundente", c, 2.0))
		"barro":                                                 # la tierra mojada los deja pegados
			Luz.mancha(e, c + UP * 0.03, R * 0.98, dur + 0.5, Color(BARRO, 0.96))
			Luz.mancha(e, c + UP * 0.035, R * 0.74, dur + 0.5, Color(0.46, 0.27, 0.12, 0.80))
			Luz.soltar(e, c + UP * 0.08, {"tex": "burbuja", "tapa": 1.0, "n": nn(ca, 34), "vida": 0.7, "dura": maxf(0.6, dur - 0.4), "color": [[0.0, Color(0.42, 0.25, 0.10, 0.0)], [0.2, Color(0.42, 0.25, 0.10, 1.0)],
					[0.9, Color(0.50, 0.30, 0.13, 1.0)], [1.0, Color(0.5, 0.3, 0.13, 0.0)]], "tam": [0.15, 0.42], "curva": "crece", "forma": "anillo", "r": R * 0.88, "hueco": 0.0, "dir": UP, "abre": 6.0, "vel": [0.05, 0.25]})
			Luz.soltar(e, c + UP * 0.2, {"tex": "salpica", "tapa": 1.0, "n": nn(ca, 40), "vida": 0.6, "color": [[0.0, Color(BARRO, 1.0)], [1.0, Color(BARRO, 0.0)]], "tam": [0.4, 0.9], "forma": "anillo", "r": R * 0.6, "afuera": true,
					"alza": 1.6, "vel": [2.0, 4.6], "grav": Vector3(0, -9, 0)})
			Son.ef("mt_agua", c, 1.0, 0.7)
			for o: Node3D in L:
				hunde(o, dur)
		"lava":                                                  # el fuego derrite la piedra
			Leon.grietas(e, c, R * 1.02, 16, Color(1.0, 0.42, 0.06, 1.0), dur)
			Luz.mancha(e, c + UP * 0.03, R * 0.96, dur, Color(0.55, 0.10, 0.01, 0.85))
			Luz.marca(e, c + UP * 0.05, R * 0.88, dur, Color(1.0, 0.45, 0.05, 0.85), "mancha", 0.2)
			Luz.soltar(e, c + UP * 0.08, {"tex": "llama", "n": nn(ca, 90), "vida": 0.6, "dura": dur - 0.5, "color": Luz.FUEGO, "tam": [0.25, 0.65], "curva": "llama", "forma": "anillo", "r": R * 0.92, "hueco": 0.0, "dir": UP, "abre": 12.0,
					"vel": [0.6, 1.8]})
			Luz.soltar(e, c + UP * 0.2, {"tex": "chispa", "tapa": 0.25, "n": nn(ca, 50), "vida": 0.9, "dura": dur - 0.7, "color": Luz.CHISPA, "tam": [0.06, 0.13], "forma": "anillo", "r": R * 0.88, "hueco": 0.0, "dir": UP, "abre": 25.0,
					"vel": [1.5, 4.0], "grav": Vector3(0, -4, 0)})
			if fino:
				Luz.relampago(e, c + UP, Color(1.0, 0.4, 0.08), 4.0, 8.0, dur)
			Son.ef("hab_fuego", c, 2.0, 0.8)
		"vapor":                                                 # el agua hierve: una nube donde nadie le acierta a nada
			Luz.soltar(e, c + UP * 0.5, {"tex": "humo", "tapa": 1.0, "n": nn(ca, 150), "vida": 1.6, "dura": maxf(0.8, dur - 1.7), "color": [[0.0, Color(1, 1, 1, 0.0)], [0.15, Color(1.0, 1.0, 1.0, 0.86)], [0.6, Color(0.97, 0.99, 1.0, 0.62)],
					[1.0, Color(1, 1, 1, 0.0)]], "tam": [1.2, 2.5], "curva": "crece", "forma": "anillo", "r": R * 0.72, "hueco": 0.0, "dir": UP, "abre": 35.0, "vel": [0.3, 1.2]})
			Son.ef("mt_agua", c, 0.0, 1.5)
			Son.ef("hab_viento", c, 0.0, 1.3)


static func _en(e: Node, s: float, f: Callable) -> void:
	e.get_tree().create_timer(maxf(0.001, s)).timeout.connect(func() -> void:
		if is_instance_valid(e) and e.is_inside_tree():
			f.call())


## Se hunde un poco en el barro: baja su modelo, no él.
static func hunde(o: Node3D, dur: float) -> void:
	var m = o.get("_modelo") if o.get("_modelo") is Node3D else o.get("modelo")
	if not m is Node3D:
		return
	o.set_meta("amarra_propia", Time.get_ticks_msec() / 1000.0 + dur + 0.6)      # lo sujeta el barro: sin las enredaderas de siempre (estados.gd)
	var a := Kit.animado(o, o.global_position, dur + 0.25)
	a.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		var est := Estados.si_hay(o)
		if is_instance_valid(m) and not (est != null and est.tiene("elevado")):
			(m as Node3D).position.y = -0.26 * minf(1.0, k.t / 0.2) * (1.0 - smoothstep(dur - 0.1, dur + 0.2, k.t)) + 0.03 * sin(k.t * 17.0) * (1.0 - smoothstep(dur, dur + 0.2, k.t))
	a.al_final = func(_n) -> void:
		if is_instance_valid(m):
			(m as Node3D).position.y = 0.0


## Un letrero corto con el nombre de la mezcla, sobre el tótem.
static func nombre_mezcla(e: Node, c: Vector3, t: String, elem: String) -> void:
	Kit.texto(e, c + UP * 3.1, t, COL[elem][1], 70, 1.0)


# ------------------------------------------------------------------ Gran espíritu

## Los segundos se cuentan desde que lo pide: a los 1,1 se levantan los caídos y empieza la protección.
static func gran(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	if con_vivo(q) and str(q.vivo.clase) == "chaman" and not q.vivo._dc.is_empty():
		var suyo := ctx.duplicate()
		suyo["mec"] = {"alcance": ctx["mec"]["radio"]}
		load("res://juego3d/habilidades/recetas_chaman.gd").new().gran_espiritu(suyo)
		return
	var c := q.global_position
	Luz.columna(e, c, 1.35, 5.2, 1.5, Color(0.36, 1.0, 0.46, 0.55), Color(0.95, 1.0, 0.82))
	Luz.onda(e, c + UP * 0.07, 0.4, 5.5, 0.9, Color(A.MUSGO, 1.0))
	Son.ef("mt_espiritu", c + UP * 2.0, 1.0)


## Mientras dura, a los suyos nadie los puede tirar: un aro en el suelo y la luz que les sube.
static func protege(o: Node3D, q: Node3D, dur: float) -> void:
	var c := o.global_position + UP * 0.06
	Luz.marca(o, c, 1.05, dur, Color(0.42, 1.0, 0.46, 0.95), "runas", 0.5)
	Luz.marca(o, c + UP * 0.01, 1.10, dur, Color(0.80, 1.0, 0.70, 0.9), "anillo", 0.0)
	Luz.soltar(o, c, {"tex": "destello", "tapa": 0.25, "n": nn(q, 22), "vida": 1.0, "dura": dur, "color": A.SAVIA, "tam": [0.10, 0.24], "forma": "anillo", "r": 0.95, "dir": UP, "abre": 6.0, "vel": [1.0, 2.2]})


## Ese golpe lo habría tirado.
static func no_cae(e: Node, o: Node3D) -> void:
	var c := pecho(o, 0.5)
	Luz.destello(e, c, 2.6, 0.28, Color(0.90, 1.0, 0.75, 1.0))
	Leon.chispas(e, c, 18, 5.0, A.SAVIA)
	Kit.texto(e, pecho(o, 1.25), "¡No cae!", Color(0.62, 1.0, 0.52), 52, 1.0)
	Son.ef("hab_escudo", c, 1.0)


## Lo cura el agua (el tótem, la ballena): que se note sin taparlo.
static func alivia(e: Node, o: Node3D, fuerte: bool) -> void:
	if fuerte:
		A.cura(e, o, 1.1)
		return
	Luz.soltar(o, o.global_position + UP * 0.25, {"tex": "destello", "tapa": 0.25, "n": 9, "vida": 0.85, "color": Luz.LUZ_AGUA, "tam": [0.08, 0.18], "forma": "anillo", "r": 0.5, "dir": UP, "abre": 12.0, "vel": [1.0, 2.0]})


# ------------------------------------------------------------------ las dos pasivas que se notan

## Vuelta del otro lado: cayó, su espíritu se asoma, y a los `dur` vuelve.
static func alma(e: Node, q: Node3D, dur: float) -> void:
	var c := q.global_position
	Son.ef("mt_espiritu", c, 0.0, 1.25)
	Luz.marca(e, c + UP * 0.06, 1.7, dur + 0.3, Color(0.45, 0.86, 1.0, 0.9), "runas", 0.4)
	Luz.soltar(e, c + UP * 0.1, {"tex": "destello", "tapa": 0.25, "n": nn(q, 60), "vida": 1.1, "dura": dur, "color": Luz.LUZ_AGUA, "tam": [0.10, 0.26], "forma": "anillo", "r": 1.3, "dir": UP, "abre": 8.0, "vel": [1.0, 2.6]})
	if not con_vivo(q):
		return
	var m := A.de_luz(Color(0.46, 0.90, 1.0), Color(1.0, 1.0, 1.0), 0.0, 0.95)
	m.set_shader_parameter("cuerpo", 0.50)
	m.set_shader_parameter("realce", 1.6)
	var s: Node3D = q.vivo.silueta(m)
	var a := Kit.animado(q, c, dur)
	a.add_child(s)
	a.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
		if not con_vivo(q):
			return
		var t := k.t / dur
		var h := 1.55 * smoothstep(0.0, 0.45, t) * (1.0 - pow(clampf((t - 0.70) / 0.30, 0.0, 1.0), 2.2))
		q.vivo.acomoda(s, c, 1.03, UP * (h + 0.06 * sin(k.t * 4.0)))
		m.set_shader_parameter("alfa", 0.92 * smoothstep(0.0, 0.15, t))
	a.paso.call(a, 0.0, 0.0)


static func vuelve_del_otro_lado(e: Node, q: Node3D, r: float) -> void:
	var c := q.global_position
	Luz.destello(e, c + UP * 0.7, 6.0, 0.35, Color(0.92, 1.0, 1.0, 1.0))
	Luz.columna(e, c, 1.2, 5.0, 1.0, Color(0.36, 0.84, 1.0, 0.6), Color(0.95, 1.0, 1.0))
	Luz.onda(e, c + UP * 0.07, 0.4, r, 0.6, Color(0.60, 0.94, 1.0, 1.0))
	Leon.chispas(e, c + UP * 0.5, nn(q, 40), 8.0, Luz.LUZ_AGUA)
	Son.ef("hab_luz", c, 3.0)


## Paso de espíritu: su cuerpo se vuelve luz y deja estela.
static func hecho_luz(e: Node, q: Node3D, dur: float) -> void:
	var c := q.global_position
	Luz.destello(e, c + UP * 1.0, 5.0, 0.30, Color(0.92, 1.0, 1.0, 1.0))
	Luz.onda(e, c + UP * 0.07, 0.3, 3.2, 0.5, Color(0.60, 0.94, 1.0, 1.0))
	Leon.chispas(e, c + UP * 1.0, nn(q, 40), 7.0, Luz.LUZ_AGUA)
	Son.ef("hab_luz", c, 2.0, 1.2)
	Son.ef("hab_viento", c, 1.0, 1.2)
	var a := Kit.animado(q, c, dur)
	Luz.soltar_en(a, UP * 0.9, {"tex": "destello", "tapa": 0.25, "n": nn(q, 70), "vida": 0.8, "dura": dur, "color": Luz.LUZ_AGUA, "tam": [0.10, 0.28], "forma": "esfera", "r": 0.6, "vel": [0.1, 0.7]})
	if not con_vivo(q):
		return
	var m := A.de_luz(Color(0.50, 0.92, 1.0), Color(1.0, 1.0, 1.0), 0.97, 0.90)
	m.set_shader_parameter("cuerpo", 0.60)
	m.set_shader_parameter("realce", 1.9)
	var s: Node3D = q.vivo.silueta(m)
	a.add_child(s)
	var suyas := {}
	for k: int in q.vivo._mallas.size():
		for mi: MeshInstance3D in q.vivo._mallas[k].values():
			suyas[mi] = mi.layers
			mi.layers = 0
	var cin := []
	var de := ["Cabeza", "ManoD", "ManoI", "Pecho", "Cadera"]
	for i in (5 if cal(q) < 2 else 2):
		cin.append(Luz.cinta(e, false, 0.55, 0.20 + 0.05 * (i % 2), Color(0.45, 0.88, 1.0, 0.85)))
	a.paso = func(_k: Kit.Animado, _f: float, _dt: float) -> void:
		if not con_vivo(q):
			return
		q.vivo.acomoda(s, q.global_position, 1.0)
		for i in cin.size():
			if is_instance_valid(cin[i]):
				cin[i].agregar(q.vivo.lugar(de[i]).origin)
	a.paso.call(a, 0.0, 0.0)
	a.tree_exiting.connect(func() -> void:
		for mi in suyas:
			if is_instance_valid(mi):
				mi.layers = suyas[mi]
		suelta_cintas(cin))


# ------------------------------------------------------------------ golpe básico

static func es_el(q) -> bool:
	return A.con_clase(q, "chaman")


## Lo que tira con el golpe normal: del farol del tótem, o de la palma si lo tiene plantado, y del elemento de la última habilidad que usó. Devuelve lo que tarda.
static func basico(e: Node, q: Node3D, desde: Vector3, hasta: Vector3, rapidez: float, brillo: Array, al_llegar: Callable, elemento: String) -> float:
	var elem: String = {"agua": "agua", "fuego": "fuego", "naturaleza": "tierra", "electrico": "rayo", "oscuridad": "sombra"}.get(elemento, "")
	if elem == "":
		return -1.0
	var de := farol(q)
	var t := maxf(0.05, desde.distance_to(hasta) / rapidez)          # el daño entra cuando siempre: solo cambia cómo se ve
	var col: Color = COL[elem][0]
	var bor: Color = COL[elem][1]
	var raro: Color = brillo[0] if not brillo.is_empty() else bor
	Luz.destello(e, de, 0.9, 0.18, Color(bor, 1.0))
	if elem == "rayo":
		_en(e, maxf(0.0, t - 0.06), func() -> void: rayo(e, de, hasta, 0.20, 0.045))
	else:
		var lado := (hasta - de).cross(UP).normalized()
		var n := Kit.animado(e, de, t)
		var cin := [Luz.cinta(e, elem == "fuego", 0.22, 0.20, Color(col, 0.95)), Luz.cinta(e, false, 0.16, 0.07, Color(raro, 1.0))]
		if elem == "tierra":
			var pi := Leon.pieza("Piedra%d" % (randi() % 3))
			pi.scale = Vector3.ONE * 0.46
			n.add_child(pi)
		elif elem == "agua":
			var go := A.pieza("Gota", A.de_luz(COL["agua"][0], COL["agua"][1], 1.0, 0.9))
			go.scale = Vector3.ONE * 2.4
			go.rotation.x = PI * 0.5
			n.add_child(go)
		Luz.soltar_en(n, Vector3.ZERO, {"tex": {"agua": "gotita", "fuego": "llama", "tierra": "humo", "sombra": "suave"}[elem], "tapa": {"agua": 1.0, "fuego": 0.8, "tierra": 0.9, "sombra": 0.6}[elem], "n": nn(q, 20), "vida": 0.34,
				"dura": maxf(0.05, t - 0.04), "color": {"agua": Luz.GOTA, "fuego": Luz.FUEGO, "tierra": Luz.POLVO, "sombra": [[0.0, Color(col, 0.0)], [0.2, Color(col, 0.9)], [1.0, Color(0.25, 0.0, 0.3, 0.0)]]}[elem],
				"tam": [0.07, 0.13] if elem == "agua" else [0.20, 0.42], "forma": "esfera", "r": 0.10, "vel": [0.1, 0.5]})
		n.paso = func(k: Kit.Animado, f: float, _dt: float) -> void:
			k.global_position = de.lerp(hasta, f) + UP * 0.35 * sin(PI * f) + lado * (0.28 * sin(f * TAU) if elem == "sombra" else 0.0)
			if elem == "tierra":
				k.rotation += Vector3(0.25, 0.1, 0.0)
			elif (hasta - de).length() > 0.1:
				k.basis = mira(hasta - de)
			for c in cin:
				if is_instance_valid(c):
					c.agregar(k.global_position)
		n.tree_exiting.connect(func() -> void: suelta_cintas(cin))
	var ca := cal(q)
	_en(e, t, func() -> void: _llega_basico(e, ca, hasta, elem))
	e.get_tree().create_timer(t).timeout.connect(func() -> void:
		if al_llegar.is_valid():
			al_llegar.call())
	return t


static func _llega_basico(e: Node, q, p: Vector3, elem: String) -> void:
	Luz.destello(e, p, 1.3, 0.2, Color(COL[elem][1], 1.0))
	match elem:
		"agua":
			A.salpica(e, p - UP * 0.3, 0.38, maxi(2, cal(q)), false)
		"fuego":
			Luz.soltar(e, p, {"tex": "llama", "n": nn(q, 14), "vida": 0.4, "color": Luz.FUEGO, "tam": [0.2, 0.5], "curva": "llama", "forma": "esfera", "r": 0.15, "afuera": true, "alza": 0.5, "vel": [0.8, 2.2], "freno": 2.0})
		"tierra":
			Leon.piedras(e, p, nn(q, 6), 3.0, 0.11)
		"rayo":
			Leon.chispas(e, p, nn(q, 12), 5.5, CHISPA_RAYO)
		"sombra":
			Leon.chispas(e, p, nn(q, 10), 4.0, [[0.0, Color(1.0, 0.92, 1.0, 1.0)], [0.4, Color(1.0, 0.48, 0.96, 1.0)], [1.0, Color(0.6, 0.05, 0.7, 0.0)]])
