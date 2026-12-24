extends "res://pruebas/raton_ladron.gd"
## El Pulpo vanidoso, jefe de Puerto Sardina, en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/pulpo_vanidoso.tscn y darle F6.
##   físicos   1 abanico · 2 cachetadas · 3 pirueta · 4 andanada · 5 cambio de look · 6 falda · 7 peinazo · 8 espejazo
##   mágicos   Mayús + 1 devuelve · 2 salón de espejos · 3 beso · 4 hipnosis · 5 perfume · 6 autógrafo · 7 reflejos · 8 ovación
##   9 y 0 bofetada y abanicazo (su golpe normal) · B berrinche · T le pegan · Y lo aturden · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): comprueba cada ataque (cuánto quita, que se pueda esquivar y que los que agarran sean un aturdimiento corto que se
## suelta solo), el espejo, el berrinche, que muera bien y que en total no quite más que el pulpo de antes.
## Fotos: FOTOS=/carpeta "TOMAS=salon:1.6:-60:10:7,Idle:2:-30:8:6"  (acción o animación : segundos : giro : altura : distancia de la cámara
##   [: calidad [: distancia del jugador]]). Con MUNDO=1 todo pasa en su muelle (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).
## Video: --write-movie con PELEA=60 [MUNDO=1] [AZAR=3]: el gato pelea solo (PELEA = segundos).

const FISICOS := ["abanico", "cachetadas", "pirueta", "andanada", "look", "falda", "peinazo", "espejazo"]
const MAGICOS := ["devuelve", "salon", "beso", "hipnosis", "perfume", "autografo", "reflejos", "ovacion"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo]
const QUITA := {
	"abanico": [2.2, 1.3, Vector3.RIGHT, 0.6], "cachetadas": [2.0, 1.74, Vector3.BACK, 0.6], "pirueta": [1.8, 1.65, Vector3.BACK, 0.7],
	"andanada": [3.0, 1.5, Vector3.RIGHT, 0.6], "look": [2.4, 1.4, Vector3.RIGHT, 0.6], "falda": [2.6, 1.8, Vector3.RIGHT, 0.7],
	"peinazo": [2.4, 1.3, Vector3.RIGHT, 0.6], "espejazo": [2.0, 1.5, Vector3.RIGHT, 0.6], "devuelve": [3.0, 1.35, Vector3.RIGHT, 0.5],
	"salon": [3.0, 1.84, Vector3.RIGHT, 0.7], "beso": [2.8, 1.5, Vector3.RIGHT, 0.5], "hipnosis": [3.0, 1.5, Vector3.RIGHT, 0.6],
	"perfume": [2.8, 1.68, Vector3.RIGHT, 0.7], "autografo": [2.6, 1.8, Vector3.BACK, 0.7], "reflejos": [2.6, 2.04, Vector3.RIGHT, 0.7],
	"ovacion": [2.8, 1.2, Vector3.RIGHT, 0.9], "berrinche": [1.8, 2.15, Vector3.BACK, 0.7],
}
## Los que lo agarran: [cuánto lo aturden (segundos), desde qué segundo del clip]
const ATURDE := {"look": 1.4, "falda": 1.2, "hipnosis": 1.4, "salon": 0.8}

var _linea := ""
var _filmando := false


func _init() -> void:
	quien = "pulpo"
	dist = 7.0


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
			kit._berrinche = true
			if not kit.ocupado():
				raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 1.3, 0), ang, alt, dist)
		letrero.text = "Pulpo vanidoso · vida %d %% · calidad %d · %s\n1 abanico  2 cachetadas  3 pirueta  4 andanada  5 cambio de look  6 falda  7 peinazo  8 espejazo  9 bofetada  0 abanicazo\nMayús: 1 devuelve  2 salón  3 beso  4 hipnosis  5 perfume  6 autógrafo  7 reflejos  8 ovación   B berrinche\nT le pegan  Y lo aturden  V gana  M lo derrota  G gesto   P pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, kit._clip, "sí" if solo else "no"]


