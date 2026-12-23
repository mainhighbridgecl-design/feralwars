extends "res://pruebas/leon_alba.gd"
## Lumisán, el ajolote cantor, y sus tres cantos, con los gatos, el suelo, la cámara y los sonidos de verdad.
## Todavía NO está en el juego: esta escena es para verlo y probarlo.
## Abrir pruebas/lumisan.tscn y darle F6.
##   1 Canto de Vida · 2 Canto de Maná · 3 Canto del Viento · 0 lo corta · X siguiente animación · V cámara del jugador · C calidad
##   WASD mueve al gato: Lumisán lo sigue, y la zona con él · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar: graba_godot.py corre pruebas/lumisan.tscn PRUEBA=1   (alcance exacto, quién lo recibe, que lo siga, que no lo frene, que limpie todo)
## Fotos: graba_godot.py fotos pruebas/lumisan.tscn 1280x720 MUNDO=1 FOTOS=/carpeta "TOMAS=canto_verde:2.6:70:27:10,flotar:0.5:80:8:3"
##   (canto o animación : segundo : giro : altura : distancia [: calidad]).
## Lámina: graba_godot.py fotos pruebas/lumisan.tscn 1600x1000 MUNDO=1 LAMINA=/carpeta   (las fotos; las junta herramientas/lumisan_lamina.py)
## Video: graba_godot.py video pruebas/lumisan.tscn salida.avi 1280x720 PELICULA=1 MUNDO=1   (con MUNDO=1 pasa en la pradera del lago de Pueblo Tejado)

