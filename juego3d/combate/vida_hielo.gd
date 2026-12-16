extends Node3D
## Vida de los monstruos de hielo del Glaciar ("hielo" en monstruos.json; dic 2026).
## Va de hijo del monstruo (monstruo3d.gd) y solo es decoración: no cambia la red ni el servidor.
##   comun       escarcha que cae del cuerpo, destellos y, al morir, estalla en trozos de hielo.
##   cria        Cristalito: ojitos rojos que brillan y escarcha fina.
##   rebote      Escarchito: rebota aplastándose y suelta nieve al caer.
##   flota       Carámbalo: sube y baja, gira despacio y gotea esquirlas.
##   espectro    Espectro Helado: flota, niebla helada que cae del manto y farol de almas que titila.
##   puntas      Errante Glacial: al caminar brotan puntas de hielo (las grandes delante); duran 2 s y se quiebran.
##               Quien las pisa queda frenado un segundo.
##   arana       Cristarácnido: ocho ojos rojos, vaho rojo y escarcha negra.
##   golem       Gólem de Glaciar: corazón de gema violeta que late y vapor por las grietas; el suelo tiembla al andar.
##   vigia       Vigía Sin Rostro: niebla espesa, luz fría en la ranura de la cara y copos que giran a su alrededor.
## Calidad (monstruo3d.poner_calidad la pasa): 0-1 todo · 2 sin luces · 3 casi nada (solo puntas y estallido).

const Estados := preload("res://juego3d/habilidades/estados.gd")
const CuerpoHielo := preload("res://juego3d/combate/cuerpo_hielo.gd")

## Colores de cada tipo: [principal, brillo, luz]
const TONOS := {
	"cria": [Color(0.72, 0.9, 1.0), Color(1.0, 0.25, 0.22), Color(1.0, 0.2, 0.2)],
	"rebote": [Color(0.86, 0.96, 1.0), Color(0.6, 0.88, 1.0), Color(0.55, 0.85, 1.0)],
	"flota": [Color(0.7, 0.92, 1.0), Color(0.45, 0.95, 1.0), Color(0.4, 0.85, 1.0)],
	"espectro": [Color(0.55, 0.78, 0.95), Color(0.4, 1.0, 0.95), Color(0.35, 0.95, 1.0)],
	"puntas": [Color(0.66, 0.9, 1.0), Color(0.35, 0.85, 1.0), Color(0.4, 0.8, 1.0)],
	"arana": [Color(0.3, 0.35, 0.45), Color(1.0, 0.12, 0.1), Color(1.0, 0.15, 0.12)],
	"golem": [Color(0.75, 0.9, 1.0), Color(0.75, 0.4, 1.0), Color(0.7, 0.35, 1.0)],
	"vigia": [Color(0.4, 0.5, 0.65), Color(0.55, 0.9, 1.0), Color(0.5, 0.85, 1.0)],
}

## Puntas del Errante: cada cuánto salen, cuánto tardan en crecer y cuánto duran (como el diseño).
const PUNTAS_CADA := 0.3
const PUNTAS_CRECE := 0.15
const PUNTAS_DURA := 2.0
const PUNTAS_MAX := 48
const PUNTAS_FRENO := 20.0        # % de lentitud
const PUNTAS_FRENO_S := 1.0

static var _mat_punta: StandardMaterial3D = null
static var _mat_punta_oscura: StandardMaterial3D = null
static var _malla_punta: CylinderMesh = null
static var _mallas_part := {}

var m: Node3D = null              # el monstruo
var tipo := ""
var alto := 1.0
var radio := 0.5
var _t := 0.0
var _fase := 0.0
var _escarcha: CPUParticles3D = null
var _extra: CPUParticles3D = null
var _destellos: CPUParticles3D = null
var _luz: OmniLight3D = null
var _luz_base := 0.0
var _puntas: Array[Dictionary] = []
var _cada := 0.0
var _lado := 1.0
var _muerto := false
var _en_suelo := true
var _cuerpo: CuerpoHielo = null    # cuerpo_hielo.gd
var _destello := 0.0
var _modelo_cuerpo: Node3D = null
var _calidad := 2


