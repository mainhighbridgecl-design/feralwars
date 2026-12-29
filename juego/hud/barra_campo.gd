extends Control
## Las activas siguen usando BotonTactil y RelojSlot. El resto son accesos del cliente.
const FONDO := Color("151821ef")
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
	if not _movil: _accesos()
	else: _bendicion_movil()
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
	var caras := preload("res://juego/hud/caras_totem.gd").new()      # las del Chamán del Mastín tibetano; con cualquier otro no se ve
	caras.hud = hud
	caras.movil = _movil
	caras.position = Vector2(-192, _y - 40) if _movil else Vector2(_inicio + 119, _y - 38)
	add_child(caras)
	hud.barra_exp.value_changed.connect(func(_v): xp.tooltip_text = "Experiencia  %d%%" % roundi(hud.barra_exp.ratio*100))
	actualizar()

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
		var n: Control = hud.slots_activas[i]
		n.tooltip_text = "Habilidad vacía" if id == "" else str(p.habilidad(id).get("nombre",id))
		_activas[i].queue_redraw()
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
	_caja(b,Rect2(Vector2.ZERO,b.size),FONDO,Color("eee3c7bb"),7)
	var f := get_theme_default_font()
	b.draw_string(f,Vector2(0,26),t,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,15,BLANCO)
	b.draw_string(f,Vector2(0,46),atajo,HORIZONTAL_ALIGNMENT_CENTER,b.size.x,13,ORO)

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
	_fondo(b, Color(TONOS[indice if indice>=0 else i]) if not id.is_empty() else Color("473f43"),false)
	if indice >= 0:
		b.draw_set_transform(Vector2.ZERO,0,Vector2.ONE*(b.size.x/56.0))
		_espada(b,indice)
		b.draw_set_transform(Vector2.ZERO,0)
	else:
		var s: TextureRect = hud.slots_activas[i]
		if s.texture != null: b.draw_texture_rect(s.texture, Rect2(Vector2(2,2),b.size-Vector2(4,4)),false)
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
	var st := StyleBoxFlat.new()
	st.bg_color = color
	st.border_color = borde
	st.set_border_width_all(1)
	st.set_corner_radius_all(radio)
	n.draw_style_box(st,r)
