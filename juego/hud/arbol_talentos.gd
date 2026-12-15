extends Control
## Árbol de talentos de una rama, con la vista del Ragnarok Origin: iconos redondos con su "rango / máximo" arriba,
## un "+" azul para aprender, el nombre en una pastilla abajo y líneas que unen la flecha del árbol.
## Las reglas (filas que piden puntos en la rama, flechas, rangos) son las de Progresion (juego3d/progresion).
## Lo arma panel_progreso.gd (pestaña Habilidades); avisa con `elegida(id)` al tocar uno y con `aprender(id)` al "+".

signal elegida(id: String)
signal aprender(id: String)

const AZUL := Color("6f97e6")
const AZUL_OSC := Color("4f74c8")
const AZUL_CLARO := Color("b9cdf3")
const PASTILLA := Color("7fa3e8")
const INSIGNIA := Color(0.36, 0.42, 0.56, 0.92)
const GRIS_LINEA := Color(0.72, 0.76, 0.85, 0.9)
const COLUMNAS := 3
const FILAS := 5
const ICONO := 80.0

var progreso: Progresion
var rama := 0
var seleccion := ""
var icono_de: Callable                   # (nombre, tipo) -> Texture2D: panel_progreso.icono
var _centros := {}                       # id -> centro del icono


func armar() -> void:
	for c in get_children():
		c.queue_free()
	_centros.clear()
	var ramas: Array = progreso.arbol().get("ramas", [])
	if rama >= ramas.size():
		return
	var lista: Array = ramas[rama]["habilidades"]
	var paso_x := size.x / COLUMNAS
	var paso_y := (size.y - 20.0) / FILAS
	for h in lista:
		_centros[str(h["id"])] = Vector2(paso_x * (int(h.get("col", 1)) + 0.5), 20.0 + paso_y * (int(h.get("fila", 0)) + 0.5) - 4.0)
	# candado de cada fila cerrada: "5 puntos" a la izquierda
	for f in range(1, FILAS):
		var pide := Progresion.PUNTOS_FILA * f
		if progreso.puntos_en_rama(rama, f) >= pide:
			continue
		var l := _pastilla("🔒 %d" % pide, Color(0.55, 0.58, 0.66, 0.85), 17)
		l.position = Vector2(10, 20.0 + paso_y * (f + 0.5) - 18.0)
		l.tooltip_text = "Esta fila se abre con %d puntos gastados en %s." % [pide, str(ramas[rama]["nombre"])]
		l.mouse_filter = MOUSE_FILTER_PASS
		add_child(l)
	for h in lista:
		_nodo(h)
	queue_redraw()


func _draw() -> void:
	# fondo claro con esquinas redondas (como el panel del Ragnarok Origin)
	var e := StyleBoxFlat.new()
	e.bg_color = Color(0.95, 0.97, 1.0, 0.92)
	e.set_corner_radius_all(22)
	e.border_color = Color(0.78, 0.84, 0.95)
	e.set_border_width_all(2)
	draw_style_box(e, Rect2(Vector2.ZERO, size))
	var ramas: Array = progreso.arbol().get("ramas", []) if progreso else []
	if rama >= ramas.size():
		return
	# líneas de las flechas: de la que se pide a la que la pide
	for h in ramas[rama]["habilidades"]:
		var req := str(h.get("requiere", ""))
		if req == "" or not _centros.has(req):
			continue
		var a: Vector2 = _centros[req]
		var b: Vector2 = _centros[str(h["id"])]
		var activa := progreso.desbloqueada(req)
		var col := AZUL if activa else GRIS_LINEA
		var d := (b - a).normalized()
		var desde := a + d * (ICONO * 0.52)
		var hasta := b - d * (ICONO * 0.52 + (26.0 if absf(d.y) > 0.5 else 0.0))
		draw_line(desde, hasta, col, 6.0, true)
	# aro blanco detrás de cada icono
	for id in _centros:
		var c: Vector2 = _centros[id]
		var sel := str(id) == seleccion
		draw_circle(c, ICONO * 0.5 + 6.0, AZUL_OSC if sel else Color(1, 1, 1, 0.95))
		draw_circle(c, ICONO * 0.5 + 2.0, Color(0.86, 0.9, 0.98))


