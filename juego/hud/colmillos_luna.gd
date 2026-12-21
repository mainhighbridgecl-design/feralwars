extends Control
## Vida y maná «Colmillos de Luna» (dic 2026): dos colmillos de cristal abrazan el retrato. La vida sube por
## el colmillo izquierdo y el maná por el derecho; el anillo morado alrededor del retrato es la experiencia.
## El líquido se mueve en colmillos_luna.gdshader; aquí solo se le pasan los valores y los avisos:
## golpe (franja dorada que se vacía lento), curación (brillo verde), vida baja (late rojo) y sin maná.
## El dibujo mide 600 x 420; hud.gd lo coloca y escala distinto en PC y en celular.

signal retrato_tocado

const TAM := Vector2(600, 420)
const CENTRO := Vector2(300, 205)
const RM := 92.0                  # radio del retrato
const ARTE := "res://arte/hud/colmillos/"
const SHADER := preload("res://juego/hud/colmillos_luna.gdshader")
const SHADER_RETRATO := preload("res://juego/hud/colmillos_retrato.gdshader")
const SHADER_EXP := preload("res://juego/hud/colmillos_exp.gdshader")
const VIDA_BAJA := 0.25           # bajo esta parte de la vida el colmillo late rojo
const CURA_MINIMA := 0.03         # subir menos que esto (regeneración) no enciende el brillo de curación
const TINTA := Color(0.08, 0.06, 0.08)

var bando := "gato"
var orejas := true                # false: el medallón va liso, sin orejas de gato ni de perro
var detalle_al_tocar := false     # celular: tocar un colmillo muestra "actual / máximo" unos segundos
const DETALLE_SEGUNDOS := 3.0
var _max_vida := 1
var _max_mana := 1
var _vida_n := 0
var _mana_n := 0
var _detalle := 0.0
var _panel_detalle: PanelContainer = null
var texto_detalle: Label = null
var _mat: ShaderMaterial
var _mat_exp: ShaderMaterial
var _frente: TextureRect
var _retrato: TextureRect
var texto_vida: Label
var texto_mana: Label
var texto_nivel: Label
var _vida := -1.0
var _mana := -1.0
var _rastro := 0.0
var _tw_rastro: Tween
var _golpe := 0.0
var _cura := 0.0
var _baja := 0.0
var _sin_mana := 0.0


func _ready() -> void:
	size = TAM
	custom_minimum_size = TAM
	mouse_filter = MOUSE_FILTER_IGNORE
	_capa(load(ARTE + "vainas.png"))
	var liquido := ColorRect.new()
	liquido.name = "Liquido"
	liquido.size = TAM
	liquido.mouse_filter = MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = SHADER
	_mat.set_shader_parameter("datos", load(ARTE + "datos.png"))
	_mat.set_shader_parameter("luz", load(ARTE + "luz.png"))
	_mat.set_shader_parameter("halo", load(ARTE + "halo.png"))
	liquido.material = _mat
	add_child(liquido)
	_frente = _capa(load(_arte_frente()))
	_retrato = TextureRect.new()
	_retrato.name = "Retrato"
	_retrato.position = CENTRO - Vector2(RM, RM)
	_retrato.size = Vector2(RM, RM) * 2.0
	_retrato.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_retrato.stretch_mode = TextureRect.STRETCH_SCALE
	_retrato.texture = _textura_vacia()
	var mr := ShaderMaterial.new()
	mr.shader = SHADER_RETRATO
	_retrato.material = mr
	_retrato.mouse_filter = MOUSE_FILTER_STOP
	_retrato.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			retrato_tocado.emit())
	add_child(_retrato)
	var anillo := ColorRect.new()
	anillo.name = "AnilloExp"
	var lado := 208.0
	anillo.position = CENTRO - Vector2(lado, lado) / 2.0
	anillo.size = Vector2(lado, lado)
	anillo.mouse_filter = MOUSE_FILTER_IGNORE
	_mat_exp = ShaderMaterial.new()
	_mat_exp.shader = SHADER_EXP
	_mat_exp.set_shader_parameter("lado", lado)
	anillo.material = _mat_exp
	add_child(anillo)
	_capa(load(ARTE + "broche.png"))
	texto_nivel = _rotulo(CENTRO + Vector2(-48, RM + 6), Vector2(96, 30), 21, Color("ffd678"))
	texto_vida = _rotulo(Vector2(100, 326), Vector2(140, 38), 29, Color("fff3db"))
	texto_mana = _rotulo(Vector2(360, 326), Vector2(140, 38), 29, Color("fff3db"))
	if detalle_al_tocar:
		# cuadrito con "Vida actual / máximo" y "Maná actual / máximo", a la derecha del retrato
		_panel_detalle = PanelContainer.new()
		_panel_detalle.name = "Detalle"
		var st := StyleBoxFlat.new()
		st.bg_color = Color("0f1a2ce6")
		st.border_color = Color("c9a86a")
		st.set_border_width_all(2)
		st.set_corner_radius_all(12)
		st.content_margin_left = 14
		st.content_margin_right = 14
		st.content_margin_top = 6
		st.content_margin_bottom = 6
		_panel_detalle.add_theme_stylebox_override("panel", st)
		_panel_detalle.position = Vector2(492, 140)
		_panel_detalle.mouse_filter = MOUSE_FILTER_IGNORE
		texto_detalle = Label.new()
		texto_detalle.add_theme_font_size_override("font_size", 28)
		texto_detalle.add_theme_color_override("font_color", Color("fff3db"))
		texto_detalle.mouse_filter = MOUSE_FILTER_IGNORE
		_panel_detalle.add_child(texto_detalle)
		_panel_detalle.visible = false
		add_child(_panel_detalle)
		# zonas de toque sobre cada colmillo (grandes, para el pulgar)
		for zona in [Rect2(110, 40, 105, 350), Rect2(385, 40, 105, 350)]:
			var z := Control.new()
			z.name = "ToqueVida" if zona.position.x < CENTRO.x else "ToqueMana"
			z.position = zona.position
			z.size = zona.size
			z.mouse_filter = MOUSE_FILTER_STOP
			z.gui_input.connect(func(e: InputEvent) -> void:
				if (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed):
					mostrar_detalle())
			add_child(z)


