extends "res://pruebas/leon_alba.gd"
## La Ardilla bellotera en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/ardilla.tscn y darle F6.
##   1 resorterazo · 2 ráfaga · 3 coletazo · 4 rueda · 5 lluvia · 6 aleta · 7 voltereta · 8 escudo · 9 bellotazo
##   G  una gracia tras otra      0  la derrota (vuelve a aparecer sola)      P  pelea sola (sí / no)      C  calidad (0 máxima … 3 celular viejo)
##   WASD  mueve al gato (para esquivar) · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/ardilla.tscn PRUEBA=1
## Fotos: graba_godot.py fotos pruebas/ardilla.tscn 1280x720 FOTOS=/carpeta "TOMAS=resorterazo:0.9:-60:10:5:4,Roe:1.5:20:4:3"
##   (ataque o animación : segundo : giro : altura : distancia de la cámara [: distancia al jugador [: calidad]]).
## Video: graba_godot.py video pruebas/ardilla.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1   (con MUNDO=1 pasa en el bosque de verdad)

const Son := preload("res://juego3d/audio/son.gd")
const PELEA := ["resorterazo", "rafaga", "coletazo", "rueda", "lluvia", "aleta", "voltereta", "escudo"]
const A_QUE := {"resorterazo": 4.5, "rafaga": 4.0, "coletazo": 1.2, "rueda": 4.5, "lluvia": 3.0, "aleta": 4.0, "voltereta": 1.2, "escudo": 1.2}
const TODAS := ["Idle", "Vigila", "Roe", "Carino", "Rie", "Duerme", "Esconde", "Mariquita", "Despensa", "Caminar", "Correr", "Retrocede", "Te_vio", "Bellotazo",
		"Resorterazo", "Rafaga", "Coletazo", "Rueda", "Escudo", "Lluvia", "Se_esconde", "Sale", "Voltereta", "Golpe", "Golpe_fuerte", "Aturdida", "Baila", "Muerte",
		"Derrotada", "Guardia", "Aleta"]
var _cual_gracia := 0


func _id() -> String:
	return "ardilla_bellotera"


func _tonos_suelo() -> Array:
	return [Color(0.42, 0.62, 0.30), Color(0.36, 0.55, 0.26)]


## Un campamento de ardillas en el bosque de los gatos: el punto que tiene más compañeras cerca.
func _donde() -> Vector3:
	var puntos := []
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mundo/indice.json")).monstruos:
		if p.tipo == _id():
			puntos.append(Vector3(p.x, 0, p.z))
	if OS.get_environment("PUNTO") != "":
		var q := OS.get_environment("PUNTO").split(":")
		return Vector3(float(q[0]), 0, float(q[1]))
	var mejor := Vector3.ZERO
	var mas := -1
	for a in puntos:
		var n := 0
		for b in puntos:
			n += 1 if a.distance_to(b) < 14.0 else 0
		if n > mas:
			mas = n
			mejor = a
	return mejor


func _acomodar(d: float) -> void:
	var k = leon._kit
	leon._terminar_telegr()
	k._ataque = ""
	k._dejar_gracia()
	k._bel = -1.0
	k._duele = 0.0
	leon.global_position = centro
	leon.origen = centro
	leon._destino = centro
	leon._estado = "caza"
	k._estado_antes = "caza"
	leon._enfriamiento = 99.0
	leon._angulo = 0.0
	leon._modelo.rotation.y = 0.0
	leon.vida = leon.vida_max * 0.5
	k._vida_antes = leon.vida
	k._pausa = 99.0
	k._seguidos.clear()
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
		var k = leon._kit
		if not solo and leon._estado == "caza" and not k.ocupado():
			leon._enfriamiento = maxf(leon._enfriamiento, 1.0)
			k._pausa = 9.0
		_mirar((leon.global_position + actor.global_position) * 0.5 + Vector3(0, 0.7, 0), ang, alt, dist * 0.5)
		letrero.text = "Ardilla bellotera · vida %d %% · calidad %d (%s) · %s\n1 resorterazo  2 ráfaga  3 coletazo  4 rueda  5 lluvia  6 aleta  7 voltereta  8 escudo  9 bellotazo  G gracias  0 derrota\nP pelea sola: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * leon.vida / leon.vida_max), calidad, k._piel, k._ataque if k._ataque != "" else (k._gracia if k._gracia != "" else leon._estado), "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and is_instance_valid(leon) and leon._estado != "ko":
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < 8:
			leon._estado = "caza"
			leon._kit._estado_antes = "caza"
			leon._kit._empezar(PELEA[k])
			return
		match ev.keycode:
			KEY_9:
				leon._estado = "caza"
				leon._kit._estado_antes = "caza"
				leon._atacar()
				return
			KEY_G:
				var lista: Array = leon._kit.GRACIAS.keys()
				leon._estado = "paseo"
				leon._kit._dejar_gracia()
				leon._kit._empezar_gracia(lista[_cual_gracia % lista.size()])
				_cual_gracia += 1
				return
			KEY_P:
				solo = not solo
				leon._estado = "caza"
				leon._kit._pausa = 0.5
				return
	super._unhandled_input(ev)


# ------------------------------------------------------------------ comprobación

