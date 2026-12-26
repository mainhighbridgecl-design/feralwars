extends Node3D
## El amplificador del Jabalí Rockero, plantado en el piso: cada dos tiempos de la canción empuja al que tenga cerca mientras él pelea por su lado.
## Se rompe con tres golpes (de cerca o de lejos), por eso está entre los objetivos del jugador. Cuando se le acaba el tiempo, vuelve a su espalda.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Son := preload("res://juego3d/audio/son.gd")
const MODELO := "res://arte3d/monstruos/jabali_rockero/parlante.glb"
const PIEL := preload("res://juego3d/materiales/facetado.gdshader")
const ONDA := Color(0.95, 0.90, 0.80, 0.85)                      # el color de «empujado»

var vida := 3.0
var vida_max := 3.0
var ko := false
var radio := 0.45                    # el jugador le pega al borde, no al centro

var _de: WeakRef = null
var _d := {}
var _golpe := {}
var _t := 0.0
var _pulsos := 0
var _duele := 0.0
var _anim: AnimationPlayer = null
var _cuerpo: Node3D = null
var _base := Transform3D.IDENTITY


func preparar(kit: Node, d: Dictionary, golpe: Dictionary) -> void:
	_de = weakref(kit)
	_d = d
	_golpe = golpe
	vida = float(d["vida"])
	vida_max = vida
	name = "ParlantePlantado"


## donde: en el piso, el centro de lo que empuja. cuerpo: el amplificador, tal como él lo acaba de dejar.
func colocar(donde: Vector3, cuerpo: Transform3D) -> void:
	var kit = _de.get_ref()
	global_position = donde
	_cuerpo = (load(MODELO) as PackedScene).instantiate()
	add_child(_cuerpo)
	_cuerpo.global_transform = cuerpo
	_base = _cuerpo.transform
	for q in _cuerpo.find_children("*", "MeshInstance3D", true, false):
		var mat := ShaderMaterial.new()
		mat.shader = PIEL
		mat.set_shader_parameter("fuerza_rebote", 0.8)
		q.material_override = mat
		q.extra_cull_margin = 0.5
	_anim = _cuerpo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_late()                                                # el primer golpe es el de plantarlo
	if not kit.m.replica:
		add_to_group("objetivo_combate")
	_avisa(float(_d["cada"]))


func _process(delta: float) -> void:
	if ko:
		return
	_t += delta
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit.m) or kit.m._estado == "ko":
		_irse()
		return
	if _duele > 0.0:                                       # le pegaron: se sacude
		_duele = maxf(0.0, _duele - delta * 4.0)
		_cuerpo.transform = _base * Transform3D(Basis(Vector3.BACK, 0.22 * _duele * sin(_t * 46.0)), Vector3.ZERO)
	if _t < float(_d["cada"]) * (_pulsos + 1):
		return
	_pulsos += 1
	_suena(kit)
	if _pulsos >= int(_d["pulsos"]):
		_irse()
	else:
		_avisa(float(_d["cada"]))


func _avisa(s: float) -> void:
	Luz.marca(get_parent(), global_position + Vector3.UP * 0.07, float(_golpe["r"]) * 0.97, s + 0.04, Color(1.0, 0.26, 0.16, 0.85))


func _late() -> void:
	if _anim != null and _anim.has_animation("Late"):
		_anim.stop()
		_anim.play("Late")
		_anim.advance(0.0)


func _suena(kit: Node) -> void:
	_late()
	Son.ef("jabali_rockero_ampli", global_position, 0.0, 1.0)
	for k in 2:
		Luz.onda(get_parent(), global_position + Vector3.UP * (0.08 + 0.35 * k), 0.3, float(_golpe["r"]) * (1.1 - 0.15 * k), 0.38 + 0.08 * k, ONDA)
	var j: Node3D = kit._jugador()
	if j == null or absf(j.global_position.y - global_position.y) > 1.5:
		return
	if Vector2(j.global_position.x - global_position.x, j.global_position.z - global_position.z).length() <= float(_golpe["r"]):
		kit.pego_parlante(j, _golpe, global_position)


func recibir_golpe(_danio: int, _de_bot := false) -> void:
	if ko:
		return
	vida -= 1.0
	_duele = 1.0
	Son.ef("bloqueo", global_position, -4.0, 0.8)
	Luz.soltar(get_parent(), global_position + Vector3.UP * 0.6, {"tex": "chispa", "n": 14, "vida": 0.45, "r": 0.2, "vel": [2.0, 4.5], "abre": 70.0, "grav": Vector3(0, -8.0, 0), "tam": [0.08, 0.18], "color": Luz.CHISPA})
	if vida <= 0.0:
		_romper()


func _romper() -> void:
	ko = true
	remove_from_group("objetivo_combate")
	Son.ef("jabali_rockero_se_rompe", global_position, 0.0, 1.0)
	var p := global_position + Vector3.UP * 0.5
	Luz.destello(get_parent(), p, 1.6, 0.18, Color(1.0, 0.92, 0.70, 0.95))
	Luz.soltar(get_parent(), p, {"tex": "chispa", "n": 40, "vida": 0.7, "r": 0.3, "vel": [2.5, 6.0], "abre": 80.0, "grav": Vector3(0, -8.0, 0), "tam": [0.10, 0.24], "color": Luz.CHISPA})
	Luz.soltar(get_parent(), p, {"tex": "humo", "tapa": 1.0, "n": 14, "vida": 1.1, "r": 0.3, "vel": [0.5, 1.4], "abre": 60.0, "grav": Vector3(0, 0.8, 0), "tam": [0.5, 1.1], "curva": "crece", "color": Luz.HUMO})
	var kit = _de.get_ref()
	if kit != null:
		kit.sin_parlante(true)
	queue_free()


## Se le acabó el tiempo: una bocanada, y ya lo tiene puesto de nuevo.
func _irse() -> void:
	ko = true
	remove_from_group("objetivo_combate")
	Luz.soltar(get_parent(), global_position + Vector3.UP * 0.4, {"tex": "humo", "tapa": 1.0, "n": 10, "vida": 0.6, "r": 0.3, "vel": [0.5, 1.2], "abre": 80.0, "tam": [0.4, 0.8], "curva": "crece", "color": Luz.POLVO})
	var kit = _de.get_ref()
	if kit != null:
		kit.sin_parlante(false)
	queue_free()
