extends Control
## Pantalla de entrada (Fase 2): cuenta con usuario y contraseña en el servidor y, si aún no tiene,
## creación del personaje (bando y raza de su bando). Después entra al mundo (principal3d).
## Los accesos a los modelos y las habilidades funcionan antes de autenticar la cuenta.
## Colores de la interfaz: naranja = gatos, azul = perros, dorado = Feral Wars (los del ícono del juego).

const Razas := preload("res://juego3d/jugador/razas.gd")
const Google := preload("res://juego3d/red/google.gd")
const FondoEntrada := preload("res://juego3d/escenas/fondo_entrada.gd")
const MUNDO := "res://juego3d/escenas/principal3d.tscn"
const LIBRO := "res://juego3d/historia/libro_intro.tscn"
const HistoriaE := preload("res://juego3d/historia/estado_historia.gd")
const Filigrana := preload("res://juego3d/escenas/filigrana.gd")
const SERIF := preload("res://juego/fuentes/Cardo-Bold.ttf")
const TEXTO := preload("res://juego/fuentes/Montserrat.ttf")
const CREMA := Color(0.98, 0.92, 0.78)
const OSCURO := Color(0.12, 0.08, 0.1)
const DORADO := Color("f3c77c")
const NARANJA := Color(0.96, 0.55, 0.18)      # gatos
const AZUL := Color(0.24, 0.47, 0.86)         # perros
const ROJO := Color(0.86, 0.27, 0.24)
const FONDO_PANEL := Color("0a1929f5")
const TENUE := Color("c1d2dc")

const Son := preload("res://juego3d/audio/son.gd")

var usuario: LineEdit
var clave: LineEdit
var recordar: CheckBox                # "Recordar mi cuenta" (Red.recordar_sesion): no pedir usuario y clave cada vez
var mensaje: Label
var caja_cuenta: Control
var caja_personaje: Control
var caja_lista: Control               # "Tus personajes": hasta 3 por cuenta (Red.personajes_lista)
var _tarjetas: HBoxContainer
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
var _vp_cara: SubViewport           # vista 3D del personaje que se está creando (raza, sexo y cara elegidos)
var _visor_cara: Node3D
var boton_gmail: Button               # "Entrar con Gmail" (mientras espera al navegador dice "Cancelar")
var _esperando_google := false
# Borrar la cuenta (lo pide Google Play; también en la web: servidor/web/borrar-cuenta.html)
var boton_borrar: Button              # "Borrar mi cuenta", abajo a la derecha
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
var _separacion: Label
var _negrita: FontVariation


func _ready() -> void:
	Son.musica("titulo")
	_negrita = FontVariation.new()
	_negrita.base_font = TEXTO
	_negrita.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 650}
	theme = _tema()
	add_child(FondoEntrada.new())          # el mundo de bloques detrás de todo
	_armar_vineta()
	_armar_logo()
	_armar_cuenta()
	_armar_personaje()
	caja_personaje.visible = false
	_armar_lista()
	caja_lista.visible = false
	_armar_borrar()
	resized.connect(_ordenar_inicio)
	caja_cuenta.visibility_changed.connect(_ordenar_inicio)
	_ordenar_inicio()
	_entrada_animada()
	var volver := Red.al_volver          # se salió del mundo desde Opciones
	Red.al_volver = ""
	if volver == "personajes" and Red.token != "":
		await _mostrar_lista()           # sigue con su sesión: directo a "Tus personajes"
	elif volver == "inicio":
		pass                             # la pantalla de entrar, sin entrar solo (la sesión guardada queda para la próxima)
	elif not Red.sesion_guardada().is_empty():
		_reanudar()


func _process(_delta: float) -> void:
	_separacion.visible = not _registro and mensaje.text.is_empty()
	if mensaje.tooltip_text != mensaje.text:
		mensaje.tooltip_text = mensaje.text


# ------------------------------------------------------------------ estilo

## Tema de la pantalla: sobre todo los globos de ayuda (antes eran letras chicas sin fondo que se salían).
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


func _panel(tam: Vector2, bajar := 60.0, estilo := "panel") -> Panel:
	var p := Panel.new()
	var e := _caja(FONDO_PANEL, Color("c8a36c"), 2, 13)
	e.shadow_color = Color(0, 0, 0, 0.45)
	e.shadow_size = 26
	e.shadow_offset = Vector2(0, 10)
	p.add_theme_stylebox_override("panel", e)
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.position = -tam / 2.0 + Vector2(0, bajar)
	p.size = tam
	_adorno(p, estilo)
	return p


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


## Rótulo chico y tenue sobre cada campo.
func _rotulo(t: String) -> Label:
	var l := _etiqueta(t, 22)
	l.label_settings.font_color = TENUE
	l.label_settings.outline_size = 0
	return l


func _campo(secreto: bool, pista := "") -> LineEdit:
	var c := LineEdit.new()
	c.secret = secreto
	c.placeholder_text = pista
	c.custom_minimum_size = Vector2(520, 64)
	var normal := _caja(Color("06121fed"), Color("43596c"), 2, 8)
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
## tipo: "dorado" (principal), "azul", "blanco" (Gmail), "rojo" (borrar), "oscuro" o "enlace" (solo texto).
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
		_botones.append(b)
		return b
	var fondo: Color
	var texto := CREMA
	match tipo:
		"dorado":
			fondo = Color("efbf72")
			texto = Color(0.24, 0.12, 0.04)
		"naranja":
			fondo = NARANJA
			texto = Color(0.2, 0.09, 0.02)
		"azul":
			fondo = AZUL
			texto = Color.WHITE
		"blanco":
			fondo = Color(0.96, 0.95, 0.93)
			texto = Color(0.18, 0.17, 0.22)
		"rojo":
			fondo = ROJO
			texto = Color.WHITE
		_:
			fondo = Color("193044")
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
	_botones.append(b)
	return b


