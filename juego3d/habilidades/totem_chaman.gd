extends Node3D
## El tótem del Chamán del Mastín tibetano mientras no está en su mano: cae, trabaja plantado y vuelve. Hay uno por personaje (la marca «totem» de su nodo) y corre en todas las pantallas;
## el daño y las curas los hace solo la del que lo plantó (chaman.gd, golpea y apoya). Cómo se ve: recetas_totem.gd.

const C := preload("res://juego3d/habilidades/chaman.gd")
const Ver := preload("res://juego3d/habilidades/recetas_totem.gd")
const Son := preload("res://juego3d/audio/son.gd")

var lz
var q: Node3D
var ctx := {}
var id := ""
var mec := {}
var elem := ""
var lugar := Vector3.ZERO
var puesto := false
var yendose := false
var queda := 0.0
var _tic := 0.0
var _n := 0
var _t := 0.0                        # segundos de lo que está haciendo: cae, está plantado o vuelve
var _gira := Node3D.new()
var _aura: Node3D = null
var _de := Vector3.ZERO
var _mira := 0.0
var _cintas := []
var _vuela := 0.6
var _efecto := true


func toma(c: Dictionary) -> void:
	ctx = c
	id = str(c["id"])
	mec = c["mec"]
	elem = str(mec["elem"])
	queda = float(mec["duracion"])
	if not puesto:
		lugar = c["punto"]


func _ready() -> void:
	name = "Totem"
	add_child(_gira)
	_gira.add_child(Ver.tallado(q))
	var hacia: Vector3 = q.global_position - lugar                  # sus caras lo miran a él: así las ve quien juega
	_mira = atan2(hacia.x, hacia.z)
	global_position = _de
	Son.ef("lanzar_totem", _de)
	tree_exiting.connect(_se_va)


func _se_va() -> void:
	if is_instance_valid(_aura):
		_aura.queue_free()
	Ver.suelta_cintas(_cintas)
	if is_instance_valid(q):
		if q.has_meta("totem") and q.get_meta("totem") == self:
			q.remove_meta("totem")
		Ver.mano_vacia(q, false)


func _process(dt: float) -> void:
	_t += dt
	if not is_instance_valid(q) or not q.is_inside_tree() or not is_instance_valid(lz):
		queue_free()
		return
	Ver.mano_vacia(q)
	if yendose:
		_vuelve(dt)
	elif not puesto:
		_cae()
	else:
		_plantado(dt)


func _cae() -> void:
	var u := minf(1.0, _t / Ver.IDA)
	global_position = _de.lerp(lugar, u) + Vector3.UP * 1.9 * sin(PI * u)
	_gira.rotation = Vector3(TAU * u, _mira, 0)
	if u >= 1.0:
		_t = 0.0
		puesto = true
		Ver.cae_totem(ctx["escena"], q, lugar, elem)
		_enciende()


func _enciende() -> void:
	if is_instance_valid(_aura):
		_aura.queue_free()
	_aura = Ver.aura(ctx["escena"], q, lugar, elem, float(mec["radio"]))
	_tic = 0.02
	_n = 0


func cambia(c: Dictionary) -> void:
	toma(c)
	_enciende()


func _plantado(dt: float) -> void:
	var b := exp(-_t * 6.0)
	global_position = lugar
	_gira.rotation = Vector3(0.13 * b * sin(_t * 34.0), _mira + 0.05 * sin(_t * 1.3), 0.13 * b * cos(_t * 31.0))
	_gira.scale = Vector3(1.0 + 0.10 * b, 1.0 - 0.10 * b, 1.0 + 0.10 * b)
	queda -= dt
	if queda <= 0.0 or q.get("ko") == true or lz._plano(q.global_position - lugar).length() > C.regla("lejos"):
		volver({})                                       # se terminó, cayó o lo dejó muy atrás: vuelve solo, sin hacerle nada a nadie
		return
	_tic -= dt
	if _tic <= 0.0:
		_tic += float(mec["cada"])
		_late()
		_n += 1


## Lo que hace cada segundo mientras está plantado.
func _late() -> void:
	var e: Node = ctx["escena"]
	var r := float(mec["radio"])
	match elem:
		"agua":
			for o in lz._en_circulo(lugar, r, q):
				C._moja(lz, ctx, o, float(mec["moja"]))
			if _n > 0:
				var peor := C._el_que_esta_peor(lz, q, lugar, r)
				if lz._plano(peor.global_position - lugar).length() <= r and C._vida(peor) < 0.995:
					C.apoya(lz, ctx, 0, [peor])
					Ver.alivia(e, peor, false)
		"fuego":
			for a in C.suyos(lz, q, lugar, r):
				C.apoya(lz, ctx, 0, [a])
				Ver.manos_de_fuego(a, q, float(mec["cada"]))
		"tierra":
			if _n % int(mec["escudo_cada"]) == 0:
				for a in C.suyos(lz, q, lugar, r):
					C.apoya(lz, ctx, 0, [a])
					Ver.piedras_de(a, float(mec["apoyos"][0]["duracion"]))
		"rayo":
			var L: Array = lz._en_circulo(lugar, r + 1.0, q).filter(C._sirve)
			if not L.is_empty():
				var o: Node3D = L[_n % L.size()]
				Ver.trueno(e, q, lugar, o)
				C.golpea(lz, ctx, [o], float(mec["rayo"]))


## Vuelve a la mano. c vacío: solo vuelve; con lo que mandó al llamarlo, además les hace lo suyo a los que cruza.
func volver(c: Dictionary) -> void:
	if yendose:
		return
	yendose = true
	puesto = false
	_t = 0.0
	_efecto = not c.is_empty()
	if _efecto:
		ctx = c
	if is_instance_valid(_aura):
		_aura.queue_free()
	var e: Node = ctx["escena"]
	Ver.desclava(e, q, lugar, elem, float(mec["radio"]))
	_cintas = Ver.cintas_de(e, elem)
	var v: Vector3 = lz._plano(q.global_position - lugar)
	var largo := maxf(0.4, v.length())
	_vuela = clampf(largo / 11.0, 0.42, 0.85)
	if _efecto:
		C.arrasa(lz, ctx, q, lugar, elem, v / largo, largo, _vuela)


func _vuelve(dt: float) -> void:
	var c := lugar
	var sube := Ver.SUBE
	if _t < sube:
		var s := _t / sube
		global_position = c + Vector3.UP * 0.9 * s * s
		_gira.rotation.z += dt * 6.0
		return
	var u := (_t - sube) / _vuela
	if u >= 1.0:
		Ver.ataja(ctx["escena"], q, elem)
		queue_free()
		return
	var d: Vector3 = q.global_position - c
	global_position = (c + Vector3.UP * 0.9).lerp(Ver.mano_totem(q), pow(u, 1.35)) + Vector3.UP * 0.25 * sin(PI * u)
	_gira.basis = Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, _t * 26.0)
	for k in _cintas:
		if is_instance_valid(k):
			k.agregar(global_position + Vector3.UP * 0.25)
