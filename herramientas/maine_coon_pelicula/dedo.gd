extends Control
## El dedo que se ve en las películas: va hasta lo que hay que tocar y lo toca de verdad, con los mismos toques que manda el celular (peli.gd, orden "toca").
const VIAJE := 0.36                    # cuánto demora en llegar

var cola := []                         # [[segundo, a quién preguntarle dónde es (Callable -> Vector2)], ...], en orden
var golpe := 9.0                       # segundos desde el último toque
var baja := false
var _de := Vector2(1500, 1250)
var _a := Vector2(1500, 1250)
var _t0 := -9.0
var _llega := -9.0
var _suelta := -1.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = _de


func _draw() -> void:
	if golpe < 0.42:
		var k := golpe / 0.42
		draw_arc(Vector2.ZERO, 18.0 + 52.0 * (1.0 - pow(1.0 - k, 2.0)), 0.0, TAU, 40, Color(1, 0.86, 0.45, 1.0 - k), 7.0 * (1.0 - k) + 1.0, true)
	var r := 17.0 if baja else 21.0
	draw_circle(Vector2(2, 4), r + 3.0, Color(0, 0, 0, 0.30))
	draw_circle(Vector2.ZERO, r + 2.5, Color(0.20, 0.12, 0.26, 0.95))
	draw_circle(Vector2.ZERO, r, Color(1, 0.97, 0.90, 0.95))


func paso(t: float, d: float) -> void:
	golpe += d
	if not cola.is_empty() and _t0 < -8.0 and t >= float(cola[0][0]) - VIAJE:
		_de = position
		_a = (cola[0][1] as Callable).call()
		_t0 = t
		_llega = float(cola[0][0])
	var k := 1.0 if _llega <= _t0 else clampf((t - _t0) / (_llega - _t0), 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	var antes := position
	position = _de.lerp(_a, k) + Vector2(0, -26.0 * sin(PI * k))
	var mu := InputEventMouseMotion.new()
	mu.position = position
	mu.global_position = position
	mu.relative = position - antes
	mu.button_mask = MOUSE_BUTTON_MASK_LEFT if baja else 0
	get_viewport().push_input(mu, true)
	if baja and t >= _suelta:
		baja = false
		_toque(false)
	if _t0 > -8.0 and t >= _llega:
		cola.pop_front()
		_t0 = -9.0
		_de = _a
		golpe = 0.0
		baja = true
		_suelta = t + 0.10
		_toque(true)
	queue_redraw()


func _toque(abajo: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = abajo
	ev.position = position
	ev.global_position = position
	ev.button_mask = MOUSE_BUTTON_MASK_LEFT if abajo else 0
	get_viewport().push_input(ev, true)
