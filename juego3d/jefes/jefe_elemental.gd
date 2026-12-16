extends Node3D
## Jefe elemental (3 por elemento: fuego, agua, naturaleza, eléctrico, luz y oscuridad).
## Todavía no tienen lugar en el mundo: se crean así y se prueban en pruebas/jefes_elementales.tscn.
##
##     const JefeElemental := preload("res://juego3d/jefes/jefe_elemental.gd")
##     var jefe := JefeElemental.new()
##     add_child(jefe)
##     jefe.preparar("nerelia")
##     jefe.aparecer()                 # el evento: se materializa, ruge, sacude la cámara y presenta su nombre
##
## Datos: juego/datos/jefes_elementales.json · Modelos: arte3d/jefes_elementales/<id>/<parte>.glb
## (los dos los genera herramientas/exportar_jefes.py desde los diseños de herramientas/jefes_elementales.py).
##
## Cada parte es una malla con su material (jefe_elemental.gdshader) que la anima en el vértice: alas que aletean,
## colas y tentáculos en onda, anillos y órbitas que giran, cabezas que miran, llamas que tiemblan.
## Encima: luces que salen de sus partes encendidas, partículas de su elemento que brotan de esas mismas partes,
## un aura en el suelo, rayos (eléctricos), haces de luz (luz), y el evento de aparición.

signal aparecio
signal desaparecio

const Son := preload("res://juego3d/audio/son.gd")
const SH_JEFE := preload("res://juego3d/jefes/jefe_elemental.gdshader")
const SH_LUZ := preload("res://juego3d/jefes/particula_luz.gdshader")
const SH_HUMO := preload("res://juego3d/jefes/particula_humo.gdshader")
const SH_AURA := preload("res://juego3d/jefes/aura_suelo.gdshader")
const RUTA_DATOS := "res://juego/datos/jefes_elementales.json"
const RUTA_MODELOS := "res://arte3d/jefes_elementales/%s/%s"

## Los que no tocan el suelo: todo el cuerpo sube y baja despacio.
const FLOTAN := ["nerelia", "ofaniel", "septimora", "solenne"]
## Partes que no respiran con el cuerpo (el piso).
const PISO := ["sello", "suelo"]
## Sonido de habilidad de cada elemento (juego/audio/efectos/hab_<x>.ogg).
const SONIDO := {"fuego": "fuego", "agua": "agua", "naturaleza": "naturaleza", "electrico": "electricidad",
		"luz": "luz", "oscuridad": "sombra"}
## Brillo de los vóxeles encendidos según el elemento (la oscuridad brilla poco pero violeta, la luz mucho).
const BRILLO := {"fuego": 2.6, "agua": 2.2, "naturaleza": 2.0, "electrico": 2.8, "luz": 2.4, "oscuridad": 2.3}
const BRILLO_PARTE := {"aliento": 0.55, "llamas": 0.5, "columna": 0.7, "arcos": 0.8, "haz": 0.5, "fuegos": 0.6}

