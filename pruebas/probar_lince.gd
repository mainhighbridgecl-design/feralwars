extends "res://prototipos/lince/muestra.gd"
func tecla(codigo: Key):
	var ev=InputEventKey.new()
	ev.pressed=true
	ev.keycode=codigo
	_unhandled_input(ev)

func _ready():
	if get_node_or_null("/root/Sonido"): get_node("/root/Sonido").name="PruebaSonido"
	super._ready()
	for i in 18: await get_tree().process_frame
	assert(jinete.montura=="lince" and jinete.vivo._clip=="Monta")
	var m=jinete._montura
	tecla(KEY_SPACE)
	for i in 72: await get_tree().process_frame
	assert(abs(jinete.velocity.z-7.2)<.002 and jinete.position.z>3.0 and jinete.vivo._clip=="Monta_corre")
	assert(m.peso==1. and m.estribos["D"]<.001 and m.estribos["I"]<.001)
	tecla(KEY_J)
	for i in 5:await get_tree().process_frame
	assert(solo and not jinete.vivo.visible and not m.get_node("Riendas").visible)
	tecla(KEY_J)
	for i in 5:await get_tree().process_frame
	assert(not solo and jinete.vivo.visible and m.get_node("Riendas").visible)
	tecla(KEY_T)
	for i in 26:await get_tree().process_frame
	assert(abs(jinete.velocity.z-2.4)<.002 and m.galope<.001)
	assert(abs(m.longitud-1.60)<.001)
	tecla(KEY_T)
	for i in 26:await get_tree().process_frame
	assert(m.galope>.999 and abs(m.longitud-3.60)<.001)
	var inicio:float=jinete.position.z
	var angulo:float=m.fase
	for i in 60:
		await get_tree().process_frame
		assert(maxf(m.estribos["I"],m.estribos["D"])<.002)
		for datos in m.control_patas.values():assert(datos[1]<.001)
	assert(abs(jinete.position.z-inicio-7.2)<.002 and abs(wrapf(m.fase-angulo,-.5,.5))<.001)
	print("JINETE OK")
	print("Carrera ",jinete.velocity," ",jinete.position," ",jinete.vivo._clip)
	tecla(KEY_SPACE)
	for i in 55: await get_tree().process_frame
	assert(jinete.velocity.length()<.1 and jinete.vivo._clip=="Monta")
	tecla(KEY_F)
	for i in 20: await get_tree().process_frame
	assert(enfoque>.9)
	for i in 7:
		tecla(KEY_1+i)
		assert(m.modo==GESTOS[i])
		for j in 68:await get_tree().process_frame
		print(m.modo," ",m.cabeza.rotation," ",m.nodos.borla.rotation)
		if i==5:assert(m.nodos.mandibula.rotation.x>.60 and m.cerrar>.97)
	tecla(KEY_0)
	assert(m.automatico)
	tecla(KEY_R)
	for j in 20:await get_tree().process_frame
	assert(jinete.position.length()<.02 and enfoque<.10 and not andar)
	print("VISOR OK")
	get_tree().quit()
