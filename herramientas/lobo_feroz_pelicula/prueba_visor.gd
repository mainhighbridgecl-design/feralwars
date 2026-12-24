extends SceneTree
func _init() -> void: correr.call_deferred()
func correr() -> void:
	var v = load("res://Visor.tscn").instantiate(); root.add_child(v)
	await process_frame
	await process_frame
	var a := OS.get_cmdline_user_args(); var sal: String = a[0]; var n := 0
	if a[1] == "combate":
		RenderingServer.render_loop_enabled = false
		v.combate(); var ult := ""; var t := 0.0
		for i in 2200:
			await process_frame
			t += 1.0 / 30.0
			if v.sonando != ult: ult = v.sonando; print("COMBATE %6.2f %s  cadena %d  lobo %s  leñador %s" % [t, ult, v.cadena, v.lobo.position.snapped(Vector3.ONE * 0.01), v.lena.visible])
			if v.cadena < 0 and i > 100: break
		print("LISTO"); quit(); return
	RenderingServer.render_loop_enabled = false
	for q in a[1].split(","):
		var p := q.split(":"); var t := float(p[1])
		if p[0] != "": v.elegir(v.ACCIONES.find(p[0])); n = 0
		while n < int(round(t * 30)): await process_frame; n += 1
		RenderingServer.render_loop_enabled = true
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		n += 2
		root.get_texture().get_image().save_jpg("%s/%s_%.2f.jpg" % [sal, v.sonando, t], 0.92); RenderingServer.render_loop_enabled = false
	print("LISTO"); quit()
