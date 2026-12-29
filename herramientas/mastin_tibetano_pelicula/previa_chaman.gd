extends RefCounted
## Cómo se jugaría el Chamán nuevo, solo para mostrarlo en video: el tótem que va y vuelve, los animales de luz y los elementos que reaccionan. Nada de esto está en el juego.
## Lo llama peli.gd con la orden "previa": [segundo, "previa", qué, …]. Los animales los hace herramientas/chaman_animales.py.

const A := preload("res://juego3d/habilidades/ayudas_mastin.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Montana := preload("res://juego3d/habilidades/recetas_montana.gd")
const Kit := preload("res://juego3d/habilidades/kit.gd")
const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")
const ANIMAL := "res://arte3d/vivos/espiritus/%s.glb"
const UP := Vector3.UP
const R := 3.1                                                    # hasta dónde llega el tótem
const COL := {"agua": [Color(0.16, 0.56, 1.0), Color(0.80, 0.96, 1.0)], "fuego": [Color(1.0, 0.33, 0.06), Color(1.0, 0.86, 0.42)],
	"tierra": [Color(0.86, 0.55, 0.20), Color(1.0, 0.90, 0.62)], "rayo": [Color(1.0, 0.80, 0.10), Color(1.0, 0.98, 0.74)], "sombra": [Color(0.80, 0.16, 0.72), Color(1.0, 0.72, 0.98)]}
const RAMPA := {"agua": [[0.0, Color(0.7, 0.94, 1.0, 0.0)], [0.12, Color(0.55, 0.86, 1.0, 1.0)], [1.0, Color(0.10, 0.45, 1.0, 0.0)]], "rayo": [[0.0, Color(1.0, 1.0, 0.9, 1.0)], [0.4, Color(1.0, 0.88, 0.25, 1.0)], [1.0, Color(1.0, 0.6, 0.0, 0.0)]]}

static var totem: Kit.Animado = null
static var gira: Node3D = null
static var aura: Node3D = null
static var lugar := Vector3.ZERO
static var elem := ""
static var atados := []                                            # los del Hilo maldito: lo que le pasa a uno les pasa a todos


static func haz(p, c: Array) -> void:
	match str(c[2]):
		"planta": planta(p, str(c[3]), float(c[4]), float(c[5]) if c.size() > 5 else 0.0)
		"cambia": pon(p, str(c[3]))
		"vuelve": vuelve(p, c.size() > 3 and c[3], str(c[4]) if c.size() > 4 else "")
		"aguila": aguila(p, _punto(p, c), str(c[4]) if c.size() > 4 else "")
		"zorro": zorro(p, str(c[4]) if c.size() > 4 else "")
		"yak": yak(p, str(c[4]) if c.size() > 4 else "")
		"ballena": ballena(p, _punto(p, c), str(c[4]) if c.size() > 4 else "")
		"estampida": estampida(p)
		"hilo": hilo(p, float(c[3]))
		"pelea": p.j.vivo._pelea_hasta = p.j.vivo._reloj + float(c[3])
		"guarda": _guarda(p)
		_: load("res://herramientas/mastin_tibetano_pelicula/previa_chaman_b.gd").haz(p, c)      # las que se mostraron después


static func _punto(p, c: Array) -> Vector3:                      # "totem" o el nombre de un bicho
	if c.size() < 4 or str(c[3]) == "totem":
		return lugar
	return p.bichos[str(c[3])].global_position


static func _en(p, s: float, f: Callable) -> void:
	p.get_tree().create_timer(maxf(0.001, s)).timeout.connect(f)


static func _todos(p, r := 6.0) -> Array:
	return p.bichos.values().filter(func(b) -> bool: return is_instance_valid(b) and (b as Node3D).global_position.distance_to(lugar) < r)


static func _suelo(p, q: Vector3) -> Vector3:
	return Vector3(q.x, p.w.mundo.centro_celda(Vector2i(floori(q.x), floori(q.z))).y, q.z)


static func _farol() -> Vector3:
	return lugar + UP * 1.95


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

	func _init(desde: Callable, hasta: Callable, segundos: float, ancho: float, c: Color) -> void:
		de = desde
		a = hasta
		dur = segundos
		grueso = ancho
		color = c
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.disable_fog = true
		material_override = m
		mesh = im
		top_level = true
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	func _ready() -> void:
		global_transform = Transform3D.IDENTITY

	func _quiebra(x: Vector3, y: Vector3, n: int, amplio: float) -> PackedVector3Array:
		var o := PackedVector3Array()
		var d := (y - x)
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
	e.add_child(Rayo.new(func() -> Vector3: return Leon._pecho_de(a) if is_instance_valid(a) else Vector3.ZERO, func() -> Vector3: return Leon._pecho_de(b) if is_instance_valid(b) else Vector3.ZERO, dur, ancho, Color(1.0, 0.84, 0.20)))


# ------------------------------------------------------------------ el tótem

static func planta(p, e: String, lejos: float, grados: float) -> void:
	var j: Node3D = p.j
	var an: float = j._angulo + deg_to_rad(grados)
	var c := _suelo(p, j.global_position + Vector3(sin(an), 0, cos(an)) * lejos)
	lugar = c
	var k0 := A.porte(j)
	var de: Vector3 = j.vivo.lugar("Mandoble").origin
	var parado := Node3D.new()
	parado.transform = j.vivo.parada().scaled(Vector3.ONE * 1.08 * k0)
	parado.add_child(j.vivo.suelta(["Mandoble", "FarolT"]))
	_tapa_mano(j, true)
	var g := Node3D.new()
	g.add_child(parado)
	gira = g
	var a := Kit.animado(p.w, de, 999.0)
	a.add_child(g)
	totem = a
	var ojo: Vector3 = p.libre.global_position - c
	var mira := atan2(ojo.x, ojo.z)                              # las caras miran a la cámara
	Son.ef("lanzar_totem", de)
	var cae := [false]
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		var u := minf(1.0, n.t / 0.34)
		if u < 1.0:
			n.global_position = de.lerp(c, u) + UP * 1.9 * sin(PI * u)
			g.rotation = Vector3(TAU * u, mira, 0)
			return
		var s := n.t - 0.34
		if not cae[0]:
			cae[0] = true
			Leon.polvo(p.w, c, 0.9, 14, 0.4, 0.6)
			Leon.piedras(p.w, c, 7, 3.6, 0.13)
			Leon.grietas(p.w, c, 1.0, 7, Color(COL[e][0], 1.0), 1.4)
			Son.ef("mt_totem", c)
			pon(p, e)
		var q := exp(-s * 6.0)
		n.global_position = c
		g.rotation = Vector3(0.13 * q * sin(s * 34.0), mira + 0.05 * sin(s * 1.3), 0.13 * q * cos(s * 31.0))
		g.scale = Vector3(1.0 + 0.10 * q, 1.0 - 0.10 * q, 1.0 + 0.10 * q)


static func _tapa_mano(j: Node3D, si: bool) -> void:
	j.vivo.esconder("Mandoble", 999.0 if si else 0.0)


## Le pone el elemento: el círculo, la luz del farol y lo que sale del suelo. Llamado otra vez, lo cambia ahí mismo.
static func pon(p, e: String) -> void:
	if e != "agua":
		_seca_todos(p)
	var w: Node = p.w
	var c := lugar
	if is_instance_valid(aura):
		aura.queue_free()
	elem = e
	aura = Node3D.new()
	w.add_child(aura)
	var col: Color = COL[e][0]
	var bor: Color = COL[e][1]
	Luz.marca(aura, c + UP * 0.06, R, 90.0, Color(col, 0.95), "runas", 0.14)
	Luz.marca(aura, c + UP * 0.05, R * 1.03, 90.0, Color(col, 0.85), "anillo", 0.0)
	Luz.onda(w, c + UP * 0.08, 0.4, R * 1.15, 0.5, Color(bor, 1.0))
	Luz.destello(w, _farol(), 2.6, 0.40, Color(bor, 1.0))
	Luz.destello(w, _farol(), 2.0, 0.55, Color(col, 0.9), "suave")
	Luz.relampago(w, _farol(), col, 3.0, 6.0, 0.6)
	Luz.soltar(aura, _farol(), {"tex": "suave", "tapa": 0.2, "n": 6, "vida": 0.7, "dura": -1.0, "color": [[0.0, Color(col, 0.0)], [0.5, Color(col, 0.55)], [1.0, Color(col, 0.0)]], "tam": [0.7, 1.1], "forma": "punto", "vel": [0.0, 0.05]})
	match e:
		"agua":
			Luz.mancha(aura, c + UP * 0.02, R * 0.98, 90.0, Color(0.03, 0.16, 0.42, 0.55))
			Luz.soltar(aura, c + UP * 0.1, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": 46, "vida": 0.75, "dura": -1.0, "color": Luz.GOTA, "tam": [0.05, 0.11], "forma": "anillo", "r": R * 0.92, "hueco": 0.0, "dir": UP, "abre": 14.0, "vel": [1.6, 3.0], "grav": Vector3(0, -7, 0)})
			A.salpica(w, c, 0.8, 0)
			Son.ef("hab_agua", c)
			for b in _todos(p, R + 0.4):
				_moja(p, b)
		"fuego":
			Luz.mancha(aura, c + UP * 0.02, R * 0.95, 90.0, Color(0.30, 0.06, 0.02, 0.35))
			Luz.soltar(aura, c + UP * 0.12, {"tex": "llama", "n": 34, "vida": 0.55, "dura": -1.0, "color": Luz.FUEGO, "tam": [0.24, 0.52], "curva": "llama", "forma": "anillo", "r": 0.42, "hueco": 0.6, "dir": UP, "abre": 10.0, "vel": [0.7, 1.7]})
			Luz.soltar(aura, c + UP * 0.10, {"tex": "llama", "n": 46, "vida": 0.50, "dura": -1.0, "color": Luz.FUEGO, "tam": [0.14, 0.32], "curva": "llama", "forma": "anillo", "r": R * 0.99, "hueco": 0.97, "dir": UP, "abre": 8.0, "vel": [0.4, 1.0]})
			Luz.soltar(aura, c + UP * 0.2, {"tex": "chispa", "tapa": 0.25, "n": 26, "vida": 1.3, "dura": -1.0, "color": Luz.CHISPA, "tam": [0.05, 0.10], "forma": "anillo", "r": R * 0.9, "hueco": 0.0, "dir": UP, "abre": 20.0, "vel": [0.7, 1.9]})
			Son.ef("hab_fuego", c)
		"tierra":
			Luz.mancha(aura, c + UP * 0.02, R * 0.95, 90.0, Color(0.24, 0.13, 0.04, 0.42))
			for k in 3:
				Leon.muchas(aura, c, "Piedra%d" % k, 3, 90.0, func(i: int, t: float) -> Transform3D:
					var a := TAU * (i / 3.0 + k / 9.0) + t * 1.1
					var s := 0.52 * minf(1.0, t / 0.35)
					return Transform3D(Basis(Vector3(1, 2, 1).normalized(), t * 1.6 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), Vector3(cos(a) * 0.95, 0.75 + 0.22 * sin(t * 2.0 + i * 2.1 + k), sin(a) * 0.95)))
			Leon.grietas(aura, c, R * 0.9, 11, Color(1.0, 0.62, 0.22, 0.9), 88.0)
			Luz.soltar(aura, c + UP * 0.1, {"tex": "humo", "tapa": 0.9, "n": 14, "vida": 1.2, "dura": -1.0, "color": Luz.POLVO, "tam": [0.4, 0.8], "curva": "crece", "forma": "anillo", "r": R * 0.9, "hueco": 0.4, "dir": UP, "abre": 20.0, "vel": [0.2, 0.6]})
			Son.ef("hab_tierra", c)
		"rayo":
			Luz.mancha(aura, c + UP * 0.02, R * 0.95, 90.0, Color(0.20, 0.16, 0.02, 0.30))
			var n := Kit.animado(aura, c + UP * 3.0, 90.0)
			var nube := A.pieza("NubeN")
			n.add_child(nube)
			var prox := [0.25]
			n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
				nube.scale = Vector3(1.0, 0.8, 1.0) * maxf(0.001, 0.98 * minf(1.0, x.t / 0.3) * (1.0 + 0.04 * sin(x.t * 3.0)))
				if x.t > float(prox[0]):
					prox[0] = x.t + randf_range(0.22, 0.45)
					var g := randf() * TAU
					rayo(w, c + UP * 3.0, c + Vector3(cos(g), 0, sin(g)) * randf_range(0.6, R * 0.8), 0.14, 0.028)
			Son.ef("hab_electricidad", c)


static func _moja(p, b: Node3D) -> void:
	if b.has_node("Mojado"):
		return
	var n := Kit.animado(b, b.global_position, 60.0)
	n.name = "Mojado"
	var alto: float = Leon._pecho_de(b, 1.0).y - b.global_position.y + 0.55
	var gota := A.pieza("Gota", A.de_luz(COL["agua"][0], COL["agua"][1], 1.0, 0.9))
	n.add_child(gota)
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var s := minf(1.0, x.t / 0.18)
		gota.position = UP * (alto + 0.07 * sin(x.t * 4.0))
		gota.scale = Vector3.ONE * maxf(0.001, 2.1 * s)
		gota.rotation.y = x.t * 1.5
	Luz.soltar(n, b.global_position + UP * alto * 0.6, {"tex": "gotita", "tapa": 1.0, "larga": 1.8, "n": 12, "vida": 0.45, "dura": -1.0, "color": Luz.GOTA, "tam": [0.05, 0.10], "forma": "esfera", "r": 0.32, "dir": -UP, "abre": 10.0, "vel": [0.6, 1.4], "grav": Vector3(0, -5, 0)})
	A.salpica(p.w, b.global_position + UP * 0.3, 0.35, 0, false)


static func _seca(b: Node3D) -> void:
	if b.has_node("Mojado"):
		b.get_node("Mojado").queue_free()


static func _seca_todos(p) -> void:
	for b in p.bichos.values():
		if is_instance_valid(b):
			_seca(b)


## Lo llama de vuelta. arrastra: se trae a los que encuentra en el camino. deja: qué estado les queda.
static func vuelve(p, arrastra: bool, deja := "") -> void:
	if not is_instance_valid(totem):
		return
	var j: Node3D = p.j
	var a := totem
	var g := gira
	var c := lugar
	var e := elem
	var col: Color = COL[e][0]
	if is_instance_valid(aura):
		aura.queue_free()
	Luz.onda(p.w, c + UP * 0.08, R, 0.3, 0.35, Color(col, 0.9))
	Leon.polvo(p.w, c, 0.9, 12, 0.5, 0.6)
	Son.ef("mt_vuela", c)
	_seca_todos(p)
	var d := (j.global_position - c)
	d.y = 0.0
	var largo := d.length()
	d = d.normalized()
	var cinta: Node = Luz.cinta(p.w, e == "fuego", 0.55, 0.36, Color(col, 0.95))
	var cinta2: Node = Luz.cinta(p.w, false, 0.22, 0.10, Color(COL[e][1], 1.0))
	var cintas := [cinta, cinta2]
	var sube := 0.16
	var vuela := 0.78
	var lista := []
	for b: Node3D in _todos(p):
		var q := b.global_position - c
		q.y = 0.0
		var x := q.dot(d)                                        # a cuánto del camino está, y a qué lado
		lista.append({"b": b, "de": b.global_position, "t": sube + vuela * clampf(x / largo, 0.02, 0.9) * 0.9, "ya": false})
	var lado := Vector3(d.z, 0, -d.x)
	var hecho := [false]
	a.t = 0.0
	a.dur = sube + vuela + 0.45
	a.paso = func(n: Kit.Animado, _f: float, dt: float) -> void:
		var t := n.t
		if t < sube:
			var s := t / sube
			n.global_position = c + UP * 0.9 * s * s
			g.rotation.z += dt * 6.0
		elif t < sube + vuela:
			var u := (t - sube) / vuela
			var u2 := pow(u, 1.35)
			var mano: Vector3 = j.vivo.lugar("ManoI").origin
			n.global_position = (c + UP * 0.9).lerp(mano, u2) + UP * 0.25 * sin(PI * u)
			g.basis = Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, t * 26.0) * Basis(Vector3.BACK, 0.0)
			for k in cintas:
				if is_instance_valid(k):
					k.agregar(n.global_position + UP * 0.25)
		elif not hecho[0]:
			hecho[0] = true
			g.visible = false
			for k in cintas:
				if is_instance_valid(k):
					k.sigue = false
			_tapa_mano(j, false)
			var m: Vector3 = j.vivo.lugar("ManoI").origin
			Luz.destello(p.w, m, 1.8, 0.25, Color(COL[e][1], 1.0))
			Son.ef("mt_toc", m)
		var i := 0
		for q in lista:
			var b: Node3D = q["b"]
			if not is_instance_valid(b):
				continue
			if not q["ya"] and t >= float(q["t"]):
				q["ya"] = true
				var pe := Leon._pecho_de(b)
				Luz.destello(p.w, pe, 1.5, 0.22, Color(COL[e][1], 1.0))
				Leon.chispas(p.w, pe, 10, 5.0, Luz.CHISPA)
				Son.ef("impacto_contundente", pe, -4.0)
				b.recibir_golpe(7)
				if deja != "":
					Estados.de(b).aplicar(deja, 2.6)
			if q["ya"] and arrastra:                              # colgado del tótem, hasta quedar delante de él
				var fin := sube + vuela + 0.12
				var f := clampf((t - float(q["t"])) / (fin - float(q["t"])), 0.0, 1.0)
				var meta := j.global_position - d * (2.0 + 0.35 * (i % 2)) + lado * (i - (lista.size() - 1) * 0.5) * 0.85
				var de: Vector3 = q["de"]
				var z := de.lerp(meta, f * f * (3.0 - 2.0 * f))
				b.global_position = _suelo(p, z) + UP * 0.10 * sin(PI * f)
				if randf() < 0.5 and f < 0.95:
					Leon.polvo(p.w, b.global_position, 0.25, 2, 0.25, 0.4)
			i += 1
	totem = null
	elem = ""


## Al empezar cada escena: todo guardado y el tótem en la mano.
static func _guarda(p) -> void:
	for q in [totem, aura]:
		if is_instance_valid(q):
			q.queue_free()
	totem = null
	aura = null
	elem = ""
	atados = []
	_seca_todos(p)
	_tapa_mano(p.j, false)


# ------------------------------------------------------------------ los animales

static func animal(p, nombre: String, e: String, esc: float, clip: String) -> Dictionary:
	var g := (load(ANIMAL % nombre) as PackedScene).instantiate() as Node3D
	var m := A.de_luz(Color(0.70, 0.36, 0.12) if e == "tierra" else (COL[e][0] as Color).lerp(COL[e][1], 0.22), COL[e][1], 0.94, 0.72 if e == "tierra" else 0.50)
	m.set_shader_parameter("cuerpo", 0.88 if e == "tierra" else 0.62)
	m.set_shader_parameter("realce", 1.15 if e == "tierra" else 1.0)
	var ojos := StandardMaterial3D.new()
	ojos.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ojos.albedo_color = Color(1, 1, 1)
	for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.lod_bias = 128.0
		for i in mi.mesh.get_surface_count():
			var mt := mi.mesh.surface_get_material(i)
			mi.set_surface_override_material(i, ojos if mt != null and mt.resource_name == "Ojo" else m)
	g.scale = Vector3.ONE * esc
	var ap := g.find_child("AnimationPlayer", true, false) as AnimationPlayer
	for n in ap.get_animation_list():
		if n in ["Corre", "Vuela", "Picada", "Nada"]:
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	ap.play(clip)
	return {"n": g, "ap": ap, "m": m}


static func _mira(d: Vector3) -> Basis:
	return Basis.looking_at(d.normalized(), UP if absf(d.normalized().y) < 0.97 else Vector3.RIGHT, true)


static func _deshace(m: ShaderMaterial, f: float) -> void:
	m.set_shader_parameter("abre", clampf(f, 0.0, 1.0))


## Baja del cielo en picada, frena con las alas abiertas y se deshace. reac: qué pasa cuando cae.
static func aguila(p, c: Vector3, reac: String, esc := 1.55, pega := true) -> void:
	var d := A.frente(p.j)
	var q := animal(p, "aguila", "rayo", esc, "Picada")
	var ini: Vector3 = p.j.global_position - d * 3.0 + UP * 9.0
	var fin := c + UP * 1.25
	var n := Kit.animado(p.w, ini, 1.45)
	n.add_child(q["n"])
	var pasa := [false, ini]
	var baja := 0.52
	var cin := [Luz.cinta(p.w, false, 0.30, 0.16, Color(COL["rayo"][0], 0.9)), Luz.cinta(p.w, false, 0.30, 0.16, Color(COL["rayo"][0], 0.9))]
	Son.ef("hab_viento", ini, 0.0, 1.25)
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var t := x.t
		if t < baja:
			var u := pow(t / baja, 1.45)
			var pos := ini.lerp(fin, u) + UP * (-2.2 * sin(PI * u)) + d * 0.8 * sin(PI * u)
			var v: Vector3 = pos - (pasa[1] as Vector3)
			pasa[1] = pos
			x.global_position = pos
			if v.length() > 0.01:
				x.basis = _mira(v)
			for k in 2:
				if is_instance_valid(cin[k]):
					cin[k].agregar(x.global_transform * (Vector3([1.15, -1.15][k], 0.05, -0.55) * esc))
			return
		if not pasa[0]:
			pasa[0] = true
			(q["ap"] as AnimationPlayer).play("Frena")
			x.basis = _mira(d)
			for k in cin:
				if is_instance_valid(k):
					k.sigue = false
			if pega:
				rayo(p.w, c + UP * 9.0 - d * 0.8, c, 0.34, 0.085)
				Luz.destello(p.w, c + UP * 0.6, 4.2, 0.24, Color(1.0, 0.98, 0.80, 1.0))
				Luz.relampago(p.w, c + UP * 1.5, Color(1.0, 0.88, 0.40), 5.0, 9.0, 0.35)
				Luz.onda(p.w, c + UP * 0.08, 0.3, 2.6, 0.4, Color(COL["rayo"][0], 1.0))
				Leon.chispas(p.w, c + UP * 0.4, 30, 8.0, RAMPA["rayo"])
				Son.ef("valkiria_rayo", c, 2.0)
			if reac != "":
				_en(p, 0.10, func() -> void: reaccion(p, reac))
		var s := t - baja
		x.global_position = fin + UP * (0.35 * minf(1.0, s / 0.25) + 0.9 * maxf(0.0, s - 0.45))
		_deshace(q["m"], (s - 0.26) / 0.40)


## Va de un enemigo a otro, a saltos, y los deja ardiendo.
static func zorro(p, reac: String, esc := 1.55) -> void:
	var j: Node3D = p.j
	var d := A.frente(j)
	var q := animal(p, "zorro", "fuego", esc, "Corre")
	var pts: Array = [j.global_position + d * 0.9]
	var bs := _todos(p)
	bs.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.distance_to(pts[0]) < b.global_position.distance_to(pts[0]))
	for b: Node3D in bs.slice(0, 3):
		pts.append(b.global_position)
	pts.append(_suelo(p, (pts[-1] as Vector3) + ((pts[-1] as Vector3) - (pts[-2] as Vector3)).normalized() * 3.0))
	var lar := [0.0]
	for i in range(1, pts.size()):
		lar.append(float(lar[-1]) + (pts[i] as Vector3).distance_to(pts[i - 1]))
	var rap := 9.5
	var total: float = lar[-1] / rap
	var n := Kit.animado(p.w, pts[0], total + 0.05)
	n.add_child(q["n"])
	var cin: Node = Luz.cinta(p.w, true, 0.45, 0.34, Color(1.0, 0.35, 0.06, 0.9))
	var ref := [cin, 1]
	Luz.soltar_en(n, UP * 0.5, {"tex": "llama", "n": 60, "vida": 0.42, "dura": total, "color": Luz.FUEGO, "tam": [0.20, 0.50], "curva": "llama", "forma": "esfera", "r": 0.35, "dir": UP, "abre": 40.0, "vel": [0.3, 1.2]})
	Son.ef("hab_fuego", pts[0])
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var s := x.t * rap
		var i := 1
		while i < pts.size() - 1 and s > float(lar[i]):
			i += 1
		var u := clampf((s - float(lar[i - 1])) / maxf(0.01, float(lar[i]) - float(lar[i - 1])), 0.0, 1.0)
		var a: Vector3 = pts[i - 1]
		var b: Vector3 = pts[i]
		x.global_position = a.lerp(b, u) + UP * 0.85 * sin(PI * u)
		var v := (b - a).normalized()
		v.y = 0.55 * cos(PI * u)
		x.basis = _mira(v)
		(q["n"] as Node3D).scale = Vector3.ONE * esc * minf(1.0, 0.25 + x.t / 0.16)
		if is_instance_valid(ref[0]):
			ref[0].agregar(x.global_position + UP * 0.6)
		while int(ref[1]) < i and int(ref[1]) < pts.size() - 1:
			var c: Vector3 = pts[int(ref[1])]
			ref[1] = int(ref[1]) + 1
			Luz.destello(p.w, c + UP * 0.5, 2.0, 0.22, Color(1.0, 0.8, 0.45, 1.0))
			Luz.soltar(p.w, c + UP * 0.3, {"tex": "llama", "n": 26, "vida": 0.5, "color": Luz.FUEGO, "tam": [0.3, 0.7], "curva": "llama", "forma": "esfera", "r": 0.3, "afuera": true, "alza": 0.8, "vel": [1.0, 2.8], "freno": 2.0})
			var o: Node3D = bs[int(ref[1]) - 2]
			if is_instance_valid(o):
				o.recibir_golpe(8)
				Estados.de(o).aplicar("quemado", 3.0, 6.0)
		_deshace(q["m"], (x.t - total + 0.22) / 0.22)
	n.tree_exiting.connect(func() -> void:
		if is_instance_valid(ref[0]):
			ref[0].sigue = false)
	if reac != "":
		_en(p, float(lar[1]) / rap + 0.05, func() -> void: reaccion(p, reac))


