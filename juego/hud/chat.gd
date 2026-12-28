extends Control
## Chat: canales Global, Local (cerca), Party, Gremio y Comercio, más los avisos del sistema. Lo reparte el servidor
## (servidor/modulos/gatos_vs_perros.lua: OP_CHAT, OP_SOCIAL_ACCION); aquí se muestra y se escribe.
##   PC:      siempre a la vista abajo a la izquierda; Enter para escribir y mandar, Esc para dejar de escribir.
##   Celular: un botón "Chat" (con cuántos mensajes nuevos hay) abre el chat encima del juego; se cierra con X.
## En las pestañas Party y Gremio se ve quiénes son y están los botones para invitar, aceptar, crear y salir.
## Los arreglos de PC y de celular van por separado (uno no cambia al otro).

const CANALES := [["global", "Global"], ["local", "Local"], ["party", "Party"], ["gremio", "Gremio"], ["comercio", "Comercio"]]
const COLOR := {"global": Color(0.95, 0.93, 0.88), "local": Color(0.72, 0.95, 0.65), "party": Color(0.55, 0.78, 1.0),
	"gremio": Color(0.6, 1.0, 0.8), "comercio": Color(1.0, 0.75, 0.4), "sistema": Color(1.0, 0.88, 0.45)}
const MAX_MENSAJES := 120

var celular := false
var compacto := false
var _todos := false  # filtro de lectura, nunca se envía «todo» al servidor
var _resumen: RichTextLabel
var canal := "global"
var _mensajes: Array = []             # [{canal, nombre, bando, texto}]
var _invitacion := {}                 # la última invitación que llegó {tipo, de, nombre}
var _modo_texto := ""                 # "" chatear · "party_invitar" · "gremio_invitar" · "gremio_crear"
var _nuevos := 0
var _pendientes := {}
var _borradores := {}
var consejo: CanvasLayer

func _estilo(color: Color, borde: Color) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = color
	e.border_color = borde
	e.set_corner_radius_all(8)
	e.set_border_width_all(1)
	e.content_margin_left = 5
	e.content_margin_right = 5
	return e

func _vestir(b: Button, activo := false) -> void:
	if compacto and b in _pestanas.values():
		b.add_theme_stylebox_override("normal",_estilo(Color("f5ecd3") if activo else Color("151e24d9"),Color("efe1c866")))
		b.add_theme_stylebox_override("hover",_estilo(Color("3a454d"),Color("e4c991")))
		b.add_theme_stylebox_override("pressed",_estilo(Color("403c39"),Color("ffeac6")))
		b.add_theme_color_override("font_color",Color("322924") if activo else Color("f4ecde"))
		b.add_theme_color_override("font_hover_color",Color.WHITE)
		return
	var normal := _estilo(Color("213e58") if activo else Color("16263b"),Color("d9ae64") if activo else Color("384e64"))
	normal.border_width_bottom = 3 if activo else 1
	b.add_theme_stylebox_override("normal",normal)
	b.add_theme_stylebox_override("hover",_estilo(Color("264660"),Color("79d8cf")))
	b.add_theme_stylebox_override("pressed",_estilo(Color("18364e"),Color("ffce7b")))
	b.add_theme_color_override("font_color",Color("ffe1a1") if activo else Color("d6e7f5"))

func _leer(c: String) -> void:
	if _todos: _pendientes.clear()
	else: _pendientes.erase(c)
	_contar()

func _pendiente(c: String) -> void:
	if _pestanas.has(c) and ((canal!=c and not _todos) or not _panel.visible):
		_pendientes[c] = mini(99,int(_pendientes.get(c,0))+1)
		_contar()


var _panel: Panel = null
var _pestanas := {}
var _info: Control = null
var _log: RichTextLabel = null
var _entrada: LineEdit = null
var _boton_abrir: Button = null


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_armar()
	Red.chat_msg.connect(_llego)
	Red.social.connect(func(_d) -> void: _armar_info())
	Red.invitacion.connect(_invitado)
	if not Red.en_mundo:
		_agregar({"canal": "sistema", "texto": "El chat necesita conexión al servidor."})


