extends "res://juego3d/mundo/escarpe.gd"
## Desagüe de la terraza meridional. Dos vuelos separados por una poza.
const NACIMIENTO:=Rect2i(162,576,54,6)
const POZA:=8.14
const REMANSO:=13.0

static func borde(a:float,abajo:bool)->Vector3:
	if abajo:
		return Vector3(162.67+a*1.075,POZA,583.74+0.41*sin(0.91*a)+0.18*cos(2.03*a))
	return Vector3(162.0+a,REMANSO,579.28+0.27*sin(a*1.62)+0.43*sin(a*0.74))

static func tiempo(abajo:bool)->float:
	return sqrt(2.0*((POZA-LAGO) if abajo else (REMANSO-POZA))/G)

static func rumbo(a:float,abajo:bool)->Vector3:
	var lateral:=(0.15 if abajo else 0.42)+0.21*sin(a*2.06)
	return Vector3(lateral,0.0,(2.16 if abajo else 1.79)+0.26*cos(1.55*a)+0.078*cos(7.11*a))

static func curso(a:float,t:float,abajo:bool)->Vector3:
	return borde(a,abajo)+rumbo(a,abajo)*t-U*0.5*G*t*t

func remanso(abajo:bool)->void:
	var filas:=10
	var ancho:=72
	nivel=0
	for j in filas+1:
		for i in ancho+1:
			var a:=i*9.0/ancho
			var p:=borde(a,abajo)
			var q:=Vector3(162.0+a,REMANSO,576.0)
			if abajo:q=Vector3(162.55+a*1.09,POZA,579.33)
			var u:=float(j)/filas
			var v0:=q.lerp(p,u)
			var borde_lateral:=1.0-smoothstep(0.13,1.19,minf(a,9.0-a))
			dato(v0,U,a,(u-1.0)*q.distance_to(p)/rumbo(a,abajo).z,0.0,borde_lateral)
			if j>0 and i>0:cuadricula(v.size()-1,ancho+1)

func hilos(inicio:float,fin:float,abajo:bool,adelanto:float)->void:
	var pasos:=maxi(3,ceili((fin-inicio)*8.0))
	var filas:=15
	for j in filas+1:
		var t:=tiempo(abajo)*1.032*j/filas
		for i in pasos+1:
			var a:=lerpf(inicio,fin,float(i)/pasos)
			var p:=curso(a,t,abajo)+Z*(adelanto*t)
			var dir:=rumbo(a,abajo)
			var normal:=(dir.normalized()*G*t+U*dir.length()).normalized()
			var orla:=1.0-smoothstep(0.0,0.186,minf(a-inicio,fin-a))
			dato(p,normal,a,t,0.25,orla,0.57+0.27*sin(a*7.6) if adelanto==0 else 1.0)
			if j>0 and i>0:cuadricula(v.size()-1,pasos+1)

func velo(inicio:float,fin:float,abajo:bool)->void:
	nivel=0
	hilos(inicio,fin,abajo,0.0)
	nivel=1
	if fin-inicio>1.12:
		for j in 2:
			var a:=lerpf(inicio,fin,0.22+0.49*j)
			hilos(a,a+0.081,abajo,azar(0.09,0.36))
	for j in ceili((fin-inicio)*4.9):
		var p:=curso(azar(inicio,fin),tiempo(abajo),abajo)
		nivel=0 if j%2==0 else 1
		espuma(p+Z*azar(-0.52,0.15),azar(0.38,0.77),azar(0.25,0.65))
		nivel=1 if j%2==0 else 2
		espuma(p+Z*azar(0.28,1.08),azar(0.34,0.82),azar(0.09,0.24))
		for i in 3:
			nivel=1 if i==0 else 2
			gota(p+Z*azar(-0.14,0.5),Z)
	nivel=0

func salida_sur(padre:Node3D)->void:
	rng.seed=28173
	remanso(false)
	velo(0.71,2.26,false)
	velo(2.44,5.59,false)
	velo(6.12,7.14,false)
	remanso(true)
	velo(0.53,1.29,true)
	velo(2.39,4.73,true)
	velo(4.98,6.12,true)
	velo(7.13,7.66,true)
	guardar(padre,"SaltoDelSur",Vector3(167,8,582),true)

