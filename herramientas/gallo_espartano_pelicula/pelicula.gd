extends SceneTree
# Película del Gallo Espartano en su granja. <json>: gallo, granja, zorro, pollitos (carpeta), salida, prefijo, desde, hasta, cada, solo, guion = [{anim, t0, t1, vel, cam: [giro, altura, distancia, fx, fy, fz],
# cam2, gira, corte, fijo, de: [x, z, giro], a, parejo, sigue, luego, mezcla, luz: [[t, k]...], alto: [[t, y]...], zorro: [x, z, giro], golpes: [[t, atrás, lado, tope]], molino: [[t0, t1, vueltas]], quema: t, tiembla: [[t, f]],
# tropa: acción de los pollitos (si no, la misma), forma: [lugar, gesto] en el que ya están al cortar, sola: true = sin tropa, fov}]. 30 cuadros por segundo.
var Tropa: GDScript = load("res://tropa_pollitos.gd")                                   # la del proyecto de la película (en el del juego no está: por eso no va con preload)
var ap: AnimationPlayer; var bicho: Node3D; var cam := Camera3D.new(); var luces := []; var base_l := []; var env: Environment; var cielo: ProceduralSkyMaterial; var tem := 0.0; var az := RandomNumberGenerator.new(); var tropa: Node3D; var zorro: Node3D; var z := {}; var rep := {}; var mats_z := []; var hollin := 0.0; var humos := []; var sk: Skeleton3D
var rx := Vector2.ZERO; var rv := Vector2.ZERO; var hx := Vector2.ZERO; var hv := Vector2.ZERO; var tope := 0.55; var molino := 0.0; var reloj := 0.0
func _init() -> void: correr.call_deferred()
func _abre(ruta: String) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new()
	if d.append_from_file(ruta, s) != OK: print("SCRIPT ERROR no abre ", ruta)
	return d.generate_scene(s, 60)
func _luz(raiz: Node3D, rot: Vector3, col: Color, en: float, som: bool) -> void:
	var l := DirectionalLight3D.new(); l.rotation_degrees = rot; l.light_color = col; l.light_energy = en; l.shadow_enabled = som; l.directional_shadow_max_distance = 26.0; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.shadow_blur = 1.2; l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; raiz.add_child(l); luces.append(l); base_l.append(en)
func _mats(n: Node, unicos := false) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null: continue
		mi.lod_bias = 128.0
		if "Efectos" in mi.name: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for si in mi.mesh.get_surface_count():
			var mat = mi.mesh.surface_get_material(si)
			if mat is StandardMaterial3D and mat.transparency != 0: mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.albedo_color = Color(mat.emission.r, mat.emission.g, mat.emission.b, mat.albedo_color.a); mat.emission_enabled = false; mat.cull_mode = BaseMaterial3D.CULL_DISABLED; mat.disable_fog = true
			elif mat is StandardMaterial3D and not mat.emission_enabled:
				mat.vertex_color_use_as_albedo = true
				if unicos and not mats_z.has(mat): mats_z.append(mat)
