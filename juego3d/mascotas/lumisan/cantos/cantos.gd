extends Node3D
## Los tres cantos de Lumisán y su alcance. Solo dibuja: quién está adentro, cuánto cura y cuánto dura lo decide el juego (tres_cantos.gd o el servidor).
##
##     var fx := preload("res://lumisan/cantos/cantos.gd").new()
##     add_child(fx)
##     fx.singer = lumisan.boca                          # de dónde salen las notas (si no se pone, de arriba del ancla)
##     fx.start_song(&"canto_verde", ancla, 4.0, 6.0)    # ancla: el nodo de la mascota EN EL SUELO; la zona lo sigue
##     fx.pulse_at(aliado.global_position, aliado)       # en cada pulso, uno por aliado que recibe: le llega una nota y florece encima de él
##     fx.set_recipients([dueno, aliado])                # quiénes están adentro ahora: les marca los pies mientras dure
##
## Son las mismas funciones del V9 (start_song, pulse_at, stop_song, active_song, active_pulse_count, requested_radius), más lo nuevo.
##
## Cómo se lee la zona:
##   · la orilla de afuera de la línea gruesa es el alcance exacto (`radius`), y una cortina baja lo marca también a ras de suelo;
##   · por dentro corre un pentagrama con la melodía de verdad. La aguja da UNA vuelta en lo que dura el canto: cuando cierra el anillo, se acabó;
##   · en cada sexto de vuelta hay una flor, un loto o un remolino que despierta justo con ese pulso.
signal nota(indice: int, midi: int, largo: float)          ## suena una nota de la melodía (para mover la boca)
signal compas(numero: int)                                 ## pulso 1 a 6 de la zona

const SONGS: Array[StringName] = [&"canto_verde", &"canto_azul", &"canto_morado"]
## La melodía de cada .wav (generar_cantos.py): [segundo, nota midi, largo]
const MELODIA := {
	&"canto_verde": [[0.37, 74, 0.54], [0.98, 78, 0.50], [1.55, 76, 0.41], [2.02, 71, 0.54], [2.67, 74, 0.55], [3.27, 81, 0.57], [3.91, 78, 0.48], [4.45, 76, 0.40], [4.92, 74, 0.75]],
	&"canto_azul": [[0.32, 76, 0.34], [0.72, 83, 0.36], [1.17, 82, 0.36], [1.58, 78, 0.45], [2.12, 73, 0.33], [2.53, 78, 0.33], [2.91, 80, 0.36], [3.36, 82, 0.40], [3.86, 86, 0.37], [4.32, 85, 0.37], [4.75, 83, 0.37], [5.16, 76, 0.56]],
	&"canto_morado": [[0.17, 78, 0.20], [0.40, 81, 0.19], [0.61, 85, 0.20], [0.84, 81, 0.24], [1.15, 83, 0.20], [1.38, 85, 0.22], [1.70, 88, 0.20], [1.94, 85, 0.23], [2.24, 83, 0.22], [2.60, 81, 0.21], [2.86, 78, 0.22], [3.14, 81, 0.19], [3.37, 86, 0.20], [3.62, 88, 0.19], [3.87, 85, 0.24], [4.17, 83, 0.19], [4.40, 85, 0.20], [4.68, 90, 0.19], [4.94, 85, 0.21], [5.21, 78, 0.40]],
}
## hondo (tinta de abajo), color y claro (luz)
const COLORES := {
	&"canto_verde": [Color(0.02, 0.30, 0.17), Color(0.20, 0.93, 0.46), Color(0.88, 1.0, 0.78)],
	&"canto_azul": [Color(0.02, 0.15, 0.44), Color(0.20, 0.63, 1.0), Color(0.82, 0.97, 1.0)],
	&"canto_morado": [Color(0.24, 0.07, 0.52), Color(0.71, 0.43, 1.0), Color(0.97, 0.88, 1.0)],
}
const FORMAS := preload("formas.glb")
const S_ZONA := {&"canto_verde": preload("zona_vida.gdshader"), &"canto_azul": preload("zona_mana.gdshader"), &"canto_morado": preload("zona_viento.gdshader")}
const S_CORTINA := preload("cortina.gdshader")
const S_FLORA := preload("flora.gdshader")
const S_MOTAS := preload("motas.gdshader")
const S_NOTAS := preload("notas.gdshader")
const S_CINTA := preload("cinta_viento.gdshader")
const S_ORBITA := preload("orbita.gdshader")
const S_REMOLINO := preload("remolino.gdshader")
const S_HELICE := preload("helice.gdshader")
const S_DIBUJO := preload("dibujo.gdshader")
const S_CHISPA := preload("chispa.gdshader")
const T_AGUA := preload("agua.png")
const T_VIENTO := preload("viento.png")
const T_NOTAS := preload("notas.png")
const T := {
	"suave": preload("suave.png"), "destello": preload("destello.png"), "petalo": preload("petalo.png"), "hoja": preload("hoja.png"), "gota": preload("gota.png"), "burbuja": preload("burbuja.png"),
	"pluma": preload("pluma.png"), "anillo": preload("anillo.png"), "trazo": preload("trazo.png"),
	&"canto_verde": preload("roseta_vida.png"), &"canto_azul": preload("roseta_mana.png"), &"canto_morado": preload("roseta_viento.png"),
}
const ABRE := 0.60                                         # segundos en abrirse
const CIERRA := 0.65                                       # y en irse

