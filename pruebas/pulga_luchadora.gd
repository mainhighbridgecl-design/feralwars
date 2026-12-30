extends "res://pruebas/criatura_disenada.gd"
## La Pulga Luchadora (herramientas/pulga_juego.py). En el mapa sigue siendo «pulga_gigante».


func _criatura() -> Array:
	return ["pulga_luchadora", "pulga_gigante", ["destello"]]


func _titulo() -> Array:
	return ["Pulga Luchadora · Nv 17", "Reemplaza a la Pulga gigante en la Ciénaga", 1.5, 4.4]


func _escenas() -> Array:
	return [
		["", "resortera", 3.6, "corre", -62, 14, 8.0, 1.1, "Resortera", "Sal de la franja: vuela en línea recta", 0.0],
		["", "avion", 1.6, "", -60, 13, 6.6, 1.2, "Avión", "Aléjate cuando abre los cuatro brazos", 0.0],
		["", "ronchas", 3.2, "", -52, 24, 8.2, 0.8, "Ronchas", "Revientan en orden", 0.0],
		["", "siglo", 2.2, "corre", -40, 24, 11.0, 1.4, "La caída del siglo", "Tres, dos, uno: sal del círculo grande", 0.0],
	]
