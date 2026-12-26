extends "res://pruebas/tecnicas.gd"
## Ocho, el Tigre Muay Thai, peleando con sus técnicas (juego3d/combate/tigre_muay_thai.gd). Abrir pruebas/tigre_muay_thai.tscn y darle F6: las mismas teclas que
## tecnicas.gd. Sin mirar: PRUEBA=1 [MUNDO=1], lo mismo que prueban los demás (pega, se esquiva, no deja sin mando más de 2 s, no toca a los que miran) y, aparte, lo
## que solo hace él: los abanicos, el salto de la Raya rasante, Se acuerda y el cansancio de ¡Las ocho!     LUGARES=1 busca dónde ponerlo en la selva (va en SUELTOS,
## en campamentos.py). Fotos: igual que en tecnicas.gd. Video: PELICULA=1 MUNDO=1 [SOLO=toma+toma]

const Son := preload("res://juego3d/audio/son.gd")
const APARTE := ["acuerda"]             # se prueba con lo suyo
var _todos := false


func _ready() -> void:
	quien = "tigre_muay_thai"
	super()


func _nuevo_leon() -> void:
	tabla = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/ataques_tigre_muay_thai.json"))[quien]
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


# ------------------------------------------------------------------ lo que solo hace él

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
	print("lo que solo hace él:")
	var r := {}
	# los abanicos: se le pone al costado o detrás cuando ya fijó hacia dónde pega
	for q in [["zarpazo", 120.0, false], ["zarpazo", 40.0, true], ["canillas", 130.0, false], ["canillas", 30.0, true]]:
		var listo := [false]
		r = await _con(q[0], Vector3(0, 0, 1.8), func(_t: float) -> void:
			if kit._fijo and not listo[0]:
				listo[0] = true
				_pon(Vector3(sin(deg_to_rad(q[1])), 0, cos(deg_to_rad(q[1]))) * 1.8))
		_ok((r.n > 0) == q[2], "%s: a %d grados de su frente %s" % [q[0], q[1], "le pega %d veces y deja %s" % [r.n, ", ".join(r.estados)] if r.n > 0 else "no le pega"])
	# la raya que corre por el piso se salta
	r = await _con("rasante", Vector3(0, 0, 4.0))
	_ok(r.n == 1 and "derribado" in r.estados, "Raya rasante: parado lo bota (quita %.2f)" % r.danio)
	r = await _con("rasante", Vector3(0, 0, 4.0), func(_t: float) -> void:
		var g: Dictionary = tabla["ataques"]["rasante"]["golpes"][0]
		if kit._t > float(g["t"]) - 0.16 and kit._t < float(g["t"]) and actor.is_on_floor():
			actor.saltar())
	_ok(r.n == 0, "Raya rasante: saltando a tiempo no le pega")
	# Se acuerda
	var golpes := [0]
	r = await _con("acuerda", Vector3(0, 0, 3.0), func(t: float) -> void:
		if t > 0.5 + 0.4 * golpes[0] and golpes[0] < 3 and kit._nombre == "acuerda":
			golpes[0] += 1
			leon.recibir_golpe(20))
	_ok(golpes[0] == 3 and kit._nombre == "cortado" and leon.mult_furia == 1.0, "Se acuerda: tres golpes se lo cortan (%s)" % kit._nombre)
	await _con("acuerda", Vector3(0, 0, 3.0))
	_ok(leon.mult_furia > 1.2 and kit._furor > 3.0, "Se acuerda: si alcanza a rugir anda %d %% más rápido por %.1f s más" % [roundi((leon.mult_furia - 1.0) * 100.0), kit._furor])
	var t2 := 0.0
	while kit._furor > 0.0 and t2 < 12.0:
		await ultimo.listo
		t2 += get_process_delta_time()
	_ok(leon.mult_furia == 1.0, "Se acuerda: después se le pasa")
	# ¡Las ocho!: queda reventado
	var fue := [0.0]
	r = await _con("ocho", Vector3(0, 0, 9.0), func(_t: float) -> void:
		if fue[0] == 0.0 and kit._nombre == "ocho" and kit._t > 3.6:
			var v: float = leon.vida
			leon.recibir_golpe(100)
			fue[0] = v - leon.vida)
	_ok(r.n == 0 and fue[0] > 100.0, "¡Las ocho!: a 9 bloques no alcanza, y cansado recibe más (%d de 100)" % int(fue[0]))


func _parejo(c: Vector3, r: int) -> int:
	var n := 0
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			var p := c + Vector3(x, 0, z)
			n += 1 if not arena.es_agua_o_lava(arena.celda_de(p)) and absf(_piso(p).y - c.y) < 0.6 else 0
	return int(100.0 * n / float((2 * r + 1) * (2 * r + 1)))