func _unhandled_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey) or not ev.pressed or ev.echo or not is_instance_valid(raton) or raton._estado == "ko":
		super(ev)
		return
	var kit = raton._kit
	var n: int = ev.keycode - KEY_1 if ev.keycode != KEY_0 else 9
	if n >= 0 and n <= 9:
		if kit._que >= kit.GOLPE:
			return
		raton._estado = "caza"
		if n >= 8:
			_golpe(["Bofetada_D", "Abanicazo"][n - 8])
		else:
			kit._hacer((MAGICOS if ev.shift_pressed else FISICOS)[n], 0.12)
		return
	match ev.keycode:
		KEY_B:
			kit._hacer("berrinche", 0.1)
		KEY_T:
			raton.recibir_golpe(int(raton.vida_max * 0.04))
		KEY_Y:
			Estados.de(raton).aplicar("aturdido", 2.0)
		KEY_V:
			kit._hacer("gana")
		KEY_M:
			raton.recibir_golpe(int(raton.vida_max))
		KEY_G, KEY_P, KEY_C, KEY_SPACE:
			super(ev)


## Deja al pulpo quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	var aguante := Estados.si_hay(actor)                  # cada prueba parte de cero: que el agarre de la anterior no lo deje «firme»
	if aguante != null:
		aguante.firme_hasta = 0.0
		aguante._racha_desde = -1.0
	kit._soltar()
	kit._sale = Vector3.ZERO
	raton._pivote.position = Vector3.ZERO
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._pausa = 999.0
	kit._berrinche = true
	kit._furioso = false
	raton.mult_furia = 1.0
	kit._antes = centro
	kit._v = 0.0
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


