extends "res://pruebas/cangrejo.gd"
## El Cangrejo gigante, el maestro, y sus alumnos, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/cangrejo_maestro.tscn y darle F6.
##   1 pulgada · 2 arpón · 3 perla · 4 se pone serio · 5 uppercut de fuego · 6 combo · 7 péndulo · 8 contragolpe · 9 lo desvía · 0 lo derrota
##   A  aparece un alumno y lo saluda      E  da clase a los que tenga cerca      G  un gesto tras otro      P  pelea solo (sí / no)      C  calidad
##   WASD  mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/cangrejo_maestro.tscn PRUEBA=1     (y PRUEBA=puertos MUNDO=1: en sus lugares del mapa)
## Fotos: graba_godot.py fotos pruebas/cangrejo_maestro.tscn 1280x720 FOTOS=/carpeta "TOMAS=pulgada:1.3:-70:8:8:2.2"
## Video: graba_godot.py video pruebas/cangrejo_maestro.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const PELEA_M := ["pulgada", "arpon", "perla", "serio", "fuego", "combo", "pendulo", "contra", "cubre", "aparta"]
const TOMAS_M := ["saludo", "mirada", "clase", "siesta", "te_vio", "una_mano", "pulgada", "pulgada_yo", "serio", "arpones_yo", "fuego", "pierde"]
var ficha_alumno := {}


func _id() -> String:
	return "cangrejo_gigante"


func _ready() -> void:
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == "cangrejo":
			ficha_alumno = f
	super()


func _quieto_kit(k: Node3D) -> void:
	super(k)
	k._prox_saludo = 99.0
	k._prox_mirada = 99.0
	if k.is_in_group("cangrejo_maestro"):
		k._prox_clase = 99.0


## Un alumno en calma a `d` del centro, mirando a `giro`.
func _alumno(d: Vector3, giro := 0.0) -> Node3D:
	var suya := ficha
	ficha = ficha_alumno
	var o := _otro(d, giro)
	ficha = suya
	o.jugador = null
	_quieto_kit(o._kit)
	return o


func _calma() -> void:
	for o in otros + [leon]:
		o.jugador = null
		o._estado = "paseo"
		o._espera = 99.0
		o._kit._estado = "paseo"
		o._kit._descanso = 99.0
	leon._kit._poner_manos(false)


func _acomodar(d: float) -> void:
	super(d)
	leon.vida = leon.vida_max
	leon._kit._vida = leon.vida


## Una mano o las dos.
func _manos(dos: bool) -> void:
	leon.vida = leon.vida_max * (0.45 if dos else 1.0)
	leon._kit._vida = leon.vida
	leon._kit._poner_manos(dos)


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and is_instance_valid(leon) and leon._estado != "ko":
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < 9:
			leon._estado = "caza"
			leon._kit._estado = "caza"
			_empezar(PELEA_M[k])
			return
		match ev.keycode:
			KEY_A:
				var o := _alumno(Vector3(randf_range(-3.5, 3.5), 0, randf_range(3.0, 4.5)), PI)
				_calma()
				o._kit._prox_saludo = 0.0
				o._kit._prox_mirada = 0.3
				return
			KEY_E:
				_calma()
				leon._kit._prox_clase = 0.0
				return
	super._unhandled_input(ev)


# ------------------------------------------------------------------ comprobación

func _globos() -> Array:
	var r := []
	for c in arena.get_children():
		if c.get_script() != null and str(c.get_script().resource_path).ends_with("globo_texto.gd"):
			r.append(c._letra.text)
	return r


