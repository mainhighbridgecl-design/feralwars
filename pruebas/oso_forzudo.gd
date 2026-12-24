extends "res://pruebas/raton_ladron.gd"
## El Oso forzudo en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/oso_forzudo.tscn y darle F6.
##   1 palmadas · 2 embestida · 3 panzazo · 4 engañagatos · 5 llave · 6 da vuelta el piso · 7 roca · 8 montañazo
##   con Mayúsculas: 1 púas · 2 avalancha · 3 sal · 4 aplauso · 5 ventisca · 6 abanicazo · 7 aurora · 8 Osa Mayor
##   Q palmada · E empujón · R barrigazo · T le pegan · Y lo aturden · F rabieta · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): cuánto quita cada ataque y que se pueda esquivar, que la llave suelte siempre al jugador y dure lo que un aturdido de un
## segundo, que lo que cae llegue donde está el jugador, la montaña que se saca y se pone, la rabieta, la nieve que lo cubre, la muerte, y que en
## total no quite más que el oso de antes.
## Fotos: FOTOS=/carpeta "TOMAS=roca:2.2:-60:10:7,Pesas:1.5:0:8:4"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).

const FISICOS := ["palmadas", "embestida", "panzazo", "engana", "llave", "losa", "roca", "montanazo"]
const MAGICOS := ["puas", "avalancha", "sal", "aplauso", "ventisca", "abanico", "aurora", "osa"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo]
const QUITA := {
	"palmadas": [1.5, 2.1, Vector3.RIGHT, 0.6], "embestida": [3.0, 1.8, Vector3.RIGHT, 0.6], "panzazo": [2.0, 1.7, Vector3.RIGHT, 0.6],
	"engana": [1.5, 0.7, Vector3.BACK, 0.6], "llave": [1.3, 1.65, Vector3.BACK, 0.6], "losa": [1.5, 1.5, Vector3.RIGHT, 0.6],
	"roca": [4.0, 1.8, Vector3.RIGHT, 0.6], "montanazo": [1.8, 2.3, Vector3.BACK, 0.7],
	"puas": [1.5, 1.6, Vector3.BACK, 0.9], "avalancha": [2.2, 1.0, Vector3.RIGHT, 0.30], "sal": [2.4, 1.8, Vector3.RIGHT, 0.6],
	"aplauso": [2.6, 1.9, Vector3.BACK, 0.6], "ventisca": [2.2, 1.8, Vector3.RIGHT, 0.7], "abanico": [2.4, 1.6, Vector3.RIGHT, 0.6],
	"aurora": [1.4, 2.07, Vector3.BACK, 0.7], "osa": [3.0, 2.5, Vector3.RIGHT, 0.7],
}

var _linea := ""


