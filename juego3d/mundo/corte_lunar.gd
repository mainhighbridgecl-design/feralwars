extends "res://juego3d/mundo/portico.gd"
## Miraluna. Un mismo juego de aleros curvos, celosías y lunas de latón
## en las cuatro puertas, la fuente central y los barrios del palacio.
const NOCHE:=Color("191e41")
const INDIGO:=Color("343565")
const TINTA:=Color("382442")
const ESMALTE:=Color("167877")
const AGUAMARINA:=Color("54cbb9")
const NACAR:=Color("ffeac6")
const AZAFRAN:=Color("e9994a")
const OCASO:=Color("902d51")
const JASPE:=Color("6a418a")
const CLARO:=Color("ffdd89")
const TEJAS:=[Color("274b75"),Color("2d6363"),Color("544574"),Color("30547c")]
const ACENTOS:=[Color("386fb1"),Color("0f9490"),Color("975488"),Color("744aa7")]
const EJE_OESTE:=Vector3(145.6,15,499.5)
var catalogo:={}
var urbe:Node3D

static func compatible(p:Dictionary)->bool:
	var puertas:={}
	var salones:=0
	var casas:=0
	var torres:=0
	var palacio:=false
	var fuente:=false
	var luna:=false
	var palomas:=0
	var torre_viajes:=false
	for q in p.piezas:
		match str(q.t):
			"puerta":
				var sitio:=Vector3(q.p[0],q.p[1],q.p[2])
				var rumbo:=Z.rotated(U,q.g)
				if sitio.distance_to(rumbo*73.4+(Z*.5 if absf(rumbo.x)>.9 else Vector3.ZERO))>.002:return false
				puertas[sitio]=true
			"torre":
				torres+=1
				if is_equal_approx(q.p[0],21.6) and q.p[2]==58 and q.p[1]==0 and q.h==14 and is_equal_approx(q.r,2.4):torre_viajes=true
			"paloma":
				var radio:=Vector2(q.p[0]-21.6,q.p[2]-58.).length()
				if q.p[1]<14 or q.p[1]>16.61 or radio<3. or radio>9.:return false
				palomas+=1
			"casa":casas+=1
			"salon":
				salones+=1
				if q.p[0]==0 and q.p[1]==3 and q.p[2]==-55 and q.w==44 and q.d==18 and q.h==13:palacio=true
			"fuente":fuente=q.r==7 and Vector3(q.p[0],q.p[1],q.p[2]).is_zero_approx()
			"luna":
				if q.p[0]==0 and q.p[1]==27 and q.p[2]==0 and is_equal_approx(q.r,5.6):luna=true
	return palomas==10 and torre_viajes and puertas.size()==4 and torres==29 and salones==15 and casas==38 and fuente and palacio and luna

func colocar(clave:String,nombre:String,origen:Vector3,giro:=0.,alcance:=80.,centro:=Vector3.ZERO)->void:
	var pieza:MeshInstance3D
	if not catalogo.has(clave):
		instalar(urbe,nombre,centro,alcance)
		pieza=urbe.get_node(nombre)
		catalogo[clave]=pieza.mesh
	else:
		pieza=MeshInstance3D.new()
		pieza.mesh=catalogo[clave]
		pieza.name=nombre
		pieza.material_override=material
		urbe.add_child(pieza)
	pieza.transform=Transform3D(Basis(U,giro),origen)
	pieza.visibility_range_end=alcance
	pieza.extra_cull_margin=.38

