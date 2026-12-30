extends "res://juego3d/mundo/portico.gd"
## Sector de los gatos. Se añade después del puente original y sin cuerpos físicos.
func montar(ciudad:Node3D)->ShaderMaterial:
	rng.seed=26583
	torres(true)
	zocalo(425.5,469.0)
	instalar(ciudad,"CimientoNorte",Vector3(143,15,447),88.0)
	torres(false)
	zocalo(469.0,495.05)
	zocalo(503.95,522.0)
	instalar(ciudad,"CimientoOeste",Vector3(143,15,495),87.0)
	rng.seed=26584
	puente()
	instalar(ciudad,"VigasOeste",Vector3(139.5,15,499.5),85.0)
	rng.seed=26585
	portal()
	instalar(ciudad,"PortalLunar",Vector3(145.6,20,499.5),90.0)
	rng.seed=26586
	jardin()
	riscos()
	esquinas()
	instalar(ciudad,"JardinDelPaso",Vector3(130,15,501),63.0)
	return material

# Los tallos arrancan en las dos repisas de roca por debajo del empedrado.
# Las puntas se vuelcan sobre el barranco y dejan el desembarco despejado.
func arbusto(p:Vector3,d:Vector3,radio:float,florido:bool)->void:
	var corteza:=Color("614034")
	var centro:=p+d*0.48+U*0.37
	nivel=0
	perfil(p,centro,0.117,0.086,corteza,ROBLE,7)
	for i in 10:
		var giro:=i*2.4
		var radial:=X*cos(giro)+Z*sin(giro)
		var r:=radio*azar(0.33,0.84)
		var q:=p+d+radial*r+U*azar(-0.45,0.46)
		var base:=centro.lerp(q,0.46)+U*0.28
		nivel=0
		perfil(centro,base,0.081,0.045,corteza,ROBLE)
		perfil(base,q,0.046,0.015,corteza,ROBLE)
		for j in 7:
			var ang:=j*2.4+i
			var t:=X*cos(ang)+Z*sin(ang)
			var punta:=q+t*azar(0.22,0.48)+U*azar(-0.27,0.38)
			nivel=0 if j%3==0 else 1
			perfil(q,punta,0.026,0.007,corteza,ROBLE,4)
			for l in 5:
				var a:=ang+l*2.4
				var e:=X*cos(a)+Z*sin(a)
				var color:=Color("245336").lerp(Color("81b438"),azar(0,0.96))
				nivel=0 if l<2 else (1 if l<4 else 2)
				var w:=azar(0.22,0.44)
				hoja(punta,(e+U*azar(-1.1,0.7))*w,U,0.39*w,color)
			if not florido or rng.randf()<0.23:continue
			for l in range(1+int(j%3==0)):
				var flor:=punta+U*0.046+t*0.109*l
				var rosa:=Color("ca4264").lerp(Color("ffbeba"),azar(0.0,1.0))
				nivel=1 if l==0 and j%2==0 else 2
				var normal:=(U-X*0.12-Z*0.89+t*0.45).normalized()
				var tangente:=normal.cross(X).normalized()
				var lateral:=normal.cross(tangente)
				for m in 5:
					var a:=TAU*m/5.0
					var e:=(tangente*cos(a)+lateral*sin(a))*0.121
					hoja(flor,e+normal*0.052,normal,0.048,rosa,FLOR)
				estrella(flor+normal*0.02,tangente,normal,0.038,MIEL)
	nivel=0

func jardin()->void:
	arbusto(Vector3(131.91,13.66,501.21),Vector3(-1.13,2.39,0.15),1.24,true)
	arbusto(Vector3(130.24,13.76,498.98),Vector3(-0.91,1.45,0.38),1.1,false)
	arbusto(Vector3(129.08,14.13,496.42),Vector3(-1.42,1.83,-0.19),1.29,true)
	arbusto(Vector3(132.34,12.98,504.6),Vector3(-0.89,2.66,0.95),1.12,false)

