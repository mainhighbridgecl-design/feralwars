extends "res://pruebas/raton_ladron.gd"
## El Maine Coon con esqueleto (juego3d/jugador/personaje_vivo.gd), con el jugador, los golpes y las habilidades de verdad.
## Abrir pruebas/maine_coon.tscn y darle F6.
##   WASD corre · Espacio salta · clic izquierdo o J pega · 1 … 9, 0, U, I, O, P, L las quince habilidades · K se cae / se levanta · H le pegan
##   F1 … F12 emociones · C calidad · T cambia la ropa (sin nada, normal, superior, épica, legendaria) · G gana una pelea · arrastrar = girar · rueda = acercar
## Sin mirar: PRUEBA=1. Fotos: FOTOS=/carpeta TOMAS="Ataque1:0.3:35:10:3:S,..." (animación : segundo : giro : altura : distancia [: ropa : calidad : ojos : boca : alto de la mira, o cara para seguir su cabeza : rasgos, con puntos, 0.0.0.2]);
## TONOS="0,0,0,2,0,0,0,0,1" los pone a todas con esos rasgos elegidos (Vivo.RASGOS).
## ropa: 0 nada · N normal · S superior · E épica · L legendaria, una letra para todo o una por parte (casco, armadura, pantalones, zapatos, arma).

const Vivo := preload("res://juego3d/jugador/personaje_vivo.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Lanza := preload("res://juego3d/habilidades/lanzador.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const LETRA := {"N": "normal", "S": "superior", "E": "epico", "L": "legendario"}
const HAB := ["tajo_giratorio", "embestida", "estocada_del_leon", "golpe_partidor", "corte_del_rey", "grito_de_guerra", "muro_de_acero", "golpe_de_pomo", "segundo_aliento", "fortaleza",
	"rugido", "salto_aplastante", "tajo_doble", "torbellino_de_acero", "furia_del_bosque"]
const EMOCION := ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Se_lame", "Ovillo", "Se_peina", "Se_estira"]
const TECLA := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_U, KEY_I, KEY_O, KEY_P, KEY_L]

class Campo extends Claro:
	func centro_celda(c: Vector2i) -> Vector3:
		return Vector3(c.x + 0.5, 0.0, c.y + 0.5)

var lanza: Node = null
var muneco: Node3D = null            # el que recibe
var _ropa := 2
var sexo := "macho"                  # pruebas/maine_coon_hembra.gd es esta misma prueba con ella
var emociones: Array = EMOCION
var raza := "gato_maine_coon"        # y pruebas/mastin_tibetano.gd, esta misma prueba con el perro
var habs: Array = HAB
var bando := "gatos"
var amigo_ := "gato_siames"
var se_llama := "Maine Coon"
var clase_ := ""                     # una de sus otras clases (pruebas/golden_retriever.gd), y con qué forma del arma parte
var modo_ := ""
var porte_ := 1.1                    # cuánto más grande que lo modelado va, por lo menos: es el más grande de los suyos
var cuando_ := 0.5                   # en qué segundo de su espera se saca el retrato
var marco_ := [Vector2i(904, 1532), 2.55, Vector3(-0.08, 1.06, 0.0), 0.0]      # el retrato: medida, lente, adónde mira la cámara y cuánto se gira él


static func ropa(t: String) -> Dictionary:
	var r := {}
	for i in Vivo.RANURAS.size():
		var l := t[0] if t.length() == 1 else t[i]
		if LETRA.has(l):
			r[Vivo.RANURAS[i]] = LETRA[l]
	return r


