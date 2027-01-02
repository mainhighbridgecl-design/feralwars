extends RefCounted
## Los quince hechizos del Esfinge con esqueleto (juego3d/jugador/personaje_vivo.gd) y el tiro de su bastón. Conservan los tamaños, los alcances y los tiempos de
## juego/datos/habilidades.json; cambia el dibujo: llamas, cristales y rayos de caras planas que nacen de su mano, de su bastón, del suelo o del cielo.
##
## Las piezas están en arte3d/vivos/gato_esfinge/efectos.glb (las hace herramientas/esfinge_hechizos.py, que también tiene cada hechizo escrito como lo ve la película).
## Cada hechizo es una función de Magia que en cada cuadro dice dónde va cada pieza, con `t` desde que empieza el gesto: lo que se carga, antes de SALE; lo que sale, después.
## Todas las piezas iguales van en una sola malla repetida (MultiMesh): un hechizo entero son entre 5 y 25 dibujos.
##
##   cargar()  el gesto empezó (lanzador.gd, mostrar_carga): lo que junta en la mano o sobre el bastón
##   dibujar() salió: lo que vuela, lo que revienta y lo que queda. Lo de los golpes sale de lo que de verdad golpea (al_golpe, al_saltar, t_impacto, puntos_meteoros)
##   tiro()    el ataque básico, con el elemento del último hechizo

const Son := preload("res://juego3d/audio/son.gd")
const PIEZAS := "res://arte3d/vivos/gato_esfinge/efectos.glb"
## En qué segundo sale cada uno, y cuánto dura entero.
const SALE := {
	"bola_de_fuego": [0.60, 3.9], "muro_de_llamas": [0.8, 6.4], "dardo_de_fuego": [0.20, 1.9], "columna_de_fuego": [1.0, 5.4], "meteoro": [3.0, 10.7],
	"lanza_de_hielo": [1.0, 3.8], "nova_helada": [1.0, 3.8], "fragmentos_de_hielo": [0.20, 1.7], "prision_de_hielo": [0.8, 3.7], "ventisca": [3.0, 9.8],
	"chispa": [0.60, 2.2], "teletransporte": [0.0, 1.1], "descarga": [1.5, 3.5], "campo_estatico": [1.5, 5.6], "tormenta_electrica": [3.0, 9.2],
}
const SE_CARGAN := ["bola_de_fuego", "muro_de_llamas", "lanza_de_hielo", "ventisca", "descarga", "campo_estatico", "tormenta_electrica", "meteoro", "nova_helada", "prision_de_hielo", "chispa"]      # las que muestran algo mientras las carga
const LUZ := {"F": Color(1.0, 0.45, 0.12), "H": Color(0.35, 0.72, 1.0), "R": Color(1.0, 0.86, 0.40), "A": Color(0.45, 0.62, 1.0), "V": Color(0.62, 0.35, 1.0), "E": Color(1.0, 0.35, 0.66)}
## Los materiales: [cómo, color lineal con su fuerza, alfa]. En los haces, cuánto le suman a lo de atrás en pantalla.
const MATERIAL := {
	"Fuego": ["luz", Vector3(1.20, 0.156, 0.012)], "Chispa": ["luz", Vector3(1.35, 0.486, 0.040)], "Sol": ["luz", Vector3(1.50, 1.08, 0.33)], "Rojo": ["luz", Vector3(0.90, 0.05, 0.02)],
	"Hielo": ["luz", Vector3(0.21, 0.69, 1.05)], "HieloLuz": ["luz", Vector3(0.82, 1.17, 1.25)], "Rayo": ["luz", Vector3(1.50, 1.26, 0.30)], "RayoLuz": ["luz", Vector3(1.80, 1.76, 1.55)],
	"Azul": ["luz", Vector3(0.21, 0.55, 1.30)], "AzulLuz": ["luz", Vector3(0.90, 1.31, 1.60)], "Violeta": ["luz", Vector3(0.62, 0.20, 1.25)], "Rosa": ["luz", Vector3(1.25, 0.175, 0.65)],
	"RosaLuz": ["luz", Vector3(1.50, 0.93, 1.26)],
	"Escarcha": ["mate", Vector3(0.62, 0.62, 0.62), Vector3(0.015, 0.06, 0.11), 0.2], "Nieve": ["mate", Vector3(0.80, 0.84, 0.90), Vector3(0.05, 0.10, 0.16), 0.9],
	"Roca": ["mate", Vector3(0.42, 0.42, 0.42), Vector3.ZERO, 0.95], "Humo": ["mate", Vector3(0.40, 0.40, 0.40), Vector3(0.075, 0.058, 0.092), 1.0],
	"NubeN": ["mate", Vector3(0.44, 0.44, 0.44), Vector3(0.016, 0.016, 0.034), 1.0],
	"Quemado": ["velo", Vector3(0.036, 0.018, 0.014), 0.46], "VeloH": ["velo", Vector3(0.40, 0.74, 0.95), 0.34], "Bruma": ["velo", Vector3(0.37, 0.53, 0.69), 0.085],
	"HazF": ["haz", Vector3(0.62, 0.24, 0.05)], "HazH": ["haz", Vector3(0.12, 0.34, 0.52)], "HazR": ["haz", Vector3(0.58, 0.48, 0.18)], "HazV": ["haz", Vector3(0.34, 0.12, 0.62)],
	"Viento": ["haz", Vector3(0.16, 0.27, 0.33)],
}


static func tiene(id: String) -> bool:
	return id.begins_with("esfinge__") and SALE.has(id.get_slice("__", 1))


## Empieza a cargarlo. Devuelve el nodo (null si ese no muestra nada): sigue solo hasta que el hechizo sale, y si se corta hay que llamar a cortar().
static func cargar(quien: Node3D, id: String, segundos: float) -> Node3D:
	cortar(quien)
	var n := id.get_slice("__", 1)
	if not n in SE_CARGAN or not quien.is_inside_tree():
		return null
	var m := _magia(quien, n, quien.get_tree().current_scene if quien.get_tree().current_scene != null else quien.get_parent())
	m.sale = float(SALE[n][0])
	m.cargando = true
	m.ritmo = (m.sale - 0.2) / maxf(0.1, segundos)
	m.vence = segundos + 0.9
	quien.set_meta("magia_cargando", m)
	return m


static func cortar(quien: Node3D) -> void:
	if quien.has_meta("magia_cargando"):
		var m = quien.get_meta("magia_cargando")
		quien.remove_meta("magia_cargando")
		if is_instance_valid(m):
			(m as Node).queue_free()


static func dibujar(id: String, ctx: Dictionary) -> void:
	var n := str(ctx["mec"].get("receta", id.get_slice("__", 1)))
	var q: Node3D = ctx["quien"]
	cortar(q)
	var m := _magia(q, n, ctx["escena"])
	m.sale = float(SALE[n][0])
	m.t = m.sale
	m.fin = float(SALE[n][1])
	var mec: Dictionary = ctx["mec"]
	# El efecto vive hasta el último impacto, incluso si el nuevo catálogo alarga el hechizo.
	var dur := maxf(float(mec.get("duracion", 0)), float(mec.get("cada", 0)) * int(mec.get("golpes", mec.get("meteoros", 0))))
	m.fin = m.sale + 0.60 if mec.get("canal_mantenido", false) else maxf(m.fin, m.sale + float(ctx.get("t_impacto", 0)) + dur + 0.9)
	m.empezar(ctx)


## El tiro del bastón: sale del cubo encendido, con la forma del elemento, y al llegar avisa. Devuelve cuánto tarda, igual que AtaqueBasico.disparar.
static func tiro(padre: Node, quien: Node3D, hasta: Vector3, al_llegar: Callable, elemento: String, segundos: float, rareza := "normal") -> float:
	var m := _magia(quien, "tiro", padre)
	m.elemento = elemento
	m.al_llegar = al_llegar
	m.del_arma = {"superior": "DestH", "epico": "DestV", "legendario": "DestR"}.get(rareza, "")
	m.a = m.to_local(quien.vivo.punta_arma())
	m.b = m.to_local(hasta)
	m.vuela = maxf(0.05, segundos)
	m.fin = m.vuela + 0.55
	m.ella = quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).ends_with("_hembra")
	return m.vuela


## Pide las piezas antes de que hagan falta.
static func adelanta() -> void:
	if Piezas.mallas.is_empty() and ResourceLoader.load_threaded_get_status(PIEZAS) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(PIEZAS)


static func _magia(quien: Node3D, que: String, padre: Node) -> Magia:
	var m := Magia.new()
	m.quien = quien
	m.que = que
	var c = quien.get("_calidad_visual")
	m.calidad = clampi(int(c), 0, 3) if c != null else (int(quien.vivo._calidad) if quien.get("vivo") != null and is_instance_valid(quien.vivo) else 1)
	padre.add_child(m)
	m.mirar(Piezas.frente(quien))
	return m


