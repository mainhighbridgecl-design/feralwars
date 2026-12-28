extends Control
## Inicio de sesión, selección y creación de personajes sobre un único escenario 3D.
## Los accesos a los modelos y las habilidades funcionan antes de autenticar la cuenta.

const Razas := preload("res://juego3d/jugador/razas.gd")
const Google := preload("res://juego3d/red/google.gd")
const MUNDO := "res://juego3d/escenas/principal3d.tscn"
const LIBRO := "res://juego3d/historia/libro_intro.tscn"
const HistoriaE := preload("res://juego3d/historia/estado_historia.gd")
const Filigrana := preload("res://juego3d/escenas/filigrana.gd")
const SERIF := preload("res://juego/fuentes/Cardo-Bold.ttf")
const TEXTO := preload("res://juego/fuentes/Montserrat.ttf")
const CREMA := Color(0.98, 0.92, 0.78)
const DORADO := Color("f3c77c")
const ROJO := Color(0.86, 0.27, 0.24)
const TENUE := Color("c1d2dc")

const Son := preload("res://juego3d/audio/son.gd")

var usuario: LineEdit
var clave: LineEdit
var recordar: CheckBox                # "Recordar mi cuenta" (Red.recordar_sesion): no pedir usuario y clave cada vez
var mensaje: Label
var caja_cuenta: Control
var caja_personaje: Control
var caja_lista: Control               # "Tus personajes": hasta 3 por cuenta (Red.personajes_lista)
var mensaje_lista: Label
var campo_nombre: LineEdit            # nombre del personaje nuevo
var _lista := {}                      # lo último que mandó el servidor: {activa, ranuras}
var caja_borrar_pj: Control           # confirmar el borrado de un personaje (escribir su nombre)
var _borrar_ranura := 0
var _borrar_nombre: LineEdit
var _borrar_texto: Label
var texto_raza: Label
var _stats_raza: HBoxContainer            # con qué stats parte la raza elegida
var mensaje_personaje: Label
var _botones: Array[BaseButton] = []
var _botones_raza := {}
var _botones_bando := {}
var _botones_sexo := {}
var _grilla: HBoxContainer
var bando := "gatos"
var raza := ""
var sexo := "macho"                 # "macho" o "hembra": la misma raza con el otro modelo (Razas.carpeta)
var ojos := 0                       # la cara: Razas.OJOS / Razas.BOCAS (0 = la de siempre); solo cambia el modelo
var boca := 0
var tonos := Razas.tonos_de(null)   # lo que eligió al personalizarlo: pelaje, rayas, ojos, melena... (Razas.tonos_de); se elige en personalizar.gd
var _boton_personalizar: Button     # solo se ve en las razas que se pueden personalizar (Razas.Vivo.tonos)
var _nombre_ojos: Label
var _nombre_boca: Label
var boton_gmail: Button               # "Entrar con Gmail" (mientras espera al navegador dice "Cancelar")
var _esperando_google := false
# Borrar la cuenta (lo pide Google Play; también en la web: servidor/web/borrar-cuenta.html)
var boton_borrar: Button
var caja_borrar: Control
var borrar_usuario: LineEdit
var borrar_clave: LineEdit
var borrar_confirmar: LineEdit
var mensaje_borrar: Label
var _logo: Control
var _heroes: Array[Button] = []
var _registro := false
var _confirmar: LineEdit
var _rotulo_confirmar: Label
var _entrar: Button
var _titulo_cuenta: Label
var _alternar: Button
var _unir: Button
var _ojo: Button
var _negrita: FontVariation
const Valle := preload("res://juego3d/escenas/valle_entrada.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")
const MUESTRA := ["gato_maine_coon","perro_rottweiler"]

var _valle := Valle.new()
var _paginas: Array[Control] = []
var _actual: Control
var _galeria := Control.new()
var _pie_nombre: Label
var _pie_clase: Label
var _pie_info: Button
var _muestra := 0
var _gestion: Control
var _separador: Control
var _aviso_registro: Label
var _jugar: Button
var _eliminar: Button
var _reintentar: Button
var _volver_creador: Button
var _estado_creador: Label
var _seleccion := 0
var _tarjetas: VBoxContainer
var _paso_raza: Control
var _paso_cara: Control
var _detalle: Control
var _anterior: Control
var _esperando := false
var _editor: Control


func _ready() -> void:
	Son.musica("titulo")
	_negrita = FontVariation.new()
	_negrita.base_font = TEXTO
	_negrita.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 640}
	theme = _tema()
	add_child(_valle)
	_armar_galeria()
	_armar_cuenta()
	_armar_lista()
	_armar_personaje()
	_armar_borrar()
	resized.connect(_ordenar_inicio)
	_ordenar_inicio()
	_navegar(caja_cuenta)
	_mostrar_portada()
	var volver := Red.al_volver          # se salió del mundo desde Opciones
	Red.al_volver = ""
	if volver == "personajes" and Red.token != "":
		await _mostrar_lista()           # sigue con su sesión: directo a "Tus personajes"
	elif volver == "inicio":
		pass                             # la pantalla de entrar, sin entrar solo (la sesión guardada queda para la próxima)
	elif not Red.sesion_guardada().is_empty():
		_reanudar()


func _process(_delta: float) -> void:
	_separador.visible = not _registro and mensaje.text.is_empty()
	if mensaje.tooltip_text != mensaje.text: mensaje.tooltip_text = mensaje.text


func _tema() -> Theme:
	var t := Theme.new()
	var normal := FontVariation.new()
	normal.base_font = TEXTO
	normal.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 510}
	t.default_font = normal
	var globo := _caja(Color(0.07, 0.06, 0.13, 0.96), DORADO, 2, 12)
	globo.content_margin_left = 16
	globo.content_margin_right = 16
	globo.content_margin_top = 10
	globo.content_margin_bottom = 10
	t.set_stylebox("panel", "TooltipPanel", globo)
	t.set_font_size("font_size", "TooltipLabel", 20)
	t.set_color("font_color", "TooltipLabel", CREMA)
	return t


## Caja redondeada con borde (fondo de paneles, campos y botones).
func _caja(fondo: Color, borde: Color, grosor: int, radio: int) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = fondo
	e.border_color = borde
	e.set_border_width_all(grosor)
	e.set_corner_radius_all(radio)
	e.anti_aliasing = true
	return e


func _etiqueta(t: String, tam: int) -> Label:
	var l := Label.new()
	l.text = t
	var ls := LabelSettings.new()
	ls.font = SERIF if tam >= 32 else _negrita
	ls.font_size = tam
	ls.font_color = CREMA
	ls.shadow_color = Color("0207108a")
	ls.shadow_offset = Vector2(0, 2)
	ls.shadow_size = 2
	l.label_settings = ls
	return l


