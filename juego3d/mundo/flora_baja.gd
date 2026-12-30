extends RefCounted
## Modelos compartidos por el exterior. UV.x mide flexión desde la raíz.
## UV.y separa pétalos y nervaduras. Los cuatro índices usan los mismos vértices.
const UP:=Vector3.UP
const ORO:=Color("ffbe39")
const GIRO:=2.39996323
const FLORES:=[Color("fff8e8"),Color("ffd63b"),Color("af82f5"),Color("ff89b0")]
const MARCAS:=[Color8(250,250,255),Color8(255,236,110),Color8(190,160,255),Color8(255,160,190)]
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()
var uv:=PackedVector2Array()
var uv2:=PackedVector2Array()
var ind:=[PackedInt32Array(),PackedInt32Array(),PackedInt32Array(),PackedInt32Array()]
var rng:=RandomNumberGenerator.new()

func punto(p:Vector3,normal:Vector3,col:Color,f:float,luz:=0.,local:=Vector2.ZERO)->int:
	var k:=v.size()
	v.append(p)
	n.append(normal.normalized())
	c.append(col)
	uv.append(Vector2(f,luz))
	uv2.append(local)
	return k

func tri(a:int,b:int,d:int,fin:=3,inicio:=0)->void:
	for j in range(inicio,fin+1):
		ind[j].append(a)
		ind[j].append(b)
		ind[j].append(d)

func radial(a:float)->Vector3:
	return Vector3(cos(a),0.,sin(a))

# Sección triangular de radio decreciente, simplificada a distancia.
func tallo(a:Vector3,b:Vector3,r:float,s:float,tono:Color,f:float,g:float,fin:=3)->void:
	var eje:=(b-a).normalized()
	var lado:=eje.cross(Vector3.RIGHT if absf(eje.x)<.85 else Vector3.BACK).normalized()
	var transversal:=eje.cross(lado)
	var k:=v.size()
	for i in 3:
		var dir:=lado*cos(TAU*i/3.)+transversal*sin(TAU*i/3.)
		punto(a+dir*r,dir,tono.darkened(.06),f)
		punto(b+dir*s,dir,tono.lightened(.07),g)
	for i in 3:
		var j:=k+2*i
		var h:=k+2*((i+1)%3)
		var hasta:=mini(fin,1 if i==2 else (2 if i==1 else 3))
		tri(j,j+1,h,hasta)
		tri(h,j+1,h+1,hasta)

# Limbo con ápice caído, nervio elevado, dos márgenes que giran y envés.
func hoja(p:Vector3,e:Vector3,w:float,tinte:Color,f:float,fin:=3,giro:=0.)->void:
	var eje:=e.normalized()
	var lado:=eje.cross(UP).normalized().rotated(eje,giro)
	var norm:=lado.cross(eje).normalized()
	var k:=v.size()
	var punta:=p+e
	var arco:=w*.86
	var peso:=minf(.26,e.length()*.59)
	punto(p,norm,tinte.darkened(.38),f,.31)
	for j in 2:
		var t:=.36 if j==0 else .726
		var centro:=p+e*t+norm*arco*(1. if j==0 else .83)
		var ancho:=w*(1. if j==0 else .74)
		var borde:=lado.rotated(eje,.23 if j==0 else -.16)
		var tono:=tinte.lerp(Color("c5d967"),.035 if j==0 else .105)
		var flex:=f+t*peso
		punto(centro-borde*ancho,(norm-borde*.6),tono.darkened(.13),flex,.31,Vector2(t,-1.))
		punto(centro+norm*w*.32,norm,tono.lightened(.055),flex,.31,Vector2(t,0.))
		punto(centro+borde*ancho,(norm+borde*.6),tono,flex,.31,Vector2(t,1.))
	punto(punta,norm+eje*.66,tinte.lightened(.16),f+peso,.31,Vector2(1.,0.))
	tri(k,k+1,k+2,mini(fin,1))
	tri(k,k+2,k+3,mini(fin,1))
	for j in [1,2]:
		tri(k+j,k+j+3,k+j+1,0)
		tri(k+j+1,k+j+3,k+j+4,0)
		tri(k+j+3,k+7,k+j+4,0)
		tri(k+j,k+7,k+j+1,mini(fin,1),1)
	tri(k,k+1,k+7,fin,2)
	tri(k,k+7,k+3,fin,2)

