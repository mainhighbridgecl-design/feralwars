extends SceneTree
## Retratos de los 47 monstruos para la web (servidor/web/img/monstruos/<id>.webp, fondo transparente), con su modelo
## de verdad (arte3d/monstruos/<modelo>/modelo.glb), el tono de las variantes del continente ("tinte") y el brillo de
## los jefes, igual que en el juego (juego3d/combate/monstruo3d.gd).
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s herramientas/monstruos_web.gd                     (todos)
##   xvfb-run -a godot --path . --rendering-driver opengl3 -s herramientas/monstruos_web.gd -- raton_ladron     (solo esos)
## Con CARPETA=jefes ALTO=420 delante, los de la portada (servidor/web/img/jefes/: solo los que ya están ahí).

const TAM := 512
const SALIDA := "res://servidor/web/img/"
## Los que parados no se lucen (el cangrejo se tapa la cara con los guantes; su maestro los esconde en la espalda): [animación, segundo, giro]
const POSES := {"cangrejo": ["Te_vio", 0.40, -0.42], "cangrejo_gigante": ["Guardia_una", 0.6, -0.5], "pulpo": ["Idle", 2.3, -0.35],
		"cabra_montes": ["Idle", 1.5, -0.5],   # en 0,6 s de su Idle parpadea
		"lince_salvaje": ["Te_vio", 1.0, -0.45], "halcon_piloto": ["Idle", 1.8, -0.45], "bisonte_blindado": ["Guardia", 0.4, 0.35],
		"hiena_punk": ["Idle", 1.0, -0.45], "hiena_carronera": ["Idle", 1.0, -0.45],
		"jabali_bravo": ["Guardia", 0.8, -0.5], "tigre_muay_thai": ["Te_vio", 1.0, -0.45], "zorrillo_granadero": ["Idle", 1.0, -0.45],
		"salamandra_lava": ["Guardia", 0.8, -0.45], "cuervo": ["Idle", 1.0, -0.45], "aguila_cumbres": ["Te_vio", 1.75, -0.40],
		"escorpion": ["Guardia", 0.5, -0.62],
		"escorpion_desierto": ["Guardia", 0.5, -0.55], "dragon_esmeralda": ["Orgullo", 1.4, -0.72], "rata_granero": ["Te_vio", 1.0, -0.45], "pulga_gigante": ["Guardia", 0.4, -0.45], "caracol_barro": ["Idle", 1.6, -0.45], "armadillo_acorazado": ["Guardia", 0.8, -0.45], "heraldo_cabrio": ["Idle", 0.5, -0.45]}
const POSES_JEFES := {"dragon_esmeralda": ["Abre_las_alas", 1.9, -0.72]}      # en la portada, distinto
## Los que traen su propio material.
const MATERIAL := {"dragon_esmeralda": "esmeralda"}


func _initialize() -> void:
	correr.call_deferred()


func correr() -> void:
	var carpeta := SALIDA + (OS.get_environment("CARPETA") if OS.get_environment("CARPETA") != "" else "monstruos")
	var hasta := int(OS.get_environment("ALTO")) if OS.get_environment("ALTO") != "" else 320
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(carpeta))
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json"))
	var vp := SubViewport.new()
	vp.size = Vector2i(TAM, TAM)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.75, 0.55, 0)
	luz.light_energy = 1.1
	vp.add_child(luz)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.85, 0.82, 0.88)
	amb.environment.ambient_light_energy = 0.8
	vp.add_child(amb)
	var solo := OS.get_cmdline_user_args()
	for m in d["monstruos"]:
		if not solo.is_empty() and str(m["id"]) not in solo:
			continue
		vp.size = Vector2i.ONE * (TAM * 4 if MATERIAL.has(str(m["id"])) else TAM * 2 if m.has("kit") else TAM)      # su caja cuenta piezas escondidas (estrellas, humo): se dibuja más grande y se recorta
		var raiz := Node3D.new()
		vp.add_child(raiz)
		var mat := ShaderMaterial.new()
		mat.shader = load("res://juego3d/materiales/%s.gdshader" % MATERIAL.get(str(m["id"]), "facetado" if m.has("kit") else "voxel"))
		if MATERIAL.has(str(m["id"])):
			mat.set_shader_parameter("vitral", load("res://arte3d/monstruos/%s/vitral.png" % m["id"]))
		if m.has("tinte"):
			var t: Array = m["tinte"]
			mat.set_shader_parameter("luz_calida", Color(float(t[0]), float(t[1]), float(t[2])))
		if str(m["rango"]) != "normal":
			mat.set_shader_parameter("brillo_extra", 0.35)
			mat.set_shader_parameter("fuerza_rim", 0.75)
		var ruta := "res://arte3d/monstruos/%s/modelo.glb" % str(m.get("malla", m.get("modelo", m["id"])))
		var n: Node3D = (load(ruta) as PackedScene).instantiate()
		raiz.add_child(n)
		var pose: Array = POSES.get(str(m["id"]), ["Idle", 0.6, -0.6])
		if carpeta.ends_with("jefes"):
			pose = POSES_JEFES.get(str(m["id"]), pose)
		raiz.rotation.y = float(pose[2])            # de tres cuartos, mirando hacia la izquierda
		var caja := AABB()
		var primera := true
		if m.has("kit"):                            # los facetados: la piel entera, parados como en el juego
			for mi in n.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.name != "Piel":
					mi.free()
			var anim := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
			anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			anim.play(str(pose[0]))
			anim.advance(float(pose[1]))
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = mat
			var a: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
			caja = a if primera else caja.merge(a)
			primera = false
		var centro := caja.get_center()
		cam.size = maxf(caja.size.y, maxf(caja.size.x, caja.size.z)) * 1.25
		cam.position = centro + Vector3(0, caja.size.y * 0.15, 20)
		cam.look_at(centro, Vector3.UP)
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		var usado := img.get_used_rect()
		if usado.size.x > 0:
			img = img.get_region(usado.grow(6).intersection(Rect2i(Vector2i.ZERO, img.get_size())))
		var alto := mini(hasta, img.get_height())
		img.resize(int(img.get_width() * float(alto) / img.get_height()), alto, Image.INTERPOLATE_LANCZOS)
		img.save_webp(ProjectSettings.globalize_path(carpeta.path_join(str(m["id"]) + ".webp")), true, 0.9)
		print("[monstruo] ", m["id"])
		raiz.queue_free()
		await process_frame
	quit()
