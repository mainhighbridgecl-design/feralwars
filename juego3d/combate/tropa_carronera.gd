extends Node3D
## Balde, Colador y Escoba, los tres soldados de chatarra de la Hiena Carroñera. La siguen en fila cuando pasea, se quedan mirando cuando pelea (saltan si ella
## pega, se tapan si le pegan) y se tiran al piso cuando la ven caer. No pelean ni reciben golpes: son su público. En los ataques donde ella los usa (los
## lanza, los sube al tronco, rodean con ella) y en sus gestos en familia salen dentro de la animación; mientras, estos se guardan.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const COSAS := "res://arte3d/monstruos/hiena_carronera/cosas/"
const QUIENES := ["balde", "colador", "escoba"]
const PUESTOS := [Vector3(-1.45, 0, -0.95), Vector3(1.05, 0, -1.25), Vector3(1.85, 0, -0.70)]      # detrás de ella (medidas del modelo)
const LEJOS := 30.0                  # más lejos que esto de la cámara no se dibujan
const PASO := 3.4                    # bloques/s a los que corren para alcanzarla

var _de: WeakRef = null
var _s := []                         # por soldado: {n, piel, media, esq, c, d, i, k, salto, hace, falta, giro, mira}
var _guardados := false
var _t := 0.0
var _vida := 0.0
var _murio := -1.0
var _mira_cam := 0
var _se_ve := true


func preparar(kit: Node) -> void:
	_de = weakref(kit)
	name = "TropaDeLaCarronera"


func _ready() -> void:
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit.m):
		queue_free()
		return
	_vida = float(kit.m.vida)
	for i in QUIENES.size():
		var ruta: String = COSAS + QUIENES[i] + ".glb"
		if not ResourceLoader.exists(ruta):
			continue
		var n := (load(ruta) as PackedScene).instantiate() as Node3D
		add_child(n)
		n.scale = Vector3.ONE * float(kit.escala)
		n.global_position = _puesto(kit, i)
		var esq := n.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var nom: String = QUIENES[i].capitalize()
		var d := {"n": n, "piel": n.find_child("Piel", true, false), "media": n.find_child("PielMedia", true, false), "esq": esq, "c": esq.find_bone(nom + "C"), "d": esq.find_bone(nom + "D"), "i": esq.find_bone(nom + "I"),
				"k": esq.find_bone(nom + "K"), "c0": Vector3.ZERO, "salto": randf() * TAU, "hace": "", "va": 0.0, "falta": randf_range(1.0, 4.0), "giro": 0.0, "mira": 0.0, "corre": 0.0}
		d["c0"] = esq.get_bone_pose_position(d["c"])
		for q in [d["piel"], d["media"]]:
			(q as MeshInstance3D).material_override = kit.m._mat
		_s.append(d)


func _puesto(kit, i: int) -> Vector3:
	var p: Vector3 = kit.m.global_position + Basis(Vector3.UP, kit.modelo.rotation.y) * PUESTOS[i] * float(kit.escala)
	p.y = kit._suelo(p)
	return p


func _process(delta: float) -> void:
	var kit = _de.get_ref()
	if kit == null or not is_instance_valid(kit) or not is_instance_valid(kit.m):
		_nubes(get_parent())
		queue_free()
		return
	_t += delta
	_mira_cam -= 1
	if _mira_cam <= 0:
		_mira_cam = 8
		_mirar_camara(kit)
	var m: Node3D = kit.m
	if m._estado == "ko":
		_murio = maxf(0.0, _murio) + delta
	var guarda: bool = kit.usa_tropa() or (_murio >= 0.0 and _murio < 0.05)
	if guarda != _guardados:
		_guardados = guarda
		if _se_ve:
			_nubes(self)
		if not guarda:
			for i in _s.size():
				_s[i]["n"].global_position = _puesto(kit, i)
	for s in _s:
		s["n"].visible = _se_ve and not _guardados
	if not _se_ve or _guardados:
		_vida = float(m.vida)
		return
	var dolio := _vida - float(m.vida)
	_vida = float(m.vida)
	var pelea: bool = kit._en_pelea()
	var pega: bool = kit._que == kit.ACCION and kit._dio.has(true)
	var j: Node3D = kit._jugador()
	for i in _s.size():
		_uno(kit, i, delta, pelea, pega, dolio, j)


