extends Node3D
## El dragón de la ulti del Tigre (de fuego) y de la Pantera (de rayo). Sale de la mano, barre su camino en espiral, sube, ruge y cae de cabeza donde se
## le diga. El modelo no trae animaciones: acá se le pone cada hueso sobre el camino, cuadro por cuadro. Es el mismo camino del video
## (herramientas/muay_thai_ulti.py: CAMINO, SUBE, ARRIBA y CAE tienen que ser iguales).
##     var d := Dragon.new()
##     padre.add_child(d)
##     d.lanzar(true, base, sale, escala, lado)      base: dónde está parado el que lo suelta y hacia dónde mira (x su izquierda, z su frente)
##     d.caer_en(p)                                  hasta que empieza a bajar se le puede cambiar el lugar
##     d.paso(t)                                     segundos desde que salió; false = ya terminó

const MODELO := "res://arte3d/monstruos/tigre_muay_thai/dragon.glb"
const PINTA := preload("res://juego3d/materiales/dragon_ulti.gdshader")
const HALO := preload("res://juego3d/materiales/dragon_halo.gdshader")
const CAMINO := [Vector3(0, 0, 0), Vector3(0.10, 0.12, 1.0), Vector3(0.98, 0.42, 2.5), Vector3(-0.10, 1.02, 3.9), Vector3(-1.02, 0.10, 5.3), Vector3(0.05, -0.12, 6.7),
	Vector3(1.00, 0.62, 8.1), Vector3(0.10, 1.75, 9.6), Vector3(-1.05, 3.3, 10.7), Vector3(-1.5, 5.2, 10.4), Vector3(-0.85, 6.6, 8.9), Vector3(0.45, 6.8, 7.4),
	Vector3(1.0, 5.7, 6.2), Vector3(0.45, 3.4, 5.65), Vector3(0, 0.7, 5.45), Vector3(0, -2, 5.45), Vector3(0, -6, 5.45), Vector3(0, -24, 5.45)]
const SUBE := 0.85                   # segundos desde que sale: deja el piso
const RUGE := 1.45
const ARRIBA := 1.78                 # está arriba del todo
const CAE := 2.20                    # toca el piso
const FIN := 2.82                    # se terminó de meter
const K := 1.24                      # su tamaño, sobre el del que lo suelta
const LARGO := 11.6                  # del cuello a la cola (medidas del modelo)
const HUESO := 0.5                   # cada cuánto trae un hueso
const NUCA := -0.30
const RAS := 0.92                    # a esta altura, por lo menos, barre el camino
const TROZOS := 20                   # en cuántos pedazos se parte cada tramo del camino
const PASO := 0.25

var _escala := 1.0
var _base := Transform3D.IDENTITY
var _sale := Vector3(0, 1.2, 1.4)
var _lado := 1.0
var _corre := Vector3.ZERO           # del lugar donde caería solo al lugar donde tiene que caer
var _piso_y := 0.0                   # el suelo donde cae
var _esq: Skeleton3D = null
var _huesos := PackedInt32Array()
var _boca := -1
var _mats: Array[ShaderMaterial] = []

var _p := PackedVector3Array()       # el camino, cada PASO: lugar, arriba y adelante
var _y := PackedVector3Array()
var _z := PackedVector3Array()
var _u0 := 0.0
var _kt := PackedFloat32Array([-1.0, 0.0, 0.10, SUBE, 1.28, ARRIBA, CAE, FIN])      # cuándo pasa la cabeza por cada parte
var _ku := PackedFloat32Array()
var _km := PackedFloat32Array()
var _entra := 0.0                    # a qué altura del camino está el piso


func lanzar(fuego: bool, base: Transform3D, sale: Vector3, escala: float, lado: float) -> void:
	_base = base
	_sale = sale
	_escala = escala
	_lado = lado
	_piso_y = base.origin.y
	global_transform = Transform3D(Basis.from_scale(Vector3.ONE * escala * K), base.origin)
	var escena := load(MODELO) as PackedScene
	if escena == null:
		return
	var n := escena.instantiate()
	add_child(n)
	var lista := n.find_children("*", "Skeleton3D", true, false)
	if lista.is_empty():
		return
	_esq = lista[0] as Skeleton3D
	var i := 0
	while _esq.find_bone("D%d" % i) >= 0:
		_huesos.append(_esq.find_bone("D%d" % i))
		i += 1
	_boca = _esq.find_bone("Mandibula")
	for q in ["Cuerpo", "Halo"]:
		var mi := n.find_child(q, true, false) as MeshInstance3D
		if mi == null:
			continue
		var m := ShaderMaterial.new()
		m.shader = PINTA if q == "Cuerpo" else HALO
		if q == "Cuerpo":
			m.set_shader_parameter("rayo", 0.0 if fuego else 1.0)
		else:
			m.set_shader_parameter("color", Color(1.0, 0.45, 0.10) if fuego else Color(0.20, 0.55, 1.0))
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.extra_cull_margin = 16.0                        # se dobla lejos de donde está modelado
		mi.lod_bias = 128.0
		_mats.append(m)
	_armar()
	paso(0.0)


