extends Control
## Capa informativa sin captura de entradas. Las áreas interactivas originales se conservan.
var hud: Node
var objetivo: Node
var rival: Label
var porcentaje: Label
var rango: Label
var vida_anterior: ProgressBar
var _fijo := false
var _caida: Tween
var salud: ProgressBar
var mana: Label
var rastro: ColorRect
var descenso: Tween
var _tiempo := 0.0
var _actual := -1
var _maximo := -1
var _panel: Control
var _linea: ColorRect
## Placa del rival nueva (juego/hud/placa_rival.gd): tamaño propio en PC y en celular.
const PlacaRival := preload("res://juego/hud/placa_rival.gd")
const PLACA_PC := {"escala": 0.86}
const PLACA_CELULAR := {"escala": 1.1}
var placa: Control = null
var _alto_panel := 92.0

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
	_panel = _placa(self,Vector2.ZERO,Vector2(596,92))
	_panel.set_anchors_preset(PRESET_CENTER_TOP)
	_panel.offset_left = -298
	_panel.offset_right = 298
	_panel.hide()
	rango = _rotulo(Vector2(16,9),Vector2(136,34),19,Color("ffcb73"))
	rival = _rotulo(Vector2(152,9),Vector2(344,34),23,Color("fff3db"))
	porcentaje = _rotulo(Vector2(496,9),Vector2(82,34),23,Color.WHITE)
	porcentaje.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	vida_anterior = _barra(Color("ffbf63"),Color("321f32"))
	salud = _barra(Color("ee565c"),Color.TRANSPARENT)
	for i in range(1,10):
		var marca := ColorRect.new()
		marca.position = Vector2(17+56*i,54)
		marca.size = Vector2(3 if i==5 else 2,20)
		marca.color = Color("0b172dab")
		marca.mouse_filter = MOUSE_FILTER_IGNORE
		_panel.add_child(marca)
	_armar_placa()
	set_process(false)


## La barra plana del rival queda escondida y en su lugar va la placa con medallón, líquido y estados.
func _armar_placa() -> void:
	var c: Dictionary = PLACA_CELULAR if hud.tactil() else PLACA_PC
	var e := float(c.escala)
	for h in _panel.get_children():
		(h as CanvasItem).visible = false
	_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	placa = Control.new()
	placa.set_script(PlacaRival)
	placa.name = "PlacaRival"
	placa.scale = Vector2(e, e)
	_panel.add_child(placa)
	var ancho: float = PlacaRival.TAM.x * e
	_alto_panel = PlacaRival.TAM.y * e
	_panel.offset_left = -ancho / 2.0
	_panel.offset_right = ancho / 2.0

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

func _rotulo(pos: Vector2,tam: Vector2,fuente: int,color: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = tam
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.mouse_filter = MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size",fuente)
	l.add_theme_color_override("font_color",color)
	_panel.add_child(l)
	return l

func _barra(color: Color,fondo: Color) -> ProgressBar:
	var b := ProgressBar.new()
	b.position = Vector2(18,54)
	b.size = Vector2(560,20)
	b.show_percentage = false
	b.mouse_filter = MOUSE_FILTER_IGNORE
	for clave in ["fill","background"]:
		var e := StyleBoxFlat.new()
		e.set_corner_radius_all(5)
		e.bg_color = color if clave=="fill" else fondo
		b.add_theme_stylebox_override(clave,e)
	_panel.add_child(b)
	return b

func enfocar(o: Node, _danio: int) -> void:
	if not is_instance_valid(o) or not o.is_in_group("monstruos"):
		return
	# En campo abierto la barra del propio monstruo ya identifica a los rivales comunes.
	# Se conserva la placa de jefes, élites y encuentros de mazmorra.
	if hud.interfaz_compacta and o.datos.get("rango","normal") == "normal" and o.get_parent().get_script() != preload("res://juego3d/astra/caverna.gd"):
		if not _fijo:
			_panel.hide()
			set_process(false)
		return
	_fijo = o.get_parent().get_script() == preload("res://juego3d/astra/caverna.gd")
	var arriba := 98.0 if _fijo else 26.0
	_panel.offset_top = arriba
	_panel.offset_bottom = arriba+_alto_panel
	if o!=objetivo:
		if _caida:
			_caida.kill()
		var d: Dictionary = o.datos
		rango.text = ("JEFE  " if d.get("rango","")=="jefe" else "")+"Nv. %d"%int(d.nivel)
		rival.text = d.nombre
		salud.max_value = o.vida_max
		salud.value = o.vida
		vida_anterior.max_value = o.vida_max
		vida_anterior.value = o.vida
		if placa != null:
			var prog = hud.get("progreso")
			placa.nivel_jugador = int(prog.nivel) if prog != null else 0
			placa.poner_objetivo(o)
	objetivo = o
	_tiempo = 4.0
	_panel.show()
	set_process(true)
	_process(0.0)

func _process(delta: float) -> void:
	_tiempo -= delta
	if not is_instance_valid(objetivo) or (not _fijo and _tiempo<=0):
		_panel.hide()
		set_process(false)
		return
	var previa := salud.value
	salud.max_value = objetivo.vida_max
	salud.value = objetivo.vida
	if previa!=salud.value or vida_anterior.max_value!=salud.max_value:
		if _caida:
			_caida.kill()
		vida_anterior.max_value = salud.max_value
		if previa>salud.value:
			_caida = create_tween()
			_caida.tween_property(vida_anterior,"value",salud.value,0.32).set_delay(0.12)
		else:
			vida_anterior.value = salud.value
	if placa != null:
		placa.actualizar(objetivo)
	var texto := "%d%%" % ceili(salud.ratio*100.0)
	if porcentaje.text!=texto:
		porcentaje.text = texto
