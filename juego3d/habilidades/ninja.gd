extends RefCounted
## Husky siberiano = NINJA (aprobado por el dueño, 12 dic 2026). Lo propio de la clase, fuera del motor común:
## - Marcas de VENENO DE SAPO: cada marca quita 1% de la vida máxima del enemigo en 4 s (6 s con Veneno concentrado).
##   Con 5 marcas estalla de golpe todo el veneno que quedaba (+25% con Veneno concentrado) y aturde 1 s; después el
##   enemigo queda 6 s inmune a ese aturdimiento. Contra jefes cada marca hace como mucho 3 × el ataque del ninja.
##   Igual contra monstruos, bots y jugadores (a un jugador el veneno le llega por la red, como golpes).
## - Arma doble del ataque básico (Maestro de armas, pasiva de clase): shuriken a distancia (80%, deja 1 marca) y
##   ninjatō de cerca (90% + hasta 30% según la vida que le falta al enemigo; cada golpe +2% de velocidad de ataque,
##   hasta 5 cargas que duran 4 s). El cambio es automático según la distancia (jugador3d.atacar).
## - Iaidō, Kawarimi, Pacto sombra, Sombra veloz y Golpe al indefenso (los llama lanzador.gd).

const Kit := preload("res://juego3d/habilidades/kit.gd")
const EstadosH := preload("res://juego3d/habilidades/estados.gd")
const DEL_HUSKY := "res://juego3d/habilidades/recetas_husky.gd"      # con su esqueleto, lo dibuja con lo suyo (sin preload: se cargan entre ellos)

const MARCA_S := 4.0
const MARCA_S_CONCENTRADO := 6.0
const PCT_MARCA := 0.01                 # de la vida máxima del enemigo, por marca
const MARCAS_ESTALLA := 5
const EXTRA_CONCENTRADO := 1.25
const ATURDE_S := 1.0
const INMUNE_ATURDIR_S := 6.0
const TOPE_JEFE := 3.0                  # × ataque del ninja por marca, contra jefes
const PCT_SHURIKEN := 0.8
const PCT_NINJATO := 0.9
const EXTRA_NINJATO := 0.3              # máximo, con el enemigo a 30% de vida o menos
const VEL_POR_CARGA := 2.0              # % de velocidad de ataque por golpe de ninjatō
const CARGAS_MAX := 5
const CARGAS_S := 4.0
const ALCANCE_SHURIKEN := 5.4           # 60% del arco (9)
const ALCANCE_NINJATO := 1.6
const RAMA_SOMBRA := ["husky_siberiano__kawarimi", "husky_siberiano__kunai_con_cuerda", "husky_siberiano__pacto_sombra"]

const VERDE := [Color(0.36, 0.82, 0.3), Color(0.55, 0.95, 0.35), Color(0.25, 0.6, 0.22)]
const PLATA := [Color(0.82, 0.85, 0.9), Color(0.62, 0.65, 0.72), Color(1, 1, 1)]
const ROJO := [Color(0.85, 0.12, 0.12), Color(1.0, 0.3, 0.25)]


static func es_ninja(raza: String) -> bool:
	return raza == "husky_siberiano" or raza == "perro_husky_siberiano"


# ------------------------------------------------------------------ marcas de veneno de sapo