## Embiste derecho y se los lleva por delante.
static func yak(p, reac: String, esc := 1.25) -> void:
	var j: Node3D = p.j
	var d := A.frente(j)
	var q := animal(p, "yak", "tierra", esc, "Corre")
	var de: Vector3 = j.global_position + d * 1.0
	var rap := 9.0
	var total := 1.25
	var n := Kit.animado(p.w, de, total)
	n.add_child(q["n"])
	n.basis = _mira(d)
	Son.ef("mt_alud", de)
	Luz.soltar_en(n, UP * 0.2, {"tex": "humo", "tapa": 0.9, "n": 50, "vida": 0.8, "dura": total, "color": Luz.POLVO, "tam": [0.6, 1.3], "curva": "crece", "forma": "caja", "caja": Vector3(0.6, 0.1, 0.8), "dir": UP, "abre": 50.0, "vel": [0.4, 1.4]})
	var ya := {}
	var paso := [0.0]
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var pos := _suelo(p, de + d * rap * x.t)
		x.global_position = pos
		(q["n"] as Node3D).scale = Vector3.ONE * esc * minf(1.0, 0.25 + x.t / 0.18)
		if x.t > float(paso[0]):
			paso[0] = x.t + 0.10
			Leon.piedras(p.w, pos, 3, 3.2, 0.15)
		for b: Node3D in _todos(p):
			if not ya.has(b) and b.global_position.distance_to(pos + d * 0.9) < 1.5:
				ya[b] = true
				Luz.destello(p.w, Leon._pecho_de(b), 1.8, 0.22, Color(1.0, 0.9, 0.65, 1.0))
				Son.ef("impacto_contundente", pos)
				b.recibir_golpe(9)
		_deshace(q["m"], (x.t - total + 0.28) / 0.28)
	if reac != "":
		_en(p, (lugar - de).dot(d) / rap, func() -> void: reaccion(p, reac))


