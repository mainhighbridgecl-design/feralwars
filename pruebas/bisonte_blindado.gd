extends "res://pruebas/tecnicas.gd"
## El Bisonte Blindado peleando con sus técnicas (juego3d/combate/bisonte_blindado.gd). Abrir pruebas/bisonte_blindado.tscn y darle F6: las mismas teclas
## que tecnicas.gd.
## Sin mirar: graba_godot.py corre pruebas/bisonte_blindado.tscn PRUEBA=1 [MUNDO=1]
##   lo mismo que prueban los demás (pega, se esquiva, no deja sin mando más de 2 s, no toca a los que miran) y, aparte, lo que solo hace él: atropellar,
##   estrellarse, cubrir con el escudo, devolver el golpe, la grieta, el lazo y el Bramido.
##   SUYO=1 prueba solo eso · ALCANCES=1 mira si cada ataque llega desde cada distancia a la que lo elige
## Fotos: igual que en tecnicas.gd. Video: graba_godot.py video pruebas/bisonte_blindado.tscn bisonte.avi 1280x720 PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const APARTE := ["muro", "bramido", "estampida"]      # se prueban con lo suyo
var _todos := false


## El piso plano de siempre, con un muro que se puede poner donde haga falta.
class ConMuro extends "res://pruebas/leon_alba.gd".Arenal:
	var muro := 999
	func superficie(c: Vector2i) -> float:
		return 3.0 if c.y >= muro else 0.0


func _ready() -> void:
	quien = "bisonte_blindado"
	if OS.get_environment("MUNDO") == "":
		arena.free()
		arena = ConMuro.new()
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_bisonte_blindado.json"))[quien]
	ficha = tabla["ficha"].duplicate()
	ficha["id"] = quien
	ficha["malla"] = quien
	if leon != null and is_instance_valid(leon):
		leon.free()
	leon = _otro(ficha, centro)
	leon.poner_calidad(calidad)
	kit = leon._kit
	if OS.get_environment("PRUEBA") != "" and not _todos:
		for id in APARTE:
			tabla["ataques"].erase(id)


func _otro(f: Dictionary, donde: Vector3) -> Node3D:
	var o: Node3D = Monstruo.new()
	arena.add_child(o)
	o.mundo = arena
	o.jugador = actor
	o.capa = control
	o.preparar(f, donde)
	return o


func _donde() -> Vector3:
	if OS.get_environment("LUGAR") != "":
		var q := OS.get_environment("LUGAR").split(",")
		return Vector3(float(q[0]), 0, float(q[1]))
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/campamentos.json")).monstruos:
		if p.tipo == quien:
			return Vector3(p.x, 0, p.z)
	return super()


func _afuera(a: Dictionary) -> Vector3:
	if a.has("ruta") and a["clip"] != "Planchazo":         # de lo que corre se sale de lado
		return (actor.global_position - leon.global_position).normalized().cross(Vector3.UP)
	return super(a)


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


# ------------------------------------------------------------------ lo que solo hace él

func _pon(p: Vector3) -> void:
	actor.colocar(_piso(centro + p))


## Corre un ataque con el jugador parado en `p` (medido desde él). hacer(segundo) se llama en cada cuadro.
func _con(id: String, p: Vector3, hacer := Callable(), cola := 0.0) -> Dictionary:
	_acomodar(3.0)
	_pon(p)
	await _espera_cuadros(6)
	_pon(p)
	kit._que = 0
	kit._hacer(id)
	var v0: float = actor.vida
	var t := 0.0
	var ultima := v0
	var golpes := []
	var estados := {}
	var cerca := 99.0
	var lejos := 0.0
	var luego := ""
	while (kit._nombre in [id, "choque"] or t < 0.1) and t < 14.0 or cola > 0.0:
		if kit._nombre != id and t > 0.1:
			cola -= get_process_delta_time()
		if kit._nombre == "choque":
			luego = "choque"
		kit._respira = 99.0
		if hacer.is_valid():
			hacer.call(t)
		await ultimo.listo
		t += get_process_delta_time()
		var d := _entre()
		cerca = minf(cerca, d)
		lejos = maxf(lejos, Vector2(leon.global_position.x - centro.x, leon.global_position.z - centro.z).length())
		if actor.vida < ultima:
			golpes.append(snappedf(d, 0.01))              # a qué distancia estaba cuando le pegó
			ultima = actor.vida
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	return {"danio": (v0 - actor.vida) / float(ficha.ataque), "n": golpes.size(), "a": golpes, "estados": estados.keys(), "t": t, "cerca": cerca, "corrio": lejos, "luego": luego}


