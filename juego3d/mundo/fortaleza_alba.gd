extends "res://juego3d/mundo/muelle_alba.gd"
## Bastión del Alba. Los muros y todos los cuerpos siguen siendo de la ciudad.
## Se comparten dos modelos de torre y un cuarto de ronda. Cada acceso se
## dibuja en coordenadas del portón. -X señala el camino de salida.
## La tapa de latón y la cara superior de la colisión comparten cota.
const PASAMANO:=1.20
const ALZA_PILAR:=PASAMANO-1.10
const PUERTAS:=["Norte","Este","Sur"]
const ANGULOS:=[-PI*.5,PI,PI*.5]
const DIVISAS:=[Color("116981"),Color("b12e30"),Color("573777")]
const PIEDRAS:=[Color("bdb7b1"),Color("c9c1b0"),Color("ada9a4"),Color("c3b4a1")]
const CAL:=Color("e1cfab")
const PIZARRA:=Color("54576a")
const GRIS:=Color("838697")
const OSCURO:=Color("25273c")
const LATON:=Color("bc783e")
const PABELLON:=14
const TEJAS:=15
const LIMITE:=122.
var insignia:=0
var telas:=ROJO
var luces:=PackedVector3Array()

static func del_puente(q:Dictionary)->bool:
	if q.t!="valla":return false
	var a:=Vector2(q.a[0],q.a[1])
	var b:=Vector2(q.b[0],q.b[1])
	return is_equal_approx(q.y,0.) and (
		(a.x==75. and is_equal_approx(absf(a.y),4.4) and b.x==87.5 and a.y==b.y) or
		(is_equal_approx(absf(a.x),4.4) and a.x==b.x and ((a.y==75. and b.y==87.5) or (a.y==-75. and b.y==-84.5))))

static func del_anillo(q:Dictionary)->bool:
	if q.t!="torre":return false
	var xy:=Vector2(q.p[0],q.p[2])
	return absf(xy.length()-72.)<.01 and q.p[1]==0. and (
		(is_equal_approx(q.r,3.1) and q.h==10.) or (is_equal_approx(q.r,4.4) and q.h==12.))

static func coincide(p:Dictionary)->bool:
	# No retocar parcialmente si se cambia el trazado de las defensas.
	if not compatible(p) or p.muro!=88:return false
	for k in range(36,39):
		if p.filas[k].substr(63,4)!="bbbb":return false
	for j in [9,10,11,62,63,64,65,66]:
		if p.filas[j].substr(36,3)!="bbb":return false
	var fijas:={}
	var torres:={}
	var entradas:={}
	var muros:={}
	for q in p.piezas:
		if del_puente(q):fijas[Vector2(q.a[0],q.a[1])]=true
		if del_anillo(q):torres[Vector2(q.p[0],q.p[2])]=true
		if q.t=="puerta":
			var d:=Vector3(q.p[0],q.p[1],q.p[2])
			if (Z.rotated(U,q.g)*72.).distance_to(d)>.001:return false
			entradas[d]=true
		if q.t=="muro":
			var inicio:=Vector2(q.a[0],q.a[1])
			var fin:=Vector2(q.b[0],q.b[1])
			var i:=posmod(roundi(inicio.angle()*60./PI),120)
			if i%30<2 or i%30>27 or q.h!=7. or q.e!=3.6 or q.y!=0.:return false
			if inicio.distance_to(Vector2.from_angle(i*PI/60.)*72.)>.002:return false
			if fin.distance_to(Vector2.from_angle((i+1)*PI/60.)*72.)>.002:return false
			muros[i]=true
	for d in [X,-X,Z,-Z]:
		if not entradas.has(d*72.):return false
	return fijas.size()==6 and torres.size()==16 and entradas.size()==4 and muros.size()==104

func poner(ciudad:Node3D,nombre:String,sitio:Vector3,giro:float,malla:ArrayMesh=null)->MeshInstance3D:
	var obj:MeshInstance3D
	if malla==null:
		lote(ciudad,nombre,sitio)
		obj=ciudad.get_node(nombre)
	else:
		obj=MeshInstance3D.new()
		obj.mesh=malla
		obj.material_override=material
		obj.name=nombre
		obj.position=sitio
		ciudad.add_child(obj)
	obj.rotation.y=giro
	obj.visibility_range_end=LIMITE if nombre.begins_with("Atalaya") else 80.
	obj.extra_cull_margin=1.35
	return obj

