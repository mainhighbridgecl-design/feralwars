extends "res://pruebas/astarco.gd"
## Los diseños nuevos del arquero, parados en el mundo del juego, para elegir. Todavía sin animación.
##   MODELO=/ruta.glb FOTOS=/carpeta "TOMAS=giro:altura:dist:y:fov:x:dueño(0, 1 o dónde: x/z):z de la mira:clip@segundo,..." graba_godot.py fotos pruebas/arqueros.tscn 1200x900 MUNDO=1

const PIEL_N := preload("res://juego3d/mascotas/arquero/piel_arquero.gdshader")
const PELO_N := preload("res://juego3d/mascotas/zarpamiel/pelo.png")


func _id() -> String: return "arqueros"


## rutas: "a.glb" o varias piezas juntas: "ciervo.glb@0/0/0@0@1;garza.glb@x/y/z@giro@talla". Cada una en su lugar respecto del grupo.
func _estatua(rutas: String, donde: Vector3, hacia := 90.0, talla := 1.0) -> Node3D:
	var g := Node3D.new()
	arena.add_child(g)
	g.global_position = _piso(donde)
	g.rotation.y = deg_to_rad(hacia)
	g.scale = Vector3.ONE * talla
	for r in rutas.split(";", false):
		var q := r.split("@")
		var doc := GLTFDocument.new()
		var est := GLTFState.new()
		doc.append_from_file(q[0], est)
		var n: Node3D = doc.generate_scene(est)
		g.add_child(n)
		if q.size() > 1:
			var p := q[1].split("/")
			n.position = Vector3(float(p[0]), float(p[1]), float(p[2]))
		if q.size() > 2: n.rotation.y = deg_to_rad(float(q[2]))
		if q.size() > 3: n.scale = Vector3.ONE * float(q[3])
		var m := ShaderMaterial.new()
		m.shader = PIEL_N
		m.set_shader_parameter("pelo", PELO_N)
		for x in n.find_children("*", "MeshInstance3D", true, false):
			x.material_override = m
			x.custom_aabb = AABB(Vector3(-3, -1, -3), Vector3(6, 6, 6))
			if n.find_child("PielBaja", true, false): x.visible = ("Baja" in x.name) == (OS.get_environment("MALLA") == "baja")          # MALLA=baja muestra la liviana, la de los celulares
	return g


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	ast.visible = false
	_poner([-40, 0, 90], [-30, 0, 90], [])
	var ta := OS.get_environment("TALLA")
	var n := _estatua(OS.get_environment("MODELO"), centro, 90.0, float(ta) if ta != "" else 1.0)
	var k := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var con := q.size() > 6 and q[6] != "0"
		var lado := Vector3(-1.35, 0, -0.55)
		if con and "/" in q[6]: lado = Vector3(float(q[6].get_slice("/", 0)), 0, float(q[6].get_slice("/", 1)))
		actor.colocar(_piso(centro + (lado if con else Vector3(-40, 0, 0))))
		if q.size() > 8 and "@" in q[8]:
			for ap in n.find_children("*", "AnimationPlayer", true, false):
				ap.play(q[8].get_slice("@", 0))
				ap.seek(float(q[8].get_slice("@", 1)), true)
				ap.pause()
		actor._angulo = deg_to_rad(84)
		actor.modelo.rotation.y = actor._angulo
		for i in 6: await get_tree().process_frame
		cam.fov = float(q[4]) if q.size() > 4 else 40.0
		_mirar(centro + Vector3(float(q[5]) if q.size() > 5 else 0.0, float(q[3]), float(q[7]) if q.size() > 7 else 0.0), deg_to_rad(float(q[0])), deg_to_rad(float(q[1])), float(q[2]))
		await ultimo.listo
		await _sacar("%s/f_%03d.png" % [carpeta, k])
		k += 1
	n.queue_free()
