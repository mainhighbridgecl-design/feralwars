extends Node3D
## El Ratón ladrón (105) en un claro plano, con el monstruo, el jugador, los efectos y los sonidos de verdad.
## Abrir pruebas/raton_ladron.tscn y darle F6.
##   1 puñalada · 2 tajo doble · 3 le mete la mano al bolsillo · 4 giro con el saco · 5 trampa · 6 bomba de humo
##   7 le pegan · 8 lo aturden · 9 gana · 0 lo derrota (vuelve a aparecer solo)
##   P  pelea solo (sí / no)      C  calidad (0 máxima … 3 celular viejo)      G  hace un gesto
##   WASD  mueve al gato · Espacio salta · arrastrar con el mouse = girar la cámara · rueda = acercar / alejar
##
## Sin mirar (herramientas/graba_godot.py corre pruebas/raton_ladron.tscn PRUEBA=1): comprueba los golpes, la trampa, el humo, los gestos,
## que se dibuje la malla que toca y que muera bien.
## Fotos: graba_godot.py fotos pruebas/raton_ladron.tscn 1280x720 FOTOS=/carpeta "TOMAS=Punalada:0.25:-60:10:3,Idle:1:0:8:2.4"
##   (animación o acción : segundos : giro : altura : distancia de la cámara [: calidad]).
## Con MUNDO=1 todo pasa en uno de los lugares del mapa donde viven (LUGAR = 1, 2, 3...). HORA = 0..1 (0.25 = mediodía).

const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const Estados := preload("res://juego3d/habilidades/estados.gd")
const GOLPES := ["Punalada", "Tajo_doble", "Robar", "Giro_de_saco"]
const ACCIONES := ["trampa", "bomba", "sorpresa", "gana", "burla", "aparece"]

class Claro extends Node3D:
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(floori(p.x), floori(p.z))
	func superficie(_c: Vector2i) -> float:
		return 0.0
	func es_agua_o_lava(c: Vector2i) -> bool:
		return absf(c.x) > 38 or absf(c.y) > 38

## Los estados miden el tiempo con el reloj de la máquina; acá, con el de la escena: da lo mismo que la prueba corra más rápido.
class EstadosReloj extends Estados:
	static var reloj := 0.0
	func _ahora() -> float:
		return reloj

## Avisa cuando ya se movieron todos en este cuadro: ahí se acomoda la cámara y se saca la foto.
class Ultimo extends Node:
	signal listo
	func _process(_delta: float) -> void:
		listo.emit()

class Camara extends Camera3D:
	func sacudir(_f: float, _dur: float) -> void:
		pass

var arena: Node3D = Claro.new()
var centro := Vector3.ZERO
var cam := Camara.new()
var ultimo := Ultimo.new()
var capa := CanvasLayer.new()
var letrero := Label.new()
var control := Control.new()
var sol: DirectionalLight3D = null
var ambiente: WorldEnvironment = null
var actor: CharacterBody3D = null
var raton: Node3D = null
var quien := "raton_ladron"           # las pruebas de otras criaturas parten de esta y lo cambian (buho_hechicero.gd)
var ficha := {}
var solo := false
var calidad := 0
var ang := -0.7
var alt := 0.25
var dist := 4.5
var arrastra := false
var fallos := 0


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
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		if f.id == quien:
			ficha = f
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza("gato_maine_coon")
	actor.camara = cam
	actor.vida = 100000000.0
	actor.mundo = arena
	actor.colocar(_piso(centro + Vector3(0, 0, 3)))
	_nuevo()
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
	elif OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
		get_tree().quit()


func _automatico() -> bool:
	return OS.get_environment("PRUEBA") != "" or OS.get_environment("FOTOS") != ""


## El sol y el ambiente de la escena principal del juego.
func _luz() -> void:
	var estado := (load("res://juego3d/escenas/principal3d.tscn") as PackedScene).get_state()
	for i in estado.get_node_count():
		if estado.get_node_name(i) not in [&"Sol", &"Ambiente"]:
			continue
		var n: Node = DirectionalLight3D.new() if estado.get_node_name(i) == &"Sol" else WorldEnvironment.new()
		for j in estado.get_node_property_count(i):
			n.set(estado.get_node_property_name(i, j), estado.get_node_property_value(i, j))
		add_child(n)
		if n is DirectionalLight3D:
			sol = n
		else:
			ambiente = n
	var ciclo: Node = load("res://juego3d/ambiente/ciclo_dia_noche.gd").new()
	ciclo.sol = sol
	ciclo.ambiente = ambiente
	add_child(ciclo)
	ciclo.set_process(false)
	ciclo._fase_fija = float(OS.get_environment("HORA")) if OS.get_environment("HORA") != "" else 0.22
	ciclo.region("", "", "")
	for i in 30:
		ciclo._actualizar()


