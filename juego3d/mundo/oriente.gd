extends "res://juego3d/mundo/escarpe.gd"
## El cantil baja desde el jardín hasta la playa. El agua del foso permanece
## tras la línea de la muralla, con sus barreras originales.
const FOSO:=Rect2i(222,576,75,6)

static func montar(padre:Node3D,t:Vector2i)->void:
	if t.y==14 and t.x in [3,4]:new().norte(padre,t.x)
	elif t.y==24 and t.x>=9 and t.x<=12:
		new().agua_este(padre,t.x)
		new().ribazo(padre,t.x)
	elif t.y==25 and t.x>=9 and t.x<=11:
		new().acantilado(padre,t.x)
		if t.x==10:new().arco(padre)
	elif t.y==26 and t.x==11:new().acantilado(padre,12)

func norte(padre:Node3D,x:int)->void:
	rng.seed=290015+x
	var t:=[]
	if x==3:
		t=[Vector3(72.16,10.21,337.79),Vector3(76.69,10.34,338.43),Vector3(80.83,10.21,341.61),Vector3(84.16,9.3,342.24),Vector3(84.58,9.16,344.94),Vector3(87.22,9.17,345.43),Vector3(87.75,9.06,347.95),Vector3(90.25,9.09,348.13),Vector3(90.36,9.09,351.07),Vector3(93.41,9.06,351.42),Vector3(93.71,9.08,354.21),Vector3(96.23,9.09,354.27)]
	else:
		t=[Vector3(95.79,9.12,353.65),Vector3(95.45,9.08,356.73),Vector3(95.97,9.12,359.85),Vector3(98.84,9.64,360.11)]
	pared(t,1.38,1.35)
	repisas(t,1.12,true)
	if x==3:
		for i in 7:
			var u:=float(i)/6
			var p:=Vector3(84.6-u*4.87,8.22-4.72*u,345.2+u*6.3)
			risco(p,-X,2.15-0.55*u,2.23,5.71,0.91-0.59*u,i%2==1)
	guardar(padre,"CantilValle"+str(x),t[t.size()/2],false)

func acantilado(padre:Node3D,col:int)->void:
	rng.seed=290028+col
	var traza:=[]
	match col:
		9:traza=[Vector3(230.42,9.67,599.88),Vector3(233.67,10.01,600.31),Vector3(234.48,10.11,602.92),Vector3(237.31,10.38,602.73),Vector3(240.39,10.12,603.36)]
		10:traza=[Vector3(239.55,10.31,603.16),Vector3(242.65,10.13,603.48),Vector3(243.14,10.09,606.13),Vector3(248.57,10.61,606.36),Vector3(248.96,10.14,609.04),Vector3(254.63,10.02,609.22),Vector3(255.41,9.04,612.21),Vector3(260.64,8.04,612.28),Vector3(261.14,8.04,615.12),Vector3(264.47,7.19,615.38)]
		11:traza=[Vector3(263.54,7.14,615.21),Vector3(266.73,6.38,615.42),Vector3(267.42,6.13,618.22),Vector3(269.92,6.08,618.32),Vector3(270.22,6.24,621.24),Vector3(272.8,6.68,621.21),Vector3(273.26,7.12,624.27)]
		12:traza=[Vector3(272.76,7.16,623.84),Vector3(275.76,7.01,624.22),Vector3(275.93,7.32,627.16),Vector3(279.24,7.33,628.14),Vector3(279.84,6.85,629.66)]
	pared(traza,1.32,1.16)
	repisas(traza,1.17 if col<11 else 0.83,true)
	if col==10:
		for j in 7:
			var p:=Vector3(250.14+1.12*j,9.08-0.36*j,609.28+1.02*j)
			risco(p,Z,2.07,1.61,6.31,0.87,j%2==0)
	if col==11:
		for j in 16:
			var p:=Vector3(266.92+0.33*j,3.1+azar(0.04,0.52),618.29+0.62*j)
			risco(p+X*azar(-2.31,1.92),-X,azar(0.53,1.52),1.05,1.41,0.22)
	guardar(padre,"CantilEste"+str(col),traza[traza.size()/2],false)

