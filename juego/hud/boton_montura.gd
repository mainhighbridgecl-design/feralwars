extends "res://juego/hud/boton_tactil.gd"
## Botón redondo de montura (solo celular; en PC es la tecla G). Mismo dibujo que el de salto (boton_salto.gd):
## fondo violeta oscuro, borde dorado y brillo; el símbolo es una herradura. Encendido (fondo dorado) mientras va montado.

const FONDO := Color8(70, 64, 84)
const FONDO_PRESIONADO := Color8(52, 47, 64)
const FONDO_MONTADO := Color8(150, 112, 44)
const BORDE := Color8(236, 190, 72)
const SIMBOLO := Color8(200, 216, 200)
const BRILLO := Color(1, 1, 1, 0.16)

var _apretado := false
var montado := false:
	set(v):
		montado = v
		queue_redraw()


func _ready() -> void:
	super._ready()
	presionado.connect(func() -> void: _apretado = true; queue_redraw())
	soltado.connect(func() -> void: _apretado = false; queue_redraw())


func _draw() -> void:
	var c := size / 2.0
	var r := minf(size.x, size.y) / 2.0
	draw_circle(c + Vector2(0, r * 0.06), r, Color(0, 0, 0, 0.25))          # sombra
	draw_circle(c, r, BORDE)
	var fondo := FONDO_PRESIONADO if _apretado else (FONDO_MONTADO if montado else FONDO)
	draw_circle(c, r * 0.88, fondo)
	draw_circle(c + Vector2(-r * 0.35, -r * 0.42), r * 0.3, BRILLO)
	# herradura: arco abierto hacia abajo con dos puntas y clavos
	var g := r * 0.17
	var centro := c + Vector2(0, -r * 0.02)
	var ra := r * 0.42
	draw_arc(centro, ra, PI * 0.95, PI * 2.05, 18, SIMBOLO, g, true)
	for lado in [-1.0, 1.0]:
		var punta := centro + Vector2(lado * ra * 0.99, ra * 0.16)
		draw_line(punta, punta + Vector2(0, r * 0.3), SIMBOLO, g, true)
		draw_circle(centro + Vector2(lado * ra * 0.68, -ra * 0.62), g * 0.22, fondo)   # clavos
		draw_circle(centro + Vector2(lado * ra * 0.98, -ra * 0.02), g * 0.22, fondo)
