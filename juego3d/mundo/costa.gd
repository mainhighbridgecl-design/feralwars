extends "res://juego3d/mundo/escarpe.gd"
## Los relieves se generan una vez en el trozo más próximo. La física se conserva.
static func preparar(padre:Node3D,t:Vector2i,_mundo)->void:
	if t.x==4 and t.y in [18,19,20]:new().litoral(padre,t.y)
	elif t==Vector2i(5,20):new().estribo(padre)
	elif t==Vector2i(5,21):new().foso(padre)
	elif t==Vector2i(6,22):new().canal(padre)
	elif t==Vector2i(6,23):new().muralla(padre)

func litoral(padre:Node3D,tramo:int)->void:
	rng.seed=27240+tramo
	var camino:=[]
	if tramo==18:
		camino=[Vector3(96,4.3,437.6),Vector3(95.84,4.63,444),Vector3(95.63,5.02,449.96),Vector3(98.7,4.08,453),Vector3(98.9,4.17,456.6)]
	if tramo==19:
		camino=[Vector3(98.9,4.17,456),Vector3(98.88,4.53,460.4),Vector3(98.76,5.37,466),Vector3(98.54,6.63,471.1),Vector3(98.91,6.81,476.4),Vector3(98.6,6.15,480.4)]
	if tramo==20:
		camino=[Vector3(98.68,6.18,479.59),Vector3(101.61,6.71,483.67),Vector3(104.55,6.43,486.46),Vector3(107.37,6.54,489.35),Vector3(113.36,6.38,492.26),Vector3(119.7,7.15,495.54),Vector3(123.48,7.69,495.68)]
	pared(camino,1.0,1.36)
	repisas(camino,1.06,true)
	guardar(padre,"CantilLadera"+str(tramo),camino[camino.size()/2],false)

func estribo(padre:Node3D)->void:
	rng.seed=27268
	var traza:=[Vector3(119.5,6.6,495.4),Vector3(122.66,8.81,496.42),Vector3(123.46,9.91,498.86),Vector3(125.62,10.62,501.5),Vector3(128.71,10.88,504.45),Vector3(131.28,10.33,505.8),Vector3(131.69,11.41,509.93),Vector3(134.71,13.07,512.8)]
	pared(traza,1.33,2.2)
	repisas(traza,1.03,true)
	risco(Vector3(122.83,9.95,496.81),-X,1.94,1.05,5.92,0.93,true)
	risco(Vector3(124.71,9.68,498.23),Z,2.17,1.77,5.06,0.86,true)
	risco(Vector3(127.43,10.91,501.71),FRENTE,1.72,1.54,3.63,0.84)
	risco(Vector3(130.47,7.87,508.34),FRENTE,2.13,1.63,5.85,0.91,true)
	risco(Vector3(132.96,12.94,510.32),Z,1.98,1.08,3.92,0.89,true)
	guardar(padre,"CantilDelCamino",Vector3(127,8,504),false)

