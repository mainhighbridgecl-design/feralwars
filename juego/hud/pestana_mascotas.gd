extends Control
## Pestaña «Mascotas» del menú del personaje (la pone panel_progreso.gd). A la izquierda, las cinco. A la derecha, la que se está mirando: viva, en 3D
## (se gira arrastrando y saluda si la tocan), con sus ataques y el botón para llevarla o dejarla en casa.
## Cuáles tiene la cuenta y cuál lleva lo dice el servidor (Red.mascotas); qué hace cada una, juego/datos/mascotas.json.

const Catalogo := preload("res://juego3d/mascotas/catalogo.gd")
const TemaUI := preload("res://juego/hud/tema_ui.gd")
const Son := preload("res://juego3d/audio/son.gd")
const ALTO := 154.0
const PASO := 166.0
const FICHA := Rect2(630, 0, 930, 818)
const VISOR := Rect2(20, 20, 420, 346)
## Cómo se encuadra cada una: altura del centro y cuánto entra a lo alto.
const TOMA := {"bastionte": [0.86, 2.15], "lumisan": [1.02, 2.0], "zarpamiel": [0.62, 1.65], "cromante": [0.74, 1.85], "astarco": [1.62, 3.60]}
const COMO := {"tienda": "Muy pronto en la tienda", "pase": "Muy pronto en el pase de batalla"}

var panel: Control = null                                   # panel_progreso.gd: de ahí salen las letras, las cajas y los botones
var viendo := ""

var _m: Node3D = null
var _pivote: Node3D = null
var _vp: SubViewport = null
var _foto: TextureRect = null
var _textos: Control = null
var _lista: Control = null
var _giro := 0.0
var _suelto := 0.0
var _arrastra := false


## La cara en su círculo, con un borde de su color.
class Cara extends Control:
	var cara: Texture2D = null
	var color := Color.WHITE
	var apagada := false

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.5
		draw_circle(c, r, color.lerp(Color(0.10, 0.08, 0.14), 0.25))
		draw_circle(c, r * 0.93, Color8(52, 47, 64))
		if cara != null: draw_texture_rect(cara, Rect2(c - Vector2(r, r) * 0.93, Vector2(r, r) * 1.86), false, Color(0.82, 0.82, 0.86) if apagada else Color.WHITE)


func _ready() -> void:
	size = Vector2(1560, 830)
	mouse_filter = MOUSE_FILTER_PASS
	if viendo == "": viendo = str(Red.mascotas.get("elegida", ""))
	if not Catalogo.existe(viendo): viendo = str(Catalogo.todas()[0].id)
	Red.mascotas_cambio.connect(refresca)
	_lista = Control.new()
	_lista.mouse_filter = MOUSE_FILTER_PASS
	add_child(_lista)
	var caja := Panel.new()
	caja.add_theme_stylebox_override("panel", panel._estilo(1.1))
	caja.position = FICHA.position
	caja.size = FICHA.size
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(caja)
	_arma_visor()
	_textos = Control.new()
	_textos.position = FICHA.position
	_textos.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_textos)
	refresca()
	_mira(viendo)


func _tiene(id: String) -> bool: return id in Red.mascotas.get("tiene", [])
func _lleva(id: String) -> bool: return str(Red.mascotas.get("elegida", "")) == id


# ------------------------------------------------------------------ la lista y los textos
func refresca() -> void:
	for q in [_lista, _textos]:
		for c in q.get_children():
			q.remove_child(c)
			c.queue_free()
	var i := 0
	for d in Catalogo.todas():
		_tarjeta(d, i)
		i += 1
	_ficha(Catalogo.datos(viendo))


func _pon(donde: Control, l: Control, p: Vector2) -> Control:
	l.position = p
	donde.add_child(l)
	return l


func _tarjeta(d: Dictionary, i: int) -> void:
	var id := str(d.id)
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_stylebox_override("normal", panel._estilo(1.35 if id == viendo else 0.85))
	b.add_theme_stylebox_override("hover", panel._estilo(1.35 if id == viendo else 1.2))
	b.add_theme_stylebox_override("pressed", panel._estilo(1.4))
	b.size = Vector2(600, ALTO)
	b.name = "Mascota_" + id
	b.pressed.connect(func() -> void:
		if id == viendo: return
		viendo = id
		Son.ef("equipar", Vector3.ZERO, -10.0)
		refresca()
		_mira(id))
	_pon(_lista, b, Vector2(0, i * PASO))
	var c := Cara.new()
	c.cara = Catalogo.retrato(id)
	c.color = Catalogo.color(id)
	c.size = Vector2(130, 130)
	c.apagada = not _tiene(id)
	_pon(b, c, Vector2(16, 12))
	_pon(b, panel._etiqueta(str(d.nombre), 32, panel.DORADO if _tiene(id) else panel.CREMA), Vector2(168, 14))
	_pon(b, panel._etiqueta("%s · %s" % [d.animal, d.rol], 22, panel.GRIS), Vector2(168, 62))
	var estado := "Va contigo" if _lleva(id) and _tiene(id) else ("Es tuya" if _tiene(id) else str(COMO.get(str(d.venta), "Muy pronto")))
	_pon(b, panel._etiqueta(estado, 22, panel.VERDE if _tiene(id) else panel.GRIS), Vector2(168, 100))


