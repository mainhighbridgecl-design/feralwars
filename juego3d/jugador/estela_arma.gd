extends MeshInstance3D
## La cinta de luz que deja el filo de un arma (personaje_vivo.gd). Queda en el mundo aunque el personaje siga corriendo.
## Entre un cuadro y el siguiente la hoja gira muchísimo: acá se rellena el camino girándola de a poco, así la cinta sale curva también a 30 cuadros.

const VIDA := 0.17                   # segundos que tarda en borrarse
const TRAMO := 0.16                  # radianes entre un corte y otro de la cinta

var color := Color(0.62, 0.86, 1.0)
var _fuerza := 1.0
var _p: Array = []                   # [base, punta, edad]
var _antes := Transform3D.IDENTITY
var _seguia := false
var _malla := ArrayMesh.new()
var _mat := StandardMaterial3D.new()


func _init() -> void:
	top_level = true
	mesh = _malla
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.vertex_color_use_as_albedo = true
	_mat.disable_receive_shadows = true
	material_override = _mat


## De un color propio y pintada, no sumada: una estela roja sumada sobre el pasto se ve amarilla (las clases con archivo propio, personaje_vivo.gd).
func pintada(c: Color) -> void:
	color = c
	_fuerza = 1.75
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_MIX


## tr: dónde está el arma ahora (mundo). eje: hacia la punta, en sus medidas. activa: está pegando.
func paso(tr: Transform3D, eje: Vector3, desde: float, hasta: float, activa: bool, delta: float) -> void:
	for q in _p:
		q[2] += delta
	while not _p.is_empty() and float(_p[0][2]) > VIDA:
		_p.pop_front()
	if activa:
		if not _seguia or _antes.origin.distance_to(tr.origin) > 3.0:
			_p.clear()
			_agrega(tr, eje, desde, hasta, 0.0)
		else:
			var giro := (_antes.basis * eje).angle_to(tr.basis * eje)
			var n := clampi(int(ceil(giro / TRAMO)), 1, 14)
			for i in range(1, n + 1):
				var k := float(i) / n
				_agrega(_antes.interpolate_with(tr, k), eje, desde, hasta, delta * (1.0 - k))
	_seguia = activa
	_antes = tr
	_dibuja()


func cortar() -> void:
	_p.clear()
	_seguia = false
	_dibuja()


func _agrega(tr: Transform3D, eje: Vector3, desde: float, hasta: float, edad: float) -> void:
	_p.append([tr * (eje * desde), tr * (eje * hasta), edad])


func _dibuja() -> void:
	_malla.clear_surfaces()
	visible = _p.size() > 1
	if not visible:
		return
	global_transform = Transform3D.IDENTITY
	var v := PackedVector3Array()
	var c := PackedColorArray()
	var ix := PackedInt32Array()
	var n := _p.size()
	for i in n:
		var q: Array = _p[i]
		var a: Vector3 = q[0]
		var b: Vector3 = q[1]
		var k := pow(clampf(1.0 - float(q[2]) / VIDA, 0.0, 1.0), 1.4) * smoothstep(0.0, 0.25, float(i) / float(n - 1))
		v.append(a.lerp(b, 0.10 + 0.45 * (1.0 - k)))       # al apagarse se afina hacia la punta
		v.append(a.lerp(b, 0.74 + 0.12 * (1.0 - k)))
		v.append(b)
		c.append(Color(color.r, color.g, color.b, 0.0))
		c.append(Color(color.r, color.g, color.b, 0.42 * k * _fuerza))
		c.append(Color(lerpf(color.r, 1.0, 0.7), lerpf(color.g, 1.0, 0.7), lerpf(color.b, 1.0, 0.7), 0.95 * k))
		if i > 0:
			var o := (i - 1) * 3
			for j in 2:
				ix.append_array([o + j, o + j + 1, o + j + 3, o + j + 1, o + j + 4, o + j + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_COLOR] = c
	arr[Mesh.ARRAY_INDEX] = ix
	_malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
