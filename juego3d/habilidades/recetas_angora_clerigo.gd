extends RefCounted
## Los quince milagros del Angora clérigo, él y ella (juego3d/jugador/personaje_vivo.gd), y el tiro de su bastón. Conservan los tamaños, los alcances y los tiempos de
## juego/datos/habilidades.json; cambia el dibujo: vidrios de colores como los de su lámpara, sellos de tulipanes y plumas. Él en azul y turquesa, ella en rosado y coral.
##
## Las piezas están en arte3d/vivos/gato_angora[_hembra]/efectos.glb (las hace herramientas/angora2_milagros.py, que también tiene cada milagro escrito como lo ve la película).
## Cada uno es una función de Milagro que en cada cuadro dice dónde va cada pieza, con `t` desde que empieza el gesto. Lo que es igual en todos los magos (seguir la mano, repetir la pieza
## en una sola malla, el azar que se repite) es de recetas_esfinge.gd.
## Los tulipanes cuentan el tiempo: en lo que dura en el suelo brota uno por segundo, y se van cerrando de a uno. En la Barrera sagrada, lo mismo con los seis azulejos.
##
##   cargar()  el gesto empezó (lanzador.gd, mostrar_carga): lo que junta en la zarpa, o lo que se va abriendo arriba del otro
##   dibujar() salió
##   tiro()    el ataque básico: una estrella de vidrio con cola de plumas

const Esfinge := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const Son := preload("res://juego3d/audio/son.gd")
const PIEZAS := ["res://arte3d/vivos/gato_angora/efectos.glb", "res://arte3d/vivos/gato_angora_hembra/efectos.glb"]      # las de él y las de ella
## En qué segundo sale cada uno, y cuánto dura entero.
const SALE := {
	"luz_curativa": [0.80, 2.9], "circulo_de_luz": [0.20, 6.8], "bendicion": [0.20, 6.0], "oracion": [1.50, 4.2], "renacer": [0.20, 2.9],
	"escudo_de_luz": [0.20, 7.0], "purificar": [0.20, 1.9], "luz_cegadora": [0.20, 1.5], "barrera_sagrada": [0.20, 7.0], "santuario": [0.20, 6.2],
	"rayo_sagrado": [0.20, 1.5], "martillo_de_luz": [0.20, 2.6], "chispas_santas": [0.20, 2.0], "estrella_fugaz": [0.20, 2.5], "juicio": [0.20, 2.6],
}
const SE_CARGAN := ["luz_curativa", "oracion"]                       # las que muestran algo mientras las carga
const DE_ALIADO := ["luz_curativa", "oracion", "renacer", "purificar"]
const LO_SIGUEN := ["escudo_de_luz", "barrera_sagrada"]              # la burbuja va con él
const LUCES := {"O": Color(1.0, 0.78, 0.36), "B": Color(0.92, 0.96, 1.0), "C": Color(0.45, 0.78, 1.0)}
## Los materiales: [cómo, color, alfa]. Los de luz, tal como se ven en pantalla (lo que pasa de 1 se corta, y pasado 1,1 deja resplandor); en los haces y los bordes, cuánto le suman a lo
## de atrás; en los mate, el color y la luz propia, lineales.
const MATERIAL := {
	"Oro": ["luz", Vector3(1.16, 0.71, 0.18)], "OroLuz": ["luz", Vector3(1.24, 0.90, 0.42)], "Santa": ["luz", Vector3(1.26, 1.20, 1.04)], "Cielo": ["luz", Vector3(0.27, 0.66, 1.14)],
	"CieloLuz": ["luz", Vector3(0.80, 1.08, 1.20)], "Coral": ["luz", Vector3(1.14, 0.42, 0.32)], "Turq": ["luz", Vector3(0.24, 0.98, 0.90)],
	"Blanca": ["mate", Vector3(0.86, 0.90, 0.98), Vector3(0.24, 0.27, 0.34), 0.8], "Nube": ["mate", Vector3(0.62, 0.72, 0.92), Vector3(0.10, 0.15, 0.27), 0.8],
	"Marfil": ["mate", Vector3(0.90, 0.84, 0.72), Vector3(0.15, 0.12, 0.07), 0.6], "OroM": ["mate", Vector3(0.98, 0.62, 0.16), Vector3(0.26, 0.13, 0.015), 0.45],
	"Pena": ["mate", Vector3(0.30, 0.30, 0.34), Vector3(0.030, 0.030, 0.042), 1.0], "Hoja": ["mate", Vector3(0.10, 0.52, 0.42), Vector3(0.02, 0.16, 0.12), 0.7],
	"VitA": ["velo", Vector3(1.0, 0.74, 0.26), 0.36], "VitT": ["velo", Vector3(0.24, 0.90, 0.84), 0.36], "VitC": ["velo", Vector3(1.0, 0.44, 0.34), 0.36], "VitB": ["velo", Vector3(0.30, 0.58, 1.0), 0.36],
	"VeloO": ["velo", Vector3(0.96, 0.86, 0.58), 0.12], "VeloB": ["velo", Vector3(0.88, 0.95, 1.0), 0.15], "VeloA": ["velo", Vector3(0.55, 0.84, 1.0), 0.45],
	"HazO": ["haz", Vector3(0.74, 0.60, 0.33)], "HazB": ["haz", Vector3(0.68, 0.67, 0.64)], "HazC": ["haz", Vector3(0.36, 0.60, 0.72)],
	"BordeO": ["borde", Vector3(0.66, 0.44, 0.13)], "BordeB": ["borde", Vector3(0.48, 0.54, 0.60)], "Fulgor": ["fulgor", Vector3(0.54, 0.42, 0.20)],
}
## Los que en ella son otros.
const DE_ELLA := {
	"Cielo": ["luz", Vector3(1.14, 0.42, 0.72)], "CieloLuz": ["luz", Vector3(1.22, 0.90, 1.04)], "Nube": ["mate", Vector3(0.94, 0.70, 0.82), Vector3(0.26, 0.12, 0.18), 0.8],
	"VitB": ["velo", Vector3(1.0, 0.52, 0.74), 0.36], "VeloB": ["velo", Vector3(1.0, 0.92, 0.96), 0.15], "VeloA": ["velo", Vector3(1.0, 0.70, 0.84), 0.45], "HazC": ["haz", Vector3(0.72, 0.44, 0.58)], "BordeB": ["borde", Vector3(0.60, 0.51, 0.56)],
}


## ¿Es él, con su modelo?
static func es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).begins_with("gato_angora") and quien.vivo.clase == ""


## ¿Es un milagro, y lo lanza él?
static func tiene(id: String, quien) -> bool:
	return id.begins_with("angora__") and SALE.has(id.get_slice("__", 1)) and es_el(quien)


static func cargar(quien: Node3D, id: String, segundos: float) -> Node3D:
	cortar(quien)
	var n := id.get_slice("__", 1)
	if not n in SE_CARGAN or not quien.is_inside_tree():
		return null
	var m := _milagro(quien, n, quien.get_tree().current_scene if quien.get_tree().current_scene != null else quien.get_parent())
	m.sale = float(SALE[n][0])
	m.cargando = true
	m.ritmo = (m.sale - 0.2) / maxf(0.1, segundos)
	m.vence = segundos + 0.9
	quien.set_meta("magia_cargando", m)
	return m


static func cortar(quien: Node3D) -> void:
	Esfinge.cortar(quien)


static func dibujar(id: String, ctx: Dictionary) -> void:
	var n := id.get_slice("__", 1)
	var q: Node3D = ctx["quien"]
	cortar(q)
	var m := _milagro(q, n, ctx["escena"])
	m.sale = float(SALE[n][0])
	m.t = m.sale
	m.fin = float(SALE[n][1])
	m.empezar(ctx)


## El tiro del bastón. Devuelve cuánto tarda, igual que AtaqueBasico.disparar.
static func tiro(padre: Node, quien: Node3D, hasta: Vector3, al_llegar: Callable, segundos: float) -> float:
	var m := _milagro(quien, "tiro", padre)
	m.al_llegar = al_llegar
	m.a = m._estrella()
	m.b = m.to_local(hasta)
	m.vuela = maxf(0.05, segundos)
	m.fin = m.vuela + 0.8
	return m.vuela


## Pide las piezas antes de que hagan falta.
static func adelanta(ella := false) -> void:
	var de: String = PIEZAS[int(ella)]
	if not Plumas.mallas.has(int(ella)) and ResourceLoader.exists(de) and ResourceLoader.load_threaded_get_status(de) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(de)


static func _milagro(quien: Node3D, que: String, padre: Node) -> Milagro:
	var m := Milagro.new()
	m.quien = quien
	m.que = que
	m.ella = es_el(quien) and str(quien.vivo.raza).ends_with("_hembra")
	var c = quien.get("_calidad_visual")
	m.calidad = clampi(int(c), 0, 3) if c != null else (int(quien.vivo._calidad) if quien.get("vivo") != null and is_instance_valid(quien.vivo) else 1)
	padre.add_child(m)
	m.mirar(Esfinge.Piezas.frente(quien))
	return m


