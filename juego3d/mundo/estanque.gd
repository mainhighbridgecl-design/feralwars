extends RefCounted
## Flora y roca de las orillas no transitables. Un solo lote por sector.
## Semilla espacial por celda de agua. Las posiciones no dependen del orden de carga.
const UP:=Vector3.UP
const DIRECCIONES:=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
const HUMEDAL=preload("res://juego3d/mundo/humedal.gd")
static var material:ShaderMaterial
var azar:=RandomNumberGenerator.new()
var vert:=PackedVector3Array()
var normales:=PackedVector3Array()
var colores:=PackedColorArray()
var uv:=PackedVector2Array()
var uv2:=PackedVector2Array()
var indices:=[PackedInt32Array(),PackedInt32Array(),PackedInt32Array()]
var nudos:={}
var cimientos:={}
var carrizos:=[]
var flores:=[]
var estratos:=[]
var nivel:=0

func punto(pos:Vector3,normal:Vector3,color:Color,t:float,lado:float,tipo:int,semilla:=0.)->int:
	var i:=vert.size()
	vert.append(pos)
	normales.append(normal.normalized())
	colores.append(color)
	uv.append(Vector2(t,lado))
	uv2.append(Vector2(tipo,semilla))
	return i

func tri(a:int,b:int,c:int):
	indices[nivel].append(a)
	indices[nivel].append(b)
	indices[nivel].append(c)

func cara(a:int,b:int,c:int,d:int):
	tri(a,b,c)
	tri(c,b,d)

func direccion(angulo:float)->Vector3:
	return Vector3(cos(angulo),0.,sin(angulo))

# Para el color del agua, consultar las cuatro columnas de cada vértice.
# _armar_trozo ya garantiza el anillo de tres unidades en sectores vecinos.
func bajio(m,k:Vector2i)->Vector2:
	if nudos.has(k):return nudos[k]
	var proximidad:=0.
	var altura:=0.
	for delta in [Vector2i.ZERO,Vector2i(-3,0),Vector2i(0,-3),Vector2i(-3,-3)]:
		var c:Vector2i=k+delta
		if m._ocupado.get(Vector4i(c.x,0,c.y,3),-1)!=0:continue
		proximidad+=1.
		altura=maxf(altura,cota(m,c)-3.)
	var par:=Vector2(minf(proximidad*.72,1.),minf(altura/7.,1.))
	nudos[k]=par
	return par

func cota(m,c:Vector2i)->int:
	if cimientos.has(c):return cimientos[c]
	var techo:=0
	var columna=m._columnas.get(Vector3i(c.x,c.y,3))
	if columna!=null and not columna.is_empty() and m._ocupado.get(Vector4i(c.x,0,c.y,3),-1)==0:
		techo=int(columna.back())+3
		var losa=m._losa_en.get(c)
		if losa!=null and losa[0]==techo and losa[2]==0:techo+=int(losa[1])
	cimientos[c]=techo
	return techo

func orilla(m,c:Vector2i,puntos:Array)->Array:
	var bajos:=[]
	for p in puntos:bajos.append(bajio(m,Vector2i(roundi(p.x),roundi(p.z))))
	var bandas:=[]
	var centro:=Vector3(c.x+1.5,3.,c.y+1.5)
	var pulga:=HUMEDAL.PULGA.has_point(c)
	for dir in DIRECCIONES:
		var tierra:Vector2i=c+dir*3
		if not (HUMEDAL.PULGA.has_point(tierra) if pulga else HUMEDAL.GARRAPATA.has_point(tierra)):continue
		var alto:=cota(m,tierra)-3
		if alto<1:continue
		var fuera:=-Vector3(dir.x,0.,dir.y)
		var lateral:=fuera.cross(UP)
		var borde:=centro-fuera*1.5
		var clave:=hash(Vector4i(c.x,c.y,dir.x,dir.y))
		azar.seed=clave
		bandas.append(fuera)
		# Las rocas se hunden en el banco y en la superficie del agua.
		estratos.append([borde,fuera,float(alto),clave,not m._relieve.has(tierra)])
		if azar.randf()<(.73 if alto<5 else .43):
			var pie:=borde+fuera*azar.randf_range(.65,.99)+lateral*azar.randf_range(-.88,.88)
			carrizos.append([pie,fuera,clave])
	# Un núcleo como máximo por celda. El círculo exterior queda dentro del agua.
	if bandas.is_empty():return bajos
	azar.seed=hash(Vector3i(c.x,8627,c.y))
	if azar.randf()>(.40 if bandas.size()==1 else .19):return bajos
	var frente:Vector3=bandas[0]
	var base:=centro+frente*azar.randf_range(.07,.36)+frente.cross(UP)*azar.randf_range(-.38,.38)
	var radio:=azar.randf_range(.31,.50)
	var color:=azar.randf()
	flores.append([base,radio,azar.randi(),color,frente,pulga])
	return bajos

