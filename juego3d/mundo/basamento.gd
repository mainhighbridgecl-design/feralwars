extends "res://juego3d/mundo/relieve_oeste.gd"
const Perfil:=preload("res://juego3d/mundo/perfil_canal.gd")
const TONOS:=["717580","89858b","788085","7e7f90","868c93","85858d"]
const PLOMO:=Color("444753")
const MUSGO:=["438149","68963e","619935","367653","528a42","9eae45"]

## Cara de un sillar con cuatro esquinas rotas y bisel desigual.
func piedra(p:Vector3,f:Vector3,ancho:float,alto:float,tono:Color,bisel:=0.036)->void:
	var t:=U.cross(f)
	var w:=ancho*0.5
	var h:=alto*0.5
	var a:=minf(azar(0.031,0.078),w*0.24)
	var b:=minf(azar(0.023,0.056),h*0.33)
	var borde:=[Vector2(-w+a,-h),Vector2(w-b,-h),Vector2(w,-h+b),
		Vector2(w,h-a),Vector2(w-a,h),Vector2(-w+b,h),Vector2(-w,h-b),Vector2(-w,-h+a)]
	var k:=v.size()
	for q in borde:
		var dir:Vector3=t*q.x+U*q.y
		var erosion:=Vector2(signf(q.x),signf(q.y))*bisel*azar(0.59,1.0)
		var sombra:=tono.darkened(0.28-0.12*q.y/h)
		var faceta:Vector3=(f+0.49*dir.normalized()).normalized()
		punto(p+dir-f*0.19,dir.normalized(),sombra,PIEDRA)
		punto(p+dir-f*bisel,faceta,sombra,PIEDRA)
		var frontal:=p+dir-t*erosion.x-U*erosion.y
		punto(frontal,f,tono.lightened(0.051*q.y/h),PIEDRA)
	for i in 8:
		var j:=k+i*3
		var l:=k+((i+1)%8)*3
		for m in 2:
			tri(j+m,l+m,l+m+1)
			tri(j+m,l+m+1,j+m+1)
		if i>0 and i<7:tri(k+2,j+2,l+2)

func granito()->Color:
	return Color(TONOS[rng.randi_range(0,5)]).lerp(Color("647451"),azar(0,0.23))

## Capa continua dentro de las juntas. La última hilada se sumerge 0,30 m.
func hiladas(inicio:Vector3,fin:Vector3,f:Vector3)->void:
	var t:=(fin-inicio).normalized()
	var largo:=inicio.distance_to(fin)
	nivel=0
	liston(inicio-f*0.131-U*0.61,fin-f*0.131-U*0.61,1.29,0.14,f,PLOMO,PIEDRA)
	var puntero:=0.0
	for j in 3:
		puntero=0.0
		while puntero<largo-0.001:
			var paso:=azar(0.94,1.61) if puntero!=0.0 or j!=1 else 0.57
			if largo-puntero-paso<0.46:paso=largo-puntero
			var p:=inicio+t*(puntero+0.5*paso)-U*(0.22+0.44*j)
			piedra(p+f*(azar(-0.02,0.01)+0.027*j),f,paso-0.023,0.425,granito())
			puntero+=paso

func anillos(datos:Vector3)->void:
	var centro:=Vector3(datos.x,15,datos.y)
	# Solo se construye el arco expuesto al foso.
	var arco:=acos((datos.x-143.93)/(datos.z+Perfil.TALUD))+0.066
	var num:=ceili(arco*2*(datos.z+Perfil.TALUD)/1.21)
	var paso:=2.0*arco/num
	nivel=0
	for i in num:
		var a:=-arco+(i+0.5)*paso
		var f:=Vector3(-cos(a),0,sin(a))
		var t:=U.cross(f)
		var ancho:=(datos.z+Perfil.TALUD)*tan(paso*0.5)
		var q:=centro+f*(datos.z+Perfil.TALUD-0.19)-U*0.625
		liston(q-ancho*t,q+ancho*t,1.31,0.18,f,PLOMO,PIEDRA)
	for j in 3:
		for i in range(num+(j&1)):
			var ini:=maxf(-arco,-arco+(i-0.5*(j&1))*paso)
			var fin:=minf(arco,-arco+(i+1.0-0.5*(j&1))*paso)
			var a:=(ini+fin)*0.5
			var f:=Vector3(-cos(a),0,sin(a))
			var radio:=datos.z+Perfil.TALUD+0.029*(j-1)+azar(-0.017,0.009)
			var p:=centro+f*radio-U*(0.22+j*0.44)
			piedra(p,f,2*radio*tan((fin-ini)*0.5)-0.024,0.427,granito())

