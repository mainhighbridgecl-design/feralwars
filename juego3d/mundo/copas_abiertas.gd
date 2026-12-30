extends "res://juego3d/mundo/cerezo.gd"
## Miraluna. Las copas se construyen con ramillas abiertas en los cuatro niveles.
## Cada ejemplar usa una sola superficie. Una malla por especie y variante.
enum Tipo { ROBLE, CEREZO, SAUCE, PINO }
const U:=Vector3.UP
const H:=Vector3.RIGHT
const F:=Vector3.BACK
const NOMBRES:=["RobleAbierto","CerezoTerrazas","SauceDeOrilla","PinoSerrano"]
static var coleccion:={}
static var hojas:ShaderMaterial
static var paletas:={}
var tipo:=0
var corteza:=Color("503337")
var veta:=Color("ab7450")
var indice:=0
var usar_cache:=true
var mapa:=PackedVector2Array()

func punto(p:Vector3,n:Vector3,c:Color,flex:=0.0)->void:
	super.punto(p,n,c,flex)
	mapa.append(Vector2.ZERO)

func instalar(padre:Node3D,origen:Vector3,alto:float,clase:int,angulo:=PI*0.5,forma:=0,ancho:=1.,paleta:=0)->MeshInstance3D:
	var clave:=30+forma if clase==Tipo.PINO else clase+3*forma
	if not coleccion.has(clave) or not usar_cache:
		# Los catorce recursos se preparan fuera del juego. Generar sigue siendo
		# posible en una copia de trabajo o ante una nueva forma sin recurso.
		var ruta:="res://juego3d/materiales/arboleda/copa_%02d.res"%clave
		var malla:ArrayMesh
		if usar_cache and ResourceLoader.exists(ruta):malla=load(ruta) as ArrayMesh
		coleccion[clave]=malla if malla!=null else generar(clase,forma)
	if hojas==null:
		hojas=ShaderMaterial.new()
		hojas.shader=preload("res://juego3d/mundo/hojas_abiertas.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(hojas)
		hojas.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		hojas.set_shader_parameter("ramillas",preload("res://juego3d/materiales/ramillas.png"))
	var obj:=MeshInstance3D.new()
	obj.name=NOMBRES[clase]
	obj.mesh=coleccion[clave]
	if paleta!=0 and not paletas.has(paleta):
		var mat:=hojas.duplicate(false) as ShaderMaterial
		mat.set_shader_parameter("region_hoja",float(paleta))
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(mat)
		paletas[paleta]=mat
	obj.material_override=paletas.get(paleta,hojas)
	obj.set_meta("paleta33",paleta)
	var sx:=ancho*clampf(0.94+0.054*(alto-6.0),0.86,1.24)
	obj.transform=Transform3D(Basis(U,angulo).scaled_local(Vector3(sx,alto/6.,sx)),origen)
	obj.extra_cull_margin=2.1
	padre.add_child(obj)
	return obj

func marca(a:int,b:int,c:int,grado:int)->void:
	caras.append(a)
	caras.append(b)
	caras.append(c)
	if grado<3:
		lejos.append(a)
		lejos.append(b)
		lejos.append(c)
	if grado<2:
		horizonte.append(a)
		horizonte.append(b)
		horizonte.append(c)
	if grado<1:
		distante.append(a)
		distante.append(b)
		distante.append(c)

func hoja_v(p:Vector3,n:Vector3,tono:Color,f:float,estela:=0.0)->void:
	punto(p,n,tono,f)
	uv[-1].y=1.+estela

# Sección de radio variable con estrías continuas. Transportar el eje evita que
# la corteza cambie de lado en las curvas muy cerradas de las horquetas.
func madera(guia:Array,r0:float,r1:float,grado:=0)->void:
	if r0>0.105 and guia.size()>3:
		var suave:=[]
		for i in guia.size()-1:
			var a:Vector3=guia[i]
			suave.append(a)
			suave.append(a.cubic_interpolate(guia[i+1],guia[maxi(0,i-1)],guia[mini(i+2,guia.size()-1)],0.5))
		suave.append(guia.back())
		guia=suave
	var lados:=18 if r0>0.28 else (10 if r0>0.14 else (7 if r0>0.04 else 4))
	var inicio:=vertices.size()
	var estado:=rng.state
	var der:Vector3=(guia[1]-guia[0]).normalized()
	der=der.cross(F if absf(der.z)<0.83 else H).normalized()
	var fase:=azar(0,TAU)
	for j in guia.size():
		var t:=float(j)/(guia.size()-1)
		var p:Vector3=guia[j]
		var d:Vector3=(guia[mini(j+1,guia.size()-1)]-guia[maxi(0,j-1)]).normalized()
		der=(der-d*der.dot(d)).normalized()
		var ort:=d.cross(der)
		var r:=lerpf(r0,r1,pow(t,0.77))
		if r0>0.33:r*=1.+0.52*pow(1.-t,12.)
		for i in lados:
			var ang:=TAU*i/lados+0.17*sin(t*3.1+fase)
			var n:=der*cos(ang)+ort*sin(ang)
			var estria:=0.54+0.27*sin(7.*ang+fase+0.3*t)+0.14*cos(3.*ang+t)+azar(-0.051,0.051)
			var color:=corteza.lerp(veta,clampf(estria+0.12*n.y-0.16,0.,1.))
			if p.y<0.63:color=color.lerp(Color("5a773b"),(1.-smoothstep(0.,0.63,p.y))*0.38)
			punto(p+n*r*(0.88+0.24*estria),n,color)
			if j>0:
				var k:=inicio+(j-1)*lados+i
				var l:=inicio+(j-1)*lados+(i+1)%lados
				var fino:=maxi(grado,2) if r0>0.105 else grado
				marca(k,k+lados,l,fino)
				marca(l,k+lados,l+lados,fino)
	if r0>0.105 and grado<2:
		for ultimo_nivel in [false,true]:
			if ultimo_nivel and grado>0:continue
			var segmentos:=mini(lados,4 if ultimo_nivel else 6)
			var avance:=3 if ultimo_nivel else 2
			for j in range(0,guia.size()-1,avance):
				var paso:=(mini(guia.size()-1,j+avance)-j)*lados
				for i in segmentos:
					var a:=inicio+j*lados+floori(float(i*lados)/segmentos)
					var b:=inicio+j*lados+(floori(float((i+1)*lados)/segmentos)%lados)
					var trozo:=PackedInt32Array([a,a+paso,b,b,a+paso,b+paso])
					if ultimo_nivel:distante.append_array(trozo)
					else:horizonte.append_array(trozo)
	rng.state=estado
	rng.randf()
	if r0<0.139:return
	for i in (36 if r0>0.28 else 8):
		var x:=rng.randi_range(0,lados-1)
		var y:=rng.randi_range(0,guia.size()-2)
		var a:=inicio+x+y*lados
		var d:Vector3=vertices[a+lados]-vertices[a]
		var ancho:=d.normalized().cross(normales[a]).normalized()*azar(0.006,0.021)
		var p0:=vertices[a]+d*azar(0.04,0.59)+normales[a]*0.004
		var v0:=d*azar(0.18,0.37)
		var tinta:=veta.lightened(0.07) if i%4==0 else corteza.darkened(0.36)
		var k:=vertices.size()
		for v in [p0,p0+v0*0.39+ancho,p0+v0,p0+v0*0.72-ancho]:
			punto(v,normales[a],tinta)
		marca(k,k+1,k+2,3)
		marca(k,k+2,k+3,3)

# La madera guarda UV2 = 0. Para las placas de distancia se reserva 0 < x < 1.
# Las piezas cercanas usan las bandas 2 (pétalo), 4 (hoja) y 6 (polen o cáliz).
var flores_reales:=0
var hojas_reales:=0
var estambres:=0
var muestras_flor:=PackedInt32Array()
var muestras_hoja:=PackedInt32Array()

func vertice_vivo(p:Vector3,n:Vector3,c:Color,f:float,cola:float,u:float,v:float)->void:
	hoja_v(p,n,c,f,cola)
	mapa[-1]=Vector2(u,v)

# Tallos triangulares de radio decreciente. Flexión compartida en las uniones.
func tallito(a:Vector3,b:Vector3,r:float,claro:Color,f:float,g:float,ca:=0.,cb:=0.,fino:=false)->void:
	var k:=vertices.size()
	var eje:=(b-a).normalized()
	if eje.length_squared()<0.01:return
	var x:=eje.cross(U if absf(eje.y)<0.91 else F).normalized()
	var y:=eje.cross(x)
	for j in 3:
		var n:=x*cos(j*TAU/3.)+y*sin(j*TAU/3.)
		punto(a+n*r,n,claro.darkened(0.16),f)
		uv[-1].y=0.0
		punto(b+n*(r*0.67),n,claro,g)
		if ca>0. or cb>0.:
			uv[-2].y=1.+ca
			uv[-1].y=1.+cb
			mapa[-2]=Vector2(6.5,0.5)
			mapa[-1]=Vector2(6.5,0.5)
		var i:=k+j*2
		var l:=k+((j+1)%3)*2
		marca(i,l,i+1,3 if fino else 2)
		marca(i+1,l,l+1,3 if fino else 2)

const PETALO:=[Vector2(0.05,0.),Vector2(0.38,-0.246),Vector2(0.68,-0.383),Vector2(0.921,-0.342),Vector2(1.008,-0.135),Vector2(0.91,0.),Vector2(1.008,0.135),Vector2(0.921,0.342),Vector2(0.68,0.383),Vector2(0.38,0.246)]
# Cinco pétalos cóncavos independientes. La pequeña escotadura separa
# los dos lóbulos de cada extremo. El centro no está en el plano de la corona.
func corola(p:Vector3,n:Vector3,r:float,luz:float,f:float)->void:
	var u:=n.cross(U if absf(n.y)<0.85 else H).normalized()
	var v:=n.cross(u)
	var giro:=azar(0.,TAU)
	var calidez:=clampf(luz*0.68+azar(0.013,0.51),0.,1.)
	var c:=Color("f576a0").lerp(Color("fffaef"),calidez)
	var copa:=azar(0.17,0.48)
	var tono:=Color("b21e52").lerp(Color("ed537e"),luz)
	muestras_flor.append(vertices.size())
	flores_reales+=1
	for j in 5:
		var ang:=giro+j*TAU/5.+azar(-0.046,0.046)
		var eje:=u*cos(ang)+v*sin(ang)
		var lado:=n.cross(eje)
		var s:=r*azar(0.92,1.065)
		var h:=copa+azar(-0.075,0.107)
		var torsion:=azar(-0.24,0.24)
		var tinte:=c.lerp(Color("ffb8c5"),azar(0.01,0.2))
		var b:=vertices.size()
		var centro:=p+s*(eje*0.59+n*(0.27*h-0.014))
		vertice_vivo(centro,n-eje*h*0.84,tinte,f,0.,2.59,0.5)
		for i in PETALO.size():
			var a:Vector2=PETALO[i]
			var curva:=h*a.x*a.x+0.84*a.y*a.y+torsion*a.y
			var punto_flor:=p+s*(eje*a.x+lado*a.y+n*curva)
			var normal:=n-eje*(1.7*h*a.x)-lado*(1.55*a.y+torsion)+U*0.17
			vertice_vivo(punto_flor,normal,tinte,f,0.,2.+a.x,0.5+a.y)
			marca(b,b+1+i,b+1+(i+1)%10,3)
		# La segunda distancia mantiene cinco puntas curvadas y su color.
		lejos.append_array(PackedInt32Array([b+1,b+3,b+5,b+1,b+5,b+7,b+1,b+7,b+9]))
	# Receptáculo central y estambres de punta amarilla.
	var base:=vertices.size()
	vertice_vivo(p+n*0.118*r,n,Color("ffbc53"),f,0.,6.5,0.45)
	for i in 6:
		var ang:=giro+TAU*i/6.
		var d:=u*cos(ang)+v*sin(ang)
		vertice_vivo(p+d*r*0.205+n*r*0.016,n+d*0.56,tono,f,0.,6.5,0.12)
		marca(base,base+1+i,base+1+(i+1)%6,2)
	for j in 5:
		var ang:=giro+TAU*j/5.+0.65
		var d:=u*cos(ang)+v*sin(ang)
		var lado:=n.cross(d)
		var punta:=p+r*(d*azar(0.157,0.282)+n*azar(0.17,0.295))
		var k:=vertices.size()
		vertice_vivo(p+n*r*0.073,n,Color("ec4767"),f,0.,6.5,0.1)
		vertice_vivo(punta-lado*r*0.036,n-lado*0.35,Color("ffd14f"),f,0.,6.5,0.93)
		vertice_vivo(punta+lado*r*0.036,n+lado*0.35,Color("ffec88"),f,0.,6.5,0.93)
		vertice_vivo(punta+(n*0.052+d*0.043)*r,n,Color("fff4aa"),f,0.,6.5,1.)
		marca(k,k+1,k+2,3)
		marca(k+1,k+3,k+2,3)
		estambres+=1

# Nervio hundido, bordes arqueados y torsión longitudinal de la lámina.
const ROBLE_PERFIL:=[Vector2(0.16,0.51),Vector2(0.30,0.78),Vector2(0.39,0.50),Vector2(0.54,1.),Vector2(0.63,0.61),Vector2(0.78,0.98),Vector2(0.91,0.54)]
const SAUCE_PERFIL:=[Vector2(0.22,0.72),Vector2(0.48,1.),Vector2(0.78,0.58)]
func limbo(p:Vector3,e:Vector3,lado:Vector3,color:Color,ancho:float,f:float,cola:=0.)->void:
	var longitud:=e.length()
	var d:=e/longitud
	var eje:=d.cross(lado)
	if eje.length_squared()<0.00001:eje=d.cross(H if absf(d.x)<0.75 else F)
	eje=eje.normalized()
	if eje.y<0:eje= -eje
	var der:=eje.cross(d)
	var giro:=azar(-0.74,0.74)
	var arco:=longitud*azar(0.11,0.29)
	var hojas:=ROBLE_PERFIL if tipo==Tipo.ROBLE else SAUCE_PERFIL
	var inicio:=vertices.size()
	muestras_hoja.append(inicio)
	hojas_reales+=1
	vertice_vivo(p,eje-d*0.45,color.darkened(0.21),f,cola,4.,0.5)
	var fuerza:=lerpf(f,1.,0.49)
	var mitad:=inicio+1+3*floori(hojas.size()/2.)
	for i in hojas.size():
		var a:Vector2=hojas[i]
		var t:=a.x
		var centro:=p+e*t+eje*(4.*arco*t*(1.-t))
		var tangente:=(e+eje*(4.*arco*(1.-2.*t))).normalized()
		var lateral:=der.rotated(tangente,giro*(t-0.36))
		var normal:=tangente.cross(lateral)
		var flex:=lerpf(f,fuerza,t)
		var k:=vertices.size()
		for s in [-1.,0.,1.]:
			var punta:Vector3=centro+lateral*(ancho*a.y*s)+normal*ancho*absf(s)*(0.32+0.14*sin(t*5.+giro))
			var orientacion:Vector3=normal-lateral*s*0.43+U*0.38
			vertice_vivo(punta,orientacion,color,flex,cola,4.+t,0.5+s*0.5)
		if i==0:
			marca(inicio,k,k+1,3)
			marca(inicio,k+1,k+2,3)
		else:
			for j in [k-3,k-2]:
				marca(j,j+3,j+1,3)
				marca(j+1,j+3,j+4,3)
	var fin:=vertices.size()
	vertice_vivo(p+e,eje+d*0.72,color.lightened(0.12),fuerza,cola,5.,0.5)
	marca(fin-3,fin,fin-2,3)
	marca(fin-2,fin,fin-1,3)
	lejos.append_array(PackedInt32Array([inicio,mitad,mitad+1,inicio,mitad+1,mitad+2,mitad,fin,mitad+1,mitad+1,fin,mitad+2]))

func ramilla(p:Vector3,e:Vector3,w:Vector3,arco:Vector3,tinte:Color,celda:int,grado:int,cola:=false)->void:
	# Consumir una sola muestra de la secuencia de ramas, como en V30.
	var giro:=azar(-0.75,0.75)
	if celda>=12 or grado==3:return
	var previo:=rng.state
	if grado<=1:perfil_lejano(p,e,w,arco,tinte,celda,grado,cola,giro)
	var s:=e.length()
	var d:=e.normalized()
	var lateral:=(w-w.dot(d)*d).normalized()
	if lateral.length_squared()<0.01:lateral=d.cross(F if absf(d.z)<0.85 else H).normalized()
	var n:=d.cross(lateral).normalized()
	if n.y<0.:n= -n
	var luz:=clampf((p.y-2.15)*0.19+e.y*0.26+azar(-0.08,0.21),0.,1.)
	var tallo:=Color("694331").lerp(Color("b68655"),luz)
	if tipo==Tipo.SAUCE:tallo=Color("477135").lerp(Color("a1ad46"),luz)
	if tipo==Tipo.CEREZO:tallo=Color("623245").lerp(Color("98524c"),luz)
	var pasos:=5 if cola else 3
	var curva:=[]
	for j in pasos+1:
		var t:=float(j)/pasos
		var q:=p+e*t+arco*(4.*t*(1.-t))+w*0.064*sin(6.28*t+giro)*sin(PI*t)
		curva.append(q)
		if j>0:
			var antes:=float(j-1)/pasos
			tallito(curva[j-1],q,(0.012 if cola else 0.016)*(1.-0.6*t),tallo,0.73*antes,0.73*t,antes*antes if cola else 0.,t*t if cola else 0.)
	var cuenta:=clampi(roundi(4.5+5.3*s),6,15)
	if tipo==Tipo.CEREZO:cuenta=clampi(roundi(2.3+3.8*s),3,9)
	if tipo==Tipo.SAUCE:cuenta=clampi(roundi(4.9+7.1*s),8,27)
	var inicio:=azar(-0.7,0.7)
	for j in cuenta:
		var t:=(float(j)+azar(0.3,0.86))/cuenta
		var k:=mini(floori(t*pasos),pasos-1)
		var pos:Vector3=curva[k].lerp(curva[k+1],t*pasos-k)
		var tangente:Vector3=(curva[k+1]-curva[k]).normalized()
		var fase:=inicio+giro*t+j*2.39996+azar(-0.43,0.43)
		var lado:=lateral*cos(fase)+n*sin(fase)
		var f:=t*0.73
		var nivel:=clampf(0.76*luz+0.25*t+azar(-0.24,0.21)+0.22*lado.y,0.,1.)
		if tipo==Tipo.CEREZO:
			var direccion:=(lado+tangente*azar(0.14,0.94)+d*0.33).normalized()
			var normal:=(direccion+Vector3(azar(-0.32,0.32),azar(-0.43,0.23),azar(-0.32,0.32))).normalized()
			var largo:=minf(0.32,s*0.25+0.062)*azar(0.47,1.07)
			var flor_p:=pos+direccion*largo
			var radio:=clampf(0.105+0.081*s,0.126,0.211)*azar(0.73,1.15)
			tallito(pos,flor_p,0.0068,Color("ae5455"),f,f,0.,0.,true)
			corola(flor_p,normal,radio,nivel,f)
			if j%4==1:
				var brote:=(-lado+d*0.64+U*0.31).normalized()*azar(0.19,0.33)
				limbo(pos,brote,lateral,Color("6f6c35").lerp(Color("accc60"),nivel),brote.length()*0.205,f)
		else:
			var es_sauce:=tipo==Tipo.SAUCE
			var tinte_base:=Color("236049").lerp(Color("bfdf51"),nivel) if not es_sauce else Color("146453").lerp(Color("b2e668"),nivel)
			var longitud:=clampf(0.235+s*0.145,0.26,0.48)*azar(0.72,1.21)
			var ancho:=longitud*azar(0.22,0.31)
			var vector:=(lado*1.22+tangente*azar(0.23,1.3)+d*0.19+U*azar(-0.26,0.22)).normalized()
			if es_sauce:
				longitud*=1.29
				ancho=longitud*azar(0.062,0.105)
				vector=(lado*azar(0.66,1.53)+tangente*0.63-U*azar(0.58,1.6)).normalized()
			var eje:=vector.cross(U+lado*azar(-0.65,0.72))
			limbo(pos,vector*longitud,eje,tinte_base,ancho,f,t*t if cola else 0.)
	rng.state=previo

# La silueta lejana se mantiene mediante índices exclusivos de los niveles 2 y 3.
func perfil_lejano(p:Vector3,e:Vector3,w:Vector3,arco:Vector3,tinte:Color,celda:int,grado:int,cola:bool,giro:float)->void:
	var casilla:=Vector2(celda%4,floori(celda/4.))
	var pasos:=3 if cola else 1
	var k:=vertices.size()
	for i in pasos+1:
		var t:=float(i)/pasos
		var guia:=p+e*t+arco*(4.*t*(1.-t))
		var ancho:=w.rotated(e.normalized(),giro*(t-0.4))
		var cara:=e.cross(ancho).normalized()
		if cara.y<0.:cara= -cara
		for h in [-1.,1.]:
			var a:Vector3=guia+ancho*h-cara*w.length()*0.22
			var uv2:Vector2=(casilla+Vector2(t*0.996+0.002,0.5+0.498*h))/4.
			vertice_vivo(a,cara+U*0.86,tinte.lerp(Color("ffffde"),0.24*t),t*0.8,t*t if cola else 0.,uv2.x,uv2.y)
		if i==0:continue
		var j:=k+(i-1)*2
		var tris:=PackedInt32Array([j,j+2,j+1,j+1,j+2,j+3])
		horizonte.append_array(tris)
		if grado==0:distante.append_array(tris)

func ramillete(p:Vector3,r:float,a:float,principal:bool)->void:
	var fase:=azar(0.,TAU)
	var cantidad:=(15 if principal else 8)
	var fruta:=tipo==Tipo.CEREZO
	for i in cantidad:
		var ang:=a+fase+i*2.39996+azar(-0.33,0.33)
		var d:=dir(ang)
		var lado:=d.cross(U)
		var t:=azar(-0.48,0.81) if i%4 else azar(0.42,1.08)
		if fruta:t*=0.67
		var l:=r*azar(0.85,1.45)
		var eje:=(d*(1.-0.21*absf(t))+U*t)*l
		var torcion:=azar(-1.03,1.03)
		var borde:=lado.rotated(eje.normalized(),torcion)*l*azar(0.33,0.55)
		var arco:=U*l*azar(0.06,0.28)+lado*azar(-0.11,0.11)
		var luz:=clampf(0.19+0.13*(p.y-2.6)+0.36*t+azar(-0.19,0.2),0.,1.)
		var tono:=Color("46796a").lerp(Color("fffeb2"),luz)
		if fruta:tono=Color("bc4a76").lerp(Color("fff9ed"),clampf(luz+0.18,0.,1.))
		if tipo==Tipo.SAUCE:tono=Color("387570").lerp(Color("e1ffb5"),luz)
		var grado:=0 if i<(7 if principal else 2) else (1 if i<(11 if principal else 4) else (2 if i%2 else 3))
		ramilla(p-eje*0.04,eje,borde,arco,tono,4*tipo+rng.randi_range(0,3),grado)
		# Hojas y flores de borde a tamaño individual en los planos cercanos.
		if i%3==1:
			var tallo:=p+0.46*eje+arco
			for h in [-1.,1.]:
				var dir2:Vector3=(d+lado*h*0.8+U*azar(-0.67,0.39)).normalized()
				var largo:=azar(0.18,0.31)
				var hoja:=(15 if h>0. or i%2 else 13) if fruta else 12+tipo
				ramilla(tallo,dir2*largo,dir2.cross(U).normalized()*largo*0.46,U*0.04,Color("aabe80") if hoja==13 else tono,hoja,3)

func racima(p:Vector3,r:float,a:float)->void:
	ramillete(p,r,a,true)
	var d:=dir(a)
	for i in 3:
		var b:float=a+[-1.34,1.21,0.18][i]+azar(-0.23,0.2)
		var c:=dir(b)
		var q:=p+c*r*azar(0.56,0.92)+U*r*azar(-0.27,0.27)
		var medio:=p-d*0.13-U*0.14+c*0.31
		madera([p,medio,q],0.032,0.009,1)
		ramillete(q,r*azar(0.54,0.79),b,false)
		if tipo==Tipo.SAUCE:
			for j in 4:
				var e:=dir(b+0.72*(j-1.5))
				var desde:=q+e*r*azar(0.12,0.44)
				madera([q,desde],0.012,0.005,2)
				colgante(desde,e,minf(desde.y-0.53,azar(1.39,3.36)+0.29*(p.y-3.)),j)
		elif tipo==Tipo.CEREZO and i!=0:
			var extremo:=q+c*0.44-U*azar(0.29,0.83)
			var arco:=c*0.12+U*0.13
			madera([q,q.lerp(extremo,0.5)+arco,extremo],0.016,0.005,2)
			ramilla(q,extremo-q,c.cross(U)*0.25,arco,Color("f8b0ce"),4+i,2)

func colgante(p:Vector3,d:Vector3,l:float,j:int)->void:
	if p.z>0. and absf(p.x)<1.27:l*=0.46+0.37*absf(p.x)
	if p.z>0. and p.x>0.:l*=0.77+0.09*sin(p.x*5.7)
	var e:=d*azar(0.08,0.68)-U*l
	var t:=d.cross(U).rotated(e.normalized(),azar(-0.94,0.94))
	var arco:=d*azar(0.16,0.47)+t*azar(-0.28,0.29)
	var tono:=Color("437d79").lerp(Color("eeffa7"),azar(0.07,0.93))
	ramilla(p,e,t*azar(0.24,0.44),arco,tono,8+rng.randi_range(0,3),0 if j%3==0 else 1,true)

func brazo(inicio:Vector3,p:Vector3,q:Vector3,fin:Vector3,radio:float,tam:float,giro:float)->void:
	var d:=dir(giro)
	var t:=d.cross(U)
	var arranque:=inicio.lerp(p,0.48)+t*0.09-U*0.07
	var nudo:=p.lerp(q,0.55)+t*0.11-U*0.12
	var horqueta:=q.lerp(fin,0.52)-t*0.09
	madera([inicio,arranque,p,nudo,q,horqueta,fin],radio,0.043)
	racima(fin,tam,giro)
	var signo:=1. if indice%2==0 else -1.
	var codo:=q-d*0.12+t*signo*azar(0.43,0.81)+U*0.13
	var otra:=codo+t*signo*azar(0.44,0.86)+U*azar(0.14,0.57)+d*0.26
	madera([nudo,codo,otra],radio*0.42,0.026,1)
	ramillete(otra,tam*0.84,giro+signo*0.91,true)
	if tipo==Tipo.SAUCE:
		for j in 6:
			var e:=dir(giro+(j-2.5)*0.87)
			colgante(otra+e*azar(0.26,0.52),e,minf(otra.y-0.79,azar(1.8,3.62)),j)
	for l in [-1.,1.]:
		var rama_baja:Vector3=nudo+t*l*0.46+U*0.27
		var punta:Vector3=rama_baja+t*l*0.52+U*0.17+d*0.27
		madera([p,rama_baja,punta],0.047,0.011,2)
		for j in 3:
			var e:Vector3=t*l*0.22+U*azar(-0.14,0.19)+d*azar(-0.14,0.17)
			ramilla(punta,e*1.65,d*0.19,U*0.065,Color("abcea6") if tipo!=Tipo.CEREZO else Color("f19fb8"),4*tipo+j,2)
	indice+=1

func roble()->void:
	var a:=Vector3(0.18,0.77,0.06)
	var b:=Vector3(-0.28,1.66,0.03)
	var c:=Vector3(0.26,2.78,-0.14)
	var d:=Vector3(-0.15,3.82,0.06)
	madera([-U*0.12,U*0.23,a,Vector3(-0.14,1.31,0.16),b,Vector3(-0.21,2.14,-0.11),c,Vector3(0.04,3.27,-0.2),d,Vector3(0.41,4.71,0.16)],0.485,0.162)
	brazo(b,Vector3(-0.96,2.45,0.17),Vector3(-2.08,2.53,0.34),Vector3(-3.02,3.09,0.19),0.237,1.01,3.15)
	brazo(b,Vector3(0.82,2.38,0.36),Vector3(2.12,2.17,0.41),Vector3(2.97,2.96,0.42),0.244,1.07,0.14)
	brazo(c,Vector3(-0.72,3.07,-0.35),Vector3(-1.82,3.81,-0.56),Vector3(-2.43,4.37,-0.62),0.195,1.2,3.59)
	brazo(c,Vector3(0.93,3.65,-0.35),Vector3(2.14,3.91,-0.16),Vector3(2.5,4.56,-0.21),0.194,1.05,-0.16)
	brazo(d,Vector3(0.34,4.65,0.18),Vector3(0.19,5.13,0.33),Vector3(0.97,5.61,0.09),0.172,1.29,0.33)
	brazo(d,Vector3(-0.84,4.36,0.03),Vector3(-1.18,4.96,0.4),Vector3(-1.41,5.36,0.64),0.144,1.06,2.91)
	brazo(c,Vector3(0.46,2.98,1.08),Vector3(0.73,3.13,1.78),Vector3(1.11,3.76,2.51),0.151,1.0,1.18)
	brazo(b,Vector3(-0.7,2.84,-1.13),Vector3(-0.19,3.01,-2.04),Vector3(-0.74,3.63,-2.63),0.159,1.17,4.38)
	brazo(c,Vector3(-0.46,3.34,1.04),Vector3(-0.85,3.42,1.57),Vector3(-1.15,3.99,2.13),0.139,1.03,2.08)

func cerezo_escalonado()->void:
	var a:=Vector3(-0.36,1.84,0.14)
	var b:=Vector3(0.58,2.34,0.24)
	var c:=Vector3(1.27,3.07,0.0)
	var d:=Vector3(0.88,4.29,-0.2)
	madera([-U*0.11,Vector3(-0.08,0.32,0),Vector3(-0.47,0.98,-0.03),Vector3(-0.54,1.43,0.08),a,Vector3(0.08,2.21,0.22),b,Vector3(1.23,2.61,0.17),c,Vector3(0.82,3.82,-0.13),d,Vector3(1.65,4.93,0.09)],0.388,0.116)
	brazo(a,Vector3(-1.14,2.3,0.29),Vector3(-2.63,2.29,0.74),Vector3(-3.53,2.96,0.58),0.207,1.17,3.08)
	brazo(a,Vector3(-0.91,2.3,0.02),Vector3(-1.36,3.26,-0.36),Vector3(-2.37,3.8,-0.39),0.159,1.03,3.45)
	brazo(b,Vector3(1.43,2.63,0.33),Vector3(2.69,2.53,0.56),Vector3(3.38,3.19,0.81),0.163,0.93,0.12)
	brazo(c,Vector3(1.74,3.52,-0.21),Vector3(2.63,3.84,-0.14),Vector3(2.89,4.37,-0.39),0.17,1.08,-0.23)
	brazo(c,Vector3(0.28,3.86,-0.13),Vector3(-0.46,4.23,0.29),Vector3(-0.77,4.79,0.32),0.178,1.38,3.09)
	brazo(d,Vector3(1.58,4.91,0.12),Vector3(1.38,5.49,0.24),Vector3(1.88,5.74,0.12),0.142,1.22,0.15)
	brazo(c,Vector3(1.34,3.47,1.14),Vector3(1.27,3.51,1.92),Vector3(0.61,3.84,2.52),0.11,0.92,1.83)
	brazo(b,Vector3(0.64,3.06,-1.27),Vector3(0.1,3.33,-1.94),Vector3(-0.18,3.57,-2.39),0.14,1.13,4.52)

func sauce()->void:
	var a:=Vector3(-0.05,1.66,0.12)
	var b:=Vector3(-0.59,2.4,0.08)
	var c:=Vector3(-0.24,3.53,0.07)
	madera([-U*0.11,U*0.28,Vector3(0.18,0.93,0.04),a,Vector3(-0.46,2.15,0.09),b,Vector3(-0.52,3.,-0.12),c,Vector3(-0.39,4.48,0.02)],0.43,0.105)
	for i in 7:
		var ang:=2.4*i+0.19
		var e:=dir(ang)
		var r:=azar(2.06,2.56)
		var h:=azar(3.05,4.12)+0.16*i
		var origen:=a if i<3 else b
		brazo(origen,origen+e*0.86+U*(h-origen.y)*0.48,e*r*0.69+U*h,e*r+U*(h-0.24),0.191,0.98,ang)
	brazo(c,Vector3(-0.63,4.58,0.28),Vector3(-1.26,5.14,0.59),Vector3(-1.98,4.8,0.19),0.157,0.98,3.1)
	brazo(c,Vector3(-0.19,4.67,-0.02),Vector3(0.34,5.78,-0.1),Vector3(0.92,5.54,0.24),0.153,1.1,0.46)

# Una rama de conífera se abre en abanicos inclinados. Las acículas
# cortas comparten el pliegue y la flexión del brote que las sostiene.
func brote_pino(p:Vector3,d:Vector3,l:float,r:float,tono:Color,nivel:int)->void:
	var lado:=d.cross(U).normalized()
	var n:=lado.cross(d).normalized()
	var eje:=p+d*l
	var raiz:=vertices.size()
	var tono_base:=tono.darkened(0.26)
	for j in 4:
		var t:=j/3.
		var q:=p.lerp(eje,t)+U*(t*t*0.11-0.047*sin(PI*t))
		var w:=r*(1.-0.96*t*t)
		for s in [-1.,0.,1.]:
			var nor:Vector3=(n+lado*s*0.41).normalized()
			var punto_brote:Vector3=q+lado*w*s-U*absf(s)*0.039
			vertice_vivo(punto_brote,nor,tono_base.lerp(tono,t),0.12+0.4*t,0.,8.+t,0.5+0.5*s)
		if j>0:
			for a in 2:
				var k:=raiz+(j-1)*3+a
				marca(k,k+3,k+1,nivel)
				marca(k+1,k+3,k+4,nivel)
	for j in 15:
		var t:=float(j)/15.
		var q:=p.lerp(eje,t)+U*(t*t*0.11-0.047*sin(PI*t))
		for s in [-1.,1.]:
			var borde:Vector3=lado*s
			var h:=r*(1.35-0.91*t)*azar(0.74,1.16)
			var f:=0.12+0.4*t
			var punta:Vector3=q+d*azar(0.08,0.19)+borde*h+U*azar(-0.06,0.073)
			var k:=vertices.size()
			var color:=tono.lerp(Color("92b85a"),azar(0.,0.21))
			vertice_vivo(q,n,tono_base,f,0.,8.,0.1)
			vertice_vivo(q+d*0.072+U*0.016,n,color,f+0.03,0.,8.6,0.4)
			vertice_vivo(punta,(n+borde*0.46).normalized(),color.lightened(0.055),f+0.24,0.,9.,1.)
			marca(k,k+1,k+2,2 if j%3==0 else 3)

func pino()->void:
	var inclinar:=Vector3(azar(-0.15,0.15),0.,azar(-0.18,0.18))
	madera([-U*0.15,U*0.52,U*2.1+inclinar*0.19,U*4.5+inclinar*0.60,U*6.52+inclinar],0.324,0.018)
	for piso in 10:
		var u:=piso/10.
		var base:=U*(1.98+4.65*u)+inclinar*pow((1.98+4.65*u)/6.52,1.6)
		var cuenta:=8-floori(3.8*u)
		var orientacion:=piso*2.39996+azar(-0.18,0.18)
		for j in cuenta:
			var rumbo:=orientacion+j*TAU/cuenta+azar(-0.24,0.24)
			var d:=dir(rumbo)
			var l:=(1.96-1.78*pow(u,1.18))*azar(0.83,1.19)
			var a:=base+U*azar(-0.148,0.148)
			var b:=a+d*l*0.57+U*(-0.23+0.42*u)
			var c:=a+d*l+U*(-0.14+0.53*u+azar(-0.13,0.18))
			madera([a,b,c],0.074-0.051*u,0.013,2)
			var tono:=Color("154739").lerp(Color("619343"),0.17+0.45*u+azar(0.,0.24))
			for k in 6:
				var t:=0.12+0.14*k
				var origen:=a.lerp(b,t/0.57) if t<0.57 else b.lerp(c,(t-0.57)/0.43)
				for s in [-1.,1.]:
					var lado:=dir(rumbo+s*azar(0.55,1.23))
					var eje:Vector3=(lado+U*azar(-0.31,0.25)).normalized()
					var largo:=azar(0.49,0.81)*(1.-0.37*t)*(1.-0.53*u)
					var nivel:=0 if k in [1,4] else (1 if k in [0,3] else 2)
					brote_pino(origen,eje,largo,0.188-0.066*u,tono,nivel)
			brote_pino(c,d.lerp(U,0.17+0.24*u).normalized(),0.48-0.2*u,0.15,tono,0)
	for i in 7:
		brote_pino(U*6.12+inclinar,(dir(i*2.4)*0.52+U).normalized(),azar(.41,.76),0.114,Color("669944"),0)

func generar(clase:int,forma:=0)->ArrayMesh:
	tipo=clase
	rng.seed=29643+379*clase+137*forma
	verde=tipo!=Tipo.CEREZO
	if tipo==Tipo.PINO:
		corteza=Color("312729")
		veta=Color("955f47")
	elif tipo==Tipo.CEREZO:
		corteza=Color("361d32")
		veta=Color("9b5e53")

	elif tipo==Tipo.SAUCE:
		corteza=Color("45332c")
		veta=Color("9b8254")

	for i in 9:
		var d:=dir(i*2.4+azar(-0.27,0.26))
		madera([U*0.38,d*0.39+U*0.15,d*0.69+U*0.097,d*azar(0.88,1.16)-U*0.04],azar(0.14,0.23),0.022,1)
	match tipo:
		Tipo.ROBLE:roble()
		Tipo.CEREZO:cerezo_escalonado()
		Tipo.SAUCE:sauce()
		Tipo.PINO:pino()
	var cima:=0.
	for p in vertices:cima=maxf(cima,p.y)
	var factor:=5.65/cima
	for j in vertices.size():
		var p:=vertices[j]
		p.y*=factor
		if tipo==Tipo.SAUCE:
			p.x*=1.14
			p.z*=1.14
		var doblar:=smoothstep(1.2,4.6,p.y)
		var n:=normales[j]*Vector3(1.,(1.14 if tipo==Tipo.SAUCE else 1.)/factor,1.)
		if forma==1:
			p.x+=doblar*(0.56+0.16*p.z)
			p.z+=doblar*(-0.09*p.x-0.24)
		elif forma==2:
			p.x-=doblar*(0.37+0.13*p.x)
			p.z+=doblar*(0.16*p.x+0.43)
		elif forma==3:
			# Cerezo del recodo. Rotar la normal con la curvatura del fuste.
			var u:=clampf((p.y-0.58)/3.17,0.,1.)
			var curva:=Vector3(-2.86,0.,2.16)
			p+=curva*u*u*(3.-2.*u)
			n.y-=n.dot(curva)*6.*u*(1.-u)/3.17
		elif forma==4 and uv[j].y>1.:
			# En la calle, recoger los flecos sin levantar las raíces.
			# La pendiente vertical se mantiene por encima de 0.22 incluso
			# en la punta. Un tope plano eliminaría el nervio de la hoja.
			var tramo:=maxf(0.,3.06-p.y)
			var k:=0.78*smoothstep(1.,1.48,uv[j].y)
			p.y+=k*tramo*tramo/(tramo+0.21)
			n.y/=1.-k*(1.-pow(0.21/(tramo+0.21),2.))
		vertices[j]=p
		normales[j]=n.normalized()
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=vertices
	datos[Mesh.ARRAY_NORMAL]=normales
	datos[Mesh.ARRAY_COLOR]=colores
	datos[Mesh.ARRAY_TEX_UV]=uv
	datos[Mesh.ARRAY_TEX_UV2]=mapa
	datos[Mesh.ARRAY_INDEX]=caras
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.0058:lejos,0.016:horizonte,0.048:distante})
	if clase==Tipo.CEREZO:
		var origenes:=PackedVector3Array()
		for j in 8:
			var idx:=muestras_flor[floori((j+0.37)*muestras_flor.size()/8.)]
			origenes.append(vertices[idx+1])
		m.set_meta("floraciones",origenes)
	return m
