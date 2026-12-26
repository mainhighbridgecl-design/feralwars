extends "res://pruebas/tecnicas.gd"
## La Hiena Carroñera peleando con sus técnicas (juego3d/combate/hiena_carronera.gd). Abrir pruebas/hiena_carronera.tscn y darle F6: las mismas teclas que
## tecnicas.gd. Sin mirar: graba_godot.py corre pruebas/hiena_carronera.tscn PRUEBA=1 [MUNDO=1] [SUYO=1: solo lo que hace ella]
##   lo mismo que prueban los demás (pega, se esquiva, no deja sin mando más de 2 s, no toca a los que miran) y, aparte, lo que solo hace ella: las ondas del
##   tambor que se saltan, el hueco entre las sombras, los golpes que solo van adelante, el ariete que falla, el estandarte que se rompe, el caldo, el
##   balde en la cabeza, sus soldados y los tres lugares seguros de La horda entera.
##   ALCANCES=1 dice si cada ataque llega desde todas las distancias a las que ella lo elige
## Fotos: igual que en tecnicas.gd. Video: graba_godot.py video pruebas/hiena_carronera.tscn carronera.avi 1280x720 PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const APARTE := ["tambor", "mil_voces", "estandarte", "horda"]      # se prueban con lo suyo
var _todos := false


func _ready() -> void:
	quien = "hiena_carronera"
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_hiena_carronera.json"))[quien]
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


## Corre un ataque con el jugador parado en `p` (medido desde ella). hacer(segundo) se llama en cada cuadro; `cola`, segundos que mira después.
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


## Lo mismo, pero apenas marca el piso el jugador aparece en `luego` (medido desde ella, mirando hacia donde pega).
func _con_salto(id: String, p: Vector3, luego: Vector3) -> Dictionary:
	var listo := [false]
	return await _con(id, p, func(_t: float) -> void:
		if kit._fijo and not listo[0]:
			listo[0] = true
			actor.colocar(_piso(leon.global_position + Basis(Vector3.UP, atan2(kit._dir.x, kit._dir.z)) * luego)))