## El Bosque de los Bigotes alrededor de uno de los lugares donde aparecen.
func _mundo_real() -> void:
	arena = load("res://juego3d/mundo/mundo_zonas.gd").new()
	add_child(arena)
	var k := maxi(1, int(OS.get_environment("LUGAR")))
	var puntos := []
	for f in ["res://juego/datos/mundo/indice.json", "res://juego/datos/campamentos.json"]:
		puntos += JSON.parse_string(FileAccess.get_file_as_string(f)).monstruos
	for p in puntos:
		if p.tipo == quien:
			centro = Vector3(p.x, 0, p.z)
			k -= 1
			if k == 0:
				break
	arena.preparar(arena.celda_de(centro))
	while not arena._pendientes.is_empty():
		arena._armar_trozo(arena._pendientes.pop_front())
	arena.set_process(false)
	centro = _piso(centro)


func _piso(p: Vector3) -> Vector3:
	return Vector3(p.x, arena.superficie(arena.celda_de(p)), p.z)


func _suelo() -> void:
	add_child(arena)
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(90, 1, 90)
	forma.shape = caja
	cuerpo.add_child(forma)
	cuerpo.position.y = -0.5
	arena.add_child(cuerpo)
	var st := SurfaceTool.new()                             # pasto en cuadros de un bloque, cada uno de un verde apenas distinto
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var azar := RandomNumberGenerator.new()
	azar.seed = 3
	for x in range(-24, 24):
		for z in range(-24, 24):
			st.set_color(Color(0.40, 0.58, 0.24).lerp(Color(0.33, 0.50, 0.20), azar.randf()))
			st.set_normal(Vector3.UP)
			for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				st.add_vertex(Vector3(x + q[0], 0, z + q[1]))
	var piso := MeshInstance3D.new()
	piso.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 1.0
	piso.material_override = mat
	arena.add_child(piso)


func _nuevo(d := Vector3.ZERO, f := {}) -> void:
	if raton != null and is_instance_valid(raton):
		raton.free()
	raton = _otro(d, f)
	raton.derrotado.connect(func(_m: Node) -> void:
		if not _automatico():
			get_tree().create_timer(5.0).timeout.connect(func() -> void: _nuevo()))


func _otro(d := Vector3.ZERO, f := {}, renace := false) -> Node3D:
	var r: Node3D = Monstruo.new()
	r.mundo = arena
	r.jugador = actor
	r.capa = control
	r.renacido = renace
	arena.add_child(r)
	r.preparar(ficha if f.is_empty() else f, _piso(centro + d))
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = r
	r.add_child(e)
	r.poner_calidad(calidad)
	return r


## Deja al ratón quieto mirando al gato, y al gato a `d` bloques.
func _acomodar(d: float) -> void:
	raton.global_position = centro
	raton._destino = centro
	raton._estado = "caza"
	raton._kit._estado = "caza"
	raton._kit._soltar()
	raton._kit._trampa = 99.0
	raton._kit._escapo = true
	raton._kit._antes = centro
	raton._enfriamiento = 99.0
	raton._terminar_telegr()
	raton._angulo = 0.0
	raton._modelo.rotation.y = 0.0
	raton.vida = raton.vida_max
	raton._kit._vida = raton.vida
	actor.entrada = Vector2.ZERO
	actor.colocar(_piso(centro + Vector3(0, 0, d)))


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if _automatico():
		return
	if is_instance_valid(raton) and raton._estado != "ko":
		if not solo and not raton._kit.ocupado():
			raton._enfriamiento = maxf(raton._enfriamiento, 1.0)
			raton._kit._trampa = 9.0
		_mirar(raton.global_position.lerp(actor.global_position, 0.35) + Vector3(0, 0.6, 0), ang, alt, dist)
		letrero.text = "Ratón ladrón · vida %d %% · calidad %d · %s\n1 puñalada  2 tajo doble  3 roba  4 giro  5 trampa  6 humo  7 le pegan  8 aturdido  9 gana  0 derrota  G gesto\nP pelea solo: %s   C calidad   WASD mueve al gato" % [
				int(100.0 * raton.vida / raton.vida_max), calidad, raton._kit._clip, "sí" if solo else "no"]


