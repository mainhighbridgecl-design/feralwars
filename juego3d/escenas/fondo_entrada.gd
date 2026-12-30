extends Node3D
## Fondo animado de la pantalla de entrada: una isla flotante de bloques con el campo de batalla de
## Feral Wars (territorio gato a la izquierda, perro a la derecha y la torre de captura al fondo),
## un guerrero de cada bando frente a frente y la cámara que se mece despacio al atardecer.
## Solo usa arte que ya existe: los modelos de arte3d/personajes, los objetos de cubos de
## herramientas/objetos_bloques.json y los materiales del mundo (cubo_mundo, cubo, agua_pantano, voxel).
## No toca la red ni guarda nada; se libera junto con la pantalla de entrada.

const Razas := preload("res://juego3d/jugador/razas.gd")
const RUTA_OBJETOS := "res://herramientas/objetos_bloques.json"

const ANCHO := 17                       # la isla va de -ANCHO a ANCHO en X
const LARGO := 11                       # y de -LARGO a LARGO en Z (la cámara mira hacia -Z)
const ALTO_AGUA := 1.55
const GATO := "gato_maine_coon"         # el guerrero gato del ícono del juego
const PERRO := "perro_rottweiler"       # y el perro de enfrente

const Paisaje = preload("res://juego3d/mundo/paisaje.gd")
const PASTO := Color("759554")
const PASTO_GATO := Color("67976e")
const PASTO_PERRO := Color("819455")
const TIERRA := Color8(128, 88, 56)
const PIEDRA := Color8(122, 120, 128)
const PIEDRA_OSCURA := Color8(92, 90, 100)
const CAMINO := Color8(196, 164, 112)
const AGUA := Color8(64, 150, 170)

const _DIRS := [Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]

var camara: Camera3D
var _reloj := 0.0
var _alturas := {}                      # Vector2i -> altura de la cara de arriba
var _fondos := {}                       # Vector2i -> profundidad de la base de la isla (negativa)
var _ocupado := {}                      # Vector3i -> true (cubo de terreno)
var _agua := {}                         # Vector2i -> true
var _material: ShaderMaterial
var _material_agua: ShaderMaterial
var _material_cubo: ShaderMaterial
var _defs: Dictionary = {}
var _gato: Node3D
var _perro: Node3D
var _modelos_gato: Array[Node3D] = []
var _modelos_perro: Array[Node3D] = []
var _proximo_golpe := 2.5
var _turno_gato := true
var _nubes: Array[Node3D] = []


func _ready() -> void:
	_material = ShaderMaterial.new()
	_material.shader = load("res://juego3d/materiales/cubo_mundo.gdshader")
	_material_cubo = ShaderMaterial.new()
	_material_cubo.shader = load("res://juego3d/materiales/cubo.gdshader")
	_material_agua = ShaderMaterial.new()
	_material_agua.shader = load("res://juego3d/materiales/agua_pantano.gdshader")
	var f := FileAccess.open(RUTA_OBJETOS, FileAccess.READ)
	if f:
		var d = JSON.parse_string(f.get_as_text())
		if d is Dictionary:
			_defs = d
	_armar_ambiente()
	_armar_isla()
	_armar_objetos()
	_armar_guerreros()
	_armar_nubes()
	_armar_chispas()
	camara = Camera3D.new()
	camara.fov = 40.0
	camara.near = 0.3
	camara.far = 300.0
	add_child(camara)
	camara.make_current()
	_mover_camara(0.0)


func _process(delta: float) -> void:
	_reloj += delta
	_mover_camara(_reloj)
	# los guerreros respiran y, cada tanto, uno amaga un golpe
	if _gato:
		_gato.position.y = _altura_en(-7, 3) + sin(_reloj * 2.2) * 0.04
	if _perro:
		_perro.position.y = _altura_en(7, 3) + sin(_reloj * 2.2 + 1.7) * 0.04
	_proximo_golpe -= delta
	if _proximo_golpe <= 0.0:
		_proximo_golpe = randf_range(2.8, 4.5)
		_amagar(_modelos_gato if _turno_gato else _modelos_perro)
		_turno_gato = not _turno_gato
	for n in _nubes:
		n.position.x += delta * float(n.get_meta("vel"))
		if n.position.x > 70.0:
			n.position.x = -70.0


