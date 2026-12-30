extends Control
## Las activas siguen usando BotonTactil y RelojSlot. El resto son accesos del cliente.
const FONDO := Color("091a2af2")
const ORO := Color("e6be7d")
const BLANCO := Color("fff6e3")
const TONOS := ["db742d","239baa","c38e4b","cc4034","775ac6","c7975c","4988a6","cb843b","8e8945","a55a2a"]
const ACCESOS := [
	["Montar", "G", "monturas",-1], ["Mascotas","P","lince",8], ["Habilidades","K","habilidades",1],
	["Forja","U","forja",4], ["Batalla","B","batalla",5], ["Mercado","L","mercado",6]]
var hud: Node
var _movil := false
var _iconos := {}
var _items: Array[String] = []
var _rapidos: Array[Button] = []
var _activas: Array[Control] = []
var _costos := [0,0,0,0]
var _agotadas := [false,false,false,false]
var _seleccion := -1
var _ficha: Panel
var _nombre: Label
var _recursos: Label
var _descripcion: Label
var _lado := 56
var _inicio := -400
var _y := -73

func _ready() -> void:
	_movil = hud.tactil()
	set_anchors_preset(PRESET_CENTER_BOTTOM)
	position = Vector2(get_parent_control().size.x / 2,get_parent_control().size.y)
	mouse_filter = MOUSE_FILTER_IGNORE
	if _movil:
		_lado = 118
		_inicio = -252
		_y = -148
	for i in 4:
		var s: TextureRect = hud.slots_activas[i]
		var x := _inicio + i * (_lado + (10 if _movil else 5))
		_colocar(s,x,_y,_lado)
		var dibujo := Control.new()
		dibujo.name = "Icono"
		dibujo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		dibujo.mouse_filter = MOUSE_FILTER_IGNORE
		s.add_child(dibujo)
		s.move_child(dibujo,0)
		s.self_modulate.a = 0.0
		dibujo.draw.connect(_activa.bind(dibujo,i))
		_activas.append(dibujo)
		if not _movil:
			s.mouse_filter = MOUSE_FILTER_PASS
			s.mouse_default_cursor_shape = CURSOR_POINTING_HAND
			s.mouse_entered.connect(_ver_tecnica.bind(i))
			s.mouse_exited.connect(_cerrar_tecnica.bind(i))
	set_process(false)
	_soporte()
	if not _movil:
		_accesos()
		_preparar_ficha()
	else:
		_bendicion_movil()
	hud.barra_mana.value_changed.connect(_revisar_mana)
	var lado := 80 if _movil else 50
	for i in 3:
		var b := _boton("Consumible%d" % (i+1),Vector2((i-1)*(lado+5)-lado/2,_y-lado-12),Vector2(lado,lado))
		b.draw.connect(_consumible.bind(b,i))
		b.pressed.connect(_usar.bind(i))
		_rapidos.append(b)
	var xp := Control.new()
	xp.name = "Experiencia"
	xp.position = Vector2(-89, _y-lado-31)
	xp.size = Vector2(178,18)
	add_child(xp)
	hud.barra_exp.value_changed.connect(func(_v): xp.tooltip_text = "Experiencia  %d%%" % roundi(hud.barra_exp.ratio*100))
	actualizar()

## El fondo va detrás de los botones que viven en Raiz, incluidos los cuatro slots táctiles.
func _soporte() -> void:
	var fondo := Panel.new()
	fondo.name = "Bandeja"
	fondo.mouse_filter = MOUSE_FILTER_IGNORE
	fondo.z_index = -1
	fondo.position = Vector2(_inicio-8,_y-7)
	fondo.size = Vector2(518 if _movil else 833,_lado+14)
	fondo.add_theme_stylebox_override("panel",_marco(Color("071626d9"),Color("e7bf79a0"),11))
	add_child(fondo)


func _linea(y: int, alto: int, tam: int, tono: Color) -> Label:
	var l := Label.new()
	l.mouse_filter = MOUSE_FILTER_IGNORE
	l.position = Vector2(16,y)
	l.size = Vector2(350,alto)
	l.add_theme_font_size_override("font_size",tam)
	l.add_theme_color_override("font_color",tono)
	_ficha.add_child(l)
	return l