func vestir(ciudad:Node3D,plano:Dictionary)->ShaderMaterial:
	material=ShaderMaterial.new()
	material.shader=preload("res://juego3d/mundo/fortaleza_alba.gdshader")
	material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
	for i in 3:
		rng.seed=4100+i
		insignia=i
		telas=DIVISAS[i]
		luces.clear()
		puente(i)
		entrada()
		var a:float=ANGULOS[i]
		var tramo:=poner(ciudad,"PuenteAlba"+PUERTAS[i],(-X*72.).rotated(U,a),a)
		for faro in luces:
			var luz:=OmniLight3D.new()
			luz.position=faro
			luz.light_color=Color("ffb461")
			luz.shadow_enabled=false
			luz.omni_range=5.4
			luz.omni_attenuation=1.27
			luz.distance_fade_enabled=true
			luz.distance_fade_begin=24.
			luz.distance_fade_length=6.
			luz.visible=false
			ciudad._luces_puente.append(luz)
			tramo.add_child(luz)
	var tipos:={}
	var numero:=0
	for q in plano.piezas:
		if not del_anillo(q):continue
		var o:=Vector3(q.p[0],q.p[1],q.p[2])
		if not tipos.has(q.h):
			rng.seed=4120+int(q.h)
			atalaya(q.r,q.h)
		# Las ventanas son simétricas. Elegimos el cuarto de vuelta que
		# orienta la tela hacia el viento dominante antes de las ráfagas.
		var angulo:=atan2(o.x,o.z)
		angulo-=roundf((angulo+.403)/(.5*PI))*.5*PI
		var torre:=poner(ciudad,"AtalayaAlba"+str(numero),o,angulo,tipos.get(q.h))
		tipos[q.h]=torre.mesh
		numero+=1
	rng.seed=4140
	var ancla:=Vector3(44.,0.,44.)
	ronda(ancla)
	var patron:ArrayMesh
	for i in 4:
		var giro:=PI*i*.5
		patron=poner(ciudad,"RondaAlba"+str(i),ancla.rotated(U,giro),giro,patron).mesh
	return material

func losa(o:Vector3,largo:float,ancho:float,alto:float,color:Color,tipo:=PIEDRA)->void:
	liston(o-X*largo*.5,o+X*largo*.5,ancho,alto,U,color,tipo)

func remache(o:Vector3,d:Vector3,tam:=.032)->void:
	disco(o,d,tam,HIERRO,METAL,6)

func puente(i:int)->void:
	# El límite de terreno, el borde de la vía y la longitud de la valla
	# son distintos para cada acceso en las casillas de tres metros.
	var fin:float=[13.,16.,17.][i]
	var inicio:float=[4.,4.,2.][i]
	var tope:float=12.5 if i==0 else 15.5
	var lado_a:float=[-4.,-5.,-5.][i]
	var lado_b:=lado_a+9.
	var largo:=fin-inicio
	var centro:=-X*(inicio+fin)*.5
	nivel=0
	losa(centro+Z*(lado_a+4.5)+U*.003,largo,9.,.008,SOMBRA,ROBLE)
	# Barras transversales de roble. Esquinas emparejadas y juntas alternas.
	var pasos:=roundi(largo/.374)
	var ancho:=largo/pasos
	for fila in pasos:
		var x:=-(inicio+(fila+.5)*ancho)
		var junta:=(.66 if (fila&1)==1 else -.66)+azar(-.51,.51)
		for j in 2:
			var a:=Vector3(x,.015,-2.985 if j==0 else junta+.007)
			var b:=Vector3(x,.015,junta-.007 if j==0 else 2.985)
			var tono:=Color(TABLAS[rng.randi_range(0,4)]).lerp(Color("c19163"),.22)
			nivel=0
			liston(a,b,ancho-.017,.019,U,tono,CUBIERTA)
			nivel=2
			for k in [a+Z*.058,b-Z*.058]:
				remache(k+U*.0102,U,.024)
	nivel=0
	for lado in [-1,1]:
		var ext:Vector3=Z*lado
		var borde:=maxf(4.67,lado_b if lado>0 else -lado_a)
		for j in range(int(largo)):
			var p:Vector3=-X*(inicio+.5+j)+ext*(borde+3.)*.5
			var piedra:Color=PIEDRAS[rng.randi_range(0,3)]
			losa(p-U*.045,.983,borde-3.01,.143,piedra)
			nivel=1
			losa(p-U*.27+ext*((borde-3.)*.5-.138),.985,.31,.183,GRIS)
			nivel=0
		for f in [3.027,3.187]:
			losa(centro+ext*f+U*.026,largo,.051,.007,LATON,METAL)
		losa(centro+ext*3.11+U*.026,largo,.092,.006,OSCURO)
		var tramos:=3 if i==0 else 4
		var separacion:=(tope-3.)/tramos
		var base:=ext*(borde-.022)
		liston(base-X*inicio-U*.827,base-X*fin-U*.827,1.41,.08,ext,PIZARRA)
		for j in range(tramos+1):
			var corte:=3.+j*separacion
			var pie:=ext*4.4-X*corte
			var faro:=j==0 or j==tramos
			pilar(pie,faro)
			if j<tramos:
				baranda(pie,separacion,ext)
				arcada(base-X*corte,separacion,ext)
	rosa(centro)

