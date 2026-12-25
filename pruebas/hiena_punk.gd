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


## Desde cada distancia a la que ella elige un ataque, ¿le pega a uno que no se mueve? (ALCANCES=1; si falla de lejos, el ataque es puro teatro.)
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
			var r: Dictionary = await _con(id, Vector3(0, 0, d), Callable(), 1.5 if id == "globo" else 0.0)
			linea += "  %.1f: %s" % [d, "%d (%.2f)" % [r.n, r.danio] if r.n > 0 else "NADA"]
		print("  %-12s%s" % [id, linea])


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


# ------------------------------------------------------------------ película: la Hiena Punk en su fortaleza

## Como las TOMAS de tecnicas.gd. Lo que hace el jugador: "" quieto · "sale:segundo:lado" · "salta" · "camina" (cuando ella marca el piso) · "revienta" (el
## globo) · "tres" (los tres golpes que cortan el baile) · "ojo" (corre al ojo del dibujo) · "firma" (se queda y después sale del charco).
const ESCENAS := [
	["hiena_punk", "firma", 3.4, "firma", 52, 17, 7.6, 1.0, "Firma pegajosa", "El charco amarillo te frena", 0.5],
	["hiena_punk", "raya", 3.6, "", -50, 16, 8.0, 1.0, "Raya caliente", "El rojo prende y te quema", 0.6],
	["hiena_punk", "pintura", 2.0, "", -48, 9, 5.8, 1.3, "Pintura en la cara", "El morado te ciega", 0.3],
	["hiena_punk", "hoyo", 5.4, "camina", -52, 17, 9.4, 1.0, "Hoyo pintado", "Si te corres y falla, queda mareada: pégale", 0.5],
	["hiena_punk", "paseo", 3.0, "", -56, 13, 10.0, 1.0, "Paseo", "Te engancha y te lleva a la rastra", 0.7],
	["hiena_punk", "patineta", 5.4, "salta", -66, 12, 8.6, 1.1, "Patineta suelta", "Sáltala, y ojo que vuelve", 0.2],
	["hiena_punk", "globo", 4.2, "revienta", 44, 12, 7.4, 1.3, "Globo de chicle", "Te sigue: reviéntalo de un golpe", -0.2],
	["hiena_punk", "bombardeo", 4.0, "", 56, 15, 8.8, 1.6, "Bombardeo de Pelusa", "Si te quedas quieto, te caen los tres tarros", 0.0],
	["hiena_punk", "pogo", 2.0, "tres", 58, 11, 6.6, 1.3, "Pogo", "Tres golpes le cortan el baile", -0.4],
	["hiena_punk", "obra", 3.0, "ojo", 20, 35, 13.4, 0.4, "Obra maestra", "Corre a un ojo del dibujo: es lo único que no arde", -0.6],
]
const GIRA := 3.35                    # en su sitio de la película, hacia dónde mira ella: al sol
var _filmando := false
var _dibujo := Vector3.INF
var _de_golpe := true
var _de_antes := {}
var _dado := 0.0
var _da_en := -1.0


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	_textos()
	_filmando = true
	suave = 1.0
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 4)
	await _escena(["hiena_punk", "firma", 3.4, "", -58, 17, 7.6, 1.0, "", "", -9.0])      # deja todo cargado
	cuadros = 0
	for o in arena.get_children():
		_de_antes[o] = true
	if OS.get_environment("QUE_HAY") != "":
		for o in arena.get_children():
			print("hay ", o.name, " ", o.get_class())
	var cuales := OS.get_environment("SOLO").split("+", false)
	if cuales.is_empty() or "saluda" in cuales:
		await _saluda()
	for q in ESCENAS:
		if cuales.is_empty() or q[1] in cuales:
			await _escena(q)
	if cuales.is_empty() or "pelea" in cuales:
		await _pelea_libre(11.0)


func _acomodar(d: float) -> void:
	super(d)
	if _filmando:
		actor.colocar(_piso(centro + Vector3(0, 0, d).rotated(Vector3.UP, GIRA)))
		leon._angulo = GIRA
		leon._modelo.rotation.y = GIRA


func _colocar_escena(q: Array) -> void:
	_de_golpe = true
	await super(q)
	actor._angulo = GIRA + PI
	actor.modelo.rotation.y = GIRA + PI


## Su cara: te ve por primera vez, y la cámara se acerca despacio.
func _saluda() -> void:
	await _colocar_escena(["hiena_punk", "firma", 6.0, "", 0, 6, 5.0, 1.4, "Hiena Punk · Nv 20", "Minijefe nueva: hay una en cada fortaleza"])
	kit._una_vez("Te_vio", kit.GESTO, 0.0, 1.0)
	actor.hide()
	var t := 0.0
	while t < 3.6:
		await ultimo.listo
		t += get_process_delta_time()
		leon._estado = "paseo"
		leon._espera = 9.0
		_de_pie()
		var k := smoothstep(0.0, 1.0, t / 3.6)
		_mirar(leon.global_position + Vector3(0, 1.45, 0), GIRA + deg_to_rad(lerpf(44.0, 20.0, k)), deg_to_rad(6.0), lerpf(5.2, 3.7, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])
	actor.show()


## La obra maestra se filma desde un solo lado, para que el dibujo quede derecho.
func _seguir(dt: float, corte := false) -> void:
	if _dibujo == Vector3.INF:
		super(dt, corte)
	else:
		_mirar(_dibujo + Vector3(0, 0.5, 0), GIRA + deg_to_rad(float(plan.giro)), deg_to_rad(float(plan.alt)), float(plan.dist))


var _dista := 9.0

