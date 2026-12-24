extends SceneTree
# Película del Lobo Feroz en el bosque nevado. <json>: lobo, bosque, lenador, casas = {paja, palos, ladrillos}, salida, prefijo, desde, hasta, cada, solo, guion = [{anim, t0, t1, vel, cam: [giro, altura, distancia, fx, fy, fz],
# cam2, gira, corte, fijo, de: [x, z, giro], a, parejo, sigue, luego, mezcla, luz: [[t, k]...], lena: [x, z, giro], golpes: [[t, atrás, lado, tope]], molino: [[t0, t1, vueltas]], tiembla: [[t, f]], fov,
# casas: {nombre: null} (las esconde; si no, al fondo), luna: [corre°, sube], lado: 1 | -1 (de dónde viene la luz principal), viento: [[t, k]...],
# viaje: [[t, metros delante de él, alto, vuelta°]...] (lo que le pasa al leñador con el soplido), empuja: [[t0, t1, fuerza]] (viento que lo echa para atrás), hielo: [[t0, t1]] (congelado), nevado: t, escondido: [[t0, t1]], surco: t, monton: t, pufs: [[t, metros, alto, tamaño]],
# globos: [[t0, dura, texto, grito, alto, tamaño, adelante]] (el globo de historieta del juego: juego3d/combate/globo_texto.gd)}]. 30 cuadros por segundo.
const FONDO := {"paja": [-6.2, -9.4, 24], "palos": [7.6, -7.4, -24], "ladrillos": [2.6, -13.6, -8]}
var ap: AnimationPlayer; var bicho: Node3D; var cam := Camera3D.new(); var luces := []; var base_l := []; var env: Environment; var tem := 0.0; var az := RandomNumberGenerator.new(); var lena: Node3D; var z := {}; var rep := {}; var casas := {}; var luna: Node3D; var luna_c := Vector3.ZERO
var rx := Vector2.ZERO; var rv := Vector2.ZERO; var hx := Vector2.ZERO; var hv := Vector2.ZERO; var tope := 0.55; var molino := 0.0; var reloj := 0.0; var nieve: MultiMesh; var nb := []; var nx := Vector3.ZERO; var suelto := {}; var helado := StandardMaterial3D.new(); var globos := {}; var fuente: FontVariation; const JUEGO := "/home/claude/gatos-vs-perros/"; const CAJA := Vector3(30, 12, 30); const COPOS := 1100
func _init() -> void: correr.call_deferred()
func _abre(ruta: String) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new()
	if d.append_from_file(ruta, s) != OK: print("SCRIPT ERROR no abre ", ruta)
	return d.generate_scene(s, 60)
func _luz(raiz: Node3D, col: Color, en: float, som: bool, capa: int) -> void:
	var l := DirectionalLight3D.new(); l.light_color = col; l.light_energy = en; l.shadow_enabled = som; l.directional_shadow_max_distance = 30.0; l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; l.shadow_blur = 1.4; l.shadow_opacity = 0.80; l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; l.light_specular = 0.35; if capa: l.light_cull_mask = capa
	raiz.add_child(l); luces.append(l); base_l.append(en)
func _mats(n: Node, capa := 1) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null: continue
		mi.lod_bias = 128.0; mi.layers = capa
		if "Efectos" in mi.name: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for si in mi.mesh.get_surface_count():
			var mat = mi.mesh.surface_get_material(si)
			if mat is StandardMaterial3D and mat.transparency != 0: mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; mat.albedo_color = Color(mat.emission.r * 0.8, mat.emission.g * 0.8, mat.emission.b * 0.8, mat.albedo_color.a * 0.75); mat.emission_enabled = false; mat.cull_mode = BaseMaterial3D.CULL_DISABLED; mat.disable_fog = true
			elif mat is StandardMaterial3D and not mat.emission_enabled: mat.vertex_color_use_as_albedo = true