func preparar(monstruo: Node3D, t: String, calidad: int) -> void:
	_calidad = calidad
	m = monstruo
	tipo = t
	var d: Dictionary = m.datos
	alto = float(d.get("alto", 1.0))
	radio = float(d.get("radio", 0.5))
	_fase = randf() * TAU
	name = "VidaHielo"


func _ready() -> void:
	var c: Array = TONOS.get(tipo, TONOS["flota"])
	var principal: Color = c[0]
	var brillo: Color = c[1]
	# escarcha que cae del cuerpo (todos)
	_escarcha = _particulas(int(clampf(alto * 7.0, 8.0, 40.0)), 2.2, principal, alto * 0.03 + 0.03)
	_escarcha.position = Vector3(0, alto * 0.55, 0)
	_escarcha.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_escarcha.emission_box_extents = Vector3(radio * 0.9, alto * 0.35, radio * 0.9)
	_escarcha.direction = Vector3.DOWN
	_escarcha.spread = 25.0
	_escarcha.gravity = Vector3(0, -0.6, 0)
	_escarcha.initial_velocity_min = 0.05
	_escarcha.initial_velocity_max = 0.3
	add_child(_escarcha)
	# destellos de cristal
	_destellos = _particulas(int(clampf(alto * 3.0, 4.0, 18.0)), 0.6, Color(1, 1, 1), alto * 0.02 + 0.025)
	_destellos.position = Vector3(0, alto * 0.5, 0)
	_destellos.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	_destellos.emission_sphere_radius = maxf(radio, alto * 0.4)
	_destellos.gravity = Vector3.ZERO
	_destellos.initial_velocity_max = 0.0
	_destellos.scale_amount_curve = _curva_destello()
	add_child(_destellos)
	match tipo:
		"espectro", "vigia":
			# niebla helada que cae y se arrastra por el suelo
			_extra = _particulas(int(clampf(alto * 6.0, 14.0, 44.0)), 2.6, Color(principal, 0.35), alto * 0.09 + 0.12, true)
			_extra.position = Vector3(0, alto * (0.25 if tipo == "espectro" else 0.15), 0)
			_extra.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			_extra.emission_sphere_radius = radio * 0.9
			_extra.direction = Vector3.DOWN
			_extra.spread = 70.0
			_extra.gravity = Vector3(0, -0.25, 0)
			_extra.initial_velocity_min = 0.1
			_extra.initial_velocity_max = 0.45
			_extra.damping_min = 0.4
			_extra.damping_max = 0.8
			_extra.scale_amount_curve = _curva_niebla()
			add_child(_extra)
			if tipo == "vigia":                           # copos que giran alrededor
				var copos := _particulas(24, 3.0, Color(0.85, 0.95, 1.0), 0.07)
				copos.position = Vector3(0, alto * 0.6, 0)
				copos.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
				copos.emission_ring_axis = Vector3.UP
				copos.emission_ring_radius = radio * 2.2
				copos.emission_ring_inner_radius = radio * 1.4
				copos.emission_ring_height = alto * 0.6
				copos.tangential_accel_min = 0.4
				copos.tangential_accel_max = 0.8
				copos.gravity = Vector3(0, -0.15, 0)
				copos.initial_velocity_max = 0.0
				add_child(copos)
		"golem":
			# vapor que escapa por las grietas
			_extra = _particulas(18, 1.8, Color(0.85, 0.92, 1.0, 0.3), 0.35, true)
			_extra.position = Vector3(0, alto * 0.55, 0)
			_extra.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			_extra.emission_sphere_radius = radio * 0.8
			_extra.direction = Vector3.UP
			_extra.spread = 40.0
			_extra.gravity = Vector3(0, 0.35, 0)
			_extra.initial_velocity_min = 0.2
			_extra.initial_velocity_max = 0.5
			_extra.scale_amount_curve = _curva_niebla()
			add_child(_extra)
		"arana":
			# vaho rojo bajo el cuerpo
			_extra = _particulas(14, 2.0, Color(0.6, 0.05, 0.05, 0.28), 0.45, true)
			_extra.position = Vector3(0, alto * 0.25, 0)
			_extra.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
			_extra.emission_sphere_radius = radio * 0.7
			_extra.gravity = Vector3(0, 0.1, 0)
			_extra.initial_velocity_max = 0.15
			_extra.scale_amount_curve = _curva_niebla()
			add_child(_extra)
		"flota", "cria":
			_extra = null
	# luz del tipo (farol, corazón, ojos)
	_luz = OmniLight3D.new()
	_luz.light_color = c[2]
	_luz.shadow_enabled = false
	match tipo:
		"espectro":
			_luz.position = Vector3(radio * 0.6, alto * 0.45, radio * 0.5)   # el farol, en la mano
			_luz_base = 1.4
		"golem":
			_luz.position = Vector3(0, alto * 0.6, radio * 0.6)               # corazón en el pecho
			_luz_base = 1.6
		"vigia":
			_luz.position = Vector3(0, alto * 0.86, radio * 0.6)              # ranura de la cara
			_luz_base = 1.2
		"arana", "cria":
			_luz.position = Vector3(0, alto * 0.55, radio * 0.7)              # ojos
			_luz_base = 0.9 if tipo == "arana" else 0.35
		_:
			_luz.position = Vector3(0, alto * 0.5, 0)
			_luz_base = 0.45
	_luz.omni_range = maxf(2.0, alto * 1.6 + radio * 2.0)
	_luz.light_energy = _luz_base
	add_child(_luz)
	_brillo_material(brillo)
	poner_calidad(_calidad)


