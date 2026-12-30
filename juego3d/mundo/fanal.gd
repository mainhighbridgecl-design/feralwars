extends "res://juego3d/mundo/escarpe.gd"
## Fanal de Punta Luna. Madera barnizada, azulejo y latón sobre el peñón.
## La linterna, los tirantes y las tejas se agrupan en la misma superficie.
const PIE:=Vector3(157.35,9.31,585.56)
const BRONCE:=Color("a36638")
const LATON:=Color("efbd62")
const ALERCE:=Color("5f3041")
const VIGA:=Color("371f37")
const LUZ:=Color("ffce65")
const CIELO:=Color("335a8c")
const FALDON:=7
const CARAS:=8

func radio(a:float)->Vector3:
	return Vector3(cos(a),0,sin(a))

func aro(y:float,r:float,h:float,color:Color,tipo:=METAL)->void:
	perfil(PIE+U*y,PIE+U*(y+h),r,r,color,tipo,24)

func cornisa(y:float,r:float)->void:
	for j in CARAS:
		var d:=radio(TAU*j/CARAS)
		var otro:=radio(TAU*(j+1)/CARAS)
		var f:=(d+otro).normalized()
		var a:=PIE+U*y+d*r
		var b:=PIE+U*y+otro*r
		liston(a,b,0.21,0.16,f,VIGA)
		liston(a+f*0.083,b+f*0.083,0.052,0.048,f,LATON,METAL)
		cara(PIE+U*y+d*0.24,a,b,PIE+U*y+otro*0.24,U,ALERCE,ROBLE)

func tejado(sector:int,u:float,fraccion:float)->Vector3:
	var a:=TAU*sector/CARAS
	var b:=TAU*(sector+1)/CARAS
	var dir:=radio(a).lerp(radio(b),fraccion)
	var cubre:=pow(absf(fraccion*2-1),2.45)
	var altura:=8.23+2.12*pow(1-u,1.88)+0.63*cubre*pow(u,2.83)
	return PIE+U*altura+dir*(0.14+u*2.49+0.25*cubre*u*u)

func tejas()->void:
	for j in CARAS:
		var f:=radio(TAU*(j+0.5)/CARAS)
		var anterior:=PIE
		for i in 9:
			var u:=i/9.0
			var w:=(i+1)/9.0
			var tono:=Color("222245").lerp(CIELO,0.58+0.27*sin(i*3.3)+0.14*cos(2.4*j))
			for k in 6:
				var a:=k/6.0
				var b:=(k+1)/6.0
				var p:=tejado(j,u,a)
				var q:=tejado(j,u,b)
				var t:=tejado(j,w,b)
				var s:=tejado(j,w,a)
				cara(p,q,t,s,U,tono,ROBLE)
				nivel=1
				cara(s,t,t-U*0.042,s-U*0.042,f,Color("1d2237"),ROBLE)
				nivel=0
				if i==8:
					perfil(s,t,0.077,0.077,LATON,METAL)
					cara(s-U*0.09,t-U*0.09,t-U*0.21,s-U*0.21,f,VIGA,ROBLE)
			var p:=tejado(j,u,0)
			anterior=tejado(j,w,0)
			perfil(p,anterior,0.058,0.068,BRONCE)
			perfil(p+U*0.057,anterior+U*0.057,0.03,0.042,LATON)
		var fin:=anterior+radio(j*TAU/CARAS)*0.16+U*0.32
		perfil(anterior,fin,0.081,0.012,LATON)
		nivel=1
		perfil(anterior,anterior-U*0.38,0.019,0.019,VIGA)
		perfil(anterior-U*0.38,anterior-U*0.56,0.074,0.134,BRONCE)
		perfil(anterior-U*0.57,anterior-U*0.65,0.041,0.012,LUZ,VIDRIO)
		nivel=0

func creciente(centro:Vector3,f:Vector3,r:float)->void:
	var t:=U.cross(f)
	for i in 28:
		var a:=PI*(0.814+i*1.372/28)
		var b:=PI*(0.814+(i+1)*1.372/28)
		var p:=centro+(t*cos(a)+U*sin(a))*r
		var q:=centro+(t*cos(b)+U*sin(b))*r
		var g:=p+U*r*(0.014+0.41*sin(i*PI/28))
		var h:=q+U*r*(0.014+0.41*sin((i+1)*PI/28))
		cara(p,q,h,g,f,LATON,METAL)
		cara(p-f*0.053,q-f*0.053,h-f*0.053,g-f*0.053,-f,BRONCE,METAL)
		cara(p,q,q-f*0.053,p-f*0.053,-U,BRONCE,METAL)
		cara(g,h,h-f*0.053,g-f*0.053,U,LUZ,VIDRIO)
	var k:=v.size()
	var o:=centro+U*(r*0.14)
	punto(o,f,Color("fff1b0"),VIDRIO)
	for i in 8:
		var a:=i*PI/4
		punto(o+(t*cos(a)+U*sin(a))*(r*(0.34 if i%2==0 else 0.091)),f,LUZ,VIDRIO)
	for i in 8:tri(k,k+1+i,k+1+(i+1)%8)

