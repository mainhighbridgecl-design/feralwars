extends "res://pruebas/maine_coon.gd"
## El Paladín (la clase del Mastín tibetano, el Rottweiler y el Pastor alemán): que cada habilidad haga lo que dice su texto, con el jugador y el motor de verdad.
## juego3d/habilidades/paladin.gd lo hace, herramientas/paladin_datos.py pone los números. Lo que decide el servidor se prueba en pruebas/lua.py (paladin).
##   PRUEBA=1 [QUIEN=perro_rottweiler]: revisa y termina; con otra raza es el de vóxeles, con sus golpes de siempre.
##   PRUEBA=1 VER=/carpeta TOMAS="gran_cruz:0.8:-30:20:9,...": fotos (habilidad : segundo : giro : altura : distancia de la cámara), con cualquiera de las tres razas.
## Sin PRUEBA se juega como pruebas/maine_coon.tscn: WASD, J pega, 1 … 0, U, I, O, P, L las quince habilidades.

const Paladin := preload("res://juego3d/habilidades/paladin.gd")
const Ver := preload("res://juego3d/habilidades/recetas_paladin.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")


## Uno que recibe y anota: [segundo, cuánto].
class Blanco extends Node3D:
	var radio := 0.4
	var golpes := []
	var datos := {}
	var vida := 100000.0
	var reloj := 0.0

	func _init(p: Vector3) -> void:
		position = p
		add_to_group("objetivo_combate")

	func _process(dt: float) -> void:
		reloj += dt

	func recibir_golpe(d: int, _critico := false) -> void:
		golpes.append([reloj, d])
		vida -= d

	func vida_max() -> int:
		return 100000


class Amigo extends Node3D:
	var id := ""
	var vida := 1000.0
	var ko := false
	var radio := 0.4

	func _init(n: String, p: Vector3, v := 1000.0) -> void:
		id = n
		position = p
		vida = v
		add_to_group("aliado_combate")

	func vida_max() -> int:
		return 1000


var _hay := []


