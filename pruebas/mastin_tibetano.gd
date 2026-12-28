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


## La nieve es su escudo: sin burbuja, y se le va cayendo a medida que se gasta.
func _propias() -> void:
	print("la nieve es su escudo:")
	var v: Vivo = actor.vivo
	await _quieto(1.0)
	_lanzar("pelaje_de_nieve")
	await _espera(1.3)
	var es := Estados.si_hay(actor)
	var lleno: float = v._nevado
	_ok(es != null and es.escudo_queda() > 0.99 and not is_instance_valid(es._escudo_nodo) and lleno > 0.95, "le nieva encima (%.2f) y no lleva burbuja" % lleno)
	es.absorber(es.escudo_resto * 0.5)
	await _espera(0.7)
	_ok(v._nevado < lleno - 0.15 and v._nevado > 0.3, "un golpe le bota un poco (%.2f)" % v._nevado)
	es.absorber(es.escudo_resto + 5.0)
	await _espera(1.3)
	_ok(v._nevado == 0.0 and es.escudo_queda() == 0.0, "cuando se gasta, se le cae toda (%.2f)" % v._nevado)
	await _espera(4.0)
