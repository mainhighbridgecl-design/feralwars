extends "res://juego3d/mundo/relieve.gd"
## Cubierta visual húmeda. Las alturas de juego y los muros se generan en mundo_zonas.
const PULGA:=Rect2i(324,387,324,261)
const GARRAPATA:=Rect2i(1926,234,216,216)
static var barro:ShaderMaterial
var cercanos:=[]
var matas:=[]
var cimientos:={}

static func propia(m,p:Vector3)->bool:
	var c:=Vector2i(floori(p.x/3.),floori(p.z/3.))*3
	var h:Vector4i=m._relieve.get(c,VACIO)
	return h.z>=5 and absf(h.y-p.y)<.01

static func seleccionar(zona:String,cubos:Dictionary,losas:Dictionary)->Dictionary:
	var resultado:={}
	var techo:={}
	var agua:={}
	for conjunto in [cubos,losas]:
		for lote in conjunto.values():
			for fila in lote:
				if fila[3]!=3:continue
				var clave:=Vector2i(fila[0],fila[2])
				var banderas:=int(fila[-1])
				if (banderas&3)!=0:
					agua[clave]=true
					continue
				var y:=int(fila[1])+(3 if fila.size()==8 else int(fila[4]))
				techo[clave]=maxi(y,techo.get(clave,0))
				if banderas==0:continue
				var r:=(banderas>>18)&255
				var g:=(banderas>>10)&255
				var b:=(banderas>>2)&255
				var clase:=3
				if not (g>r*1.04 and g>b*1.08):
					# Mantener la arena, madera, nieve, senderos y obras de mampostería.
					if r>=140 and r<=170 and absi(r-g)<6 and absi(b-g)<9 and fila[-4]==132:
						clase=5
					elif zona=="p_cienaga" and r>=80 and r<116 and g<94 and absi(g-b)<13 and absi(int(fila[-4])-int(fila[-3]))<=5:
						# Arcilla oscura sobre la pared de pizarra de Garrapata.
						clase=4
					else:continue
				resultado[clave]=Vector4i(0,y,5 if zona=="pantano" else 6,clase)
	for c in resultado.keys():
		if agua.has(c) or techo[c]!=resultado[c].y:resultado.erase(c)
	return resultado

func modelar(m,padre:Node3D,rect:Rect2i,grupos:Array,restos:Array)->void:
	mundo=m
	mapa=m._relieve
	for z in range(rect.position.y,rect.end.y,3):
		for x in range(rect.position.x,rect.end.x,3):
			var q:=Vector2i(x,z)
			if not mapa.has(q):continue
			var h:Vector4i=mapa[q]
			if h.z<5:continue
			var primero:=idx.size()
			celda(q,h)
			cimientos[q]=primero
			var centro:=Vector3i(x*4/3+2,h.y,z*4/3+2)
			var tronco=m._arboles.get(q+Vector2i.ONE)
			if tronco!=null and tronco.y==h.y:cercanos.append([q,h,centro])
	if idx.is_empty():return
	for item in grupos:
		var p:Vector3=item[1]
		if not propia(m,p):continue
		var q:=Vector2i(floori(p.x/3.),floori(p.z/3.))*3
		var inicio:int=cimientos[q]
		for i in range(inicio,inicio+96):
			var k:=idx[i]
			if absf(v[k].x-q.x-1.5)>1.28 or absf(v[k].z-q.y-1.5)>1.28:continue
			var d:=Vector2(v[k].x-p.x,v[k].z-p.z).length_squared()
			uv[k].y=minf(uv[k].y,.61+.39*smoothstep(.08,1.7*item[2]*item[2],d))
		if item[0]==1:
			dados.seed=hash(q)
			var base:=Basis(UP,float(item[3]))
			var tam:=float(item[2])
			var suelo:=altura(q,p)
			bloque(suelo,base,Vector3(.844,1.26,.669)*tam,true)
			var adyacente:=suelo+base*Vector3(.75,0.,.23)*tam
			bloque(altura(q,adyacente),base.rotated(UP,.46),Vector3(.452,.421,.393)*tam,false)
	for objeto in cercanos:
		arraigar(objeto[0],objeto[1],objeto[2])
	var macizos:=idx.size()
	for pieza in restos:
		var tr:Transform3D=pieza[0]
		var q:=Vector2i(floori(tr.origin.x/3.),floori(tr.origin.z/3.))*3
		if not cimientos.has(q):continue
		dados.seed=hash(q)
		if pieza[1]==2:
			hoja_caida(q,tr,pieza[2])
		elif pieza[1]==1:
			caido(q,tr)
		else:
			setas(q,tr)
	var lecho:=idx.size()
	for grupo in matas:
		corona(grupo[0],grupo[1],grupo[2])
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=col
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=uv2
	a[Mesh.ARRAY_INDEX]=idx
	var geo:=ArrayMesh.new()
	# Conservar siempre paredes, raíces y rocas. Retirar los brotes al
	# alejar la cámara y después el mantillo de detalle.
	var niveles:={}
	if lecho<idx.size():niveles[.037]=idx.slice(0,lecho)
	if macizos<lecho:niveles[.071]=idx.slice(0,macizos)
	geo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],niveles)
	if barro==null:
		barro=ShaderMaterial.new()
		barro.shader=preload("res://juego3d/mundo/humedal.gdshader")
		barro.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(barro)
	var obj:=MeshInstance3D.new()
	obj.name="RiberaViva"
	obj.extra_cull_margin=.13
	obj.mesh=geo
	obj.material_override=barro
	padre.add_child(obj)

