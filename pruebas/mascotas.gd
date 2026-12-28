extends Node
## Las mascotas adentro del juego de verdad: el mapa, el jugador, los monstruos, los botones y la mascota que lo acompaña.
## Abrir pruebas/mascotas.tscn y darle F6: parte en un campamento de ratones con todas las mascotas.
##   F1 a F5 cambia de mascota · F6 ninguna · X su ataque fuerte · H la guarda o la llama · F7 le llena la carga
##   F8 un jugador enemigo de mentira al lado · F9 deja al jugador con poca vida y poco maná · F10 lo desmaya o lo levanta
##
## Sin mirar (herramientas/graba_godot.py corre pruebas/mascotas.tscn PRUEBA=1 [SOLO=cromante]): lo sigue sin quedarse atrás ni hundirse, pelea
## contra lo que él pelea, usa todos sus ataques, pega lo que dice la tabla, deja sus estados, provoca, cubre, canta y vuelve.

const Principal := preload("res://juego3d/escenas/principal3d.tscn")
const Catalogo := preload("res://juego3d/mascotas/catalogo.gd")
const TODAS: Array[String] = ["bastionte", "lumisan", "zarpamiel", "cromante", "astarco"]
var LUGAR := Vector3(234, 0, 598)                            # LUGAR=281:365 lo cambia; RAZA=perro_rottweiler, la del jugador

var juego: Node = null
var j: CharacterBody3D = null
var ma: Node = null
var fallos := 0
var golpes := {}
var hechos := {}
var _marca := {}


func _ready() -> void:
	seed(5)
	if OS.get_environment("CELULAR") != "": load("res://juego/hud/hud.gd").forzar_botones_celular = true
	if OS.get_environment("LUGAR") != "":
		var l := OS.get_environment("LUGAR").split_floats(":")
		LUGAR = Vector3(l[0], 0, l[1])
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	var raza := OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_maine_coon"
	var nivel := int(OS.get_environment("NIVEL")) if OS.get_environment("NIVEL") != "" else 24
	Red.personaje = {"bando": raza.get_slice("_", 0) + "s", "raza": raza, "sexo": "macho", "ojos": 0, "boca": 0, "nivel": nivel, "x": LUGAR.x, "y": 0.0, "z": LUGAR.z,
			"progreso": {"nivel": nivel, "stats": {"fuerza": 42, "vitalidad": 27}, "puntos_stat": 0}}
	juego = Principal.instantiate()
	add_child(juego)
	get_tree().current_scene = self
	j = juego.jugador
	ma = juego.get_node("Mascotas")
	juego.poner_bots(false)
	for i in 20: await get_tree().process_frame
	await _corre()


func _corre() -> void:
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
		get_tree().quit()
	elif OS.get_environment("PANTALLAS") != "":
		await _pantallas(OS.get_environment("PANTALLAS"))
		get_tree().quit()
	elif OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"))
		get_tree().quit()


## Los estados duran lo que dura el juego, no la máquina: la prueba corre mucho más rápido que el juego, y grabar, mucho más lento.
class EstadosReloj extends Estados:
	static var reloj := 0.0
	func _ahora() -> float: return reloj


func _con_reloj(o: Node3D) -> void:
	var e := o.get_node_or_null("Estados")
	if e is EstadosReloj: return
	if e != null:
		o.remove_child(e)
		e.queue_free()
	var n := EstadosReloj.new()
	n.name = "Estados"
	n.objetivo = o
	o.add_child(n)


func _process(dt: float) -> void:
	if OS.get_environment("PRUEBA") == "": return
	EstadosReloj.reloj += dt
	for o in _vivos(): _con_reloj(o)
	if j != null: _con_reloj(j)


func ok(si: bool, que: String) -> void:
	if not si: fallos += 1
	print("  %s %s" % ["bien " if si else "FALLA", que])


func _segundos(s: float, cada := Callable()) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		if cada.is_valid(): cada.call(dt)


func _lleva(id: String) -> Node:
	Red.mascota_elegir(id)
	for i in 600:
		await get_tree().process_frame
		if is_instance_valid(ma.mia) and ma.mia.id == id: break
		OS.delay_msec(5)
	golpes = {}
	hechos = {}
	if is_instance_valid(ma.mia):
		ma.mia.dio.connect(func(a: String, _o: Node3D, n: int) -> void:
			var g: Array = golpes.get_or_add(a, [0, 0])
			g[0] += 1
			g[1] += n)
		ma.mia.empezo.connect(func(a: String, _o: Node3D) -> void: hechos[a] = int(hechos.get(a, 0)) + 1)
	return ma.mia