func pilar(p:Vector3,luz:bool)->void:
	nivel=0
	losa(p-U*.844,.79,.675,1.63,GRIS)
	losa(p+U*.157,.60,.487,.275,PIZARRA)
	losa(p+U*(.626+ALZA_PILAR*.5),.445,.375,.719+ALZA_PILAR,CAL)
	p+=U*ALZA_PILAR
	losa(p+U*1.021,.565,.452,.152,PIZARRA)
	losa(p+U*1.115,.524,.45,.075,ORO,METAL)
	nivel=1
	for h in [.312-ALZA_PILAR,.921]:
		losa(p+U*h,.478,.426,.066,LATON,METAL)
	for side in [-1,1]:
		var d:Vector3=Z*side
		var m:=p+U*(.623-ALZA_PILAR*.5)+d*.193
		liston(m-U*.184,m+U*.184,.193,.022,d,VINO,ROBLE)
		disco(m+d*.014,d,.083,ORO,METAL,4)
	if luz:
		nivel=0
		losa(p+U*1.241,.437,.419,.192,HIERRO,METAL)
		farol(p+U*1.84)
		luces.append(p+U*1.84)
	else:
		nivel=0
		perfil(p+U*1.152,p+U*1.366,.218,.047,ROJO,ROBLE,8)
		perfil(p+U*1.341,p+U*1.44,.061,.003,ORO,METAL,6)

func baranda(p:Vector3,l:float,d:Vector3)->void:
	nivel=0
	for y in [.314,.929+ALZA_PILAR]:
		liston(p+U*y,p+U*y-X*l,.151,.127,U,HIERRO,METAL)
	var tapa:=p+U*(PASAMANO-.0085)
	var apoyo:=tapa-U*(.0085+.0575)
	liston(apoyo,apoyo-X*l,.222,.115,U,VINO,ROBLE)
	liston(tapa,tapa-X*l,.147,.017,U,LATON,METAL)
	var medio:=p-X*(l*.5)+U*(.624+ALZA_PILAR*.5)
	for s in [-1,1]:
		var q:Vector3=medio+X*(s*(l*.5-.205))
		for t in [-1,1]:
			liston(q+U*(t*(.267+ALZA_PILAR*.5)),medio-U*(t*(.267+ALZA_PILAR*.5)),.060,.074,d,HIERRO,METAL)
		nivel=1
		liston(q,medio,.049,.037,d,ORO,METAL)
		nivel=0
	perfil(medio-d*.067,medio+d*.067,.245,.245,LATON,METAL,4)
	for f in [d,-d]:
		disco(medio+f*.069,f,.244,ORO,METAL,4)
		disco(medio+f*.073,f,.195,telas,ROBLE,4)
		nivel=1
		disco(medio+f*.08,f,.094,CAL,METAL,4)
		nivel=0

