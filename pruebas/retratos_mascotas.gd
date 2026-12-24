extends Node3D
## Saca la foto de la cara de cada mascota para su botón y su pantalla: arte/hud/mascotas/<id>.png (fondo transparente).
## La corre herramientas/retratos_mascotas.py, que las recorta en redondo. SOLO=lumisan, GESTO=alegria y CUADROS=40 sirven para probar otra cara.

const Catalogo := preload("res://juego3d/mascotas/catalogo.gd")
const LADO := 768
## Hacia dónde mira la cámara: altura del centro, ancho que entra en la foto, giro (grados), inclinación, corrido a lo ancho y adelante.
const TOMA := {"bastionte": [0.95, 1.10, 30.0, 6.0, 0.13, 0.57], "lumisan": [1.13, 1.68, 26.0, 4.0, 0.05, 0.56], "zarpamiel": [0.77, 0.98, 28.0, 6.0, 0.03, 0.39],
		"cromante": [0.86, 0.98, 30.0, 5.0, 0.03, 0.32], "astarco": [1.98, 1.50, 32.0, 2.0, 0.08, 0.51]}
const GESTO := {"bastionte": &"idle", "lumisan": &"flotar", "zarpamiel": &"idle", "cromante": &"idle", "astarco": &"idle"}


func _ready() -> void:
	var a := OS.get_environment("SALIDA")
	for id in TOMA:
		if OS.get_environment("SOLO") != "" and OS.get_environment("SOLO") != id: continue
		await _una(id, a)
	get_tree().quit()


func _una(id: String, carpeta: String) -> void:
	seed(11)                                                # siempre la misma foto (y con los ojos abiertos)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.size = Vector2i(LADO, LADO)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.background_mode = Environment.BG_CLEAR_COLOR
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.80, 0.80, 0.92)
	amb.environment.ambient_light_energy = 0.85
	vp.add_child(amb)
	for l in [[Vector3(-38, 38, 0), 1.25, Color(1.0, 0.95, 0.86)], [Vector3(-14, -128, 0), 0.8, Color(0.72, 0.80, 1.0)]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = l[0]
		s.light_energy = l[1]
		s.light_color = l[2]
		vp.add_child(s)
	var m := Catalogo.nueva(id)
	m.calidad = 0
	vp.add_child(m)
	m.con_sonido = false
	if "se_entretiene" in m: m.se_entretiene = false
	if OS.get_environment("VER") != "": print(m.anim.get_animation_list())
	var gesto: StringName = StringName(OS.get_environment("GESTO")) if OS.get_environment("GESTO") != "" else GESTO[id]
	m.anima(gesto, 0.0)
	var t: Array = TOMA[id]
	var cam := Camera3D.new()
	cam.fov = 26.0
	var centro := Vector3(t[4], t[0], t[5])
	var lejos: float = t[1] * 0.5 / tan(deg_to_rad(13.0))
	vp.add_child(cam)
	cam.position = centro + Vector3(0, 0, lejos).rotated(Vector3.RIGHT, deg_to_rad(-t[3])).rotated(Vector3.UP, deg_to_rad(t[2]))
	cam.look_at(centro)
	if "mira_a" in m: m.mira_a = cam
	for i in (int(OS.get_environment("CUADROS")) if OS.get_environment("CUADROS") != "" else 80): await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := vp.get_texture().get_image()
	im.convert(Image.FORMAT_RGBA8)
	im.save_png(carpeta.path_join(id + ".png"))
	print(id, " ", im.get_used_rect())
	vp.queue_free()
