extends CanvasLayer
## Las 3 clases de tu raza, para probar una con el arma prestada del maestro o para jurar la definitiva ante el capitán (la quest «El arma que te
## elige»; juego/datos/clases.json). Cada una se ve con tu personaje puesto, girando. Para jurar pide confirmar dos veces: es para siempre.
## Uso: var id: String = await selector.elegir("probar" | "jurar", {raza, sexo, cara, probadas, actual, motivo}). Devuelve el id de la clase,
## "devolver" (entrega el arma prestada y vuelve a lo suyo) o "" si cerró.
signal elegida(id: String)

const Clases := preload("res://juego3d/progresion/clases.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Visor := preload("res://juego3d/astra/visor.gd")
const F_TITULO := "res://juego/fuentes/Cardo-Bold.ttf"
const F_TEXTO := "res://juego/fuentes/CrimsonText-SemiBold.ttf"
const PAPEL := "res://juego3d/historia/laminas/papel.jpg"
const TINTA := Color("3b220d")
const ROJO := Color("6e1710")
const ORO := Color("e0b25a")
const CARTA := Vector2(420, 640)
const CARTA_ANCHA := Vector2(510, 510)       # en el celular: el personaje a un lado y las letras y los botones más grandes
const PODER := {"fuerza": "Fuerza", "destreza": "Destreza", "inteligencia": "Inteligencia"}

var celular := false
var _ancha := false                          # pantalla larga, de celular
var _raiz: Control
var _hoja: Control
var _confirma: Control = null
var _d := {}
var _modo := ""


func abierto() -> bool:
	return is_instance_valid(_raiz)


func elegir(modo: String, d: Dictionary) -> String:
	_modo = modo
	_d = d
	layer = 21
	_armar()
	var id: String = await elegida
	_cerrar()
	return id


func _cerrar() -> void:
	if is_instance_valid(_raiz):
		var r := _raiz
		_raiz = null
		var t := create_tween()
		t.tween_property(r, "modulate:a", 0.0, 0.2)
		t.tween_callback(r.queue_free)


func _texto(t: String, tam: int, color := TINTA, titulo := false, centro := true) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", load(F_TITULO if titulo else F_TEXTO))
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centro else HORIZONTAL_ALIGNMENT_LEFT
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _boton(t: String, ancho: float, fuerte := true, tam := 27) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(ancho, 66)
	b.add_theme_font_override("font", load(F_TITULO))
	b.add_theme_font_size_override("font_size", tam)
	for estado in ["normal", "hover", "pressed", "disabled"]:
		var s := StyleBoxFlat.new()
		s.bg_color = (ROJO if fuerte else Color("7a5a34")) if estado != "disabled" else Color("9b8a70")
		if estado == "hover":
			s.bg_color = s.bg_color.lightened(0.12)
		elif estado == "pressed":
			s.bg_color = s.bg_color.darkened(0.15)
		s.border_color = ORO if estado != "disabled" else Color("b6a88c")
		s.set_border_width_all(3)
		s.set_corner_radius_all(9)
		s.content_margin_left = 18
		s.content_margin_right = 18
		b.add_theme_stylebox_override(estado, s)
	for c in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(c, Color("ffe6b0"))
	b.add_theme_color_override("font_disabled_color", Color("f1e6cf"))
	return b


func _papel(padre: Control, tam: Vector2, borde := Color("9c7230"), grueso := 4) -> Control:
	var c := Control.new()
	c.custom_minimum_size = tam
	c.size = tam
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	padre.add_child(c)
	var p := Panel.new()
	var st := StyleBoxTexture.new()
	st.texture = load(PAPEL)
	st.modulate_color = Color(1.0, 0.97, 0.9)
	p.add_theme_stylebox_override("panel", st)
	p.set_anchors_preset(Control.PRESET_FULL_RECT)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(p)
	var b := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.draw_center = false
	sb.border_color = borde
	sb.set_border_width_all(grueso)
	sb.set_corner_radius_all(6)
	sb.shadow_color = Color(0, 0, 0, 0.5)
	sb.shadow_size = 14
	b.add_theme_stylebox_override("panel", sb)
	b.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(b)
	return c


func _poner(padre: Control, n: Control, pos: Vector2, tam: Vector2) -> void:
	if n is Label:
		n.custom_minimum_size.x = tam.x                # antes de entrar: si no, parte cada palabra en una línea y queda altísimo
	padre.add_child(n)
	n.position = pos
	n.size = tam


func _armar() -> void:
	_raiz = Control.new()
	_raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_raiz)
	var fondo := ColorRect.new()
	fondo.color = Color(0.03, 0.015, 0.01, 0.82)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_raiz.add_child(fondo)
	# todo se dibuja sobre una hoja de este tamaño y se achica si no cabe
	var v := get_viewport().get_visible_rect().size
	_ancha = v.x > v.y * (1.6 if celular else 1.95)
	_hoja = Control.new()
	_hoja.size = Vector2(1590, 728) if _ancha else Vector2(1480, 960)
	var an := _hoja.size.x
	var carta := CARTA_ANCHA if _ancha else CARTA
	var entre := 20.0 if _ancha else 40.0
	_raiz.add_child(_hoja)
	_acomodar()
	get_viewport().size_changed.connect(_acomodar)
	_raiz.tree_exiting.connect(func() -> void:
		if get_viewport() != null and get_viewport().size_changed.is_connected(_acomodar):
			get_viewport().size_changed.disconnect(_acomodar))
	var jurar := _modo == "jurar"
	_poner(_hoja, _texto("El juramento" if jurar else "Tres armas prestadas", 54, Color("ffe2a0"), true), Vector2(0, 0 if _ancha else 8), Vector2(an, 70))
	_poner(_hoja, _texto("Elige con qué arma vas a defender a los tuyos. Se elige una sola vez, para siempre." if jurar
			else "Toma una y pruébala: viene con sus habilidades y su ropa. Lo tuyo te espera, y puedes cambiarla cuando quieras.",
			30 if _ancha else 28, Color("f3e6cc")), Vector2(40, 64 if _ancha else 80), Vector2(an - 80, 40))
	var lista := Clases.de_raza(str(_d["raza"]))
	for i in lista.size():
		_carta(str(lista[i]), Vector2((an - 3 * carta.x - 2 * entre) * 0.5 + i * (carta.x + entre), 116 if _ancha else 146))
	var abajo := HBoxContainer.new()
	abajo.alignment = BoxContainer.ALIGNMENT_CENTER
	abajo.add_theme_constant_override("separation", 26)
	_poner(_hoja, abajo, Vector2(0, 642 if _ancha else 876), Vector2(an, 76 if _ancha else 70))
	if not jurar and str(_d.get("actual", "")) != "":
		var dev := _boton("Devolver el arma prestada", 400, false)
		dev.name = "Devolver"
		dev.pressed.connect(func() -> void: elegida.emit("devolver"))
		abajo.add_child(dev)
	var cerrar := _boton("Todavía no" if jurar else "Cerrar", 260, false)
	cerrar.name = "Cerrar"
	cerrar.pressed.connect(func() -> void: elegida.emit(""))
	abajo.add_child(cerrar)
	_raiz.modulate.a = 0.0
	create_tween().tween_property(_raiz, "modulate:a", 1.0, 0.3)