func foso(padre:Node3D)->void:
	caidas(padre,false)
	rng.seed=27311
	var contorno:=[Vector3(132.4,12.77,510.34)]
	for i in 19:
		contorno.append(cresta(9.37*i/18.0,false)-U*0.116-FRENTE*0.28)
	contorno.append(Vector3(143.83,13.97,523.42))
	pared(contorno,0.53,1.48)
	var anclas:=[Vector3(134.66,14.44,512.24),Vector3(137.22,14.52,515.21),Vector3(141.78,14.87,519.36),Vector3(143.67,14.82,522.35)]
	for i in 4:
		var p:Vector3=anclas[i]
		var w:=1.13 if i==0 or i==3 else 0.86
		risco(p,FRENTE,w,1.36,3.98,0.89,true)
		risco(p+FRENTE*0.67-U*2.58,FRENTE,w*1.37,1.12,3.99,0.48)
		risco(p+FRENTE*0.42-U*5.38,FRENTE,w*1.98,1.15,6.48,0.28)
		risco(p+FRENTE*1.02-U*7.76,FRENTE,w*1.46,2.03,4.72,0.41)
	for p in [Vector3(135.04,14.46,508.63),Vector3(136.6,14.32,514.02),Vector3(141.17,14.27,517.61),Vector3(143.36,14.45,513.04),Vector3(143.28,14.35,516.17)]:
		risco(p,FRENTE,azar(0.61,1.17),azar(0.69,1.26),1.18,0.76,true)
	for p in [Vector3(135.13,14.1,507.3),Vector3(135.54,14.17,509.32),Vector3(135.27,14.09,510.13),Vector3(138.04,14.1,515),Vector3(142.98,14.18,510.43),Vector3(141.62,14.15,513.39),Vector3(139.95,14.19,515.12)]:
		risco(p,FRENTE,azar(0.35,0.61),azar(0.36,0.79),0.62,0.37)
	risco(Vector3(134.67,14.24,506.41),X,2.42,0.64,2.18,0.81,true)
	risco(Vector3(134.77,14.24,510.45),X,2.21,0.77,2.2,0.68,true)
	risco(Vector3(133.52,13.36,511.46),FRENTE,2.24,1.57,4.4,0.76,true)
	hiedra(Vector3(133.14,13.09,512.96),FRENTE,1.28,2.21,true)
	for i in 24:
		var ancho:=azar(0.43,1.42)
		var q:=chorro(azar(0,9.37),1.5,false)+FRENTE*azar(0.72,3.83)
		q.y=3+ancho*azar(0.21,0.97)
		nivel=0 if ancho>0.74 else 1
		risco(q,FRENTE,ancho,ancho*0.85,q.y-2.42,0.23)
	nivel=0
	# Espolones que rompen el chorro y sostienen las repisas.
	risco(Vector3(136.33,12.44,515.5),FRENTE,1.11,1.03,6.03,0.61)
	risco(Vector3(136.93,9.15,516.12),FRENTE,1.86,1.38,6.6,0.47)
	risco(Vector3(135.95,7.5,516.74),FRENTE,1.32,1.62,4.93,0.35)
	risco(Vector3(141.66,12.24,519.73),FRENTE,0.97,1.26,5.34,0.57)
	risco(Vector3(141.34,10.19,519.54),FRENTE,1.44,1.28,7.5,0.34)
	risco(Vector3(140.77,6.68,520.27),FRENTE,2.09,1.81,4.14,0.31)
	risco(Vector3(133.68,10.16,513.59),FRENTE,1.41,1.16,6.45,0.67)
	risco(Vector3(142.38,11.85,521.92),FRENTE,1.53,1.91,9.64,0.41)
	risco(Vector3(140.68,7.24,521.48),FRENTE,1.63,1.52,4.64,0.56)
	risco(Vector3(133.52,6.48,514.02),FRENTE,1.39,1.77,3.98,0.42)
	hiedra(Vector3(135.76,12.38,516.33),FRENTE,0.92,1.67,false)
	hiedra(Vector3(140.69,10.13,520.33),FRENTE,1.24,1.58,false)
	guardar(padre,"CantilDelSalto",Vector3(137,8,515),false)

func canal(padre:Node3D)->void:
	caidas(padre,true)
	rng.seed=27423
	var tramo:=[Vector3(143.69,14.66,521.76),Vector3(143.52,14.75,525.2),Vector3(143.74,14.72,528.1)]
	pared(tramo,1.2)
	repisas(tramo,1.38,true)
	hiladas(Vector3(143.58,15,521.93),Vector3(143.58,15,528.2),-X)
	var fondo:=[Vector3(143.37,13.92,527.74)]
	for i in 15:fondo.append(cresta(9.0*i/14,true)-U*0.12+X*0.36)
	fondo.append(Vector3(143.42,13.89,537.41))
	pared(fondo,0.46,0.71)
	for z in [527.8,530.14,535.04,537.19]:
		var p:=Vector3(143.24,14.16,z)
		risco(p,-X,0.97,1.08,3.89,0.71,true)
		risco(p+Vector3(-0.33,-2.95,0.12),-X,0.81,1.19,4.84,0.46)
		risco(p+Vector3(-0.16,-6.26,-0.16),-X,0.96,1.7,5.59,0.31)
	var costado:=[Vector3(143.48,14.7,537.0),Vector3(143.88,14.68,540.13),Vector3(142.64,14.63,544.17),Vector3(140.79,14.29,547.84),Vector3(141.34,14.45,552.26)]
	pared(costado,1.37)
	repisas(costado,1.3,true)
	hiladas(Vector3(143.58,15,536.91),Vector3(143.58,15,552.04),-X)
	for i in 21:
		var r:=azar(0.39,1.47)
		risco(Vector3(azar(137.1,141.82),3.0+0.49*r,azar(525.0,542.5)),-X,r,0.79*r,1.87,0.32)
	for zz in [543.75,546.58,549.44,551.21]:
		risco(Vector3(141.14,14.45,zz),-X,2.37,1.31,5.61,0.91,true)
		risco(Vector3(140.72,10.58,zz),-X,2.28,1.57,8.32,0.56)
		risco(Vector3(139.82,6.14,zz),-X,2.08,1.84,3.77,0.34)
	arco_del_canal()
	guardar(padre,"CantilDelCanal",Vector3(142,8,535),false)

