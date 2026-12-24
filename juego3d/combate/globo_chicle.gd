extends Node3D
## El globo de chicle de la Hiena Punk: sale de su boca, flota despacio detrás del jugador y, si lo toca, se le pega en las manos. Un golpe cualquiera
## (de cerca o de lejos) lo revienta sin que haga nada: por eso está entre los objetivos del jugador. Solo se revienta a los `s` segundos.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Son := preload("res://juego3d/audio/son.gd")
const COLOR := Color(0.45, 0.60, 0.98)                           # arándano
const TOCA := 0.70                   # a cuántos bloques se le pega
const ALTO := 1.05                   # a qué altura flota

var vida := 1.0
var ko := false
var radio := 0.40                    # el jugador le pega al borde, no al centro

var _de: WeakRef = null
var _golpe := {}
var _rapidez := 1.6
var _queda := 7.0
var _t := 0.0
var _boca := Vector3.ZERO
var _bola: MeshInstance3D = null


func preparar(kit: Node, d: Dictionary, golpe: Dictionary, boca: Vector3) -> void:
	_de = weakref(kit)
	_golpe = golpe
	_rapidez = float(d["velocidad"])
	_queda = float(d["s"])
	_boca = boca
	name = "GloboDeChicle"


func colocar() -> void:
	var kit = _de.get_ref()
	global_position = Vector3(_boca.x, kit._suelo(_boca), _boca.z)
	if not kit.m.replica:
		add_to_group("objetivo_combate")
	var malla := SphereMesh.new()
	malla.radius = 0.40
	malla.height = 0.80
	malla.radial_segments = 20
	malla.rings = 10
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(COLOR, 0.86)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.roughness = 0.12
	mat.metallic_specular = 0.7
	mat.rim_enabled = true
	mat.rim = 0.7
	mat.rim_tint = 0.3
	mat.emission_enabled = true
	mat.emission = COLOR * 0.25
	malla.material = mat
	_bola = MeshInstance3D.new()
	_bola.mesh = malla
	_bola.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(_bola)
	_bola.position.y = _boca.y - global_position.y


func _process(delta: float) -> void:
	if ko:
		return
	_t += delta
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit.m) or kit.m._estado == "ko" or _t > _queda:
		reventar()
		return
	var j: Node3D = kit._jugador()
	var sale := clampf(_t / 0.7, 0.0, 1.0)
	if j != null:
		var d := j.global_position - global_position
		d.y = 0.0
		if d.length() < TOCA and absf(j.global_position.y - global_position.y) < 1.5:
			kit.pego_globo(j, _golpe)
			reventar(true)
			return
		global_position += d.normalized() * minf(_rapidez * (0.4 + 0.6 * sale) * delta, d.length())
		global_position.y = lerpf(global_position.y, kit._suelo(global_position), clampf(delta * 6.0, 0.0, 1.0))
	_bola.position.y = lerpf(_boca.y - global_position.y, ALTO, smoothstep(0.0, 1.0, sale)) + 0.09 * sin(_t * 3.4) * sale
	var k := 0.05 * sin(_t * 7.0)
	_bola.scale = Vector3(1.0 + k, 1.0 - k, 1.0 + k) * (1.0 + 0.06 * maxf(0.0, _t - _queda + 1.2) * sin(_t * 30.0))


func recibir_golpe(_danio: int, _de_bot := false) -> void:
	reventar()


func reventar(pego := false) -> void:
	if ko:
		return
	ko = true
	vida = 0.0
	remove_from_group("objetivo_combate")
	var p := _bola.global_position
	Son.ef("hiena_punk_plop", p, 0.0, 0.9 if pego else 1.1)
	Luz.soltar(get_parent(), p, {"tex": "suave", "tapa": 1.0, "n": 24, "vida": 0.6, "r": 0.3, "forma": "bola", "afuera": true, "vel": [1.4, 3.2], "grav": Vector3(0, -7.0, 0), "tam": [0.10, 0.26],
			"color": [[0.0, Color(COLOR, 1.0)], [0.8, Color(COLOR, 0.95)], [1.0, Color(COLOR, 0.0)]]})
	Luz.destello(get_parent(), p, 1.1, 0.15, Color(0.9, 0.94, 1.0, 0.9))
	queue_free()
