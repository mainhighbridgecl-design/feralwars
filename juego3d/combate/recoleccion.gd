extends Node3D
## Cadáveres independientes de la reaparición de fauna. El servidor decide botín y propiedad.
signal botin_local(id: String, resultado: String)
var mundo: Node
var jugador: Node3D
var capa: Control
var fichas: Dictionary
var vivos: Dictionary
var registros := {}
var cuerpos := {}
var etiquetas := {}
var activa := false
var pet: Node3D
var btn_mascota: Button
var btn_registrar: Button
var panel: PanelContainer
var listado: Label
var recoger: Button
var seleccionado := ""
var aviso: Label
var partida := ""
var siguiente := 0.0
var serial := 0

func _ready() -> void:
	Red.cadaveres_estado.connect(_estado)
	activa = bool(Red.personaje.get("mascota_recolecta", false)) if not Red.en_mundo else false
	btn_mascota = Button.new()
	btn_mascota.position = Vector2(20, 410)
	btn_mascota.custom_minimum_size = Vector2(255, 42)
	btn_mascota.pressed.connect(_alternar)
	capa.add_child(btn_mascota)
	btn_registrar = Button.new()
	btn_registrar.text = "Registrar cadáver [E]"
	btn_registrar.position = Vector2(20, 458)
	btn_registrar.custom_minimum_size = Vector2(255, 42)
	btn_registrar.pressed.connect(_abrir_cercano)
	capa.add_child(btn_registrar)
	panel = PanelContainer.new()
	panel.position = Vector2(20, 508)
	panel.custom_minimum_size = Vector2(400, 0)
	capa.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 7)
	panel.add_child(v)
	listado = Label.new()
	listado.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	listado.add_theme_font_size_override("font_size", 20)
	v.add_child(listado)
	recoger = Button.new()
	recoger.text = "Recoger todo"
	recoger.pressed.connect(_recoger_seleccionado)
	v.add_child(recoger)
	var cerrar := Button.new()
	cerrar.text = "Cerrar"
	cerrar.pressed.connect(func() -> void: seleccionado = ""; panel.hide())
	v.add_child(cerrar)
	aviso = Label.new()
	aviso.position = Vector2(20, 382)
	aviso.add_theme_color_override("font_color", Color("f2c769"))
	capa.add_child(aviso)
	panel.hide()
	_refrescar_mascota()

func _exit_tree() -> void:
	for nodo in [btn_mascota, btn_registrar, panel, aviso]:
		if is_instance_valid(nodo):
			nodo.queue_free()

func _alternar() -> void:
	if Red.en_mundo and not Red.en_batalla:
		Red.cadaveres_enviar("mascota", {"activa": not activa})
	elif Red.sin_conexion:
		activa = not activa
		Red.personaje["mascota_recolecta"] = activa
		_refrescar_mascota()

func _refrescar_mascota() -> void:
	btn_mascota.disabled = not Red.sin_conexion and (not Red.en_mundo or Red.en_batalla)
	btn_mascota.text = "Mascota: %s" % ("recolectando" if activa else "desactivada")
	if activa and not is_instance_valid(pet):
		pet = Node3D.new()
		add_child(pet)
		var modelo := _modelo("ardilla_bellotera", 0.6)
		pet.add_child(modelo)
		pet.global_position = jugador.global_position
		var nombre := Label3D.new()
		nombre.text = "Recolector"
		nombre.font_size = 24
		nombre.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		nombre.position.y = 1.1
		nombre.modulate = Color("a8f2b0")
		pet.add_child(nombre)
	elif not activa and is_instance_valid(pet):
		pet.queue_free()
		pet = null