## Tamaño acotado para no cubrir al personaje, la mochila ni el chat.
func _preparar_ficha() -> void:
	_ficha = Panel.new()
	_ficha.name = "DetalleTecnica"
	_ficha.mouse_filter = MOUSE_FILTER_IGNORE
	_ficha.size = Vector2(382,154)
	_ficha.hide()
	var estilo := _marco(Color("08192bfa"),ORO,9)
	estilo.shadow_size = 8
	estilo.shadow_color = Color("01081870")
	_ficha.add_theme_stylebox_override("panel",estilo)
	add_child(_ficha)
	_nombre = _linea(5,34,26,ORO)
	_nombre.add_theme_font_override("font",preload("res://juego/fuentes/CrimsonText-SemiBold.ttf"))
	_nombre.clip_text = true
	_nombre.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_recursos = _linea(43,24,17,Color("9adaff"))
	_descripcion = _linea(73,72,17,BLANCO)
	_descripcion.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_descripcion.max_lines_visible = 3
	_descripcion.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS


func _ver_tecnica(i: int) -> void:
	var p: Progresion = hud.progreso
	if _movil or p == null or _ficha == null: return
	if _seleccion >= 0: _activas[_seleccion].queue_redraw()
	_seleccion = i
	var h := p.habilidad(p.activas[i])
	_nombre.text = "%d   %s" % [i+1,h.get("nombre","Ranura libre")]
	_descripcion.text = h.get("texto","Pulsa K para equipar una habilidad.")
	_recursos.visible = not h.is_empty()
	_ficha.position = Vector2(_inicio-60+61*i,_y-88-_ficha.size.y)
	_ficha.show()
	_actualizar_ficha()
	_activas[i].queue_redraw()
	set_process(true)


func _cerrar_tecnica(i: int) -> void:
	if _seleccion != i: return
	_ficha.hide()
	_seleccion = -1
	_activas[i].queue_redraw()
	set_process(false)


func _process(_delta: float) -> void:
	if _seleccion < 0: return
	if not hud.slots_activas[_seleccion].is_visible_in_tree() or is_instance_valid(hud.panel_progreso):
		_cerrar_tecnica(_seleccion)
	else:
		_actualizar_ficha()


func _actualizar_ficha() -> void:
	if not _recursos.visible: return
	var i := _seleccion
	var resta: float = hud._relojes[i].resto
	var estado := "Lista"
	if resta > 0:
		estado = "Recarga  %.1f s" % maxf(0.1,resta)
	elif _agotadas[i]:
		estado = "Falta SP"
	var texto := "%d SP    ·    %s" % [_costos[i],estado]
	if _recursos.text != texto:
		_recursos.text = texto
		_recursos.add_theme_color_override("font_color",Color("ffad87") if _agotadas[i] else Color("9adaff"))


func _revisar_mana(valor: float) -> void:
	for i in _activas.size():
		var falta: bool = valor < _costos[i]
		if _agotadas[i] != falta:
			_agotadas[i] = falta
			_activas[i].queue_redraw()


func _colocar(n: TextureRect,x: int,y: int,lado: int) -> void:
	n.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	n.set_anchors_preset(PRESET_CENTER_BOTTOM)
	n.offset_left = x
	n.offset_right = x+lado
	n.offset_top = y
	n.offset_bottom = y+lado
	n.pivot_offset = n.size/2
	n.cuadrado = true

func _boton(t: String,p: Vector2,tam: Vector2) -> Button:
	var b := Button.new()
	b.name = t
	b.tooltip_text = t
	b.flat = true
	b.focus_mode = FOCUS_NONE
	b.position = p
	b.size = tam
	b.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	for estado in ["normal","hover","pressed","focus"]:
		b.add_theme_stylebox_override(estado,StyleBoxEmpty.new())
	add_child(b)
	return b

