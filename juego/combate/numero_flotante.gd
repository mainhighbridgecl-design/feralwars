extends Label
## Separa impactos próximos sin usar el generador aleatorio de combate.
const DURACION := 0.86

## Mientras tenga color, los números salen así y más chicos: son los golpes de la mascota (juego3d/mascotas/companera.gd).
static var de_mascota := Color(0, 0, 0, 0)

static func crear(padre: Node, posicion: Vector2, valor: int, fuerte := false) -> void:
	if valor<=0 or not is_instance_valid(padre) or not padre.is_inside_tree():
		return
	var vivos := padre.get_tree().get_nodes_in_group("numeros_danio")
	var carril := 0
	for otro in vivos:
		if otro.get_parent()==padre and otro.get_meta("origen").distance_to(posicion)<115:
			carril = (int(otro.get_meta("carril"))+1)%5
	if vivos.size()>=32:
		vivos[0].remove_from_group("numeros_danio")
		vivos[0].queue_free()
	var n := new()
	n.text = "−"+str(valor)
	n.set_meta("origen",posicion)
	n.set_meta("carril",carril)
	padre.add_child(n)
	n.add_to_group("numeros_danio")
	n.empezar(posicion,fuerte,carril)

func empezar(origen: Vector2, fuerte := false, carril := 0) -> void:
	z_index = 4000
	mouse_filter = MOUSE_FILTER_IGNORE
	var suya := de_mascota.a > 0.0
	add_theme_font_size_override("font_size",(46 if fuerte else 36) if suya else (58 if fuerte else 45))
	add_theme_color_override("font_color",de_mascota if suya else (Color("ffcf62") if fuerte else Color("fff9e7")))
	add_theme_color_override("font_outline_color",Color("1c1023"))
	add_theme_constant_override("outline_size",10)
	add_theme_color_override("font_shadow_color",Color("160e2080"))
	add_theme_constant_override("shadow_offset_y",5)
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	size = Vector2(210,82)
	pivot_offset = size/2
	var lado: float = [0,-1,1,-1,1][carril]
	var alto := 88.0 if carril>2 else (26.0 if carril>0 else 0.0)
	position = origen-pivot_offset+Vector2(lado*172,-alto)
	scale = Vector2.ONE*0.72
	var t := create_tween().set_parallel(true)
	t.tween_property(self,"scale",Vector2.ONE*1.12,0.10).set_trans(Tween.TRANS_QUAD)
	t.tween_property(self,"scale",Vector2.ONE,0.14).set_delay(0.10)
	t.tween_property(self,"position",position+Vector2(lado*24,-104),DURACION).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	t.tween_property(self,"modulate:a",0.0,0.32).set_delay(DURACION-0.32)
	t.chain().tween_callback(queue_free)