func arcada(p:Vector3,l:float,d:Vector3)->void:
	# Arquería ciega en el revestimiento. El terraplén macizo del mapa queda detrás.
	var w:=l*.5
	var centro:=p-X*w-U*1.166
	nivel=0
	cara(centro+X*w-U*.23,centro-X*w-U*.23,centro-X*w+U*.994,centro+X*w+U*.994,d,OSCURO,PIEDRA)
	for extremo in [p,p-X*l]:
		liston(extremo+d*.1-U*1.48,extremo+d*.1-U*.165,.57,.286,d,GRIS,PIEDRA)
		liston(extremo+d*.16-U*.57,extremo+d*.16-U*.271,.678,.235,d,CAL,PIEDRA)
	for j in 9:
		var a:=PI*(j+.026)/9.
		var b:=PI*(j+.974)/9.
		var q:=centro+d*(.162 if j!=4 else .192)
		var h:=.69 if j!=4 else .596
		var k:Color=PIEDRAS[(j*3)%4] if j!=4 else CAL
		var a0:=q+X*((w-.374)*cos(a))+U*(h*sin(a))
		var a1:=q+X*((w-.074)*cos(a))+U*(.978*sin(a))
		var b0:=q+X*((w-.374)*cos(b))+U*(h*sin(b))
		var b1:=q+X*((w-.074)*cos(b))+U*(.978*sin(b))
		cara(a0,a1,b1,b0,d,k,PIEDRA)
		cara(a0,b0,b0-d*.166,a0-d*.166,-U,k.darkened(.3),PIEDRA)
		nivel=1
		cara(a1,b1,b1-d*.166,a1-d*.166,U,k,PIEDRA)
		nivel=0

func rosa(p:Vector3)->void:
	# Toda la marquetería en una cara. Evita discos superpuestos a distancia.
	var m:=p+U*.030
	var base:=v.size()
	disco(m,U,1.394,telas,19,56)
	for j in range(base,v.size()):
		datos[j]=Vector2(v[j].x-m.x,v[j].z-m.z)/1.394

# La misma huella de bronce del puerto y un paño propio para cada dirección.
func entrada()->void:
	var desde:=v.size()
	escudo()
	for j in range(desde,v.size()):
		if uv[j].x==PENDON:
			c[j]=telas.lightened(.31*(c[j].g-.13))
			uv[j].x=16.+insignia
	# El arco enmarca el hueco de 5,2 sin tocar el dintel de colisión.
	for cara_x in [-1,1]:
		var d:Vector3=X*cara_x
		var origen:=d*1.747+U*3.039
		for j in 15:
			var a:=PI*(j+.019)/15.
			var b:=PI*(j+.981)/15.
			var pie:=origen+d*(.177 if j==7 else .115)
			var radio:=1.705 if j==7 else 1.571
			var color:Color=ORO if j==7 else PIEDRAS[(3*j)%4].lightened(.09)
			var pa:=pie+Z*(2.52*cos(a))+U*(1.11*sin(a))
			var pb:=pie+Z*(2.52*cos(b))+U*(1.11*sin(b))
			var qa:=pie+Z*(2.99*cos(a))+U*(radio*sin(a))
			var qb:=pie+Z*(2.99*cos(b))+U*(radio*sin(b))
			nivel=0
			cara(pa,pb,qb,qa,d,color,PIEDRA)
			cara(pa,pa-d*.443,pb-d*.443,pb,-U,GRIS,PIEDRA)
			nivel=1
			cara(qa,qa-d*.4,qb-d*.4,qb,U,GRIS,PIEDRA)
			cara(pa,pa-d*.39,qa-d*.39,qa,Z,PIZARRA,PIEDRA)
			liston(pa+d*.014,pb+d*.014,.069,.051,d,ORO,METAL)
		for s in [-1,1]:
			var base:Vector3=origen+Z*(2.794*s)
			nivel=0
			liston(base-U*3.014,base,.431,.194,d,PIEDRAS[1],PIEDRA)
			for h in [-2.428,-.064]:
				liston(base+U*(h-.147),base+U*(h+.147),.582,.401,d,PIZARRA,PIEDRA)
				liston(base+U*(h+.041),base+U*(h+.107),.616,.422,d,LATON,METAL)
			nivel=1
			for j in 5:
				var p:=base-U*(.368+j*.439)
				liston(p-U*.209,p+U*.209,.419,.243,d,CAL.darkened(.064*(j%2)),PIEDRA)
	# Friso interior, sol naciente con rayos de dos largos.
	var m:=X*1.808+U*5.345
	nivel=0
	perfil(m-X*.395,m,.944,1.027,OSCURO,METAL,28)
	disco(m,X,1.027,ORO,METAL,28)
	disco(m+X*.008,X,.914,telas,ROBLE,28)
	disco(m+X*.03,X,.389,AMBAR,BLASON,28)
	for j in 12:
		var a:=j*PI/6.
		var d:=U*sin(a)+Z*cos(a)
		nivel=0
		liston(m+d*.466,m+d*(.83 if j%2==0 else .708),.105,.058,X,ORO,METAL)
	for s in [-1,1]:
		var f:Vector3=Z*s
		nivel=0
		liston(m+f*.957-U*.385,m+f*2.63-U*.385,.376,.485,X,telas,ROBLE)
		for j in [-1,1]:
			var p:Vector3=m-U*(.385+.211*j)
			liston(p+f*.873,p+f*2.69,.069,.505,X,ORO,METAL)
		nivel=1
		for j in 4:
			disco(m+X*.252-U*.385+f*(1.181+j*.405),X,.107,AMBAR,METAL,4)
		nivel=0
		perfil(f*4.1+U*9.1,f*4.1+U*9.46,.156,.01,ORO,METAL,8)
		bandera(f*4.1+U*8.993,-f,1.726,1.011,telas)