## Nodo hijo del enemigo con sus marcas: cada una se va comiendo su veneno; con 5 estallan.
class Marcas extends Node3D:
	var objetivo: Node3D = null
	var marcas: Array = []              # [hasta, por_segundo, resto]
	var acum := 0.0
	var inmune_aturdir_hasta := 0.0
	var _icono: Node3D = null
	var _n_icono := -1
	var del_husky := false              # las puso el Husky con esqueleto: son sapitos de verdad

	func _ahora() -> float:
		return Time.get_ticks_msec() / 1000.0

	func _process(dt: float) -> void:
		if objetivo == null or not is_instance_valid(objetivo) or objetivo.get("ko") == true \
				or (objetivo.get("vida") != null and float(objetivo.get("vida")) <= 0.0):
			_limpiar()
			return
		var ahora := _ahora()
		var i := marcas.size() - 1
		while i >= 0:
			var m: Array = marcas[i]
			var d := minf(float(m[2]), float(m[1]) * dt)
			m[2] = float(m[2]) - d
			acum += d
			if float(m[0]) <= ahora or float(m[2]) <= 0.0:
				marcas.remove_at(i)
			i -= 1
		if acum >= 1.0:
			var n := int(acum)
			acum -= n
			objetivo.recibir_golpe(n)
		_dibujar()

	func _limpiar() -> void:
		marcas.clear()
		_dibujar()

	## Ranitas verdes sobre la cabeza, una por marca.
	func _dibujar() -> void:
		var n := marcas.size()
		if n == _n_icono:
			return
		_n_icono = n
		if is_instance_valid(_icono):
			_icono.queue_free()
		_icono = null
		if n == 0:
			return
		var raiz := Kit.Cartel.new()
		for k in n:
			if del_husky:
				var suyo: MeshInstance3D = load(DEL_HUSKY).pieza("Sapo")
				suyo.scale = Vector3.ONE * 0.27
				suyo.position = Vector3((k - (n - 1) / 2.0) * 0.32, 0, 0)
				suyo.rotation = Vector3(0, 0.22 * sin(k * 2.4), 0)
				raiz.add_child(suyo)
				continue
			var sapo := Kit.vox([[-1, 0, 0, 3, 2, 1, VERDE[0]], [-1, 2, 0, 1, 1, 1, VERDE[1]], [1, 2, 0, 1, 1, 1, VERDE[1]]], 0.07)
			sapo.position = Vector3((k - (n - 1) / 2.0) * 0.28, 0, 0)
			raiz.add_child(sapo)
		var alto = objetivo.get("datos").get("alto", 2.0) if objetivo.get("datos") is Dictionary else 2.0
		raiz.position = Vector3(0, float(alto) + 0.55, 0)
		add_child(raiz)
		_icono = raiz


static func _marcas_de(obj: Node3D) -> Marcas:
	var m := obj.get_node_or_null("MarcasSapo") as Marcas
	if m == null:
		m = Marcas.new()
		m.name = "MarcasSapo"
		m.objetivo = obj
		obj.add_child(m)
	return m


static func _vida_max(obj: Node3D) -> float:
	var v = obj.get("vida_max")
	if v == null:
		v = obj.get("vm")                     # jugador de la red: su vida máxima del servidor
	if v == null:
		v = obj.get("VIDA_MAX")
	return maxf(1.0, float(v) if v != null else 100.0)


static func _es_jefe(obj: Node3D) -> bool:
	var d = obj.get("datos")
	return d is Dictionary and str(d.get("rango", "normal")) != "normal"


## Deja `n` marcas de veneno de sapo en `obj` (lz = Lanzador del ninja).
static func marcar(lz, obj: Node3D, n := 1) -> void:
	if obj == null or not is_instance_valid(obj) or not obj.has_method("recibir_golpe") or obj.get("ko") == true:
		return
	var concentrado: bool = lz._pasiva("veneno_concentrado")
	var dur := MARCA_S_CONCENTRADO if concentrado else MARCA_S
	var total := PCT_MARCA * _vida_max(obj)
	if _es_jefe(obj):
		total = minf(total, TOPE_JEFE * _ataque(lz))
	var m := _marcas_de(obj)
	var escena: Node = lz._escena()
	m.del_husky = load(DEL_HUSKY).es_husky(lz.jugador)
	for k in n:
		m.marcas.append([m._ahora() + dur, total / dur, total])
		if m.del_husky:
			load(DEL_HUSKY).marca_de_sapo(escena, obj)
		else:
			Kit.estallido(escena, obj.global_position + Vector3(0, 1.2, 0), VERDE, 6, 1.6, 0.4, 0.09, 3.0, 0.8)
		if m.marcas.size() >= MARCAS_ESTALLA:
			_estallar(lz, obj, m, concentrado)
			break
	m._dibujar()


static func _estallar(lz, obj: Node3D, m: Marcas, concentrado: bool) -> void:
	var resto := 0.0
	for x in m.marcas:
		resto += float(x[2])
	m.marcas.clear()
	if concentrado:
		resto *= 1.0 + lz._pv("veneno_concentrado") / 100.0      # +25% en el rango 1 (EXTRA_CONCENTRADO), sube con el rango
		lz._brilla("veneno_concentrado")
	var escena: Node = lz._escena()
	var p := obj.global_position + Vector3(0, 1.1, 0)
	if m.del_husky:
		load(DEL_HUSKY).estalla_el_veneno(escena, obj)
	else:
		Kit.estallido(escena, p, VERDE + [Color(0.95, 1.0, 0.6)], 30, 4.5, 0.6, 0.14, 6.0, 0.7)
		Kit.anillo(escena, obj.global_position, 0.3, 2.0, VERDE, 0.4, 22, 0.13)
	Kit.texto(escena, p + Vector3(0, 1.6, 0), "¡Veneno!", VERDE[1], 44, 0.8)
	if resto >= 1.0:
		obj.recibir_golpe(int(round(resto)))
	if m._ahora() >= m.inmune_aturdir_hasta:
		var e := EstadosH.de(obj)
		if e:
			e.aplicar("aturdido", ATURDE_S, 0.0, lz.jugador.global_position, lz.jugador)
		m.inmune_aturdir_hasta = m._ahora() + ATURDE_S + INMUNE_ATURDIR_S