## hundido = 0 normal, 1 apretado (pierde el relieve de abajo y baja el texto).
func _estilo_boton(fondo: Color, hundido: int) -> StyleBoxFlat:
	var e := _caja(fondo, fondo.lightened(0.28), 1, 8)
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


# ------------------------------------------------------------------ armado

func _degradado(desde: Vector2, hasta: Vector2, colores: PackedColorArray) -> void:
	var fondo := GradientTexture2D.new()
	fondo.width = 256
	fondo.height = 256
	fondo.fill_from = desde
	fondo.fill_to = hasta
	fondo.gradient = Gradient.new()
	fondo.gradient.colors = colores
	fondo.gradient.offsets = PackedFloat32Array([0.0,0.5,1.0])
	var velo := TextureRect.new()
	velo.texture = fondo
	velo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	velo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	velo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(velo)


func _armar_vineta() -> void:
	var nada := Color("05122000")
	_degradado(Vector2.ZERO, Vector2(0,0.43), [Color("050e20ed"), Color("06152787"), nada])
	_degradado(Vector2(0,0.63), Vector2.DOWN, [nada, Color("06132364"), Color("040d1bf7")])
	_degradado(Vector2(0.5,0), Vector2.RIGHT, [nada, Color("041326a0"), Color("030d1aef")])


func _adorno(padre: Control, motivo: String, pos := Vector2.ZERO, tam := Vector2.ZERO) -> Control:
	var dibujo := Filigrana.new(motivo)
	padre.add_child(dibujo)
	if tam == Vector2.ZERO:
		dibujo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	else:
		dibujo.position = pos
		dibujo.size = tam
	return dibujo


func _armar_logo() -> void:
	_logo = _adorno(self, "titulo", Vector2.ZERO, Vector2(1100,230))
	_logo.pivot_offset = _logo.size / 2
	for r in [FondoEntrada.GATO, FondoEntrada.PERRO]:
		var b := _boton(Razas.nombre(r))
		b.name = r
		b.custom_minimum_size = Vector2(316,70)
		b.size = b.custom_minimum_size
		b.add_theme_font_override("font", SERIF)
		b.add_theme_font_size_override("font_size",32)
		b.tooltip_text = "Ver modelo 3D y habilidades de %s" % Razas.nombre(r)
		b.pressed.connect(_inspeccionar.bind(r))
		add_child(b)
		_adorno(b, "lupa", Vector2(15,15), Vector2(40,40))
		_heroes.append(b)


func _ordenar_inicio() -> void:
	var acceso := caja_cuenta.visible
	var x := size.x * 0.32
	_logo.position = (Vector2(x,size.y*0.14) if acceso else Vector2(size.x/2,87)) - _logo.pivot_offset
	_logo.scale = Vector2.ONE * (1.0 if acceso else 0.58)
	caja_cuenta.position = Vector2(size.x*0.815,size.y*0.5) - caja_cuenta.size/2
	boton_borrar.position = Vector2(size.x*0.815-boton_borrar.size.x/2,caja_cuenta.position.y+caja_cuenta.size.y+14)
	for i in _heroes.size():
		var b := _heroes[i]
		b.visible = acceso
		b.position = Vector2(x+(2*i-1)*minf(size.x,size.y*16.0/9.0)*0.18,size.y*0.88)-b.size/2
	if not acceso:
		_ocultar_clave()


func _entrada_animada() -> void:
	for n in [_logo,caja_cuenta,boton_borrar,_heroes[0],_heroes[1]]:
		n.modulate.a = 0
		create_tween().tween_property(n,"modulate:a",1.0,0.52).set_delay(0.0 if n == _logo else 0.16)


func _poner(padre: Control, nodo: Control, y: float, alto: float, x := 50.0, ancho := 510.0) -> void:
	padre.add_child(nodo)
	nodo.position = Vector2(x,y)
	nodo.custom_minimum_size = Vector2(ancho,alto)
	nodo.size = nodo.custom_minimum_size


func _datos(t: String, pista: String, y: float, secreto := false, repetido := false) -> LineEdit:
	var rotulo := _rotulo(t)
	_poner(caja_cuenta,rotulo,y,30)
	if repetido:
		_rotulo_confirmar = rotulo
	var c := _campo(secreto,pista)
	_poner(caja_cuenta,c,y+38,72)
	for estado in ["normal","focus"]:
		var e := c.get_theme_stylebox(estado) as StyleBoxFlat
		e.content_margin_left = 63
		e.content_margin_right = 68 if secreto else 20
	_adorno(c,"candado" if secreto else "usuario",Vector2(12,12),Vector2(48,48))
	return c


