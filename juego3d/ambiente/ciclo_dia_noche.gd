extends Node

signal cambio_de_dia(es_dia: bool)
signal direccion_solar_actualizada(hacia_sol: Vector3)

const CIELO := preload("res://juego3d/ambiente/cielo_ciclo.gdshader")
const CICLO := 2400.0       # 40 minutos reales
const CICLO_PRUEBA := 80.0  # solo en depuración, fuera de una partida online
const INTERVALO := 0.10

# Estaciones (mismo orden que el calendario: primavera, verano, otoño, invierno)
const Calendario := preload("res://juego3d/ambiente/calendario_estaciones.gd")

const HORAS_LUZ: Array[float] = [12.0, 14.0, 9.0, 10.0]
const ALTURA_MEDIODIA: Array[float] = [40.0, 55.0, 29.0, 22.0]
const VELO_GRIS: Array[float] = [0.06, 0.02, 0.78, 0.28]
const TINTE: Array[Color] = [
	Color(1.00, 0.98, 0.94),
	Color(1.00, 0.78, 0.53),
	Color(0.86, 0.88, 0.91),
	Color(0.85, 0.92, 1.00)
]

var sol: DirectionalLight3D
var ambiente: WorldEnvironment

var _env: Environment
var _material := ShaderMaterial.new()
var _mediodia := Vector3.ZERO
var _salida := Vector3.ZERO
var _color_sol: Color
var _energia_sol: float
var _color_ambiente: Color
var _energia_ambiente: float
var _niebla_dia: Color
var _niebla_energia: float
var _niebla_cielo: float
var _dispersion: float
var _saturacion := 1.0

var _periodo := CICLO
var _dia_base := 0
var _fase_base := 0.0
var _inicio_ms := 0
var _acumulado := 0.0
var _ultimo_estado := -1
var calendario: Calendario
var _fase_fija := -1.0
var _reino := 0.0
var _destino_reino := 0.0

func region(_nombre: String, _nivel: String, bando: String) -> void:
	_destino_reino = {"gatos":-1.0, "perros":1.0}.get(bando,0.0)

var hora_mundo := 6.0
var nubosidad := 0.0
var relampago := 0.0

func poner_calidad(n: int) -> void:
	_material.set_shader_parameter("detalle",n<2)
	_material.set_shader_parameter("mostrar_nubes",n<3)

var neblina := 0.0
var _densidad := 0.0

func _ready() -> void:
	if sol == null or ambiente == null or ambiente.environment == null:
		push_error("Ciclo día/noche: faltan Sol o Ambiente en Principal3D.")
		set_process(false)
		return

	# Copia local: no modifica el recurso guardado ni el de otra escena.
	_env = ambiente.environment.duplicate() as Environment
	ambiente.environment = _env
	_color_sol = sol.light_color
	_energia_sol = sol.light_energy
	_color_ambiente = _env.ambient_light_color
	_energia_ambiente = _env.ambient_light_energy
	_niebla_dia = _env.fog_light_color
	_densidad = _env.fog_density
	_niebla_energia = _env.fog_light_energy
	_niebla_cielo = _env.fog_sky_affect
	_dispersion = _env.fog_sun_scatter
	if _env.adjustment_enabled:
		_saturacion = _env.adjustment_saturation
	_env.adjustment_enabled = true

	# A mediodía se recupera la dirección artística del Sol original.
	_mediodia = sol.global_transform.basis.z.normalized()
	if _mediodia.y < 0.1 or _mediodia.y > 0.95:
		_mediodia = Vector3(0.596, 0.375, -0.710).normalized()
	_salida = Vector3(_mediodia.z, 0.0, -_mediodia.x).normalized()   # el este: por aquí sale el sol

	_material.shader = CIELO
	_material.set_shader_parameter("sierras",preload("res://juego3d/ambiente/sierras.png"))
	_material.set_shader_parameter("altocumulos",preload("res://juego3d/ambiente/altocumulos.png"))
	_material.set_shader_parameter("cumulos",preload("res://juego3d/ambiente/cumulos.png"))
	_material.set_shader_parameter("banco_tormenta",preload("res://juego3d/ambiente/banco_tormenta.png"))
	add_to_group("astra_calidad")
	var cielo := Sky.new()
	cielo.radiance_size = Sky.RADIANCE_SIZE_32
	cielo.sky_material = _material
	_env.sky = cielo
	_env.background_mode = Environment.BG_SKY
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_sky_contribution = 0.0

	_inicio_ms = Time.get_ticks_msec()
	var prueba := OS.is_debug_build() and not Red.en_mundo \
			and OS.get_cmdline_user_args().has("--probar-noche")
	if prueba:
		_periodo = CICLO_PRUEBA
		_fase_base = 0.47  # empieza justo antes de la puesta de sol
	else:
		# Reloj visual provisional. No decide ventajas de combate.
		var instante := Time.get_unix_time_from_system()
		_dia_base = floori(instante / CICLO)
		_fase_base = fposmod(instante, CICLO) / CICLO
	# Prueba de estaciones: fija el sol a una hora (solo depuración y sin conexión)
	var args := OS.get_cmdline_user_args()
	if OS.is_debug_build() and not Red.en_mundo and args.has("--probar-estaciones"):
		if args.has("--sol-1730"):
			_fase_fija = (17.5 - 6.0) / 24.0
		elif args.has("--sol-1200"):
			_fase_fija = 0.25
	_actualizar()

