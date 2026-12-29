extends RefCounted
## Lo que comparten las recetas del Mastín tibetano Berserker y Chamán (recetas_berserker.gd y recetas_chaman.gd): sus piezas sueltas, las luces que lo siguen y las cosas que
## salen del suelo. Las piezas (arte3d/vivos/perro_mastin_tibetano/efectos_clases.glb) las hace herramientas/mastin_tibetano_clases_efectos.py.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Leon := preload("res://juego3d/habilidades/recetas_leon.gd")
const Montana := preload("res://juego3d/habilidades/recetas_montana.gd")
const Paladin := preload("res://juego3d/habilidades/recetas_paladin.gd")
const AGUA_VIVA := preload("res://juego3d/materiales/agua_viva.gdshader")
const PIEZAS := "res://arte3d/vivos/perro_mastin_tibetano/efectos_clases.glb"

static var _mallas := {}


## ¿Lleva puesto el modelo de esa clase? (con otra raza, o mientras esté apagado, salen las recetas de siempre)
static func con_clase(q, clase: String) -> bool:
	return is_instance_valid(q) and q.get("vivo") != null and is_instance_valid(q.vivo) and str(q.vivo.clase) == clase and not q.vivo._dc.is_empty()


# ------------------------------------------------------------------ piezas

static func malla(nombre: String) -> Mesh:
	if _mallas.is_empty():
		var g: Node = (load(PIEZAS) as PackedScene).instantiate()
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			_mallas[String(mi.name)] = mi.mesh
		g.free()
	return _mallas[nombre] if _mallas.has(nombre) else Montana.malla(nombre)


static func pieza(nombre: String, mat: Material = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = malla(nombre)
	mi.material_override = mat if mat != null else Leon.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


## Muchas piezas iguales que se mueven solas: donde(i, segundos) -> Transform3D. Se borra a los `dur`.
static func muchas(padre: Node, pos: Vector3, nombre: String, n: int, dur: float, donde: Callable, mat: Material = null) -> Kit.Animado:
	var a := Kit.animado(padre, pos, dur)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = malla(nombre)
	mm.instance_count = n
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat if mat != null else Leon.mate()
	mi.lod_bias = 128.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 14, 18))
	a.add_child(mi)
	a.paso = func(nodo: Kit.Animado, _f: float, _dt: float) -> void:
		for i in n:
			mm.set_instance_transform(i, donde.call(i, nodo.t))
	a.paso.call(a, 0.0, 0.0)
	return a


## Cosas que brotan del suelo, se mecen y se vuelven a meter. L: [lugar, giro, tamaño, atraso]. Salen pasándose un poco, como todo lo que empuja la tierra.
static func brota(padre: Node, centro: Vector3, nombre: String, L: Array, dur: float, sale := 0.16, hunde := 0.35, mece := 0.03, mat: Material = null) -> Kit.Animado:
	return muchas(padre, centro, nombre, L.size(), dur, func(i: int, t: float) -> Transform3D:
		var q: Array = L[i]
		var s := t - float(q[3])
		if s <= 0.0:
			return Montana.NADA
		var u := minf(1.0, s / sale) - 1.0
		var k := (1.0 + 2.70158 * u * u * u + 1.70158 * u * u) * (1.0 - smoothstep(dur - hunde, dur - 0.02, t))
		var b: Basis = q[1]
		b = b * Basis(Vector3.RIGHT, mece * sin(s * 5.0 + i * 1.7)) * Basis(Vector3.BACK, mece * cos(s * 4.1 + i * 2.3))
		return Transform3D(b * Basis.from_scale(Vector3(lerpf(0.55, 1.0, k), 1.0, lerpf(0.55, 1.0, k)) * maxf(0.001, k * float(q[2]))), q[0]), mat)


## Hacia ese lado: adelante es +Z. acuesta: cuánto se inclina hacia allá.
static func hacia(d: Vector3, acuesta := 0.0, ladea := 0.0) -> Basis:
	return Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, acuesta) * Basis(Vector3.BACK, ladea)


## De luz: deja ver a través, con el canto encendido.
static func de_luz(color: Color, borde: Color, alfa := 0.92, pinta := 0.66) -> ShaderMaterial:
	return Paladin._luz_de(color, borde, alfa, pinta)


# ------------------------------------------------------------------ pegado a él

static func porte(q: Node3D) -> float:
	return Leon._porte(q)


static func calidad(q: Node3D) -> int:
	return Leon._calidad(q)


static func frente(q: Node3D) -> Vector3:
	return Leon._frente(q)


static func tras(ctx: Dictionary, t: float, f: Callable) -> void:
	Paladin._tras(ctx, t, f)


