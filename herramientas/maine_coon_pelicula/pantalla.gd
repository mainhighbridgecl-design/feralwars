extends Node
## Filma la pantalla de personalizar (juego3d/escenas/personalizar.gd) usándola de verdad: un dedo que va y toca, con los mismos toques que manda el celular.
## ESCENA=guion.json {nombre, dura, semilla, cosas: [[segundo, orden, ...], ...]}. Con --write-movie graba; con MUESTRAS="0.5,1.2" saca fotos en FOTOS.
##   sexo i (0 macho, 1 hembra) · personalizar · pestana i · junta i (el botón de adentro, en la pestaña de dos rasgos) · op k (la opción k de la pestaña abierta) · azar [semilla: siempre sale el mismo] · siempre · listo · crear · gira píxeles segundos
const VIAJE := 0.36                    # cuánto demora el dedo en llegar

var g := {}
var e: Control                          # la pantalla de crear personaje
var t := -1.0
var cosas := []
var muestras := []
var dedo: Dedo
var _de := Vector2(1500, 1250)
var _a := Vector2(1500, 1250)
var _t0 := -9.0
var _llega := -9.0
var _suelta := -1.0
var _semilla := -1
var _gira := []                         # [segundo en que empieza, dura, desde, cuánto]


class Dedo extends Control:
	var golpe := 9.0                    # segundos desde el último toque
	var baja := false

	func _draw() -> void:
		if golpe < 0.42:
			var k := golpe / 0.42
			draw_arc(Vector2.ZERO, 18.0 + 52.0 * (1.0 - pow(1.0 - k, 2.0)), 0.0, TAU, 40, Color(1, 0.86, 0.45, 1.0 - k), 7.0 * (1.0 - k) + 1.0, true)
		var r := 17.0 if baja else 21.0
		draw_circle(Vector2(2, 4), r + 3.0, Color(0, 0, 0, 0.30))
		draw_circle(Vector2.ZERO, r + 2.5, Color(0.20, 0.12, 0.26, 0.95))
		draw_circle(Vector2.ZERO, r, Color(1, 0.97, 0.90, 0.95))


func _ready() -> void:
	g = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("ESCENA")))
	seed(int(g.get("semilla", 5)))
	for x in OS.get_environment("MUESTRAS").split(",", false):
		muestras.append(float(x))
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Musica"), true)
	e = load("res://juego3d/escenas/entrada.tscn").instantiate()
	add_child(e)
	get_viewport().disable_3d = true
	for i in 12:
		await get_tree().process_frame
	e.caja_cuenta.visible = false
	e.abrir_creador()
	e.campo_nombre.text = str(g.get("escribe", "Leoncio"))
	if g.has("tonos"):                      # empezar con otro look ya elegido
		e.tonos = e.Razas.tonos_de(g["tonos"])
		e._mostrar_cara()
	get_viewport().gui_release_focus()
	var arriba := CanvasLayer.new()
	arriba.layer = 100
	add_child(arriba)
	dedo = Dedo.new()
	dedo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arriba.add_child(dedo)
	get_viewport().disable_3d = false
	for i in 10:
		await get_tree().process_frame
	cosas = g["cosas"].duplicate(true)
	if OS.get_environment("CLAQUETA") != "":               # un cuadro magenta: ahí empieza la escena
		var r := ColorRect.new()
		r.color = Color(1, 0, 1)
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		arriba.add_child(r)
		await get_tree().process_frame
		r.queue_free()
	t = 0.0


func _pantalla() -> Control:
	for h in e.get_children():
		if h.get_script() == e.Personalizar and not h.is_queued_for_deletion():
			return h
	return null


## Dónde está lo que hay que tocar.
func _donde(c: Array) -> Vector2:
	var p := _pantalla()
	var q: Control = null
	match str(c[1]):
		"personalizar": q = e._boton_personalizar
		"pestana": q = p._botones[int(c[2])]
		"junta": q = p._juntas[int(c[2])]
		"sexo": q = e._botones_sexo[["macho", "hembra"][int(c[2])]]
		"op": q = p._grilla.get_child(int(c[2]))
		"azar", "siempre", "listo", "crear":
			var dice: String = {"azar": "Al azar", "siempre": "El de siempre", "listo": "Listo", "crear": "Crear personaje"}[str(c[1])]
			for b: Button in (e if str(c[1]) == "crear" else p).find_children("*", "Button", true, false):
				if b.text == dice and b.is_visible_in_tree():
					q = b
		"gira": return p.global_position + (p.size - p.TAM) / 2.0 + p.ESCENARIO.get_center() + Vector2(-float(c[2]) * 0.5, 60)
	return q.get_global_rect().get_center() + Vector2(q.size.x * 0.12, q.size.y * 0.16)


func _toque(donde: Vector2, abajo: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = abajo
	ev.position = donde
	ev.global_position = donde
	ev.button_mask = MOUSE_BUTTON_MASK_LEFT if abajo else 0
	get_viewport().push_input(ev, true)


func _process(d: float) -> void:
	if t < 0.0:
		return
	t += d
	dedo.golpe += d
	if not cosas.is_empty() and _t0 < -8.0 and t >= float(cosas[0][0]) - VIAJE:      # sale hacia lo próximo
		_de = dedo.position if dedo.position != Vector2.ZERO else _de
		_a = _donde(cosas[0])
		_t0 = t
		_llega = float(cosas[0][0])
	var k := 1.0 if _llega <= _t0 else clampf((t - _t0) / (_llega - _t0), 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	var antes := dedo.position
	dedo.position = _de.lerp(_a, k) + Vector2(0, -26.0 * sin(PI * k))
	if not _gira.is_empty():
		var kg := clampf((t - float(_gira[0])) / float(_gira[1]), 0.0, 1.0)
		dedo.position = _gira[2] + Vector2(float(_gira[3]) * (kg * kg * (3.0 - 2.0 * kg)), 0)
		_a = dedo.position
		_de = _a
	var mu := InputEventMouseMotion.new()
	mu.position = dedo.position
	mu.global_position = dedo.position
	mu.relative = dedo.position - antes
	mu.button_mask = MOUSE_BUTTON_MASK_LEFT if dedo.baja else 0
	get_viewport().push_input(mu, true)
	if dedo.baja and t >= _suelta:
		dedo.baja = false
		_gira = []
		if _semilla >= 0:
			seed(_semilla)
			_semilla = -1
		_toque(dedo.position, false)
	if _t0 > -8.0 and t >= _llega:
		var c: Array = cosas.pop_front()
		_t0 = -9.0
		_de = _a
		dedo.golpe = 0.0
		dedo.baja = true
		_suelta = t + 0.10
		_toque(dedo.position, true)
		if str(c[1]) == "azar" and c.size() > 2:
			_semilla = int(c[2])
		if str(c[1]) == "gira":
			_gira = [t, float(c[3]), dedo.position, float(c[2])]
			_suelta = t + float(c[3])
	dedo.queue_redraw()
	if not muestras.is_empty() and float(muestras[0]) <= t:
		_foto(muestras.pop_front())
	if t >= float(g["dura"]):
		t = -9.0
		get_tree().quit()


func _foto(m: float) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%s_%05.2f.jpg" % [OS.get_environment("FOTOS"), g.get("nombre", "x"), m], 0.93)
