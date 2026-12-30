extends "res://juego3d/mundo/humedal.gd"
## El prado occidental y la base del foso tienen un perfil distinto.
## Los recortes se limitan a la vegetación de tierra firme. Las orillas
## sumergidas se apoyan sobre la cara del foso y no cambian sus barreras.
const AREA:=Rect2i(2112,312,87,153)
const POZAS:=Rect2i(2142,342,30,96)
const Vertiente:=preload("res://juego3d/mundo/vertiente.gd")
static var piel:ShaderMaterial
var cortinas:=[]
var guias:=[]

static func prados(zona:String,cubos:Dictionary,losas:Dictionary)->Dictionary:
	var salida:={}
	var lotes:=[]
	for conjunto in [cubos,losas]:
		var recorte:={}
		for t in conjunto:
			if AREA.intersects(Rect2i(t*24,Vector2i(24,24))):recorte[t]=conjunto[t]
		lotes.append(recorte)
	var pasto:Dictionary={} if zona=="p_cienaga" else seleccionar(zona,lotes[0],lotes[1])
	for q in pasto:
		if q.x<2142 or not AREA.has_point(q) or pasto[q].w!=3:continue
		salida[q]=Vector4i(0,pasto[q].y,7,3)
	# Los dos carriles de tierra del camino de los pinos se reconocen por
	# la tapa ocre. Mantener las piezas grises, el puente y el foso.
	for grupo in lotes:
		for lote in grupo.values():
			for fila in lote:
				if fila[3]!=3 or fila[2]<366 or fila[2]>=378 or fila[0]<2112 or fila[0]>=2166:continue
				var codigo:=int(fila[-1])
				if codigo&3:continue
				var r:=(codigo>>18)&255
				var g:=(codigo>>10)&255
				var b:=(codigo>>2)&255
				if r<187 or r>207 or g<151 or g>169 or b<101 or b>114:continue
				var h:=int(fila[1])+(3 if fila.size()==8 else int(fila[4]))
				salida[Vector2i(fila[0],fila[2])]=Vector4i(0,h,7,4)
	return salida

func construir(m,padre:Node3D,rect:Rect2i)->void:
	mundo=m
	mapa=m._barrancas
	var zona:=rect.intersection(AREA)
	for z in range(zona.position.y,zona.end.y,3):
		for x in range(zona.position.x,zona.end.x,3):
			var q:=Vector2i(x,z)
			if mapa.has(q):
				cimientos[q]=idx.size()
				celda(q,mapa[q])
				var tronco=m._arboles.get(q+Vector2i.ONE)
				if tronco!=null and tronco.y==mapa[q].y:
					cercanos.append(q)
				ribete(q,mapa[q])
			if POZAS.has_point(q):mineral(q)
	Vertiente.new().arrojar(padre,rect)
	if idx.is_empty():return
	for q in cercanos:
		arraigar(q,mapa[q],Vector3i(q.x*4/3+2,mapa[q].y,q.y*4/3+2))
	var roca:=idx.size()
	for grupo in matas:
		if grupo[0].y>3.18:corona(grupo[0],grupo[1],grupo[2])
	for guia in guias:
		if guia[0].y>3.12:abanico(guia[0],guia[1],guia[2])
	var brotes:=idx.size()
	for tira in cortinas:colgante(tira[0],tira[1],minf(tira[2],tira[0].y-3.06))
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=col
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=uv2
	a[Mesh.ARRAY_INDEX]=idx
	var geo:=ArrayMesh.new()
	var niveles:={}
	if brotes<idx.size():niveles[.034]=idx.slice(0,brotes)
	if roca<brotes:niveles[.068]=idx.slice(0,roca)
	geo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],niveles)
	if piel==null:
		piel=ShaderMaterial.new()
		piel.shader=preload("res://juego3d/mundo/barranca.gdshader")
		piel.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(piel)
	var obj:=MeshInstance3D.new()
	obj.name="Barranca"
	obj.extra_cull_margin=.31
	obj.mesh=geo
	obj.material_override=piel
	padre.add_child(obj)

