extends "res://pruebas/raton_ladron.gd"
## El Murciélago dramático en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/murcielago_dramatico.tscn y darle F6.
##   1 estocadas · 2 ¡olé! · 3 taladro · 4 abrazo · 5 ataudazo · 6 caja de espadas · 7 se hace el muerto · 8 vuelo rasante
##   con Mayúsculas: 1 bandada · 2 sombra · 3 ¡a su salud! · 4 serenata · 5 lámpara · 6 mar de lágrimas · 7 luna de sangre · 8 tocata
##   Q tajo · E puntazo · R capazo · T le pegan · Y lo aturden · F rabieta · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): cuánto quita cada ataque y que se pueda esquivar, que los cuatro que atrapan duren lo que dice ENCIERROS y suelten
## siempre al jugador, que entre uno y otro pase un rato, que lo que cae llegue donde está el jugador, el ¡olé!, la rabieta, el jugo que lo
## cubre, la muerte, y que en total no quite más que el murciélago de antes.
## Fotos: FOTOS=/carpeta "TOMAS=lampara:1.8:-60:10:7,Capa:1.2:0:8:4"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).

const FISICOS := ["estocadas", "ole", "taladro", "abrazo", "ataudazo", "caja", "finge", "rasante"]
const MAGICOS := ["bandada", "sombra", "brindis", "serenata", "lampara", "lagrimas", "luna", "tocata"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo]
const QUITA := {
	"estocadas": [1.4, 1.6, Vector3.RIGHT, 0.6], "taladro": [2.4, 1.5, Vector3.RIGHT, 0.6], "abrazo": [1.6, 1.5, Vector3.BACK, 0.6],
	"ataudazo": [2.0, 1.7, Vector3.RIGHT, 0.6], "caja": [1.8, 1.8, Vector3.RIGHT, 0.6], "finge": [1.4, 1.7, Vector3.BACK, 0.7],
	"rasante": [2.6, 1.6, Vector3.RIGHT, 0.6],
	"bandada": [2.2, 1.6, Vector3.RIGHT, 0.6], "sombra": [2.0, 1.8, Vector3.RIGHT, 0.6], "brindis": [3.0, 1.5, Vector3.RIGHT, 0.6],
	"serenata": [2.0, 1.4, Vector3.RIGHT, 0.6], "lampara": [2.6, 1.8, Vector3.RIGHT, 0.7], "lagrimas": [1.8, 1.5, Vector3.RIGHT, 0.7],
	"luna": [2.4, 1.9, Vector3.RIGHT, 0.6], "tocata": [2.4, 3.1, Vector3.RIGHT, 9.0],
}

var _linea := ""


