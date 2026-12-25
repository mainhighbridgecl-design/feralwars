extends "res://pruebas/mascotas.gd"
## El video de las mascotas adentro del juego, con la cámara y los botones del jugador. Una escena por corrida, y después se pegan:
##   ESCENA=menu | zarpamiel | bastionte | lumisan | cromante | astarco | rival     (herramientas/video_mascotas.py las graba todas y las une)
## FOTOS=/carpeta CADA=0.8 saca cuadros sueltos en vez de correr entera, para revisar los encuadres antes de grabar.

const ESCENAS := {
	"menu": {"lugar": [292, 380], "raza": "gato_gato_rubio", "dura": 9.4},
	"zarpamiel": {"lugar": [292, 380], "raza": "gato_gato_rubio", "dura": 12.2, "contra": "mapache", "cuantos": 1, "fuerte": 5.2, "giro": 0.42},
	"bastionte": {"lugar": [319, 212], "raza": "gato_esfinge", "dura": 10.5, "contra": "oso_nieves", "cuantos": 3, "fuerte": 6.0, "giro": 0.42, "mira": false},
	"lumisan": {"lugar": [413, 289], "raza": "perro_rottweiler", "dura": 10.0, "contra": "cangrejo", "cuantos": 2, "fuerte": 6.0, "giro": 0.42, "vida": 0.42, "mira": false},
	"cromante": {"lugar": [400, 409], "raza": "gato_maine_coon", "dura": 11.0, "contra": "sapo", "cuantos": 3, "fuerte": 6.2, "giro": 0.42},
	"astarco": {"lugar": [2155, 197], "raza": "gato_mau_egipcio", "dura": 11.8, "contra": "ardilla_bellotera", "cuantos": 3, "fuerte": 6.4, "giro": 0.42},
	"rival": {"lugar": [292, 380], "raza": "gato_maine_coon", "dura": 11.0, "fuerte": 5.6, "giro": 0.42}}

var _esc := {}
var _cual := ""
var _t := 0.0
var _presas: Array = []
var _rex: Node3D = null
var _d_rex := {}
var _t_red := 0.0
var _nombre: Label = null
var _que: Label = null
var _caja: Control = null
var _mira := 0.0
var _capa_n: Control = null


func _ready() -> void:
	_cual = OS.get_environment("ESCENA")
	_esc = ESCENAS[_cual]
	OS.set_environment("LUGAR", OS.get_environment("SITIO") if OS.get_environment("SITIO") != "" else "%d:%d" % _esc.lugar)
	OS.set_environment("RAZA", _esc.raza)
	OS.set_environment("NIVEL", str(_esc.get("nivel", 24)))
	RenderingServer.render_loop_enabled = false             # mientras se arma el mundo no se dibuja
	set_process(false)
	await super()


func _process(dt: float) -> void:
	EstadosReloj.reloj += dt
	for o in _vivos(): _con_reloj(o)
	if j != null and _t <= 0.0: j.vida = maxf(j.vida, j.vida_max() * 0.8)      # mientras se arma la escena no le pasa nada


func _corre() -> void:
	set_process(true)
	_de_dia()
	_limpia_pantalla()
	juego.find_child("CalidadAuto", true, false).set_process(false)
	juego.find_child("CalidadAuto", true, false)._aplicar(int(OS.get_environment("CALIDAD")) if OS.get_environment("CALIDAD") != "" else 0)
	_con_reloj(j)
	juego.camara.dist_detras = 5.2
	juego.camara.mirar_incl = -22.0
	var clima = juego.get_node("Clima")
	clima.forzar = "despejado"
	clima.intensidad = 0.0
	clima._tormenta = 0.0
	for id in TODAS: Catalogo.pide(id)
	for i in 80: await get_tree().process_frame
	match _cual:
		"menu": await _escena_menu()
		"rival": await _escena_rival()
		_: await _escena_pelea()
	get_tree().quit()


## La hora del reloj, la misma que la del sol de la escena.
class RelojFijo extends "res://juego/hud/reloj_mundo.gd":
	func _hora() -> float: return 10.8


