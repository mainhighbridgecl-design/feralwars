extends "res://pruebas/maine_coon.gd"
## El Mastín tibetano: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Está prendido en el juego desde el 28-dic-2026; para apagarlo, ponerlo en Vivo.apagadas (juego3d/jugador/personaje_vivo.gd). Acá sale prendido igual.


func _init() -> void:
	raza = "perro_mastin_tibetano"
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Mastín tibetano"
	marco_ = [Vector2i(1272, 1532), 2.62, Vector3(0.13, 1.10, 0.0), -0.12]      # más ancho, por la puerta
	if OS.get_environment("CLASE") == "berserker":          # las hachas llegan al suelo
		marco_ = [Vector2i(1272, 1532), 2.66, Vector3(0.10, 0.90, 0.0), -0.12]
	elif OS.get_environment("CLASE") == "chaman":
		marco_ = [Vector2i(1272, 1532), 2.58, Vector3(0.10, 1.00, 0.0), -0.12]
	Vivo.clases_apagadas = []
	habs = ["portazo", "puerta_voladora", "echar_la_tranca", "aldabazo", "cinco_portazos", "mazazo_en_cruz", "luz_del_farol", "pisoton_de_luz", "gran_cruz", "cae_la_cumbre",
			"provocar", "cordada", "refugio", "sacrificio", "canto_de_la_montana"]      # lo que hace cada una lo revisa pruebas/paladin.gd
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Mirilla", "Se_estira"]


const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _ready() -> void:
	if OS.get_environment("PANTALLA") != "":                # PANTALLA=/foto.png [OJOS=2] [ELIGE=3]: la pantalla de personalizar con él, a 1920x1080 (ELIGE: después toca ese)
		Vivo.apagadas = []
		var p := await _pantalla([0, 0, 0, 0, 0, 0, 0, 0, int(OS.get_environment("OJOS"))])
		await get_tree().create_timer(6.4).timeout            # primero saluda de cuerpo entero y después la cámara se acerca
		if OS.get_environment("ELIGE") != "":
			p.elegir("mirada", int(OS.get_environment("ELIGE")))
			await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("PANTALLA"))
		p.queue_free()
		get_tree().quit()
		return
	super()


func _propias() -> void:
	await _ojos()


func _pantalla(tonos: Array) -> Control:
	var capa := CanvasLayer.new()
	add_child(capa)
	var p := Personalizar.new()
	p.abrir(capa, raza, "macho", {"ojos": 0, "boca": 0, "tonos": tonos})
	await _espera(0.3)
	return p


## Qué ojos se le ven con cierta malla (0 de cerca, 1 a media distancia, 2 de lejos).
func _que_ojos(v: Vivo, nivel: int) -> Array:
	var out := []
	v._poner_nivel(nivel)
	for i in 3:
		for k: String in v._mallas[i]:
			if k.begins_with("ojos_") and (v._mallas[i][k] as MeshInstance3D).visible:
				out.append(k)
	return out


## Los seis ojos para elegir (herramientas/ojos_al_juego.py): cada uno con su malla, y la pantalla de personalizar. Parte con Globo, los de botón grandes.
func _ojos() -> void:
	print("los ojos:")
	var hay: Array = Vivo.tonos(raza).get("mirada", [])
	_ok(hay.map(func(o: Dictionary) -> String: return o["n"]) == ["Globo", "Cachorro", "Luna", "Eclipse", "Brillo de sol", "Botón clásico"], "hay seis para elegir y siempre en el mismo orden: el servidor guarda el número")
	var donde := Node3D.new()
	add_child(donde)
	var bien := true
	var cierran := true
	for k in hay.size():
		var uno := Node3D.new()
		donde.add_child(uno)
		uno.position = Vector3(3.0 * k, 0, -8)
		var v: Vivo = Vivo.de(Razas.cargar_modelos_equipo(raza, uno, {}, null, "macho", {"ojos": 0, "boca": 0, "tonos": [0, 0, 0, 0, 0, 0, 0, 0, k]}))
		await _espera(0.1)
		v.process_mode = Node.PROCESS_MODE_DISABLED
		for nivel in 3:
			bien = bien and _que_ojos(v, nivel) == [hay[k]["v"][0]]
		if hay[k].has("cierra"):                           # lo animado es para los Globo: el párpado de cada uno gira lo suyo
			var i: int = v._h["ParpadoD"]
			v._esq.set_bone_pose_rotation(i, Quaternion(v._v(v._d["ojos"]["D"]["lado"]), 1.0))
			v._acomodar_ojo("D")
			cierran = cierran and absf(v._esq.get_bone_pose_rotation(i).get_angle() - float(hay[k]["cierra"])) < 0.002
	_ok(bien, "cada uno muestra su par y ninguno más, de cerca y de lejos")
	_ok(cierran, "el párpado gira lo que pide cada ojo")
	donde.queue_free()
	var p := await _pantalla([0, 0, 0, 0, 0, 0, 0, 0, 0])
	_ok(p._botones.size() == 2 and p._grilla.get_child_count() == 6 and _que_ojos(p.vivo, 0) == ["ojos_siempre"], "al personalizarlo hay dos pestañas, modelo y color, y parte con los Globo")
	p.elegir("mirada", 2)
	_ok(p.tonos[8] == 2 and _que_ojos(p.vivo, 0) == ["ojos_luna"] and p._cual.text == "Luna", "al tocar uno se los cambia al momento")
	p._el_de_siempre()
	_ok(p.tonos == [0, 0, 0, 0, 0, 0, 0, 0, 0] and _que_ojos(p.vivo, 0) == ["ojos_siempre"], "«El de siempre» le devuelve los suyos")
	p.elegir("mirada", 4)
	var salio := []
	p.listo.connect(func(t: Array) -> void: salio.append(t))
	p._terminar()
	_ok(salio == [[0, 0, 0, 0, 0, 0, 0, 0, 4]] and Razas.tonos_de(salio[0]) == salio[0], "«Listo» entrega lo elegido, con los números que guarda el servidor")
	await _espera(0.5)
