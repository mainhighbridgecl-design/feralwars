extends RefCounted
## Qué mascotas hay y qué hace cada una: juego/datos/mascotas.json (lo escribe herramientas/mascotas.py; el servidor lee el mismo).
const RUTA := "res://juego/datos/mascotas.json"
const ESCENAS := {"bastionte": "res://juego3d/mascotas/bastionte/bastionte.gd", "lumisan": "res://juego3d/mascotas/lumisan/lumisan.gd",
		"zarpamiel": "res://juego3d/mascotas/zarpamiel/zarpamiel.gd", "cromante": "res://juego3d/mascotas/cromante/cromante.gd",
		"astarco": "res://juego3d/mascotas/astarco/astarco.gd"}
## Lo que más pesa de cada una: se va cargando en otro hilo para que no haya un tirón cuando aparece.
const PESADO := {"bastionte": ["res://juego3d/mascotas/bastionte/Bastionte_V4.glb"], "lumisan": ["res://juego3d/mascotas/lumisan/Lumisan_V10.glb"],
		"zarpamiel": ["res://juego3d/mascotas/zarpamiel/Zarpamiel.glb", "res://juego3d/mascotas/zarpamiel/pelo.png"],
		"cromante": ["res://juego3d/mascotas/cromante/Cromante.glb", "res://juego3d/mascotas/cromante/dibujos.png", "res://juego3d/mascotas/cromante/celdas.png"],
		"astarco": ["res://juego3d/mascotas/astarco/Astarco.glb", "res://juego3d/mascotas/zarpamiel/pelo.png"]}

static var _todo := {}
static var _por_id := {}
static var _guardado := {}                                  # lo ya cargado (mientras haya una mascota de esas): id -> [recursos]


static func _leer() -> void:
	if not _todo.is_empty(): return
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
	_todo = d if d is Dictionary else {"reglas": {}, "mascotas": []}
	for m in _todo.get("mascotas", []): _por_id[str(m.id)] = m


static func reglas() -> Dictionary:
	_leer()
	return _todo.get("reglas", {})


static func todas() -> Array:
	_leer()
	return _todo.get("mascotas", [])


static func datos(id: String) -> Dictionary:
	_leer()
	return _por_id.get(id, {})


static func existe(id: String) -> bool: return not datos(id).is_empty()
static func nombre(id: String) -> String: return str(datos(id).get("nombre", id))
static func color(id: String) -> Color: return Color(str(datos(id).get("color", "#ffffff")))


## Un ataque de esa mascota, por su nombre: el básico, una habilidad o el fuerte. {} si no lo tiene.
static func ataque(id: String, cual: String) -> Dictionary:
	var m := datos(id)
	for a in [m.get("basico", {}), m.get("fuerte", {})] + m.get("habilidades", []):
		if str(a.get("id", "")) == cual: return a
	return {}


## Cuánto quita ese golpe, en % de su dueño (la parte: qué número de golpe es dentro del ataque).
static func pct(a: Dictionary, parte := 0) -> float:
	var p: Variant = a.get("pct", 0)
	if p is Dictionary: return float(p.get(str(parte), p.get("*", 0)))
	return float(p)


static func radio(a: Dictionary, parte := 0) -> float:
	return float(a.get("radio_parte", {}).get(str(parte), a.get("radio", 0)))


static func retrato(id: String) -> Texture2D:
	var ruta := "res://arte/hud/mascotas/%s.png" % id
	return load(ruta) as Texture2D if ResourceLoader.exists(ruta) else null


# ------------------------------------------------------------------ cargarla sin tirones
## Empieza a traer sus recursos en otro hilo.
static func pide(id: String) -> void:
	if not existe(id) or _guardado.has(id): return
	_guardado[id] = null
	for r in PESADO[id]: ResourceLoader.load_threaded_request(r)


## Si ya se puede crear sin que se pegue el juego.
static func lista(id: String) -> bool:
	if not existe(id): return false
	pide(id)
	if _guardado[id] != null: return true
	for r in PESADO[id]:
		if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return false
	var l := []
	for r in PESADO[id]:
		l.append(ResourceLoader.load_threaded_get(r) if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_LOADED else load(r))
	l.append(load(ESCENAS[id]))
	_guardado[id] = l
	return true


## La mascota (sin agregarla a ningún lado).
static func nueva(id: String) -> Node3D:
	return (load(ESCENAS[id]) as GDScript).new()


## Que no quede en memoria la que ya nadie usa.
static func suelta(menos: Array) -> void:
	for id in _guardado.keys():
		if _guardado[id] != null and not menos.has(id): _guardado.erase(id)
