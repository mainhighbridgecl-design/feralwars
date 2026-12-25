extends Node3D
## El León del Alba en un arenal plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/leon_alba.tscn y darle F6.
##   1 mordida · 2 coletazo · 3 salto · 4 embestida · 5 lanzas · 6 mirada · 7 caída del sol · 8 rugido · 9 zarpazo
##   0  lo derrota (vuelve a aparecer solo)      P  pelea solo (sí / no)      C  calidad (0 máxima … 3 celular viejo)
##   WASD  mueve al gato (para esquivar) · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (herramientas/graba_godot.py corre pruebas/leon_alba.tscn PRUEBA=1): comprueba que cada ataque pega, que se puede
## esquivar saliendo a tiempo, que devuelve al jugador a su lugar, que pelea solo sin trabarse y que muere bien.
## Fotos: graba_godot.py fotos pruebas/leon_alba.tscn 1280x720 FOTOS=/carpeta "TOMAS=mordida:0.9:-60:10:9,rugido:1.2:0:8:10"
##   (ataque o animación : segundo : giro : altura : distancia de la cámara [: distancia al jugador [: calidad]]).
## Video: graba_godot.py video pruebas/leon_alba.tscn pelea.avi 1280x720 PELICULA=1 MUNDO=1  (con GUION=/carpeta en vez de grabar guarda
##   un cuadro chico cada medio segundo, para revisar el encuadre: graba_godot.py fotos ... 640x360 PELICULA=1 MUNDO=1 GUION=/carpeta).
## Con MUNDO=1 todo pasa en el Desierto de los Arenales, en el campamento del león (tarda más en cargar). HORA = 0..1 (0.25 = mediodía).

const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const ATAQUES := ["mordida", "coletazo", "salto", "embestida", "lanzas", "mirada", "caida", "rugido"]
const LEJOS := {"mordida": 2.4, "coletazo": 2.6, "salto": 5.5, "embestida": 6.5, "lanzas": 6.0, "mirada": 5.5, "caida": 5.0, "rugido": 4.0}

class Arenal extends Node3D:
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(floori(p.x), floori(p.z))
	func superficie(_c: Vector2i) -> float:
		return 0.0
	func es_agua_o_lava(c: Vector2i) -> bool:
		return absf(c.x) > 38 or absf(c.y) > 38

## Los estados (aturdido, derribado...) miden el tiempo con el reloj de la máquina; acá, con el de la escena: así da lo mismo que
## la prueba corra más rápido o que la grabación vaya más lento que la realidad.
class EstadosReloj extends Estados:
	static var reloj := 0.0
	func _ahora() -> float:
		return reloj

## Avisa cuando ya se movieron todos en este cuadro: ahí se acomoda la cámara y se saca la foto.
class Ultimo extends Node:
	signal listo
	func _process(_delta: float) -> void:
		listo.emit()

class Camara extends Camera3D:
	var fuerza := 0.0
	var queda := 0.0
	var base := Transform3D.IDENTITY
	func sacudir(f: float, dur: float) -> void:
		fuerza = maxf(fuerza, f)
		queda = maxf(queda, dur)
	func _process(delta: float) -> void:
		queda = maxf(0.0, queda - delta)
		var k := fuerza * minf(1.0, queda * 4.0)
		if queda <= 0.0:
			fuerza = 0.0
		h_offset = sin(Time.get_ticks_msec() * 0.071) * k
		v_offset = cos(Time.get_ticks_msec() * 0.093) * k

var arena: Node3D = Arenal.new()
var centro := Vector3.ZERO                               # dónde está parado el león: el campamento, en el mundo de verdad
var cam := Camara.new()
var ultimo := Ultimo.new()
var capa := CanvasLayer.new()
var letrero := Label.new()
var control := Control.new()
var actor: CharacterBody3D = null
var leon: Node3D = null
var ficha := {}
var solo := false
var calidad := 0
var ang := -0.9
var alt := 0.28
var dist := 11.0
var arrastra := false
var fallos := 0


## Las pruebas de otras criaturas heredan de esta (pruebas/ardilla.gd) y cambian esto.
func _id() -> String:
	return "leon_alba"


func _tonos_suelo() -> Array:
	return [Color(0.86, 0.72, 0.47), Color(0.78, 0.62, 0.38)]


## En qué punto del mapa se prueba con MUNDO=1.
func _donde() -> Vector3:
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/campamentos.json")).monstruos:
		if p.tipo == _id():
			return Vector3(p.x, 0, p.z)
	return Vector3.ZERO


