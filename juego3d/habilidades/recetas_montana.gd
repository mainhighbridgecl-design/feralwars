extends RefCounted
## GUARDADAS: las quince habilidades que tuvo el Mastín tibetano como Tanque, cuando llevaba su modelo con esqueleto. Desde el 28-dic-2026 su clase es el Paladín y las que se
## usan están en recetas_paladin.gd. De aquí siguen en uso Provocar y las ayudas (pieza, muchas, saltan, polvo, espiritu, _mareo), que aquel archivo pide prestadas.
## Las demás esperan a quien las necesite: sus animaciones están en herramientas/mastin_tibetano_pelea.py, en guardadas().
##
## Todo sale de él: la puerta del refugio, la roca que pisa, la nieve que le cae encima, las banderas de los cachorros y la montaña que está convencido de ser.
## Las piezas (arte3d/vivos/perro_mastin_tibetano/efectos.glb) las hace herramientas/mastin_tibetano_efectos.py. Los arcos, las grietas, el polvo y las chispas
## son los del Maine Coon (recetas_leon.gd).

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const ESPIRITU := preload("res://juego3d/materiales/espiritu.gdshader")
const PIEZAS := "res://arte3d/vivos/perro_mastin_tibetano/efectos.glb"

const HIELO := Color(0.55, 0.85, 1.0)
const FAROL := Color(1.0, 0.74, 0.32)
const ROJO := Color(1.0, 0.17, 0.08)
## Nieve en polvo (con tapa: es pintura, no luz) y copos sueltos.
const NIEVE := [[0.0, Color(0.86, 0.93, 1.0, 0.0)], [0.10, Color(0.90, 0.95, 1.0, 0.80)], [0.55, Color(0.93, 0.97, 1.0, 0.45)], [1.0, Color(1.0, 1.0, 1.0, 0.0)]]
const COPOS := [[0.0, Color(1.0, 1.0, 1.0, 0.0)], [0.15, Color(1.0, 1.0, 1.0, 1.0)], [0.75, Color(0.86, 0.95, 1.0, 0.9)], [1.0, Color(0.70, 0.88, 1.0, 0.0)]]
const HABILIDADES := ["golpe_de_escudo", "provocar", "empujon", "coraza_de_montana", "bastion", "mazazo", "temblor", "golpe_sismico", "terremoto", "avalancha",
		"pelaje_de_nieve", "aullido_helado", "bola_de_nieve", "alud", "guardian_del_himalaya"]

static var _mallas := {}


static func tiene(id: String) -> bool:
	return id.begins_with("mastin_tibetano__") and id.get_slice("__", 1) in HABILIDADES


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ piezas

static func malla(nombre: String) -> Mesh:
	if _mallas.is_empty():
		var g: Node = (load(PIEZAS) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			_mallas[String(mi.name)] = mi.mesh
		g.free()
	return _mallas.get(nombre)


static func pieza(nombre: String, mat: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = malla(nombre)
	mi.material_override = mat if mat != null else Leon.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func espiritu(tinte: Color, borde: Color, alfa := 0.85) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = ESPIRITU
	m.set_shader_parameter("tinte", tinte)
	m.set_shader_parameter("borde", borde)
	m.set_shader_parameter("alfa", alfa)
	return m


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borra a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable) -> Kit.Animado:
	var a := Kit.animado(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = Leon.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-7, -2, -7), Vector3(14, 14, 14))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


const NADA := Transform3D(Basis(Vector3(0.001, 0, 0), Vector3(0, 0.001, 0), Vector3(0, 0, 0.001)), Vector3(0, -3, 0))


## Pedazos que saltan, rebotan una vez y se achican. nombre: "Roca" o "Nieve".
static func saltan(padre: Node, centro: Vector3, nombre: String, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, dur := 1.15) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.25, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.7, 1.25), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 12.0), tam * randf_range(0.45, 1.0)])
	muchas(padre, centro, "%s%d" % [nombre, randi() % 3], n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var g := 15.0
		var cae := 2.0 * v0.y / g
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.4)
		if t < cae:
			p.y = v0.y * t - 0.5 * g * t * t
		else:
			var t2 := t - cae
			p.y = maxf(0.0, v0.y * 0.30 * t2 - 0.5 * g * t2 * t2)
		var e: float = float(q[4]) * (1.0 - smoothstep(0.72, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * Basis.from_scale(Vector3.ONE * maxf(0.001, e)), p + Vector3.UP * e * 0.35))


## Cuñas de roca nevada que revientan el suelo y vuelven a hundirse. lugares: [posición relativa, hacia dónde se acuesta, tamaño, atraso].
static func cunas(padre: Node, centro: Vector3, lugares: Array, dur := 1.15) -> void:
	for k in 2:
		var L := []
		for i in lugares.size():
			if i % 2 == k:
				L.append(lugares[i])
		if L.is_empty():
			continue
		muchas(padre, centro, "Cuna%d" % k, L.size(), dur, func(i: int, t: float) -> Transform3D:
			var q: Array = L[i]
			var s := t - float(q[3])
			if s <= 0.0:
				return NADA
			var e: float = float(q[2])
			var y := -e * (1.0 - clampf(s / 0.07, 0.0, 1.0)) + e * 0.10 * sin(minf(PI, s * 22.0)) - e * 1.1 * smoothstep(dur - 0.40, dur, t)
			var d: Vector3 = q[1]
			return Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)) * Basis.from_scale(Vector3(e * 0.85, e, e * 0.85)), (q[0] as Vector3) + Vector3.UP * y))


## Una vuelta de cuñas acostadas hacia afuera.
static func vuelta(r: float, n: int, tam: float, atraso: float, corre := 0.0) -> Array:
	var L := []
	for i in n:
		var a := TAU * (i + corre) / n + randf_range(-0.10, 0.10)
		var x := Vector3(sin(a), 0, cos(a))
		L.append([x * r * randf_range(0.92, 1.08), x, tam * randf_range(0.82, 1.15), atraso + randf_range(0.0, 0.03)])
	return L