func _armar() -> void:
	_panel = Panel.new()
	_panel.name = "PanelChat"
	var fondo := StyleBoxFlat.new()
	fondo.bg_color = Color("0b1628f7" if celular else "0b1628d9")
	fondo.border_color = Color("8a775a")
	fondo.set_border_width_all(2)
	fondo.set_corner_radius_all(12)
	_panel.add_theme_stylebox_override("panel", fondo)
	if celular:
		_panel.position = Vector2(20, 330)              # bajo el reloj y sobre el joystick
		_panel.size = Vector2(720, 380)
		_panel.visible = false
	else:
		_panel.position = Vector2(20, 806)
		_panel.size = Vector2(540, 254)
	add_child(_panel)
	var tam_letra := 22 if celular else 18
	var x := 10.0
	for c in CANALES:
		var b := Button.new()
		b.text = c[1]
		b.name = "Canal_" + c[0]
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 20 if celular else 16)
		b.position = Vector2(x, 8)
		b.size = Vector2(118 if celular else 96, 44 if celular else 32)
		var clave: String = c[0]
		b.pressed.connect(func() -> void: _elegir(clave))
		_panel.add_child(b)
		_pestanas[clave] = b
		x += b.size.x + 6
	if celular:
		var cerrar := Button.new()
		cerrar.name = "Cerrar"
		cerrar.text = "X"
		cerrar.focus_mode = Control.FOCUS_NONE
		cerrar.add_theme_font_size_override("font_size", 26)
		cerrar.position = Vector2(_panel.size.x - 62, 8)
		cerrar.size = Vector2(52, 48)
		cerrar.pressed.connect(func() -> void: abrir(false))
		_vestir(cerrar)
		_panel.add_child(cerrar)
	var arriba := 64.0 if celular else 46.0
	var alto_info := 50.0 if celular else 34.0
	var alto_entrada := 48.0 if celular else 38.0
	_info = Control.new()
	_info.position = Vector2(10, arriba)
	_info.size = Vector2(_panel.size.x - 20, alto_info)
	_info.mouse_filter = MOUSE_FILTER_PASS
	_panel.add_child(_info)
	_log = RichTextLabel.new()
	_log.name = "Log"
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.add_theme_font_size_override("normal_font_size", tam_letra)
	_log.add_theme_font_size_override("bold_font_size", tam_letra)
	_log.position = Vector2(12, arriba + alto_info + 4)
	_log.size = Vector2(_panel.size.x - 24, _panel.size.y - arriba - alto_info - alto_entrada - 22)
	_log.mouse_filter = MOUSE_FILTER_PASS
	_panel.add_child(_log)
	_entrada = LineEdit.new()
	_entrada.name = "Entrada"
	_entrada.max_length = 140
	_entrada.add_theme_font_size_override("font_size", tam_letra)
	_entrada.position = Vector2(10, _panel.size.y - alto_entrada - 10)
	_entrada.size = Vector2(_panel.size.x - (150 if celular else 120), alto_entrada)
	_entrada.text_submitted.connect(func(_t) -> void: _enviar())
	_entrada.add_theme_stylebox_override("normal",_estilo(Color("0b1423"),Color("364963")))
	_entrada.add_theme_stylebox_override("focus",_estilo(Color("15283b"),Color("69d6ca")))
	_entrada.add_theme_color_override("font_placeholder_color",Color("adbed2"))
	_panel.add_child(_entrada)
	var env := Button.new()
	env.text = "Enviar"
	env.name = "Enviar"
	env.focus_mode = Control.FOCUS_NONE
	env.add_theme_font_size_override("font_size", tam_letra)
	env.position = Vector2(_panel.size.x - (132 if celular else 102), _panel.size.y - alto_entrada - 10)
	env.size = Vector2(122 if celular else 92, alto_entrada)
	env.pressed.connect(_enviar)
	_vestir(env,true)
	_panel.add_child(env)
	if celular:
		_boton_abrir = Button.new()
		_boton_abrir.name = "AbrirChat"
		_boton_abrir.text = "Chat"
		_boton_abrir.focus_mode = Control.FOCUS_NONE
		_boton_abrir.add_theme_font_size_override("font_size", 24)
		_boton_abrir.position = Vector2(44, 380)      # bajo el reloj del mundo
		_boton_abrir.size = Vector2(110, 62)
		_boton_abrir.pressed.connect(func() -> void: abrir(not _panel.visible))
		_vestir(_boton_abrir,true)
		add_child(_boton_abrir)
	if compacto: _compactar(env)
	_elegir("global")