func vestir(ciudad:Node3D,p:Dictionary)->void:
	urbe=ciudad
	material=ciudad._oeste
	rng.seed=442504
	var arcos:=0
	var torres:=0
	var viviendas:=0
	var salones:=0
	for q in p.piezas:
		if q.t not in ["puerta","casa","torre","salon"]:continue
		var o:=Vector3(q.p[0],q.p[1],q.p[2])
		var giro:=float(q.get("g",0.))
		match str(q.t):
			"puerta":
				# El arco exterior del oeste ya está en PortalLunar.
				if o.x> -73.:
					if not catalogo.has("portico"):portal()
					colocar("portico","ArcoLunar"+str(arcos),o,giro+PI/2,90.,EJE_OESTE)
				if not catalogo.has("interior"):contraportada()
				colocar("interior","UmbralLunar"+str(arcos),o,giro+PI,90.)
				arcos+=1
			"torre":
				if o.is_zero_approx():continue
				var oeste:=o.x< -73. and o.z<11.
				var clave:="torre_%s_%s_%s"%[q.r,q.h,oeste]
				if not catalogo.has(clave):galeria(q.r,q.h,oeste)
				colocar(clave,"MiradorLunar"+str(torres),o,0.,150.)
				torres+=1
			"casa":
				var estilo:=posmod(roundi(o.x*1.6+o.z*3.1)+viviendas,4)
				var clave:="casa_%d_%d"%[estilo,int(q.a)]
				if not catalogo.has(clave):hogar(estilo,q.a==1)
				colocar(clave,"CasaLunar"+str(viviendas),o,giro)
				viviendas+=1
			"salon":
				if q.w==44:
					palacio()
					colocar("alcazar","PalacioLunar",o,giro,150.)
				else:
					var clave:="patio_%s_%s_%s"%[q.w,q.h,q.d]
					if not catalogo.has(clave):sala(q.w,q.d,q.h)
					colocar(clave,"SalonLunar"+str(salones),o,giro,115. if q.h>8. else 80.)
					salones+=1
	palomares(p)
	filigrana()
	colocar("fuente","FuenteDelCielo",Vector3.ZERO,0.,95.)
	astrolabio()
	colocar("cielo","AstrolabioLunar",U*27.,0.,150.)
	urbe=null

# Las curvas y los aros tienen espesor. El signo del frente decide el orden
# de los triángulos incluso al mirar el arco desde dentro de la ciudad.
func arco(o:Vector3,t:Vector3,u:Vector3,r:float,ancho:float,tono:Color,tipo:=METAL,cuantos:=28,desde:=0.,hasta:=TAU)->void:
	var f:=t.cross(u).normalized()
	var a:=t*cos(desde)+u*sin(desde)
	for j in range(1,cuantos+1):
		var q:=lerpf(desde,hasta,float(j)/cuantos)
		var b:=t*cos(q)+u*sin(q)
		cara(o+a*(r-ancho),o+a*r,o+b*r,o+b*(r-ancho),f,tono,tipo)
		a=b

func moneda(o:Vector3,t:Vector3,f:Vector3,r:float,tono:Color,tipo:=ROBLE,lados:=20)->void:
	var k:=v.size()
	punto(o,f,tono,tipo)
	for i in lados:
		var a:=TAU*i/lados
		punto(o+r*(t*cos(a)+U*sin(a)),f,tono,tipo)
	for i in lados:tri(k,k+i+1,k+1+(i+1)%lados)

func creciente(o:Vector3,t:Vector3,f:Vector3,r:float,tono:Color)->void:
	# Las dos curvas coinciden en las puntas. No tapar el fondo con un disco.
	var ult:=0
	for i in 21:
		var a:=lerpf(.766,TAU-.766,i/20.)
		var d:=t*cos(a)+U*sin(a)
		var k:=v.size()
		punto(o+r*d,(f+d*.37).normalized(),tono,METAL)
		if i>0 and i<20:
			var q:=lerpf(1.115,TAU-1.115,i/20.)
			var e:=t*(.38+.777*cos(q))+U*.777*sin(q)
			punto(o+r*e+f*r*.047,f,tono.lightened(.15),METAL)
		if i>1:tri(ult,ult+1,k)
		if i>0 and i<20:tri(ult+int(i>1),k,k+1)
		ult=k
	estrella(o+t*r*.44+f*.009,t,f,r*.32,CLARO)

func luna_de_piedra(o:Vector3,t:Vector3,f:Vector3,r:float,luz:=false)->void:
	moneda(o,t,f,r,TINTA)
	arco(o+f*.011,t,U,r,.079*r,MIEL)
	arco(o+f*.018,t,U,r*.825,.045*r,AGUAMARINA)
	creciente(o+f*.027,t,f,r*.676,CLARO if luz else LATON)
	nivel=2
	for j in 8:
		var a:=TAU*j/8.
		estrella(o+(t*cos(a)+U*sin(a))*r*.857+f*.047,t,f,.079*r,NACAR)
	nivel=0