func montar(padre:Node3D):
	if estratos.is_empty():return
	for pieza in estratos:
		azar.seed=pieza[3]
		escarpa(pieza[0],pieza[1],pieza[2])
		if pieza[4]:corte(pieza[0],pieza[1],pieza[2])
	for pieza in carrizos:
		azar.seed=pieza[2]+8381
		totoral(pieza[0],pieza[1])
	for flor in flores:
		azar.seed=flor[2]
		nenufar(flor[0],flor[1],flor[3],flor[4],flor[5])
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=vert
	a[Mesh.ARRAY_NORMAL]=normales
	a[Mesh.ARRAY_COLOR]=colores
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=uv2
	var todos:PackedInt32Array=indices[0].duplicate()
	var niveles:={}
	if not indices[1].is_empty():
		niveles[.078]=indices[0]
		todos.append_array(indices[1])
	if not indices[2].is_empty():
		niveles[.032]=todos.duplicate()
		todos.append_array(indices[2])
	a[Mesh.ARRAY_INDEX]=todos
	var geo:=ArrayMesh.new()
	geo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],niveles)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/estanque.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
	var obj:=MeshInstance3D.new()
	obj.name="EspejoDeAgua"
	obj.mesh=geo
	obj.extra_cull_margin=.22
	obj.material_override=material
	padre.add_child(obj)

# Perfil de piedra chata. Las aristas comparten el sesgo del estrato y se
# abren hacia el agua en la base. Las caras posteriores penetran la ribera.
func roca(base:Vector3,f:Vector3,alto:float,ancho:float,fondo:float,sesgo:float):
	var l:=f.cross(UP)
	var tinte:=Color("655448").lerp(Color("475464"),azar.randf())
	var giro:=azar.randf_range(-.36,.36)
	var filos:=9 if nivel==0 else 7
	var variacion:=PackedFloat32Array()
	for i in filos:variacion.append(azar.randf_range(.81,1.12))
	var planos:=[-.27,azar.randf_range(.07,.22),azar.randf_range(.32,.65),azar.randf_range(.71,.88),.98]
	var radio:=[1.06,azar.randf_range(1.,1.29),azar.randf_range(.87,1.17),azar.randf_range(.72,1.),azar.randf_range(.35,.6)]
	var altura_ancha:=minf(.26,alto*.18)
	for j in 5:
		var k:=vert.size()
		var t:float=planos[j]
		var nucleo:Vector3=base+l*(sesgo*t)-f*(fondo*.17*t)+UP*(alto*t)
		for i in filos:
			var a:=giro+TAU*i/filos
			var dir:=l*cos(a)+f*sin(a)
			var xz:Vector3=(l*ancho*cos(a)+f*fondo*sin(a))*variacion[i]*float(radio[j])
			var fisura:=altura_ancha*(.43*cos(a)-.19*sin(a)+azar.randf_range(-.19,.19))
			var p:=nucleo+xz*azar.randf_range(.96,1.04)+UP*fisura
			var nor:=dir+UP*float([-.15,.1,.34,.88,2.3][j])
			punto(p,nor,tinte,t,.0,0)
		if j>0:
			for i in filos:
				var a:=k+i
				var b:=k+(i+1)%filos
				cara(a-filos,b-filos,a,b)
	var cima:=punto(base+l*sesgo+UP*alto-f*fondo*.17,UP,tinte,1.,0.,0)
	for i in filos:tri(cima,cima-filos+i,cima-filos+(i+1)%filos)

