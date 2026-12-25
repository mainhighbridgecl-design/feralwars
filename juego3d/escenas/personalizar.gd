extends Control
## Personalizar al personaje al crearlo: el gato vivo, en grande y girando, y al lado lo que se le puede cambiar (Vivo.RASGOS): color del pelaje, color de
## las rayas, modelo de las rayas y color de ojos. Nada de esto toca la raza, la clase ni las habilidades: solo cómo se ve.
##
## La abre entrada.gd, que le presta sus botones y letras (casa). Es la misma pantalla en PC y en celular: todo se toca con el dedo y nada depende de pasar el
## mouse por encima. Las opciones salen de datos.json de cada raza (Vivo.tonos): si se suma un color, aparece solo.
##
##     var p := Personalizar.new()
##     p.abrir(self, "gato_maine_coon", "macho", {"ojos": 0, "boca": 0, "tonos": [0, 0, 0, 0]})
##     p.listo.connect(func(t): tonos = t)

signal listo(tonos: Array)

const Razas := preload("res://juego3d/jugador/razas.gd")
const Son := preload("res://juego3d/audio/son.gd")

const TITULOS := ["Pelaje", "Rayas", "Modelo", "Ojos"]
const QUE_ES := ["Color del pelaje", "Color de las rayas", "Modelo de las rayas", "Color de los ojos"]
const TAM := Vector2(1640, 940)
const ESCENARIO := Rect2(36, 104, 748, 796)
const DERECHA := Rect2(822, 190, 782, 590)       # la grilla de muestras
const PASO := 12.0
const DORADO := Color(1.0, 0.78, 0.32)
const PARA_VER := 1.0 / 0.774                    # los colores de datos.json ya vienen oscurecidos por el material del pelo: así se ven en la muestra como en el sol
## Dónde se para la cámara en cada pestaña: a qué altura mira, a qué distancia, y hacia dónde queda el gato (radianes; null = da la vuelta).
const MINI_GIRO := -1.05                         # las fotos chicas: de medio lado, para que se vean la cara, el costado y la cola…
const MINI_VE := Vector3(0.18, 0.96, 2.12)       # …y qué encuadran: centro (x, y) y alto, en bloques
const CAMARA := [[1.03, 6.35, null], [1.03, 6.35, null], [1.03, 6.35, null], [1.68, 3.0, -0.18]]

var tonos := [0, 0, 0, 0]
var casa: Control                                # entrada.gd
var raza := ""
var sexo := "macho"
var cara := {}
var vivo: Node3D

var _hay := {}                                   # lo que se puede elegir
var _pestana := 0
var _botones: Array[Button] = []
var _grilla: Control
var _que: Label
var _cual: Label
var _nota: Label
var _pivote: Node3D
var _cam: Camera3D
var _giro := 0.5
var _suelto := 99.0                              # segundos desde que dejaron de girarlo con el dedo
var _agarrado := false
var _reloj := 0.0
var _mira := 1.03
var _lejos := 7.2
var _minis: Array[SubViewport] = []              # una foto por modelo de rayas…
var _mini: Node3D                                # …todas del mismo gato, quieto, al que se le va cambiando el modelo
var _tanda := 0
var _foto: TextureRect                           # lo que se veía atrás al abrirla
var _cerrando := false


func abrir(quien: Control, r: String, s: String, c: Dictionary) -> void:
	casa = quien
	raza = r
	sexo = s
	cara = Razas.cara_de(c)
	tonos = (cara["tonos"] as Array).duplicate()
	_hay = Razas.Vivo.tonos(raza, sexo)
	casa.add_child(self)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_foto_de_atras()
	var velo := ColorRect.new()
	velo.color = Color(0.03, 0.02, 0.07, 0.90)
	velo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	velo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(velo)
	var placa: Panel = casa._panel(TAM, 0.0)
	add_child(placa)
	var titulo: Label = casa._etiqueta("Personaliza a tu %s" % Razas.nombre(raza), 40)
	titulo.position = Vector2(52, 34)
	placa.add_child(titulo)
	_armar_escenario(placa)
	_armar_derecha(placa)
	_elegir_pestana(0, false)
	_pintar(false)
	modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 1.0, 0.18)
	tw.tween_callback(_descansa_el_mundo.bind(true))
	Son.ef("ui_abrir")
	await get_tree().create_timer(0.5).timeout
	if is_instance_valid(vivo):
		vivo.emocion("Saludo")


