extends Control
## Ficha compacta. Las barras leen el estado del HUD, incluido el retraso tras un impacto.
const CREMA := Color("fff5de")
const MARCO := Color("eed29c")
const TINTA := Color("211f25")
const ROSTRO := preload("res://juego/hud/colmillos_retrato.gdshader")
var hud: Node
var retrato: TextureRect
var nivel := 1
var _rastro := 0.0
var _vida := -1.0
var _golpe := 0.0
var _sin_mana := 0.0
var _fuente := FontVariation.new()
var _trazo := StyleBoxFlat.new()

func _ready() -> void:
	position = Vector2(20,19)
	size = Vector2(410,108)
	if hud.tactil(): scale = Vector2.ONE * 1.17
	mouse_filter = MOUSE_FILTER_STOP
	mouse_default_cursor_shape = CURSOR_POINTING_HAND
	_fuente.base_font = preload("res://juego/fuentes/Montserrat.ttf")
	_fuente.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 690}
	retrato = TextureRect.new()
	retrato.name = "Rostro"
	retrato.position = Vector2(5,6)
	retrato.size = Vector2(88,88)
	retrato.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	retrato.mouse_filter = MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = ROSTRO
	mat.set_shader_parameter("fondo", Color("c0a87c"))
	retrato.material = mat
	add_child(retrato)
	hud.boton_progreso.reparent(self,false)
	hud.boton_progreso.position = Vector2(77,4)
	hud.boton_progreso.size = Vector2(16,16)
	actualizar()

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		hud.abrir_progreso()
		accept_event()

func actualizar() -> void:
	retrato.texture = hud.get_node("Raiz/PanelJugador/Retrato").texture
	var v: float = hud.barra_vida.ratio
	if _vida < 0 or v > _vida:
		_rastro = v
	elif _vida > v:
		_golpe = 0.55
	_vida = v
	tooltip_text = "%s · %s\nEXP %s / %s" % [hud.nombre.text,hud.clase.text,int(hud.barra_exp.value),int(hud.barra_exp.max_value)]
	set_process(_golpe > 0 or _sin_mana > 0 or _vida < 0.25)
	queue_redraw()

func avisar_sin_mana() -> void:
	_sin_mana = 0.42
	set_process(true)

func _process(delta: float) -> void:
	_golpe = maxf(0,_golpe - delta)
	_sin_mana = maxf(0,_sin_mana - delta)
	if _golpe < 0.4: _rastro = lerpf(_vida,_rastro,maxf(0.0,1.0-13.0*delta)) if _golpe > 0 else _vida
	queue_redraw()
	set_process(_golpe > 0 or _sin_mana > 0 or _vida < 0.25)

func _pista(rect: Rect2, color: Color, radio: int) -> void:
	_trazo.bg_color = color
	_trazo.set_corner_radius_all(radio)
	draw_style_box(_trazo, rect)

func _barra(y: float, titulo: String, b: Range, base: Color, tono: Color, brillo: Color) -> void:
	var ancho := 292.0
	var r := Rect2(110,y,ancho,24)
	_pista(r.grow(2),Color("1b1320b0"),14)
	_pista(r, MARCO,12)
	_pista(r.grow(-1.5), Color("201e2aea"),11)
	r = r.grow(-2.5)
	if titulo == "HP" and _rastro > b.ratio:
		_pista(Rect2(r.position, Vector2(r.size.x*_rastro, r.size.y)),Color("ffb453"),10)
	var l := r.size.x * b.ratio
	if l > 0:
		_pista(Rect2(r.position, Vector2(l,r.size.y)), base,10)
		if l > 4:
			_pista(Rect2(r.position+Vector2(1,1), Vector2(l-2,14)), tono,7)
			_pista(Rect2(r.position+Vector2(2,2), Vector2(l-4,6)), brillo,4)
	var texto := "%s / %s" % [hud._miles(int(b.value)),hud._miles(int(b.max_value))]
	for rotulo in [titulo,texto]:
		var w := _fuente.get_string_size(rotulo,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x
		var p := Vector2(126 if rotulo == titulo else 388-w,y+17)
		draw_string_outline(_fuente,p,rotulo,HORIZONTAL_ALIGNMENT_LEFT,-1,15,3,Color("21101ca8"))
		draw_string(_fuente,p,rotulo,HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color.WHITE)

func _draw() -> void:
	var especialidad: String = hud.clase.text.get_slice(" · ",1) if " · " in hud.clase.text else hud.clase.text
	var texto := "%s   |   Nv %d   ·   %s" % [hud.nombre.text,nivel,especialidad]
	var tam := 16
	while tam > 13 and _fuente.get_string_size(texto,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x > 267:
		tam -= 1
	if _fuente.get_string_size(texto,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x > 267:
		texto = "%s    |    Nivel %d" % [hud.nombre.text,nivel]
	var ancho := clampf(_fuente.get_string_size(texto,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x+55,216,316)
	_pista(Rect2(77,2,ancho+18,31),Color("30232380"),16)
	_pista(Rect2(77,1,ancho+18,29),CREMA,15)
	for x in [113.0,ancho+82]:
		draw_colored_polygon(PackedVector2Array([Vector2(x-4,15), Vector2(x,10), Vector2(x+4,15), Vector2(x,20)]), Color("49382f"))
	draw_string(_fuente,Vector2(124,21),texto,HORIZONTAL_ALIGNMENT_LEFT,-1,tam,TINTA)
	var pulso := maxf(maxf(0,_golpe-0.32)*3.0,0.23 + sin(Time.get_ticks_msec()*0.008)*0.21 if _vida < 0.25 else 0.0)
	_barra(40,"HP",hud.barra_vida,Color("79172b"),Color("bb3341").lerp(Color("ff8966"),pulso),Color("ffbfb640"))
	_barra(71,"SP",hud.barra_mana,Color("183e80"),Color("3467ac").lerp(Color("fb625e"),_sin_mana*2),Color("bbe6ff40"))
	var c := Vector2(49,50)
	draw_circle(c+Vector2(0,2),55,Color("07131dee"),true,-1,true)
	var xp: float = hud.barra_exp.ratio
	if xp > 0:
		var fin := TAU*xp - PI/2
		draw_arc(c,52,-PI/2,fin,96,Color("ffba4b"),3.6,true)
		draw_circle(c + Vector2.from_angle(fin)*52,2.8,Color("fff4b0"),true,-1,true)
	draw_circle(c,49,MARCO,true,-1,true)
	draw_arc(c,46,0,TAU,80,Color("5f5145"),3,true)
	draw_arc(c,48,PI,TAU*0.93,50,Color("fffae0"),2,true)