func _capa(tex: Texture2D) -> TextureRect:
	var r := TextureRect.new()
	r.texture = tex
	r.size = TAM
	r.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(r)
	return r


func _rotulo(pos: Vector2, tam: Vector2, letra: int, color: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = tam
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", letra)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", TINTA)
	l.add_theme_constant_override("outline_size", 6)
	l.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(l)
	return l


static func _textura_vacia() -> Texture2D:
	var img := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	return ImageTexture.create_from_image(img)


## "gato_..." o "perro_...": orejas de gato o de perro sobre el retrato.
func poner_bando(raza: String) -> void:
	var b := "perro" if raza.begins_with("perro") else "gato"
	if b == bando:
		return
	bando = b
	if _frente != null:
		_frente.texture = load(_arte_frente())


func _arte_frente() -> String:
	return ARTE + ("frente_%s.png" % bando if orejas else "frente_liso.png")


func poner_retrato(tex: Texture2D) -> void:
	if _retrato != null and tex != null:
		_retrato.texture = tex


func poner_vida(actual: int, maximo: int) -> void:
	var f := clampf(float(actual) / maxi(maximo, 1), 0.0, 1.0)
	_vida_n = actual
	_max_vida = maximo
	_textos()
	if _vida >= 0.0 and f < _vida - 0.0005:
		# golpe: baja de una vez y la herida queda dorada un momento antes de vaciarse
		_golpe = 1.0
		_rastro = maxf(_rastro, _vida)
		if _tw_rastro != null:
			_tw_rastro.kill()
		_tw_rastro = create_tween()
		_tw_rastro.tween_interval(0.35)
		_tw_rastro.tween_property(self, "_rastro", f, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	elif _vida >= 0.0 and f - _vida >= CURA_MINIMA:
		_cura = 1.0
		_rastro = minf(_rastro, f)
	_vida = f


func poner_mana(actual: int, maximo: int) -> void:
	_mana = clampf(float(actual) / maxi(maximo, 1), 0.0, 1.0)
	_mana_n = actual
	_max_mana = maximo
	_textos()


## Muestra "actual / máximo" de la vida y el maná unos segundos (al tocar un colmillo en celular).
func mostrar_detalle() -> void:
	_detalle = DETALLE_SEGUNDOS
	_textos()


func _textos() -> void:
	texto_vida.text = _miles(_vida_n)
	texto_mana.text = _miles(_mana_n)
	if _panel_detalle != null:
		_panel_detalle.visible = _detalle > 0.0
		texto_detalle.text = "Vida  %s / %s\nManá  %s / %s" % [_miles(_vida_n), _miles(_max_vida), _miles(_mana_n), _miles(_max_mana)]


func poner_exp(actual: int, maximo: int) -> void:
	_mat_exp.set_shader_parameter("lleno", clampf(float(actual) / maxi(maximo, 1), 0.0, 1.0))


func poner_nivel(nivel: int) -> void:
	texto_nivel.text = "Nv %d" % nivel


## Se intentó una habilidad sin maná suficiente: el colmillo del maná parpadea rojo.
func avisar_sin_mana() -> void:
	_sin_mana = 1.0


func _process(delta: float) -> void:
	if _detalle > 0.0:
		_detalle -= delta
		if _detalle <= 0.0:
			_textos()
	_golpe = maxf(0.0, _golpe - delta * 3.0)
	_cura = maxf(0.0, _cura - delta * 1.4)
	_sin_mana = maxf(0.0, _sin_mana - delta * 1.6)
	var objetivo := 1.0 if _vida > 0.0 and _vida < VIDA_BAJA else 0.0
	_baja = move_toward(_baja, objetivo, delta * 2.5)
	_mat.set_shader_parameter("vida", maxf(_vida, 0.0))
	_mat.set_shader_parameter("mana", maxf(_mana, 0.0))
	_mat.set_shader_parameter("rastro", _rastro if _rastro > _vida else 0.0)
	_mat.set_shader_parameter("golpe", _golpe)
	_mat.set_shader_parameter("cura", _cura)
	_mat.set_shader_parameter("baja", _baja)
	_mat.set_shader_parameter("sin_mana", _sin_mana)


## 1812 -> "1.812"
static func _miles(n: int) -> String:
	var s := str(absi(n))
	var r := ""
	while s.length() > 3:
		r = "." + s.substr(s.length() - 3) + r
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + r