func _armar_cuenta() -> void:
	caja_cuenta = _panel(Vector2(610,820),0.0,"cuenta")
	caja_cuenta.set_anchors_preset(Control.PRESET_TOP_LEFT)
	add_child(caja_cuenta)
	_titulo_cuenta = _etiqueta("Iniciar sesión",52)
	_titulo_cuenta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_poner(caja_cuenta,_titulo_cuenta,48,70)
	usuario = _datos("Usuario","Tu nombre de usuario",134)
	clave = _datos("Contraseña","Tu contraseña",263,true)
	_ojo = _boton("","enlace")
	_ojo.toggle_mode = true
	_poner(clave,_ojo,1,70,440,69)
	var dibujo := _adorno(_ojo,"ojo")
	_ojo.mouse_entered.connect(dibujo.queue_redraw)
	_ojo.mouse_exited.connect(dibujo.queue_redraw)
	_ojo.toggled.connect(func(ver: bool) -> void:
		clave.secret = not ver
		_ojo.tooltip_text = "Ocultar contraseña" if ver else "Mostrar contraseña"
		dibujo.queue_redraw())
	_confirmar = _datos("Repite tu contraseña","Confirma tu contraseña",392,true,true)
	recordar = _casilla("Recordar mi cuenta",Red.recordar)
	recordar.tooltip_text = "Recuerda la sesión en este dispositivo.\nDesmarca esta opción en un equipo compartido."
	_poner(caja_cuenta,recordar,385,52,50,390)
	_entrar = _boton("Entrar al mundo","dorado")
	_entrar.add_theme_font_size_override("font_size",30)
	_entrar.pressed.connect(_enviar)
	_poner(caja_cuenta,_entrar,450,75)
	_adorno(_entrar,"accion")
	boton_gmail = _boton("Entrar con Gmail")
	boton_gmail.pressed.connect(entrar_gmail)
	_poner(caja_cuenta,boton_gmail,604,68)
	_adorno(boton_gmail,"carta",Vector2(22,14),Vector2(40,40))
	_unir = _boton("Unir Gmail a mi cuenta","enlace")
	_unir.add_theme_font_size_override("font_size",22)
	_unir.tooltip_text = "Escribe tu usuario y contraseña antes de vincular Gmail."
	_unir.pressed.connect(unir_gmail)
	_poner(caja_cuenta,_unir,677,46)
	_alternar = _boton("Crear cuenta","enlace")
	_alternar.add_theme_color_override("font_color",DORADO)
	_alternar.add_theme_color_override("font_hover_color",CREMA)
	_alternar.pressed.connect(func() -> void: _modo_cuenta(not _registro))
	_poner(caja_cuenta,_alternar,739,55)
	var linea := ColorRect.new()
	linea.color = Color(DORADO,0.28)
	_poner(caja_cuenta,linea,731,1)
	mensaje = _etiqueta("",21)
	mensaje.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mensaje.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mensaje.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	mensaje.label_settings.font_color = Color("ffda96")
	mensaje.mouse_filter = Control.MOUSE_FILTER_PASS
	mensaje.max_lines_visible = 2
	mensaje.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_poner(caja_cuenta,mensaje,528,73)
	_separacion = _etiqueta("o",23)
	_separacion.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_separacion.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_poner(caja_cuenta,_separacion,528,73)
	for x in [0,287]:
		var raya := ColorRect.new()
		raya.color = Color("7b96a265")
		_poner(_separacion,raya,37,1,x,223)
	usuario.text_submitted.connect(func(_t: String) -> void: clave.grab_focus())
	clave.text_submitted.connect(func(_t: String) -> void:
		if _registro:
			_confirmar.grab_focus()
		else:
			_enviar())
	_confirmar.text_submitted.connect(func(_t: String) -> void: _enviar())
	_modo_cuenta(false)


func _ocultar_clave() -> void:
	_ojo.button_pressed = false
	_ojo.tooltip_text = "Mostrar contraseña"
	clave.secret = true


func _modo_cuenta(crear: bool) -> void:
	_registro = crear
	_ocultar_clave()
	_titulo_cuenta.text = "Crear cuenta" if crear else "Iniciar sesión"
	_entrar.text = "Crear cuenta" if crear else "Entrar al mundo"
	_alternar.text = "Volver a iniciar sesión" if crear else "Crear cuenta"
	_confirmar.visible = crear
	_confirmar.clear()
	_rotulo_confirmar.visible = crear
	boton_gmail.visible = not crear
	_unir.visible = not crear
	_separacion.visible = not crear
	var extra := 129.0 if crear else 0.0
	recordar.position.y = 385 + extra
	_entrar.position.y = 450 + extra
	mensaje.position.y = 528 + extra
	mensaje.text = ""


func _enviar() -> void:
	if _entrar.disabled or _esperando_google: return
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