## Corre un ataque de punta a punta. esquiva: "" quieto · "lado" / "atras" = camina desde que ve la señal, como un jugador.
func _correr(cual: String, d: float, esquiva := "", reaccion := 0.4) -> Dictionary:
	_acomodar(d)
	for k in 8:
		await get_tree().process_frame
	var kit = leon._kit
	var vida0: float = actor.vida
	var pudo: bool = kit._empezar(cual)
	var avisa := {"resorterazo": 0.45, "rafaga": 1.0, "coletazo": 0.0, "rueda": 0.0, "lluvia": 0.38, "aleta": 1.2, "voltereta": 1.4, "escudo": 0.0}
	var t := 0.0
	var golpes := []
	var estados := {}
	var ultima: float = actor.vida
	while (kit.ocupado() or t < 1.0) and t < 9.0:
		actor.entrada = Vector2.ZERO
		if esquiva != "" and t > float(avisa[cual]) + reaccion:
			_andar(Vector3.RIGHT if esquiva == "lado" else Vector3.BACK)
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
	for k in 40:
		await get_tree().process_frame
		kit._pausa = 9.0
		leon._enfriamiento = 9.0
		if actor.vida < ultima:
			golpes.append([-1.0, int(ultima - actor.vida)])
			ultima = actor.vida
	return {"pudo": pudo, "dur": t, "danio": vida0 - actor.vida, "golpes": golpes, "estados": estados.keys()}