const Lumisan := preload("res://juego3d/mascotas/lumisan/lumisan.gd")
const Zonas := preload("res://juego3d/mascotas/lumisan/cantos/cantos.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const SONIDOS := "res://juego3d/mascotas/lumisan/sonidos/"
const ANTES := "res://arte3d/pruebas/lumisan/Lumisan_V9.glb"
## Las reglas del V9, tal cual (habilidades/tres_cantos.json del paquete): acá solo se dibujan.
const ALCANCE := 4.0
const DURA := 6.0
const RECIBEN := 3
const VIENTO := 1.20
const TAMANO := 0.62
const NOMBRE := {&"canto_verde": "Canto de Vida", &"canto_azul": "Canto de Maná", &"canto_morado": "Canto del Viento"}
const CORTO := {&"canto_verde": "verde", &"canto_azul": "azul", &"canto_morado": "morado"}


## Un compañero del grupo: el mismo muñeco con el que se ven los demás jugadores.
class Aliado:
	var n: Node3D
	var p := Vector3.ZERO
	var meta := Vector3.ZERO
	var rapidez := 3.0
	var giro := 0.0
	var _d := {}

	func _init(raza: String, nombre: String, donde: Vector3, hacia: float, mundo: Node, capa: Control) -> void:
		p = donde
		meta = donde
		giro = hacia
		_d = {"id": nombre, "nombre": nombre, "bando": "gatos", "raza": raza, "x": p.x, "y": p.y, "z": p.z, "a": giro, "m": false, "eq": {"arma": "normal"}}
		n = Remoto.new()
		mundo.add_child(n)
		n.iniciar(_d, "gatos", capa)
		n._modelo.rotation.y = giro

	func avanza(dt: float, piso: Callable) -> void:
		var v := meta - p
		v.y = 0.0
		var anda := v.length() > 0.06
		if anda:
			p += v.normalized() * minf(rapidez * dt, v.length())
			giro = atan2(v.x, v.z)
		p = piso.call(p)
		_d.x = p.x
		_d.y = p.y
		_d.z = p.z
		_d.a = giro
		_d.m = anda
		n.actualizar(_d)

	## Fuera de la toma: ni él ni su nombre.
	func guarda(si: bool) -> void:
		n.visible = not si
		n.process_mode = Node.PROCESS_MODE_DISABLED if si else Node.PROCESS_MODE_INHERIT
		if si:
			n._etiqueta.hide()

	func pon(donde: Vector3, hacia: float) -> void:
		p = donde
		meta = donde
		giro = hacia
		n.global_position = donde
		n._destino = donde
		n._modelo.rotation.y = hacia


var mascota: Node3D = null
var fx: Node3D = null
var aliados: Array[Aliado] = []
var sigue := true                                        # va al lado de su dueño
var mira := 0.0                                          # quieto, hacia dónde mira
var quieto_mira := false                                 # true = mira hacia `mira`; false = hacia donde mira el dueño
var _vel := Vector3.ZERO
var _suena: AudioStreamPlayer = null
var _suena_pulso: AudioStreamPlayer = null
var _clip := 0
var del_jugador := false


func _id() -> String:
	return "lumisan"


func _tonos_suelo() -> Array:
	return [Color(0.44, 0.66, 0.36), Color(0.38, 0.60, 0.33)]


## La pradera junto al lago, al oeste de Pueblo Tejado: plana hasta donde alcanza la vista.
func _donde() -> Vector3:
	return Vector3(120.5, 0, 369.5)


func _ready() -> void:
	seed(7)
	_luz()
	if OS.get_environment("MUNDO") != "":
		_mundo_real()
	else:
		_suelo()
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.fov = 50
	cam.make_current()
	add_child(capa)
	control.set_anchors_preset(Control.PRESET_FULL_RECT)
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(control)
	letrero.position = Vector2(24, 18)
	letrero.add_theme_font_size_override("font_size", 24)
	letrero.add_theme_constant_override("outline_size", 8)
	letrero.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	capa.add_child(letrero)
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.mundo = arena
	actor.colocar(_piso(centro))
	mascota = _nueva_mascota(centro + Vector3(1.4, 0, 0.8))
	fx = _nuevos_cantos(mascota)
	for q in [["gato_gato_rubio", "Luna", Vector3(-1.8, 0, -1.9), 0.9], ["gato_siames", "Milo", Vector3(6.0, 0, -3.4), -1.2]]:
		aliados.append(Aliado.new(q[0], q[1], _piso(centro + q[2]), q[3], arena, control))
	_suena = AudioStreamPlayer.new()
	_suena.volume_db = -5.0
	add_child(_suena)
	_suena_pulso = AudioStreamPlayer.new()
	_suena_pulso.volume_db = -11.0
	add_child(_suena_pulso)
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
		return
	if OS.get_environment("PELICULA") != "":
		await _pelicula()
		get_tree().quit()
		return
	if OS.get_environment("LAMINA") != "":
		await _lamina(OS.get_environment("LAMINA"))
		get_tree().quit()
		return
	if OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
		get_tree().quit()


func _nueva_mascota(donde: Vector3) -> Node3D:
	var m: Node3D = Lumisan.new()
	m.calidad = calidad
	arena.add_child(m)
	m.scale = Vector3.ONE * TAMANO
	m.global_position = _piso(donde)
	return m


func _nuevos_cantos(m: Node3D) -> Node3D:
	var f: Node3D = Zonas.new()
	f.calidad = calidad
	arena.add_child(f)
	f.singer = m.boca
	if OS.get_environment("MUNDO") != "":
		f.ground_height = func(x: float, z: float) -> float: return arena.superficie(Vector2i(floori(x), floori(z)))
	return f


# ------------------------------------------------------------------ las reglas del V9 (en el juego las decide el servidor)

## Quiénes lo reciben: el dueño primero, después los más cercanos, hasta tres, a 4 bloques o menos de Lumisán.
func adentro() -> Array:
	var r := []
	var otros := []
	if _a(actor) <= ALCANCE:
		r.append(actor)
	for a in aliados:
		if a.n.visible and _a(a.n) <= ALCANCE:
			otros.append(a.n)
	otros.sort_custom(func(x: Node3D, y: Node3D) -> bool: return _a(x) < _a(y))
	r.append_array(otros)
	return r.slice(0, RECIBEN)


func _a(n: Node3D) -> float:
	var d := n.global_position - mascota.global_position
	return Vector2(d.x, d.z).length()


func cantar(canto: StringName, con_sonido := true) -> void:
	fx.start_song(canto, mascota, ALCANCE, DURA)
	mascota.cantar(canto, DURA)
	if not fx.compas.is_connected(_pulso):
		fx.compas.connect(_pulso)
	if con_sonido:
		_suena.stream = load(SONIDOS + str(canto) + ".ogg")
		_suena.play()
		_suena_pulso.stream = load(SONIDOS + "pulso_%s.ogg" % CORTO[canto])
	if canto == &"canto_verde":                           # la cura de entrada
		_pulso(0)


func callar() -> void:
	fx.stop_song()
	mascota.callar()
	_suena.stop()


func _pulso(_n: int) -> void:
	var r := adentro()
	for q in r:
		fx.pulse_at(q.global_position, q)
	if not r.is_empty() and _suena_pulso.stream != null:
		_suena_pulso.play()


# ------------------------------------------------------------------ ir al lado del dueño

func _llevar(dt: float) -> void:
	if sigue:
		var g: float = actor._angulo
		var meta := actor.global_position + Vector3(cos(g), 0, -sin(g)) * -1.35 + Vector3(sin(g), 0, cos(g)) * 0.85
		var d := meta - mascota.global_position
		d.y = 0.0
		_vel = _vel.lerp((d * 3.4).limit_length(7.0), 1.0 - exp(-7.0 * dt))
	else:
		_vel = _vel.lerp(Vector3.ZERO, 1.0 - exp(-5.0 * dt))
	var p: Vector3 = mascota.global_position + _vel * dt
	p.y = lerpf(mascota.global_position.y, _piso(p).y, 1.0 - exp(-9.0 * dt))
	mascota.global_position = p
	var r := _vel.length()
	var hacia: float = atan2(_vel.x, _vel.z) if r > 0.7 else (mira if quieto_mira else float(actor._angulo))
	mascota.rotation.y = lerp_angle(mascota.rotation.y, hacia, 1.0 - exp(-6.0 * dt))
	if sigue:
		mascota.anima(&"volar" if r > 1.0 else &"flotar", 0.25)


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if mascota == null or fx == null:
		return
	if OS.get_environment("FOTOS") == "":
		_llevar(delta)
	for a in aliados:
		a.avanza(delta, _piso)
	actor.mult_estados = VIENTO if fx.active_song() == &"canto_morado" and adentro().has(actor) else 1.0
	if fx.active_song() != &"":
		fx.set_recipients(adentro())
	if _automatico():
		return
	if not del_jugador:
		_mirar(mascota.global_position + Vector3(0, 0.7, 0), ang, alt, dist)
	letrero.text = "Lumisán · %s · calidad %d · %d adentro\n1 Vida  2 Maná  3 Viento  0 lo corta   X animación (%s)   V cámara del jugador   C calidad   WASD mueve al gato" % [
			NOMBRE.get(fx.active_song(), "sin cantar"), calidad, adentro().size(), mascota.anim.current_animation]


func _automatico() -> bool:
	return super() or OS.get_environment("LAMINA") != ""


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_1: cantar(&"canto_verde")
			KEY_2: cantar(&"canto_azul")
			KEY_3: cantar(&"canto_morado")
			KEY_0: callar()
			KEY_X:
				var l: PackedStringArray = mascota.anim.get_animation_list()
				_clip = (_clip + 1) % l.size()
				sigue = false
				mascota.anima(StringName(l[_clip]))
			KEY_V:
				del_jugador = not del_jugador
				_desde_el_jugador(del_jugador)
				sigue = true
			KEY_C:
				calidad = (calidad + 1) % 4
				mascota.poner_calidad(calidad)
				fx.calidad = calidad
			KEY_SPACE:
				actor.saltar()
			_:
				sigue = true
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			arrastra = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(2.0, dist * 0.92)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(26.0, dist * 1.08)
	elif ev is InputEventMouseMotion and arrastra:
		ang -= ev.relative.x * 0.008
		alt = clampf(alt + ev.relative.y * 0.006, 0.02, 1.4)


# ------------------------------------------------------------------ comprobación

func _pasa(s: float) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()


func _comprobar() -> void:
	print("Lumisán y sus cantos")
	var vacio: int = fx.get_child_count()
	for c in Zonas.SONGS:
		sigue = false
		_vel = Vector3.ZERO
		mascota.global_position = _piso(centro)
		mascota.anima(&"flotar")
		actor.colocar(_piso(centro + Vector3(0, 0, 3.0)))
		aliados[0].pon(_piso(centro + Vector3(3.95, 0, 0)), 0.0)
		aliados[1].pon(_piso(centro + Vector3(-4.05, 0, 0)), 0.0)
		await _pasa(0.3)
		cantar(c, false)
		await _pasa(1.0)
		_ok(fx.active_song() == c and is_equal_approx(fx.requested_radius(), ALCANCE), "%s: empieza y su zona mide %.1f" % [NOMBRE[c], fx.requested_radius()])
		_ok(fx._zona.global_position.distance_to(mascota.global_position + Vector3.UP * fx.ground_offset) < 0.01, "la zona está justo bajo Lumisán")
		_ok(fx._pies.has(actor) and fx._pies.has(aliados[0].n) and not fx._pies.has(aliados[1].n), "a 3.95 bloques lo recibe, a 4.05 no")
		await _pasa(0.4)
		aliados[0].pon(_piso(centro + Vector3(4.3, 0, 0)), 0.0)
		await _pasa(0.2)
		_ok(not fx._pies.has(aliados[0].n), "al salir se le apaga la marca de los pies")
		# el dueño corre: Lumisán lo sigue y la zona con él
		sigue = true
		var de := actor.global_position
		var lejos := 0.0
		var pegada := 0.0
		for k in 45:
			_andar(Vector3(1, 0, 0))
			await get_tree().process_frame
			lejos = maxf(lejos, _a(actor))
			pegada = maxf(pegada, fx._zona.global_position.distance_to(mascota.global_position + Vector3.UP * fx.ground_offset))
		actor.entrada = Vector2.ZERO
		var hizo := Vector2(actor.global_position.x - de.x, actor.global_position.z - de.z).length() / 1.5
		_ok(hizo > 2.0 and lejos < ALCANCE, "corriendo a %.1f bloques por segundo, el dueño nunca se sale (a lo más %.1f)" % [hizo, lejos])
		_ok(pegada < 0.35, "la zona lo acompaña (a lo más %.2f atrás)" % pegada)
		_ok(is_equal_approx(actor.mult_estados, VIENTO if c == &"canto_morado" else 1.0), "la velocidad es × %.2f" % actor.mult_estados)
		await _pasa(2.3)
		_ok(fx.active_song() == c, "a los %.1f s todavía suena" % fx.elapsed())
		await _pasa(2.4)
		_ok(fx.active_song() == &"" and fx.get_child_count() == vacio and fx._pies.is_empty(), "al terminar no queda nada en el mundo (%d nodos)" % fx.get_child_count())
	# cantar no toca el cuerpo: mismas patas, tronco y cola con y sin canto
	sigue = false
	var otro := _nueva_mascota(centro + Vector3(0, 0, -6))
	for clip in [&"volar", &"caminar", &"coletazo"]:
		mascota.anima(clip, 0.0)
		otro.anima(clip, 0.0)
		mascota.anim.seek(0.0, true)
		otro.anim.seek(0.0, true)
		mascota.cantar(&"canto_verde", DURA)
		await _pasa(0.6)
		var peor := 0.0
		var boca := 0.0
		for i in mascota.esqueleto.get_bone_count():
			var n: String = mascota.esqueleto.get_bone_name(i)
			var d: float = mascota.esqueleto.get_bone_pose_rotation(i).angle_to(otro.esqueleto.get_bone_pose_rotation(i))
			if n == "Mandibula":
				boca = d
			elif n.begins_with("Raiz") or n.begins_with("Tronco") or n.begins_with("Cola") or n.begins_with("Aleta"):
				peor = maxf(peor, d)
		_ok(peor < 0.01, "cantar mientras hace «%s» no le mueve el cuerpo (%.3f) y sí la boca (%.2f)" % [clip, peor, boca])
		mascota.callar()
		await _pasa(0.5)
	print("fallos: ", fallos)
	get_tree().quit(1 if fallos > 0 else 0)


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	var n := 0
	sigue = false
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := StringName(q[0])
		calidad = int(q[5]) if q.size() > 5 else 0
		mascota.poner_calidad(calidad)
		fx.calidad = calidad
		mascota.global_position = _piso(centro)
		mascota.rotation.y = PI * 0.5
		actor.colocar(_piso(centro + Vector3(-0.8, 0, 2.3)))
		actor._angulo = 1.9
		aliados[0].pon(_piso(centro + Vector3(-1.5, 0, -2.2)), 1.2)
		aliados[1].pon(_piso(centro + Vector3(1.8, 0, -5.4)), -0.6)
		for k in 20:
			await get_tree().process_frame
		if Zonas.SONGS.has(cual):
			mascota.anima(&"flotar")
			cantar(cual, false)
		else:
			mascota.anima(cual, 0.0)
		await _pasa(float(q[1]))
		_mirar(mascota.global_position + Vector3(0, 0.7, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1
		callar()
		fx.stop_song(true)


# ------------------------------------------------------------------ película

func _seguir(_dt: float, _corte := false) -> void:
	pass                                                  # acá cada toma lleva su cámara


## Cámara por llaves: [[segundo, giro, altura, distancia, alto del foco, campo], ...], con partida y llegada suaves.
func _camara(foco: Vector3, t: float, llaves: Array) -> void:
	var a: Array = llaves[0]
	var b: Array = llaves[0]
	for q in llaves:
		if float(q[0]) <= t:
			a = q
		b = q
		if float(q[0]) > t:
			break
	var u := 0.0 if float(b[0]) <= float(a[0]) else smoothstep(0.0, 1.0, (t - float(a[0])) / (float(b[0]) - float(a[0])))
	var v := []
	for i in range(1, a.size()):
		v.append(lerpf(float(a[i]), float(b[i]), u))
	cam.fov = v[4] if v.size() > 4 else 50.0
	_mirar(foco + Vector3(0, v[3], 0), deg_to_rad(v[0]), deg_to_rad(v[1]), v[2])


func _dice(que: String) -> void:
	rotulo.text = que


## Deja a todos en su lugar para la toma que sigue. l, d, a, b: [x, z, hacia dónde mira en grados], desde el centro. [] = no sale.
func _pon(l: Array, d: Array, a: Array, b: Array, seguir := false) -> void:
	callar()
	fx.stop_song(true)
	sigue = seguir
	quieto_mira = true
	_vel = Vector3.ZERO
	mira = deg_to_rad(l[2])
	mascota.global_position = _piso(centro + Vector3(l[0], 0, l[1]))
	mascota.rotation.y = mira
	mascota._antes = Vector3.INF
	mascota.anima(&"flotar", 0.0)
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(d[0], 0, d[1])))
	actor._angulo = deg_to_rad(d[2])
	actor.modelo.rotation.y = actor._angulo
	for q in [[aliados[0], a], [aliados[1], b]]:
		q[0].guarda(q[1].is_empty())
		if not q[1].is_empty():
			q[0].pon(_piso(centro + Vector3(q[1][0], 0, q[1][1])), deg_to_rad(q[1][2]))


func _letra(tam: int) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_constant_override("outline_size", int(tam * 0.32))
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.08, 0.16))
	l.add_theme_color_override("font_color", Color(1.0, 0.95, 0.98))
	capa.add_child(l)
	return l


