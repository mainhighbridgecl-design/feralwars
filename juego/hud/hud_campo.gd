extends Control
## Disposición panorámica del cliente. Los datos vienen de la ficha, el mundo y la mochila del jugador.
const Ficha := preload("res://juego/hud/ficha_campo.gd")
const Barra := preload("res://juego/hud/barra_campo.gd")
const SOMBRA := Color("0a1b2ce8")
const FILETE := Color("edc47cb9")
const MARFIL := Color("fff7df")
const TECLAS := {"Personaje":"C", "Mochila":"I", "Forja":"U", "Mapa":"M"}
const GLIFOS := {"Forja":"forja", "Ajustes":"opciones", "Skills":"habilidades"}
var hud: Node
var ficha := Ficha.new()
var barra := Barra.new()
var lateral := Control.new()
var superior := Control.new()
var inferior := Control.new()
var mapa: TextureRect
var _zona: Label
var _plegado := false
var _movil := false
var _revision := 0.0
var _misiones: Button
var _iconos := {}
var _mostrar: Button
var _bendiciones: Control
var _zoom: Array[Button] = []
var _seguimiento: Control
var _pista: Label
var _detalle := false

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_movil = hud.tactil()
	_bendiciones = hud.get_node("Raiz/Bendiciones")
	_bendiciones.entrada.hide()
	hud.reloj_mundo.hide()
	hud.get_node("Raiz/PanelJugador").hide()
	ficha.hud = hud
	ficha.name = "Ficha"
	add_child(ficha)
	for seccion in [lateral,superior,inferior]:
		seccion.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(seccion)
	lateral.name = "MenuLateral"
	superior.name = "EsquinaMapa"
	inferior.name = "MenuInferior"
	_lado()
	_mapa()
	_menus()
	barra.hud = hud
	barra.name = "Acciones"
	add_child(barra)
	hud.barra_exp.value_changed.connect(func(_v): barra.queue_redraw())
	hud.barra_exp.changed.connect(barra.queue_redraw)
	hud.get_node("Raiz").move_child(_bendiciones,-1)
	# En móvil el chat abierto debe quedar delante de la misión y de sus accesos.
	if _movil: hud.get_node("Raiz").move_child(hud.chat,-1)

func _lado() -> void:
	lateral.position = Vector2(20,155 if _movil else 149)
	var paso := 53 if _movil else 42
	for i in 5:
		var t: String = ["Personaje","Mochila","Forja","Misiones","Mapa"][i]
		var b := _boton(lateral,t,Vector2(0,i*paso),Vector2(248,46) if _movil else Vector2(210,34),"pildora")
		if i == 3:
			_misiones = b
			b.pressed.connect(alternar_mision)
		elif i == 4: b.pressed.connect(_abrir_mapa)
		else: b.pressed.connect(hud.abrir_progreso.bind([0,2,4][i]))

func _mapa() -> void:
	superior.set_anchors_preset(PRESET_TOP_RIGHT)
	superior.position = Vector2(size.x,0)
	mapa = hud.get_node("Raiz/Minimapa")
	mapa.texture = null
	mapa.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mapa.offset_left = -215
	mapa.offset_right = -15
	mapa.offset_top = 44
	mapa.offset_bottom = 244
	mapa.draw.connect(_marco)
	_zona = Label.new()
	_zona.name = "Region"
	_zona.position = Vector2(-235,13)
	_zona.size = Vector2(240,30)
	_zona.clip_text = true
	_zona.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zona.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_zona.add_theme_font_size_override("font_size",15)
	_zona.add_theme_color_override("font_color",MARFIL)
	_zona.add_theme_constant_override("outline_size",2)
	_zona.mouse_filter = MOUSE_FILTER_IGNORE
	superior.add_child(_zona)
	_zona.text = "Feral Wars"
	superior.draw.connect(func():
		_caja(superior,Rect2(-228,12,223,31),Color("091a2df2"),4,Color("dfcca9b3"))
		for x in [-216,-17]: _rombo(superior,Vector2(x,27),4,MARFIL))
	for i in 2:
		var l := 42 if _movil else 26
		var b := _boton(superior, "+" if i==0 else "−",Vector2(-l-13,174+i*(l+4)),Vector2(l,l),"zoom")
		b.pressed.connect(_acercar.bind(1.25 if i == 0 else 0.8))
		_zoom.append(b)
	for i in 3:
		var t: String = ["Mapa","Misiones","Reloj"][i]
		var paso := 100 if _movil else 76
		var b := _boton(superior,t,Vector2(-239-(3-i)*paso,34),Vector2(paso,90 if _movil else 75),"circulo")
		b.pressed.connect([_abrir_mapa,alternar_mision,_reloj][i])

