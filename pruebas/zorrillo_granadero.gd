extends "res://pruebas/tecnicas.gd"
## El Zorrillo Granadero peleando con sus técnicas (juego3d/combate/zorrillo_granadero.gd). Abrir pruebas/zorrillo_granadero.tscn y darle F6: las mismas
## teclas que tecnicas.gd. Sin mirar: graba_godot.py corre pruebas/zorrillo_granadero.tscn PRUEBA=1 [MUNDO=1]
##   lo mismo que prueban los demás (pega, se esquiva, no deja sin mando más de 2 s, no toca a los que miran) y, aparte, lo que solo hace él: la nube que
##   prende, la mina, el charco, la pared de fuego, la trinchera, la cola en alto, el cinturón, el salto cohete y que pelee de lejos.
##   ALCANCES=1 desde qué distancias acierta cada uno · LUGARES=1 MUNDO=1 busca dónde ponerlo junto a cada lince (va en SUELTOS, en campamentos.py)
## Video: graba_godot.py video pruebas/zorrillo_granadero.tscn zorrillo.avi 1280x720 PELICULA=1 MUNDO=1 LUGAR=120,369 [SOLO=toma+toma]   (la pradera: en su
##   campamento los árboles tapan la cámara)

const APARTE := ["mina", "aji", "trinchera", "cola_en_alto", "cinturon"]      # se prueban con lo suyo
var _todos := false


func _ready() -> void:
	quien = "zorrillo_granadero"
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_zorrillo_granadero.json"))[quien]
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
	for o in arena.get_children():
		_de_antes[o] = true
	if OS.get_environment("LUGARES") != "":
		_lugares()
		get_tree().quit()
		return
	if OS.get_environment("ALCANCES") != "":
		await _alcances()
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


func _lejos(a: Dictionary) -> float:
	return 0.9 if a.has("huye") else super(a)              # ese, solo con el jugador encima (y mientras tanto retrocede un poco)


# ------------------------------------------------------------------ lo que solo hace él

func _pon(p: Vector3) -> void:
	actor.colocar(_piso(centro + p))


## Lo que quedó del ataque anterior (nubes, llamas, minas) no pasa al que sigue.
func _sin_sobras() -> void:
	if _de_antes.is_empty():
		return
	for o in arena.get_children():
		if not _de_antes.has(o) and o != leon and not str(o.name).begins_with("Trozo"):
			o.free()
	kit._nubes.clear()


## Corre un ataque con el jugador parado en `p` (medido desde él). hacer(segundo) se llama en cada cuadro.
func _con(id: String, p: Vector3, hacer := Callable(), cola := 0.0, limpio := true) -> Dictionary:
	if limpio:
		_acomodar(3.0)
	_pon(p)
	var ahi: Vector3 = leon.global_position
	await _espera_cuadros(6)
	_pon(p)
	leon.global_position = ahi                             # mientras tanto retrocede: vuelve a donde se pidió
	kit._antes = ahi
	kit._que = 0
	kit._hacer(id)
	var v0: float = actor.vida
	var t := 0.0
	var n := 0
	var ultima := v0
	var estados := {}
	var alto := 0.0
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
		alto = maxf(alto, actor.modelo.global_position.y - actor.global_position.y)
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	return {"danio": (v0 - actor.vida) / float(ficha.ataque), "n": n, "estados": estados.keys(), "t": t, "alto": alto}


func _hay_mina() -> Node3D:
	for o in arena.get_children():
		if str(o.name).begins_with("MinaSaltarina") and not o.is_queued_for_deletion():
			return o
	return null


