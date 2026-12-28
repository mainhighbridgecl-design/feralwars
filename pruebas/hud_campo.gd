extends Node3D
## Prueba visual local. Progresión en memoria y secuencia de golpes reproducible.
const Mundo = preload("res://juego3d/mundo/mundo_zonas.gd")
const H = preload("res://juego/hud/hud.gd")
var hud = preload("res://juego/hud/hud.tscn").instantiate()
var actor = preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
var cam := Camera3D.new()
var enemigos := []
var mundo = Mundo.new()
var salida := OS.get_environment("OUT")
var nombre := "Mynekun"
var historia = preload("res://juego3d/historia/historia_mundo.gd").new()

func _ready():
	H.forzar_botones_celular = OS.get_environment("MOVIL") == "1"
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.background_mode = Environment.BG_COLOR
	amb.environment.background_color = Color("9ecbcb")
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color("dae4ff")
	amb.environment.ambient_light_energy = 0.38
	add_child(amb)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-53, -34, 0)
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 42
	sol.light_color = Color("fff0cd")
	sol.light_energy = 0.58
	add_child(sol)
	add_child(cam)
	add_child(mundo)
	var c := Vector2i(505,550)
	mundo.preparar(c)
	mundo.set_process(false)
	add_child(actor)
	actor.set_physics_process(false)
	actor.mundo = mundo
	actor.poner_raza("gato_maine_coon")
	var prendas := {"armadura":"epico","arma":"epico","pantalones":"epico","zapatos":"epico"}
	actor.poner_equipo(prendas)
	var centro := Vector3(c.x + 0.5, mundo.superficie(c), c.y + 0.5)
	actor.colocar(centro)
	actor.mirar_a(centro + Vector3(-1,0,-0.22))
	cam.fov = 44
	cam.position = centro + Vector3(5.6,10.6,9.4)
	cam.look_at(centro + Vector3(-0.8,0.8,0))
	cam.make_current()
	var datos := {}
	for ficha in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		datos[ficha.id] = ficha
	var capa := CanvasLayer.new()
	add_child(capa)
	var numeros := Control.new()
	numeros.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	numeros.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(numeros)
	for pos in [Vector2i(-2,0),Vector2i(-3,2),Vector2i(2,1)]:
		var e = preload("res://juego3d/combate/monstruo3d.gd").new()
		add_child(e)
		e.capa = numeros
		var ficha: Dictionary = datos["lunito"].duplicate()
		ficha.vida = 1920
		e.jugador = actor
		e.preparar(ficha, Vector3(centro.x+pos.x,mundo.superficie(c+pos),centro.z+pos.y))
		e.esperando_red = true
		e._modelo.rotation.y = atan2(-float(pos.x),-float(pos.y))
		enemigos.append(e)
		e.derrotado.connect(_derrota)
	add_child(hud)
	var p := Progresion.nueva("gato_maine_coon")
	p.nivel = 45
	p.bolsa = {"pocion_3":29,"pocion_5":8,"pergamino_regreso":4}
	var tecnicas := ["tajo_giratorio","embestida","torbellino_de_acero","golpe_partidor"]
	for i in 4:
		var id: String = "maine_coon__" + tecnicas[i]
		p.activas[i] = id
		p.rangos[id] = 1
	var foto := preload("res://arte/personajes/gato_maine_coon/gato_maine_coon_frente_izq_quieto.png")
	hud.poner_progreso(p,foto,"Guerrero","gato_maine_coon")
	hud.poner_jugador("Mynekun","Guerrero")
	hud.poner_retrato_equipo("gato_maine_coon",prendas)
	hud.poner_vida(1920,2400)
	hud.poner_mana(432,500)
	hud.poner_exp(74,100)
	hud.poner_mundo(actor,cam,mundo)
	if actor.vivo: actor.vivo.poner_quien(self)
	hud.chat._mensajes.clear()
	hud.chat._elegir("todo")
	hud.chat._redibujar_log()
	for t in ["Has entrado en " + mundo.zonas[mundo.zona_en(c)].nombre + ".", "Misión aceptada · La primera cacería"]:
		hud.chat._agregar({"canal":"sistema","texto":t})
	hud.chat._agregar({"canal":"global","nombre":"Luna","bando":"gatos","texto":"¡Voy en camino!"})
	historia.juego = self
	add_child(historia)
	historia.set_process(false)
	var m = historia._misiones[4]
	historia._seg_titulo.text = m.titulo
	historia._seg_objetivo.text = "◆  %s   0 / 3" % m.objetivo
	historia._seg_pista.text = m.pista_cel if H.tactil() else m.pista_pc
	if hud.campo: hud.campo.actualizar_seguimiento()
	historia._seguimiento.show()
	print("Escenario ",c," ",centro, " ",mundo.zonas[mundo.zona_en(c)].nombre, " modelo ",actor.vivo)
	for j in 8:
		for e in enemigos:
			e._actualizar_barra()
		await get_tree().process_frame
	var video := OS.get_environment("VIDEO")=="1"
	var cierre := 243 if video or salida.is_empty() else 72
	var toma := OS.get_environment("TOMA")
	for f in cierre:
		_secuencia(f)
		if OS.get_environment("FICHA") == "1" and f in [42,96]:
			var mov := InputEventMouseMotion.new()
			mov.position = hud.slots_activas[0].get_global_rect().get_center() if f == 42 else Vector2(800,400)
			get_viewport().push_input(mov,true)
		await RenderingServer.frame_post_draw
		if salida != "" and (video or f in [62,64,66]):
			var imagen := get_viewport().get_texture().get_image()
			if video: imagen.save_jpg(salida+"/%04d.jpg" % f,0.96)
			if f in [62,64,66]: imagen.save_png(salida + "/" + toma + str(f) + ".png")
		await get_tree().process_frame
	get_tree().quit()