# Vueltas acumuladas para que un cambio de clima sólo afecte la velocidad.
# El reloj y la luz siguen a 10 Hz. El viento avanza en cada fotograma.
var _avance_nubes := 0.0

func _process(delta: float) -> void:
	preload("res://juego3d/mundo/viento_miraluna.gd").avanzar(delta,nubosidad)
	var velocidad := lerpf(1.0/250.0,1.0/140.0,smoothstep(0.0,1.0,nubosidad))
	_avance_nubes = fposmod(_avance_nubes+delta*velocidad,2.0)
	_material.set_shader_parameter("fase_viento",_avance_nubes)
	_acumulado += delta
	if _acumulado >= INTERVALO:
		_acumulado = fmod(_acumulado, INTERVALO)
		_actualizar()

func _actualizar() -> void:
	var segundos := float(Time.get_ticks_msec() - _inicio_ms) * 0.001
	var dias := _fase_base + segundos / _periodo
	var fase := fposmod(dias, 1.0)
	if _fase_fija >= 0.0:
		fase = _fase_fija

	# Un mes por las cuatro estaciones. La fracción continua evita saltos al amanecer.
	var mes := Calendario.DIAS_POR_ESTACION * HORAS_LUZ.size()
	var edad := fposmod(_dia_base + floorf(dias) + fase, mes) / mes
	_material.set_shader_parameter("luz_lunar", Vector2(sin(TAU*edad),-cos(TAU*edad)))
	var actual := 0
	var mezcla := 1.0
	if is_instance_valid(calendario) and calendario.indice_actual >= 0:
		actual = calendario.indice_actual
		mezcla = calendario.mezcla_de_entrada()

	var anterior := posmod(actual - 1, HORAS_LUZ.size())
	var horas := lerpf(HORAS_LUZ[anterior], HORAS_LUZ[actual], mezcla)
	var altura := lerpf(ALTURA_MEDIODIA[anterior], ALTURA_MEDIODIA[actual], mezcla)
	var velo := lerpf(VELO_GRIS[anterior], VELO_GRIS[actual], mezcla)
	var tinte := TINTE[anterior].lerp(TINTE[actual], mezcla)
	var s := _direccion_estacional(fase, horas, altura)
	var dia := smoothstep(-0.13, 0.21, s.y)
	var crepusculo := 1.0 - smoothstep(0.06, 0.27, absf(s.y))
	var es_dia := s.y >= 0.0
	hora_mundo = fposmod(fase * 24.0 + 6.0, 24.0)
	Engine.set_meta("noche", not es_dia)       # para las pasivas y cartas de noche (Gato de la noche)
	Engine.set_meta("dia", dia)                # 0 de noche .. 1 de día, gradual (la ardilla: cuánta luz le rebota del suelo)
	var alba := smoothstep(-0.25,0.25,s.dot(_salida))
	_material.set_shader_parameter("alba",alba)
	var color_aurora := Color(1.0,0.53,0.31).lerp(Color(1.0,0.67,0.74),alba)
	var luz_diurna := tinte.lerp(
		color_aurora, crepusculo * (1.0 - 0.8 * velo)
	)
	# Transición gradual al cruzar las fronteras. El clima y la noche
	# conservan el control de la intensidad.
	_reino = move_toward(_reino,_destino_reino,0.07)
	var mezcla_reino := absf(_reino)*dia*(1.0-nubosidad)
	var sol_local := Color("f0d5ff" if _reino<0 else "ffcd93")
	luz_diurna = luz_diurna.lerp(sol_local,mezcla_reino*0.78*(1.0-crepusculo))
	_material.set_shader_parameter("tinte_solar", luz_diurna)
	_material.set_shader_parameter("velo_estacional", velo)
	var astro := s if es_dia else -s
	_material.set_shader_parameter("hacia_sol", s)
	direccion_solar_actualizada.emit(s)
	_material.set_shader_parameter("fase_estrellas", fposmod(segundos, 512.0) / 512.0)

	sol.look_at(sol.global_position - astro, Vector3.UP)
	var sobre_horizonte := smoothstep(0.0, 0.23, maxf(astro.y, 0.0))
	if es_dia:
		sol.light_color = luz_diurna
		sol.light_energy = _energia_sol * sobre_horizonte * (1.0 - 0.40 * velo)
	else:
		sol.light_color = Color(0.63, 0.75, 1.0)
		sol.light_energy = 0.38 * sobre_horizonte

	# Relleno frío: a medianoche aún se leen las caras del terreno voxel.
	_env.ambient_light_color = Color(0.53, 0.64, 0.86).lerp(_color_ambiente, dia)
	_env.ambient_light_energy = lerpf(0.38, _energia_ambiente, dia)
	var bruma := Color(0.19, 0.27, 0.46).lerp(_niebla_dia, dia)
	bruma = bruma.lerp(Color("888cce" if _reino<0 else "ffc995"),mezcla_reino*0.78)
	_env.fog_light_color = bruma.lerp(Color("ff8e49").lerp(Color("d499c8"),alba), crepusculo * 0.93)
	_env.fog_light_energy = lerpf(0.75, _niebla_energia, dia)
	_env.fog_sky_affect = lerpf(0.085, _niebla_cielo * 0.42, dia)
	_env.fog_sun_scatter = _dispersion * dia * sobre_horizonte * (1.0 - crepusculo*0.85)

	# De noche los colores se apagan (el pasto no queda verde chillón contra el cielo oscuro)
	_env.adjustment_saturation = lerpf(0.5, _saturacion, dia)

	# Una sola fuente de iluminación para que el clima no pelee con el ciclo.
	sol.light_energy *= 1.0 - 0.55 * nubosidad
	_env.fog_density = _densidad + neblina * 0.033
	_env.fog_light_color = _env.fog_light_color.lerp(Color(0.32, 0.43, 0.55) * (0.4 + dia * 0.6), nubosidad)
	_env.ambient_light_color = _env.ambient_light_color.lerp(Color(0.48, 0.59, 0.78), nubosidad * 0.48)
	var cierre := smoothstep(0.48,0.88,nubosidad)
	_env.fog_sky_affect *= 1.0-cierre
	_env.fog_sun_scatter *= 1.0-cierre
	_env.fog_light_color = _env.fog_light_color.lerp(Color("80848b")*lerpf(0.5,1.0,dia),cierre)
	sol.light_energy *= 1.0-0.65*cierre
	_env.adjustment_contrast = 1.025 + 0.065 * crepusculo
	_env.adjustment_brightness = 1.0 + 0.045 * crepusculo
	# Luz indirecta del horizonte y reflejo frío durante la tormenta.
	var rebote := crepusculo*(1.0-nubosidad)
	_env.ambient_light_color = _env.ambient_light_color.lerp(color_aurora,0.32*rebote)
	_env.ambient_light_energy += rebote*0.18+(1.0-dia)*0.21+relampago*0.38
	sol.light_color = sol.light_color.lerp(Color(0.7,0.82,1),relampago)
	sol.light_energy += relampago*0.86
	_env.fog_light_color = _env.fog_light_color.lerp(Color(0.55,0.66,0.88),relampago*0.55)
	_material.set_shader_parameter("resplandor",relampago)
	_material.set_shader_parameter("nubosidad", nubosidad)
	# Mezcla espacial en el perímetro de Miraluna. Sin alterar el reloj ni la dirección solar.
	var cam := get_viewport().get_camera_3d()
	var valle := 0.0
	if is_instance_valid(cam) and cam.projection == Camera3D.PROJECTION_PERSPECTIVE:
		var offset := (Vector2(cam.global_position.x,cam.global_position.z)-Vector2(219.0,499.0)).abs()
		# Mantener el fondo pintado al cruzar la puerta oeste y retirarlo
		# progresivamente al abandonar la ladera, sin girar la bóveda.
		var oeste:=1.0-smoothstep(57.0,83.0,offset.y)
		var extension:=oeste*smoothstep(0.0,72.0,219.0-cam.global_position.x)
		valle=1.0-smoothstep(62.0,94.0,maxf(offset.x-43.0*extension,offset.y))
		# El cielo pintado continúa en todo el mapa. En una escena aislada
		# mantenemos el fundido anterior y el cielo de la propia escena.
		if get_tree().get_first_node_in_group("mundo_exterior")!=null:
			valle=maxf(valle,0.86)
	_material.set_shader_parameter("valle_miraluna",valle)
	if valle>0.0:
		var claro := valle * dia * (1.0-nubosidad) * (1.0-velo) * (1.0-crepusculo)
		_env.ambient_light_color = _env.ambient_light_color.lerp(Color("bcd7ff"),claro*0.57)
		_env.ambient_light_energy *= 1.0+0.075*claro
		_env.fog_light_color = _env.fog_light_color.lerp(Color("b4dae9"),claro*0.66)
		_env.fog_sky_affect *= 1.0-0.48*claro
		# Bruma de distancia suave sin borrar el primer plano ni la tormenta.
		if _env.fog_enabled:
			_env.fog_density=lerpf(_env.fog_density,maxf(_env.fog_density,0.0045),claro)
		_env.fog_light_color=_env.fog_light_color.lerp(Color("637bb5"),valle*(1.0-dia)*(1.0-nubosidad)*0.26)
		sol.light_color = sol.light_color.lerp(Color("ffe0bc"),claro*0.68)
		sol.light_energy *= 1.0+0.09*claro
	var estado := 1 if es_dia else 0
	if estado != _ultimo_estado:
		_ultimo_estado = estado
		cambio_de_dia.emit(es_dia)


