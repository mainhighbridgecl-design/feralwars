extends RefCounted
## Tallado por paño, en la misma superficie de dibujo de Estratos.
## La semilla pertenece a la arista en coordenadas de mundo. No depende de la cámara.
const AREA:=Rect2i(1017,-333,441,855)
const UP:=Vector3.UP
const X:=Vector3.RIGHT
const Z:=Vector3.BACK
const VIOLETA:=Color("54436d")
const OCRE:=Color("a69776")
const FRIO:=Color("3a3b55")
const JADE:=Color("206669")
const ORO:=Color("dfaf58")
const MARFIL:=Color("caba94")
var dados:=RandomNumberGenerator.new()

func azar(a:float,b:float)->float:
	return dados.randf_range(a,b)

func unir(r,a:int,b:int,n:int)->void:
	for i in n:
		var j:=(i+1)%n
		r.cara(a+i,a+j,b+i,b+j)

func tapa(r,k:int,n:int,c:int)->void:
	for i in n:r.idx.append_array(PackedInt32Array([k+i,k+(i+1)%n,c]))

# Una costilla sesgada empieza dentro de la pared y se estrecha sobre el talud.
func espolon(r,p:Vector3,u:Vector3,d:Vector3,alto:float,radio:float,vuelo:float,zona:int)->void:
	var n:=dados.randi_range(6,8)
	var fase:=azar(-.44,.44)
	var color:=VIOLETA if zona==8 else (FRIO if zona==10 else OCRE)
	color=color.darkened(azar(.02,.32))
	var sesgo:=u*azar(-.68,.68)-d*azar(.08,.44)
	if zona==8:sesgo+=u*clampf(alto*.18,.0,2.7)*sin(.134*p.x+.097*p.z)
	var filos:=PackedVector3Array()
	var crestas:=PackedFloat32Array()
	var inclinacion:=azar(-.23,.23)
	var k:int=r.v.size()
	for i in n:
		var t:=fase+TAU*(i+azar(-.14,.14))/n
		filos.append((u*(cos(t)*radio)+d*(sin(t)*vuelo))*azar(.84,1.11))
		crestas.append(azar(-.092,.058)+inclinacion*cos(t))
	var quiebre:=azar(.42,.68)
	var niveles:=[.0,.13,quiebre-.054,quiebre,.86,1.]
	var escala:=[.72,1.04,.88,1.0,.74,azar(.32,.63)]
	for j in 6:
		var h:float=niveles[j]
		var o:=p+UP*alto*h+sesgo*h+u*(.11*sin(h*6.1+fase))
		for i in n:
			var a:=filos[i]
			var b:=filos[(i+1)%n]
			var pos:=o+a*float(escala[j])+UP*(crestas[i]*minf(2.4,alto)*h)
			var normal:=(a+.32*b).normalized()+UP*float([-.18,.03,.31,-.17,.29,.82][j])
			r.punto(pos,normal,h,.69+.31*h,zona,14.,color)
		if j>0:unir(r,k+(j-1)*n,k+j*n,n)
	tapa(r,k,n,r.punto(p-UP*.09,-UP,0.,.63,zona,14.,color))
	tapa(r,k+5*n,n,r.punto(p+UP*(alto+.054)+sesgo,UP,1.,1.,zona,14.,color))

func aguja(r,p:Vector3,fin:Vector3,radio:float)->void:
	var eje:=fin-p
	var u:=eje.cross(Z).normalized()
	var d:=eje.normalized().cross(u)
	var giro:=azar(0.,TAU)
	var color:=Color("7453bb").lerp(Color("c67eff"),azar(.0,.65))
	if dados.randf()<.17:color=Color("637ee4")
	var q:=azar(.66,.83)
	for i in 6:
		var a:=u*cos(giro+i*TAU/6.)+d*sin(giro+i*TAU/6.)
		var b:=u*cos(giro+(i+1)*TAU/6.)+d*sin(giro+(i+1)*TAU/6.)
		var n:=(a+b).normalized()
		var k:int=r.v.size()
		var c:=color.darkened(azar(.0,.32))
		for j in 2:
			var t:=q if j else -.04
			var orig:=p+eje*t
			var ancho:=radio*(.83 if j else 1.)
			r.punto(orig+a*ancho,n,t,1.,8,15.,c)
			r.punto(orig+b*ancho,n,t,1.,8,15.,c)
		r.cara(k,k+1,k+2,k+3)
		var normal:=(n+eje.normalized()*.67).normalized()
		r.punto(r.v[k+2],normal,q,1.,8,15.,c.lightened(.11))
		r.punto(r.v[k+3],normal,q,1.,8,15.,c.lightened(.11))
		r.punto(fin,normal,1.,1.,8,15.,c.lightened(.44))
		r.idx.append_array(PackedInt32Array([k+4,k+5,k+6]))