func _vivos() -> Array:
	return get_tree().get_nodes_in_group("monstruos").filter(func(o: Node) -> bool: return o.get("_estado") != "ko")


## El monstruo de cerca que tenga el piso más parejo alrededor.
func _cercano() -> Node3D:
	var mejor: Node3D = null
	var nota := INF
	for o in _vivos():
		if str(o.datos.rango) != "normal" or o.get("_kit") != null and str(o.datos.id) == "buho_hechicero": continue
		var c := Vector2i(floori(o.global_position.x), floori(o.global_position.z))
		var n: float = o.global_position.distance_to(j.global_position) * 0.15
		for x in range(-5, 6):
			for z in range(-5, 6): n += absf(juego.mundo.superficie(c + Vector2i(x, z)) - o.global_position.y)
		if n < nota:
			nota = n
			mejor = o
	return mejor


func _junto_a(o: Node3D, lejos := 1.4) -> void:
	var p := o.global_position + Vector3(0, 0, lejos + float(o.get("radio")))
	p.y = juego.mundo.superficie(Vector2i(floori(p.x), floori(p.z)))
	j.colocar(p)
	j.reset_physics_interpolation()


## La pestaña Mascotas (teniéndolas y sin tenerlas, en las dos pieles) y el botón. PANTALLAS=/carpeta [CELULAR=1] [SOLO=astarco]
func _pantallas(carpeta: String) -> void:
	RenderingServer.render_loop_enabled = false
	_de_dia()
	for i in 60: await get_tree().process_frame
	var hud = juego.hud
	var solo := OS.get_environment("SOLO")
	for id in TODAS:
		if solo != "" and not solo.split(",").has(id): continue
		var c = await _lleva(id)
		c.carga = 1.0 if id != "cromante" else 0.6
		await _segundos(1.0)
		_foto(carpeta, "boton_" + id)
	var oscuro := OS.get_environment("OSCURO") != ""
	load("res://juego/hud/tema_ui.gd").poner(oscuro)
	for tiene in [true, false]:
		if not tiene: Red.mascotas = {"tiene": [], "elegida": ""}
		hud.abrir_progreso(8)
		await _segundos(0.6)
		var p = hud.panel_progreso._mascotas
		for id in TODAS:
			if solo != "" and not solo.split(",").has(id): continue
			p.viendo = id
			p.refresca()
			p._mira(id)
			for i in 200:
				await get_tree().process_frame
				if p._m != null: break
				OS.delay_msec(5)
			await _segundos(1.3)
			_foto(carpeta, "pestana_%s_%s" % ["suya" if tiene else "no", id])
			if not tiene: break
		hud.panel_progreso.cerrar_panel()
		await _segundos(0.3)
	load("res://juego/hud/tema_ui.gd").poner(false)


func _de_dia() -> void:
	var ciclo = juego.get_node("CicloDiaNoche")
	ciclo._fase_fija = float(OS.get_environment("HORA")) if OS.get_environment("HORA") != "" else 0.2
	for i in 40: ciclo._actualizar()


## Cada mascota caminando con su dueño y peleando, desde la cámara del juego: de arriba y desde atrás.
func _foto(carpeta: String, nombre: String) -> void:
	RenderingServer.force_draw()                            # dos veces: lo que se dibuja aparte (el visor) recién se ve en la segunda
	RenderingServer.force_draw()
	get_viewport().get_texture().get_image().save_jpg(carpeta.path_join(nombre + ".jpg"), 0.9)