func correr() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])); var raiz := Node3D.new(); get_root().add_child(raiz); az.seed = 7; get_root().msaa_3d = Viewport.MSAA_4X; var K: Dictionary = cfg.get("tono", {})
	var we := WorldEnvironment.new(); var e := Environment.new(); env = e; var cm := ProceduralSkyMaterial.new(); cm.sky_top_color = Color("081030"); cm.sky_horizon_color = Color("35559e"); cm.sky_curve = 0.20; cm.ground_bottom_color = Color("121a30"); cm.ground_horizon_color = Color("22386a"); cm.sun_angle_max = 0.0
	var s := Sky.new(); s.sky_material = cm; e.sky = s; e.background_mode = Environment.BG_SKY; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("7d9bf0"); e.ambient_light_energy = float(K.get("ambiente", 0.46)); e.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.tonemap_exposure = float(K.get("expone", 1.0)); e.tonemap_white = 1.6; e.glow_enabled = true; e.glow_intensity = 0.42; e.glow_strength = 0.9; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.02; e.adjustment_enabled = true; e.adjustment_contrast = float(K.get("contraste", 1.05)); e.adjustment_saturation = float(K.get("satura", 1.14))
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("2c4a8e"); e.fog_sun_scatter = 0.0; e.fog_density = 0.75; e.fog_depth_begin = 18.0; e.fog_depth_end = 120.0; e.fog_depth_curve = 0.9; e.fog_sky_affect = 0.0; we.environment = e; raiz.add_child(we)
	_luz(raiz, Color("9dbdff"), float(K.get("luna", 0.80)), true, 0); _luz(raiz, Color("fff0da"), float(K.get("clave", 1.0)), true, 2); _luz(raiz, Color("ffab66"), float(K.get("relleno", 0.34)), false, 2); _luz(raiz, Color("86b2ff"), float(K.get("contra", 1.05)), false, 2); _luz(raiz, Color("86b2ff"), float(K.get("contra", 1.05)), false, 2)
	var om := OmniLight3D.new(); om.position = Vector3(-3.44, 2.54, 0.31); om.light_color = Color("ff9a42"); om.light_energy = 2.2; om.omni_range = 7.5; raiz.add_child(om)
	var bosque := _abre(cfg["bosque"]); raiz.add_child(bosque); _mats(bosque); luna = bosque.find_child("Luna", true, false); luna_c = luna.position
	for n in cfg["casas"]: var c := _abre(cfg["casas"][n]); raiz.add_child(c); _mats(c); casas[n] = c
	lena = _abre(cfg["lenador"]); raiz.add_child(lena); _mats(lena, 3)
	for n in ["Torso", "Cabeza", "Cola", "BrazoD", "BrazoI", "OrejaD", "OrejaI"]: z[n] = lena.find_child(n, true, false); rep[n] = z[n].transform
	for n in ["NieveC", "NieveT", "NieveD", "NieveI", "Surco", "Monton", "Puf0", "Puf1", "Puf2", "Puf3", "Puf4", "Puf5", "Puf6", "Puf7"]:
		suelto[n] = lena.find_child(n, true, false)
		if not str(n).begins_with("Nieve"):
			suelto[n].reparent(raiz, false)
			for mi in [suelto[n]] + suelto[n].find_children("*", "MeshInstance3D", true, false): if mi is MeshInstance3D and n == "Surco": mi.layers = 1
	helado.albedo_color = Color(0.45, 0.78, 1.0, 0.62); helado.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; helado.roughness = 0.15; helado.emission_enabled = true; helado.emission = Color(0.10, 0.28, 0.45)
	var ff := FontFile.new(); ff.load_dynamic_font(JUEGO + "juego/fuentes/Montserrat.ttf"); fuente = FontVariation.new(); fuente.base_font = ff; fuente.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 800}
	# la nevada
	nieve = MultiMesh.new(); nieve.transform_format = MultiMesh.TRANSFORM_3D; var q := QuadMesh.new(); q.size = Vector2(0.085, 0.085); nieve.mesh = q; nieve.instance_count = COPOS; var hm := StandardMaterial3D.new(); hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; hm.billboard_keep_scale = true; var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.5, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.75), Color(1, 1, 1, 0)]); var gt := GradientTexture2D.new(); gt.gradient = gr; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); gt.width = 32; gt.height = 32
	hm.albedo_texture = gt; hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; hm.albedo_color = Color(0.80, 0.88, 1.0, 0.80); hm.disable_fog = true; var mm := MultiMeshInstance3D.new(); mm.multimesh = nieve; mm.material_override = hm; mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mm.custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 40, 120)); raiz.add_child(mm)
	for i in COPOS: nb.append([Vector3(az.randf(), az.randf(), az.randf()) * CAJA, az.randf_range(0.35, 1.25) * (1.6 if az.randf() < 0.10 else 1.0), az.randf_range(0, TAU), az.randf_range(0.8, 1.3)])
	bicho = _abre(cfg["lobo"]); raiz.add_child(bicho); _mats(bicho, 3); cam.fov = 28; cam.far = 420.0; cam.near = 0.05; raiz.add_child(cam); cam.current = true; ap = bicho.find_children("*", "AnimationPlayer", true, false)[0]; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.deterministic = true
	var lib := ap.get_animation_library("")
	for n in lib.get_animation_list(): lib.get_animation(n).loop_mode = Animation.LOOP_LINEAR if str(n).ends_with("_loop") else Animation.LOOP_NONE
	for n in lib.get_animation_list(): if str(n).ends_with("_loop"): lib.rename_animation(n, str(n).trim_suffix("_loop"))
	await process_frame
	await _guion(cfg); quit()