## Estratos sobre las caras verticales de las repisas junto al estribo.
## El borde superior permanece por debajo del paso. La roca se hunde en el canto.
func laja(a:Vector3,b:Vector3,abajo:float,frente:Vector3)->void:
	var cortes:=ceili(a.distance_to(b)*3)
	var filas:=ceili((a.y-abajo)*1.65)
	var capa:=Color("796564").lerp(Color("96816e"),azar(0.03,0.97))
	var tonos:=Color("4a713d").lerp(Color("9ab64e"),azar(0.15,0.76))
	var m:=PackedVector3Array()
	var colores:=PackedColorArray()
	for j in range(filas+1):
		var grieta:=j>1 and (j%4==2 or j==filas-1)
		for i in range(cortes+1):
			var u:=float(i)/cortes
			var t:=j/float(filas)
			var q:=a.lerp(b,u)
			var fase:=1.36*q.x+1.7*q.z
			var ola:=0.37*sin(fase+1.7*t)+0.27*cos(7*t-0.7*fase)
			var espesor:=0.16+0.087*sin(fase*0.9-t*1.31)+azar(-0.024,0.07)
			if grieta:espesor*=0.49
			if i==0 or i==cortes:espesor=-0.044
			if j==0:espesor=0.022
			var h:=lerpf(a.y+0.008,abajo-0.27,t)
			var desplazamiento:=(b-a).normalized()*azar(-0.072,0.072)
			q.y=h+(0.094*ola if j==0 else ola*0.225+azar(-0.066,0.037))
			if j==0:q.y=h
			m.append(q+frente*espesor+desplazamiento)
			var tinte:=capa.darkened(0.16*t+0.135*ola+(0.23 if grieta else 0.0))
			if j==0 or (j<4 and ola>0.07+0.08*j):tinte=tinte.lerp(tonos,0.72)
			colores.append(tinte)
			if i==0 or j==0:continue
			var k:=m.size()-1
			var h0:=k-cortes-2
			var nor:=(m[k-1]-m[h0]).cross(m[h0+1]-m[h0]).normalized()
			if nor.dot(frente)<0:nor=-nor
			var ini:=v.size()
			for l in [h0,h0+1,k,k-1]:punto(m[l],nor,colores[l],PIEDRA)
			tri(ini,ini+1,ini+2)
			tri(ini,ini+2,ini+3)
	hiedra((a+b)*0.5-U*0.06+frente*0.13,frente,azar(1.68,2.71),azar(1.58,2.44),false)

func riscos()->void:
	nivel=0
	laja(Vector3(126,14,495),Vector3(126,14,498),9.9,-X)
	laja(Vector3(126,14,498),Vector3(129,14,498),10.9,Z)
	laja(Vector3(126,11,498),Vector3(126,11,501),2.8,-X)
	laja(Vector3(126,11,501),Vector3(129,11,501),2.8,Z)
	laja(Vector3(129,14,498),Vector3(129,14,501),10.9,-X)
	laja(Vector3(129,14,501),Vector3(132,14,501),10.9,Z)
	laja(Vector3(129,11,501),Vector3(129,11,504),2.8,-X)
	laja(Vector3(129,11,504),Vector3(132,11,504),2.8,Z)
	laja(Vector3(132,13,504),Vector3(132,13,510),2.8,-X)
	laja(Vector3(132,13,510),Vector3(135,13,510),2.8,Z)

func roca(p:Vector3,tam:Vector3)->void:
	var previo:=nivel
	var base:=v.size()
	var tono:=Color("69585a").lerp(Color("a38370"),azar(0.15,0.83))
	var giro:=azar(0,TAU)
	var sesgo:=X*azar(-0.32,0.28)+Z*azar(-0.18,0.24)
	var musgo:=Color("657836").lerp(Color("83a146"),azar(0,1))
	nivel=0
	for j in 6:
		var h:float=[-1.0,-0.65,-0.312,-0.16,0.0,0.095][j]
		var r:float=[0.79,0.91,0.86,0.973,0.833,0.43][j]
		for i in 10:
			var a:=TAU*i/10+giro
			var eje:=X*cos(a)+Z*sin(a)
			var punto_local:=eje*r*(1+0.17*sin(a*4.0+giro))+sesgo*(1.0+h)+U*(h+0.073*cos(a*2)+azar(-0.061,0.08))
			var dir:=(eje+U*(0.92 if j==4 else (2.32 if j>4 else 0.2))).normalized()
			var tinte:=tono.lerp(musgo,0.76 if j>3 else 0.12).darkened(azar(0.02,0.19)+(0.21 if j==2 else 0.0))
			punto(p+punto_local*tam,dir,tinte,PIEDRA)
	for j in 5:
		for i in 10:
			var a:=base+10*j+i
			var b:=base+10*j+((i+1)%10)
			tri(a,b,a+10)
			tri(a+10,b,b+10)
	for i in range(1,9):tri(base+50,base+50+i,base+51+i)
	nivel=1
	for i in 12:
		var q:=v[base+40+(i%10)]
		var a:=TAU*i/10+giro
		for j in 4:
			var e:=X*cos(a+1.28*j)+Z*sin(a+1.28*j)
			hoja(q,e*azar(0.12,0.28)+U*azar(0.12,0.24),U,azar(0.022,0.067),musgo.lightened(azar(0.0,0.23)))
	nivel=previo

func esquinas()->void:
	# Las piezas en la esquina tapan el encuentro entre dos paños.
	for p in [Vector3(126,14,495.25),Vector3(126.02,13.94,497.96),Vector3(129,13.98,498),Vector3(129.04,13.96,500.97),Vector3(131.71,13.93,501.04),Vector3(126.11,10.91,500.89),Vector3(129.05,10.87,503.97),Vector3(132.08,12.95,504.26),Vector3(132.1,12.97,509.92)]:
		roca(p,Vector3(0.55,1.5,0.51))
		roca(p+Vector3(-0.08,-1.19,0.14),Vector3(0.64,1.45,0.73))
