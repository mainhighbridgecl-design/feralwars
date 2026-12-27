extends Control
## Placa del rival (dic 2026): vida e información del enemigo que atacas, en el estilo de los Colmillos de Luna.
## Medallón con el emblema de su rango (huella, zarpazos o corona) y su nivel en el broche (rojo si te supera
## por mucho), nombre, porcentaje, la barra de líquido con la herida dorada y el escudo, y sus estados activos.
## El dibujo mide 700 x 150; interfaz.gd la coloca y escala distinto en PC y en celular.

const TAM := Vector2(700, 150)
const ARTE := "res://arte/hud/colmillos/"
const SHADER := preload("res://juego/hud/placa_rival.gdshader")
const BARRA := Rect2(146, 62, 506, 36)
const VIDA_BAJA := 0.25
const TINTA := Color(0.08, 0.06, 0.08)
## Estados que se muestran, con su nombre corto y su color.
const ESTADOS := {
	"quemado": ["Quemado", Color("ff8a3d")], "veneno": ["Veneno", Color("8be04e")], "maldito": ["Maldito", Color("b77cff")],
	"congelado": ["Congelado", Color("8fd8ff")], "frenado": ["Frenado", Color("8fd8ff")], "aturdido": ["Aturdido", Color("ffe066")],
	"paralizado": ["Paralizado", Color("ffe23f")],
	"derribado": ["Derribado", Color("ffe066")], "elevado": ["Elevado", Color("bfe6ff")], "enredado": ["Enredado", Color("7fcf5a")], "petrificado": ["Piedra", Color("c9c9cf")],
	"cegado": ["Cegado", Color("d7d7e6")], "debilitado": ["Débil", Color("b0b4c4")], "marcado": ["Marcado", Color("ff5c5c")],
	"pulgas": ["Pulgas", Color("a3e05e")], "aterrorizado": ["Miedo", Color("c6a3ff")], "provocado": ["Provocado", Color("ff6a5c")],
}

var nivel_jugador := 0
var nombre: Label
var rango: Label
var nivel: Label
var porcentaje: Label
var numeros: Label
var _emblema: TextureRect
var _estados: HBoxContainer
var _mat: ShaderMaterial
var _vida := -1.0
var _rastro := 0.0
var _tw: Tween
var _golpe := 0.0
var _baja := 0.0
var _clave_estados := ""


func _ready() -> void:
	size = TAM
	mouse_filter = MOUSE_FILTER_IGNORE
	var fondo := TextureRect.new()
	fondo.texture = load(ARTE + "placa_rival.png")
	fondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fondo.stretch_mode = TextureRect.STRETCH_SCALE
	fondo.size = TAM
	fondo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fondo)
	var barra := ColorRect.new()
	barra.name = "Barra"
	barra.position = BARRA.position
	barra.size = BARRA.size
	barra.mouse_filter = MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = SHADER
	_mat.set_shader_parameter("tam", BARRA.size)
	barra.material = _mat
	add_child(barra)
	_emblema = TextureRect.new()
	_emblema.position = Vector2(74, 75) - Vector2(42, 42)
	_emblema.size = Vector2(84, 84)
	_emblema.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_emblema.stretch_mode = TextureRect.STRETCH_SCALE
	_emblema.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_emblema)
	nivel = _rotulo(Vector2(34, 122), Vector2(80, 26), 17, Color("ffd678"), HORIZONTAL_ALIGNMENT_CENTER)
	rango = _rotulo(Vector2(150, 20), Vector2(120, 36), 19, Color("ffcb73"), HORIZONTAL_ALIGNMENT_LEFT)
	nombre = _rotulo(Vector2(150, 18), Vector2(400, 40), 27, Color("fff3db"), HORIZONTAL_ALIGNMENT_LEFT)
	porcentaje = _rotulo(Vector2(560, 18), Vector2(92, 40), 27, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT)
	numeros = _rotulo(BARRA.position, BARRA.size, 19, Color("fff3db"), HORIZONTAL_ALIGNMENT_CENTER)
	_estados = HBoxContainer.new()
	_estados.position = Vector2(150, 102)
	_estados.size = Vector2(500, 28)
	_estados.add_theme_constant_override("separation", 6)
	_estados.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_estados)