@export var enabled := true
@export_range(1, 40, 1) var max_pulses := 16
## Altura sobre el ancla.
@export var ground_offset := 0.02
## Tamaño de lo que recibe un aliado (no cambia el alcance).
@export_range(0.5, 1.8, 0.05) var body_scale := 1.0
## Como en el juego: 0 completa, 3 la de los celulares viejos.
@export_range(0, 3, 1) var calidad := 0
## De dónde salen las notas: la boca de Lumisán.
var singer: Node3D
## Opcional: func(x: float, z: float) -> float, la altura del suelo en el mundo. Con esto la zona se acuesta sobre el relieve.
var ground_height := Callable()

var _song: StringName = &""
var _zona: Zona = null
var _idas: Array[Zona] = []                                # las que se están cerrando
var _pulsos: Array[Recibe] = []
var _pies := {}                                            # aliado -> Pies

static var _mallas := {}


func _ready() -> void:
	set_process(false)


func active_song() -> StringName: return _song
func active_pulse_count() -> int: return _pulsos.size()
func requested_radius() -> float: return _zona.radio if _zona != null else 4.0
func elapsed() -> float: return _zona.edad if _zona != null else 0.0


func start_song(song: StringName, anchor: Node3D, radius := 4.0, duration := 6.0) -> bool:
	if not enabled or not is_inside_tree() or not SONGS.has(song) or not is_instance_valid(anchor) or not anchor.is_inside_tree():
		return false
	if not is_finite(radius) or not is_finite(duration) or radius <= 0.0 or duration <= 0.0:
		return false
	stop_song()
	_song = song
	_zona = Zona.new(self, song, anchor, radius, duration)
	add_child(_zona)
	_zona.avanza(0.0)
	set_process(true)
	return true


## Corta el canto. La zona se va en medio segundo; de_golpe: desaparece ya.
func stop_song(de_golpe := false) -> void:
	_song = &""
	if _zona != null:
		_zona.cerrar()
		_idas.append(_zona)
		_zona = null
	set_recipients([])
	if de_golpe or not is_inside_tree():
		for z in _idas:
			z.queue_free()
		_idas.clear()
		for p in _pulsos:
			p.queue_free()
		_pulsos.clear()


## Lo que recibe un aliado en un pulso: una nota sale de la boca, le llega y florece. sigue: su nodo, para acompañarlo si se mueve.
func pulse_at(target: Vector3, sigue: Node3D = null) -> bool:
	if not enabled or _song == &"" or _zona == null or not target.is_finite():
		return false
	while _pulsos.size() >= max_pulses:
		_pulsos.pop_front().queue_free()
	var p := Recibe.new(self, _song, target, sigue, _zona.boca())
	add_child(p)
	_pulsos.append(p)
	return true


## Los que están adentro en este momento: les marca los pies hasta que salgan.
func set_recipients(quienes: Array) -> void:
	for q in _pies.keys():
		if not is_instance_valid(q) or not quienes.has(q) or _song == &"":
			_pies[q].soltar()
			_pies.erase(q)
	if _song == &"":
		return
	for q in quienes:
		if q is Node3D and not _pies.has(q):
			var p := Pies.new(self, _song, q)
			add_child(p)
			_pies[q] = p


func _process(dt: float) -> void:
	if not enabled:
		stop_song(true)
	if _zona != null:
		if not _zona.vive():
			stop_song()
		else:
			_zona.avanza(dt)
			if _zona != null and _zona.edad >= _zona.dura:
				stop_song()
	for i in range(_idas.size() - 1, -1, -1):
		_idas[i].avanza(dt)
		if _idas[i].fin >= 1.0:
			_idas[i].queue_free()
			_idas.remove_at(i)
	for i in range(_pulsos.size() - 1, -1, -1):
		if not _pulsos[i].avanza(dt):
			_pulsos[i].queue_free()
			_pulsos.remove_at(i)
	if _zona == null and _idas.is_empty() and _pulsos.is_empty() and get_child_count() == 0:
		set_process(false)


func _exit_tree() -> void:
	stop_song(true)


# ------------------------------------------------------------------ mallas (se arman una vez)
static func forma(nombre: String) -> Mesh:
	if not _mallas.has(nombre):
		var e := FORMAS.instantiate()
		for q in e.find_children("*", "MeshInstance3D", true, false):
			_mallas[str(q.name)] = q.mesh
		e.free()
	return _mallas[nombre]


static func _cuadro() -> Mesh:
	if not _mallas.has("_cuadro"):
		var q := QuadMesh.new()
		q.size = Vector2.ONE
		_mallas["_cuadro"] = q
	return _mallas["_cuadro"]


