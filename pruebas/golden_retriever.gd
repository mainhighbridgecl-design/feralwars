extends "res://pruebas/maine_coon.gd"
## El Golden Retriever: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## CLASE=guardian o rastreador lo pone de esa clase, y MODO=pistolas o rifle, con esa arma. Acá se prende solo; en el juego lo prende sacarlo de Vivo.apagadas
## (juego3d/jugador/personaje_vivo.gd). LUCE=/carpeta TOMAS="totem_de_vida:0.4:35:12:6,...": la habilidad entera, con sus efectos (habilidad : segundo : giro : altura : distancia).

const HABS := {
	"": ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu", "espiritu_del_rio", "lluvia_sanadora", "ola", "torrente", "tormenta_del_espiritu",
		"raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"],
	"guardian": ["estocada", "barrido", "lanzazo_largo", "lanza_arrojadiza", "lanza_del_guardian", "cubrir_aliado", "muro_de_escudos", "embate_de_escudo", "fortin", "bandera_del_bando",
		"silbato", "persecucion", "esposas", "redada", "orden_de_arresto"],
	"rastreador": ["virote_certero", "rafaga", "disparo_doble", "virote_perforante", "disparo_de_caceria", "cepo", "red", "boleadora", "trampa_de_humo", "campo_minado", "marcar_presa",
		"aullido_de_caceria", "mordisco", "persecucion_salvaje", "jauria"]}
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")


func _init() -> void:
	raza = "perro_golden_retriever"
	bando = "perros"
	amigo_ = "perro_beagle"
	se_llama = "Golden Retriever"
	clase_ = OS.get_environment("CLASE")
	modo_ = OS.get_environment("MODO")
	marco_ = [Vector2i(1272, 1532), 2.62, Vector3(0.0, 1.10, 0.0), -0.12]
	habs = HABS.get(clase_, [])
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_sacude", "Pato" if clase_ == "rastreador" else "Perdidas", "Mariposa", "Se_estira"]


