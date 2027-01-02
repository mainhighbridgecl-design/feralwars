extends Node3D
## Las 3 clases de cada raza (juego/datos/clases.json): que cada mezcla tenga su cuerpo, su ropa y su arma en todos los cuadros, que la progresión
## tome el árbol, el arma y el stat de la clase y los stats de la raza, el arma prestada y el juramento.
## PRUEBA=1: revisa y termina. Con GUARDAR=1 además escribe pruebas/clases_raza.json, las cuentas que tiene que sacar igual el servidor
## (python3 pruebas/lua.py clases). Sin eso muestra las mezclas en filas (RAREZA=normal, SEXO=macho, BANDO=gato, CUADRO=0); FOTO=ruta guarda la imagen y termina.
const Razas := preload("res://juego3d/jugador/razas.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
const Ataque := preload("res://juego3d/combate/ataque_basico.gd")
const Pose := preload("res://juego3d/jugador/pose_ociosa.gd")

var fallas := 0


func _ready() -> void:
	if OS.get_environment("PRUEBA") != "":
		_probar()
		print("clases_raza: ", "OK" if fallas == 0 else "%d FALLAS" % fallas)
		get_tree().quit(1 if fallas > 0 else 0)
	else:
		_mostrar()


func _revisa(bien: bool, que: String) -> void:
	if not bien:
		fallas += 1
		print("FALLA ", que)


func _razas() -> Array:
	return Razas.BANDOS["gatos"] + Razas.BANDOS["perros"]


func _con_todo(rareza: String) -> Dictionary:
	return {"casco": rareza, "armadura": rareza, "pantalones": rareza, "zapatos": rareza, "arma": rareza}


func _probar() -> void:
	for raza: String in _razas():
		var lista := Clases.de_raza(raza)
		_revisa(lista.size() == 3 and Clases.casa("", lista[0]) == Clases.corta(raza), raza + ": 3 clases y la suya primero")
		for id: String in lista:
			_modelos(raza, id)
			_progreso(raza, id)
	var esperan: Array = Razas.Vivo.apagadas
	Razas.Vivo.apagadas = []                              # las que esperan el sí: que ellas y sus compañeras de vóxeles también calcen cuando se prendan
	for raza: String in esperan:
		for id: String in Clases.de_raza(raza):
			_modelos(raza, id)
	Razas.Vivo.apagadas = esperan
	_cambian()
	_quest()
	if OS.get_environment("GUARDAR") != "":
		_guardar()


## Cambiar de clase ya en el mundo, en los que tienen esqueleto: si esa clase todavía no está hecha en él pasa a sus cuadros de vóxeles, y al volver, vuelve.
func _cambian() -> void:
	for raza: String in _razas():
		if not Razas.Vivo.tiene(raza):
			continue
		var j: Node3D = load("res://juego3d/jugador/jugador3d.tscn").instantiate()
		add_child(j)
		j.poner_raza(raza)
		for id: String in Clases.de_raza(raza) + [""]:
			j.progreso = Progresion.nueva(raza, {"nivel": 40, "clase": id})
			j.poner_equipo(_con_todo("epico"))
			_revisa((j.vivo != null) == Razas.es_vivo(raza, "macho", id), "%s cambia a «%s»: con esqueleto %s" % [raza, id, j.vivo != null])
			_revisa(j._modelos.size() == (7 if j.vivo == null and Razas.tiene_lanza(j.oficio) else 5), "%s cambia a «%s»: %d cuadros" % [raza, id, j._modelos.size()])
		_revisa(j.vivo != null, raza + ": vuelve a su clase y a su modelo")
		j.free()


## Las cuentas de cada mezcla con su arma prestada, para comparar con el servidor.
func _guardar() -> void:
	var prestados := []
	for id: String in Clases.datos()["clases"]:
		for nv in [10, 12, 40, 80]:
			prestados.append({"nivel": nv, "da": Clases.prestado(id, nv)})
	var casos := []
	for raza: String in _razas():
		for id: String in Clases.de_raza(raza):
			var p := Progresion.nueva(raza, {"nivel": 40})
			p.prestar(id)
			var v := p.valores()
			casos.append({"raza": raza, "clase": id, "vida_max": v["vida_max"], "poder": v["poder"], "prob_critico": v["prob_critico"], "velocidad_ataque": v["velocidad_ataque"],
				"quedan": [p.danio_tras_defensa(300), p.danio_tras_defensa(300, false)]})
	var f := FileAccess.open("res://pruebas/clases_raza.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"prestados": prestados, "casos": casos}, "", true))


func _modelos(raza: String, id: String) -> void:
	var of := Clases.oficio(raza, id)
	for sexo: String in Razas.SEXOS:
		if Razas.es_vivo(raza, sexo, id):
			_vivos(raza, id, sexo)
			continue
		for rareza: String in ["normal", "superior", "epico", "legendario"]:
			var cuadros := Razas.cargar_modelos_equipo(raza, self, _con_todo(rareza), Razas.material_compartido(), sexo, {}, "", id)
			var que := "%s %s %s %s" % [raza, id, sexo, rareza]
			_revisa(cuadros.size() == (7 if of == "perro_husky_siberiano" else 5), que + ": cuadros")
			for c in cuadros:
				var piezas := c.get_children().filter(func(n): return not str(n.name).begins_with("Cara_"))
				_revisa(piezas.size() == 6, "%s: le faltan piezas en %d (%d)" % [que, cuadros.find(c), piezas.size()])
			for n in cuadros[0].get_children():
				if n.has_meta("ocio"):
					_revisa(ResourceLoader.exists(n.get_meta("ocio")), que + ": sin pose de descanso " + str(n.get_meta("ocio")))
			for c in cuadros:
				c.free()
		var desnudo := Razas.cargar_modelos_equipo(raza, self, {}, Razas.material_compartido(), sexo, {}, "", id)
		for c in desnudo:
			_revisa(c.get_children().any(func(n): return not str(n.name).begins_with("Cara_")), "%s %s %s: sin cuerpo desnudo" % [raza, id, sexo])
			c.free()
		_revisa(Razas.retrato(raza, sexo, id) != null, "%s %s: retrato" % [raza, id])
		var vestida := Razas.modelo_vestido(raza, sexo, {"ojos": 2, "boca": 3}, id)
		_revisa(vestida.get_children().filter(func(n): return str(n.name).begins_with("Cara_")).size() == (1 if of == "perro_husky_siberiano" else 2), que_es(raza, id, sexo) + ": vestida, con su cara")
		vestida.free()


## El que lleva esqueleto (Maine Coon, y el Mastín tibetano de Paladín): cada clase con sus piezas y con un gesto para cada habilidad.
func _vivos(raza: String, id: String, sexo: String) -> void:
	var que := que_es(raza, id, sexo)
	var suya: Dictionary = {} if id == Clases.de_siempre(raza) else Razas.Vivo.CLASES.get(id, {})      # el Bobtail es samurái de siempre: con lo suyo, no con lo del Maine Coon
	var propia: Dictionary = Razas.Vivo.de_su_clase(Razas.Vivo.cual(raza, sexo), id)      # la raza que trae ropa y animaciones suyas para esa clase (el Golden Retriever)
	_revisa(id == Clases.de_siempre(raza) or not suya.is_empty() or not propia.is_empty(), que + ": sus piezas")
	_revisa(Razas.retrato(raza, sexo, id) != null and (suya.is_empty() and propia.is_empty() or Razas.retrato(raza, sexo, id) != Razas.retrato(raza, sexo)), que + ": retrato")
	for rareza: String in ["normal", "superior", "epico", "legendario"]:
		var lugar := Node3D.new()
		var v := Razas.Vivo.de(Razas.cargar_modelos_equipo(raza, lugar, _con_todo(rareza), null, sexo, {}, "", id))
		_revisa(v.con_arma == (id != "monje" or bool(propia.get("punos", false)) or raza == "gato_siames"), que + ": con qué pelea")
		for s: String in Razas.Vivo.RANURAS:
			var m := str(suya.get("cambia", {}).get(s, s)) if propia.is_empty() else "%s_%s" % [s, id]
			for nivel in 3:
				_revisa(v._mallas[nivel].has(m) and (m == s or not v._mallas[nivel].has(s)), "%s %s: %s de %d" % [que, rareza, m, nivel])
			if suya.get("suma", {}).has(s):
				_revisa(v._mallas[0].has(suya["suma"][s]), "%s %s: %s" % [que, rareza, suya["suma"][s]])
		if rareza == "normal":
			for rama in Progresion.nueva(raza, {"clase": id}).arbol()["ramas"]:
				for h in rama["habilidades"]:
					if h["tipo"] == "activa":
						v._que = 0
						v._clip = ""
						v._t = 0.0
						v.habilidad(str(h["id"]))
						_revisa(v._clip != "" and v._info.has(v._clip), "%s: sin gesto para %s" % [que, h["id"]])
						for c in v._luego:
							_revisa(v._info.has(c), "%s: %s no tiene la animación %s" % [que, h["id"], c])
		lugar.free()


func que_es(raza: String, id: String, sexo: String) -> String:
	return "%s %s %s" % [raza, id, sexo]


func _progreso(raza: String, id: String) -> void:
	var que := "%s %s" % [raza, id]
	var de := Progresion.nueva(raza)
	var p := Progresion.nueva(raza, {"nivel": 40, "clase": id})
	var suya := Progresion.nueva(Clases.oficio(raza, id), {"nivel": 40})
	_revisa(p.clase_id == id and p.clase() == Clases.nombre(id), que + ": nombre de la clase " + p.clase())
	_revisa(p.arbol()["ramas"] == suya.arbol()["ramas"], que + ": árbol")
	for s in Progresion.STATS:
		_revisa(p.stat_raza(s) == de.stat_raza(s), que + ": los stats son de la raza")
	_revisa(p.pasiva_raza() == de.pasiva_raza(), que + ": la pasiva de raza no cambia")
	_revisa(p.a_distancia() == suya.a_distancia(), que + ": a distancia")
	# prestado: válido en todos los niveles, y el diccionario va y vuelve igual
	for nv in [10, 17, 25, 33, 40, 55, 70, 80]:
		var q := Progresion.nueva(raza, {"nivel": nv, "stats": {"fuerza": 5}, "puntos_stat": Progresion.puntos_de_nivel(nv) - 5, "puntos_habilidad": nv})
		var antes := q.a_diccionario()
		_revisa(q.prestar(id), "%s nv %d: no presta" % [que, nv])
		_revisa(q.prestada() and q.clase_id == id and q.equipo.has("arma"), "%s nv %d: prestado" % [que, nv])
		var gastados := 0
		for h in q.rangos:
			gastados += int(q.rangos[h])
			_revisa(int(q.rangos[h]) <= q.rango_max(h), "%s nv %d: %s pasa el rango" % [que, nv, h])
		_revisa(gastados + q.puntos_habilidad == nv, "%s nv %d: puntos de habilidad %d" % [que, nv, gastados])
		var puestos := 0
		for s in q.stats: puestos += int(q.stats[s])
		_revisa(puestos + q.puntos_stat == Progresion.puntos_de_nivel(nv), "%s nv %d: puntos de stat" % [que, nv])
		for o in q.equipo.values():
			_revisa(q.casa() in Progresion.objeto(o)["razas"] and int(Progresion.objeto(o)["nivel"]) <= nv, "%s nv %d: %s" % [que, nv, o])
		for h in q.activas:
			_revisa(h == "" or q.desbloqueada(h), "%s nv %d: activa sin aprender" % [que, nv])
		_revisa(q.puede_subir("fuerza") == 0 and not q.quitar_objeto("arma") and q.motivo_no_equipar(str(q.equipo["arma"])) != "", que + ": lo prestado no se toca")
		var copia := Progresion.nueva(raza, JSON.parse_string(JSON.stringify(q.a_diccionario())))
		_revisa(copia.prestada() and copia.casa() == q.casa() and copia.equipo == q.equipo, "%s nv %d: guardar y cargar el prestado" % [que, nv])
		q.nivel += 1
		q.devolver()
		var despues := q.a_diccionario()
		_revisa(int(despues["puntos_stat"]) == int(antes["puntos_stat"]) + 3 and int(despues["puntos_habilidad"]) == int(antes["puntos_habilidad"]) + 1
				and despues["stats"] == antes["stats"] and despues["equipo"] == antes["equipo"] and not despues.has("propio"), "%s nv %d: devolver" % [que, nv])


func _quest() -> void:
	var p := Progresion.nueva("gato_siames", {"nivel": 9})
	_revisa(not p.prestar("clerigo") and not p.jurar("clerigo"), "antes del nivel 10 no se elige")
	p = Progresion.nueva("gato_siames", {"nivel": 12, "stats": {"fuerza": 12}, "puntos_stat": Progresion.puntos_de_nivel(12) - 12, "puntos_habilidad": 12})
	_revisa(not p.jurar("mago"), "solo las 3 de su raza")
	var arma := ""
	var zapatos := ""
	for o in Progresion.forja()["piezas"]:
		if "siames" in o["razas"] and int(o["nivel"]) <= 12 and str(o["rareza"]) == "normal":
			if str(o["slot"]) == "arma": arma = str(o["id"])
	p.equipo = {"arma": arma}
	p.prestar("samurai")
	p.prestar("clerigo")                                       # de una prestada a otra: lo suyo sigue guardado
	_revisa(str(p.propio["equipo"].get("arma", "")) == arma and int(p.propio["stats"]["fuerza"]) == 12, "lo suyo sigue guardado al cambiar de prestada")
	p.inventario = []
	for i in Progresion.INVENTARIO_MAX - 1: p.inventario.append(arma)
	_revisa(not p.jurar("clerigo") and p.prestada(), "sin espacio no jura")
	p.inventario = []
	_revisa(p.jurar("clerigo"), "jura")
	_revisa(p.jurada and p.clase() == "Clérigo" and not p.prestada(), "queda jurado")
	_revisa(p.inventario == [arma] and "angora" in Progresion.objeto(str(p.equipo["arma"]))["razas"], "el arma vieja va al inventario y recibe la nueva")
	_revisa(p.puntos_stat == Progresion.puntos_de_nivel(12) and p.puntos_habilidad == 12 and p.rangos.is_empty(), "todos los puntos libres")
	_revisa(not p.jurar("samurai") and not p.prestar("samurai") and p.clase() == "Clérigo", "la clase es para siempre")
	var copia := Progresion.nueva("gato_siames", JSON.parse_string(JSON.stringify(p.a_diccionario())))
	_revisa(copia.jurada and copia.clase() == "Clérigo", "se guarda")
	_revisa(Progresion.nueva("gato_siames", {"nivel": 12, "clase": "brujo", "jurada": true}).clase() == "Monje", "una clase ajena no vale")


func _mostrar() -> void:
	var rareza := OS.get_environment("RAREZA") if OS.get_environment("RAREZA") != "" else "normal"
	var sexo := OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho"
	var bando := OS.get_environment("BANDO") if OS.get_environment("BANDO") != "" else "gato"
	var cuadro := int(OS.get_environment("CUADRO"))
	var razas := _razas().filter(func(r): return str(r).begins_with(bando))
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 7.6
	cam.position = Vector3(7.2, 3.7, 12)
	add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.65, 0.5, 0)
	add_child(luz)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.background_mode = Environment.BG_COLOR
	amb.environment.background_color = Color("7f95a8")
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.75, 0.75, 0.82)
	amb.environment.ambient_light_energy = 0.8
	add_child(amb)
	for i in razas.size():
		for k in 3:
			var id: String = Clases.de_raza(razas[i])[k]
			var n := Node3D.new()
			add_child(n)
			n.position = Vector3(i * 2.4, (2 - k) * 2.5, 0)
			n.rotation.y = 0.45 if cuadro < 10 else PI + 0.45
			var cs := Razas.cargar_modelos_equipo(razas[i], n, _con_todo(rareza), null, sexo, {}, "", id)
			for c in cs.size(): cs[c].visible = c == cuadro % 10
			var l := Label3D.new()
			l.text = "%s · %s" % [Razas.nombre(razas[i]), Razas.clase(razas[i], id)]
			l.position = Vector3(i * 2.4, (2 - k) * 2.5 - 0.16, 1.5)
			l.pixel_size = 0.0052
			l.outline_size = 10
			add_child(l)
	if OS.get_environment("FOTO") != "":
		await get_tree().create_timer(1.0).timeout
		get_viewport().get_texture().get_image().save_png(OS.get_environment("FOTO"))
		get_tree().quit()