## El mundo de la entrada casi no se ve detrás del velo: queda una foto suya, y mientras tanto no se lo sigue dibujando (en el celular es lo que más cuesta).
func _foto_de_atras() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var im := get_viewport().get_texture().get_image()
	if im == null or im.is_empty():
		return
	_foto = TextureRect.new()
	_foto.texture = ImageTexture.create_from_image(im)
	_foto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_foto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_foto)
	_foto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _descansa_el_mundo(si: bool) -> void:
	if is_inside_tree() and (not si or (_foto != null and not _cerrando)):
		get_viewport().disable_3d = si


func _exit_tree() -> void:
	_descansa_el_mundo(false)


# ------------------------------------------------------------------ el gato, en su tarima

func _armar_escenario(placa: Control) -> void:
	var fondo := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.52, 0.40, 0.66, 0.95))
	g.set_color(1, Color(0.10, 0.08, 0.19, 0.0))
	g.add_point(0.45, Color(0.30, 0.22, 0.44, 0.80))
	var tx := GradientTexture2D.new()
	tx.gradient = g
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.46)
	tx.fill_to = Vector2(0.5, 1.0)
	fondo.texture = tx
	fondo.position = ESCENARIO.position
	fondo.size = ESCENARIO.size
	fondo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	placa.add_child(fondo)
	var marco := SubViewportContainer.new()
	marco.stretch = true
	marco.position = ESCENARIO.position
	marco.size = ESCENARIO.size
	marco.mouse_filter = Control.MOUSE_FILTER_STOP
	marco.mouse_default_cursor_shape = Control.CURSOR_DRAG
	marco.gui_input.connect(_girar)
	placa.add_child(marco)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	marco.add_child(vp)
	_luces(vp, true)
	_cam = Camera3D.new()
	_cam.fov = 26.0
	vp.add_child(_cam)
	_pivote = Node3D.new()
	vp.add_child(_pivote)
	_pivote.add_child(_tarima())
	var cuadros := Razas.cargar_modelos_equipo(raza, _pivote, {}, null, sexo, cara)      # sin nada puesto: así empieza a jugar
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	vivo = Razas.Vivo.de(cuadros)
	var pista: Label = casa._etiqueta("Arrástralo para girarlo", 23)
	pista.label_settings.font_color = Color(1, 0.95, 0.85, 0.6)
	pista.position = Vector2(54, 88)
	placa.add_child(pista)
	_mover_camara(1.0)


## Luz tibia de un lado (giro), azulada del otro y una de atrás que le dibuja el borde del pelo.
func _luces(vp: SubViewport, sombra: bool, giro := 0.62) -> void:
	for d in [[Vector3(-0.72, giro, 0), Color(1.0, 0.92, 0.80), 0.80, sombra], [Vector3(-0.25, -0.95, 0), Color(0.66, 0.76, 1.0), 0.38, false], [Vector3(-0.35, 2.75, 0), Color(1.0, 0.86, 0.62), 0.55, false]]:
		var l := DirectionalLight3D.new()
		l.rotation = d[0]
		l.light_color = d[1]
		l.light_energy = d[2]
		l.shadow_enabled = d[3]
		l.directional_shadow_max_distance = 12.0
		vp.add_child(l)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.72, 0.72, 0.86)
	amb.environment.ambient_light_energy = 0.50
	vp.add_child(amb)


