extends "res://pruebas/campamento_soldados.gd"
## La Hiena Punk en sus dos lugares del mapa, con el repartidor de monstruos del juego (monstruos.gd): aparece, pelea un minuto con un gato que se mueve y cae.
## graba_godot.py corre pruebas/hiena_punk_fortaleza.tscn PRUEBA=1 MUNDO=1 QUIEN=lince_comando


func _comprobar() -> void:
	leon.free()
	var puntos := _puntos_de("hiena_punk")
	_ok(puntos.size() == 2, "hay %d en el mapa" % puntos.size())
	for p in puntos:
		print("Hiena Punk en %.1f, %.1f:" % [p.x, p.z])
		await _repartir(p)
		var h := _los("hiena_punk")
		_ok(h.size() == 1, "aparece %d" % h.size())
		for o in h:
			_bien_puesto(o)
		await _pelea_en_el_mapa(h, 60.0)
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)