## Partículas de cada elemento. fuente: "puntos" (brotan de las partes encendidas), "caja" (alrededor),
## "anillo" (del borde del aura), "arriba" (caen desde lo alto). colores: de nacer a morir (con alfa).
const PARTICULAS := {
	"fuego": [
		{"fuente": "puntos", "cantidad": 220, "vida": 2.4, "vel": [0.5, 1.7], "dir": [0, 1, 0], "abre": 28.0,
			"grav": [0, 1.6, 0], "tam": [0.035, 0.09], "luz": true, "turb": 1.4,
			"colores": ["fffbe8ff", "ffd25aff", "ff7a22e0", "c0281400"]},
		{"fuente": "caja", "cantidad": 46, "vida": 5.0, "vel": [0.2, 0.5], "dir": [0, 1, 0], "abre": 20.0,
			"grav": [0, 0.35, 0], "tam": [0.16, 0.34], "luz": false, "turb": 0.6,
			"colores": ["30201c00", "2a1c18a0", "16101060", "10101000"]},
		{"fuente": "anillo", "cantidad": 70, "vida": 1.3, "vel": [1.2, 2.6], "dir": [0, 1, 0], "abre": 12.0,
			"grav": [0, -1.0, 0], "tam": [0.03, 0.07], "luz": true, "turb": 0.0,
			"colores": ["fff4c0ff", "ff9a30ff", "ff401000"]},
	],
	"agua": [
		{"fuente": "puntos", "cantidad": 120, "vida": 1.6, "vel": [0.2, 0.6], "dir": [0, -1, 0], "abre": 25.0,
			"grav": [0, -5.0, 0], "tam": [0.03, 0.06], "luz": false, "turb": 0.0,
			"colores": ["e8fbffe0", "9edcffd0", "5ab4ff00"]},
		{"fuente": "caja", "cantidad": 90, "vida": 6.0, "vel": [0.1, 0.35], "dir": [0, 1, 0], "abre": 60.0,
			"grav": [0, 0.25, 0], "tam": [0.03, 0.08], "luz": true, "turb": 0.9,
			"colores": ["b8f4ff00", "a0ecffc0", "70c8ffa0", "4080ff00"]},
		{"fuente": "arriba", "cantidad": 110, "vida": 5.0, "vel": [0.2, 0.5], "dir": [0, -1, 0], "abre": 30.0,
			"grav": [0, -0.35, 0], "tam": [0.025, 0.05], "luz": false, "turb": 0.8,
			"colores": ["ffffff00", "f4fcffe0", "e0f4ffc0", "ffffff00"]},
	],
	"naturaleza": [
		{"fuente": "puntos", "cantidad": 130, "vida": 4.0, "vel": [0.15, 0.5], "dir": [0, 1, 0], "abre": 60.0,
			"grav": [0, 0.2, 0], "tam": [0.03, 0.07], "luz": true, "turb": 1.0,
			"colores": ["f4ffb000", "c8ff6ae0", "7ee05ac0", "40a04000"]},
		{"fuente": "arriba", "cantidad": 60, "vida": 6.5, "vel": [0.1, 0.3], "dir": [0, -1, 0], "abre": 40.0,
			"grav": [0, -0.45, 0], "tam": [0.06, 0.12], "luz": false, "turb": 1.3,
			"colores": ["78be4600", "78be46f0", "5a9e3cf0", "c8963c00"]},
		{"fuente": "caja", "cantidad": 50, "vida": 5.0, "vel": [0.05, 0.25], "dir": [0, 1, 0], "abre": 90.0,
			"grav": [0, 0.05, 0], "tam": [0.03, 0.05], "luz": true, "turb": 1.6,
			"colores": ["e0ff8000", "f0ffa0ff", "b0f06000", "f0ffa0ff", "b0f06000"]},
	],
	"electrico": [
		{"fuente": "puntos", "cantidad": 200, "vida": 0.45, "vel": [1.5, 3.8], "dir": [0, 1, 0], "abre": 180.0,
			"grav": [0, -4.0, 0], "tam": [0.02, 0.05], "luz": true, "turb": 0.0,
			"colores": ["ffffffff", "c8f4ffff", "ffec6ec0", "4896ff00"]},
		{"fuente": "caja", "cantidad": 70, "vida": 1.2, "vel": [0.05, 0.2], "dir": [0, 1, 0], "abre": 180.0,
			"grav": [0, 0, 0], "tam": [0.02, 0.05], "luz": true, "turb": 2.0,
			"colores": ["78dcff00", "ffffffff", "78dcff00", "ffffffff", "78dcff00"]},
		{"fuente": "anillo", "cantidad": 40, "vida": 2.5, "vel": [0.1, 0.3], "dir": [0, 1, 0], "abre": 10.0,
			"grav": [0, 0.3, 0], "tam": [0.2, 0.36], "luz": false, "turb": 0.5,
			"colores": ["2a2e4a00", "2a2e4a80", "1c2036 00"]},
	],
	"luz": [
		{"fuente": "puntos", "cantidad": 160, "vida": 3.5, "vel": [0.2, 0.7], "dir": [0, 1, 0], "abre": 40.0,
			"grav": [0, 0.5, 0], "tam": [0.03, 0.07], "luz": true, "turb": 0.7,
			"colores": ["fff8d000", "ffffffff", "ffe08cd0", "ffc85000"]},
		{"fuente": "anillo", "cantidad": 120, "vida": 3.0, "vel": [0.6, 1.4], "dir": [0, 1, 0], "abre": 6.0,
			"grav": [0, 0.4, 0], "tam": [0.025, 0.05], "luz": true, "turb": 0.2,
			"colores": ["ffffff00", "fff4c8ff", "c8f0ffa0", "ffffff00"]},
		{"fuente": "caja", "cantidad": 60, "vida": 2.0, "vel": [0.0, 0.1], "dir": [0, 1, 0], "abre": 180.0,
			"grav": [0, 0, 0], "tam": [0.04, 0.09], "luz": true, "turb": 0.3,
			"colores": ["ffffff00", "ffffffff", "ffffff00"]},
	],
	"oscuridad": [
		{"fuente": "caja", "cantidad": 70, "vida": 5.5, "vel": [0.15, 0.4], "dir": [0, 1, 0], "abre": 30.0,
			"grav": [0, 0.3, 0], "tam": [0.2, 0.42], "luz": false, "turb": 0.8,
			"colores": ["0c061400", "160c24c0", "0a0612a0", "05030800"]},
		{"fuente": "puntos", "cantidad": 140, "vida": 3.2, "vel": [0.2, 0.6], "dir": [0, 1, 0], "abre": 35.0,
			"grav": [0, 0.7, 0], "tam": [0.03, 0.07], "luz": true, "turb": 1.2,
			"colores": ["e8b4ff00", "c070ffe0", "7a32d0a0", "3a106000"]},
		{"fuente": "anillo", "cantidad": 60, "vida": 4.0, "vel": [0.3, 0.8], "dir": [0, 1, 0], "abre": 8.0,
			"grav": [0, 0.2, 0], "tam": [0.03, 0.06], "luz": true, "turb": 1.8,
			"colores": ["b070ff00", "d8a8ffff", "8040e000"]},
	],
}

static var _datos_cache: Dictionary = {}

var id := ""
var datos: Dictionary = {}
var elemento := ""
var color_elemento := Color.WHITE
var calidad := 0
var furia := 0.0                       # 0..1: se mueve más rápido, brilla más y sus luces laten fuerte
## Si hay objetivo (el jugador que lo ataca), el jefe gira despacio para encararlo: su lado bueno siempre hacia ti.
var objetivo: Node3D = null
var vel_giro := 1.1                    # rad/s
var _frente_yaw := 0.0                 # hacia dónde mira el frente del modelo (lo calcula exportar_jefes.py)

var _cuerpo: Node3D                    # todo menos el piso: respira y (si flota) sube y baja
var _mats: Array[ShaderMaterial] = []
var _mallas: Array[MeshInstance3D] = []
var _luces: Array[OmniLight3D] = []
var _energia_luces: Array[float] = []
var _luz_principal: OmniLight3D
var _particulas: Array[CPUParticles3D] = []
var _cantidad_base: Array[int] = []
var _aura: MeshInstance3D
var _mat_aura: ShaderMaterial
var _haces: Node3D                     # luz: haces que giran
# ojo gigante con párpados (Ofaniel): su luz y el haz de su mirada se apagan cuando parpadea
var _ojo_luz: OmniLight3D
var _ojo_haz: MeshInstance3D
var _ojo_mat: ShaderMaterial
var _ojo_frec := 0.19
var _puntos := PackedVector3Array()
var _tiempo := 0.0
var _flash := 0.0
var _aparicion := 1.0
var _fuerza_anim := 1.0
var _fuerza_luz := 1.0
var _t_rayo := 0.0
var _alto := 4.0
var _radio := 1.5
var _ocupado := false                  # en medio del evento de aparición o de la salida