## Dónde tiene que caer (en el mundo, a la altura del suelo). Lo que ya recorrió no cambia.
func caer_en(p: Vector3) -> void:
	_corre = Vector3.ZERO
	var solo := _punto_guia(CAMINO.size() - 1)
	_corre = Vector3(p.x - solo.x, p.y - _base.origin.y, p.z - solo.z)
	_piso_y = p.y
	_armar()


## false = ya se metió entero en el piso.
func paso(t: float) -> bool:
	if _esq == null or t >= FIN:
		visible = false
		return false
	var cab := cabeza(t)
	var mide := _escala * K
	var b0 := Basis.IDENTITY
	var p0 := Vector3.ZERO
	for i in _huesos.size():
		var u := cab + (NUCA - HUESO * i) * K
		var q := _en(maxf(u, 0.0))
		var b := Basis((q[1] as Vector3).cross(q[2]), q[1], q[2]).orthonormalized()
		var p: Vector3 = (Vector3(q[0]) - _base.origin) / mide
		var ancho := maxf(0.001, smoothstep(0.0, 1.6 * K, u))      # sale de la mano finito y se abre
		_esq.set_bone_pose_position(_huesos[i], p)
		_esq.set_bone_pose_rotation(_huesos[i], b.get_rotation_quaternion())
		_esq.set_bone_pose_scale(_huesos[i], Vector3(ancho, ancho, 1.0))
		if i == 0:
			b0 = b
			p0 = p
	if _boca >= 0:
		var abre := Basis(Vector3.RIGHT, deg_to_rad(_abre(t)))
		_esq.set_bone_pose_position(_boca, p0 + b0 * Vector3(0.0, -0.10, -0.02 - NUCA))
		_esq.set_bone_pose_rotation(_boca, (b0 * abre).get_rotation_quaternion())
	for m in _mats:
		m.set_shader_parameter("piso", _piso_y if t > ARRIBA else _base.origin.y - 0.4)
		m.set_shader_parameter("desde", -cab / K)
	_mats[0].set_shader_parameter("deshace", clampf((t - CAE - 0.10) / 0.50, 0.0, 1.0))
	if _mats.size() > 1:
		_mats[1].set_shader_parameter("fuerza", clampf(t / 0.1, 0.0, 1.0) * (1.0 - clampf((t - CAE) / 0.4, 0.0, 1.0)))
	return true


## Un punto del dragón: z hacia adelante de la nuca (negativo: por el cuerpo), y hacia arriba de él.
func punto(t: float, z: float, y := 0.0) -> Vector3:
	var q := _en(maxf(0.0, cabeza(t) + minf(z, NUCA) * K))
	return Vector3(q[0]) + (Vector3(q[1]) * y + Vector3(q[2]) * maxf(0.0, z - NUCA)) * K * _escala


## ¿Esa parte del cuerpo ya salió y todavía no se metió en el piso?
func afuera(t: float, z: float) -> bool:
	var u := cabeza(t) + z * K
	return u > 0.15 and u < _entra and t < CAE + 0.45


## Hasta dónde llegó la punta de la cabeza, en medidas del modelo.
func cabeza(t: float) -> float:
	if t <= _kt[0]:
		return _ku[0]
	var i := 0
	while i < _kt.size() - 2 and t > _kt[i + 1]:
		i += 1
	var h := _kt[i + 1] - _kt[i]
	var s := clampf((t - _kt[i]) / h, 0.0, 1.0)
	var s2 := s * s
	var s3 := s2 * s
	return (2.0 * s3 - 3.0 * s2 + 1.0) * _ku[i] + (s3 - 2.0 * s2 + s) * h * _km[i] + (3.0 * s2 - 2.0 * s3) * _ku[i + 1] + (s3 - s2) * h * _km[i + 1]


static func _abre(t: float) -> float:
	var c := [[0.0, 40.0], [0.35, 24.0], [1.1, 22.0], [1.45, 44.0], [1.75, 46.0], [2.0, 34.0], [2.2, 48.0]]
	for i in c.size() - 1:
		if t < float(c[i + 1][0]):
			return lerpf(float(c[i][1]), float(c[i + 1][1]), smoothstep(0.0, 1.0, (t - float(c[i][0])) / (float(c[i + 1][0]) - float(c[i][0]))))
	return 48.0


# ------------------------------------------------------------------ el camino

## Uno de los puntos que guían el camino, en el mundo.
func _punto_guia(i: int) -> Vector3:
	var q: Vector3 = CAMINO[i]
	q.x = (q.x - _sale.x * clampf(i / 4.0, 0.0, 1.0)) * _lado
	return _base * ((q + _sale) * _escala) + _corre * smoothstep(8.5, 12.5, float(i))


