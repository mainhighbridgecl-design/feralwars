extends "res://pruebas/maine_coon.gd"
## El Mastín tibetano: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Acá se prende solo; en el juego lo prende sacarlo de Vivo.apagadas (juego3d/jugador/personaje_vivo.gd).


func _init() -> void:
	raza = "perro_mastin_tibetano"
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Mastín tibetano"
	marco_ = [Vector2i(1272, 1532), 2.62, Vector3(0.13, 1.10, 0.0), -0.12]      # más ancho, por la puerta
	habs = ["golpe_de_escudo", "provocar", "empujon", "coraza_de_montana", "bastion", "mazazo", "temblor", "golpe_sismico", "terremoto", "avalancha",
			"pelaje_de_nieve", "aullido_helado", "bola_de_nieve", "alud", "guardian_del_himalaya"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Mirilla", "Se_estira"]