func _lo_suyo() -> void:
	print("lo que solo hace ella:")
	var r: Dictionary
	for q in [["reves", 130.0, 1.5, false], ["reves", 60.0, 1.5, true], ["cuerno", 60.0, 2.5, false], ["cuerno", 12.0, 2.5, true], ["aliento", 70.0, 2.5, false], ["aliento", 20.0, 2.5, true]]:
		r = await _con_salto(q[0], Vector3(0, 0, q[2]), Vector3(sin(deg_to_rad(q[1])), 0, cos(deg_to_rad(q[1]))) * float(q[2]))
		_ok((r.n > 0) == q[3], "%s: a %d grados de su frente %s" % [q[0], q[1], "le pega y deja " + ", ".join(r.estados) if r.n > 0 else "no le pega"])
	# el que entra tarde al fuego también se quema, pero una sola vez
	var entra := [false]
	r = await _con("aliento", Vector3(0, 0, 3.0), func(_t: float) -> void:
		if kit._fijo and kit._t < 1.9:
			actor.colocar(_piso(leon.global_position + kit._dir.cross(Vector3.UP) * 3.0))
		elif kit._t > 2.1 and not entra[0]:
			entra[0] = true
			actor.colocar(_piso(leon.global_position + kit._dir * 3.0)))
	_ok(entra[0] and r.n >= 1 and "quemado" in r.estados and r.danio < 1.3, "Aliento: si entra cuando ya está ardiendo también se quema (quita %.2f)" % r.danio)
	await _prueba_tambor()
	# las sombras: por el hueco no le hacen nada
	r = await _con("mil_voces", Vector3(0, 0, 3.5))
	_ok(r.n == 1 and "aterrorizado" in r.estados, "Mil voces: parado lo atraviesa una y se asusta (%d, %s)" % [r.n, ", ".join(r.estados)])
	for x in [1.06, -1.06, 3.18]:
		r = await _con_salto("mil_voces", Vector3(0, 0, 3.5), Vector3(x, 0, 3.5))
		_ok(r.n == 0, "Mil voces: en el hueco a %.2f del centro no le hacen nada" % x)
	r = await _con_salto("mil_voces", Vector3(0, 0, 3.5), Vector3(2.12, 0, 3.5))
	_ok(r.n == 1, "Mil voces: en el carril de al lado, sí")
	# la cuchilla que va y ella que vuelve por la suya
	r = await _con("herrumbre", Vector3(0, 0, 4.5))
	_ok(r.n == 2, "Herrumbre: parado en la línea le pegan la cuchilla y ella (%d, quita %.2f)" % [r.n, r.danio])
	# el ariete
	r = await _con("ariete", Vector3(0, 0, 5.5))
	_ok(r.n == 1 and r.danio > 1.1 and kit._nombre != "mareada", "Ariete: si lo pilla no se marea (quita %.2f)" % r.danio)
	r = await _con_salto("ariete", Vector3(0, 0, 5.5), Vector3(1.7, 0, 5.5))
	_ok(r.n == 0 and kit._nombre == "mareada", "Ariete: si se corre, ella queda mareada (%s)" % kit._nombre)
	var v: float = leon.vida
	leon.recibir_golpe(100)
	_ok(absf(v - leon.vida - 125.0) < 1.0, "Ariete: mareada recibe un cuarto más (%d de 100)" % int(v - leon.vida))
	# el tajo
	r = await _con("tajo", Vector3(0, 0, 1.8))
	var corto: float = r.t
	r = await _con_salto("tajo", Vector3(0, 0, 1.8), Vector3(2.2, 0, 1.8))
	_ok(r.n == 0 and r.t > corto + 0.6, "Tajo: si falla, la cuchilla se le queda clavada (%.1f s contra %.1f)" % [r.t, corto])
	await _prueba_estandarte()
	# el bocado
	r = await _con("bocado", Vector3(0, 0, 1.5))
	var cubre: float = kit._reserva
	v = leon.vida
	leon.recibir_golpe(100)
	_ok(r.n == 1 and absf(cubre - leon.vida_max * 0.04) < 1.0 and v - leon.vida <= 63.0, "Bocado: lo que se comió la cubre (%d de vida) y un golpe de 100 le quita %d" % [int(cubre), int(v - leon.vida)])
	kit._reserva = 0.0
	# el caldo
	var caldo := [0]
	r = await _con("estofado", Vector3(0, 0, 3.5), func(_t: float) -> void:
		if kit._fijo and caldo[0] == 0:
			caldo[0] = 1
			_pon(Vector3(3.5, 0, -1.0))
		elif caldo[0] == 1 and kit._nombre == "":
			caldo[0] = 2
			actor.colocar(_piso(kit._lugar)), 2.0)
	_ok(caldo[0] == 2 and "veneno" in r.estados, "Estofado: pisar el charco después también envenena (%s, quita %.2f)" % [", ".join(r.estados), r.danio])
	# el balde
	_limpiar()
	await _espera_cuadros(130)                             # que se vaya el caldo
	var balde := [0]
	r = await _con("soldado", Vector3(0, 0, 5.0), func(_t: float) -> void:
		balde[0] = maxi(balde[0], _baldes()), 1.0)
	_ok(r.n == 1 and "cegado" in r.estados and balde[0] == 1, "Soldado volador: ciega y le deja el balde puesto (%d golpes, %s, %d)" % [r.n, ", ".join(r.estados), balde[0]])
	await _espera_cuadros(90)
	_ok(_baldes() == 0, "Soldado volador: a los 3 segundos se le cae")
	await _prueba_horda()
	await _prueba_tropa()


func _baldes() -> int:
	var n := 0
	for o in arena.get_children():
		if o is Node3D and o.get_child_count() == 1 and str(o.get_child(0).scene_file_path).ends_with("cubo.glb"):
			n += 1
	return n