## Rejilla de a × b celdas; f(u, v) -> [punto, uv]
static func _rejilla(clave: String, a: int, b: int, f: Callable) -> Mesh:
	if _mallas.has(clave):
		return _mallas[clave]
	var P := PackedVector3Array()
	var U := PackedVector2Array()
	var C := PackedColorArray()
	var I := PackedInt32Array()
	for i in a + 1:
		for k in b + 1:
			var r: Array = f.call(float(i) / a, float(k) / b)
			P.append(r[0])
			U.append(r[1])
			C.append(r[2] if r.size() > 2 else Color.WHITE)
	for i in a:
		for k in b:
			var q := i * (b + 1) + k
			I.append_array([q, q + b + 1, q + b + 2, q, q + b + 2, q + 1])
	var A := []
	A.resize(Mesh.ARRAY_MAX)
	A[Mesh.ARRAY_VERTEX] = P
	A[Mesh.ARRAY_TEX_UV] = U
	A[Mesh.ARRAY_COLOR] = C
	A[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
	_mallas[clave] = m
	return m


## Disco de radio 1: más anillos cerca del borde, que es donde va el pentagrama.
static func _disco(liviano: bool) -> Mesh:
	return _rejilla("_disco%d" % int(liviano), 10 if liviano else 18, 64 if liviano else 120, func(u: float, v: float) -> Array:
		var r := 1.0 - pow(1.0 - u, 1.5)
		return [Vector3(cos(v * TAU) * r, 0, sin(v * TAU) * r), Vector2(u, v)])


static func _cortina(liviano: bool) -> Mesh:
	return _rejilla("_cortina%d" % int(liviano), 64 if liviano else 144, 5, func(u: float, v: float) -> Array:
		return [Vector3(cos(u * TAU), 0, sin(u * TAU)), Vector2(u, v)])


static func _cinta() -> Mesh:
	return _rejilla("_cinta", 30, 2, func(u: float, v: float) -> Array: return [Vector3(u, v, 0), Vector2(u, v)])


static func _helice(n: int) -> Mesh:
	var clave := "_helice%d" % n
	if _mallas.has(clave):
		return _mallas[clave]
	var m := ArrayMesh.new()
	for j in n:
		var una := _rejilla("%s_%d" % [clave, j], 26, 2, func(u: float, v: float) -> Array: return [Vector3(u, v, 0), Vector2(u, v), Color(float(j) / n, 0, 0)])
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, una.surface_get_arrays(0))
	_mallas[clave] = m
	return m


static func _pinta(m: ShaderMaterial, canto: StringName) -> ShaderMaterial:
	var c: Array = COLORES[canto]
	m.set_shader_parameter("hondo", c[0])
	m.set_shader_parameter("color", c[1])
	m.set_shader_parameter("claro", c[2])
	return m