## Una tarima de piedra de doce lados con filo de oro, de caras planas como todo lo demás.
func _tarima() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 12
	var perfil := [[0.92, -0.20, Color(0.13, 0.11, 0.21)], [0.92, -0.13, Color(0.19, 0.16, 0.29)], [1.02, -0.13, Color(0.42, 0.27, 0.09)], [1.02, -0.06, Color(0.60, 0.41, 0.14)],
			[0.94, -0.06, Color(0.52, 0.35, 0.12)], [0.90, 0.0, Color(0.27, 0.23, 0.39)], [0.0, 0.0, Color(0.25, 0.22, 0.37)]]
	for i in perfil.size() - 1:
		for k in n:
			var a := TAU * k / n
			var b := TAU * (k + 1) / n
			var r0: float = perfil[i][0]
			var r1: float = perfil[i + 1][0]
			var p := [Vector3(cos(a) * r0, perfil[i][1], sin(a) * r0), Vector3(cos(b) * r0, perfil[i][1], sin(b) * r0),
					Vector3(cos(b) * r1, perfil[i + 1][1], sin(b) * r1), Vector3(cos(a) * r1, perfil[i + 1][1], sin(a) * r1)]
			var c: Color = perfil[i + 1][2]
			c = c.darkened(0.10 * float((k * 7) % 3) / 2.0)
			for t in [[0, 1, 2], [0, 2, 3]]:
				var nor: Vector3 = ((p[t[2]] as Vector3) - p[t[0]]).cross((p[t[1]] as Vector3) - p[t[0]])
				if nor.length_squared() < 1e-9:
					continue
				for q in t:
					st.set_normal(nor.normalized())
					st.set_color(c)
					st.add_vertex(p[q])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.9
	mi.material_override = m
	return mi


func _girar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_agarrado = e.pressed
	elif e is InputEventMouseMotion and _agarrado:        # el dedo también llega como mouse (emulate_mouse_from_touch)
		_giro += e.relative.x * 0.011
		_suelto = 0.0


func _process(delta: float) -> void:
	_reloj += delta
	_suelto += 0.0 if _agarrado else delta
	var fijo = CAMARA[_pestana][2]
	if _suelto > (2.5 if fijo == null else 1.4):
		if fijo == null:
			_giro += delta * 0.42
		else:                                             # de frente, meciéndose apenas
			_giro = lerp_angle(_giro, float(fijo) + 0.22 * sin(_reloj * 0.7), 1.0 - exp(-5.0 * delta))
	_mover_camara(1.0 - exp(-6.0 * delta))


func _mover_camara(k: float) -> void:
	var c: Array = CAMARA[_pestana]
	_mira = lerpf(_mira, c[0], k)
	_lejos = lerpf(_lejos, c[1], k)
	_pivote.rotation.y = _giro
	_cam.position = Vector3(0, _mira + _lejos * 0.07, _lejos)
	_cam.look_at(Vector3(0, _mira, 0))


# ------------------------------------------------------------------ lo que se elige

func _armar_derecha(placa: Control) -> void:
	var ancho := (DERECHA.size.x - 3 * PASO) / 4.0
	for i in TITULOS.size():
		var b := Pestana.new()
		b.text = TITULOS[i]
		b.clase = i
		b.focus_mode = Control.FOCUS_NONE
		b.position = Vector2(DERECHA.position.x + i * (ancho + PASO), 34)
		b.size = Vector2(ancho, 82)
		b.alignment = HORIZONTAL_ALIGNMENT_RIGHT
		b.add_theme_font_size_override("font_size", 27)
		b.add_theme_font_override("font", casa._negrita)
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		b.pressed.connect(func() -> void:
			Son.ef("ui_clic")
			_elegir_pestana(i))
		placa.add_child(b)
		_botones.append(b)
	_que = casa._etiqueta("", 28)
	_que.position = Vector2(DERECHA.position.x + 4, 136)
	placa.add_child(_que)
	_cual = casa._etiqueta("", 30)
	_cual.label_settings.font_color = DORADO
	_cual.position = Vector2(DERECHA.position.x, 134)
	_cual.size = Vector2(DERECHA.size.x - 4, 40)
	_cual.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	placa.add_child(_cual)
	_grilla = Control.new()
	_grilla.position = DERECHA.position
	_grilla.size = DERECHA.size
	placa.add_child(_grilla)
	_nota = casa._etiqueta("", 22)
	_nota.label_settings.font_color = Color(1, 0.95, 0.85, 0.75)
	_nota.position = Vector2(DERECHA.position.x + 4, DERECHA.end.y + 2)
	placa.add_child(_nota)
	var x := DERECHA.position.x
	for d in [["Al azar", "azul", 236.0, _al_azar], ["El de siempre", "oscuro", 250.0, _el_de_siempre], ["Listo", "dorado", 272.0, _terminar]]:
		var b: Button = casa._boton(d[0], d[1])
		b.custom_minimum_size = Vector2.ZERO
		b.position = Vector2(x, 822)
		b.size = Vector2(d[2], 78)
		b.pressed.connect(d[3])
		placa.add_child(b)
		x += float(d[2]) + PASO