## "Borrar mi cuenta": botón chico abajo a la derecha y su panel (usuario y clave o Gmail, y escribir BORRAR).
func _armar_borrar() -> void:
	boton_borrar = _boton("Borrar mi cuenta", "enlace")
	boton_borrar.custom_minimum_size = Vector2(220, 48)
	boton_borrar.add_theme_font_size_override("font_size", 20)
	boton_borrar.add_theme_color_override("font_color", Color("aec2cd"))
	boton_borrar.add_theme_color_override("font_hover_color", ROJO.lightened(0.25))
	boton_borrar.size = Vector2(220, 48)
	boton_borrar.pressed.connect(abrir_borrar)
	add_child(boton_borrar)
	caja_borrar = _panel(Vector2(680, 790), 60.0)
	caja_borrar.visible = false
	add_child(caja_borrar)
	var v := VBoxContainer.new()
	v.position = Vector2(80, 36)
	v.size = Vector2(520, 700)
	v.add_theme_constant_override("separation", 8)
	caja_borrar.add_child(v)
	var aviso := _etiqueta("Se borran tu cuenta y tu personaje para siempre (nivel, equipo, objetos y oro). " \
		+ "No se puede deshacer.", 22)
	aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	aviso.custom_minimum_size = Vector2(520, 0)
	aviso.label_settings.font_color = Color(1.0, 0.72, 0.66)
	v.add_child(aviso)
	v.add_child(_rotulo("Usuario"))
	borrar_usuario = _campo(false)
	borrar_usuario.custom_minimum_size.y = 56
	v.add_child(borrar_usuario)
	v.add_child(_rotulo("Contraseña"))
	borrar_clave = _campo(true)
	borrar_clave.custom_minimum_size.y = 56
	v.add_child(borrar_clave)
	v.add_child(_rotulo("Escribe BORRAR para confirmar"))
	borrar_confirmar = _campo(false)
	borrar_confirmar.custom_minimum_size.y = 56
	v.add_child(borrar_confirmar)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	var con_clave := _boton("Borrar", "rojo")
	con_clave.tooltip_text = "Borra la cuenta del usuario y contraseña de arriba."
	con_clave.pressed.connect(func() -> void: borrar_cuenta(false))
	var con_gmail := _boton("Borrar con Gmail", "blanco")
	con_gmail.add_theme_font_size_override("font_size", 24)
	con_gmail.tooltip_text = "Borra la cuenta con la que entras con Gmail."
	con_gmail.pressed.connect(func() -> void: borrar_cuenta(true))
	h.add_child(con_clave)
	h.add_child(con_gmail)
	v.add_child(h)
	var volver := _boton("Volver")
	volver.pressed.connect(cerrar_borrar)
	v.add_child(volver)
	mensaje_borrar = _etiqueta("", 22)
	mensaje_borrar.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mensaje_borrar.custom_minimum_size = Vector2(520, 0)
	v.add_child(mensaje_borrar)


func abrir_borrar() -> void:
	if _esperando_google:
		return
	borrar_usuario.text = usuario.text
	borrar_clave.text = ""
	borrar_confirmar.text = ""
	mensaje_borrar.text = ""
	caja_cuenta.visible = false
	caja_personaje.visible = false
	boton_borrar.visible = false
	caja_borrar.visible = true


func cerrar_borrar() -> void:
	if _esperando_google:
		Google.cancelado = true
		return
	caja_borrar.visible = false
	caja_cuenta.visible = true
	boton_borrar.visible = true


## Entra (usuario y clave, o Gmail) solo para borrar esa cuenta; no entra al mundo.
func borrar_cuenta(gmail: bool) -> void:
	if borrar_confirmar.text.strip_edges().to_upper() != "BORRAR":
		mensaje_borrar.text = "Escribe BORRAR en la última casilla para confirmar."
		return
	var err := ""
	if gmail:
		mensaje_borrar.text = "Termina en el navegador y vuelve al juego…"
		var r: Dictionary = await Google.pedir_token(self)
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
	mensaje_borrar.text = "Listo: tu cuenta se borró."


const Visor := preload("res://juego3d/astra/visor.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")

func _inspeccionar(heroe := "") -> void:
	get_viewport().gui_release_focus()
	_ocultar_clave()
	var personaje := raza if heroe.is_empty() else heroe
	var genero := sexo if heroe.is_empty() else "macho"
	var cara := _cara() if heroe.is_empty() else {}
	var velo := ColorRect.new()
	velo.color = Color(0.025, 0.04, 0.085, 0.92)
	velo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(velo)
	var placa := _panel(Vector2(1180, 660), 0)
	velo.add_child(placa)
	var visor := Visor.new()
	placa.add_child(visor)
	visor.position = Vector2(25, 45)
	visor.preparar(personaje, genero, Vector2(500, 515), true, cara)
	var giro := _etiqueta("Arrastra para girar", 25)
	giro.position = Vector2(160, 566)
	placa.add_child(giro)
	var titulo := _etiqueta(Razas.nombre(personaje) + " · " + Razas.clase(personaje), 33)
	titulo.position = Vector2(540, 40)
	placa.add_child(titulo)
	var partida := HBoxContainer.new()
	partida.add_theme_constant_override("separation", 10)
	partida.position = Vector2(540, 90)
	placa.add_child(partida)
	_poner_stats_raza(partida, 18, personaje)
	var fila := 0
	for rama in Progresion.nueva(personaje).arbol().get("ramas", []):
		if rama.habilidades.is_empty():
			continue
		var h: Dictionary = rama.habilidades[0]
		var l := _etiqueta(str(rama.nombre) + "  /  " + str(h.nombre), 25)
		l.position = Vector2(540, 137 + fila * 130)
		l.label_settings.font_color = DORADO
		placa.add_child(l)
		var desc := _etiqueta(str(h.get("texto", h.get("descripcion", ""))), 20)
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc.size = Vector2(595, 86)
		desc.max_lines_visible = 3
		desc.position = l.position + Vector2(0, 35)
		placa.add_child(desc)
		fila += 1
	var salir := _boton("Volver a la selección" if heroe.is_empty() else "Volver al inicio", "dorado")
	salir.position = Vector2(540, 543)
	salir.size = Vector2(565, 72)
	salir.pressed.connect(velo.queue_free)
	placa.add_child(salir)