# El centro y las bayas tienen volumen también vistos desde abajo.
func fruto(p:Vector3,eje:Vector3,r:float,alto:float,tono:Color,f:float,fin:=3,caras:=7)->void:
	var lado:=eje.cross(Vector3.RIGHT if absf(eje.x)<.86 else Vector3.BACK).normalized()
	var frente:=lado.cross(eje)
	var k:=v.size()
	punto(p+eje*alto,eje,tono.lightened(.36),f,.25)
	punto(p-eje*alto,-eje,tono.darkened(.29),f)
	for i in caras:
		var a:=TAU*i/caras
		var d:=lado*cos(a)+frente*sin(a)
		punto(p+d*r,d+eje*.26,tono,f,.15)
	for i in caras:
		var a:=k+2+i
		var b:=k+2+(i+1)%caras
		tri(k,a,b,mini(1,fin))
		tri(k+1,b,a,mini(1,fin))
	for i in 3:
		var a:=k+2+(i*caras)/3
		var b:=k+2+((i+1)%3)*caras/3
		tri(k,a,b,fin,2)
		tri(k+1,b,a,fin,2)

# Corolas independientes y ahuecadas. Cada pétalo se abre y se curva
# hacia la luz. El extremo está levemente hendido en rosa y azaleas.
func corola(p:Vector3,eje:Vector3,r:float,tono:Color,tipo:int,f:float,fin:=3,grande:=true)->void:
	var u:=eje.cross(Vector3.RIGHT if absf(eje.x)<.83 else Vector3.BACK).normalized()
	var v2:=eje.cross(u)
	var cantidad:int=[10,7,6,5,5,5][tipo]
	var apertura:float=[.17,.42,.55,.34,.61,.49][tipo]
	var ancho:float=[.205,.37,.34,.52,.55,.39][tipo]
	var paso:=rng.randf()*TAU
	var centro:Color=[Color("f4a62c"),Color("c45917"),Color("ffdd8d"),Color("ec9742"),Color("ffd59a"),ORO][tipo]
	for j in cantidad:
		var a:=paso+TAU*j/cantidad+rng.randf_range(-.053,.053)
		var radial_p:=u*cos(a)+v2*sin(a)
		var transversal:=eje.cross(radial_p)
		var largo:=r*rng.randf_range(.845,1.11)
		var altura:=apertura+rng.randf_range(-.16,.143)
		var claro:=tono.lightened(rng.randf_range(.05,.19))
		var oscuro:=tono.lerp(Color("b42b64") if tipo>1 else Color("e66f13"),.47)
		var hendido:=tipo==3 or tipo==4
		var marca:=.94 if tipo==4 else .73
		var k:=v.size()
		punto(p+radial_p*r*.043,eje,oscuro,f,marca)
		for i in 5:
			var t:float=[.225,.50,.742,.888,.969][i]
			var radio:float=[.39,.81,1.,.895,.54][i]*ancho*largo
			var h:=altura*t*t+.137*sin(PI*t)
			var medio:=p+(radial_p*t+eje*h)*largo
			var norm:=(eje-radial_p*(altura*1.32*t+.232*cos(PI*t))).normalized()
			var color:=oscuro.lerp(claro,smoothstep(.15,.97,t))
			var flex:=f+.27*t*r
			var ala:=transversal.rotated(radial_p,.27*t)
			for signo in [-1.,0.,1.]:
				var q:Vector3=medio+ala*radio*signo+eje*radio*(.264*absf(signo)-.036)
				if i==4 and hendido:q+=radial_p*largo*(.038*absf(signo)-.043)
				var tinta:=color.lightened(.095 if signo!=0. else .008)
				punto(q,norm-ala*signo*.51,tinta,flex,marca,Vector2(t,signo))
		var pico:=.945 if hendido else 1.035
		punto(p+(radial_p*pico+eje*(altura-.025))*largo,eje-radial_p*altura,claro.lightened(.17),f+.26*r,marca,Vector2(1.,0.))
		for i in [1,2]:
			tri(k,k+i,k+i+1,0)
			for l in [i,i+3,i+6,i+9]:
				tri(k+l,k+l+3,k+l+1,0)
				tri(k+l+1,k+l+3,k+l+4,0)
			tri(k+i+12,k+16,k+i+13,0)
			tri(k,k+i+3,k+i+4,mini(1,fin),1)
			tri(k+i+3,k+i+9,k+i+4,mini(1,fin),1)
			tri(k+i+4,k+i+9,k+i+10,mini(1,fin),1)
			tri(k+i+9,k+16,k+i+10,mini(1,fin),1)
		tri(k,k+7,k+16,fin,2)
		tri(k,k+16,k+9,fin,2)
	fruto(p+eje*r*.074,eje,r*.223,r*.158,centro,f,fin,8)
	if not grande:return
	for j in (10 if tipo<2 else 7):
		var a:=TAU*j/(10. if tipo<2 else 7.)
		var dir:=(u*cos(a)+v2*sin(a))
		var alt:=rng.randf_range(.17,.29) if tipo<2 else rng.randf_range(.32,.48)
		var q:=p+dir*r*.192+eje*r*alt
		tallo(p+dir*r*.11,q,.011*r,.018*r,centro.lightened(.29),f,f,0)
		fruto(q,eje,.043*r,.055*r,Color("ffda59"),f,0,4)