func _bajo(l: Label, p: Vector3) -> void:
	l.reset_size()
	l.position = cam.unproject_position(p) - Vector2(l.size.x * 0.5, 0)


func _pelicula() -> void:
	guion = OS.get_environment("GUION")
	if guion != "":
		RenderingServer.render_loop_enabled = false
	letrero.hide()
	rotulo = _letra(58)
	rotulo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT, Control.PRESET_MODE_MINSIZE, 60)
	rotulo.grow_vertical = Control.GROW_DIRECTION_BEGIN
	for a in aliados:
		a.n._etiqueta.label_settings.font_size = 30
	for k in 4:
		await get_tree().process_frame
	await _toma_antes()
	await _toma_paseo()
	await _toma_vida()
	await _toma_mana()
	await _toma_viento()
	await _toma_alcance()
	await _toma_gestos()


## El de antes y el de ahora, lado a lado, haciendo lo mismo.
func _toma_antes() -> void:
	_pon([0, -1.02, 90], [-30, 0, 90], [], [])
	var viejo: Node3D = (load(ANTES) as PackedScene).instantiate()
	arena.add_child(viejo)
	viejo.scale = Vector3.ONE * TAMANO
	viejo.global_position = _piso(centro + Vector3(0, 0, 1.02))
	viejo.rotation.y = PI * 0.5
	var va: AnimationPlayer = viejo.find_children("*", "AnimationPlayer", true, false)[0]
	va.get_animation("flotar").loop_mode = Animation.LOOP_LINEAR
	va.play("flotar")
	var l1 := _letra(72)
	l1.text = "Antes"
	var l2 := _letra(72)
	l2.text = "Ahora"
	_dice("")
	var hizo := [false]
	await _rodar(4.4, func(t: float) -> void:
		if t > 1.5 and not hizo[0]:
			hizo[0] = true
			va.play("alegria", 0.2)
			mascota.anima(&"alegria", 0.2)
		_camara(centro, t, [[0.0, 78, 9, 3.75, 0.60, 40], [4.4, 104, 12, 3.45, 0.64, 40]])
		_bajo(l1, viejo.global_position + Vector3(0, -0.10, 0))
		_bajo(l2, mascota.global_position + Vector3(0, -0.10, 0)))
	l1.queue_free()
	l2.queue_free()
	viejo.queue_free()


