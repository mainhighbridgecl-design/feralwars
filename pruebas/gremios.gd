extends Node3D
## Datos locales de muestra para comprobar los controles sin modificar un gremio real.
const Consejo := preload("res://juego/hud/gremio.gd")
var c := Consejo.new()
var carpeta := OS.get_environment("CAPTURA")

func _ready() -> void:
	var lista := []
	var nombres := ["Nicolás","Luna","Atlas","Yuki","Milo","Kira","Nara","Leon"]
	for i in nombres.size():
		lista.append({"id":str(i),"nombre":nombres[i],"aqui":i<5,"aporte":[4,3,1,1,0,0,0,0][i],
			"rango":"Líder" if i==0 else ("Oficial" if i<3 else "Miembro")})
	var g := {"nombre":"Guardianes del Alba","bando":"gatos","blason":"1-1","lider":"0","miembros":lista,
		"nivel":4,"meta":500,"renombre":1875,"restantes":300000,
		"misiones":[{"titulo":"Primera avanzada","tipo":"victorias","valor":9,"meta":3,"xp":50},
		{"titulo":"Juntos en la brecha","tipo":"personas","valor":4,"meta":3,"xp":100},
		{"titulo":"Veteranos del reino","tipo":"victorias","valor":9,"meta":12,"xp":200}]}
	Red.usuario_id = "0"
	Red.social_actual = {"gremio":g}
	if carpeta!="":
		var mundo := preload("res://juego3d/mundo/mundo_zonas.gd").new()
		add_child(mundo)
		var p := preload("res://juego3d/red/bases.gd").base("gatos")
		mundo.preparar(mundo.celda_de(p))
		var sol := DirectionalLight3D.new()
		add_child(sol)
		sol.rotation_degrees = Vector3(-40,-30,0)
		var cam := Camera3D.new()
		add_child(cam)
		cam.position=p+Vector3(0,5,-6)
		cam.look_at(p+Vector3(0,2,7))
	add_child(c)
	await foto("Consejo")
	assert(c._lista.find_children("*","Label",true,false).size()==8*3)
	c._ir("fortaleza")
	c._cambiar_vista(10,false)
	var v := c.cuerpo.get_node("VistaFortaleza")
	assert(v.mapa.grado==10 and v.mapa.bando_actual=="gatos")
	await get_tree().process_frame
	await get_tree().process_frame
	await foto("Fortaleza")
	var arrastre := InputEventMouseMotion.new()
	arrastre.position = v.get_global_rect().get_center()
	arrastre.relative = Vector2(85,0)
	arrastre.button_mask = MOUSE_BUTTON_MASK_LEFT
	var inicio: float = v.angulo
	get_viewport().push_input(arrastre,true)
	assert(v.angulo!=inicio)
	var tacto := InputEventScreenDrag.new()
	tacto.position = arrastre.position
	tacto.relative = Vector2(-50,0)
	inicio = v.angulo
	get_viewport().push_input(tacto,true)
	assert(v.angulo!=inicio)
	Red.usuario_id = "3"
	Red.social.emit({"gremio":g})
	assert(c.cuerpo.get_node("VistaFortaleza")==v)
	c._cambiar_vista(5,true)
	assert(c.cuerpo.get_node("VistaFortaleza").cerca)
	c._ir("lista")
	Red.usuario_id = "0"
	g.revision_banco = 7
	c._abrir_banco()
	var h := []
	var recursos := ["oro","mat_1_a","mat_1_b","oro","mat_2_a","mat_1_esencia","mat_2_b"]
	for i in recursos.size():
		h.append({"nombre":nombres[i],"recurso":recursos[i],"fecha":1797335400-i*1755,
			"delta":[500,-25,48,1500,-4,6,8][i],"saldo":[12840,125,84,12340,39,16,58][i]})
	Red.banco.emit({"nombre":g.nombre,"revision":7,"oro":12840,"personal":2275,"pila":999,
		"bolsa":{"mat_1_a":65,"mat_1_b":13,"mat_1_esencia":2,"mat_2_a":7,"mat_2_b":14},
		"materiales":{"mat_1_a":125,"mat_1_b":84,"mat_1_esencia":16,"mat_2_a":39,"mat_2_b":58},
		"historial":h,"ok":true})
	c._cantidad_edit.text = "3000"
	c._mover()
	assert(not c.confirmar and not c.pendiente)
	c.fondos.ok = true
	c._cantidad_edit.text = "240"
	c._sumar_cantidad(10)
	assert(c.cantidad==250)
	await foto("Banco")
	c._elegir_recurso("mat_1_a",true)
	c._ajustar_cantidad(25)
	c._mover()
	assert(c.confirmar and not c.pendiente)
	await foto("Retiro")
	var cambio := g.duplicate(true)
	cambio.revision_banco = 8
	Red.social.emit({"gremio":cambio})
	assert(not c.confirmar)
	c._ir("historial")
	await foto("Historial")
	Red.usuario_id = "1"
	assert(c._permiso())
	c._elegir_recurso("oro",true)
	assert(not c.retirar)
	Red.usuario_id = "3"
	c._elegir_recurso("mat_1_a",true)
	assert(not c.retirar)
	Red.usuario_id = "0"
	g.erase("revision_banco")
	Red.social.emit({"gremio":g})
	c._ir("cargo","1")
	c._ir("confirmar","1")
	await foto("Liderazgo")
	c._ir("blason")
	c._elegir(3,3)
	await foto("Emblema")
	assert(c.color==3 and c.insignia==3 and g.blason=="1-1")
	Red.usuario_id = "1"
	Red.social.emit({"gremio":g})
	assert(c.modo=="lista")
	for i in range(8,50):
		lista.append({"id":str(i),"nombre":"Miembro "+str(i),"aqui":false,"aporte":0,"rango":"Miembro"})
	Red.social.emit({"gremio":g})
	await get_tree().process_frame
	assert(c._lista.find_children("*","Label",true,false).size()==50*3)
	assert(c.cuerpo.find_children("*","Button",true,false).size()==2)
	c._ir("salir")
	assert(c.modo=="salir")
	var reducido := g.duplicate(true)
	reducido.miembros.pop_back()
	Red.social.emit({"gremio":reducido})
	assert(c.modo=="lista")
	Red.desconectado.emit()
	assert(c.is_queued_for_deletion())
	print("OK consejo, emblema, permisos, 50 miembros y desconexión")
	get_tree().quit()

func foto(nombre: String) -> void:
	await get_tree().process_frame
	if carpeta!="":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta+"/Gremio-"+nombre+".png")