## El modelo es del shader voxel del monstruo: le damos un tinte frío permanente.
func _brillo_material(_c: Color) -> void:
	var mat: ShaderMaterial = m.get("_mat")
	if mat != null and not m._es_jefe():
		mat.set_shader_parameter("fuerza_rim", 0.7 if tipo in ["arana", "vigia"] else 0.55)


func poner_calidad(n: int) -> void:
	_calidad = n
	if _luz != null:
		_luz.visible = n < 2
	if _escarcha != null:
		_escarcha.emitting = n < 3
	if _destellos != null:
		_destellos.emitting = n < 2
	if _extra != null:
		_extra.emitting = n < 3
	for h in get_children():
		if h is CPUParticles3D and h != _escarcha and h != _destellos and h != _extra:
			(h as CPUParticles3D).emitting = n < 2


func _process(delta: float) -> void:
	if m == null or not is_instance_valid(m):
		return
	_t += delta
	var ko: bool = str(m.get("_estado")) == "ko"
	if ko and not _muerto:
		_muerto = true
		_al_morir()
		for h in get_children():
			if h is CPUParticles3D:
				(h as CPUParticles3D).emitting = false
		if _luz != null:
			_luz.visible = false
	_actualizar_puntas(delta)
	var andando: bool = m.get("_andando") == true
	# el cuerpo por piezas (cuerpo_hielo.gd): respira, mira, acciones de espera, pasos, ataque, muerte
	var modelo: Node3D = m.get("_modelo")
	if modelo != _modelo_cuerpo:
		_modelo_cuerpo = modelo
		_cuerpo = _nuevo_cuerpo()
		if not _cuerpo.preparar(m, tipo, modelo):
			_cuerpo = null                                    # modelo liviano (calidad 3): no se anima
	if _cuerpo != null:
		_cuerpo.vivir(delta)
		if _cuerpo.golpe_ahora and _calidad < 3 and not _muerto:
			_al_golpear()
		if tipo == "rebote" and andando:                      # nieve al caer de cada saltito
			var abajo := absf(sin(_cuerpo._fase)) < 0.15
			if abajo and not _en_suelo:
				_estallar(m.global_position + Vector3.UP * 0.05, 0.35, 6)
			_en_suelo = abajo
	if _muerto:
		_muerte(delta)
		return
	_destello = maxf(0.0, _destello - delta * 4.0)
	# luces vivas
	if _luz != null and _luz.visible:
		var e := _luz_viva(_luz_base)
		match tipo:
			"espectro":                                       # farol que titila como llama de almas
				e *= 0.75 + 0.25 * sin(_t * 11.0) * sin(_t * 4.3 + 1.0) + randf() * 0.12
			"golem":                                          # late como un corazón (doble golpe)
				var p := fmod(_t * 0.9 + _fase, 1.0)
				e *= 0.55 + 0.6 * (exp(-pow((p - 0.1) * 14.0, 2.0)) + 0.7 * exp(-pow((p - 0.3) * 14.0, 2.0)))
			"vigia":
				e *= 0.6 + 0.4 * (0.5 + 0.5 * sin(_t * 0.8 + _fase)) + (0.5 if randf() < 0.01 else 0.0)
			"arana", "cria":
				e *= 0.8 + 0.2 * sin(_t * 3.0 + _fase)
		_luz.light_energy = e + _destello * _luz_base
	# Errante: puntas al caminar · Gólem: polvo de nieve en cada paso
	if andando:
		_cada -= delta
		if _cada <= 0.0:
			_cada = PUNTAS_CADA
			if tipo == "puntas":
				_brotar_puntas()
			elif tipo == "golem" and _calidad < 3:
				_estallar(m.global_position + Vector3.UP * 0.1, 0.6, 10)
			else:
				_al_pisar()
	else:
		_cada = minf(_cada, 0.05)


