extends "res://juego3d/mundo/senda.gd"
## Relieve de la costa oeste. El muestreo mundial hace coincidir los trozos vecinos.
const ZONA:=Rect2i(90,438,45,57)
const N:=12
const PASO:=3.0/N
var celdas:={}
var cotas:={}
var agua:={}
var muestras:={}
var viento:=PackedVector2Array()
var cuerpo:=PackedVector3Array()
var ruido:=FastNoiseLite.new()
var mundo
static var material:ShaderMaterial

func _init()->void:
	ruido.seed=7046
	ruido.frequency=1.0
	ruido.fractal_octaves=3

func cota(c:Vector2i)->float:
	if not cotas.has(c):
		var centro:=c*3+Vector2i.ONE
		cotas[c]=mundo.superficie(centro)
		agua[c]=mundo.clase_en(centro)!=0
	return cotas[c]

func altura(p:Vector2)->float:
	if muestras.has(p):return muestras[p]
	var u:=p/3.0-Vector2.ONE*0.5
	var o:=Vector2i(u.floor())
	var f:=u-Vector2(o)
	var a:=cota(o)
	var b:=cota(o+Vector2i.RIGHT)
	var c:=cota(o+Vector2i.DOWN)
	var d:=cota(o+Vector2i.ONE)
	var limite:=minf(minf(p.x-90,135-p.x),minf(p.y-438,495-p.y))
	var peso:=smoothstep(0,1.85,limite)
	var rug:=ruido.get_noise_2dv(p*0.38)
	var ond:=ruido.get_noise_2dv(p*0.17)
	var x:=smoothstep(0,1,f.x+sin(PI*f.x)*ond*0.27*peso)
	var z:=smoothstep(0,1,f.y+sin(PI*f.y)*rug*0.25*peso)
	var h:=lerpf(lerpf(a,b,x),lerpf(c,d,x),z)
	var ruta:=smoothstep(0.68,2.3,distancia(p)) if p.x>122 else 1.0
	var relieve:=absf(a-b)+absf(c-d)+absf(a-c)+absf(b-d)
	h+=peso*(0.18*rug+0.29*ond+0.082*ruido.get_noise_2dv(p*1.6))*lerpf(0.13,1.0,ruta)
	if relieve>7.0:h+=peso*rug*0.49
	# Encuentro a nivel con el empedrado que ya existe al sur.
	if p.y>492 and p.x>=129:h=lerpf(h,15.0,smoothstep(492,495,p.y))
	muestras[p]=h
	return h

func normal_en(p:Vector2)->Vector3:
	var x:=Vector2(PASO,0)
	var z:=Vector2(0,PASO)
	return Vector3(altura(p-x)-altura(p+x),2*PASO,altura(p-z)-altura(p+z)).normalized()

func tinte(p:Vector2,h:float,normal:Vector3)->Color:
	var mancha:=ruido.get_noise_2dv(p*0.61)
	var grano:=ruido.get_noise_2dv(p*2.2)
	var banda:=sin(8*h+4*mancha+0.8*p.x+0.61*p.y)
	var tierra:=Color("794535").lerp(Color("c88950"),clampf(0.41+0.42*mancha+0.17*banda+0.30*grano,0,1))
	var roca:=Color("635759").lerp(Color("a2937d"),0.43+0.33*mancha+0.26*grano)
	tierra=tierra.lerp(roca,smoothstep(0.35,0.87,1.0-normal.y+0.4*mancha))
	var verde:=Color("377351").lerp(Color("afc555"),clampf(0.55+0.59*mancha+0.41*grano+0.2*sin(p.y),0,1))
	var color:=tierra.lerp(verde,smoothstep(0.72,0.956,normal.y+mancha*0.14+grano*0.065))
	if p.x>121:
		var d:=distancia(p)
		var camino:=Color("aa7149").lerp(Color("e5c083"),clampf(0.75-0.32*d+mancha*0.48+grano*0.22,0,1))
		color=color.lerp(camino,1.0-smoothstep(0.72,1.48,d+mancha*0.47+grano*0.24))
		if d<1.9:
			var humedad:=smoothstep(-0.36,0.36,ruido.get_noise_2dv(p*0.39)+0.35*mancha-0.14)
			var huella:=1.0-smoothstep(0.03,0.26,absf(d-0.48+0.18*mancha+0.065*sin(2.5*p.y)))
			var marca:=huella*smoothstep(-0.52,0.12,ruido.get_noise_2dv(p*0.24)+grano*0.38)
			var borde:=smoothstep(0.61,1.18,d+mancha*0.4)
			var barro:=Color("714735").lerp(Color("ac7549"),0.53+grano*0.48)
			camino=camino.lerp(barro,clampf(0.44*humedad+0.51*marca+borde*0.48,0,0.9))
			camino=camino.lerp(Color("efd09a"),(1.0-smoothstep(0.04,0.39,d))*(1.0-humedad)*0.43)
			var desgaste:=camino.lerp(verde,smoothstep(0.84,1.4,d+mancha*0.54+grano*0.31))
			color=color.lerp(desgaste,smoothstep(466,467,p.y)*(1.0-smoothstep(492,494,p.y))*(1.0-smoothstep(1.36,1.9,d)))
	return color