# Los escalones de tránsito conservan sus esquinas de apoyo.
func detalle(inicio:Vector3i,eje:Vector3i,fuera:Vector3i,alto:int,_h:Vector4i,_bajo:=false)->void:
	dados.seed=hash([inicio,fuera,3389])
	var k:=inicio+eje*dados.randi_range(1,3)
	var f:=Vector3(fuera)
	var pie:=v[vertice(k-Vector3i.UP*alto)]
	if pie.y<3.1:return
	var cima:=v[vertice(k)]
	if dados.randf()<.64:matas.append([cima-UP*.053,f,dados.randf_range(.64,1.07)])
	if dados.randf()<.48:
		var s:=minf(.95,alto*.31)
		bloque(pie-f*.13-UP*(s*.27),Basis(Vector3(eje),UP,f),Vector3(1.28,.91,.64)*s,false)
	if alto>3 and dados.randf()<.41:cortinas.append([cima-UP*.022,f,dados.randf_range(.56,1.92)])

# Acantilados que se asoman a una superficie de agua baja. Se modela
# desde el terreno alto para que el espolón pertenezca a un solo sector.
func mineral(q:Vector2i)->void:
	var foso=mundo._losa_en.get(q)
	var canal:bool=foso!=null and foso[2]==1 and foso[0]+foso[1]==14
	if not mapa.has(q) and not canal:return
	var y:=14. if canal else float(mapa[q].y)
	for l in LADOS:
		var agua:Vector2i=q+l*3
		if mundo._ocupado.get(Vector4i(agua.x,0,agua.y,3),-1)!=1:continue
		var f:=Vector3(l.x,0.,l.y)
		var eje:=UP.cross(f)
		var o:=Vector3(q.x+1.5,3.,q.y+1.5)+f*1.5
		var h:=y-o.y
		var vierte:=canal and f==Vector3.LEFT and ((q.x==2148 and q.y>=405 and q.y<417) or (q.x==2157 and q.y>=384 and q.y<390))
		dados.seed=hash([q,l,3977])
		# El zócalo entra en la pared y queda bajo el agua por ambos extremos.
		if canal:frente_roca(o,f,h,vierte)
		if vierte:continue
		# Las capas alternan ancho, orientación y vuelo. Cada una se empotra
		# en las anteriores, con una base más pesada en el agua.
		var fondo:=dados.randf_range(1.27,2.31)
		var alto:=h*dados.randf_range(.41,.84)
		laja_de_rio(o-f*.06,eje,f,Vector3(dados.randf_range(1.43,2.09),alto,fondo))
		for j in 2:
			var base:=o+eje*dados.randf_range(-1.05,1.05)+f*dados.randf_range(.58,1.57)
			laja_de_rio(base,eje,f,Vector3(dados.randf_range(.58,1.39),dados.randf_range(.53,2.48),dados.randf_range(.53,1.18)))
		for j in 3:
			var u:=.31+.24*j+dados.randf_range(-.052,.065)
			var p:=o+UP*h*u+eje*dados.randf_range(-.77,.77)
			var altura:=minf(h*(1.-u)-.22,dados.randf_range(1.06,3.25))
			laja_de_rio(p-f*.08,eje,f,Vector3(dados.randf_range(1.35,2.16),altura,dados.randf_range(.65,1.65)))
		if not canal:
			var pos:=o+UP*(h-.064)-f*.166
			matas.append([pos,f,1.28])
			cortinas.append([pos+f*.15,f,dados.randf_range(1.44,3.22)])
	# El relieve de las dos divisorias rompe el frente continuo del vertido.
	if q==Vector2i(2148,405):
		for r in [[405.27,1.14,14.74,1.42],[408.47,.43,14.26,.66],[414.13,1.06,14.85,1.26],[416.77,.94,14.56,1.57]]:
			laja_de_rio(Vector3(2148.17,3.,r[0]),Vector3.BACK,Vector3.LEFT,Vector3(r[1],r[2]-3.,r[3]))
	# Bajíos a los lados de la poza, lejos del arranque de los chorros.
		for r in [[2142.37,403.97,1.41,.676,.901],[2142.11,404.96,.857,.33,.65],[2140.88,403.19,.72,.426,.93],[2144.23,404.93,.71,.38,.63],[2144.97,416.84,.79,.6,1.01],[2143.7,418.72,1.35,1.34,1.29],[2143.3,417.73,.65,.47,.9],[2140.28,425.73,.74,.57,1.1]]:
			laja_de_rio(Vector3(r[0],2.89,r[1]),Vector3.BACK,Vector3.LEFT,Vector3(r[2],r[3],r[4]))
	if q==Vector2i(2157,384):
		for z in [384.33,388.73]:laja_de_rio(Vector3(2157.14,3.,z),Vector3.BACK,Vector3.LEFT,Vector3(1.5,11.53,1.21))

