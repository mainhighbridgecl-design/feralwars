extends Node3D
## Pruebas del flujo real de selección y de la lectura del estado de un jugador remoto.
## Sólo usan datos efímeros y mensajes simulados, sin modificar partidas.
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const Progreso := preload("res://juego3d/progresion/progresion.gd")
const Sendero := preload("res://prototipos/lince/sendero.gd")
const Montura := preload("res://juego3d/jugador/montura.gd")
const Selector := preload("res://prototipos/monturas_maine.gd")
const RAZA := "gato_maine_coon"
var cambios: Array[String] = []

func _ready():
	if get_node_or_null("/root/Sonido"): get_node("/root/Sonido").name = "PruebaLocal"
	add_child(Sendero.new())
	var cam := Camera3D.new()
	add_child(cam)
	cam.position = Vector3(-5., 2.5, 4.)
	cam.look_at(Vector3.UP)
	var a = Actor.instantiate()
	add_child(a)
	a.camara = Camera3D.new()
	add_child(a.camara)
	cam.make_current()
	a.poner_raza(RAZA)
	a.vida = 600
	a.colocar(Vector3.ZERO)
	var original = a.vivo
	a.montura_cambiada.connect(func(id): cambios.append(id))
	var p := Progreso.nueva(RAZA, {"nivel":14, "monturas":["lince"], "montura":"lince"})
	a.progreso = p
	await esperar(15)
	assert(not p.crear_montura("lobo"))
	assert(p.recibir_cosa("mon_pluma_buho",4) == 4)
	assert(p.recibir_cosa("mon_cresta_gallo",6) == 6)
	var creada := p.crear_montura("lobo")
	assert(creada and not p.crear_montura("lobo"))
	assert(p.cuantos("mon_pluma_buho") == 0 and p.cuantos("mon_cresta_gallo") == 0)
	p.elegir_montura("lobo")
	a.alternar_montura()
	assert(a.montura == "" and cambios.is_empty())
	p.nivel = 15
	a.progreso = Progreso.nueva(RAZA, p.a_diccionario())
	assert(a.progreso.montura == "lobo")
	print("FORJA OK  Receta, requisito de nivel y persistencia de la selección")
	var base:float = a.VELOCIDAD * a._mult_velocidad()
	a.alternar_montura()
	assert(a._montura is Selector.Lobo)
	await verificar_alturas(a, true)
	assert(a.vivo == original and a.vivo.montado)
	await esperar(66)
	assert(a._montura.aullido > .94)
	a.entrada = Vector2.DOWN
	await esperar(43)
	assert(a._montura.aullido < .02 and a._montura.galope > .99)
	assert(absf(a.velocity.z - 2.6*base)<.001)
	print("NIVEL 15 OK  Pie ", base, "  Lobo ", a.velocity.z)
	a.entrada = Vector2.ZERO
	await esperar(32)
	a.alternar_montura()
	await verificar_alturas(a, false)
	assert(a.vivo == original and not a.vivo.montado and a._montura == null)
	assert(cambios == ["lobo",""])
	for id in ["lince","lobo","lince","lobo"]:
		a.progreso.elegir_montura(id)
		a.alternar_montura()
		await esperar(2)
		assert(a._montura.id == id)
		a.alternar_montura()
		await esperar(1)
	await esperar(25)
	assert(a.modelo.find_children("*","Node3D",true,false).filter(func(n):return n is Montura).is_empty())
	a.alternar_montura()
	await esperar(28)
	a.atacar()
	await esperar(24)
	a.alternar_montura()
	assert(a._montura == null and not a.vivo.montado)
	print("LOCAL OK  Botón, llamadas rápidas, ataque y bloqueo en combate")
	a.queue_free()
	await esperar(2)
	await probar_remoto(cam)
	print("MONTA MAINE OK")
	get_tree().quit()

func altura(a) -> float:
	var sk: Skeleton3D = a.vivo._esq
	return a.modelo.to_local(sk.to_global(sk.get_bone_global_pose(sk.find_bone("Cadera")).origin)).y

func verificar_alturas(a, sube:bool) -> void:
	var anterior := 0.
	var maximo := 0.
	for i in 24:
		await get_tree().process_frame
		var y := altura(a)
		if i > 0: maximo = maxf(maximo, absf(y - anterior))
		assert(y > .65 and y < 1.67)
		anterior = y
	assert(maximo < .14 and (anterior > 1.45 if sube else anterior < .82))
	print("CADERA OK  ", "subida" if sube else "bajada", " máximo desplazamiento vertical por cuadro ", maximo)

func probar_remoto(cam:Camera3D):
	var r := Remoto.new()
	var capa := Control.new()
	add_child(capa)
	add_child(r)
	var d := {"id":"otro","nombre":"Explorador","bando":"gatos","raza":RAZA,
		"mo":"lobo","vida":600,"vm":600,"m":true,"z":30.,"eq":{"arma":"normal"}}
	cam.position.z = 34.
	r.iniciar(d,"gatos",capa)
	await esperar(2)
	assert(r._montura is Selector.Lobo and r._rapidez < .001)
	var montura = r._montura
	for i in 25:
		d.z += .78
		r.actualizar(d)
		cam.position.z = d.z + 4.
		await esperar(6)
		assert(r._montura == montura)
		if i > 7:
			assert(r._montura.galope > .98 and r.vivo.montado)
			assert(r._montura.estribos.I < .004 and r._montura.estribos.D < .004)
	print("REMOTO OK  Estado a 10 Hz, velocidad filtrada ",r._rapidez)
	d.z += 42.
	r.actualizar(d)
	await esperar(3)
	assert(r._rapidez < .01 and r._montura.velocidad_anterior < .01)
	d.m = false
	d.eq = {}
	d.mo = "lince"
	r.actualizar(d)
	await esperar(25)
	assert(r._montura is Selector.Lince and not r._montura is Selector.Lobo)
	assert(r._montura.id == "lince" and r.vivo.montado)
	d.mo = "lobo"
	r.actualizar(d)
	await esperar(25)
	assert(r._montura is Selector.Lobo)
	d.mo = "inexistente"
	r.actualizar(d)
	await esperar(25)
	assert(r.montura == "" and not r.vivo.montado and r._montura == null)
	r.queue_free()
	await esperar(2)
	print("ESTADO OK  Teletransporte, equipo, Lince, Lobo y desmontaje")

func esperar(n:int):
	for i in n: await get_tree().process_frame
