extends "res://pruebas/maine_coon.gd"
## El Mastín tibetano: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Acá se prende solo; en el juego lo prende sacarlo de Vivo.apagadas (juego3d/jugador/personaje_vivo.gd).


func _init() -> void:
	raza = "perro_mastin_tibetano"
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Mastín tibetano"
	marco_ = [Vector2i(1272, 1532), 2.62, Vector3(0.13, 1.10, 0.0), -0.12]      # más ancho, por la puerta
	habs = ["golpe_de_escudo", "provocar", "empujon", "coraza_de_montana", "bastion", "mazazo", "temblor", "golpe_sismico", "terremoto", "avalancha",
			"pelaje_de_nieve", "aullido_helado", "bola_de_nieve", "alud", "guardian_del_himalaya"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Hueso", "Mirilla", "Se_estira"]


const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _ready() -> void:
	if OS.get_environment("PANTALLA") != "":                # PANTALLA=/foto.png [OJOS=2] [ELIGE=3]: la pantalla de personalizar con él, a 1920x1080 (ELIGE: después toca ese)
		Vivo.apagadas = []
		var p := await _pantalla([0, 0, 0, int(OS.get_environment("OJOS")), 0, 0, 0, 0])
		await get_tree().create_timer(6.4).timeout            # primero saluda de cuerpo entero y después la cámara se acerca
		if OS.get_environment("ELIGE") != "":
			p.elegir("ojo", int(OS.get_environment("ELIGE")))
			await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("PANTALLA"))
		p.queue_free()
		get_tree().quit()
		return
	super()


func _propias() -> void:
	await _nieve()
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
			if k.begins_with("var_ojos") and (v._mallas[i][k] as MeshInstance3D).visible:
				out.append(k)
	return out


## Los cinco ojos de botón: cada uno con su malla, y los párpados y el brillo a su medida.
func _ojos() -> void:
	print("los ojos de botón:")
	var hay: Array = Vivo.tonos(raza).get("ojo", [])
	_ok(hay.map(func(o: Dictionary) -> String: return o["n"]) == ["Grande", "Botón clásico", "Chiquito", "Ovalado", "Brillo de sol"], "hay cinco para elegir y siempre en el mismo orden: el servidor guarda el número")
	var donde := Node3D.new()
	add_child(donde)
	var bien := true
	var cierran := true
	for k in 5:
		var uno := Node3D.new()
		donde.add_child(uno)
		uno.position = Vector3(3.0 * k, 0, -8)
		var v: Vivo = Vivo.de(Razas.cargar_modelos_equipo(raza, uno, {}, null, "macho", {"ojos": 0, "boca": 0, "tonos": [0, 0, 0, k, 0, 0, 0, 0]}))
		await _espera(0.1)
		v.process_mode = Node.PROCESS_MODE_DISABLED
		bien = bien and _que_ojos(v, 0) == ["var_ojos_%d" % k] and _que_ojos(v, 1) == ["var_ojos_%d" % k] and _que_ojos(v, 2) == []
		var e: Dictionary = v._d["ojos"]["D"]
		var i: int = v._h["ParpadoD"]
		var cenio := Quaternion(v._v(e["n"]), 0.3)
		v._esq.set_bone_pose_rotation(i, cenio * Quaternion(v._v(e["lado"]), 1.0))
		v._acortar("ParpadoD", v._v(e["lado"]), float(v._ojo["p"]))
		cierran = cierran and v._esq.get_bone_pose_rotation(i).angle_to(cenio * Quaternion(v._v(e["lado"]), float(hay[k]["p"]))) < 0.002
	_ok(bien, "cada uno muestra su par y ninguno más; de lejos van dibujados")
	_ok(cierran, "el párpado baja lo que mide cada ojo, sin tocar el ceño")
	donde.queue_free()
	var p := await _pantalla([0, 0, 0, 0, 0, 0, 0, 0])
	_ok(p._botones.size() == 1 and p._grilla.get_child_count() == 5 and _que_ojos(p.vivo, 0) == ["var_ojos_0"], "al personalizarlo hay una pestaña con los cinco, y parte con los grandes")
	p.elegir("ojo", 2)
	_ok(p.tonos[3] == 2 and _que_ojos(p.vivo, 0) == ["var_ojos_2"] and p._cual.text == "Chiquito", "al tocar uno se los cambia al momento")
	p._al_azar()
	_ok(p.tonos[3] != 2 and _que_ojos(p.vivo, 0) == ["var_ojos_%d" % p.tonos[3]], "«Al azar» le pone otros")
	p._el_de_siempre()
	_ok(p.tonos == [0, 0, 0, 0, 0, 0, 0, 0] and _que_ojos(p.vivo, 0) == ["var_ojos_0"], "«El de siempre» le devuelve los suyos")
	p.elegir("ojo", 4)
	var salio := []
	p.listo.connect(func(t: Array) -> void: salio.append(t))
	p._terminar()
	_ok(salio == [[0, 0, 0, 4, 0, 0, 0, 0]] and Razas.tonos_de(salio[0]) == salio[0], "«Listo» entrega lo elegido, con los números que guarda el servidor")
	await _espera(0.5)


## La nieve es su escudo: sin burbuja, y se le va cayendo a medida que se gasta.
func _nieve() -> void:
	print("la nieve es su escudo:")
	var v: Vivo = actor.vivo
	await _quieto(1.0)
	_lanzar("pelaje_de_nieve")
	await _espera(1.3)
	var es := Estados.si_hay(actor)
	var lleno: float = v._nevado
	_ok(es != null and es.escudo_queda() > 0.99 and not is_instance_valid(es._escudo_nodo) and lleno > 0.95, "le nieva encima (%.2f) y no lleva burbuja" % lleno)
	es.absorber(es.escudo_resto * 0.5)
	await _espera(0.7)
	_ok(v._nevado < lleno - 0.15 and v._nevado > 0.3, "un golpe le bota un poco (%.2f)" % v._nevado)
	es.absorber(es.escudo_resto + 5.0)
	await _espera(1.3)
	_ok(v._nevado == 0.0 and es.escudo_queda() == 0.0, "cuando se gasta, se le cae toda (%.2f)" % v._nevado)
	await _espera(4.0)