func _camara(q: Array) -> void:
	var foco := Vector3(q[3], q[4], q[5]); cam.position = foco + q[2] * Vector3(sin(q[0]) * cos(q[1]), sin(q[1]), cos(q[0]) * cos(q[1])); cam.look_at(foco)
	if tem > 0.0005: cam.position += Vector3(az.randf_range(-1, 1), az.randf_range(-1, 1), az.randf_range(-1, 1)) * tem * 0.055; cam.rotation.z += az.randf_range(-1, 1) * tem * 0.008
	cam.position.y = maxf(cam.position.y, 0.22)
func _valor(L: Array, t: float) -> float:
	if t <= float(L[0][0]): return float(L[0][1])
	for i in range(1, L.size()): if t <= float(L[i][0]): return lerpf(float(L[i - 1][1]), float(L[i][1]), smoothstep(0.0, 1.0, (t - float(L[i - 1][0])) / maxf(1e-4, float(L[i][0]) - float(L[i - 1][0]))))
	return float(L[-1][1])
func _alumbra(k: float) -> void:
	for i in luces.size(): luces[i].light_energy = float(base_l[i]) * (k if i < 3 else lerpf(1.0, k, 0.35))
	env.ambient_light_energy = 0.46 * lerpf(1.0, k, 0.70)
func _luces(g: Dictionary) -> void:
	# la principal viene de al lado de la cámara; la luna y los contraluces, de atrás: se acomodan con cada corte
	var c: Array = g["cam"]; var c2: Array = g.get("cam2", c); var gr := rad_to_deg((float(c[0]) + float(c2[0])) * 0.5); var l := float(g.get("lado", 1))
	luces[0].rotation_degrees = Vector3(-34, gr + 180 - 24 * l, 0); luces[1].rotation_degrees = Vector3(-33, gr - 34 * l, 0); luces[2].rotation_degrees = Vector3(-10, gr + 62 * l, 0); luces[3].rotation_degrees = Vector3(-26, gr + 180 + 36, 0); luces[4].rotation_degrees = Vector3(-26, gr + 180 - 36, 0)
	var lu: Array = g.get("luna", [0, 0]); var d := deg_to_rad(gr + 180.0 + float(lu[0])) - atan2(luna_c.x, luna_c.z); var b := Basis(Vector3.UP, d); luna.transform = Transform3D(b.scaled(Vector3.ONE * float(lu[2] if lu.size() > 2 else 0.62)), b * luna_c + Vector3(0, float(lu[1]), 0))
