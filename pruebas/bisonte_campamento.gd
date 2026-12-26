extends "res://pruebas/campamento_soldados.gd"
## El Bisonte Blindado en el campamento de cada Lince Comando, con el repartidor de monstruos del juego (monstruos.gd): aparece con el lince y sus
## halcones, pelean todos juntos un minuto con un gato que se mueve y caen.
## graba_godot.py corre pruebas/bisonte_campamento.tscn PRUEBA=1 MUNDO=1 QUIEN=lince_comando
##   LUGARES=1 busca dónde ponerlo junto a cada lince (el resultado va en SUELTOS, en campamentos.py)


func _comprobar() -> void:
	if OS.get_environment("LUGARES") != "":
		_lugares()
		get_tree().quit()
		return
	leon.free()
	var linces := _puntos_de("lince_salvaje")
	var puntos := _puntos_de("bisonte_blindado")
	_ok(puntos.size() == linces.size(), "hay %d en el mapa, para %d linces" % [puntos.size(), linces.size()])
	for k in linces.size():
		print("campamento del lince, isla de los %s:" % ["gatos", "perros"][k])
		await _repartir(linces[k])
		var b := _los("bisonte_blindado")
		var l := _los("lince_salvaje") + _los("halcon_piloto")
		_ok(b.size() == 1 and l.size() == 3, "aparecen él, el lince y los dos halcones (%d y %d)" % [b.size(), l.size()])
		for o in b:
			_bien_puesto(o)
		await _pelea_en_el_mapa(b, 45.0)
		await _repartir(linces[k])
		await _pelea_en_el_mapa(_los("bisonte_blindado") + _los("lince_salvaje") + _los("halcon_piloto"), 60.0)
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Él corre 8 bloques de una vez: necesita parejo alrededor, y que no lo tape un árbol.
func _lugares() -> void:
	for lince in _puntos_de("lince_salvaje"):
		_ir_a(lince)
		print("lince en %.1f, %.1f · alto %.1f · terreno parejo %d %%" % [lince.x, lince.z, centro.y, _parejo(centro, 6)])
		var lista := []
		for x in range(-13, 14):
			for z in range(-13, 14):
				var c := _piso(Vector3(floorf(lince.x) + x + 0.5, 0, floorf(lince.z) + z + 0.5))
				var d := Vector2(c.x - lince.x, c.z - lince.z).length()
				if d < 5.0 or d > 13.0 or absf(c.y - centro.y) > 3.1 or arena.es_agua_o_lava(arena.celda_de(c)):
					continue
				var cerca := 99.0
				for p in todos:
					if p[0] != "bisonte_blindado":
						cerca = minf(cerca, Vector2(p[1].x - c.x, p[1].z - c.z).length())
				if cerca >= 4.0:
					lista.append([_parejo(c, 6) - absf(d - 7.0) * 2.0 + minf(cerca, 7.0) * 2.0, c, d, cerca])
		lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		var ya := []
		for q in lista:
			if ya.all(func(v: Vector3) -> bool: return v.distance_to(q[1]) > 3.0) and ya.size() < 10:
				ya.append(q[1])
				print("  (\"bisonte_blindado\", %.1f, %.1f) · parejo %d %% · alto %.1f · a %.1f del lince y a %.1f del más cercano" % [q[1].x, q[1].z, _parejo(q[1], 6), q[1].y, q[2], q[3]])
