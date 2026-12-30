extends "res://juego3d/mundo/saltos.gd"
## Estratos de la costa. Un fondo continuo y fragmentos de roca inclinados lo cubren.
const VERDE:=Color("7b9c47")
const SOMBRA:=Color("314640")
const PIZARRA:=Color("4b505c")
const CALIZA:=Color("afa18a")
const HIERBA:=Color("95bb4c")

func faceta(a:Vector3,b:Vector3,d:Vector3,e:Vector3,f:Vector3,tono:Color,verde:float,altura:=0.0)->void:
	var normal:=(b-a).cross(e-a).normalized()
	if normal.length_squared()<0.8:return
	if normal.dot(f)<0:normal=-normal
	var k:=v.size()
	punto(a,normal,tono.darkened(altura),PIEDRA,verde*0.77)
	punto(b,normal,tono.darkened(altura),PIEDRA,verde*0.77)
	punto(d,normal,tono,PIEDRA,verde)
	punto(e,normal,tono,PIEDRA,verde)
	tri(k,k+1,k+2)
	tri(k,k+2,k+3)

func pared(traza:Array,espesor:float,profundidad:=2.7)->void:
	nivel=0
	var filas:=[]
	var fase:=azar(0,6)
	for j in range(1,traza.size()):
		var p:Vector3=traza[j-1]
		var q:Vector3=traza[j]
		var tangente:=(q-p)*Vector3(1,0,1)
		var cant:=ceili(tangente.length()/0.87)
		var f:=tangente.cross(U).normalized()
		var f0:=f
		var f1:=f
		if j>1:
			var antes:Vector3=traza[j-2]
			f0=(f+(p-antes).cross(U).normalized()).normalized()
		if j<traza.size()-1:
			var despues:Vector3=traza[j+1]
			f1=(f+(despues-q).cross(U).normalized()).normalized()
		for i in range(0 if j==1 else 1,cant+1):
			var r:=float(i)/cant
			var a:=p.lerp(q,r)
			var afuera:=f0.lerp(f1,r).normalized()
			var b:=a.x*0.7+a.z*0.43
			var hilera:=PackedVector3Array()
			var h:=a.y-2.36
			var sesgo:=h*0.036*sin(b+fase)
			for k in 11:
				var u:float=[0.,0.21,0.26,0.54,0.57,0.71,0.86,0.95,0.994,1.,1.][k]
				var volumen:float=[0.92,0.76,0.48,0.55,0.77,0.68,0.92,0.72,0.35,0.07,-0.25][k]
				var labio:=a-U*((1.0-u)*(h+sesgo)+0.044*maxf(0,k-7))
				labio+=afuera*(volumen*espesor*(1.0+0.23*sin(b+u*8)+azar(-0.13,0.15)))
				if k==10:labio-=afuera*profundidad+U*0.18
				hilera.append(labio)
			filas.append(hilera)
			if filas.size()<2:continue
			var anterior:PackedVector3Array=filas[-2]
			for k in range(1,11):
				var tono:=PIZARRA.lerp(CALIZA,azar(0.09,0.41)+k*0.03)
				if k==4 or k==2:tono=tono.darkened(0.32)
				if k>=9:tono=tono.lerp(VERDE,0.57)
				faceta(anterior[k-1],hilera[k-1],hilera[k],anterior[k],afuera+U*smoothstep(6,10,k),tono,0.24+0.65*smoothstep(5,10,k),0.13)

