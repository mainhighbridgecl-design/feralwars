extends "res://pruebas/leon_alba.gd"
## El Cangrejo boxeador en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/cangrejo.tscn y darle F6.
##   1 gancho arpón · 2 perla de marea · 3 uppercut de fuego · 4 combo · 5 péndulo · 6 contragolpe · 7 guardia cerrada · 8 se aparta y tira · 9 un golpe común
##   G  un gesto tras otro      0  lo derrota (vuelve a aparecer solo)      P  pelea solo (sí / no)      C  calidad (0 máxima … 3 celular viejo)
##   WASD  mueve al gato (para esquivar) · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/cangrejo.tscn PRUEBA=1
## Fotos: graba_godot.py fotos pruebas/cangrejo.tscn 1280x720 FOTOS=/carpeta "TOMAS=arpon:1.3:-70:8:7:5,Jab:0.2:-60:8:4"
##   (ataque o animación : segundo : giro : altura : distancia de la cámara [: distancia al jugador [: calidad]]).
## Video: graba_godot.py video pruebas/cangrejo.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1   (con MUNDO=1 pasa en Puerto Sardina)

const Son := preload("res://juego3d/audio/son.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const PELEA := ["arpon", "perla", "fuego", "combo", "pendulo", "contra", "cubre", "aparta"]
const TOMAS := ["vida", "te_vio", "arpon", "arpon_yo", "perla", "perla_yo", "fuego", "fuego_yo", "combo", "pendulo", "contra", "nocaut", "gana"]
const GOLPES := ["Jab", "Uno_dos", "Gancho", "Higado", "Uppercut"]
var _cual_gesto := 0
var rumbo := PI if OS.get_environment("MUNDO") != "" else 0.0      # hacia dónde mira él: en el puerto, de cara al sol
var otros: Array[Node3D] = []


func _id() -> String:
	return "cangrejo"


func _tonos_suelo() -> Array:
	return [Color(0.80, 0.70, 0.50), Color(0.72, 0.62, 0.44)]


## Un claro bien parejo de Puerto Sardina, donde aparecen de a varios (PUNTO=x:z para otro; con CLAROS=12 PELICULA=1 GUION=/carpeta los fotografía).
func _donde() -> Vector3:
	var q := (OS.get_environment("PUNTO") if OS.get_environment("PUNTO") != "" else "571:271").split(":")
	return Vector3(float(q[0]), 0, float(q[1]))


func _otro(d: Vector3, giro := 0.0, renace := false) -> Node3D:
	var r: Node3D = Monstruo.new()
	arena.add_child(r)
	r.mundo = arena
	r.jugador = actor
	r.capa = control
	r.renacido = renace
	r.preparar(ficha, _piso(centro + d))
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = r
	r.add_child(e)
	r.poner_calidad(calidad)
	r._espera = 99.0
	r._angulo = giro
	r._modelo.rotation.y = giro
	r._kit._descanso = 99.0
	otros.append(r)
	return r


func _nuevo_leon() -> void:
	super()
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = leon
	leon.add_child(e)


## Que no haga nada por su cuenta.
func _quieto_kit(k: Node3D) -> void:
	k._pausa = 99.0
	k._prox_contra = 99.0
	k._prox_cubre = 99.0
	k._seguidos.clear()
	k._sigue = ""


func _acomodar(d: float) -> void:
	var k = leon._kit
	leon._terminar_telegr()
	k._estado = "caza"
	k._soltar()
	leon.global_position = centro
	leon.origen = centro
	leon._destino = centro
	leon._estado = "caza"
	leon._enfriamiento = 99.0
	leon._angulo = rumbo
	leon._modelo.rotation.y = rumbo
	leon.vida = leon.vida_max * 0.5
	k._vida = leon.vida
	k._antes = centro
	_quieto_kit(k)
	k._pausa = 99.0
	actor.colocar(_piso(centro + Vector3(sin(rumbo), 0, cos(rumbo)) * d))
	actor._angulo = rumbo + PI
	actor.modelo.rotation.y = rumbo + PI
	actor.entrada = Vector2.ZERO
	var e := Estados.si_hay(actor)
	if e != null:
		e.quitar_malos()
		e.activos.clear()


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(leon) and leon._estado != "ko":
		var k = leon._kit
		if not solo and leon._estado == "caza" and not k.ocupado():
			leon._enfriamiento = maxf(leon._enfriamiento, 1.0)
			_quieto_kit(k)
		_mirar((leon.global_position + actor.global_position) * 0.5 + Vector3(0, 0.8, 0), ang, alt, dist * 0.55)
		letrero.text = "Cangrejo boxeador · vida %d %% · calidad %d · %s\n1 arpón  2 perla  3 fuego  4 combo  5 péndulo  6 contragolpe  7 guardia  8 se aparta  9 golpe  G gestos  0 derrota\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * leon.vida / leon.vida_max), calidad, k._nombre if k._nombre != "" else k._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and is_instance_valid(leon) and leon._estado != "ko":
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < 8:
			leon._estado = "caza"
			leon._kit._estado = "caza"
			_empezar(PELEA[k])
			return
		match ev.keycode:
			KEY_9:
				leon._estado = "caza"
				leon._kit._estado = "caza"
				leon._atacar()
				return
			KEY_G:
				var lista: Array = leon._kit.gestos.keys()
				leon._estado = "paseo"
				leon._kit._estado = "paseo"
				leon._espera = 8.0
				leon._kit._una_vez(lista[_cual_gesto % lista.size()], leon._kit.GESTO, 0.16, 1.0)
				_cual_gesto += 1
				return
			KEY_P:
				solo = not solo
				leon._estado = "caza"
				leon._kit._pausa = 0.5
				leon._kit._prox_contra = 2.0
				leon._kit._prox_cubre = 0.0
				leon._enfriamiento = 0.5
				return
	super._unhandled_input(ev)


func _empezar(cual: String) -> bool:
	return leon._kit._empezar(cual) if leon._kit.ataques.has(cual) else leon._kit._hacer(cual)


# ------------------------------------------------------------------ comprobación

func _espera(s: float, hacer := Callable()) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if hacer.is_valid():
			hacer.call(t)


## Corre un ataque de punta a punta. esquiva: "" quieto · "lado" / "atras" = camina desde que lo ve venir, como un jugador.
func _correr(cual: String, d: float, esquiva := "", reaccion := 0.4) -> Dictionary:
	_acomodar(d)
	await _espera(0.3)
	var kit = leon._kit
	var vida0: float = actor.vida
	var pudo := _empezar(cual)
	var avisa := {"arpon": 0.80, "perla": 0.74, "fuego": 0.0, "combo": 0.19, "pendulo": 0.66}      # desde cuándo se ve por dónde viene
	var t := 0.0
	var golpes := []
	var ultima: float = vida0
	var estados := {}
	var donde0: Vector3 = actor.global_position
	while t < 5.0 and (kit.ocupado() or t < 2.4):
		await get_tree().process_frame
		t += get_process_delta_time()
		leon._enfriamiento = 99.0
		kit._pausa = 99.0
		actor.entrada = Vector2.ZERO
		if esquiva != "" and t > float(avisa.get(cual, 0.0)) + reaccion:
			_andar(Vector3.RIGHT if esquiva == "lado" else Vector3(sin(rumbo), 0, cos(rumbo)))
		if actor.vida < ultima - 0.5:
			golpes.append(snappedf(t, 0.01))
			ultima = actor.vida
		var e := Estados.si_hay(actor)
		if e != null:
			for k in e.activos:
				estados[k] = true
	actor.entrada = Vector2.ZERO
	return {"pudo": pudo, "quita": (vida0 - actor.vida) / float(ficha.ataque), "golpes": golpes, "estados": estados.keys(), "dura": t, "corrido": donde0.distance_to(actor.global_position)}


var del_mundo := []                                      # lo que el mapa ya traía (sombras de contacto y demás)

func _sueltos() -> int:
	var n := 0
	var quienes := []
	for c in arena.get_children():
		if c in del_mundo:
			continue
		if c is CPUParticles3D or (c is MeshInstance3D and c.top_level) or (c is Node3D and c.get_script() != null and c != leon and c != actor and not (c in otros)):
			n += 1
			var que := []
			if c.get_script() != null:
				for q in c.get_script().get_script_property_list():
					que.append(str(q.name) + "=" + str(c.get(q.name)).left(24))
			quienes.append(c.get_class() + " " + str(que))
	if n > 0 and OS.get_environment("DETALLE") != "":
		print("    sueltos: ", quienes)
	return n


func _comprobar() -> void:
	if OS.get_environment("FUEGO") != "":
		await _quemaduras([["fuego", 1.2, 0.40, 2.5]])
		print("fallos: %d" % fallos)
		get_tree().quit(1 if fallos > 0 else 0)
		return
	var kit = leon._kit
	del_mundo = arena.get_children().filter(func(c: Node) -> bool: return c != leon and c != actor)
	_mirar(centro + Vector3(0, 0.6, 1.5), -1.1, 0.3, 7.0)
	await get_tree().process_frame
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + ["Idle", "Caminar", "Correr", "Lateral", "Retrocede", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"]:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	for a in kit.acciones.values():
		if not kit.anim.has_animation(a[0]):
			faltan.append(a[0])
	var mudos := []
	var sonidos := ["cangrejo_arpon_carga", "cangrejo_arpon_sale", "cangrejo_arpon_pega", "cangrejo_sopla", "cangrejo_perla_carga", "cangrejo_perla_sale", "cangrejo_perla_revienta",
			"cangrejo_fuego_carga", "cangrejo_fuego_sube", "cangrejo_fuego_pega", "cangrejo_cae", "cangrejo_pega", "cangrejo_guardia", "cangrejo_esquiva"]
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for a in kit.acciones.values():
		sonidos.append(a[3])
	for v in kit.voz.values():
		sonidos.append_array(v)
	for s in sonidos + [kit.paso_sonido]:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	_ok(not leon._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/cangrejo/modelo.glb"), "no quedó el modelo viejo de celular")

	print("los pies apoyados van hacia atrás a la misma velocidad que avanza:")
	kit.set_process(false)
	for q in [["Caminar", Vector3(0, 0, -kit.v_camina)], ["Correr", Vector3(0, 0, -kit.v_corre)], ["Retrocede", Vector3(0, 0, kit.PIE_ATRAS)], ["Lateral", Vector3(-kit.PIE_LADO, 0, 0)]]:
		var dur: float = kit.anim.get_animation(q[0]).length
		kit.anim.play(q[0], 0.0)
		var va := Vector3.ZERO
		var n := 0
		for b in ["BotaD", "BotaI"]:
			var h: int = kit.esq.find_bone(b)
			var pts := []
			for i in 61:
				kit.anim.seek(dur * i / 60.0, true)
				pts.append(kit.esq.get_bone_global_pose(h).origin)
			var piso_ := 9.0
			for v in pts:
				piso_ = minf(piso_, v.y)
			for i in 60:
				if pts[i].y < piso_ + 0.012 and pts[i + 1].y < piso_ + 0.012:
					va += (pts[i + 1] - pts[i]) / (dur / 60.0)
					n += 1
		va = va / maxi(1, n) * kit.esq.global_basis.get_scale().x
		va.y = 0.0
		_ok(va.distance_to(q[1]) < 0.12, "%-10s %s, debería %s" % [q[0], str(va.snapped(Vector3.ONE * 0.01)), str(q[1])])
	kit.set_process(true)
	kit._clip = ""
	print("golpes comunes, con el jugador quieto:")
	for g in GOLPES:
		_acomodar(1.2)
		await _espera(0.3)
		var v0: float = actor.vida
		var todos: Dictionary = kit.golpes
		var cuando := [-1.0, 0.0]
		kit.golpes = {g: todos[g]}
		leon._atacar()
		leon._enfriamiento = 99.0
		kit.golpes = todos
		await _espera(1.4, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				cuando[1] = kit._t)
		var q: float = (v0 - actor.vida) / float(ficha.ataque)
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[1] - float(todos[g][0])) < 0.09, "%-9s pega a los %.2f s (animación en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [g, cuando[0], cuando[1], float(todos[g][0]), q])

	print("especiales, quieto y saliendo caminando:")
	for q in [["combo", 1.2, 2.2, 3.1, "atras"], ["pendulo", 1.2, 1.7, 2.5, "atras"], ["fuego", 1.2, 1.6, 2.4, "atras"], ["arpon", 5.0, 1.4, 1.8, "lado"], ["perla", 5.0, 1.1, 1.5, "lado"]]:
		var a := await _correr(q[0], q[1])
		_ok(a.pudo and a.quita >= q[2] and a.quita <= q[3], "%-8s quieto: quita %.2f veces su ataque, a los %s s, y deja %s" % [q[0], a.quita, str(a.golpes), str(a.estados)])
		var b := await _correr(q[0], q[1], q[4])
		_ok(b.quita < a.quita * (0.75 if q[0] in ["combo", "pendulo"] else 0.05), "%-8s caminando 0,4 s después de verlo: quita %.2f (se corrió %.1f bloques)" % [q[0], b.quita, b.corrido])
	var lejos := await _correr("arpon", 8.5)
	_ok(lejos.quita > 1.3, "el arpón llega a 8,5 bloques (quita %.2f a los %s s)" % [lejos.quita, str(lejos.golpes)])
	await _espera(2.0)
	_ok(_sueltos() == 0, "no quedan efectos sueltos (%d)" % _sueltos())

	print("le pegan:")
	for q in ["contra", "cubre", "pendulo"]:
		_acomodar(1.3)
		await _espera(0.2)
		var v1: float = leon.vida
		kit._hacer(q)
		await _espera(0.35)
		var suma := 0
		for i in 10:
			suma += kit.al_recibir(100, false)
		_ok(suma < 1000 * (0.40 if q == "cubre" else 0.85) or q == "contra", "%s: de 1000 de daño pasan %d" % [q, suma]) if q != "contra" else null
		var v0: float = actor.vida
		await _espera(1.2)
		if q == "contra":
			_ok(absf((v0 - actor.vida) / float(ficha.ataque) - 1.35) < 0.2, "el contragolpe quita %.2f" % ((v0 - actor.vida) / float(ficha.ataque)))
		leon.vida = v1
	seed(5)
	var hizo := {}
	for i in 40:
		_acomodar(1.3)
		kit._prox_contra = 0.0
		kit._prox_cubre = 0.0
		for g in 3:
			leon.recibir_golpe(20)
			await _espera(0.12)
			if kit._nombre != "":
				hizo[kit._nombre] = int(hizo.get(kit._nombre, 0)) + 1
				break
	_ok(hizo.get("contra", 0) > 5 and hizo.get("cubre", 0) > 1, "a veces lo esquiva y contesta, a veces se cubre: %s de 40" % str(hizo))

	print("juego de pies:")
	_acomodar(1.2)
	await _espera(0.2)
	leon._enfriamiento = 50.0
	var pies := {}
	var dmin := [9.0]
	var dmax := [0.0]
	await _espera(8.0, func(_t: float) -> void:
		pies[kit._clip] = snappedf(float(pies.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01)
		var dd: float = Vector2(leon.global_position.x - actor.global_position.x, leon.global_position.z - actor.global_position.z).length()
		dmin[0] = minf(dmin[0], dd)
		dmax[0] = maxf(dmax[0], dd))
	_ok(float(pies.get("Lateral", 0.0)) > 3.0 and dmin[0] > 0.75 and dmax[0] < 1.6, "te rodea sin irse (entre %.2f y %.2f bloques): %s" % [dmin[0], dmax[0], str(pies)])

	print("pelea entera contra un jugador que se queda, 90 segundos:")
	seed(11)
	_nuevo_leon()
	kit = leon._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 2.5)))
	await _espera(0.4)
	leon.recibir_golpe(5)
	var cuenta := {}
	var antes := [""]
	var vio := [""]
	var va := [actor.vida]
	var caza := [0.0]
	await _espera(90.0, func(t: float) -> void:
		caza[0] += get_process_delta_time() if leon._estado == "caza" else 0.0
		actor.entrada = Vector2.ZERO
		var fuera: Vector3 = centro - actor.global_position      # los empujones no lo sacan del lugar: vuelve caminando
		fuera.y = 0.0
		if fuera.length() > 2.0 and not kit.ocupado():
			_andar(fuera.normalized())
		if kit._que >= kit.GOLPE and kit._clip != antes[0]:
			cuenta[kit._clip] = int(cuenta.get(kit._clip, 0)) + 1
			if vio[0] == "":
				vio[0] = kit._clip
		antes[0] = kit._clip if kit._que >= kit.GOLPE else ""
		leon.vida = leon.vida_max * (1.0 if t < 40.0 else 0.6)
		kit._vida = leon.vida)
	actor.entrada = Vector2.ZERO
	var por_seg: float = (va[0] - actor.vida) / float(ficha.ataque) / 90.0
	_ok(caza[0] > 88.0, "pelea sin irse a su casa (%.0f de 90 segundos)" % caza[0])
	_ok(vio[0] == "Te_vio", "primero se choca los guantes (%s)" % vio[0])
	_ok(por_seg > 0.40 and por_seg < 0.95, "le quitó %.2f veces su ataque por segundo (uno común cada 1,6 s son 0,63)" % por_seg)
	_ok(cuenta.has("Gancho_arpon") and cuenta.has("Perla_de_marea") and cuenta.has("Uppercut_de_fuego") and cuenta.has("Combo"), "usó %s" % str(cuenta))

	print("quieto, 90 segundos:")
	cuenta = {}
	_nuevo_leon()
	kit = leon._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	_mirar(centro + Vector3(0, 0.6, 0), -0.8, 0.5, 14.0)
	await _espera(90.0, func(_t: float) -> void: cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01))
	_ok(cuenta.has("Caminar") and cuenta.has("Idle") and cuenta.size() >= 5, "segundos en cada animación: %s" % str(cuenta))
	_mirar(centro + Vector3(0, 0.6, 1.5), -1.1, 0.3, 7.0)

	print("lo frenan en pleno ataque:")
	for q in ["aturdido", "congelado", "petrificado", "derribado"]:
		for w in ["arpon", "perla", "fuego"]:
			_acomodar(3.0)
			await _espera(0.2)
			_empezar(w)
			kit._pausa = 99.0
			leon._enfriamiento = 99.0
			await _espera(0.75)
			var iba: bool = kit.ocupado()
			var v1: float = actor.vida
			leon.get_node("Estados")._sin_petrificar_hasta = 0.0      # después de petrificarlo queda inmune un rato
			leon.get_node("Estados").aplicar(q, 0.9, 0.0, actor.global_position)
			await _espera(0.3)
			var clip: String = kit._clip
			await _espera(2.2)
			if not (iba and not kit.ocupado() and actor.vida == v1 and kit._clip in ["Idle", "Lateral", "Retrocede", "Caminar"] and _sueltos() == 0):
				_ok(false, "%s en pleno %s: iba %s, quedó en %s (después %s), quitó %.1f, sueltos %d" % [q, w, iba, clip, kit._clip, v1 - actor.vida, _sueltos()])
	_ok(true, "aturdido, congelado, petrificado y derribado le cortan el arpón, la perla y el fuego, y no queda nada en el piso")

	print("reaparece, y muere en medio de cada especial:")
	for w in ["arpon", "perla", "fuego"]:
		leon.free()
		otros.clear()
		leon = _otro(Vector3.ZERO, 0.0, true)
		kit = leon._kit
		if w == "arpon":
			_ok(kit._clip == "Sale", "sale de la arena (%s)" % kit._clip)
		await _espera(1.7)
		_acomodar(3.0)
		_empezar(w)
		kit._pausa = 99.0
		await _espera(0.9)
		leon.recibir_golpe(int(leon.vida_max) + 1)
		var t := 0.0
		var ult := ""
		while is_instance_valid(leon) and t < 8.0:
			await get_tree().process_frame
			t += get_process_delta_time()
			if t > 1.0 and ult == "":
				ult = kit._clip
		await _espera(1.5)
		_ok(ult == "Muerte" and t > 2.9 and t < 3.9 and _sueltos() == 0, "muere en pleno %s: hace %s y desaparece a los %.1f s (sueltos %d)" % [w, ult, t, _sueltos()])
		_nuevo_leon()
		kit = leon._kit
	print("cinco a la vez:")
	otros.clear()
	for i in 4:
		_otro(Vector3(sin(TAU * i / 4.0), 0, cos(TAU * i / 4.0)) * 4.5)
	actor.colocar(_piso(centro))
	for r in otros + [leon]:
		r._kit._espera_de = r._kit._espera_de.duplicate()
		r._empezar_caza()
	var tiros := [0, 0]
	await _espera(25.0, func(_t: float) -> void:
		var n := 0
		for r in otros + [leon]:
			if is_instance_valid(r) and r._kit._nombre in ["arpon", "perla", "fuego"] and r._kit._t < 1.2:
				n += 1
		tiros[0] = maxi(tiros[0], n))
	_ok(tiros[0] <= 2, "nunca cargan más de %d a la vez" % tiros[0])
	for r in otros:
		r.free()
	otros.clear()
	print("como lo ven los demás jugadores (réplica):")
	_nuevo_leon()
	kit = leon._kit
	await _espera(0.2)
	kit._soltar()
	leon.replica = true
	var vistos := {}
	await _espera(6.0, func(t: float) -> void:
		leon.destino_red = centro + Vector3(0, 0, minf(t * 2.2, 6.0))
		vistos[kit._clip] = true)
	_ok(vistos.has("Correr") or vistos.has("Caminar"), "camina con sus animaciones: %s" % str(vistos.keys()))
	leon.replica = false
	print("qué malla se dibuja según la calidad y la distancia:")
	for q in [[0, 3.0, "Piel"], [0, 9.0, "PielMedia"], [0, 30.0, "PielBaja"], [2, 6.0, "PielMedia"], [3, 12.0, "PielBaja"]]:
		_mirar(leon.global_position + Vector3(0, 0.6, 0), 0.0, 0.2, float(q[1]))
		await get_tree().process_frame
		leon.poner_calidad(q[0])
		await _espera(0.3)
		var ve_ := []
		for mi in kit._pieles:
			if mi.visible:
				ve_.append(str(mi.name))
		_ok(ve_ == [q[2]], "calidad %d a %d bloques: %s" % [q[0], int(q[1]), str(ve_)])
	print("su maestro, el Cangrejo gigante, tiene su propio guion (lo comprueba pruebas/cangrejo_maestro.tscn):")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == "cangrejo_gigante":
			var g: Node3D = Monstruo.new()
			arena.add_child(g)
			g.mundo = arena
			g.jugador = actor
			g.capa = control
			g.preparar(f, centro + Vector3(6, 0, 0))
			await get_tree().process_frame
			_ok(g._kit != null and g._kit.is_in_group("cangrejo_maestro") and not g._kit.is_in_group("cangrejo_alumno") and kit.is_in_group("cangrejo_alumno"), "carga, y cada uno sabe cuál es")
			g.free()
	print("OK Cangrejo boxeador" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		var gato := float(q[5]) if q.size() > 5 else 1.25
		calidad = int(q[6]) if q.size() > 6 else 0
		_nuevo_leon()
		var foco := centro + Vector3(sin(rumbo), 0, cos(rumbo)) * gato * 0.4 + Vector3(0, 0.75, 0)
		var pelea := PELEA.has(cual) or GOLPES.has(cual) or cual == "muerte"
		if not pelea:
			foco = centro + Vector3(0, 0.62, 0)
		var pone := func() -> void:
			if q[2] == "yo":                               # desde la cámara del jugador
				_al_hombro()
			else:
				if hombro != null:
					_desde_el_jugador(false)
				_mirar(foco, rumbo + deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		pone.call()
		await get_tree().process_frame
		_acomodar(gato)
		if not pelea:
			leon.jugador = null                            # en calma: que no lo vea
			leon._estado = "paseo"
			leon._espera = 99.0
			leon._kit._estado = "paseo"
			leon._kit._descanso = 99.0
		await _espera(0.5)
		if PELEA.has(cual):
			_empezar(cual)
		elif GOLPES.has(cual):
			var todos: Dictionary = leon._kit.golpes
			leon._kit.golpes = {cual: todos[cual]}
			leon._atacar()
			leon._kit.golpes = todos
		elif cual == "muerte":
			leon.recibir_golpe(int(leon.vida_max) + 1)
		elif cual in ["Caminar", "Correr", "Lateral", "Retrocede", "Idle", "Aturdido"]:
			leon._kit._tocar(cual, 0.0)
		else:
			leon._kit._una_vez(cual, leon._kit.GESTO, 0.0, 1.0)
		await _espera(float(q[1]))
		await ultimo.listo
		pone.call()
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1


# ------------------------------------------------------------------ película

func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	if OS.get_environment("CLAROS") != "":                   # qué tan parejo es cada punto, para elegir dónde filmar
		var lista := []
		for p in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mundo/indice.json")).monstruos:
			if p.tipo != _id():
				continue
			var c := Vector3(p.x, 0, p.z)
			arena.preparar(arena.celda_de(c))
			c = _piso(c)
			var parejo := 0
			for x in range(-9, 10):
				for z in range(-9, 10):
					var q := c + Vector3(x, 0, z)
					if absf(_piso(q).y - c.y) < 0.6 and not arena.es_agua_o_lava(arena.celda_de(q)):
						parejo += 1
			lista.append([parejo, c.x, c.z, c.y])
		lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
		for k in mini(int(OS.get_environment("CLAROS")), lista.size()):
			var c := Vector3(lista[k][1], lista[k][3], lista[k][2])
			arena.preparar(arena.celda_de(c))
			while not arena._pendientes.is_empty():
				arena._armar_trozo(arena._pendientes.pop_front())
			print("claro %d  PUNTO=%.0f:%.0f  parejo %d de 361  alto %.1f" % [k, c.x, c.z, lista[k][0], c.y])
			leon.global_position = c
			_mirar(c, 0.0, 0.75, 17.0)
			await _espera(0.1)
			await _sacar("%s/c_%02d.jpg" % [guion, k])
		return
	rotulo.add_theme_font_size_override("font_size", 46)
	rotulo.add_theme_constant_override("outline_size", 14)
	rotulo.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	rotulo.add_theme_color_override("font_color", Color(1.0, 0.93, 0.78))
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 40)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	capa.add_child(rotulo)
	await _espera(0.1)
	if OS.get_environment("EXPLORA") != "":                  # qué se ve de fondo hacia cada lado
		_otro(Vector3(2.4, 0, -1.6), 0.4)
		_otro(Vector3(-2.6, 0, -1.2), -0.5)
		for k in 8:
			var g := 45.0 * k
			_gato(g, 5.0)
			_al_hombro()
			await _espera(0.4)
			_al_hombro()
			await _sacar("%s/x_%d.jpg" % [guion, k])
		return
	await _escenas()


## Pone al gato a `d` bloques en la dirección `g` (grados, 0 = hacia +z) y mirando al centro.
func _gato(g: float, d: float) -> void:
	var p := centro + Vector3(sin(deg_to_rad(g)), 0, cos(deg_to_rad(g))) * d
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(p))
	actor._angulo = deg_to_rad(g) + PI
	actor.modelo.rotation.y = actor._angulo
	var e := Estados.de(actor)
	e.quitar_malos()
	e.activos.clear()


