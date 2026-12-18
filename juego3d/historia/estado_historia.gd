extends RefCounted
## Progreso de la historia de cada personaje en este equipo (user://historia.cfg).
## Se usa con preload, sin class_name. Clave: cuenta + nombre del personaje.
##   visto   = ya leyó el libro de la intro
##   paso    = índice de la misión en juego/datos/historia.json ("misiones"); = cantidad -> capítulo terminado
const ARCHIVO := "user://historia.cfg"
const DATOS := "res://juego/datos/historia.json"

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


static func _cfg() -> ConfigFile:
	var cfg := ConfigFile.new()
	cfg.load(ARCHIVO)
	return cfg


static func visto() -> bool:
	return bool(_cfg().get_value(clave(), "visto", false))


static func marcar_visto() -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "visto", true)
	cfg.save(ARCHIVO)


static func paso() -> int:
	return int(_cfg().get_value(clave(), "paso", 0))


static func poner_paso(p: int) -> void:
	var cfg := _cfg()
	cfg.set_value(clave(), "paso", p)
	cfg.save(ARCHIVO)


static func bando() -> String:
	var r: Node = Engine.get_main_loop().root.get_node_or_null("Red")
	var b := "gatos"
	if r != null:
		b = str(r.personaje.get("bando", "gatos"))
	return b if datos().get("bandos", {}).has(b) else "gatos"


## Cambia {nombre}, {sabio}, {capitan}, {Capitan}, {a_capitan}, {capital}, {garras} y {Garras} por los del bando.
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
	return t
