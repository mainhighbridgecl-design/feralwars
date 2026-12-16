extends "res://juego3d/combate/monstruo3d.gd"
## Jefe de un santuario: un monstruo de siempre (persigue, golpea, vida compartida por el servidor) con el modelo
## animado de un jefe elemental (juego3d/jefes/jefe_elemental.gd) y un ataque especial de su elemento:
##   0  un círculo bajo el que persigue (cada vez)
##   1  una onda alrededor del jefe: hay que alejarse (uno de cada tres)
##   2  tres círculos alrededor del que persigue (con furia: bajo la mitad de vida)
## El especial lo decide el que mueve al jefe (al_especial lo manda al servidor y este al resto del grupo); cada
## cliente lo dibuja con lanzar_especial() y se aplica a sí mismo el daño si quedó adentro.
## datos extra (de santuarios.json): jefe (id del modelo), elemento, especial_cada, ataque_especial.

const JefeElemental := preload("res://juego3d/jefes/jefe_elemental.gd")
const AVISO_S := 1.5               # lo que dura el aviso en el suelo antes del golpe
const RADIO_CIRCULO := 3.0
const RADIO_ONDA := 6.5

var jefe: Node3D = null
var al_especial: Callable          # (k, x, z): el que mueve al jefe avisa al servidor
var al_golpe: Callable             # (): empezó su golpe normal (el servidor lo reenvía al resto del grupo)
var _presentando := 4.0
var _especial_en := 4.0
var _cuenta := 0
var _con_furia := false


func _poner_modelo(_ruta: String, _es_bajo: bool) -> void:
	if _modelo != null and is_instance_valid(_modelo):
		return
	_modelo = Node3D.new()
	_modelo.set_meta("es_bajo", false)
	jefe = JefeElemental.new()
	_modelo.add_child(jefe)
	jefe.preparar(str(datos.get("jefe", datos.get("id", ""))))
	if jefe.get("_cuerpo") != null:
		jefe._cuerpo.rotation.y = -float(jefe.get("_frente_yaw"))   # el frente del modelo hacia +Z
	_mallas.clear()
	_pivote.add_child(_modelo)


## Golpe normal: el que mueve al jefe le pega a su jugador (monstruo3d) y avisa; en los demás clientes el jefe
## hace el mismo golpe (golpe_remoto) y le pega al jugador de ese cliente si está a su alcance.
func _atacar() -> void:
	super._atacar()
	if not replica and al_golpe.is_valid():
		al_golpe.call()


func golpe_remoto() -> void:
	if not replica or _estado == "ko" or _t_telegr >= 0.0 or jugador == null or not is_instance_valid(jugador):
		return
	_mirar(_plano(jugador.global_position - global_position))
	_atacar()


func presentar() -> void:
	if jefe != null:
		jefe.aparecer(true)
	_presentando = 4.0
	_especial_en = 6.0


func poner_calidad(n: int) -> void:
	super.poner_calidad(n)
	if jefe != null:
		jefe.poner_calidad(n)


func flash_impacto(fuerte := false, pos_atacante := Vector3.ZERO) -> void:
	super.flash_impacto(fuerte, pos_atacante)
	if jefe != null:
		jefe.golpe(fuerte)


func _caer() -> void:
	super._caer()
	_modelo.rotation.z = 0.0                     # no se tumba: se hunde en el suelo y estalla
	if jefe != null:
		jefe.estallido(320, 7.0, 1.8)
		jefe.onda_choque(9.0, 1.2)
	var tw := create_tween()
	tw.tween_property(_modelo, "position:y", -float(datos.get("alto", 3.0)) * 1.1, TIEMPO_KO).set_ease(Tween.EASE_IN)


func _process(delta: float) -> void:
	if _presentando > 0.0:
		_presentando -= delta
		_actualizar_barra()
		_animar_vida(delta)
		return
	super._process(delta)
	if _estado == "ko" or vida <= 0.0:
		return
	if not _con_furia and vida < vida_max * 0.5:
		_con_furia = true
		mult_furia = 1.2
		if jefe != null:
			jefe.poner_furia(0.7, true)
		Son.ef("jefe_rugido", global_position)
	if replica or esperando_red or _estado != "caza" or jugador == null or not is_instance_valid(jugador):
		return
	_especial_en -= delta
	if _especial_en > 0.0:
		return
	var cada := float(datos.get("especial_cada", 8.0))
	_especial_en = cada * (0.7 if _con_furia else 1.0)
	_cuenta += 1
	var k := 0
	if _cuenta % 3 == 0:
		k = 1
	elif _con_furia and _cuenta % 2 == 0:
		k = 2
	var donde := global_position if k == 1 else jugador.global_position
	lanzar_especial(k, donde)
	if al_especial.is_valid():
		al_especial.call(k, donde.x, donde.z)


