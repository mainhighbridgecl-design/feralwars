extends RefCounted
## PALADÍN (28 dic 2026): lo propio de la clase del Mastín tibetano, fuera del motor común. La pueden elegir también el Rottweiler y el Pastor alemán. Los datos los pone
## herramientas/paladin_datos.py; cómo se ve cada una, recetas_paladin.gd. Lo llaman lanzador.gd, sincronia.gd (lo que llega de otros) y las recetas.
##
## - Escudo: la Puerta voladora va y vuelve; con la tranca echada, algunos golpes no entran; el Aldabazo devuelve parte del daño al que pega de cerca. Puerta maciza (pasiva) suma
##   su defensa a los golpes con la puerta.
## - Gran Cruz: Luz del farol cura al que esté peor; Gran cruz pega en los cuatro brazos y se paga con vida; Cae la cumbre persigue al que eligió. Fe (pasiva): contra la Oscuridad.
## - Devoción: la Cordada pasa la mitad del daño de sus aliados a él (la reparte repartir_cubierto, la misma de Cubrir aliado del Guardián); el Refugio frena lo que viene de lejos;
##   el Sacrificio cambia vida por daño; el Canto de la montaña bendice y maldice al azar.
## Vale igual contra monstruos, bots y jugadores (a los jugadores el daño les llega por la red, y el servidor pone sus topes: gatos_vs_perros.lua).

const Kit := preload("res://juego3d/habilidades/kit.gd")
const Ver := preload("res://juego3d/habilidades/recetas_paladin.gd")

const CON_LA_PUERTA := ["mastin_tibetano__portazo", "mastin_tibetano__puerta_voladora", "mastin_tibetano__cinco_portazos"]
## Las mejoras que suben con el rango, y hasta dónde (las de las demás clases no suben).
const SUBEN := {"tranca": 55.0, "refleja": 75.0, "refugio": 65.0, "sacrificio": 8.0, "arde": 60.0}      # arde: el tótem de fuego del Chamán (chaman.gd)
const DE_CERCA := 3.6                  # hasta aquí un golpe es de cerca: el Aldabazo lo devuelve
const DE_LEJOS := 4.0                  # desde aquí es de lejos: el Refugio lo frena
const TOPE_REFLEJO := 1.5              # lo más que devuelve de una vez, en veces su poder...
const TOPE_REFLEJO_PVP := 1.0          # ...y a otro jugador
const SE_MOVIO := 0.7                  # bloques: caminar corta el Canto


# ------------------------------------------------------------------ mejoras

## Lo mismo que trae la habilidad, con las del Paladín multiplicadas por su rango.
static func con_rango(m: Dictionary, k: float) -> Dictionary:
	var r := {}
	for q in m:
		r[q] = minf(float(m[q]) * k, float(SUBEN[q])) if SUBEN.has(q) else m[q]
	return r


## Paga con vida: `pct` % de la que tiene en total. Nunca baja de 1.
static func pagar(lz, pct: float) -> void:
	var j: Node3D = lz.jugador
	if j.ko or pct <= 0.0:
		return
	if j.vida < 0.0:
		j.vida = j.vida_max()
	j.vida = maxf(minf(j.vida, 1.0), j.vida - pct / 100.0 * j.vida_max())
	j.vida_cambiada.emit(int(j.vida), j.vida_max())


## Es del juego quien la lanza (no uno de la red): lo que pasa al soltarla.
static func al_lanzar(lz, id: String, mec: Dictionary, ctx: Dictionary) -> void:
	if not mec.has("canta"):
		callar(lz)
	if mec.has("cuesta_vida"):
		pagar(lz, float(mec["cuesta_vida"]))
	if mec.has("cuesta_golpe"):
		lz.paladin["cuesta_golpe"] = float(mec["cuesta_golpe"])
	if mec.has("quieto") and not mec.has("canta"):
		_quieto(lz, float(mec["quieto"]), ctx)


## Se queda en el lugar; un control o una caída lo sueltan antes.
static func _quieto(lz, s: float, ctx: Dictionary) -> void:
	var j: Node3D = lz.jugador
	j.control_externo = true
	var v := Vela.new()
	v.lz = lz
	v.ctx = ctx
	v.queda = s
	lz.add_child(v)


class Vela extends Node:
	var lz = null
	var ctx := {}
	var queda := 0.0

	func _process(dt: float) -> void:
		queda -= dt
		var j = lz.jugador if is_instance_valid(lz) else null
		if j == null or not is_instance_valid(j):
			queue_free()
			return
		if j.ko or not j.puede_atacar_estados:
			ctx["cortada"] = true
			queda = 0.0
		if queda <= 0.0:
			j.control_externo = false
			queue_free()