func _elegir_pestana(i: int, suena := true) -> void:
	_pestana = i
	if suena:
		_suelto = 99.0
	for h in _grilla.get_children():
		_grilla.remove_child(h)
		h.queue_free()
	var clave: String = Razas.Vivo.RASGOS[i]
	var lista: Array = _hay.get(clave, [])
	var cols := 5 if i == 2 else 4
	var filas := 2 if i == 2 else 3
	var celda := Vector2((DERECHA.size.x - (cols - 1) * PASO) / cols, (DERECHA.size.y - (filas - 1) * PASO) / filas)
	if i == 2 and _minis.is_empty():
		_armar_minis(lista.size(), Vector2i(int(celda.x) - 8, int(celda.y) - 48))
	for k in lista.size():
		var m := Muestra.new()
		m.clase = i
		m.nombre = str(lista[k]["n"])
		m.position = Vector2(k % cols, k / cols) * (celda + Vector2(PASO, PASO))
		m.size = celda
		m.fuente = casa._negrita
		if i == 2:
			m.dibujo = _minis[k].get_texture()
		m.pressed.connect(func() -> void: elegir(i, k))
		_grilla.add_child(m)
	_poner_al_dia()


## Elige la opción n del rasgo i (el orden de Vivo.RASGOS).
func elegir(i: int, n: int) -> void:
	Son.ef("ui_clic")
	if tonos[i] == n:
		return
	tonos[i] = n
	_pintar(true)


func _al_azar() -> void:
	var antes := tonos.duplicate()
	while tonos == antes or _se_pierde():
		for i in tonos.size():
			tonos[i] = randi() % (_hay[Razas.Vivo.RASGOS[i]] as Array).size()
	Son.ef("ui_punto")
	_pintar(true)


## Rayas que casi no se distinguen del pelaje: al azar no salen (a mano, el que quiera).
func _se_pierde() -> bool:
	var a := _color(_hay["pelaje"][tonos[0]]["muestra"])
	var b := _color(_hay["raya"][tonos[1]]["muestra"])
	return absf(a.get_luminance() - b.get_luminance()) + 0.6 * absf(a.h - b.h) < 0.16


func _el_de_siempre() -> void:
	Son.ef("ui_clic")
	tonos = [0, 0, 0, 0]
	_pintar(true)


func _terminar() -> void:
	if _cerrando:
		return
	_cerrando = true
	_descansa_el_mundo(false)
	Son.ef("ui_confirmar")
	listo.emit(tonos.duplicate())
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.14)
	tw.tween_callback(queue_free)


func _pintar(brilla: bool) -> void:
	if vivo != null:
		vivo.pintar(tonos.duplicate(), brilla)
	_poner_al_dia()


## Las marcas de lo elegido, los nombres y las muestras que dependen de lo demás (las rayas se muestran sobre el pelaje que tiene puesto).
func _poner_al_dia() -> void:
	var lista: Array = _hay.get(Razas.Vivo.RASGOS[_pestana], [])
	_que.text = QUE_ES[_pestana]
	_cual.text = str(lista[tonos[_pestana]]["n"]) if tonos[_pestana] < lista.size() else ""
	var pelo: Array = _hay["pelaje"][tonos[0]]["c"]
	var raya: Array = _hay["raya"][tonos[1]]["c"]
	var ojo: Array = _hay["ojo"][tonos[3]]["c"]
	var liso: bool = str(_hay["dibujo"][tonos[2]]["n"]) == "Liso"
	for k in _grilla.get_child_count():
		var m: Muestra = _grilla.get_child(k)
		m.elegida = k == tonos[_pestana]
		match _pestana:
			0:
				m.a = _colores(lista[k]["c"], 1, 3)
				m.b = m.a if liso else _colores(raya, 0, 3)
			1:
				m.a = _colores(pelo, 1, 3)
				m.b = _colores(lista[k]["c"], 0, 3)
			3:
				m.a = _colores(lista[k]["c"], 0, 6, 1.0)
		m.queue_redraw()
	for i in _botones.size():
		var p: Pestana = _botones[i]
		p.a = [_colores(pelo, 1, 3), _colores(pelo, 1, 3), [], _colores(ojo, 0, 6, 1.0)][i]
		p.b = [_colores(pelo, 1, 3) if liso else _colores(raya, 0, 3), _colores(raya, 0, 3), [], []][i]
		p.activa = i == _pestana
		p.vestir(casa)
	_nota.text = "Con el modelo Liso no se ven las rayas: elige otro en «Modelo»." if _pestana == 1 and liso else ""
	if _pestana == 2:
		_sacar_minis()