## Al lado de su dueño, y después su cara.
func _toma_paseo() -> void:
	_pon([-5.4, 1.35, 90], [-6.2, 0, 90], [], [], true)
	quieto_mira = false
	mascota.anima(&"volar", 0.0)
	_dice("Lumisán, el ajolote cantor")
	var hizo := [false]
	await _rodar(5.4, func(t: float) -> void:
		if t < 2.5:
			_andar(Vector3(1, 0, 0))
		else:
			actor.entrada = Vector2.ZERO
		if t > 3.0 and not hizo[0]:
			hizo[0] = true
			sigue = false
			mascota.anima(&"curiosidad", 0.3)
		var u := smoothstep(2.0, 3.3, t)
		var medio: Vector3 = (actor.global_position + Vector3(0, 0.25, 0)).lerp(mascota.global_position, 0.55)
		_camara(medio.lerp(mascota.global_position, u), t, [[0.0, 48, 10, 5.0, 0.75, 45], [2.0, 62, 9, 4.6, 0.75, 45], [3.5, 88, 5, 2.15, 0.66, 40], [5.4, 78, 6, 2.0, 0.66, 40]]))


func _toma_vida() -> void:
	_pon([0, 0, 90], [-0.9, 2.35, 125], [-1.6, -2.2, 60], [3.4, -8.0, 0])
	_dice("Canto de Vida\nCura a los que están adentro")
	var hizo := [false, false]
	await _rodar(7.1, func(t: float) -> void:
		if t > 0.35 and not hizo[0]:
			hizo[0] = true
			cantar(&"canto_verde")
		if t > 2.3 and not hizo[1]:
			hizo[1] = true
			aliados[1].meta = _piso(centro + Vector3(1.9, 0, -2.1))
		_camara(mascota.global_position, t, [[0.0, 84, 6, 2.5, 0.66, 45], [0.7, 84, 7, 2.6, 0.66, 45], [2.6, 72, 25, 8.7, 0.35, 50], [7.1, 50, 29, 8.4, 0.35, 50]]))


