extends "res://pruebas/raton_ladron.gd"
## El Cocodrilo tirano, jefe del Pantano Pulga, en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/cocodrilo_tirano.tscn y darle F6.
##   1 remazo · 2 mordida · 3 coletazo · 4 tunda · 5 golf con el sapo · 6 giro de la muerte · 7 panzazo · 8 rabieta
##   9 fauces · 0 luciérnagas · Z burbuja · X ola de barro · B lluvia de sapos · N corona gigante
##   T le pegan · Y lo aturden · F lo deja a media vida · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): cada ataque contra uno que se queda y contra uno que se corre cuando ve la marca, de cerca y de lejos; que los cuatro
## que sujetan suelten solos, a tiempo y dejen al jugador como estaba; y que en total no quite más que el cocodrilo de antes.
## Fotos: FOTOS=/carpeta "TOMAS=burbuja:2.9:-60:10:9,Trono:3:-30:8:7"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1 o 2). HORA = 0..1 (0.25 = mediodía).
## Video: PELEA=60 [MUNDO=1] [AZAR=3]   el gato pelea solo (segundos).

const TODOS := ["mordida", "coletazo", "tunda", "sapazo", "giro", "panzazo", "ira", "fauces", "luciernagas", "burbuja", "marea", "sapos", "corona"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo]
const QUITA := {
	"mordida": [2.4, 1.7, Vector3.BACK, 0.8], "coletazo": [2.0, 1.3, Vector3.BACK, 0.7], "tunda": [2.4, 2.2, Vector3.BACK, 1.2],
	"sapazo": [4.5, 1.6, Vector3.RIGHT, 0.6], "giro": [2.6, 1.8, Vector3.RIGHT, 0.7], "panzazo": [3.5, 1.9, Vector3.RIGHT, 0.8],
	"ira": [2.4, 0.8, Vector3.BACK, 0.9], "fauces": [3.2, 1.8, Vector3.RIGHT, 0.7], "luciernagas": [4.0, 1.7, Vector3.RIGHT, 0.6],
	"burbuja": [4.0, 1.5, Vector3.RIGHT, 0.6], "marea": [3.0, 1.6, Vector3.RIGHT, 0.8], "sapos": [3.0, 1.65, Vector3.BACK, 1.2],
	"corona": [3.0, 2.1, Vector3.RIGHT, 0.7],
}

var _linea := ""
var _filmando := false


func _init() -> void:
	quien = "cocodrilo"
	dist = 8.0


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
		if not solo:
			raton._kit._pausa = 9.0
			if not raton._kit.ocupado():
				raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 1.2, 0), ang, alt, dist)
		letrero.text = "Cocodrilo tirano · vida %d %% · calidad %d · %s\n1 remazo  2 mordida  3 coletazo  4 tunda  5 golf  6 giro  7 panzazo  8 rabieta\n9 fauces  0 luciérnagas  Z burbuja  X ola  B lluvia  N corona\nT le pegan  Y lo aturden  F media vida  V gana  M lo derrota  G gesto   P pelea solo: %s   C calidad" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, raton._kit._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo or not is_instance_valid(raton) or raton._estado == "ko":
		super(ev)
		return
	var kit = raton._kit
	var cual := [KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_Z, KEY_X, KEY_B, KEY_N].find(ev.keycode)
	if ev.keycode == KEY_1 or cual >= 0:
		if kit._que < kit.GOLPE:
			raton._estado = "caza"
			if cual < 0:
				_golpe("Remazo")
			else:
				kit._hacer(TODOS[cual], 0.12)
		return
	match ev.keycode:
		KEY_T:
			raton.recibir_golpe(int(raton.vida_max * 0.02))
		KEY_Y:
			Estados.de(raton).aplicar("aturdido", 2.0)
		KEY_F:
			raton.recibir_golpe(int(maxf(0.0, raton.vida - raton.vida_max * 0.48)))
		KEY_V:
			kit._hacer("gana")
		KEY_M:
			raton.recibir_golpe(int(raton.vida_max))
		KEY_G, KEY_P, KEY_C, KEY_SPACE:
			super(ev)


