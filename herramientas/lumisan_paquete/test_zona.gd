extends SceneTree
## godot --headless --path . --script pruebas/test_zona.gd        (antes, una vez: godot --headless --path . --import)
## La zona mide lo que se le pide, sigue a la mascota, no pasa los límites y no deja nada en el mundo.
const FX := preload("res://efectos/lumisan_song_vfx.gd")
var fallos := 0


func _initialize() -> void:
	call_deferred("_correr")


func _ok(v: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if v else "FALLA", que])
	if not v:
		fallos += 1


## El radio de verdad de lo que se dibuja: la malla mide 1 y el sombreador la estira por `radio`.
func _mide(n: MeshInstance3D) -> float:
	var lejos := 0.0
	for v: Vector3 in n.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		lejos = maxf(lejos, Vector2(v.x, v.z).length())
	return lejos * float((n.material_override as ShaderMaterial).get_shader_parameter("radio"))


func _pasa(fx: Node, s: float) -> void:
	for i in ceili(s / 0.05):
		fx._process(0.05)
	await process_frame
	await process_frame


func _correr() -> void:
	var fx := FX.new()
	root.add_child(fx)
	var pet := Node3D.new()
	root.add_child(pet)
	await process_frame
	_ok(not fx.start_song(&"otro", pet) and not fx.start_song(&"canto_azul", pet, -1.0, 6.0) and not fx.start_song(&"canto_azul", pet, 4.0, 0.0), "rechaza un canto, un radio o una duración que no existen")
	for canto in FX.SONGS:
		for r in [4.0, 1.65, 7.5]:
			_ok(fx.start_song(canto, pet, r, 6.0) and fx.active_song() == canto and is_equal_approx(fx.requested_radius(), r), "%s empieza con radio %.2f" % [canto, r])
			await process_frame
			var zona: Node3D = fx._zona
			_ok(absf(_mide(zona.get_node("Suelo")) - r) < 0.0001 and absf(_mide(zona.get_node("Borde")) - r) < 0.0001, "el suelo y el borde miden justo %.2f" % r)
			pet.position += Vector3(1.3, 0, -0.8)
			pet.rotation = Vector3(0.7, 0.9, -0.4)
			pet.scale = Vector3(1.6, 0.7, 1.3)
			fx._process(0.16)
			_ok(zona.global_position.distance_to(pet.global_position + Vector3.UP * fx.ground_offset) < 0.0001 and zona.global_basis.is_equal_approx(Basis.IDENTITY), "sigue a la mascota sin girar ni estirarse con ella")
			for i in 30:
				fx.pulse_at(Vector3(float(i), 0, 0))
			_ok(fx.active_pulse_count() <= fx.max_pulses, "no pasa de %d pulsos a la vez" % fx.max_pulses)
			await _pasa(fx, 1.6)
			_ok(fx.active_pulse_count() == 0, "los pulsos se limpian solos")
	var a := Node3D.new()
	var b := Node3D.new()
	root.add_child(a)
	root.add_child(b)
	fx.start_song(&"canto_verde", pet, 4.0, 1.0)
	fx.set_recipients([a, b])
	_ok(fx._pies.size() == 2, "marca los pies de los que están adentro")
	fx.set_recipients([a])
	_ok(fx._pies.size() == 1, "y la apaga al que sale")
	b.queue_free()
	fx.start_song(&"canto_azul", pet, 4.0, 1.0)
	_ok(fx.active_song() == &"canto_azul", "un canto reemplaza al otro")
	await _pasa(fx, 0.7)
	_ok(fx._idas.is_empty(), "la zona del anterior ya se fue")
	await _pasa(fx, 1.9)
	_ok(fx.active_song().is_empty() and fx.get_child_count() == 0, "al terminar se va sola (en %.2f s) y no queda nada" % fx.CIERRA)
	fx.start_song(&"canto_morado", pet)
	pet.queue_free()
	await process_frame
	await _pasa(fx, 0.9)
	_ok(fx.active_song().is_empty() and fx.get_child_count() == 0, "si la mascota desaparece, la zona también")
	print("fallos: ", fallos)
	fx.free()
	quit(fallos)