func _ready() -> void:
	seed(7)
	_luz()
	if OS.get_environment("MUNDO") != "":
		_mundo_real()
	else:
		_suelo()
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.fov = 50
	cam.make_current()
	add_child(capa)
	control.set_anchors_preset(Control.PRESET_FULL_RECT)
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(control)
	letrero.position = Vector2(24, 18)
	letrero.add_theme_font_size_override("font_size", 26)
	letrero.add_theme_constant_override("outline_size", 8)
	letrero.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	capa.add_child(letrero)
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == _id():
			ficha = f
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.vida = 100000000.0
	actor.mundo = arena
	actor.colocar(_piso(centro + Vector3(0, 0, 5)))
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = actor
	actor.add_child(e)
	_nuevo_leon()
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
		return
	if OS.get_environment("PELICULA") != "":
		await _pelicula()
		get_tree().quit()
		return
	if OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
		get_tree().quit()


var sol: DirectionalLight3D = null
var ambiente: WorldEnvironment = null

func _luz() -> void:
	# el sol y el ambiente de la escena principal del juego
	var estado := (load("res://juego3d/escenas/principal3d.tscn") as PackedScene).get_state()
	for i in estado.get_node_count():
		if estado.get_node_name(i) not in [&"Sol", &"Ambiente"]:
			continue
		var n: Node = DirectionalLight3D.new() if estado.get_node_name(i) == &"Sol" else WorldEnvironment.new()
		for j in estado.get_node_property_count(i):
			n.set(estado.get_node_property_name(i, j), estado.get_node_property_value(i, j))
		add_child(n)
		if n is DirectionalLight3D:
			sol = n
		else:
			ambiente = n


## El mapa del juego alrededor del campamento del león, con la luz de la hora elegida.
func _mundo_real() -> void:
	arena = load("res://juego3d/mundo/mundo_zonas.gd").new()
	add_child(arena)
	centro = _donde()
	arena.preparar(arena.celda_de(centro))
	while not arena._pendientes.is_empty():
		arena._armar_trozo(arena._pendientes.pop_front())
	arena.set_process(false)
	centro = _piso(centro)
	var ciclo: Node = load("res://juego3d/ambiente/ciclo_dia_noche.gd").new()
	ciclo.sol = sol
	ciclo.ambiente = ambiente
	add_child(ciclo)
	ciclo.set_process(false)
	ciclo._fase_fija = float(OS.get_environment("HORA")) if OS.get_environment("HORA") != "" else 0.19
	ciclo.region("", "", "")
	for i in 30:
		ciclo._actualizar()


func _piso(p: Vector3) -> Vector3:
	return Vector3(p.x, arena.superficie(arena.celda_de(p)), p.z)


func _suelo() -> void:
	add_child(arena)
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(90, 1, 90)
	forma.shape = caja
	cuerpo.add_child(forma)
	cuerpo.position.y = -0.5
	arena.add_child(cuerpo)
	var st := SurfaceTool.new()                             # baldosas de arena, con un poco de color distinto cada una
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var azar := RandomNumberGenerator.new()
	azar.seed = 3
	for x in range(-15, 15):
		for z in range(-15, 15):
			st.set_color((_tonos_suelo()[0] as Color).lerp(_tonos_suelo()[1], azar.randf()))
			st.set_normal(Vector3.UP)
			for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				st.add_vertex(Vector3((x + q[0]) * 3.0, 0, (z + q[1]) * 3.0))
	var piso := MeshInstance3D.new()
	piso.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 1.0
	piso.material_override = mat
	arena.add_child(piso)


func _nuevo_leon() -> void:
	if leon != null and is_instance_valid(leon):
		leon.free()
	leon = Monstruo.new()
	arena.add_child(leon)
	leon.mundo = arena
	leon.jugador = actor
	leon.capa = control
	leon.preparar(ficha, centro)
	leon.poner_calidad(calidad)
	leon.derrotado.connect(func(_m: Node) -> void:
		if not _automatico():
			get_tree().create_timer(6.0).timeout.connect(func() -> void: _nuevo_leon()))


## Deja al león quieto en el centro mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	leon.global_position = centro
	leon._destino = centro
	leon._estado = "caza"
	leon._enfriamiento = 99.0
	leon._angulo = 0.0
	leon._modelo.rotation.y = 0.0
	leon.vida = leon.vida_max * 0.5
	leon._kit._rugio = true
	leon._kit._pausa = 99.0
	actor.colocar(_piso(centro + Vector3(0, 0, d)))
	actor.entrada = Vector2.ZERO
	var e := Estados.si_hay(actor)
	if e != null:
		e.quitar_malos()


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(leon) and leon._estado != "ko":
		if solo:
			leon._kit._pausa = minf(leon._kit._pausa, 4.0)
		elif not leon._kit.ocupado():
			leon._enfriamiento = maxf(leon._enfriamiento, 1.0)
			leon._kit._pausa = 9.0
		_mirar((leon.global_position + actor.global_position) * 0.5 + Vector3(0, 1.4, 0), ang, alt, dist)
		letrero.text = "León del Alba · vida %d %% · calidad %d · %s\n1 mordida  2 coletazo  3 salto  4 embestida  5 lanzas  6 mirada  7 caída del sol  8 rugido  9 zarpazo  0 derrota\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * leon.vida / leon.vida_max), calidad, leon._kit._ataque if leon._kit.ocupado() else leon._estado, "sí" if solo else "no"]


