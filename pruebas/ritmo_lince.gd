extends Node3D
## Prueba de las cuatro monturas y la variante de regalo a tres frecuencias, en diagonal y contra una pared.
const Actor=preload("res://juego3d/jugador/jugador3d.tscn")
const Sendero=preload("res://prototipos/lince/sendero.gd")
func _ready():
	if get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name="PruebaLocal"
	add_child(Sendero.new())
	var cam:=Camera3D.new()
	add_child(cam)
	var pared:=StaticBody3D.new()
	var caja:=BoxShape3D.new()
	caja.size=Vector3(18,5,1)
	var col:=CollisionShape3D.new()
	col.shape=caja
	pared.add_child(col)
	add_child(pared)
	var a=Actor.instantiate()
	add_child(a)
	a.poner_raza("gato_maine_coon")
	a.camara=cam
	a.vida=600
	await recorrido(a,pared,"lince",7.2)
	await recorrido(a,pared,"lobo",7.8)
	await recorrido(a,pared,"jabali",8.4)
	await recorrido(a,pared,"dragon_esmeralda",9.0)
	await recorrido(a,pared,"dragon_especial",9.0)
	print("RITMO OK")
	get_tree().quit()

func recorrido(a,pared:StaticBody3D,id:String,rapidez:float):
	var limite := rapidez * 2. + .8
	pared.position=Vector3(0,2,limite+.8)
	a.montar(id)
	for hz in [30,60,120]:
		Engine.physics_ticks_per_second=hz
		a.entrada=Vector2.ZERO
		a.colocar(Vector3.ZERO)
		for i in hz:await get_tree().physics_frame
		a.entrada=Vector2.DOWN
		for i in hz:await get_tree().physics_frame
		var z:float=a.position.z
		assert(abs(z-rapidez)<.001)
		var fase:float=a._montura.fase
		for i in hz:await get_tree().physics_frame
		assert(abs(wrapf(a._montura.fase-fase,-.5,.5))<.002)
		for i in hz:await get_tree().physics_frame
		print("contacto ",hz," ",a.position," ",a.is_on_wall()," movimiento ",a._montura.peso," v ",a.get_real_velocity())
		# El cilindro debe detenerse antes de penetrar, a menos de un paso de física.
		assert(a.is_on_wall() and a.position.z<=limite+.0001 and a.position.z>=limite-rapidez/hz-.0001)
		assert(a.get_real_velocity().length()<.001)
		assert(a._montura.peso<.001)
		a.entrada=Vector2(-1.,-1.)
		var inicio:Vector3=a.position
		for i in hz:await get_tree().physics_frame
		assert(abs(a.position.distance_to(inicio)-rapidez)<.001)
		print(id," ",hz," Hz  distancia axial ",z,"  diagonal ",a.position.distance_to(inicio),"  pared OK")
	Engine.physics_ticks_per_second=60
	a.desmontar()
	a.entrada=Vector2.UP
	for i in 18:await get_tree().physics_frame
	assert(abs(a.velocity.z+3.)<.001)
	a.montar(id)
	for i in 12:await get_tree().physics_frame
	assert(abs(a.velocity.z+rapidez)<.001)
	a.desmontar()