func _ficha(d: Dictionary) -> void:
	var id := str(d.id)
	var x := VISOR.end.x + 26.0
	var ancho := FICHA.size.x - x - 24.0
	_pon(_textos, panel._etiqueta(str(d.nombre), 40, panel.DORADO), Vector2(x, 18))
	_pon(_textos, panel._etiqueta("%s · %s" % [d.animal, d.rol], 23, panel.GRIS), Vector2(x, 72))
	_pon(_textos, panel._texto_largo(str(d.texto), 22, panel.CREMA, ancho), Vector2(x, 110))
	_pon(_textos, panel._texto_largo("Pelea sola contra lo que atacas y contra lo que te ataca. Crece con tu nivel y tu equipo: no hay que subirla.", 19, panel.GRIS, ancho), Vector2(x, 270))
	# el del botón, en su propia caja
	var tactil: bool = load("res://juego/hud/hud.gd").tactil()
	var f: Dictionary = d.fuerte
	var caja := Panel.new()
	var e := StyleBoxFlat.new()
	e.bg_color = Color(Catalogo.color(id), 0.20 if TemaUI.oscuro else 0.34)
	e.set_corner_radius_all(14)
	e.set_border_width_all(2)
	e.border_color = Color(Catalogo.color(id).darkened(0.0 if TemaUI.oscuro else 0.35), 0.8)
	caja.add_theme_stylebox_override("panel", e)
	caja.size = Vector2(FICHA.size.x - 40, 64)
	caja.mouse_filter = MOUSE_FILTER_IGNORE
	_pon(_textos, caja, Vector2(20, 376))
	_pon(caja, panel._etiqueta(str(f.nombre), 26, panel.DORADO), Vector2(18, 3))
	_pon(caja, panel._etiqueta(("Tu botón · %d s peleando" if tactil else "Tecla X · %d s peleando") % int(f.carga_s), 17, panel.GRIS), Vector2(18, 37))
	var tf: Label = panel._texto_largo(str(f.texto), 20, panel.CREMA, FICHA.size.x - 40 - 262)
	tf.label_settings.line_spacing = -5
	tf.size.y = 64
	tf.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_pon(caja, tf, Vector2(246, 0))
	# los que usa sola
	var k := 0
	var col := (FICHA.size.x - 40 - 24) / 2.0
	var filas := ceili(d.habilidades.size() / 2.0)
	var paso := minf(84.0, 276.0 / filas)
	for h in d.habilidades:
		var p := Vector2(28 + (k % 2) * (col + 24), 448 + (k / 2) * paso)
		var n: Label = panel._etiqueta(str(h.nombre), 22, panel.DORADO)
		_pon(_textos, n, p)
		_pon(_textos, panel._etiqueta("cada %d s" % int(h.espera), 17, panel.GRIS), p + Vector2(n.get_minimum_size().x + 12, 5))
		var tx: Label = panel._texto_largo(str(h.texto), 18, panel.CREMA, col - 12)
		tx.max_lines_visible = 2
		tx.label_settings.line_spacing = -7
		_pon(_textos, tx, p + Vector2(0, 25))
		k += 1
	# abajo: cómo está y qué se puede hacer
	var y := FICHA.size.y - 92.0
	var linea := ""
	var color: Color = panel.GRIS
	if not _tiene(id):
		linea = str(COMO.get(str(d.venta), "Muy pronto")) + ". Será tuya para siempre y para todos los personajes de tu cuenta."
		if Red.sin_conexion: linea = "Las mascotas van con tu cuenta: entra al servidor para llevarlas."
	elif _lleva(id):
		linea = "Va contigo. " + ("Toca su botón para «%s»; déjalo apretado para guardarla o llamarla." if tactil else "La X suelta «%s»; la H la guarda o la llama.") % f.nombre
		color = panel.VERDE
	else: linea = "Es tuya, de todos los personajes de tu cuenta."
	var l: Label = panel._texto_largo(linea, 21, color, FICHA.size.x - 60 - (270 if _tiene(id) else 0))
	l.size.y = 74
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_pon(_textos, l, Vector2(30, y))
	if _tiene(id):
		var b: Button = panel._boton("Dejar en casa" if _lleva(id) else "Llevar", 26 if _lleva(id) else 30)
		b.size = Vector2(250, 74)
		b.name = "BotonMascota"
		b.pressed.connect(func() -> void:
			var va := not _lleva(id)
			Red.mascota_elegir(id if va else "")
			Son.ef("equipar")
			if va and _m != null: _m.anima(&"alegria", 0.15))
		_pon(_textos, b, Vector2(FICHA.size.x - 274, y))


