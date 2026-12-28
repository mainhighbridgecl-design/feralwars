extends "res://pruebas/hiena_punk.gd"
## La Salamandra Malabarista peleando con sus técnicas (juego3d/combate/salamandra_malabarista.gd). Abrir pruebas/salamandra_malabarista.tscn y darle
## F6: las mismas teclas que tecnicas.gd. En el mapa sigue siendo «salamandra_lava»: ocupa los lugares, el botín y la carta de la que reemplaza.
## Sin mirar: graba_godot.py corre pruebas/salamandra_malabarista.tscn PRUEBA=1 [MUNDO=1] [SUYO=1 = solo lo que hace ella]
## Video: graba_godot.py video pruebas/salamandra_malabarista.tscn sala.avi 1280x720 PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const EN_EL_MAPA := "salamandra_lava"
const SUYOS := ["luz_roja", "foquitazo", "aplausos", "gran_final", "cinco"]      # se prueban con lo suyo


func _ready() -> void:
	OS.set_environment("QUIEN", "salamandra_malabarista")
	calidad = int(OS.get_environment("CALIDAD"))
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_salamandra_malabarista.json"))[quien]
	ficha = tabla["ficha"].duplicate()
	ficha["id"] = EN_EL_MAPA
	ficha["malla"] = quien
	if leon != null and is_instance_valid(leon):
		leon.free()
	leon = Monstruo.new()
	arena.add_child(leon)
	leon.mundo = arena
	leon.jugador = actor
	leon.capa = control
	leon.preparar(ficha, centro)
	leon.poner_calidad(calidad)
	kit = leon._kit
	if OS.get_environment("PRUEBA") != "" and not _todos:
		for id in SUYOS:
			tabla["ataques"].erase(id)
		tabla["ataques"]["lluvia"]["total"] = 0.5          # sus círculos caen repartidos: al que está quieto le toca al menos uno
		tabla["ataques"]["rebote"]["total"] = 0.7          # y de los tres botes, dos


func _donde() -> Vector3:
	if OS.get_environment("LUGAR") != "":
		var q := OS.get_environment("LUGAR").split(",")
		return Vector3(float(q[0]), 0, float(q[1]))
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
		for p in JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos:
			if p.tipo == EN_EL_MAPA:
				return Vector3(p.x, 0, p.z)
	return super()


# ------------------------------------------------------------------ lo que solo hace ella

