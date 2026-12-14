extends Control
## Pantalla de entrada (Fase 2): cuenta con usuario y contraseña en el servidor y, si aún no tiene,
## creación del personaje (bando y raza de su bando). Después entra al mundo (principal3d).
## "Jugar sin conexión" (siempre visible; resaltado si falla la conexión): el mismo personaje pero guardado en
## este equipo (user://personaje_local.json), sin servidor.
## Arte: paneles del HUD (arte/hud) y retratos de las razas (arte/personajes).

const Razas := preload("res://juego3d/jugador/razas.gd")
const Google := preload("res://juego3d/red/google.gd")
const MUNDO := "res://juego3d/escenas/principal3d.tscn"
const CREMA := Color(0.98, 0.92, 0.78)
const OSCURO := Color(0.12, 0.08, 0.1)

const Son := preload("res://juego3d/audio/son.gd")

var usuario: LineEdit
var clave: LineEdit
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
var mensaje_personaje: Label
var _botones: Array[BaseButton] = []
var _botones_raza := {}
var _botones_bando := {}
var _botones_sexo := {}
var _grilla: HBoxContainer
var bando := "gatos"
var raza := ""
var sexo := "macho"                 # "macho" o "hembra": la misma raza con el otro modelo (Razas.carpeta)
var boton_gmail: Button               # "Entrar con Gmail" (mientras espera al navegador dice "Cancelar")
var _esperando_google := false
# Borrar la cuenta (lo pide Google Play; también en la web: servidor/web/borrar-cuenta.html)
var boton_borrar: Button              # "Borrar mi cuenta", abajo a la derecha
var caja_borrar: Control
var borrar_usuario: LineEdit
var borrar_clave: LineEdit
var borrar_confirmar: LineEdit
var mensaje_borrar: Label


func _ready() -> void:
	Son.musica("titulo")
	var fondo := ColorRect.new()
	fondo.color = Color(0.2, 0.43, 0.72)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fondo)
	var titulo := _etiqueta("Feral Wars", 72)
	titulo.set_anchors_preset(Control.PRESET_CENTER_TOP)
	titulo.position = Vector2(-400, 70)
	titulo.size = Vector2(800, 100)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(titulo)
	_armar_cuenta()
	_armar_personaje()
	caja_personaje.visible = false
	_armar_lista()
	caja_lista.visible = false
	_armar_borrar()


# ------------------------------------------------------------------ armado

func _panel(tam: Vector2) -> NinePatchRect:
	var p := NinePatchRect.new()
	p.texture = load("res://arte/hud/panel_grande.png")
	p.patch_margin_left = 24
	p.patch_margin_top = 24
	p.patch_margin_right = 24
	p.patch_margin_bottom = 24
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.position = -tam / 2.0 + Vector2(0, 60)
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


func _estilo_panel_chico(brillo: float = 1.0) -> StyleBoxTexture:
	var e := StyleBoxTexture.new()
	e.texture = load("res://arte/hud/panel_chico.png")
	e.texture_margin_left = 18
	e.texture_margin_top = 18
	e.texture_margin_right = 18
	e.texture_margin_bottom = 18
	e.content_margin_left = 20
	e.content_margin_right = 20
	e.modulate_color = Color(brillo, brillo, brillo)
	return e


func _campo(secreto: bool) -> LineEdit:
	var c := LineEdit.new()
	c.secret = secreto
	c.custom_minimum_size = Vector2(520, 64)
	c.add_theme_stylebox_override("normal", _estilo_panel_chico())
	c.add_theme_stylebox_override("focus", _estilo_panel_chico(1.25))
	c.add_theme_font_size_override("font_size", 30)
	c.add_theme_color_override("font_color", CREMA)
	c.add_theme_color_override("caret_color", CREMA)
	return c


func _boton(t: String) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(250, 64)
	b.add_theme_stylebox_override("normal", _estilo_panel_chico())
	b.add_theme_stylebox_override("hover", _estilo_panel_chico(1.25))
	b.add_theme_stylebox_override("pressed", _estilo_panel_chico(0.8))
	b.add_theme_stylebox_override("disabled", _estilo_panel_chico(0.6))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_font_size_override("font_size", 28)
	b.add_theme_color_override("font_color", CREMA)
	b.add_theme_color_override("font_hover_color", Color.WHITE)
	_botones.append(b)
	return b


