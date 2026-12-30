extends Control
## Adornos vectoriales. No interceptan clics ni cambian el tamaño de los controles.
const ORO := Color("edc47c")
const LUZ := Color("fff1cc")
const AZUL := Color("0a1929")
const LETRA := preload("res://juego/fuentes/Cardo-Bold.ttf")
var motivo: String

func _init(tipo: String) -> void:
	motivo = tipo
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func _rombo(c: Vector2, r: float, tono: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c+Vector2.UP*r,c+Vector2.RIGHT*r,c+Vector2.DOWN*r,c+Vector2.LEFT*r]), tono)


func _filete(c: Vector2, interior: float, exterior: float) -> void:
	for signo in [-1,1]:
		var d := Vector2(signo,0)
		draw_line(c+d*interior,c+d*exterior,Color(ORO,0.65),1.5,true)
		_rombo(c+d*interior,4,LUZ)
		_rombo(c+d*(exterior+7),2.5,ORO)


func _esquinas() -> void:
	for sx in [-1,1]:
		for sy in [-1,1]:
			var d := Vector2(sx,sy)
			var c := size * (Vector2.ONE-d) * 0.5
			var puntos := PackedVector2Array()
			for p in [Vector2(8,59),Vector2(8,30),Vector2(30,8),Vector2(59,8)]:
				puntos.append(c+d*p)
			draw_polyline(puntos,ORO,2,true)
			_rombo(c+d*12,5,LUZ)
			_rombo(c+d*24,3,ORO)


func _titulo() -> void:
	var ancho := 0.0
	var partes := ["F","ERAL","W","ARS"]
	var tamanos := [158,125,158,125]
	var medidas: Array[float] = []
	for i in partes.size():
		var w := LETRA.get_string_size(partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tamanos[i]).x
		medidas.append(w)
		ancho += w
	var x := (size.x-ancho-54)/2.0
	for i in partes.size():
		if i == 2: x += 54
		var p := Vector2(x,167)
		var tam: int = tamanos[i]
		draw_string_outline(LETRA,p+Vector2(0,7),partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,16,Color("07122299"))
		draw_string_outline(LETRA,p+Vector2(0,4),partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,6,Color("794a27"))
		draw_string_outline(LETRA,p,partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,5,Color("142134"))
		draw_string(LETRA,p+Vector2(0,2),partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,ORO)
		draw_string(LETRA,p,partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,LUZ)
		x += medidas[i]
	var c := Vector2(size.x/2,209)
	_filete(c,32,ancho*0.36)
	_rombo(c,11,ORO)
	_rombo(c,6,AZUL)
	_rombo(c,3,LUZ)
	for k in [-1,1]: _rombo(c+Vector2(k*20,0),3.5,ORO)


