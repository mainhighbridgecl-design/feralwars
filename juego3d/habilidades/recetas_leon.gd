extends RefCounted
## Las quince habilidades del Maine Coon cuando lleva su modelo con esqueleto (juego3d/jugador/personaje_vivo.gd): mismas medidas y mismos tiempos que las de
## recetas.gd, pero dibujadas con luz y piezas de caras planas en vez de cubitos. Las llama Recetas.dibujar, en la pantalla de cada uno.
##
## Todo sale de él: el acero del mandoble, su melena, la tierra que pisa y el león de oro de su hombrera, que cobra vida cuando ruge.
## Las piezas (arte3d/vivos/gato_maine_coon/efectos.glb) las hace herramientas/maine_coon_efectos.py.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const FILO := preload("res://juego3d/materiales/filo_de_luz.gdshader")
const ESPIRITU := preload("res://juego3d/materiales/espiritu.gdshader")
const CUPULA := preload("res://juego3d/materiales/cupula.gdshader")
const PERSONAJE := preload("res://juego3d/materiales/personaje.gdshader")
const PIEZAS := "res://arte3d/vivos/gato_maine_coon/efectos.glb"
## La hembra tiene sus propias piezas con los mismos nombres (herramientas/maine_coon_hembra_efectos.py): la leona del broche con su collar de hojas, la tiara y el
## escudo de hoja. Medidas, tiempos y luces son los mismos.
const PIEZAS_DE_ELLA := "res://arte3d/vivos/gato_maine_coon_hembra/efectos.glb"

const ACERO := Color(0.50, 0.80, 1.0)
const ORO := Color(1.0, 0.70, 0.20)
const ROJO := Color(1.0, 0.20, 0.10)
const VERDE := Color(0.45, 0.95, 0.35)
const TIERRA := [[0.0, Color(0.62, 0.50, 0.37, 0.0)], [0.10, Color(0.62, 0.50, 0.37, 0.62)], [0.55, Color(0.70, 0.59, 0.46, 0.34)], [1.0, Color(0.74, 0.64, 0.54, 0.0)]]
const CHISPA_FRIA := [[0.0, Color(1.0, 1.0, 1.0, 1.0)], [0.4, Color(0.62, 0.88, 1.0, 1.0)], [1.0, Color(0.20, 0.48, 1.0, 0.0)]]
const SAVIA := [[0.0, Color(0.85, 1.0, 0.55, 0.0)], [0.2, Color(0.70, 1.0, 0.42, 0.95)], [1.0, Color(0.15, 0.70, 0.20, 0.0)]]

static var _mallas := {}
static var _mate: ShaderMaterial = null
static var _arcos := {}
static var _domo: ArrayMesh = null


static func tiene(id: String) -> bool:
	return id.begins_with("maine_coon__") and id.get_slice("__", 1) in ["tajo_giratorio", "embestida", "estocada_del_leon", "golpe_partidor", "corte_del_rey",
			"grito_de_guerra", "muro_de_acero", "golpe_de_pomo", "segundo_aliento", "fortaleza", "rugido", "salto_aplastante", "tajo_doble", "torbellino_de_acero", "furia_del_bosque"]


static func dibujar(id: String, ctx: Dictionary) -> void:
	var yo := new()
	yo.call(id.get_slice("__", 1), ctx)


# ------------------------------------------------------------------ piezas

static func malla(nombre: String, de_ella := false) -> Mesh:
	var ruta := PIEZAS_DE_ELLA if de_ella else PIEZAS
	if not _mallas.has(ruta):
		var todas := {}
		var g: Node = (load(ruta) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			todas[String(mi.name)] = mi.mesh
		g.free()
		_mallas[ruta] = todas
	return _mallas[ruta].get(nombre)


## El material de las piezas macizas: el mismo del personaje.
static func mate() -> ShaderMaterial:
	if _mate == null:
		_mate = ShaderMaterial.new()
		_mate.shader = PERSONAJE
	return _mate


static func pieza(nombre: String, mat: Material = null, de_ella := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = malla(nombre, de_ella)
	mi.material_override = mat if mat != null else mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borra a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable) -> Kit.Animado:
	var a := Kit.animado(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-5, -2, -5), Vector3(10, 9, 10))
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, f * dur))
	a.paso.call(a, 0.0, 0.0)
	return a


## Una franja en arco alrededor del que pega: de radio 1, un poco levantada hacia afuera para que se vea desde cualquier lado.
static func _malla_arco(abre: float, ancho: float, sube: float) -> ArrayMesh:
	var k := "%.2f %.2f %.2f" % [abre, ancho, sube]
	if not _arcos.has(k):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := maxi(8, int(ceil(abre / 0.13)))
		for i in n + 1:
			var u := float(i) / n
			var e := Vector3(0, 0, 1).rotated(Vector3.UP, (u - 0.5) * abre)
			for l in 2:
				st.set_uv(Vector2(u, l))
				st.add_vertex(e * (1.0 - ancho * (1 - l)) + Vector3.UP * sube * (l - 0.5))
			if i > 0:
				var q := i * 2
				for x in [q - 2, q - 1, q, q, q - 1, q + 1]:
					st.add_index(x)
		_arcos[k] = st.commit()
	return _arcos[k]


