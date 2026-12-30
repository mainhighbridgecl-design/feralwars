extends "res://juego3d/mundo/fortaleza_alba.gd"
## Los edificios del plano determinan por dónde se bifurca cada calle.
## Coordenadas locales en el suelo. Los mostradores y el tablero se conservan.
const EJES:=[
	[Vector2(1,-71), Vector2(1,-48.3), Vector2(3,-44), Vector2(9.8,-42.6), Vector2(13.4,-40.2), Vector2(13.65,-33.3), Vector2(12.11,-28.72), Vector2(11.95,-25.15), Vector2(9,-21.88), Vector2(4,-20.25), Vector2(1.35,-18.05)],
	[Vector2(71,0), Vector2(18,0)],
	[Vector2(1,71), Vector2(1,62), Vector2(4.7,55), Vector2(5.05,46), Vector2(6.1,40.3), Vector2(10.35,37.7), Vector2(10.12,32.9), Vector2(9.06,28.16), Vector2(8.28,26.24), Vector2(6.58,22.12), Vector2(2.17,18.12)],
	[Vector2(-71,0), Vector2(-57,0), Vector2(-51.5,-3.57), Vector2(-43.5,-3.57), Vector2(-36,0), Vector2(-18,0)],
]
const RUTAS:=[Color("187889"),Color("b33234"),Color("77428f"),Color("227267")]
const NOMBRES:=["Norte","Este","Sur","Muelle"]
const AZUL:=Color("203754")
const TIZA:=Color("ffe2af")
const JUNTA:=Color("43415a")
const GRANATE:=Color("8c2439")

static func incrustacion(q:Dictionary)->bool:
	if q.t!="caja" or q.has("k"):return false
	var r:=Vector2(q.p[0],q.p[2]).length()
	var dim:=Vector3(q.s[0],q.s[1],q.s[2])
	if q.has("b") and q.c=="ffcf6a":
		if q.p[1]==.06 and absf(r-13.55)<.002 and dim==Vector3(.7,.12,.7):return true
		if q.p[1]==.02 and absf(r-17.)<.002 and dim==Vector3(2.1,.04,.55):return true
	if q.p[0]!=0.:return false
	# La hoja y el dintel de la caja de entrada. El cuerpo de piedra es sólido.
	return (q.p[2]==11.15 and dim==Vector3(4.,4.4,.12)) or (q.p[2]==11.2 and dim==Vector3(4.4,.4,.2))

static func trazado(plano:Dictionary)->bool:
	if plano.x0!=-113 or plano.z0!=-112:return false
	var fichas:=0
	var soportes:=0
	var claves:=0
	var pinos:=0
	for a in plano.arboles:
		if Vector2(a[0],a[1]).length()<19. and int(a[2])==2:pinos+=1
	for q in plano.piezas:
		if incrustacion(q):fichas+=1
		if q.t=="farol":soportes+=1
		if not q.has("p"):continue
		var o:=Vector3(q.p[0],q.p[1],q.p[2])
		if q.t=="torre_alba" and o==Vector3.ZERO and q.h==48 and q.r==9:claves|=1
		if q.t=="salon" and o==Vector3(0,0,-32) and q.w==22 and q.d==12:claves|=2
		if q.t=="salon" and o==Vector3(0,0,33.6) and q.w==16 and q.d==9:claves|=4
		if q.t=="tablero" and o==Vector3(0,0,51):claves|=8
		if q.t=="puesto" and o==Vector3(-49.394,0,.776):claves|=16
		if q.t=="caja" and q.has("k") and o==Vector3(0,3,9.6):claves|=32
	return pinos==4 and fichas==42 and soportes==38 and claves==63

static func itinerario(i:int,signo:int)->PackedVector2Array:
	# Redondear los codos con dos metros como máximo. El margen disminuye
	# en los tramos cortos entre una esquina y el farol siguiente.
	var linea:Array=EJES[i]
	var via:=PackedVector2Array([linea.front()])
	for j in range(1,linea.size()-1):
		var b:Vector2=linea[j]
		var a:Vector2=linea[j-1]-b
		var d:Vector2=linea[j+1]-b
		var l:=minf(2.,.49*minf(a.length(),d.length()))
		for k in 8:
			var u:=k/7.
			via.append(b+l*((1.-u)*(1.-u)*a.normalized()+u*u*d.normalized()))
	via.append(linea.back())
	if signo<0:
		for j in via.size():via[j].x*=-1.
	return via