func silvestre(tipo:int)->void:
	var tinte:=Color("438341")
	for j in 8:
		var a:=j*GIRO
		var d:=radial(a)
		hoja(d*.013,d*rng.randf_range(.17,.31)+UP*rng.randf_range(.055,.142),rng.randf_range(.04,.082),tinte.lerp(Color("91bc46"),rng.randf()),0.,3 if j%2==0 else 1,.24*sin(a))
	for j in 3:
		var lado:=radial(j*GIRO+.48)
		var h:float=[.553,.376,.302][j]
		var giro:float=[.061,.211,.175][j]
		var fin:=3 if j==0 else (2 if j==1 else 1)
		var raiz:=lado*.032-UP*.046
		var medio:=raiz+UP*h*.48+lado*giro*.3
		var punta:=raiz+UP*h+lado*giro
		var f:=h*1.72
		tallo(raiz,medio,.014,.012,tinte,0.,f*.45,fin)
		tallo(medio,punta,.012,.009,Color("6f9b42"),f*.45,f,fin)
		for i in 2:
			var eje:=radial(j*GIRO+i*PI+.66)
			hoja(medio,eje*.157+UP*(.03+.078*i),.048,Color("86b148"),f*.45,mini(2,fin),-.38)
		var normal:=(UP+lado*(.32 if j==0 else .61)).normalized()
		var tono:Color=FLORES[tipo]
		if j==2:
			fruto(punta,normal,.046,.069,tono,f,1)
			fruto(punta-normal*.041,normal,.04,.047,tinte,f,1)
		else:
			corola(punta,normal,.191 if j==0 else .127,tono,tipo,f,fin,j==0)

func hierbas()->void:
	for j in 15:
		var t:=float(j)/15.
		var eje:=radial(j*GIRO)
		var h:=rng.randf_range(.29,.52)*(.61+t*.53)
		var tono:=Color("377548").lerp(Color("adc44d"),rng.randf())
		hoja(eje*(.115-.105*t)-UP*.021,eje*(.34-.29*t)+UP*h,.034+.028*(1.-t),tono,0.,3 if j%3==0 else (2 if j%2 else 1),rng.randf_range(-.93,.93))