static func _color(c: Array, k := 1.0) -> Color:
	return Color(minf(1.0, c[0] * k), minf(1.0, c[1] * k), minf(1.0, c[2] * k))


static func _colores(lista: Array, desde: int, cuantos: int, k := PARA_VER) -> Array:
	var out := []
	for i in cuantos:
		out.append(_color(lista[desde + i], k))
	return out


# ------------------------------------------------------------------ las fotos de cada modelo de rayas, con los colores que lleva elegidos

## Un solo gato y una cámara por modelo, todas en el mismo mundito: nueve gatos enteros serían mucho para un celular.
func _armar_minis(cuantos: int, tam: Vector2i) -> void:
	var mundo := World3D.new()
	for k in cuantos:
		var vp := SubViewport.new()
		vp.world_3d = mundo
		vp.transparent_bg = true
		vp.msaa_3d = Viewport.MSAA_4X
		vp.size = tam
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(vp)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = MINI_VE.z
		cam.position = Vector3(MINI_VE.x, MINI_VE.y, 8)
		vp.add_child(cam)
		_minis.append(vp)
	_luces(_minis[0], false, -0.15)                      # más de frente: aquí no gira, y si no la cara queda en sombra
	var p := Node3D.new()
	p.rotation.y = MINI_GIRO
	_minis[0].add_child(p)
	var cuadros := Razas.cargar_modelos_equipo(raza, p, {}, null, sexo, {"ojos": cara["ojos"], "boca": cara["boca"], "tonos": tonos.duplicate()})
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	_mini = Razas.Vivo.de(cuadros)


## Saca las fotos de a una por cuadro. Si mientras tanto cambian otro color, empieza de nuevo.
func _sacar_minis() -> void:
	_tanda += 1
	var mia := _tanda
	for k in _minis.size():
		_mini.pintar([tonos[0], tonos[1], k, tonos[3]])
		_minis[k].render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		if not is_inside_tree() or mia != _tanda:
			return
	_mini.process_mode = Node.PROCESS_MODE_DISABLED       # ya tiene su pose: que no gaste


# ------------------------------------------------------------------ lo que se toca