func adornar(ciudad:Node3D,plano:Dictionary)->ShaderMaterial:
	# Las telas, la hiedra y las luces comparten el material del anillo de V41.
	material=ciudad._anillo
	rng.seed=42038
	torre()
	poner(ciudad,"TorreDelAlba",Vector3.ZERO,0.).visibility_range_end=161.
	portada()
	poner(ciudad,"PuertaDelSol",Vector3.ZERO,0.).visibility_range_end=161.
	for s in [-1,1]:
		var luz:=OmniLight3D.new()
		luz.position=Vector3(2.494*s,3.076,11.867)
		luz.light_color=Color("ffb360")
		luz.omni_range=5.65
		luz.omni_attenuation=1.1
		luz.shadow_enabled=false
		luz.distance_fade_enabled=true
		luz.distance_fade_begin=23.
		luz.distance_fade_length=8.
		luz.visible=false
		ciudad.add_child(luz)
		ciudad._luces_torre.append(luz)
	# Los puntos de luz de las farolas ya existen en cada sector del mundo.
	farola()
	var modelo:ArrayMesh
	var numero:=0
	for q in plano.piezas:
		if q.t!="farol":continue
		var p:=Vector3(q.p[0],q.p[1],q.p[2])
		modelo=poner(ciudad,"FarolaReal"+str(numero),p,0.,modelo).mesh
		numero+=1
	# El tronco se apoya en la celda de tres metros, no en el punto
	# sin redondear del plano. Dibujar a ras de suelo alrededor de su centro.
	var jardin:ArrayMesh
	var cuenta:=0
	alcorque()
	for a in plano.arboles:
		if int(a[2])!=2 or Vector2(a[0],a[1]).length()>=19.:continue
		var x:float=plano.x0+3.*floorf((a[0]-plano.x0)/3.)+1.5
		var z:float=plano.z0+3.*floorf((a[1]-plano.z0)/3.)+1.5
		jardin=poner(ciudad,"ArriateAlba"+str(cuenta),Vector3(x,0.,z),cuenta*PI*.5,jardin).mesh
		cuenta+=1
	for i in [0,2]:
		frente(i)
		poner(ciudad,"Salon"+NOMBRES[i],Z*(-38. if i==0 else 38.1),PI if i==0 else 0.)
	material=ShaderMaterial.new()
	material.shader=preload("res://juego3d/mundo/calzada_alba.gdshader")
	material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	for i in 4:
		var origen:=Z.rotated(U,PI-i*PI*.5)*44.
		for signo in ([-1,1] if i%2==0 else [1]):
			senda(itinerario(i,signo),origen,i)
		pavimento(ciudad,"Calzada"+NOMBRES[i],origen)
	roseta()
	pavimento(ciudad,"PlazaDelAlba",Vector3.ZERO)
	return material

func pavimento(ciudad:Node3D,nombre:String,origen:Vector3)->void:
	# Una sola lámina opaca por calzada. La piedra sigue proyectando relieve
	# en las juntas, sin añadir cuerpos estáticos ni una sombra bajo cada tira.
	var ar:=[]
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX]=v
	ar[Mesh.ARRAY_NORMAL]=n
	ar[Mesh.ARRAY_COLOR]=c
	ar[Mesh.ARRAY_TEX_UV]=uv
	ar[Mesh.ARRAY_TEX_UV2]=datos
	ar[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar)
	var objeto:=poner(ciudad,nombre,origen,0.,m)
	objeto.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	objeto.visibility_range_end=86.
	v.clear()
	n.clear()
	c.clear()
	uv.clear()
	datos.clear()
	idx.clear()
	media.clear()
	larga.clear()

func tira(p:Vector3,tono:Color,modelo:int,local:Vector2)->void:
	punto(p,U,tono,modelo)
	datos[datos.size()-1]=local