func drusa(r,p:Vector3,u:Vector3,d:Vector3,alto:float)->void:
	var giro:=azar(-.37,.37)
	var num:=dados.randi_range(3,6)
	var ancho:=minf(.83,alto*.168)
	for i in num:
		var t:=float(i)/num
		var signo:=1. if i%2==0 else -1.
		var base:=p+u*(signo*t*ancho*1.11)
		var eje:=UP+d*azar(.18,.51)+u*(giro+signo*t*.71)
		aguja(r,base,base+eje*alto*(1.-t*.78),ancho*(1.-t*.71))

func guirnalda(r,p:Vector3,u:Vector3,d:Vector3,largo:float,zona:int)->void:
	var n:=maxi(4,ceili(largo*3.6))
	var color:=Color("368883") if zona==10 else Color("639342")
	var fase:=azar(-2.,3.)
	var antes:=0
	for i in n+1:
		var t:=float(i)/n
		var o:=p+u*(.154*sin(t*5.+fase))+d*(.32*(1.-exp(-t*21.))+.10*sin(t*6.7))-UP*largo*t
		var a:int=r.punto(o-u*.021,d,t,1.,zona,-2.,color.darkened(.32))
		r.punto(o+u*.021,d,t,1.,zona,-2.,color.darkened(.32))
		if i:r.cara(antes,antes+1,a,a+1)
		antes=a
		if i==0:continue
		var signo:=1. if i%2 else -1.
		var l:=azar(.28,.56)*(1.-.5*t)
		var eje:=(u*signo*azar(.49,1.43)+d*.49-UP).normalized()*l
		var v:=eje.cross(d).normalized()*l*.36
		var tono:=color.lerp(Color("9ed285") if zona==10 else Color("b2bd4a"),azar(.0,.69))
		var k:int=r.v.size()
		r.punto(o,d,t,1.,zona,-2.,tono.darkened(.19))
		r.punto(o+eje*.48+v,d+v*4.,t,1.,zona,-2.,tono)
		r.punto(o+eje*.48+d*l*.16,d+UP*.29,t,1.,zona,-2.,tono.lightened(.13))
		r.punto(o+eje*.47-v,d-v*4.,t,1.,zona,-2.,tono)
		r.punto(o+eje,d,t,1.,zona,-2.,tono.lightened(.18))
		r.idx.append_array(PackedInt32Array([k,k+1,k+2,k+2,k+3,k,k+2,k+1,k+4,k+2,k+4,k+3]))

# Hongos de repisa. El borde fluorescente crece en el frente de la roca.
func repisa(r,p:Vector3,u:Vector3,d:Vector3,tam:float)->void:
	var n:=10
	var k:int=r.v.size()
	var color:=Color("5cd5ed").lerp(Color("ba8afa"),azar(0.,.88))
	var curva:=azar(-.16,.16)
	for j in 5:
		var radio:float=[.21,.95,1.,.83,.12][j]
		var altura:float=[-.19,-.04,.038,.15,.31][j]
		var c:Color=[Color("584685"),color,color,Color("314880"),Color("342354")][j]
		for i in n:
			var t:=TAU*i/n
			var a:=(u*cos(t)+d*.76*sin(t))
			var pos:=p+tam*(d*.39+a*radio+UP*(altura+(curva*cos(t)+.041*sin(t*3.))*radio))
			r.punto(pos,a+UP*(j-1.87),j*.25,1.,10,19.,c)
		if j:unir(r,k+(j-1)*n,k+j*n,n)
	tapa(r,k,n,r.punto(p+d*tam*.39-UP*.26*tam,-UP,.0,1.,10,19.,Color("362f60")))
	tapa(r,k+4*n,n,r.punto(p+d*tam*.39+UP*.34*tam,UP,1.,1.,10,19.,Color("35285b")))