func correr() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])); var raiz := Node3D.new(); get_root().add_child(raiz); az.seed = 7; get_root().msaa_3d = Viewport.MSAA_4X
	var we := WorldEnvironment.new(); var e := Environment.new(); env = e; cielo = ProceduralSkyMaterial.new(); cielo.sky_top_color = Color("3b69ad"); cielo.sky_horizon_color = Color("ffc283"); cielo.sky_curve = 0.11; cielo.ground_bottom_color = Color("6a5a4a"); cielo.ground_horizon_color = Color("e8b98a"); cielo.sun_angle_max = 17.0; cielo.sun_curve = 0.07
	var s := Sky.new(); s.sky_material = cielo; e.sky = s; e.background_mode = Environment.BG_SKY; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("a9baf0"); e.ambient_light_energy = 0.44; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.glow_enabled = true; e.glow_intensity = 0.42; e.glow_strength = 0.9; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.02; e.adjustment_enabled = true; e.adjustment_contrast = 1.06; e.adjustment_saturation = 1.08
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("e8b488"); e.fog_sun_scatter = 0.0; e.fog_density = 0.85; e.fog_depth_begin = 16.0; e.fog_depth_end = 150.0; e.fog_depth_curve = 0.9; e.fog_sky_affect = 0.0; we.environment = e; raiz.add_child(we)
	_luz(raiz, Vector3(-38, -34, 0), Color("fff0d6"), 1.02, true); _luz(raiz, Vector3(-13, 156, 0), Color("ffac5c"), 0.62, false); _luz(raiz, Vector3(-20, 70, 0), Color("8fb4ff"), 0.30, false)
	var sol := DirectionalLight3D.new(); sol.rotation_degrees = Vector3(-11, 163, 0); sol.light_color = Color("ffe7bd"); sol.light_energy = 1.5; sol.sky_mode = DirectionalLight3D.SKY_MODE_SKY_ONLY; sol.light_angular_distance = 1.5; raiz.add_child(sol)
	var granja := _abre(cfg["granja"]); raiz.add_child(granja); _mats(granja)
	for mi in granja.find_children("*", "MeshInstance3D", true, false):
		for si in mi.mesh.get_surface_count(): mi.mesh.surface_get_material(si).albedo_color = Color(0.535, 0.515, 0.515)
	zorro = _abre(cfg["zorro"]); raiz.add_child(zorro); _mats(zorro, true)
	for n in ["Torso", "Cabeza", "Cola", "BrazoD", "BrazoI", "OrejaD", "OrejaI"]: z[n] = zorro.find_child(n, true, false); rep[n] = z[n].transform
	for i in 12: var h := MeshInstance3D.new(); h.mesh = QuadMesh.new(); var hm := StandardMaterial3D.new(); hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; hm.billboard_keep_scale = true; var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)]); var gt := GradientTexture2D.new(); gt.gradient = gr; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); gt.width = 64; gt.height = 64; hm.albedo_texture = gt; hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; hm.albedo_color = Color(0.13, 0.11, 0.12, 0.5); h.material_override = hm; h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; raiz.add_child(h); h.visible = false; humos.append(h)
	bicho = _abre(cfg["gallo"]); raiz.add_child(bicho); _mats(bicho); cam.fov = 34; cam.far = 420.0; cam.near = 0.05; raiz.add_child(cam); cam.current = true; ap = bicho.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.deterministic = true; Tropa.bucles(ap); sk = bicho.find_children("*", "Skeleton3D", true, false)[0]
	tropa = Tropa.new(); raiz.add_child(tropa); tropa.preparar(bicho, cfg["pollitos"]); _mats(tropa)
	await process_frame
	await _guion(cfg); quit()
func _camara(q: Array) -> void:
	var foco := Vector3(q[3], q[4], q[5]); cam.position = foco + q[2] * Vector3(sin(q[0]) * cos(q[1]), sin(q[1]), cos(q[0]) * cos(q[1])); cam.look_at(foco)
	if tem > 0.0005: cam.position += Vector3(az.randf_range(-1, 1), az.randf_range(-1, 1), az.randf_range(-1, 1)) * tem * 0.055; cam.rotation.z += az.randf_range(-1, 1) * tem * 0.008
	cam.position.y = maxf(cam.position.y, 0.16)
func _valor(L: Array, t: float) -> float:
	if t <= float(L[0][0]): return float(L[0][1])
	for i in range(1, L.size()): if t <= float(L[i][0]): return lerpf(float(L[i - 1][1]), float(L[i][1]), smoothstep(0.0, 1.0, (t - float(L[i - 1][0])) / maxf(1e-4, float(L[i][0]) - float(L[i - 1][0]))))
	return float(L[-1][1])
func _alumbra(k: float) -> void:
	for i in luces.size(): luces[i].light_energy = float(base_l[i]) * (k if i != 1 else lerpf(1.0, k, 0.35))
	env.ambient_light_energy = 0.44 * lerpf(1.0, k, 0.70); cielo.energy_multiplier = lerpf(1.0, k, 0.55); env.fog_light_energy = lerpf(1.0, k, 0.55)