func _comprobar() -> void:
	if OS.get_environment("PRUEBA") == "puertos":
		await _en_los_puertos()
		return
	var kit = leon._kit
	del_mundo = arena.get_children().filter(func(c: Node) -> bool: return c != leon and c != actor)
	_mirar(centro + Vector3(0, 1.2, 1.5), -1.1, 0.3, 9.0)
	await get_tree().process_frame
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	var sonidos := ["maestro_mira", "maestro_ensena", "maestro_pulgada", "maestro_pulgada_carga", "maestro_muere", "cangrejo_master", "cangrejo_saluda", "cangrejo_si", kit.paso_sonido]
	for dos in [false, true]:
		kit._poner_manos(dos)
		for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + [kit.clip_lado, kit.clip_atras, kit.corre_con, kit.espera_pelea[0], "Idle", "Caminar", "Mira", "Ensena", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"]:
			if not kit.anim.has_animation(c):
				faltan.append(c)
		for a in kit.acciones.values():
			if not kit.anim.has_animation(a[0]):
				faltan.append(a[0])
			sonidos.append(a[3])
		for g in kit.gestos.values():
			sonidos.append(g[1])
		for g in kit.golpes.values():
			sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	var mudos := sonidos.filter(func(s: String) -> bool: return s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s))
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	var alto_: float = kit.alto * leon._escala
	_ok(absf(alto_ - float(ficha.alto)) < 0.05 and float(ficha.vida) == 1520 and float(ficha.ataque) == 130 and float(ficha.exp) == 500 and int(ficha.nivel) == 20,
			"mide %.2f bloques; nivel, vida, ataque y experiencia son los de siempre" % alto_)

	print("los pies apoyados van hacia atrás a la misma velocidad que avanza:")
	kit.set_process(false)
	for q in [["Caminar", Vector3(0, 0, -0.98)], ["Correr", Vector3(0, 0, -2.15)], ["Correr_serio", Vector3(0, 0, -2.68)], ["Retrocede_una", Vector3(0, 0, kit.pie_atras)], ["Retrocede", Vector3(0, 0, kit.pie_atras)],
			["Lateral_una", Vector3(-kit.pie_lado, 0, 0)], ["Lateral", Vector3(-kit.pie_lado, 0, 0)]]:
		var va := _pies_de(kit, q[0])
		_ok(va.distance_to(q[1]) < 0.12, "%-13s %s, debería %s" % [q[0], str(va.snapped(Vector3.ONE * 0.01)), str(q[1])])
	kit.set_process(true)
	kit._clip = ""

	print("golpes comunes, con el jugador quieto:")
	for dos in [false, true]:
		_manos(dos)
		for g in kit.golpes.keys():
			_acomodar(2.2)
			_manos(dos)
			await _espera(0.3)
			var v0: float = actor.vida
			var todos: Dictionary = kit.golpes
			var cuando := [-1.0, 0.0]
			kit.golpes = {g: todos[g]}
			leon._atacar()
			leon._enfriamiento = 99.0
			kit.golpes = todos
			await _espera(1.6, func(t: float) -> void:
				if cuando[0] < 0.0 and actor.vida < v0:
					cuando[0] = t
					cuando[1] = kit._t)
			var q: float = (v0 - actor.vida) / float(ficha.ataque)
			_ok(q >= 0.84 and q <= 1.16 and absf(cuando[1] - float(todos[g][0])) < 0.09, "%-12s pega a los %.2f s (animación en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [g, cuando[0], cuando[1], float(todos[g][0]), q])

	print("especiales, quieto y saliendo caminando:")
	for q in [[false, "pulgada", 2.0, 1.4, 2.0, "atras", 0.56], [false, "arpon", 6.0, 1.4, 1.8, "lado", 1.10], [false, "perla", 6.0, 1.1, 1.5, "lado", 0.8],
			[true, "arpon", 6.0, 1.4, 1.8, "corto", 1.10], [true, "perla", 6.0, 1.1, 1.5, "lado", 0.8], [true, "fuego", 2.0, 1.6, 2.4, "atras", 0.0], [true, "combo", 2.2, 2.2, 3.1, "atras", 0.2], [true, "pendulo", 2.2, 1.7, 2.5, "atras", 0.7]]:
		var a := await _corre_m(q[0], q[1], q[2])
		_ok(a.pudo and a.quita >= q[3] and a.quita <= q[4], "%-8s %s quieto: quita %.2f veces su ataque, a los %s s, y deja %s (corrido %.1f)" % [q[1], "dos manos" if q[0] else "una mano ", a.quita, str(a.golpes), str(a.estados), a.corrido])
		var b := await _corre_m(q[0], q[1], q[2], q[5], q[6])
		_ok(b.quita < a.quita * (0.75 if q[1] in ["combo", "pendulo"] else 0.05), "%-8s caminando 0,4 s después de verlo: quita %.2f (se corrió %.1f bloques)" % [q[1], b.quita, b.corrido])
	await _espera(2.0)
	_ok(_sueltos() == 0, "no quedan efectos sueltos (%d)" % _sueltos())

	print("se pone serio con media vida:")
	_acomodar(2.2)
	_manos(false)
	await _espera(0.4)
	leon.vida = leon.vida_max * 0.49
	kit._vida = leon.vida
	var vistos := {}
	var dijo := {}
	await _espera(3.6, func(_t: float) -> void:
		leon._enfriamiento = 99.0
		kit._pausa = 99.0
		vistos[kit._clip] = true
		for g in _globos():
			dijo[g] = true)
	_ok(vistos.has("Se_pone_serio") and kit._serio and kit.golpes.has("Uno_dos") and kit._clip in ["Guardia", "Lateral", "Retrocede", "Caminar"], "saca la otra mano (%s) y dice %s" % [str(vistos.keys()), str(dijo.keys())])
	leon._estado = "paseo"
	leon._espera = 99.0
	leon.vida = leon.vida_max
	leon.jugador = null
	await _espera(0.4)
	leon.jugador = actor
	_ok(not kit._serio and kit._clip == "Idle", "curado y tranquilo, vuelve a guardar la mano (%s)" % kit._clip)

	print("le pegan:")
	for q in [[false, "cubre", 400], [true, "cubre", 400], [false, "contra", 0], [true, "contra", 0], [false, "serio", 350]]:
		_acomodar(2.2)
		_manos(q[0])
		await _espera(0.2)
		kit._hacer(q[1])
		await _espera(0.35)
		var suma := 0
		for i in 10:
			suma += kit.al_recibir(100, false)
		if q[2] > 0:
			_ok(suma <= q[2], "%s: de 1000 de daño pasan %d" % [q[1], suma])
		var v0: float = actor.vida
		await _espera(1.4)
		if q[1] == "contra":
			_ok(absf((v0 - actor.vida) / float(ficha.ataque) - 1.35) < 0.2, "el contragolpe quita %.2f" % ((v0 - actor.vida) / float(ficha.ataque)))
	await _espera(1.5)

	await _pelea_entera()
	await _los_alumnos()

	print("lo frenan en pleno ataque:")
	for o in otros:
		o.free()
	otros.clear()
	_nuevo_leon()
	kit = leon._kit
	await _espera(2.0)
	for q in ["aturdido", "congelado", "petrificado", "derribado"]:
		for w in [[false, "pulgada"], [false, "arpon"], [false, "perla"], [true, "arpon"], [true, "perla"], [true, "fuego"]]:
			_acomodar(3.0)
			_manos(w[0])
			await _espera(0.2)
			_empezar(w[1])
			kit._pausa = 99.0
			leon._enfriamiento = 99.0
			await _espera(0.80)
			var iba: bool = kit.ocupado()
			var v1: float = actor.vida
			leon.get_node("Estados")._sin_petrificar_hasta = 0.0
			leon.get_node("Estados").aplicar(q, 0.9, 0.0, actor.global_position)
			await _espera(0.3)
			var clip: String = kit._clip
			await _espera(2.4)
			if not (iba and not kit.ocupado() and actor.vida == v1 and kit._clip in ["Guardia", "Guardia_una", "Lateral", "Lateral_una", "Retrocede", "Retrocede_una", "Caminar"] and _sueltos() == 0):
				_ok(false, "%s en pleno %s: iba %s, quedó en %s (después %s), quitó %.1f, sueltos %d" % [q, w[1], iba, clip, kit._clip, v1 - actor.vida, _sueltos()])
	_ok(true, "aturdido, congelado, petrificado y derribado le cortan los especiales, y no queda nada en el piso")

	print("reaparece, y muere en medio de cada especial:")
	for w in [[false, "pulgada"], [true, "arpon"], [true, "perla"], [true, "fuego"]]:
		leon.free()
		otros.clear()
		leon = _otro(Vector3.ZERO, 0.0, true)
		kit = leon._kit
		if w[1] == "pulgada":
			_ok(kit._clip == "Sale", "sale de la arena (%s)" % kit._clip)
		await _espera(2.6)
		_acomodar(3.0)
		_manos(w[0])
		_empezar(w[1])
		kit._pausa = 99.0
		await _espera(0.9)
		leon.recibir_golpe(int(leon.vida_max) + 1)
		var t := 0.0
		var ult := ""
		var dice_ := {}
		while is_instance_valid(leon) and t < 8.0:
			await get_tree().process_frame
			t += get_process_delta_time()
			for g in _globos():
				dice_[g] = true
			if t > 1.0 and ult == "":
				ult = kit._clip
		await _espera(1.8)
		_ok(ult == "Muerte" and t > 3.3 and t < 4.4 and _sueltos() == 0 and dice_.has("Bien hecho."), "muere en pleno %s: hace %s, dice %s y desaparece a los %.1f s (sueltos %d)" % [w[1], ult, str(dice_.keys()), t, _sueltos()])
		_nuevo_leon()
		kit = leon._kit

	print("como lo ven los demás jugadores (réplica):")
	_nuevo_leon()
	kit = leon._kit
	await _espera(0.2)
	kit._soltar()
	leon.replica = true
	vistos = {}
	await _espera(6.0, func(t: float) -> void:
		leon.destino_red = centro + Vector3(0, 0, minf(t * 2.2, 6.0))
		vistos[kit._clip] = true)
	_ok(vistos.has("Correr") or vistos.has("Caminar"), "camina con sus animaciones: %s" % str(vistos.keys()))
	leon.vida = leon.vida_max * 0.3
	leon._estado = "caza"
	leon.acto_red({"gen": leon.generacion, "a": "serio", "x": leon.global_position.x, "z": leon.global_position.z, "p": [0.0]}, actor)
	await _espera(1.6)
	_ok(kit._serio and kit._nombre == "serio", "cuando avisan que se puso serio, la copia hace la misma escena y sigue con las dos manos")
	kit._soltar()
	kit._poner_manos(false)
	await _espera(6.4)
	_ok(kit._serio and kit._nombre == "", "y si ese aviso no llegó, al rato también pelea con las dos")
	leon.replica = false
	print("qué malla se dibuja según la calidad y la distancia:")
	for q in [[0, 5.0, "Piel"], [0, 18.0, "PielMedia"], [0, 60.0, "PielBaja"], [2, 12.0, "PielMedia"], [3, 26.0, "PielBaja"]]:
		_mirar(leon.global_position + Vector3(0, 1.2, 0), 0.0, 0.2, float(q[1]))
		await get_tree().process_frame
		leon.poner_calidad(q[0])
		await _espera(0.3)
		var ve_ := []
		for mi in kit._pieles:
			if mi.visible:
				ve_.append(str(mi.name))
		_ok(ve_ == [q[2]], "calidad %d a %d bloques: %s" % [q[0], int(q[1]), str(ve_)])
	print("OK Cangrejo gigante" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## A cuánto y hacia dónde se mueven los pies mientras están apoyados.
func _pies_de(kit: Node3D, clip: String) -> Vector3:
	var dur: float = kit.anim.get_animation(clip).length
	kit.anim.play(clip, 0.0)
	var va := Vector3.ZERO
	var n := 0
	for b in ["BotaD", "BotaI"]:
		var h: int = kit.esq.find_bone(b)
		var pts := []
		var planta := Vector3(0, -kit.esq.get_bone_global_rest(h).origin.y, 0.075)      # la bola del pie: el tobillo, al rodar sobre la punta, va a otra velocidad
		for i in 61:
			kit.anim.seek(dur * i / 60.0, true)
			pts.append(kit.esq.get_bone_global_pose(h) * planta)
		var piso_ := 9.0
		for v in pts:
			piso_ = minf(piso_, v.y)
		for i in 60:
			if pts[i].y < piso_ + 0.012 and pts[i + 1].y < piso_ + 0.012:
				va += (pts[i + 1] - pts[i]) / (dur / 60.0)
				n += 1
	va = va / maxi(1, n) * kit.esq.global_basis.get_scale().x
	va.y = 0.0
	return va


func _corre_m(dos: bool, cual: String, d: float, esquiva := "", avisa := 0.0) -> Dictionary:
	_acomodar(d)
	_manos(dos)
	await _espera(0.3)
	var kit = leon._kit
	kit._pego = false
	var vida0: float = actor.vida
	var pudo := _empezar(cual)
	var t := 0.0
	var golpes := []
	var ultima: float = vida0
	var estados := {}
	var donde0: Vector3 = actor.global_position
	while t < 5.0 and (kit.ocupado() or t < 2.6):
		await get_tree().process_frame
		t += get_process_delta_time()
		leon._enfriamiento = 99.0
		kit._pausa = 99.0
		actor.entrada = Vector2.ZERO
		if esquiva != "" and t > avisa + 0.4 and (esquiva != "corto" or absf(actor.global_position.x - donde0.x) < 1.45):
			_andar(Vector3(sin(rumbo), 0, cos(rumbo)) if esquiva == "atras" else Vector3.RIGHT)
		if actor.vida < ultima - 0.5:
			golpes.append(snappedf(t, 0.01))
			ultima = actor.vida
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	return {"pudo": pudo, "quita": (vida0 - actor.vida) / float(ficha.ataque), "golpes": golpes, "estados": estados.keys(), "dura": t, "corrido": donde0.distance_to(actor.global_position)}


func _pelea_entera() -> void:
	print("pelea entera contra un jugador que se queda, 100 segundos:")
	seed(11)
	_nuevo_leon()
	var kit = leon._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 3.5)))
	await _espera(0.4)
	leon.recibir_golpe(5)
	var cuenta := {}
	var antes := [""]
	var vio := [""]
	var va: float = actor.vida
	var caza := [0.0]
	await _espera(100.0, func(t: float) -> void:
		caza[0] += get_process_delta_time() if leon._estado == "caza" else 0.0
		actor.entrada = Vector2.ZERO
		var fuera: Vector3 = centro - actor.global_position
		fuera.y = 0.0
		if fuera.length() > 3.2 and not kit.ocupado():
			_andar(fuera.normalized())
		if kit._que >= kit.GOLPE and kit._clip != antes[0]:
			cuenta[kit._clip] = int(cuenta.get(kit._clip, 0)) + 1
			if vio[0] == "":
				vio[0] = kit._clip
		antes[0] = kit._clip if kit._que >= kit.GOLPE else ""
		leon.vida = leon.vida_max * (1.0 if t < 45.0 else 0.4)
		kit._vida = leon.vida)
	actor.entrada = Vector2.ZERO
	var por_seg: float = (va - actor.vida) / float(ficha.ataque) / 100.0
	_ok(caza[0] > 98.0, "pelea sin irse a su casa (%.0f de 100 segundos)" % caza[0])
	_ok(vio[0] == "Te_vio", "primero te mira y te llama (%s)" % vio[0])
	_ok(por_seg > 0.35 and por_seg < 0.95, "le quitó %.2f veces su ataque por segundo (uno común cada 1,6 s son 0,63)" % por_seg)
	_ok(cuenta.has("Pulgada") and cuenta.has("Arpon_una") and cuenta.has("Perla_una") and int(cuenta.get("Se_pone_serio", 0)) == 1 and cuenta.has("Combo") and cuenta.has("Uppercut_de_fuego"), "usó %s" % str(cuenta))


