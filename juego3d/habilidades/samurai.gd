extends RefCounted
## Gato rubio = SAMURÁI (aprobado por el dueño, 13 dic 2026). Lo propio de la clase, fuera del motor común:
## - Camino de la katana (pasiva de clase): el ataque básico es la katana al 100%; cada 4.º golpe seguido al mismo
##   enemigo es un CORTE LIMPIO de 180% que ignora 30% de la defensa (los monstruos no tienen defensa: en PvP el
##   golpe va marcado como "corte" y el que lo recibe ignora 30% de su reducción).
## - Filo afilado (+10% de crítico), Honor (+20% de daño con menos de 30% de vida), Mente en calma (tras 8 s sin
##   recibir daño el siguiente golpe es crítico seguro).
## - Guardia de acero (el primer golpe se bloquea entero, el resto a la mitad), Voluntad inquebrantable (robo de
##   vida), Tormenta de cerezos (corte final al envainar) y Duelo de honor (marca: +30% de daño; si cae mientras está
##   marcado, recupera 30% de vida y maná). Los llama lanzador.gd.
## Todo esto vale igual contra monstruos, bots y jugadores (a los jugadores el daño les llega por la red).

const Kit := preload("res://juego3d/habilidades/kit.gd")
const Bobtail := preload("res://juego3d/habilidades/recetas_bobtail.gd")      # sus efectos, cuando lleva su modelo con esqueleto

const GOLPES_CORTE := 4
const PCT_CORTE := 1.8
const SERIE_S := 4.0                 # si pasa este tiempo sin pegar, la cuenta vuelve a empezar
const CRITICO_FILO := 0.10           # Filo afilado, Honor y Mente en calma en el rango 1: suben con el rango
                                     # (Progresion.PASIVAS_RANGO; lanzador._pv)
const HONOR_VIDA := 0.3
const HONOR_MULT := 1.2
const CALMA_S := 8.0

const ORO := [Color(1.0, 0.84, 0.3), Color(1.0, 0.95, 0.6), Color(1, 1, 1)]
const SAKURA := [Color(1.0, 0.63, 0.82), Color(1.0, 0.83, 0.92), Color(1, 1, 1)]
const ROJO := [Color(0.9, 0.15, 0.18), Color(1.0, 0.35, 0.3)]


static func es_samurai(raza: String) -> bool:
	return raza == "gato_rubio" or raza == "gato_gato_rubio"


static func _de(lz) -> bool:
	return lz != null and lz.progreso != null and es_samurai(lz.progreso.casa())


# ------------------------------------------------------------------ ataque básico (katana)

## Golpe básico con la katana: cuenta la serie sobre el mismo enemigo; el 4.º es el corte limpio.
static func golpe_basico(lz, obj: Node3D, danio: int) -> int:
	if not _de(lz):
		return danio
	var d := float(danio)
	var ahora: float = lz._ahora()
	var s: Dictionary = lz.samurai
	if int(s.get("objetivo", 0)) != obj.get_instance_id() or float(s.get("ultimo_golpe", 0.0)) < ahora - SERIE_S:
		s["golpes"] = 0
	s["objetivo"] = obj.get_instance_id()
	s["ultimo_golpe"] = ahora
	s["golpes"] = int(s.get("golpes", 0)) + 1
	if int(s["golpes"]) >= GOLPES_CORTE:
		s["golpes"] = 0
		d *= PCT_CORTE
		corte_limpio(lz._escena(), lz.jugador, obj)
	if mente_en_calma(lz):
		var v: Dictionary = lz.progreso.valores()
		d *= float(v["danio_critico"])
		Kit.texto(lz._escena(), obj.global_position + Vector3(0, 2.6, 0), "¡Crítico!", Color(1.0, 0.85, 0.3), 40, 0.7)
	d *= mult(lz, obj)
	return maxi(1, int(round(d)))


## Probabilidad de crítico extra (Filo afilado): la usan el ataque básico y las habilidades.
static func critico_extra(lz) -> float:
	if _de(lz) and lz._pasiva("filo_afilado"):
		return lz._pv("filo_afilado") / 100.0
	return 0.0


