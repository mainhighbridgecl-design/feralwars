extends Node3D
## El estandarte que planta la Hiena Carroñera: mientras siga en pie, ella pega más fuerte. Está entre los objetivos del jugador y se rompe con unos pocos
## golpes, sean de lo que sean (no cuenta cuánto dañan). Si nadie lo toca, se cae solo a los `s` segundos.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Son := preload("res://juego3d/audio/son.gd")
const MODELO := "res://arte3d/monstruos/hiena_carronera/cosas/estandarte.glb"
const SANGRE := Color(1.0, 0.23, 0.15)
const MADERA := Color(0.46, 0.31, 0.19)
const CADA := 0.12                   # dos golpes más juntos que esto son el mismo (los que pegan en varios cuadros)

var vida := 3.0
var vida_max := 3.0
var ko := false
var radio := 0.35

var _de: WeakRef = null
var _queda := 8.0
var _t := 0.0
var _dolio := -9.0
var _cae := -1.0
var _giro := 0.0
var _late := 0.0
var _palo: Node3D = null
var _esq: Skeleton3D = null
var _telas := []
var _huesos := []


func preparar(kit: Node, d: Dictionary) -> void:
	_de = weakref(kit)
	vida = float(d["golpes"])
	vida_max = vida
	_queda = float(d["s"])
	name = "EstandarteDeLaHorda"


func colocar(donde: Vector3, giro: float) -> void:
	var kit = _de.get_ref()
	global_position = donde
	_giro = giro
	if not kit.m.replica:
		add_to_group("objetivo_combate")
	_palo = (load(MODELO) as PackedScene).instantiate()
	_palo.scale = Vector3.ONE * float(kit.escala)
	_palo.position.y = 0.58 * float(kit.escala)            # el modelo está medido desde donde lo agarra
	_palo.rotation.y = giro
	add_child(_palo)
	for q in _palo.find_children("*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).material_override = kit.m._mat
		(q as MeshInstance3D).visible = q.name == "Piel"
	_esq = _palo.find_children("*", "Skeleton3D", true, false)[0]
	for i in 3:
		_telas.append(_esq.find_bone("EsTrapo%d" % i))
		_huesos.append(_esq.find_bone("EsHueso%d" % i))
	_sonar("hiena_carronera_clava", 0.0)
	Luz.onda(get_parent(), donde + Vector3.UP * 0.08, 0.3, 3.2, 0.5, Color(SANGRE, 0.85))
	Luz.soltar(get_parent(), donde + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 14, "vida": 0.8, "r": 0.2, "forma": "anillo", "afuera": true, "alza": 0.3, "vel": [1.2, 2.6], "freno": 3.5, "tam": [0.35, 0.8], "curva": "crece", "color": Luz.POLVO})


func _process(delta: float) -> void:
	if _palo == null:
		return
	_t += delta
	if ko:
		_cae += delta
		var f := clampf(_cae / 0.5, 0.0, 1.0)              # se va de lado, cada vez más rápido, y rebota apenas
		var a := 1.42 * f * f + (0.10 * sin((_cae - 0.5) * 22.0) * exp(-(_cae - 0.5) * 9.0) if _cae > 0.5 else 0.0)
		_palo.basis = Basis(Vector3(cos(_giro), 0, -sin(_giro)), a) * Basis(Vector3.UP, _giro) * Basis.from_scale(Vector3.ONE * _palo.scale.y)
		if _cae > 1.5:
			queue_free()
		return
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit.m) or kit.m._estado == "ko" or kit.m._estado == "paseo" or _t > _queda:
		romper(true)
		return
	var tiembla := maxf(0.0, 1.0 - (_t - _dolio) / 0.45)
	_palo.rotation = Vector3(0.16 * tiembla * sin((_t - _dolio) * 34.0), _giro, 0.12 * tiembla * sin((_t - _dolio) * 27.0) + 0.02 * sin(_t * 1.7))
	for i in 3:                                            # el trapo flamea de arriba abajo y los huesos se golpean
		if _telas[i] >= 0:
			_esq.set_bone_pose_rotation(_telas[i], Quaternion.from_euler(Vector3(0.10 + 0.16 * sin(_t * 4.2 - i * 0.9), 0.10 * sin(_t * 2.6 - i * 0.7), 0.05 * sin(_t * 3.1 - i))))
		if _huesos[i] >= 0:
			_esq.set_bone_pose_rotation(_huesos[i], Quaternion.from_euler(Vector3(0.22 * sin(_t * 5.0 + i * 2.1), 0.0, 0.18 * sin(_t * 3.7 + i))))
	_late -= delta
	if _late <= 0.0:                                       # late como el tambor: se ve de lejos que está haciendo algo
		_late = 1.0
		Luz.onda(get_parent(), global_position + Vector3.UP * 0.07, 0.2, 1.7, 0.7, Color(SANGRE, 0.55))


func recibir_golpe(_danio: int, _de_bot := false) -> void:
	if ko or _t - _dolio < CADA:
		return
	_dolio = _t
	vida -= 1.0
	var p := global_position + Vector3.UP * 1.1
	_sonar("hiena_carronera_clonc", 1.0 + 0.12 * (vida_max - vida))
	Luz.destello(get_parent(), p, 0.8, 0.13, Color(1.0, 0.93, 0.75, 0.9))
	Luz.soltar(get_parent(), p, {"tex": "suave", "tapa": 1.0, "n": 9, "vida": 0.55, "r": 0.15, "abre": 80.0, "vel": [1.2, 3.0], "grav": Vector3(0, -9.0, 0), "tam": [0.07, 0.16], "color": _tono(MADERA)})
	if vida <= 0.0:
		romper()
		var kit = _de.get_ref()
		if kit != null:
			kit.se_lo_rompieron()


func romper(solo := false) -> void:
	if ko:
		return
	ko = true
	vida = 0.0
	_cae = 0.0
	remove_from_group("objetivo_combate")
	_sonar("hiena_carronera_quiebra", 1.0)
	var p := global_position + Vector3.UP * 0.7
	Luz.soltar(get_parent(), p, {"tex": "suave", "tapa": 1.0, "n": 14 if solo else 30, "vida": 0.7, "r": 0.2, "abre": 80.0, "vel": [1.6, 4.2], "grav": Vector3(0, -9.0, 0), "tam": [0.08, 0.22], "color": _tono(MADERA)})
	Luz.soltar(get_parent(), p + Vector3.UP * 0.8, {"tex": "suave", "tapa": 1.0, "n": 14, "vida": 0.9, "r": 0.3, "abre": 80.0, "vel": [0.8, 2.4], "grav": Vector3(0, -4.0, 0), "tam": [0.12, 0.26], "color": _tono(Color(0.62, 0.13, 0.10))})


func _sonar(nombre: String, tono: float) -> void:
	Son.ef(nombre, global_position, 0.0, maxf(0.5, tono))


static func _tono(c: Color) -> Array:
	return [[0.0, Color(c, 1.0)], [0.75, Color(c, 0.95)], [1.0, Color(c, 0.0)]]
