extends Node
## Equilibrio de las clases (27 dic 2026): el ajuste de cada una, las curas con casteo, la pasiva del Clérigo y el tope de 2 s sin control, también
## entre jugadores. Los números salen de juego/datos/habilidades.json (reglas → equilibrio y cada habilidad).
##
## godot --headless --path . res://pruebas/equilibrio.tscn

const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Lanzador := preload("res://juego3d/habilidades/lanzador.gd")

var fallos := 0


class Rival extends Node3D:            # hace de otro jugador en esta pantalla
	var ko := false
	var vida := 1000.0
	func es_jugador_red() -> bool: return false
	func recibir_golpe(_d: int) -> void: pass


class Monstruo extends Node3D:
	var ko := false
	var vida := 1000.0
	func recibir_golpe(_d: int) -> void: pass


class EstadosReloj extends Estados:
	static var reloj := 100.0
	func _ahora() -> float: return reloj


func ok(si: bool, que: String) -> void:
	if not si: fallos += 1
	print("  %s %s" % ["bien " if si else "FALLA", que])


func _jugador(raza: String, rangos := {}) -> CharacterBody3D:
	var p := Progresion.nueva(raza, {"nivel": 40, "rangos": {}, "puntos_habilidad": 40})
	for id in rangos: p.rangos[id] = rangos[id]
	p._poner_pasivas()
	var a := Actor.instantiate()
	add_child(a)
	a.poner_raza(raza)
	a.progreso = p
	var lz := Lanzador.new()
	lz.jugador = a
	lz.progreso = p
	a.lanzador = lz
	a.add_child(lz)
	return a


func _ready() -> void:
	seed(3)
	print("Ajuste de cada clase")
	for z in Progresion.datos()["razas"]:
		var p := Progresion.nueva(("gato_" if z["bando"] == "gatos" else "perro_") + str(z["id"]), {"nivel": 40})
		var con := p.valores()
		var recibe := p.danio_tras_defensa(1000)
		var suyo: Dictionary = Progresion.datos()["reglas"]["equilibrio"]["clases"][p.clase()]
		var era := suyo.duplicate()
		suyo["danio"] = 0
		suyo["recibe"] = 0
		var sin_nada := p.valores()
		var antes := p.danio_tras_defensa(1000)
		suyo.merge(era, true)
		var d := 1.0 + float(era["danio"]) / 100.0
		ok(absf(con["poder"] - sin_nada["poder"] * d) <= 1.3 and absf(con["ataque_max"] - sin_nada["ataque_max"] * d) <= 1.3 and absf(recibe - antes * (1.0 + float(era["recibe"]) / 100.0)) <= 1.0,
				"%s: hace %+d%% y recibe %+d%%" % [p.clase(), int(era["danio"]), int(era["recibe"])])
	await _curas()
	_aguante()
	print("EQUILIBRIO OK" if fallos == 0 else "EQUILIBRIO CON %d FALLAS" % fallos)
	get_tree().quit(0 if fallos == 0 else 1)


