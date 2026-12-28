extends RefCounted
## Progreso de la historia de cada personaje en este equipo (user://historia.cfg).
## Se usa con preload, sin class_name. Clave: cuenta + nombre del personaje.
##   visto   = ya leyó el libro de la intro
##   paso    = índice de la misión en juego/datos/historia.json ("misiones"); = cantidad -> capítulo terminado
##   version = versión de la cadena (2: el tutorial de aventura quedó dentro de las misiones del sabio)
##   cuenta  = avance de la misión actual (monstruos derrotados; en «Tres armas prestadas», dos marcas por clase: le pegó al muñeco y usó una habilidad)
##   base    = lo que tenía al empezarla (pociones); 1 si ya habló con el maestro para llevarse la prestada
const ARCHIVO := "user://historia.cfg"
const DATOS := "res://juego/datos/historia.json"
## Versión 1: 5 misiones (sabio, capitán, muñeco, capitán, sabio). Versión 2: 16, con el tutorial adentro.
## Versión 3: 17, con premios y la misión de la carta después de refinar (índice 9).
const VERSION := 3

## La escena del libro pone esto en true: el mundo abre con la llegada junto al sabio.
static var recien_leido := false
static var _datos := {}


static func datos() -> Dictionary:
	if _datos.is_empty():
		var f := FileAccess.open(DATOS, FileAccess.READ)
		if f:
			var d = JSON.parse_string(f.get_as_text())
			if d is Dictionary:
				_datos = d
	return _datos


static func clave() -> String:
	var r: Node = Engine.get_main_loop().root.get_node_or_null("Red")
	if r == null:
		return "local"
	var c := "%s_%s" % [str(r.usuario_id), str(r.nombre)]
	return c.validate_node_name().replace(" ", "_")


static var _guardado: ConfigFile = null

static func _cfg() -> ConfigFile:                         # se lee una vez: el avance se consulta varias veces por segundo
	if _guardado == null:
		_guardado = ConfigFile.new()
		_guardado.load(ARCHIVO)
	return _guardado


static func visto() -> bool:
	return bool(_cfg().get_value(clave(), "visto", false))


static func marcar_visto() -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "visto", true)
	cfg.save(ARCHIVO)


static func paso() -> int:
	var cfg := _cfg()
	var p := int(cfg.get_value(clave(), "paso", 0))
	var v := int(cfg.get_value(clave(), "version", 1))
	if v < VERSION:
		# en la versión 1 el paso 4 era volver con el sabio y el 5, el capítulo terminado: los dos siguen con
		# la cacería, la primera misión nueva (los pasos 0 a 3 son los mismos)
		if v < 2 and p >= 4:
			p = 4
		# versión 3: la misión de la carta entró en el índice 9; las de después corren un lugar
		elif v == 2 and p >= 9:
			p += 1
		cfg.set_value(clave(), "paso", p)
		cfg.set_value(clave(), "version", VERSION)
		cfg.save(ARCHIVO)
	return p


static func poner_paso(p: int) -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "paso", p)
	cfg.set_value(clave(), "version", VERSION)
	cfg.set_value(clave(), "cuenta", 0)
	cfg.set_value(clave(), "base", -1)
	cfg.save(ARCHIVO)


static func cuenta() -> int:
	return int(_cfg().get_value(clave(), "cuenta", 0))


static func poner_cuenta(n: int) -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "cuenta", n)
	cfg.save(ARCHIVO)


## Lo que tenía al empezar la misión (-1 = todavía no se anotó).
static func base() -> int:
	return int(_cfg().get_value(clave(), "base", -1))


static func poner_base(n: int) -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "base", n)
	cfg.save(ARCHIVO)


static func bando() -> String:
	var r: Node = Engine.get_main_loop().root.get_node_or_null("Red")
	var b := "gatos"
	if r != null:
		b = str(r.personaje.get("bando", "gatos"))
	return b if datos().get("bandos", {}).has(b) else "gatos"


## Cambia {nombre}, {sabio}, {capitan}, {Capitan}, {a_capitan}, {capital}, {garras}, {Garras} y los oficios de la
## plaza ({herrero}, {mercado}, {establo}, {maestro}, {mercader}) por los del bando, y {raza} y {clase} por las del personaje.
static func texto(t: String) -> String:
	var r: Node = Engine.get_main_loop().root.get_node_or_null("Red")
	var nom := "viajero"
	if r != null and str(r.nombre) != "":
		nom = str(r.nombre)
	var b: Dictionary = datos().get("bandos", {}).get(bando(), {})
	var sab: Dictionary = b.get("sabio", {})
	var cap: Dictionary = b.get("capitan", {})
	var trato := str(cap.get("trato", ""))
	t = t.replace("{nombre}", nom)
	t = t.replace("{sabio}", str(sab.get("nombre", "")))
	t = t.replace("{Capitan}", trato.substr(0, 1).to_upper() + trato.substr(1))
	t = t.replace("{capitan}", trato)
	t = t.replace("{a_capitan}", str(cap.get("a_trato", "")))
	t = t.replace("{capital}", str(b.get("capital", "")))
	var garras := str(b.get("garras", "garras"))
	t = t.replace("{Garras}", garras.substr(0, 1).to_upper() + garras.substr(1))
	t = t.replace("{garras}", garras)
	if r != null and r.progreso != null and ("{clase}" in t or "{raza}" in t):
		t = t.replace("{clase}", r.progreso.clase()).replace("{raza}", str(Progresion.datos_raza(r.progreso.raza).get("nombre", "")))
	var oficios: Dictionary = b.get("oficios", {})
	for k in oficios:
		t = t.replace("{%s}" % k, str(oficios[k]))
	return t