# ------------------------------------------------------------------ daño que hace

## Multiplica el daño de sus habilidades: Puerta maciza y Fe.
static func mult(lz, ctx: Dictionary, o: Node3D) -> float:
	var m := 1.0
	if str(ctx["id"]) in CON_LA_PUERTA and lz._pasiva("puerta_maciza"):
		m *= 1.0 + float(lz.progreso.valores()["reduccion_golpes"]) * lz._pv("puerta_maciza") / 100.0
		lz._brilla("puerta_maciza")
	m *= fe(lz, o)
	if ctx["mec"].has("pvp") and lz._es_remoto(o):
		m *= float(ctx["mec"]["pvp"]) / 100.0
	return m


## Fe: más daño a lo que es de Oscuridad.
static func fe(lz, o) -> float:
	if not lz._pasiva("fe") or not de_oscuridad(o):
		return 1.0
	lz._brilla("fe")
	return 1.0 + lz._pv("fe", "b") / 100.0


static func de_oscuridad(o) -> bool:
	var d = o.get("datos") if o != null and is_instance_valid(o) else null
	return d is Dictionary and (str(d.get("elemento", "")) == "oscuridad" or d.has("sombra"))


## Golpe normal (lanzador.al_atacar): Fe y Sacrificio.
static func golpe_basico(lz, obj: Node3D, d: float) -> float:
	callar(lz)
	d *= fe(lz, obj)
	var s: float = lz.mejora_valor("sacrificio")
	var j: Node3D = lz.jugador
	if s > 0.0 and j.vida > 0.05 * j.vida_max():          # con el último aliento ya no le queda qué dar
		d += s / 100.0 * j.vida_max()
		pagar(lz, float(lz.paladin.get("cuesta_golpe", 2.0)))
		Ver.latido(lz._escena(), j, obj)
	return d


# ------------------------------------------------------------------ daño que le hacen

## Lo que queda del golpe; 0 = no entró. efecto: viene de otro golpe (espinas, veneno, un reflejo): ni se bloquea ni se devuelve, o dos paladines se lo pasarían para siempre.
## Vale para cualquiera que lleve la mejora: el Refugio también cubre a los aliados.
static func al_recibir(lz, d: float, de: Node3D, efecto := false) -> float:
	var j: Node3D = lz.jugador
	var hay := de != null and is_instance_valid(de)
	var lejos: float = lz._plano(de.global_position - j.global_position).length() - lz._radio(de) if hay else 0.0
	if hay and lz._pasiva("fe") and de_oscuridad(de):
		d *= 1.0 - minf(lz._pv("fe", "b"), 50.0) / 100.0
		lz._brilla("fe")
	if efecto:
		return d
	var refleja: float = lz.mejora_valor("refleja")
	if refleja > 0.0 and hay and lejos <= DE_CERCA and de.has_method("recibir_golpe"):
		var remoto: bool = lz._es_remoto(de)
		var vuelve := maxi(1, int(minf(d * refleja / 100.0, lz._poder() * (TOPE_REFLEJO_PVP if remoto else TOPE_REFLEJO))))
		Ver.devuelve(lz._escena(), j, de)
		de.recibir_golpe(vuelve)
	if lz.mejora_valor("tranca") > 0.0 and randf() < lz.mejora_valor("tranca") / 100.0:
		Ver.bloquea(lz._escena(), j, de)
		Kit.texto(lz._escena(), j.global_position + Vector3(0, 2.4, 0), "¡Bloqueado!", Color(1.0, 0.9, 0.5), 48)
		return 0.0
	if lejos > DE_LEJOS and lz.mejora_valor("refugio") > 0.0:
		d *= 1.0 - lz.mejora_valor("refugio") / 100.0
		Ver.bloquea(lz._escena(), j, de, true)
	return d


# ------------------------------------------------------------------ aliados

## A quiénes les llega: los que están cerca y de pie; con «detras», los que no tiene por delante; con «max_aliados», los más cercanos.
static func aliados(lz, mec: Dictionary, centro: Vector3, frente: Vector3) -> Array:
	var r := []
	for a in lz._aliados(lz.jugador):
		if a == lz.jugador or a.get("ko") == true:
			continue
		var v: Vector3 = lz._plano(a.global_position - centro)
		if v.length() > float(mec.get("radio", 3)) or (mec.get("detras", false) and v.length() > 1.0 and v.normalized().dot(frente) > 0.35):
			continue
		r.append([v.length(), a])
	r.sort_custom(func(x, y) -> bool: return x[0] < y[0])
	return r.slice(0, int(mec.get("max_aliados", 99))).map(func(x): return x[1])