## Corte: uno nuevo en `p` mirando a `giro`, en calma o peleando.
func _escena(texto: String, p: Vector3, giro: float, pelea := false) -> void:
	for o in otros:
		if is_instance_valid(o):
			o.free()
	otros.clear()
	_nuevo_leon()
	for c in arena.get_children():                         # lo que quedó en el aire de la escena anterior
		if c is Luz.Chorro or c is Luz.Cinta or c is Kit.Animado:
			c.free()
	for c in control.get_children():
		if c.get_script() != null and str(c.get_script().resource_path).contains("numero"):
			c.free()
	var k = leon._kit
	leon.global_position = _piso(centro + p)
	leon.origen = leon.global_position
	leon._destino = leon.global_position
	leon._espera = 99.0
	leon._angulo = deg_to_rad(giro)
	leon._modelo.rotation.y = leon._angulo
	leon._enfriamiento = 99.0
	leon._estado = "caza" if pelea else "paseo"
	k._estado = leon._estado
	k._antes = leon.global_position
	k._v = 0.0
	k._descanso = 99.0
	k._tocar("Idle", 0.0)
	_quieto_kit(k)
	rotulo.text = texto


## Un gesto desde el segundo `s`.
func _gesto(o: Node3D, clip: String, s := 0.0, suena := true) -> void:
	var k = o._kit
	k._una_vez(clip, k.GESTO, 0.0, 1.0, 0.0, str(k.gestos[clip][1]) if suena and k.gestos.has(clip) else "")
	k._t = s
	k.anim.seek(s, true)
	k._debe = 0.0