static func suelo(ctx: Dictionary, p: Vector3) -> Vector3:
	return Paladin._suelo(ctx, p)


static func sacude(q: Node3D, fuerza: float, dur: float) -> void:
	Paladin._sacude(q, fuerza, dur)


static func hocico(q: Node3D) -> Vector3:
	return q.vivo.lugar("Cabeza") * Vector3(0, 0.02, 0.44)


static func palma(q: Node3D) -> Vector3:
	return q.vivo.lugar("ManoD") * (q.vivo._v(q.vivo._d["palma"]["D"]) as Vector3)


## Un nodo que va pegado a un lugar suyo (donde() -> Vector3): de ahí cuelgan las chispas y el humo que va dejando.
static func sigue(e: Node, q: Node3D, dur: float, donde: Callable) -> Kit.Animado:
	var a := Kit.animado(e, donde.call(), dur)
	a.paso = func(n: Node3D, _f: float, _dt: float) -> void:
		if is_instance_valid(q) and is_instance_valid(q.get("vivo")):
			n.global_position = donde.call()
	return a


## Un hilo de luz que recorre un camino y se apaga: viento, agua que da vueltas. camino(f de 0 a 1) dice en qué lugar del mundo va (Vector3.INF: en ninguno); espera, cuánto tarda en partir.
static func hilo(e: Node, espera: float, dur: float, camino: Callable, segundos: float, grosor: float, color: Color, fuego := false) -> void:
	var c: Node = Luz.cinta(e, fuego, segundos, grosor, color)
	c.punta = 0.45
	var a := Kit.animado(e, Vector3.ZERO, espera + dur)
	a.paso = func(n: Kit.Animado, _f: float, _dt: float) -> void:
		if is_instance_valid(c) and n.t >= espera:
			var p: Vector3 = camino.call(clampf((n.t - espera) / dur, 0.0, 1.0))
			if p.is_finite():
				c.agregar(p)
	a.tree_exiting.connect(func() -> void:
		if is_instance_valid(c):
			c.sigue = false)


## Él mismo hecho luz, haciendo lo que él hace, que se agranda y se va: el eco de un grito.
static func eco(q: Node3D, color: Color, borde: Color, crece: float, dur: float, alfa := 0.60) -> Kit.Animado:
	var m := de_luz(color, borde, alfa, 1.0)
	m.set_shader_parameter("cuerpo", 0.18)
	var s: Node3D = q.vivo.silueta(m)
	var a := Kit.animado(q, q.global_position, dur)
	a.add_child(s)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		if not is_instance_valid(q) or not is_instance_valid(q.get("vivo")):
			return
		var k := lerpf(1.02, crece, 1.0 - pow(1.0 - f, 2.4))
		q.vivo.acomoda(s, q.global_position + Vector3.UP * 0.75 * porte(q), k)
		m.set_shader_parameter("alfa", alfa * (1.0 - smoothstep(0.10, 1.0, f)))
	a.paso.call(a, 0.0, 0.0)
	return a


## Dónde le pega al que tiene enfrente (o el aire de adelante, si no hay nadie).
static func blanco(ctx: Dictionary, alto := 0.52, lejos := 1.45) -> Vector3:
	var o = ctx.get("principal")
	var q: Node3D = ctx["quien"]
	var d: Vector3 = ctx["dir"]
	if o != null and is_instance_valid(o) and (o as Node3D).global_position.distance_to(q.global_position) < 4.2:
		return Leon._pecho_de(o, alto) - d * 0.30
	return q.global_position + d * lejos * porte(q) + Vector3.UP * 0.95 * porte(q)


## La marca de un corte: una hoz de luz que se dibuja de golpe donde pegó y se borra por la cola. d: hacia dónde pega · ang: 0 acostado, 90° parado.
static func corte(e: Node, p: Vector3, d: Vector3, ang: float, largo: float, dur: float, color: Color, nucleo := Color(1.0, 0.95, 0.86)) -> void:
	var lado := Vector3(d.z, 0, -d.x)
	var v := (lado * cos(ang) + Vector3.UP * sin(ang)).normalized()
	var m := ShaderMaterial.new()
	m.shader = Leon.FILO
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("nucleo", nucleo)
	m.set_shader_parameter("tapa", 0.8)
	var mi := MeshInstance3D.new()
	mi.mesh = Leon._malla_arco(1.25, 0.16, 0.22)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.scale = Vector3.ONE * largo * 0.85
	var a := Kit.animado(e, p - d * largo * 0.80, dur)
	a.basis = Basis(v, d.cross(v), d)
	a.add_child(mi)
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		m.set_shader_parameter("cabeza", minf(1.0, f / 0.22))
		m.set_shader_parameter("cola", smoothstep(0.45, 1.0, f) * 0.92)
		m.set_shader_parameter("alfa", 1.6 * (1.0 - smoothstep(0.55, 1.0, f)))
	a.paso.call(a, 0.0, 0.0)