func _armar() -> void:
	var g := PackedVector3Array()
	for i in CAMINO.size():
		g.append(_punto_guia(i))
	g.insert(0, g[0] * 2.0 - g[1])
	g.append(g[g.size() - 1] * 2.0 - g[g.size() - 2])
	var c := PackedVector3Array()                          # la curva que pasa por todos
	for i in range(1, g.size() - 2):
		for k in TROZOS:
			var s := float(k) / TROZOS
			var q := (g[i] * 2.0 + (g[i + 1] - g[i - 1]) * s + (g[i - 1] * 2.0 - g[i] * 5.0 + g[i + 1] * 4.0 - g[i + 2]) * s * s + (g[i] * 3.0 - g[i - 1] - g[i + 1] * 3.0 + g[i + 2]) * s * s * s) * 0.5
			if i <= 7:
				q.y = maxf(q.y, _base.origin.y + RAS * _escala)
			c.append(q)
	c.append(g[g.size() - 2])
	var u := PackedFloat32Array([0.0])
	for i in range(1, c.size()):
		u.append(u[i - 1] + c[i].distance_to(c[i - 1]) / _escala)
	_entra = u[u.size() - 1]
	for i in range(11 * TROZOS, c.size()):
		if c[i].y < _piso_y + 0.15 * _escala:
			_entra = u[i]
			break
	_ku = PackedFloat32Array([-0.6, 0.0, 1.5, u[6 * TROZOS] + 0.8, u[8 * TROZOS] + 0.8, u[11 * TROZOS], _entra, _entra + LARGO * K + 2.0])
	_pendientes()
	_marcos(c, u)


## Cómo llega y cómo se va de cada momento, sin pasarse nunca (la misma curva monótona del video).
func _pendientes() -> void:
	var n := _kt.size()
	var h := PackedFloat32Array()
	var d := PackedFloat32Array()
	for i in n - 1:
		h.append(_kt[i + 1] - _kt[i])
		d.append((_ku[i + 1] - _ku[i]) / h[i])
	_km = PackedFloat32Array()
	_km.append(_punta(h[0], h[1], d[0], d[1]))
	for i in range(1, n - 1):
		if d[i - 1] * d[i] <= 0.0:
			_km.append(0.0)
			continue
		var a := 2.0 * h[i] + h[i - 1]
		var b := h[i] + 2.0 * h[i - 1]
		_km.append((a + b) / (a / d[i - 1] + b / d[i]))
	_km.append(_punta(h[n - 2], h[n - 3], d[n - 2], d[n - 3]))


static func _punta(h0: float, h1: float, d0: float, d1: float) -> float:
	var m := ((2.0 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
	if signf(m) != signf(d0):
		return 0.0
	if signf(d0) != signf(d1) and absf(m) > 3.0 * absf(d0):
		return 3.0 * d0
	return m


## Reparte el camino en pasos iguales y le da a cada uno su arriba, sin que se tuerza de golpe.
func _marcos(c: PackedVector3Array, u: PackedFloat32Array) -> void:
	_p.clear()
	_y.clear()
	_z.clear()
	_u0 = 0.0
	var fin := u[u.size() - 1]
	var j := 0
	var x := 0.0
	while x <= fin:
		while j < u.size() - 2 and u[j + 1] < x:
			j += 1
		_p.append(c[j].lerp(c[j + 1], clampf((x - u[j]) / maxf(0.0001, u[j + 1] - u[j]), 0.0, 1.0)))
		x += PASO
	var n := _p.size()
	for i in n:
		_z.append((_p[mini(i + 1, n - 1)] - _p[maxi(i - 1, 0)]).normalized())
	_y.resize(n)
	var y := _derecho(Vector3.UP, _z[n - 1], _base.basis.z)
	_y[n - 1] = y
	for i in range(n - 2, -1, -1):
		y = _derecho(y - _z[i] * y.dot(_z[i]) + (Vector3.UP - _z[i] * _z[i].y) * 0.045, _z[i], y)
		_y[i] = y


static func _derecho(v: Vector3, z: Vector3, si_no: Vector3) -> Vector3:
	var q := v - z * v.dot(z)
	return q.normalized() if q.length() > 0.02 else (si_no - z * si_no.dot(z)).normalized()


## [lugar, arriba, adelante] a u bloques (medidas del modelo) de donde sale.
func _en(u: float) -> Array:
	var f := clampf(u / PASO, 0.0, float(_p.size()) - 1.001)
	var i := int(f)
	var s := f - i
	return [_p[i].lerp(_p[i + 1], s), _y[i].lerp(_y[i + 1], s).normalized(), _z[i].lerp(_z[i + 1], s).normalized()]
