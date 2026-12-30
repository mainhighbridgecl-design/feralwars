extends Control
## Una sola escena de exhibición. No instancia al jugador de la partida ni envía órdenes de monta.
const Catalogo := preload("res://prototipos/monturas_maine.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
const Valle := preload("res://juego3d/escenas/valle_entrada.gd")
const GESTOS := {
	"lince": ["Olfatear", "olfato"], "lobo": ["Aullar", "aullido"],
	"jabali": ["Resoplar", "bufido"], "dragon_esmeralda": ["Rugir", "rugido"]
}
const GIRO_INICIAL := 0.89
const SUELO := 0.812
const TAM := Vector2(1128, 480)

# El controlador de la montura usa estas dos referencias para los estribos y las riendas.
class Jinete extends Node3D:
	var vivo: Node3D
	var _montura: Node3D
	var cuadro: Node3D

var id := ""
var especie := ""
var estado: Dictionary
var referencia: Dictionary
var animal: Catalogo.Lince
var jinete: Jinete
var mundo := SubViewport.new()
var camara := Camera3D.new()
var pivote := Node3D.new()
var _paisaje := TextureRect.new()
var _sombra := TextureRect.new()
var _gesto_pendiente := false
var _pies: Array[TextureRect] = []
var _acciones := {}
var _arrastre := false
var _dedo := -1
var _rapidez := 0.0
var _altura := 0.0
var _tiempo := 0.0
var _amplitud := 0.0
var _enfoque := 1.0


func preparar(clave: String, datos: Dictionary, modelo: Dictionary) -> void:
	id = clave
	especie = Montura.modelo(id)
	estado = datos
	referencia = modelo
	if estado.get("id") != clave:
		var mostrar: bool = estado.get("jinete", false)
		estado.clear()
		estado.merge({"id": clave, "giro": GIRO_INICIAL, "zoom": 1.0, "movimiento": "Reposo",
			"pausa": false, "jinete": mostrar})
	size = TAM
	clip_contents = true
	mouse_default_cursor_shape = CURSOR_DRAG
	name = "VisorMontura"


func _ready() -> void:
	var fondo := _paisaje
	fondo.texture = Valle.VALLE
	fondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	# Alinear la tarima pintada con el plano de las pisadas.
	fondo.size = Vector2(TAM.x / 0.618, TAM.y * 1.74)
	fondo.position = Vector2(0, TAM.y * SUELO - fondo.size.y * Valle.PIE)
	fondo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fondo)
	_degradado(Vector2.RIGHT, [0.0, 0.32, 0.70, 1.0], ["031329ec", "06192d32", "07152504", "0412248a"])
	_degradado(Vector2.DOWN, [0.0, 0.33, 0.78, 1.0], ["09234266", "1c2d3a00", "0614230c", "020b1bba"])
	_mancha(_sombra, Color("09112ae0"))
	for i in 4:
		var contacto := TextureRect.new()
		_mancha(contacto, Color("040a13f0"))
		_pies.append(contacto)
	mundo.name = "EscenaMontura"
	mundo.own_world_3d = true
	mundo.transparent_bg = true
	mundo.size = Vector2i(TAM * (0.8 if OS.has_feature("mobile") else 1.0))
	mundo.msaa_3d = Viewport.MSAA_DISABLED if OS.has_feature("mobile") else Viewport.MSAA_2X
	add_child(mundo)
	camara.projection = Camera3D.PROJECTION_ORTHOGONAL
	camara.rotation.x = -0.14
	mundo.add_child(camara)
	mundo.add_child(pivote)
	for d in [[Vector3(-43, -32, 0), "ffe7c8", 1.25], [Vector3(-8, 58, 0), "badcff", 0.68], [Vector3(-24, -154, 0), "ffd582", 1.6]]:
		var luz := DirectionalLight3D.new()
		luz.rotation_degrees = d[0]
		luz.light_color = Color(d[1])
		luz.light_energy = d[2]
		mundo.add_child(luz)
	var imagen := TextureRect.new()
	imagen.texture = mundo.get_texture()
	imagen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	imagen.size = TAM
	imagen.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(imagen)
	if not Catalogo.MODELOS.has(especie):
		return
	animal = Catalogo.MODELOS[especie].new()
	animal.aislado = true
	pivote.add_child(animal)
	animal.cargar(id)
	animal.avanzar(0.0, 0.0)
	estado.pausa = false
	if estado.jinete:
		_mostrar_jinete(true)
	_controles()
	_actualizar_botones()
	_encuadrar(0.0)


func _degradado(fin: Vector2, pasos: PackedFloat32Array, tintas: Array) -> void:
	var tx := GradientTexture2D.new()
	tx.width = 256
	tx.height = 128
	tx.fill_to = fin
	tx.gradient = Gradient.new()
	var colores := PackedColorArray()
	for tinta in tintas:
		colores.append(Color(tinta))
	tx.gradient.colors = colores
	tx.gradient.offsets = pasos
	var capa := TextureRect.new()
	capa.texture = tx
	capa.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	capa.size = TAM
	capa.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(capa)