# ------------------------------------------------------------------ hojas, savia y agua

const SAVIA := [[0.0, Color(0.90, 1.0, 0.62, 0.0)], [0.18, Color(0.74, 1.0, 0.44, 1.0)], [0.65, Color(0.36, 0.92, 0.32, 0.85)], [1.0, Color(0.10, 0.62, 0.22, 0.0)]]
const MUSGO := Color(0.42, 0.95, 0.34)


## Hojas de las suyas que siguen un camino: donde(i, segundos, azar) -> [lugar, tamaño]. padre: un aliado, él o la escena.
static func hojas(padre: Node3D, centro: Vector3, n: int, dur: float, donde: Callable) -> void:
	for tono in 3:
		var az := []
		for i in n:
			az.append(randf())
		muchas(padre, centro, "Hoja%d" % tono, ceili(n / 3.0), dur, func(i: int, t: float) -> Transform3D:
			var j := i * 3 + tono
			var z: float = az[j % n]
			var r: Array = donde.call(j, t, z)
			var g := t * (2.6 + 2.4 * z) + j * 1.7
			return Transform3D(Basis.from_euler(Vector3(g, g * 0.7 + j, sin(g) * 0.8)) * Basis.from_scale(Vector3.ONE * maxf(0.001, float(r[1]))), r[0]))


## Lo que se le ve al que curan: las hojas le suben girando, la savia brilla y a los pies le salen flores.
static func cura(e: Node, o: Node3D, fuerte := 1.0) -> void:
	if not is_instance_valid(o):
		return
	var alto: float = Leon._pecho_de(o, 1.0).y - o.global_position.y
	hojas(o, o.global_position, 15, 1.35, func(i: int, t: float, z: float) -> Array:
		var s := t - 0.022 * i
		var u := clampf(s / 0.95, 0.0, 1.0)
		var g := TAU * i / 15.0 * 2.0 + s * 5.2
		return [Vector3(cos(g), 0, sin(g)) * lerpf(0.95, 0.42, u) + Vector3.UP * (0.08 + alto * 1.1 * u), (1.0 + 0.5 * z) * sin(PI * u)])
	var L := []
	for i in 7:
		var g := TAU * i / 7.0 + randf_range(-0.25, 0.25)
		L.append([Vector3(cos(g), 0, sin(g)) * randf_range(0.55, 0.95) + Vector3.UP * 0.05, hacia(Vector3(cos(g), 0, sin(g)), 0.35), randf_range(0.8, 1.25), 0.05 * i])
	brota(e, o.global_position, "Flor", L, 2.2, 0.20, 0.5, 0.06)
	Luz.onda(e, o.global_position + Vector3.UP * 0.06, 0.3, 1.5 * fuerte, 0.6, Color(MUSGO, 0.95))
	Luz.soltar(o, o.global_position + Vector3.UP * 0.35, {"tex": "destello", "tapa": 0.25, "n": int(26 * fuerte), "vida": 0.95, "dura": 0.55, "color": SAVIA, "tam": [0.09, 0.22], "forma": "anillo", "r": 0.55, "dir": Vector3.UP, "abre": 14.0, "vel": [0.8, 1.9]})
	Luz.destello(e, o.global_position + Vector3.UP * alto * 0.55, 2.3 * fuerte, 0.55, Color(0.55, 1.0, 0.42, 0.75), "suave")
	Luz.destello(e, o.global_position + Vector3.UP * alto * 0.55, 1.7 * fuerte, 0.30, Color(0.92, 1.0, 0.74, 1.0))


const AGUA := Color(0.30, 0.74, 1.0)
const CLARA := Color(0.88, 0.99, 1.0)


