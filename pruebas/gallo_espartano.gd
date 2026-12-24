extends "res://pruebas/elite.gd"
## El Gallo espartano (minijefe del Pueblo, id gallo_bravo) y su tropa. Cómo se usa: ver pruebas/elite.gd.


func _init() -> void:
	quien = "gallo_bravo"
	titulo = "Gallo espartano"
	dist = 10.0
	normales = ["Estocada", "Barrido"]
	quita = {
		"escudazo": [2.0, 1.0, Vector3.BACK, 0.8], "doble": [2.4, 1.4, Vector3.RIGHT, 0.6], "patada": [2.2, 1.25, Vector3.BACK, 0.8],
		"espolonazo": [2.6, 1.45, Vector3.BACK, 0.9], "jabalina": [5.2, 1.1, Vector3.RIGHT, 0.6], "volador": [3.5, 0.8, Vector3.LEFT, 0.8],
		"lluvia": [3.0, 0.85, Vector3.BACK, 0.9], "falange": [2.4, 1.75, Vector3.BACK, 1.0], "testudo": [2.4, 1.45, Vector3.BACK, 1.0],
		"canto": [2.6, 2.6, Vector3.BACK, 1.4, [1.2]],
	}


## La tropa: están los cinco, no se separan del general, no entran al agua y se van con él.
func _lo_suyo() -> void:
	print("la tropa:")
	_nuevo()
	var kit = raton._kit
	_acomodar(3.0)
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	var tarda: float = await _hasta(12.0, func() -> bool: return kit.tropa.pollos.size() == 5)
	_ok(tarda >= 0.0, "llegan los cinco (a los %.1f s)" % tarda)
	var lejos := [0.0]
	var hacen := {}
	await _espera(20.0, func(_t: float) -> void:
		for p in kit.tropa.pollos:
			hacen[p.clip] = true
			lejos[0] = maxf(lejos[0], Vector2(p.n.global_position.x - raton.global_position.x, p.n.global_position.z - raton.global_position.z).length()))
	_ok(lejos[0] < 7.5 and hacen.size() >= 3, "lo siguen (el que más se alejó, a %.1f bloques) y hacen %s" % [lejos[0], str(hacen.keys())])
	_acomodar(3.0)
	kit._hacer("volador", 0.1)
	var sube_ := [0.0]
	await _espera(3.4, func(_t: float) -> void: sube_[0] = maxf(sube_[0], kit.tropa.pollos[2].n.global_position.y - centro.y))
	_ok(sube_[0] > 1.0 and kit.tropa.pollos[2].n.global_position.y - centro.y < 0.8, "Casquete viaja arriba del escudo (a %.1f bloques) y vuelve al piso" % sube_[0])
	_acomodar(2.0)
	kit._hacer("testudo", 0.1)
	await _espera(1.6)
	var v0: float = raton.vida
	raton.recibir_golpe(100)
	var entro := v0 - float(raton.vida)
	await _espera(2.6)
	v0 = raton.vida
	raton.recibir_golpe(100)
	_ok(entro == 30.0 and v0 - float(raton.vida) == 100.0, "debajo del domo de 100 le entran %d; afuera, %d" % [entro, v0 - float(raton.vida)])
	raton.recibir_golpe(int(raton.vida_max) + 1)
	await _espera(5.4)
	_ok(not is_instance_valid(raton) or not kit.tropa.visible, "cuando se va, se van con él")
	await _espera(2.0)