func _reloj() -> void:
	hud.reloj_mundo.visible = not hud.reloj_mundo.visible

func _acercar(factor: float) -> void:
	if is_instance_valid(hud.minimapa):
		hud.minimapa.zoom = clampf(hud.minimapa.zoom * factor, 0.62,3.9)

func _marco() -> void:
	var centro := mapa.size/2.0
	_anillo(mapa,centro,89)
	for i in 4:
		var d := Vector2.from_angle(i*PI/2)
		_rombo(mapa,centro+d*89,5.5,Color("3a2e29"))
		_rombo(mapa,centro+d*89,3.8,Color("f7d587"))

func _menus() -> void:
	inferior.set_anchors_preset(PRESET_BOTTOM_RIGHT)
	inferior.position = size
	var paso := 92 if _movil else 88
	for i in 5:
		var t: String = ["Personaje","Bolsa","Skills","Ocultar","Ajustes"][i]
		var b := _boton(inferior,t,Vector2(-14-(5-i)*paso,-405 if _movil else -104),Vector2(paso,90),"rombo")
		if i == 3:
			b.pressed.connect(_plegar)
			_mostrar = b
		else:
			b.pressed.connect(hud.abrir_progreso.bind([0,2,1,-1,3][i]))

func _plegar() -> void:
	_plegado = not _plegado
	if _plegado:
		hud.chat._entrada.release_focus()
		if _movil: hud.chat.abrir(false)
	for n in [lateral,superior,mapa,hud.chat]:
		n.visible = not _plegado
	_mostrar.tooltip_text = "Mostrar" if _plegado else "Ocultar"
	for b in inferior.get_children():
		b.visible = b == _mostrar or not _plegado
	_mostrar.queue_redraw()
	hud.reloj_mundo.hide()
	actualizar_seguimiento()

func _abrir_mapa() -> void:
	if is_instance_valid(hud.minimapa): hud.abrir_mapa()

func conectar_mision(panel: Control, pista: Label) -> void:
	_seguimiento = panel
	_pista = pista
	# La misión se mueve al área segura para que la ocultación y los márgenes se apliquen a todo el HUD.
	panel.reparent(lateral,false)
	panel.set_anchors_and_offsets_preset(PRESET_TOP_LEFT)
	panel.position = Vector2(0,270 if _movil else 217)
	panel.custom_minimum_size = Vector2(390 if _movil else 372,0)
	panel.minimum_size_changed.connect(panel.reset_size)
	panel.size = Vector2(390 if _movil else 372,0)
	panel.mouse_filter = MOUSE_FILTER_IGNORE
	actualizar_seguimiento()

func actualizar_seguimiento() -> void:
	if is_instance_valid(_pista):
		_pista.visible = _detalle and _pista.text != ""
		_seguimiento.reset_size()
	if is_instance_valid(_misiones): _misiones.queue_redraw()

func alternar_mision() -> void:
	if not is_instance_valid(_seguimiento) or not _seguimiento.visible:
		hud.avisar_botin("No hay una misión activa", MARFIL)
		return
	_detalle = not _detalle
	actualizar_seguimiento()

