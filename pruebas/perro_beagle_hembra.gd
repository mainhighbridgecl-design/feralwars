extends "res://pruebas/perro_beagle.gd"
## La Beagle: la misma prueba que el macho, con ella puesta.


func _init() -> void:
	super()
	sexo = "hembra"
	porte_ = 0.90                                          # 1,75
	emociones[emociones.find("Galleta")] = "Petalo"
