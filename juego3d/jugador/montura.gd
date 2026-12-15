extends Node3D
## Montura bajo el modelo de un personaje (jugador local, otros jugadores): sus cuadros de vóxeles
## (arte3d/monturas/<id>/{quieto,camina1,camina2}.glb y, las que vuelan, vuela.glb; herramientas/monturas.py),
## el trote y la vida que tiene aunque esté quieta: respira, parpadea, mueve una oreja, la otra o las dos, mira
## a los lados, mueve la cola y cada tanto hace su ruido. Cada .glb trae la montura en partes con su punto de
## giro (cuerpo > cabeza > orejas y párpados; cola; alas: herramientas/monturas_vivas.py).
## Las que vuelan aletean mientras se sube (salto mantenido) y planean con las alas quietas al soltarlo.
## El origen del modelo es el centro de la silla, a la altura del suelo: el jinete va en `asiento`.
## Las reglas de montar y desmontar están en jugador3d.gd (montar / desmontar).

const Son := preload("res://juego3d/audio/son.gd")

const CUADROS := ["quieto", "camina1", "camina2", "vuela"]   # vuela solo en las que vuelan
const VUELA := 3
const TIEMPO_PASO := 0.12          # trota más rápido de lo que camina el personaje (0,16 s)
const ALETEOS_POR_SEGUNDO := 2.3
const CAMBIO_ALETEO := 3.0         # qué tan rápido pasa de aletear a planear (y al revés)
const PARPADEO := 0.13             # segundos con los ojos cerrados
const MOVIDA_OREJA := 0.32         # segundos que dura un movimiento de oreja
const RUIDO_CADA := Vector2(9.0, 18.0)    # segundos entre un ruido y otro (al azar)

## Las monturas son las mismas para todas las razas y los dos bandos: juego/datos/forja.json "monturas"
## (herramientas/forja.py): id, nombre, nivel para montarla, velocidad (multiplica la del personaje),
## silla (bloques que sube el jinete), receta (materiales de montura que sueltan los jefes) y texto.
static var _datos := {}

var id := ""
## 0 planea (alas quietas, extendidas) .. 1 aletea (sube). Lo usan las pruebas y los efectos.
var aleteo := 0.0
## Dónde va sentado el jinete, en el espacio de la montura: sube y baja con la respiración y el aleteo y se
## inclina con ella al subir o planear (sin escala).
var asiento := Transform3D.IDENTITY

var _cuadros: Array[Node3D] = []
var _partes: Array[Dictionary] = []     # por cuadro: nombre -> Node3D
var _reposo: Array[Dictionary] = []     # por cuadro: nombre -> Transform3D de reposo
var _activo := 0
var _t := 0.0
var _paso := 0
var _calidad := 0
var _rng := RandomNumberGenerator.new()
# vida
var _reloj := 0.0                       # tiempo que lleva viva (respiración, cola)
var _t_parpadeo := 2.0
var _cerrado := 0.0                     # > 0: ojos cerrados todavía tanto tiempo
var _doble := false
var _t_oreja := 1.5
var _oreja := -1.0                      # 0..1 mientras se mueve una oreja; < 0 quietas
var _cual_oreja := 0                    # 0 la izquierda, 1 la derecha, 2 las dos
var _t_mirada := 3.0
var _mirada := 0.0
var _mirada_meta := 0.0
var _t_ruido := 1.0                     # la primera vez, al subirse
# vuelo
var _fase_ala := 0.0
var _estelas: Array[CPUParticles3D] = []


static func datos(m: String) -> Dictionary:
	if _datos.is_empty():
		for d in Progresion.forja().get("monturas", []):
			_datos[str(d["id"])] = d
	return _datos.get(m, {})


## Todas, en el orden de forja.json (de la primera a la más rápida).
static func todas() -> Array:
	return Progresion.forja().get("monturas", [])


static func existe(m: String) -> bool:
	return not datos(m).is_empty()


static func nombre(m: String) -> String:
	return str(datos(m).get("nombre", m))


static func velocidad(m: String) -> float:
	return float(datos(m).get("velocidad", 1.0))


static func silla(m: String) -> float:
	return float(datos(m).get("silla", 0.0))


## Las que vuelan (forja.json "vuela"): el salto despega y se sube manteniéndolo (jugador3d.gd, vuelo).
static func vuela(m: String) -> bool:
	return bool(datos(m).get("vuela", false))


## Las especiales (regalos) usan el modelo de otra montura (forja.json "modelo").
static func modelo(m: String) -> String:
	return str(datos(m).get("modelo", m))


static func nivel(m: String) -> int:
	return int(datos(m).get("nivel", 1))