## Deja al cocodrilo quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	var aguante := Estados.si_hay(actor)                  # cada prueba parte de cero: que el agarre de la anterior no lo deje «firme»
	if aguante != null:
		aguante.firme_hasta = 0.0
		aguante._racha_desde = -1.0
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._soltar()
	kit._pausa = 999.0
	kit._tregua = 0.0
	kit._espera.clear()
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
	_mirar(centro + Vector3(0, 1.2, 0), -0.8, 0.3, 9.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var usa: Array = ["Impacto", "Impacto_fuerte", "Aturdido", "Muerte", "Idle", "Guardia", "Caminar", "Correr"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := ["tirano_muere", kit.paso_sonido]
	for a in kit.acciones.values():
		usa.append(a[0])
		sonidos.append(a[3])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	var faltan := usa.filter(func(c: String) -> bool: return not kit.anim.has_animation(c))
	var mudos := sonidos.filter(func(s: String) -> bool: return s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s))
	var sin_uso := Array(kit.anim.get_animation_list()).filter(func(c: String) -> bool: return c not in usa)
	_ok(faltan.is_empty() and mudos.is_empty() and sin_uso.is_empty(), "no le falta ninguna animación %s ni sonido %s, y las usa todas %s" % [str(faltan), str(mudos), str(sin_uso)])
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/cocodrilo/modelo.glb"), "no quedó el modelo viejo de celular")

	print("remazo, con el jugador quieto:")
	_acomodar(2.4)
	await _espera(0.3)
	var v0: float = actor.vida
	var cuando := [-1.0, 0.0]
	_golpe("Remazo")
	await _espera(1.6, func(t: float) -> void:
		if cuando[0] < 0.0 and actor.vida < v0:
			cuando[0] = t
			cuando[1] = kit._t)
	var q: float = (v0 - actor.vida) / ataque
	_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.55) < 0.06, "pega a los %.2f s (la animación va en su segundo %.2f; pega en el 0.755) y quita %.2f veces su ataque" % [cuando[0], cuando[1], q])

	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in TODOS:
		var linea := ""
		var bien := true
		for corre in [false, true]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.4)
			v0 = actor.vida
			var fijo := float(kit.PLAN[k][0])
			var desde := -1.0
			var iba := v0
			var cuantos := 0
			var primero := -1.0
			var empezo: bool = kit._hacer(k, 0.12)
			var t := 0.0
			var quieto_ := 0.0
			while kit._nombre == k and t < 9.0:
				await get_tree().process_frame
				t += get_process_delta_time()
				actor.entrada = Vector2.ZERO
				if not actor.puede_mover_estados:
					quieto_ += get_process_delta_time()
				if corre:
					if desde < 0.0 and kit._t >= fijo:
						desde = t + 0.25                         # lo que tarda uno en reaccionar
					if desde > 0.0 and t >= desde and t < desde + float(QUITA[k][3]):
						_andar(QUITA[k][2])
				if actor.vida < iba:
					iba = actor.vida
					cuantos += 1
					primero = t if primero < 0.0 else primero
			actor.entrada = Vector2.ZERO
			q = (v0 - actor.vida) / ataque
			var se_espera: float = float(QUITA[k][1])
			if corre:
				bien = bien and q <= se_espera * 0.5 and quieto_ == 0.0
				linea += " · corriéndose %.2f" % q
			else:
				var debe: float = kit._tarda(k, float(kit.AGARRES[k][0]), float(kit.AGARRES[k][1])) if kit.AGARRES.has(k) else 0.0
				bien = bien and empezo and q >= se_espera * 0.84 and q <= se_espera * 1.16 and absf(quieto_ - debe) < 0.06 and quieto_ < 1.25
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)%s" % [t, primero, q, cuantos, se_espera, "" if debe == 0.0 else ", aturde %.2f s" % quieto_]
		_ok(bien, "%-12s %s" % [k, linea])
	await _lejos(kit, ataque)
	await _sujetado(kit)
	await _lo_demas()
	print("OK Cocodrilo tirano" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Los mágicos (y el golf) caen donde está el jugador: lo que se ve tiene que estar ahí cuando pega.
func _lejos(kit, ataque: float) -> void:
	print("de cerca y de lejos, el efecto cae donde está el jugador:")
	var pieza := {"sapazo": ["PajeB", 2.14], "fauces": ["FxFauceA", 2.20], "luciernagas": ["FxFlor0", 3.13], "burbuja": ["FxPompaB", 2.30], "marea": ["FxOla", 2.45], "sapos": ["FxSapito2", 2.05], "corona": ["Corona", 2.20]}
	for k in kit.ALCANZA:
		var linea := ""
		var bien := true
		for d in [2.0, 4.5, minf(7.0, float(kit.PLAN[k][1]) + float(kit.ALCANZA[k][1]))]:
			_acomodar(d)
			await _espera(0.4)
			var v0: float = actor.vida
			kit._hacer(k, 0.12)
			var hueso: int = kit.esq.find_bone(pieza[k][0])
			var lejos := [99.0]
			var t := await _hasta(9.0, func() -> bool:
				if absf(kit._t - float(pieza[k][1])) < 0.12 and kit._nombre == k:
					var p: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(hueso)).origin
					lejos[0] = minf(lejos[0], absf(p.z - centro.z - d))
				return kit._nombre != k)
			var q: float = (v0 - actor.vida) / ataque
			linea += "  a %.1f: quita %.2f, cae a %.2f" % [d, q, lejos[0]]
			bien = bien and t > 0.0 and q > float(QUITA[k][1]) * 0.6 and lejos[0] < 0.75
		_ok(bien, "%-12s%s" % [k, linea])
	_acomodar(3.0)                                          # después de un ataque de lejos, los efectos vuelven a su lugar
	kit._hacer("marea", 0.1)
	await _espera(3.0)
	kit._soltar()
	await _espera(0.5)
	var fuera := 0
	for h in kit._sueltos:
		if kit.esq.get_bone_pose_scale(h).x > 0.05 and kit.esq.get_bone_pose_position(h).length() > 6.0:
			fuera += 1
	_ok(fuera == 0, "no queda ningún efecto lejos de él")