func altura(q:Vector2i,p:Vector3)->Vector3:
	var inicio:int=cimientos[q]
	for paso in [0.,.16,.36,.59]:
		var centro:=Vector3(q.x+1.5,mapa[q].y,q.y+1.5)
		var origen:=p.lerp(centro,paso)+UP*1.4
		for i in range(inicio,inicio+96,3):
			var hit=Geometry3D.ray_intersects_triangle(origen,-UP,v[idx[i]],v[idx[i+1]],v[idx[i+2]])
			if hit!=null:return hit
	return p

# El estrato se redondea de forma asimétrica. El faldón penetra el lecho.
func bloque(p:Vector3,base:Basis,tam:Vector3,principal:bool)->void:
	var antes:=v.size()
	var contorno:=[.73,1.05,.94,.87,.52,.22]
	var niveles:=[-.36,.05,.53,.83,.97,1.]
	var sesgo:=dados.randf_range(-.27,.27)
	var fase:=dados.randf_range(.06,.43)
	var tinta:=Color("768177").lerp(Color("495469"),dados.randf())
	var pasos:=11 if principal else 8
	var pol:=PackedFloat32Array()
	for j in pasos:pol.append(dados.randf_range(.9,1.11))
	for i in niveles.size():
		var t:float=niveles[i]
		for j in pasos:
			var a:=TAU*j/pasos+fase
			var circ:=Vector3(cos(a),0.,sin(a))
			var dir:=circ*float(contorno[i])*pol[j]*dados.randf_range(.933,1.055)
			dir.y=t+.126*dir.x-.09*dir.z+dados.randf_range(-.036,.036)
			dir.x+=sesgo*t
			var normal:Vector3=base*(circ+UP*[-.35,.0,.43,.68,1.76,3.7][i])
			var pt:=p+base*(dir*tam)
			punto(pt,normal,t,.66+.34*smoothstep(.0,.38,t),7,10.,tinta)
			if principal and i==4 and j%3==0:
				matas.append([pt-UP*.034,base*circ,.49])
		if i==0:continue
		for j in pasos:
			var a:=antes+(i-1)*pasos+j
			var b:=antes+(i-1)*pasos+(j+1)%pasos
			cara(a,b,a+pasos,b+pasos)
	var cima:=punto(p+base*Vector3(sesgo*tam.x,tam.y*1.018,0.),UP,1.,1.,7,10.,tinta)
	var fondo:=punto(p-UP*.33*tam.y,-UP,-.2,.55,7,10.,tinta)
	for j in pasos:
		var a:=antes+j
		var b:=antes+(j+1)%pasos
		idx.append_array(PackedInt32Array([a,fondo,b,a+pasos*5,b+pasos*5,cima]))

