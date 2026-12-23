extends SceneTree
## godot --headless --path . --script pruebas/test_cuerpo.gd
## Las 30 animaciones con su duración, los eventos del manifest en su momento y en orden, los 22 huesos del V3 con sus ejes, y que cortar una animación
## por la mitad no deje nada a medias (la boca abierta, un ojo cerrado).
const Bastionte := preload("res://bastionte/bastionte.gd")
const EN_SU_LUGAR := ["Rig_Mandibula", "Rig_Oreja_1", "Rig_Oreja_-1", "Rig_Parpadeo_1", "Rig_Parpadeo_-1"]   # estos cambiaron de sitio con la cara nueva
var fallos := 0


func _initialize() -> void:
	call_deferred("_correr")


func _ok(v: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if v else "FALLA", que])
	if not v:
		fallos += 1


func _pasa(s: float) -> void:
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func _correr() -> void:
	var b := Bastionte.new()
	b.con_sonido = false
	b.se_entretiene = false
	root.add_child(b)
	await process_frame
	var lista: Array = JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json")).clips
	var mal := []
	for c in lista:
		if not b.anim.has_animation(c.nombre) or absf(b.anim.get_animation(c.nombre).length - float(c.duracion)) > 0.026:
			mal.append(c.nombre)
	_ok(mal.is_empty() and lista.size() == 30 and b.anim.get_animation_list().size() == 32, "las 30 animaciones del V3 con su duración, y las dos cornadas nuevas %s" % [mal])
	var huesos: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://pruebas/huesos_v3.json"))
	mal = []
	for n in huesos:
		var i: int = b.esqueleto.find_bone(n)
		if i < 0:
			mal.append(n)
			continue
		var g: Transform3D = b.esqueleto.get_bone_global_rest(i)
		var q: Array = huesos[n].giro
		var p: Array = huesos[n].lugar
		if g.basis.get_rotation_quaternion().angle_to(Quaternion(q[0], q[1], q[2], q[3])) > 0.01 or (not n in EN_SU_LUGAR and g.origin.distance_to(Vector3(p[0], p[1], p[2])) > 0.005):
			mal.append(n)
	_ok(mal.is_empty(), "los %d huesos del V3 siguen ahí, con los ejes de siempre %s" % [huesos.size(), mal])
	var salio := []
	b.evento.connect(func(_c: StringName, que: StringName) -> void: salio.append([str(que), b._t]))
	b.vuelve = false
	mal = []
	var tarde := 0.0
	for c in lista:
		salio.clear()
		b.anima(StringName(c.nombre), 0.0)
		await _pasa(float(c.duracion) - 0.02)
		for k in c.eventos.size():
			if k >= salio.size() or salio[k][0] != c.eventos[k].tipo:
				mal.append("%s/%s" % [c.nombre, c.eventos[k].tipo])
			else:
				tarde = maxf(tarde, float(salio[k][1]) - float(c.eventos[k].tiempo))
	_ok(mal.is_empty(), "todos los eventos del manifest salen, y en orden %s" % [mal])
	print("         el que más se atrasa sale %.3f s después (depende de los cuadros por segundo)" % tarde)
	# cortar cualquiera por la mitad y volver a la espera: la cara tiene que quedar como si nada
	var ojos := ["Rig_Mandibula", "Lengua", "Parpado_R", "Parpado_L", "Ceja_R", "Ceja_L"]
	b.anima(&"idle", 0.0)
	b.anim.seek(0.0, true)
	var sano := {}
	for h in ojos:
		sano[h] = b.esqueleto.get_bone_pose(b.esqueleto.find_bone(h))
	mal = []
	for c in lista:
		b.anim.play(c.nombre)
		b.anim.seek(float(c.duracion) * 0.5, true)
		b.anim.play("idle")
		b.anim.seek(0.0, true)
		for h in ojos:
			var x: Transform3D = b.esqueleto.get_bone_pose(b.esqueleto.find_bone(h))
			if x.basis.get_rotation_quaternion().angle_to(sano[h].basis.get_rotation_quaternion()) > 0.01 or x.origin.distance_to(sano[h].origin) > 0.002:
				mal.append("%s/%s" % [c.nombre, h])
	_ok(mal.is_empty(), "cortada en la mitad, ninguna deja la cara a medias %s" % [mal])
	b.fx.stop_stun()
	await _pasa(2.0)
	_ok(b.fx.active_effect_count() == 0, "no queda ningún efecto dando vueltas")
	print("fallos: ", fallos)
	b.free()
	quit(fallos)
