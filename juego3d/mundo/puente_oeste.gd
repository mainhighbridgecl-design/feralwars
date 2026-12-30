extends "res://juego3d/mundo/basamento.gd"
const HIERRO:=Color("303344")
const LATON:=Color("e3a454")
const LUZ:=Color("ffd88c")
const VERDE:=Color("1e6667")
const NOGAL:=Color("522d29")

func clavo(p:Vector3,f:Vector3,r:float)->void:
	var t:=U.cross(f)
	var k:=v.size()
	punto(p+f*r*0.68,f,LUZ,METAL)
	for j in 8:
		var d:=U*cos(j*PI/4)+t*sin(j*PI/4)
		punto(p+d*r,(f+d*0.75).normalized(),LATON,METAL)
	for j in 8:tri(k,k+1+j,k+1+(j+1)%8)

func guarnicion(p:Vector3)->void:
	nivel=1
	# Los aros rodean el globo original. La luz no necesita otro foco.
	for j in 6:
		var dir:=X*cos(j*TAU/6)+Z*sin(j*TAU/6)
		var a:=p+dir*0.096-U*0.18
		for k in 5:
			var ang:=-1.05+(k+1)*0.414
			var b:=p+dir*cos(ang)*0.171+U*sin(ang)*0.21
			perfil(a,b,0.011,0.011,HIERRO,METAL,4)
			a=b
	for at in [-0.11,0.108]:
		for j in 12:
			var a:=j*PI/6
			var b:=(j+1)*PI/6
			var q:Vector3=p+U*at
			perfil(q+(X*cos(a)+Z*sin(a))*0.154,q+(X*cos(b)+Z*sin(b))*0.154,0.012,0.012,LATON,METAL,4)

func puente()->void:
	for signo in [-1.0,1.0]:
		var f:Vector3=Z*signo
		var p:=Vector3(135,15,499.5)+f*(499.5-Perfil.PUENTE)
		nivel=0
		hiladas(p-f*0.074,p+X*9.0-f*0.074,f)
		liston(p-U*0.30,p+X*9-U*0.30,0.156,0.22,f,Color("522d21"))
		liston(p-U*0.073,p+X*9-U*0.073,0.151,0.15,f,Color("99512e"))
		liston(p+f*0.088-U*0.111,p+X*9+f*0.088-U*0.111,0.034,0.026,f,Color("e8a45a"),METAL)
		for i in 6:
			var q:=p+X*1.6*i
			nivel=0
			liston(q-U*1.29,q+U*0.047,0.279,0.32,f,Color("71402a"))
			for s in [-1.0,1.0]:
				if (i==0 and s<0) or (i==5 and s>0):continue
				liston(q-U*0.81+f*0.05,q-U*0.28+f*0.05+X*0.68*s,0.142,0.14,f,Color("995b36"))
			nivel=1
			for h in [0.194,0.768]:
				var b:Vector3=q-U*h+f*0.165
				liston(b-X*0.151,b+X*0.151,0.165,0.057,f,HIERRO,METAL)
				clavo(b+f*0.03,f,0.052)
			var ancla:=q-f*0.36
			if i==0 or i==4:guarnicion(ancla+U*1.514)
			if i==5:continue
			# Baranda calada. Dos curvas se encuentran en un remache central.
			nivel=1
			var medio:=ancla+U*0.88+X*0.8
			for s in [-1.0,1.0]:
				var anterior:=medio
				for k in 7:
					var u:=(k+1)/7.0
					var extremo:Vector3=medio+X*(0.716*u*s)-U*(0.51*pow(u,2.7))
					perfil(anterior,extremo,0.038,0.039,Color("743f27"),ROBLE)
					anterior=extremo
			for j in [-1,1]:
				var d:Vector3=f*j
				clavo(medio+d*0.044,d,0.049)
			nivel=2
			for j in range(-3,4):
				var u:=j/4.0
				var b:=medio+X*u*0.716-U*(0.51*pow(absf(u),2.7)+0.024)
				liston(b,b+U*(0.11+0.51*pow(absf(u),2.7)),0.023,0.056,f,LATON,METAL)
		# Plantas en los encuentros de las vigas, fuera de la pasarela.
		hiedra(p+X*0.46+f*0.12-U*0.18,f,0.77,0.65,false)
		hiedra(p+X*7.83+f*0.13-U*0.27,f,0.97,0.49,false)
	nivel=0