func _modelo(id: String, escala: float) -> Node3D:
	var modelo := Node3D.new()
	for carpeta in ["monstruos_bajo", "monstruos"]:
		var ruta := "res://arte3d/%s/%s/modelo.glb" % [carpeta, id]
		if ResourceLoader.exists(ruta):
			var escena := load(ruta) as PackedScene
			if escena != null:
				modelo.add_child(escena.instantiate())
				modelo.scale = Vector3.ONE * escala
				return modelo
	# En pruebas sin el paquete de modelos, el registro sigue siendo interactivo.
	var sustituto := MeshInstance3D.new()
	var forma := CapsuleMesh.new()
	forma.radius = 0.3
	forma.height = 0.7
	sustituto.mesh = forma
	modelo.add_child(sustituto)
	modelo.scale = Vector3.ONE * escala
	return modelo

func _pos(d: Dictionary) -> Vector3:
	var x := float(d.get("x", 0))
	var z := float(d.get("z", 0))
	var p := Vector3(x, 0, z)
	if mundo != null:
		p.y = mundo.superficie(mundo.celda_de(p))
	return p

func _crear_cuerpo(d: Dictionary) -> void:
	var id := str(d.id)
	var ficha: Dictionary = fichas.get(str(d.tipo), {})
	var n := Node3D.new()
	add_child(n)
	n.global_position = _pos(d)
	var modelo := _modelo(str(ficha.get("modelo", d.tipo)), float(ficha.get("escala", 1.0)))
	modelo.rotation.z = PI / 2.0
	modelo.position.y = maxf(0.18, float(ficha.get("radio", 0.5)) * 0.4)
	n.add_child(modelo)
	var l := Label3D.new()
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font_size = 24
	l.position.y = maxf(0.8, float(ficha.get("radio", 0.5)) + 0.4)
	n.add_child(l)
	cuerpos[id] = n
	etiquetas[id] = l

func _quitar(id: String) -> void:
	if cuerpos.has(id) and is_instance_valid(cuerpos[id]):
		cuerpos[id].queue_free()
	cuerpos.erase(id)
	etiquetas.erase(id)
	registros.erase(id)
	if seleccionado == id:
		seleccionado = ""
		panel.hide()

func _estado(d: Dictionary) -> void:
	if not Red.en_mundo or Red.en_batalla:
		return
	activa = bool(d.get("mascota", false))
	_refrescar_mascota()
	var nuevos := {}
	for c in d.get("lista", []):
		if c is Dictionary:
			nuevos[str(c.id)] = c
	for id in registros.keys():
		if not nuevos.has(id):
			_quitar(id)
	for id in nuevos:
		registros[id] = nuevos[id]
		if not cuerpos.has(id):
			_crear_cuerpo(nuevos[id])
	if d.has("aviso"):
		aviso.text = str(d.aviso)
	_refresh_panel()

func depositar_local(ficha: Dictionary, punto: Vector3, sale: Dictionary) -> void:
	if sale.is_empty() or not Red.sin_conexion:
		return
	serial += 1
	var id := "local:%d" % serial
	var cosas := []
	for k in sale:
		cosas.append({"id": k, "n": sale[k]})
	var d := {"id":id, "i":-1, "gen":-1, "tipo":str(ficha.id), "x":punto.x, "z":punto.z, "segundos":30.0, "propio":true, "cosas":cosas}
	registros[id] = d
	_crear_cuerpo(d)

func _dist(d: Dictionary) -> float:
	var p := _pos(d)
	return Vector2(p.x, p.z).distance_to(Vector2(jugador.global_position.x, jugador.global_position.z))

func _cercano(radio: float) -> String:
	var id := ""
	var distancia := radio+0.001
	for k in registros:
		var d: Dictionary = registros[k]
		if d.get("propio", false) and float(d.segundos)>0:
			var nueva := _dist(d)
			if nueva<distancia:
				id=k
				distancia=nueva
	return id

func _abrir_cercano() -> void:
	if bool(jugador.get("ko")):
		return
	seleccionado=_cercano(5.0)
	_refresh_panel()

