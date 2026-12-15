extends Node3D

const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const Ciclo = preload("res://juego3d/ambiente/ciclo_dia_noche.gd")

func _ready() -> void:
	var ruta := OS.get_environment("CAPTURA")
	if ruta.is_empty():
		_verificar()
		get_tree().quit()
		return
	var estado := preload("res://juego3d/escenas/principal3d.tscn").get_state()
	var ciclo := Ciclo.new()
	ciclo.sol = DirectionalLight3D.new()
	ciclo.ambiente = WorldEnvironment.new()
	for i in estado.get_node_count():
		if estado.get_node_name(i) not in [&"Sol",&"Ambiente"]:
			continue
		var nodo: Node = ciclo.sol if estado.get_node_name(i)==&"Sol" else ciclo.ambiente
		for j in estado.get_node_property_count(i):
			nodo.set(estado.get_node_property_name(i,j),estado.get_node_property_value(i,j))
		add_child(nodo)
	add_child(ciclo)
	ciclo.set_process(false)
	var cam := Camera3D.new()
	cam.fov = 49
	add_child(cam)
	var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
	add_child(jugador)
	jugador.set_physics_process(false)
	ciclo.sol.shadow_enabled = false
	for c in [Vector2i(2278,415),Vector2i(254,477),Vector2i(249,429),Vector2i(463,392),Vector2i(160,376),Vector2i.ZERO]:
		var mundo := Mundo.new()
		add_child(mundo)
		if c==Vector2i.ZERO:
			var sede: Vector3i = mundo._sedes.gatos
			c = Vector2i(sede.x,sede.z)
		mundo.preparar(c)
		mundo.set_process(false)
		while not mundo._pendientes.is_empty():
			mundo._armar_trozo(mundo._pendientes.pop_front())
		ciclo._fase_fija = 0.24
		ciclo.region("","",mundo.zonas[mundo.zona_en(c)].bando)
		for i in 24:
			ciclo._actualizar()
		var centro := Vector3(c.x+0.5,mundo.superficie(c),c.y+0.5)
		jugador.mundo = mundo
		jugador.poner_raza("gato_maine_coon" if c.x<1000 else "perro_rottweiler")
		jugador.colocar(centro)
		mundo.objetivo = jugador
		mundo._process(0)
		cam.position = centro+Vector3(3.1,4.8,6.0)
		cam.look_at(centro+Vector3(-1,0.55,-1))
		cam.make_current()
		print(c, " piezas ",mundo._sombras.usados)
		for activo in [false,true]:
			for lote in mundo.find_children("*","MultiMeshInstance3D",true,false):
				if lote is Mundo.Contacto:
					lote.visible = activo
			await RenderingServer.frame_post_draw
			var foto := get_viewport().get_texture().get_image()
			var nombre := "Contacto"+str(c.x)+("Con" if activo else "Antes")+".png"
			foto.save_png(ruta.path_join(nombre))
		mundo.free()
	jugador.free()
	get_tree().quit()

func _verificar() -> void:
	var lote := Mundo.Contacto.new()
	add_child(lote)
	var suelo := {Vector2i.ZERO:3, Vector2i.RIGHT:3, Vector2i.DOWN:2}
	lote.iniciar(4)
	lote.actor(Vector3(3,3,2.9),1.1,suelo)
	assert(lote.usados==2)
	lote.iniciar(4)
	lote.actor(Vector3(1,5,1),1.1,suelo)
	assert(lote.usados==0)
	lote.actor(Vector3(-1,0,1),1.1,suelo)
	assert(lote.usados==0)
	print("OK CONTACTO · bordes, salto y terreno ausente")
	# La posición relativa evita perder precisión en la mitad oriental del mapa.
	lote.iniciar(4)
	lote.actor(Vector3(2278.5,3,415.5),1.1,{Vector2i(759,138):3})
	assert(lote.usados==1)
	var datos := lote.multimesh.get_instance_custom_data(0)
	assert(is_zero_approx(datos.r) and is_zero_approx(datos.g))
