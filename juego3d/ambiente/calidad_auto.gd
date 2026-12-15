extends Node
## Calidad automática para Android de gama media (avance 7 de gráficos).
## Mide los FPS cada 3 s y baja efectos por escalones hasta sostener 30 FPS;
## si hay margen de sobra, vuelve a subir. Muestra un contador de FPS opcional.
##
## Escalones:
##   0 = todo: glow, sombras a 60, partículas completas, vegetación completa
##   1 = sin glow, sombras a 40
##   2 = sin sombras, partículas a la mitad
##   3 = vegetación más rala y cercana, render 3D al 85 %

const Razas := preload("res://juego3d/jugador/razas.gd")
const FPS_OBJETIVO := 30.0
const FPS_SUBIR := 50.0                  # con más de esto durante 15 s, sube un escalón
const VENTANA := 3.0                     # segundos por medición
const NIVEL_MAX := 3

@export var mostrar_fps := OS.is_debug_build()
@export var nivel_inicial := 2           # parte liviano (sin sombras ni brillo) y sube solo si sobran FPS

var sol: DirectionalLight3D = null
var ambiente: WorldEnvironment = null
var particulas: Node = null              # ParticulasAmbiente (avance 4)
var vegetacion: Node = null              # VegetacionPantano (avance 5)
var jugador: Node = null                 # Jugador3D: calidad visual de los personajes (avance 9A)

var nivel := 0
var _acum := 0.0
var _cuadros := 0
var _estable := 0.0
var _lentos := 0
var _etiqueta: Label = null
var _base_particulas := {}               # CPUParticles3D -> amount original


func _ready() -> void:
	var preferencias := ConfigFile.new()
	preferencias.load("user://ajustes.cfg")
	var tope := int(preferencias.get_value("graficos", "fps", 0))
	if tope in [30, 60]:
		Engine.max_fps = tope
	name = "CalidadAuto"
	if mostrar_fps:
		var capa := CanvasLayer.new()
		capa.layer = 100
		add_child(capa)
		_etiqueta = Label.new()
		_etiqueta.position = Vector2(12, 12)
		_etiqueta.add_theme_font_size_override("font_size", 18)
		_etiqueta.add_theme_color_override("font_color", Color(1, 1, 0.6))
		_etiqueta.add_theme_color_override("font_outline_color", Color.BLACK)
		_etiqueta.add_theme_constant_override("outline_size", 4)
		_etiqueta.mouse_filter = Control.MOUSE_FILTER_IGNORE
		capa.add_child(_etiqueta)
	if particulas != null:
		for p in particulas.get_children():
			if p is CPUParticles3D:
				_base_particulas[p] = p.amount
	_aplicar(clampi(nivel_inicial, 0, NIVEL_MAX))


func _process(delta: float) -> void:
	# Una pausa larga no debe contar como varios segundos de bajo rendimiento.
	_acum += minf(delta,0.1)
	_cuadros += 1
	if delta > 1.0/27.0:
		_lentos += 1
	# Responder a caídas sostenidas sin cambiar por un único tirón.
	var urgente := nivel < NIVEL_MAX and _acum >= 0.9 and _lentos * 3 >= _cuadros * 2
	urgente = urgente and _cuadros < (FPS_OBJETIVO - 2.0) * _acum
	if not urgente and _acum < VENTANA:
		return
	var intervalo := _acum
	var fps := float(_cuadros) / intervalo
	_acum = 0.0
	_cuadros = 0
	_lentos = 0
	if _etiqueta != null:
		_etiqueta.text = "FPS %d · calidad %d" % [roundi(fps), nivel]
	if (urgente or fps < FPS_OBJETIVO - 2.0) and nivel < NIVEL_MAX:
		_aplicar(nivel + 1)
	elif fps > (29.6 if Engine.max_fps == 30 else FPS_SUBIR) and nivel > 0:
		_estable += intervalo
		if _estable >= 15.0:
			_aplicar(nivel - 1)
	else:
		_estable = 0.0


func _aplicar(n: int) -> void:
	nivel = n
	_estable = 0.0
	_acum = 0.0
	_cuadros = 0
	_lentos = 0
	if sol != null:
		sol.shadow_enabled = n < 2
		sol.directional_shadow_max_distance = 60.0 if n == 0 else 40.0
	if ambiente != null and ambiente.environment != null:
		ambiente.environment.glow_enabled = n == 0
	for p in _base_particulas:
		if is_instance_valid(p):
			var base: int = _base_particulas[p]
			p.amount = base if n < 2 else maxi(4, int(base / 2.0))
	if vegetacion != null and is_instance_valid(vegetacion):
		vegetacion.set("radio", 20 if n < 3 else 14)
		vegetacion.set("separacion", 3 if n < 3 else 4)
		vegetacion.set("lod_cerca", 14 if n < 3 else 8)
		vegetacion.set("_ultima_celda", Vector2i(999999, 999999))   # fuerza el rellenado
	var vp := get_viewport()
	if vp != null:
		vp.scaling_3d_scale = 1.0 if n < 3 else 0.85
	if jugador != null and is_instance_valid(jugador) and jugador.has_method("poner_calidad_visual"):
		jugador.poner_calidad_visual(n)
	# bots sin conexión: cuántos andan (juego3d/bots/bots.gd) y la calidad de su material compartido
	if is_inside_tree():
		get_tree().call_group("calidad_bots", "poner_calidad", n)
		get_tree().call_group("astra_calidad", "poner_calidad", n)
		get_tree().call_group("monstruos", "poner_calidad", n)   # animales y jefes del mapa
		get_tree().call_group("jefes_elementales", "poner_calidad", n)   # jefes elementales (juego3d/jefes)
	Razas.material_compartido().set_shader_parameter("calidad", n)
	print("CalidadAuto: nivel %d" % n)