func senda(puntos:PackedVector2Array,origen:Vector3,i:int)->void:
	var acumulado:=0.
	var ancho:float=[.485,1.962,.485,1.459][i]
	for k in puntos.size():
		var p:=puntos[k]
		var ant:=p-puntos[maxi(k-1,0)]
		var sig:=puntos[mini(k+1,puntos.size()-1)]-p
		var eje:=(sig.normalized()+ant.normalized()).normalized()
		var lateral:=Vector2(-eje.y,eje.x)
		acumulado+=ant.length()
		var m:=v.size()
		for s in [-1.,1.]:
			var u:Vector2=p+lateral*ancho*s
			tira(Vector3(u.x,.032,u.y)-origen,RUTAS[i],i,Vector2(s,acumulado))
		if k>0:
			tri(m-2,m-1,m)
			tri(m-1,m+1,m)

func roseta()->void:
	for i in 129:
		var dir:=Vector2.from_angle(TAU*(i%128)/128.)
		var m:=v.size()
		for radio in [9.382,18.752]:
			var p:Vector2=dir*radio
			tira(Vector3(p.x,.039,p.y),CAL,4,p)
		if i>0:
			tri(m-2,m-1,m)
			tri(m-1,m+1,m)

func farola()->void:
	nivel=0
	perfil(U*.011,U*.337,.37,.303,PIZARRA,PIEDRA,8)
	perfil(U*.334,U*.46,.283,.188,LATON,METAL,8)
	perfil(U*.46,U*2.937,.136,.092,AZUL,METAL,8)
	perfil(U*.45,U*.871,.172,.151,HIERRO,METAL,8)
	perfil(U*2.67,U*2.91,.141,.234,PIZARRA,METAL,8)
	nivel=1
	for y in [.311,.873,1.035,2.473,2.688,2.921]:
		var r:float=.323 if y<.4 else (.241 if y>2.82 else .163)
		perfil(U*(y-.043),U*(y+.043),r,r,ORO,METAL,8)
	farol(U*3.36)

func frente(i:int)->void:
	# El acceso a la plaza gira antes de la fachada de ambos salones.
	# Dos pendones suspendidos de los aleros marcan el desvío.
	var h:=10.56 if i==0 else 8.61
	var y:=h-1.47
	var centro:=U*y+Z*.22
	for s in [-1.,1.]:
		var p:Vector3=X*s*(9.73 if i==0 else 6.5)
		nivel=0
		liston(p+U*.4,p+U*h,.59,.412,Z,AZUL,ROBLE)
		for a in [1.23,3.4,h-.29]:
			var b:Vector3=p+U*a
			liston(b-U*.112,b+U*.112,.743,.52,Z,ORO,METAL)
		tapiz(p+U*(h-.54)+Z*.38,Z,1.743,4.01,i)
		nivel=1
		var q:Vector3=centro+X*s*1.11
		var t:Vector3=centro+X*s*(8.82 if i==0 else 5.44)
		liston(q,t,.28,.267,Z,AZUL,METAL)
		liston(q+U*.11,t+U*.11,.047,.292,Z,ORO,METAL)
		for j in 3:
			var a:Vector3=q.lerp(t,(j+1)/4.)
			disco(a+Z*.161,Z,.174,ORO,METAL,4)
			nivel=2
			disco(a+Z*.176,Z,.087,TIZA,BLASON,8)
			nivel=1
	nivel=0
	estrella(centro+Z*.16,Z,1.33,RUTAS[i])

func tapiz(p:Vector3,d:Vector3,ancho:float,alto:float,i:int)->void:
	var e:=U.cross(d)
	nivel=0
	perfil(p-e*ancho*.63,p+e*ancho*.63,.067,.067,ORO,METAL,8)
	for s in [-1.,1.]:
		var o:Vector3=p+s*e*ancho*.423
		perfil(o-d*.46,o,.056,.071,HIERRO,METAL,6)
	var base:=v.size()
	for j in 11:
		var t:=j/10.
		for k in 9:
			var u:=k/8.
			var onda:=.091*sin(u*17.+t*2.6)
			var f:=p+e*((u-.5)*ancho)+d*(onda+.146*t)-U*(alto*t*(1.+.182*(1.-absf(u*2.-1.))))
			punto(f,(d-e*.45*cos(17.*u+t*2.6)).normalized(),RUTAS[i],16+i,t)
			datos[datos.size()-1]=Vector2(u,t)
			if j==0 or k==0:continue
			var a:=base+j*9+k
			tri(a-10,a-9,a)
			tri(a-10,a,a-1)