func _los_alumnos() -> void:
	print("sus alumnos:")
	for o in otros:
		o.free()
	otros.clear()
	_nuevo_leon()
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	_mirar(centro + Vector3(0, 1.0, 0), -0.6, 0.35, 11.0)
	leon._modelo.rotation.y = 2.4                          # le da la espalda
	leon._angulo = 2.4
	var a := _alumno(Vector3(1.6, 0, 4.4), 0.5)
	var b := _alumno(Vector3(-3.2, 0, 3.0), 0.0)
	_calma()
	a._kit._prox_saludo = 0.0
	a._kit._prox_mirada = 0.2
	a._kit._luego = ""
	var hizo := {}
	var dijo := []
	var mira := [9.0]
	await _espera(7.0, func(_t: float) -> void:
		hizo["alumno " + str(a._kit._clip)] = true
		hizo["maestro " + str(leon._kit._clip)] = true
		for g in _globos():
			if not (g in dijo):
				dijo.append(g)
		if leon._kit._clip == "Mira" and leon._kit._t > 1.5:
			var d: Vector3 = a.global_position - leon.global_position
			mira[0] = minf(mira[0], absf(wrapf(atan2(d.x, d.z) - leon._modelo.rotation.y - leon._kit._giro, -PI, PI))))
	_ok(hizo.has("alumno Saluda") and hizo.has("maestro Mira") and dijo.has("¡Master!") and dijo.has("...") and dijo.has("Mmm."), "el alumno lo saluda y él contesta: %s" % str(dijo))
	_ok(mira[0] < 0.12, "el maestro, que le daba la espalda, se da vuelta y lo mira a él (le falta %.2f rad)" % mira[0])
	var da: Vector3 = leon.global_position - a.global_position
	_ok(absf(wrapf(atan2(da.x, da.z) - a._modelo.rotation.y, -PI, PI)) < 0.12, "el alumno lo saluda de frente")
	_ok(a._kit._prox_saludo > 40.0, "y no lo vuelve a saludar por un rato (%.0f s)" % a._kit._prox_saludo)
	a._kit._luego = ""
	a._kit._soltar()
	leon._kit._prox_clase = 0.0
	hizo = {}
	dijo = []
	var ganchos := {a: 0, b: 0}
	var antes := {a: "", b: ""}
	await _espera(9.0, func(_t: float) -> void:
		hizo[str(leon._kit._clip)] = true
		for q in [a, b]:
			var c: String = q._kit._clip if q._kit._que == q._kit.GESTO else ""
			if c == "Gancho" and (antes[q] != c or q._kit._t0 <= 0.0 and q._kit._t > 0.0):
				ganchos[q] += 1
			antes[q] = c
		for g in _globos():
			if not (g in dijo):
				dijo.append(g))
	_ok(hizo.has("Ensena") and ganchos[a] >= 2 and ganchos[b] >= 2 and dijo.has("Así.") and dijo.has("¡Sí, master!"), "muestra el gancho y los dos lo practican (%d y %d): %s" % [ganchos[a], ganchos[b], str(dijo)])
	var v0: float = actor.vida
	_ok(actor.vida == v0 and leon.vida == leon.vida_max, "practicar no le hace daño a nadie")
	# en plena pelea nadie saluda
	leon._estado = "caza"
	leon.jugador = actor
	actor.colocar(_piso(centro + Vector3(0, 0, -3)))
	b._kit._prox_saludo = 0.0
	b._kit._prox_mirada = 0.0
	b._estado = "paseo"
	await _espera(1.5, func(_t: float) -> void: _quieto_solo(leon._kit))
	_ok(b._kit._clip != "Saluda", "mientras él pelea, nadie lo saluda (%s)" % b._kit._clip)


