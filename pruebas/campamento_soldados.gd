extends "res://pruebas/tecnicas.gd"
## El Sapo Ninja, el Lince Comando y los Halcones Piloto en su lugar del mapa, con el repartidor de monstruos del juego (monstruos.gd).
## graba_godot.py corre pruebas/campamento_soldados.tscn PRUEBA=1 MUNDO=1 QUIEN=lince_comando
##   LUGARES=1 en vez de PRUEBA=1 busca dónde poner los halcones junto a cada lince (el resultado va en SUELTOS, en campamentos.py)
## Video: graba_godot.py video pruebas/campamento_soldados.tscn soldados.avi 1280x720 PELICULA=1 MUNDO=1 QUIEN=lince_comando [SOLO=toma+toma]

const TIPOS := {"sapo": "sapo_ninja", "lince_salvaje": "lince_comando", "halcon_piloto": "halcon_piloto"}

var todos := []                      # los puntos de monstruos del mapa


func _donde() -> Vector3:
	return _puntos_de("lince_salvaje")[0]


func _puntos_de(tipo: String) -> Array:
	if todos.is_empty():
		for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
			for p in JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos:
				todos.append([str(p.tipo), Vector3(p.x, 0, p.z)])
	return todos.filter(func(p: Array) -> bool: return p[0] == tipo).map(func(p: Array) -> Vector3: return p[1])


func _ir_a(p: Vector3) -> void:
	arena.preparar(arena.celda_de(p))
	while not arena._pendientes.is_empty():
		arena._armar_trozo(arena._pendientes.pop_front())
	centro = _piso(p)


var rep: Node3D = null


## El repartidor del juego alrededor de `p`, con el jugador a `lejos` bloques.
func _repartir(p: Vector3, lejos := 16.0) -> void:
	if rep != null:
		rep.free()
	_ir_a(p)
	_limpiar()
	actor.vida = 100000000.0
	actor.colocar(_piso(centro + Vector3(0, 0, lejos)))
	_mirar(centro + Vector3(0, 1.0, 0), 0.0, 0.6, 18.0)
	rep = load("res://juego3d/combate/monstruos.gd").new()
	rep.mundo = arena
	rep.jugador = actor
	rep.capa = control
	add_child(rep)
	await _espera(1.2)


func _los(tipo: String, r := 14.0) -> Array:
	return rep._vivos.values().filter(func(o: Node3D) -> bool: return is_instance_valid(o) and o.datos.id == tipo and o.origen.distance_to(centro) < r)