## Fuera el contador de cuadros y lo que solo dice que no hay conexión.
func _limpia_pantalla() -> void:
	juego.hud.reloj_mundo.set_script(RelojFijo)
	juego.hud.reloj_mundo.set_process(true)
	juego.aviso_region.visible = false
	for n in ["Chat", "Bendiciones"]:
		var q = juego.hud.find_child(n, true, false)
		if q != null: q.visible = false
	var cal = juego.find_child("CalidadAuto", true, false)
	if cal._etiqueta != null: cal._etiqueta.visible = false
	for q in juego.get_children():
		if q.get("reto") is CanvasItem: q.reto.modulate.a = 0.0
	# el letrero: quién es y qué está haciendo
	var cl := CanvasLayer.new()
	cl.layer = 60
	add_child(cl)
	_caja = Panel.new()
	var e := StyleBoxFlat.new()
	e.bg_color = Color(0.08, 0.07, 0.13, 0.78)
	e.set_corner_radius_all(16)
	e.border_width_left = 7
	_caja.add_theme_stylebox_override("panel", e)
	_caja.position = Vector2(26, 0)
	_caja.size = Vector2(700, 122)
	_caja.set_meta("borde", e)
	_caja.modulate.a = 0.0
	cl.add_child(_caja)
	_nombre = _rotulo(40, Color(1.0, 0.95, 0.85), Vector2(28, 8))
	_que = _rotulo(25, Color(0.86, 0.86, 0.95), Vector2(28, 62))
	_que.size = Vector2(660, 60)
	_que.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_que.label_settings.line_spacing = -6


func _rotulo(alto: int, color: Color, p: Vector2) -> Label:
	var l := Label.new()
	l.label_settings = LabelSettings.new()
	l.label_settings.font = preload("res://juego/hud/tema_ui.gd").fuente_titulo()
	l.label_settings.font_size = alto
	l.label_settings.font_color = color
	l.position = p
	_caja.add_child(l)
	return l


func _dice(d: Dictionary, que: String) -> void:
	(_caja.get_meta("borde") as StyleBoxFlat).border_color = Catalogo.color(str(d.id))
	_caja.position.y = get_viewport().get_visible_rect().size.y - 150.0
	_nombre.text = str(d.nombre)
	_que.text = que
	if _caja.modulate.a == 0.0: create_tween().tween_property(_caja, "modulate:a", 1.0, 0.3)


# ------------------------------------------------------------------ la escena, cuadro por cuadro o en fotos
func _rueda(cada: Callable) -> void:
	var fotos := OS.get_environment("FOTOS")
	var salto := float(OS.get_environment("CADA")) if OS.get_environment("CADA") != "" else 0.8
	var prox := 0.4
	_t = 0.0
	if fotos == "": RenderingServer.render_loop_enabled = true
	print("EMPIEZA ", Engine.get_process_frames())
	while _t < float(_esc.dura):
		await get_tree().process_frame
		var dt := get_process_delta_time()
		_t += dt
		cada.call(dt)
		if fotos != "" and _t >= prox:
			prox += salto
			_foto(fotos, "%s_%04.1f" % [_cual, _t])
	print("TERMINA ", Engine.get_process_frames())


## La cámara por detrás del hombro, girando de a poco hacia la pelea y un poco de costado, para que se vea la mascota.
func _encuadra(o: Node3D, dt: float) -> void:
	var v := (o.global_position - j.global_position) * Vector3(1, 0, 1)
	if v.length() < 0.4: return
	var g := atan2(-v.x, -v.z) + float(_esc.get("giro", 0.4))
	_mira = g if dt <= 0.0 else lerp_angle(_mira, g, 1.0 - exp(-1.6 * dt))
	juego.camara.mirar_giro = _mira


