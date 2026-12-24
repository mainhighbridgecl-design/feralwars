extends "res://pruebas/tecnicas.gd"
## La Hiena Punk peleando con sus técnicas (juego3d/combate/hiena_punk.gd). Abrir pruebas/hiena_punk.tscn y darle F6: las mismas teclas que tecnicas.gd.
## Sin mirar: graba_godot.py corre pruebas/hiena_punk.tscn PRUEBA=1 [MUNDO=1]
##   lo mismo que prueban los demás (pega, se esquiva, no deja sin mando más de 2 s, no toca a los que miran) y, aparte, lo que solo hace ella: el
##   anillo del Vaivén, los abanicos, el charco, la raya, el hoyo, el globo, el baile y los ojos de la Obra maestra.
##   LUGARES=1 busca dónde ponerla en las dos fortalezas (el resultado va en SUELTOS, en campamentos.py)
## Fotos: igual que en tecnicas.gd. Video: graba_godot.py video pruebas/hiena_punk.tscn punk.avi 1280x720 PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const APARTE := ["pogo", "globo", "obra", "remolino"]      # se prueban con lo suyo
var _todos := false


func _ready() -> void:
	quien = "hiena_punk"
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_hiena_punk.json"))[quien]
	ficha = tabla["ficha"].duplicate()
	ficha["id"] = quien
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
		for id in APARTE:
			tabla["ataques"].erase(id)


func _donde() -> Vector3:
	if OS.get_environment("LUGAR") != "":
		var q := OS.get_environment("LUGAR").split(",")
		return Vector3(float(q[0]), 0, float(q[1]))
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/campamentos.json")).monstruos:
		if p.tipo == quien:
			return Vector3(p.x, 0, p.z)
	return super()


func _comprobar() -> void:
	if OS.get_environment("LUGARES") != "":
		_lugares()
		get_tree().quit()
		return
	if OS.get_environment("SUYO") != "":
		await _espera_cuadros(3)
		_fin()
		return
	await super()


func _fin() -> void:
	if OS.get_environment("SOLO") == "":
		_todos = true
		_nuevo_leon()
		await _espera_cuadros(4)
		await _lo_suyo()
	super()


# ------------------------------------------------------------------ lo que solo hace ella

func _pon(p: Vector3) -> void:
	actor.colocar(_piso(centro + p))


## Corre un ataque con el jugador parado en `p` (medido desde ella). hacer(segundo) se llama en cada cuadro.
func _con(id: String, p: Vector3, hacer := Callable(), cola := 0.0) -> Dictionary:
	_acomodar(3.0)
	_pon(p)
	await _espera_cuadros(6)
	_pon(p)
	kit._que = 0
	kit._hacer(id)
	var v0: float = actor.vida
	var t := 0.0
	var n := 0
	var ultima := v0
	var estados := {}
	while (kit._nombre == id or t < 0.1) and t < 14.0 or cola > 0.0:
		if kit._nombre != id and t > 0.1:
			cola -= get_process_delta_time()
		kit._respira = 99.0
		if hacer.is_valid():
			hacer.call(t)
		await ultimo.listo
		t += get_process_delta_time()
		if actor.vida < ultima:
			n += 1
			ultima = actor.vida
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	return {"danio": (v0 - actor.vida) / float(ficha.ataque), "n": n, "estados": estados.keys(), "t": t}


