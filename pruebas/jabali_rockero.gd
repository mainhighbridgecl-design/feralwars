extends "res://pruebas/hiena_punk.gd"
## El Jabalí Rockero peleando con sus técnicas (juego3d/combate/jabali_rockero.gd). Abrir pruebas/jabali_rockero.tscn y darle F6: las mismas teclas que
## tecnicas.gd. En el mapa sigue siendo «jabali_bravo»: ocupa los lugares, el botín y la carta del que reemplaza.
## Sin mirar: graba_godot.py corre pruebas/jabali_rockero.tscn PRUEBA=1 [MUNDO=1] [SUYO=1 = solo lo que hace él]   ·   ALCANCES=1
## Video: graba_godot.py video pruebas/jabali_rockero.tscn rockero.avi 1280x720 PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const EN_EL_MAPA := "jabali_bravo"
const SET := Vector3(414.5, 0, 425.5)          # la película: el terreno parejo más cercano a su campamento
const SUYOS := ["molinete", "balada"]          # se prueban con lo suyo


func _ready() -> void:
	OS.set_environment("QUIEN", "jabali_rockero")
	calidad = int(OS.get_environment("CALIDAD"))            # CALIDAD=3 = celular viejo
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_jabali_rockero.json"))[quien]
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


func _donde() -> Vector3:
	if OS.get_environment("LUGAR") != "":
		var q := OS.get_environment("LUGAR").split(",")
		return Vector3(float(q[0]), 0, float(q[1]))
	if OS.get_environment("PELICULA") != "":
		return SET
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/campamentos.json")).monstruos:
		if p.tipo == EN_EL_MAPA:
			return Vector3(p.x, 0, p.z)
	return super()


## De las púas no se sale corriendo: se camina hasta el espacio entre dos.
func _probar(id: String, esquiva := "", lejos := -1.0) -> Dictionary:
	if id != "puas" or esquiva != "si":
		return await super(id, esquiva, lejos)
	var fijo := [-1.0]
	var r: Dictionary = await _con(id, Vector3(0, 0, _lejos(tabla["ataques"][id])), func(t: float) -> void:
		if kit._fijo and fijo[0] < 0.0:
			fijo[0] = t
		_andar(_entre_puas() if fijo[0] >= 0.0 and t > fijo[0] + 0.35 and kit._nombre == id else Vector3.ZERO))
	return {"golpes": [] if r.n == 0 else [r.danio], "sin": 0.0, "fijo": fijo[0]}


func _entre_puas() -> Vector3:
	var p := actor.global_position - leon.global_position
	p.y = 0.0
	var d: Vector3 = kit._dir.rotated(Vector3.UP, deg_to_rad(7.5)) * p.length() - p
	return d.normalized() if d.length() > 0.12 else Vector3.ZERO


# ------------------------------------------------------------------ lo que solo hace él

func _ampli_puesto() -> Node3D:
	for q in arena.get_children():
		if q is Node3D and str(q.name).begins_with("ParlantePlantado") and not q.ko:
			return q
	return null


