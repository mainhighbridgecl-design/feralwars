extends "res://juego3d/mundo/saltos.gd"
## Boca occidental del foso y filtración del brazo norte. Cada caída es
## propiedad del sector de la cresta, incluso si la espuma cruza su límite.
const RAMALES:=[
	# X del labio, Z inicial y final, velocidad hacia el oeste, semilla.
	[2148.,406.05,408.23,1.96,412],
	[2148.,408.67,413.14,1.91,177],
	[2148.,414.87,415.96,2.05,543],
	[2157.,385.16,387.04,1.28,715]
]

static func salida(r:Array,z:float)->Vector3:
	var ond:=.11*sin(2.18*z)+.052*cos(z*4.96)
	return Vector3(r[0]-.229-ond,NIVEL,z)

static func corriente(r:Array,z:float)->float:
	return r[3]*(1.+.078*cos(2.32*z)+.045*sin(7.82*z))

static func posicion(r:Array,z:float,t:float,extra:=0.)->Vector3:
	var p:=salida(r,z)
	# Cruzar la arista con una transición corta que entra en el mismo plano del agua.
	if t<0.:
		return p.lerp(Vector3(r[0],NIVEL,z),clampf(-t/.12,0.,1.))
	return p-X*(corriente(r,z)+extra)*t+Z*.086*sin(4.8*z)*t-U*.5*G*t*t

func velo(r:Array,a:float,b:float,extra:=0.)->void:
	var fino:=extra>0.
	var divisiones:=maxi(3,ceili(9.*(b-a)))
	var base:=v.size()
	var comienzo:=0 if fino else -1
	for fila in range(comienzo,24):
		var t:=fila*(.126 if fila<0 else .068)
		for i in divisiones+1:
			var z:=lerpf(a,b,float(i)/divisiones)
			var p:=posicion(r,z,t,extra)
			var normal:=(U*corriente(r,z)-X*G*maxf(0.,t)).normalized()
			var canto:=1.-smoothstep(.0,.185,minf(z-a,b-z))
			var vol:=.46+.24*sin(z*3.5)+.16*cos(z*12.9)
			dato(p,normal,z,t,.25 if fila>=0 else .0,canto,1. if fino else vol)
			if i>0 and fila>comienzo:cuadricula(v.size()-1,divisiones+1)
	if fino:return
	# Dos caras laterales protegen la silueta vista desde la orilla.
	for lado in [0,divisiones]:
		var lateral:=Z*(1 if lado>0 else -1)
		for fila in 24:
			var k:int=base+(fila-comienzo)*(divisiones+1)+lado
			var t:=uv[k].y
			dato(v[k],lateral,uv[k].x,t,.25,.92,.8)
			dato(v[k]+X*(.24-.089*t)-U*.083,lateral,uv[k].x,t,.25,.34,.19)
			if fila>0:cuadricula(v.size()-1,2)

func arrojar(padre:Node3D,rect:Rect2i)->void:
	var foco:=Vector3.ZERO
	for r in RAMALES:
		var origen:=Vector2i(int(r[0]),floori((r[1]+r[2])*.5))
		if not rect.has_point(origen):continue
		foco=Vector3(origen.x-1,9.,origen.y)
		rng.seed=r[4]
		nivel=0
		velo(r,r[1],r[2])
		nivel=1
		for i in ceili((r[2]-r[1])*.92):
			var z:=azar(r[1]+.15,r[2]-.16)
			velo(r,z,z+azar(.049,.142),azar(.145,.38))
		for i in ceili((r[2]-r[1])*5.1):
			var z:=azar(r[1],r[2])
			var p:=posicion(r,z,sqrt(2.*(NIVEL-LAGO+.026)/G))
			nivel=0 if i%2==0 else 1
			espuma(p-X*azar(-.55,.28),azar(.35,.82),azar(.22,.63))
			nivel=2 if i%2 else 1
			espuma(p-X*azar(.36,1.14),azar(.24,.62),azar(.095,.25))
			for j in 5:
				nivel=1 if j==0 else 2
				gota(p-X*azar(-.24,.52),-X)
	if not idx.is_empty():
		# Canal alfa reservado a la variante del foso. El material es opaco.
		for i in c.size():c[i].a=.5
		guardar(padre,"SaltoDelPrado",foco,true)