func _accesos() -> void:
	for i in ACCESOS.size():
		var datos: Array = ACCESOS[i]
		var b := _boton(datos[0],Vector2(_inicio+(i+4)*61,_y),Vector2(56,56))
		if i == 0: b.pressed.connect(func(): hud.montura.emit())
		else: b.pressed.connect(hud.abrir_progreso.bind(datos[3]))
		b.draw.connect(_atajo.bind(b,i))
	var bend := _boton("Bendiciones",Vector2(223,_y),Vector2(62,56))
	bend.draw.connect(_sencillo.bind(bend,"Bono","✦"))
	bend.pressed.connect(func(): hud.get_node("Raiz/Bendiciones").entrada.pressed.emit())
	var ataque: TextureRect = hud.boton_ataque
	_colocar(ataque,292,_y,56)
	ataque.self_modulate.a = 0
	var icono := Control.new()
	icono.mouse_filter = MOUSE_FILTER_IGNORE
	icono.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	ataque.add_child(icono)
	icono.draw.connect(_sencillo.bind(icono,"Ataque","Clic"))
	var salto := _boton("Saltar",Vector2(355,_y),Vector2(70,56))
	salto.draw.connect(_sencillo.bind(salto,"Saltar","Espacio"))
	salto.button_down.connect(func(): hud.saltar.emit())
	salto.button_up.connect(func(): hud.salto_soltado.emit())

func actualizar() -> void:
	var p: Progresion = hud.progreso
	for i in _activas.size():
		var id: String = "" if p == null else p.activas[i]
		_costos[i] = 0 if id == "" else int(Lanzador.costo_mana(float(p.habilidad(id).get("mana",0)),p.nivel))
		_activas[i].queue_redraw()
	_revisar_mana(hud.barra_mana.value)
	if _seleccion >= 0: _ver_tecnica(_seleccion)
	if p == null: return
	_items.clear()
	var pociones: Array[String] = []
	for key in p.bolsa:
		if p.cuantos(key)>0 and Progresion.cosa(key).get("efecto","")=="curar":
			pociones.append(key)
	pociones.sort_custom(func(a,b): return Progresion.cosa(a).get("valor",0.0) > Progresion.cosa(b).get("valor",0.0))
	# La primera casilla prioriza la mayor cura disponible. El pergamino nunca cambia de sitio.
	_items.append(pociones[0] if not pociones.is_empty() else "pocion_1")
	_items.append(pociones[1] if pociones.size()>1 else ("pocion_2" if _items[0]=="pocion_1" else "pocion_1"))
	_items.append("pergamino_regreso")
	for i in _rapidos.size():
		var b := _rapidos[i]
		b.tooltip_text = str(Progresion.cosa(_items[i]).get("nombre","")) + "  ×" + str(p.cuantos(_items[i]))
		b.queue_redraw()

func _usar(i: int) -> void:
	if _items.is_empty() or hud.progreso == null: return
	var id := _items[i]
	if hud.progreso.cuantos(id) <= 0:
		hud.avisar_botin("Sin existencias en la mochila",BLANCO)
		return
	var juego := get_tree().get_first_node_in_group("usar_cosa")
	if is_instance_valid(juego) and juego.has_method("usar_cosa"):
		juego.usar_cosa(id)
		actualizar()

func _draw() -> void:
	var y := _y - (106 if _movil else 76)
	_caja(self,Rect2(-85,y-3,170,18),FONDO,Color("725644"),6)
	var expf: float = hud.barra_exp.ratio * 10.0
	for i in 10:
		var r := Rect2(-81 + 16.4*i,y,14,12)
		_caja(self,r,Color("433020"),Color("966436"),4)
		var cant := clampf(expf-i,0,1)
		if cant > 0:
			r.size.x *= cant
			_caja(self,r,Color("df8628"),Color("ffcf65"),4)
			draw_rect(Rect2(r.position+Vector2(2,1),Vector2(maxf(0,r.size.x-4),4)),Color("ffed94"))