func _muneco(g: Dictionary, t: float, dt: float, vel: float) -> void:
	zorro.visible = g.get("zorro") != null
	var em := Vector2(0, -1)
	if g.get("zorro") != null: var w0: Vector3 = Vector3(g["zorro"][0], 0, g["zorro"][1]) - bicho.position; w0.y = 0; w0 = w0.normalized().rotated(Vector3.UP, -deg_to_rad(g["zorro"][2])); em = Vector2(w0.x, w0.z)
	for q in g.get("golpes", []): if t >= float(q[0]) and t - vel * dt < float(q[0]): var f := float(q[1]); var l := float(q[2]) if q.size() > 2 else 0.0; rv += Vector2(f * em.y - l * em.x, -f * em.x - l * em.y); hv += -1.5 * f * Vector2(em.y, -em.x); tope = float(q[3]) if q.size() > 3 else 0.55
	for k in 8: var h := dt * vel / 8.0; rv += (-rx * 118.0 - rv * 5.2) * h; rx += rv * h; hv += (-(hx + rx * 0.55) * 210.0 - hv * 7.0) * h; hx += hv * h
	rx = rx.limit_length(tope); hx = hx.limit_length(0.7); molino = 0.0
	for q in g.get("molino", []): var u := clampf((t - float(q[0])) / (float(q[1]) - float(q[0])), 0, 1); molino += TAU * float(q[2]) * (1.0 - pow(1.0 - u, 2.4))
	for h in humos: h.visible = false
	if not zorro.visible: return
	var w := sin(reloj * 1.7) * 0.012; var p: Array = g["zorro"]; zorro.position = Vector3(p[0], 0, p[1]); zorro.rotation.y = deg_to_rad(p[2])
	z["Torso"].transform = rep["Torso"] * Transform3D(Basis(Vector3.UP, molino) * Basis.from_euler(Vector3(rx.x, 0, rx.y + w)), Vector3.ZERO); z["Cabeza"].transform = rep["Cabeza"] * Transform3D(Basis.from_euler(Vector3(hx.x, 0.10 * sin(reloj * 0.9), hx.y - w * 2)), Vector3.ZERO)
	z["BrazoD"].transform = rep["BrazoD"] * Transform3D(Basis.from_euler(Vector3(0, -rv.x * 0.035, -hx.x * 0.45)), Vector3.ZERO); z["BrazoI"].transform = rep["BrazoI"] * Transform3D(Basis.from_euler(Vector3(0, rv.x * 0.035, hx.x * 0.45)), Vector3.ZERO); z["Cola"].transform = rep["Cola"] * Transform3D(Basis.from_euler(Vector3(hx.x * 0.8, sin(reloj * 1.3) * 0.18 + hx.y, 0)), Vector3.ZERO); for l in "DI": z["Oreja" + l].transform = rep["Oreja" + l] * Transform3D(Basis.from_euler(Vector3(hx.x * 0.8, 0, 0)), Vector3.ZERO)
	hollin = maxf(hollin, clampf((t - float(g["quema"])) / 0.35, 0, 1)) if g.has("quema") else hollin
	if g.has("limpio"): hollin = 0.0
	for m in mats_z: m.albedo_color = Color(0.60, 0.60, 0.60).lerp(Color(0.085, 0.075, 0.08), hollin)
	for i in humos.size():
		var h: MeshInstance3D = humos[i]; var u := fmod(reloj * 0.36 + i / 12.0, 1.0); h.visible = hollin > 0.5; h.position = zorro.position + Vector3(0.25 * sin(i * 2.1 + u * 3.0), 1.6 + 2.2 * u, 0.25 * cos(i * 1.7) - 0.25 * u); h.scale = Vector3.ONE * (0.45 + 1.25 * u); h.material_override.albedo_color.a = 0.62 * (1.0 - u) * smoothstep(0.0, 0.15, u)