## Para que aguante los golpes de la escena sin morirse (y que la barra se vea casi llena).
func _aguanta(o: Node3D, cuanta := 60000.0) -> void:
	o.vida_max = cuanta
	o.vida = cuanta
	o._kit._vida = cuanta
	if o._barra != null:
		o._barra.max_value = cuanta
		o._barra.value = cuanta


## La cámara fija mira a un punto (medido desde el centro) y se va corriendo despacio.
var fija := {}
var _t_escena := 0.0
var _dura_escena := 1.0

func _camara(foco: Vector3, giro: float, altura: float, d: float, giro2 := INF, d2 := INF, foco2 := Vector3.INF, fov := 50.0) -> void:
	_desde_el_jugador(false)
	fija = {"foco": foco, "foco2": foco if foco2 == Vector3.INF else foco2, "g": giro, "g2": giro if giro2 == INF else giro2, "alt": altura, "d": d, "d2": d if d2 == INF else d2, "fov": fov}


func _seguir(_dt: float, _corte_ := false) -> void:
	if fija.is_empty():
		return
	cam.fov = float(fija.fov)
	var f := clampf(_t_escena / maxf(0.1, _dura_escena), 0.0, 1.0)
	f = f * f * (3.0 - 2.0 * f)
	_mirar(centro + (fija.foco as Vector3).lerp(fija.foco2, f), deg_to_rad(lerpf(fija.g, fija.g2, f)), deg_to_rad(fija.alt), lerpf(fija.d, fija.d2, f))