## Medialuna de luz. abre: radianes que barre (de su derecha a su izquierda; `al_reves`, al contrario) · ladea: la inclina hacia un costado · de y a: radio al
## empezar y al terminar · alto: cuánto se para la franja (con poco, de atrás se ve de canto).
static func arco(padre: Node, centro: Vector3, hacia: Vector3, de: float, a: float, abre: float, dur: float, color: Color, ladea := 0.0, ancho := 0.42, al_reves := false, alfa := 1.0, vertical := false, alto := 0.16) -> Kit.Animado:
	var n := Kit.animado(padre, centro, dur)
	var m := ShaderMaterial.new()
	m.shader = FILO
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("vueltas", 1.0 if abre > 6.0 else 0.0)
	m.set_shader_parameter("cabeza", 0.0)
	m.set_shader_parameter("tapa", 0.8 if color.r > color.b else 0.5)       # el oro tapa más: sumado sobre el cielo se vería blanco
	var mi := MeshInstance3D.new()
	mi.mesh = _malla_arco(abre, ancho, alto)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 2.0
	var z := Vector3(hacia.x, 0, hacia.z).normalized()
	var base := Basis(Vector3.UP.cross(z), Vector3.UP, z)
	if vertical:
		base = base * Basis(Vector3.BACK, -PI / 2.0)                 # de arriba abajo, en el plano que va hacia el enemigo
	base = base * Basis(Vector3.BACK, ladea)
	if al_reves:
		base = base * Basis.from_scale(Vector3(-1, 1, 1))
	mi.basis = base * Basis.from_scale(Vector3.ONE * de)
	n.add_child(mi)
	n.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var r := lerpf(de, a, 1.0 - pow(1.0 - f, 2.0))
		mi.basis = base * Basis.from_scale(Vector3(r, lerpf(1.0, r, 0.5), r))
		m.set_shader_parameter("cabeza", minf(1.0, 0.05 + 1.0 - pow(1.0 - minf(1.0, f / 0.42), 2.0)))
		m.set_shader_parameter("cola", smoothstep(0.22, 1.0, f) * 0.92)
		m.set_shader_parameter("alfa", alfa * (1.0 - smoothstep(0.55, 1.0, f)))
	return n


## Cascotes que saltan, rebotan una vez y se achican.
static func piedras(padre: Node, centro: Vector3, n: int, fuerza: float, tam: float, hacia := Vector3.ZERO, dur := 1.15) -> void:
	var v := []
	for i in n:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a)) * randf_range(0.35, 1.0) + hacia * randf_range(0.2, 1.0)
		v.append([d * 0.25, d * fuerza * 0.55 + Vector3.UP * fuerza * randf_range(0.7, 1.25), Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), randf_range(4.0, 13.0), tam * randf_range(0.45, 1.0)])
	muchas(padre, centro, "Piedra%d" % (randi() % 3), n, dur, func(i: int, t: float) -> Transform3D:
		var q: Array = v[i]
		var v0: Vector3 = q[1]
		var g := 15.0
		var cae := 2.0 * v0.y / g                                    # cuándo toca el suelo por primera vez
		var p: Vector3 = q[0] + Vector3(v0.x, 0, v0.z) * (t if t < cae else cae + (t - cae) * 0.4)
		if t < cae:
			p.y = v0.y * t - 0.5 * g * t * t
		else:
			var t2 := t - cae
			p.y = maxf(0.0, v0.y * 0.32 * t2 - 0.5 * g * t2 * t2)
		var e: float = float(q[4]) * (1.0 - smoothstep(0.72, 1.0, t / dur))
		return Transform3D(Basis(q[2], float(q[3]) * minf(t, cae + 0.25)) * Basis.from_scale(Vector3.ONE * maxf(0.001, e)), p + Vector3.UP * e * 0.35))


## Cuñas de tierra que revientan el suelo y vuelven a hundirse. lugares: [posición relativa, hacia dónde se acuesta, tamaño, atraso].
static func cunas(padre: Node, centro: Vector3, lugares: Array, dur := 1.1) -> void:
	muchas(padre, centro, "Cuna%d" % (randi() % 2), lugares.size(), dur, func(i: int, t: float) -> Transform3D:
		var q: Array = lugares[i]
		var s := t - float(q[3])
		var sale := clampf(s / 0.07, 0.0, 1.0)
		var k: float = float(q[2])
		var y := -k * (1.0 - sale) + k * 0.10 * sin(minf(PI, maxf(0.0, s) * 22.0)) - k * 1.05 * smoothstep(dur - 0.38, dur, t)
		var d: Vector3 = q[1]
		var b := Basis(Vector3.UP, atan2(d.x, d.z)) * Basis.from_scale(Vector3(k * 0.85, k, k * 0.85) if s > 0.0 else Vector3.ONE * 0.001)
		return Transform3D(b, (q[0] as Vector3) + Vector3.UP * y))


## Grietas que salen del golpe: oscuras, y con luz adentro mientras están frescas.
static func grietas(padre: Node, centro: Vector3, r: float, n: int, luz: Color, dur := 1.6, hacia := Vector3.ZERO) -> void:
	var capas := []
	for c in 2:
		capas.append([[], 1.0 if c == 0 else 0.42])
	for i in n:
		var a := TAU * i / n + randf_range(-0.35, 0.35)
		if hacia != Vector3.ZERO:
			a = atan2(hacia.x, hacia.z) + randf_range(-0.75, 0.75) * (0.3 + float(i) / n)
		var p := Vector3.ZERO
		var largo := r * randf_range(0.55, 1.0)
		var pasos := 5
		var w := 0.085 * r * 0.6
		for k in pasos:
			a += randf_range(-0.42, 0.42)
			var q := p + Vector3(sin(a), 0, cos(a)) * largo / pasos
			var lado := Vector3(cos(a), 0, -sin(a))
			for c in capas:
				var w0: float = w * (1.0 - float(k) / pasos) * float(c[1])
				var w1: float = w * (1.0 - float(k + 1) / pasos) * float(c[1])
				for x in [p - lado * w0, p + lado * w0, q + lado * w1, p - lado * w0, q + lado * w1, q - lado * w1]:
					(c[0] as Array).append(x)
			p = q
	var nodo := Kit.animado(padre, centro + Vector3.UP * 0.035, dur)
	var mats := []
	for c in 2:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = PackedVector3Array(capas[c][0])
		var me := ArrayMesh.new()
		me.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var m := Kit.mat_propio(Color(0.13, 0.09, 0.07, 0.85) if c == 0 else luz)
		m.disable_receive_shadows = true
		m.render_priority = c
		var mi := MeshInstance3D.new()
		mi.mesh = me
		mi.material_override = m
		mi.position.y = 0.012 * c
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodo.add_child(mi)
		mats.append(m)
	nodo.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		mats[0].albedo_color.a = 0.85 * (1.0 - smoothstep(0.6, 1.0, f))
		mats[1].albedo_color.a = 1.0 - smoothstep(0.05, 0.45, f)
		nodo.scale = Vector3.ONE * minf(1.0, 0.35 + f * 9.0)


