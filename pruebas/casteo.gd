extends Node3D
## Prueba del casteo de las habilidades de mago (la Destreza lo acorta) y de los 6 stats.
## FOTOGRAMAS=carpeta guarda capturas de PC y de celular con la barra de carga a mitad.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Lanzador := preload("res://juego3d/habilidades/lanzador.gd")
const Controles := preload("res://juego/hud/hud.gd")
var cam := Camera3D.new()

func _ready() -> void:
	var celular := OS.get_environment("CELULAR") == "1"
	Controles.forzar_botones_celular = celular
	# las 6 stats: lo que da cada punto (los números, en habilidades.json reglas.stats; la tabla completa la revisa pruebas/stats_raza.tscn)
	var p := Progresion.nueva("gato_esfinge")
	var R := func(k: String) -> float: return Progresion.regla(k)
	assert(Progresion.STATS == ["fuerza", "agilidad", "vitalidad", "inteligencia", "destreza", "suerte"])
	var v0: Dictionary = p.valores()
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5) and p.tiempo_casteo(0.0) == 0.0)
	# la Esfinge parte con sus stats de raza (+6 Inteligencia, +3 Suerte, -6 Vitalidad, -3 Fuerza): van sumados en lo que se espera
	var de := func(s: String) -> int: return p.stat_raza(s)
	# Destreza, como en el Ragnarok: con 150 sale al instante; y la cuarta parte de la Agilidad en velocidad de ataque
	p.stats["destreza"] = 58
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5 * 82.0 / 140.0) and p.valores()["precision"] == 1 + 10 + 58)
	assert(is_equal_approx(p.valores()["velocidad_ataque"], 1.0 / (1.0 - 0.001 * 58)))
	p.stats["destreza"] = 140
	assert(p.tiempo_casteo(1.5) == 0.0)
	p.stats["destreza"] = 200
	assert(p.tiempo_casteo(1.5) == 0.0)
	p.stats["destreza"] = 0
	# Agilidad: ASPD (50 / (200 - ASPD) golpes por segundo, con tope 190), esquive y movimiento; el casteo no
	p.stats["agilidad"] = 89
	var va: float = p.valores()["velocidad_ataque"]
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5) and is_equal_approx(va, 1.0 / (1.0 - 0.004 * 89)) and is_equal_approx(p.valores()["aspd"], 200.0 - 50.0 / va))
	assert(p.valores()["esquive"] == 1 + 99)
	p.stats["agilidad"] = 400
	assert(is_equal_approx(p.valores()["velocidad_ataque"], 5.0) and is_equal_approx(p.valores()["aspd"], 190.0))
	p.stats["agilidad"] = 0
	assert(is_equal_approx(v0["aspd"], 150.0))
	# esquivar: por la diferencia entre esquive y precisión, con tope; un monstruo de su nivel, y uno mucho más alto le falla menos
	assert(Progresion.prob_esquivar(50, 60) == 0.0 and is_equal_approx(Progresion.prob_esquivar(100, 60), 0.12) and is_equal_approx(Progresion.prob_esquivar(900, 60), 0.4))
	assert(Progresion.esquive_monstruo(40) == 70.0)
	p.stats["suerte"] = 20
	var v: Dictionary = p.valores()
	var su: int = 20 + de.call("suerte")
	assert(is_equal_approx(v["prob_critico"], 0.05 + 0.004 * su) and is_equal_approx(v["danio_critico"], 1.5 + 0.005 * su))
	assert(is_equal_approx(v["critico_ignora"], 0.003 * su) and is_equal_approx(v["critico_robo"], 0.0015 * su) and is_equal_approx(v["resiste_critico"], 0.0015 * su))
	assert(is_equal_approx(v["esquive_perfecto"], 0.001 * su) and is_equal_approx(v["evita_critico"], 0.003 * su))
	assert(is_equal_approx(p.prob_resistir("cegado"), 0.004 * de.call("inteligencia") + 0.001 * su) and p.prob_resistir("empujado") == 0.0)
	p.stats["suerte"] = 0
	p.stats["vitalidad"] = 10
	v = p.valores()
	var vi: int = 10 + de.call("vitalidad")
	assert(v["vida_max"] == v0["vida_max"] + 170 and is_equal_approx(v["defensa_fija"], 0.35 * vi) and v["reduccion_golpes"] == v0["reduccion_golpes"])   # el % es del equipo
	assert(is_equal_approx(p.mult_estado("aturdido"), 1.0 - 0.004 * vi) and is_equal_approx(p.mult_estado("cegado"), 1.0 - 0.004 * de.call("inteligencia")))
	assert(is_equal_approx(v["regen_vida"], 0.1 * vi) and is_equal_approx(p.prob_resistir("aturdido"), 0.004 * vi + 0.001 * de.call("suerte")))
	p.stats["vitalidad"] = 200
	assert(is_equal_approx(p.prob_resistir("aturdido"), 0.5) and p.danio_tras_defensa(40) == roundi(40 * (1.0 - float(p.valores()["reduccion_golpes"])) / 2.0 * (1.0 + p.ajuste_clase("recibe") / 100.0)))   # topes: la defensa del stat quita hasta la mitad de lo que queda
	p.stats["vitalidad"] = 0
	p.stats["inteligencia"] = 10
	v = p.valores()
	var it: int = 10 + de.call("inteligencia")
	assert(absf(v["poder"] - v0["poder"] - 23 * (1.0 + p.ajuste_clase("danio") / 100.0)) <= 1.0 and v["mana_max"] >= v0["mana_max"] + 70)     # 10 puntos: +20, y +3 al pasar de 16 a 26 (premio de la decena: de 1 a 4)
	assert(is_equal_approx(v["regen_mana"], 0.03 * it) and is_equal_approx(v["resistencia_fija"], 0.35 * it) and is_equal_approx(p.mult_estado("cegado"), 1.0 - 0.004 * it))
	p.stats["inteligencia"] = 0
	# Fuerza: ataque cuerpo a cuerpo; con un arma de magia (bastón de la Esfinge) el golpe suma una parte de su poder
	p.stats["fuerza"] = 11
	assert(absf(p.valores()["ataque_max"] - v0["ataque_max"] - 17.5 * (1.0 + p.ajuste_clase("danio") / 100.0)) <= 1.0)   # sin arma: zarpazo, cuerpo a cuerpo (1,5 × 11 + 1 de premio)
	p.equipo["arma"] = "arma_baston_normal"
	assert(p.a_distancia() and p.stat_golpe() == "inteligencia")
	var con_arma: Dictionary = p.valores()
	var ajuste := 1.0 + p.ajuste_clase("danio") / 100.0       # el del Mago; el golpe usa el poder de antes del ajuste, para no contarlo dos veces
	var golpe := int(round((55 + GolpeMagico.parte_poder() * roundi(int(con_arma["poder"]) / ajuste)) * ajuste))
	assert(con_arma["ataque_max"] == golpe)                    # con el bastón la Fuerza no suma
	p.stats["fuerza"] = 0
	p.stats["destreza"] = 10                                   # la Destreza solo empareja los golpes: sube el mínimo
	assert(p.valores()["ataque_max"] == golpe and p.valores()["ataque_min"] == con_arma["ataque_min"] + 5)     # 0,5 por punto
	p.stats["destreza"] = 0
	p.equipo.erase("arma")
	# 3 puntos por nivel, de a uno o de a 10, y ningún stat pasa de 99 con puntos
	var q := Progresion.nueva("gato_maine_coon", {"nivel": 1})
	q.sumar_exp(100000000)
	assert(q.nivel == 80 and q.puntos_stat == 237)
	for i in 12: q.subir_stat("fuerza", 10)
	assert(q.stats["fuerza"] == 89 and q.puntos_stat == 148 and not q.subir_stat("fuerza") and q.puede_subir("suerte") == 89)
	# los personajes de 1 punto por nivel reciben los 3, todos libres; al volver a cargarlo queda como lo repartió
	var antiguo := Progresion.nueva("gato_esfinge", {"nivel": 40, "puntos_stat": 4, "stats": {"inteligencia": 25, "vitalidad": 10}})
	assert(antiguo.puntos_stat == 117 and antiguo.puntos_puestos() == 0)
	antiguo.subir_stat("inteligencia", 10)
	var vuelto := Progresion.nueva("gato_esfinge", antiguo.a_diccionario())
	assert(vuelto.stats["inteligencia"] == 10 and vuelto.puntos_stat == 107)
	# si trae más puntos que el tope en un stat, los que pasan vuelven a los libres
	var pasado := Progresion.nueva("gato_esfinge", {"nivel": 80, "puntos_stat": 143, "stats": {"destreza": 94}})
	assert(pasado.stats["destreza"] == 89 and pasado.puntos_stat == 148)
	# personaje con las 7 stats de antes: se devuelven todos sus puntos
	var viejo := Progresion.nueva("gato_esfinge", {"nivel": 12, "puntos_stat": 1, "puntos_habilidad": 0,
			"stats": {"vida": 4, "fuerza": 3, "critico": 2, "defensa": 1, "habilidad": 1}})
	assert(viejo.puntos_stat == 12 and viejo.puntos_puestos() == 0)        # (1 + 11 no cuadra con el nivel: el servidor es el que lo arregla)
	var nuevo := Progresion.nueva("gato_esfinge", {"nivel": 12, "puntos_stat": 1, "stats": {"fuerza": 6, "vitalidad": 5}})
	assert(nuevo.puntos_stat == 1 and nuevo.stats["fuerza"] == 6 and nuevo.stats["vitalidad"] == 5)
	# equipo: ya trae las stats nuevas (y uno viejo, por si acaso, cuenta en la más parecida)
	for id in Progresion.objetos():
		for k in Progresion.objetos()[id].get("bonos", {}):
			assert(k in Progresion.STATS, str(id, " ", k))
	assert(str(Progresion.objeto("arma_arco_normal").get("bonos", {}).keys()).contains("destreza"))
	for ag in [0, 10, 20, 30, 40]:
		p.stats["destreza"] = ag
		print("destreza %d: 0,6 s -> %.2f   1,0 s -> %.2f   1,5 s -> %.2f" % [ag, p.tiempo_casteo(0.6), p.tiempo_casteo(1.0), p.tiempo_casteo(1.5)])
	p.stats["destreza"] = 0
	p.stats["destreza"] = 10

	# escena
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("1a2638")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("ced6f0")
	ambiente.environment.ambient_light_energy = 0.5
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-54, -32, 0)
	sol.light_energy = 0.8
	add_child(sol)
	var suelo := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(40, 40)
	suelo.mesh = pm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("4d6b3c")
	suelo.material_override = mat
	add_child(suelo)
	var col := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(40, 1, 40)
	forma.shape = caja
	forma.position.y = -0.5
	col.add_child(forma)
	add_child(col)
	add_child(cam)
	cam.fov = 55
	var actor := Actor.instantiate()
	add_child(actor)
	actor.poner_raza("gato_esfinge")
	actor.colocar(Vector3(0, 0, 0))
	cam.position = Vector3(0, 3.2, 6.5)
	cam.look_at(Vector3(0, 1.0, 0))
	p.nivel = 25
	for id in ["esfinge__meteoro", "esfinge__ventisca", "esfinge__bola_de_fuego", "esfinge__dardo_de_fuego"]:
		p.rangos[id] = 1
	p.activas = ["esfinge__meteoro", "esfinge__ventisca", "esfinge__bola_de_fuego", "esfinge__dardo_de_fuego"]
	var lz := Lanzador.new()
	lz.jugador = actor
	lz.progreso = p
	actor.lanzador = lz
	add_child(lz)
	var hud: Node = preload("res://juego/hud/hud.tscn").instantiate()
	add_child(hud)
	hud.lanzador = lz
	var foto := preload("res://arte/personajes/gato_esfinge/gato_esfinge_frente_izq_quieto.png")
	hud.poner_progreso(p, foto, "Mago", "gato_esfinge")
	hud.poner_retrato(foto)
	hud.poner_jugador("Rober", "Mago")
	hud.poner_vida(2000, 2000)
	hud.poner_mana(400, 400)
	hud.poner_mundo(actor, cam, null)
	var empezadas := []
	var cortadas := []
	var lanzadas := []
	lz.casteo_empezado.connect(func(id, s): empezadas.append([id, s]))
	lz.casteo_cortado.connect(func(id): cortadas.append(id))
	lz.lanzada.connect(func(id, _d): lanzadas.append(id))
	await get_tree().process_frame
	await get_tree().process_frame
	assert(lz.mana > 0.0)

	# 1) la instantánea sale altiro
	lz.lanzar_slot(3)
	assert(not lz.casteando() and lanzadas == ["esfinge__dardo_de_fuego"])
	# 2) Lluvia de meteoros: 1,5 s con 10 puntos de Destreza -> 1,4 s; no gasta maná hasta soltarla
	var mana_antes: float = lz.mana
	assert(lz.lanzar_slot(0))
	assert(lz.casteando() and is_equal_approx(empezadas[-1][1], 1.5 * 130.0 / 140.0))
	assert(lz.mana == mana_antes)
	assert(not lz.lanzar_slot(2))   # otra habilidad mientras carga: no
	while float(lz.casteo_estado()[0]) > 0.6:
		await get_tree().process_frame
	assert(lz.casteando())
	var e: Array = lz.casteo_estado()
	print("a mitad: falta %.2f de %.2f  %s" % [e[0], e[1], e[2]])
	var carpeta := OS.get_environment("FOTOGRAMAS")
	if carpeta != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta + ("/carga_celular.png" if celular else "/carga_pc.png"))
	while lz.casteando():
		await get_tree().process_frame
	assert(lanzadas[-1] == "esfinge__meteoro" and lz.mana < mana_antes)
	assert(cortadas.is_empty())
	# 3) moverse corta la carga y no gasta maná ni enfriamiento
	var m2: float = lz.mana
	assert(lz.lanzar_slot(1))
	await get_tree().process_frame
	actor.velocity = Vector3(3, 0, 0)
	lz._seguir_casteo()
	assert(not lz.casteando() and cortadas == ["esfinge__ventisca"])
	assert(lz.mana >= m2 and not lz.enfriamientos.has("esfinge__ventisca"))
	actor.velocity = Vector3.ZERO
	# pantalla de stats: un personaje con puntos repartidos
	p.nivel = 25
	p.stats = {"fuerza": 0, "agilidad": 4, "vitalidad": 6, "inteligencia": 8, "destreza": 5, "suerte": 1}
	p.puntos_stat = 0
	p.equipo["arma"] = "arma_baston_superior"
	p.equipo["armadura"] = "armadura_mago_superior"
	p.equipo["casco"] = "casco_mago_normal"
	hud.abrir_progreso(0)
	for i in 14:
		await get_tree().process_frame
	if carpeta != "":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta + ("/stats_celular.png" if celular else "/stats_pc.png"))
	print("PRUEBA CASTEO OK")
	get_tree().quit()