func _lo_suyo() -> void:
	print("lo que solo hace ella:")
	var r: Dictionary = await _con("vaiven", Vector3(0, 0, 0.9))
	_ok(r.n == 0, "Vaivén: pegado a ella no le pega (%d golpes)" % r.n)
	r = await _con("vaiven", Vector3(0, 0, 2.6))
	_ok(r.n >= 1, "Vaivén: a 2,6 bloques sí (%d golpes, quita %.2f)" % [r.n, r.danio])
	# los abanicos: se le pone al costado o detrás cuando ya fijó hacia dónde pega
	for q in [["pintura", 80.0, false], ["pintura", 15.0, true], ["carcajada", 170.0, false], ["carcajada", 90.0, true]]:
		var listo := [false]
		r = await _con(q[0], Vector3(0, 0, 1.4), func(_t: float) -> void:
			if kit._fijo and not listo[0]:
				listo[0] = true
				_pon(Vector3(sin(deg_to_rad(q[1])), 0, cos(deg_to_rad(q[1]))) * 1.4))
		_ok((r.n > 0) == q[2], "%s: a %d grados de su frente %s" % [q[0], q[1], "le pega y deja " + ", ".join(r.estados) if r.n > 0 else "no le pega"])
	# lo que queda en el piso
	r = await _con("firma", Vector3(0, 0, 2.8))
	await _espera_cuadros(70)
	_limpiar()
	await _espera_cuadros(20)
	r = await _con("firma", Vector3(0, 0, 2.8), func(t: float) -> void:
		if t > 2.4 and t < 2.5:
			_limpiar())
	_ok("frenado" in r.estados, "Firma: el charco frena (%s)" % ", ".join(r.estados))
	var entra := [0, 0.0]
	r = await _con("raya", Vector3(3.0, 0, 3.0), func(t: float) -> void:
		if kit._fijo and entra[0] == 0:
			entra[0] = 1
			entra[1] = t
			_pon(Vector3(-2.5, 0, 4.0))                    # se corre antes de que prenda
		elif entra[0] == 1 and t > 1.9:
			entra[0] = 2
			entra[1] = actor.vida
			_pon(kit._dir * 3.0), 2.0)                     # y después la pisa
	_ok(entra[0] == 2 and "quemado" in r.estados and r.danio > 0.05, "Raya: pisarla cuando arde quema (quita %.2f)" % r.danio)
	# el hoyo
	var dentro := [0.0, 1.0]
	r = await _con("hoyo", Vector3(0, 0, 5.0), func(t: float) -> void:
		if kit.oculto and dentro[0] == 0.0:
			dentro[0] = leon.vida
			leon.recibir_golpe(500)
			dentro[1] = dentro[0] - leon.vida
		if kit._fijo:
			_andar(Vector3.RIGHT))
	_ok(dentro[0] > 0.0 and dentro[1] == 0.0, "Hoyo: adentro no se le puede pegar (perdió %d)" % dentro[1])
	_ok(r.n == 0 and kit._nombre == "mareada", "Hoyo: si no muerde a nadie queda mareada (%s)" % kit._nombre)
	var v: float = leon.vida
	leon.recibir_golpe(100)
	_ok(absf(v - leon.vida - 125.0) < 1.0, "Hoyo: mareada recibe un cuarto más (%d de 100)" % int(v - leon.vida))
	r = await _con("hoyo", Vector3(0, 0, 5.0))
	_ok(r.n >= 1 and kit._nombre != "mareada", "Hoyo: si muerde, no se marea (quita %.2f)" % r.danio)
	# el globo
	await _prueba_globo()
	# el baile
	var golpes := [0]
	r = await _con("pogo", Vector3(0, 0, 3.0), func(t: float) -> void:
		if t > 0.5 + 0.4 * golpes[0] and golpes[0] < 3 and kit._nombre == "pogo":
			golpes[0] += 1
			leon.recibir_golpe(20))
	_ok(golpes[0] == 3 and kit._nombre == "mareada" and leon.mult_furia == 1.0, "Pogo: tres golpes se lo cortan (%s)" % kit._nombre)
	await _con("pogo", Vector3(0, 0, 3.0))
	_ok(leon.mult_furia > 1.2 and kit._prisa > 3.0, "Pogo: si lo termina anda %d %% más rápido por %.1f s más" % [roundi((leon.mult_furia - 1.0) * 100.0), kit._prisa])
	var t2 := 0.0
	while kit._prisa > 0.0 and t2 < 9.0:
		await ultimo.listo
		t2 += get_process_delta_time()
	_ok(leon.mult_furia == 1.0 and t2 < 6.5, "Pogo: y se le pasa a los %.1f s" % t2)
	# la obra maestra
	r = await _con("obra", Vector3(0, 0, 3.0))
	_ok(r.n >= 1 and "quemado" in r.estados and r.danio > 1.2, "Obra maestra: parado en el dibujo arde (quita %.2f)" % r.danio)
	for k in 2:
		_acomodar(3.0)
		await _espera_cuadros(6)
		r = await _con("obra", Vector3(0, 0, 3.0), func(t: float) -> void:
			var ojo: Vector3 = kit._del_piso(tabla["ataques"]["obra"]["golpes"][0]["seguros"][k])
			var d := ojo - actor.global_position
			d.y = 0.0
			if t > 1.0 and kit._nombre == "obra":
				_andar(d.normalized() if d.length() > 0.25 else Vector3.ZERO))
		_ok(r.n == 0, "Obra maestra: caminando al ojo %d se salva (quita %.2f)" % [k + 1, r.danio])
	# el remolino solo sale si la rodean
	_acomodar(1.6)
	await _espera_cuadros(4)
	kit._atras = 0.0
	var solo_: bool = kit._listo("remolino")
	var otro := Node3D.new()
	otro.set_script(preload("res://juego3d/combate/globo_chicle.gd"))
	arena.add_child(otro)
	otro.set_process(false)
	otro.add_to_group("aliado_combate")
	otro.global_position = leon.global_position + Vector3(1.5, 0, 0)
	_ok(not solo_ and kit._listo("remolino"), "Remolino: con uno no lo usa, con dos encima sí")
	otro.free()
	r = await _con("remolino", Vector3(0, 0, 1.6))
	_ok(r.n >= 2 and "empujado" in r.estados, "Remolino: pega %d veces y empuja" % r.n)