func detalle(inicio:Vector3i,eje:Vector3i,fuera:Vector3i,alto:int,_h:Vector4i,_bajo:=false)->void:
	dados.seed=hash(Vector4i(inicio.x,inicio.y,inicio.z,fuera.x*7+fuera.z))
	var costado:=Vector3(eje)
	var frente:=Vector3(fuera)
	var clave:=inicio+eje*dados.randi_range(1,3)
	if dados.randf()<.58:matas.append([v[vertice(clave)]-UP*.033,frente,dados.randf_range(.68,1.17)])
	if alto<2 or dados.randf()>(.24 if alto<3 else .53):return
	# Cantos semienterrados al pie del talud, sin invadir el centro vecino.
	var pie:=v[vertice(clave-Vector3i.UP*alto)]
	if pie.y<3.1:return
	var radio:=clampf(alto*dados.randf_range(.26,.59),.51,1.09)
	var base:=Basis(costado,UP,frente)
	bloque(pie-frente*.109-UP*(radio*.365),base,Vector3(1.24,.88,.75)*radio,false)
	if dados.randf()<.89:
		bloque(pie+costado*.64*radio+frente*.205-UP*.242,base,Vector3(.74,.56,.69)*radio,false)
	if dados.randf()<.69:
		matas.append([pie+frente*.14-UP*.057,frente,.78])

# Recorrer los cantos y los paños reales del talud sin lanzar rayos al mundo físico.
func perfil(k:Vector3i,lado:Vector3i,x:float)->Vector3:
	var a:=vertice(k)
	var b:=vertice(k+lado*(1 if x>0. else -1))
	return v[a].lerp(v[b],clampf(absf(x),0.,1.))

func arraigar(q:Vector2i,h:Vector4i,centro:Vector3i)->void:
	var origen:=v[vertice(centro)]
	# Acumular limo y hojarasca bajo las raíces cortas del modelo original.
	var base:=punto(origen+UP*.129,UP,.92,.58,h.z,3.,Color("416243"))
	var radio_base:=15
	for i in 2:
		for j in radio_base:
			var ang:=TAU*j/radio_base
			var eje:=Vector3(cos(ang),0.,sin(ang))
			var r:=(.68 if i==0 else 1.24)*(.95+.1*sin(ang*5.))
			var suelo:=altura(q,origen+eje*r)
			var pos:=suelo+UP*(.109 if i==0 else -.057)
			var color:=Color("445830") if i==0 else Color("748349")
			punto(pos,UP+eje*.17,.87,.68 if i==0 else .96,h.z,3.,color)
	for j in radio_base:
		var a:=base+1+j
		var b:=base+1+(j+1)%radio_base
		idx.append_array(PackedInt32Array([base,a,b]))
		cara(a,b,a+radio_base,b+radio_base)
	var escala:=clampf(float(mundo._arboles[q+Vector2i.ONE].alto)/8.,.76,1.22)
	for dir in LADOS:
		dados.seed=hash(Vector4i(q.x,q.y,dir.x,dir.y))
		var afuera:=Vector3i(dir.x,0,dir.y)
		var lado:=Vector3i(dir.y,0,-dir.x)
		var d:=Vector3(afuera)
		var l:=Vector3(lado)
		var altura_vecina:Vector4i=vecino(q+dir*3)
		var salto:=h.y-altura_vecina.y
		var pendiente:=altura_vecina.z>=5 and salto>0
		var sesgo:=dados.randf_range(-.64,.64)
		var fase:=dados.randf()*TAU
		var radio:=dados.randf_range(.098,.149)*escala
		var eje:=PackedVector3Array([origen+d*.12+UP*.37*escala,origen+d*.41+l*sesgo*.23+UP*.171*escala])
		var inicio:=perfil(centro+afuera,lado,sesgo*.55)
		eje.append(inicio+UP*.044*escala)
		var borde_k:=centro+afuera*2
		var canto:=perfil(borde_k,lado,sesgo)
		if not pendiente:
			# Enterrar la punta en la superficie propia sin cruzar al sendero.
			eje.append(inicio.lerp(canto,.55)+UP*.013)
			eje.append(inicio.lerp(canto,.85)-UP*.096)
		else:
			eje.append(inicio.lerp(canto,.58)+UP*.071+l*.079*cos(fase))
			eje.append(canto+UP*.021+d*.039)
			var pasos:=mini(4,salto)
			var pie:=canto
			var giro:=sesgo
			for j in range(1,pasos+1):
				giro=clampf(sesgo*.67+.342*sin(fase+j*1.43),-.89,.89)
				var bajo:=perfil(borde_k-Vector3i.UP*j,lado,giro)
				eje.append(pie.lerp(bajo,.47)+d*.036+l*.095*sin(fase+.65*j))
				eje.append(bajo+d*.018)
				pie=bajo
			if pasos==salto:
				var llegada:=perfil(borde_k+afuera-Vector3i.UP*pasos,lado,giro*.53)
				eje.append(pie.lerp(llegada,.67)+UP*.021)
				eje.append(llegada-UP*.114)
			else:eje.append(pie-UP*.15-d*.157)
			# Ramificación más fina que entra por una fisura distinta de la misma cara.
			var ramal:=PackedVector3Array([eje[3],eje[4]])
			var lado_b:=.84 if sesgo<0. else -.84
			var fin:=perfil(borde_k-Vector3i.UP,lado,lado_b)
			ramal.append(eje[4].lerp(fin,.33)+d*.065+l*lado_b*.091)
			ramal.append(eje[4].lerp(fin,.77)+d*.048)
			ramal.append(fin-d*.08-UP*.046)
			if pasos>1:
				var fino:=PackedVector3Array([eje[5],eje[6]])
				var otra:=perfil(borde_k-Vector3i.UP*2,lado,-lado_b)
				fino.append(eje[6].lerp(otra,.35)+d*.038-l*lado_b*.073)
				fino.append(eje[6].lerp(otra,.78)+d*.017)
				fino.append(otra-d*.054-UP*.043)
				fibra(fino,radio*.36,l)
			if dados.randf()<.53:
				matas.append([canto-UP*.04-d*.025,d,.65])
			fibra(ramal,radio*.52,l)
		fibra(eje,radio,l)
		if dados.randf()<.46:matas.append([inicio-UP*.083+l*.164,d,.61])

