extends "res://pruebas/gato_negro.gd"
## La gata negra: la misma prueba que el macho, con ella puesta.


func _init() -> void:
	super()
	sexo = "hembra"
	if clase_ == "":
		emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Moneda", "Cascabel", "Se_estira"]