func _init() -> void:
	quien = "oso_nieves"
	dist = 6.0


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(raton) and raton._estado != "ko":
		var kit = raton._kit
		if not solo and not kit.ocupado():
			raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
			kit._pausa = 9.0
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 0.9, 0), ang, alt, dist)
		letrero.text = "Oso forzudo · vida %d %% · nieve %d · calidad %d · %s\n1 palmadas  2 embestida  3 panzazo  4 engañagatos  5 llave  6 piso  7 roca  8 montañazo\nMayús + 1 púas  2 avalancha  3 sal  4 aplauso  5 ventisca  6 abanicazo  7 aurora  8 Osa Mayor\nT le pegan  Y lo aturden  F rabieta  V gana  M lo derrota  G gesto  P pelea solo: %s  C calidad" % [
				int(100.0 * raton.vida / raton.vida_max), int(kit._reserva), calidad, kit._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo or not is_instance_valid(raton) or raton._estado == "ko":
		super(ev)
		return
	var kit = raton._kit
	var n: int = ev.keycode - KEY_1
	if n >= 0 and n < 8:
		if kit._que < kit.GOLPE:
			raton._estado = "caza"
			kit._hacer((MAGICOS if ev.shift_pressed else FISICOS)[n], 0.12)
		return
	match ev.keycode:
		KEY_Q:
			_golpe("Palmada")
		KEY_E:
			_golpe("Empujon")
		KEY_R:
			_golpe("Barrigazo")
		KEY_T:
			raton.recibir_golpe(int(raton.vida_max * 0.04))
		KEY_Y:
			Estados.de(raton).aplicar("aturdido", 2.0)
		KEY_F:
			kit._hacer("rabieta")
		KEY_V:
			kit._hacer("gana")
		KEY_M:
			raton.recibir_golpe(int(raton.vida_max))
		KEY_G, KEY_P, KEY_C, KEY_SPACE:
			super(ev)


## Deja al oso quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	raton.global_position = centro
	raton.origen = centro
	raton._destino = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._soltar()
	kit._devolver_todos()
	kit._sale = Vector3.ZERO
	raton._pivote.position = Vector3.ZERO
	kit._pausa = 999.0
	kit._rabio = true
	kit._reserva = 0.0
	kit._montana = false
	kit._antes = centro
	raton._enfriamiento = 999.0
	raton._terminar_telegr()
	raton._angulo = 0.0
	raton._modelo.rotation.y = 0.0
	raton.vida = raton.vida_max
	kit._vida = raton.vida
	for quien_ in [raton, actor]:                           # a los dos los empujan y los aturden con el reloj de la escena
		var e: Node = quien_.get_node_or_null("Estados")
		if e == null:
			e = EstadosReloj.new()
			e.name = "Estados"
			e.objetivo = quien_
			quien_.add_child(e)
		for q in e.activos.keys():
			e.activos[q]["hasta"] = -1.0
		e.firme_hasta = 0.0                                # cada prueba parte de cero: que el agarre de la anterior no lo deje «firme»
		e._racha_desde = -1.0
	raton.puede_atacar_estados = true
	raton.puede_mover_estados = true
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


## Espera hasta que pase algo (o hasta `s` segundos). Devuelve cuánto tardó, o -1 si no pasó.
func _hasta(s: float, que: Callable) -> float:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if que.call():
			return t
	return -1.0


# ------------------------------------------------------------------ comprobación

func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.9, 0), -0.8, 0.3, 7.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null and kit._hueso_suelo >= 0,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var usa: Array = ["Idle", "Guardia", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte", "Se_calma"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := ["oso_muere", "oso_se_calma", kit.paso_sonido]
	for a in kit.acciones.values():
		usa.append(a[0])
		sonidos.append(a[3])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	var indice: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://juego/audio/efectos/indice.json")).volumen_db
	var mudos := sonidos.filter(func(s: String) -> bool: return s != "" and (not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s) or not indice.has(s)))
	var faltan := usa.filter(func(c: String) -> bool: return not kit.anim.has_animation(c))
	var sobran_ := Array(kit.anim.get_animation_list()).filter(func(c: String) -> bool: return c not in usa)
	_ok(faltan.is_empty() and mudos.is_empty() and sobran_.is_empty(), "no le falta ninguna animación %s ni sonido %s, y usa todas las que trae %s" % [str(faltan), str(mudos), str(sobran_)])
	_ok(not ResourceLoader.exists("res://arte3d/monstruos_bajo/oso_nieves/modelo.glb"), "no quedó el modelo viejo de celular")
	_ok(kit.ATAQUES.size() == 16 and kit.PLAN.size() == 16, "tiene sus 16 ataques")

	print("golpes normales, con el jugador quieto:")
	for g in kit.golpes.keys():
		_acomodar(1.4)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0]
		var en_pega := [0.0]
		_golpe(g)
		await _espera(1.4, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				en_pega[0] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.385) < 0.06, "%-9s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	var parte := OS.get_environment("PARTE")                # ataques · resto · pelea; sin nada, todo
	if parte in ["", "ataques"]:
		await _comprobar_ataques(ataque)
	if parte in ["", "resto"]:
		await _comprobar_resto(ataque)
	if parte in ["", "pelea"]:
		await _comprobar_pelea(ataque)
	print("OK Oso forzudo" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _comprobar_ataques(ataque: float) -> void:
	var kit = raton._kit
	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in QUITA:
		var linea := ""
		var bien := true
		for corre in [false, true]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.4)
			var v0: float = actor.vida
			var fijo := float(kit.PLAN[k][0])
			var desde := -1.0
			var iba := v0
			var cuantos := 0
			var primero := -1.0
			var trabado := 0.0
			var empezo: bool = kit._hacer(k, 0.12)
			var t := 0.0
			while kit._nombre == k and t < 9.0:
				await get_tree().process_frame
				t += get_process_delta_time()
				actor.entrada = Vector2.ZERO
				if not actor.get_node("Estados").puede_mover():
					trabado += get_process_delta_time()
				if corre:
					if desde < 0.0 and kit._t >= fijo:
						desde = t + 0.25                         # lo que tarda uno en reaccionar
					if desde > 0.0 and t >= desde and t < desde + float(QUITA[k][3]):
						_andar(QUITA[k][2])
					elif k == "avalancha" and kit._t > 1.45 and actor.global_position.x > 0.05:
						_andar(Vector3.LEFT)                     # pasó la del medio: se vuelve, que vienen las de los lados
				if actor.vida < iba:
					iba = actor.vida
					cuantos += 1
					primero = t if primero < 0.0 else primero
			actor.entrada = Vector2.ZERO
			var q: float = (v0 - actor.vida) / ataque
			var espera_: float = float(QUITA[k][1])
			if corre:
				bien = bien and q <= espera_ * 0.4
				linea += " · corriéndose %.2f" % q
			else:
				bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14 and trabado <= (1.06 if k == "llave" else 0.0)
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)%s" % [t, primero, q, cuantos, espera_, ", trabado %.2f s" % trabado if trabado > 0.0 else ""]
			await _espera(0.8)
			bien = bien and actor.modelo.position.length() < 0.02 and raton._pivote.position.length() < 0.02
		_ok(bien, "%-10s %s" % [k, linea])

	print("lo que cae llega donde está el jugador:")
	for q in [["roca", 1.6, "FxRoca", 2.19], ["roca", 5.0, "FxRoca", 2.19], ["sal", 1.2, "FxCristal0", 1.68], ["sal", 3.8, "FxCristal0", 1.68], ["aplauso", 1.2, "", 1.8], ["aplauso", 4.2, "", 1.8], ["osa", 1.2, "FxZarpa", 3.75], ["osa", 4.6, "FxZarpa", 3.75]]:
		_acomodar(float(q[1]))
		await _espera(0.4)
		kit._hacer(q[0])
		await _hasta(6.0, func() -> bool: return kit._t >= float(q[3]))
		var p := Vector3.ZERO
		if q[2] == "":                                           # el medio de las dos manos
			for h in ["FxManoN0", "FxManoN1"]:
				p += (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone(h))).origin * 0.5
		else:
			p = (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone(q[2]))).origin
		var lejos: float = absf(p.z - centro.z - float(q[1]))
		_ok(lejos < 0.35 and absf(p.x - centro.x) < 0.4, "%-8s con el jugador a %.1f bloques cae a %.2f" % [q[0], q[1], p.z - centro.z])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")
		await _espera(0.1)
		_ok(kit.esq.get_bone_pose_position(kit._hueso_suelo).distance_to(kit._reposo_suelo) < 0.001, "  y después vuelve a su lugar")