func baya(p:Vector3,tono:Color,f:float,fin:int)->void:
	# El fruto tiene hombros redondeados, brillo en el costado y un pequeño cáliz.
	var k:=v.size()
	var r:=rng.randf_range(.045,.062)
	for i in 3:
		var y:float=[-.729,.0,.743][i]
		var w:float=[.69,.992,.684][i]
		for j in 8:
			var d:=radial(j*TAU/8.)
			var eje:=d*w+UP*y
			var color:=tono.darkened(.25*(1.-y))
			if j==5 and i==2:color=color.lightened(.53)
			punto(p+eje*r,eje,color,f)
	var alto:=punto(p+UP*r*.975,UP,tono.lightened(.15),f)
	var bajo:=punto(p-UP*r,-UP,tono.darkened(.49),f)
	for j in 8:
		var a:=k+j
		var b:=k+(j+1)%8
		tri(a,b,bajo,0)
		for i in [0,8]:
			tri(a+i,b+i,a+i+8,0)
			tri(a+i+8,b+i,b+i+8,0)
		tri(a+16,b+16,alto,0)
		tri(a+8,b+8,bajo,mini(1,fin),1)
		tri(a+8,alto,b+8,mini(1,fin),1)
		if j%2==0:
			var otro:=k+(j+2)%8+8
			tri(a+8,otro,bajo,fin,2)
			tri(a+8,alto,otro,fin,2)
	var oscuro:=Color("64333b")
	var corona:=punto(p+UP*r*1.055,UP,oscuro,f)
	for i in 5:
		var dir:=radial(i*TAU/5.)
		var q:=p+(dir*.396+UP*.963)*r
		var nudo:=punto(q,UP,oscuro,f)
		punto(q+dir.cross(UP)*r*.17,UP,oscuro,f)
		tri(corona,nudo,nudo+1,0)

