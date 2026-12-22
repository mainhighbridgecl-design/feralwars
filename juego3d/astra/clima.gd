extends Node3D
## Los frentes usan la hora UTC del dispositivo. Solo afectan la presentación.
var objetivo: Node3D
var mundo: Node
var ciclo: Node
var vegetacion: Node
var lluvia: CPUParticles3D
var nieve: CPUParticles3D
var intensidad := 0.0
var tipo := "despejado"
var forzar := ""
var frentes := {}
var _revisar := 0.0
var _nivel := 2
var _destino := 0.0
var _ultima := -1.0
var _ultimo_tipo := ""
var _tormenta := 0.0

func _ready() -> void:
	name = "Clima"
	add_to_group("astra_calidad")
	lluvia = _crear(false)
	nieve = _crear(true)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--clima="):
			forzar = arg.trim_prefix("--clima=")

func _crear(copo: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 70 if copo else 135
	p.lifetime = 4.4 if copo else 1.12
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(10, 0.6, 10)
	p.direction = Vector3(0.19, -1, 0)
	p.spread = 12.0 if copo else 2.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 2.7 if copo else 14.0
	p.initial_velocity_max = 3.4 if copo else 17.0
	p.scale_amount_min = 0.55
	p.scale_amount_max = 1.1
	var cubo := BoxMesh.new()
	cubo.size = Vector3.ONE * 0.064 if copo else Vector3(0.018, 0.38, 0.018)
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cubo.material = mat
	p.mesh = cubo
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p

func poner_calidad(n: int) -> void:
	_nivel = clampi(n, 0, 3)
	lluvia.amount = [320, 220, 135, 54][_nivel]
	nieve.amount = [175, 115, 70, 32][_nivel]

static func pronostico(zona: String, estacion: int, tramo: int) -> String:
	if zona.begins_with("a_") or zona in ["c_volcan", "c_desierto", "c_canon"]:
		return "despejado"
	var prob := posmod(hash("%s:%d" % [zona, tramo]), 100)
	if zona == "c_glaciar":
		return "nieve" if prob < 78 else "niebla"
	if zona == "c_tormenta":
		return "tormenta" if prob < 74 else "lluvia"
	if prob < [30, 14, 46, 38][clampi(estacion, 0, 3)]:
		if estacion == 3 or zona in ["p_picos", "montana", "c_espinazo"]:
			return "nieve"
		return "tormenta" if prob < 7 else "lluvia"
	if prob >= 78 and zona in ["pantano", "p_cienaga", "c_sombra", "c_selva", "c_crater"]:
		return "niebla"
	return "despejado"

func _process(delta: float) -> void:
	if not is_instance_valid(objetivo):
		return
	global_position = objetivo.global_position + Vector3(-1.5, 10, 0)
	_revisar -= delta
	if _revisar <= 0.0:
		_revisar = 0.5
		var zona := ""
		if mundo != null:
			var i: int = mundo.zona_en(mundo.celda_de(objetivo.global_position))
			if i >= 0 and i < mundo.zonas.size():
				zona = str(mundo.zonas[i].id)
		var est := int(ciclo.calendario.indice_actual) if ciclo.calendario else 0
		var nuevo := pronostico(zona, est, floori(Time.get_unix_time_from_system() / 240.0))
		if frentes.has(zona):
			nuevo = frentes[zona]
		if forzar in ["lluvia", "tormenta", "nieve", "niebla", "despejado"]:
			nuevo = forzar
		if nuevo == tipo or intensidad < 0.02:
			tipo = nuevo
			_destino = 0.0 if tipo == "despejado" else 1.0
		else:
			_destino = 0.0
	intensidad = move_toward(intensidad, _destino, delta * 0.35)
	# Destello único de medio segundo, espaciado y sin estrobo.
	if tipo == "tormenta" and _nivel < 2:
		_tormenta = fmod(_tormenta+delta,13.7)
		ciclo.relampago = intensidad*smoothstep(2.9,3.04,_tormenta)*(1.0-smoothstep(3.04,3.62,_tormenta))
	else:
		_tormenta = 0.0
		ciclo.relampago = 0.0
	if intensidad == _ultima and tipo == _ultimo_tipo:
		return
	_ultima = intensidad
	_ultimo_tipo = tipo
	var tormenta := tipo == "tormenta"
	# Cerrar el cielo antes de la lluvia y abrirlo cuando ya haya cesado.
	lluvia.emitting = (tormenta and intensidad>0.4) or (tipo=="lluvia" and intensidad>0.01)
	nieve.emitting = intensidad > 0.01 and tipo == "nieve"
	lluvia.mesh.material.albedo_color = Color(0.61, 0.83, 1, intensidad * (0.64 if tormenta else 0.38))
	nieve.mesh.material.albedo_color = Color(0.89, 0.96, 1, intensidad * 0.85)
	ciclo.nubosidad = minf(1.0,intensidad*3.0) if tormenta else intensidad*0.48
	ciclo.neblina = intensidad * (1.0 if tipo == "niebla" else 0.34)
	if vegetacion:
		vegetacion.viento = 0.35 + intensidad * (1.25 if tormenta else 0.54)