func _fotos(carpeta: String) -> void:
	RenderingServer.render_loop_enabled = false
	var solo := OS.get_environment("SOLO")
	var momentos := OS.get_environment("MOMENTOS").split_floats(",") if OS.get_environment("MOMENTOS") != "" else PackedFloat64Array([1.0, 2.0, 3.0, 4.5, 6.0])
	_de_dia()
	for i in 120: await get_tree().process_frame
	for id in TODAS:
		if solo != "" and not solo.split(",").has(id): continue
		for vista in [1]:
			var p := LUGAR
			p.y = juego.mundo.superficie(Vector2i(p.x, p.z))
			j.colocar(p)
			var c = await _lleva(id)
			j.entrada = Vector2(-0.4, 0.9)
			await _segundos(1.6)
			_foto(carpeta, "%s_%d_camina" % [id, vista])
			j.entrada = Vector2.ZERO
			await _segundos(1.2)
			_foto(carpeta, "%s_%d_quieta" % [id, vista])
			var o := _cercano()
			o.vida_max = 9000000.0
			o.vida = 9000000.0
			_junto_a(o, 3.4)
			c.aparece()
			c.carga = 1.0
			var t := 0.0
			for q in momentos:
				await _segundos(q - t, func(_dt: float) -> void: _pelea(o))
				t = q
				_foto(carpeta, "%s_%d_pelea_%.1f" % [id, vista, q])
			c.pide_fuerte()
			for k in 5:
				await _segundos(0.55, func(_dt: float) -> void: _pelea(o))
				_foto(carpeta, "%s_%d_fuerte_%d" % [id, vista, k])


## Camina hasta ese monstruo y le pega, como un jugador.
func _pelea(o: Node3D) -> void:
	if j.vida > 0.0: j.vida = j.vida_max()
	j.entrada = Vector2.ZERO
	if not is_instance_valid(o): return
	var v := (o.global_position - j.global_position) * Vector3(1, 0, 1)
	if v.length() > 1.3 + o.radio and j.camara != null:
		var r: Vector3 = (j.camara.global_basis.x * Vector3(1, 0, 1)).normalized()
		var b: Vector3 = (j.camara.global_basis.z * Vector3(1, 0, 1)).normalized()
		j.entrada = Vector2(v.normalized().dot(r), v.normalized().dot(b))
	j.atacar()


func _comprobar() -> void:
	var solo := OS.get_environment("SOLO")
	for i in 90: await get_tree().process_frame
	print("monstruos cerca: %d · fuerza del dueño %s" % [_vivos().size(), str(Red.progreso.valores().ataque_max)])
	for id in TODAS:
		if solo != "" and not solo.split(",").has(id): continue
		print("== ", id)
		await _una(id)
	if solo == "" or solo.contains("otros"): await _otros()
	if solo.contains("bichos"): await _bichos()
	if solo.contains("vueltas"): await _vueltas()
	print("%d fallos" % fallos)