## Ganchos para los hijos (vida_sombra.gd): el cuerpo, la muerte, cada paso y la luz.
func _nuevo_cuerpo() -> CuerpoHielo:
	return CuerpoHielo.new()


func _al_morir() -> void:
	_estallar(m.global_position + Vector3.UP * alto * 0.5, alto)


func _muerte(_delta: float) -> void:
	pass


func _al_pisar() -> void:
	pass


func _luz_viva(e: float) -> float:
	return e


func _tonos() -> Array:
	return TONOS.get(tipo, TONOS["flota"])


## Cuando el golpe llega: el Errante hace brotar un anillo de puntas delante; el Gólem y el Escarchito levantan
## nieve; el farol del Espectro destella.
func _al_golpear() -> void:
	var adelante: Vector3 = m._adelante()
	adelante.y = 0.0
	adelante = adelante.normalized() if adelante.length_squared() > 0.001 else Vector3.FORWARD
	var donde: Vector3 = m.global_position + adelante * (radio + alto * 0.25)
	match tipo:
		"puntas":
			var padre := m.get_parent()
			if padre != null:
				for i in 7:
					var a := TAU * float(i) / 7.0
					var p := donde + Vector3(cos(a), 0, sin(a)) * alto * 0.18
					_poner_punta(padre, p, alto * 0.28 * randf_range(0.8, 1.2), alto * 0.07, adelante)
			_frenar_si_pisa(donde, alto * 0.3)
		"golem", "rebote", "arana", "cria", "vigia":
			_estallar(donde + Vector3.UP * 0.1, maxf(0.4, radio * 0.6), 14)
		"espectro":
			if _luz != null:
				_destello = 3.0


# ------------------------------------------------------------------ puntas del Errante

func _brotar_puntas() -> void:
	var padre := m.get_parent()
	if padre == null:
		return
	var adelante: Vector3 = m._adelante()
	adelante.y = 0.0
	if adelante.length_squared() < 0.001:
		adelante = Vector3.FORWARD
	adelante = adelante.normalized()
	var lado := adelante.cross(Vector3.UP).normalized()
	var base: Vector3 = m.global_position
	var e := alto / 4.0                                   # el Errante mide ~4 bloques
	_lado = -_lado
	# las grandes delante, abriéndose; las chicas a los lados, alternando
	var tandas := [
		[adelante * radio * 1.3, 1.5 * e, 0.34 * e],
		[adelante * radio * 0.9 + lado * radio * 0.8, 1.05 * e, 0.27 * e],
		[adelante * radio * 0.9 - lado * radio * 0.8, 1.05 * e, 0.27 * e],
		[lado * radio * 1.35 * _lado, 0.75 * e, 0.22 * e],
		[-adelante * radio * 0.3 - lado * radio * 1.2 * _lado, 0.55 * e, 0.18 * e],
	]
	for tanda in tandas:
		var off: Vector3 = tanda[0]
		var pos := base + off + Vector3(randf_range(-0.15, 0.15), 0, randf_range(-0.15, 0.15))
		_poner_punta(padre, pos, float(tanda[1]) * randf_range(0.85, 1.15), float(tanda[2]) * randf_range(0.9, 1.1), adelante)
	_frenar_si_pisa(base + adelante * radio, radio * 1.6)