func _draw() -> void:
	var c := size/2
	match motivo:
		"titulo":
			_titulo()
		"emblema":
			_filete(c,64,184)
			for k in [-1,1]:
				var d := Vector2(k,1)
				var trazos := PackedVector2Array()
				for p in [Vector2(0,-22),Vector2(13,-20),Vector2(36,-37),Vector2(32,-6),Vector2(38,6),Vector2(26,17),Vector2(18,27),Vector2(0,39)]:
					trazos.append(c+p*d)
				draw_polyline(trazos,ORO,3.6,true)
				draw_colored_polygon(PackedVector2Array([c+d*Vector2(12,-13),c+d*Vector2(30,-26),c+d*Vector2(23,-7)]),ORO)
				draw_colored_polygon(PackedVector2Array([c+d*Vector2(6,9),c+d*Vector2(25,-2),c+d*Vector2(17,10)]),LUZ)
				draw_polyline(PackedVector2Array([c+d*Vector2(0,23),c+d*Vector2(7,26),c+d*Vector2(13,23)]),ORO,2,true)
				_rombo(c+d*Vector2(51,0),3,ORO)
			_rombo(c+Vector2(0,-10),6,LUZ)
			draw_colored_polygon(PackedVector2Array([c+Vector2(-7,15),c+Vector2(7,15),c+Vector2(0,22)]),ORO)
		"izquierda","derecha","atras":
			var signo := 1.0 if motivo == "derecha" else -1.0
			var radio := 13.0 if size.x > 65 else 9.0
			var tono := LUZ if get_parent().is_hovered() else ORO
			var d := Vector2(signo*radio*0.70,0)
			draw_polyline(PackedVector2Array([c-d+Vector2(0,-radio),c+d,c-d+Vector2(0,radio)]),tono,3.4,true)
		"info":
			draw_circle(c,14,ORO,false,2,true)
			draw_line(c+Vector2(0,-1),c+Vector2(0,8),LUZ,3.0)
			draw_circle(c+Vector2(0,-6),1.8,LUZ,true,-1,true)
		"mas":
			draw_line(c+Vector2(-16,0),c+Vector2(16,0),ORO,3.2,true)
			draw_line(c+Vector2(0,-16),c+Vector2(0,16),ORO,3.2,true)
		"marca":
			_rombo(c,19,Color("a87740"))
			_rombo(c,16,LUZ)
			draw_polyline(PackedVector2Array([c+Vector2(-7,-1),c+Vector2(-2,5),c+Vector2(8,-6)]),AZUL,3,true)
		"macho":
			var centro := c + Vector2(-6,6)
			var punta := c + Vector2(20,-20)
			draw_circle(centro,14,Color.WHITE,false,4.5,true)
			draw_line(centro + Vector2(10,-10),punta,Color.WHITE,4.5,true)
			draw_polyline(PackedVector2Array([punta + Vector2.LEFT*15,punta,punta + Vector2.DOWN*15]),Color.WHITE,4.5,true)
		"hembra":
			draw_circle(c + Vector2.UP*8,14,Color.WHITE,false,4.5,true)
			draw_line(c + Vector2.DOWN*6,c + Vector2.DOWN*23,Color.WHITE,4.5,true)
			draw_line(c + Vector2(-10,15),c + Vector2(10,15),Color.WHITE,4.5,true)
		"gatos","perros":
			for k in [-1,1]:
				var d := Vector2(k,1)
				var a := Vector2(14,-16) if motivo == "gatos" else Vector2(20,-3)
				var contorno := PackedVector2Array()
				for v in [Vector2(0,-9),Vector2(6,-9),a,Vector2(13,3),Vector2(11,10),Vector2(0,15)]:
					contorno.append(c+v*d)
				draw_polyline(contorno,LUZ,2.3,true)
				draw_circle(c+Vector2(5*k,0),1.9,LUZ,true,-1,true)
			_rombo(c+Vector2(0,6),3,ORO)
		"separador":
			_filete(c,21,size.x*0.45)
			_rombo(c,7,ORO)
			_rombo(c,3,AZUL)
		"marco":
			_esquinas()
		"usuario":
			draw_circle(c+Vector2(0,-6),6.2,ORO,false,2.6,true)
			draw_arc(c+Vector2(0,14),11,PI,TAU,24,ORO,2.5,true)
		"candado":
			draw_arc(c+Vector2(0,-4),7,PI,TAU,24,ORO,2.7,true)
			draw_rect(Rect2(c+Vector2(-10,-4),Vector2(20,16)),ORO,false,2.5,true)
			draw_line(c+Vector2(0,1),c+Vector2(0,7),ORO,3)
		"ojo":
			var tono := LUZ if get_parent().is_hovered() else Color("9cb7c7")
			draw_arc(c+Vector2(0,8),17,PI+0.47,TAU-0.47,26,tono,2.5,true)
			draw_arc(c-Vector2(0,8),17,0.47,PI-0.47,26,tono,2.5,true)
			draw_circle(c,4.8,tono,true,-1,true)
			if get_parent().button_pressed:
				draw_line(c-Vector2(13,13),c+Vector2(13,13),tono,3,true)
		"lupa":
			draw_circle(c-Vector2(3,3),9,ORO,false,2.7,true)
			draw_line(c+Vector2(3,3),c+Vector2(13,13),ORO,3.5,true)
			draw_line(c+Vector2(-8,-3),c+Vector2(2,-3),LUZ,2)
			draw_line(c+Vector2(-3,-8),c+Vector2(-3,2),LUZ,2)
		"carta":
			draw_rect(Rect2(c-Vector2(14,10),Vector2(28,20)),ORO,false,2.5,true)
			draw_polyline(PackedVector2Array([c-Vector2(14,9),c+Vector2(0,2),c+Vector2(14,-9)]),ORO,2.5,true)
		"accion":
			for k in [-1,1]:
				var d := Vector2(k,0)
				var a := c+d*(c.x-32)
				_rombo(a,6,Color("80572a"))
				_rombo(a,3,LUZ)
				draw_line(a-d*10,a-d*52,Color("80572a99"),1.5,true)
