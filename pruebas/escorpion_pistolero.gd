extends "res://pruebas/raton_ladron.gd"
## El Escorpión pistolero en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/escorpion_pistolero.tscn y darle F6.
##   1 tiro rápido · 2 culatazo y espuelas · 3 el lazo · 4 ¡Baila! · 5 rodeo en Rulo · 6 la moneda · 7 voltereta · 8 dinamita
##   con Mayúsculas: 1 duelo al mediodía · 2 espejismos · 3 ¡Manos arriba! · 4 espuelas de sol · 5 remolino · 6 aliento de ají · 7 se para el reloj · 8 el séptimo tiro
##   Q disparo · E culata · R tenaza · T le pegan · Y lo aturden · F rabieta · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (PRUEBA=1): cuánto quita cada ataque y que se pueda esquivar, que el lazo aturda lo que dice ENCIERROS y suelte siempre al jugador, que
## entre uno y otro pase un rato, que lo que cae llegue donde está el jugador, que el fogonazo se quede en la pistola y la soga no se corte, el poncho,
## la rabieta, la muerte, y que en total no quite más que el escorpión de antes. PARTE=ataques, resto o pelea: solo eso.
## Fotos: FOTOS=/carpeta "TOMAS=dinamita:3.2:-60:10:7,Malabares:2.0:0:8:4"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).

const FISICOS := ["balacera", "culatazo", "lazo", "baila", "rodeo", "moneda", "voltereta", "dinamita"]
const MAGICOS := ["duelo", "espejismos", "manos", "espuelas", "remolino", "aji", "reloj", "septimo"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo cada vez
## que ve la marca]
const QUITA := {
	"balacera": [2.4, 1.54, Vector3.RIGHT, 0.45], "culatazo": [1.8, 1.6, Vector3.RIGHT, 0.7], "lazo": [2.4, 1.15, Vector3.RIGHT, 0.6],
	"baila": [2.4, 1.68, Vector3.RIGHT, 0.7], "rodeo": [2.6, 1.7, Vector3.RIGHT, 0.6], "moneda": [2.4, 1.5, Vector3.BACK, 0.5],
	"voltereta": [2.6, 1.75, Vector3.RIGHT, 0.6], "dinamita": [2.4, 2.1, Vector3.RIGHT, 0.7],
	"duelo": [2.4, 2.2, Vector3.RIGHT, 0.6], "espejismos": [2.2, 1.85, Vector3.RIGHT, 0.7], "manos": [2.0, 1.9, Vector3.BACK, 0.8],
	"espuelas": [2.2, 1.9, Vector3.RIGHT, 0.6], "remolino": [2.2, 1.6, Vector3.RIGHT, 0.6], "aji": [2.0, 1.68, Vector3.RIGHT, 0.7],
	"reloj": [2.4, 2.0, Vector3.LEFT, 0.6], "septimo": [2.6, 2.6, Vector3.RIGHT, 0.7],
}

var _linea := ""


func _init() -> void:
	quien = "escorpion_desierto"
	dist = 5.5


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
		letrero.text = "Escorpión pistolero · vida %d %% · calidad %d · %s\n1 tiro  2 culatazo  3 lazo  4 baila  5 rodeo  6 moneda  7 voltereta  8 dinamita\nMayús + 1 duelo  2 espejismos  3 manos arriba  4 espuelas  5 remolino  6 ají  7 reloj  8 séptimo tiro\nT le pegan  Y lo aturden  F rabieta  V gana  M lo derrota  G gesto  P pelea solo: %s  C calidad" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, kit._clip, "sí" if solo else "no"]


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
			_golpe("Disparo")
		KEY_E:
			_golpe("Culata")
		KEY_R:
			_golpe("Tenazazo")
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


