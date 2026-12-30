extends Node
## Prueba local. OUT permite guardar capturas sin entrar al servidor.
const PanelEquipo := preload("res://juego/hud/panel_progreso.gd")
const Tema := preload("res://juego/hud/tema_ui.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const RAZA := "gato_maine_coon"
var salida := OS.get_environment("OUT")


func _ready() -> void:
	var p := Progresion.nueva(RAZA)
	var catalogo: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Progresion.RUTA_EQUIPO))
	assert(catalogo.slots == Progresion.SLOTS_EQUIPO)
	for o in catalogo.objetos:
		if p.casa() in o.razas and o.rareza == "legendario":
			p.equipo[o.slot] = o.id
	assert(p.equipo.size() == 5)
	var antiguo := Progresion.nueva(RAZA, p.a_diccionario())
	assert(antiguo.equipo == p.equipo)
	p.bolsa = {"mat_1_a": 36, "mat_1_b": 18}
	for o in p.piezas_forjables(1):
		if not o.get("accesorio", false):
			continue
		assert(Progresion.icono(o.id) != null)
		assert(p.forjar(o.id))
		assert(not p.equipar_objeto(o.id, "arma") and p.inventario.has(o.id))
		var destino: String = o.slot
		if o.slot in Progresion.ANILLOS:
			destino = "anillo_2" if o.slot == "anillo_1" else "anillo_1"
		assert(p.equipar_objeto(o.id, destino))
	assert(p.cuantos("mat_1_a") == 0 and p.cuantos("mat_1_b") == 0)
	assert(p.equipo.size() == 14 and p.inventario.is_empty())
	assert(not p.forjar("viaje_anillo_1"))
	var recarga := Progresion.nueva(RAZA, JSON.parse_string(JSON.stringify(p.a_diccionario())))
	assert(recarga.equipo == p.equipo and recarga.stats_equipo() == p.stats_equipo())
	assert(recarga.quitar_objeto("anillo_2"))
	assert(recarga.equipar_objeto("viaje_anillo_1"))
	assert(recarga.equipo.anillo_2 == "viaje_anillo_1")
	assert(p.rarezas_puestas().anillo_1 == "anillo_2" and p.rarezas_puestas().anillo_2 == "anillo_1")
	if salida.is_empty():
		_verificar_modelos(p.rarezas_puestas())
	var limite := Progresion.nueva(RAZA)
	assert(limite.recibir_objeto("viaje_anillo_1") == "equipado")
	assert(limite.recibir_objeto("viaje_anillo_1") == "equipado")
	assert(limite.recibir_objeto("casco_pesado_normal") == "equipado")
	for i in Progresion.INVENTARIO_MAX:
		assert(limite.recibir_objeto("viaje_anillo_2") == "guardado")
	assert(not limite.quitar_objeto("anillo_2"))
	assert(limite.recibir_objeto("casco_pesado_superior") == "lleno")
	assert(limite.equipo.casco == "casco_pesado_normal")
	assert(limite.equipar_objeto("viaje_anillo_2", "anillo_2"))
	assert(limite.inventario.size() == 40 and limite.inventario.count("viaje_anillo_1") == 1)
	for obj in p.piezas_forjables(1):
		if obj.get("accesorio", false) or obj.rareza in ["superior", "epico"]:
			p.inventario.append(obj.id)
	p.bolsa = {"mat_1_a": 8, "mat_1_b": 4}
	Tema.cargar()
	for oscuro in [false, true]:
		Tema.oscuro = oscuro
		var panel := PanelEquipo.new()
		panel.progreso = p
		panel.raza_juego = RAZA
		panel.raza_clase = "Maine Coon · Guerrero"
		panel.abrir(2)
		add_child(panel)
		var c := panel._contenido
		await get_tree().process_frame
		var rects := []
		assert(c.find_children("Inv_*", "TextureButton", false, false).size() == 40)
		for slot in Progresion.SLOTS_EQUIPO:
			var rect: Rect2 = c.get_node("Slot_" + slot).get_rect()
			assert(Rect2(Vector2.ZERO, c.size).encloses(rect))
			assert(not rect.intersects(c.get_node("Arco").get_rect()))
			for otro in rects:
				assert(not rect.intersects(otro))
			rects.append(rect)
		assert(c.find_children("Viaje_*", "MeshInstance3D", true, false).size() == 10)
		await _captura("oscuro" if oscuro else "equipo")
		c.get_node("Slot_anillo_2").pressed.emit()
		assert(panel._indices_visibles().size() == 2)
		c.get_node("Inv_1").pressed.emit()
		assert(panel._sel_objeto.id == "viaje_anillo_2")
		await _captura("comparar" if oscuro else "anillos")
		c.get_node("FichaObjeto/BotonEquipar").pressed.emit()
		assert(p.equipo.anillo_2 == "viaje_anillo_2" and p.equipo.anillo_1 == "viaje_anillo_2")
		c.get_node("FichaObjeto/BotonQuitar").pressed.emit()
		assert(not p.equipo.has("anillo_2") and p.equipo.size() == 13)
		assert(p.equipar_objeto("viaje_anillo_1"))
		c.get_node("VerTodo").pressed.emit()
		assert(panel._indices_visibles().size() == p.inventario.size())
		panel.abrir(4)
		for i in 3:
			c.get_node("GrupoForja_%d" % i).pressed.emit()
			for slot in PanelEquipo.GRUPOS_FORJA.values()[i]:
				c.get_node("Forja_" + slot).pressed.emit()
				assert(Progresion.objeto(panel._sel_forja).slot == slot)
		await _captura("joyas" if oscuro else "forja")
		c.get_node("Tramo_2").pressed.emit()
		assert(c.has_node("Forja_casco") and not c.has_node("GrupoForja_1"))
		remove_child(panel)
		panel.queue_free()
		await get_tree().process_frame
	print("INVENTARIO OK · 14 ranuras · 40 espacios · guardado, forja, límites, anillos y temas")
	get_tree().quit()


func _verificar_modelos(eq: Dictionary) -> void:
	var total := 0
	for raza in Razas.DATOS:
		for sexo in Razas.SEXOS:
			if not Razas.es_vivo(raza, sexo):
				continue
			var padre := Node3D.new()
			Razas.cargar_modelos_equipo(raza, padre, eq, null, sexo)
			var accesorios := padre.find_children("Viaje_*", "MeshInstance3D", true, false)
			assert(accesorios.size() == 10)
			for pieza in accesorios:
				var soporte := pieza.get_parent() as BoneAttachment3D
				assert(soporte != null and soporte.bone_idx >= 0 and pieza.mesh.get_surface_count() == 1)
			total += 1
			padre.free()
	for raza in ["perro_rottweiler", "gato_angora"]:
		var padre := Node3D.new()
		var cuadros := Razas.cargar_modelos_equipo(raza, padre, eq)
		for cuadro in cuadros:
			assert(cuadro.get_node("Accesorios").get_child_count() == 10)
		var descanso := preload("res://juego3d/jugador/pose_ociosa.gd").new()
		descanso.preparar(cuadros[0], raza)
		assert(descanso.find_children("Viaje_*", "MeshInstance3D", true, false).size() == 10)
		descanso.free()
		padre.free()
	print("Accesorios en %d modelos con esqueleto y dos razas por cuadros" % total)


func _captura(nombre: String) -> void:
	if salida.is_empty():
		return
	for i in 13:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	assert(get_viewport().get_texture().get_image().save_png(salida.path_join(nombre + ".png")) == OK)
