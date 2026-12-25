extends "res://juego/hud/boton_tactil.gd"
## Botón de la mascota: su cara y, alrededor, cuánto lleva juntado para su ataque fuerte. Lleno, brilla: un toque (en PC también la X) y lo suelta.
## Dejarlo apretado (en PC la H) la guarda o la llama. Sin mascota no se ve.

signal fuerte
signal guardar

const Catalogo := preload("res://juego3d/mascotas/catalogo.gd")
const FONDO := Color8(52, 47, 64)
const BORDE := Color8(236, 190, 72)
const PISTA := Color(0.10, 0.08, 0.14, 0.92)
const APRETADO := 0.55                                      # segundos apretado para guardarla o llamarla

var celular := false
var carga := 0.0: set = _poner_carga
var guardada := false: set = _poner_guardada

var cual := ""
var _cara: Texture2D = null
var _color := Color.WHITE
var _hace := -1.0
var _brillo := 0.0
var _t := 0.0


func _ready() -> void:
	super()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor_top = 1.0
	anchor_bottom = 1.0
	if celular:                                             # sobre el de montura
		offset_left = 389.0
		offset_right = 481.0
		offset_top = -434.0
		offset_bottom = -342.0
	else:                                                   # a la derecha del arco de habilidades
		anchor_left = 0.5
		anchor_right = 0.5
		offset_left = 262.0
		offset_right = 350.0
		offset_top = -112.0
		offset_bottom = -24.0
	visible = false
	presionado.connect(func() -> void:
		if visible: _hace = 0.0)
	soltado.connect(func() -> void:
		if _hace >= 0.0 and visible: fuerte.emit()
		_hace = -1.0
		queue_redraw())


func poner(id: String) -> void:
	cual = id
	visible = id != ""
	if id == "": return
	_cara = Catalogo.retrato(id)
	_color = Catalogo.color(id)
	carga = 0.0
	queue_redraw()


func _poner_carga(v: float) -> void:
	if v >= 1.0 and carga < 1.0: _brillo = 1.0
	if absf(v - carga) > 0.004 or (v >= 1.0) != (carga >= 1.0):
		carga = v
		queue_redraw()


func _poner_guardada(si: bool) -> void:
	if si == guardada: return
	guardada = si
	queue_redraw()


func _process(dt: float) -> void:
	if not visible: return
	if _hace >= 0.0:
		_hace += dt
		if _hace >= APRETADO:
			_hace = -1.0
			guardar.emit()
		queue_redraw()
	if carga >= 1.0 and not guardada:
		_t += dt
		_brillo = maxf(0.0, _brillo - dt * 1.4)
		queue_redraw()


func _draw() -> void:
	var c := size * 0.5
	var r := minf(size.x, size.y) * 0.5
	var lleno := carga >= 1.0 and not guardada
	draw_circle(c + Vector2(0, r * 0.06), r, Color(0, 0, 0, 0.28))
	if lleno:
		var late := 0.5 + 0.5 * sin(_t * 4.2)
		draw_circle(c, r * (1.10 + 0.05 * late + 0.25 * _brillo), Color(_color, 0.20 + 0.14 * late + 0.3 * _brillo))
	draw_circle(c, r, PISTA)
	if carga > 0.0 and not guardada:
		draw_arc(c, r * 0.915, -PI * 0.5, -PI * 0.5 + TAU * clampf(carga, 0.0, 1.0), 48, BORDE if lleno else _color, r * 0.15, true)
	draw_circle(c, r * 0.80, FONDO)
	if _cara != null:
		var a := r * (0.80 if _hace < 0.0 else 0.75)
		draw_texture_rect(_cara, Rect2(c - Vector2(a, a), Vector2(a, a) * 2.0), false, Color(0.42, 0.42, 0.48) if guardada else (Color.WHITE if lleno else Color(0.86, 0.86, 0.90)))
	draw_arc(c, r * 0.80, 0.0, TAU, 48, Color(0, 0, 0, 0.45), r * 0.04, true)
	if not celular:
		var f := get_theme_default_font()
		var p := c + Vector2(-r * 0.92, -r * 0.62)
		draw_circle(p, r * 0.27, Color("1b2740"))
		draw_arc(p, r * 0.27, 0.0, TAU, 24, Color("c9a86a"), 1.5, true)
		draw_string(f, p + Vector2(-5.0, 5.5), "X", HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(1.0, 0.92, 0.7))