func estrella(p:Vector3,d:Vector3,r:float,tinte:Color)->void:
	var e:=U.cross(d)
	nivel=0
	perfil(p-d*.38,p,r*1.027,r,PIZARRA,PIEDRA,32)
	disco(p,d,r,ORO,METAL,32)
	disco(p+d*.021,d,r*.932,AZUL,METAL,32)
	disco(p+d*.041,d,r*.793,tinte,METAL,32)
	for j in 16:
		var a:=TAU*j/16.
		var u:=U*cos(a)+e*sin(a)
		var t:=U*sin(a)-e*cos(a)
		var q:=p+d*.068+u*r*.337
		var pico:=p+d*.068+u*r*(.753 if j%2==0 else .591)
		var l:=v.size()
		punto(q-t*r*.063,d,AMBAR,METAL)
		punto(q+t*r*.063,d,LATON,METAL)
		punto(pico,d,ORO,METAL)
		punto(q+d*.126,d,TIZA,BLASON)
		tri(l,l+2,l+3)
		tri(l+1,l+3,l+2)
		tri(l,l+3,l+1)
		nivel=1
		disco(p+d*.057+u*r*.857,d,r*(.046 if j%4 else .064),AMBAR,BLASON,4)
		nivel=0
	disco(p+d*.148,d,r*.315,ORO,METAL,24)
	disco(p+d*.164,d,r*.246,Color("ffdb80"),VIDRIO,24)

func cerco(y:float,y2:float,r:float,r2:float,tono:Color,tipo:=PIEDRA)->void:
	var base:=v.size()
	perfil(U*y,U*y2,r,r2,tono,tipo,48)
	var pendiente:=(r-r2)/(y2-y)
	for k in range(base,v.size()):n[k]=(n[k]+U*pendiente).normalized()