func _aturdido() -> bool:
	var e := Estados.si_hay(actor)
	return e != null and e.tiene("aturdido")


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
	_mirar(centro + Vector3(0, 1.2, 0), -0.8, 0.3, 8.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null and kit._velos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 2])
	var faltan := []
	var mudos := []
	var usa: Array = ["Impacto", "Impacto_fuerte", "Aturdido", "Muerte", "Idle", "Guardia", "Caminar", "Correr"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := ["pulpo_muere", kit.paso_sonido]
	for a in kit.acciones.values():
		usa.append(a[0])
		sonidos.append(a[3])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	for c in usa + kit.con_efectos:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	for s in sonidos:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	var sin_uso := []
	for c in kit.anim.get_animation_list():
		if c not in usa:
			sin_uso.append(c)
	_ok(sin_uso.is_empty(), "usa todas sus animaciones %s" % str(sin_uso))
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/pulpo/modelo.glb"), "no quedó el modelo viejo de celular")

	print("golpes normales, con el jugador quieto:")
	for g in kit.golpes:
		_acomodar(2.0)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0]
		var en_pega := [0.0]
		_golpe(g)
		await _espera(1.6, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				en_pega[0] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.44) < 0.06, "%-11s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in QUITA:
		var linea := ""
		var bien := true
		for corre in [false, true]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.4)
			var v0: float = actor.vida
			var fijo := float(kit.PLAN[k][0]) if k != "berrinche" else 1.0
			var desde := -1.0
			var iba := v0
			var cuantos := 0
			var primero := -1.0
			var aturde := 0.0
			var tapado := 0.0
			var lejos := 0.0
			var empezo: bool = kit._hacer(k, 0.12)
			var t := 0.0
			while (kit._nombre == k or _aturdido()) and t < 9.0:
				await get_tree().process_frame
				var dt := get_process_delta_time()
				t += dt
				aturde += dt if _aturdido() else 0.0
				tapado += dt if not actor.modelo.visible else 0.0
				lejos = maxf(lejos, kit._plano(raton.global_position - centro).length())
				actor.entrada = Vector2.ZERO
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
			var q: float = (v0 - actor.vida) / ataque
			var espera_: float = float(QUITA[k][1])
			if corre:
				bien = bien and q <= espera_ * 0.5 and aturde == 0.0 and tapado == 0.0
				linea += " · corriéndose %.2f, sigue a los %.1f s" % [q, t]
			else:
				bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14 and absf(aturde - float(ATURDE.get(k, 0.0))) < 0.13 and tapado <= aturde + 0.05
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)" % [t, primero, q, cuantos, espera_]
				if aturde > 0.0:
					linea += ", aturde %.2f s (tapado %.2f)" % [aturde, tapado]
			bien = bien and actor.modelo.visible and kit._sale == Vector3.ZERO and raton._pivote.position.length() < 0.01
		_ok(bien, "%-12s %s" % [k, linea])

	print("lo que no debe quedar mal con el jugador agarrado:")
	for k in ["look", "falda"]:
		for como in ["lo aturden", "lo derrotan", "al jugador le quitan el aturdimiento", "derrota al jugador"]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.4)
			kit._hacer(k, 0.12)
			var agarra: float = await _hasta(4.0, func() -> bool: return kit._oculta)
			await _espera(0.1)
			var escondido: bool = not actor.modelo.visible
			match como:
				"lo aturden":
					raton.get_node("Estados").aplicar("aturdido", 1.0, 0.0, actor.global_position)
				"lo derrotan":
					raton.recibir_golpe(int(raton.vida_max) + 1)
				"al jugador le quitan el aturdimiento":
					actor.get_node("Estados").activos["aturdido"]["hasta"] = -1.0
				"derrota al jugador":
					actor.ko = true
			await _espera(0.25)
			_ok(agarra > 0.0 and escondido and actor.modelo.visible, "%s, %s: el jugador vuelve a verse" % [k, como])
			actor.ko = false
			if como == "lo derrotan":
				raton.free()
				raton = _otro()
				kit = raton._kit
				await _espera(0.2)

	print("el espejo:")
	var con := []
	for pegan in [0, 3]:
		_acomodar(3.0)
		await _espera(0.4)
		kit._hacer("devuelve", 0.12)
		await _hasta(3.0, func() -> bool: return kit._t > 0.75)
		var vida0: float = raton.vida
		for i in pegan:
			raton.recibir_golpe(1000)
			await _espera(0.08)
		con.append(vida0 - raton.vida)
		var v0: float = actor.vida
		await _hasta(5.0, func() -> bool: return kit._nombre != "devuelve")
		con.append((v0 - actor.vida) / ataque)
	_ok(con[2] > 500.0 and con[2] < 1000.0 and con[3] > con[1] * 1.4, "tres golpes de 1000 le quitan %d y los devuelve: pega %.2f en vez de %.2f" % [con[2], con[3], con[1]])

	print("con la mitad de la vida, el berrinche (una sola vez):")
	_acomodar(2.5)
	kit._berrinche = false
	kit._pausa = 0.0
	raton._enfriamiento = 0.0
	raton.vida = raton.vida_max * 0.49
	kit._vida = raton.vida
	var hizo := []
	await _espera(30.0, func(_t: float) -> void:
		raton.vida = maxf(raton.vida, raton.vida_max * 0.45)
		if kit._nombre != "" and (hizo.is_empty() or hizo[-1] != kit._nombre):
			hizo.append(kit._nombre)
		raton.origen = raton.global_position)
	_ok(hizo.count("berrinche") == 1 and hizo.find("berrinche") <= 1 and is_equal_approx(raton.mult_furia, 1.25), "hizo %s" % str(hizo))

	print("le pegan, lo frenan:")
	_acomodar(1.8)
	raton.puede_mover_estados = false
	await _espera(0.6)                                      # (venía de pelear fuera de la vista de la cámara)
	raton.recibir_golpe(10)
	await _espera(0.1)
	_ok(kit._clip == "Impacto", "un golpe: %s" % kit._clip)
	await _espera(1.0)
	raton.recibir_golpe(int(raton.vida_max * 0.5))
	await _espera(0.1)
	_ok(kit._clip == "Impacto_fuerte", "uno grande: %s" % kit._clip)
	await _espera(2.4)
	_ok(kit._clip == "Guardia", "y vuelve a estar en guardia (%s)" % kit._clip)
	for k in ["falda", "ovacion"]:
		_acomodar(2.6)
		kit._hacer(k, 0.1)
		await _espera(1.0)
		raton.get_node("Estados").aplicar("aturdido", 0.9, 0.0, actor.global_position)
		await _espera(0.2)
		_ok(kit._clip == "Aturdido" and not kit.ocupado() and raton._pivote.position.length() < 0.01, "aturdido en plena %s: la pierde y hace %s" % [k, kit._clip])
		await _espera(1.5)

	print("qué malla se dibuja:")
	for q in 4:
		_nuevo()
		kit = raton._kit
		raton._espera = 999.0
		kit._descanso = 999.0
		actor.colocar(_piso(centro + Vector3(0, 0, 9)))
		raton.poner_calidad(q)
		var ve := []
		for d in [4.0, 9.0, 22.0, 60.0]:
			cam.position = centro + Vector3(0, 1.6, -d)
			cam.look_at(centro + Vector3(0, 1.4, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[0].begins_with("Media" if q == 3 else "Entera") and ve[3].begins_with("Baja") and ve[0].count("/") == 0, "calidad %d: a 4 · 9 · 22 · 60 bloques se ve %s" % [q, str(ve)])
	_mirar(centro + Vector3(0, 1.2, 0), -0.8, 0.3, 8.0)

	print("quieto, 60 segundos:")
	var cuenta := {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	await _espera(60.0, func(_t: float) -> void:
		cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01))
	_ok(cuenta.has("Idle") and cuenta.size() >= 3 and not cuenta.has("Guardia"), "segundos en cada animación: %s" % str(cuenta))

	print("pelea entera contra un jugador que se queda quieto, 120 segundos (y por la mitad de la vida, enfurecido):")
	for media in [false, true]:
		_nuevo()
		kit = raton._kit
		_acomodar(2.5)
		kit._pausa = 1.0
		kit._berrinche = false
		raton._enfriamiento = 0.0
		if media:
			raton.vida = raton.vida_max * 0.45
			kit._vida = raton.vida
		cuenta = {}
		var antes := [""]
		var peor := [0.0, 0.0]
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
			peor[1] += get_process_delta_time() if _aturdido() else 0.0
			raton.vida = vida
			kit._vida = vida
			raton.origen = raton.global_position)              # a este jugador lo empujan y no vuelve: que no lo dé por perdido
		var veces: float = (v0 - actor.vida) / ataque
		_ok(veces <= 68.0 and veces >= 42.0 and peor[1] < 14.0, "%s le quitó %.1f veces su ataque (el de antes, 60); en los peores 10 segundos, %.1f; aturdido %.1f de los 120 s. Usó %s" % ["enfurecido" if media else "tranquilo", veces, peor[0], peor[1], str(cuenta)])

	print("muere:")
	_nuevo()
	kit = raton._kit
	await _espera(0.4)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var clips := []
	var t: float = await _hasta(14.0, func() -> bool:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != kit._clip):
			clips.append(kit._clip)
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and t > 7.8 and t < 9.2, "%s y desaparece a los %.1f s" % [str(clips), t])
	await _espera(5.0)
	var sobran := []
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level or n.get_script() == kit_postiza():
			sobran.append(n)
	_ok(sobran.is_empty(), "no quedan efectos sueltos (%d)" % sobran.size())
	print("OK Pulpo vanidoso" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func kit_postiza() -> Script:
	return load("res://juego3d/combate/pulpo_vanidoso.gd").Postiza


# ------------------------------------------------------------------ video

## El gato pelea solo: se acerca, pega y, más de la mitad de las veces que ve una marca, se corre.
func _filmar(s: float) -> void:
	letrero.hide()
	_acomodar(8.0)
	var kit = raton._kit
	raton._estado = "paseo"
	kit._estado = "paseo"
	raton._espera = 2.0
	kit._pausa = 1.0
	kit._berrinche = false
	raton._enfriamiento = 0.0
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
			corre = randf() < 0.45
			lado = d.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0) - d.normalized() * 0.5
		actor.entrada = Vector2.ZERO
		if t < 2.0 or raton._estado == "ko":
			pass
		elif corre and kit.PLAN.has(vio) and kit._t > float(kit.PLAN[vio][0]) + 0.12 and kit._t < float(kit.PLAN[vio][0]) + 0.85:
			_andar(lado.normalized())
		elif d.length() > 2.0:
			_andar(d.normalized())
		elif pega <= 0.0:
			pega = 1.0
			actor._angulo = atan2(d.x, d.z)
			actor.atacar()
		var quiere: Vector3 = raton.global_position.lerp(actor.global_position, 0.45) + Vector3(0, 1.4, 0)
		foco = foco.lerp(quiere, 1.0 - exp(-3.0 * dt))
		if d.length() > 1.2:                                    # del lado del gato y un poco al costado: a él se le ve la cara
			giro = lerp_angle(giro, atan2(-d.x, -d.z) - 0.80, 1.0 - exp(-1.3 * dt))
		_mirar(foco, giro, 0.27, 7.2)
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
		_acomodar(float(q[6]) if q.size() > 6 else 2.4)
		await _espera(0.6)
		if raton._kit.golpes.has(cual):
			_golpe(cual)
		elif raton._kit.acciones.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre" or cual == "vuelta":
			raton._estado = "vuelta" if cual == "vuelta" else "caza"
			actor.colocar(_piso(centro + Vector3(0, 0, 12)))
			raton.origen = centro + Vector3(0, 0, 30)
		elif raton._kit.anim.has_animation(cual):
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		var kit = raton._kit
		await _hasta(12.0, func() -> bool: return maxf(kit._t, kit._muerto * kit.r_muerte) >= float(q[1]) or kit._que == kit.NADA)      # en segundos de la animación
		_mirar(centro.lerp(actor.global_position, 0.35) + Vector3(0, 1.3, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