## Vaivén lento de la cámara alrededor del campo de batalla.
func _mover_camara(t: float) -> void:
	# El acceso ocupa el tercio derecho. En tabletas mantenemos a ambos héroes a cuadro.
	var vista := get_viewport().get_visible_rect().size
	var aspecto := vista.x / maxf(1.0, vista.y)
	var alto := 20.7 * maxf(1.0, (16.0 / 9.0) / aspecto)
	var dist := alto / (2.0 * tan(deg_to_rad(camara.fov * 0.5)))
	var ang := sin(t * 0.09) * 0.045
	var foco := Vector3(0.35, 7.05, 3.5)
	camara.h_offset = alto * aspecto * 0.18
	camara.position = foco + Vector3(sin(ang) * dist, 4.0 + sin(t * 0.12) * 0.46, cos(ang) * dist)
	camara.look_at(foco, Vector3.UP)


# ------------------------------------------------------------------ cielo y luz

func _armar_ambiente() -> void:
	var cielo_mat := ShaderMaterial.new()
	cielo_mat.shader = preload("res://juego3d/materiales/cielo_entrada.gdshader")
	var cielo := Sky.new()
	cielo.sky_material = cielo_mat
	var amb := Environment.new()
	amb.background_mode = Environment.BG_SKY
	amb.sky = cielo
	amb.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.ambient_light_color = Color(0.55, 0.58, 0.72)
	amb.ambient_light_energy = 0.56
	amb.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	amb.tonemap_exposure = 1.05
	amb.glow_enabled = true
	amb.glow_intensity = 0.4
	amb.glow_strength = 0.9
	amb.glow_bloom = 0.06
	amb.glow_hdr_threshold = 1.0
	amb.fog_enabled = true
	amb.fog_light_color = Color(0.86, 0.66, 0.56)
	amb.fog_light_energy = 0.8
	amb.fog_sun_scatter = 0.4
	amb.fog_density = 0.003
	amb.fog_sky_affect = 0.0
	amb.adjustment_enabled = true
	amb.adjustment_contrast = 1.06
	amb.adjustment_saturation = 1.0
	var we := WorldEnvironment.new()
	we.environment = amb
	add_child(we)
	var sol := DirectionalLight3D.new()
	sol.light_color = Color(1.0, 0.78, 0.55)
	sol.light_energy = 0.79
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 70.0
	add_child(sol)
	sol.rotation_degrees = Vector3(-38, -35, 0)
	_material_agua.set_shader_parameter("dir_sol", -sol.global_transform.basis.z)


# ------------------------------------------------------------------ la isla

## Altura de cada celda: dos lomas en terrazas (gatos a la izquierda, perros a la derecha),
## un río en el medio y una meseta al fondo para la torre de captura.
func _altura(x: int, z: int) -> int:
	var fx := float(x)
	var fz := float(z)
	var loma_gato := 5.2 - Vector2(fx + 10.5, fz - 0.5).length() * 0.55
	var loma_perro := 5.2 - Vector2(fx - 10.5, fz - 0.5).length() * 0.55
	var meseta := 4.6 - Vector2(fx * 0.7, fz + 7.5).length() * 0.5
	var h := maxf(maxf(loma_gato, loma_perro), maxf(meseta, 1.6))
	h += sin(fx * 0.9 + fz * 0.4) * 0.35
	return clampi(int(round(h)), 1, 6)


## Forma de la isla vista desde arriba: un óvalo con el borde mordido.
func _dentro(x: int, z: int) -> bool:
	var e := Vector2(float(x) / ANCHO, float(z) / LARGO).length()
	var borde := 1.0 + sin(float(x) * 1.3) * 0.05 + cos(float(z) * 1.7) * 0.05
	return e < borde


func _es_rio(x: int, z: int) -> bool:
	return absi(x - int(round(sin(float(z) * 0.35) * 1.2))) <= 1 and z > -5


func _altura_en(x: int, z: int) -> float:
	return float(_alturas.get(Vector2i(x, z), 2))