## Cuánto espacio sin árboles ni muros hay alrededor: 16 rayos de 11 bloques, a la altura del pecho y sobre la cabeza.
func _despejado(c: Vector3) -> int:
	var suma := 0.0
	for i in 16:
		var d := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
		for alto in [1.4, 4.0]:
			var q := PhysicsRayQueryParameters3D.create(c + Vector3.UP * alto, c + Vector3.UP * alto + d * 11.0)
			var h := get_world_3d().direct_space_state.intersect_ray(q)
			suma += 1.0 if h.is_empty() else c.distance_to(h["position"]) / 11.0
	return int(suma * 10.0)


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
		if z.id not in ["c_selva"]:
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
				if cerca > 13.0 and jefe > 40.0:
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
				buenas.append([k + _despejado(c), c, q[1], q[2]])
		buenas.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		print(z.id, ": ", lista.size(), " lejos de todos, ", buenas.size(), " parejos")
		var ya := []
		for q in buenas:
			if ya.size() < 12 and ya.all(func(v: Vector3) -> bool: return v.distance_to(q[1]) > 14.0):
				ya.append(q[1])
				print("  (\"tigre_muay_thai\", %.1f, %.1f) · parejo y despejado %d · alto %.1f · al común más cercano %.0f, al jefe %.0f" % [q[1].x, q[1].z, q[0], q[1].y, q[2], q[3]])


# ------------------------------------------------------------------ película: Ocho en la selva

## Como las TOMAS de tecnicas.gd. Lo que hace el jugador: "" quieto · "sale:segundo:lado" · "salta" · "camina" (cuando ella marca el piso) · "revienta" (el
## globo) · "tres" (los tres golpes que cortan el baile) · "ojo" (corre al ojo del dibujo) · "firma" (se queda y después sale del charco).
const ESCENAS := [
	["tigre_muay_thai", "punos", 2.0, "", -58, 9, 6.4, 1.6, "Uno, dos y codo", "Su golpe de siempre: tres seguidos", 0.2],
	["tigre_muay_thai", "rodilla", 5.6, "", -62, 11, 8.8, 1.5, "Rodilla voladora", "Salta sobre ti y te aturde", 0.3],
	["tigre_muay_thai", "gancho", 2.0, "", -46, 9, 8.4, 1.9, "Gancho remolino", "Sube girando y te manda por el aire", 0.4],
	["tigre_muay_thai", "alta", 6.0, "", -52, 12, 9.4, 1.4, "Raya alta", "Te deja marcado: todo te duele más", 0.2],
	["tigre_muay_thai", "rasante", 6.0, "salta", -58, 12, 9.4, 1.2, "Raya rasante", "Corre por el piso: sáltala", 0.2],
	["tigre_muay_thai", "zarpazo", 2.6, "", -40, 13, 8.8, 1.7, "Zarpazo gigante", "Barre todo su frente y te lanza lejos", 0.3],
	["tigre_muay_thai", "canillas", 2.1, "", -60, 9, 7.0, 1.5, "Tres canillas", "Abajo, al medio y arriba", 0.2],
	["tigre_muay_thai", "acuerda", 4.0, "", 46, 8, 7.4, 1.9, "Se acuerda", "Se ríe, ruge y queda encendido: córtaselo con tres golpes", 0.2],
	["tigre_muay_thai", "ocho", 3.0, "corre", 34, 16, 14.0, 2.7, "¡Las ocho!", "Corre lejos: después queda reventado", 0.2],
]
const GIRA := 3.35                    # en su sitio de la película, hacia dónde mira él: al sol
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
	await _escena(["tigre_muay_thai", "punos", 3.4, "", -58, 17, 7.6, 1.0, "", "", -9.0])      # deja todo cargado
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
	if cuales.is_empty() or "ko" in cuales:
		await _ko()


func _acomodar(d: float) -> void:
	super(d)
	if _filmando:
		actor.colocar(_piso(centro + Vector3(0, 0, d).rotated(Vector3.UP, GIRA)))
		leon._angulo = GIRA
		leon._modelo.rotation.y = GIRA


func _colocar_escena(q: Array) -> void:
	_de_golpe = true
	kit.voz["alerta"] = ["nada"]                           # acá se lo hace calmarse y enojarse en cada cuadro: gruñiría sin parar
	await super(q)
	actor._angulo = GIRA + PI
	actor.modelo.rotation.y = GIRA + PI