func _init() -> void:
	quien = "murcielago"
	dist = 5.0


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
		letrero.text = "Murciélago dramático · vida %d %% · jugo %d · calidad %d · %s\n1 estocadas  2 olé  3 taladro  4 abrazo  5 ataudazo  6 caja  7 muerto  8 rasante\nMayús + 1 bandada  2 sombra  3 salud  4 serenata  5 lámpara  6 lágrimas  7 luna  8 tocata\nT le pegan  Y lo aturden  F rabieta  V gana  M lo derrota  G gesto  P pelea solo: %s  C calidad" % [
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
			_golpe("Tajo")
		KEY_E:
			_golpe("Puntazo")
		KEY_R:
			_golpe("Capazo")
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


## Deja al Conde quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	var kit = raton._kit
	var aguante := Estados.si_hay(actor)                  # cada prueba parte de cero: que el agarre de la anterior no lo deje «firme»
	if aguante != null:
		aguante.firme_hasta = 0.0
		aguante._racha_desde = -1.0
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
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null and kit._fx.size() > 100 and kit._hueso_cuerpo >= 0,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var usa: Array = ["Idle", "Guardia", "Caminar", "Correr", "Volar", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := ["murcielago_muere", "murcielago_aletazo", kit.paso_sonido]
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
	_ok(not ResourceLoader.exists("res://arte3d/monstruos_bajo/murcielago/modelo.glb"), "no quedó el modelo viejo de celular")
	_ok(kit.ATAQUES.size() == 16 and kit.PLAN.size() == 15, "tiene sus 16 ataques (el ¡olé! no apunta: espera que le peguen)")

	print("golpes normales, con el jugador quieto:")
	for g in kit.golpes.keys():
		_acomodar(1.3)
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
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.33) < 0.06, "%-9s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	var parte := OS.get_environment("PARTE")                # ataques · resto · pelea; sin nada, todo
	if parte in ["", "ataques"]:
		await _comprobar_ataques(ataque)
	if parte in ["", "resto"]:
		await _comprobar_resto(ataque)
	if parte in ["", "pelea"]:
		await _comprobar_pelea(ataque)
	print("OK Murciélago dramático" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _comprobar_ataques(ataque: float) -> void:
	var kit = raton._kit
	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in QUITA:
		var linea := ""
		var bien := true
		var preso: float = float(kit.ENCIERROS[k][1]) if kit.ENCIERROS.has(k) else 0.0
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
			var mudo := 0.0
			var empezo: bool = kit._hacer(k, 0.12)
			var t := 0.0
			while kit._nombre == k and t < 9.0:
				await get_tree().process_frame
				t += get_process_delta_time()
				actor.entrada = Vector2.ZERO
				if not actor.get_node("Estados").puede_mover():
					trabado += get_process_delta_time()
				if not actor.get_node("Estados").puede_atacar():
					mudo += get_process_delta_time()
				if corre:
					if desde < 0.0 and kit._t >= fijo:
						desde = t + 0.25                         # lo que tarda uno en reaccionar
					if desde > 0.0 and t >= desde and t < desde + float(QUITA[k][3]):
						_andar(kit._plano(actor.global_position - raton.global_position).normalized().cross(Vector3.UP) if k == "tocata" else QUITA[k][2])      # (de la tocata, dándole la vuelta)
				if actor.vida < iba:
					iba = actor.vida
					cuantos += 1
					primero = t if primero < 0.0 else primero
			actor.entrada = Vector2.ZERO
			var q: float = (v0 - actor.vida) / ataque
			var espera_: float = float(QUITA[k][1])
			if corre:
				bien = bien and q <= espera_ * 0.4 and trabado == 0.0
				linea += " · corriéndose %.2f" % q
			else:
				bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14 and absf(trabado - preso) <= 0.07 and absf(mudo - (preso if k != "serenata" else 0.0)) <= 0.07
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)%s" % [t, primero, q, cuantos, espera_, ", sin caminar %.2f s y sin atacar %.2f s" % [trabado, mudo] if trabado > 0.0 else ""]
			await _espera(0.8)
			bien = bien and actor.modelo.position.length() < 0.02 and actor.modelo.visible and raton._pivote.position.length() < 0.02
		_ok(bien, "%-10s %s" % [k, linea])

	print("lo que cae llega donde está el jugador:")
	for q in [["caja", 0.9, "FxAtaud", 0.72], ["caja", 3.0, "FxAtaud", 0.72], ["sombra", 1.0, "FxGarra0", 1.62], ["sombra", 3.4, "FxGarra0", 1.62], ["brindis", 1.0, "FxVampijugo", 1.45], ["brindis", 5.0, "FxVampijugo", 1.45],
			["lampara", 0.8, "FxLampara", 1.80], ["lampara", 4.5, "FxLampara", 1.80], ["luna", 1.0, "FxOnda", 2.66], ["luna", 4.4, "FxOnda", 2.66], ["ataudazo", 0.8, "FxOnda", 1.20], ["ataudazo", 3.1, "FxOnda", 1.20], ["taladro", 4.0, "Cuerpo", 1.62]]:
		_acomodar(float(q[1]))
		await _espera(0.4)
		kit._hacer(q[0])
		await _hasta(6.0, func() -> bool: return kit._t >= float(q[3]))
		var p: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone(q[2]))).origin
		var lejos: float = absf(p.z - centro.z - float(q[1]))
		_ok(lejos < 0.45 and absf(p.x - centro.x) < 0.4, "%-8s con el jugador a %.1f bloques cae a %.2f" % [q[0], q[1], p.z - centro.z])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")
		await _espera(0.1)
		_ok(kit._puse.is_empty(), "  y después todo vuelve a su lugar")

	print("la tocata saca cada tubo donde está el jugador:")
	_acomodar(2.6)
	await _espera(0.4)
	kit._hacer("tocata")
	var peor := 0.0
	for i in kit.TUBOS_T.size():
		await _hasta(6.0, func() -> bool: return kit._t >= float(kit.TUBOS_T[i]) + 0.10)
		var p: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone("FxColumna%d" % i))).origin
		peor = maxf(peor, kit._plano(p - kit._tubos[i]).length())
		_andar(Vector3.RIGHT if i % 2 == 0 else Vector3.LEFT)
	actor.entrada = Vector2.ZERO
	_ok(peor < 0.05 and kit._tubos.size() == 6, "los seis salen en su marca (el peor, a %.2f)" % peor)
	await _hasta(6.0, func() -> bool: return kit._nombre == "")