func bandera(o:Vector3,e:Vector3,ancho:float,alto:float,tono:Color)->void:
	# El borde del asta queda fijo. El vuelo se bifurca en dos puntas.
	nivel=0
	var f:=e.cross(U)
	var inicio:=v.size()
	for j in 7:
		var t:=j/6.
		for k in 13:
			var u:=k/12.
			var x:=u*ancho*(1.-.262*(1.-absf(t*2.-1.)))
			var p:=o+e*x-U*(alto*t+.091*u)+f*(u*.16*sin(u*8.62-t*1.81))
			punto(p,(f-e*(.326*cos(u*8.62-t*1.81))).normalized(),tono,PABELLON,u)
			datos[datos.size()-1]=Vector2(u,t)
			if k==0 or j==0:continue
			var a:=inicio+j*13+k
			tri(a-14,a-13,a)
			tri(a-14,a,a-1)

func atalaya(r:float,h:float)->void:
	# Cornisa, troneras y tejado con alero escalonado de doce hiladas.
	var y:=h+.393
	var copa:=U*y
	var alto:=r*1.9
	var ancho:=r+.668
	nivel=0
	perfil(copa-U*.14,copa+U*.031,ancho-.14,ancho+.014,ORO,METAL,32)
	perfil(copa-U*.287,copa-U*.138,r+.31,ancho-.133,OSCURO,ROBLE,32)
	var corte:=12
	for j in corte:
		var a:=j/float(corte)
		var b:=(j+1)/float(corte)
		var r0:=ancho*pow(1.-a,1.29)+.045
		var r1:=ancho*pow(1.-b,1.29)+.045
		var p:=copa+U*(a*alto+.021)
		var q:=copa+U*(b*alto+.021)
		var tinte:=Color("952638").lerp(Color("db5944"),.21+.34*a+azar(-.094,.133))
		var base:=v.size()
		perfil(p,q,r0,maxf(.028,r1-.093),tinte,TEJAS,32)
		for k in range(base,v.size()):
			var normal:=n[k]
			n[k]=(normal+U*((r0-r1+.093)*corte/alto)).normalized()
			datos[k]=Vector2(a,float(k%2))
		if j<11:perfil(q-U*.054,q,r1-.121,r1+.002,VINO,ROBLE,32)
	# Las tiras claras recortan la silueta y el borde de sombra bajo el vuelo.
	nivel=0
	perfil(copa-U*.953,copa-U*.77,r+.234,r+.27,PIZARRA,PIEDRA,32)
	perfil(copa-U*.779,copa-U*.724,r+.275,r+.276,CAL,PIEDRA,32)
	var pico:=copa+U*alto
	perfil(pico-U*1.032,pico+U*.26,.492,.097,ORO,METAL,16)
	perfil(pico-U*.956,pico-U*.84,.518,.492,VINO,METAL,16)
	perfil(pico,pico+U*2.37,.079,.049,OSCURO,METAL,8)
	perfil(pico+U*2.19,pico+U*2.38,.051,.168,ORO,METAL,8)
	perfil(pico+U*2.38,pico+U*2.776,.168,.006,ORO,METAL,8)
	bandera(pico+U*2.13,X,2.97 if r<4. else 3.59,1.21 if r<4. else 1.43,ROJO)
	for i in 16:
		var a:=i*PI/8.
		var d:=Z*cos(a)+X*sin(a)
		var p:=copa+d*(r+.186)
		nivel=1
		liston(p-U*.83-d*.119,p-U*.211+d*.222,.285,.265,Vector3(d.z,0,-d.x),PIEDRAS[i%4],PIEDRA)
		liston(p-U*.439,p-U*.283,.366,.463,d,GRIS,PIEDRA)
		if i%4==0 or (i%2==0 and r>4.):
			ventana(U*(h-2.35),d,r)
	for s in [-1,1]:
		nivel=0
		var p:Vector3=U*(.99 if s<0 else (1.+floorf((h-1.)/.55*.4)*(h-1.)/roundf((h-1.)/.55)))
		perfil(p-U*.067,p+U*.089,r+.354,r+.353,PIZARRA,PIEDRA,32)
		perfil(p+U*.09,p+U*.142,r+.36,r+.356,ORO,METAL,32)