func _armar_personaje() -> void:
	# crece hacia abajo (bajar 80): arriba queda donde estaba, debajo del logo. Es la misma pantalla en PC y celular.
	caja_personaje = _panel(Vector2(1500, 840), 80.0)
	add_child(caja_personaje)
	var v := VBoxContainer.new()
	v.position = Vector2(60, 32)
	v.size = Vector2(1380, 776)
	v.add_theme_constant_override("separation", 10)
	caja_personaje.add_child(v)
	var hn := HBoxContainer.new()
	hn.add_theme_constant_override("separation", 20)
	hn.add_child(_etiqueta("Nombre de tu personaje", 34))
	campo_nombre = _campo(false)
	campo_nombre.max_length = 16
	campo_nombre.placeholder_text = "3 a 16 letras"
	campo_nombre.add_theme_color_override("font_placeholder_color", Color(CREMA, 0.45))
	hn.add_child(campo_nombre)
	v.add_child(hn)
	v.add_child(_etiqueta("Elige tu bando", 34))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 30)
	for b in ["gatos", "perros"]:
		var bt := _boton("Gatos" if b == "gatos" else "Perros")
		bt.custom_minimum_size = Vector2(360, 72)
		bt.toggle_mode = true
		bt.add_theme_stylebox_override("pressed", _estilo_boton(Color("855032") if b == "gatos" else Color("26588c"), 0))
		bt.add_theme_stylebox_override("hover_pressed", bt.get_theme_stylebox("pressed"))
		bt.add_theme_color_override("font_pressed_color", Color.WHITE)
		bt.pressed.connect(func() -> void: elegir_bando(b))
		hb.add_child(bt)
		_botones_bando[b] = bt
	# sexo: en la misma fila que el bando (la pantalla es la misma en PC y celular); cambia los retratos de las razas
	var hs := HBoxContainer.new()
	hs.add_theme_constant_override("separation", 12)
	hs.add_child(_etiqueta("Sexo", 30))
	for sx in Razas.SEXOS:
		var bs := _boton(Razas.SEXO_NOMBRE[sx])
		bs.custom_minimum_size = Vector2(190, 72)
		bs.toggle_mode = true
		bs.add_theme_stylebox_override("pressed", _estilo_boton(Color("3e5a67"), 0))
		bs.add_theme_stylebox_override("hover_pressed", bs.get_theme_stylebox("pressed"))
		bs.add_theme_color_override("font_pressed_color", DORADO)
		bs.pressed.connect(func() -> void: elegir_sexo(sx))
		hs.add_child(bs)
		_botones_sexo[sx] = bs
	var sep := Control.new()
	sep.custom_minimum_size = Vector2(20, 0)
	hb.add_child(sep)
	hb.add_child(hs)
	v.add_child(hb)
	v.add_child(_etiqueta("Elige tu raza", 34))
	# las razas y, a la derecha, cómo queda el personaje con la cara elegida
	var hr := HBoxContainer.new()
	hr.add_theme_constant_override("separation", 18)
	_grilla = HBoxContainer.new()
	_grilla.add_theme_constant_override("separation", 12)
	_grilla.custom_minimum_size = Vector2(1122, 240)
	hr.add_child(_grilla)
	hr.add_child(_armar_vista_cara())
	v.add_child(hr)
	var ht := HBoxContainer.new()                    # raza y clase y, en la misma línea, con qué stats parte
	ht.add_theme_constant_override("separation", 36)
	texto_raza = _etiqueta("", 29)
	ht.add_child(texto_raza)
	_stats_raza = HBoxContainer.new()
	_stats_raza.add_theme_constant_override("separation", 14)
	ht.add_child(_stats_raza)
	v.add_child(ht)
	var hf := HBoxContainer.new()
	hf.add_theme_constant_override("separation", 60)
	var f_ojos := _selector_cara("Ojos", -1)
	_nombre_ojos = f_ojos.get_meta("nombre")
	hf.add_child(f_ojos)
	var f_boca := _selector_cara("Boca", 1)
	_nombre_boca = f_boca.get_meta("nombre")
	hf.add_child(f_boca)
	_boton_personalizar = _boton("Personalizar")
	_boton_personalizar.size_flags_horizontal = Control.SIZE_EXPAND | Control.SIZE_SHRINK_END
	_boton_personalizar.pressed.connect(abrir_personalizar)
	hf.add_child(_boton_personalizar)
	v.add_child(hf)
	var hc := HBoxContainer.new()
	hc.alignment = BoxContainer.ALIGNMENT_CENTER
	hc.add_theme_constant_override("separation", 20)
	var crear := _boton("Crear personaje", "dorado")
	crear.custom_minimum_size = Vector2(340, 64)
	crear.pressed.connect(crear_personaje)
	hc.add_child(crear)
	var inspeccion := _boton("Ver en 3D y habilidades")
	inspeccion.custom_minimum_size.x = 440
	inspeccion.pressed.connect(_inspeccionar)
	hc.add_child(inspeccion)
	var volver := _boton("Volver")
	volver.pressed.connect(func() -> void:
		caja_personaje.visible = false
		_mostrar_lista())
	hc.add_child(volver)
	v.add_child(hc)
	mensaje_personaje = _etiqueta("", 22)
	v.add_child(mensaje_personaje)
	_marcar_sexo()
	elegir_bando("gatos")


