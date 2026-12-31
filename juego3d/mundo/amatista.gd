extends RefCounted
## Las torres de cristal largas sostienen los pasos. Los cristales pequeños
## son racimos coronados. Las caras antiguas siguen bloqueando el movimiento.
static var mat:ShaderMaterial
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var uv:=PackedVector2Array()
var col:=PackedColorArray()
var idx:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()
const UP:=Vector3.UP
const CUENCA:=preload("res://juego3d/mundo/relieve.gd").CRATER
static func esquirla(b:Array)->bool:
	return (int(b[7])&3)==3 and CUENCA.has_point(Vector2i(int(b[0]),int(b[2]))) and Vector3i(b[4],b[5],b[6]) in [Vector3i(44,36,56),Vector3i(150,80,220),Vector3i(190,110,255)]

func punto(p:Vector3,normal:Vector3,h:float,borde:float,tono:Color)->void:
	v.append(p)
	n.append(normal)
	uv.append(Vector2(borde,h))
	col.append(tono)

func gema(origen:Vector3,alto:float,radio:float,inclinacion:Vector3,tono:Color,soporte:=false)->void:
	var fase:=rng.randf()*TAU
	var anillos:=7
	var pendiente:=rng.randf_range(.05,.12)
	var fuste:=.76 if not soporte else 1.-.58/alto
	var sesgo:=inclinacion*.74+Vector3(.073,0.,-.12)*radio
	for j in anillos:
		var d1:=Vector3(cos(fase+TAU*j/anillos),0.,sin(fase+TAU*j/anillos))
		var d2:=Vector3(cos(fase+TAU*(j+1)/anillos),0.,sin(fase+TAU*(j+1)/anillos))
		var normal:=(d1+d2-inclinacion*.18).normalized()
		var tinta:=tono.lerp(Color("8465df"),rng.randf_range(.0,.37))
		var k:=v.size()
		for i in 4:
			var a:float=[-.034,.145,fuste-.126,fuste][i]
			if soporte:
				a=[-.02/alto,.064,.93,fuste][i]
			var radio_local:=radio*float([1.,.96,.87,.8][i])
			var centro:=origen+UP*(alto*a)+sesgo*maxf(0.,a)
			var h1:=d1.x*pendiente*radio*(1. if i==3 else 0.)
			var h2:=d2.x*pendiente*radio*(1. if i==3 else 0.)
			punto(centro+d1*radio_local+UP*h1,normal,a,0.,tinta)
			punto(centro+d2*radio_local+UP*h2,normal,a,1.,tinta)
			if i>0:
				var l:=k+(i-1)*2
				idx.append_array(PackedInt32Array([l,l+1,l+2,l+2,l+1,l+3]))
		if soporte:
			var p:=origen+UP*alto
			punto(p+d1*radio*1.07,normal,1.,0.,tinta)
			punto(p+d2*radio*1.07,normal,1.,1.,tinta)
			punto(p,UP,1.,.5,tinta)
			idx.append_array(PackedInt32Array([k+6,k+7,k+8,k+8,k+7,k+9,k+8,k+9,k+10]))
		else:
			var cara:=(normal+UP*.71).normalized()
			punto(v[k+6],cara,.755,0.,tinta.lightened(.18))
			punto(v[k+7],cara,.755,1.,tinta.lightened(.18))
			punto(origen+UP*alto+inclinacion,cara,1.,.5,tinta.lightened(.37))
			idx.append_array(PackedInt32Array([k+8,k+9,k+10]))

func montar(padre:Node3D,lista:Array,ocultos:Dictionary)->void:
	var grupos:={}
	for b in lista:
		if esquirla(b):
			var centro:=Vector3(b[0]+.5*b[3],b[1]-.068,b[2]+.5*b[3])
			rng.seed=hash(centro)
			var oscuro:bool=b[4]==44
			var num:=4 if oscuro else 2
			for j in num:
				var ang:=j*TAU/num+rng.randf_range(-.43,.43)
				var d:=Vector3(cos(ang),0.,sin(ang))*float(b[3])
				gema(centro+d*.17,b[3]*rng.randf_range(.55,1.33),b[3]*.26,d*.32,Color("493655" if oscuro else "a34de9"))
			continue
		if b[3]!=1 or (int(b[7])&3)!=0:continue
		var c:=Vector2i(int(b[0]),int(b[2]))
		if not CUENCA.has_point(c) and not Rect2i(846,-1350,810,477).has_point(c):continue
		var rgb:=Vector3i(b[4],b[5],b[6])
		if CUENCA.has_point(c):
			if rgb==Vector3i(240,210,70):
				ocultos[Vector3i(c.x,int(b[1]),c.y)]=true
				rng.seed=hash(c)
				gema(Vector3(c.x+.5,int(b[1])-.047,c.y+.5),1.21,.47,Vector3(.37,0,.14),Color("daa355"))
				continue
			if rgb not in [Vector3i(255,236,90),Vector3i(255,250,180)]:continue
		elif rgb!=Vector3i(150,92,232) and rgb!=Vector3i(204,150,255):continue
		if not grupos.has(c):grupos[c]={}
		grupos[c][int(b[1])]=rgb.x==204 or rgb.y==250
	for c in grupos:
		var ys:Array=grupos[c].keys()
		var desde:=int(ys.min())
		var hasta:=int(ys.max())
		if ys.size()!=hasta-desde+1 or ys.size()<2:continue
		var pilar:bool=desde==3 and ys.size()>10
		if not pilar and not grupos[c][hasta]:continue
		for y in ys:ocultos[Vector3i(c.x,y,c.y)]=true
		rng.seed=hash(c)
		var p:=Vector3(c.x+.5,desde,c.y+.5)
		var h:=float(ys.size())
		var tono:=Color("5833bc").lerp(Color("ba61ec"),rng.randf_range(.12,.77))
		var inclinacion:=Vector3(rng.randf_range(-.16,.16),0.,rng.randf_range(-.16,.16))
		if pilar:inclinacion=Vector3.ZERO
		if CUENCA.has_point(c):tono=Color("6831b1").lerp(Color("be77e5"),rng.randf_range(.05,.63))
		gema(p,h,.57,inclinacion,tono,pilar)
		var fase:=rng.randf()*TAU
		var numero:=rng.randi_range(4,7)
		for i in numero:
			var a:=fase+TAU*i/numero+rng.randf_range(-.21,.21)
			var dir:=Vector3(cos(a),0.,sin(a))
			var altura:=h*rng.randf_range(.22,.66)
			var radio:=rng.randf_range(.138,.283)
			if pilar:altura=rng.randf_range(1.2,4.2)
			gema(p+dir*.39,altura,radio,dir*rng.randf_range(.22,.51),tono.lightened(rng.randf()*.14))
	if v.is_empty():return
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=col
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_INDEX]=idx
	var geo:=ArrayMesh.new()
	geo.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if mat==null:
		mat=ShaderMaterial.new()
		mat.shader=preload("res://juego3d/mundo/amatista.gdshader")
	var obj:=MeshInstance3D.new()
	obj.mesh=geo
	obj.name="Amatistas"
	obj.material_override=mat
	padre.add_child(obj)
