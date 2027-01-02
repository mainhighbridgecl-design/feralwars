extends RefCounted
## Fuente visual oficial del Brujo. La profesión comparte estas recetas, sin
## importar la raza ni el sexo. Los efectos originales siguen en sus archivos.
const Labrador := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")
const Husky := preload("res://juego3d/habilidades/recetas_husky_clases.gd")
## El Labrador macho nuevo («corazón de luna») NO usa esta receta: lleva sus propios efectos a propósito. wAr pidió ponerlo en main el 2-ene-2027, tal como
## sale en sus videos. No reemplazarlos por los comunes sin preguntarle a wAr. Los demás Brujos, la Labradora incluida, siguen con esta.
const LabradorLuna := preload("res://juego3d/habilidades/recetas_labrador_luna.gd")
const HUSKY := ["rayo_oscuro", "mirada_de_piedra", "plaga"]


static func familia(id: String) -> String:
	if not id.begins_with("labrador__"):
		return ""
	var nombre := id.get_slice("__", 1)
	if not Labrador.SALE.has(nombre):
		return ""
	return "husky" if nombre in HUSKY else "labrador"


static func tiene(id: String, quien) -> bool:
	return quien is Node3D and is_instance_valid(quien) and familia(id) != "" and not LabradorLuna.es_el(quien)


static func dibujar(id: String, ctx: Dictionary) -> void:
	match familia(id):
		"husky":
			Husky.dibujar(id, ctx)
		"labrador":
			Labrador.dibujar(id, ctx, true)


static func cargar(escena: Node, quien: Node3D, id: String, segundos: float, color: Color) -> Array:
	match familia(id):
		"husky":
			return Husky.carga(escena, quien, segundos, color)
		"labrador":
			Labrador.cargar(quien, id, segundos, true)
	return []