func _poner_punta(padre: Node, pos: Vector3, h: float, r: float, adelante: Vector3) -> void:
	while _puntas.size() >= PUNTAS_MAX:
		var vieja: Dictionary = _puntas.pop_front()
		var n: Node3D = vieja["nodo"]
		if is_instance_valid(n):
			n.queue_free()
	if _malla_punta == null:
		_malla_punta = CylinderMesh.new()
		_malla_punta.top_radius = 0.0
		_malla_punta.bottom_radius = 1.0
		_malla_punta.height = 1.0
		_malla_punta.radial_segments = 5                  # facetas de cristal
		_malla_punta.rings = 1
		_mat_punta = StandardMaterial3D.new()
		_mat_punta.albedo_color = Color(0.62, 0.9, 1.0, 0.82)
		_mat_punta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_mat_punta.emission_enabled = true
		_mat_punta.emission = Color(0.3, 0.75, 1.0)
		_mat_punta.emission_energy_multiplier = 0.9
		_mat_punta.metallic = 0.2
		_mat_punta.roughness = 0.08
		_mat_punta.rim_enabled = true
		_mat_punta.rim = 0.8
		_mat_punta_oscura = _mat_punta.duplicate() as StandardMaterial3D
		_mat_punta_oscura.albedo_color = Color(0.38, 0.62, 0.85, 0.9)
		_mat_punta_oscura.emission_energy_multiplier = 0.45
	var nodo := Node3D.new()
	var malla := MeshInstance3D.new()
	malla.mesh = _malla_punta
	malla.material_override = _mat_punta if randf() < 0.7 else _mat_punta_oscura
	malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	malla.position = Vector3(0, 0.5, 0)
	nodo.add_child(malla)
	padre.add_child(nodo)
	nodo.global_position = pos - Vector3.UP * 0.05
	# inclinada hacia afuera y un poco hacia adelante, girada al azar
	var afuera := pos - m.global_position
	afuera.y = 0.0
	var eje := afuera.normalized().cross(Vector3.UP) if afuera.length_squared() > 0.01 else adelante.cross(Vector3.UP)
	nodo.rotation.y = randf() * TAU
	if eje.length_squared() > 0.001:
		nodo.global_basis = Basis(eje.normalized(), -randf_range(0.12, 0.32)) * nodo.global_basis
	nodo.scale = Vector3(r, 0.001, r)
	_puntas.append({"nodo": nodo, "t": 0.0, "h": h, "r": r})
	if _calidad < 3:
		_estallar(pos + Vector3.UP * 0.05, r * 1.2, 4)


func _actualizar_puntas(delta: float) -> void:
	var i := 0
	while i < _puntas.size():
		var p: Dictionary = _puntas[i]
		var n: Node3D = p["nodo"]
		if not is_instance_valid(n):
			_puntas.remove_at(i)
			continue
		var t: float = float(p["t"]) + delta
		p["t"] = t
		var h: float = p["h"]
		var r: float = p["r"]
		if t < PUNTAS_CRECE:                                      # brota con un pequeño rebote
			var k := t / PUNTAS_CRECE
			n.scale = Vector3(r, h * (1.0 - pow(1.0 - k, 3.0)) * 1.08, r)
		elif t < PUNTAS_CRECE + 0.08:
			n.scale = Vector3(r, h * lerpf(1.08, 1.0, (t - PUNTAS_CRECE) / 0.08), r)
		elif t < PUNTAS_DURA:
			n.scale = Vector3(r, h, r)
		else:                                                     # se quiebra
			if _calidad < 3:
				_estallar(n.global_position + Vector3.UP * h * 0.4, r * 1.6, 8)
			n.queue_free()
			_puntas.remove_at(i)
			continue
		i += 1