func _lo_suyo() -> void:
	print("lo que solo hace él:")
	# la nube y el chispazo
	_acomodar(5.0)
	await _espera_cuadros(3)
	_ok(not kit._listo("chispazo"), "Chispazo: sin nube no lo elige")
	await _con("tufo", Vector3(0, 0, 5.0))
	_ok(kit._nubes.size() == 1 and kit._listo("chispazo"), "Bomba de tufo: queda la nube, y con ella puede hacer el Chispazo")
	var cosas: Array = kit._nubes[0]["cosas"].duplicate()
	_limpiar()
	var r: Dictionary = await _con("chispazo", kit._nubes[0]["pos"] - centro, Callable(), 0.0, false)
	_ok(r.n >= 1 and r.danio > 1.0 and kit._nubes.is_empty(), "Chispazo: revienta la nube entera (quita %.2f)" % r.danio)
	await _espera_cuadros(60)
	_ok(cosas.all(func(c) -> bool: return not is_instance_valid(c)), "Chispazo: la nube se va del piso")
	await _con("tufo", Vector3(0, 0, 3.4))
	_limpiar()
	var v: float = leon.vida
	var fue := kit._nubes[0]["pos"] as Vector3
	leon.global_position = _piso(fue + Vector3(0, 0, -2.0))      # la nube lo alcanza a él también
	kit._antes = leon.global_position
	kit.ataques["chispazo"]["de"] = 0.0
	r = await _con("chispazo", fue - centro + Vector3(0, 0, 0.6), Callable(), 0.0, false)
	kit.ataques["chispazo"]["de"] = tabla["ataques"]["chispazo"]["de"]
	_ok(kit._nombre == "mareado" and v - leon.vida > leon.vida_max * 0.05, "Chispazo: si él está adentro también le toca (pierde %d de %d y queda mareado)" % [int(v - leon.vida), int(leon.vida_max)])
	# la nube envenena al que entra
	r = await _con("tufo", Vector3(4.0, 0, 5.0), func(t: float) -> void:
		if t > 0.3 and t < 1.3:
			_pon(Vector3(-4.0, 0, 5.0))
		elif t > 1.7 and not kit._nubes.is_empty():
			_pon(kit._nubes[0]["pos"] - centro), 1.0)
	_ok(r.n >= 1 and "veneno" in r.estados and "frenado" not in r.estados, "Bomba de tufo: entrar a la nube envenena (%s)" % ", ".join(r.estados))
	# la mina
	r = await _con("mina", Vector3(0, 0, 4.0), func(t: float) -> void:
		if t > 0.5 and t < 0.6:
			_pon(Vector3(3.0, 0, 4.0)), 2.0)
	var mina := _hay_mina()
	_ok(mina != null and r.n == 0, "Mina: queda en el piso esperando y a tres bloques no hace nada")
	if mina != null:
		_pon(mina.global_position - centro + Vector3(0.5, 0, 0))
		var alto := 0.0
		var t := 0.0
		var v0: float = actor.vida
		while t < 2.0:
			await ultimo.listo
			t += get_process_delta_time()
			alto = maxf(alto, actor.modelo.global_position.y - actor.global_position.y)
		_ok(alto > 1.2 and v0 - actor.vida > float(ficha.ataque) * 0.5 and _hay_mina() == null, "Mina: al pisarla lo eleva %.1f bloques y quita %.2f" % [alto, (v0 - actor.vida) / float(ficha.ataque)])
	r = await _con("mina", Vector3(0, 0, 3.0), func(t: float) -> void:
		if t > 0.5:
			_andar(Vector3.RIGHT))
	_ok(r.n == 0, "Mina: caminando desde que cae no le pasa nada")
	_pon(Vector3(8, 0, 0))
	var dura := 0.0
	while _hay_mina() != null and dura < 15.0:
		await ultimo.listo
		dura += get_process_delta_time()
	_ok(_hay_mina() == null and dura > 7.0, "Mina: si nadie la pisa se apaga sola")
	# el charco y la pared de fuego
	r = await _con("huevo", Vector3(3.0, 0, 4.0), func(t: float) -> void:
		if t > 0.4 and t < 1.4:
			_pon(Vector3(-3.0, 0, 4.0))
		elif t > 1.8:
			_pon(Vector3(3.0, 0, 4.0) + (kit._dir * 0.0)), 0.6)
	_ok("frenado" in r.estados and r.danio < 0.1, "Huevo podrido: el charco frena (%s)" % ", ".join(r.estados))
	r = await _con("aji", Vector3(0, 0, 4.0))
	_ok("quemado" in r.estados and r.danio > 0.4, "Ají: parado donde cae, quema (quita %.2f)" % r.danio)
	r = await _con("aji", Vector3(0, 0, 4.0), func(t: float) -> void:
		if kit._fijo and t < 1.4:
			_andar(Vector3.BACK))
	_ok(r.n == 0, "Ají: un paso atrás y no le pasa nada")
	for q in [[1.6, true], [2.6, false]]:                  # la pared mide dos bloques para cada lado
		var x: float = q[0]
		r = await _con("aji", Vector3(0, 0, 4.0), func(t: float) -> void:
			if t > 0.9 and t < 1.3:
				_pon(Vector3(0, 0, 7.0))
			elif t >= 1.3:
				_pon(Vector3(x, 0, 4.0)), 0.5)
		_ok(("quemado" in r.estados) == q[1], "Ají: a %.1f del medio la pared %s" % [x, "quema" if q[1] else "ya no llega"])
	# la trinchera
	for q in [[0.0, 40], [170.0, 100]]:
		var perdio := [0.0]
		var a := deg_to_rad(float(q[0]))
		await _con("trinchera", Vector3(0, 0, 4.0), func(t: float) -> void:
			if t > 1.6:
				_pon(Vector3(sin(a), 0, cos(a)) * 1.8)
			if t > 2.2 and perdio[0] == 0.0:
				var antes: float = leon.vida
				leon.recibir_golpe(100)
				perdio[0] = antes - leon.vida)
		_ok(absf(perdio[0] - float(q[1])) < 2.0, "Trinchera: pegándole a %d grados de su frente pierde %d de 100" % [int(q[0]), int(perdio[0])])
	# la cola en alto
	r = await _con("cola_en_alto", Vector3(0, 0, 3.6))
	_ok("veneno" in r.estados and "cegado" in r.estados and "aterrorizado" not in r.estados, "Cola en alto: de frente envenena y ciega (%s)" % ", ".join(r.estados))
	r = await _con("cola_en_alto", Vector3(0, 0, 2.0))
	_ok("aterrorizado" in r.estados, "Cola en alto: a menos de 3 bloques además asusta")
	r = await _con("cola_en_alto", Vector3(0, 0, 2.0), func(t: float) -> void:
		var d: Vector3 = actor.global_position - leon.global_position
		d.y = 0.0
		if t > 0.35:
			_andar(d.normalized().cross(Vector3.UP) + (d.normalized() * clampf(2.0 - d.length(), -0.4, 0.4))))
	_ok(r.n == 0, "Cola en alto: rodeándolo a pie se salva")
	var golpes := [0]
	r = await _con("cola_en_alto", Vector3(0, 0, 2.0), func(t: float) -> void:
		if t > 0.3:
			_pon(Vector3(0, 0, -1.6))
		if t > 0.6 + 0.4 * golpes[0] and golpes[0] < 3 and kit._nombre == "cola_en_alto":
			golpes[0] += 1
			leon.recibir_golpe(20))
	_ok(golpes[0] == 3 and kit._nombre == "mareado", "Cola en alto: tres golpes por la espalda lo botan (%s)" % kit._nombre)
	# el cinturón
	r = await _con("cinturon", Vector3(0, 0, 4.0))
	_ok(r.n >= 1, "Todo el cinturón: parado donde estaba le cae algo (%d golpes, quita %.2f, %s)" % [r.n, r.danio, ", ".join(r.estados)])
	r = await _con("cinturon", Vector3(0, 0, 4.0), func(_t: float) -> void:
		if kit._fijo and kit._nombre == "cinturon":
			var d: Vector3 = kit._lugar - actor.global_position
			d.y = 0.0
			_andar(d.normalized() if d.length() > 0.2 else Vector3.ZERO))
	_ok(r.n == 0, "Todo el cinturón: caminando al hueco del medio se salva (quita %.2f)" % r.danio)
	# el salto cohete
	var de := Vector3.ZERO
	r = await _con("salto_cohete", Vector3(0, 0, 1.0))
	de = leon.global_position - centro
	_ok(r.n >= 1 and "cegado" in r.estados and absf(de.z + 5.0) < 0.4 and leon._modelo.position.length() < 0.1, "Salto cohete: ciega al que está encima y cae a %.1f bloques" % absf(de.z))
	# pelea de lejos
	_acomodar(2.4)
	kit._respira = 99.0
	var lejos := 0.0
	var tt := 0.0
	while tt < 3.0:
		await ultimo.listo
		tt += get_process_delta_time()
		kit._respira = 99.0
	lejos = leon.global_position.distance_to(actor.global_position)
	_ok(lejos > 3.2 and lejos < 4.2, "Si se le acercan, retrocede hasta quedar a %.1f bloques" % lejos)
	_acomodar(9.0)
	kit._respira = 99.0
	tt = 0.0
	while tt < 4.0:
		await ultimo.listo
		tt += get_process_delta_time()
		kit._respira = 99.0
	lejos = leon.global_position.distance_to(actor.global_position)
	_ok(lejos > 5.5 and lejos < 7.0, "Y si está lejos, se acerca solo hasta %.1f" % lejos)


