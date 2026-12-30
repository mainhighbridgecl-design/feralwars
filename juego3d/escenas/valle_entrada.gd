extends Control
## Ilustración de escenario, luz de contacto y un único personaje del cliente en 3D.
## El centro de la tarima se mantiene debajo de los pies en todas las relaciones de aspecto.
const Razas := preload("res://juego3d/jugador/razas.gd")
const VALLE := preload("res://juego3d/escenas/valle_entrada.webp")
const EJE := 0.292
const PIE := 0.762
const TAM := Vector2(988,820)

var vp := SubViewport.new()
var pivote := Node3D.new()
var camara := Camera3D.new()
var modelo := TextureRect.new()
var _paisaje := TextureRect.new()
var _sombra := TextureRect.new()
var _contacto := TextureRect.new()
var _polen := Control.new()
var _reloj := 0.0
var _arrastre := false
var _detalle := false
var _animado := false
var _cambio: Tween
var _identidad := {}
var _creacion := false
var vivo: Node3D


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	var azul := ColorRect.new()
	azul.color = Color("04111e")
	azul.mouse_filter = MOUSE_FILTER_IGNORE
	azul.set_anchors_preset(PRESET_FULL_RECT)
	add_child(azul)
	_paisaje.texture = VALLE
	_paisaje.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_paisaje.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_paisaje)
	_gradiente(Vector2.ZERO,Vector2.DOWN,[0.0,0.16,0.34,0.75,0.875,1.0],
		["00132b95","04133432","00122900","00122900","04132291","020d1efc"])
	_gradiente(Vector2.ZERO,Vector2.RIGHT,[0.0,0.39,0.50,0.611,0.765,1.0],
		["010e2000","010e2000","02132656","041729df","061727f7","050f20ed"])
	_mancha(_sombra,Color("020d24ca"))
	_mancha(_contacto,Color("030713ea"))
	_preparar_visor()
	_polen.mouse_filter = MOUSE_FILTER_IGNORE
	_polen.set_anchors_preset(PRESET_FULL_RECT)
	_polen.draw.connect(_motas)
	add_child(_polen)
	resized.connect(_ajustar)
	_ajustar()


func _gradiente(desde: Vector2, hasta: Vector2, pasos: PackedFloat32Array, tonos: Array) -> void:
	var g := Gradient.new()
	var c := PackedColorArray()
	for t in tonos: c.append(Color(t))
	g.colors = c
	g.offsets = pasos
	var tx := GradientTexture2D.new()
	tx.width = 512
	tx.height = 256
	tx.gradient = g
	tx.fill_from = desde
	tx.fill_to = hasta
	var v := TextureRect.new()
	v.texture = tx
	v.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	v.set_anchors_preset(PRESET_FULL_RECT)
	v.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(v)


func _mancha(n: TextureRect, tinta: Color) -> void:
	var tx := GradientTexture2D.new()
	tx.width = 256
	tx.height = 96
	tx.gradient = Gradient.new()
	tx.gradient.colors = PackedColorArray([tinta,Color(tinta,0.0)])
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5,0.5)
	tx.fill_to = Vector2(1.0,0.5)
	n.texture = tx
	n.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	n.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(n)


func _preparar_visor() -> void:
	vp.name = "VistaPersonaje"
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.size = Vector2i(TAM)
	vp.msaa_3d = Viewport.MSAA_2X if not OS.has_feature("mobile") else Viewport.MSAA_DISABLED
	add_child(vp)
	camara.projection = Camera3D.PROJECTION_ORTHOGONAL
	camara.size = 2.63
	camara.rotation.x = -0.122
	camara.position = Vector3(0,1.62,5)
	vp.add_child(camara)
	vp.add_child(pivote)
	for d in [[Vector3(-47,-32,0),"ffe5c4",1.18],[Vector3(9,62,0),"a1ceff",0.56],[Vector3(-22,-151,0),"ffda8e",1.58]]:
		var luz := DirectionalLight3D.new()
		luz.rotation_degrees = d[0]
		luz.light_color = Color(d[1])
		luz.light_energy = d[2]
		vp.add_child(luz)
	modelo.texture = vp.get_texture()
	modelo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	modelo.mouse_default_cursor_shape = CURSOR_DRAG
	modelo.gui_input.connect(_girar)
	modelo.mouse_exited.connect(func(): _arrastre = false)
	add_child(modelo)