static func _ataque(lz) -> float:
	if lz.progreso == null:
		return 60.0
	var v: Dictionary = lz.progreso.valores()
	return float(v.get("ataque_max", 60))


# ------------------------------------------------------------------ ataque básico: shuriken o ninjatō

## "shuriken" si el objetivo está fuera del alcance de la espada, si no "ninjato".
static func modo_para(jugador: Node3D, obj: Node3D) -> String:
	if obj == null:
		return "ninjato"
	var d := preload("res://juego3d/combate/geometria_combate.gd").distancia_objetivo(jugador.global_position, obj, true)
	return "ninjato" if d <= ALCANCE_NINJATO + 0.2 else "shuriken"


## Daño del golpe básico según el arma; deja la marca o suma la carga de velocidad. Devuelve el daño.
static func golpe_basico(lz, obj: Node3D, danio: int, modo: String) -> int:
	var d := float(danio)
	if modo == "shuriken":
		d *= PCT_SHURIKEN
		marcar(lz, obj, 1)
	else:
		d *= PCT_NINJATO
		var vida = obj.get("vida")
		if vida != null:
			var falta := 1.0 - clampf(float(vida) / _vida_max(obj), 0.0, 1.0)
			d *= 1.0 + EXTRA_NINJATO * clampf(falta / 0.7, 0.0, 1.0)     # máximo con 30% de vida o menos
		sumar_carga(lz)
	return maxi(1, int(round(d)))


static func sumar_carga(lz) -> void:
	var ahora: float = lz._ahora()
	if lz._ninja_cargas_hasta < ahora:
		lz._ninja_cargas = 0
	lz._ninja_cargas = mini(CARGAS_MAX, lz._ninja_cargas + 1)
	lz._ninja_cargas_hasta = ahora + CARGAS_S


static func vel_cargas(lz) -> float:
	if lz._ninja_cargas_hasta < lz._ahora():
		return 0.0
	return lz._ninja_cargas * VEL_POR_CARGA


# ------------------------------------------------------------------ Pacto sombra

## Ataque básico con el pacto: ejecuta a los de 10% de vida o menos (alarga 2 s); a los jefes, 300%.
static func pacto(lz, obj: Node3D, d: float) -> float:
	if _es_jefe(obj):
		return d * 3.0
	var vida = obj.get("vida")
	if vida == null or float(vida) / _vida_max(obj) > 0.1:
		return d
	var m: Dictionary = lz.mejoras.get("pacto", {})
	if not m.is_empty():
		m["hasta"] = float(m["hasta"]) + 2.0
	var escena: Node = lz._escena()
	Kit.texto(escena, obj.global_position + Vector3(0, 2.6, 0), "¡Ejecutado!", ROJO[1], 46, 0.8)
	if load(DEL_HUSKY).es_husky(lz.jugador):
		load(DEL_HUSKY).ejecuta(escena, lz.jugador, obj)
		return maxf(d, float(vida) + 1.0)
	Kit.marca_suelo(escena, obj.global_position, 1.0, Color(0.85, 0.1, 0.1, 0.9), 1.2, "circulo", false)
	Kit.estallido(escena, obj.global_position + Vector3(0, 1, 0), [Color(0.08, 0.06, 0.1)] + ROJO, 20, 3.5, 0.5)
	return maxf(d, float(vida) + 1.0)


# ------------------------------------------------------------------ Iaidō y Kawarimi (al recibir un golpe)

