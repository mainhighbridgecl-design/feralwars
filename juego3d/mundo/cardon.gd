extends RefCounted
## Cardones del desierto y del cañón. Solo se reemplaza el dibujo de un
## grupo completo del atlas. Los seis bloques siguen en el cuerpo del sector.
const AREA:=Rect2i(1341,360,261,468)
const CANON:=Rect2i(648,828,1080,369)
const UP:=Vector3.UP
const PATRON:=[Vector3i.ZERO,Vector3i.UP,Vector3i(0,2,0),Vector3i(1,1,0),Vector3i(1,2,0),Vector3i(-1,2,0)]
const SECCIONES:=24
static var modelos:={}
static var mat:ShaderMaterial
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var uv:=PackedVector2Array()
var col:=PackedColorArray()
var idx:=PackedInt32Array()
var lejos:=PackedInt32Array()
var azar:=RandomNumberGenerator.new()
var base:Color
var flor:Color

static func plantar(m,padre:Node3D,lista:Array,ocultos:Dictionary)->void:
	var posibles:={}
	var centros:={}
	for c in lista:
		if c[3]!=1 or (int(c[7])&3)!=0 or c[4]<76 or c[4]>94 or c[5]<144 or c[5]>165 or c[6]<67 or c[6]>78:continue
		var p:=Vector3i(int(c[0]),int(c[1]),int(c[2]))
		var q:=Vector2i(p.x,p.z)
		if not (AREA.has_point(q) or CANON.has_point(q)):continue
		var zona:int=m.zona_en(q)
		if zona<0 or not m.zonas[zona].id in ["c_desierto","c_canon"]:continue
		posibles[p]=true
		if posmod(p.x,3)==1 and posmod(p.z,3)==1:centros[q]=mini(int(centros.get(q,p.y)),p.y)
	for q in centros:
		var origen:=Vector3i(q.x,centros[q],q.y)
		var completo:=true
		for d in PATRON:
			if not posibles.has(origen+d):completo=false
		if not completo:continue
		for d in PATRON:ocultos[origen+d]=true
		var semilla:=hash(q)
		var tipo:=posmod(semilla,4)
		if not modelos.has(tipo):modelos[tipo]=new().construir(tipo)
		if mat==null:
			mat=ShaderMaterial.new()
			mat.shader=preload("res://juego3d/mundo/pradera.gdshader")
			preload("res://juego3d/mundo/viento_miraluna.gd").registrar(mat)
		var obj:=MeshInstance3D.new()
		obj.name="Cardon"
		obj.set_meta("cardon34",tipo)
		obj.mesh=modelos[tipo]
		obj.material_override=mat
		obj.position=Vector3(origen)+Vector3(.5,0.,.5)
		obj.rotation.y=float(posmod(semilla,21)-10)*.012
		obj.extra_cull_margin=.08
		padre.add_child(obj)

func punto(p:Vector3,normal:Vector3,tono:Color,flex:=0.)->int:
	var k:=v.size()
	v.append(p)
	n.append(normal.normalized())
	uv.append(Vector2(flex,0.))
	col.append(tono)
	return k

func tri(a:int,b:int,c:int,visible:=true)->void:
	idx.append_array(PackedInt32Array([a,b,c]))
	if visible:lejos.append_array(PackedInt32Array([a,b,c]))

func sol(p:Vector3,ancho:float)->void:
	for i in 14:
		var a:=TAU*i/7.+(.46 if i>6 else 0.)
		var radial:=Vector3(cos(a),0.,sin(a))
		var lado:=radial.cross(UP)*ancho*.35
		var hoja:=(radial*(.71 if i>6 else 1.)+UP*(1.14 if i>6 else .68))*ancho*azar.randf_range(.88,1.13)
		var tono:=flor.lightened(azar.randf_range(.0,.33))
		var normal:=(UP-radial*.39).normalized()
		var fin:=p+hoja
		var k:=punto(p,normal,flor.darkened(.33),.05)
		punto(p+hoja*.62+lado,normal+lado,tono,.23)
		punto(p+hoja*.52+UP*ancho*.24,normal,flor,.19)
		punto(p+hoja*.61-lado,normal-lado,tono,.26)
		punto(fin+lado*.6,normal,tono.lightened(.17),.43)
		punto(fin+hoja*.09,normal,tono.lightened(.23),.48)
		punto(fin-lado*.6,normal,tono.lightened(.14),.41)
		tri(k,k+1,k+2)
		tri(k,k+2,k+3)
		tri(k+2,k+1,k+4)
		tri(k+2,k+4,k+5)
		tri(k+2,k+5,k+6)
		tri(k+2,k+6,k+3)
	for i in 8:
		var eje:=Vector3(cos(.785*i),0.,sin(.785*i))
		var dorado:=Color("ffcc39")
		var k:=punto(p+UP*.018,UP,dorado,.09)
		punto(p+UP*ancho*.95+eje*ancho*.2,UP,Color("fff3a6"),.21)
		punto(p+UP*ancho*.87+eje.rotated(UP,.81)*ancho*.24,UP,dorado,.24)
		tri(k,k+1,k+2,false)