static func polvo(padre: Node, p: Vector3, r: float, n := 16, sube := 0.35, tam := 0.6) -> void:
	Luz.soltar(padre, p + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.95, "n": n, "vida": 0.95, "color": NIEVE, "tam": [tam * 0.6, tam], "curva": "crece", "forma": "anillo", "r": r * 0.35, "afuera": true, "alza": sube,
			"vel": [r * 1.2, r * 2.1], "freno": r * 2.2, "gira": 40.0})


static func copos(padre: Node, p: Vector3, n: int, r: float, dura := 0.0, vida := 1.2, cae := -1.2) -> void:
	Luz.soltar(padre, p, {"tex": "suave", "tapa": 0.6, "n": n, "vida": vida, "dura": dura, "color": COPOS, "tam": [0.05, 0.13], "forma": "esfera", "r": r, "dir": Vector3.UP, "abre": 180.0, "vel": [0.3, 1.2], "grav": Vector3(0, cae, 0), "freno": 0.6})


static func _calidad(q: Node3D) -> int:
	return Leon._calidad(q)


## Lo que sale de su cuerpo (la puerta, la boca, las lajas) va a la medida de su porte; hasta dónde llega cada golpe no cambia con eso.
static func _porte(q: Node3D) -> float:
	return Leon._porte(q)


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	Leon._tras(ctx, t, f)


static func _frente(q: Node3D) -> Vector3:
	return Leon._frente(q)


static func _suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	p.y = ctx["lanzador"]._suelo(p, p.y)
	return p


## Las estrellas que le quedan dando vueltas al que dejó mareado.
static func _mareo(o: Node3D, dur := 1.1) -> void:
	var alto: float = Leon._pecho_de(o, 1.0).y - o.global_position.y + 0.28
	Leon.muchas(o, o.global_position + Vector3.UP * alto, "Estrella", 4, dur, func(i: int, t: float) -> Transform3D:
		var a := TAU * i / 4.0 + t * 6.5
		var s := 0.26 * minf(1.0, t * 9.0) * (1.0 - smoothstep(dur - 0.25, dur, t))
		return Transform3D(Basis(Vector3.UP, a + PI / 2.0) * Basis.from_scale(Vector3.ONE * maxf(s, 0.001)), Vector3(cos(a) * 0.42, 0.06 * sin(a * 2.0), sin(a) * 0.42)))


# ------------------------------------------------------------------ la puerta

## El portazo: la puerta sale hecha luz un paso más adelante que la de madera, y se abre en el aire.
static func _portazo(e: Node, de: Vector3, d: Vector3, tam: float, corre: float, dur: float, color := FAROL) -> void:
	var m := espiritu(color, Color(1.0, 0.95, 0.75), 0.92)
	var a := Kit.animado(e, de, dur)
	var mi := pieza("Puerta", m)
	a.add_child(mi)
	a.rotation.y = atan2(d.x, d.z)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var va := 1.0 - pow(1.0 - f, 3.0)
		n.global_position = de + d * corre * va
		mi.scale = Vector3.ONE * tam * lerpf(0.72, 1.18, va)
		m.set_shader_parameter("abre", smoothstep(0.35, 1.0, f))
	a.paso.call(a, 0.0, 0.0)


## Con la puerta, en plena cara: un golpe seco de madera, la luz del farol y las estrellas.
func golpe_de_escudo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var o = ctx["principal"]
	var de: Vector3 = q.global_position + Vector3.UP * 0.80 * k0 + d * 0.75 * k0
	_portazo(e, de, d, 0.92 * k0, 0.55, 0.42)
	var p: Vector3 = de + d * 0.55
	Luz.destello(e, p, 2.0, 0.20, Color(1.0, 0.95, 0.80, 1.0))
	Luz.aro(e, p, d, 0.2, 1.35, 0.30, Color(1.0, 0.90, 0.62, 1.0))
	Leon.chispas(e, p, 16, 6.5, Luz.CHISPA, d, 60.0)
	saltan(e, _suelo(ctx, q.global_position + d * 1.1), "Nieve", 6, 3.2, 0.16, d * 0.6, 0.8)
	polvo(e, q.global_position + d * 0.8, 1.0, 8, 0.3, 0.45)
	if o != null and is_instance_valid(o) and (o as Node3D).global_position.distance_to(q.global_position) < 3.4:
		_mareo(o)


