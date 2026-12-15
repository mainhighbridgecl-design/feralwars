extends SceneTree
## Retratos de las razas para la web: servidor/web/img/razas/<carpeta>.webp (360 px de alto, fondo transparente),
## con el modelo vestido del juego (arte3d/personajes/<carpeta>/quieto.glb) y la cara de siempre (caras 0).
## Uso: xvfb-run -a godot --path . --rendering-driver opengl3 -s herramientas/razas_web.gd -- gato_siames gato_siames_hembra
## (sin nombres: las 28 carpetas)

const SALIDA := "res://servidor/web/img/razas"


func _initialize() -> void:
	call_deferred("correr")


func correr() -> void:
	var carpetas := Array(OS.get_cmdline_user_args())
	if carpetas.is_empty():
		for c in DirAccess.get_directories_at("res://arte3d/personajes"):
			carpetas.append(c)
	var vp := SubViewport.new()
	vp.size = Vector2i(720, 720)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X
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
	var mat := ShaderMaterial.new()
	mat.shader = load("res://juego3d/materiales/voxel.gdshader")
	mat.set_shader_parameter("pulso_equipo", 0.0)
	for c in carpetas:
		var raiz := Node3D.new()
		vp.add_child(raiz)
		for ruta in ["res://arte3d/personajes/%s/quieto.glb" % c, "res://arte3d/caras/%s/vestida_ojos_0.glb" % c,
				"res://arte3d/caras/%s/vestida_boca_0.glb" % c]:
			if ResourceLoader.exists(ruta):
				raiz.add_child((load(ruta) as PackedScene).instantiate())
		raiz.rotation.y = -0.75                      # de tres cuartos mirando a la izquierda, como los retratos de antes
		await process_frame
		var caja := AABB()
		var primera := true
		for mi in raiz.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).material_override = mat
			var a: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
			caja = a if primera else caja.merge(a)
			primera = false
		var centro := caja.get_center()
		cam.size = maxf(caja.size.y, caja.size.x) * 1.15
		cam.position = centro + Vector3(0, 11, 20)
		cam.look_at(centro, Vector3.UP)
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		var u := img.get_used_rect()
		if u.size.x > 0:
			img = img.get_region(u.grow(4).intersection(Rect2i(Vector2i.ZERO, img.get_size())))
		img.resize(int(img.get_width() * 360.0 / img.get_height()), 360, Image.INTERPOLATE_LANCZOS)
		img.save_webp(ProjectSettings.globalize_path(SALIDA.path_join(c + ".webp")), true, 0.9)
		print("[raza] ", c)
		raiz.queue_free()
		await process_frame
	quit()