func _mancha(n: TextureRect, color: Color) -> void:
	var tx := GradientTexture2D.new()
	tx.width = 128
	tx.height = 48
	tx.gradient = Gradient.new()
	tx.gradient.colors = PackedColorArray([color, Color(color, 0)])
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.5)
	tx.fill_to = Vector2(1.0, 0.5)
	n.texture = tx
	n.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	n.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(n)


func _mostrar_jinete(si: bool) -> void:
	estado.jinete = si
	if not si:
		animal.jinete = null
		animal.correas.clear_surfaces()
		jinete.queue_free()
		jinete = null
		return
	jinete = Jinete.new()
	jinete.name = "MaineCoon"
	pivote.add_child(jinete)
	var cuadros := Razas.cargar_modelos_equipo("gato_maine_coon", jinete, referencia.get("equipo", {}),
			null, referencia.get("sexo", "macho"), referencia.get("cara", {}), "", referencia.get("clase", ""))
	jinete.vivo = Razas.Vivo.de(cuadros)
	if jinete.vivo == null:
		_mostrar_jinete(false)
		return
	jinete.cuadro = cuadros[0]
	jinete._montura = animal
	jinete.vivo.montado = true
	animal.jinete = jinete
	_acomodar_jinete()


func _acomodar_jinete() -> void:
	jinete.vivo.monta_corre = _rapidez > 0.1
	jinete.cuadro.transform = animal.asiento.translated_local(Vector3.UP * Razas.Vivo.SOBRE_SILLA)


func _controles() -> void:
	_boton("Acercar", "+", "Acercar", Vector2(1044, 24), 60, func(): _zoom(0.15))
	_boton("Alejar", "−", "Alejar", Vector2(1044, 93), 60, func(): _zoom(-0.15))
	_boton("Centrar", "Centrar", "Recuperar la vista inicial", Vector2(981, 162), 123, func():
		estado.giro = GIRO_INICIAL
		estado.zoom = 1.0
		_actualizar_botones())
	_boton("Pausa", "Pausa", "Pausar o reanudar la animación", Vector2(950, 400), 154, func():
		estado.pausa = not estado.pausa
		_actualizar_botones())
	_boton("Jinete", "Con Maine Coon", "Ver la postura del jinete", Vector2(24, 400), 224, func():
		_mostrar_jinete(not estado.jinete)
		estado.pausa = false
		_actualizar_botones())
	_boton("Gesto", GESTOS[especie][0], "Gesto de la montura", Vector2(24, 332), 170, func():
		elegir("Reposo")
		_gesto_pendiente = true
		_intentar_gesto())
	var fondo := ColorRect.new()
	fondo.color = Color("06182bed")
	fondo.size = Vector2(TAM.x, 76)
	fondo.position.y = TAM.y
	fondo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fondo)
	var modos := ["Reposo", "Trote", "Carrera"]
	if Montura.vuela(id):
		modos.append_array(["Volar", "Planear"])
	var ancho := (TAM.x - 28.0) / modos.size()
	for i in modos.size():
		var modo: String = modos[i]
		_boton(modo, modo, "Ver animación", Vector2(18 + i * ancho, TAM.y + 10), ancho - 8, func(): elegir(modo))
	size.y = TAM.y + 76


func _boton(clave: String, texto: String, ayuda: String, pos: Vector2, ancho: float, accion: Callable) -> void:
	var b := Button.new()
	b.name = clave
	b.text = texto
	b.tooltip_text = ayuda
	b.position = pos
	b.size = Vector2(ancho, 56)
	b.focus_mode = FOCUS_NONE
	b.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	b.add_theme_font_override("font", preload("res://juego/hud/tema_ui.gd").fuente_boton())
	b.add_theme_font_size_override("font_size", 32 if ancho < 80 else 20)
	b.add_theme_color_override("font_hover_color", Color("ffdb86"))
	b.add_theme_color_override("font_pressed_color", Color("f8d575"))
	b.add_theme_color_override("font_disabled_color", Color("95a7b8"))
	b.pressed.connect(accion)
	add_child(b)
	_acciones[clave] = b


func _actualizar_botones() -> void:
	_acciones.Pausa.text = "Reanudar" if estado.pausa else "Pausa"
	_acciones.Jinete.text = "Sin jinete" if estado.jinete else "Con Maine Coon"
	_acciones.Acercar.disabled = estado.zoom >= 1.60
	_acciones.Alejar.disabled = estado.zoom <= 0.76
	pivote.process_mode = PROCESS_MODE_DISABLED if estado.pausa else PROCESS_MODE_INHERIT
	for k in _acciones:
		var b: Button = _acciones[k]
		var activo: bool = k == estado.movimiento or (k == "Pausa" and estado.pausa) or (k == "Jinete" and estado.jinete)
		var caja := StyleBoxFlat.new()
		caja.set_corner_radius_all(8)
		caja.set_border_width_all(1)
		caja.bg_color = Color("f0bd60") if activo else Color("0b2135ec")
		caja.border_color = Color("ffe2a5") if activo else Color("7892a6b8")
		b.add_theme_color_override("font_color", Color("1b2433") if activo else Color("f2e6cb"))
		b.add_theme_stylebox_override("normal", caja)
		b.add_theme_stylebox_override("disabled", caja)
		var sobre := caja.duplicate() as StyleBoxFlat
		sobre.border_color = Color("ffcf70")
		sobre.bg_color = Color("203d55")
		b.add_theme_stylebox_override("hover", sobre)
		b.add_theme_stylebox_override("pressed", sobre)