static func polvo(padre: Node, p: Vector3, r: float, n := 16, sube := 0.35, tam := 0.55) -> void:
	Luz.soltar(padre, p + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.9, "n": n, "vida": 0.85, "color": TIERRA, "tam": [tam * 0.6, tam], "curva": "crece", "forma": "anillo", "r": r * 0.35, "afuera": true, "alza": sube,
			"vel": [r * 1.2, r * 2.1], "freno": r * 2.2, "gira": 40.0})


static func chispas(padre: Node, p: Vector3, n: int, rapidez: float, color := Luz.CHISPA, hacia := Vector3.ZERO, abre := 70.0, tam := 0.075) -> void:
	var d := {"tex": "trazo", "larga": 5.0, "tapa": 0.3, "n": n, "vida": 0.42, "color": color, "tam": [tam * 0.6, tam * 1.3], "vel": [rapidez * 0.5, rapidez], "grav": Vector3(0, -7.0, 0), "forma": "esfera", "r": 0.08}
	if hacia == Vector3.ZERO:
		d["afuera"] = true
		d["alza"] = 0.35
	else:
		d["dir"] = hacia
		d["abre"] = abre
	Luz.soltar(padre, p, d)


static func _calidad(q: Node3D) -> int:
	return int(q.vivo._calidad) if is_instance_valid(q.vivo) else 1


## Lo que sale de su cuerpo (la hoja, el pecho, la boca, el escudo) va a la medida de su porte; hasta dónde llega cada golpe no cambia con eso.
static func _porte(q: Node3D) -> float:
	return float(q.vivo.porte) if is_instance_valid(q.vivo) else 1.0


static func _es_ella(q: Node3D) -> bool:
	return is_instance_valid(q.vivo) and str(q.vivo.raza).ends_with("_hembra")


static func _tras(ctx: Dictionary, t: float, f: Callable) -> void:
	(ctx["escena"] as Node).get_tree().create_timer(t).timeout.connect(func() -> void:
		if is_instance_valid(ctx["quien"]) and is_instance_valid(ctx["escena"]):
			f.call())


static func _frente(q: Node3D) -> Vector3:
	return Vector3(sin(q.vivo.global_rotation.y), 0, cos(q.vivo.global_rotation.y))


static func _pecho_de(o, alto := 0.55) -> Vector3:
	var d = o.get("datos")
	var h: float = float(d["alto"]) if d is Dictionary and d.has("alto") else 1.9
	return (o as Node3D).global_position + Vector3.UP * h * alto


# ------------------------------------------------------------------ espada