func _nieva(dt: float, v: Vector3) -> void:
	nx += v * dt; var o := bicho.position - Vector3(CAJA.x * 0.5, 0.2, CAJA.z * 0.5)
	for i in COPOS:
		var b: Array = nb[i]; var p: Vector3 = b[0] + Vector3(nx.x * b[3] + 0.25 * sin(reloj * 0.9 * b[3] + b[2]), nx.y * b[3], nx.z * b[3] + 0.25 * cos(reloj * 0.7 * b[3] + b[2])); p = Vector3(fposmod(p.x, CAJA.x), fposmod(p.y, CAJA.y), fposmod(p.z, CAJA.z)); nieve.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * b[1]), o + p))
func _muneco(g: Dictionary, t: float, dt: float, vel: float) -> void:
	lena.visible = g.get("lena") != null; var em := Vector2(0, -1)
	if not g.has("viaje"): for n in suelto: suelto[n].scale = Vector3.ONE * 0.002      # el surco y el montón son solo del soplido
	if g.get("lena") != null: var w0: Vector3 = Vector3(g["lena"][0], 0, g["lena"][1]) - bicho.position; w0.y = 0; w0 = w0.normalized().rotated(Vector3.UP, -deg_to_rad(g["lena"][2])); em = Vector2(w0.x, w0.z)
	for q in g.get("golpes", []): if t >= float(q[0]) and t - vel * dt < float(q[0]): var f := float(q[1]); var l := float(q[2]) if q.size() > 2 else 0.0; rv += Vector2(f * em.y - l * em.x, -f * em.x - l * em.y); hv += -1.5 * f * Vector2(em.y, -em.x); tope = float(q[3]) if q.size() > 3 else 0.55
	var frio := false; var racha := 0.0
	for q in g.get("hielo", []): frio = frio or (t >= float(q[0]) and t < float(q[1]))
	for q in g.get("empuja", []): racha += float(q[2]) * smoothstep(float(q[0]), float(q[0]) + 0.10, t) * (1.0 - smoothstep(float(q[1]) - 0.10, float(q[1]) + 0.12, t))
	racha *= 1.0 + 0.16 * sin(reloj * 31.0) + 0.10 * sin(reloj * 47.0 + 1.0)
	for k in (0 if frio else 8): var h := dt * vel / 8.0; rv += Vector2(em.y, -em.x) * racha * h; rv += (-rx * 118.0 - rv * 5.2) * h; rx += rv * h; hv += (-(hx + rx * 0.55) * 210.0 - hv * 7.0) * h; hx += hv * h
	rx = rx.limit_length(tope); hx = hx.limit_length(0.7); molino = 0.0
	for q in g.get("molino", []): var u := clampf((t - float(q[0])) / (float(q[1]) - float(q[0])), 0, 1); molino += TAU * float(q[2]) * (1.0 - pow(1.0 - u, 2.4))
	if not lena.visible: return
	var w := sin(reloj * 1.7) * 0.012 * (0.0 if frio else 1.0); var p: Array = g["lena"]; lena.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(p[2])), Vector3(p[0], 0, p[1])); var ad := bicho.basis.z.normalized(); var fl := racha / 85.0
	if g.has("viaje"):
		var L: Array = g["viaje"]; var i := clampi(int(floor(t * 30.0 + 1e-6)), 0, L.size() - 2); var f := clampf(t * 30.0 - i, 0.0, 1.0); var q := []
		for j in 4: q.append(lerpf(float(L[i][j]), float(L[i + 1][j]), f))
		lena.transform = Transform3D(Basis(Vector3.UP.cross(ad).normalized(), deg_to_rad(q[3])) * Basis(Vector3.UP, deg_to_rad(p[2])), bicho.position + ad * q[1] + Vector3(0, q[2], 0))
	for mi in lena.find_children("*", "MeshInstance3D", true, false): mi.material_overlay = helado if frio else null
	for q in g.get("escondido", []): if t >= float(q[0]) and t < float(q[1]): lena.visible = false
	var ne := 1.0 if g.has("nevado") and t >= float(g["nevado"]) else 0.002
	for n in ["NieveC", "NieveT", "NieveD", "NieveI"]: suelto[n].scale = Vector3.ONE * ne
	if g.has("surco"): var L2: Array = g["viaje"]; var d0 := float(L2[0][1]); var i2 := clampi(int(floor(minf(t, float(g["surco"])) * 30.0 + 1e-6)), 0, L2.size() - 1); var la := float(L2[i2][1]) - d0; suelto["Surco"].transform = Transform3D(Basis(Vector3.UP, bicho.rotation.y).scaled_local(Vector3(1, 1, maxf(0.002, la))), bicho.position + ad * d0) if la > 0.02 else Transform3D(Basis().scaled(Vector3.ONE * 0.002), Vector3.ZERO)
	if g.has("monton"): var um := clampf((t - float(g["monton"])) / 0.12, 0, 1); suelto["Monton"].transform = Transform3D(Basis().scaled(Vector3.ONE * maxf(0.002, um * (1.0 + 0.25 * sin(PI * um)))), bicho.position + ad * float(g.get("monton_d", 9.5)) + Vector3(0, 0.02, 0))
	for i in 8:
		var pu: Node3D = suelto["Puf%d" % i]; pu.scale = Vector3.ONE * 0.002
		for q in g.get("pufs", []):
			var up := (t - float(q[0])) / 0.65
			if up > 0.0 and up < 1.0: var an := TAU * i / 8.0 + float(q[0]) * 3.0; var ra := (1.0 - pow(1.0 - up, 2.0)) * 1.15 * float(q[3]) * (0.8 + 0.4 * (i % 3) / 2.0); pu.position = bicho.position + ad * float(q[1]) + Vector3(cos(an) * ra, float(q[2]) + 0.10 + (0.75 + 0.3 * (i % 2)) * up * (1.0 - 0.8 * up) * float(q[3]), sin(an) * ra); pu.rotation = Vector3(up * 3.0, an, 0); pu.scale = Vector3.ONE * maxf(0.002, float(q[3]) * 1.5 * smoothstep(0.0, 0.2, up) * (1.0 - smoothstep(0.45, 1.0, up)))
	z["Torso"].transform = rep["Torso"] * Transform3D(Basis(Vector3.UP, molino) * Basis.from_euler(Vector3(rx.x, 0, rx.y + w)), Vector3.ZERO); z["Cabeza"].transform = rep["Cabeza"] * Transform3D(Basis.from_euler(Vector3(hx.x, 0.10 * sin(reloj * 0.9), hx.y - w * 2)), Vector3.ZERO)
	z["BrazoD"].transform = rep["BrazoD"] * Transform3D(Basis.from_euler(Vector3(0, -rv.x * 0.035, -hx.x * 0.45)), Vector3.ZERO); z["BrazoI"].transform = rep["BrazoI"] * Transform3D(Basis.from_euler(Vector3(0, rv.x * 0.035, hx.x * 0.45)), Vector3.ZERO); z["Cola"].transform = rep["Cola"] * Transform3D(Basis.from_euler(Vector3(hx.x * 1.2 - 0.06 * absf(sin(reloj * 2.0)) - fl * (1.5 + 0.35 * sin(reloj * 38.0)), sin(reloj * 1.3) * 0.18 + hx.y, 0)), Vector3.ZERO); for l in "DI": z["Oreja" + l].transform = rep["Oreja" + l] * Transform3D(Basis.from_euler(Vector3(hx.x * 0.8 + fl * (0.9 + 0.3 * sin(reloj * 43.0)), 0, (0.5 if l == "D" else -0.5) * (absf(hx.x) + fl * (1.6 + 0.4 * sin(reloj * 35.0 + (1.0 if l == "D" else 0.0)))))), Vector3.ZERO)
