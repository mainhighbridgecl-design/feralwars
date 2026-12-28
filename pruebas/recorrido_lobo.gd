extends Node3D
## Demostración local a 60 fps con el control de montura del juego.
## La partida es temporal, sin conexión ni guardado de datos.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Progreso := preload("res://juego3d/progresion/progresion.gd")
const Sendero := preload("res://prototipos/lince/sendero.gd")
const Polvo := preload("res://prototipos/lince/huellas.gd")
const SUBIR := 87
const BAJAR := 539
const TOTAL := 644
var jinete = Actor.instantiate()
var cam := Camera3D.new()
var marcha := Camera3D.new()
var polvo := Polvo.new()

func _ready():
	if DisplayServer.get_name() == "headless" and get_node_or_null("/root/Sonido"):
		get_node("/root/Sonido").name = "PruebaLocal"
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	get_viewport().msaa_3d = Viewport.MSAA_2X
	add_child(Sendero.new())
	add_child(polvo)
	add_child(cam)
	cam.fov = 34.
	cam.far = 55.
	add_child(marcha)
	cam.make_current()
	add_child(jinete)
	jinete.poner_raza("gato_maine_coon")
	jinete.camara = marcha
	jinete.vida = 600
	jinete.progreso = Progreso.nueva(jinete.raza, {"nivel":15, "monturas":["lobo"], "montura":"lobo"})
	var base:float = jinete.VELOCIDAD * jinete._mult_velocidad()
	print("Recorrido, velocidad del personaje ", base, " nivel ", jinete.progreso.nivel)
	jinete.colocar(Vector3.ZERO)
	jinete.entrada = Vector2.DOWN
	_encuadrar(0.)
	for i in 24: await get_tree().process_frame
	var original = jinete.vivo
	for i in TOTAL:
		var t := i / 60.
		if i == SUBIR or i == BAJAR:
			jinete.alternar_montura()
			assert(jinete.montura == ("lobo" if i == SUBIR else ""))
			assert(jinete.vivo == original)
			if i == SUBIR:
				assert(jinete._montura.has_method("avanzar"))
				jinete._montura._rng.seed = 7896
		var entrada := 1. - smoothstep(.72,1.18,t)
		entrada += smoothstep(3.95,4.56,t) * (1. - smoothstep(7.86,8.49,t))
		entrada += smoothstep(9.39,9.79,t)
		jinete.entrada = Vector2.DOWN * entrada
		if jinete._montura != null:
			polvo.avanzar(jinete._montura,1./60.)
		_encuadrar(t)
		if i % 30 == 0:
			print(i, " ", jinete.montura, " z ", snappedf(jinete.position.z,.01), " v ", snappedf(jinete.velocity.z,.01), " ", jinete.vivo._clip)
		if i == 174: assert(jinete._montura.aullido > .95)
		if i == 375: assert(absf(jinete.velocity.z - 2.6 * base) < .002)
		await get_tree().process_frame
	assert(absf(jinete.velocity.z - base)<.002 and not jinete.vivo.montado)
	print("RECORRIDO OK ", TOTAL)
	get_tree().quit()

func _encuadrar(t:float):
	var p := smoothstep(.84,1.66,t) * (1. - smoothstep(9.09,9.79,t))
	var cerca := smoothstep(1.57,2.58,t) * (1. - smoothstep(3.34,4.67,t))
	var giro := -36. - 22.*smoothstep(.38,3.28,t) - 33.*smoothstep(4.,5.5,t)
	giro -= 47.*smoothstep(6.51,8.53,t) + 19.*smoothstep(8.65,10.86,t)
	var a := deg_to_rad(giro)
	var e := deg_to_rad(8. + 4.*(1.-p) + 10.*smoothstep(7.22,10.18,t))
	var distancia := lerpf(5.71,7.65,p) - .37*cerca
	var objetivo:Vector3 = jinete.position + Vector3(0.,lerpf(1.105,1.58,p),.13+.27*cerca)
	cam.position = objetivo + distancia * Vector3(cos(e)*sin(a),sin(e),cos(e)*cos(a))
	cam.look_at(objetivo)
