extends CanvasLayer
## Cuadro de diálogo de la historia: pergamino abajo con el nombre en una cinta, el texto que se escribe
## de a poco y franjas negras de cine arriba y abajo. PC: clic, Espacio, Enter o T sigue.
## Celular: tocar la pantalla sigue. Emite `terminado` al cerrar la última línea.
signal terminado

const F_TITULO := "res://juego/fuentes/Cardo-Bold.ttf"
const F_TEXTO := "res://juego/fuentes/CrimsonText-SemiBold.ttf"
const PAPEL := "res://juego3d/historia/laminas/papel.jpg"

var celular := false
var _lineas: Array = []          # [[quien, texto], ...] ya con los nombres puestos
var _i := 0
var _franjas: Array = []
var _caja: Control
var _cinta: Label
var _texto: Label
var _sigue: Control
var _tw: Tween
var _abierto := false
var _t := 0.0


func _ready() -> void:
	layer = 20
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	for arriba in [true, false]:
		var f := ColorRect.new()
		f.color = Color(0, 0, 0, 0.92)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		f.anchor_right = 1.0
		f.anchor_top = 0.0 if arriba else 1.0
		f.anchor_bottom = f.anchor_top
		f.offset_top = 0.0 if arriba else 0.0
		f.offset_bottom = 0.0
		raiz.add_child(f)
		_franjas.append(f)
	_caja = Control.new()
	_caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.anchor_left = 0.06 if celular else 0.2
	_caja.anchor_right = 0.94 if celular else 0.8
	_caja.anchor_top = 1.0
	_caja.anchor_bottom = 1.0
	_caja.offset_top = -330.0 if celular else -262.0
	_caja.offset_bottom = -34.0
	raiz.add_child(_caja)
	var papel := Panel.new()
	var st := StyleBoxTexture.new()
	st.texture = load(PAPEL)
	st.modulate_color = Color(1.0, 0.97, 0.9)
	papel.add_theme_stylebox_override("panel", st)
	papel.set_anchors_preset(Control.PRESET_FULL_RECT)
	papel.offset_top = 26
	papel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.add_child(papel)
	var borde := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.draw_center = false
	sb.border_color = Color("9c7230")
	sb.set_border_width_all(4)
	sb.set_corner_radius_all(6)
	sb.shadow_color = Color(0, 0, 0, 0.55)
	sb.shadow_size = 18
	borde.add_theme_stylebox_override("panel", sb)
	borde.set_anchors_preset(Control.PRESET_FULL_RECT)
	borde.offset_top = 26
	borde.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.add_child(borde)
	# cinta roja con el nombre
	var cinta := PanelContainer.new()
	var sc := StyleBoxFlat.new()
	sc.bg_color = Color("6e1710")
	sc.border_color = Color("e0b25a")
	sc.set_border_width_all(3)
	sc.set_corner_radius_all(5)
	sc.content_margin_left = 26
	sc.content_margin_right = 26
	sc.content_margin_top = 4
	sc.content_margin_bottom = 6
	cinta.add_theme_stylebox_override("panel", sc)
	cinta.position = Vector2(40, 0)
	cinta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.add_child(cinta)
	_cinta = Label.new()
	_cinta.add_theme_font_override("font", load(F_TITULO))
	_cinta.add_theme_font_size_override("font_size", 34 if celular else 27)
	_cinta.add_theme_color_override("font_color", Color("ffe2a0"))
	cinta.add_child(_cinta)
	_texto = Label.new()
	_texto.add_theme_font_override("font", load(F_TEXTO))
	_texto.add_theme_font_size_override("font_size", 40 if celular else 31)
	_texto.add_theme_color_override("font_color", Color("3b220d"))
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_texto.set_anchors_preset(Control.PRESET_FULL_RECT)
	_texto.offset_left = 46
	_texto.offset_right = -70
	_texto.offset_top = 64 if celular else 58
	_texto.offset_bottom = -22
	_texto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_caja.add_child(_texto)
	_sigue = preload("res://juego3d/historia/flecha_sigue.gd").new()
	_sigue.anchor_left = 1.0
	_sigue.anchor_right = 1.0
	_sigue.anchor_top = 1.0
	_sigue.anchor_bottom = 1.0
	var tam := 40.0 if celular else 30.0
	_sigue.offset_left = -tam - 26
	_sigue.offset_right = -26
	_sigue.offset_top = -tam - 20
	_sigue.offset_bottom = -20
	_caja.add_child(_sigue)
	_caja.visible = false
	_caja.modulate.a = 0.0


## lineas: [[quien, texto], ...] con los nombres ya puestos.
func abrir(lineas: Array) -> void:
	_lineas = lineas
	_i = 0
	_abierto = true
	_caja.visible = true
	var alto := get_viewport().get_visible_rect().size.y * 0.085
	var t := create_tween().set_parallel(true)
	t.tween_property(_franjas[0], "offset_bottom", alto, 0.45)
	t.tween_property(_franjas[1], "offset_top", -alto, 0.45)
	t.tween_property(_caja, "modulate:a", 1.0, 0.35)
	_mostrar()


func abierto() -> bool:
	return _abierto


## Solo las franjas (para la llegada, antes de hablar).
func franjas(si: bool) -> void:
	var alto := get_viewport().get_visible_rect().size.y * 0.085 if si else 0.0
	var t := create_tween().set_parallel(true)
	t.tween_property(_franjas[0], "offset_bottom", alto, 0.6)
	t.tween_property(_franjas[1], "offset_top", -alto, 0.6)


func _mostrar() -> void:
	var l: Array = _lineas[_i]
	_cinta.text = str(l[0])
	_texto.text = str(l[1])
	_texto.visible_ratio = 0.0
	if _tw:
		_tw.kill()
	_tw = create_tween()
	_tw.tween_property(_texto, "visible_ratio", 1.0, clampf(_texto.text.length() * 0.022, 0.4, 2.6))
	if has_node("/root/Sonido"):
		get_node("/root/Sonido").efecto("ui_clic", null, -8.0)


func _seguir() -> void:
	if _texto.visible_ratio < 1.0:
		if _tw:
			_tw.kill()
		_texto.visible_ratio = 1.0
		return
	_i += 1
	if _i < _lineas.size():
		_mostrar()
		return
	_abierto = false
	var t := create_tween().set_parallel(true)
	t.tween_property(_franjas[0], "offset_bottom", 0.0, 0.4)
	t.tween_property(_franjas[1], "offset_top", 0.0, 0.4)
	t.tween_property(_caja, "modulate:a", 0.0, 0.25)
	await t.finished
	_caja.visible = false
	terminado.emit()


func _input(ev: InputEvent) -> void:
	if not _abierto:
		return
	var si := false
	if ev is InputEventKey and ev.pressed and not ev.echo:
		si = ev.physical_keycode in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_T, KEY_E]
	elif celular and ev is InputEventScreenTouch and ev.pressed:
		si = true
	elif not celular and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		si = true
	if si:
		get_viewport().set_input_as_handled()
		_seguir()


func _process(delta: float) -> void:
	_t += delta
	if _sigue:
		_sigue.modulate.a = (0.45 + 0.55 * absf(sin(_t * 3.2))) if _texto.visible_ratio >= 1.0 else 0.0
