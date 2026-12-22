extends Node3D
## Globo de historieta para los personajes del mundo: sale de un salto sobre su cabeza, lo sigue y se va. Siempre mira a la cámara.
##     Globo.decir(mundo, quien, 1.5, "¡Master!", true)      quién habla, a cuántos bloques de sus pies queda la punta, y si lo grita
## El que grita sale con puntas y letras rojas. Los dibujos los hace herramientas/efectos_juego.py (globos()).

const FUENTE := "res://juego/fuentes/Montserrat.ttf"
const DIBUJO := {true: "res://arte/efectos/globo_grito.png", false: "res://arte/efectos/globo_charla.png"}
const LETRA := 64                                      # tamaño con que se dibujan las letras (después se achican)
const CENTRO := 0.40                                   # dónde queda el centro del óvalo en el dibujo, desde arriba

static var _fuente: Font = null

var _quien: WeakRef = null
var _alto := 1.0
var _dura := 1.4
var _tam := 1.0
var _t := 0.0
var _px := 0.0
var _caja := MeshInstance3D.new()
var _mat := StandardMaterial3D.new()
var _malla := QuadMesh.new()
var _letra := Label3D.new()
var _mide := Vector2.ONE


static func decir(mundo: Node, quien: Node3D, alto: float, texto: String, grito := false, dura := 1.4, tam := 1.0) -> Node3D:
	if _fuente == null:
		var f := FontVariation.new()
		f.base_font = load(FUENTE)
		f.variation_opentype = {"wght": 800}
		_fuente = f
	var g = load("res://juego3d/combate/globo_texto.gd").new()
	g._quien = weakref(quien)
	g._alto = alto
	g._dura = dura
	g._tam = tam
	g._armar(texto, grito)
	mundo.add_child(g)
	g.global_position = quien.global_position + Vector3.UP * alto
	return g


func _armar(texto: String, grito: bool) -> void:
	top_level = true
	_px = 0.0050 * _tam * (1.0 if grito else 0.86)
	var t := _fuente.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, LETRA)
	_mide = Vector2(maxf(t.x * (1.62 if grito else 1.50) + 70.0, 230.0), 330.0 if grito else 270.0)
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.albedo_texture = load(DIBUJO[grito])
	_mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	_mat.billboard_keep_scale = true
	_mat.disable_fog = true
	_mat.no_depth_test = true
	_mat.render_priority = 20
	_malla.size = _mide * _px
	_malla.center_offset = Vector3(0, _mide.y * _px * 0.5, 0)
	_caja.mesh = _malla
	_caja.material_override = _mat
	_caja.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_caja)
	_letra.font = _fuente
	_letra.font_size = LETRA
	_letra.text = texto
	_letra.modulate = Color(0.80, 0.10, 0.13) if grito else Color(0.15, 0.12, 0.24)
	_letra.outline_size = 0
	_letra.pixel_size = _px
	_letra.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_letra.no_depth_test = true
	_letra.shaded = false
	_letra.render_priority = 21
	_letra.offset = Vector2(0, _mide.y * (1.0 - CENTRO) + 4.0)
	add_child(_letra)
	scale = Vector3.ONE * 0.01


func _process(delta: float) -> void:
	_t += delta
	var q = _quien.get_ref()
	if q == null or not is_instance_valid(q) or not q.is_inside_tree() or _t >= _dura + 0.16:
		queue_free()
		return
	var cam := get_viewport().get_camera_3d()
	var lejos := 1.0
	if cam != null and cam.projection == Camera3D.PROJECTION_PERSPECTIVE:
		lejos = clampf(cam.global_position.distance_to(global_position) / 9.0, 0.75, 2.2)      # de lejos crece, para que se alcance a leer
	global_position = q.global_position + Vector3.UP * (_alto + 0.03 * sin(_t * 3.0))
	var k := 1.0
	if _t < 0.22:                                          # entra de un salto y se pasa un poco
		var u := _t / 0.22 - 1.0
		k = maxf(0.01, 1.0 + 2.7 * u * u * u + 1.7 * u * u)
	elif _t > _dura:
		k = maxf(0.01, 1.0 - (_t - _dura) / 0.16)
	scale = Vector3.ONE * k * lejos
