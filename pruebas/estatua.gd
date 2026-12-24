extends "res://pruebas/raton_ladron.gd"
## Un modelo nuevo (.glb con sus clips) parado en el lugar del mapa donde va a vivir, al lado del Maine Coon. Para elegir el diseño antes de meterlo al juego.
##   graba_godot.py fotos pruebas/estatua.tscn 1200x900 MUNDO=1 QUIEN=salamandra_lava LUGAR=1 MODELO=/ruta.glb FOTOS=/carpeta "TOMAS=giro:altura:dist:y:fov:x:z:clip@seg:gato,..."
## giro 0 = de frente. gato = 0 (sin gato) o x/z/hacia dónde mira, en bloques y grados desde el monstruo. HORA = 0..1, GIRO = grados que gira el monstruo en el lugar, TALLA, SACA=x/z (corre el punto).

const PIEL := """shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec3 base = vec3(0.5);
uniform vec3 emis = vec3(0.0);
uniform float metal = 0.0;
uniform float rug = 0.8;
uniform vec3 rebote : source_color = vec3(1.0, 0.86, 0.66);
varying float arriba;
void vertex() { arriba = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y; }
void fragment() {
	float rim = pow(1.0 - clamp(dot(normalize(VIEW), normalize(NORMAL)), 0.0, 1.0), 2.5);
	ALBEDO = COLOR.rgb * base;
	ROUGHNESS = rug;
	METALLIC = metal;
	SPECULAR = 0.4;
	EMISSION = emis + (length(emis) > 0.6 ? vec3(0.0) : vec3(1.0, 0.8, 0.5) * rim * 0.13 + ALBEDO * rebote * 0.62 * mix(1.0, 0.33, smoothstep(-0.2, 0.9, arriba)));
}
"""
var estatua: Node3D = null
var animador: AnimationPlayer = null
var reposo := {}                      # cómo está cada pieza en el modelo: lo que un clip no mueve vuelve ahí al cambiar de clip


func _ready() -> void:
	seed(7)
	quien = OS.get_environment("QUIEN") if OS.get_environment("QUIEN") != "" else quien
	_luz()
	if OS.get_environment("MUNDO") != "":
		_mundo_real()
	else:
		_suelo()
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.make_current()
	add_child(capa)
	capa.add_child(control)
	if OS.get_environment("PLANO") != "":          # alturas del terreno alrededor, para buscar un claro parejo
		for z in range(-14, 26):
			var fila := ""
			for x in range(-22, 23):
				var cel := Vector2i(floori(centro.x) + x, floori(centro.z) + z)
				fila += "%4d" % roundi(arena.superficie(cel)) + ("~" if arena.es_agua_o_lava(cel) else " ")
			print("%4d|" % z, fila)
		get_tree().quit()
		return
	var sc := OS.get_environment("SACA").split("/", false)
	if sc.size() == 2: centro = _piso(centro + Vector3(float(sc[0]), 0, float(sc[1])))
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.vida = 100000000.0
	actor.mundo = arena
	estatua = _modelo(OS.get_environment("MODELO"))
	arena.add_child(estatua)
	estatua.global_position = centro
	estatua.rotation.y = deg_to_rad(float(OS.get_environment("GIRO")))
	if OS.get_environment("TALLA") != "": estatua.scale = Vector3.ONE * float(OS.get_environment("TALLA"))
	for ap in estatua.find_children("*", "AnimationPlayer", true, false): animador = ap
	for x: Node3D in estatua.find_children("*", "Node3D", true, false): reposo[x] = x.transform
	if OS.get_environment("PELI") != "":
		await _peli(OS.get_environment("PELI"))
	else:
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
	get_tree().quit()


## Graba un clip en bucle dando media vuelta despacio:  graba_godot.py video pruebas/estatua.tscn salida.avi 1280x720 ... PELI=clip:segundos:giro de:giro a:altura:dist:y:fov:x:z:gato
func _peli(de: String) -> void:
	var q := de.split(":")
	var g := q[10].split("/") if q.size() > 10 else PackedStringArray(["0"])
	actor.colocar(_piso(centro + (Vector3(float(g[0]), 0, float(g[1])) if g.size() > 1 else Vector3(-40, 0, 0))))
	actor._angulo = deg_to_rad(float(g[2])) if g.size() > 2 else 0.0
	actor.modelo.rotation.y = actor._angulo
	animador.get_animation(q[0]).loop_mode = Animation.LOOP_LINEAR
	animador.play(q[0])
	cam.fov = float(q[7])
	var t := 0.0
	while t < float(q[1]):
		var u := smoothstep(0.0, 1.0, t / float(q[1]))
		_mirar(centro + Vector3(float(q[8]), float(q[6]), float(q[9])), deg_to_rad(lerpf(float(q[2]), float(q[3]), u)), deg_to_rad(float(q[4])), float(q[5]))
		await get_tree().process_frame
		t += get_process_delta_time()


