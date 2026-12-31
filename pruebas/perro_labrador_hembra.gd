extends "res://pruebas/perro_labrador.gd"
## La Labrador: la misma prueba que el macho, con ella puesta.


func _init() -> void:
	super()
	sexo = "hembra"
	porte_ = 0.98                                          # 1,90
	emociones[emociones.find("Escarba")] = "Polilla"
