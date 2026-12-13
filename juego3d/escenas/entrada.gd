extends Control
## Pantalla de entrada (Fase 2): cuenta con usuario y contraseña en el servidor y, si aún no tiene,
## creación del personaje (bando y raza de su bando). Después entra al mundo (principal3d).
## "Jugar sin conexión" (siempre visible; resaltado si falla la conexión): el mismo personaje pero guardado en
## este equipo (user://personaje_local.json), sin servidor.
## Arte: fondo 3D animado (fondo_entrada.gd: isla de bloques con un gato y un perro frente a frente),
## retratos de las razas (arte/personajes) y paneles del HUD para los bandos (arte/hud).
## Colores de la interfaz: naranja = gatos, azul = perros, dorado = Feral Wars (los del ícono del juego).

const Razas := preload("res://juego3d/jugador/razas.gd")
const Google := preload("res://juego3d/red/google.gd")
const FondoEntrada := preload("res://juego3d/escenas/fondo_entrada.gd")
const MUNDO := "res://juego3d/escenas/principal3d.tscn"
const CREMA := Color(0.98, 0.92, 0.78)
const OSCURO := Color(0.12, 0.08, 0.1)
const DORADO := Color(1.0, 0.8, 0.32)
const NARANJA := Color(0.96, 0.55, 0.18)      # gatos
const AZUL := Color(0.24, 0.47, 0.86)         # perros
const ROJO := Color(0.86, 0.27, 0.24)
const FONDO_PANEL := Color(0.08, 0.07, 0.15, 0.88)
const TENUE := Color(0.98, 0.92, 0.78, 0.62)

const Son := preload("res://juego3d/audio/son.gd")

var usuario: LineEdit
var clave: LineEdit
var mensaje: Label
var caja_cuenta: Control
var caja_personaje: Control
var texto_raza: Label
var mensaje_personaje: Label
var _botones: Array[BaseButton] = []
var _botones_raza := {}
var _botones_bando := {}
var _grilla: HBoxContainer
var bando := "gatos"
var raza := ""
var boton_gmail: Button               # "Entrar con Gmail" (mientras espera al navegador dice "Cancelar")
var _esperando_google := false
# Borrar la cuenta (lo pide Google Play; también en la web: servidor/web/borrar-cuenta.html)
var boton_borrar: Button              # "Borrar mi cuenta", abajo a la derecha
var caja_borrar: Control
var borrar_usuario: LineEdit
var borrar_clave: LineEdit
var borrar_confirmar: LineEdit
var mensaje_borrar: Label
var _logo: Control                    # título "Feral Wars" con su subtítulo (flota despacio)
var _reloj := 0.0
var _negrita: FontVariation


func _ready() -> void:
	Son.musica("titulo")
	_negrita = FontVariation.new()
	_negrita.base_font = get_theme_default_font()
	_negrita.variation_embolden = 0.9
	theme = _tema()
	add_child(FondoEntrada.new())          # el mundo de bloques detrás de todo
	_armar_vineta()
	_armar_logo()
	_armar_cuenta()
	_armar_personaje()
	caja_personaje.visible = false
	_armar_borrar()
	_entrada_animada()


func _process(delta: float) -> void:
	_reloj += delta
	if _logo:
		_logo.position.y = 26.0 + sin(_reloj * 1.3) * 6.0


# ------------------------------------------------------------------ estilo

## Tema de la pantalla: sobre todo los globos de ayuda (antes eran letras chicas sin fondo que se salían).
func _tema() -> Theme:
	var t := Theme.new()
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


func _panel(tam: Vector2, bajar := 60.0) -> Panel:
	var p := Panel.new()
	var e := _caja(FONDO_PANEL, DORADO.darkened(0.15), 3, 28)
	e.shadow_color = Color(0, 0, 0, 0.45)
	e.shadow_size = 26
	e.shadow_offset = Vector2(0, 10)
	p.add_theme_stylebox_override("panel", e)
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.position = -tam / 2.0 + Vector2(0, bajar)
	p.size = tam
	return p


func _etiqueta(t: String, tam: int) -> Label:
	var l := Label.new()
	l.text = t
	var ls := LabelSettings.new()
	ls.font_size = tam
	ls.font_color = CREMA
	ls.outline_size = maxi(4, tam / 8)
	ls.outline_color = OSCURO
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
	var normal := _caja(Color(0.03, 0.03, 0.08, 0.85), Color(1, 1, 1, 0.16), 2, 14)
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
	c.add_theme_font_size_override("font_size", 28)
	c.add_theme_color_override("font_color", CREMA)
	c.add_theme_color_override("font_placeholder_color", Color(CREMA, 0.3))
	c.add_theme_color_override("caret_color", DORADO)
	c.add_theme_color_override("selection_color", Color(DORADO, 0.35))
	return c


