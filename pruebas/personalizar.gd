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


## Las mallas de rasgos (cicatriz, oreja, trenzas, ojos) que se le ven de cerca, ordenadas.
func _formas(v: Node) -> Array:
	var out := []
	v._poner_nivel(0)
	for k: String in v._mallas[0]:
		if (k.begins_with("var_") or k.begins_with("ojos_") or k.begins_with("cicatriz_") or k in ["sin_armadura_cic", "sin_armadura_lisa"]) and (v._mallas[0][k] as MeshInstance3D).visible:
			out.append(k)
	out.sort()
	return out


const CERO := [0, 0, 0, 0, 0, 0, 0, 0, 0]
const ELEGIDO := [5, 1, 5, 8, 2, 4, 3, 1, 1]          # gris, rayas café, mapache, un ojo de cada color, patas negras, nariz ladrillo, sin marcas, dos trenzas y los ojos Gatito
const DE_SIEMPRE := ["ojos_siempre", "sin_armadura_cic", "var_cicatriz", "var_mordida"]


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
	revisar(Vivo.RASGOS.slice(0, 4) == ["pelaje", "raya", "dibujo", "ojo"], "los cuatro primeros rasgos siguen en su lugar: es lo que ya guardó el servidor")
	revisar(Vivo.RASGOS.all(func(r: String) -> bool: return hay.has(r)) and Vivo.RASGOS.size() == CERO.size(), "y se suman pecho y patas, nariz, marcas, melena y modelo de los ojos")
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
	revisar(cabe and Vivo.RASGOS.size() <= 16 and (hay["dibujo"] as Array).size() <= 9, "caben en lo que guarda el servidor y en lo que trae el modelo")
	var zonas_bien := true
	for o in hay["claro"]:
		zonas_bien = zonas_bien and (o["z"] as Array).size() == 3 and (o["z"] as Array).all(func(n) -> bool: return int(n) >= 0 and int(n) <= 4)
	for o in hay["nariz"].slice(1):
		zonas_bien = zonas_bien and (o["c"] as Array).size() == 3
	revisar(zonas_bien and (hay["negro"] as Array).size() == 4, "%d formas de pecho y patas, y %d narices" % [hay["claro"].size(), hay["nariz"].size()])
	revisar((hay["melena"] as Array).size() == 4 and str(hay["melena"][0]["n"]) == "Suelta" and not str(hay["melena"]).to_lower().contains("cort"), "la melena, suelta o con trenzas; nunca corta")
	var ella := Vivo.tonos(RAZA, "hembra")
	revisar(ella.keys().size() == 2 and ella["mirada"].map(func(o: Dictionary) -> String: return o["n"]) == hay["mirada"].map(func(o: Dictionary) -> String: return o["n"]) and ella["ojo"] == hay["ojo"], "la hembra elige sus ojos: los mismos modelos y colores que él, en el mismo orden")
	revisar(hay["mirada"][0]["v"] == ["ojos_siempre"] and hay["mirada"][0].size() == 2 and hay["mirada"].map(func(o: Dictionary) -> String: return o["n"]) == ["Los de siempre", "Gatito", "Gota", "Luna", "Eclipse", "Canica"], "seis modelos de ojos, siempre en el mismo orden (es el número que se guarda); el primero, el de siempre, sin nada distinto")
	var sin_ojos := true
	for r: String in Razas.BANDOS["gatos"] + Razas.BANDOS["perros"]:
		if r != RAZA:
			for s in ["macho", "hembra"]:                  # con modelo nuevo, los de su raza; de cubitos, ninguno
				var suyos := Vivo.tonos(r, s)
				sin_ojos = sin_ojos and (suyos.get("mirada", []) != hay["mirada"] if Vivo.tiene(r, s) else suyos.is_empty())
	revisar(sin_ojos, "nadie más ve los ojos del Maine Coon: las que siguen de cubitos todavía no eligen, y las demás tienen los suyos")

	print("2) Lo que llega de afuera")
	revisar(Razas.cara_de({})["tonos"] == CERO and Razas.cara_de(null)["tonos"] == CERO, "sin datos (los personajes de antes), los de siempre")
	revisar(Razas.tonos_de([3.0, -1, 900, "x", 7]) == [3, 0, 0, 0, 7, 0, 0, 0, 0], "números raros cuentan como 0")
	revisar(Razas.tonos_de("hola") == CERO and Razas.tonos_de([5]) == [5, 0, 0, 0, 0, 0, 0, 0, 0] and Razas.tonos_de([1, 2, 3, 4, 1, 1, 1, 1]) == [1, 2, 3, 4, 1, 1, 1, 1, 0], "y si falta alguno también (los que se crearon con cuatro rasgos, o antes de que se eligieran los ojos)")

	print("3) La pantalla")
	revisar(entrada._boton_personalizar.visible, "el botón está para el Maine Coon")
	entrada.elegir_sexo("hembra")
	revisar(entrada._boton_personalizar.visible and entrada._cara()["tonos"] == CERO, "y para ella también")
	entrada.elegir_sexo("macho")
	entrada.abrir_personalizar()
	await espera(4)
	var p := _abierta(entrada)
	revisar(p != null and p.vivo != null, "se abre con el gato vivo")
	revisar(_puesto(p.vivo, "pintado") == false, "empieza como el de siempre, sin pintar encima")
	revisar(p.vivo.equipo.is_empty(), "sin nada puesto")
	revisar(_formas(p.vivo) == DE_SIEMPRE, "con los ojos de siempre, su cicatriz, su oreja mordida y la melena suelta")
	revisar(p._p.size() == 9 and p._botones.size() == 8 and p._botones.filter(func(b: Button) -> bool: return b.text == "Ojos").size() == 1, "ocho pestañas para nueve rasgos: los dos de los ojos van juntos")
	p._botones[3].pressed.emit()
	await espera(1)
	revisar(p._p[p._pestana][0] == "mirada" and p._juntas.map(func(b: Button) -> String: return b.text) == ["Modelo", "Color"] and p._juntas[0].activa and p._botones[3].activa, "al tocar «Ojos» sale el modelo, con dos botones: Modelo y Color")
	p._juntas[1].pressed.emit()
	await espera(1)
	revisar(p._p[p._pestana][0] == "ojo" and p._juntas.size() == 2 and p._juntas[1].activa and not p._juntas[0].activa and p._botones[3].activa, "y con el otro se pasa al color")
	p._botones[3].pressed.emit()
	await espera(1)
	revisar(p._p[p._pestana][0] == "ojo", "tocar la pestaña de nuevo no cambia de botón")
	p._botones[0].pressed.emit()
	await espera(1)
	revisar(p._p[p._pestana][0] == "pelaje" and p._juntas.is_empty() and p._grilla.position == p.DERECHA.position, "en las demás no están")
	var suma := 0
	var total := 0
	for i in p._p.size():
		var rasgo: String = p._p[i][0]
		p._elegir_pestana(i)
		await espera(1)
		var lista: Array = hay[rasgo]
		total += lista.size()
		revisar(p._grilla.get_child_count() == lista.size() and p._que.text == p._p[i][2], "%s: %d opciones" % [p._p[i][1], lista.size()])
		for k in lista.size():
			(p._grilla.get_child(k) as Button).pressed.emit()
			await espera(1)
			var si: bool = p.tonos[Vivo.RASGOS.find(rasgo)] == k and p._cual.text == str(lista[k]["n"]) and p._grilla.get_child(k).elegida
			match rasgo:                                    # y el gato grande de verdad cambió
				"dibujo":
					si = si and _puesto(p.vivo, "dibujo") == k
				"claro":
					var z: Array = lista[k]["z"]
					si = si and _puesto(p.vivo, "zonas") == Vector4i(int(int(z[0]) > 0), int(int(z[1]) > 0), int(int(z[2]) > 0), 0)
				"nariz":
					si = si and _puesto(p.vivo, "zonas").w == (1 if k > 0 else 0)
				"marca", "melena", "mirada":
					var en: Dictionary = hay["mirada"][p.tonos[8]].get("en", {})
					var van: Array = ((hay["marca"][p.tonos[6]]["v"] as Array) + (hay["melena"][p.tonos[7]]["v"] as Array) + (hay["mirada"][p.tonos[8]]["v"] as Array)).map(func(m: String) -> String: return en.get(m, m))
					van.sort()
					si = si and _formas(p.vivo) == van
			suma += 1 if si else 0
	revisar(suma == total, "cada una se elige al tocarla y el gato cambia (%d de %d)" % [suma, total])
	var fuera := 0
	var placa := Rect2(Vector2.ZERO, p.TAM)
	for i in p._p.size():
		p._elegir_pestana(i)
		for b: Button in p._botones + p._juntas:
			fuera += 0 if b.size.y >= (64 if b in p._botones else 60) and b.size.x >= 170 and placa.grow(-20).encloses(Rect2(b.position, b.size)) else 1
		for m in p._grilla.get_children():
			fuera += 0 if placa.grow(-20).encloses(Rect2(p._grilla.position + m.position, m.size)) and m.position.y + m.size.y <= p._grilla.size.y + 0.5 else 1
			fuera += 0 if m.size.x >= 120 and m.size.y >= 120 else 1
	revisar(fuera == 0, "todas caben y son grandes para el dedo")
	p._el_de_siempre()
	revisar(p.tonos == CERO and _puesto(p.vivo, "pintado") == false and _formas(p.vivo) == DE_SIEMPRE, "«El de siempre» vuelve al de siempre")
	var perdidos := 0
	var distintos := {}
	for i in 300:
		p._al_azar()
		perdidos += 1 if p._se_pierde() else 0
		distintos[str(p.tonos)] = true
	revisar(perdidos == 0 and distintos.size() > 250, "«Al azar»: %d distintos de 300 y ninguno con las rayas iguales al pelaje" % distintos.size())
	for i in ELEGIDO.size():
		p.elegir(Vivo.RASGOS[i], ELEGIDO[i])
	p._elegir_pestana(2)                                    # se cierra mientras saca las fotos chicas: no tiene que reclamar
	p._terminar()
	await espera(40)
	revisar(_abierta(entrada) == null, "«Listo» la cierra")
	revisar(entrada.tonos == ELEGIDO and entrada._cara()["tonos"] == ELEGIDO, "y la creación se queda con lo elegido")
	entrada.abrir_personalizar()
	await espera(3)
	revisar(_abierta(entrada).tonos == ELEGIDO, "al volver a abrirla sigue como quedó")
	_abierta(entrada)._terminar()
	await espera(20)
	entrada.elegir_sexo("hembra")
	entrada.abrir_personalizar()
	await espera(4)
	p = _abierta(entrada)
	revisar(p != null and p._p.map(func(q: Array) -> String: return q[0]) == ["mirada", "ojo"] and p._botones.map(func(b: Button) -> String: return b.text) == ["Modelo", "Color"] and p._juntas.is_empty(), "la de ella trae dos pestañas: modelo y color de los ojos")
	var con_ella := 0
	for k in ella["mirada"].size():
		p.elegir("mirada", k)
		await espera(1)
		con_ella += 1 if _formas(p.vivo) == ella["mirada"][k]["v"] else 0
	p._elegir_pestana(1)
	for k in range(1, ella["ojo"].size()):
		p.elegir("ojo", k)
		await espera(1)
		var paleta = _puesto(p.vivo, "paleta")
		con_ella += 1 if _puesto(p.vivo, "pintado") == true and (paleta[16] as Vector3).distance_to(Vector3(ella["ojo"][k]["c"][0][0], ella["ojo"][k]["c"][0][1], ella["ojo"][k]["c"][0][2])) < 0.001 else 0
	revisar(con_ella == ella["mirada"].size() + ella["ojo"].size() - 1, "y cada una se le ve (%d)" % con_ella)
	p._al_azar()
	p._el_de_siempre()
	revisar(p.tonos == CERO and _formas(p.vivo) == ["ojos_siempre"] and _puesto(p.vivo, "pintado") == false, "«El de siempre» también")
	p.elegir("mirada", 1)
	p._terminar()
	await espera(20)
	revisar(entrada._cara()["tonos"] == [0, 0, 0, 0, 0, 0, 0, 0, 1], "y se queda con lo elegido")
	entrada.tonos = ELEGIDO.duplicate()
	entrada.elegir_sexo("macho")
	revisar(entrada._cara()["tonos"] == ELEGIDO, "y al volver a él siguen ahí")

	print("4) En el juego")
	var guardado = JSON.parse_string(JSON.stringify({"bando": "gatos", "raza": RAZA, "tonos": entrada._cara()["tonos"]}))
	revisar(Razas.cara_de(guardado)["tonos"] == ELEGIDO, "se guardan y se vuelven a leer igual")
	var jug: Node3D = load("res://juego3d/jugador/jugador3d.tscn").instantiate()
	add_child(jug)
	jug.poner_raza(RAZA, "macho", Razas.cara_de(guardado))
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true and _puesto(jug.vivo, "dibujo") == 5, "el jugador sale con sus colores")
	if Vivo.tiene(RAZA, "hembra"):                         # ella solo elige los ojos: lo demás no lo toma aunque venga guardado
		var con := {"tonos": [11, 7, 6, 0, 3, 5, 3, 3, 0]}
		jug.poner_raza(RAZA, "hembra", con)
		jug.poner_equipo({"casco": "epico", "armadura": "legendario", "arma": "superior"})
		await espera(3)
		revisar(jug.vivo != null and _puesto(jug.vivo, "pintado") != true, "la hembra sale con sus propios colores aunque traiga otros guardados")
		jug.poner_cara({"tonos": [1, 1, 1, 0, 1, 1, 1, 1, 1]})
		await espera(3)
		revisar(jug.vivo != null and _puesto(jug.vivo, "pintado") != true and _formas(jug.vivo) == ["ojos_cachorro"], "y si le cambian los ojos, solo cambian los ojos")
		jug.poner_equipo({})
		jug.poner_raza(RAZA, "macho", Razas.cara_de(guardado))
		await espera(2)
		revisar(_puesto(jug.vivo, "pintado") == true, "al volver al macho, vuelven los suyos")
	jug.poner_equipo({})
	await espera(2)
	revisar(_formas(jug.vivo) == ["ojos_cachorro", "sin_armadura_lisa", "var_sana", "var_trenzas"], "con sus trenzas, sus ojos y sin marcas")
	jug.poner_equipo({"casco": "epico", "armadura": "epico", "pantalones": "epico", "zapatos": "epico", "arma": "epico"})
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true and _puesto(jug.vivo, "dibujo") == 5, "y los conserva al ponerse equipo")
	revisar(_formas(jug.vivo) == ["ojos_cachorro", "var_sana", "var_trenzas"], "las trenzas y los ojos también; lo del costado lo tapa la armadura")
	jug.poner_equipo({})
	await espera(2)
	revisar(_puesto(jug.vivo, "pintado") == true, "y al sacárselo")
	var capa := Control.new()
	add_child(capa)
	var otros := []
	for d in [{"id": "a", "nombre": "Leoncio", "tonos": [5.0, 1.0, 5.0, 8.0, 2.0, 4.0, 3.0, 1.0, 1.0]}, {"id": "b", "nombre": "Antiguo"}]:
		d.merge({"bando": "gatos", "raza": RAZA, "sexo": "macho", "ojos": 0, "boca": 0, "x": 3.0, "y": 0.0, "z": 0.0, "a": 0.0, "m": false, "vida": 100, "vm": 100, "ko": false, "eq": {}})
		var r = Remoto.new()
		add_child(r)
		r.iniciar(d, "gatos", capa)
		otros.append(r)
	await espera(3)
	revisar(_puesto(otros[0].vivo, "pintado") == true and _puesto(otros[0].vivo, "dibujo") == 5, "los demás lo ven con sus colores")
	revisar(_formas(otros[0].vivo) == ["ojos_cachorro", "sin_armadura_lisa", "var_sana", "var_trenzas"], "y con sus ojos")
	revisar(_puesto(otros[1].vivo, "pintado") == false, "y a los de antes, naranjos como siempre")
	revisar(_formas(otros[1].vivo) == DE_SIEMPRE, "con los ojos de siempre")
	var iguales := true
	for k in (_puesto(jug.vivo, "paleta") as Array).size() if _puesto(jug.vivo, "paleta") is Array else 0:
		iguales = iguales and _puesto(jug.vivo, "paleta")[k] == _puesto(otros[0].vivo, "paleta")[k]
	revisar(iguales, "con los mismos colores exactos que ve su dueño")
	var nuevo: Dictionary = {"id": "b", "bando": "gatos", "raza": RAZA, "ojos": 0, "boca": 0, "tonos": [9.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.0, 2.0], "x": 3.0, "y": 0.0, "z": 0.0, "vida": 100, "vm": 100, "eq": {}}
	otros[1].actualizar(nuevo)
	await espera(2)
	revisar(otros[1].cara["tonos"] == [9, 0, 0, 0, 0, 0, 0, 2, 2] and _puesto(otros[1].vivo, "pintado") == true and _formas(otros[1].vivo) == ["cicatriz_gota", "ojos_gota", "sin_armadura_cic", "var_mordida", "var_trenza_atras"], "si otro se cambia el look en la peluquería, se lo ve cambiar")
	var el_mismo = otros[1].vivo
	otros[1].actualizar(nuevo.duplicate(true))
	await espera(2)
	revisar(otros[1].vivo == el_mismo, "y no se lo arma de nuevo si no cambió nada")
	print("PERSONALIZAR OK" if bien else "PERSONALIZAR CON FALLAS")
	get_tree().quit(0 if bien else 1)


func _abierta(entrada: Node) -> Control:
	for h in entrada.get_children():
		if h.get_script() == entrada.Personalizar and not h.is_queued_for_deletion():
			return h
	return null