func _curas() -> void:
	print("Curas")
	for caso in [["gato_angora", "angora__luz_curativa", 1.1], ["gato_angora", "angora__oracion", 1.1], ["perro_golden_retriever", "golden_retriever__toque_sanador", 1.0]]:
		var a := _jugador(caso[0], {caso[1]: 1})
		var p: Progresion = a.progreso
		p.activas = [caso[1], "", "", ""]
		var mec: Dictionary = p.habilidad(caso[1])["mecanica"]
		await get_tree().process_frame
		a.vida = 100.0
		a.lanzador.mana = 900.0
		a.lanzador.lanzar_slot(0)
		ok(a.lanzador.casteando() and is_equal_approx(a.lanzador.casteo_estado()[1], p.tiempo_casteo(float(mec["casteo"]))) and a.vida < 101.0,
				"%s se castea %.2f s con su Destreza y no cura antes" % [p.habilidad(caso[1])["nombre"], p.tiempo_casteo(float(mec["casteo"]))])
		a.velocity = Vector3(3, 0, 0)
		a.lanzador._seguir_casteo()
		a.velocity = Vector3.ZERO
		ok(not a.lanzador.casteando() and a.vida < 101.0 and a.lanzador.enfriamientos.is_empty(), "si se mueve se corta, sin curar ni gastar la espera")
		a.lanzador.lanzar_slot(0)
		a.lanzador._casteo["hasta"] = 0.0
		var antes: float = a.vida
		a.lanzador._seguir_casteo()
		for i in 20: await get_tree().process_frame
		var cura: float = a.vida - antes
		var espera: float = float(mec["cura"]) / 100.0 * a.vida_max() * float(caso[2])
		ok(absf(cura - espera) < 12.0, "cura %d (%d%% de su vida%s)" % [roundi(cura), int(mec["cura"]), " y 10% más por Pelaje sagrado" if caso[2] > 1.0 else ""])
		ok(is_equal_approx(a.lanzador.enfriamiento_total[caso[1]], float(p.habilidad(caso[1])["enfriamiento"])), "se recarga en %.1f s" % a.lanzador.enfriamiento_total[caso[1]])
		# a un aliado: lo que manda el servidor
		a.vida = 100.0
		a.lanzador.aplicar_apoyo(mec, 1.0, {"cu": 1.1})
		ok(absf(a.vida - 100.0 - float(mec["cura"]) / 100.0 * a.vida_max() * 1.1) < 2.0, "la de un Clérigo, a un aliado, también con su 10%")
		a.queue_free()
	var g := Progresion.nueva("perro_golden_retriever", {"nivel": 40})
	g.rangos = {"golden_retriever__toque_sanador": 1, "golden_retriever__manos_sanadoras": 5}
	ok(is_equal_approx(float(g.habilidad("golden_retriever__toque_sanador")["enfriamiento"]) + g.enfriamiento_extra("golden_retriever__toque_sanador"), 4.0), "Toque sanador con Manos sanadoras al máximo: cada 4 s")


func _estados(o: Node3D) -> EstadosReloj:
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = o
	o.add_child(e)
	return e


## Dos rivales se turnan para aturdirlo cada 0,5 s durante 20 s: cuánto pasa seguido sin control y cuánto queda libre.
func _aguante() -> void:
	print("Tope de control")
	for quien_es in ["yo, con los controles de otro jugador", "un rival en mi pantalla", "un monstruo"]:
		var o: Node3D = _jugador("gato_siames") if quien_es.begins_with("yo") else (Rival.new() if quien_es.begins_with("un rival") else Monstruo.new())
		if o.get_parent() == null: add_child(o)
		var otro := Rival.new()
		add_child(otro)
		var viejo := o.get_node_or_null("Estados")
		if viejo != null: viejo.free()
		var e := _estados(o)
		var racha := 0.0
		var peor := 0.0
		var libre := 0.0
		var libre_menor := 99.0
		for i in 400:
			EstadosReloj.reloj += 0.05
			if i % 10 == 0:
				Estados.desde_red = quien_es.begins_with("yo")
				e.aplicar(["aturdido", "congelado", "derribado"][(i / 10) % 3], 1.5, 0.0, Vector3.ZERO, otro)
				Estados.desde_red = false
			e._cerrar_racha()
			if Estados.CONTROL_TOTAL.any(func(t: String) -> bool: return e.tiene(t)):
				if libre > 0.0 and i > 60: libre_menor = minf(libre_menor, libre)
				libre = 0.0
				racha += 0.05
				peor = maxf(peor, racha)
			else:
				racha = 0.0
				libre += 0.05
		if quien_es == "un monstruo":
			ok(peor > 15.0, "un monstruo no tiene ese tope (%.1f s seguidos)" % peor)
		else:
			ok(peor <= 2.06 and peor > 1.5 and libre_menor >= 2.9, "%s: lo más, %.2f s seguidos sin control, y después al menos %.2f s firme" % [quien_es, peor, libre_menor])
		o.queue_free()
		otro.queue_free()