func linterna(q:Vector3,radio:float,alto:float)->void:
	var base:=q-U*alto*.49
	var cima:=q+U*alto*.49
	perfil(base,cima,radio,radio,CLARO,VIDRIO,8)
	perfil(cima,cima+U*radio*.83,radio*1.43,radio*.29,INDIGO,ROBLE,8)
	perfil(base-U*radio*.51,base,radio*.41,radio*1.09,OCASO,ROBLE,8)
	nivel=1
	for a in [base,cima]:
		perfil(a-U*.034,a+U*.038,radio*1.14,radio*1.14,LATON,METAL,8)
	for j in 4:
		var b:=Z.rotated(U,j*PI*.5)*radio
		perfil(base+b,cima+b,.014,.014,TINTA,ROBLE,4)
	nivel=2
	perfil(base-U*radio*.51,base-U*(radio+.29),.048,.02,OCASO,ROBLE,6)
	nivel=0

# Tejas curvadas hacia arriba en los dos extremos y sombra en el intradós.
func cubierta(o:Vector3,mitad:float,fondo:float,caida:float,color:Color,acento:Color)->void:
	var tramos:=clampi(roundi(mitad*3.),8,20)
	var alza:=clampf(mitad*.111,.225,.59)
	for i in tramos:
		var a:=-1.+2.*i/tramos
		var b:=-1.+2.*(i+1)/tramos
		var p:=o+X*a*mitad+U*alza*pow(a,4.)
		var q:=o+X*b*mitad+U*alza*pow(b,4.)
		var d:=Z*fondo-U*caida
		var fin:=p+d
		var fin2:=q+d
		nivel=0
		cara(p,q,fin2,fin,U,color.lightened(.042*(i%2)),ROBLE)
		cara(p-U*.115,q-U*.115,fin2-U*.115,fin-U*.115,-U,TINTA,ROBLE)
		liston(fin-U*.118,fin2-U*.118,.244,.136,Z,acento)
		liston(fin+U*.018+Z*.045,fin2+U*.018+Z*.045,.059,.18,Z,MIEL,METAL)
		nivel=1
		perfil(p+U*.021,fin+U*.021,.046,.051,color.lightened(.19),ROBLE,5)
		nivel=2
		clavo((fin+fin2)*.5-U*.104+Z*.084,Z,.061)
		if i==0 or i==tramos-1:
			var j:=p if i==0 else q
			var t:=-X if i==0 else X
			nivel=0
			liston(j-U*.09,j+d-U*.09,.232,.124,t,color)
			perfil(j,j+d,.057,.071,MIEL)
			var punta:=j+d+t*.196+U*.25
			perfil(j+d-U*.17,punta,.104,.027,LATON)
			nivel=1
			estrella(punta+Z*.081,X,Z,.122,CLARO)
	nivel=0

func contraportada()->void:
	var f:=Z*1.92
	var q:=f+U*4.99
	liston(q-X*2.65,q+X*2.65,1.63,.26,Z,NOCHE)
	luna_de_piedra(q+Z*.151,X,Z,.912,true)
	for lado in [-1.,1.]:
		var t:Vector3=X*lado
		var p:=f+U*4.058
		for j in range(1,14):
			var a:=PI*.5*j/13.
			var b:=f+U*(3.04+1.018*cos(a))+t*2.59*sin(a)
			nivel=0
			liston(p,b,.189,.244,Z,VERDE)
			nivel=1
			perfil(p+Z*.133,b+Z*.133,.028,.028,MIEL)
			p=b
		nivel=0
		for y in [-.624,.626]:liston(q+U*y+Z*.15+t*.67,q+U*y+Z*.15+t*2.64,.064,.05,Z,LATON,METAL)
		for i in 3:
			estrella(q+Z*.167+t*(1.25+.481*i),X,Z,.233 if i==1 else .1,MIEL)
		var apoyo:=f+t*4.06
		for x in [-1.15,1.15]:
			liston(apoyo+X*x+U*.65,apoyo+X*x+U*5.9,.239,.26,Z,ESMALTE)
			nivel=1
			liston(apoyo+X*x+U*.66+Z*.14,apoyo+X*x+U*5.87+Z*.14,.05,.035,Z,MIEL,METAL)
			nivel=0
		var l:=apoyo+U*3.31+Z*.406
		liston(l+U*.61-Z*.59,l+U*.61+Z*.104,.11,.145,X,CAOBA)
		perfil(l+U*.42,l+U*.64,.033,.033,MIEL)
		linterna(l,.205,.68)
		liston(apoyo+U*2.16-Z*.37,apoyo+U*2.16,.663,.663,X,TINTA)
		luna_de_piedra(apoyo+U*2.16,X,Z,.55)
	cubierta(Vector3(0,6.523,1.73),5.21,.745,.249,CERAMICA,VERDE)