func _entre() -> float:
	return Vector2(leon.global_position.x - actor.global_position.x, leon.global_position.z - actor.global_position.z).length()


func _lo_suyo() -> void:
	print("lo que solo hace él:")
	var r: Dictionary
	# corre de verdad y pega con el cuerpo
	for q in [["embestida", 7.0], ["embestida", 3.5], ["trineo", 6.0], ["topadora", 2.4]]:
		r = await _con(q[0], Vector3(0, 0, q[1]))
		_ok(r.n >= 1 and r.a[0] < 1.75 and r.corrio > float(q[1]) * 0.7, "%s desde %.1f: corre %.1f bloques y pega a %s de su centro (quita %.2f)" % [q[0], q[1], r.corrio, r.a, r.danio])
	r = await _con("embestida", Vector3(0, 0, 6.0), func(_t: float) -> void:
		if kit._fijo and kit._t < 1.3:
			_pon(Vector3(1.9, 0, 6.0)))
	_ok(r.n == 0, "embestida: con el jugador 1,9 al costado de la línea pasa de largo (lo más cerca, %.1f)" % r.cerca)
	r = await _con("planchazo", Vector3(0, 0, 3.6))
	_ok(r.n == 1 and "derribado" in r.estados, "planchazo: salta 3,6 y le cae encima (quita %.2f)" % r.danio)
	# la carrera contra un muro
	if arena is ConMuro:
		arena.muro = int(centro.z) + 4
		_acomodar(3.0)
		var paso: bool = kit._listo("embestida")
		_pon(Vector3(0, 0, 3.0))
		r = await _con("embestida", Vector3(0, 0, 3.4), func(_t: float) -> void:
			if kit._nombre == "embestida" and kit._fijo and kit._t < 1.3:
				_pon(Vector3(3.0, 0, 1.0)))
		_ok(r.luego == "choque" and r.n == 0 and r.corrio < 4.0, "muro: se estrella a los %.1f bloques y no le pega a nadie (%s)" % [r.corrio, r.luego])
		_acomodar(3.0)
		await _espera_cuadros(6)
		kit._hacer("choque")
		await _espera_cuadros(20)
		var v: float = leon.vida
		leon.recibir_golpe(80)
		_ok(absf(v - leon.vida - 100.0) < 1.5, "muro: mareado recibe un cuarto más (%d de 80)" % int(v - leon.vida))
		kit._soltar()
		_pon(Vector3(0, 0, 6.0))
		kit._atras = 0.0
		_ok(not kit._hay_paso() and paso, "muro: con uno al medio no elige correr")
		arena.muro = 999
	# el escudo
	for q in [[2.0, "por delante", 0.4], [-2.0, "por la espalda", 1.0]]:
		_acomodar(3.0)
		await _espera_cuadros(6)
		_pon(Vector3(0, 0, 2.5))
		kit._hacer("muro")
		while kit._t < 1.6:
			await ultimo.listo
		_pon(Vector3(0, 0, q[0]))
		await _espera_cuadros(3)
		var v: float = leon.vida
		leon.recibir_golpe(100)
		_ok(absf(v - leon.vida - 100.0 * q[2]) < 1.5, "Muro: pegándole %s recibe %d de 100" % [q[1], int(v - leon.vida)])
	await _prueba_cubrir()
	for q in [[1.8, "de frente", true], [-1.8, "por la espalda", false]]:
		var dado := [false, 0.0]
		r = await _con("devuelve", Vector3(0, 0, 1.8), func(_t: float) -> void:
			if kit._nombre == "devuelve" and kit._t > 0.6 and not dado[0]:
				dado[0] = true
				_pon(Vector3(0, 0, q[0]))
				dado[1] = leon.vida
				leon.recibir_golpe(50)
				dado[1] -= leon.vida)
		_ok((r.n > 0) == q[2] and (dado[1] < 25.0) == q[2], "Devuelve el golpe: %s recibe %d de 50 y %s" % [q[1], int(dado[1]), "contesta (quita %.2f)" % r.danio if r.n > 0 else "no contesta"])
	# lo que queda en el piso, el lazo y Bolita
	r = await _con("rompesuelo", Vector3(3.5, 0, 3.0), func(_t: float) -> void:
		if kit._nombre == "rompesuelo" and not kit._fijo:
			_pon(Vector3(0, 0, 4.0))
		elif kit._t < 2.0:
			_pon(Vector3(3.5, 0, 3.0)))
	_ok(r.n == 0 and "frenado" not in r.estados, "Rompesuelo: fuera de la línea no pasa nada")
	_pon(Vector3(0, 0, 3.5))
	await _espera_cuadros(45)
	var e := Estados.si_hay(actor)
	_ok(e != null and e.tiene("frenado"), "Rompesuelo: pisar la grieta frena")
	await _espera_cuadros(60)                              # que se borre la grieta
	r = await _con("lazo", Vector3(0, 0, 7.8))
	_ok("enredado" in r.estados and "atraido" in r.estados and _entre() < 3.6, "Lazo: desde 7,8 lo deja a %.1f (%s)" % [_entre(), ", ".join(r.estados)])
	r = await _con("bola", Vector3(0, 0, 5.0))
	_ok(r.n == 2, "Bola Bolita: pega al ir y al volver (%d veces, quita %.2f)" % [r.n, r.danio])
	# el barrido solo si lo rodean
	_acomodar(1.6)
	await _espera_cuadros(4)
	kit._atras = 0.0
	var solo_: bool = kit._listo("barrido")
	var otro := Node3D.new()
	otro.set_script(preload("res://juego3d/combate/globo_chicle.gd"))
	arena.add_child(otro)
	otro.set_process(false)
	otro.add_to_group("aliado_combate")
	otro.global_position = leon.global_position + Vector3(1.5, 0, 0)
	_ok(not solo_ and kit._listo("barrido"), "Barrido: con uno no lo usa, con dos encima sí")
	otro.free()
	await _prueba_bramido()
	# tres carreras: corriéndose siempre de lado, ninguna lo toca
	r = await _con("estampida", Vector3(0, 0, 5.0))
	_ok(r.n == 3 and r.a.all(func(d: float) -> bool: return d < 1.8) and r.danio > 2.8, "Estampida: quieto recibe las tres (a %s, quita %.2f)" % [r.a, r.danio])
	var lado := [Vector3.ZERO, -1, Vector3.ZERO]
	r = await _con("estampida", Vector3(0, 0, 5.0), func(_t: float) -> void:
		if kit._nombre == "estampida" and kit._fijo and kit._tr < 3:
			if lado[1] != kit._tr:
				lado[1] = kit._tr
				lado[0] = kit._dir.cross(Vector3.UP)
				lado[2] = actor.global_position
			_andar(lado[0] if actor.global_position.distance_to(lado[2]) < 2.0 else Vector3.ZERO)      # dos bloques al lado, y ahí se queda
		else:
			actor.entrada = Vector2.ZERO)
	_ok(r.n == 0 and r.t > 9.0, "Estampida: saliendo dos bloques de la línea en cada pasada, ninguna le pega (lo más cerca, %.1f)" % r.cerca)
	_ok(leon._modelo.position.length() < 0.2, "y termina parado en su lugar")
	_acomodar(3.0)
	await _espera_cuadros(10)
	leon.recibir_golpe(int(leon.vida_max * 3))
	var t := 0.0
	var llego := 0.0
	while is_instance_valid(leon) and t < 9.0:
		llego = maxf(llego, kit._muerto * kit.r_muerte)
		await ultimo.listo
		t += get_process_delta_time()
	_ok(llego > 5.6 and t < 6.5, "cae entero antes de irse: va en el segundo %.1f de su caída cuando se borra, a los %.1f s" % [llego, t])
	leon = null
	_nuevo_leon()
	await _espera_cuadros(4)


