extends Node3D
## La mina saltarina del Zorrillo Granadero: cae al piso, se arma y espera. La luz late amarilla mientras se arma y roja cuando ya está lista; el círculo
## dice hasta dónde la pisas. Si la pisan hace «clic», salta y manda por el aire al que siga encima. Pasados `s` segundos, o si él cae, se apaga sola.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Son := preload("res://juego3d/audio/son.gd")
const MODELO := "res://arte3d/monstruos/zorrillo_granadero/mina.glb"
const AGUA := Color(0.30, 0.86, 0.98)
const TAM := 2.3                     # el modelo mide lo que en su mano; en el piso se ve desde lejos
const SALTA_ALTO := 0.55             # bloques que da el brinco antes de reventar

var _de: WeakRef = null
var _d := {}
var _golpe := {}
var _donde := Vector3.ZERO
var _t := 0.0
var _pisada := -1.0
var _cuerpo: Node3D = null
var _foco: StandardMaterial3D = null
var _aro: Node3D = null


func preparar(kit: Node, d: Dictionary, golpe: Dictionary, donde: Vector3) -> void:
	_de = weakref(kit)
	_d = d
	_golpe = golpe
	_donde = donde
	name = "MinaSaltarina"


func colocar() -> void:
	global_position = _donde
	_cuerpo = Node3D.new()
	add_child(_cuerpo)
	if ResourceLoader.exists(MODELO):
		var c := (load(MODELO) as PackedScene).instantiate() as Node3D
		_de.get_ref().pintar(c)
		c.scale = Vector3.ONE * TAM
		_cuerpo.add_child(c)
	var bola := SphereMesh.new()
	bola.radius = 0.055
	bola.height = 0.11
	bola.radial_segments = 10
	bola.rings = 5
	_foco = StandardMaterial3D.new()
	_foco.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bola.material = _foco
	var luz := MeshInstance3D.new()
	luz.mesh = bola
	luz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	luz.position.y = 0.075 * TAM
	_cuerpo.add_child(luz)
	_aro = Luz.marca(get_parent(), _donde + Vector3.UP * 0.05, float(_golpe["r"]), float(_d["s"]), Color(AGUA, 0.85))


func _process(delta: float) -> void:
	if _foco == null:
		return
	_t += delta
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit.m) or kit.m._estado == "ko" or (_pisada < 0.0 and _t >= float(_d["s"])):
		_apagar()
		return
	var lista := _t >= float(_d["arma"])
	var late := 0.5 + 0.5 * sin(_t * (34.0 if _pisada >= 0.0 else 9.0 if lista else 5.0))
	_foco.albedo_color = (Color(1.0, 0.12, 0.06) if lista else Color(1.0, 0.75, 0.15)) * (0.35 + 0.65 * late)
	if _pisada >= 0.0:
		var f := clampf((_t - _pisada) / float(_d["salta"]), 0.0, 1.0)
		_cuerpo.position.y = SALTA_ALTO * f * f            # el resorte la levanta
		if f >= 1.0:
			_saltar(kit)
	elif lista:
		var j := _encima(kit)
		if j != null:
			_pisada = _t
			Son.ef("zorrillo_granadero_clic", global_position)


## Quién la está pisando. En las copias, solo cuenta el jugador contra el que pelea (a los demás no les hace nada).
func _encima(kit) -> Node3D:
	if kit.m.replica and not kit.m.ajeno():
		return null
	var j: Node3D = kit._jugador()
	if j == null or absf(j.global_position.y - global_position.y) > 0.5:
		return null                                        # saltando no la pisa
	var p := j.global_position - global_position
	return j if Vector2(p.x, p.z).length() <= float(_golpe["r"]) else null


func _saltar(kit) -> void:
	var p := _cuerpo.global_position + Vector3.UP * 0.1
	Son.ef("zorrillo_granadero_salta", p)
	Luz.onda(get_parent(), _donde + Vector3.UP * 0.08, 0.2, float(_golpe["r"]) * 1.25, 0.4, Color(AGUA, 0.9))
	Luz.destello(get_parent(), p, 1.3, 0.15, Color(0.9, 0.98, 1.0, 0.95))
	for k in 3:                                            # aros de aire que suben con el que sale volando
		Luz.aro(get_parent(), _donde + Vector3.UP * (0.3 + 0.55 * k), Vector3.UP, 0.25, 0.85 - 0.12 * k, 0.35 + 0.12 * k, Color(AGUA, 0.8))
	Luz.soltar(get_parent(), p, {"tex": "trazo", "larga": 2.4, "tapa": 0.6, "n": 26, "vida": 0.55, "r": 0.3, "abre": 22.0, "vel": [3.0, 6.0], "grav": Vector3(0, -6.0, 0), "tam": [0.10, 0.2],
			"color": [[0.0, Color(AGUA, 0.0)], [0.1, Color(AGUA, 1.0)], [1.0, Color(AGUA, 0.0)]]})
	Luz.soltar(get_parent(), _donde + Vector3.UP * 0.1, {"tex": "humo", "tapa": 1.0, "n": 14, "vida": 0.8, "forma": "anillo", "r": 0.35, "afuera": true, "alza": 0.4, "vel": [1.0, 2.4], "freno": 3.5, "tam": [0.35, 0.85],
			"curva": "crece", "color": Luz.POLVO})
	var j := _encima(kit)
	if j != null:
		kit.piso_mina(j, _golpe)
	_fuera()


## Se le acabó la pila.
func _apagar() -> void:
	Luz.soltar(get_parent(), global_position + Vector3.UP * 0.12, {"tex": "humo", "tapa": 1.0, "n": 6, "vida": 0.8, "r": 0.06, "vel": [0.2, 0.6], "tam": [0.15, 0.4], "curva": "crece", "color": Luz.POLVO})
	_fuera()


func _fuera() -> void:
	set_process(false)
	if is_instance_valid(_aro):
		_aro.queue_free()
	queue_free()
