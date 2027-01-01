extends "res://pruebas/maine_coon.gd"
## El Beagle con esqueleto, el rastreador: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada uno de sus quince tiros y del ataque básico de sus tres armas (CUALES="jauria,..." para unos pocos; DETRAS=1 con la cámara de jugar).

const RecetasBeagle := preload("res://juego3d/habilidades/recetas_beagle_rastreador.gd")
const MODOS := ["", "pistolas", "rifle"]
const CERCA := ["mordisco"]


func _init() -> void:
	raza = "perro_beagle"
	se_llama = "Beagle"
	bando = "perros"
	amigo_ = "perro_labrador"
	porte_ = 0.95                                           # 1,85
	habs = RecetasBeagle.DURA.keys()
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_rasca", "Se_sacude", "Rastrea", "Galleta"]


func _ready() -> void:
	await super()
	if OS.get_environment("DISPAROS") != "":                # correrla con --fixed-fps 60, para que los segundos sean los del juego
		await _disparos(OS.get_environment("DISPAROS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("DISPAROS") != "" or super()


## Qué armas se le ven ahora.
func _armas(v: Vivo) -> Array:
	return ["arma", "arma_pistolas", "arma_rifle"].filter(func(n: String) -> bool: return v._mallas[v._nivel].has(n) and v._mallas[v._nivel][n].visible)


## Lo que solo hace él: su arma cambia de forma, cada tiro sale de la boca del cañón, apunta antes de la Jauría y para los gestos el arma se junta sola.
func _propias() -> void:
	print("lo suyo:")
	var v: Vivo = actor.vivo
	_ok(v.clase == "" and ["arma", "arma_pistolas", "arma_rifle"].all(func(n: String) -> bool: return v._mallas[0].has(n)), "es rastreador de siempre, con las tres formas de su arma")
	await _quieto(0.6)
	v.poner_modo("")                                        # las habilidades de arriba se las hicieron solo al modelo: que el jugador y él vuelvan a estar de acuerdo
	actor.poner_modo_arma("")
	for m: String in MODOS:
		while v._clip in Vivo.BEAGLE_GESTOS:                     # si está haciendo una de sus gracias, que la termine
			await get_tree().process_frame
		v._quieto = 0.0                                         # y que no empiece otra
		actor.poner_modo_arma(m)
		await _espera(0.4)
		var es := "arma" + ("_" + m if m != "" else "")
		_ok(v._modo == m and _armas(v) == [es], "con «%s» lleva %s (%s)" % [m, _armas(v), v._clip])
		var quieto: String = str(v._info["Guardia"]["anim"]).trim_suffix("_loop")
		_ok(quieto.contains("_p") == (m == "pistolas"), "  y se para a su manera (%s)" % quieto)
		_hacer_gesto("Risa")
		await _espera(0.3)
		_ok(_armas(v) == ["arma"], "  para reírse la junta (%s, %s)" % [v._clip, _armas(v)])
		await _espera(3.2)
		_ok(_armas(v) == [es] or v._clip in Vivo.BEAGLE_GESTOS, "  y después vuelve a la forma que tenía (%s, %s)" % [v._clip, _armas(v)])
		await _quieto(0.3)
	for h: String in habs:
		await _quieto(0.8)
		var mec: Dictionary = actor.progreso.habilidad("beagle__" + h)["mecanica"]
		var s := float(mec.get("casteo", 0.0))
		actor.poner_modo_arma(MODOS[1] if str(mec["arma"]) != "pistolas" else "")      # parte con otra: el tiro tiene que traer la suya
		await _espera(0.1)
		await _conjura(h)
		for i in 30:                                            # el juego la dibuja a los 0,20, cuando el gesto dispara (golpe_arma.gd)
			await get_tree().process_frame
			if _tiros_vivos().any(func(t: Node) -> bool: return not t.cargando):
				break
		var hay := _tiros_vivos()
		var suya := "arma" + ("_" + str(mec["arma"]) if str(mec["arma"]) != "escopeta" else "")
		_ok(v._clip == v._habilidades[h] and hay.size() == 1 and _armas(v) == [suya], "%s: %s con %s (%d)" % [h, v._clip, _armas(v), hay.size()])
		if not hay.is_empty():
			var lejos: float = (hay[0].to_global(hay[0].a) as Vector3).distance_to(v.boca())
			_ok(lejos < 0.45, "  sale de la boca del cañón (a %.2f)" % lejos)
		if s > 0.0:
			_ok(absf(v._t - 0.2) < 0.08, "  después de apuntar %.1f s (a los %.2f)" % [s, v._t])
		await _espera(float(RecetasBeagle.DURA[h]) + 0.3)
		_ok(_tiros_vivos().is_empty(), "  y no queda nada dando vueltas")
	await _quieto(1.0)
	_conjura("jauria", 0.5)
	await _espera(0.3)
	_ok(v._clip == "Apunta" and _tiros_vivos().size() == 1, "apunta con el láser (%s)" % v._clip)
	await _espera(0.9)
	_ok(v._clip != "Apunta" and _tiros_vivos().is_empty(), "si la corta, baja el rifle y se apaga (%s, %d)" % [v._clip, _tiros_vivos().size()])
	for ella: bool in [false, true]:
		var faltan := []
		for n: String in ["AroB", "AroE", "AroF", "AroR", "Astilla", "BarraB", "BarraE", "BarraF", "BarraR", "BordeE", "BordeF", "BrilloB", "BrilloE", "BrilloF", "BrilloR", "BrujulaB", "BrujulaE", "BrujulaR",
				"CanA", "CanB", "CanC", "CanK", "CanM", "CanO", "CanT", "Casquillo0", "Casquillo1", "DestB", "DestE", "DestF", "DestR", "DomoF", "EspiralB", "EspiralF", "EstA", "EstB", "EstC", "EstK", "EstM",
				"EstO", "EstT", "Estrella", "Estrellita", "Fogon", "FulgorB", "FulgorE", "FulgorF", "FulgorR", "Hoja0", "Hoja1", "Hoja2", "Hoja3", "Hoja4", "Hoja5", "Huella", "Humo0", "Humo1", "Humo2", "Llama0",
				"Llama1", "OndaB", "OndaE", "OndaF", "OndaR", "Quemado", "Raiz0", "Raiz1", "Raiz2", "RosaB", "RosaR", "Tajo", "Tapon", "TejaF", "Trazo", "TrazoB", "TrazoE", "Vaina"]:
			if RecetasBeagle.Cartuchera.malla(n, ella) == null:
				faltan.append(n)
		_ok(faltan.is_empty(), "las piezas de sus tiros están todas (%s) %s" % ["ella" if ella else "él", faltan])
	for m: String in MODOS:
		actor.poner_modo_arma(m)
		await _quieto(1.0)
		muneco.global_position = actor.global_position + Vector3(0, 0, 3.6)
		actor.atacar()
		var sale := -1.0
		var de := -1.0
		for i in 90:
			await get_tree().process_frame
			var t := _tiros_vivos()
			if sale < 0.0 and not t.is_empty():
				sale = v._t
				de = minf((t[0].to_global(t[0].a) as Vector3).distance_to(v.boca("I")), (t[0].to_global(t[0].a) as Vector3).distance_to(v.boca("D")) if m == "pistolas" else 9.0)
		_ok(sale > 0.0 and de < 0.3, "su golpe con «%s» dispara en el segundo %.2f de %s, desde el cañón (a %.2f)" % [m, sale, v._clip, de])
	actor.poner_modo_arma("")
	await _espera(1.0)


func _hacer_gesto(c: String) -> void:
	actor.vivo._hacer(c, actor.vivo.GESTO)


## La lanza como en el juego: cambia el arma y, si se carga, primero apunta. `corta`: a los cuántos segundos se arrepiente.
func _conjura(h: String, corta := -1.0) -> void:
	var id := "beagle__" + h
	var mec: Dictionary = actor.progreso.habilidad(id)["mecanica"]
	actor.poner_modo_arma("" if str(mec["arma"]) == "escopeta" else str(mec["arma"]))
	var s := float(mec.get("casteo", 0.0))
	if s > 0.0:
		var ef: Array = lanza.mostrar_carga(actor, id, mec, s, "")
		await _espera(s if corta < 0.0 else corta)
		lanza.quitar_carga(actor, ef, corta >= 0.0)
		if corta >= 0.0:
			return
	_lanzar(h)


func _tiros_vivos() -> Array:
	return get_tree().current_scene.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n is RecetasBeagle.Tiro and not n.is_queued_for_deletion())


func _disparos(carpeta: String) -> void:
	letrero.visible = false
	control.visible = false
	var cuales: Array = Array(OS.get_environment("CUALES").split(",", false)) if OS.get_environment("CUALES") != "" else ["ataque", "ataque_pistolas", "ataque_rifle"] + habs
	var otros := []
	for x in [-1.7, 1.7]:
		var m: Node3D = load("res://juego3d/combate/muneco3d.tscn").instantiate()
		m.mundo = arena
		arena.add_child(m)
		m.colocar(Vector2i(0, 5))
		m.global_position = Vector3(x, 0, 4.4)
		otros.append(m)
	await _espera(0.5)
	for h: String in cuales:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		var cerca := h in CERCA
		var basico := h.begins_with("ataque")
		muneco.global_position = Vector3(0, 0, 1.6 if cerca else 3.6)
		for i in 2:
			otros[i].global_position = Vector3(-1.9 + 3.8 * i, 0, 3.0 if cerca else 4.6)
		_mirar(Vector3(0, 0.95, 0.3 if cerca else 1.8), deg_to_rad(40 if cerca else 62), deg_to_rad(15), 5.4 if cerca else 7.4)
		if OS.get_environment("DETRAS") != "":              # como se juega: la cámara por encima del hombro
			_mirar(Vector3(-0.60, 1.35, 0), PI, deg_to_rad(9), 3.0)
			get_viewport().get_camera_3d().fov = 62.0
		if basico:
			actor.poner_modo_arma(h.trim_prefix("ataque").trim_prefix("_"))
		await _quieto(1.2)
		var s := float(actor.progreso.habilidad("beagle__" + h)["mecanica"].get("casteo", 0.0)) if not basico else 0.0
		var momentos: Array = [0.20, 0.34, 0.38, 0.44, 0.52, 0.70] if basico else [0.22, 0.28, 0.38, 0.55, 0.85, 1.4] if s <= 0.0 else [s * 0.45, s * 0.92, s + 0.24, s + 0.34, s + 0.55, s + 0.85]
		if basico:
			actor.atacar()
		else:
			_conjura(h)
		var t := 0.0
		for i in momentos.size():
			while t < float(momentos[i]) - 0.001:
				await get_tree().process_frame
				t += get_process_delta_time()
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [carpeta, h, i], 0.92)
		await _espera(1.0)
		for m in _tiros_vivos():
			m.queue_free()
		for x in arena.get_children():
			if x.get("al_final") != null:
				x.queue_free()
		await _espera(1.4)
		print("fotos de ", h)
