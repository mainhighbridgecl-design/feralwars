extends CanvasLayer
## El servidor simula la marcha. El mundo original queda intacto bajo esta capa.
const Vista := preload("res://juego3d/mundo/vista_fortaleza.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Consejo := preload("res://juego/hud/gremio.gd")
const ORO := Color("ffd88d")
const CLARO := Color("fff4de")
var vista: Vista
var raiz := Control.new()
var panel := Control.new()
var actores := {}
var orden := []
var marca := ""
var contador := Label.new()
var titulo := Label.new()
var salida := Button.new()
var mensaje := Label.new()
var editor := LineEdit.new()
var base := Panel.new()
var mando := Panel.new()
var anterior := Vector2.ZERO
var dedo := -1
var rumbo := 0.0
var joystick := Vector2.ZERO
var reloj := 0.0
var espera := 0.0
var aviso := 0.0
var saliendo := false
var material := ShaderMaterial.new()

func _estilo(color: String, borde: String, radio := 14) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = Color(color)
	e.border_color = Color(borde)
	e.set_corner_radius_all(radio)
	e.set_border_width_all(2)
	return e


func _texto(l: Label, p: Vector2, tam: Vector2, fuente: int, tinta: Color) -> void:
	l.position = p
	l.size = tam
	l.clip_text = true
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_color_override("font_color",tinta)
	l.add_theme_font_size_override("font_size",fuente)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(l)


func _ready() -> void:
	material.shader = preload("res://juego3d/materiales/voxel.gdshader")
	material.set_shader_parameter("fuerza_rim",0.16)
	material.set_shader_parameter("emision_equipo",0.15)
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(raiz)
	raiz.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fondo := ColorRect.new()
	fondo.color = Color("0c192c")
	fondo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	raiz.add_child(fondo)
	raiz.add_child(panel)
	panel.size = Vector2(1920,1080)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.resized.connect(_ajustar)
	_ajustar()
	var tarjeta := Panel.new()
	tarjeta.position = Vector2(39,31)
	tarjeta.size = Vector2(574,115)
	tarjeta.add_theme_stylebox_override("panel",_estilo("0a182dee","c49759"))
	panel.add_child(tarjeta)
	_texto(titulo,Vector2(68,43),Vector2(514,50),34,ORO)
	_texto(contador,Vector2(68,92),Vector2(514,41),23,CLARO)
	salida.text = "Volver al mundo"
	salida.position = Vector2(1568,35)
	salida.size = Vector2(310,80)
	salida.focus_mode = Control.FOCUS_NONE
	salida.add_theme_font_size_override("font_size",29)
	salida.add_theme_color_override("font_color",ORO)
	for estado in ["normal","hover","pressed"]:
		salida.add_theme_stylebox_override(estado,_estilo("0a182df2" if estado=="normal" else "264064","d9ae68"))
	salida.pressed.connect(_salir)
	panel.add_child(salida)
	base.position = Vector2(64,752)
	base.size = Vector2(252,252)
	base.add_theme_stylebox_override("panel",_estilo("091a3477","fee1a9bb",126))
	panel.add_child(base)
	mando.size = Vector2(104,104)
	mando.position = Vector2(74,74)
	mando.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mando.add_theme_stylebox_override("panel",_estilo("f2c275bb","fff2cc",52))
	base.add_child(mando)
	base.gui_input.connect(_palanca)
	editor.placeholder_text = "Chat del gremio"
	editor.position = Vector2(596,963)
	editor.size = Vector2(728,76)
	editor.max_length = 140
	editor.add_theme_font_size_override("font_size",27)
	var caja := _estilo("0a182de5","56718f")
	caja.content_margin_left = 22
	editor.add_theme_stylebox_override("normal",caja)
	editor.text_submitted.connect(_enviar)
	panel.add_child(editor)
	_texto(mensaje,Vector2(437,894),Vector2(1046,61),26,CLARO)
	mensaje.add_theme_color_override("font_outline_color",Color("09172a"))
	mensaje.add_theme_constant_override("outline_size",8)
	mensaje.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Red.chat_msg.connect(_chat)
	mensaje.text = "Usa WASD o la palanca para caminar. Arrastra para girar."
	aviso = 6


func _ajustar() -> void:
	var k := minf(raiz.size.x/1920,raiz.size.y/1080)
	panel.scale = Vector2.ONE*k
	panel.position = (raiz.size-panel.size*k)/2


func _enviar(t: String) -> void:
	if not t.strip_edges().is_empty():
		Red.chatear("gremio",t.strip_edges())
	editor.clear()
	editor.release_focus()


func _chat(d: Dictionary) -> void:
	if d.get("canal")=="gremio":
		mensaje.text = str(d.nombre)+"   ·   "+str(d.texto)
		aviso = 8


func _salir() -> void:
	if not saliendo:
		saliendo = true
		salida.text = "Volviendo…"
		Red.visitar("salir")


func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_ESCAPE:
			if editor.has_focus():
				editor.release_focus()
			else:
				_salir()
			get_viewport().set_input_as_handled()
		elif e.keycode==KEY_ENTER and not editor.has_focus():
			editor.grab_focus()
			get_viewport().set_input_as_handled()


func _palanca(e: InputEvent) -> void:
	var centro := base.size/2
	if e is InputEventScreenTouch and (dedo<0 or dedo==e.index):
		dedo = e.index if e.pressed else -1
		joystick = ((e.position-centro)/86).limit_length() if e.pressed else Vector2.ZERO
	elif e is InputEventScreenDrag and e.index==dedo:
		joystick = ((e.position-centro)/86).limit_length()
	elif dedo<0 and e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
		joystick = ((e.position-centro)/86).limit_length() if e.pressed else Vector2.ZERO
	elif dedo<0 and e is InputEventMouseMotion and e.button_mask&MOUSE_BUTTON_MASK_LEFT:
		joystick = ((e.position-centro)/86).limit_length()
	mando.position = Vector2(74,74)+joystick*76
	base.accept_event()


func _girar(e: InputEvent) -> void:
	if e is InputEventScreenDrag or (e is InputEventMouseMotion and e.button_mask&MOUSE_BUTTON_MASK_LEFT):
		rumbo -= e.relative.x*0.005


func _crear_mapa(d: Dictionary) -> void:
	if is_instance_valid(vista):
		raiz.remove_child(vista)
		vista.queue_free()
		actores.clear()
	marca = d.blason
	var clave := marca.split("-")
	vista = Vista.new()
	raiz.add_child(vista)
	raiz.move_child(vista,1)
	vista.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vista.preparar(d.bando,int(d.grado),Consejo.SIMBOLOS[int(clave[0])-1],Consejo.TINTAS[int(clave[1])-1])
	vista.siguiendo = true
	vista.gui_input.connect(_girar)
	vista.camara.fov = 59
	vista.camara.environment.ambient_light_energy = 0.39
	for hijo in vista.visor.get_children():
		if hijo is DirectionalLight3D:
			hijo.light_energy = 0.51
	vista.mapa.guardias[1].position.z = 11.75
	vista.camara.environment.fog_depth_begin = 22
	vista.camara.environment.fog_depth_end = 77
	titulo.text = d.nombre


func _actor(p: Dictionary) -> Dictionary:
	var n := Node3D.new()
	vista.visor.add_child(n)
	var eq: Dictionary = p.eq if p.get("eq") is Dictionary else {}
	var cuadros := Razas.cargar_modelos_equipo(p.raza,n,eq,material,p.get("sexo","macho"),Razas.cara_de(p),"",str(p.get("clase","")))
	var l := Label3D.new()
	n.add_child(l)
	l.text = p.nombre
	l.modulate = ORO if p.id==Red.usuario_id else Color("8ff5d3")
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = 2.32
	if Razas.Vivo.de(cuadros) != null:
		l.position.y += Razas.Vivo.de(cuadros).sobra()
	l.pixel_size = 0.0065
	l.font_size = 42
	l.outline_size = 11
	l.visibility_range_end = 17
	n.position = Vector3(p.x,0.09,p.z)
	n.rotation.y = p.a
	return {"n":n,"cuadros":cuadros,"paso":0}


func recibir(d: Dictionary) -> void:
	if d.op=="sala":
		if marca!=d.blason:
			_crear_mapa(d)
		orden.clear()
		for p in d.lista:
			orden.append(p.id)
			if not actores.has(p.id):
				actores[p.id] = _actor(p)
		for id in actores.keys():
			if not id in orden:
				actores[id].n.queue_free()
				actores.erase(id)
		contador.text = "%s   ·   Nivel %d   ·   %d / 50" % ["Ciudadela lunar" if d.bando=="gatos" else "Bastión de hierro",d.grado,orden.size()]
	if orden.size()!=d.lista.size():
		return
	for i in orden.size():
		var a: Dictionary = actores[orden[i]]
		var p: Dictionary = d.lista[i]
		a.destino = Vector3(p.x,0.09,p.z)
		a.angulo = p.a
		a.marcha = p.m


func _physics_process(dt: float) -> void:
	if not actores.has(Red.usuario_id):
		return
	aviso -= dt
	mensaje.visible = aviso>0
	reloj += dt
	espera -= dt
	var dir := joystick
	if not editor.has_focus() and joystick.is_zero_approx():
		dir = Input.get_vector("ui_left","ui_right","ui_up","ui_down")
		dir.x += int(Input.is_physical_key_pressed(KEY_D))-int(Input.is_physical_key_pressed(KEY_A))
		dir.y += int(Input.is_physical_key_pressed(KEY_S))-int(Input.is_physical_key_pressed(KEY_W))
	if editor.has_focus() or saliendo:
		dir = Vector2.ZERO
	dir = dir.limit_length().rotated(-rumbo)
	if not saliendo and (espera<=0 or dir.is_zero_approx()!=anterior.is_zero_approx()):
		if not dir.is_zero_approx() or not anterior.is_zero_approx():
			Red.visitar("andar",dir)
		anterior = dir
		espera = 0.1
	for a in actores.values():
		var n: Node3D = a.n
		n.position = n.position.lerp(a.destino,1-exp(-14*dt))
		n.rotation.y = lerp_angle(n.rotation.y,a.angulo,1-exp(-15*dt))
		var paso := 1+int(reloj*6)%2 if a.marcha else 0
		if paso!=a.paso:
			a.cuadros[a.paso].hide()
			a.cuadros[paso].show()
			a.paso = paso
	var centro: Vector3 = actores[Red.usuario_id].n.position+Vector3.UP*1.18
	var brazo := Vector3(sin(rumbo)*6.6,4.35,cos(rumbo)*6.6)
	# Por encima de la portada, incluso al girar justo al cruzar el arco.
	if centro.z>10 and brazo.z>0 and absf(centro.x)<5:
		brazo.z = minf(brazo.z,maxf(0.4,15.2-centro.z))
	var espacio := vista.mapa.get_world_3d().direct_space_state
	var impacto := espacio.intersect_ray(PhysicsRayQueryParameters3D.create(centro,centro+brazo))
	if not impacto.is_empty():
		var fraccion := maxf(0.0,centro.distance_to(impacto.position)/brazo.length()-0.05)
		brazo.x *= fraccion
		brazo.z *= fraccion
		brazo.y = lerpf(6.7,4.35,fraccion)
	vista.camara.position = centro+brazo
	vista.camara.look_at(centro,Vector3.UP if brazo.length_squared()>brazo.y*brazo.y+0.001 else Vector3.FORWARD)

func _notification(que: int) -> void:
	if que==NOTIFICATION_APPLICATION_FOCUS_OUT:
		joystick = Vector2.ZERO
		dedo = -1
		mando.position = Vector2(74,74)
	elif que==NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree():
		_salir()