func _toma_de(s: float, hacer := Callable()) -> void:
	_dura_escena = s
	_t_escena = 0.0
	_seguir(0.0, true)
	await _rodar(s, func(t: float) -> void:
		_t_escena = t
		if hacer.is_valid():
			hacer.call(t))


## Desde la cámara de verdad del juego, atrás del gato. corre: cuánto se gira (radianes) para que el gato no tape al cangrejo.
var _corre := 0.0

func _al_hombro(d := 2.0, corre := 0.0) -> void:
	fija = {}
	_corre = corre
	_desde_el_jugador()
	hombro.mirar_giro = actor._angulo + PI + corre
	hombro.mirar_incl = hombro.INCL_DETRAS
	hombro.dist_detras = d
	hombro._seguir_detras(1.0)


## En las escenas nadie hace nada que no diga el guion.
func _nada() -> void:
	actor.entrada = Vector2.ZERO
	if actor._ocio != null:                                # peleando no se sienta a lamerse
		actor._ocio.animar(0.0, false, actor)
	leon._enfriamiento = 99.0
	_quieto_kit(leon._kit)


## Las tomas, en orden. SOLO=arpon,contra graba nada más que esas (para probar).
func _escenas() -> void:
	Son.zona("puerto")
	var solo_ := OS.get_environment("SOLO")
	if solo_ == "quema":                                     # su fuego, con lo que va quitando a la vista
		await _toma_quema()
	for q in TOMAS:
		if solo_ == "" or q in solo_.split(","):
			await call("_toma_" + q)