## Los que están detrás del escudo reciben menos; los de adelante, no.
func _prueba_cubrir() -> void:
	var lista := JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos as Array
	var f: Dictionary = lista.filter(func(q: Dictionary) -> bool: return q.id == "halcon_piloto")[0]
	_acomodar(3.0)
	kit._atras = 0.0
	var solo_: bool = kit._listo("muro")
	var atras := _otro(f, centro + Vector3(0.6, 0, -2.2))
	var frente := _otro(f, centro + Vector3(-1.2, 0, 2.2))
	await _espera_cuadros(4)
	_ok(not solo_ and kit._listo("muro"), "Muro: solo no lo usa, con compañeros sí")
	kit._hacer("muro")
	while kit._t < 1.8:
		for o in [atras, frente]:
			o._kit._respira = 99.0
			o._estado = "paseo"
			o._espera = 9.0
		await ultimo.listo
	var quita := []
	for o in [atras, frente]:
		var v: float = o.vida
		o.recibir_golpe(50)                                # poco, para que el halcón no responda con lo suyo
		quita.append(int(v - o.vida))
	kit._soltar()
	await _espera_cuadros(50)
	var v2: float = atras.vida
	atras.recibir_golpe(50)
	_ok(quita[0] == 20 and quita[1] == 50 and int(v2 - atras.vida) == 50, "Muro: el de atrás recibe %d de 50, el de adelante %d, y cuando termina vuelve a %d" % [quita[0], quita[1], int(v2 - atras.vida)])
	atras.free()
	frente.free()


