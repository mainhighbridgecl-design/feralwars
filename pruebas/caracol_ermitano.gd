extends "res://pruebas/criatura_disenada.gd"
## El Caracol Ermitaño (herramientas/caracol_juego.py). En el mapa sigue siendo «caracol_barro».


func _criatura() -> Array:
	return ["caracol_ermitano", "caracol_barro", ["meditacion"]]


func _titulo() -> Array:
	return ["Caracol Ermitaño · Nv 18", "Reemplaza al Caracol de barro en la Ciénaga", 1.7, 4.8]


func _escenas() -> Array:
	return [
		["", "concha", 3.4, "corre", -62, 15, 8.4, 1.0, "Concha rodante", "Sal de la franja: va y vuelve", 0.0],
		["", "cuello", 2.8, "", -62, 12, 7.2, 1.1, "Cuello de resorte", "Un paso al lado cuando abre un ojo", 0.0],
		["", "gotas", 3.2, "", -50, 26, 8.6, 0.8, "Lluvia de un siglo", "Caen en orden", 0.0],
		["", "silencio", 2.6, "", -56, 14, 8.0, 1.2, "¡SILENCIO!", "Ponte a su espalda", 0.0],
	]