## Tres portazos en el suelo que se oyen en todo el valle, y a cada enemigo le queda la flecha que lo manda para acá.
func provocar(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	for k in 3:
		_tras(ctx, 0.12 + 0.18 * k, func() -> void:
			var f := _frente(q)
			var p := q.global_position + (f * 0.55 + Vector3(f.z, 0, -f.x) * 0.45) * k0
			Luz.onda(e, q.global_position + Vector3.UP * (0.07 + 0.01 * k), 0.5, 3.6 + 0.75 * k, 0.55, Color(ROJO, 1.0))
			Luz.aro(e, p + Vector3.UP * 0.8 * k0, f, 0.25, 1.15 + 0.25 * k, 0.34, Color(1.0, 0.30, 0.14, 1.0))
			Leon.chispas(e, p + Vector3.UP * 0.1, 7, 4.5)
			polvo(e, p, 1.1, 7, 0.3, 0.45))
	Luz.soltar(e, q.global_position + Vector3.UP * k0, {"tex": "llama", "n": 14, "vida": 0.45, "color": Luz.FURIA, "tam": [0.2, 0.42], "curva": "llama", "forma": "esfera", "r": 0.35, "afuera": true, "alza": 0.5, "vel": [1.5, 3.0], "freno": 2.0})
	for o in (ctx["lanzador"] as Lanzador).en_circulo(q.global_position, 5.0, q):
		_flecha(o, q)


static func _flecha(o: Node3D, q: Node3D) -> void:
	var alto: float = Leon._pecho_de(o, 1.0).y - o.global_position.y + 0.62
	var a := Kit.animado(o, o.global_position + Vector3.UP * alto, 5.0)
	var mi := pieza("Flecha")
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 5.0
		n.position = Vector3(0, alto + 0.06 * sin(t * 7.0), 0)
		if is_instance_valid(q):
			var v: Vector3 = q.global_position - o.global_position
			n.global_rotation = Vector3(0, atan2(v.x, v.z), 0)
		mi.position = Vector3(0, -0.10, 0.08) * absf(sin(t * 7.0))
		mi.rotation = Vector3(0.92, 0, 0)
		mi.scale = Vector3.ONE * maxf(0.001, 0.78 * (1.0 + 0.5 * exp(-t * 7.0) * cos(t * 24.0)) * minf(1.0, t * 14.0) * (1.0 - smoothstep(4.7, 5.0, t)))


## Empuja con todo el cuerpo: una ola baja de nieve y piedras que se abre en abanico.
func empujon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var s: Vector3 = q.global_position
	_portazo(e, s + Vector3.UP * 0.78 * k0 + d * 0.7 * k0, d, 1.0 * k0, 1.1, 0.40, HIELO)
	Leon.arco(e, s + Vector3.UP * 0.55 * k0, d, 1.0, 3.15, 1.62, 0.42, HIELO, 0.0, 0.34, false, 1.0, false, 0.50)
	_tras(ctx, 0.05, func() -> void: Leon.arco(e, s + Vector3.UP * 0.18, d, 0.8, 3.0, 1.62, 0.42, Color(0.85, 0.95, 1.0), 0.0, 0.26, false, 0.8, false, 0.30))
	Luz.soltar(e, s + Vector3.UP * 0.3 + d * 0.7, {"tex": "humo", "tapa": 0.95, "n": 34, "vida": 0.75, "color": NIEVE, "tam": [0.40, 0.85], "curva": "crece", "forma": "esfera", "r": 0.35, "dir": d + Vector3.UP * 0.12, "abre": 42.0, "vel": [3.5, 7.0], "freno": 7.0, "gira": 60.0})
	saltan(e, _suelo(ctx, s + d * 1.1), "Nieve", 10, 4.2, 0.22, d * 1.7, 0.95)
	saltan(e, _suelo(ctx, s + d * 1.0), "Roca", 6, 3.6, 0.18, d * 1.7, 0.95)
	# la nieve que junta la puerta, como una pala: once montones que se abren en abanico, los del medio más altos y más lejos
	var y0 := _suelo(ctx, s).y - s.y
	for k in 2:
		var v := []
		for i in range(k, 11, 2):
			var u := (i - 5) / 5.0
			v.append([d.rotated(Vector3.UP, u * 0.78), 1.0 - 0.30 * u * u, randf_range(0.85, 1.15), randf() * TAU])
		muchas(e, s, "Nieve%d" % (k + 1), v.size(), 0.80, func(i: int, t: float) -> Transform3D:
			var q0: Array = v[i]
			var va := 1.0 - pow(1.0 - minf(1.0, t / 0.42), 2.4)
			var x: Vector3 = q0[0]
			var tam := float(q0[1]) * float(q0[2]) * k0 * (0.40 + 0.46 * va) * (1.0 - smoothstep(0.52, 0.80, t))
			if tam < 0.01:
				return NADA
			return Transform3D(Basis(Vector3.UP, float(q0[3])) * Basis(x.cross(Vector3.UP).normalized(), -t * 7.0) * Basis.from_scale(Vector3(1.15, 0.92, 1.15) * tam), x * lerpf(0.85, 3.0, va) * lerpf(0.9, 1.0, float(q0[1])) + Vector3.UP * (y0 + 0.26 * tam)))


## Se golpea el pecho y la montaña le contesta: cinco lajas de piedra suben del suelo y le dan vueltas mientras aguanta.
func coraza_de_montana(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	var dur := float(ctx["mec"].get("duracion", 5))
	var a := Kit.animado(q, q.global_position, dur)
	var L := []
	for i in 5:
		var mi := pieza("Laja%d" % (i % 3))
		a.add_child(mi)
		L.append(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		n.position = Vector3.ZERO
		n.global_rotation = Vector3(0, t * 0.9 + 2.2 * (1.0 - pow(1.0 - minf(1.0, t / 0.7), 3.0)), 0)
		for i in 5:
			var mi: Node3D = L[i]
			var s := t - 0.13 - 0.05 * i
			var sale := 1.0 - pow(1.0 - clampf(s / 0.30, 0.0, 1.0), 3.0)
			var cae := smoothstep(dur - 0.40 + 0.04 * i, dur - 0.05, t)
			var g := TAU * i / 5.0
			mi.position = Vector3(sin(g) * 0.92, lerpf(-0.65, 0.66 + 0.10 * sin(i * 2.4), sale) + 0.05 * sin(t * 2.3 + i * 1.7) + 0.22 * sin(PI * clampf(s / 0.30, 0.0, 1.0)) - 1.4 * cae * cae, cos(g) * 0.92) * k0
			mi.rotation = Vector3(0.06 * sin(t * 1.9 + i), g, 0.07 * sin(i * 3.1) + 1.1 * cae * (1.0 if i % 2 else -1.0))
			mi.scale = Vector3.ONE * maxf(0.001, (0.74 if s > 0.0 else 0.001) * k0 * (1.0 - 0.5 * cae))
	_tras(ctx, 0.14, func() -> void:
		var p := q.global_position
		Leon.grietas(e, p, 1.7, 8, Color(1.0, 0.72, 0.28, 1.0), 1.3)
		saltan(e, p, "Roca", 9, 3.6, 0.18)
		polvo(e, p, 1.7, 16, 0.3, 0.6)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 2.2, 0.42, Color(1.0, 0.82, 0.46, 0.9)))
	_tras(ctx, dur - 0.10, func() -> void:
		saltan(e, q.global_position, "Roca", 8, 2.4, 0.16, Vector3.ZERO, 0.8)
		polvo(e, q.global_position, 1.4, 10, 0.25, 0.5))


## Planta la puerta y de los dos lados le crece la cordillera, con las banderas de los cachorros de punta a punta. Camina con él los ocho segundos.
func bastion(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 8))
	var k0 := _porte(q)
	var m := espiritu(Color(0.62, 0.78, 1.0), Color(0.88, 0.96, 1.0), 0.95)
	var a := Kit.animado(q, q.global_position, dur)
	var ANG := [-1.32, -0.88, -0.46, 0.0, 0.46, 0.88, 1.32]
	var ALTO := [0.62, 0.92, 1.14, 0.84, 1.20, 0.90, 0.60]
	var L := []
	var puntas := []
	for i in 7:
		var mi := pieza("Pico%d" % (i % 3), m)
		mi.position = Vector3(sin(ANG[i]) * 1.75, 0, cos(ANG[i]) * 1.75 - 0.15) * k0                # anchos: se juntan uno con otro
		mi.rotation.y = ANG[i]
		a.add_child(mi)
		L.append(mi)
		puntas.append(mi.position + Vector3.UP * ALTO[i] * 0.90 * k0)
	var cuerdas := []
	var banderas := []
	for i in 6:
		var p0: Vector3 = puntas[i]
		var p1: Vector3 = puntas[i + 1]
		var c := pieza("Cuerda")
		var v := p1 - p0
		var plano := Vector3(v.x, 0, v.z)
		var x := plano.normalized()
		c.basis = Basis(v * 0.5, Vector3.UP * 0.9, x.cross(Vector3.UP))
		c.position = p0.lerp(p1, 0.5)
		a.add_child(c)
		cuerdas.append(c)
		for k in 3:
			var u := (k + 0.5) / 3.0
			var b := pieza("Bandera%d" % ((i * 3 + k) % 5))
			var w := u * 2.0 - 1.0
			b.position = p0.lerp(p1, u) - Vector3.UP * 0.22 * 0.9 * (1.0 - w * w)
			b.rotation.y = atan2(-x.z, x.x)
			b.scale = Vector3.ONE * 0.62 * k0
			a.add_child(b)
			banderas.append([b, b.rotation.y])
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var fr := _frente(q)
		n.global_position = q.global_position
		n.global_rotation = Vector3(0, atan2(fr.x, fr.z), 0)
		var se_va := smoothstep(dur - 0.45, dur, t)
		m.set_shader_parameter("abre", se_va)
		m.set_shader_parameter("alfa", lerpf(0.95, 0.66, smoothstep(0.9, 1.6, t)))                    # sale entera y después deja ver
		for i in 7:
			var s := t - 0.17 - 0.055 * absi(i - 3)
			var sale := clampf(s / 0.16, 0.0, 1.0)
			var y: float = ALTO[i] * k0 * (sale + 0.10 * sin(minf(PI, maxf(0.0, s) * 15.0)))
			(L[i] as Node3D).scale = Vector3(1.05 * k0, maxf(0.001, y), 0.95 * k0)
		var cu := smoothstep(0.42, 0.70, t) * (1.0 - se_va)
		for c: Node3D in cuerdas:
			c.visible = cu > 0.02
		for i in banderas.size():
			var b: Node3D = banderas[i][0]
			b.visible = cu > 0.02
			b.scale = Vector3.ONE * 0.62 * k0 * maxf(0.001, cu)
			b.rotation = Vector3(0.30 * sin(t * 5.2 + i * 0.9) + 0.16, float(banderas[i][1]), 0.05 * sin(t * 4.1 + i))
	a.paso.call(a, 0.0, 0.0)
	_tras(ctx, 0.18, func() -> void:
		var p: Vector3 = q.global_position + _frente(q) * 1.2 * k0
		Leon.grietas(e, p, 1.8, 9, Color(0.60, 0.85, 1.0, 1.0), 1.4)
		saltan(e, p, "Roca", 12, 4.4, 0.22)
		polvo(e, p, 2.1, 20, 0.4, 0.75)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 3.0, 0.45, Color(0.62, 0.86, 1.0, 0.95))
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.9, Color(1.0, 0.80, 0.42), 2.2, 5.0, 0.5))
	# el farol se queda prendido mientras aguanta
	Luz.soltar(q, q.global_position + Vector3.UP * 0.5, {"tex": "chispa", "tapa": 0.3, "n": 16, "vida": 1.2, "dura": dur - 1.0, "color": Luz.ORO, "tam": [0.05, 0.11], "forma": "anillo", "r": 0.9 * k0, "dir": Vector3.UP, "abre": 12.0, "vel": [0.4, 1.1], "curva": "brilla"})