func canal(tubo:Array,radios:Array,fase:float)->void:
	var inicio:=v.size()
	var crema:=Color("f1d394")
	var espinas:=[]
	for j in tubo.size():
		var p:Vector3=tubo[j]
		var dir:Vector3=(tubo[mini(j+1,tubo.size()-1)]-tubo[maxi(j-1,0)]).normalized()
		var lateral:=dir.cross(Vector3.BACK).normalized()
		var otro:=dir.cross(lateral)
		for i in SECCIONES:
			var a:=TAU*i/SECCIONES+fase+.062*j
			var radial:Vector3=(lateral*cos(a)+otro*sin(a)).normalized()
			var radio:=float(radios[j])*(.87 if i%2 else 1.)
			var vert:=p+radial*radio
			var tono:=base.lerp(Color("a5c953"),clampf((p.y+.3)*.133,0.,.59))
			if i%2:tono=tono.darkened(.32)
			if p.y<.18:tono=tono.lerp(Color("776338"),.73)
			var normal:=radial+dir*(.78 if j>=tubo.size()-2 else .0)
			punto(vert,normal,tono.lightened(azar.randf()*.035))
			if j>0 and j<tubo.size()-1 and i%2==0 and radio>.13:
				espinas.append([vert,radial,dir,azar.randf_range(.042,.083)])
			if j>0:
				var k:=inicio+(j-1)*SECCIONES+i
				var b:=inicio+(j-1)*SECCIONES+(i+1)%SECCIONES
				tri(k,b,k+SECCIONES)
				tri(b,b+SECCIONES,k+SECCIONES)
	var fin:=punto(tubo.back()+UP*.018,UP,base.lightened(.37))
	for i in SECCIONES:
		var k:=inicio+(tubo.size()-1)*SECCIONES
		tri(fin,k+i,k+(i+1)%SECCIONES)
	for e in espinas:
		var p:Vector3=e[0]
		var normal:Vector3=e[1]
		var dir:Vector3=e[2]
		var lado:=dir.cross(normal)*.012
		for signo in [-.65,.82]:
			var k:=punto(p-lado-dir*.008,normal,crema.darkened(.18))
			punto(p+lado+dir*.01,normal,crema)
			punto(p+(normal+dir*float(signo))*float(e[3]),normal,Color("fff5c1"))
			tri(k,k+1,k+2,false)

func construir(tipo:int)->ArrayMesh:
	azar.seed=341982+59*tipo
	base=[Color("236d59"),Color("3c875d"),Color("3b755d"),Color("4d804f")][tipo]
	flor=[Color("df264d"),Color("ff6d38"),Color("ea3e7a"),Color("ecae2f")][tipo]
	var h:=2.86+tipo*.072
	var tronco:=[]
	var radios:=[]
	for i in 14:
		var t:=i/13.
		tronco.append(Vector3(.083*sin(t*3.7+tipo)*t,t*(h-.25)-.08,.056*t))
		radios.append(.328+.048*sin(t*PI)+.021*t)
	var cabeza:=Vector3(tronco.back())
	tronco.append_array([cabeza+UP*.163,cabeza+UP*.269,cabeza+UP*.33])
	radios.append_array([.31,.235,.115])
	canal(tronco,radios,0.)
	if tipo!=2:sol(cabeza+UP*.323,.214)
	for signo in [-1.,1.]:
		var d:=Vector3(signo,0.,azar.randf_range(-.19,.19))
		var base_rama:=Vector3(0.,1.98 if signo<0 else 1.25,0.)
		var alto:=.77 if signo<0 else 1.34
		var p:Vector3=base_rama+d*1.005+UP*(alto+azar.randf_range(-.096,.071))
		var rama:=[base_rama+d*.17,base_rama+d*.45,base_rama+d*.66+UP*.023,base_rama+d*.81+UP*.084,base_rama+d*.937+UP*.203,base_rama+d*1.01+UP*.394]
		var ancho:=[.22,.238,.245,.251,.249,.241]
		if signo>0:
			rama.append_array([base_rama+d+UP*.59,base_rama+d+UP*.79,base_rama+d+UP*.96])
			ancho.append_array([.237,.246,.247])
		rama.append_array([p-UP*.156,p-UP*.042,p+UP*.052,p+UP*.11])
		ancho.append_array([.236,.218,.161,.076])
		canal(rama,ancho,.2)
		if signo<0 or tipo==2:sol(p+UP*.094,.166)
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_TEX_UV]=uv
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{.052:lejos})
	return malla
