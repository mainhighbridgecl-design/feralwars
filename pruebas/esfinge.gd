extends "res://pruebas/maine_coon.gd"
## El Esfinge, el mago: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## Ella está en pruebas/esfinge_hembra.tscn. Lo que dibuja cada hechizo está en juego3d/habilidades/recetas_esfinge.gd.
## Fotos de los hechizos: MAGIA=/carpeta HECHIZOS="bola_de_fuego,meteoro=0.4+1.6+2.3" CAMARA=giro:altura:distancia (los segundos van desde que empieza a cargar; sin ellos, ocho repartidos).
## CORRE=1 los lanza corriendo; CALIDAD=0..3.

const Hechizos := preload("res://juego3d/habilidades/recetas_esfinge.gd")
const MUNECO := preload("res://juego3d/combate/muneco3d.tscn")


func _init() -> void:
	raza = "gato_esfinge"
	amigo_ = "gato_siames"
	se_llama = "Esfinge"
	porte_ = 1.05                                          # 2 bloques con las orejas: menos que el Maine Coon
	marco_ = [Vector2i(904, 1532), 2.35, Vector3(-0.08, 0.98, 0.0), 0.0]
	habs = ["bola_de_fuego", "muro_de_llamas", "dardo_de_fuego", "columna_de_fuego", "meteoro", "lanza_de_hielo", "nova_helada", "fragmentos_de_hielo", "prision_de_hielo", "ventisca",
			"chispa", "teletransporte", "descarga", "campo_estatico", "tormenta_electrica"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Estudia", "Chispita", "Se_estira"]


func _automatico() -> bool:
	return super() or OS.get_environment("MAGIA") != ""


func _ready() -> void:
	await super()
	if OS.get_environment("MAGIA") != "":
		await _magia(OS.get_environment("MAGIA"))
		get_tree().quit()


func _mecanica(h: String) -> Dictionary:
	return actor.progreso.habilidad("esfinge__" + h)["mecanica"]


## Lo lanza como en el juego: si se carga, primero la carga entera. `corta`: a los cuántos segundos de carga se arrepiente.
func _conjura(h: String, punto: Vector3, quien: Node3D = actor, corta := -1.0) -> Dictionary:
	var id := "esfinge__" + h
	var mec := _mecanica(h)
	var s := float(mec.get("casteo", 0.0))
	if s > 0.0:
		var ef: Array = lanza.mostrar_carga(quien, id, mec, s, "")
		if corta >= 0.0:
			await _espera(corta)
			lanza.quitar_carga(quien, ef)
			return {}
		await _espera(s)
		lanza.quitar_carga(quien, ef, false)
	var d := punto - quien.global_position
	return lanza.ejecutar(quien, id, mec, false, Vector3(d.x, 0, d.z).normalized(), punto)


## Los que reciben: uno al frente y dos más cerca de ese.
func _blancos(donde: Array) -> Array:
	var l := []
	for p: Vector3 in donde:
		var m = MUNECO.instantiate()
		m.mundo = arena
		arena.add_child(m)
		m.colocar(Vector2i(0, 1))
		m.global_position = p
		l.append(m)
	return l


func _magias() -> int:
	return get_tree().current_scene.find_children("*", "Node3D", true, false).filter(func(n: Node) -> bool: return n is Hechizos.Magia and not n.is_queued_for_deletion()).size()


func _magia(carpeta: String) -> void:
	muneco.queue_free()
	letrero.visible = false
	RenderingServer.render_loop_enabled = false            # dibuja solo las fotos
	var cual := OS.get_environment("HECHIZOS")
	var lista: Array = habs if cual == "" else Array(cual.split(","))
	var de: Array = Array((OS.get_environment("CAMARA") if OS.get_environment("CAMARA") != "" else "40:16:7.5").split(":")).map(func(x: String) -> float: return float(x))
	if OS.get_environment("CALIDAD") != "":
		actor.poner_calidad_visual(int(OS.get_environment("CALIDAD")))
	for q: String in lista:
		var h := q.get_slice("=", 0)
		var mec := _mecanica(h) if h != "tiro" else {}
		var lejos := 2.0 if h in ["nova_helada", "fragmentos_de_hielo", "tormenta_electrica"] else (3.0 if h == "lanza_de_hielo" else 5.0)
		actor.colocar(Vector3.ZERO)
		actor._angulo = 0.0
		actor.modelo.rotation.y = 0.0
		actor.entrada = Vector2(0, 1) if OS.get_environment("CORRE") != "" else Vector2.ZERO
		var b := _blancos([Vector3(0, 0, lejos), Vector3(-1.4, 0, lejos + 0.8), Vector3(1.5, 0, lejos + 0.5)] if h != "teletransporte" else [])
		_mirar(Vector3(0, 0.9, lejos * 0.5), deg_to_rad(de[0]), deg_to_rad(de[1]), de[2])
		await _espera(0.6)
		var s := float(mec.get("casteo", 0.0))
		var dura: float = Hechizos.SALE[h][1] - Hechizos.SALE[h][0] if h != "tiro" else 0.8
		var cuando: Array = []
		if q.contains("="):
			cuando = Array(q.get_slice("=", 1).split("+")).map(func(x: String) -> float: return float(x))
		else:
			for i in 8:
				cuando.append((s + 0.2 + dura) * (i + 0.6) / 8.6)
		if h == "tiro":
			actor.atacar()
		else:
			_conjura(h, Vector3(0, 0, lejos))
		var t := 0.0
		var i := 0
		while i < cuando.size():
			await ultimo.listo
			t += get_process_delta_time()
			if t >= cuando[i]:
				RenderingServer.force_draw(false)
				get_viewport().get_texture().get_image().save_jpg("%s/%s_%02d.jpg" % [carpeta, h, i], 0.92)
				i += 1
		await _espera(maxf(0.0, s + 0.4 + dura - t) + 0.3)
		for m in b:
			m.queue_free()


# ------------------------------------------------------------------ comprobación

func _propias() -> void:
	print("cargar un hechizo:")
	var v: Vivo = actor.vivo
	var p := actor.global_position + Vector3(0, 0, 5.0)
	for h in habs:
		var s := float(_mecanica(h).get("casteo", 0.0))
		if s <= 0.0:
			continue
		await _quieto(1.0)
		_conjura(h, p)
		await _espera(s * 0.5)
		var antes := v._clip
		var t := v._t
		await _espera(s * 0.5 + 0.02)
		var en: float = v._t
		await _espera(0.19 if h != "muro_de_llamas" else 0.0)      # el muro sale sin esperar
		var sale: float = float(v._sale.get(antes, 0.0)) - (0.2 if h == "muro_de_llamas" else 0.0)
		_ok(antes == v._habilidades[h] and v._clip == antes and absf(v._t - sale) < 0.06 and _magias() >= 1, "%-20s carga %.1f s (a la mitad va en %.2f, al lanzar en %.2f) y sale en %.2f de %.2f" % [h, s, t, en, v._t, sale])
		await _espera(1.4)
	await _quieto(1.0)
	_conjura("meteoro", p, actor, 0.8)
	await _espera(1.0)
	_ok(v._cargando == "" and _magias() == 0 and v._que < v.GOLPE, "si lo corta, no queda nada (%s)" % v._clip)
	await _espera(9.0)
	_ok(_magias() == 0, "y ningún hechizo deja nada dando vueltas")
	print("cuánto cuesta dibujar cada uno (microsegundos por cuadro, mallas distintas, piezas):")
	for h in habs:
		await _quieto(0.3)
		var de: Array = Hechizos.SALE[h]
		var peor := [0.0, 0, 0]
		_conjura(h, p)
		await _espera(float(_mecanica(h).get("casteo", 0.0)) + 0.25, func(_t: float) -> void: pass)
		for i in 12:
			await _espera((de[1] - de[0]) / 14.0)
			for m in get_tree().current_scene.find_children("*", "Node3D", true, false):
				if m is Hechizos.Magia:
					var t0 := Time.get_ticks_usec()
					for k in 10:
						m._process(0.0)
					var mide := (Time.get_ticks_usec() - t0) / 10.0
					if mide > peor[0]:
						var piezas := 0
						for l in m._este.values():
							piezas += l.size()
						peor = [mide, m._este.values().filter(func(l: Array) -> bool: return not l.is_empty()).size(), piezas]
		print("  %-20s %5.0f  %2d  %3d" % [h, peor[0], peor[1], peor[2]])
	await _espera(6.0)
	print("el tiro del bastón:")
	await _quieto(0.5)
	muneco.global_position = actor.global_position + Vector3(0, 0, 5.0)
	for e in ["fuego", "agua", "electrico"]:
		while actor._enfriamiento > 0.0:
			await get_tree().process_frame
		var llego := [-1.0]
		var va := AtaqueBasico.disparar(self, "gato_esfinge", "epico", actor.global_position + Vector3(0, 1, 0.45), muneco.global_position + Vector3(0, 0.9, 0), func() -> void: llego[0] = v._reloj, e, actor)
		var t0: float = v._reloj
		await _espera(va + 0.1)
		_ok(llego[0] > 0.0 and absf(llego[0] - t0 - va) < 0.04, "%s: llega a los %.2f s" % [e, llego[0] - t0])
	await _espera(1.0)
	_ok(_magias() == 0, "y se borra solo")
