extends RefCounted
## Camino de la loma occidental. Se añade a las tapas existentes por trozo.
const Estribo:=preload("res://juego3d/mundo/estribo.gd")
const AREA:=Rect2i(114,456,21,48)
const RUTA:=[Vector2(136,499.5),Vector2(133.7,499.1),Vector2(132.4,497.4),Vector2(130.3,493.7),Vector2(130.9,492.0),Vector2(133.1,490.2),Vector2(133.6,487.2),Vector2(133.0,485.3),Vector2(130.4,484.3),Vector2(127.9,483.6),Vector2(127.3,481.4),Vector2(128.2,476.7),Vector2(126.8,473.1),Vector2(127.2,469.5),Vector2(127.6,466.5)]
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var col:=PackedColorArray()
var idx:=PackedInt32Array()
var lejos:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()
var fino:=false

static func distancia(p:Vector2)->float:
	var d:=1000.0
	for j in range(1,RUTA.size()):
		d=minf(d,p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p,RUTA[j-1],RUTA[j])))
	return sqrt(d)

func punto(p:Vector3,normal:Vector3,c:Color)->void:
	v.append(p)
	n.append(normal.normalized())
	col.append(c)

func tri(a:int,b:int,c:int)->void:
	idx.append_array(PackedInt32Array([a,b,c]))
	if not fino:
		lejos.append_array(PackedInt32Array([a,b,c]))

func suelo(o:Vector3)->void:
	var inicio:=v.size()
	for j in 17:
		for i in 17:
			var p:=o+Vector3(i*0.1875,0.016,j*0.1875)
			var d:=distancia(Vector2(p.x,p.z))
			var ruido:=sin(2.13*p.x+0.74*p.z)*sin(1.7*p.z)+0.45*cos(7*p.z+3*p.x)
			var ancho:=1.17+0.23*sin(p.z*0.95)+ruido*0.16
			var tierra:=Color("be915e").lerp(Color("e7c88b"),clampf(0.69-d*0.38+0.19*ruido,0,1))
			var prado:=Color("849f51").lerp(Color("67976e"),smoothstep(1.5,3.1,d))
			var c:=tierra.lerp(prado,smoothstep(ancho-0.34,ancho+0.49,d))
			var mezcla:=Estribo.borde(Vector2(p.x,p.z),d)
			c=c.lerp(Color("6e604b").lerp(Color("606d42"),0.4+ruido*0.3),mezcla)
			var k:=inicio+17*j+i
			punto(p,Vector3.UP,c)
			if i>0 and j>0:
				tri(k-18,k-17,k)
				tri(k-18,k,k-1)

func bulto(p:Vector3,tam:Vector3,tono:Color,musgo:bool)->void:
	var k:=v.size()
	for j in 3:
		for i in 7:
			var a:=TAU*i/7.0+0.21*j
			var eje:=Vector3(cos(a),0,sin(a))
			var radio:float=[0.81,1.0,0.63][j]*rng.randf_range(0.83,1.12)
			var y:float=[-0.14,0.39,0.86][j]+rng.randf_range(-0.09,0.09)
			var c:=tono.lightened(0.064*j).darkened(rng.randf()*0.11)
			if musgo and j==2:c=c.lerp(Color("829748"),0.72)
			punto(p+(eje*radio+Vector3.UP*y)*tam,eje+Vector3.UP*(j*0.65-0.34),c)
	for i in 7:
		var a:=k+i
		var b:=k+(i+1)%7
		for f in [0,7]:
			tri(a+f,b+f,a+7+f)
			tri(b+f,b+7+f,a+7+f)
		if i>0 and i<6:tri(k+14,a+14,b+14)

func vegetacion(p:Vector3,esc:float)->void:
	var alto:=esc*rng.randf_range(0.16,0.34)
	var verde:=Color("51944d").lerp(Color("bbca59"),rng.randf())
	for i in 6:
		var a:=rng.randf()*TAU
		var r:=Vector3(cos(a),0,sin(a))
		var q:=p+r*0.085
		var l:=r.cross(Vector3.UP)*0.042*esc
		var k:=v.size()
		punto(q-l,Vector3.UP,Color("3f7740"))
		punto(q+l,Vector3.UP,Color("3f7740"))
		punto(q+(Vector3.UP+r*0.65)*alto*rng.randf_range(0.61,1.14),Vector3.UP+r*0.5,verde)
		tri(k,k+1,k+2)
	if rng.randf()<0.085:
		var flor:=Color("fff4c9") if rng.randf()>0.35 else Color("f5ae45")
		var q:=p+Vector3.UP*alto*0.92
		for j in 5:
			var r:=Vector3(cos(j*TAU/5),0,sin(j*TAU/5))
			var l:=r.cross(Vector3.UP)*0.032
			var k:=v.size()
			punto(q,Vector3.UP,Color("f8a532"))
			punto(q+r*0.085+l+Vector3.UP*0.027,Vector3.UP,flor)
			punto(q+r*0.085-l+Vector3.UP*0.027,Vector3.UP,flor)
			tri(k,k+1,k+2)

func decorar(padre:Node3D,pisos:Dictionary,mundo)->void:
	for celda in pisos:
		var xy:Vector2i=celda*3
		if not AREA.has_point(xy):continue
		var centro:=xy+Vector2i.ONE
		var d:=distancia(Vector2(xy)+Vector2(1.5,1.5))
		if d>7.5 or mundo.clase_en(centro)!=0:continue
		var y:float=pisos[celda]
		if y<6 or mundo.superficie(centro)!=y:continue
		var o:=Vector3(xy.x,y,xy.y)
		rng.seed=hash(Vector3i(xy.x,115,xy.y))
		fino=false
		if d<4.4:suelo(o)
		if mundo._bloqueadas.has(centro):continue
		var selva:=smoothstep(0,1,(495.0-o.z)/29.0)
		if not (xy.x>=129 and xy.y>=492) and d>2.52 and rng.randf()<0.42+0.4*selva:
			var p:=o+Vector3(1.5,0,1.5)
			var roca:=rng.randf()<0.51
			for j in (3 if roca else 6):
				var r:=rng.randf_range(0.33,0.71)
				var q:=p+Vector3(cos(j*2.4),0,sin(j*2.4))*0.59
				if distancia(Vector2(q.x,q.z))<1.98:continue
				var c:=Color("787583") if roca else Color("27694d").lerp(Color("659a3e"),rng.randf())
				bulto(q,Vector3(1,0.76 if roca else 1.26,0.85)*r,c,roca)
		for j in 62:
			fino=j>12
			var p:=o+Vector3(rng.randf_range(0.12,2.88),0.019,rng.randf_range(0.12,2.88))
			var borde:=distancia(Vector2(p.x,p.z))
			if Estribo.borde(Vector2(p.x,p.z),borde)>0.21:continue
			if borde>1.45+0.14*sin(p.z):
				vegetacion(p,0.77+0.47*selva)
			elif borde>0.74 and j<10:
				var r:=rng.randf_range(0.047,0.14)
				bulto(p,Vector3(1,0.34,0.79)*r,Color("b59874"),false)
	if pisos.get(Vector2i(44,166),0)==15:Estribo.new().crear(self)
	if v.is_empty():return
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=col
	a[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{0.06:lejos})
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.roughness=1
	var instancia:=MeshInstance3D.new()
	instancia.name="SendaOeste"
	instancia.mesh=m
	instancia.material_override=mat
	instancia.visibility_range_end=75
	padre.add_child(instancia)