func ribete(a:Vector3,b:Vector3,normal:Vector3)->void:
	var k:=v.size()
	for q in [a,b]:
		var p:Vector3=q
		var f:=ruido.get_noise_2d(q.x*2,q.z*2)
		for j in 5:
			var y:=lerpf(p.y,0.0,j*0.25)
			var e:=normal*(0.15+0.12*f)*sin(j*PI/4)
			punto(Vector3(p.x,y,p.z)+e,normal,Color("a37657").darkened(clampf(0.12+0.11*j+0.11*f,0,0.66)))
	for j in 4:
		tri(k+j,k+j+1,k+j+5)
		tri(k+j+1,k+j+6,k+j+5)

func suelo_nuevo(celda:Vector2i)->void:
	var inicio:=v.size()
	var origen:=Vector2(celda*3)
	for j in N+1:
		for i in N+1:
			var p:=origen+Vector2(i,j)*PASO
			var h:=altura(p)
			var nor:=normal_en(p)
			var k:=v.size()
			var tono:=tinte(p,h,nor)
			var penumbra:=sombra_copa(p)*(0.75+0.32*ruido.get_noise_2dv(p*1.76))
			punto(Vector3(p.x,h,p.y),nor,tono.lerp(tono*Color(0.52,0.69,0.77),penumbra))
			if i>0 and j>0:
				tri(k-N-2,k-N-1,k)
				tri(k-N-2,k,k-1)
	for dir in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
		var otra:Vector2i=celda+dir
		cota(otra)
		if ZONA.has_point(otra*3) and not agua[otra]:continue
		var k:=inicio+(N if dir.x>0 else 0)+(N*(N+1) if dir.y>0 else 0)
		var paso:=N+1 if dir.x!=0 else 1
		for j in N:
			ribete(v[k+j*paso],v[k+(j+1)*paso],Vector3(dir.x,0,dir.y))

func incrustar(q:Vector3,tam:Vector3,tono:Color,musgo:bool)->void:
	var k:=v.size()
	bulto(q,tam,tono,musgo)
	# El anillo inferior penetra en el suelo también en la cara cuesta abajo.
	for i in 7:
		var p:=v[k+i]
		var h:=altura(Vector2(p.x,p.z))
		p.y=minf(p.y,h-maxf(0.038,0.25*tam.x))
		v[k+i]=p
		for fila in [7,14]:
			var a:=v[k+i+fila]
			a.y+=clampf((h-q.y)*0.4,-tam.y*0.32,tam.y*0.39)
			v[k+i+fila]=a
		if i>0 and i<6:tri(k,k+i+1,k+i)

# Posición, semieje largo, altura y dirección de cada veta. El mismo punto
# de anclaje decide el trozo propietario, incluso cuando cruza su borde.
const VETAS:=[
	[Vector2(124.05,482.89),1.69,1.52,1.17],
	[Vector2(123.43,476.96),1.91,1.27,-0.79],
	[Vector2(122.94,471.33),1.57,1.67,-0.54],
	[Vector2(119.74,486.13),1.89,1.34,0.32],
	[Vector2(117.68,480.82),2.42,1.85,0.39],
	[Vector2(112.88,483.88),1.91,1.73,-0.37],
	[Vector2(111.05,475.62),2.33,2.03,1.27],
	[Vector2(114.91,469.81),1.81,1.44,1.09],
	[Vector2(111.24,467.12),1.17,0.83,0.84],
	[Vector2(121.92,488.68),1.22,0.84,0.16],
	[Vector2(118.31,463.72),2.15,1.39,-0.64],
	[Vector2(120.16,459.28),1.44,1.13,-0.87],
	[Vector2(110.86,455.97),1.68,1.61,0.58],
	[Vector2(116.81,449.28),2.07,1.32,0.88],
	[Vector2(103.96,466.21),1.97,1.51,1.30],
	[Vector2(106.17,477.29),1.54,1.24,-1.01]
]

# Dos hendiduras angostas en el contorno quebrado. Cada labio tiene su
# propia normal para retener el filo bajo la luz rasante.
const CONTORNO:=[
	Vector2(0.91,0.24),Vector2(0.58,0.52),Vector2(0.27,0.59),
	Vector2(0.22,0.43),Vector2(0.19,0.60),Vector2(-0.39,0.64),
	Vector2(-0.87,0.46),Vector2(-1.0,0.06),Vector2(-0.85,-0.39),
	Vector2(-0.41,-0.57),Vector2(-0.29,-0.58),Vector2(-0.26,-0.44),
	Vector2(-0.21,-0.61),Vector2(0.51,-0.49),Vector2(0.95,-0.19)
]
const NIVEL:=[-0.24,0.12,0.39,0.42,0.46,0.71,0.74,0.78,0.94,1.0]
const PERFIL:=[0.97,1.01,0.95,0.94,0.93,0.83,0.815,0.80,0.66,0.38]
const SOMBRA:=[0.47,0.15,0.04,0.035,0.03,0.05,0.04,0.03,0.0,0.0]