func torre()->void:
	# 3 m de basamento, cuatro cuerpos de 9,25 y la linterna antigua.
	nivel=0
	cerco(.028,.493,9.754,9.699,PIZARRA)
	cerco(.492,.606,9.713,9.594,CAL)
	cerco(2.364,2.475,9.591,9.704,LATON,METAL)
	cerco(2.475,2.791,9.704,9.737,AZUL)
	cerco(2.79,2.908,9.751,9.828,ORO,METAL)
	cerco(2.908,3.107,9.842,9.824,CAL)
	cerco(3.107,3.342,9.825,7.307,GRIS)
	for j in 16:
		var d:=Z.rotated(U,j*PI/8.)
		if j==0:continue
		nivel=1
		var p:=d*9.515
		liston(p+U*.39,p+U*2.69,.78,.658,d,PIEDRAS[j%4],PIEDRA)
		for y in [.59,2.35]:
			liston(p+U*(y-.078),p+U*(y+.078),.914,.787,d,CAL,PIEDRA)
		nivel=2
		disco(p+d*.36+U*1.54,d,.364,PIZARRA,METAL,4)
		disco(p+d*.386+U*1.54,d,.255,ORO,METAL,4)
		disco(p+d*.408+U*1.54,d,.161,GRANATE,METAL,4)
	for i in 4:
		var y:=3.+i*9.25
		var r:=9.*(.82-i*.1)
		var h:=y+9.25
		var voladizo:=1.162 if i==3 else .76
		nivel=0
		cerco(y+.406,y+.6,r+.284,r+.176,CAL)
		cerco(y+.6,y+.706,r+.173,r+.172,LATON,METAL)
		cerco(h-1.403,h-1.186,r+.097,r+.316,CAL)
		cerco(h-1.186,h-.793,r+.313,r+.361,AZUL,METAL)
		cerco(h-.795,h-.69,r+.36,r+.48,ORO,METAL)
		cerco(h-.69,h-.299,r+.48,r+voladizo,PIZARRA)
		cerco(h-.3,h-.154,r+voladizo,r+voladizo+.043,CAL)
		cerco(h-.155,h-.033,r+voladizo+.044,r+voladizo+.05,LATON,METAL)
		cerco(h-.033,h+.048,r+voladizo+.053,r+voladizo+.045,ORO,METAL)
		cerco(h+.048,h+.364,r+voladizo+.045,r-.92,Color("963042"),ROBLE)
		for k in 8:
			var ang:=k*PI*.25
			var d:=Z.rotated(U,ang)
			var f:=Z.rotated(U,ang+PI*.125)
			var e:=U.cross(d)
			var o:=f*(r+.142)+U*y
			nivel=0
			liston(o+U*.617,o+U*7.977,.481,.446,f,PIEDRAS[(i+k)%4],PIEDRA)
			liston(o+U*.62,o+U*1.396,.71,.689,f,GRIS,PIEDRA)
			liston(o+U*7.132,o+U*7.885,.644,.608,f,CAL,PIEDRA)
			nivel=1
			for a in [1.41,7.14,7.604]:
				var centro:Vector3=o+U*a
				liston(centro-U*.092,centro+U*.092,.794,.751,f,ORO if a<7.5 else PIZARRA,METAL)
			liston(o+U*1.618+f*.251,o+U*6.89+f*.251,.107,.052,f,LATON,METAL)
			if i==0:
				nivel=0
				liston(o+U*.017+f*1.28,o+U*3.8,.705,.719,U.cross(f),CAL,PIEDRA)
				nivel=1
				liston(o+U*.086+f*1.52,o+U*3.861+f*.243,.807,.224,U.cross(f),AZUL,METAL)
			for l in 3:
				var z:=Z.rotated(U,ang+PI*(l-1)/12.)
				var m:=z*(r+.171)+U*h
				nivel=1
				liston(m-U*1.138,m+z*(voladizo*.819)-U*.317,.263,.218,U.cross(z),PIEDRAS[k%4],PIEDRA)
				nivel=2
				disco(m+z*.267-U*.928,z,.138,ORO,METAL,4)
			if k%2==0 and i==2:
				estrella(d*(r+.45)+U*(y+4.337),d,2.356,Color("345480"))
			elif (i==0 and k%2==1) or (i==1 and k%2==0):
				tapiz(d*(r+.483)+U*(h-1.338),d,2.426,4.836,1)
			elif not(i==0 and k==0):
				var medio:=U*(y+4.314)
				if i<3:
					for s in [-1.,1.]:
						var eje:Vector3=d.rotated(U,s*.671/r)
						ventana(medio,eje,r)
					nivel=1
					disco(medio+U*1.163+d*(r+.22),d,.426,PIZARRA,PIEDRA,12)
					disco(medio+U*1.163+d*(r+.252),d,.294,ORO,METAL,12)
					disco(medio+U*1.163+d*(r+.282),d,.211,AMBAR,VIDRIO,8)
				else:
					ventana(medio,d,r)
				nivel=0
				var m:=medio+d*(r+.139)
				liston(m-U*1.47-e*.986,m-U*1.47+e*.986,.278,.521,d,CAL,PIEDRA)
			if i==1 or i==3:
				balaustrada(ang,r+voladizo-.101,h)
	linterna()

func balaustrada(angulo:float,r:float,h:float)->void:
	for j in 4:
		var dir:=Z.rotated(U,angulo+PI*j/16.)
		var otro:=Z.rotated(U,angulo+PI*(j+1)/16.)
		var p:=dir*r+U*h
		var q:=otro*r+U*h
		nivel=0
		liston(p+U*.926,q+U*.926,.134,.127,U,ORO,METAL)
		liston(p+U*.294,q+U*.294,.093,.11,U,AZUL,METAL)
		if j%2==0:
			liston(p+U*.06,p+U*1.024,.253,.248,dir,CAL,PIEDRA)
			perfil(p+U*1.024,p+U*1.359,.189,.012,ORO,METAL,6)
		else:
			liston(p+U*.123,p+U*.954,.088,.112,dir,HIERRO,METAL)
		nivel=1
		var m:=p.lerp(q,.5)
		liston(p+U*.334,m+U*.912,.061,.091,dir,AZUL,METAL)
		liston(q+U*.334,m+U*.912,.061,.091,dir,AZUL,METAL)