## Desde cada distancia a la que elige un ataque, ¿le pega a uno que no se mueve? (si falla de lejos, el ataque es puro teatro)
func _alcances() -> void:
	_todos = true
	_nuevo_leon()
	await _espera_cuadros(4)
	for id in tabla["ataques"]:
		var a: Dictionary = tabla["ataques"][id]
		if a["golpes"].is_empty():
			continue
		var linea := ""
		for k in 4:
			var d := lerpf(maxf(0.9, float(a["de"])), float(a["hasta"]) - 0.05, k / 3.0)
			var r: Dictionary = await _con(id, Vector3(0, 0, d), Callable(), 1.5 if id == "mina" else 0.0)
			linea += "  %.1f: %s" % [d, "%d (%.2f)" % [r.n, r.danio] if r.n > 0 else "NADA"]
		print("  %-12s%s" % [id, linea])


# ------------------------------------------------------------------ dónde ponerlo

func _parejo(c: Vector3, r: int) -> int:
	var n := 0
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			var p := c + Vector3(x, 0, z)
			n += 1 if not arena.es_agua_o_lava(arena.celda_de(p)) and absf(_piso(p).y - c.y) < 0.6 else 0
	return int(100.0 * n / float((2 * r + 1) * (2 * r + 1)))


func _lugares() -> void:
	var todos := []
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
		for p in JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos:
			if p.tipo != quien:
				todos.append([str(p.tipo), Vector3(p.x, 0, p.z)])
	for lince in todos.filter(func(p: Array) -> bool: return p[0] == "lince_salvaje").map(func(p: Array) -> Vector3: return p[1]):
		arena.preparar(arena.celda_de(lince))
		while not arena._pendientes.is_empty():
			arena._armar_trozo(arena._pendientes.pop_front())
		var medio := _piso(lince)
		print("lince en %.1f, %.1f · alto %.1f" % [lince.x, lince.z, medio.y])
		if OS.get_environment("LUGARES") == "mapa":            # el alto de cada bloque (~ = agua)
			for z in range(-16, 17):
				var linea := "%7.1f " % (floorf(lince.z) + z + 0.5)
				for x in range(-16, 17):
					var c := _piso(Vector3(floorf(lince.x) + x + 0.5, 0, floorf(lince.z) + z + 0.5))
					linea += " ~~" if arena.es_agua_o_lava(arena.celda_de(c)) else "%3d" % int(c.y)
				print(linea)
		var lista := []
		for x in range(-13, 14):
			for z in range(-13, 14):
				var c := _piso(Vector3(floorf(lince.x) + x + 0.5, 0, floorf(lince.z) + z + 0.5))
				var d := Vector2(c.x - lince.x, c.z - lince.z).length()
				if d < 5.0 or d > 13.0 or absf(c.y - medio.y) > (float(OS.get_environment("ALTO")) if OS.get_environment("ALTO") != "" else 2.1) or arena.es_agua_o_lava(arena.celda_de(c)):
					continue
				var cerca := 99.0
				for p in todos:
					cerca = minf(cerca, Vector2(p[1].x - c.x, p[1].z - c.z).length())
				if cerca >= 4.0:
					lista.append([_parejo(c, 5) - absf(d - 8.0) * 2.0 + minf(cerca, 7.0) * 2.0, c, d, cerca])
		lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		var ya := []
		for q in lista:
			if ya.all(func(v: Vector3) -> bool: return v.distance_to(q[1]) > 4.0) and ya.size() < 9:
				ya.append(q[1])
				print("  (\"%s\", %.1f, %.1f) · parejo %d %% · alto %.1f · a %.1f del lince y a %.1f del más cercano" % [quien, q[1].x, q[1].z, _parejo(q[1], 5), q[1].y, q[2], q[3]])


