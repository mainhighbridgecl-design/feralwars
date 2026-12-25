extends Node
## Personalizar al personaje al crearlo (juego3d/escenas/personalizar.gd) y que esos colores lleguen a todos lados: la pantalla, el personaje creado, el jugador en el
## mundo y los demás jugadores. Lo del servidor se prueba aparte: python3 pruebas/lua.py guardado
## Sin mirar: PRUEBA=1. Mirando, con F6: abre la pantalla sola para jugar con ella.

const Razas := preload("res://juego3d/jugador/razas.gd")
const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const RAZA := "gato_maine_coon"

var bien := true


func revisar(si: bool, que: String) -> void:
	print(("  OK   " if si else "  FALLA ") + que)
	bien = bien and si


func espera(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## Los valores que el personaje le pasó al material de su pelo (null si todavía no le ha pasado ninguno).
func _puesto(v: Node, que: String):
	return (v._con_pelo[0] as ShaderMaterial).get_shader_parameter(que)


func _ready() -> void:
	seed(5)
	var entrada: Control = load("res://juego3d/escenas/entrada.tscn").instantiate()
	add_child(entrada)
	await espera(3)
	entrada.caja_cuenta.visible = false
	entrada.abrir_creador()
	await espera(2)
	if OS.get_environment("PRUEBA") != "1":
		entrada.abrir_personalizar()
		return

	print("1) Qué se puede elegir")
	var hay := Vivo.tonos(RAZA, "macho")
	revisar(Vivo.RASGOS == ["pelaje", "raya", "dibujo", "ojo"] and hay.size() >= 4, "pelaje, color y modelo de las rayas, y color de ojos")
	var completas := true
	var repetidos := {}
	for q in {"pelaje": 13, "raya": 3, "ojo": 6}:
		for o in hay[q]:
			completas = completas and (o["c"] as Array).size() == {"pelaje": 13, "raya": 3, "ojo": 6}[q] and str(o["n"]) != ""
			repetidos[q + str(o["n"])] = int(repetidos.get(q + str(o["n"]), 0)) + 1
	revisar(completas and repetidos.values().max() == 1, "%d pelajes, %d rayas, %d modelos y %d ojos, cada uno con sus colores y su nombre" % [hay["pelaje"].size(), hay["raya"].size(), hay["dibujo"].size(), hay["ojo"].size()])
	var cabe := true
	for q in Vivo.RASGOS:
		cabe = cabe and (hay[q] as Array).size() <= Razas.TONOS_MAX + 1
	revisar(cabe and (hay["dibujo"] as Array).size() <= 16, "caben en lo que guarda el servidor y en lo que trae el modelo")
	revisar(Vivo.tonos(RAZA, "hembra").is_empty() and Vivo.tonos("gato_siames", "macho").is_empty(), "las razas que siguen de cubitos todavía no se personalizan")

	print("2) Lo que llega de afuera")
	revisar(Razas.cara_de({})["tonos"] == [0, 0, 0, 0] and Razas.cara_de(null)["tonos"] == [0, 0, 0, 0], "sin datos (los personajes de antes), los de siempre")
	revisar(Razas.tonos_de([3.0, -1, 900, "x", 7]) == [3, 0, 0, 0], "números raros cuentan como 0")
	revisar(Razas.tonos_de("hola") == [0, 0, 0, 0] and Razas.tonos_de([5]) == [5, 0, 0, 0], "y si falta alguno también")

	print("3) La pantalla")
	revisar(entrada._boton_personalizar.visible, "el botón está para el Maine Coon")
	entrada.elegir_sexo("hembra")
	revisar(not entrada._boton_personalizar.visible and entrada._cara()["tonos"] == [0, 0, 0, 0], "y no para la que no se personaliza")
	entrada.abrir_personalizar()
	await espera(2)
	revisar(not _abierta(entrada), "ni se abre tocando la foto")
	entrada.elegir_sexo("macho")
	entrada.abrir_personalizar()
	await espera(4)
	var p := _abierta(entrada)
	revisar(p != null and p.vivo != null, "se abre con el gato vivo")
	revisar(_puesto(p.vivo, "pintado") == false, "empieza como el de siempre, sin pintar encima")
	revisar(p.vivo.equipo.is_empty(), "sin nada puesto")
	var suma := 0
	for i in 4:
		p._elegir_pestana(i)
		await espera(1)
		var lista: Array = hay[Vivo.RASGOS[i]]
		revisar(p._grilla.get_child_count() == lista.size(), "%s: %d opciones" % [p.TITULOS[i], lista.size()])
		for k in lista.size():
			(p._grilla.get_child(k) as Button).pressed.emit()
			await espera(1)
			suma += 1 if p.tonos[i] == k and p._cual.text == str(lista[k]["n"]) and p._grilla.get_child(k).elegida else 0
			if i == 2:
				suma += 0 if _puesto(p.vivo, "dibujo") == k or (k == 0 and p.tonos == [p.tonos[0], p.tonos[1], 0, p.tonos[3]]) else -100
	revisar(suma == hay["pelaje"].size() + hay["raya"].size() + hay["dibujo"].size() + hay["ojo"].size(), "cada una se elige al tocarla y el gato cambia")
	var fuera := 0
	var placa := Rect2(Vector2.ZERO, p.TAM)
	for i in 4:
		p._elegir_pestana(i)
		for m in p._grilla.get_children():
			fuera += 0 if placa.grow(-20).encloses(Rect2(p.DERECHA.position + m.position, m.size)) else 1
			fuera += 0 if m.size.x >= 120 and m.size.y >= 120 else 1
	revisar(fuera == 0, "todas caben y son grandes para el dedo")
	p._el_de_siempre()
	revisar(p.tonos == [0, 0, 0, 0] and _puesto(p.vivo, "pintado") == false, "«El de siempre» vuelve al de siempre")
	var perdidos := 0
	var distintos := {}
	for i in 300:
		p._al_azar()
		perdidos += 1 if p._se_pierde() else 0
		distintos[str(p.tonos)] = true
	revisar(perdidos == 0 and distintos.size() > 250, "«Al azar»: %d distintos de 300 y ninguno con las rayas iguales al pelaje" % distintos.size())
	p.elegir(0, 5)
	p.elegir(1, 1)
	p.elegir(2, 5)
	p.elegir(3, 8)
	p._elegir_pestana(2)                                    # se cierra mientras saca las fotos chicas: no tiene que reclamar
	p._terminar()
	await espera(40)
	revisar(_abierta(entrada) == null, "«Listo» la cierra")
	revisar(entrada.tonos == [5, 1, 5, 8] and entrada._cara()["tonos"] == [5, 1, 5, 8], "y la creación se queda con lo elegido")
	entrada.abrir_personalizar()
	await espera(3)
	revisar(_abierta(entrada).tonos == [5, 1, 5, 8], "al volver a abrirla sigue como quedó")
	_abierta(entrada)._terminar()
	await espera(20)
	entrada.elegir_sexo("hembra")
	revisar(entrada._cara()["tonos"] == [0, 0, 0, 0], "a la que no se personaliza no se le mandan colores")
	entrada.elegir_sexo("macho")
	revisar(entrada._cara()["tonos"] == [5, 1, 5, 8], "y al volver al Maine Coon siguen ahí")

	print("4) En el juego")
	var guardado = JSON.parse_string(JSON.stringify({"bando": "gatos", "raza": RAZA, "tonos": entrada._cara()["tonos"]}))
	revisar(Razas.cara_de(guardado)["tonos"] == [5, 1, 5, 8], "se guardan y se vuelven a leer igual")
	var jug: Node3D = load("res://juego3d/jugador/jugador3d.tscn").instantiate()
	add_child(jug)
	jug.poner_raza(RAZA, "macho", Razas.cara_de(guardado))
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true and _puesto(jug.vivo, "dibujo") == 5, "el jugador sale con sus colores")
	jug.poner_equipo({"casco": "epico", "armadura": "epico", "pantalones": "epico", "zapatos": "epico", "arma": "epico"})
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true and _puesto(jug.vivo, "dibujo") == 5, "y los conserva al ponerse equipo")
	jug.poner_equipo({})
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true, "y al sacárselo")
	var capa := Control.new()
	add_child(capa)
	var otros := []
	for d in [{"id": "a", "nombre": "Leoncio", "tonos": [5.0, 1.0, 5.0, 8.0]}, {"id": "b", "nombre": "Antiguo"}]:
		d.merge({"bando": "gatos", "raza": RAZA, "sexo": "macho", "ojos": 0, "boca": 0, "x": 3.0, "y": 0.0, "z": 0.0, "a": 0.0, "m": false, "vida": 100, "vm": 100, "ko": false, "eq": {}})
		var r = Remoto.new()
		add_child(r)
		r.iniciar(d, "gatos", capa)
		otros.append(r)
	await espera(3)
	revisar(_puesto(otros[0].vivo, "pintado") == true and _puesto(otros[0].vivo, "dibujo") == 5, "los demás lo ven con sus colores")
	revisar(_puesto(otros[1].vivo, "pintado") == false, "y a los de antes, naranjos como siempre")
	var iguales := true
	for k in (_puesto(jug.vivo, "paleta") as Array).size() if _puesto(jug.vivo, "paleta") is Array else 0:
		iguales = iguales and _puesto(jug.vivo, "paleta")[k] == _puesto(otros[0].vivo, "paleta")[k]
	revisar(iguales, "con los mismos colores exactos que ve su dueño")
	print("PERSONALIZAR OK" if bien else "PERSONALIZAR CON FALLAS")
	get_tree().quit(0 if bien else 1)


func _abierta(entrada: Node) -> Control:
	for h in entrada.get_children():
		if h.get_script() == entrada.Personalizar and not h.is_queued_for_deletion():
			return h
	return null