# ------------------------------------------------------------------ la maza

## La maza entera, de arriba abajo: la roca se parte y salta con la nieve que tenía encima.
func mazazo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var c := _suelo(ctx, q.global_position + d * (1.10 * k0))
	Leon.arco(e, q.global_position + Vector3.UP * k0, d, 1.25 * k0, 1.45 * k0, 2.4, 0.28, Color(0.80, 0.90, 1.0), 0.0, 0.52, false, 1.0, true)
	var L := []
	for i in 9:
		var g := TAU * i / 9.0 + randf_range(-0.15, 0.15)
		var x := Vector3(sin(g), 0, cos(g))
		L.append([x * randf_range(0.50, 0.72), x, randf_range(0.34, 0.58), 0.01])
	cunas(e, c, L, 1.0)
	Leon.grietas(e, c, 1.6, 8, Color(1.0, 0.74, 0.34, 1.0), 1.7)
	saltan(e, c, "Roca", 14, 5.4, 0.26, d * 0.3)
	saltan(e, c, "Nieve", 8, 4.2, 0.20)
	polvo(e, c, 1.6, 16, 0.6, 0.75)
	Luz.onda(e, c + Vector3.UP * 0.06, 0.3, 2.2, 0.38, Color(1.0, 0.90, 0.66, 0.95))
	Luz.destello(e, c + Vector3.UP * 0.3, 1.8, 0.20, Color(1.0, 0.94, 0.76, 1.0))
	Leon.chispas(e, c + Vector3.UP * 0.2, 14, 6.5)
	if _calidad(q) < 2:
		Luz.relampago(e, c + Vector3.UP * 0.6, Color(1.0, 0.84, 0.52), 1.8, 4.0, 0.26)


## El suelo se levanta en tres vueltas, una detrás de la otra, como la ola de una piedra en el agua.
func temblor(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	_tras(ctx, maxf(0.01, float(ctx["t_impacto"])), func() -> void:
		var p := _suelo(ctx, q.global_position)
		cunas(e, p, vuelta(1.15, 9, 0.52, 0.0) + vuelta(1.95, 13, 0.60, 0.07, 0.5) + vuelta(2.75, 17, 0.44, 0.14), 1.2)
		Leon.grietas(e, p, 2.8, 10, Color(1.0, 0.68, 0.28, 1.0), 1.9)
		saltan(e, p, "Roca", 14, 4.6, 0.20)
		polvo(e, p, 2.8, 26, 0.35, 0.95)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.5, 3.3, 0.42, Color(1.0, 0.86, 0.58, 0.95))
		_tras(ctx, 0.10, func() -> void: Luz.onda(e, p + Vector3.UP * 0.08, 0.4, 3.1, 0.46, Color(0.75, 0.90, 1.0, 0.8)))
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.7, Color(1.0, 0.76, 0.40), 2.4, 4.5, 0.3))