func _refresh_panel() -> void:
	if seleccionado.is_empty() or not registros.has(seleccionado):
		panel.hide()
		return
	var d: Dictionary=registros[seleccionado]
	if not d.get("propio",false) or _dist(d)>5.0 or bool(jugador.get("ko")):
		seleccionado=""
		panel.hide()
		return
	var lineas: Array[String]=["Botín del cadáver · %d s" % ceili(float(d.segundos))]
	for c in d.get("cosas",[]):
		lineas.append("%s ×%d" % [str(Progresion.cosa(str(c.id)).get("nombre",c.id)),int(c.n)])
	listado.text="\n".join(lineas)
	panel.show()

func _recoger_seleccionado() -> void:
	_recoger(seleccionado,false)

func _recoger(id: String, auto: bool) -> void:
	if id.is_empty() or not registros.has(id) or bool(jugador.get("ko")):
		return
	if Red.en_mundo:
		if not auto:
			Red.cadaveres_enviar("recoger",{"id":id})
		return
	if not Red.sin_conexion:
		return
	var d: Dictionary=registros[id]
	if _dist(d)>(10.0 if auto else 5.0) or Red.progreso==null:
		return
	var queda := []
	for c in d.cosas:
		var entra := Red.progreso.recibir_cosa(str(c.id),int(c.n))
		if entra>0:
			botin_local.emit(str(c.id),str(entra))
		if entra<int(c.n):
			queda.append({"id":c.id,"n":int(c.n)-entra})
	if queda.is_empty():
		_quitar(id)
	else:
		d.cosas=queda
		aviso.text="Quedan objetos: bolsa llena"
	_refresh_panel()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode==KEY_E:
		if not _cercano(5.0).is_empty():
			_abrir_cercano()
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var cam := get_viewport().get_camera_3d()
		if cam==null:
			return
		var id := _cercano(5.0)
		if not id.is_empty() and not cam.is_position_behind(cuerpos[id].global_position):
			if cam.unproject_position(cuerpos[id].global_position + Vector3.UP*0.5).distance_to(event.position)<45:
				seleccionado=id
				_refresh_panel()
				get_viewport().set_input_as_handled()

func _process(delta: float) -> void:
	if not is_instance_valid(jugador):
		return
	var p := Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	if p!=partida:
		partida=p
		for id in registros.keys():
			_quitar(id)
		if not p.is_empty():
			Red.cadaveres_enviar("estado")
		else:
			activa=false
			_refrescar_mascota()
	for id in registros.keys():
		var d: Dictionary=registros[id]
		d.segundos=float(d.segundos)-delta
		if d.segundos<=0.0:
			_quitar(id)
			continue
		var m=vivos.get(int(d.i))
		# La animación de muerte original tiene prioridad; después queda el modelo tumbado.
		cuerpos[id].visible=not (is_instance_valid(m) and m.generacion==int(d.gen)) and (not id.begins_with("local:") or float(d.segundos)<27.5)
		etiquetas[id].text=("Registrar · %d s" % ceili(float(d.segundos))) if d.propio else "Botín ajeno"
		etiquetas[id].modulate=Color("f2c769") if d.propio else Color("9da5af")
	btn_registrar.visible=not _cercano(5.0).is_empty() and not bool(jugador.get("ko"))
	if panel.visible:
		_refresh_panel()
	if not activa or not is_instance_valid(pet):
		return
	var id:=_cercano(10.0)
	var objetivo:=jugador.global_position + Vector3(1,0,1)
	if not id.is_empty():
		objetivo=_pos(registros[id])
	var v:=objetivo-pet.global_position
	v.y=0
	if v.length()>0.3:
		pet.rotation.y=atan2(v.x,v.z)
		pet.global_position+=v.normalized()*minf(v.length(),delta*7.0)
	pet.global_position.y=mundo.superficie(mundo.celda_de(pet.global_position))
	siguiente=maxf(0.0,siguiente-delta)
	if Red.sin_conexion and not id.is_empty() and float(registros[id].segundos)<28.0 and v.length()<0.7 and siguiente==0.0:
		siguiente=2.0
		_recoger(id,true)
