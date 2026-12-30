extends "res://pruebas/maine_coon.gd"
## El Angora con esqueleto, el clérigo: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada uno de sus quince milagros (CUALES="juicio,..." para unos pocos).

const RecetasAngora := preload("res://juego3d/habilidades/recetas_angora_clerigo.gd")
const CURAN := ["luz_curativa", "circulo_de_luz", "bendicion", "oracion", "renacer", "purificar"]


func _init() -> void:
	raza = "gato_angora"
	se_llama = "Angora"
	porte_ = 0.98                                           # 1,90
	habs = RecetasAngora.SALE.keys()
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Se_peina", "Polilla", "Se_estira"]


func _ready() -> void:
	await super()
	if OS.get_environment("DISPAROS") != "":                # correrla con --fixed-fps 60, para que los segundos sean los del juego
		await _disparos(OS.get_environment("DISPAROS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("DISPAROS") != "" or super()


## Lo que solo hace él: la magia le sale de la luz del bastón y de la palma, lo que se carga lo suelta a tiempo, y su golpe es una estrella de vidrio.
func _propias() -> void:
	print("lo suyo:")
	var v: Vivo = actor.vivo
	_ok(v.clase == "" and v._mallas[0].has("arma"), "es clérigo de siempre: lleva lo suyo y nada de las clases del Maine Coon")
	_ok(v._esq.find_bone("LuzB") >= 0 and v.punta_arma().distance_to(v.lugar("LuzB").origin) < 0.45, "la punta del bastón es su luz (a %.2f)" % v.punta_arma().distance_to(v.lugar("LuzB").origin))
	for h: String in ["luz_curativa", "oracion"]:
		await _quieto(1.0)
		var s := float(actor.progreso.habilidad("angora__" + h)["mecanica"].get("casteo", 0.0))
		_conjura(h)
		await _espera(s * 0.5)
		var antes := v._clip
		var hay := _milagros()
		await _espera(s * 0.5 + 0.21)
		var sale: float = v._sale[antes]
		_ok(antes == v._habilidades[h] and v._clip == antes and hay >= 1 and absf(v._t - sale) < 0.06, "%s: se carga %.1f s con su gesto y la luz sale a los %.2f de %.2f" % [h, s, v._t, sale])
		await _espera(1.6)
	await _quieto(1.0)
	_conjura("oracion", 0.8)
	await _espera(1.0)
	_ok(v._cargando == "" and v._que < v.GOLPE, "si la corta, suelta el gesto (%s)" % v._clip)
	await _espera(3.0)
	_ok(_milagros() == 0, "y no queda nada dando vueltas (%d)" % _milagros())
	for ella: bool in [false, true]:
		var faltan := []
		for n: String in ["Pluma0", "Pluma1", "PlumaB", "Cruz", "Runa0", "Runa1", "Runa2", "Runa3", "Sello", "Sello2", "OndaO", "OndaB", "OndaC", "DestO", "DestB", "DestC", "HazO", "HazB", "HazC", "AlaD", "AlaI",
				"BordeO", "BordeB", "BordeDomo", "Vitral", "PlumaDomo", "Grieta", "Esquirla", "EsquirlaT", "EsquirlaC", "Cubito", "Gota", "Humito", "Vela", "Flama", "Farol", "Martillo", "EstrellaL", "Brillo", "BrilloC",
				"Cometa", "Espiral", "EspiralC", "EspiralG", "Nimbo", "GrietaPiso", "Barra", "Fulgor", "Rayito", "Saeta"]:
			if RecetasAngora.Plumas.malla(n, ella) == null:
				faltan.append(n)
		_ok(faltan.is_empty(), "las piezas de sus milagros están todas (%s) %s" % ["ella" if ella else "él", faltan])
	await _quieto(0.6)
	muneco.global_position = actor.global_position + Vector3(0, 0, 5)
	actor.atacar()
	var sale := -1.0
	for i in 90:
		await get_tree().process_frame
		if sale < 0.0 and get_tree().current_scene.find_children("*", "", true, false).any(func(n: Node) -> bool: return n.get("que") is String and n.que == "tiro"):
			sale = actor.vivo._t
	_ok(sale > 0.0, "su golpe suelta una estrella de vidrio (en el segundo %.2f de %s)" % [sale, actor.vivo._clip])
	await _espera(1.0)


## Lo lanza como en el juego: si se carga, primero la carga entera. `corta`: a los cuántos segundos de carga se arrepiente.
func _conjura(h: String, corta := -1.0) -> void:
	var id := "angora__" + h
	var mec: Dictionary = actor.progreso.habilidad(id)["mecanica"]
	var s := float(mec.get("casteo", 0.0))
	if s > 0.0:
		var ef: Array = lanza.mostrar_carga(actor, id, mec, s, "")
		await _espera(s if corta < 0.0 else corta)
		lanza.quitar_carga(actor, ef, corta >= 0.0)
		if corta >= 0.0:
			return
	_lanzar(h)


func _milagros() -> int:
	return get_tree().current_scene.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n is RecetasAngora.Milagro).size()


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
		var cerca := h in CURAN or h in ["escudo_de_luz", "barrera_sagrada", "santuario", "luz_cegadora"]
		muneco.global_position = Vector3(0, 0, 2.2 if h in ["luz_cegadora", "martillo_de_luz"] else 3.8)
		if h in ["luz_cegadora"]:
			for i in 2:
				otros[i].global_position = Vector3(-1.9 + 3.8 * i, 0, 1.0)
		_mirar(Vector3(0, 0.95, 0.3 if cerca else 1.7), deg_to_rad(38 if cerca else 60), deg_to_rad(18), 7.2 if h in ["santuario", "circulo_de_luz", "bendicion", "juicio", "estrella_fugaz"] else 5.4 if cerca else 7.0)
		await _quieto(1.2)
		var momentos := [0.13, 0.26, 0.42, 0.62, 0.95, 1.40]
		match h:
			"ataque":
				momentos = [0.12, 0.30, 0.36, 0.40, 0.50, 0.62]
			"luz_curativa":
				momentos = [0.45, 0.78, 0.90, 1.05, 1.30, 1.70]
			"oracion":
				momentos = [0.60, 1.30, 1.55, 1.80, 2.10, 2.60]
			"circulo_de_luz", "bendicion", "santuario", "renacer", "escudo_de_luz", "barrera_sagrada":
				momentos = [0.27, 0.50, 0.80, 1.30, 2.20, 3.20]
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
		for i in 2:
			otros[i].global_position = Vector3(-1.7 + 3.4 * i, 0, 4.4)
		await _espera(4.0 if not h in ["circulo_de_luz", "bendicion", "santuario", "escudo_de_luz", "barrera_sagrada"] else 6.0)
		print("fotos de ", h)