func _ready() -> void:
	Vivo.activo = true
	Vivo.apagadas = []
	Vivo.hembras = sexo == "hembra"
	seed(7)
	arena = Campo.new()
	_luz()
	_suelo()
	add_child(cam)
	ultimo.process_priority = 4000
	add_child(ultimo)
	cam.fov = 40
	cam.make_current()
	add_child(capa)
	control.set_anchors_preset(Control.PRESET_FULL_RECT)
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(control)
	letrero.position = Vector2(24, 18)
	letrero.add_theme_font_size_override("font_size", 20)
	letrero.add_theme_constant_override("outline_size", 8)
	letrero.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	capa.add_child(letrero)
	if OS.get_environment("RETRATO") != "":
		await _retrato(OS.get_environment("RETRATO"))
		get_tree().quit()
		return
	if OS.get_environment("FOTOS") != "":
		await _fotos(OS.get_environment("FOTOS"), OS.get_environment("TOMAS"))
		get_tree().quit()
		return
	actor = Actor.instantiate()
	arena.add_child(actor)
	actor.poner_raza(raza, sexo)
	actor.camara = cam
	actor.mundo = arena
	actor.progreso = Progresion.nueva(raza, {"clase": clase_, "nivel": 40} if clase_ != "" else {})
	actor.progreso.nivel = 40
	actor.poner_equipo(ropa("S"))
	actor.colocar(Vector3.ZERO)
	actor.vida = float(actor.vida_max())
	lanza = Lanza.new()
	lanza.jugador = actor
	lanza.progreso = actor.progreso
	lanza.mundo = arena
	actor.lanzador = lanza
	add_child(lanza)
	var e := EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = actor
	actor.add_child(e)
	muneco = load("res://juego3d/combate/muneco3d.tscn").instantiate()
	muneco.mundo = arena
	arena.add_child(muneco)
	muneco.colocar(Vector2i(0, 1))
	muneco.global_position = Vector3(0, 0, 1.6)
	if OS.get_environment("POSES") != "":
		await _jugada(OS.get_environment("POSES"))
		get_tree().quit()
	elif OS.get_environment("PRUEBA") != "":
		await _comprobar()


func _lanzar(h: String, con := true) -> void:
	var id: String = actor.progreso.casa() + "__" + h
	lanza.ejecutar(actor, id, actor.progreso.habilidad(id)["mecanica"], not con)


func _process(delta: float) -> void:
	EstadosReloj.reloj += delta
	if actor == null or _automatico():
		return
	actor.entrada = Vector2(Input.get_axis("ui_left", "ui_right") + float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
			Input.get_axis("ui_up", "ui_down") + float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))).limit_length(1.0)
	_mirar(actor.global_position + Vector3(0, 0.95, 0), ang, alt, dist)
	letrero.text = se_llama + " · %s · calidad %d · malla %d · %d cuadros por segundo\nWASD corre  Espacio salta  J pega  1-9 0 U I O P L habilidades  F1-F12 emociones  T ropa  C calidad  H le pegan  K se cae" % [
			actor.vivo._clip, actor._calidad_visual, actor.vivo._nivel, Engine.get_frames_per_second()]


func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo and actor != null:
		var k: int = ev.keycode
		if k in TECLA:
			_lanzar(habs[TECLA.find(k)])
		elif k >= KEY_F1 and k <= KEY_F12:
			actor.vivo.emocion(emociones[k - KEY_F1])
		match k:
			KEY_SPACE:
				actor.saltar()
			KEY_J:
				actor.atacar()
			KEY_H:
				actor.recibir_danio(int(actor.vida_max() * 0.08))
			KEY_K:
				actor.poner_ko(not actor.ko)
				actor.vida = float(actor.vida_max())
			KEY_G:
				actor.vivo.siente("gana", true)
			KEY_T:
				_ropa = (_ropa + 1) % 5
				actor.poner_equipo(ropa("0NSEL"[_ropa]))
			KEY_C:
				actor.poner_calidad_visual((actor._calidad_visual + 1) % 4)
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

## Un golpe que entra: si lo esquiva, otro.
func _pegarle(d: int) -> void:
	var tenia: float = actor.vida
	for i in 30:
		actor.recibir_danio(d)
		if actor.vida < tenia:
			return


func _quieto(s := 0.5) -> void:
	actor.entrada = Vector2.ZERO
	actor.vida = float(actor.vida_max())
	actor.vivo._pelea_hasta = -1.0
	actor.vivo._pendientes.clear()
	actor.vivo._vida_antes = -1.0
	actor.vivo._en_pelea_antes = false
	await _espera(s)


