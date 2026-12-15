extends Control
const TemaUI := preload("res://juego/hud/tema_ui.gd")
## Siluetas en píxeles. La forma identifica la ranura y las marcas indican la rareza.
const FORMAS := {
	"casco":["001111100","011111110","111111111","111111111","100010001","100010001","110010011","010000010"],
	"armadura":["110000011","111101111","111111111","011111110","011101110","011111110","011111110","001111100"],
	"pantalones":["111111111","111111111","111111111","111101111","111000111","111000111","111000111","111000111"],
	"zapatos":["001100011","001100011","001100011","001100011","011100111","111101111","111101111","000000000"],
	"arma":["000000011","000000111","000001110","010011100","001111000","000110000","001011000","010001000","100000000"]
}
var tipo := ""
var tono := Color.WHITE
var grado := 1
var elegida := false
var nivel := 1
var icono: Texture2D = null          # ícono vóxel de la pieza (Progresion.icono); sin él, la silueta en píxeles

func _draw() -> void:
	var marco := StyleBoxFlat.new()
	marco.set_corner_radius_all(9)
	var oscuro := TemaUI.oscuro
	marco.bg_color = (Color("101d2d") if oscuro else Color("f6e7c1")).lerp(tono,0.19 if elegida else 0.07)
	marco.border_color = (Color.WHITE if oscuro else Color("7a1418")) if elegida else (tono.darkened(0.3) if oscuro else tono)
	marco.set_border_width_all(3 if elegida else 2)
	draw_style_box(marco,Rect2(Vector2.ZERO,size))
	if icono:
		var lado := minf(size.x, size.y) - 14.0
		draw_texture_rect(icono, Rect2(Vector2((size.x - lado) * 0.5, 3), Vector2(lado, lado)), false)
	var patron: Array = [] if icono else FORMAS.get(tipo,[])
	var u := 7 if size.y>100 else 5
	var centro := Vector2(floorf(size.x*0.5),floorf(size.y*0.45))
	for y in patron.size():
		for x in 9:
			if patron[y][x]=="1":
				var pos := centro+Vector2(x-4.5,y-4.5)*u
				var color := (tono.lightened(0.36) if oscuro else tono.lightened(0.2)) if y<2 else tono.darkened(0.21 if x>5 else 0.0)
				draw_rect(Rect2(pos,Vector2.ONE*u),color)
	for i in grado:
		draw_rect(Rect2(8+i*8,size.y-11,6,4),tono)
	draw_string(get_theme_default_font(),Vector2(0,size.y-6),str(nivel),HORIZONTAL_ALIGNMENT_RIGHT,size.x-8,18,Color("ecf3ff") if oscuro else Color("3d220b"))