# ------------------------------------------------------------------ datos

static func todos() -> Array:
	if _datos_cache.is_empty():
		var f := FileAccess.open(RUTA_DATOS, FileAccess.READ)
		if f == null:
			push_error("No se pudo leer " + RUTA_DATOS)
			return []
		var j = JSON.parse_string(f.get_as_text())
		if j is Dictionary:
			for d in j.get("jefes", []):
				_datos_cache[str(d["id"])] = d
	return _datos_cache.values()


static func datos_de(jid: String) -> Dictionary:
	todos()
	return _datos_cache.get(jid, {})


static func ids() -> PackedStringArray:
	var out := PackedStringArray()
	for d in todos():
		out.append(str(d["id"]))
	return out


# ------------------------------------------------------------------ armar

## Arma el jefe (modelo, luces, partículas y aura). Queda visible y animado; para el evento llamar a aparecer().
func preparar(jid: String) -> void:
	id = jid
	datos = datos_de(jid)
	if datos.is_empty():
		push_error("Jefe elemental desconocido: " + jid)
		return
	elemento = str(datos["elemento"])
	var c: Array = datos["color"]
	color_elemento = Color(float(c[0]), float(c[1]), float(c[2]))
	_alto = float(datos.get("alto", 4.0))
	_radio = float(datos.get("radio", 1.5))
	_frente_yaw = float(datos.get("frente_yaw", 0.0))
	_cuerpo = Node3D.new()
	_cuerpo.name = "Cuerpo"
	add_child(_cuerpo)
	_armar_partes()
	_armar_puntos()
	_armar_luces()
	_armar_aura()
	_armar_particulas()
	if elemento == "luz":
		_armar_haces()
	if (datos.get("partes", {}) as Dictionary).has("parpado_sup"):
		_armar_ojo()
	add_to_group("jefes_elementales")
	_aplicar_uniformes()


func _armar_partes() -> void:
	var partes: Dictionary = datos.get("partes", {})
	var brillo := float(BRILLO.get(elemento, 2.2))
	for nombre in partes:
		var p: Dictionary = partes[nombre]
		var ruta := RUTA_MODELOS % [id, str(p["archivo"])]
		if not ResourceLoader.exists(ruta):
			push_warning("Falta el modelo " + ruta)
			continue
		var escena := (load(ruta) as PackedScene).instantiate()
		escena.name = str(nombre)
		var mat := ShaderMaterial.new()
		mat.shader = SH_JEFE
		mat.set_shader_parameter("tipo", int(p.get("tipo", 0)))
		mat.set_shader_parameter("pivote", _v3(p.get("pivote", [0, 0, 0])))
		mat.set_shader_parameter("eje", _v3(p.get("eje", [0, 1, 0])))
		mat.set_shader_parameter("hacia", _v3(p.get("hacia", [0, 1, 0])))
		mat.set_shader_parameter("largo", float(p.get("largo", 1.0)))
		mat.set_shader_parameter("amp", float(p.get("amp", 0.0)))
		mat.set_shader_parameter("frec", float(p.get("frec", 0.0)))
		mat.set_shader_parameter("vel", float(p.get("vel", 0.0)))
		mat.set_shader_parameter("fase", float(p.get("fase", 0.0)))
		mat.set_shader_parameter("color_elemento", color_elemento)
		mat.set_shader_parameter("brillo", brillo)
		mat.set_shader_parameter("alto_total", _alto)
		var bp := 0.0
		for pref in BRILLO_PARTE:
			if str(nombre).begins_with(pref):
				bp = float(BRILLO_PARTE[pref])
		mat.set_shader_parameter("brillo_parte", bp)
		if str(nombre) in PISO:
			mat.set_shader_parameter("fuerza_rim", 0.25)
		var mallas := escena.find_children("*", "MeshInstance3D", true, false)
		if escena is MeshInstance3D:
			mallas.append(escena)
		for mi in mallas:
			var m := mi as MeshInstance3D
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if str(nombre) in PISO \
					else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			# el vértice se mueve en el shader: que no lo recorte la cámara antes de tiempo
			m.extra_cull_margin = 2.0
			_mallas.append(m)
		_mats.append(mat)
		if str(nombre) in PISO:
			add_child(escena)
		else:
			_cuerpo.add_child(escena)


## Puntos encendidos del modelo (ojos, lava, runas): de ahí brotan las partículas "puntos".
func _armar_puntos() -> void:
	for p in datos.get("puntos_brillo", []):
		_puntos.append(_v3(p))
	if _puntos.is_empty():
		_puntos.append(Vector3(0, _alto * 0.5, 0))