func _automatico() -> bool:
	return OS.get_environment("PRUEBA") != "" or OS.get_environment("FOTOS") != "" or OS.get_environment("PELICULA") != ""


func _mirar(foco: Vector3, giro: float, altura: float, d: float) -> void:
	cam.position = foco + Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura)) * d
	cam.position.y = maxf(cam.position.y, _piso(cam.position).y + 0.3)
	cam.look_at(foco)


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < 8 and is_instance_valid(leon) and leon._estado != "ko":
			leon._kit._empezar(ATAQUES[k])
			return
		match ev.keycode:
			KEY_9:
				leon._estado = "caza"
				leon._atacar()
			KEY_0:
				leon.recibir_golpe(int(leon.vida_max))
			KEY_P:
				solo = not solo
				leon._kit._pausa = 0.5
			KEY_C:
				calidad = (calidad + 1) % 4
				leon.poner_calidad(calidad)
			KEY_SPACE:
				actor.saltar()
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			arrastra = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(4.0, dist * 0.92)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(26.0, dist * 1.08)
	elif ev is InputEventMouseMotion and arrastra:
		ang -= ev.relative.x * 0.008
		alt = clampf(alt + ev.relative.y * 0.006, 0.02, 1.4)


# ------------------------------------------------------------------ comprobación

func _ok(cond: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if cond else "FALLA", que])
	if not cond:
		fallos += 1


## Corre un ataque de punta a punta. esquiva: "" quieto · "lado" / "atras" = corre desde que ve la señal, como un jugador.
func _correr(cual: String, d: float, esquiva := "", reaccion := 0.35) -> Dictionary:
	_acomodar(d)
	for k in 8:
		await get_tree().process_frame
	var vida0: float = actor.vida
	var base: Transform3D = actor.modelo.transform
	leon._kit._ataque = ""
	var pudo: bool = leon._kit._empezar(cual)
	var t := 0.0
	var estados := {}
	var avisa := {"salto": 0.25, "embestida": 0.63, "lanzas": 0.76, "mirada": 0.62, "caida": 0.22, "coletazo": 0.0, "mordida": 0.0, "rugido": 0.0}
	var golpes := []
	var ultima: float = actor.vida
	while leon._kit.ocupado() and t < 8.0:
		if esquiva != "" and t > float(avisa[cual]) + reaccion:
			var dir := Vector3.RIGHT if esquiva == "lado" else Vector3.BACK
			_andar(dir)
		await get_tree().process_frame
		t += get_process_delta_time()
		if actor.vida < ultima:
			golpes.append([snappedf(t, 0.01), int(ultima - actor.vida)])
			ultima = actor.vida
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	for k in 45:
		await get_tree().process_frame
	return {"pudo": pudo, "dur": t, "danio": vida0 - actor.vida, "golpes": golpes, "estados": estados.keys(), "base": base}