func _armar_isla() -> void:
	for x in range(-ANCHO - 1, ANCHO + 2):
		for z in range(-LARGO - 1, LARGO + 2):
			if not _dentro(x, z):
				continue
			var c := Vector2i(x, z)
			var h := _altura(x, z)
			if _es_rio(x, z):
				h = 1
				_agua[c] = true
			# la base cuelga más en el centro: isla flotante
			var e := Vector2(float(x) / ANCHO, float(z) / LARGO).length()
			var fondo := -int(round((1.0 - e) * 7.0 + 1.0 + absf(sin(float(x * 3 + z))) * 1.5))
			_alturas[c] = h
			_fondos[c] = fondo
			for y in range(fondo, h):
				_ocupado[Vector3i(x, y, z)] = true
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in _alturas:
		var h: int = _alturas[c]
		var fondo: int = _fondos[c]
		for y in range(fondo, h):
			var p := Vector3i(c.x, y, c.y)
			var col := _color_bloque(c, y, h)
			for d in _DIRS:
				if _ocupado.has(p + d):
					continue
				var colc := col
				if d.y == 1:
					colc = _color_arriba(c)
				var clase := 5 if colc==CAMINO else 0
				if colc in [PASTO,PASTO_GATO,PASTO_PERRO]:
					clase = 4
				_cara(st, Vector3(p), d, colc, clase)
	st.set_material(_material)
	var mi := MeshInstance3D.new()
	mi.name = "Isla"
	mi.mesh = st.commit()
	add_child(mi)
	# agua del río: una lámina un poco más abajo que el pasto, con el shader del pantano
	var sa := SurfaceTool.new()
	sa.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in _agua:
		_cara(sa, Vector3(c.x, ALTO_AGUA - 1.0, c.y), Vector3i(0, 1, 0), AGUA, 1)
		# cascada: donde el río llega al borde de la isla, el agua cae al vacío
		for dir in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if _alturas.has(c + dir):
				continue
			# Separar la cortina de la roca para evitar parpadeos coplanares.
			var abajo := float(_fondos[c]) - 3.0
			var normal := Vector3i(dir.x, 0, dir.y)
			var origen := Vector3(c.x, abajo, c.y) + Vector3(normal) * 0.012
			_cara(sa, origen, normal, AGUA, 1, Vector3(1, ALTO_AGUA - abajo, 1))
	sa.set_material(_material_agua)
	var ma := MeshInstance3D.new()
	ma.name = "Rio"
	ma.mesh = sa.commit()
	ma.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ma)
	_armar_puente()


func _color_arriba(c: Vector2i) -> Color:
	if _agua.has(c):
		return Color8(84, 120, 96)
	# camino de tierra clara que cruza de una loma a la otra por el puente
	if absi(c.y - 2) <= 0 and absi(c.x) < 12:
		return CAMINO
	if c.x < -2:
		return PASTO_GATO
	if c.x > 2:
		return PASTO_PERRO
	return PASTO


func _color_bloque(c: Vector2i, y: int, h: int) -> Color:
	if y >= h - 1 and not _agua.has(c):
		return TIERRA
	if y >= 0:
		return TIERRA.darkened(0.08)
	return PIEDRA if (y + c.x + c.y) % 3 != 0 else PIEDRA_OSCURA


## Un puente de tablas sobre el río, en la línea del camino.
func _armar_puente() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var madera := Color8(150, 102, 60)
	for x in range(-3, 4):
		var p := Vector3(x, 1.9, 1.6)
		for d in _DIRS:
			_cara(st, p, d, madera, 0, Vector3(1, 0.3, 0.8))
	for x in [-3, 3]:
		for z in [1.6, 2.2]:
			for d in _DIRS:
				_cara(st, Vector3(x + 0.35, 2.2, z), d, madera.darkened(0.2), 0, Vector3(0.3, 0.7, 0.2))
	st.set_material(_material)
	var mi := MeshInstance3D.new()
	mi.name = "Puente"
	mi.mesh = st.commit()
	add_child(mi)


## Agrega la cara `d` de un bloque con esquina `o` y tamaño `tam`.
func _cara(st: SurfaceTool, o: Vector3, d: Vector3i, col: Color, clase: int, tam := Vector3.ONE) -> void:
	var a := o
	var b := o + tam
	var q: Array
	match d:
		Vector3i(0, 1, 0):
			q = [Vector3(a.x, b.y, a.z), Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
		Vector3i(0, -1, 0):
			q = [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z)]
		Vector3i(1, 0, 0):
			q = [Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(b.x, a.y, b.z), Vector3(b.x, a.y, a.z)]
		Vector3i(-1, 0, 0):
			q = [Vector3(a.x, b.y, b.z), Vector3(a.x, b.y, a.z), Vector3(a.x, a.y, a.z), Vector3(a.x, a.y, b.z)]
		Vector3i(0, 0, 1):
			q = [Vector3(a.x, b.y, b.z), Vector3(b.x, b.y, b.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z)]
		_:
			q = [Vector3(b.x, b.y, a.z), Vector3(a.x, b.y, a.z), Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z)]
	var uv := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
	var n := Vector3(d)
	if (q[1] - q[0]).cross(q[2] - q[0]).dot(n) > 0.0:
		q = [q[0], q[3], q[2], q[1]]
		uv = [uv[0], uv[3], uv[2], uv[1]]
	var contacto := 0
	if d.y == 1 and tam == Vector3.ONE:
		var dirs := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]
		for j in 4:
			var v: Vector2i = Vector2i(int(o.x), int(o.z)) + dirs[j]
			if float(_alturas.get(v, -100)) > b.y and not _agua.has(v):
				contacto |= 16 | (1 << j)
	for i in [0, 1, 2, 0, 2, 3]:
		st.set_normal(n)
		st.set_color(col)
		st.set_uv(uv[i])
		st.set_uv2(Vector2(clase, contacto))
		st.add_vertex(q[i])