func _una(id: String) -> void:
	var d := Catalogo.datos(id)
	j.vida = j.vida_max()
	for o in _vivos(): o.vida = maxf(o.vida, 1.0)
	var c = await _lleva(id)
	ok(is_instance_valid(c), "aparece")
	if not is_instance_valid(c): return
	# lo sigue: corre 6 segundos dando una vuelta
	var peor := 0.0
	var hundida := 0.0
	var camino := [0.0]
	var antes: Vector3 = c.m.global_position
	var saltos := [0]
	await _segundos(1.0)
	antes = c.m.global_position
	var t := [0.0]
	var medidas := [0.0, 0.0]
	var previo := [antes]
	await _segundos(7.0, func(dt: float) -> void:
		t[0] += dt
		j.vida = j.vida_max()
		j.entrada = Vector2(0, -1).rotated(t[0] * 0.5) if t[0] < 5.0 else Vector2.ZERO
		medidas[0] = maxf(medidas[0], (c.m.global_position - j.global_position).length())
		var de_mas := absf(c.m.global_position.y - c._suelo(c.m.global_position.x, c.m.global_position.z))
		if OS.get_environment("VER") != "" and (de_mas > 1.3 or (c.m.global_position - previo[0]).length() > 1.0):
			print("     t %.2f %s y %.2f piso %.2f otro_piso %s aire %s · dueño %s · presa %s" % [t[0], c._clip(), c.m.global_position.y, c._suelo(c.m.global_position.x, c.m.global_position.z), c._otro_piso, c._en_aire, str(j.global_position.snapped(Vector3.ONE * 0.1)), str(c.presa)])
		if not c.atacando(): medidas[1] = maxf(medidas[1], de_mas)
		var paso: float = (c.m.global_position - previo[0]).length()
		if paso > 1.5:
			saltos[0] += 1
			print("     salto de %.1f: dueño en %s, trabada %.1f" % [paso, str(j.global_position.snapped(Vector3.ONE * 0.1)), c._trabada])
		camino[0] += paso
		previo[0] = c.m.global_position)
	peor = medidas[0]
	hundida = medidas[1]
	j.entrada = Vector2.ZERO
	ok(camino[0] > 6.0 and peor < 5.5 and saltos[0] == 0, "lo sigue corriendo (anduvo %.1f, lo más lejos %.1f, saltos %d)" % [camino[0], peor, saltos[0]])
	ok(hundida < 1.1, "pisa el suelo (%.2f)" % hundida)
	ok((c.m.global_position - j.global_position).length() < 3.2, "se queda a su lado (%.1f)" % (c.m.global_position - j.global_position).length())
	# pelea contra lo que él pelea
	var o := _cercano()
	ok(o != null, "hay con quién pelear")
	if o == null: return
	o.vida_max = 9000000.0
	o.vida = 9000000.0
	_junto_a(o)
	var estados := {}
	var antes_vida: float = o.vida
	var dur := 60.0
	golpes = {}
	hechos = {}
	var suyo := [0]
	var cuenta := func(_o: Node, n: int) -> void: suyo[0] += n
	j.golpe_dado.connect(cuenta)
	var ratos := {}
	await _segundos(dur, func(dt: float) -> void:
		ratos[c._clip()] = snappedf(float(ratos.get(c._clip(), 0.0)) + dt, 0.01)
		_pelea(o)
		if is_instance_valid(o):
			var e = o.get_node_or_null("Estados")
			if e != null:
				for k in e.activos: estados[k] = true
			if o.vida < 1000000.0: o.vida = 9000000.0)
	j.golpe_dado.disconnect(cuenta)
	var suma := 0
	for a in golpes: suma += golpes[a][1]
	var fz: float = c.fuerza()
	print("     fuerza %.0f · la mascota %.1f por segundo (%.1f %% de esa fuerza) · el dueño, solo con el básico, %.1f · golpes %s" % [fz, suma / dur, suma / dur / fz * 100.0, suyo[0] / dur, str(golpes)])
	print("     empezó ", hechos, " · estados vistos ", estados.keys(), " · el monstruo ", o._estado if is_instance_valid(o) else "se fue", " · la mascota a ", snappedf((c.m.global_position - j.global_position).length(), 0.1))
	print("     segundos en cada cosa ", ratos)
	ok(suma > 0, "pega sola")
	ok(golpes.has(str(d.basico.id)), "usa su ataque básico")
	if id == "bastionte": await _tanque(c, o)
	if id == "lumisan": await _sanador(c)
	# el fuerte
	if not is_instance_valid(o) or o._estado == "vuelta":   # a fuerza de empujones se fue lejos de su campamento y se volvió
		o = _cercano()
		o.vida_max = 9000000.0
		o.vida = 9000000.0
		_junto_a(o)
	c.carga = 1.0
	c._quiere_fuerte = 0.0
	var dijo: String = c.pide_fuerte()
	golpes = {}
	hechos = {}
	await _segundos(6.0, func(_dt: float) -> void:
		if j.vida > 0.0: j.vida = j.vida_max()
		j.atacar())
	ok(dijo == "" and hechos.has(str(d.fuerte.id)), "el ataque fuerte sale cuando se lo piden (%s) %s" % [d.fuerte.nombre, str(golpes.get(str(d.fuerte.id), []))])
	ok(c.carga < 0.6, "y gasta la carga (%.2f)" % c.carga)
	if c.carga >= 0.6: print("     clip %s · puede %s · mareada %.1f · presa %s a %.1f · guardada %s · trabada %.1f · dueño ko %s · a %.1f de él" % [c._clip(), c.m.puede_atacar(), c._mareada, str(c.presa), c._borde(c.presa) if c.presa != null else -1.0, c.guardada, c._trabada, j.ko, (c.m.global_position - j.global_position).length()])
	# la guarda y la llama
	ma.guarda_o_llama()
	await _segundos(0.5)
	ok(not is_instance_valid(ma.mia), "se guarda")
	ma.guarda_o_llama()
	await _segundos(1.0)
	ok(is_instance_valid(ma.mia), "y vuelve")
	c = ma.mia
	# desmayo del dueño
	j.poner_ko(true)
	await _segundos(2.5)
	var clip_ko: StringName = c._clip()
	j.poner_ko(false)
	j.vida = j.vida_max()
	await _segundos(1.0)
	ok(clip_ko in [&"tristeza", &"sorpresa"], "se pone triste si se desmaya (%s) y después %s" % [clip_ko, c._clip()])
	# lejos: aparece a su lado
	var p := LUGAR + Vector3(-70, 0, -40)
	p.y = juego.mundo.superficie(Vector2i(p.x, p.z))
	j.colocar(p)
	await _segundos(0.6)
	ok((c.m.global_position - j.global_position).length() < 4.0, "si se teletransporta, va con él")
	p = LUGAR
	p.y = juego.mundo.superficie(Vector2i(p.x, p.z))
	j.colocar(p)
	await _segundos(1.5)