## Iaidō: lo golpearon de cerca durante la guardia: no recibe el golpe, contraataca 250% y aturde 1 s.
static func iaido_contra(lz, de: Node3D) -> void:
	var h: Dictionary = lz.progreso.habilidad("husky_siberiano__iaido")
	var mec: Dictionary = h.get("mecanica", {})
	lz.mejoras.erase("iaido")
	lz._iaido_resuelto = true
	var escena: Node = lz._escena()
	var j: Node3D = lz.jugador
	Kit.texto(escena, j.global_position + Vector3(0, 2.4, 0), "¡Iaidō!", Color(1, 1, 1), 48, 0.7)
	if de != null and is_instance_valid(de):
		j.mirar_a(de.global_position)
		var dir := (de.global_position - j.global_position)
		dir.y = 0.0
		if load(DEL_HUSKY).es_husky(j):
			j.vivo.responde("Iaido_contra")
			load(DEL_HUSKY).corte_iaido(escena, j, true, de)
		else:
			Kit.corte_arco(escena, j.global_position, dir.normalized(), 1.8, -1.4, 1.4, [Color(1, 1, 1), Color(0.85, 0.9, 1.0)], 0.25, 1.0, 3, 0.14)
		var ctx := {"id": "husky_siberiano__iaido", "mec": mec, "quien": j, "solo_visual": false}
		lz._golpe_directo(de, lz._calcular(ctx, de, float(mec.get("contra", 250))), "husky_siberiano__iaido")
		var e := EstadosH.de(de)
		if e:
			e.aplicar("aturdido", 1.0, 0.0, j.global_position, j)


## Kawarimi: esquiva el golpe, deja un tronco, salta 3 atrás; el tronco explota al segundo (60%) y aturde 1 s.
static func kawarimi(lz, de: Node3D) -> void:
	var h: Dictionary = lz.progreso.habilidad("husky_siberiano__kawarimi")
	var mec: Dictionary = h.get("mecanica", {})
	lz.mejoras.erase("kawarimi")
	var j: Node3D = lz.jugador
	var escena: Node = lz._escena()
	var donde := j.global_position
	var atras: Vector3 = -j.frente_modelo() if j.has_method("frente_modelo") else Vector3.BACK
	if de != null and is_instance_valid(de):
		atras = j.global_position - de.global_position
		atras.y = 0.0
		atras = atras.normalized() if atras.length() > 0.05 else -j.frente_modelo()
	Kit.texto(escena, donde + Vector3(0, 2.4, 0), "¡Kawarimi!", Color(1, 1, 1), 48, 0.7)
	var suyo: bool = load(DEL_HUSKY).es_husky(j)
	if suyo:                                                                # queda Don Tronco, con su bufandita
		j.vivo.responde("Kawarimi_sale")
		load(DEL_HUSKY).don_tronco(escena, donde, -atras, 1.0, float(mec.get("radio", 2)))
	else:
		Kit.nube(escena, donde + Vector3(0, 0.6, 0), 1.0, [Color(0.75, 0.75, 0.78), Color(0.6, 0.6, 0.64), Color(0.9, 0.9, 0.92)], 0.8, 0.8, 18, 0.4)
	var tronco := Kit.vox([[-2, 0, -2, 4, 9, 4, Color(0.55, 0.38, 0.2)], [-2, 9, -2, 4, 1, 4, Color(0.8, 0.65, 0.42)],
			[2, 5, 0, 2, 1, 1, Color(0.45, 0.3, 0.15)]], 0.1)
	var a := Kit.animado(escena, donde, 1.0)
	a.add_child(tronco)
	tronco.visible = not suyo
	a.al_final = func(_n) -> void:
		if not suyo:
			Kit.estallido(escena, donde + Vector3(0, 0.6, 0), [Color(0.55, 0.38, 0.2), Color(0.45, 0.3, 0.15), Color(0.8, 0.65, 0.42)], 26, 4.5, 0.6, 0.14)
			Kit.anillo(escena, donde, 0.3, float(mec.get("radio", 2)), [Color(0.9, 0.9, 0.9)], 0.35, 20, 0.12)
		var ctx := {"id": "husky_siberiano__kawarimi", "mec": mec, "quien": j, "solo_visual": false}
		for o in lz._en_circulo(donde, float(mec.get("radio", 2)), j):
			lz._golpe_directo(o, lz._calcular(ctx, o, float(mec.get("pct", 60))), "husky_siberiano__kawarimi")
			var e := EstadosH.de(o)
			if e:
				e.aplicar("aturdido", 1.0, 0.0, donde, j)
	lz._dash(atras, 3.0, 0.25, 1.0, {"mec": {}, "id": "husky_siberiano__kawarimi"})


# ------------------------------------------------------------------ Kunai con cuerda

## Jala al enemigo hasta `hasta` bloques del ninja (el alcance de los shuriken, no pegado).
static func jalar(lz, obj: Node3D, hasta: float) -> void:
	if obj == null or not is_instance_valid(obj):
		return
	var j: Node3D = lz.jugador
	var v := obj.global_position - j.global_position
	v.y = 0.0
	var falta := v.length() - hasta
	if falta <= 0.2:
		return
	var e := EstadosH.de(obj)
	if e:
		e.aplicar("atraido", 0.35, falta, j.global_position, j)