func _rotulo(pos: Vector2, tam: Vector2, letra: int, color: Color, alin: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = tam
	l.horizontal_alignment = alin
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	l.add_theme_font_size_override("font_size", letra)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", TINTA)
	l.add_theme_constant_override("outline_size", 5)
	l.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(l)
	return l


## Nuevo objetivo: nombre, rango (emblema), nivel con su color según la diferencia con el tuyo.
func poner_objetivo(o: Node) -> void:
	var d: Dictionary = o.datos
	var r := str(d.get("rango", "normal"))
	_emblema.texture = load(ARTE + "emblema_%s.png" % (r if r in ["jefe", "minijefe"] else "normal"))
	rango.text = {"jefe": "JEFE", "minijefe": "MINIJEFE"}.get(r, "")
	rango.add_theme_color_override("font_color", Color("ffcb73") if r == "jefe" else Color("ff9a6b"))
	var ancho_rango := 0.0
	if rango.text != "":
		ancho_rango = rango.get_theme_default_font().get_string_size(rango.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 12.0
	nombre.position.x = 150.0 + ancho_rango
	nombre.size.x = 408.0 - ancho_rango
	nombre.text = str(d.get("nombre", ""))
	var n := int(d.get("nivel", 1))
	nivel.text = "Nv %d" % n
	var dif := n - nivel_jugador
	var color := Color("ffd678")
	if nivel_jugador > 0:
		if dif >= 5: color = Color("ff6a5c")
		elif dif >= 2: color = Color("ffa04d")
		elif dif <= -5: color = Color("a8acb8")
	nivel.add_theme_color_override("font_color", color)
	_vida = -1.0
	_rastro = 0.0
	_clave_estados = "-"


## Vida, escudo y estados del objetivo (cada cuadro mientras la placa se ve).
func actualizar(o: Node) -> void:
	var f := clampf(float(o.vida) / maxf(float(o.vida_max), 1.0), 0.0, 1.0)
	if _vida >= 0.0 and f < _vida - 0.0005:
		_golpe = 1.0
		_rastro = maxf(_rastro, _vida)
		if _tw != null:
			_tw.kill()
		_tw = create_tween()
		_tw.tween_interval(0.3)
		_tw.tween_property(self, "_rastro", f, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	elif f > _vida:
		_rastro = minf(_rastro, f)
	_vida = f
	numeros.text = "%s / %s" % [_miles(int(ceilf(o.vida))), _miles(int(o.vida_max))]
	porcentaje.text = "%d%%" % ceili(f * 100.0)
	var e := Estados.si_hay(o)
	_mat.set_shader_parameter("escudo", clampf(e.escudo_resto / maxf(float(o.vida_max), 1.0), 0.0, 1.0 - f) if e != null else 0.0)
	_poner_estados(e)


func _poner_estados(e: Estados) -> void:
	var lista := []
	if e != null:
		var ahora := e._ahora()
		for tipo in e.activos:
			if ESTADOS.has(tipo):
				lista.append([tipo, maxi(1, ceili(float(e.activos[tipo].get("hasta", ahora)) - ahora))])
	lista = lista.slice(0, 5)
	var clave := str(lista)
	if clave == _clave_estados:
		return
	_clave_estados = clave
	for h in _estados.get_children():
		h.queue_free()
	for par in lista:
		var info: Array = ESTADOS[par[0]]
		var chip := PanelContainer.new()
		chip.mouse_filter = MOUSE_FILTER_IGNORE
		var st := StyleBoxFlat.new()
		st.bg_color = Color("0b1220e6")
		st.border_color = info[1]
		st.set_border_width_all(2)
		st.set_corner_radius_all(9)
		st.content_margin_left = 8
		st.content_margin_right = 8
		chip.add_theme_stylebox_override("panel", st)
		var l := Label.new()
		l.text = "%s %ds" % [info[0], par[1]]
		l.add_theme_font_size_override("font_size", 15)
		l.add_theme_color_override("font_color", info[1])
		chip.add_child(l)
		_estados.add_child(chip)


func _process(delta: float) -> void:
	_golpe = maxf(0.0, _golpe - delta * 3.0)
	_baja = move_toward(_baja, 1.0 if _vida > 0.0 and _vida < VIDA_BAJA else 0.0, delta * 2.5)
	_mat.set_shader_parameter("vida", maxf(_vida, 0.0))
	_mat.set_shader_parameter("rastro", _rastro if _rastro > _vida else 0.0)
	_mat.set_shader_parameter("golpe", _golpe)
	_mat.set_shader_parameter("baja", _baja)


static func _miles(n: int) -> String:
	var s := str(absi(n))
	var r := ""
	while s.length() > 3:
		r = "." + s.substr(s.length() - 3) + r
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + r