func ventana(origen:Vector3,d:Vector3,r:float)->void:
	var e:=Vector3(d.z,0,-d.x)
	var m:=origen+d*(r+.21)
	nivel=0
	for j in 3:
		var w:float=[.59,.492,.322][j]
		var f:Vector3=m+d*(j*.039)
		var color:Color=[PIZARRA,CAL,Color("ffc074")][j]
		var tipo:=VIDRIO if j==2 else PIEDRA
		liston(f-U*.761,f+U*.216,w*2.,.144,d,color,tipo)
		for k in 8:
			var a:=k*PI/8.
			var b:=a+PI/8.
			var centro:=f+U*.214+d*.072
			var t:=v.size()
			punto(centro,d,color,tipo)
			punto(centro+e*(cos(a)*w)+U*(w*sin(a)),d,color,tipo)
			punto(centro+e*(cos(b)*w)+U*(w*sin(b)),d,color,tipo)
			tri(t,t+1,t+2)
	liston(m-U*.89,m-U*.715,1.423,.53,d,GRIS,PIEDRA)
	nivel=1
	liston(m-U*.72,m-U*.66,1.386,.546,d,ORO,METAL)
	var centro:=m+d*.173
	liston(centro-U*.691,centro+U*.587,.067,.07,d,OSCURO,METAL)
	liston(centro-e*.347+U*.022,centro+e*.347+U*.022,.063,.048,d,HIERRO,METAL)
	nivel=2
	disco(centro+d*.051+U*.022,d,.107,AMBAR,METAL,4)

func ronda(ancla:Vector3)->void:
	# Las caras externas del anillo están compuestas por 4 tramos de 26
	# segmentos. Este cuadrante se reutiliza girado para mantener las juntas.
	for i in range(2,28):
		var ang:=(i+.5)*PI/60.
		var d:=Vector3(cos(ang),0,sin(ang))
		var e:=Vector3(-d.z,0,d.x)
		var p:=d*(72.*cos(PI/120.))-ancla
		var f:=p+d*1.93
		nivel=0
		for y in [.945,6.346,6.98]:
			var q:Vector3=f+U*y
			liston(q-e*1.947,q+e*1.947,.207,.363,d,GRIS if y<6.9 else CAL,PIEDRA)
		for s in [-1,1]:
			var q:Vector3=f+e*(s*.947)
			var interno:=q-d*3.68
			nivel=0
			for k in [q-d*.155,interno]:
				liston(k+U*8.088,k+U*8.269,1.207,.636,d,CAL,PIEDRA)
			nivel=1
			liston(q+U*6.461,q+U*6.907,.462,.49,d,PIEDRAS[i%4],PIEDRA)
			liston(q+U*6.683,q+U*6.872,.573,.605,d,PIEDRAS[(i+1)%4],PIEDRA)
		if i in [4,10,13,16,19,25]:
			contrafuerte(f,d,e)
		if i in [5,11,14,17,23]:
			nivel=1
			var t:=f+U*4.378
			liston(t-U*.853,t+U*.873,.421,.182,d,PIEDRAS[0],PIEDRA)
			liston(t-U*.72,t+U*.701,.166,.19,d,OSCURO,PIEDRA)
			liston(t-e*.44+U*.318,t+e*.44+U*.318,.135,.196,d,PIZARRA,PIEDRA)
			liston(t-e*.338-U*.847,t+e*.338-U*.847,.169,.331,d,CAL,PIEDRA)
		if i in [3,12,18,26]:
			gonfalon(f+U*6.133,d,e)
		if i in [5,9,14,17,20,24]:
			hiedra(f+U*6.98,d,e)