func afloramiento(p:Vector2,radio:float,alto:float,giro:float)->void:
	var centro:=altura(p)
	var tono:=Color("766463").lerp(Color("ad9981"),rng.randf_range(0.19,0.84))
	var sesgo:=Vector2(rng.randf_range(-0.32,0.29),rng.randf_range(-0.15,0.18))
	var caida:=rng.randf_range(-0.27,0.29)
	var ancho:=rng.randf_range(0.68,1.12)
	# Fase propia de la piedra, sin consumir la semilla de las lajas vecinas.
	var fase:=fposmod(p.x*7.51+p.y*4.23,TAU)
	var corte:=0.085*sin(fase*4.0)
	var lados:=CONTORNO.size()
	var anillos:=PackedVector3Array()
	var tintas:=PackedColorArray()
	var cumbre:=p+sesgo.rotated(giro)*radio
	var cima:=Vector3(cumbre.x,centro+alto*1.04,cumbre.y)
	for i in lados:
		var eje:Vector2=CONTORNO[i]*Vector2(1,ancho)
		var grieta:=i==3 or i==11
		if i not in [2,3,4,10,11,12]:eje*=rng.randf_range(0.84,1.08)
		var rotura:=rng.randf_range(-0.048,0.048)
		var borde:=p+eje.rotated(giro)*radio
		var desnivel:=altura(borde)-centro
		var liquen:=ruido.get_noise_2dv(borde*0.79)
		var ang:=eje.angle()
		var bajo:=smoothstep(-0.26,0.73,sin(ang*1.8+fase)+0.36*cos(ang*4.0-fase))
		var alto_corte:=smoothstep(-0.14,0.78,cos(ang*2.2-fase*1.8)+0.25*sin(ang*4.0))
		var plano:=0.12*eje.x*sin(fase)+0.13*eje.y*cos(fase)+corte
		var punta:=0.14*sin(ang*2.0+fase)+0.065*cos(ang*3.0-fase)
		var falla:=0.0
		for j in NIVEL.size():
			var t:float=NIVEL[j]
			var veta:=bajo if j==3 else (alto_corte if j==6 else 0.0)
			var r:float=PERFIL[j]+0.038*sin(3*eje.x+t*5+giro)-veta*0.078
			r+=punta*t*t
			if grieta:
				falla=smoothstep(-0.33,0.71,sin(t*4.7+fase+i*0.45))
				r+=0.27*(1.0-falla)
			var deriva:=Vector2(0.065*sin(9*t+giro),0)
			var q:=p+(eje*r+sesgo*t+deriva).rotated(giro)*radio
			var estrato:=plano*sin(t*PI)+punta*t*t*0.67
			if j>=5 and j<=7:estrato+=0.046*sin(ang*3.0+fase)
			var y:=centro+alto*(t+eje.x*caida+rotura+0.096*eje.y*sin(4*t+giro)+estrato)
			y+=desnivel*lerpf(0.55,0.12,clampf(t,0,1))
			if j==0:y=minf(y,altura(q)-0.46) # base enterrada
			if grieta:y-=alto*0.048*falla
			anillos.append(Vector3(q.x,y,q.y))
			var color:=tono.lightened(0.10*t+rotura).darkened(SOMBRA[j]+0.42*veta)
			if j>=7 and liquen+0.16*(j-8)>-0.02:
				color=color.lerp(Color("54682c").lerp(Color("a3b952"),clampf(liquen+0.18*(j-7),0,1)),0.89)
			if grieta:color=color.darkened(0.57*falla)
			tintas.append(color)
	var filas:=NIVEL.size()
	for i in lados:
		var origen:=i*filas
		var vecino:=((i+1)%lados)*filas
		for j in filas-1:
			var a:=origen+j
			var b:=vecino+j
			var tangente:=anillos[b]-anillos[a]
			var nor:=(anillos[a+1]-anillos[a]).cross(tangente).normalized()
			var nor2:=(anillos[b+1]-anillos[a+1]).cross(anillos[b]-anillos[a+1]).normalized()
			var suave:=(nor+nor2).normalized()
			var k:=v.size()
			punto(anillos[a],nor,tintas[a])
			punto(anillos[b],suave,tintas[b])
			punto(anillos[a+1],suave,tintas[a+1])
			punto(anillos[b+1],nor2,tintas[b+1])
			tri(k,k+1,k+2)
			tri(k+1,k+3,k+2)
		var fin:=origen+filas-1
		var otro:=vecino+filas-1
		var arriba:=(cima-anillos[fin]).cross(anillos[otro]-anillos[fin]).normalized()
		var k:=v.size()
		punto(anillos[fin],arriba,tintas[fin])
		punto(anillos[otro],arriba,tintas[otro])
		punto(cima,Vector3.UP,tono.lerp(Color("8aa141"),0.73))
		tri(k,k+1,k+2)