## Los cuatro que sujetan: si algo lo corta, el jugador queda suelto y su cuerpo en su lugar.
func _sujetado(kit) -> void:
	print("lo que no debe quedar mal cuando tiene agarrado al jugador:")
	for k in kit.AGARRES:
		var linea := ""
		var bien := true
		for como in ["termina solo", "lo aturden", "el jugador cae", "muere"]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.6)
			var antes: Transform3D = actor.modelo.transform
			kit._hacer(k, 0.12)
			var agarra: float = await _hasta(5.0, func() -> bool: return kit._presa != null)
			await _espera(0.35)
			var movido: float = (actor.modelo.transform.origin - antes.origin).length() + absf(actor.modelo.transform.basis.y.angle_to(Vector3.UP))
			match como:
				"lo aturden":
					raton.get_node("Estados").aplicar("aturdido", 1.0, 0.0, actor.global_position)
				"el jugador cae":
					actor.ko = true
				"muere":
					raton.recibir_golpe(int(raton.vida_max) + 1)
			var solto: float = await _hasta(3.0, func() -> bool: return kit._presa == null)
			actor.ko = false
			await _espera(0.5)
			var chueco: float = actor.modelo.transform.basis.y.normalized().angle_to(Vector3.UP) + absf(actor.modelo.position.y) + Vector2(actor.modelo.position.x, actor.modelo.position.z).length()
			var tendido := PI / 2.0 if como == "el jugador cae" else 0.0          # al que derrotó lo deja tendido
			bien = bien and agarra > 0.0 and movido > 0.03 and solto >= 0.0 and solto < 1.7 and absf(chueco - tendido) < 0.05 and actor.modelo.visible
			actor.modelo.rotation.x = 0.0
			linea += "  %s: %.2f s, queda %.2f" % [como, solto, chueco]
			if como == "muere":
				raton.free()
				raton = _otro()
				kit = raton._kit
				await _espera(0.2)
		_ok(bien, "%-8s%s" % [k, linea])


