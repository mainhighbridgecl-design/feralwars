extends "res://juego3d/mundo/relieve_oeste.gd"
## El plano de perros reserva la puerta occidental para un muelle. El suelo,
## las dos vallas y las barreras de agua siguen perteneciendo al generador.
## Origen local del tablero en el eje de las barcas, a la altura de los pies.
const ORIGEN:=Vector3(-80,0,0)
const TABLAS:=[Color("b77848"),Color("bf8955"),Color("a86a41"),Color("ba7b48"),Color("c08c5c")]
const SOMBRA:=Color("482b29")
const NOGAL:=Color("743d2b")
const MADERA:=Color("a25c34")
const HIERRO:=Color("343547")
const ORO:=Color("e9ab53")
const AMBAR:=Color("ffcc74")
const CABO:=Color("cc9b61")
const ROJO:=Color("a62536")
const VINO:=Color("681c2b")
const MARINO:=Color("184b55")
const LINO:=Color("ffe5ad")
const TELA:=6
const FOQUE:=7
const GALLARDETE:=8
const CUBIERTA:=9
const MAROMA:=10
const COSTADO:=11
const DISTANCIA:=8.45
var datos:=PackedVector2Array()
var peso:=0.0

## Evitar sustituir cajas ajenas al aparejo en versiones distintas del plano.
static func barca(p:Dictionary)->bool:
	if p.t!="caja" or p.has("k") or p.has("b") or not p.has("s"):return false
	var o:=Vector3(p.p[0],p.p[1],p.p[2])
	if absf(o.z)!=9.:return false
	var s:=Vector3(p.s[0],p.s[1],p.s[2])
	if is_equal_approx(o.x,-80.):
		return (is_equal_approx(o.y,-.55) and s.is_equal_approx(Vector3(6,.7,2.2))) or (
			is_equal_approx(o.y,-.05) and s.is_equal_approx(Vector3(5,.3,1.5))) or (
			is_equal_approx(o.y,1.8) and s.is_equal_approx(Vector3(.18,3.4,.18)))
	return is_equal_approx(o.x,-79.3) and is_equal_approx(o.y,2.2) and s.is_equal_approx(Vector3(1.3,1.9,.06))

static func compatible(p:Dictionary)->bool:
	if p.filas.size()!=76 or p.x0!=-113 or p.z0!=-112:return false
	for j in [36,37,38]:
		if p.filas[j].substr(8,5)!="wwuuu":return false
	var piezas:={}
	var puerta:=false
	for item in p.piezas:
		if item.t=="puerta" and item.p[0]==-72 and item.p[2]==0:puerta=true
		if barca(item):piezas[Vector3(item.p[0],item.p[1],item.p[2])]=true
	return puerta and piezas.size()==8

func punto(p:Vector3,normal:Vector3,tono:Color,tipo:int,flex:=0.0)->void:
	super.punto(p,normal,tono,tipo,flex)
	datos.append(Vector2(peso,0))

func lote(padre:Node3D,nombre:String,lugar:Vector3)->void:
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=datos
	a[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{.012:media,.038:larga})
	var nodo:=MeshInstance3D.new()
	nodo.mesh=m
	nodo.name=nombre
	nodo.material_override=material
	nodo.position=lugar
	nodo.visibility_range_end=94.
	nodo.extra_cull_margin=.51
	padre.add_child(nodo)
	v.clear()
	n.clear()
	c.clear()
	uv.clear()
	datos.clear()
	idx.clear()
	media.clear()
	larga.clear()
	nivel=0

