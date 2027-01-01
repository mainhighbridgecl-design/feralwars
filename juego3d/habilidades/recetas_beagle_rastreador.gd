extends RefCounted
## Las quince habilidades del Beagle rastreador, él y ella (juego3d/jugador/personaje_vivo.gd), y el ataque básico de las tres formas de su arma. Conservan los tamaños, los alcances y los tiempos de
## juego/datos/habilidades.json; cambia el dibujo: él es un roble (fuego de hoguera, hojas y bellotas) y ella un rosal (pétalos, espinas y el turquesa de su cinta); las brújulas son de los dos.
##
## Cómo se mueve cada una está en tiros_beagle.gd, que lo escribe herramientas/beagle_a_godot.py (lo mismo que se ve en la película). Aquí está quién las lanza, a quién le tocan, de qué cañón salen y
## con qué se dibujan. Las piezas están en arte3d/vivos/perro_beagle[_hembra]/efectos.glb (las hace herramientas/beagle_disparos.py). Lo que es igual en toda la magia es de recetas_esfinge.gd.
##
##   cargar()  el gesto empezó (lanzador.gd, mostrar_carga): el láser y las brújulas del Tiro a la cabeza
##   dibujar() salió
##   tiro()    el ataque básico: escopeta, pistolas o rifle

const Esfinge := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const Tiros := preload("res://juego3d/habilidades/tiros_beagle.gd")
const PIEZAS := ["res://arte3d/vivos/perro_beagle/efectos.glb", "res://arte3d/vivos/perro_beagle_hembra/efectos.glb"]      # las de él y las de ella
## Cuánto dura entera cada una, contando desde que empieza el gesto. Todas salen a los 0,20; el Tiro a la cabeza, después de apuntar.
const SALE := 0.20
const DURA := {
	"virote_certero": 2.3, "rafaga": 2.5, "disparo_doble": 2.4, "virote_perforante": 1.9, "disparo_de_caceria": 3.5,
	"cepo": 2.8, "red": 3.0, "boleadora": 2.5, "trampa_de_humo": 2.8, "campo_minado": 3.7,
	"marcar_presa": 1.8, "aullido_de_caceria": 1.8, "mordisco": 1.6, "persecucion_salvaje": 2.6, "jauria": 3.5,
}
const APUNTA := 1.0                                                  # lo que tarda en cargarse la Jauría, tal como está animada
const FORMAS := ["ballesta", "pistolas", "rifle"]                    # como las llama AtaqueBasico.ARMA: la escopeta es la «ballesta» de siempre
const LUCES := {"F": Color(1.0, 0.62, 0.24), "B": Color(0.62, 1.0, 0.36), "E": Color(0.42, 0.78, 1.0), "R": Color(1.0, 0.22, 0.20)}
const LUCES_ELLA := {"F": Color(1.0, 0.42, 0.42), "B": Color(0.36, 1.0, 0.88)}


## ¿Es él, con su modelo?
static func es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).begins_with("perro_beagle") and quien.vivo.clase == ""


## ¿Es una de las suyas, y la lanza él?
static func tiene(id: String, quien) -> bool:
	return id.begins_with("beagle__") and DURA.has(id.get_slice("__", 1)) and es_el(quien)


## Mientras apunta: solo la Jauría se carga. lanz: el lanzador, que sabe a quién tiene adelante.
static func cargar(quien: Node3D, id: String, segundos: float, lanz: Node = null, mec := {}) -> Node3D:
	cortar(quien)
	var n := id.get_slice("__", 1)
	if n != "jauria" or not quien.is_inside_tree():
		return null
	var m := _tiro_de(quien, n, quien.get_tree().current_scene if quien.get_tree().current_scene != null else quien.get_parent())
	m.sale = SALE + APUNTA
	m.cargando = true
	m.ritmo = APUNTA / maxf(0.1, segundos)
	m.vence = segundos + 0.9
	m.mec = mec
	m.lanz = lanz
	var lejos := float(mec.get("alcance", 18.0))
	m.c = Vector3(0, 0, minf(lejos, 12.0))
	if lanz != null and lanz.has_method("_mas_cercano"):
		m.victima = lanz._mas_cercano(quien.global_position, lejos + 0.5, [], quien, Esfinge.Piezas.frente(quien))
		m.alto = m._alto_de(m.victima)
	quien.set_meta("magia_cargando", m)
	return m


static func cortar(quien: Node3D) -> void:
	Esfinge.cortar(quien)


static func dibujar(id: String, ctx: Dictionary) -> void:
	var n := id.get_slice("__", 1)
	var q: Node3D = ctx["quien"]
	cortar(q)
	var m := _tiro_de(q, n, ctx["escena"])
	m.sale = SALE + (APUNTA if n == "jauria" else 0.0)
	m.t = m.sale
	m.fin = float(DURA[n])
	m.empezar(ctx)


## El ataque básico, con la forma que tenga el arma. segundos: lo que tarda en llegar, el mismo de siempre. Con las pistolas, desde la que está más cerca de donde dice el juego que sale.
static func tiro(padre: Node, quien: Node3D, arma: String, desde: Vector3, hasta: Vector3, segundos: float, al_llegar: Callable) -> float:
	var v = quien.vivo
	if not v.con_arma or not arma in FORMAS:
		return -1.0
	var m := _tiro_de(quien, "basico", padre)
	m.forma = FORMAS.find(arma)
	m.izq = arma == "pistolas" and (v.boca("D") as Vector3).distance_to(desde) < (v.boca("I") as Vector3).distance_to(desde)
	m.k0 = int(quien.get_instance_id() + Engine.get_process_frames()) % 97
	m.al_llegar = al_llegar
	m.a = m._boca(0, 0.0, m.izq)
	m.b = m.to_local(hasta)
	m.vuela = maxf(0.05, segundos)
	m.fin = m.vuela + 1.1
	return m.vuela


