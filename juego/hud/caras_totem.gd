extends Control
## Las tres caras del tótem del Chamán del Mastín tibetano (juego3d/habilidades/chaman.gd): cuántas lleva encendidas para su definitiva. Encima de los botones marca además
## cuál lo llama de vuelta (el del tótem que tiene plantado) y si la definitiva ya se puede usar. Solo aparece si el jugador usa ese árbol. La crea barra_campo.gd.

const Chaman := preload("res://juego3d/habilidades/chaman.gd")
const CARAS := ["oso", "lechuza", "yak"]             # de abajo hacia arriba, como están talladas
const ORO := Color("ffcf5e")
const APAGADA := Color(0.36, 0.31, 0.38)
const DORMIDA := Color(0.32, 0.38, 0.62)

var hud: Node
var movil := false
var _tex: Array[Texture2D] = []
var _hay := false
var _revisa := 0.0
var _t := 0.0
var _antes := 0
var _prendio := [9.0, 9.0, 9.0]                      # hace cuánto se encendió cada una
var _gasto := 9.0                                    # y hace cuánto las usó


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	for c in CARAS:
		_tex.append(load("res://arte/hud/cara_%s.png" % c))
	visible = false


func _process(dt: float) -> void:
	_revisa -= dt
	if _revisa <= 0.0:
		_revisa = 0.4
		_hay = is_instance_valid(hud.lanzador) and Chaman.lo_usa(hud.lanzador)
		visible = _hay
	if not _hay or not is_instance_valid(hud.lanzador):
		return
	_t += dt
	_gasto += dt
	for i in 3:
		_prendio[i] += dt
	var n := Chaman.caras(hud.lanzador)
	for i in range(_antes, n):
		_prendio[i] = 0.0
	if n < _antes:
		_gasto = 0.0
	_antes = n
	queue_redraw()


## Dónde va cada cara: en fila sobre los botones; en el celular, dos abajo y una arriba, que así se ven grandes.
func _lugar(i: int) -> Vector2:
	return [Vector2(-32, 0), Vector2(32, 0), Vector2(0, -52)][i] if movil else Vector2((i - 1) * 62, 0)


func _draw() -> void:
	if not _hay or not is_instance_valid(hud.lanzador):
		return
	var lz: Node = hud.lanzador
	var n := Chaman.caras(lz)
	var d := Chaman.duermen(lz) / maxf(1.0, Chaman.regla("duermen"))
	for i in 3:
		_cara(_lugar(i), i, i < n, d, n >= Chaman.CARAS)
	for i in hud.slots_activas.size():
		_sobre_el_boton(lz, i, n)


func _cara(c: Vector2, i: int, on: bool, d: float, lista: bool) -> void:
	var r := 29.0 if movil else 25.0
	var p: float = _prendio[i]
	var late := 0.5 + 0.5 * sin(_t * 5.0 - i * 1.1)
	if on:
		r *= 1.0 + 0.42 * exp(-p * 7.0) + (0.045 * late if lista else 0.0)
		for k in 4:
			draw_circle(c, r + 3.0 + k * (3.0 + 1.2 * (late if lista else 0.0)), Color(ORO, 0.17 - 0.035 * k), true, -1, true)
		if lista:
			for k in 8:
				var v := Vector2.from_angle(TAU * k / 8.0 + _t * 0.6)
				draw_line(c + v * (r + 5.0), c + v * (r + 9.0 + 5.0 * late), Color(ORO, 0.75), 2.5, true)
	draw_circle(c + Vector2(0, 3), r + 1.5, Color(0, 0, 0, 0.35), true, -1, true)
	draw_circle(c, r, Color("7a4a1c") if on else Color("241a26"), true, -1, true)
	if on:
		draw_circle(c, r * 0.80, Color("b87424"), true, -1, true)
	var lado := r * 1.50
	draw_texture_rect(_tex[i], Rect2(c - Vector2(lado, lado) * 0.5, Vector2(lado, lado)), false, Color(1.12, 1.08, 1.0) if on else DORMIDA if d > 0.0 else APAGADA)
	draw_arc(c, r, 0, TAU, 44, ORO if on else Color("5d4636"), 3.0, true)
	if d > 0.0 and not on:                             # duermen: el borde se va llenando
		draw_arc(c, r, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - d), 44, Color("8fb2ff"), 3.0, true)
	if p < 0.45:
		draw_arc(c, r + 34.0 * p / 0.45, 0, TAU, 44, Color(1.0, 0.95, 0.70, 1.0 - p / 0.45), 4.0, true)
	if _gasto < 0.5:
		draw_circle(c, r * (1.0 + _gasto), Color(1.0, 0.93, 0.66, 0.6 * (1.0 - _gasto / 0.5)), true, -1, true)


