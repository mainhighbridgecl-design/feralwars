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
	for vez in 2:  # dos veces: la Sustitución del sapo aguanta un golpe fuerte, y es justo lo que tiene que hacer
		for o in quienes:
			if is_instance_valid(o) and o._estado != "ko":
				o.recibir_golpe(int(o.vida_max * 3))
		await _espera(1.6 if vez == 0 else 0.4)
	_ok(quienes.all(func(o) -> bool: return not is_instance_valid(o) or o._estado == "ko"), "caen los %d" % quienes.size())
	_limpiar()
	await _espera(2.5)
	var p: Vector3 = actor.modelo.position
	_ok(p.length() < 0.6 and absf(actor.global_position.y - _piso(actor.global_position).y) < 0.3, "el gato queda en su lugar, en el suelo (corrido %.2f, a %.2f del piso, %s)" % [
			p.length(), actor.global_position.y - _piso(actor.global_position).y, " ".join(PackedStringArray(Estados.de(actor).activos.keys())) if not Estados.de(actor).activos.is_empty() else "sin estados"])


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


# ------------------------------------------------------------------ película: los tres en su zona, con el repartidor del juego

const G := [350.0, 384.0, 225.0, 210.0, 292.0, 330.0, 300.0]      # hacia qué lado se filma cada cosa (los buscó EXPLORA=1)

var _pega_en := 0.0
var _da_en := -1.0


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	_textos()
	suave = 1.6
	leon.free()
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 5)
	if OS.get_environment("EXPLORA") != "":
		await _explora()
		return
	var cuales := OS.get_environment("SOLO").split("+", false)
	var pantano := _puntos_de("sapo").filter(func(p: Vector3) -> bool: return p.distance_to(Vector3(376, 0, 388)) < 9.0)
	for e in [["bosque", _bosque], ["halcon", _halcon], ["pantano", _pantano.bind(pantano[0])], ["cae", _cae]]:
		if cuales.is_empty() or e[0] in cuales:
			await e[1].call()


func _titulo(a: String, b: String) -> void:
	rotulo.text = a
	detalle.text = b


var _dista := 9.0

## Como la cámara del juego: si un árbol o el cerro tapan la pelea, se acerca.
func _mirar(foco: Vector3, giro: float, altura: float, d: float) -> void:
	var hacia := Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
	var libre := d
	for c in [Vector3.ZERO, Vector3(0.5, 0, 0), Vector3(-0.5, 0, 0), Vector3(0, 0.4, 0)]:
		var q := PhysicsRayQueryParameters3D.create(foco + Vector3.UP * 0.4, foco + hacia * (d + 0.5) + Basis(Vector3.UP, giro) * c)
		q.exclude = [(actor as CollisionObject3D).get_rid()] if (actor as Node) is CollisionObject3D else []
		for o in (rep._vivos.values() if is_instance_valid(rep) else []):
			if is_instance_valid(o) and (o as Node) is CollisionObject3D:
				q.exclude += [(o as CollisionObject3D).get_rid()]
		var h := get_world_3d().direct_space_state.intersect_ray(q)
		if not h.is_empty():
			libre = minf(libre, maxf(2.4, foco.distance_to(h["position"]) - 0.5))
	_dista = libre if libre < _dista else lerpf(_dista, libre, 0.05)
	super(foco, giro, altura, minf(_dista, d))


func _elige(o: Node3D) -> void:
	leon = o
	kit = o._kit
	quien = TIPOS[o.datos.id]
	tabla = kit.tabla


## Pone al gato a `d` bloques de su rival, mirándolo.
func _frente_a(o: Node3D, d: float, giro: float) -> void:
	_elige(o)
	actor.colocar(_piso(o.global_position + Vector3(sin(deg_to_rad(giro)), 0, cos(deg_to_rad(giro))) * d))
	_encara(1.0)


func _encara(k: float) -> void:
	var v := leon.global_position - actor.global_position
	actor._angulo = lerp_angle(actor._angulo, atan2(v.x, v.z), k)
	if k >= 1.0:
		actor.modelo.rotation.y = actor._angulo