func sistema(texto: String) -> void:
	_agregar({"canal":"sistema","texto":texto})


func _compactar(env: Button) -> void:
	_panel.set_anchors_preset(PRESET_BOTTOM_LEFT)
	_panel.offset_left = 20
	_panel.offset_right = 740 if celular else 440
	_panel.offset_bottom = -360 if celular else -18
	_panel.offset_top = _panel.offset_bottom - (342 if celular else 151)
	var fondo := _estilo(Color("11191af2") if celular else Color("12191bd1"),Color("f1e1b654"))
	fondo.set_corner_radius_all(4)
	_panel.add_theme_stylebox_override("panel",fondo)
	var todo := Button.new()
	todo.name = "Canal_todo"
	todo.text = "Todo"
	todo.focus_mode = FOCUS_NONE
	todo.pressed.connect(_elegir.bind("todo"))
	_panel.add_child(todo)
	_pestanas["todo"] = todo
	var orden := ["todo","global","party","local","gremio","comercio"]
	var x := 0.0
	for i in orden.size():
		var b: Button = _pestanas[orden[i]]
		b.add_theme_font_size_override("font_size",20 if celular else 14)
		b.position = Vector2(x,-49 if celular else -29)
		b.clip_text = true
		b.size = Vector2(105 if celular else [54,76,63,57,71,89][i],49 if celular else 29)
		x += b.size.x + (6 if celular else 2)
	if celular:
		_panel.get_node("Cerrar").position = Vector2(666,-50)
		_entrada.position.y = 284
		env.position.y = 284
		_boton_abrir.set_anchors_preset(PRESET_BOTTOM_LEFT)
		_boton_abrir.offset_left = 20
		_boton_abrir.offset_right = 172
		_boton_abrir.offset_top = -429
		_boton_abrir.offset_bottom = -370
		_resumen = RichTextLabel.new()
		_resumen.mouse_filter = MOUSE_FILTER_IGNORE
		_resumen.bbcode_enabled = true
		_resumen.set_anchors_preset(PRESET_BOTTOM_LEFT)
		_resumen.offset_left = 178
		_resumen.offset_right = 628
		_resumen.offset_bottom = -370
		_resumen.offset_top = -429
		_resumen.scroll_following = true
		_resumen.add_theme_font_size_override("normal_font_size",17)
		_resumen.add_theme_font_size_override("bold_font_size",17)
		_resumen.add_theme_stylebox_override("normal",_estilo(Color("131d22cc"),Color("d9c5a160")))
		add_child(_resumen)
	else:
		for tipo in ["normal_font_size","bold_font_size"]: _log.add_theme_font_size_override(tipo,15)
		_log.add_theme_constant_override("line_separation",2)
		_entrada.add_theme_font_size_override("font_size",15)
		_entrada.position = Vector2(7,116)
		_entrada.size = Vector2(369,29)
		env.position = Vector2(379,116)
		env.text = "➤"
		env.size = Vector2(34,29)
		env.tooltip_text = "Enviar"
		env.clip_text = true
		env.add_theme_font_size_override("font_size",17)
		env.add_theme_stylebox_override("normal",_estilo(Color("101719bd"),Color("d5c6a23b")))
		env.add_theme_color_override("font_color",Color("f6eed7"))
		_entrada.add_theme_stylebox_override("normal",_estilo(Color("0c1115c9"),Color("d5c6a246")))
		_entrada.add_theme_color_override("font_placeholder_color",Color("c3bfaf"))
	_info.position.y = 4
	_log.position.x = 10
	_log.size.x = _panel.size.x - 16
	_log.get_v_scroll_bar().custom_minimum_size.x = 10
	_log.get_v_scroll_bar().add_theme_stylebox_override("grabber",_estilo(Color("dfd8c5"),Color("e7e1d4")))