func linterna()->void:
	nivel=0
	cerco(40.23,40.689,3.976,3.878,PIZARRA)
	cerco(40.689,40.832,3.916,4.024,ORO,METAL)
	cerco(40.82,43.93,3.42,3.42,Color("ffe4a4"),VIDRIO)
	cerco(43.86,44.116,3.913,4.177,AZUL,METAL)
	cerco(44.116,44.287,4.176,5.47,GRANATE,ROBLE)
	cerco(44.287,44.426,5.469,5.476,ORO,METAL)
	for j in 12:
		var d:=Z.rotated(U,j*PI/6.)
		var e:=Z.rotated(U,(j+1)*PI/6.)
		var o:=d*3.618
		nivel=0
		liston(o+U*40.73,o+U*44.02,.251,.373,d,AZUL,METAL)
		liston(d*3.823+U*40.884,d*3.823+U*43.826,.079,.097,d,ORO,METAL)
		var p:=U*43.271+3.797*d
		var q:=U*43.271+3.797*e
		nivel=1
		for k in 8:
			var t:=k/8.
			var u:=(k+1)/8.
			var a:=p.lerp(q,t)+U*.58*sin(t*PI)
			var b:=p.lerp(q,u)+U*.58*sin(u*PI)
			liston(a,b,.151,.215,d,LATON,METAL)
		# Vidrieras con un rombo central entre dos parteluces.
		var eje:=(d+e).normalized()
		var lat:=U.cross(eje)
		var gema:=eje*3.627+U*42.153
		for s in [-1.,1.]:
			var a:Vector3=gema+lat*.554*s
			liston(a,gema+U*1.19,.061,.083,eje,HIERRO,METAL)
			liston(a,gema-U*1.19,.061,.083,eje,HIERRO,METAL)
		disco(gema,eje,.273,LATON,METAL,4)
		disco(gema+eje*.019,eje,.179,ROJO,BLASON,4)
		var aguja:=d*4.338+U*40.193
		nivel=0
		perfil(aguja,aguja+U*1.197,.262,.152,GRIS,PIEDRA,8)
		perfil(aguja+U*1.191,aguja+U*2.063,.178,.008,ORO,METAL,8)
	# Cubierta curvada con nervios de latón y remate visible al otro lado del foso.
	for j in 12:
		var a:=j/12.
		var b:=(j+1)/12.
		var r0:=5.42*pow(1.-a,1.57)+.108
		var r1:=5.42*pow(1.-b,1.57)+.108
		var y:=44.425+a*5.102
		var z:=44.425+b*5.102
		var base:=v.size()
		nivel=0
		cerco(y,z,r0,r1-.046,Color("a82b37").lerp(Color("d34232"),a),TEJAS)
		for k in range(base,v.size()):datos[k]=Vector2(a,float(k%2))
		cerco(z-.036,z,r1-.087,r1+.002,VINO,ROBLE)
		for s in 8:
			var d:=Z.rotated(U,s*PI/4.)
			perfil(d*(r0+.022)+U*y,d*(r1+.022)+U*z,.064,.061,ORO,METAL,5)
	nivel=0
	cerco(48.54,49.59,.71,.131,ORO,METAL)
	cerco(49.57,51.823,.103,.059,AZUL,METAL)
	cerco(51.673,51.953,.078,.204,ORO,METAL)
	cerco(51.951,52.397,.204,.017,ORO,METAL)
	bandera(U*51.73,X,4.988,1.798,ROJO)