func frente_roca(o:Vector3,f:Vector3,h:float,vierte:bool)->void:
	var eje:=UP.cross(f)
	var radio:=.26 if vierte else 1.06
	var cresta:=.013 if vierte else dados.randf_range(.37,.81)
	for j in 14:
		var u:=j/13.
		for i in 9:
			var t:=i/8.
			var avance:=radio*dados.randf_range(.58,1.32)*(1.-.84*u*u)
			var y:=lerpf(-.29,h+cresta,u)
			var q:=o+eje*(t-.5)*3.64+UP*y+f*(avance if i>0 and i<8 else -.18)
			if j==13:q-=f*.45
			var k:=punto(q,f+UP*(.08+.94*pow(u,7.)),u,.79+.21*u,7,10.,Color("565e63"))
			if i>0 and j>0:cara(k-10,k-9,k-1,k)

# Lajas achatadas con estrías inclinadas, base irregular y planos de fractura.
func laja_de_rio(o:Vector3,eje:Vector3,f:Vector3,tam:Vector3)->void:
	var pasos:=10
	var h:=tam.y
	var base:=v.size()
	var ang:=dados.randf_range(-.31,.31)
	var sesgo:=dados.randf_range(-.25,.23)
	var tono:=Color("5d5152").lerp(Color("697682"),dados.randf())
	var altura:=[-.54,-.21,.29,.66,.81,.964,1.]
	var ancho:=[.68,1.06,1.,.932,1.01,.831,.52]
	var puntos:=[]
	for i in pasos:
		var a:=i*TAU/pasos+ang
		var x:=cos(a)
		var z:=sin(a)
		puntos.append(Vector2(signf(x)*pow(absf(x),.72),signf(z)*pow(absf(z),.71))*dados.randf_range(.886,1.083))
	for j in altura.size():
		var t:float=altura[j]
		for i in pasos:
			var d:Vector2=puntos[i]*float(ancho[j])*dados.randf_range(.952,1.042)
			var p:=o+eje*((d.x+sesgo*t)*tam.x)+f*(tam.z*(d.y+.106*t))
			var rotura:=minf(.37,h*.155)*(.75*d.x-.63*d.y+dados.randf_range(-.26,.22))
			p.y+=t*h+rotura
			var nor:=eje*d.x*tam.z+f*d.y*tam.x+UP*float([-.92,-.22,.21,.08,.06,.98,2.8][j])
			punto(p,nor,t,.65+.35*smoothstep(-.22,.96,t),7,10.,tono)
		for i in pasos:
			var a:=base+j*pasos+i
			var b:=base+j*pasos+(i+1)%pasos
			if j>0:cara(a-pasos,b-pasos,a,b)
	var centro:=punto(o+UP*h+f*tam.z*.063,UP,1.,1.,7,10.,tono)
	var fondo:=punto(o-UP*h*.55,-UP,-.54,.59,7,10.,tono)
	for j in pasos:
		var a:=base+j
		var b:=base+(j+1)%pasos
		idx.append_array(PackedInt32Array([a,fondo,b,a+60,b+60,centro]))
	var borde_alto:=v[base+52].lerp(v[base+53],.53)
	if tam.x>1.15 and dados.randf()<.81:
		var a:=v[base+51]
		matas.append([a,f,1.26])
		if tam.y>1.85 and a.y>3.61:cortinas.append([a,f,dados.randf_range(.94,2.45)])
	if dados.randf()<.88:guias.append([borde_alto,f,dados.randf_range(.63,1.31)])
	if h>1.8 and dados.randf()<.82 and borde_alto.y>3.61:
		cortinas.append([borde_alto,f,dados.randf_range(1.15,3.17)])