# Cubrir la pared de tierra bajo el sendero sin alterar el ancho ni su tapa.
# Los dos extremos entran en el muro y la última hilada vuelve a él.
func corte(borde:Vector3,f:Vector3,h:float):
	nivel=0
	var lado:=f.cross(UP)
	var fondo:=azar.randf_range(.22,.49)
	var sesgo:=azar.randf_range(-.084,.084)
	var tinte:=Color("6a5745").lerp(Color("526048"),azar.randf())
	var escalas:=[-.1,.25,.66,.88,.97,.995]
	var radios:=[1.06,.94,.85,.67,.31,-.11]
	for k in escalas.size():
		var t:float=escalas[k]
		for j in 8:
			var x:=float(j)/7.
			var centro:=sin(PI*x)
			var m:=azar.randf_range(.86,1.12)*fondo*float(radios[k])
			var u:=borde+lado*((x-.5)*3.42+sesgo*t*centro)
			u+=f*(m*(.67+.41*centro) if j>0 and j<7 else -.067)
			u.y+=h*t+minf(h*.11,.21)*centro*sin(PI*maxf(t,0.))*azar.randf_range(-1.,1.)
			var nor:=f+lado*(x-.5)*.74+UP*(.1+1.63*smoothstep(.78,1.,t))
			var i:=punto(u,nor,tinte,t,0.,0)
			if j>0 and k>0:cara(i-9,i-8,i-1,i)

func escarpa(borde:Vector3,f:Vector3,h:float):
	var l:=f.cross(UP)
	var alto:=minf(6.6,h*azar.randf_range(.48,.97))
	var r:=azar.randf_range(.51,1.06)
	nivel=0
	roca(borde+l*azar.randf_range(-.36,.36)-f*.125,f,alto,azar.randf_range(1.45,2.19),r,azar.randf_range(-.53,.53))
	var lado:=1. if azar.randf()>.5 else -1.
	# En la parte baja del muro sobresalen lajas irregulares erosionadas.
	if alto>1.4 and azar.randf()<.82:
		nivel=0
		roca(borde-f*.063-l*.59*lado,f,alto*azar.randf_range(.24,.67),azar.randf_range(.83,1.56),1.31*r+.28,-.37*lado)
	if h>4. and azar.randf()<.81:
		roca(borde+l*lado*.82-f*.18,f,minf(8.6,h*.94),azar.randf_range(.67,1.19),r*.83,-lado*.28)
	nivel=1
	var pie:=borde-l*lado*azar.randf_range(.28,1.18)+f*r*.74
	roca(pie,f,azar.randf_range(.21,.74),azar.randf_range(.44,.95),r*.55,.22)
	if azar.randf()<.63:
		nivel=2
		roca(pie+f*.35+l*.58,f,.18,.37,.36,-.09)

	if h>1.9 and azar.randf()<.52:
		# Cada abanico nace de la pared y cae por el labio de la roca.
		var alto_mata:=minf(h-.14,alto+.19)
		var raiz:=borde+UP*alto_mata-f*.09+l*azar.randf_range(-.7,.7)
		var escala:=azar.randf_range(.62,1.41)
		for j in 10:
			nivel=1 if j<4 else 2
			var dx:=(f*azar.randf_range(.53,.96)+l*azar.randf_range(-.81,.81))
			var izq:=dx.cross(UP).normalized()
			var largo:=azar.randf_range(.54,1.14)*escala
			var tinta:=Color("3a6734").lerp(Color("bdcb4f"),azar.randf()*.71)
			var caida:=azar.randf_range(.53,1.05)
			for k in 6:
				var t:=k*.2
				var p:Vector3=raiz+largo*(dx*(1.-pow(1.-t,2.4))+UP*(.49*sin(t*PI)-t*caida))
				var ancho:=(.018+.082*sin(t*PI))*(1.-.61*t)
				var color:=tinta.lerp(Color("becd56"),t*.47)
				var ii:=punto(p-izq*ancho,UP+f*t-izq*.43,color,t,-1.,1)
				punto(p+izq*ancho,UP+f*t+izq*.43,color,t,1.,1)
				if k>0:cara(ii-2,ii-1,ii,ii+1)

