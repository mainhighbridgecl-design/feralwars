extends "res://pruebas/maine_coon.gd"
## El Mau egipcio con esqueleto, el arquero: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada una de sus quince habilidades (CUALES="tiro_rapido,..." para unas pocas).

const RecetasMau := preload("res://juego3d/habilidades/recetas_mau.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _init() -> void:
	raza = "gato_mau_egipcio"
	se_llama = "Mau egipcio"
	porte_ = 1.0
	habs = RecetasMau.HABILIDADES
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Afina", "Pluma", "Se_estira"]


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


func _disparos(carpeta: String) -> void:
	letrero.visible = false
	control.visible = false
	var cuales: Array = Array(OS.get_environment("CUALES").split(",", false)) if OS.get_environment("CUALES") != "" else ["ataque", "dorado", "tensa"] + habs
	var otros := []
	for x in [-1.7, 1.7]:
		var m: Node3D = load("res://juego3d/combate/muneco3d.tscn").instantiate()
		m.mundo = arena
		arena.add_child(m)
		m.colocar(Vector2i(0, 5))
		m.global_position = Vector3(x, 0, 5.4)
		otros.append(m)
	muneco.global_position = Vector3(0, 0, 5.0)
	_mirar(Vector3(0, 1.0, 2.4), deg_to_rad(60), deg_to_rad(18), 8.2)
	await _espera(0.5)
	for h: String in cuales:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		await _quieto(1.2)
		var momentos := [0.13, 0.27, 0.40, 0.55, 0.85, 1.40]
		match h:
			"ataque", "dorado":
				momentos = [0.15, 0.33, 0.45, 0.60]
				if h == "dorado":
					actor.vivo.set_meta(RecetasMau.DORADAS, RecetasMau._ahora() + 60.0)
				actor.atacar()
			"tensa":
				momentos = [0.3, 0.9, 1.6, 2.2]
				lanza._empezar_tension(0, "mau_egipcio__disparo_cargado", actor.progreso.habilidad("mau_egipcio__disparo_cargado"), actor.progreso.habilidad("mau_egipcio__disparo_cargado")["mecanica"])
			"lluvia_de_flechas", "enjambre_de_escarabajos", "halcon_companero":
				momentos = [0.27, 0.45, 0.85, 1.6, 2.6, 4.9]
			"flecha_de_enredadera", "tormenta_de_flechas", "ojo_del_halcon", "flecha_de_savia":
				momentos = [0.27, 0.45, 0.65, 0.95, 1.5, 2.3]
		if not h in ["ataque", "dorado", "tensa"]:
			_lanzar(h)
		if h == "trampa_de_espinas":
			momentos = [0.27, 0.60, 1.20, 1.60, 2.60, 4.60]
		var t := 0.0
		for i in momentos.size():
			while t < float(momentos[i]) - 0.001:
				await get_tree().process_frame
				t += get_process_delta_time()
				if h == "trampa_de_espinas" and t > 1.25 and muneco.global_position.z > 4.0:
					muneco.global_position = Vector3(0, 0, 2.0)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [carpeta, h, i], 0.92)
		if h == "tensa" and not lanza._tensando.is_empty():
			lanza.soltar_slot(0)
		actor.vivo.set_meta(RecetasMau.DORADAS, 0.0)
		muneco.global_position = Vector3(0, 0, 5.0)
		await _espera(4.0)
		print("fotos de ", h)