func montar(ciudad:Node3D)->ShaderMaterial:
	material=ShaderMaterial.new()
	material.shader=preload("res://juego3d/mundo/muelle_alba.gdshader")
	material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
	rng.seed=402154
	tarima()
	lote(ciudad,"MuelleDelAlba",ORIGEN)
	escudo()
	lote(ciudad,"PortonDelAlba",ORIGEN+X*8.)
	for lado in [-1,1]:
		var luz:=OmniLight3D.new()
		luz.name="LuzDelMuelle"+str(lado)
		luz.position=ORIGEN+Vector3(-3.5,1.92,lado*4.4)
		luz.light_color=Color("ffad59")
		luz.omni_range=5.5
		luz.omni_attenuation=1.32
		luz.shadow_enabled=false
		luz.distance_fade_enabled=true
		luz.distance_fade_begin=25.
		luz.distance_fade_length=7.
		luz.visible=false
		ciudad._luces_canal.append(luz)
		ciudad.add_child(luz)
		peso=1.
		velero(lado)
		lote(ciudad,"VelaDeMarfil" if lado<0 else "VelaDelAlba",ORIGEN+Z*(lado*DISTANCIA))
	return material

# Aros de hierro forjado y vueltas de cáñamo. Los nudos no requieren texturas extra.
func aro(p:Vector3,eje:Vector3,r:float,grueso:float,tono:Color,tipo:=METAL,pasos:=12)->void:
	var a:=eje.cross(X if absf(eje.x)<.8 else U).normalized()
	var b:=eje.cross(a)
	var q:=p+a*r
	for j in pasos:
		var ang:float=TAU*(j+1)/pasos
		var fin:=p+r*(a*cos(ang)+b*sin(ang))
		perfil(q,fin,grueso,grueso,tono,tipo,5)
		q=fin

func disco(p:Vector3,eje:Vector3,r:float,tono:Color,tipo:int,lados:=10)->void:
	var a:=eje.cross(Z if absf(eje.z)<.8 else U).normalized()
	var b:=eje.cross(a)
	var inicio:=v.size()
	punto(p,eje,tono,tipo)
	for i in lados:
		var m:=TAU*i/lados
		punto(p+(a*cos(m)+b*sin(m))*r,eje,tono,tipo)
	for i in lados:tri(inicio,inicio+i+1,inicio+(i+1)%lados+1)

# Los pesos se interpolan por sección para mantener el cabo unido al casco
# sin mover el bolardo. La curva cuelga más en el centro que en los extremos.
func cabo(a:Vector3,b:Vector3,caida:float,r:float,tono:Color,pasos:int,amarra:=false)->void:
	var base:=v.size()
	var tangente:=(b-a).normalized()
	var lado:=tangente.cross(U if absf(tangente.y)<.96 else Z).normalized()
	for i in pasos+1:
		var t:=float(i)/pasos
		if amarra:peso=t
		var centro:=a.lerp(b,t)-U*(caida*4.*t*(1.-t))
		var normal:=(b-a-U*(caida*4.*(1.-2.*t))).normalized().cross(lado)
		for j in 6:
			var ang:=TAU*j/6.
			var d:=cos(ang)*lado+sin(ang)*normal
			punto(centro+d*r,d,tono,MAROMA,t*a.distance_to(b))
		for j in 6:
			if i==0:continue
			var k:=base+6*i+j
			var l:=base+6*i+(j+1)%6
			tri(k-6,k,l)
			tri(k-6,l,l-6)

func farol(p:Vector3)->void:
	nivel=0
	perfil(p-U*.55,p-U*.32,.131,.146,HIERRO,METAL,8)
	perfil(p-U*.34,p-U*.26,.285,.29,ORO,METAL,8)
	perfil(p-U*.277,p+U*.263,.207,.251,AMBAR,VIDRIO,8)
	perfil(p+U*.249,p+U*.32,.32,.32,ORO,METAL,8)
	perfil(p+U*.32,p+U*.52,.35,.09,ROJO,ROBLE,8)
	perfil(p+U*.51,p+U*.683,.072,.006,ORO,METAL,8)
	nivel=1
	disco(p-U*.335,-U,.28,HIERRO,METAL,8)
	disco(p+U*.251,-U,.315,HIERRO,METAL,8)
	for j in 8:
		var a:=j*PI*.25
		var d:=X*cos(a)+Z*sin(a)
		perfil(p-U*.271+d*.206,p+U*.263+d*.25,.024,.025,HIERRO,METAL,5)
		perfil(p+U*.32+d*.351,p+U*.52+d*.086,.012,.013,ORO,METAL,4)
	nivel=2
	aro(p-U*.105,U,.231,.011,HIERRO)
	aro(p+U*.146,U,.248,.012,HIERRO)

