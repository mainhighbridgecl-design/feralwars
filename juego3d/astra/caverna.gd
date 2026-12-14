extends Control
## Vista táctica con su propio mundo 3D. La partida online sincroniza los turnos.
signal accion(op: String)
const Razas := preload("res://juego3d/jugador/razas.gd")
var titulo := Label.new()
var grupo := Label.new()
var rival := Label.new()
var turno := Label.new()
var resultado := Label.new()
var hp := ProgressBar.new()
var corazones := ProgressBar.new()
var vp := SubViewport.new()
var camara := Camera3D.new()
var interior := Node3D.new()
var jugador := Node3D.new()
var enemigo := Node3D.new()
var opciones: Array[Button] = []
var sala := 0
var espera := 0.0
var terminado := false
var tiempo := 0.0
var _ultimo := -1
var _efecto: Tween

static func boton(txt: String, ancho: float, alto := 70.0) -> Button:
	var b := Button.new()
	b.text = txt
	b.custom_minimum_size = Vector2(ancho, alto)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	for estado in ["normal","hover","pressed","disabled"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color("101d31f2") if estado == "normal" else Color("283c55f7")
		s.border_color = Color("e8bb70") if estado != "disabled" else Color("556478")
		s.set_border_width_all(2)
		s.set_corner_radius_all(11)
		b.add_theme_stylebox_override(estado,s)
	return b

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var sombra := ColorRect.new()
	sombra.color = Color("08131ff9")
	add_child(sombra)
	sombra.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var pagina := Control.new()
	add_child(pagina)
	pagina.set_anchors_preset(PRESET_CENTER)
	pagina.position = size * 0.5 - Vector2(760,490)
	pagina.size = Vector2(1520,980)
	var visor := SubViewportContainer.new()
	visor.position = Vector2(0,151)
	visor.size = Vector2(1520,585)
	visor.stretch = true
	pagina.add_child(visor)
	vp.own_world_3d = true
	vp.size = Vector2i(1520,585)
	visor.add_child(vp)
	vp.add_child(interior)
	vp.add_child(camara)
	camara.projection = Camera3D.PROJECTION_ORTHOGONAL
	camara.size = 6.0
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-49,-24,0)
	sol.light_energy = 1.24
	vp.add_child(sol)
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("121c32")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("9eaed2")
	ambiente.environment.ambient_light_energy = 0.72
	vp.add_child(ambiente)
	vp.add_child(jugador)
	jugador.position = Vector3(-3,0,0)
	jugador.rotation.y = 1.14
	var raza := str(Red.personaje.get("raza","gato_maine_coon"))
	var sexo := str(Red.personaje.get("sexo","macho"))
	if Red.progreso != null:
		Razas.cargar_modelos_equipo(raza,jugador,Red.progreso.rarezas_puestas(),null,sexo)
	else:
		Razas.cargar_modelos(raza,jugador,sexo)
	vp.add_child(enemigo)
	enemigo.position = Vector3(3,0,0)
	enemigo.rotation.y = -1.18
	for fila in [[titulo,0,0,1520,36],[grupo,0,72,700,25],[rival,820,72,700,25],[turno,0,749,1520,26],[resultado,0,907,1520,23]]:
		var l: Label = fila[0]
		pagina.add_child(l)
		l.position = Vector2(fila[1],fila[2])
		l.size = Vector2(fila[3],52)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size",fila[4])
		l.add_theme_color_override("font_color",Color("ffda96") if l in [titulo,turno] else Color("ddeafa"))
	for barra in [hp,corazones]:
		pagina.add_child(barra)
		barra.position = Vector2(820 if barra == hp else 0,121)
		barra.size = Vector2(700,16)
		barra.show_percentage = false
		var relleno := StyleBoxFlat.new()
		relleno.bg_color = Color("f17454") if barra == hp else Color("54daba")
		relleno.set_corner_radius_all(6)
		barra.add_theme_stylebox_override("fill",relleno)
	var fila := HBoxContainer.new()
	fila.position = Vector2(40,813)
	fila.add_theme_constant_override("separation",20)
	pagina.add_child(fila)
	for par in [["Atacar   ·   34","atacar"],["Guardia   ·   14","guardia"],["Curar   ·   +34","curar"],["Salir","salir"]]:
		var b := boton(par[0],345,81)
		fila.add_child(b)
		if par[1] != "salir":
			opciones.append(b)
		b.pressed.connect(func():
			if par[1] != "salir":
				espera = 1.05
			accion.emit(par[1]))
	_process(0.0)