## La grieta corre cinco bloques derecho y las rocas salen detrás de ella, cada vez más grandes.
func golpe_sismico(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var lado := Vector3(d.z, 0, -d.x)
	var s: Vector3 = q.global_position
	var L := []
	for i in 13:
		var x := 0.75 + 0.36 * i
		for k in [-1.0, 1.0]:
			L.append([d * x + lado * k * randf_range(0.16, 0.34), (d * 0.6 + lado * k).normalized(), (0.36 + 0.030 * i) * randf_range(0.85, 1.15), 0.05 + 0.024 * i])
	cunas(e, s, L, 1.15)
	for k in 3:
		_tras(ctx, 0.04 + 0.09 * k, func() -> void:
			var p := _suelo(ctx, s + d * (0.8 + 1.55 * k))
			Leon.grietas(e, p, 1.75, 3, Color(1.0, 0.68, 0.26, 1.0), 1.8, d)
			saltan(e, p + d * 0.5, "Roca", 6, 4.0, 0.18, d * 0.6)
			polvo(e, p + d * 0.4, 1.1, 9, 0.4, 0.65))
	_tras(ctx, 0.34, func() -> void:
		var p := _suelo(ctx, s + d * 5.2)
		saltan(e, p, "Roca", 9, 5.0, 0.24)
		polvo(e, p, 1.5, 12, 0.5, 0.75)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.2, 1.6, 0.34, Color(1.0, 0.84, 0.52, 0.95)))


## Un pisotón, el otro, y la maza: con cada uno la tierra salta más lejos.
func terremoto(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var cada := float(ctx["mec"].get("cada", 0.5))
	for g in int(ctx["mec"].get("golpes", 3)):
		_tras(ctx, maxf(0.06, cada * g + 0.05), func() -> void:
			var p := _suelo(ctx, q.global_position)
			var r := 2.4 + 0.75 * g
			cunas(e, p, vuelta(r * 0.45, 8, 0.40 + 0.05 * g, 0.0, 0.3 * g) + vuelta(r * 0.74, 12, 0.46 + 0.06 * g, 0.05, 0.5) + vuelta(r, 16, 0.38 + 0.05 * g, 0.10), 0.85)
			Leon.grietas(e, p, r, 7, Color(1.0, 0.66, 0.24, 1.0), 1.3)
			saltan(e, p, "Roca", 8 + 3 * g, 3.8 + 0.7 * g, 0.20)
			polvo(e, p, r, 16 + 5 * g, 0.3, 0.85)
			Luz.onda(e, p + Vector3.UP * (0.07 + 0.01 * g), 0.4, r + 0.6, 0.40, Color(1.0, 0.84, 0.54, 0.95))
			if g == 2 and _calidad(q) < 2:
				Luz.relampago(e, p + Vector3.UP * 0.7, Color(1.0, 0.76, 0.40), 2.6, 5.5, 0.35))


## Corre detrás de la puerta y toda la nieve se viene con él: una ola que rompe adelante, bolas que ruedan y una nube que no lo deja ver.
func avalancha(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var giro := atan2(d.x, d.z)
	var a := Kit.animado(q, q.global_position, 0.46)
	var ola := pieza("Ola")
	a.add_child(ola)
	var bolas := []
	for i in 5:
		var b := pieza("Bola")
		a.add_child(b)
		bolas.append(b)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 0.46
		n.global_position = q.global_position
		n.global_rotation = Vector3(0, giro, 0)
		var s := smoothstep(0.0, 0.14, t) * (1.0 - smoothstep(0.40, 0.46, t) * 0.5)
		ola.position = Vector3(0, -0.05, 1.10 * k0 + 0.1 * sin(t * 40.0))
		ola.scale = Vector3(0.95, 0.95 + 0.12 * sin(t * 46.0), 0.9) * maxf(0.001, s) * k0
		for i in 5:
			var x := (i - 2) * 0.62
			var r := 0.36 + 0.14 * sin(i * 2.3)
			(bolas[i] as Node3D).position = Vector3(x, r * 0.9 + 0.16 * absf(sin(t * 17.0 + i)), 0.72 + 0.30 * cos(i * 1.7)) * k0
			(bolas[i] as Node3D).rotation = Vector3(t * 17.0 + i, i * 0.8, 0)
			(bolas[i] as Node3D).scale = Vector3.ONE * maxf(0.001, 1.9 * r * s) * k0
	a.paso.call(a, 0.0, 0.0)
	Luz.soltar(q, q.global_position + Vector3.UP * 0.35, {"tex": "humo", "tapa": 0.95, "n": 60, "vida": 1.0, "dura": 0.44, "color": NIEVE, "tam": [0.55, 1.15], "curva": "crece", "forma": "caja", "caja": Vector3(0.8, 0.3, 0.8) * k0, "dir": Vector3.UP * 0.7 - d, "abre": 40.0, "vel": [0.8, 2.6], "freno": 2.5, "gira": 50.0})
	copos(q, q.global_position + Vector3.UP * 0.9, 40, 1.1, 0.42, 1.0, -2.0)
	Leon.grietas(e, q.global_position, 0.9, 6, Color(0.7, 0.9, 1.0, 0.0), 0.9)
	for k in 4:
		_tras(ctx, 0.04 + 0.10 * k, func() -> void:
			saltan(e, _suelo(ctx, q.global_position - d * 0.2), "Nieve", 6, 3.4, 0.24, -d * 0.4)
			saltan(e, _suelo(ctx, q.global_position - d * 0.2), "Roca", 3, 3.0, 0.20, d * 0.4))
	var hecho := [false]
	var rompe := func(_o = null) -> void:
		if hecho[0] or not is_instance_valid(q) or not is_instance_valid(e):
			return
		hecho[0] = true
		var p := _suelo(ctx, q.global_position + d * 1.2 * k0)
		saltan(e, p, "Nieve", 18, 5.6, 0.34, d * 0.9)
		saltan(e, p, "Roca", 10, 4.8, 0.26, d * 0.9)
		polvo(e, p, 2.8, 30, 0.55, 1.15)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 3.2, 0.45, Color(0.72, 0.90, 1.0, 1.0))
		Luz.destello(e, p + Vector3.UP * 0.8, 2.6, 0.24, Color(0.90, 0.97, 1.0, 1.0))
		_portazo(e, q.global_position + Vector3.UP * 0.8 * k0 + d * 0.6 * k0, d, 1.0 * k0, 0.8, 0.40, HIELO)
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.8, Color(0.62, 0.86, 1.0), 2.4, 5.0, 0.35)
	ctx["al_chocar"] = rompe
	if ctx["solo_visual"]:
		_tras(ctx, 0.40, rompe)