## Recorrido del sol como en el mundo real: sale justo por el este, sube hasta su punto
## más alto a mediodía y se pone justo por el oeste, el punto contrario. De noche sigue su
## vuelta bajo el horizonte, del oeste otra vez al este, y la luna (su opuesto) hace el mismo
## arco en el cielo: sale por el este cuando el sol se pone y se esconde por el oeste al amanecer.
## La estación solo cambia cuánto sube y cuántas horas está arriba; la salida y la puesta
## siguen a las mismas horas que antes (mediodía en fase 0.25, salida a las 12 - horas/2).
func _direccion_estacional(fase: float, horas: float, altura: float) -> Vector3:
	var hora := fposmod(fase * 24.0 + 6.0, 24.0)   # fase 0 = 06:00
	var desde_salida := fposmod(hora - (12.0 - horas * 0.5), 24.0)
	# Ángulo sobre el arco: 0 al salir por el este, PI al ponerse por el oeste,
	# y de PI a 2PI durante la noche, bajo el horizonte.
	var arco: float
	if desde_salida <= horas:
		arco = PI * desde_salida / horas
	else:
		arco = PI + PI * (desde_salida - horas) / (24.0 - horas)
	var alto := deg_to_rad(altura)
	var norte := Vector3(_mediodia.x, 0.0, _mediodia.z).normalized()
	var cumbre := norte * cos(alto) + Vector3.UP * sin(alto)   # donde está a mediodía
	return (_salida * cos(arco) + cumbre * sin(arco)).normalized()