func _globo(g: Dictionary, t: float) -> void:
	for n in globos: globos[n][0].visible = false
	for q in g.get("globos", []):
		var s := t - float(q[0]); var dura := float(q[1]); var tx := str(q[2]); var gr: bool = q[3]; var tam := float(q[5]) if q.size() > 5 else 1.0
		if s < 0.0 or s >= dura + 0.16: continue
		if not globos.has(tx):
			var px := 0.0050 * tam * (1.0 if gr else 0.86); var ts := fuente.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 64); var mi := Vector2(maxf(ts.x * (1.62 if gr else 1.50) + 70.0, 230.0), 330.0 if gr else 270.0); var nodo := Node3D.new(); var caja := MeshInstance3D.new(); var ma := StandardMaterial3D.new(); var qu := QuadMesh.new(); var le := Label3D.new()
			ma.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ma.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; ma.albedo_texture = ImageTexture.create_from_image(Image.load_from_file(JUEGO + ("arte/efectos/globo_grito.png" if gr else "arte/efectos/globo_charla.png"))); ma.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; ma.billboard_keep_scale = true; ma.disable_fog = true; ma.no_depth_test = true; ma.render_priority = 20
			qu.size = mi * px; qu.center_offset = Vector3(0, mi.y * px * 0.5, 0); caja.mesh = qu; caja.material_override = ma; caja.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; nodo.add_child(caja)
			le.font = fuente; le.font_size = 64; le.text = tx; le.modulate = Color(0.80, 0.10, 0.13) if gr else Color(0.15, 0.12, 0.24); le.outline_size = 0; le.pixel_size = px; le.billboard = BaseMaterial3D.BILLBOARD_ENABLED; le.no_depth_test = true; le.shaded = false; le.render_priority = 21; le.offset = Vector2(0, mi.y * 0.60 + 4.0); nodo.add_child(le); get_root().add_child(nodo); globos[tx] = [nodo]
		var n3: Node3D = globos[tx][0]; n3.visible = true; var k := 1.0
		if s < 0.22: var u := s / 0.22 - 1.0; k = maxf(0.01, 1.0 + 2.7 * u * u * u + 1.7 * u * u)
		elif s > dura: k = maxf(0.01, 1.0 - (s - dura) / 0.16)
		n3.global_position = bicho.position + bicho.basis.z.normalized() * (float(q[6]) if q.size() > 6 else 0.0) + Vector3.UP * (float(q[4]) + 0.03 * sin(s * 3.0)); n3.scale = Vector3.ONE * k * clampf(cam.global_position.distance_to(n3.global_position) / 9.0, 0.5, 2.2)