## Botón con relieve de bloque (borde de abajo más grueso, se "hunde" al apretarlo).
## tipo: "dorado" (principal), "azul", "blanco" (Gmail), "rojo" (borrar), "oscuro" o "enlace" (solo texto).
func _boton(t: String, tipo := "oscuro") -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(250, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 28)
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
			fondo = Color(1.0, 0.72, 0.2)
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
			fondo = Color(0.2, 0.18, 0.32)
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
	var e := _caja(fondo, fondo.darkened(0.38), 0, 16)
	e.border_width_bottom = 2 if hundido else 7
	e.border_width_top = 5 if hundido else 0
	e.border_color = fondo.darkened(0.38)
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
	b.mouse_entered.connect(func() -> void: if not b.disabled: escalar.call(1.04))
	b.mouse_exited.connect(func() -> void: escalar.call(1.0))
	b.button_down.connect(func() -> void: escalar.call(0.96))
	b.button_up.connect(func() -> void: escalar.call(1.04 if b.is_hovered() else 1.0))


# ------------------------------------------------------------------ armado

## Oscurece los bordes y la parte de abajo para que se lea bien la interfaz sobre el mundo.
func _armar_vineta() -> void:
	var g := Gradient.new()
	g.set_color(0, Color(0, 0, 0, 0))
	g.set_color(1, Color(0.02, 0.01, 0.06, 0.62))
	g.set_offset(0, 0.35)
	var tx := GradientTexture2D.new()
	tx.gradient = g
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.45)
	tx.fill_to = Vector2(1.15, 1.1)
	tx.width = 256
	tx.height = 256
	var v := TextureRect.new()
	v.texture = tx
	v.stretch_mode = TextureRect.STRETCH_SCALE
	v.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)


func _armar_logo() -> void:
	var caja := VBoxContainer.new()
	caja.set_anchors_preset(Control.PRESET_TOP_WIDE)
	caja.alignment = BoxContainer.ALIGNMENT_CENTER
	caja.add_theme_constant_override("separation", -14)
	caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(caja)
	_logo = caja
	var titulo := Label.new()
	titulo.text = "FERAL WARS"
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var ls := LabelSettings.new()
	ls.font = _negrita
	ls.font_size = 118
	ls.font_color = DORADO
	ls.outline_size = 26
	ls.outline_color = Color(0.22, 0.1, 0.04)
	ls.shadow_size = 14
	ls.shadow_color = Color(0, 0, 0, 0.55)
	ls.shadow_offset = Vector2(0, 10)
	titulo.label_settings = ls
	caja.add_child(titulo)
	# GATOS (naranja) VS PERROS (azul), los colores del ícono
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 22)
	fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for parte in [["GATOS", NARANJA, 40], ["VS", CREMA, 30], ["PERROS", AZUL.lightened(0.2), 40]]:
		var l := Label.new()
		l.text = parte[0]
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var s := LabelSettings.new()
		s.font = _negrita
		s.font_size = parte[2]
		s.font_color = parte[1]
		s.outline_size = 12
		s.outline_color = Color(0.06, 0.04, 0.1)
		s.shadow_size = 6
		s.shadow_color = Color(0, 0, 0, 0.45)
		s.shadow_offset = Vector2(0, 4)
		l.label_settings = s
		fila.add_child(l)
	caja.add_child(fila)


## El logo cae desde arriba y los paneles suben con un fundido al abrir el juego.
func _entrada_animada() -> void:
	_logo.modulate.a = 0.0
	caja_cuenta.modulate.a = 0.0
	boton_borrar.modulate.a = 0.0
	await get_tree().process_frame          # espera a que se acomoden los tamaños
	var tw := create_tween().set_parallel(true)
	tw.tween_property(_logo, "modulate:a", 1.0, 0.6)
	_logo.scale = Vector2.ONE * 1.25
	_logo.pivot_offset = Vector2(_logo.size.x / 2.0, 90)
	tw.tween_property(_logo, "scale", Vector2.ONE, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var y := caja_cuenta.position.y
	caja_cuenta.position.y = y + 60.0
	tw.tween_property(caja_cuenta, "position:y", y, 0.6).set_delay(0.25).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(caja_cuenta, "modulate:a", 1.0, 0.5).set_delay(0.25)
	tw.tween_property(boton_borrar, "modulate:a", 1.0, 0.5).set_delay(0.6)


## Línea fina con una palabra en medio (separa la cuenta de Gmail).
func _separador(t: String) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 16)
	for i in 2:
		var linea := ColorRect.new()
		linea.color = Color(CREMA, 0.22)
		linea.custom_minimum_size = Vector2(0, 2)
		linea.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		linea.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(linea)
		if i == 0:
			var l := _rotulo(t)
			l.label_settings.font_size = 24
			h.add_child(l)
	return h


