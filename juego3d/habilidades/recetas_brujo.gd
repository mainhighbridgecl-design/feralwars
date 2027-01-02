extends RefCounted
## Fuente visual oficial del Brujo. La profesión comparte estas recetas, sin
## importar la raza ni el sexo. Los efectos originales siguen en sus archivos.
const Labrador := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")
const Husky := preload("res://juego3d/habilidades/recetas_husky_clases.gd")
const HUSKY := ["rayo_oscuro", "mirada_de_piedra", "plaga"]


static func familia(id: String) -> String:
	if not id.begins_with("labrador__"):
		return ""
	var nombre := id.trim_prefix("labrador__")
	if not Labrador.SALE.has(nombre):
		return ""
	return "husky" if nombre in HUSKY else "labrador"


static func tiene(id: String, quien) -> bool:
	return quien is Node3D and is_instance_valid(quien) and familia(id) != ""


static func dibujar(id: String, ctx: Dictionary) -> void:
	match familia(id):
		"husky":
			Labrador.cortar(ctx["quien"])
			Husky.dibujar(id, ctx)
		"labrador":
			Labrador.dibujar(id, ctx, true)


static func cargar(escena: Node, quien: Node3D, id: String, segundos: float, color: Color) -> Array:
	match familia(id):
		"husky":
			Labrador.cortar(quien)
			return Husky.carga(escena, quien, segundos, color)
		"labrador":
			Labrador.cargar(quien, id, segundos, true)
	return []


## Al terminar el casteo, todas las razas avanzan juntas hasta el cuadro del golpe.
static func soltar_carga(quien: Node3D) -> void:
	var m = quien.get_meta("magia_cargando", null)
	if is_instance_valid(m) and m is Labrador.Maleficio:
		m.soltando = true
		m.ritmo = 1.0


static func tiro(padre: Node, quien: Node3D, desde: Vector3, hasta: Vector3, al_llegar: Callable, elemento: String, segundos: float) -> float:
	return Labrador.tiro(padre, quien, hasta, al_llegar, elemento, segundos, desde)
