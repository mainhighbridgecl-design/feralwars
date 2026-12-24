extends MeshInstance3D
## Avisa dónde va a caer un golpe, pintado sobre el suelo de verdad: sigue los escalones del mapa (Luz.marca es un disco plano: en un cerro queda
## medio enterrado, o flotando más arriba de donde pega). Se va llenando y cuando llega al borde, pega.
##     var q := Marca.new()
##     q.circulo(mundo, padre, centro, radio, segundos, color)
##     q.franja(mundo, padre, desde, hasta, medio_ancho, segundos, color)
##     q.abanico(mundo, padre, centro, hacia, alcance, radianes_a_cada_lado, segundos, color)      q.girar(hacia) lo va apuntando
## Se borra sola; apagar() la saca antes (si le cortaron el ataque).

const PINTA := preload("res://juego3d/materiales/marca_piso.gdshader")
const SALE := 0.14                    # segundos en aparecer
const SE_VA := 0.12                   # y en irse, después del golpe
const ENCIMA := 0.06                  # bloques sobre el piso
const DESNIVEL := 2.6                 # más arriba o más abajo que esto, el golpe no llega

var _t := 0.0
var _dura := 1.0
var _sale := 1.0
var _apagada := false
var _mat := ShaderMaterial.new()


func circulo(mundo: Node, padre: Node, centro: Vector3, r: float, segundos: float, color: Color) -> void:
	_poner(mundo, padre, centro, Rect2(-r, -r, r * 2.0, r * 2.0), Vector3.ZERO, 0, Vector2(r, 1.0), segundos, color)


func franja(mundo: Node, padre: Node, desde: Vector3, hasta: Vector3, medio_ancho: float, segundos: float, color: Color) -> void:
	var d := Vector3(hasta.x - desde.x, 0, hasta.z - desde.z)
	var lado := Vector3(d.z, 0, -d.x).normalized() * medio_ancho
	var caja := Rect2(lado.x, lado.z, 0, 0)
	for p in [-lado, d + lado, d - lado]:
		caja = caja.expand(Vector2(p.x, p.z))
	_poner(mundo, padre, desde, caja, d, 1, Vector2(medio_ancho, d.length()), segundos, color)


func abanico(mundo: Node, padre: Node, centro: Vector3, hacia: Vector3, alcance: float, abre: float, segundos: float, color: Color) -> void:
	_poner(mundo, padre, centro, Rect2(-alcance, -alcance, alcance * 2.0, alcance * 2.0), hacia, 2, Vector2(alcance, abre), segundos, color)


func girar(hacia: Vector3) -> void:
	_mat.set_shader_parameter("rumbo", Vector2(hacia.x, hacia.z).normalized())


func apagar() -> void:
	_apagada = true


func _poner(mundo: Node, padre: Node, centro: Vector3, caja: Rect2, hacia: Vector3, forma: int, mide: Vector2, segundos: float, color: Color) -> void:
	_dura = maxf(0.05, segundos)
	mesh = _tapiz(mundo, centro, caja, hacia if forma == 2 else Vector3.ZERO)
	_mat.shader = PINTA
	_mat.set_shader_parameter("forma", forma)
	_mat.set_shader_parameter("mide", mide)
	_mat.set_shader_parameter("color", color)
	_mat.set_shader_parameter("alfa", 0.0)
	if hacia != Vector3.ZERO:
		girar(hacia)
	material_override = _mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	padre.add_child(self)
	global_position = centro


## Un cuadro por cada tramo parejo del piso. De un abanico, solo lo que puede llegar a barrer: lo de atrás no.
func _tapiz(mundo: Node, centro: Vector3, caja: Rect2, hacia: Vector3) -> ArrayMesh:
	var a := Vector2(centro.x, centro.z)
	var desde := (a + caja.position).floor()
	var hasta := (a + caja.end).ceil()
	hacia = hacia.normalized()
	var v := PackedVector3Array()
	for z in range(int(desde.y), int(hasta.y)):
		var z0 := maxf(z, a.y + caja.position.y) - a.y
		var z1 := minf(z + 1, a.y + caja.end.y) - a.y
		var x := int(desde.x)
		while x < int(hasta.x):
			var h: float = mundo.superficie(Vector2i(x, z))
			var x0 := x
			x += 1
			while x < int(hasta.x) and mundo.superficie(Vector2i(x, z)) == h:
				x += 1
			if absf(h - centro.y) > DESNIVEL:
				continue
			var p := maxf(x0, a.x + caja.position.x) - a.x
			var q := minf(x, a.x + caja.end.x) - a.x
			if hacia != Vector3.ZERO and maxf(p * hacia.x, q * hacia.x) + maxf(z0 * hacia.z, z1 * hacia.z) < -1.0:
				continue
			var y := h - centro.y + ENCIMA
			for e in [Vector3(p, y, z0), Vector3(q, y, z0), Vector3(q, y, z1), Vector3(p, y, z0), Vector3(q, y, z1), Vector3(p, y, z1)]:
				v.append(e)
	if v.is_empty():
		return null
	var datos := []
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX] = v
	var malla := ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, datos)
	return malla


func _process(delta: float) -> void:
	_t += delta
	if _apagada or _t > _dura:
		_sale -= delta / SE_VA
	if _sale <= 0.0:
		queue_free()
		return
	_mat.set_shader_parameter("alfa", minf(1.0, _t / SALE) * _sale)
	_mat.set_shader_parameter("avance", clampf(_t / _dura, 0.0, 1.0))
