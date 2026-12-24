extends SceneTree
# escena.gd -- <json>: {ambiente:{...}, tomas:[{giro,alt,dist,mira,fov,salida, foco, abre}], modelos:[{ruta,x,y,z,giro,anim,t,esc}]}  Sirve en Compatibility y en Forward+.
var cam := Camera3D.new(); var e := Environment.new(); var raiz := Node3D.new(); var cache := {}
func _init() -> void: correr.call_deferred()
func col(v, d := Color.WHITE) -> Color: return Color(str(v)) if v != null else d
func abre(ruta: String) -> Node3D:
	if not cache.has(ruta):
		var d := GLTFDocument.new(); var s := GLTFState.new(); var err := d.append_from_file(ruta, s)
		if err != OK: print("SCRIPT ERROR no abre ", ruta)
		cache[ruta] = [d, s]
	return cache[ruta][0].generate_scene(cache[ruta][1], 60)
func correr() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])); get_root().add_child(raiz); var a: Dictionary = cfg.get("ambiente", {}); var srgb := str(ProjectSettings.get_setting("rendering/renderer/rendering_method")) != "gl_compatibility"
	var we := WorldEnvironment.new(); we.environment = e; raiz.add_child(we)
	# cielo: degradado liso, para que el metal tenga qué reflejar
	var cm := ProceduralSkyMaterial.new(); cm.sky_top_color = col(a.get("cielo"), Color("2b4a7a")); cm.sky_horizon_color = col(a.get("horizonte"), Color("c9a27a")); cm.ground_bottom_color = col(a.get("suelo"), Color("3a3230")); cm.ground_horizon_color = col(a.get("horizonte2", a.get("horizonte")), Color("8a7a70")); cm.sky_curve = float(a.get("curva", 0.12)); cm.sun_angle_max = float(a.get("sol_ancho", 20.0)); cm.sun_curve = 0.1
	var cielo := Sky.new(); cielo.sky_material = cm; e.sky = cielo; e.background_mode = Environment.BG_SKY
	if a.has("fondo"): e.background_mode = Environment.BG_COLOR; e.background_color = col(a["fondo"])
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = col(a.get("ambiente"), Color(0.8, 0.85, 1.0)); e.ambient_light_energy = float(a.get("ambiente_e", 0.5)); e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY if a.get("refleja", true) else Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = int(a.get("tono", 0)); e.tonemap_exposure = float(a.get("expone", 1.0)); e.glow_enabled = true; e.glow_intensity = float(a.get("glow", 0.35)); e.glow_strength = 0.9; e.glow_bloom = float(a.get("bloom", 0.0)); e.glow_hdr_threshold = float(a.get("umbral", 1.05))
	e.adjustment_enabled = true; e.adjustment_contrast = float(a.get("contraste", 1.0)); e.adjustment_saturation = float(a.get("satura", 1.0)); e.adjustment_brightness = float(a.get("brillo", 1.0))
	if srgb:
		e.ssao_enabled = bool(a.get("ssao", true)); e.ssao_radius = float(a.get("ssao_r", 0.35)); e.ssao_intensity = float(a.get("ssao_i", 2.2)); e.ssil_enabled = bool(a.get("ssil", false)); e.ssr_enabled = false
		if a.has("niebla"): e.volumetric_fog_enabled = true; e.volumetric_fog_density = float(a["niebla"]); e.volumetric_fog_albedo = col(a.get("niebla_c"), Color.WHITE); e.volumetric_fog_length = 40.0; e.volumetric_fog_anisotropy = 0.5
	for l in a.get("luces", [{"rot": [-42, -32], "color": "fff4e4", "e": 1.15, "sombra": true}, {"rot": [-18, 150], "color": "b8d6ff", "e": 0.75}]):
		var s: Light3D = OmniLight3D.new() if l.has("en") else SpotLight3D.new() if l.has("foco") else DirectionalLight3D.new(); s.light_color = col(l.get("color")); s.light_energy = float(l.get("e", 1.0)); s.shadow_enabled = bool(l.get("sombra", false)); s.shadow_blur = float(l.get("suave", 1.4)); s.light_angular_distance = float(l.get("ancho", 0.0)) if s is DirectionalLight3D else 0.0
		if s is DirectionalLight3D: s.rotation_degrees = Vector3(l["rot"][0], l["rot"][1], 0); s.directional_shadow_max_distance = float(a.get("sombra_lejos", 16.0)); s.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY if not l.has("disco") else DirectionalLight3D.SKY_MODE_LIGHT_AND_SKY
		elif s is OmniLight3D: s.position = Vector3(l["en"][0], l["en"][1], l["en"][2]); s.omni_range = float(l.get("alcance", 6.0)); s.light_specular = float(l.get("espec", 0.5))
		if l.has("solo"): s.light_cull_mask = int(l["solo"])
		if l.has("espec"): s.light_specular = float(l["espec"])
		raiz.add_child(s)
		if s is SpotLight3D: s.position = Vector3(l["foco"][0], l["foco"][1], l["foco"][2]); s.spot_range = float(l.get("alcance", 14.0)); s.spot_angle = float(l.get("angulo", 30.0)); s.look_at(Vector3(l["a"][0], l["a"][1], l["a"][2]))
	if not a.get("sin_piso", false):
		var pm := PlaneMesh.new(); pm.size = Vector2(300, 300); var pi := MeshInstance3D.new(); pi.mesh = pm; var mp := StandardMaterial3D.new(); mp.albedo_color = col(a.get("piso"), Color("3a4662")); mp.roughness = 0.95; mp.metallic_specular = 0.1; pi.material_override = mp; raiz.add_child(pi)
	cam.far = 400.0; cam.near = 0.02; cam.current = true; raiz.add_child(cam)
	for c in cfg.get("modelos", []):
		var n := abre(str(c["ruta"])); raiz.add_child(n); n.position = Vector3(c.get("x", 0.0), c.get("y", 0.0), c.get("z", 0.0)); n.rotation.y = deg_to_rad(float(c.get("giro", 0.0))); n.scale = Vector3.ONE * float(c.get("esc", 1.0))
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null: continue
			if "Efectos" in mi.name: mi.lod_bias = 128.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.lod_bias = 128.0; mi.layers = 1 | int(c.get("capa", 0))
			for si in mi.mesh.get_surface_count():
				var mat = mi.mesh.surface_get_material(si)
				if mat is StandardMaterial3D and not mat.emission_enabled:
					mat.vertex_color_use_as_albedo = true; mat.vertex_color_is_srgb = srgb
					if c.has("tono"): mat.albedo_color = Color(1, 1, 1) * float(c["tono"])
		for q in c.get("mueve", {}):
			var h := n.find_child(q, true, false); var v: Array = c["mueve"][q]
			if h: h.position = Vector3(v[0], v[1], v[2]); h.rotation.y = deg_to_rad(float(v[3]))
		var aps := n.find_children("*", "AnimationPlayer", true, false)
		if aps.size() > 0 and str(c.get("anim", "")) != "":
			var ap: AnimationPlayer = aps[0]; var an := str(c["anim"]); an = an if ap.has_animation(an) else an + "_loop"; ap.play(an); ap.seek(float(c.get("t", 0.0)), true); ap.pause()
	for t in cfg["tomas"]:
		cam.fov = float(t.get("fov", 28.0)); var m: Array = t["mira"]; var g := deg_to_rad(float(t.get("giro", 30))); var h := deg_to_rad(float(t.get("alt", 12))); var foco := Vector3(m[0], m[1], m[2]); cam.position = foco + float(t.get("dist", 4.0)) * Vector3(sin(g) * cos(h), sin(h), cos(g) * cos(h)); cam.look_at(foco)
		if t.has("abre"): var q := CameraAttributesPractical.new(); q.dof_blur_far_enabled = true; q.dof_blur_far_distance = float(t.get("foco", t.get("dist", 4.0))) + 1.2; q.dof_blur_far_transition = 6.0; q.dof_blur_amount = float(t["abre"]); cam.attributes = q
		for k in int(t.get("cuadros", 4)): await process_frame
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_png(str(t["salida"]))
	print("listo"); quit()