func _lo_suyo() -> void:
	print("lo que solo hace él:")
	var r := {}
	for q in [["acople", 80.0, false], ["acople", 20.0, true], ["grito", 90.0, false], ["grito", 15.0, true]]:
		var listo := [false]
		r = await _con(q[0], Vector3(0, 0, 1.6), func(_t: float) -> void:
			if kit._fijo and not listo[0]:
				listo[0] = true
				_pon(Vector3(sin(deg_to_rad(q[1])), 0, cos(deg_to_rad(q[1]))) * 1.6))
		_ok((r.n > 0) == q[2], "%s: a %d grados de su frente %s" % [q[0], q[1], "le pega y deja " + ", ".join(r.estados) if r.n > 0 else "no le pega"])
	# las púas: cinco líneas, y entre una y otra se cabe
	for q in [[0.0, 7.0, true], [15.0, 7.0, true], [30.0, 7.0, true], [7.5, 7.0, false], [22.5, 7.0, false], [45.0, 5.0, false]]:
		var listo := [false]
		r = await _con("puas", Vector3(0, 0, q[1]), func(_t: float) -> void:
			if kit._fijo and not listo[0]:
				listo[0] = true
				_pon(Vector3(sin(deg_to_rad(q[0])), 0, cos(deg_to_rad(q[0]))) * q[1]))
		_ok((r.n > 0) == q[2] and r.n <= 1, "Púas: a %.1f grados y %.0f bloques, %s" % [q[0], q[1], "le llega una" if r.n > 0 else "pasa entre medio"])
	# los que se castigan si fallan
	for q in [["mosh", "mareado"], ["salto", "tirado"]]:
		var corre := [Vector3.ZERO]
		var v := [0.0, 0.0]
		r = await _con(q[0], Vector3(0, 0, 4.5), func(_t: float) -> void:
			if kit._fijo and corre[0] == Vector3.ZERO:
				corre[0] = Vector3.RIGHT
			_andar(corre[0] if kit._nombre == q[0] and not kit._tirado else Vector3.ZERO)
			if kit._tirado and v[0] == 0.0:
				v[0] = leon.vida
				leon.recibir_golpe(100)
				v[1] = v[0] - leon.vida)
		if q[0] == "mosh":
			v[0] = leon.vida
			leon.recibir_golpe(100)
			v[1] = v[0] - leon.vida
			_ok(r.n == 0 and kit._nombre == "mareado", "Mosh: si no choca con nadie queda mareado (%s)" % kit._nombre)
		_ok(r.n == 0 and absf(v[1] - 125.0) < 1.0, "%s: %s recibe un cuarto más (%d de 100); dura %.1f s" % [q[0], q[1], int(v[1]), r.t])
		r = await _con(q[0], Vector3(0, 0, 4.5))
		_ok(r.n >= 1 and kit._nombre != "mareado", "%s: si pega, sigue peleando (quita %.2f, dura %.1f s)" % [q[0], r.danio, r.t])
	# la cuerda trae, y viene el hacha
	r = await _con("cuerda", Vector3(0, 0, 5.0))
	_ok(r.n == 1 and "atraido" in r.estados and kit._sigue == "hachazo", "Cuerda: lo trae (queda a %.1f) y quiere seguir con el hachazo" % leon.global_position.distance_to(actor.global_position))
	kit._respira = 0.0
	var t := 0.0
	while kit._nombre != "hachazo" and t < 2.4:
		await ultimo.listo
		t += get_process_delta_time()
	_ok(kit._nombre == "hachazo", "Cuerda: el hachazo parte a los %.2f s" % t)
	kit._respira = 99.0
	# el bombo se salta
	r = await _con("bombo", Vector3(0, 0, 1.5), func(_t: float) -> void:
		for g in tabla["ataques"]["bombo"]["golpes"]:
			if kit._t > float(g["t"]) - 0.16 and kit._t < float(g["t"]) and actor.is_on_floor():
				actor.saltar())
	_ok(r.n == 0, "Bombo: saltando las tres ondas no le pega ninguna (%d)" % r.n)
	await _prueba_parlante()
	await _prueba_balada()
	# el camino de fuego
	var entra := [0]
	r = await _con("derrape", Vector3(0, 0, 4.0), func(_t: float) -> void:
		if kit._fijo and entra[0] == 0:
			entra[0] = 1
			_pon(Vector3(3.0, 0, 4.0))
		elif entra[0] == 1 and kit._dio.size() > 0 and kit._t > float(tabla["ataques"]["derrape"]["golpes"][0]["t"]) + 0.9:
			entra[0] = 2
			_pon(Vector3(0, 0, 2.6)), 1.5)
	_ok(entra[0] == 2 and "quemado" in r.estados and r.danio > 0.05, "Derrape: pisar su camino quema (quita %.2f)" % r.danio)
	# el molinete solo sale si lo rodean
	_acomodar(1.6)
	await _espera_cuadros(4)
	kit._atras = 0.0
	var solo_: bool = kit._listo("molinete")
	var otro := Node3D.new()
	otro.set_script(preload("res://juego3d/combate/globo_chicle.gd"))
	arena.add_child(otro)
	otro.set_process(false)
	otro.add_to_group("aliado_combate")
	otro.global_position = leon.global_position + Vector3(1.5, 0, 0)
	_ok(not solo_ and kit._listo("molinete"), "Molinete: con uno no lo usa, con dos encima sí")
	otro.free()
	r = await _con("molinete", Vector3(0, 0, 1.6))
	_ok(r.n >= 1, "Molinete: pega y deja %s (quita %.2f)" % [", ".join(r.estados), r.danio])
	await _prueba_ritmo()