func fondo(padre:Node3D)->void:
	rng.seed=28446
	var arriba:=[]
	var abajo:=[]
	for i in 20:
		var a:=9.0*i/19.0
		arriba.append(borde(a,false)-Vector3(0,0.13,0.27))
		abajo.append(borde(a,true)-Vector3(0,0.13,0.25))
	pared(arriba,0.44,1.1)
	pared(abajo,0.49,1.49)
	for p in [Vector3(162.24,13.49,579.21),Vector3(164.31,13.25,579.14),Vector3(167.79,13.29,578.75),Vector3(169.63,13.04,578.72),Vector3(170.62,13.23,579.13)]:
		var r:=0.45 if p.x>164 and p.x<169 else 0.96
		risco(p,Z,r,0.92,2.49,0.74,true)
		risco(p+Z*0.37-U*2.19,Z,1.31*r,1.01,3.65,0.51)
	for p in [Vector3(162.9,8.87,583.9),Vector3(164.63,8.78,584.06),Vector3(167.91,8.22,583.36),Vector3(169.76,8.54,583.58),Vector3(171.55,8.98,584.32),Vector3(172.33,8.45,583.57)]:
		var r:=0.34 if p.x>167 and p.x<169 else 0.82
		risco(p,Z,r,0.99,3.9,0.8,true)
		risco(p+Z*0.81-U*2.95,Z,1.55*r,1.17,3.93,0.36)
	for j in 21:
		var r:=azar(0.29,0.83)
		risco(Vector3(azar(161.92,173.5),3.07+r*0.57,azar(585.27,588.41)),Z,r,r*0.82,1.43,0.31)
	for i in 8:
		risco(Vector3(161.92+i*1.13,azar(14.22,14.68),576.03),Z,azar(1.06,1.42),azar(0.58,0.86),2.76,0.82,i%2==0)
	hiladas(Vector3(153.84,15.01,576.04),Vector3(168.0,15.01,576.04),Z)
	guardar(padre,"CantilPoza",Vector3(167,8,581),false)

# La pendiente acaba en la cabecera de la cascada. Los dos trozos evalúan
# los mismos puntos, normales y coordenadas de espuma en X 192.
static func altura_canal(x:float,z:float)->float:
	var subida:=smoothstep(201.6,210.45,x)
	var curva:=smoothstep(171.0,175.9,x)
	var inicio:=lerpf(579.96,576.66+0.48*sin(x*0.71),curva)
	var orilla:=smoothstep(inicio,582.12,z+0.28*sin(x*1.32))
	var cota:=REMANSO+subida-orilla*(1.07-0.98*subida)
	return cota+curva*(0.05*sin(x*1.02+0.29*z)+0.033*sin(x*0.7-z*1.74))

static func punto_canal(x:float,z:float)->Vector3:
	return Vector3(x,altura_canal(x,z),z)

func canal_alto(padre:Node3D,columna:int)->void:
	var inicio:=171 if columna==7 else 192
	var fin:=192 if columna==7 else 216
	var pasos:=(fin-inicio)*3
	nivel=0
	for j in 20:
		var z:=576.0+6.18*j/19.0
		for i in pasos+1:
			var x:=inicio+i/3.0
			var p:=punto_canal(x,z)
			var dx:=punto_canal(x+0.05,z)-punto_canal(x-0.05,z)
			var dz:=punto_canal(x,z+0.05)-punto_canal(x,z-0.05)
			var orla:=1.0-smoothstep(0.12,1.34,minf(z-576.0,582.12-z)+0.15*sin(x*2.16))
			dato(p,dz.cross(dx).normalized(),z-576.,(170.0-x)*0.39,0.,orla)
			if i>0 and j>0:cuadricula(v.size()-1,pasos+1)
	guardar(padre,"SaltoTerraza"+str(columna),Vector3(0.5*(inicio+fin),13.,579.),true)

func ribera(padre:Node3D,columna:int)->void:
	rng.seed=281100+columna
	var inicio:=171 if columna==7 else 192
	var fin:=192 if columna==7 else 216
	# Pedregal discontinuo entre el agua y las raíces de los cerezos.
	for j in (fin-inicio):
		var x:=inicio+azar(0.09,0.91)+j
		var z:=581.88+0.24*sin(x*1.32)+azar(-0.14,0.11)
		var r:=azar(0.23,0.75)
		var p:=punto_canal(x,z)+U*azar(0.035,0.26)
		risco(p,-Z,r,azar(0.23,0.52),0.88,0.73,j%3==0)
		if j%4==1:
			manojo(p+Z*0.23,X,-Z,0.63,0.25,true)
			risco(p-Z*0.53-U*0.06,-Z,r*0.54,0.23,0.74,0.42)
	if columna==7:
		# La orilla gira aquí hacia el segundo salto.
		for i in 6:
			risco(Vector3(168.91+0.48*i,13.22-0.12*i,579.4+0.39*i),Z,1.21,1.27,5.66,0.84,i%2==1)
		for i in 4:
			risco(Vector3(170.02+0.59*i,12.21-0.17*i,581.91+0.42*i),Z,1.69,1.75,4.59,0.78,i%2==0)
	if columna==8:
		for j in 6:
			risco(Vector3(206.8+j*1.71,14.76,576.08),Z,1.6,0.91,2.32,0.73,true)
	if columna==7:hiladas(Vector3(168.,15.01,576.04),Vector3(186.,15.01,576.04),Z)
	else:hiladas(Vector3(201.,15.01,576.04),Vector3(216.,15.01,576.04),Z)
	guardar(padre,"CornisaCanal"+str(columna),Vector3((inicio+fin)*0.5,12.,581.),false)
