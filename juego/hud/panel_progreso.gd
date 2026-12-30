extends Control

const Elementos := preload("res://juego3d/combate/elementos.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Son := preload("res://juego3d/audio/son.gd")
const LanzadorH := preload("res://juego3d/habilidades/lanzador.gd")
const TemaUI := preload("res://juego/hud/tema_ui.gd")

## Panel de progreso (se abre desde el botón del retrato en el HUD). Dos pestañas:
##   STATS:       nivel, barra de experiencia, puntos libres y las 6 stats con su botón +.
##   HABILIDADES: retrato y pasiva de raza arriba, las 3 ramas de la raza como árbol (4 nodos cada una)
##                y, abajo, la ficha de la habilidad tocada: textos, Desbloquear / Mejorar y slots para equiparla.
##   EQUIPO:      el personaje en 3D con lo puesto y sus 14 ranuras alrededor (marco según rareza), el inventario
##                en grilla y la ficha del objeto tocado: rareza, nivel, bonos, comparación y Equipar / Quitar / Tirar.
##   MERCADO:     entre jugadores, con oro: a la izquierda lo publicado (filtros, páginas, Comprar / Retirar);
##                a la derecha tus cosas para vender (cantidad, precio, Publicar) y cuántas publicaciones tienes.
##   BATALLA:     Battleground: los 4 modos con su cola (gatos contra perros, mínimo 3 por equipo) y la tienda
##                (monedas de batalla): equipo de batalla (fuerte contra jugadores) y consumibles.
##   FORJA:       los 8 tramos arriba; las piezas de la raza en el tramo (una normal por slot); la receta de la
##                tocada (tienes / pide) con Forjar; abajo la bolsa: materiales del tramo y usables con Usar.
##                Tocar un material (en la receta o en la bolsa) abre "Dónde conseguirlo": qué monstruos lo sueltan,
##                con qué probabilidad por derrota y en qué zonas viven; "Marcar" pone el marcador del mapa en el
##                punto de aparición más cercano de ese monstruo.
## Solo muestra y llama a la API de Progresion (juego3d/progresion/progresion.gd); las reglas están allá.
## Arte de arte/hud: panel_grande, panel_chico, iconos habilidad_* / pasiva_*, slots, marcos y barras.
## Todo está medido en la pantalla de diseño (1920x1080) con blancos grandes para el dedo.

signal cerrado

const TAM := Vector2(1900, 1000)
const ALTO_NODO := 94.0
const PASO_NODO := 100.0
static var CREMA := Color(0.98, 0.92, 0.78)
static var OSCURO := Color(0.12, 0.08, 0.1)
static var DORADO := Color(1.0, 0.82, 0.38)
static var GRIS := Color(0.68, 0.66, 0.7)
static var ROJO := Color(1.0, 0.42, 0.38)
static var VERDE := Color(0.56, 0.9, 0.5)

const TEX_PANEL_GRANDE := preload("res://arte/hud/panel_grande.png")
const TEX_PANEL_CHICO := preload("res://arte/hud/panel_chico.png")
const TEX_MAS := preload("res://arte/hud/slot_habilidad_vacio.png")
const TEX_CANDADO := preload("res://arte/hud/slot_habilidad_bloqueado.png")
const ArbolTalentos := preload("res://juego/hud/arbol_talentos.gd")
const TEX_SLOT_VACIO := preload("res://arte/hud/slot_habilidad_vacio.png")
const TEX_PASIVA_VACIA := preload("res://arte/hud/slot_pasiva_vacio.png")
const TEX_MARCO := preload("res://arte/hud/marco_objeto_comun.png")
const TEX_BARRA_VACIA := preload("res://arte/hud/barra_vacia.png")
const TEX_BARRA_EXP := preload("res://arte/hud/barra_experiencia_llena.png")

var progreso: Progresion = null
var retrato: Texture2D = null
var raza_clase := ""
var raza_juego := ""               # "gato_maine_coon" (para el modelo 3D con el equipo)
var sexo_juego := "macho"          # "macho" o "hembra" (el mismo modelo, versión hembra)
var cara_juego := {}               # ojos y boca elegidos al crear el personaje (Razas.cara_de)
var _sel_objeto := {}              # {id, de: "inventario"|"equipo", slot}

var _pestana := 0                   # 0 stats, 1 habilidades, 2 equipo, 3 opciones, 4 forja, 5 batalla, 6 mercado, 7 monturas, 8 mascotas
var _mascotas: Control = null       # la pestaña Mascotas (pestana_mascotas.gd) mientras está a la vista
var _vista_montura := {}
var _sel_montura := ""              # montura mostrada en la pestaña Monturas ("" = la elegida o la primera)
var _creada := ""                   # la última montura creada (para el aviso)
var _tienda := 3                    # tienda del Battleground: 3..4 equipo de batalla (nv 50 y 70), 0 consumibles
var _filtro := ""                   # mercado: "" todo, "equipo", "carta", "usable", "material"
var _pagina := 0                    # mercado: página de lo publicado
var _pagina_mia := 0                # mercado: página de mis cosas
var _vender := {}                   # mercado: lo elegido para vender {de, cosa, max}
var _cantidad := 1
var _precio := ""
var _precio_edit: LineEdit = null
var _t_mercado := 0.0
var _tramo := 0                     # tramo mostrado en la forja (0 = el del nivel del jugador)
var _sel_forja := ""                # pieza elegida en la forja
var _forjado := ""                  # la última pieza forjada (para ofrecer Equipar)
var _ranura := -1                   # ranura de carta tocada en la ficha del objeto (-1 ninguna)
var _donde := ""                    # forja: material del que se muestra "Dónde conseguirlo" ("" = cerrado)
var _donde_pagina := 0
var _libro := false                 # forja: ventana "Libro de monstruos" abierta (los del tramo mostrado)
var _libro_pagina := 0
var _carta_elegida := ""            # carta de la bolsa tocada para ponerla (se ve su efecto antes de Poner)
var _seleccion := ""                # id de la habilidad mostrada en la ficha
var _rama_vista := 0                # pestaña Habilidades: la rama que se ve (0..2)
var _contenido: Control
var _botones_pestana: Array[Button] = []


## Icono de una habilidad ("garras" + tipo) desde arte/hud.
static func icono(nombre: String, tipo: String) -> Texture2D:
	var ruta := "res://arte/hud/%s_%s.png" % ["pasiva" if tipo == "pasiva" else "habilidad", nombre]
	if ResourceLoader.exists(ruta):
		return load(ruta)
	return TEX_PASIVA_VACIA if tipo == "pasiva" else TEX_SLOT_VACIO


## Toma los colores de la piel elegida (TemaUI): pergamino (predeterminada) u oscuro.
static func aplicar_colores() -> void:
	TemaUI.cargar()
	CREMA = TemaUI.texto()
	OSCURO = TemaUI.contorno()
	DORADO = TemaUI.acento()
	GRIS = TemaUI.gris()
	ROJO = TemaUI.rojo()
	VERDE = TemaUI.verde()
	for r in ["normal", "superior", "epico", "legendario"]:
		COLOR_RAREZA[r] = TemaUI.color_rareza(r)


# índices de pestaña: 0 stats, 1 habilidades, 2 equipo, 3 opciones, 4 forja, 5 batalla, 6 mercado, 7 monturas, 8 mascotas
# (en pantalla van en otro orden; los índices se mantienen para quien abre una pestaña por número)
const ORDEN_PESTANAS := [0, 1, 2, 4, 7, 8, 6, 5, 3]
const NOMBRES_PESTANA := ["Stats", "Habilidades", "Equipo", "Opciones", "Forja", "Batalla", "Mercado", "Monturas", "Mascotas"]
const ICONOS_PESTANA := ["stats", "habilidades", "equipo", "opciones", "forja", "batalla", "mercado", "monturas", "mascotas"]
const TECLAS_PESTANA := ["C", "K", "I", "O", "U", "B", "L", "N", "P"]     # atajos en PC (hud.gd TECLAS_MENU)
const X_CONTENIDO := 300.0          # el contenido (1560 x 830) empieza a la derecha de las pestañas
const Y_CONTENIDO := 140.0

var _panel: Control
var _titulo: Label
var _iconos_pestana: Array[TextureRect] = []


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	_construir()
	if progreso != null:
		progreso.cambio.connect(_redibujar)
		progreso.equipo_cambiado.connect(_redibujar)
	Red.bg_cola.connect(func(_d) -> void: if _pestana == 5: _redibujar())
	Red.monedas_bg.connect(func(_n) -> void: if _pestana == 5: _redibujar())
	Red.mercado_lista.connect(func(_l) -> void: if _pestana == 6: _redibujar())
	Red.oro_cambio.connect(func(_o, _g) -> void: if _pestana in [0, 2, 6]: _redibujar())
	_elegir_pestana(_pestana)
	# entrada: el panel crece con un pequeño rebote
	_panel.pivot_offset = TAM / 2.0
	_panel.scale = Vector2(0.92, 0.92)
	_panel.modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(_panel, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_panel, "modulate:a", 1.0, 0.18)


## Arma el marco, las pestañas del costado y el área del contenido con la piel actual.
func _construir() -> void:
	aplicar_colores()
	for c in get_children():
		remove_child(c)
		c.queue_free()
	_botones_pestana.clear()
	_iconos_pestana.clear()
	theme = TemaUI.tema_godot()

	var fondo := ColorRect.new()
	fondo.color = Color(0.02, 0.04, 0.12, 0.62) if TemaUI.oscuro else Color(0.05, 0.03, 0.0, 0.55)
	fondo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	fondo.mouse_filter = MOUSE_FILTER_STOP
	add_child(fondo)

	_panel = Control.new()
	_panel.anchor_left = 0.5
	_panel.anchor_right = 0.5
	_panel.anchor_top = 0.5
	_panel.anchor_bottom = 0.5
	_panel.offset_left = -TAM.x / 2.0
	_panel.offset_right = TAM.x / 2.0
	_panel.offset_top = -TAM.y / 2.0
	_panel.offset_bottom = TAM.y / 2.0
	_panel.name = "Panel"
	add_child(_panel)
	if TemaUI.oscuro:
		_marco_oscuro()
	else:
		_marco_pergamino()

	var en_pc := not OS.has_feature("mobile") and not OS.has_feature("web_android") and not OS.has_feature("web_ios")
	_botones_pestana.resize(NOMBRES_PESTANA.size())
	_iconos_pestana.resize(NOMBRES_PESTANA.size())
	for k in ORDEN_PESTANAS.size():
		var i: int = ORDEN_PESTANAS[k]
		var b := Button.new()
		b.text = "Atributos" if i == 0 else NOMBRES_PESTANA[i]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.focus_mode = Control.FOCUS_NONE
		b.position = Vector2(_x_pestana(false), 118 + k * 93)
		b.size = Vector2(236, 84)
		b.name = "Pestana_" + NOMBRES_PESTANA[i]
		b.add_theme_font_override("font", TemaUI.fuente_titulo() if not TemaUI.oscuro else TemaUI.fuente_boton())
		b.add_theme_font_size_override("font_size", 23 if not TemaUI.oscuro else 19)
		b.pressed.connect(_elegir_pestana.bind(i))
		_panel.add_child(b)
		var ic := TextureRect.new()
		ic.texture = TemaUI.tex("icono_" + ICONOS_PESTANA[i])
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.position = Vector2(14, 24)
		ic.size = Vector2(36, 36)
		ic.mouse_filter = MOUSE_FILTER_IGNORE
		b.add_child(ic)
		if en_pc:
			var tecla := Label.new()
			tecla.text = TECLAS_PESTANA[i]
			tecla.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			tecla.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			tecla.position = Vector2(200, 28)
			tecla.size = Vector2(28, 28)
			tecla.name = "Tecla"
			tecla.mouse_filter = MOUSE_FILTER_IGNORE
			tecla.add_theme_font_override("font", TemaUI.fuente_boton())
			tecla.add_theme_font_size_override("font_size", 17)
			var fondo_t := StyleBoxFlat.new()
			fondo_t.set_corner_radius_all(6)
			fondo_t.bg_color = Color(1, 1, 1, 0.08) if TemaUI.oscuro else Color("2b1608")
			tecla.add_theme_stylebox_override("normal", fondo_t)
			b.add_child(tecla)
		_botones_pestana[i] = b
		_iconos_pestana[i] = ic

	var cerrar := _boton("Cerrar", 28)
	cerrar.position = Vector2(TAM.x - 230, 34)
	cerrar.size = Vector2(180, 74)
	cerrar.pressed.connect(cerrar_panel)
	_panel.add_child(cerrar)

	_contenido = Control.new()
	_contenido.position = Vector2(X_CONTENIDO, Y_CONTENIDO)
	_contenido.size = Vector2(1560, 830)
	_contenido.mouse_filter = MOUSE_FILTER_PASS
	_panel.add_child(_contenido)


func _x_pestana(activa: bool) -> float:
	return (46.0 if activa else 22.0) if not TemaUI.oscuro else 30.0


## Madera con clavos, hoja de pergamino a la derecha de las pestañas y la cinta roja del título.
func _marco_pergamino() -> void:
	var madera := NinePatchRect.new()
	madera.texture = TemaUI.tex("madera")
	for m in ["patch_margin_left", "patch_margin_top", "patch_margin_right", "patch_margin_bottom"]:
		madera.set(m, 44)
	madera.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE
	madera.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE
	madera.size = TAM
	madera.mouse_filter = MOUSE_FILTER_IGNORE
	_panel.add_child(madera)
	var hoja := NinePatchRect.new()
	hoja.texture = TemaUI.tex("pergamino")
	for m in ["patch_margin_left", "patch_margin_top", "patch_margin_right", "patch_margin_bottom"]:
		hoja.set(m, 70)
	hoja.position = Vector2(274, 30)
	hoja.size = TAM - Vector2(274 + 30, 60)
	hoja.mouse_filter = MOUSE_FILTER_IGNORE
	_panel.add_child(hoja)
	var adornos := _Adornos.new()
	adornos.position = hoja.position
	adornos.size = hoja.size
	_panel.add_child(adornos)
	var cinta := NinePatchRect.new()
	cinta.texture = TemaUI.tex("cinta_roja")
	cinta.patch_margin_left = 50
	cinta.patch_margin_right = 50
	cinta.position = Vector2(X_CONTENIDO + 1560 / 2.0 - 250, -14)
	cinta.size = Vector2(500, 92)
	cinta.mouse_filter = MOUSE_FILTER_IGNORE
	_panel.add_child(cinta)
	_titulo = Label.new()
	_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_titulo.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_titulo.position = cinta.position
	_titulo.size = cinta.size
	var ls := LabelSettings.new()
	ls.font = TemaUI.fuente_titulo()
	ls.font_size = 44
	ls.font_color = Color("ffe9b0")
	ls.outline_size = 6
	ls.outline_color = Color("3d0a0c")
	_titulo.label_settings = ls
	_panel.add_child(_titulo)


## Cristal oscuro: barra de pestañas y panel principal con borde de neón, esquinas con rombos.
func _marco_oscuro() -> void:
	var barra := Panel.new()
	var eb := StyleBoxFlat.new()
	eb.bg_color = Color(0.05, 0.08, 0.18, 0.88)
	eb.set_corner_radius_all(28)
	eb.set_border_width_all(2)
	eb.border_color = Color(1, 1, 1, 0.14)
	barra.add_theme_stylebox_override("panel", eb)
	barra.position = Vector2(0, 0)
	barra.size = Vector2(296, TAM.y)
	barra.mouse_filter = MOUSE_FILTER_IGNORE
	_panel.add_child(barra)
	var principal := Panel.new()
	var ep := StyleBoxFlat.new()
	ep.bg_color = Color(0.05, 0.07, 0.17, 0.9)
	ep.set_corner_radius_all(28)
	ep.set_border_width_all(2)
	ep.border_color = Color(0.49, 0.99, 1.0, 0.22)
	ep.shadow_color = Color(0.0, 0.6, 1.0, 0.18)
	ep.shadow_size = 24
	principal.add_theme_stylebox_override("panel", ep)
	principal.position = Vector2(270 + 4, 0) + Vector2(10, 0)
	principal.size = TAM - Vector2(284, 0)
	principal.mouse_filter = MOUSE_FILTER_IGNORE
	_panel.add_child(principal)
	var adornos := _Adornos.new()
	adornos.position = principal.position
	adornos.size = principal.size
	_panel.add_child(adornos)
	_titulo = Label.new()
	_titulo.position = Vector2(X_CONTENIDO + 10, 22)
	_titulo.size = Vector2(900, 90)
	_titulo.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var ls := LabelSettings.new()
	ls.font = TemaUI.fuente_titulo()
	ls.font_size = 60
	ls.font_color = Color("c8fbff")
	ls.outline_size = 3
	ls.outline_color = Color("00e5ff")
	ls.shadow_color = Color(0.0, 0.9, 1.0, 0.45)
	ls.shadow_size = 14
	ls.shadow_offset = Vector2.ZERO
	_titulo.label_settings = ls
	_panel.add_child(_titulo)


## Ornamentos del marco: en pergamino, esquinas de tinta; en oscuro, esquinas de neón con rombos y la línea de luz.
class _Adornos extends Control:
	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _rombo(c: Vector2, r: float, col: Color) -> void:
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r, 0), c + Vector2(0, r), c + Vector2(-r, 0)]), col)

	func _draw() -> void:
		var w := size.x
		var h := size.y
		if TemaUI.oscuro:
			var neon := Color(0.49, 0.99, 1.0, 0.65)
			var l := 70.0
			var m := 18.0
			for esq in [Vector2(m, m), Vector2(w - m, m), Vector2(m, h - m), Vector2(w - m, h - m)]:
				var dx := l if esq.x < w / 2 else -l
				var dy := l if esq.y < h / 2 else -l
				draw_polyline(PackedVector2Array([esq + Vector2(0, dy), esq, esq + Vector2(dx, 0)]), neon, 3.0, true)
				_rombo(esq, 8, Color("7dfcff"))
			for i in 30:                                   # línea de luz arriba, más fuerte al centro
				var x0 := 60.0 + (w - 120.0) * i / 30.0
				var x1 := 60.0 + (w - 120.0) * (i + 1) / 30.0
				var a := 1.0 - absf((i + 0.5) / 30.0 - 0.5) * 2.0
				draw_line(Vector2(x0, 1), Vector2(x1, 1), Color(0.3, 0.9, 1.0, a * 0.9), 2.0)
			var rng := RandomNumberGenerator.new()
			rng.seed = 7
			for i in 18:                                   # estrellas
				draw_circle(Vector2(rng.randf_range(40, w - 40), rng.randf_range(40, h - 40)), rng.randf_range(1.0, 2.2), Color(0.8, 0.97, 1.0, rng.randf_range(0.25, 0.6)))
		else:
			var tinta := Color(0.48, 0.28, 0.14, 0.55)
			var l := 64.0
			var m := 22.0
			for esq in [Vector2(m, m), Vector2(w - m, m), Vector2(m, h - m), Vector2(w - m, h - m)]:
				var dx := l if esq.x < w / 2 else -l
				var dy := l if esq.y < h / 2 else -l
				draw_polyline(PackedVector2Array([esq + Vector2(0, dy), esq, esq + Vector2(dx, 0)]), tinta, 3.0, true)
				_rombo(esq, 6, Color(0.79, 0.59, 0.29, 0.8))


func abrir(pestana: int) -> void:
	_pestana = pestana
	if is_node_ready():
		_elegir_pestana(pestana)


func cerrar_panel() -> void:
	cerrado.emit()
	queue_free()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and (event.keycode == KEY_ESCAPE):
		cerrar_panel()
		get_viewport().set_input_as_handled()