# Hojas plegadas. El nervio central conserva el nacimiento en la guía.
func foliolo(p:Vector3,d:Vector3,nor:Vector3,w:float,tono:Color,a:float,b:float)->void:
	var lado:=d.cross(nor).normalized()
	if lado.is_zero_approx():return
	var n0:=lado.cross(d).normalized()
	var medio:=p+d*.41
	var k:=punto(p,n0,a,.75,7,12.,tono.darkened(.18))
	punto(medio-lado*w,n0-lado*.53,lerpf(a,b,.41),.96,7,12.,tono)
	punto(medio+n0*(w*.54),n0,lerpf(a,b,.41),1.,7,12.,tono.lightened(.19))
	punto(medio+lado*w,n0+lado*.53,lerpf(a,b,.41),.92,7,12.,tono)
	punto(p+d,n0,b,1.,7,12.,tono.lightened(.094))
	idx.append_array(PackedInt32Array([k,k+1,k+2,k,k+2,k+3,k+1,k+4,k+2,k+2,k+4,k+3]))

func tallo(p:Vector3,q:Vector3,lat:Vector3,a:float,b:float)->void:
	var k:=punto(p-lat,UP,a,.64,7,12.,Color("384e24"))
	punto(p+lat,UP,a,.69,7,12.,Color("62783e"))
	punto(q-lat,UP,b,.83,7,12.,Color("64813d"))
	punto(q+lat,UP,b,.95,7,12.,Color("778947"))
	cara(k,k+1,k+2,k+3)

func abanico(p:Vector3,f:Vector3,tam:float)->void:
	dados.seed=hash(p)
	var centro:=p-UP*.044
	var eje:=UP.cross(f)
	var ramas:=4 if tam<1. else 5
	for j in ramas:
		var dir:=(f*dados.randf_range(.53,1.44)+eje*(float(j)/(ramas-1)-.5)*4.1).normalized()
		var lado:=UP.cross(dir)
		var l:=tam*dados.randf_range(.48,1.06)
		var alto:=dados.randf_range(1.02,1.92)
		var q:=centro
		var tono:=Color("327143").lerp(Color("86b442"),dados.randf())
		var pares:=5 if tam<1. else 6
		for k in range(1,pares+1):
			var u:=float(k)/pares
			var a:=centro+l*(dir*u+UP*(alto*u-1.06*u*u))
			tallo(q,a,lado*.011*l,u-1./pares,u)
			q=a
			var r:=l*(.054+.19*sin(PI*u)*(.97-.32*u))
			var brote:=tono.lerp(Color("cfdf74"),.38*u)
			for signo in [-1,1]:
				var dst:=r*(lado*float(signo)+dir*.53+UP*(.33-u*.82))
				foliolo(a,dst,UP+dir*(.54+u*.5),r*.306,brote,u,minf(u+.18,1.))