# ------------------------------------------------------------------ película: el Zorrillo en el campamento del lince

## Como las TOMAS de tecnicas.gd. Lo que hace el jugador: "" quieto · "sale:segundo:lado" · "mina" (la pisa) · "charco" (sale de él) · "atras" (un paso
## atrás) · "rodea" (le pega de frente y después por la espalda) · "espalda" (tres golpes por atrás) · "hueco" (corre al medio) · "adentro" (él queda en su nube)
const ESCENAS := [
	["zorrillo_granadero", "granadazo", 4.6, "", -58, 10, 7.6, 1.2, "Granadazo", "Su ataque básico: no camines en línea recta", -0.2],
	["zorrillo_granadero", "tufo", 5.0, "nube", -52, 15, 9.0, 1.1, "Bomba de tufo", "La nube te envenena y se queda", 0.0],
	["zorrillo_granadero", "mina", 4.4, "mina", 56, 13, 7.8, 1.5, "Mina saltarina", "Mira la luz roja: si la pisas, te eleva", 1.6],
	["zorrillo_granadero", "huevo", 4.2, "charco", 50, 16, 8.0, 1.0, "Huevo podrido", "El charco te frena", 1.0],
	["zorrillo_granadero", "aji", 4.4, "atras", -40, 17, 8.8, 1.0, "Granada de ají", "Una pared de fuego: retrocede o crúzala por la punta", 1.4],
	["zorrillo_granadero", "trinchera", 3.6, "rodea", -46, 14, 7.8, 1.0, "Trinchera", "De frente casi no le duele: rodéalo", -0.8],
	["zorrillo_granadero", "salto_cohete", 1.3, "", -68, 12, 9.4, 1.3, "Salto cohete", "Te ciega y se escapa cinco bloques", 0.0],
	["zorrillo_granadero", "cola_en_alto", 2.6, "espalda", -58, 12, 7.0, 1.3, "Cola en alto", "Corre a su espalda: tres golpes lo botan", 0.6],
	["zorrillo_granadero", "cinturon", 4.2, "hueco", 28, 36, 15.0, 0.2, "Todo el cinturón", "Cada color pone lo suyo: corre al hueco del medio", -2.4],
]
var _gira := 0.0                      # en su sitio de la película, hacia dónde mira él: al sol
var _filmando := false
var _de_antes := {}
var _dado := 0.0
var _da_en := -1.0


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	_textos()
	_gira = float(OS.get_environment("GIRA")) if OS.get_environment("GIRA") != "" else 3.35
	_filmando = true
	suave = 1.0
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 4)
	await _escena(["zorrillo_granadero", "granadazo", 4.6, "", -58, 10, 7.6, 1.2, "", "", -9.0])      # deja todo cargado
	cuadros = 0
	for o in arena.get_children():
		_de_antes[o] = true
	var cuales := OS.get_environment("SOLO").split("+", false)
	if cuales.is_empty() or "saluda" in cuales:
		await _saluda()
	for q in ESCENAS:
		if cuales.is_empty() or q[1] in cuales:
			await _escena(q)
	if cuales.is_empty() or "pelea" in cuales:
		await _pelea_libre(12.0)