# ------------------------------------------------------------------ la mascota viva
func _arma_visor() -> void:
	var fondo := Panel.new()
	fondo.name = "Fondo"
	fondo.position = FICHA.position + VISOR.position
	fondo.size = VISOR.size
	fondo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fondo)
	var halo := TextureRect.new()                           # la luz de atrás, de su color
	halo.name = "Halo"
	halo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	halo.position = fondo.position + Vector2(6, 6)
	halo.size = VISOR.size - Vector2(12, 12)
	halo.mouse_filter = MOUSE_FILTER_IGNORE
	var luz := GradientTexture2D.new()
	luz.fill = GradientTexture2D.FILL_RADIAL
	luz.fill_from = Vector2(0.5, 0.52)
	luz.fill_to = Vector2(0.5, 1.02)
	luz.gradient = Gradient.new()
	luz.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.0)])
	halo.texture = luz
	add_child(halo)
	_foto = TextureRect.new()                               # mientras carga, su retrato
	_foto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_foto.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_foto.position = fondo.position + Vector2(70, 40)
	_foto.size = VISOR.size - Vector2(140, 80)
	_foto.modulate.a = 0.55
	_foto.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_foto)
	var cont := SubViewportContainer.new()
	cont.stretch = true
	cont.position = fondo.position
	cont.size = VISOR.size
	cont.gui_input.connect(_toca_visor)
	add_child(cont)
	_vp = SubViewport.new()
	_vp.own_world_3d = true
	_vp.transparent_bg = true
	_vp.msaa_3d = Viewport.MSAA_4X
	cont.add_child(_vp)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.background_mode = Environment.BG_CLEAR_COLOR
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.80, 0.80, 0.92)
	amb.environment.ambient_light_energy = 0.85
	_vp.add_child(amb)
	for q in [[Vector3(-42, 35, 0), 1.2, Color(1.0, 0.95, 0.86), true], [Vector3(-14, -128, 0), 0.7, Color(0.72, 0.80, 1.0), false]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = q[0]
		s.light_energy = q[1]
		s.light_color = q[2]
		_vp.add_child(s)
	var cam := Camera3D.new()
	cam.name = "Camara"
	cam.fov = 24.0
	_vp.add_child(cam)
	_pivote = Node3D.new()
	_vp.add_child(_pivote)
	# una sombra redonda, para que pise algo
	var piso := MeshInstance3D.new()
	var plano := QuadMesh.new()
	plano.orientation = PlaneMesh.FACE_Y
	plano.size = Vector2(2.6, 2.6)
	piso.mesh = plano
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.gradient = Gradient.new()
	g.gradient.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
	g.gradient.colors = PackedColorArray([Color(0, 0, 0, 0.42), Color(0, 0, 0, 0.22), Color(0, 0, 0, 0.0)])
	mat.albedo_texture = g
	piso.material_override = mat
	piso.position.y = 0.01
	piso.name = "Sombra"
	_vp.add_child(piso)


func _mira(id: String) -> void:
	if is_instance_valid(_m): _m.queue_free()
	_m = null
	_giro = deg_to_rad(28.0)
	_suelto = 2.5
	_foto.texture = Catalogo.retrato(id)
	_foto.visible = true
	Catalogo.pide(id)
	var c := Catalogo.color(id)
	var e := StyleBoxFlat.new()
	e.set_corner_radius_all(20)
	e.bg_color = c.lerp(Color(0.15, 0.13, 0.21), 0.84)
	(get_node("Halo") as TextureRect).modulate = c.lerp(Color(0.45, 0.42, 0.62), 0.35)
	e.set_border_width_all(3)
	e.border_color = c.lerp(Color(0.2, 0.12, 0.08), 0.35)
	(get_node("Fondo") as Panel).add_theme_stylebox_override("panel", e)
	var t: Array = TOMA.get(id, [0.8, 2.0])
	var cam := _vp.get_node("Camara") as Camera3D
	var lejos: float = float(t[1]) * 0.5 / tan(deg_to_rad(12.0))
	cam.position = Vector3(0, float(t[0]) + lejos * 0.14, lejos)
	cam.look_at_from_position(cam.position, Vector3(0, float(t[0]), 0))
	(_vp.get_node("Sombra") as Node3D).scale = Vector3.ONE * float(t[1]) / 2.0


func _process(dt: float) -> void:
	if _m == null:
		if not Catalogo.lista(viendo): return
		_m = Catalogo.nueva(viendo)
		_m.calidad = 1 if OS.has_feature("mobile") else 0
		_pivote.add_child(_m)
		_m.con_sonido = false
		if "mira_a" in _m: _m.mira_a = _vp.get_node("Camara")
		_foto.visible = false
		_m.anima(&"alegria", 0.0)
	if not _arrastra:
		_suelto -= dt
		if _suelto <= 0.0: _giro += dt * 0.35                  # sola, se va dando vuelta de a poco
	_pivote.rotation.y = lerp_angle(_pivote.rotation.y, _giro, 1.0 - exp(-10.0 * dt))


func _toca_visor(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		_arrastra = ev.pressed
		_suelto = 4.0
		if ev.pressed and _m != null and _m.puede_atacar(): _m.anima([&"alegria", &"afecto"].pick_random(), 0.2)
	elif ev is InputEventMouseMotion and _arrastra: _giro += ev.relative.x * 0.012
