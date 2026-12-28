extends "res://pruebas/mascotas_video.gd"
## Video del golpe básico de las clases de magia: por cada elemento lanza una habilidad suya, le pega a un monstruo quieto y el letrero dice qué puede dejar.
## El estado sale en el primer golpe (probabilidad 100%) para que se vea; el letrero lleva la probabilidad de verdad.
## RAZA=perro_labrador para otra clase; el resto como mascotas_video (FOTOS=<carpeta> CADA=0.5 para mirarlo sin grabar).

const SITIO_GOLPE := Vector3(292, 0, 380)
const DURA := 5.4                       # segundos por elemento
const HACE := {"quemado": "quemar", "congelado": "congelar", "paralizado": "paralizar", "veneno": "envenenar", "petrificado": "petrificar",
		"aturdido": "aturdir", "enredado": "enredar con raíces"}


func _ready() -> void:
	seed(5)
	RenderingServer.render_loop_enabled = false             # mientras se arma el mundo no se dibuja
	set_process(false)
	LUGAR = SITIO_GOLPE
	_cual = "golpe"
	var raza := OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_esfinge"
	var p := Progresion.nueva(raza, {"nivel": 24})
	var rangos := {}
	var activas: Array[String] = []
	for e: String in p.golpe_magico():                       # una habilidad de cada elemento, la primera que pega de lejos
		var id := ""
		for rama in p.arbol()["ramas"]:
			for h in rama["habilidades"]:
				var forma := str(h.get("mecanica", {}).get("forma", ""))
				if id == "" and str(h["tipo"]) == "activa" and float(h.get("mecanica", {}).get("pct", 0)) > 0.0 and forma in ["proyectil", "linea", "area", "objetivo", "cadena"] \
						and GolpeMagico.normal(str(h.get("elemento", ""))) == e: id = str(h["id"])
		activas.append(id)
		if id != "": rangos[id] = 1
	while activas.size() < 4: activas.append("")
	var arma := ""
	for id: String in Progresion.objetos():
		var o := Progresion.objeto(id)
		if arma == "" and str(o["slot"]) == "arma" and int(o.get("nivel", 1)) == 20 and Array(o["razas"]).any(func(r) -> bool: return raza.ends_with("_" + str(r))): arma = id
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	Red.personaje = {"bando": raza.get_slice("_", 0) + "s", "raza": raza, "sexo": "macho", "ojos": 0, "boca": 0, "nivel": 24, "x": LUGAR.x, "y": 0.0, "z": LUGAR.z,
			"progreso": {"nivel": 24, "stats": {"inteligencia": 45, "agilidad": 24}, "puntos_stat": 0, "puntos_habilidad": 24, "rangos": rangos, "activas": activas, "equipo": {"arma": arma}}}
	juego = Principal.instantiate()
	add_child(juego)
	get_tree().current_scene = self
	j = juego.jugador
	ma = juego.get_node("Mascotas")
	juego.poner_bots(false)
	for i in 20: await get_tree().process_frame
	await _corre()


func _escena_pelea() -> void:
	var golpes_de: Dictionary = j.progreso.golpe_magico()
	_esc = {"dura": DURA * golpes_de.size(), "giro": 0.5}
	ma.monstruos.set_process(false)                         # que no aparezcan más
	for o in _vivos():
		if o.global_position.distance_to(LUGAR) < 30.0: o.queue_free()
	var o := _crea("mapache", LUGAR.x, LUGAR.z)
	o.datos["velocidad"] = 0.0
	o.datos["paseo"] = 0.0
	o.datos["ataque"] = 1
	var p := LUGAR + Vector3(1, 0, 0.35).normalized() * 4.0
	p.y = _alto(p.x, p.z)
	j.colocar(p)
	juego.camara.dist_detras = 4.6
	juego.camara.mirar_incl = -17.0
	_encuadra(o, 0.0)
	await _segundos(1.6, func(_dt: float) -> void: _quieto(o))
	var clase: String = j.progreso.clase()
	var textos := {}
	for e in golpes_de:
		var d: Dictionary = golpes_de[e]
		textos[e] = "%d%% de %s durante %s s%s" % [int(d["prob"]), HACE[str(d["estado"])], str(d["s"]).replace(".", ","),
				" (%d%% más del golpe)" % int(d["valor"]) if float(d.get("valor", 0)) > 0.0 else ""]
		d["prob"] = 100
	var lanzada := [-1]
	await _rueda(func(dt: float) -> void:
		_quieto(o)
		_encuadra(o, dt)
		var i := mini(int(_t / DURA), golpes_de.size() - 1)
		var e := str(golpes_de.keys()[i])
		if lanzada[0] != i:
			lanzada[0] = i
			(_caja.get_meta("borde") as StyleBoxFlat).border_color = GolpeMagico.color(e)
			_caja.position.y = get_viewport().get_visible_rect().size.y - 150.0
			_nombre.text = "%s · golpe de %s" % [clase.trim_suffix(" sanador"), GolpeMagico.nombre(e, clase)]
			_que.text = textos[e]
			_caja.modulate.a = 1.0
			var est := Estados.si_hay(o)
			if est != null: est.sin_golpe_hasta = 0.0
			j.lanzador.enfriamientos.clear()
			j.lanzador.lanzar_slot(i)
			j.poner_elemento(e)
		elif _t - i * DURA > 1.9: j.atacar())


## El monstruo se queda en su sitio y nadie se cae.
func _quieto(o: Node3D) -> void:
	j.entrada = Vector2.ZERO
	j.vida = j.vida_max()
	j.lanzador.mana = j.lanzador.mana_max()
	o.vida = o.vida_max
	o.puede_atacar_estados = false                           # solo recibe: que se vea lo que le dejan
	o._enfriamiento = 5.0
	o.global_position = Vector3(LUGAR.x, o.global_position.y, LUGAR.z)