func _toma_mana() -> void:
	_pon([0, 0, 118], [1.2, 2.5, 150], [-2.6, 0.9, 110], [-1.5, -2.3, 120])
	_dice("Canto de Maná\nDevuelve maná a los que están adentro")
	var hizo := [false]
	await _rodar(6.9, func(t: float) -> void:
		if t > 0.25 and not hizo[0]:
			hizo[0] = true
			cantar(&"canto_azul")
		_camara(mascota.global_position, t, [[0.0, 146, 6, 6.2, 0.55, 50], [2.4, 134, 7, 5.6, 0.55, 50], [5.4, 98, 32, 9.2, 0.35, 50], [7.4, 90, 36, 9.2, 0.35, 50]]))


## Corriendo hacia el lago, con la cámara del jugador y después de costado.
func _toma_viento() -> void:
	var va := Vector3(-0.8, 0, 0.6)
	var izq := Vector3(0.6, 0, 0.8)
	var g := rad_to_deg(atan2(va.x, va.z))
	var de := Vector3(10.6, 0, -2.2)
	var l := de - izq * 1.35 + va * 0.85
	var a := de + izq * 2.0 + va * 0.6
	_pon([l.x, l.z, g], [de.x, de.z, g], [a.x, a.z, g], [], true)
	quieto_mira = false
	_dice("Canto del Viento\nTodos corren 20 % más rápido, y la zona va con ellos")
	_desde_el_jugador()
	hombro.mirar_giro = atan2(-va.x, -va.z)
	hombro.mirar_incl = -13.0
	hombro.dist_detras = 5.2
	hombro._seguir_detras(1.0)
	var hizo := [false, false]
	await _rodar(6.9, func(t: float) -> void:
		if t > 0.3 and not hizo[0]:
			hizo[0] = true
			cantar(&"canto_morado")
		if t > 0.8:
			_andar(va)
			aliados[0].rapidez = 3.6
			aliados[0].meta = _piso(actor.global_position + va * 1.2 + izq * 2.0)
		if t > 3.9 and not hizo[1]:
			hizo[1] = true
			_desde_el_jugador(false)
		if t > 3.9:
			_camara(mascota.global_position, t, [[3.9, 284, 13, 8.2, 0.5, 50], [6.9, 236, 25, 8.8, 0.5, 50]]))
	_desde_el_jugador(false)
	actor.entrada = Vector2.ZERO


