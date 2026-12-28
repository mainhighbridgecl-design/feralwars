extends Control
## Adornos vectoriales. No interceptan clics ni cambian el tamaño de los controles.
const ORO := Color("edc47c")
const LUZ := Color("fff1bb")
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
		draw_string_outline(LETRA,p+Vector2(0,4),partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,6,Color("643724"))
		draw_string_outline(LETRA,p,partes[i],HORIZONTAL_ALIGNMENT_LEFT,-1,tam,5,Color("311f1e"))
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
		"panel","cuenta":
			_esquinas()
			if motivo == "cuenta":
				c.y = 0
				_filete(c,53,157)
				_rombo(c,49,Color("4b3524"))
				_rombo(c,47,ORO)
				_rombo(c,44,AZUL)
				_rombo(c,40,Color("987246"))
				_rombo(c,38,Color("173242"))
				draw_circle(c+Vector2(0,3),7.5,ORO,true,-1,true)
				for k in [-1,1]:
					draw_circle(c+Vector2(k*6,8),6,ORO,true,-1,true)
					draw_circle(c+Vector2(k*5,-10),4.2,LUZ,true,-1,true)
					draw_circle(c+Vector2(k*14,-3),3.7,LUZ,true,-1,true)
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