# Tambor de la torre. Los vanos siguen la orientación de las cuatro luces
# originales y las bandas siguen la conicidad del chapitel de insignias.gd.
func galeria(r:float,h:float,oeste:bool)->void:
	var repisa:=U*(h-.56)
	var palatina:=h>=14.
	var rep:=r+.68 if palatina else r+.535
	var esmalte:=JASPE if palatina else VERDE
	var cantidad:=16 if r<=4.2 else 24
	nivel=0
	perfil(repisa-U*.09,repisa+U*.123,r+.09,rep,NOCHE,ROBLE,cantidad)
	perfil(repisa+U*.123,repisa+U*.21,rep,rep,MIEL,METAL,cantidad)
	perfil(repisa+U*.21,repisa+U*.54,rep-.061,rep-.061,esmalte,ROBLE,cantidad)
	perfil(repisa+U*.54,repisa+U*.606,rep,rep,LATON,METAL,cantidad)
	for i in cantidad:
		var f:=Z.rotated(U,TAU*(i+.5)/cantidad)
		var t:=U.cross(f)
		var q:=repisa+f*(rep*cos(PI/cantidad))
		nivel=1
		liston(q-U*.54-f*(rep-r+.07),q+U*.125,.21,.205,t,CAOBA)
		if i%2==0:estrella(q+U*.37,t,f,.153,MIEL)
		if i%2==1:
			nivel=2
			clavo(q+U*.37,f,.083)
		if i%4==0 and h>9.:
			nivel=1
			var g:=q-U*.46+f*.13
			perfil(g,g+U*.61,.023,.023,LATON)
			linterna(g-U*.34,.155,.44)
	nivel=0
	for altura in [.14,.461,.806]:
		var y:float=h+.4+altura*r*1.9
		var a:float=(r+.54)*pow(1.-altura,1.19)+.077
		perfil(U*y,U*(y+.074),a,a-.042,MIEL,METAL,32)
		nivel=1
	for j in 4:
		var f:=Z.rotated(U,(j+.5)*PI*.5)
		var t:=U.cross(f)
		if oeste and f.x<0:continue
		nivel=0
		var q:=f*(r+.418)+U*(h*.62)
		liston(q-U*.79,q+U*.47,1.31,.45,f,NOCHE)
		liston(q-U*.69+f*.244,q+U*.47+f*.244,.84,.04,f,CLARO,VIDRIO)
		var tope:=q+U*.47
		moneda(tope+f*.232,t,f,.42,CLARO,VIDRIO,16)
		arco(tope+f*.251,t,U,.647,.231,NOCHE,ROBLE,12,0.,PI)
		var pie:=q-U*.78
		liston(pie-t*.811,pie+t*.811,.169,1.076,f,esmalte)
		nivel=1
		arco(tope+f*.264,t,U,.553,.053,LATON,METAL,12,0.,PI)
		liston(tope+U*.424+f*.302,pie+f*.302,.079,.062,f,TINTA)
		liston(tope-t*.5+f*.302,tope+t*.5+f*.302,.078,.064,f,TINTA)
		for lado in [-1.,1.]:
			var b:Vector3=t*lado*.526+f*.255
			liston(pie+b,tope+b,.066,.06,f,MIEL,METAL)
		nivel=2
		estrella(tope+f*.35,t,f,.161,CLARO)
		if not palatina and j%2==0:
			for lado in [-1.,1.]:
				var ramita:=pie+f*.488+t*float(lado)*.58
				for k in 7:
					var b:=ramita+U*(-.143*k)+t*(.084*sin(k*1.9))
					hoja(b,-U*.294+t*(.169 if k%2 else -.171),f,.127,Color("4a965a"))
	nivel=0