func _armar_luces() -> void:
	_luz_principal = OmniLight3D.new()
	_luz_principal.name = "LuzElemento"
	_luz_principal.position = Vector3(0, _alto * 0.55, 0)
	_luz_principal.light_color = color_elemento
	_luz_principal.light_energy = 1.6
	_luz_principal.omni_range = _radio * 3.0 + 5.0
	_luz_principal.omni_attenuation = 1.2
	_luz_principal.shadow_enabled = false
	_cuerpo.add_child(_luz_principal)
	_luces.append(_luz_principal)
	_energia_luces.append(1.6)
	var luz_suelo := OmniLight3D.new()                     # baña el suelo con el color del elemento
	luz_suelo.name = "LuzSuelo"
	luz_suelo.position = Vector3(0, 0.35, 0)
	luz_suelo.light_color = color_elemento
	luz_suelo.light_energy = 1.1
	luz_suelo.omni_range = _radio * 2.4 + 2.0
	luz_suelo.shadow_enabled = false
	add_child(luz_suelo)
	_luces.append(luz_suelo)
	_energia_luces.append(1.1)
	for l in datos.get("luces", []):                        # ojos, lava, núcleos, orbes...
		var o := OmniLight3D.new()
		var c: Array = l["color"]
		var peso := float(l.get("peso", 0.3))
		o.position = _v3(l["pos"])
		o.light_color = Color(float(c[0]), float(c[1]), float(c[2]))
		o.light_energy = 0.8 + peso * 2.2
		o.omni_range = 1.6 + peso * 4.5
		o.shadow_enabled = false
		_cuerpo.add_child(o)
		_luces.append(o)
		_energia_luces.append(o.light_energy)


func _armar_aura() -> void:
	_aura = MeshInstance3D.new()
	_aura.name = "Aura"
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE * 2.0
	_aura.mesh = plano
	_mat_aura = ShaderMaterial.new()
	_mat_aura.shader = SH_AURA
	_mat_aura.set_shader_parameter("color", color_elemento)
	_mat_aura.set_shader_parameter("fuerza", 0.9)
	_aura.material_override = _mat_aura
	_aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_aura.position.y = 0.03
	_aura.scale = Vector3.ONE * (_radio * 1.25)
	add_child(_aura)


## Jefes del mapa de hielo (Nevaris): nevada que cae en remolinos y escarcha que sube del suelo congelado.
const NEVADA := [
	{"fuente": "arriba", "cantidad": 220, "vida": 4.0, "vel": [0.4, 0.9], "dir": [0.15, -1, 0.05], "abre": 20.0,
		"grav": [0, -0.6, 0], "tam": [0.025, 0.05], "luz": false, "turb": 1.2,
		"colores": ["ffffff00", "f4faffe0", "e4f2ffd0", "ffffff00"]},
	{"fuente": "anillo", "cantidad": 90, "vida": 2.2, "vel": [0.2, 0.6], "dir": [0, 1, 0], "abre": 25.0,
		"grav": [0, 0.3, 0], "tam": [0.06, 0.14], "luz": true, "turb": 0.8,
		"colores": ["c8f0ff00", "aee6ff90", "78c8ff60", "4890ff00"]},
]


func _armar_particulas() -> void:
	var cfgs: Array = PARTICULAS.get(elemento, []).duplicate()
	if str(datos.get("tipo", "")) == "mapa" and elemento == "agua":
		cfgs.append_array(NEVADA)
	for cfg in cfgs:
		var gp := _crear_particulas(cfg)
		if str(cfg["fuente"]) == "puntos":
			_cuerpo.add_child(gp)
		else:
			add_child(gp)
		_particulas.append(gp)
		_cantidad_base.append(gp.amount)


## CPUParticles3D (como el resto del juego: más predecible en GL Compatibility y Android).
func _crear_particulas(cfg: Dictionary) -> CPUParticles3D:
	var gp := CPUParticles3D.new()
	gp.amount = int(cfg["cantidad"])
	gp.lifetime = float(cfg["vida"])
	gp.randomness = 0.5
	gp.lifetime_randomness = 0.35
	gp.preprocess = float(cfg["vida"])                      # ya está lleno al aparecer
	gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	match str(cfg["fuente"]):
		"puntos":
			gp.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
			gp.emission_points = _puntos
		"caja":
			gp.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
			gp.emission_box_extents = Vector3(_radio * 1.3, _alto * 0.5, _radio * 1.3)
			gp.position.y = _alto * 0.5
		"anillo":
			gp.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
			gp.emission_ring_axis = Vector3.UP
			gp.emission_ring_radius = _radio * 1.15
			gp.emission_ring_inner_radius = _radio * 1.0
			gp.emission_ring_height = 0.05
			gp.position.y = 0.05
		"arriba":
			gp.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
			gp.emission_box_extents = Vector3(_radio * 1.8, 0.3, _radio * 1.8)
			gp.position.y = _alto * 1.25
	var d: Array = cfg["dir"]
	gp.direction = Vector3(float(d[0]), float(d[1]), float(d[2]))
	gp.spread = float(cfg["abre"])
	var v: Array = cfg["vel"]
	gp.initial_velocity_min = float(v[0])
	gp.initial_velocity_max = float(v[1])
	var g: Array = cfg["grav"]
	gp.gravity = Vector3(float(g[0]), float(g[1]), float(g[2]))
	var t: Array = cfg["tam"]
	gp.scale_amount_min = float(t[0])
	gp.scale_amount_max = float(t[1])
	gp.angular_velocity_min = -220.0
	gp.angular_velocity_max = 220.0
	gp.particle_flag_rotate_y = true
	gp.damping_min = 0.2
	gp.damping_max = 0.6
	var turb := float(cfg.get("turb", 0.0))
	if turb > 0.0:                                         # remolino suave en vez de turbulencia
		gp.tangential_accel_min = -turb * 0.7
		gp.tangential_accel_max = turb * 0.7
		gp.radial_accel_min = -turb * 0.3
		gp.radial_accel_max = turb * 0.3
	var curva := Curve.new()                               # nace chica, crece y se achica al morir
	curva.add_point(Vector2(0.0, 0.3))
	curva.add_point(Vector2(0.18, 1.0))
	curva.add_point(Vector2(0.75, 0.85))
	curva.add_point(Vector2(1.0, 0.0))
	gp.scale_amount_curve = curva
	var grad := Gradient.new()
	var cols: Array = cfg["colores"]
	var offs := PackedFloat32Array()
	var pcs := PackedColorArray()
	for i in cols.size():
		offs.append(float(i) / float(maxi(1, cols.size() - 1)))
		pcs.append(Color(str(cols[i]).replace(" ", "")))
	grad.offsets = offs
	grad.colors = pcs
	gp.color_ramp = grad
	var caja := BoxMesh.new()
	caja.size = Vector3.ONE
	var mat := ShaderMaterial.new()
	mat.shader = SH_LUZ if bool(cfg["luz"]) else SH_HUMO
	caja.material = mat
	gp.mesh = caja
	return gp


