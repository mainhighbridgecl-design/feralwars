extends Node3D
## Visor interactivo: godot --path . pruebas/rediseno_vfx.tscn
## Prueba automatizada: godot --headless --path . pruebas/rediseno_vfx.tscn -- --test
const VFX := preload("res://juego3d/habilidades/rediseno_vfx.gd")
const RUTA := "res://juego/datos/rediseno_vfx.json"
var _catalogo: Array
var _efectos: Node3D
var _selector: OptionButton
var _detalle: Label


func _ready() -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
	assert(d is Dictionary and d["estado"] == "prototipo_visual_no_activo")
	_catalogo = d["habilidades"]
	assert(_catalogo.size() == 135)
	_efectos = Node3D.new()
	add_child(_efectos)
	if "--test" in OS.get_cmdline_user_args():
		await _probar()
		return
	_montar_escena()
	_mostrar(0)


func _probar() -> void:
	var ids := {}
	var formas := {}
	for h in _catalogo:
		assert(not ids.has(h["id"]))
		ids[h["id"]] = true
		var p: Dictionary = h["vfx"]
		assert(str(p["forma"]) in VFX.FORMAS)
		assert(VFX.PALETAS.has(p["paleta"]))
		var v := VFX.mostrar(_efectos, Vector3.ZERO, Vector3.FORWARD, p)
		v.set_process(false)
		assert(v.get_child_count() > 0)
		formas[p["forma"]] = true
		for j in 32:
			v._process(0.5)
		await get_tree().process_frame
		assert(not is_instance_valid(v))
	assert(formas.size() == VFX.FORMAS.size())
	print("135 perfiles instanciados y eliminados; ", formas.size(), " formas")
	get_tree().quit()


func _montar_escena() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("101825")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("8faec9")
	env.environment.ambient_light_energy = 0.7
	add_child(env)
	var luz := DirectionalLight3D.new()
	luz.rotation_degrees = Vector3(-55,-35,0)
	luz.light_energy = 1.1
	add_child(luz)
	var cam := Camera3D.new()
	add_child(cam)
	cam.position = Vector3(9,8,12)
	cam.look_at(Vector3(0,0,2))
	cam.current = true
	var piso := MeshInstance3D.new()
	var m := PlaneMesh.new()
	m.size = Vector2(24,24)
	piso.mesh = m
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("263b4b")
	piso.material_override = mat
	add_child(piso)
	# Muñecos de prueba neutros: no sustituyen ningún modelo del juego.
	for p in [Vector3.ZERO, Vector3(0,0,4), Vector3(-2,0,3), Vector3(2,0,3)]:
		var dummy := MeshInstance3D.new()
		dummy.mesh = CapsuleMesh.new()
		dummy.position = p + Vector3.UP
		dummy.scale = Vector3(0.55,1,0.55)
		var color := StandardMaterial3D.new()
		color.albedo_color = Color("b4c5cd") if p == Vector3.ZERO else Color("946f70")
		dummy.material_override = color
		add_child(dummy)
	var capa := CanvasLayer.new()
	add_child(capa)
	var margen := MarginContainer.new()
	margen.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	margen.offset_left = 20
	margen.offset_top = 20
	capa.add_child(margen)
	var panel := VBoxContainer.new()
	margen.add_child(panel)
	_selector = OptionButton.new()
	panel.add_child(_selector)
	for h in _catalogo:
		_selector.add_item("%s · %s · %s" % [h["clase"],h["rama"],h["nombre"]])
	_selector.item_selected.connect(_mostrar)
	var botones := HBoxContainer.new()
	panel.add_child(botones)
	for t in ["Anterior","Repetir","Siguiente"]:
		var b := Button.new()
		b.text = t
		botones.add_child(b)
		b.pressed.connect(func() -> void:
			var i := _selector.selected
			if b.text == "Anterior": i -= 1
			if b.text == "Siguiente": i += 1
			i = posmod(i,_catalogo.size())
			_selector.select(i)
			_mostrar(i))
	_detalle = Label.new()
	_detalle.custom_minimum_size.x = 440
	_detalle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.add_child(_detalle)


func _mostrar(i: int) -> void:
	for n in _efectos.get_children():
		n.queue_free()
	var h: Dictionary = _catalogo[i]
	_detalle.text = "%s\n%s\nPrototipo visual · no aplica daño" % [h["mecanica_diseno"],h["escalado"]]
	VFX.mostrar(_efectos, Vector3.ZERO, Vector3(0,0,1), h["vfx"])
