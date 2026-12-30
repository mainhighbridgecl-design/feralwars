extends "res://pruebas/maine_coon.gd"
## El Angora: la misma prueba que el Maine Coon (teclas, PRUEBA=1, FOTOS, POSES y RETRATO, en pruebas/maine_coon.gd), con él puesto.
## CLASE=mago o arquero lo pone de esa clase. Acá se prende solo; en el juego lo prende sacarlo de Vivo.apagadas (juego3d/jugador/personaje_vivo.gd).
## LUCE=/carpeta TOMAS="santuario:1.2:35:12:8,...": la habilidad entera, con sus efectos (habilidad : segundos, con + : giro : altura : distancia [: alto de la mira : adelante]).
## AMIGOS=1: con dos amigos cerca, para ver los milagros que son para otro. El que se levanta de Renacer está caído.

const HABS := {
	"": ["luz_curativa", "circulo_de_luz", "bendicion", "oracion", "renacer", "escudo_de_luz", "purificar", "luz_cegadora", "barrera_sagrada", "santuario",
		"rayo_sagrado", "martillo_de_luz", "chispas_santas", "estrella_fugaz", "juicio"],
	"mago": ["bola_de_fuego", "muro_de_llamas", "dardo_de_fuego", "columna_de_fuego", "meteoro", "lanza_de_hielo", "nova_helada", "fragmentos_de_hielo", "prision_de_hielo", "ventisca",
		"chispa", "teletransporte", "descarga", "campo_estatico", "tormenta_electrica"],
	"arquero": ["disparo_cargado", "flecha_perforante", "tiro_rapido", "flecha_explosiva", "ojo_del_halcon", "flecha_multiple", "salto_atras", "disparo_de_retirada", "tormenta_de_flechas",
		"lluvia_de_flechas", "flecha_de_enredadera", "trampa_de_espinas", "flecha_de_savia", "enjambre_de_escarabajos", "halcon_companero"]}


func _init() -> void:
	raza = "gato_angora"
	amigo_ = "gato_esfinge"
	se_llama = "Angora"
	clase_ = OS.get_environment("CLASE")
	porte_ = 1.1
	marco_ = [Vector2i(1160, 1532), 2.72 if clase_ != "arquero" else 2.55, Vector3(0.04, 1.16 if clase_ != "arquero" else 1.08, 0.0), -0.10]
	habs = HABS[clase_]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", {"": "Reza", "mago": "Pez_m", "arquero": "Halcon_a"}[clase_], "Pluma", "Se_estira"]


func _ready() -> void:
	await super()
	if OS.get_environment("LUCE") != "":
		await _luce(OS.get_environment("LUCE"), OS.get_environment("TOMAS"))
		get_tree().quit()


## Un perro herido y otro caído, a los lados: para ver los milagros que son para otro.
func _amigos() -> void:
	muneco.global_position = Vector3(0, 0, 8.0)
	for i in 2:
		var a := Remoto.new()
		arena.add_child(a)
		a.iniciar({"id": "a%d" % i, "nombre": ["Nieve", "Pelusa"][i], "raza": ["gato_esfinge", "gato_maine_coon"][i], "sexo": "macho", "bando": bando, "nivel": 12, "x": [-1.9, 1.7][i], "y": 0.0, "z": [2.0, 2.5][i], "a": PI,
				"vida": [60, 0][i], "vm": 200, "eq": ropa("S"), "g": 0, "ko": i == 1}, bando, control)
	await _espera(1.0)


## SOL=40: de dónde viene el sol, en grados (0 = de frente), para verle la cara con luz.
func _luz() -> void:
	super()
	if OS.get_environment("SOL") != "":
		sol.rotation.y = deg_to_rad(float(OS.get_environment("SOL")))


func _automatico() -> bool:
	return OS.get_environment("LUCE") != "" or super()


## Cada habilidad lanzada de verdad, contra el muñeco, y una foto en el segundo pedido.
func _luce(carpeta: String, tomas: String) -> void:
	muneco.colocar(Vector2i(0, 3))
	muneco.global_position = Vector3(0, 0, 3.4)
	actor.poner_equipo(ropa(OS.get_environment("ROPA") if OS.get_environment("ROPA") != "" else "S"))
	await _espera(0.3)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	if OS.get_environment("AMIGOS") != "":
		await _amigos()
	var n := 0
	for t in tomas.split(","):
		var d := t.strip_edges().split(":")
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		await _quieto(0.8)
		_mirar(Vector3(0, float(d[5]) if d.size() > 5 else 1.0, float(d[6]) if d.size() > 6 else 1.2), deg_to_rad(float(d[2])), deg_to_rad(float(d[3])), float(d[4]))
		var id: String = actor.progreso.casa() + "__" + d[0]
		var mec: Dictionary = actor.progreso.habilidad(id)["mecanica"]
		var casteo := float(mec.get("casteo", 0.0))
		var t0 := 0.0
		var falta := casteo
		if casteo > 0.0:
			lanza.mostrar_carga(actor, id, mec, casteo)
		else:
			_lanzar(d[0])
		for seg in d[1].split("+"):                            # 0.2+0.5+0.9: varias fotos de la misma
			while t0 < float(seg) - 0.001:
				await get_tree().process_frame
				t0 += get_process_delta_time()
				if falta > 0.0 and t0 >= falta:
					falta = 0.0
					_lanzar(d[0])
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%02d_%s_%s.jpg" % [carpeta, n, d[0], seg], 0.92)
			n += 1
		print("lista ", t)
		await _espera(3.5)


func _comprobar() -> void:
	await _su_ropa()
	await super()


## Cada clase lleva su ropa, su arma y ninguna malla de otra; sin nada puesto, puro pelo; y de legendario le salen las alas.
func _su_ropa() -> void:
	print("su ropa:")
	await _espera(0.3)
	var hay: Array = actor.vivo._mallas[0].keys()
	var mal := hay.filter(func(k: String) -> bool: return k != "cuerpo" and ((clase_ != "" and not clase_ in k) or ["mago", "arquero"].any(func(o: String) -> bool: return o != clase_ and o in k)))
	_ok(mal.is_empty() and Vivo.RANURAS.all(func(r: String) -> bool: return hay.any(func(k: String) -> bool: return k.begins_with(r))), "vestido de superior lleva lo de su clase y nada más %s %s" % [hay, mal])
	actor.poner_equipo({})
	await _espera(0.2)
	hay = actor.vivo._mallas[0].keys()
	_ok("sin_armadura_ni_pantalones" in hay and hay.all(func(k: String) -> bool: return k == "cuerpo" or k.begins_with("sin_")), "sin nada puesto, puro pelo %s" % str(hay))
	for t in ["N", "E", "L", "S"]:
		actor.poner_equipo(ropa(t))
		await _espera(0.2)
		hay = actor.vivo._mallas[0].keys().filter(func(k: String) -> bool: return k.ends_with("_epico") or k.ends_with("_legendario"))
		_ok(hay.size() >= 2 if t in ["E", "L"] else hay.is_empty(), "de %s se le suma %s" % [LETRA[t], str(hay)])
