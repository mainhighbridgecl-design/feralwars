extends Node
const Sync := preload("res://juego3d/red/sincronia.gd")
var carpeta := OS.get_environment("CAPTURA")

func _ready() -> void:
	Red.usuario_id = "1"
	var principal := Node3D.new()
	add_child(principal)
	var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
	principal.add_child(jugador)
	jugador.set_physics_process(false)
	jugador.position = Vector3(190,23,-6)
	var sync := Sync.new()
	sync.jugador = jugador
	sync.mundo = Node3D.new()
	principal.add_child(sync.mundo)
	sync.hud = preload("res://juego/hud/hud.tscn").instantiate()
	principal.add_child(sync.hud)
	sync.hud.hide()
	principal.add_child(sync)
	for reino in ["gatos","perros"]:
		var raza := "gato_maine_coon" if reino=="gatos" else "perro_rottweiler"
		var lista := []
		for i in 4:
			lista.append({"nombre":["Nicolás","Luna","Atlas","Kira"][i],"id":str(i+1),
				"raza":raza,"x":[0,-2,2,4][i],"z":[9,6,5,4][i],"a":PI if i==0 else 0.1,"m":false,"eq":[{"armadura":"legendario","casco":"legendario","zapatos":"legendario","pantalones":"legendario"},{},{"armadura":"legendario"},{"casco":"legendario"}][i]})
		var d := {"op":"sala","nombre":"Guardianes del Alba","bando":reino,"grado":10,
			"blason":"1-1" if reino=="gatos" else "2-2","lista":lista}
		Red.sede.emit(d)
		assert(principal.process_mode==Node.PROCESS_MODE_DISABLED and sync.visita.can_process())
		var v = sync.visita
		await get_tree().physics_frame
		await get_tree().physics_frame
		assert(v.actores.size()==4 and v.reloj>0)
		assert(v.actores["1"].cuadros[0].get_child_count()>0 or v.actores["1"].cuadros[0].has_meta("vivo"))
		var pulsar := InputEventScreenTouch.new()
		pulsar.position = v.base.get_global_rect().get_center()-Vector2(0,58)
		pulsar.pressed = true
		get_viewport().push_input(pulsar,true)
		assert(v.joystick.y < -0.1)
		pulsar.pressed = false
		get_viewport().push_input(pulsar,true)
		assert(v.joystick==Vector2.ZERO)
		lista[0].z = 8.2
		lista[0].m = true
		Red.sede.emit({"op":"paso","lista":lista})
		for i in 5:
			await get_tree().physics_frame
		assert(v.actores["1"].n.position.z<8.7)
		Red.chat_msg.emit({"canal":"gremio","nombre":"Luna","texto":"¡Nos juntamos en la plaza!"})
		if carpeta!="":
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(carpeta+"/Visita-"+reino+".png")
		lista.pop_back()
		Red.sede.emit(d)
		assert(v.actores.size()==3)
		if reino=="gatos":
			Red.sede.emit({"op":"salida","aviso":""})
		else:
			Red.desconectado.emit()
		await get_tree().process_frame
		assert(sync.visita==null and principal.can_process() and jugador.position==Vector3(190,23,-6))
		print("OK acceso, paseo, salida y retorno ",reino)
	get_tree().quit()
