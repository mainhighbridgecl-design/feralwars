extends RefCounted
## Carcasa de la cueva ya existente al pie de las ruinas occidentales.
## El umbral conserva su frente en Z 168. El volumen de contacto lo crea mundo_zonas.
const C:=Vector3(1057.5,30.,156.9)
const P:=Vector3(1057.5,29.86,168.026)
const X:=Vector3.RIGHT
const Y:=Vector3.UP
const Z:=Vector3.BACK
const AZUL:=Color("337cb0")
const CIAN:=Color("80e8f5")
const NIEVE:=Color("e4f7ff")
const ORO:=Color("f6cd78")
var rng:=RandomNumberGenerator.new()

static func bloque(x:int,y:int,z:int)->bool:
	return x>=1047 and x<=1065 and z>=147 and z<=165 and y>=30 and y<=36

func azar(a:float,b:float)->float:return rng.randf_range(a,b)

func p(r,v:Vector3,n:Vector3,t:float,c:Color,clase:=23.)->int:
	return r.punto(v,n,t,1.,11,clase,c)

func cupula(r)->void:
	var n:=48
	var nivel:=[-.83,1.55,2.76,3.14,5.42,5.93,7.41,8.78,9.16]
	var peso:=[1.02,.99,.92,.83,.73,.61,.49,.29,.11]
	var k:int=r.v.size()
	for j in nivel.size():
		var a:float=peso[j]
		for i in n:
			var t:=TAU*i/n
			var dir:=Vector3(cos(t),0.,sin(t))
			var radio:=a*(10.91+.67*cos(7.*t+.53*j)+.26*sin(13.*t)+azar(-.39,.32))
			var altura:float=nivel[j]+.36*sin(6.*t+.27*j)+azar(-.31,.24)
			var v:=C+dir*radio+Y*altura
			v.z-=smoothstep(.58,1.,dir.z)*.91
			var color:=AZUL.lerp(CIAN,azar(.16,.82))
			if j in [3,5,7,8]:color=color.lerp(NIEVE,.79)
			p(r,v,dir*a+Y*(1.-a+.06),1.-a,color)
		if j:r.perfiles.unir(r,k+(j-1)*n,k+j*n,n)
	r.perfiles.tapa(r,k+(nivel.size()-1)*n,n,p(r,C+Y*9.42,Y,1.,NIEVE))

func aguja(r,base:Vector3,fin:Vector3,radio:float,clase:=23.)->void:
	var eje:=(fin-base).normalized()
	var u:=eje.cross(Z if absf(eje.z)<.89 else X).normalized()
	var d:=eje.cross(u)
	var n:=6
	var giro:=azar(.0,1.)
	var luz:=AZUL.lerp(CIAN,azar(.16,.58))
	var sesgo:=azar(-.23,.23)
	var k:int=r.v.size()
	for j in 3:
		for i in n:
			var ang:=giro+TAU*i/n
			var lado:=u*cos(ang)+d*sin(ang)
			var t:float=[.0,.44,.79+sesgo*.4*sin(ang)][j]
			var tam:float=[1.03,.85,.37][j]
			var v:=base.lerp(fin,t)+lado*radio*tam
			p(r,v,lado+eje*t*.36,t,luz.lerp(NIEVE,t*azar(.42,.84)),clase)
		if j:r.perfiles.unir(r,k+(j-1)*n,k+j*n,n)
	r.perfiles.tapa(r,k+2*n,n,p(r,fin,eje,1.,NIEVE,clase))