## El gato pelea como un jugador: se acerca, pega, se corre de costado cuando le marcan el suelo.
func _juega(dt: float) -> void:
	if actor._ocio != null:
		actor._ocio.animar(0.0, false, actor)
	var v := leon.global_position - actor.global_position
	v.y = 0.0
	actor.entrada = Vector2.ZERO
	if leon._estado == "ko":
		return
	if kit.ocupado() and kit._fijo and v.length() < 6.0:
		_andar(v.normalized().rotated(Vector3.UP, 1.75))
	elif v.length() > 2.1:
		_andar(v.normalized())
	else:
		_encara(1.0 - exp(-9.0 * dt))
		_pega_en -= dt
		if _pega_en <= 0.0:
			_pega_en = 0.75
			_da_en = 0.2
			actor.atacar()
	if _da_en > 0.0:
		_da_en -= dt
		if _da_en <= 0.0 and v.length() < 3.0:
			leon.recibir_golpe(int(leon.vida_max * 0.035))


## Filma `s` segundos; `camara` la mueve (sin ella, la de siempre: de costado, siguiendo a los dos).
func _filma(s: float, juega: bool, camara := Callable()) -> void:
	var t := 0.0
	while t < s:
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if juega:
			_juega(dt)
		else:
			_de_pie()
		_poner_fichas()
		if camara.is_valid():
			camara.call(t, dt)
		else:
			_seguir(dt)
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])


var _tras := {}

## Por encima del hombro del gato, mirando a su rival: como lo ve el que juega.
func _al_hombro(_t: float, dt: float) -> void:
	var v := leon.global_position - actor.global_position
	v.y = 0.0
	var giro := atan2(-v.x, -v.z) if v.length() > 0.7 else float(_tras.get("giro", 0.0))
	var k := 1.0 - exp(-2.6 * dt)
	if _tras.is_empty():
		k = 1.0
	_tras["giro"] = lerp_angle(float(_tras.get("giro", giro)), giro, k)
	var foco := actor.global_position + Vector3(0, 1.45, 0) + v.limit_length(4.0) * 0.45
	_tras["foco"] = (_tras.get("foco", foco) as Vector3).lerp(foco, 1.0 - exp(-5.0 * dt) if k < 1.0 else 1.0)
	_mirar(_tras["foco"], float(_tras["giro"]) + 0.34, 0.30, 5.4)


## Que cada uno haga un gesto suyo mientras no pasa nada.
func _a_lo_suyo(quienes: Array, gestos: Array) -> void:
	for i in quienes.size():
		var o = quienes[i]
		o._estado = "paseo"
		o._destino = o.global_position
		o._espera = 9.0
		if o._kit.anim.has_animation(gestos[i]):
			o._kit._una_vez(gestos[i], o._kit.GESTO, 0.0, 1.0)


## Para que se entienda la toma, estos no se meten (en el juego sí: son agresivos).
func _tranquilos(quienes: Array) -> void:
	for o in quienes:
		o.datos = o.datos.duplicate()
		o.datos.agresivo = false


## Los que taparían la toma: se guardan un momento.
func _esconde(quienes: Array) -> void:
	for o in quienes:
		o.hide()
		o._nombre.hide()
		o._barra.hide()
		o.process_mode = Node.PROCESS_MODE_DISABLED


func _medio(quienes: Array) -> Vector3:
	var r := Vector3.ZERO
	for o in quienes:
		r += o.global_position / float(quienes.size())
	return r


## La presentación: todos tranquilos, cada uno en lo suyo, y la cámara dando la vuelta (g0 a g1 grados).
func _presenta(quienes: Array, gestos: Array, s: float, g0: float, g1: float, alt_: float, d0: float, d1: float) -> void:
	_a_lo_suyo(quienes, gestos)
	for o in quienes:                                      # más o menos de cara a la cámara
		o._angulo = deg_to_rad((g0 + g1) * 0.5) + randf_range(-0.5, 0.5)
		o._modelo.rotation.y = o._angulo
	var medio := _medio(quienes) + Vector3(0, 0.8, 0)
	await _filma(s, false, func(t: float, _dt: float) -> void:
		var k := smoothstep(0.0, 1.0, t / s)
		_mirar(medio, deg_to_rad(lerpf(g0, g1, k)), alt_, lerpf(d0, d1, k)))