func _acomodar(d: float) -> void:
	super(d)
	_sin_sobras()
	if _filmando:
		actor.colocar(_piso(centro + Vector3(0, 0, d).rotated(Vector3.UP, _gira)))
		leon._angulo = _gira
		leon._modelo.rotation.y = _gira


func _colocar_escena(q: Array) -> void:
	await super(q)
	leon.vida = leon.vida_max                              # que aguante la toma entera: si cae a la mitad, después no se lo ve caer
	kit._vida = leon.vida
	actor._angulo = _gira + PI
	actor.modelo.rotation.y = _gira + PI


## Su cara: te ve por primera vez, y la cámara se acerca despacio.
func _saluda() -> void:
	await _colocar_escena(["zorrillo_granadero", "granadazo", 6.0, "", 0, 6, 5.0, 1.4, "Zorrillo Granadero · Nv %d" % int(ficha.nivel), "Acampa con el Lince Comando"])
	kit._una_vez("Te_vio", kit.GESTO, 0.0, 1.0, 0.0, quien + "_te_vio")
	actor.hide()
	var t := 0.0
	while t < 3.2:
		await ultimo.listo
		t += get_process_delta_time()
		leon._estado = "paseo"
		leon._espera = 9.0
		_de_pie()
		var k := smoothstep(0.0, 1.0, t / 3.2)
		_mirar(leon.global_position + Vector3(0, 1.0, 0), _gira + deg_to_rad(lerpf(40.0, 16.0, k)), deg_to_rad(7.0), lerpf(4.4, 3.2, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])
	actor.show()