## Deja al pistolero quieto mirando al gato, y al gato a `d` bloques.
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
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null and kit._fx.size() > 100,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var usa: Array = ["Idle", "Guardia", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte", "Se_calma"] + kit.gestos.keys() + kit.golpes.keys()
	var sonidos := ["pistolero_muere", "pistolero_se_calma", kit.paso_sonido]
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
	_ok(not ResourceLoader.exists("res://arte3d/monstruos_bajo/escorpion_desierto/modelo.glb"), "en los celulares viejos usa sus propias mallas livianas")
	_ok(kit.ATAQUES.size() == 16 and kit.PLAN.size() == 17, "tiene sus 16 ataques")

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
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.34) < 0.06, "%-9s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	var parte := OS.get_environment("PARTE")                # ataques · resto · pelea; sin nada, todo
	if parte in ["", "ataques"]:
		await _comprobar_ataques(ataque)
	if parte in ["", "resto"]:
		await _comprobar_resto(ataque)
	if parte in ["", "pelea"]:
		await _comprobar_pelea(ataque)
	print("OK Escorpión pistolero" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _comprobar_ataques(ataque: float) -> void:
	var kit = raton._kit
	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in QUITA:
		if OS.get_environment("SOLO") != "" and k not in OS.get_environment("SOLO").split(","):
			continue
		var linea := ""
		var bien := true
		var preso: float = float(kit.ENCIERROS[k][1]) if kit.ENCIERROS.has(k) else 0.0
		for corre in [false, true]:
			_acomodar(float(QUITA[k][0]))
			await _espera(0.4)
			var v0: float = actor.vida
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
					for e in kit.PLAN[k]:                            # cada vez que deja de apuntar, 0,25 s para reaccionar y a correr
						if kit._t >= float(e[1]) + 0.25 and kit._t < float(e[1]) + 0.25 + float(QUITA[k][3]):
							_andar(QUITA[k][2])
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
				bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14 and absf(trabado - preso) <= 0.07 and absf(mudo - preso) <= 0.07
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)%s" % [t, primero, q, cuantos, espera_, ", sin caminar %.2f s y sin atacar %.2f s" % [trabado, mudo] if trabado > 0.0 else ""]
			await _espera(0.8)
			bien = bien and actor.modelo.position.length() < 0.02 and actor.modelo.visible and raton._pivote.position.length() < 0.02
		_ok(bien, "%-10s %s" % [k, linea])

	print("lo que cae llega donde está el jugador:")
	for q in [["balacera", 1.3, "FxImpacto2", 2.26], ["balacera", 4.2, "FxImpacto2", 2.26], ["moneda", 1.2, "FxImpacto1", 1.46], ["moneda", 4.2, "FxImpacto1", 1.46], ["dinamita", 1.2, "FxBoom", 3.24], ["dinamita", 4.2, "FxBoom", 3.24],
			["manos", 1.2, "FxCactus3", 1.90], ["manos", 3.9, "FxCactus3", 1.90], ["remolino", 1.2, "FxTolva0", 2.30], ["remolino", 3.9, "FxTolva0", 2.30], ["reloj", 1.1, "FxReloj", 2.0], ["reloj", 4.1, "FxReloj", 2.0],
			["septimo", 1.1, "FxSeptimo", 3.62], ["septimo", 4.4, "FxSeptimo", 3.62], ["lazo", 1.3, "FxLazo", 1.46], ["lazo", 4.0, "FxLazo", 1.46], ["espuelas", 1.3, "FxRueda0", 1.68], ["espuelas", 3.9, "FxRueda0", 1.68],
			["baila", 1.3, "FxImpacto0", 0.94], ["baila", 4.2, "FxImpacto0", 0.94], ["rodeo", 3.6, "Cadera", 1.84], ["voltereta", 1.2, "Cadera", 1.60], ["voltereta", 4.0, "Cadera", 1.60], ["culatazo", 2.7, "Cadera", 1.60]]:
		_acomodar(float(q[1]))
		await _espera(0.4)
		kit._hacer(q[0])
		var vio: float = await _hasta(6.0, func() -> bool: return kit._t >= float(q[3]))
		var b: int = kit.esq.find_bone(q[2])
		var p: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(b)).origin if b >= 0 else Vector3.INF
		var meta: float = float(q[1]) - (1.05 if q[0] == "culatazo" else 0.0)      # el culatazo llega a un brazo de distancia
		var se_ve: bool = b >= 0 and (not str(q[2]).begins_with("Fx") or kit.esq.get_bone_pose_scale(b).x > 0.05)
		_ok(vio > 0.0 and se_ve and absf(p.z - centro.z - meta) < 0.55 and absf(p.x - centro.x) < 0.55, "%-11s con el jugador a %.1f bloques, %s llega a %.2f (de lado, %.2f)%s" % [q[0], q[1], q[2], p.z - centro.z, p.x - centro.x, "" if se_ve else " NO SE VE"])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")
		await _espera(0.1)
		if not kit._puse.is_empty():
			_ok(false, "  y después todo vuelve a su lugar")

	print("el fogonazo se queda en la pistola, y las balas salen de ahí:")
	for q in [["balacera", 0.83, "FxFogon0", "FxBala0"], ["baila", 0.83, "FxFogon0", "FxBala0"], ["reloj", 0.99, "FxFogon0", "FxBala0"], ["septimo", 0.63, "FxFogon0", "FxBala0"]]:
		_acomodar(4.2)
		await _espera(0.4)
		kit._hacer(q[0])
		await _hasta(6.0, func() -> bool: return kit._t >= float(q[1]))
		var fog: Vector3 = _hueso(q[2])
		var arma: Vector3 = _hueso("Tambor")
		var bala: Vector3 = _hueso(q[3])
		_ok(fog.distance_to(arma) < 0.75 and bala.z > fog.z - 0.15 and bala.z < centro.z + 4.5, "%-8s fogonazo a %.2f de la pistola, bala en %.2f" % [q[0], fog.distance_to(arma), bala.z - centro.z])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")

	print("los espejismos rodean al jugador, esté donde esté:")
	for d in [1.2, 4.0]:
		_acomodar(d)
		await _espera(0.4)
		kit._hacer("espejismos")
		await _hasta(6.0, func() -> bool: return kit._t >= 1.40)
		var radios := []
		for i in 4:
			var p := _hueso("FxEspejo%d" % i)
			radios.append(snappedf(Vector2(p.x - centro.x, p.z - centro.z - d).length(), 0.01))
		_ok(radios.min() > 1.6 and radios.max() < 2.4, "a %.1f bloques: %s" % [d, str(radios)])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")

	print("la soga va entera de la pinza al jugador:")
	for d in [1.4, 2.4, 4.0]:
		_acomodar(d)
		await _espera(0.4)
		kit._hacer("lazo")
		await _hasta(6.0, func() -> bool: return kit._t >= 1.50)
		var tramos := []
		for q in kit._soga:
			if kit.esq.get_bone_pose_scale(q[1]).x > 0.05:
				tramos.append((kit.esq.global_transform * kit.esq.get_bone_global_pose(q[1])).origin)
		var salto := 0.0
		for i in range(1, tramos.size()):
			salto = maxf(salto, tramos[i].distance_to(tramos[i - 1]))
		var punta: float = tramos[-1].distance_to(_hueso("FxLazo")) if not tramos.is_empty() else INF
		var mano: float = tramos[0].distance_to(_hueso("PinzaI")) if not tramos.is_empty() else INF
		_ok(tramos.size() > 2 and salto < 0.40 and punta < 0.65 and mano < 0.65, "a %.1f bloques: %d tramos, el más separado a %.2f; de la pinza, %.2f; del lazo, %.2f" % [d, tramos.size(), salto, mano, punta])
		await _hasta(6.0, func() -> bool: return kit._nombre == "")

	print("cuando se para el reloj el jugador sale caminando entre dos balas:")
	_acomodar(2.4)
	await _espera(0.4)
	kit._hacer("reloj")
	await _hasta(6.0, func() -> bool: return kit._t >= 2.05)
	var v1: float = actor.vida
	var lejos := [0.0]
	await _hasta(1.5, func() -> bool:
		_andar(Vector3.RIGHT)
		lejos[0] = maxf(lejos[0], actor.global_position.x - centro.x)
		return kit._t >= 2.85)
	actor.entrada = Vector2.ZERO
	_ok(lejos[0] > 1.0 and actor.vida == v1, "parte cuando ya están las seis colgadas, avanza %.1f bloques y no le pega ninguna" % lejos[0])
	await _hasta(6.0, func() -> bool: return kit._nombre == "")


