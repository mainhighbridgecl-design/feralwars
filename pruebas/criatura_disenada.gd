extends "res://pruebas/salamandra_malabarista.gd"
## Los monstruos que entraron con su diseño entero (juego3d/combate/criatura_disenada.gd). Cada uno tiene su escena, que solo dice quién es; acá está lo que
## se revisa en todos según lo que pida su tabla. Las mismas teclas que tecnicas.gd.
## Sin mirar: graba_godot.py corre pruebas/rata_granjera.tscn PRUEBA=1 [MUNDO=1] [SUYO=1 = solo lo suyo] [SOLO=ataque+ataque]


## Para salir de varios círculos seguidos no sirve ir derecho a un costado: va al lugar más cercano que ningún golpe toca.
func _afuera(a: Dictionary) -> Vector3:
	var varios := false
	for g in a["golpes"]:
		varios = varios or g.has("en") or g.has("equis") or g.has("huecos") or g.has("dentro")
	if not varios:
		return super(a)
	var p := actor.global_position
	var mejor := Vector3.ZERO
	var pasos := 99.0
	for k in 24:
		var d := Vector3.BACK.rotated(Vector3.UP, TAU * k / 24.0)
		for l in range(1, 14):
			var q := p + d * 0.35 * l
			if 0.35 * l < pasos and not _toca(a, q):
				pasos = 0.35 * l
				mejor = d
	_meta = p + mejor * pasos
	return mejor


var _meta := Vector3.INF


func _toca(a: Dictionary, donde: Vector3) -> bool:
	var falso := Node3D.new()
	arena.add_child(falso)
	falso.global_position = donde
	var si := false
	for g in a["golpes"]:
		if not g.has("si"):
			var h: Dictionary = g.duplicate()
			for m_ in ["r", "ancho", "hueco"]:                 # con un poco de margen: el jugador no es un punto
				if h.has(m_):
					h[m_] = float(h[m_]) + (0.25 if m_ != "hueco" else -4.0)
			si = si or kit._alcanza(h, falso)
	falso.free()
	return si


func _andar(d: Vector3) -> void:
	if _meta != Vector3.INF and d != Vector3.ZERO:
		var v := _meta - actor.global_position
		v.y = 0.0
		d = v.normalized() if v.length() > 0.12 else Vector3.ZERO
	super(d)


## Lo que dejó en el piso el ataque anterior no cuenta para el que sigue.
func _acomodar(d: float) -> void:
	super(d)
	for n in get_tree().get_nodes_in_group("charco_monstruo"):
		n.free()


## Los círculos repartidos: al que está quieto donde apuntó le tocan solo los que pasan por ahí.
func _nuevo_leon() -> void:
	super()
	if OS.get_environment("PRUEBA") == "" or _todos:
		return
	for id in tabla["ataques"]:
		var a: Dictionary = tabla["ataques"][id]
		var suma := 0.0
		for g in a["golpes"]:
			if not g.has("en") or Vector2(g["en"][0], g["en"][1]).length() < float(g["r"]):
				suma += float(g["mult"])
		a["total"] = suma


func _probar(id: String, esquiva := "", lejos := -1.0) -> Dictionary:
	_meta = Vector3.INF
	var r: Dictionary = await super(id, esquiva, lejos)
	_meta = Vector3.INF
	return r


## Parado a `grados` de su frente cuando ya apuntó.
func _al_costado(id: String, d: float, grados: float) -> Dictionary:
	var listo := [false]
	return await _con(id, Vector3(0, 0, d), func(_t: float) -> void:
		if kit._fijo and not listo[0]:
			listo[0] = true
			_pon(Vector3(sin(deg_to_rad(grados)), 0, cos(deg_to_rad(grados))) * d))