func contrafuerte(o:Vector3,d:Vector3,e:Vector3)->void:
	nivel=0
	var m:=o+d*.13
	liston(m-U*.19,m+U*6.311,1.14,.355,d,GRIS,PIEDRA)
	for k in 11:
		var h:=k*.559
		var p:=m+U*h
		var a:=1.41 if k<3 or k>=9 else 1.25
		var color:Color=PIEDRAS[k%4].lerp(GRIS,.52)
		nivel=1
		liston(p,p+U*.541,a,.95-.047*k,d,color,PIEDRA)
	nivel=0
	for h in [.44,1.542,5.47,6.113]:
		var p:Vector3=m+U*h
		liston(p-U*.109,p+U*.109,1.562,1.12 if h<2. else .878,d,CAL,PIEDRA)
	liston(m+U*5.203,m+U*5.399,1.267,.711,d,PIZARRA,PIEDRA)
	nivel=1
	var b:=m+d*.416+U*4.286
	disco(b,d,.463,PIZARRA,PIEDRA,4)
	disco(b+d*.017,d,.373,LATON,METAL,4)
	disco(b+d*.022,d,.291,ROJO,ROBLE,4)
	disco(b+d*.026,d,.131,AMBAR,METAL,4)

func gonfalon(p:Vector3,d:Vector3,e:Vector3)->void:
	nivel=0
	var o:=p+d*.578
	perfil(o-e*1.28,o+e*1.28,.068,.068,ORO,METAL,8)
	for s in [-1,1]:
		var q:Vector3=o+e*(s*.866)
		perfil(q,q-d*.771,.051,.051,HIERRO,METAL,6)
	var inicio:=v.size()
	for j in 11:
		var t:=j/10.
		for k in 9:
			var u:=k/8.
			var onda:=.087*sin(17.*u+t*1.244)
			var l:=o+e*((u-.5)*2.136)+d*onda-U*t*(3.111+.81*(1.-absf(u*2.-1.)))
			punto(l,(d-e*.33*cos(17.*u+t*1.244)).normalized(),ROJO,PENDON,t)
			datos[datos.size()-1]=Vector2(u,t)
			if k==0 or j==0:continue
			var a:=inicio+j*9+k
			tri(a-10,a-9,a)
			tri(a-10,a,a-1)

func hiedra(p:Vector3,d:Vector3,e:Vector3)->void:
	for j in 7:
		var alto:=azar(1.18,3.932)
		var f:=azar(-1.45,1.45)
		var q:=p+e*f+d*.414
		for k in range(1,11):
			var t:=k*.1
			var a:Vector3=q-U*(alto*.1)+e*azar(-.079,.078)+d*.006
			nivel=2
			perfil(q,a,.014,.011,Color("556127"),ROBLE,4)
			nivel=1
			var tono:=Color("31614a").lerp(Color("99b43c"),azar(.14,.91))
			for s in [-1,1]:
				var fin:Vector3=q+e*(s*azar(.187,.352))-U*azar(.137,.303)+d*azar(.041,.128)
				var medio:=(q+fin)*.5+d*.077
				var ancho:=(fin-q).cross(d).normalized()*(.16-.052*t)
				var base:=v.size()
				for l in [q,medio-ancho,fin,medio+ancho,medio+d*.059]:
					punto(l,(d+(l-medio)*2.).normalized(),tono,HOJA,clampf((q-l).length()*1.67,0.,1.))
				for h in 4:tri(base+h,base+(h+1)%4,base+4)
			q=a