## Dibuja el especial k en "donde" (global) y, al terminar el aviso, le pega al jugador de este cliente si está adentro.
func lanzar_especial(k: int, donde: Vector3) -> void:
	if _estado == "ko":
		return
	donde.y = global_position.y
	var centros: Array[Vector3] = []
	var radio := RADIO_CIRCULO
	match k:
		1:
			centros = [global_position]
			radio = RADIO_ONDA
		2:
			for i in 3:
				var a := randf() * TAU / 3.0 + i * TAU / 3.0
				centros.append(donde + Vector3(cos(a), 0, sin(a)) * 2.6)
		_:
			centros = [donde]
	if jefe != null:
		jefe.poner_furia(maxf(jefe.furia, 0.8))
		jefe.encarar(donde)
	var color: Color = jefe.color_elemento if jefe != null else Color(1, 0.5, 0.2)
	var marcas: Array[Node3D] = []
	for c in centros:
		marcas.append(_marca(c, radio, color))
	Son.ef("jefe_rugido", global_position, -6.0)
	await get_tree().create_timer(AVISO_S).timeout
	for m in marcas:
		if is_instance_valid(m):
			m.queue_free()
	if not is_inside_tree() or _estado == "ko":
		return
	for c in centros:
		_impacto(c, radio, color)
	if jugador == null or not is_instance_valid(jugador) or jugador.get("ko") == true:
		return
	for c in centros:
		if _plano(jugador.global_position - c).length() <= radio:
			var base := float(datos.get("ataque_especial", float(datos.get("ataque", 100)) * 1.6))
			if jugador.has_method("recibir_danio"):
				jugador.recibir_danio(int(round(randf_range(base * 0.9, base * 1.1))), self)
			break


## Aviso en el suelo: un disco del color del elemento que se va llenando hasta el borde.
func _marca(c: Vector3, radio: float, color: Color) -> Node3D:
	var n := Node3D.new()
	get_parent().add_child(n)
	n.global_position = c + Vector3.UP * 0.06
	var borde := MeshInstance3D.new()
	var aro := TorusMesh.new()
	aro.inner_radius = radio - 0.12
	aro.outer_radius = radio
	aro.rings = 48
	borde.mesh = aro
	borde.scale = Vector3(1, 0.05, 1)
	borde.material_override = _mat_brillo(color.lightened(0.3), 0.95)
	n.add_child(borde)
	var lleno := MeshInstance3D.new()
	var disco := CylinderMesh.new()
	disco.top_radius = radio
	disco.bottom_radius = radio
	disco.height = 0.02
	disco.radial_segments = 40
	lleno.mesh = disco
	lleno.material_override = _mat_brillo(color, 0.32)
	lleno.scale = Vector3(0.05, 1, 0.05)
	n.add_child(lleno)
	var tw := n.create_tween()
	tw.tween_property(lleno, "scale", Vector3.ONE, AVISO_S)
	for mi in [borde, lleno]:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n


## El golpe: columna de luz del elemento, chispas y (eléctrico) rayos del cielo.
func _impacto(c: Vector3, radio: float, color: Color) -> void:
	var elem := str(datos.get("elemento", ""))
	var n := Node3D.new()
	get_parent().add_child(n)
	n.global_position = c
	var columna := MeshInstance3D.new()
	var cil := CylinderMesh.new()
	cil.top_radius = radio * 0.75
	cil.bottom_radius = radio
	cil.height = 6.0
	columna.mesh = cil
	columna.position.y = 3.0
	var m := _mat_brillo(color.lightened(0.2), 0.55)
	columna.material_override = m
	columna.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(columna)
	var p := CPUParticles3D.new()
	p.amount = 60
	p.lifetime = 1.0
	p.one_shot = true
	p.explosiveness = 0.95
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = radio * 0.7
	p.direction = Vector3.UP
	p.spread = 50.0
	p.gravity = Vector3(0, -6.0 if elem in ["agua", "naturaleza"] else 1.5, 0)
	p.initial_velocity_min = 2.0
	p.initial_velocity_max = 6.0
	p.scale_amount_min = 0.05
	p.scale_amount_max = 0.12
	var caja := BoxMesh.new()
	caja.size = Vector3.ONE
	p.mesh = caja
	p.material_override = _mat_brillo(color.lightened(0.4), 1.0)
	n.add_child(p)
	p.emitting = true
	var luz := OmniLight3D.new()
	luz.light_color = color
	luz.light_energy = 4.0
	luz.omni_range = radio * 2.5
	luz.position.y = 1.0
	n.add_child(luz)
	if elem == "electrico" and jefe != null:
		for i in 3:
			jefe.rayo(c + Vector3(randf_range(-1, 1), 12, randf_range(-1, 1)), c + Vector3(randf_range(-radio, radio) * 0.5, 0, randf_range(-radio, radio) * 0.5), 0.25, 0.09)
	var sonido := {"fuego": "hab_fuego", "agua": "hab_agua", "electrico": "hab_electricidad"}
	Son.ef(str(sonido.get(elem, "hab_fuego")), c, -2.0)
	var tw := n.create_tween().set_parallel(true)
	tw.tween_property(columna, "scale", Vector3(1.15, 0.2, 1.15), 0.5)
	tw.tween_property(m, "albedo_color:a", 0.0, 0.5)
	tw.tween_property(luz, "light_energy", 0.0, 0.6)
	tw.chain().tween_interval(0.6)
	tw.chain().tween_callback(n.queue_free)
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.get_parent() != null and cam.get_parent().has_method("sacudir"):
		cam.get_parent().sacudir(0.12, 0.25)


func _mat_brillo(c: Color, alfa: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(c.r, c.g, c.b, alfa)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m
