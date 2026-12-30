extends "res://pruebas/criatura_disenada.gd"
## El Heraldo Cabrío V6 (herramientas/heraldo_juego.py). En el mapa sigue siendo «heraldo_cabrio».


func _criatura() -> Array:
	return ["heraldo_abismo", "heraldo_cabrio", []]


func _titulo() -> Array:
	return ["Heraldo Cabrío · Nv 68", "El modelo V6, en el Valle de las Sombras", 2.4, 6.4]


func _escenas() -> Array:
	return [
		["", "sello", 4.0, "", -58, 16, 9.0, 1.2, "Sello del abismo", "Sal del círculo antes de que se cierre", 0.0],
		["", "fuego", 4.6, "corre", -60, 15, 9.4, 1.2, "Fuego negro", "Sale del centro del sello", 0.0],
		["", "liturgia", 4.0, "", -54, 18, 9.6, 1.4, "Liturgia", "El fuego llega al final de la frase", 0.0],
	]