## Así viven.
func _toma_vida() -> void:
	_escena("Cangrejo boxeador · Nv %d\nEntrena en Puerto Sardina" % int(ficha.nivel), Vector3(-0.2, 0, 0.2), 176.0)
	_gesto(leon, "Cuerda", 0.55)
	_gesto(_otro(Vector3(2.0, 0, 0.9), deg_to_rad(204)), "Descansa", 0.9, false)
	_gesto(_otro(Vector3(-2.3, 0, 0.7), deg_to_rad(160)), "Sombra", 0.0, false)
	for o in otros + [leon]:
		o.jugador = null
	_gato(180.0, 14.0)
	_camara(Vector3(-0.1, 0.72, 0.2), 196.0, 7.0, 5.0, 172.0, 3.9)
	await _toma_de(3.6)


## Te vio.
func _toma_te_vio() -> void:
	_escena("Cuando te ve, choca los guantes", Vector3.ZERO, 180.0, true)
	_gato(184.0, 4.8)
	_camara(Vector3(0, 0.78, 0), 190.0, 4.0, 3.3, 185.0, 2.6)
	leon._kit._hacer("sorpresa", 0.0)
	await _toma_de(1.40, func(_t: float) -> void: _nada())


## Gancho arpón: se corre a tiempo.
func _toma_arpon() -> void:
	_escena("Gancho arpón\nLa franja se pone roja: hazte a un lado", Vector3.ZERO, 180.0, true)
	_gato(180.0, 5.4)
	_camara(Vector3(0.0, 0.85, -0.9), 128.0, 7.0, 4.0, 112.0, 7.0, Vector3(0, 0.85, -3.0))
	_empezar("arpon")
	await _toma_de(1.85, func(t: float) -> void:
		_nada()
		_andar(Vector3(-1, 0, 0.0) * (1.0 if t > 1.02 and t < 1.62 else 0.0)))
	rotulo.text = "Gancho arpón\nY sopla el guante"
	_camara(Vector3(0, 0.88, -0.25), 158.0, 4.0, 2.5, 168.0, 2.2)
	await _toma_de(1.05, func(_t: float) -> void: _nada())


