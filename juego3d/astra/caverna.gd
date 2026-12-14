extends Node3D
## Geometría y colisiones. El jugador, la cámara y los monstruos son los del mundo.
const RADIO := 11
const ALTURA := 32.0
var enemigo: Node3D
var sala := 0

static func boton(txt: String, ancho: float, alto := 70.0) -> Button:
	var b := Button.new()
	b.text = txt
	b.custom_minimum_size = Vector2(ancho, alto)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	for estado in ["normal","hover","pressed","disabled"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color("101d31f2") if estado == "normal" else Color("283c55f7")
		s.border_color = Color("e8bb70") if estado != "disabled" else Color("556478")
		s.set_border_width_all(2)
		s.set_corner_radius_all(11)
		b.add_theme_stylebox_override(estado,s)
	return b

func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x),floori(p.z))

func superficie(_c: Vector2i) -> float:
	return ALTURA

func es_agua_o_lava(c: Vector2i) -> bool:
	return absf(c.x-global_position.x)>RADIO or absf(c.y-global_position.z)>RADIO

func _solido(tam: Vector3, centro: Vector3) -> void:
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	forma.shape.size = tam
	cuerpo.position = centro
	cuerpo.add_child(forma)
	add_child(cuerpo)

func construir(p: Dictionary, numero: int) -> void:
	sala = numero
	var color := Color.from_string(p.color,Color.SLATE_GRAY)
	preload("res://juego3d/astra/santuario.gd").new().decorar(self,p,numero)
	_solido(Vector3(25,1,25),Vector3(0,-0.5,0))
	for lado in [-12,12]:
		_solido(Vector3(1,12,25),Vector3(lado,6,0))
		_solido(Vector3(25,12,1),Vector3(0,6,lado))
	var luz := OmniLight3D.new()
	luz.position = Vector3(0,6,0)
	luz.omni_range = 23
	luz.light_color = color.lightened(0.42)
	luz.light_energy = 1.35
	add_child(luz)
