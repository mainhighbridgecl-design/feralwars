extends SubViewportContainer
## Una única pose por retrato. Se suspende al salir de la pantalla.
const Razas := preload("res://juego3d/jugador/razas.gd")
var pivote := Node3D.new()
var vp := SubViewport.new()
var manual := 0.0
var arrastre := false

## clase: la que eligió ("" = la de siempre de su raza).
func preparar(raza: String, sexo: String, tam: Vector2, interactivo := true, cara := {}, clase := "") -> void:
	custom_minimum_size = tam
	size = tam
	stretch = true
	mouse_filter = MOUSE_FILTER_STOP if interactivo else MOUSE_FILTER_IGNORE
	vp.size = Vector2i(tam)
	vp.transparent_bg = true
	vp.own_world_3d = true
	add_child(vp)
	vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	vp.add_child(pivote)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 2.4
	cam.position = Vector3(0, 1.65, 5)
	cam.rotation.x = -0.145
	vp.add_child(cam)
	var luz := DirectionalLight3D.new()
	luz.rotation = Vector3(-0.65, -0.45, 0)
	luz.light_energy = 1.35
	vp.add_child(luz)
	var relleno := DirectionalLight3D.new()
	relleno.rotation = Vector3(0.18, 1.1, 0)
	relleno.light_color = Color("aacfff")
	relleno.light_energy = 0.58
	vp.add_child(relleno)
	mostrar(raza, sexo, cara, clase)

func mostrar(raza: String, sexo: String, cara := {}, clase := "") -> void:
	var ruta := "res://arte3d/personajes/%s/quieto.glb" % Razas.carpeta(raza, sexo)
	for n in pivote.get_children():
		n.queue_free()
	if Razas.Vivo.tiene(raza, sexo) or (clase != "" and clase != Razas.Clases.de_siempre(raza)):
		Razas.cargar_modelos(raza, pivote, sexo, cara, clase)
		pivote.rotation.y = -0.45
		return
	if not ResourceLoader.exists(ruta):
		return
	var actor := (load(ruta) as PackedScene).instantiate()
	pivote.add_child(actor)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
	for m in actor.find_children("*", "MeshInstance3D", true, false):
		m.material_override = mat
	pivote.rotation.y = -0.45

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		arrastre = e.pressed
	if e is InputEventScreenDrag or (e is InputEventMouseMotion and arrastre):
		pivote.rotation.y += e.relative.x * 0.015
		manual = 3.0

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	manual = maxf(0.0, manual - delta)
	if manual <= 0.0 and not arrastre:
		pivote.rotation.y += delta * 0.48