func _comprobar_resto(ataque: float) -> void:
	var kit = raton._kit
	print("la llave suelta siempre al jugador:")
	for como in ["sola", "lo aturden", "se libra", "muere", "desaparece"]:
		_acomodar(1.3)
		await _espera(0.3)
		kit._hacer("llave")
		var agarra: float = await _hasta(2.0, func() -> bool: return kit._agarrado != null)
		await _espera(0.35)
		var fuera: float = Vector2(actor.modelo.position.x, actor.modelo.position.z).length()
		match como:
			"lo aturden":
				raton.get_node("Estados").aplicar("aturdido", 0.5, 0.0, actor.global_position)
			"se libra":
				actor.get_node("Estados").activos["aturdido"]["hasta"] = -1.0
			"muere":
				raton.recibir_golpe(int(raton.vida_max) + 1)
			"desaparece":
				raton.free()
		await _espera(1.4)
		_ok(agarra > 0.8 and fuera > 0.4 and actor.modelo.position.length() < 0.02 and actor.get_node("Estados").puede_mover(), "%s: lo hizo girar (a %.1f de su lugar) y vuelve a estar donde está" % [como, fuera])
		if como in ["muere", "desaparece"]:
			if is_instance_valid(raton):
				raton.free()
			raton = _otro()
			kit = raton._kit
			await _espera(0.2)

	print("en la embestida se le puede pegar donde está de verdad:")
	for muere in [false, true]:
		_acomodar(4.0)
		await _espera(0.4)
		kit._hacer("embestida")
		var aparte := [0.0, 0.0]
		var cuerpo_en := func() -> Vector3: return (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone("Cuerpo"))).origin
		await _hasta(1.7 if muere else 5.0, func() -> bool:
			if kit._nombre == "embestida" and kit._t > 0.3:
				aparte[0] = maxf(aparte[0], kit._plano(cuerpo_en.call() - raton.global_position).length())
				aparte[1] = maxf(aparte[1], kit._plano(raton.global_position - centro).length())
			return kit._nombre != "embestida")
		if muere:
			var donde: Vector3 = raton.global_position
			raton.recibir_golpe(int(raton.vida_max) + 1)
			await _espera(1.6)
			_ok(kit._plano(cuerpo_en.call() - donde).length() < 1.0 and raton._pivote.position.length() < 0.02, "si lo derrotan ahí, cae a %.1f bloques de su lugar, donde estaba" % kit._plano(donde - centro).length())
			raton.free()
			raton = _otro()
			kit = raton._kit
			await _espera(0.2)
		else:
			_ok(aparte[0] < 0.35 and aparte[1] > 2.6 and kit._sale == Vector3.ZERO, "va con él hasta %.1f bloques (se separan %.2f)" % [aparte[1], aparte[0]])

	print("la montaña:")
	raton.free()
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	raton = _otro()
	kit = raton._kit
	var clips := []
	var anota := func() -> void:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != raton._kit._clip):
			clips.append(raton._kit._clip)
	await _espera(12.0, func(_t: float) -> void: anota.call())
	_ok(clips.has("Idle") and clips.has("Caminar") and not clips.has("Correr") and not clips.has("Guardia") and kit._montana, "tranquilo pasea con ella: %s" % str(clips))
	clips.clear()
	actor.colocar(_piso(raton.global_position + Vector3(0, 0, 3.0)))
	await _espera(4.5, func(_t: float) -> void: anota.call())
	_ok(clips.has("Te_vio") and not kit._montana and raton._estado == "caza", "al verte la suelta y pelea sin ella: %s" % str(clips))
	clips.clear()
	actor.set("invisible", true)
	actor.colocar(_piso(centro + Vector3(0, 0, 25)))
	var calma: float = await _hasta(25.0, func() -> bool:
		anota.call()
		return kit._montana)
	await _espera(2.6, func(_t: float) -> void: anota.call())
	actor.set("invisible", false)
	_ok(calma > 0.0 and clips.has("Se_calma") and clips[-1] in ["Idle", "Pesas", "Te", "Ritual", "Trampolin", "Siesta", "Caminar"], "se le pasa, la saca del hoyo y sigue con ella: %s" % str(clips))

	print("la rabieta y la nieve:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	_acomodar(1.6)
	kit._rabio = false
	kit._pausa = 0.0
	raton.vida = raton.vida_max * 0.45
	kit._vida = raton.vida
	var v1: float = actor.vida
	var rabia: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
	await _hasta(8.0, func() -> bool: return kit._nombre != "rabieta")
	kit._pausa = 0.0
	kit._turno = 0
	var otra: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
	_ok(rabia >= 0.0 and otra < 0.0 and v1 - actor.vida > ataque * 1.5 and v1 - actor.vida < ataque * 3.2, "con menos de media vida, una sola vez; quieto quita %.1f veces su ataque" % ((v1 - actor.vida) / ataque))
	for pega in [false, true]:
		_acomodar(2.2)
		await _espera(0.2)
		kit._hacer("ventisca")
		await _espera(1.9, func(t: float) -> void:
			if pega and int(t * 5.0) != int((t - get_process_delta_time()) * 5.0):
				raton.recibir_golpe(5))
		var cubre: float = kit._reserva
		var iba_: float = raton.vida
		raton.recibir_golpe(100)
		var saco: float = iba_ - raton.vida
		if pega:
			_ok(cubre < raton.vida_max * 0.06 and saco > 60.0, "si le pegan mientras come, la nieve casi no lo cubre (%d): un golpe de 100 le saca %d" % [int(cubre), int(saco)])
		else:
			_ok(cubre > raton.vida_max * 0.14 and int(saco) == 50, "si lo dejan comer, queda cubierto por %d: un golpe de 100 le saca %d" % [int(cubre), int(saco)])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")

	print("muere:")
	_acomodar(2.0)
	await _espera(0.3)
	raton.recibir_golpe(int(raton.vida_max) * 2)
	clips.clear()
	var tarda: float = await _hasta(12.0, func() -> bool:
		anota.call()
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and tarda > 6.3 and tarda < 7.6, "%s y desaparece a los %.1f s" % [str(clips), tarda])

	raton = _otro()


func _comprobar_pelea(ataque: float) -> void:
	var kit = raton._kit
	print("pelea entera contra un jugador que se queda quieto, 120 segundos (y con menos de media vida):")
	for media in [false, true]:
		_nuevo()
		kit = raton._kit
		_acomodar(2.5)
		kit._rabio = false
		kit._pausa = 1.0
		raton._enfriamiento = 0.0
		if media:
			raton.vida = raton.vida_max * 0.45
			kit._vida = raton.vida
		var cuenta := {}
		var antes := [""]
		var peor := [0.0]
		var ventana := []
		var v0: float = actor.vida
		var vida: float = raton.vida
		await _espera(120.0, func(s: float) -> void:
			var ahora: String = kit._clip if kit._que >= kit.GOLPE else ""
			if ahora != antes[0] and ahora != "":
				cuenta[ahora] = int(cuenta.get(ahora, 0)) + 1
			if OS.get_environment("LINEA") != "" and kit._clip != _linea:
				_linea = kit._clip
				print("      %6.2f  %-20s a %.1f bloques, vida quitada %.1f, pausa %.1f, enfr %.1f" % [s, kit._clip, kit._plano(actor.global_position - raton.global_position).length(), (v0 - actor.vida) / ataque, kit._pausa, raton._enfriamiento])
			antes[0] = ahora
			ventana.append([s, actor.vida])
			while float(ventana[0][0]) < s - 10.0:
				ventana.pop_front()
			peor[0] = maxf(peor[0], (float(ventana[0][1]) - actor.vida) / ataque)
			raton.vida = vida
			kit._vida = vida
			raton.origen = raton.global_position)              # a este jugador lo empujan y no vuelve: que no lo dé por perdido
		var veces: float = (v0 - actor.vida) / ataque
		_ok(veces <= 78.0 and veces >= 48.0, "%s le quitó %.1f veces su ataque (el de antes, 75); en los peores 10 segundos, %.1f. Usó %s" % ["con media vida" if media else "tranquilo", veces, peor[0], str(cuenta)])
	await _espera(3.0)
	raton.free()
	await _espera(4.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)

	print("el Oso glacial sigue como era:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == "oso_glacial":
			raton = _otro(Vector3.ZERO, f)
			_ok(raton._kit == null and raton._escena_modelo.resource_path.contains("/oso_antiguo/") and str(f.modelo) == "oso_nieves", "%s: %s" % [f.nombre, raton._escena_modelo.resource_path])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/oso_antiguo/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
			raton.free()


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		_mirar(centro + Vector3(0, 0.9, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(float(q[6]) if q.size() > 6 else 2.0)
		if raton._kit.gestos.has(cual) or cual in ["Idle", "Caminar", "Te_vio", "sorpresa"]:
			raton._estado = "paseo"
			raton._kit._estado = "paseo"
			raton._kit._pelea = -99.0
			raton._kit._montana = true
			raton._espera = 99.0
			raton.datos = ficha.duplicate()
			raton.datos["agresivo"] = false
		await _espera(0.5)
		if raton._kit.golpes.has(cual):
			_golpe(cual)
		elif raton._kit.acciones.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre":
			raton._estado = "caza"
			actor.colocar(_piso(centro + Vector3(0, 0, 12)))
		elif raton._kit.anim.has_animation(cual) and cual not in ["Idle", "Guardia"]:
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar(centro.lerp(actor.global_position, 0.4) + Vector3(0, 0.9, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
	get_tree().quit()
