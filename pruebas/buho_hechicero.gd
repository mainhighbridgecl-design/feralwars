extends "res://pruebas/raton_ladron.gd"
## El Búho hechicero (108), el primer élite, en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/buho_hechicero.tscn y darle F6.
##   1 plumazo · 2 aletazo · 3 luna · 4 tres lunas · 5 murciélagos · 6 mordisco · 7 páginas · 8 picada · 9 eclipse · 0 se esfuma
##   Q  despega y se queda arriba (otra vez: aterriza). Arriba: 1 rasante · 2 lanza · 3 plumas · 4 rayo · 5 bombazo · 6 estrellas · 7 lo botan
##   T le pegan · Y lo aturden · F se enfurece · V gana · M lo derrota (vuelve a aparecer solo)
##   P pelea solo (sí / no) · C calidad (0 máxima … 3 celular viejo) · G hace un gesto
##   WASD mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (herramientas/graba_godot.py corre pruebas/buho_hechicero.tscn PRUEBA=1): comprueba cada ataque en tierra y en el aire (cuánto quita
## y que se pueda esquivar), que despegue, aterrice, se caiga y muera bien, y que en total no quite más que el búho de antes.
## Fotos: graba_godot.py fotos pruebas/buho_hechicero.tscn 1280x720 FOTOS=/carpeta "TOMAS=luna:0.8:-60:10:7,aire/rasante:1.0:60:10:9"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad [: distancia del jugador]]; aire/ = empieza flotando).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde vive (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).
## Video: graba_godot.py video pruebas/buho_hechicero.tscn salida.avi 960x540 PELEA=60 [MUNDO=1] [AZAR=3]   el gato pelea solo (PELEA = segundos).

const TIERRA := ["luna", "tres", "murcielagos", "mordisco", "paginas", "picada", "eclipse", "esfuma"]
const ARRIBA := ["rasante", "lanza", "plumas", "rayo", "bombazo", "estrellas"]
## ataque: [a qué distancia se prueba, cuánto le quita a uno que se queda quieto (veces su ataque), hacia dónde se esquiva, segundos corriendo]
const QUITA := {
	"luna": [4.0, 1.1, Vector3.RIGHT, 0.5], "tres": [4.0, 0.6, Vector3.RIGHT, 0.8], "murcielagos": [4.0, 1.2, Vector3.RIGHT, 0.5],
	"mordisco": [2.2, 1.3, Vector3.BACK, 0.8], "paginas": [3.0, 1.33, Vector3.RIGHT, 0.5], "picada": [3.2, 1.35, Vector3.RIGHT, 0.6],
	"eclipse": [2.6, 2.4, Vector3.BACK, 0.7],
	"rasante": [3.0, 1.8, Vector3.RIGHT, 0.6], "lanza": [3.0, 1.6, Vector3.BACK, 0.7], "plumas": [3.0, 1.6, Vector3.RIGHT, 0.8],
	"rayo": [3.0, 1.4, Vector3.RIGHT, 0.5], "bombazo": [3.0, 1.5, Vector3.BACK, 0.5], "estrellas": [3.0, 2.0, Vector3.BACK, 0.9],
}


var _linea := ""
var _filmando := false


## El claro, con una meseta y un río que la prueba prende cuando los necesita.
class Cerros extends Claro:
	var meseta := 999                                       # desde qué z el piso está 3,6 más alto (más de lo que se puede subir caminando)
	var rio := 999                                          # desde qué x hay cuatro bloques de agua
	func superficie(c: Vector2i) -> float:
		return 3.6 if c.y >= meseta else 0.0
	func es_agua_o_lava(c: Vector2i) -> bool:
		return super(c) or (c.x >= rio and c.x < rio + 4)


