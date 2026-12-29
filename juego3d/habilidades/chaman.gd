extends RefCounted
## EL CHAMÁN DEL MASTÍN TIBETANO (29 dic 2026): lo que hacen sus quince habilidades y sus tres pasivas. No es el Chamán sanador del Golden retriever: tiene árbol propio
## (habilidades.json «arboles», herramientas/mastin_chaman_datos.py, con todos los números). Cómo se ve: recetas_totem.gd y recetas_maldicion.gd.
##
##   1. El tótem va y vuelve. Hay uno solo, el que lleva en la mano: tocar un tótem lo planta, tocar el mismo lo llama de vuelta (sin maná ni espera) y les hace algo a los que cruza,
##      y tocar otro le cambia el elemento ahí mismo.
##   2. Los elementos se mezclan: el animal que llega al tótem reacciona con él (seis mezclas). Con el mismo elemento dos veces, el animal sale gigante.
##   3. La definitiva se gana jugando: cada mezcla enciende una cara del tótem, y también juntar dos maldiciones distintas en el mismo enemigo. Con las tres está lista; después las caras
##      duermen un rato.
##
## Vale igual contra monstruos, bots y jugadores. ejecutar() corre en todas las pantallas: en la del que lanza decide y pega; en las otras (solo_visual) repite lo mismo a partir de lo que
## llegó por la red —el lugar y «v», que dice qué hizo el tótem o qué mezcla salió— sin hacer daño: a los monstruos sí les deja los estados, porque a cada uno lo mueve el juego de uno
## de los jugadores. Lo valida el servidor (gatos_vs_perros.lua, P.chaman).