## Mientras dura el Bramido no se le puede apuntar a otro monstruo; después, sí. Y si él muere antes, también.
func _prueba_bramido() -> void:
	var lista := JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos as Array
	var f: Dictionary = lista.filter(func(q: Dictionary) -> bool: return q.id == "halcon_piloto")[0]
	var otro := _otro(f, centro + Vector3(2.0, 0, 3.0))
	var visto := {"antes": false, "durante": false, "con": 0.0, "despues": false}
	var r: Dictionary = await _con("bramido", Vector3(0, 0, 3.0), func(_t: float) -> void:
		otro._kit._respira = 99.0
		otro._estado = "paseo"
		otro._espera = 9.0
		var e := Estados.si_hay(actor)
		if e.tiene("provocado"):
			visto["con"] += get_process_delta_time()
			visto["durante"] = visto["durante"] or otro.is_in_group("objetivo_combate") and visto["con"] > 0.05
		elif visto["con"] == 0.0:
			visto["antes"] = visto["antes"] or otro.is_in_group("objetivo_combate")
		else:
			visto["despues"] = visto["despues"] or otro.is_in_group("objetivo_combate"), 2.2)
	_ok("provocado" in r.estados and "debilitado" in r.estados and visto["antes"] and not visto["durante"] and visto["despues"] and visto["con"] > 2.6 and visto["con"] < 3.3,
			"Bramido: por %.1f s el otro monstruo queda fuera de alcance, y después vuelve%s" % [visto["con"], "" if visto["despues"] and not visto["durante"] else " " + str(visto) + str(r.estados)])
	r = await _con("bramido", Vector3(0, 0, 3.0))
	var fuera: bool = not otro.is_in_group("objetivo_combate")
	leon.recibir_golpe(int(leon.vida_max * 3))
	await _espera_cuadros(5)
	_ok(fuera and otro.is_in_group("objetivo_combate"), "Bramido: si lo derrotas antes, el otro vuelve al tiro")
	otro.free()
	_nuevo_leon()
	await _espera_cuadros(4)


## Desde cada distancia a la que él elige un ataque, ¿le pega a uno que no se mueve? (ALCANCES=1; si falla de lejos, el ataque es puro teatro.)
func _alcances() -> void:
	_todos = true
	_nuevo_leon()
	await _espera_cuadros(4)
	for id in tabla["ataques"]:
		var a: Dictionary = tabla["ataques"][id]
		if a["golpes"].is_empty() or a.has("contra"):
			continue
		var linea := ""
		for k in 4:
			var d := lerpf(maxf(1.2, float(a["de"])), float(a["hasta"]) - 0.05, k / 3.0)
			var r: Dictionary = await _con(id, Vector3(0, 0, d))
			linea += "  %.1f: %s" % [d, "%d (%.2f)" % [r.n, r.danio] if r.n > 0 else "NADA"]
		print("  %-12s%s" % [id, linea])


# ------------------------------------------------------------------ película: el Bisonte Blindado en el campamento del Lince

