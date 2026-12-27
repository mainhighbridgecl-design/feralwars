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
	# las 6 stats: lo que da cada punto
	var p := Progresion.nueva("gato_esfinge")
	assert(Progresion.STATS == ["fuerza", "agilidad", "vitalidad", "inteligencia", "destreza", "suerte"])
	var v0: Dictionary = p.valores()
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5) and p.tiempo_casteo(0.0) == 0.0)
	# la Esfinge parte con sus stats de raza (+2 Inteligencia, +1 Suerte, -2 Vitalidad, -1 Fuerza): van sumados en lo que se espera
	var de := func(s: String) -> int: return p.stat_raza(s)
	assert(is_equal_approx(v0["danio_critico"], 1.5 + 0.02 * de.call("suerte")) and is_equal_approx(v0["critico_ignora"], 0.01 * de.call("suerte")) and v0["evasion"] == 0.0)
	p.stats["destreza"] = 10
	# Destreza (como en el Ragnarok): 1,25% menos de casteo por punto, y la cuarta parte de la Agilidad en velocidad de ataque
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5 * 0.875) and is_equal_approx(p.valores()["velocidad_ataque"], 1.05))
	assert(is_equal_approx(p.valores()["precision"], 0.05))
	p.stats["destreza"] = 80
	assert(p.tiempo_casteo(1.5) == 0.0)                        # con 80 sale al instante
	p.stats["destreza"] = 200
	assert(p.tiempo_casteo(1.5) == 0.0)
	p.stats["destreza"] = 0
	p.stats["agilidad"] = 10
	assert(is_equal_approx(p.tiempo_casteo(1.5), 1.5))          # la Agilidad ya no acorta el casteo
	assert(is_equal_approx(p.valores()["evasion"], 0.05) and is_equal_approx(p.valores()["velocidad_ataque"], 1.2))
	p.stats["agilidad"] = 80
	assert(is_equal_approx(p.valores()["evasion"], 0.2))
	p.stats["agilidad"] = 0
	p.stats["suerte"] = 20
	var v: Dictionary = p.valores()
	var su: int = 20 + de.call("suerte")
	assert(is_equal_approx(v["prob_critico"], 0.05 + 0.02 * su) and is_equal_approx(v["danio_critico"], 1.5 + 0.02 * su))
	assert(is_equal_approx(v["critico_ignora"], 0.01 * su) and is_equal_approx(v["critico_robo"], 0.005 * su) and is_equal_approx(v["resiste_critico"], 0.005 * su))
	# Suerte: esquive perfecto, evita críticos y un poco menos de cualquier estado
	assert(is_equal_approx(v["esquive_perfecto"], 0.002 * su) and is_equal_approx(v["evita_critico"], 0.01 * su))
	assert(is_equal_approx(p.prob_resistir("cegado"), 0.005 * de.call("inteligencia") + 0.002 * su) and p.prob_resistir("empujado") == 0.0)
	p.stats["suerte"] = 0
	p.stats["vitalidad"] = 10
	v = p.valores()
	assert(v["vida_max"] == v0["vida_max"] + 400 and v["reduccion_golpes"] > v0["reduccion_golpes"])
	assert(is_equal_approx(p.mult_estado("aturdido"), 0.9 - 0.01 * de.call("vitalidad")) and is_equal_approx(p.mult_estado("cegado"), 1.0 - 0.01 * de.call("inteligencia")))
	var vi: int = 10 + de.call("vitalidad")
	assert(is_equal_approx(v["regen_vida"], 0.1 * vi) and is_equal_approx(p.prob_resistir("aturdido"), 0.005 * vi + 0.002 * de.call("suerte")))
	p.stats["vitalidad"] = 200
	assert(is_equal_approx(p.prob_resistir("aturdido"), 0.3))   # tope
	p.stats["vitalidad"] = 0
	p.stats["inteligencia"] = 10
	v = p.valores()
	assert(v["poder"] == v0["poder"] + 60 and v["mana_max"] >= v0["mana_max"] + 150)
	assert(is_equal_approx(v["regen_mana"], 0.05 * (10 + int(de.call("inteligencia")))))
	assert(v["reduccion_habilidades"] > v0["reduccion_habilidades"] and is_equal_approx(p.mult_estado("cegado"), 0.9 - 0.01 * de.call("inteligencia")))
	p.stats["inteligencia"] = 0
	# Fuerza: ataque cuerpo a cuerpo; con un arma de magia (bastón de la Esfinge) el golpe suma una parte de su poder
	p.stats["fuerza"] = 10
	assert(p.valores()["ataque_max"] == v0["ataque_max"] + 50)   # sin arma: zarpazo, cuerpo a cuerpo
	p.equipo["arma"] = "arma_baston_normal"
	assert(p.a_distancia() and p.stat_golpe() == "inteligencia")
	var con_arma: Dictionary = p.valores()
	var golpe := int(round(55 + GolpeMagico.parte_poder() * int(con_arma["poder"])))
	assert(con_arma["ataque_max"] == golpe)                    # con el bastón la Fuerza no suma
	p.stats["fuerza"] = 0
	p.stats["inteligencia"] = 10
	assert(p.valores()["ataque_max"] == golpe + int(round(60 * GolpeMagico.parte_poder())))      # 10 puntos son 60 de poder
	p.stats["inteligencia"] = 0
	p.stats["destreza"] = 10                                   # la Destreza solo empareja los golpes: sube el mínimo
	assert(p.valores()["ataque_max"] == golpe and p.valores()["ataque_min"] == con_arma["ataque_min"] + 10)
	p.stats["destreza"] = 0
	p.equipo.erase("arma")
	# personaje con las 7 stats de antes: se devuelven todos sus puntos
	var viejo := Progresion.nueva("gato_esfinge", {"nivel": 12, "puntos_stat": 1, "puntos_habilidad": 0,
			"stats": {"vida": 4, "fuerza": 3, "critico": 2, "defensa": 1, "habilidad": 1}})
	assert(viejo.puntos_stat == 12 and viejo.puntos_puestos() == 0)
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
	# 2) Lluvia de meteoros: 1,5 s con 10 de Destreza -> 1,31 s; no gasta maná hasta soltarla
	var mana_antes: float = lz.mana
	assert(lz.lanzar_slot(0))
	assert(lz.casteando() and is_equal_approx(empezadas[-1][1], 1.5 * 0.875))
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
