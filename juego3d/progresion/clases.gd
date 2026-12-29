extends RefCounted
## Las clases (juego/datos/clases.json, herramientas/clases_datos.py). Se usa con preload, sin class_name.
##
## Cada clase tiene una casa: la raza con que nació. Sus habilidades (los ids empiezan con esa raza), su arma, su ropa y su stat siguen anotados con
## el nombre de la casa en habilidades.json, equipo.json, forja.json, ataque_basico.gd, samurai.gd... Así, un Siamés Clérigo es un Siamés (cuerpo,
## stats y pasiva de raza, salto) que para todo lo demás usa «angora». El que no ha elegido clase usa la de su raza, que es la primera de su lista.
##
## Una raza puede tener habilidades propias para una clase que comparte con otras (el Chamán del Mastín tibetano no es el sanador del Golden retriever):
## van en habilidades.json, «arboles», y arbol() dice cuál le toca. El arma, la ropa y el stat siguen siendo los de la casa.
##
## raza: nombre corto ("siames"); raza_juego: con su bando adelante ("gato_siames").
const RUTA := "res://juego/datos/clases.json"

static var _datos := {}
static var _arboles := {}            # raza -> {clase: árbol propio}, solo los prendidos


static func datos() -> Dictionary:
	if _datos.is_empty():
		_datos = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
	return _datos


## Acepta las dos formas, también con los que se llaman "gato_rubio" y "gato_negro".
static func corta(raza_juego: String) -> String:
	return raza_juego if datos()["razas"].has(raza_juego) else raza_juego.trim_prefix("gato_").trim_prefix("perro_")


## {nombre, casa, bando, arma, texto} de la clase, {} si no existe.
static func de(id: String) -> Dictionary:
	return datos()["clases"].get(id, {})


static func nombre(id: String) -> String:
	return str(de(id).get("nombre", ""))


## Las 3 que puede elegir esa raza, con la suya primero.
static func de_raza(raza: String) -> Array:
	return datos()["razas"].get(corta(raza), [])


## La clase con que empieza esa raza.
static func de_siempre(raza: String) -> String:
	var l := de_raza(raza)
	return "" if l.is_empty() else str(l[0])


## La que juega: la que eligió (o está probando) o, si ninguna, la de siempre de su raza.
static func actual(raza: String, id: String) -> String:
	return id if not de(id).is_empty() else de_siempre(raza)


## El nombre corto con que se busca lo de su clase: ("siames", "clerigo") -> "angora".
static func casa(raza: String, id: String) -> String:
	return str(de(id).get("casa", corta(raza)))


## De dónde salen sus habilidades: de la casa de su clase o, si esa raza tiene un árbol propio para ella y ya está prendido, de ese.
static func arbol(raza: String, id: String) -> String:
	if _arboles.is_empty():
		_arboles[""] = {}
		for a in Progresion.datos().get("arboles", []):
			if not a.get("apagado", false):
				var suyos: Dictionary = _arboles.get_or_add(str(a["raza"]), {})
				suyos[str(a["clase_id"])] = str(a["id"])
	var c := corta(raza)
	if _arboles.has(c):
		var propio := str((_arboles[c] as Dictionary).get(actual(c, id), ""))
		if propio != "":
			return propio
	return casa(raza, id)


## Para probarlo o filmarlo antes de prenderlo en los datos.
static func prender_arbol(cual: String, si := true) -> void:
	for a in Progresion.datos().get("arboles", []):
		if str(a["id"]) == cual:
			a["apagado"] = not si
	_arboles = {}


## Cómo se llama esa clase en esa raza: {nombre, arma, texto, stat_poder}. Con un árbol propio dice lo suyo ("Chamán" y no "Chamán sanador").
static func como(raza: String, id: String) -> Dictionary:
	var c := de(id)
	var a := Progresion.datos_raza(arbol(raza, id))
	var r := {"nombre": str(c.get("nombre", "")), "arma": str(c.get("arma", "")), "texto": str(c.get("texto", "")), "stat_poder": str(a.get("stat_poder", "fuerza"))}
	if a.has("clase_id"):
		r["nombre"] = str(a["clase"])
		for k in ["arma", "texto"]:
			r[k] = str(a.get(k, r[k]))
	return r