## Contra cada monstruo del juego: que ninguno se confunda cuando Bastionte lo provoca, y que las cinco puedan con todos (los errores salen en rojo).
func _bichos() -> void:
	print("== contra cada monstruo")
	for o in _vivos(): o.queue_free()
	ma.monstruos.set_process(false)
	var todos: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos
	var con := OS.get_environment("CUAL")
	var k := 0
	for d in todos:
		if con != "" and str(d.id) != con: continue
		var p := LUGAR
		p.y = juego.mundo.superficie(Vector2i(floori(p.x), floori(p.z)))
		j.colocar(p)
		var o = preload("res://juego3d/combate/monstruo3d.gd").new()
		o.mundo = juego.mundo
		o.jugador = j
		o.capa = ma.monstruos.capa
		ma.monstruos.add_child(o)
		var f: Dictionary = d.duplicate()
		o.preparar(f, Vector3(p.x + 3.5, juego.mundo.superficie(Vector2i(floori(p.x + 3.5), floori(p.z))), p.z))
		o.vida_max = 9000000.0
		o.vida = 9000000.0
		var linea := "%s (%s)" % [d.id, d.get("rango", "normal")]
		if str(d.get("rango", "normal")) == "normal" or not d.has("kit"):
			var c = await _lleva("bastionte")
			o._empezar_caza()
			c.contra(o)
			c._ultimo = o
			c._ultimo_hasta = 1e9
			await _segundos(1.0, func(_dt: float) -> void: _pelea(o))
			var cuantos := [0, 0.0]
			c._espera["provocacion"] = 99.0
			c._protege({"id": "provocacion", "radio": 9.0, "dura": 12.0, "aguante": 1000000})
			var antes: float = c._aguanta
			await _segundos(12.0, func(dt: float) -> void:
				_pelea(o)
				if is_instance_valid(o) and o.jugador == c._senuelo: cuantos[1] += dt)
			linea += " · provocado %.0f s, le quitó %.0f a Bastionte" % [cuantos[1], antes - c._aguanta]
			c._aguanta = 0.0
			await _segundos(1.0)
			if is_instance_valid(o) and o.jugador != j: linea += " · FALLA: no volvió con su dueño"
		var id := TODAS[k % 5] if OS.get_environment("CON") == "" else OS.get_environment("CON")
		k += 1
		await _lleva(id)
		await _segundos(9.0, func(_dt: float) -> void: _pelea(o))
		var suma := 0
		for q in golpes: suma += golpes[q][1]
		print("  ", linea, " · ", id, " ", suma)
		if suma == 0 and is_instance_valid(o): print("     estado %s a %.1f de su dueño · presa %s · clip %s · trabada %.1f · monstruo en %s y %.1f · objetivo %s" % [o._estado, o.global_position.distance_to(j.global_position), str(ma.mia.presa), ma.mia._clip(), ma.mia._trabada, str(o.global_position.snapped(Vector3.ONE * 0.1)), o.radio, str(o.is_in_group("objetivo_combate"))])
		if is_instance_valid(o): o.queue_free()
		await _segundos(0.2)