func _prueba_parlante() -> void:
	var visto := [0, 0.0]
	var r: Dictionary = await _con("parlante", Vector3(0, 0, 1.4), func(_t: float) -> void:
		var a := _ampli_puesto()
		if a != null:
			visto[0] += 1
			if actor.global_position.distance_to(a.global_position) > 1.6 and actor.puede_mover_estados:
				_andar((a.global_position - actor.global_position).normalized())      # insiste en quedarse encima
			else:
				actor.entrada = Vector2.ZERO, 3.6)
	_ok(r.n >= 3 and "empujado" in r.estados and visto[0] > 60 and _ampli_puesto() == null, "Parlante: el que insiste en quedarse recibe %d empujones, y después vuelve a su espalda (quita %.2f)" % [r.n, r.danio])
	_ok(kit._ampli == null and kit._sin_ampli <= 0.0, "Parlante: lo tiene de nuevo")
	r = await _con("parlante", Vector3(0, 0, 1.4), func(_t: float) -> void:
		var a := _ampli_puesto()
		if a != null and not a.has_meta("mio"):
			a.set_meta("mio", true)
			_ok(a.is_in_group("objetivo_combate"), "Parlante: el jugador lo puede elegir de blanco")
			for k in 3:
				a.recibir_golpe(10), 1.0)
	_ok(_ampli_puesto() == null and kit._sin_ampli > 0.0 and not kit._listo("acople"), "Parlante: tres golpes lo rompen, y sin él no hay acople por %.1f s (golpes recibidos: %d)" % [kit._sin_ampli, r.n])
	kit._sin_ampli = 0.0
	r = await _con("parlante", Vector3(0, 0, 1.4), Callable(), 0.4)
	leon.queue_free()
	await _espera_cuadros(8)
	_ok(_ampli_puesto() == null, "Parlante: si él desaparece, el parlante también")
	_nuevo_leon()
	await _espera_cuadros(4)


func _prueba_balada() -> void:
	var v := [0.0]
	var r: Dictionary = await _con("balada", Vector3(0, 0, 2.0), func(_t: float) -> void:
		if v[0] == 0.0:
			v[0] = leon.vida)
	_ok("frenado" in r.estados and absf((leon.vida - v[0]) / leon.vida_max - 0.06) < 0.005, "Balada: frena al que la escucha, y si la termina se cura %.1f %%" % (100.0 * (leon.vida - v[0]) / leon.vida_max))
	var golpes := [0]
	v[0] = 0.0
	r = await _con("balada", Vector3(0, 0, 2.0), func(t: float) -> void:
		if v[0] == 0.0:
			v[0] = leon.vida
		if t > 1.6 + 0.4 * golpes[0] and golpes[0] < 3 and kit._nombre == "balada":
			golpes[0] += 1
			leon.recibir_golpe(20))
	_ok(golpes[0] == 3 and kit._nombre == "mareado" and leon.vida < v[0], "Balada: tres golpes se la cortan y no se cura (%s)" % kit._nombre)


## Peleando solo, todos sus ataques tienen que partir en un tiempo de la batería.
func _prueba_ritmo() -> void:
	_acomodar(3.0)
	kit._respira = 0.6
	var partes := []
	var antes := ""
	var reloj := 0.0
	while reloj < 26.0:
		await ultimo.listo
		var dt := get_process_delta_time()
		reloj += dt
		_mirar((leon.global_position + actor.global_position) * 0.5 + Vector3.UP, 0.4, 0.5, 9.0)      # lejos o fuera de la vista piensa menos seguido
		if kit._nombre != antes:
			antes = kit._nombre
			if antes != "" and tabla["ataques"].has(antes) and antes != "hachazo":
				partes.append(minf(kit._pulso, kit._tiempo - kit._pulso))
		leon.vida = maxf(leon.vida, leon.vida_max * 0.3)
		if actor.global_position.distance_to(centro) > 12.0:
			actor.colocar(_piso(centro))
	var peor := 0.0
	for p in partes:
		peor = maxf(peor, p)
	_ok(partes.size() >= 4 and peor < (0.07 if calidad < 3 else 0.25), "Ritmo: %d ataques seguidos, todos a menos de %.2f s de un tiempo" % [partes.size(), peor])      # (en calidad 3 piensa un cuadro de cada cuatro)


func _alcances() -> void:
	_todos = true
	_nuevo_leon()
	await _espera_cuadros(4)
	for id in tabla["ataques"]:
		var a: Dictionary = tabla["ataques"][id]
		var linea := ""
		for k in 4:
			var d := lerpf(maxf(0.9, float(a["de"])), float(a["hasta"]) - 0.05, k / 3.0)
			var r: Dictionary = await _con(id, Vector3(0, 0, d))
			linea += "  %.1f: %s" % [d, "%d (%.2f)" % [r.n, r.danio] if r.n > 0 else ("frena" if "frenado" in r.estados else "NADA")]
		print("  %-12s%s" % [id, linea])


