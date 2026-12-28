extends Node3D
## Prueba de recorrido en línea recta con el controlador de Feral Wars.
const Actor = preload("res://juego3d/jugador/jugador3d.tscn")
const Monturas = preload("res://juego3d/jugador/montura.gd")
const Sendero = preload("res://prototipos/lince/sendero.gd")
const METAS = {"":1.0, "lince":2.4, "lobo":2.6, "jabali":2.8, "dragon_esmeralda":3.0, "dragon_especial":3.0}

func _ready():
	if get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name="PruebaLocal"
	add_child(Sendero.new())
	var a=Actor.instantiate()
	add_child(a)
	var cam=Camera3D.new()
	add_child(cam)
	a.camara=cam
	a.poner_raza("gato_maine_coon")
	a.vida=600
	var base:=0.
	var original:=OS.has_environment("CONTROL_BASE")
	for id in METAS:
		a.entrada=Vector2.ZERO
		a.colocar(Vector3.ZERO)
		if id=="": a.desmontar()
		else: a.montar(id)
		for i in 22: await get_tree().physics_frame
		assert(a.montura==id)
		assert(a.is_on_floor())
		if id in ["lince","lobo"] and not original:
			assert(a._montura.has_method("avanzar"))
			assert(a._montura.jinete==a and a._montura.id==id)
			assert(a._montura.nodos.size()==(44 if id=="lobo" else 41))
		var inicio:Vector3=a.position
		a.entrada=Vector2.DOWN
		var fps:=Engine.physics_ticks_per_second
		for i in fps*3:
			await get_tree().physics_frame
		var avance:float=a.position.z-inicio.z
		var velocidad:=avance/3.
		if id=="":base=velocidad
		print("Prueba ",id if id!="" else "a pie","  velocidad ",snappedf(velocidad,.001),"  distancia ",snappedf(avance,.001),"  factor ",snappedf(velocidad/base,.001))
		assert(abs(velocidad-(Monturas.velocidad(id) if id!="" else 1.)*a.VELOCIDAD)<.002)
		if not original:assert(abs(velocidad/base-METAS[id])<.001)
		a.entrada=Vector2.ZERO
		await get_tree().physics_frame
		assert(a.velocity.length()<.05)
	a.desmontar()
	a.entrada=Vector2.DOWN
	for i in 10:await get_tree().physics_frame
	assert(abs(a.velocity.z-base)<.002)
	print("VELOCIDADES OK")
	get_tree().quit()
