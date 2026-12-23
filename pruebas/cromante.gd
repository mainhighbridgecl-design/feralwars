extends "res://pruebas/bastionte.gd"
## Cromante, el camaleón mago, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/cromante.tscn y darle F6.
##   1 lengüetazo · 2 brasa · 3 copo · 4 centella · 5 prisma (con las tres gemas) · 6 camuflaje · 7 reaparecer · 8 golpe · 9 desmayo (otra vez: se levanta)
##   X siguiente animación · G prende las tres gemas · B con o sin Chispa · V cámara del jugador · C calidad · WASD mueve al gato: Cromante lo sigue
##
## Sin mirar: graba_godot.py corre pruebas/cromante.tscn PRUEBA=1
## Láminas: graba_godot.py fotos pruebas/cromante.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta PARTE=diseno (o habilidades)   (las junta herramientas/cromante_lamina.py)
## Video: graba_godot.py video pruebas/cromante.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1

const Cromante := preload("res://juego3d/mascotas/cromante/cromante.gd")
const CONJUROS: Array[StringName] = [&"lenguetazo", &"brasa", &"copo", &"centella", &"prisma", &"camuflaje", &"reaparecer", &"recibir_golpe", &"ko"]
const TALLA := 0.82

var cromo: Node3D = null                                    # el mismo que mascota, con su nombre


func _id() -> String:
	return "cromante"


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Cromante.new()
	m.calidad = calidad
	arena.add_child(m)
	m.scale = Vector3.ONE * TALLA
	m.global_position = _piso(donde)
	if OS.get_environment("MUNDO") != "":
		m.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	cromo = m
	return m


func _paso(_clip_: StringName, _que: StringName) -> void:
	pass


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if mascota == null:
		return
	if OS.get_environment("FOTOS") == "":
		_llevar(delta)
	for a in aliados:
		a.avanza(delta, _piso)
	for r in rivales:
		r.avanza(delta)
	if _automatico():
		return
	if not del_jugador:
		_mirar(mascota.global_position + Vector3(0, 0.6, 0), ang, alt, dist)
	letrero.text = "Cromante · %s · %s · calidad %d\n1 lengua  2 brasa  3 copo  4 centella  5 prisma%s  6 camuflaje  7 reaparecer  8 golpe  9 desmayo\nX animación   G gemas   B Chispa   V cámara del jugador   C calidad   WASD mueve al gato" % [
			cromo.clip(), cromo.color(), calidad, "" if cromo.gemas_listas() else " (faltan gemas)"]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.keycode - KEY_1
		if k >= 0 and k < CONJUROS.size():
			if CONJUROS[k] == &"prisma" and not cromo.gemas_listas():
				return
			sigue = false
			cromo.anim.speed_scale = 1.0
			var cerca := rivales.filter(func(r: Rival) -> bool: return r.n.visible)
			cromo.enemigo = cerca[0].n if not cerca.is_empty() else null
			cromo.encadena = cerca.slice(1).map(func(r: Rival) -> Node3D: return r.n)
			cromo.anima(&"levantarse" if CONJUROS[k] == &"ko" and cromo.clip() == &"ko" else CONJUROS[k])
			return
		match ev.keycode:
			KEY_X:
				var l: Array = Cromante.Eventos.CLIPS.keys()
				_clip = (_clip + 1) % l.size()
				sigue = false
				cromo.anim.speed_scale = 1.0
				cromo.anima(l[_clip])
				return
			KEY_G:
				for q in [&"fuego", &"hielo", &"rayo"]: cromo.prende(q)
				return
			KEY_B:
				cromo.con_chispa = not cromo.con_chispa
				return
	super(ev)


# ------------------------------------------------------------------ lugares

func _poner(l: Array, d: Array, r: Array, seguir := false) -> void:
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	cromo.fx.limpia()
	cromo.enemigo = null
	cromo.encadena = []
	cromo.anim.speed_scale = 1.0
	cromo.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	cromo.rotation.y = mira
	cromo._mirada = Vector2.ZERO
	cromo._oculto = false
	cromo._v.camufla = 0.0
	cromo._v.brasa = 0.0
	cromo.apaga_gemas()
	cromo.tinie(&"perla", 0.02)
	cromo.anima(&"idle", 0.0)
	cromo.anim.seek(randf() * 0.6, true)
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(d[0], 0, d[1])))
	actor._angulo = deg_to_rad(d[2])
	actor.modelo.rotation.y = actor._angulo
	for k in rivales.size():
		rivales[k].guarda(k >= r.size())
		if k < r.size():
			rivales[k].pon(centro + Vector3(r[k][0], 0, r[k][1]), deg_to_rad(r[k][2]))


func _h(n: String, mas := Vector3.ZERO) -> Vector3:
	return cromo.hueso(n, mas)


# ------------------------------------------------------------------ láminas