## Su fuego quita la vida que dice el estado: cuánto quita el golpe y cuánto la quemadura que deja, cada cuánto, y que al terminar (o si se la
## curan) no quite más. `lista` = [[ataque, distancia, veces su ataque que quema, segundos]].
func _quemaduras(lista: Array) -> void:
	print("el fuego que deja:")
	var ataque := float(ficha.ataque)
	for q in lista:
		for cura in [false, true]:
			_acomodar(float(q[1]))
			for k in 12:
				await get_tree().process_frame
			leon._kit.set("_ataque", "")
			leon._kit._empezar(q[0])
			var e := Estados.de(actor)
			var ultima: float = actor.vida
			var golpe := 0.0
			var tics := []
			var prende := -1.0
			var apaga := -1.0
			var t := 0.0
			while t < 12.0 and (apaga < 0.0 or t < apaga + 2.0):
				await get_tree().process_frame
				t += get_process_delta_time()
				leon._enfriamiento = 99.0
				leon._kit._pausa = 99.0
				var baja: float = ultima - actor.vida
				ultima = actor.vida
				var arde: bool = e.activos.has("quemado")
				if arde and prende < 0.0:
					prende = t
					golpe += baja                              # el golpe que lo prendió
				elif baja > 0.0 and prende < 0.0:
					golpe += baja
				elif baja > 0.0:                               # un golpe que llega mientras arde (la mirada pega dos veces) no es de la quemadura
					var uno := float(q[2]) * ataque / (float(q[3]) / 0.5)
					if baja <= uno * 1.3 + 2.0:
						tics.append([t - prende, baja])
					else:
						golpe += baja
				if cura and arde and t > prende + 1.2:
					e.quitar_malos()
					arde = false
				if prende >= 0.0 and not arde and apaga < 0.0:
					apaga = t
			var suma := 0.0
			var tarde := 0
			for g in tics:
				suma += g[1]
				tarde += 1 if g[0] > apaga - prende + 0.02 else 0
			var espera_ := float(q[2]) * ataque
			if cura:
				_ok(prende > 0.0 and tics.size() in [2, 3] and tarde == 0, "%-10s si se la curan al rato: quitó %d de %d y no quita más" % [q[0], suma, espera_])
			else:
				_ok(prende > 0.0 and absf(suma - espera_) <= espera_ * 0.03 + 2.0 and absf(apaga - prende - float(q[3])) < 0.12 and tarde == 0,
						"%-10s el golpe quita %d y la quemadura %d más en %.1f s (%d veces, %d cada una; la tabla dice %d)" % [q[0], golpe, suma, apaga - prende, tics.size(),
						int(tics[0][1]) if not tics.is_empty() else 0, espera_])


func _andar(dir: Vector3) -> void:
	var der: Vector3 = actor.camara.global_basis.x
	der.y = 0.0
	var aba: Vector3 = actor.camara.global_basis.z
	aba.y = 0.0
	actor.entrada = Vector2(dir.dot(der.normalized()), dir.dot(aba.normalized()))


