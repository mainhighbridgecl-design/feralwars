extends Node
## Golpe básico de las clases de magia (juego3d/combate/golpe_magico.gd): el elemento de la última habilidad, lo que deja cada uno, que no se encadene, lo
## que tarda y lo que pega. Los números salen de juego/datos/habilidades.json (reglas → golpe_magico).
##
## Sin mirar: PRUEBA=1.
## Mirando, con F6: el mundo de verdad con un monstruo que no se mueve. RAZA=perro_labrador para otra clase. Ataca solo y va cambiando de elemento.
## Video: --write-movie salida.avi --fixed-fps 30 con PELICULA=1 (el estado sale siempre, para que se vea). LUGAR=234:598 lo cambia de sitio.

const Principal := preload("res://juego3d/escenas/principal3d.tscn")
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Lanzador := preload("res://juego3d/habilidades/lanzador.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const DE_MAGIA := ["gato_esfinge", "gato_angora", "perro_labrador", "perro_golden_retriever"]

var fallos := 0


class Muneco extends Node3D:
	var ko := false
	var vida := 100000.0
	var quitado := 0
	func recibir_golpe(d: int) -> void: quitado += d


## Los estados duran lo que dura el juego, no la máquina: grabar va mucho más lento.
class EstadosReloj extends Estados:
	static var reloj := 0.0
	func _ahora() -> float: return reloj


func ok(si: bool, que: String) -> void:
	if not si: fallos += 1
	print("  %s %s" % ["bien " if si else "FALLA", que])


func _arma(raza: String) -> String:
	for id: String in Progresion.objetos():
		var o := Progresion.objeto(id)
		if str(o["slot"]) == "arma" and raza.get_slice("_", 1) + "_" + raza.get_slice("_", 2) != "" and Array(o["razas"]).any(func(r) -> bool: return raza.ends_with("_" + str(r))): return id
	return ""


func _ready() -> void:
	seed(5)
	if OS.get_environment("PRUEBA") == "1":
		await _comprobar()
		print("GOLPE MAGICO OK" if fallos == 0 else "GOLPE MAGICO CON %d FALLAS" % fallos)
		get_tree().quit(0 if fallos == 0 else 1)
	else:
		await _mostrar(OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_esfinge")
		if OS.get_environment("PELICULA") != "": get_tree().quit()


# ------------------------------------------------------------------ comprobaciones

func _jugador(raza: String, con_arma := true) -> CharacterBody3D:
	var p := Progresion.nueva(raza, {"nivel": 20, "stats": {"inteligencia": 12, "agilidad": 5}, "puntos_habilidad": 5, "equipo": {"arma": _arma(raza)} if con_arma else {}})
	var a := Actor.instantiate()
	add_child(a)
	a.poner_raza(raza)
	a.progreso = p
	a.poner_equipo(p.rarezas_puestas())
	var lz := Lanzador.new()
	lz.jugador = a
	lz.progreso = p
	a.lanzador = lz
	a.add_child(lz)
	return a


func _comprobar() -> void:
	var tabla := GolpeMagico.tabla()
	var probs := {}
	for c in tabla["clases"]:
		for e in tabla["clases"][c]:
			probs[c + e] = tabla["clases"][c][e]["prob"]
			ok(GolpeMagico.ASPECTO.has(e) and (str(tabla["clases"][c][e]["estado"]) in Estados.MALOS), "%s, %s: el elemento y el estado existen" % [c, e])
	for raza: String in DE_MAGIA:
		var a := _jugador(raza)
		await get_tree().process_frame
		var p: Progresion = a.progreso
		var v := p.valores()
		var mios := p.golpe_magico()
		print(p.clase())
		var ajuste := 1.0 + p.ajuste_clase("danio") / 100.0          # el ajuste de su clase, una sola vez
		ok(absf(int(v["ataque_max"]) - (55 + GolpeMagico.parte_poder() * int(v["poder"]) / ajuste + 38) * ajuste) <= 1.0, "pega %d a %d con %d de poder" % [int(v["ataque_min"]), int(v["ataque_max"]), int(v["poder"])])
		ok(is_equal_approx(a.enfriamiento_ataque(), a.ENFRIAMIENTO_ATAQUE * GolpeMagico.cadencia() / float(v["velocidad_ataque"])), "un golpe cada %.2f s" % a.enfriamiento_ataque())
		ok(a.elemento_golpe() == str(mios.keys()[0]), "sin haber usado nada, %s" % a.elemento_golpe())
		# el de la rama con más puntos
		for rama in p.arbol()["ramas"]:
			for h in rama["habilidades"]:
				var suyo := GolpeMagico.normal(str(h.get("elemento", "")))
				if str(h["tipo"]) == "activa" and mios.has(suyo) and p.rangos.is_empty() and suyo != str(mios.keys()[0]):
					p.rangos[str(h["id"])] = 3
					ok(a.elemento_golpe() == suyo, "con puntos en %s, %s" % [str(rama["nombre"]), a.elemento_golpe()])
		p.rangos.clear()
		for e: String in mios:
			var d: Dictionary = mios[e]
			# el elemento queda con la habilidad que se usa
			for rama in p.arbol()["ramas"]:
				for h in rama["habilidades"]:
					if a._elemento != e and str(h["tipo"]) == "activa" and int(h["fila"]) <= 1 and GolpeMagico.normal(str(h.get("elemento", ""))) == e and not h["mecanica"].has("revive"):
						p.rangos[str(h["id"])] = 1
						p.activas = [str(h["id"]), "", "", ""]
						a.lanzador.enfriamientos.clear()
						a.lanzador.mana = 900.0
						a.lanzador._casteo = {}
						a.lanzador.lanzar_slot(0)
			ok(a.elemento_golpe() == e, "después de una habilidad de %s, el golpe es de %s" % [e, GolpeMagico.nombre(e, p.clase())])
			# cuántas veces deja su estado, y cuánto quita
			var salio := 0
			for i in 6000:
				var m := Muneco.new()
				add_child(m)
				GolpeMagico.tras_golpe(a, m, 200, e, p.clase())
				if Estados.si_hay(m) != null and Estados.si_hay(m).tiene(str(d["estado"])): salio += 1
				m.free()
			ok(absf(salio / 60.0 - float(d["prob"])) < 2.0, "%s: %.1f%% de las veces (%d%%)" % [str(d["estado"]), salio / 60.0, int(d["prob"])])
			d["prob"] = 100
			var m := Muneco.new()
			add_child(m)
			GolpeMagico.tras_golpe(a, m, 200, e, p.clase())
			var est := Estados.si_hay(m)
			ok(is_equal_approx(float(est.activos[str(d["estado"])]["dur"]), float(d["s"])), "dura %.1f s" % float(d["s"]))
			if str(d["estado"]) in Estados.CONTROL:
				var enreda := str(d["estado"]) == "enredado"            # las raíces solo sujetan los pies
				ok(not est.puede_mover() and est.puede_atacar() == enreda, "no se mueve, pero ataca" if enreda else "no se mueve ni ataca")
				est.activos.clear()
				GolpeMagico.tras_golpe(a, m, 200, e, p.clase())
				ok(est.activos.is_empty(), "el siguiente golpe no lo encadena")
				est.sin_golpe_hasta = 0.0
				GolpeMagico.tras_golpe(a, m, 200, e, p.clase())
				ok(est.tiene(str(d["estado"])), "pasada la espera de %.0f s, sí" % GolpeMagico.inmune_s())
			else:
				ok(is_equal_approx(float(est.activos[str(d["estado"])]["valor"]), 2.0 * float(d["valor"])), "quita %d de un golpe de 200" % int(est.activos[str(d["estado"])]["valor"]))
			m.queue_free()
			# el proyectil sale y llega
			var llega := [false]
			var tarda := AtaqueBasico.disparar(self, a.raza_ataque(), "epico", Vector3.ZERO, Vector3(0, 0, 6), func() -> void: llega[0] = true, e)
			for i in 90:
				await get_tree().process_frame
				if llega[0]: break
			ok(llega[0] and tarda > 0.05, "el golpe de %s vuela y llega (%.2f s)" % [GolpeMagico.nombre(e, p.clase()), tarda])
		# otro jugador lo ve con su elemento
		var capa := Control.new()
		add_child(capa)
		var r := Remoto.new()
		add_child(r)
		r.iniciar({"id": "x", "raza": raza, "bando": raza.get_slice("_", 0) + "s", "nombre": "X", "vida": 100, "vm": 100, "ma": str(mios.keys()[-1])}, "gatos", capa)
		r.actualizar({"ma": str(mios.keys()[-1]), "vida": 100, "vm": 100})
		ok(r.elemento_golpe == str(mios.keys()[-1]), "los demás lo ven pegar con %s" % r.elemento_golpe)
		r.queue_free()
		a.queue_free()
		var sin := _jugador(raza, false)
		ok(sin.elemento_golpe() == "" and is_equal_approx(sin.enfriamiento_ataque(), sin.ENFRIAMIENTO_ATAQUE / float(sin.progreso.valores()["velocidad_ataque"])), "sin arma, zarpazo normal")
		sin.queue_free()
		await get_tree().process_frame
	print("Los demás")
	var g := _jugador("gato_maine_coon")
	g.poner_elemento("fuego")
	ok(g.elemento_golpe() == "" and AtaqueBasico.cadencia(g.raza_ataque()) == 1.0, "el Guerrero pega como siempre")
	g.queue_free()
	for c in tabla["clases"]:
		for e in tabla["clases"][c]: tabla["clases"][c][e]["prob"] = probs[c + e]


# ------------------------------------------------------------------ para mirar

func _mostrar(raza: String) -> void:
	var lugar := Vector3(234, 0, 598)
	if OS.get_environment("LUGAR") != "":
		var l := OS.get_environment("LUGAR").split_floats(":")
		lugar = Vector3(l[0], 0, l[1])
	var p := Progresion.nueva(raza, {"nivel": 24})
	var rangos := {}
	var activas: Array[String] = []
	for e: String in p.golpe_magico():                       # una habilidad de cada elemento
		for rama in p.arbol()["ramas"]:
			for h in rama["habilidades"]:
				if activas.size() < p.golpe_magico().keys().find(e) + 1 and str(h["tipo"]) == "activa" and int(h["fila"]) == 0 and GolpeMagico.normal(str(h.get("elemento", ""))) == e:
					activas.append(str(h["id"]))
					rangos[str(h["id"])] = 1
	while activas.size() < 4: activas.append("")
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	Red.personaje = {"bando": raza.get_slice("_", 0) + "s", "raza": raza, "sexo": "macho", "ojos": 0, "boca": 0, "nivel": 24, "x": lugar.x, "y": 0.0, "z": lugar.z,
			"progreso": {"nivel": 24, "stats": {"inteligencia": 45, "vitalidad": 24}, "puntos_stat": 0, "puntos_habilidad": 0, "rangos": rangos, "activas": activas, "equipo": {"arma": _arma(raza)}}}
	var juego: Node = Principal.instantiate()
	add_child(juego)
	get_tree().current_scene = self
	var j: CharacterBody3D = juego.jugador
	juego.poner_bots(false)
	for i in 20: await get_tree().process_frame
	if OS.get_environment("PELICULA") != "":
		for c in GolpeMagico.tabla()["clases"].values():
			for e in c.values(): e["prob"] = 100
	# un monstruo cerca, en lo más parejo, que se queda en su lugar
	var o: Node3D = null
	var nota := INF
	for m in get_tree().get_nodes_in_group("monstruos"):
		if str(m.datos.rango) != "normal" or m.get("_estado") == "ko": continue
		var n: float = m.global_position.distance_to(j.global_position) * 0.15
		for x in range(-7, 8):
			for z in range(-7, 8): n += absf(juego.mundo.superficie(Vector2i(floori(m.global_position.x) + x, floori(m.global_position.z) + z)) - m.global_position.y)
		if n < nota:
			nota = n
			o = m
	o.datos = o.datos.duplicate()
	o.datos["velocidad"] = 0.0
	o.datos["paseo"] = 0.0
	o.vida = 1000000
	var casa := o.global_position
	for m in get_tree().get_nodes_in_group("monstruos"):
		if m != o and m.global_position.distance_to(casa) < 22.0: m.queue_free()
	var pos := casa + Vector3(0.0, 0.0, 5.2)
	pos.y = juego.mundo.superficie(Vector2i(floori(pos.x), floori(pos.z)))
	j.colocar(pos)
	var t := [0.0]
	var paso := func(s: float, pega: bool) -> void:
		var hasta: float = t[0] + s
		while t[0] < hasta:
			await get_tree().process_frame
			var dt := get_process_delta_time()
			t[0] += dt
			EstadosReloj.reloj += dt
			for q: Node3D in [o, j]:
				if not is_instance_valid(q) or q.get_node_or_null("Estados") is EstadosReloj: continue
				var viejo := q.get_node_or_null("Estados")
				if viejo != null:
					q.remove_child(viejo)
					viejo.queue_free()
				var e := EstadosReloj.new()
				e.name = "Estados"
				e.objetivo = q
				q.add_child(e)
			j.vida = j.vida_max()
			j.lanzador.mana = j.lanzador.mana_max()
			if is_instance_valid(o): o.global_position = Vector3(casa.x, o.global_position.y, casa.z)
			if pega: j.atacar()
	await paso.call(1.2, false)
	while true:
		for i in p.golpe_magico().size():
			if i > 0 or OS.get_environment("PELICULA") == "":
				j.lanzador.enfriamientos.clear()
				j.lanzar_habilidad(i) if j.has_method("lanzar_habilidad") else j.lanzador.lanzar_slot(i)
				await paso.call(1.6, false)
			await paso.call(5.4, true)
			await paso.call(2.2, false)
		if OS.get_environment("PELICULA") != "": return