## Que con los empujones de la mascota los monstruos no se vuelvan a su campamento (y se curen) más seguido que peleando sin ella.
func _vueltas() -> void:
	print("== cuántas veces se vuelve el monstruo en medio de la pelea")
	for o in _vivos(): o.queue_free()
	ma.monstruos.set_process(false)
	var todos: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos.filter(func(d: Dictionary) -> bool: return str(d.get("rango", "normal")) == "normal" and int(d.nivel) < 30)
	var sitios := [Vector2(0, 0), Vector2(9, -6), Vector2(-10, 5), Vector2(4, 12)]
	for id in [""] + TODAS:
		if OS.get_environment("CON") != "" and id != OS.get_environment("CON"): continue
		if id == "": Red.mascota_elegir("")
		else: await _lleva(id)
		var veces := 0
		var peleas := 0
		var fuera := [0.0]
		for k in 12:
			var p := LUGAR + Vector3(sitios[k % 4].x, 0, sitios[k % 4].y)
			p.y = juego.mundo.superficie(Vector2i(floori(p.x), floori(p.z)))
			j.colocar(p)
			var o = preload("res://juego3d/combate/monstruo3d.gd").new()
			o.mundo = juego.mundo
			o.jugador = j
			o.capa = ma.monstruos.capa
			ma.monstruos.add_child(o)
			o.preparar(todos[k * todos.size() / 12].duplicate(), Vector3(p.x + 3.5, juego.mundo.superficie(Vector2i(floori(p.x + 3.5), floori(p.z))), p.z))
			o.vida_max = 9000000.0
			o.vida = 9000000.0
			if is_instance_valid(ma.mia): ma.mia.aparece()
			var antes := ["caza"]
			var n := [0]
			var rastro := [0.0, 0.0]
			await _segundos(14.0, func(dt: float) -> void:
				_pelea(o)
				if not is_instance_valid(o): return
				rastro[0] += dt
				if OS.get_environment("VER") == "2" and rastro[0] >= rastro[1]:
					rastro[1] += 0.5
					print("      %4.1f %s mob %s %s · dueño %s · mascota %s %s · persigue %s · estados %s" % [rastro[0], o.datos.id, str((o.global_position - o.origen).snapped(Vector3.ONE * 0.1)), o._estado, str((j.global_position - o.origen).snapped(Vector3.ONE * 0.1)),
							str((ma.mia.m.global_position - o.origen).snapped(Vector3.ONE * 0.1)) if is_instance_valid(ma.mia) else "", ma.mia._clip() if is_instance_valid(ma.mia) else "", "dueño" if o.jugador == j else "mascota", str(o.get_node("Estados").activos.keys()) if o.has_node("Estados") else ""])
				if o._estado == "vuelta" and n[0] > 0: fuera[0] += dt
				if o._estado == "vuelta" and antes[0] == "caza":
					if true:
						n[0] += 1
						if OS.get_environment("VER") != "": print("      %s %s: a %.1f de su casa · persigue a %s, a %.1f y %.1f más arriba · viene de %s" % [id, o.datos.id, (o.origen - o.global_position).length(),
								"su dueño" if o.jugador == j else "la mascota", ((o.jugador.global_position - o.global_position) * Vector3(1, 0, 1)).length(), o.jugador.global_position.y - o.global_position.y, antes[0]])
				antes[0] = o._estado)
			peleas += 1
			if n[0] > 0: veces += 1
			if is_instance_valid(o): o.queue_free()
			await _segundos(0.1)
		print("   %-10s se volvió en %d de %d peleas, %.0f s en total" % [id if id != "" else "(sin)", veces, peleas, fuera[0]])


## Lo que en línea hace sincronia.gd: los otros jugadores, por su id.
class Otros extends Node:
	var _remotos := {}