func _escena_pelea() -> void:
	var d := Catalogo.datos(_cual)
	var c = await _lleva(_cual)
	ma.monstruos.set_process(false)                         # que no aparezcan más
	for o in _vivos():                                      # los demás de cerca, afuera: que se entienda contra quién pelean
		if o.global_position.distance_to(LUGAR) < 26.0: o.queue_free()
	var sitios := [Vector2(0, 0), Vector2(-1.6, 2.1), Vector2(-1.4, -2.3)]
	for k in int(_esc.cuantos): _presas.append(_crea(str(_esc.contra), LUGAR.x + sitios[k].x, LUGAR.z + sitios[k].y))
	var o: Node3D = _presas[0]
	var p := LUGAR + Vector3(1, 0, 0.35).normalized() * 7.0
	p.y = _alto(p.x, p.z)
	j.colocar(p)
	_encuadra(o, 0.0)
	await _segundos(1.5, func(_dt: float) -> void: j.entrada = Vector2.ZERO)      # que terminen de armarse
	for q in _presas:
		q.vida_max = 2600.0
		q.vida = 2600.0
	await _segundos(0.6, func(_dt: float) -> void: j.entrada = Vector2.ZERO)
	c.aparece()
	c.carga = 1.0
	for k in c._espera: c._espera[k] = 0.0
	if _esc.has("vida"): j.vida = j.vida_max() * float(_esc.vida)
	var pidio := [false, false, INF]                         # si ya lo pidió, si ya les bajó la vida, y cuándo salió
	_dice(d, "%s · %s" % [d.animal, d.rol])
	c.empezo.connect(func(a: String, _o: Node3D) -> void:
		var h := Catalogo.ataque(_cual, a)
		if a == str(d.fuerte.id): pidio[2] = _t
		_dice(d, "%s · %s" % [h.nombre, h.texto]))
	var piso: float = j.vida_max() * (0.3 if _esc.has("vida") else 0.55)
	await _rueda(func(dt: float) -> void:
		var q: Node3D = null
		for x in _presas:
			if is_instance_valid(x) and x._estado != "ko":
				q = x
				break
		j.entrada = Vector2.ZERO
		if j.vida < piso: j.vida = piso
		if q == null: return
		_encuadra(q, dt)
		if _t > 0.5 and not (pidio[0] and _t < pidio[2] + 3.6 and _esc.get("mira", true)): _al_ataque(q)      # lo pide y la mira: que el golpe final sea de ella
		if _t > float(_esc.fuerte) and not pidio[0]:
			pidio[0] = true
			ma.pide_fuerte()
		if _t > pidio[2] + 0.5 and not pidio[1]:              # que caigan con el golpe final
			pidio[1] = true
			for x in _presas:
				if is_instance_valid(x): x.vida = minf(x.vida, c.fuerza() * 1.5))


func _alto(x: float, z: float) -> float:
	return juego.mundo.superficie(Vector2i(floori(x), floori(z)))


func _crea(tipo: String, x: float, z: float) -> Node3D:
	var todos: Array = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos
	var o = preload("res://juego3d/combate/monstruo3d.gd").new()
	o.mundo = juego.mundo
	o.jugador = j
	o.capa = ma.monstruos.capa
	ma.monstruos.add_child(o)
	o.preparar(todos.filter(func(d: Dictionary) -> bool: return str(d.id) == tipo)[0].duplicate(), Vector3(x, _alto(x, z), z))
	return o


## Camina hasta donde le alcanza su arma y le pega.
func _al_ataque(o: Node3D) -> void:
	var v := (o.global_position - j.global_position) * Vector3(1, 0, 1)
	if v.length() > j.alcance_ataque() - 0.3 + ma.Companera.radio_de(o):
		var r: Vector3 = (j.camara.global_basis.x * Vector3(1, 0, 1)).normalized()
		var b: Vector3 = (j.camara.global_basis.z * Vector3(1, 0, 1)).normalized()
		j.entrada = Vector2(v.normalized().dot(r), v.normalized().dot(b))
	else: j.atacar()


# ------------------------------------------------------------------ elegirla en el menú
func _escena_menu() -> void:
	var hud = juego.hud
	Red.mascota_elegir("")
	ma.monstruos.set_process(false)
	for o in _vivos():
		if o.global_position.distance_to(LUGAR) < 30.0: o.queue_free()
	juego.camara.mirar_giro = 2.4
	await _segundos(0.4)
	var pasos := [[0.7, "bastionte"], [1.6, "lumisan"], [2.5, "cromante"], [3.4, "astarco"], [4.3, "zarpamiel"]]
	var hecho := {}
	await _rueda(func(_dt: float) -> void:
		if _t > 0.35 and not hecho.has("abre"):
			hecho.abre = true
			hud.abrir_progreso(8)
		var p = hud.panel_progreso._mascotas if hud.panel_progreso != null else null
		if is_instance_valid(p):
			for q in pasos:
				if _t > q[0] and not hecho.has(q[1]):
					hecho[q[1]] = true
					if p.viendo != q[1]: (p._lista.get_node("Mascota_" + q[1]) as Button).pressed.emit()
			if _t > 5.5 and not hecho.has("lleva"):
				hecho.lleva = true
				(p._textos.get_node("BotonMascota") as Button).pressed.emit()
		if _t > 6.3 and not hecho.has("cierra"):
			hecho.cierra = true
			hud.panel_progreso.cerrar_panel()
		if _t > 7.1: j.entrada = Vector2(0.35, -1.0).normalized() if _t < 9.0 else Vector2.ZERO)      # y se van juntos