## El dibujo para elegir personaje (Razas.retrato): RETRATO=/tmp/grande.png lo saca grande y sin fondo; herramientas/maine_coon_retrato.py lo achica y le pone el borde.
## CLASE=samurai o monje: el de sus otras clases (ese lo achica herramientas/maine_coon_clases.py --retrato=...).
func _retrato(ruta: String) -> void:
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.size = marco_[0]
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = marco_[1]
	c.position = Vector3(-3.2, 3.05, 5.2)
	vp.add_child(c)
	c.look_at(marco_[2])
	for q in [[Vector3(-0.75, -0.95, 0), Color(1.0, 0.96, 0.88), 1.25], [Vector3(-0.35, 1.0, 0), Color(0.72, 0.84, 1.0), 0.45]]:
		var l := DirectionalLight3D.new()
		l.rotation = q[0]
		l.light_color = q[1]
		l.light_energy = q[2]
		vp.add_child(l)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.80, 0.80, 0.90)
	amb.environment.ambient_light_energy = 0.75
	vp.add_child(amb)
	var n := Node3D.new()
	vp.add_child(n)
	Razas.cargar_modelos(raza, n, sexo, {}, OS.get_environment("CLASE"))
	n.rotation.y = marco_[3]
	if sexo == "hembra" and marco_[3] == 0.0:
		n.rotation.y = -0.85                               # más de frente: el mandoble le cuelga por detrás y no cabía
	await _espera(cuando_)
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(ruta)