func _comprobar() -> void:
	var fuegos := [["coletazo", float(LEJOS["coletazo"]), 0.45, 3.0], ["mirada", float(LEJOS["mirada"]), 0.35, 3.0], ["caida", float(LEJOS["caida"]), 0.40, 3.0]]
	if OS.get_environment("FUEGO") != "":
		await _quemaduras(fuegos)
		print("fallos: %d" % fallos)
		get_tree().quit(1 if fallos > 0 else 0)
		return
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 1.4, 0), 0.0, 0.5, 14.0)
	await get_tree().process_frame
	var kit = leon._kit
	_ok(kit != null and kit.anim != null and kit.esq != null, "tiene su script, su esqueleto (%d huesos) y sus animaciones (%d)" % [
			kit.esq.get_bone_count(), kit.anim.get_animation_list().size()])
	for c in kit.CLIPS.values() + ["Idle", "Vigilar", "Sacudir_melena", "Caminar", "Trotar", "Correr", "Guardia", "Zarpazo_D", "Zarpazo_I", "Embestida", "Embestida_frena", "Muerte"]:
		if not kit.anim.has_animation(c):
			_ok(false, "falta la animación " + c)
	print("cada ataque, con el jugador quieto:")
	for a in ATAQUES:
		var r: Dictionary = await _correr(a, float(LEJOS[a]))
		var golpes := []
		for g in r.golpes:
			golpes.append("%.2f s −%.2f" % [g[0], g[1] / ataque])
		_ok(r.pudo and r.danio > 0.0 and r.dur < 5.0, "%-10s dura %.2f s · quita %.2f veces su ataque · %s · deja: %s" % [a, r.dur, r.danio / ataque, ", ".join(golpes), ", ".join(r.estados)])
		_ok(actor.modelo.position.length() < 0.35 and absf(actor.modelo.rotation.z) < 0.05 and actor.modelo.scale.is_equal_approx(Vector3.ONE) , "           el gato queda en su lugar (%v, giro %v)" % [actor.modelo.position, actor.modelo.rotation])
	await _quemaduras(fuegos)
	print("los mismos, si el jugador se corre apenas ve la señal:")
	for a in [["mordida", "lado"], ["coletazo", "atras"], ["salto", "lado"], ["embestida", "lado"], ["lanzas", "lado"], ["mirada", "atras"], ["caida", "lado"]]:
		var r: Dictionary = await _correr(a[0], float(LEJOS[a[0]]), a[1])
		_ok(r.danio <= ataque * (1.3 if a[0] == "lanzas" else 0.01), "%-10s hacia %-5s quita %.2f %s" % [a[0], a[1], r.danio / ataque, str(r.golpes)])
	print("zarpazos:")
	for k in 2:
		_acomodar(2.4)
		leon._kit._pausa = 99.0
		leon._enfriamiento = 0.0
		var v0: float = actor.vida
		var clips := {}
		for i in 40:
			await get_tree().process_frame
			clips[leon._kit.anim.current_animation] = true
			leon._enfriamiento = maxf(leon._enfriamiento, 0.5) if i > 2 else leon._enfriamiento
		_ok(actor.vida < v0 and (clips.has("Zarpazo_D") or clips.has("Zarpazo_I")), "zarpazo %d: quita %.2f · %s" % [k + 1, (v0 - actor.vida) / ataque, str(clips.keys())])
	print("lo frenan en pleno ataque:")
	for q in [["mordida", 1.2, "aturdido"], ["embestida", 1.5, "congelado"], ["coletazo", 0.5, "petrificado"], ["lanzas", 1.3, "derribado"]]:
		_acomodar(float(LEJOS[q[0]]))
		await get_tree().process_frame
		kit = leon._kit
		kit._empezar(q[0])
		var tt := 0.0
		while tt < float(q[1]):
			await get_tree().process_frame
			tt += get_process_delta_time()
		var e := EstadosReloj.new()
		e.name = "Estados"
		e.objetivo = leon
		leon.add_child(e)
		var seguia: bool = kit.ocupado()
		e.aplicar(q[2], 0.8, 0.0, actor.global_position)
		for k in 3:
			await get_tree().process_frame
		var quieto: float = kit.anim.speed_scale
		var paro: bool = not kit.ocupado()
		for k in 45:
			await get_tree().process_frame
			leon._enfriamiento = 9.0
			kit._pausa = 9.0
		_ok(seguia and paro and (quieto == 0.0) == (q[2] in ["congelado", "petrificado"]) and kit.anim.speed_scale > 0.0 and absf(leon._modelo.rotation.z) < 0.05 and actor.modelo.position.length() < 0.35,
				"%s en la %s: pierde el ataque, animación a %.1f y después sigue (a %.1f)" % [q[2], q[0], quieto, kit.anim.speed_scale])
		e.free()
		leon.puede_mover_estados = true
		leon.puede_atacar_estados = true
	print("pelea solo un minuto y medio contra un jugador que da vueltas:")
	_nuevo_leon()
	await get_tree().process_frame
	kit = leon._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 5.5)))
	var cuenta := {}
	var antes := ""
	var quieto := 0.0
	var peor := 0.0
	var lejos := 0.0
	var salto_max := 0.0
	var previa: Vector3 = leon.global_position
	var clips := {}
	for i in 2700:
		if i == 700:
			leon.vida = leon.vida_max * 0.6
		if int(i / 45) % 3 == 0:
			var hacia: Vector3 = (leon.global_position - actor.global_position)
			hacia.y = 0.0
			_andar(hacia.normalized().rotated(Vector3.UP, 1.2) * (1.0 if hacia.length() > 3.0 else -1.0))
		else:
			actor.entrada = Vector2.ZERO
		await get_tree().process_frame
		var c: String = kit._ataque if kit.ocupado() else ("zarpazo" if kit._zarpa >= 0.0 else "")
		if c != antes and c != "":
			cuenta[c] = int(cuenta.get(c, 0)) + 1
		antes = c
		clips[kit.anim.current_animation] = float(clips.get(kit.anim.current_animation, 0.0)) + get_process_delta_time()
		quieto = 0.0 if c != "" else quieto + get_process_delta_time()
		peor = maxf(peor, quieto)
		lejos = maxf(lejos, Vector2(leon.global_position.x - centro.x, leon.global_position.z - centro.z).length())
		var paso: float = (leon.global_position - previa).length() / maxf(get_process_delta_time(), 0.001)
		previa = leon.global_position
		salto_max = maxf(salto_max, paso)
	_ok(cuenta.size() >= 7, "usó %s" % str(cuenta))
	_ok(peor < 6.0, "lo más que estuvo sin atacar: %.1f s" % peor)
	_ok(lejos < 17.5 and salto_max < float(ficha.impulso), "no se fue más allá de %.1f bloques ni se teletransportó (máx %.1f bloques/s)" % [lejos, salto_max])
	print("         segundos en cada animación: ", clips)
	print("como lo ven los demás jugadores (réplica):")
	_nuevo_leon()
	await get_tree().process_frame
	kit = leon._kit
	leon.replica = true
	var vistos := {}
	for i in 150:
		leon.destino_red = centro + Vector3(0, 0, minf(i * 0.12, 9.0))
		await get_tree().process_frame
		vistos[kit.anim.current_animation] = true
	_ok(vistos.has("Trotar") or vistos.has("Correr") or vistos.has("Caminar"), "camina con sus animaciones: %s" % str(vistos.keys()))
	print("calidades:")
	leon.replica = false
	for q in [1, 2, 3, 0]:
		leon.poner_calidad(q)
		await get_tree().process_frame
		var ve := []
		for mi in leon._modelo.find_children("Piel*", "MeshInstance3D", true, false):
			if mi.visible:
				ve.append(str(mi.name))
		_ok(ve == (["PielBaja"] if q == 3 else ["Piel"]), "calidad %d: se ve %s" % [q, str(ve)])
	print("derrota en medio de un ataque:")
	_acomodar(2.4)
	leon._kit._empezar("mordida")
	for k in 26:
		await get_tree().process_frame
	leon.recibir_golpe(int(leon.vida_max) + 1)
	var mat: ShaderMaterial = leon._mat
	var disuelve := 0.0
	var t := 0.0
	while is_instance_valid(leon) and t < 8.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		var d = mat.get_shader_parameter("disuelve")
		disuelve = maxf(disuelve, float(d) if d != null else 0.0)
	_ok(not is_instance_valid(leon) and t > 4.0 and t < 6.0, "cae, se deshace y desaparece a los %.1f s" % t)
	_ok(disuelve > 0.98, "se deshace entero (%.2f)" % disuelve)
	_ok(actor.modelo.position.length() < 0.35, "suelta al gato (%v)" % actor.modelo.position)
	await get_tree().create_timer(3.0).timeout
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
			print("         queda ", n, " ", n.get("material_override"), " puntos ", n.get("_p").size() if n.get("_p") is Array else "-", " sigue ", n.get("sigue"))
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)
	print("OK León del Alba" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[6]) if q.size() > 6 else 0
		_nuevo_leon()
		await get_tree().process_frame
		_acomodar(float(q[5]) if q.size() > 5 and q[5] != "" else float(LEJOS.get(cual, 4.0)))
		var fin := float(q[1])
		var t := 0.0
		for k in 20:
			await get_tree().process_frame
		if ATAQUES.has(cual):
			leon._kit._empezar(cual)
		elif cual == "zarpazo":
			leon._enfriamiento = 0.0
		elif cual == "muerte":
			leon.recibir_golpe(int(leon.vida_max) + 1)
		elif cual == "anda":
			leon._estado = "vuelta"
			leon.origen = centro + Vector3(0, 0, 30)
		else:
			leon._kit.set_process(false)
			leon._kit.anim.play(cual)
		while t < fin - 0.001:
			var antes: float = leon._kit._ataque.length() if is_instance_valid(leon) else 0.0
			await get_tree().process_frame
			t += get_process_delta_time()
			if antes < 0.0:
				break
		var foco: Vector3 = (leon.global_position + actor.global_position) * 0.5 + Vector3(0, 1.5, 0) if ATAQUES.has(cual) or cual == "zarpazo" else leon.global_position + Vector3(0, 1.7, 0)
		_mirar(foco, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		_mirar(foco, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1


## Dibuja este cuadro entero (recién al final del cuadro están al día los huesos y los lugares de todos) y lo guarda.
func _sacar(ruta: String) -> void:
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw                    # las partículas recién creadas se ven desde el segundo cuadro
	var im := get_viewport().get_texture().get_image()
	RenderingServer.render_loop_enabled = false
	if ruta.ends_with(".png"):
		im.save_png(ruta)
	else:
		im.save_jpg(ruta, 0.9)


# ------------------------------------------------------------------ película: una pelea con los nueve ataques

## Dónde quiere estar la cámara. giro: alrededor del eje león -> gato (0 = detrás del gato, 180 = detrás del león, ±90 = de costado).
var plan := {"giro": 60.0, "alt": 8.0, "dist": 8.0, "leon": 0.9, "y": 1.7}
var ve := {}
var eje := 0.0
var foco_ve := Vector3.INF
var suave := 2.2
var guion := ""
var cuadros := 0
var rotulo := Label.new()
var hombro: Camera3D = null


func _rodar(s: float, hacer := Callable()) -> void:
	var t := 0.0
	while t < s:
		await ultimo.listo
		var dt := get_process_delta_time()
		t += dt
		if hacer.is_valid():
			hacer.call(t)
		_seguir(dt)
		cuadros += 1
		if guion != "" and cuadros % 15 == 0:
			await _sacar("%s/g_%03d.jpg" % [guion, cuadros / 15])


## La cámara sigue a los dos, suave; corte = salta de una vez al plan.
func _seguir(dt: float, corte := false) -> void:
	if not is_instance_valid(leon):
		return
	var k := 1.0 if corte or ve.is_empty() else 1.0 - exp(-suave * dt)
	for q in plan:
		ve[q] = lerpf(float(ve.get(q, plan[q])), float(plan[q]), k)
	var d: Vector3 = actor.global_position - leon.global_position
	d.y = 0.0
	if d.length() > 1.5 or corte:
		eje = lerp_angle(eje, atan2(d.x, d.z), 1.0 if corte else 1.0 - exp(-1.1 * dt))
	var foco: Vector3 = actor.global_position.lerp(leon.global_position, float(ve.leon)) + Vector3(0, float(ve.y), 0)
	foco_ve = foco if corte or foco_ve == Vector3.INF else foco_ve.lerp(foco, 1.0 - exp(-4.0 * dt))
	_mirar(foco_ve, eje + deg_to_rad(float(ve.giro)), deg_to_rad(float(ve.alt)), float(ve.dist))


func _toma(giro: float, altura: float, d: float, hacia_leon := 0.55, y := 1.6) -> void:
	plan = {"giro": giro, "alt": altura, "dist": d, "leon": hacia_leon, "y": y}


## Corte: el león en z = `zl` mirando al gato, que queda en z = `zg` (medidas desde el campamento, en el corredor plano).
func _corte(texto: String, zl: float, zg: float, giro: float, altura: float, d: float, hacia_leon := 0.55, y := 1.6) -> void:
	var kit: Node3D = leon._kit
	leon.global_position = _piso(centro + Vector3(2.4, 0, zl))
	leon._angulo = 0.0
	leon._modelo.rotation.y = 0.0
	leon._estado = "caza"
	leon._enfriamiento = 99.0
	leon._terminar_telegr()
	kit._rugio = true
	kit._pausa = 99.0
	kit._zarpa = -1.0
	kit._antes = leon.global_position
	kit._v = 0.0
	kit._poner("Guardia", 0.0)
	for e in kit._estelas:
		e.limpiar()
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(2.4, 0, zg)))
	actor._angulo = PI
	actor.modelo.rotation.y = PI
	Estados.de(actor).quitar_malos()
	rotulo.text = texto
	_toma(giro, altura, d, hacia_leon, y)
	_seguir(0.0, true)


