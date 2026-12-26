extends "res://pruebas/campamento_soldados.gd"
## La Hiena Carroñera en sus dos lugares del mapa, con el repartidor de monstruos del juego (monstruos.gd): aparece con sus tres soldados, pelea un minuto con un
## gato que se mueve y cae. graba_godot.py corre pruebas/hiena_carronera_fortaleza.tscn PRUEBA=1 MUNDO=1 QUIEN=lince_comando


func _comprobar() -> void:
	leon.free()
	var puntos := _puntos_de("hiena_carronera")
	_ok(puntos.size() == 2, "hay %d en el mapa" % puntos.size())
	for p in puntos:
		print("Hiena Carroñera en %.1f, %.1f:" % [p.x, p.z])
		await _repartir(p)
		var h := _los("hiena_carronera")
		_ok(h.size() == 1, "aparece %d" % h.size())
		for o in h:
			_bien_puesto(o)
			var t = o._kit._tropa
			_ok(t != null and t._s.size() == 3, "  la acompañan sus tres soldados")
		await _pelea_en_el_mapa(h, 60.0)
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)