func _armar_cuenta() -> void:
	var p := PanelContainer.new()
	var e := _caja(FONDO_PANEL, DORADO.darkened(0.15), 3, 28)
	e.shadow_color = Color(0, 0, 0, 0.45)
	e.shadow_size = 26
	e.shadow_offset = Vector2(0, 10)
	e.content_margin_left = 52
	e.content_margin_right = 52
	e.content_margin_top = 34
	e.content_margin_bottom = 22
	p.add_theme_stylebox_override("panel", e)
	p.custom_minimum_size = Vector2(640, 0)
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_END      # crece hacia abajo: la parte de arriba queda fija bajo el logo
	p.position = Vector2(-320, -185)
	caja_cuenta = p
	add_child(caja_cuenta)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	v.add_child(_rotulo("Usuario"))
	usuario = _campo(false, "Tu usuario")
	v.add_child(usuario)
	var aire := Control.new()
	aire.custom_minimum_size = Vector2(0, 6)
	v.add_child(aire)
	v.add_child(_rotulo("Contraseña"))
	clave = _campo(true, "Tu contraseña")
	v.add_child(clave)
	var aire2 := Control.new()
	aire2.custom_minimum_size = Vector2(0, 12)
	v.add_child(aire2)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 18)
	var entrar := _boton("Entrar", "dorado")
	var crear := _boton("Crear cuenta", "azul")
	entrar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	crear.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	entrar.pressed.connect(func() -> void: entrar_cuenta(false))
	crear.pressed.connect(func() -> void: entrar_cuenta(true))
	h.add_child(entrar)
	h.add_child(crear)
	v.add_child(h)
	v.add_child(_separador("o"))
	# Gmail (juego3d/red/google.gd): entrar, o unirlo a la cuenta de usuario y clave escrita arriba
	boton_gmail = _boton("Entrar con Gmail", "blanco")
	boton_gmail.pressed.connect(entrar_gmail)
	v.add_child(boton_gmail)
	var unir := _boton("Unir Gmail a mi cuenta", "enlace")
	unir.custom_minimum_size = Vector2(0, 44)
	unir.add_theme_font_size_override("font_size", 22)
	unir.tooltip_text = "Escribe tu usuario y contraseña arriba y toca aquí:\ndespués podrás entrar también con Gmail."
	unir.pressed.connect(unir_gmail)
	v.add_child(unir)
	mensaje = _etiqueta("", 22)
	mensaje.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mensaje.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mensaje.custom_minimum_size = Vector2(520, 30)
	v.add_child(mensaje)
	usuario.text_submitted.connect(func(_t: String) -> void: clave.grab_focus())
	clave.text_submitted.connect(func(_t: String) -> void: entrar_cuenta(false))


## "Borrar mi cuenta": botón chico abajo a la derecha y su panel (usuario y clave o Gmail, y escribir BORRAR).
func _armar_borrar() -> void:
	boton_borrar = _boton("Borrar mi cuenta", "enlace")
	boton_borrar.custom_minimum_size = Vector2(220, 48)
	boton_borrar.add_theme_font_size_override("font_size", 20)
	boton_borrar.add_theme_color_override("font_color", Color(CREMA, 0.45))
	boton_borrar.add_theme_color_override("font_hover_color", ROJO.lightened(0.25))
	boton_borrar.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	boton_borrar.position = Vector2(-250, -70)
	boton_borrar.size = Vector2(220, 48)
	boton_borrar.pressed.connect(abrir_borrar)
	add_child(boton_borrar)
	caja_borrar = _panel(Vector2(680, 650), 95.0)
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