## Desde la cámara de verdad del juego, atrás del gato (o de vuelta a la de costado).
func _desde_el_jugador(si := true) -> void:
	if hombro == null:
		hombro = load("res://juego3d/jugador/camara3d.gd").new()
		add_child(hombro)
		hombro.objetivo = actor
		hombro.poner_vista(hombro.VISTA_DETRAS, false)
	hombro.mirar_giro = 0.0
	hombro._seguir_detras(1.0)
	var c: Camera3D = hombro if si else cam
	c.make_current()
	actor.camara = c


func _pelea(cual: String) -> void:
	leon._kit._pausa = 0.0
	leon._kit._ultimo = ""
	leon._kit._empezar(cual)


## Arriba a la derecha: cuánto le queda ardiendo y cuánta vida le quitó el fuego hasta ahora.
var _marca: Label = null

func _marcador() -> void:
	if _marca == null:
		_marca = Label.new()
		_marca.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_marca.add_theme_font_size_override("font_size", 46)
		_marca.add_theme_constant_override("outline_size", 14)
		_marca.add_theme_color_override("font_outline_color", Color(0.1, 0.05, 0.05))
		_marca.add_theme_color_override("font_color", Color(1.0, 0.62, 0.25))
		_marca.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 40)
		_marca.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		capa.add_child(_marca)
	var e := Estados.si_hay(actor)
	if e != null and e.activos.has("quemado"):
		var d: Dictionary = e.activos["quemado"]
		_marca.text = "Quemado %.1f s\nEl fuego quitó %d de %d" % [maxf(0.0, float(d["hasta"]) - e._ahora()), int(d.get("pagado", 0.0)), int(round(d["valor"]))]
		_marca.set_meta("total", int(round(d["valor"])))
	elif leon._kit.ocupado() and not _marca.has_meta("total"):
		_marca.text = ""
	elif _marca.has_meta("total") and _marca.text.begins_with("Quemado"):
		_marca.text = "Se apagó\nEl fuego quitó %d" % int(_marca.get_meta("total"))
	elif leon._kit.ocupado():
		_marca.text = ""