## Lo mismo con el bando adelante, para el arma y los modelos: ("gato_siames", "clerigo") -> "gato_angora".
static func oficio(raza_juego: String, id: String) -> String:
	var c := casa(raza_juego, id)
	return raza_juego if c == corta(raza_juego) else raza_juego.get_slice("_", 0) + "_" + c


## Lo mismo de un personaje cualquiera (el jugador, los demás, un bot): su `oficio` o, si no tiene, su raza. "" si no es un personaje.
static func oficio_de(quien: Object) -> String:
	var o = quien.get("oficio")
	if o == null:
		o = quien.get("raza")
	return str(o) if o != null else ""


static func nivel_minimo() -> int:
	return int(datos()["nivel"])


## El personaje prestado con que se prueba una clase en la quest: los puntos de ese nivel ya repartidos, sus habilidades y un arma y ropa normales de su
## clase. {clase, stats, puntos_stat, rangos, puntos_habilidad, activas, equipo}. En línea lo arma el servidor (gatos_vs_perros.lua, P.prestado).
## raza: de quién, por si en esa clase tiene habilidades propias.
static func prestado(id: String, nivel: int, raza := "") -> Dictionary:
	var cas := casa("", id)
	var orden := _orden(id, raza)
	var z := Progresion.datos_raza(cas)
	var total := Progresion.puntos_de_nivel(nivel)
	var tope := Progresion.tope_puntos()
	var stats := {}
	for s in Progresion.STATS: stats[s] = 0
	var reparto: Dictionary = datos()["prestado"]["reparto"]
	var libres := total
	for q in [[str(z.get("stat_poder", "fuerza")), "poder"], ["vitalidad", "vitalidad"], ["agilidad", "agilidad"]]:
		var n := mini(tope - int(stats[q[0]]), int(floorf(total * float(reparto[q[1]]))))
		stats[q[0]] = int(stats[q[0]]) + n
		libres -= n
	for s in ["vitalidad", "destreza", "suerte", "agilidad"]:        # lo que sobra del redondeo o del tope
		var n := mini(tope - int(stats[s]), libres)
		stats[s] = int(stats[s]) + n
		libres -= n
	var rangos := {}
	var faltan := nivel
	for q in orden:
		var n := mini(faltan, int(q[1]))
		if n > 0: rangos[q[0]] = int(rangos.get(q[0], 0)) + n
		faltan -= n
	var equipo := {}
	for o in Progresion.forja().get("piezas", []):                    # la normal más alta que puede usar en cada slot
		if str(o["rareza"]) == "normal" and int(o["nivel"]) <= nivel and cas in o["razas"] \
				and int(o["nivel"]) > int(Progresion.objeto(str(equipo.get(o["slot"], ""))).get("nivel", 0)):
			equipo[str(o["slot"])] = str(o["id"])
	return {"clase": id, "stats": stats, "puntos_stat": libres, "rangos": rangos, "puntos_habilidad": faltan, "activas": _activas(orden, rangos), "equipo": equipo}


## En qué se gastan los puntos del prestado: [[habilidad, cuántas veces seguidas], ...].
static func _orden(id: String, raza: String) -> Array:
	var propio: Dictionary = datos()["prestado"].get("orden_arbol", {})
	return propio.get(arbol(raza, id) if raza != "" else "", datos()["prestado"]["orden"][id])


## Los 4 botones: la primera activa de cada rama y después las más altas que aprendió, en el orden en que las aprende.
static func _activas(orden: Array, rangos: Dictionary) -> Array:
	var r := []
	var vistas := []
	for q in orden:
		var h := str(q[0])
		if rangos.has(h) and not h in vistas and str(Progresion.habilidad_de(h).get("tipo", "")) == "activa":
			vistas.append(h)
	r = vistas.slice(0, 3)
	for i in range(vistas.size() - 1, 2, -1):
		if r.size() < 4: r.append(vistas[i])
	while r.size() < 4: r.append("")
	return r