## Las piezas del .glb con los materiales del juego, una vez para todos: las de él (0) y las de ella (1).
class Plumas extends RefCounted:
	static var mallas := {}
	static var _mats := {}

	static func malla(nombre: String, ella: bool) -> Mesh:
		var k := int(ella)
		if not mallas.has(k):
			var de: String = PIEZAS[k]
			var pedida := ResourceLoader.load_threaded_get_status(de) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE
			var e: Node = ((ResourceLoader.load_threaded_get(de) if pedida else load(de)) as PackedScene).instantiate()
			var suyas := {}
			for mi: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
				var me := mi.mesh
				for s in me.get_surface_count():
					var mt := me.surface_get_material(s)
					me.surface_set_material(s, _material(mt.resource_name if mt != null else "Oro", ella))
				suyas[String(mi.name)] = me
			e.free()
			for h in ["HazO", "HazB", "HazC"]:                # los haces: un cilindro sin tapas, de 0 a 1 de alto
				var c := CylinderMesh.new()
				c.top_radius = 1.0
				c.bottom_radius = 1.0
				c.height = 1.0
				c.radial_segments = 28
				c.rings = 4
				c.cap_top = false
				c.cap_bottom = false
				var am := ArrayMesh.new()
				var arr := c.get_mesh_arrays()
				var p: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for i in p.size():
					p[i].y += 0.5
				arr[Mesh.ARRAY_VERTEX] = p
				am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
				am.surface_set_material(0, _material(h, ella))
				suyas[h] = am
			mallas[k] = suyas
		return mallas[k].get(nombre)

	static func _material(cual: String, ella: bool) -> Material:
		var nombre := cual + ("_ella" if ella and DE_ELLA.has(cual) else "")
		if not _mats.has(nombre):
			var d: Array = DE_ELLA[cual] if ella and DE_ELLA.has(cual) else MATERIAL.get(cual, MATERIAL["Oro"])
			if d[0] == "mate":
				var s := StandardMaterial3D.new()
				s.vertex_color_use_as_albedo = true
				s.albedo_color = Color(d[1].x, d[1].y, d[1].z).linear_to_srgb()
				s.roughness = d[3]
				s.emission_enabled = true
				s.emission = Color(d[2].x, d[2].y, d[2].z).linear_to_srgb()
				_mats[nombre] = s
			else:
				var m := ShaderMaterial.new()
				m.shader = load("res://juego3d/materiales/magia_%s.gdshader" % ("borde" if d[0] == "fulgor" else d[0]))
				if d[0] == "velo":
					m.set_shader_parameter("color", Vector4(d[1].x, d[1].y, d[1].z, d[2]))
				else:
					m.set_shader_parameter("color", d[1])
				if d[0] == "fulgor":
					m.set_shader_parameter("al_medio", true)
				_mats[nombre] = m
		return _mats[nombre]