func _armar_cuenta() -> void:
	caja_cuenta = _panel(Vector2(680, 660))
	add_child(caja_cuenta)
	var v := VBoxContainer.new()
	v.position = Vector2(80, 40)
	v.size = Vector2(520, 440)
	v.add_theme_constant_override("separation", 10)
	caja_cuenta.add_child(v)
	v.add_child(_etiqueta("Usuario", 28))
	usuario = _campo(false)
	v.add_child(usuario)
	v.add_child(_etiqueta("Contraseña", 28))
	clave = _campo(true)
	v.add_child(clave)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	var entrar := _boton("Entrar")
	var crear := _boton("Crear cuenta")
	entrar.pressed.connect(func() -> void: entrar_cuenta(false))
	crear.pressed.connect(func() -> void: entrar_cuenta(true))
	h.add_child(entrar)
	h.add_child(crear)
	v.add_child(Control.new())
	v.add_child(h)
	# Gmail (juego3d/red/google.gd): entrar, o unirlo a la cuenta de usuario y clave escrita arriba
	boton_gmail = _boton("Entrar con Gmail")
	boton_gmail.pressed.connect(entrar_gmail)
	v.add_child(boton_gmail)
	var unir := _boton("Unir Gmail a mi cuenta")
	unir.add_theme_font_size_override("font_size", 22)
	unir.tooltip_text = "Escribe tu usuario y contraseña arriba y toca aquí: después podrás entrar también con Gmail."
	unir.pressed.connect(unir_gmail)
	v.add_child(unir)
	mensaje = _etiqueta("", 22)
	mensaje.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mensaje.custom_minimum_size = Vector2(520, 70)
	v.add_child(mensaje)
	usuario.text_submitted.connect(func(_t: String) -> void: clave.grab_focus())
	clave.text_submitted.connect(func(_t: String) -> void: entrar_cuenta(false))


## "Borrar mi cuenta": botón chico abajo a la derecha y su panel (usuario y clave o Gmail, y escribir BORRAR).
func _armar_borrar() -> void:
	boton_borrar = _boton("Borrar mi cuenta")
	boton_borrar.custom_minimum_size = Vector2(220, 48)
	boton_borrar.add_theme_font_size_override("font_size", 20)
	boton_borrar.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	boton_borrar.position = Vector2(-250, -78)
	boton_borrar.size = Vector2(220, 48)
	boton_borrar.pressed.connect(abrir_borrar)
	add_child(boton_borrar)
	caja_borrar = _panel(Vector2(680, 780))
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
	v.add_child(aviso)
	v.add_child(_etiqueta("Usuario", 24))
	borrar_usuario = _campo(false)
	borrar_usuario.custom_minimum_size.y = 56
	v.add_child(borrar_usuario)
	v.add_child(_etiqueta("Contraseña", 24))
	borrar_clave = _campo(true)
	borrar_clave.custom_minimum_size.y = 56
	v.add_child(borrar_clave)
	v.add_child(_etiqueta("Escribe BORRAR para confirmar", 24))
	borrar_confirmar = _campo(false)
	borrar_confirmar.custom_minimum_size.y = 56
	v.add_child(borrar_confirmar)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	var con_clave := _boton("Borrar")
	con_clave.tooltip_text = "Borra la cuenta del usuario y contraseña de arriba."
	con_clave.pressed.connect(func() -> void: borrar_cuenta(false))
	var con_gmail := _boton("Borrar con Gmail")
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
	caja_personaje = _panel(Vector2(1500, 800))
	add_child(caja_personaje)
	var v := VBoxContainer.new()
	v.position = Vector2(60, 36)
	v.size = Vector2(1380, 730)
	v.add_theme_constant_override("separation", 14)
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
	# sexo: en la misma fila que el bando (la pantalla es la misma en PC y celular); cambia los retratos de las razas
	var hs := HBoxContainer.new()
	hs.add_theme_constant_override("separation", 12)
	hs.add_child(_etiqueta("Sexo", 30))
	for sx in Razas.SEXOS:
		var bs := _boton(Razas.SEXO_NOMBRE[sx])
		bs.custom_minimum_size = Vector2(190, 72)
		bs.pressed.connect(func() -> void: elegir_sexo(sx))
		hs.add_child(bs)
		_botones_sexo[sx] = bs
	var sep := Control.new()
	sep.custom_minimum_size = Vector2(20, 0)
	hb.add_child(sep)
	hb.add_child(hs)
	v.add_child(hb)
	v.add_child(_etiqueta("Elige tu raza", 34))
	_grilla = HBoxContainer.new()
	_grilla.add_theme_constant_override("separation", 14)
	_grilla.custom_minimum_size = Vector2(1380, 250)
	v.add_child(_grilla)
	texto_raza = _etiqueta("", 30)
	v.add_child(texto_raza)
	var hc := HBoxContainer.new()
	hc.add_theme_constant_override("separation", 20)
	var crear := _boton("Crear personaje")
	crear.custom_minimum_size = Vector2(340, 64)
	crear.pressed.connect(crear_personaje)
	hc.add_child(crear)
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
	var salir := _boton("Salir")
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
	var si := _boton("Borrar para siempre")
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
	var estilo := _estilo_panel_chico(1.0 if not d.is_empty() else 0.7)
	estilo.content_margin_top = 16
	estilo.content_margin_bottom = 16
	caja.add_theme_stylebox_override("panel", estilo)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	caja.add_child(v)
	if d.is_empty():
		var mas := _etiqueta("+", 120)
		mas.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		mas.modulate = Color(1, 1, 1, 0.6)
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
	var foto := TextureRect.new()
	foto.texture = Razas.retrato(r, str(d.get("sexo", "macho")))
	foto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	foto.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	foto.custom_minimum_size = Vector2(380, 220)
	v.add_child(foto)
	var n := _etiqueta(str(d.get("nombre", "")), 36)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.label_settings.font_color = Color(1.0, 0.86, 0.45) if int(_lista.get("activa", 0)) == i else CREMA
	v.add_child(n)
	var bando_txt := "Gato" if str(d.get("bando", "")) == "gatos" else "Perro"
	var info := _etiqueta("%s · %s · %s" % [bando_txt, Razas.nombre(r), Razas.clase(r)], 22)
	info.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(info)
	var nv := _etiqueta("Nivel %d · %s" % [int(d.get("nivel", 1)), Razas.SEXO_NOMBRE[Razas.sexo_valido(d.get("sexo", "macho"))]], 26)
	nv.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(nv)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 14)
	var jugar := _boton("Jugar")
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