func _acomodar() -> void:
	if not is_instance_valid(_hoja):
		return
	var v := get_viewport().get_visible_rect().size
	var e := minf(1.5 if _ancha else 1.12, minf(v.x / (_hoja.size.x + 20.0), v.y / (_hoja.size.y + 20.0)))
	_hoja.scale = Vector2.ONE * e
	_hoja.position = (v - _hoja.size * e) * 0.5


func _carta(id: String, pos: Vector2) -> void:
	var c: Dictionary = Clases.de(id)
	var suya := str(_d.get("actual", "")) == id
	var probada: bool = id in _d.get("probadas", [])
	var caja := _papel(_hoja, CARTA_ANCHA if _ancha else CARTA, ORO if suya else Color("9c7230"), 7 if suya else 4)
	caja.name = "Carta_" + id
	caja.position = pos
	var visor := Visor.new()
	caja.add_child(visor)
	visor.preparar(str(_d["raza"]), str(_d.get("sexo", "macho")), Vector2(210, 370) if _ancha else Vector2(CARTA.x - 40, 300), true, _d.get("cara", {}), id)
	visor.position = Vector2(8, 16) if _ancha else Vector2(20, 14)
	var poder := str(Progresion.datos_raza(str(c["casa"])).get("stat_poder", "fuerza"))
	var t := _texto(str(c["texto"]), 28 if _ancha else 25)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if _ancha:
		var n := str(c["nombre"])
		_poner(caja, _texto(n, 34 if n.length() > 11 else 42, ROJO, true), Vector2(214, 16), Vector2(282, 54))
		_poner(caja, _texto("%s\nSu stat es %s" % [str(c["arma"]), str(PODER.get(poder, poder))], 25, Color("6b4a1e")), Vector2(214, 72), Vector2(282, 96))
		_poner(caja, t, Vector2(214, 168), Vector2(282, 214))
	else:
		_poner(caja, _texto(str(c["nombre"]), 40, ROJO, true), Vector2(16, 312), Vector2(CARTA.x - 32, 50))
		_poner(caja, _texto("%s · su stat es %s" % [str(c["arma"]), str(PODER.get(poder, poder))], 23, Color("6b4a1e")), Vector2(16, 362), Vector2(CARTA.x - 32, 32))
		_poner(caja, t, Vector2(26, 398), Vector2(CARTA.x - 52, 112))
	var estado := ""
	if _modo == "probar":
		estado = "La estás probando" if suya else ("✓ Ya la probaste" if probada else "")
	elif id == Clases.de_siempre(str(_d["raza"])):
		estado = "La de los tuyos desde siempre"
	var an := caja.size.x
	_poner(caja, _texto(estado, 25 if _ancha else 22, Color("3f6b2a")), Vector2(16, 384 if _ancha else 516), Vector2(an - 32, 30))
	var b := _boton("Elegir" if _modo == "jurar" else ("Seguir con esta" if suya else "Probar"), an - 80)
	b.name = "Elegir_" + id
	_poner(caja, b, Vector2(40, 420 if _ancha else 552), Vector2(an - 80, 74 if _ancha else 66))
	b.pressed.connect(func() -> void:
		if has_node("/root/Sonido"):
			get_node("/root/Sonido").efecto("ui_confirmar", null, -4.0)
		if _modo == "jurar":
			_confirmar(id, 1)
		else:
			elegida.emit(id))