func _comprobar() -> void:
	if OS.get_environment("LUGARES") != "":
		_lugares()
		get_tree().quit()
		return
	leon.free()
	var linces := _puntos_de("lince_salvaje")
	var sapos := _puntos_de("sapo")
	print("en el mapa: %d linces, %d halcones, %d sapos" % [linces.size(), _puntos_de("halcon_piloto").size(), sapos.size()])
	for k in linces.size():
		print("campamento del lince, isla de los %s:" % ["gatos", "perros"][k])
		await _repartir(linces[k])
		var l := _los("lince_salvaje")
		var h := _los("halcon_piloto")
		_ok(l.size() == 1 and h.size() == 2, "aparecen el lince y sus dos halcones (%d y %d)" % [l.size(), h.size()])
		for o in l + h:
			_bien_puesto(o)
		await _pelea_en_el_mapa(l + h, 60.0)
	# en el pantano van de a tres: el campamento con más sapos juntos de cada isla
	for isla in [[0.0, 1000.0, "gatos"], [1000.0, 9999.0, "perros"]]:
		var mejor := Vector3.ZERO
		var cuantos := 0
		for p in sapos:
			if p.x > isla[0] and p.x < isla[1]:
				var n: int = sapos.filter(func(q: Vector3) -> bool: return q.distance_to(p) < 9.0).size()
				if n > cuantos:
					cuantos = n
					mejor = p
		print("sapos, isla de los %s (%.0f, %.0f):" % [isla[2], mejor.x, mejor.z])
		await _repartir(mejor)
		var s := _los("sapo", 9.5)
		_ok(s.size() >= mini(3, cuantos), "aparecen %d juntos" % s.size())
		for o in s:
			_bien_puesto(o)
		await _pelea_en_el_mapa(s, 60.0)
	print("fallos: %d" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _bien_puesto(o: Node3D) -> void:
	var k = o._kit
	var bien: bool = k != null and k.get("tabla") != null and k.tabla.get("ataques", {}).size() > 10 and k.anim != null and k.esq != null
	_ok(bien and absf(o.global_position.y - _piso(o.global_position).y) < 0.1 and o._nombre != null,
			"%s: con su kit y sus animaciones, en el suelo, «%s»" % [o.datos.id, o._nombre.text if o._nombre != null else ""])


## El gato pelea contra todos los del campamento, moviéndose como un jugador, y al final los derrota.
func _pelea_en_el_mapa(quienes: Array, dura: float) -> void:
	var usados := {}
	var antes := {}
	var v0: float = actor.vida
	var t := 0.0
	var racha := 0.0
	var peor := 0.0
	var sin := 0.0
	var hundido := 0.0
	var quietos := 0.0
	var bajo := 0
	while t < dura:
		var vivos := quienes.filter(func(o) -> bool: return is_instance_valid(o) and o._estado != "ko")
		if vivos.is_empty():
			break
		var foco: Node3D = vivos[int(t / 12.0) % vivos.size()]
		var d := foco.global_position - actor.global_position
		d.y = 0.0
		var rumbo := Vector3.ZERO
		if d.length() > 2.6:
			rumbo = d.normalized()
		elif fmod(t, 3.0) < 1.0:
			rumbo = d.normalized().rotated(Vector3.UP, 1.9)
		_andar(rumbo)
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if fmod(t, 0.8) < dt and d.length() < 3.2:
			foco.recibir_golpe(3)
			foco.vida = maxf(foco.vida, foco.vida_max * 0.3)
		if d.length() > 14.0:                              # lo empujaron lejos o quedó en un hoyo
			actor.colocar(_piso(foco.global_position + Vector3(0, 0, 2.4)))
			bajo += 1
		for o in vivos:
			hundido = maxf(hundido, _piso(o.global_position).y - o.global_position.y)
			if o._kit._nombre != str(antes.get(o, "")):
				antes[o] = o._kit._nombre
				if antes[o] != "":
					usados[antes[o]] = int(usados.get(antes[o], 0)) + 1
		quietos += dt if vivos.all(func(o) -> bool: return not o._kit.ocupado()) else 0.0
		if not actor.puede_mover_estados:
			sin += dt
			racha += dt
			peor = maxf(peor, racha)
		else:
			racha = 0.0
	actor.entrada = Vector2.ZERO
	var n := 0
	for k in usados:
		n += int(usados[k])
	_ok(n > dura / 7.0 and peor <= 2.1 and hundido < 1.2, "pelean %.0f s: %d ataques de %d tipos · sin mando %.0f%%, lo peor %.2f s seguidos · %.0f de vida por segundo · nadie atacando %.0f%% del tiempo%s" % [
			t, n, usados.size(), 100.0 * sin / t, peor, (v0 - actor.vida) / t, 100.0 * quietos / t, " · reubicado %d veces" % bajo if bajo > 0 else ""])
	_limpiar()
	await _espera(2.5)
	var p: Vector3 = actor.modelo.position
	_ok(p.length() < 0.6 and absf(actor.global_position.y - _piso(actor.global_position).y) < 0.3, "el gato queda en su lugar, en el suelo (%v)" % p)
	for o in quienes:
		if is_instance_valid(o):
			o.recibir_golpe(int(o.vida_max * 3))
	await _espera(0.4)
	_ok(quienes.all(func(o) -> bool: return not is_instance_valid(o) or o._estado == "ko"), "caen los %d" % quienes.size())


func _espera(s: float) -> void:
	var t := 0.0
	while t < s:
		await ultimo.listo
		t += get_process_delta_time()


# ------------------------------------------------------------------ dónde van los halcones

func _lugares() -> void:
	for lince in _puntos_de("lince_salvaje"):
		_ir_a(lince)
		print("lince en %.1f, %.1f · alto %.1f · terreno parejo %d %%" % [lince.x, lince.z, centro.y, _parejo(centro, 6)])
		var lista := []
		for x in range(-11, 12):
			for z in range(-11, 12):
				var c := _piso(Vector3(floorf(lince.x) + x + 0.5, 0, floorf(lince.z) + z + 0.5))
				var d := Vector2(c.x - lince.x, c.z - lince.z).length()
				if d < 4.5 or d > 11.0 or absf(c.y - centro.y) > 2.1 or arena.es_agua_o_lava(arena.celda_de(c)):
					continue
				var cerca := 99.0
				for p in todos:
					cerca = minf(cerca, Vector2(p[1].x - c.x, p[1].z - c.z).length())
				if cerca >= 4.0:
					lista.append([_parejo(c, 4) - absf(d - 6.5) * 3.0 + minf(cerca, 7.0) * 2.0, c, d, cerca])
		lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		var ya := []
		for q in lista:
			if ya.all(func(v: Vector3) -> bool: return v.distance_to(q[1]) > 6.0) and ya.size() < 4:
				ya.append(q[1])
				print("  (\"halcon_piloto\", %.1f, %.1f) · parejo %d %% · alto %.1f · a %.1f del lince y a %.1f del más cercano" % [q[1].x, q[1].z, _parejo(q[1], 4), q[1].y, q[2], q[3]])


## Qué parte del terreno alrededor se pisa sin escalones ni agua.
func _parejo(c: Vector3, r: int) -> int:
	var n := 0
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			var p := c + Vector3(x, 0, z)
			n += 1 if not arena.es_agua_o_lava(arena.celda_de(p)) and absf(_piso(p).y - c.y) < 0.6 else 0
	return int(100.0 * n / float((2 * r + 1) * (2 * r + 1)))