## Salta con cada onda, y parado se come las tres.
func _prueba_tambor() -> void:
	var r: Dictionary = await _con("tambor", Vector3(0, 0, 3.0))
	_ok(r.n == 3 and "frenado" in r.estados, "Tambor: parado le pegan las tres ondas (%d, quita %.2f)" % [r.n, r.danio])
	for d in [1.8, 3.0, 4.6]:
		r = await _con("tambor", Vector3(0, 0, d), func(_t: float) -> void:
			for g in tabla["ataques"]["tambor"]["golpes"]:
				for q in g["pasa"]:
					if float(q[1]) >= d - float(g["centro"]) - 0.2:
						if kit._t > float(q[0]) - 0.20 and kit._t < float(q[0]) and actor.is_on_floor():
							actor.saltar()
						break)
		_ok(r.n == 0, "Tambor: a %.1f bloques, saltando a compás no le toca ninguna (%d)" % [d, r.n])


func _prueba_estandarte() -> void:
	var r: Dictionary = await _con("estandarte", Vector3(0, 0, 3.0))
	var e: Node3D = kit._estandarte
	_ok(kit._plantado() and e.is_in_group("objetivo_combate") and not kit._listo("estandarte"), "Estandarte: queda plantado y no pone otro")
	r = await _con("tajo", Vector3(0, 0, 1.8))
	_ok(r.danio > 0.9 * 1.25 * 0.88 and r.danio < 0.9 * 1.25 * 1.12, "Estandarte: con él en pie el tajo quita %.2f (sin él, 0,9)" % r.danio)
	for k in 3:
		_ok(is_instance_valid(e) and not e.ko, "Estandarte: aguanta %d golpes" % k)
		e.recibir_golpe(5)
		await _espera_cuadros(8)
	_ok(e.ko and not kit._plantado(), "Estandarte: al tercero se rompe")
	r = await _con("tajo", Vector3(0, 0, 1.8))
	_ok(r.danio < 0.9 * 1.12, "Estandarte: y ella vuelve a pegar como antes (%.2f)" % r.danio)
	# el gato lo rompe solo, pegándole
	r = await _con("estandarte", Vector3(0.6, 0, 3.0))
	e = kit._estandarte
	actor.colocar(_piso(e.global_position + Vector3(0, 0, 1.2)))
	var t := 0.0
	while is_instance_valid(e) and not e.ko and t < 7.0:
		kit._respira = 9.0
		actor._angulo = PI
		if actor.elegir_objetivo() == e:
			actor.atacar()
		await ultimo.listo
		t += get_process_delta_time()
	_ok(t < 6.0 and (not is_instance_valid(e) or e.ko), "Estandarte: el gato lo rompe a golpes en %.1f s" % t)
	r = await _con("estandarte", Vector3(0, 0, 3.0))
	e = kit._estandarte
	t = 0.0
	while is_instance_valid(e) and not e.ko and t < 12.0:
		kit._respira = 9.0
		await ultimo.listo
		t += get_process_delta_time()
	_ok(t > 5.0 and t < 9.0, "Estandarte: si nadie lo toca se cae solo (%.1f s después)" % t)


## El círculo entero pega, menos al lado de cada uno de sus soldados. Se llega caminando.
func _prueba_horda() -> void:
	var r: Dictionary = await _con("horda", Vector3(0, 0, 4.0))
	_ok(r.n == 1 and r.danio > 1.4, "La horda entera: parado en el medio quita %.2f" % r.danio)
	for k in 3:
		var tarda := [0.0]
		r = await _con("horda", Vector3(0, 0, 4.0), func(t: float) -> void:
			var p: Vector3 = kit._del_piso(tabla["ataques"]["horda"]["golpes"][0]["seguros"][k])
			var d := p - actor.global_position
			d.y = 0.0
			if t > 0.6 and kit._nombre == "horda" and kit._t < 6.0:
				_andar(d.normalized() if d.length() > 0.25 else Vector3.ZERO)
				if d.length() > 0.25:
					tarda[0] = t)
		_ok(r.n == 0, "La horda entera: caminando al soldado %d (llega a los %.1f s de 4,8) se salva" % [k + 1, tarda[0]])
	r = await _con("horda", Vector3(0, 0, 4.0), func(t: float) -> void:
		if t > 0.6 and kit._t < 6.0:
			_andar(Vector3(0.2, 0, -1).normalized() * -1.0))
	_ok(r.n == 0, "La horda entera: saliendo del círculo también")