func _sobre_el_boton(lz: Node, i: int, n: int) -> void:
	var s: Control = hud.slots_activas[i]
	var id := str(lz.progreso.activas[i]) if i < lz.progreso.activas.size() else ""
	if id == "" or not s.is_visible_in_tree():
		return
	var m := get_global_transform().affine_inverse() * s.get_global_transform()
	var r := Rect2(m.origin, s.size * m.get_scale())
	var late := 0.5 + 0.5 * sin(_t * 5.0)
	if lz.vuelve_slot(i):
		_marco(r, Color(0.55, 0.95, 1.0, 0.65 + 0.35 * late), 3.0 + late)
		_tecla(r, i)
		var k := r.size.x / 118.0 if movil else 0.62
		var c := Vector2(r.end.x - 15.0 * k, r.position.y + 15.0 * k)      # la flecha que da la vuelta
		draw_circle(c, 19.0 * k, Color("0f2230"), true, -1, true)
		draw_arc(c, 19.0 * k, 0, TAU, 32, Color(0.60, 0.96, 1.0), 2.5 * k + 0.5, true)
		draw_arc(c, 9.5 * k, -PI * 0.35, PI * 1.05, 24, Color.WHITE, 4.2 * k, true)
		var q := c + Vector2.from_angle(-PI * 0.35) * 9.5 * k
		draw_colored_polygon(PackedVector2Array([q + Vector2(-8.5, -4.5) * k, q + Vector2(3.0, -9.0) * k, q + Vector2(2.5, 4.5) * k]), Color.WHITE)
	elif lz.progreso.habilidad(id).get("mecanica", {}).has("caras"):
		if n >= Chaman.CARAS:
			for k in 3:
				_marco(r.grow(2.0 + 3.0 * k), Color(ORO, (0.75 - 0.22 * k) * (0.55 + 0.45 * late)), 3.0)
			_tecla(r, i)
		else:
			draw_rect(r.grow(-1.0), Color(0.05, 0.03, 0.09, 0.62))
			for k in 3:
				var p := Vector2(r.get_center().x + (k - 1) * r.size.x * 0.24, r.get_center().y)
				draw_circle(p, r.size.x * 0.095, Color(0, 0, 0, 0.7), true, -1, true)
				draw_circle(p, r.size.x * 0.070, ORO if k < n else Color("5a4b62"), true, -1, true)


## El número de la tecla, que en el computador va montado en el borde de abajo: el marco no lo tiene que tapar.
func _tecla(r: Rect2, i: int) -> void:
	if movil:
		return
	var c := r.get_center().x
	get_parent()._caja(self, Rect2(c - 12, r.end.y - 11, 24, 20), Color("13121b"), Color("f9d591ba"), 4)
	draw_string(get_theme_default_font(), Vector2(c - 12, r.end.y + 4), str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, 24, 14, Color.WHITE)


func _marco(r: Rect2, c: Color, ancho: float) -> void:
	var e := StyleBoxFlat.new()
	e.draw_center = false
	e.border_color = c
	e.set_border_width_all(int(ancho))
	e.set_corner_radius_all(8)
	draw_style_box(e, r)
