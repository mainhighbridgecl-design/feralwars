extends Node
const HUD := preload("res://juego/hud/hud.tscn")
const Controles := preload("res://juego/hud/hud.gd")
const Calidad := preload("res://juego3d/ambiente/calidad_auto.gd")
const Clima := preload("res://juego3d/astra/clima.gd")

func _ready() -> void:
	Controles.forzar_botones_celular = true
	var pantalla := SubViewport.new()
	add_child(pantalla)
	var hud := HUD.instantiate()
	pantalla.add_child(hud)
	var toques := []
	hud.ataque.connect(func(): toques.append("ataque"))
	hud.saltar.connect(func(): toques.append("salto"))
	for tam in [Vector2i(1280,720),Vector2i(2340,1080),Vector2i(2400,1080),Vector2i(2048,1536)]:
		var escala := minf(tam.x/1920.0,tam.y/1080.0)
		pantalla.size = tam
		pantalla.size_2d_override = Vector2i((Vector2(tam)/escala).round())
		pantalla.size_2d_override_stretch = true
		await get_tree().process_frame
		await get_tree().process_frame
		var limites := Rect2(Vector2.ZERO,Vector2(pantalla.size_2d_override))
		var anteriores: Array[Rect2] = []
		for b in [hud.joystick,hud.boton_ataque,hud.get_node("Raiz/Saltar"),hud.boton_montura,hud.get_node("Raiz/GirarIzquierda"),hud.get_node("Raiz/GirarDerecha")]:
			var r: Rect2 = b.get_global_rect()
			assert(b.visible and limites.encloses(r) and r.has_area(),str(b.name,r))
			for otro in anteriores:
				assert(not otro.has_point(r.get_center()) and not r.has_point(otro.get_center()))
			anteriores.append(r)
		toques.clear()
		for pulsado in [true,false]:
			for i in [1,2]:
				var e := InputEventScreenTouch.new()
				e.index = i
				e.pressed = pulsado
				e.position = anteriores[i].get_center()
				pantalla.push_input(e,true)
		assert(toques==["ataque","salto"])
		print("HUD táctil ",tam," área lógica ",limites.size)
	var clima := Clima.new()
	add_child(clima)
	clima.set_process(false)
	var cal := Calidad.new()
	cal.mostrar_fps = false
	pantalla.add_child(cal)
	cal.set_process(false)
	var previo := Engine.max_fps
	for tope in [30,60]:
		Engine.max_fps = tope
		cal._aplicar(1)
		cal._process(1.5)
		for i in 4*tope:
			cal._process(1.0/tope)
		assert(cal.nivel==1)
		cal._aplicar(1)
		var cuadros := 0
		while cal.nivel==1 and cuadros<80:
			cal._process(1.0/25.0)
			cuadros += 1
		assert(cal.nivel==2 and cuadros==23)
		print("25 FPS: bajó en ",cuadros," cuadros")
		for i in 12*tope:
			cal._process(1.0/tope)
		for i in 4*29:
			cal._process(1.0/29.0)
		for i in 4*tope:
			cal._process(1.0/tope)
		assert(cal.nivel==2)
		cal._aplicar(0)
		for i in 240:
			cal._process(1.0/20.0)
		assert(cal.nivel == 3 and clima.lluvia.amount == 54 and clima.nieve.amount == 32)
		assert(is_equal_approx(pantalla.scaling_3d_scale,0.85))
		for i in 65*tope:
			cal._process(1.0/tope)
		assert(cal.nivel == 0 and clima.lluvia.amount == 320 and clima.nieve.amount == 175)
		assert(is_equal_approx(pantalla.scaling_3d_scale,1.0))
	Engine.max_fps = previo
	print("MOVIL OK · tiempos de cuadro simulados")
	get_tree().quit()