func _prueba_tropa() -> void:
	_acomodar(3.0)
	kit._respira = 99.0
	_mirar(centro + Vector3(0, 1.4, 0), 0.5, 0.3, 9.0)
	await _espera_cuadros(30)
	var tr = kit._tropa
	_ok(tr != null and tr._s.size() == 3 and tr._s[0]["n"].visible, "sus tres soldados la acompañan")
	kit._hacer("ariete")
	await _espera_cuadros(12)
	_ok(not tr._s[0]["n"].visible, "y se guardan cuando salen dentro del ataque")
	kit._soltar()
	await _espera_cuadros(12)
	_ok(tr._s[0]["n"].visible, "y vuelven cuando termina")
	leon.recibir_golpe(int(leon.vida_max * 2))
	await _espera_cuadros(60)
	_ok(kit._clip == "Muerte", "cae")
	leon.free()
	await _espera_cuadros(4)
	_ok(not is_instance_valid(tr) or tr.is_queued_for_deletion(), "y al irse ella, ellos también")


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
			var r: Dictionary = await _con(id, Vector3(0, 0, d))
			linea += "  %.1f: %s" % [d, "%d (%.2f)" % [r.n, r.danio] if r.n > 0 else "NADA"]
		print("  %-12s%s" % [id, linea])


# ------------------------------------------------------------------ película: la Hiena Carroñera en su fortaleza

## Como las TOMAS de tecnicas.gd: ataque · a cuánto está el jugador · qué hace él · giro, altura y distancia de la cámara · hacia quién mira · título · texto ·
## segundos de más. Él: "" quieto · "compas" (salta con cada onda) · "camina" (cuando ella marca el piso) · "hueco" (al hueco entre las sombras) · "rompe" (el
## estandarte) · "abraza" (corre al lado de un soldado) · "tonto" (le pegan y queda dando vueltas).
const ESCENAS := [
	["hiena_carronera", "marcha", 2.2, "", 58, 10, 6.4, 1.2, "Marcha de tajos", "Uno por golpe de tambor: avanza con cada uno", 0.2],
	["hiena_carronera", "aliento", 3.2, "", -62, 11, 7.4, 1.2, "Aliento de dragón", "Tizón solo escupe adelante: ponte al costado", 0.3],
	["hiena_carronera", "soldado", 5.4, "tonto", 66, 12, 9.0, 1.2, "Soldado volador", "Te ciega y el balde te queda puesto", 1.6],
	["hiena_carronera", "tambor", 3.4, "compas", -58, 13, 8.2, 1.0, "Tambor de guerra", "Tres ondas por el piso: salta a compás", -0.6],
	["hiena_carronera", "aplaston", 5.0, "", 70, 11, 8.8, 1.3, "Cae la jefa", "Sal del círculo antes de que caiga", -0.8],
	["hiena_carronera", "estandarte", 3.4, "rompe", -46, 12, 7.0, 1.2, "Estandarte", "Pega más fuerte mientras siga en pie: rómpelo", 2.6],
	["hiena_carronera", "estofado", 4.2, "", 56, 15, 7.8, 1.0, "Estofado vencido", "Ese pedazo de piso queda envenenado", 0.8],
	["hiena_carronera", "ariete", 6.0, "camina", -64, 14, 10.2, 1.1, "Ariete de la horda", "Si no te pilla, queda mareada: pégale", 1.6],
	["hiena_carronera", "mil_voces", 4.4, "hueco", 26, 26, 10.4, 1.0, "Mil voces", "Métete en el hueco entre dos sombras", 0.0],
	["hiena_carronera", "horda", 4.2, "abraza", 38, 24, 12.6, 1.0, "La horda entera", "Abraza a un soldado: a ellos nunca les pega", -0.6],
]
var GIRA := float(OS.get_environment("GIRA")) if OS.get_environment("GIRA") != "" else 1.57      # en el sitio de la película, hacia dónde mira ella: con el castillo atrás
var _filmando := false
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
	await _escena(["hiena_carronera", "tajo", 2.0, "", -58, 17, 7.6, 1.0, "", "", -9.0])      # deja todo cargado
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
	await _colocar_escena(["hiena_carronera", "tajo", 6.0, "", 0, 6, 5.0, 1.4, "Hiena Carroñera · Nv 19", "La jefa de la horda: hay una en cada fortaleza"])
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
		_mirar(leon.global_position + Vector3(0, 1.45, 0), GIRA + deg_to_rad(lerpf(-62.0, -34.0, k)), deg_to_rad(6.0), lerpf(5.6, 4.0, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])
	actor.show()