## El material de lo que está hecho de agua. hacia: para dónde corren las vetas, en las medidas de la pieza.
static func de_agua(corre_hacia := Vector3(0, 0, -1), corre := 2.6, junta := 6.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = AGUA_VIVA
	m.set_shader_parameter("hacia", corre_hacia)
	m.set_shader_parameter("corre", corre)
	m.set_shader_parameter("junta", junta)
	return m


## Un chorro de agua, de una boca a un punto: se apunta en cada cuadro.
class Chorro extends MeshInstance3D:
	static var _tubo: ArrayMesh = null
	var m := ShaderMaterial.new()

	func _init(ancho0: float, ancho1: float) -> void:
		m.shader = AGUA_VIVA
		m.set_shader_parameter("tubo", 1.0)
		m.set_shader_parameter("ancho0", ancho0)
		m.set_shader_parameter("ancho1", ancho1)
		material_override = m
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		extra_cull_margin = 9.0
		top_level = true
		if _tubo == null:
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for k in 41:
				for i in 17:
					var a := TAU * i / 16.0
					st.set_uv(Vector2(i / 16.0, k / 40.0))
					st.set_normal(Vector3(cos(a), 0, sin(a)))
					st.add_vertex(Vector3(cos(a) * 0.2, k / 40.0, sin(a) * 0.2))
			for k in 40:
				for i in 16:
					var q := k * 17 + i
					for x in [q, q + 1, q + 17, q + 1, q + 18, q + 17]:
						st.add_index(x)
			_tubo = st.commit()
		mesh = _tubo

	func apuntar(desde: Vector3, hasta: Vector3) -> void:
		var d := hasta - desde
		var l := d.length()
		visible = l > 0.08
		if not visible:
			return
		var y := d / l
		var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
		global_transform = Transform3D(Basis(x, y * l, x.cross(y)), desde)
		m.set_shader_parameter("largo", l)


## Un reventón de agua: la corona de chorros, los manotazos, las gotas y la espuma, y el suelo que queda mojado. f: qué tan grande.
static func salpica(e: Node, p: Vector3, f: float, cal: int, moja := true) -> void:
	var q := 1.0 if cal < 2 else (0.55 if cal == 2 else 0.25)
	if moja:
		Luz.mancha(e, p + Vector3.UP * 0.03, 1.35 * f, 3.0, Color(0.09, 0.14, 0.20, 0.22))
	Luz.onda(e, p + Vector3.UP * 0.06, 0.3 * f, 1.8 * f, 0.45, Color(0.45, 0.88, 1.0, 0.9))
	Luz.destello(e, p + Vector3.UP * 0.5 * f, 2.6 * f, 0.30, Color(0.30, 0.74, 1.0, 0.55), "suave")
	Luz.soltar(e, p + Vector3.UP * 0.35 * f, {"tex": "humo", "tapa": 0.95, "n": maxi(4, int(12 * q)), "vida": 0.55, "r": 0.30 * f, "abre": 180.0, "vel": [1.0 * f, 3.0 * f], "freno": 4.0, "grav": Vector3(0, 1.2, 0), "tam": [0.45 * f, 1.0 * f], "curva": "crece", "color": Luz.ESPUMA})
	Luz.soltar(e, p + Vector3.UP * 0.12, {"tex": "chorro", "tapa": 1.0, "larga": 2.5, "n": maxi(6, int(24 * q)), "vida": 0.65, "forma": "anillo", "r": 0.35 * f, "hueco": 0.4, "afuera": true, "alza": 1.9, "abre": 20.0, "vel": [2.2 * f, 6.0 * f], "grav": Vector3(0, -12, 0), "tam": [0.13 * f, 0.30 * f], "curva": "baja", "color": Luz.AGUA})
	Luz.soltar(e, p + Vector3.UP * 0.3 * f, {"tex": "gotita", "tapa": 1.0, "larga": 1.6, "n": int(44 * q), "vida": 0.85, "r": 0.25 * f, "abre": 95.0, "vel": [2.0 * f, 6.4 * f], "freno": 0.8, "grav": Vector3(0, -11, 0), "tam": [0.04, 0.13], "curva": "brilla", "color": Luz.GOTA})
	for t in ["salpica", "salpica2"]:
		Luz.soltar(e, p + Vector3.UP * 0.3 * f, {"tex": t, "tapa": 1.0, "n": maxi(2, int(4 * q)), "vida": 0.50, "r": 0.2 * f, "abre": 88.0, "vel": [1.6 * f, 4.4 * f], "freno": 1.8, "grav": Vector3(0, -9, 0), "tam": [0.28 * f, 0.60 * f], "curva": "baja", "color": Luz.AGUA, "gira": 130.0})
	if cal < 2:
		Luz.soltar(e, p + Vector3.UP * 0.4 * f, {"tex": "burbuja", "tapa": 0.8, "n": 10, "vida": 1.4, "r": 0.5 * f, "abre": 180.0, "vel": [0.4, 1.8], "freno": 2.4, "grav": Vector3(0, 0.6, 0), "tam": [0.07, 0.20], "curva": "brilla", "color": Luz.BURBUJA})
		Luz.relampago(e, p + Vector3.UP * 0.6 * f, Color(0.45, 0.85, 1.0), 1.4, 4.0 * f, 0.30)
