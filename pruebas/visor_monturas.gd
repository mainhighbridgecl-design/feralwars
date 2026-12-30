extends Node
## Verificación de la pestaña, sin cuenta, red ni cambios en partidas reales.
const PanelEquipo := preload("res://juego/hud/panel_progreso.gd")
const Visor := preload("res://juego/hud/visor_montura.gd")
const Tema := preload("res://juego/hud/tema_ui.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
var salida := OS.get_environment("OUT")
var p := Progresion.nueva("gato_maine_coon")
var panel := PanelEquipo.new()
var c: Control


func _ready() -> void:
	Tema.cargar()
	Tema.oscuro = OS.get_environment("TEMA") == "oscuro"
	p.nivel = 45
	p.bolsa = {"mon_pluma_buho": 8, "mon_cresta_gallo": 6, "mon_escama_fuego": 2, "mon_escama_esmeralda": 6}
	p.monturas = ["jabali"]
	p.montura = "jabali"
	panel.progreso = p
	panel.raza_juego = "gato_maine_coon"
	panel.abrir(7)
	add_child(panel)
	c = panel._contenido
	await _esperar(12)
	assert(visor().id == "jabali")
	var inicio := p.a_diccionario().duplicate(true)
	for m in Montura.todas():
		c.get_node("Montura_" + m.id).pressed.emit()
		await _esperar(2)
		var v := visor()
		assert(v.id == m.id and v.animal != null and v.animal.aislado)
		assert(panel._icono_montura(m.id) != null)
		assert(v.animal.patas.size() == 4 and v.animal.jinete == null)
		assert(c.find_children("EscenaMontura", "SubViewport", true, false).size() == 1)
		assert(not v.get_rect().intersects(c.get_node("FichaMontura").get_rect()))
		assert(Rect2(Vector2.ZERO, c.size).encloses(v.get_rect()))
		assert(v.has_node("Volar") == m.vuela and v.has_node("Planear") == m.vuela)
		if m.get("especial", false):
			assert(not c.has_node("FichaMontura/BotonCrearMontura"))
		await _foto(m.id, 3)
		v.get_node("Gesto").pressed.emit()
		assert(v.animal.modo == v.GESTOS[v.especie][1])
		await _esperar(5)
		v.get_node("Trote").pressed.emit()
		_simular(v, 16)
		assert(v._rapidez > 0.0)
		v.get_node("Carrera").pressed.emit()
		_simular(v, 18)
		assert(is_equal_approx(v._rapidez, float(m.velocidad) * 3.0))
		var fase := v.animal.fase
		_simular(v, 3)
		assert(not is_equal_approx(v.animal.fase, fase))
		v.get_node("Pausa").pressed.emit()
		fase = v.animal.fase
		_simular(v, 12)
		assert(v.animal.fase == fase)
		v.get_node("Acercar").pressed.emit()
		assert(v.estado.zoom > 1.0)
		var dedo := InputEventScreenTouch.new()
		dedo.pressed = true
		v._gui_input(dedo)
		var mover := InputEventScreenDrag.new()
		mover.relative = Vector2(67, 0)
		v._gui_input(mover)
		dedo.pressed = false
		v._gui_input(dedo)
		assert(v.estado.giro != v.GIRO_INICIAL)
		v.get_node("Centrar").pressed.emit()
		assert(v.estado.zoom == 1.0 and v.estado.giro == v.GIRO_INICIAL)
		v.get_node("Pausa").pressed.emit()
		v.get_node("Jinete").pressed.emit()
		await _esperar(5)
		assert(v.jinete != null and v.jinete.vivo.montado and v.jinete.vivo.monta_corre)
		await _foto(m.id + "_jinete", 5)
		v.get_node("Jinete").pressed.emit()
		await _esperar(1)
		assert(v.animal.jinete == null and v.jinete == null)
		if m.vuela:
			v.get_node("Volar").pressed.emit()
			_simular(v, 23)
			assert(v.animal.en_aire and v.animal.aleteo > 0.9)
			await _foto(m.id + "_vuelo", 3)
			v.get_node("Planear").pressed.emit()
			_simular(v, 23)
			assert(v.animal.en_aire and v.animal.aleteo < 0.1)
		v.get_node("Gesto").pressed.emit()
		_simular(v, 28)
		assert(v.animal.modo == v.GESTOS[v.especie][1])
		v.get_node("Reposo").pressed.emit()
		_simular(v, 20)
		assert(v._rapidez == 0.0 and v._altura == 0.0)
	assert(p.a_diccionario() == inicio)
	c.get_node("Montura_lince").pressed.emit()
	var actual := visor()
	c.get_node("FichaMontura/Material_mon_pluma_buho").pressed.emit()
	assert(c.has_node("VentanaDonde") and visor() == actual)
	c.get_node("VentanaDonde/CerrarDonde").pressed.emit()
	assert(not c.has_node("VentanaDonde") and visor() == actual)
	c.get_node("FichaMontura/BotonCrearMontura").pressed.emit()
	assert("lince" in p.monturas and p.montura == "jabali" and p.cuantos("mon_pluma_buho") == 2)
	assert(visor() == actual)
	c.get_node("FichaMontura/BotonElegirMontura").pressed.emit()
	assert(p.montura == "lince" and not c.has_node("FichaMontura/BotonElegirMontura"))
	c.get_node("Montura_lobo").pressed.emit()
	assert(c.get_node("FichaMontura/BotonCrearMontura").disabled)
	panel.abrir(2)
	await _esperar(2)
	assert(not c.has_node("VisorMontura"))
	panel.abrir(7)
	await _esperar(2)
	assert(visor().id == "lobo")
	panel.cerrar_panel()
	await get_tree().process_frame
	print("VISOR OK · cuatro modelos, cinco entradas, gestos, ritmos, vuelo, jinete, materiales y selección")
	get_tree().quit()


func visor() -> Visor:
	return c.get_node("VisorMontura") as Visor


func _simular(v: Visor, cuadros: int) -> void:
	for i in cuadros:
		v._process(1.0 / 30.0)


func _esperar(cuadros: int) -> void:
	for i in cuadros:
		await get_tree().process_frame


func _foto(nombre: String, cuadros: int) -> void:
	if salida.is_empty():
		return
	await _esperar(cuadros)
	await RenderingServer.frame_post_draw
	assert(get_viewport().get_texture().get_image().save_png(salida.path_join(nombre + ".png")) == OK)