## Un milagro en marcha. Su lugar es el del clérigo al empezar, con +Z hacia donde lo lanza, y todo está en esas medidas (bloques).
class Milagro extends Esfinge.Magia:
	var D := 6.0
	var aliados: Array = []                  # los que estaban cerca al lanzarlo: [nodo, alto]

	func empezar(ctx: Dictionary) -> void:
		mec = ctx["mec"]
		lanz = ctx["lanzador"]
		mirar(ctx["dir"])
		R = float(mec.get("radio", 1.0))
		D = float(mec.get("duracion", 6.0))
		if mec.has("duracion"):
			fin = sale + D + 0.85
		var o = ctx.get("aliado") if que in DE_ALIADO else ctx.get("principal")
		victima = o if o != null and is_instance_valid(o) else (quien if que in DE_ALIADO else null)
		alto = _alto_de(victima)
		c = to_local(ctx["punto"])
		c.y = _piso(c)
		b = _pecho(victima) if victima != null else Vector3(c.x, _piso(c) + 1.0, c.z)
		a = _estrella()
		vuela = maxf(0.06, float(ctx.get("t_impacto", 0.3)))
		if que in ["circulo_de_luz", "bendicion", "santuario"]:
			aliados.append([quien, 2.0])
			for x in quien.get_tree().get_nodes_in_group("aliado_combate"):
				if x is Node3D and x != quien and x.global_position.distance_to(quien.global_position) < R + 0.3:
					aliados.append([x, 2.0])
		elif que in LO_SIGUEN:                                # la burbuja de siempre (Estados.escudo) no se dibuja: esta es más linda
			ctx["color_escudo"] = Color(1.0, 0.86, 0.45, 0.0)
			ctx["borde_escudo"] = Color(1.0, 0.86, 0.45, 0.0)
		var yo: WeakRef = weakref(self)
		ctx["al_golpe"] = func(x: Node3D) -> void:
			var m = yo.get_ref()
			if m != null and is_instance_valid(x):
				m.golpes.append([m.t, m.to_local(x.global_position), m._alto_de(x), x])
		if que == "chispas_santas":
			ctx["al_saltar"] = func(_de: Vector3, x: Node3D, _n: int) -> void:
				var m = yo.get_ref()
				if m != null and is_instance_valid(x):
					m.puntos.append([m.t, m.to_local(x.global_position) + Vector3.UP * m._alto_de(x) * 0.92, x])
		_process(0.0)

	func _process(dt: float) -> void:
		if que in LO_SIGUEN and is_instance_valid(quien):
			global_position = quien.global_position
		super(dt)

	func _exit_tree() -> void:
		pass

	# ---------------------------------------------------------------- ayudas

	func _lista(n: String) -> Array:
		if not _este.has(n):
			_este[n] = []
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Plumas.malla(n, ella)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.lod_bias = 128.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.custom_aabb = AABB(Vector3(-14, -4, -14), Vector3(28, 22, 30))
			add_child(mi)
			_mm[n] = mi
		return _este[n]

	func _alumbra(p: Vector3, que_luz: String, e: float) -> void:
		if e > float(_brilla[0]):
			_brilla = [e, p, LUCES[que_luz]]

	## La luz de su bastón: la lámpara de él, el tulipán de ella. Sin bastón, la palma.
	func _estrella() -> Vector3:
		var v = _vivo()
		if v == null:
			return Vector3(-0.45, 1.95, 0.55)
		return to_local(v.lugar("LuzB").origin if v._esq != null and v.con_arma and v._esq.find_bone("LuzB") >= 0 else v.punta_arma())

	## Dónde está ahora el que recibe el milagro.
	func _el() -> Vector3:
		if victima != null and is_instance_valid(victima):
			c = to_local(victima.global_position)
		return c

	func _de(x: Array) -> Vector3:
		return to_local((x[0] as Node3D).global_position) if is_instance_valid(x[0]) else Vector3(0, -50, 0)

	static func rebota(u: float) -> float:
		return 1.0 + 0.22 * exp(-6.0 * u) * sin(11.0 * u) if u > 0.0 else 0.0

	static func crece(w: float, T := 0.22) -> float:
		return 0.0 if w <= 0.0 else suave(w / T) * (1.0 + 0.16 * exp(-9.0 * w) * cos(16.0 * w))

	static func sd(g: float) -> Vector3:                      # hacia dónde mira el que está a g de la ronda
		return Vector3(sin(g), 0, cos(g))

	## Chispitas que nacen, suben y se apagan, una y otra vez, entre t0 y t1.
	func _polvo_luz(t0: float, t1: float, n: int, k0: int, e: float, donde: Callable, pieza := "Brillo") -> void:
		if t <= t0 or t >= t1 + 0.3:
			return
		var k := suave((t - t0) / 0.2) * suave((t1 + 0.3 - t) / 0.3)
		for i in _n(n):
			var q := _az(11, k0, i)
			var T := q.randf_range(0.7, 1.3)
			var u := fposmod((t - t0) / T + q.randf(), 1.0)
			_p(pieza, donde.call(i, u, q), ry(3.0 * u + i), e * q.randf_range(0.6, 1.35) * nace(u, 0.25, 0.4) * k)

	## Las crucecitas que suben en caracol alrededor del que se cura.
	func _cruces(t0: float, p: Vector3, h: float, n: int, r := 0.55, dura := 1.0, k0 := 0, e := 0.20) -> void:
		if t <= t0 or t > t0 + dura + 0.06 * n:
			return
		for i in _n(n):
			var q := _az(12, k0, i)
			var w := (t - t0 - 0.055 * i) / (dura * q.randf_range(0.75, 1.0))
			var g := TAU * (float(i) / n * 2.4 + 0.55 * w) + k0
			if w > 0.0 and w < 1.0:
				_p("Cruz", p + dir_(g) * r * (1.0 - 0.25 * w) + Y * (0.15 + h * 1.12 * rapido(w * 0.75)), ry(2.2 * t + i), e * q.randf_range(0.75, 1.2) * nace(w, 0.18, 0.40))

	## Plumas que bajan meciéndose, llegan al suelo, descansan un momento y se apagan.
	func _plumas(t0: float, p: Vector3, n: int, r: float, h_: float, k0: int, e := 0.34, cae := 0.75, pieza := "", dura := 9.0, quedan := 0.5, reparte := 1.6) -> void:
		if t <= t0 or t > t0 + dura:
			return
		for i in _n(n):
			var q := _az(13, k0, i)
			var g := q.randf_range(0.0, TAU)
			var d := r * sqrt(q.randf())
			var h := h_ * q.randf_range(0.75, 1.15)
			var w := t - t0 - q.randf_range(0.0, reparte)
			var T := h / (cae * q.randf_range(0.8, 1.25))
			var f := q.randf_range(1.5, 2.3)
			var ph := q.randf_range(0.0, TAU)
			var tam := q.randf_range(0.8, 1.2)
			if w <= 0.0:
				continue
			var y := maxf(0.05, h - h * w / T)
			var k := suave(w / 0.25) * (1.0 - suave((w - T - quedan) / 0.4)) * (1.0 - suave((t - t0 - dura + 0.4) / 0.4))
			if k <= 0.01:
				continue
			var v := minf(w, T)
			var m := sin(TAU * v / f + ph)
			var giro := ry(g + 0.5 * v) * (rz(PI * 0.5) * rx(PI * 0.5) if y < 0.06 else rz(deg_to_rad(66.0 + 34.0 * m)) * rx(deg_to_rad(30.0 * m)))
			_p(pieza if pieza != "" else "Pluma%d" % (i % 2), p + dir_(g) * d + dir_(ph) * 0.24 * m + Y * y, giro, e * tam * k)

	## Los tulipanes de luz del suelo: uno por segundo que dura. Brotan uno detrás de otro y se van cerrando de a uno.
	func _velas(t0: float, p: Vector3, n: int, r: float, dura: float, e := 1.0) -> void:
		for i in n:
			var g := TAU * i / n
			var x := p + sd(g) * r
			x.y = _piso(x)
			var w := t - t0 - 0.05 * i
			var ap := t0 + dura * (i + 1) / n
			var k := crece(w, 0.18) * (1.0 - suave((t - t0 - dura - 0.15) / 0.35))
			if k <= 0.01:
				continue
			var ab := suave((w - 0.05) / 0.35) * (1.0 - 0.55 * suave((t - ap + 0.15) / 0.3))          # se abre, y al llegarle la hora se cierra
			_q("Vela", x, ry(g), Vector3(0.60 + 0.80 * ab, 1.35, 0.60 + 0.80 * ab) * e * k)
			var f := suave((w - 0.10) / 0.12) * (1.0 - suave((t - ap + 0.10) / 0.10))
			if f > 0.01:
				var s := 1.0 + 0.10 * sin(TAU * (3.1 * t + i * 0.37)) + 0.06 * sin(TAU * (7.3 * t + i * 0.71))
				_q("Flama", x + Y * 0.36 * e * k, ry(g + 0.4 * sin(5.0 * t + i)), Vector3(0.26, 0.30 * s, 0.26) * e * f)
				_q("HazO", x, I, Vector3(0.24, 0.62, 0.24) * e * f)
			elif t > ap - 0.05:
				_una("apaga%d" % i, func() -> void: _suena("ang_sopla", x, -6.0, 1.0 + 0.03 * i))
			var u := (t - ap) / 0.8
			if u > 0.0 and u < 1.0:
				_p("Pluma%d" % (i % 2), x + Y * (0.45 * e + 0.75 * u) + Vector3(0.10 * sin(7.0 * u), 0, 0), ry(3.0 * u) * rz(0.5 * sin(6.0 * u)), 0.24 * e * nace(u, 0.2, 0.5))

	## Reventón de luz: el destello, la onda y chispas con peso.
	func _estallido(t0: float, p: Vector3, r: float, k0 := 0, malla := "O", n := 10, con_onda := true, vy0 := 2.0, vy1 := 4.0, brilla := true) -> void:
		var w := t - t0
		if w <= 0.0 or w > 0.9:
			return
		var u := w / 0.30
		if brilla and u < 1.0:
			_p("Dest" + malla, p, ry(k0 + 2.0 * u) * rx(u), r * nace(u, 0.15, 0.70))
		u = w / 0.50
		if con_onda and u < 0.9:
			_q("Onda" + malla, plano(p) + Y * (_piso(p) + 0.02), ry(k0), Vector3(1, 0.6 + 0.6 * (1.0 - u), 1) * r * (0.25 + rapido(u)))
		for i in _n(n):
			var q := _az(14, k0, i)
			var T := q.randf_range(0.45, 0.80)
			var g := q.randf_range(0.0, TAU)
			var v := q.randf_range(1.2, 2.6) * sqrt(r)
			var vy := q.randf_range(vy0, vy1)
			if w < T:
				_p("BrilloC" if malla == "C" else "Brillo", p + dir_(g) * v * w + Y * maxf(0.05 - p.y, vy * w - 4.9 * w * w), ry(9.0 * w + i) * rx(5.0 * w), 0.11 * (1.0 - w * w / (T * T)))

	func _pedazos(t0: float, p: Vector3, r: float, n := 26) -> void:
		var w := t - t0
		if w <= 0.0 or w >= 0.75:
			return
		_una("quiebra", func() -> void: _suena("ang_quiebra", p, 0.0))
		var g := PI * (3.0 - sqrt(5.0))
		for i in _n(n):
			var y := 1.0 - 2.0 * (i + 0.5) / n
			var rr := sqrt(1.0 - y * y)
			var d := Vector3(rr * cos(g * i), y, rr * sin(g * i))
			var q := _az(15, i)
			var x := p + d * (r + 1.7 * q.randf_range(0.6, 1.2) * w) - Y * 3.2 * w * w
			x.y = maxf(0.05, x.y)
			_p(["Esquirla", "EsquirlaT", "EsquirlaC"][i % 3], x, lleva(Z, d) * rz(7.0 * w * q.randf_range(-1.0, 1.0) + i) * rx(8.0 * w), 0.26 * q.randf_range(0.7, 1.3) * (1.0 - pow(w / 0.75, 2.0)))
		if w < 0.28:
			_p("DestO", p, ry(w), 1.4 * nace(w / 0.28, 0.15, 0.7))

	func _cubitos(p: Vector3, r: float, n: int, gx: float, gz: float, v: float) -> void:
		var A := rx(deg_to_rad(gx)) * rz(deg_to_rad(gz))
		for i in n:
			var g := TAU * i / n + v * t
			_p("Cubito", p + A * (dir_(g) * r), A * ry(-g) * rx(2.0 * t + i), 0.085 * (1.0 + 0.35 * sin(TAU * (1.3 * t + i * 3.0 / n))))

	# ---------------------------------------------------------------- lo que junta mientras carga

	func _carga_luz_curativa() -> void:                       # una lamparita de vidrios que se le prende en la zarpa, y las plumitas de luz que se le juntan
		var m := _mano()
		var k := suave((t - 0.24) / 0.34)
		_una("junta", func() -> void: _suena("ang_junta", m, -4.0))
		if k > 0.0:
			var s := 1.0 + 0.12 * sin(TAU * t * 7.0)
			_p("Farol", m + Y * 0.24, ry(2.0 * t), 0.42 * s * k)
			_p("BordeO", m + Y * 0.22, I, 0.34 * k * (1.0 + 0.06 * sin(TAU * t * 5.0)))
			_alumbra(m + Y * 0.2, "O", 1.2 * k)
		for i in 7:
			var w := (t - 0.16 - 0.055 * i) / 0.40
			var g := TAU * (i / 7.0 * 2.0 + 0.7 * w)
			if w > 0.0 and w < 1.0:
				_p("Pluma%d" % (i % 2), m + dir_(g) * 0.85 * pow(1.0 - w, 1.2) + Y * (0.18 + 0.55 * (1.0 - w)), ry(g) * rz(1.2 - w), 0.24 * nace(w, 0.2, 0.25))

	func _carga_oracion() -> void:                            # reza: el suelo se le enciende alrededor
		var k := suave((t - 0.30) / 0.5)
		_una("reza", func() -> void: _suena("ang_reza", Y, -3.0))
		if k > 0.0:
			_polvo_luz(0.3, 9.0, 14, 1, 0.08, func(_i: int, u: float, q: Esfinge.Dado) -> Vector3:
				var g := TAU * (q.randf() + 0.4 * u)
				return dir_(g) * (0.85 - 0.3 * u) + Y * (0.1 + 2.3 * u))
			_p("Sello", Y * 0.01, ry(0.8 * t), 1.05 * k)
			_q("HazO", O, I, Vector3(0.98 * k, 0.9, 0.98 * k))
			_alumbra(Vector3(0, 1.2, 0.5), "O", 1.0 * k)

	# ---------------------------------------------------------------- sanación

	func _luz_curativa() -> void:
		var p := _el()
		var h := alto
		var de := _mano() + Y * 0.2
		if t < sale + 0.02:
			a = de
		var u := (t - sale) / 0.16
		if u < 1.0:
			var hasta := p + Y * h * 1.05
			var x := a.lerp(hasta, u) + Y * 0.55 * sin(PI * u)
			_p("Farol", x, ry(9.0 * t) * rz(0.4 * sin(9.0 * t)), 0.46)
			for i in range(1, 7):
				var v := u - 0.07 * i
				if v > 0.0:
					_p("Brillo", a.lerp(hasta, v) + Y * 0.55 * sin(PI * v), ry(i), 0.13 * (1.0 - i / 8.0))
			_alumbra(x, "O", 1.6)
		var t1 := sale + 0.13
		var w := t - t1
		var k := crece(w, 0.18) * (1.0 - suave((w - 0.75) / 0.45))
		if k > 0.01:
			_una("cura", func() -> void: _suena("ang_cura", p + Y, 0.0))
			_q("HazO", p, I, Vector3(0.78 * k, h * 1.70, 0.78 * k))
			_q("HazB", p, I, Vector3(0.46 * k, h * 2.1, 0.46 * k))
			_q("Espiral", p, ry(-4.2 * t), Vector3(0.72 * k, h * 1.25 * suave(w / 0.4) + 0.05, 0.72 * k))
			_p("Sello", p + Y * 0.01, ry(0.9 * t), 0.92 * k)
			_alumbra(p + Y * h * 0.6, "O", 2.6 * k)
		_cruces(t1 + 0.02, p, h, 11, 0.62, 1.10)
		_plumas(t1 + 0.05, p, 6, 0.75, h * 1.25, 1, 0.28, 1.1, "", 3.0, 0.1, 0.4)
		u = (t - t1 - 0.10) / 0.85
		if u > 0.0 and u < 1.0:
			_q("Nimbo", p + Y * (h * 1.06 + 0.30 * (1.0 - rapido(u * 1.6)) + 0.04 * sin(6.0 * u)), ry(2.0 * t), Vector3(1, 1.2, 1) * 0.34 * nace(u, 0.18, 0.30))
		_estallido(t1, p + Y * 0.10, 0.85, 0, "O", 6)

	## Un círculo con su huella en el medio, azulejos que dan la vuelta y seis tulipanes: uno por cada segundo.
	func _circulo_de_luz() -> void:
		var w := t - sale
		var k := crece(w, 0.30) * (1.0 - suave((w - D - 0.05) / 0.40))
		_una("abre", func() -> void: _suena("ang_circulo", O, 0.0))
		if k > 0.01:
			var pulso := exp(-4.0 * fposmod(w, 1.0))
			_q("Sello", Y * 0.012, ry(0.22 * t), Vector3(R * k, 1, R * k))
			_q("Sello2", Y * 0.016, ry(-0.34 * t), Vector3(R * k, 1, R * k) * Vector3(1.0 + 0.035 * pulso, 1, 1.0 + 0.035 * pulso))
			_q("HazO", O, I, Vector3(R * 0.985 * k, 0.58 + 0.30 * pulso, R * 0.985 * k))
			_alumbra(Y, "O", (1.3 + 1.1 * pulso) * k)
			for i in 8:
				var g := TAU * i / 8.0 + 0.42 * t
				_p("Runa%d" % (i % 4), sd(g) * R * 0.80 + Y * (0.34 + 0.07 * sin(TAU * (0.45 * t + i / 8.0))), ry(g), 0.46 * crece(w - 0.10 - 0.03 * i, 0.2) * k)
		_velas(sale + 0.12, O, int(round(D)), R * 0.955, D)
		_latidos(0.12, 4, 0.16)
		_polvo_luz(sale + 0.1, sale + D, 26, 1, 0.085, func(_i: int, u: float, q: Esfinge.Dado) -> Vector3:
			var g := TAU * q.randf()
			return dir_(g) * R * 0.92 * sqrt(q.randf()) + Y * (0.05 + 1.35 * u))

	## Cada segundo, una ondita desde el medio y unas cruces en cada uno que está adentro: ahí cura.
	func _latidos(antes: float, n: int, e: float) -> void:
		var j := int(floor(t - sale - antes))
		if j < 0 or j >= int(D):
			return
		var u := (t - sale - antes - j) / 0.75
		if u < 1.0:
			_q("OndaO", Y * 0.02, ry(j), Vector3(1, 0.8, 1) * R * rapido(u))
		_una("late%d" % j, func() -> void: _suena("ang_late", O, -8.0, 1.0 + 0.02 * j))
		for i in aliados.size():
			var p := _de(aliados[i])
			if plano(p).length() < R + 0.2:
				_cruces(sale + antes + j, p, 2.0, n, 0.50, 0.80, 10 + i * 7 + j, e)

	## Un puñado de plumas al aire que caen despacio, meciéndose, sobre todos los que están cerca.
	func _bendicion() -> void:
		var w := t - sale
		_una("tira", func() -> void: _suena("ang_bendicion", a, 0.0))
		if w < 0.03:
			b = _mano()
		for i in 14:
			var q := _az(20, i)
			var u := w / q.randf_range(0.55, 0.85)
			var g := TAU * i / 14.0 + q.randf_range(-0.2, 0.2)
			var r := R * q.randf_range(0.25, 0.85)
			if u < 1.0:
				_p("Pluma%d" % (i % 2), b + dir_(g) * r * rapido(u) + Y * (1.9 * rapido(u) - 0.3 * u), ry(g + 6.0 * u) * rz(1.0 + 5.0 * u), 0.40 * nace(u, 0.12, 0.30))
		var k := crece(w - 0.05, 0.35) * (1.0 - suave((w - D) / 0.4))
		if k > 0.01:
			var pulso := exp(-4.0 * fposmod(w, 1.0))
			for i in 28:                                          # el borde: plumas acostadas en ronda
				var g := TAU * i / 28.0 + 0.05 * t
				var x := sd(g) * R * k
				_p("Pluma%d" % (i % 2), x + Y * (_piso(x) + 0.05), ry(g) * rx(deg_to_rad(82.0)), (0.50 + 0.10 * pulso) * k)
			_q("HazO", O, I, Vector3(R * 0.98 * k, 0.50, R * 0.98 * k))
			_alumbra(Y * 1.4, "O", 1.2 * k)
		_plumas(sale + 0.35, O, 34, R * 0.94, 3.0, 2, 0.36, 0.70, "", D, 0.35, D - 2.2)
		_latidos(0.3, 3, 0.14)
		_polvo_luz(sale, sale + D, 18, 2, 0.07, func(_i: int, u: float, q: Esfinge.Dado) -> Vector3:
			var g := TAU * q.randf()
			return dir_(g) * R * 0.95 * sqrt(q.randf()) + Y * (2.2 - 1.7 * u))

	## Las aureolas que se abrieron arriba del otro caen una por una, con el haz de luz por dentro.
	func _oracion() -> void:
		var p := _el()
		var h := alto
		var w := t - sale
		for i in 4:
			var r := 0.50 + 0.20 * i
			var s := (w - 0.07 * i) / 0.30
			var e := suave((w + 0.02) / 0.06)
			var y := h + 1.05 + 0.62 * i
			if s > 0.0:
				y = lerpf(y, 0.06, minf(1.0, pow(s, 1.6)))
				e *= 1.0 - suave((s - 1.0) / 0.6)
			if e > 0.01:
				_q("Nimbo", p + Y * y, ry((1.2 if i % 2 == 1 else -1.0) * t + i), Vector3(1, 1.4, 1) * r * e * (1.0 + 0.35 * clampf(s - 1.0, 0.0, 1.0)))
		var k := crece(w, 0.12) * (1.0 - suave((w - 0.85) / 0.50))
		if k > 0.01:
			_una("baja", func() -> void: _suena("ang_oracion", p + Y, 1.0))
			var g_ := 0.40 + 0.32 * exp(-9.0 * w)
			_q("HazO", p, I, Vector3(1.10 * k, 8.5, 1.10 * k))
			_q("HazB", p, I, Vector3(g_ * k, 9.5, g_ * k))
			_q("Espiral", p, ry(-5.0 * t), Vector3(0.98 * k, h * 1.7, 0.98 * k))
			_q("Espiral", p, ry(4.0 * t), Vector3(0.60 * k, h * 2.2, 0.60 * k))
			_p("Sello", p + Y * 0.01, ry(1.1 * t), 1.45 * k)
			_alumbra(p + Y * h * 0.7, "O", 4.0 * k)
		_cruces(sale + 0.10, p, h, 18, 0.85, 1.25, 1, 0.24)
		_plumas(sale + 0.05, p, 11, 1.1, h * 1.5, 3, 0.34, 1.2, "", 3.5, 0.15, 0.5)
		_estallido(sale + 0.05, p + Y * 0.12, 1.4, 1, "O", 12)

	## Unas alas blancas bajan, lo envuelven como quien abraza, y cuando se abren está de pie. Las estrellitas que le daban vuelta se hacen de oro y se van para arriba.
	func _renacer() -> void:
		var p := _el()
		var h := 2.0
		var w := t - sale
		var ab := suave(w / 0.30)
		var ci := suave((w - 0.34) / 0.34)
		var su := suave((w - 1.05) / 0.22)
		var k := crece(w, 0.28) * (1.0 - suave((w - 1.45) / 0.40))
		_una("bajan", func() -> void: _suena("ang_renacer", p + Y, 1.0))
		if w < 1.5:
			for i in 4:
				var g := TAU * (i / 4.0 + 0.55 * t)
				var s := suave((w - 0.15 - 0.06 * i) / 1.1)
				var r := 0.42 * (1.0 - 0.5 * s) + 0.15 * sin(PI * s)
				_p("EstrellaL", p + dir_(g + 5.0 * s) * r + Y * (0.62 + 2.5 * s * s), ry(3.0 * t + i), (0.085 + 0.055 * suave(w / 0.3)) * (1.0 - suave((w - 1.0) / 0.4)))
		if k > 0.01:
			var y0 := lerpf(2.35, 1.16, suave((w - 0.12) / 0.40))
			var an := deg_to_rad(lerpf(lerpf(-34.0, 10.0, ab), 104.0, ci) - 128.0 * su)
			var el := deg_to_rad(lerpf(18.0, -16.0, ci) + 42.0 * su)
			_p("AlaD", p + Vector3(0.10, y0, -0.40), ry(-an) * rz(el), 1.32 * k)
			_p("AlaI", p + Vector3(-0.10, y0, -0.40), ry(an) * rz(-el), 1.32 * k)
			_q("HazB", p, I, Vector3(0.95 * k, 3.4, 0.95 * k))
			_q("HazO", p, I, Vector3(1.35 * k, 1.5, 1.35 * k))
			_p("Sello", p + Y * 0.012, ry(0.8 * t), 1.5 * k)
			_p("Sello2", p + Y * 0.016, ry(-1.2 * t), 1.5 * k)
			_alumbra(p + Y * h * 0.6, "B", 2.2 * k)
		var t1 := sale + 1.08
		_estallido(t1, p + Y * h * 0.45, 1.6, 2, "O", 12)
		var u := (t - t1) / 0.45
		if u > 0.0 and u < 1.0:
			_p("BordeO", p + Y * h * 0.5, I, (0.6 + 1.1 * rapido(u)) * suave((1.0 - u) / 0.5))
		for i in _n(16):                                          # las plumas que sueltan las alas al abrirse
			var z := _az(21, i)
			var v := t - t1
			var T := z.randf_range(1.0, 1.5)
			var g := TAU * i / 16.0 + z.randf_range(-0.2, 0.2)
			if v > 0.0 and v < T:
				_p("PlumaB", p + dir_(g) * (0.4 + 1.5 * z.randf_range(0.6, 1.2) * rapido(v / T)) + Y * (h * 0.6 + 0.9 * z.randf_range(0.4, 1.2) * rapido(v * 1.6) - 0.47 * v * v),
					ry(g + 3.0 * v) * rz(1.1 + 1.4 * sin(4.0 * v + i)), 0.38 * nace(v / T, 0.08, 0.4))

	# ---------------------------------------------------------------- protección

	## ¿Le queda escudo? Cuando se lo gastan a golpes, la burbuja se quiebra ahí mismo. (De los demás jugadores no se sabe cuánto les queda: les dura lo que dura.)
	func _aguanta() -> bool:
		if _hecho.has("gastado"):
			return false
		var e := quien.get_node_or_null("Estados") if is_instance_valid(quien) else null
		if e != null and e.has_method("escudo_queda"):
			if e.escudo_queda() > 0.0:
				_hecho["tiene"] = true
			elif _hecho.has("tiene") and t < sale + D - 0.1:
				D = t - sale
				fin = t + 0.85
				_hecho["gastado"] = true
				return false
		return true

	## La burbuja se infla con él adentro. En el último segundo se empieza a quebrar, y al irse salta en pedacitos.
	func _escudo_de_luz() -> void:
		var w := t - sale
		var p := Y * 1.02
		var r := 1.32
		_una("infla", func() -> void: _suena("ang_escudo", p, 0.0))
		if _aguanta() and w < D and w > 0.0:
			var k := suave(w / 0.16) * rebota(w)
			var q := suave((w - D + 1.3) / 1.2)
			var ti := 1.0 + 0.02 * sin(TAU * 22.0 * t) * q
			_p("BordeO", p, ry(0.35 * t), r * k * ti)
			_p("Vitral", p, ry(0.35 * t), r * k * ti * 1.004)
			_cubitos(p, r * k * 1.01, 22, 16.0, 10.0, 1.1)
			_cubitos(p, r * k * 1.01, 22, 74.0, -20.0, -0.9)
			_alumbra(p, "O", 1.0 + 1.6 * exp(-5.0 * w))
			if q > 0.01:
				_p("Grieta", p, ry(0.35 * t), r * k * ti * (0.90 + 0.10 * q))
				if q > 0.5:
					_p("Grieta", p, ry(0.35 * t + 1.1) * rx(1.9), r * k * ti)
		_estallido(sale, p, 1.15, 0, "O", 12, false, 2.0, 4.0, false)
		var u := w / 0.45
		if u > 0.0 and u < 1.0:
			_q("OndaO", Y * 0.02, I, Vector3(1, 0.8, 1) * (0.4 + 1.5 * rapido(u)))
		_pedazos(sale + D, p, r, 26)

	## Agua bendita: un manotazo de gotas que le cae encima al otro (y a él mismo), le lava lo malo y eso se va en humitos grises.
	func _purificar() -> void:
		var m := _mano()
		if t < sale + 0.03:
			a = m
		var p := _el()
		var yo_mismo := victima == quien
		_una("salpica", func() -> void: _suena("ang_purifica", a, 0.0))
		if not yo_mismo:
			for i in 15:
				var q := _az(22, i)
				var T := q.randf_range(0.24, 0.34)
				var u := (t - sale - 0.008 * i) / T
				var d := p + Vector3(q.randf_range(-0.35, 0.35), alto * q.randf_range(0.7, 1.15), q.randf_range(-0.35, 0.35))
				if u > 0.0 and u < 1.0:
					_p("Gota", a.lerp(d, u) + Y * 1.6 * u * (1.0 - u), lleva(Y, -(d - a + Y * 1.6 * (1.0 - 2.0 * u))), 0.15 * q.randf_range(0.7, 1.3))
			_lava(p, alto, 0.24, 1.0, 1)
		_lava(O, 2.0, 0.10, 0.75 if not yo_mismo else 1.0, 2)

	func _lava(p: Vector3, h: float, de: float, e_: float, j: int) -> void:
		var t0 := sale + de
		for i in _n(int(20 * e_)):                               # la llovizna
			var q := _az(23, j, i)
			var g := q.randf_range(0.0, TAU)
			var r := 0.62 * sqrt(q.randf())
			var s := t0 + q.randf_range(0.0, 0.45)
			var T := q.randf_range(0.34, 0.46)
			var x := p + dir_(g) * r
			var u := (t - s) / T
			if u > 0.0 and u < 1.0:
				_q("Gota", x + Y * ((h + 0.75) * (1.0 - u * u) + 0.04), I, Vector3(1, 1.35, 1) * 0.14 * q.randf_range(0.7, 1.25) * suave(u * 6.0))
			u = (t - s - T) / 0.30
			if i % 2 == 0 and u > 0.0 and u < 1.0:
				_q("OndaC", x + Y * 0.015, ry(i), Vector3(1, 0.7, 1) * 0.26 * rapido(u) * suave((1.0 - u) / 0.5))
		var k := suave((t - t0) / 0.15) * (1.0 - suave((t - t0 - 0.75) / 0.4))
		if k > 0.01:
			_q("HazC", p, I, Vector3(0.72 * k, h * 1.35 * e_, 0.72 * k))
			if e_ > 0.9:
				_q("EspiralC", p, ry(5.0 * t), Vector3(0.66 * k, h * 1.15, 0.66 * k))
			_alumbra(p + Y * h * 0.6, "C", 1.8 * k * e_)
		for i in _n(int(7 * e_)):                                # lo malo, que se va
			var q := _az(24, j, i)
			var u := (t - t0 - 0.22 - 0.05 * i) / q.randf_range(0.60, 0.85)
			var g := 2.4 * i + j
			if u > 0.0 and u < 1.0:
				_p("Humito", p + dir_(g) * (0.30 + 0.85 * rapido(u)) + Y * (h * q.randf_range(0.25, 0.85) + 0.75 * u), ry(3.0 * u + i), 0.30 * q.randf_range(0.7, 1.2) * e_ * (1.0 + 0.5 * u) * nace(u, 0.18, 0.60))
		for i in 8:                                              # y queda reluciente
			var u := (t - t0 - 0.62 - 0.05 * i) / 0.42
			var g := 2.4 * i
			if u > 0.0 and u < 1.0:
				_p("BrilloC", p + dir_(g) * 0.48 + Y * h * (0.12 + 0.9 * i / 8.0), ry(g) * rz(0.5 * u), 0.24 * e_ * nace(u, 0.3, 0.5))

	## ¡Flash! Sale de la estrella y llena el círculo hasta el borde.
	func _luz_cegadora() -> void:
		var w := t - sale
		_una("flash", func() -> void: _suena("ang_flash", a, 1.0))
		var u := w / 0.55
		if w > 0.0 and u < 1.0:
			_p("DestB", a, ry(1.5 * u) * rx(0.6 * u), 2.5 * nace(minf(0.999, w / 0.42), 0.10, 0.75))
			_p("DestO", a, ry(-2.0 * u), 1.5 * nace(minf(0.999, w / 0.34), 0.12, 0.7))
			var r := R * rapido(w / 0.26)
			_q("BordeDomo", O, I, Vector3(r, r * 0.86, r) * suave((1.0 - u) / 0.25))
			_q("HazB", O, I, Vector3(r * 0.99, 2.6 * (1.0 - u) + 0.02, r * 0.99))
			_alumbra(a, "B", 7.0 * pow(1.0 - u, 1.5))
		u = w / 0.50
		if u > 0.0 and u < 1.0:
			_q("OndaB", Y * 0.02, I, Vector3(1, 1.4 * (1.0 - u) + 0.4, 1) * R * rapido(u * 1.3))
			_q("OndaO", Y * 0.025, ry(0.3), Vector3(1, 1, 1) * R * 0.82 * rapido(u * 1.1))
		for i in 12:                                             # rayos largos que barren desde la estrella
			var g := TAU * i / 12.0 + 0.5 * w
			var d := Vector3(cos(g), -0.10 - 0.28 * (i % 3), sin(g)).normalized()
			var e := nace(w / 0.40, 0.15, 0.6)
			_q("Rayito", a + d * 0.20, lleva(Z, d), Vector3(0.055 * e, 0.055 * e, R * (1.05 if i % 2 == 1 else 0.80) * rapido(w / 0.12) + 0.01))
		for i in golpes.size():                                  # al que cegó le quedan estrellitas dando vueltas
			var x: Array = golpes[i]
			var v := t - float(x[0])
			if v < 1.15 and is_instance_valid(x[3]):
				var p := to_local((x[3] as Node3D).global_position)
				for j in 4:
					var g := TAU * (j / 4.0 + 0.9 * v)
					_p("EstrellaL", p + dir_(g) * 0.34 + Y * (float(x[2]) + 0.22 + 0.04 * sin(9.0 * v + j)), ry(5.0 * v + j), 0.085 * nace(v / 1.15, 0.15, 0.2))
		_polvo_luz(sale + 0.1, sale + 0.8, 22, 3, 0.09, func(_i: int, u_: float, q: Esfinge.Dado) -> Vector3:
			var g := TAU * q.randf()
			return dir_(g) * R * sqrt(q.randf()) + Y * (0.2 + 1.8 * q.randf() + 0.3 * u_))

	## La estrella dibuja el círculo en el aire y con él se cierra la burbuja. Le dan la vuelta seis runas: una por cada segundo que le queda.
	func _barrera_sagrada() -> void:
		var p := Y * 1.04
		var w := t - 0.42
		var v := t - sale
		var r := 1.42
		if t < 0.44:                                             # el trazo
			puntos.append([t, _estrella()])
			_alumbra(puntos[-1][1], "O", 1.8)
		_una("dibuja", func() -> void: _suena("ang_barrera", p, 0.0))
		for i in puntos.size():
			var e := 1.0 - suave((t - 0.46 - 0.10 * i / puntos.size()) / 0.16)
			if e > 0.01:
				_p("Cubito", puntos[i][1], ry(3.0 * t + i) * rx(t + i), 0.11 * e)
				if i % 2 == 0:
					_p("Brillo", puntos[i][1], ry(i), 0.17 * e)
		if _aguanta() and w > 0.0 and v < D:
			var k := suave(w / 0.18) * rebota(w)
			_p("BordeO", p, ry(0.20 * t), r * k)
			_p("Vitral", p, ry(-0.30 * t), r * k * 1.004)
			_p("Nimbo", p + Y * r * 0.88 * k, ry(0.8 * t), r * 0.47 * k)
			_p("Nimbo", p - Y * r * 0.70 * k, ry(-0.8 * t), r * 0.71 * k)
			_alumbra(p, "O", 1.1 + 1.6 * exp(-5.0 * w))
			for i in 6:
				var g := TAU * i / 6.0 + 0.50 * t
				var f := D * (i + 1) / 6.0
				var e := crece(w - 0.04 * i, 0.2) * (1.0 - suave((v - f + 0.12) / 0.12))
				_p("Runa%d" % (i % 4), p + sd(g) * r * 1.03 + Y * 0.05 * sin(TAU * (0.4 * t + i / 6.0)), ry(g), 0.62 * e)
				var u := (v - f) / 0.30
				if u > 0.0 and u < 1.0:
					_p("Brillo", p + sd(g) * r * 1.05, ry(g + u), 0.55 * nace(u, 0.2, 0.6))
			for i in 8:
				var g := TAU * (i + 0.5) / 8.0 - 0.35 * t
				_p("Runa%d" % ((i + 2) % 4), p + (sd(g) * 0.76 + Y * 0.72) * r * k * 1.02, ry(g) * rx(deg_to_rad(-44.0)), 0.30 * k)
				_p("Runa%d" % ((i + 1) % 4), p + (sd(g + 0.4) * 0.80 - Y * 0.62) * r * k * 1.02, ry(g + 0.4) * rx(deg_to_rad(38.0)), 0.30 * k)
			var q := suave((v - D + 1.0) / 0.9)
			if q > 0.3:
				_p("Grieta", p, ry(0.20 * t), r * k * (0.9 + 0.1 * q))
		_estallido(0.42, p, 1.2, 0, "O", 12, false, 2.0, 4.0, false)
		var u := (t - 0.42) / 0.5
		if u > 0.0 and u < 1.0:
			_q("OndaO", Y * 0.02, I, Vector3(1, 0.8, 1) * (0.4 + 1.8 * rapido(u)))
		_pedazos(sale + D, p, r, 28)

	## Clava el bastón: doce plumas gigantes se levantan del suelo y se cierran sobre todos como las alas de una gallina. En el medio, un pilar de luz. Cinco tulipanes, cinco segundos.
	func _santuario() -> void:
		var w := t - sale
		var fn := suave((w - D) / 0.45)
		_una("clava", func() -> void: _suena("ang_santuario", O, 1.5))
		var k0 := suave(w / 0.14) * (1.0 - fn)
		if k0 > 0.01:
			for i in 12:
				var g := TAU * i / 12.0
				var s := suave((w - 0.03 - 0.026 * ((i * 5) % 12)) / 0.42)
				var re := exp(-5.0 * maxf(0.0, w - 0.45)) * sin(15.0 * maxf(0.0, w - 0.45)) * 3.2
				var m := ry(g) * rx(deg_to_rad(lerpf(128.0, 0.0, s) + re + 80.0 * fn))
				_q("PlumaDomo", sd(g) * R - m * (Z * R * k0), m, Vector3(R, R * 0.88, R) * k0)            # la bisagra, en el suelo
		var k := crece(w, 0.3) * (1.0 - fn)
		if k > 0.01:
			var e := suave((w - 0.22) / 0.3) * (1.0 - fn)
			_q("Sello", Y * 0.012, ry(0.16 * t), Vector3(R * k, 1, R * k))
			_q("Sello2", Y * 0.016, ry(-0.26 * t), Vector3(R * k, 1, R * k))
			_q("HazB", O, I, Vector3(0.52 * e, 7.5 * e, 0.52 * e))
			_q("HazO", O, I, Vector3(0.92 * e, 4.2 * e, 0.92 * e))
			_q("HazB", O, I, Vector3(R * 0.99 * k, 0.9, R * 0.99 * k))
			_q("EspiralG", O, ry(-2.2 * t), Vector3(1.30 * e, 3.3 * e, 1.30 * e))
			_q("EspiralG", O, ry(1.7 * t), Vector3(0.85 * e, 3.4 * e, 0.85 * e))
			if w > 0.4:
				_q("BordeDomo", O, I, Vector3(R * 0.985, R * 0.866, R * 0.985) * k * suave((w - 0.40) / 0.3))
			_alumbra(Y * 2.2, "B", 2.6 * k + 4.0 * exp(-6.0 * w))
		_velas(sale + 0.30, O, int(round(D)), R * 0.80, D - 0.3, 1.25)
		_estallido(sale, Vector3(0, 0.1, 0.5), 2.2, 1, "B", 14)
		_plumas(sale + 0.55, O, 30, R * 0.86, 3.1, 5, 0.40, 0.62, "PlumaB", D - 0.4, 0.4, D - 2.4)
		for i in aliados.size():                                 # al que está adentro no lo tumban
			var p := _de(aliados[i])
			if plano(p).length() < R and k > 0.01:
				_q("Nimbo", p + Y * (float(aliados[i][1]) + 0.35 + 0.04 * sin(3.0 * t + i)), ry(1.5 * t), Vector3(1, 1.3, 1) * 0.32 * crece(w - 0.45 - 0.1 * i, 0.25) * (1.0 - fn))
		if w > D:
			_una("abre", func() -> void: _suena("ang_vuela", Y, -2.0))

	# ---------------------------------------------------------------- castigo

	func _rayo_sagrado() -> void:
		var w := t - sale
		if w < 0.10:
			a = _estrella()
		var d := b - a
		var l := d.length()
		d = d.normalized()
		var v := 60.0
		_una("rayo", func() -> void: _suena("ang_rayo", a, 0.5))
		if w < 0.40:
			var x := minf(l, v * w + 0.1)
			var e := suave((0.40 - w) / 0.22) * (1.0 + 0.12 * sin(TAU * 23.0 * t))
			var m := lleva(Z, d)
			_q("Barra", a, m, Vector3(0.040 * e, 0.040 * e, x))
			_q("Fulgor", a, m, Vector3(0.15 * e, 0.15 * e, x))
			_q("Fulgor", a, m, Vector3(0.34 * e, 0.34 * e, x))
			for j in 2:
				_q("Espiral", a, lleva(Y, d) * ry((-14.0 if j == 1 else 16.0) * t), Vector3((0.15 + 0.09 * j) * e, x, (0.15 + 0.09 * j) * e))
			if x < l:
				_p("Saeta", a + d * x, m * rz(12.0 * t), 1.15)
			_p("DestO", a, rz(5.0 * t), 0.55 * nace(w / 0.40, 0.15, 0.6))
			_alumbra(a + d * x, "O", 3.0 * e)
		var tp := sale + l / v
		_estallido(tp, b, 1.25, 0, "O", 12, false)
		var u := (t - tp) / 0.42
		if u > 0.0 and u < 1.0:
			_q("Cruz", b, lleva(Z, -d), Vector3(1, 1, 0.6) * (0.5 + 1.1 * rapido(u)) * suave((1.0 - u) / 0.5))
		for i in _n(18):                                         # el polvillo que queda flotando por donde pasó
			var q := _az(25, i)
			var s := (i + 0.5) / 18.0
			var z := (t - sale - s * l / v - 0.06) / q.randf_range(0.5, 0.9)
			if z > 0.0 and z < 1.0:
				_p("Brillo", a + d * l * s + Vector3(q.randf_range(-0.2, 0.2), q.randf_range(-0.1, 0.2) + 0.25 * z, q.randf_range(-0.2, 0.2)), ry(4.0 * z + i), 0.11 * nace(z, 0.1, 0.6))

	## Arriba del otro se arma un martillo de luz más grande que él. Baja junto con el bastón. Perdón.
	func _martillo_de_luz() -> void:
		var tp := sale + vuela
		var at := -plano(c).normalized() if plano(c).length() > 0.1 else -Z
		var g := atan2(-at.x, -at.z)
		var E := 1.55
		var w := t - tp
		var k := crece(t - sale + 0.03, 0.16) * (1.0 - suave((w - 0.62) / 0.30))
		var u := clampf((t - sale - 0.12) / (vuela - 0.12), 0.0, 1.0)
		var an := lerpf(-118.0, 0.0, pow(u, 2.6))
		if w > 0.0:
			an = -13.0 * exp(-6.0 * w) * absf(sin(13.0 * w))
		_una("arma", func() -> void: _suena("ang_martillo", c + Y * 2.0, 0.0))
		if k > 0.01:
			_p("Martillo", c + at * 1.62 * E + Y * 0.485 * E, ry(g) * rx(deg_to_rad(an)), E * k)
			_alumbra(c + at * 0.9 + Y * (3.0 * (1.0 - u) + 0.3), "O", 1.0 * k)
		var e := suave((t - sale + 0.02) / 0.12) * (1.0 - suave(w / 0.10))
		if e > 0.01:
			_p("Sello", c + Y * 0.012, ry(2.0 * t), R * e)
			_q("OndaO", c + Y * 0.02, ry(-t), Vector3(1, 0.7, 1) * R * (1.25 - 0.95 * u) * e)
		e = suave(w / 0.05) * (1.0 - suave((w - 0.75) / 0.45))
		if e > 0.01:
			_q("GrietaPiso", c + Y * 0.01, ry(0.4), Vector3(e, 1, e) * R * 0.96 * (0.55 + 0.45 * rapido(w / 0.12)))
			_q("HazO", c, I, Vector3(R * 0.90, 1.5 * e, R * 0.90))
		_estallido(tp, c + Y * 0.15, 2.4, 0, "O", 18, true, 3.0, 5.5)
		u = (w - 0.06) / 0.55
		if u > 0.0 and u < 1.0:
			_q("OndaB", c + Y * 0.02, ry(0.7), Vector3(1, 0.8, 1) * R * rapido(u))
			_alumbra(c + Y * 0.8, "O", 5.0 * (1.0 - u))
		for i in _n(14):                                         # se deshace en plumas
			var q := _az(26, i)
			var v := w - 0.60 - 0.02 * i
			var T := q.randf_range(0.7, 1.0)
			var x0 := c + at * 1.62 * E * i / 14.0 + Y * (0.85 + 0.5 * q.randf())
			var g_ := 2.4 * i
			if v > 0.0 and v < T:
				_p("Pluma%d" % (i % 2), x0 + dir_(g_) * 0.7 * v + Y * (0.8 * rapido(v / T) - 0.35 * v), ry(g_ + 3.0 * v) * rz(1.0 + 1.2 * sin(5.0 * v + i)), 0.40 * nace(v / T, 0.12, 0.5))

	## La estrellita que soltó de un zarpazo va saltando de uno en uno. Suena como una campanita en cada cabeza.
	func _chispas_santas() -> void:
		var w := (t - sale + 0.02) / 0.16
		if w < 1.0:
			_p("DestO", a, rz(w), 0.50 * nace(w, 0.2, 0.6))
		# el primer salto va hacia el que eligió; los otros se saben recién cuando llega
		var P := [[sale, a]]
		if puntos.is_empty():
			P.append([sale + 0.12, b + Y * alto * 0.4])
		else:
			for x: Array in puntos:
				P.append([float(x[0]), x[1]])
		var ult: Array = P[-1]
		if t < float(ult[0]) + 0.42 and t < sale + 1.2:
			var e := 1.0 - suave((t - float(ult[0]) - 0.12) / 0.30)
			var x := _salto(P, t)
			_p("EstrellaL", x, ry(16.0 * t) * rz(9.0 * t), 0.20 * e)
			_p("Brillo", x, rz(5.0 * t), 0.42 * e)
			_alumbra(x, "O", 1.8 * e)
			for i in _n(16):                                         # la estela
				var s := t - 0.011 * (i + 1)
				if s > sale:
					_p("Brillo", _salto(P, s) + Vector3(0.04 * sin(9.0 * i), 0.04 * cos(7.0 * i), 0), ry(i + 9.0 * t), 0.19 * (1.0 - i / 16.0) * e)
		for i in puntos.size():
			var tp := float(puntos[i][0])
			var x: Vector3 = puntos[i][1]
			_una("ting%d" % i, func() -> void: _suena("ang_chispa", x, 0.0, [1.0, 1.122, 1.335, 1.498][mini(i, 3)]))
			_estallido(tp, x, 0.95, i, "O", 6, false)
			var u := (t - tp) / 0.40
			if u > 0.0 and u < 1.0:
				_q("Nimbo", x + Y * 0.10, ry(3.0 * u), Vector3(1, 1.3, 1) * (0.18 + 0.55 * rapido(u)) * suave((1.0 - u) / 0.4))
				_p("Cruz", x + Y * (0.25 + 0.5 * u), ry(4.0 * u), 0.26 * nace(u, 0.2, 0.5))

	func _salto(P: Array, s: float) -> Vector3:
		for i in range(1, P.size()):
			if s <= float(P[i][0]):
				var u := clampf((s - float(P[i - 1][0])) / maxf(0.02, float(P[i][0]) - float(P[i - 1][0])), 0.0, 1.0)
				return (P[i - 1][1] as Vector3).lerp(P[i][1], u) + Y * (0.30 if i == 1 else 0.75) * 4.0 * u * (1.0 - u)
		var v := s - float(P[-1][0])
		return (P[-1][1] as Vector3) + Vector3(0.5 * v, 2.2 * v - 2.6 * v * v, 0)

	## Titila allá arriba, cae dejando la cola encendida y se parte en estrellitas que rebotan.
	func _estrella_fugaz() -> void:
		var tp := sale + vuela
		var d := Vector3(-0.46, 1, 0.52).normalized()
		var t0 := tp - 0.56
		var u := (t - t0) / 0.56
		var x := c + d * 11.0 * (1.0 - pow(maxf(0.0, u), 1.7)) + Y * 0.35
		_una("cae", func() -> void: _suena("ang_estrella", c + Y * 3.0, 0.0))
		if u < 0.0:
			var k := suave((t - sale + 0.05) / 0.2)
			_p("Brillo", x, rz(2.0 * t), (0.8 + 0.35 * sin(TAU * t * 8.0)) * k)
		elif u < 1.0:
			var m := lleva(Y, d)
			_p("EstrellaL", x, lleva(Y, d + Vector3(0.2, 0, 0.5)) * rz(9.0 * t), 0.78)
			_q("Cometa", x, m * ry(3.0 * t), Vector3(1, 1.0 + 0.10 * sin(30.0 * t), 1) * suave(u / 0.15))
			_p("Brillo", x, rz(6.0 * t), 0.95)
			_alumbra(x, "O", 4.0)
			for i in _n(16):
				var s := 0.5 + 0.42 * i
				if s < 11.0 * pow(u, 1.7):
					_p("Brillo", x + d * s + Vector3(sin(5.0 * i), cos(4.0 * i), sin(3.0 * i)) * 0.22, ry(i + 5.0 * t), 0.20 * (1.0 - i / 16.0))
		var e := suave((t - sale + 0.05) / 0.25) * (1.0 - suave((t - tp) / 0.10))
		if e > 0.01:
			var v := minf(1.0, (t - sale) / vuela)
			_p("Sello", c + Y * 0.012, ry(1.5 * t), R * e)
			_q("OndaO", c + Y * 0.02, ry(-t), Vector3(1, 0.7, 1) * R * (1.5 - 1.25 * v) * e)
			_q("HazO", c, I, Vector3(R * 0.97, 0.35 + 0.7 * v, R * 0.97) * e)
		var w := t - tp
		_estallido(tp, c + Y * 0.25, 2.3, 0, "O", 16, true, 2.5, 5.0)
		if w <= 0.0:
			return
		_una("pega", func() -> void: _suena("ang_estalla", c, 1.0))
		e = suave(w / 0.05) * (1.0 - suave((w - 0.30) / 0.40))
		if e > 0.01:
			_q("HazO", c, I, Vector3(R * 0.80 * e, 4.2, R * 0.80 * e))
			_q("HazB", c, I, Vector3(R * 0.42 * e, 5.5, R * 0.42 * e))
			_alumbra(c + Y * 0.9, "O", 5.5 * e)
		e = 1.0 - suave((w - 0.6) / 0.5)
		_q("GrietaPiso", c + Y * 0.01, ry(1.0), Vector3(e, 1, e) * R * 0.75)
		if w < 1.25:
			for i in 9:                                              # las estrellitas que rebotan
				var q := _az(27, i)
				var g := TAU * i / 9.0 + q.randf_range(-0.25, 0.25)
				var v := q.randf_range(1.4, 2.6)
				var vy := q.randf_range(3.4, 5.0)
				var T1 := vy / 4.9
				var s := minf(w, T1 * 1.65)
				var h := vy * s - 4.9 * s * s if s < T1 else 0.42 * (vy * (s - T1) / 0.65 - 4.9 * pow((s - T1) / 0.65, 2.0))
				_p("EstrellaL", c + dir_(g) * v * s * 0.8 + Y * maxf(0.10, h + 0.10), ry(g) * rx(9.0 * s), 0.17 * q.randf_range(0.7, 1.3) * (1.0 - suave((w - 0.85) / 0.4)))

	## Allá arriba se abre una aureola enorme. Baja la palma, y con ella la columna entera.
	func _juicio() -> void:
		var tp := sale + vuela
		var w := t - tp
		var u := clampf((t - sale) / vuela, 0.0, 1.0)
		var e := suave((t - sale + 0.03) / 0.20)
		var f := 1.0 - suave((w - 0.95) / 0.45)
		var H := 5.6
		_una("abre", func() -> void: _suena("ang_juicio", c + Y * 2.0, 1.5))
		if e * f > 0.01:
			_p("Sello", c + Y * 0.012, ry(0.9 * t), R * e * f)
			_p("Sello2", c + Y * 0.016, ry(-1.6 * t), R * e * f)
			if w < 0.0:
				_q("OndaO", c + Y * 0.02, ry(-t), Vector3(1, 0.7, 1) * R * (1.4 - 1.15 * u) * e)
				_q("HazO", c, I, Vector3(R * 0.98, 0.3 + u, R * 0.98))
				_alumbra(c + Y * 2.0, "O", 3.0 * e)
				for i in _n(14):
					var g := 2.4 * i + 3.0 * t
					_p("Brillo", c + dir_(g) * R * 0.9 * sqrt((i + 0.5) / 14.0) * (1.3 - 0.3 * u) + Y * (H + 0.8 * sin(i)), ry(i), 0.30 * e * (1.0 - 0.3 * sin(9.0 * t + i)))
		for i in 3:
			var n_ := crece(t - sale - 0.07 * i, 0.22) * (1.0 - suave((w - 0.10 - 0.06 * i) / 0.25))
			_q("Nimbo", c + Y * (H + 0.55 * i), ry((1.6 if i % 2 == 1 else -1.3) * t), Vector3(1, 1.6, 1) * R * [1.0, 0.74, 0.46][i] * n_)
		var k := suave(w / 0.07) * f
		if w > 0.0 and k > 0.01:
			var r := R * (0.96 - 0.30 * suave((w - 0.55) / 0.8))
			var g_ := r * (0.40 + 0.26 * exp(-6.0 * w)) * k
			_q("HazO", c, I, Vector3(r * k, 12.0, r * k))
			_q("HazB", c, I, Vector3(g_, 13.5, g_))
			_q("HazO", c, I, Vector3(r * 1.02 * k, 2.2, r * 1.02 * k))
			for i in 3:
				var x: float = [0.92, 0.68, 0.42][i] * r * k
				_q("EspiralG", c, ry([-6.5, 5.2, -4.0][i] * t + i * 2.1), Vector3(x, [5.4, 6.4, 7.0][i], x))
			_alumbra(c + Y * 1.4, "O", 7.0 * k)
			for i in _n(15):
				var q := _az(28, i)
				var v := fposmod(w * q.randf_range(0.9, 1.5) + q.randf(), 1.0)
				var g := TAU * q.randf() + 5.0 * w
				_p("Pluma%d" % (i % 2), c + dir_(g) * r * q.randf_range(0.35, 0.95) + Y * (0.2 + 4.6 * v), ry(-g) * rz(0.6 + 3.0 * v), 0.52 * nace(v, 0.15, 0.3) * k)
		_estallido(tp, c + Y * 0.2, 3.1, 0, "O", 20, true, 3.0, 6.0)
		u = (w - 0.05) / 0.6
		if u > 0.0 and u < 1.0:
			_q("OndaB", c + Y * 0.02, ry(0.7), Vector3.ONE * R * 1.15 * rapido(u))
		if w > 0.0:
			e = 1.0 - suave((w - 1.1) / 0.6)
			_q("GrietaPiso", c + Y * 0.01, ry(0.3), Vector3(e, 1, e) * R * 0.90)

	# ---------------------------------------------------------------- el ataque básico

	func _tiro() -> void:
		var u := t / vuela
		var d := (b - a).normalized()
		if u < 1.0:
			var x := a.lerp(b, u)
			var e := 0.6 + 0.4 * minf(1.0, u * 5.0)
			var m := lleva(Z, d)
			_p("EstrellaL", x, m * rz(11.0 * t), 0.15 * e)
			_p("Brillo", x, m * rz(5.0 * t), 0.34 * e)
			_alumbra(x, "O", 1.0)
			for j in 3:
				var g := TAU * j / 3.0 + 6.0 * t
				_p("Pluma%d" % (j % 2), x - d * 0.24, lleva(Y, -d + (m.x * cos(g) + m.y * sin(g)) * 0.35), 0.30 * e)
			for i in _n(7):
				var s := 0.35 + 0.16 * i
				if s < u * a.distance_to(b):
					_p("Brillo", x - d * s + Vector3(0.05 * sin(9.0 * i + 20.0 * t), 0.05 * cos(7.0 * i + 17.0 * t), 0), ry(i), 0.12 * (1.0 - i / 7.0))
		else:
			_una("llega", func() -> void:
				if al_llegar.is_valid():
					al_llegar.call())
		var w := t / 0.16
		if w < 1.0:
			_p("DestO", a, rz(w), 0.36 * nace(w, 0.2, 0.6))
		_estallido(vuela, b, 0.70, 40, "O", 5, false)