## Vuelve a la pantalla de entrar (otra cuenta).
func salir_de_cuenta() -> void:
	Red.salir_mundo()
	Red.token = ""
	Red.personaje = {}
	caja_lista.visible = false
	caja_cuenta.visible = true
	boton_borrar.visible = true
	mensaje.text = ""


func _llenar_razas() -> void:
	for n in _grilla.get_children():
		n.queue_free()
	_botones_raza.clear()
	for r in Razas.BANDOS[bando]:
		var caja := VBoxContainer.new()
		var bt := TextureButton.new()
		bt.texture_normal = Razas.retrato(r, sexo)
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
	elegir_raza(raza if raza in Razas.BANDOS[bando] else Razas.BANDOS[bando][0])


# ------------------------------------------------------------------ acciones

## Macho o hembra: la raza elegida se queda; cambian los retratos al otro sexo de cada raza.
func elegir_sexo(s: String) -> void:
	sexo = Razas.sexo_valido(s)
	_marcar_sexo()
	_llenar_razas()


func _marcar_sexo() -> void:
	for k in _botones_sexo:
		_botones_sexo[k].modulate = Color.WHITE if k == sexo else Color(0.55, 0.55, 0.55)


func elegir_bando(b: String) -> void:
	bando = b
	for k in _botones_bando:
		_botones_bando[k].modulate = Color.WHITE if k == b else Color(0.55, 0.55, 0.55)
	_llenar_razas()


func elegir_raza(r: String) -> void:
	raza = r
	for k in _botones_raza:
		_botones_raza[k].modulate = Color.WHITE if k == r else Color(0.5, 0.5, 0.5)
	texto_raza.text = "%s · %s · %s" % [Razas.nombre(r), Razas.SEXO_NOMBRE[sexo], Razas.clase(r)]


func _ocupado(si: bool) -> void:
	_botones = _botones.filter(func(b) -> bool: return is_instance_valid(b) and not b.is_queued_for_deletion())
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
	var err: String = await Red.crear_personaje(bando, raza, campo_nombre.text.strip_edges(), sexo)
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
