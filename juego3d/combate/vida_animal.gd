## Vida de los minijefes animales (mismo estilo que las monturas, juego3d/jugador/montura.gd):
## respiran, parpadean (a veces doble), mueven una oreja u otra, miran a los lados, menean la cola a su manera,
## acomodan las alas o las tenazas y cada tanto hacen su ruido (juego/audio/efectos/animal_<especie>.ogg).
##
## monstruo3d.gd lo crea cuando el modelo trae partes (cabeza, oreja_a/b, parpados, cola...) y le pasa cada cuadro.
## Solo mueve nodos: no toca vértices ni colisiones.
extends RefCounted

const Son := preload("res://juego3d/audio/son.gd")

const PARPADEO := 0.13
const MOVIDA_OREJA := 0.32
const RUIDO_CADA := Vector2(8.0, 16.0)

var especie := ""
var _partes: Array[Dictionary] = []      # por cuadro: nombre -> Node3D
var _reposo: Array[Dictionary] = []      # por cuadro: nombre -> Transform3D
var _indice := {}                        # nodo raíz del cuadro -> índice
var _rng := RandomNumberGenerator.new()
var _reloj := 0.0
var _t_parpadeo := 2.0
var _cerrado := 0.0
var _doble := false
var _t_oreja := 1.5
var _oreja := -1.0
var _cual_oreja := 0
var _t_mirada := 2.0
var _mirada := 0.0
var _mirada_meta := 0.0
var _t_ruido := 4.0
var _antes := -1


static func especie_de(id: String) -> String:
	for e in ["aguila", "hiena", "armadillo", "cangrejo", "pantera", "lince", "lobo", "jabali"]:
		if id.begins_with(e):
			return e
	return ""


## `cuadros`: nombre -> raíz del cuadro. Devuelve false si el modelo no trae partes (entonces no hace nada).
func preparar(id: String, cuadros: Dictionary) -> bool:
	especie = especie_de(id)
	_rng.randomize()
	_t_parpadeo = _rng.randf_range(1.0, 4.0)
	_t_oreja = _rng.randf_range(0.8, 3.0)
	_t_ruido = _rng.randf_range(3.0, 9.0)
	for raiz in cuadros.values():
		var partes := {}
		var reposo := {}
		for n in (raiz as Node).find_children("*", "Node3D", true, false):
			partes[str(n.name)] = n
			reposo[str(n.name)] = (n as Node3D).transform
		if partes.has("parpados"):
			partes["parpados"].visible = false
		_indice[raiz] = _partes.size()
		_partes.append(partes)
		_reposo.append(reposo)
	for p in _partes:
		if p.has("cabeza"):
			return true
	return false