## Luz: haces de luz que giran despacio detrás del jefe.
func _armar_haces() -> void:
	_haces = Node3D.new()
	_haces.name = "Haces"
	_haces.position.y = _alto * 0.55
	_cuerpo.add_child(_haces)
	var mat := ShaderMaterial.new()
	mat.shader = SH_LUZ
	mat.set_shader_parameter("intensidad", 0.22)
	for k in 8:
		var h := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.12 + (k % 3) * 0.08, _alto * 2.2, 0.02)
		b.material = mat
		h.mesh = b
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h.rotation = Vector3(0, TAU * k / 8.0, 0.35 + (k % 2) * 0.25)
		_haces.add_child(h)


## Ojo gigante: luz propia delante de la pupila, haz de la mirada y destellos que salen del iris.
func _armar_ojo() -> void:
	var po: Dictionary = datos["partes"].get("ojo", datos["partes"]["parpado_sup"])
	var centro := _v3(po["pivote"])
	var pp: Dictionary = datos["partes"]["parpado_sup"]
	_ojo_frec = float(pp.get("frec", 0.19))
	var frente := Vector3(sin(_frente_yaw), 0.0, cos(_frente_yaw))
	var radio_ojo := float(po.get("largo", 0.6))
	var ancla := Node3D.new()
	ancla.name = "Ojo"
	ancla.position = centro
	ancla.basis = Basis.looking_at(frente, Vector3.UP)              # su -z mira hacia el frente del jefe
	_cuerpo.add_child(ancla)
	_ojo_luz = OmniLight3D.new()
	_ojo_luz.light_color = Color(1.0, 0.82, 0.45)
	_ojo_luz.light_energy = 3.0
	_ojo_luz.omni_range = 5.0
	_ojo_luz.position = Vector3(0, 0, -radio_ojo * 1.4)            # -z del ancla = hacia donde mira
	ancla.add_child(_ojo_luz)
	_ojo_haz = MeshInstance3D.new()                                # cono de luz tenue que sale de la pupila
	var cono := CylinderMesh.new()
	cono.top_radius = radio_ojo * 2.2                               # lejos del ojo, ancho
	cono.bottom_radius = radio_ojo * 0.25                           # en la pupila, angosto
	cono.height = 7.0
	cono.radial_segments = 16
	cono.cap_top = false
	cono.cap_bottom = false
	_ojo_mat = ShaderMaterial.new()
	_ojo_mat.shader = SH_LUZ
	_ojo_mat.set_shader_parameter("intensidad", 0.12)
	cono.material = _ojo_mat
	_ojo_haz.mesh = cono
	_ojo_haz.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ojo_haz.rotation_degrees = Vector3(-90, 0, 0)                  # el cilindro va en y: lo acostamos hacia -z
	_ojo_haz.position = Vector3(0, 0, -radio_ojo - 3.5)
	ancla.add_child(_ojo_haz)
	var motas := _crear_particulas({"fuente": "puntos", "cantidad": 50, "vida": 1.6, "vel": [0.6, 1.4], "dir": [0, 0, -1],
			"abre": 14.0, "grav": [0, 0, 0], "tam": [0.03, 0.06], "luz": true, "turb": 0.3,
			"colores": ["ffffff00", "fff2c0ff", "ffc85000"]})
	motas.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	motas.emission_sphere_radius = radio_ojo * 0.35
	motas.position = Vector3(0, 0, -radio_ojo)
	motas.local_coords = true
	ancla.add_child(motas)
	_particulas.append(motas)
	_cantidad_base.append(motas.amount)


## Lo mismo que calcula el shader (tipo 9): 0 = abierto, 1 = cerrado.
func _parpadeo() -> float:
	var periodo := 1.0 / maxf(_ojo_frec, 0.01)
	var vuelta := _tiempo * _ojo_frec
	var s_ := fposmod(vuelta, 1.0) * periodo
	var b := 1.0 - smoothstep(0.0, 0.11, absf(s_ - 0.3))
	if fposmod(floorf(vuelta), 3.0) == 1.0:
		b = maxf(b, 1.0 - smoothstep(0.0, 0.1, absf(s_ - 0.62)))
	return b