func pilote(p:Vector3,alto:float,lampara:bool)->void:
	nivel=0
	perfil(p-U*1.39,p+U*alto,.213,.186,NOGAL,ROBLE,10)
	for y in [-.19,.097,alto-.142]:
		var q:Vector3=p+U*y
		perfil(q-U*.052,q+U*.052,.218,.218,HIERRO,METAL,10)
	perfil(p+U*(alto-.06),p+U*alto,.22,.217,ORO,METAL,10)
	disco(p+U*alto,U,.217,MADERA,ROBLE)
	nivel=1
	for j in 4:aro(p+U*(alto-.247-j*.052),U,.199,.028,CABO,MAROMA,10)
	if lampara:farol(p+U*1.92)
	nivel=2
	for i in 8:
		var f:=X*cos(i*PI*.25)+Z*sin(i*PI*.25)
		disco(p+f*.218+U*.098,f,.028,ORO,METAL,6)

func tarima()->void:
	# El suelo original termina en X 2151 y la valla de obra llega medio metro más allá.
	# Se mantiene la superficie de paso. La traviesa exterior queda bajo la baranda.
	nivel=0
	liston(Vector3(-3.37,-.067,.19),Vector3(5.99,-.067,.19),9.56,.137,U,SOMBRA)
	for i in 26:
		var x:=-3.37+(i+.5)*.36
		var cortes:=[-4.586,azar(-2.46,-.77),azar(.94,2.91),4.958]
		for j in 3:
			var a:=Vector3(x,.013,cortes[j]+.008)
			var b:=Vector3(x,.013,cortes[j+1]-.008)
			var tono:Color=TABLAS[rng.randi_range(0,4)]
			nivel=0
			liston(a,b,.347,.029,U,tono,CUBIERTA)
			nivel=2
			for e in [a+Z*.079,b-Z*.079]:disco(e+U*.015,U,.022,HIERRO,METAL,6)
			var q:=a.lerp(b,azar(.23,.76))+X*azar(-.11,.11)+U*.0149
			var tam:=azar(.13,.39)
			if rng.randf()<.68:liston(q-Z*tam,q+Z*tam,.009,.001,U,tono.darkened(.25),CUBIERTA)
	for lado in [-1,1]:
		var f:Vector3=Z*lado
		var z:float=4.4*lado
		nivel=0
		var cinta:Vector3=Vector3(-3.48,-.42,(4.935 if lado>0 else -4.565))
		liston(cinta,cinta+X*9.46,1.31,.197,f,SOMBRA)
		for h in 4:
			var a:=cinta+f*.113+U*(.315-h*.249)
			liston(a,a+X*9.44,.231,.129,f,MADERA.darkened(h*.068))
		for j in 7:
			var p:=Vector3(-3.5+8.5*j/6.,0.,z)
			if j==0 or j==2 or j==4 or j==6:
				pilote(p,1.437 if j==0 else 1.136,j==0)
			else:
				nivel=1
				perfil(p+U*1.015,p+U*1.158,.132,.118,ORO,METAL,8)
				disco(p+U*1.158,U,.118,NOGAL,ROBLE,8)
			nivel=0
			var pie:=Vector3(p.x,-.62,cinta.z)+f*.215
			liston(pie-U*.54,pie+U*.64,.212,.153,f,NOGAL)
			if j<6:liston(pie+U*.377,pie+X*1.416-U*.29,.146,.103,f,MADERA)
		nivel=0
		liston(Vector3(-3.5,.976,z),Vector3(5.,.976,z),.136,.142,U,MADERA)
		liston(Vector3(-3.5,1.053,z),Vector3(5.,1.053,z),.104,.017,U,ORO,METAL)
	# Frontal, dos defensas atadas y escala de desembarco sobre el agua.
	nivel=0
	var borde:=Vector3(-3.392,-.57,.19)
	liston(borde-Z*4.79,borde+Z*4.79,1.26,.23,-X,SOMBRA)
	for j in 5:
		var p:=borde-X*.137+U*(.469-.226*j)
		liston(p-Z*4.79,p+Z*4.79,.211,.116,-X,MADERA.darkened(.09*j))
	var puestos:=[-4.4,-1.49,1.49,4.4]
	for i in 3:
		var a:=Vector3(-3.5,.83,puestos[i])
		var b:=Vector3(-3.5,.83,puestos[i+1])
		nivel=0
		cabo(a,b,.26,.044,CABO,12)
		nivel=1
		cabo(a-U*.213,b-U*.213,.19,.027,CABO.darkened(.19),12)
	for lado in [-1,1]:
		var p:=Vector3(-3.5,0.,lado*1.49)
		pilote(p,1.097,false)
		nivel=1
		var q:=p-X*.201-U*.348
		aro(q,X,.178,.036,HIERRO)
		aro(q-U*.187,X,.208,.057,CABO,MAROMA)
		nivel=0
		var rail:=Vector3(-3.721,0.,lado*.382)
		perfil(rail-U*1.26,rail+U*.164,.062,.062,ORO,METAL)
		perfil(rail+U*.164,rail+X*.45+U*.012,.062,.062,ORO,METAL)
	for j in 5:
		var p:=Vector3(-3.72,.025-j*.237,0.)
		liston(p-Z*.39,p+Z*.39,.133,.083,U,MADERA)