func _pelea_de(o: Node3D, d: float, giro: float, hombro_s: float, lado: Array, lado_s: float) -> void:
	_frente_a(o, d, giro)
	_tras.clear()
	await _filma(hombro_s, true, _al_hombro)
	_toma(lado[0], lado[1], lado[2], 0.5, 1.4)
	_seguir(0.0, true)
	await _filma(lado_s, true)


func _bosque() -> void:
	await _repartir(_puntos_de("lince_salvaje")[1], 26.0)
	var l: Node3D = _los("lince_salvaje")[0]
	_elige(l)
	_titulo("El campamento del lince", "Un Lince Comando y dos Halcones Piloto, en cada isla")
	await _presenta([l] + _los("halcon_piloto"), ["Armonica", "Lentes_de_aviador", "Saludo"], 4.8, G[0], G[1], 0.34, 8.6, 6.6)
	_titulo("Lince Comando · Nv 12", "Minijefe: entra en el lugar del lince antiguo")
	_tranquilos(_los("halcon_piloto"))
	await _pelea_de(l, 5.0, G[2], 8.0, [74.0, 13.0, 7.4], 6.0)


func _halcon() -> void:
	await _repartir(_puntos_de("halcon_piloto")[2], 26.0)
	_titulo("Halcón Piloto · Nv 11", "Enemigo normal: cuida el campamento del lince")
	_esconde(_los("lince_salvaje"))
	await _pelea_de(_los("halcon_piloto")[0], 5.4, G[3], 7.0, [-70.0, 13.0, 8.0], 5.0)


func _pantano(donde: Vector3) -> void:
	await _repartir(donde, 26.0)
	var s := _los("sapo", 9.5)
	_elige(s[0])
	_titulo("Pantano Pulga", "Los Sapos Ninja, donde vivían los sapos antiguos")
	await _presenta(s, ["Espera_medita", "Espera_se_luce", "Espera_almuerzo", "Espera_medita", "Espera_se_luce", "Espera_almuerzo"], 4.4, G[4], G[5], 0.34, 8.6, 7.0)
	_titulo("Sapo Ninja · Nv 15", "Andan de a tres")
	await _pelea_de(s[0], 5.0, G[6], 8.0, [70.0, 15.0, 8.2], 5.0)


func _cae() -> void:
	await _repartir(_puntos_de("lince_salvaje")[1], 26.0)
	var l: Node3D = _los("lince_salvaje")[0]
	_esconde(_los("halcon_piloto"))
	_frente_a(l, 2.0, G[2])
	_titulo("Al caer", "Suelta lo mismo que el lince antiguo")
	l.vida = l.vida_max * 0.05
	kit._vida = l.vida
	_toma(80.0, 10.0, 6.0, 0.6, 1.2)
	_seguir(0.0, true)
	await _filma(4.4, true)


## Desde dónde se ve bien cada lugar: ocho lados de cada uno.
func _explora() -> void:
	for q in [["lince_gatos", _puntos_de("lince_salvaje")[0]], ["lince_perros", _puntos_de("lince_salvaje")[1]], ["sapos", Vector3(376, 0, 388)]]:
		await _repartir(q[1], 26.0)
		var todos_: Array = rep._vivos.values().filter(func(o) -> bool: return TIPOS.has(o.datos.id) and o.origen.distance_to(centro) < 9.5)
		for k in 8:
			_mirar(_medio(todos_) + Vector3(0, 0.8, 0), k * PI / 4.0, 0.36, 8.5)
			await ultimo.listo
			await _sacar("%s/%s_%03d.jpg" % [guion, q[0], k * 45])