# ------------------------------------------------------------------ objetos de cubos

func _armar_objetos() -> void:
	# fondo: la torre de captura que ambos bandos se disputan
	_objeto("torre_captura", 0, -8, 0.0)
	# territorio gato
	_objeto("casa_gatuna_roja", -12, -4, 0.0)
	_objeto("casa_gatuna_naranja", -5, -6, 90.0)
	_objeto("farol", -4, 1, 0.0)
	# territorio perro
	_objeto("carpa_perruna", 12, -4, 0.0)
	_objeto("carpa_perruna", 5, -6, 90.0)
	for z in range(-2, 5, 2):
		_objeto("empalizada_hueso", 4, z, 0.0)
	_objeto("farol", 4, 6, 0.0)
	# arboledas y detalles
	var arboles := [["arbol_roble", -15, 1], ["arbol_pino", -13, -7], ["arbol_abedul", -15, 5], ["arbol_roble", -3, -9],
		["arbol_pino", 15, 1], ["arbol_roble", 13, -7], ["arbol_abedul", 15, 5], ["arbol_pino", 3, -9],
		["arbol_pino", -16, -3], ["arbol_abedul", 16, -3], ["arbol_roble", -6, -2], ["arbol_roble", 7, -1]]
	for a in arboles:
		_objeto(a[0], a[1], a[2], 0.0)
	for r in [[-6, 7], [6, 7], [-14, 4], [14, 4], [-2, -3], [2, -4]]:
		_objeto("roca", r[0], r[1], 0.0)
	for r in [[-10, 3], [10, 3], [-7, -3], [7, -3], [-1, 8], [1, 9]]:
		_objeto("arbusto", r[0], r[1], 0.0)
	_objeto("cofre", -9, 0, 0.0)


func _objeto(tipo: String, x: int, z: int, giro: float) -> void:
	if not _defs.has(tipo):
		return
	var c := Vector2i(x, z)
	if not _alturas.has(c) or _agua.has(c):
		return
	if tipo.begins_with("arbol_") or tipo.begins_with("casa_") or tipo in ["carpa_perruna","torre_captura"]:
		var piezas := Paisaje.new()
		piezas.position = Vector3(x+0.5,_altura_en(x,z),z+0.5)
		piezas.rotation_degrees.y = giro
		if tipo.begins_with("arbol_"):
			piezas.plantar(Vector3.ZERO,"entrada",x<0,6,false)
			piezas.scale = Vector3.ONE*0.77
		elif tipo=="torre_captura":
			piezas.sitio("torre","ffcd78")
		else:
			piezas._paleta(x<0)
			piezas._casa(false)
			piezas.scale = Vector3.ONE*0.65
		piezas.terminar(self)
		return
	var malla := _malla_objeto(tipo)
	var r := float(int(_defs[tipo].get("huella", 1)) / 2)
	var base := Node3D.new()
	base.position = Vector3(x + 0.5, _altura_en(x, z), z + 0.5)
	base.rotation_degrees.y = giro
	add_child(base)
	var mi := MeshInstance3D.new()
	mi.mesh = malla
	mi.position = Vector3(-r - 0.5, 0, -r - 0.5)
	base.add_child(mi)
	if tipo == "farol":
		var luz := OmniLight3D.new()
		luz.position.y = maxf(0.5,malla.get_aabb().end.y-0.45)
		luz.light_color = Color("ffae53")
		luz.light_energy = 3.2
		luz.omni_range = 5.5
		luz.shadow_enabled = false
		base.add_child(luz)