# Quilla, pantoque y borda recorren la misma curva. Cada hilada estrecha
# hacia proa y conserva una cara interior para las vistas desde el muelle.
func casco(t:float,h:float,lado:float)->Vector3:
	var proa:=pow(1.-t,4.)
	var popa:=pow(t,6.)
	var manga:=(.025+1.074*pow(maxf(0.,sin(t*PI*.826)),.742))*(.108+.892*sqrt(h))
	var x:=lerpf(-3.56,3.1,t)+(.815*proa-.46*popa)*(1.-h)
	var y:=-1.56+1.368*h+(.723*proa+.388*popa)*(.75+.25*h)
	return Vector3(x,y,lado*manga)

func construir_casco(banda:Color)->void:
	var alturas:=[0.,.14,.29,.44,.59,.74,.88,1.]
	var tintas:=[SOMBRA,NOGAL,NOGAL,MADERA,Color("b96736"),MADERA,banda]
	for lado in [-1,1]:
		var f:Vector3=Z*lado
		for i in 16:
			var a:=i/16.
			var b:=(i+1)/16.
			for j in 7:
				nivel=0
				var q:=casco(a,alturas[j],lado)
				var r:=casco(b,alturas[j],lado)
				var s:=casco(b,alturas[j+1],lado)
				var t:=casco(a,alturas[j+1],lado)
				var tono:Color=tintas[j]
				cara(q,r,s,t,f-U*(.55 if j<3 else .04),tono,COSTADO)
				nivel=1 if j==5 else 2
				if j>=3:perfil(q,r,.016,.016,ORO if j==6 else SOMBRA,METAL if j==6 else ROBLE,5)
				if j>=4:
					nivel=0
					cara(q-f*.057,r-f*.057,s-f*.057,t-f*.057,-f,Color("854429"),ROBLE)
			var p:=casco(a,1.,lado)
			var fin:=casco(b,1.,lado)
			nivel=0
			perfil(p,fin,.092,.092,NOGAL,ROBLE,8)
			nivel=1
			perfil(p+U*.064,fin+U*.064,.042,.042,ORO,METAL)
			if i%2==0:
				nivel=2
				disco(p-U*.078+f*.052,f,.035,ORO,METAL,7)
			if i in [3,6,9,12,14]:
				nivel=1
				liston(casco(a,.42,lado)-f*.109,p-f*.069,.076,.081,f,NOGAL)
	for t in [0.,1.]:
		var f:Vector3=X*(2.*t-1.)
		for j in 7:
			nivel=0
			cara(casco(t,alturas[j],-1.),casco(t,alturas[j],1.),casco(t,alturas[j+1],1.),casco(t,alturas[j+1],-1.),f,tintas[j],COSTADO)
		perfil(casco(t,1.,-1.),casco(t,1.,1.),.092,.092,NOGAL,ROBLE)
	for j in 16:
		var t:=j/16.
		var s:=(j+1)/16.
		cara(casco(t,0.,-1.),casco(t,0.,1.),casco(s,0.,1.),casco(s,0.,-1.),-U,SOMBRA,ROBLE)
		cara(casco(t,.527,-1.),casco(t,.527,1.),casco(s,.527,1.),casco(s,.527,-1.),U,Color("97532e") if j%2 else MADERA,ROBLE)
	for t in [.21,.336,.621,.804,.886]:
		var a:=casco(t,.833,-1.)
		var b:=casco(t,.833,1.)
		liston(a+Z*.048,b-Z*.048,.329,.089,U,Color("ca8a50"),CUBIERTA)
	var punta:=Vector3(-3.552,.54,0.)
	perfil(Vector3(-2.975,-.828,0.),punta+Vector3(-.106,.202,0.),.108,.092,NOGAL,ROBLE,9)
	perfil(punta+Vector3(-.103,.153,0.),punta+Vector3(-.166,.274,0.),.115,.055,ORO,METAL,9)
	var cola:=Vector3(3.17,.19,0)
	liston(cola+Vector3(.209,-1.47,0),cola+U*.05,.421,.092,Z,banda)
	perfil(cola-U*.112,cola+Vector3(-.698,.081,0),.062,.044,NOGAL,ROBLE)
	nivel=1
	for j in 3:
		perfil(cola-U*(.17+j*.37)-X*.18,cola-U*(.17+j*.37)+X*.203,.046,.046,ORO)
	nivel=0