## Un minuto y medio de juego de verdad (pega quieto, corriendo, saltando y montado; lanza todo; le pegan; hace sus gracias), guardando dónde queda cada hueso:
## POSES=/tmp/poses.bin. Después, herramientas/choques.py --juego=/tmp/poses.bin dice qué se metió dentro de qué, con las mezclas entre animaciones y todo.
func _jugada(ruta: String) -> void:
	_mirar(Vector3(0, 0.95, 0), 0.5, 0.2, 5.0)
	await _espera(0.3)
	var v: Vivo = actor.vivo                                # cambia al cambiarle la ropa
	var f := FileAccess.open(ruta, FileAccess.WRITE)
	var hojas := []
	var nota := [""]
	var n := v._esq.get_bone_count()
	var cuadro := [0]
	var anota := func() -> void:
		cuadro[0] += 1
		if cuadro[0] % 2 == 1 or actor.vivo == null or not is_instance_valid(actor.vivo):
			return
		var y: Vivo = actor.vivo
		var p := PackedFloat32Array()
		for i in n:
			var t := y._esq.get_bone_global_pose(i)
			p.append_array([t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x, t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y, t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z])
		f.store_buffer(p.to_byte_array())
		hojas.append([nota[0], y._clip, snappedf(y._t, 0.001), y._piernas, y.con_arma])
	get_tree().process_frame.connect(anota)
	for arma in [true, false]:
		if not arma:
			actor.poner_equipo({"casco": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior"})
			await _espera(0.2)
			v = actor.vivo
		var z := "" if arma else " sin espada"
		for corre in [false, true]:
			nota[0] = ("corriendo" if corre else "quieto") + z
			actor.colocar(Vector3.ZERO)
			actor.entrada = Vector2(0, -1) if corre else Vector2.ZERO
			await _espera(0.6)
			for i in 6:
				while actor._enfriamiento > 0.0:
					await get_tree().process_frame
				actor.atacar()
				await _espera(0.1)
			await _espera(1.0)
			if arma:
				for h in habs:
					nota[0] = ("corriendo " if corre else "quieto ") + h
					actor.colocar(Vector3.ZERO)
					_lanzar(h)
					await _espera(2.2 if h in ["torbellino_de_acero", "furia_del_bosque"] else 1.35)
			nota[0] = "frena y salta" + z
			actor.entrada = Vector2.ZERO
			await _espera(0.4)
			actor.saltar()
			await _espera(0.25)
			actor.atacar()
			await _espera(1.4)
	actor.poner_equipo(ropa("S"))
	await _espera(0.2)
	v = actor.vivo
	nota[0] = "de la guardia al hombro, camina, corre"
	await _quieto(0.8)
	actor.entrada = Vector2(0, -0.4)
	await _espera(1.2)
	actor.entrada = Vector2(0, -1)
	await _espera(0.8)
	actor.entrada = Vector2.ZERO
	await _espera(0.6)
	nota[0] = "le pegan"
	for q in [0.05, 0.06, 0.25, 0.06]:
		actor.vida -= actor.vida_max() * q
		await _espera(0.9)
	actor.vida = float(actor.vida_max())
	for q in ["aturdido", "derribado"]:
		nota[0] = q
		Estados.de(actor).aplicar(q, 1.2)
		await _espera(2.6)
	nota[0] = "cae y se levanta"
	actor.poner_ko(true)
	await _espera(1.8)
	actor.poner_ko(false)
	actor.vida = float(actor.vida_max())
	await _espera(5.5)
	for em in emociones + ["Risa", "Sorpresa"]:
		nota[0] = "emoción " + em
		await _quieto(0.3)
		v.emocion(em)
		await _espera(3.0)
	nota[0] = "emoción cortada para correr"
	for em in ["Orgullo", v._del_cinto, "Carino", "Baile", "Se_estira"]:
		actor.entrada = Vector2.ZERO
		await _quieto(0.3)
		v.emocion(em)
		await _espera(1.4)
		actor.entrada = Vector2(0, -1)
		await _espera(0.6)
		actor.atacar()
		await _espera(0.9)
	get_tree().process_frame.disconnect(anota)
	f.close()
	var nombres := []
	for i in n:
		nombres.append(v._esq.get_bone_name(i))
	var g := FileAccess.open(ruta + ".json", FileAccess.WRITE)
	g.store_string(JSON.stringify({"huesos": nombres, "cuadros": hojas}))
	g.close()
	print("LISTO: %d cuadros de %d huesos" % [hojas.size(), n])


## Lo que va haciendo durante un rato, en orden.
func _lo_que_hace(s: float) -> Array:
	var l := []
	await _espera(s, func(_t: float) -> void:
		if l.is_empty() or l[-1] != actor.vivo._clip:
			l.append(actor.vivo._clip))
	return l


func _cuantos() -> int:
	return actor.modelo.get_children().filter(func(n: Node) -> bool: return n is Vivo and not n.is_queued_for_deletion()).size()


## Una animación que solo trae otra clase del mismo personaje: la lista de las que mandan en la cara es una para todas.
func _de_otra(c: String) -> bool:
	var otras: Dictionary = Vivo.PROPIO.get(Vivo.cual(raza, sexo), {}).get("clases", {})
	return otras.keys().any(func(k: String) -> bool: return k != clase_ and JSON.stringify(otras[k]).contains('"%s"' % c))


## Corriendo: a cuánto avanza por el suelo la pata que está pisando. 0 = no patina.
func _resbala(v: Vivo, segundos: float) -> float:
	var pies := [v._esq.find_bone("GarraD"), v._esq.find_bone("GarraI")]
	var antes := [Vector3.ZERO, Vector3.ZERO]
	var cuerpo := actor.global_position
	var datos := []
	var piso := 9.0
	var t := 0.0
	while t < segundos:
		await ultimo.listo
		var d := get_process_delta_time()
		var va := actor.global_position - cuerpo
		cuerpo = actor.global_position
		for i in 2:
			var p: Vector3 = (v._esq.global_transform * v._esq.get_bone_global_pose(pies[i])).origin
			piso = minf(piso, p.y)
			if t > 0.0:
				datos.append([p.y, absf((p - antes[i]).dot(va.normalized())) / d])
			antes[i] = p
		t += d
	var pisa := []
	for q in datos:
		if q[0] < piso + 0.02:
			pisa.append(q[1])
	pisa.sort()
	return pisa[pisa.size() / 2]


## Lo que solo hace cierta raza (pruebas/mastin_tibetano.gd).
func _propias() -> void:
	pass


func _comprobar() -> void:
	_mirar(Vector3(0, 0.95, 0), 0.5, 0.2, 5.0)
	await _espera(0.3)
	var v: Vivo = actor.vivo
	_ok(v != null and v.es_mio and v._quien == actor, "el jugador lleva el modelo con esqueleto (%d huesos)" % v._esq.get_bone_count())
	var faltan := []
	for c in v._habilidades.values() + v._con_efectos + v._suena.keys() + v._estelas.keys() + v._con_cara + v._gracias + v._clavado + ["Idle", "Libre", "Guardia", "Guardia_libre", "Caminar", "Caminar_libre", "Correr", "Correr_libre", "Aire", "Monta", "Monta_corre", "Sentado", "Zarpazo1", "Zarpazo2"]:
		if not v._info.has(c) and not c in faltan and not _de_otra(c):
			faltan.append(c)
	var mudos := []
	for l in v._suena.values():
		for x in l:
			if not ResourceLoader.exists("res://juego/audio/efectos/%s.ogg" % x[0]) and not x[0] in mudos:
				mudos.append(x[0])
	_ok(faltan.is_empty() and mudos.is_empty(), "no falta ninguna animación %s ni sonido %s" % [faltan, mudos])

	print("correr, frenar, saltar:")
	actor.entrada = Vector2(0, -1)
	await _espera(0.7)
	_ok(v._clip == "Correr", "corre (%s) a %.1f bloques por segundo" % [v._clip, v.rapidez])
	var resbala := await _resbala(v, 1.0)
	_ok(resbala < 0.3, "la pata que pisa se queda en su lugar: se corre a %.2f bloques por segundo" % resbala)
	var antes: String = v._clip
	actor.atacar()
	await _espera(0.15)
	_ok(v._clip.begins_with("Ataque") and v._piernas and v._ap2.current_animation == str(v._info["Correr"]["anim"]), "pega sin dejar de correr (%s, y las piernas %s)" % [v._clip, v._ap2.current_animation])
	await _espera(maxf(1.3, v.dur_ataque + 0.25))          # los de magia pegan más lento
	_ok(v._clip == "Correr" and not v._piernas, "y sigue corriendo (%s%s)" % [v._clip, ", las piernas aparte %.2f" % v._suelta_piernas if v._piernas else ""])
	actor.saltar()
	await _espera(0.3)
	_ok(v._clip in ["Salto", "Aire"], "salta (%s)" % v._clip)
	await _espera(0.9)
	actor.entrada = Vector2.ZERO
	await _espera(0.4)
	_ok(v._clip in ["Guardia", "Idle"], "frena (%s)" % v._clip)

	print("la seguidilla:")
	var vistos := []
	actor.colocar(Vector3.ZERO)
	await _espera(0.3)
	for i in 6:
		while actor._enfriamiento > 0.0:
			await get_tree().process_frame
		actor.atacar()
		await _espera(0.1)
		vistos.append(v._clip)
	_ok(vistos.count("Ataque1") == 2 and vistos.count("Ataque2") == 2 and vistos.count("Ataque3") == 2, "tres golpes que se repiten: %s" % str(vistos))

	print("habilidades:")
	for h in habs:
		actor.colocar(Vector3.ZERO)
		actor.modelo.rotation.y = 0.0
		actor._angulo = 0.0
		await _quieto(1.0)
		_lanzar(h)
		await _espera(0.12)
		var clip: String = v._clip
		await _espera(maxf(2.4, float(v._info[clip]["t"]) + 0.2))          # el Canto del Paladín dura 6,6
		_ok(clip == v._habilidades[h] and v._que < v.GOLPE, "%-20s %-15s y vuelve a %s" % [h, clip, v._clip])
	await _espera(9.0)
	_ok((v._furia == null or not v._furia.visible) and v._nevado == 0.0 and get_tree().get_node_count_in_group("astra_pulso") == 0, "se le apaga la furia")

	await _propias()
	v = actor.vivo                                           # las suyas pueden haberle cambiado la ropa: es otro

	print("lo que le hacen:")
	await _quieto(6.0)
	v._quieto = 5.0
	_pegarle(int(actor.vida_max() * 0.05))
	await _espera(0.1)
	_ok(v._clip == "Sorpresa", "si estaba tranquilo, se asusta (%s)" % v._clip)
	await _espera(1.8)
	actor.vida -= actor.vida_max() * 0.06
	await _espera(0.1)
	_ok(v._clip == "Impacto", "después, ya en pelea, acusa el golpe (%s)" % v._clip)
	await _espera(0.8)
	actor.vida -= actor.vida_max() * 0.42
	await _espera(0.1)
	_ok(v._clip == "Impacto_fuerte", "y uno de los grandes (%s)" % v._clip)
	await _espera(6.6)
	_ok(v._clip == "Enojo", "quedó mal parado: se enoja (%s)" % v._clip)
	for q in [["aturdido", "Aturdido"], ["derribado", "Caido"]]:
		await _quieto(2.5)
		Estados.de(actor).aplicar(q[0], 1.6)
		await _espera(1.2)
		_ok(v._clip == q[1], "%s: %s" % q)
		await _espera(1.4)
	await _quieto(1.0)
	actor.vida = actor.vida_max() * 0.15
	v._vida_antes = -1.0
	await _espera(0.5)
	_ok(v._clip == "Herido", "con poca vida: %s" % v._clip)
	actor.poner_ko(true)
	await _espera(2.0)
	_ok(v._clip == "Caido" and actor.modelo.rotation.x == 0.0, "cae: %s" % v._clip)
	actor.poner_ko(false)
	actor.vida = float(actor.vida_max())
	await _espera(0.3)
	_ok(v._clip == "Levanta", "se levanta: %s" % v._clip)
	await _espera(2.4)
	_ok(v._clip == "Tristeza", "y queda triste: %s" % v._clip)

	print("lo que siente por lo que pasa:")
	await _quieto(5.6)
	v.siente("gana", true)
	var sintio := await _lo_que_hace(8.0)
	_ok(sintio.find("Orgullo") >= 0 and sintio.find("Baile") > sintio.find("Orgullo"), "derrotó a un jefe: %s" % str(sintio))
	v.emocion("Baile")
	await _espera(1.0)
	actor.entrada = Vector2(1, 0)
	await _espera(0.3)
	_ok(v._clip == "Correr", "si se mueve, deja de bailar al tiro: %s" % v._clip)
	await _quieto(5.6)
	v.siente("nivel")
	await _espera(1.0)
	_ok(v._clip == "Victoria", "subió de nivel: %s" % v._clip)
	await _espera(3.0)
	var amigo := Remoto.new()
	arena.add_child(amigo)
	amigo.iniciar({"id": "y", "nombre": "Pelusa", "raza": amigo_, "sexo": "macho", "bando": bando, "nivel": 12, "x": actor.global_position.x + 1.6, "y": 0.0, "z": actor.global_position.z + 0.6, "a": 0.0, "vida": 100, "vm": 100, "eq": ropa("S"), "g": 0}, bando, control)
	sintio = await _lo_que_hace(4.0)
	_ok("Saludo" in sintio, "llega un amigo: %s" % str(sintio))
	var hizo_c := {}
	await _espera(22.0, func(_t: float) -> void: hizo_c[v._clip] = true)
	_ok(hizo_c.has("Carino"), "se queda al lado un rato: %s" % str(hizo_c.keys()))
	amigo.queue_free()
	v.emocion(v._gracias[0])
	Estados.de(actor).aplicar("elevado", 1.0)
	await _espera(0.4)
	_ok(v._clip == "Aire", "lo mandan por el aire: %s" % v._clip)
	await _espera(1.5)

	print("cuando cae un monstruo:")
	await _quieto(1.0)
	muneco.global_position = actor.global_position + Vector3(0, 0, 1.6)
	actor.atacar()
	await _espera(0.9)
	v.vio_caer(muneco, true)
	sintio = await _lo_que_hace(8.5)
	_ok(sintio.has("Orgullo") and sintio.has("Baile"), "si era un jefe, lo celebra apenas se calma: %s" % str(sintio))
	await _quieto(1.0)
	actor.atacar()
	await _espera(0.9)
	v.siente("gana", false, 0.1)
	v._pelea_hasta = minf(v._pelea_hasta, v._reloj + 0.9)
	sintio = await _lo_que_hace(4.0)
	_ok(sintio.has("Risa"), "si era uno común y está entero, a veces se ríe: %s" % str(sintio))

	print("solo, dos minutos:")
	await _quieto(4.0)
	var hizo := {}
	await _espera(120.0, func(_t: float) -> void: hizo[v._clip] = true)
	_ok(hizo.has("Sentado") and hizo.has("Dormido") and hizo.size() >= 6, "%s" % str(hizo.keys()))
	_pegarle(5)
	await _espera(0.2)
	_ok(v._modo_ocio == 0 and v._clip != "Dormido", "lo despiertan a golpes: %s" % v._clip)

	print("ropa:")
	for t in ["0", "N", "S", "E", "L", "LESN0", "0L0E0", "00S0L"]:
		actor.poner_equipo(ropa(t))
		await _espera(0.2)
		v = actor.vivo
		var n := 0
		for mi: MeshInstance3D in v._raiz.find_children("*", "MeshInstance3D", true, false):
			n += 1 if mi.visible else 0
		_ok(_cuantos() == 1 and n >= (5 if sexo == "macho" else 4), "%-6s %d mallas a la vista" % [t, n])      # a ella el casco no le tapa nada: no tiene malla «sin casco»
	actor.poner_equipo(ropa("SSSS0"))
	await _quieto(0.6)
	actor.atacar()
	await _espera(0.1)
	_ok(actor.vivo._clip.begins_with("Ataque" if actor.vivo._punos and actor.vivo._suya.is_empty() else "Zarpazo"), "sin mandoble, a zarpazos (%s)" % actor.vivo._clip)
	actor.poner_equipo(ropa("S"))

	print("montado:")
	actor.montar("lobo")
	await _espera(0.4)
	_ok(actor.vivo._clip == "Monta" and absf(actor.vivo.position.y - (0.542 + Vivo.SOBRE_SILLA)) < 0.06, "%s, a %.2f del suelo" % [actor.vivo._clip, actor.vivo.position.y])
	actor.desmontar()

	print("el más grande de los suyos:")
	await _espera(0.3)
	var orejas := 0.0
	for h in actor.vivo._esq.get_bone_count():
		if actor.vivo._esq.get_bone_name(h).begins_with("Oreja"):
			orejas = maxf(orejas, (actor.vivo._esq.global_transform * actor.vivo._esq.get_bone_global_pose(h)).origin.y)
	_ok(actor.vivo.porte > porte_ and actor.vivo._raiz.scale.is_equal_approx(Vector3.ONE * actor.vivo.porte) and absf(actor.sobra() - (maxf(actor.vivo._alto, actor.vivo._alto_casco) * actor.vivo.porte - Vivo.ALTO)) < 0.001,
			"mide %.2f bloques: %.2f más que uno común (las orejas le nacen a %.2f)" % [actor.vivo._alto * actor.vivo.porte, actor.sobra(), orejas])
	var marco := SubViewport.new()
	marco.own_world_3d = true
	add_child(marco)
	var lente := Camera3D.new()
	lente.projection = Camera3D.PROJECTION_ORTHOGONAL
	marco.add_child(lente)
	var pie := Node3D.new()
	marco.add_child(pie)
	var foto: Vivo = Vivo.de(Razas.cargar_modelos(raza, pie, sexo))
	await _espera(0.1)
	_ok(foto.porte == 1.0 and foto._raiz.scale == Vector3.ONE, "en un retrato va a la medida del marco")
	marco.queue_free()

	print("otro jugador:")
	var r := Remoto.new()
	arena.add_child(r)
	r.iniciar({"id": "x", "nombre": "Michi", "raza": raza, "sexo": sexo, "bando": bando, "nivel": 12, "x": 3.0, "y": 0.0, "z": 0.0, "a": 0.0, "vida": 100, "vm": 100, "eq": ropa("E"), "g": 0, "clase": clase_}, bando, control)
	await _espera(0.4)
	_ok(r.vivo != null and r.vivo._quien == r and not r.vivo.es_mio and r.vivo._clip == "Idle", "también lo lleva (%s)" % r.vivo._clip)
	_ok(r.cabeza().y > r.vivo._alto * r.vivo.porte + 0.1, "su nombre va por encima de las orejas (a %.2f)" % r.cabeza().y)
	for i in 30:
		r.actualizar({"x": 3.0 + i * 0.1, "y": 0.0, "z": 0.0, "a": PI / 2.0, "m": true, "vida": 100, "vm": 100, "eq": ropa("E"), "g": 1 if i > 20 else 0, "gd": 0.8})
		await _espera(0.033)
	_ok(r.vivo._clip.begins_with("Ataque") and r.vivo._piernas, "corre y pega (%s)" % r.vivo._clip)
	r.actualizar({"x": 6.0, "y": 0.0, "z": 0.0, "a": PI / 2.0, "m": false, "vida": 0, "vm": 100, "ko": true, "eq": ropa("E"), "g": 1})
	await _espera(1.6)
	_ok(r.vivo._clip == "Caido", "cae (%s)" % r.vivo._clip)
	r.queue_free()

	print("las demás razas y la hembra, con sus vóxeles:")
	for q in [["perro_rottweiler", "hembra"], ["perro_pastor_aleman", "macho"]]:
		actor.poner_raza(q[0], q[1])
		actor.poner_equipo(ropa("S"))
		await _espera(0.3)
		_ok(actor.vivo == null and actor._modelos.size() >= 5 and actor._modelos[0].get_child_count() > 0, "%s %s" % q)
	actor.poner_raza(raza, sexo)
	await _espera(0.3)
	_ok(actor.vivo != null and _cuantos() == 1, "y vuelve")

	print("cuánto cuesta:")
	var t0 := Time.get_ticks_usec()
	for i in 20:
		var n := Node3D.new()
		add_child(n)
		Razas.cargar_modelos_equipo(raza, n, ropa("S"), null, sexo, {}, modo_, clase_)
		n.queue_free()
	print("  armar uno: %.1f ms" % ((Time.get_ticks_usec() - t0) / 20000.0))
	v = actor.vivo
	t0 = Time.get_ticks_usec()
	for i in 600:
		v._process(1.0 / 60.0)
	print("  un cuadro: %.0f microsegundos" % ((Time.get_ticks_usec() - t0) / 600.0))
	print("LISTO: %d fallas" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Cada toma, con su animación llevada a mano hasta el segundo pedido (a 60 cuadros por segundo, con todo lo que se le suma en el juego).
func _fotos(carpeta: String, tomas: String) -> void:
	var n := 0
	for t in tomas.split(","):
		var d := t.strip_edges().split(":")
		var raiz := Node3D.new()
		add_child(raiz)
		var cuadros := Razas.cargar_modelos_equipo(raza, raiz, ropa(d[5] if d.size() > 5 else "S"), null, sexo,
				{"ojos": int(d[7]) if d.size() > 7 else 0, "boca": int(d[8]) if d.size() > 8 else 0,
				"tonos": Array((d[10].split(".") if d.size() > 10 else OS.get_environment("TONOS").split(",", false))).map(func(x: String) -> int: return int(x))}, modo_, clase_)
		var v := Vivo.de(cuadros)
		v.set_process(false)
		v.poner_calidad(int(d[6]) if d.size() > 6 else 0)
		_mirar(Vector3(0, float(d[9]) if d.size() > 9 and d[9] != "cara" else 0.95, 0), deg_to_rad(float(d[2])), deg_to_rad(float(d[3])), float(d[4]))
		await get_tree().process_frame
		if d[0] != "Idle":
			v._que = v.NADA
			v._hacer(d[0], v.GOLPE, 0.0)
			if d[0] == "Furia":
				v.furia(20.0)
		var pasos := int(round(float(d[1]) * 60.0))
		for i in maxi(1, pasos):
			v._process(1.0 / 60.0)
		if d.size() > 9 and d[9] == "cara":                # donde haya quedado su cabeza
			_mirar(v._esq.global_transform * v._esq.get_bone_global_pose(v._h["Cabeza"]).origin + Vector3(0, 0.22, 0), deg_to_rad(float(d[2])), deg_to_rad(float(d[3])), float(d[4]))
		if OS.get_environment("MALLA") != "":              # la de lejos, mirada de cerca
			v._poner_nivel(int(OS.get_environment("MALLA")))
		await ultimo.listo
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%02d.jpg" % [carpeta, n], 0.92)
		print("foto ", n, " ", t, " nivel ", v._nivel, " tam %.3f" % v._tam)
		n += 1
		raiz.queue_free()
		await get_tree().process_frame


func _automatico() -> bool:
	return OS.get_environment("POSES") != "" or super()
