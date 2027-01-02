extends RefCounted
## Los quince maleficios del Labrador brujo, él y ella (juego3d/jugador/personaje_vivo.gd), y el tiro de su báculo. Conservan los tamaños, los alcances y los tiempos de
## juego/datos/habilidades.json; cambia el dibujo: sombras moradas con fuego verde en él; magenta, menta y polillas en ella; y los espíritus, perros y lobos celestes.
##
## Cómo se mueve cada uno está en conjuros_labrador.gd, que lo escribe herramientas/labrador_a_godot.py (lo mismo que se ve en la película). Aquí está quién los lanza, a quién le tocan y con
## qué se dibujan. Las piezas están en arte3d/vivos/perro_labrador[_hembra]/efectos.glb (las hace herramientas/labrador_maleficios.py). Lo que es igual en todos los magos es de recetas_esfinge.gd.
## En lo que dura en el suelo arde un fuego por segundo, y se van apagando de a uno: así se sabe cuánto queda.
##
##   cargar()  el gesto empezó (lanzador.gd, mostrar_carga): lo que junta en la zarpa, en la luna del báculo o en el suelo
##   dibujar() salió
##   tiro()    el ataque básico: un orbe de sombra con dos medialunas

const Esfinge := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const Conjuros := preload("res://juego3d/habilidades/conjuros_labrador.gd")
const PIEZAS := ["res://arte3d/vivos/perro_labrador/efectos.glb", "res://arte3d/vivos/perro_labrador_hembra/efectos.glb"]      # las de él y las de ella
## En qué segundo de su gesto sale cada uno, y cuánto dura entero (los que dicen «duracion» en habilidades.json duran lo que dice ahí).
const SALE := {
	"orbe_sombrio": [0.60, 2.9], "garras_del_abismo": [0.60, 3.6], "rayo_oscuro": [0.60, 2.3], "vacio": [1.00, 6.6], "eclipse": [1.50, 9.0],
	"maldicion_de_pulgas": [0.20, 7.4], "mirada_de_piedra": [1.00, 4.6], "mal_de_ojo": [0.60, 6.6], "plaga": [1.00, 7.4], "maldicion_ancestral": [1.50, 6.6],
	"hueso_fantasma": [0.20, 2.9], "sello_de_piedra": [0.20, 3.4], "espiritu_guardian": [0.20, 7.4], "aullido_fantasma": [0.20, 2.7], "manada_espectral": [1.50, 12.4],
}
const SE_CARGAN := ["orbe_sombrio", "garras_del_abismo", "rayo_oscuro", "vacio", "eclipse", "mirada_de_piedra", "mal_de_ojo", "plaga", "maldicion_ancestral", "manada_espectral"]
const LO_SIGUEN := ["espiritu_guardian"]                             # la burbuja va con él
const LUCES := {"S": Color(0.62, 0.30, 1.0), "A": Color(0.36, 1.0, 0.45), "E": Color(0.40, 0.76, 1.0), "P": Color(0.80, 0.82, 0.92)}
const LUCES_ELLA := {"S": Color(1.0, 0.34, 0.70), "A": Color(0.40, 1.0, 0.74)}


## ¿Es él, con su modelo?
static func es_el(quien) -> bool:
	return is_instance_valid(quien) and quien.get("vivo") != null and is_instance_valid(quien.vivo) and str(quien.vivo.raza).begins_with("perro_labrador") and quien.vivo.clase == ""


## ¿Es un maleficio, y lo lanza él?
static func tiene(id: String, quien) -> bool:
	return id.begins_with("labrador__") and SALE.has(id.trim_prefix("labrador__")) and es_el(quien)


static func cargar(quien: Node3D, id: String, segundos: float, original := false) -> Node3D:
	cortar(quien)
	var n := id.get_slice("__", 1)
	if not n in SE_CARGAN or not quien.is_inside_tree():
		return null
	var m := _maleficio(quien, n, quien.get_tree().current_scene if quien.get_tree().current_scene != null else quien.get_parent(), original)
	m.sale = float(SALE[n][0])
	m.cargando = true
	m.ritmo = (m.sale - 0.2) / maxf(0.1, segundos)
	m.vence = segundos + 0.9
	quien.set_meta("magia_cargando", m)
	return m


static func cortar(quien: Node3D) -> void:
	Esfinge.cortar(quien)


static func dibujar(id: String, ctx: Dictionary, original := false) -> void:
	var n := id.get_slice("__", 1)
	var q: Node3D = ctx["quien"]
	cortar(q)
	var m := _maleficio(q, n, ctx["escena"], original)
	m.sale = float(SALE[n][0])
	m.t = m.sale
	m.fin = float(SALE[n][1])
	m.empezar(ctx)