## Sale del suelo como si fuera el mar, y cae encima.
static func ballena(p, c: Vector3, reac: String, esc := 1.05) -> void:
	var d := A.frente(p.j)
	var q := animal(p, "ballena", "agua", esc, "Salta")
	var de := _suelo(p, c - d * 3.4)
	var salta := 1.15
	var n := Kit.animado(p.w, de - UP * 3.0, salta + 0.55)
	n.add_child(q["n"])
	(q["ap"] as AnimationPlayer).speed_scale = 1.5 / salta
	Luz.mancha(p.w, de + UP * 0.02, 1.7, 1.5, Color(0.03, 0.16, 0.42, 0.6))
	Luz.onda(p.w, de + UP * 0.07, 0.4, 2.4, 0.6, Color(0.6, 0.92, 1.0, 1.0))
	A.salpica(p.w, de, 1.3, 0)
	Son.ef("mt_rio", de)
	var ya := [false, de]
	Luz.soltar_en(n, Vector3.ZERO, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": 90, "vida": 0.7, "dura": salta, "color": Luz.GOTA, "tam": [0.06, 0.16], "forma": "caja", "caja": Vector3(0.7, 0.4, 1.4), "dir": -UP, "abre": 40.0, "vel": [0.3, 1.6], "grav": Vector3(0, -8, 0)})
	n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
		var u := x.t / salta
		var pos := de.lerp(c + d * 0.4, u) + UP * (-2.2 + 6.4 * sin(PI * minf(1.0, u * 0.98 + 0.02)))
		var v: Vector3 = pos - (ya[1] as Vector3)
		ya[1] = pos
		x.global_position = pos
		if v.length() > 0.005:
			x.basis = _mira(v)
		if u >= 0.86 and not ya[0]:
			ya[0] = true
			for k in 3:
				A.salpica(p.w, c + Vector3(randf() - 0.5, 0, randf() - 0.5) * 1.6, 1.9 - 0.4 * k, 0)
			Luz.onda(p.w, c + UP * 0.08, 0.5, 4.2, 0.6, Color(0.6, 0.92, 1.0, 1.0))
			Luz.onda(p.w, c + UP * 0.07, 0.2, 3.0, 0.8, Color(1, 1, 1, 0.9))
			Son.ef("tirano_marea", c)
			for b: Node3D in _todos(p):
				b.recibir_golpe(9)
				_moja(p, b)
			if reac != "":
				_en(p, 0.12, func() -> void: reaccion(p, reac))
		_deshace(q["m"], (u - 0.90) / 0.22)


## Pasan los cuatro juntos y se llevan todo.
static func estampida(p) -> void:
	var j: Node3D = p.j
	var d := A.frente(j)
	var l := Vector3(d.z, 0, -d.x)
	var total := 2.3
	var rap := 9.5
	var L := [["yak", "tierra", 1.35, "Corre", 1.75, 0.0, 0.0], ["zorro", "fuego", 1.40, "Corre", -1.9, 0.0, 2.6], ["ballena", "agua", 1.05, "Nada", -0.4, 3.1, -1.4], ["aguila", "rayo", 1.7, "Vuela", 1.5, 4.3, 1.0]]
	var ya := {}
	Son.ef("mt_alud", j.global_position, 3.0)
	Son.ef("mt_aullido", j.global_position)
	for q0 in L:
		var q := animal(p, str(q0[0]), str(q0[1]), float(q0[2]), str(q0[3]))
		var de: Vector3 = j.global_position - d * (7.0 - float(q0[6])) + l * float(q0[4]) + UP * float(q0[5])
		var n := Kit.animado(p.w, de, total)
		n.add_child(q["n"])
		n.basis = _mira(d)
		var cr := Luz.POLVO if q0[1] == "tierra" else Luz.FUEGO if q0[1] == "fuego" else Luz.GOTA if q0[1] == "agua" else RAMPA["rayo"]
		var tx := "humo" if q0[1] == "tierra" else "llama" if q0[1] == "fuego" else "gotita" if q0[1] == "agua" else "chispa"
		Luz.soltar_en(n, UP * (0.3 if float(q0[5]) == 0.0 else 0.0), {"tex": tx, "tapa": 0.9 if tx != "chispa" else 0.25, "n": 80, "vida": 0.6, "dura": total - 0.2, "color": cr, "tam": [0.5, 1.1] if tx == "humo" else [0.25, 0.6] if tx == "llama" else [0.08, 0.20], "curva": "crece" if tx == "humo" else "llama" if tx == "llama" else "baja", "forma": "caja", "caja": Vector3(0.6, 0.25, 1.0), "dir": -d, "abre": 40.0, "vel": [0.4, 2.0], "grav": Vector3(0, -6, 0) if tx == "gotita" else Vector3.ZERO})
		var cinta: Node = Luz.cinta(p.w, q0[1] == "fuego", 0.40, 0.30, Color(COL[q0[1]][0], 0.85))
		var ref := [cinta, 0.0]
		n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
			var pos: Vector3 = de + d * rap * x.t
			var piso := _suelo(p, pos)
			pos.y = piso.y + float(q0[5]) + (0.45 * absf(sin(x.t * 7.0)) if q0[0] == "zorro" else 0.25 * sin(x.t * 3.0) if float(q0[5]) > 0.0 else 0.0)
			x.global_position = pos
			if is_instance_valid(ref[0]):
				ref[0].agregar(pos + UP * 0.7)
			if q0[1] == "rayo" and x.t > float(ref[1]):
				ref[1] = x.t + 0.13
				rayo(p.w, pos, _suelo(p, pos + Vector3(randf() - 0.5, 0, randf() - 0.5) * 2.4), 0.16, 0.045)
			if q0[0] == "yak":
				for b: Node3D in p.bichos.values():
					if is_instance_valid(b) and not ya.has(b) and (b.global_position - pos).dot(d) < 0.8 and (b.global_position - pos).dot(d) > -2.0:
						ya[b] = true
						_revienta(p, b)
			_deshace(q["m"], (x.t - total + 0.30) / 0.30)
		n.tree_exiting.connect(func() -> void:
			if is_instance_valid(ref[0]):
				ref[0].sigue = false)


## Le caen los cuatro elementos a la vez.
static func _revienta(p, b: Node3D) -> void:
	var c := b.global_position
	Estados.de(b).aplicar("elevado", 1.1, 2.4)
	b.recibir_golpe(20)
	Luz.destello(p.w, c + UP * 0.5, 3.4, 0.25, Color(1.0, 0.98, 0.85, 1.0))
	Luz.onda(p.w, c + UP * 0.08, 0.3, 2.4, 0.45, Color(1.0, 0.75, 0.25, 1.0))
	Luz.soltar(p.w, c + UP * 0.3, {"tex": "llama", "n": 26, "vida": 0.55, "color": Luz.FUEGO, "tam": [0.35, 0.8], "curva": "llama", "forma": "esfera", "r": 0.3, "afuera": true, "alza": 0.9, "vel": [1.5, 4.0], "freno": 2.0})
	A.salpica(p.w, c, 0.9, 0)
	Leon.piedras(p.w, c, 8, 5.0, 0.17)
	rayo(p.w, c + UP * 8.0, c, 0.28, 0.09)
	Son.ef("valkiria_rayo", c, -3.0, 1.1)


# ------------------------------------------------------------------ cuando dos elementos se juntan

static func reaccion(p, r: String) -> void:
	var c := lugar
	var w: Node = p.w
	var bs: Array = _todos(p, R + 0.6) if atados.is_empty() else atados.filter(func(b) -> bool: return is_instance_valid(b))
	match r:
		"corriente":                                                # el agua lleva el rayo a todos los mojados
			Luz.onda(w, c + UP * 0.09, 0.4, R * 1.05, 0.45, Color(1.0, 0.95, 0.55, 1.0))
			for k in 6:                                                # corre por el agua, a cada rato por otro lado
				_en(p, 0.34 * k + 0.01, func() -> void:
					for i in 6:
						var g := TAU * i / 6.0 + randf() * 1.0
						rayo(w, c + UP * 0.12, c + UP * 0.10 + Vector3(cos(g), 0, sin(g)) * R * 0.96, 0.40, 0.040)
					Luz.onda(w, c + UP * 0.09, 0.3, R, 0.40, Color(1.0, 0.90, 0.35, 0.8)))
			for i in bs.size():
				var b: Node3D = bs[i]
				Estados.de(b).aplicar("paralizado", 2.3)
				b.recibir_golpe(14)
				Luz.destello(w, Leon._pecho_de(b), 2.4, 0.3, Color(1.0, 0.96, 0.6, 1.0))
				for k in 5:
					_en(p, 0.02 + 0.42 * k, func() -> void:
						var o = bs[(i + 1) % bs.size()]
						if is_instance_valid(b) and is_instance_valid(o):
							rayo_entre(w, b, o, 0.40, 0.085)
							Luz.destello(w, Leon._pecho_de(b), 1.5, 0.25, Color(1.0, 0.95, 0.55, 1.0)))
			for k in 5:
				_en(p, 0.4 * k, func() -> void: Son.ef("hab_electricidad", c, -2.0, 1.0 + 0.08 * k))
		"estallido":                                                # el rayo enciende el fuego: revienta y salen volando
			Luz.destello(w, c + UP * 0.8, 6.5, 0.30, Color(1.0, 0.92, 0.70, 1.0))
			Luz.destello(w, c + UP * 0.8, 5.0, 0.50, Color(1.0, 0.45, 0.10, 0.9), "suave")
			Luz.relampago(w, c + UP, Color(1.0, 0.5, 0.15), 6.0, 10.0, 0.5)
			for k in 2:
				Luz.onda(w, c + UP * (0.08 + 0.02 * k), 0.4, R * (1.2 + 0.35 * k), 0.45 + 0.15 * k, Color(1.0, 0.55 + 0.3 * k, 0.15 + 0.4 * k, 1.0))
			Luz.soltar(w, c + UP * 0.5, {"tex": "llama", "n": 110, "vida": 0.75, "color": Luz.FUEGO, "tam": [0.6, 1.5], "curva": "llama", "forma": "esfera", "r": 0.6, "afuera": true, "alza": 0.7, "vel": [3.0, 8.0], "freno": 4.0})
			Luz.soltar(w, c + UP * 0.6, {"tex": "humo", "tapa": 0.9, "n": 34, "vida": 1.5, "color": Luz.HUMO, "tam": [0.8, 1.9], "curva": "crece", "forma": "esfera", "r": 0.8, "afuera": true, "alza": 1.0, "vel": [1.0, 3.0], "freno": 1.5})
			Leon.chispas(w, c + UP * 0.5, 60, 11.0, Luz.CHISPA)
			Leon.piedras(w, c, 18, 7.5, 0.2)
			Leon.grietas(w, c, R * 0.9, 12, Color(1.0, 0.45, 0.10, 1.0), 2.2)
			Son.ef("mt_cae_cumbre", c, 2.0)
			for b: Node3D in bs:
				Estados.de(b).aplicar("elevado", 1.25, 2.6)
				Estados.de(b).aplicar("empujado", 0.7, 1.7, c)
				b.recibir_golpe(22)
		"iman":                                                     # la piedra se carga y los tira hacia el medio
			for k in 3:
				_en(p, 0.10 * k, func() -> void: Luz.onda(w, c + UP * 0.08, R * 1.1, 0.4, 0.40, Color(1.0, 0.82, 0.25, 1.0)))
			for k in 3:
				Leon.muchas(w, c, "Piedra%d" % k, 5, 1.1, func(i: int, t: float) -> Transform3D:
					var a := TAU * (i / 5.0 + k / 15.0) + t * 5.0
					var u := clampf(t / 0.55, 0.0, 1.0)
					var rr := lerpf(R * 1.05, 0.75, u * u)
					return Transform3D(Basis(Vector3(1, 1, 0).normalized(), t * 9.0 + i) * Basis.from_scale(Vector3.ONE * maxf(0.001, 0.46 * (1.0 - smoothstep(0.85, 1.1, t)))), Vector3(cos(a) * rr, 0.35 + 0.9 * u + 0.12 * k, sin(a) * rr)))
			for k in 8:
				var a0 := TAU * k / 8.0
				A.hilo(w, 0.02 * k, 0.55, func(u: float) -> Vector3:
					var rr := lerpf(R * 1.1, 0.35, u)
					return c + UP * (0.25 + 0.9 * u) + Vector3(cos(a0 + u * 3.4), 0, sin(a0 + u * 3.4)) * rr, 0.25, 0.07, Color(1.0, 0.84, 0.25, 0.95))
			Son.ef("hab_tierra", c, 1.0, 0.85)
			Son.ef("hab_electricidad", c, -3.0, 0.8)
			for i in bs.size():
				var b: Node3D = bs[i]
				var de := b.global_position
				var g := TAU * i / bs.size()
				var meta := _suelo(p, c + Vector3(cos(g), 0, sin(g)) * 0.80)
				var n := Kit.animado(w, de, 0.62)
				n.paso = func(_x: Kit.Animado, f: float, _dt: float) -> void:
					if is_instance_valid(b):
						b.global_position = de.lerp(meta, f * f) + UP * 0.30 * sin(PI * f)
				_en(p, 0.62, func() -> void:
					if is_instance_valid(b):
						Estados.de(b).aplicar("aturdido", 1.4)
						b.recibir_golpe(10))
			_en(p, 0.60, func() -> void:
				Luz.destello(w, c + UP * 0.7, 3.2, 0.25, Color(1.0, 0.95, 0.7, 1.0))
				Leon.polvo(w, c, 1.4, 20, 0.5, 0.8)
				Son.ef("impacto_contundente", c, 2.0))
		"barro":                                                    # la tierra mojada los deja pegados
			Luz.mancha(w, c + UP * 0.03, R * 1.05, 3.2, Color(0.36, 0.20, 0.08, 0.96))
			Luz.mancha(w, c + UP * 0.035, R * 0.8, 3.2, Color(0.46, 0.27, 0.12, 0.80))
			Luz.soltar(w, c + UP * 0.08, {"tex": "burbuja", "tapa": 1.0, "n": 34, "vida": 0.7, "dura": 2.2, "color": [[0.0, Color(0.42, 0.25, 0.10, 0.0)], [0.2, Color(0.42, 0.25, 0.10, 1.0)], [0.9, Color(0.50, 0.30, 0.13, 1.0)], [1.0, Color(0.5, 0.3, 0.13, 0.0)]], "tam": [0.15, 0.42], "curva": "crece", "forma": "anillo", "r": R * 0.95, "hueco": 0.0, "dir": UP, "abre": 6.0, "vel": [0.05, 0.25]})
			Luz.soltar(w, c + UP * 0.2, {"tex": "salpica", "tapa": 1.0, "n": 40, "vida": 0.6, "color": [[0.0, Color(0.36, 0.20, 0.08, 1.0)], [1.0, Color(0.36, 0.20, 0.08, 0.0)]], "tam": [0.4, 0.9], "forma": "anillo", "r": R * 0.6, "afuera": true, "alza": 1.6, "vel": [2.0, 4.6], "grav": Vector3(0, -9, 0)})
			Son.ef("mt_agua", c, 1.0, 0.7)
			for b: Node3D in bs:
				_seca(b)
				var y0 := b.global_position.y
				var n := Kit.animado(w, b.global_position, 2.9)
				n.paso = func(x: Kit.Animado, _f: float, _dt: float) -> void:
					if is_instance_valid(b):
						b.global_position.y = y0 - 0.30 * minf(1.0, x.t / 0.25) * (1.0 - smoothstep(2.6, 2.9, x.t)) + 0.03 * sin(x.t * 17.0)
				Estados.de(b).aplicar("frenado", 2.8, 80.0)
				b.recibir_golpe(6)
		"lava":                                                     # el fuego derrite la piedra
			Leon.grietas(w, c, R * 1.05, 16, Color(1.0, 0.42, 0.06, 1.0), 3.0)
			Luz.mancha(w, c + UP * 0.03, R * 0.98, 3.0, Color(0.55, 0.10, 0.01, 0.85))
			Luz.marca(w, c + UP * 0.05, R * 0.9, 3.0, Color(1.0, 0.45, 0.05, 0.85), "mancha", 0.2)
			Luz.soltar(w, c + UP * 0.08, {"tex": "llama", "n": 90, "vida": 0.6, "dura": 2.4, "color": Luz.FUEGO, "tam": [0.25, 0.65], "curva": "llama", "forma": "anillo", "r": R * 0.95, "hueco": 0.0, "dir": UP, "abre": 12.0, "vel": [0.6, 1.8]})
			Luz.soltar(w, c + UP * 0.2, {"tex": "chispa", "tapa": 0.25, "n": 50, "vida": 0.9, "dura": 2.2, "color": Luz.CHISPA, "tam": [0.06, 0.13], "forma": "anillo", "r": R * 0.9, "hueco": 0.0, "dir": UP, "abre": 25.0, "vel": [1.5, 4.0], "grav": Vector3(0, -4, 0)})
			Luz.relampago(w, c + UP, Color(1.0, 0.4, 0.08), 4.0, 8.0, 2.6)
			Son.ef("hab_fuego", c, 2.0, 0.8)
			for b: Node3D in bs:
				Estados.de(b).aplicar("quemado", 3.0, 10.0)
				b.recibir_golpe(10)
		"vapor":                                                    # el agua hierve: una nube donde nadie le acierta a nada
			for b: Node3D in bs:
				_seca(b)
				Estados.de(b).aplicar("cegado", 3.0, 70.0)
			Luz.soltar(w, c + UP * 0.5, {"tex": "humo", "tapa": 1.0, "n": 170, "vida": 1.6, "dura": 1.9, "color": [[0.0, Color(1, 1, 1, 0.0)], [0.15, Color(1.0, 1.0, 1.0, 0.92)], [0.6, Color(0.97, 0.99, 1.0, 0.70)], [1.0, Color(1, 1, 1, 0.0)]], "tam": [1.3, 2.7], "curva": "crece", "forma": "anillo", "r": R * 0.85, "hueco": 0.0, "dir": UP, "abre": 35.0, "vel": [0.3, 1.2]})
			Son.ef("mt_agua", c, 0.0, 1.5)
			Son.ef("hab_viento", c, 0.0, 1.3)


# ------------------------------------------------------------------ la maldición que los ata

static func hilo(p, dur: float) -> void:
	var bs: Array = p.bichos.values().filter(func(b) -> bool: return is_instance_valid(b) and (b as Node3D).global_position.distance_to(p.j.global_position) < 11.0)
	var w: Node = p.w
	var mano: Vector3 = A.palma(p.j)
	Son.ef("mt_espiritu", mano)
	atados = bs
	_en(p, dur, func() -> void: atados = [])
	for i in bs.size():
		var x: Node3D = bs[i]
		var y: Node3D = bs[(i + 1) % bs.size()]
		var n := Kit.animado(w, mano, dur)
		var h := Luz.Haz.new(COL["sombra"][0], COL["sombra"][1])
		n.add_child(h)
		var espera := 0.10 * i
		n.paso = func(k: Kit.Animado, _f: float, _dt: float) -> void:
			if not (is_instance_valid(x) and is_instance_valid(y)):
				return
			var a := Leon._pecho_de(x)
			var b := Leon._pecho_de(y)
			var u := clampf((k.t - espera - 0.18) / 0.14, 0.0, 1.0)
			var s := clampf((k.t - espera) / 0.18, 0.0, 1.0)
			if i == 0 and s < 1.0:
				h.apuntar(mano, mano.lerp(a, s), 0.05, 1.0)
			else:
				h.apuntar(a, a.lerp(b, u), 0.045 * (1.0 + 0.25 * sin(k.t * 9.0 + i)), (1.0 if u > 0.0 else 0.0) * (1.0 - smoothstep(dur - 0.3, dur, k.t)))
		_en(p, 0.18 + espera, func() -> void:
			if is_instance_valid(x):
				Luz.destello(w, Leon._pecho_de(x), 1.6, 0.3, Color(COL["sombra"][1], 1.0))
				Luz.soltar(w, x.global_position + UP * 0.1, {"tex": "suave", "tapa": 0.6, "n": 16, "vida": 0.7, "color": [[0.0, Color(0.55, 0.08, 0.5, 0.0)], [0.2, Color(0.70, 0.12, 0.62, 0.7)], [1.0, Color(0.3, 0.0, 0.3, 0.0)]], "tam": [0.3, 0.6], "forma": "anillo", "r": 0.4, "dir": UP, "abre": 15.0, "vel": [0.6, 1.6]}))