## Honor y Duelo de honor: multiplican el daño (básico y habilidades).
static func mult(lz, obj: Node3D) -> float:
	if not _de(lz):
		return 1.0
	var m := 1.0
	var j: Node3D = lz.jugador
	if lz._pasiva("honor") and j.vida >= 0.0 and float(j.vida) / maxf(1.0, float(j.vida_max())) < HONOR_VIDA:
		m *= 1.0 + lz._pv("honor") / 100.0
		lz._brilla("honor")
	var s: Dictionary = lz.samurai
	if obj != null and int(s.get("duelo", 0)) == obj.get_instance_id() and float(s.get("duelo_hasta", 0.0)) > lz._ahora():
		m *= 1.0 + float(s.get("duelo_bonus", 30.0)) / 100.0
	return m


## Mente en calma: tras 8 s sin recibir daño, el siguiente golpe es crítico seguro (lo gasta).
static func mente_en_calma(lz) -> bool:
	if not _de(lz) or not lz._pasiva("mente_en_calma"):
		return false
	var ahora: float = lz._ahora()
	var s: Dictionary = lz.samurai
	if float(s.get("ultimo_danio", -100.0)) > ahora - lz._pv("mente_en_calma"):
		return false
	s["ultimo_danio"] = ahora
	lz._brilla("mente_en_calma")
	return true


# ------------------------------------------------------------------ daño recibido

## Guardia de acero: el primer golpe se bloquea entero (flechas y hechizos también), el resto entra a la mitad.
## Además recuerda cuándo le pegaron (Mente en calma).
static func al_recibir(lz, d: float) -> float:
	if not _de(lz):
		return d
	lz.samurai["ultimo_danio"] = lz._ahora()
	if lz.mejora_valor("guardia") <= 0.0:
		return d
	var j: Node3D = lz.jugador
	var pecho := j.global_position + Vector3(0, 1.2, 0)
	var con_aro := Bobtail.es_el(j) and Bobtail.toca(j)      # el aro de su guardia ya suelta las chispas
	if not lz.samurai.get("guardia_usada", false):
		lz.samurai["guardia_usada"] = true
		Kit.texto(lz._escena(), j.global_position + Vector3(0, 2.4, 0), "¡Bloqueado!", Color(1.0, 0.9, 0.5), 48)
		if not con_aro:
			Kit.estallido(lz._escena(), pecho + lz._frente() * 0.7, ORO, 16, 4.0, 0.35, 0.1)
			Kit.anillo(lz._escena(), j.global_position + Vector3(0, 0.1, 0), 0.4, 1.4, ORO, 0.4)
		return 0.0
	if not con_aro:
		Kit.estallido(lz._escena(), pecho + lz._frente() * 0.7, ORO, 8, 3.0, 0.3, 0.08)
	return d * 0.5


## Al lanzar Guardia de acero vuelve a valer el bloqueo entero.
static func al_lanzar(lz, id: String, mec: Dictionary, ctx: Dictionary) -> void:
	if not _de(lz):
		return
	if id.ends_with("__guardia_de_acero"):
		lz.samurai["guardia_usada"] = false
	if mec.has("final"):
		_tormenta_final(lz, id, mec, ctx)
	if mec.has("duelo"):
		_empezar_duelo(lz, mec, ctx)


## Voluntad inquebrantable: cura un % del daño hecho.
static func robo(lz, d: float) -> void:
	var p: float = lz.mejora_valor("robo_vida")
	if p > 0.0 and d > 0.0:
		lz.jugador.curar(maxi(1, int(d * p / 100.0)))


# ------------------------------------------------------------------ Tormenta de cerezos: corte final