## Luz del farol: el que tenga menos vida de los suyos, él incluido.
static func el_que_esta_peor(lz, mec: Dictionary, quien: Node3D) -> Node3D:
	var mejor := quien
	var menos := _vida(quien)
	var lista: Array = lz.get_tree().get_nodes_in_group("aliado_combate")
	if quien != lz.jugador and quien in lista:
		lista.append(lz.jugador)                       # lo lanza un aliado mío: puede ser para mí
	for a in lista:
		if a == quien or not is_instance_valid(a) or a.get("ko") == true or lz._plano(a.global_position - quien.global_position).length() > float(mec.get("alcance", 6)) + 0.5:
			continue
		var v := _vida(a)
		if v < menos - 0.01:
			mejor = a
			menos = v
	return mejor


static func _vida(o: Node3D) -> float:
	var total := float(o.vida_max()) if o.has_method("vida_max") else float(o.get("vm") if o.get("vm") != null else 1.0)
	return 1.0 if float(o.vida) < 0.0 else float(o.vida) / maxf(1.0, total)


# ------------------------------------------------------------------ Puerta voladora

## Sale derecho, golpea a cada uno cuando le llega, y vuelve adonde esté él golpeando otra vez a los que haya en el camino.
static func puerta_voladora(lz, ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var q: Node3D = ctx["quien"]
	var largo := float(mec.get("alcance", 8))
	var ancho := float(mec.get("ancho", 1.4))
	lz._despues(float(ctx["t_impacto"]), func() -> void:
		if not is_instance_valid(q):
			return
		var de := q.global_position
		var lejos: Vector3 = de + ctx["dir"] * largo
		_pasa(lz, ctx, de, lejos, ancho, Ver.IDA, float(mec.get("pct", 100)))
		lz._despues(Ver.IDA + Ver.GIRA, func() -> void:
			if is_instance_valid(q):
				_pasa(lz, ctx, lejos, q.global_position, ancho, Ver.VUELTA, float(mec.get("vuelve", 50)))))


static func _pasa(lz, ctx: Dictionary, de: Vector3, a: Vector3, ancho: float, dura: float, pct: float) -> void:
	var v: Vector3 = lz._plano(a - de)
	var largo := maxf(v.length(), 0.1)
	for o in lz._en_linea(de, v / largo, largo, ancho, ctx["quien"]):
		var cuando := clampf(lz._plano(o.global_position - de).length() / largo, 0.0, 1.0) * dura
		lz._despues(cuando, func() -> void:
			if is_instance_valid(o):
				lz._golpear_varios(ctx, [o], pct))


# ------------------------------------------------------------------ Gran cruz

static func gran_cruz(lz, ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var q: Node3D = ctx["quien"]
	var golpes := int(mec.get("golpes", 1))
	for g in golpes:
		lz._despues(float(ctx["t_impacto"]) + g * float(mec.get("cada", 0.35)), func() -> void:
			if is_instance_valid(q) and not ctx.get("cortada", false):
				lz._golpear_varios(ctx, en_cruz(lz, q.global_position, ctx["dir"], float(mec.get("alcance", 5)), float(mec.get("ancho", 2)), q), float(mec.get("pct", 0)), g == golpes - 1))


## Los que pisan alguno de los cuatro brazos.
static func en_cruz(lz, c: Vector3, dir: Vector3, largo: float, ancho: float, q: Node3D) -> Array:
	var lado := Vector3(dir.z, 0, -dir.x)
	var r := []
	for o in lz._enemigos(q):
		var v: Vector3 = lz._plano(o.global_position - c)
		var a := absf(v.dot(dir))
		var b := absf(v.dot(lado))
		var suyo: float = lz._radio(o)
		if (a <= largo + suyo and b <= ancho / 2.0 + suyo) or (b <= largo + suyo and a <= ancho / 2.0 + suyo):
			r.append(o)
	return r


# ------------------------------------------------------------------ Cae la cumbre

## Lo sigue mientras cae: caminar no alcanza para salvarse.
static func cae_la_cumbre(lz, ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var q: Node3D = ctx["quien"]
	lz._despues(float(ctx["t_impacto"]), func() -> void:
		if not is_instance_valid(q):
			return
		var o = ctx["principal"]
		if o == null or not is_instance_valid(o) or not o.is_in_group("objetivo_combate") or o.get("ko") == true \
				or lz._plano(o.global_position - q.global_position).length() > float(mec.get("alcance", 8)) + 5.0:
			return
		lz._golpear_varios(ctx, [o], float(mec.get("pct", 0))))


# ------------------------------------------------------------------ Canto de la montaña

## Deja de cantar (se movió, pegó, lanzó otra, lo aturdieron).
static func callar(lz) -> void:
	var c = lz.paladin.get("canto")
	if c is Dictionary and not c.get("cortada", false):
		c["cortada"] = true
		lz.paladin.erase("canto")
		Ver.se_calla(lz.jugador)


## Una bendición y una maldición por estrofa. Las elige un dado que sale de hacia dónde mira: en todas las pantallas toca la misma.
static func cantar(lz, ctx: Dictionary) -> void:
	var mec: Dictionary = ctx["mec"]
	var q: Node3D = ctx["quien"]
	var solo: bool = ctx["solo_visual"]
	var bendice: Array = mec["canta"]["bendice"]
	var maldice: Array = mec["canta"]["maldice"]
	var cada := float(mec.get("cada", 1.5))
	var estrofas := int(round(float(mec.get("duracion", 6)) / cada))
	if not solo:
		callar(lz)
		lz.paladin["canto"] = ctx
		var a := Atril.new()
		a.lz = lz
		a.ctx = ctx
		a.queda = float(ctx["t_impacto"]) + (estrofas - 1) * cada + 0.1
		a.calla = func() -> void: callar(lz)
		lz.add_child(a)
	for g in estrofas:
		lz._despues(float(ctx["t_impacto"]) + g * cada, func() -> void:
			if not is_instance_valid(q) or q.get("ko") == true or ctx.get("cortada", false):
				return
			var cual := dado(ctx, g, 0, bendice.size())
			var m: Dictionary = maldice[dado(ctx, g, 1, maldice.size())]
			var malos: Array = lz._en_circulo(q.global_position, float(mec.get("radio", 6)), q)
			var suyo := ctx.duplicate()
			suyo["mec"] = mec.duplicate()
			suyo["mec"]["estado"] = m
			lz._golpear_varios(suyo, malos, float(mec.get("pct", 0)))
			Ver.estrofa(ctx, g, bendice[cual], m, malos)
			if solo:
				return
			bendecir(lz, bendice[cual], lz._mejora(ctx))
			for a in aliados(lz, mec, q.global_position, ctx["dir"]):
				Red.apoyo_habilidad(str(ctx["id"]), str(a.get("id")), cual))


## Mientras canta: si camina, lo aturden o cae, se corta.
class Atril extends Node:
	var lz = null
	var ctx := {}
	var queda := 0.0
	var calla := Callable()

	func _process(dt: float) -> void:
		queda -= dt
		var j = lz.jugador if is_instance_valid(lz) else null
		if j == null or not is_instance_valid(j) or ctx.get("cortada", false):
			queue_free()
		elif j.ko or not j.puede_atacar_estados or lz._plano(j.global_position - ctx["desde"]).length() > SE_MOVIO:
			calla.call()
			queue_free()
		elif queda <= 0.0:                              # ya cantó la última
			lz.paladin.erase("canto")
			queue_free()


static func dado(ctx: Dictionary, g: int, cual: int, caras: int) -> int:
	if not ctx.has("dado"):
		ctx["dado"] = posmod(roundi(atan2(ctx["dir"].x, ctx["dir"].z) / TAU * 48.0), 48)
	var azar := RandomNumberGenerator.new()
	azar.seed = hash([ctx["dado"], g, cual, 7])
	return azar.randi() % caras


## Una bendición sobre el jugador de este juego: la suya, o la que le cantó un aliado (sincronia.gd).
static func bendecir(lz, b: Dictionary, k: float, cu := 1.0) -> void:
	var j: Node3D = lz.jugador
	if j.ko:
		return
	if b.has("cura"):
		j.curar(int(float(b["cura"]) / 100.0 * j.vida_max() * k * cu))
	if b.has("mejora"):
		for q in b["mejora"]:                                   # si ya tenía una mejor, se queda con esa
			if lz.mejora_valor(q) <= float(b["mejora"][q]):
				lz._poner_mejoras({q: b["mejora"][q]}, float(b.get("s", 6)))
	if b.get("quita_estados", false):
		var e := Estados.si_hay(j)
		if e:
			e.quitar_malos()
	Kit.texto(lz._escena(), j.global_position + Vector3(0, 2.5, 0), str(b["nombre"]), Color(1.0, 0.88, 0.5), 42, 1.2)