func totoral(p:Vector3,frente:Vector3):
	var escala:=azar.randf_range(.77,1.28)
	var matiz:=azar.randf()
	var raiz:=Color("314036").lerp(Color("493924"),matiz)
	var verde:=Color("619048").lerp(Color("b6bb51"),matiz)
	var espigas:=azar.randi_range(1,3)
	var angulo:=azar.randf()*TAU
	for j in espigas:
		nivel=0 if j==0 else 1
		var a:=angulo+2.4*j
		var pie:=p+direccion(a)*(.08+.11*j)-UP*.1
		var alto:=escala*azar.randf_range(1.09,1.74)
		var rumbo:=(UP+direccion(a)*azar.randf_range(.06,.293)).normalized()
		var der:=rumbo.cross(Vector3.FORWARD).normalized()
		var otra:=rumbo.cross(der)
		var anillos:=[-.03,.48,.78,.80,.824,.947,.96,.974,1.049]
		var anchos:=[.024,.018,.013,.041,.046,.04,.029,.008,.002]
		for h in anillos.size():
			var k:=vert.size()
			var t:float=anillos[h]
			var color:=raiz.lerp(verde,t)
			if h>=3:color=Color("67372a").lerp(Color("c07d3d"),.62 if h>5 else .2)
			if h>6:color=Color("d2b873")
			for i in 6:
				var a2:=TAU*i/6.
				var d:=der*cos(a2)+otra*sin(a2)
				var pos:=pie+rumbo*alto*t+d*float(anchos[h])*escala
				punto(pos,d,color,maxf(0.,t),sin(a2),2 if h>=3 else 1)
			if h>0:
				for i in 6:
					var b:=k+(i+1)%6
					cara(k+i-6,b-6,k+i,b)
	for j in 13:
		nivel=0 if j<4 else (1 if j<9 else 2)
		var d:=(direccion(angulo+2.39996*j)+frente*.35).normalized()
		var ancho:=azar.randf_range(.021,.056)*escala
		var l:=d.cross(UP)
		var largo:=azar.randf_range(.49,1.17)*escala
		var arco:=azar.randf_range(.12,.76)
		var pie:=p+d*azar.randf_range(.029,.24)-UP*.088
		var tono:=verde.lerp(Color("b4d266"),azar.randf()*.65)
		var inicio:=vert.size()
		for h in 4:
			var t:=float(h)/4.
			var eje:=pie+largo*(UP*(t-.72*arco*t*t)+d*arco*t*t)
			var n:=(d*(1.-1.44*arco*t)-UP*arco*t*2.).normalized()
			var r:=ancho*(.81+.26*sin(PI*t)-.21*t)
			var color:=raiz.lerp(tono,smoothstep(-.11,.97,t))
			punto(eje-l*r,n-l*.52,color,t,-1.,1)
			punto(eje+n*.35*r,n,color.lightened(.092),t,0.,1)
			punto(eje+l*r,n+l*.52,color,t,1.,1)
			if h>0:
				var k:=inicio+h*3
				cara(k-3,k-2,k,k+1)
				cara(k-2,k-1,k+1,k+2)
		var punta:=punto(pie+largo*(UP*(1.-.72*arco)+d*arco),UP,tono,1.,0.,1)
		tri(punta-3,punta-2,punta)
		tri(punta-2,punta-1,punta)

func limbo(p:Vector3,r:float,fase:float):
	# Hendidura radial, borde levantado y nervaduras en abanico.
	var a0:=azar.randf()*TAU
	var tinte:=Color("276344").lerp(Color("93b74a"),azar.randf()*.84)
	var k:=punto(p+UP*.021,UP,tinte.darkened(.35),0.,0.,3,fase)
	var lados:=32 if nivel==0 else 21
	for i in lados+1:
		var a:=a0+(TAU-.34)*float(i)/lados
		var d:=direccion(a)
		var normal:=UP-d*.27
		var edad:=.96+.064*sin(3.*a)+.035*sin(7.*a)+.019*sin(13.*a)
		var radio:=r*edad
		var y:=.014*sin(4.*a+fase)+.006*sin(9.*a)
		var verde:=tinte.lerp(Color("d5ca5c"),.17+.097*cos(3.*a))
		var corte:=.83 if i==0 or i==lados else 1.
		var mid:=punto(p+d*radio*.66+UP*(.046+y*.36),UP,tinte,d.x*.66,d.z*.66,3,fase)
		punto(p+d*radio*corte+UP*(.055+y),normal,verde,d.x,d.z,3,fase)
		if i>0:
			tri(k,mid-2,mid)
			cara(mid-2,mid-1,mid,mid+1)