func portada()->void:
	# Puerta a dos hojas, dintel abovedado y zaguán tras el frontón.
	var pie:=Z*11.143
	var centro:=pie+U*3.005
	nivel=0
	liston(U*4.78+Z*6.638,U*4.78+Z*8.332,5.84,2.886,U,GRIS,PIEDRA)
	liston(pie,pie+U*3.102,4.042,.16,Z,OSCURO,ROBLE)
	disco(centro+Z*.105,Z,2.01,AZUL,METAL,40)
	for j in 12:
		var x:=(j-5.5)*.302
		var p:=pie+X*x+Z*.172
		var tono:=Color("6e2c23").lerp(Color("b96232"),azar(.14,.88))
		nivel=0
		liston(p+U*.044,p+U*3.094,.294,.113,Z,tono,ROBLE)
	for s in [-1.,1.]:
		var e:Vector3=X*s
		var p:=pie+e*2.442
		nivel=0
		liston(p+U*.08,p+U*3.078,.803,.676,Z,GRIS,PIEDRA)
		liston(p+e*.498+U*.08,p+e*.498+U*5.78,.373,.54,Z,CAL,PIEDRA)
		liston(centro+Z*.287+e*.03,centro+Z*.287+e*1.98,.195,.132,Z,ORO,METAL)
		for y in [.323,1.021,2.452]:
			var a:Vector3=pie+U*y+Z*.239
			liston(a+e*.065,a+e*1.833,.126,.071,Z,HIERRO,METAL)
			nivel=1
			for k in 5:disco(a+e*(.18+.376*k)+Z*.056,Z,.039,AMBAR,METAL,7)
		nivel=0
		for z in [.051,1.753]:
			var q:Vector3=pie+Z*.241+e*z
			liston(q+U*.042,q+U*3.052,.074,.097,Z,ORO,METAL)
		nivel=1
		for j in 6:
			var q:=p+U*(.265+j*.484)
			liston(q-U*.234,q+U*.233,.785,.72,Z,PIEDRAS[(j+2)%4],PIEDRA)
		var chapa:=pie+e*.317+U*1.519+Z*.319
		disco(chapa,Z,.217,ORO,METAL,4)
		disco(chapa+Z*.016,Z,.142,HIERRO,METAL,8)
		aro(chapa+Z*.106-U*.125,Z,.148,.037,ORO,METAL)
		nivel=0
		for y in [.344,2.914,5.609]:
			var q:Vector3=p+U*y
			liston(q-U*.196,q+U*.19,1.179,.812,Z,PIZARRA,PIEDRA)
			liston(q+U*.039,q+U*.133,1.207,.848,Z,ORO,METAL)
		var brazo:=p+U*2.536
		liston(brazo,brazo+Z*.765,.196,.145,U,HIERRO,METAL)
		farol(brazo+Z*.724+U*.54)
	for j in 19:
		var a:=(j+.023)*PI/19.
		var b:=(j+.977)*PI/19.
		var d:=X*cos(a)+U*sin(a)
		var e:=X*cos(b)+U*sin(b)
		var q:=centro+Z*(.514 if j==9 else .356)
		var r:=2.889 if j==9 else 2.649
		nivel=0
		cara(q+d*2.,q+e*2.,q+e*r,q+d*r,Z,ORO if j==9 else PIEDRAS[j%4],PIEDRA)
		cara(q+d*2.,q+d*2.-Z*.488,q+e*2.-Z*.488,q+e*2.,-d,GRIS,PIEDRA)
		cara(q+d*r,q+e*r,q+e*r-Z*.554,q+d*r-Z*.554,d,CAL,PIEDRA)
		nivel=1
		cara(q+d*2.,q+d*r,q+d*r-Z*.5,q+d*2.-Z*.5,-X,GRIS,PIEDRA)
		var f:=centro+Z*.193
		liston(f+d*.471,f+d*1.953,.06,.06,Z,ORO,METAL)
		if j%2:disco(f+d*1.643,Z,.101,AMBAR,VIDRIO,4)
	nivel=0
	estrella(centro+Z*.524,Z,.649,GRANATE)
	var cornisa:=Z*8.916+U*6.081
	liston(cornisa-X*3.352,cornisa+X*3.352,5.282,.366,U,AZUL,PIEDRA)
	liston(cornisa-X*3.402+U*.156,cornisa+X*3.402+U*.156,5.388,.134,U,ORO,METAL)
	var punta:=U*8.436+Z*11.637
	for s in [-1.,1.]:
		var punta_lado:Vector3=U*6.337+Z*11.637+X*s*3.424
		nivel=0
		liston(punta-Z*2.48,punta_lado-Z*2.48,5.56,.266,(U*3.424+X*s*2.099).normalized(),VINO,ROBLE)
		cara(punta-Z*.05,punta_lado-Z*.05,U*6.274+Z*11.584+X*s*3.457,U*6.274+Z*11.584,Z,GRANATE,ROBLE)
		liston(punta+Z*.078,punta_lado+Z*.078,.196,.18,Z,ORO,METAL)
		nivel=1
		var normal:Vector3=(U+X*.614*s).normalized()
		for j in 9:
			# Hiladas de teja con juntas desplazadas. Quedan por detrás del frontón.
			var a:=punta.lerp(punta_lado,j/9.)+normal*.16
			var b:=punta.lerp(punta_lado,(j+1)/9.)+normal*.231
			for k in 9+(j%2):
				var z:=maxf(0.,(k-.5*(j%2))*.612)
				var z2:=minf(5.49,(k+1.-.5*(j%2))*.612)-.012
				var tono:=Color("c34533").lerp(Color("8a2336"),azar(.01,.747))
				cara(a-Z*z,b-Z*z,b-Z*z2,a-Z*z2,normal,tono,PIEDRA)
				cara(b-Z*z2,b-Z*z,b-Z*z-normal*.105,b-Z*z2-normal*.105,normal,GRANATE,PIEDRA)
		liston(punta+Z*.358,punta_lado+Z*.358,.212,.281,Z,AZUL,METAL)
		liston(punta+Z*.507,punta_lado+Z*.507,.085,.052,Z,ORO,METAL)
		liston(punta_lado-Z*5.21,punta_lado+Z*.274,.28,.45,U,LATON,METAL)
		for j in 5:
			var f:Vector3=Z*11.637+U*6.639+X*s*(1.23+j*.37)
			disco(f+Z*.03,Z,.103,ORO,METAL,4)
	# Insignia de la capital de los perros.
	var m:=Z*11.837+U*7.102
	perfil(m-Z*.259,m,1.064,1.063,AZUL,METAL,32)
	nivel=0
	disco(m,Z,1.063,ORO,METAL,32)
	disco(m+Z*.03,Z,.943,GRANATE,METAL,32)
	for j in 4:
		var d:=j-1.5
		disco(m+Z*.068+X*(.316*d)+U*(.541-.119*d*d),Z,.137,AMBAR,BLASON,10)
	disco(m+Z*.085-U*.179,Z,.341,AMBAR,BLASON,14)
	for s in [-1.,1.]:
		disco(m+Z*.096+X*(.233*s)-U*.317,Z,.194,AMBAR,BLASON,10)