## Su cara: te ve por primera vez, y la cámara se acerca despacio.
func _saluda() -> void:
	await _colocar_escena(["tigre_muay_thai", "punos", 6.0, "", 0, 6, 5.0, 1.4, "Tigre Muay Thai · Nv 46", "Minijefe nuevo de la selva"])
	for n in [leon, kit]:                                  # si sigue pensando, ve al gato en cada cuadro y vuelve a empezar
		n.set_process(false)
		n.set_physics_process(false)
	kit.anim.play("Te_vio", 0.0, 1.0)
	Son.ef("tigre_muay_thai_te_vio", leon.global_position)
	actor.hide()
	var t := 0.0
	while t < 3.4:
		await ultimo.listo
		t += get_process_delta_time()
		leon._estado = "paseo"
		leon._espera = 9.0
		if not kit.anim.is_playing():
			kit.anim.play("Guardia", 0.15)
		kit.anim.advance(get_process_delta_time())
		_de_pie()
		var k := smoothstep(0.0, 1.0, t / 3.4)
		_mirar(leon.global_position + Vector3(0, 2.35, 0), GIRA + deg_to_rad(lerpf(44.0, 18.0, k)), deg_to_rad(4.0), lerpf(8.0, 5.0, k))
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])
	for n in [leon, kit]:
		n.set_process(true)
		n.set_physics_process(true)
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
		"salta":
			for g in a["golpes"]:
				if kit._t > float(g["t"]) - 0.16 and kit._t < float(g["t"]) and actor.is_on_floor():
					actor.saltar()
		"corre":                                           # sale del círculo y vuelve a pegarle cuando queda cansado
			if kit._nombre == "ocho" and kit._t < 2.6 and v.length() < 6.6 and t > 0.7:
				_andar(-v.normalized())
			elif kit._t > 3.0 and v.length() > 2.3:
				_andar(v.normalized())
			elif kit._t > 3.0 and t > float(lleva.get("ya", 0.0)):
				lleva["ya"] = t + 0.6
				actor._angulo = atan2(v.x, v.z)
				actor.atacar()
				_da_en = 0.2
	_dar()


## El golpe del gato, a la mitad de su zarpazo.
func _dar() -> void:
	if _da_en > 0.0:
		_da_en -= get_process_delta_time()
		if _da_en <= 0.0 and leon.global_position.distance_to(actor.global_position) < 3.6:
			leon.recibir_golpe(maxi(1, int(_dado * leon.vida_max)) if _dado > 0.0 else 60)


## Una pelea de verdad, desde atrás del gato: el tigre elige sus ataques y el gato se corre de lo que ve marcado.
func _pelea_libre(s: float) -> void:
	_barre()
	_dibujo = Vector3.INF
	await _colocar_escena(["tigre_muay_thai", "punos", 5.0, "", 20, 17, 10.2, 1.7, "Peleando de verdad", "Elige solo qué hacer"])
	leon.vida = leon.vida_max * 0.6
	kit._vida = leon.vida
	leon._estado = "caza"
	kit._respira = 0.2
	_dado = 0.02
	var lleva := {"pega": 0.8, "fin": false}
	await _rodar(s, func(t: float) -> void:
		_de_pie()
		if not is_instance_valid(leon):                    # ya se fue
			return
		var v := leon.global_position - actor.global_position
		v.y = 0.0
		plan.dist = 8.6 + maxf(0.0, v.length() - 2.5) * 0.9
		if leon._estado != "ko":
			if kit.ocupado() and kit._fijo and v.length() < 6.0:
				_andar(v.normalized().rotated(Vector3.UP, 1.75))
			elif v.length() > 2.4:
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


## El último golpe, y su despedida.
func _ko() -> void:
	_barre()
	_dibujo = Vector3.INF
	await _colocar_escena(["tigre_muay_thai", "punos", 2.7, "", -52, 7, 7.4, 1.5, "¡KO!", "Se pinta en la frente la raya que le faltaba: la tuya"])
	leon._estado = "paseo"
	leon._espera = 9.0
	kit._estado = "caza"
	leon.vida = 200.0
	kit._vida = 200.0
	var dado := [0]
	_limpiar()
	await _rodar(6.1, func(t: float) -> void:
		_de_pie()
		_poner_fichas()
		if t > 0.45 and dado[0] == 0:
			dado[0] = 1
			actor.atacar()
		if t > 0.65 and dado[0] == 1:
			dado[0] = 2
			leon.recibir_golpe(260)
		if t > 1.7:                                            # la despedida es de él solo
			actor.hide()
			plan.leon = 1.0
			plan.giro = -26.0
			plan.dist = 5.4
			plan.y = 1.35)
	actor.show()
