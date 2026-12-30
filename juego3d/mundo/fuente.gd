extends RefCounted
## Dos láminas anulares, ocho arcos balísticos y la corona de gotas.
## Los chorros y sus puntos de impacto comparten la misma parametrización.
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var uv:=PackedVector2Array()
var datos:=PackedVector2Array()
var idx:=PackedInt32Array()
var lejos:=PackedInt32Array()

func punto(p:Vector3,normal:Vector3,t:Vector2,efecto:Vector2) -> void:
	v.append(p)
	n.append(normal)
	uv.append(t)
	datos.append(efecto)

func banda(a:int,b:int,c:int,d:int) -> void:
	var f:=PackedInt32Array([a,c,b,b,c,d])
	idx.append_array(f)
	lejos.append_array(f)

func pila(r:float,interno:float,y:float,nivel:float) -> void:
	for i in 97:
		var a:=TAU*i/96.0
		var eje:=Vector3(cos(a),0,sin(a))
		var k:=v.size()
		for radio in [interno,r]:
			var p:Vector3=eje*radio+Vector3.UP*y
			punto(p,Vector3.UP,Vector2(p.x,p.z),Vector2(nivel,r))
		if i>0:banda(k-2,k-1,k,k+1)

func arco(eje:Vector3,r:float,numero:int) -> void:
	var lateral:=eje.cross(Vector3.UP)
	var origen:=eje*r*0.378+Vector3.UP*3.51
	var vuelo:=0.92
	var vy:=(1.04-origen.y+4.9*vuelo*vuelo)/vuelo
	var vx:=0.388*r/vuelo
	for i in 25:
		var t:=vuelo*i/24.0
		var centro:=origen+eje*vx*t+Vector3.UP*t*(vy-4.9*t)
		var velocidad:=eje*vx+Vector3.UP*(vy-9.8*t)
		var arriba:=lateral.cross(velocidad).normalized()
		var ancho:=0.131*sqrt(vx/velocidad.length())
		for j in 9:
			var a:=TAU*j/8.0
			var normal:=arriba*cos(a)+lateral*sin(a)
			var k:=v.size()
			punto(centro+normal*ancho,normal,Vector2(t,j/8.0),Vector2(2,numero))
			if i>0 and j>0:banda(k-10,k-9,k-1,k)
	var choque:=eje*r*0.766+Vector3.UP*1.047
	for i in 13:
		var fase:=fposmod(i*0.618+numero*0.224,1.0)
		var k:=v.size()
		var rad:=0.021+0.022*fposmod(i*0.79,1.0)
		for d in [Vector3.UP,Vector3.RIGHT,Vector3.BACK,Vector3.LEFT,Vector3.FORWARD,Vector3.DOWN]:
			punto(choque+d*rad*Vector3(1,1.7,1),d,Vector2(fase,i*2.4+numero),Vector2(3,numero))
		for j in 4:
			var a:=k+1+j
			var b:=k+1+(j+1)%4
			idx.append_array(PackedInt32Array([k,a,b,a,k+5,b]))

func crear(ciudad,radio:float) -> ShaderMaterial:
	pila(radio-0.34,radio*0.24,1.04,0)
	pila(radio*0.417,0.001,3.51,1)
	for i in 8:
		var a:=i*TAU/8
		arco(Vector3(cos(a),0,sin(a)),radio,i)
	for j in [0,1]:
		var r:=radio-0.05 if j==0 else radio*0.462
		var y:=1.035 if j==0 else 3.51
		var cantidad:=48 if j==0 else 32
		for i in cantidad:
			var a:=i*TAU/cantidad
			var c:="ecc687" if i%4 else "cb8953"
			ciudad._forma("fachada",sin(a)*r,y,cos(a)*r,2.0*r*tan(PI/cantidad)-0.017,0.198,0.64,c,false,a)
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_NORMAL]=n
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_TEX_UV2]=datos
	arrays[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{0.032:lejos})
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://juego3d/mundo/fuente.gdshader")
	mat.set_shader_parameter("radio",radio)
	var ch:=MeshInstance3D.new()
	ch.mesh=m
	ch.name="FuenteLunar"
	ch.material_override=mat
	ch.transform=ciudad._origen
	ch.extra_cull_margin=0.7
	ch.visibility_range_end=80.0
	ch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ciudad.add_child(ch)
	return mat