func _bendicion_movil() -> void:
	if has_node("Bendiciones"): return
	var b := _boton("Bendiciones",Vector2(146,_y-84),Vector2(86,72))
	b.draw.connect(_sencillo.bind(b,"Bono","✦"))
	b.pressed.connect(func(): hud.get_node("Raiz/Bendiciones").entrada.pressed.emit())

func _consumible(b: Button,i: int) -> void:
	var color := Color(["7b2228","25559a","2b7850"][i])
	_fondo(b,color,b.is_hovered())
	if _items.is_empty(): return
	var id := _items[i]
	var n: int = hud.progreso.cuantos(id)
	var tex := Progresion.icono(id)
	if tex != null:
		b.draw_texture_rect(tex,Rect2(Vector2(3,2),b.size-Vector2(6,6)),false,Color.WHITE if n > 0 else Color("ffffff65"))
	var p := Vector2(1,b.size.y-2)
	var tam := 21 if _movil else 16
	b.draw_string_outline(get_theme_default_font(),p,str(n),HORIZONTAL_ALIGNMENT_RIGHT,b.size.x-4,tam,5,Color("110c11"))
	b.draw_string(get_theme_default_font(),p,str(n),HORIZONTAL_ALIGNMENT_RIGHT,b.size.x-4,tam,BLANCO)

func _sencillo(b: Control,t: String,atajo: String) -> void:
	_caja(b,Rect2(Vector2.ZERO,b.size),Color("20415a") if b is Button and b.is_hovered() else FONDO,Color("eed19ec7"),7)
	var f := get_theme_default_font()
	b.draw_string(f,Vector2(0,34 if _movil else 26),t,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,19 if _movil else 15,BLANCO)
	b.draw_string(f,Vector2(0,58 if _movil else 46),atajo,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,19 if _movil else 14,ORO)

func _atajo(b: Button,i: int) -> void:
	_fondo(b,Color(TONOS[i+4]),b.is_hovered())
	var t: String = ACCESOS[i][2]
	var ruta := "res://arte/hud/tema/icono_%s.png" % t
	if i < 2: ruta = "res://arte/hud/monturas/%s.png" % ("lobo" if i==0 else "lince")
	if not _iconos.has(ruta): _iconos[ruta] = load(ruta)
	var tex: Texture2D = _iconos[ruta]
	var m := 3 if i < 2 else 7
	var r := Rect2(m,m-1,56-m*2,56-m*2)
	b.draw_texture_rect(tex,Rect2(r.position+Vector2(1,2),r.size),false,Color("2a1622c0"))
	b.draw_texture_rect(tex,r,false,Color.WHITE if i<2 else BLANCO)
	_tecla(b,ACCESOS[i][1])

func _activa(b: Control,i: int) -> void:
	var p: Progresion = hud.progreso
	var id: String = "" if p==null else p.activas[i]
	var indice := ["tajo_giratorio","embestida","estocada_del_leon","golpe_partidor","corte_del_rey","torbellino_de_acero"].find(id.trim_prefix("maine_coon__"))
	_fondo(b, Color(TONOS[indice if indice>=0 else i]) if not id.is_empty() else Color("473f43"),i==_seleccion)
	if indice >= 0:
		b.draw_set_transform(Vector2.ZERO,0,Vector2.ONE*(b.size.x/56.0))
		_espada(b,indice)
		b.draw_set_transform(Vector2.ZERO,0)
	else:
		var s: TextureRect = hud.slots_activas[i]
		if s.texture != null: b.draw_texture_rect(s.texture, Rect2(Vector2(2,2),b.size-Vector2(4,4)),false)
	if _agotadas[i]:
		_caja(b,Rect2(Vector2.ONE,b.size-Vector2(2,2)),Color("071b36aa"),Color("74b9fe"),5)
		var r := 10.0 if _movil else 6.0
		var c := Vector2(r+5,r*2.0+4)
		b.draw_circle(c,r,Color("74ccff"),true,-1,true)
		b.draw_colored_polygon(PackedVector2Array([c+Vector2(-r,0),c+Vector2(r,0),c-Vector2(0,2*r)]),Color("74ccff"))
	elif i == _seleccion:
		_caja(b,Rect2(Vector2.ZERO,b.size).grow(2),Color("ffedaf18"),Color("ffeda4"),6)
	if not _movil: _tecla(b,str(i+1))

