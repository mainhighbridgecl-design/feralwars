extends "res://juego3d/mundo/desembocadura.gd"
## La línea del terreno recorre X creciente en el sur y Z creciente en el oeste.
## Cada bloque pertenece a un único trozo y se descarga con él.
const FARO:=preload("res://juego3d/mundo/fanal.gd")

static func montar(padre:Node3D,t:Vector2i)->void:
	if t.x==4 and t.y in [15,16,17,18]:new().occidente(padre,t.y)
	elif t==Vector2i(6,23):new().esquina(padre)
	elif t==Vector2i(6,24):
		new().salida_sur(padre)
		new().fondo(padre)
		new().cabo(padre)
		FARO.new().encender(padre)
	elif t.x in [7,8,9] and t.y==24:
		new().oriente(padre,t.x)
		if t.x<9:
			new().canal_alto(padre,t.x)
			new().ribera(padre,t.x)

func occidente(padre:Node3D,fila:int)->void:
	var traza:=[]
	rng.seed=28669+fila
	match fila:
		15:traza=[Vector3(98.43,9.66,359.6),Vector3(98.76,9.45,366),Vector3(98.44,9.76,370),Vector3(97.72,9.81,376),Vector3(98.03,10.02,380),Vector3(98.7,9.89,384.22)]
		16:traza=[Vector3(98.62,9.83,383.72),Vector3(98.36,9.62,389.78),Vector3(98.76,10.38,394.52),Vector3(97.81,10.46,397),Vector3(98.26,10.63,402),Vector3(98.53,9.64,408.21)]
		17:traza=[Vector3(98.49,9.59,407.71),Vector3(97.87,9.28,410),Vector3(98.61,8.71,415),Vector3(97.98,8.01,418.36),Vector3(97.94,7.28,420.61),Vector3(95.88,6.43,423.76),Vector3(95.63,6.31,427.52),Vector3(95.48,5.84,432.32)]
		18:traza=[Vector3(95.49,5.87,431.75),Vector3(95.37,5.37,434.46),Vector3(95.74,4.47,438.27)]
	pared(traza,1.51,1.27)
	repisas(traza,1.22,true)
	if fila==16:
		risco(Vector3(96.88,9.78,390.06),-X,3.64,2.73,5.32,0.95,true)
		risco(Vector3(95.45,6.51,390.86),-X,4.37,2.85,4.44,0.56)
		risco(Vector3(93.44,4.01,396.32),-X,2.86,2.86,1.82,0.43)
	if fila==17:
		risco(Vector3(96.58,7.68,412.94),-X,3.51,2.48,5.42,0.92,true)
		risco(Vector3(94.74,5.23,412.87),-X,2.48,2.05,3.04,0.67)
		risco(Vector3(93.14,3.53,411.98),-X,3.33,2.23,1.19,0.14)
	guardar(padre,"CornisaNorte"+str(fila),traza[traza.size()/2],false)

# Base de sillería desde la cota de las torres hasta la roca.
func pedestal(x:float,r:float,alto:float,giro:float,arco:float)->void:
	var centro:=Vector3(x,15.04,572.4)
	var nfilas:=roundi(alto/0.43)
	var piezas:=ceili(arco*r/1.32)
	var paso:=arco/piezas
	var ancho:=alto/nfilas
	for i in piezas:
		var a:=giro-arco*0.5+paso*(i+0.5)
		var f:=X*cos(a)+Z*sin(a)
		var t:=U.cross(f)
		var medio:=centro+f*(r-0.16)-U*(alto*0.5)
		var l:=t*r*tan(paso*0.5)
		liston(medio-l,medio+l,alto+0.09,0.22,f,PLOMO,PIEDRA)
	for j in nfilas:
		for i in range(piezas+(j%2)):
			var ini:=maxf(0,i-0.5*(j%2))
			var fin:=minf(piezas,i+1.0-0.5*(j%2))
			var a:=giro-arco*0.5+paso*(ini+fin)*0.5
			var f:=X*cos(a)+Z*sin(a)
			var radio:=r+0.036*j+(0.094 if j==1 or j==nfilas-1 else 0.0)
			var p:=centro+f*radio-U*ancho*(j+0.5)
			piedra(p,f,2*radio*tan(paso*(fin-ini)*0.5)-0.015,ancho-0.012,granito().darkened(0.09+0.14*j/nfilas))
	for i in 5:
		var a:=giro+arco*(i*0.194-0.36)
		var d:=X*cos(a)+Z*sin(a)
		hiedra(centro+d*(r+0.065)+U*0.09,d,azar(0.59,1.38),azar(1.39,3.51),i%2==1)