func abrir(si: bool) -> void:
	_panel.visible = si
	if compacto and celular:
		_boton_abrir.visible = not si
		_resumen.visible = not si
		if not si: _entrada.release_focus()
	if si:
		_leer(canal)


func _contar() -> void:
	_nuevos = 0
	for c in CANALES:
		var n := int(_pendientes.get(c[0],0))
		_nuevos += n
		var b: Button = _pestanas[c[0]]
		var nombre: String = {"global":"General","party":"Grupo"}.get(c[0],c[1]) if compacto else c[1]
		b.text = nombre + (" •" if n>0 else "")
		b.tooltip_text = "%d sin leer" % n if n>0 else ""
		var activo := Color("322924") if compacto else Color("ffe1a1")
		b.add_theme_color_override("font_color",Color("6cf3d2") if n>0 and canal!=c[0] else (activo if canal==c[0] and not _todos else Color("f5eddd")))
	if _boton_abrir:
		_boton_abrir.text = "Chat" if _nuevos == 0 else "Chat (%d)" % mini(_nuevos, 99)


func _elegir(c: String) -> void:
	if _modo_texto=="":
		_borradores[canal] = _entrada.text
	_todos = compacto and c == "todo"
	if _todos: c = "global"
	canal = c
	_entrada.text = _borradores.get(c,"")
	_entrada.caret_column = _entrada.text.length()
	_modo_texto = ""
	for k in _pestanas:
		_vestir(_pestanas[k], k==("todo" if _todos else c))
	if _panel.visible:
		_leer(c)
	else:
		_contar()
	if compacto and not celular:
		var social := c in ["party","gremio"]
		_panel.offset_top = -224 if social else -169
		_entrada.position.y = _panel.size.y - 35
		_panel.get_node("Enviar").position.y = _entrada.position.y
	var arriba := _info.position.y+4
	if c in ["party","gremio"]:
		arriba += _info.size.y+8
	_log.position.y = arriba
	_log.size.y = _entrada.position.y-arriba-5
	_armar_info()
	_redibujar_log()
	_poner_ayuda()


func _poner_ayuda() -> void:
	var ayuda := {"": "Escribe en %s…" % _nombre_canal(canal), "party_invitar": "Nombre del jugador a invitar",
		"gremio_invitar": "Nombre del jugador a invitar", "gremio_crear": "Nombre del gremio (3 a 20 letras)"}
	_entrada.placeholder_text = ayuda.get(_modo_texto, "")
	if compacto and _modo_texto=="": _entrada.placeholder_text = "Escribe en General…" if _todos else "Escribe un mensaje…"


static func _nombre_canal(c: String) -> String:
	for x in CANALES:
		if x[0] == c:
			return str(x[1])
	return c


func _enviar() -> void:
	var t := _entrada.text.strip_edges()
	if t == "":
		_entrada.release_focus()
		return
	if _modo_texto != "":
		Red.accion_social(_modo_texto, t)
		_entrada.text = _borradores.get(canal,"")
		_modo_texto = ""
		_poner_ayuda()
		return
	if not Red.en_mundo:
		_agregar({"canal": "sistema", "texto": "Sin conexión: no se puede mandar."})
		return
	_entrada.clear()
	_borradores.erase(canal)
	Red.chatear(canal, t)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.pressed or event.echo or celular:
		return
	if event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER:
		_entrada.grab_focus()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE and _entrada.has_focus():
		_entrada.release_focus()
		get_viewport().set_input_as_handled()


# ------------------------------------------------------------------ mensajes

