extends "res://pruebas/maine_coon.gd"
## La Maine Coon hembra: la misma prueba que el macho (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con ella puesta.
## Acá se prende sola; en el juego la prende Vivo.hembras (juego3d/jugador/personaje_vivo.gd).


func _init() -> void:
	sexo = "hembra"
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Caja", "Acecha", "Se_afila"]