func colgante(p:Vector3,f:Vector3,largo:float)->void:
	dados.seed=hash(p)
	var lado:=UP.cross(f)
	for j in (2 if largo<1.92 else 3):
		var l:=largo*dados.randf_range(.42,1.)
		var fase:=dados.randf()*TAU
		var q:=p-f*.05
		var pasos:=maxi(2,ceili(l/.173))
		var verde:=Color("397147").lerp(Color("9fb635"),dados.randf())
		for k in range(1,pasos+1):
			var u:=float(k)/pasos
			var t:=l*u
			var a:=p+f*(.31*sin(PI*minf(.5,t*.65))+.095*t)+lado*((j-1)*.32*smoothstep(0.,.55,t)+.122*sin(t*3.2+fase))-UP*t
			tallo(q,a,lado*.014,(k-1.)/pasos,u)
			q=a
			var r:=dados.randf_range(.144,.25)*(1.-.42*u)
			for signo in [-1,1]:
				var d:Vector3=(lado*float(signo)*.89-UP*dados.randf_range(.51,1.4)+f*.46)*r
				foliolo(a,d,f+UP*.56,r*.54,verde.darkened(.25*u),u,minf(1.,u+.061))
			if j==1 and k%4==1:
				var centro:=a+f*.028
				for i in 5:
					var ang:=TAU*i/5.+fase
					foliolo(centro,(UP*sin(ang)+lado*cos(ang)+f*.48)*.093,f,.037,Color("ffe5ac"),u,u)
				foliolo(a,f*.106+UP*.027,UP,.037,Color("f5b13b"),u,u)

# Aceras de tierra, pequeñas lajas incrustadas en los contrapasos y matas
# que nacen a ambos lados del sendero sin cubrir el centro transitable.
func ribete(q:Vector2i,h:Vector4i)->void:
	var centro:=Vector3i(q.x*4/3+2,h.y,q.y*4/3+2)
	for d in LADOS:
		var vecino_h:=vecino(q+d*3)
		var desnivel:=h.y-vecino_h.y
		if desnivel!=1:continue
		var f:=Vector3(d.x,0.,d.y)
		var eje:=UP.cross(f)
		var inicio:=centro+Vector3i(f)*2
		dados.seed=hash([q,d,673])
		if h.w==4:
			var t:=-1.49
			while t<1.46:
				var ancho:=dados.randf_range(.79,1.36)
				if t+ancho>.93:ancho=1.49-t
				var p:=Vector3(q.x+1.5,h.y-1.,q.y+1.5)+f*1.461+eje*(t+.5*ancho)
				var prof:=dados.randf_range(.136,.201)
				var altura:=dados.randf_range(.314,.534)
				laja_senda(p,eje,f,ancho*.558,prof,altura)
				laja_senda(p+UP*(altura-.031)+eje*.038,eje,f,ancho*.54,prof*.96,.941-altura)
				t+=ancho
		elif dados.randf()<.41:
			var p:=v[vertice(inicio+Vector3i(eje)*dados.randi_range(-1,1))]
			matas.append([p-UP*.052,f,dados.randf_range(.64,1.02)])
	if h.w!=4:return
	var borde_norte:=vecino(q+Vector2i.UP*3).w!=4
	var borde_sur:=vecino(q+Vector2i.DOWN*3).w!=4
	if not borde_norte and not borde_sur:return
	var f:=Vector3.FORWARD if borde_norte else Vector3.BACK
	var a:=v[vertice(centro+Vector3i(f)*2)]
	matas.append([a-UP*.041,f,dados.randf_range(.73,1.15)])
	if dados.randf()<.61:
		var b:=v[vertice(centro+Vector3i(f)*2+Vector3i.RIGHT)]
		guias.append([b-UP*.021,f,.61])

func laja_senda(o:Vector3,eje:Vector3,f:Vector3,r:float,d:float,h:float)->void:
	var tono:=Color("978573").lerp(Color("928b80"),dados.randf())
	var perfiles:=[-.056,.118,.55,.87,1.]
	var sesgo:=dados.randf_range(-.038,.038)
	for j in 5:
		var t:float=perfiles[j]
		for i in 6:
			var u:float=[-1.,-.83,-.34,.36,.8,1.][i]
			var fondo:=float([-.13,.68,1.,.94,.75,-.074][i])*d
			fondo*=float([.91,1.,.86,.71,-.22][j])
			var p:=o+eje*r*u+f*fondo+UP*(h*t+sesgo*u)
			var k:=punto(p,f+eje*u*.61+UP*pow(maxf(t,0.),5.)*2.,t*.51,.83+.17*t,7,9.,tono)
			if i>0 and j>0:cara(k-7,k-6,k-1,k)