## El tiro del báculo, con el elemento del último maleficio: un orbe de sombra, o una piedra. Devuelve cuánto tarda, igual que AtaqueBasico.disparar.
static func tiro(padre: Node, quien: Node3D, hasta: Vector3, al_llegar: Callable, elemento: String, segundos: float, desde := Vector3.INF) -> float:
	var m := _maleficio(quien, "tiro", padre, true)
	m.elemento = elemento                                 # después de un maleficio de piedra (naturaleza), tira una piedra
	m.al_llegar = al_llegar
	var v = m._vivo()
	m.a = m._luna() if desde == Vector3.INF or (v != null and v.get("_esq") != null) else m.to_local(desde)
	m.b = m.to_local(hasta)
	m.vuela = maxf(0.05, segundos)
	m.fin = m.vuela + 0.9
	return m.vuela


## Pide las piezas antes de que hagan falta.
static func adelanta(ella := false) -> void:
	var de: String = PIEZAS[int(ella)]
	if not Sombras.mallas.has(int(ella)) and ResourceLoader.exists(de) and ResourceLoader.load_threaded_get_status(de) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(de)


static func _maleficio(quien: Node3D, que: String, padre: Node, original := false) -> Maleficio:
	var m := Maleficio.new()
	m.quien = quien
	m.que = que
	m.ella = not original and es_el(quien) and str(quien.vivo.raza).ends_with("_hembra")
	var c = quien.get("_calidad_visual")
	m.calidad = clampi(int(c), 0, 3) if c != null else (int(quien.vivo._calidad) if quien.get("vivo") != null and is_instance_valid(quien.vivo) else 1)
	padre.add_child(m)
	m.mirar(Esfinge.Piezas.frente(quien))
	return m


## Las piezas del .glb con los materiales del juego, una vez para todos: las de él (0) y las de ella (1).
class Sombras extends RefCounted:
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
					me.surface_set_material(s, _material(mt.resource_name if mt != null else "Somb", ella))
				suyas[String(mi.name)] = me
			e.free()
			for h in ["HazS", "HazA", "HazE", "HazP"]:        # los haces: un cilindro sin tapas, de 0 a 1 de alto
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
		var nombre := cual + ("_ella" if ella and Conjuros.DE_ELLA.has(cual) else "")
		if not _mats.has(nombre):
			var d: Array = Conjuros.DE_ELLA[cual] if ella and Conjuros.DE_ELLA.has(cual) else Conjuros.MATERIAL.get(cual, Conjuros.MATERIAL["Somb"])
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