func _armar_personaje() -> void:
	caja_personaje = _panel(Vector2(1500, 700))
	add_child(caja_personaje)
	var v := VBoxContainer.new()
	v.position = Vector2(60, 36)
	v.size = Vector2(1380, 630)
	v.add_theme_constant_override("separation", 16)
	caja_personaje.add_child(v)
	v.add_child(_etiqueta("Elige tu bando", 34))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 30)
	for b in ["gatos", "perros"]:
		var bt := TextureButton.new()
		bt.texture_normal = load("res://arte/hud/panel_region_%s.png" % ("gato" if b == "gatos" else "perro"))
		bt.ignore_texture_size = true
		bt.stretch_mode = TextureButton.STRETCH_SCALE
		bt.custom_minimum_size = Vector2(360, 72)
		var l := _etiqueta("Gatos" if b == "gatos" else "Perros", 32)
		l.set_anchors_preset(Control.PRESET_FULL_RECT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		bt.add_child(l)
		bt.pressed.connect(func() -> void: elegir_bando(b))
		hb.add_child(bt)
		_botones_bando[b] = bt
		_botones.append(bt)
	v.add_child(hb)
	v.add_child(_etiqueta("Elige tu raza", 34))
	_grilla = HBoxContainer.new()
	_grilla.add_theme_constant_override("separation", 14)
	_grilla.custom_minimum_size = Vector2(1380, 250)
	v.add_child(_grilla)
	texto_raza = _etiqueta("", 30)
	v.add_child(texto_raza)
	var crear := _boton("Crear personaje", "dorado")
	crear.custom_minimum_size = Vector2(340, 64)
	crear.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	crear.pressed.connect(crear_personaje)
	v.add_child(crear)
	mensaje_personaje = _etiqueta("", 22)
	v.add_child(mensaje_personaje)
	elegir_bando("gatos")


func _llenar_razas() -> void:
	for n in _grilla.get_children():
		n.queue_free()
	_botones_raza.clear()
	for r in Razas.BANDOS[bando]:
		var caja := VBoxContainer.new()
		var bt := TextureButton.new()
		bt.texture_normal = Razas.retrato(r)
		bt.ignore_texture_size = true
		bt.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		bt.custom_minimum_size = Vector2(180, 200)
		bt.pressed.connect(func() -> void: elegir_raza(r))
		caja.add_child(bt)
		var l := _etiqueta(Razas.nombre(r), 20)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.custom_minimum_size = Vector2(180, 0)
		caja.add_child(l)
		_grilla.add_child(caja)
		_botones_raza[r] = bt
	elegir_raza(Razas.BANDOS[bando][0])


# ------------------------------------------------------------------ acciones

func elegir_bando(b: String) -> void:
	bando = b
	for k in _botones_bando:
		_botones_bando[k].modulate = Color.WHITE if k == b else Color(0.55, 0.55, 0.55)
	_llenar_razas()


func elegir_raza(r: String) -> void:
	raza = r
	for k in _botones_raza:
		_botones_raza[k].modulate = Color.WHITE if k == r else Color(0.5, 0.5, 0.5)
	texto_raza.text = "%s · %s" % [Razas.nombre(r), Razas.clase(r)]


func _ocupado(si: bool) -> void:
	for b in _botones:
		b.disabled = si


func entrar_cuenta(crear: bool) -> void:
	_ocupado(true)
	mensaje.text = "Conectando…"
	var err: String = await Red.entrar(usuario.text, clave.text, crear)
	if err == "":
		err = await Red.cargar_personaje()
	_ocupado(false)
	await _despues_de_entrar(err)


## Ya con sesión (usuario y clave, o Gmail): elegir personaje si no tiene, o al mundo.
func _despues_de_entrar(err: String) -> void:
	if err != "":
		mensaje.text = "No se pudo conectar al servidor. Revisa tu internet e inténtalo de nuevo." \
			if err.begins_with("No se pudo conectar") else err
		return
	if Red.personaje.is_empty():
		caja_cuenta.visible = false
		boton_borrar.visible = false
		caja_personaje.visible = true
	else:
		await _al_mundo(mensaje)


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
		err = await Red.cargar_personaje()
		if err == "":
			mensaje.text = "¡Listo! Tu cuenta ya está unida a Gmail."
	_ocupado(false)
	await _despues_de_entrar(err)


## Abre Google en el navegador y espera (el botón de Gmail sirve para cancelar). "" si no se pudo.
func _token_google() -> String:
	_esperando_google = true
	boton_gmail.text = "Cancelar"
	mensaje.text = "Termina en el navegador y vuelve al juego…"
	var r: Dictionary = await Google.pedir_token(self)
	_esperando_google = false
	boton_gmail.text = "Entrar con Gmail"
	if r.has("error"):
		mensaje.text = str(r["error"])
		return ""
	return str(r["id_token"])


func crear_personaje() -> void:
	_ocupado(true)
	mensaje_personaje.text = "Creando…"
	var err: String = await Red.crear_personaje(bando, raza)
	_ocupado(false)
	if err != "":
		mensaje_personaje.text = err
		return
	await _al_mundo(mensaje_personaje)


func _al_mundo(m: Label) -> void:
	_ocupado(true)
	m.text = "Entrando al mundo…"
	var err: String = await Red.unirse_mundo()
	if err != "":
		_ocupado(false)
		m.text = err
		return
	get_tree().change_scene_to_file(MUNDO)