func fibra(pasos:PackedVector3Array,r:float,inicial:Vector3)->void:
	# Curva de esquina cortada, con los extremos enterrados en la base.
	var linea:=PackedVector3Array([pasos[0]])
	for j in range(1,pasos.size()-1):
		linea.append(pasos[j].lerp(pasos[j-1],.23))
		linea.append(pasos[j].lerp(pasos[j+1],.24))
	linea.append(pasos[-1])
	var lado:=inicial
	var offset:=dados.randf()*TAU
	var total:=8 if r>.092 else 5
	var humedad:=dados.randf()
	var corteza:=Color("492b25").lerp(Color("634838"),humedad)
	for j in linea.size():
		var p:=linea[j]
		var avance:=float(j)/(linea.size()-1)
		var dir:=(linea[mini(j+1,linea.size()-1)]-linea[maxi(0,j-1)]).normalized()
		lado=(lado-dir*dir.dot(lado)).normalized()
		var eje:=dir.cross(lado)
		var k:=v.size()
		var radio:=r*(.081+1.38*pow(1.-avance,1.65))
		for i in total:
			var a:=TAU*i/total+.27*sin(avance*5.+offset)
			var hacia:=lado*cos(a)+eje*sin(a)
			var estria:=.5+.5*cos(5.*a+2.*avance+offset)
			var tono:=corteza.lerp(Color("9b6b47"),.56*estria)
			tono=tono.lerp(Color("586c32"),clampf(.26+.19*hacia.y+.25*sin(5.*avance+offset)-.21*avance,0.,.62))
			punto(p+hacia*radio*(.89+.19*estria),hacia,avance,float(i)/total,7,7.,tono)
		if j>0:
			for i in total:
				var a:=k+i
				var b:=k+(i+1)%total
				cara(a-total,b-total,a,b)

