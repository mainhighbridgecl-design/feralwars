extends "res://pruebas/maine_coon.gd"
## El Siamés con esqueleto, el monje: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada una de sus quince habilidades (CUALES="codazo,..." para unas pocas).

const RecetasSiames := preload("res://juego3d/habilidades/recetas_siames.gd")


func _init() -> void:
	raza = "gato_siames"
	se_llama = "Siamés"
	porte_ = 1.0
	habs = RecetasSiames.HABILIDADES
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Habla", "Coco", "Wai_kru"]


func _ready() -> void:
	await super()
	if OS.get_environment("DISPAROS") != "":                # correrla con --fixed-fps 60, para que los segundos sean los del juego
		await _disparos(OS.get_environment("DISPAROS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("DISPAROS") != "" or super()


## Lo que solo hace él: pega igual sin los puños, la patada llega volando y el paso del viento avanza lo que dice.
func _propias() -> void:
	print("lo suyo:")
	var v: Vivo = actor.vivo
	_ok(v.clase == "" and v._mallas[0].has("arma"), "es monje de siempre: lleva lo suyo y nada de las clases del Maine Coon")
	_ok(v.punta_arma().distance_to(v.palma(v._mano)) < 0.01, "lo que sale del arma sale de su mano")
	for h: Array in [["patada_voladora", 4.0], ["paso_del_viento", 6.0]]:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		muneco.global_position = Vector3(6, 0, -6)
		await _quieto(1.0)
		_lanzar(h[0])
		await _espera(0.9)
		var d := Vector2(actor.global_position.x, actor.global_position.z).length()
		_ok(absf(d - float(h[1])) < 0.5, "%s: avanza %.2f bloques" % [h[0], d])
		await _espera(0.8)
	lanza.mejoras.clear()                                  # la de no recibir daño se cuenta con el reloj de verdad, y esta prueba corre más rápido
	muneco.global_position = Vector3(0, 0, 1.6)
	actor.colocar(Vector3.ZERO)
	await _espera(0.2)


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
		m.global_position = Vector3(x, 0, 2.4)
		otros.append(m)
	_mirar(Vector3(0, 0.9, 1.0), deg_to_rad(60), deg_to_rad(20), 6.6)
	await _espera(0.5)
	for h: String in cuales:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		muneco.global_position = Vector3(0, 0, 1.5)
		await _quieto(1.2)
		var momentos := [0.13, 0.24, 0.33, 0.45, 0.62, 0.95]
		match h:
			"ataque":
				momentos = [0.12, 0.17, 0.30, 0.50, 0.56]
				actor.golpes = 2
			"torbellino", "remolino", "tornado", "meditacion", "mil_palmas", "puno_del_dragon", "toque_vital", "cien_golpes", "explosion_de_chi":
				momentos = [0.27, 0.45, 0.70, 0.95, 1.25, 1.60]
		if h == "ataque":
			actor.vivo._golpes_vistos = 2
			actor.atacar()
		else:
			_lanzar(h)
		var t := 0.0
		for i in momentos.size():
			while t < float(momentos[i]) - 0.001:
				await get_tree().process_frame
				t += get_process_delta_time()
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [carpeta, h, i], 0.92)
		for i in 2:
			otros[i].global_position = Vector3(-1.7 + 3.4 * i, 0, 2.4)
		await _espera(3.0)
		print("fotos de ", h)