## Carga los cuadros de la montura `m` como hijos de este nodo. `material`: el compartido de los otros jugadores.
func cargar(m: String, material: ShaderMaterial = null) -> void:
	id = m
	for c in _cuadros:
		c.queue_free()
	_cuadros.clear()
	_partes.clear()
	_reposo.clear()
	_estelas.clear()
	_rng.randomize()
	_t_parpadeo = _rng.randf_range(1.0, 4.0)
	_t_oreja = _rng.randf_range(0.8, 3.0)
	_t_ruido = _rng.randf_range(0.3, 1.2)
	if material == null:
		material = ShaderMaterial.new()
		material.shader = load("res://juego3d/materiales/voxel.gdshader")
	for cuadro in CUADROS:
		var ruta := "res://arte3d/monturas/%s/%s.glb" % [modelo(m), cuadro]
		if not ResourceLoader.exists(ruta):
			continue                                 # no vuela: solo quieto, camina1, camina2
		var n: Node3D = (load(ruta) as PackedScene).instantiate()
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = material
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		var partes := {}
		var reposo := {}
		for p in n.find_children("*", "Node3D", true, false):
			partes[str(p.name)] = p
			reposo[str(p.name)] = (p as Node3D).transform
		if partes.has("parpados"):
			partes["parpados"].visible = false
		n.visible = cuadro == "quieto"
		add_child(n)
		_cuadros.append(n)
		_partes.append(partes)
		_reposo.append(reposo)
	if _cuadros.size() > VUELA:
		for lado in ["a", "b"]:
			var punta: Node3D = _partes[VUELA].get("punta_" + lado)
			if punta != null:
				var e := _estela()
				punta.add_child(e)
				_estelas.append(e)
	_actualizar_asiento(Transform3D.IDENTITY)


## Las partes del cuadro que se ve ahora (cuerpo, cabeza, oreja_a, oreja_b, parpados, cola; el dragón también
## cola_punta y ala_a, ala_b y, volando, ala_a_punta, ala_b_punta): para las pruebas.
func partes() -> Dictionary:
	return _partes[_activo] if _activo < _partes.size() else {}


## Trota (camina1 / camina2) mientras `anda`; quieta si no. Devuelve si dio un paso (para el sonido).
## `en_vuelo`: alas abiertas, sin pasos; `subiendo`: aletea (si no, planea).
func animar(anda: bool, delta: float, en_vuelo := false, subiendo := false) -> bool:
	var paso_dado := false
	var activo := 0
	if en_vuelo and _cuadros.size() > VUELA:
		activo = VUELA
		_t = 0.0
		_paso = 0
	else:
		if anda:
			_t += delta
			if _t >= TIEMPO_PASO:
				_t = 0.0
				_paso = 1 - _paso
				paso_dado = _paso == 0
		else:
			_t = 0.0
			_paso = 0
		activo = 0 if not anda else (1 if _paso == 0 else 2)
	if activo != _activo and activo < _cuadros.size():
		_activo = activo
		for i in _cuadros.size():
			_cuadros[i].visible = i == activo
	_vivir(delta, anda, activo == VUELA, subiendo)
	return paso_dado


## Calidad visual (CalidadAuto): sombras solo en 0 y 1, como el personaje; estelas de las alas hasta 1.
func poner_calidad_visual(nivel: int) -> void:
	_calidad = nivel
	for raiz in _cuadros:
		for mi in raiz.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if nivel < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var mat := (mi as MeshInstance3D).material_override as ShaderMaterial
			if mat != null:
				mat.set_shader_parameter("calidad", nivel)


# ------------------------------------------------------------------ vida