static func _tormenta_final(lz, id: String, mec: Dictionary, ctx: Dictionary) -> void:
	var dur := float(mec.get("duracion", 3.0))
	lz._despues(float(ctx.get("t_impacto", 0.0)) + dur + 0.1, func() -> void:
		var j: Node3D = lz.jugador
		if j.ko:
			return
		var r := float(mec.get("radio", 3.0))
		for o in lz._en_circulo(j.global_position, r, j):
			var dd: int = lz._calcular(ctx, o, float(mec["final"]))
			lz._golpe_directo(o, dd, id)
			robo(lz, dd))


# ------------------------------------------------------------------ Duelo de honor

static func _empezar_duelo(lz, mec: Dictionary, ctx: Dictionary) -> void:
	var obj: Node3D = ctx.get("principal")
	if obj == null or not is_instance_valid(obj):
		return
	var s: Dictionary = lz.samurai
	var hasta: float = lz._ahora() + float(mec["duelo"])
	s["duelo"] = obj.get_instance_id()
	s["duelo_hasta"] = hasta
	s["duelo_bonus"] = float(mec.get("bonus", 30))
	var rec := float(mec.get("recupera", 30)) / 100.0
	var vig := Vigia.new()
	vig.lz = lz
	vig.obj = obj
	vig.obj_id = obj.get_instance_id()
	vig.hasta = hasta
	vig.recupera = rec
	(lz._escena() as Node).add_child(vig)


## Mira al enemigo del duelo: si cae mientras está marcado, el samurái recupera vida y maná.
class Vigia extends Node:
	var lz = null
	var obj: Node3D = null
	var obj_id := 0
	var hasta := 0.0
	var recupera := 0.3

	func _process(_dt: float) -> void:
		var ahora := Time.get_ticks_msec() / 1000.0
		if lz == null or not is_instance_valid(lz) or ahora > hasta or int(lz.samurai.get("duelo", 0)) != obj_id:
			queue_free()
			return
		if not is_instance_valid(obj) or obj.get("ko") == true \
				or (obj.get("vida") != null and float(obj.get("vida")) <= 0.0):
			var j: Node3D = lz.jugador
			if is_instance_valid(j) and not j.ko:
				var cura := int(j.vida_max() * recupera)
				j.curar(cura)
				lz.mana = minf(lz.mana_max(), lz.mana + lz.mana_max() * recupera)
				lz.mana_cambiado.emit(int(lz.mana), int(lz.mana_max()))
				var esc: Node = lz._escena()
				Kit.texto(esc, j.global_position + Vector3(0, 2.6, 0), "¡Honor! +%d" % cura, Color(1.0, 0.85, 0.35), 52, 1.0)
				Kit.chispas_suben(esc, j.global_position, ORO + ROJO, 22, 0.9, 2.4, 1.2)
			lz.samurai.erase("duelo")
			queue_free()


# ------------------------------------------------------------------ visual del corte limpio

## Corte limpio: tajo blanco brillante en el enemigo, con chispas doradas y pétalos.
static func corte_limpio(esc: Node, j: Node3D, obj: Node3D) -> void:
	if esc == null or obj == null or not is_instance_valid(obj):
		return
	var p := obj.global_position + Vector3(0, 1.0, 0)
	var dir := (obj.global_position - j.global_position)
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.01 else Vector3(0, 0, 1)
	if Bobtail.es_el(j):
		Bobtail.corte_limpio(esc, j, obj)
		Kit.texto(esc, obj.global_position + Vector3(0, 3.0, 0), "¡Corte limpio!", Color(1, 1, 1), 44, 0.8)
		return
	Kit.corte_arco(esc, j.global_position, dir, 1.8, -0.9, 0.9, [Color(1, 1, 1), Color(1.0, 0.95, 0.8)], 0.22, 1.0, 3, 0.15)
	Kit.destello(esc, p, Color(1, 1, 1, 0.8), 1.3, 0.18)
	Kit.estallido(esc, p, ORO, 12, 3.5, 0.35, 0.09)
	Kit.estallido(esc, p, SAKURA, 10, 2.5, 0.7, 0.08, 2.0, 0.7)
	Kit.texto(esc, obj.global_position + Vector3(0, 3.0, 0), "¡Corte limpio!", Color(1, 1, 1), 44, 0.8)
