extends RefCounted
## Las dos pieles del menú del personaje (panel_progreso.gd):
##   pergamino (predeterminada): marco de madera, hoja de pergamino, letra de libro antiguo, texto café.
##   oscuro: cristal azul oscuro con neón cian, títulos clásicos y texto moderno claro.
## Se usa con preload (const TemaUI := preload(...)), sin class_name: así no depende de la caché de clases del editor.
## La elección se guarda en user://ajustes.cfg, [interfaz] tema = "pergamino" | "oscuro".
## Arte: arte/hud/tema/ (herramientas/arte_temas.py). Fuentes: juego/fuentes/ (licencia OFL).

const AJUSTES := "user://ajustes.cfg"
const DIR := "res://arte/hud/tema/"

static var oscuro := false
static var _cargado := false
static var _fuentes := {}


static func cargar() -> void:
	if _cargado:
		return
	_cargado = true
	var cfg := ConfigFile.new()
	if cfg.load(AJUSTES) == OK:
		oscuro = str(cfg.get_value("interfaz", "tema", "pergamino")) == "oscuro"


static func poner(es_oscuro: bool) -> void:
	oscuro = es_oscuro
	_cargado = true
	var cfg := ConfigFile.new()
	cfg.load(AJUSTES)
	cfg.set_value("interfaz", "tema", "oscuro" if es_oscuro else "pergamino")
	cfg.save(AJUSTES)


# ------------------------------------------------------------------ colores (por papel)

## Texto normal.
static func texto() -> Color:
	return Color("e6eefc") if oscuro else Color("3d220b")

## Contorno del texto (y trazos oscuros).
static func contorno() -> Color:
	return Color("060a18") if oscuro else Color("f6e7c1")

## Acento: títulos, lo elegido, lo importante.
static func acento() -> Color:
	return Color("ffd66e") if oscuro else Color("8a5a00")

## Segundo acento: el color propio de la piel (cian / rojo lacre).
static func acento2() -> Color:
	return Color("00e5ff") if oscuro else Color("7a1418")

## Trazo oscuro de líneas y bordes dibujados.
static func trazo() -> Color:
	return Color("060a18") if oscuro else Color("4a2a0e")

static func gris() -> Color:
	return Color("8aa0c8") if oscuro else Color("7a6048")

static func rojo() -> Color:
	return Color("ff5f87") if oscuro else Color("a3262b")

static func verde() -> Color:
	return Color("43f5a0") if oscuro else Color("2f7a2f")

static func color_rareza(r: String) -> Color:
	if oscuro:
		return {"normal": Color("c0c8d8"), "superior": Color("4fb4ff"), "epico": Color("c77dff"),
				"legendario": Color("ffc94a")}.get(r, Color.WHITE)
	return {"normal": Color("6b6252"), "superior": Color("2f62a8"), "epico": Color("7a2fa8"),
			"legendario": Color("a06c00")}.get(r, Color.BLACK)

## Grosor del contorno de una letra de tamaño tam.
static func grosor_contorno(tam: int) -> int:
	return maxi(4, tam / 8) if oscuro else maxi(2, tam / 14)


# ------------------------------------------------------------------ fuentes

static func _fuente(clave: String) -> Font:
	if _fuentes.has(clave):
		return _fuentes[clave]
	var f: Font = null
	match clave:
		"titulo":
			f = load("res://juego/fuentes/Cardo-Bold.ttf")
		"libro":
			f = load("res://juego/fuentes/CrimsonText-SemiBold.ttf")
		"libro_cursiva":
			f = load("res://juego/fuentes/CrimsonText-Italic.ttf")
		"moderna", "moderna_negrita":
			var base: Font = load("res://juego/fuentes/Montserrat.ttf")
			var v := FontVariation.new()
			v.base_font = base
			var ts := TextServerManager.get_primary_interface()
			v.variation_opentype = {ts.name_to_tag("wght"): 800 if clave == "moderna_negrita" else 600}
			f = v
	_fuentes[clave] = f
	return f

## Letra de títulos (nombre del personaje, del objeto, de la pestaña).
static func fuente_titulo() -> Font:
	return _fuente("titulo")

## Letra del texto normal.
static func fuente_texto() -> Font:
	return _fuente("moderna") if oscuro else _fuente("libro")

## Letra de botones y números.
static func fuente_boton() -> Font:
	return _fuente("moderna_negrita") if oscuro else _fuente("titulo")