## Tallo desde una junta, brotes en abanico y racimos colgantes.
func hiedra(origen:Vector3,f:Vector3,ancho:float,largo:float,flores:bool)->void:
	var t:=U.cross(f)
	var cantidad:=maxi(3,roundi(ancho*4.2))
	var antes:=nivel
	var sesgo:=azar(-0.33,0.33)
	var puja:=azar(0.02,0.71)
	var desvio:=azar(-0.22,0.22)
	for j in cantidad:
		var u:=j/float(cantidad-1)-0.5
		var altura:=largo*(1.0-puja*absf(u-sesgo))*azar(0.36,1.18)
		var p:=origen+t*(ancho*u)+f*azar(-0.035,0.022)+U*azar(-0.122,0.033)
		var fase:=azar(0,TAU)
		var pasos:=maxi(3,ceili(altura/0.161))
		var base:=p-f*0.15+U*0.022
		var matiz:=Color(MUSGO[rng.randi_range(0,5)])
		for i in pasos+1:
			var v0:=float(i)/pasos
			var caida:=v0*altura
			var q:=p-U*caida+t*(0.105*sin(fase+3.6*caida)+0.16*u*v0+desvio*v0)+f*(0.088*sqrt(v0)+0.08*sin(v0*PI))
			nivel=1
			perfil(base,q,0.016,0.014,Color("596439"),ROBLE,4)
			base=q
			for lado in [-1,1]:
				nivel=0 if i%2==0 and j%2==0 else (1 if lado==-1 or j%3==0 else 2)
				var r:=azar(0.134,0.271)*(1.0-v0*v0*0.35)
				var d:Vector3=(t*lado*azar(0.38,0.92)-U*azar(0.35,1.02)+f*azar(0.08,0.58))*r
				var tono:=matiz.lerp(Color("cdf16b"),azar(0.01,0.35)).darkened(0.23*v0)
				hoja(q,d,f,r*0.49,tono)
			if not flores or i>1 or (i==1 and j%2==0) or rng.randf()>0.77:continue
			var racimo:=q+f*0.18
			var flor:=Color("b589de").lerp(Color("ffb6cf"),azar(0.0,0.65))
			nivel=2
			perfil(q,racimo,0.016,0.009,Color("518656"),ROBLE,4)
			for k in rng.randi_range(9,14):
				var r:=0.096-0.004*k
				var eje:=t*cos(k*2.4)+f*sin(k*2.4)
				var brote:=racimo-U*(k*0.032)
				nivel=1 if k%2==0 else 2
				hoja(brote,eje*r-U*r*1.4,(f+eje*0.56).normalized(),r*0.67,flor.lightened(0.37-0.02*k),FLOR)
	nivel=antes

func zocalo(inicio:float,fin:float)->void:
	hiladas(Vector3(Perfil.MURO,15,inicio),Vector3(Perfil.MURO,15,fin),-X)
	# En los apoyos de las pilastras se ensancha el zócalo.
	for i in range(1,8):
		var z:=425.6+68.3*i/8
		if z<inicio or z>=fin or absf(z-459)<4.1 or absf(z-490.9)<3.8:continue
		var centro:=Vector3(143.48,15,z)
		for j in 5:
			var lado:=1.45+0.103*j
			var q:=centro-U*(0.45*j-0.67)-X*j*0.048
			var tono:=granito().lightened(0.19 if j==0 else 0.0)
			liston(q-lado*0.5*Z+0.20*X,q+lado*0.5*Z+0.20*X,0.431,0.27,-X,tono.darkened(0.24),PIEDRA)
			piedra(q,-X,lado,0.431,tono)
		hiedra(centro+U*0.87-Z*0.37,-X,0.85,azar(0.33,1.32),false)
		if i%3!=0:hiedra(Vector3(143.88,18.37+sin(z*1.7),z+1.54),-X,azar(1.29,2.21),azar(1.24,2.86),true)
	for datos in Perfil.TORRES:
		if datos.y<inicio or datos.y>=fin:continue
		anillos(datos)
		for lado in [-1,1]:
			var a:float=azar(0.33,0.85)*lado
			var f:=Vector3(-cos(a),0,sin(a))
			hiedra(Vector3(datos.x,15.97,datos.y)+f*(datos.z+0.33),f,1.13,azar(0.75,1.22),false)
	var z:=inicio+azar(1.34,2.71)
	while z<fin-0.6:
		if Perfil.distancia(Vector2(143.44,z))>0.02:
			hiedra(Vector3(143.64,15.44,z),-X,azar(0.5,1.68),azar(0.45,1.24),false)
		z+=azar(2.53,7.3)