## Y si no, te atraviesa.
func _toma_arpon_yo() -> void:
	_escena("Si te quedas en la línea, te atraviesa", Vector3.ZERO, 180.0, true)
	_gato(180.0, 5.6)
	_al_hombro(1.9, 0.17)
	_empezar("arpon")
	await _toma_de(2.3, func(_t: float) -> void: _nada())


## Perla de marea.
func _toma_perla() -> void:
	_escena("Perla de marea\nMoja, frena y empuja", Vector3.ZERO, 180.0, true)
	_gato(180.0, 5.0)
	_camara(Vector3(0.0, 0.85, -1.5), 234.0, 8.0, 5.2, 248.0, 6.4, Vector3(0, 0.85, -3.2))
	_empezar("perla")
	await _toma_de(2.7, func(_t: float) -> void: _nada())


func _toma_perla_yo() -> void:
	_escena("Sal del círculo antes de que llegue", Vector3.ZERO, 180.0, true)
	_gato(180.0, 5.0)
	_al_hombro(1.9, 0.17)
	_empezar("perla")
	await _toma_de(2.5, func(t: float) -> void:
		_nada()
		_andar(Vector3(0.25, 0, -1).normalized() * (1.0 if t > 0.95 and t < 1.65 else 0.0)))


## Uppercut de fuego.
func _toma_fuego() -> void:
	_escena("Uppercut de fuego\nRaspa el guante, se le prende y sube girando", Vector3.ZERO, 180.0, true)
	_gato(180.0, 1.2)
	_camara(Vector3(0, 0.85, -0.4), 128.0, 5.0, 4.2, 112.0, 5.8, Vector3(0, 1.45, -0.5))
	_empezar("fuego")
	await _toma_de(2.5, func(_t: float) -> void: _nada())