## Como las TOMAS de tecnicas.gd. Lo que hace el jugador: "" quieto · "sale" (se corre apenas lo fija) · "pega" (le pega al escudo) · "espalda" (lo rodea y
## le pega por detrás) · "esquiva" (de lado en cada pasada, y al final le pega).
const ESCENAS := [
	["bisonte_blindado", "embestida", 5.6, "", 72, 13, 9.6, 1.4, "Embestida", "Si te alcanza, quedas aturdido", -0.9],
	["bisonte_blindado", "rompesuelo", 4.0, "pisa", 60, 21, 9.4, 1.0, "Rompesuelo", "La grieta queda y te frena", 0.4],
	["bisonte_blindado", "lazo", 5.6, "", 66, 11, 9.0, 1.4, "Lazo de lana", "Te enlaza y te trae", 0.0],
	["bisonte_blindado", "planchazo", 3.4, "sale", 64, 18, 9.8, 1.2, "Planchazo", "Sal del círculo antes de que caiga", -0.6],
	["bisonte_blindado", "bola", 5.0, "", 56, 13, 8.8, 1.2, "Bola Bolita", "Pega al ir y al volver", 0.0],
	["bisonte_blindado", "devuelve", 1.8, "pega", 82, 10, 6.8, 1.5, "Devuelve el golpe", "No le pegues mientras el escudo brilla", -0.3],
	["bisonte_blindado", "muro", 2.2, "espalda", 76, 16, 8.8, 1.4, "Muro", "Por delante casi no le entra: rodéalo", -2.2],
	["bisonte_blindado", "estampida", 5.4, "esquiva", 74, 22, 12.0, 1.2, "Estampida", "Tres pasadas, tres esquivas, y queda sin aire", -0.6],
]
var gira := 0.0                      # en su sitio de la película, hacia dónde mira él: al sol
var _filmando := false
var _de_golpe := true
var _de_antes := {}
var _dista := 9.0


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	gira = float(OS.get_environment("GIRA")) if OS.get_environment("GIRA") != "" else 0.0
	if OS.get_environment("EXPLORA") != "":
		await _explora()
		return
	_textos()
	_filmando = true
	suave = 1.0
	await _escena(["bisonte_blindado", "escudazo", 1.8, "", -58, 17, 7.6, 1.0, "", "", -9.0])      # deja todo cargado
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
		await _pelea_libre(10.0)


## EXPLORA=/carpeta: el fondo hacia cada lado, para elegir GIRA.
func _explora() -> void:
	RenderingServer.render_loop_enabled = false
	for k in 8:
		_acomodar(4.0)
		_mirar(centro + Vector3(0, 1.4, 0), k * PI / 4.0, 0.2, 9.0)
		await _espera_cuadros(3)
		await _sacar("%s/fondo_%d.jpg" % [OS.get_environment("EXPLORA"), k])
	cam.position = centro + Vector3(0, 34, 0.1)
	cam.look_at(centro)
	await _sacar("%s/arriba.jpg" % OS.get_environment("EXPLORA"))


func _acomodar(d: float) -> void:
	super(d)
	if _filmando:
		actor.colocar(_piso(centro + Vector3(0, 0, d).rotated(Vector3.UP, gira)))
		leon._angulo = gira
		leon._modelo.rotation.y = gira


func _colocar_escena(q: Array) -> void:
	_de_golpe = true
	await super(q)
	actor._angulo = gira + PI
	actor.modelo.rotation.y = gira + PI


## Su cara: te ve por primera vez, y la cámara se acerca despacio.
func _saluda() -> void:
	await _colocar_escena(["bisonte_blindado", "escudazo", 6.0, "", 0, 6, 5.0, 1.4, "Bisonte Blindado · Nv %d" % int(ficha.nivel), "Nuevo en el campamento del Lince Comando"])
	kit._una_vez("Te_vio", kit.GESTO, 0.0, 1.0)
	actor.hide()
	var t := 0.0
	while t < 3.4:
		await ultimo.listo
		t += get_process_delta_time()
		leon._estado = "paseo"
		leon._espera = 9.0
		_de_pie()
		var k := smoothstep(0.0, 1.0, t / 3.4)
		_mirar(leon.global_position + Vector3(0, 1.7, 0), gira + deg_to_rad(lerpf(62.0, 34.0, k)), deg_to_rad(5.0), lerpf(6.4, 4.6, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])
	actor.show()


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


## La cámara no da la vuelta cuando él pasa de largo: el campamento tiene árboles por todos lados.
func _seguir(dt: float, corte := false) -> void:
	eje = gira
	super(dt, corte)
	if is_instance_valid(leon) and leon._estado != "ko":
		leon.vida = maxf(leon.vida, leon.vida_max * 0.2)