func _frenar_si_pisa(centro: Vector3, r: float) -> void:
	if m.get("replica") == true:
		return
	var j: Node3D = m.get("jugador")
	if j == null or not is_instance_valid(j) or j.get("ko") == true:
		return
	var d := j.global_position - centro
	d.y = 0.0
	if d.length() > r or absf(j.global_position.y - centro.y) > 2.0:
		return
	var e := Estados.de(j)
	if e != null:
		e.aplicar("frenado", PUNTAS_FRENO_S, PUNTAS_FRENO, centro, m)


func _exit_tree() -> void:
	for p in _puntas:
		var n: Node3D = p["nodo"]
		if is_instance_valid(n):
			n.queue_free()
	_puntas.clear()


# ------------------------------------------------------------------ partículas

func _malla_part(tam: float, blanda: bool) -> Mesh:
	var clave := "%s_%.2f" % ["b" if blanda else "c", tam]
	if _mallas_part.has(clave):
		return _mallas_part[clave]
	var malla: Mesh
	if blanda:
		var q := QuadMesh.new()
		q.size = Vector2(tam, tam)
		malla = q
	else:
		var b := BoxMesh.new()                                   # esquirlas cúbicas, como los voxeles
		b.size = Vector3(tam, tam, tam)
		malla = b
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if blanda:
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		mat.albedo_texture = _textura_niebla()
	(malla as PrimitiveMesh).material = mat
	_mallas_part[clave] = malla
	return malla


static var _tex_niebla: GradientTexture2D = null

func _textura_niebla() -> Texture2D:
	if _tex_niebla == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 0.9))
		g.set_color(1, Color(1, 1, 1, 0.0))
		_tex_niebla = GradientTexture2D.new()
		_tex_niebla.gradient = g
		_tex_niebla.fill = GradientTexture2D.FILL_RADIAL
		_tex_niebla.fill_from = Vector2(0.5, 0.5)
		_tex_niebla.fill_to = Vector2(0.5, 0.0)
		_tex_niebla.width = 32
		_tex_niebla.height = 32
	return _tex_niebla


func _particulas(cantidad: int, vida: float, color: Color, tam: float, blanda := false) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = maxi(1, cantidad)
	p.lifetime = vida
	p.mesh = _malla_part(snappedf(tam, 0.01), blanda)
	p.color = color
	var rampa := Gradient.new()
	rampa.offsets = PackedFloat32Array([0.0, 0.15, 1.0])
	rampa.colors = PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, 1.0), Color(1, 1, 1, 0.0)])
	p.color_ramp = rampa
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.angular_velocity_min = -60.0
	p.angular_velocity_max = 60.0
	p.local_coords = false
	p.randomness = 0.6
	p.preprocess = vida
	return p


func _curva_destello() -> Curve:
	var c := Curve.new()
	c.add_point(Vector2(0.0, 0.0))
	c.add_point(Vector2(0.5, 1.0))
	c.add_point(Vector2(1.0, 0.0))
	return c


func _curva_niebla() -> Curve:
	var c := Curve.new()
	c.max_value = 2.0
	c.add_point(Vector2(0.0, 0.3))
	c.add_point(Vector2(1.0, 1.6))
	return c


## Estallido de esquirlas (al pisar, al quebrarse una punta y al morir). Se borra solo.
func _estallar(donde: Vector3, tam: float, cantidad := 0) -> void:
	var padre := m.get_parent() if m != null and m.get_parent() != null else get_parent()
	if padre == null:
		return
	var c: Array = _tonos()
	var n := cantidad if cantidad > 0 else int(clampf(tam * 14.0, 12.0, 60.0))
	var p := _particulas(n, 0.9, c[0], clampf(tam * 0.08, 0.05, 0.22))
	p.preprocess = 0.0
	p.one_shot = true
	p.explosiveness = 0.95
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = tam * 0.4
	p.direction = Vector3.UP
	p.spread = 80.0
	p.initial_velocity_min = 1.2 + tam * 0.4
	p.initial_velocity_max = 2.6 + tam * 0.9
	p.gravity = Vector3(0, -9.0, 0)
	p.angular_velocity_min = -400.0
	p.angular_velocity_max = 400.0
	padre.add_child(p)
	p.global_position = donde
	p.emitting = true
	var t := p.get_tree().create_timer(1.2)
	t.timeout.connect(p.queue_free)