func _guion(cfg: Dictionary) -> void:
	var n := 0; var antes: Array = cfg["guion"][0]["cam"]; var desde: int = int(cfg.get("desde", 0)); var hasta: int = int(cfg.get("hasta", 1 << 30)); var previa := ""; var seguido := Vector3.ZERO; var fov0 := 34.0
	for g in cfg["guion"]:
		var vel: float = float(g.get("vel", 1.0)); var dur: float = float(g["t1"]) - float(g["t0"]); var cuadros := int(floor(dur * 30.0 / vel + 0.5 + 1e-9)); var c: Array = g["cam"]; var c2: Array = g.get("cam2", c); var gira: float = float(g.get("gira", 0.0)); var an := str(g["anim"]); var de: Array = g.get("de", [0, 0, 0]); var a: Array = g.get("a", de); var largo: float = ap.get_animation(an).length; var paso := false; var fov1 := float(g.get("fov", 34.0))
		ap.play(an, float(g.get("mezcla", 0.12)) if previa != "" and not g.has("corte") else 0.0); ap.seek(float(g["t0"]), false)
		bicho.position = Vector3(de[0], 0, de[1]); bicho.rotation.y = deg_to_rad(de[2]); tropa.visible = not g.has("sola"); tropa.estorbos = [[Vector2(g["zorro"][0], g["zorro"][1]), 0.80]] if g.get("zorro") != null else []
		if g.has("forma"): tropa.al_lugar(g["forma"][0], g["forma"][1])
		if an != previa or g.has("tropa") or g.has("corte"): tropa.haz(str(g.get("tropa", an))); tropa.reloj = float(g.get("tropa_t", g["t0"]))
		previa = an
		for k in cuadros:
			var t: float = float(g["t0"]) + k / 30.0 * vel; ap.advance(1.0 / 30.0 * vel if k > 0 else 0.0); reloj += 1.0 / 30.0
			if not paso and ap.get_animation(an).loop_mode == Animation.LOOP_NONE and t >= largo - 1e-4: paso = true; ap.play(str(g.get("luego", "Idle")), 0.10); previa = ""
			var u: float = float(k) / maxf(1.0, cuadros - 1.0); var s: float = u if g.has("parejo") else u * u * (3 - 2 * u); bicho.position = Vector3(lerpf(de[0], a[0], s), _valor(g["alto"], t) if g.has("alto") else 0.0, lerpf(de[1], a[1], s)); bicho.rotation.y = lerp_angle(deg_to_rad(de[2]), deg_to_rad(a[2]), s)
			if g.has("mece"): bicho.rotation.z = 0.030 * sin(reloj * 9.8) * float(g["mece"]); bicho.position.y += 0.025 * absf(sin(reloj * 9.8)) * float(g["mece"])
			else: bicho.rotation.z = 0.0
			tropa.avanza(1.0 / 30.0 * vel)
			for q in g.get("tiembla", []): if t >= float(q[0]) and t - vel / 30.0 < float(q[0]): tem = maxf(tem, float(q[1]))
			tem *= 0.86; _muneco(g, t, 1.0 / 30.0, vel); _alumbra(_valor(g["luz"], t) if g.has("luz") else 1.0)
			var obj := Vector3(bicho.position.x, 0, bicho.position.z) if g.has("sigue") else Vector3.ZERO; seguido = obj if k == 0 and g.has("corte") else seguido.lerp(obj, 0.30 if g.has("sigue") else 0.2)
			if n >= desde and n < hasta and n % int(cfg.get("cada", 1)) == 0 and (not cfg.has("solo") or cfg["solo"].has(float(n)) or cfg["solo"].has(n)):
				var w := 1.0 if g.has("corte") else clampf(k / 14.0, 0, 1); w = w * w * (3 - 2 * w); var su := u * u * (3 - 2 * u); var q := []
				for y in 6: q.append(lerpf(float(antes[y]), lerpf(float(c[y]), float(c2[y]), su), w))
				cam.fov = lerpf(fov0, fov1, w); q[0] += (0.0 if g.has("fijo") else 0.03 * sin(n / 30.0 * 0.5)) + gira * k / 30.0; q[3] += seguido.x; q[5] += seguido.z; _camara(q); await RenderingServer.frame_post_draw
				get_root().get_texture().get_image().save_jpg("%s/%s_%04d.jpg" % [cfg["salida"], cfg["prefijo"], n], 0.94)
			n += 1
		antes = c2.duplicate(); antes[0] = float(c2[0]) + gira * cuadros / 30.0; fov0 = fov1
	print("cuadros ", n)
