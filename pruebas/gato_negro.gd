extends "res://pruebas/maine_coon.gd"
## El gato negro con esqueleto, el asesino: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada una de sus quince habilidades (CUALES="doble_punalada,..." para unas pocas).
## CLASE=monje lo pone de Monje, con su ropa, sus puños y las habilidades de esa clase; así corren todas estas mismas pruebas.

const RecetasNegro := preload("res://juego3d/habilidades/recetas_negro.gd")
const RecetasMonje := preload("res://juego3d/habilidades/recetas_negro_monje.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _init() -> void:
	raza = "gato_gato_negro"
	se_llama = "Gato negro"
	porte_ = 1.0
	clase_ = OS.get_environment("CLASE")
	habs = RecetasMonje.HABILIDADES if clase_ == "monje" else RecetasNegro.HABILIDADES
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Moneda", "Malabar", "Se_estira"]
	if clase_ == "monje":
		emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Taichi", "Practica", "Se_estira"]


func _ready() -> void:
	if OS.get_environment("PANTALLA") != "":                # PANTALLA=/carpeta: la pantalla de personalizar, una foto por pestaña (con --resolution 1920x1080)
		Vivo.hembras = true
		var capa_ := CanvasLayer.new()
		add_child(capa_)
		var p := Personalizar.new()
		p.abrir(capa_, raza, sexo, {"ojos": 0, "boca": 0, "tonos": [0, 0, 0, 0, 0, 0, 0, 0, 0]})
		await _espera(1.0)
		var va := 0
		for q: Array in p._p.duplicate():
			p._elegir_pestana(va, false)
			if OS.get_environment("CUALES") != "siempre":
				p.elegir(q[0], mini(va + 1, (p._hay[q[0]] as Array).size() - 1))
			await _espera(2.0)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [OS.get_environment("PANTALLA"), sexo, va], 0.92)
			va += 1
		get_tree().quit()
		return
	await super()
	if OS.get_environment("DISPAROS") != "":                # correrla con --fixed-fps 60, para que los segundos sean los del juego
		await _disparos(OS.get_environment("DISPAROS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("DISPAROS") != "" or super()


## Lo que solo hace él: borrarse, aparecer detrás del otro y guardar las dagas.
func _propias() -> void:
	print("lo suyo:")
	if clase_ == "monje":
		await _del_monje()
		return
	await _quieto(1.0)
	_lanzar("invisible")
	await _espera(1.0)
	var v: Vivo = actor.vivo
	_ok(actor.invisible and actor.modelo.visible and v._velo == 1.0 and v._mats[0].shader == Vivo._sh_velo, "invisible: queda el borde y los ojos")
	lanza.mejoras.erase("invisible")                       # el juego cuenta los segundos con el reloj de verdad, y esta prueba corre más rápido
	lanza._ponerse_invisible(false)
	await _espera(0.6)
	_ok(not actor.invisible and v._velo == 0.0 and v._mats[0].shader != Vivo._sh_velo, "y vuelve entero")
	var r := Remoto.new()
	arena.add_child(r)
	var dato := {"id": "z", "nombre": "Sombra", "raza": raza, "sexo": sexo, "bando": bando, "nivel": 12, "x": 1.5, "y": 0.0, "z": 0.0, "a": 0.0, "vida": 100, "vm": 100, "eq": ropa("E"), "g": 0, "iv": true}
	r.iniciar(dato, bando, control)
	r.actualizar(dato)
	await _espera(0.8)
	_ok(r.vivo._velo == 1.0 and r._modelo.visible, "a un compañero invisible también se le ven el borde y los ojos")
	r._enemigo = true
	r.actualizar(dato.merged({"iv": false}, true))
	r.actualizar(dato)
	_ok(not r._modelo.visible, "a uno del otro bando no se lo ve")
	r.queue_free()
	for h in ["paso_sombrio", "emboscada"]:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		muneco.global_position = Vector3(0, 0, 4.0)
		await _quieto(1.0)
		_lanzar(h)
		await _espera(0.4)
		_ok(actor.global_position.z > 4.5 and actor.frente_modelo().z < -0.9, "%s: queda detrás del otro y mirándolo (z %.2f)" % [h, actor.global_position.z])
		await _espera(1.2)
	muneco.global_position = Vector3(0, 0, 1.6)
	actor.colocar(Vector3.ZERO)
	await _espera(0.2)
	for l in ["D", "I"]:
		var d: float = actor.vivo.filo(l).distance_to(actor.vivo.lugar("Mano" + l).origin)
		_ok(d > 0.25 and d < 0.8, "la punta de la daga %s está a %.2f de la mano" % [l, d])


## El Monje: lleva lo suyo y nada del Asesino, la patada llega volando, el paso del viento avanza lo que dice y cada golpe entra cuando se ve.
func _del_monje() -> void:
	var v: Vivo = actor.vivo
	var puestas: Array = v._mallas[0].keys()
	_ok(puestas.has("arma_monje") and puestas.has("con_casco_monje") and not puestas.has("arma") and not puestas.has("con_casco"), "lleva la ropa del monje y nada del asesino")
	_ok(v._efectos != null and String(v._efectos.name).begins_with("efectos_monje") and v._raiz.find_children("efectos_*", "MeshInstance3D", true, false).size() == 1, "sus piezas sueltas son las suyas (%s)" % v._efectos.name)
	_ok(v.punta_arma().distance_to(v.palma(v._mano)) < 0.01, "lo que sale del arma sale de su mano")
	for c in ["Risa", "Orgullo", "Ataque1", "Correr"]:
		_ok(str(v._info[c]["anim"]).begins_with(c + "_m"), "%s la hace a su manera (%s)" % [c, v._info[c]["anim"]])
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
		muneco.global_position = Vector3(0, 0, 3.2 if h in ["paso_sombrio", "emboscada"] else 1.5)
		await _quieto(1.2)
		var momentos := [0.13, 0.24, 0.33, 0.45, 0.62, 0.95]
		match h:
			"ataque":
				momentos = [0.12, 0.17, 0.30, 0.50, 0.56]
				actor.golpes = 2
			"danza_de_cuchillas", "mil_sombras", "bomba_de_humo", "invisible", "dagas_envenenadas":
				momentos = [0.27, 0.45, 0.85, 1.50, 2.20, 3.30]
			"torbellino", "remolino", "tornado", "meditacion", "mil_palmas", "puno_del_dragon", "toque_vital", "cien_golpes", "explosion_de_chi":
				momentos = [0.27, 0.45, 0.70, 0.95, 1.25, 1.60]
			"cascabel_trampa":
				momentos = [0.27, 0.45, 1.00, 1.36, 1.50, 1.70]
				muneco.global_position = Vector3(0, 0, 5.5)
				for i in 2:
					otros[i].global_position.z = 7.0
		if h == "ataque":
			actor.vivo._golpes_vistos = 2
			actor.atacar()
		else:
			_lanzar(h)
		if h == "invisible":
			lanza.mejoras["invisible"]["hasta"] += 600.0         # se cuenta con el reloj de verdad, y sacar fotos es lento
		var t := 0.0
		for i in momentos.size():
			while t < float(momentos[i]) - 0.001:
				await get_tree().process_frame
				t += get_process_delta_time()
				if h == "cascabel_trampa" and t > 1.25 and muneco.global_position.z > 4.0:
					muneco.global_position = Vector3(0, 0, 2.0)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [carpeta, h, i], 0.92)
		if h == "invisible":
			lanza.mejoras.erase("invisible")
			lanza._ponerse_invisible(false)
		for i in 2:
			otros[i].global_position = Vector3(-1.7 + 3.4 * i, 0, 2.4)
		await _espera(9.0 if h in ["mil_sombras", "dagas_envenenadas"] else 3.0)
		print("fotos de ", h)