func _init() -> void:
	if OS.get_environment("MUNDO") == "":
		arena = Cerros.new()
	quien = "buho"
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
		if not solo and not kit.ocupado():
			raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
		if not solo:
			kit._pausa = 9.0
			kit._vuela_en = 99.0
			kit._respira_aire = maxf(kit._respira_aire, 1.0)
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 1.2, 0), ang, alt, dist)
		letrero.text = "Búho hechicero · vida %d %% · calidad %d · %s\n%s\nQ %s   T le pegan  Y lo aturden  F furia  V gana  M lo derrota  G gesto\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, kit._clip,
				"1 rasante  2 lanza  3 plumas  4 rayo  5 bombazo  6 estrellas  7 lo botan" if kit._volando else "1 plumazo  2 aletazo  3 luna  4 tres lunas  5 murciélagos  6 mordisco  7 páginas  8 picada  9 eclipse  0 se esfuma",
				"aterriza" if kit._volando else "despega", "sí" if solo else "no"]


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
		if kit._volando:
			if n < ARRIBA.size():
				kit._hacer(ARRIBA[n], 0.15)
			elif n == 6:
				kit._caerse()
		elif n < 2:
			_golpe(["Plumazo", "Aletazo"][n])
		else:
			kit._hacer(TIERRA[n - 2], 0.12)
		return
	match ev.keycode:
		KEY_Q:
			raton._estado = "caza"
			kit._quedan = 99
			kit._hacer("aterriza" if kit._volando else "despega", 0.12)
		KEY_T:
			raton.recibir_golpe(int(raton.vida_max * 0.04))
		KEY_Y:
			Estados.de(raton).aplicar("aturdido", 2.0)
		KEY_F:
			kit._hacer("furia")
		KEY_V:
			kit._hacer("gana")
		KEY_M:
			raton.recibir_golpe(int(raton.vida_max))
		KEY_G, KEY_P, KEY_C, KEY_SPACE:
			super(ev)


## Deja al búho quieto mirando al gato, y al gato a `d` bloques. arriba: ya flotando sobre su pluma.
func _acomodar(d: float, arriba := false) -> void:
	var kit = raton._kit
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	kit._estado = "caza"
	kit._soltar()
	kit._volando = false
	kit._alza = 0.0
	kit._bajando = false
	kit._botar = false
	kit._saco = 0.0
	raton._pivote.position = Vector3.ZERO
	kit._pausa = 999.0
	kit._vuela_en = 999.0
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
	if arriba:
		kit._volando = true
		kit._piso = centro.y
		kit._alza = 1.6
		kit._quedan = 99
		kit._respira_aire = 999.0
		kit._tocar("Flotar", 0.0)


# ------------------------------------------------------------------ comprobación