func esquina(padre:Node3D)->void:
	rng.seed=28520
	pedestal(145.6,5.38,2.59,PI*0.75,PI*1.47)
	for i in 12:
		var a:=0.18+i*0.38
		var d:=X*cos(a)+Z*sin(a)
		var p:=Vector3(145.6,12.78+azar(-0.21,0.53),572.4)+5.12*d
		risco(p,d,2.04,1.61,5.8,0.88,i%2==1)
		risco(p-U*4.43+d*0.23,d,2.27,2.36,6.56,0.41)
	hiladas(Vector3(149.72,15,574.39),Vector3(169.32,15,574.39),Z)
	var traza:=[Vector3(151.5,14.76,575.91),Vector3(153.8,14.62,576.08),Vector3(158.4,14.63,576.28),Vector3(162.37,14.39,576.03)]
	pared(traza,1.44,1.7)
	repisas(traza,1.14,true)
	guardar(padre,"CornisaTorre",Vector3(151,10,574),false)

func cabo(padre:Node3D)->void:
	rng.seed=28755
	var t:=[Vector3(153.6,13.48,577.71),Vector3(155.96,13.19,579.5),Vector3(157.46,11.45,582.68),Vector3(159.86,11.86,582.94),Vector3(162.37,12.54,581.46),Vector3(163.12,12.23,579.05)]
	pared(t,1.92,2.7)
	repisas(t,1.18,true)
	var centro:=Vector3(157.35,9.26,585.56)
	for j in 9:
		var a:=TAU*j/9
		var dir:=Z*cos(a)+X*sin(a)
		var p:=centro+dir*1.96
		risco(p+U*azar(-0.68,0.36),dir,1.79,1.46,4.17,0.94,true)
		risco(p-U*3.17+dir*0.64,dir,2.14,1.67,3.89,0.56)
		if j%2==0:risco(p+dir*2.96-U*5.13,dir,1.87,1.49,2.49,0.49)
	risco(centro+U*0.18,Z,2.5,2.53,6.96,0.68)
	for i in 5:
		risco(Vector3(161.91,11.92-1.49*i,580.3+1.05*i),Z,1.38,1.12,3.51,0.87,i%2==1)
	guardar(padre,"CornisaFanal",centro,false)

func oriente(padre:Node3D,columna:int)->void:
	rng.seed=28232+columna
	var traza:=[]
	if columna==7:
		hiladas(Vector3(169.01,15,574.39),Vector3(192.43,15,574.39),Z)
		pedestal(179.0,4.22,2.17,PI*0.5,PI*0.94)
		traza=[Vector3(170.32,11.69,580.43),Vector3(171.06,11.83,584.13),Vector3(173.57,11.86,585.17),Vector3(177.24,11.68,585.48),Vector3(180.96,11.92,585.16),Vector3(185.32,11.9,585.23),Vector3(189.62,11.73,585.55),Vector3(192.62,11.6,585.12)]
		for p in [Vector3(171.24,12.96,578.58),Vector3(172.42,12.73,580.11),Vector3(172.34,11.9,582.43)]:
			risco(p,Z,1.74,1.27,4.17,0.82,true)
	elif columna==8:
		hiladas(Vector3(192.32,15,574.39),Vector3(206.51,15,574.39),Z)
		pedestal(210.4,3.81,1.7,PI*0.5,PI*0.93)
		traza=[Vector3(191.56,11.61,585.26),Vector3(195.31,11.76,585.14),Vector3(197.63,11.32,585.33),Vector3(198.21,10.79,588.32),Vector3(201.91,10.74,588.55),Vector3(204.05,10.87,589.66),Vector3(206.73,10.38,591.17),Vector3(207.45,9.79,594.38),Vector3(211.21,9.86,594.41),Vector3(216.44,10.63,594.31)]
	else:
		traza=[Vector3(215.73,10.66,594.38),Vector3(219.17,10.11,594.79),Vector3(219.28,9.78,597.27),Vector3(224.83,10.25,597.14),Vector3(225.84,9.87,600.13),Vector3(231.0,9.46,600.11)]
	pared(traza,1.68,1.47)
	repisas(traza,1.27,true)
	if columna<9:
		var inicio:=168.0 if columna==7 else 192.0
		var fin:=192.0 if columna==7 else 207.0
		var muro:=[Vector3(inicio,14.43,575.96),Vector3((inicio+fin)*0.5,14.65,576.11),Vector3(fin,14.46,576.06)]
		pared(muro,0.68,1.57)
		for j in ceili((fin-inicio)*0.5):
			var p:=Vector3(inicio+j*2.,azar(13.84,14.4),576.19)
			risco(p,Z,azar(1.03,1.45),azar(0.54,0.92),2.65,0.91,j%2==1)
	guardar(padre,"CornisaJardin"+str(columna),traza[traza.size()/2],false)