## Los tres alcances desde arriba. Una compañera sale y vuelve a entrar.
func _toma_alcance() -> void:
	_pon([0, 11.5, 90], [-1.2, 13.4, 60], [1.6, 2.5, 60], [-1.6, -4.7, 60])
	_dice("La línea gruesa es el alcance exacto: 4 bloques")
	var m := [mascota]
	var f := [fx]
	for k in 2:
		var x := _nueva_mascota(centro + Vector3(0, 0, 2.5 - 9.0 * k))
		x.rotation.y = PI * 0.5
		m.append(x)
		f.append(_nuevos_cantos(x))
	var hizo := [false, false, false, false]
	await _rodar(6.8, func(t: float) -> void:
		if t > 0.2 and not hizo[0]:
			hizo[0] = true
			cantar(&"canto_verde")
			for k in [1, 2]:
				f[k].start_song(Zonas.SONGS[k], m[k], ALCANCE, DURA)
				m[k].cantar(Zonas.SONGS[k], DURA)
		if t > 0.2:
			f[1].set_recipients([aliados[0].n] if Vector2(aliados[0].p.x - m[1].global_position.x, aliados[0].p.z - m[1].global_position.z).length() <= ALCANCE else [])
			f[2].set_recipients([aliados[1].n])
		if t > 1.2 and not hizo[1]:
			hizo[1] = true
			aliados[0].rapidez = 3.0
			aliados[0].meta = _piso(centro + Vector3(5.6, 0, 1.4))
		if t > 3.5 and not hizo[2]:
			hizo[2] = true
			aliados[0].meta = _piso(centro + Vector3(1.7, 0, 0.6))
			_dice("La aguja da una vuelta: al cerrarla, se acaba el canto")
		if t < 3.5:
			_camara(centro + Vector3(0.8, 0, 2.5), t, [[0.0, 90, 46, 17.6, 0.0, 50], [3.5, 90, 58, 17.2, 0.0, 50]])
		else:                                              # de cerca, donde se cierra la vuelta
			_camara(centro + Vector3(3.2, 0, 1.7), t, [[3.5, 64, 19, 4.7, 0.35, 50], [6.8, 78, 24, 4.9, 0.30, 50]]))
	for k in [1, 2]:
		f[k].queue_free()
		m[k].queue_free()