## Como la cámara del juego: si un muro tapa la pelea, se acerca.
func _mirar(foco: Vector3, giro: float, altura: float, d: float) -> void:
	if _filmando and _dibujo == Vector3.INF and leon != null and is_instance_valid(leon):
		var hacia := Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
		var libre := d
		for c in [Vector3.ZERO, Vector3(0.7, 0, 0), Vector3(-0.7, 0, 0)]:
			var q := PhysicsRayQueryParameters3D.create(foco + Vector3.UP * 0.4, foco + hacia * (d + 0.8) + Basis(Vector3.UP, giro) * c)
			q.exclude = [(actor as CollisionObject3D).get_rid()]
			if (leon as Node) is CollisionObject3D:
				q.exclude += [(leon as Node as CollisionObject3D).get_rid()]
			var h := get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty():
				libre = minf(libre, maxf(2.4, foco.distance_to(h["position"]) - 0.7))
		_dista = libre if libre < _dista or _de_golpe else lerpf(_dista, libre, 0.04)
		_de_golpe = false
		d = minf(d, _dista)
	super(foco, giro, altura, d)


## Lo que quedó del ataque anterior (charcos, llamas) no pasa a la toma que sigue.
func _barre() -> void:
	if _de_antes.is_empty():
		return
	for o in arena.get_children():
		if not _de_antes.has(o) and o != leon and not str(o.name).begins_with("Trozo"):
			o.free()


func _escena(q: Array) -> void:
	_barre()
	_dibujo = Vector3.INF
	await _colocar_escena(q)
	if str(q[3]) == "ojo":
		_dibujo = centro
	var id: String = q[1]
	var a: Dictionary = tabla["ataques"][id]
	leon._estado = "paseo"                                 # quieta y mirando hasta que empieza
	leon._espera = 9.0
	kit._estado = "caza"
	var lleva := {"n": 0}
	await _rodar(0.35, func(_t: float) -> void:
		_de_pie()
		_poner_fichas())
	leon._estado = "caza"
	kit._hacer(id)
	await _rodar(float(a["dura"]) + 0.35 + float(q[10]), func(t: float) -> void:
		_de_pie()
		kit._respira = 9.0
		kit._huye = 0.0
		if kit._nombre == "":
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
		"firma":                                           # le pega, y sale del charco caminando frenado
			if t > float(a["golpes"][0]["t"]) + 0.55:
				_andar(v.normalized().rotated(Vector3.UP, 1.9))
		"salta":
			for g in a["golpes"]:
				if kit._t > float(g["t"]) - 0.16 and kit._t < float(g["t"]) and actor.is_on_floor():
					actor.saltar()
		"camina":
			if kit._nombre == "hoyo" and kit._fijo and kit._t < float(a["golpes"][0]["t"]) + 0.15:
				if not lleva.has("va"):
					lleva["va"] = v.normalized().rotated(Vector3.UP, -1.75)
				_andar(lleva["va"])
			elif kit._nombre == "mareada" and v.length() > 1.7:
				_andar(v.normalized())
			elif kit._nombre == "mareada" and t > float(lleva.get("ya", 0.0)):
				lleva["ya"] = t + 0.6
				actor._angulo = atan2(v.x, v.z)
				actor.atacar()
				_da_en = 0.2
		"revienta":
			var g: Node3D = null
			for o in arena.get_children():
				if o is Node3D and str(o.name).begins_with("GloboDeChicle") and not o.ko:
					g = o
			if g != null and actor.elegir_objetivo() == g:
				actor.atacar()
		"tres":
			if t > 0.45 + 0.55 * int(lleva["n"]) and int(lleva["n"]) < 3 and kit._nombre == "pogo":
				lleva["n"] = int(lleva["n"]) + 1
				actor.atacar()
				_da_en = 0.2
		"ojo":
			var ojo: Vector3 = kit._del_piso(a["golpes"][0]["seguros"][0])
			var d := ojo - actor.global_position
			d.y = 0.0
			if t > 2.4 and kit._nombre == "obra" and d.length() > 0.25:
				_andar(d.normalized())
	_dar()


## El golpe del gato, a la mitad de su zarpazo.
func _dar() -> void:
	if _da_en > 0.0:
		_da_en -= get_process_delta_time()
		if _da_en <= 0.0 and leon.global_position.distance_to(actor.global_position) < 3.2:
			leon.recibir_golpe(maxi(1, int(_dado * leon.vida_max)) if _dado > 0.0 else 60)


## Una pelea de verdad, desde atrás del gato: ella elige sus ataques y él se corre de lo que ve marcado; al final cae.
func _pelea_libre(s: float) -> void:
	_barre()
	_dibujo = Vector3.INF
	await _colocar_escena(["hiena_punk", "firma", 5.0, "", 20, 17, 8.6, 1.1, "Peleando de verdad", "Elige sola qué hacer"])
	leon.vida = leon.vida_max * 0.6
	kit._vida = leon.vida
	leon._estado = "caza"
	kit._respira = 0.2
	_dado = 0.02
	var lleva := {"pega": 0.8, "fin": false}
	await _rodar(s + 6.0, func(t: float) -> void:
		_de_pie()
		var v := leon.global_position - actor.global_position
		v.y = 0.0
		plan.dist = 7.0 + maxf(0.0, v.length() - 2.5) * 0.9 if not lleva["fin"] else 6.2
		if t > s and not lleva["fin"] and kit._nombre == "" and v.length() < 3.4:
			lleva["fin"] = true
			detalle.text = "Deja su botín y, con suerte, su carta"
			plan.leon = 0.95
			plan.giro = 38.0
			plan.alt = 12.0
			actor.atacar()
			leon.recibir_golpe(int(leon.vida_max * 3))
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