func arco(r)->void:
	var n:=42
	var m:=8
	var k:int=r.v.size()
	for i in n+1:
		var a:=PI*i/n
		var dir:=Vector3(cos(a),sin(a),0.)
		var caja:=P+Vector3(2.32*dir.x,6.11*dir.y,0.)
		var f:=azar(.88,1.1)
		for j in m:
			var ang:=TAU*j/m
			var radio:=.83*cos(ang)*f+azar(-.062,.062)
			var v:=caja+dir*radio+Z*(.64*sin(ang)-.26+.091*cos(9.*a))
			if j>4:v.z-=2.86
			var color:=AZUL.lerp(CIAN,azar(.18,.77))
			if j==1:color=NIEVE
			p(r,v,dir*cos(ang)+Z*sin(ang),.29+.53*dir.y,color)
		if i:r.perfiles.unir(r,k+(i-1)*m,k+i*m,m)
	# El interior es una superficie cerrada en el mismo punto que el sello antiguo.
	var centro:=p(r,P+Y*2.1+Z*.027,Z,.2,AZUL,24.)
	var previo:=-1
	for i in n+1:
		var a:=PI*i/n
		var v:=P+Vector3(2.17*cos(a),5.97*sin(a),.023)
		var id:=p(r,v,Z,1.,AZUL,24.)
		if i:r.idx.append_array(PackedInt32Array([previo,id,centro]))
		previo=id
	r.idx.append_array(PackedInt32Array([centro,previo,centro+1]))
	for i in 33:
		var a:=.67+1.79*(i+azar(.05,.94))/33.
		var v:=P+Vector3(1.98*cos(a),5.95*sin(a),azar(.16,.29))
		var largo:=azar(.78,1.81) if i%3==0 else azar(.35,.91)
		aguja(r,v,v-Y*largo,azar(.052,.146),26.)

func linea(r,a:Vector3,b:Vector3,ancho:float,color:Color,clase:=25.)->void:
	var n:=(b-a).cross(Z).normalized()*ancho
	var k:=p(r,a-n,Z,.1,color,clase)
	p(r,a+n,Z,.1,color,clase)
	p(r,b-n,Z,.9,color,clase)
	p(r,b+n,Z,.9,color,clase)
	r.cara(k,k+1,k+2,k+3)

func estrella(r)->void:
	var o:=P+Y*2.85+Z*.14
	for i in 6:
		var ang:=TAU*i/6.
		var n:=X*sin(ang)+Y*cos(ang)
		var l:=n.cross(Z)
		linea(r,o+n*.08,o+n*.765,.019,NIEVE)
		for lado in [-1.,1.]:
			linea(r,o+n*.44,o+n*.633+l*lado*.17,.012,CIAN)
		var a:=o+n*.80
		var b:=o+n*1.045
		var c:=o+n*.889
		linea(r,a,c+l*.056,.012,ORO)
		linea(r,b,c+l*.056,.012,ORO)
		linea(r,a,c-l*.056,.012,ORO)
		linea(r,b,c-l*.056,.012,ORO)
	for i in 80:
		var t:=TAU*i/80
		var t2:=t+TAU/80.
		var n:=X*sin(t)+Y*cos(t)
		var l:=X*sin(t2)+Y*cos(t2)
		if i%10<8:linea(r,o+1.16*n,o+1.16*l,.009,CIAN)
		linea(r,o+1.26*n,o+1.26*l,.011,ORO)
		if i%2==0:linea(r,o+1.26*n,o+1.305*n,.009,ORO)

func montar(r)->void:
	rng.seed=611725
	cupula(r)
	arco(r)
	estrella(r)
	for i in 44:
		var a:=TAU*i/44.
		if absf(a-PI*.5)<.3:continue
		var u:=Vector3(cos(a),0.,sin(a))
		var base:Vector3=C+u*azar(8.,9.6)-Y*.62
		var fin:Vector3=base+Y*azar(3.44,6.7)+u*azar(-1.6,.56)
		aguja(r,base,fin,azar(1.02,2.08))
	for lado in [-1.,1.]:
		for i in 13:
			var base:Vector3=P+X*lado*azar(2.09,4.28)+Z*azar(-1.76,.29)-Y*.38
			var fin:Vector3=base+Y*azar(2.,7.3)+X*lado*azar(.26,1.72)-Z*azar(.0,1.17)
			aguja(r,base,fin,azar(.44,1.21))
		for i in 24:
			var base:Vector3=P+X*lado*azar(1.42,3.68)+Z*azar(.0,1.05)-Y*.12
			aguja(r,base,base+Y*azar(.48,1.42)+X*lado*azar(.0,.42),azar(.07,.34),26.)
	for j in 18:
		var a:=azar(.0,TAU)
		var base:Vector3=C+Vector3(cos(a)*5.,5.2,sin(a)*5.)
		aguja(r,base,base+Vector3(azar(-.6,.5),azar(2.2,5.94),azar(-1.,.51)),azar(.47,1.63))
