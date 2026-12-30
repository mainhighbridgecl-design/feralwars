extends RefCounted
## Relieves de latón, lunas y telas de Miraluna. Los perfiles se comparten
## entre todos los lotes. Los motivos están en la propia superficie.
var v := PackedVector3Array()
var n := PackedVector3Array()
var c := PackedColorArray()
var uv := PackedVector2Array()
var tipos := PackedVector2Array()
var idx := PackedInt32Array()

func punto(p:Vector3,normal:Vector3,color:Color,u:=Vector2.ZERO,tipo:=0.0) -> void:
	v.append(p)
	n.append(normal.normalized())
	c.append(color)
	uv.append(u)
	tipos.append(Vector2(tipo,0))

func franja(k:int,l:int) -> void:
	idx.append_array(PackedInt32Array([k,l,k+1,k+1,l,l+1]))

func disco(r:float,z:float,tono:Color) -> void:
	var base:=v.size()
	punto(Vector3(0,0,z),Vector3.BACK,tono.lightened(0.12))
	for i in 49:
		var a:=TAU*i/48.0
		var eje:=Vector3(cos(a),sin(a),0)
		var k:=v.size()
		punto(eje*r*0.95+Vector3.BACK*z,Vector3.BACK,tono.darkened(0.18))
		punto(eje*r+Vector3.BACK*(z-0.052),eje+Vector3.BACK,tono)
		if i>0:
			idx.append_array(PackedInt32Array([base,k,k-2]))
			franja(k-2,k)

func luna(centro:Vector3,r:float,giro:float,claro:bool) -> void:
	var oro:=Color("ffe195") if claro else Color("ffd269")
	for cara in [-1.0,1.0]:
		for i in 49:
			var t:=i/48.0
			var a:=lerpf(0.758,TAU-0.758,t)
			var b:=lerpf(1.095,TAU-1.095,t)
			var f:=sin(t*PI)
			var ext:=Vector3(cos(a),sin(a),0)
			var interior:=Vector3(0.370,0,0)+Vector3(cos(b),sin(b),0)*0.775
			interior=interior.lerp(ext,1.0-smoothstep(0.0,0.06,f))
			var k:=v.size()
			for j in 3:
				var p:=ext.lerp(interior,j*0.5)
				var nor:=Vector3(0,0,cara)+ext*(1.0-j)*0.69
				p.z=cara*0.122*f if j==1 else 0.0
				var col:=oro.lightened(0.4) if j==1 else oro.darkened(0.12*j)
				punto(centro+p.rotated(Vector3.BACK,giro)*r,nor.rotated(Vector3.BACK,giro),col,Vector2(t,j*0.5),4.0 if claro else 0.0)
			if i>0:
				franja(k-3,k)
				franja(k-2,k+1)

func relieve(puntos:PackedVector2Array,z:float,color:Color) -> void:
	var caras:=Geometry2D.triangulate_polygon(puntos)
	var k:=v.size()
	for p in puntos:
		punto(Vector3(p.x,p.y,z),Vector3.BACK,color)
	for i in caras:idx.append(k+i)

func estrella(x:float,y:float,r:float,z:float) -> void:
	var puntos:=PackedVector2Array()
	for i in 8:
		var p:=Vector2.RIGHT.rotated(i*PI/4.0)*(r if i%2==0 else r*0.27)
		puntos.append(Vector2(x,y)+p*Vector2(0.78,1.18))
	relieve(puntos,z,Color("ffedb0"))

func sello() -> void:
	disco(1.34,0.075,Color("48273c"))
	disco(1.275,0.124,Color("e9a449"))
	disco(1.199,0.162,Color("432761"))
	disco(1.10,0.187,Color("713b90"))
	luna(Vector3(0,-0.019,0.211),1.03,PI*0.5,false)
	# El negativo entre las dos orejas dibuja la frente del gato.
	relieve(PackedVector2Array([Vector2(-0.635,0.724),Vector2(-0.202,0.443),Vector2(0.202,0.443),Vector2(0.635,0.724),Vector2(0.574,0.013),Vector2(0.394,-0.181),Vector2(0,-0.376),Vector2(-0.394,-0.181),Vector2(-0.574,0.013)]),0.24,Color("ffde8b"))
	for lado in [-1.0,1.0]:
		var ojo:=PackedVector2Array()
		for p in [Vector2(0.12,0.026),Vector2(0.19,0.124),Vector2(0.444,0.19),Vector2(0.371,0.046),Vector2(0.258,0.006)]:
			ojo.append(p*Vector2(lado,1))
		relieve(ojo,0.254,Color("36194e"))
		estrella(lado*0.894,0.071,0.108,0.25)
	estrella(0,0.738,0.18,0.25)
	estrella(0,-0.109,0.079,0.25)

