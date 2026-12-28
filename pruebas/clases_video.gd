extends "res://pruebas/golpe_magico_video.gd"
## Video de las 3 clases de una raza: toma prestada cada una, como en la quest, y le pega a un monstruo quieto con su golpe básico y sus habilidades.
## RAZA=gato_maine_coon SEXO=macho CLASES=samurai,monje (sin eso, las tres). RAREZA=superior: con ese equipo
## en vez del prestado. GIRO: desde dónde se mira. El resto, como mascotas_video.gd.

const Clases := preload("res://juego3d/progresion/clases.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
var _cada := 6.6                        # segundos con cada una: DURA=4.4

var _sexo := "macho"


func _ready() -> void:
	seed(5)
	RenderingServer.render_loop_enabled = false
	set_process(false)
	LUGAR = SITIO_GOLPE
	_cual = "clases"
	var raza := OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_maine_coon"
	if OS.get_environment("DURA") != "": _cada = float(OS.get_environment("DURA"))
	_sexo = OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho"
	Red.sin_conexion = true
	Red.nombre = "Mishi"
	Red.personaje = {"bando": raza.get_slice("_", 0) + "s", "raza": raza, "sexo": _sexo, "ojos": 0, "boca": 0, "nivel": 40, "x": LUGAR.x, "y": 0.0, "z": LUGAR.z,
			"progreso": {"nivel": 40, "stats": {}, "puntos_stat": Progresion.puntos_de_nivel(40), "puntos_habilidad": 40}}
	juego = Principal.instantiate()
	add_child(juego)
	get_tree().current_scene = self
	j = juego.jugador
	ma = juego.get_node("Mascotas")
	juego.poner_bots(false)
	for i in 20: await get_tree().process_frame
	await _corre()


func _escena_pelea() -> void:
	var raza: String = j.raza
	var lista: Array = Clases.de_raza(raza)
	if OS.get_environment("CLASES") != "":
		lista = OS.get_environment("CLASES").split(",")
	_esc = {"dura": _cada * lista.size(), "giro": float(OS.get_environment("GIRO")) if OS.get_environment("GIRO") != "" else 1.9}
	ma.monstruos.set_process(false)
	for o in _vivos():
		if o.global_position.distance_to(LUGAR) < 30.0: o.queue_free()
	var o := _crea("mapache", LUGAR.x, LUGAR.z)
	for d in [["velocidad", 0.0], ["paseo", 0.0], ["ataque", 1]]: o.datos[d[0]] = d[1]
	o.vida_max = 90000.0
	o.vida = 90000.0
	juego.camara.dist_detras = 4.2
	juego.camara.mirar_incl = -14.0
	var pasa := func(id: String) -> void:
		var e: String = Red.clase("prestar", id)
		if e != "": print("NO SE PUEDE: ", e)
		var hay := []                                       # las tres que más pegan de las que trae el arma prestada
		for rama in j.progreso.arbol()["ramas"]:
			for h in rama["habilidades"]:
				var m: Dictionary = h.get("mecanica", {})
				if int(j.progreso.rangos.get(h["id"], 0)) > 0 and str(h["tipo"]) == "activa" and float(m.get("pct", 0)) > 0.0:
					hay.append([-float(m["pct"]) * int(m.get("golpes", 1)), str(h["id"])])
		hay.sort()
		for k in 3: j.progreso.activas[k] = hay[k][1] if k < hay.size() else ""
		j.lanzador.enfriamientos.clear()
		var lejos: float = 2.9 if j.progreso.a_distancia() else 1.5
		if OS.get_environment("RAREZA") != "":
			var ropa := {}
			for s in ["casco", "armadura", "pantalones", "zapatos", "arma"]: ropa[s] = OS.get_environment("RAREZA")
			j.poner_equipo(ropa)
		var p := LUGAR + Vector3(1, 0, 0.35).normalized() * lejos
		p.y = _alto(p.x, p.z)
		j.colocar(p)
	pasa.call(str(lista[0]))
	_encuadra(o, 0.0)
	await _segundos(1.6, func(_dt: float) -> void: _quieto(o))
	var va := [-1, 0]
	await _rueda(func(dt: float) -> void:
		_quieto(o)
		_encuadra(o, dt)
		var i := mini(int(_t / _cada), lista.size() - 1)
		var t := _t - i * _cada
		if va[0] != i:
			va[0] = i
			va[1] = 0
			if i > 0: pasa.call(str(lista[i]))
			(_caja.get_meta("borde") as StyleBoxFlat).border_color = Color(1.0, 0.78, 0.30)
			_caja.size = Vector2(520, 176)                 # angosta: que no tape la barra de habilidades
			_que.size = Vector2(470, 110)
			_caja.position.y = get_viewport().get_visible_rect().size.y - 200.0
			_nombre.text = "%s · %s" % [Razas.nombre(raza), Clases.nombre(str(lista[i]))]
			_que.text = ("Con equipo %s. " % OS.get_environment("RAREZA") if OS.get_environment("RAREZA") != "" else "") + str(Clases.datos()["clases"][lista[i]]["texto"])
			_caja.modulate.a = 1.0
		elif t < 1.9:
			if t > 0.5: j.atacar()
		elif va[1] < 3 and t > 1.9 + va[1] * 1.55 and t < _cada - 1.0 and not j.lanzador.casteando():
			j.lanzador.enfriamientos.clear()
			j.lanzador.lanzar_slot(va[1])
			va[1] += 1)