## Dos preguntas antes de jurar, y las dos dicen que no hay vuelta atrás.
func _confirmar(id: String, vez: int) -> void:
	if is_instance_valid(_confirma):
		_confirma.queue_free()
	var nombre := Clases.nombre(id)
	_confirma = Control.new()
	_confirma.name = "Confirmar%d" % vez
	_confirma.size = _hoja.size
	_hoja.add_child(_confirma)
	var tapa := ColorRect.new()
	tapa.color = Color(0, 0, 0, 0.62)
	tapa.position = Vector2(-2000, -2000)
	tapa.size = Vector2(6000, 6000)
	_confirma.add_child(tapa)
	var caja := _papel(_confirma, Vector2(900, 470), ORO, 6)
	caja.position = (_hoja.size - Vector2(900, 470)) * 0.5 - Vector2(0, 0 if _ancha else 15)
	var no: String = str((_d["motivo"] as Callable).call(id)) if _d.get("motivo") is Callable else ""
	_poner(caja, _texto("¿%s para siempre?" % nombre if vez == 1 else "Última pregunta", 46, ROJO, true), Vector2(30, 28), Vector2(840, 60))
	var texto := ""
	if no != "":
		texto = no
	elif vez == 1:
		texto = "La clase se elige una sola vez. Después no se puede cambiar, ni con oro."
	else:
		texto = "Desde hoy tu %s será %s para siempre.\n\nRecuperas todos tus puntos para repartirlos de nuevo y recibes un arma de tu clase. El equipo que ya no te sirva va a tu inventario." % [Razas.nombre(str(_d["raza"])), nombre]
	var l := _texto(texto, 31)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_poner(caja, l, Vector2(56, 96), Vector2(788, 256))
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 24)
	_poner(caja, fila, Vector2(20, 374), Vector2(860, 70))
	var volver := _boton("Volver a mirar" if no == "" else "Entendido", 300, false)
	volver.name = "Volver"
	volver.pressed.connect(func() -> void: _confirma.queue_free())
	fila.add_child(volver)
	if no == "":
		var si := _boton("Sí, quiero ser %s" % nombre if vez == 1 else "Lo juro, para siempre", 420)
		si.name = "Si"
		# en la segunda, el botón espera un momento: nadie jura por apretar dos veces seguidas
		if vez == 2:
			si.disabled = true
			si.create_tween().tween_callback(func() -> void: si.disabled = false).set_delay(1.2)
		si.pressed.connect(func() -> void:
			if vez == 1:
				_confirmar(id, 2)
			else:
				elegida.emit(id))
		fila.add_child(si)


func _input(ev: InputEvent) -> void:
	if not abierto() or not ev is InputEventKey or not ev.pressed or ev.echo:
		return
	if ev.physical_keycode == KEY_ESCAPE:
		if is_instance_valid(_confirma) and not _confirma.is_queued_for_deletion():
			_confirma.queue_free()
		else:
			elegida.emit("")
	get_viewport().set_input_as_handled()           # con esto abierto, las teclas no mueven al personaje