## Carga el .glb y le pone la luz tibia del piso que llevan las criaturas facetadas en el juego.
func _modelo(ruta: String) -> Node3D:
	var doc := GLTFDocument.new()
	var est := GLTFState.new()
	doc.append_from_file(ruta, est)
	var n: Node3D = doc.generate_scene(est)
	var sh := Shader.new()
	sh.code = PIEL
	var hechos := {}
	for x: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		x.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
		for i in x.mesh.get_surface_count():
			var o := x.mesh.surface_get_material(i) as StandardMaterial3D
			if o == null: continue
			if not hechos.has(o):
				var m := ShaderMaterial.new()
				m.shader = sh
				var c := o.albedo_color
				m.set_shader_parameter("base", Vector3(c.r, c.g, c.b))                    # igual que facetado.gdshader: el color va tal cual, el sol del juego lo multiplica
				if o.emission_enabled:
					var e := o.emission
					var fuerte: bool = maxf(e.r, maxf(e.g, e.b)) > 0.9
					e = (e if fuerte else e.srgb_to_linear()) * o.emission_energy_multiplier
					m.set_shader_parameter("emis", Vector3(e.r, e.g, e.b))
					if fuerte: m.set_shader_parameter("base", Vector3.ONE * 0.12)
				m.set_shader_parameter("metal", o.metallic)
				m.set_shader_parameter("rug", o.roughness)
				hechos[o] = m
			x.set_surface_override_material(i, hechos[o])
	for ap: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false): _con_reposo(ap)
	return n


## Lo que un clip no mueve tiene que quedar en su lugar del modelo. Godot lo manda a cero si otro clip sí lo mueve, así que a cada clip se le
## agregan las pistas que le faltan, quietas en el reposo.
func _con_reposo(ap: AnimationPlayer) -> void:
	var lib := ap.get_animation_library("")
	var raiz := ap.get_node(ap.root_node)
	var todas := {}
	var tiene := {}
	for c in lib.get_animation_list():
		var a := lib.get_animation(c)
		tiene[c] = {}
		for i in a.get_track_count():
			var clave := "%s|%d" % [a.track_get_path(i), a.track_get_type(i)]
			tiene[c][clave] = true
			if not todas.has(clave): todas[clave] = [a.track_get_path(i), a.track_get_type(i), raiz.get_node_or_null(a.track_get_path(i))]
	for c in tiene:
		var a := lib.get_animation(c)
		for clave in todas:
			var q: Array = todas[clave]
			if tiene[c].has(clave) or q[2] == null: continue
			var t := a.add_track(q[1])
			a.track_set_path(t, q[0])
			match q[1]:
				Animation.TYPE_POSITION_3D: a.position_track_insert_key(t, 0.0, q[2].position)
				Animation.TYPE_ROTATION_3D: a.rotation_track_insert_key(t, 0.0, q[2].quaternion)
				Animation.TYPE_SCALE_3D: a.scale_track_insert_key(t, 0.0, q[2].scale)


func _process(_delta: float) -> void:
	pass


func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var g := q[8].split("/") if q.size() > 8 else PackedStringArray(["0"])
		actor.colocar(_piso(centro + (Vector3(float(g[0]), 0, float(g[1])) if g.size() > 1 else Vector3(-40, 0, 0))))
		actor._angulo = deg_to_rad(float(g[2])) if g.size() > 2 else 0.0
		actor.modelo.rotation.y = actor._angulo
		if animador and q.size() > 7 and "@" in q[7]:
			animador.stop()
			for x: Node3D in reposo: x.transform = reposo[x]
			animador.play(q[7].get_slice("@", 0))
			animador.seek(float(q[7].get_slice("@", 1)), true)
			animador.pause()
		for i in 5: await get_tree().process_frame
		cam.fov = float(q[4]) if q.size() > 4 else 40.0
		_mirar(centro + Vector3(float(q[5]) if q.size() > 5 else 0.0, float(q[3]), float(q[6]) if q.size() > 6 else 0.0), deg_to_rad(float(q[0])), deg_to_rad(float(q[1])), float(q[2]))
		await ultimo.listo
		await _sacar("%s/f_%03d.png" % [carpeta, n])
		n += 1
