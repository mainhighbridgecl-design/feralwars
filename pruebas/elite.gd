extends "res://pruebas/raton_ladron.gd"
## Base de las pruebas de los monstruos grandes con ataques propios (los que parten de juego3d/combate/criatura_elite.gd: Lobo feroz, Gallo
## espartano): el monstruo, el jugador, los efectos y los sonidos de verdad en un claro plano. Cada uno tiene su escena corta con su tabla.
## Abrir pruebas/<monstruo>.tscn y darle F6.
##   1 a 9 (y Mayús + 1 a 9)  sus ataques, en el orden que dice arriba    Z X  sus golpes normales
##   T le pegan · Y lo aturden · F se enfurece · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): cada ataque, cuánto quita y que se pueda esquivar; que lo corten bien; que muera bien; y que en total no quite más que
## el monstruo de antes. LINEA=1 cuenta la pelea paso a paso. SOLO=soplare,oveja prueba esos ataques nada más.
## Fotos: FOTOS=/carpeta TOMAS="soplare:5.6:-60:10:9,Idle:1:0:8:6"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]). MIRA=0.6 mira más abajo.
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).
## Video: --write-movie salida.avi con PELEA=60 [MUNDO=1] [AZAR=3]   el gato pelea solo (PELEA = segundos).

const Basico := preload("res://juego3d/combate/ataque_basico.gd")

var titulo := ""
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva (con el monstruo mirando a +Z), segundos corriendo, y si
## corrige la puntería varias veces, en qué segundos la deja fija]
var quita := {}
var normales := []                    # sus golpes normales
var pelea := [36.0, 62.0]             # lo menos y lo más que le quita en 120 segundos a uno que no se mueve (veces su ataque); el de antes, 60
var cae := [4.6, 6.2]                 # segundos hasta que desaparece el caído
var mira_a := 1.7                     # a qué altura mira la cámara
var _linea := ""
var _filmando := false


func _automatico() -> bool:
	return super() or OS.get_environment("PELEA") != ""


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if OS.get_environment("PELEA") != "" and not _filmando:
		_filmando = true
		_filmar(float(OS.get_environment("PELEA")))
	if _automatico():
		return
	if is_instance_valid(raton) and raton._estado != "ko":
		var kit = raton._kit
		if not solo:
			kit._pausa = 9.0
			if not kit.ocupado():
				raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, mira_a, 0), ang, alt, dist)
		var lista := ""
		for i in quita.size():
			lista += "%s%d %s   " % ["" if i < 9 else "Mayús+", i % 9 + 1, quita.keys()[i]]
		letrero.text = "%s · vida %d %% · calidad %d · %s\n%s\nZ X golpes   T le pegan  Y lo aturden  F furia  V gana  M lo derrota  G gesto\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				titulo, int(100.0 * raton.vida / raton.vida_max), calidad, kit._clip, lista, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo or not is_instance_valid(raton) or raton._estado == "ko":
		super(ev)
		return
	var kit = raton._kit
	var n: int = ev.keycode - KEY_1 + (9 if ev.shift_pressed else 0)
	if n >= 0 and n < quita.size() and ev.keycode <= KEY_9:
		if kit._que < kit.GOLPE:
			raton._estado = "caza"
			kit._hacer(quita.keys()[n], 0.12)
		return
	match ev.keycode:
		KEY_Z, KEY_X:
			_golpe(normales[0 if ev.keycode == KEY_Z else normales.size() - 1])
		KEY_T:
			raton.recibir_golpe(int(raton.vida_max * 0.04))
		KEY_Y:
			Estados.de(raton).aplicar("aturdido", 2.0)
		KEY_F:
			kit._hacer(kit.furia)
		KEY_V:
			kit._hacer("gana")
		KEY_M:
			raton.recibir_golpe(int(raton.vida_max))
		KEY_G, KEY_P, KEY_C, KEY_SPACE:
			super(ev)


## Deja al monstruo quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	raton.global_position = centro
	raton._destino = centro
	raton.origen = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._soltar()
	kit._sin_globo()
	kit._pausa = 999.0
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
	raton.puede_atacar_estados = true
	raton.puede_mover_estados = true
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


# ------------------------------------------------------------------ comprobación