func _vivir(delta: float, anda: bool, volando: bool, subiendo: bool) -> void:
	if _activo >= _partes.size():
		return
	_reloj += delta
	var p: Dictionary = _partes[_activo]
	var r: Dictionary = _reposo[_activo]
	var raiz := _cuadros[_activo]
	# respiración: el lomo se infla un poco (más rápido trotando)
	var resp := sin(_reloj * (3.2 if anda else 1.9))
	var cuerpo := Transform3D(Basis.IDENTITY.scaled(Vector3(1.0 + 0.008 * resp, 1.0 + 0.014 * resp, 1.0)), Vector3.ZERO)
	# parpadeo (a veces doble)
	_t_parpadeo -= delta
	if _t_parpadeo <= 0.0:
		_cerrado = PARPADEO
		_doble = _rng.randf() < 0.2 and not _doble
		_t_parpadeo = 0.28 if _doble else _rng.randf_range(2.5, 6.0)
	_cerrado -= delta
	if p.has("parpados"):
		p["parpados"].visible = _cerrado > 0.0
	# orejas: cada tanto se mueve una, la otra o las dos (hacia atrás y afuera)
	_t_oreja -= delta
	if _t_oreja <= 0.0 and _oreja < 0.0:
		_oreja = 0.0
		var dado := _rng.randf()
		_cual_oreja = 0 if dado < 0.38 else (1 if dado < 0.76 else 2)
		_t_oreja = _rng.randf_range(1.2, 4.5)
	var oreja_mov := 0.0
	if _oreja >= 0.0:
		_oreja += delta / MOVIDA_OREJA
		oreja_mov = sin(PI * minf(_oreja, 1.0))
		if _oreja >= 1.0:
			_oreja = -1.0
	for i in 2:
		var n: String = "oreja_" + ["a", "b"][i]
		if not p.has(n):
			continue
		var mueve := oreja_mov if (_cual_oreja == i or _cual_oreja == 2) else 0.0
		var lado := 1.0 if i == 0 else -1.0
		var vaiven := 0.04 * sin(_reloj * 1.3 + i * 2.0)
		p[n].transform = r[n] * Transform3D(Basis.from_euler(Vector3(-0.55 * mueve + vaiven, 0.0, lado * 0.32 * mueve)), Vector3.ZERO)
	# cabeza: mira a un lado y al otro cada tanto, y cabecea apenas con la respiración
	_t_mirada -= delta
	if _t_mirada <= 0.0:
		_mirada_meta = 0.0 if _rng.randf() < 0.4 else _rng.randf_range(-0.32, 0.32)
		_t_mirada = _rng.randf_range(2.0, 5.0)
	if anda or volando:
		_mirada_meta = 0.0
	_mirada = lerpf(_mirada, _mirada_meta, 1.0 - exp(-3.0 * delta))
	if p.has("cabeza"):
		var cabeceo := 0.025 * sin(_reloj * 1.9 - 0.6) + (0.06 if volando and subiendo else 0.0)
		p["cabeza"].transform = r["cabeza"] * Transform3D(Basis.from_euler(Vector3(cabeceo, _mirada, -0.25 * _mirada * 0.3)), Vector3.ZERO)
	_mover_cola(p, r, anda, volando)
	# su ruido, cada tanto (y al subirse)
	_t_ruido -= delta
	if _t_ruido <= 0.0:
		_t_ruido = _rng.randf_range(RUIDO_CADA.x, RUIDO_CADA.y)
		if is_inside_tree():
			Son.ef("montura_" + _especie(), global_position + Vector3(0, 0.8, 0), -2.0)
	var postura := Transform3D.IDENTITY
	if volando:
		postura = _volar(p, r, delta, subiendo)
	else:
		aleteo = 0.0
		_alas_plegadas(p, r, anda)
		for e in _estelas:
			e.emitting = false
	if p.has("cuerpo"):
		p["cuerpo"].transform = r["cuerpo"] * cuerpo
	raiz.transform = postura
	_actualizar_asiento(postura * Transform3D(Basis.IDENTITY, Vector3(0, 0.014 * resp * silla(id) * 0.5, 0)))


func _especie() -> String:
	var m := modelo(id)
	for e in ["lince", "lobo", "jabali", "dragon"]:
		if m.begins_with(e):
			return e
	return "lince"


## La cola de cada una: el lince la sacude de punta, el lobo la menea, el jabalí la agita a ratos y el dragón
## la ondula despacio (la punta va detrás).
func _mover_cola(p: Dictionary, r: Dictionary, anda: bool, volando: bool) -> void:
	if not p.has("cola"):
		return
	var t := _reloj
	var giro := Vector3.ZERO
	match _especie():
		"lince":
			giro = Vector3(0.10 * sin(t * 1.1), 0.20 * sin(t * 1.6) + 0.08 * sin(t * 4.3), 0.0)
		"lobo":
			giro = Vector3(0.05 * sin(t * 0.8), (0.30 if not anda else 0.15) * sin(t * 2.6), 0.0)
		"jabali":
			var ganas := pow(maxf(0.0, sin(t * 0.7)), 6.0)
			giro = Vector3(0.0, 0.45 * ganas * sin(t * 11.0), 0.0)
		"dragon":
			var a := 0.07 if volando else 0.16
			giro = Vector3(0.04 * sin(t * 0.7), a * sin(t * 0.9), 0.0)
	p["cola"].transform = r["cola"] * Transform3D(Basis.from_euler(giro), Vector3.ZERO)
	if p.has("cola_punta"):
		var a2 := 0.10 if volando else 0.24
		p["cola_punta"].transform = r["cola_punta"] * Transform3D(Basis.from_euler(Vector3(0.05 * sin(t * 0.7 - 0.8), a2 * sin(t * 0.9 - 1.1), 0.0)), Vector3.ZERO)