# La altura y el radio de cada rama varían para dejar espacio entre brotes.
func matorral(tipo:int)->void:
	var alto:float=[.77,1.06,1.08,1.24,.85,1.18][tipo]
	var base:Color=[Color("206644"),Color("205b43"),Color("214e3c"),Color("586e28"),Color("22635c"),Color("91352d")][tipo]
	var sol:Color=[Color("99c655"),Color("83b547"),Color("7da941"),Color("b8c746"),Color("92c575"),Color("ffa72c")][tipo]
	var retama:=tipo==3
	var total:=15 if retama else 14
	for j in total:
		var paso:=j*GIRO+rng.randf_range(-.23,.23)
		var lado:=radial(paso)
		var ancho:=lado.cross(UP)
		var t:=float(j)/total
		var h:=(.45+.56*t)*alto*rng.randf_range(.82,1.15)
		var fuera:=(.919-.832*t)*rng.randf_range(.77,1.05)
		var fin:=2 if j%3==1 else 3
		var madera:=base.lerp(Color("663d31"),.78) if not retama else base
		var raiz:=lado*.086-UP*.034
		var p:=raiz
		var f:=0.
		var porte:=5 if retama else 6
		for i in range(1,porte+1):
			var r:=float(i)/porte
			var q:=raiz+UP*(h*(1.3*r-.30*r*r))+lado*fuera*pow(r,1.26)+ancho*.053*sin(paso+4.*r)*r
			var g:=r*r*(.34+.42*t)
			tallo(p,q,lerpf(.022,.011,r),lerpf(.019,.006,r),madera.lerp(base,r),f,g,fin)
			if i>1 and (tipo not in [1,2] or i<porte):
				var tono:=base.lerp(sol,clampf(.03+r*.39+t*.22+rng.randf_range(-.17,.23),0.,1.))
				for signo in [-1.,1.]:
					var rama:=radial(paso+signo*(.72+.55*sin(1.21*i+j)))
					var largo:=rng.randf_range(.16,.256) if retama else rng.randf_range(.21,.353)
					var elev:=rng.randf_range(.011,.117)
					if tipo in [1,2] and i>3:
						largo*=.78
						elev-=.08
					var e:=rama*largo+UP*elev
					var radio:=largo*(.154 if retama else .31)
					var nivel:=fin if i%2==0 or i==porte else 1
					hoja(q,e,radio,tono,g,nivel,rng.randf_range(-.72,.72))
					if not retama:
						var eje:Vector3=(rama*.53+ancho*signo*.82).normalized()
						hoja(q,eje*(largo*.77)-UP*elev*.47,radio*.79,tono.darkened(.05),g,1 if i%2==0 else 0,.47*signo)
			p=q
			f=g
		var normal:=(UP+lado*rng.randf_range(.33,1.28)).normalized()
		if tipo in [1,2]:
			var flor:=p+normal*(.132 if tipo==2 else .088)
			tallo(p,flor,.009,.006,base,f,f,fin)
			p=flor
		if tipo==1:
			for i in 6:
				var dir:=radial(paso+i*GIRO)
				var q:=p+dir*.072+UP*(.055-.043*(i%3))
				tallo(p,q,.007,.004,base,f,f,1)
				baya(q,Color("b91f47").lerp(Color("ff5241"),rng.randf()),f,fin if i<3 else 1)
		elif tipo==2:
			var tono:=Color("eb427b").lerp(Color("ffb5c8"),rng.randf())
			corola(p,normal,rng.randf_range(.152,.209),tono,4,f,fin,true)
			for signo in [-1.,1.]:
				var d:Vector3=(lado*.56+ancho*.91*signo).normalized()
				var extremo:=p+d*.179-UP*.071
				tallo(p,extremo,.009,.006,base,f,f,2)
				if signo>0. and j%2==0:
					fruto(extremo,normal,.053,.08,tono,f,1)
				else:
					corola(extremo,(normal+d*.72).normalized(),.132,tono.lightened(.19),4,f,2,false)
		elif retama:
			for i in 4:
				var d:=radial(paso+i*GIRO)
				var q:=p+UP*.066*i+d*.065
				var y:=p+UP*.066*i
				tallo(y,y+UP*.066,.009,.007,base,f,f,2)
				tallo(y,q,.006,.004,base,f,f,1)
				corola(q,(d+UP*.66).normalized(),.093,Color("ffb01d").lerp(Color("fff190"),rng.randf()),5,f,fin if i%2==0 else 1,false)
		else:
			for l in 5:
				var d:=radial(paso+l*GIRO)
				var tinta:=base.lerp(sol,rng.randf_range(.45,.98))
				hoja(p,d*rng.randf_range(.153,.225)+UP*rng.randf_range(.037,.16),.073,tinta,f,fin if l%2==0 else 1,.32*sin(l))

func helecho()->void:
	for j in 12:
		var eje:=radial(j*GIRO)
		var lado:=eje.cross(UP)
		var h:=rng.randf_range(.66,.92) if j<7 else rng.randf_range(.96,1.17)
		var largo:=rng.randf_range(.82,1.13) if j<7 else rng.randf_range(.39,.67)
		var origen:=eje*.028-UP*.031
		var p:=origen
		var flex:=0.
		var fin:=3 if j%4!=1 else 2
		for i in range(1,12):
			var t:=i/11.
			var q:=origen+eje*largo*pow(t,1.54)+UP*h*(1.87*t-1.20*t*t)
			var f:=.79*t*t
			var color:=Color("154c50").lerp(Color("63ceaa"),t*.86+.112*sin(float(j)))
			tallo(p,q,.016-.008*t,.015-.01*t,color.lightened(.12),flex,f,fin)
			if i>=2:
				for signo in [-1.,1.]:
					var le:=.226*sin(PI*(.12+.83*t))+.031
					var e:Vector3=(eje*(.22+.48*t)+signo*lado+UP*.18)*le
					hoja(q,e,le*.221,color,f,fin if i%2==0 else 1,signo*.18)
			p=q
			flex=f
		hoja(p,eje*.183-UP*.06,.044,Color("84d3ac"),flex,fin)