## Otro jugador, enemigo, con su mascota: se la ve seguirlo, pelear y usar sus ataques, sin que le haga nada a nadie; y la mía le pega a él.
func _otros() -> void:
	print("== la mascota de otro jugador, y la mía contra él")
	var con := Otros.new()
	con.name = "Sincronia"
	juego.add_child(con)
	var capa := Control.new()
	add_child(capa)
	var d := {"id": "rex", "nombre": "Rex", "bando": "perros", "raza": "perro_rottweiler", "sexo": "macho", "x": j.global_position.x + 4.0, "y": j.global_position.y, "z": j.global_position.z,
			"a": 0.0, "m": false, "vida": 2000, "vm": 2000, "ko": false, "eq": {}, "g": 0, "gd": 0.8, "gx": 0.0, "gz": 0.0, "mo": "", "ma": "", "pt": "cromante", "pe": ""}
	var r = preload("res://juego3d/red/jugador_remoto.gd").new()
	juego.add_child(r)
	r.iniciar(d, "gatos", capa)
	con._remotos["rex"] = r
	var avisa := func(s: float, cada := Callable()) -> void:
		var t := 0.0
		while t < s:
			if cada.is_valid(): cada.call()
			r.actualizar(d)
			Red.estado.emit([d])
			await _segundos(0.1)
			t += 0.1
	Red.mascota_elegir("")
	await avisa.call(3.0)
	var a = ma._ajenas.get("rex")
	ok(is_instance_valid(a) and a.id == "cromante" and (a.m.global_position - r.global_position).length() < 3.5, "la de Rex está a su lado")
	if not is_instance_valid(a): return
	var medio := Vector2(d.x, d.z)
	var vuelta := [0.0]
	await avisa.call(4.0, func() -> void:                   # da vueltas a unos metros
		vuelta[0] += 0.16
		d.x = medio.x - 2.0 + 2.0 * cos(vuelta[0])
		d.z = medio.y + 2.0 * sin(vuelta[0])
		d.y = juego.mundo.superficie(Vector2i(floori(d.x), floori(d.z)))
		d.m = true)
	d.m = false
	await avisa.call(1.0)
	ok((a.m.global_position - r.global_position).length() < 3.5, "lo sigue (a %.1f)" % (a.m.global_position - r.global_position).length())
	j.vida = j.vida_max()
	ma.monstruos.set_process(false)                         # que no se metan los ratones
	for o in _vivos(): o.queue_free()
	await avisa.call(0.3)
	var vida: float = j.vida
	d.pe = "j" + Red.usuario_id
	var hizo := {}
	await avisa.call(3.0, func() -> void: hizo[a._clip()] = true)
	ok(hizo.has(&"escupo_1") and hizo.has(&"escupo_2"), "pelea contra mí %s" % str(hizo.keys()))
	Red.mascota_vista.emit({"que": "ataca", "id": "rex", "a": "prisma", "o": "j" + Red.usuario_id})
	hizo.clear()
	await avisa.call(1.0, func() -> void: hizo[a._clip()] = true)
	ok(hizo.has(&"prisma"), "se ve su prisma")
	await avisa.call(3.0)
	var e: Estados = j.get_node_or_null("Estados")
	ok(j.vida >= vida and (e == null or not e.tiene("elevado")), "y a mí no me hace nada: eso lo dice el servidor (vida %d de %d)" % [j.vida, vida])
	# ahora la mía contra él
	var c = await _lleva("zarpamiel")
	await avisa.call(1.0)
	ok(c.presa == null, "la mía no lo ataca sola")
	j.recibir_golpe_pvp(40, r, true)
	await avisa.call(6.0, func() -> void: j.vida = j.vida_max())
	ok(c.presa == r and not golpes.is_empty(), "si me pega, sí: %s (su presa: %s)" % [str(golpes), str(c.presa)])
	var er: Estados = r.get_node_or_null("Estados")
	print("     estados que le dejó: ", er.activos.keys() if er != null else [])
	d.erase("pt")
	await avisa.call(0.6)
	ok(not ma._ajenas.has("rex"), "si la guarda, se va")
	r.invisible = true
	await avisa.call(1.0)
	ok(c.presa == null, "si se hace invisible, la mía lo pierde")
	r.queue_free()
	con._remotos.clear()
	ma.monstruos.set_process(true)