func _ajustar() -> void:
	var pie := Vector2(size.x*EJE,size.y*PIE)
	var aspecto := VALLE.get_width()/float(VALLE.get_height())
	var ancho := maxf(size.y*aspecto,(pie.x+1.0)/0.309)
	_paisaje.size = Vector2(ancho,ancho/aspecto)
	_paisaje.position = pie - _paisaje.size*Vector2(0.309,PIE)
	var escala := clampf(minf(size.y/1080.0,size.x/1800.0),0.8,1.35)
	modelo.size = TAM*escala
	# Proyección vertical ortogonal de los pies en el plano de la tarima.
	var origen := (1.62*cos(0.122)-5.0*sin(0.122))/2.63
	modelo.position = pie - modelo.size*Vector2(0.5,0.5+origen)
	if _detalle:
		modelo.size *= 0.89
		modelo.position = Vector2(pie.x,size.y*0.513) - modelo.size*0.5
	_sombra.size = Vector2(576,115)*escala
	_sombra.position = pie - _sombra.size*Vector2(0.56,0.49)
	_contacto.size = Vector2(306,54)*escala
	_contacto.position = pie - _contacto.size*Vector2(0.5,0.50)


func mostrar(datos: Dictionary, creacion := false) -> void:
	if datos.is_empty() or not Razas.DATOS.has(datos.get("raza","")):
		visible_personaje(false)
		return
	visible_personaje(true)
	if datos == _identidad and creacion == _creacion: return
	var raza := str(datos.raza)
	var sexo := Razas.sexo_valido(datos.get("sexo"))
	var clase := str(datos.get("clase",""))
	var mismo: bool = _identidad.get("raza","") == raza and _creacion == creacion
	_identidad = datos.duplicate(true)
	_creacion = creacion
	for h in pivote.get_children():
		pivote.remove_child(h)
		h.queue_free()
	if not mismo:
		pivote.rotation.y = -0.29
	_animado = Razas.es_vivo(raza, sexo, "" if creacion else clase)
	pivote.scale = Vector3.ONE * (1.0 if _animado else 1.10)
	vivo = null
	if creacion:
		var cara := Razas.cara_de(datos)
		if _animado and not Razas.Vivo.tonos(raza,sexo).is_empty(): cara.probando = true
		vivo = Razas.Vivo.de(Razas.cargar_modelos_equipo(raza,pivote,{},null,sexo,cara))
	elif _animado:
		Razas.cargar_modelos(raza,pivote,sexo,Razas.cara_de(datos),clase)
	else:
		pivote.add_child(Razas.modelo_vestido(raza,sexo,Razas.cara_de(datos),clase))
	vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if _animado else SubViewport.UPDATE_ONCE
	if _detalle: camara.position.y = 2.06 if _animado else 1.98
	if not mismo:
		if _cambio: _cambio.kill()
		_cambio = create_tween()
		_cambio.tween_property(modelo,"modulate:a",1.0,0.18).from(0.0)


func visible_personaje(si: bool) -> void:
	modelo.visible = si
	_sombra.visible = si and not _detalle
	_contacto.visible = _sombra.visible


func acercar(si: bool) -> void:
	_detalle = si
	if si:
		var medallon := ShaderMaterial.new()
		medallon.shader = preload("res://juego3d/materiales/medallon_entrada.gdshader")
		modelo.material = medallon
	else:
		modelo.material = null
	_ajustar()
	camara.size = 1.49 if si else 2.63
	camara.position.y = (2.06 if _animado else 1.98) if si else 1.62
	pivote.rotation.y = -0.06 if si else -0.29
	visible_personaje(modelo.visible)
	if not _animado: vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _girar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_arrastre = e.pressed
	# El cliente emula el ratón en pantallas táctiles. Usar solo una ruta evita girar dos veces.
	if e is InputEventMouseMotion and _arrastre:
		pivote.rotation.y += e.relative.x * 0.011
		if not _animado: vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(delta: float) -> void:
	_reloj += delta
	_polen.queue_redraw()


func _motas() -> void:
	for i in 31:
		var t := fposmod(i*0.3721+_reloj*(0.041+0.007*(i%5)),1.0)
		var c := Vector2(fposmod(i*0.327,0.606)+sin(t*4+i)*0.025,0.85-t*0.72)*size
		var r := 1.2+(i%4)*0.44
		var f := sin(t*PI)*0.80
		_polen.draw_circle(c,3.2*r,Color(1,0.82,0.41,0.12*f),true,-1,true)
		_polen.draw_circle(c,r,Color(1,0.95,0.65,f),true,-1,true)