func _campo(secreto: bool, pista := "") -> LineEdit:
	var c := LineEdit.new()
	c.secret = secreto
	c.placeholder_text = pista
	c.custom_minimum_size = Vector2(520, 64)
	var normal := _caja(Color("081829c9"), Color("59748b"), 2, 12)
	normal.content_margin_left = 20
	normal.content_margin_right = 20
	var foco := normal.duplicate() as StyleBoxFlat
	foco.border_color = DORADO
	foco.set_border_width_all(3)
	foco.shadow_color = Color(DORADO, 0.25)
	foco.shadow_size = 8
	c.add_theme_stylebox_override("normal", normal)
	c.add_theme_stylebox_override("focus", foco)
	c.add_theme_stylebox_override("read_only", normal)
	c.add_theme_font_size_override("font_size", 25)
	c.add_theme_color_override("font_color", CREMA)
	c.add_theme_color_override("font_placeholder_color", Color("a7b8c7"))
	c.add_theme_color_override("caret_color", DORADO)
	c.add_theme_color_override("selection_color", Color(DORADO, 0.35))
	return c


## Casilla grande (se toca bien en el celular): cuadro dorado con visto al marcarla.
func _casilla(t: String, marcada: bool) -> CheckBox:
	var c := CheckBox.new()
	c.text = t
	c.button_pressed = marcada
	c.focus_mode = Control.FOCUS_NONE
	c.custom_minimum_size = Vector2(0, 52)
	c.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	c.add_theme_font_size_override("font_size", 24)
	c.add_theme_constant_override("h_separation", 14)
	for s in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
		c.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	c.add_theme_color_override("font_color", TENUE)
	c.add_theme_color_override("font_pressed_color", CREMA)
	c.add_theme_color_override("font_hover_color", CREMA)
	c.add_theme_color_override("font_hover_pressed_color", CREMA)
	c.add_theme_icon_override("unchecked", _icono_casilla(false))
	c.add_theme_icon_override("checked", _icono_casilla(true))
	c.add_theme_icon_override("unchecked_disabled", _icono_casilla(false))
	c.add_theme_icon_override("checked_disabled", _icono_casilla(true))
	c.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return c


## Cuadro de 34 px con borde redondeado; marcada: relleno dorado y un visto oscuro.
func _icono_casilla(marcada: bool) -> ImageTexture:
	const N := 34
	var img := Image.create(N, N, false, Image.FORMAT_RGBA8)
	var borde := DORADO if marcada else Color(CREMA, 0.55)
	var relleno := Color("efbf72") if marcada else Color(0.03, 0.03, 0.08, 0.85)
	for y in N:
		for x in N:
			var dx := maxf(0.0, maxf(6.0 - x, x - (N - 7.0)))
			var dy := maxf(0.0, maxf(6.0 - y, y - (N - 7.0)))
			var d := sqrt(dx * dx + dy * dy)          # distancia a la parte recta (esquinas de radio 6)
			if d > 6.0:
				continue
			img.set_pixel(x, y, borde if d > 3.5 or x < 3 or y < 3 or x > N - 4 or y > N - 4 else relleno)
	if marcada:
		var oscuro := Color(0.24, 0.12, 0.04)
		var tramos := [[Vector2(8, 17), Vector2(14, 23)], [Vector2(14, 23), Vector2(26, 10)]]
		for tramo in tramos:
			var a: Vector2 = tramo[0]
			var b: Vector2 = tramo[1]
			for i in 41:
				var p := a.lerp(b, i / 40.0)
				for oy in range(-2, 2):
					for ox in range(-2, 2):
						img.set_pixel(clampi(int(p.x) + ox, 0, N - 1), clampi(int(p.y) + oy, 0, N - 1), oscuro)
	return ImageTexture.create_from_image(img)


## Botón con relieve de bloque (borde de abajo más grueso, se "hunde" al apretarlo).
## El dorado marca el paso principal. Las acciones destructivas usan rojo y piden confirmación.
func _boton(t: String, tipo := "oscuro") -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(250, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 25)
	b.add_theme_font_override("font", _negrita)
	if tipo == "enlace":
		for s in ["normal", "hover", "pressed", "disabled", "focus"]:
			b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
		b.add_theme_color_override("font_color", TENUE)
		b.add_theme_color_override("font_hover_color", DORADO)
		b.add_theme_color_override("font_pressed_color", DORADO.darkened(0.2))
		b.add_theme_color_override("font_disabled_color", Color(CREMA, 0.25))
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		_registrar(b)
		return b
	var fondo: Color
	var texto := CREMA
	match tipo:
		"dorado":
			fondo = Color("f5bf63")
			texto = Color(0.24, 0.12, 0.04)
		"rojo":
			fondo = ROJO
			texto = Color.WHITE
		_:
			fondo = Color("16324a")
	b.add_theme_stylebox_override("normal", _estilo_boton(fondo, 0))
	b.add_theme_stylebox_override("hover", _estilo_boton(fondo.lightened(0.12), 0))
	b.add_theme_stylebox_override("pressed", _estilo_boton(fondo.darkened(0.08), 1))
	b.add_theme_stylebox_override("disabled", _estilo_boton(fondo.darkened(0.45), 1))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for s in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(s, texto)
	b.add_theme_color_override("font_disabled_color", Color(texto, 0.45))
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_animar_boton(b)
	_registrar(b)
	return b


func _registrar(b: BaseButton) -> void:
	_botones.append(b)
	b.tree_exiting.connect(func(): _botones.erase(b),CONNECT_ONE_SHOT)


## hundido = 0 normal, 1 apretado (pierde el relieve de abajo y baja el texto).
func _estilo_boton(fondo: Color, hundido: int) -> StyleBoxFlat:
	var e := _caja(fondo, fondo.lightened(0.33), 2, 12)
	e.border_width_bottom = 1 if hundido else 3
	e.border_width_top = 3 if hundido else 1
	e.content_margin_left = 18
	e.content_margin_right = 18
	if hundido == 0:
		e.shadow_color = Color(0, 0, 0, 0.3)
		e.shadow_size = 6
		e.shadow_offset = Vector2(0, 4)
	return e


