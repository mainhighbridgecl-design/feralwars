extends Node3D
## Escena aislada. Ejecutar con --fixed-fps 60 para mantener idéntica la simulación.
const COLORES := [Color("ff9d47"),Color("ffd579"),Color("fff6e0")]
const Sala := preload("res://juego3d/astra/caverna.gd")
func _ready() -> void:
	var cam := Camera3D.new()
	add_child(cam)
	cam.position = Vector3(0,4,12)
	cam.look_at(Vector3.ZERO)
	var puertas: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json")).puertas
	var salas := []
	for i in 22:
		var s := Sala.new()
		add_child(s)
		var inicio := Time.get_ticks_usec()
		s.construir(puertas[i%7],1+i%3)
		if i>0:
			salas.append(Time.get_ticks_usec()-inicio)
		s.free()
	salas.sort()
	print("Salas mediana us ",salas[10])
	await get_tree().process_frame
	print("MUESTRA [pasada, creación us, memoria estática adicional B, nodos, dibujos, mediana us, p95 us, azar]")
	for pasada in 4:
		var raiz := Node3D.new()
		add_child(raiz)
		seed(781)
		var mem := OS.get_static_memory_usage()
		var inicio := Time.get_ticks_usec()
		for i in 8:
			var pos := Vector3((i%4-1.5)*2.8,0,(i/4-0.5)*3.2)
			Kit.estallido(raiz,pos,COLORES,64,3,1.2,0.11,4)
			Kit.anillo(raiz,pos,0.2,1.5,COLORES,1.1,32,0.12,1,0.18,0.33)
			Kit.nube(raiz,pos,0.85,[Color("68b3fc")],1.1,0.7,24,0.19)
		var carga := Time.get_ticks_usec()-inicio
		var memoria := OS.get_static_memory_usage()-mem
		var nodos := raiz.find_children("*","Node",true,false).size()
		var azar := randf()
		var muestras := []
		var llamadas := 0
		for k in 30:
			var previo := Time.get_ticks_usec()
			await get_tree().process_frame
			if k>=5:
				muestras.append(Time.get_ticks_usec()-previo)
			if k==15:
				assert(_visibles(raiz)==960 and nodos==48)
				llamadas = RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
				if pasada==1 and OS.get_environment("CAPTURA")!="":
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png(OS.get_environment("CAPTURA"))
		muestras.sort()
		print("MUESTRA ",[pasada,carga,memoria,nodos,llamadas,muestras[12],muestras[23],azar])
		raiz.free()
		await get_tree().process_frame
	_comprobar_emisor()
	print("OK crecimiento, transparencia, compactación y reutilización")
	get_tree().quit()


func _visibles(raiz: Node) -> int:
	var total := 0
	for lote in raiz.find_children("*","MultiMeshInstance3D",true,false):
		total += lote.multimesh.visible_instance_count
	return total


func _comprobar_emisor() -> void:
	var p := Kit.particulas(self,Vector3.ZERO)
	p.set_process(false)
	p.reserva = 2
	p.mantener = true
	for i in 19:
		var color := Color(1,0.5,0.2,0.5 if i%2 else 1.0)
		p.agregar(Vector3.RIGHT*i,Vector3.UP,color,0.1,0.8 if i%3 else 0.1)
	assert(p.get_child_count()==2 and _visibles(p)==19)
	p._process(0.2)
	assert(_visibles(p)==12)
	for lote in p.get_children():
		for it in lote.datos:
			assert(is_equal_approx(it[1].y,0.2) and int(it[1].x)%3!=0)
	p._process(1.0)
	assert(_visibles(p)==0 and not p.is_queued_for_deletion())
	p.agregar(Vector3.ZERO,Vector3.UP,Color.WHITE,0.1,0.1)
	assert(_visibles(p)==1 and p.get_child_count()==2)
	p.mantener = false
	p._process(0.2)
	assert(p.is_queued_for_deletion())
