extends "res://pruebas/campamento_soldados.gd"
## El Zorrillo Granadero en el campamento de cada Lince Comando, con el repartidor de monstruos del juego (monstruos.gd): aparece con los demás soldados,
## pelea solo, después todos juntos un minuto con un gato que se mueve, y caen.
## graba_godot.py corre pruebas/zorrillo_campamento.tscn PRUEBA=1 MUNDO=1 QUIEN=lince_comando
##   (dónde ponerlo lo busca pruebas/zorrillo_granadero.tscn con LUGARES=1 MUNDO=1)


func _comprobar() -> void:
	leon.free()
	var linces := _puntos_de("lince_salvaje")
	var puntos := _puntos_de("zorrillo_granadero")
	_ok(puntos.size() == linces.size(), "hay %d en el mapa, para %d linces" % [puntos.size(), linces.size()])
	for k in linces.size():
		print("campamento del lince, isla de los %s:" % ["gatos", "perros"][k])
		await _repartir(linces[k])
		var z := _los("zorrillo_granadero")
		var l := _los("lince_salvaje") + _los("halcon_piloto") + _los("bisonte_blindado")
		_ok(z.size() == 1 and l.size() == 4, "aparecen él, el lince, los dos halcones y el bisonte (%d y %d)" % [z.size(), l.size()])
		for o in z:
			_bien_puesto(o)
		_esconde(l)
		await _pelea_en_el_mapa(z, 45.0)
		await _repartir(linces[k])
		await _pelea_en_el_mapa(_los("zorrillo_granadero") + _los("lince_salvaje") + _los("halcon_piloto") + _los("bisonte_blindado"), 60.0)
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)