## Recuadro con el personaje en 3D (de frente a la cámara, como en el retrato del HUD).
func _armar_vista_cara() -> Control:
	var marco := Panel.new()
	marco.add_theme_stylebox_override("panel", _caja(Color("142d44"), DORADO.darkened(0.35), 2, 18))
	marco.custom_minimum_size = Vector2(240, 240)
	marco.gui_input.connect(func(e: InputEvent) -> void:      # tocar la foto también abre la pantalla de personalizar
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
			abrir_personalizar())
	_vp_cara = SubViewport.new()
	_vp_cara.own_world_3d = true
	_vp_cara.transparent_bg = true
	_vp_cara.size = Vector2i(240, 240)
	_vp_cara.render_target_update_mode = SubViewport.UPDATE_ONCE   # se vuelve a dibujar en _mostrar_cara
	add_child(_vp_cara)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 1.1                                 # más cerca que el retrato del HUD: cabeza y hombros (la cara está a ~1,2-1,4 m)
	cam.position = Vector3(0.0, 1.78, 4.0)         # mira al centro ~1,3 m: entran las orejas más altas (~1,83 m)
	cam.rotation = Vector3(-0.12, 0.0, 0)
	_vp_cara.add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.6, 0.5, 0)
	_vp_cara.add_child(luz)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.75, 0.72, 0.8)
	amb.environment.ambient_light_energy = 0.8
	_vp_cara.add_child(amb)
	_visor_cara = Node3D.new()
	_visor_cara.rotation.y = 0.3
	_vp_cara.add_child(_visor_cara)
	var t := TextureRect.new()
	t.texture = _vp_cara.get_texture()
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marco.add_child(t)
	return marco


## "Ojos ◀ Clásicos ▶": paso = -1 para los ojos, 1 para la boca (solo para saber cuál cambia).
func _selector_cara(titulo: String, paso: int) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	var t := _etiqueta(titulo, 30)
	t.custom_minimum_size = Vector2(80, 0)
	h.add_child(t)
	var nombre_l := _etiqueta("", 28)
	nombre_l.custom_minimum_size = Vector2(230, 0)
	nombre_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for d in [-1, 1]:
		var b := _boton("◀" if d < 0 else "▶")
		b.custom_minimum_size = Vector2(72, 64)
		b.pressed.connect(func() -> void: cambiar_cara("ojos" if paso < 0 else "boca", d))
		h.add_child(b)
		if d < 0:
			h.add_child(nombre_l)
	h.set_meta("nombre", nombre_l)
	return h


## "Tus personajes": tres tarjetas (personaje o ranura vacía), Jugar / Borrar / Crear, y Salir.
func _armar_lista() -> void:
	caja_lista = _panel(Vector2(1500, 760))
	add_child(caja_lista)
	var v := VBoxContainer.new()
	v.position = Vector2(60, 36)
	v.size = Vector2(1380, 690)
	v.add_theme_constant_override("separation", 18)
	caja_lista.add_child(v)
	v.add_child(_etiqueta("Tus personajes", 40))
	_tarjetas = HBoxContainer.new()
	_tarjetas.add_theme_constant_override("separation", 30)
	_tarjetas.alignment = BoxContainer.ALIGNMENT_CENTER
	_tarjetas.custom_minimum_size = Vector2(1380, 500)
	v.add_child(_tarjetas)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 24)
	var salir := _boton("Cerrar sesión")
	salir.tooltip_text = "Sale de la cuenta y la olvida en este equipo: la próxima vez pide usuario y contraseña."
	salir.pressed.connect(salir_de_cuenta)
	hb.add_child(salir)
	mensaje_lista = _etiqueta("", 24)
	mensaje_lista.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mensaje_lista.custom_minimum_size = Vector2(1000, 64)
	mensaje_lista.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	hb.add_child(mensaje_lista)
	v.add_child(hb)
	# confirmación de borrado (encima de la lista)
	caja_borrar_pj = _panel(Vector2(760, 420))
	add_child(caja_borrar_pj)
	caja_borrar_pj.visible = false
	var vb := VBoxContainer.new()
	vb.position = Vector2(60, 40)
	vb.size = Vector2(640, 340)
	vb.add_theme_constant_override("separation", 14)
	caja_borrar_pj.add_child(vb)
	_borrar_texto = _etiqueta("", 26)
	_borrar_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_borrar_texto.custom_minimum_size = Vector2(640, 110)
	vb.add_child(_borrar_texto)
	_borrar_nombre = _campo(false)
	_borrar_nombre.custom_minimum_size = Vector2(640, 64)
	vb.add_child(_borrar_nombre)
	var hb2 := HBoxContainer.new()
	hb2.add_theme_constant_override("separation", 20)
	var si := _boton("Borrar para siempre", "rojo")
	si.custom_minimum_size = Vector2(330, 64)
	si.pressed.connect(confirmar_borrar_personaje)
	hb2.add_child(si)
	var no := _boton("Cancelar")
	no.pressed.connect(func() -> void:
		caja_borrar_pj.visible = false
		caja_lista.visible = true)
	hb2.add_child(no)
	vb.add_child(hb2)