var _dista := 9.0

## Como la cámara del juego: si un muro tapa la pelea, se acerca.
func _mirar(foco: Vector3, giro: float, altura: float, d: float) -> void:
	if _filmando and leon != null and is_instance_valid(leon):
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
	await _colocar_escena(q)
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
		"compas":
			var d: float = v.length() - float(a["golpes"][0].get("centro", 0.0)) - 0.2
			for g in a["golpes"]:
				for q in g["pasa"]:
					if float(q[1]) >= d:
						if kit._t > float(q[0]) - 0.20 and kit._t < float(q[0]) and actor.is_on_floor():
							actor.saltar()
						break
		"camina":
			if kit._nombre == "ariete" and kit._fijo and kit._t < float(a["golpes"][0]["t"]) + 0.25:
				if not lleva.has("va"):
					lleva["va"] = v.normalized().rotated(Vector3.UP, -1.6)
				_andar(lleva["va"])
			elif kit._nombre == "mareada" and v.length() > 1.8:
				_andar(v.normalized())
			elif kit._nombre == "mareada" and t > float(lleva.get("ya", 0.0)):
				lleva["ya"] = t + 0.6
				actor._angulo = atan2(v.x, v.z)
				actor.atacar()
				_da_en = 0.2
		"hueco":
			if kit._fijo and kit._nombre == "mil_voces":
				var va: Vector3 = leon.global_position + kit._dir * 4.4 + Vector3.UP.cross(kit._dir) * 1.06 - actor.global_position
				va.y = 0.0
				if va.length() > 0.15:
					_andar(va.normalized())
		"rompe":
			if kit._plantado() and kit._t > 2.4 or kit._plantado() and kit._nombre == "":
				var e: Node3D = kit._estandarte
				var va := e.global_position - actor.global_position
				va.y = 0.0
				if va.length() > 1.5:
					_andar(va.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					lleva["ya"] = t + 0.62
					actor._angulo = atan2(va.x, va.z)
					actor.atacar()
		"abraza":
			var p: Vector3 = kit._del_piso(a["golpes"][0]["seguros"][1]) - actor.global_position
			p.y = 0.0
			if t > 1.6 and kit._nombre == "horda" and kit._t < 6.0 and p.length() > 0.2:
				_andar(p.normalized())
		"tonto":
			if t > float(a["aviso"]) + 0.7:
				_andar(Vector3(sin(t * 2.6), 0, cos(t * 2.6)))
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
	await _colocar_escena(["hiena_carronera", "tajo", 5.0, "", 20, 17, 8.6, 1.1, "Peleando de verdad", "Elige sola qué hacer"])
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