func puerta(o:Vector3,w:float,y:float,tono:Color)->void:
	# Hojas dobles, bisagras y dos aldabas de aro. +Z mira a la calle.
	for lado in [-1.,1.]:
		var t:Vector3=X*lado
		var centro:=o+t*w*.5
		liston(centro,centro+U*y,w-.013,.105,Z,tono)
		liston(o+t*(w+.068),o+t*(w+.068)+U*y,.193,.227,Z,NOCHE)
		liston(o+t*(w-.022)+Z*.074,o+t*(w-.022)+Z*.074+U*y,.039,.06,Z,LATON,METAL)
		nivel=1
		for j in [0.1,.775]:
			var b:Vector3=centro+U*y*j+Z*.072
			liston(b-t*(w*.46),b+t*(w*.46),.082,.043,Z,MIEL,METAL)
		var manilla:=centro-t*(w*.243)+U*y*.468+Z*.091
		moneda(manilla,X,Z,w*.188,TINTA)
		arco(manilla+Z*.057-U*.056,X,U,w*.128,w*.032,MIEL,METAL,14)
		clavo(manilla+Z*.074+U*(w*.092),Z,.047*w+.017)
		nivel=2
		for j in 4:
			var b:=centro+t*(j-1.5)*w*.229+Z*.058
			liston(b,b+U*y,.014,.012,Z,TINTA)
		estrella(centro+U*y*.674+Z*.077,X,Z,w*.19,MIEL)
		nivel=0

func hogar(i:int,alta:bool)->void:
	var tono:Color=TEJAS[i]
	var acento:Color=ACENTOS[i]
	var altura:=5.6 if alta else 4.
	puerta(Z*3.413,.665,2.75,Color("613548") if i%2 else Color("744030"))
	cubierta(U*3.645+Z*3.124,2.51,1.196,.443,tono,acento)
	nivel=0
	liston(Vector3(-2.87,altura+.082,3.61),Vector3(2.87,altura+.082,3.61),.087,.084,Z,LATON,METAL)
	for lado in [-1.,1.]:
		var t:Vector3=X*lado
		var p:=t*1.59+Z*3.266
		nivel=0
		liston(p-X*.544+U*2.563,p+X*.544+U*2.563,.108,.29,Z,acento)
		for a in [-.552,.552]:
			var b:Vector3=p+X*a
			liston(b+U*1.024,b+U*2.51,.128,.067,Z,tono)
		nivel=1
		var b:=t*2.217+Z*3.17
		liston(b+U*2.524,b+Z*.827+U*3.139,.116,.144,t,CAOBA)
		for j in range(1,4):
			var h:=U*(1.103+j*.387)
			liston(p+h-X*.42,p+h+X*.42,.035,.035,Z,TINTA)
		var rama:=p+Z*.288+U*1.032
		nivel=2
		for j in 6:
			var flor:=rama+t*(.146*j-.369)+U*(.072*sin(4.*j))
			hoja(flor-U*.079,t*.138+U*.169,Z,.102,Color("4e8957"))
			moneda(flor+U*.103+Z*.06,X,Z,.06,Color("ffbda8") if i%2 else Color("ffda74"),FLOR,6)
		nivel=0
	var sello:=U*3.153+Z*4.571
	liston(sello-Z*.269,sello,.278,.14,X,NOCHE)
	luna_de_piedra(sello,X,Z,.351)
	if alta:
		liston(Vector3(-2.39,3.812,3.51),Vector3(2.39,3.812,3.51),.138,.893,Z,NOCHE)
		liston(Vector3(-2.39,4.48,3.933),Vector3(2.39,4.48,3.933),.083,.14,Z,MIEL,METAL)
		for j in range(-6,7):
			var b:=Vector3(.39*j,3.81,3.915)
			liston(b,b+U*.65,.077,.091,Z,acento)
			nivel=1
			if j<6:liston(b+U*.086,b+X*.389+U*.616,.039,.053,Z,NOCHE)
			nivel=0
	nivel=1
	for lado in [-1.,1.]:
		var f:Vector3=X*lado
		var cornisa:=f*3.112+U*(altura+.037)
		liston(cornisa-Z*3.58,cornisa+Z*3.58,.132,.131,f,acento)
	nivel=0