func _llego(d: Dictionary) -> void:
	_agregar(d)


func _agregar(d: Dictionary) -> void:
	_mensajes.append(d)
	if _mensajes.size()>MAX_MENSAJES:
		var anterior: Dictionary = _mensajes.pop_front()
		if _todos or anterior.get("canal","sistema") in [canal,"sistema"]:
			var lineas := str(anterior.get("texto","")).count("\n")+1
			for i in lineas:
				_log.remove_paragraph(0)
	var c := str(d.get("canal", "sistema"))
	if _todos or c == canal or c == "sistema":
		_log.append_text(_linea(d) + "\n")
	_pendiente(c)
	_resumir()


func _redibujar_log() -> void:
	_log.clear()
	for d in _mensajes:
		var c := str(d.get("canal", "sistema"))
		if _todos or c == canal or c == "sistema":
			_log.append_text(_linea(d) + "\n")
	_resumir()


func _resumir() -> void:
	if _resumen == null: return
	var lineas := PackedStringArray()
	for i in range(_mensajes.size()-1,-1,-1):
		var d: Dictionary = _mensajes[i]
		if _todos or d.get("canal","sistema") in [canal,"sistema"]:
			lineas.insert(0,_linea(d))
			if lineas.size() == 2: break
	_resumen.text = "\n".join(lineas)


static func _escapar(t: String) -> String:
	return t.replace("[", "[lb]")


func _linea(d: Dictionary) -> String:
	var c := str(d.get("canal", "sistema"))
	var col: Color = COLOR.get(c, Color.WHITE)
	if c == "sistema":
		if compacto: return "[color=#f4d782][lb]Sistema][/color] [color=#f7eedc]%s[/color]" % _escapar(str(d.get("texto","")))
		return "[color=#%s]%s[/color]" % [col.to_html(false), _escapar(str(d.get("texto", "")))]
	var bando := str(d.get("bando", ""))
	var col_nombre := Color(0.91, 0.59, 0.28) if bando == "gatos" else Color(0.45, 0.65, 0.95)
	var prefijo := "[color=#%s][lb]%s] [/color]" % [col.to_html(false),_nombre_canal(c)] if _todos and c!="global" else ""
	return prefijo + "[color=#%s][b]%s:[/b][/color] [color=#%s]%s[/color]" % [col_nombre.to_html(false),
		_escapar(str(d.get("nombre", "?"))), col.to_html(false), _escapar(str(d.get("texto", "")))]


# ------------------------------------------------------------------ party y gremio

func _invitado(d: Dictionary) -> void:
	_invitacion = d
	var tipo := str(d.get("tipo", ""))
	var texto := "%s te invita a su party" % d.get("de", "?") if tipo == "party" else \
		"%s te invita al gremio %s" % [d.get("de", "?"), d.get("nombre", "")]
	_agregar({"canal": "sistema", "texto": texto + " (pestaña %s)" % ("Party" if tipo == "party" else "Gremio")})
	_pendiente(tipo)
	_armar_info()