# Peñascos de sección facetada. Las fracturas no coinciden en altura entre bloques.
func risco(p:Vector3,f:Vector3,w:float,d:float,h:float,verde:=0.8,flor:=false)->void:
	var previo:=nivel
	var tono:=PIZARRA.lerp(CALIZA,azar(0.23,0.77))
	var inclinacion:=azar(-0.21,0.21)
	var t:=U.cross(f)
	var desvio:=azar(-0.26,0.26)
	var ang:=azar(0,TAU)
	var lados:=rng.randi_range(7,10)
	var sesgo:=azar(-0.44,0.32)
	var borde:=azar(0.33,0.68)
	var radios:=[]
	var top:=minf(h*0.21,0.41)
	var filas:=[]
	for i in lados:radios.append(azar(0.74,1.17))
	for j in 8:
		var y:float=[-h,-h*(borde+0.113),-h*borde,-h*(borde-0.07),-top,-top*0.34,0.,0.04][j]
		var r:float=[0.94,1.03,0.88,1.03,0.987,0.89,0.74,0.37][j]
		var a:=PackedVector3Array()
		for i in lados:
			var g:=ang+TAU*i/lados
			var u:=sin(g)
			var s:=cos(g)
			var radio:float=radios[i]*r*(1+0.065*sin(g*3+j*0.7))
			var cambio:=(u*inclinacion+s*desvio+0.095*sin(g*2.0))*minf(1.0,w*0.67)*r
			var pos:=p+t*(u*radio*w+sesgo*y*w/h)+f*(s*radio*d-0.19*y*d/h)+U*(y+cambio)
			a.append(pos)
		filas.append(a)
		if j==0:continue
		var antes:PackedVector3Array=filas[-2]
		for i in lados:
			var b:=(i+1)%lados
			var frente:=(a[i]+a[b])*0.5-p
			frente.y=0
			frente=frente.normalized().lerp(U,smoothstep(4.0,7.0,j))
			var tinte:=tono.darkened(azar(0.0,0.11)+(0.32 if j==3 else 0.13 if j<4 else 0.0))
			if j>5:
				tinte=tinte.lerp(VERDE,verde*(0.43 if j==6 else 0.87))
			var m:=verde*(1.0 if j>4 else 0.51)
			faceta(antes[i],antes[b],a[b],a[i],frente,tinte,m,0.22 if j==4 or j==1 else 0.032)
	nivel=previo
	var tapa:PackedVector3Array=filas[-1]
	for i in lados:
		var k:=v.size()
		var color:=tono.lerp(VERDE,verde)
		for q in [p+U*0.08,tapa[i],tapa[(i+1)%lados]]:
			punto(q,U,color,PIEDRA,verde)
		tri(k,k+1,k+2)
	if verde>0.48 and w>0.43 and p.y>3.59:
		manojo(p+U*0.038,t,f,minf(1.24,w*0.74),minf(d*0.57,0.76),flor)
	if verde>0.72 and h>1.56 and w>0.94 and p.y>5.0 and rng.randf()<0.57:
		var mejor:=p
		for q in filas[5]:
			if (q-p).dot(f)>(mejor-p).dot(f):mejor=q
		hiedra(mejor+f*0.085-U*0.04,f,minf(1.63,w),minf(2.9,h*0.95),flor)
	nivel=previo

func manojo(p:Vector3,t:Vector3,f:Vector3,rx:float,rz:float,flores:bool)->void:
	var previo:=nivel
	var escala:=clampf(rx*0.92,0.39,1.0)
	var pasos:=18+roundi(16*escala)
	for i in pasos:
		var ang:=i*2.4
		var e:=t*cos(ang)+f*sin(ang)
		var r:=azar(0.09,0.92)
		var q:=p+(t*cos(ang)*rx+f*sin(ang)*rz)*r-U*0.076
		var c:=Color("25644e").lerp(HIERBA,azar(0.19,0.91))
		var altura:=azar(0.29,0.86)*escala
		nivel=0 if i%5==0 else (1 if i%2==0 else 2)
		var g:=(e*(0.24+r*0.48)+U*(0.63+0.34*(1.0-r)))*altura
		hoja(q,g,(U+e*0.19).normalized(),azar(0.06,0.18)*escala,c)
		if flores and i%4==0:
			nivel=1 if i%8==0 else 2
			var dir:=U*(0.44+0.38*escala)+e*0.19
			perfil(q,q+dir,0.013,0.009,SOMBRA,ROBLE,4)
			var tinte:=Color("ec8a90").lerp(Color("ffedaf"),azar(0.05,1.0))
			var frente:=(f+U*0.69+e*0.49).normalized()
			var a:=frente.cross(t).normalized()
			var b:=a.cross(frente)
			for j in 5:
				var giro:=TAU*j/5.
				hoja(q+dir,(a*cos(giro)+b*sin(giro))*0.124,frente,0.054,tinte,FLOR)
	nivel=previo

# Bloques salientes a tres alturas, interrumpidos por grietas y derrubios.
func repisas(traza:Array,ancho:float,florido:=false)->void:
	for i in range(1,traza.size()):
		var p:Vector3=traza[i-1]
		var fin:Vector3=traza[i]
		var f:=(fin-p).cross(U).normalized()
		var cant:=maxi(1,roundi((fin-p).length()/2.6))
		for j in cant:
			var a:=p.lerp(fin,(j+azar(0.19,0.76))/cant)
			var hueco:=a.y-LAGO
			var r:=azar(1.28,2.06)*ancho
			var desplazamiento:=azar(0.12,0.91)
			risco(a+f*desplazamiento-U*azar(0.03,0.71),f,r,azar(0.77,1.54)*ancho,hueco*azar(0.34,0.71),azar(0.62,0.99),florido and j%2==0)
			var h:=hueco*azar(0.32,0.76)
			var pp:=a+f*azar(0.41,1.23)*ancho+U*(h-hueco)+U.cross(f)*azar(-0.7,0.47)
			risco(pp,f,r*azar(0.61,1.14),azar(0.82,1.76)*ancho,h+0.45,azar(0.2,0.83),false)
			for k in rng.randi_range(2,4):
				var pos:=a+f*azar(0.95,2.53)*ancho+U.cross(f)*azar(-1.64,1.7)
				var w:=azar(0.42,1.28)*ancho
				pos.y=2.99+azar(0.31,1.79)*w
				nivel=0 if w>0.75 else 1
				risco(pos,f,w,w*azar(0.67,1.27),pos.y-2.37,azar(0.03,0.55))
				nivel=0
