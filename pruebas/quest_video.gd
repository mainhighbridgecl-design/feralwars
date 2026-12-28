extends "res://pruebas/quest_clase.gd"
## Video de la quest «El arma que te elige»: el maestro presta las tres armas, una prueba contra el muñeco y el juramento con el capitán.
## RAZA, ELIGE y SEXO como en quest_clase.gd. Grabar: --write-movie salida.avi --fixed-fps 30. En el registro quedan los cuadros donde empieza y termina
## cada parte («CORTE nombre desde hasta»), para cortar lo que sobra. FOTOGRAMAS=<carpeta>: solo fotos, una por segundo.

var _desde := 0


func _corta(nombre: String) -> void:
	print("CORTE %s %d %d" % [nombre, _desde, Engine.get_process_frames()])
	_desde = Engine.get_process_frames()


func _parte() -> void:
	_desde = Engine.get_process_frames()


func _mira(s: float) -> void:
	var hasta := s
	while hasta > 0.0:
		await foto("v")
		await espera(minf(1.0, hasta))
		hasta -= 1.0


## Una conversación leída a la velocidad de una persona: se escribe, se deja un momento y sigue. hojas: cuántas se muestran; las demás pasan de largo.
func _lee(hojas: int, dura := 2.2) -> void:
	for i in 200:
		if h._dialogo.abierto(): break
		await get_tree().process_frame
	var n := 0
	while h._dialogo.abierto():
		n += 1
		if n <= hojas:
			await _mira(dura)
		h._dialogo._texto.visible_ratio = 1.0
		h._dialogo._seguir()
		await get_tree().process_frame
	await espera(0.3)


func _camara(giro: float, incl := -14.0, dist := 4.4) -> void:
	juego.camara.dist_detras = dist
	juego.camara.mirar_incl = incl
	juego.camara.mirar_giro = giro


func _ready() -> void:
	seed(5)
	var raza := OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_maine_coon"
	var elige := OS.get_environment("ELIGE") if OS.get_environment("ELIGE") != "" else "samurai"
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	Red.personaje = {"bando": raza.get_slice("_", 0) + "s", "raza": raza, "sexo": OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho", "nivel": 10, "oro": 0,
			"progreso": {"nivel": 10, "exp": 0, "stats": {}, "puntos_stat": Progresion.puntos_de_nivel(10), "puntos_habilidad": 10}}
	E.marcar_visto()
	E.poner_paso(18)
	juego = Principal.instantiate()
	add_child(juego)
	pj = Red.progreso
	h = juego.get_node("Historia")
	for i in 1200:
		if h._listo: break
		await get_tree().process_frame
	juego.get_node("Monstruos").process_mode = Node.PROCESS_MODE_DISABLED
	juego.aviso_region.visible = false
	var cal = juego.find_child("CalidadAuto", true, false)
	cal.set_process(false)
	cal._aplicar(0)
	if cal._etiqueta != null: cal._etiqueta.visible = false
	var chat = juego.hud.find_child("Chat", true, false)
	if chat != null: chat.visible = false
	var ciclo = juego.get_node("CicloDiaNoche")
	ciclo._fase_fija = 0.2
	for i in 40: ciclo._actualizar()
	var clima = juego.get_node("Clima")
	clima.forzar = "despejado"
	clima.intensidad = 0.0
	clima._tormenta = 0.0
	await espera(2.0)
	# el maestro y las tres armas
	await ir_a(lugar("maestro"))
	await espera(1.0)
	_parte()
	h._hablar()
	await _lee(1, 2.6)
	_parte()
	await _espera_abierto()
	await _mira(3.2)
	toca("Elegir_" + elige)
	await _mira(2.2)
	_corta("prestadas")
	# contra el muñeco
	var mu: Node3D = juego.muneco
	await ir_a(mu.global_position + Vector3(0, 0, 1.3))
	juego.jugador.mirar_a(mu.global_position, 3.0)
	_camara(float(OS.get_environment("GIRO")) if OS.get_environment("GIRO") != "" else -2.3)
	await espera(0.6)
	_parte()
	for k in 2:
		juego.jugador.mirar_a(mu.global_position, 2.0)
		juego.jugador.atacar()
		await _mira(1.0)
	juego.lanzador.lanzar_slot(0)
	await _mira(2.4)
	_corta("muneco")
	# el juramento
	await _espera_abierto()                                  # al terminar de probar se vuelve a abrir solo
	toca("Cerrar")
	while h._escena: await get_tree().process_frame
	h._p = 20
	E.poner_paso(20)
	h._actualizar()
	await espera(1.5)
	await ir_a(lugar("capitan"))
	await espera(1.0)
	h._hablar()
	await _lee(0)
	_parte()
	await _espera_abierto()
	await _mira(2.0)
	toca("Elegir_" + elige)
	await _mira(2.2)
	toca("Si")
	await _mira(3.4)
	toca("Si")
	await _mira(1.2)
	_corta("juramento")
	_parte()
	await _lee(2, 2.4)
	await _mira(1.5)
	_corta("jurado")
	print("QUEST: ", pj.clase(), " jurada ", pj.jurada)
	get_tree().quit()
