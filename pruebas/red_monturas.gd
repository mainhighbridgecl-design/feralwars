extends "res://pruebas/red_local.gd"
## Con python3 pruebas/red_local.py --monturas. La partida y las cuentas sólo existen en memoria.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Progreso := preload("res://juego3d/progresion/progresion.gd")
const Selector := preload("res://prototipos/monturas_maine.gd")
const Sincronia := preload("res://juego3d/red/sincronia.gd")
const Pista := preload("res://prototipos/lince/sendero.gd")
var vista := Sincronia.new()
var jinete = Actor.instantiate()
var cam := Camera3D.new()
var avisos := 0
var vistos: Array[String] = []
var sin_montura := false

func _enviar_posicion() -> void:
	clientes.ana.enviar_movimiento(jinete.position, jinete.angulo(), jinete.caminando(),
			0, .8, Vector3.ZERO, jinete.montura, jinete.volando)

func _recibir(lista: Array) -> void:
	# El segundo cliente mira a Ana. Usa la misma actualización de remotos que la partida.
	var otros := lista.filter(func(d): return d.id == "ana")
	vista._estado(otros)
	if otros.is_empty(): return
	avisos += 1
	var r = vista._remotos.ana
	if vistos.is_empty() or r.montura != vistos.back(): vistos.append(r.montura)
	cam.position = r.position + Vector3(-5., 2.5, 4.)
	cam.look_at(r.position + Vector3.UP)

func _esperar(id: String) -> void:
	var anterior := avisos
	while avisos < anterior+3 or vistos.is_empty() or vistos.back() != id:
		await get_tree().process_frame
	await get_tree().create_timer(.36).timeout

func _ready() -> void:
	get_tree().create_timer(48).timeout.connect(func():
		printerr("Tiempo agotado en la prueba de monturas ", vistos)
		get_tree().quit(1))
	if get_node_or_null("/root/Sonido"): get_node("/root/Sonido").name = "PruebaLocal"
	vista.mundo = Pista.new()
	add_child(vista.mundo)
	add_child(vista)
	add_child(cam)
	add_child(jinete)
	jinete.camara = Camera3D.new()
	add_child(jinete.camara)
	cam.make_current()
	jinete.poner_raza("gato_maine_coon", "hembra")
	jinete.progreso = Progreso.nueva(jinete.raza, {"nivel":80,"monturas":["lince","lobo","jabali","dragon_esmeralda","dragon_especial"],"montura":"lobo"})
	jinete.vida = 600
	jinete.colocar(Vector3.ZERO)
	await conectar("ana")
	await conectar("bea")
	clientes.bea.estado.connect(_recibir)
	clientes.ana.estado.connect(func(lista):
		for d in lista:
			if d.id == "bea" and d.x == 37.0:
				assert(d.mo == "")
				sin_montura = true)
	# La cuenta de Bea no tiene un Lobo. Su movimiento llega, la montura se rechaza.
	clientes.bea.enviar_movimiento(Vector3(37.,0.,0.), 0., false, 0, .8, Vector3.ZERO, "lobo")
	var reloj := Timer.new()
	add_child(reloj)
	reloj.timeout.connect(_enviar_posicion)
	reloj.start(.1)
	await _esperar("")
	var r = vista._remotos.ana
	assert(r.sexo == "hembra" and r.raza == jinete.raza and sin_montura)
	for id in ["lobo","lince","jabali","dragon_esmeralda","dragon_especial"]:
		jinete.colocar(Vector3.ZERO)
		await get_tree().create_timer(.33).timeout
		jinete.progreso.elegir_montura(id)
		jinete.alternar_montura()
		assert(jinete.montura == id)
		await _esperar(id)
		assert(r == vista._remotos.ana and r._montura.id == id)
		assert(r._montura is Selector.Lince and (r._montura is Selector.Lobo) == (id == "lobo"))
		var animal = r._montura
		assert(animal.get_script()==Selector.MODELOS[Selector.Montura.modelo(id)])
		var z:float = r.position.z
		jinete.entrada = Vector2.DOWN
		# El primer estado de carrera llega más tarde si hay retardo. Mide durante
		# dos zancadas, en vez de tomar una sola muestra entre dos mensajes.
		while animal.galope < .92:
			await get_tree().process_frame
		var intervalo := get_tree().create_timer(1.05)
		var error_maximo := 0.
		var galope := 0.
		while intervalo.time_left > 0.:
			await get_tree().process_frame
			assert(r.vivo.montado and animal == r._montura)
			error_maximo = maxf(error_maximo, maxf(animal.estribos.I, animal.estribos.D))
			galope += animal.galope * get_process_delta_time()
		print(id, " por WebSocket · avance ", snappedf(r.position.z-z,.01), " · error máximo ", error_maximo)
		assert(r.position.z-z > 5. and galope > .8 and error_maximo < .002)
		if id=="dragon_esmeralda":
			jinete._pedir_salto=true
			jinete.salto_tactil=true
			await get_tree().create_timer(1.08).timeout
			assert(jinete.volando and r._volando and animal.aleteo>.79)
			jinete.salto_tactil=false
			await get_tree().create_timer(1.1).timeout
			assert(r._volando and animal.aleteo<.1 and animal.extension>.98)
			await get_tree().create_timer(2.72).timeout
			assert(not r._volando and not jinete.volando and animal.extension<.02)
			print("VUELO REMOTO OK")
		jinete.entrada = Vector2.ZERO
		jinete.alternar_montura()
		await _esperar("")
		assert(r._montura == null and not r.vivo.montado)
	assert(vistos == ["","lobo","","lince","","jabali","","dragon_esmeralda","","dragon_especial",""])
	reloj.stop()
	for c in clientes.values(): c.salir_mundo()
	await get_tree().create_timer(.25).timeout
	print("RED MONTURAS OK · dos clientes, ", avisos, " estados, ", vistos)
	get_tree().quit()