func _armar_info() -> void:
	if _info == null:
		return
	for c in _info.get_children():
		c.queue_free()
	var x := 0.0
	var tam := 22 if celular else (15 if compacto else 18)
	var linea := ""
	var botones := []
	if canal == "party":
		var p: Dictionary = Red.social_actual.get("party", {}) if Red.social_actual.get("party") is Dictionary else {}
		if p.is_empty():
			linea = "Sin party."
		else:
			var nombres := []
			for m in p.get("miembros", []):
				nombres.append(str(m["nombre"]) + ("" if m.get("aqui", true) else " (fuera)"))
			linea = "Party (%d/6): %s" % [nombres.size(), ", ".join(nombres)]
			# reparto de monstruos normales: lo cambia el líder; los demás lo ven en la línea
			var rp: Dictionary = p.get("reparto", {}) if p.get("reparto") is Dictionary else {}
			var r_exp := str(rp.get("exp", "compartida"))
			var r_botin := str(rp.get("botin", "individual"))
			var t_exp := "Exp compartida" if r_exp == "compartida" else "Exp individual"
			var t_botin := "Botín por turnos" if r_botin == "turnos" else "Botín individual"
			if str(p.get("lider", "")) == Red.usuario_id:
				botones.append([t_exp, func() -> void:
					Red.reparto_party("individual" if r_exp == "compartida" else "compartida", r_botin)])
				botones.append([t_botin, func() -> void:
					Red.reparto_party(r_exp, "individual" if r_botin == "turnos" else "turnos")])
			else:
				linea += " · %s · %s" % [t_exp, t_botin]
			botones.append(["Salir", func() -> void: Red.accion_social("party_salir")])
		botones.push_front(["Invitar", func() -> void: _pedir_texto("party_invitar")])
		if str(_invitacion.get("tipo", "")) == "party":
			botones.push_front(["Aceptar a %s" % _invitacion.get("de", ""), func() -> void:
				Red.accion_social("party_aceptar")
				_invitacion = {}
				_armar_info()])
	elif canal == "gremio":
		var g: Dictionary = Red.social_actual.get("gremio", {}) if Red.social_actual.get("gremio") is Dictionary else {}
		if g.is_empty():
			linea = "Sin gremio."
			botones.append(["Crear gremio", func() -> void: _pedir_texto("gremio_crear")])
			if str(_invitacion.get("tipo", "")) == "gremio":
				botones.push_front(["Entrar a %s" % _invitacion.get("nombre", ""), func() -> void:
					Red.accion_social("gremio_aceptar")
					_invitacion = {}
					_armar_info()])
		else:
			var aqui := (g.get("miembros", []) as Array).filter(func(m): return m.get("aqui", false)).size()
			linea = "%s · %d miembros (%d conectados)" % [g.get("nombre", ""), (g.get("miembros", []) as Array).size(), aqui]
			if g.has("misiones"):
				linea = str(g.nombre)
				botones.append(["Consejo", abrir_consejo])
			botones.append(["Invitar", func() -> void: _pedir_texto("gremio_invitar")])
			botones.append(["Salir", _confirmar_salida])
	else:
		return
	var anchos := 0.0
	var limite := (_info.size.x-28)/maxi(1,botones.size())-6
	for b in botones:
		anchos += minf(limite,24+get_theme_default_font().get_string_size(str(b[0]),HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x)+6
	var l := Label.new()
	l.text = linea
	l.clip_text = true
	l.tooltip_text = linea
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", COLOR.get(canal, Color.WHITE))
	l.position = Vector2(4, 8)
	_info.add_child(l)
	l.size = Vector2(_info.size.x - anchos - 10, 34)
	x = _info.size.x - anchos
	for b in botones:
		var bt := Button.new()
		bt.text = str(b[0])
		bt.focus_mode = Control.FOCUS_NONE
		bt.add_theme_font_size_override("font_size", tam)
		bt.position = Vector2(x, 2)
		bt.clip_text = true
		bt.tooltip_text = bt.text
		bt.size = Vector2(minf(limite,24+get_theme_default_font().get_string_size(bt.text,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x),42 if celular else 36)
		bt.name = "Social_" + str(b[0]).split(" ")[0]
		bt.pressed.connect(b[1])
		_vestir(bt)
		_info.add_child(bt)
		x += bt.size.x + 6


func _pedir_texto(modo: String) -> void:
	if _modo_texto=="":
		_borradores[canal] = _entrada.text
	_entrada.clear()
	_modo_texto = modo
	_poner_ayuda()
	_entrada.grab_focus()

func abrir_consejo() -> void:
	if is_instance_valid(consejo) or not Red.en_mundo or Red.en_batalla:
		return
	_entrada.release_focus()
	consejo = preload("res://juego/hud/gremio.gd").new()
	add_child(consejo)

func _confirmar_salida() -> void:
	abrir_consejo()
	if is_instance_valid(consejo) and not consejo.is_queued_for_deletion():
		consejo._ir("salir")