func sala(w:float,d:float,h:float)->void:
	var z:=Z*(d*.5)
	var alto:=h>=8.
	var color:=JASPE if alto else ESMALTE
	puerta(z+Z*.26+U*.285,1.23,2.914,CAOBA)
	cubierta(z+U*4.149,2.635,1.132,.406,INDIGO,color)
	luna_de_piedra(z+U*3.639+Z*1.248,X,Z,.436,true)
	var ancho:=w*.494
	for lado in [-1.,1.]:
		var t:Vector3=X*lado
		var viga:=z+t*ancho
		liston(viga+Z*.236+U*.69,viga+Z*.236+U*(h-.16),.241,.172,Z,color)
		liston(viga+Z*.337+U*.69,viga+Z*.337+U*(h-.16),.038,.041,Z,LATON,METAL)
		var dintel:=z+t*1.533+Z*.396
		liston(dintel+U*.302,dintel+U*3.728,.192,.208,Z,color)
		liston(dintel+U*2.935,dintel+U*3.491+Z*.65,.137,.148,t,TINTA)
		if w>=12.:
			var o:=z+Z*.225+U*(h-1.592)+t*minf(ancho-1.96,4.36)
			moneda(o,X,Z,.91,NOCHE)
			moneda(o+Z*.04,X,Z,.686,CLARO,VIDRIO)
			arco(o+Z*.079,X,U,.794,.068,LATON)
			nivel=1
			for i in range(-1,2):
				var a:=X*.342*i
				var b:=U*sqrt(.51-a.length_squared())
				liston(o+Z*.1+a-b,o+Z*.1+a+b,.06,.069,Z,TINTA)
			liston(o+Z*.127-X*.72,o+Z*.127+X*.72,.052,.047,Z,TINTA)
			nivel=0
		nivel=1
		for j in range(1,ceili(ancho)):
			var p:=z+t*j+U*(h-.19)
			liston(p+U*.36+Z*.53,p-U*.311,.156,.12,t,TINTA)
			nivel=2
			estrella(p+Z*.488,X,Z,.084,MIEL)
			nivel=1
		nivel=0
	cubierta(z+U*(h+.483),ancho+.422,.662,.28,CERAMICA,color)

