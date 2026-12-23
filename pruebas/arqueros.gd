extends "res://pruebas/astarco.gd"
## Los diseños nuevos del arquero, parados en el mundo del juego, para elegir. Todavía sin animación.
##   MODELO=/ruta.glb FOTOS=/carpeta "TOMAS=giro:altura:dist:y:fov:x:dueño(0, 1 o dónde: x/z)[:z de la mira],..." graba_godot.py fotos pruebas/arqueros.tscn 1200x900 MUNDO=1

const PIEL_N := preload("res://juego3d/mascotas/arquero/piel_arquero.gdshader")
const PELO_N := preload("res://juego3d/mascotas/zarpamiel/pelo.png")


func _id() -> String: return "arqueros"


func _estatua(ruta: String, donde: Vector3, hacia := 90.0, talla := 1.0) -> Node3D:
	var doc := GLTFDocument.new()
	var est := GLTFState.new()
	doc.append_from_file(ruta, est)
	var n: Node3D = doc.generate_scene(est)
	arena.add_child(n)
	var m := ShaderMaterial.new()
	m.shader = PIEL_N
	m.set_shader_parameter("pelo", PELO_N)
	for q in n.find_children("*", "MeshInstance3D", true, false):
		q.material_override = m
		q.custom_aabb = AABB(Vector3(-3, -1, -3), Vector3(6, 6, 6))
	n.global_position = _piso(donde)
	n.rotation.y = deg_to_rad(hacia)
	n.scale = Vector3.ONE * talla
	return n


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	sigue = false
	ast.visible = false
	_poner([-40, 0, 90], [-30, 0, 90], [])
	var n := _estatua(OS.get_environment("MODELO"), centro, 90.0)
	var k := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var con := q.size() > 6 and q[6] != "0"
		var lado := Vector3(-1.35, 0, -0.55)
		if con and "/" in q[6]: lado = Vector3(float(q[6].get_slice("/", 0)), 0, float(q[6].get_slice("/", 1)))
		actor.colocar(_piso(centro + (lado if con else Vector3(-40, 0, 0))))
		actor._angulo = deg_to_rad(84)
		actor.modelo.rotation.y = actor._angulo
		for i in 6: await get_tree().process_frame
		cam.fov = float(q[4]) if q.size() > 4 else 40.0
		_mirar(centro + Vector3(float(q[5]) if q.size() > 5 else 0.0, float(q[3]), float(q[7]) if q.size() > 7 else 0.0), deg_to_rad(float(q[0])), deg_to_rad(float(q[1])), float(q[2]))
		await ultimo.listo
		await _sacar("%s/f_%03d.png" % [carpeta, k])
		k += 1
	n.queue_free()
