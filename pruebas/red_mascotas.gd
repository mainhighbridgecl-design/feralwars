extends Node
## La parte de Godot de pruebas/red_mascotas.py: tres clientes de verdad (Ana, Bea y Tom) en la misma partida, y la mascota de Ana.

const RedJuego := preload("res://juego3d/red/red_astra.gd")


class Cliente extends RedJuego:
	func rpc_servidor(_id: String, _datos: Dictionary) -> Dictionary: return {"match_id": "pruebas"}
	func _url_mundo() -> String: return "ws://127.0.0.1:37562/" + usuario_id


var c := {}
var oyo := {}                                               # lo que le llegó a cada uno: [señal, datos]
var fallos := 0


func ok(si: bool, que: String) -> void:
	if not si: fallos += 1
	print("  %s %s" % ["bien " if si else "FALLA", que])


func _entra(id: String) -> void:
	var r := Cliente.new()
	add_child(r)
	r.usuario_id = id
	r.token = "local"
	c[id] = r
	oyo[id] = []
	r.mascotas_cambio.connect(func() -> void: oyo[id].append(["mias", r.mascotas]))
	r.mascota_vista.connect(func(d: Dictionary) -> void: oyo[id].append(["ataca", d]))
	r.canto_recibido.connect(func(d: Dictionary) -> void: oyo[id].append(["canto", d]))
	r.golpe_entrante.connect(func(d: Dictionary) -> void: oyo[id].append(["golpe", d]))
	r.estado.connect(func(l: Array) -> void: r.set_meta("estado", l))
	var e := await r.unirse_mundo()
	ok(e == "", "%s entra al mundo %s" % [id, e])


func _espera(s := 0.35) -> void: await get_tree().create_timer(s).timeout


func _oido(id: String, que: String) -> Array:
	return oyo[id].filter(func(x: Array) -> bool: return x[0] == que).map(func(x: Array) -> Dictionary: return x[1])


func _mueve(id: String) -> void: c[id].enviar_movimiento(Vector3({"ana": 900.0, "bea": 902.0, "tom": 904.0}[id], 10, 300), 0.0, false)


func _visto(quien: String, a: String) -> Dictionary:
	for d in c[quien].get_meta("estado", []):
		if d.id == a: return d
	return {}


func _ready() -> void:
	get_tree().create_timer(60).timeout.connect(func() -> void: get_tree().quit(1))
	for id in ["ana", "bea", "tom"]: await _entra(id)
	await _espera()
	for id in c: _mueve(id)
	ok(_oido("ana", "mias").size() == 1 and c.ana.mascotas.tiene == [], "al entrar le dicen cuáles tiene, aunque no tenga ninguna")
	c.ana._enviar({"rpc": {"id": "panel", "payload": JSON.stringify({"id": "ana", "dar": "zarpamiel"})}})
	c.ana._enviar({"rpc": {"id": "panel", "payload": JSON.stringify({"id": "ana", "dar": "lumisan"})}})
	await _espera()
	ok(c.ana.mascotas.tiene == ["lumisan", "zarpamiel"], "se las regalan desde el panel y le llegan sin salir %s" % str(c.ana.mascotas))
	c.ana.mascota_elegir("zarpamiel")
	await _espera()
	ok(c.ana.mascotas.elegida == "zarpamiel", "elige una")
	c.ana.mascota_estado = {"pt": "zarpamiel", "pe": "jtom"}
	_mueve("ana")
	await _espera()
	ok(_visto("tom", "ana").get("pt", "") == "zarpamiel" and _visto("tom", "ana").get("pe", "") == "jtom", "Tom la ve, y que viene contra él")
	ok(not _visto("tom", "bea").has("pt"), "Bea no lleva ninguna")
	c.ana.mascota_ataca("furia", "jtom")
	await _espera()
	ok(_oido("tom", "ataca").size() == 1 and _oido("tom", "ataca")[0].a == "furia" and _oido("tom", "ataca")[0].id == "ana", "Tom ve su ataque")
	ok(_oido("ana", "ataca").is_empty(), "a Ana no se le repite")
	c.ana.golpe_mascota("tom", 14, "aranazo")
	await _espera()
	ok(_oido("tom", "golpe").size() == 1 and int(_oido("tom", "golpe")[0].danio) == 14 and _oido("tom", "golpe")[0].atacante == "ana", "y le llega el golpe %s" % str(_oido("tom", "golpe")))
	c.ana.golpe_mascota("bea", 14, "aranazo")
	await _espera()
	ok(_oido("bea", "golpe").is_empty(), "a una de su bando no")
	c.ana.mascota_elegir("lumisan")
	c.ana.mascota_estado = {"pt": "lumisan", "pe": ""}
	_mueve("ana")
	c.ana._enviar({"rpc": {"id": "grupo", "payload": JSON.stringify({"a": "ana", "b": "bea"})}})
	await _espera()
	c.ana.mascota_ataca("canto_verde", "")
	c.ana.canto_mascota("canto_verde", 0, ["bea", "tom"])
	c.ana.canto_mascota("canto_verde", 1, ["bea"])
	await _espera()
	var q := _oido("bea", "canto")
	ok(q.size() == 2 and q[0].cura == 5 and q[0].limpia == false and q[1].cura == 1, "a Bea, que va en su grupo, le llega el canto %s" % str(q))
	ok(_oido("tom", "canto").is_empty(), "a Tom no")
	c.ana.mascota_estado = {}
	_mueve("ana")
	await _espera()
	ok(not _visto("tom", "ana").has("pt"), "si la guarda, dejan de verla")
	c.ana.salir_mundo()
	await _espera(0.6)
	oyo.ana.clear()
	c.ana.mascotas = {"tiene": [], "elegida": ""}
	ok(await c.ana.unirse_mundo() == "", "Ana sale y vuelve a entrar")
	await _espera()
	ok(c.ana.mascotas == {"tiene": ["lumisan", "zarpamiel"], "elegida": "lumisan"}, "y sigue teniendo las suyas y la que llevaba")
	print("RED MASCOTAS OK" if fallos == 0 else "RED MASCOTAS: %d fallos" % fallos)
	get_tree().quit(0 if fallos == 0 else 1)