func _lo_suyo() -> void:
	print("lo que pide su tabla:")
	var r := {}
	for id in tabla["ataques"]:
		var a: Dictionary = tabla["ataques"][id]
		var g: Dictionary = a["golpes"][0]
		var cono := float(g.get("cono", a.get("cono", 360.0)))
		if cono < 360.0 and not g.has("mira"):
			var d := clampf(float(g["r"]) * 0.7, 1.2, 3.0)
			r = await _al_costado(id, d, cono * 0.5 - 12.0)
			if r.n == 0:
				r = await _al_costado(id, d, cono * 0.5 - 12.0)
			_ok(r.n > 0, "%s: adentro de su abanico (%d grados) le pega" % [id, cono])
			r = await _al_costado(id, d, cono * 0.5 + 14.0)
			_ok(r.n == 0, "%s: por fuera del abanico no llega (%d)" % [id, r.n])
		if g.has("mira"):
			for q in [[0.0, true], [PI, false]]:
				r = await _con(id, Vector3(0, 0, 2.6), func(_t: float) -> void:
					actor._angulo = PI + q[0])
				_ok((r.n > 0) == q[1], "%s: %s (%s)" % [id, "mirándolo, le hace efecto" if q[1] else "de espaldas, nada", ", ".join(r.estados)])
		if g.has("huecos"):
			for h in g["huecos"]:
				r = await _al_costado(id, clampf(float(g["r"]) * 0.7, 1.4, 3.4), float(h))
				_ok(r.n == 0, "%s: por el hueco de los %d grados no lo toca (%d)" % [id, h, r.n])
		if a.has("cura"):
			var v := [0.0]
			leon.vida = leon.vida_max * 0.5
			r = await _con(id, Vector3(0, 0, 3.0), func(_t: float) -> void:
				if v[0] == 0.0:
					leon.vida = leon.vida_max * 0.5
					kit._vida = leon.vida
					v[0] = leon.vida)
			_ok(absf((leon.vida - v[0]) / leon.vida_max - float(a["cura"]["parte"])) < 0.01, "%s: si termina se cura %.1f %%" % [id, 100.0 * (leon.vida - v[0]) / leon.vida_max])
			var golpes := [0]
			var de := float(a["cura"]["de"])
			r = await _con(id, Vector3(0, 0, 3.0), func(_t: float) -> void:
				if kit._nombre == id and kit._t > de + 0.1 + 0.35 * golpes[0] and golpes[0] < int(a["cura"]["corta_con"]):
					golpes[0] += 1
					leon.recibir_golpe(20))
			_ok(kit._nombre == "mareado", "%s: %d golpes se lo cortan (%s)" % [id, golpes[0], kit._nombre])
		if a.has("charco"):
			var c: Dictionary = a["charco"]
			var paso := [0]
			r = await _con(id, Vector3(0, 0, 3.0), func(_t: float) -> void:
				if kit._nombre == id and kit._fijo and paso[0] == 0:
					paso[0] = 1
					paso.append(kit._centro(a["golpes"][int(c["golpe"])]) if str(a["golpes"][int(c["golpe"])]["forma"]) == "zona" else leon.global_position + kit._dir * float(c.get("z", 0.0)))
					actor.colocar(_piso(leon.global_position - kit._dir * 4.5))
				elif paso[0] == 1 and kit._t > float(a["golpes"][-1]["t"]) + 0.2:
					paso[0] = 2
					actor.colocar(_piso(paso[1])), 1.0)
			_ok(paso[0] == 2 and str(c["estados"][0]["tipo"]) in r.estados, "%s: pisar lo que deja le hace efecto (%s)" % [id, ", ".join(r.estados)])
		if a.has("abierto"):
			var perdio := [0.0]
			r = await _con(id, Vector3(0, 0, 3.0), func(_t: float) -> void:
				if kit._nombre == id and kit._t > float(a["abierto"][0]) + 0.05 and perdio[0] == 0.0:
					var v0: float = leon.vida
					leon.recibir_golpe(100)
					perdio[0] = v0 - leon.vida)
			_ok(absf(perdio[0] - 125.0) <= 1.0, "%s: después queda abierto y recibe %d de 100" % [id, int(perdio[0])])
		if a.has("escudo"):
			var tapo := [0.0]
			r = await _con(id, Vector3(0, 0, 3.0), func(_t: float) -> void:
				if kit._nombre == id and kit._t > float(a["escudo"][0]) + 0.05 and tapo[0] == 0.0:
					var v0: float = leon.vida
					leon.recibir_golpe(100)
					tapo[0] = v0 - leon.vida)
			_ok(tapo[0] > 0.0 and tapo[0] < 100.0 * (1.0 - float(a["escudo"][2])) + 1.5, "%s: con el escudo arriba recibe %d de 100" % [id, int(tapo[0])])