const Ver := preload("res://juego3d/habilidades/recetas_totem.gd")
const Mal := preload("res://juego3d/habilidades/recetas_maldicion.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Paladin := preload("res://juego3d/habilidades/paladin.gd")
const ARBOL := "mastin_chaman"
const CARAS := 3
const PLANTA := 1                      # «v» de un tótem
const CAMBIA := 2
const VUELVE := 3
const MEZCLAS := ["", "gigante", "corriente", "barro", "vapor", "lava", "estallido", "iman"]      # «v» de un animal: su lugar en esta lista. Los mismos números en el servidor
const MALDICIONES := ["cuervo", "raton", "clavado", "hilo"]
## Segundos desde que mueve el cuerpo hasta que sale lo que lanza.
const SALE := {"totem": 0.16, "zorro": 0.15, "yak": 0.15, "ballena": 0.15, "aguila": 0.34, "estampida": 0.30, "cuervo": 0.20, "raton": 0.20, "sombra": 0.15, "hilo": 0.20, "ojos": 0.20}
const LEVANTA := 1.1                   # Gran espíritu: cuándo se levantan
const PICA_CADA := 0.8                 # el cuervo, como mucho


static func es_suya(mec: Dictionary) -> bool:
	return str(mec.get("forma", "")) == "chaman"


static func datos() -> Dictionary:
	return Progresion.datos_raza(ARBOL)


static func regla(k: String) -> float:
	return float(datos()["reglas"][k])


## ¿El jugador de este juego usa este árbol?
static func lo_usa(lz) -> bool:
	return lz != null and lz.progreso != null and str(lz.progreso.arbol().get("id", "")) == ARBOL


## Lo que hace con los números de ese rango, para el panel de habilidades. m: Progresion.mejora_de_rango.
static func numeros(mec: Dictionary, m: float) -> String:
	var n := func(x) -> String: return Progresion.numero_corto(float(x) * m)
	var est: Dictionary = mec.get("estado", {})
	var ap: Dictionary = (mec["apoyos"] as Array)[0] if not (mec.get("apoyos", []) as Array).is_empty() else {}
	var pct: String = n.call(mec.get("pct", 0))
	var s: String = n.call(est.get("s", 0))
	match str(mec["hace"]):
		"totem":
			match str(mec["elem"]):                                  # corto: en la ficha va dos veces, la de este rango y la del siguiente
				"agua": return "cura %s%%/s · al volver: %s%% y cura %s%%" % [n.call(ap["cura"]), pct, n.call(mec["apoyos"][1]["cura"])]
				"fuego": return "quema %s%% · al volver: %s%% y fuego %s%%" % [Progresion.numero_corto(float(Paladin.con_rango(ap["mejora"], m)["arde"])), pct, n.call(mec["camino"]["pct"])]
				"tierra": return "escudo %s%% · al volver: %s%%" % [n.call(ap["escudo"]), pct]
				_: return "rayos %s%% · al volver: %s%% y aturde %s s" % [n.call(mec["rayo"]), pct, n.call(mec["aturde"])]
		"gran": return "cura %s%% de vida" % n.call(ap["cura"])
		"zorro": return "%s%% a cada uno · quema %s%% en %s s" % [pct, n.call(est["valor"]), s]
		"ballena": return "%s%% de daño · cura %s%% de vida" % [pct, n.call(ap["cura"])]
		"aguila": return "%s%% de daño · aturde %s s" % [pct, s]
		"estampida": return "%d golpes de %s%%" % [int(mec["golpes"]), pct]
		"cuervo": return "%s%% cada picotazo · se queda %s s" % [pct, s]
		"raton": return "%s%% de daño · ratón por %s s" % [pct, s]
		"sombra": return "%d clavos de %s%% · clavado %s s" % [int(mec["golpes"]), pct, s]
		"hilo": return "%s%% a cada uno · atados %s s" % [pct, s]
		"ojos": return "%s%% por cada maldición · +%s%% por cada otra" % [pct, n.call(mec["mas"])]
	return "%s%% de daño" % pct


# ------------------------------------------------------------------ antes de lanzarla

## -1: ahora no. 0: lo de siempre (maná y espera). 1: sí, y gratis: es el tótem que vuelve.
static func puede(lz, id: String, mec: Dictionary, avisa := true) -> int:
	var j: Node3D = lz.jugador
	match str(mec["hace"]):
		"totem":
			var t = en_el_aire(j)
			if t != null:
				return -1                                        # va volando: todavía no se le puede pedir nada
			t = totem_de(j)
			if t != null and t.id == id:
				return 1
		"cuervo", "raton", "sombra", "hilo":
			if _a_quien(lz, j, mec) == null:
				return _dice(lz, avisa, "No hay a quién maldecir")
		"ojos":
			if caras(lz) >= CARAS and malditos(lz, j, float(mec["radio"])).is_empty():
				return _dice(lz, avisa, "No hay nadie maldito")
	if mec.has("caras") and caras(lz) < int(mec["caras"]):
		var faltan := int(mec["caras"]) - caras(lz)
		return _dice(lz, avisa, "Faltan %d caras" % faltan if faltan > 1 else "Falta una cara")
	return 0


static func _dice(lz, avisa: bool, t: String) -> int:
	if avisa:
		Kit.texto(lz._escena(), lz.jugador.global_position + Vector3(0, 2.4, 0), t, Color(1, 0.6, 0.55), 40)
	return -1


## El enemigo al que le tocaría: el más cercano que tiene delante o, si está quieto, el más cercano. Las maldiciones buscan primero al que ya tiene otra (así se
## juntan sin tener que apuntar), y el yak, al ratoncito.
static func _a_quien(lz, q: Node3D, mec: Dictionary) -> Node3D:
	var hasta := float(mec.get("alcance", 0.0)) + 0.5
	var hace := str(mec["hace"])
	if hace in ["cuervo", "raton", "sombra", "hilo", "yak"]:
		var suya := "raton" if hace == "yak" else str(mec["estado"]["tipo"])
		var mejor: Node3D = null
		var puntos := 0.0
		for o in lz._en_cono(q.global_position, lz._frente_de(q) if q != lz.jugador or not q.has_method("frente_modelo") else q.frente_modelo(), hasta, 200.0, q):
			var p := (1.0 if _tiene(o, "raton") else 0.0) if hace == "yak" else (0.0 if _tiene(o, suya) else float(cuantas(o, q)))
			if p > 0.0:
				p -= lz._plano((o as Node3D).global_position - q.global_position).length() * 0.01
			if p > puntos and _sirve(o):
				mejor = o
				puntos = p
		if mejor != null:
			return mejor
	var o: Node3D = lz._mas_cercano(q.global_position, hasta, [], q, lz.jugador.frente_modelo() if q == lz.jugador and q.has_method("frente_modelo") else lz._frente_de(q))
	if o == null and q == lz.jugador and not q.get("_moviendo") and not (q.has_method("en_primera_persona") and q.en_primera_persona()):
		o = lz._mas_cercano(q.global_position, hasta, [], q)
	return o


# ------------------------------------------------------------------ las tres caras

static func caras(lz) -> int:
	return int(lz.chaman.get("caras", 0))


## Segundos que faltan para que las caras se puedan volver a encender (después de una definitiva).
static func duermen(lz) -> float:
	return maxf(0.0, float(lz.chaman.get("duermen", 0.0)) - lz._ahora())


static func suma_cara(lz) -> void:
	if not lo_usa(lz) or duermen(lz) > 0.0 or caras(lz) >= CARAS:
		return
	lz.chaman["caras"] = caras(lz) + 1
	lz.chaman["cambio"] = lz._ahora()
	var p: Vector3 = lz.jugador.global_position + Vector3(0, 1, 0)
	Son.ef("mt_toc", p, 0.0, 0.9 + 0.18 * caras(lz))
	if caras(lz) >= CARAS:
		Son.ef("habilidad_nueva", p, -6.0)


static func _gasta_caras(lz) -> void:
	lz.chaman["caras"] = 0
	lz.chaman["cambio"] = lz._ahora()
	lz.chaman["duermen"] = lz._ahora() + regla("duermen")


# ------------------------------------------------------------------ lanzarla

static func ejecutar(lz, q: Node3D, id: String, mec: Dictionary, solo: bool, dir_red := Vector3.ZERO, punto_red := Vector3.INF, v_red := 0) -> Dictionary:
	var hace := str(mec["hace"])
	var desde := q.global_position
	var dir: Vector3 = dir_red
	if dir == Vector3.ZERO:
		dir = q.frente_modelo() if q == lz.jugador and q.has_method("frente_modelo") else lz._frente_de(q)
	var principal: Node3D = null
	if solo:
		principal = lz._mas_cercano(punto_red, 1.8, [], q) if punto_red != Vector3.INF else null
	elif mec.has("alcance"):
		principal = _a_quien(lz, q, mec)
	var v := v_red
	var punto := punto_red
	if not solo or punto_red == Vector3.INF:
		var plan := _planea(lz, q, id, mec, dir, principal)
		v = plan[0]
		punto = plan[1]
		var hacia: Vector3 = lz._plano(punto - desde)
		if hacia.length() > 0.3 and v != VUELVE:
			dir = hacia.normalized()
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else Vector3(0, 0, 1)
	punto.y = lz._suelo(punto, desde.y)
	if not solo and q == lz.jugador and q.has_method("frente_modelo"):
		q._angulo = atan2(dir.x, dir.z)
		q.modelo.rotation.y = q._angulo
	var ctx := {"id": id, "mec": mec, "quien": q, "desde": desde, "dir": dir, "punto": punto, "principal": principal, "escena": lz._escena(), "solo_visual": solo, "lanzador": lz, "t_impacto": 0.0,
			"objetivos": [], "color": Color.WHITE, "v": v}
	if not solo:
		if mec.has("caras"):
			_gasta_caras(lz)
		lz.lanzada.emit(id, {"x": desde.x, "z": desde.z, "dx": dir.x, "dz": dir.z, "px": punto.x, "pz": punto.z, "v": v})
	_gesto(q, id, hace, v)
	var f := func() -> void:
		if is_instance_valid(q) and q.is_inside_tree():
			_hazla(lz, ctx, hace)
	if SALE.has(hace):
		lz._despues(float(SALE[hace]), f)
	else:
		f.call()
	return ctx


static func _hazla(lz, ctx: Dictionary, hace: String) -> void:
	match hace:
		"totem": _totem(lz, ctx)
		"gran": _gran(lz, ctx)
		"zorro": _zorro(lz, ctx)
		"yak": _yak(lz, ctx)
		"ballena": _ballena(lz, ctx)
		"aguila": _aguila(lz, ctx)
		"estampida": _estampida(lz, ctx)
		"cuervo": _cuervo(lz, ctx)
		"raton": _raton(lz, ctx)
		"sombra": _sombra(lz, ctx)
		"hilo": _hilo(lz, ctx)
		"ojos": _ojos(lz, ctx)
		"vuelta": _del_otro_lado(lz, ctx)
		"luz": Ver.hecho_luz(ctx["escena"], ctx["quien"], float(ctx["mec"]["duracion"]))


## [v, dónde]: qué va a pasar y en qué lugar. Lo decide el juego del que la lanza.
static func _planea(lz, q: Node3D, id: String, mec: Dictionary, dir: Vector3, principal: Node3D) -> Array:
	var yo := q.global_position
	var t = totem_de(q)
	var lejos := float(mec.get("alcance", 0.0))
	match str(mec["hace"]):
		"totem":
			if t != null:
				return [VUELVE if t.id == id else CAMBIA, t.lugar]
			if principal == null:
				return [PLANTA, yo + dir * 2.5]
			return [PLANTA, _entre_ellos(lz, q, principal, lejos)]
		"zorro", "yak", "ballena", "aguila":
			if str(mec["hace"]) == "yak" and principal != null and _tiene(principal, "raton"):      # lo va a patear: por esta vez no lo llama el tótem
				return [0, principal.global_position]
			if t != null and lz._plano(t.lugar - yo).length() <= regla("llama"):
				var cual := mezcla_de(t.elem, str(mec["elem"]))
				var r := regla("radio") if cual == "gigante" else float(datos()["mezclas"][cual]["radio"])
				if principal == null or not lz._en_circulo(t.lugar, r, q).is_empty():      # el tótem lo llama, si hay a quién pegarle ahí
					return [MEZCLAS.find(cual), t.lugar]
			if principal != null:
				return [0, principal.global_position]
			if mec.has("apoyos"):
				return [0, _el_que_esta_peor(lz, q, yo, lejos).global_position]
			return [0, yo + dir * lejos * 0.6]
		"estampida":
			if t != null and lz._plano(t.lugar - yo).length() <= lejos and lz._plano(t.lugar - yo).length() > 0.8:
				return [0, t.lugar]
	return [0, principal.global_position if principal != null else yo + dir * maxf(1.0, lejos * 0.6)]


## Dónde cae el tótem: en el medio de los enemigos que estén juntos, con el que tiene al frente adentro del círculo; si es uno solo, a sus pies.
static func _entre_ellos(lz, q: Node3D, o: Node3D, lejos: float) -> Vector3:
	var yo := q.global_position
	var r := regla("radio")
	var c := o.global_position
	var L := [o]
	for i in 3:
		L = lz._en_circulo(c, r * 0.9, q).filter(_sirve)
		var medio := Vector3.ZERO
		for x in L:
			medio += x.global_position / L.size()
		if L.size() < 2 or lz._plano(medio - o.global_position).length() > r * 0.7:
			break
		c = medio
	var hacia: Vector3 = lz._plano(c - yo)
	var d := hacia.normalized() if hacia.length() > 0.05 else Vector3(0, 0, 1)
	var largo := clampf(hacia.length(), 1.3, lejos)
	for x in L:                                                  # sin caerle encima a ninguno: un poco antes
		var falta: float = float(lz._radio(x)) + 0.7 - lz._plano(x.global_position - (yo + d * largo)).length()
		if falta > 0.0:
			largo = maxf(1.3, largo - falta)
	return yo + d * largo


## Qué sale de juntar el elemento del tótem con el del animal.
static func mezcla_de(a: String, b: String) -> String:
	if a == b:
		return "gigante"
	var m: Dictionary = datos()["mezclas"]
	for k in m:
		if a in m[k]["de"] and b in m[k]["de"]:
			return k
	return ""


static func _gesto(q: Node3D, id: String, hace: String, v: int) -> void:
	if hace in ["vuelta", "luz"]:
		return
	if Ver.con_vivo(q):
		var g := id
		if hace == "totem" and v != PLANTA:
			g = ARBOL + ("__totem_vuelve" if v == VUELVE else "__totem_cambia")
		q.vivo.habilidad(g)
	elif q.has_method("animar_golpe"):
		q.animar_golpe(0.2, 1, 0.3, true)


# ------------------------------------------------------------------ ayudas

static func _sirve(o) -> bool:
	return is_instance_valid(o) and (o as Node).is_inside_tree() and not (o.get("ko") == true) and not (o.get("_estado") is String and o._estado == "ko")


## Les pega y les deja un estado. En las pantallas de los que miran no hace daño.
static func golpea(lz, ctx: Dictionary, objs: Array, pct: float, estado := {}, desde := Vector3.INF) -> void:
	var L := objs.filter(_sirve)
	if L.is_empty():
		return
	var c := ctx.duplicate()
	c["mec"] = {"pct": pct}
	lz._golpear_varios(c, L, pct)
	if not estado.is_empty():
		for o in L:
			pone(lz, ctx, o, estado, desde)


## Un estado {tipo, s, valor}. En las pantallas de los que miran solo a los monstruos: a los jugadores les llega por la red. desde: de dónde empuja o hacia dónde tira.
static func pone(lz, ctx: Dictionary, o, est: Dictionary, desde := Vector3.INF, por_rango := true) -> Estados:
	if est.is_empty() or not _sirve(o) or (bool(ctx["solo_visual"]) and (o == lz.jugador or lz._es_remoto(o))):
		return null
	var q: Node3D = ctx["quien"]
	var m: float = lz._mejora(ctx)
	var valor := float(est.get("valor", 0))
	if str(est["tipo"]) in ["quemado", "veneno", "maldito"]:
		valor = 0.0 if bool(ctx["solo_visual"]) else valor / 100.0 * lz._poder() * m        # el que mira ve las llamas; el daño lo cuenta solo el que las prendió
	var e := Estados.de(o)
	e.aplicar(str(est["tipo"]), float(est["s"]) * (m if por_rango else 1.0), valor, q.global_position if desde == Vector3.INF else desde, q)
	return e


static func _moja(lz, ctx: Dictionary, o, s: float) -> void:
	pone(lz, ctx, o, {"tipo": "mojado", "s": s}, Vector3.INF, false)


static func _tiene(o, tipo: String) -> bool:
	var e := Estados.si_hay(o) if is_instance_valid(o) else null
	return e != null and e.tiene(tipo)


## Les da el apoyo número k de la habilidad a esos (los suyos). A los jugadores conectados se lo manda por la red.
static func apoya(lz, ctx: Dictionary, k: int, quienes: Array) -> void:
	if bool(ctx["solo_visual"]):
		return
	for a in quienes:
		if a == lz.jugador:
			lz.aplicar_apoyo(ctx["mec"], lz._mejora(ctx), {"cu": lz._mult_cura(), "v": k})
		elif is_instance_valid(a) and lz._es_remoto(a):
			Red.apoyo_habilidad(str(ctx["id"]), str(a.get("id")), k)


## Los suyos de pie a esa distancia, él incluido. Para el que mira la habilidad de otro, los del bando de ese otro.
static func suyos(lz, q: Node3D, c: Vector3, r: float, caidos := false) -> Array:
	var L := [q]
	var amigos: Array = lz.get_tree().get_nodes_in_group("aliado_combate")
	if q == lz.jugador or q in amigos:
		L += amigos + [lz.jugador]
	else:
		L += lz.get_tree().get_nodes_in_group("objetivo_combate").filter(func(o) -> bool: return o.has_method("es_jugador_red"))      # es del otro bando: sus amigos son mis enemigos
	var out := []
	for a in L:
		if is_instance_valid(a) and not a in out and (caidos or not (a.get("ko") == true)) and lz._plano((a as Node3D).global_position - c).length() <= r:
			out.append(a)
	return out


static func _vida(o) -> float:
	var total := float(o.vida_max()) if o.has_method("vida_max") else float(o.get("vm") if o.get("vm") != null else 1.0)
	return 1.0 if float(o.vida) < 0.0 else float(o.vida) / maxf(1.0, total)


static func _el_que_esta_peor(lz, q: Node3D, c: Vector3, r: float) -> Node3D:
	var mejor := q
	var menos := 2.0
	for a in suyos(lz, q, c, r):
		if _vida(a) < menos - 0.01:
			mejor = a
			menos = _vida(a)
	return mejor


## Dónde está ese, aunque se mueva; si desaparece, donde estaba.
static func _sigue(o: Node3D) -> Callable:
	return Ver.sigue(o, Ver.pies)


static func _fijo(p: Vector3) -> Callable:
	return func() -> Vector3: return p


# ------------------------------------------------------------------ 1. el tótem que va y vuelve

## El que tiene plantado, o null: no hay, o va por el aire.
static func totem_de(q):
	var t = q.get_meta("totem") if is_instance_valid(q) and q.has_meta("totem") else null
	return t if is_instance_valid(t) and t.puesto and not t.yendose else null


static func en_el_aire(q):
	var t = q.get_meta("totem") if is_instance_valid(q) and q.has_meta("totem") else null
	return t if is_instance_valid(t) and (not t.puesto or t.yendose) else null


static func _totem(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var t = totem_de(q)
	match int(ctx["v"]):
		VUELVE:
			if t != null:
				t.volver(ctx)
		CAMBIA when t != null:
			t.cambia(ctx)
		_:
			var viejo = q.get_meta("totem") if q.has_meta("totem") else null
			if is_instance_valid(viejo):
				viejo.queue_free()
			var n = load("res://juego3d/habilidades/totem_chaman.gd").new()
			n.lz = lz
			n.q = q
			n._de = Ver.farol(q) - Vector3(0, 0.6, 0)
			q.set_meta("totem", n)
			n.toma(ctx)
			(ctx["escena"] as Node).add_child(n)


## El tótem que vuelve les hace lo suyo a los que cruza, desde `lugar` hacia d. vuela: segundos que tarda en llegar a la mano.
static func arrasa(lz, ctx: Dictionary, q: Node3D, lugar: Vector3, elem: String, d: Vector3, largo: float, vuela: float) -> void:
	var e: Node = ctx["escena"]
	var mec: Dictionary = ctx["mec"]
	var ancho := regla("vuelta_ancho") * 1.4
	var cuando := func(x: float) -> float: return Ver.SUBE + vuela * pow(clampf(x / largo, 0.02, 0.96), 1.0 / 1.35)
	for o: Node3D in lz._en_linea(lugar, d, largo, ancho, q):
		var t0: float = cuando.call(lz._plano(o.global_position - lugar).dot(d))
		lz._despues(t0, func() -> void: _cruza(lz, ctx, q, o, elem, Ver.SUBE + vuela - t0))
	if elem == "agua":
		for a: Node3D in suyos(lz, q, lugar, 40.0):
			var w: Vector3 = lz._plano(a.global_position - lugar)
			var x := w.dot(d)
			if a != q and (x < -0.6 or x > largo + 0.6 or (w - d * x).length() > ancho * 0.5 + 0.5):
				continue
			var t1: float = Ver.SUBE + vuela if a == q else float(cuando.call(x))
			lz._despues(t1, func() -> void:
				if is_instance_valid(a) and is_instance_valid(q) and not (a.get("ko") == true):
					apoya(lz, ctx, 1, [a])
					Ver.alivia(e, a, true))
	if elem == "fuego":
		var cam: Dictionary = mec["camino"]
		Ver.camino(e, q, lugar, q.global_position, float(cam["ancho"]), float(cam["s"]))
		for k in int(float(cam["s"]) / float(cam["cada"])):
			lz._despues(0.35 + k * float(cam["cada"]), func() -> void:
				if is_instance_valid(q):
					golpea(lz, ctx, lz._en_linea(lugar, d, largo, float(cam["ancho"]), q), float(cam["pct"])))


## Le pasó por encima a ese, y le quedan `falta_s` segundos para llegar a la mano.
static func _cruza(lz, ctx: Dictionary, q, o, elem: String, falta_s: float) -> void:
	if not _sirve(o) or not is_instance_valid(q):
		return
	var mec: Dictionary = ctx["mec"]
	Ver.lo_cruza(ctx["escena"], q, o, elem)
	golpea(lz, ctx, [o], float(mec["pct"]))
	match elem:
		"agua":
			_moja(lz, ctx, o, float(mec["moja"]))
		"rayo":
			pone(lz, ctx, o, {"tipo": "aturdido", "s": mec["aturde"]})
		"tierra":                                                # colgado del tótem, hasta quedar delante de él
			var falta: float = lz._plano(q.global_position - o.global_position).length() - 1.7
			if falta > 0.2:
				pone(lz, ctx, o, {"tipo": "atraido", "s": maxf(0.25, falta_s + 0.12), "valor": falta}, q.global_position, false)


## Cambió de clase, se fue o lo llaman: el tótem desaparece y vuelve a la mano.
static func deja(q) -> void:
	if is_instance_valid(q) and q.has_meta("totem") and is_instance_valid(q.get_meta("totem")):
		q.get_meta("totem").queue_free()


# ------------------------------------------------------------------ 2. los animales y las mezclas

## Lo que cambia si sale gigante: {pct, radio, porte}.
static func _tamano(ctx: Dictionary) -> Dictionary:
	return datos()["reglas"]["gigante"] if MEZCLAS[clampi(int(ctx["v"]), 0, 7)] == "gigante" else {"pct": 1.0, "radio": 1.0, "porte": 1.0}


static func _mezcla(ctx: Dictionary) -> String:
	var m: String = MEZCLAS[clampi(int(ctx["v"]), 0, 7)]
	return "" if m == "gigante" else m


## Los dos elementos se juntan en c. con_cara: enciende una cara si alcanzó a alguien.
static func reacciona(lz, ctx: Dictionary, cual: String, c: Vector3, con_cara := true) -> void:
	var q: Node3D = ctx["quien"]
	if cual == "" or not is_instance_valid(q):
		return
	var e: Node = ctx["escena"]
	var mz: Dictionary = datos()["mezclas"][cual]
	var r := float(mz["radio"])
	var L: Array = lz._en_circulo(c, r, q).filter(_sirve)
	if cual == "corriente":                                      # el agua lleva el rayo: también a los mojados que ya se alejaron
		for o in lz._en_circulo(c, float(mz["mojados"]), q):
			if _tiene(o, "mojado") and not o in L and _sirve(o):
				L.append(o)
	for o in L.duplicate():                                      # y a los que están atados con alguno
		if _tiene(o, "hilo"):
			for x in atados(lz, q):
				if not x in L:
					L.append(x)
	var est: Dictionary = mz.get("estado", {})
	var dur := float(mz.get("golpes", 1)) * float(mz.get("cada", 0.0)) if mz.has("cada") else float(est.get("s", 1.0)) * float(lz._mejora(ctx))
	Ver.mezcla(e, q, cual, c, r, L, dur)
	Ver.nombre_mezcla(e, c, str(mz["nombre"]), str(ctx["mec"].get("elem", mz["de"][1])))
	match cual:
		"iman":
			for i in L.size():
				var falta: float = lz._plano((L[i] as Node3D).global_position - c).length() - 0.9
				if falta > 0.1:
					pone(lz, ctx, L[i], {"tipo": "atraido", "s": 0.55, "valor": falta}, c, false)
			lz._despues(float(mz["retraso"]), func() -> void:
				if is_instance_valid(q):
					golpea(lz, ctx, L, float(mz["pct"]), est))
		"lava":
			for k in int(mz["golpes"]):
				lz._despues(0.05 + k * float(mz["cada"]), func() -> void:
					if is_instance_valid(q):
						golpea(lz, ctx, lz._en_circulo(c, r, q), float(mz["pct"])))
		_:
			golpea(lz, ctx, L, float(mz["pct"]), est, c)
	if cual in ["barro", "vapor"]:                               # el agua se gastó
		for o in L:
			var x := Estados.si_hay(o) if is_instance_valid(o) else null
			if x != null:
				x.quitar(["mojado"])
	if con_cara and q == lz.jugador and not bool(ctx["solo_visual"]) and not L.is_empty():
		suma_cara(lz)


static func _zorro(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var g := _tamano(ctx)
	var dir: Vector3 = ctx["dir"]
	var ini := q.global_position + dir * 0.9
	var metas := []
	var son := []                                                # a quién le toca en cada salto; "totem" = pasa por él
	var aca := ini
	if int(ctx["v"]) > 0:
		metas.append(_fijo(ctx["punto"]))
		son.append("totem")
		aca = ctx["punto"]
	var ya := []
	for i in int(mec["saltos"]):
		var o: Node3D = ctx["principal"] if i == 0 and metas.is_empty() and _sirve(ctx["principal"]) else lz._mas_cercano(aca, 6.5, ya, q)
		if o == null:
			break
		ya.append(o)
		metas.append(_sigue(o))
		son.append(o)
		aca = o.global_position
	if metas.is_empty():
		metas.append(_fijo(ctx["punto"]))
		son.append("nadie")
		aca = ctx["punto"]
	var antes: Vector3 = (metas[-2] as Callable).call() if metas.size() > 1 else ini
	var sale: Vector3 = lz._plano(aca - antes)
	metas.append(_fijo(Ver.pisa(lz, aca + (sale.normalized() if sale.length() > 0.2 else dir) * 2.6, aca.y)))
	Ver.zorro(lz, q, ini, metas, float(g["porte"]), func(i: int) -> void:
		if i >= son.size() or not is_instance_valid(q):
			return
		if son[i] is String:
			if son[i] == "totem":
				reacciona(lz, ctx, _mezcla(ctx), ctx["punto"])
		elif _sirve(son[i]):
			Ver.muerde_zorro(ctx["escena"], q, (son[i] as Node3D).global_position)
			golpea(lz, ctx, [son[i]], float(mec["pct"]) * float(g["pct"]), mec["estado"]))


static func _yak(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var g := _tamano(ctx)
	var dir: Vector3 = ctx["dir"]
	var c: Vector3 = ctx["punto"]
	var ini := q.global_position + dir * 1.0
	var largo := float(mec["alcance"])
	var falta := [_mezcla(ctx)]
	var adentro := float(datos()["mezclas"][falta[0]]["radio"]) if falta[0] != "" else -1.0      # a los que va a alcanzar la mezcla no los empuja: los sacaría de ahí
	if int(ctx["v"]) > 0:
		largo = maxf(largo, lz._plano(c - ini).length() + 3.0)
	var ya := {}
	Ver.yak(lz, q, ini, dir, largo, float(g["porte"]), func(pos: Vector3, _t: float) -> void:
		if not is_instance_valid(q):
			return
		if falta[0] != "" and (pos - c).dot(dir) >= -0.3:
			reacciona(lz, ctx, falta[0], c)
			falta[0] = ""
		for o in lz._en_circulo(pos + dir * 0.8 * float(g["porte"]), float(mec["ancho"]) * 0.5 * float(g["radio"]), q):
			if not ya.has(o) and _sirve(o):
				ya[o] = true
				_choca(lz, ctx, o, float(g["pct"]), lz._plano(o.global_position - c).length() > adentro))


static func _choca(lz, ctx: Dictionary, o: Node3D, k: float, empuja: bool) -> void:
	var q: Node3D = ctx["quien"]
	var dir: Vector3 = ctx["dir"]
	if not _tiene(o, "raton"):
		Ver.choca_yak(ctx["escena"], o)
		golpea(lz, ctx, [o], float(ctx["mec"]["pct"]) * k, ctx["mec"]["estado"] if empuja else {}, o.global_position - dir)
		return
	var patada := float(Progresion.habilidad_de(ARBOL + "__vuelvete_raton").get("mecanica", {}).get("patada", 150))      # el ratoncito sale como pelota
	pone(lz, ctx, o, {"tipo": "elevado", "s": 1.0, "valor": 3.4}, Vector3.INF, false)
	pone(lz, ctx, o, {"tipo": "empujado", "s": 0.9, "valor": 5.0}, o.global_position - dir, false)
	golpea(lz, ctx, [o], patada)
	Mal.pelota(ctx["escena"], q, o, dir, not _sirve(o))
	var e := Estados.si_hay(o) if is_instance_valid(o) else null
	if e != null:
		e.acorta("raton", 1.05)


static func _ballena(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var g := _tamano(ctx)
	var c := _sigue(ctx["principal"]) if int(ctx["v"]) == 0 and _sirve(ctx["principal"]) else _fijo(ctx["punto"])
	Ver.ballena(lz, q, c, ctx["dir"], float(g["porte"]), func(fin: Vector3) -> void:
		if not is_instance_valid(q):
			return
		var r := float(mec["radio"]) * float(g["radio"])
		var L: Array = lz._en_circulo(fin, r, q)
		golpea(lz, ctx, L, float(mec["pct"]) * float(g["pct"]))
		for o in L:
			_moja(lz, ctx, o, float(mec["moja"]))
		for a in suyos(lz, q, fin, r + 0.6):
			apoya(lz, ctx, 0, [a])
			Ver.alivia(ctx["escena"], a, true)
		if _mezcla(ctx) != "":
			lz._despues(0.12, func() -> void: reacciona(lz, ctx, _mezcla(ctx), ctx["punto"])))


static func _aguila(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var g := _tamano(ctx)
	var c := _fijo(ctx["punto"])
	if int(ctx["v"]) > 0:                                        # en el tótem, encima del que tenga más cerca
		var o: Node3D = lz._mas_cercano(ctx["punto"], regla("radio"), [], q)
		if o != null:
			c = _sigue(o)
	elif _sirve(ctx["principal"]):
		c = _sigue(ctx["principal"])
	Ver.aguila(lz, q, c, ctx["dir"], float(g["porte"]), func(fin: Vector3) -> void:
		if not is_instance_valid(q):
			return
		golpea(lz, ctx, lz._en_circulo(fin, float(mec["radio"]) * float(g["radio"]), q), float(mec["pct"]) * float(g["pct"]), mec["estado"])
		if _mezcla(ctx) != "":
			lz._despues(0.10, func() -> void: reacciona(lz, ctx, _mezcla(ctx), ctx["punto"])))


## Pasan los cuatro. A cada uno que alcanzan le caen los cuatro elementos; y si el tótem está en el camino, reacciona con los otros tres.
static func _estampida(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var dir: Vector3 = ctx["dir"]
	var o0 := q.global_position
	var lado := Vector3(dir.z, 0, -dir.x)
	var medio := float(mec["ancho"]) * 0.5
	var t = totem_de(q)
	var hay := [t != null and absf(lz._plano(t.lugar - o0).dot(lado)) <= medio and lz._plano(t.lugar - o0).dot(dir) > 0.0]
	var c: Vector3 = t.lugar if t != null else Vector3.ZERO
	var elem: String = t.elem if t != null else ""
	var ya := {}
	Ver.estampida(lz, q, dir, float(mec["alcance"]), func(pos: Vector3) -> void:
		if not is_instance_valid(q):
			return
		var va: float = lz._plano(pos - o0).dot(dir)
		if hay[0] and va >= lz._plano(c - o0).dot(dir):
			hay[0] = false
			var k := 0
			for x in ["rayo", "fuego", "tierra", "agua"]:
				if x != elem:
					var cual := mezcla_de(elem, x)
					lz._despues(0.36 * k, func() -> void: reacciona(lz, ctx, cual, c, false))
					k += 1
		for o in lz._enemigos(q):
			if ya.has(o) or not _sirve(o):
				continue
			var w: Vector3 = lz._plano((o as Node3D).global_position - o0)
			var x := w.dot(dir)
			if x < -0.5 or x > float(mec["alcance"]) + 0.5 or absf(w.dot(lado)) > medio + float(lz._radio(o)) or va < x - 0.8:
				continue
			ya[o] = true
			Ver.revienta(ctx["escena"], q, o)
			pone(lz, ctx, o, mec["estado"])
			for i in int(mec["golpes"]):
				lz._despues(0.09 * i, func() -> void: golpea(lz, ctx, [o], float(mec["pct"])))
			_moja(lz, ctx, o, 4.0)
			pone(lz, ctx, o, {"tipo": "quemado", "s": 3, "valor": 30}))


# ------------------------------------------------------------------ Gran espíritu

static func _gran(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	Ver.gran(ctx)
	lz._despues(LEVANTA, func() -> void:
		if not is_instance_valid(q) or not q.is_inside_tree():
			return
		var L := suyos(lz, q, q.global_position, float(mec["radio"]), true)
		for a in L:
			var caido: bool = a.get("ko") == true
			if a != q or not caido:
				apoya(lz, ctx, 0, [a])
			if caido and a != q and not bool(ctx["solo_visual"]) and a.has_method("poner_ko"):
				a.poner_ko(false)
			Ver.protege(a, q, float(mec["apoyos"][0]["duracion"])))


# ------------------------------------------------------------------ 3. las maldiciones

## Cuántas distintas le puso `q`.
static func cuantas(o, q) -> int:
	var e := Estados.si_hay(o) if is_instance_valid(o) else null
	if e == null:
		return 0
	var n := 0
	for m in MALDICIONES:
		if e.tiene(m) and e.activos[m].get("quien") == q:
			n += 1
	return n


## Los que tienen alguna suya a esa distancia.
static func malditos(lz, q: Node3D, r: float) -> Array:
	return lz._en_circulo(q.global_position, r, q).filter(func(o) -> bool: return cuantas(o, q) > 0)


## Se la pone, y si es la segunda distinta que tiene (o la tercera, o la cuarta), enciende una cara.
static func _maldice(lz, ctx: Dictionary, o, est: Dictionary, desde := Vector3.INF) -> Estados:
	var q: Node3D = ctx["quien"]
	var antes := cuantas(o, q)
	var e := pone(lz, ctx, o, est, desde)
	if e != null and e.tiene(str(est["tipo"])):
		e.activos[str(est["tipo"])]["ctx"] = ctx
		if antes >= 1 and cuantas(o, q) > antes and q == lz.jugador and not bool(ctx["solo_visual"]):
			suma_cara(lz)
	return e


static func _cuervo(lz, ctx: Dictionary) -> void:
	var o = ctx["principal"]
	if not _sirve(o):
		return
	Mal.vuela_cuervo(ctx["escena"], ctx["quien"], o)
	lz._despues(Mal.LLEGA_CUERVO, func() -> void:
		if _sirve(o) and is_instance_valid(ctx["quien"]):
			_maldice(lz, ctx, o, ctx["mec"]["estado"])
			golpea(lz, ctx, [o], float(ctx["mec"]["pct"])))


## Lo llama Estados en cada cuadro, en todas las pantallas: cada vez que el maldito ataca, el cuervo lo pica. El daño lo hace solo el juego del que lo puso.
static func mira_el_cuervo(e: Estados, d: Dictionary) -> void:
	var o: Node3D = e.objetivo
	var ataca := false
	if o.get("_t_telegr") != null:                               # un monstruo: su golpe, su ataque especial o su tiro
		var ahora: bool = float(o._t_telegr) >= 0.0
		for k in ["_especial", "_tiro"]:
			var x = o.get(k)
			ahora = ahora or (x != null and is_instance_valid(x) and x.has_method("ocupado") and x.ocupado())
		ataca = ahora and not bool(d.get("atacando", true))
		d["atacando"] = ahora
	else:                                                        # un jugador o un bot: cuántos golpes y habilidades le vimos hacer
		var n := int(o.get("_ataques") if o.get("_ataques") != null else (o.get("golpes") if o.get("golpes") != null else 0)) + int(o.get_meta("lanzo", 0))
		ataca = d.has("vistos") and n > int(d["vistos"])
		d["vistos"] = n
	var ya: float = e._ahora()
	if not ataca or ya - float(d.get("pico", -9.0)) < PICA_CADA:
		return
	d["pico"] = ya
	e.pica()
	var ctx: Dictionary = d.get("ctx", {})
	if ctx.is_empty() or bool(ctx["solo_visual"]) or not is_instance_valid(ctx["lanzador"]):
		return
	ctx["lanzador"]._despues(0.18, func() -> void:
		if _sirve(o) and is_instance_valid(ctx["lanzador"]):
			golpea(ctx["lanzador"], ctx, [o], float(ctx["mec"]["pct"])))


static func _raton(lz, ctx: Dictionary) -> void:
	var o = ctx["principal"]
	if not _sirve(o):
		return
	Mal.orbe(ctx["escena"], ctx["quien"], o)
	lz._despues(Mal.LLEGA_ORBE, func() -> void:
		if not _sirve(o) or not is_instance_valid(ctx["quien"]):
			return
		var mec: Dictionary = ctx["mec"]
		var dato = o.get("datos")
		var rango := str(dato.get("rango", "normal")) if dato is Dictionary else "normal"
		if rango == "jefe":
			Kit.texto(ctx["escena"], Mal.coronilla(o) + Vector3(0, 0.5, 0), "¡Es muy grande!", Mal.ROSA, 48, 1.0)
			pone(lz, ctx, o, mec["jefe"])
		else:
			var est: Dictionary = mec["estado"].duplicate()
			if rango != "normal":
				est["s"] = float(est["s"]) * 0.6                 # a los minijefes les dura menos
			_maldice(lz, ctx, o, est)
		golpea(lz, ctx, [o], float(mec["pct"])))


static func _sombra(lz, ctx: Dictionary) -> void:
	var o = ctx["principal"]
	if not _sirve(o):
		return
	Mal.clavos(ctx["escena"], ctx["quien"], o, func(i: int) -> void:
		if _sirve(o) and is_instance_valid(ctx["quien"]):
			if i == 0:
				_maldice(lz, ctx, o, ctx["mec"]["estado"], (o as Node3D).global_position)
			golpea(lz, ctx, [o], float(ctx["mec"]["pct"])))


static func _hilo(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	if not _sirve(ctx["principal"]):
		return
	var L := [ctx["principal"]]
	while L.size() < int(mec["max_objetivos"]):
		var o: Node3D = lz._mas_cercano((ctx["principal"] as Node3D).global_position, float(mec["radio"]), L, q)
		if o == null:
			break
		L.append(o)
	Mal.tira_hilo(ctx["escena"], q, L[0])
	for i in L.size():
		lz._despues(0.18 + 0.10 * i, func() -> void:
			if _sirve(L[i]) and is_instance_valid(q):
				_maldice(lz, ctx, L[i], mec["estado"])
				golpea(lz, ctx, [L[i]], float(mec["pct"])))


static func atados(lz, q) -> Array:
	return lz._enemigos(q).filter(func(o) -> bool: return _tiene(o, "hilo") and Estados.si_hay(o).activos["hilo"].get("quien") == q and _sirve(o))


static var _repartiendo := false

## Le hizo `d` a uno: una parte les llega a los que están atados con él (su golpe normal, sus habilidades y las mezclas).
static func al_pegar(lz, o, d: int) -> void:
	if _repartiendo or d <= 0 or not _tiene(o, "hilo") or Estados.si_hay(o).activos["hilo"].get("quien") != lz.jugador:
		return
	var parte := float(Progresion.habilidad_de(ARBOL + "__hilo_maldito").get("mecanica", {}).get("reparte", 35)) / 100.0
	var ve: bool = lz._ahora() - float(lz.chaman.get("corrio", -1.0)) > 0.10
	if ve:
		lz.chaman["corrio"] = lz._ahora()
	_repartiendo = true
	for x in atados(lz, lz.jugador):
		if x != o:
			x.recibir_golpe(maxi(1, int(d * parte)))
			if ve and is_instance_valid(x):
				Mal.corre_por_el_hilo(lz._escena(), o, x)
	_repartiendo = false


## Todo lo maldito revienta: un golpe por cada maldición, más fuertes mientras más distintas tenga.
static func _ojos(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	Mal.lechuza(lz, q, malditos(lz, q, float(mec["radio"])))
	lz._despues(Mal.MIRA_LECHUZA + 0.10, func() -> void:
		if not is_instance_valid(q):
			return
		var L := malditos(lz, q, float(mec["radio"]) + 2.0)
		for i in L.size():
			var o: Node3D = L[i]
			var n := cuantas(o, q)
			lz._despues(0.07 * i, func() -> void:
				if not _sirve(o) or not is_instance_valid(q):
					return
				Mal.estalla(ctx["escena"], q, o, n)
				if not bool(ctx["solo_visual"]) or not lz._es_remoto(o):
					Estados.de(o).quitar(MALDICIONES, not bool(ctx["solo_visual"]))
				if n >= 3:
					pone(lz, ctx, o, mec["estado"])
				for k in n:
					lz._despues(0.05 * k, func() -> void: golpea(lz, ctx, [o], float(mec["pct"]) + float(mec["mas"]) * (n - 1)))))


# ------------------------------------------------------------------ las pasivas

## Maldición sobre maldición: cuánto más le duele todo lo suyo a ese enemigo.
static func mult(lz, o) -> float:
	if not lz._pasiva("maldicion_sobre_maldicion"):
		return 1.0
	var n := cuantas(o, lz.jugador)
	if n <= 0:
		return 1.0
	lz._brilla("maldicion_sobre_maldicion")
	return 1.0 + lz._pv("maldicion_sobre_maldicion") / 100.0 * n


## Su golpe normal: el tótem de fuego lo enciende, y el hilo lo reparte.
static func golpe_basico(lz, o, d: int) -> int:
	d = int(round(d * mult(lz, o)))
	arde(lz, o)
	al_pegar(lz, o, d)
	return d


## Cerca de un tótem de fuego (suyo o de un aliado) los golpes queman.
static func arde(lz, o) -> void:
	var a: float = lz.mejora_valor("arde")
	if a <= 0.0 or not is_instance_valid(o):
		return
	var e := Estados.de(o)
	if e != null and not (e.tiene("quemado") and float(e.activos["quemado"]["hasta"]) - e._ahora() > 2.2):
		e.aplicar("quemado", 3.0, a / 100.0 * lz._poder(), lz.jugador.global_position, lz.jugador)


static func _pasiva_suya(slug: String) -> Dictionary:
	return Progresion.habilidad_de(ARBOL + "__" + slug).get("mecanica", {})


## En cada cuadro: Paso de espíritu, cuando le queda poca vida.
static func vigila(lz) -> void:
	var j: Node3D = lz.jugador
	if not is_instance_valid(j) or j.ko or j.vida < 0.0 or not lz._pasiva("paso_de_espiritu") or lz._ahora() < float(lz.chaman.get("paso", 0.0)):
		return
	var mec := _pasiva_suya("paso_de_espiritu")
	if j.vida > float(mec["bajo"]) / 100.0 * j.vida_max():
		return
	lz.chaman["paso"] = lz._ahora() + float(mec["espera"])
	lz._poner_mejoras({"velocidad": lz._pv("paso_de_espiritu"), "hecho_luz": 50.0}, float(mec["duracion"]))
	lz._brilla("paso_de_espiritu")
	ejecutar(lz, j, ARBOL + "__paso_de_espiritu", mec, false)


## Lo que recibe mientras es de luz.
static func al_recibir(lz, d: float) -> float:
	return d * (1.0 - lz.mejora_valor("hecho_luz") / 100.0)


## El Gran espíritu (suyo o de un aliado) lo está cuidando, y ese golpe lo habría tirado.
static func no_cayo(lz) -> void:
	if lz._ahora() < float(lz.chaman.get("no_cae", 0.0)):
		return
	lz.chaman["no_cae"] = lz._ahora() + 1.0
	Ver.no_cae(lz._escena(), lz.jugador)


## Iba a caer: ¿lo salva la Vuelta del otro lado? (contra monstruos lo decide este juego; entre jugadores, el servidor avisa)
static func vuelta(lz) -> bool:
	if not lz._pasiva("vuelta_del_otro_lado") or lz._ahora() < float(lz.chaman.get("vuelta", 0.0)):
		return false
	vuelta_usada(lz)
	return true


static func vuelta_usada(lz) -> void:
	var mec := _pasiva_suya("vuelta_del_otro_lado")
	lz.chaman["vuelta"] = lz._ahora() + float(mec["espera"])
	ejecutar(lz, lz.jugador, ARBOL + "__vuelta_del_otro_lado", mec, false)


## Cae, su espíritu se asoma y vuelve; al volver aparta a los que tenga encima.
static func _del_otro_lado(lz, ctx: Dictionary) -> void:
	var q: Node3D = ctx["quien"]
	var mec: Dictionary = ctx["mec"]
	var e: Node = ctx["escena"]
	var dur := float(mec["duracion"])
	var mio: bool = q == lz.jugador
	if mio:
		lz.cortar_casteo()
		lz._poner_mejoras({"invulnerable": 1.0}, dur + 1.0)
	else:
		q.set_meta("cae_hasta", Time.get_ticks_msec() + int(dur * 1000.0))      # el servidor no lo da por caído: jugador_remoto.gd lo deja en el suelo hasta entonces
	q.poner_ko(true)
	Ver.alma(e, q, dur)
	lz._despues(dur, func() -> void:
		if not is_instance_valid(q) or not q.is_inside_tree():
			return
		q.poner_ko(false)
		Ver.vuelve_del_otro_lado(e, q, float(mec["radio"]))
		if mio:
			q.curar(int(lz._pv("vuelta_del_otro_lado") / 100.0 * q.vida_max()))
			lz._brilla("vuelta_del_otro_lado")
		golpea(lz, ctx, lz._en_circulo(q.global_position, float(mec["radio"]), q), float(mec["pct"]), {"tipo": "empujado", "s": 0.4, "valor": 2.0}))


## Al empezar con otra clase (o al devolver la prestada).
static func deja_todo(lz) -> void:
	deja(lz.jugador)
	lz.chaman = {}