## Las piezas del .glb con los materiales del juego, una vez para todos.
class Piezas extends RefCounted:
	static var mallas := {}
	static var _mats := {}

	static func frente(quien: Node3D) -> Vector3:
		var v = quien.get("vivo")
		var f: Vector3 = v.global_basis.z if v != null and is_instance_valid(v) else quien.global_basis.z
		return Vector3(f.x, 0, f.z).normalized()

	## Una pieza con sus materiales del juego. Los haces de luz se arman aquí: un solo cilindro sin tapas.
	static func malla(nombre: String) -> Mesh:
		if mallas.is_empty():
			var pedida := ResourceLoader.load_threaded_get_status(PIEZAS) != ResourceLoader.THREAD_LOAD_INVALID_RESOURCE
			var e: Node = ((ResourceLoader.load_threaded_get(PIEZAS) if pedida else load(PIEZAS)) as PackedScene).instantiate()
			for mi: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
				var me := mi.mesh
				for s in me.get_surface_count():
					var mt := me.surface_get_material(s)
					me.surface_set_material(s, _material(mt.resource_name if mt != null else "Chispa"))
				mallas[String(mi.name)] = me
			e.free()
			for h in ["HazF", "HazH", "HazR", "HazV"]:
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
				am.surface_set_material(0, _material(h))
				mallas[h] = am
		return mallas.get(nombre)

	static func _material(nombre: String) -> Material:
		if not _mats.has(nombre):
			var d: Array = MATERIAL.get(nombre, MATERIAL["Chispa"])
			if d[0] == "mate":
				var s := StandardMaterial3D.new()
				s.vertex_color_use_as_albedo = true
				s.albedo_color = Color(d[1].x, d[1].y, d[1].z).linear_to_srgb()
				s.roughness = d[3]
				if d[2] != Vector3.ZERO:
					s.emission_enabled = true
					s.emission = Color(d[2].x, d[2].y, d[2].z).linear_to_srgb()
				_mats[nombre] = s
			else:
				var m := ShaderMaterial.new()
				m.shader = load("res://juego3d/materiales/magia_%s.gdshader" % d[0])
				if d[0] == "velo":
					m.set_shader_parameter("color", Vector4(d[1].x, d[1].y, d[1].z, d[2]))
				else:
					m.set_shader_parameter("color", d[1])
				if d[0] == "haz":
					m.set_shader_parameter("alto", nombre != "Viento")
				_mats[nombre] = m
		return _mats[nombre]


## Números al azar que en cada cuadro vuelven a salir iguales y en el mismo orden: así cada pieza sigue su propio camino.
class Dado extends RefCounted:
	var va := -1
	var _salieron := PackedFloat32Array()
	var _r := RandomNumberGenerator.new()

	func _init(semilla: int) -> void:
		_r.seed = semilla

	func randf() -> float:
		va += 1
		if va >= _salieron.size():
			_salieron.append(_r.randf())
		return _salieron[va]

	func randf_range(a: float, b: float) -> float:
		return a + (b - a) * self.randf()