# Paños con volumen incluso al calmarse la brisa. La tela se fija al mástil,
# la verga y la botavara. El foque y el gallardete tienen cortes distintos.
func lona(a:Vector3,b:Vector3,d:Vector3,e:Vector3,tipo:int,tinte:Color)->void:
	var k:=v.size()
	var cols:=18 if tipo==TELA else 12
	var filas:=17 if tipo!=GALLARDETE else 4
	var normal:=(b-a).cross(d-a).normalized()
	nivel=0
	for j in filas+1:
		var w:=j/float(filas)
		for i in cols+1:
			var u:=i/float(cols)
			var bolsillo:=sin(u*PI)*sin(w*PI)
			var fuerza:=bolsillo*minf(1.,(1.-w)*2.4) if tipo==FOQUE else bolsillo
			var p:=a.lerp(b,u).lerp(d.lerp(e,u),w)
			if tipo==GALLARDETE:
				p.x-=.22*pow(u,4.)*sin(w*PI)
				p.z+=u*.097*sin(7.8*u+w)
				fuerza=u
			else:
				p+=normal*fuerza*((.311 if tipo==TELA else .187)+.022*cos(18.85*u))
			var curva:=normal+.36*(u-.5)*X+.37*(w-.5)*U
			var tono:=tinte.lightened(.064*w).darkened(.071*(1.-bolsillo))
			punto(p,curva.normalized(),tono,tipo,fuerza)
			datos[datos.size()-1]=Vector2(u,w)
			if i==0 or j==0:continue
			var fin:=k+j*(cols+1)+i
			tri(fin-cols-2,fin-cols-1,fin)
			tri(fin-cols-2,fin,fin-1)