# La escena de prueba fija al actor en una celda. Sin paso de física is_on_floor no cambia.
func contar_a(v) -> void:
	actor.contar_a(v)
	v.suelo = true
	v.vida = hud.barra_vida.value
	v.vida_max = hud.barra_vida.max_value

func _golpe(i: int, cantidad: int, intenso := false) -> void:
	var e = enemigos[i]
	# Daño de ensayo. Se reproduce la misma ruta visual que al recibir el impacto.
	e._aplicar_dano(cantidad,false,intenso)
	hud.astra.enfocar(e,cantidad)
	preload("res://juego3d/astra/impacto.gd").emitir(self,e.global_position+Vector3.UP*0.65,intenso,0)

func _animar(clip: String) -> void:
	if actor.vivo:
		match clip:
			"Tajo_giratorio": actor.vivo.habilidad(hud.progreso.activas[0],Color("ffac46"))
			"Torbellino": actor.vivo.habilidad(hud.progreso.activas[2],Color("68c8ff"))
			"Partidor": actor.vivo.habilidad(hud.progreso.activas[3],Color("ff7134"))
			_: actor.vivo._hacer(clip,actor.vivo.GOLPE)

func _derrota(e: Node3D) -> void:
	hud.chat.sistema("Has derrotado a %s." % e.datos.nombre)
	historia._seg_objetivo.text = "◆  %s   1 / 3" % historia._misiones[4].objetivo
	hud.poner_exp(83,100)

func _secuencia(f: int) -> void:
	match f:
		9: _animar("Ataque1")
		18: _golpe(0,249,true)
		28: _animar("Ataque2")
		38: _golpe(0,118)
		44:
			_animar("Tajo_giratorio")
			hud.poner_mana(398,500)
		49:
			_golpe(0,120)
			_golpe(1,58)
		54:
			_golpe(0,252,true)
			_golpe(1,58)
		59:
			_golpe(0,239,true)
			_golpe(1,60)
			_golpe(2,63)
		82: hud.poner_vida(1684,2400)
		101:
			_animar("Torbellino")
			hud.poner_mana(345,500)
		166: hud.poner_vida(1553,2400)
		187:
			_animar("Partidor")
			hud.poner_mana(298,500)
		201: _golpe(0,286,true)
	if f>=109 and f<=151 and (f-109)%7==0:
		var j := (f-109)/7
		_golpe(0,[115,116,117,118,114,118,120][j])
		_golpe(1,[91,92,94,92,93,91,92][j])
		_golpe(2,[72,68,69,71,67,69,71][j])
	for r in [[0,44,99],[2,101,142],[3,187,80]]:
		if f >= r[1]: hud._relojes[r[0]].poner(maxf(0,(r[1]+r[2]-f)/30.0),r[2]/30.0)