func _escena(q: Array) -> void:
	_sin_sobras()
	await _colocar_escena(q)
	var id: String = q[1]
	var a: Dictionary = tabla["ataques"][id]
	leon._estado = "paseo"                                 # quieto y mirando hasta que empieza
	leon._espera = 9.0
	kit._estado = "caza"
	var lleva := {"n": 0}
	await _rodar(0.35, func(_t: float) -> void:
		_de_pie()
		_poner_fichas())
	leon._estado = "caza"
	kit._hacer(id)
	var dura := float(a["dura"]) + 0.35 + float(q[10]) + (3.2 if str(q[3]) == "nube" else 0.0)
	await _rodar(dura, func(t: float) -> void:
		_de_pie()
		kit._respira = 9.0
		kit._huye = 0.0
		if kit._nombre == "":
			if str(q[3]) == "nube" and not lleva.has("ya"):
				lleva["ya"] = true                         # y enseguida prende su propia nube
				rotulo.text = "Chispazo"
				detalle.text = "La prende entera: no te quedes adentro"
				kit._hacer("chispazo")
				return
			if leon._estado == "ko":
				return
			leon._estado = "paseo"                         # terminó: se queda en guardia
			leon._espera = 9.0
			kit._estado = "caza"
			kit._pelea = kit._reloj
		_actua(str(q[3]), t, a, lleva)
		_poner_fichas())
	_limpiar()
	_poner_fichas()


