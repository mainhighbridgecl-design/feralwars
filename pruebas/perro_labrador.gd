extends "res://pruebas/maine_coon.gd"
## El Labrador de antes, el brujo. Desde que él cambió de diseño (pruebas/labrador_luna.gd) solo la usa la hembra (pruebas/perro_labrador_hembra.gd). Es la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada uno de sus quince maleficios (CUALES="eclipse,..." para unos pocos; DETRAS=1 con la cámara de jugar).

const RecetasLabrador := preload("res://juego3d/habilidades/recetas_labrador_brujo.gd")
const CERCA := ["sello_de_piedra", "espiritu_guardian", "aullido_fantasma"]


func _init() -> void:
	raza = "perro_labrador"
	se_llama = "Labrador"
	porte_ = 1.03                                           # 2,00
	habs = RecetasLabrador.SALE.keys()
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_rasca", "Se_sacude", "Escarba", "Se_estira"]


func _ready() -> void:
	await super()
	if OS.get_environment("DISPAROS") != "":                # correrla con --fixed-fps 60, para que los segundos sean los del juego
		await _disparos(OS.get_environment("DISPAROS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("DISPAROS") != "" or super()


## Lo que solo hace él: la magia le sale de la luna del báculo y de la palma, lo que se carga lo suelta a tiempo, su golpe es un orbe de sombra, y la manada corre y muerde.
func _propias() -> void:
	print("lo suyo:")
	var v: Vivo = actor.vivo
	_ok(v.clase == "" and v._mallas[0].has("arma"), "es brujo de siempre: lleva lo suyo y nada de las clases del Maine Coon")
	_ok(v._esq.find_bone("LuzB") >= 0 and v.punta_arma().distance_to(v.lugar("LuzB").origin) < 0.45, "la punta del báculo es su luna (a %.2f)" % v.punta_arma().distance_to(v.lugar("LuzB").origin))
	for h: String in ["orbe_sombrio", "vacio", "eclipse", "maldicion_ancestral"]:
		await _quieto(1.0)
		var s := float(actor.progreso.habilidad("labrador__" + h)["mecanica"].get("casteo", 0.0))
		_conjura(h)
		await _espera(s * 0.5)
		var antes := v._clip
		var hay := _maleficios()
		await _espera(s * 0.5 + 0.21)
		var sale: float = v._sale[antes]
		_ok(antes == v._habilidades[h] and v._clip == antes and hay >= 1 and absf(v._t - sale) < 0.06, "%s: se carga %.1f s con su gesto y sale a los %.2f de %.2f" % [h, s, v._t, sale])
		await _espera(1.6)
		for m in _maleficios_vivos():
			m.queue_free()
	await _quieto(1.0)
	_conjura("eclipse", 0.8)
	await _espera(1.0)
	_ok(v._cargando == "" and v._que < v.GOLPE, "si la corta, suelta el gesto (%s)" % v._clip)
	await _espera(3.0)
	_ok(_maleficios() == 0, "y no queda nada dando vueltas (%d)" % _maleficios())
	for ella: bool in [true]:                                # él cambió de diseño y tiene otras piezas: pruebas/labrador_luna.gd
		var faltan := []
		for n: String in ["Orbe", "Media", "MediaA", "Cola", "Fuego", "FuegoS", "Polilla", "Garra0", "Garra1", "Zarpa", "Hoyo", "Sombra", "Nada", "BordeS", "BordeA", "BordeE", "DomoE", 
				"DomoS", "Remolino", "CuboN", "CuboS", "CuboA", "Luna", "Corona", "Sello", "SelloP", "SelloE", "Sello2", "Runa0", "Runa1", "Runa2", "Runa3", "Calavera", 
				"CalaveraS", "HuesoE", "HuesoN", "LoboT", "LoboC", "LoboM", "LoboA", "LoboB", "LoboK", "SomT", "SomC", "SomM", "SomA", "SomB", "SomK", "PerroC", "Tajo", 
				"Frasco", "Trozo", "Burbuja", "Nube0", "Nube1", "Pulga", "Ojo", "ParpadoA", "ParpadoB", "Pico0", "Pico1", "Pico2", "Lapida0", "Lapida1", "Lapida2", "Lapida3", 
				"Roca0", "Roca1", "Costra", "GrietaS", "GrietaA", "OndaS", "DestS", "BrilloS", "OndaA", "DestA", "BrilloA", "OndaE", "DestE", "BrilloE", "OndaP", "DestP", 
				"BrilloP", "EspiralS", "EspiralA", "EspiralE", "HazS", "HazA", "HazE", "HazP", "BarraS", "BarraA", "BarraP", "FulgorS", "FulgorA", "FulgorP", "AroS", "AroA", 
				"AroE", "AroP", "Rayito", "Chispazo0", "Chispazo1", "Chispazo2"]:
			if RecetasLabrador.Sombras.malla(n, ella) == null:
				faltan.append(n)
		_ok(faltan.is_empty(), "las piezas de sus maleficios están todas (%s) %s" % ["ella" if ella else "él", faltan])
	await _quieto(1.0)
	muneco.global_position = actor.global_position + Vector3(0, 0, 5)
	await _conjura("manada_espectral")
	await _espera(2.6)
	var de_ella: Array = _maleficios_vivos().filter(func(m) -> bool: return m.que == "manada_espectral" and not m.cargando)
	var lobos: Array = de_ella[0].lobos if not de_ella.is_empty() else []
	_ok(lobos.size() == 4, "la manada: salen los cuatro lobos (%d)" % lobos.size())
	await _espera(1.6)
	lobos = de_ella[0].lobos if not de_ella.is_empty() and is_instance_valid(de_ella[0]) else []
	_ok(lobos.any(func(l: Array) -> bool: return l[3] > 0.0) and lobos.all(func(l: Array) -> bool: return (l[0] as Vector3).distance_to(Vector3(0, 0, 5)) < 2.4), "llegan hasta el muñeco y lo muerden (a %s)" % [lobos.map(func(l: Array) -> float: return snappedf((l[0] as Vector3).distance_to(Vector3(0, 0, 5)), 0.1))])
	for m in de_ella:
		m.queue_free()
	await _quieto(0.6)
	muneco.global_position = actor.global_position + Vector3(0, 0, 5)
	actor.atacar()
	var sale := -1.0
	for i in 90:
		await get_tree().process_frame
		if sale < 0.0 and get_tree().current_scene.find_children("*", "", true, false).any(func(n: Node) -> bool: return n.get("que") is String and n.que == "tiro"):
			sale = actor.vivo._t
	_ok(sale > 0.0, "su golpe suelta un orbe de sombra (en el segundo %.2f de %s)" % [sale, actor.vivo._clip])
	await _espera(1.0)


## Lo lanza como en el juego: si se carga, primero la carga entera. `corta`: a los cuántos segundos de carga se arrepiente.
func _conjura(h: String, corta := -1.0) -> void:
	var id := "labrador__" + h
	var mec: Dictionary = actor.progreso.habilidad(id)["mecanica"]
	var s := float(mec.get("casteo", 0.0))
	if s > 0.0:
		var ef: Array = lanza.mostrar_carga(actor, id, mec, s, "")
		await _espera(s if corta < 0.0 else corta)
		lanza.quitar_carga(actor, ef, corta >= 0.0)
		if corta >= 0.0:
			return
	_lanzar(h)


func _maleficios_vivos() -> Array:
	return get_tree().current_scene.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n is RecetasLabrador.Maleficio)


func _maleficios() -> int:
	return _maleficios_vivos().size()


func _disparos(carpeta: String) -> void:
	letrero.visible = false
	control.visible = false
	var cuales: Array = Array(OS.get_environment("CUALES").split(",", false)) if OS.get_environment("CUALES") != "" else ["ataque"] + habs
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
		muneco.global_position = Vector3(0, 0, 2.0 if h == "sello_de_piedra" else 2.6 if h == "aullido_fantasma" else 4.4)
		for i in 2:
			otros[i].global_position = Vector3(-1.9 + 3.8 * i, 0, 0.9 if cerca else 5.0)
		_mirar(Vector3(0, 1.3 if h in ["eclipse", "maldicion_ancestral", "mal_de_ojo"] else 0.95, 0.3 if cerca else 2.0), deg_to_rad(34 if cerca else 58), deg_to_rad(16), 11.0 if h in ["eclipse", "maldicion_ancestral"] else 7.4 if cerca else 8.6)
		if OS.get_environment("DETRAS") != "":              # como se juega: la cámara por encima del hombro
			_mirar(Vector3(-0.60, 1.35, 0), PI, deg_to_rad(9), 3.0)
			get_viewport().get_camera_3d().fov = 62.0
		await _quieto(1.2)
		var s := float(actor.progreso.habilidad("labrador__" + h)["mecanica"].get("casteo", 0.0)) if h != "ataque" else 0.0
		var momentos: Array = [0.12, 0.30, 0.38, 0.46, 0.56, 0.70] if h == "ataque" else [0.24, 0.36, 0.55, 0.85, 1.25, 2.2] if s <= 0.0 else [s * 0.45, s * 0.92, s + 0.26, s + 0.48, s + 0.85, s + 2.0]
		if h == "ataque":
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
		for m in _maleficios_vivos():
			m.queue_free()
		for x in arena.get_children():
			if x.get("al_final") != null:
				x.queue_free()
		await _espera(1.4)
		print("fotos de ", h)