# Brotes de varias generaciones. La base no se desplaza con la ráfaga.
func corona(p:Vector3,fuera:Vector3,tam:float)->void:
	dados.seed=hash(p)
	var centro:=p-UP*.041
	var giro:=dados.randf()*TAU
	var largo:=dados.randf_range(.28,.72)*tam
	var base:=Color("235540").lerp(Color("4e782f"),dados.randf())
	var punta:=Color("c6d66e").lerp(Color("90bc63"),dados.randf())
	var caida:=dados.randf_range(.59,1.36)
	for j in 9:
		var a:=giro+j*2.39996
		var afuera:=(Vector3(cos(a),0.,sin(a))+fuera*.58).normalized()
		var l:=afuera.cross(UP)
		var y:=float(j)/9.
		var escala:=largo*dados.randf_range(.77,1.14)
		var ancho:=escala*dados.randf_range(.049,.105)
		var k:=v.size()
		punto(centro,UP,0.,.58,7,11.,base)
		for i in range(1,4):
			var t:=i*.25
			var curva:=afuera*(.94-.48*y)*pow(t,1.36)+UP*((.97+.36*y)*t-(caida+.31)*(1.-y)*t*t)
			var normal:=(UP*(t+.15)-afuera*(1.05-1.52*t-y*.25)).normalized()
			var radio:=ancho*sin(PI*t)*(.8+.26*t)
			var q:=centro+curva*escala
			var tono:=base.lerp(punta,t*.84)
			punto(q-l*radio,normal-l*.36,t,.94,7,11.,tono)
			punto(q+normal*radio*.32,normal,t,1.,7,11.,tono.lightened(.164))
			punto(q+l*radio,normal+l*.36,t,.91,7,11.,tono)
			if i==1:
				idx.append_array(PackedInt32Array([k,k+1,k+2,k,k+2,k+3]))
			else:
				var b:=k+(i-2)*3+1
				cara(b,b+1,b+3,b+4)
				cara(b+1,b+2,b+4,b+5)
		var remate:=afuera*(.94-.48*y)+UP*(.97+.36*y-(caida+.31)*(1.-y))
		punto(centro+remate*escala,UP+afuera*.21,1.,1.,7,11.,punta)
		idx.append_array(PackedInt32Array([k+7,k+8,k+10,k+8,k+9,k+10]))

# Tocones caídos y setas sustituyen los adornos de caja en su posición original.
func caido(q:Vector2i,tr:Transform3D)->void:
	var pasos:=13
	var eje:=tr.basis.x
	var lateral:=tr.basis.z
	var a:=altura(q,tr.origin-eje*.96)
	var b:=altura(q,tr.origin+eje*.96)
	var veta:=dados.randf_range(0.,TAU)
	var grosor:=dados.randf_range(.173,.266)
	var labios:=[]
	for i in pasos:
		labios.append(Vector2(dados.randf_range(-.127,.044),dados.randf_range(-.047,.093)))
	var secciones:=[]
	var base_madero:=v.size()
	for j in 6:
		var t:=float(j)/5.
		var centro:=a.lerp(b,t)+UP*(grosor*.66+.046*sin(3.2*t))+lateral*.074*sin(PI*t)
		centro.y=maxf(centro.y,altura(q,centro).y+grosor*.48)
		secciones.append(centro)
		var k:=v.size()
		for i in pasos:
			var fase:=TAU*i/pasos
			var lado:=UP*cos(fase)+lateral*sin(fase)
			var g:=.5+.5*cos(fase*5.+.51*t+veta)
			var tono:=Color("492825").lerp(Color("aa7346"),g*.73)
			if lado.y>.46 and j<5:tono=tono.lerp(Color("73933b"),.48+.27*sin(fase*4.+j))
			var largo:float=labios[i].x if j==0 else (labios[i].y if j==5 else 0.)
			var r:=grosor*(1.08+.12*g-.33*t)
			punto(centro+lado*r+eje*largo,lado,t,float(i)/pasos,7,7.4,tono)
		if j>0:
			for i in pasos:
				var par:=k+(i+1)%pasos
				cara(k+i-pasos,par-pasos,k+i,par)
	for i in [0,5]:
		var normal:=eje if i==5 else -eje
		var centro:Vector3=secciones[i]
		var o:=punto(centro+normal*.012,normal,0.,0.,7,8.,Color("d5a069"))
		for j in pasos:
			var fase:=TAU*j/pasos
			var lado:=UP*cos(fase)+lateral*sin(fase)
			var medida:=grosor*(.65 if i==5 else .95)
			punto(centro+lado*medida,normal,1.,float(j)/pasos,7,8.,Color("b17448"))
		var borde:=v.size()
		var primero:int=base_madero+i*pasos
		for j in pasos:
			punto(v[primero+j],normal,1.,float(j)/pasos,7,7.,Color("4d3126"))
		for j in pasos:
			idx.append_array(PackedInt32Array([o,o+1+j,o+1+(j+1)%pasos]))
			cara(o+1+j,o+1+(j+1)%pasos,borde+j,borde+(j+1)%pasos)
	var ramita:=PackedVector3Array([secciones[3],secciones[3]+lateral*.17+UP*.14,secciones[3]+lateral*.272+UP*.265,secciones[3]+lateral*.312+UP*.298])
	fibra(ramita,.09,eje)
	matas.append([secciones[1]+UP*grosor*.95,lateral,.67])
	setas(q,tr,false)