# El palacio arranca en la terraza de cota +3. La portada original se
# conserva detrás de las dos hojas y se respetan los huecos de los pendones.
func palacio()->void:
	var p:=Z*11.783
	var dintel:=p+U*4.39
	var cielo:=p+U*6.245
	puerta(p,1.15,4.374,Color("53243d"))
	liston(dintel-X*1.489,dintel+X*1.489,.206,.293,Z,NOCHE)
	# Vidriera radial de la luna en cuarto creciente.
	moneda(cielo,X,Z,1.69,NOCHE,ROBLE,40)
	for i in 16:
		var a:=TAU*i/16.
		var b:=TAU*(i+1)/16.
		var luz:Color=[Color("69dfce"),Color("5978c5"),Color("be90f3"),CLARO][i%4]
		var eje:=X*cos(a)+U*sin(a)
		var fin:=X*cos(b)+U*sin(b)
		var o:=cielo+Z*.04
		cara(o+eje*.977,o+eje*1.487,o+fin*1.487,o+fin*.977,Z,luz,VIDRIO)
		liston(o+Z*.024+eje*.97,o+Z*.024+eje*1.541,.058,.037,Z,LATON,METAL)
	arco(cielo+Z*.081,X,U,1.58,.11,MIEL,METAL,48)
	luna_de_piedra(cielo+Z*.081,X,Z,1.016,true)
	# Alero doble y cuerpo superior de la galería sobre el arco de entrada.
	cubierta(Z*10.201+U*9.34,4.414,2.393,.655,INDIGO,ESMALTE)
	liston(Vector3(-3.31,8.176,11.842),Vector3(3.31,8.176,11.842),.496,.293,Z,OCASO)
	liston(Vector3(-3.31,8.48,11.856),Vector3(3.31,8.48,11.856),.16,.34,Z,NOCHE)
	for j in range(-5,6):
		var a:=Vector3(j*.602,8.19,12.038)
		estrella(a,X,Z,.171 if (j%2)==0 else .086,MIEL)
	liston(Vector3(-4.114,10.949,9.495),Vector3(4.114,10.949,9.495),3.47,1.525,Z,NOCHE)
	for j in range(-5,6):
		var o:=Vector3(j*.713,9.583,10.336)
		liston(o,o+U*2.612,.55,.122,Z,CLARO if abs(j)%2 else Color("ffa968"),VIDRIO)
		nivel=1
		for y in [.207,.532,2.06,2.397]:
			var a:Vector3=o+U*y+Z*.092
			liston(a-X*.28,a+X*.28,.063,.071,Z,TINTA)
		nivel=2
		estrella(o+U*1.277+Z*.104,X,Z,.226,OCASO)
		nivel=0
	cubierta(Z*9.07+U*13.716,5.43,2.818,.866,CERAMICA,VERDE)
	cubierta(Z*8.86+U*13.481,20.37,1.221,.574,CERAMICA,ESMALTE)
	for lado in [-1.,1.]:
		var t:Vector3=X*lado
		# Machones de la portada con basas octogonales y petos de cerámica.
		for distancia in [1.374,2.85]:
			var poste:Vector3=p+t*distancia+Z*.193
			var alto:=4.48 if distancia<2. else 8.693
			perfil(poste,poste+U*alto,.213,.188,CAOBA,ROBLE,10)
			for h in [.05,.62,alto-.724,alto-.378]:
				var k:Vector3=poste+U*h
				perfil(k,k+U*.181,.312,.287,NOCHE,ROBLE,8)
				perfil(k+U*.182,k+U*.259,.294,.303,MIEL,METAL,8)
			perfil(poste+U*.144,poste+U*.702,.371,.32,INDIGO,ROBLE,8)
			perfil(poste+U*(alto-.334),poste+U*alto,.25,.39,INDIGO,ROBLE,8)
			nivel=1
			liston(poste+Z*.21+U*.87,poste+Z*.21+U*(alto-.769),.047,.047,Z,MIEL,METAL)
			nivel=0
		var lucerna:=p+t*2.083+U*3.45+Z*.46
		liston(lucerna+U*.915-Z*.658,lucerna+U*.915+Z*.17,.155,.158,t,NOCHE)
		linterna(lucerna,.322,1.09)
		for j in 4:
			estrella(p+t*2.096+U*(5.2+j*.672),X,Z,.253 if j%2==0 else .143,CLARO)
		for w in [.225,.91]:
			liston(p+U*w+t*1.33,p+U*w+t*3.22,.092,.224,Z,LATON,METAL)
		# Corredores con barandal calado a ambos lados del salón central.
		var ala:=Z*9.288+U*8.3
		var fin:=ala+t*18.84
		var inicio:=ala+t*3.32
		liston(inicio,fin,.291,1.41,Z,INDIGO)
		liston(inicio+Z*.723,fin+Z*.723,.081,.106,Z,LATON,METAL)
		liston(inicio+U*.91+Z*.632,fin+U*.91+Z*.632,.128,.17,Z,VERDE)
		liston(inicio+U*.985+Z*.632,fin+U*.985+Z*.632,.052,.21,Z,MIEL,METAL)
		for k in range(1,7):
			var a:=ala+t*(3.28+k*2.346)
			liston(a,a+U*4.6,.267,.372,Z,CAOBA)
			liston(a+U*3.594,a+U*4.39+t*.785,.209,.224,Z,INDIGO)
			liston(a+U*3.594,a+U*4.39-t*.785,.209,.224,Z,INDIGO)
			if k<6:
				var vitral:=a+t*1.168-U*.03-Z*.227
				liston(vitral,vitral+U*3.15,1.007,.104,Z,TINTA)
				liston(vitral+U*.542+Z*.075,vitral+U*3.+Z*.075,.77,.062,Z,CLARO,VIDRIO)
				nivel=1
				liston(vitral+U*.542+Z*.142,vitral+U*3.+Z*.142,.081,.058,Z,TINTA)
				liston(vitral+U*2.52+Z*.142-X*.404,vitral+U*2.52+Z*.142+X*.404,.065,.066,Z,TINTA)
				nivel=0
		for k in range(20):
			var a:=inicio.lerp(fin,k/19.)+Z*.61
			liston(a,a+U*.93,.087,.114,Z,NOCHE)
			if k<19:
				nivel=1
				liston(a+U*.236,a+t*.816+U*.875,.052,.06,Z,OCASO)
				liston(a+U*.875,a+t*.816+U*.236,.052,.06,Z,OCASO)
				nivel=0
		for j in range(1,4):
			var a:=ala+t*(6.07+j*3.286)
			liston(a-U*.975-Z*.321,a+Z*.54,.221,.238,t,CAOBA)
			linterna(a+Z*.616-U*.84,.255,.753)
		liston(Vector3(0,4.735,9.085)+t*8.13,Vector3(0,4.735,9.085)+t*19.25,.18,.221,Z,VERDE)
		for j in 7:
			var q:=Vector3(0,4.708,9.279)+t*(8.35+1.71*j)
			estrella(q,X,Z,.18,MIEL)
	nivel=0