## Provoca a los que atacan a su dueño, aguanta por él, se cruza cuando le pegan fuerte y levanta la muralla.
func _tanque(c: Node, o: Node3D) -> void:
	var con: float = j.vida
	j.recibir_danio(100, null)
	var solo: float = con - j.vida
	j.vida = j.vida_max()
	con = j.vida
	j.mascota = null
	j.recibir_danio(100, null)
	var sin: float = con - j.vida
	j.mascota = c
	j.vida = j.vida_max()
	ok(absf(solo / sin - 0.85) < 0.06, "recibe su parte de los golpes (de %d le quedan %d)" % [sin, solo])
	# provocar
	_junto_a(o)
	c._espera["provocacion"] = 0.0
	c._entre = 0.0
	var vio := [false, 0.0, false]
	await _segundos(9.0, func(dt: float) -> void:
		_pelea(o)
		if is_instance_valid(o) and o.jugador == c._senuelo and c._senuelo != null:
			vio[0] = true
			vio[1] += dt)
	ok(vio[0] and vio[1] > 1.0, "provoca al monstruo (lo tuvo encima %.1f s)" % vio[1])
	c._aguanta = 0.0
	await _segundos(5.0, func(_dt: float) -> void:
		c._espera["provocacion"] = 5.0
		if j.vida > 0.0: j.vida = j.vida_max())
	ok(not is_instance_valid(o) or o.jugador == j, "y después vuelve con su dueño")
	# le pegan fuerte: se cruza
	c._espera["interceptar"] = 0.0
	hechos = {}
	var tuvo := [0.0]
	for k in 10:
		j.vida = j.vida_max()
		if tuvo[0] == 0.0: j.recibir_danio(int(j.vida_max() * 0.35), o)
		await _segundos(0.5, func(_dt: float) -> void:
			var q: Estados = j.get_node_or_null("Estados")
			if q != null: tuvo[0] = maxf(tuvo[0], q.escudo_resto))
	var e: Estados = j.get_node_or_null("Estados")
	ok(hechos.has("interceptar") and tuvo[0] > 0.0, "se cruza cuando le pegan fuerte y lo cubre (escudo %d) %s" % [tuvo[0], str(hechos)])
	if e != null: e.escudo_resto = 0.0
	# más de lo que aguanta: queda mareado y suelta a los que provocó
	c._protege({"id": "provocacion", "radio": 6.0, "dura": 4.0, "aguante": 5})
	c.aguanta_golpe(100000, o)
	await _segundos(0.4)
	ok(c._clip() == &"aturdido" and c._provocados.is_empty(), "si le pegan más de lo que aguanta, se marea (%s)" % c._clip())
	await _segundos(4.0)
	ok(c._mareada <= 0.0 and c._clip() != &"aturdido", "y se recupera (%s)" % c._clip())
	# le piden la muralla y justo entonces lo muelen a golpes: igual tiene que salir
	c.carga = 1.0
	hechos = {}
	c.pide_fuerte()
	var le_dio := [false]
	tuvo[0] = 0.0
	await _segundos(4.0, func(_dt: float) -> void:
		if j.vida > 0.0: j.vida = j.vida_max()
		j.atacar()
		if hechos.has("escudo") and not le_dio[0]:
			le_dio[0] = true
			c.aguanta_golpe(100000, o)
		if e != null: tuvo[0] = maxf(tuvo[0], e.escudo_resto))
	ok(le_dio[0] and tuvo[0] > j.vida_max() * 0.15, "aunque lo muelan mientras la levanta, la muralla sale (escudo %d)" % tuvo[0])
	if e != null: e.escudo_resto = 0.0
	await _segundos(3.0)


## Canta lo que hace falta: vida si le falta vida, maná si le falta maná.
func _sanador(c: Node) -> void:
	var lan = juego.lanzador
	j.entrada = Vector2.ZERO
	await _segundos(7.0, func(_dt: float) -> void: c._entre = 2.0)
	for k in c._espera: c._espera[k] = 0.0
	c._entre = 0.0
	hechos = {}
	j.vida = j.vida_max() * 0.5
	var t0 := [j.vida, 0.0]
	var reg: float = j.regenera_vida() if j.has_method("regenera_vida") else 0.0
	await _segundos(7.5, func(_dt: float) -> void:
		j._sin_danio = 0.0
		if j.vida > t0[0] + 0.5: t0[1] += j.vida - t0[0]
		j.vida = clampf(j.vida, j.vida_max() * 0.4, j.vida_max() * 0.7)
		t0[0] = j.vida)
	var curo: float = t0[1] / j.vida_max() * 100.0
	ok(hechos.has("canto_verde") and curo > 8.0 and curo < 14.0, "canta por la vida: curó %.1f %% (%s, regenera %.1f)" % [curo, str(hechos), reg])
	for k in c._espera: c._espera[k] = 0.0
	c._entre = 0.0
	hechos = {}
	j.vida = j.vida_max()
	lan.mana = lan.mana_max() * 0.3
	await _segundos(7.5)
	ok(hechos.has("canto_azul"), "canta por el maná: quedó en %.0f %% %s" % [lan.mana / lan.mana_max() * 100.0, str(hechos)])


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo: return
	var k: int = ev.keycode
	if k >= KEY_F1 and k <= KEY_F5: Red.mascota_elegir(TODAS[k - KEY_F1])
	elif k == KEY_F6: Red.mascota_elegir("")
	elif k == KEY_F7 and is_instance_valid(ma.mia): ma.mia.carga = 1.0
	elif k == KEY_F9:
		j.vida = j.vida_max() * 0.3
		juego.lanzador.mana = juego.lanzador.mana_max() * 0.2
	elif k == KEY_F10: j.poner_ko(not j.ko)
