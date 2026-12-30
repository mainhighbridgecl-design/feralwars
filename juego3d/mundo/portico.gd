extends "res://juego3d/mundo/puente_oeste.gd"
const CERAMICA:=Color("204062")
const CAOBA:=Color("682f39")
const MIEL:=Color("f5be65")

func estrella(p:Vector3,t:Vector3,f:Vector3,r:float,tono:Color)->void:
	var k:=v.size()
	punto(p+f*0.047,f,Color("fff5cb"),METAL)
	for j in 8:
		var a:=TAU*j/8
		var disco:=t*cos(a)*0.87+U*sin(a)
		punto(p+disco*r*(0.28 if j%2 else 1.0),(f+disco*0.5).normalized(),tono,METAL)
	for j in 8:tri(k,k+1+j,k+1+(j+1)%8)

# Marco de medio punto en torno al hueco de cada linterna original.
func ventana(centro:Vector3,f:Vector3,radio:float,h:float,tendida:bool)->void:
	var t:=U.cross(f)
	var centro_arco:=centro+U*(h*0.62+0.29)+f*(radio+0.345)
	var pie:=centro_arco-U*0.93
	var piedra_clara:=Color("d4b390")
	var fondo:=Color("372742")
	nivel=0
	liston(pie,centro_arco,0.93,0.225,f,fondo)
	liston(pie+U*0.071+f*0.124,centro_arco+f*0.124,0.606,0.021,f,Color("ffcc73"),VIDRIO)
	for i in 14:
		var a:=PI*i/14
		var b:=PI*(i+1)/14
		var d:=t*cos(a)+U*sin(a)
		var e:=t*cos(b)+U*sin(b)
		var k:=v.size()
		var q:=centro_arco+f*0.135
		for punto_ventana in [q,q+0.303*d,q+0.303*e]:punto(punto_ventana,f,Color("ffcc73"),VIDRIO)
		tri(k,k+1,k+2)
		liston(centro_arco+d*0.41,centro_arco+e*0.41,0.252,0.25,f,fondo)
		if i%2==0:
			var izq:=t*cos(b-0.236)+U*sin(b-0.236)
			var der:=t*cos(b+0.236)+U*sin(b+0.236)
			var s:=0.619 if i==6 else 0.558
			liston(centro_arco+izq*s-f*0.18,centro_arco+der*s-f*0.18,0.278 if i==6 else 0.202,0.688,f,piedra_clara.darkened(0.024*(i%3)),PIEDRA)
		nivel=1
		perfil(q+0.336*d,q+0.336*e,0.038,0.038,MIEL,METAL,5)
		nivel=0
	for lado in [-1.0,1.0]:
		for j in 3:
			var q:Vector3=pie+t*0.54*lado+U*(0.32*j+0.152)+f*0.15
			piedra(q,f,0.238,0.298,piedra_clara.darkened(0.09*j),0.021)
			liston(q-U*0.154-f*0.388,q+U*0.154-f*0.388,0.24,0.6,f,Color("977862"),PIEDRA)
		var borde:Vector3=t*0.336*lado+f*0.135
		liston(pie+borde,centro_arco+borde,0.056,0.076,f,MIEL,METAL)
		var remate:Vector3=centro_arco+t*lado*0.53+f*0.036
		liston(remate-t*0.152,remate+t*0.152,0.077,0.48,f,CAOBA)
	liston(pie-t*0.814-f*0.056,pie+t*0.814-f*0.056,0.154,0.821,f,CAOBA)
	liston(pie-t*0.76+f*0.365,pie+t*0.76+f*0.365,0.034,0.033,f,MIEL,METAL)
	nivel=1
	liston(pie+f*0.168,centro_arco+U*0.31+f*0.168,0.052,0.058,f,fondo)
	for offset in [0.416,0.92]:
		var q:Vector3=pie+U*offset+f*0.16
		liston(q-t*0.335,q+t*0.335,0.047,0.05,f,fondo)
		estrella(q+f*0.041,t,f,0.092,MIEL)
	if tendida:hiedra(pie+f*0.338-U*0.04,f,1.45,azar(1.18,2.17),true)
	nivel=0

func torres(norte:bool)->void:
	var diagonal:=sqrt(0.5)
	for datos in Perfil.TORRES:
		if (datos.y<469)!=norte:continue
		var centro:=Vector3(datos.x,15,datos.y)
		var h:=9.0 if datos.z<3.6 else (10.5 if datos.z<4.1 else 11.0)
		for s in [-1,1]:
			var f:Vector3=(-X+Z*s)*diagonal
			ventana(centro,f,datos.z,h,datos.z<4.1)
		if datos.z>4.1:continue
		# Las plantas trepan desde la hilada ocre del torreón.
		var a:float=0.178 if datos.y<=499.5 else -0.176
		var frente:=Vector3(-cos(a),0,sin(a))
		var y:=4.0 if datos.z<3.6 else 4.64
		var jardin:Vector3=centro+U*y+frente*(datos.z+0.18)
		hiedra(jardin,frente,1.92,azar(1.22,1.97),true)
		hiedra(jardin+U.cross(frente)*0.92-U*0.07-frente*0.139,frente,0.64,0.88,false)