# Bóveda erosionada. Su eje longitudinal mantiene abierto el hueco al lago.
func arco(padre:Node3D)->void:
	rng.seed=290721
	var origen:=Vector3(241.3,2.41,611.17)
	var eje:=(X+Z*0.34).normalized()
	var lado:=eje.cross(U)
	var anterior:=PackedVector3Array()
	for i in 29:
		var a:=PI*i/28.0
		var c:=origen+eje*(6.06*cos(a)+0.41*sin(2.7*a))+U*(7.95*sin(a))
		var n:=(eje*cos(a)+U*sin(a)).normalized()
		var actual:=PackedVector3Array()
		for j in 12:
			var s:=TAU*j/12.
			var r:=1.36+0.19*sin(5.*a+s)+0.18*cos(3.2*s-3.31*a)+azar(-0.14,0.14)+0.91*pow(absf(cos(a)),7.)
			actual.append(c+n*r*cos(s)+lado*r*sin(s)*1.11)
		if i>0:
			for j in 12:
				var sig:=(j+1)%12
				var tono:=Color("5b5852").lerp(Color("bbb293"),azar(0.23,0.76))
				var exterior:=(actual[j]+actual[sig])*0.5-c
				var verde:=smoothstep(0.,1.3,exterior.y)
				faceta(anterior[j],anterior[sig],actual[sig],actual[j],exterior,tono.lerp(VERDE,verde*0.68),verde,0.08)
		anterior=actual
		if i%2==0 and i>1 and i<28:
			var alto:=c+n*1.3
			risco(alto,lado,1.31,1.15,1.38,0.85,i%4==0)
			if i%4==0 and alto.y>7.:hiedra(alto+lado*1.01,lado,1.23,azar(1.67,2.81),true)
	for signo in [-1.,1.]:
		var base:Vector3=origen+eje*signo*6.16
		for j in 7:
			var d:=X*cos(j*0.91)+Z*sin(j*0.91)
			var p:=base+d*1.61+U*azar(1.23,3.52)
			risco(p,d,1.38,1.32,4.,0.62,j%3==0)
			risco(base+d*2.72+U*azar(0.68,1.82),d,1.23,1.13,2.57,0.32)
	for i in 11:
		var ang:=0.47+0.218*i
		var p:=origen+eje*(6.06*cos(ang)+0.41*sin(2.7*ang))+U*7.95*sin(ang)+lado*1.13
		var n:=(eje*cos(ang)+U*sin(ang)).normalized()
		var alto:=p+n*azar(0.29,1.39)
		risco(alto,lado,azar(0.56,1.23),azar(0.42,1.07),azar(0.81,1.78),azar(0.47,0.95),i%2==0)
		if i in [1,3,4,8,9]:hiedra(alto+lado*0.56,lado,azar(0.72,1.26),azar(1.12,2.62),i%2==0)
	guardar(padre,"CantilBoveda",origen+U*4.4,false)

static func nivel_foso(x:float,z:float)->float:
	var y:=14.+0.48*smoothstep(230.,240.,x)*(1.-smoothstep(253.,267.,x))-0.98*smoothstep(271.,288.,x)
	return y+0.048*cos(0.43*x+z*2.11)-0.16*smoothstep(579.86,582.24,z)

static func punto_foso(x:float,z:float)->Vector3:
	return Vector3(x,nivel_foso(x,z),z)

func agua_este(padre:Node3D,col:int)->void:
	var inicio:=maxi(222,col*24)
	var fin:=mini(297,col*24+24)
	var ancho:=(fin-inicio)*2
	for j in 14:
		for i in ancho+1:
			var x:=inicio+0.5*i
			var z:=576.0+6.06*j/13.
			var dx:=punto_foso(x+0.05,z)-punto_foso(x-0.05,z)
			var dz:=punto_foso(x,z+0.05)-punto_foso(x,z-0.05)
			var orla:=1.-smoothstep(0.19,1.15,minf(z-576.,582.-z)+0.14*sin(x*1.16))
			dato(punto_foso(x,z),dz.cross(dx).normalized(),z-576.,(220.-x)*0.32,0.,orla)
			if i>0 and j>0:cuadricula(v.size()-1,ancho+1)
	guardar(padre,"SaltoFoso"+str(col),Vector3((inicio+fin)*0.5,14.,579.),true)

func ribazo(padre:Node3D,col:int)->void:
	rng.seed=290099+col
	var inicio:=maxi(222,col*24)
	var fin:=mini(297,col*24+24)
	hiladas(Vector3(inicio,15.01,576.04),Vector3(fin,15.01,576.04),Z)
	for i in fin-inicio:
		var x:=inicio+i+0.45
		var z:=582.11-0.18*sin(2.1*x)
		var h:=nivel_foso(x,z)
		var arriba:=h+0.28+3.05*smoothstep(224.,247.,x)*(1.-smoothstep(257.,279.,x))
		var p:=Vector3(x,arriba+azar(-0.17,0.21),z)
		risco(p,-Z,azar(0.73,1.31),azar(0.66,0.99),arriba-h+1.26,0.82,i%4==0)
		if i%2==0:
			risco(Vector3(x,h+0.26,576.22),Z,azar(1.0,1.55),azar(0.56,0.92),1.92,0.63,i%4==2)
		if i%3==1:risco(Vector3(x+0.1,h+0.095,581.25),-Z,0.72,0.63,1.,0.32)
	guardar(padre,"CantilRibazo"+str(col),Vector3((inicio+fin)*0.5,14.,580.),false)