func pendon(p:Vector3,f:Vector3)->void:
	var t:=U.cross(f)
	var k:=v.size()
	for j in 14:
		var caida:=j/13.0
		for i in 7:
			var u:=(i-3)/3.0
			var pos:=p+t*0.37*u+f*(0.038*cos(5.2*u)+0.16*sin(caida*3.25))-U*((2.12-0.23*absf(u))*caida)
			var oro:=i in [0,6] or j==12 or j==1
			var color:=LATON if oro else Color("6e2676").lerp(Color("ac346b"),caida)
			punto(pos,f,color,FALDON,caida)
			if i>0 and j>0:
				var b:=k+j*7+i
				tri(b-8,b-1,b)
				tri(b-8,b,b-7)
	perfil(p-t*0.53,p+t*0.53,0.039,0.039,LATON)

func encender(padre:Node3D)->void:
	rng.seed=2887
	perfil(PIE-U*0.74,PIE+U*4.53,1.93,1.19,PLOMO,PIEDRA,24)
	for j in 11:
		var y:=j*0.42
		var r:=1.98-y*0.149
		var cantidad:=14 if j<6 else 12
		for i in cantidad:
			var f:=radio(TAU*(i+0.5*(j%2))/cantidad)
			var tono:=Color("836955").lerp(Color("f1ce99"),azar(0.38,0.96))
			piedra(PIE+U*y+f*r,f,2*r*tan(PI/cantidad)-0.029,0.412,tono)
	for j in 4:
		var f:=radio(TAU*j/4)
		var t:=U.cross(f)
		var q:=PIE+f*1.73+U*2.22
		liston(q-U*0.56,q+U*0.56,0.52,0.08,f,VIGA)
		liston(q-U*0.39+f*0.05,q+U*0.43+f*0.05,0.26,0.06,f,LUZ,VIDRIO)
		perfil(q-t*0.29+f*0.112,q+t*0.29+f*0.112,0.035,0.035,ALERCE)
		liston(q-t*0.38+U*0.59,q+t*0.38+U*0.59,0.12,0.22,f,ALERCE)
		hiedra(PIE+f*2.1+t*0.43+U*0.89,f,0.89,1.4,true)
	aro(0.42,2.06,0.16,BRONCE)
	aro(3.71,1.56,0.14,BRONCE)
	aro(4.37,1.46,0.27,VIGA,ROBLE)
	aro(4.54,1.5,0.083,LATON)
	cornisa(4.79,2.22)
	cornisa(8.18,1.89)
	for j in CARAS:
		var d:=radio(TAU*j/CARAS)
		var e:=radio(TAU*(j+1)/CARAS)
		var f:=(d+e).normalized()
		var p:=PIE+U*4.78
		liston(p+d*1.44,p+U*3.62+d*1.44,0.201,0.192,d,ALERCE)
		liston(p+d*1.47-U*1.24,p+d*2.14,0.17,0.16,U.cross(d),VIGA)
		liston(p+d*1.45+U*2.37,p+d*2.65+U*3.92,0.149,0.18,U.cross(d),ALERCE)
		for h in [0.17,2.92,3.29]:
			perfil(p+d*1.44+U*h,p+d*1.44+U*(h+0.13),0.19,0.19,LATON)
		for h in [0.21,0.90]:
			liston(p+d*2.09+U*h,p+e*2.09+U*h,0.096,0.133,f,ALERCE)
		nivel=1
		for i in 4:
			var q:=p+d.lerp(e,i/4.0)*2.09
			perfil(q,q+U*0.94,0.05,0.054,VIGA)
			if i==0:perfil(q+U*0.93,q+U*1.14,0.102,0.026,LATON)
		nivel=0
		if j in [0,2,4,6]:pendon(p+d*2.24,d)
	for j in 9:
		var a:=j*PI/9
		var b:=(j+1)*PI/9
		var p:=PIE+U*(6.55-1.21*cos(a))
		var q:=PIE+U*(6.55-1.21*cos(b))
		var r:=0.21+0.74*sin(a)
		var s:=0.21+0.74*sin(b)
		perfil(p,q,r,s,Color("ff9734").lerp(Color("fff4a1"),sin(a)),VIDRIO,16)
	for j in [5.21,7.72]:
		aro(j,0.68,0.18,BRONCE)
	aro(7.84,0.17,0.52,VIGA)
	aro(4.79,0.17,0.51,VIGA)
	tejas()
	aro(10.24,0.28,0.23,LATON)
	aro(10.4,0.115,0.31,BRONCE)
	creciente(PIE+U*11.39,Vector3(-0.28,0,0.96),0.87)
	guardar(padre,"CornisaFanalLuna",PIE+U*5.65,false)
	padre.get_node("CornisaFanalLuna").extra_cull_margin=0.57