func roquedos()->void:
	for veta in VETAS:
		var p:Vector2=veta[0]
		if not celdas.has(Vector2i((p/3).floor())):continue
		rng.seed=hash(Vector2i(p*100))
		var radio:float=veta[1]
		var giro:float=veta[3]
		afloramiento(p,radio,veta[2],giro)
		# Lajas desplazadas en la misma dirección geológica, de alturas desiguales.
		for lado in [-1,1]:
			var q:=p+Vector2(lado*0.85,rng.randf_range(-0.51,0.42)).rotated(giro)*radio
			var r:=radio*rng.randf_range(0.36,0.61)
			if distancia(q)<1.85+1.25*r or mundo._arboles.has(Vector2i((q/3).floor())*3+Vector2i.ONE):continue
			afloramiento(q,r,veta[2]*rng.randf_range(0.32,0.68),giro+rng.randf_range(-0.41,0.38))

# La base coincide con la que usa bosque.plantar. Las raíces se abren
# junto a la piedra, siguiendo el relieve hasta desaparecer en la tierra.
func raices(p:Vector2,destino:Vector2)->void:
	if not celdas.has(Vector2i((p/3).floor())) or not mundo._arboles.has(Vector2i(p)):return
	var eje:=(destino-p).normalized()
	for brazo in [-1,0,1]:
		var dir:=eje.rotated(brazo*0.61)
		var lateral:=dir.orthogonal()
		var largo:=p.distance_to(destino)*(0.94 if brazo==0 else 1.21)
		var inicio:=v.size()
		for i in 17:
			var t:=i/16.0
			var q:=p+dir*largo*t+lateral*(0.16*sin(t*8+brazo)*sin(PI*t))
			var h:=altura(q)+0.43*pow(1.0-t,8)+0.052-0.17*smoothstep(0.77,1,t)
			var r:=lerpf(0.215,0.018,sqrt(t))
			for j in 7:
				var a:=TAU*j/7
				var radial:=Vector3(lateral.x*cos(a),sin(a),lateral.y*cos(a))
				var madera:=Color("503329").lerp(Color("a16a3c"),0.4+0.35*sin(a)+0.13*cos(a*3))
				punto(Vector3(q.x,h,q.y)+radial*r,radial,madera)
				if i==0:continue
				var k:=inicio+(i-1)*7+j
				var b:=inicio+(i-1)*7+(j+1)%7
				tri(k,b,k+7)
				tri(b,b+7,k+7)

func sembrar(celda:Vector2i)->void:
	rng.seed=hash(Vector3i(celda.x,2719,celda.y))
	for i in 66:
		var p:=Vector2(celda*3)+Vector2(rng.randf_range(0.03,2.97),rng.randf_range(0.03,2.97))
		var u:=(p*4).floor()*PASO
		var f:=(p-u)*4
		var a:=altura(u)
		var b:=altura(u+Vector2(PASO,0))
		var c:=altura(u+Vector2(0,PASO))
		var d:=altura(u+Vector2.ONE*PASO)
		var h:=a+(b-a)*f.x+(d-b)*f.y if f.x>=f.y else a+(c-a)*f.y+(d-c)*f.x
		var q:=Vector3(p.x,h-0.012,p.y)
		var dist:=distancia(p) if p.x>121 else 10.0
		var pendiente:=maxf(absf(b-a),absf(c-a))*4
		var parche:=ruido.get_noise_2dv(p*0.44)
		if dist>1.13+parche*0.34 and pendiente<0.72 and rng.randf()<0.58+parche*0.82:
			var k:=v.size()
			vegetacion(q,rng.randf_range(0.51,1.23))
			for j in range(k,v.size()):
				viento.append(Vector2(maxf(0,v[j].y-q.y),1))
		elif i<5 and dist>1.38 and (pendiente>0.48 or parche>0.36):
			var r:=rng.randf_range(0.073,0.32)
			if i==0 and pendiente>0.75:r*=2.15
			incrustar(q,Vector3(r*1.37,r*rng.randf_range(0.42,0.94),r),Color("776361").lerp(Color("9c856d"),rng.randf()),pendiente<0.8)
		elif i<19 and (pendiente>0.38 or dist<1.45):
			var r:=rng.randf_range(0.023,0.097)
			incrustar(q+Vector3.UP*0.014,Vector3(r,r*0.45,r*0.79),Color("825e49").lerp(Color("c19e74"),rng.randf()),false)
		viento.resize(v.size())