func _elegir_pestana(i: int) -> void:
	_confirmar_reinicio = false
	_confirmar_salida = ""
	var cambio := i != _pestana
	_pestana = i
	if i == 6:
		Red.mercado_ver()
	for j in _botones_pestana.size():
		var b := _botones_pestana[j]
		if b == null:
			continue
		var activa := j == i
		for est in ["normal", "hover", "pressed"]:
			b.add_theme_stylebox_override(est, TemaUI.caja_pestana(activa))
		if TemaUI.oscuro:
			b.add_theme_color_override("font_color", Color.WHITE if activa else Color("9fb3d9"))
			b.add_theme_color_override("font_hover_color", Color.WHITE)
			_iconos_pestana[j].modulate = Color.WHITE if activa else Color("9fb3d9")
		else:
			b.add_theme_color_override("font_color", Color("4a2a0e") if activa else Color("f2dcae"))
			b.add_theme_color_override("font_hover_color", Color("4a2a0e") if activa else Color.WHITE)
			_iconos_pestana[j].modulate = Color("7a1418") if activa else Color("f2dcae")
		var tecla := b.get_node_or_null("Tecla") as Label
		if tecla != null:
			tecla.add_theme_color_override("font_color", (Color("031018") if activa else Color("9fb3d9")) if TemaUI.oscuro else (Color("f9e3b0") if activa else Color("d9b97a")))
			var ft := tecla.get_theme_stylebox("normal").duplicate() as StyleBoxFlat
			if ft != null:
				ft.bg_color = (Color("00e5ff") if activa else Color(1, 1, 1, 0.08)) if TemaUI.oscuro else (Color("7a1418") if activa else Color("2b1608"))
				tecla.add_theme_stylebox_override("normal", ft)
		var x := _x_pestana(activa)
		if is_inside_tree() and not is_equal_approx(b.position.x, x):
			create_tween().tween_property(b, "position:x", x, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		else:
			b.position.x = x
	if _titulo != null:
		var nombre: String = ("Atributos" if i == 0 else str(NOMBRES_PESTANA[i])).to_upper()
		_titulo.text = ("❦  %s  ❦" % nombre) if not TemaUI.oscuro else nombre
	_redibujar()
	if cambio and is_instance_valid(_contenido):      # el contenido nuevo entra deslizándose
		_contenido.modulate.a = 0.0
		_contenido.position.x = X_CONTENIDO + 40
		var tw := create_tween().set_parallel()
		tw.tween_property(_contenido, "position:x", X_CONTENIDO, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(_contenido, "modulate:a", 1.0, 0.18)


func _redibujar() -> void:
	if not is_instance_valid(_contenido):
		return
	if _pestana == 8 and is_instance_valid(_mascotas) and _mascotas.get_parent() == _contenido:
		_mascotas.refresca()                       # la mascota viva no se vuelve a armar por cada cambio
		return
	for c in _contenido.get_children():
		if _pestana == 7 and c is VisorMontura and c.id == _sel_montura:
			continue # conservar la cámara y el ciclo al consultar o consumir materiales
		_contenido.remove_child(c)
		c.queue_free()
	if progreso == null:
		return
	if _pestana == 0:
		_armar_stats()
	elif _pestana == 1:
		_armar_habilidades()
	elif _pestana == 2:
		_armar_equipo()
	elif _pestana == 4:
		_armar_forja()
	elif _pestana == 5:
		_armar_batalla()
	elif _pestana == 6:
		_armar_mercado()
	elif _pestana == 7:
		_armar_monturas()
	elif _pestana == 8:
		_mascotas = preload("res://juego/hud/pestana_mascotas.gd").new()
		_mascotas.panel = self
		_contenido.add_child(_mascotas)
	else:
		_armar_opciones()


# ------------------------------------------------------------------ pestaña MONTURAS

const Montura := preload("res://juego3d/jugador/montura.gd")
const VisorMontura := preload("res://juego/hud/visor_montura.gd")


## Izquierda: las monturas (las mismas para todas las razas). Derecha: la elegida, con sus materiales (los sueltan
## los minijefes y jefes; tocar uno = dónde conseguirlo), Crear y Elegir para montar.
func _medidor(padre: Control, pos: Vector2, ancho: float, actual: int, total: int) -> void:
	var pista := ColorRect.new()
	pista.color = TemaUI.trazo().lerp(TemaUI.contorno(),0.3)
	pista.position = pos
	pista.size = Vector2(ancho,7)
	pista.mouse_filter = MOUSE_FILTER_IGNORE
	padre.add_child(pista)
	var valor := ColorRect.new()
	valor.color = TemaUI.verde() if actual>=total else (Color("efb764") if TemaUI.oscuro else Color("cf8226"))
	valor.size = Vector2(ancho*clampf(float(actual)/maxi(1,total),0,1),7)
	valor.mouse_filter = MOUSE_FILTER_IGNORE
	pista.add_child(valor)


func _armar_monturas() -> void:
	var todas := Montura.todas()
	if todas.is_empty():
		_contenido.add_child(_etiqueta("No hay datos de monturas.", 28, GRIS))
		return
	if not Montura.existe(_sel_montura):
		_sel_montura = progreso.montura if Montura.existe(progreso.montura) else str(todas[0]["id"])
	var titulo := _etiqueta("Colección", 32, CREMA)
	titulo.position = Vector2(6, 3)
	_contenido.add_child(titulo)
	var cantidad := _etiqueta("%d / %d" % [progreso.monturas.size(), todas.size()], 26, DORADO)
	cantidad.position = Vector2(275, 8)
	cantidad.size.x = 129
	cantidad.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_contenido.add_child(cantidad)
	_medidor(_contenido, Vector2(5, 54), 400, progreso.monturas.size(), todas.size())
	for i in todas.size():
		_tarjeta_montura(todas[i], i)
	var visor := _contenido.get_node_or_null("VisorMontura")
	if visor == null:
		var referencia := {}
		if raza_juego == "gato_maine_coon" and Razas.es_vivo(raza_juego, sexo_juego, progreso.clase_id):
			referencia = {"equipo": progreso.rarezas_puestas(), "sexo": sexo_juego, "cara": cara_juego, "clase": progreso.clase_id}
		visor = VisorMontura.new()
		visor.preparar(_sel_montura, _vista_montura, referencia)
		visor.position = Vector2(432, 0)
		_contenido.add_child(visor)
		_rotulo_visor(visor)
	visor.process_mode = PROCESS_MODE_DISABLED if _donde != "" else PROCESS_MODE_INHERIT
	_ficha_montura(Vector2(432, 570), Vector2(1128, 260))
	if _donde != "":
		_ventana_donde()


func _tarjeta_montura(m: Dictionary, i: int) -> void:
	var id := str(m.id)
	var marcada := id == _sel_montura
	var tiene := id in progreso.monturas
	var elegida := id == progreso.montura
	var especial := bool(m.get("especial", false))
	var lista := not tiene and progreso.motivo_no_crear_montura(id).is_empty()
	var b := Button.new()
	b.position = Vector2(0, 78 + i * 152)
	b.size = Vector2(410, 142)
	b.name = "Montura_" + id
	b.focus_mode = FOCUS_NONE
	b.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	b.tooltip_text = m.nombre
	for estado in ["normal", "hover", "pressed"]:
		var estilo := StyleBoxFlat.new()
		estilo.set_corner_radius_all(12)
		estilo.set_border_width_all(3 if marcada else 1)
		estilo.bg_color = Color("102339") if TemaUI.oscuro else Color("f3dfb4")
		estilo.border_color = Color("43556e") if TemaUI.oscuro else Color("b6915f")
		if marcada or estado != "normal":
			estilo.bg_color = estilo.bg_color.lerp(TemaUI.acento2(), 0.13 if marcada else 0.06)
			estilo.border_color = TemaUI.acento2()
		b.add_theme_stylebox_override(estado, estilo)
	b.pressed.connect(func() -> void:
		if _sel_montura == id:
			return
		_sel_montura = id
		_creada = ""
		_redibujar())
	_contenido.add_child(b)
	var icono := TextureRect.new()
	icono.texture = _icono_montura(id)
	icono.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icono.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icono.position = Vector2(2, 3)
	icono.size = Vector2(136, 136)
	var medallon := ShaderMaterial.new()
	medallon.shader = preload("res://juego3d/materiales/medallon_entrada.gdshader")
	icono.material = medallon
	icono.mouse_filter = MOUSE_FILTER_IGNORE
	b.add_child(icono)
	var nombre := str(m.nombre).trim_suffix(" Especial")
	var n := _etiqueta(nombre, 26, TemaUI.acento2() if marcada else CREMA)
	n.position = Vector2(140, 14)
	b.add_child(n)
	var nivel := "Nivel %d" % int(m.nivel)
	var d := _etiqueta(("Especial  ·  " if especial else "") + nivel, 21, GRIS)
	d.position = Vector2(140, 53)
	b.add_child(d)
	var estado := "Por crear"
	if elegida:
		estado = "Elegida para montar"
	elif tiene:
		estado = "En tu colección"
	elif especial:
		estado = "Regalo o premio"
	elif lista:
		estado = "Lista para crear"
	var le := _etiqueta(estado, 20, VERDE if tiene or lista else GRIS)
	le.position = Vector2(140, 94)
	b.add_child(le)


func _rotulo_visor(visor: Control) -> void:
	var id := _sel_montura
	var titulo := Montura.nombre(id).trim_suffix(" Especial")
	var nivel := "Nv. %d" % Montura.nivel(id)
	var extra := "    ·    Especial" if Montura.datos(id).get("especial", false) else ""
	var velocidad := "+%d%% de velocidad" % int(round((Montura.velocidad(id) - 1.0) * 100))
	var tipo := "Voladora" if Montura.vuela(id) else "Terrestre"
	for dato in [[titulo, 36, 20, "ffe6ad"], [nivel + "    ·    " + tipo + extra, 21, 75, "f6f4e6"],
			[velocidad, 22, 109, "ffce70"], ["Arrastra para girar", 19, 164, "d2edf7"]]:
		var l := _etiqueta(dato[0], dato[1], Color(dato[3]))
		l.label_settings.outline_size = 5
		l.label_settings.outline_color = Color("031221bd")
		l.position = Vector2(26, dato[2])
		visor.add_child(l)


func _ficha_montura(pos: Vector2, tam: Vector2) -> void:
	var caja := Panel.new()
	caja.add_theme_stylebox_override("panel", _estilo(1.1))
	caja.position = pos
	caja.size = tam
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	caja.name = "FichaMontura"
	_contenido.add_child(caja)
	var id := _sel_montura
	var m := Montura.datos(id)
	var tiene := id in progreso.monturas
	var especial := bool(m.get("especial", false))
	var titulo := "Materiales de creación"
	var descripcion := str(m.get("texto", ""))
	if tiene:
		titulo = "¡Creada! Ya es tuya." if _creada == id else "Cómo montar"
		var tactil: bool = load("res://juego/hud/hud.gd").tactil()
		descripcion = "Toca la herradura para montar." if tactil else "Pulsa G para montar."
		if Montura.vuela(id):
			descripcion += " Mantén %s para subir y suelta para planear." % ("el botón de salto" if tactil else "Espacio")
		descripcion += " Te bajas al atacar, usar una habilidad, recibir un golpe o entrar al agua. En combate no puedes montar."
	elif especial:
		titulo = "Montura de regalo"
	var tit := _etiqueta(titulo, 29, DORADO)
	tit.position = Vector2(28, 16)
	caja.add_child(tit)
	var tx := _texto_largo(descripcion, 21, CREMA, 770)
	tx.position = Vector2(28, 56)
	caja.add_child(tx)
	if not tiene and not especial:
		var y := 130.0
		for c in m.receta:
			var cosa := Progresion.cosa(str(c))
			var hay := progreso.cuantos(str(c))
			var pide := int(m.receta[c])
			var bm := _boton_material(str(c), str(cosa.get("nombre", c)), 22, CREMA)
			bm.position = Vector2(22, y - 6)
			bm.size = Vector2(380, 54)
			caja.add_child(bm)
			_medidor(caja, Vector2(428, y + 18), 247, hay, pide)
			var lc := _etiqueta("%d / %d" % [hay, pide], 22, VERDE if hay >= pide else ROJO)
			lc.position = Vector2(691, y + 5)
			lc.size = Vector2(100, 32)
			lc.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			caja.add_child(lc)
			y += 60.0
	elif tiene:
		var nv := progreso.motivo_no_montar(id)
		if nv != "":
			var ln := _etiqueta(nv, 22, ROJO)
			ln.position = Vector2(28, 199)
			caja.add_child(ln)
	var motivo := progreso.motivo_no_crear_montura(id)
	var estado := "Elegida para montar" if tiene and progreso.montura == id else "En tu colección"
	if not tiene:
		estado = "Regalo o premio" if especial else (motivo if motivo != "" else "Lista para crear")
	var le := _etiqueta(estado, 22, VERDE if tiene or motivo == "" else GRIS)
	le.position = Vector2(810, 102 if (especial and not tiene) or progreso.montura == id else 55)
	le.size = Vector2(300, 46)
	le.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	le.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	caja.add_child(le)
	if (especial and not tiene) or progreso.montura == id:
		return
	var accion := _boton("Elegir" if tiene else "Crear", 30)
	accion.name = "BotonElegirMontura" if tiene else "BotonCrearMontura"
	accion.position = Vector2(832, 115)
	accion.size = Vector2(256, 82)
	accion.disabled = not tiene and motivo != ""
	accion.pressed.connect(func() -> void:
		if tiene:
			progreso.elegir_montura(id)
			Son.ef("equipar")
		elif progreso.crear_montura(id):
			Son.ef("botin_legendario")
			_creada = id
			_redibujar())
	caja.add_child(accion)


## Retrato del mismo modelo articulado que se usa en el visor. Las variantes comparten imagen.
static func _icono_montura(id: String) -> Texture2D:
	var ruta := "res://arte/hud/monturas/retratos/%s.png" % Montura.modelo(id)
	return load(ruta) as Texture2D if ResourceLoader.exists(ruta) else null


# ------------------------------------------------------------------ pestaña STATS

func _armar_stats() -> void:
	var p := progreso
	var ancho := _contenido.size.x
	var titulo := _etiqueta("Nivel %d" % p.nivel, 48, DORADO)
	titulo.position = Vector2(10, 4)
	_contenido.add_child(titulo)

	var barra := TextureProgressBar.new()
	barra.texture_under = TEX_BARRA_VACIA
	barra.texture_progress = TEX_BARRA_EXP
	barra.nine_patch_stretch = true
	for m in ["stretch_margin_left", "stretch_margin_right"]:
		barra.set(m, 13)
	barra.position = Vector2(250, 22)
	barra.size = Vector2(700, 36)
	barra.max_value = maxi(1, p.exp_para_subir())
	barra.value = barra.max_value if p.en_nivel_max() else p.experiencia
	_contenido.add_child(barra)
	var texto_exp := "Nivel máximo" if p.en_nivel_max() else "%d / %d de experiencia" % [p.experiencia, p.exp_para_subir()]
	var le := _etiqueta(texto_exp, 24,GRIS)
	le.position = Vector2(250, 62)
	_contenido.add_child(le)

	var libres := _etiqueta("Puntos libres: %d" % p.puntos_stat, 34, DORADO if p.puntos_stat > 0 else GRIS)
	libres.position = Vector2(ancho - 330, 16)
	libres.size = Vector2(320, 50)
	libres.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_contenido.add_child(libres)
	_reinicio_stats(Vector2(968, 4))

	var resumen := _etiqueta("Puntos base    ·    Bono de equipo    ·    Efecto actual",20,GRIS)
	resumen.position = Vector2(560,71)
	_contenido.add_child(resumen)
	var v := p.valores()
	var totales := p.stats_totales()
	var y := 112.0
	# las filas se acomodan al alto (6 stats)
	var paso := minf(102.0, floorf((_contenido.size.y - 112.0) / Progresion.STATS.size()))
	for s in Progresion.STATS:
		var fila := Panel.new()
		fila.add_theme_stylebox_override("panel", _estilo(1.0))
		fila.position = Vector2(0, y)
		fila.size = Vector2(ancho, paso - 10.0)
		fila.mouse_filter = MOUSE_FILTER_IGNORE
		_contenido.add_child(fila)
		var linea := ColorRect.new()
		linea.position = Vector2(5,12)
		linea.size = Vector2(5,paso-34)
		linea.color = DORADO if int(p.stats.get(s,0))>0 else GRIS
		linea.mouse_filter = MOUSE_FILTER_IGNORE
		fila.add_child(linea)
		var n := _etiqueta(Progresion.NOMBRE_STAT[s], 31)
		n.position = Vector2(28, 18)
		fila.add_child(n)
		var de_raza := p.stat_raza(s)                   # lo que su raza le suma o le resta (ya viene en los puntos base)
		if de_raza != 0:
			n.position.y = 8
			var lr := _etiqueta("%+d de raza" % de_raza, 19, VERDE if de_raza > 0 else ROJO)
			lr.position = Vector2(30, 52)
			lr.name = "Raza_" + s
			fila.add_child(lr)
		var base := p.stat_inicial(s) + int(p.stats.get(s, 0))
		var bono := int(totales.get(s, 0)) - base
		var pts := _etiqueta(str(base), 38, DORADO)
		pts.position = Vector2(230, 14)
		pts.size = Vector2(60, 50)
		pts.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		fila.add_child(pts)
		if bono != 0:
			var lb := _etiqueta("(%+d)" % bono, 26, VERDE)
			lb.position = Vector2(290, 24)
			lb.name = "Bono_" + s
			fila.add_child(lb)
		# textos largos van en dos líneas y un poco más chicos, sin pasarse a la columna siguiente
		var texto_val := _valor_stat(s, v)
		var val := _etiqueta(_partir(texto_val, 22), 26 if texto_val.length() <= 22 else 22, CREMA)
		val.position = Vector2(375, 0)
		val.size = Vector2(370, fila.size.y)
		val.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		fila.add_child(val)
		var texto_txt: String = "Cada punto: " + p.texto_stat(s)
		var txt := _etiqueta(texto_txt, 20, GRIS)
		txt.autowrap_mode = TextServer.AUTOWRAP_WORD
		txt.position = Vector2(760, 0)
		txt.size = Vector2(ancho - 760 - 215, fila.size.y)
		txt.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		fila.add_child(txt)
		var puede := p.puede_subir(s)
		for cuantos: int in [10, 1]:                    # de a 10, o de a uno
			var mas: BaseButton = _boton_textura(TEX_MAS, Vector2(84, 88)) if cuantos == 1 else _boton("+10", 26)
			mas.position = Vector2(ancho - 110, 2) if cuantos == 1 else Vector2(ancho - 200, 9)
			mas.size = Vector2(84, 88 if cuantos == 1 else 60)
			mas.disabled = puede <= 0
			mas.modulate = Color(1, 1, 1) if puede > 0 else Color(0.45, 0.45, 0.48, 0.85)
			mas.pressed.connect(func() -> void:
				if progreso.subir_stat(s, cuantos):
					Son.ef("ui_punto")
				else:
					Son.ef("ui_error"))
			mas.name = ("Mas_" if cuantos == 1 else "Mas10_") + s
			fila.add_child(mas)
		if int(p.stats.get(s, 0)) >= Progresion.tope_puntos():
			pts.modulate = Color(0.6, 1.0, 0.6)             # llegó a 99: ya no le caben más puntos
		y += paso


var _confirmar_reinicio := false     # Atributos: el primer toque en Reiniciar pide confirmar


## Botón para reiniciar los atributos por oro (todos los puntos puestos vuelven a "Puntos libres").
## Primer toque: pide confirmar mostrando el costo; segundo: lo hace (Red.reiniciar_stats; en línea cobra el servidor).
func _reinicio_stats(pos: Vector2) -> void:
	var puestos := progreso.puntos_puestos()
	var costo := progreso.costo_reinicio()
	var alcanza := Red.oro >= costo
	var se_puede := puestos > 0 and alcanza and not Red.en_batalla
	var texto := "Reiniciar"
	if puestos > 0:
		texto = ("¿Seguro? %d de oro" if _confirmar_reinicio else "Reiniciar · %d de oro") % costo
	var b := _boton(texto, 20)
	b.position = pos
	b.size = Vector2(270, 56)
	b.name = "BotonReiniciar"
	b.disabled = not se_puede
	b.tooltip_text = "Devuelve todos tus puntos de atributo para ponerlos de nuevo. Cuesta oro por cada punto puesto."
	if _confirmar_reinicio and se_puede:
		b.add_theme_color_override("font_color", ROJO)
		b.add_theme_color_override("font_hover_color", ROJO)
	b.pressed.connect(func() -> void:
		if not _confirmar_reinicio:
			_confirmar_reinicio = true
			Son.ef("ui_clic")
			_redibujar()
			return
		_confirmar_reinicio = false
		if Red.reiniciar_stats():
			Son.ef("moneda")
		else:
			Son.ef("ui_error")
		_redibujar())
	_contenido.add_child(b)
	var nota := "Tienes %d de oro" % Red.oro
	if puestos > 0 and not alcanza:
		nota = "Te falta oro (tienes %d)" % Red.oro
	var l := _etiqueta(nota, 19, ROJO if puestos > 0 and not alcanza else GRIS)
	l.position = pos + Vector2(0, 66)
	l.size = Vector2(270, 24)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_contenido.add_child(l)


## Parte en dos líneas un texto más largo que `largo` letras (en el espacio más cerca de la mitad).
static func _partir(t: String, largo: int) -> String:
	if t.length() <= largo or "\n" in t:
		return t
	var mitad := t.length() / 2
	var mejor := -1
	for i in t.length():
		if t[i] == " " and (mejor < 0 or absi(i - mitad) < absi(mejor - mitad)):
			mejor = i
	return t if mejor < 0 else t.substr(0, mejor) + "\n" + t.substr(mejor + 1)


## Los substats que salen de cada stat, con los nombres del Ragnarok: ataque, ASPD, esquive, precisión, defensa (la del equipo en % + la fija del
## stat), defensa mágica, crítico, esquive perfecto...
func _valor_stat(s: String, v: Dictionary) -> String:
	var pct := func(x) -> int: return roundi(float(x) * 100.0)
	var dec := func(x: float, n := 1) -> String: return String.num(x, n).replace(".", ",")
	var da_poder := s == progreso.stat_poder()           # el poder de las habilidades va en la fila del stat de la clase
	var ataque := "ataque %d–%d" % [int(v["ataque_min"]), int(v["ataque_max"])]
	var suyo := ("poder %d" % int(v["poder"]) if da_poder else "") + (" · " if da_poder and progreso.stat_golpe() == s else "") \
			+ (ataque if progreso.stat_golpe() == s else "")
	match s:
		"fuerza":
			if progreso.a_distancia():
				return "tu arma es a distancia:\nsube con " + str(Progresion.NOMBRE_STAT[progreso.stat_golpe()])
			return suyo
		"agilidad":
			return "ASPD %d · %s golpes por s\nesquive %d · movimiento %d%% · salto %s" % [int(v["aspd"]), dec.call(50.0 / (200.0 - float(v["aspd"]))),
					int(v["esquive"]), pct.call(v["velocidad"]), dec.call(float(v["salto"]))]
		"vitalidad":
			return "%d de vida · defensa %d%% + %d\nresiste %d%% de los estados físicos" % [int(v["vida_max"]), pct.call(v["reduccion_golpes"]),
					roundi(v["defensa_fija"]), pct.call(v["resistir_fisicos"])]
		"inteligencia":
			var t := "%d de maná · def. mágica %d%% + %d" % [int(v["mana_max"]), pct.call(v["reduccion_habilidades"]), roundi(v["resistencia_fija"])]
			return (suyo if suyo != "" else "resiste %d%% de los estados mentales" % pct.call(v["resistir_mentales"])) + "\n" + t
		"destreza":
			var casteo := "casteo al instante" if float(v["casteo"]) <= 0.0 else "casteo %d%%" % pct.call(v["casteo"])
			return (suyo if suyo != "" else "golpe mínimo %d" % int(v["ataque_min"])) + "\nprecisión %d · %s" % [int(v["precision"]), casteo]
		"suerte":
			return "crítico %d%% · su daño ×%s\nesquive perfecto %s%% · evita %d%% críticos" % [pct.call(v["prob_critico"]), dec.call(float(v["danio_critico"]), 2),
					dec.call(float(v["esquive_perfecto"]) * 100.0), pct.call(v["evita_critico"])]
	return ""


# ------------------------------------------------------------------ pestaña HABILIDADES

func _armar_habilidades() -> void:
	# Árbol de talentos (mecánica del WoW) con la vista del Ragnarok Origin: a la izquierda la cinta de la clase con
	# los puntos repartidos; arriba las 3 ramas como pestañas; al medio el árbol de la rama (arbol_talentos.gd);
	# a la derecha la ficha del talento elegido, con Aprender y los slots.
	var p := progreso
	var ramas: Array = p.arbol().get("ramas", [])
	if ramas.is_empty():
		return
	_rama_vista = clampi(_rama_vista, 0, ramas.size() - 1)
	if _seleccion == "" or p.habilidad(_seleccion).is_empty() or int(p.habilidad(_seleccion)["rama"]) != _rama_vista:
		_seleccion = _primera_sugerida([ramas[_rama_vista]])
	_cinta_clase(Vector2(0, 0), Vector2(250, _contenido.size.y))
	# pestañas de las ramas
	var x := 280.0
	for i in ramas.size():
		var sel := i == _rama_vista
		var gastados := p.puntos_en_rama(i)
		var t := _boton("%s  ·  %d" % [str(ramas[i]["nombre"]), gastados], 24)
		t.name = "Rama_%d" % i
		t.position = Vector2(x, 0)
		t.size = Vector2(236, 56)
		var e := StyleBoxFlat.new()
		e.bg_color = Color("6f97e6") if sel else Color(0.93, 0.95, 1.0, 0.95)
		e.set_corner_radius_all(14)
		e.border_color = Color("4f74c8") if sel else Color(0.78, 0.84, 0.95)
		e.set_border_width_all(2)
		for st in ["normal", "hover", "pressed"]:
			t.add_theme_stylebox_override(st, e)
		for st in ["font_color", "font_hover_color", "font_pressed_color"]:
			t.add_theme_color_override(st, Color.WHITE if sel else Color("7d8db0"))
		t.pressed.connect(func() -> void:
			_rama_vista = i
			_seleccion = ""
			_redibujar())
		_contenido.add_child(t)
		x += 246.0
	var arbol := ArbolTalentos.new()
	arbol.name = "ArbolTalentos"
	arbol.position = Vector2(270, 70)
	arbol.size = Vector2(760, _contenido.size.y - 70)
	arbol.progreso = p
	arbol.rama = _rama_vista
	arbol.seleccion = _seleccion
	arbol.icono_de = func(n: String, t: String) -> Texture2D: return icono(n, t)
	arbol.elegida.connect(func(id: String) -> void:
		_seleccion = id
		Son.ef("ui_clic")
		_redibujar())
	arbol.aprender.connect(func(id: String) -> void:
		var nueva := not p.desbloqueada(id)
		_seleccion = id
		if p.desbloquear(id):
			Son.ef("habilidad_nueva" if nueva else "ui_confirmar")
		else:
			Son.ef("ui_error"))
	_contenido.add_child(arbol)
	arbol.armar()
	_armar_ficha(Vector2(1050, 0), Vector2(_contenido.size.x - 1050, _contenido.size.y))


## Cinta azul de la clase (como la del Ragnarok Origin): clase, retrato, puntos repartidos en un aro y libres.
func _cinta_clase(pos: Vector2, tam: Vector2) -> void:
	var p := progreso
	var cinta := Panel.new()
	var e := StyleBoxFlat.new()
	e.bg_color = Color("86a9ec")
	e.set_corner_radius_all(18)
	e.corner_radius_bottom_left = 4
	e.corner_radius_bottom_right = 4
	e.border_color = Color("5f86d6")
	e.set_border_width_all(3)
	e.shadow_color = Color(0, 0, 0, 0.18)
	e.shadow_size = 8
	cinta.add_theme_stylebox_override("panel", e)
	cinta.position = pos
	cinta.size = tam
	cinta.mouse_filter = MOUSE_FILTER_IGNORE
	cinta.name = "CintaClase"
	_contenido.add_child(cinta)
	var clase := PanelContainer.new()
	var ec := StyleBoxFlat.new()
	ec.bg_color = Color("4e6fb8")
	ec.set_corner_radius_all(20)
	ec.content_margin_left = 14
	ec.content_margin_right = 14
	ec.content_margin_top = 4
	ec.content_margin_bottom = 6
	clase.add_theme_stylebox_override("panel", ec)
	var lc := Label.new()
	lc.text = raza_clase.get_slice("·", 1).strip_edges() if "·" in raza_clase else raza_clase
	lc.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lc.add_theme_font_size_override("font_size", 28)
	lc.add_theme_color_override("font_color", Color.WHITE)
	clase.add_child(lc)
	clase.position = Vector2(20, 22)
	clase.custom_minimum_size = Vector2(tam.x - 40, 0)
	cinta.add_child(clase)
	var ret := TextureRect.new()
	ret.texture = retrato
	ret.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ret.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ret.position = Vector2(tam.x / 2.0 - 60, 86)
	ret.size = Vector2(120, 124)
	cinta.add_child(ret)
	var lr := _etiqueta(raza_clase.get_slice("·", 0).strip_edges(), 22, Color.WHITE)
	lr.position = Vector2(0, 214)
	lr.size = Vector2(tam.x, 30)
	lr.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cinta.add_child(lr)
	var lrep := _etiqueta("Repartidos", 24, Color.WHITE)
	lrep.position = Vector2(0, 268)
	lrep.size = Vector2(tam.x, 32)
	lrep.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cinta.add_child(lrep)
	var gastados := 0
	for i in p.arbol().get("ramas", []).size():
		gastados += p.puntos_en_rama(i)
	var aro := _AroPuntos.new()
	aro.position = Vector2(tam.x / 2.0 - 70, 308)
	aro.size = Vector2(140, 140)
	aro.hechos = gastados
	aro.total = gastados + p.puntos_habilidad
	aro.mouse_filter = MOUSE_FILTER_IGNORE
	cinta.add_child(aro)
	var ln := _etiqueta("%d/%d" % [gastados, gastados + p.puntos_habilidad], 32, Color.WHITE)
	ln.position = Vector2(0, 356)
	ln.size = Vector2(tam.x, 44)
	ln.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cinta.add_child(ln)
	var ll := _etiqueta("Puntos libres: %d" % p.puntos_habilidad, 24, Color("fff2b0") if p.puntos_habilidad > 0 else Color(1, 1, 1, 0.8))
	ll.position = Vector2(0, 462)
	ll.size = Vector2(tam.x, 32)
	ll.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ll.name = "PuntosLibres"
	cinta.add_child(ll)
	# pasiva de raza, chica, abajo; si su clase tiene otra fija (Mau, Angora, Bobtail y Husky), van las dos, una bajo la otra
	var pr := p.pasiva_raza()
	# las de magia: con qué elementos pega su golpe básico y qué puede dejar cada uno (golpe_magico.gd)
	var golpe := GolpeMagico.texto(p.clase())
	if golpe != "":
		var lg := _texto_largo("Tu golpe básico\n" + golpe, 16, Color.WHITE, tam.x - 24)
		lg.position = Vector2(12, tam.y - 14 - lg.get_combined_minimum_size().y)
		lg.name = "GolpeMagico"
		cinta.add_child(lg)
	if not p.pasiva_clase().is_empty():
		var y := _pasiva_fija(cinta, pr, "raza", 500, tam.x)
		_pasiva_fija(cinta, p.pasiva_clase(), "clase", y + 10, tam.x)
		return
	var hex := TextureRect.new()
	hex.texture = icono(str(pr.get("icono", "")), "pasiva")
	hex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	hex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	hex.position = Vector2(tam.x / 2.0 - 36, 520)
	hex.size = Vector2(72, 76)
	hex.tooltip_text = "%s (pasiva de raza): %s" % [str(pr.get("nombre", "")), str(pr.get("texto", ""))]
	cinta.add_child(hex)
	var texto_pr := str(pr.get("texto", ""))
	# las pasivas largas (Husky) se salían de la cinta: letra más chica según el largo
	var tam_pr := 18 if texto_pr.length() <= 110 else (15 if texto_pr.length() <= 170 else 13)
	var lp := _texto_largo(str(pr.get("nombre", "")) + "\n" + texto_pr, tam_pr, Color.WHITE, tam.x - 28)
	lp.position = Vector2(14, 600)
	lp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cinta.add_child(lp)


## Una pasiva fija en la cinta: icono y nombre en la misma línea y el texto debajo. Devuelve dónde termina.
func _pasiva_fija(cinta: Control, d: Dictionary, de: String, y: float, ancho: float) -> float:
	var hex := TextureRect.new()
	hex.texture = icono(str(d.get("icono", "")), "pasiva")
	hex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	hex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	hex.position = Vector2(12, y)
	hex.size = Vector2(44, 50)
	hex.name = "Pasiva_" + de
	hex.tooltip_text = "%s (pasiva de %s): %s" % [str(d.get("nombre", "")), de, str(d.get("texto", ""))]
	cinta.add_child(hex)
	var ln := _texto_largo("%s\nde %s" % [str(d.get("nombre", "")), de], 17, Color.WHITE, ancho - 70)
	ln.position = Vector2(62, y)
	cinta.add_child(ln)
	var texto := str(d.get("texto", ""))
	var lt := _texto_largo(texto, 17 if texto.length() <= 110 else 13, Color.WHITE, ancho - 24)
	lt.position = Vector2(12, y + 54)
	cinta.add_child(lt)
	return y + 54 + lt.get_combined_minimum_size().y


func _primera_sugerida(ramas: Array) -> String:
	for r in ramas:
		for h in r["habilidades"]:
			if progreso.motivo_no_desbloquear(h["id"]) == "" and not progreso.desbloqueada(h["id"]):
				return h["id"]
	return ramas[0]["habilidades"][0]["id"] if ramas.size() > 0 else ""


## Ficha del talento elegido (columna derecha): nombre, tipo y rango, texto, Aprender (o el motivo) y los slots.
func _armar_ficha(pos: Vector2, tam: Vector2) -> void:
	var h := progreso.habilidad(_seleccion)
	if h.is_empty():
		return
	var caja := Panel.new()
	caja.add_theme_stylebox_override("panel", _estilo(1.1))
	caja.position = pos
	caja.size = tam
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	caja.name = "Ficha"
	_contenido.add_child(caja)
	var id: String = h["id"]
	var tipo := str(h["tipo"])
	var rango := progreso.rango(id)
	var maximo := progreso.rango_max(id)
	var ic := TextureRect.new()
	ic.texture = icono(str(h.get("icono", "")), "pasiva" if tipo == "pasiva" else "habilidad")
	ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.position = Vector2(20, 20)
	ic.size = Vector2(104, 108)
	if rango == 0:
		ic.modulate = Color(0.6, 0.6, 0.65)
	caja.add_child(ic)
	var nombre := _texto_largo(str(h["nombre"]), 30, DORADO, tam.x - 160)
	nombre.position = Vector2(140, 18)
	caja.add_child(nombre)
	var clase: String = "Definitiva" if h.get("definitiva", false) else {"activa": "Activa", "pasiva": "Pasiva", "mejora": "Mejora"}.get(tipo, tipo)
	var ld := _etiqueta("%s · rango %d/%d" % [clase, rango, maximo], 22, GRIS)
	ld.position = Vector2(140, 90)
	caja.add_child(ld)
	var y := 146.0
	var datos := ""
	if tipo == "activa":
		var enf := maxf(1.0, float(h.get("enfriamiento", 0)) + progreso.enfriamiento_extra(id))
		datos = "%d de maná · %s s de enfriamiento" % [int(LanzadorH.costo_mana(float(h.get("mana", 0)), progreso.nivel)), _numero(enf)]
		var casteo := float(h.get("mecanica", {}).get("casteo", 0.0))
		if casteo > 0.0:                         # habilidades de mago: se castean quieto (la Destreza lo acorta)
			datos += " · casteo %s s (%s s con tu Destreza)" % [_numero(casteo),
					String.num(progreso.tiempo_casteo(casteo), 2).replace(".", ",")]
		if str(h.get("elemento", "")) != "":
			datos += " · " + Elementos.nombre(str(h["elemento"]))
	elif tipo == "mejora":
		datos = "Siempre puesta: no ocupa slot."
	elif tipo == "pasiva":
		datos = "Va en un slot hexagonal."
	if datos != "":
		var lda := _texto_largo(datos, 21, GRIS, tam.x - 40)
		lda.position = Vector2(20, y)
		caja.add_child(lda)
		y += 34.0 * lda.get_line_count()
	var lt := _texto_largo(str(h.get("texto", "")), 24, CREMA, tam.x - 40)
	lt.position = Vector2(20, y + 6)
	caja.add_child(lt)
	y += 12.0 + 32.0 * lt.get_line_count()
	var lr_texto := linea_rango(h, rango)
	if lr_texto != "":
		# el texto de arriba es el del rango 1; esta línea dice lo que hace en tu rango y en el siguiente
		var lr := _texto_largo(lr_texto, 20, VERDE if rango > 0 else GRIS, tam.x - 40)
		lr.position = Vector2(20, y)
		lr.name = "EfectoRango"
		caja.add_child(lr)
		y += 6.0 + 28.0 * lr.get_line_count()
	if h.has("efecto"):
		var lf := _texto_largo("Se ve: " + str(h["efecto"]), 19, GRIS, tam.x - 40)
		lf.position = Vector2(20, y + 4)
		caja.add_child(lf)
		y += 10.0 + 28.0 * lf.get_line_count()
	# Aprender / Mejorar, o por qué no
	var motivo := progreso.motivo_no_desbloquear(id)
	var by := maxf(y + 14.0, tam.y - (330.0 if tipo != "mejora" else 130.0))
	if motivo == "":
		var b := _boton("Aprender" if rango == 0 else "Subir a rango %d" % (rango + 1), 28)
		b.position = Vector2(20, by)
		b.size = Vector2(tam.x - 40, 80)
		b.name = "BotonDesbloquear"
		b.add_theme_color_override("font_color", DORADO)
		b.set_meta("sin_sonido", true)
		var nueva := rango == 0
		b.pressed.connect(func() -> void:
			if progreso.desbloquear(id):
				Son.ef("habilidad_nueva" if nueva else "ui_confirmar")
			else:
				Son.ef("ui_error"))
		caja.add_child(b)
	else:
		var lm := _texto_largo(motivo, 23, ROJO if rango < maximo else VERDE, tam.x - 40)
		lm.position = Vector2(20, by + 10)
		lm.name = "Motivo"
		caja.add_child(lm)
	# las pasivas aprendidas están siempre puestas (sin slots, dic 2026)
	if rango > 0 and tipo == "pasiva":
		var lp := _texto_largo("Aprendida: está siempre activa.", 20, VERDE, tam.x - 40)
		lp.position = Vector2(20, by + 104.0)
		caja.add_child(lp)
	# slots de las activas aprendidas
	if rango > 0 and tipo == "activa":
		var n := Progresion.SLOTS_ACTIVAS if tipo == "activa" else Progresion.SLOTS_PASIVAS
		var lista: Array = progreso.activas if tipo == "activa" else progreso.pasivas
		var sy := by + 104.0
		var lsl := _texto_largo("Poner en un slot (toca de nuevo para quitar):", 20, GRIS, tam.x - 40)
		lsl.position = Vector2(20, sy)
		caja.add_child(lsl)
		for k in n:
			var en_este: bool = lista[k] == id
			var otra := str(lista[k])
			var tex: Texture2D = icono(str(progreso.habilidad(otra).get("icono", "")), tipo) if otra != "" \
					else (TEX_SLOT_VACIO if tipo == "activa" else TEX_PASIVA_VACIA)
			var sb := _boton_textura(tex, Vector2(88, 92))
			sb.position = Vector2(20 + k * 112, sy + 64)
			sb.name = "Slot%d" % (k + 1)
			sb.tooltip_text = "Quitar del slot" if en_este else "Poner en el slot %d" % (k + 1)
			if en_este:
				var marca := _Borde.new()
				marca.position = Vector2(-6, -6)
				marca.size = Vector2(100, 104)
				marca.mouse_filter = MOUSE_FILTER_IGNORE
				sb.add_child(marca)
			var num := _etiqueta(str(k + 1), 22, DORADO if en_este else CREMA)
			num.position = Vector2(90, 56)
			sb.add_child(num)
			sb.pressed.connect(func() -> void:
				if en_este:
					progreso.quitar(tipo, k)
				else:
					progreso.equipar(id, k))
			caja.add_child(sb)


class _AroPuntos extends Control:
	var hechos := 0
	var total := 1

	func _draw() -> void:
		var c := size / 2.0
		var r := minf(size.x, size.y) / 2.0 - 8.0
		draw_circle(c, r + 6.0, Color(1, 1, 1, 0.18))
		draw_arc(c, r, 0, TAU, 64, Color(1, 1, 1, 0.35), 8.0, true)
		if total > 0 and hechos > 0:
			draw_arc(c, r, -PI / 2.0, -PI / 2.0 + TAU * clampf(float(hechos) / total, 0.0, 1.0), 64, Color.WHITE, 8.0, true)


## Línea de la ficha con lo que hace la habilidad en tu rango y en el siguiente:
## "Rango 2: 57,5% por golpe  →  rango 3: 65% por golpe". "" si no tiene números que suban con el rango.
static func linea_rango(h: Dictionary, rango: int) -> String:
	var ahora := efecto_en_rango(h, maxi(1, rango))
	if ahora == "":
		return ""
	# espacios que no cortan dentro de cada parte: si no cabe en una línea, corta en la flecha
	var nb := func(t: String) -> String: return t.replace(" ", "\u00a0")
	if rango <= 0:
		return "Al desbloquearla (rango 1): " + nb.call(ahora)
	if rango >= int(h.get("rango_max", Progresion.RANGO_MAX)):
		return "Rango %d (máximo): %s" % [rango, nb.call(ahora)]
	return "Rango %d: %s  →  rango %d: %s" % [rango, nb.call(ahora), rango + 1, nb.call(efecto_en_rango(h, rango + 1))]


const NOMBRE_ESTADO := {"atraido": "atrae", "aturdido": "aturde", "cegado": "ciega", "congelado": "congela",
	"debilitado": "debilita", "derribado": "derriba", "eclipsado": "eclipsa", "elevado": "eleva", "empujado": "empuja",
	"enredado": "enreda", "frenado": "frena", "marcado": "marca", "petrificado": "petrifica", "provocado": "provoca",
	"pulgas": "pulgas", "quemado": "quema", "veneno": "envenena", "maldito": "maldice", "paralizado": "paraliza"}


const Paladin := preload("res://juego3d/habilidades/paladin.gd")
const SUBE_CON_RANGO := {"tranca": "bloquea el %s%%", "refleja": "devuelve el %s%%", "refugio": "%s%% menos de lejos", "sacrificio": "+%s%% de tu vida por golpe"}


## Lo que hace la habilidad en el rango r con los números que usa el juego. Activas: daño, curas, escudos y lo que
## duran sus estados suben ×Progresion.mejora_de_rango (lanzador.gd _mejora); el maná y el enfriamiento no.
## Pasivas equipables: Progresion.PASIVAS_RANGO.
static func efecto_en_rango(h: Dictionary, r: int) -> String:
	if str(h.get("tipo", "")) == "pasiva":
		return Progresion.texto_pasiva_en(str(h.get("id", "")), r)
	var mec: Dictionary = h.get("mecanica", {})
	var m := Progresion.mejora_de_rango(r)
	var partes: Array[String] = []
	if float(mec.get("pct", 0)) > 0.0:
		var varios := int(mec.get("golpes", 1)) > 1 or mec.has("cada")
		partes.append("%s%% %s" % [Progresion.numero_corto(float(mec["pct"]) * m), "por golpe" if varios else "de daño"])
	if mec.has("final"):
		partes.append("corte final %s%%" % Progresion.numero_corto(float(mec["final"]) * m))
	var inv: Dictionary = mec.get("invoca", {})
	if float(inv.get("pct", 0)) > 0.0:
		partes.append("%s%% por golpe de cada una" % Progresion.numero_corto(float(inv["pct"]) * m))
	if mec.has("cura"):
		partes.append("cura %s%% de vida" % Progresion.numero_corto(float(mec["cura"]) * m))
	if mec.has("cura_s"):
		partes.append("cura %s%% de vida/s" % Progresion.numero_corto(float(mec["cura_s"]) * m))
	if mec.has("escudo"):
		partes.append("escudo de %s%% de vida" % Progresion.numero_corto(float(mec["escudo"]) * m))
	if mec.has("vuelve"):
		partes.append("%s%% de vuelta" % Progresion.numero_corto(float(mec["vuelve"]) * m))
	var suben := Paladin.con_rango(mec.get("mejora", {}), m)         # las del Paladín, que también suben
	for k in SUBE_CON_RANGO:
		if suben.has(k):
			partes.append(SUBE_CON_RANGO[k] % Progresion.numero_corto(float(suben[k])))
	for k in ["estado", "estado2", "estado_ultimo"]:
		var est: Dictionary = mec.get(k, {})
		if est.is_empty() or float(est.get("s", 0)) <= 0.0:
			continue
		var tipo := str(est.get("tipo", ""))
		var t := "%s %s s" % [str(NOMBRE_ESTADO.get(tipo, tipo)), Progresion.numero_corto(float(est["s"]) * m)]
		if tipo in ["quemado", "veneno", "maldito"] and float(est.get("valor", 0)) > 0.0:
			t = "%s %s%% en %s s" % [str(NOMBRE_ESTADO.get(tipo, tipo)), Progresion.numero_corto(float(est["valor"]) * m),
					Progresion.numero_corto(float(est["s"]) * m)]
		partes.append(t)
	return " · ".join(partes)


# ------------------------------------------------------------------ pestaña OPCIONES

## Volumen de la música y de los efectos (autoload Sonido; se guardan solos en user://audio.cfg).
func _armar_opciones() -> void:
	var s := get_tree().root.get_node_or_null("Sonido")
	var t := _etiqueta("Sonido", 40, DORADO)
	t.position = Vector2(30, 10)
	_contenido.add_child(t)
	var filas := [["Música", "volumen_musica", "poner_volumen_musica"], ["Efectos", "volumen_efectos", "poner_volumen_efectos"]]
	for i in filas.size():
		var f: Array = filas[i]
		var y := 110.0 + i * 140.0
		var l := _etiqueta(f[0], 36)
		l.position = Vector2(30, y)
		_contenido.add_child(l)
		var sl := HSlider.new()
		sl.name = "Volumen" + str(f[0])
		sl.min_value = 0.0
		sl.max_value = 1.0
		sl.step = 0.05
		sl.position = Vector2(260, y + 4)
		sl.size = Vector2(900, 56)
		sl.value = float(s.get(f[1])) if s != null else 1.0
		# barra gruesa (para el dedo) con los colores del panel: fondo oscuro, lleno dorado
		var fondo_sl := StyleBoxFlat.new()
		fondo_sl.bg_color = Color(0.06, 0.09, 0.2) if TemaUI.oscuro else Color("e2c894")
		fondo_sl.border_color = DORADO
		fondo_sl.set_border_width_all(2)
		fondo_sl.set_corner_radius_all(10)
		fondo_sl.content_margin_top = 10
		fondo_sl.content_margin_bottom = 10
		var lleno := StyleBoxFlat.new()
		lleno.bg_color = DORADO.darkened(0.15)
		lleno.set_corner_radius_all(10)
		lleno.content_margin_top = 10
		lleno.content_margin_bottom = 10
		sl.add_theme_stylebox_override("slider", fondo_sl)
		sl.add_theme_stylebox_override("grabber_area", lleno)
		sl.add_theme_stylebox_override("grabber_area_highlight", lleno)
		var pct := _etiqueta("%d%%" % roundi(sl.value * 100.0), 32, CREMA)
		pct.position = Vector2(1190, y)
		sl.value_changed.connect(func(v: float) -> void:
			pct.text = "%d%%" % roundi(v * 100.0)
			if s != null:
				s.call(f[2], v)
			if f[1] == "volumen_efectos":
				Son.ef("ui_punto"))
		_contenido.add_child(sl)
		_contenido.add_child(pct)
	_armar_graficos(380.0)
	_armar_piel(560.0)
	_armar_salidas(690.0)
	var cfg := ConfigFile.new()
	cfg.load("user://ajustes.cfg")
	for i in 2:
		var limite := 30 if i == 0 else 60
		var b := _boton(("✓  " if int(cfg.get_value("graficos", "fps", 0)) == limite else "") + str(limite) + " FPS", 25)
		b.position = Vector2(920 + i * 235, 552)
		b.size = Vector2(212, 80)
		b.pressed.connect(func():
			cfg.load("user://ajustes.cfg")
			cfg.set_value("graficos", "fps", limite)
			cfg.save("user://ajustes.cfg")
			Engine.max_fps = limite
			_redibujar())
		_contenido.add_child(b)


## Estilo de los menús: Pergamino (predeterminado) u Oscuro. Al elegir, el panel se rearma con la piel nueva.
func _armar_piel(y: float) -> void:
	var l := _etiqueta("Menús", 36)
	l.position = Vector2(30, y)
	_contenido.add_child(l)
	for i in 2:
		var osc := i == 1
		var b := _boton("Oscuro" if osc else "Pergamino", 28)
		b.name = "Piel_%s" % ("oscuro" if osc else "pergamino")
		b.position = Vector2(260 + i * 300, y - 8)
		b.size = Vector2(280, 80)
		if osc == TemaUI.oscuro:
			b.add_theme_color_override("font_color", DORADO)
			b.add_theme_stylebox_override("normal", _estilo(1.6))
		b.pressed.connect(func() -> void:
			if osc == TemaUI.oscuro:
				return
			TemaUI.poner(osc)
			_construir()
			_elegir_pestana(3))
		_contenido.add_child(b)


var _confirmar_salida := ""         # Opciones: el primer toque en una salida pide confirmar ("personajes" / "inicio" / "salir")


## Salidas de la partida: a elegir personaje, al menú principal o cerrar el juego. Primer toque: "¿Seguro?";
## segundo: guarda el progreso y sale.
func _armar_salidas(y: float) -> void:
	var l := _etiqueta("Partida", 36)
	l.position = Vector2(30, y)
	_contenido.add_child(l)
	var opciones := [["personajes", "Elegir personaje"], ["inicio", "Menú principal"], ["salir", "Salir del juego"]]
	for i in opciones.size():
		var que := str(opciones[i][0])
		var confirmar := _confirmar_salida == que
		var b := _boton("¿Seguro? Toca otra vez" if confirmar else str(opciones[i][1]), 24 if confirmar else 27)
		b.name = "Salida_" + que
		b.position = Vector2(260 + i * 310, y - 8)
		b.size = Vector2(290, 80)
		if confirmar:
			b.add_theme_color_override("font_color", ROJO)
			b.add_theme_color_override("font_hover_color", ROJO)
		b.pressed.connect(func() -> void:
			if _confirmar_salida != que:
				_confirmar_salida = que
				Son.ef("ui_clic")
				_redibujar()
				return
			_confirmar_salida = ""
			_salir(que))
		_contenido.add_child(b)
	var ayuda := _etiqueta("Tu progreso se guarda antes de salir.", 22, GRIS)
	ayuda.position = Vector2(30, y + 96)
	_contenido.add_child(ayuda)


func _salir(que: String) -> void:
	var esc := get_tree().current_scene
	if esc != null and esc.has_method("_guardar_local"):
		esc.call("_guardar_local")
	Red.salir_mundo()                 # manda el progreso al servidor y deja la partida
	if que == "salir":
		get_tree().quit()
		return
	# la pantalla de entrada mira Red.al_volver: "personajes" abre la lista de tu cuenta; "inicio", la de entrar
	Red.al_volver = "personajes" if que == "personajes" and not Red.sin_conexion else "inicio"
	get_tree().paused = false
	get_tree().change_scene_to_file("res://juego3d/escenas/entrada.tscn")


# Calidad de los gráficos: Automático (calidad_auto.gd baja / sube según los FPS) o fija.
const CALIDADES := [["Automático", -1], ["Alta", 0], ["Media", 1], ["Baja", 2], ["Muy baja", 3]]


## Lee la calidad guardada (-1 = automático) y la aplica al nodo CalidadAuto de la escena.
static func aplicar_calidad_guardada(arbol: SceneTree) -> void:
	aplicar_calidad(arbol, calidad_guardada())


static func calidad_guardada() -> int:
	var cfg := ConfigFile.new()
	if cfg.load("user://ajustes.cfg") != OK:
		return -1
	return int(cfg.get_value("graficos", "calidad", -1))


static func aplicar_calidad(arbol: SceneTree, n: int) -> void:
	var cal := arbol.current_scene.find_child("CalidadAuto", true, false) if arbol.current_scene else null
	if cal == null:
		return
	cal.set_process(n < 0)                     # automático: sigue midiendo los FPS
	if n >= 0:
		cal.call("_aplicar", n)


func _armar_graficos(y: float) -> void:
	var l := _etiqueta("Gráficos", 36)
	l.position = Vector2(30, y)
	_contenido.add_child(l)
	var actual := calidad_guardada()
	for i in CALIDADES.size():
		var nombre: String = CALIDADES[i][0]
		var n: int = CALIDADES[i][1]
		var b := _boton(nombre, 28)
		b.name = "Calidad_%d" % n
		b.position = Vector2(260 + i * 250, y - 8)
		b.size = Vector2(230, 80)
		if n == actual:
			b.add_theme_color_override("font_color", DORADO)
			b.add_theme_stylebox_override("normal", _estilo(1.6))
		b.pressed.connect(func() -> void:
			var cfg := ConfigFile.new()
			cfg.load("user://ajustes.cfg")
			cfg.set_value("graficos", "calidad", n)
			cfg.save("user://ajustes.cfg")
			aplicar_calidad(get_tree(), n)
			_redibujar())
		_contenido.add_child(b)
	var ayuda := _etiqueta("Automático baja los efectos si el juego va lento. Baja / Muy baja: sin sombras ni brillo, menos partículas y vegetación.", 22, GRIS)
	ayuda.position = Vector2(30, y + 96)
	_contenido.add_child(ayuda)


# ------------------------------------------------------------------ pestaña EQUIPO

const MARCOS := {
	"normal": preload("res://arte/hud/marco_objeto_comun.png"),
	"superior": preload("res://arte/hud/marco_objeto_raro.png"),
	"epico": preload("res://arte/hud/marco_objeto_epico.png"),
	"legendario": preload("res://arte/hud/marco_objeto_legendario.png"),
}
static var COLOR_RAREZA := {
	"normal": Color(0.85, 0.85, 0.88), "superior": Color(0.45, 0.72, 1.0),
	"epico": Color(0.8, 0.55, 1.0), "legendario": Color(1.0, 0.8, 0.3),
}
const NOMBRE_RAREZA := {"normal": "Normal", "superior": "Superior", "epico": "Épico", "legendario": "Legendario"}
const NOMBRE_SLOT := {
	"casco": "Casco", "lentes": "Lentes", "boca": "Boca", "talisman": "Talismán", "armadura": "Armadura",
	"guantes": "Guantes", "zapatos": "Botas", "mochila": "Mochila", "capa": "Capa", "pantalones": "Pantalón",
	"arma": "M. derecha", "arma_izquierda": "M. izquierda", "anillo_1": "Anillo I", "anillo_2": "Anillo II"
}
var _angulo_equipo := 0.12
var _pausa_giro := 0.0
var _arrastrando := false
var _visor_modelo: Node3D = null


var _filtro_equipo := ""
var _ordenar := false

func _indices_visibles() -> Array[int]:
	var indices: Array[int] = []
	for i in progreso.inventario.size():
		var pieza := Progresion.objeto(str(progreso.inventario[i]))
		if _filtro_equipo == "" or Progresion.compatible(str(pieza.get("slot", "")), _filtro_equipo):
			indices.append(i)
	if _ordenar:
		indices.sort_custom(func(a: int, b: int) -> bool:
			var x := Progresion.objeto(str(progreso.inventario[a]))
			var y := Progresion.objeto(str(progreso.inventario[b]))
			var rx := MARCOS.keys().find(x.get("rareza")) * 100 + int(x.get("nivel", 0))
			var ry := MARCOS.keys().find(y.get("rareza")) * 100 + int(y.get("nivel", 0))
			return rx > ry if rx != ry else a < b)
	return indices

func _prueba() -> Dictionary:
	var eq := progreso.rarezas_puestas().duplicate()
	if _sel_objeto.get("de") == "inventario":
		var o := Progresion.objeto(str(_sel_objeto.id))
		if progreso.casa() in o.get("razas", []):
			var destino := progreso.destino_equipo(str(_sel_objeto.id), _filtro_equipo)
			if destino != "":
				eq[destino] = o.slot if destino in Progresion.ANILLOS else o.rareza
	return eq

func _girar_equipo(evento: InputEvent) -> void:
	if evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_LEFT:
		_arrastrando = evento.pressed
		_pausa_giro = 4.0
	elif (evento is InputEventMouseMotion and _arrastrando) or evento is InputEventScreenDrag:
		_angulo_equipo += evento.relative.x * 0.014
		_pausa_giro = 4.0


func _fila_equipo(slot: String, i: int) -> void:
	var id := str(progreso.equipo.get(slot, ""))
	var activa := slot == _filtro_equipo
	var fila := Button.new()
	fila.name = "Slot_" + slot
	fila.position = Vector2(0 if i < 7 else 520, 2 + i % 7 * 64)
	fila.size = Vector2(172, 58)
	fila.focus_mode = FOCUS_NONE
	fila.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	fila.tooltip_text = NOMBRE_SLOT[slot] + (" · " + Progresion.nombre_pieza(id) if id != "" else " · Vacío")
	for estado in ["normal", "hover", "pressed"]:
		var base := StyleBoxFlat.new()
		base.set_corner_radius_all(9)
		base.bg_color = Color("11223b") if TemaUI.oscuro else Color("f1ddae")
		base.border_color = Color("38516d") if TemaUI.oscuro else Color("ba8e55")
		if activa or estado != "normal":
			base.bg_color = base.bg_color.lerp(DORADO, 0.14)
			base.border_color = DORADO
		base.set_border_width_all(2 if activa else 1)
		fila.add_theme_stylebox_override(estado, base)
	var icono := _casilla(id, Vector2(54, 54), slot)
	icono.position = Vector2(2, 2)
	icono.mouse_filter = MOUSE_FILTER_IGNORE
	fila.add_child(icono)
	var titulo := _etiqueta(NOMBRE_SLOT[slot], 18, DORADO if activa else CREMA)
	titulo.position = Vector2(61, 5)
	fila.add_child(titulo)
	var grado := str(Progresion.objeto(id).get("rareza", "normal"))
	var detalle := _etiqueta(NOMBRE_RAREZA[grado] if id != "" else "Vacío", 16, COLOR_RAREZA[grado] if id != "" else GRIS)
	detalle.position = Vector2(61, 29)
	fila.add_child(detalle)
	fila.pressed.connect(func() -> void:
		_filtro_equipo = "" if activa and _sel_objeto.get("de", "") != "inventario" else slot
		_sel_objeto = {"id": id, "de": "equipo", "slot": slot} if id != "" else {}
		_ranura = -1
		_redibujar())
	_contenido.add_child(fila)


func _armar_equipo() -> void:
	var p := progreso
	_refrescar_seleccion()
	# --- izquierda: el personaje en 3D con lo puesto, girando dentro de un arco, y las dos columnas de equipo
	var arco := Panel.new()
	var ea := StyleBoxFlat.new()
	ea.corner_radius_top_left = 170
	ea.corner_radius_top_right = 170
	ea.corner_radius_bottom_left = 14
	ea.corner_radius_bottom_right = 14
	ea.corner_detail = 16
	if TemaUI.oscuro:
		ea.bg_color = Color(0.1, 0.2, 0.45, 0.35)
		ea.set_border_width_all(3)
		ea.border_color = Color(0.49, 0.99, 1.0, 0.6)
		ea.shadow_color = Color(0.0, 0.9, 1.0, 0.22)
		ea.shadow_size = 18
	else:
		ea.bg_color = Color("f3e2b8")
		ea.set_border_width_all(7)
		ea.border_color = Color("7a4823")
		ea.shadow_color = Color(0.3, 0.17, 0.05, 0.35)
		ea.shadow_size = 8
		ea.shadow_offset = Vector2(0, 4)
	arco.add_theme_stylebox_override("panel", ea)
	arco.position = Vector2(186, 0)
	arco.size = Vector2(320, 446)
	arco.mouse_filter = MOUSE_FILTER_IGNORE
	arco.name = "Arco"
	_contenido.add_child(arco)
	var cont := SubViewportContainer.new()
	cont.stretch = true
	cont.position = Vector2(176, 10)
	cont.size = Vector2(340, 408)
	cont.mouse_filter = MOUSE_FILTER_STOP
	cont.mouse_default_cursor_shape = CURSOR_DRAG
	cont.gui_input.connect(_girar_equipo)
	_arrastrando = false
	_contenido.add_child(cont)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.size = Vector2i(340, 408)
	cont.add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	var puesto := _prueba()
	var alas: bool = puesto.get("armadura") in ["epico", "legendario"]
	cam.size = 3.03 if alas else 2.39
	cam.position = Vector3(0, 0.94, 6)
	vp.add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.6, 0.5, 0)
	vp.add_child(luz)
	_visor_modelo = Node3D.new()
	vp.add_child(_visor_modelo)
	if raza_juego != "":
		Razas.cargar_modelos_equipo(raza_juego, _visor_modelo, puesto, null, sexo_juego, cara_juego, "", p.clase_id)
		if _sel_objeto.get("de") == "inventario" and p.casa() in Progresion.objeto(str(_sel_objeto.id)).get("razas", []):
			var rotulo := _etiqueta("Vista previa", 24, DORADO)
			rotulo.position = Vector2(176, 21)
			rotulo.size.x = 340
			rotulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			_contenido.add_child(rotulo)
	if raza_clase != "":                       # cinta con la raza y clase al pie del arco
		var cinta := NinePatchRect.new()
		cinta.texture = TemaUI.tex("cinta_cian" if TemaUI.oscuro else "cinta_roja")
		cinta.patch_margin_left = 50
		cinta.patch_margin_right = 50
		cinta.position = Vector2(176, 404)
		cinta.size = Vector2(340, 46)
		cinta.mouse_filter = MOUSE_FILTER_IGNORE
		_contenido.add_child(cinta)
		var lc := Label.new()
		lc.text = raza_clase.to_upper()
		lc.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lc.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		lc.position = cinta.position
		lc.size = cinta.size
		lc.clip_text = true
		var lsc := LabelSettings.new()
		lsc.font = TemaUI.fuente_boton()
		lsc.font_size = 18
		lsc.font_color = Color("031018") if TemaUI.oscuro else Color("ffe9b0")
		lc.label_settings = lsc
		_contenido.add_child(lc)
	_contenido.add_child(_insignia_oro(Vector2(_contenido.size.x - 150, -4), 150))   # el oro ya no va en el HUD
	_visor_modelo.rotation.y = _angulo_equipo
	var posiciones := NOMBRE_SLOT.keys()
	for i in posiciones.size():
		_fila_equipo(posiciones[i], i)

	# --- derecha: inventario en grilla
	var x0 := 712.0
	var t := _etiqueta("Inventario  %d / %d" % [p.inventario.size(), Progresion.INVENTARIO_MAX], 27, DORADO)
	t.position = Vector2(x0, 0)
	_contenido.add_child(t)
	var capacidad := ColorRect.new()
	capacidad.position = Vector2(x0,39)
	capacidad.size = Vector2(253,4)
	capacidad.color = Color("334965") if TemaUI.oscuro else Color("c9a86d")
	capacidad.mouse_filter = MOUSE_FILTER_IGNORE
	_contenido.add_child(capacidad)
	var uso := ColorRect.new()
	uso.size = Vector2(253.0*p.inventario.size()/Progresion.INVENTARIO_MAX,4)
	uso.color = ROJO if p.inventario.size()>=Progresion.INVENTARIO_MAX else (Color("5aded1") if TemaUI.oscuro else Color("7a1418"))
	uso.mouse_filter = MOUSE_FILTER_IGNORE
	capacidad.add_child(uso)
	var filtro := _boton("Ver todo" if _filtro_equipo == "" else NOMBRE_SLOT[_filtro_equipo] + "  ×", 19)
	filtro.name = "VerTodo"
	filtro.position = Vector2(x0 + 266, -4)
	filtro.size = Vector2(193, 52)
	filtro.disabled = _filtro_equipo == ""
	filtro.pressed.connect(func():
		_filtro_equipo = ""
		_sel_objeto.clear()
		_ranura = -1
		_redibujar())
	_contenido.add_child(filtro)
	var orden := _boton("Rareza y nivel" if _ordenar else "Orden original", 20)
	orden.position = Vector2(x0 + 470, -4)
	orden.size = Vector2(212, 52)
	orden.pressed.connect(func():
		_ordenar = not _ordenar
		_redibujar())
	_contenido.add_child(orden)
	var indices := _indices_visibles()
	for i in Progresion.INVENTARIO_MAX:
		var real := indices[i] if i < indices.size() else -1
		var id := str(p.inventario[real]) if real >= 0 else ""
		var b := _casilla(id, Vector2(98, 72), "", real)
		b.position = Vector2(x0 + (i % 8) * 106, 62 + int(i / 8) * 79)
		b.name = "Inv_%d" % i
		if id != "":
			var indice := real
			b.pressed.connect(func() -> void:
				_sel_objeto = {"id": id, "de": "inventario", "indice": indice}
				_ranura = -1
				_redibujar())
		_contenido.add_child(b)

	# --- abajo: ficha del objeto tocado
	_ficha_objeto(Vector2(0, 470), Vector2(_contenido.size.x, _contenido.size.y - 470))


## La ficha conserva el nombre completo incluso cuando se toca desde el celular.
func _casilla(id: String, tam: Vector2, slot := "", indice := -1) -> TextureButton:
	var o := Progresion.objeto(id)
	var rareza := str(o.get("rareza", "normal"))
	var b := TextureButton.new()
	_animar_encima(b)
	b.texture_normal = TemaUI.casilla(rareza)
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_SCALE
	b.size = tam
	b.focus_mode = Control.FOCUS_NONE
	if id == "":
		b.modulate = Color(1, 1, 1, 0.45)
	# marca solo la casilla tocada (puede haber dos objetos iguales)
	var elegido: bool = id != "" and not _sel_objeto.is_empty() and str(_sel_objeto.get("id", "")) == id and (
			(slot != "" and _sel_objeto.get("de") == "equipo" and str(_sel_objeto.get("slot", "")) == slot)
			or (slot == "" and _sel_objeto.get("de") == "inventario" and int(_sel_objeto.get("indice", -1)) == indice))
	if id != "":
		b.texture_normal = null
		b.tooltip_text = str(o.nombre)
		if "accessibility_name" in b:
			b.set("accessibility_name","%s · %s" % [o.nombre,NOMBRE_RAREZA[rareza]])
		var sello := preload("res://juego/hud/insignia.gd").new()
		sello.tipo = str(o.slot)
		sello.icono = Progresion.icono(id)
		sello.nivel = int(o.get("nivel",1))
		sello.tono = COLOR_RAREZA[rareza]
		sello.grado = 1 + NOMBRE_RAREZA.keys().find(rareza)
		sello.elegida = elegido
		sello.size = tam
		sello.mouse_filter = MOUSE_FILTER_IGNORE
		b.add_child(sello)
		var refino := Progresion.refinado_de(id)
		if refino > 0:                       # refinado: "+N" en la esquina de arriba
			b.tooltip_text = Progresion.nombre_pieza(id)
			var lr := _etiqueta("+%d" % refino, maxi(16, int(tam.y * 0.22)), DORADO)
			lr.position = Vector2(tam.x * 0.55, 2)
			lr.size = Vector2(tam.x * 0.42, tam.y * 0.3)
			lr.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			lr.mouse_filter = MOUSE_FILTER_IGNORE
			lr.name = "Refinado"
			b.add_child(lr)
	return b


## La pieza elegida puede haber cambiado (refinado o carta sacada por el servidor): se vuelve a leer de su lugar.
func _refrescar_seleccion() -> void:
	if _sel_objeto.is_empty():
		return
	var de := str(_sel_objeto.get("de", ""))
	var clave = _sel_objeto.get("slot", "") if de == "equipo" else _sel_objeto.get("indice", -1)
	var ahora := progreso._pieza_en(de, clave)
	if ahora == "" or Progresion.base_de(ahora) != Progresion.base_de(str(_sel_objeto.get("id", ""))):
		_sel_objeto = {}
	else:
		_sel_objeto["id"] = ahora


func _resumen_equipo(caja: Panel) -> void:
	var titulo := _etiqueta("Bonos de equipo", 32, DORADO)
	titulo.position = Vector2(32, 18)
	caja.add_child(titulo)
	var puestos := _etiqueta("%d de %d ranuras ocupadas" % [progreso.equipo.size(), Progresion.SLOTS_EQUIPO.size()], 23, GRIS)
	puestos.position = Vector2(1070, 24)
	puestos.size.x = 452
	puestos.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	caja.add_child(puestos)
	var stats := progreso.stats_equipo()
	for i in Progresion.STATS.size():
		var clave: String = Progresion.STATS[i]
		var placa := Panel.new()
		placa.add_theme_stylebox_override("panel", _estilo(0.94))
		placa.position = Vector2(30 + i * 252, 82)
		placa.size = Vector2(238, 128)
		caja.add_child(placa)
		var valor := _etiqueta("%+d" % stats[clave], 38, DORADO if stats[clave] else GRIS)
		valor.position.y = 12
		valor.size.x = placa.size.x
		valor.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		placa.add_child(valor)
		var nombre := _etiqueta(Progresion.NOMBRE_STAT[clave], 23, CREMA)
		nombre.position.y = 74
		nombre.size.x = placa.size.x
		nombre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		placa.add_child(nombre)
	var guia := "Toca una ranura para filtrar la mochila o una pieza para comparar sus bonos."
	if _filtro_equipo != "":
		guia = "Elige una pieza para esta ranura." if not _indices_visibles().is_empty() else "No tienes piezas compatibles en la mochila."
	var ayuda := _etiqueta(guia, 24, CREMA)
	ayuda.position = Vector2(34, 243)
	caja.add_child(ayuda)
	var detalle := _etiqueta("Arrastra al personaje para girarlo. Los anillos caben en cualquiera de las dos ranuras.", 21, GRIS)
	detalle.position = Vector2(34, 288)
	caja.add_child(detalle)
	var abrir_forja := _boton("Ir a la forja", 26)
	abrir_forja.position = Vector2(1218, 241)
	abrir_forja.size = Vector2(310, 78)
	abrir_forja.pressed.connect(func() -> void:
		_tramo = 1
		_grupo_forja = _grupo_de(_filtro_equipo)
		_sel_forja = ""
		_forjado = ""
		_elegir_pestana(4))
	caja.add_child(abrir_forja)


func _ficha_objeto(pos: Vector2, tam: Vector2) -> void:
	var caja := Panel.new()
	caja.add_theme_stylebox_override("panel", _estilo(1.1))
	caja.position = pos
	caja.size = tam
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	caja.name = "FichaObjeto"
	_contenido.add_child(caja)
	var id := str(_sel_objeto.get("id", ""))
	var o := Progresion.objeto(id)
	if o.is_empty():
		_resumen_equipo(caja)
		return
	var destino := progreso.destino_equipo(id, _filtro_equipo) if _sel_objeto.get("de") == "inventario" else str(_sel_objeto.slot)
	var rareza := str(o.get("rareza", "normal"))
	var n := _etiqueta(Progresion.nombre_pieza(id), 34, COLOR_RAREZA[rareza])
	n.position = Vector2(30, 16)
	caja.add_child(n)
	var d := _etiqueta("%s · %s · pide nivel %d" % [NOMBRE_RAREZA[rareza], NOMBRE_SLOT.get(destino, ""), int(o.get("nivel", 1))], 24, GRIS)
	d.position = Vector2(30, 62)
	caja.add_child(d)
	var bonos := _texto_bonos(Progresion.bonos_de(id))
	if o.has("texto_pvp"):                     # equipo de batalla: lo que da contra jugadores
		bonos += "   ·   " + str(o["texto_pvp"])
	var lb := _etiqueta(bonos if bonos != "" else "Sin bonos", 28, CREMA)
	lb.position = Vector2(30, 102)
	caja.add_child(lb)
	_cartas_ficha(caja, tam, id)
	# comparación con lo que lleva puesto en ese slot
	if _sel_objeto.get("de") == "inventario":
		var pieza_puesta := str(progreso.equipo.get(destino, ""))
		var puesto := Progresion.objeto(pieza_puesta)
		var dif := {}
		var mio := Progresion.bonos_de(id)
		var suyo := Progresion.bonos_de(pieza_puesta) if not puesto.is_empty() else {}
		for s in mio:
			dif[s] = int(dif.get(s, 0)) + int(mio[s])
		for s in suyo:
			dif[s] = int(dif.get(s, 0)) - int(suyo[s])
		var partes := []
		for s in Progresion.STATS:
			if int(dif.get(s, 0)) != 0:
				partes.append("%s %+d" % [Progresion.NOMBRE_STAT[s], int(dif[s])])
		var txt := ("Comparado con %s: " % Progresion.nombre_pieza(pieza_puesta) if not puesto.is_empty() else "Comparado con nada puesto: ") + \
				(", ".join(partes) if not partes.is_empty() else "igual")
		var lc := _etiqueta(txt, 22, VERDE if not partes.is_empty() else GRIS)
		lc.position = Vector2(30, 146)
		lc.size = Vector2(tam.x - 520, 60)
		lc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		caja.add_child(lc)
	# botones
	var der := tam.x - 470
	_refinado_ficha(caja, Vector2(der, 112), id)
	if _sel_objeto.get("de") == "inventario":
		var motivo := progreso.motivo_no_equipar(id)
		if motivo == "":
			var be := _boton("Equipar " + ("I" if destino == "anillo_1" else "II") if destino in Progresion.ANILLOS else "Equipar", 28)
			be.position = Vector2(der, 20)
			be.size = Vector2(220, 82)
			be.name = "BotonEquipar"
			be.add_theme_color_override("font_color", TemaUI.texto_principal())
			be.pressed.connect(func() -> void:
				if progreso.equipar_objeto(id, destino):
					_sel_objeto = {"id": id, "de": "equipo", "slot": destino}
					_redibujar())
			caja.add_child(be)
		else:
			var lm := _etiqueta(motivo, 22, ROJO)
			lm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			lm.position = Vector2(der, 20)
			lm.size = Vector2(220, 82)
			lm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			caja.add_child(lm)
		var bt := _boton("Tirar", 28)
		bt.position = Vector2(der + 240, 20)
		bt.size = Vector2(200, 82)
		bt.name = "BotonTirar"
		bt.add_theme_color_override("font_color", ROJO)
		bt.pressed.connect(func() -> void:
			if progreso.tirar_objeto(id):
				_sel_objeto = {}
				_redibujar())
		caja.add_child(bt)
	else:
		var bq := _boton("Quitar", 30)
		bq.position = Vector2(der, 20)
		bq.size = Vector2(220, 82)
		bq.name = "BotonQuitar"
		var slot := str(_sel_objeto.get("slot", ""))
		var lleno := progreso.inventario.size() >= Progresion.INVENTARIO_MAX
		bq.disabled = lleno
		bq.pressed.connect(func() -> void:
			if progreso.quitar_objeto(slot):
				_sel_objeto = {}
				_redibujar())
		caja.add_child(bq)
		if lleno:
			var ll := _etiqueta("Inventario lleno", 22, ROJO)
			ll.position = Vector2(der + 240, 46)
			caja.add_child(ll)


# ------------------------------------------------------------------ pestaña MERCADO

const FILTROS := [["", "Todo"], ["equipo", "Equipo"], ["carta", "Cartas"], ["usable", "Usables"], ["material", "Materiales"]]
const POR_PAGINA := 7
const MIAS_POR_PAGINA := 5


## Nombre para mostrar de una cosa del mercado: pieza ("id|cartas") o id de la bolsa.
static func nombre_cosa(cosa: String) -> String:
	var o := Progresion.objeto(cosa)
	if not o.is_empty():
		var nc := Progresion.cartas_de(cosa).size()
		return str(o["nombre"]) + ("  (+%d carta%s)" % [nc, "s" if nc > 1 else ""] if nc > 0 else "")
	return str(Progresion.cosa(cosa).get("nombre", cosa))


static func color_cosa(cosa: String) -> Color:
	var o := Progresion.objeto(cosa)
	if not o.is_empty():
		return COLOR_RAREZA.get(str(o.get("rareza", "normal")), Color.WHITE)
	return _tinta(Color(str(Progresion.cosa(cosa).get("color", "#ffffff"))))


## Detalle corto: slot y nivel de una pieza; qué hace una carta o un usable.
static func detalle_cosa(cosa: String) -> String:
	var o := Progresion.objeto(cosa)
	if not o.is_empty():
		return "%s · %s · nivel %d" % [NOMBRE_RAREZA.get(str(o["rareza"]), ""), NOMBRE_SLOT.get(str(o["slot"]), ""), int(o.get("nivel", 1))]
	return str(Progresion.cosa(cosa).get("texto", ""))


func _armar_mercado() -> void:
	var conectado: bool = Red.en_mundo and not Red.sin_conexion and not Red.en_batalla
	var t := _etiqueta("Mercado", 28, DORADO)
	_contenido.add_child(t)
	var lo := _etiqueta("Tu oro: %d" % Red.oro, 26, Color(1.0, 0.85, 0.35))
	lo.position = Vector2(170, 2)
	lo.name = "Oro"
	_contenido.add_child(lo)
	var x := 0.0
	for f in FILTROS:
		var clave: String = f[0]
		var b := _boton(str(f[1]), 20)
		b.position = Vector2(x, 44)
		b.size = Vector2(150, 54)
		b.name = "Filtro_" + (clave if clave != "" else "todo")
		b.add_theme_stylebox_override("normal", _estilo(1.35 if clave == _filtro else 0.8))
		b.add_theme_color_override("font_color", DORADO if clave == _filtro else GRIS)
		b.pressed.connect(func() -> void:
			_filtro = clave
			_pagina = 0
			_redibujar())
		_contenido.add_child(b)
		x += 160
	var lista := Red.mercado.filter(func(p): return _filtro == "" or str(p.get("tipo", "")) == _filtro)
	var paginas := maxi(1, ceili(lista.size() / float(POR_PAGINA)))
	_pagina = clampi(_pagina, 0, paginas - 1)
	_paginador(Vector2(820, 44), _pagina, paginas, func(n: int) -> void:
		_pagina = n
		_redibujar())
	var y := 110.0
	if lista.is_empty():
		var vacio := Panel.new()
		vacio.position = Vector2(0,y+10)
		vacio.size = Vector2(990,180)
		vacio.add_theme_stylebox_override("panel",_estilo(0.85))
		_contenido.add_child(vacio)
		var encabezado := _etiqueta("Sin publicaciones" if conectado else "Mercado no disponible",29,CREMA)
		encabezado.position = Vector2(28,32)
		vacio.add_child(encabezado)
		var ayuda := "Prueba con otra categoría." if _filtro!="" else "Aquí aparecerán los objetos que otros jugadores pongan a la venta."
		if not conectado:
			ayuda = "Sal de la batalla para usar el mercado." if Red.en_batalla else "Conéctate al servidor para comprar y vender objetos."
		var l := _etiqueta(ayuda,22,GRIS)
		l.position = Vector2(28,91)
		vacio.add_child(l)
	for i in range(_pagina * POR_PAGINA, mini(lista.size(), (_pagina + 1) * POR_PAGINA)):
		var p: Dictionary = lista[i]
		var cosa := str(p.get("cosa", ""))
		var mia := str(p.get("vendedor", "")) == Red.usuario_id
		var caja := Panel.new()
		caja.add_theme_stylebox_override("panel", _estilo(1.15 if mia else 0.95))
		caja.position = Vector2(0, y)
		caja.size = Vector2(990, 92)
		caja.mouse_filter = MOUSE_FILTER_IGNORE
		caja.name = "Pub_" + str(p.get("id", ""))
		_contenido.add_child(caja)
		var n := int(p.get("n", 1))
		var ic := _icono_en(caja, cosa, Vector2(10, 8), 76)
		var ln := _etiqueta(("%d x " % n if n > 1 else "") + nombre_cosa(cosa), 23, color_cosa(cosa))
		ln.position = Vector2(18 + ic, 8)
		caja.add_child(ln)
		var ld := _etiqueta("%s · vende %s" % [detalle_cosa(cosa), "tú" if mia else str(p.get("nombre", "?"))], 17, GRIS)
		ld.position = Vector2(18 + ic, 46)
		ld.clip_text = true
		caja.add_child(ld)
		ld.size = Vector2(600 - ic, 30)
		var lp := _etiqueta("%d oro" % int(p.get("precio", 0)), 24, Color(1.0, 0.85, 0.35))
		lp.position = Vector2(630, 26)
		lp.size = Vector2(150, 40)
		lp.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		caja.add_child(lp)
		var bc := _boton("Retirar" if mia else "Comprar", 21)
		bc.position = Vector2(800, 14)
		bc.size = Vector2(172, 64)
		bc.name = ("Retirar_" if mia else "Comprar_") + str(p.get("id", ""))
		bc.disabled = not conectado or (not mia and Red.oro < int(p.get("precio", 0)))
		bc.add_theme_color_override("font_color", GRIS if mia else DORADO)
		var id := str(p.get("id", ""))
		bc.pressed.connect(func() -> void:
			if mia:
				Red.mercado_retirar(id)
			else:
				Red.mercado_comprar(id)
				Son.ef("moneda"))
		caja.add_child(bc)
		y += 98
	_armar_vender(Vector2(1010, 0), Vector2(_contenido.size.x - 1010, _contenido.size.y), conectado)


func _paginador(pos: Vector2, actual: int, total: int, ir: Callable) -> void:
	var a := _boton("◀", 22)
	a.position = pos
	a.size = Vector2(54, 54)
	a.disabled = actual <= 0
	a.pressed.connect(func() -> void: ir.call(actual - 1))
	_contenido.add_child(a)
	var l := _etiqueta("%d / %d" % [actual + 1, total], 20, CREMA)
	l.position = pos + Vector2(56, 12)
	l.size = Vector2(60, 30)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_contenido.add_child(l)
	var b := _boton("▶", 22)
	b.position = pos + Vector2(116, 0)
	b.size = Vector2(54, 54)
	b.disabled = actual >= total - 1
	b.pressed.connect(func() -> void: ir.call(actual + 1))
	_contenido.add_child(b)


func _armar_vender(pos: Vector2, tam: Vector2, conectado: bool) -> void:
	var reglas = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mercado.json"))
	var comision: float = float(reglas.get("comision", 0.05)) if reglas is Dictionary else 0.05
	var maximo: int = int(reglas.get("max_publicaciones", 10)) if reglas is Dictionary else 10
	var t := _etiqueta("Vender", 28, DORADO)
	t.position = pos
	_contenido.add_child(t)
	var mias := Red.mercado.filter(func(p): return str(p.get("vendedor", "")) == Red.usuario_id).size()
	var lm := _etiqueta("Publicado: %d / %d" % [mias, maximo], 20, GRIS)
	lm.position = pos + Vector2(130, 8)
	_contenido.add_child(lm)
	# tus cosas: piezas del inventario y lo de la bolsa
	var cosas := []
	for i in progreso.inventario.size():
		cosas.append({"de": "inventario", "cosa": str(progreso.inventario[i]), "max": 1})
	var orden_bolsa := progreso.bolsa.keys()
	orden_bolsa.sort()
	for id in orden_bolsa:
		cosas.append({"de": "bolsa", "cosa": str(id), "max": progreso.cuantos(str(id))})
	var paginas := maxi(1, ceili(cosas.size() / float(MIAS_POR_PAGINA)))
	_pagina_mia = clampi(_pagina_mia, 0, paginas - 1)
	_paginador(pos + Vector2(tam.x - 170, 44), _pagina_mia, paginas, func(n: int) -> void:
		_pagina_mia = n
		_redibujar())
	var ltus := _etiqueta("Tus cosas", 20, CREMA)
	ltus.position = pos + Vector2(0, 58)
	_contenido.add_child(ltus)
	var y := pos.y + 110
	if cosas.is_empty():
		var l := _etiqueta("No tienes nada para vender.", 20, GRIS)
		l.position = Vector2(pos.x, y)
		_contenido.add_child(l)
	for i in range(_pagina_mia * MIAS_POR_PAGINA, mini(cosas.size(), (_pagina_mia + 1) * MIAS_POR_PAGINA)):
		var c: Dictionary = cosas[i]
		var elegida: bool = not _vender.is_empty() and _vender["cosa"] == c["cosa"] and _vender["de"] == c["de"]
		var b := _boton("", 18)
		b.position = Vector2(pos.x, y)
		b.size = Vector2(tam.x, 58)
		b.name = "Mia_%d" % i
		b.add_theme_stylebox_override("normal", _estilo(1.35 if elegida else 0.85))
		var ic := _icono_en(b, str(c["cosa"]), Vector2(6, 4), 50)
		var ln := _etiqueta(("%d x " % int(c["max"]) if int(c["max"]) > 1 else "") + nombre_cosa(str(c["cosa"])), 19, color_cosa(str(c["cosa"])))
		ln.position = Vector2(14 + ic, 14)
		ln.clip_text = true
		b.add_child(ln)
		ln.size = Vector2(tam.x - 28 - ic, 30)
		b.pressed.connect(func() -> void:
			_vender = c.duplicate()
			_cantidad = 1
			_redibujar())
		_contenido.add_child(b)
		y += 64
	# lo elegido: cantidad, precio y Publicar
	var y2 := pos.y + 110 + MIAS_POR_PAGINA * 64 + 10
	if _vender.is_empty():
		var l := _etiqueta("Toca algo tuyo para venderlo.", 20, GRIS)
		l.position = Vector2(pos.x, y2)
		_contenido.add_child(l)
		return
	# si ya no lo tiene (lo vendió o lo usó), se olvida
	var max_ahora := 1 if _vender["de"] == "inventario" else progreso.cuantos(str(_vender["cosa"]))
	if (_vender["de"] == "inventario" and not str(_vender["cosa"]) in progreso.inventario) or max_ahora <= 0:
		_vender = {}
		_redibujar.call_deferred()
		return
	_cantidad = clampi(_cantidad, 1, max_ahora)
	if max_ahora > 1:
		var lc := _etiqueta("Cantidad", 20, CREMA)
		lc.position = Vector2(pos.x, y2 + 12)
		_contenido.add_child(lc)
		for k in 2:
			var bb := _boton("−" if k == 0 else "+", 24)
			bb.position = Vector2(pos.x + 110 + k * 150, y2)
			bb.size = Vector2(54, 54)
			bb.name = "Cantidad_" + ("menos" if k == 0 else "mas")
			var paso := -1 if k == 0 else 1
			bb.pressed.connect(func() -> void:
				_cantidad = clampi(_cantidad + paso, 1, max_ahora)
				_redibujar())
			_contenido.add_child(bb)
		var lnum := _etiqueta("%d / %d" % [_cantidad, max_ahora], 22, CREMA)
		lnum.position = Vector2(pos.x + 166, y2 + 12)
		lnum.size = Vector2(90, 30)
		lnum.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_contenido.add_child(lnum)
		y2 += 64
	var lpr := _etiqueta("Precio (oro)", 20, CREMA)
	lpr.position = Vector2(pos.x, y2 + 12)
	_contenido.add_child(lpr)
	_precio_edit = LineEdit.new()
	_precio_edit.name = "Precio"
	_precio_edit.text = _precio
	_precio_edit.placeholder_text = "0"
	_precio_edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	_precio_edit.add_theme_font_size_override("font_size", 24)
	_precio_edit.position = Vector2(pos.x + 150, y2)
	_precio_edit.size = Vector2(170, 54)
	_precio_edit.text_changed.connect(func(tx: String) -> void:
		var limpio := ""
		for ch in tx:
			if ch >= "0" and ch <= "9":
				limpio += ch
		_precio = limpio.left(7)
		if limpio != tx:
			_precio_edit.text = _precio
			_precio_edit.caret_column = _precio.length()
		_actualizar_ganancia(comision))
	_contenido.add_child(_precio_edit)
	var lg := _etiqueta("", 18, GRIS)
	lg.name = "Ganancia"
	lg.position = Vector2(pos.x, y2 + 62)
	_contenido.add_child(lg)
	var bp := _boton("Publicar", 24)
	bp.position = Vector2(pos.x + tam.x - 190, y2)
	bp.size = Vector2(190, 54)
	bp.name = "Publicar"
	bp.disabled = not conectado or mias >= maximo
	bp.add_theme_color_override("font_color", DORADO)
	bp.pressed.connect(func() -> void:
		var precio := int(_precio) if _precio != "" else 0
		if precio <= 0:
			return
		Red.mercado_publicar(str(_vender["de"]), str(_vender["cosa"]), _cantidad, precio)
		_vender = {}
		_precio = "")
	_contenido.add_child(bp)
	_actualizar_ganancia(comision)


func _actualizar_ganancia(comision: float) -> void:
	var lg := _contenido.find_child("Ganancia", true, false) as Label
	if lg == null:
		return
	var precio := int(_precio) if _precio != "" else 0
	lg.text = "Te llegan %d de oro (el mercado cobra %d%%)" % [int(floor(precio * (1.0 - comision))), int(round(comision * 100))] if precio > 0 else "Escribe el precio"


# ------------------------------------------------------------------ pestaña BATALLA

func _armar_batalla() -> void:
	var bg := Progresion.batalla()
	var conectado: bool = Red.en_mundo and not Red.sin_conexion
	var nivel_bg := int(bg.get("nivel_minimo", 50))       # desde este nivel, sin tope hacia arriba (el servidor también lo revisa)
	var le_falta := progreso.nivel < nivel_bg
	var t := _etiqueta("Gatos contra perros   ·   Desde nivel %d   ·   Mínimo %d por equipo" % [nivel_bg, int(bg.get("min_equipo", 3))], 27, DORADO)
	t.position = Vector2(0, 0)
	_contenido.add_child(t)
	var mon := _etiqueta("Monedas de batalla: %d" % Red.monedas, 26, CREMA)
	mon.position = Vector2(0, 42)
	mon.name = "Monedas"
	_contenido.add_child(mon)
	var en_cola := str(Red.cola.get("modo", ""))
	var y := 90.0
	for modo in bg.get("orden", []):
		var m: Dictionary = bg["modos"][modo]
		var caja := Panel.new()
		caja.add_theme_stylebox_override("panel", _estilo(1.25 if modo == en_cola else 0.95))
		caja.position = Vector2(0, y)
		caja.size = Vector2(760, 170)
		caja.mouse_filter = MOUSE_FILTER_IGNORE
		caja.name = "Modo_" + modo
		_contenido.add_child(caja)
		var n := _etiqueta(str(m["nombre"]), 28, DORADO if modo == en_cola else CREMA)
		n.position = Vector2(24, 12)
		caja.add_child(n)
		var tx := _etiqueta(str(m.get("texto", "")), 19, GRIS)
		tx.position = Vector2(24, 52)
		tx.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		caja.add_child(tx)
		tx.size = Vector2(470, 110)
		var b := _boton("Salir de la cola" if modo == en_cola else "Entrar a la cola", 22)
		b.position = Vector2(520, 30)
		b.size = Vector2(220, 70)
		b.name = "Cola_" + modo
		b.disabled = not conectado or Red.en_batalla or le_falta
		b.pressed.connect(func() -> void:
			Red.bg_entrar_cola("" if modo == en_cola else modo)
			Red.cola = {"modo": "" if modo == en_cola else modo, "gatos": 0, "perros": 0, "min": int(bg.get("min_equipo", 3))}
			_redibujar())
		caja.add_child(b)
		if modo == en_cola:
			var mn := int(Red.cola.get("min", 3))
			var le := _etiqueta("Gatos %d/%d · Perros %d/%d" % [int(Red.cola.get("gatos", 0)), mn, int(Red.cola.get("perros", 0)), mn], 20, VERDE)
			le.position = Vector2(520, 110)
			le.size = Vector2(220, 40)
			le.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			caja.add_child(le)
			_medidor(caja,Vector2(520,150),100,int(Red.cola.get("gatos",0)),mn)
			_medidor(caja,Vector2(640,150),100,int(Red.cola.get("perros",0)),mn)
		y += 180.0
	# aviso al lado de las monedas (abajo ya no cabe con los 4 modos)
	var aviso := ""
	var color_aviso := ROJO
	if le_falta:
		aviso = "Te faltan %d niveles para entrar" % (nivel_bg - progreso.nivel)
	elif not conectado:
		aviso = "Conéctate para entrar"
	elif Red.en_batalla:
		aviso = "Estás en una batalla"
		color_aviso = VERDE
	if aviso != "":
		var l := _etiqueta(aviso, 22, color_aviso)
		l.position = Vector2(330, 46)
		l.size = Vector2(430, 30)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.name = "AvisoBatalla"
		_contenido.add_child(l)
	_armar_tienda(Vector2(790, 0), Vector2(_contenido.size.x - 790, _contenido.size.y), conectado)


func _armar_tienda(pos: Vector2, tam: Vector2, conectado: bool) -> void:
	var bg := Progresion.batalla()
	var t := _etiqueta("Tienda", 28, DORADO)
	t.position = pos
	_contenido.add_child(t)
	var filtros := [[3, "Nv 50"], [4, "Nv 70"], [0, "Consumibles"]]     # nv 10 y 30 ya no: el BG es desde nivel 50
	var x := pos.x
	for f in filtros:
		var k: int = f[0]
		var b := _boton(str(f[1]), 20)
		b.position = Vector2(x, pos.y + 44)
		b.size = Vector2(180 if k == 0 else 120, 56)
		b.name = "Tienda_%d" % k
		b.add_theme_stylebox_override("normal", _estilo(1.35 if k == _tienda else 0.8))
		b.add_theme_color_override("font_color", DORADO if k == _tienda else GRIS)
		b.pressed.connect(func() -> void:
			_tienda = k
			_redibujar())
		_contenido.add_child(b)
		x += b.size.x + 10
	var filas := []
	if _tienda == 0:
		for c in bg.get("usables", []):
			filas.append({"id": c["id"], "nombre": c["nombre"], "texto": c.get("texto", ""), "precio": int(c["precio"]),
				"color": Color(str(c.get("color", "#ffffff")))})
		for v in bg.get("vende", []):
			var c := Progresion.cosa(str(v["id"]))
			filas.append({"id": v["id"], "nombre": c.get("nombre", v["id"]), "texto": c.get("texto", ""),
				"precio": int(v["precio"]), "color": Color(str(c.get("color", "#ffffff")))})
	else:
		for o in bg.get("piezas", []):
			if int(o["batalla"]) == _tienda and o.get("tienda", true) and progreso.casa() in o.get("razas", []):
				filas.append({"id": o["id"], "nombre": o["nombre"], "precio": int(o["precio"]), "color": COLOR_RAREZA["epico"],
					"texto": "%s · pide nivel %d · %s · %s" % [NOMBRE_SLOT.get(str(o["slot"]), ""), int(o["nivel"]),
						_texto_bonos(o.get("bonos", {})), o.get("texto_pvp", "")]})
	var y := pos.y + 116
	for f in filas:
		var caja := Panel.new()
		caja.add_theme_stylebox_override("panel", _estilo(0.95))
		caja.position = Vector2(pos.x, y)
		caja.size = Vector2(tam.x, 110)
		caja.mouse_filter = MOUSE_FILTER_IGNORE
		caja.name = "Fila_" + str(f["id"])
		_contenido.add_child(caja)
		var ic := _icono_en(caja, str(f["id"]), Vector2(12, 12), 86)
		var ln := _etiqueta(str(f["nombre"]), 24, f["color"])
		ln.position = Vector2(20 + ic, 8)
		caja.add_child(ln)
		var lt := _etiqueta(str(f["texto"]), 18, GRIS)
		lt.position = Vector2(20 + ic, 42)
		lt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		caja.add_child(lt)
		lt.size = Vector2(tam.x - 250 - ic, 64)
		var precio := int(f["precio"])
		var bc := _boton("%d  Comprar" % precio, 20)
		bc.position = Vector2(tam.x - 215, 24)
		bc.size = Vector2(195, 62)
		bc.name = "Comprar_" + str(f["id"])
		bc.disabled = not conectado or Red.monedas < precio
		bc.add_theme_color_override("font_color", DORADO)
		var id := str(f["id"])
		bc.pressed.connect(func() -> void:
			Red.bg_comprar(id)
			Son.ef("moneda"))
		caja.add_child(bc)
		y += 118
		if y + 110 > pos.y + tam.y:
			break


# ------------------------------------------------------------------ pestaña FORJA

const GRUPOS_FORJA := {
	"Equipo": ["casco", "armadura", "pantalones", "zapatos", "arma"],
	"Viaje": ["lentes", "boca", "mochila", "capa", "guantes"],
	"Daga y joyas": ["arma_izquierda", "talisman", "anillo_1", "anillo_2"]
}
var _grupo_forja := 0


func _grupo_de(slot: String) -> int:
	for i in GRUPOS_FORJA.size():
		if slot in GRUPOS_FORJA.values()[i]:
			return i
	return 0
const ORDEN_RAREZAS := ["normal", "superior", "epico", "legendario"]


func _armar_forja() -> void:
	var p := progreso
	var tramos: Array = Progresion.forja().get("tramos", [])
	if tramos.is_empty():
		var l := _etiqueta("No hay datos de forja.", 28, GRIS)
		_contenido.add_child(l)
		return
	if _tramo <= 0:
		_tramo = Progresion.tramo_de_nivel(p.nivel)
	# --- arriba: tramos
	for i in tramos.size():
		var tr: Dictionary = tramos[i]
		var t := int(tr["tramo"])
		var b := _boton("%s %d–%d" % [tr["nombre"], int(tr["desde"]), int(tr["hasta"])], 17)
		b.position = Vector2(i * 168, 0)
		b.size = Vector2(162, 66)
		b.name = "Tramo_%d" % t
		var activo := t == _tramo
		b.add_theme_stylebox_override("normal", _estilo(1.35 if activo else 0.8))
		b.add_theme_color_override("font_color", _tinta(Color(str(tr["color"]))) if activo else GRIS)
		b.pressed.connect(func() -> void:
			_tramo = t
			_grupo_forja = 0
			_sel_forja = ""
			_forjado = ""
			_libro_pagina = 0
			_redibujar())
		_contenido.add_child(b)
	var bl := _boton("Libro de monstruos", 19)
	bl.position = Vector2(tramos.size() * 168 + 4, 0)
	bl.size = Vector2(_contenido.size.x - tramos.size() * 168 - 4, 66)
	bl.name = "LibroMonstruos"
	bl.tooltip_text = "Qué suelta cada monstruo del tramo y cómo va tu barra de carta"
	bl.add_theme_color_override("font_color", DORADO)
	bl.pressed.connect(func() -> void:
		_libro = true
		_donde = ""
		_redibujar())
	_contenido.add_child(bl)
	# --- izquierda: una sola pieza por parte del cuerpo en el tramo, la normal (la forja no hace otras rarezas:
	# las superiores, épicas y legendarias salen de los monstruos)
	var piezas := {}
	for o in p.piezas_forjables(_tramo):
		if str(o.get("rareza", "normal")) == "normal":
			piezas[str(o["slot"])] = o
	var grupos := piezas.has("lentes")
	if not grupos:
		_grupo_forja = 0
	else:
		for i in GRUPOS_FORJA.size():
			var grupo := _boton(GRUPOS_FORJA.keys()[i], 21)
			grupo.name = "GrupoForja_%d" % i
			grupo.position = Vector2(i * 260, 82)
			grupo.size = Vector2(250, 56)
			grupo.add_theme_color_override("font_color", DORADO if i == _grupo_forja else GRIS)
			grupo.add_theme_stylebox_override("normal", _estilo(1.32 if i == _grupo_forja else 0.9))
			grupo.pressed.connect(func() -> void:
				_grupo_forja = i
				_sel_forja = ""
				_forjado = ""
				_redibujar())
			_contenido.add_child(grupo)
	var slots: Array = GRUPOS_FORJA.values()[_grupo_forja]
	var alto := 96 if grupos else 108
	for f in slots.size():
		var slot: String = slots[f]
		var o: Dictionary = piezas.get(slot, {})
		var fila := Panel.new()
		fila.add_theme_stylebox_override("panel", _estilo(1.35 if str(o.get("id", "")) == _sel_forja and _sel_forja != "" else 1.0))
		fila.position = Vector2(0, (150 if grupos else 92) + f * (alto + 10))
		fila.size = Vector2(770, alto)
		fila.mouse_filter = MOUSE_FILTER_IGNORE
		_contenido.add_child(fila)
		var ls := _etiqueta(NOMBRE_SLOT[slot], 22, GRIS)
		ls.position = Vector2(20, 0)
		ls.size = Vector2(150, alto)
		ls.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		fila.add_child(ls)
		if o.is_empty():
			continue
		var id := str(o["id"])
		var b := _casilla(id, Vector2(120, 88))
		b.position = fila.position + Vector2(170, (alto - 88) / 2)
		b.name = "Forja_%s" % slot
		var se_puede := p.motivo_no_forjar(id) == ""
		if not se_puede:
			b.modulate = Color(0.72, 0.72, 0.76)
		b.pressed.connect(func() -> void:
			_sel_forja = id
			_forjado = ""
			_redibujar())
		_contenido.add_child(b)
		var nombre := _etiqueta(str(o["nombre"]), 26, CREMA)
		nombre.position = Vector2(310, 18)
		nombre.size = Vector2(380, 36)
		nombre.clip_text = true
		fila.add_child(nombre)
		var pide := _etiqueta("Pide nivel %d" % int(o.get("nivel", 1)), 20, GRIS)
		pide.position = Vector2(310, 58)
		fila.add_child(pide)
		var estado := _etiqueta("✓ Lista" if se_puede else "Faltan materiales", 20, VERDE if se_puede else GRIS)
		estado.position = Vector2(560, 58)
		estado.size = Vector2(190, 30)
		estado.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		fila.add_child(estado)
		var toque := Button.new()                 # toda la fila se puede tocar, no solo el ícono
		toque.flat = true
		toque.focus_mode = Control.FOCUS_NONE
		toque.position = Vector2(300, 0)
		toque.size = Vector2(470, alto)
		toque.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		toque.pressed.connect(func() -> void:
			_sel_forja = id
			_forjado = ""
			_redibujar())
		fila.mouse_filter = MOUSE_FILTER_PASS
		fila.add_child(toque)
	# --- derecha: receta
	_ficha_receta(Vector2(790, 84), Vector2(_contenido.size.x - 790, 584))
	# --- abajo: bolsa
	_bolsa(Vector2(0, 684), Vector2(_contenido.size.x, _contenido.size.y - 684))
	if _donde != "":
		_ventana_donde()
	elif _libro:
		_ventana_libro()


func _ficha_receta(pos: Vector2, tam: Vector2) -> void:
	var caja := Panel.new()
	caja.add_theme_stylebox_override("panel", _estilo(1.1))
	caja.position = pos
	caja.size = tam
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	caja.name = "FichaReceta"
	_contenido.add_child(caja)
	var o := Progresion.objeto(_sel_forja)
	if o.is_empty():
		var l := _etiqueta("Toca una pieza para ver qué materiales pide.\n\nLos monstruos de cada tramo sueltan sus\nmateriales; las esencias y los núcleos, sobre\ntodo los minijefes y jefes.", 24, GRIS)
		l.position = Vector2(30, 30)
		caja.add_child(l)
		return
	var rareza := str(o.get("rareza", "normal"))
	var n := _etiqueta(str(o["nombre"]), 32, COLOR_RAREZA[rareza])
	n.position = Vector2(30, 16)
	caja.add_child(n)
	var d := _etiqueta("%s · pide nivel %d" % [NOMBRE_SLOT.get(str(o["slot"]), ""), int(o.get("nivel", 1))], 22, GRIS)
	d.position = Vector2(30, 58)
	caja.add_child(d)
	var lb := _etiqueta(_texto_bonos(o.get("bonos", {})), 24, CREMA)
	lb.position = Vector2(30, 92)
	caja.add_child(lb)
	var tit := _etiqueta("Materiales", 24, DORADO)
	tit.position = Vector2(30, 140)
	caja.add_child(tit)
	var receta: Dictionary = o.get("receta", {})
	var y := 178.0
	for m in receta:
		var c := Progresion.cosa(str(m))
		var tiene := progreso.cuantos(str(m))
		var pide := int(receta[m])
		var bm := _boton_material(str(m), str(c.get("nombre", m)), 24, _tinta(Color(str(c.get("color", "#ffffff")))))
		bm.position = Vector2(22, y - 4)
		caja.add_child(bm)
		_medidor(caja,Vector2(tam.x-355,y+15),145,tiene,pide)
		var lc := _etiqueta("%d / %d" % [tiene, pide], 24, VERDE if tiene >= pide else ROJO)
		lc.position = Vector2(tam.x - 190, y)
		lc.size = Vector2(150, 32)
		lc.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		caja.add_child(lc)
		y += 40.0
	var motivo := progreso.motivo_no_forjar(_sel_forja)
	if _forjado == _sel_forja:
		var lf := _etiqueta("¡Forjado! Quedó en tu inventario.", 24, VERDE)
		lf.position = Vector2(30, tam.y - 130)
		caja.add_child(lf)
		if progreso.motivo_no_equipar(_forjado) == "" and _forjado in progreso.inventario:
			var be := _boton("Equipar", 28)
			be.position = Vector2(30, tam.y - 96)
			be.size = Vector2(220, 76)
			be.name = "BotonEquiparForjado"
			be.add_theme_color_override("font_color", TemaUI.texto_principal())
			var id := _forjado
			be.pressed.connect(func() -> void:
				progreso.equipar_objeto(id)
				_forjado = ""
				_redibujar())
			caja.add_child(be)
	var bf := _boton("Forjar", 32)
	bf.position = Vector2(tam.x - 270, tam.y - 100)
	bf.size = Vector2(240, 82)
	bf.name = "BotonForjar"
	bf.disabled = motivo != ""
	bf.add_theme_color_override("font_color", TemaUI.texto_principal())
	bf.pressed.connect(func() -> void:
		var id := _sel_forja
		if progreso.forjar(id):
			Son.ef("botin_legendario" if str(o.get("rareza")) == "legendario" else "botin_epico" if str(o.get("rareza")) == "epico" else "botin_recoger")
			_forjado = id
			_redibujar())
	caja.add_child(bf)
	if motivo != "" and _forjado != _sel_forja:
		var lm := _etiqueta(motivo, 22, ROJO)
		lm.position = Vector2(30, tam.y - 70)
		caja.add_child(lm)


## Ranuras de cartas de la pieza elegida: llenas (tocar = ver y Sacar, que la rompe) y vacías (tocar = cartas de la
## bolsa que caben, tocar una = ponerla).
func _cartas_ficha(caja: Control, tam: Vector2, pieza: String) -> void:
	var y := 214.0
	var t := _etiqueta("Cartas", 24, DORADO)
	t.position = Vector2(30, y + 12)
	caja.add_child(t)
	var cs := Progresion.cartas_de(pieza)
	var n := Progresion.ranuras(pieza)
	var de := str(_sel_objeto.get("de", ""))
	var clave = _sel_objeto.get("slot", "") if de == "equipo" else _sel_objeto.get("indice", -1)
	for i in n:
		var c := Progresion.carta(str(cs[i])) if i < cs.size() else {}
		var b := _boton(str(c.get("nombre", "+  Ranura libre")), 19)
		b.position = Vector2(140 + i * 250, y)
		b.size = Vector2(236, 56)
		b.name = "Ranura_%d" % i
		b.add_theme_stylebox_override("normal", _estilo(1.3 if i == _ranura else 0.9))
		b.add_theme_color_override("font_color", Color(str(c.get("color", "#a8a4ac"))) if not c.is_empty() else GRIS)
		b.pressed.connect(func() -> void:
			_ranura = -1 if _ranura == i else i
			_carta_elegida = ""
			_redibujar())
		caja.add_child(b)
	if _ranura < 0 or _ranura >= n:
		return
	var y2 := y + 70.0
	if _ranura < cs.size():
		var c := Progresion.carta(str(cs[_ranura]))
		var lt := _etiqueta(str(c.get("texto", "")), 22, CREMA)
		lt.position = Vector2(30, y2 + 12)
		lt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		caja.add_child(lt)
		lt.size = Vector2(tam.x - 820, 40)
		var k := _ranura
		var costo := Progresion.costo_sacar_carta(pieza, k)
		var bs := _boton("Sacar (%d oro)" % costo, 20)
		bs.position = Vector2(tam.x - 780, y2)
		bs.size = Vector2(260, 56)
		bs.name = "SacarCarta"
		bs.tooltip_text = "La carta vuelve a tu bolsa"
		bs.disabled = Red.oro < costo or Red.en_batalla
		bs.add_theme_color_override("font_color", DORADO)
		bs.pressed.connect(func() -> void:
			if Red.sacar_carta(de, clave, k):
				_ranura = -1
				_redibujar())
		caja.add_child(bs)
		if Red.oro < costo:
			var lo := _etiqueta("Te falta oro", 18, ROJO)
			lo.position = Vector2(tam.x - 780, y2 + 58)
			caja.add_child(lo)
		return
	# ranura vacía: cartas de la bolsa que caben en esta pieza
	var opciones := []
	for c in Progresion.forja().get("cartas", []):
		if progreso.cuantos(str(c["id"])) > 0 and Progresion.motivo_no_carta(pieza, str(c["id"])) == "":
			opciones.append(c)
	if opciones.is_empty():
		var l := _etiqueta("No tienes cartas que vayan en esta pieza.", 22, GRIS)
		l.position = Vector2(30, y2 + 12)
		caja.add_child(l)
		return
	for i in mini(opciones.size(), 4):   # 4 por ahora (las que más tienes no se ordenan: van por nivel del monstruo)
		var c: Dictionary = opciones[i]
		var b := _boton("%s x%d" % [c["nombre"], progreso.cuantos(str(c["id"]))], 18)
		b.icon = Progresion.icono(str(c["id"]))
		b.expand_icon = true
		b.position = Vector2(30 + i * 260, y2)
		b.size = Vector2(250, 56)
		b.name = "PonerCarta_%d" % i
		b.tooltip_text = str(c.get("texto", ""))
		b.add_theme_color_override("font_color", Color(str(c.get("color", "#ffffff"))))
		var cid := str(c["id"])
		if cid == _carta_elegida:
			b.add_theme_stylebox_override("normal", _estilo(1.35))
		b.pressed.connect(func() -> void:
			_carta_elegida = "" if _carta_elegida == cid else cid
			_redibujar())
		caja.add_child(b)
	var ce := Progresion.carta(_carta_elegida)
	if not ce.is_empty():
		var lt := _etiqueta(str(ce.get("texto", "")), 20, CREMA)
		lt.position = Vector2(1080, y + 2)
		lt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		caja.add_child(lt)
		lt.size = Vector2(tam.x - 1110, 60)
		var bp := _boton("Poner", 22)
		bp.position = Vector2(tam.x - 200, y2)
		bp.size = Vector2(170, 56)
		bp.name = "PonerCarta"
		bp.add_theme_color_override("font_color", DORADO)
		bp.pressed.connect(func() -> void:
			if progreso.poner_carta(de, clave, _carta_elegida):
				_sel_objeto["id"] = progreso._pieza_en(de, clave)
				_ranura = -1
				_carta_elegida = ""
				Son.ef("botin_epico")
				_redibujar())
		caja.add_child(bp)


## Refinar la pieza elegida: botón y lo que cuesta (oro, comunes y, desde +6, una esencia del tramo de la pieza).
func _refinado_ficha(caja: Control, pos: Vector2, pieza: String) -> void:
	var de := str(_sel_objeto.get("de", ""))
	var clave = _sel_objeto.get("slot", "") if de == "equipo" else _sel_objeto.get("indice", -1)
	var actual := Progresion.refinado_de(pieza)
	if actual >= Progresion.refinado_max():
		var lm := _etiqueta("Refinado al máximo (+%d)" % actual, 22, DORADO)
		lm.position = pos + Vector2(0, 20)
		caja.add_child(lm)
		return
	var c := Progresion.costo_refinar(pieza)
	var motivo := progreso.motivo_no_refinar(pieza)
	var sin_oro: bool = Red.oro < int(c["oro"])
	var br := _boton("Refinar a +%d" % (actual + 1), 26)
	br.position = pos
	br.size = Vector2(220, 86)
	br.name = "BotonRefinar"
	br.disabled = motivo != "" or sin_oro or Red.en_batalla
	br.add_theme_color_override("font_color", DORADO)
	br.tooltip_text = "Si falla, la pieza baja un nivel (nunca se rompe)"
	br.pressed.connect(func() -> void:
		if Red.refinar(de, clave):
			_redibujar())
	caja.add_child(br)
	var partes := ["%d oro" % int(c["oro"])]
	for id in c["materiales"]:
		partes.append("%d %s" % [int(c["materiales"][id]), str(Progresion.cosa(str(id)).get("nombre", id))])
	var falta := "Te falta oro" if sin_oro else motivo
	var txt := ", ".join(partes) + "\n" + ("%d%% de éxito" % roundi(float(c["prob"]) * 100.0)) \
			+ ("  ·  " + falta if falta != "" else "")
	var lc := _etiqueta(txt, 17, ROJO if falta != "" else GRIS)
	lc.position = pos + Vector2(232, 0)
	lc.size = Vector2(232, 86)
	lc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lc.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lc.name = "CostoRefinar"
	caja.add_child(lc)


## Nombre de un material que se puede tocar (subrayado): abre "Dónde conseguirlo".
func _boton_material(id: String, nombre: String, tam: int, color: Color) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.text = nombre + "  ⓘ"
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.icon = Progresion.icono(id)
	b.expand_icon = true
	b.add_theme_font_size_override("font_size", tam)
	for estado in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(estado, color if estado == "font_color" else color.lightened(0.3))
	b.size = Vector2(380, 40)
	b.name = "Material_" + id
	b.tooltip_text = "Dónde conseguirlo"
	b.pressed.connect(func() -> void:
		_donde = id
		_donde_pagina = 0
		_redibujar())
	return b


static var _monstruos_cache := []
static var _zonas_cache := {}
static var _puntos_cache := {}


static func _datos_monstruos() -> void:
	if not _monstruos_cache.is_empty():
		return
	var dm = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json"))
	_monstruos_cache = dm.get("monstruos", []) if dm is Dictionary else []
	var di = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mundo/indice.json"))
	if di is Dictionary:
		for z in di.get("zonas", []):
			_zonas_cache[str(z["id"])] = str(z["nombre"])
		for pt in di.get("monstruos", []):
			if not _puntos_cache.has(str(pt["tipo"])):
				_puntos_cache[str(pt["tipo"])] = []
			_puntos_cache[str(pt["tipo"])].append(Vector2(float(pt["x"]), float(pt["z"])))


## Qué monstruos sueltan un material y con qué probabilidad por derrota (las mismas reglas que el botín:
## juego3d/combate/monstruos.gd y forja.json). [{id, nombre, nivel, rango, prob, zonas: [nombres]}], de más a menos.
static func donde_conseguir(id: String) -> Array:
	_datos_monstruos()
	var c := Progresion.cosa(id)
	if c.is_empty() or str(c.get("tipo", "")) != "material":
		return []
	var t := int(c.get("tramo", 0))
	var clase := str(c.get("clase", "comun"))
	var botin: Dictionary = Progresion.forja().get("botin", {})
	var bm: Dictionary = Progresion.forja().get("botin_montura", {})
	var r := []
	for m in _monstruos_cache:
		if (m.get("zonas", []) as Array).is_empty():
			continue
		if clase == "montura":          # material de montura: el minijefe o jefe que lo suelta (en cualquier tramo)
			var suyo := str(bm.get("por_monstruo", {}).get(str(m.get("modelo", m.get("id", ""))), ""))
			if suyo != id:
				continue
		elif Progresion.tramo_de_nivel(int(m.get("nivel", 1))) != t:
			continue
		var b: Dictionary = botin.get(str(m.get("rango", "normal")), botin.get("normal", {}))
		var com := float(b.get("comun", 0.0))
		var extra := float(b.get("comun_extra", 0.0))
		var prob := 0.0
		if id.ends_with("_a"):               # el común sale 60% "a"; el extra, 40% "a"
			prob = 1.0 - (1.0 - com * 0.6) * (1.0 - extra * 0.4)
		elif id.ends_with("_b"):
			prob = 1.0 - (1.0 - com * 0.4) * (1.0 - extra * 0.6)
		elif clase == "esencia":
			prob = float(b.get("esencia", 0.0))
		elif clase == "nucleo":
			prob = float(b.get("nucleo", 0.0))
		elif clase == "montura":
			prob = float(bm.get("prob", {}).get(str(m.get("rango", "normal")), 0.0))
		if prob <= 0.0:
			continue
		var zonas := []
		for z in m.get("zonas", []):
			var nz: String = _zonas_cache.get(str(z), str(z))
			if not nz in zonas:
				zonas.append(nz)
		r.append({"id": str(m["id"]), "nombre": str(m.get("nombre", m["id"])), "nivel": int(m.get("nivel", 1)),
			"rango": str(m.get("rango", "normal")), "prob": prob, "zonas": zonas})
	r.sort_custom(func(a, b): return a["prob"] > b["prob"] if a["prob"] != b["prob"] else a["nivel"] < b["nivel"])
	return r


static func _texto_prob(p: float) -> String:
	if p >= 0.995:
		return "100%"
	if p >= 0.1:
		return "%d%%" % int(round(p * 100))
	if p >= 0.01:
		return "%.1f%%" % (p * 100)
	return "%.2f%%" % (p * 100)


const NOMBRE_RANGO := {"normal": "", "minijefe": " · Minijefe", "jefe": " · Jefe"}
const DONDE_POR_PAGINA := 5


## Ventana "Dónde conseguirlo" sobre la forja.
func _ventana_donde() -> void:
	var c := Progresion.cosa(_donde)
	var lista := donde_conseguir(_donde)
	var fondo := Panel.new()
	fondo.name = "VentanaDonde"
	var est := _estilo(1.5).duplicate()
	if est is StyleBoxFlat:
		(est as StyleBoxFlat).bg_color.a = 1.0          # opaca: que no se lea lo de atrás
	fondo.add_theme_stylebox_override("panel", est)
	fondo.position = Vector2(150, 60)
	fondo.size = Vector2(1260, 720)
	fondo.mouse_filter = MOUSE_FILTER_STOP
	var tapa := ColorRect.new()                  # capa sólida detrás: que no se lea la forja de abajo
	tapa.color = Color("0c1230") if TemaUI.oscuro else Color("ecd6a4")
	tapa.position = fondo.position + Vector2(6, 6)
	tapa.size = fondo.size - Vector2(12, 12)
	tapa.mouse_filter = MOUSE_FILTER_STOP
	_contenido.add_child(tapa)
	_contenido.add_child(fondo)
	var t := _etiqueta("Dónde conseguir: %s" % c.get("nombre", _donde), 30, _tinta(Color(str(c.get("color", "#ffffff")))))
	t.position = Vector2(30, 18)
	fondo.add_child(t)
	var st := _etiqueta("Probabilidad de que caiga al derrotar a cada monstruo (los minijefes y jefes sueltan más de uno).", 19, GRIS)
	st.position = Vector2(30, 64)
	fondo.add_child(st)
	var bc := _boton("Cerrar", 24)
	bc.position = Vector2(fondo.size.x - 200, 16)
	bc.size = Vector2(180, 64)
	bc.name = "CerrarDonde"
	bc.pressed.connect(func() -> void:
		_donde = ""
		_redibujar())
	fondo.add_child(bc)
	if lista.is_empty():
		var l := _etiqueta("Ningún monstruo lo suelta por ahora.", 24, GRIS)
		l.position = Vector2(30, 120)
		fondo.add_child(l)
		return
	var paginas := ceili(lista.size() / float(DONDE_POR_PAGINA))
	_donde_pagina = clampi(_donde_pagina, 0, paginas - 1)
	var y := 108.0
	for i in range(_donde_pagina * DONDE_POR_PAGINA, mini(lista.size(), (_donde_pagina + 1) * DONDE_POR_PAGINA)):
		var m: Dictionary = lista[i]
		var fila := Panel.new()
		fila.add_theme_stylebox_override("panel", _estilo(0.9))
		fila.position = Vector2(24, y)
		fila.size = Vector2(fondo.size.x - 48, 104)
		fila.mouse_filter = MOUSE_FILTER_IGNORE
		fondo.add_child(fila)
		var n := _etiqueta("%s  ·  Nv %d%s" % [m["nombre"], m["nivel"], NOMBRE_RANGO.get(m["rango"], "")], 26,
			DORADO if m["rango"] != "normal" else CREMA)
		n.position = Vector2(20, 10)
		fila.add_child(n)
		var z := _etiqueta("Vive en: " + ", ".join(m["zonas"]), 20, GRIS)
		z.position = Vector2(20, 56)
		z.clip_text = true
		fila.add_child(z)
		z.size = Vector2(fila.size.x - 470, 32)
		var lp := _etiqueta(_texto_prob(float(m["prob"])), 34, VERDE if float(m["prob"]) >= 0.3 else CREMA)
		lp.position = Vector2(fila.size.x - 430, 26)
		lp.size = Vector2(170, 50)
		lp.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		fila.add_child(lp)
		var bm := _boton("Marcar", 22)
		bm.position = Vector2(fila.size.x - 220, 20)
		bm.size = Vector2(196, 64)
		bm.name = "Marcar_" + str(m["id"])
		var mid := str(m["id"])
		bm.disabled = not _puntos_cache.has(mid)
		bm.pressed.connect(func() -> void: _marcar_monstruo(mid, str(m["nombre"])))
		fila.add_child(bm)
		y += 112.0
	if paginas > 1:
		var pag := Control.new()
		fondo.add_child(pag)
		var a := _boton("◀", 24)
		a.position = Vector2(fondo.size.x / 2 - 120, fondo.size.y - 74)
		a.size = Vector2(64, 58)
		a.disabled = _donde_pagina <= 0
		a.pressed.connect(func() -> void:
			_donde_pagina -= 1
			_redibujar())
		fondo.add_child(a)
		var lp := _etiqueta("%d / %d" % [_donde_pagina + 1, paginas], 22, CREMA)
		lp.position = Vector2(fondo.size.x / 2 - 50, fondo.size.y - 62)
		lp.size = Vector2(100, 34)
		lp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		fondo.add_child(lp)
		var b := _boton("▶", 24)
		b.position = Vector2(fondo.size.x / 2 + 56, fondo.size.y - 74)
		b.size = Vector2(64, 58)
		b.disabled = _donde_pagina >= paginas - 1
		b.pressed.connect(func() -> void:
			_donde_pagina += 1
			_redibujar())
		fondo.add_child(b)


## Monstruos de un tramo (los que viven en alguna zona), por nivel y rango: [{id, nombre, nivel, rango, zonas}].
static func monstruos_del_tramo(tramo: int) -> Array:
	_datos_monstruos()
	var orden := ["normal", "minijefe", "jefe"]
	var r := []
	for m in _monstruos_cache:
		if (m.get("zonas", []) as Array).is_empty() or Progresion.tramo_de_nivel(int(m.get("nivel", 1))) != tramo:
			continue
		var zonas := []
		for z in m.get("zonas", []):
			var nz: String = _zonas_cache.get(str(z), str(z))
			if not nz in zonas:
				zonas.append(nz)
		r.append({"id": str(m["id"]), "nombre": str(m.get("nombre", m["id"])), "nivel": int(m.get("nivel", 1)),
			"rango": str(m.get("rango", "normal")), "modelo": str(m.get("modelo", m["id"])), "zonas": zonas})
	r.sort_custom(func(a, b): return a["nivel"] < b["nivel"] if a["nivel"] != b["nivel"] \
			else orden.find(a["rango"]) < orden.find(b["rango"]))
	return r


## Botín de un monstruo por derrota (mismas reglas que juego3d/combate/monstruos.gd): "Común 60% · Esencia 2% ...".
static func texto_botin(m: Dictionary) -> String:
	var f := Progresion.forja()
	var rango := str(m.get("rango", "normal"))
	var b: Dictionary = f.get("botin", {}).get(rango, f.get("botin", {}).get("normal", {}))
	var u: Dictionary = f.get("botin_usables", {}).get(rango, {})
	var partes := []
	var com := float(b.get("comun", 0.0))
	var extra := float(b.get("comun_extra", 0.0))
	if com > 0.0 or extra > 0.0:
		partes.append("Comunes %s" % _texto_prob(1.0 - (1.0 - com) * (1.0 - extra)))
	for par in [["esencia", "Esencia"], ["nucleo", "Núcleo"]]:
		if float(b.get(par[0], 0.0)) > 0.0:
			partes.append("%s %s" % [par[1], _texto_prob(float(b[par[0]]))])
	for par in [["pocion", "Poción"], ["pergamino", "Pergamino"]]:
		if float(u.get(par[0], 0.0)) > 0.0:
			partes.append("%s %s" % [par[1], _texto_prob(float(u[par[0]]))])
	var bm: Dictionary = f.get("botin_montura", {})
	var mat := str(bm.get("por_monstruo", {}).get(str(m.get("modelo", m.get("id", ""))), ""))
	if mat != "" and float(bm.get("prob", {}).get(rango, 0.0)) > 0.0:
		partes.append("%s %s" % [str(Progresion.cosa(mat).get("nombre", mat)), _texto_prob(float(bm["prob"][rango]))])
	return "  ·  ".join(partes)


const LIBRO_POR_PAGINA := 5


## Ventana "Libro de monstruos" sobre la forja: los monstruos del tramo mostrado, qué sueltan por derrota y cómo va
## la barra de su carta (al llenarse, la carta es tuya).
func _ventana_libro() -> void:
	var lista := monstruos_del_tramo(_tramo)
	var fondo := Panel.new()
	fondo.name = "VentanaLibro"
	var est := _estilo(1.5).duplicate()
	if est is StyleBoxFlat:
		(est as StyleBoxFlat).bg_color.a = 1.0
	fondo.add_theme_stylebox_override("panel", est)
	fondo.position = Vector2(150, 60)
	fondo.size = Vector2(1260, 720)
	fondo.mouse_filter = MOUSE_FILTER_STOP
	var tapa := ColorRect.new()
	tapa.color = Color("0c1230") if TemaUI.oscuro else Color("ecd6a4")
	tapa.position = fondo.position + Vector2(6, 6)
	tapa.size = fondo.size - Vector2(12, 12)
	tapa.mouse_filter = MOUSE_FILTER_STOP
	_contenido.add_child(tapa)
	_contenido.add_child(fondo)
	var tramos: Array = Progresion.forja().get("tramos", [])
	var nombre_tramo := ""
	for tr in tramos:
		if int(tr["tramo"]) == _tramo:
			nombre_tramo = "%s %d–%d" % [tr["nombre"], int(tr["desde"]), int(tr["hasta"])]
	var t := _etiqueta("Libro de monstruos: %s" % nombre_tramo, 30, DORADO)
	t.position = Vector2(30, 18)
	fondo.add_child(t)
	var st := _etiqueta("Lo que suelta cada uno por derrota. La carta sale al %s o al llenar su barra." \
			% _texto_prob(float(Progresion.forja().get("prob_carta", 0.0001))), 19, GRIS)
	st.position = Vector2(30, 64)
	fondo.add_child(st)
	var bc := _boton("Cerrar", 24)
	bc.position = Vector2(fondo.size.x - 200, 16)
	bc.size = Vector2(180, 64)
	bc.name = "CerrarLibro"
	bc.pressed.connect(func() -> void:
		_libro = false
		_redibujar())
	fondo.add_child(bc)
	if lista.is_empty():
		var l := _etiqueta("No hay monstruos en este tramo por ahora.", 24, GRIS)
		l.position = Vector2(30, 120)
		fondo.add_child(l)
		return
	var paginas := ceili(lista.size() / float(LIBRO_POR_PAGINA))
	_libro_pagina = clampi(_libro_pagina, 0, paginas - 1)
	var y := 104.0
	for i in range(_libro_pagina * LIBRO_POR_PAGINA, mini(lista.size(), (_libro_pagina + 1) * LIBRO_POR_PAGINA)):
		var m: Dictionary = lista[i]
		var fila := Panel.new()
		fila.add_theme_stylebox_override("panel", _estilo(0.9))
		fila.position = Vector2(24, y)
		fila.size = Vector2(fondo.size.x - 48, 100)
		fila.mouse_filter = MOUSE_FILTER_IGNORE
		fila.name = "Libro_" + str(m["id"])
		fondo.add_child(fila)
		var n := _etiqueta("%s  ·  Nv %d%s" % [m["nombre"], m["nivel"], NOMBRE_RANGO.get(m["rango"], "")], 24,
			DORADO if m["rango"] != "normal" else CREMA)
		n.position = Vector2(18, 4)
		fila.add_child(n)
		var lb := _etiqueta(texto_botin(m), 18, CREMA)
		lb.position = Vector2(18, 38)
		lb.clip_text = true
		fila.add_child(lb)
		lb.size = Vector2(fila.size.x - 470, 28)
		var z := _etiqueta("Vive en: " + ", ".join(m["zonas"]), 17, GRIS)
		z.position = Vector2(18, 68)
		z.clip_text = true
		fila.add_child(z)
		z.size = Vector2(fila.size.x - 470, 26)
		# carta y barra
		var cid := "carta_" + str(m["id"])
		var c := Progresion.carta(cid)
		var mid := str(m["id"])
		if not c.is_empty():
			var total := Progresion.derrotas_barra(str(m["rango"]))
			var avance := progreso.barra(mid)
			var lc := _etiqueta(str(c.get("nombre", cid)), 18, _tinta(Color(str(c.get("color", "#ffffff")))))
			lc.position = Vector2(fila.size.x - 440, 4)
			lc.size = Vector2(210, 26)
			lc.clip_text = true
			lc.tooltip_text = str(c.get("texto", ""))
			fila.add_child(lc)
			var lpct := _etiqueta("Barra %d%%" % int(floor(avance * 100.0)), 18, VERDE if avance >= 0.75 else GRIS)
			lpct.position = Vector2(fila.size.x - 440, 30)
			fila.add_child(lpct)
			_medidor(fila, Vector2(fila.size.x - 440, 60), 210, int(round(avance * total)), total)
			var lt := _etiqueta("de %d derrotas" % total, 15, GRIS)
			lt.position = Vector2(fila.size.x - 440, 70)
			fila.add_child(lt)
		var bm := _boton("Marcar", 22)
		bm.position = Vector2(fila.size.x - 210, 18)
		bm.size = Vector2(186, 64)
		bm.name = "MarcarLibro_" + mid
		bm.disabled = not _puntos_cache.has(mid)
		bm.pressed.connect(func() -> void:
			_libro = false
			_marcar_monstruo(mid, str(m["nombre"])))
		fila.add_child(bm)
		y += 106.0
	if paginas > 1:
		var a := _boton("◀", 24)
		a.position = Vector2(fondo.size.x / 2 - 120, fondo.size.y - 70)
		a.size = Vector2(64, 56)
		a.name = "LibroAnterior"
		a.disabled = _libro_pagina <= 0
		a.pressed.connect(func() -> void:
			_libro_pagina -= 1
			_redibujar())
		fondo.add_child(a)
		var lp := _etiqueta("%d / %d" % [_libro_pagina + 1, paginas], 22, CREMA)
		lp.position = Vector2(fondo.size.x / 2 - 50, fondo.size.y - 58)
		lp.size = Vector2(100, 34)
		lp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		fondo.add_child(lp)
		var b := _boton("▶", 24)
		b.position = Vector2(fondo.size.x / 2 + 56, fondo.size.y - 70)
		b.size = Vector2(64, 56)
		b.name = "LibroSiguiente"
		b.disabled = _libro_pagina >= paginas - 1
		b.pressed.connect(func() -> void:
			_libro_pagina += 1
			_redibujar())
		fondo.add_child(b)


## Pone el marcador del mapa en el punto de aparición de ese monstruo más cercano al jugador y cierra el panel.
func _marcar_monstruo(id: String, nombre: String) -> void:
	var hud := get_parent()
	while hud != null and not hud.has_method("poner_marcador"):
		hud = hud.get_parent()
	if hud == null:
		return
	var yo := Vector2.ZERO
	var j = hud.get("_jugador_mapa")
	if j != null and is_instance_valid(j):
		yo = Vector2(j.global_position.x, j.global_position.z)
	var mejor := Vector2.ZERO
	var dist := INF
	for p in _puntos_cache.get(id, []):
		var d: float = (p as Vector2).distance_squared_to(yo)
		if d < dist:
			dist = d
			mejor = p
	if dist == INF:
		return
	hud.poner_marcador(Vector2(floorf(mejor.x), floorf(mejor.y)))
	if hud.has_method("avisar_botin"):
		hud.avisar_botin("Marcado en el mapa: %s (%d bloques)" % [nombre, int(sqrt(dist))], Color(1.0, 0.85, 0.35))
	Son.ef("ui_confirmar")
	_donde = ""
	cerrar_panel()


## Bolsa: los 4 materiales del tramo mostrado y los usables que tiene (con Usar).
func _bolsa(pos: Vector2, tam: Vector2) -> void:
	var t := _etiqueta("Bolsa", 24, DORADO)
	t.position = pos + Vector2(0, 46)
	_contenido.add_child(t)
	var cosas := []
	for c in Progresion.forja().get("materiales", []):
		if int(c["tramo"]) == _tramo:
			cosas.append(c)
	for c in Progresion.forja().get("usables", []):
		if progreso.cuantos(str(c["id"])) > 0:
			cosas.append(c)
	var x := pos.x + 100
	for c in cosas:
		if x + 170 > pos.x + tam.x:
			break
		var id := str(c["id"])
		var caja := Panel.new()
		caja.add_theme_stylebox_override("panel", _estilo(0.95))
		caja.position = Vector2(x, pos.y)
		caja.size = Vector2(170, tam.y)
		caja.mouse_filter = MOUSE_FILTER_IGNORE
		caja.name = "Bolsa_" + id
		_contenido.add_child(caja)
		if str(c.get("tipo", "")) == "material":           # tocar el material: dónde conseguirlo
			var toque := Button.new()
			toque.flat = true
			toque.focus_mode = Control.FOCUS_NONE
			toque.position = Vector2.ZERO
			toque.size = Vector2(170, 90)
			toque.name = "Donde_" + id
			toque.tooltip_text = "Dónde conseguirlo"
			toque.pressed.connect(func() -> void:
				_donde = id
				_donde_pagina = 0
				_redibujar())
			caja.add_child(toque)
		var ic := _icono_en(caja, id, Vector2(6, 8), 62)
		var ln := _etiqueta(str(c["nombre"]), 16, _tinta(Color(str(c.get("color", "#ffffff")))))
		ln.position = Vector2(4 + ic, 6)
		ln.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ln.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caja.add_child(ln)
		ln.size = Vector2(162 - ic, 48)
		var lc := _etiqueta("x%d" % progreso.cuantos(id), 24, CREMA if progreso.cuantos(id) > 0 else GRIS)
		lc.position = Vector2(4 + ic, 50)
		lc.size = Vector2(162 - ic, 32)
		lc.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caja.add_child(lc)
		if str(c.get("tipo", "")) == "usable":
			var bu := _boton("Usar", 20)
			bu.position = Vector2(30, tam.y - 50)
			bu.size = Vector2(110, 44)
			bu.name = "Usar_" + id
			bu.pressed.connect(func() -> void:
				get_tree().call_group("usar_cosa", "usar_cosa", id)
				if str(c.get("efecto", "")) == "regreso":
					cerrar_panel()
				else:
					_redibujar())
			caja.add_child(bu)
		x += 180


static func _texto_bonos(b: Dictionary) -> String:
	var partes := []
	for s in Progresion.STATS:
		if int(b.get(s, 0)) != 0:
			partes.append("%+d %s" % [int(b[s]), Progresion.NOMBRE_STAT[s]])
	return "   ".join(partes)


func _process(delta: float) -> void:
	if _pestana == 2 and is_instance_valid(_visor_modelo):
		_pausa_giro = maxf(0.0, _pausa_giro - delta)
		if _pausa_giro == 0.0 and not _arrastrando:
			_angulo_equipo += delta * 0.36
		_visor_modelo.rotation.y = _angulo_equipo
	if _pestana == 6:                         # el mercado se refresca cada 10 s (menos mientras se escribe el precio)
		_t_mercado += delta
		if _t_mercado >= 10.0 and not (is_instance_valid(_precio_edit) and _precio_edit.has_focus()):
			_t_mercado = 0.0
			Red.mercado_ver()


# ------------------------------------------------------------------ piezas

## 6.0 -> "6", 2.5 -> "2,5"
static func _numero(x: float) -> String:
	return str(int(x)) if is_equal_approx(x, roundf(x)) else str(x).replace(".", ",")


## Color de un material / tramo hecho legible sobre la piel: más claro en oscuro, mezclado con la tinta en pergamino.
static func _tinta(c: Color) -> Color:
	return c.lerp(Color.WHITE, 0.35) if TemaUI.oscuro else c.lerp(TemaUI.texto(), 0.5)


func _estilo(brillo: float) -> StyleBox:
	return TemaUI.caja(brillo)


## Botones que hacen la acción principal de su ficha: van con el color fuerte de la piel.
const PRINCIPALES := ["Equipar", "Forjar", "Crear", "Elegir", "Llevar", "Publicar", "Poner", "Usar", "Desbloquear", "Entrar a la cola"]

func _boton(t: String, tam: int) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	var principal := t in PRINCIPALES or t.begins_with("Mejorar") or t.begins_with("Equipar ")
	if principal:
		b.add_theme_stylebox_override("normal", TemaUI.caja_principal(false))
		b.add_theme_stylebox_override("hover", TemaUI.caja_principal(true))
		b.add_theme_stylebox_override("pressed", TemaUI.caja_principal(false))
		b.add_theme_stylebox_override("disabled", _estilo(0.6))
		b.add_theme_color_override("font_color", TemaUI.texto_principal())
		b.add_theme_color_override("font_hover_color", TemaUI.texto_principal())
		b.add_theme_color_override("font_pressed_color", TemaUI.texto_principal())
	else:
		b.add_theme_stylebox_override("normal", _estilo(1.0))
		b.add_theme_stylebox_override("hover", _estilo(1.25))
		b.add_theme_stylebox_override("pressed", _estilo(0.8))
		b.add_theme_stylebox_override("disabled", _estilo(0.6))
		b.add_theme_color_override("font_color", CREMA)
		b.add_theme_color_override("font_hover_color", TemaUI.acento2())
		b.add_theme_color_override("font_pressed_color", DORADO)
	b.add_theme_color_override("font_disabled_color", GRIS)
	b.add_theme_font_override("font", TemaUI.fuente_boton())
	b.add_theme_font_size_override("font_size", tam)
	_animar_encima(b)
	return b


## Al pasar el mouse el control crece un poco; al salir vuelve.
func _animar_encima(c: Control) -> void:
	c.resized.connect(func() -> void: c.pivot_offset = c.size / 2.0)
	c.mouse_entered.connect(func() -> void:
		if not c.is_inside_tree():
			return
		c.pivot_offset = c.size / 2.0
		c.create_tween().tween_property(c, "scale", Vector2(1.04, 1.04), 0.1))
	c.mouse_exited.connect(func() -> void:
		if c.is_inside_tree():
			c.create_tween().tween_property(c, "scale", Vector2.ONE, 0.12))


func _boton_textura(tex: Texture2D, tam: Vector2) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = tex
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.size = tam
	b.focus_mode = Control.FOCUS_NONE
	return b


## Pone el ícono de una cosa (Progresion.icono) en `padre`; devuelve cuánto ancho ocupó (0 si no hay ícono).
func _icono_en(padre: Control, id: String, pos: Vector2, lado: float) -> float:
	var t := Progresion.icono(id)
	if t == null:
		return 0.0
	var r := TextureRect.new()
	r.texture = t
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.position = pos
	r.size = Vector2(lado, lado)
	r.mouse_filter = MOUSE_FILTER_IGNORE
	r.name = "Icono"
	padre.add_child(r)
	return lado + 8.0


## Etiqueta de varias líneas que no se sale de `ancho` (el corte de línea va antes del tamaño: si no, el Label
## se estira al ancho de todo el texto en una línea).
func _texto_largo(t: String, tam: int, color: Color, ancho: float) -> Label:
	var l := _etiqueta(t, tam, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size = Vector2(ancho, 0)
	l.custom_minimum_size = Vector2(ancho, 0)
	return l


## Oro del personaje bien visible: moneda y cifra en una cápsula.
func _insignia_oro(pos: Vector2, ancho := 150.0) -> Control:
	var caja := Panel.new()
	var e := StyleBoxFlat.new()
	e.bg_color = Color(0.13, 0.1, 0.06, 0.92) if not TemaUI.oscuro else Color(0.05, 0.08, 0.16, 0.92)
	e.set_corner_radius_all(26)
	e.set_border_width_all(3)
	e.border_color = Color("e8b84a")
	caja.add_theme_stylebox_override("panel", e)
	caja.position = pos
	caja.size = Vector2(ancho, 52)
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	caja.name = "Oro"
	caja.tooltip_text = "Tu oro"
	var ic := TextureRect.new()
	ic.texture = load("res://arte/hud/icono_moneda.png")
	ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.position = Vector2(8, 6)
	ic.size = Vector2(40, 40)
	ic.mouse_filter = MOUSE_FILTER_IGNORE
	caja.add_child(ic)
	var l := _etiqueta(str(Red.oro), 30, Color("ffd970"))
	l.position = Vector2(52, 0)
	l.size = Vector2(ancho - 62, 52)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(l)
	return caja


func _etiqueta(t: String, tam: int, color: Color = CREMA) -> Label:
	var l := Label.new()
	l.text = t
	var ls := LabelSettings.new()
	ls.font_size = tam
	ls.font_color = color
	ls.outline_size = TemaUI.grosor_contorno(tam)
	ls.outline_color = OSCURO
	ls.font = TemaUI.fuente_titulo() if tam >= 30 else TemaUI.fuente_texto()
	l.label_settings = ls
	l.mouse_filter = MOUSE_FILTER_IGNORE
	return l


## Líneas del árbol entre nodos de una rama: doradas si el de abajo está desbloqueado, grises si no.
class _Lineas extends Control:
	var tramos: Array = []

	func _draw() -> void:
		for t in tramos:
			var c: Color = TemaUI.acento() if t[2] else Color(0.36, 0.34, 0.4)
			draw_line(t[0], t[1], TemaUI.trazo(), 12.0)
			draw_line(t[0], t[1], c, 6.0)


## Borde dorado del slot donde está la habilidad elegida.
class _Borde extends Control:
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, TemaUI.trazo(), false, 8.0)
		draw_rect(r.grow(-2), TemaUI.acento(), false, 4.0)


## Rango de una habilidad: 3 puntitos, llenos hasta el rango.
class _Puntitos extends Control:
	var rango := 0

	func _draw() -> void:
		for i in Progresion.RANGO_MAX:
			var c := Vector2(10 + i * 26, 10)
			draw_circle(c, 10, TemaUI.trazo())
			draw_circle(c, 7, TemaUI.acento() if i < rango else Color(0.3, 0.28, 0.34))
