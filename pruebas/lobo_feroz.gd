extends "res://pruebas/elite.gd"
## El Lobo feroz (minijefe de la Montaña, id lobo_alfa). Cómo se usa: ver pruebas/elite.gd.


func _init() -> void:
	quien = "lobo_alfa"
	titulo = "Lobo feroz"
	dist = 10.0
	normales = ["Hachazo", "Barrido"]
	quita = {
		"zarpazos": [2.2, 1.55, Vector3.BACK, 0.8], "comerte": [2.8, 1.9, Vector3.RIGHT, 0.6], "colmillos": [4.0, 1.35, Vector3.RIGHT, 0.6],
		"piedras": [4.0, 0.85, Vector3.RIGHT, 0.8], "oveja": [3.0, 1.35, Vector3.BACK, 0.8], "aullido": [4.0, 1.2, Vector3.RIGHT, 1.0],
		"soplare": [3.0, 2.6, Vector3.RIGHT, 0.6, [0.70, 2.38, 4.55]],
	}