func _lo_suyo() -> void:
	print("lo que solo hace ella:")
	var r: Dictionary = await _con("cinco", Vector3(0, 0, 4.3))
	_ok(r.n >= 4 and "quemado" in r.estados, "Cinco al hilo: parado le llegan %d (quita %.2f)" % [r.n, r.danio])
	r = await _con("cinco", Vector3(0, 0, 4.3), func(_t: float) -> void:
		_andar(Vector3.RIGHT if kit._fijo and kit._nombre == "cinco" else Vector3.ZERO))
	_ok(r.n == 0, "Cinco al hilo: corriendo de lado no le llega ninguna (%d)" % r.n)
	var va := [0]
	r = await _con("cinco", Vector3(0, 0, 4.3), func(_t: float) -> void:
		if kit._t > 0.95 and va[0] == 0:                     # se corre de la primera y se vuelve a parar: las demás lo siguen
			va[0] = 1
			_pon(Vector3(2.4, 0, 3.4)))
	_ok(r.n >= 1, "Cinco al hilo: al que se corre y se para, las que siguen lo buscan (%d)" % r.n)
	# la luz roja
	r = await _con("luz_roja", Vector3(0, 0, 3.0))
	_ok(r.n == 0, "Luz roja: quieto no le pasa nada")
	r = await _con("luz_roja", Vector3(0, 0, 3.0), func(_t: float) -> void:
		_andar(Vector3.RIGHT if kit._t < float(tabla["ataques"]["luz_roja"]["quieto"]["desde"]) + 0.25 else Vector3.ZERO))
	_ok(r.n == 0, "Luz roja: el que venía caminando alcanza a frenar")
	for q in ["camina", "salta", "pega"]:
		r = await _con("luz_roja", Vector3(0, 0, 1.7), func(_t: float) -> void:
			if kit._nombre != "luz_roja" or kit._t < float(tabla["ataques"]["luz_roja"]["quieto"]["desde"]) + 0.7 or kit._castigo:
				actor.entrada = Vector2.ZERO
			elif q == "camina":
				_andar(Vector3.BACK)
			elif q == "salta" and actor.is_on_floor():
				actor.saltar()
			elif q == "pega":
				actor.atacar())
		_ok(r.n >= 1 and "quemado" in r.estados and r.danio > 0.8, "Luz roja: si %s se quema (quita %.2f)" % [q, r.danio])
	r = await _con("luz_roja", Vector3(0, 0, 7.4), func(_t: float) -> void:
		_andar(Vector3.BACK))
	_ok(r.n == 0, "Luz roja: lejos del círculo se puede caminar")
	# el foquitazo
	for q in [[0.0, true], [PI, false]]:
		r = await _con("foquitazo", Vector3(0, 0, 3.0), func(_t: float) -> void:
			actor._angulo = PI + q[0])
		_ok(("cegado" in r.estados) == q[1], "Foquitazo: %s (%s)" % ["mirándola, ciega" if q[1] else "de espaldas, no", ", ".join(r.estados)])
	# los aplausos
	var v := [0.0]
	r = await _con("aplausos", Vector3(0, 0, 3.0), func(_t: float) -> void:
		if v[0] == 0.0:
			v[0] = leon.vida)
	_ok(absf((leon.vida - v[0]) / leon.vida_max - 0.12) < 0.005, "Aplausos: si termina se cura %.1f %%" % (100.0 * (leon.vida - v[0]) / leon.vida_max))
	var golpes := [0]
	v[0] = 0.0
	r = await _con("aplausos", Vector3(0, 0, 3.0), func(t: float) -> void:
		if v[0] == 0.0:
			v[0] = leon.vida
		if t > 0.3 + 0.4 * golpes[0] and golpes[0] < 3 and kit._nombre == "aplausos":
			golpes[0] += 1
			leon.recibir_golpe(20))
	_ok(golpes[0] == 3 and kit._nombre == "mareada" and leon.vida < v[0], "Aplausos: tres golpes se los cortan (%s)" % kit._nombre)
	# el gran final
	r = await _con("gran_final", Vector3(0, 0, 3.0))
	_ok(r.n >= 1 and "quemado" in r.estados and r.danio > 1.2, "Gran final: afuera de la cebra arde (quita %.2f)" % r.danio)
	for desde in [Vector3(0, 0, 3.0), Vector3(-1.5, 0, 1.2)]:
		r = await _con("gran_final", desde, func(_t: float) -> void:
			var d: Vector3 = kit._del_piso(tabla["ataques"]["gran_final"]["golpes"][0]["seguros"][0]) - actor.global_position
			d.y = 0.0
			_andar(d.normalized() if d.length() > 0.25 and kit._fijo and kit._nombre == "gran_final" else Vector3.ZERO))
		_ok(r.n == 0, "Gran final: caminando a la cebra se salva (desde %v, quita %.2f)" % [desde, r.danio])
	# el fuego de la lluvia
	var entra := [0]
	r = await _con("lluvia", Vector3(0, 0, 4.0), func(_t: float) -> void:
		if kit._fijo and entra[0] == 0:
			entra[0] = 1
			_pon(Vector3(5.0, 0, 0))
		elif entra[0] == 1 and kit._t > float(tabla["ataques"]["lluvia"]["golpes"][-1]["t"]) + 0.15:
			entra[0] = 2
			_pon(Vector3(0, 0, 4.0)), 1.5)
	_ok(entra[0] == 2 and "quemado" in r.estados and r.danio > 0.03, "Lluvia: pisar el fuego que queda quema (quita %.2f)" % r.danio)
	# el ula ula solo si la rodean
	_acomodar(1.6)
	await _espera_cuadros(4)
	kit._atras = 0.0
	var solo_: bool = kit._listo("ula")
	var otro := Node3D.new()
	otro.set_script(preload("res://juego3d/combate/globo_chicle.gd"))
	arena.add_child(otro)
	otro.set_process(false)
	otro.add_to_group("aliado_combate")
	otro.global_position = leon.global_position + Vector3(1.5, 0, 0)
	_ok(not solo_ and kit._listo("ula"), "Ula ula: con uno no lo usa, con dos encima sí")
	otro.free()
	# la rabieta
	kit._fallos = 0
	for k in 3:
		_acomodar(3.0)
		await _espera_cuadros(4)
		kit._hacer("trago")
		while kit._nombre == "trago":
			if kit._fijo:
				actor.colocar(_piso(centro + Vector3(-4.0, 0, -3.0)))
			await ultimo.listo
	_ok(kit._nombre == "rabieta", "Rabieta: tres ataques esquivados y le da la rabieta (%s)" % kit._nombre)