func construir(p: Dictionary, numero: int, datos: Dictionary) -> void:
	for n in interior.get_children() + enemigo.get_children():
		n.queue_free()
	var color := Color.from_string(p.color,Color.SLATE_GRAY)
	var piezas := MultiMesh.new()
	var cubo := BoxMesh.new()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	cubo.material = mat
	piezas.mesh = cubo
	piezas.transform_format = MultiMesh.TRANSFORM_3D
	piezas.use_colors = true
	var bloques := []
	for x in range(-8,9):
		for z in range(-4,5):
			bloques.append([Vector3(x,-0.5,z),color.darkened(0.34 + 0.04 * posmod(x*13+z*7,4))])
			if z == -4 and absi(x) > 1:
				for y in range(2 + posmod(x+numero,3)):
					bloques.append([Vector3(x,y+0.5,z),color.darkened(0.5)])
	for x in [-6,-2,2,6]:
		for y in range(3 if numero == 3 else 2):
			bloques.append([Vector3(x,y+0.5,-3),color.darkened(0.25)])
		bloques.append([Vector3(x,3.5 if numero == 3 else 2.5,-3),color.lightened(0.34)])
	piezas.instance_count = bloques.size()
	for i in bloques.size():
		piezas.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ONE*0.985),bloques[i][0]))
		piezas.set_instance_color(i,bloques[i][1])
	var inst := MultiMeshInstance3D.new()
	inst.multimesh = piezas
	interior.add_child(inst)
	var ruta := "res://arte3d/monstruos/%s/modelo.glb" % datos.get("modelo",datos.id)
	if ResourceLoader.exists(ruta):
		var modelo := (load(ruta) as PackedScene).instantiate()
		enemigo.add_child(modelo)
		var estilo := ShaderMaterial.new()
		estilo.shader = preload("res://juego3d/materiales/voxel.gdshader")
		estilo.set_shader_parameter("tinte_aura",color)
		estilo.set_shader_parameter("aura",0.85 if numero == 3 else 0.12)
		var altura := 0.1
		for mi in modelo.find_children("*","MeshInstance3D",true,false):
			mi.material_override = estilo
			altura = maxf(altura,mi.get_aabb().size.y)
		modelo.scale = Vector3.ONE * minf(2.6,(2.9 if numero == 3 else 1.9) / altura)
	var luz := OmniLight3D.new()
	luz.position = Vector3(0,2,-2)
	luz.omni_range = 9
	luz.light_color = color
	luz.light_energy = 4.5
	interior.add_child(luz)
	tiempo = 0.0

func actualizar(p: Dictionary, d: Dictionary, ficha: Dictionary) -> void:
	if sala != int(d.sala):
		sala = int(d.sala)
		construir(p,sala,ficha)
	titulo.text = "%s    /    Sala %d de 3" % [p.nombre,sala]
	grupo.text = "Grupo  ·  %d participante(s)  ·  %d / 100" % [d.activos,d.grupo]
	rival.text = "%s%s  ·  %d / %d" % ["Jefe   " if sala == 3 else "",ficha.nombre,d.hp,d.maximo]
	hp.max_value = d.maximo
	hp.value = d.hp
	corazones.value = d.grupo
	var fin := str(d.get("fin",""))
	terminado = not fin.is_empty()
	turno.text = "El rival prepara un golpe de 35. ¡Usa guardia!" if int(d.turnos)%3 == 2 else "El rival responde con 9 de daño. Guardia bloquea la respuesta."
	resultado.text = str(d.get("accion","Elige tu primera acción"))
	if terminado:
		turno.text = "¡Mazmorra superada!" if fin == "victoria" else "El grupo ha caído"
	if _ultimo >= 0 and int(d.turnos) > _ultimo:
		if _efecto and _efecto.is_valid():
			_efecto.kill()
		_efecto = create_tween()
		_efecto.tween_property(jugador,"position:x",-1.4,0.13)
		_efecto.tween_property(jugador,"position:x",-3.0,0.25)
	_ultimo = int(d.turnos)

func _process(delta: float) -> void:
	espera = maxf(0,espera-delta)
	for b in opciones:
		b.disabled = terminado or espera > 0
	tiempo += delta
	var t := smoothstep(0,1.2,tiempo)
	camara.position = Vector3(4.5 - 3.0*t,5.8 - t,10)
	camara.look_at(Vector3(0,1.0,0))
	enemigo.position.y = 0.065 * absf(sin(tiempo*3.0))