# ------------------------------------------------------------------ película: el Jabalí Rockero en su pantano

## Como las ESCENAS de hiena_punk.gd. Lo que hace el jugador: "" quieto · "salta" (cada onda) · "esquiva" (se corre cuando marca, y le pega si queda
## tirado o mareado) · "rompe" (el parlante) · "tres" (los tres golpes que cortan la balada) · "entre" (se para entre dos púas) · "sigue" (la cuerda y el hachazo)
const TEMAS := [
	["jabali_rockero", "acorde", 4.2, "", -58, 12, 8.0, 1.3, "Acorde de poder", "Ondas de sonido que te empujan", 0.1],
	["jabali_rockero", "cuerda", 5.0, "sigue", -56, 12, 8.4, 1.3, "Cuerda suelta", "Te trae, y enseguida viene el hachazo", 1.5],
	["jabali_rockero", "puas", 5.6, "entre", -40, 20, 9.4, 1.0, "Púas de regalo", "Cinco líneas: párate entre dos", -0.3],
	["jabali_rockero", "mosh", 5.2, "esquiva", -60, 15, 9.0, 1.1, "Mosh", "Si te corres y falla, queda mareado: pégale", 0.5],
	["jabali_rockero", "bombo", 2.0, "salta", -56, 13, 7.6, 1.2, "Bombo", "Tres ondas en el piso: sáltalas", -0.4],
	["jabali_rockero", "parlante", 1.9, "rompe", 52, 13, 7.4, 1.1, "Parlante plantado", "Empuja solo; con tres golpes se rompe", 2.8],
	["jabali_rockero", "balada", 2.4, "tres", 50, 11, 7.0, 1.3, "Balada triste", "Si la termina se cura: tres golpes se la cortan", -2.2],
	["jabali_rockero", "salto", 5.6, "", -60, 14, 9.4, 1.5, "Salto del escenario", "Sal del círculo antes de que caiga", -0.4],
	["jabali_rockero", "derrape", 4.6, "", -54, 15, 9.0, 1.1, "Derrape de rodillas", "Deja un camino de fuego", -0.2],
	["jabali_rockero", "solo", 3.0, "", -64, 13, 9.4, 1.6, "Solo final", "Su golpe más fuerte. Después queda sin aire", -2.0],
]


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	_textos()
	_filmando = true
	suave = 1.0
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 4)
	await _escena(["jabali_rockero", "acorde", 4.0, "", -58, 17, 7.6, 1.0, "", "", -9.0])      # deja todo cargado
	cuadros = 0
	for o in arena.get_children():
		_de_antes[o] = true
	var cuales := OS.get_environment("SOLO").split("+", false)
	if cuales.is_empty() or "saluda" in cuales:
		await _saluda()
	for q in TEMAS:
		if cuales.is_empty() or q[1] in cuales:
			await _escena(q)
	if cuales.is_empty() or "pelea" in cuales:
		await _pelea_libre(11.0)


func _saluda() -> void:
	await _colocar_escena(["jabali_rockero", "acorde", 6.0, "", 0, 6, 5.0, 1.4, "Jabalí Rockero · Nv %d" % int(ficha.nivel), "Reemplaza al Jabalí bravo en los pantanos"])
	leon.datos["agresivo"] = false                         # que no quiera pelear mientras se presenta
	actor.hide()
	await _presentar(0.1)
	kit._una_vez("Te_vio", kit.GESTO, 0.0, 1.0, 0.0, "jabali_rockero_te_vio")
	await _presentar(3.4)
	kit._una_vez("Prueba_de_sonido", kit.GESTO, 0.2, 1.0, 0.0, "jabali_rockero_gesto_prueba_de_sonido")
	detalle.text = "Su batería la toca Fusa, una pulga"
	await _presentar(3.2, 30.0)
	leon.datos["agresivo"] = true
	actor.show()


func _colocar_escena(q: Array) -> void:
	kit._sin_ampli = 0.0                                   # si se lo rompieron en la toma anterior, acá lo tiene de nuevo
	kit._sigue = ""
	await super(q)


## Entre toma y toma está en guardia sin pelear: si pudiera, te «vería» de nuevo en cada cuadro, con su grito de alerta.
func _escena(q: Array) -> void:
	leon.datos["agresivo"] = false
	await super(q)
	leon.datos["agresivo"] = true