func frente(r,inicio:Vector3i,eje:Vector3i,fuera:Vector3i,h:int,dato:Vector4i)->void:
	var zona:=dato.z
	var u:=Vector3(eje)
	var d:=Vector3(fuera)
	var centro:=inicio+eje*2
	var cima:=Vector3(centro.x*.75,centro.y,centro.z*.75)
	var pie:=cima-UP*h
	dados.seed=hash(Vector4i(centro.x,centro.y,centro.z,fuera.x+fuera.z*3))
	if zona==8 and Vector2(cima.x-1236.,cima.z-306.).length_squared()<387.:return
	if zona==8:
		var exterior:=Vector2(cima.x-1237.5,cima.z-306.).dot(Vector2(d.x,d.z))
		if exterior>45. and (absf(cima.x-1237.5)>91. or absf(cima.z-306.)>96.):return
	# El perfil nevado comparte la pendiente de la sierra. No sembrar
	# bloques individuales en la arista ni invadir los caminos.
	if zona==11 and dato.w%16==3 and h<=10:return
	if dato.w%16==1 and h<=3:return
	if h<=2 and zona==11:return
	var costa:=zona==10 and pie.y<=3.01
	if h<3 and not costa:
		if dato.w%16==1 or dados.randf()>(.14 if h==1 else .32):return
		espolon(r,pie-d*.17-UP*.12+u*azar(-.82,.82),u,d,h*azar(.62,.97),azar(.46,1.27),azar(.32,.76),zona)
		return
	var fuerte:=h>=5
	var torre:=zona==8 and fuerte
	var seno:=sin(.17*cima.x+.068*cima.z+1.63*sin(.091*cima.z)+.61*cos(cima.x*.38))
	var altura:=azar(.66,1.08)
	if fuerte:altura+=maxf(seno,0.)*azar(.18,.58)
	if torre and cima.y>=42.:altura+=.22*maxf(.0,seno+.43)
	var ancho:=azar(1.29,2.16) if fuerte else azar(.78,1.61)
	var fondo:=azar(1.09,1.76) if fuerte else azar(.57,1.16)
	if torre:
		ancho*=1.28
		fondo*=1.12
	var ancla:=pie-UP*.41-d*.46+u*azar(-.47,.47)
	if fuerte or dados.randf()<.75:
		espolon(r,ancla,u,d,altura*h+.37,ancho,fondo,zona)
		if fuerte and dados.randf()<.76:
			var lado:=1. if dados.randf()<.5 else -1.
			espolon(r,ancla+u*lado*ancho*.64+d*.31,u,d,h*azar(.41,.91),ancho*.51,fondo*.71,zona)
	if torre and dados.randf()<.39+.31*seno:
		var tam:=azar(2.2,5.3) if cima.y<42. else azar(3.1,7.4)
		drusa(r,cima-d*.32-UP*azar(.49,1.37),u,d,tam)
	elif zona==8 and h>2 and dados.randf()<.25:
		drusa(r,pie-d*.14-UP*.24,u,d,azar(1.39,3.25))
	elif zona==10:
		if dados.randf()<(.52 if costa or fuerte else .18):
			var q:=pie+UP*azar(.37,.71)*h+d*.17
			for j in dados.randi_range(2,5):
				repisa(r,q+u*azar(-.87,.86)+UP*azar(-.49,.48)-d*.24,u,d,azar(.46,1.15))
		if h>=2 and dados.randf()<.58:
			for j in dados.randi_range(1,3):
				guirnalda(r,cima+u*azar(-1.32,1.32)-d*.14-UP*.024,u,d,minf(h*.91,azar(1.43,5.71)),zona)
	elif zona==11 and h>=3 and seno>.32:
		guirnalda(r,cima-d*.21,u,d,minf(h*.84,azar(1.72,4.61)),zona)

# Fustes acanalados, con el mismo eje y altura de apoyo que sus cajas originales.
func tambor(r,p:Vector3,zona:int,filas:Array,n:int,giro:float,estrias:=false)->void:
	var k:int=r.v.size()
	for j in filas.size():
		var f:Array=filas[j]
		for i in n:
			var t:=giro+TAU*i/n
			var radio:float=f[1]
			var lado:=X*cos(t)+Z*sin(t)
			var normal:=lado
			if estrias:
				if i%3==1:radio*=.927
				normal+=lado.cross(UP)*float([-.48,.0,.48][i%3])
			r.punto(p+lado*radio+UP*float(f[0]),normal,0.,1.,zona,f[3],f[2])
		if j>0:unir(r,k+(j-1)*n,k+j*n,n)
	for i in [0,filas.size()-1]:
		var f:Array=filas[i]
		tapa(r,k+i*n,n,r.punto(p+UP*float(f[0]),UP if i else -UP,1.,1.,zona,f[3],f[2]))