func alcorque()->void:
	# Bordillo bajo de sillares. Las plantas nacen en tierra, sobre la losa.
	nivel=0
	disco(U*.057,U,1.462,Color("583c32"),PIEDRA,24)
	perfil(U*.024,U*.148,1.523,1.523,PIZARRA,PIEDRA,24)
	for j in 24:
		var a:=X.rotated(U,TAU*(j+.012)/24.)
		var b:=X.rotated(U,TAU*(j+.988)/24.)
		var altura:=U*(.158+azar(-.01,.01))
		var tono:Color=PIEDRAS[(j*3)%4]
		nivel=0
		cara(a*1.316+altura,b*1.316+altura,b*1.531+altura,a*1.531+altura,U,tono,PIEDRA)
		cara(a*1.316+altura,b*1.316+altura,b*1.316+U*.048,a*1.316+U*.048,-a,JUNTA,PIEDRA)
		nivel=1
		var raiz:Vector3=(a+b)*azar(.437,.578)+U*.053
		for k in 6:
			var dir:=Z.rotated(U,k*PI/3.+azar(-.361,.337))
			var tono_hoja:=Color("296549").lerp(Color("a7c64e"),azar(0.,.842))
			var brote:=dir*azar(.154,.436)+U*azar(.224,.626)
			hoja(raiz,brote,(U-dir*.661).normalized(),azar(.094,.167),tono_hoja,HOJA)
		if j%3==0:continue
		nivel=2
		for k in 2:
			var centro:=raiz+U*azar(.349,.621)+b*azar(-.11,.138)
			var f:=(U+a*.461).normalized()
			perfil(raiz,centro,.012,.009,Color("4c813d"),PIEDRA,4)
			var petalo:=Color("ffe498") if (k+j)%2 else Color("fff3de")
			for l in 5:
				var dir:=f.cross(a).normalized().rotated(f,l*TAU/5.)
				hoja(centro,dir*.114+f*.033,f,.048,petalo,PIEDRA)
			disco(centro+f*.029,f,.043,Color("ffa11d"),METAL,7)