func _mirar(foco: Vector3, giro: float, altura: float, d: float) -> void:
	cam.position = foco + Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura)) * d
	cam.position.y = maxf(cam.position.y, _piso(cam.position).y + 0.2)
	cam.look_at(foco)


## Un golpe normal con el gesto elegido.
func _golpe(clip: String) -> void:
	var todos: Dictionary = raton._kit.golpes
	raton._kit.golpes = {clip: todos[clip]}
	raton._estado = "caza"
	raton._kit._estado = "caza"
	raton._atacar()
	raton._kit.golpes = todos


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if not is_instance_valid(raton) or raton._estado == "ko":
			return
		var kit: Node3D = raton._kit
		match ev.keycode:
			KEY_1, KEY_2, KEY_3, KEY_4:
				_golpe(GOLPES[ev.keycode - KEY_1])
			KEY_5:
				kit._hacer("trampa")
			KEY_6:
				kit._hacer("bomba")
			KEY_7:
				raton.recibir_golpe(5)
			KEY_8:
				Estados.de(raton).aplicar("aturdido", 2.0)
			KEY_9:
				kit._hacer("gana")
			KEY_0:
				raton.recibir_golpe(int(raton.vida_max))
			KEY_G:
				kit._descanso = 0.0
				raton._estado = "paseo"
				raton._espera = 6.0
			KEY_P:
				solo = not solo
			KEY_C:
				calidad = (calidad + 1) % 4
				raton.poner_calidad(calidad)
			KEY_SPACE:
				actor.saltar()
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			arrastra = ev.pressed
		elif ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(1.2, dist * 0.92)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(20.0, dist * 1.08)
	elif ev is InputEventMouseMotion and arrastra:
		ang -= ev.relative.x * 0.008
		alt = clampf(alt + ev.relative.y * 0.006, 0.02, 1.4)


# ------------------------------------------------------------------ comprobación

func _ok(cond: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if cond else "FALLA", que])
	if not cond:
		fallos += 1


func _espera(s: float, hacer := Callable()) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if hacer.is_valid():
			hacer.call(t)


