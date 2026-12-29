extends Node3D
## Monta y desmonta con las dos variantes del jinete y comprueba cada huella.
const Selector:=preload("res://prototipos/monturas_maine.gd")
const Actor:=preload("res://juego3d/jugador/jugador3d.tscn")
const Progreso:=preload("res://juego3d/progresion/progresion.gd")
const Pista:=preload("res://prototipos/lince/sendero.gd")
const IDS:=["jabali","dragon_esmeralda","dragon_especial"]
var cam:=Camera3D.new()

func _ready():
	if get_node_or_null("/root/Sonido"):get_node("/root/Sonido").name="PruebaLocal"
	add_child(Pista.new())
	add_child(cam)
	for id in IDS:
		for sexo in ["macho","hembra"]:
			await boton(id,sexo)
		if id!="dragon_especial":
			for hz in [30,60,120]: contacto(id,hz)
	print("MONTURAS Y APOYOS OK")
	get_tree().quit()

func esperar(n:int):
	for k in n:await get_tree().process_frame

func boton(id:String,sexo:String):
	var a=Actor.instantiate()
	add_child(a)
	a.camara=cam
	a.vida=600
	a.poner_raza("gato_maine_coon",sexo)
	a.colocar(Vector3.ZERO)
	await esperar(12)
	var modelo=a.vivo
	var d:=Selector.Montura.datos(id)
	var especial:bool=d.get("especial",false)
	var nivel:int=d.nivel
	var p=Progreso.nueva(a.raza,{"nivel":maxi(nivel-1,1)})
	if especial:
		assert(nivel==1 and not p.crear_montura(id))
		p=Progreso.nueva(a.raza,{"nivel":1,"monturas":[id],"montura":id})
	else:
		for mat in d.receta:p.recibir_cosa(mat,d.receta[mat])
		var creada:bool=p.crear_montura(id)
		assert(creada)
		p.elegir_montura(id)
		a.progreso=p
		a.alternar_montura()
		assert(a.montura=="")
		p.nivel=nivel
	a.progreso=Progreso.nueva(a.raza,p.a_diccionario())
	var base:float=a.VELOCIDAD*a._mult_velocidad()
	a.alternar_montura()
	assert(a._montura.get_script()==Selector.MODELOS[Selector.Montura.modelo(id)])
	var m=a._montura
	await esperar(45)
	assert(a.vivo==modelo and modelo.montado)
	var pie_max:=0.
	var subio:=false
	var planeo:=false
	for i in 252:
		a.entrada=Vector2.DOWN*(.333+.667*smoothstep(24.,70.,i))*(1.-smoothstep(199.,232.,i))
		if d.vuela:
			if i==84:a._pedir_salto=true
			a.salto_tactil=i>=84 and i<109
		await get_tree().process_frame
		if i==76:assert(absf(a.velocity.z-base*d.velocidad)<.002)
		if a.volando and m.aleteo>.9:subio=true
		if a.volando and m.aleteo<.04 and i>125:planeo=true
		pie_max=maxf(pie_max,maxf(m.estribos.I,m.estribos.D))
		for pata in m.control_patas.values():assert(pata[1]<.001)
	print(id," ",sexo," nivel ",nivel," · distancia máxima a estribo ",pie_max," · subida ",subio," · planeo ",planeo)
	assert(pie_max<.004 and a.is_on_floor() and not a.volando)
	assert(subio==d.vuela and planeo==d.vuela)
	a.alternar_montura()
	await esperar(23)
	assert(a.vivo==modelo and not modelo.montado and a._montura==null)
	a.queue_free()
	await esperar(1)

func contacto(id:String,hz:int):
	var m=Selector.MODELOS[id].new()
	add_child(m)
	m.aislado=true
	m.automatico=false
	m.cargar(id)
	var dt:=1./hz
	var anteriores:={}
	var err:={}
	var cuenta:={}
	var v:=9. if id=="dragon_esmeralda" else 8.4
	for pata in m.patas:
		err[pata[10]]=0.
		cuenta[pata[10]]=0
	for i in range(hz*8):
		var t:=float(i)*dt
		var u:=smoothstep(.78,1.48,t)*(1.-smoothstep(2.23,3.07,t))+smoothstep(3.69,4.01,t)*(1.-smoothstep(5.68,6.05,t))
		var vel:=lerpf(v/3.,v,u)
		m.position.z+=vel*dt
		m.avanzar(vel,dt)
		for p in m.patas:
			var clave:String=p[10]
			if not m.huellas_fijas.has(clave):
				anteriores.erase(clave)
				continue
			var punto:Vector3=p[3].to_global(Vector3(0,-.154,.09))
			assert(absf(punto.y)<.0001)
			if anteriores.has(clave):
				err[clave]=maxf(err[clave],punto.distance_to(anteriores[clave]))
				cuenta[clave]+=1
			anteriores[clave]=punto
	for k in cuenta:assert(cuenta[k]>hz and err[k]<.0001)
	print(id," ",hz," Hz · pares de apoyo ",cuenta," · desplazamiento máximo por cuadro ",err)
	m.free()
