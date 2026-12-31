extends "res://pruebas/criatura_disenada.gd"
## La Rata de granero (herramientas/rata_juego.py). En el mapa sigue siendo «rata_granero».


func _criatura() -> Array:
	return ["rata_granjera", "rata_granero", []]


func _titulo() -> Array:
	return ["Rata de granero · Nv 8", "Reemplaza a la de cajas en Pueblo Tejado", 1.3, 4.0]


func _escenas() -> Array:
	return [
		["", "embestida", 3.6, "corre", -62, 14, 7.6, 1.0, "Embestida", "Hazte a un lado cuando rasca el piso", 0.0],
		["", "lanzamiento", 2.6, "", -62, 12, 6.8, 1.0, "La horca con soga", "Vuela derecho y te trae de vuelta", 0.0],
		["", "caida", 3.2, "corre", -56, 18, 8.0, 1.2, "Caída del cielo", "Corre cuando la marca deja de seguirte", 0.0],
		["", "peste", 1.8, "", -52, 12, 5.8, 1.0, "Estornudo", "Ponte a su espalda mientras toma aire", 0.2],
	]