# La fuente retiene la lámina de agua, la boca y las ocho trayectorias.
func filigrana()->void:
	for a in [[.031,.125,7.162,NOCHE],[.148,.207,7.175,MIEL],[.733,.808,7.175,LATON],[.81,.887,7.161,ESMALTE],[1.061,1.185,1.833,MIEL],[2.81,2.926,1.835,MIEL],[3.076,3.145,3.329,ESMALTE],[3.151,3.231,3.361,LATON]]:
		perfil(U*a[0],U*a[1],a[2],a[2],a[3],METAL,64)
	for i in 48:
		var a:=TAU*i/48.
		var f:=Z.rotated(U,a)
		var t:=U.cross(f)
		var b:=f*7.123+U*.467
		liston(b-t*.466,b+t*.466,.54,.068,f,INDIGO if i%2 else VERDE)
		if i%3==0:
			estrella(b+f*.061,t,f,.219,MIEL)
		else:
			nivel=1
			cara(b+f*.043-t*.285,b+f*.043+U*.211,b+f*.043+t*.285,b+f*.043-U*.211,f,AGUAMARINA if i%2 else Color("747cc9"),METAL)
			nivel=2
			estrella(b+f*.07,t,f,.105,CLARO)
		nivel=0
	for i in 8:
		var f:=Z.rotated(U,(i+.5)*PI*.25)
		var t:=U.cross(f)
		var p:=f*1.815+U*2.09
		liston(p-U*.85,p+U*.778,.286,.266,f,ESMALTE)
		estrella(p+f*.149,t,f,.35,CLARO)
	nivel=0

# Un aro de latón con marcas astronómicas en torno a la luna original.
func astrolabio()->void:
	var e:=(X+Z*.07).normalized()
	var f:=e.cross(U)
	for j in 64:
		var a:=TAU*j/64.
		var b:=TAU*(j+1)/64.
		var d:=e*cos(a)+U*sin(a)
		var g:=e*cos(b)+U*sin(b)
		liston(d*6.262,g*6.262,.169,.188,f,MIEL,METAL)
		if j%8==0:
			estrella(d*6.27+f*.118,e,f,.561,CLARO)
			estrella(d*6.27-f*.118,-e,-f,.561,CLARO)
			perfil(d*6.316,d*6.958,.164,.006,LATON,METAL,6)
		nivel=1
		var largo:=.45 if j%4==0 else .228
		liston(d*6.223,d*(6.223-largo),.076,.091,f,CLARO,METAL)
		nivel=0
	# Inclinación independiente para que el aro sea visible de perfil.
	var a:=Vector3(.088,.356,.93).normalized()
	var b:=a.cross(e).normalized()
	for j in 56:
		var p:=e*cos(TAU*j/56.)+a*sin(TAU*j/56.)
		var q:=e*cos(TAU*(j+1)/56.)+a*sin(TAU*(j+1)/56.)
		liston(p*6.74,q*6.74,.095,.118,b,ESMALTE,METAL)
		nivel=2
		if j%4==0:perfil(p*6.742-U*.137,p*6.742+U*.137,.13,.13,CLARO,VIDRIO,8)
		nivel=0

func palomares(plano:Dictionary)->void:
	# La torre está desplazada respecto al círculo de casitas de viaje.
	# Cada ménsula se calcula con el poste real y cae en el tambor de piedra.
	var torre:=Vector3(21.6,0.,58.)
	for q in plano.piezas:
		if q.t!="paloma":continue
		var poste:=Vector3(q.p[0],q.p[1],q.p[2])-torre
		var f:=Vector3(poste.x,0.,poste.z).normalized()
		var t:=U.cross(f)
		var tirante:=f*2.222+U*(poste.y-2.94)
		var plataforma:=poste-U*.168
		var vuelo:=plataforma+f*.47
		nivel=0
		liston(tirante,vuelo,.307,.31,t,CAOBA)
		liston(tirante-U*1.162,plataforma-f*.42,.177,.18,t,NOCHE)
		liston(plataforma-t*.82,plataforma+t*.82,.31,1.633,f,CAOBA)
		liston(plataforma+f*.84-t*.85,plataforma+f*.84+t*.85,.103,.091,f,LATON,METAL)
		# Espiga de unión con el poste central.
		perfil(plataforma,poste+U*.216,.243,.161,MIEL,METAL,8)
		for lado in [-1.,1.]:
			var a:Vector3=plataforma+t*.667*lado
			liston(tirante-f*.12,a+f*.411,.161,.164,t,VERDE)
			nivel=1
			liston(a-f*.777,a+f*.811,.23,.141,t,NOCHE)
			nivel=2
			clavo(a+f*.886,f,.115)
			nivel=0
		estrella(plataforma+f*.902,t,f,.159,MIEL)
	colocar("palomar","PalomaresLunares",torre,0.,150.)