func columna(r,q:Vector2i,dato:Vector4i)->void:
	var p:=Vector3(q.x+1.5,dato.y,q.y+1.5)
	var alto:=float(dato.w>>4)*3.
	var zona:=dato.z
	dados.seed=hash(Vector3i(q.x,dato.y,q.y))
	if q.y==189 and q.x in [1233,1242,1251]:
		# El arco ya lleva su revestimiento tallado. Conservar el núcleo al descargar el hito.
		tambor(r,p,zona,[[.0,1.49,OCRE,16.],[alto,1.49,OCRE,16.]],12,.19)
		return
	var fase:=azar(.0,.31)
	var caliza:=MARFIL.darkened(azar(.015,.16))
	tambor(r,p,zona,[[-.095,1.74,OCRE,16.],[.21,1.73,OCRE,16.],[.34,1.59,caliza,16.],[.48,1.61,caliza,16.],[.64,1.48,OCRE,16.]],8,PI/8.)
	var n:=maxi(1,roundi((alto-1.22)/1.78))
	var paso:=(alto-1.17)/n
	for i in n:
		var y:=.59+i*paso
		var radio:=1.52-.11*i/n
		var c:=caliza.darkened(azar(.0,.134))
		tambor(r,p,zona,[[y,radio*.97,OCRE,16.],[y+.093,radio,c,16.],[y+paso-.069,radio-.02,c,16.],[y+paso,radio*.95,OCRE,16.]],36,fase,true)
	for y in [.66,alto-.71]:
		tambor(r,p,zona,[[y-.16,1.6,ORO,17.],[y-.09,1.62,ORO,17.],[y-.07,1.58,JADE,18.],[y+.085,1.58,JADE,18.],[y+.12,1.62,ORO,17.],[y+.17,1.56,ORO,17.]],16,fase)
	tambor(r,p,zona,[[alto-.58,1.46,OCRE,16.],[alto-.29,1.73,caliza,16.],[alto-.11,1.77,OCRE,16.],[alto,1.58,caliza,16.]],8,PI/8.)
	for j in dados.randi_range(3,7):
		var t:=azar(.0,TAU)
		var d:=X*cos(t)+Z*sin(t)
		guirnalda(r,p+d*1.49+UP*alto,d.cross(UP),d,minf(alto-.24,azar(1.05,4.22)),zona)

static func fragmento(c:Array,tabla:Dictionary)->bool:
	if (int(c[7])&3)!=3:return false
	var rgb:=Vector3i(c[4],c[5],c[6])
	if rgb not in [Vector3i(176,170,150),Vector3i(170,164,142),Vector3i(150,80,220),Vector3i(190,110,255)]:return false
	var q:=Vector2i(floori(float(c[0])/3.)*3,floori(float(c[2])/3.)*3)
	if not tabla.has(q):return false
	var h:Vector4i=tabla[q]
	if h.z not in [8,10,11]:return false
	if h.z==8 and rgb.z>200:return false # Las esquirlas del cráter las dibuja Amatista.
	return true

func restos(r,c:Array)->void:
	var lado:=float(c[3])
	var p:=Vector3(c[0]+lado*.5,c[1]-.085,c[2]+lado*.5)
	var q:=Vector2i(floori(float(c[0])/3.)*3,floori(float(c[2])/3.)*3)
	var suelo:Vector4i=r.mapa[q]
	dados.seed=hash(p)
	var giro:=azar(.0,TAU)
	var dir:=X*cos(giro)+Z*sin(giro)
	if c[6]>200:
		drusa(r,p,dir,dir.cross(UP),lado*azar(.81,1.55))
		return
	var color:=OCRE.lerp(MARFIL,azar(.0,.49))
	if dados.randf()<.49:
		espolon(r,p,dir,dir.cross(UP),lado*.59,lado*.73,lado*.46,suelo.z)
	else:
		var m:=lado*.48
		tambor(r,p,suelo.z,[[.0,m*1.37,OCRE,16.],[m*.54,m*1.34,color,16.],[m*.69,m*1.22,OCRE,16.],[m*.72,m,JADE,18.],[m*.91,m,JADE,18.],[m,m*1.05,color,16.],[m*1.13,m*.91,OCRE,16.]],8,giro)
		if lado>.63:espolon(r,p+dir*lado*.61,dir,dir.cross(UP),lado*.37,lado*.25,lado*.32,suelo.z)