func _init() -> void:
	raza = OS.get_environment("QUIEN") if OS.get_environment("QUIEN") != "" else "perro_mastin_tibetano"
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Paladín"
	habs = ["portazo", "puerta_voladora", "echar_la_tranca", "aldabazo", "cinco_portazos", "mazazo_en_cruz", "luz_del_farol", "pisoton_de_luz", "gran_cruz", "cae_la_cumbre",
			"provocar", "cordada", "refugio", "sacrificio", "canto_de_la_montana"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Mirilla", "Se_estira"]


func _id(h: String) -> String:
	return "mastin_tibetano__" + h


func _lanzar(h: String, con := true) -> void:
	var mec: Dictionary = actor.progreso.habilidad(_id(h))["mecanica"]
	var ctx: Dictionary = lanza.ejecutar(actor, _id(h), mec, not con)
	if con:
		Paladin.al_lanzar(lanza, _id(h), mec, ctx)          # como lanzador.gd al soltarla


## Deja el campo vacío, con él al centro mirando al frente (+Z), sin nada puesto.
func _limpio() -> void:
	for n in _hay:
		if is_instance_valid(n):
			n.free()
	_hay.clear()
	lanza.mejoras.clear()
	lanza.cubierto = {}
	lanza.paladin.clear()
	var e := Estados.si_hay(actor)
	if e != null:
		e.quitar_malos()
	actor.control_externo = false
	actor.entrada = Vector2.ZERO
	actor.colocar(Vector3.ZERO)
	actor._angulo = 0.0
	actor.modelo.rotation.y = 0.0
	actor.vida = float(actor.vida_max())
	await _espera(0.15)


func _blanco(p: Vector3, datos := {}) -> Blanco:
	var b := Blanco.new(p)
	b.datos = datos
	arena.add_child(b)
	_hay.append(b)
	return b


func _amigo(n: String, p: Vector3, v := 1000.0) -> Amigo:
	var a := Amigo.new(n, p, v)
	arena.add_child(a)
	_hay.append(a)
	return a


func _pasivas(a: String, b := "") -> void:
	for x in [a, b]:
		if x != "":
			actor.progreso.rangos[_id(x)] = 1
	actor.progreso.pasivas = [_id(a) if a != "" else "", _id(b) if b != "" else ""]


func _suma(b: Blanco) -> int:
	return b.golpes.reduce(func(s: int, g: Array) -> int: return s + int(g[1]), 0)


func _comprobar() -> void:
	if muneco != null:
		muneco.queue_free()
	_mirar(Vector3(0, 0.95, 0), 0.5, 0.2, 7.0)
	if Clases.oficio_de(actor) != "mastin_tibetano":
		actor.progreso.prestar("tanque")
	actor.progreso.nivel = 60
	await _espera(0.4)
	if OS.get_environment("VER") != "":
		await _ver(OS.get_environment("VER"), OS.get_environment("TOMAS"))
		get_tree().quit()
		return
	var con := actor.vivo != null
	print("Paladín con %s (%s):" % [raza, "esqueleto" if con else "vóxeles"])
	_pasivas("")
	await _escudo()
	await _luz_()
	await _devocion()
	await _pasivas_()
	await _de_otro()
	print("paladin: ", "OK" if fallos == 0 else "%d FALLAS" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _ver(carpeta: String, tomas: String) -> void:
	letrero.hide()
	var i := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		await _limpio()
		for x in [_blanco(Vector3(0, 0, 2.6)), _blanco(Vector3(2.8, 0, 0.4)), _amigo("uno", Vector3(-2.2, 0, -1.0), 300), _amigo("dos", Vector3(1.6, 0, -1.8))]:
			var caja := MeshInstance3D.new()
			caja.mesh = BoxMesh.new()
			caja.position.y = 0.5
			caja.scale = Vector3(0.6, 1.0, 0.6)
			x.add_child(caja)
		_lanzar(q[0])
		await _espera(float(q[1]))
		_mirar(Vector3(0, 0.9, 0.4), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await _sacar("%s/%02d_%s_%s.jpg" % [carpeta, i, q[0], q[1]])
		i += 1
		await _espera(1.6)


func _escudo() -> void:
	print("la puerta va y vuelve:")
	await _limpio()
	var cerca := _blanco(Vector3(0, 0, 3))
	var lejos := _blanco(Vector3(0.3, 0, 7.6))
	var al_lado := _blanco(Vector3(3.2, 0, 3))
	var detras := _blanco(Vector3(0, 0, -2.5))
	_lanzar("puerta_voladora")
	if actor.vivo != null:
		await _espera(0.5)
		_ok(actor.vivo._esq.get_bone_pose_scale(actor.vivo._h["Puerta"]).x < 0.01, "mientras vuela, no la tiene en el brazo")
		await _espera(1.1)
		_ok(actor.vivo._esq.get_bone_pose_scale(actor.vivo._h["Puerta"]).x > 0.99, "y le vuelve")
	else:
		await _espera(1.6)
	_ok(cerca.golpes.size() == 2 and lejos.golpes.size() == 2, "a los dos del camino les pega de ida y de vuelta (%d y %d)" % [cerca.golpes.size(), lejos.golpes.size()])
	_ok(al_lado.golpes.is_empty() and detras.golpes.is_empty(), "al del costado y al de atrás, no")
	if cerca.golpes.size() == 2 and lejos.golpes.size() == 2:
		_ok(absf(cerca.golpes[0][0] - 0.47) < 0.08 and cerca.golpes[0][0] < lejos.golpes[0][0] and lejos.golpes[1][0] < cerca.golpes[1][0], "a cada uno cuando le llega: %.2f, %.2f, %.2f y %.2f s" % [cerca.golpes[0][0], lejos.golpes[0][0], lejos.golpes[1][0], cerca.golpes[1][0]])
		_ok(cerca.golpes[1][1] < cerca.golpes[0][1], "de vuelta pega menos (%d y %d)" % [cerca.golpes[0][1], cerca.golpes[1][1]])
	await _limpio()
	var b := _blanco(Vector3(0, 0, 1.4))
	_lanzar("cinco_portazos")
	await _espera(1.9)
	_ok(b.golpes.size() == 5 and absf(b.golpes[4][0] - b.golpes[0][0] - 1.04) < 0.08, "cinco portazos: %d golpes en %.2f s" % [b.golpes.size(), b.golpes[-1][0] - b.golpes[0][0] if b.golpes.size() > 1 else 0.0])
	_ok(Estados.de(b).tiene("derribado"), "el último lo bota")

	print("la tranca, el reflejo:")
	await _limpio()
	b = _blanco(Vector3(0, 0, 2))
	_lanzar("echar_la_tranca")
	await _espera(0.5)
	var pasan := 0
	for i in 400:
		if lanza.al_recibir(100, b, true, true, -1.0, true) > 0:
			pasan += 1
	_ok(absf(pasan / 400.0 - 0.70) < 0.08, "con la tranca, de 400 golpes no entran %d (tiene que ser cerca del 30%%)" % (400 - pasan))
	await _limpio()
	b = _blanco(Vector3(0, 0, 2))
	var c := _blanco(Vector3(0, 0, 7))
	_lanzar("aldabazo")
	await _espera(0.5)
	lanza.al_recibir(100, b, true, true, -1.0, true)
	lanza.al_recibir(100, c, true, true, -1.0, true)
	_ok(b.golpes.size() == 1 and b.golpes[0][1] == 40 and c.golpes.is_empty(), "el Aldabazo devuelve 40 de 100 al de cerca, y nada al de lejos")
	lanza.al_recibir(100000, b, true, true, -1.0, true)
	_ok(b.golpes[-1][1] <= int(lanza._poder() * 1.5) + 1, "y nunca más de una vez y media su poder (%d)" % b.golpes[-1][1])
	lanza.de_efecto = true
	var iban: int = b.golpes.size()
	lanza.al_recibir(100, b, true, true, -1.0, true)
	lanza.de_efecto = false
	_ok(b.golpes.size() == iban, "un reflejo no se vuelve a reflejar")


func _luz_() -> void:
	print("la gran cruz:")
	await _limpio()
	var brazos := [_blanco(Vector3(0, 0, 4.6)), _blanco(Vector3(0, 0, -4.6)), _blanco(Vector3(4.6, 0, 0)), _blanco(Vector3(-4.6, 0, 0))]
	var esquina := _blanco(Vector3(3.2, 0, 3.2))
	var tenia: float = actor.vida
	_lanzar("gran_cruz")
	await _espera(0.3)
	var quieto: bool = actor.control_externo
	await _espera(1.9)
	_ok(brazos.all(func(x: Blanco) -> bool: return x.golpes.size() == 4) and esquina.golpes.is_empty(), "les pega cuatro veces a los de los cuatro brazos (%s) y a la esquina no" % str(brazos.map(func(x: Blanco) -> int: return x.golpes.size())))
	_ok(quieto and not actor.control_externo, "se queda en su lugar y después se suelta")
	_ok(actor.vida < tenia * 0.95 and actor.vida > tenia * 0.85, "le cuesta vida: queda con %d %%" % int(100.0 * actor.vida / tenia))
	await _limpio()
	var solo := _blanco(Vector3(0, 0, 3))
	_lanzar("gran_cruz")
	await _espera(0.75)
	Estados.de(actor).aplicar("aturdido", 1.0)
	await _espera(1.6)
	_ok(solo.golpes.size() == 1 and not actor.control_externo, "si lo aturden a la mitad, se corta (%d golpe)" % solo.golpes.size())
	await _limpio()
	actor.vida = 3.0
	_lanzar("gran_cruz")
	await _espera(0.2)
	_ok(actor.vida >= 1.0 and not actor.ko, "pagar con vida nunca lo derrota (le queda %d)" % int(actor.vida))
	await _espera(2.2)

	print("cae la cumbre:")
	await _limpio()
	var corre := _blanco(Vector3(0, 0, 4))
	_lanzar("cae_la_cumbre")
	await _espera(1.0, func(_t: float) -> void: corre.position += Vector3(4.5, 0, 0) * get_process_delta_time())
	_ok(corre.golpes.is_empty(), "avisa casi un segundo")
	await _espera(0.35)
	_ok(corre.golpes.size() == 1 and absf(corre.golpes[0][0] - 1.10) < 0.08, "y le cae aunque corra (%.2f s, a %.1f bloques de donde estaba)" % [corre.golpes[0][0] if corre.golpes else 0.0, corre.position.x])
	await _espera(0.6)

	print("la luz del farol y el mazazo:")
	await _limpio()
	_amigo("sano", Vector3(1, 0, 1), 1000)
	var mal := _amigo("mal", Vector3(3, 0, -2), 220)
	_amigo("lejos", Vector3(0, 0, 14), 50)
	var mec: Dictionary = actor.progreso.habilidad(_id("luz_del_farol"))["mecanica"]
	_ok(lanza.aliado_para(mec, actor) == mal, "va al que está peor de los que tiene cerca")
	actor.vida = actor.vida_max() * 0.1
	_ok(lanza.aliado_para(mec, actor) == actor, "si el peor es él, se la queda")
	_lanzar("luz_del_farol")
	await _espera(0.6)
	_ok(actor.vida > actor.vida_max() * 0.2, "y se cura (%d %%)" % int(100.0 * actor.vida / actor.vida_max()))
	await _limpio()
	var m := _blanco(Vector3(0, 0, 1.5))
	_lanzar("mazazo_en_cruz")
	await _espera(0.7)
	_ok(m.golpes.size() == 2, "dos mazazos (%d)" % m.golpes.size())
	await _limpio()
	var alrededor := []
	for i in 6:
		alrededor.append(_blanco(Vector3(sin(i * TAU / 6), 0, cos(i * TAU / 6)) * 2.4))
	_lanzar("pisoton_de_luz")
	await _espera(0.7)
	_ok(alrededor.all(func(x: Blanco) -> bool: return x.golpes.size() == 1), "el pisotón les pega a todos los de alrededor")


func _devocion() -> void:
	print("cordada y refugio:")
	await _limpio()
	for i in 6:
		_amigo("a%d" % i, Vector3(1.0 + i, 0, 0.3))
	_amigo("caido", Vector3(0.5, 0, 0)).ko = true
	var h: Dictionary = actor.progreso.habilidad(_id("cordada"))["mecanica"]
	var atados: Array = Paladin.aliados(lanza, h, Vector3.ZERO, Vector3(0, 0, 1)).map(func(a: Amigo) -> String: return a.id)
	_ok(atados == ["a0", "a1", "a2", "a3"], "ata a los cuatro más cercanos que estén de pie: %s" % str(atados))
	_lanzar("cordada")
	await _espera(1.3)
	_ok(lanza.mejora_valor("defensa") >= 10.0 and Ver.hay(actor), "y él se afirma: +%d de defensa" % int(lanza.mejora_valor("defensa")))
	Ver.tiron(actor, _hay[0])
	await _espera(0.4)
	await _limpio()
	_amigo("detras", Vector3(0, 0, -3))
	_amigo("delante", Vector3(0, 0, 3))
	_amigo("costado", Vector3(3, 0, 0))
	h = actor.progreso.habilidad(_id("refugio"))["mecanica"]
	var cubre: Array = Paladin.aliados(lanza, h, Vector3.ZERO, Vector3(0, 0, 1)).map(func(a: Amigo) -> String: return a.id)
	cubre.sort()
	_ok(cubre == ["costado", "detras"], "el Refugio cubre a los que no tiene por delante: %s" % str(cubre))
	var cerca := _blanco(Vector3(0, 0, 2))
	var lejos := _blanco(Vector3(0, 0, 8))
	_lanzar("refugio")
	await _espera(0.6)
	var de_cerca: int = lanza.al_recibir(1000, cerca, true, true, -1.0, true)
	var de_lejos: int = lanza.al_recibir(1000, lejos, true, true, -1.0, true)
	_ok(absf(float(de_lejos) / de_cerca - 0.6) < 0.02, "lo que viene de lejos entra al 60 %% (%d y %d)" % [de_cerca, de_lejos])
	# el golpe que le toca a un aliado atado corre hasta el paladín: acá el atado soy yo
	await _limpio()
	_amigo("pala", Vector3(4, 0, 0))
	lanza.aplicar_apoyo(actor.progreso.habilidad(_id("cordada"))["mecanica"], 1.0, {"de": "pala"})
	_ok(lanza.repartir_cubierto(100) == 50, "atado a un paladín, le llega la mitad")
	_hay[0].position = Vector3(30, 0, 0)
	_ok(lanza.repartir_cubierto(100) == 100, "si se aleja demasiado, todo")

	print("sacrificio y canto:")
	await _limpio()
	var b := _blanco(Vector3(0, 0, 1.6))
	seed(3)
	var antes := 0
	for i in 12:
		antes += lanza.al_atacar(b, 200)
	_lanzar("sacrificio")
	await _espera(0.9)
	seed(3)
	var tenia: float = actor.vida
	var ahora := 0
	for i in 12:
		ahora += lanza.al_atacar(b, 200)
	_ok(absf((ahora - antes) / 12.0 - 0.04 * actor.vida_max()) < 0.012 * actor.vida_max(), "cada golpe suma %d (4 %% de su vida son %d)" % [(ahora - antes) / 12, int(0.04 * actor.vida_max())])
	_ok(absf((tenia - actor.vida) / 12.0 - 0.02 * actor.vida_max()) < 1.5, "y le cuesta %d por golpe" % int((tenia - actor.vida) / 12.0))
	await _espera(1.0)
	await _limpio()
	b = _blanco(Vector3(0, 0, 3))
	_lanzar("canto_de_la_montana")
	await _espera(6.3)
	_ok(b.golpes.size() == 4, "canta cuatro estrofas (%d)" % b.golpes.size())
	await _espera(0.6)
	await _limpio()
	b = _blanco(Vector3(0, 0, 3))
	_lanzar("canto_de_la_montana")
	await _espera(1.2)
	actor.entrada = Vector2(1, 0)
	await _espera(0.6)
	actor.entrada = Vector2.ZERO
	await _espera(2.0)
	_ok(b.golpes.size() == 1 and (actor.vivo == null or actor.vivo._clip != "Canto"), "si camina, se corta (%d estrofa)" % b.golpes.size())
	var salen := {}
	var mec: Dictionary = actor.progreso.habilidad(_id("canto_de_la_montana"))["mecanica"]
	for k in 48:
		for g in 4:
			var ctx := {"dir": Vector3(sin(k * TAU / 48.0), 0, cos(k * TAU / 48.0))}
			var cual: int = Paladin.dado(ctx, g, 0, 5)
			salen[cual] = int(salen.get(cual, 0)) + 1
	_ok(salen.size() == 5 and salen.values().all(func(n: int) -> bool: return n > 15), "las cinco bendiciones salen parejo: %s" % str(salen))
	for i in 5:
		lanza.mejoras.clear()
		actor.vida = actor.vida_max() * 0.5
		Estados.de(actor).aplicar("frenado", 3.0, 40.0)
		lanza.aplicar_apoyo(mec, 1.0, {"de": "otro", "v": i})
		var d: Dictionary = mec["canta"]["bendice"][i]
		var bien := true
		for q in d.get("mejora", {}):
			bien = bien and lanza.mejora_valor(q) == float(d["mejora"][q])
		if d.has("cura"):
			bien = bien and actor.vida > actor.vida_max() * 0.52
		if d.get("quita_estados", false):
			bien = bien and not Estados.de(actor).tiene("frenado")
		_ok(bien, "la bendición «%s» le llega al aliado" % d["nombre"])


func _pasivas_() -> void:
	print("pasivas:")
	await _limpio()
	var normal := _blanco(Vector3(0, 0, 1.5))
	var oscuro := _blanco(Vector3(0, 0, 1.5), {"elemento": "oscuridad"})
	var h: Dictionary = actor.progreso.habilidad(_id("portazo"))["mecanica"]
	var ctx := {"id": _id("portazo"), "mec": h, "quien": actor, "dir": Vector3(0, 0, 1)}
	_pasivas("")
	var sin := Paladin.mult(lanza, ctx, normal)
	_pasivas("puerta_maciza", "fe")
	var red := float(actor.progreso.valores()["reduccion_golpes"])
	_ok(sin == 1.0 and absf(Paladin.mult(lanza, ctx, normal) - (1.0 + red * lanza._pv("puerta_maciza") / 100.0)) < 0.001, "Puerta maciza: con %d %% de defensa, la puerta pega %.2f veces" % [int(red * 100), Paladin.mult(lanza, ctx, normal)])
	_ok(absf(Paladin.mult(lanza, ctx, oscuro) / Paladin.mult(lanza, ctx, normal) - 1.12) < 0.001, "Fe: a los de Oscuridad, 12 % más")
	var a: int = lanza.al_recibir(1000, normal, true, true, -1.0, true)
	var b: int = lanza.al_recibir(1000, oscuro, true, true, -1.0, true)
	_ok(absf(float(b) / a - 0.88) < 0.01, "y de ellos recibe 12 %% menos (%d y %d)" % [a, b])
	_pasivas("")


## Lo mismo, pero lo lanza otro jugador: acá solo se ve. No tiene que pegar, curar ni ponerme nada.
func _de_otro() -> void:
	print("en la pantalla de los demás:")
	await _limpio()
	var o := Remoto.new()
	arena.add_child(o)
	o.iniciar({"id": "otro", "nombre": "Otro", "raza": raza, "sexo": "macho", "bando": bando, "nivel": 60, "clase": "tanque", "x": 0.0, "y": 0.0, "z": 0.0, "a": 0.0, "vida": 100, "vm": 100, "eq": ropa("E"), "g": 0}, bando, control)
	_hay.append(o)
	await _espera(0.3)
	var b := _blanco(Vector3(0, 0, 2))
	var tenia: float = actor.vida
	for q in habs:
		lanza.ejecutar(o, _id(q), actor.progreso.habilidad(_id(q))["mecanica"], true, Vector3(0, 0, 1), Vector3(0, 0, 2))
		await _espera(1.5)
	await _espera(5.0)
	_ok(b.golpes.is_empty() and actor.vida == tenia and lanza.mejoras.is_empty(), "se ven las quince y no me cambian nada (%d golpes, mejoras %s)" % [b.golpes.size(), str(lanza.mejoras.keys())])