func velero(lado:int)->void:
	var f:Vector3=-Z*lado
	var banda:=MARINO if lado<0 else VINO
	construir_casco(banda)
	var palo:=Vector3(-.527,0.,0.)
	var tope:=palo+U*4.817
	nivel=0
	perfil(palo-U*.976,tope,.102,.054,NOGAL,ROBLE,10)
	perfil(tope-U*.057,tope+U*.147,.106,.016,ORO,METAL,8)
	var botavara:=(X*.883+f*.469).normalized()
	var a:=palo+U*.452
	var b:=a+botavara*3.188+U*.26
	var d:=palo+U*3.934
	var e:=d+botavara*1.574+U*.341
	perfil(a-X*.13,b+botavara*.239,.072,.053,MADERA,ROBLE,8)
	perfil(d-X*.124,e+botavara*.147,.057,.044,NOGAL,ROBLE,8)
	lona(a,b,d,e,TELA,LINO if lado<0 else Color("ca3340"))
	var pie:=Vector3(-3.483,.522,0.)
	var alto:=palo+U*4.356
	cabo(pie,alto,.023,.019,CABO,9)
	lona(pie+X*.069,palo-X*.217+U*.574,alto-X*.067-U*.154,alto-X*.054-U*.174,FOQUE,Color("fff2d4") if lado<0 else Color("ffce7e"))
	var gallo:=tope-U*.451
	lona(gallo,gallo+X*1.38+U*.069,gallo+U*.398,gallo+X*1.38+U*.346,GALLARDETE,ROJO if lado<0 else ORO)
	cabo(e,alto,.014,.016,CABO,6)
	cabo(b,Vector3(2.64,.005,0.),.125,.019,CABO,8)
	cabo(d,casco(.763,1.,lado),.065,.021,CABO,12)
	for s in [-1,1]:
		nivel=1
		cabo(palo+U*3.36,casco(.347,1.,s),.041,.014,CABO,10)
		for t in [.218,.792]:
			var q:=casco(t,1.,s)
			perfil(q-U*.05,q+U*.221,.054,.054,ORO)
			disco(q+U*.22,U,.054,ORO,METAL)
			perfil(q+U*.151-X*.088,q+U*.151+X*.088,.031,.031,HIERRO)
	nivel=2
	for y in [.312,.384,.455,3.867,3.944,4.578]:
		aro(palo+U*y,U,.102 if y<1. else .07,.023,CABO,MAROMA,8)
	for j in 4:
		aro(Vector3(1.352,-.344,0),U,.123+.034*j,.021,CABO,MAROMA,12)
	# Dos amarras por velero. La punta en tierra comparte posición con el pilote.
	nivel=0
	for par in [[.218,-3.5,1.004],[.792,2.166667,.78]]:
		var pie_puerto:=Vector3(par[1],par[2],-lado*(DISTANCIA-4.4))
		var anilla:=casco(par[0],1.,-lado)+U*.103
		cabo(pie_puerto,anilla,.497,.035,CABO,14,true)

# Placa de latón en relieve. Las cuatro almohadillas no son calcos planos.
const BLASON:=12
const PENDON:=13
func almohadilla(p:Vector3,a:float,b:float,giro:float,central:bool)->void:
	var k:=v.size()
	var pasos:=32 if central else 16
	punto(p-X*.117,-X,Color("ffdf83"),BLASON)
	for j in pasos:
		var ang:=TAU*j/pasos
		var u:=cos(ang)
		var w:=sin(ang)
		var q:=Vector3(0,w*b,u*a)
		if central:
			q.z*=1.-.27*w
			if w<0.:q.y+=.158*exp(-u*u*12.)*(-w)
		q=q.rotated(X,giro)
		punto(p+q*.81-X*.097,(-X+q.normalized()*.42).normalized(),AMBAR,BLASON)
		punto(p+q+X*.005,(-X*.52+q.normalized()).normalized(),ORO,BLASON)
	for j in pasos:
		var m:=k+1+2*j
		var l:=k+1+2*((j+1)%pasos)
		tri(k,m,l)
		tri(m,m+1,l)
		tri(l,m+1,l+1)