## La vuelta entera: un aro de acero a la altura de la hoja y el pasto que se acuesta.
func tajo_giratorio(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var h := Vector3.UP * _porte(q)
	arco(e, q.global_position + h * 0.82, -(ctx["dir"] as Vector3), 1.75, 2.25, TAU * 0.98, 0.44, ACERO, 0.06, 0.40)
	_girar(q, 1.0, 0.35)
	polvo(e, q.global_position, 2.0, 18)
	_tras(ctx, 0.10, func() -> void: chispas(e, q.global_position + h * 0.85, 22, 7.0, CHISPA_FRIA))


## El juego lo hace girar entero (los pies los mueve su animación).
static func _girar(q: Node3D, vueltas: float, dur: float) -> void:
	var m: Node3D = q.vivo.get_parent()
	var r0 := m.rotation.y
	var a := Kit.animado(q, q.global_position, dur)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void: m.rotation.y = r0 + TAU * vueltas * f


## Una lanza de luz que sale por la punta y atraviesa cuatro bloques, con aros que se abren a su paso.
func estocada_del_leon(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var de: Vector3 = q.global_position + Vector3.UP * 0.92 * k0 + d * 0.9 * k0
	var largo := 3.2 - 0.9 * (k0 - 1.0)                              # sale de más adelante, pero llega hasta los mismos cuatro bloques
	var a := Kit.animado(e, de, 0.34)
	var haz := Luz.Haz.new(ACERO, Color.WHITE)
	a.add_child(haz)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var va := 1.0 - pow(1.0 - minf(1.0, f / 0.28), 2.0)
		haz.apuntar(de + d * (largo + 0.1) * smoothstep(0.35, 1.0, f), de + d * (0.3 + largo * va), 0.13 * (1.0 - smoothstep(0.3, 1.0, f)) + 0.01, 1.0 - smoothstep(0.5, 1.0, f))
	for k in 3:
		_tras(ctx, 0.02 + 0.035 * k, func() -> void: Luz.aro(e, de + d * (0.5 + 1.05 * k), d, 0.16, 1.30 - 0.18 * k, 0.34, Color(ACERO, 1.0)))
	chispas(e, de + d * 0.4, 16, 9.0, CHISPA_FRIA, d, 14.0)
	_tras(ctx, 0.09, func() -> void:
		Luz.destello(e, de + d * largo, 1.9, 0.22, Color(0.85, 0.95, 1.0, 0.95))
		chispas(e, de + d * (largo - 0.1), 14, 5.0, CHISPA_FRIA))


## Baja de lo más alto y el suelo se levanta en cuñas hacia adelante.
func golpe_partidor(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var c: Vector3 = q.global_position + d * (1.45 + 0.9 * (k0 - 1.0))        # donde cae la punta
	c.y = ctx["lanzador"]._suelo(c, c.y)
	arco(e, q.global_position + Vector3.UP * k0, d, 1.55 * k0, 1.75 * k0, 2.5, 0.30, ORO, 0.0, 0.46, false, 1.0, true)
	var lado := Vector3(d.z, 0, -d.x)
	var L := []
	for i in 12:                                                     # dos filas que se abren como una zarpa
		var x := 0.10 + 0.20 * (i / 2)
		var s := 1.0 if i % 2 else -1.0
		L.append([d * x + lado * s * (0.20 + 0.16 * (i / 2)), (d + lado * s * 0.9).normalized(), [0.42, 0.62, 0.86, 1.02, 0.80, 0.50][i / 2] * randf_range(0.88, 1.1), 0.016 * (i / 2)])
	cunas(e, c - d * 0.25, L)
	grietas(e, c, 1.7, 7, Color(1.0, 0.66, 0.20, 1.0), 1.6, d)
	piedras(e, c, 18, 5.6, 0.22, d * 0.5)
	polvo(e, c, 1.6, 16, 0.6, 0.7)
	Luz.onda(e, c + Vector3.UP * 0.06, 0.3, 2.1, 0.38, Color(1.0, 0.82, 0.45, 0.9))
	Luz.destello(e, c + Vector3.UP * 0.25, 1.7, 0.22, Color(1.0, 0.86, 0.50, 1.0))
	chispas(e, c + Vector3.UP * 0.2, 18, 7.0)
	if _calidad(q) < 2:
		Luz.relampago(e, c + Vector3.UP * 0.6, Color(1.0, 0.76, 0.36), 1.9, 4.0, 0.28)


## La medialuna del rey: nace en la hoja y se va cuatro bloques hacia adelante, y le queda la corona un momento sobre la cabeza.
func corte_del_rey(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var o: Vector3 = q.global_position + Vector3.UP * 0.80 * _porte(q)
	arco(e, o, d, 1.2, 4.15, 1.95, 0.52, ORO, 0.10, 0.34, false, 1.25, false, 0.62)
	_tras(ctx, 0.05, func() -> void: arco(e, o + Vector3.UP * 0.10, d, 0.9, 3.3, 1.7, 0.50, Color(1.0, 0.86, 0.46), -0.08, 0.26, false, 0.9, false, 0.50))
	_tras(ctx, 0.09, func() -> void: arco(e, o - Vector3.UP * 0.35, d, 0.9, 3.7, 1.8, 0.48, Color(1.0, 0.42, 0.10), 0.0, 0.20, false, 0.9, false, 0.34))
	for k in 5:
		var x := d.rotated(Vector3.UP, (k - 2) * 0.36)
		_tras(ctx, 0.10 + 0.02 * absf(k - 2), func() -> void:
			var p: Vector3 = q.global_position + x * 2.7
			p.y = ctx["lanzador"]._suelo(p, q.global_position.y)
			Luz.soltar(e, p + Vector3.UP * 0.15, {"tex": "humo", "tapa": 0.9, "n": 4, "vida": 0.7, "color": TIERRA, "tam": [0.35, 0.6], "curva": "crece", "dir": x + Vector3.UP * 0.4, "abre": 25.0, "vel": [1.5, 3.0], "freno": 3.0})
			chispas(e, p + Vector3.UP * 0.6, 7, 5.0, Luz.CHISPA, x, 35.0))
	if _calidad(q) < 2:
		Luz.relampago(e, o + d * 1.2, Color(1.0, 0.80, 0.40), 2.1, 6.0, 0.35)
	_corona(q, 1.5)


static func _corona(q: Node3D, dur: float) -> void:
	var alto: float = 2.28 + q.vivo.sobra()
	var a := Kit.animado(q, q.global_position + Vector3.UP * (alto + 0.07), dur)
	var c := pieza("Corona", null, _es_ella(q))
	a.add_child(c)
	var t := [0.0]
	a.paso = func(n: Node3D, f: float, dt: float) -> void:
		t[0] += dt
		var s := float(t[0])
		n.position = Vector3(0, alto + 0.05 * sin(s * 3.0) + 0.9 * pow(1.0 - minf(1.0, s / 0.22), 2.0), 0)
		c.rotation.y = s * 1.6
		c.scale = Vector3.ONE * (1.0 + 0.25 * sin(minf(1.0, s / 0.35) * PI)) * (1.0 - smoothstep(0.86, 1.0, f)) + Vector3.ONE * 0.001
	Luz.soltar(a, a.global_position, {"tex": "destello", "tapa": 0.2, "n": 10, "vida": 0.6, "dura": dur * 0.7, "color": Luz.ORO, "tam": [0.06, 0.15], "forma": "anillo", "r": 0.3, "vel": [0.1, 0.4], "curva": "brilla"})


## Dos medialunas cruzadas.
func tajo_doble(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var h := Vector3.UP * 0.95 * _porte(q)
	arco(e, q.global_position + h, d, 1.45, 1.95, 2.3, 0.30, ACERO, -0.62, 0.42)
	chispas(e, q.global_position + h + d * 1.5, 10, 6.0, CHISPA_FRIA, d + Vector3(d.z, 0.4, -d.x), 40.0)
	_tras(ctx, 0.2, func() -> void:
		arco(e, q.global_position + h, d, 1.5, 2.1, 2.3, 0.32, Color(0.75, 0.92, 1.0), 0.62, 0.46, true)
		Luz.destello(e, q.global_position + h + d * 1.6, 1.25, 0.18, Color(0.88, 0.96, 1.0, 0.95))
		chispas(e, q.global_position + h + d * 1.5, 14, 6.5, CHISPA_FRIA, d + Vector3(-d.z, 0.4, d.x), 40.0))


## Cinco vueltas: un remolino de acero que levanta el polvo.
func torbellino_de_acero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var h := Vector3.UP * _porte(q)
	_girar(q, 5.0, 1.5)
	for k in 5:
		_tras(ctx, maxf(0.01, 0.3 * k), func() -> void:
			arco(q, q.global_position + h * (0.62 + 0.10 * k), -_frente(q), 1.8, 2.5, TAU * 0.98, 0.46, ACERO.lerp(Color.WHITE, 0.12 * k), 0.10 if k % 2 else -0.10, 0.34)
			arco(q, q.global_position + h * (1.25 + 0.16 * k), _frente(q), 1.0 + 0.10 * k, 1.5 + 0.12 * k, TAU * 0.98, 0.42, Color(0.80, 0.92, 1.0), 0.0, 0.18, false, 0.55)
			chispas(e, q.global_position + h * 0.8, 12, 8.0, CHISPA_FRIA)
			polvo(e, q.global_position, 2.2, 10, 0.25, 0.6))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.2, {"tex": "humo", "tapa": 0.85, "n": 26, "vida": 0.9, "dura": 1.35, "color": TIERRA, "tam": [0.3, 0.6], "curva": "crece", "forma": "anillo", "r": 1.1, "dir": Vector3.UP, "abre": 20.0, "vel": [0.8, 2.4]})


# ------------------------------------------------------------------ cuerpo a cuerpo

## Corre con el hombro del león por delante: polvo, viento y, al chocar, el mordisco de oro.
func embestida(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	Luz.soltar(q, q.global_position + Vector3.UP * 0.12, {"tex": "humo", "tapa": 0.9, "n": 34, "vida": 0.8, "dura": 0.42, "color": TIERRA, "tam": [0.35, 0.75], "curva": "crece", "forma": "esfera", "r": 0.25, "dir": Vector3.UP - d, "abre": 30.0, "vel": [0.5, 1.8], "freno": 1.5})
	var k0 := _porte(q)
	Luz.soltar(q, q.global_position + Vector3.UP * 0.9 * k0 - d * 0.3, {"tex": "trazo", "larga": 7.0, "tapa": 0.3, "n": 26, "vida": 0.30, "dura": 0.38, "color": Luz.ORO, "tam": [0.05, 0.10], "forma": "esfera", "r": 0.55 * k0, "dir": -d, "abre": 6.0, "vel": [3.0, 6.0]})
	grietas(e, q.global_position, 0.7, 5, Color(1.0, 0.7, 0.3, 0.0), 0.9)
	piedras(e, q.global_position - d * 0.2, 5, 3.0, 0.11, -d)
	var visto := {"escena": e, "quien": q, "dir": d}
	ctx["al_chocar"] = func(obj) -> void:
		if not is_instance_valid(q) or not is_instance_valid(e):
			return
		var p: Vector3 = _pecho_de(obj) if obj != null and is_instance_valid(obj) else q.global_position + Vector3.UP * k0 + d * 0.8 * k0
		_mordisco(visto, p, d)
	if ctx["solo_visual"]:
		_tras(ctx, 0.35, func() -> void: (ctx["al_chocar"] as Callable).call(ctx["principal"]))


## La cabeza del león salta de la hombrera, muerde y se deshace.
static func _mordisco(ctx: Dictionary, p: Vector3, d: Vector3) -> void:
	var e: Node = ctx["escena"]
	if _es_ella(ctx["quien"]):                                 # ella no muerde: llega con la zarpa por delante y deja las tres marcas
		for k in 3:
			var lado := d.cross(Vector3.UP).normalized() * (0.30 - 0.30 * k)
			_tras(ctx, 0.03 * k, func() -> void: arco(e, p - d * 0.95 + lado + Vector3.UP * (0.12 - 0.10 * k), d, 0.95, 1.30, 1.9, 0.40, Color(1.0, 0.80, 0.42) if k != 1 else Color(1.0, 0.45, 0.62), 0.55, 0.20, false, 1.0, true, 0.10))
	else:
		_leon(e, p - d * 0.75, d, 0.50, 0.42, true)
	Luz.aro(e, p, d, 0.2, 1.25, 0.32, Color(1.0, 0.80, 0.40, 1.0))
	Luz.destello(e, p, 1.9, 0.24, Color(1.0, 0.86, 0.50, 1.0))
	chispas(e, p, 26, 7.5)
	if _calidad(ctx["quien"]) < 2:
		Luz.relampago(e, p, Color(1.0, 0.76, 0.36), 1.9, 4.5, 0.3)


## El león de luz. muerde: cierra las fauces de golpe; si no, ruge con ellas abiertas · gira: sale mirando hacia ese lado y barre el rugido hasta adelante.
static func _leon(padre: Node, p: Vector3, hacia: Vector3, tam: float, dur: float, muerde := false, gira := 0.0, de_ella := false) -> Kit.Animado:
	var a := Kit.animado(padre, p, dur)
	var cab := Node3D.new()
	a.add_child(cab)
	var x := {}
	var mats := []
	for n in ["LeonMelena3", "LeonMelena2", "LeonMelena1", "LeonMelena0", "Leon", "LeonQuijada"]:
		var m := ShaderMaterial.new()
		m.shader = ESPIRITU
		var mi := pieza(n, m, de_ella)
		if n == "LeonQuijada":
			mi.position = Vector3(0, -0.150, 0.020)
		elif n != "Leon":
			mi.position = Vector3(0, 0.02, [0.06, -0.08, -0.22, -0.34][int(n[-1])])
		mi.sorting_offset = -0.02 * float(["Leon", "LeonQuijada", "LeonMelena0", "LeonMelena1", "LeonMelena2", "LeonMelena3"].find(n))
		cab.add_child(mi)
		x[n] = mi
		mats.append(m)
	a.rotation.y = atan2(hacia.x, hacia.z)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		var t := f * dur
		var sale := 1.0 - pow(1.0 - minf(1.0, t / (0.09 if muerde else 0.17)), 3.0)
		var abre := 0.0
		if muerde:
			abre = 34.0 * (1.0 - smoothstep(0.10, 0.17, t))
		else:
			abre = 33.0 * smoothstep(0.03, 0.20, t) + 2.2 * sin(t * 62.0) * smoothstep(0.15, 0.25, t)
		cab.rotation.y = gira * (1.0 - smoothstep(0.30, 0.78, t))
		(x["LeonQuijada"] as Node3D).rotation.x = deg_to_rad(abre)
		(x["Leon"] as Node3D).rotation.x = deg_to_rad(-abre * 0.22)
		cab.scale = Vector3.ONE * tam * lerpf(0.25, 1.0, sale) * (1.0 + 0.10 * f)
		cab.position.z = (0.30 * sale if muerde else 0.12 * sin(t * 58.0) * 0.10) + 0.25 * tam * f
		for i in 4:
			var me: Node3D = x["LeonMelena%d" % i]
			var late := 1.0 + (0.05 + 0.03 * i) * sin(t * (26.0 - 3.0 * i) + i * 1.4)
			me.scale = Vector3(late, late, 1.0) * lerpf(0.4, 1.0, clampf(sale * 1.3 - 0.1 * i, 0.0, 1.0))
			me.rotation.z = 0.06 * sin(t * 11.0 + i * 1.9)
		var se_va := smoothstep(0.62, 1.0, f)
		for m in mats:
			m.set_shader_parameter("alfa", 0.92 * minf(1.0, f * 9.0))
			m.set_shader_parameter("abre", se_va)
	a.paso.call(a, 0.0, 0.0)
	return a


## Con el pomo, en plena cara: un fogonazo seco y las estrellas que le quedan dando vueltas.
func golpe_de_pomo(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var o = ctx["principal"]
	var hay: bool = o != null and is_instance_valid(o)
	var p: Vector3 = _pecho_de(o, 0.75) if hay else q.global_position + (Vector3.UP + (ctx["dir"] as Vector3)) * 1.1 * _porte(q)
	Luz.destello(e, p, 1.7, 0.20, Color(1.0, 0.97, 0.85, 1.0))
	Luz.aro(e, p, ctx["dir"], 0.12, 0.95, 0.26, Color(1.0, 0.92, 0.65, 1.0))
	chispas(e, p, 16, 6.0)
	if hay and (o as Node3D).global_position.distance_to(q.global_position) < 3.4:
		var alto: float = _pecho_de(o, 1.0).y - (o as Node3D).global_position.y + 0.28
		var b := muchas(o, (o as Node3D).global_position + Vector3.UP * alto, "Estrella", 4, 1.3, func(i: int, t: float) -> Transform3D:
			var a := TAU * i / 4.0 + t * 6.5
			var s := 0.26 * minf(1.0, t * 9.0) * (1.0 - smoothstep(1.05, 1.3, t))
			return Transform3D(Basis(Vector3.UP, a + PI / 2.0) * Basis.from_scale(Vector3.ONE * maxf(s, 0.001)), Vector3(cos(a) * 0.42, 0.06 * sin(a * 2.0), sin(a) * 0.42)))
		b.name = "Mareo"


## Salta y cae: el suelo se abre en rueda.
func salto_aplastante(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var t := float(ctx["t_impacto"])
	polvo(e, q.global_position, 1.0, 10, 0.3, 0.45)
	_tras(ctx, t, func() -> void:
		var p := q.global_position
		p.y = ctx["lanzador"]._suelo(p, p.y)
		var L := []
		for i in 11:
			var a := TAU * i / 11.0 + randf_range(-0.12, 0.12)
			var x := Vector3(sin(a), 0, cos(a))
			L.append([x * randf_range(1.15, 1.45), x, randf_range(0.42, 0.72), 0.03])
		for i in 8:
			var a := TAU * i / 8.0 + 0.3
			var x := Vector3(sin(a), 0, cos(a))
			L.append([x * randf_range(1.95, 2.25), x, randf_range(0.26, 0.42), 0.09])
		cunas(e, p, L, 1.15)
		grietas(e, p, 2.4, 9, Color(1.0, 0.62, 0.22, 1.0), 1.8)
		piedras(e, p, 16, 5.0, 0.19)
		polvo(e, p, 2.6, 26, 0.35, 0.95)
		Luz.onda(e, p + Vector3.UP * 0.07, 0.5, 2.9, 0.42, Color(1.0, 0.84, 0.55, 0.9))
		if _calidad(q) < 2:
			Luz.relampago(e, p + Vector3.UP * 0.7, Color(1.0, 0.72, 0.36), 2.6, 4.5, 0.3))


# ------------------------------------------------------------------ voz

## El grito sale de la boca en ondas rojas y a cada enemigo le queda el «!» encima.
func grito_de_guerra(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var s: Vector3 = q.global_position
	var k0 := _porte(q)
	for k in 3:
		_tras(ctx, 0.06 + 0.11 * k, func() -> void:
			Luz.onda(e, s + Vector3.UP * (0.07 + 0.01 * k), 0.4, 5.1 - 0.7 * k, 0.60, Color(1.0, 0.13 + 0.10 * k, 0.07, 1.0))
			var b := s + (Vector3.UP * 1.42 + _frente(q) * 0.42) * k0
			Luz.aro(e, b, _frente(q) + Vector3.UP * 0.12, 0.12, 0.95 + 0.25 * k, 0.34, Color(1.0, 0.28, 0.14, 1.0)))
	Luz.soltar(e, s + Vector3.UP * k0, {"tex": "llama", "n": 16, "vida": 0.45, "color": Luz.FURIA, "tam": [0.2, 0.42], "curva": "llama", "forma": "esfera", "r": 0.35, "afuera": true, "alza": 0.5, "vel": [1.5, 3.0], "freno": 2.0})
	polvo(e, s, 2.4, 14, 0.2, 0.5)
	for o in (ctx["lanzador"] as Lanzador).en_circulo(s, 5.0, q):
		_admira(o)


static func _admira(o: Node3D) -> void:
	var alto: float = _pecho_de(o, 1.0).y - o.global_position.y + 0.55
	var a := Kit.animado(o, o.global_position + Vector3.UP * alto, 4.0)
	var mi := pieza("Admira")
	a.add_child(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 4.0
		n.position = Vector3(0, alto + 0.05 * sin(t * 9.0), 0)
		var s := 0.85 * (1.0 + 0.55 * exp(-t * 7.0) * cos(t * 24.0)) * minf(1.0, t * 14.0) * (1.0 - smoothstep(3.7, 4.0, t))
		mi.scale = Vector3.ONE * maxf(s, 0.001)
		mi.rotation = Vector3(0, t * 1.2, 0.10 * sin(t * 13.0) * exp(-t))


## Ruge, y el león de la hombrera ruge con él, enorme, sobre su cabeza.
func rugido(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var d: Vector3 = ctx["dir"]
	var k0 := _porte(q)
	var hombro: Vector3 = q.global_position + Vector3.UP * 1.5 * k0
	_tras(ctx, 0.20, func() -> void:
		var c: Vector3 = q.global_position + (Vector3.UP * 2.62 + d * 0.15) * k0
		_leon(e, c, d, k0, 1.55, false, deg_to_rad(-138.0), _es_ella(q))        # sale mirando al que lo mira de atrás, y barre hacia adelante
		for k in 4:
			_tras(ctx, 0.16 + 0.20 * k, func() -> void:
				var h := d.rotated(Vector3.UP, deg_to_rad(-138.0) * (1.0 - smoothstep(0.30, 0.78, 0.16 + 0.20 * k)))
				Luz.aro(e, c + (h * 0.75 - Vector3.UP * 0.25) * k0, h, 0.25, 1.5 + 0.12 * k, 0.40, Color(1.0, 0.78, 0.36, 0.85)))
		Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.5, 3.0, 0.55, Color(1.0, 0.72, 0.30, 0.9))
		polvo(e, q.global_position, 2.3, 16, 0.25, 0.55)
		if _calidad(q) < 2:
			Luz.relampago(e, c, Color(1.0, 0.76, 0.36), 2.2, 6.5, 1.3)
		_tras(ctx, 1.30, func() -> void: Luz.soltar(e, c, {"tex": "destello", "tapa": 0.25, "n": 30, "vida": 0.9, "color": Luz.ORO, "tam": [0.08, 0.22], "forma": "bola", "r": 0.75, "afuera": true, "vel": [0.6, 2.0], "freno": 1.4, "grav": Vector3(0, 0.6, 0), "curva": "brilla"})))
	Luz.soltar(e, hombro, {"tex": "destello", "tapa": 0.2, "n": 14, "vida": 0.35, "color": Luz.ORO, "tam": [0.06, 0.16], "forma": "esfera", "r": 0.3, "dir": Vector3.UP, "abre": 25.0, "vel": [2.0, 4.0]})
	# seis segundos con el corazón encendido: brasas de oro que le suben por la espalda
	Luz.soltar(q, q.global_position + Vector3.UP * 0.9 * k0, {"tex": "chispa", "tapa": 0.25, "n": 22, "vida": 0.95, "dura": 5.4, "color": Luz.ORO, "tam": [0.05, 0.12], "forma": "caja", "caja": Vector3(0.36, 0.6, 0.30) * k0, "dir": Vector3.UP, "abre": 14.0, "vel": [0.6, 1.5], "curva": "brilla"})
	q.vivo.encender(6.0, 0.16)


# ------------------------------------------------------------------ aguantar

## Planta el mandoble y se levanta un escudo de luz de acero, con la pata del león, que lo acompaña tres segundos.
func muro_de_acero(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var m := ShaderMaterial.new()
	m.shader = ESPIRITU
	m.set_shader_parameter("tinte", Color(0.62, 0.84, 1.0))
	m.set_shader_parameter("borde", Color(0.80, 0.94, 1.0))
	var k0 := _porte(q)
	var a := Kit.animado(q, q.global_position, 3.0)
	var lista := []
	for k in 3:
		var mi := pieza("Escudo", m, _es_ella(q))
		a.add_child(mi)
		lista.append(mi)
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 3.0
		var fr := _frente(q)
		n.global_position = q.global_position
		n.rotation.y = atan2(fr.x, fr.z)
		var se_va := smoothstep(2.72, 3.0, t)
		m.set_shader_parameter("alfa", 0.80 + 0.08 * sin(t * 7.0))
		m.set_shader_parameter("abre", se_va)
		for k in 3:
			var mi: Node3D = lista[k]
			var s := t - 0.20 - 0.07 * absf(k - 1)
			var sale := clampf(s / 0.14, 0.0, 1.0)
			var ang := (k - 1) * 0.74
			mi.position = Vector3(sin(ang) * 1.12, 0.98 - 1.15 * (1.0 - sale) + 0.07 * sin(minf(PI, maxf(0.0, s) * 16.0)), cos(ang) * 1.12 - 0.12) * k0
			mi.rotation.y = ang
			mi.scale = Vector3.ONE * ((1.02 if k == 1 else 0.86) * maxf(0.001, sale)) * k0
	_tras(ctx, 0.22, func() -> void:
		var p: Vector3 = q.global_position + _frente(q) * 0.9 * k0
		grietas(e, p, 0.9, 6, Color(0.6, 0.85, 1.0, 1.0), 1.2)
		polvo(e, p, 1.2, 12, 0.4, 0.5)
		Luz.onda(e, p + Vector3.UP * 0.06, 0.2, 1.9, 0.38, Color(0.60, 0.85, 1.0, 0.95))
		chispas(e, p + Vector3.UP * 0.1, 12, 5.0, CHISPA_FRIA))


## Respira hondo: las hojas del bosque le suben en espiral y el pecho se le enciende.
func segundo_aliento(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var k0 := _porte(q)
	_hojas(q, 26, 1.5, func(i: int, t: float, az: float) -> Array:
		var s := t - 0.035 * i * 0.6
		var u := clampf(s / 0.95, 0.0, 1.0)
		var a := TAU * (i / 26.0) * 3.0 + s * 5.4
		return [(Vector3(cos(a), 0, sin(a)) * lerpf(1.05, 0.38, u) + Vector3.UP * (0.1 + 2.25 * u)) * k0, 0.36 * sin(PI * u) * (0.7 + 0.5 * az)])
	Luz.onda(ctx["escena"], q.global_position + Vector3.UP * 0.06, 1.9, 0.4, 0.55, Color(0.55, 1.0, 0.40, 0.85))
	Luz.soltar(q, q.global_position + Vector3.UP * 0.4, {"tex": "destello", "tapa": 0.2, "n": 26, "vida": 0.8, "dura": 0.9, "color": SAVIA, "tam": [0.07, 0.17], "forma": "anillo", "r": 0.75, "dir": Vector3.UP, "abre": 8.0, "vel": [1.0, 2.2], "curva": "brilla"})
	_tras(ctx, 0.45, func() -> void:
		var p: Vector3 = q.global_position + (Vector3.UP * 1.15 + _frente(q) * 0.38) * k0
		Luz.destello(ctx["escena"], p, 1.7, 0.55, Color(0.62, 1.0, 0.45, 0.9), "suave")
		Luz.destello(ctx["escena"], p, 1.5, 0.40, Color(0.90, 1.0, 0.70, 1.0))
		if _calidad(q) < 2:
			Luz.relampago(ctx["escena"], p, Color(0.55, 1.0, 0.40), 2.4, 4.0, 0.7))


## Hojas que se mueven con él. donde(i, segundos, azar) -> [lugar, tamaño].
static func _hojas(q: Node3D, n: int, dur: float, donde: Callable) -> void:
	var az := []
	for i in n:
		az.append(randf())
	var a := muchas(q, q.global_position, "Hoja", n, dur, func(i: int, t: float) -> Transform3D:
		var r: Array = donde.call(i, t, az[i])
		var g := t * (2.6 + 2.0 * float(az[i])) + i * 1.7
		return Transform3D(Basis.from_euler(Vector3(g, g * 0.7 + i, sin(g) * 0.8)) * Basis.from_scale(Vector3.ONE * maxf(0.001, float(r[1]))), r[0]))
	a.position = Vector3.ZERO


## Una cúpula de placas de luz que se arma desde el suelo, y con cada latido lo cura.
func fortaleza(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	if _domo == null:
		_domo = _malla_domo()
	var m := ShaderMaterial.new()
	m.shader = CUPULA
	var a := Kit.animado(q, q.global_position, 6.0)
	var mi := MeshInstance3D.new()
	mi.mesh = _domo
	mi.material_override = m
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.scale = Vector3(1.75, 1.75 + 2.6 * (_porte(q) - 1.0), 1.75)         # más alta con el más grande: que le quepan las orejas
	a.add_child(mi)
	var latidos := [0]
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var t := f * 6.0
		n.position = Vector3.ZERO
		mi.rotation.y = t * 0.12
		m.set_shader_parameter("armada", smoothstep(0.15, 0.85, t) * (1.0 - smoothstep(5.5, 6.0, t)))
		var u := fmod(t, 1.0)
		m.set_shader_parameter("pulso", exp(-u * 5.0) if t > 0.9 else 0.0)
		if int(t) > latidos[0]:
			latidos[0] = int(t)
			if int(t) < 6:
				Luz.onda(q, q.global_position + Vector3.UP * 0.06, 1.75, 0.4, 0.5, Color(0.60, 1.0, 0.42, 0.7))
				Luz.soltar(q, q.global_position + Vector3.UP * 0.3, {"tex": "destello", "tapa": 0.2, "n": 9, "vida": 0.9, "color": SAVIA, "tam": [0.08, 0.17], "forma": "anillo", "r": 0.8, "dir": Vector3.UP, "abre": 6.0, "vel": [0.9, 1.7], "curva": "brilla"})
	_hojas(q, 14, 6.0, func(i: int, t: float, z: float) -> Array:
		var u := fposmod(t * (0.30 + 0.10 * z) + z * 3.0, 1.0)
		var g := TAU * i / 14.0 + t * 1.3
		return [Vector3(cos(g), 0, sin(g)) * (1.15 - 0.35 * u) + Vector3.UP * (0.1 + 1.9 * u), 0.20 * sin(PI * u) * smoothstep(0.5, 1.0, t) * (1.0 - smoothstep(5.4, 6.0, t))])
	_tras(ctx, 0.15, func() -> void:
		Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.4, 2.2, 0.5, Color(1.0, 0.84, 0.42, 0.95))
		polvo(e, q.global_position, 1.7, 12, 0.25, 0.5))


## Media esfera de placas triangulares, cada una suelta: UV = lugar dentro de la placa, COLOR = cuándo le toca y su azar.
static func _malla_domo() -> ArrayMesh:
	var f := (1.0 + sqrt(5.0)) / 2.0
	var v := []
	for p in [[-1, f, 0], [1, f, 0], [-1, -f, 0], [1, -f, 0], [0, -1, f], [0, 1, f], [0, -1, -f], [0, 1, -f], [f, 0, -1], [f, 0, 1], [-f, 0, -1], [-f, 0, 1]]:
		v.append(Vector3(p[0], p[1], p[2]).normalized())
	var caras := []
	for c in [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]:
		caras.append([v[c[0]], v[c[1]], v[c[2]]])
	for k in 2:
		var otras := []
		for c in caras:
			var a: Vector3 = ((c[0] + c[1]) as Vector3).normalized()
			var b: Vector3 = ((c[1] + c[2]) as Vector3).normalized()
			var d: Vector3 = ((c[2] + c[0]) as Vector3).normalized()
			otras.append_array([[c[0], a, d], [a, c[1], b], [d, b, c[2]], [a, b, d]])
		caras = otras
	var az := RandomNumberGenerator.new()
	az.seed = 4
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in caras:
		var m: Vector3 = (c[0] + c[1] + c[2]) / 3.0
		if m.y < 0.02:
			continue
		st.set_color(Color(clampf(m.y, 0.0, 1.0), az.randf(), 0.0))
		st.set_normal(m.normalized())
		for i in 3:
			st.set_uv([Vector2(1, 0), Vector2(0, 1), Vector2(0, 0)][i])
			st.add_vertex((c[i] as Vector3).lerp(m, 0.045))
	return st.commit()


## Melena, cola y filo en llamas (las pone personaje_vivo.gd) y las hojas del bosque girando a su alrededor.
func furia_del_bosque(ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var e: Node = ctx["escena"]
	var k0 := _porte(q)
	_hojas(q, 16, 10.0, func(i: int, t: float, z: float) -> Array:
		var g := TAU * i / 16.0 + t * (1.9 + 0.5 * z)
		var s := minf(1.0, maxf(0.0, t - 0.35 - 0.02 * i) * 3.0) * (1.0 - smoothstep(9.5, 10.0, t))
		return [(Vector3(cos(g), 0, sin(g)) * (1.05 + 0.18 * sin(t * 1.7 + i)) + Vector3.UP * (1.05 + 0.55 * sin(t * 1.3 + i * 2.1))) * k0, 0.21 * s * (0.8 + 0.4 * z)])
	_tras(ctx, 0.45, func() -> void:
		Luz.onda(e, q.global_position + Vector3.UP * 0.07, 0.4, 3.4, 0.55, Color(1.0, 0.46, 0.12, 1.0))
		Luz.soltar(e, q.global_position + Vector3.UP * 0.25, {"tex": "llama", "n": 30, "vida": 0.6, "color": Luz.FUEGO, "tam": [0.35, 0.75], "curva": "llama", "forma": "anillo", "r": 0.6, "afuera": true, "alza": 0.55, "vel": [2.5, 4.6], "freno": 5.0})
		chispas(e, q.global_position + Vector3.UP * 0.9 * k0, 34, 7.0)
		polvo(e, q.global_position, 2.4, 16, 0.3, 0.6)
		if _calidad(q) < 2:
			Luz.relampago(e, q.global_position + Vector3.UP * 1.2 * k0, Color(1.0, 0.52, 0.18), 4.0, 7.0, 0.5))
	Luz.soltar(q, q.global_position + Vector3.UP * k0, {"tex": "chispa", "tapa": 0.25, "n": 34, "vida": 1.1, "dura": 9.6, "color": Luz.CHISPA, "tam": [0.05, 0.12], "forma": "caja", "caja": Vector3(0.42, 0.75, 0.42) * k0, "dir": Vector3.UP, "abre": 18.0, "vel": [0.8, 2.0], "curva": "brilla"})