func _comprobar() -> void:
	var ataque := float(ficha.ataque)
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)
	await get_tree().process_frame
	var kit = raton._kit
	_ok(kit != null and kit.anim != null and kit.esq != null and kit._pieles.size() == 3 and kit._efectos != null,
			"tiene su script, su esqueleto (%d huesos), %d animaciones y %d mallas" % [kit.esq.get_bone_count(), kit.anim.get_animation_list().size(), kit._pieles.size() + 1])
	var faltan := []
	for c in kit.gestos.keys() + kit.golpes.keys() + kit.con_efectos + ["Idle", "Caminar", "Correr", "Aturdido", "Impacto", "Impacto_fuerte", "Muerte"]:
		if not kit.anim.has_animation(c):
			faltan.append(c)
	for a in kit.acciones.values():
		if not kit.anim.has_animation(a[0]):
			faltan.append(a[0])
	var mudos := []
	var sonidos := []
	for g in kit.gestos.values():
		sonidos.append(g[1])
	for g in kit.golpes.values():
		sonidos.append(g[2])
	for a in kit.acciones.values():
		sonidos.append(a[3])
	for v in kit.voz.values():
		sonidos.append_array(v)
	for s in sonidos + [kit.paso_sonido]:
		if s != "" and not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % s):
			mudos.append(s)
	_ok(faltan.is_empty() and mudos.is_empty(), "no le falta ninguna animación %s ni sonido %s" % [str(faltan), str(mudos)])
	_ok(not raton._modelo.get_meta("es_bajo", false) and not ResourceLoader.exists("res://arte3d/monstruos_bajo/raton_ladron/modelo.glb"), "no quedó el modelo viejo de celular")

	print("golpes normales, con el jugador quieto:")
	for g in GOLPES:
		_acomodar(1.2)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0]
		_golpe(g)
		var en_pega := [0.0]
		await _espera(1.3, func(t: float) -> void:
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t
				en_pega[0] = kit._t)
		var q: float = (v0 - actor.vida) / ataque
		_ok(q >= 0.84 and q <= 1.16 and absf(cuando[0] - 0.2475) < 0.06, "%-13s pega a los %.2f s (la animación va en su segundo %.2f; pega en el %.2f) y quita %.2f veces su ataque" % [
				g, cuando[0], en_pega[0], float(kit.golpes[g][0]), q])

	print("trampa:")
	for corre in [false, true]:
		_acomodar(1.2)
		await _espera(0.3)
		var v0: float = actor.vida
		var cuando := [-1.0]
		var plantado: bool = kit._hacer("trampa") and kit.ocupado()
		await _espera(1.8, func(t: float) -> void:
			actor.entrada = Vector2.ZERO
			if corre and t > 0.75 and t < 1.2:
				_andar(Vector3.BACK)
			if cuando[0] < 0.0 and actor.vida < v0:
				cuando[0] = t)
		var q: float = (v0 - actor.vida) / ataque
		if corre:
			_ok(plantado and q == 0.0, "con un paso atrás a los 0,3 s de la marca se esquiva (quita %.2f)" % q)
		else:
			_ok(plantado and q > 0.8 and q < 1.2 and absf(cuando[0] - 0.98) < 0.06 and not kit.ocupado(), "se cierra a los %.2f s, quita %.2f y después sigue" % [cuando[0], q])

	print("bomba de humo:")
	_acomodar(1.2)
	await _espera(0.3)
	var de: Vector3 = raton.global_position
	var v0: float = actor.vida
	var sin_nombre := [false]
	kit._hacer("bomba")
	await _espera(2.4, func(_t: float) -> void: sin_nombre[0] = sin_nombre[0] or kit.oculto)
	var fue: float = (raton.global_position - de).length()
	_ok(fue > 1.0 and fue < 5.0 and sin_nombre[0] and not kit.oculto and not kit.ocupado() and actor.vida == v0,
			"sale a %.1f bloques, del otro lado del jugador, sin nombre mientras no está, y no daña" % fue)

	print("pelea entera contra un jugador que se queda, 40 segundos:")
	var cuenta := {}
	var golpeo := 0
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 2.5)))
	await _espera(0.5)
	raton.recibir_golpe(5)
	var antes := [""]
	var vio := [""]
	v0 = actor.vida
	await _espera(40.0, func(_t: float) -> void:
		if kit._que >= kit.GOLPE and kit._clip != antes[0]:
			cuenta[kit._clip] = int(cuenta.get(kit._clip, 0)) + 1
			if vio[0] == "":
				vio[0] = kit._clip
		antes[0] = kit._clip if kit._que >= kit.GOLPE else ""
		raton.vida = raton.vida_max
		kit._vida = raton.vida)
	golpeo = int(round((v0 - actor.vida) / ataque))
	_ok(vio[0] == "Sorpresa", "primero se sorprende (%s)" % vio[0])
	_ok(golpeo >= 20 and golpeo <= 27, "le quitó %d veces su ataque (uno cada 1,6 s son 25, igual que antes)" % golpeo)
	_ok(cuenta.get("Trampa", 0) >= 2 and cuenta.get("Trampa", 0) <= 5 and cuenta.size() >= 6, "usó %s" % str(cuenta))

	print("quieto, 90 segundos:")
	cuenta = {}
	_nuevo()
	kit = raton._kit
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.5, 12.0)
	var lejos := [0.0]
	await _espera(90.0, func(_t: float) -> void:
		cuenta[kit._clip] = snappedf(float(cuenta.get(kit._clip, 0.0)) + get_process_delta_time(), 0.01)
		lejos[0] = maxf(lejos[0], Vector2(raton.global_position.x - centro.x, raton.global_position.z - centro.z).length()))
	_ok(cuenta.has("Caminar") and cuenta.has("Idle") and cuenta.size() >= 5 and not cuenta.has("Correr") and lejos[0] < 6.5, "segundos en cada animación: %s" % str(cuenta))

	print("le pegan, lo frenan:")
	_acomodar(3.0)
	raton._estado = "paseo"
	raton._espera = 99.0
	kit._estado = "paseo"
	kit._soltar()
	kit._descanso = 99.0
	await _espera(0.4)
	raton._estado = "caza"
	kit._estado = "caza"
	raton._enfriamiento = 99.0
	raton.puede_mover_estados = false
	raton.recibir_golpe(10)
	await _espera(0.1)
	_ok(kit._clip == "Impacto", "un golpe: %s" % kit._clip)
	await _espera(0.8)
	raton.recibir_golpe(90)
	await _espera(0.1)
	_ok(kit._clip == "Impacto_fuerte", "uno grande: %s" % kit._clip)
	await _espera(1.5)
	_ok(kit._clip == "Idle", "y vuelve a estar en guardia (%s)" % kit._clip)
	for q in ["aturdido", "congelado", "petrificado", "derribado"]:
		_acomodar(1.2)
		var e: Node = raton.get_node("Estados")
		kit._hacer("trampa")
		await _espera(0.5)
		var iba: bool = kit.ocupado()
		var v1: float = actor.vida
		e.aplicar(q, 0.9, 0.0, actor.global_position)
		await _espera(0.2)
		var clip: String = kit._clip
		var p0: Quaternion = kit.esq.get_bone_pose_rotation(kit._cabeza)
		await _espera(0.35)
		var quieta: bool = p0.is_equal_approx(kit.esq.get_bone_pose_rotation(kit._cabeza))
		await _espera(1.6)
		_ok(iba and not kit.ocupado() and actor.vida == v1 and quieta == (q in ["congelado", "petrificado"]) and kit._clip == "Idle" and absf(raton._modelo.rotation.z) < 0.05,
				"%s en plena trampa: la pierde, %s y después sigue (%s)" % [q, "se queda duro" if quieta else "hace " + clip, kit._clip])
	raton.puede_mover_estados = true

	print("lo persigue y se rinde:")
	_acomodar(1.2)
	actor.colocar(_piso(centro + Vector3(0, 0, 8)))
	var corrio := [false]
	await _espera(1.5, func(_t: float) -> void: corrio[0] = corrio[0] or kit._clip == "Correr")
	_ok(corrio[0], "corre con su animación (velocidad %.2f de la que calza)" % kit.anim.speed_scale)
	seed(3)
	var burla := false
	for k in 8:                                            # se burla más de la mitad de las veces
		_acomodar(1.2)
		await _espera(0.2)
		actor.ko = true
		actor.ko = k % 2 == 0
		actor.set("invisible", k % 2 == 1)
		await _espera(0.3)
		if k % 2 == 0:
			_ok(kit._clip == "Victoria" and kit.ocupado(), "derrotó al jugador: %s" % kit._clip) if k == 0 else null
		elif kit._clip == "Risa":
			burla = true
		actor.ko = false
		actor.set("invisible", false)
	_ok(burla, "si se le escapa, se ríe")

	print("como lo ven los demás jugadores (réplica):")
	_nuevo()
	kit = raton._kit
	raton.replica = true
	actor.colocar(_piso(centro + Vector3(0, 0, 4)))
	var vistos := {}
	await _espera(5.0, func(t: float) -> void:
		raton.destino_red = centro + Vector3(0, 0, minf(t * 2.6, 9.0))
		vistos[kit._clip] = true)
	_ok(vistos.has("Correr"), "se mueve con sus animaciones: %s" % str(vistos.keys()))

	print("qué malla se dibuja:")
	_nuevo()
	kit = raton._kit
	raton._espera = 999.0
	kit._descanso = 999.0                                  # sin gestos: los que tiran monedas muestran además la malla de efectos
	actor.colocar(_piso(centro + Vector3(0, 0, 9)))
	for q in 4:
		calidad = q
		raton.poner_calidad(q)
		var ve := []
		for d in [1.6, 4.0, 14.0, 30.0]:
			cam.position = centro + Vector3(0, 0.6, -d)
			cam.look_at(centro + Vector3(0, 0.4, 0))
			await _espera(0.4)
			var n := []
			for mi in raton._modelo.find_children("Piel*", "MeshInstance3D", true, false):
				if mi.visible:
					n.append(str(mi.name).trim_prefix("Piel") if mi.name != "Piel" else "Entera")
			ve.append("/".join(n) + " cada %d" % kit._cada)
		_ok(ve[0].begins_with("Media" if q == 3 else "Entera") and ve[3].begins_with("Baja") and ve[2].begins_with("Baja") and ve[1].count("/") == 0, "calidad %d: a 1,6 · 4 · 14 · 30 bloques se ve %s" % [q, str(ve)])
	calidad = 0
	raton.poner_calidad(0)
	cam.position = centro + Vector3(0, 0.6, -4)
	cam.look_at(centro + Vector3(0, 0.6, -20))
	await _espera(0.5)
	_ok(not kit._se_ve and kit._cada == 8, "detrás de la cámara no se anima")
	_mirar(centro + Vector3(0, 0.4, 0), -0.8, 0.3, 3.5)

	print("reaparece y muere:")
	raton.free()
	raton = _otro(Vector3.ZERO, {}, true)
	kit = raton._kit
	_ok(kit._clip == "Aparecer", "vuelve en una nube (%s)" % kit._clip)
	await _espera(1.5)
	raton.recibir_golpe(int(raton.vida_max) + 1)
	var t := 0.0
	var hizo := ""
	while is_instance_valid(raton) and t < 8.0:
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > 1.0 and hizo == "":
			hizo = kit._clip
	_ok(hizo == "Muerte" and t > 2.9 and t < 3.8, "hace %s y desaparece a los %.1f s" % [hizo, t])
	print("jefe de evento (más grande, avisa más lento):")
	var grande := ficha.duplicate()
	grande.merge({"modelo": "raton_ladron", "rango": "jefe", "escala": 1.25, "vida": int(ficha.vida) * 2}, true)
	raton = _otro(Vector3.ZERO, grande)
	kit = raton._kit
	_acomodar(1.2)
	await _espera(0.3)
	v0 = actor.vida
	_golpe("Punalada")
	var pega := [-1.0]
	await _espera(1.4, func(tt: float) -> void:
		if pega[0] < 0.0 and actor.vida < v0:
			pega[0] = tt)
	_ok(absf(pega[0] - 0.4125) < 0.06, "pega a los %.2f s" % pega[0])
	raton.free()
	await _espera(3.0)
	var sobran := 0
	for n in arena.get_children():
		if n is CPUParticles3D or n is MeshInstance3D and n.top_level:
			sobran += 1
	_ok(sobran == 0, "no quedan efectos sueltos (%d)" % sobran)
	print("OK Ratón ladrón" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


func _andar(dir: Vector3) -> void:
	var der: Vector3 = actor.camara.global_basis.x
	der.y = 0.0
	var aba: Vector3 = actor.camara.global_basis.z
	aba.y = 0.0
	actor.entrada = Vector2(dir.dot(der.normalized()), dir.dot(aba.normalized()))


# ------------------------------------------------------------------ fotos

func _fotos(carpeta: String, tomas: String) -> void:
	RenderingServer.render_loop_enabled = false            # solo dibuja los cuadros que se guardan
	letrero.hide()
	var n := 0
	for toma in tomas.split(",", false):
		var q := toma.split(":")
		var cual := q[0]
		calidad = int(q[5]) if q.size() > 5 else 0
		_nuevo()
		_mirar(centro + Vector3(0, 0.45, 0), deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await get_tree().process_frame
		_acomodar(1.25)
		await _espera(0.5)
		if GOLPES.has(cual):
			_golpe(cual)
		elif ACCIONES.has(cual):
			raton._kit._hacer(cual)
		elif cual == "muerte":
			raton.recibir_golpe(int(raton.vida_max) + 1)
		elif cual == "corre":
			raton._estado = "vuelta"
			raton.origen = centro + Vector3(0, 0, 30)
		else:
			raton._kit._una_vez(cual, raton._kit.GOLPE, 0.0, 1.0)
		await _espera(float(q[1]))
		var foco: Vector3 = raton.global_position + Vector3(0, 0.45, 0) if cual != "bomba" else centro + Vector3(0, 0.5, 0.6)
		_mirar(foco, deg_to_rad(float(q[2])), deg_to_rad(float(q[3])), float(q[4]))
		await ultimo.listo
		await _sacar("%s/toma_%02d.png" % [carpeta, n])
		n += 1


## Dibuja este cuadro entero (recién al final del cuadro están al día los huesos y los lugares de todos) y lo guarda.
func _sacar(ruta: String) -> void:
	RenderingServer.render_loop_enabled = true
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw                    # las partículas recién creadas se ven desde el segundo cuadro
	var im := get_viewport().get_texture().get_image()
	RenderingServer.render_loop_enabled = false
	im.save_png(ruta)