## Pide las piezas antes de que hagan falta.
static func adelanta(ella := false) -> void:
	var de: String = PIEZAS[int(ella)]
	if not Cartuchera.mallas.has(int(ella)) and ResourceLoader.exists(de) and ResourceLoader.load_threaded_get_status(de) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(de)


static func _tiro_de(quien: Node3D, que: String, padre: Node) -> Tiro:
	var m := Tiro.new()
	m.quien = quien
	m.que = que
	m.ella = es_el(quien) and str(quien.vivo.raza).ends_with("_hembra")
	var ca = quien.get("_calidad_visual")
	m.calidad = clampi(int(ca), 0, 3) if ca != null else (int(quien.vivo._calidad) if quien.get("vivo") != null and is_instance_valid(quien.vivo) else 1)
	padre.add_child(m)
	m.mirar(Esfinge.Piezas.frente(quien))
	return m


## Las piezas del .glb con los materiales del juego, una vez para todos: las de él (0) y las de ella (1).
class Cartuchera extends RefCounted:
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
					me.surface_set_material(s, _material(mt.resource_name if mt != null else "Fue", ella))
				suyas[String(mi.name)] = me
			e.free()
			for h in ["HazF", "HazB", "HazE"]:                # los haces: un cilindro sin tapas, de 0 a 1 de alto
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
		var nombre := cual + ("_ella" if ella and Tiros.DE_ELLA.has(cual) else "")
		if not _mats.has(nombre):
			var d: Array = Tiros.DE_ELLA[cual] if ella and Tiros.DE_ELLA.has(cual) else Tiros.MATERIAL.get(cual, Tiros.MATERIAL["Fue"])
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


## Una habilidad en marcha. Su lugar es el del Beagle al empezar, con +Z hacia donde la lanza, y todo está en esas medidas (bloques).
class Tiro extends Tiros:
	var izq := false                         # el ataque básico sale de la otra pistola
	var _bocas := {}                         # de dónde salió cada tiro: se mira una vez, cuando sale

	func empezar(ctx: Dictionary) -> void:
		mec = ctx["mec"]
		lanz = ctx["lanzador"]
		mirar(ctx["dir"])
		R = float(mec.get("radio", 1.0))
		D = float(mec.get("duracion", 6.0))
		var o = ctx.get("principal")
		victima = o if o != null and is_instance_valid(o) else null
		alto = _alto_de(victima)
		c = to_local(ctx["punto"])
		c.y = _piso(c)
		b = _pecho(victima) if victima != null else Vector3(c.x, _piso(c) + 1.0, c.z)
		a = _boca(0, sale, false)
		vuela = maxf(0.06, float(ctx.get("t_impacto", 0.3)))
		var yo: WeakRef = weakref(self)      # lo llama el lanzador cuando de verdad golpea
		ctx["al_golpe"] = func(x: Node3D) -> void:
			var m = yo.get_ref()
			if m != null and is_instance_valid(x):
				m.golpes.append([m.t, m.to_local(x.global_position), m._alto_de(x), x])
		_process(0.0)

	func _basico() -> void:
		super()
		if t >= vuela and not _hecho.has("llego"):
			_hecho["llego"] = true
			if al_llegar.is_valid():
				al_llegar.call()

	func _exit_tree() -> void:
		pass

	# ---------------------------------------------------------------- ayudas

	## La boca del cañón del que salió el tiro i. Los que todavía no salen siguen al arma.
	func _boca(i: int, t0: float, de_la_otra: bool) -> Vector3:
		var k := i * 2 + int(de_la_otra)
		if _bocas.has(k):
			return _bocas[k]
		var v = _vivo()
		var p := Vector3(-0.15, 1.2, 1.2)
		if v != null and v.con_arma:
			p = to_local(v.boca("D" if de_la_otra else "I"))
		if t >= t0:
			_bocas[k] = p
		return p

	func _mira() -> Vector3:
		var v = _vivo()
		return to_local(v.de_la_mira()) if v != null and v.con_arma else Vector3(-0.15, 1.35, 0.8)

	func _lista(n: String) -> Array:
		if not _este.has(n):
			_este[n] = []
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Cartuchera.malla(n, ella)
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.lod_bias = 128.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.custom_aabb = AABB(Vector3(-16, -4, -8), Vector3(32, 18, 34))
			add_child(mi)
			_mm[n] = mi
		return _este[n]

	func _alumbra(p: Vector3, que_luz: String, e: float) -> void:
		if e > float(_brilla[0]):
			_brilla = [e, p, LUCES_ELLA[que_luz] if ella and LUCES_ELLA.has(que_luz) else LUCES.get(que_luz, Color.WHITE)]

	func _yo() -> Vector3:
		return to_local(quien.global_position) if is_instance_valid(quien) else O

	## Dónde está ahora el que lo recibe.
	func _el() -> Vector3:
		if victima != null and is_instance_valid(victima):
			c = to_local(victima.global_position)
		return c

	func _cam(p: Vector3) -> float:
		var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
		if cam == null:
			return 0.0
		var d := to_local(cam.global_position) - p if cam.projection == Camera3D.PROJECTION_PERSPECTIVE else global_basis.inverse() * cam.global_basis.z
		return atan2(d.x, d.z)