func montar(nodo:Node3D,pisos:Dictionary,pasto:Dictionary,grupos:Array,m)->void:
	mundo=m
	var elegidas:=celdas
	for celda in pisos:
		if ZONA.has_point(celda*3) and m.clase_en(celda*3+Vector2i.ONE)==0:
			elegidas[celda]=true
			pasto.erase(celda)
			suelo_nuevo(celda)
	if elegidas.is_empty():return
	roquedos()
	for i in idx:cuerpo.append(v[i])
	var forma:=ConcavePolygonShape3D.new()
	forma.backface_collision=true
	forma.set_faces(cuerpo)
	var colision:=CollisionShape3D.new()
	colision.shape=forma
	var base:=StaticBody3D.new()
	base.name="SueloLadera"
	base.add_child(colision)
	nodo.add_child(base)
	for g in grupos:
		var q:Vector3=g[1]
		if elegidas.has(Vector2i((Vector2(q.x,q.z)/3).floor())):
			g[1].y=altura(Vector2(q.x,q.z))-0.055
	raices(Vector2(124.5,472.5),Vector2(122.94,471.33))
	raices(Vector2(109.5,466.5),Vector2(111.24,467.12))
	raices(Vector2(121.5,460.5),Vector2(120.16,459.28))
	raices(Vector2(109.5,457.5),Vector2(110.86,455.97))
	# Completar las bases restantes sin afectar las cuatro raíces de V21.
	for celda in elegidas:
		var centro:Vector2i=celda*3+Vector2i.ONE
		if not mundo._arboles.has(centro) or centro in [Vector2i(124,472),Vector2i(109,466),Vector2i(121,460),Vector2i(109,457)]:continue
		var p:=Vector2(centro)+Vector2.ONE*0.5
		var nrm:=normal_en(p)
		var hacia:=Vector2(nrm.x,nrm.z).normalized()
		if hacia.length_squared()<0.5:hacia=Vector2.RIGHT
		var destino:=p+hacia*1.07
		if distancia(destino)>1.55 and ZONA.has_point(Vector2i(destino)):raices(p,destino)
	viento.resize(v.size())
	for celda in elegidas:orilla(celda)
	cantos_del_cauce()
	fino=true
	for celda in elegidas:
		sembrar(celda)
		hojarasca(celda)
		juncos(celda)
		sotobosque(celda)
		pisos.erase(celda)
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_TEX_UV]=viento
	datos[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.023:lejos})
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/ladera.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var mi:=MeshInstance3D.new()
	mi.name="Ladera"
	mi.mesh=malla
	mi.material_override=material
	mi.extra_cull_margin=0.26
	nodo.add_child(mi)

# Proyectar sobre los mismos dos triángulos que suelo_nuevo, también
# en los cambios de sector. Los detalles se añaden después de la física.
func apoyo(p:Vector2,offset:float)->Vector3:
	var u:=(p/PASO).floor()*PASO
	var f:=(p-u)/PASO
	var a:=altura(u)
	var d:=altura(u+Vector2.ONE*PASO)
	var h:=a*(1.0-maxf(f.x,f.y))+d*minf(f.x,f.y)
	h+=absf(f.x-f.y)*altura(u+(Vector2.RIGHT if f.x>f.y else Vector2.DOWN)*PASO)
	return Vector3(p.x,h+offset,p.y)

func hoja(p:Vector2,eje:Vector2,r:float,c:Color)->void:
	var lado:=eje.orthogonal()
	var k:=v.size()
	var nor:=normal_en(p)
	for j in 5:
		var t:=j*0.25
		var q:=p+eje*r*(2*t-1)+lado*r*t*t*0.18
		var ancho:=r*0.51*sin(t*PI)*lerpf(1.19,0.74,t)
		punto(apoyo(q-lado*ancho,0.011+r*0.19*t*t),nor,c.darkened(0.22))
		punto(apoyo(q,0.014+r*(0.19*t*t+0.13*sin(PI*t))),nor,c.lightened(0.17))
		punto(apoyo(q+lado*ancho,0.011+r*0.19*t*t),nor,c)
		if j>0:
			for i in 2:
				var l:=k+3*(j-1)+i
				tri(l,l+1,l+3)
				tri(l+1,l+4,l+3)

func grieta(p:Vector2,eje:Vector2,r:float,bifurcar:bool)->void:
	var k:=v.size()
	var q:=p
	for i in 8:
		var ancho:=r*(0.14+sin(i*PI/7.0))*rng.randf_range(0.55,1.2)
		var lado:=eje.orthogonal()*ancho
		var nor:=normal_en(q)
		punto(apoyo(q-lado,0.004),nor,Color("99603a"))
		punto(apoyo(q,0.004),nor,Color("5a3529"))
		punto(apoyo(q+lado,0.004),nor,Color("dfb573"))
		if i>0:
			for j in 2:
				var l:=k+3*(i-1)+j
				tri(l,l+1,l+3)
				tri(l+1,l+4,l+3)
		q+=eje.rotated(rng.randf_range(-0.79,0.79))*r*rng.randf_range(3.1,6.1)
	if bifurcar:
		var b:=v[k+10]
		grieta(Vector2(b.x,b.z),eje.rotated(1.21),r*0.55,false)