func tela(tipo:String) -> void:
	var toldo:=tipo=="toldo"
	var bandera:=tipo=="banderin"
	var columnas:=20 if toldo else 12
	var filas:=16 if toldo else 9
	for j in filas+1:
		var y:=float(j)/filas
		for i in columnas+1:
			var x:=float(i)/columnas
			var p:Vector3
			var normal:Vector3
			var luz:=1.0
			var codigo:=1.0
			if toldo:
				# Cumbrera suave, borde festoneado en ambos extremos.
				var z:=clampf((y-0.125)/0.75,0,1)
				var borde:=absf(y-0.5)
				var falda:=maxf(0.0,(borde-0.375)*8.0)
				var pliegue:=cos(x*TAU*5.0)
				var h:=0.365*sin(z*PI)+0.016*(1.0-pliegue)-falda*(0.254-0.047*pliegue)
				p=Vector3(x-0.5,h,z-0.5+signf(y-0.5)*falda*0.023)
				normal=Vector3(-0.19*sin(x*TAU*5.0),1.0,-cos(PI*z)*0.51+signf(y-0.5)*falda*2.4)
				luz=0.935-0.065*pliegue-0.12*falda
				codigo=3.0
			elif bandera:
				p=Vector3(x*(1.0-0.20*(1.0-absf(2*y-1.0))),0.5-y,0.069*x*sin(7*x+2*y))
				normal=Vector3(-0.25*cos(x*7.0+y*2.0),0,1)
				codigo=2.0
			else:
				var arruga:=sin(16.0*x+y*1.3)
				p=Vector3(x-0.5,-y*(1.0-0.18*absf(2*x-1)),0.046*arruga+0.04*y)
				normal=Vector3(-0.5*cos(16.0*x+y*1.3),0,1)
				luz=0.92+0.069*arruga
			var k:=v.size()
			punto(p,normal,Color(luz,luz,luz),Vector2(x,y),codigo)
			if i>0 and j>0:franja(k-columnas-2,k-1)

# Perfil de tejas sobre una cubierta cónica de radio y altura unitarios.
# Cada anillo tiene un labio de sombra y una cara curva. El color procede
# de cada torre, así que el tejado del surtidor conserva su dorado.
func chapitel() -> void:
	const RADIOS:=32
	const HILERAS:=12
	for j in HILERAS:
		var y:=float(j)/HILERAS
		var h:=float(j+1)/HILERAS
		for i in RADIOS+1:
			var ang:=TAU*i/RADIOS
			var normal:=Vector3(sin(ang),0,cos(ang))
			var luz:=0.94+0.066*cos(ang*8.0+j*1.2)+0.047*sin(11.0*ang+j*1.7)
			var r:=pow(1.0-y,1.19)
			var fin:=pow(1.0-h,1.19)
			var k:=v.size()
			var pliegue:=cos(ang*8.0)*0.008*(1-y)
			punto(normal*(r*0.973)+Vector3.UP*(y-0.5),normal-Vector3.UP*0.3,Color(0.45,0.48,0.58))
			punto(normal*(r+pliegue)+Vector3.UP*(y-0.488),normal+Vector3.UP*0.38,Color(1.12,1.14,1.17)*luz)
			punto(normal*(fin*0.966)+Vector3.UP*(h-0.5),normal+Vector3.UP*0.76,Color(0.88,0.91,0.99)*luz)
			if i>0:
				franja(k-3,k)
				franja(k-2,k+1)
	var centro:=v.size()
	punto(Vector3.DOWN*0.5,Vector3.DOWN,Color(0.37,0.31,0.39))
	for i in RADIOS:
		idx.append_array(PackedInt32Array([centro,3*i,3*i+3]))

func malla(tipo:String) -> ArrayMesh:
	match tipo:
		"chapitel":chapitel()
		"roseton":
			disco(1.19,0.084,Color("3f3449"))
			disco(1.095,0.16,Color("faba5c"))
			disco(0.973,0.211,Color("124459"))
			disco(0.904,0.236,Color("1c6571"))
			estrella(0,0,0.563,0.25)
			for i in 12:
				var a:=i*TAU/12
				estrella(sin(a)*0.761,cos(a)*0.761,0.097 if i%3==0 else 0.048,0.258)
		"sello":sello()
		"creciente":luna(Vector3.ZERO,1,0,true)
		_:tela(tipo)
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_TEX_UV2]=tipos
	a[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	return m