## Crece un poquito al pasar por encima y se achica al apretar.
func _animar_boton(b: Button) -> void:
	b.resized.connect(func() -> void: b.pivot_offset = b.size / 2.0)
	var escalar := func(s: float) -> void:
		var tw := b.create_tween()
		tw.tween_property(b, "scale", Vector2.ONE * s, 0.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	b.mouse_entered.connect(func() -> void: if not b.disabled: escalar.call(1.018))
	b.mouse_exited.connect(func() -> void: escalar.call(1.0))
	b.button_down.connect(func() -> void: escalar.call(0.96))
	b.button_up.connect(func() -> void: escalar.call(1.018 if b.is_hovered() else 1.0))


func _adorno(padre: Control, motivo: String, pos := Vector2.ZERO, tam := Vector2.ZERO) -> Control:
	var dibujo := Filigrana.new(motivo)
	padre.add_child(dibujo)
	if tam == Vector2.ZERO:
		dibujo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	else:
		dibujo.position = pos
		dibujo.size = tam
	return dibujo


func _pagina(ancho: float, alto: float) -> Control:
	var p := Control.new()
	p.size = Vector2(ancho,alto)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.hide()
	add_child(p)
	_paginas.append(p)
	return p


func _ordenar_inicio() -> void:
	var x := size.x * Valle.EJE
	_logo.position = Vector2(x,size.y*0.097) - _logo.pivot_offset
	_logo.scale = Vector2.ONE * minf(0.77*size.y/1080.0,0.86)
	_galeria.position = Vector2(x,size.y*0.917)-_galeria.size*0.5
	for p in _paginas:
		p.position = Vector2(size.x*0.782,size.y*0.50)-p.size*0.5


func _navegar(destino: Control) -> void:
	get_viewport().gui_release_focus()
	_actual = destino
	for p in _paginas: p.visible = p == destino
	if destino != caja_cuenta: _ocultar_clave()
	for b in _heroes: b.visible = destino == caja_cuenta
	_pie_info.visible = destino in [caja_cuenta,caja_personaje]
	_galeria.visible = destino in [caja_cuenta,caja_personaje,caja_lista]
	destino.modulate.a = 0
	destino.create_tween().tween_property(destino,"modulate:a",1.0,0.19)


func _poner(padre: Control, nodo: Control, y: float, alto: float, x := 0.0, ancho := -1.0) -> void:
	padre.add_child(nodo)
	nodo.position = Vector2(x,y)
	nodo.custom_minimum_size = Vector2(ancho if ancho > 0 else padre.size.x,alto)
	nodo.size = nodo.custom_minimum_size


func _texto(p: Control, t: String, y: float, tam: int, color := CREMA, alineacion := HORIZONTAL_ALIGNMENT_CENTER, x := 0.0, ancho := -1.0) -> Label:
	var l := _etiqueta(t,tam)
	l.label_settings.font_color = color
	l.horizontal_alignment = alineacion
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_poner(p,l,y,0,x,ancho)
	return l


func _encabezado(p: Control, nombre: String) -> Label:
	_adorno(p,"emblema",Vector2.ZERO,Vector2(p.size.x,82))
	return _texto(p,nombre,91,55)


func _aviso(p: Control, y: float) -> Label:
	var l := _texto(p,"",y,21,Color("ffcf95"))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.size.y = 64
	l.max_lines_visible = 2
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.mouse_filter = Control.MOUSE_FILTER_PASS
	return l


func _accion(p: Control, t: String, y: float, al_pulsar: Callable, tipo := "dorado", x := 0.0, ancho := -1.0, alto := 84.0) -> Button:
	var b := _boton(t,tipo)
	_poner(p,b,y,alto,x,ancho)
	if al_pulsar.is_valid(): b.pressed.connect(al_pulsar)
	if tipo == "dorado":
		b.add_theme_font_size_override("font_size",31)
		_adorno(b,"accion")
	return b


func _enlace(p: Control, t: String, y: float, al_pulsar: Callable, x := 0.0, ancho := -1.0, tono := TENUE) -> Button:
	var b := _accion(p,t,y,al_pulsar,"enlace",x,ancho,56)
	b.add_theme_font_size_override("font_size",22)
	b.add_theme_color_override("font_color",tono)
	b.add_theme_color_override("font_hover_color",Color("fff5d4"))
	return b


func _alternativa(b: Button, elegido: bool) -> void:
	var borde := DORADO if elegido else Color("577083")
	var tono := Color("284358") if elegido else Color("0e2335c9")
	b.add_theme_stylebox_override("normal",_caja(tono,borde,2,12))
	b.add_theme_stylebox_override("hover",_caja(tono.lightened(0.08),DORADO,2,12))
	b.add_theme_color_override("font_color",DORADO if elegido else TENUE)


func _armar_galeria() -> void:
	_logo = _adorno(self,"titulo",Vector2.ZERO,Vector2(1100,230))
	_logo.pivot_offset = _logo.size/2
	add_child(_galeria)
	_galeria.size = Vector2(752,126)
	_galeria.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 2:
		var b := _accion(_galeria,"",20,_cambiar_muestra.bind(-1 if i == 0 else 1),"enlace",i*672,80,80)
		b.tooltip_text = "Personaje anterior" if i == 0 else "Personaje siguiente"
		var icono := _adorno(b,"izquierda" if i == 0 else "derecha")
		b.mouse_entered.connect(icono.queue_redraw)
		b.mouse_exited.connect(icono.queue_redraw)
		_heroes.append(b)
	_pie_nombre = _texto(_galeria,"",0,45,CREMA,HORIZONTAL_ALIGNMENT_CENTER,90,572)
	_pie_nombre.clip_text = true
	_pie_nombre.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_pie_clase = _texto(_galeria,"",65,24,DORADO)
	_pie_info = _accion(_galeria,"",0,_inspeccionar,"enlace",115,522,110)
	_pie_info.tooltip_text = "Ver habilidades"
	_adorno(_pie_info,"info",Vector2(480,30),Vector2(42,42))


func _cambiar_muestra(paso: int) -> void:
	_muestra = posmod(_muestra+paso,MUESTRA.size())
	_mostrar_portada()


func _mostrar_portada() -> void:
	var r: String = MUESTRA[_muestra]
	_valle.acercar(false)
	_valle.mostrar({"raza":r})
	_pie_nombre.text = Razas.nombre(r)
	_pie_clase.text = Razas.clase(r)


func _datos(p: Control, t: String, pista: String, y: float, secreto := false, repetir := false) -> LineEdit:
	var rotulo := _texto(p,t,y,23,CREMA,HORIZONTAL_ALIGNMENT_LEFT)
	if repetir: _rotulo_confirmar = rotulo
	var c := _campo(secreto,pista)
	_poner(p,c,y+40,76)
	for estado in ["normal","focus"]:
		var e := c.get_theme_stylebox(estado) as StyleBoxFlat
		e.content_margin_left = 69
		e.content_margin_right = 76 if secreto else 20
	_adorno(c,"candado" if secreto else "usuario",Vector2(14,14),Vector2(48,48))
	return c


func _armar_cuenta() -> void:
	caja_cuenta = _pagina(612,950)
	_titulo_cuenta = _encabezado(caja_cuenta,"Iniciar sesión")
	usuario = _datos(caja_cuenta,"Usuario","Tu nombre de usuario",196)
	clave = _datos(caja_cuenta,"Contraseña","Tu contraseña",342,true)
	_ojo = _accion(clave,"",0,Callable(),"enlace",536,76,76)
	_ojo.toggle_mode = true
	var dibujo := _adorno(_ojo,"ojo")
	_ojo.mouse_entered.connect(dibujo.queue_redraw)
	_ojo.mouse_exited.connect(dibujo.queue_redraw)
	_ojo.toggled.connect(func(ver: bool) -> void:
		clave.secret = not ver
		_ojo.tooltip_text = "Ocultar contraseña" if ver else "Mostrar contraseña"
		dibujo.queue_redraw())
	_confirmar = _datos(caja_cuenta,"Repite tu contraseña","Confirma tu contraseña",488,true,true)
	recordar = _casilla("Recordar mi cuenta",Red.recordar)
	recordar.tooltip_text = "Desmarca esta opción en un equipo compartido."
	_poner(caja_cuenta,recordar,473,57,0,408)
	_registrar(recordar)
	_entrar = _accion(caja_cuenta,"Entrar",553,_enviar)
	_separador = Control.new()
	_separador.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_poner(caja_cuenta,_separador,641,67)
	_texto(_separador,"o",15,23,TENUE)
	for x in [0,340]:
		var linea := ColorRect.new()
		linea.color = Color("91b8ce60")
		_poner(_separador,linea,34,1,x,272)
	boton_gmail = _accion(caja_cuenta,"Entrar con Gmail",711,entrar_gmail,"oscuro",0,-1,76)
	_adorno(boton_gmail,"carta",Vector2(30,18),Vector2(40,40))
	mensaje = _aviso(caja_cuenta,642)
	_aviso_registro = _texto(caja_cuenta,"¿Primera vez?",824,23,TENUE,HORIZONTAL_ALIGNMENT_RIGHT,34,249)
	_alternar = _enlace(caja_cuenta,"Crear cuenta",811,func(): _modo_cuenta(not _registro),286,214,DORADO)
	_unir = _enlace(caja_cuenta,"Gestionar cuenta",893,_abrir_gestion,0,-1,Color("9ab3c4"))
	usuario.text_submitted.connect(func(_t: String): clave.grab_focus())
	clave.text_submitted.connect(func(_t: String):
		if _registro: _confirmar.grab_focus()
		else: _enviar())
	_confirmar.text_submitted.connect(func(_t: String): _enviar())
	_modo_cuenta(false)


func _modo_cuenta(crear: bool) -> void:
	_registro = crear
	_ocultar_clave()
	_titulo_cuenta.text = "Crear cuenta" if crear else "Iniciar sesión"
	_entrar.text = "Registrarme" if crear else "Entrar"
	_alternar.text = "Inicia sesión" if crear else "Crear cuenta"
	_aviso_registro.text = "¿Ya tienes cuenta?" if crear else "¿Primera vez?"
	_confirmar.visible = crear
	_confirmar.clear()
	_rotulo_confirmar.visible = crear
	boton_gmail.visible = not crear
	_unir.visible = not crear
	_separador.visible = not crear
	recordar.position.y = 616 if crear else 473
	_entrar.position.y = 692 if crear else 553
	mensaje.position.y = 782 if crear else 642
	_alternar.position.y = 861 if crear else 811
	_aviso_registro.position.y = _alternar.position.y + 13
	mensaje.text = ""


func _ocultar_clave() -> void:
	_ojo.button_pressed = false
	_ojo.tooltip_text = "Mostrar contraseña"
	clave.secret = true


func _enviar() -> void:
	if _actual != caja_cuenta or _entrar.disabled or _esperando_google: return
	if usuario.text.strip_edges().is_empty():
		mensaje.text = "Escribe tu nombre de usuario."
		usuario.grab_focus()
	elif clave.text.is_empty():
		mensaje.text = "Escribe tu contraseña."
		clave.grab_focus()
	elif _registro and _confirmar.text != clave.text:
		mensaje.text = "Las contraseñas no coinciden."
		_confirmar.grab_focus()
	else:
		_ocultar_clave()
		entrar_cuenta(_registro)


func _armar_borrar() -> void:
	_gestion = _pagina(612,792)
	_encabezado(_gestion,"Gestionar cuenta")
	_texto(_gestion,"Vincula tu cuenta de usuario a Gmail.",210,24,TENUE)
	var nombre := _datos(_gestion,"Usuario","Tu nombre de usuario",288)
	var secreto := _datos(_gestion,"Contraseña","Tu contraseña",428,true)
	var vincular := _accion(_gestion,"Vincular Gmail",578,func():
		if nombre.text.strip_edges().is_empty() or secreto.text.is_empty():
			if nombre.text.strip_edges().is_empty(): nombre.grab_focus()
			else: secreto.grab_focus()
			return
		usuario.text = nombre.text
		clave.text = secreto.text
		secreto.clear()
		_navegar(caja_cuenta)
		unir_gmail())
	nombre.text_submitted.connect(func(_t: String): secreto.grab_focus())
	secreto.text_submitted.connect(func(_t: String): vincular.pressed.emit())
	_gestion.visibility_changed.connect(func():
		if _gestion.visible: nombre.text = usuario.text
		secreto.clear())
	boton_borrar = _enlace(_gestion,"Eliminar cuenta",704,func():
		usuario.text = nombre.text
		abrir_borrar(),310,302,Color("f1b4a2"))
	_enlace(_gestion,"Volver",704,_volver_acceso,0,280)
	caja_borrar = _pagina(636,958)
	_encabezado(caja_borrar,"Eliminar cuenta")
	var aviso := _texto(caja_borrar,"Se eliminarán la cuenta, los personajes, el equipo y el oro. Esta acción es permanente.",186,23,Color("f4b9a5"))
	aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	aviso.size.x = caja_borrar.size.x
	borrar_usuario = _datos(caja_borrar,"Usuario","Tu nombre de usuario",292)
	borrar_clave = _datos(caja_borrar,"Contraseña","Tu contraseña",431,true)
	_texto(caja_borrar,"Escribe BORRAR para confirmar",566,23,CREMA,HORIZONTAL_ALIGNMENT_LEFT)
	borrar_confirmar = _campo(false,"BORRAR")
	_poner(caja_borrar,borrar_confirmar,608,72)
	mensaje_borrar = _aviso(caja_borrar,684)
	_accion(caja_borrar,"Eliminar",764,borrar_cuenta.bind(false),"rojo",0,284,75)
	_accion(caja_borrar,"Eliminar con Gmail",764,borrar_cuenta.bind(true),"oscuro",298,338,75)
	_enlace(caja_borrar,"Cancelar",869,cerrar_borrar)


func _abrir_gestion() -> void:
	_navegar(_gestion)


func _volver_acceso() -> void:
	_modo_cuenta(false)
	clave.clear()
	_navegar(caja_cuenta)
	_mostrar_portada()


func abrir_borrar() -> void:
	if _esperando_google: return
	borrar_usuario.text = usuario.text
	borrar_clave.clear()
	borrar_confirmar.clear()
	mensaje_borrar.text = ""
	_navegar(caja_borrar)


func cerrar_borrar() -> void:
	if _esperando_google:
		Google.cancelado = true
		return
	borrar_clave.clear()
	borrar_confirmar.clear()
	_volver_acceso()


func salir_de_cuenta() -> void:
	Red.cerrar_sesion()
	_lista = {}
	_seleccion = 0
	clave.clear()
	_volver_acceso()


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_action_pressed("ui_cancel") or is_instance_valid(_editor) or _esperando: return
	if _actual == _detalle: _cerrar_detalle()
	elif _actual == caja_borrar: cerrar_borrar()
	elif _actual == _gestion or _registro: _volver_acceso()
	elif _actual == caja_personaje and _paso_cara.visible: _regresar_raza()
	elif _actual == caja_borrar_pj or (_actual == caja_personaje and _seleccion != 0): _volver_lista()
	else: return
	get_viewport().set_input_as_handled()


## Entra (usuario y clave, o Gmail) solo para borrar esa cuenta; no entra al mundo.
func borrar_cuenta(gmail: bool) -> void:
	if _esperando_google: return
	if borrar_confirmar.text.strip_edges().to_upper() != "BORRAR":
		mensaje_borrar.text = "Escribe BORRAR en la última casilla para confirmar."
		return
	var err := ""
	if gmail:
		mensaje_borrar.text = "Termina en el navegador y vuelve al juego…"
		_esperando_google = true
		var r: Dictionary = await Google.pedir_token(self)
		_esperando_google = false
		if r.has("error"):
			mensaje_borrar.text = str(r["error"])
			return
		_ocupado(true)
		err = await Red.entrar_google_existente(str(r["id_token"]))
	else:
		_ocupado(true)
		mensaje_borrar.text = "Revisando tu cuenta…"
		err = await Red.entrar(borrar_usuario.text, borrar_clave.text, false)
	if err == "":
		mensaje_borrar.text = "Borrando…"
		err = await Red.borrar_cuenta()
	_ocupado(false)
	if err != "":
		mensaje_borrar.text = "No se pudo conectar al servidor. Revisa tu internet e inténtalo de nuevo." \
			if err.begins_with("No se pudo conectar") else err
		return
	borrar_usuario.text = ""
	borrar_clave.text = ""
	borrar_confirmar.text = ""
	usuario.text = ""
	clave.text = ""
	_volver_acceso()
	mensaje.text = "Tu cuenta se eliminó."


## Hasta tres ranuras. Seleccionar cambia la vista local. Solo Jugar cambia la partida activa.
func _armar_lista() -> void:
	caja_lista = _pagina(672,950)
	_encabezado(caja_lista,"Tus personajes")
	_tarjetas = VBoxContainer.new()
	_tarjetas.add_theme_constant_override("separation",18)
	_poner(caja_lista,_tarjetas,206,480)
	mensaje_lista = _aviso(caja_lista,689)
	_reintentar = _accion(caja_lista,"Volver a intentar",765,_mostrar_lista)
	_reintentar.hide()
	_jugar = _accion(caja_lista,"Entrar al mundo",765,_jugar_elegido)
	_eliminar = _enlace(caja_lista,"Eliminar personaje",884,_eliminar_elegido,326,346,Color("cec0ba"))
	_enlace(caja_lista,"Cerrar sesión",884,salir_de_cuenta,0,287)
	caja_borrar_pj = _pagina(630,682)
	_encabezado(caja_borrar_pj,"Eliminar personaje")
	_borrar_texto = _texto(caja_borrar_pj,"",200,25,Color("fbd1bc"))
	_borrar_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_borrar_nombre = _campo(false,"Nombre del personaje")
	_poner(caja_borrar_pj,_borrar_nombre,367,80)
	_accion(caja_borrar_pj,"Cancelar",494,_volver_lista,"oscuro",0,250)
	_accion(caja_borrar_pj,"Eliminar para siempre",494,confirmar_borrar_personaje,"rojo",270,360)


func _retrato(p: Control, d: Dictionary, pos: Vector2, lado: int) -> void:
	var r := str(d.get("raza",""))
	if not Razas.DATOS.has(r): return
	var zona := Control.new()
	zona.clip_contents = true
	zona.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_poner(p,zona,pos.y,lado,pos.x,lado)
	var foto := TextureRect.new()
	foto.texture = Razas.retrato(r,Razas.sexo_valido(d.get("sexo")),str(d.get("clase","")))
	foto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	foto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	zona.add_child(foto)
	if foto.texture == null: return
	var medida := foto.texture.get_size()
	var moderno := Razas.Vivo.tiene(r,Razas.sexo_valido(d.get("sexo")))
	var factor := lado * (2.45 if moderno else 1.94) / medida.y
	foto.size = medida * factor
	foto.position = Vector2((lado-foto.size.x)/2,-lado*0.32 if moderno else -lado*0.04)


func _tarjeta(i: int, d: Dictionary) -> Button:
	var b := _boton("")
	b.custom_minimum_size = Vector2(672,148)
	b.name = "Ranura%d" % i
	if d.is_empty():
		b.pressed.connect(abrir_creador)
		b.add_theme_stylebox_override("normal",_caja(Color("0e20333d"),Color("7392ac85"),2,12))
		_adorno(b,"mas",Vector2(40,44),Vector2(60,60))
		_texto(b,"Crear personaje",49,30,Color("d2dfec"),HORIZONTAL_ALIGNMENT_LEFT,155,470)
		return b
	b.pressed.connect(_seleccionar.bind(i))
	_retrato(b,d,Vector2(14,14),120)
	var nombre := _texto(b,str(d.get("nombre","")),19,39,CREMA,HORIZONTAL_ALIGNMENT_LEFT,162,414)
	nombre.clip_text = true
	nombre.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var r := str(d.get("raza",""))
	var clase := Razas.clase(r,str(d.get("clase","")))
	var datos := "Nv. %d   ·   %s   ·   %s" % [int(d.get("nivel",1)),Razas.nombre(r),clase]
	var info := _texto(b,datos,87,21,TENUE,HORIZONTAL_ALIGNMENT_LEFT,162,444)
	while info.label_settings.font_size > 17 and _negrita.get_string_size(datos,HORIZONTAL_ALIGNMENT_LEFT,-1,info.label_settings.font_size).x > 444:
		info.label_settings.font_size -= 1
	var marca := _adorno(b,"marca",Vector2(595,44),Vector2(60,60))
	marca.name = "Elegido"
	return b


func _datos_ranura(i: int) -> Dictionary:
	var a: Array = _lista.get("ranuras",[])
	return a[i-1] if i > 0 and i <= a.size() and a[i-1] is Dictionary else {}


func _seleccionar(i: int) -> void:
	var d := _datos_ranura(i)
	if d.is_empty(): return
	_seleccion = i
	for b in _tarjetas.get_children():
		if b.has_node("Elegido"):
			var elegido := b.get_index()+1 == i
			_alternativa(b,elegido)
			b.get_node("Elegido").visible = elegido
	_valle.acercar(false)
	_valle.mostrar(d)
	_galeria.visible = true
	_pie_nombre.text = str(d.get("nombre",""))
	_pie_clase.text = "%s   ·   Nivel %d" % [Razas.clase(d.raza,str(d.get("clase",""))),int(d.get("nivel",1))]
	mensaje_lista.text = ""


func _eliminar_elegido() -> void:
	var d := _datos_ranura(_seleccion)
	if not d.is_empty(): abrir_borrar_personaje(_seleccion,str(d.nombre))


func _jugar_elegido() -> void:
	if _seleccion == 0: abrir_creador()
	else: jugar_con(_seleccion)


func _mostrar_lista(aviso := "") -> void:
	_navegar(caja_lista)
	_galeria.hide()
	_tarjetas.hide()
	_eliminar.hide()
	_jugar.hide()
	_reintentar.hide()
	mensaje_lista.text = "Cargando tus personajes…"
	_ocupado(true)
	var r: Dictionary = await Red.personajes_lista()
	_ocupado(false)
	if r.has("error"):
		_reintentar.show()
		mensaje_lista.text = str(r.error)
		return
	_pintar_lista(r,aviso)


func _pintar_lista(r: Dictionary, aviso := "") -> void:
	_lista = r
	_navegar(caja_lista)
	for c in _tarjetas.get_children():
		_tarjetas.remove_child(c)
		c.queue_free()
	_tarjetas.show()
	_reintentar.hide()
	var elegida := int(_lista.get("activa",0))
	if _datos_ranura(elegida).is_empty(): elegida = 0
	var hay_espacio := false
	for i in range(1,4):
		var d := _datos_ranura(i)
		if not d.is_empty() and elegida == 0: elegida = i
		var tarjeta := _tarjeta(i,d)
		_tarjetas.add_child(tarjeta)
		# El servidor usa el primer espacio libre. Un solo botón de creación es suficiente.
		if d.is_empty():
			tarjeta.visible = not hay_espacio
			hay_espacio = true
	_seleccion = elegida
	_eliminar.visible = elegida > 0
	_jugar.visible = elegida > 0
	if elegida > 0:
		_seleccionar(elegida)
	else:
		abrir_creador()
		_estado_creador.text = aviso if not aviso.is_empty() else "Crea tu primer personaje"
	mensaje_lista.text = aviso


func _volver_lista() -> void:
	_valle.acercar(false)
	if _lista.is_empty(): _mostrar_lista()
	else:
		var anterior := _seleccion
		_pintar_lista(_lista)
		if anterior != _seleccion and not _datos_ranura(anterior).is_empty(): _seleccionar(anterior)


func abrir_borrar_personaje(i: int, nombre_pj: String) -> void:
	_borrar_ranura = i
	_borrar_texto.text = "Perderás el progreso, el equipo y el oro de %s. Escribe su nombre para confirmar. Esta acción es permanente." % nombre_pj
	_borrar_nombre.clear()
	_navegar(caja_borrar_pj)
	_borrar_nombre.grab_focus()


func jugar_con(i: int) -> void:
	_ocupado(true)
	mensaje_lista.text = "Cargando…"
	var err := ""
	if i != int(_lista.get("activa", 0)) or Red.personaje.is_empty():
		err = await Red.elegir_personaje(i)
	_ocupado(false)
	if err != "":
		mensaje_lista.text = err
		return
	await _al_mundo(mensaje_lista)


func confirmar_borrar_personaje() -> void:
	var elegido := str(_datos_ranura(_borrar_ranura).get("nombre",""))
	if elegido.is_empty() or _borrar_nombre.text.strip_edges() != elegido:
		_borrar_texto.text = "El nombre no coincide. Escribe %s para confirmar la eliminación definitiva." % elegido
		_borrar_nombre.grab_focus()
		return
	_ocupado(true)
	var err: String = await Red.borrar_personaje(_borrar_ranura, _borrar_nombre.text.strip_edges())
	_ocupado(false)
	if err != "":
		_borrar_texto.text = "%s\nEscribe %s para confirmar." % [err,_datos_ranura(_borrar_ranura).get("nombre","")]
		return
	Red.personaje = {}
	await _mostrar_lista("Personaje borrado.")


func _armar_personaje() -> void:
	caja_personaje = _pagina(724,976)
	_paso_raza = Control.new()
	_poner(caja_personaje,_paso_raza,0,976)
	_encabezado(_paso_raza,"Elige tu raza")
	for i in 2:
		var k: String = ["gatos","perros"][i]
		var b := _accion(_paso_raza,"Gatos" if i == 0 else "Perros",192,elegir_bando.bind(k),"oscuro",370*i,354,77)
		_adorno(b,k,Vector2(25,14),Vector2(50,50))
		_botones_bando[k] = b
	_grilla = HBoxContainer.new()
	_grilla.add_theme_constant_override("separation",12)
	_poner(_paso_raza,_grilla,300,110)
	texto_raza = _texto(_paso_raza,"",433,36,CREMA)
	_adorno(_paso_raza,"separador",Vector2(0,496),Vector2(724,27))
	_texto(_paso_raza,"Atributos iniciales",542,23,TENUE)
	_stats_raza = HBoxContainer.new()
	_stats_raza.alignment = BoxContainer.ALIGNMENT_CENTER
	_stats_raza.add_theme_constant_override("separation",10)
	_poner(_paso_raza,_stats_raza,596,91)
	_enlace(_paso_raza,"Ver habilidades",709,_inspeccionar,0,-1,DORADO)
	_accion(_paso_raza,"Continuar",805,_apariencia)
	_volver_creador = _enlace(_paso_raza,"Volver a personajes",910,_salida_creador)
	_estado_creador = _texto(_paso_raza,"",158,20,TENUE)
	_paso_cara = Control.new()
	_poner(caja_personaje,_paso_cara,0,976)
	_encabezado(_paso_cara,"Apariencia")
	for i in Razas.SEXOS.size():
		var k: String = Razas.SEXOS[i]
		var b := _accion(_paso_cara,"",192,elegir_sexo.bind(k),"oscuro",370*i,354,77)
		b.name = Razas.SEXO_NOMBRE[k]
		if "accessibility_name" in b: b.set("accessibility_name",b.name)
		_adorno(b,k).name = "Simbolo"
		_botones_sexo[k] = b
	_nombre_ojos = _selector_cara("Ojos",304)
	_nombre_boca = _selector_cara("Boca",401)
	_boton_personalizar = _accion(_paso_cara,"Personalizar pelaje y marcas",513,abrir_personalizar,"oscuro",0,-1,76)
	campo_nombre = _datos(_paso_cara,"Nombre del personaje","De 3 a 16 letras",628)
	campo_nombre.max_length = 16
	campo_nombre.text_submitted.connect(func(_t: String): _validar_nombre())
	mensaje_personaje = _aviso(_paso_cara,747)
	_accion(_paso_cara,"Crear personaje",818,_validar_nombre)
	_enlace(_paso_cara,"Volver a la raza",916,_regresar_raza)
	_paso_cara.hide()
	_marcar_sexo()
	elegir_bando("gatos")


func _selector_cara(t: String, y: float) -> Label:
	_texto(_paso_cara,t,y+19,27,CREMA,HORIZONTAL_ALIGNMENT_LEFT,10,162)
	var nombre := _texto(_paso_cara,"",y+19,25,DORADO,HORIZONTAL_ALIGNMENT_CENTER,266,357)
	for i in 2:
		var b := _accion(_paso_cara,"",y,cambiar_cara.bind(t.to_lower(),2*i-1),"oscuro",168+i*470,86,76)
		_adorno(b,"izquierda" if i == 0 else "derecha")
		b.tooltip_text = ("Anterior" if i == 0 else "Siguiente") + " · " + t
	return nombre


func _validar_nombre() -> void:
	if _esperando: return
	if campo_nombre.text.strip_edges().length() < 3:
		mensaje_personaje.text = "El nombre debe tener al menos 3 letras."
		campo_nombre.grab_focus()
		return
	crear_personaje()


func _salida_creador() -> void:
	if _seleccion == 0: salir_de_cuenta()
	else: _volver_lista()


func abrir_creador() -> void:
	_volver_creador.text = "Cerrar sesión" if _seleccion == 0 else "Volver a personajes"
	_estado_creador.text = ""
	_navegar(caja_personaje)
	campo_nombre.clear()
	mensaje_personaje.text = ""
	ojos = 0
	boca = 0
	tonos = Razas.tonos_de(null)
	_regresar_raza()


func _regresar_raza() -> void:
	get_viewport().gui_release_focus()
	_paso_cara.hide()
	_paso_raza.show()
	_valle.acercar(false)
	_mostrar_cara()


func _apariencia() -> void:
	_paso_raza.hide()
	_paso_cara.show()
	_mostrar_cara()
	_valle.acercar(true)


func _llenar_razas() -> void:
	for n in _grilla.get_children():
		_grilla.remove_child(n)
		n.queue_free()
	_botones_raza.clear()
	for r in Razas.BANDOS[bando]:
		var bt := _boton("")
		bt.name = r
		bt.custom_minimum_size = Vector2(93,110)
		bt.tooltip_text = "%s · %s" % [Razas.nombre(r),Razas.clase(r)]
		bt.pressed.connect(elegir_raza.bind(r))
		_grilla.add_child(bt)
		_retrato(bt,{"raza":r,"sexo":sexo},Vector2(4,12),85)
		_botones_raza[r] = bt
	elegir_raza(raza if raza in Razas.BANDOS[bando] else Razas.BANDOS[bando][0])


func elegir_sexo(s: String) -> void:
	sexo = Razas.sexo_valido(s)
	_marcar_sexo()
	_llenar_razas()


func _marcar_sexo() -> void:
	for k in _botones_sexo:
		var b: Button = _botones_sexo[k]
		_alternativa(b,k == sexo)
		b.get_node("Simbolo").modulate = b.get_theme_color("font_color")


func elegir_bando(b: String) -> void:
	bando = b
	for k in _botones_bando: _alternativa(_botones_bando[k],k == b)
	_llenar_razas()


func elegir_raza(r: String) -> void:
	raza = r
	for k in _botones_raza: _alternativa(_botones_raza[k],k == r)
	texto_raza.text = "%s   ·   %s" % [Razas.nombre(r),Razas.clase(r)]
	_poner_stats_raza(_stats_raza,r)
	_boton_personalizar.visible = se_personaliza()
	_mostrar_cara()


func _poner_stats_raza(donde: HBoxContainer, r: String) -> void:
	for hijo in donde.get_children():
		donde.remove_child(hijo)
		hijo.queue_free()
	var p := Progresion.nueva(r)
	for k in Progresion.STATS:
		var caja := Panel.new()
		caja.custom_minimum_size = Vector2(112,96)
		caja.add_theme_stylebox_override("panel",_caja(Color("0e2639b2"),Color("7193a869"),1,8))
		donde.add_child(caja)
		var n: String = Progresion.NOMBRE_STAT[k]
		var color := CREMA if p.stat_raza(k) == 0 else (Color("8fe8c6") if p.stat_raza(k)>0 else Color("efaf97"))
		_texto(caja,n.left(3).to_upper(),10,19,TENUE,HORIZONTAL_ALIGNMENT_CENTER,0,112)
		_texto(caja,str(p.stat_inicial(k)),34,35,color,HORIZONTAL_ALIGNMENT_CENTER,0,112)
		caja.tooltip_text = n


func _mostrar_cara() -> void:
	if raza.is_empty() or _nombre_ojos == null: return
	_nombre_ojos.text = Razas.OJOS[ojos]
	_nombre_boca.text = Razas.BOCAS[boca]
	if _actual != caja_personaje: return
	var d := _cara()
	d.merge({"raza":raza,"sexo":sexo})
	_valle.mostrar(d,true)
	_pie_nombre.text = Razas.nombre(raza)
	_pie_clase.text = Razas.clase(raza)


## Ficha lateral. Respeta la raza, el sexo y el modelo que ya se ven en el escenario.
func _inspeccionar() -> void:
	if _actual != caja_cuenta and _actual != caja_personaje: return
	get_viewport().gui_release_focus()
	_anterior = _actual
	var r: String = MUESTRA[_muestra] if _anterior == caja_cuenta else raza
	_detalle = _pagina(712,936)
	_encabezado(_detalle,Razas.nombre(r))
	_texto(_detalle,Razas.clase(r),173,26,DORADO)
	var stats := HBoxContainer.new()
	stats.add_theme_constant_override("separation",8)
	_poner(_detalle,stats,235,96)
	_poner_stats_raza(stats,r)
	_adorno(_detalle,"separador",Vector2(0,352),Vector2(712,24))
	var y := 398
	for rama in Progresion.nueva(r).arbol().get("ramas",[]):
		if rama.habilidades.is_empty(): continue
		var h: Dictionary = rama.habilidades[0]
		var hab := _texto(_detalle,"%s   ·   %s" % [rama.nombre,h.nombre],y,29,DORADO,HORIZONTAL_ALIGNMENT_LEFT)
		while hab.label_settings.font_size > 22 and _negrita.get_string_size(hab.text,HORIZONTAL_ALIGNMENT_LEFT,-1,hab.label_settings.font_size).x > _detalle.size.x:
			hab.label_settings.font_size -= 1
		var l := _texto(_detalle,str(h.get("texto","")),y+43,22,TENUE,HORIZONTAL_ALIGNMENT_LEFT)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size.x = _detalle.size.x
		l.max_lines_visible = 3
		y += 145
	_accion(_detalle,"Volver",851,_cerrar_detalle)
	_ordenar_inicio()
	_navegar(_detalle)


func _cerrar_detalle() -> void:
	_paginas.erase(_detalle)
	_detalle.queue_free()
	_detalle = null
	_navegar(_anterior)


## ¿La raza y el sexo elegidos ya se pueden personalizar? (las que tienen su modelo con esqueleto)
func se_personaliza() -> bool:
	return not Razas.Vivo.tonos(raza, sexo).is_empty()


## La cara y los colores del personaje que se está creando. En las razas que todavía no se personalizan, los colores de siempre.
func _cara() -> Dictionary:
	return {"ojos": ojos, "boca": boca, "tonos": tonos.duplicate() if se_personaliza() else Razas.tonos_de(null)}


func abrir_personalizar() -> void:
	if not se_personaliza() or is_instance_valid(_editor) or _valle.vivo == null: return
	get_viewport().gui_release_focus()
	var p := Personalizar.new()
	_editor = p
	p.escenario = _valle
	caja_personaje.hide()
	_pie_info.hide()
	_pie_clase.text = "Arrastra para girar"
	p.listo.connect(func(t: Array): tonos = t)
	p.cerrada.connect(func():
		_mostrar_cara()
		_valle.acercar(_paso_cara.visible)
		_navegar(caja_personaje))
	p.abrir(self, raza, sexo, _cara())


## Pasa a la opción siguiente (d = 1) o anterior (d = -1) de ojos o boca, dando la vuelta.
func cambiar_cara(parte: String, d: int) -> void:
	if parte == "ojos":
		ojos = posmod(ojos + d, Razas.OJOS.size())
	else:
		boca = posmod(boca + d, Razas.BOCAS.size())
	_mostrar_cara()


func _ocupado(si: bool) -> void:
	_esperando = si
	for b in _botones:
		b.disabled = si
	if si: get_viewport().gui_release_focus()


## Al abrir el juego con una cuenta recordada: entra solo. Si no se puede, queda la pantalla de siempre.
func _reanudar() -> void:
	var g := Red.sesion_guardada()
	if str(g.get("via", "")) == "clave":
		usuario.text = str(g.get("usuario", ""))
	_ocupado(true)
	mensaje.text = "Entrando como %s…" % str(g.get("usuario", "")) if str(g.get("usuario", "")) != "" else "Entrando…"
	var err: String = await Red.reanudar_sesion()
	if err == "":
		err = await Red.cargar_personaje()
	_ocupado(false)
	if err != "" and Red.conectado():
		Red.token = ""                       # entró pero no cargó: que pueda volver a intentar con su cuenta
	await _despues_de_entrar(err)
	if err != "" and usuario.text != "":
		clave.grab_focus()


func entrar_cuenta(crear: bool) -> void:
	_ocupado(true)
	mensaje.text = "Conectando…"
	var err: String = await Red.entrar(usuario.text, clave.text, crear)
	if err == "":
		Red.recordar_sesion(recordar.button_pressed)
		err = await Red.cargar_personaje()
	_ocupado(false)
	await _despues_de_entrar(err)


## Una sesión válida lleva a la selección, o al creador si todavía no hay personajes.
func _despues_de_entrar(err: String) -> void:
	if err != "":
		mensaje.text = "No se pudo conectar al servidor. Revisa tu internet e inténtalo de nuevo." \
			if err.begins_with("No se pudo conectar") else err
		return
	_modo_cuenta(false)
	clave.clear()
	await _mostrar_lista()


func entrar_gmail() -> void:
	if _esperando_google:
		Google.cancelado = true
		return
	var t := await _token_google()
	if t == "":
		return
	_ocupado(true)
	mensaje.text = "Entrando con Gmail…"
	var err: String = await Red.entrar_google(t)
	if err == "":
		Red.recordar_sesion(recordar.button_pressed)
		err = await Red.cargar_personaje()
	_ocupado(false)
	await _despues_de_entrar(err)


## Une Gmail a la cuenta de usuario y clave escrita arriba (y entra con ella).
func unir_gmail() -> void:
	if usuario.text.strip_edges() == "" or clave.text == "":
		mensaje.text = "Completa tu usuario y contraseña en «Gestionar cuenta»."
		return
	_ocupado(true)
	mensaje.text = "Revisando tu cuenta…"
	var err: String = await Red.entrar(usuario.text, clave.text, false)
	_ocupado(false)
	if err != "":
		mensaje.text = err
		return
	var t := await _token_google()
	if t == "":
		return
	_ocupado(true)
	err = await Red.unir_google(t)
	if err == "":
		Red.recordar_sesion(recordar.button_pressed)
		err = await Red.cargar_personaje()
		if err == "":
			mensaje.text = "¡Listo! Tu cuenta ya está unida a Gmail."
	_ocupado(false)
	await _despues_de_entrar(err)


## Abre Google en el navegador y espera (el botón de Gmail sirve para cancelar). "" si no se pudo.
func _token_google() -> String:
	_esperando_google = true
	_ocupado(true)
	boton_gmail.disabled = false
	_ocultar_clave()
	boton_gmail.text = "Cancelar"
	mensaje.text = "Termina en el navegador y vuelve al juego…"
	var r: Dictionary = await Google.pedir_token(self)
	_esperando_google = false
	_ocupado(false)
	boton_gmail.text = "Entrar con Gmail"
	if r.has("error"):
		mensaje.text = str(r["error"])
		return ""
	return str(r["id_token"])


func crear_personaje() -> void:
	_ocupado(true)
	mensaje_personaje.text = "Creando…"
	var err: String = await Red.crear_personaje(bando, raza, campo_nombre.text.strip_edges(), sexo, _cara())
	_ocupado(false)
	if err != "":
		mensaje_personaje.text = err
		return
	await _al_mundo(mensaje_personaje)


func _al_mundo(m: Label) -> void:
	_ocupado(true)
	if not HistoriaE.visto():
		# la primera vez el personaje lee el libro de la intro; el libro entra al mundo solo
		get_tree().change_scene_to_file(LIBRO)
		return
	m.text = "Entrando al mundo…"
	var err: String = await Red.unirse_mundo()
	if err != "":
		_ocupado(false)
		m.text = err
		return
	get_tree().change_scene_to_file(MUNDO)