func _nodo(h: Dictionary) -> void:
	var id := str(h["id"])
	var c: Vector2 = _centros[id]
	var tipo := str(h["tipo"])
	var rango := progreso.rango(id)
	var maximo := progreso.rango_max(id)
	var motivo := progreso.motivo_no_desbloquear(id)
	var sin_puntos := motivo.begins_with("No tienes puntos")
	var abierta := motivo == "" or sin_puntos or rango >= maximo        # la fila y la flecha ya están
	# icono (el botón entero: tocar = ver la ficha)
	var b := TextureButton.new()
	b.texture_normal = icono_de.call(str(h.get("icono", "")), "pasiva" if tipo == "pasiva" else "habilidad")
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.size = Vector2(ICONO, ICONO)
	b.position = c - b.size / 2.0
	b.focus_mode = Control.FOCUS_NONE
	b.name = "Talento_" + id
	b.tooltip_text = str(h["nombre"])
	if rango == 0:
		b.modulate = Color(1, 1, 1, 0.9) if abierta else Color(0.5, 0.5, 0.55, 0.85)
	b.pressed.connect(func() -> void: elegida.emit(id))
	add_child(b)
	if tipo == "mejora":                       # las mejoras llevan una flechita arriba: se distinguen de las activas
		var fl := _pastilla("▲", Color("5fb86a"), 14)
		fl.position = c + Vector2(-ICONO * 0.5 - 10, ICONO * 0.12)
		add_child(fl)
	elif h.get("definitiva", false):
		var co := _pastilla("★", Color("e0a63a"), 14)
		co.position = c + Vector2(-ICONO * 0.5 - 10, ICONO * 0.12)
		add_child(co)
	# rango arriba
	var ins := _pastilla("%d/%d" % [rango, maximo], INSIGNIA, 17)
	ins.custom_minimum_size = Vector2(60, 0)
	add_child(ins)
	ins.reset_size()
	ins.position = c + Vector2(-ins.size.x / 2.0, -ICONO * 0.5 - ins.size.y + 6)
	# "+" para aprender
	if motivo == "":
		var mas := Button.new()
		mas.text = "+"
		mas.focus_mode = Control.FOCUS_NONE
		mas.name = "Aprender_" + id
		mas.tooltip_text = "Aprender" if rango == 0 else "Subir a rango %d" % (rango + 1)
		var e := StyleBoxFlat.new()
		e.bg_color = AZUL
		e.set_corner_radius_all(8)
		e.border_color = Color.WHITE
		e.set_border_width_all(3)
		var eh := e.duplicate() as StyleBoxFlat
		eh.bg_color = AZUL.lightened(0.15)
		mas.add_theme_stylebox_override("normal", e)
		mas.add_theme_stylebox_override("hover", eh)
		mas.add_theme_stylebox_override("pressed", eh)
		mas.add_theme_font_size_override("font_size", 26)
		mas.add_theme_color_override("font_color", Color.WHITE)
		mas.add_theme_color_override("font_hover_color", Color.WHITE)
		mas.size = Vector2(38, 38)
		mas.position = c + Vector2(ICONO * 0.5 - 2, -ICONO * 0.5 + 4)
		mas.pressed.connect(func() -> void: aprender.emit(id))
		add_child(mas)
	# nombre abajo
	var n := _pastilla(str(h["nombre"]), PASTILLA if (rango > 0 or abierta) else Color(0.66, 0.7, 0.8), 17)
	n.name = "Nombre_" + id
	n.custom_minimum_size = Vector2(0, 0)
	add_child(n)
	n.reset_size()
	n.position = c + Vector2(-n.size.x / 2.0, ICONO * 0.5 - 2)


func _pastilla(t: String, fondo: Color, tam: int) -> PanelContainer:
	var p := PanelContainer.new()
	var e := StyleBoxFlat.new()
	e.bg_color = fondo
	e.set_corner_radius_all(12)
	e.content_margin_left = 12
	e.content_margin_right = 12
	e.content_margin_top = 2
	e.content_margin_bottom = 3
	p.add_theme_stylebox_override("panel", e)
	p.mouse_filter = MOUSE_FILTER_IGNORE
	var l := Label.new()
	l.text = t
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", Color.WHITE)
	l.add_theme_color_override("font_outline_color", Color(0.2, 0.3, 0.5, 0.6))
	l.add_theme_constant_override("outline_size", 3)
	p.add_child(l)
	return p
