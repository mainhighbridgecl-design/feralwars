extends Node
## Ejecutar desde la raíz con godot --headless res://pruebas/astra.tscn
const Mundo := preload("res://juego3d/mundo/mundo_zonas.gd")
const Monstruos := preload("res://juego3d/combate/monstruos.gd")
const Jugador := preload("res://juego3d/jugador/jugador3d.gd")
const Calidad := preload("res://juego3d/ambiente/calidad_auto.gd")
const Isla := preload("res://juego3d/escenas/fondo_entrada.gd")

func _ready() -> void:
	var m := Mundo.new()
	m._ocupado[Vector4i(24, 0, 0, 3)] = 0
	assert(m._contacto(21, 0, 0, 3, 3, 1) == 50)
	assert(m._contacto(21, 0, 0, 3, 3, 0) == 0)
	m._losa_en[Vector2i(24, 0)] = [3, 1, 0]
	assert(m._contacto(21, 0, 0, 3, 3, 0) == 50)
	m._ocupado[Vector4i(21, 3, -3, 3)] = 0
	assert(m._contacto(21, 0, 3, 3, 1, 0) == 52)
	assert(m._contacto(21, 0, 3, 3, 1, 1) == 54)
	assert(m._contacto(21, 0, 3, 3, 1, 3) == 0)
	m.free()
	var isla := Isla.new()
	add_child(isla)
	var rio: MeshInstance3D = isla.get_node("Rio")
	var uv2: PackedVector2Array = rio.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]
	var hay_orilla := false
	for uv in uv2:
		if uv.y > 16.0:
			hay_orilla = true
	assert(hay_orilla)
	isla.free()
	var mons := Monstruos.new()
	add_child(mons)
	var total := 0
	var maximo := 0
	var puntos: Array = mons._puntos
	assert(not puntos.is_empty())
	for origen in puntos:
		var pj := Vector2(origen.x, origen.z)
		var ids := mons._candidatos(pj)
		total += ids.size()
		maximo = maxi(maximo, ids.size())
		for k in puntos.size():
			var p: Dictionary = puntos[k]
			if pj.distance_to(Vector2(p.x, p.z)) < mons.CERCA:
				assert(ids.has(k))
	mons._vivos[0] = true
	assert(mons._candidatos(Vector2(-50000, 50000)) == [0])
	mons.free()
	print("ASTRA OK | puntos %d | media %.2f | máximo %d" % [puntos.size(), float(total) / puntos.size(), maximo])
	get_tree().quit()