func _v3(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


# ------------------------------------------------------------------ cada cuadro

func _process(delta: float) -> void:
	if datos.is_empty():
		return
	var ritmo := 1.0 + furia * 0.9
	_tiempo += delta * ritmo
	_flash = maxf(0.0, _flash - delta * 6.0)
	if not _ocupado and furia > 0.0 and not bool(get_meta("furia_fija", false)):
		furia = move_toward(furia, 0.0, delta * 0.25)
	_aplicar_uniformes()
	# respira (y si flota, sube y baja)
	if _cuerpo != null and calidad < 3:
		var r := sin(_tiempo * 1.6)
		_cuerpo.scale = Vector3(1.0 + r * 0.008, 1.0 + r * 0.016, 1.0 + r * 0.008)
		_cuerpo.position.y = (sin(_tiempo * 0.9) * 0.14 + 0.1) if id in FLOTAN else 0.0
	# encara al objetivo
	if objetivo != null and is_instance_valid(objetivo) and _aparicion > 0.5:
		var d := to_local(objetivo.global_position)
		if Vector2(d.x, d.z).length() > 0.3:
			var meta := atan2(d.x, d.z) - _frente_yaw
			_cuerpo.rotation.y = rotate_toward(_cuerpo.rotation.y, meta, delta * vel_giro * (1.0 + furia))
	# luces que laten según el elemento
	for i in _luces.size():
		var l := _luces[i]
		if not is_instance_valid(l):
			continue
		var base := _energia_luces[i] * _fuerza_luz * (1.0 + furia * 0.8)
		var f := 1.0
		match elemento:
			"fuego":
				f = 0.82 + 0.12 * sin(_tiempo * 13.0 + i) + 0.08 * sin(_tiempo * 29.0 + i * 2.0)
			"electrico":
				f = 0.7 + (0.9 if randf() < 0.04 else 0.0) + 0.1 * sin(_tiempo * 40.0 + i)
			"agua":
				f = 0.85 + 0.15 * sin(_tiempo * 1.7 + i)
			"naturaleza":
				f = 0.88 + 0.12 * sin(_tiempo * 1.1 + i * 1.3)
			"luz":
				f = 0.92 + 0.08 * sin(_tiempo * 2.2 + i)
			"oscuridad":
				f = 0.7 + 0.3 * pow(0.5 + 0.5 * sin(_tiempo * 0.9 + i), 3.0)
		l.light_energy = base * f
	if _mat_aura != null:
		_mat_aura.set_shader_parameter("tiempo", _tiempo)
	if _haces != null:
		_haces.rotation.y += delta * 0.25 * ritmo
	if _ojo_luz != null:
		var abierto := 1.0 - _parpadeo()
		_ojo_luz.light_energy = 3.0 * abierto * _fuerza_luz * (1.0 + furia)
		_ojo_mat.set_shader_parameter("intensidad", (0.08 + 0.05 * sin(_tiempo * 2.0)) * abierto * _fuerza_luz * (1.0 + furia))
	# rayos que saltan del jefe al suelo (eléctricos)
	if elemento == "electrico" and calidad < 3 and _aparicion > 0.6:
		_t_rayo -= delta * ritmo
		if _t_rayo <= 0.0:
			_t_rayo = randf_range(0.25, 0.9) / (1.0 + furia)
			_rayo_al_suelo()


func _aplicar_uniformes() -> void:
	for m in _mats:
		m.set_shader_parameter("tiempo", _tiempo)
		m.set_shader_parameter("furia", furia)
		m.set_shader_parameter("flash_blanco", _flash)
		m.set_shader_parameter("aparicion", _aparicion)
		m.set_shader_parameter("fuerza_anim", _fuerza_anim)
		m.set_shader_parameter("calidad", calidad)


# ------------------------------------------------------------------ efectos sueltos

## Un rayo quebrado desde una parte encendida del jefe hasta el suelo, con destello.
func _rayo_al_suelo() -> void:
	var pts: Array = datos.get("puntos_brillo", [])
	if pts.is_empty():
		return
	var desde := _cuerpo.transform * _v3(pts[randi() % pts.size()])
	var ang := randf() * TAU
	var hasta := Vector3(cos(ang), 0.0, sin(ang)) * randf_range(_radio * 0.9, _radio * 2.2)
	rayo(to_global(desde), to_global(hasta), 0.16)


## Rayo entre dos puntos del mundo (también lo pueden usar sus habilidades).
func rayo(desde: Vector3, hasta: Vector3, dur := 0.16, grosor := 0.05) -> void:
	var nodo := Node3D.new()
	if get_tree().current_scene != null:
		get_tree().current_scene.add_child(nodo)
	else:
		add_child(nodo)
	var mat := ShaderMaterial.new()
	mat.shader = SH_LUZ
	mat.set_shader_parameter("intensidad", 4.0)
	var n := 9
	var prev := desde
	var lado := (hasta - desde).cross(Vector3.UP).normalized()
	if lado.length() < 0.1:
		lado = Vector3.RIGHT
	var otro := (hasta - desde).cross(lado).normalized()
	var largo := desde.distance_to(hasta)
	for i in range(1, n + 1):
		var t := float(i) / n
		var p := desde.lerp(hasta, t)
		if i < n:
			p += (lado * randf_range(-1, 1) + otro * randf_range(-1, 1)) * largo * 0.07
		_segmento(nodo, prev, p, grosor, mat, Color(0.85, 0.95, 1.0))
		if i == n / 2 and randf() < 0.6:                   # rama
			var r := p + (lado * randf_range(-1, 1) + Vector3.DOWN) * largo * 0.25
			_segmento(nodo, p, r, grosor * 0.6, mat, Color(0.7, 0.85, 1.0))
		prev = p
	var o := OmniLight3D.new()
	o.light_color = Color(0.75, 0.88, 1.0)
	o.light_energy = 5.0
	o.omni_range = 6.0
	o.position = hasta + Vector3.UP * 0.4
	nodo.add_child(o)
	if randf() < 0.35:
		Son.ef("hab_electricidad", hasta, -10.0, randf_range(0.9, 1.25))
	var tw := nodo.create_tween()
	tw.tween_property(o, "light_energy", 0.0, dur)
	tw.tween_callback(nodo.queue_free)


func _segmento(padre: Node3D, a: Vector3, b: Vector3, grosor: float, mat: Material, col: Color) -> void:
	var mi := MeshInstance3D.new()
	var caja := BoxMesh.new()
	var l := a.distance_to(b)
	caja.size = Vector3(grosor, grosor, l + grosor)
	caja.material = mat
	mi.mesh = caja
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	padre.add_child(mi)
	mi.global_position = (a + b) * 0.5
	if l > 0.001:
		var arriba := Vector3.UP if absf((b - a).normalized().dot(Vector3.UP)) < 0.99 else Vector3.RIGHT
		mi.look_at(b, arriba)


## Onda de choque: un aro del color del elemento que crece y se apaga.
func onda_choque(radio_final := 0.0, dur := 0.9) -> void:
	var mi := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2.ONE * 2.0
	mi.mesh = plano
	var mat := ShaderMaterial.new()
	mat.shader = SH_AURA
	mat.set_shader_parameter("color", color_elemento)
	mat.set_shader_parameter("modo_onda", true)
	mat.set_shader_parameter("fuerza", 2.5)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position.y = 0.06
	mi.scale = Vector3.ONE * 0.3
	add_child(mi)
	var r := radio_final if radio_final > 0.0 else _radio * 6.0
	var tw := create_tween().set_parallel(true)
	tw.tween_property(mi, "scale", Vector3.ONE * r, dur).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	tw.tween_method(_fuerza_de.bind(mat), 2.5, 0.0, dur)
	tw.chain().tween_callback(mi.queue_free)


func _fuerza_de(v: float, mat: ShaderMaterial) -> void:
	mat.set_shader_parameter("fuerza", v)


## Estallido de partículas de una sola vez (aparición, muerte, golpes fuertes).
func estallido(cantidad := 260, fuerza := 6.0, vida := 1.6) -> void:
	if calidad >= 3:
		return
	var cfg: Dictionary = (PARTICULAS.get(elemento, [{}])[0] as Dictionary).duplicate(true)
	if cfg.is_empty():
		return
	cfg["cantidad"] = int(cantidad * (0.5 if calidad >= 2 else 1.0))
	cfg["vida"] = vida
	cfg["vel"] = [fuerza * 0.4, fuerza]
	cfg["abre"] = 70.0
	cfg["grav"] = [0, -2.0, 0]
	cfg["tam"] = [0.05, 0.13]
	cfg["luz"] = true
	var gp := _crear_particulas(cfg)
	gp.preprocess = 0.0
	gp.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	gp.emission_sphere_radius = _radio * 0.6
	gp.position.y = _alto * 0.45
	gp.one_shot = true
	gp.explosiveness = 0.92
	add_child(gp)
	gp.emitting = true
	get_tree().create_timer(vida + 0.6).timeout.connect(gp.queue_free)


## Gira de golpe para mirar hacia una posición del mundo (sin esperar el giro suave).
func encarar(pos: Vector3) -> void:
	var d := to_local(pos)
	_cuerpo.rotation.y = atan2(d.x, d.z) - _frente_yaw


## Destello al recibir un golpe.
func golpe(fuerte := false) -> void:
	_flash = 1.0 if fuerte else 0.7
	if fuerte:
		_sacudir(0.12, 0.2)


## Sube la furia (0..1): todo se mueve y brilla más. fija = no baja sola.
func poner_furia(f: float, fija := false) -> void:
	furia = clampf(f, 0.0, 1.0)
	set_meta("furia_fija", fija)
	for gp in _particulas:
		gp.speed_scale = 1.0 + furia * 0.8


## CalidadAuto (grupo "jefes_elementales"): 0-1 todo · 2 menos partículas y sin luces chicas · 3 casi nada.
func poner_calidad(n: int) -> void:
	calidad = n
	for i in _particulas.size():
		var gp := _particulas[i]
		gp.visible = n < 3
		gp.amount = maxi(1, int(_cantidad_base[i] * (1.0 if n <= 1 else 0.45)))
	for i in _luces.size():
		_luces[i].visible = i == 0 or n < 2
	for m in _mallas:
		var es_piso := str(m.get_parent().name) in PISO
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if (n < 2 and not es_piso) \
				else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if _haces != null:
		_haces.visible = n < 2


func _sacudir(intensidad: float, dur: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(intensidad, dur)
	elif cam != null and cam.get_parent() != null and cam.get_parent().has_method("sacudir"):
		cam.get_parent().sacudir(intensidad, dur)
	elif cam != null:                                      # cámara sin sacudida propia (pruebas): la movemos un poco
		var base := cam.h_offset
		var tw := cam.create_tween()
		var pasos := int(dur / 0.04)
		for k in pasos:
			var s := intensidad * (1.0 - float(k) / pasos)
			tw.tween_property(cam, "h_offset", base + randf_range(-s, s), 0.04)
			tw.parallel().tween_property(cam, "v_offset", randf_range(-s, s), 0.04)
		tw.tween_property(cam, "h_offset", base, 0.05)
		tw.parallel().tween_property(cam, "v_offset", 0.0, 0.05)


# ------------------------------------------------------------------ el evento

## La entrada del jefe. Dura unos 5 s:
##   0,0 s  el suelo tiembla, el aura se enciende y crece desde el centro
##   0,7 s  estallido y destello del color del elemento
##   0,8 s  se materializa de abajo hacia arriba (borde encendido), sus partículas y luces se prenden
##   3,2 s  ruge: onda de choque, sacudida fuerte, furia un momento y su nombre en pantalla
func aparecer(con_titulo := true) -> void:
	if datos.is_empty():
		return
	_ocupado = true
	_con_titulo = con_titulo
	_aparicion = 0.0
	_fuerza_anim = 0.0
	_fuerza_luz = 0.0
	for gp in _particulas:
		gp.emitting = false
	if _haces != null:
		_haces.visible = false
	_aura.scale = Vector3.ONE * 0.05
	_mat_aura.set_shader_parameter("fuerza", 0.0)
	Son.ef("jefe_aparece", global_position)
	_sacudir(0.05, 1.0)
	var tw := create_tween()
	tw.tween_method(_paso_aura, 0.0, 1.0, 0.8).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_callback(_estallar_entrada)
	tw.tween_method(_paso_aparicion, 0.0, 1.0, 2.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(_rugir)
	tw.tween_interval(1.2)
	tw.tween_callback(_fin_aparicion)


var _con_titulo := true


func _paso_aura(v: float) -> void:
	_aura.scale = Vector3.ONE * lerpf(0.05, _radio * 1.25, v)
	_mat_aura.set_shader_parameter("fuerza", v * 1.6)


func _estallar_entrada() -> void:
	estallido(300, 7.0, 1.8)
	_destello(9.0, 0.9)
	Son.habilidad(str(SONIDO.get(elemento, "luz")), global_position)
	for gp in _particulas:
		gp.emitting = calidad < 3


func _paso_aparicion(v: float) -> void:
	_aparicion = v
	_fuerza_anim = clampf(v * 1.3 - 0.2, 0.0, 1.0)
	_fuerza_luz = v


func _rugir() -> void:
	_aparicion = 1.0
	_fuerza_anim = 1.0
	_fuerza_luz = 1.0
	if _haces != null:
		_haces.visible = calidad < 2
	Son.ef("jefe_rugido", global_position)
	_sacudir(0.28, 0.8)
	onda_choque()
	_destello(6.0, 0.6)
	poner_furia(1.0)
	_mat_aura.set_shader_parameter("fuerza", 0.9)
	if _con_titulo:
		_titulo()
	if elemento == "electrico":
		for k in 4:
			_rayo_al_suelo()


func _fin_aparicion() -> void:
	_ocupado = false
	aparecio.emit()


## Se deshace de arriba hacia abajo (derrota o se retira). liberar = queue_free al terminar.
func desaparecer(liberar := true) -> void:
	_ocupado = true
	_liberar = liberar
	_flash = 1.0
	estallido(220, 5.0, 1.6)
	_destello(5.0, 0.6)
	var tw := create_tween()
	tw.tween_method(_paso_salida, 1.0, 0.0, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(_fin_salida)


var _liberar := true


func _paso_salida(v: float) -> void:
	_aparicion = v
	_fuerza_luz = v
	_mat_aura.set_shader_parameter("fuerza", v * 0.9)


func _fin_salida() -> void:
	for gp in _particulas:
		gp.emitting = false
	_ocupado = false
	desaparecio.emit()
	if _liberar:
		queue_free()


func _destello(energia: float, dur: float) -> void:
	var o := OmniLight3D.new()
	o.light_color = color_elemento.lerp(Color.WHITE, 0.35)
	o.light_energy = energia
	o.omni_range = _radio * 6.0 + 8.0
	o.position = Vector3(0, _alto * 0.5, 0)
	o.shadow_enabled = false
	add_child(o)
	var tw := create_tween()
	tw.tween_property(o, "light_energy", 0.0, dur).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_callback(o.queue_free)


## Su nombre en pantalla, al estilo de los jefes de los grandes juegos.
func _titulo() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 60
	get_tree().root.add_child(capa)
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.modulate.a = 0.0
	capa.add_child(raiz)
	var caja := VBoxContainer.new()
	caja.set_anchors_preset(Control.PRESET_CENTER)
	caja.anchor_top = 0.62
	caja.anchor_bottom = 0.62
	caja.alignment = BoxContainer.ALIGNMENT_CENTER
	caja.add_theme_constant_override("separation", 2)
	caja.grow_horizontal = Control.GROW_DIRECTION_BOTH
	caja.grow_vertical = Control.GROW_DIRECTION_BOTH
	raiz.add_child(caja)
	var tono := color_elemento.lerp(Color.WHITE, 0.55)
	var sub := str(datos.get("nombre_elemento", "")).to_upper() + "  ·  JEFE ELEMENTAL"
	if str(datos.get("tipo", "")) == "mapa":
		sub = "JEFE DEL MAPA  ·  " + str(datos.get("zona", "")).to_upper()
	caja.add_child(_etiqueta(sub,
			"res://juego/fuentes/Montserrat.ttf", 20, color_elemento.lerp(Color.WHITE, 0.2)))
	caja.add_child(_etiqueta(str(datos.get("nombre", "")), "res://juego/fuentes/Cardo-Bold.ttf", 76, tono))
	var linea := ColorRect.new()
	linea.custom_minimum_size = Vector2(520, 2)
	linea.color = Color(color_elemento, 0.85)
	linea.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	caja.add_child(linea)
	caja.add_child(_etiqueta(str(datos.get("titulo", "")), "res://juego/fuentes/CrimsonText-Italic.ttf", 34, Color(1, 1, 1, 0.92)))
	var tw := raiz.create_tween()
	tw.tween_property(raiz, "modulate:a", 1.0, 0.6)
	tw.tween_interval(2.6)
	tw.tween_property(raiz, "modulate:a", 0.0, 0.9)
	tw.tween_callback(capa.queue_free)


func _etiqueta(texto: String, fuente: String, tam: int, col: Color) -> Label:
	var l := Label.new()
	l.text = texto
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if ResourceLoader.exists(fuente):
		l.add_theme_font_override("font", load(fuente))
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05, 0.9))
	l.add_theme_constant_override("outline_size", 10)
	l.add_theme_color_override("font_shadow_color", Color(color_elemento, 0.6))
	l.add_theme_constant_override("shadow_offset_x", 0)
	l.add_theme_constant_override("shadow_offset_y", 0)
	l.add_theme_constant_override("shadow_outline_size", 22)
	return l