func corola(p:Vector3,r:float,tono:Color,fase:float):
	# Receptáculo entre el limbo y la primera vuelta, sin luz bajo la flor.
	var cuello:=vert.size()
	for i in 9:
		var d:=direccion(i*TAU/9.)
		punto(p+d*r*.132-UP*.041,d,Color("335e38"),0.,0.,3,fase)
		punto(p+d*r*.24+UP*.036,d+UP,Color("869942"),0.,0.,3,fase)
	for i in 9:
		var a:=cuello+2*i
		var b:=cuello+2*((i+1)%9)
		cara(a,b,a+1,b+1)
	var blanco:=Color("fff2e2")
	for vuelta in 3:
		var n:=11-vuelta*2
		nivel=0 if vuelta==0 else 1
		for j in n:
			var a:=TAU*(j+vuelta*.49)/n+fase+azar.randf_range(-.064,.064)
			var d:=direccion(a)
			var l:=d.cross(UP)
			var longitud:=r*(.79-.173*vuelta)*azar.randf_range(.89,1.08)
			var alzar:=r*(.312+.158*vuelta)*azar.randf_range(.87,1.13)
			var color:=tono.lerp(blanco,.12+.135*vuelta+azar.randf()*.17)
			var k:=punto(p+d*r*.045,UP,tono.darkened(.27),0.,0.,4,fase)
			for i in range(1,6):
				var t:=i/6.
				var radio:float=pow(sin(t*PI),.77)*r*(.19-.025*vuelta)*(.79+.36*t)
				var y:=alzar*(.24*t+.76*t*t)+r*.077*sin(t*PI)
				var eje:=p+d*longitud*t+UP*y+l*.032*r*sin(t*PI+j)
				var normal:=(UP*longitud-d*alzar*(.36+t)).normalized()
				var c:=color.lerp(blanco,.46*t)
				var b:=punto(eje-l*radio+normal*radio*.312-d*radio*.09,normal+l*.68,c,t,-1.,4,fase)
				punto(eje,normal,tono.lerp(c,t*.86),t,0.,4,fase)
				punto(eje+l*radio+normal*radio*.312-d*radio*.09,normal-l*.68,c,t,1.,4,fase)
				if i==1:
					tri(k,b,b+1)
					tri(k,b+1,b+2)
				else:
					cara(b-3,b-2,b,b+1)
					cara(b-2,b-1,b+1,b+2)
			var punta:=punto(p+d*longitud+UP*alzar,UP-d,color.lerp(blanco,.72),1.,0.,4,fase)
			tri(punta-3,punta-2,punta)
			tri(punta-2,punta-1,punta)
	# Centro ocre y estambres de alturas distintas.
	nivel=1
	var sol:=punto(p+UP*r*.379,UP,Color("ffce44"),1.,0.,5,fase)
	for i in 12:
		var d:=direccion(TAU*i/12.)
		punto(p+d*r*.221+UP*r*.22,d+UP,Color("f38423"),.2,0.,5,fase)
	for i in 12:tri(sol,sol+1+i,sol+1+(i+1)%12)
	nivel=2
	for i in 24:
		var d:=direccion(float(i)*2.39996)
		var l:=d.cross(UP)
		var antera:=p+d*r*azar.randf_range(.053,.187)+UP*r*azar.randf_range(.402,.514)
		var o:=punto(antera+UP*r*.033,UP,Color("fff48b"),1.,0.,5,fase)
		punto(antera-l*r*.025,UP-l,Color("ffce48"),.84,0.,5,fase)
		punto(antera+l*r*.025,UP+l,Color("ffce48"),.84,0.,5,fase)
		punto(p+d*r*.044,UP+d,Color("ec7522"),.0,0.,5,fase)
		tri(o,o+1,o+2)
		tri(o+1,o+2,o+3)

func nenufar(p:Vector3,r:float,tono:float,f:Vector3,pulga:bool):
	var fase:=azar.randf()*TAU
	nivel=0
	limbo(p,r,fase)
	nivel=1
	var a:=atan2(f.z,f.x)+azar.randf_range(-.4,.4)
	for i in azar.randi_range(1,3):
		var d:=direccion(a+i*2.15)
		var base:=p+d*r*azar.randf_range(1.38,1.67)
		limbo(base,r*azar.randf_range(.36,.57),fase)
	if tono<.23:return
	var petalo:=Color("ffcd84") if tono<.5 else (Color("e54e86") if pulga else Color("9766da"))
	corola(p+UP*.061,r,petalo,fase)
	# Los arcos se abren por segmentos. El shader mueve cada frente en el agua.
	nivel=2
	for j in 4:
		var a0:=fase+PI*.5*j
		var largo:=azar.randf_range(.59,1.18)
		for i in 10:
			var t:=i/9.
			var b:=a0+largo*t
			var d:=direccion(b)
			var radio:=r*(1.62+.076*sin(b*3.)+.044*sin(b*7.+fase))
			var k:=punto(p+d*radio+UP*.008,UP,Color("87bdb1"),d.x,d.z,6,fase)
			punto(p+d*(radio+.011*sin(.08+t*3.))+UP*.008,UP,Color("b9e0cd"),d.x,d.z,6,fase)
			if i>0:cara(k-2,k-1,k,k+1)