func _prueba_globo() -> void:
	var globo := func() -> Node3D:
		for q in arena.get_children():
			if q is Node3D and str(q.name).begins_with("GloboDeChicle") and not q.ko:
				return q
		return null
	var r: Dictionary = await _con("globo", Vector3(0, 0, 4.0), Callable(), 3.0)
	_ok(r.n == 1 and "debilitado" in r.estados, "Globo: parado, llega y debilita (quita %.2f)" % r.danio)
	var visto := [0, 99.0, 0.0]
	r = await _con("globo", Vector3(0, 0, 3.5), func(_t: float) -> void:
		var g = globo.call()
		if g == null:
			return
		visto[0] += 1
		var d: float = Vector2(g.global_position.x - actor.global_position.x, g.global_position.z - actor.global_position.z).length()
		visto[1] = minf(visto[1], d)
		visto[2] = maxf(visto[2], d)
		_andar((actor.global_position - g.global_position).normalized().rotated(Vector3.UP, 0.6)), 6.0)
	_ok(r.n == 0 and visto[0] > 100 and globo.call() == null, "Globo: caminando no alcanza al jugador y se revienta solo (lo más cerca, %.1f)" % visto[1])
	r = await _con("globo", Vector3(0, 0, 4.0), func(_t: float) -> void:
		var g = globo.call()
		if g != null and g._t > 0.6:
			actor.global_position = actor.global_position
			g.recibir_golpe(10), 2.0)
	_ok(r.n == 0, "Globo: un golpe lo revienta y no hace nada")
	r = await _con("globo", Vector3(0, 0, 4.2), func(_t: float) -> void:
		var g = globo.call()
		if g != null and actor.elegir_objetivo() == g:
			actor.atacar(), 3.0)
	_ok(r.n == 0, "Globo: el gato lo revienta de un golpe cuando lo tiene cerca")


# ------------------------------------------------------------------ dónde ponerla

func _parejo(c: Vector3, r: int) -> int:
	var n := 0
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			var p := c + Vector3(x, 0, z)
			n += 1 if not arena.es_agua_o_lava(arena.celda_de(p)) and absf(_piso(p).y - c.y) < 0.6 else 0
	return int(100.0 * n / float((2 * r + 1) * (2 * r + 1)))


## En cada fortaleza, el terreno más parejo que quede lejos de los demás monstruos. Ella necesita espacio: patina, se mete en hoyos y pinta el piso.
func _lugares() -> void:
	var puntos := []
	var jefes := []
	var rango := {}
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		rango[f.id] = f.rango
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
		for p in JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos:
			if p.tipo != quien:
				(puntos if rango.get(p.tipo, "") == "normal" else jefes).append(Vector2(p.x, p.z))
	for z in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mundo/indice.json")).zonas:
		if z.id not in ["fort", "p_fort"]:
			continue
		var lista := []
		for x in range(int(z.origen.x) + 18, int(z.origen.x + z.ancho) - 18, 3):
			for zz in range(int(z.origen.z) + 18, int(z.origen.z + z.largo) - 18, 3):
				var c := Vector2(x + 0.5, zz + 0.5)
				var cerca := 99.0
				for p in puntos:
					cerca = minf(cerca, p.distance_to(c))
				var jefe := 99.0
				for p in jefes:
					jefe = minf(jefe, p.distance_to(c))
				if cerca > 13.0 and jefe > 34.0:
					lista.append([c, cerca, jefe])
		var buenas := []
		for q in lista:
			var p := Vector3(q[0].x, 0, q[0].y)
			arena.preparar(arena.celda_de(p))
			var c := _piso(p)
			if arena.es_agua_o_lava(arena.celda_de(c)):
				continue
			var k := _parejo(c, 7)
			if k >= 86:
				buenas.append([k, c, q[1], q[2]])
		buenas.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		print(z.id, ": ", lista.size(), " lejos de todos, ", buenas.size(), " parejos")
		var ya := []
		for q in buenas:
			if ya.size() < 12 and ya.all(func(v: Vector3) -> bool: return v.distance_to(q[1]) > 14.0):
				ya.append(q[1])
				print("  (\"hiena_punk\", %.1f, %.1f) · parejo %d %% · alto %.1f · al común más cercano %.0f, al jefe %.0f" % [q[1].x, q[1].z, q[0], q[1].y, q[2], q[3]])