func _lo_demas() -> void:
	var ataque := float(ficha.ataque)
	var kit = raton._kit
	print("lo encuentra, corre, se burla y gana:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 5)))
	var vistos := {}
	await _espera(2.0, func(_t: float) -> void: vistos[kit._clip] = true)
	_ok(vistos.has("Te_vio"), "lo ve y lo señala: %s" % str(vistos.keys()))
	_acomodar(2.4)
	actor.colocar(_piso(centro + Vector3(0, 0, 10)))
	vistos.clear()
	await _espera(2.0, func(_t: float) -> void: vistos[kit._clip] = true)
	_ok(vistos.has("Correr"), "lo persigue: %s, a %.2f de velocidad" % [str(vistos.keys()), kit.anim.speed_scale])
	_acomodar(2.4)
	await _espera(0.2)
	actor.ko = true
	await _espera(0.4)
	_ok(kit._clip == "Celebra", "derrotó al jugador: %s" % kit._clip)
	actor.ko = false

	print("le pegan y lo frenan:")
	_acomodar(2.4)
	await _espera(0.4)
	raton.recibir_golpe(50)
	await _espera(0.1)
	var uno: String = kit._clip
	await _espera(1.9)
	raton.recibir_golpe(int(raton.vida_max * 0.08))
	await _espera(0.1)
	_ok(uno == "Impacto" and kit._clip == "Impacto_fuerte", "un golpe: %s, uno grande: %s" % [uno, kit._clip])
	await _espera(2.2)
	for q in ["aturdido", "congelado"]:
		_acomodar(3.0)
		kit._hacer("corona")
		await _espera(0.9)
		var v1: float = actor.vida
		raton.get_node("Estados").aplicar(q, 0.9, 0.0, actor.global_position)
		await _espera(0.4)
		var clip: String = kit._clip
		kit._pausa = 99.0
		await _espera(1.8)
		_ok(not kit.ocupado() and actor.vida == v1 and kit._clip == "Guardia", "%s en plena corona: la pierde, hace %s y después sigue (%s)" % [q, clip, kit._clip])

	print("quieto, 90 segundos:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	var manso: Dictionary = raton.datos
	raton.datos = manso.duplicate()
	raton.datos.agresivo = false
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	var cuenta := {}
	await _espera(90.0, func(_t: float) -> void: cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01))
	_ok(cuenta.has("Caminar") and cuenta.has("Idle") and cuenta.size() >= 5, "segundos en cada animación: %s" % str(cuenta))

	print("qué malla se dibuja:")
	raton._espera = 999.0
	raton.global_position = centro                          # venía de pasear: la distancia se mide desde acá
	raton._destino = centro
	kit._descanso = 999.0
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [4.0, 9.0, 40.0]:
			cam.position = centro + Vector3(0, 1.2, -d)
			cam.look_at(centro + Vector3(0, 1.2, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n))
		_ok(ve[2].begins_with("Baja") and ve[0].begins_with("Media" if q == 3 else "Entera"), "calidad %d: a 4 · 9 · 40 bloques se ve %s" % [q, str(ve)])
	calidad = 0
	_mirar(centro + Vector3(0, 1.2, 0), -0.8, 0.3, 9.0)

	print("muere, también en pleno salto:")
	for como in ["parado", "saltando"]:
		raton.free()
		raton = _otro()
		kit = raton._kit
		_acomodar(4.0)
		await _espera(0.3)
		if como == "saltando":
			kit._hacer("panzazo")
			await _espera(1.6)
		var alto: float = kit.sube
		raton.recibir_golpe(int(raton.vida_max) + 1)
		var clips := []
		var t := await _hasta(12.0, func() -> bool:
			if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != kit._clip):
				clips.append(kit._clip)
			return not is_instance_valid(raton))
		_ok(clips == ["Muerte"] and t > 4.8 and t < 5.8 and (alto > 0.8) == (como == "saltando"), "%s (a %.1f bloques): %s y desaparece a los %.1f s" % [como, alto, str(clips), t])
		raton = _otro()

	print("pelea entera contra un jugador que se queda quieto, 120 segundos (y por la mitad de la vida, enfurecido):")
	for media in [false, true]:
		_nuevo()
		kit = raton._kit
		_acomodar(2.5)
		kit._pausa = 1.0
		raton._enfriamiento = 0.0
		if media:
			raton.vida = raton.vida_max * 0.45
			kit._vida = raton.vida
		cuenta.clear()
		var antes := [""]
		var peor := [0.0]
		var ventana := []
		var trabas := []
		var tapado := [0.0]
		var v0: float = actor.vida
		var vida: float = raton.vida
		await _espera(120.0, func(s: float) -> void:
			var ahora: String = kit._clip if kit._que >= kit.GOLPE else ""
			if ahora != antes[0] and ahora != "":
				cuenta[ahora] = int(cuenta.get(ahora, 0)) + 1
				if kit.AGARRES.has(kit._nombre):
					trabas.append(s)
			if OS.get_environment("LINEA") != "" and kit._clip != _linea:
				_linea = kit._clip
				print("      %6.2f  %-20s a %.1f bloques, vida quitada %.1f, pausa %.1f, enfr %.1f" % [s, kit._clip, kit._plano(actor.global_position - raton.global_position).length(), (v0 - actor.vida) / ataque, kit._pausa, raton._enfriamiento])
			antes[0] = ahora
			if not actor.puede_mover_estados:
				tapado[0] += get_process_delta_time()
			ventana.append([s, actor.vida])
			while float(ventana[0][0]) < s - 10.0:
				ventana.pop_front()
			peor[0] = maxf(peor[0], (float(ventana[0][1]) - actor.vida) / ataque)
			raton.vida = vida
			kit._vida = vida
			raton.origen = raton.global_position)              # a este jugador lo empujan y no vuelve: que no lo dé por perdido
		var veces: float = (v0 - actor.vida) / ataque
		var junto := 999.0
		for i in range(1, trabas.size()):
			junto = minf(junto, float(trabas[i]) - float(trabas[i - 1]))
		var hizo: int = cuenta.keys().filter(func(c: String) -> bool: return c != "Te_vio").size()
		_ok(hizo >= (13 if media else 9) and veces <= 62.0 and veces >= 36.0 and junto > 12.0 and tapado[0] < 12.0, "%s le quitó %.1f veces su ataque (el de antes, 60); en los peores 10 segundos, %.1f. Lo sujetó %d veces, separadas por %.0f s o más; en total no se pudo mover %.1f s. Usó %s" % [
				"enfurecido" if media else "tranquilo", veces, peor[0], trabas.size(), junto, tapado[0], str(cuenta)])
	await _espera(3.0)
	raton.free()
	await _espera(4.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)

	print("el Caimán de la selva sigue como era, y los dos sueltan la escama:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == "caiman":
			raton = _otro(Vector3.ZERO, f)
			var malla := raton._escena_modelo.resource_path as String
			_ok(raton._kit == null and malla.contains("/cocodrilo_antiguo/") and str(f.modelo) == "cocodrilo", "%s: %s" % [f.nombre, malla])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/cocodrilo_antiguo/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
			raton.free()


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
	if OS.get_environment("VIDA") != "":
		raton.vida = raton.vida_max * float(OS.get_environment("VIDA"))
		kit._vida = raton.vida
	var t := 0.0
	var vio := ""
	var corre := false
	var lado := Vector3.ZERO
	var pega := 0.0
	var foco := centro + Vector3(0, 1.3, 0)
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
			corre = randf() < 0.55
			lado = d.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0) - d.normalized() * 0.5
		actor.entrada = Vector2.ZERO
		if t < 2.0 or raton._estado == "ko":
			pass
		elif corre and kit.PLAN.has(vio) and kit._t > float(kit.PLAN[vio][0]) + 0.12 and kit._t < float(kit.PLAN[vio][0]) + 0.85:
			_andar(lado.normalized())
		elif d.length() > 2.3:
			_andar(d.normalized())
		elif pega <= 0.0:
			pega = 1.0
			actor._angulo = atan2(d.x, d.z)
			actor.atacar()
		var quiere: Vector3 = raton.global_position.lerp(actor.global_position, 0.45) + Vector3(0, 1.4, 0)
		foco = foco.lerp(quiere, 1.0 - exp(-3.0 * dt))
		if d.length() > 1.2:                                    # del lado del gato y un poco al costado: a él se le ve la cara
			giro = lerp_angle(giro, atan2(-d.x, -d.z) - 0.72, 1.0 - exp(-1.3 * dt))
		_mirar(foco, giro, 0.27, 8.4)
	get_tree().quit()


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
		_mirar(centro + Vector3(0, 1.2, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(float(q[6]) if q.size() > 6 else 3.0)
		await _espera(0.6)
		if raton._kit.golpes.has(cual):
			_golpe(cual)
		elif raton._kit.acciones.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre":
			actor.colocar(_piso(centro + Vector3(0, 0, 12)))
			raton.origen = centro + Vector3(0, 0, 12)
		elif raton._kit.anim.has_animation(cual):
			if raton._kit.gestos.has(cual):                    # los gestos son de cuando está tranquilo
				raton.datos = raton.datos.duplicate()
				raton.datos.agresivo = false
				raton._estado = "paseo"
				raton._kit._estado = "paseo"
				raton._espera = 99.0
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar((raton.global_position if cual == "corre" else centro.lerp(actor.global_position, 0.4)) + Vector3(0, 1.3, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