func pendon(lado:int)->void:
	var centro:=Vector3(-2.032,5.42,4.1*lado)
	nivel=0
	perfil(centro-Z*1.19,centro+Z*1.19,.072,.072,ORO,METAL,8)
	for s in [-1,1]:
		perfil(centro+Z*(1.096*s),centro+Z*(1.262*s),.131,.044,ORO,METAL,8)
		perfil(centro+Z*(s*.867),centro+Z*(s*.867)+X*.44,.053,.053,HIERRO)
	var inicio:=v.size()
	for j in 19:
		var t:=j/18.
		for i in 15:
			var u:=i/14.
			var onda:=.052*sin(u*19.+t*.96)+.037*sin(u*12.5-t)
			var q:=centro+Z*((u-.5)*1.866)+X*onda-U*t*(4.062+.74*(1.-absf(u*2.-1.)))
			punto(q,(-X+Z*cos(u*19.+t*.96)*.37).normalized(),Color("b32536").lightened(.23*(.5+.5*sin(u*19.+t*.96))),PENDON,t)
			datos[datos.size()-1]=Vector2(u,t)
			if i>0 and j>0:
				var m:=inicio+j*15+i
				tri(m-16,m-15,m)
				tri(m-16,m,m-1)
	var poste:=Vector3(-2.55,4.16,lado*4.1)
	nivel=1
	perfil(poste+U*.435,poste+U*.435+X*1.07,.056,.056,HIERRO)
	for s in [-1,1]:
		perfil(poste+U*.31+Z*(.21*s),poste-U*.31+Z*(.21*s),.029,.029,HIERRO)
	perfil(poste+U*.331,poste+U*.471,.316,.08,ORO,METAL,8)
	perfil(poste-U*.33,poste-U*.533,.27,.05,ORO,METAL,8)
	nivel=2
	aro(poste-U*.31,U,.281,.018,ORO)
	aro(poste+U*.31,U,.281,.018,ORO)

func escudo()->void:
	var p:=Vector3(-2.17,5.45,0)
	nivel=0
	perfil(p+X*.62,p,1.23,1.321,HIERRO,METAL,40)
	disco(p,-X,1.321,VINO,ROBLE,40)
	disco(p-X*.018,-X,1.019,ROJO,ROBLE,40)
	aro(p,-X,1.246,.069,ORO,METAL,40)
	aro(p-X*.036,-X,.976,.041,ORO,METAL,36)
	almohadilla(p-X*.03-U*.272,.488,.326,0.,true)
	for s in [-1,1]:
		almohadilla(p-X*.03+Z*(s*.217)+U*.41,.163,.25,-s*.185,false)
		almohadilla(p-X*.03+Z*(s*.601)+U*.183,.157,.226,-s*.48,false)
		var inicio:Vector3=p+X*.371+Z*(s*.965)
		for j in 3:
			var q:Vector3=inicio+U*(.121-j*.201)
			var w:Vector3=q+Z*s*(1.324-j*.151)+U*.225
			liston(q,w,.122,.084,-X,ORO,METAL)
			nivel=1
			disco(w-X*.044,-X,.086,AMBAR,METAL,8)
			nivel=0
	for i in 24:
		var r:=i*TAU/24.
		var d:=Z*cos(r)+U*sin(r)
		var t:=U*cos(r)-Z*sin(r)
		nivel=1
		var k:=v.size()
		punto(p-X*.028+d*1.026,-X,AMBAR,BLASON)
		punto(p-X*.028+d*1.194+t*.096,-X,ORO,BLASON)
		punto(p-X*.028+d*1.194-t*.096,-X,ORO,BLASON)
		tri(k,k+1,k+2)
		nivel=2
		disco(p-X*.078+d*1.242,-X,.035,HIERRO,METAL,6)
	for lado in [-1,1]:
		pendon(lado)