## Cada cuadro. `raiz`: el cuadro visible. `anda`: si camina. `quieto_del_todo`: KO o especial que no respira.
func vivir(delta: float, raiz: Node3D, anda: bool, nodo: Node3D, quieto_del_todo := false) -> void:
	if not _indice.has(raiz):
		return
	var i: int = _indice[raiz]
	var p: Dictionary = _partes[i]
	var r: Dictionary = _reposo[i]
	if i != _antes and _antes >= 0:
		_reponer(_antes)                                 # el cuadro que se escondió vuelve a su reposo
	_antes = i
	_reloj += delta
	if quieto_del_todo:
		if p.has("parpados"):
			p["parpados"].visible = false
		return
	# respiración: el cuerpo se infla (más rápido caminando)
	var resp := sin(_reloj * (3.0 if anda else 1.8))
	if p.has("cuerpo"):
		p["cuerpo"].transform = r["cuerpo"] * Transform3D(Basis.IDENTITY.scaled(Vector3(1.0 + 0.010 * resp, 1.0 + 0.016 * resp, 1.0)), Vector3.ZERO)
	# parpadeo, a veces doble
	_t_parpadeo -= delta
	if _t_parpadeo <= 0.0:
		_cerrado = PARPADEO
		_doble = _rng.randf() < 0.22 and not _doble
		_t_parpadeo = 0.28 if _doble else _rng.randf_range(2.2, 5.5)
	_cerrado -= delta
	if p.has("parpados"):
		p["parpados"].visible = _cerrado > 0.0
	_mover_orejas(p, r, delta)
	# la cabeza mira a los lados y cabecea con la respiración
	_t_mirada -= delta
	if _t_mirada <= 0.0:
		_mirada_meta = 0.0 if _rng.randf() < 0.4 else _rng.randf_range(-0.35, 0.35)
		_t_mirada = _rng.randf_range(1.8, 4.5)
		if especie == "aguila" and _rng.randf() < 0.5:
			_mirada_meta = _rng.randf_range(-0.7, 0.7)          # la rapaz gira la cabeza de golpe
	if anda:
		_mirada_meta = 0.0
	var rapidez := 14.0 if especie == "aguila" else 3.0
	_mirada = lerpf(_mirada, _mirada_meta, 1.0 - exp(-rapidez * delta))
	if p.has("cabeza"):
		var cabeceo := 0.03 * sin(_reloj * 1.8 - 0.6)
		var ladeo := 0.0
		if especie == "hiena":
			ladeo = 0.10 * sin(_reloj * 0.6)                  # ladea la cabeza, burlona
		elif especie == "aguila":
			ladeo = 0.18 * pow(maxf(0.0, sin(_reloj * 0.45)), 8.0)   # a ratos inclina la cabeza para mirar
		p["cabeza"].transform = r["cabeza"] * Transform3D(Basis.from_euler(Vector3(cabeceo, _mirada, ladeo - 0.08 * _mirada)), Vector3.ZERO)
	_mover_cola(p, r, anda)
	_mover_alas(p, r, anda, resp)
	# su ruido, cada tanto
	_t_ruido -= delta
	if _t_ruido <= 0.0:
		_t_ruido = _rng.randf_range(RUIDO_CADA.x, RUIDO_CADA.y)
		if especie != "" and nodo.is_inside_tree():
			Son.ef("animal_" + especie, nodo.global_position + Vector3(0, 1.0, 0), -1.0)
			_oreja = 0.0                                       # al hacer su ruido mueve las dos orejas
			_cual_oreja = 2
			_cerrado = PARPADEO * 2.0


## Hace su ruido ya (al aparecer o al empezar el especial).
func ruido_ya(nodo: Node3D) -> void:
	if especie != "" and nodo.is_inside_tree():
		Son.ef("animal_" + especie, nodo.global_position + Vector3(0, 1.0, 0), 0.0)
	_t_ruido = _rng.randf_range(RUIDO_CADA.x, RUIDO_CADA.y)


func _reponer(i: int) -> void:
	var p: Dictionary = _partes[i]
	for n in p:
		p[n].transform = _reposo[i][n]
	if p.has("parpados"):
		p["parpados"].visible = false


func _mover_orejas(p: Dictionary, r: Dictionary, delta: float) -> void:
	_t_oreja -= delta
	if _t_oreja <= 0.0 and _oreja < 0.0:
		_oreja = 0.0
		var dado := _rng.randf()
		_cual_oreja = 0 if dado < 0.38 else (1 if dado < 0.76 else 2)
		_t_oreja = _rng.randf_range(1.2, 4.5)
	var mov := 0.0
	if _oreja >= 0.0:
		_oreja += delta / MOVIDA_OREJA
		mov = sin(PI * minf(_oreja, 1.0))
		if _oreja >= 1.0:
			_oreja = -1.0
	for i in 2:
		var n: String = "oreja_" + ["a", "b"][i]
		if not p.has(n):
			continue
		var m := mov if (_cual_oreja == i or _cual_oreja == 2) else 0.0
		var lado := 1.0 if i == 0 else -1.0
		var giro := Vector3.ZERO
		match especie:
			"aguila":                                           # los penachos de la nuca se erizan
				giro = Vector3(0.6 * m + 0.05 * sin(_reloj * 2.1 + i), 0.0, lado * 0.1 * m)
			"cangrejo":                                         # las antenas tantean todo el tiempo
				giro = Vector3(0.25 * sin(_reloj * 2.3 + i * 1.7) - 0.3 * m, 0.35 * sin(_reloj * 1.7 + i * 2.4), 0.0)
			"armadillo":                                        # orejas largas: giran hacia los ruidos
				giro = Vector3(-0.4 * m + 0.04 * sin(_reloj * 1.2 + i), lado * 0.5 * m, lado * 0.15 * m)
			_:
				giro = Vector3(-0.55 * m + 0.04 * sin(_reloj * 1.3 + i * 2.0), 0.0, lado * 0.32 * m)
		p[n].transform = r[n] * Transform3D(Basis.from_euler(giro), Vector3.ZERO)