func _process(delta: float) -> void:
	_revision -= delta
	if _revision > 0.0: return
	_revision = 0.25
	if not is_instance_valid(hud.minimapa): return
	var mini = hud.minimapa
	var en_sala := is_instance_valid(mini.sala)
	for b in _zoom: b.visible = not en_sala and mini.visible
	var region := "Mazmorra" if en_sala else "Feral Wars"
	if not en_sala and is_instance_valid(mini.mundo) and mini.mundo.has_method("zona_en") and is_instance_valid(mini.jugador):
		var p: Vector3 = mini.jugador.global_position
		var zona: int = mini.mundo.zona_en(Vector2i(floori(p.x),floori(p.z)))
		if zona >= 0 and zona < mini.mundo.zonas.size(): region = mini.mundo.zonas[zona].nombre
	_zona.text = region
	var tam := 16
	while tam>11 and _zona.get_theme_default_font().get_string_size(region,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x>187: tam-=1
	if _zona.get_theme_font_size("font_size") != tam: _zona.add_theme_font_size_override("font_size",tam)

func _boton(padre: Control, t: String, pos: Vector2, tam: Vector2, estilo: String) -> Button:
	var b := Button.new()
	b.name = ("Mas" if t=="+" else "Menos") if estilo=="zoom" else t
	b.tooltip_text = "Habilidades" if t == "Skills" else t
	b.flat = true
	b.focus_mode = FOCUS_NONE
	b.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	b.position = pos
	b.size = tam
	for estado in ["normal","hover","pressed","focus"]:
		b.add_theme_stylebox_override(estado,StyleBoxEmpty.new())
	padre.add_child(b)
	b.draw.connect(_dibujar.bind(b,t,estilo))
	return b

func _dibujar(b: Button, t: String, estilo: String) -> void:
	var activo := b.is_hovered() or (t == "Misiones" and _detalle)
	var color := Color("21425aef") if activo else SOMBRA
	var tono := Color("ffe1a4") if activo else MARFIL
	var cx := b.size.x * 0.5
	var letra := (17 if estilo=="rombo" else 20) if _movil else 16
	var f := b.get_theme_default_font()
	if estilo == "pildora":
		_caja(b,Rect2(Vector2.ZERO,b.size), color,18,FILETE)
		_glifo(b,t,Vector2(24,b.size.y*0.5),Color("f4d398"))
		b.draw_line(Vector2(41,8),Vector2(41,b.size.y-8),Color("f6d28655"),1.0)
		b.draw_string(f,Vector2(49,b.size.y*0.5+letra*0.35),t,HORIZONTAL_ALIGNMENT_LEFT,-1,letra,tono)
		if not _movil and TECLAS.has(t):
			_caja(b,Rect2(b.size.x-34,6,23,22),Color("07131ea1"),4,Color("c2cbd05c"))
			b.draw_string(f,Vector2(b.size.x-34,22),TECLAS[t],HORIZONTAL_ALIGNMENT_CENTER,23,14,Color("f5d598"))
			return
		var v := Vector2(b.size.x-18, b.size.y*0.5)
		var a := Vector2(4,0)
		if t == "Misiones" and _detalle: a = Vector2(0,4)
		b.draw_polyline(PackedVector2Array([v-a+a.orthogonal(),v,v-a-a.orthogonal()]),FILETE,2,true)
	elif estilo == "zoom":
		_caja(b,Rect2(Vector2.ZERO,b.size),MARFIL,4,Color("4c423d"))
		b.draw_string(f,Vector2(0,cx+7),t,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,22,Color("242628"))
	else:
		var c := Vector2(cx,34 if _movil else 28)
		var r := 28.0 if _movil else 22.0
		if estilo=="circulo":
			b.draw_circle(c,r+3,Color("06121bb3"),true,-1,true)
			b.draw_circle(c,r+1.5,FILETE,true,-1,true)
			b.draw_circle(c,r,color,true,-1,true)
		else:
			_rombo(b,c,r+8,Color("06121bb3"))
			_rombo(b,c,r+6,FILETE)
			_rombo(b,c,r+4,color)
		_glifo(b,t,c,Color("ffe3ad") if not activo else Color.WHITE)
		var titulo := "Mostrar" if t=="Ocultar" and _plegado else t
		if t == "Skills": titulo = "Técnicas"
		var p := Vector2(0,85 if _movil else 71)
		while f.get_string_size(titulo,HORIZONTAL_ALIGNMENT_LEFT,-1,letra).x > b.size.x-3 and letra > 13: letra -= 1
		b.draw_string_outline(f,p,titulo,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,letra,4,Color("14141dd9"))
		b.draw_string(f,p,titulo,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,letra,tono)

func _glifo(b: Button,t: String,c: Vector2,color: Color) -> void:
	b.draw_set_transform(c,0.0,Vector2.ONE*(1.2 if _movil else 1.0))
	if GLIFOS.has(t):
		if not _iconos.has(t): _iconos[t] = load("res://arte/hud/tema/icono_%s.png" % GLIFOS[t])
		var tex: Texture2D = _iconos[t]
		b.draw_texture_rect(tex,Rect2(-12,-12,24,24),false,color)
	match t:
		"Personaje":
			b.draw_arc(Vector2(0,-5),4.4,0,TAU,20,color,1.8,true)
			b.draw_arc(Vector2(0,10),8.4,PI,TAU,20,color,1.8,true)
		"Mochila","Bolsa":
			b.draw_arc(Vector2(0,-6),4.0,PI,TAU,16,color,1.7,true)
			b.draw_rect(Rect2(-8,-6,16,15),color,false,1.7,true)
			b.draw_rect(Rect2(-4,2,8,6),color,false,1.5,true)
			b.draw_line(Vector2(-8,-2),Vector2(8,-2),color,1.6,true)
		"Mapa":
			b.draw_polyline(PackedVector2Array([Vector2(-10,-7),Vector2(-3,-10),Vector2(4,-7),Vector2(10,-10),Vector2(10,7),Vector2(4,10),Vector2(-3,7),Vector2(-10,10),Vector2(-10,-7)]),color,1.6,true)
			b.draw_line(Vector2(-3,-10),Vector2(-3,7),color,1.6)
			b.draw_line(Vector2(4,-7),Vector2(4,10),color,1.6)
		"Misiones":
			b.draw_rect(Rect2(-7,-8,14,18),color,false,1.8,true)
			b.draw_rect(Rect2(-4,-10,8,4),color)
			b.draw_line(Vector2(-4,0),Vector2(4,0),color,1.4)
			b.draw_line(Vector2(-4,4),Vector2(1,4),color,1.4)
		"Reloj":
			b.draw_arc(Vector2.ZERO,9.5,0,TAU,24,color,1.8,true)
			b.draw_polyline(PackedVector2Array([Vector2(0,-6),Vector2.ZERO,Vector2(4,3)]),color,2,true)
		"Ocultar":
			for k in [-1,1]: b.draw_arc(Vector2(0,k*7),13,PI*(k*0.5+0.70),PI*(k*0.5+1.30),24,color,1.6,true)
			b.draw_circle(Vector2.ZERO,3.5,color)
			if not _plegado: b.draw_line(Vector2(-9,9),Vector2(9,-9),color,1.8,true)
	b.draw_set_transform(Vector2.ZERO)

static func _anillo(n: Control,c: Vector2,r: float) -> void:
	n.draw_circle(c,r+3,Color("101420be"),true,-1,true)
	n.draw_arc(c,r,0,TAU,96,Color("e5d6ad"),3.0,true)
	n.draw_arc(c,r+1,PI,TAU*0.9,48,Color("fff8da"),1.5,true)

static func _rombo(n: Control,c: Vector2,r: float,color: Color) -> void:
	n.draw_colored_polygon(PackedVector2Array([c+Vector2(0,r),c+Vector2(r,0),c-Vector2(0,r),c-Vector2(r,0)]),color)

static func _caja(n: Control,r: Rect2, fondo: Color,radio: int,borde: Color) -> void:
	var st := StyleBoxFlat.new()
	st.bg_color = fondo
	st.border_color = borde
	st.set_border_width_all(1)
	st.set_corner_radius_all(radio)
	n.draw_style_box(st,r)