## Un maleficio en marcha. Su lugar es el del brujo al empezar, con +Z hacia donde lo lanza, y todo está en esas medidas (bloques).
class Maleficio extends Conjuros:
	const PORTAL := Vector3(0, 0, -1.5)      # de dónde sale la manada
	var _manada: Array = []                  # los nodos que mueve lanzador.gd: [nodo, dónde se dibujó, cuánto corre, cuánto lleva andado, cuándo mordió, hacia dónde mira]

	# El Labrador usa cargar(), los demás cantar(). El avance visual depende del
	# aviso del lanzador, incluso si el personaje no tiene esqueleto.
	var soltando := false

	func _espera_salida() -> bool:
		return not soltando

	func empezar(ctx: Dictionary) -> void:
		mec = ctx["mec"]
		lanz = ctx["lanzador"]
		mirar(ctx["dir"])
		R = float(mec.get("radio", 1.0))
		D = float(mec.get("duracion", 6.0))
		if mec.has("duracion"):
			fin = sale + D + 1.0
		var o = ctx.get("principal")
		victima = o if o != null and is_instance_valid(o) else null
		alto = _alto_de(victima)
		c = to_local(ctx["punto"])
		c.y = _piso(c)
		b = _pecho(victima) if victima != null else Vector3(c.x, _piso(c) + 1.0, c.z)
		a = _luna() if que == "rayo_oscuro" else _mano()
		vuela = maxf(0.06, float(ctx.get("t_impacto", 0.3)))
		if que in LO_SIGUEN:                                  # la burbuja de siempre (Estados.escudo) no se dibuja: está la suya
			ctx["color_escudo"] = Color(0.45, 0.75, 1.0, 0.0)
			ctx["borde_escudo"] = Color(0.45, 0.75, 1.0, 0.0)
		var yo: WeakRef = weakref(self)
		ctx["al_golpe"] = func(x: Node3D) -> void:
			var m = yo.get_ref()
			if m != null and is_instance_valid(x):
				m.golpes.append([m.t, m.to_local(x.global_position), m._alto_de(x), x])
		if que == "hueso_fantasma":
			ctx["al_saltar"] = func(_de: Vector3, x: Node3D, _n: int) -> void:
				var m = yo.get_ref()
				if m != null and is_instance_valid(x):
					m.puntos.append([m.t, m.to_local(x.global_position) + Vector3.UP * m._alto_de(x) * 0.6, x])
		elif que == "manada_espectral":
			ctx["crear_invocacion"] = func(_i: int) -> Node3D:
				var n := Node3D.new()                         # vacío: lanzador.gd lo mueve, y acá se dibuja el lobo donde va
				var m = yo.get_ref()
				if m != null:
					m._manada.append([n, null, 0.0, 0.0, -9.0, 0.0])
				return n
			ctx["golpe_invocacion"] = func(nodo: Node3D, x: Node3D) -> void:
				var m = yo.get_ref()
				if m != null:
					m._muerde(nodo, x)
		_process(0.0)

	func _process(dt: float) -> void:
		if que in LO_SIGUEN and is_instance_valid(quien):
			global_position = quien.global_position
		if not _manada.is_empty():
			_corre_la_manada(dt)
		super(dt)

	func _exit_tree() -> void:
		pass

	# ---------------------------------------------------------------- la manada

	## Los lobos salen del remolino, detrás de él, y alcanzan al nodo que mueve lanzador.gd.
	func _corre_la_manada(dt: float) -> void:
		lobos.clear()
		var w := t - sale
		for i in _manada.size():
			var l: Array = _manada[i]
			var n = l[0]
			if not is_instance_valid(n) or not (n as Node3D).is_inside_tree():
				continue
			var de := PORTAL + Vector3([-0.85, 0.85, -1.9, 1.9][i % 4], 0, [0.0, 0.0, 0.75, 0.75][i % 4])
			var g := TAU * i / 4.0 + 0.6
			var p: Vector3 = de.lerp(to_local((n as Node3D).global_position) + Vector3(cos(g), 0, sin(g)) * 0.35, suave((w - 0.30) / 0.5))
			p.y = _piso(p)
			if l[1] != null and dt > 0.0:
				var v: Vector3 = plano(p - l[1])
				l[2] = lerpf(l[2], clampf(v.length() / dt / 4.0, 0.0, 1.0), clampf(9.0 * dt, 0.0, 1.0))
				l[3] += v.length() / 1.55
				if v.length() / dt > 0.5:
					l[5] = lerp_angle(l[5], atan2(v.x, v.z), clampf(10.0 * dt, 0.0, 1.0))
			l[1] = p
			lobos.append([p, l[5], l[2], l[4], l[3] + 0.3 * i])

	func _muerde(nodo: Node3D, a_quien: Node3D) -> void:
		for l: Array in _manada:
			if l[0] == nodo:
				l[4] = t
				if is_instance_valid(a_quien) and l[1] != null:
					var d := plano(to_local(a_quien.global_position) - l[1])
					if d.length() > 0.05:
						l[5] = atan2(d.x, d.z)

	# ---------------------------------------------------------------- ayudas

	func _tiro() -> void:
		super()
		if t >= vuela and not _hecho.has("llego"):
			_hecho["llego"] = true
			if al_llegar.is_valid():
				al_llegar.call()

	func _lista(n: String) -> Array:
		if not _este.has(n):
			_este[n] = []
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = Sombras.malla(n, ella)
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
			_brilla = [e, p, LUCES_ELLA[que_luz] if ella and LUCES_ELLA.has(que_luz) else LUCES[que_luz]]

	## La luna del báculo. Sin báculo, la palma.
	func _luna() -> Vector3:
		var v = _vivo()
		if v == null or v._esq == null:
			return Vector3(-0.45, 1.95, 0.55)
		if v.con_arma:
			for hueso in ["LuzB", "Frasco"]:
				if v._esq.find_bone(hueso) >= 0:
					return to_local(v.lugar(hueso).origin)
		return to_local(v.punta_arma())

	## Entre los dos ojos.
	func _cara() -> Vector3:
		var v = _vivo()
		if v == null or v._esq == null or v._esq.find_bone("OjoD") < 0:
			return Vector3(0, 1.6, 0.4)
		return to_local((v.lugar("OjoD").origin + v.lugar("OjoI").origin) * 0.5)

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
