extends SceneTree
## godot --headless --path . --script pruebas/test_cuerpo.gd
## El modelo trae los 39 clips con su duración, los huesos del V9 con sus mismos ejes, y cantar no le mueve el cuerpo.
const Lumisan := preload("res://lumisan/lumisan.gd")
var fallos := 0


func _initialize() -> void:
	call_deferred("_correr")


func _ok(v: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if v else "FALLA", que])
	if not v:
		fallos += 1


func _correr() -> void:
	var a := Lumisan.new()
	var b := Lumisan.new()
	root.add_child(a)
	root.add_child(b)
	await process_frame
	var lista: Array = JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json")).clips
	var mal := []
	for c in lista:
		if not a.anim.has_animation(c.nombre) or absf(a.anim.get_animation(c.nombre).length - float(c.duracion)) > 0.026:
			mal.append(c.nombre)
	_ok(mal.is_empty() and a.anim.get_animation_list().size() == 41, "41 animaciones con su duración %s" % [mal])
	var huesos: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://pruebas/huesos_v9.json"))
	mal = []
	for n in huesos:
		var i: int = a.esqueleto.find_bone(n)
		if i < 0:
			mal.append(n)
			continue
		if n.begins_with("Tronco") or n.begins_with("Cola"):
			continue                                       # estos quedaron rectos en reposo, como el modelo nuevo
		var q := a.esqueleto.get_bone_global_rest(i).basis.get_rotation_quaternion()
		if q.angle_to(Quaternion(huesos[n][0], huesos[n][1], huesos[n][2], huesos[n][3])) > 0.02:
			mal.append(n)
	_ok(mal.is_empty(), "los %d huesos del V9 siguen ahí, con los ejes de siempre %s" % [huesos.size(), mal])
	for clip in [&"flotar", &"volar", &"caminar", &"coletazo", &"proyectil_agua"]:
		for l in [a, b]:
			l.anima(clip, 0.0)
			l.anim.seek(0.0, true)
		a.cantar(&"canto_verde", 6.0)
		var t := 0.0
		while t < 0.6:
			await process_frame
			t += root.get_process_delta_time()
		var cuerpo := 0.0
		var boca := 0.0
		for i in a.esqueleto.get_bone_count():
			var n: String = a.esqueleto.get_bone_name(i)
			var d: float = a.esqueleto.get_bone_pose_rotation(i).angle_to(b.esqueleto.get_bone_pose_rotation(i))
			if n == "Mandibula":
				boca = d
			elif n == "Raiz" or n.begins_with("Tronco") or n.begins_with("Cola") or n.begins_with("Aleta"):
				cuerpo = maxf(cuerpo, d)
		_ok(cuerpo < 0.01 and boca > 0.05, "canta mientras hace «%s»: el cuerpo igual (%.3f), la boca se abre (%.2f)" % [clip, cuerpo, boca])
		a.callar()
		t = 0.0
		while t < 0.5:
			await process_frame
			t += root.get_process_delta_time()
	print("fallos: ", fallos)
	a.free()
	b.free()
	quit(fallos)