## Espera hasta que pase algo (o hasta `s` segundos). Devuelve cuánto tardó, o -1 si no pasó.
func _hasta(s: float, que: Callable) -> float:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if que.call():
			return t
	return -1.0


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	var solo_ := OS.get_environment("SOLO").split(",", false)
	_mirar(centro + Vector3(0, mira_a, 0), -0.8, 0.3, 9.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), raton._mallas.size()])
	_que_no_falte(kit)
	# Al que pelea con espada, garras o puños le alcanza hasta ALCANCE_CUERPO del borde del monstruo: parado donde él se detiene, tiene que poder pegarle.
	var falta := float(ficha.alcance) - float(ficha.radio)
	_ok(falta <= Basico.ALCANCE_CUERPO - 0.1, "el que pelea cuerpo a cuerpo lo alcanza sin acercarse más (queda a %.2f de su cuerpo; llega a %.2f)" % [falta, Basico.ALCANCE_CUERPO])

	print("golpes normales, con el jugador quieto:")
	var llega: float = kit.dura_aviso * raton.CONTACTO
	for g in normales:
		_acomodar(float(ficha.alcance) * 0.8)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0, 0.0]
		_golpe(g)
		await _espera(2.2, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				cuando[1] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - llega) < 0.06, "%-11s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], cuando[1], float(kit.golpes[g][0]), q])

	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in quita:
		if solo_.is_empty() or k in solo_:
			await _un_ataque(kit, k, ataque)
	if not solo_.is_empty():
		get_tree().quit()
		return

	print("lo interrumpen en pleno ataque:")
	for como in ["aturdido", "congelado", "derribado"]:
		for k in [kit.tras_furia, kit.ataques.keys()[1]]:
			_acomodar(3.0)
			await _espera(0.3)
			kit._hacer(k, 0.12)
			await _espera(0.9)
			var iba: bool = kit.ocupado()
			var v1: float = actor.vida
			raton.get_node("Estados").aplicar(como, 0.9, 0.0, actor.global_position)
			await _espera(0.25)
			var clip: String = kit._clip
			var callado: bool = kit._voz == null and kit._globo == null
			await _espera(2.4, func(_t: float) -> void: kit._pausa = 999.0)
			_ok(iba and not kit.ocupado() and actor.vida == v1 and callado and kit._clip == "Guardia" and absf(raton._modelo.rotation.z) < 0.05 and kit.sube == 0.0,
					"%s en pleno %s: lo pierde, se calla, hace %s y después sigue (%s)" % [como, k, clip, kit._clip])

	print("qué malla se dibuja:")
	await _que_malla()

	print("muere, reaparece y lo encuentra:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	await _espera(0.4)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var clips := []
	var t: float = await _hasta(12.0, func() -> bool:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != raton._kit._clip):
			clips.append(raton._kit._clip)
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and t > cae[0] and t < cae[1], "%s y desaparece a los %.1f s" % [str(clips), t])
	raton = _otro(Vector3.ZERO, {}, true)
	kit = raton._kit
	_ok(kit._clip == "Aparecer", "vuelve con su entrada (%s)" % kit._clip)
	await _espera(5.0)
	actor.colocar(_piso(centro + Vector3(0, 0, 2.6)))
	raton._estado = "paseo"
	kit._estado = "paseo"
	kit._soltar()
	raton.recibir_golpe(5)
	await _espera(0.15)
	_ok(kit._nombre == "sorpresa", "lo tocan y se da cuenta (%s)" % kit._clip)

	await _pelea_entera(ataque)
	await _espera(3.0)
	raton.free()
	await _espera(4.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)
	await _lo_suyo()
	print("OK %s" % titulo if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Lo propio de cada monstruo.
func _lo_suyo() -> void:
	pass


func _que_no_falte(kit) -> void:
	var usa: Array = ["Impacto", "Impacto_fuerte", "Aturdido", "Muerte", "Idle", "Guardia", "Caminar", "Correr", kit.corre_con, kit.clip_acecha] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := [kit.suena_muere, kit.paso_sonido]
	for a in kit.acciones.values():
		usa.append(a[0])
		sonidos.append(a[3])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	var tiene: PackedStringArray = kit.anim.get_animation_list()
	var faltan := []
	for c in usa + kit.con_efectos + kit.con_velos + kit.sin_efectos:
		if c != "" and c not in tiene:
			faltan.append(c)
	var mudos := []
	for s in sonidos:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	var sin_uso := []
	for c in tiene:
		if c not in usa:
			sin_uso.append(c)
	_ok(faltan.is_empty() and mudos.is_empty() and sin_uso.is_empty(), "no le falta ninguna animación %s ni sonido %s, y las usa todas %s" % [str(faltan), str(mudos), str(sin_uso)])
	var sin_plan := []
	for k in kit.ataques:
		if not kit.acciones.has(k) or not quita.has(k) or (not kit.plan.has(k) and k != kit.tras_furia):
			sin_plan.append(k)
	_ok(sin_plan.is_empty(), "todos sus ataques tienen animación, plan y prueba %s" % str(sin_plan))
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/%s/modelo.glb" % quien), "no quedó el modelo viejo de celular")


## En qué segundos de la animación se fija la puntería: desde ahí se ve la marca y se puede esquivar.
func _fijos(kit, k: String) -> Array:
	if quita.has(k) and quita[k].size() > 4:
		return quita[k][4]
	return [float(kit.plan[k][0])] if kit.plan.has(k) else [99.0]


func _un_ataque(kit, k: String, ataque: float) -> void:
	var linea := ""
	var bien := true
	for corre in [false, true]:
		_acomodar(float(quita[k][0]))
		await _espera(0.4)
		var v0: float = actor.vida
		var fijos: Array = _fijos(kit, k).duplicate()
		var desde := -1.0
		var iba := v0
		var golpes_ := []
		var empezo: bool = kit._hacer(k, 0.12)
		var t := 0.0
		while kit._nombre == k and t < 14.0:
			await get_tree().process_frame
			t += get_process_delta_time()
			actor.entrada = Vector2.ZERO
			if corre:
				if not fijos.is_empty() and kit._t >= float(fijos[0]):
					fijos.pop_front()
					desde = t + 0.25                             # lo que tarda uno en reaccionar
				if desde > 0.0 and t >= desde and t < desde + float(quita[k][3]):
					var va: Vector3 = quita[k][2]                 # hacia el costado o hacia atrás, visto desde él
					_andar(va.rotated(Vector3.UP, atan2(actor.global_position.x - raton.global_position.x, actor.global_position.z - raton.global_position.z)))
			if OS.get_environment("DEPURA") != "" and corre and int(t * 60) % 6 == 0:
				var dd: Vector3 = kit._plano(actor.global_position - raton.global_position)
				print("   %.2f kit %.2f  jugador (%.2f, %.2f) a %.2f, ángulo %.2f, entrada %s, vel %s" % [t, kit._t, dd.x, dd.z, dd.length(), dd.normalized().signed_angle_to(kit._dir, Vector3.UP), actor.entrada, actor.velocity])
			if actor.vida < iba:
				golpes_.append("%.2f→%.2f" % [t, (iba - actor.vida) / ataque])
				iba = actor.vida
		actor.entrada = Vector2.ZERO
		var q: float = (v0 - actor.vida) / ataque
		var espera_: float = float(quita[k][1])
		if corre:
			bien = bien and q <= espera_ * 0.5
			linea += " · corriéndose %.2f %s" % [q, str(golpes_) if q > espera_ * 0.5 else ""]
		else:
			bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14
			linea += "dura %.2f s, quita %.2f (se espera %.2f) en %s" % [t, q, espera_, str(golpes_)]
	_ok(bien, "%-11s %s" % [k, linea])


func _que_malla() -> void:
	_nuevo()
	var kit = raton._kit
	raton._espera = 999.0
	kit._descanso = 999.0
	actor.colocar(_piso(centro + Vector3(0, 0, 12)))
	var a := float(ficha.alto)
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [a * 1.6, a * 8.0, a * 15.0, a * 30.0]:
			cam.position = centro + Vector3(0, a * 0.6, -d)
			cam.look_at(centro + Vector3(0, a * 0.45, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[0].begins_with("Media" if q == 3 else "Entera") and ve[3].begins_with("Baja") and ve[1].begins_with("Baja" if q == 3 else "Media"), "calidad %d: a %d · %d · %d · %d bloques se ve %s" % [q, a * 1.6, a * 8.0, a * 15.0, a * 30.0, str(ve)])
	calidad = 0
	raton.poner_calidad(0)
	_mirar(centro + Vector3(0, mira_a, 0), -0.8, 0.3, 9.0)


func _pelea_entera(ataque: float) -> void:
	print("pelea entera contra un jugador que se queda quieto, 120 segundos (y por la mitad de la vida, enfurecido):")
	for media in [false, true]:
		_nuevo()
		var kit = raton._kit
		_acomodar(2.5)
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
				print("      %6.2f  %-16s a %.1f bloques, vida quitada %.1f, pausa %.1f, enfr %.1f" % [s, kit._clip, kit._plano(actor.global_position - raton.global_position).length(), (v0 - actor.vida) / ataque, kit._pausa, raton._enfriamiento])
			antes[0] = ahora
			ventana.append([s, actor.vida])
			while float(ventana[0][0]) < s - 10.0:
				ventana.pop_front()
			peor[0] = maxf(peor[0], (float(ventana[0][1]) - actor.vida) / ataque)
			raton.vida = vida
			kit._vida = vida
			raton.origen = raton.global_position)              # a este jugador lo empujan y no vuelve: que no lo dé por perdido
		var veces: float = (v0 - actor.vida) / ataque
		_ok(veces <= pelea[1] * (1.12 if media else 1.0) and veces >= pelea[0], "%s le quitó %.1f veces su ataque (el de antes, 60); en los peores 10 segundos, %.1f. Usó %s" % ["enfurecido" if media else "tranquilo", veces, peor[0], str(cuenta)])


# ------------------------------------------------------------------ video

## El gato pelea solo: se acerca, pega y, más de la mitad de las veces que ve una marca, se corre.
func _filmar(s: float) -> void:
	letrero.hide()
	_acomodar(9.0)
	var kit = raton._kit
	raton._estado = "paseo"
	kit._estado = "paseo"
	raton._espera = 2.0
	kit._pausa = 1.0
	raton._enfriamiento = 0.0
	var t := 0.0
	var vio := ""
	var corre := false
	var lado := Vector3.ZERO
	var pega := 0.0
	var foco := centro + Vector3(0, mira_a, 0)
	var giro := -0.72
	if OS.get_environment("AZAR") != "":
		seed(int(OS.get_environment("AZAR")))
	while t < s:
		await ultimo.listo
		if not is_instance_valid(raton):
			break
		var dt := get_process_delta_time()
		t += dt
		pega -= dt
		var d: Vector3 = kit._plano(raton.global_position - actor.global_position)
		if OS.get_environment("LINEA") != "" and kit._clip != _linea:
			_linea = kit._clip
			print("%6.2f %s (%d %%)" % [t, kit._clip, int(100.0 * raton.vida / raton.vida_max)])
		if kit._nombre != vio:
			vio = kit._nombre
			corre = randf() < 0.62
			lado = d.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0) - d.normalized() * 0.5
		actor.entrada = Vector2.ZERO
		var avisado := false                                   # ya se ve dónde va a pegar y todavía no pegó
		for f in _fijos(kit, vio):
			avisado = avisado or kit._t > float(f) + 0.12 and kit._t < float(f) + 0.85
		if t < 2.0 or raton._estado == "ko":
			pass
		elif corre and avisado:
			_andar(lado.normalized())
		elif d.length() > float(raton.radio) + 1.3:
			_andar(d.normalized())
		elif pega <= 0.0:
			pega = 1.0
			actor._angulo = atan2(d.x, d.z)
			actor.atacar()
		var quiere: Vector3 = raton.global_position.lerp(actor.global_position, 0.45) + Vector3(0, mira_a, 0)
		foco = foco.lerp(quiere, 1.0 - exp(-3.0 * dt))
		if d.length() > 1.2:                                    # del lado del gato y un poco al costado: a él se le ve la cara
			giro = lerp_angle(giro, atan2(-d.x, -d.z) - 0.72, 1.0 - exp(-1.3 * dt))
		_mirar(foco, giro, 0.27, 9.5)
	get_tree().quit()


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	if OS.get_environment("MIRA") != "":
		mira_a = float(OS.get_environment("MIRA"))
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		var kit = raton._kit
		_mirar(centro + Vector3(0, mira_a, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(float(q[6]) if q.size() > 6 else 3.0)
		await _espera(0.6)
		if kit.golpes.has(cual):
			_golpe(cual)
		elif kit.acciones.has(cual):
			kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre" or cual == "vuelta":
			raton._estado = "vuelta" if cual == "vuelta" else "caza"
			actor.colocar(_piso(centro + Vector3(0, 0, 14)))
			raton.origen = centro + Vector3(0, 0, 30)
		elif cual == "Idle":
			raton._estado = "paseo"
			kit._estado = "paseo"
			raton._espera = 99.0
			kit._descanso = 99.0
		elif kit.anim.has_animation(cual) and cual != "Guardia":
			kit._una_vez(cual, kit.GOLPE, 0.0, 1.0)
		if kit.ataques.has(cual):                               # el segundo pedido es el de la animación (se prepara más lento de lo que pega)
			while kit._t < float(q[1]) and kit._nombre == cual:
				await get_tree().process_frame
		else:
			await _espera(float(q[1]))
		_mirar(raton.global_position.lerp(actor.global_position, 0.0 if cual in ["corre", "vuelta", "Idle", "muerte"] else 0.4) + Vector3(0, mira_a, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