func _espera_cuadros(n: int) -> void:
	for k in n:
		await get_tree().process_frame


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.8, 0), 0.0, 0.5, 6.0)
	await get_tree().process_frame
	var kit = leon._kit
	_ok(kit != null and kit.anim != null and kit.esq != null, "tiene su script, su esqueleto (%d huesos) y sus animaciones (%d)" % [
			kit.esq.get_bone_count(), kit.anim.get_animation_list().size()])
	for c in TODAS:
		if not kit.anim.has_animation(c):
			_ok(false, "falta la animación " + c)
	for c in ["Idle", "Duerme", "Caminar", "Correr", "Retrocede", "Aturdida", "Derrotada", "Guardia", "Aleta"]:
		if kit.anim.get_animation(c).loop_mode == Animation.LOOP_NONE:
			_ok(false, "no es bucle: " + c)
	for c in kit.CLIPS.values() + kit.GRACIAS.keys():
		if c not in ["Retrocede"] and not ResourceLoader.exists(kit.VOZ % str(c).to_lower()):
			_ok(false, "falta el sonido de " + str(c))
	print("en calma, cada gracia de punta a punta:")
	kit._descanso = 99.0
	kit._desconfia = 99.0
	actor.colocar(_piso(centro + Vector3(0, 0, 12)))
	for g in kit.GRACIAS:
		if g == "Duerme":
			continue
		kit._empezar_gracia(g)
		var tg := 0.0
		var clip := ""
		while kit._gracia != "" and tg < 12.0:
			await get_tree().process_frame
			tg += get_process_delta_time()
			clip = kit.anim.current_animation if clip == "" else clip
			kit._desconfia = 99.0
		_ok(clip == g and tg < float(kit.GRACIAS[g][0]) * 1.12 + 0.2 and tg > float(kit.GRACIAS[g][0]) * 0.88 and leon._estado == "paseo", "%-10s %.1f s" % [g, tg])
	await _espera_cuadros(12)
	var suelto := []
	for n in kit.esq.get_bone_count():
		var nb: String = kit.esq.get_bone_name(n)
		if nb.begins_with("Fx") and kit.esq.get_bone_pose_scale(n).x > 0.02:
			suelto.append(nb)
	_ok(suelto.is_empty(), "después de las gracias no queda ningún efecto pegado %s" % str(suelto))
	for q in [["Muerte", "Derrotada", 3.3], ["Resorterazo", "Guardia", 1.6], ["Vigila", "Idle", 3.6]]:      # en la mezcla no se cuela la pose de reposo
		kit.set_process(false)
		kit._poner(q[0], 0.0)
		kit.anim.speed_scale = 1.0
		kit.anim.advance(q[2])
		var cue: int = kit._hueso["Cuerpo"]
		var g0: Quaternion = kit.esq.get_bone_pose_rotation(cue)
		var h0: float = kit.esq.get_bone_global_pose(kit._hueso["Cabeza"]).origin.y
		kit._poner(q[1], 0.12)
		var peor := 0.0
		var g1 := g0
		for i in 10:
			kit._animar(1.0 / 30.0)
			g1 = kit.esq.get_bone_pose_rotation(cue)
			peor = maxf(peor, absf(kit.esq.get_bone_global_pose(kit._hueso["Cabeza"]).origin.y - h0))
		_ok(peor < 0.12, "de %s a %s pasa sin saltos (la cabeza se mueve %.2f)" % [q[0], q[1], peor])
		kit.set_process(true)
	kit._poner("Idle", 0.0)
	print("reacciona al jugador:")
	kit._empezar_gracia("Duerme")
	await _espera_cuadros(40)
	_ok(kit._gracia == "Duerme", "duerme mientras no hay nadie cerca")
	actor.colocar(_piso(centro + Vector3(0, 0, 1.8)))
	await _espera_cuadros(24)
	_ok(kit._gracia == "Te_vio", "si te le acercas dormida, salta del susto (%s)" % kit._gracia)
	while kit._gracia != "":
		await get_tree().process_frame
	kit._desconfia = 0.0
	await _espera_cuadros(3)
	_ok(kit._gracia in ["Vigila", "Retrocede", "Se_esconde", "Te_vio"], "si te le arrimas despierta, desconfía (%s)" % kit._gracia)
	kit._dejar_gracia()
	kit._desconfia = 99.0
	leon._espera = 99.0
	leon._modelo.rotation.y = 0.0
	actor.colocar(_piso(leon.global_position + Vector3(2.4, 0, 2.4)))
	await _espera_cuadros(45)
	_ok(kit._atenta > 0.8 and kit._yaw > 0.4, "te sigue con la mirada (atención %.2f, giro %.0f°)" % [kit._atenta, rad_to_deg(kit._yaw)])
	print("cada ataque, con el jugador quieto:")
	for a in PELEA:
		var r: Dictionary = await _correr(a, float(A_QUE[a]))
		var golpes := []
		for g in r.golpes:
			golpes.append("%.2f s −%.2f" % [g[0], g[1] / ataque])
		_ok(r.pudo and r.danio > 0.0 and r.danio < ataque * 2.4 and r.dur < 7.0, "%-11s dura %.2f s · quita %.2f veces su ataque · %s · deja: %s" % [a, r.dur, r.danio / ataque, ", ".join(golpes), ", ".join(r.estados)])
	print("los mismos, si el jugador se corre caminando apenas ve la señal:")
	for a in [["resorterazo", "lado"], ["rafaga", "lado"], ["coletazo", "atras"], ["rueda", "lado"], ["lluvia", "atras"], ["aleta", "lado"]]:
		var r: Dictionary = await _correr(a[0], float(A_QUE[a[0]]), a[1])
		_ok(r.danio <= ataque * (0.75 if a[0] in ["rafaga", "lluvia"] else 0.01), "%-11s hacia %-5s quita %.2f %s" % [a[0], a[1], r.danio / ataque, str(r.golpes)])
	print("bellotazo:")
	for esquiva in [false, true]:
		_acomodar(1.15)
		await _espera_cuadros(6)
		leon._enfriamiento = 0.0
		var v0: float = actor.vida
		var clips := {}
		for i in 60:
			actor.entrada = Vector2.ZERO
			if esquiva and i > 8:
				_andar(Vector3.BACK)
			await get_tree().process_frame
			clips[leon._kit.anim.current_animation] = true
			leon._enfriamiento = maxf(leon._enfriamiento, 0.5) if i > 2 else leon._enfriamiento
			kit._pausa = 9.0
		var quito: float = (v0 - actor.vida) / ataque
		_ok(clips.has("Bellotazo") and (quito == 0.0 if esquiva else quito > 0.5), "%s: quita %.2f · %s" % ["si se aleja" if esquiva else "quieto", quito, str(clips.keys())])
	print("le pegan:")
	_nuevo_leon()
	kit = leon._kit
	await _espera_cuadros(4)
	kit._dejar_gracia()
	actor.colocar(_piso(centro + Vector3(0, 0, 1.4)))
	leon.recibir_golpe(20)
	await _espera_cuadros(3)
	_ok(kit._ataque == "susto" and leon._estado == "caza", "el primer golpe la asusta y la enoja (%s)" % kit._ataque)
	while kit._ataque != "":
		await get_tree().process_frame
	kit._pausa = 9.0
	leon._enfriamiento = 9.0
	leon.recibir_golpe(20)
	await _espera_cuadros(3)
	_ok(kit._duele > 0.0 and kit.anim.current_animation == "Golpe", "un golpe normal: se queja (%s)" % kit.anim.current_animation)
	await _espera_cuadros(30)
	kit._pausa = 9.0
	leon._enfriamiento = 9.0
	leon.recibir_golpe(int(leon.vida_max * 0.34))
	await _espera_cuadros(3)
	_ok(kit._ataque == "caida", "un golpe fuerte: sale volando (%s)" % kit._ataque)
	while kit._ataque != "":
		await get_tree().process_frame
	leon.vida = leon.vida_max
	kit._vida_antes = leon.vida
	kit._pausa = 99.0
	leon._enfriamiento = 99.0
	kit._empezar("escudo")
	await _espera_cuadros(16)
	var va: float = leon.vida
	leon.recibir_golpe(100)
	_ok(va - leon.vida < 40.0, "tapada con la cola recibe menos (−%d de 100)" % int(va - leon.vida))
	print("la frenan:")
	for q in [["resorterazo", 0.5, "aturdido"], ["rueda", 0.9, "congelado"], ["lluvia", 0.5, "petrificado"], ["rafaga", 1.0, "derribado"]]:
		_acomodar(float(A_QUE[q[0]]))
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
		var seguia: bool = kit._ataque == q[0]
		e.aplicar(q[2], 0.9, 0.0, actor.global_position)
		await _espera_cuadros(12)
		var hace: String = kit.anim.current_animation
		var paro: bool = kit._ataque != q[0]
		var tumbada: float = absf(leon._modelo.rotation.z)
		for k in 70:
			await get_tree().process_frame
			leon._enfriamiento = 9.0
			kit._pausa = 9.0
		var espera_clip := {"aturdido": ["Aturdida"], "congelado": [hace], "petrificado": [hace], "derribado": ["Golpe_fuerte"]}
		_ok(seguia and paro and hace in espera_clip[q[2]] and tumbada < 0.05 and kit._ataque == "" and not kit._estatua and kit.anim.current_animation == "Guardia",
				"%s en %s: %s y después vuelve a %s" % [q[2], q[0], hace, kit.anim.current_animation])
		e.free()
		leon.puede_mover_estados = true
		leon.puede_atacar_estados = true
	print("le pegan a la cola cuando viene bajo tierra:")
	_acomodar(6.0)
	await _espera_cuadros(3)
	kit._empezar("aleta")
	while kit._fase != "nada":
		await get_tree().process_frame
	await _espera_cuadros(8)
	leon.recibir_golpe(15)
	await _espera_cuadros(2)
	_ok(kit._fase == "sale", "sale antes de tiempo (%s)" % kit._fase)
	while kit._ataque != "":
		await get_tree().process_frame
	print("pelea sola un minuto y medio contra un jugador que da vueltas:")
	_nuevo_leon()
	kit = leon._kit
	await _espera_cuadros(4)
	leon.recibir_golpe(10)
	actor.colocar(_piso(centro + Vector3(0, 0, 3.0)))
	var cuenta := {}
	var antes := ""
	var quieto := 0.0
	var peor := 0.0
	var lejos := 0.0
	var salto_max := 0.0
	var previa: Vector3 = leon.global_position
	var clips := {}
	var v1: float = actor.vida
	for i in 2700:
		if i == 500:
			leon.vida = leon.vida_max * 0.5
			kit._vida_antes = leon.vida
		if int(i / 40) % 3 == 0:
			var hacia: Vector3 = leon.global_position - actor.global_position
			hacia.y = 0.0
			_andar(hacia.normalized().rotated(Vector3.UP, 1.2) * (1.0 if hacia.length() > 2.4 else -1.0))
		else:
			actor.entrada = Vector2.ZERO
		await get_tree().process_frame
		var c: String = kit._ataque if kit._ataque != "" else ("bellotazo" if kit._bel >= 0.0 else "")
		if c != antes and c != "":
			cuenta[c] = int(cuenta.get(c, 0)) + 1
		antes = c
		clips[kit.anim.current_animation] = float(clips.get(kit.anim.current_animation, 0.0)) + get_process_delta_time()
		quieto = 0.0 if c != "" or kit._gracia != "" else quieto + get_process_delta_time()
		peor = maxf(peor, quieto)
		lejos = maxf(lejos, Vector2(leon.global_position.x - centro.x, leon.global_position.z - centro.z).length())
		salto_max = maxf(salto_max, (leon.global_position - previa).length() / maxf(get_process_delta_time(), 0.001))
		previa = leon.global_position
	_ok(cuenta.size() >= 7, "usó %s" % str(cuenta))
	_ok(peor < 6.0, "lo más que estuvo sin hacer nada: %.1f s" % peor)
	_ok(lejos < 17.5 and salto_max < float(ficha.impulso), "no se fue más allá de %.1f bloques ni se teletransportó (máx %.1f bloques/s)" % [lejos, salto_max])
	print("         le quitó al jugador %.1f veces su ataque por minuto" % ((v1 - actor.vida) / ataque / 1.5))
	print("         segundos en cada animación: ", clips)
	print("le gana al jugador:")
	_nuevo_leon()
	kit = leon._kit
	await _espera_cuadros(4)
	leon.recibir_golpe(10)
	while kit._ataque != "":
		await get_tree().process_frame
	kit._pausa = 9.0
	leon._enfriamiento = 9.0
	var vecina := _otra(Vector3(1.5, 0, 0), 0.0)
	await _espera_cuadros(12)
	actor.ko = true
	await _espera_cuadros(6)
	_ok(kit._gracia == "Baila" and vecina._kit._gracia == "Baila", "baila (%s) y la de al lado también (%s)" % [kit._gracia, vecina._kit._gracia])
	var otra_mas := _otra(Vector3(-1.5, 0, 0), 0.0)            # una tercera que venía peleando y se entera un poco después
	await _espera_cuadros(20)
	otra_mas._kit._festejar(true)
	await _espera_cuadros(60)
	var corridas := []
	var suenan := 0
	for k in [kit, vecina._kit, otra_mas._kit]:
		corridas.append(k.anim.current_animation_position)
		suenan += 1 if not k._muda else 0
	_ok(corridas.max() - corridas.min() < 0.08 and suenan == 1, "las tres al mismo compás (%s) y con una sola música (%d)" % [str(corridas), suenan])
	actor.ko = false
	_sin_otras()
	print("pasa cerca el Ratón ladrón:")
	_nuevo_leon()
	kit = leon._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 12.0)))
	leon._espera = 99.0
	kit._dejar_gracia()
	kit._desconfia = 99.0
	kit._descanso = 99.0
	var raton := _criatura("raton_ladron", Vector3(-3.0, 0, 0.5), 1.5)
	var vio := ""
	for i in 90:
		await get_tree().process_frame
		if vio == "" and kit._objetivo != null:
			vio = kit._gracia
	var al_raton: Vector3 = raton.global_position - leon.global_position
	var falta := absf(wrapf(atan2(al_raton.x, al_raton.z) - leon._modelo.rotation.y, -PI, PI))
	_ok(vio != "" and (falta < 0.6 or vio == "Se_esconde"), "lo ve (%s) y se da vuelta hacia él (le faltan %.1f°)" % [vio, rad_to_deg(falta)])
	raton.free()
	await _espera_cuadros(200)
	_ok(kit._objetivo == null or not is_instance_valid(kit._objetivo) or kit._gracia != "", "si el ratón desaparece, sigue con lo suyo (%s)" % kit._gracia)
	print("como la ven los demás jugadores (réplica):")
	_nuevo_leon()
	kit = leon._kit
	await _espera_cuadros(4)
	kit._dejar_gracia()
	leon.replica = true
	var vistos := {}
	for i in 150:
		leon.destino_red = centro + Vector3(0, 0, minf(i * 0.10, 8.0))
		await get_tree().process_frame
		vistos[kit.anim.current_animation] = true
	_ok(vistos.has("Correr") or vistos.has("Caminar"), "camina con sus animaciones: %s" % str(vistos.keys()))
	leon.replica = false
	print("calidades y distancias:")
	for q in [[0, 5.0, "Piel"], [0, 12.0, "PielMedia"], [0, 25.0, "PielBaja"], [2, 5.0, "PielMedia"], [3, 5.0, "PielBaja"], [1, 5.0, "Piel"]]:
		_mirar(leon.global_position, 0.0, 0.3, float(q[1]))
		await get_tree().process_frame
		leon.poner_calidad(q[0])
		await _espera_cuadros(3)
		var ve := []
		for mi in leon._modelo.find_children("Piel*", "MeshInstance3D", true, false):
			if mi.visible:
				ve.append(str(mi.name))
		_ok(ve == [q[2]], "calidad %d a %d bloques: se ve %s" % [q[0], int(q[1]), str(ve)])
	_mirar(centro + Vector3(0, 0.8, 0), 0.0, 0.5, 6.0)
	print("la derrotan en medio de un ataque:")
	_acomodar(3.0)
	leon._kit._empezar("resorterazo")
	await _espera_cuadros(20)
	leon.recibir_golpe(int(leon.vida_max) + 1)
	var mat: ShaderMaterial = leon._mat
	var disuelve := 0.0
	var t := 0.0
	var ultimo_clip := ""
	while is_instance_valid(leon) and t < 9.0:
		ultimo_clip = leon._kit.anim.current_animation
		await get_tree().process_frame
		t += get_process_delta_time()
		var d = mat.get_shader_parameter("disuelve")
		disuelve = maxf(disuelve, float(d) if d != null else 0.0)
	_ok(not is_instance_valid(leon) and t > 5.0 and t < 7.0 and ultimo_clip == "Derrotada", "cae, saca la bandera, se deshace y desaparece a los %.1f s (%s)" % [t, ultimo_clip])
	_ok(disuelve > 0.97, "se deshace entera (%.2f)" % disuelve)
	await get_tree().create_timer(2.0).timeout
	var sobran := []
	for n in arena.get_children():
		if n is CPUParticles3D or n is Kit.Animado or n is MeshInstance3D and n.get("duena") != null:
			sobran.append(str(n))
	_ok(sobran.is_empty(), "no quedan efectos ni bellotas sueltas %s" % str(sobran))
	print("OK Ardilla bellotera" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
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
		_acomodar(float(q[5]) if q.size() > 5 and q[5] != "" else float(A_QUE.get(cual, 9.0)))
		var k = leon._kit
		var pelea := PELEA.has(cual) or cual == "bellotazo"
		var foco: Vector3 = (leon.global_position + actor.global_position) * 0.5 + Vector3(0, 0.75, 0) if pelea else leon.global_position + Vector3(0, 0.62, 0)
		_mirar(foco, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await _espera_cuadros(20)
		if PELEA.has(cual):
			k._empezar(cual)
		elif cual == "bellotazo":
			leon._enfriamiento = 0.0
		elif cual == "Muerte":
			leon.recibir_golpe(int(leon.vida_max) + 1)
		else:
			leon._estado = "paseo"
			k._estado_antes = "paseo"
			k._desconfia = 99.0
			k._descanso = 99.0
			if k.GRACIAS.has(cual):
				k._empezar_gracia(cual, 0.0)
		var t := 0.0
		while t < float(q[1]) - 0.001:
			await get_tree().process_frame
			t += get_process_delta_time()
		await ultimo.listo
		if is_instance_valid(leon) and not pelea:
			foco = leon.global_position + Vector3(0, 0.62, 0)
		_mirar(foco, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1


# ------------------------------------------------------------------ película

var otras: Array[Node3D] = []

## Otra ardilla para la escena, a tantos bloques del centro.
func _otra(p: Vector3, giro: float) -> Node3D:
	var o := Monstruo.new()
	arena.add_child(o)
	o.mundo = arena
	o.jugador = actor
	o.capa = control
	o.preparar(ficha, _piso(centro + p))
	o._angulo = giro
	o._modelo.rotation.y = giro
	o._espera = 99.0
	o._kit._dejar_gracia()
	o._kit._descanso = 99.0
	o._kit._desconfia = 99.0
	otras.append(o)
	return o


## Otro monstruo cualquiera para la escena.
func _criatura(id: String, p: Vector3, giro: float) -> Node3D:
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == id:
			var o := Monstruo.new()
			arena.add_child(o)
			o.mundo = arena
			o.jugador = actor
			o.capa = control
			o.preparar(f, _piso(centro + p))
			o._angulo = giro
			o._modelo.rotation.y = giro
			o._espera = 99.0
			return o
	return null


func _sin_otras() -> void:
	for o in otras:
		if is_instance_valid(o):
			o.free()
	otras.clear()


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	if OS.get_environment("CLAROS") != "":                   # vista desde arriba de varios puntos, para elegir dónde filmar
		var k := 0
		for q in OS.get_environment("CLAROS").split(","):
			var v: PackedStringArray = q.split(":")
			var c := Vector3(float(v[0]), 0, float(v[1]))
			arena.preparar(arena.celda_de(c))
			while not arena._pendientes.is_empty():
				arena._armar_trozo(arena._pendientes.pop_front())
			c = _piso(c)
			var peor := 0.0
			for x in range(-5, 6):
				for z in range(-5, 6):
					peor = maxf(peor, absf(_piso(c + Vector3(x, 0, z)).y - c.y))
			print("claro %d %s desnivel %.1f" % [k, q, peor])
			_mirar(c + Vector3(0, 0, 0), 0.0, 0.95, 17.0)
			await _espera_cuadros(3)
			await _sacar("%s/c_%02d.jpg" % [guion, k])
			k += 1
		return
	if OS.get_environment("EXPLORA") != "":
		for h in [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0]:
			var fila := []
			for x in [-6.0, -4.0, -2.0, 0.0, 2.0, 4.0, 6.0]:
				fila.append(snappedf(_piso(centro + Vector3(x, 0, h)).y - centro.y, 0.1))
			print("z %.0f: " % h, fila)
		leon._espera = 99.0
		leon._kit._dejar_gracia()
		leon._kit._desconfia = 99.0
		leon._kit._empezar_gracia("Roe")
		_otra(Vector3(1.6, 0, -0.6), 0.3)._kit._empezar_gracia("Carino")
		_otra(Vector3(-1.7, 0, -0.4), -0.2)._kit._empezar_gracia("Vigila")
		for k in 4:
			var g := PI * 0.5 * k
			actor.colocar(_piso(centro + Vector3(sin(g), 0, cos(g)) * 3.4))
			actor._angulo = g + PI
			actor.modelo.rotation.y = g + PI
			_desde_el_jugador()
			for i in 14:
				await get_tree().process_frame
			_desde_el_jugador()
			await ultimo.listo
			await _sacar("%s/x_%d.jpg" % [guion, k])
		return
	rotulo.add_theme_font_size_override("font_size", 46)
	rotulo.add_theme_constant_override("outline_size", 14)
	rotulo.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	rotulo.add_theme_color_override("font_color", Color(1.0, 0.93, 0.78))
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 40)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	capa.add_child(rotulo)
	suave = 1.2
	await _espera_cuadros(3)
	await _escenas()


## Pone al gato a `d` bloques en la dirección `g` (grados, 0 = hacia +z) y mirando al centro (o a `hacia`).
func _gato(g: float, d: float, hacia := Vector3.INF) -> void:
	var p := centro + Vector3(sin(deg_to_rad(g)), 0, cos(deg_to_rad(g))) * d
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(p))
	var v := (centro if hacia == Vector3.INF else hacia) - p
	actor._angulo = atan2(v.x, v.z)
	actor.modelo.rotation.y = actor._angulo
	Estados.de(actor).quitar_malos()


## Corte: la ardilla en `p` mirando a `giro`, en calma o peleando.
func _escena(texto: String, p: Vector3, giro: float, pelea := false) -> void:
	_nuevo_leon()
	var k = leon._kit
	k._dejar_gracia()
	leon.global_position = _piso(centro + p)
	leon.origen = leon.global_position
	leon._destino = leon.global_position
	leon._espera = 99.0
	leon._angulo = deg_to_rad(giro)
	leon._modelo.rotation.y = leon._angulo
	leon._enfriamiento = 99.0
	leon._estado = "caza" if pelea else "paseo"
	k._estado_antes = leon._estado
	k._pausa = 99.0
	k._descanso = 99.0
	k._desconfia = 99.0
	k._antes = leon.global_position
	k._tono = 1.0
	k._poner("Guardia" if pelea else "Idle", 0.0)
	rotulo.text = texto


## La cámara fija mira a un punto (medido desde el centro) y se va corriendo despacio.
var fija := {}

func _camara(foco: Vector3, giro: float, altura: float, d: float, giro2 := INF, d2 := INF) -> void:
	_desde_el_jugador(false)
	fija = {"foco": foco, "g": giro, "g2": giro if giro2 == INF else giro2, "alt": altura, "d": d, "d2": d if d2 == INF else d2}


## Pegada al hombro del gato: él queda de borde y ella se ve grande. lado > 0 = por el hombro derecho.
func _sobre_hombro(lado := 1.2, atras := 0.55, alto := 1.3, ancho := 36.0) -> void:
	_desde_el_jugador(false)
	fija = {"lado": lado, "atras": atras, "alto": alto, "fov": ancho}


func _seguir(dt: float, _corte_ := false) -> void:
	if fija.is_empty():
		return
	cam.fov = float(fija.get("fov", 50.0))
	if fija.has("lado"):
		var d: Vector3 = leon.global_position - actor.global_position
		d.y = 0.0
		d = d.normalized()
		var der := Vector3(-d.z, 0, d.x)
		var ve_a: Vector3 = leon.global_position + Vector3(0, 0.66, 0) - der * 0.30 * signf(fija.lado)
		fija["foco"] = ve_a if not fija.has("foco") else (fija.foco as Vector3).lerp(ve_a, 1.0 - exp(-7.0 * dt))
		cam.position = actor.global_position + der * float(fija.lado) - d * float(fija.atras) + Vector3(0, float(fija.alto), 0)
		cam.look_at(fija.foco)
		return
	var f := clampf(_t_escena / maxf(0.1, _dura_escena), 0.0, 1.0)
	f = f * f * (3.0 - 2.0 * f)
	_mirar(centro + Vector3(fija.foco), deg_to_rad(lerpf(fija.g, fija.g2, f)), deg_to_rad(fija.alt), lerpf(fija.d, fija.d2, f))


var _t_escena := 0.0
var _dura_escena := 1.0

func _toma_de(s: float, hacer := Callable()) -> void:
	_dura_escena = s
	_t_escena = 0.0
	_seguir(0.0, true)                                       # la cámara ya en su lugar: si no, sale un cuadro con la de la toma anterior
	await _rodar(s, func(t: float) -> void:
		_t_escena = t
		if hacer.is_valid():
			hacer.call(t))


## Desde la cámara de verdad del juego, atrás del gato y mirando hacia donde mira él.
func _al_hombro(d := 2.0) -> void:
	fija = {}
	_desde_el_jugador()
	hombro.mirar_giro = actor._angulo + PI
	hombro.mirar_incl = hombro.INCL_DETRAS
	hombro.dist_detras = d
	hombro._seguir_detras(1.0)


## Para que aguante los golpes de la escena sin morirse (y que la barra se vea casi llena).
func _aguanta(o: Node3D) -> void:
	o.vida_max = 9000.0
	o.vida = 9000.0
	o._kit._vida_antes = 9000.0
	if o._barra != null:
		o._barra.max_value = 9000.0
		o._barra.value = 9000.0


func _escenas() -> void:
	Son.zona("bosque")
	# así viven: cada una en lo suyo
	_escena("Ardilla bellotera · Nv 3\nAsí viven en el bosque", Vector3(0.1, 0, 0.6), 20.0)
	leon._kit._empezar_gracia("Roe", 0.0)
	leon._kit._tg = 0.7
	leon._kit.anim.seek(0.7, true)
	_otra(Vector3(-1.5, 0, -0.5), 0.75)._kit._empezar_gracia("Carino", 0.0)
	_otra(Vector3(1.75, 0, -0.35), -0.25)._kit._empezar_gracia("Mariquita", 0.0)
	var anda := _otra(Vector3(-3.4, 0, -1.5), 1.5)
	anda._espera = 0.0
	anda._destino = _piso(centro + Vector3(4.0, 0, -1.5))
	_gato(0.0, 14.0)
	_camara(Vector3(0.1, 0.62, 0), 34.0, 9.0, 4.9, 12.0, 3.7)
	await _toma_de(4.8)
	_sin_otras()
	# te sigue con la mirada: el gato le da vuelta alrededor
	_escena("Te sigue con la mirada", Vector3(0, 0, 0), 0.0)
	_gato(-52.0, 2.5)
	leon._kit.anim.seek(3.15, true)
	leon._kit._atenta = 1.0
	leon._kit._yaw = -0.8
	_sobre_hombro()
	await _toma_de(3.35, func(t: float) -> void:
		leon._kit._desconfia = 99.0
		var v: Vector3 = actor.global_position - leon.global_position
		v.y = 0.0
		var r := v.length()
		_andar((v.normalized().rotated(Vector3.UP, PI * 0.5) + v.normalized() * (2.5 - r) * 2.0).normalized() * (0.66 if t > 0.35 and t < 2.75 else 0.0))
		actor._angulo = atan2(-v.x, -v.z)
		actor.modelo.rotation.y = actor._angulo)
	# desconfía y se esconde... casi
	_escena("Si te acercas mucho, se esconde... casi", Vector3(0.95, 0, 0.1), -14.0)
	_gato(-4.0, 3.5, centro + Vector3(-0.35, 0, 0))
	_al_hombro(1.9)
	await _toma_de(5.9, func(t: float) -> void:
		var k = leon._kit
		k._desconfia = 99.0
		_andar(-hombro.global_basis.z * (1.0 if (t > 0.2 and t < 0.72) or (t > 2.4 and t < 2.55) else 0.0))
		if t > 0.85 and k._gracia == "" and t < 1.4:
			k._empezar_gracia("Se_esconde", 0.1, ["Sale"]))
	# el Ratón ladrón pasa por ahí
	_escena("Si pasa el Ratón ladrón, cuida su bellota", Vector3(0.25, 0, -0.55), 5.0)
	leon._kit._empezar_gracia("Carino", 0.0)
	leon._kit._tg = 0.6
	leon._kit.anim.seek(0.6, true)
	var raton := _criatura("raton_ladron", Vector3(-3.0, 0, 0.40), 1.5)
	raton._espera = 0.0
	raton._destino = _piso(centro + Vector3(4.6, 0, 0.40))
	_gato(180.0, 14.0)
	_camara(Vector3(0.05, 0.60, -0.1), -8.0, 15.0, 3.3, 10.0, 2.9)
	var avisado := [false]
	await _toma_de(4.7, func(t: float) -> void:
		var k = leon._kit
		k._desconfia = 99.0
		k._t_ladron = 99.0
		if t > 1.2 and not avisado[0]:
			avisado[0] = true
			k._dejar_gracia()
			k._objetivo = raton
			k._empezar_gracia("Te_vio", 0.06, ["Vigila"], true))
	raton.free()
	# durmiendo
	_escena("Está durmiendo: despacito...", Vector3(0, 0, 0.4), 25.0)
	leon._kit._empezar_gracia("Duerme", 0.0)
	leon._kit._tg = 1.2
	leon._kit.anim.seek(1.2, true)
	_gato(-50.0, 4.4, centro + Vector3(0, 0, 0.4))
	_camara(Vector3(-0.35, 0.62, 0.5), 44.0, 7.0, 4.0, 30.0, 3.5)
	await _toma_de(4.4, func(t: float) -> void:
		var v: Vector3 = leon.global_position - actor.global_position
		v.y = 0.0
		_andar(v.normalized() * (0.75 if t > 0.1 and t < 1.35 else 0.0)))
	# le pegas a una y saltan todas
	_escena("Si le pegas a una, se asustan todas", Vector3(0, 0, 0), -90.0)
	_aguanta(leon)
	leon._kit._empezar_gracia("Despensa", 0.0)
	_otra(Vector3(1.6, 0, -1.1), -0.3)._kit._empezar_gracia("Roe", 0.0)
	_otra(Vector3(2.4, 0, 0.7), -1.2)._kit._empezar_gracia("Vigila", 0.0)
	_gato(-90.0, 1.35)
	_camara(Vector3(0.6, 0.72, 0), 12.0, 9.0, 4.6, 4.0, 4.2)
	var ya := [false, false]
	await _toma_de(2.7, func(t: float) -> void:
		actor.entrada = Vector2.ZERO
		leon._kit._pausa = 99.0
		leon._enfriamiento = 99.0
		if t > 0.7 and not ya[0]:
			ya[0] = true
			actor.atacar()
		if t > 0.8 and not ya[1]:
			ya[1] = true
			for o in otras:
				o._kit._desconfia = 0.0
				o._kit._dejar_gracia()
				o._kit._susto_en = randf_range(0.10, 0.30))
	_sin_otras()
	# resortera, por encima del hombro del gato
	_escena("Resorterazo", Vector3(0, 0, -1.2), 0.0, true)
	_gato(0.0, 1.7)
	_sobre_hombro()
	leon._kit._empezar("resorterazo")
	await _toma_de(4.0, func(_t: float) -> void:
		var k = leon._kit
		actor.entrada = Vector2.ZERO
		k._pausa = 99.0
		leon._enfriamiento = 99.0
		if k._ataque == "" and k._gracia == "" and k._ultima_gracia != "Rie":
			k._empezar_gracia("Rie", 0.12, [], true))
	# cachetes: se los llena de cerca y los escupe vistos por el jugador
	_escena("Ráfaga de cachetes", Vector3(0.95, 0, 0.1), -14.0, true)
	_gato(-2.0, 2.7, centro + Vector3(-0.2, 0, -4))
	_sobre_hombro(1.2, 0.35, 1.15, 34.0)
	leon._kit._empezar("rafaga")
	await _toma_de(1.35, func(_t: float) -> void:
		actor.entrada = Vector2.ZERO
		leon._kit._pausa = 99.0)
	_gato(-2.0, 2.7, centro + Vector3(-0.2, 0, -4))
	_al_hombro(2.0)
	await _toma_de(1.6, func(t: float) -> void:
		leon._kit._pausa = 99.0
		_andar(-hombro.global_basis.x * (1.0 if t > 0.12 and t < 1.0 else 0.0)))
	# martillazo
	_escena("Bellotazo", Vector3(0, 0, 0), 0.0, true)
	_gato(0.0, 1.15)
	_camara(Vector3(0, 0.8, 0.55), -66.0, 7.0, 4.4, -58.0, 4.0)
	leon._enfriamiento = 0.25
	await _toma_de(1.9, func(t: float) -> void:
		actor.entrada = Vector2.ZERO
		leon._kit._pausa = 99.0
		if t > 0.5:
			leon._enfriamiento = 9.0)
	# barrida
	_escena("Coletazo, si la atacas por atrás", Vector3(0, 0, 0), 0.0, true)
	_gato(200.0, 1.25)
	_camara(Vector3(0, 0.6, -0.4), 92.0, 20.0, 4.7, 74.0, 4.3)
	leon._kit._empezar("coletazo")
	await _toma_de(1.9, func(_t: float) -> void:
		actor.entrada = Vector2.ZERO
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0)
	# se tapa
	_escena("Si le pegas seguido, se tapa con la cola", Vector3(0, 0, 0), 0.0, true)
	_aguanta(leon)
	_gato(0.0, 1.35)
	_camara(Vector3(0, 0.8, 0.7), 66.0, 8.0, 4.1, 56.0, 5.0)
	leon._kit._empezar("escudo")
	await _toma_de(2.8, func(t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		actor.entrada = Vector2.ZERO
		if t > 0.25 and t < 1.7:
			actor.atacar())
	# para atrás, disparando
	_escena("Voltereta", Vector3(0, 0, 0.9), 0.0, true)
	_gato(0.0, 2.1)
	_camara(Vector3(0, 0.75, 0.1), 74.0, 8.0, 4.6, 62.0, 4.2)
	leon._kit._empezar("voltereta")
	await _toma_de(2.7, func(_t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		actor.entrada = Vector2.ZERO)
	# rueda
	_escena("Rueda como bellota", Vector3(0, 0, -1.6), 0.0, true)
	_gato(0.0, 2.6)
	_camara(Vector3(0, 0.7, 0.9), -64.0, 9.0, 6.0, -48.0, 5.2)
	leon._kit._empezar("rueda")
	await _toma_de(2.9, func(_t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		actor.entrada = Vector2.ZERO)
	# lluvia: la última le cae a ella
	_escena("Lluvia de bellotas", Vector3(0, 0, -0.6), 0.0, true)
	_gato(0.0, 1.9)
	_camara(Vector3(0.1, 1.05, 0.2), 52.0, 11.0, 6.0, 40.0, 5.4)
	leon._kit._empezar("lluvia")
	await _toma_de(1.85, func(t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		_andar(Vector3(-0.9, 0, 0.5).normalized() * (1.0 if t > 0.85 else 0.0)))
	rotulo.text = "...y la última le cae a ella"
	_camara(Vector3(0, 0.72, -0.6), 16.0, 5.0, 2.6, 8.0, 2.3)
	await _toma_de(1.35, func(_t: float) -> void:
		actor.entrada = Vector2.ZERO
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0)
	# la aleta
	_escena("¡Tiburón!", Vector3(-1.6, 0, -2.4), 35.0, true)
	_gato(35.0, 0.6, centro + Vector3(-1.6, 0, -2.4))
	_camara(Vector3(-0.45, 0.62, -0.85), -50.0, 8.0, 6.0, -34.0, 4.6)
	leon._kit._empezar("aleta")
	await _toma_de(4.7, func(t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		_andar(Vector3(0.57, 0, 0.82) * (0.5 if t > 1.75 and t < 2.05 else 0.0)))
	# un golpe fuerte
	_escena("Un golpe fuerte la manda a volar", Vector3(0, 0, 0.3), 0.0, true)
	_gato(0.0, 1.6)
	_camara(Vector3(0, 0.62, -0.3), 64.0, 9.0, 4.2, 50.0, 3.7)
	leon.vida_max = 180.0
	leon.vida = 180.0
	leon._kit._vida_antes = 180.0
	var vuela := [false]
	await _toma_de(3.0, func(t: float) -> void:
		leon._kit._pausa = 99.0
		leon._enfriamiento = 9.0
		actor.entrada = Vector2.ZERO
		if t > 0.3 and not vuela[0]:
			vuela[0] = true
			actor.atacar())
	# la derrotan
	_escena("", Vector3(0, 0, 0), -90.0, true)
	_gato(-90.0, 1.35)
	_camara(Vector3(0.30, 0.42, 0.05), 28.0, 12.0, 4.2, 50.0, 2.0)
	leon.vida = 20.0
	leon._kit._vida_antes = 20.0
	leon._kit._duele = 0.5
	var fin := [false]
	await _toma_de(5.3, func(t: float) -> void:
		leon._enfriamiento = 9.0
		actor.entrada = Vector2.ZERO
		if t > 0.35 and not fin[0]:
			fin[0] = true
			actor.atacar()
		if t > 1.4 and t < 2.4:
			_andar(Vector3(-1, 0, 0.3).normalized()))
	# y si te ganan...
	_escena("Y si te ganan...", Vector3(0, 0, -0.9), 0.0, true)
	_otra(Vector3(-1.5, 0, 0.2), 0.9)
	_otra(Vector3(1.5, 0, 0.1), -0.9)
	_gato(0.0, 1.3)
	leon._kit._peleo = 0.0
	actor.poner_ko(true)
	_camara(Vector3(0, 0.68, 0.1), 14.0, 13.0, 5.2, -12.0, 4.2)
	await _toma_de(4.8)
