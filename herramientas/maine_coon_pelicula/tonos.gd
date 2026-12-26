extends Node3D
## Fotos de un personaje jugable con la luz del juego, una por celda en una sola hoja. PLAN = json: {columnas, celda: [w, h], sin_fondo: true, fotos: [{t: [pelaje, raya, dibujo, ojo], g: grados,
## clip, s, ropa: {}, cam: [alto, dist, mira], lado, raza, sexo, nivel}]}, SALIDA = png. modelo = carpeta con otro modelo.glb y su datos.json: para comparar con el de antes.
const Razas := preload("res://juego3d/jugador/razas.gd")

func _ready() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("PLAN")))
	var esc: PackedScene = load("res://juego3d/escenas/principal3d.tscn")
	var est := esc.get_state()
	var amb: Environment
	for i in est.get_node_count():
		if String(est.get_node_name(i)) == "Ambiente":
			for k in est.get_node_property_count(i):
				if est.get_node_property_name(i, k) == "environment":
					amb = est.get_node_property_value(i, k)
	amb = amb.duplicate()
	amb.fog_enabled = false
	var celda := Vector2i(int(plan["celda"][0]), int(plan["celda"][1]))
	var fotos: Array = plan["fotos"]
	var cols := int(plan["columnas"])
	var filas := ceili(float(fotos.size()) / cols)
	var solo: bool = plan.get("sin_fondo", false)
	var hoja := Image.create(celda.x * cols, celda.y * filas, false, Image.FORMAT_RGBA8 if solo else Image.FORMAT_RGB8)
	if solo:                                                # la luz del cielo queda; el cielo y el pasto no
		amb.background_mode = Environment.BG_COLOR
		amb.background_color = Color(0, 0, 0, 0)
		amb.glow_enabled = false
	var vp := SubViewport.new()
	vp.size = celda
	vp.own_world_3d = true
	vp.transparent_bg = solo
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	we.environment = amb
	vp.add_child(we)
	var sol := DirectionalLight3D.new()
	sol.light_color = Color(1, 0.88, 0.75)
	sol.light_energy = 0.77
	sol.shadow_enabled = true
	sol.rotation_degrees = Vector3(-46, -38, 0)
	vp.add_child(sol)
	var piso := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(40, 40)
	piso.mesh = pm
	var mm := StandardMaterial3D.new()
	mm.albedo_color = Color(0.30, 0.44, 0.24)
	mm.roughness = 1.0
	piso.material_override = mm
	piso.visible = not solo
	vp.add_child(piso)
	var cam := Camera3D.new()
	cam.fov = 30.0
	vp.add_child(cam)
	cam.current = true
	if plan.has("modelo"):
		var dt: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(str(plan["modelo"]) + "/datos.json"))
		Razas.Vivo._cache["gato_maine_coon"] = {"escena": load(str(plan["modelo"]) + "/modelo.glb"), "datos": dt, "piernas": AnimationLibrary.new()}
		Razas.Vivo._tonos["gato_maine_coon"] = dt["tonos"]
	for i in fotos.size():
		var f: Dictionary = fotos[i]
		var pad := Node3D.new()
		vp.add_child(pad)
		pad.rotation_degrees.y = float(f.get("g", 0))
		Razas.cargar_modelos_equipo(str(f.get("raza", "gato_maine_coon")), pad, f.get("ropa", {}), null, str(f.get("sexo", "macho")), {"tonos": f["t"]})
		var v: Node3D = null
		for h in pad.get_children():
			if h.name == "Vivo":
				v = h
		var c: Array = f.get("cam", [1.35, 5.2, 1.12])
		var lado := float(f.get("lado", 0.0))
		cam.position = Vector3(lado, float(c[0]), float(c[1]))
		cam.look_at(Vector3(lado, float(c[2]), 0))
		if v != null:
			v.set_process(false)
			if f.has("nivel"):
				v._nivel = -1
				v._tam = [1.0, 0.2, 0.02][int(f["nivel"])]
				for d in v._mallas:
					for k in d:
						d[k].visible = false
				for k in v._mallas[int(f["nivel"])]:
					v._mallas[int(f["nivel"])][k].visible = true
			var inf: Dictionary = v._info[str(f.get("clip", "Libre"))]
			v._ap.play(inf["anim"])
			v._ap.seek(float(f.get("s", 1.0)) * float(inf["k"]), true)
			v._ap.pause()
		for k in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(hoja.get_format())
		hoja.blit_rect(im, Rect2i(Vector2i.ZERO, celda), Vector2i((i % cols) * celda.x, (i / cols) * celda.y))
		pad.queue_free()
		await get_tree().process_frame
	hoja.save_png(OS.get_environment("SALIDA"))
	get_tree().quit()
