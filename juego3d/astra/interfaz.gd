extends Control
## Capa informativa sin captura de entradas. Las áreas interactivas originales se conservan.
var hud: Node
var objetivo: Node
var rival: Label
var salud: ProgressBar
var mana: Label
var rastro: ColorRect
var descenso: Tween
var _tiempo := 0.0
var _actual := -1
var _maximo := -1
var _panel: Control
var _linea: ColorRect

func _placa(padre: Control, pos: Vector2, tam: Vector2) -> Panel:
	var placa := Panel.new()
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color("10192af5")
	estilo.border_color = Color("dca656")
	estilo.set_border_width_all(2)
	estilo.set_corner_radius_all(15)
	estilo.shadow_color = Color("03071688")
	estilo.shadow_size = 8
	placa.add_theme_stylebox_override("panel", estilo)
	placa.position = pos
	placa.size = tam
	placa.mouse_filter = MOUSE_FILTER_IGNORE
	padre.add_child(placa)
	return placa

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var ficha := hud.get_node("Raiz/PanelJugador") as TextureRect
	# Un recorte de pantalla nunca debe tapar la ficha ni el minimapa.
	if OS.has_feature("android") or OS.has_feature("ios"):
		var raiz := hud.get_node("Raiz") as Control
		raiz.get_viewport().size_changed.connect(_zona_segura)
		_zona_segura()
	ficha.texture = null
	var fondo := _placa(ficha, Vector2.ZERO, Vector2(500, 144))
	ficha.move_child(fondo, 0)
	_linea = ColorRect.new()
	_linea.position = Vector2(136, 14)
	_linea.size = Vector2(2, 116)
	_linea.color = Color("ba9253")
	_linea.mouse_filter = MOUSE_FILTER_IGNORE
	fondo.add_child(_linea)
	var hp: TextureProgressBar = hud.barra_vida
	rastro = ColorRect.new()
	rastro.color = Color("ffc674")
	rastro.position = hp.position + Vector2(5, 5)
	rastro.mouse_filter = MOUSE_FILTER_IGNORE
	ficha.add_child(rastro)
	ficha.move_child(rastro, hp.get_index())
	# La pista oscura queda debajo del daño pendiente.
	var pista := TextureRect.new()
	pista.texture = hp.texture_under
	pista.position = hp.position
	pista.size = hp.size
	pista.mouse_filter = MOUSE_FILTER_IGNORE
	ficha.add_child(pista)
	ficha.move_child(pista, rastro.get_index())
	hp.texture_under = null
	mana = Label.new()
	mana.position = Vector2(150, 89)
	mana.size = Vector2(330, 25)
	mana.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mana.add_theme_font_size_override("font_size", 16)
	mana.add_theme_constant_override("outline_size", 4)
	mana.mouse_filter = MOUSE_FILTER_IGNORE
	ficha.add_child(mana)
	_panel = _placa(self, Vector2.ZERO, Vector2(410, 76))
	_panel.set_anchors_preset(PRESET_CENTER_TOP)
	_panel.offset_left = -205
	_panel.offset_right = 205
	_panel.offset_top = 26
	_panel.offset_bottom = 102
	_panel.hide()
	rival = Label.new()
	rival.position = Vector2(16, 7)
	rival.size = Vector2(378, 32)
	rival.clip_text = true
	rival.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rival.add_theme_font_size_override("font_size", 22)
	rival.add_theme_color_override("font_color", Color("ffe3aa"))
	_panel.add_child(rival)
	salud = ProgressBar.new()
	salud.position = Vector2(18, 43)
	salud.size = Vector2(374, 16)
	salud.show_percentage = false
	salud.mouse_filter = MOUSE_FILTER_IGNORE
	for clave in ["fill", "background"]:
		var estilo := StyleBoxFlat.new()
		estilo.set_corner_radius_all(6)
		estilo.bg_color = Color("ee6857") if clave == "fill" else Color("372330")
		salud.add_theme_stylebox_override(clave, estilo)
	_panel.add_child(salud)
	set_process(false)

func _zona_segura() -> void:
	var segura := DisplayServer.get_display_safe_area()
	var pantalla := DisplayServer.screen_get_size()
	if segura.size.x <= 0 or segura.size.y <= 0 or pantalla.x <= 0 or pantalla.y <= 0:
		return
	var raiz := hud.get_node("Raiz") as Control
	var factor := get_viewport_rect().size / Vector2(pantalla)
	var margen := Vector2(segura.position) * factor
	var fin := Vector2(pantalla - segura.end) * factor
	raiz.offset_left = maxf(0.0, margen.x)
	raiz.offset_top = maxf(0.0, margen.y)
	raiz.offset_right = -maxf(0.0, fin.x)
	raiz.offset_bottom = -maxf(0.0, fin.y)


func poner_vida(valor: int, maximo: int) -> void:
	var ancho := 320.0 * clampf(float(valor) / maxi(maximo, 1), 0, 1)
	if valor == _actual and maximo == _maximo:
		return
	if descenso != null:
		descenso.kill()
	if valor < _actual:
		descenso = create_tween()
		descenso.tween_property(rastro, "size:x", ancho, 0.4).set_delay(0.16).set_trans(Tween.TRANS_QUAD)
	else:
		rastro.size = Vector2(ancho, 16)
	_actual = valor
	_maximo = maximo

func enfocar(o: Node, _danio: int) -> void:
	if not is_instance_valid(o) or not o.is_in_group("monstruos"):
		return
	objetivo = o
	_tiempo = 4.0
	_panel.show()
	set_process(true)
	_process(0.0)

func _process(delta: float) -> void:
	_tiempo -= delta
	if not is_instance_valid(objetivo) or _tiempo <= 0:
		_panel.hide()
		set_process(false)
		return
	var d: Dictionary = objetivo.datos
	salud.max_value = objetivo.vida_max
	salud.value = objetivo.vida
	var texto := "Nv. %d   %s   ·   %d%%" % [int(d.nivel), d.nombre, ceili(salud.ratio * 100.0)]
	if rival.text != texto:
		rival.text = texto