## PRUEBA=puertos MUNDO=1: con el mapa y el repartidor de monstruos del juego, en los dos puertos donde está con sus alumnos.
func _en_los_puertos() -> void:
	leon.free()
	for q in [["Puerto Sardina", Vector3(577.5, 0, 269.5), true], ["Puerto Hocico", Vector3(2125.5, 0, 499.5), true], ["Colinas del Paso Oeste", Vector3.ZERO, false]]:
		var puerto: bool = q[2]
		centro = q[1]
		if not puerto:                                     # uno cualquiera de los de allá
			for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mundo/indice.json")).monstruos:
				if p.tipo == "cangrejo_gigante":
					centro = Vector3(p.x, 0, p.z)
					break
		print("%s (%.0f, %.0f):" % [q[0], centro.x, centro.z])
		arena.preparar(arena.celda_de(centro))
		while not arena._pendientes.is_empty():
			arena._armar_trozo(arena._pendientes.pop_front())
		centro = _piso(centro)
		actor.colocar(_piso(centro + Vector3(0, 0, -17)))
		_mirar(centro + Vector3(0, 1.0, 0), PI, 0.5, 15.0)
		var rep: Node3D = load("res://juego3d/combate/monstruos.gd").new()
		rep.mundo = arena
		rep.jugador = actor
		rep.capa = control
		add_child(rep)
		await _espera(1.5)
		leon = null
		var cerca := 0
		for o in rep._vivos.values():
			if o.datos.id == "cangrejo_gigante" and (leon == null or o.origen.distance_to(centro) < leon.origen.distance_to(centro)):
				leon = o
		if leon == null:
			_ok(false, "aparece")
			continue
		for o in rep._vivos.values():
			cerca += 1 if o.datos.id == "cangrejo" and o.origen.distance_to(leon.origen) < 9.0 else 0
		_ok(leon.origen.distance_to(centro) < 1.0 and bool(leon.datos.agresivo) != puerto and (cerca >= 3 or not puerto),
				"aparece en su lugar, %s, con %d alumnos cerca" % ["tranquilo" if puerto else "bravo", cerca])
		if puerto:
			var dijo := {}
			await _espera(75.0, func(_t: float) -> void:
				for c in rep.get_children():
					if c.get_script() != null and str(c.get_script().resource_path).ends_with("globo_texto.gd"):
						dijo[c._letra.text] = int(dijo.get(c._letra.text, 0)) + (0 if c.has_meta("visto") else 1)
						c.set_meta("visto", true))
			_ok(dijo.has("¡Master!") and dijo.has("...") and dijo.has("Así."), "en 75 s: %s" % str(dijo))
			_ok(leon.global_position.distance_to(leon.origen) < 8.0, "no se aleja de su lugar (%.1f)" % leon.global_position.distance_to(leon.origen))
		var bravo := [false, 0.0]
		await _espera(9.0, func(t: float) -> void:
			var d: Vector3 = actor.global_position - leon.global_position
			if Vector2(d.x, d.z).length() > 4.0 or t < 0.1:      # el gato se le queda al lado
				actor.colocar(_piso(leon.global_position + Vector3(0, 0, -3.2)))
			if leon._estado == "caza" and not bravo[0]:
				bravo[0] = true
				bravo[1] = t)
		_ok(bravo[0] != puerto, "con el gato al lado %s" % ("sigue en lo suyo" if puerto else "pelea a los %.1f s" % bravo[1]))
		if puerto:
			var pudo := [false]
			leon.recibir_golpe(30)
			await _espera(6.0, func(_t: float) -> void: pudo[0] = pudo[0] or leon._kit._que >= leon._kit.GOLPE)
			_ok(leon._estado == "caza" and pudo[0], "si le pega, pelea")
		rep.free()
	print("OK los puertos" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _quieto_solo(k: Node3D) -> void:
	k._pausa = 99.0
	leon._enfriamiento = 99.0


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	if OS.get_environment("LUGARES") != "":                # qué tan bueno es cada lugar para ponerlo con sus alumnos
		await _lugares()
		return
	await super()


## Donde de verdad está en Puerto Sardina.
func _donde() -> Vector3:
	var q := (OS.get_environment("PUNTO") if OS.get_environment("PUNTO") != "" else "577.5:269.5").split(":")
	return Vector3(float(q[0]), 0, float(q[1]))


func _escenas() -> void:
	Son.zona("puerto")
	var solo_ := OS.get_environment("SOLO")
	for q in TOMAS_M:
		if solo_ == "" or q in solo_.split(","):
			await call("_toma_" + q)


func _escena(texto: String, p: Vector3, giro: float, pelea := false) -> void:
	super(texto, p, giro, pelea)
	if not pelea:
		leon.jugador = null
	else:
		leon._kit._tocar("Guardia_una", 0.0)


## Un alumno que entrena por su cuenta.
func _entrena(d: Vector3, giro: float, clip: String, s: float) -> Node3D:
	var o := _alumno(d, deg_to_rad(giro))
	_gesto(o, clip, s, false)
	return o


## Llega un alumno, lo ve y lo saluda.
func _toma_saludo() -> void:
	_escena("Cangrejo gigante · Nv %d\nEl maestro del Cangrejo boxeador" % int(ficha.nivel), Vector3(-0.6, 0, 0.3), 186.0)
	_entrena(Vector3(-3.9, 0, 2.2), 170.0, "Cuerda", 0.55)
	_entrena(Vector3(3.4, 0, 3.2), 190.0, "Sombra", 0.0)
	var a := _alumno(Vector3(4.3, 0, -2.7), deg_to_rad(280.0))
	_gato(180.0, 16.0)
	_camara(Vector3(0.6, 1.55, -0.6), 196.0, 5.0, 7.4, 186.0, 6.2, Vector3(0.5, 1.50, -0.8))
	var ya := [false]
	await _toma_de(4.5, func(t: float) -> void:
		if t < 1.15:                                       # viene caminando
			a.global_position = _piso(centro + Vector3(4.3 - 1.75 * t, 0, -2.7 + 0.20 * t))
			a._kit._antes = a.global_position - Vector3(-0.058, 0, 0)
		elif not ya[0]:
			ya[0] = true
			a._kit._maestro = weakref(leon._kit)
			a._kit._v = 0.0
			a._kit._ensaya("Saluda", "cangrejo_saluda", 0.0)
			a._kit._luego = "")


## Y él lo mira, desde donde está el alumno.
func _toma_mirada() -> void:
	_escena("Y él lo mira… con cara de maestro", Vector3(-0.6, 0, 0.3), 200.0)
	var a := _alumno(Vector3(1.5, 0, -2.4), deg_to_rad(322.0))
	_gesto(a, "Saluda", 1.75, false)
	a._kit._maestro = weakref(leon._kit)
	a._kit._de_cara = true
	_gato(180.0, 16.0)
	_camara(Vector3(-0.25, 1.75, -0.3), 150.0, -5.0, 5.6, 158.0, 3.7, Vector3(-0.42, 2.28, 0.0), 46.0)      # por detrás del alumno, y se acerca a la cara
	leon._kit._alumno = weakref(a._kit)
	leon._kit._una_vez("Mira", leon._kit.GESTO, 0.0, 1.0, 0.0, "")
	leon._kit._t = 0.30
	leon._kit.anim.seek(0.30, true)
	leon._kit._sonar("maestro_mira", 0.0)
	await _toma_de(3.9)


## Da clase.
func _toma_clase() -> void:
	_escena("Da clase: muestra el gancho y todos lo practican", Vector3(0, 0, 1.2), 180.0)
	for q in [[-2.0, -1.6, 36.0], [0.0, -2.3, 0.0], [1.9, -1.3, 324.0]]:      # contesta el más cercano, que no le tapa la cara al maestro
		_alumno(Vector3(q[0], 0, q[1]), deg_to_rad(q[2]))
	_gato(180.0, 16.0)
	_camara(Vector3(0, 1.1, -0.4), 232.0, 13.0, 7.6, 208.0, 7.0)
	leon._kit._alumno = weakref(otros[1]._kit)
	_gesto(leon, "Ensena", 1.05, false)
	leon._kit._sonar("maestro_ensena", 0.0)
	await _toma_de(6.2)


## Se queda dormido.
func _toma_siesta() -> void:
	_escena("Y a veces se queda dormido parado", Vector3.ZERO, 180.0)
	_entrena(Vector3(3.2, 0, 2.6), 200.0, "Sombra", 1.0)
	_gato(180.0, 16.0)
	_camara(Vector3(0, 1.75, 0), 196.0, 2.0, 4.6, 188.0, 3.7)
	_gesto(leon, "Dormita", 1.9, false)
	await _toma_de(4.1, func(t: float) -> void:
		if t > 0.02 and t < 0.06:
			leon._kit._sonar("maestro_dormita", 3.0))


func _toma_te_vio() -> void:
	_escena("Si te acercas, abre un ojo y te llama", Vector3.ZERO, 180.0, true)
	leon._kit._tocar("Idle", 0.0)
	_gato(180.0, 5.2)
	_al_hombro(2.0, 0.27)
	leon._kit._hacer("sorpresa", 0.0)
	await _toma_de(2.0, func(_t: float) -> void: _nada())


## Pelea con una mano, y para lo que le tiran bostezando.
func _toma_una_mano() -> void:
	_escena("Pelea con UNA sola mano", Vector3.ZERO, 180.0, true)
	_aguanta(leon)
	_gato(180.0, 2.3)
	_camara(Vector3(0, 1.25, -1.1), 126.0, 6.0, 6.2, 112.0, 5.8)
	var todos: Dictionary = leon._kit.golpes
	var ya := [0]
	await _toma_de(4.9, func(t: float) -> void:
		_nada()
		for q in [[0.10, "Palmazo"], [1.25, "Gancho_una"]]:
			if t >= q[0] and ya[0] == (0 if q[1] == "Palmazo" else 1):
				ya[0] += 1
				leon._kit.golpes = {q[1]: todos[q[1]]}
				leon._atacar()
				leon._kit.golpes = todos
		if t > 2.7 and ya[0] == 2:
			ya[0] = 3
			rotulo.text = "Y lo que le tiran lo para bostezando"
			leon._kit._hacer("cubre", 0.08)
		if t > 2.75 and t < 4.4:
			actor.atacar())


func _toma_pulgada() -> void:
	_escena("El golpe de una pulgada", Vector3.ZERO, 180.0, true)
	_gato(180.0, 2.2)
	_camara(Vector3(0, 1.20, -1.5), 118.0, 6.0, 6.0, 106.0, 8.2, Vector3(0, 1.1, -3.4))
	_empezar("pulgada")
	await _toma_de(3.0, func(_t: float) -> void: _nada())


func _toma_pulgada_yo() -> void:
	_escena("Si te apoya el guante, sal del círculo", Vector3.ZERO, 180.0, true)
	_gato(180.0, 2.3)
	_al_hombro(1.9, 0.28)
	_empezar("pulgada")
	await _toma_de(2.5, func(t: float) -> void:
		_nada()
		_andar(Vector3(0.25, 0, -1).normalized() * (1.0 if t > 0.95 and t < 1.7 else 0.0)))


func _toma_serio() -> void:
	_escena("Con media vida, saca la otra", Vector3.ZERO, 180.0, true)
	_gato(180.0, 3.0)
	_camara(Vector3(0, 1.35, -0.1), 200.0, 3.0, 6.2, 188.0, 4.9)
	leon.vida = leon.vida_max * 0.48
	leon._kit._vida = leon.vida
	leon._kit._hacer("serio", 0.0)
	await _toma_de(2.6, func(_t: float) -> void: _nada())


func _toma_arpones_yo() -> void:
	_escena("Y ahora tira de a tres: párate entre las franjas", Vector3.ZERO, 180.0, true)
	_manos(true)
	_gato(180.0, 6.4)
	_al_hombro(1.9, 0.16)
	_empezar("arpon")
	await _toma_de(2.7, func(t: float) -> void:
		_nada()
		_andar(Vector3(1, 0, 0) * (1.0 if t > 1.25 and t < 1.75 else 0.0)))


func _toma_fuego() -> void:
	_escena("Uppercut de fuego, tamaño maestro", Vector3.ZERO, 180.0, true)
	_manos(true)
	_gato(180.0, 2.1)
	_camara(Vector3(0, 1.5, -0.6), 122.0, 5.0, 7.0, 108.0, 9.0, Vector3(0, 2.5, -0.6))
	_empezar("fuego")
	await _toma_de(2.8, func(_t: float) -> void: _nada())


func _toma_pierde() -> void:
	_escena("Y si lo derrotas, te reconoce", Vector3.ZERO, 180.0, true)
	_manos(true)
	_gato(180.0, 2.4)
	_camara(Vector3(0, 1.20, -1.0), 122.0, 6.0, 6.0, 134.0, 5.0, Vector3(0, 1.05, -0.8))
	leon.vida = 20.0
	leon._kit._vida = 20.0
	await _toma_de(4.0, func(t: float) -> void:
		actor.entrada = Vector2.ZERO
		if leon._estado != "ko":
			_nada()
			leon.vida = minf(leon.vida, 20.0)
			if t > 0.1:
				actor.atacar())


func _lugares() -> void:
	guion = OS.get_environment("GUION")
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	var puntos := []
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
		for p in JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos:
			if p.tipo == "cangrejo":
				puntos.append(Vector3(p.x, 0, p.z))
	var n := 0
	var lugares: Array = Array(OS.get_environment("LUGARES").split(","))
	if lugares[0] == "busca":                              # LUGARES=busca,x0,x1: los mejores entre esas dos x
		lugares = _busca(puntos, float(lugares[1]), float(lugares[2]))
	for q in lugares:
		var c := Vector3(float(q.split(":")[0]), 0, float(q.split(":")[1]))
		arena.preparar(arena.celda_de(c))
		while not arena._pendientes.is_empty():
			arena._armar_trozo(arena._pendientes.pop_front())
		c = _piso(c)
		var parejo := 0
		var agua := 0
		for x in range(-7, 8):
			for z in range(-7, 8):
				var r := c + Vector3(x, 0, z)
				if arena.es_agua_o_lava(arena.celda_de(r)):
					agua += 1
				elif absf(_piso(r).y - c.y) < 0.6:
					parejo += 1
		var cerca := []
		for p in puntos:
			var v: Vector3 = _piso(p)
			if Vector2(v.x - c.x, v.z - c.z).length() < 9.0:
				cerca.append("%.1f (alto %.1f)" % [Vector2(v.x - c.x, v.z - c.z).length(), v.y - c.y])
		print("%s  parejo %d de 225, agua %d, alto %.1f, alumnos a %s" % [q, parejo, agua, c.y, str(cerca)])
		centro = c
		leon.global_position = c
		leon._modelo.rotation.y = 0.0
		_mirar(c + Vector3(0, 1, 0), 0.0, 0.62, 19.0)
		await _espera(0.1)
		await _sacar("%s/lugar_%02d.jpg" % [guion, n])
		n += 1


## Prueba alrededor de cada alumno y se queda con los más parejos, sin agua cerca y con tres alumnos a mano.
func _busca(puntos: Array, x0: float, x1: float) -> Array:
	var lista := []
	for p in puntos:
		if p.x < x0 or p.x > x1:
			continue
		arena.preparar(arena.celda_de(p))
		for dx in range(-6, 7, 2):
			for dz in range(-6, 7, 2):
				var c := _piso(Vector3(roundf(p.x) + dx, 0, roundf(p.z) + dz))
				if arena.es_agua_o_lava(arena.celda_de(c)):
					continue
				var nota := 0.0
				for x in range(-6, 7):
					for z in range(-6, 7):
						var r := c + Vector3(x, 0, z)
						nota += 1.0 if not arena.es_agua_o_lava(arena.celda_de(r)) and absf(_piso(r).y - c.y) < 0.6 else 0.0
				var a := 0
				var pegado := false
				for q in puntos:
					var v: Vector3 = _piso(q)
					var d := Vector2(v.x - c.x, v.z - c.z).length()
					a += 1 if d < 7.5 and absf(v.y - c.y) < 1.6 else 0
					pegado = pegado or d < 2.3
				if a >= 2 and not pegado:
					lista.append([nota + 22.0 * a, "%.0f:%.0f" % [c.x, c.z], c])
	lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var r := []
	var ya := []
	for q in lista:
		if ya.all(func(v: Vector3) -> bool: return v.distance_to(q[2]) > 9.0):
			ya.append(q[2])
			r.append(q[1])
		if r.size() >= 8:
			break
	return r