## Una tarjeta: retrato, nombre, raza y clase, nivel; Jugar y Borrar. Vacía: "Crear personaje".
func _tarjeta(i: int, d: Dictionary) -> Control:
	var caja := PanelContainer.new()
	caja.custom_minimum_size = Vector2(420, 500)
	var estilo := _caja(Color("142a3e") if not d.is_empty() else Color("0a1623"), DORADO if int(_lista.get("activa", 0)) == i else Color("415972"), 2, 11)
	estilo.content_margin_left = 20
	estilo.content_margin_right = 20
	estilo.content_margin_top = 16
	estilo.content_margin_bottom = 16
	caja.add_theme_stylebox_override("panel", estilo)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	caja.add_child(v)
	if d.is_empty():
		var mas := _etiqueta("+", 94)
		mas.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		mas.modulate = DORADO
		v.add_child(mas)
		var vacia := _etiqueta("Ranura libre", 26)
		vacia.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(vacia)
		var crear := _boton("Crear personaje")
		crear.custom_minimum_size = Vector2(320, 64)
		crear.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		crear.pressed.connect(abrir_creador)
		v.add_child(crear)
		return caja
	var r := str(d.get("raza", ""))
	var foto := Visor.new()
	v.add_child(foto)
	foto.preparar(r, str(d.get("sexo", "macho")), Vector2(380, 220), true, d, str(d.get("clase", "")))
	var n := _etiqueta(str(d.get("nombre", "")), 36)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.label_settings.font_color = Color(1.0, 0.86, 0.45) if int(_lista.get("activa", 0)) == i else CREMA
	n.clip_text = true
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	n.tooltip_text = n.text
	v.add_child(n)
	var info := _etiqueta("%s · %s" % [Razas.nombre(r), Razas.clase(r, str(d.get("clase", "")))], 21)
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(info)
	var nv := _etiqueta("Nivel %d · %s" % [int(d.get("nivel", 1)), Razas.SEXO_NOMBRE[Razas.sexo_valido(d.get("sexo", "macho"))]], 26)
	nv.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(nv)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 14)
	var jugar := _boton("Jugar", "dorado")
	jugar.custom_minimum_size = Vector2(200, 64)
	jugar.pressed.connect(func() -> void: jugar_con(i))
	h.add_child(jugar)
	var borrar := _boton("Borrar")
	borrar.custom_minimum_size = Vector2(150, 64)
	borrar.add_theme_font_size_override("font_size", 22)
	borrar.pressed.connect(func() -> void: abrir_borrar_personaje(i, str(d.get("nombre", ""))))
	h.add_child(borrar)
	v.add_child(h)
	return caja


## Pide la lista al servidor y la muestra (después de entrar a la cuenta).
func _mostrar_lista(aviso := "") -> void:
	caja_cuenta.visible = false
	boton_borrar.visible = false
	caja_personaje.visible = false
	caja_borrar_pj.visible = false
	caja_lista.visible = true
	mensaje_lista.text = "Cargando tus personajes…"
	_ocupado(true)
	var r: Dictionary = await Red.personajes_lista()
	_ocupado(false)
	if r.has("error"):
		mensaje_lista.text = str(r["error"])
		return
	_pintar_lista(r, aviso)


func _pintar_lista(r: Dictionary, aviso := "") -> void:
	_lista = r
	for c in _tarjetas.get_children():
		c.queue_free()
	var ranuras: Array = r.get("ranuras", [])
	var hay := false
	for i in 3:
		var d: Dictionary = ranuras[i] if i < ranuras.size() and ranuras[i] is Dictionary else {}
		hay = hay or not d.is_empty()
		_tarjetas.add_child(_tarjeta(i + 1, d))
	mensaje_lista.text = aviso if aviso != "" else ("Elige con quién jugar." if hay else "Crea tu primer personaje.")


func abrir_creador() -> void:
	caja_lista.visible = false
	caja_personaje.visible = true
	campo_nombre.text = ""
	mensaje_personaje.text = ""
	ojos = 0
	boca = 0
	tonos = Razas.tonos_de(null)
	_mostrar_cara()
	campo_nombre.grab_focus()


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


func abrir_borrar_personaje(i: int, nombre_pj: String) -> void:
	_borrar_ranura = i
	_borrar_texto.text = "Vas a borrar a %s para siempre, con su nivel, equipo y oro. Para confirmar, escribe su nombre:" % nombre_pj
	_borrar_nombre.text = ""
	caja_lista.visible = false
	caja_borrar_pj.visible = true
	_borrar_nombre.grab_focus()


func confirmar_borrar_personaje() -> void:
	_ocupado(true)
	var err: String = await Red.borrar_personaje(_borrar_ranura, _borrar_nombre.text.strip_edges())
	_ocupado(false)
	if err != "":
		_borrar_texto.text = err
		return
	Red.personaje = {}
	await _mostrar_lista("Personaje borrado.")


## Cierra la sesión (también la olvida en el equipo) y vuelve a la pantalla de entrar.
func salir_de_cuenta() -> void:
	Red.cerrar_sesion()                      # avisa al servidor en segundo plano; no hay que esperarlo
	caja_lista.visible = false
	caja_cuenta.visible = true
	boton_borrar.visible = true
	clave.text = ""
	mensaje.text = ""


func _llenar_razas() -> void:
	for n in _grilla.get_children():
		n.queue_free()
	_botones_raza.clear()
	for r in Razas.BANDOS[bando]:
		var marco := PanelContainer.new()
		marco.add_theme_stylebox_override("panel", _caja(Color("142a3e"), Color("3c566d"), 2, 8))
		var caja := VBoxContainer.new()
		marco.add_child(caja)
		var bt := TextureButton.new()
		bt.texture_normal = Razas.retrato(r, sexo)
		bt.ignore_texture_size = true
		bt.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		bt.custom_minimum_size = Vector2(146, 180)
		bt.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		bt.pressed.connect(func() -> void: elegir_raza(r))
		caja.add_child(bt)
		var l := _etiqueta(Razas.nombre(r), 19)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(146, 0)
		caja.add_child(l)
		_grilla.add_child(marco)
		_botones_raza[r] = bt
	elegir_raza(raza if raza in Razas.BANDOS[bando] else Razas.BANDOS[bando][0])