func _lamina(d: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	cromo.se_entretiene = false
	cromo.vuelve = false
	cromo.mira_a = null
	await call("_lamina_" + (OS.get_environment("PARTE") if OS.get_environment("PARTE") != "" else "diseno"), d)


func _lamina_diseno(d: String) -> void:
	var f := centro + Vector3(-0.02, 0, 0)
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _foto(d + "/ahora", f + Vector3(-0.02, 0, 0), 132, 7, 2.95, 0.62, 40, 1.15)
	await _foto(d + "/cara", f + Vector3(0.35, 0, 0), 86, 5, 2.2, 0.66, 40, 0.2)
	await _foto(d + "/lado", f, 178, 6, 3.0, 0.56, 40, 0.2)
	await _foto(d + "/atras", f + Vector3(-0.15, 0, 0), -38, 20, 3.1, 0.56, 40, 0.2)
	_poner([0.30, 1.25, 80], [0, 0, 84], [])
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.55), 78, 8, 4.7, 0.84, 40, 1.15)
	# los colores que le prestan
	for q in [&"fuego", &"hielo", &"rayo", &"prisma"]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		cromo.tinie(q, 0.02)
		cromo.dura_color = 60.0
		for g in ([&"fuego", &"hielo", &"rayo"] if q == &"prisma" else [q]):
			cromo.prende(g)
		await _foto("%s/color_%s" % [d, q], f + Vector3(0.04, 0, 0), 48, 8, 3.0, 0.60, 40, 1.15)
	# cambiando de color, a mitad de camino
	_poner([0, 0, 90], [-30, 0, 90], [])
	cromo.tinie(&"hielo", 0.02)
	await _pasa(1.0)
	cromo.tinie(&"fuego", 1.6, 1.0)
	await _foto(d + "/cambiando", f + Vector3(-0.08, 0, 0), 132, 9, 2.95, 0.58, 40, 0.84)
	# de cerca
	_poner([0, 0, 90], [-30, 0, 90], [])
	await _pasa(0.30)
	for q in [["R", 0.75], ["L", -0.55]]:
		cromo._ojo_w[q[0]] = 0.0
	await _foto(d + "/ojos", _h("Cabeza") + Vector3(0.20, 0, 0), 88, 6, 1.35, 0.10, 40, 0.42)
	await _foto(d + "/gemas", _h("Sombrero"), 84, 10, 0.95, 0.12, 40, 0.2)
	await _foto(d + "/prisma_cola", _h("Prisma"), 158, 6, 0.78, 0.0, 40, 0.2)
	await _foto(d + "/libro", _h("Libro"), 180, 4, 0.80, -0.05, 40, 0.1)
	await _foto(d + "/frascos", _h("Frascos"), 0, 4, 0.80, -0.05, 40, 0.1)
	await _foto(d + "/chispa", _h("Chispa"), 66, 6, 0.52, 0.0, 40, 0.1)
	await _foto(d + "/mano", _h("Mano_R") + Vector3(0.05, 0, 0), 40, 22, 0.70, 0.0, 40, 0.1)
	# lo que siente
	for q in [[&"enojo", 0.95, 62, 6, 2.6, 0.62], [&"miedo", 0.75, 60, 8, 2.5, 0.50], [&"afecto", 1.10, 66, 5, 2.4, 0.64], [&"tristeza", 1.35, 58, 6, 2.5, 0.50], [&"alegria", 0.86, 60, 6, 2.7, 0.66], [&"sorpresa", 0.30, 58, 5, 2.7, 0.70],
			[&"dormir", 1.5, 56, 11, 2.4, 0.40], [&"antojo", 1.80, 66, 4, 2.4, 0.64], [&"estornudo", 1.12, 60, 6, 2.6, 0.56], [&"ko", 1.85, 128, 15, 2.55, 0.26]]:
		_poner([0, 0, 90], [-30, 0, 90], [])
		cromo.anima(q[0], 0.0)
		await _foto("%s/%s" % [d, q[0]], centro + Vector3(0.12, 0, 0), q[2], q[3], q[4], q[5], 40, q[1])
	# los tres juntos
	_poner([1.05, 0.10, 78], [0.0, -1.35, 88], [])
	var b: Node3D = preload("res://juego3d/mascotas/bastionte/bastionte.gd").new()
	arena.add_child(b)
	b.se_entretiene = false
	b.scale = Vector3.ONE * 0.95
	b.global_position = _piso(centro + Vector3(0.70, 0, -2.75))
	b.rotation.y = deg_to_rad(100)
	var l: Node3D = preload("res://juego3d/mascotas/lumisan/lumisan.gd").new()
	arena.add_child(l)
	l.scale = Vector3.ONE * 0.62
	l.global_position = _piso(centro + Vector3(0.0, 0, 1.45)) + Vector3(0, 0.0, 0)
	l.rotation.y = deg_to_rad(70)
	await _foto(d + "/trio", centro + Vector3(0.4, 0, -0.72), 89, 7, 5.45, 0.90, 44, 1.2)
