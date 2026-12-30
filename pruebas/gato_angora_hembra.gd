extends "res://pruebas/gato_angora.gd"
## La Angora: la misma prueba que el macho, con ella puesta.


func _init() -> void:
	super()
	sexo = "hembra"
	porte_ = 0.93                                          # 1,80
	emociones[emociones.find("Polilla")] = "Vueltas"