func _toma_gestos() -> void:
	_pon([0, 0, 90], [-30, 0, 90], [], [])
	_dice("Conserva sus 39 animaciones")
	for q in [["dormir", 1.7, 96, 12], ["victoria", 1.8, 70, 7], ["coletazo", 1.3, 48, 12]]:
		mascota.anima(StringName(q[0]), 0.0)
		mascota.rotation.y = PI * 0.5
		await _rodar(q[1], func(t: float) -> void:
			_camara(mascota.global_position, t, [[0.0, q[2], q[3], 2.7, 0.55, 40], [q[1], q[2] - 9, q[3], 2.5, 0.55, 40]]))


# ------------------------------------------------------------------ las fotos de la lámina

func _lamina(d: String) -> void:
	RenderingServer.render_loop_enabled = false
	letrero.hide()
	for a in aliados:
		a.n._etiqueta.label_settings.font_size = 1
	# el de antes y el de ahora, en la misma pose y desde el mismo lugar
	var viejo: Node3D = (load(ANTES) as PackedScene).instantiate()
	arena.add_child(viejo)
	viejo.scale = Vector3.ONE * TAMANO
	viejo.rotation.y = PI * 0.5
	viejo.global_position = _piso(centro)
	var va: AnimationPlayer = viejo.find_children("*", "AnimationPlayer", true, false)[0]
	va.play("flotar")
	va.seek(0.9, true)
	va.pause()
	_pon([-30, 0, 90], [-30, 3, 90], [], [])
	await _foto(d + "/antes", centro, 62, 9, 2.5, 0.66, 40)
	viejo.hide()
	_pon([0, 0, 90], [-30, 0, 90], [], [])
	await _foto(d + "/ahora", centro, 62, 9, 2.5, 0.66, 40, 0.9)
	await _foto(d + "/cara", centro + Vector3(0.30, 0, 0), 96, 4, 1.35, 0.66, 40, 0.6)
	await _foto(d + "/lado", centro + Vector3(-0.18, 0, 0), 172, 8, 2.65, 0.62, 40, 0.5)
	await _foto(d + "/atras", centro + Vector3(-0.10, 0, 0), -38, 24, 2.7, 0.60, 40, 0.5)
	# cada par de branquias con su canto; sin la zona, para que se vean
	for k in 3:
		_pon([0, 0, 90], [-30, 0, 90], [], [])
		mascota.cantar(Zonas.SONGS[k], DURA)
		await _foto(d + "/branquias_%d" % k, centro + Vector3(0.12, 0, 0), 84, 7, 2.0, 0.66, 40, [2.35, 1.66, 1.78][k])
		mascota.callar()
		await _foto("", centro, 0, 0, 3, 0, 40, 0.8)
	mascota.cantar(&"canto_verde", DURA)
	await _foto(d + "/cola", centro + Vector3(-0.72, 0, 0), 176, 14, 1.35, 0.60, 40, 2.6)
	mascota.callar()
	# junto a su dueño
	_pon([0.25, 1.15, 78], [0, 0, 82], [], [])
	await _foto(d + "/escala", centro + Vector3(0, 0, 0.45), 80, 7, 4.3, 0.95, 40, 0.8)
	# los tres cantos
	for k in 3:
		_pon([0, 0, 90], [-0.6, 2.4, 110], [-1.9, -1.9, 70], [])
		if k == 2:
			_pon([0, 0, 90], [-0.9, 2.2, 90], [-1.4, -2.1, 90], [])
			mascota.anima(&"volar", 0.0)
		cantar(Zonas.SONGS[k], false)
		await _foto(d + "/canto_%d" % k, centro, 78, 25, 8.1, 0.15, 50, [4.32, 4.40, 4.30][k])
	# desde arriba, los tres alcances
	_pon([0, 11.5, 90], [-1.2, 13.4, 60], [1.4, 1.0, 60], [-1.6, -4.7, 60])
	var m := [mascota]
	var f := [fx]
	for k in 2:
		var x := _nueva_mascota(centro + Vector3(0, 0, 2.5 - 9.0 * k))
		x.rotation.y = PI * 0.5
		m.append(x)
		f.append(_nuevos_cantos(x))
	for k in 3:
		f[k].start_song(Zonas.SONGS[k], m[k], ALCANCE, DURA)
		m[k].cantar(Zonas.SONGS[k], DURA)
	f[1].set_recipients([aliados[0].n])
	f[2].set_recipients([aliados[1].n])
	await _foto(d + "/arriba", centro + Vector3(0, 0, 2.5), 90, 72, 19.0, 0.0, 50, 4.5)
	for k in 3:
		f[k].stop_song(true)
		if k > 0:
			m[k].queue_free()
	# el borde de cerca
	_pon([0, 0, 90], [-30, 0, 90], [5.5, -6.5, -40], [])
	aliados[0].rapidez = 1.0
	aliados[0].meta = _piso(centro + Vector3(1.2, 0, -1.4))
	cantar(&"canto_azul", false)
	await _foto(d + "/borde", centro + Vector3(2.4, 0, -0.9), 64, 22, 4.8, 0.30, 50, 5.15)
	callar()
	fx.stop_song(true)
	# la zona de antes, si está a mano (el archivo del V9 no va en el juego)
	if ResourceLoader.exists("res://_v9/lumisan_song_vfx.gd"):
		viejo.show()
		_pon([-30, 0, 90], [-0.6, 2.4, 110], [-1.9, -1.9, 70], [])
		var v: Node3D = load("res://_v9/lumisan_song_vfx.gd").new()
		arena.add_child(v)
		for k in 3:
			v.start_song(Zonas.SONGS[k], viejo, ALCANCE, DURA)
			await _pasa(2.0)
			v.pulse_at(actor.global_position + Vector3.UP * 0.42)
			v.pulse_at(aliados[0].n.global_position + Vector3.UP * 0.42)
			await _foto(d + "/antes_canto_%d" % k, centro, 78, 25, 8.1, 0.15, 50, 0.3)
			v.stop_song()


## Espera y saca la foto. Sin ruta, solo espera.
func _foto(ruta: String, foco: Vector3, giro: float, altura: float, d: float, y: float, campo: float, espera := 0.3) -> void:
	await _pasa(espera)
	cam.fov = campo
	_mirar(foco + Vector3(0, y, 0), deg_to_rad(giro), deg_to_rad(altura), d)
	await ultimo.listo
	if ruta != "":
		await _sacar(ruta + ".png")
