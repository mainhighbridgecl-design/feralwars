extends "res://pruebas/maine_coon.gd"
## El Bobtail japonés con esqueleto, el samurái: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Además, DISPAROS=/carpeta saca una hilera de fotos de cada una de sus quince habilidades (CUALES="kiai,..." para unas pocas).

const RecetasBobtail := preload("res://juego3d/habilidades/recetas_bobtail.gd")
const Samurai := preload("res://juego3d/habilidades/samurai.gd")
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _init() -> void:
	raza = "gato_gato_rubio"
	se_llama = "Bobtail"
	porte_ = 1.0
	habs = RecetasBobtail.HABILIDADES
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Moneda", "Pule", "Petalo"]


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


## Lo que solo hace él: la katana en la mano, los efectos suyos y no los de otro samurái, el aro de la guardia, el cuarto golpe y el paso fugaz.
func _propias() -> void:
	print("lo suyo:")
	await _quieto(1.0)
	var v: Vivo = actor.vivo
	var d: float = v.punta_arma().distance_to(v.lugar("ManoI").origin)
	_ok(d > 0.6 and d < 1.6, "la punta de la katana está a %.2f de la mano" % d)
	_ok(Recetas.con_esqueleto("gato_rubio__kiai", actor) and not Recetas.RecetasBobtail.tiene("gato_rubio__kiai", muneco), "sus efectos son solo suyos")
	_lanzar("guardia_de_acero")
	await _espera(0.4)
	var aros := get_tree().get_nodes_in_group("guardia_bobtail")
	_ok(aros.size() == 1, "levanta el aro de la guardia")
	lanza.samurai["guardia_usada"] = false
	_ok(RecetasBobtail.toca(actor) and (aros[0].get_meta("toques") as Array).size() == 1, "un golpe en el aro lo hace saltar")
	await _espera(3.0)
	_ok(get_tree().get_nodes_in_group("guardia_bobtail").is_empty(), "y el aro se va solo")
	var antes := arena.get_child_count()
	Samurai.corte_limpio(arena, actor, muneco)
	_ok(arena.get_child_count() > antes, "el cuarto golpe dibuja su corte limpio")
	await _espera(2.0)
	actor.colocar(Vector3.ZERO)
	actor.modelo.rotation.y = 0.0
	actor._angulo = 0.0
	muneco.global_position = Vector3(6, 0, -6)
	await _quieto(1.0)
	_lanzar("paso_fugaz")
	await _espera(0.9)
	var lejos := Vector2(actor.global_position.x, actor.global_position.z).length()
	_ok(absf(lejos - 4.0) < 0.5, "paso fugaz: avanza %.2f bloques" % lejos)
	lanza.mejoras.clear()                                  # se cuentan con el reloj de verdad, y esta prueba corre más rápido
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
				momentos = [0.12, 0.17, 0.30, 0.35, 0.42, 0.56]
				actor.golpes = 2
			"corte_en_cruz", "onda_de_filo", "mil_filos", "hoja_de_luna":
				momentos = [0.24, 0.35, 0.50, 0.70, 0.95, 1.25]
			"tormenta_de_cerezos":
				momentos = [0.30, 0.90, 1.80, 3.15, 3.38, 3.70]
			"guardia_de_acero", "postura_de_la_grulla", "voluntad_inquebrantable", "duelo_de_honor", "kiai":
				momentos = [0.25, 0.45, 0.75, 1.10, 1.60, 2.20]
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
		await _espera(7.0 if h in ["postura_de_la_grulla", "voluntad_inquebrantable", "duelo_de_honor"] else 3.0)
		print("fotos de ", h)
