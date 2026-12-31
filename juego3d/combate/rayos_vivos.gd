extends MeshInstance3D
## Relámpagos, arcos de corriente y grietas encendidas. Todos los de un monstruo van en una sola malla, que se rehace 24 veces por segundo: así cada
## chispa salta de verdad y dibujarlos cuesta una sola vez. Son tiras quebradas que miran a la cámara (juego3d/materiales/rayo_vivo.gdshader).
##     var r := Rayos.new(Color.WHITE, tope)            tope: cuántos pedazos de tira como mucho (según la calidad)
##     padre.add_child(r)
##     r.poner(0.3, false, func(q, f): q.rayo(a, b, 0.08, AZUL))        f: 1 recién sale, 0 se apaga
## El que lo crea lo borra: con terminar() deja de recibir y se va cuando se apaga el último.

const PINTA := preload("res://juego3d/materiales/rayo_vivo.gdshader")
const CADA := 1.0 / 24.0

var ojo := Vector3(0, 5, 10)
var _tope := 600
var _van: Array = []                 # [cuándo termina, cuánto dura, qué dibuja, si queda]
var _t := 0.0
var _falta := 0.0
var _acaba := false
var _malla := ArrayMesh.new()
var _v := PackedVector3Array()
var _c := PackedColorArray()
var _u := PackedVector2Array()


func _init(nucleo: Color, tope: int) -> void:
	_tope = tope
	var m := ShaderMaterial.new()
	m.shader = PINTA
	m.set_shader_parameter("nucleo", nucleo)
	material_override = m
	mesh = _malla
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	extra_cull_margin = 2.0
	process_priority = 130               # después de que se movieron los huesos y la cámara


func _ready() -> void:
	global_transform = Transform3D.IDENTITY


## pinta: Callable(rayos, f). Se la llama 24 veces por segundo mientras dure. queda: ya salió de él, y sigue aunque le corten el ataque.
func poner(dura: float, queda: bool, pinta: Callable) -> void:
	if not _acaba and dura > 0.0:
		_van.append([_t + dura, dura, pinta, queda])
		_falta = 0.0


## Terminó el ataque, o se lo cortaron: se apaga lo que tenía encima.
func cortar() -> void:
	_van = _van.filter(func(q: Array) -> bool: return bool(q[3]))


func terminar() -> void:
	_acaba = true


func _process(dt: float) -> void:
	_t += dt
	for i in range(_van.size() - 1, -1, -1):
		if _t >= float(_van[i][0]) or not (_van[i][2] as Callable).is_valid():
			_van.remove_at(i)
	if _van.is_empty():
		if _malla.get_surface_count() > 0:
			_malla.clear_surfaces()
		if _acaba:
			queue_free()
		return
	_falta -= dt
	if _falta > 0.0:
		return
	_falta = CADA
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		ojo = cam.global_position
	_v.clear()
	_c.clear()
	_u.clear()
	for q in _van.duplicate():
		(q[2] as Callable).call(self, clampf((float(q[0]) - _t) / float(q[1]), 0.0, 1.0))
	_malla.clear_surfaces()
	if _v.is_empty():
		return
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = _v
	a[Mesh.ARRAY_COLOR] = _c
	a[Mesh.ARRAY_TEX_UV] = _u
	_malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)


# ------------------------------------------------------------------ lo que se dibuja (medidas en bloques; ancho: del centro al borde del halo)

## Una línea de puntos. punta: cuánto le queda de ancho al final. piso: acostada en el suelo, en vez de mirar a la cámara.
func linea(p: PackedVector3Array, ancho: float, color: Color, punta := 0.35, piso := false) -> void:
	var n := p.size()
	if n < 2 or color.a <= 0.01 or _v.size() / 6 + n > _tope:
		return
	var a0 := Vector3.ZERO
	var b0 := Vector3.ZERO
	for i in n:
		var d := p[mini(i + 1, n - 1)] - p[maxi(i - 1, 0)]
		var lado := d.cross(Vector3.UP if piso else ojo - p[i])
		if lado.length_squared() < 0.0000001:
			lado = Vector3.RIGHT
		lado = lado.normalized() * ancho * lerpf(1.0, punta, float(i) / float(n - 1))
		var a := p[i] - lado
		var b := p[i] + lado
		if i > 0:
			_v.append(a0)
			_v.append(b0)
			_v.append(a)
			_v.append(b0)
			_v.append(b)
			_v.append(a)
			for k in 6:
				_c.append(color)
			_u.append(Vector2(0, 0))
			_u.append(Vector2(0, 1))
			_u.append(Vector2(1, 0))
			_u.append(Vector2(0, 1))
			_u.append(Vector2(1, 1))
			_u.append(Vector2(1, 0))
		a0 = a
		b0 = b


## Parte una recta en pedazos torcidos. ch: cuánto se aparta, en partes de su largo.
static func quiebra(a: Vector3, b: Vector3, ch := 0.12, veces := 4) -> PackedVector3Array:
	var p := PackedVector3Array([a, b])
	var amp := a.distance_to(b) * ch
	for _k in veces:
		var q := PackedVector3Array()
		for i in p.size() - 1:
			q.append(p[i])
			q.append((p[i] + p[i + 1]) * 0.5 + _al_azar() * amp)
		q.append(p[p.size() - 1])
		p = q
		amp *= 0.52
	return p


static func _al_azar() -> Vector3:
	return Vector3(randfn(0.0, 0.6), randfn(0.0, 0.6), randfn(0.0, 0.6))


## Un relámpago de a hasta b, con ramas que se le escapan.
func rayo(a: Vector3, b: Vector3, ancho: float, color: Color, ramas := 3, ch := 0.12, piso := false) -> void:
	var largo := a.distance_to(b)
	if largo < 0.02:
		return
	var p := quiebra(a, b, ch, 5 if largo > 5.0 else 4 if largo > 1.5 else 3)
	if piso:
		for i in p.size():
			p[i].y = a.y
	linea(p, ancho, color, 0.55, piso)
	var d := (b - a) / largo
	for _k in ramas:
		var i := randi_range(1, p.size() - 2)
		var va := (d * 0.6 + _al_azar()).normalized() * largo * randf_range(0.12, 0.30)
		if piso:
			va.y = 0.0
		linea(quiebra(p[i], p[i] + va, 0.18, 2), ancho * 0.5, Color(color, color.a * 0.8), 0.1, piso)


## Un arco de corriente alrededor de un punto: lo que envuelve un puño o una pierna.
func arco(c: Vector3, r: float, ancho: float, color: Color) -> void:
	var d := _al_azar().normalized()
	var x := d.cross(Vector3(0.3, 1.0, 0.2)).normalized()
	var y := d.cross(x)
	var g := randf() * TAU
	var abre := randf_range(2.0, 5.0)
	var p := PackedVector3Array()
	for i in 8:
		var h := g + abre * i / 7.0
		p.append(c + (x * cos(h) + y * sin(h)) * r * randf_range(0.82, 1.18))
	linea(p, ancho, color, 0.25)
