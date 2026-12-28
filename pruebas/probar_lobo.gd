extends "res://prototipos/lobo/muestra.gd"

func tecla(codigo:Key):
	var e=InputEventKey.new()
	e.pressed=true
	e.keycode=codigo
	_unhandled_input(e)

func _ready():
	if get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name="PruebaLocal"
	super._ready()
	for i in 22:await get_tree().process_frame
	var m=jinete._montura
	assert(m.id=="lobo" and m.nodos.size()==44)
	tecla(KEY_8)
	for i in 76:await get_tree().process_frame
	assert(m.aullido>.97 and m.cerrar>.94 and m.nodos.mandibula.rotation.x>.33)
	tecla(KEY_SPACE)
	for i in 50:await get_tree().process_frame
	assert(abs(jinete.velocity.z-7.8)<.001 and m.aullido<.01)
	var x:float=jinete.position.z
	var fase:float=m.fase
	for i in 60:
		await get_tree().process_frame
		assert(m.estribos.D<.002 and m.estribos.I<.002)
		for pata in m.control_patas.values():assert(pata[1]<.001)
	assert(abs(jinete.position.z-x-7.8)<.001 and abs(wrapf(m.fase-fase,-.5,.5))<.001)
	tecla(KEY_J)
	assert(solo and not jinete.vivo.visible)
	tecla(KEY_T)
	for i in 30:await get_tree().process_frame
	assert(abs(jinete.velocity.z-2.6)<.001)
	tecla(KEY_J)
	tecla(KEY_SPACE)
	for i in 42:await get_tree().process_frame
	assert(jinete.vivo.visible and m.peso<.001)
	print("LOBO OK   Aullido, 7,8 bloques/s de carrera, 2,6 de trote, apoyo, estribos y reposo")
	get_tree().quit()