# ------------------------------------------------------------------ la nieve

## Se sacude y le empieza a nevar encima: la nieve se le junta en todo lo que mira para arriba, y eso es lo que aguanta los golpes.
func pelaje_de_nieve(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	var dur := float(ctx["mec"].get("duracion", 6))
	ctx["color_escudo"] = Color(1.0, 1.0, 1.0, 0.0)              # sin burbuja: el escudo es la nieve que lleva encima, y se le va cayendo a medida que se gasta
	ctx["borde_escudo"] = Color(0.92, 0.98, 1.0)
	if q.vivo.has_method("nevar"):
		q.vivo.nevar(dur, 1.0, func(roto: bool) -> void:
			if not is_instance_valid(q) or not is_instance_valid(e):
				return
			var p := q.global_position
			saltan(e, p + Vector3.UP * 0.5 * k0, "Nieve", 16 if roto else 5, 3.6 if roto else 2.2, 0.24 if roto else 0.15, Vector3.ZERO, 0.9)
			copos(e, p + Vector3.UP * 1.1 * k0, 40 if roto else 12, 0.7 * k0)
			if roto:
				polvo(e, p, 1.8, 18, 0.5, 0.8)
				Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 2.2, 0.42, Color(0.66, 0.90, 1.0, 0.95)))
	Luz.soltar(q, q.global_position + Vector3.UP * 2.05 * k0, {"tex": "suave", "tapa": 0.6, "n": 46, "vida": 1.5, "dura": dur - 0.8, "color": COPOS, "tam": [0.05, 0.14], "forma": "caja", "caja": Vector3(0.85, 0.12, 0.85) * k0, "dir": Vector3.DOWN, "abre": 16.0, "vel": [0.9, 1.7], "grav": Vector3(0, -0.2, 0)})
	muchas(q, q.global_position, "Copo", 9, dur, func(i: int, t: float) -> Transform3D:
		var g := TAU * i / 9.0 + t * (1.1 + 0.15 * sin(i * 1.3))
		var s := 0.24 * smoothstep(0.15 + 0.03 * i, 0.55 + 0.03 * i, t) * (1.0 - smoothstep(dur - 0.5, dur, t))
		return Transform3D(Basis.from_euler(Vector3(t * 1.3 + i, g, t * 1.7)) * Basis.from_scale(Vector3.ONE * maxf(0.001, s) * k0), Vector3(sin(g) * 0.98, 0.95 + 0.62 * sin(t * 1.1 + i * 2.2), cos(g) * 0.98) * k0))
	_tras(ctx, 0.22, func() -> void:
		var p := q.global_position
		Luz.onda(e, p + Vector3.UP * 0.07, 0.4, 2.4, 0.55, Color(0.66, 0.90, 1.0, 0.95))
		polvo(e, p, 2.0, 18, 0.5, 0.75)
		copos(e, p + Vector3.UP * 1.1 * k0, 34, 0.7 * k0)
		Luz.destello(e, p + Vector3.UP * 1.1 * k0, 2.4, 0.40, Color(0.78, 0.94, 1.0, 0.9), "suave"))