func alero(q:Vector3,ancho:float)->void:
	# Cornisa de teja esmaltada. El filete de latón sube con las puntas.
	for lado in [-1,1]:
		var t:Vector3=Z*lado
		var previo:=q
		for j in range(1,17):
			var u:=j/16.0
			var curva:=pow(u,5.0)
			var b:=q+t*ancho*u+U*0.39*curva-X*0.18*curva
			var a:=previo
			nivel=0
			liston(a-U*0.119,b-U*0.119,0.225,0.22,-X,VERDE)
			liston(a+U*0.026,b+U*0.026,0.119,0.28,-X,CERAMICA)
			nivel=1
			perfil(a-X*0.124-U*0.176,b-X*0.124-U*0.176,0.028,0.028,MIEL)
			nivel=2
			perfil(a-X*0.122-U*0.034,b-X*0.122-U*0.034,0.017,0.017,Color("83caa7"))
			previo=b
		nivel=0
		var punta:=previo+t*0.176+U*0.244
		perfil(previo-t*0.075-U*0.182,punta,0.164,0.044,LATON)
		perfil(punta,punta+U*0.106,0.045,0.004,LUZ)
		nivel=1
		for i in 2:
			var b:=previo-t*(0.11+i*0.246)-U*0.22
			var d:=b-U*(0.67-i*0.217)
			perfil(b,d,0.016,0.016,MIEL)
			estrella(d,t,-X,0.14 if i==0 else 0.104,LUZ)
		nivel=0

func portal()->void:
	var eje:=Vector3(145.6,15,499.5)
	alero(eje-X*2.371+U*6.26,5.076)
	alero(eje-X*2.123+U*9.4,3.309)
	var galeria:=eje-X*1.47+U*8.55
	for j in range(-3,4):
		var q:=galeria+Z*j*0.57
		nivel=1
		for h in [-0.4,0.35]:
			var s:Vector3=q+U*h
			liston(s-Z*0.259,s+Z*0.259,0.05,0.062,-X,NOGAL)
		nivel=2
		estrella(q-X*0.04,Z,-X,0.122,CAOBA)
		for s in [-1,1]:
			var b:Vector3=q+Z*0.239*s
			liston(b-U*0.56,b+U*0.56,0.041,0.052,-X,LATON,METAL)
	nivel=0
	var viga:=eje+U*4.122-X*1.792
	# Dos arcos rebajados encuadran el paso. No hay piezas bajas en el eje.
	for lado in [-1.0,1.0]:
		var t:Vector3=Z*lado
		var a:=viga
		for i in range(1,17):
			var u:=i/16.0
			var b:=viga-U*0.97*(1.0-sqrt(1.0-u*u))+t*(2.612*u)
			nivel=0
			liston(a,b,0.255,0.394,-X,CAOBA)
			liston(a+X*3.32,b+X*3.32,0.191,0.233,-X,NOGAL)
			nivel=1
			perfil(a-X*0.204,b-X*0.204,0.042,0.042,MIEL)
			perfil(a-X*0.168-U*0.12,b-X*0.168-U*0.12,0.027,0.027,VERDE)
			nivel=0
			cara(a,b,viga+t*2.612*u+U*0.11,viga+t*2.612*(u-0.0625)+U*0.11,-X,NOGAL,ROBLE)
			a=b
		var p:=viga+t*2.58-U*0.935
		liston(p-t*0.128,p+t*0.267,0.163,0.401,-X,VERDE)
		liston(p-t*0.11+U*0.061,p+t*0.27+U*0.061,0.052,0.451,-X,LATON,METAL)
		var tabla:=eje-X*1.639+U*5.08
		liston(tabla+t*0.64,tabla+t*2.621,1.302,0.197,-X,Color("452545"))
		for h in [-0.578,0.573]:
			var q:Vector3=tabla-X*0.113+U*h
			liston(q+t*0.72,q+t*2.603,0.05,0.07,-X,LATON,METAL)
		nivel=1
		for i in 3:
			var q:=tabla-X*0.142+t*(1.341+i*0.446)
			estrella(q,t,-X,0.247 if i==1 else 0.115,LUZ)
		for j in 4:
			var pilar:=eje+t*(2.68+0.755*j)-X*1.981+U*5.868
			liston(pilar+X*0.449-U*0.366,pilar-X*0.283+U*0.121,0.147,0.186,t,NOGAL)
			estrella(pilar-X*0.315+U*0.12,t,-X,0.094,MIEL)
		nivel=0
	# El intradós del dintel lleva costillas transversales.
	for i in 7:
		var p:=eje+U*4.102+X*(i-3)*0.471
		liston(p-Z*2.592,p+Z*2.592,0.119,0.138,X,Color("6a3331"))
		for j in [-1.0,1.0]:
			var q:Vector3=p+Z*j*2.13
			liston(q,q+Z*j*0.494-U*0.369,0.124,0.149,X,NOGAL)