func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 1.2, 0), -0.8, 0.3, 8.0)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + ["Idle", "Guardia", "Caminar", "Correr", "Volar", "Flotar", "Aturdido", "Impacto", "Impacto_fuerte", "Impacto_aire", "Muerte"]:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	var mudos := []
	var sonidos := ["buho_muere", "buho_se_queja", "buho_derribado", kit.paso_sonido]
	for a in kit.acciones.values():
		sonidos.append(a[3])
		if not kit.anim.has_animation(a[0]):
			faltan.append(a[0])
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for v in kit.voz.values():
		sonidos.append_array(v)
	for s in sonidos:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	var sin_uso := []
	var usa: Array = ["Impacto", "Impacto_fuerte", "Impacto_aire", "Aturdido", "Muerte", "Volar", "Flotar", "Idle", "Guardia", "Caminar", "Correr"] + kit.gestos.keys() + kit.golpes.keys()
	for a in kit.acciones.values():
		usa.append(a[0])
	for c in kit.anim.get_animation_list():
		if c not in usa:
			sin_uso.append(c)
	_ok(sin_uso.is_empty() and kit.con_efectos.size() == kit.anim.get_animation_list().size() - 5, "usa todas sus animaciones %s" % str(sin_uso))

	print("golpes normales, con el jugador quieto:")
	for g in ["Plumazo", "Aletazo"]:
		_acomodar(1.8)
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
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.44) < 0.06, "%-9s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	print("cada ataque: contra uno que se queda quieto y contra uno que se corre cuando ve la marca")
	for k in QUITA:
		var arriba: bool = k in ARRIBA
		var linea := ""
		var bien := true
		for corre in [false, true]:
			_acomodar(float(QUITA[k][0]), arriba)
			await _espera(0.4)
			var v0: float = actor.vida
			var fijo := float(kit.PLAN[k][0])
			var desde := -1.0
			var iba := v0
			var cuantos := 0
			var primero := -1.0
			var empezo: bool = kit._hacer(k, 0.12)
			var t := 0.0
			while kit._nombre == k and t < 9.0:
				await get_tree().process_frame
				t += get_process_delta_time()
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
				bien = bien and q <= espera_ * 0.5
				linea += " · corriéndose %.2f" % q
			else:
				bien = bien and empezo and q >= espera_ * 0.86 and q <= espera_ * 1.14
				linea += "dura %.2f s, el primero a los %.2f, quita %.2f en %d (se espera %.2f)" % [t, primero, q, cuantos, espera_]
		_ok(bien, "%-12s %s" % [k, linea])
	await _comprobar_vuelo(kit)
	print("OK Búho hechicero" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Espera hasta que pase algo (o hasta `s` segundos). Devuelve cuánto tardó, o -1 si no pasó.
func _hasta(s: float, que: Callable) -> float:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if que.call():
			return t
	return -1.0


func _comprobar_vuelo(kit) -> void:
	print("despega, pelea desde arriba y aterriza:")
	var ataque := float(ficha.ataque)
	_acomodar(3.0)
	kit._vuela_en = 0.0
	kit._pausa = 0.0
	var hizo := []
	var alto := [0.0, 0.0]
	var v0: float = actor.vida
	var tarda: float = await _hasta(3.0, func() -> bool: return kit._volando)
	var dura: float = await _hasta(40.0, func() -> bool:
		if kit._nombre != "" and (hizo.is_empty() or hizo[-1] != kit._nombre):
			hizo.append(kit._nombre)
		alto[0] = maxf(alto[0], raton.global_position.y - centro.y)
		alto[1] = maxf(alto[1], absf(raton._pivote.position.y + raton.global_position.y - centro.y))
		return not kit._volando)
	await _espera(0.5)
	_ok(tarda > 0.0 and dura > 9.0 and dura < 22.0 and hizo.size() == 5 and hizo[0] == "despega" and hizo[-1] == "aterriza" and absf(alto[0] - 1.6) < 0.05 and alto[1] < 0.06,
			"%.1f s arriba: %s; el blanco sube %.2f bloques y el modelo no se corre (%.2f). Le quitó %.1f veces su ataque" % [dura, str(hizo), alto[0], alto[1], (v0 - actor.vida) / ataque])
	_ok(absf(raton.global_position.y - centro.y) < 0.02 and absf(raton._pivote.position.y) < 0.02 and not kit.ocupado() and kit._clip in ["Guardia", "Correr", "Caminar"], "y sigue en tierra (%s)" % kit._clip)

	print("lo botan:")
	for como in ["golpes", "aturdido", "congelado"]:
		_acomodar(3.0, true)
		await _espera(0.4)
		kit._hacer("rayo", 0.15)
		await _espera(0.5)
		if como == "golpes":
			for i in 5:
				raton.recibir_golpe(int(raton.vida_max * 0.05))
				await _espera(0.1)
		else:
			raton.get_node("Estados").aplicar(como, 1.0, 0.0, actor.global_position)
		await _espera(0.2)
		var clip: String = kit._clip
		var y0: float = raton.global_position.y - centro.y
		var suelo: float = await _hasta(6.0, func() -> bool: return kit._que == kit.NADA and not kit._volando)
		if como == "congelado":
			_ok(clip == "Rayo_de_luna" and y0 > 1.5 and suelo < 0.0 and kit._volando, "congelado: se queda duro arriba y después sigue volando (%s)" % kit._clip)
		else:
			_ok(clip == "Derribado" and suelo > 2.5 and suelo < 4.0 and raton.global_position.y - centro.y < 0.05, "%s: %s, queda en el piso %.1f s" % [como, clip, suelo])

	print("en el rasante se le puede pegar donde está de verdad, y si lo derrotan ahí, ahí cae:")
	for muere in [false, true]:
		_acomodar(3.0, true)
		await _espera(0.4)
		kit._hacer("rasante", 0.15)
		var aparte := [0.0, 0.0, 0.0]
		var largo: float = await _hasta(1.2 if muere else 5.0, func() -> bool:
			var cuerpo: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit._pecho)).origin
			if kit._t > 0.8 and kit._t < 2.9 and kit._nombre == "rasante":
				aparte[0] = maxf(aparte[0], kit._plano(cuerpo - raton.global_position).length())
				aparte[1] = maxf(aparte[1], kit._plano(raton.global_position - centro).length())
			return kit._nombre != "rasante" and kit._volando)
		if muere:
			var donde: Vector3 = raton.global_position
			raton.recibir_golpe(int(raton.vida_max) + 1)
			await _espera(1.0)
			var cuerpo: Vector3 = (kit.esq.global_transform * kit.esq.get_bone_global_pose(kit._pecho)).origin
			_ok(kit._plano(donde - centro).length() > 2.0 and kit._plano(cuerpo - donde).length() < 0.8 and absf(raton._pivote.position.length()) < 0.02, "cae a %.1f bloques de su lugar, donde lo derrotaron (se corrió %.2f)" % [kit._plano(donde - centro).length(), kit._plano(cuerpo - donde).length()])
			raton.free()
			raton = _otro()
			kit = raton._kit
			await _espera(0.2)
		else:
			_ok(largo > 3.0 and aparte[0] < 0.35 and aparte[1] > 4.0 and kit._sale == Vector3.ZERO and kit._plano(raton.global_position - centro).length() < 1.2, "va con él hasta %.1f bloques (se separan %.2f) y vuelve a su lugar" % [aparte[1], aparte[0]])

	print("lo que no debe quedar mal:")
	for como in ["lo cortan", "muere"]:
		_acomodar(3.0, true)
		await _espera(0.4)
		kit._hacer("bombazo", 0.15)
		var traga: float = await _hasta(3.0, func() -> bool: return kit._tragado != null)
		await _espera(0.2)
		var escondido: bool = not actor.modelo.visible
		if como == "muere":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		else:
			raton.get_node("Estados").aplicar("aturdido", 1.0, 0.0, actor.global_position)
		await _espera(0.2)
		_ok(traga > 1.0 and escondido and actor.modelo.visible, "%s con el jugador adentro del grimorio: el jugador vuelve a verse" % como)
	print("muere en el aire:")
	var clips := []
	var t: float = await _hasta(12.0, func() -> bool:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != kit._clip):
			clips.append(kit._clip)
		return not is_instance_valid(raton))
	_ok(clips == ["Derribado", "Muerte"] and t > 2.5 and t < 5.0, "%s y desaparece a los %.1f s" % [str(clips), t])
	raton = _otro()
	kit = raton._kit
	_acomodar(3.2)
	await _espera(0.3)
	kit._hacer("picada")
	await _espera(0.95)
	var salto: float = kit.sube
	raton.recibir_golpe(int(raton.vida_max) + 1)
	await _espera(0.3)
	_ok(salto > 1.0 and kit._clip == "Derribado" and kit.sube == 0.0, "en pleno salto de la picada (a %.1f bloques) también cae primero (%s)" % [salto, kit._clip])
	raton.free()
	print("muere en tierra, reaparece y lo encuentra:")
	raton = _otro()
	kit = raton._kit
	await _espera(0.4)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	clips.clear()
	t = await _hasta(12.0, func() -> bool:
		if is_instance_valid(raton) and (clips.is_empty() or clips[-1] != kit._clip):
			clips.append(kit._clip)
		return not is_instance_valid(raton))
	_ok(clips[-1] == "Muerte" and t > 4.6 and t < 5.6, "%s y desaparece a los %.1f s" % [str(clips), t])
	raton = _otro(Vector3.ZERO, {}, true)
	kit = raton._kit
	_ok(kit._clip == "Aparecer", "vuelve con su entrada (%s)" % kit._clip)

	print("barrancos y agua:")
	raton.free()
	raton = _otro()
	kit = raton._kit
	arena.meseta = 5
	var tierra := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	forma.shape.size = Vector3(40, 3.6, 20)
	tierra.add_child(forma)
	tierra.position = Vector3(0, 1.8, 15)
	arena.add_child(tierra)
	_acomodar(8.0)
	var vio_volar := [false]
	t = await _hasta(50.0, func() -> bool:                    # (a veces aterriza al pie del barranco y sube en el vuelo siguiente)
		vio_volar[0] = vio_volar[0] or kit._volando
		return vio_volar[0] and not kit._volando and raton.global_position.z > 5.0)
	await _espera(0.4)
	_ok(t > 0.0 and absf(raton.global_position.y - 3.6) < 0.1 and raton._estado == "caza", "el jugador está arriba de un barranco: lo sigue volando y aterriza al lado a los %.1f s" % t)
	actor.set("invisible", true)
	t = await _hasta(14.0, func() -> bool: return raton._estado == "paseo")
	actor.set("invisible", false)
	_ok(t > 0.0 and raton.global_position.length() < 1.5 and absf(raton.global_position.y) < 0.1, "y después baja solo a su casa (%.1f s)" % t)
	arena.meseta = 999
	tierra.free()
	arena.rio = 3
	_acomodar(3.0)
	actor.colocar(Vector3(9, 0, 0))
	t = await _hasta(20.0, func() -> bool: return raton._estado != "caza")
	_ok(t > 2.0 and raton.global_position.x < 3.0, "si hay agua en el medio, lo mira un rato desde la orilla y se vuelve (%.1f s)" % t)
	arena.rio = 999

	print("pelea entera contra un jugador que se queda quieto, 120 segundos (y por la mitad de la vida, enfurecido):")
	for media in [false, true]:
		_nuevo()
		kit = raton._kit
		_acomodar(2.5)
		kit._pausa = 1.0
		kit._vuela_en = 6.0
		raton._enfriamiento = 0.0
		if media:
			raton.vida = raton.vida_max * 0.45
			kit._vida = raton.vida
		var cuenta := {}
		var antes := [""]
		var peor := [0.0, 0.0]
		var ventana := []
		v0 = actor.vida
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
		_ok(veces <= 62.0 and veces >= 36.0, "%s le quitó %.1f veces su ataque (el de antes, 60); en los peores 10 segundos, %.1f. Usó %s" % ["enfurecido" if media else "tranquilo", veces, peor[0], str(cuenta)])
	await _espera(3.0)
	raton.free()
	await _espera(4.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)

	print("los otros dos búhos siguen como eran, y los tres sueltan la pluma:")
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id in ["buho_del_rey", "buho_nival"]:
			raton = _otro(Vector3.ZERO, f)
			var malla := raton._escena_modelo.resource_path as String
			_ok(raton._kit == null and malla.contains("/buho_antiguo/") and str(f.modelo) == "buho", "%s: %s" % [f.nombre, malla])
			raton.poner_calidad(3)
			_ok(raton._escena_modelo.resource_path.contains("monstruos_bajo/buho_antiguo/"), "  y en un celular viejo, %s" % raton._escena_modelo.resource_path)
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
	kit._vuela_en = 6.0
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
			corre = randf() < 0.62
			lado = d.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0) - d.normalized() * 0.5
		actor.entrada = Vector2.ZERO
		if t < 2.0 or raton._estado == "ko":
			pass
		elif corre and kit.PLAN.has(vio) and kit._t > float(kit.PLAN[vio][0]) + 0.12 and kit._t < float(kit.PLAN[vio][0]) + 0.85:
			_andar(lado.normalized())
		elif d.length() > 1.9:
			_andar(d.normalized())
		elif pega <= 0.0 and d.y < 2.0:
			pega = 1.0
			actor._angulo = atan2(d.x, d.z)
			actor.atacar()
		var quiere: Vector3 = raton.global_position.lerp(actor.global_position, 0.45) + Vector3(0, 1.4, 0)
		foco = foco.lerp(quiere, 1.0 - exp(-3.0 * dt))
		if d.length() > 1.2:                                    # del lado del gato y un poco al costado: a él se le ve la cara
			giro = lerp_angle(giro, atan2(-d.x, -d.z) - 0.72, 1.0 - exp(-1.3 * dt))
		_mirar(foco, giro, 0.27, 7.8)
	get_tree().quit()


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0].trim_prefix("aire/")
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		_mirar(centro + Vector3(0, 1.2, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(float(q[6]) if q.size() > 6 else 3.0, q[0].begins_with("aire/"))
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
		elif raton._kit.anim.has_animation(cual) and cual != "Flotar":
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		_mirar(centro.lerp(actor.global_position, 0.4) + Vector3(0, 1.3, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
