extends "res://pruebas/salamandra_malabarista.gd"
## El Cuervo Agorero (juego3d/combate/cuervo_agorero.gd). Abrir pruebas/cuervo_agorero.tscn y darle F6: las mismas teclas que tecnicas.gd.
## En el mapa sigue siendo «cuervo». Sin mirar: graba_godot.py corre pruebas/cuervo_agorero.tscn PRUEBA=1 [MUNDO=1] [SUYO=1]


func _criatura() -> Array:
	return ["cuervo_agorero", "cuervo", []]


## De las cartas no se sale corriendo: se camina hasta el espacio entre dos.
func _probar(id: String, esquiva := "", lejos := -1.0) -> Dictionary:
	if id != "cartas" or esquiva != "si":
		return await super(id, esquiva, lejos)
	var fijo := [-1.0]
	var r: Dictionary = await _con(id, Vector3(0, 0, _lejos(tabla["ataques"][id])), func(t: float) -> void:
		if kit._fijo and fijo[0] < 0.0:
			fijo[0] = t
		var p := actor.global_position - leon.global_position
		var d: Vector3 = kit._dir.rotated(Vector3.UP, deg_to_rad(10.0)) * p.length() - p
		d.y = 0.0
		_andar(d.normalized() if fijo[0] >= 0.0 and t > fijo[0] + 0.35 and d.length() > 0.1 and kit._nombre == id else Vector3.ZERO))
	return {"golpes": [] if r.n == 0 else [r.danio], "sin": 0.0, "fijo": fijo[0]}


func _lo_suyo() -> void:
	print("lo que solo hace él:")
	var r := {}
	for q in [["aletazo", 100.0, false], ["aletazo", 30.0, true], ["graznido", 90.0, false], ["graznido", 20.0, true], ["cartas", 10.0, false], ["cartas", 20.0, true], ["cartas", 50.0, false]]:
		var listo := [false]
		var d := 4.0 if q[0] == "cartas" else 1.6
		r = await _con(q[0], Vector3(0, 0, d), func(_t: float) -> void:
			if kit._fijo and not listo[0]:
				listo[0] = true
				_pon(Vector3(sin(deg_to_rad(q[1])), 0, cos(deg_to_rad(q[1]))) * d))
		_ok((r.n > 0) == q[2], "%s: a %d grados de su frente %s" % [q[0], q[1], "le pega y deja " + ", ".join(r.estados) if r.n > 0 else "no le pega"])
	var mala := 0
	for k in 24:
		r = await _con("cartas", Vector3(0, 0, 4.0), func(_t: float) -> void:
			if kit._fijo:
				actor.colocar(_piso(centro + Vector3(-4.0, 0, -2.0))))
		if kit._nombre == "panico":
			mala += 1
			var v: float = leon.vida
			leon.recibir_golpe(100)
			if absf(v - leon.vida - 125.0) > 1.0:
				_ok(false, "en pánico recibe %d de 100" % int(v - leon.vida))
			var t := 0.0
			while kit._nombre == "panico" and t < 6.0:
				await ultimo.listo
				t += get_process_delta_time()
			if t < 2.0 or t > 3.0:
				_ok(false, "el pánico dura %.1f s" % t)
	_ok(mala >= 2 and mala <= 18, "La carta mala le salió a él %d de 24 veces que falló, y recibe un cuarto más" % mala)
	r = await _con("cartas", Vector3(0, 0, 4.0))
	_ok(r.n == 1 and kit._nombre != "panico", "Cartas: si da, no le sale la mala (quita %.2f)" % r.danio)


func _titulo() -> Array:
	return ["Cuervo Agorero · Nv 5", "Reemplaza al Cuervo en Pueblo Tejado", 1.2, 3.8]


func _escenas() -> Array:
	return [
		["", "cartas", 4.4, "entre", -50, 20, 7.8, 0.8, "Tres cartas", "Pasa entre dos: si falla, a veces la mala le sale a él", 2.6],
		["", "maleficio", 2.8, "", -58, 15, 6.6, 0.9, "Maleficio", "Sal del sello antes de que caigan", 0.0],
		["", "picada", 3.6, "corre", -62, 14, 7.0, 1.0, "Picada", "Muévete cuando se da vuelta en el aire", 0.0],
		["", "graznido", 1.8, "", -56, 11, 5.6, 1.0, "Graznido maldito", "¡CRAAA! Sales corriendo del susto", 0.2],
	]