## Un hechizo en marcha. Su lugar es el del mago al empezar, con +Z hacia donde lo lanza: todo lo de abajo está en esas medidas (bloques), y `t` en segundos.
class Magia extends Node3D:
	const O := Vector3.ZERO
	const Y := Vector3.UP
	const Z := Vector3(0, 0, 1)
	const I := Basis.IDENTITY

	var quien: Node3D
	var que := ""
	var calidad := 1
	var t := 0.0
	var sale := 0.0
	var fin := 9.0
	var ritmo := 1.0
	var cargando := false
	var vence := INF
	# de dónde sale y a dónde va
	var a := Vector3(0.15, 1.05, 0.75)
	var b := Vector3(0, 1.0, 4.0)
	var c := Vector3(0, 0, 4.0)
	var R := 1.0
	var vuela := 0.3
	var alto := 1.9
	var victima: Node3D = null
	var puntos: Array = []
	var golpes: Array = []               # [segundo, dónde, alto, a quién]: lo que de verdad golpeó
	var mec := {}
	var lanz: Node = null
	# el tiro del bastón
	var elemento := ""
	var al_llegar := Callable()
	var ella := false
	var del_arma := ""                   # la rareza del bastón, en la estela: superior celeste, épica violeta, legendaria dorada

	var _este := {}                      # pieza -> los lugares de este cuadro
	var _mm := {}                        # pieza -> MultiMeshInstance3D
	var _pisos := {}
	var _luz: OmniLight3D
	var _brilla := [0.0, Vector3.ZERO, Color.WHITE]
	var _y0 := 0.0
	var _sem := 0
	var _hecho := {}
	var _dados := {}

	func mirar(d: Vector3) -> void:
		_y0 = quien.global_position.y
		global_transform = Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), quien.global_position)
		_sem = (hash(que) ^ int(quien.global_position.x * 7.0)) & 0xffff

	func _ready() -> void:
		process_priority = 60                # después de que el mago se movió: lo que lleva en la mano va con la mano

	func empezar(ctx: Dictionary) -> void:
		mec = ctx["mec"]
		lanz = ctx["lanzador"]
		mirar(ctx["dir"])
		R = float(mec.get("radio", 1.0))
		var o = ctx.get("principal")
		victima = o if o != null and is_instance_valid(o) else null
		alto = _alto_de(victima)
		c = to_local(ctx["punto"])
		c.y = _piso(c)
		b = _pecho(victima) if victima != null else Vector3(c.x, _piso(c) + 1.0, c.z)
		var v = _vivo()
		a = to_local(v.palma("D") if v != null else quien.global_position + Vector3(0, 1.1, 0))
		vuela = maxf(0.06, float(ctx.get("t_impacto", 0.3)))
		var yo: WeakRef = weakref(self)      # lo llama el lanzador cuando de verdad golpea
		ctx["al_golpe"] = func(x: Node3D) -> void:
			var m = yo.get_ref()
			if m != null and is_instance_valid(x):
				m.golpes.append([m.t, m.to_local(x.global_position), m._alto_de(x), x])
		if que == "chispa":
			ctx["al_saltar"] = func(_de: Vector3, x: Node3D, _n: int) -> void:
				var m = yo.get_ref()
				if m != null and is_instance_valid(x):
					m.puntos.append([m.t, m._pecho(x)])
		elif que == "meteoro":
			for p: Vector3 in ctx["lanzador"].puntos_meteoros(ctx):
				var l := to_local(p)
				puntos.append(Vector3(l.x, _piso(l), l.z))
		elif que == "descarga":
			a = to_local(v.punta_arma()) if v != null else a
		elif que == "teletransporte":
			c = Vector3(0, 0, float(mec.get("mov", {}).get("dist", 6.0)))
			_esconder(true)
		_process(0.0)

	func _espera_salida() -> bool:
		return quien.get("vivo") != null and is_instance_valid(quien.vivo) and quien.vivo._cargando != ""

	func _process(dt: float) -> void:
		t += dt * ritmo
		vence -= dt
		if not is_instance_valid(quien) or vence <= 0.0 or t > fin:
			queue_free()
			return
		if cargando:
			if t >= sale - 0.2:
				ritmo = 0.0 if _espera_salida() else 1.0
			if t >= sale:
				t = sale - 0.001
			var f: Vector3 = Piezas.frente(quien)
			global_transform = Transform3D(Basis(Vector3.UP, atan2(f.x, f.z)), quien.global_position)
		for k in _este:
			(_este[k] as Array).clear()
		_brilla = [0.0, Vector3.ZERO, Color.WHITE]
		call(("_carga_" if cargando else "_") + que)
		for k: String in _este:
			var l: Array = _este[k]
			var mi: MultiMeshInstance3D = _mm[k]
			var mm := mi.multimesh
			if l.size() > mm.instance_count:
				mm.instance_count = nearest_po2(maxi(4, l.size()))
			mm.visible_instance_count = l.size()
			mi.visible = not l.is_empty()
			for i in l.size():
				mm.set_instance_transform(i, l[i])
		_alumbrar()

	func _exit_tree() -> void:
		if que == "teletransporte" and not cargando:
			_esconder(false)

	# ---------------------------------------------------------------- ayudas

	func _vivo() -> Node3D:
		return quien.vivo if is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) else null

	func _mano() -> Vector3:
		var v = _vivo()
		return to_local(v.palma("D")) if v != null else Vector3(0.15, 1.05, 0.75)

	func _cubo() -> Vector3:
		var v = _vivo()
		return to_local(v.punta_arma()) if v != null else Vector3(-0.25, 1.55, 1.40)

	func _alto_de(o) -> float:
		if o == null or not is_instance_valid(o):
			return 1.9
		var d = o.get("datos")
		return clampf(float(d["alto"]), 0.5, 4.5) if d is Dictionary and d.has("alto") else 1.9

	func _pecho(o: Node3D) -> Vector3:
		return to_local(o.global_position) + Y * _alto_de(o) * 0.55

	## A qué altura está el suelo ahí, respecto del mago.
	func _piso(p: Vector3) -> float:
		var k := Vector2i(roundi(p.x * 2.0), roundi(p.z * 2.0))
		if not _pisos.has(k):
			_pisos[k] = clampf(float(lanz._suelo(to_global(p), global_position.y)) - global_position.y, -3.0, 3.0) if lanz != null and is_instance_valid(lanz) else 0.0
		return _pisos[k]

	func _p(n: String, lugar: Vector3, giro: Basis, e: float) -> void:
		if e > 0.003:
			_lista(n).append(Transform3D(giro.scaled_local(Vector3(e, e, e)), lugar))

	func _q(n: String, lugar: Vector3, giro: Basis, e: Vector3) -> void:
		if e.x > 0.003 and e.y > 0.003 and e.z > 0.003:
			_lista(n).append(Transform3D(giro.scaled_local(e), lugar))

	func _lista(n: String) -> Array:
		if not _este.has(n):
			_este[n] = []
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Piezas.malla(n)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.lod_bias = 128.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.custom_aabb = AABB(Vector3(-12, -4, -12), Vector3(24, 18, 28))
			add_child(mi)
			_mm[n] = mi
		return _este[n]

	func _alumbra(p: Vector3, que_luz: String, e: float) -> void:
		if e > float(_brilla[0]):
			_brilla = [e, p, LUZ[que_luz]]

	func _alumbrar() -> void:
		if calidad >= 2:
			return
		var e := float(_brilla[0])
		if _luz == null:
			if e < 0.05:
				return
			_luz = OmniLight3D.new()
			_luz.omni_range = 6.0
			_luz.shadow_enabled = false
			add_child(_luz)
		_luz.visible = e >= 0.05
		if e >= 0.05:
			_luz.light_energy = e * 0.9
			_luz.position = _brilla[1]
			_luz.light_color = _brilla[2]

	## Cuántas piezas sueltas, según la calidad.
	func _n(n: int) -> int:
		return n if calidad < 2 else maxi(1, int(n * (0.7 if calidad == 2 else 0.45)))

	func _az(i: int, j := 0, k := 0) -> Dado:
		var cual := (i * 1024 + j) * 1024 + k
		var d: Dado = _dados.get(cual)
		if d == null:
			d = Dado.new(((i * 73856093) ^ (j * 19349663) ^ (k * 83492791)) + _sem * 101)
			_dados[cual] = d
		d.va = -1
		return d

	func _una(n: String, f: Callable) -> void:           # una sola vez
		if not _hecho.has(n):
			_hecho[n] = true
			f.call()

	func _suena(n: String, p: Vector3, db := 0.0, tono := 1.0) -> void:
		Son.ef(n, to_global(p), db, tono)

	static func suave(u: float) -> float:
		u = clampf(u, 0.0, 1.0)
		return u * u * (3.0 - 2.0 * u)

	static func nace(u: float, ab := 0.15, ci := 0.35) -> float:
		return 0.0 if u <= 0.0 or u >= 1.0 else suave(u / ab) * suave((1.0 - u) / ci)

	static func rapido(u: float) -> float:
		return 1.0 - pow(1.0 - clampf(u, 0.0, 1.0), 3.0)

	static func ry(x: float) -> Basis:
		return Basis(Vector3.UP, x)

	static func rx(x: float) -> Basis:
		return Basis(Vector3.RIGHT, x)

	static func rz(x: float) -> Basis:
		return Basis(Vector3(0, 0, 1), x)

	static func lleva(de: Vector3, a_: Vector3) -> Basis:
		a_ = a_.normalized() if a_.length_squared() > 1e-9 else de
		if de.dot(a_) < -0.9999:
			return Basis(Vector3.UP if absf(de.y) < 0.9 else Vector3.RIGHT, PI)
		return Basis(Quaternion(de, a_))

	static func plano(p: Vector3) -> Vector3:
		return Vector3(p.x, 0, p.z)

	static func dir_(g: float) -> Vector3:
		return Vector3(cos(g), 0, sin(g))

	## Reventón de fuego: destello, corona de llamas que se abre, onda, brasas con peso, humo y la mancha que queda.
	func _llamarada(t0: float, p: Vector3, r: float, n: int, dura := 0.62, k0 := 0, alto_ := 1.0) -> void:
		if t < t0:
			return
		var u := (t - t0) / dura
		var q := _az(1, k0)
		if u < 1.0:
			if u < 0.5:
				_p("DestF", p + Y * 0.12, ry(k0 + 2.0 * u), r * 1.05 * nace(u * 2.0, 0.18, 0.55))
			for i in n:
				var g := TAU * i / n + q.randf_range(-0.2, 0.2)
				var d := dir_(g)
				_p("Llama%d" % (i % 3), p + d * r * q.randf_range(0.75, 1.1) * 0.62 * rapido(u * 1.3), lleva(Y, Y + d * (0.95 - 0.5 * u)) * ry(g), r * alto_ * q.randf_range(0.62, 1.0) * nace(u, 0.16, 0.62))
			_p("Llama%d" % (k0 % 3), p, ry(k0), r * 1.25 * alto_ * nace(u, 0.14, 0.60))
			_alumbra(p + Y * 0.8, "F", 3.6 * (1.0 - u))
		u = (t - t0) / 0.55
		if u < 0.85:
			_q("OndaF", p + Y * 0.02, ry(k0), Vector3(1, 0.55 + 0.6 * (1.0 - u), 1) * r * (0.25 + 0.95 * rapido(u)))
		for i in _n(8):
			var w := t - t0 - q.randf_range(0.0, 0.05)
			var T := q.randf_range(0.55, 0.95)
			var g := q.randf_range(0.0, TAU)
			var v := q.randf_range(1.2, 2.8) * sqrt(r)
			var vy := q.randf_range(2.2, 4.4)
			if w > 0.0 and w < T:
				_p("Brasa%d" % (i % 3), p + dir_(g) * v * w + Y * maxf(0.03, 0.1 + vy * w - 4.9 * w * w), rx(9.0 * w) * ry(7.0 * w), 1.5 * (1.0 - w * w / (T * T)))
		for i in _n(6):                                      # el humo sube en rizos chicos, unos detrás de otros
			u = (t - t0 - 0.08 - 0.055 * i) / (0.95 + 0.07 * i)
			var g := 2.4 * i + k0
			if u > 0.0 and u < 1.0:
				_p("Humo0", p + dir_(g + 0.5 * u) * r * (0.16 + 0.30 * sqrt(i / 6.0)) * (1.0 + 0.35 * u) + Y * r * (0.16 + (1.25 - 0.10 * i) * rapido(u * 0.8)), ry(g + 1.4 * u), r * (0.27 - 0.018 * i) * nace(u, 0.22, 0.62))
		u = (t - t0) / 3.2
		if u < 1.0:
			_p("Quemado0", p + Y * 0.01, ry(k0 * 2.1), r * 0.84 * suave(u * 22.0) * suave((1.0 - u) / 0.18))

	func _astillas(t0: float, p: Vector3, n := 9, r := 0.7, k0 := 0, vy := 2.6) -> void:
		var w := t - t0
		if w <= 0.0 or w > 0.9:
			return
		var q := _az(2, k0)
		for i in n:
			var g := TAU * i / n + q.randf_range(-0.3, 0.3)
			var v := q.randf_range(0.8, 2.0) * r
			var y0 := q.randf_range(0.1, 1.0)
			var T := q.randf_range(0.55, 0.85)
			var vv := vy * q.randf_range(0.5, 1.1)
			if w < T:
				_p("Trozo%d" % (i % 2), p + dir_(g) * (0.25 * r + v * w) + Y * maxf(0.04, y0 + vv * w - 4.9 * w * w), rx(8.0 * w + i) * rz(5.0 * w), 1.15 * (1.0 - pow(w / T, 3.0)))

	## Un rayo de un punto a otro, que cambia de forma cada dos cuadros.
	func _rayo(de: Vector3, a_: Vector3, k: int, pieza := "Rayo", n := 6, g := 1.0) -> void:
		var d := a_ - de
		var l := d.length()
		if l < 0.05:
			return
		var i := int(t * 30.0 + k * 3.7)
		var s := clampf(l * 0.42, 0.55, 3.2) * g
		_q("%s%d" % [pieza, (i * 5 + k) % n], de, lleva(Z, d / l) * rz(2.4 * i), Vector3(s, s, l))

	func _destello(cual: String, t0: float, dura: float, p: Vector3, e: float, ab := 0.15, ci := 0.7) -> void:
		var u := (t - t0) / dura
		if u > 0.0 and u < 1.0:
			_p(cual, p, rz(u * 2.0) * ry(u), e * nace(u, ab, ci))

	func _copos(t0: float, t1: float, n: int, k0: int, e: float, donde: Callable) -> void:
		for i in _n(n):
			var q := _az(3, k0, i)
			var T := q.randf_range(0.7, 1.3)
			var u := fposmod((t - t0) / T + q.randf(), 1.0)
			if t > t0 and t < t1 + 0.3:
				_p("Copo0", donde.call(i, u, q), ry(5.0 * u + i) * rx(3.0 * u), e * q.randf_range(0.6, 1.3) * nace(u, 0.2, 0.3) * suave((t1 + 0.3 - t) / 0.3))

	func _nubes(p: Vector3, r: float, k: float, n := 7, y := 5.2, k0 := 0) -> void:
		for i in n:
			var g := TAU * i / maxf(1.0, n - 1)
			_q("NubeN%d" % (i % 2), p + dir_(g) * r * 0.62 * (1.0 if i > 0 else 0.0) + Y * (y + 0.25 * sin(i * 2.0 + t + k0)), ry(i + 0.15 * t), Vector3(1, 0.85, 1) * r * 0.62 * k)

	func _esconder(si: bool) -> void:
		if is_instance_valid(quien):
			for p in ["modelo", "_modelo"]:
				var m = quien.get(p)
				if m is Node3D:
					m.visible = not si

	# ---------------------------------------------------------------- lo que junta mientras carga

	func _carga_bola_de_fuego() -> void:
		var k := suave((t - 0.10) / 0.42)
		var m := _mano()
		_p("Bola", m + Vector3(0, 0.17 * k, 0.03), lleva(Z, Vector3(0.05, 0.9, 0.5)) * rz(5.0 * t), 0.62 * k * (1.0 + 0.07 * sin(TAU * t * 9.0)))
		_alumbra(m, "F", 1.3 * k)
		for i in 10:                                         # las brasas que junta entran en espiral
			var w := fposmod(t * 2.1 + i / 10.0, 1.0)
			var r := 0.75 * (1.0 - w)
			var g := TAU * (i / 10.0 * 3.0 + w * 0.9)
			_p("Brasa%d" % (i % 3), m + Vector3(cos(g) * r, 0.55 * (1.0 - w) * sin(i * 2.1) + 0.12, sin(g) * r), ry(g), 1.1 * nace(w, 0.2, 0.2) * k)

	func _carga_muro_de_llamas() -> void:
		var k := suave((t - 0.14) / 0.40)
		for i in 12:
			_p("Llama%d" % (i % 3), Vector3(-2.4 + 4.8 * i / 11.0, 0, 3.0), ry(i), 0.17 * k * (1.0 + 0.3 * sin(9.0 * t + i * 1.7)))
		_alumbra(Vector3(0, 0.3, 3.0), "F", 0.8 * k)

	func _carga_lanza_de_hielo() -> void:
		var m := _mano()
		var k := suave((t - 0.18) / 0.34)
		var x := (m + Vector3(-0.06, 1.09, 0.72)) * 0.5 + Z * 0.18
		_q("Lanza", x, lleva(Z, Vector3(-0.06, 1.09, 1.02) - m) * rz(2.2 * t), Vector3(k, k, 0.35 + 0.65 * k) * 0.92)
		_alumbra(x, "H", 1.1 * k)
		_copos(0.1, 9.0, 12, 0, 0.07, func(_i: int, v: float, q: Dado) -> Vector3:
			return x + Vector3(cos(TAU * (q.randf() + v * 0.8)), sin(TAU * (q.randf() + v)), 0) * 0.62 * (1.0 - v) + Z * q.randf_range(-0.5, 0.6))

	func _carga_ventisca() -> void:                         # arriba del bastón, el embudo que está revolviendo
		var k := suave((t - 0.5) / 0.6)
		if k <= 0.0:
			return
		var p := _cubo() + Y * 0.35
		_q("Vientos", p, ry(-9.0 * t), Vector3(0.62, 0.75, 0.62) * k)
		_q("Vientos", p + Y * 0.15, ry(-13.0 * t), Vector3(0.40, 0.9, 0.40) * k)
		_copos(0.4, 9.0, 14, 3, 0.06, func(_i: int, v: float, q: Dado) -> Vector3:
			var g := TAU * (q.randf() - v * 1.5)
			return p + dir_(g) * (0.25 + 0.5 * v) + Y * 0.9 * v)
		_alumbra(p, "H", 1.1 * k)

	func _carga_meteoro() -> void:
		_carga_bola_de_fuego()

	func _carga_nova_helada() -> void:
		_carga_lanza_de_hielo()

	func _carga_prision_de_hielo() -> void:
		_carga_lanza_de_hielo()

	func _carga_chispa() -> void:
		_carga_descarga()

	func _carga_descarga() -> void:
		var k := suave((t - 0.14) / 0.40)
		var x := _cubo()
		_p("BolaR", x, rz(9.0 * t) * rx(6.0 * t), 0.75 * k * (1.0 + 0.10 * sin(TAU * t * 13.0)))
		for j in 3:
			if int(t * 24.0 + j) % 2 == 1:
				_rayo(x + Vector3(0.75 * cos(2.1 * j + 5.0 * t), 0.55 * sin(3.0 * j), 0.5 * sin(2.1 * j + 5.0 * t)), x, j, "RayoA", 3, 0.7)
		_alumbra(x, "A", 1.5 * k)

	func _carga_campo_estatico() -> void:                   # llama al rayo con la mano en alto
		var m := _mano()
		if t > 0.42 and int(t * 22.0) % 3 != 0:
			_rayo(m + Vector3(0.4, 3.2, 0.6), m, 90, "Rayo", 6, 0.8)
			_p("DestR", m, rz(9.0 * t), 0.38)
			_alumbra(m, "R", 1.8)

	func _carga_tormenta_electrica() -> void:
		var k := suave((t - 0.5) / 0.6)
		var p := Vector3(0, _mano().y + 0.02, _mano().z + 0.06)
		_p("BolaR", p, rz(8.0 * t), 0.52 * k * (1.0 + 0.1 * sin(TAU * t * 11.0)))
		_alumbra(p, "R", 1.5 * k)

	# ---------------------------------------------------------------- los que salen

	func _bola_de_fuego() -> void:
		var u := (t - sale) / vuela
		if u < 1.0:
			var d := (b - a).normalized()
			var x := a.lerp(b, u)
			_p("Bola", x, lleva(Z, d) * rz(8.0 * t), 1.0 + 0.06 * sin(TAU * t * 11.0))
			_alumbra(x, "F", 2.0)
			for i in _n(9):
				var w := u - 0.035 * (i + 1)
				var q := _az(4, i)
				if w > 0.0:
					_p("Brasa%d" % (i % 3), a.lerp(b, w) + Vector3(q.randf_range(-0.14, 0.14), q.randf_range(-0.1, 0.2), 0), rx(9.0 * t + i), 1.4 * (1.0 - i / 10.0))
			for i in 4:
				var w := u - 0.09 * (i + 1)
				if w > 0.0:
					_p("Humo0", a.lerp(b, w) + Y * (0.05 + 0.05 * i), ry(i), 0.12 + 0.035 * i)
			return
		_una("revienta", func() -> void: _suena("hab_fuego", b, 1.0, 0.85))
		_llamarada(sale + vuela, Vector3(b.x, _piso(b) + 0.05, b.z), 1.5, _n(13), 0.66)

	## Cinco columnas en fila, cruzadas al camino, que se levantan una detrás de otra.
	func _muro_de_llamas() -> void:
		var D := float(mec.get("duracion", 5.0))
		for i in 5:
			var w := t - sale - 0.07 * i
			var k := suave(w / 0.22) * (1.0 - suave((w - D + 0.2) / 0.5))
			if w <= 0.0 or k <= 0.01:
				continue
			var x := c + Vector3(-2.0 + i, 0, 0)
			x.y = _piso(x)
			var h := 1.55 * (1.0 + 0.16 * sin(TAU * (w * 1.25 - i * 0.23)) + 0.22 * exp(-5.0 * w)) * k
			for j in (6 if calidad < 3 else 4):
				var g := TAU * j / 6.0 + i
				var r := 0.30 if j > 0 else 0.0
				_q("Llama%d" % ((i + j + int(t * 7.0 + j * 0.37)) % 3), x + Vector3(cos(g) * r, 0, sin(g) * r * 0.75), ry(g + 0.5 * sin(3.0 * t + j)),
						Vector3(0.95, 1.0 if j == 0 else 0.62 + 0.12 * sin(TAU * (1.7 * w + j * 0.31)), 0.95) * h * (1.0 if j == 0 else 0.92))
			_q("HazF", x, I, Vector3(0.55, 1.7 * k, 0.55))
			_q("Quemado0", x + Y * 0.01, ry(i), Vector3(0.66, 1, 0.62) * k)
			if i == 2:
				_alumbra(x + Y * 0.8, "F", 2.0 * k * (1.0 + 0.12 * sin(t * 13.0)))
			for j in _n(3):
				var q := _az(5, i, j)
				var v := fposmod(w * q.randf_range(0.7, 1.1) + q.randf(), 1.0)
				_p("Brasa%d" % (j % 3), x + Vector3(q.randf_range(-0.4, 0.4) + 0.12 * sin(6.0 * v), 0.4 + 2.0 * v, q.randf_range(-0.3, 0.3)), rx(6.0 * v), 1.3 * nace(v, 0.2, 0.4) * k)

	func _dardo_de_fuego() -> void:
		if mec.has("revela_s"):
			var w := t - sale
			_llamarada(sale, Vector3.ZERO, R, 24, 0.85)
			for i in 8:
				_llamarada(sale + 0.10, dir_(TAU * i / 8.0) * R * 0.65, 0.55, 6, 0.65, i)
			_una("revela", func() -> void: _suena("hab_fuego", Vector3.ZERO, 0.0, 1.1))
			_alumbra(Y, "F", 2.5 * exp(-5.0 * w))
			return
		var u := (t - sale) / vuela
		if u < 1.0:
			var x := a.lerp(b, u)
			_p("Dardo", x, lleva(Z, b - a) * rz(14.0 * t), 1.05)
			_alumbra(x, "F", 1.3)
			for i in _n(12):
				var w := u - 0.04 * (i + 1)
				if w > 0.0:
					_p("Brasa%d" % (i % 3), a.lerp(b, w) + Vector3(0.05 * sin(9.0 * i), 0.05 * cos(7.0 * i) - 0.25 * pow(0.04 * i, 1.5), 0), rx(t * 9.0), 1.3 * (1.0 - i / 12.0))
			return
		_una("pega", func() -> void: _suena("hab_fuego", b, -3.0, 1.25))
		_destello("DestF", sale + vuela, 0.30, b, 1.0)
		if victima != null and is_instance_valid(victima) and t < sale + vuela + 0.6:      # y le prende
			var p := to_local(victima.global_position)
			var k := suave((t - sale - vuela) / 0.15) * suave((sale + vuela + 0.6 - t) / 0.3)
			for i in 4:
				var g := TAU * i / 4.0 + 0.5
				_p("Llama%d" % ((i + int(t * 8.0)) % 3), p + dir_(g) * 0.16 * alto + Y * alto * (0.10 + 0.18 * i), ry(i + t), alto * 0.30 * (1.0 + 0.2 * sin(TAU * (3.0 * t + i * 0.3))) * k)

	func _columna_de_fuego() -> void:
		if mec.get("canal_mantenido", false):
			var w := t - sale
			var alcance := float(mec.get("alcance", 5.0))
			var apertura := deg_to_rad(float(mec.get("angulo", 65.0)) * 0.5)
			var k := suave(w / 0.07) * (1.0 - suave((w - 0.42) / 0.18))
			for i in _n(28):
				var q := _az(19, i, 0)
				var v := fposmod(w * 2.0 + q.randf(), 1.0)
				var z := 0.35 + alcance * v
				var x := tan(apertura) * z * q.randf_range(-0.85, 0.85)
				var p := a.lerp(Vector3(x, 0.6 + 0.65 * v, z), suave(v / 0.2))
				_q("Llama%d" % (i % 3), p, ry(q.randf_range(-PI, PI)),
					Vector3(0.48 + v * 0.7, 0.55 + v * 0.9, 0.48 + v * 0.7) * k * nace(v, 0.1, 0.12))
				if i % 3 == 0:
					_p("Brasa%d" % (i % 3), p + Y * 0.40, rx(w * 8.0), k)
			_alumbra(Vector3(0, 1, 1.7), "F", 2.7 * k)
			_una("torrente", func() -> void: _suena("hab_fuego", Vector3(0, 0.5, 1.5), -10.0, 1.2))
			return
		var re := vuela
		var t1 := sale + re
		var k := suave((t - sale) / 0.22) * (1.0 - suave((t - t1 - 0.9) / 0.3))
		if k > 0.01:
			_p("PisoF", c + Y * 0.012, ry(1.2 * t), R * k)
			_p("PisoF2", c + Y * 0.020, ry(-1.8 * t), R * 0.62 * k)
			_q("HazF", c, I, Vector3(R * 0.96, 0.30 + 0.5 * minf(1.0, (t - sale) / re), R * 0.96) * k)
			_alumbra(c + Y * 0.4, "F", 0.9 * k)
		if t < t1:
			for i in _n(16):
				var r := R * 0.8 * sqrt((i + 0.5) / 16.0)
				_p("Brasa%d" % (i % 3), c + dir_(2.4 * i) * r + Y * (0.1 + 1.4 * fposmod((t - sale) * 1.6 + i * 0.37, 1.0)), rx(t * 7.0), 1.4 * k)
			return
		_una("sube", func() -> void:
			_suena("hab_fuego", c, 2.0, 0.72)
			_suena("impacto_contundente", c, -3.0, 0.8))
		var w := t - t1
		if w < 1.15:
			var q := suave(w / 0.12) * (1.0 - suave((w - 0.75) / 0.4))
			var H := 4.2 * rapido(w / 0.22)
			for j in 4:                                       # cuatro pisos de llamas que giran, cada uno para su lado
				var n: int = [9, 8, 6, 4][j]
				var r: float = R * [0.72, 0.58, 0.42, 0.22][j]
				for i in n:
					var g: float = TAU * i / n + (5.5 if j % 2 == 1 else -4.5) * w + j
					_p("Llama%d" % ((i + j) % 3), c + dir_(g) * r + Y * H * [0.0, 0.20, 0.42, 0.62][j], ry(-g) * rz(-0.16 + 0.10 * j), [1.45, 1.55, 1.5, 1.4][j] * q * (1.0 + 0.14 * sin(TAU * (4.0 * w + i * 0.27))))
			_q("HazF", c, I, Vector3(R * 0.9, H * 1.25, R * 0.9) * q)
			_q("HazF", c, I, Vector3(R * 0.5, H * 1.5, R * 0.5) * q)
			_alumbra(c + Y * 1.5, "F", 4.6 * q)
		_llamarada(t1, c, R, _n(12), 0.5, 1)

	func _meteoro() -> void:
		var cada := float(mec.get("cada", 0.4))
		var golpe := float(mec.get("radio_golpe", 2.0))
		var ultimo := sale + vuela + cada * puntos.size()
		var k := suave((t - sale) / 0.30) * (1.0 - suave((t - ultimo - 0.2) / 0.4))
		if k > 0.01:
			_p("PisoF", c + Y * 0.010, ry(0.6 * t), R * k)
			_p("PisoF2", c + Y * 0.018, ry(-0.9 * t), R * 0.55 * k)
			_q("HazF", c, I, Vector3(R * 0.98, 0.45 * k, R * 0.98))
			_alumbra(c + Y * 1.2, "F", 1.2 * k)
		var d := Vector3(0.42, -1, 0.30).normalized()
		for i in puntos.size():
			var ti := sale + vuela + cada * i
			var x: Vector3 = puntos[i]
			var av := suave((t - ti + 0.8) / 0.2) * (1.0 - suave((t - ti) / 0.12))
			if av > 0.01:                                     # dónde va a caer: un aro que se cierra
				_p("OndaF", x + Y * 0.02, ry(3.0 * t), golpe * (1.0 - 0.55 * clampf((t - ti + 0.8) / 0.8, 0.0, 1.0)) * av)
				_p("OndaF", x + Y * 0.02, ry(-t), golpe * av * 0.98)
			var w := (t - ti) / 0.55 + 1.0
			if w > 0.0 and w < 1.0:
				var y := x - d * 9.5 * (1.0 - w)
				_p("Roca0", y, lleva(Z, d) * rz(3.0 * t + i), 1.35 * suave(w * 5.0))
				_alumbra(y, "F", 1.9)
			if t < ti:
				continue
			_una("cae%d" % i, func() -> void:
				_suena("hab_fuego", x, 2.0, randf_range(0.75, 0.95))
				_suena("impacto_contundente", x, 0.0, randf_range(0.7, 0.9))
				_sacudir(0.10))
			_llamarada(ti, x, golpe, _n(10), 0.62, 2 + i, 0.95)
			w = t - ti
			for j in _n(4):
				var z := _az(6, i, j)
				var g := z.randf_range(0.0, TAU)
				if w < 0.85:
					_p("Escombro0", x + dir_(g) * z.randf_range(1.5, 3.2) * w + Y * maxf(0.06, 0.1 + 4.0 * w - 4.9 * w * w), rx(9.0 * w) * ry(j), 1.5 * (1.0 - pow(w / 0.85, 4.0)))

	func _sacudir(cuanto: float) -> void:
		var cam = quien.get("camara")
		if cam != null and cam.has_method("sacudir"):
			cam.sacudir(cuanto, 0.25)

	func _lanza_de_hielo() -> void:
		var largo := float(mec.get("alcance", 8.0))
		var va := largo / 24.0
		var u := (t - sale) / va
		var f := Vector3(-0.06, 1.09, 0.72)
		if u < 1.0:
			var x := f + Z * largo * u
			_p("Lanza", x, rz(9.0 * t), 1.15)
			_alumbra(x, "H", 1.8)
			for i in range(1, _n(9)):
				_p("Copo0", f + Z * largo * maxf(0.0, u - 0.05 * i) + Vector3(0.16 * sin(4.0 * i), 0.16 * cos(5.0 * i), 0), ry(9.0 * t + i), 0.07)
		for i in 13:                                          # la escarcha que deja en el suelo, con sus cristales
			var s := (i + 1) / 13.0
			var w := t - sale - s * va
			var e := suave(w / 0.14) * (1.0 - suave((w - 1.7) / 0.4))
			if w > 0.0 and e > 0.01:
				var x := Vector3(f.x + _az(7, i).randf_range(-0.12, 0.12), 0, f.z + largo * s)
				x.y = _piso(x)
				_p("Escarcha0", x, ry(i * 1.7), 1.15 * e)
				if i % 2 == 1:
					var l := 0.26 if i % 4 == 1 else -0.26
					_p("Cristal%d" % (i % 3), x + Vector3(l, 0, 0), ry(i) * rz(-0.35 if l > 0.0 else 0.35), 0.48 * e * (1.0 + 0.25 * exp(-9.0 * w)))
		for i in golpes.size():                               # cuando la punta pasa por cada uno
			var x: Vector3 = golpes[i][1]
			var tp := sale + maxf(0.0, x.z - f.z) / 24.0
			if t >= tp:
				_una("hiela%d" % i, func() -> void: _suena("hab_hielo", x, -2.0, 1.1))
			_destello("DestH", tp, 0.32, x + Y * 1.0, 0.95)
			_astillas(tp, x + Y * 0.3, 6, 0.7, i)

	func _nova_helada() -> void:
		var w := t - sale
		var u := w / 0.42
		if u < 1.4:
			_q("OndaH", Y * 0.02, ry(0.5), Vector3(1, 0.8 + 0.8 * maxf(0.0, 1.0 - u), 1) * (0.3 + R * rapido(u)))
			_q("HazH", O, I, Vector3(R * rapido(u), maxf(0.01, 1.0 - u * 0.7), R * rapido(u)))
		var e := suave(w / 0.3) * (1.0 - suave((w - 1.8) / 0.4))
		_p("PisoH", Y * 0.012, ry(0.3 * t), R * e)
		_alumbra(Y * 0.6, "H", 3.2 * maxf(0.0, 1.0 - w / 0.5) + 0.6 * e)
		for j in 3:                                           # tres rondas de cristales, cada una más grande
			var n := _n([9, 14, 20][j])
			for i in n:
				var q := _az(8, j, i)
				var g := TAU * (i + 0.5 * (j % 2)) / n + q.randf_range(-0.08, 0.08)
				var ww := w - 0.10 * j - 0.02
				if ww <= 0.0:
					continue
				var k := suave(ww / 0.11) * (1.0 + 0.28 * exp(-9.0 * ww) * cos(18.0 * ww)) * (1.0 - suave((ww - 1.45 - q.randf_range(0.0, 0.2)) / 0.28))
				var x: Vector3 = dir_(g) * [0.95, 1.85, 2.75][j] * R / 3.0
				x.y = _piso(x) - 0.02
				_p("Cristal%d" % ((i + j) % 3), x, ry(-g) * rz(-q.randf_range(0.25, 0.55)), [0.75, 1.0, 1.25][j] * q.randf_range(0.65, 1.1) * k)
		for i in golpes.size():
			_astillas(float(golpes[i][0]), golpes[i][1], 7, 0.7, 20 + i)
			_destello("DestH", float(golpes[i][0]), 0.34, (golpes[i][1] as Vector3) + Y * float(golpes[i][2]) * 0.5, 0.9 * float(golpes[i][2]))
		_copos(sale, sale + 1.8, 26, 1, 0.08, func(_i: int, v: float, q: Dado) -> Vector3:
			return dir_(TAU * q.randf()) * R * q.randf_range(0.3, 0.95) + Y * (0.1 + 1.7 * v))

	func _fragmentos_de_hielo() -> void:
		var largo := float(mec.get("alcance", 4.0))
		var T := largo / 18.0
		var medio := deg_to_rad(float(mec.get("angulo", 70.0)) * 0.46)
		for i in 9:
			var g := lerpf(-medio, medio, i / 8.0)
			var d := Vector3(sin(g), 0, cos(g))
			var de := Vector3(0, 0.95, 0.35) + d * 0.35
			var t0 := sale + 0.010 * i
			var u := (t - t0) / T
			var x := de + d * largo * u
			if u >= 0.0 and u < 1.0:
				_p("Esquirla", x + Y * (-0.35 * u), lleva(Z, d - Y * 0.09) * rz(12.0 * t + i), 1.15 * suave(u * 8.0) * (1.0 - suave((u - 0.85) / 0.15)))
				if i == 4:
					_alumbra(x, "H", 1.4)
			var w := t - t0 - T
			var e := suave(w / 0.08) * (1.0 - suave((w - 0.55) / 0.3))
			if w > 0.0 and e > 0.01:                          # donde se clavan
				var p := plano(de + d * largo)
				p.y = _piso(p)
				_p("Escarcha0", p, ry(i), 0.75 * e)
				_p("Cristal%d" % (i % 3), p, ry(i) * rx(0.3), 0.50 * e)
			for j in _n(3):
				w = u - 0.10 * (j + 1)
				if w > 0.0 and w < 1.0 and u < 1.2:
					_p("Copo0", de + d * largo * w + Vector3(0.05 * sin(9.0 * j + i), 0.06 * cos(5.0 * j), 0), ry(8.0 * t), 0.055)
		for i in golpes.size():
			var x: Vector3 = golpes[i][1]
			var tp := sale + 0.02 + plano(x).length() / 18.0
			_destello("DestH", tp, 0.30, x + Y * float(golpes[i][2]) * 0.6, 0.85)
			_astillas(tp, x + Y * 0.2, 7, 0.7, i)

	## El suelo se hiela alrededor del otro y los cristales se juntan encima. El bloque que lo encierra lo pone estados.gd, que sabe cuánto dura.
	func _prision_de_hielo() -> void:
		var p := Vector3.ZERO if mec.get("estasis", false) else c
		if not mec.get("estasis", false) and victima != null and is_instance_valid(victima):
			p = to_local(victima.global_position)
		var r := 0.55 * alto + 0.45
		if mec.get("sello_glacial", false):
			var w0 := t - sale
			if w0 < 0.65:
				var k0 := suave(w0 / 0.1) * (1.0 - suave((w0 - 0.3) / 0.35))
				_p("PisoH", p + Y * 0.012, ry(-2.0 * t), r * 1.4 * k0)
				_p("OndaH", p + Y * 0.02, I, r * (0.4 + 2.0 * rapido(w0 / 0.65)))
				_destello("DestH", sale, 0.42, p + Y * alto * 0.6, alto * 0.9, 0.12)
				_astillas(sale, p, 12, alto, 60)
			return
		var D := 3.0 if mec.get("estasis", false) else 2.1
		var k := 1.0 - suave((t - sale - D) / 0.4)
		var w := t - sale
		_p("PisoH", p + Y * 0.012, ry(-1.4 * t), r * 1.55 * k * suave(w / 0.12))
		_alumbra(p + Y * alto * 0.6, "H", 1.0 * k + 3.0 * exp(-7.0 * w))
		for i in 7:
			var g := TAU * i / 7.0
			_p("Escarcha0", p + dir_(g) * r * 0.8, ry(i), 1.1 * suave((w - 0.02 * i) / 0.12) * k)
		for i in 12:
			var g := TAU * i / 12.0
			var z := suave((w - 0.004 * i) / 0.14)
			_q("Cristal%d" % (i % 3), p + dir_(g) * r * lerpf(1.25, 0.92, z) - Y * 0.02, ry(-g) * rz(-lerpf(0.55, -0.42, z)),
					Vector3(1.25, 1, 1.25) * lerpf(0.42, 1.10, z) * alto * (1.0 if i % 2 == 1 else 0.78) * suave(w / 0.08) * k)
		_una("cierra", func() -> void: _suena("hab_hielo", p, 1.0, 0.8))
		_destello("DestH", sale + 0.06, 0.36, p + Y * alto * 0.6, alto * 1.3, 0.12)
		w = (t - sale) / 0.5
		if w < 1.0:
			_p("OndaH", p + Y * 0.02, I, r + 1.2 * rapido(w))
		_astillas(sale + D, p, 11, alto, 60)
		_copos(sale, sale + D, 16, 2, 0.07, func(_i: int, v: float, q: Dado) -> Vector3:
			var g := TAU * (q.randf() + v * 0.5)
			return p + dir_(g) * r * 1.3 + Y * (0.1 + alto * 1.2 * v))

	func _ventisca() -> void:
		var D := float(mec.get("duracion", 4.5))
		var w := t - sale
		var k := suave(w / 0.45) * (1.0 - suave((w - D + 0.2) / 0.6))
		_p("PisoH", c + Y * 0.012, ry(-0.8 * t), R * suave(w / 0.2) * (1.0 - suave((w - D + 0.2) / 0.6)))
		if k <= 0.01:
			return
		for j in (4 if calidad < 3 else 2):
			_q("Vientos", c + Y * 0.05, ry(-(5.5 - 0.9 * j) * t + j * 1.6), Vector3(R * (0.98 - 0.20 * j), 3.6 - 0.3 * j, R * (0.98 - 0.20 * j)) * k)
		for j in (3 if calidad < 2 else 1):
			_q("Nieblas", c, ry(-(1.8 + 0.6 * j) * t + 2.0 * j), Vector3(R * (1.0 - 0.22 * j), 2.0 + 0.6 * j, R * (1.0 - 0.22 * j)) * k)
		for i in _n(22):
			var q := _az(9, i)
			var r := R * q.randf_range(0.30, 0.95)
			var y := 0.25 + 2.7 * fposmod(q.randf() + w * 0.16, 1.0)
			var g := TAU * q.randf() - w * (7.5 - 3.6 * r / R)
			_p("Esquirla" if i % 3 == 0 else "Trozo%d" % (i % 2), c + dir_(g) * r + Y * y, ry(-g) * rx(0.5 + 4.0 * w), q.randf_range(0.7, 1.15) * k)
		_copos(sale, sale + D - 0.1, 44, 4, 0.085, func(_i: int, v: float, q: Dado) -> Vector3:
			var g := TAU * q.randf() - 6.0 * v
			return c + dir_(g) * R * q.randf_range(0.25, 1.0) + Y * (3.0 * q.randf() + 0.4 * sin(6.0 * v)))
		for i in 11:
			var g := TAU * i / 11.0 + 0.3
			var x := c + dir_(g) * R * _az(10, i).randf_range(0.35, 0.92)
			x.y = _piso(x)
			_p("Escarcha0", x, ry(i), 1.6 * k)
		_alumbra(c + Y * 1.4, "H", 2.0 * k)
		var g_ := int(w / float(mec.get("cada", 0.5)))
		var total := int(mec.get("golpes", 12))
		if g_ < total and g_ % 3 == 0:
			_una("viento%d" % g_, func() -> void: _suena("hab_viento", c, 0.0, randf_range(0.8, 0.95)))
		if g_ < total and g_ % 4 == 1:
			_una("hielo%d" % g_, func() -> void: _suena("hab_hielo", c, -3.0, randf_range(0.9, 1.1)))
		for i in range(maxi(0, golpes.size() - 6), golpes.size()):
			_astillas(float(golpes[i][0]), golpes[i][1], 5, 0.6, i)

	func _chispa() -> void:
		var de := a
		if puntos.is_empty() and victima == null:              # a nadie: chisporrotea hacia adelante
			if t < sale + 0.24:
				_rayo(_mano(), Vector3(0, 1.1, 4.0), 0, "Rayo", 6, 1.1)
				_rayo(_mano(), Vector3(0, 1.1, 4.0), 10, "RayoA", 3, 0.8)
				_alumbra(Vector3(0, 1.1, 2.0), "R", 2.0)
		for i in puntos.size():
			var p: Vector3 = puntos[i][1]
			var w := t - float(puntos[i][0])
			if w < 0.24:
				_rayo(_mano() if i == 0 else de, p, i, "Rayo", 6, 0.9 + (0.4 if w < 0.07 else 0.0))
				_rayo(_mano() if i == 0 else de, p, 10 + i, "RayoA", 3, 0.8)
				_alumbra(p, "R", 2.8 * (1.0 - w / 0.24))
			_destello("DestR", float(puntos[i][0]), 0.30, p, 0.85, 0.12)
			for j in 4:                                       # y le quedan saltando chispas encima
				if w < 0.6 and int(w * 18.0 + j) % 3 == 0:
					_rayo(p + Vector3(0.2 * cos(j * 2.0), -0.2, 0.2 * sin(j * 2.0)), p + Vector3(0.45 * cos(j * 2.0 + w * 9.0), 0.25 * sin(j * 3.0), 0.45 * sin(j * 2.0 + w * 9.0)), 30 + i * 4 + j, "RayoA", 3, 0.7)
			de = p
		_destello("DestR", sale - 0.01, 0.18, a, 0.42, 0.2, 0.6)

	## Se deshace en cubitos violetas que corren por el suelo y lo arman de nuevo más allá.
	func _teletransporte() -> void:
		const T0 := 0.02
		const T1 := 0.42
		const H := 1.95
		var d := c.z
		var y1 := _piso(c)
		if t > T1 - 0.03:
			_una("llega", func() -> void: _esconder(false))
		for i in _n(56):
			var q := _az(11, i)
			var g := q.randf_range(0.0, TAU)
			var r := q.randf_range(0.08, 0.42)
			var y := H * (i + 0.5) / 56.0
			var p0 := dir_(g) * r + Y * y
			var p1 := dir_(g + 2.0) * r + Vector3(0, y + y1, d)
			var u := (t - T0 + 0.02 - 0.06 * q.randf()) / (T1 - T0 + 0.06)
			if u > 0.0 and u < 1.0:
				var m := p0.lerp(p1, suave(u)) + Vector3(cos(g * 3.0) * 0.35, (0.35 - y) * 0.75, sin(g * 2.0) * 0.2) * sin(PI * u)
				_p("Cubito%d" % (i % 3), m, rx(9.0 * t + i) * ry(7.0 * t), q.randf_range(0.9, 1.8) * nace(u, 0.12, 0.15))
			var w := (t - T1) / 0.55
			if w > 0.0 and w < 1.0 and i % 2 == 1:
				_p("Cubito%d" % (i % 3), p1 + Vector3(cos(g + 2.0) * 0.9, 0.5 + 0.3 * sin(i), sin(g + 2.0) * 0.9) * rapido(w) * 0.8, rx(9.0 * t) * ry(i), q.randf_range(0.6, 1.2) * (1.0 - w))
		for k in 2:
			var z := Vector3(0, y1, d) if k == 1 else O
			var w := (t - (T1 if k == 1 else T0) + 0.03) / 0.34
			if w > 0.0 and w < 1.0:
				_q("HazR", z, I, Vector3(0.62, 2.6, 0.62) * nace(w, 0.2, 0.6))
				_p("DestR", z + Y * 0.95, ry(w), 1.25 * nace(w, 0.15, 0.7))
				_rayo(z + Y * 2.4, z + Y * 0.1, 51 + k, "Rayo", 5, 0.8 * (1.0 - w))
				_alumbra(z + Y, "R", 2.6 * (1.0 - w))

	func _descarga() -> void:
		var n := int(mec.get("golpes", 5))
		var cada := float(mec.get("cada", 0.12))
		var w := t - sale - vuela
		if w < 0.0:
			var x := a.lerp(b, clampf((t - sale) / vuela, 0.0, 1.0))
			_bola_de_rayo(x, 1.05, 0.75)
			for j in 7:
				_p("Brasa1", x - (b - a).normalized() * 0.16 * (j + 1) + Vector3(0.06 * sin(9.0 * j + 20.0 * t), 0.06 * cos(7.0 * j + 17.0 * t), 0), I, 0.9 * (1.0 - j / 8.0))
			return
		if w < n * cada + 0.02:                               # se le queda pegada y lo va echando atrás, un golpe por latido
			var x := _pecho(victima) if victima != null and is_instance_valid(victima) else b
			b = x
			_bola_de_rayo(x, 1.05 * (1.0 + 0.35 * exp(-14.0 * fmod(w, cada))), 1.05)
		for i in n:
			var tp := sale + vuela + cada * i
			if t >= tp:
				if i % 2 == 0:
					_una("golpe%d" % i, func() -> void: _suena("hab_electricidad", b, -1.0, randf_range(1.0, 1.3)))
				_destello("DestR", tp, 0.20, b, 0.80, 0.12)

	func _bola_de_rayo(x: Vector3, e: float, largo: float) -> void:
		_p("BolaR", x, rz(11.0 * t) * rx(8.0 * t), e)
		for j in 4:
			if int(t * 26.0 + j * 1.3) % 2 == 1:
				var h := Vector3(cos(j * 1.9 + 6.0 * t), -0.35 + 0.8 * sin(j * 2.3 + 4.0 * t), sin(j * 1.9 + 6.0 * t)).normalized()
				_rayo(x, x + h * largo, j, "RayoA" if j % 2 == 1 else "Rayo", 3 if j % 2 == 1 else 6, 0.75)
		_alumbra(x, "A", 2.4)

	func _campo_estatico() -> void:
		var n := int(mec.get("golpes", 4))
		var cada := float(mec.get("cada", 0.9))
		var primero := sale + vuela
		var k := suave((t - sale) / 0.40) * (1.0 - suave((t - primero - cada * (n - 1) - 0.55) / 0.45))
		if k > 0.01:
			_nubes(c, R, k, 7 if calidad < 3 else 4)
			_p("PisoR", c + Y * 0.012, ry(0.7 * t), R * k)
		var w := (t - sale) / 0.4
		if w < 1.0:
			_p("RayoPiso0", plano(a) + Y * 0.02, ry(int(t * 20.0)), 1.2)
			_p("OndaR", plano(a) + Y * 0.02, I, 0.2 + 1.6 * rapido(w))
		for j in n:
			var tp := primero + cada * j
			if t < tp or t > tp + 0.65:
				continue
			_una("ola%d" % j, func() -> void:
				_suena("hab_electricidad", c, 3.0, randf_range(0.6, 0.75))
				_suena("impacto_magia", c, 1.0, randf_range(0.7, 0.85))
				_sacudir(0.08))
			var les: Array = golpes.filter(func(g: Array) -> bool: return absf(float(g[0]) - tp) < 0.3)
			for i in _n(9):
				var q := _az(12, j, i)
				var g := q.randf_range(0.0, TAU)
				var x := c + dir_(g) * R * sqrt(q.randf()) * 0.95
				var s := tp + 0.05 * (i % 5) + q.randf_range(0.0, 0.03)
				if i < les.size():                            # los primeros, a los que de verdad les pega
					x = les[i][1]
					s = float(les[i][0])
				x.y = _piso(x)
				w = t - s
				if w >= 0.0 and w < 0.20:
					_rayo(x + Vector3(0.5 * sin(i), 5.0, 0.5 * cos(i)), x, j * 9 + i, "Rayo", 6, 1.0 + (0.6 if w < 0.05 else 0.0))
					_p("RayoPiso%d" % (i % 2), x + Y * 0.02, ry(int(t * 18.0) + i), 0.85)
					if i < 3:
						_alumbra(x + Y * 0.5, "R", 3.6 * (1.0 - w / 0.2))
				_destello("DestR", s, 0.34, x + Y * 0.10, 0.75, 0.12)
			w = (t - tp) / 0.6
			if w < 1.0:
				_p("OndaR", c + Y * 0.02, ry(j), R * rapido(w))

	## Cada rayo le cae a uno distinto (lanzador.gd elige a quién): la nube está siempre encima del que lo va a recibir o lo acaba de recibir.
	func _tormenta_electrica() -> void:
		var n := int(mec.get("golpes", 8))
		var cada := float(mec.get("cada", 0.25))
		var ultimo := sale + cada * (n - 1)
		var k := suave((t - sale + 0.12) / 0.20) * (1.0 - suave((t - ultimo - 0.30) / 0.35))
		_una("quiénes", func() -> void:
			if lanz != null and lanz.has_method("en_circulo"):
				puntos = lanz.en_circulo(quien.global_position, R, quien).slice(0, 5 if calidad < 2 else 3))
		var hay := false
		for i in puntos.size():
			var o = puntos[i]
			if is_instance_valid(o) and k > 0.01:
				hay = true
				_nubes(to_local(o.global_position), 0.95 + 0.25 * _alto_de(o), k, 3, _alto_de(o) + 2.0, 10 * i)
		if not hay and k > 0.01:
			_nubes(O, 2.6, k, 5, 5.0)
		for i in n:
			var tp := sale + cada * i
			var w := t - tp
			if w < 0.0 or w > 0.4:
				continue
			var x := O
			var h := 1.9
			var suyo: Array = golpes.filter(func(g: Array) -> bool: return absf(float(g[0]) - tp) < cada * 0.45)
			if not suyo.is_empty():
				x = to_local(suyo[0][3].global_position) if is_instance_valid(suyo[0][3]) else suyo[0][1]
				h = suyo[0][2]
			elif hay and w < 0.05:
				continue                                       # espera a saber a quién le tocó
			else:
				var q := _az(13, i)
				x = dir_(q.randf_range(0.0, TAU)) * R * 0.75 * sqrt(q.randf())
				x.y = _piso(x)
				h = 0.6
			_una("rayo%d" % i, func() -> void: _suena("hab_electricidad", x, 0.0, randf_range(0.75, 1.1)))
			if w < 0.20:
				_rayo(x + Vector3(0.15 * sin(i), h + 1.95, 0), x + Y * h * 0.45, i, "Rayo", 6, 1.3 + (0.6 if w < 0.05 else 0.0))
				_rayo(x + Vector3(-0.15, h + 1.95, 0.1), x, 20 + i)
				_p("RayoPiso%d" % (i % 2), x + Y * 0.02, ry(int(t * 18.0) + i), 0.95)
				_alumbra(x + Y * 0.6, "R", 3.8 * (1.0 - w / 0.2))
			_destello("DestR", tp, 0.34, x + Y * h * 0.45, 0.95, 0.12)

	## El ataque básico. Fuego: un cubo encendido con su cola (el de ella, rosado). Hielo: una esquirla. Rayo: casi instantáneo.
	func _tiro() -> void:
		var u := t / vuela
		var fuego := not elemento in ["agua", "electrico"]
		var de := "DestH" if elemento == "agua" else ("DestR" if elemento == "electrico" else ("DestE" if ella else "DestF"))
		var luz := "H" if elemento == "agua" else ("R" if elemento == "electrico" else ("E" if ella else "F"))
		var d := (b - a).normalized()
		if u < 1.0 and elemento != "electrico":
			var x := a.lerp(b, u)
			if fuego:
				_p("TiroE" if ella else "TiroF", x, lleva(Z, d) * rz(9.0 * t), 0.6 + 0.4 * minf(1.0, u * 5.0))
			else:
				_p("Esquirla", x, lleva(Z, d) * rz(14.0 * t), 1.0)
				for i in 4:
					var w := u - 0.07 * (i + 1)
					if w > 0.0:
						_p("Copo0", a.lerp(b, w) + Vector3(0.07 * sin(5.0 * i), 0.07 * cos(4.0 * i), 0), ry(9.0 * t + i), 0.06)
			_alumbra(x, luz, 0.7)
		if del_arma != "":
			for i in 5:
				var w := (0.16 + 0.17 * i) if elemento == "electrico" else u - 0.10 * (i + 1)
				if w > 0.0 and w < 1.0 and t < vuela + 0.25:
					_p(del_arma, a.lerp(b, w) + Vector3(0.10 * sin(4.0 * i + 9.0 * t), 0.10 * cos(3.0 * i + 7.0 * t), 0), rz(6.0 * t + i), 0.17 * (1.0 - 0.16 * i) * (1.0 - clampf((t - vuela) / 0.25, 0.0, 1.0)))
		if elemento == "electrico" and t < 0.20:
			_rayo(a, b, 1, "Rayo", 6, 0.8)
			_rayo(a, b, 11, "RayoA", 3, 0.7)
			_alumbra(b, luz, 1.6 * (1.0 - t / 0.2))
		_destello(de, 0.0, 0.16, a, 0.46, 0.2, 0.6)
		if u >= 1.0:
			_una("llega", func() -> void:
				if al_llegar.is_valid():
					al_llegar.call())
			_destello(de, vuela, 0.26, b, 0.80)
			var w := t - vuela
			for i in _n(6):
				var q := _az(14, i)
				var g := q.randf_range(0.0, TAU)
				if w < 0.45:
					_p(("Brasa%d" % (i % 3)) if elemento != "agua" else "Trozo1", b + dir_(g) * 1.5 * w + Y * (q.randf_range(0.4, 2.2) * w - 4.9 * w * w), rx(8.0 * w), (1.3 if elemento != "agua" else 0.5) * (1.0 - w / 0.45))