func _presentar(s: float, giro := 44.0) -> void:
	var t := 0.0
	while t < s:
		await ultimo.listo
		t += get_process_delta_time()
		leon._estado = "paseo"
		leon._espera = 9.0
		_de_pie()
		var k := smoothstep(0.0, 1.0, t / s)
		_mirar(leon.global_position + Vector3(0, 1.5, 0), GIRA + deg_to_rad(lerpf(giro, giro - 26.0, k)), deg_to_rad(6.0), lerpf(5.4, 4.0, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])


func _actua(hace: String, t: float, a: Dictionary, lleva: Dictionary) -> void:
	var v := leon.global_position - actor.global_position
	v.y = 0.0
	match hace:
		"salta":
			for g in a["golpes"]:
				if kit._t > float(g["t"]) - 0.16 and kit._t < float(g["t"]) and actor.is_on_floor():
					actor.saltar()
		"entre":
			if kit._fijo and kit._nombre == "puas":
				_andar(_entre_puas())
		"sigue":
			if kit._sigue != "":                           # como en la pelea: el hachazo no espera
				leon._estado = "caza"
				kit._respira = 0.0
		"esquiva":
			if kit._nombre == "mosh" and kit._fijo and kit._t < float(a["golpes"][0]["t"]) + 0.15:
				if not lleva.has("va"):
					lleva["va"] = v.normalized().rotated(Vector3.UP, -1.6)
				_andar(lleva["va"])
			elif kit._nombre == "mareado":
				_acercarse_y_pegar(v, t, lleva)
		"rompe":
			var g := _ampli_puesto()
			if g == null:
				return
			if kit._nombre == "" and t < 4.4:              # se va para atrás, como en la pelea
				leon._estado = "caza"
				kit._huye = 0.2
			var d := g.global_position - actor.global_position
			d.y = 0.0
			if actor.puede_mover_estados:
				if d.length() > 1.95:
					_andar(d.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					lleva["ya"] = t + 0.1
					actor._angulo = atan2(d.x, d.z)
					actor.atacar()
		"tres":
			if t > 2.2 and int(lleva["n"]) < 3 and kit._nombre == "balada":
				if v.length() > 1.9:
					_andar(v.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					lleva["ya"] = t + 0.6
					lleva["n"] = int(lleva["n"]) + 1
					actor._angulo = atan2(v.x, v.z)
					actor.atacar()
					_da_en = 0.2
	_dar()


func _acercarse_y_pegar(v: Vector3, t: float, lleva: Dictionary) -> void:
	if v.length() > 1.8:
		_andar(v.normalized())
	elif t > float(lleva.get("ya", 0.0)):
		lleva["ya"] = t + 0.6
		actor._angulo = atan2(v.x, v.z)
		actor.atacar()
		_da_en = 0.2


## Una pelea de verdad, desde atrás del gato: él elige sus ataques, siempre a ritmo; al final cae.
func _pelea_libre(s: float) -> void:
	_barre()
	await _colocar_escena(["jabali_rockero", "acorde", 5.0, "", 20, 17, 8.8, 1.1, "Peleando de verdad", "Elige solo qué hacer, y siempre a ritmo"])
	leon.vida = leon.vida_max * 0.6
	kit._vida = leon.vida
	leon._estado = "caza"
	kit._respira = 0.2
	_dado = 0.02
	var lleva := {"pega": 0.8, "fin": false}
	await _rodar(s + 6.5, func(t: float) -> void:
		_de_pie()
		if not is_instance_valid(leon):
			return                                         # ya se fue en su nube
		var v := leon.global_position - actor.global_position
		v.y = 0.0
		plan.dist = 7.2 + maxf(0.0, v.length() - 2.5) * 0.9 if not lleva["fin"] else 6.6
		if t > s and not lleva["fin"] and kit._nombre == "" and v.length() < 3.6:
			lleva["fin"] = true
			detalle.text = "Deja su botín y, con suerte, su carta"
			plan.leon = 0.95
			plan.giro = 38.0
			plan.alt = 12.0
			actor.atacar()
			leon.vida = 60.0
			kit._vida = 60.0
			leon.recibir_golpe(74)
		if leon._estado != "ko":
			if kit.ocupado() and kit._fijo and v.length() < 6.0:
				_andar(v.normalized().rotated(Vector3.UP, 1.75))
			elif v.length() > 2.1:
				_andar(v.normalized())
			elif t > float(lleva["pega"]):
				lleva["pega"] = t + 0.75
				actor._angulo = atan2(v.x, v.z)
				actor.atacar()
				_da_en = 0.2
			_dar()
		_poner_fichas())
	_dado = 0.0
	_limpiar()