func _toma_quema() -> void:
	_escena("Cangrejo boxeador · Uppercut de fuego", Vector3.ZERO, 180.0, true)
	_gato(180.0, 1.2)
	_camara(Vector3(0, 0.85, -0.6), 128.0, 7.0, 4.4, 108.0, 5.0, Vector3(0, 0.95, -0.9))
	_empezar("fuego")
	await _toma_de(4.4, func(_t: float) -> void:
		_nada()
		_marcador())


func _toma_fuego_yo() -> void:
	_escena("Si ves el círculo, aléjate", Vector3.ZERO, 180.0, true)
	_gato(180.0, 1.5)
	_al_hombro(1.9, 0.30)
	_empezar("fuego")
	await _toma_de(2.4, func(t: float) -> void:
		_nada()
		_andar(Vector3(0, 0, -1) * (1.0 if t > 0.35 and t < 1.0 else 0.0)))


## De cerca.
func _toma_combo() -> void:
	_escena("Combinación de cinco golpes", Vector3.ZERO, 180.0, true)
	_gato(180.0, 1.25)
	_camara(Vector3(0, 0.80, -0.60), 126.0, 7.0, 3.9, 112.0, 4.2, Vector3(0, 0.80, -1.0))
	_empezar("combo")
	await _toma_de(2.3, func(_t: float) -> void: _nada())