func muralla(padre:Node3D)->void:
	rng.seed=27518
	var tramo:=[Vector3(141.21,14.32,551.86),Vector3(143.73,14.71,555.21),Vector3(143.83,14.72,562.82),Vector3(143.67,14.67,572.75),Vector3(153.0,14.37,576.04),Vector3(155.87,13.2,579.91)]
	pared(tramo,1.83)
	repisas(tramo,1.65)
	hiladas(Vector3(143.58,15,551.94),Vector3(143.58,15,572.85),-X)
	guardar(padre,"CantilSur",Vector3(144,8,563),false)
# Dovelas curvas en torno al hueco del canal. La bóveda se prolonga
# hasta el borde interior de la muralla, sobre la lámina de agua.
func arco_del_canal()->void:
	nivel=0
	rng.seed=27317
	var centro:=Vector3(143.61,14.08,532.5)
	var base:=Color("5b5264")
	var oro:=Color("ecb16a")
	var madera:=Color("55253a")
	for j in 19:
		var a:=PI*j/19
		var b:=PI*(j+1)/19
		var i:=Z*cos(a)*4.34+U*sin(a)*3.21
		var l:=Z*cos(b)*4.34+U*sin(b)*3.21
		var v1:=Z*cos(a)*5.1+U*sin(a)*3.96
		var v2:=Z*cos(b)*5.1+U*sin(b)*3.96
		var t:=centro+i
		var q:=centro+l
		var normal:=-(i+l).normalized()
		var piedra_clara:=Color("957c75").lerp(Color("e2c398"),azar(0.1,0.86))
		var grosor:=0.13+azar(0,0.08)+(0.16 if j==9 else 0.0)
		var r:=centro-X*grosor
		cara(t-X*grosor,q-X*grosor,q+X*3.58,t+X*3.58,normal,base,PIEDRA)
		cara(r+i,r+l,r+v2,r+v1,-X,piedra_clara,PIEDRA)
		cara(r+v1,r+v2,r+v2+X*0.4,r+v1+X*0.4,-normal,base,PIEDRA)
		cara(r+i,r+v1,r+v1+X*0.32,r+i+X*0.32,Z,base,PIEDRA)
		cara(r+l,r+v2,r+v2+X*0.32,r+l+X*0.32,-Z,base,PIEDRA)
		# Cerrar el tímpano hasta el dintel horizontal.
		var altura:=18.19
		var c:=Vector3(143.69,altura,t.z)
		var d:=Vector3(143.69,altura,q.z)
		cara(t,q,d,c,-X,base,PIEDRA)
		cara(t+X*3.52,q+X*3.52,d+X*3.52,c+X*3.52,X,base,PIEDRA)
		perfil(t-X*0.247,q-X*0.247,0.075,0.075,madera,ROBLE)
		perfil(t-X*0.292,q-X*0.292,0.034,0.034,oro,METAL)
		perfil(t+X*3.57,q+X*3.57,0.096,0.096,oro,METAL)
	for signo in [-1.,1.]:
		var z:float=532.5+signo*4.86
		var parte:=Vector3(143.47,14.0,z)
		liston(parte-U*0.47,parte+U*4.73,1.09,0.48,-X,base,PIEDRA)
		for i in 8:
			piedra(parte+U*(0.18+i*0.55)-X*0.33,-X,1.08 if i%3 else 1.24,0.52,granito().lightened(0.11))
		var f:Vector3=-signo*Z
		cara(parte+f*0.49,parte+f*0.49+U*4.4,parte+f*0.49+U*4.4+X*3.7,parte+f*0.49+X*3.7,f,base,PIEDRA)
		var farol:=parte+U*2.25-X*0.94
		perfil(parte+U*2.92,farol+U*0.67,0.074,0.074,madera,ROBLE)
		perfil(farol+U*0.69,farol+U*0.38,0.029,0.028,oro,METAL)
		perfil(farol-U*0.31,farol+U*0.31,0.204,0.229,Color("ffd581"),VIDRIO,8)
		for lado in [-1.,1.]:
			var loc:Vector3=farol+U*lado*0.31
			perfil(loc,loc+lado*U*0.12,0.326,0.157,madera,ROBLE,8)
			perfil(loc-U*0.017,loc+U*0.023,0.24,0.24,oro,METAL,8)
		for j in 4:
			var d:Vector3=farol+(X*cos(j*PI/2.)+Z*sin(j*PI/2.))*0.205
			perfil(d-U*0.315,d+U*0.315,0.023,0.023,madera,ROBLE,4)
		hiedra(parte+U*4.04-X*0.403+Z*signo*0.61,-X,1.27,2.01,true)
		hiedra(parte+U*0.7-X*0.46+Z*signo*1.86,-X,2.48,2.49,true)
		hiedra(parte+U*3.42-X*0.088-Z*signo*2.11,-X,1.13,1.12,false)
	# La cara inferior de la pasarela existente está en Y 19,6.
	liston(Vector3(143.86,18.943,526.93),Vector3(143.86,18.943,538.07),1.68,0.49,-X,Color("5c555e"),PIEDRA)
	liston(Vector3(147.07,18.92,527.73),Vector3(147.07,18.92,537.27),1.66,0.43,X,Color("575666"),PIEDRA)
	for lado in [-1.,1.]:
		var z0:float=532.5+4.426*lado
		liston(Vector3(145.36,14.02,z0),Vector3(145.36,19.63,z0),3.54,0.25,-Z*lado,Color("725e68"),PIEDRA)
		liston(Vector3(143.85,15,z0),Vector3(143.85,19.63,z0),0.36,0.24,-X,Color("675764"),PIEDRA)
	for fila in 3:
		for columna in 10:
			var z0:=526.9+1.16*columna+0.45*(fila%2)
			piedra(Vector3(143.55,18.33+0.502*fila,z0),-X,1.14,0.49,granito().lightened(0.073))
	for i in 2:
		var y:=18.14+1.45*i
		liston(Vector3(143.39,y,526.85),Vector3(143.39,y,538.21),0.137,0.37,-X,madera)
		liston(Vector3(143.183,y+0.059,526.83),Vector3(143.183,y+0.059,538.23),0.052,0.044,-X,oro,METAL)
	for signo in [-1.,1.]:
		var z0:float=532.5+2.44*signo
		hiedra(Vector3(143.16,19.45,z0),-X,1.81,1.19,true)
		for z1 in [523.2,525.89,541.84]:
			if signo<0:continue
			hiedra(Vector3(143.74,16.53,z1),-X,1.84,2.35,true)
	# Medallón de luna creciente sobre la clave.
	var p:=centro+U*4.26-X*0.69
	perfil(p+X*0.16,p,0.86,0.79,madera,ROBLE,24)
	perfil(p,p-X*0.067,0.753,0.74,oro,METAL,28)
	perfil(p-X*0.067,p-X*0.077,0.676,0.67,Color("4d306b"),ROBLE,28)
	# Cara opaca bajo la luna y filete continuo, también vistos desde el lago.
	var disco:=v.size()
	punto(p-X*0.084,-X,Color("422264"),ROBLE)
	for j in 28:
		var dir:=Z*cos(j*TAU/28)+U*sin(j*TAU/28)
		punto(p-X*0.084+dir*0.67,-X,Color("592d78"),ROBLE)
		punto(p-X*0.081+dir*0.739,-X,oro,METAL)
	for j in 28:
		var a:=disco+1+2*j
		var b:=disco+1+2*((j+1)%28)
		tri(disco,a,b)
		tri(a,a+1,b)
		tri(a+1,b+1,b)
	for j in 21:
		var a:=PI*(0.91+j*1.18/21.)
		var b:=PI*(0.91+(j+1)*1.18/21.)
		var u:=Z*cos(a)*0.51+U*sin(a)*0.53
		var w:=Z*cos(b)*0.51+U*sin(b)*0.53
		cara(p+u-X*0.099,p+w-X*0.099,p+w+U*(0.002+0.24*sin(PI*(j+1)/21.))-X*0.099,p+u+U*(0.002+0.24*sin(PI*j/21.))-X*0.099,-X,oro,METAL)
	var k:=v.size()
	p+=U*0.23-X*0.135
	punto(p,-X,Color("ffffcc"),VIDRIO)
	for j in 8:
		punto(p+(Z*cos(j*PI/4)+U*sin(j*PI/4))*(0.238 if j%2==0 else 0.073),-X,oro,METAL)
	for j in 8:tri(k,k+1+j,k+1+(j+1)%8)