func setas(q:Vector2i,tr:Transform3D,al_suelo:=true)->void:
	for i in (3 if al_suelo else 2):
		var centro:=altura(q,tr.origin+tr.basis*Vector3(i*.347,0.,(i%2)*.27))
		if not al_suelo:centro+=tr.basis.z*.35
		var largo:=.42*(1.-.21*i)*(.68 if not al_suelo else 1.)
		var inclinacion:=tr.basis.x*dados.randf_range(-.12,.18)
		var perfil_t:=[-.21,.06,.51,.93,.86,.94,1.17,1.31,1.39]
		var anchos:=[.14,.188,.13,.118,.52,.57,.472,.346,.18]
		var colores:=["bda28a","dfc4a7","e9d8af","a87758","f4daa5","ecaf65","c35229","c14326","e17636"]
		for j in perfil_t.size():
			var k:=v.size()
			var t:float=perfil_t[j]
			var p:=centro+(UP+inclinacion)*largo*t
			for s in 10:
				var u:=TAU*s/10.
				var d:=Vector3(cos(u),0.,sin(u))
				var normal:=d+UP*float([-.4,.0,.14,-1.,-2.,.09,.73,1.2,2.8][j])
				var pos:=p+(d-UP*d.dot(inclinacion))*largo*float(anchos[j])
				punto(pos,normal,t,float(s)*.1,7,9.,Color(colores[j]))
			if j>0:
				for s in 10:
					var otro:=k+(s+1)%10
					cara(k+s-10,otro-10,k+s,otro)
		var fin:=punto(centro+(UP+inclinacion)*largo*1.414,UP,1.,.0,7,9.,Color("e88945"))
		for s in 10:idx.append_array(PackedInt32Array([fin,fin-10+s,fin-10+(s+1)%10]))

# La hoja seca descansa en tres puntos de la cubierta. Orientar la
# nervadura según la superficie y curvar el limbo alrededor de ella.
func hoja_caida(q:Vector2i,tr:Transform3D,tinte:Color)->void:
	var p:=altura(q,tr.origin)
	var u:=tr.basis.x
	var x:=altura(q,p+u*.089)-altura(q,p-u*.089)
	if x.length_squared()<.00001:return
	x=x.normalized()
	if absf(x.y)>.9999:return
	var z:=x.cross(UP).normalized()
	var normal:=z.cross(x).normalized()
	var talla:=.92+.34*float(posmod(hash(tr.origin),113))/113.
	var k:=v.size()
	var luz:=tinte.lightened(.16)
	punto(p-x*.138*talla+normal*.03,normal,.0,.8,7,9.,tinte.darkened(.3))
	for i in range(1,4):
		var t:=i*.25
		var semicuerda:=(.041+.031*t)*sin(PI*t)*talla
		var viga:=p+x*((t-.5)*.26*talla)+normal*(.019+.016*sin(PI*t))
		punto(viga-z*semicuerda+normal*.012,normal+z*.32,t,.9,7,9.,tinte)
		punto(viga,normal,t,1.,7,9.,luz)
		punto(viga+z*semicuerda*.89+normal*.016,normal-z*.34,t,.96,7,9.,tinte.darkened(.15))
		if i==1:idx.append_array(PackedInt32Array([k,k+1,k+2,k,k+2,k+3]))
		else:
			var a:=k+1+(i-2)*3
			cara(a,a+1,a+3,a+4)
			cara(a+1,a+2,a+4,a+5)
	punto(p+x*.151*talla+normal*.063,normal,1.,1.,7,9.,tinte)
	idx.append_array(PackedInt32Array([k+7,k+8,k+10,k+8,k+9,k+10]))
