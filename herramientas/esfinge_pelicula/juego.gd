extends "res://herramientas/maine_coon_pelicula/peli.gd"
## Lo mismo que la película del Maine Coon (peli.gd: el juego entero, sin servidor, con un guion en ESCENA), y además:
##   ["lanza", hechizo]  aprieta el botón de esa habilidad de verdad, con su carga y lo que cueste ("hab" la suelta sin cargarla)
##   ["visita", nodo, x, z]  lo lleva al lado de ese nodo del mundo ("Historia_sabio"), corrido x y z bloques
##   SOLO=1              dibuja solamente las MUESTRAS: así se revisa un guion entero en segundos

func _ready() -> void:
	if OS.get_environment("SOLO") != "":
		RenderingServer.render_loop_enabled = false
	super()


func _foto(m: float) -> void:
	if OS.get_environment("SOLO") == "":
		await super(m)
		return
	RenderingServer.force_draw(false)
	get_viewport().get_texture().get_image().save_jpg("%s/%s_%05.2f.jpg" % [carpeta, g.get("nombre", "x"), m], 0.93)


func _haz(c: Array) -> void:
	if str(c[1]) == "visita":
		var n: Node3D = w.find_child(str(c[2]), true, false)
		if n != null:
			var p := n.global_position + Vector3(float(c[3]), 0, float(c[4]))
			j.colocar(w.mundo.centro_celda(Vector2i(floori(p.x), floori(p.z))))
			foco_v = j.global_position
			print("visita ", n.global_position)
		return
	if str(c[1]) != "lanza":
		super(c)
		return
	var id := pre + str(c[2])
	Red.progreso.rangos[id] = maxi(1, int(Red.progreso.rangos.get(id, 0)))
	Red.progreso.activas[0] = id
	j.lanzador.mana = j.lanzador.mana_max()
	j.lanzador.enfriamientos.clear()
	if not j.lanzador.lanzar_slot(0):
		print("no pudo lanzar ", id)