## Una opción: la cola del gato con sus colores, un par de ojos, o la foto del modelo de rayas. Abajo, su nombre.
class Muestra extends Button:
	var clase := 0
	var nombre := ""
	var a := []
	var b := []
	var dibujo: Texture2D
	var elegida := false
	var fuente: Font

	func _ready() -> void:
		focus_mode = Control.FOCUS_NONE
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		for s in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
			add_theme_stylebox_override(s, StyleBoxEmpty.new())
		mouse_entered.connect(queue_redraw)
		mouse_exited.connect(queue_redraw)
		button_down.connect(queue_redraw)
		button_up.connect(queue_redraw)

	func _draw() -> void:
		var caja := StyleBoxFlat.new()
		caja.set_corner_radius_all(18)
		caja.bg_color = Color(0.24, 0.20, 0.36, 0.95) if elegida else (Color(0.18, 0.15, 0.28, 0.92) if is_hovered() else Color(0.11, 0.09, 0.19, 0.88))
		caja.border_color = DORADO if elegida else Color(1, 1, 1, 0.13)
		caja.set_border_width_all(4 if elegida else 2)
		if elegida:
			caja.shadow_color = Color(DORADO, 0.28)
			caja.shadow_size = 9
		draw_style_box(caja, Rect2(Vector2.ZERO, size))
		var baja := 2.0 if button_pressed or get_draw_mode() == DRAW_PRESSED else 0.0
		var c := Vector2(size.x / 2.0, (size.y - 38.0) / 2.0 + 4.0 + baja)
		if clase == 2:
			if dibujo != null:
				draw_texture_rect(dibujo, Rect2(4, 6 + baja, size.x - 8, size.y - 48), false)
		elif clase == 3:
			ojos(self, c, minf(size.x * 0.195, 37.0), a)
		else:
			cola(self, c + Vector2(4, -7), minf(size.x, size.y - 38.0) * 0.40, a, b, clase == 1)
		var tam := 24
		while tam > 17 and fuente.get_string_size(nombre, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > size.x - 14:
			tam -= 1
		draw_string(fuente, Vector2(4, size.y - 14), nombre, HORIZONTAL_ALIGNMENT_CENTER, size.x - 8, tam, DORADO if elegida else Color(1.0, 0.95, 0.86))

	## La cola del gato en chiquito, hecha de mechones que se tapan como las tejas: del color del pelaje, con la punta y (si anillos) los anillos del color de las rayas.
	static func cola(q: CanvasItem, c: Vector2, r: float, pelo: Array, raya: Array, anillos: bool) -> void:
		if pelo.size() < 3 or raya.size() < 3:
			return
		if _forma.is_empty():
			_forma = _armar_cola()
		var tabla := PackedColorArray()                   # los colores de cada vértice salen de aquí: [zona * 7 + tono]
		for zona in 3:                                    # 0 pelaje, 1 anillo, 2 punta
			var t: Array = pelo if zona == 0 or (zona == 1 and not anillos) else raya
			for osc in 3:
				tabla.append((t[0] as Color).lerp(t[1], 0.25 + 0.15 * osc))
				tabla.append((t[1] as Color).lerp(t[2], 0.45 + 0.15 * osc))
			tabla.append((t[1] as Color).lerp(t[2], 0.6))
		var cual: PackedInt32Array = _forma[1]
		var colores := PackedColorArray()
		colores.resize(cual.size())
		for i in cual.size():
			colores[i] = tabla[cual[i]]
		var puntos: PackedVector2Array = Transform2D(0.0, Vector2(r, r), 0.0, c) * (_forma[0] as PackedVector2Array)
		RenderingServer.canvas_item_add_triangle_array(q.get_canvas_item(), PackedInt32Array(range(cual.size())), puntos, colores)

	static var _forma := []                               # [puntos, qué color de la tabla lleva cada uno]

	static func _armar_cola() -> Array:
		var puntos := PackedVector2Array()
		var cual := PackedInt32Array()
		var pone := func(p: Array, color: int) -> void:
			for v in p:
				puntos.append(v)
				cual.append(color)
		var n := 13
		var corte := func(t: float) -> Array:             # [centro, hacia dónde va, de través, medio ancho]
			var u := 1.0 - t
			var p0 := Vector2(-1.02, 0.10)
			var p1 := Vector2(-0.45, 1.10)
			var p2 := Vector2(0.72, 0.92)
			var p3 := Vector2(0.50, -0.98)
			var v := (3.0 * u * u * (p1 - p0) + 6.0 * u * t * (p2 - p1) + 3.0 * t * t * (p3 - p2)).normalized()
			var an := 0.17 + 0.27 * pow(sin(PI * clampf((t + 0.10) / 1.06, 0.0, 1.0)), 0.8)
			if t > 0.80:
				an *= 1.0 - (t - 0.80) / 0.20 * 0.72
			return [u * u * u * p0 + 3.0 * u * u * t * p1 + 3.0 * u * t * t * p2 + t * t * t * p3, v, Vector2(v.y, -v.x), an]
		for i in range(n, -1, -1):
			var k0: Array = corte.call(i / float(n) * 0.90)
			var p: Vector2 = k0[0]
			var v: Vector2 = k0[1]
			var q: Vector2 = k0[2]
			var an: float = k0[3]
			var zona := 2 if i >= n - 2 else (1 if i % 4 in [1, 2] else 0)
			if i < n:                                     # el cuerpo de la cola, debajo de los mechones
				var k1: Array = corte.call((i + 1) / float(n) * 0.90)
				var a: Vector2 = p + q * an * 0.8
				var b: Vector2 = p - q * an * 0.8
				var c: Vector2 = k1[0] - k1[2] * k1[3] * 0.8
				var d: Vector2 = k1[0] + k1[2] * k1[3] * 0.8
				pone.call([a, b, c, a, c, d], zona * 7 + 6)
			var m := 5 if an > 0.33 else (4 if an > 0.24 else 3)
			var l := 0.40 if i < n else 0.46
			var orden := range(m)
			orden.sort_custom(func(x: int, y: int) -> bool: return absf(x - (m - 1) / 2.0) > absf(y - (m - 1) / 2.0))
			for k: int in orden:                          # de los bordes hacia el medio
				var s := (k - (m - 1) / 2.0) / ((m - 1) / 2.0)
				var o: Vector2 = p + q * s * an * 0.80
				var dd := (v + q * s * (0.42 if i < n - 1 else 0.10)).normalized()
				var qq := Vector2(dd.y, -dd.x)
				var w := an * 1.15 / (m - 1)
				var raiz := o - dd * l * 0.42
				var punta := o + dd * l * 0.72
				var osc := (i * 5 + k * 3) % 3
				var luz := qq.dot(Vector2(-0.6, -0.8)) > 0.0      # la luz viene de arriba a la izquierda
				pone.call([raiz, o - qq * w - dd * 0.02, punta], zona * 7 + osc * 2 + (1 if luz else 0))
				pone.call([raiz, punta, o + qq * w - dd * 0.02], zona * 7 + osc * 2 + (0 if luz else 1))
		return [puntos, cual]

	## Los dos ojos del gato, cada uno con sus tres tonos (en los de dos colores, el que se ve a la derecha es el de su izquierda).
	static func ojos(q: CanvasItem, c: Vector2, r: float, t: Array) -> void:
		if t.size() < 6:
			return
		for lado in [-1, 1]:
			var de := 3 if lado < 0 else 0
			var o := c + Vector2(lado * r * 1.16, 0)
			var alm := func(k: float, baja: float) -> PackedVector2Array:
				var p := PackedVector2Array()
				for i in 22:
					var x := cos(TAU * i / 22.0)
					var y := sin(TAU * i / 22.0)
					p.append(o + Vector2(x * r * k, (y * absf(y) * 0.25 + y * 0.62) * r * k * (1.0 if y > 0 else 0.86) - lado * x * r * 0.16 * k + baja * r))
				return p
			q.draw_colored_polygon(alm.call(1.16, 0.0), Color(0.07, 0.05, 0.06))
			q.draw_colored_polygon(alm.call(1.0, 0.0), t[de + 2])
			q.draw_colored_polygon(alm.call(0.80, 0.07), t[de + 1])
			q.draw_colored_polygon(alm.call(0.52, 0.20), t[de])
			q.draw_colored_polygon(PackedVector2Array([o + Vector2(0, -0.66) * r, o + Vector2(0.17, -0.1) * r, o + Vector2(0.13, 0.3) * r, o + Vector2(0, 0.64) * r, o + Vector2(-0.13, 0.3) * r, o + Vector2(-0.17, -0.1) * r]), Color(0.06, 0.04, 0.05))
			q.draw_circle(o + Vector2(0.26, -0.30) * r, r * 0.13, Color.WHITE)


## Una pestaña: su nombre y, en chiquito, lo que lleva elegido.
class Pestana extends Button:
	var clase := 0
	var a := []
	var b := []
	var activa := false

	func vestir(casa: Control) -> void:
		var fondo := Color(1.0, 0.72, 0.2) if activa else Color(0.2, 0.18, 0.32)
		var texto := Color(0.24, 0.12, 0.04) if activa else Color(1.0, 0.95, 0.86)
		for s in [["normal", fondo], ["hover", fondo.lightened(0.10)], ["pressed", fondo.darkened(0.06)], ["hover_pressed", fondo]]:
			var e: StyleBoxFlat = casa._estilo_boton(s[1], 0)
			e.content_margin_right = 16
			add_theme_stylebox_override(s[0], e)
		add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		for s in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
			add_theme_color_override(s, texto)
		queue_redraw()

	func _draw() -> void:
		var c := Vector2(38, size.y / 2.0 - 4)
		if clase == 3:
			Muestra.ojos(self, c + Vector2(4, 0), 15.0, a)
		elif clase == 2:                                  # tres rayas en punta
			for i in 3:
				var y := c.y - 15 + i * 14
				var t := Color(0.24, 0.12, 0.04) if activa else DORADO
				draw_colored_polygon(PackedVector2Array([Vector2(c.x - 19, y - 4), Vector2(c.x + 2, y - 6), Vector2(c.x + 21, y + 1), Vector2(c.x + 1, y + 3), Vector2(c.x - 19, y + 5)]), t)
		else:
			Muestra.cola(self, c, 27.0, a, b, clase == 1)