static func fuente_cursiva() -> Font:
	return _fuente("moderna") if oscuro else _fuente("libro_cursiva")

## Tema de Godot con la letra de la piel (lo heredan todos los controles del panel).
static func tema_godot() -> Theme:
	var t := Theme.new()
	t.default_font = fuente_texto()
	return t


# ------------------------------------------------------------------ texturas y cajas

static func tex(nombre: String) -> Texture2D:
	return load(DIR + nombre + ".png")

static func casilla(rareza: String) -> Texture2D:
	return tex(("casilla_osc_" if oscuro else "casilla_perg_") + rareza)

static func _caja_textura(nombre: String, margen: int, modulo: Color) -> StyleBoxTexture:
	var e := StyleBoxTexture.new()
	e.texture = tex(nombre)
	for m in ["texture_margin_left", "texture_margin_top", "texture_margin_right", "texture_margin_bottom"]:
		e.set(m, margen)
	e.content_margin_left = 20
	e.content_margin_right = 20
	e.modulate_color = modulo
	return e

## Caja de botones, filas y fichas. brillo: <1 apagada, 1 normal, ~1.25 encima, >=1.3 elegida.
static func caja(brillo: float) -> StyleBox:
	if not oscuro:
		var elegida := brillo >= 1.3
		var m := clampf(0.86 + (brillo - 1.0) * 0.35, 0.72, 1.06)
		var modulo := Color(m, m, m, 0.75 if brillo < 0.7 else 1.0)
		return _caja_textura("tarjeta_activa" if elegida else "tarjeta", 22, modulo)
	var e := StyleBoxFlat.new()
	e.set_corner_radius_all(16)
	e.set_border_width_all(2)
	e.content_margin_left = 20
	e.content_margin_right = 20
	if brillo >= 1.3:
		e.bg_color = Color(0.0, 0.75, 1.0, 0.16)
		e.border_color = Color(0.49, 0.99, 1.0, 0.85)
		e.shadow_color = Color(0.0, 0.9, 1.0, 0.3)
		e.shadow_size = 12
	elif brillo >= 1.15:
		e.bg_color = Color(0.6, 0.8, 1.0, 0.11)
		e.border_color = Color(0.6, 0.9, 1.0, 0.45)
	else:
		var a := clampf(0.07 * brillo, 0.03, 0.1)
		e.bg_color = Color(0.06, 0.09, 0.2, 0.75).lerp(Color(0.6, 0.8, 1.0, 1.0), a)
		e.border_color = Color(1, 1, 1, 0.14 if brillo >= 0.7 else 0.07)
	return e

## Pestaña del costado.
static func caja_pestana(activa: bool) -> StyleBox:
	if not oscuro:
		var e := _caja_textura("pestana_activa" if activa else "pestana", 24, Color.WHITE)
		e.content_margin_left = 58
		return e
	var f := StyleBoxFlat.new()
	f.set_corner_radius_all(18)
	f.content_margin_left = 58
	if activa:
		f.bg_color = Color(0.2, 0.45, 0.95, 0.32)
		f.set_border_width_all(2)
		f.border_color = Color(0.47, 0.94, 1.0, 0.8)
		f.shadow_color = Color(0.0, 0.9, 1.0, 0.35)
		f.shadow_size = 14
	else:
		f.bg_color = Color(1, 1, 1, 0.0)
	return f

## Botón principal (Equipar, Forjar, Comprar...): lacre rojo o cian brillante.
static func caja_principal(encima: bool) -> StyleBox:
	var f := StyleBoxFlat.new()
	f.set_corner_radius_all(8 if not oscuro else 4)
	f.content_margin_left = 20
	f.content_margin_right = 20
	if oscuro:
		f.bg_color = Color("3ff0ff") if encima else Color("00d4f0")
		f.shadow_color = Color(0.0, 0.9, 1.0, 0.5)
		f.shadow_size = 16 if encima else 10
		f.skew = Vector2(-0.18, 0)
	else:
		f.bg_color = Color("b3262b") if encima else Color("94191f")
		f.set_border_width_all(3)
		f.border_color = Color("3d0a0c")
		f.shadow_color = Color(0, 0, 0, 0.35)
		f.shadow_size = 6
		f.shadow_offset = Vector2(0, 3)
	return f

static func texto_principal() -> Color:
	return Color("031018") if oscuro else Color("f9e3b0")