## Cada uno mueve la cola a su manera.
func _mover_cola(p: Dictionary, r: Dictionary, anda: bool) -> void:
	if not p.has("cola"):
		return
	var t := _reloj
	var giro := Vector3.ZERO
	match especie:
		"lince":
			giro = Vector3(0.10 * sin(t * 1.1), 0.20 * sin(t * 1.6) + 0.08 * sin(t * 4.3), 0.0)
		"lobo":
			giro = Vector3(0.05 * sin(t * 0.8), (0.30 if not anda else 0.15) * sin(t * 2.6), 0.0)
		"jabali", "hiena":                                      # quieta, y a ratos la sacude rápido
			var ganas := pow(maxf(0.0, sin(t * 0.7)), 6.0)
			giro = Vector3(0.05 * sin(t * 0.9), 0.45 * ganas * sin(t * 11.0), 0.0)
		"aguila":                                               # abre y cierra el abanico, se balancea
			giro = Vector3(0.10 * sin(t * 1.4), 0.06 * sin(t * 0.9), 0.12 * sin(t * 0.7))
		"armadillo":
			giro = Vector3(0.04 * sin(t * 0.8), 0.22 * sin(t * 1.1), 0.0)
		"cangrejo":                                             # las algas se mecen como en el agua
			giro = Vector3(0.12 * sin(t * 0.9), 0.0, 0.18 * sin(t * 0.7))
		"pantera":                                              # la cola de felino: lenta y sinuosa
			giro = Vector3(0.12 * sin(t * 0.8), 0.32 * sin(t * 1.0), 0.0)
	p["cola"].transform = r["cola"] * Transform3D(Basis.from_euler(giro), Vector3.ZERO)
	if p.has("cola_punta"):
		var a := 0.45 if especie == "pantera" else 0.24
		p["cola_punta"].transform = r["cola_punta"] * Transform3D(Basis.from_euler(Vector3(0.08 * sin(t * 0.8 - 0.8), a * sin(t * 1.0 - 1.2), 0.0)), Vector3.ZERO)


## Alas del águila (se acomodan con la respiración y a veces se sacuden) y tenazas del cangrejo (se abren y cierran).
func _mover_alas(p: Dictionary, r: Dictionary, anda: bool, resp: float) -> void:
	for i in 2:
		var n: String = "ala_" + ["a", "b"][i]
		if not p.has(n):
			continue
		var lado := 1.0 if i == 0 else -1.0
		var giro := Vector3.ZERO
		if especie == "cangrejo":
			var pinza := pow(maxf(0.0, sin(_reloj * (0.9 + 0.3 * i) + i)), 4.0)
			giro = Vector3(-0.18 * pinza + 0.03 * resp, lado * 0.08 * sin(_reloj * 0.6 + i), 0.0)
		else:
			var sacude := pow(maxf(0.0, sin(_reloj * 0.5 + 1.0)), 14.0)  # cada tanto se acomoda las plumas
			giro = Vector3(0.02 * resp, 0.0, lado * (0.03 * resp + 0.16 * sacude * sin(_reloj * 22.0) + (0.04 if anda else 0.0)))
		p[n].transform = r[n] * Transform3D(Basis.from_euler(giro), Vector3.ZERO)