static func _material(s: Shader, canto: StringName, mas := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = s
	_pinta(m, canto)
	for k in mas:
		m.set_shader_parameter(k, mas[k])
	return m


static func _dibujo(tex: Texture2D, color: Color, claro: Color, mira: bool, tapa: float) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	var m := ShaderMaterial.new()
	m.shader = S_DIBUJO
	m.set_shader_parameter("textura", tex)
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("claro", Vector3(claro.r, claro.g, claro.b))
	m.set_shader_parameter("mira", mira)
	m.set_shader_parameter("tapa", tapa)
	n.mesh = _cuadro()
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not mira:
		n.rotation.x = -PI * 0.5
	return n


# ------------------------------------------------------------------ la zona
class Zona extends Node3D:
	var fx: Node3D
	var canto: StringName
	var ancla: Node3D
	var radio := 4.0
	var dura := 6.0
	var edad := 0.0
	var fin := 0.0
	var cerrando := false
	var angulo0 := 0.0
	var _mats: Array[ShaderMaterial] = []
	var _nota := 0.0
	var _i := 0                                            # próxima nota de la melodía
	var _comp := 0                                         # último compás
	var _t_pulso := 0.0
	var _luz: OmniLight3D = null
	var _alturas: ImageTexture = null
	var _alt_en := Vector3.INF
	var _aire: Array[Nota] = []
	var _estrella: MeshInstance3D = null                   # la aguja: una luz que recorre el borde

	func _init(f: Node3D, s: StringName, a: Node3D, r: float, d: float) -> void:
		fx = f
		canto = s
		ancla = a
		radio = r
		dura = d

	func vive() -> bool:
		return is_instance_valid(ancla) and ancla.is_inside_tree()

	func boca() -> Vector3:
		return fx.singer.global_position if is_instance_valid(fx.singer) and fx.singer.is_inside_tree() else global_position + Vector3.UP * 0.9

	func _ready() -> void:
		name = "Zona_" + str(canto)
		top_level = true
		if vive():
			global_position = ancla.global_position + Vector3.UP * fx.ground_offset
			var f := ancla.global_basis.z
			angulo0 = atan2(f.z, f.x)                      # la melodía parte delante de Lumisán
		var ca: int = fx.calidad
		var liviano := ca >= 2
		var az := RandomNumberGenerator.new()
		az.seed = 20 + fx.SONGS.find(canto)
		var suelo := {}
		if canto == &"canto_azul": suelo = {"agua": fx.T_AGUA}
		elif canto == &"canto_morado": suelo = {"viento": fx.T_VIENTO}
		var piso := _pon(fx._disco(liviano), fx._material(fx.S_ZONA[canto], canto, suelo), "Suelo")
		piso.sorting_offset = -2.0
		var cort := _pon(fx._cortina(liviano), fx._material(fx.S_CORTINA, canto, {"canto": fx.SONGS.find(canto), "alto": 0.80 if canto == &"canto_azul" else (0.75 if canto == &"canto_morado" else 0.62), "dibujo": fx.T_AGUA if canto == &"canto_azul" else fx.T_VIENTO}), "Borde")
		cort.sorting_offset = 1.0
		_notas()
		var lado := radio * 2.1
		var den := (lado * lado) * (1.0 if ca == 0 else (0.62 if ca == 1 else (0.34 if ca == 2 else 0.18)))
		match canto:
			&"canto_verde":
				_flora("Trebol", int(den * 1.05), lado, az, {}, 1.15, 1.85)
				_flora("Brote", int(den * 0.85), lado, az, {}, 0.80, 1.45)
				_flora("Florcita", int(den * 0.95), lado, az, {}, 1.15, 1.90)
				_corona(az, liviano)
				_compases("Corola", 0.56, 1.18, {"flota": 0.50, "luz_petalo": Color(1.0, 0.66, 0.80)})
				_motas(int(den * 0.62), "suave", 0, lado, az, [0.10, 0.20], {"sube": 1.5, "ritmo": 0.26, "tapa": 0.25, "tono": Color(0.75, 1.0, 0.45)})
				_motas(int(den * 0.30), "petalo", 1, lado, az, [0.13, 0.20], {"sube": 1.7, "ritmo": 0.20, "tapa": 0.92, "tono": Color(1.0, 0.70, 0.82)})
			&"canto_azul":
				_compases("Loto", 0.56, 1.45, {"flota": 0.05, "luz_petalo": Color(0.60, 0.86, 1.0)})
				var sem := az.seed
				_motas(int(den * 0.85), "gota", 2, lado, az, [0.15, 0.27], {"sube": 2.0, "ritmo": 0.42, "tapa": 0.55, "tono": Color(0.55, 0.86, 1.0)}, sem)
				_motas(int(den * 0.85), "anillo", 4, lado, az, [0.10, 0.17], {"ritmo": 0.42, "tapa": 0.25, "tono": Color(0.70, 0.94, 1.0)}, sem)
				_motas(int(den * 0.30), "burbuja", 0, lado, az, [0.14, 0.30], {"sube": 1.3, "ritmo": 0.22, "tapa": 0.35, "tono": Color(0.72, 0.93, 1.0)})
			&"canto_morado":
				_remolinos()
				_cintas(az, 4 if ca >= 2 else 10)
				_plumas(az, 6 if ca >= 2 else 18)
				_motas(int(den * 0.55), "suave", 3, lado, az, [0.05, 0.12], {"tapa": 0.25, "tono": Color(0.90, 0.72, 1.0)})
		_estrella = fx._dibujo(fx.T["destello"], fx.COLORES[canto][2], Color.WHITE, true, 0.35)
		_estrella.sorting_offset = 5.0
		add_child(_estrella)
		if ca < 2:
			_luz = OmniLight3D.new()
			_luz.light_color = fx.COLORES[canto][1]
			_luz.omni_range = radio * 1.35
			_luz.omni_attenuation = 1.2
			_luz.light_energy = 0.0
			_luz.position.y = 1.4
			add_child(_luz)
		if fx.ground_height.is_valid():
			for m in _mats:
				m.set_shader_parameter("con_alturas", true)
				m.set_shader_parameter("alturas_lado", radio * 2.4)
			_relieve()
		for m in _mats:
			m.set_shader_parameter("radio", radio)
			m.set_shader_parameter("dura", dura)
			m.set_shader_parameter("angulo0", angulo0)

	func _pon(malla: Mesh, mat: ShaderMaterial, nombre: String) -> MeshInstance3D:
		var n := MeshInstance3D.new()
		n.name = nombre
		n.mesh = malla
		n.material_override = mat
		_listo(n, mat)
		return n

	func _listo(n: GeometryInstance3D, mat: ShaderMaterial) -> void:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		n.custom_aabb = AABB(Vector3(-radio * 1.2, -2.0, -radio * 1.2), Vector3(radio * 2.4, 6.0, radio * 2.4))
		_mats.append(mat)
		add_child(n)

	func _muchos(malla: Mesh, n: int, mat: ShaderMaterial, nombre: String, f: Callable) -> MultiMeshInstance3D:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.use_colors = true                               # sin color por ejemplar, Compatibility los pinta de negro
		mm.mesh = malla
		mm.instance_count = maxi(1, n)
		for i in mm.instance_count:
			var q: Array = f.call(i)
			mm.set_instance_transform(i, q[0])
			mm.set_instance_custom_data(i, q[1])
			mm.set_instance_color(i, Color.WHITE)
		var m := MultiMeshInstance3D.new()
		m.name = nombre
		m.multimesh = mm
		m.material_override = mat
		_listo(m, mat)
		return m

	func _notas() -> void:
		var mel: Array = fx.MELODIA[canto]
		var a := 200
		var b := 0
		for q in mel:
			a = mini(a, int(q[1]))
			b = maxi(b, int(q[1]))
		var pon := func(i: int) -> Array:
			var q: Array = mel[i]
			var linea := roundf((float(q[1]) - a) / maxf(1.0, b - a) * 8.0) * 0.5
			var figura := 0.0 if float(q[2]) > 0.45 else (1.0 if i % 3 != 2 else 2.0)
			if float(q[2]) > 0.55: figura = 3.0
			return [Transform3D.IDENTITY, Color(float(q[0]) / dura, linea, figura, float(q[2]))]
		var s1 := _muchos(fx._cuadro(), mel.size(), fx._material(fx.S_NOTAS, canto, {"dibujo": fx.T_NOTAS, "salta": false}), "Melodia", pon)
		s1.sorting_offset = -1.0
		var s2 := _muchos(fx._cuadro(), mel.size(), fx._material(fx.S_NOTAS, canto, {"dibujo": fx.T_NOTAS, "salta": true}), "MelodiaEnElAire", pon)
		s2.sorting_offset = 3.0

	## Puntos repartidos parejo en un cuadro, sin filas a la vista.
	func _reparte(i: int, lado: float, corre: float) -> Vector2:
		return Vector2(fposmod((i + 0.5) * 0.7548776662 + corre, 1.0) - 0.5, fposmod((i + 0.5) * 0.5698402910 + corre * 1.7, 1.0) - 0.5) * lado

	func _flora(nombre: String, n: int, lado: float, az: RandomNumberGenerator, mas: Dictionary, t0: float, t1: float) -> void:
		var corre := az.randf()
		var m: ShaderMaterial = fx._material(fx.S_FLORA, canto, {"lado": lado, "hasta": maxf(0.3, 1.0 - 0.90 / radio)})
		for k in mas:
			m.set_shader_parameter(k, mas[k])
		_muchos(fx.forma(nombre), n, m, nombre, func(i: int) -> Array:
			var q := _reparte(i, lado, corre)
			var e := az.randf_range(t0, t1)
			return [Transform3D(Basis(Vector3.UP, az.randf() * TAU).scaled(Vector3.ONE * e), Vector3(q.x, 0, q.y)), Color(az.randf(), 0, 0, 0)])

	## La corona de hiedra: nace en el borde y se inclina hacia adentro, sin pasarse del alcance.
	func _corona(az: RandomNumberGenerator, liviano: bool) -> void:
		var n := int(radio * (9.0 if liviano else 21.0))
		_muchos(fx.forma("Hiedra"), n, fx._material(fx.S_FLORA, canto), "Corona", func(i: int) -> Array:
			var a := TAU * (i + az.randf_range(-0.3, 0.3)) / n
			var e := az.randf_range(0.70, 1.15)
			var gira := -a - PI * 0.5 + (1.0 if i % 2 == 0 else -1.0) * az.randf_range(0.75, 1.25)
			var b := Basis(Vector3.UP, gira) * Basis(Vector3.RIGHT, -az.randf_range(0.2, 0.55))
			return [Transform3D(b.scaled(Vector3.ONE * e), Vector3(cos(a), 0, sin(a)) * (radio - 0.045)), Color(az.randf(), 0, 0, 0.10)])

	func _compases(nombre: String, parte: float, tam: float, mas: Dictionary) -> void:
		var e := tam * clampf(radio / 4.0, 0.5, 1.4)
		_muchos(fx.forma(nombre), 6, fx._material(fx.S_FLORA, canto, mas), "Compases", func(i: int) -> Array:
			var a := angulo0 + TAU * (i + 1) / 6.0
			return [Transform3D(Basis(Vector3.UP, -a).scaled(Vector3.ONE * e), Vector3(cos(a), 0, sin(a)) * radio * parte), Color(i / 6.0, i + 1, 0, 0.12)])

	func _remolinos() -> void:
		var e := 1.12 * clampf(radio / 4.0, 0.5, 1.4)
		_muchos(fx.forma("Remolino"), 6, fx._material(fx.S_REMOLINO, canto, {"viento": fx.T_VIENTO}), "Compases", func(i: int) -> Array:
			var a := angulo0 + TAU * (i + 1) / 6.0
			return [Transform3D(Basis.from_scale(Vector3.ONE * e), Vector3(cos(a), 0, sin(a)) * radio * 0.58), Color(i / 6.0, i + 1, 0, 0)])

	func _cintas(az: RandomNumberGenerator, n: int) -> void:
		var m := _muchos(fx._cinta(), n, fx._material(fx.S_CINTA, canto), "Cintas", func(i: int) -> Array:
			var borde := i < n * 0.6
			return [Transform3D.IDENTITY, Color(float(i) / n + az.randf() * 0.06, az.randf_range(0.93, 0.985) if borde else az.randf_range(0.40, 0.80), az.randf_range(0.16, 0.95), az.randf_range(1.25, 2.1))])
		m.sorting_offset = 2.0

	func _plumas(az: RandomNumberGenerator, n: int) -> void:
		_muchos(fx.forma("Pluma"), n, fx._material(fx.S_ORBITA, canto), "Plumas", func(i: int) -> Array:
			return [Transform3D.IDENTITY, Color(float(i) / n + az.randf() * 0.04, az.randf_range(0.28, 0.93), az.randf_range(0.25, 1.35), az.randf_range(0.75, 1.5))])

	func _motas(n: int, tex: String, modo: int, lado: float, az: RandomNumberGenerator, tam: Array, mas: Dictionary, semilla := -1) -> void:
		if semilla >= 0:
			az.seed = semilla + 1
		var corre := az.randf()
		var m: ShaderMaterial = fx._material(fx.S_MOTAS, canto, {"dibujo": fx.T[tex], "modo": modo, "lado": lado})
		for k in mas:
			m.set_shader_parameter(k, mas[k])
		var q := _muchos(fx._cuadro(), n, m, "Aire_%s" % tex, func(i: int) -> Array:
			var p := _reparte(i, lado, corre)
			return [Transform3D(Basis.IDENTITY, Vector3(p.x, 0, p.y)), Color(az.randf(), az.randf(), az.randf(), az.randf_range(tam[0], tam[1]))])
		q.sorting_offset = 2.0 if modo != 4 else -0.5

	## El relieve de alrededor, en una textura de 33 × 33: el sombreador acuesta todo encima.
	func _relieve() -> void:
		var c := global_position
		if _alt_en.is_finite() and Vector2(c.x - _alt_en.x, c.z - _alt_en.z).length() < 0.35 and absf(c.y - _alt_en.y) < 0.02:
			return
		_alt_en = c
		var n := 33
		var l := radio * 2.4
		var im := Image.create(n, n, false, Image.FORMAT_RF)
		for i in n:
			for k in n:
				var y: float = fx.ground_height.call(c.x + ((k + 0.5) / n - 0.5) * l, c.z + ((i + 0.5) / n - 0.5) * l)
				im.set_pixel(k, i, Color(clampf(y + fx.ground_offset - c.y, -1.6, 1.6) if is_finite(y) else 0.0, 0, 0))
		if _alturas == null:
			_alturas = ImageTexture.create_from_image(im)
			for m in _mats:
				m.set_shader_parameter("alturas", _alturas)
		else:
			_alturas.update(im)

	func cerrar() -> void:
		cerrando = true

	func avanza(dt: float) -> void:
		edad += dt
		if vive():
			global_position = ancla.global_position + Vector3.UP * fx.ground_offset
		if fx.ground_height.is_valid():
			_relieve()
		if cerrando:
			fin = minf(1.0, fin + dt / fx.CIERRA)
		_nota *= exp(-dt * 5.5)
		_t_pulso += dt
		var mel: Array = fx.MELODIA[canto]
		while _i < mel.size() and edad >= float(mel[_i][0]) and not cerrando:
			_nota = 1.0
			_al_aire(_i)
			fx.nota.emit(_i, int(mel[_i][1]), float(mel[_i][2]))
			_i += 1
		var paso := dura / 6.0
		while _comp < 6 and edad >= (_comp + 1) * paso - 0.0001:
			_comp += 1
			_t_pulso = edad - _comp * paso
			fx.compas.emit(_comp)
		var ab := 1.0 - pow(1.0 - clampf(edad / fx.ABRE, 0.0, 1.0), 3.0)
		for m in _mats:
			m.set_shader_parameter("abre", ab)
			m.set_shader_parameter("fin", smoothstep(0.0, 1.0, fin))
			m.set_shader_parameter("edad", minf(edad, dura))
			m.set_shader_parameter("pulso_t", _t_pulso if _comp > 0 else 9.0)
			m.set_shader_parameter("nota", _nota)
			m.set_shader_parameter("centro", global_position)
		var an := angulo0 + TAU * clampf(edad / dura, 0.0, 1.0)
		var q := Vector3(cos(an), 0, sin(an)) * (radio * ab - 0.03)
		if fx.ground_height.is_valid():
			var y: float = fx.ground_height.call(global_position.x + q.x, global_position.z + q.z)
			q.y = clampf(y + fx.ground_offset - global_position.y, -1.6, 1.6) if is_finite(y) else 0.0
		_estrella.position = q + Vector3.UP * 0.30
		_estrella.scale = Vector3.ONE * (0.75 + 0.55 * _nota) * ab * (1.0 - fin)
		if _luz != null:
			_luz.light_energy = (0.55 + 0.55 * _nota) * ab * (1.0 - fin)
		for i in range(_aire.size() - 1, -1, -1):
			if not _aire[i].avanza(dt):
				_aire[i].queue_free()
				_aire.remove_at(i)

	## Cada nota también sale de la boca, como en los dibujos animados.
	func _al_aire(i: int) -> void:
		if fx.calidad >= 3 or not is_inside_tree():
			return
		var n := Nota.new(fx, canto, i, boca())
		add_child(n)
		_aire.append(n)


# ------------------------------------------------------------------ una nota que sale de la boca y se va por el aire
class Nota extends Node3D:
	var _t := 0.0
	var _d: MeshInstance3D
	var _v := Vector3.ZERO
	var _de := Vector3.ZERO
	var _f := 0.0
	var _c := Color.WHITE

	func _init(fx: Node3D, canto: StringName, i: int, de: Vector3) -> void:
		_de = de
		_f = i * 2.4
		_c = fx.COLORES[canto][1]
		_d = fx._dibujo(fx.T_NOTAS, _c, fx.COLORES[canto][2].lerp(Color.WHITE, 0.4), true, 0.72)
		(_d.material_override as ShaderMaterial).set_shader_parameter("franja", Vector2([1, 0, 2][i % 3] * 0.25, 0.25))
		add_child(_d)
		_v = Vector3(sin(_f) * 0.55, 0.85, cos(_f) * 0.55)
		top_level = true

	func _ready() -> void:
		global_position = _de

	func avanza(dt: float) -> bool:
		_t += dt
		var u := _t / 1.25
		if u >= 1.0:
			return false
		var lado := Vector3(cos(_f), 0, -sin(_f))
		global_position = _de + _v * (1.0 - pow(1.0 - u, 1.7)) + lado * sin(_t * 6.5 + _f) * 0.10
		_d.scale = Vector3.ONE * 0.36 * minf(1.0, _t * 9.0) * (1.0 - 0.3 * u)
		var m := _d.material_override as ShaderMaterial
		m.set_shader_parameter("color", Color(_c, 1.0 - smoothstep(0.5, 1.0, u)))
		m.set_shader_parameter("giro", 0.30 * sin(_t * 7.0 + _f))
		return true


# ------------------------------------------------------------------ lo que recibe un aliado en cada pulso
class Recibe extends Node3D:
	const VIAJE := 0.26
	const LARGO := 1.05
	var fx: Node3D
	var canto: StringName
	var sigue: Node3D
	var _desde := Vector3.ZERO
	var _hasta := Vector3.ZERO
	var _t := 0.0
	var _nota: MeshInstance3D
	var _estela: Array[MeshInstance3D] = []
	var _roseta: MeshInstance3D = null
	var _heli: MeshInstance3D = null
	var _simbolo: MeshInstance3D = null
	var _llego := false

	func _init(f: Node3D, s: StringName, a: Vector3, q: Node3D, de: Vector3) -> void:
		fx = f
		canto = s
		sigue = q
		_hasta = a
		_desde = de

	func _ready() -> void:
		name = "Recibe"
		top_level = true
		global_position = _hasta
		var c: Array = fx.COLORES[canto]
		_nota = fx._dibujo(fx.T_NOTAS, c[1], Color.WHITE, true, 0.8)
		(_nota.material_override as ShaderMaterial).set_shader_parameter("franja", Vector2(0.25, 0.25))
		_nota.top_level = true
		add_child(_nota)
		for i in 5 if fx.calidad < 2 else 2:
			var e: MeshInstance3D = fx._dibujo(fx.T["suave"], c[1], c[2], true, 0.3)
			e.top_level = true
			add_child(e)
			_estela.append(e)
		avanza(0.0)

	func _lugar(u: float) -> Vector3:
		var b: Vector3 = global_position + Vector3.UP * 0.85 * float(fx.body_scale)
		return _desde.lerp(b, u) + Vector3.UP * sin(PI * u) * 0.55

	func avanza(dt: float) -> bool:
		_t += dt
		if is_instance_valid(sigue) and sigue.is_inside_tree():
			global_position = sigue.global_position
		var c: Array = fx.COLORES[canto]
		if _t < VIAJE:
			var u := _t / VIAJE
			_nota.global_position = _lugar(u)
			_nota.scale = Vector3.ONE * lerpf(0.30, 0.46, u)
			for i in _estela.size():
				var k := maxf(0.0, u - 0.07 * (i + 1))
				_estela[i].global_position = _lugar(k)
				_estela[i].scale = Vector3.ONE * (0.42 - 0.06 * i) * minf(1.0, u * 4.0)
			return true
		if not _llego:
			_llegar(c)
		var t := (_t - VIAJE) / LARGO
		if t >= 1.0:
			return false
		var e := 1.0 - pow(1.0 - minf(1.0, t * 2.4), 3.0)
		var al := 1.0 - smoothstep(0.55, 1.0, t)
		_roseta.scale = Vector3.ONE * lerpf(0.5, 1.75, e) * fx.body_scale
		_roseta.rotation = Vector3(-PI * 0.5, 0, t * (2.6 if canto == &"canto_morado" else 0.7))
		(_roseta.material_override as ShaderMaterial).set_shader_parameter("color", Color(c[1], al))
		(_heli.material_override as ShaderMaterial).set_shader_parameter("t", t)
		_simbolo.position.y = (1.75 + 0.55 * e) * fx.body_scale
		_simbolo.scale = Vector3.ONE * 0.44 * fx.body_scale * minf(1.0, t * 7.0) * (1.0 + 0.25 * exp(-t * 14.0))
		(_simbolo.material_override as ShaderMaterial).set_shader_parameter("color", Color(c[1].lerp(c[2], 0.35), 1.0 - smoothstep(0.45, 0.85, t)))
		return true

	func _llegar(c: Array) -> void:
		_llego = true
		_nota.queue_free()
		for e in _estela:
			e.queue_free()
		_estela.clear()
		var b: float = fx.body_scale
		_roseta = fx._dibujo(fx.T[canto], c[1], c[2], false, 0.55)
		_roseta.position.y = 0.055
		_roseta.sorting_offset = -0.4
		add_child(_roseta)
		var viento := canto == &"canto_morado"
		_heli = MeshInstance3D.new()
		_heli.mesh = fx._helice(3 if fx.calidad < 2 else 2)
		_heli.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_heli.custom_aabb = AABB(Vector3(-1, -0.2, -1), Vector3(2, 3, 2))
		_heli.material_override = fx._material(fx.S_HELICE, canto, {"alto": 1.75 * b, "r0": 0.66 * b, "r1": (0.80 if viento else 0.40) * b, "vueltas": 0.95 if viento else 1.25, "ancho": (0.075 if viento else 0.125) * b, "pies": viento})
		_heli.sorting_offset = 2.0
		add_child(_heli)
		# el símbolo de lo que recibió: hoja, gota o pluma
		_simbolo = fx._dibujo(fx.T["hoja" if canto == &"canto_verde" else ("gota" if canto == &"canto_azul" else "pluma")], c[1], Color.WHITE, true, 0.92)
		_simbolo.sorting_offset = 4.0
		if canto != &"canto_azul":
			(_simbolo.material_override as ShaderMaterial).set_shader_parameter("giro", -0.45)
		add_child(_simbolo)
		if fx.calidad < 3:
			_chispas(c, b)

	func _chispas(c: Array, b: float) -> void:
		var p := CPUParticles3D.new()
		var m := ShaderMaterial.new()
		m.shader = fx.S_CHISPA
		m.set_shader_parameter("textura", fx.T["petalo" if canto == &"canto_verde" else ("gota" if canto == &"canto_azul" else "destello")])
		m.set_shader_parameter("tapa", 0.85 if canto == &"canto_verde" else 0.45)
		p.mesh = fx._cuadro()
		p.material_override = m
		p.amount = 14 if fx.calidad < 2 else 6
		p.lifetime = 0.95
		p.one_shot = true
		p.explosiveness = 0.72
		p.local_coords = false
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
		p.emission_ring_axis = Vector3.UP
		p.emission_ring_radius = 0.62 * b
		p.emission_ring_inner_radius = 0.35 * b
		p.emission_ring_height = 0.2
		p.direction = Vector3.UP
		p.spread = 16.0
		p.initial_velocity_min = 1.2 * b
		p.initial_velocity_max = 2.4 * b
		p.gravity = Vector3(0, -0.7, 0)
		p.damping_min = 0.8
		p.damping_max = 1.6
		p.angle_min = -180.0 if canto != &"canto_azul" else 0.0
		p.angle_max = 180.0 if canto != &"canto_azul" else 0.0
		p.angular_velocity_min = -160.0 if canto == &"canto_verde" else 0.0
		p.angular_velocity_max = 160.0 if canto == &"canto_verde" else 0.0
		p.scale_amount_min = 0.09 * b
		p.scale_amount_max = 0.20 * b
		var g := Gradient.new()
		var luz: Color = Color(1.0, 0.72, 0.84) if canto == &"canto_verde" else c[1].lerp(c[2], 0.45)
		g.offsets = PackedFloat32Array([0.0, 0.6, 1.0])
		g.colors = PackedColorArray([luz, luz, Color(luz, 0.0)])
		p.color_ramp = g
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.position.y = 0.15
		p.emitting = true
		add_child(p)


# ------------------------------------------------------------------ mientras un aliado está adentro: se le nota en los pies
class Pies extends Node3D:
	var fx: Node3D
	var canto: StringName
	var de: Node3D
	var _t := 0.0
	var _al := 0.0
	var _suelto := false
	var _aro: MeshInstance3D
	var _alas: MeshInstance3D = null
	var _corre: CPUParticles3D = null
	var _antes := Vector3.INF

	func _init(f: Node3D, s: StringName, q: Node3D) -> void:
		fx = f
		canto = s
		de = q

	func soltar() -> void:
		_suelto = true

	func _ready() -> void:
		name = "Pies"
		top_level = true
		var c: Array = fx.COLORES[canto]
		_aro = fx._dibujo(fx.T["anillo"], Color(c[1], 0.0), c[2], false, 0.5)
		_aro.position.y = 0.05
		_aro.sorting_offset = -0.6
		add_child(_aro)
		if canto == &"canto_morado":                       # Viento: remolinos en los talones y una estela al correr
			_alas = MeshInstance3D.new()
			_alas.mesh = fx._helice(3 if fx.calidad < 2 else 2)
			_alas.custom_aabb = AABB(Vector3(-1, -0.2, -1), Vector3(2, 2, 2))
			_alas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_alas.material_override = fx._material(fx.S_HELICE, canto, {"pies": true, "r0": 0.42 * fx.body_scale, "r1": 0.56 * fx.body_scale, "vueltas": 0.60, "ancho": 0.055 * fx.body_scale})
			_alas.sorting_offset = 2.0
			add_child(_alas)
			_corre = CPUParticles3D.new()
			var m := ShaderMaterial.new()
			m.shader = fx.S_CHISPA
			m.set_shader_parameter("textura", fx.T["trazo"])
			m.set_shader_parameter("tapa", 0.4)
			m.set_shader_parameter("larga", 5.0)
			_corre.mesh = fx._cuadro()
			_corre.material_override = m
			_corre.amount = 22 if fx.calidad < 2 else 8
			_corre.lifetime = 0.42
			_corre.local_coords = false
			_corre.particle_flag_align_y = true
			_corre.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
			_corre.emission_box_extents = Vector3(0.28, 0.42, 0.28) * fx.body_scale
			_corre.position.y = 0.55 * fx.body_scale
			_corre.spread = 4.0
			_corre.gravity = Vector3.ZERO
			_corre.initial_velocity_min = 0.8
			_corre.initial_velocity_max = 1.6
			_corre.scale_amount_min = 0.09
			_corre.scale_amount_max = 0.16
			var g := Gradient.new()
			g.offsets = PackedFloat32Array([0.0, 0.3, 1.0])
			g.colors = PackedColorArray([Color(c[2], 0.0), Color(c[1].lerp(c[2], 0.4), 0.9), Color(c[1], 0.0)])
			_corre.color_ramp = g
			_corre.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_corre.emitting = false
			add_child(_corre)
		_process(0.0)

	func _process(dt: float) -> void:
		_t += dt
		if not is_instance_valid(de) or not de.is_inside_tree():
			_suelto = true
		else:
			global_position = de.global_position
		_al = move_toward(_al, 0.0 if _suelto else 1.0, dt * 4.0)
		if _suelto and _al <= 0.0:
			queue_free()
			return
		var c: Array = fx.COLORES[canto]
		var late := 0.5 + 0.5 * sin(_t * 4.2)
		_aro.scale = Vector3.ONE * (1.02 + 0.10 * late) * fx.body_scale
		(_aro.material_override as ShaderMaterial).set_shader_parameter("color", Color(c[1], (0.55 + 0.25 * late) * _al))
		if _alas != null:
			(_alas.material_override as ShaderMaterial).set_shader_parameter("t", fposmod(_t * 1.25, 1.0) * (0.98 if _al > 0.5 else 0.0))
			var v := (global_position - _antes) / maxf(dt, 0.001) if _antes.is_finite() and dt > 0.0 else Vector3.ZERO
			_antes = global_position
			v.y = 0.0
			_corre.emitting = v.length() > 1.2 and not _suelto
			if v.length() > 0.1:
				_corre.direction = -v.normalized()