func _comprobar_resto(ataque: float) -> void:
	var kit = raton._kit
	print("los que atrapan sueltan siempre al jugador:")
	for cual in ["abrazo", "caja", "serenata", "luna"]:
		for como in ["solo", "lo aturden", "se libra", "muere", "desaparece"]:
			_acomodar(1.6)
			await _espera(0.3)
			kit._hacer(cual)
			var agarra: float = await _hasta(2.5, func() -> bool: return kit._preso != null)
			await _espera(0.40)
			var visto := "escondido" if not actor.modelo.visible else ("a %.1f de alto" % actor.modelo.position.y if actor.modelo.position.y > 0.1 else "en su lugar")
			var tomado: bool = is_instance_valid(raton) and kit._preso == actor and not actor.get_node("Estados").puede_mover()
			match como:
				"lo aturden":
					raton.get_node("Estados").aplicar("aturdido", 0.5, 0.0, actor.global_position)
				"se libra":
					actor.get_node("Estados").activos[kit.ENCIERROS[cual][0]]["hasta"] = -1.0
				"muere":
					raton.recibir_golpe(int(raton.vida_max) + 1)
				"desaparece":
					raton.free()
			await _espera(0.2)
			var libre: bool = como == "solo" or (actor.modelo.visible and actor.get_node("Estados").puede_mover())      # en el acto
			await _espera(1.6)
			_ok(agarra > 0.5 and tomado and libre and actor.modelo.position.length() < 0.02 and actor.modelo.visible and actor.get_node("Estados").puede_mover() and actor.get_node("Estados").puede_atacar(),
					"%-8s %-10s lo tuvo (%s) y quedó libre%s" % [cual, como, visto, "" if como == "solo" else " en el acto"])
			if como in ["muere", "desaparece"]:
				if is_instance_valid(raton):
					raton.free()
				raton = _otro()
				kit = raton._kit
				await _espera(0.2)

	print("entre un encierro y otro pasa un rato, también si es otro murciélago:")
	_acomodar(1.6)
	kit._libre = 0
	var otro: Node3D = _otro(Vector3(6, 0, 0))
	otro._enfriamiento = 999.0
	var puede: bool = kit._puede_encerrar(actor)
	kit._hacer("abrazo")
	await _hasta(5.0, func() -> bool: return kit._nombre == "")
	var despues: bool = kit._puede_encerrar(actor) or otro._kit._puede_encerrar(actor)
	await _espera(kit.ENTRE_ENCIERROS)
	_ok(puede and not despues and otro._kit._puede_encerrar(actor), "ninguno de los dos lo puede atrapar por %d segundos" % int(kit.ENTRE_ENCIERROS))
	otro.free()

	print("volando se le puede pegar donde está de verdad:")
	for cual in ["rasante", "taladro"]:
		for muere in [false, true]:
			_acomodar(3.4)
			await _espera(0.4)
			kit._hacer(cual)
			var aparte := [0.0, 0.0]
			var cuerpo_en := func() -> Vector3: return (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone("Cadera"))).origin
			await _hasta(1.25 if muere else 5.0, func() -> bool:
				if kit._nombre == cual and kit._t > 0.65:
					aparte[0] = maxf(aparte[0], kit._plano(cuerpo_en.call() - raton.global_position).length())
					aparte[1] = maxf(aparte[1], kit._plano(raton.global_position - centro).length())
				return kit._nombre != cual)
			if muere:
				var donde: Vector3 = raton.global_position
				raton.recibir_golpe(int(raton.vida_max) + 1)
				await _espera(1.6)
				_ok(kit._plano(cuerpo_en.call() - donde).length() < 1.0 and raton._pivote.position.length() < 0.02, "%s: si lo derrotan ahí, cae a %.1f bloques de su lugar, donde estaba" % [cual, kit._plano(donde - centro).length()])
				raton.free()
				raton = _otro()
				kit = raton._kit
				await _espera(0.2)
			else:
				_ok(aparte[0] < 0.60 and aparte[1] > 2.0 and kit._sale == Vector3.ZERO, "%s: va con él hasta %.1f bloques (se separan %.2f)" % [cual, aparte[1], aparte[0]])

	print("el ¡olé!:")
	for pega in [true, false]:
		_acomodar(1.4)
		await _espera(0.3)
		var v0: float = actor.vida
		var suya: float = raton.vida
		kit._hacer("ole")
		await _espera(0.5)
		if pega:
			raton.recibir_golpe(100)
		var saco: float = suya - raton.vida
		var tarda: float = await _hasta(5.0, func() -> bool: return kit._nombre != "ole")
		var detras: bool = raton.global_position.z > actor.global_position.z
		if pega:
			_ok(saco <= 11.0 and detras and absf((v0 - actor.vida) / ataque - 1.2) < 0.2, "si le pegan, esquiva (100 le sacan %d), pasa al otro lado y pincha por %.2f" % [int(saco), (v0 - actor.vida) / ataque])
		else:
			_ok(tarda < 0.8 and actor.vida == v0 and not detras, "si nadie embiste, guarda la capa a los %.1f s y no pasa nada" % (tarda + 0.5))
	_acomodar(1.4)
	await _espera(0.3)
	var huye: float = actor.vida
	kit._hacer("ole")
	await _espera(0.6)
	raton.recibir_golpe(100)
	await _hasta(2.0, func() -> bool: return kit._t >= 1.30)
	await _espera(0.55, func(_t: float) -> void: _andar(Vector3.RIGHT))
	actor.entrada = Vector2.ZERO
	_ok(actor.vida == huye, "y el pinchazo se esquiva saliendo de la marca")
	await _hasta(3.0, func() -> bool: return kit._nombre == "")

	print("cómo se mueve:")
	raton.free()
	actor.colocar(_piso(centro + Vector3(0, 0, 14)))
	raton = _otro()
	kit = raton._kit
	var clips := []
	var anota := func() -> void:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != raton._kit._clip):
			clips.append(raton._kit._clip)
	await _espera(12.0, func(_t: float) -> void: anota.call())
	_ok(clips.has("Idle") and clips.has("Caminar") and not clips.has("Volar") and not clips.has("Guardia"), "tranquilo pasea caminando: %s" % str(clips))
	clips.clear()
	actor.colocar(_piso(raton.global_position + Vector3(0, 0, 6.0)))
	raton._estado = "caza"
	await _espera(4.5, func(_t: float) -> void: anota.call())
	_ok(clips.has("Te_vio") and clips.has("Volar") and raton._estado == "caza", "al verte se sorprende y llega volando: %s" % str(clips))

	print("la rabieta y el jugo:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	_acomodar(1.4)
	kit._rabio = false
	kit._pausa = 0.0
	raton.vida = raton.vida_max * 0.45
	kit._vida = raton.vida
	var v1: float = actor.vida
	var rabia: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
	await _hasta(8.0, func() -> bool: return kit._nombre != "rabieta")
	var quito: float = v1 - actor.vida
	kit._pausa = 0.0
	kit._turno = 0
	var otra: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
	_ok(rabia >= 0.0 and otra < 0.0 and quito > ataque * 1.5 and quito < ataque * 3.2, "con menos de media vida, una sola vez; quieto quita %.1f veces su ataque" % (quito / ataque))
	for corre in [false, true]:
		_acomodar(3.0)
		await _espera(0.2)
		kit._hacer("brindis")
		if corre:
			await _hasta(3.0, func() -> bool: return kit._t > 0.9)
			await _espera(0.6, func(_t: float) -> void: _andar(Vector3.RIGHT))
			actor.entrada = Vector2.ZERO
		await _hasta(6.0, func() -> bool: return kit._nombre == "")
		var cubre: float = kit._reserva
		var iba_: float = raton.vida
		raton.recibir_golpe(100)
		var saco: float = iba_ - raton.vida
		if corre:
			_ok(cubre == 0.0 and int(saco) == 100, "si el jugador esquiva los mordiscos, no se cubre: un golpe de 100 le saca %d" % int(saco))
		else:
			_ok(cubre > raton.vida_max * 0.14 and int(saco) == 50, "con tres mordiscos queda cubierto por %d: un golpe de 100 le saca %d" % [int(cubre), int(saco)])

	print("muere:")
	_acomodar(2.0)
	await _espera(0.3)
	raton.recibir_golpe(int(raton.vida_max) * 2)
	clips.clear()
	var tarda_: float = await _hasta(12.0, func() -> bool:
		anota.call()
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and tarda_ > 5.8 and tarda_ < 7.4, "%s y desaparece a los %.1f s" % [str(clips), tarda_])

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

	print("los otros tres murciélagos siguen como eran:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id in ["murcielago_cripta", "murcielago_electrico", "murcielago_sombrio"]:
			raton = _otro(Vector3.ZERO, f)
			_ok(raton._kit == null and raton._escena_modelo.resource_path.contains("/murcielago_antiguo/") and str(f.modelo) == "murcielago", "%s: %s" % [f.nombre, raton._escena_modelo.resource_path])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/murcielago_antiguo/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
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