func colgante(corta:bool)->void:
	var largo:=1.04 if corta else 1.76
	var brazo:=Vector3(-.41,.61,-.044)
	tallo(Vector3(-1.,.17,0.),brazo,.027,.019,Color("524c32"),0.,0.)
	tallo(brazo,Vector3.ZERO,.019,.012,Color("537144"),0.,0.)
	for i in 4:
		var q:=brazo*(i*.25)
		hoja(q,Vector3(.051,.047,.21 if i%2 else -.21),.058,Color("54984b"),0.,1)
	var p:=Vector3.ZERO
	var peso:=0.
	var pasos:=6 if corta else 9
	for i in range(1,pasos+1):
		var t:=float(i)/pasos
		var q:=Vector3(.09*sin(t*6.),-largo*t,.10*sin(t*3.6))
		var f:=.99*t*t
		tallo(p,q,.012,.009,Color("437347"),peso,f)
		var d:=radial(i*GIRO)
		hoja(q,d*.162-UP*.21,.092,Color("2b7255").lerp(Color("8fbe54"),t),f,3 if i%2==1 else 1,.19)
		p=q
		peso=f

# Los cantos pequeños son decorativos y comparten el lote de la pradera.
# Sus pesos de flexión son nulos en todos los niveles de detalle.
func canto(p:Vector3,tam:Vector3,tinta:Color,fin:int)->void:
	var k:=v.size()
	var giro:=rng.randf()*TAU
	var cortes:=8
	var radio:=[]
	for j in cortes:radio.append(rng.randf_range(.816,1.084))
	for i in 4:
		var h:float=[-.116,.266,.735,.93][i]
		var escala:float=[.85,1.,.783,.46][i]
		for j in cortes:
			var d:=radial(giro+TAU*j/cortes)
			var q:=p+(d*float(radio[j])*escala+UP*(h+rng.randf_range(-.061,.061)))*tam
			var normal:=(d*(1.-.16*i)+UP*(h*1.52-.37)).normalized()
			var tono:=tinta.darkened(.36*(1.-h)).lightened(rng.randf()*.072)
			punto(q,normal,tono,0.)
	var tapa:=punto(p+UP*tam.y,UP,tinta.lightened(.09),0.)
	var base:=punto(p-UP*tam.y*.17,-UP,tinta.darkened(.41),0.)
	for nivel in range(fin+1):
		var paso:=1 if nivel<=1 else 2
		var anillos:Array=[[0,1,2,3],[0,1,2],[0,1,2],[0,2]][nivel]
		for i in range(0,cortes,paso):
			var a:=k+i
			var b:=k+(i+paso)%cortes
			tri(base,b,a,nivel,nivel)
			for j in range(1,anillos.size()):
				var l:int=anillos[j-1]*cortes
				var h:int=anillos[j]*cortes
				tri(a+l,b+l,a+h,nivel,nivel)
				tri(a+h,b+l,b+h,nivel,nivel)
			var fin_anillo:int=anillos.back()*cortes
			tri(tapa,a+fin_anillo,b+fin_anillo,nivel,nivel)

func cantos()->void:
	canto(Vector3(-.23,0.,-.11),Vector3(.63,.574,.49),Color("8a8797"),3)
	canto(Vector3(.45,0.,.04),Vector3(.47,.396,.373),Color("aaa8ac"),3)
	canto(Vector3(-.084,0.,.43),Vector3(.304,.223,.27),Color("737c84"),2)
	canto(Vector3(.74,0.,.50),Vector3(.176,.131,.119),Color("818393"),1)

func nueva(id:int)->ArrayMesh:
	rng.seed=36641+id*197
	match id:
		5,6,7,8:silvestre(id-5)
		9:hierbas()
		14:helecho()
		10,11,12,13,15:matorral(id-10)
		16,17:colgante(id==17)
		18:cantos()
		_:assert(false)
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=uv2
	a[Mesh.ARRAY_INDEX]=ind[0]
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{.012:ind[1],.032:ind[2],.071:ind[3]})
	return mesh
