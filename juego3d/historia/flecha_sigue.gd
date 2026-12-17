extends Control
## Triangulito dorado que avisa que el diálogo sigue.
var color := Color("8a1d12")

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _draw() -> void:
	var w := size.x
	var h := size.y
	draw_colored_polygon(PackedVector2Array([Vector2(w * 0.2, h * 0.25), Vector2(w * 0.8, h * 0.25), Vector2(w * 0.5, h * 0.8)]), color)