func elegir(modo: String) -> void:
	if modo not in ["Reposo", "Trote", "Carrera"] and not (Montura.vuela(id) and modo in ["Volar", "Planear"]):
		return
	_gesto_pendiente = false
	estado.movimiento = modo
	estado.pausa = false
	_actualizar_botones()


# La reacción automática al frenar no debe reemplazar el gesto que pidió el jugador.
func _intentar_gesto() -> void:
	if not _gesto_pendiente or _rapidez > 0.0 or animal.peso > 0.02 or _altura > 0.0:
		return
	_gesto_pendiente = false
	animal.rapido = false
	animal.reaccionar(GESTOS[especie][1])


func _zoom(paso: float) -> void:
	estado.zoom = clampf(estado.zoom + paso, 0.76, 1.60)
	_actualizar_botones()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_arrastre = e.pressed
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			_zoom(0.10 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -0.10)
	elif e is InputEventScreenTouch and (_dedo == -1 or e.index == _dedo):
		_dedo = e.index if e.pressed else -1
	elif (e is InputEventMouseMotion and _arrastre and _dedo == -1) or (e is InputEventScreenDrag and e.index == _dedo):
		estado.giro = wrapf(estado.giro + e.relative.x * 0.011, -PI, PI)
	elif e is InputEventMagnifyGesture:
		_zoom(e.factor - 1.0)
	accept_event()


func _process(dt: float) -> void:
	if animal == null or not is_visible_in_tree():
		return
	dt = minf(dt, 0.075)
	if not estado.pausa:
		_tiempo += dt
		var modo: String = estado.movimiento
		var v := 0.0
		if modo == "Carrera":
			v = Montura.velocidad(id) * 3.0
		elif modo == "Trote":
			v = Catalogo.Lince.VELOCIDAD_TROTE
		_rapidez = move_toward(_rapidez, v, dt * 21.0)
		if animal is Catalogo.Dragon:
			animal.en_aire = modo in ["Volar", "Planear"]
			animal.ascendiendo = modo == "Volar"
		animal.avanzar(_rapidez, dt)
		_intentar_gesto()
		if jinete != null:
			_acomodar_jinete()
	_encuadrar(dt)


func _encuadrar(dt: float) -> void:
	pivote.rotation.y = estado.giro
	var dragon := animal is Catalogo.Dragon
	var vuelo: float = animal.elevar_alas if dragon else 0.0
	var base := 3.95 if dragon else 3.28
	if jinete != null:
		base = 4.56
	# Abrir el encuadre antes del primer aleteo y recuperarlo después de plegar las alas.
	var alto_vuelo := 6.86
	if dragon:
		alto_vuelo = lerpf(5.06, 6.86, smoothstep(0.0, 0.55, animal.aleteo))
	var amplitud := lerpf(base, alto_vuelo, smoothstep(0.0, 0.72, vuelo))
	_amplitud = maxf(amplitud, move_toward(_amplitud, amplitud, dt * 7.5))
	_enfoque = lerpf(_enfoque, estado.zoom, 1.0 - exp(-13.0 * dt))
	camara.size = _amplitud / _enfoque
	var pie := SUELO + maxf(_enfoque - 1.0, 0.0) * (SUELO - 0.5)
	_paisaje.position.y = TAM.y * pie - _paisaje.size.y * Valle.PIE
	var centro := camara.size * (pie - 0.5)
	camara.position = camara.basis * Vector3(0, centro, 9)
	_altura = vuelo * (0.91 + sin(_tiempo * 3.0) * 0.07)
	pivote.position.y = _altura
	var escala := TAM.y / camara.size
	_sombra.size = Vector2(3.7 + absf(sin(estado.giro)) * 1.25, 0.66) * escala
	_sombra.position = Vector2(TAM.x * 0.5, TAM.y * pie) - _sombra.size * 0.5
	_sombra.modulate.a = 1.0 - vuelo * 0.78
	for i in _pies.size():
		var marca := _pies[i]
		var pata: Node3D = animal.patas[i][3]
		var p := pata.global_position
		marca.size = Vector2(0.79, 0.22) * escala
		var suelo := Vector3(p.x, 0, p.z)
		marca.position = camara.unproject_position(suelo) * TAM / Vector2(mundo.size) - marca.size * 0.5
		marca.modulate.a = 1.0 - smoothstep(0.16, 0.48, p.y)
