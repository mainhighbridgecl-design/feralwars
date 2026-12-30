extends "res://pruebas/criatura_disenada.gd"
## El Armadillo Caballero y Miga, su escudera (herramientas/armadillo_juego.py). En el mapa sigue siendo «armadillo_acorazado».


func _criatura() -> Array:
	return ["armadillo_caballero", "armadillo_acorazado", []]


func _titulo() -> Array:
	return ["Armadillo Caballero · Nv 20", "Reemplaza al Armadillo Acorazado en las fortalezas", 2.0, 5.6]


func _escenas() -> Array:
	return [
		["", "justa", 4.6, "corre", -64, 15, 10.0, 1.2, "Justa de verdad", "Sal de la franja: Miga no dobla", 0.0],
		["", "topo", 3.6, "corre", -56, 18, 8.6, 1.0, "Desde abajo", "Corre cuando la tierra deja de seguirte", 0.0],
		["", "muralla", 2.6, "", -44, 28, 9.4, 1.0, "Muralla de escudos", "Pasa por uno de los tres huecos", 0.0],
		["", "caballo", 4.8, "corre", -62, 16, 13.0, 1.4, "El caballo de la colonia", "Cruza la franja y sal por el costado", 0.0],
	]