# ------------------------------------------------------------------ otro jugador, enemigo, con la suya
func _escena_rival() -> void:
	for o in _vivos(): o.queue_free()
	ma.monstruos.set_process(false)
	var con := Otros.new()
	con.name = "Sincronia"
	juego.add_child(con)
	_capa_n = Control.new()
	_capa_n.set_anchors_preset(Control.PRESET_FULL_RECT)
	_capa_n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cl := CanvasLayer.new()
	cl.layer = 0
	add_child(cl)
	cl.add_child(_capa_n)
	var p := LUGAR + Vector3(-7.0, 0, 1.0)
	_d_rex = {"id": "rex", "nombre": "Rex", "bando": "perros", "raza": "perro_rottweiler", "sexo": "macho", "x": p.x, "y": juego.mundo.superficie(Vector2i(floori(p.x), floori(p.z))), "z": p.z,
			"a": PI * 0.5, "m": false, "vida": 2000, "vm": 2000, "ko": false, "eq": {}, "g": 0, "gd": 0.8, "gx": LUGAR.x, "gz": LUGAR.z, "mo": "", "ma": "", "pt": "bastionte", "pe": ""}
	_rex = preload("res://juego3d/red/jugador_remoto.gd").new()
	juego.add_child(_rex)
	_rex.iniciar(_d_rex, "gatos", _capa_n)
	con._remotos["rex"] = _rex
	_con_reloj(_rex)
	var s := LUGAR
	s.y = juego.mundo.superficie(Vector2i(floori(s.x), floori(s.z)))
	j.colocar(s)
	var c = await _lleva("zarpamiel")
	for i in 40:
		Red.estado.emit([_d_rex])
		await _segundos(0.1)
		if ma._ajenas.has("rex"): break
	_encuadra(_rex, 0.0)
	await _segundos(0.6)
	c.carga = 1.0
	for k in c._espera: c._espera[k] = 0.0
	_dice(Catalogo.datos("zarpamiel"), "En el mundo abierto pelean también contra los jugadores enemigos, y sus mascotas contra ti.")
	c.dio.connect(func(_a: String, o: Node3D, n: int) -> void: _le_quita(o, n, Catalogo.color("zarpamiel").lerp(Color.WHITE, 0.35)))
	j.golpe_dado.connect(func(o: Node, n: int) -> void: _le_quita(o, n, Color(0, 0, 0, 0)))
	var hecho := {}
	await _rueda(func(dt: float) -> void:
		_encuadra(_rex, dt)
		_t_red += dt
		if j.vida < j.vida_max() * 0.5: j.vida = j.vida_max() * 0.5
		if _t_red > 0.1:
			_t_red = 0.0
			var v := j.global_position - _rex.global_position
			_d_rex.m = v.length() > 2.2 and _t > 0.4 and _t < 7.6
			if _d_rex.m:
				_d_rex.x += v.normalized().x * 0.32
				_d_rex.z += v.normalized().z * 0.32
			_d_rex.a = atan2(v.x, v.z)
			_d_rex.pe = "j" + Red.usuario_id
			if v.length() < 2.6 and fmod(_t, 0.9) < 0.1 and not _d_rex.ko:
				_d_rex.g += 1
				j.recibir_golpe_pvp(46, _rex, true)
			if _d_rex.vida <= 0: _d_rex.ko = true
			_rex.actualizar(_d_rex)
			Red.estado.emit([_d_rex])
		if _t > 3.4 and not hecho.has("suya"):
			hecho.suya = true
			Red.mascota_vista.emit({"que": "ataca", "id": "rex", "a": "cuerno_barrido", "o": "j" + Red.usuario_id})
		if _t > float(_esc.fuerte) and not hecho.has("fuerte"):
			hecho.fuerte = true
			ma.pide_fuerte()
			_d_rex.vida = mini(_d_rex.vida, 300)
		j.entrada = Vector2.ZERO
		if _t > 1.0 and not _d_rex.ko and not hecho.has("fuerte"): _al_ataque(_rex))


func _le_quita(o: Node, n: int, color: Color) -> void:
	if o != _rex or _d_rex.ko: return
	_d_rex.vida = maxi(0, int(_d_rex.vida) - n)
	var cam := get_viewport().get_camera_3d()
	var num := preload("res://juego/combate/numero_flotante.gd")
	num.de_mascota = color
	num.crear(_capa_n, cam.unproject_position(_rex.cabeza()), n)
	num.de_mascota = Color(0, 0, 0, 0)