func _actua(hace: String, t: float, a: Dictionary, lleva: Dictionary) -> void:
	var v := leon.global_position - actor.global_position
	v.y = 0.0
	match hace:
		"nube":                                            # tose adentro, y sale caminando antes de que prenda
			if kit._nombre == "chispazo" and kit._fijo and kit._t > 0.35:
				_andar(v.normalized().rotated(Vector3.UP, 1.7))
		"mina":                                            # se corre cuando cae y después vuelve sin mirar el piso
			if t > 0.35 and t < 1.0:
				_andar(v.normalized().rotated(Vector3.UP, 2.0))
			elif t > 2.0:
				for o in arena.get_children():
					if str(o.name).begins_with("MinaSaltarina") and o._pisada < 0.0:
						_andar((o.global_position - actor.global_position).normalized())
		"charco":
			if t > 1.8:
				_andar(v.normalized().rotated(Vector3.UP, 1.5))
		"atras":
			if kit._fijo and t < 1.1:
				_andar(-v.normalized())
		"rodea":
			if t > 1.5 and int(lleva["n"]) < 2:            # dos de frente
				if v.length() > 2.0:
					_andar(v.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					_zarpazo(v, t, lleva)
			elif int(lleva["n"]) >= 2 and t > float(lleva["ya"]):
				if v.normalized().dot(-kit._frente()) > -0.5:
					_andar((v.normalized().rotated(Vector3.UP, 1.45)))
				else:
					_zarpazo(v, t, lleva)
		"espalda":
			if t > 0.3 and kit._nombre == "cola_en_alto":
				if v.normalized().dot(-kit._frente()) > -0.6:
					_andar(v.normalized().rotated(Vector3.UP, 1.25 if v.length() > 1.6 else 1.6))
				elif t > float(lleva.get("ya", 0.0)):
					_zarpazo(v, t, lleva)
		"hueco":
			var d: Vector3 = kit._lugar - actor.global_position
			d.y = 0.0
			if t > 0.75 and kit._fijo and kit._nombre == "cinturon" and d.length() > 0.2:
				_andar(d.normalized())
	_dar()


func _zarpazo(v: Vector3, t: float, lleva: Dictionary) -> void:
	lleva["n"] = int(lleva["n"]) + 1
	lleva["ya"] = t + 0.5
	actor._angulo = atan2(v.x, v.z)
	actor.atacar()
	_da_en = 0.2


## El golpe del gato, a la mitad de su zarpazo.
func _dar() -> void:
	if _da_en > 0.0:
		_da_en -= get_process_delta_time()
		if _da_en <= 0.0 and leon.global_position.distance_to(actor.global_position) < 3.2:
			leon.recibir_golpe(maxi(1, int(_dado * leon.vida_max)) if _dado > 0.0 else 40)


## Una pelea de verdad, desde atrás del gato: él elige sus ataques y el gato se corre de lo que ve marcado; al final cae.
func _pelea_libre(s: float) -> void:
	_sin_sobras()
	await _colocar_escena(["zorrillo_granadero", "granadazo", 6.0, "", 48, 17, 8.8, 1.0, "Peleando de verdad", "Él elige qué tirar y se mantiene lejos"])
	leon.vida = leon.vida_max * 0.8
	kit._vida = leon.vida
	leon._estado = "caza"
	kit._respira = 0.2
	_dado = 0.03
	var lleva := {"pega": 0.8, "fin": false}
	await _rodar(s + 4.8, func(t: float) -> void:
		_de_pie()
		if not is_instance_valid(leon):
			return
		var v := leon.global_position - actor.global_position
		v.y = 0.0
		plan.dist = 7.2 + maxf(0.0, v.length() - 2.5) * 0.8 if not lleva["fin"] else 5.6
		if not lleva["fin"] and (t > s + 1.0 or (t > s and kit._nombre == "" and v.length() < 4.2)):
			lleva["fin"] = true
			detalle.text = "Y así cae"
			plan.leon = 0.95
			plan.giro = 82.0
			plan.alt = 12.0
			actor.atacar()
			leon.recibir_golpe(int(leon.vida_max * 3))
		if leon._estado != "ko":
			if kit.ocupado() and kit._fijo and kit._t < float(kit._a["golpes"][0]["t"] if not kit._a.is_empty() and not kit._a["golpes"].is_empty() else 0.0):
				_andar(v.normalized().rotated(Vector3.UP, 1.6))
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