## Igual que mundo3d.gd: un cubo de 1×1×1 por entrada [x, y, z, color_lado, color_arriba].
func _malla_objeto(t: String) -> ArrayMesh:
	var cubos: Array = _defs[t]["cubos"]
	var ocupado := {}
	for c in cubos:
		ocupado[Vector3i(int(c[0]), int(c[1]), int(c[2]))] = true
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for c in cubos:
		var p := Vector3i(int(c[0]), int(c[1]), int(c[2]))
		var lado := Color8(int(c[3][0]), int(c[3][1]), int(c[3][2]))
		var arriba := Color8(int(c[4][0]), int(c[4][1]), int(c[4][2]))
		for d in _DIRS:
			if d.y == -1 or ocupado.has(p + d):
				continue
			_cara(st, Vector3(p), d, arriba if d.y == 1 else lado, 0)
	st.set_material(_material_cubo)
	return st.commit()


# ------------------------------------------------------------------ guerreros

func _armar_guerreros() -> void:
	_gato = Node3D.new()
	_gato.name = "Gato"
	add_child(_gato)
	_gato.position = Vector3(-6.5, _altura_en(-7, 3), 3.5)
	_modelos_gato = Razas.cargar_modelos(GATO, _gato)
	_perro = Node3D.new()
	_perro.name = "Perro"
	add_child(_perro)
	_perro.position = Vector3(7.5, _altura_en(7, 3), 3.5)
	_modelos_perro = Razas.cargar_modelos(PERRO, _perro)
	_gato.scale = Vector3.ONE * 3.08
	_perro.scale = Vector3.ONE * 3.85
	# frente a frente, un poco girados hacia la cámara
	_gato.look_at(Vector3(5, _gato.position.y, 19), Vector3.UP, true)
	_perro.look_at(Vector3(-5, _perro.position.y, 19), Vector3.UP, true)


## Muestra un cuadro de los modelos y oculta los demás.
func _cuadro(modelos: Array[Node3D], i: int) -> void:
	for k in modelos.size():
		modelos[k].visible = k == i


## Un amago de ataque: preparación, golpe y vuelta a quieto.
func _amagar(modelos: Array[Node3D]) -> void:
	if modelos.size() <= Razas.CUADRO_ATAQUE2:
		return
	_cuadro(modelos, Razas.CUADRO_ATAQUE1)
	await get_tree().create_timer(0.22).timeout
	if not is_inside_tree():
		return
	_cuadro(modelos, Razas.CUADRO_ATAQUE2)
	await get_tree().create_timer(0.3).timeout
	if not is_inside_tree():
		return
	_cuadro(modelos, 0)


# ------------------------------------------------------------------ nubes y chispas

## Nubes de bloques blancos que cruzan el cielo despacio.
func _armar_nubes() -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.85, 0.46, 0.4)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var caja := BoxMesh.new()
	caja.size = Vector3(1, 1, 1)
	caja.material = mat
	var semilla := RandomNumberGenerator.new()
	semilla.seed = 7
	for i in 7:
		var nube := Node3D.new()
		nube.position = Vector3(semilla.randf_range(-60, 60), semilla.randf_range(9, 13), semilla.randf_range(-45, -20))
		nube.set_meta("vel", semilla.randf_range(0.5, 1.2))
		add_child(nube)
		var n := semilla.randi_range(4, 7)
		for k in n:
			var b := MeshInstance3D.new()
			b.mesh = caja
			b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var s := semilla.randf_range(2.0, 3.6)
			b.scale = Vector3(s * 1.4, s * 0.32, s)
			b.position = Vector3(k * 2.2 - n * 1.1, semilla.randf_range(-0.4, 0.6), semilla.randf_range(-0.8, 0.8))
			nube.add_child(b)
		_nubes.append(nube)


## Chispas cálidas que suben desde la isla (brasas de la batalla y luciérnagas).
func _armar_chispas() -> void:
	var p := CPUParticles3D.new()
	p.amount = 115
	p.lifetime = 7.0
	p.preprocess = 7.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(18, 1, 10)
	p.position = Vector3(0, 3, 2)
	p.direction = Vector3(0, 1, 0)
	p.spread = 25.0
	p.gravity = Vector3(0, 0.15, 0)
	p.initial_velocity_min = 0.3
	p.initial_velocity_max = 0.8
	p.scale_amount_min = 0.06
	p.scale_amount_max = 0.14
	var curva := Curve.new()
	curva.add_point(Vector2(0, 0))
	curva.add_point(Vector2(0.2, 1))
	curva.add_point(Vector2(0.8, 1))
	curva.add_point(Vector2(1, 0))
	p.scale_amount_curve = curva
	var caja := BoxMesh.new()
	caja.size = Vector3.ONE
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.6, 1.15, 0.55)
	caja.material = mat
	p.mesh = caja
	add_child(p)