func hojarasca(celda:Vector2i)->void:
	if distancia(Vector2(celda*3)+Vector2.ONE*1.5)>3.85:return
	rng.seed=hash(Vector3i(celda.x,23947,celda.y))
	for j in 54:
		var p:=Vector2(celda*3)+Vector2(rng.randf(),rng.randf())*3.0
		if p.y<466 or p.y>493.2 or p.x>134.4:continue
		var d:=distancia(p)
		if d>1.42:continue
		var eje:=Vector2.RIGHT.rotated(rng.randf()*TAU)
		if d<0.78 and j<6 and ruido.get_noise_2dv(p*0.66)>-0.05:
			grieta(p,eje,rng.randf_range(0.007,0.016),true)
		if d<0.68 and rng.randf()>0.045:continue
		var grupo:=ruido.get_noise_2dv(p*1.41)
		if grupo>0.19:
			var base:=Color("b45622").lerp(Color("f2c24e"),rng.randf())
			if p.x>128.5:base=Color("de6686").lerp(Color("ffbfcc"),rng.randf())
			for i in 3:
				hoja(p+eje*i*0.097,eje.rotated(i*2.18),rng.randf_range(0.042,0.105),base.darkened(rng.randf()*0.27))
		elif grupo< -0.12:
			for i in 3:
				var r:=rng.randf_range(0.026,0.093)/(1.0+i*0.42)
				var q:=p+eje*i*0.086
				var c:=Color("67544b").lerp(Color("cdab7f"),rng.randf())
				incrustar(apoyo(q,-r*0.13),Vector3(r,r*0.59,r*0.72),c,false)
		elif d>0.89+grupo*0.9 and j<28:
			var k:=v.size()
			var q:=apoyo(p,-0.013)
			viento.resize(k)
			vegetacion(q,rng.randf_range(0.32,0.72))
			for i in range(k,v.size()):
				viento.append(Vector2(maxf(0,v[i].y-q.y),1))
	viento.resize(v.size())

# Ribera visual de la ladera, fuera del paso y dentro del límite del canal.
# Se comparte cada perfil por coordenada mundial en los bordes de trozo.
func perfil_orilla(z:float)->Vector4:
	var h:=altura(Vector2(135,z))
	var c:=Vector2i(136,clampi(floori(z),438,494))
	var nivel:float=mundo.superficie(c)
	# Bajar por la cara del salto. En la junta exacta usar el nivel inferior.
	for signo in [-1,1]:
		var otro:=Vector2i(136,clampi(floori(z+signo*1.45),438,494))
		var salto:float=mundo.superficie(otro)
		if salto<nivel:
			var borde:=ceilf(z/3)*3 if signo==1 else floorf(z/3)*3
			nivel=lerpf(salto,nivel,smoothstep(0,1.45,absf(z-borde)))
	var f:=ruido.get_noise_2d(z*0.32,12)
	var g:=ruido.get_noise_2d(z*1.7,81)
	var retiro:=smoothstep(438,439.5,z)*(1.0-smoothstep(493.2,495,z))
	var ancho:=clampf(0.84+f*0.77+g*0.24+0.18*sin(z*1.7),0.43,1.48)*retiro
	return Vector4(h,nivel,ancho,g)

func orilla(celda:Vector2i)->void:
	if celda.x!=44 or mundo.clase_en(celda*3+Vector2i(4,1))!=1:return
	rng.seed=hash(Vector3i(2409,celda.y,103))
	var inicio:=v.size()
	for i in 13:
		var z:=celda.y*3.0+i*PASO
		var a:=perfil_orilla(z)
		var margen:=a.x-a.y
		var musgo:=smoothstep(-0.25,0.36,ruido.get_noise_2d(11,z*0.73))
		var limo:=Color("80583f").lerp(Color("c49a69"),clampf(0.45+a.w*0.59,0,1))
		var verde:=Color("476039").lerp(Color("91a84c"),musgo)
		var humedo:=Color("594439").lerp(Color("414c3c"),musgo)
		var tonos:=[tinte(Vector2(135,z),a.x,normal_en(Vector2(135,z))),verde,limo.lerp(verde,musgo*0.72),limo,humedo,Color("313c39"),Color("344742")]
		var xs:=[0.0,0.13,0.38+a.w*0.09,0.61,0.83,1.0,1.19]
		var ys:=[margen,margen*0.94,margen*0.55+0.06*a.w,0.14+0.045*a.w,0.061+a.w*0.04,0.008+0.043*a.w,-0.24]
		for j in 7:
			var nor:=Vector3(0.31 if j==0 or j>=3 else 1.0,1.0,-a.w*0.44).normalized()
			var q:=Vector3(135+a.z*float(xs[j]),a.y+float(ys[j]),z)
			punto(q,nor,tonos[j])
			if i>0 and j>0:
				var k:=inicio+i*7+j
				tri(k-8,k-7,k)
				tri(k-8,k,k-1)
	# Cantos erosionados en grupos con la base sumergida.
	for i in 6:
		var z:=celda.y*3+rng.randf_range(0.18,2.82)
		var a:=perfil_orilla(z)
		if a.z<0.29:continue
		var lado:=rng.randf_range(0.52,1.04)
		var radio:=rng.randf_range(0.115,0.34)
		var tono:=Color("584c46").lerp(Color("a28c76"),rng.randf())
		for j in 3:
			var r:=radio/(1.0+j*0.83)
			var p:=Vector3(135+a.z*lado+j*0.084,a.y-0.044,z+radio*j*0.64)
			var k:=v.size()
			bulto(p,Vector3(r*1.12,r*0.85+0.09,r*1.41),tono,j==0 and lado<0.79)
			for l in range(k,v.size()):
				col[l]=col[l].darkened(0.37*(1.0-smoothstep(a.y,a.y+0.15,v[l].y)))
	viento.resize(v.size())