func _pueblo(g: Dictionary) -> void:
	var L: Dictionary = g.get("casas", {})
	for n in ["Lena", "Chanchito"]: (get_root().find_child(n, true, false) as Node3D).visible = not g.has("viaje")      # que nada estorbe por donde lo manda el soplido
	for n in casas:
		var q = L.get(n, FONDO[n]); casas[n].visible = q != null
		if q != null: casas[n].position = Vector3(q[0], 0.05, q[1]); casas[n].rotation.y = deg_to_rad(q[2])
func _guion(cfg: Dictionary) -> void:
	var n := 0; var antes: Array = cfg["guion"][0]["cam"]; var desde: int = int(cfg.get("desde", 0)); var hasta: int = int(cfg.get("hasta", 1 << 30)); var previa := ""; var seguido := Vector3.ZERO; var fov0 := 28.0
	for g in cfg["guion"]:
		var vel: float = float(g.get("vel", 1.0)); var dur: float = float(g["t1"]) - float(g["t0"]); var cuadros := int(floor(dur * 30.0 / vel + 0.5 + 1e-9)); var c: Array = g["cam"]; var c2: Array = g.get("cam2", c); var gira: float = float(g.get("gira", 0.0)); var an := str(g["anim"]); var de: Array = g.get("de", [0, 0, 0]); var a: Array = g.get("a", de); var largo: float = ap.get_animation(an).length; var paso := false; var fov1 := float(g.get("fov", 28.0))
		ap.play(an, float(g.get("mezcla", 0.12)) if previa != "" and not g.has("corte") else 0.0); ap.seek(float(g["t0"]), false)
		bicho.position = Vector3(de[0], 0, de[1]); bicho.rotation.y = deg_to_rad(de[2]); previa = an
		if g.has("corte") or n == 0 or g.has("luces"): _luces(g)
		for k in cuadros:
			var t: float = float(g["t0"]) + k / 30.0 * vel; ap.advance(1.0 / 30.0 * vel if k > 0 else 0.0); reloj += 1.0 / 30.0
			if not paso and ap.get_animation(an).loop_mode == Animation.LOOP_NONE and t >= largo - 1e-4: paso = true; ap.play(str(g.get("luego", "Idle")), 0.10); previa = ""
			var u: float = float(k) / maxf(1.0, cuadros - 1.0); var s: float = u if g.has("parejo") else u * u * (3 - 2 * u); bicho.position = Vector3(lerpf(de[0], a[0], s), 0.0, lerpf(de[1], a[1], s)); bicho.rotation.y = lerp_angle(deg_to_rad(de[2]), deg_to_rad(a[2]), s)
			for q in g.get("tiembla", []): if t >= float(q[0]) and t - vel / 30.0 < float(q[0]): tem = maxf(tem, float(q[1]))
			tem *= 0.86; _muneco(g, t, 1.0 / 30.0, vel); _pueblo(g); _alumbra(_valor(g["luz"], t) if g.has("luz") else 1.0); var vi := _valor(g["viento"], t) if g.has("viento") else 0.0; _nieva(1.0 / 30.0, Vector3(0.30, -0.85, 0.12) + bicho.basis.z * vi)
			var obj := Vector3(bicho.position.x, 0, bicho.position.z) if g.has("sigue") else Vector3.ZERO; seguido = obj if k == 0 and g.has("corte") else seguido.lerp(obj, 0.30 if g.has("sigue") else 0.2)
			if n >= desde and n < hasta and n % int(cfg.get("cada", 1)) == 0 and (not cfg.has("solo") or cfg["solo"].has(float(n)) or cfg["solo"].has(n)):
				var w := 1.0 if g.has("corte") else clampf(k / 14.0, 0, 1); w = w * w * (3 - 2 * w); var su := u * u * (3 - 2 * u); var q := []
				for y in 6: q.append(lerpf(float(antes[y]), lerpf(float(c[y]), float(c2[y]), su), w))
				cam.fov = lerpf(fov0, fov1, w); q[0] += (0.0 if g.has("fijo") else 0.03 * sin(n / 30.0 * 0.5)) + gira * k / 30.0; q[3] += seguido.x; q[5] += seguido.z; _camara(q); _globo(g, t); await RenderingServer.frame_post_draw
				get_root().get_texture().get_image().save_jpg("%s/%s_%04d.jpg" % [cfg["salida"], cfg["prefijo"], n], 0.94)
			n += 1
		antes = c2.duplicate(); antes[0] = float(c2[0]) + gira * cuadros / 30.0; fov0 = fov1
	print("cuadros ", n)