## Hojas, arcos y destellos en el icono de cada técnica del mandoble.
func _espada(n: Control,indice: int) -> void:
	var luz := Color("fff9cc")
	var fuego := Color("ffb43f") if indice not in [1,5] else Color("62e9fd")
	if indice in [0,4,5]:
		for k in 3:
			var rad := 20-k*5
			n.draw_arc(Vector2(28,26),rad,0.2+k*2.0,4.8+k*2.0,32,Color("ff812c") if indice != 5 else Color("3b9ae7"),5,true)
			n.draw_arc(Vector2(28,25),rad,0.2+k*2.0,4.4+k*2.0,32,luz,2,true)
	if indice == 1 or indice == 2:
		for j in 4:
			var p := Vector2(6,27+5*j)
			n.draw_line(p,p+Vector2(32-j*4,-21),fuego,2,true)
	if indice == 3:
		for j in 5:
			var v := Vector2.from_angle(-2.7+j*0.55)
			n.draw_line(Vector2(32,41),Vector2(32,41)+v*(24 if j%2==0 else 15),fuego,3,true)
	var angulo: float = [0.75,1.05,0.45,-0.56,0.78,-0.9][indice]
	for k in (2 if indice == 4 else 1):
		var eje := Vector2.UP.rotated(angulo if k==0 else -angulo)
		var lado := eje.orthogonal()
		var centro := Vector2(27,24)
		var a := centro-eje*9
		var punta := centro+eje*22
		n.draw_line(a-eje*10,a+eje*8,Color("38202a"),7,true)
		n.draw_line(a-eje*10,a,fuego,3,true)
		n.draw_colored_polygon(PackedVector2Array([a+lado*5,a-lado*5,punta]),Color("a0c5e6"))
		n.draw_colored_polygon(PackedVector2Array([a,a-lado*5,punta]),Color.WHITE)
		n.draw_line(a-lado*10,a+lado*10,Color("6e3121"),6,true)
		n.draw_line(a+eje-lado*10,a+eje+lado*10,Color("ffcd5b"),3,true)
		n.draw_circle(a,3,Color("feeeaf"))
		n.draw_line(punta-Vector2(5,0),punta+Vector2(5,0),luz,1.5,true)
		n.draw_line(punta-Vector2(0,5),punta+Vector2(0,5),luz,1.5,true)

func _tecla(n: Control,t: String) -> void:
	var c := n.size.x/2
	_caja(n,Rect2(c-12,n.size.y-11,24,20),Color("13121bf0"),Color("f9d591ba"),4)
	n.draw_string(get_theme_default_font(),Vector2(c-12,n.size.y+4),t,HORIZONTAL_ALIGNMENT_CENTER,24,14,Color.WHITE)

func _fondo(n: Control,tono: Color,brilla: bool) -> void:
	var rect := Rect2(Vector2.ZERO,n.size)
	_caja(n,rect.grow(1),Color("19131be6"),Color("392635"),7)
	_caja(n,rect,tono.darkened(0.54), Color("fff6bf") if brilla else ORO,6)
	for i in 6:
		var factor := i/6.0
		n.draw_circle(n.size*0.5,n.size.x*(0.45 - factor*0.34),tono.darkened(0.37*(1-factor)).lightened(factor*0.23),true,-1,true)
	n.draw_line(Vector2(6,2),Vector2(n.size.x-6,2),Color("fff6cb8f"),1.6,true)

static func _caja(n: Control,r: Rect2,color: Color,borde: Color,radio: int) -> void:
	n.draw_style_box(_marco(color,borde,radio),r)

static func _marco(color: Color,borde: Color,radio: int) -> StyleBoxFlat:
	var st := StyleBoxFlat.new()
	st.bg_color = color
	st.border_color = borde
	st.set_border_width_all(1)
	st.set_corner_radius_all(radio)
	return st