func juncos(celda:Vector2i)->void:
	if celda.x!=44 or mundo.clase_en(celda*3+Vector2i(4,1))!=1:return
	rng.seed=hash(Vector3i(24,celda.y,81))
	for i in 9:
		var z:=celda.y*3+rng.randf_range(0.13,2.87)
		var a:=perfil_orilla(z)
		if a.z<0.38 or ruido.get_noise_2d(z*0.54,7)<-0.07:continue
		var q:=Vector3(135+a.z*rng.randf_range(0.62,0.97),a.y-0.083,z)
		var alto:=rng.randf_range(0.34,0.88)
		for j in 11:
			var t:=j*2.4
			var eje:=Vector3(cos(t),0,sin(t))
			var lateral:=eje.cross(Vector3.UP)*rng.randf_range(0.013,0.037)
			var base:=q+eje*0.085
			var y:=alto*rng.randf_range(0.57,1.27)
			var k:=v.size()
			var c:=Color("668435").lerp(Color("c5c957"),rng.randf())
			punto(base-lateral,Vector3.UP,Color("344633"))
			punto(base+lateral,Vector3.UP,Color("344633"))
			var mitad:=base+(Vector3.UP*0.6+eje*0.086)*y
			punto(mitad-lateral*0.65,Vector3.UP-eje,c.darkened(0.27))
			punto(mitad+lateral*0.65,Vector3.UP+eje,c)
			punto(base+(Vector3.UP+eje*rng.randf_range(0.18,0.56))*y,Vector3.UP,c.lightened(0.19))
			tri(k,k+1,k+2)
			tri(k+1,k+3,k+2)
			tri(k+2,k+3,k+4)
			for l in range(k,v.size()):
				viento.append(Vector2(maxf(0,v[l].y-base.y)*0.42,1))

func contiene(x:int,z:int)->bool:
	return celdas.has(Vector2i(floori(x/3.0),floori(z/3.0)))

# La sombra difusa se calcula una vez por vértice, en coordenadas del mapa.
# Las copas vecinas tiñen los bordes aunque no haya sombras en el teléfono.
func sombra_copa(p:Vector2) -> float:
	var origen:=Vector2i(((p-Vector2.ONE*1.5)/3.0).floor())*3+Vector2i.ONE
	var peso:=0.0
	for d in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
		var c:Vector2i=origen+d*3
		if mundo._arboles.has(c):
			var q:=p-Vector2(c)-Vector2.ONE*0.5
			peso=maxf(peso,1.0-smoothstep(0.18,7.45,q.length_squared()))
	return peso

func brote(p:Vector3,q:Vector3,ancho:float,tono:Color,h:float) -> void:
	var eje:=q-p
	var ala:=eje.cross(Vector3.UP).normalized()*ancho
	var m:=p+eje*0.48+Vector3.UP*ancho*0.74
	var k:=v.size()
	var nor:=(Vector3.UP-eje.normalized()*0.33).normalized()
	punto(p,nor,tono.darkened(0.45))
	punto(m-ala,nor-ala*3.6,tono.darkened(0.14))
	punto(m+Vector3.UP*ancho*0.45,nor,tono.lightened(0.10))
	punto(m+ala,nor+ala*3.6,tono)
	punto(q,nor,tono.lightened(0.15))
	tri(k,k+1,k+2)
	tri(k,k+2,k+3)
	tri(k+1,k+4,k+2)
	tri(k+2,k+4,k+3)
	for i in range(k,k+5):
		viento.append(Vector2(0.39*maxf(0.0,v[i].y-h),1))

func helecho(q:Vector3,r:float) -> void:
	var giro:=rng.randf()*TAU
	for i in 6:
		var a:=giro+i*2.4
		var eje:=Vector3(cos(a),0,sin(a))
		var lat:=eje.cross(Vector3.UP)
		var largo:=r*rng.randf_range(0.65,1.0)
		var punta:=q+(eje+Vector3.UP*rng.randf_range(0.34,0.83))*largo
		var medio:=q.lerp(punta,0.45)+Vector3.UP*largo*0.31
		var verde:=Color("226747").lerp(Color("75ac47"),rng.randf())
		var anterior:=q
		for j in range(1,6):
			var t:=j*0.20
			var centro:=q.bezier_interpolate(medio,medio,punta,t)
			var ancho:=largo*(0.225-0.113*t)
			var tono:=verde.lerp(Color("aed45d"),t*0.42)
			brote(anterior,centro,largo*0.033,tono,q.y)
			if j<5:
				for signo in [-1,1]:
					var extremo:Vector3=centro+(lat*signo+eje*0.78+Vector3.UP*0.20)*ancho
					brote(centro,extremo,ancho*0.33,tono,q.y)
			anterior=centro