## El aullido sale de la boca en ondas de frío, y los copos vuelan con él.
func aullido_helado(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	for k in 6:
		_tras(ctx, 0.12 + 0.15 * k, func() -> void:
			var b := q.global_position + (Vector3.UP * 1.24 + _frente(q) * 0.52) * k0
			var a := Kit.animado(e, b, 0.55)
			a.paso = func(n: Node3D, f: float, _dt: float) -> void: n.global_position = b + (d - Vector3.UP * 0.16) * 3.3 * f
			Luz.aro(a, b, d, 0.16, 1.75, 0.55, Color(0.60, 0.88, 1.0, 1.0)))
	var boca: Vector3 = q.global_position + (Vector3.UP * 1.24 + d * 0.55) * k0
	Luz.soltar(e, boca, {"tex": "humo", "tapa": 0.9, "n": 56, "vida": 0.85, "dura": 1.0, "color": NIEVE, "tam": [0.30, 0.95], "curva": "crece", "forma": "punto", "dir": d - Vector3.UP * 0.16, "abre": 34.0, "vel": [3.6, 6.0], "freno": 2.6, "gira": 50.0})
	Luz.soltar(e, boca, {"tex": "trazo", "larga": 5.0, "tapa": 0.4, "n": 40, "vida": 0.55, "dura": 1.0, "color": Leon.CHISPA_FRIA, "tam": [0.04, 0.09], "forma": "punto", "dir": d - Vector3.UP * 0.14, "abre": 36.0, "vel": [6.0, 9.0], "freno": 2.0})
	var v := []
	for i in 14:
		v.append([d.rotated(Vector3.UP, randf_range(-0.72, 0.72)), randf_range(0.10, 0.95), randf_range(3.6, 5.6), randf_range(-0.45, 0.35)])
	muchas(e, boca, "Copo", 14, 1.75, func(i: int, t: float) -> Transform3D:
		var s := t - float(v[i][1])
		if s <= 0.0 or s > 0.80:
			return NADA
		var p: Vector3 = (v[i][0] as Vector3) * float(v[i][2]) * (s - 0.30 * s * s) + Vector3.UP * (float(v[i][3]) * s - 0.35 * s * s)
		return Transform3D(Basis.from_euler(Vector3(s * 5.0 + i, s * 7.0, s * 3.0)) * Basis.from_scale(Vector3.ONE * (0.10 + 0.34 * s) * k0 * (1.0 - smoothstep(0.60, 0.80, s))), p))
	_tras(ctx, 0.35, func() -> void: Luz.mancha(e, _suelo(ctx, q.global_position + d * 2.5) + Vector3.UP * 0.05, 2.1, 2.6, Color(0.80, 0.93, 1.0, 0.55)))


## La hizo apretando la nieve con las dos manos: vuela dando vueltas y revienta.
func bola_de_nieve(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	var d: Vector3 = ctx["dir"]
	var desde: Vector3 = q.global_position + (Vector3.UP * 1.12 + d * 0.95) * k0
	var hasta: Vector3 = ctx["punto"] + Vector3.UP * 0.75
	var b := pieza("Bola")
	b.scale = Vector3.ONE * 0.56 * k0
	var al_llegar := func() -> void:
		var p := _suelo(ctx, hasta)
		saltan(e, p, "Nieve", 14, 4.8, 0.26)
		copos(e, hasta, 36, 0.5)
		polvo(e, p, 1.7, 20, 0.7, 0.85)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.3, 1.9, 0.38, Color(0.66, 0.90, 1.0, 1.0))
		Luz.destello(e, hasta, 1.8, 0.22, Color(0.92, 0.98, 1.0, 1.0))
		Luz.mancha(e, p + Vector3.UP * 0.05, 1.4, 2.2, Color(0.90, 0.96, 1.0, 0.7))
	Kit.proyectil(e, b, desde, hasta, Lanzador.VEL_PROYECTIL, [], al_llegar, 0.35, Vector3(9.0, 0, 2.0))
	Luz.soltar(b, desde, {"tex": "humo", "tapa": 0.95, "n": 26, "vida": 0.5, "dura": 0.9, "color": NIEVE, "tam": [0.20, 0.42], "curva": "baja", "forma": "esfera", "r": 0.2, "vel": [0.1, 0.5]})
	Luz.soltar(b, desde, {"tex": "suave", "tapa": 0.6, "n": 26, "vida": 0.7, "dura": 0.9, "color": COPOS, "tam": [0.04, 0.10], "forma": "esfera", "r": 0.25, "vel": [0.2, 0.9], "grav": Vector3(0, -2.5, 0)})
	polvo(e, q.global_position + d * 0.7, 0.8, 7, 0.4, 0.4)


## Llama a la nieve de la cumbre: se ve la sombra, y a los 0,6 s cae todo junto y queda el montón.
func alud(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var p: Vector3 = ctx["punto"]
	var t0 := maxf(0.05, float(ctx["t_impacto"]))
	var r := float(ctx["mec"].get("radio", 3))
	Luz.marca(e, p + Vector3.UP * 0.07, r, t0 + 0.05, Color(0.55, 0.85, 1.0, 1.0), "anillo", 1.4)
	Luz.mancha(e, p + Vector3.UP * 0.05, r * 0.95, t0 * 2.0, Color(0.05, 0.09, 0.20, 0.45))
	for k in 3:
		var v := []
		for i in 9:
			var g := randf() * TAU
			v.append([Vector3(cos(g), 0, sin(g)) * r * 0.82 * sqrt(randf()), t0 + randf_range(-0.14, 0.16), randf_range(0.75, 1.5), randf_range(-3.0, 3.0)])
		muchas(e, p, "Nieve%d" % k, 9, t0 + 1.75, func(i: int, t: float) -> Transform3D:
			var q0: Array = v[i]
			var falta := float(q0[1]) - t
			var e0 := float(q0[2])
			if falta > 0.62:
				return NADA
			if falta > 0.0:                                          # cae acelerando desde nueve bloques
				var u := 1.0 - falta / 0.62
				return Transform3D(Basis(Vector3(0.6, 0.8, 0.2).normalized(), float(q0[3]) * t * 2.0) * Basis.from_scale(Vector3(0.85, 1.25, 0.85) * e0 * minf(1.0, u * 4.0 + 0.001)), (q0[0] as Vector3) + Vector3.UP * (0.3 + 9.0 * (1.0 - u * u)))
			var s := -falta                                          # y queda aplastada en el montón, hasta que se hunde
			var pl := 1.0 + 0.35 * exp(-s * 9.0)
			return Transform3D(Basis(Vector3.UP, i) * Basis.from_scale(Vector3(e0 * 1.25 * pl, e0 * 0.62 / pl, e0 * 1.25 * pl)), (q0[0] as Vector3) + Vector3.UP * (0.10 * e0 - 0.9 * e0 * smoothstep(0.85, 1.45, s))))
	Luz.soltar(e, p + Vector3.UP * 4.6, {"tex": "humo", "tapa": 0.95, "n": 46, "vida": 0.7, "dura": t0, "color": NIEVE, "tam": [0.7, 1.4], "curva": "crece", "forma": "caja", "caja": Vector3(r * 0.6, 1.6, r * 0.6), "dir": Vector3.DOWN, "abre": 6.0, "vel": [5.0, 9.0], "gira": 30.0})
	_tras(ctx, t0, func() -> void:
		saltan(e, p, "Nieve", 20, 6.0, 0.34)
		saltan(e, p, "Roca", 8, 5.0, 0.24)
		polvo(e, p, r, 40, 0.55, 1.5)
		Luz.soltar(e, p + Vector3.UP * 0.5, {"tex": "humo", "tapa": 0.95, "n": 26, "vida": 1.3, "color": NIEVE, "tam": [0.9, 1.8], "curva": "crece", "forma": "caja", "caja": Vector3(r * 0.6, 0.3, r * 0.6), "dir": Vector3.UP, "abre": 35.0, "vel": [0.8, 2.6], "freno": 1.6, "gira": 30.0})
		copos(e, p + Vector3.UP * 1.0, 50, r * 0.6, 0.0, 1.6, -1.4)
		Luz.onda(e, p + Vector3.UP * 0.08, 0.6, r + 0.9, 0.46, Color(0.70, 0.90, 1.0, 1.0))
		Leon.grietas(e, p, r * 0.8, 8, Color(0.62, 0.88, 1.0, 1.0), 1.4)
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 1.2, Color(0.62, 0.86, 1.0), 2.8, 6.5, 0.4))


## La montaña que está convencido de ser se levanta alrededor de él, con su misma cara, y aúlla con él. Después se le mete adentro: mientras le dure, no hay cómo voltearlo.
func guardian_del_himalaya(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var dur := float(ctx["mec"].get("duracion", 6))
	var k0 := _porte(q)
	var sale0 := 0.22                                        # cuando empieza a aullar
	var se_mete := 1.95
	var a := Kit.animado(q, q.global_position, se_mete + 0.4)
	var m := espiritu(Color(0.62, 0.80, 1.0), Color(0.92, 0.98, 1.0), 0.0)
	var giro := Node3D.new()
	a.add_child(giro)
	var monte := pieza("Monte", m)
	var quijada := pieza("MonteQuijada", m)
	var ojos := pieza("MonteOjos", m)
	var lugar := {}
	for x: MeshInstance3D in [monte, quijada, ojos]:
		giro.add_child(x)
	var g: Node = (load(PIEZAS) as PackedScene).instantiate()           # dónde va cada parte: el lugar de su nodo
	for n: String in ["Monte", "MonteQuijada", "MonteOjos"]:
		lugar[n] = (g.find_child(n, true, false) as Node3D).position
	g.free()
	monte.position = lugar["Monte"]
	quijada.position = lugar["MonteQuijada"]
	ojos.position = lugar["MonteOjos"]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * (se_mete + 0.4)
		var fr := _frente(q)
		n.global_position = q.global_position
		n.global_rotation = Vector3(0, atan2(fr.x, fr.z), 0)
		var s := t - sale0 + 0.08
		var sube := 1.0 - pow(1.0 - clampf(s / 0.34, 0.0, 1.0), 3.0)
		var mete := smoothstep(se_mete, se_mete + 0.36, t)
		var late := 1.0 + 0.012 * sin(t * 47.0) * smoothstep(0.30, 0.45, t) * (1.0 - smoothstep(1.35, 1.6, t))
		giro.scale = Vector3(lerpf(0.62, 1.0, sube), maxf(0.001, sube), lerpf(0.62, 1.0, sube)) * late * lerpf(1.0, 0.16, mete) * 0.92 * lerpf(1.0, k0, 0.4)
		giro.position = Vector3.UP * mete * 0.9 * k0
		m.set_shader_parameter("alfa", 0.60 * clampf(s / 0.12, 0.0, 1.0))
		m.set_shader_parameter("abre", 0.55 * mete)
		var abre := 24.0 * smoothstep(0.42, 0.62, t) * (1.0 - smoothstep(1.45, 1.70, t)) + 2.0 * sin(t * 60.0) * smoothstep(0.55, 0.65, t) * (1.0 - smoothstep(1.35, 1.5, t))
		quijada.rotation.x = deg_to_rad(abre)
		ojos.scale = Vector3(1.0, maxf(0.02, smoothstep(0.46, 0.60, t)), 1.0)
	a.paso.call(a, 0.0, 0.0)
	_tras(ctx, sale0, func() -> void:
		var p := q.global_position
		Leon.grietas(e, p, 2.9, 11, Color(0.62, 0.88, 1.0, 1.0), 1.8)
		saltan(e, p, "Roca", 18, 6.0, 0.28)
		saltan(e, p, "Nieve", 14, 5.0, 0.28)
		polvo(e, p, 3.2, 34, 0.45, 1.2)
		Luz.onda(e, p + Vector3.UP * 0.08, 0.6, 4.2, 0.55, Color(0.70, 0.92, 1.0, 1.0))
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 2.2 * k0, Color(0.62, 0.86, 1.0), 3.6, 9.0, 1.5))
	for k in 5:                                              # el aullido de la montaña
		_tras(ctx, 0.60 + 0.17 * k, func() -> void:
			var fr := _frente(q)
			var b := q.global_position + Vector3.UP * 3.55 * k0 * 0.85 + fr * 1.75
			Luz.aro(e, b, fr + Vector3.UP * 0.10, 0.4, 2.5 + 0.2 * k, 0.50, Color(0.74, 0.93, 1.0, 0.95)))
	copos(q, q.global_position + Vector3.UP * 3.4 * k0, 90, 1.9, 1.7, 1.7, -1.6)
	_tras(ctx, se_mete + 0.26, func() -> void:
		var p := q.global_position
		Luz.destello(e, p + Vector3.UP * 1.0 * k0, 3.4, 0.45, Color(0.92, 0.98, 1.0, 1.0))
		Luz.onda(e, p + Vector3.UP * 0.08, 0.4, 3.0, 0.50, Color(0.80, 0.95, 1.0, 1.0))
		copos(e, p + Vector3.UP * 1.1 * k0, 44, 0.7 * k0)
		if q.vivo.has_method("nevar"):
			q.vivo.nevar(dur - se_mete - 0.3, 0.55))
	# lo que queda hasta el final: una cordillera chica a sus pies y la luz subiendo
	var lados := []
	for i in 11:
		lados.append([TAU * i / 11.0 + randf_range(-0.12, 0.12), randf_range(0.30, 0.62), randf_range(0.92, 1.12)])
	for k in 3:
		muchas(q, q.global_position, "Pico%d" % k, 4, dur, func(i: int, t: float) -> Transform3D:
			var j := i * 3 + k
			if j >= 11:
				return NADA
			var s := t - se_mete - 0.10 - 0.02 * j
			var alto := float(lados[j][1]) * (clampf(s / 0.22, 0.0, 1.0) + 0.12 * sin(clampf(s * 12.0, 0.0, PI))) * (1.0 - smoothstep(dur - 0.40, dur - 0.02, t))
			if alto <= 0.004:
				return NADA
			var x := Vector3(sin(float(lados[j][0])), 0, cos(float(lados[j][0])))
			return Transform3D(Basis(Vector3.UP, float(lados[j][0])) * Basis.from_scale(Vector3(0.44, alto, 0.40) * k0), x * 0.98 * float(lados[j][2]) * k0))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "destello", "tapa": 0.25, "n": 30, "vida": 1.2, "dura": dur - 1.0, "color": Leon.CHISPA_FRIA, "tam": [0.07, 0.17], "forma": "anillo", "r": 0.85 * k0, "dir": Vector3.UP, "abre": 7.0, "vel": [0.9, 2.0], "curva": "brilla"})