# ------------------------------------------------------------------ acciones

## Macho o hembra: la raza elegida se queda; cambian los retratos al otro sexo de cada raza.
func elegir_sexo(s: String) -> void:
	sexo = Razas.sexo_valido(s)
	_marcar_sexo()
	_llenar_razas()


func _marcar_sexo() -> void:
	for k in _botones_sexo:
		_botones_sexo[k].set_pressed_no_signal(k == sexo)


func elegir_bando(b: String) -> void:
	bando = b
	for k in _botones_bando:
		_botones_bando[k].set_pressed_no_signal(k == b)
	_llenar_razas()


func elegir_raza(r: String) -> void:
	raza = r
	for k in _botones_raza:
		var icono: TextureButton = _botones_raza[k]
		icono.modulate = Color.WHITE if k == r else Color(0.8, 0.8, 0.8)
		var marco := icono.get_parent().get_parent() as PanelContainer
		var estilo := marco.get_theme_stylebox("panel") as StyleBoxFlat
		estilo.border_color = DORADO if k == r else Color("3c566d")
		estilo.bg_color = Color("38424a") if k == r else Color("142a3e")
	texto_raza.text = "%s · %s" % [Razas.nombre(r), Razas.clase(r)]
	_poner_stats_raza(_stats_raza)
	_boton_personalizar.visible = se_personaliza()
	_mostrar_cara()


## Los 6 stats con que parte la raza elegida: en verde los que tiene sobre lo normal (10) y en rojo los que tiene bajo eso.
func _poner_stats_raza(donde: HBoxContainer, tam := 20, heroe := "") -> void:
	for h in donde.get_children():
		donde.remove_child(h)
		h.queue_free()
	var p := Progresion.nueva(raza if heroe.is_empty() else heroe)
	for s in Progresion.STATS:
		var etiqueta: String = Progresion.NOMBRE_STAT[s]
		var corto := etiqueta if heroe.is_empty() else etiqueta.left(3).to_upper()
		var l := _etiqueta("%s %d" % [corto, p.stat_inicial(s)], tam)
		l.tooltip_text = etiqueta
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var d := p.stat_raza(s)
		l.label_settings.font_color = CREMA if d == 0 else (Color(0.62, 0.92, 0.55) if d > 0 else Color(1.0, 0.62, 0.55))
		donde.add_child(l)


## ¿La raza y el sexo elegidos ya se pueden personalizar? (las que tienen su modelo con esqueleto)
func se_personaliza() -> bool:
	return not Razas.Vivo.tonos(raza, sexo).is_empty()


## La cara y los colores del personaje que se está creando. En las razas que todavía no se personalizan, los colores de siempre.
func _cara() -> Dictionary:
	return {"ojos": ojos, "boca": boca, "tonos": tonos.duplicate() if se_personaliza() else Razas.tonos_de(null)}


func abrir_personalizar() -> void:
	if not se_personaliza():
		return
	get_viewport().gui_release_focus()                    # que el teclado del celular no tape la pantalla
	var p := Personalizar.new()
	p.listo.connect(func(t: Array) -> void:
		tonos = t
		_mostrar_cara())
	p.abrir(self, raza, sexo, _cara())


## Pasa a la opción siguiente (d = 1) o anterior (d = -1) de ojos o boca, dando la vuelta.
func cambiar_cara(parte: String, d: int) -> void:
	if parte == "ojos":
		ojos = posmod(ojos + d, Razas.OJOS.size())
	else:
		boca = posmod(boca + d, Razas.BOCAS.size())
	_mostrar_cara()


## Nombres de la cara elegida y el modelo 3D de la vista (desnudo y sin arma, como parte el personaje).
func _mostrar_cara() -> void:
	if _nombre_ojos == null or _visor_cara == null or raza == "":
		return
	_nombre_ojos.text = Razas.OJOS[ojos]
	_nombre_boca.text = Razas.BOCAS[boca]
	for h in _visor_cara.get_children():
		_visor_cara.remove_child(h)
		h.queue_free()
	var cuadros := Razas.cargar_modelos_equipo(raza, _visor_cara, {}, null, sexo, _cara())
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	_vp_cara.render_target_update_mode = SubViewport.UPDATE_ONCE


func _ocupado(si: bool) -> void:
	_botones = _botones.filter(func(b) -> bool: return is_instance_valid(b) and not b.is_queued_for_deletion())
	for b in _botones:
		b.disabled = si


## Al abrir el juego con una cuenta recordada: entra solo. Si no se puede, queda la pantalla de siempre.
func _reanudar() -> void:
	var g := Red.sesion_guardada()
	if str(g.get("via", "")) == "clave":
		usuario.text = str(g.get("usuario", ""))
	_ocupado(true)
	recordar.disabled = true
	mensaje.text = "Entrando como %s…" % str(g.get("usuario", "")) if str(g.get("usuario", "")) != "" else "Entrando…"
	var err: String = await Red.reanudar_sesion()
	if err == "":
		err = await Red.cargar_personaje()
	_ocupado(false)
	recordar.disabled = false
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


## Ya con sesión (usuario y clave, o Gmail): elegir personaje si no tiene, o al mundo.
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
		mensaje.text = "Escribe tu usuario y contraseña arriba, y toca \"Unir Gmail a mi cuenta\"."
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