func campanula(q:Vector3,r:float,tono:Color) -> void:
	var a:=rng.randf()*TAU
	var frente:=Vector3(cos(a),0,sin(a))
	var lado:=frente.cross(Vector3.UP)
	var cima:=q+(frente*0.21+Vector3.UP)*r
	var k:=v.size()
	for i in [-1,1]:
		punto(q+lado*0.009*i,Vector3.UP,Color("305e41"))
		punto(cima+lado*0.006*i,Vector3.UP,Color("bacca0"))
		viento.append(Vector2(0.0,1))
		viento.append(Vector2(r*0.53,1))
	tri(k,k+1,k+2)
	tri(k+1,k+2,k+3)
	for j in 5:
		var eje:=frente.rotated(Vector3.UP,TAU*j/5.0)
		var ala:=eje.cross(Vector3.UP)*r*0.111
		var extremo:=cima+(eje+Vector3.UP*0.48)*r*0.176
		k=v.size()
		punto(cima,Vector3.UP,Color("ffba39"))
		punto(extremo-ala,Vector3.UP-eje*0.35,tono)
		punto(extremo+eje*r*0.071,Vector3.UP,tono.lightened(0.30))
		punto(extremo+ala,Vector3.UP+eje*0.35,tono)
		tri(k,k+1,k+2)
		tri(k,k+2,k+3)
		for i in 4:viento.append(Vector2(r*0.53,1))

func sotobosque(celda:Vector2i) -> void:
	rng.seed=hash(Vector3i(celda.x,25813,celda.y))
	var origen:=Vector2(celda*3)
	var pigmento:=ruido.get_noise_2dv(origen*0.093)
	var tinte:=Color("997cdb") if pigmento<0.075 else Color("ffbf48")
	for i in 13:
		var p:=origen+Vector2(rng.randf_range(0.25,2.75),rng.randf_range(0.25,2.75))
		if p.y>494.2 or p.x>134.8:continue
		var d:=distancia(p) if p.x>120 else 8.0
		if d<1.54 or normal_en(p).y<0.715:continue
		var claro:=ruido.get_noise_2dv(p*0.27)
		if i<3 and (sombra_copa(p)>0.13 or (p.x>133 and claro<0)):
			if d>1.94:helecho(apoyo(p,-0.026),rng.randf_range(0.36,0.63))
		elif claro>0.13 and i<6 and d<6.0:
			for j in 5:
				var p2:=p+Vector2.RIGHT.rotated(j*2.4)*j*0.055
				campanula(apoyo(p2,-0.029),rng.randf_range(0.24,0.51),tinte if j%3 else Color("fff2dd"))
		elif claro> -0.23 and d<8.0:
			# Hojas agrupadas en abanico, más anchas en el sotobosque.
			var giro:=rng.randf()*TAU
			var q:=apoyo(p,-0.025)
			var base:=Color("437547").lerp(Color("abc54c"),rng.randf())
			for j in 6:
				var ang:=giro+2.40*j
				var eje:=Vector3(cos(ang),0,sin(ang))
				var extremo:=q+(eje*0.62+Vector3.UP)*rng.randf_range(0.18,0.43)
				brote(q,extremo,0.038,base,q.y)

func cantos_del_cauce() -> void:
	const Agua=preload("res://juego3d/mundo/rapidos.gd")
	var corriente
	for roca in Agua.CANTOS:
		if not celdas.has(Vector2i(44,floori(roca.y/3.0))):continue
		if corriente==null:
			corriente=Agua.new(mundo,self)
			if not corriente.activo:return
		rng.seed=hash(roca)
		var k:=v.size()
		var p:=Vector3(roca.x,13.75,roca.y)
		var tono:=Color("535066").lerp(Color("91806f"),rng.randf())
		bulto(p,Vector3(roca.z*1.13,roca.w,roca.z*1.20),tono,roca.x<136.5)
		# Escalonar la cresta y escorar cada piedra hacia un lado.
		var corrimiento:Vector2=Vector2(sin(roca.y*3.4),cos(roca.x*5.2))*roca.z
		for i in range(k+7,k+21):
			var lado:=Vector2(v[i].x-p.x,v[i].z-p.z)
			var factor:=0.48 if i>=k+14 else 0.28
			v[i]+=Vector3(corrimiento.x,-0.14+0.63*lado.dot(corrimiento),corrimiento.y)*factor
		for j in range(k,v.size()):
			var h:float=corriente.altura(Vector2(v[j].x,v[j].z))
			col[j]=col[j].darkened(0.36*(1.0-smoothstep(-0.08,0.18,v[j].y-h)))
	viento.resize(v.size())