## Lo que quedó del ataque anterior no pasa a la toma que sigue.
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
	leon._estado = "paseo"                                 # quieto y mirando hasta que empieza
	leon._espera = 9.0
	kit._estado = "caza"
	var lleva := {"n": 0, "tr": -1, "lado": Vector3.ZERO}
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
		"sale":
			if kit._fijo and kit._t > float(a["fijas"][0]["t"]) + 0.12 and kit._t < float(a["golpes"][0]["t"]) + 0.1:
				_andar(v.normalized().rotated(Vector3.UP, 1.75))
		"pisa":                                            # le pega, y sigue caminando por la grieta
			if t > float(a["golpes"][0]["t"]) + 0.7:
				_andar(-v.normalized())
		"pega":
			if kit._t > 0.55 and int(lleva["n"]) == 0:
				lleva["n"] = 1
				actor.atacar()
		"espalda":                                         # dos golpes al escudo, y después lo rodea
			if t > 1.2 + 0.7 * int(lleva["n"]) and int(lleva["n"]) < 2:
				lleva["n"] = int(lleva["n"]) + 1
				actor.atacar()
			elif int(lleva["n"]) >= 2 and t > 2.7:
				var atras: Vector3 = leon.global_position - kit._dir * 2.0
				var al: Vector3 = atras - actor.global_position
				al.y = 0.0
				if (actor.global_position - leon.global_position).dot(kit._dir) > -1.2:
					_andar((v.normalized().rotated(Vector3.UP, 1.45)))
				elif al.length() > 0.5:
					_andar(al.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					lleva["ya"] = t + 0.6
					actor._angulo = atan2(v.x, v.z)
					actor.atacar()
		"esquiva":
			if kit._nombre == "estampida" and kit._tr < 3 and kit._fijo:
				if int(lleva["tr"]) != kit._tr:
					lleva["tr"] = kit._tr
					lleva["lado"] = _al_camino(kit._dir)
					lleva["de"] = actor.global_position
				if (actor.global_position - lleva["de"]).dot(lleva["lado"]) < 2.0:      # lo justo para que pase de largo
					_andar(lleva["lado"])
			elif kit._nombre == "estampida" and kit._tr >= 3:
				if v.length() > 1.9:
					_andar(v.normalized())
				elif t > float(lleva.get("ya", 0.0)):
					lleva["ya"] = t + 0.6
					actor._angulo = atan2(v.x, v.z)
					actor.atacar()


## De los dos lados por donde se puede salir, el que no se aleja del medio (y no se mete entre él y la cámara).
func _al_camino(d: Vector3) -> Vector3:
	var lado := d.cross(Vector3.UP).normalized()
	return lado if (centro + Vector3(-1.2, 0, 0) - actor.global_position).dot(lado) >= 0.0 else -lado


## Una pelea de verdad, desde atrás del gato: él elige sus ataques y el gato se corre de lo que ve marcado; al final cae.
func _pelea_libre(s: float) -> void:
	_barre()
	await _colocar_escena(["bisonte_blindado", "escudazo", 5.0, "", 58, 17, 9.6, 1.2, "Peleando de verdad", "Elige solo qué hacer"])
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 5)
	leon.vida = leon.vida_max * 0.6
	kit._vida = leon.vida
	leon._estado = "caza"
	kit._previo = ""
	kit._respira = 0.2
	var lleva := {"pega": 0.8, "fin": false, "dir": Vector3.ZERO}
	await _rodar(s + 7.6, func(t: float) -> void:
		_de_pie()
		if not is_instance_valid(leon):
			return
		var v := leon.global_position - actor.global_position
		v.y = 0.0
		plan.dist = 7.6 + maxf(0.0, v.length() - 2.5) * 0.9 if not lleva["fin"] else 7.4
		if t > s and not lleva["fin"] and kit._nombre == "" and v.length() < 3.6:
			lleva["fin"] = true
			detalle.text = "Deja su botín al caer"
			plan.leon = 0.95
			plan.giro = 74.0
			plan.alt = 12.0
			actor.atacar()
			leon.recibir_golpe(int(leon.vida_max * 3))
		if leon._estado != "ko":
			if kit.ocupado() and kit._fijo and v.length() < 7.0:
				if lleva["dir"] == Vector3.ZERO:
					lleva["dir"] = _al_camino(v)
					lleva["de"] = actor.global_position
				if actor.global_position.distance_to(lleva["de"]) < 2.6:
					_andar(lleva["dir"])
			elif v.length() > 2.1:
				lleva["dir"] = Vector3.ZERO
				_andar(v.normalized())
			elif t > float(lleva["pega"]):
				lleva["dir"] = Vector3.ZERO
				lleva["pega"] = t + 0.75
				actor._angulo = atan2(v.x, v.z)
				actor.atacar()
		_poner_fichas())
	_limpiar()