func _hueso(n: String) -> Vector3:
	var esq: Skeleton3D = raton._kit.esq
	var b := esq.find_bone(n)
	return (esq.global_transform * esq.get_bone_global_pose(b)).origin if b >= 0 else Vector3.INF


func _comprobar_resto(ataque: float) -> void:
	var kit = raton._kit
	print("el lazo suelta siempre al jugador:")
	for cual in ["lazo"]:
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

	print("entre un encierro y otro pasa un rato, también si es otro pistolero:")
	_acomodar(1.6)
	kit._libre = 0
	var otro: Node3D = _otro(Vector3(6, 0, 0))
	otro._enfriamiento = 999.0
	var puede: bool = kit._puede_encerrar(actor)
	kit._hacer("lazo")
	await _hasta(5.0, func() -> bool: return kit._nombre == "")
	var despues: bool = kit._puede_encerrar(actor) or otro._kit._puede_encerrar(actor)
	await _espera(kit.ENTRE_ENCIERROS)
	_ok(puede and not despues and otro._kit._puede_encerrar(actor), "ninguno de los dos lo puede atrapar por %d segundos" % int(kit.ENTRE_ENCIERROS))
	otro.free()

	print("montado en Rulo y saltando se le puede pegar donde está de verdad:")
	for cual in ["rodeo", "voltereta"]:
		for muere in [false, true]:
			_acomodar(3.0 if cual == "rodeo" else 2.4)
			await _espera(0.4)
			kit._hacer(cual)
			var aparte := [0.0, 0.0]
			var cuerpo_en := func() -> Vector3: return (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit.esq.find_bone("Cadera"))).origin
			await _hasta((1.95 if cual == "rodeo" else 1.75) if muere else 5.0, func() -> bool:
				if kit._nombre == cual and kit._t > 0.55:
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
				_ok(aparte[0] < 0.60 and aparte[1] > 1.6 and kit._sale == Vector3.ZERO, "%s: va con él hasta %.1f bloques (se separan %.2f)" % [cual, aparte[1], aparte[0]])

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
	_ok(clips.has("Idle") and clips.has("Caminar") and not clips.has("Guardia") and not clips.has("Se_calma"), "tranquilo pasea caminando: %s" % str(clips))
	clips.clear()
	actor.colocar(_piso(raton.global_position + Vector3(0, 0, 6.0)))
	raton._estado = "caza"
	await _espera(4.5, func(_t: float) -> void: anota.call())
	_ok(clips.has("Te_vio") and clips.has("Correr") and raton._estado == "caza", "al verte se echa el poncho al hombro y llega corriendo: %s" % str(clips))

	clips.clear()
	actor.colocar(_piso(centro + Vector3(0, 0, 30)))
	raton._estado = "paseo"
	kit._estado = "paseo"
	kit._soltar()
	await _espera(10.0, func(_t: float) -> void: anota.call())
	_ok(clips.count("Se_calma") == 1, "y cuando se le pasa lo baja, una vez: %s" % str(clips))

	print("la rabieta:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	for corre in [false, true]:
		_acomodar(1.9)
		kit._rabio = false
		kit._pausa = 0.0
		raton.vida = raton.vida_max * 0.45
		kit._vida = raton.vida
		kit._turno = 0
		var v1: float = actor.vida
		var rabia: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
		await _hasta(8.0, func() -> bool:
			actor.entrada = Vector2.ZERO
			if corre:
				for e in kit.PLAN["rabieta"]:                        # se aleja con cada descarga
					if kit._t >= float(e[1]) + 0.25 and kit._t < float(e[1]) + 0.62:
						_andar(Vector3.RIGHT if e[1] < 2.0 else (Vector3.BACK if e[1] < 2.5 else (Vector3.LEFT if e[1] < 3.0 else Vector3.BACK)))
			return kit._nombre != "rabieta")
		actor.entrada = Vector2.ZERO
		var quito: float = v1 - actor.vida
		kit._pausa = 0.0
		kit._turno = 0
		var otra: float = await _hasta(1.0, func() -> bool: return kit._nombre == "rabieta")
		if corre:
			_ok(quito < ataque * 1.3, "alejándose en cada descarga, %.1f veces su ataque" % (quito / ataque))
		else:
			_ok(rabia >= 0.0 and otra < 0.0 and quito > ataque * 2.6 and quito < ataque * 4.1, "con menos de media vida, una sola vez; quieto quita %.1f veces su ataque" % (quito / ataque))

	print("muere:")
	_acomodar(2.0)
	await _espera(0.3)
	raton.recibir_golpe(int(raton.vida_max) * 2)
	clips.clear()
	var tarda_: float = await _hasta(12.0, func() -> bool:
		anota.call()
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and tarda_ > 6.0 and tarda_ < 7.3, "%s y desaparece a los %.1f s" % [str(clips), tarda_])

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

	print("los otros dos escorpiones siguen como eran:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id in ["escorpion_antiguo", "escorpion_magma"]:
			raton = _otro(Vector3.ZERO, f)
			_ok(raton._kit == null and raton._escena_modelo.resource_path.contains("/escorpion_cajas/") and str(f.modelo) == "escorpion", "%s: %s" % [f.nombre, raton._escena_modelo.resource_path])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/escorpion_cajas/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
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