func _toma_pendulo() -> void:
	_escena("Péndulo: mientras se balancea, esquiva", Vector3.ZERO, 180.0, true)
	_aguanta(leon)
	_gato(180.0, 1.3)
	_camara(Vector3(0, 0.80, -0.65), 242.0, 7.0, 4.1, 256.0, 3.9)
	_empezar("pendulo")
	seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 3)      # que en la toma se vea alguna esquivada
	await _toma_de(2.7, func(t: float) -> void:
		_nada()
		if t > 0.15 and t < 2.0:
			actor.atacar())


func _toma_contra() -> void:
	_escena("A veces esquiva tu golpe y contesta", Vector3.ZERO, 180.0, true)
	_aguanta(leon, 4000.0)
	_gato(180.0, 1.35)
	_camara(Vector3(0, 0.80, -0.65), 122.0, 7.0, 4.1, 132.0, 3.8)
	var ya := [false]
	await _toma_de(3.2, func(t: float) -> void:
		_nada()
		if not ya[0]:
			ya[0] = leon._kit._nombre == "contra"
			leon._kit._prox_contra = 0.0
			seed(int(OS.get_environment("AZAR")) if OS.get_environment("AZAR") != "" else 1)
			if t > 0.1 and t < 0.6:
				actor.atacar()
		if t > 1.7 and t < 1.75:
			rotulo.text = "Y si le pegas seguido, cierra la guardia"
			if leon._kit._nombre != "cubre":
				leon._kit._hacer("cubre", 0.08)
		if t > 1.8 and t < 2.9:
			actor.atacar())


## Nocaut.
func _toma_nocaut() -> void:
	_escena("", Vector3.ZERO, 180.0, true)
	_gato(180.0, 1.3)
	_camara(Vector3(0, 0.70, -0.3), 240.0, 9.0, 4.0, 218.0, 3.0, Vector3(0, 0.42, 0.25))
	leon.vida = 20.0
	leon._kit._vida = 20.0
	await _toma_de(3.7, func(t: float) -> void:
		actor.entrada = Vector2.ZERO
		if leon._estado != "ko":
			_nada()
			leon.vida = minf(leon.vida, 20.0)
			if t > 0.2:
				actor.atacar()
		elif t > 1.0 and t < 1.5:
			_andar(Vector3(0.6, 0, -1).normalized()))


## Y si te gana.
func _toma_gana() -> void:
	_escena("Y si te gana, saca el cinturón", Vector3(0, 0, 0.2), 180.0, true)
	_gato(158.0, 2.2)
	actor.poner_ko(true)
	_camara(Vector3(0.20, 0.80, -0.1), 204.0, 11.0, 4.9, 184.0, 3.6, Vector3(0.05, 0.85, 0.1))
	await _toma_de(3.05)
