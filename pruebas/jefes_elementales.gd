extends Node3D
## Galería de los 18 jefes elementales (todavía no tienen lugar en el mundo).
## Abrir pruebas/jefes_elementales.tscn y darle F6.
##   ← / →   anterior / siguiente (cada uno entra con su evento)
##   Espacio repetir la entrada      F  furia      G  golpe      X  derrota
##   C       calidad (0 = máxima, 3 = celular viejo)
##   Arrastrar con el mouse = girar la cámara · rueda = acercar / alejar · A = la cámara gira sola (sí / no)
const JefeElemental := preload("res://juego3d/jefes/jefe_elemental.gd")

var cam := Camera3D.new()
var jefe: Node3D = null
var lista := PackedStringArray()
var indice := 0
var calidad := 0
var ang := 0.6
var alt := 0.32
var dist := 11.0
var auto_giro := true
var te_mira := false
var marca := Node3D.new()                 # punto a la altura del suelo bajo la cámara: lo que mira el jefe
var arrastrando := false
var info := Label.new()
var ayuda := Label.new()


func _ready() -> void:
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("070a14")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("8a96c8")
	e.ambient_light_energy = 0.35
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.glow_enabled = true
	e.glow_intensity = 0.75
	e.glow_strength = 1.0
	e.glow_bloom = 0.08
	e.glow_hdr_threshold = 0.95
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.fog_enabled = true
	e.fog_light_color = Color("101626")
	e.fog_density = 0.012
	amb.environment = e
	add_child(amb)
	var luna := DirectionalLight3D.new()
	luna.rotation_degrees = Vector3(-50, -35, 0)
	luna.light_color = Color("b8c6ff")
	luna.light_energy = 0.45
	luna.shadow_enabled = true
	luna.directional_shadow_max_distance = 40.0
	add_child(luna)
	var piso := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(80, 80)
	piso.mesh = plano
	var mp := StandardMaterial3D.new()
	mp.albedo_color = Color("1a1d26")
	mp.roughness = 0.95
	piso.material_override = mp
	add_child(piso)
	add_child(cam)
	add_child(marca)
	cam.fov = 50.0
	cam.far = 200.0
	cam.current = true
	var capa := CanvasLayer.new()
	add_child(capa)
	info.position = Vector2(24, 18)
	info.add_theme_font_size_override("font_size", 26)
	info.add_theme_color_override("font_outline_color", Color.BLACK)
	info.add_theme_constant_override("outline_size", 6)
	capa.add_child(info)
	ayuda.position = Vector2(24, 64)
	ayuda.add_theme_font_size_override("font_size", 16)
	ayuda.modulate = Color(1, 1, 1, 0.75)
	ayuda.text = "← →  cambiar jefe    Espacio  repetir entrada    F  furia    G  golpe    X  derrota    C  calidad    A  cámara automática    B  el jefe te sigue con la mirada\nArrastrar = girar · rueda = zoom"
	capa.add_child(ayuda)
	lista = JefeElemental.ids()
	if lista.is_empty():
		info.text = "No hay jefes: falta juego/datos/jefes_elementales.json (herramientas/exportar_jefes.py)"
		return
	_mostrar(0)


func _mostrar(i: int) -> void:
	indice = wrapi(i, 0, lista.size())
	if jefe != null and is_instance_valid(jefe):
		jefe.queue_free()
	jefe = JefeElemental.new()
	add_child(jefe)
	jefe.preparar(lista[indice])
	jefe.poner_calidad(calidad)
	jefe.objetivo = marca if te_mira else null
	jefe.aparecer()
	var d: Dictionary = jefe.datos
	dist = float(d.get("alto", 4.0)) * 1.7 + float(d.get("radio", 1.5)) * 2.2 + 2.0
	info.text = "%d / %d   %s, %s   ·   %s   ·   calidad %d" % [indice + 1, lista.size(), d.get("nombre", ""),
			d.get("titulo", ""), d.get("nombre_elemento", ""), calidad]


func _process(delta: float) -> void:
	if auto_giro and not arrastrando:
		ang += delta * 0.18
	var alto := 4.0
	if jefe != null and is_instance_valid(jefe):
		alto = float(jefe.datos.get("alto", 4.0))
	var centro := Vector3(0, alto * 0.45, 0)
	cam.position = centro + Vector3(cos(ang) * cos(alt), sin(alt), sin(ang) * cos(alt)) * dist
	cam.look_at(centro, Vector3.UP)
	marca.position = Vector3(cam.position.x, 0.0, cam.position.z)


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		var b := ev as InputEventMouseButton
		if b.button_index == MOUSE_BUTTON_LEFT:
			arrastrando = b.pressed
		elif b.button_index == MOUSE_BUTTON_WHEEL_UP and b.pressed:
			dist = maxf(3.0, dist * 0.9)
		elif b.button_index == MOUSE_BUTTON_WHEEL_DOWN and b.pressed:
			dist = minf(60.0, dist * 1.1)
	elif ev is InputEventMouseMotion and arrastrando:
		var mm := ev as InputEventMouseMotion
		ang += mm.relative.x * 0.006
		alt = clampf(alt + mm.relative.y * 0.004, -0.05, 1.3)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match (ev as InputEventKey).keycode:
			KEY_RIGHT:
				_mostrar(indice + 1)
			KEY_LEFT:
				_mostrar(indice - 1)
			KEY_SPACE:
				jefe.aparecer()
			KEY_F:
				jefe.poner_furia(0.0 if jefe.furia > 0.5 else 1.0, true)
			KEY_G:
				jefe.golpe(true)
			KEY_X:
				jefe.desaparecer(false)
			KEY_C:
				calidad = (calidad + 1) % 4
				jefe.poner_calidad(calidad)
				_mostrar(indice)
			KEY_A:
				auto_giro = not auto_giro
			KEY_B:
				te_mira = not te_mira
				jefe.objetivo = marca if te_mira else null