func _quieto(_t: float) -> void:
	actor.entrada = Vector2.ZERO


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo.add_theme_font_size_override("font_size", 54)
	rotulo.add_theme_constant_override("outline_size", 16)
	rotulo.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	rotulo.add_theme_color_override("font_color", Color(1.0, 0.9, 0.66))
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 48)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	capa.add_child(rotulo)
	var kit: Node3D = leon._kit
	suave = 0.8
	for k in 3:
		await get_tree().process_frame
	if OS.get_environment("SOLO") == "quema":               # nada más que su fuego, con lo que va quitando a la vista
		for q in [["Coletazo", "coletazo", -2.0, 0.6, -52.0, 10.0, 9.4], ["Mirada", "mirada", -3.6, 1.9, -58.0, 11.0, 10.0], ["Caída del sol", "caida", -4.4, 0.6, -50.0, 11.0, 11.5]]:
			_corte("León del Alba · %s" % q[0], q[2], q[3], q[4], q[5], q[6], 0.5, 1.7)
			_marcador()
			_pelea(q[1])
			await _rodar({"coletazo": 4.5, "mirada": 5.0, "caida": 5.1}[q[1]], func(_t: float) -> void:
				_quieto(_t)
				leon._kit._pausa = 99.0
				leon._enfriamiento = 99.0
				_marcador())
		return
	# en su lugar: camina
	_corte("León del Alba · Nv 65\nJefe del Desierto de los Arenales", -7.0, 12.0, -42.0, 5.0, 7.0, 1.0, 1.9)
	kit._rugio = false
	kit._poner("Caminar", 0.0)
	_toma(-28.0, 7.0, 7.6, 1.0, 1.9)
	await _rodar(2.8, func(_t: float) -> void:
		leon._estado = "paseo"
		leon._espera = 0.0
		leon._destino = centro + Vector3(2.4, 0, 4))
	# ve al gato y ruge
	_corte("Rugido del alba", -3.0, 2.2, 26.0, 9.0, 10.5, 0.6, 1.7)
	_desde_el_jugador()
	_pelea("rugido")
	await _rodar(2.6, _quieto)
	leon.vida = leon.vida_max * 0.7
	# corre de lado para que no le caigan
	_corte("Lanzas del alba", -5.0, 2.0, -58.0, 13.0, 11.5, 0.5, 1.6)
	_desde_el_jugador()
	_pelea("lanzas")
	await _rodar(3.2, func(t: float) -> void:
		_andar(Vector3(-1 if t < 2.0 else 1, 0, 0.1).normalized() * (1.0 if t > 0.95 and t < 2.9 else 0.0)))
	# se tira al costado a tiempo
	_desde_el_jugador(false)
	_corte("Salto de caza", -4.6, 1.6, -64.0, 8.0, 10.5, 0.5, 1.5)
	_pelea("salto")
	await _rodar(1.95, func(t: float) -> void:
		_andar(Vector3(1, 0, 0.2).normalized() * (1.0 if t > 0.5 and t < 1.35 else 0.0)))
	# de cerca: espadazos y zarpazos, uno con cada mano
	_corte("Zarpazos", -1.6, 0.8, -48.0, 9.0, 7.6, 0.55, 1.5)
	leon._enfriamiento = 0.25
	await _rodar(3.0, func(t: float) -> void:
		actor.entrada = Vector2.ZERO
		if t > 1.4 and t < 1.6:
			leon._enfriamiento = 0.0
		if t > 0.8:
			actor.atacar())
	# sale corriendo antes de que lo alcance la cola
	_corte("Coletazo de fuego", -0.5, 2.2, -46.0, 22.0, 11.0, 0.75, 1.0)
	_pelea("coletazo")
	await _rodar(1.95, func(t: float) -> void: _andar(Vector3(0, 0, 1) * (1.0 if t > 0.1 and t < 1.2 else 0.0)))
	# se sale de la línea
	_corte("Mirada fulminante", -4.6, 0.8, -52.0, 14.0, 10.5, 0.5, 1.2)
	_pelea("mirada")
	await _rodar(2.7, func(t: float) -> void: _andar(Vector3(0, 0, 1) * (1.0 if t > 0.8 and t < 1.7 else 0.0)))
	# esta le pega
	_corte("Embestida solar", -6.5, 0.2, -58.0, 11.0, 11.5, 0.5, 1.5)
	_pelea("embestida")
	await _rodar(3.05, _quieto)
	# y esta también
	_corte("Mordida", -1.4, 1.0, -40.0, 8.0, 7.4, 0.6, 1.6)
	_toma(-52.0, 9.0, 8.4, 0.55, 1.6)
	_pelea("mordida")
	await _rodar(2.75, _quieto)
	# el círculo da tiempo de salir
	_corte("Caída del sol", -5.0, 0.8, -48.0, 11.0, 14.0, 0.5, 2.7)
	_desde_el_jugador()
	_pelea("caida")
	await _rodar(2.75, func(t: float) -> void: _andar(Vector3(-0.35, 0, 1).normalized() * (1.0 if t > 0.55 and t < 1.6 else 0.0)))
	# lo derrota
	_desde_el_jugador(false)
	_corte("", -1.6, 0.8, -44.0, 11.0, 8.6, 0.8, 1.3)
	await _rodar(1.0, func(t: float) -> void:
		if t > 0.2:
			actor.atacar())
	leon.recibir_golpe(int(leon.vida) + 1)
	await _rodar(4.95, _quieto)