func _ready() -> void:
	Vivo.apagadas = Vivo.apagadas.filter(func(r: String) -> bool: return r != raza)
	if OS.get_environment("PANTALLA") != "":                # PANTALLA=/foto.png [OJOS=2]: la pantalla de personalizar con él, a 1920x1080
		var p := await _pantalla([0, 0, 0, 0, 0, 0, 0, 0, int(OS.get_environment("OJOS"))])
		await get_tree().create_timer(6.4).timeout            # primero saluda de cuerpo entero y después la cámara se acerca
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OS.get_environment("PANTALLA"))
		p.queue_free()
		get_tree().quit()
		return
	await super()
	if OS.get_environment("LUCE") != "":
		await _luce(OS.get_environment("LUCE"), OS.get_environment("TOMAS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("LUCE") != "" or super()


## Cada habilidad lanzada de verdad, contra el muñeco, y una foto en el segundo pedido.
func _luce(carpeta: String, tomas: String) -> void:
	muneco.colocar(Vector2i(0, 3))
	muneco.global_position = Vector3(0, 0, float(OS.get_environment("LEJOS")) if OS.get_environment("LEJOS") != "" else 3.4)      # LEJOS=1.8: a mano
	actor.poner_equipo(ropa(OS.get_environment("ROPA") if OS.get_environment("ROPA") != "" else "S"))
	await _espera(0.3)
	var n := 0
	for t in tomas.split(","):
		var d := t.strip_edges().split(":")
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		await _quieto(0.8)
		_mirar(Vector3(0, float(d[5]) if d.size() > 5 else 1.0, float(d[6]) if d.size() > 6 else 1.2), deg_to_rad(float(d[2])), deg_to_rad(float(d[3])), float(d[4]))
		_lanzar(d[0])
		var t0 := 0.0
		for seg in d[1].split("+"):                            # 0.2+0.5+0.9: varias fotos de la misma
			while t0 < float(seg) - 0.001:
				await get_tree().process_frame
				t0 += get_process_delta_time()
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%02d_%s_%s.jpg" % [carpeta, n, d[0], seg], 0.92)
			n += 1
		print("lista ", t)
		await _espera(3.5)


func _pantalla(tonos: Array) -> Control:
	var capa_ := CanvasLayer.new()
	add_child(capa_)
	var p := Personalizar.new()
	p.abrir(capa_, raza, sexo, {"ojos": 0, "boca": 0, "tonos": tonos})
	await _espera(0.3)
	return p


func _propias() -> void:
	await _ojos()
	if clase_ == "rastreador":
		await _armas()


func _a_la_vista(v: Vivo, empieza: String) -> Array:
	var out := []
	for k: String in v._mallas[v._nivel]:
		if k.begins_with(empieza) and (v._mallas[v._nivel][k] as MeshInstance3D).visible:
			out.append(k)
	return out


## Las tres armas del Rastreador: cada habilidad trae la suya, y con las pistolas anda con las manos libres.
func _armas() -> void:
	print("las tres armas:")
	await _quieto(1.0)
	var v: Vivo = actor.vivo
	for q in [["virote_certero", "arma_rastreador", ""], ["cepo", "arma_rastreador_pistolas", "pistolas"], ["mordisco", "arma_rastreador_rifle", "rifle"]]:
		_lanzar(q[0])
		await _espera(0.25)
		_ok(v == actor.vivo and _a_la_vista(v, "arma_") == [q[1]] and v._modo == q[2], "%s: saca %s" % [q[0], str(_a_la_vista(v, "arma_"))])
		await _espera(1.5)
		_ok(v._info["Guardia"]["anim"] == ("Guardia_p" if q[2] == "pistolas" else "Guardia_r") and v._clip == "Guardia", "y queda en guardia con ella (%s)" % v._info["Guardia"]["anim"])
		await _quieto(1.2)
		_ok(v._info[v._clip]["anim"] == ("Libre" if q[2] == "pistolas" else "Idle_r"), "tranquilo: %s" % v._info[v._clip]["anim"])
		for m in ["", "D", "I"] if q[2] == "pistolas" else [""]:
			var b: Vector3 = v.boca(m) if m != "" else v.punta_arma()
			_ok(b.distance_to(v.global_position + Vector3(0, 1.0, 0)) < 2.2, "la boca del cañón está con él (%s)" % str(b.snappedf(0.01)))


func _ojos_de() -> Array:
	return ["Globo", "Cachorro", "Luna", "Eclipse", "Brillo de sol", "Botón clásico"]


## Los seis ojos para elegir (herramientas/ojos_al_juego.py): cada uno con su malla. Parte con los Globo, los de botón grandes.
func _ojos() -> void:
	print("los ojos:")
	var hay: Array = Vivo.tonos(raza, sexo).get("mirada", [])
	_ok(hay.map(func(o: Dictionary) -> String: return o["n"]) == _ojos_de(), "hay seis para elegir y siempre en el mismo orden: el servidor guarda el número")
	var donde := Node3D.new()
	add_child(donde)
	var bien := true
	for k in hay.size():
		var uno := Node3D.new()
		donde.add_child(uno)
		uno.position = Vector3(3.0 * k, 0, -8)
		var v: Vivo = Vivo.de(Razas.cargar_modelos_equipo(raza, uno, {}, null, sexo, {"ojos": 0, "boca": 0, "tonos": [0, 0, 0, 0, 0, 0, 0, 0, k]}))
		await _espera(0.1)
		v.process_mode = Node.PROCESS_MODE_DISABLED
		for nivel in 3:
			v._poner_nivel(nivel)
			bien = bien and _a_la_vista(v, "ojos_") == [hay[k]["v"][0]]
	_ok(bien, "cada uno muestra su par y ninguno más, de cerca y de lejos")
	donde.queue_free()
	await _espera(0.3)