func _uno(kit, i: int, delta: float, pelea: bool, pega: bool, dolio: float, j: Node3D) -> void:
	var s: Dictionary = _s[i]
	var n: Node3D = s["n"]
	var meta := _puesto(kit, i)
	var d := meta - n.global_position
	d.y = 0.0
	var anda := 0.0
	if d.length() > (4.5 if pelea else 0.9) or (float(s["corre"]) > 0.0 and d.length() > 0.25):      # en la pelea se quedan mirando desde lejos
		s["corre"] = 1.0
		anda = minf(PASO * clampf(d.length(), 0.45, 1.3), d.length() / maxf(delta, 0.001))
		n.global_position += d.normalized() * anda * delta
		s["mira"] = atan2(d.x, d.z)
	else:
		s["corre"] = 0.0
		var ve: Vector3 = (j.global_position if j != null and (pelea or j.global_position.distance_to(n.global_position) < 6.0) else kit.m.global_position + kit._frente() * 3.0) - n.global_position
		s["mira"] = atan2(ve.x, ve.z)
	n.global_position.y = lerpf(n.global_position.y, kit._suelo(n.global_position), clampf(delta * 9.0, 0.0, 1.0))
	n.rotation.y = lerp_angle(n.rotation.y, float(s["mira"]), clampf(delta * 7.0, 0.0, 1.0))
	# --- qué hace
	s["falta"] = float(s["falta"]) - delta
	s["va"] = float(s["va"]) + delta
	if pega and s["hace"] != "salta":
		_hace(s, "salta")
	elif dolio > 0.5 and s["hace"] == "":
		_hace(s, "se_tapa")
	elif float(s["falta"]) <= 0.0 and s["hace"] == "" and anda == 0.0:
		_hace(s, ["saluda", "salta", "se_rasca"][randi() % 3] if not pelea else ["salta", "salta", "se_tapa", "saluda"][randi() % 4])
	var v: float = s["va"]
	var alza_d := 0.0                                      # brazos: 0 colgando · 1 arriba
	var alza_i := 0.0
	var salto := 0.0
	var cabeza := Vector3(0.0, 0.16 * sin(_t * 0.9 + i * 2.0), 0.05 * sin(_t * 1.6 + i))
	var hunde := 0.02 * sin(_t * 3.4 + i * 1.3)
	match str(s["hace"]):
		"salta":
			salto = absf(sin(v * 9.0)) * 0.34
			alza_d = 0.95
			alza_i = 0.95
			cabeza.x = -0.25
			if v > 1.05:
				_hace(s, "")
		"saluda":
			alza_d = smoothstep(0.0, 0.18, v) * (1.0 - smoothstep(1.1, 1.35, v)) * 0.8
			if v > 1.4:
				_hace(s, "")
		"se_rasca":
			alza_i = smoothstep(0.0, 0.2, v) * (1.0 - smoothstep(1.2, 1.4, v)) * (0.82 + 0.10 * sin(v * 30.0))
			cabeza.z += 0.25 * alza_i
			if v > 1.5:
				_hace(s, "")
		"se_tapa":
			alza_d = 0.75
			alza_i = 0.75
			hunde -= 0.10 * (1.0 - smoothstep(0.5, 0.75, v))
			cabeza.x = 0.45
			if v > 0.8:
				_hace(s, "")
	if anda > 0.1:                                         # corren a saltitos, con los brazos al aire
		s["salto"] = float(s["salto"]) + delta * 13.0
		salto = maxf(salto, absf(sin(float(s["salto"]))) * 0.16)
		alza_d = 0.45 + 0.25 * sin(float(s["salto"]))
		alza_i = 0.45 - 0.25 * sin(float(s["salto"]))
		cabeza.z = 0.14 * sin(float(s["salto"]))
	if _murio >= 0.0:                                      # la vieron caer
		alza_d = 0.0
		alza_i = 0.0
		cabeza = Vector3(0.55, 0.0, 0.0)
		n.rotation.x = -1.35 * smoothstep(2.2, 2.6, _murio)
	var e: Skeleton3D = s["esq"]
	e.set_bone_pose_position(0, Vector3.UP * salto)           # el palo y su base saltan con él
	e.set_bone_pose_position(s["c"], s["c0"] + Vector3.UP * hunde)
	e.set_bone_pose_rotation(s["k"], Quaternion.from_euler(cabeza))
	e.set_bone_pose_rotation(s["d"], Quaternion.from_euler(Vector3(0, 0, 2.5 * alza_d + 0.05 * sin(_t * 2.0 + i))))
	e.set_bone_pose_rotation(s["i"], Quaternion.from_euler(Vector3(0, 0, -2.5 * alza_i - 0.05 * sin(_t * 2.0 + i))))


func _hace(s: Dictionary, que: String) -> void:
	s["hace"] = que
	s["va"] = 0.0
	if que == "":
		s["falta"] = randf_range(1.2, 5.0)


func _nubes(donde: Node) -> void:
	for s in _s:
		if is_instance_valid(s["n"]):
			Luz.soltar(donde, s["n"].global_position + Vector3.UP * 0.35, {"tex": "humo", "tapa": 1.0, "n": 7, "vida": 0.45, "r": 0.18, "vel": [0.4, 1.1], "abre": 80.0, "freno": 3.0, "tam": [0.35, 0.7], "curva": "crece", "color": Luz.POLVO})


func _mirar_camara(kit) -> void:
	var cam := get_viewport().get_camera_3d()
	var lejos := cam.global_position.distance_to(kit.m.global_position) if cam != null and cam.projection == Camera3D.PROJECTION_PERSPECTIVE else 12.0
	_se_ve = int(kit._calidad) < 3 and lejos < LEJOS
	var cerca: bool = lejos < 9.0 and int(kit._calidad) < 2
	for s in _s:
		s["piel"].visible = cerca
		s["media"].visible = not cerca