## En tierra, las alas plegadas apenas se acomodan con la respiración y se sacuden un poco al trotar.
func _alas_plegadas(p: Dictionary, r: Dictionary, anda: bool) -> void:
	for i in 2:
		var n: String = "ala_" + ["a", "b"][i]
		if not p.has(n):
			continue
		var lado := 1.0 if i == 0 else -1.0
		var abre := 0.03 * sin(_reloj * 1.9) + (0.05 * sin(_reloj * 26.0) if anda else 0.0)
		p[n].transform = r[n] * Transform3D(Basis.from_euler(Vector3(0.0, 0.0, -lado * abre)), Vector3.ZERO)


## Volando: aletea mientras sube y planea al soltar. Devuelve la postura del cuerpo (sube y baja con cada
## aletazo, se levanta de nariz al subir y la baja un poco al planear), girada en el asiento.
func _volar(p: Dictionary, r: Dictionary, delta: float, subiendo: bool) -> Transform3D:
	aleteo = move_toward(aleteo, 1.0 if subiendo else 0.0, delta * CAMBIO_ALETEO)
	var antes := sin(_fase_ala)
	if aleteo > 0.01:
		_fase_ala = fmod(_fase_ala + delta * TAU * ALETEOS_POR_SEGUNDO * (0.6 + 0.4 * aleteo), TAU)
	elif sin(_fase_ala) < 0.98:
		_fase_ala = fmod(_fase_ala + delta * TAU * 0.6, TAU)          # termina de subir las alas y queda
	var s := sin(_fase_ala)
	if antes >= 0.0 and s < 0.0 and aleteo > 0.5 and is_inside_tree():
		Son.ef("aleteo", global_position + Vector3(0, 1.0, 0), -1.0)   # cada aletazo hacia abajo
	var a := aleteo
	var planeo := 1.0 - a
	var brazo := a * (0.18 + 0.62 * s) + planeo * (0.10 + 0.025 * sin(_reloj * 1.4))
	var mano := a * (0.38 * sin(_fase_ala - 0.9)) + planeo * (-0.06 + 0.02 * sin(_reloj * 1.4 - 0.7))
	var barrido := a * 0.12 * cos(_fase_ala)          # al bajar el ala va un poco hacia adelante
	for i in 2:
		var lado := 1.0 if i == 0 else -1.0
		var n: String = "ala_" + ["a", "b"][i]
		if p.has(n):
			p[n].transform = r[n] * Transform3D(Basis.from_euler(Vector3(0.0, lado * barrido, -lado * brazo)), Vector3.ZERO)
		if p.has(n + "_punta"):
			p[n + "_punta"].transform = r[n + "_punta"] * Transform3D(Basis.from_euler(Vector3(0.0, 0.0, -lado * mano)), Vector3.ZERO)
	for e in _estelas:
		e.emitting = _calidad <= 1
	var alto := silla(id)
	var vaiven := 0.045 * a * sin(_fase_ala + 0.7) + 0.02 * planeo * sin(_reloj * 1.1)
	var nariz := -0.12 * a + 0.07 * planeo
	var balanceo := 0.03 * planeo * sin(_reloj * 0.8)
	var giro := Basis.from_euler(Vector3(nariz, 0.0, balanceo))
	var centro := Vector3(0, alto, 0)
	return Transform3D(giro, centro + Vector3(0, vaiven, 0) - giro * centro)


func _actualizar_asiento(postura: Transform3D) -> void:
	var b := postura.basis.orthonormalized()
	asiento = Transform3D(b, postura * Vector3(0, silla(id), 0))


## Estela de chispas verdes y doradas que dejan las puntas de las alas al volar.
func _estela() -> CPUParticles3D:
	var e := CPUParticles3D.new()
	e.name = "Estela"
	e.amount = 24
	e.lifetime = 0.7
	e.local_coords = false
	e.emitting = false
	e.direction = Vector3(0, -0.2, -1)
	e.spread = 25.0
	e.initial_velocity_min = 0.1
	e.initial_velocity_max = 0.4
	e.gravity = Vector3(0, -0.3, 0)
	e.scale_amount_min = 0.5
	e.scale_amount_max = 1.0
	var curva := Curve.new()
	curva.add_point(Vector2(0, 1))
	curva.add_point(Vector2(1, 0))
	e.scale_amount_curve = curva
	var g := Gradient.new()
	g.set_color(0, Color(0.6, 1.0, 0.75, 0.9))
	g.set_color(1, Color(1.0, 0.85, 0.35, 0.0))
	e.color_ramp = g
	var q := QuadMesh.new()
	q.size = Vector2(0.07, 0.07)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.billboard_keep_scale = true
	q.material = mat
	e.mesh = q
	return e
