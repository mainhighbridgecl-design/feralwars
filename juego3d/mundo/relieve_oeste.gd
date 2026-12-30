extends RefCounted
## Piezas del acceso occidental. Coordenadas de dibujo en el mapa de Miraluna.
## Cada conjunto se entrega como una superficie con tres niveles de detalle.
const CENTRO:=Vector3(219,15,499)
const U:=Vector3.UP
const X:=Vector3.RIGHT
const Z:=Vector3.BACK
enum {PIEDRA, ROBLE, METAL, VIDRIO, HOJA, FLOR}
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()
var uv:=PackedVector2Array()
var idx:=PackedInt32Array()
var media:=PackedInt32Array()
var larga:=PackedInt32Array()
var nivel:=0
var rng:=RandomNumberGenerator.new()
var material:ShaderMaterial

func azar(a:float,b:float)->float:
	return rng.randf_range(a,b)

func punto(p:Vector3,normal:Vector3,tono:Color,tipo:int,flex:=0.0)->void:
	v.append(p)
	n.append(normal)
	c.append(tono)
	uv.append(Vector2(tipo,flex))

func tri(a:int,b:int,d:int)->void:
	# Godot usa giro horario en la cara exterior.
	if (v[b]-v[a]).cross(v[d]-v[a]).dot(n[a])>0.0:
		var temp:=b
		b=d
		d=temp
	idx.append(a)
	idx.append(b)
	idx.append(d)
	if nivel<=1:
		media.append(a)
		media.append(b)
		media.append(d)
	if nivel==0:
		larga.append(a)
		larga.append(b)
		larga.append(d)

func cara(a:Vector3,b:Vector3,d:Vector3,e:Vector3,frente:Vector3,tono:Color,tipo:int)->void:
	var k:=v.size()
	var normal:=(b-a).cross(e-a).normalized()
	if normal.dot(frente)<0.0:normal=-normal
	if normal.is_zero_approx():return
	punto(a,normal,tono,tipo)
	punto(b,normal,tono,tipo)
	punto(d,normal,tono,tipo)
	punto(e,normal,tono,tipo)
	tri(k,k+1,k+2)
	tri(k,k+2,k+3)

func liston(a:Vector3,b:Vector3,ancho:float,fondo:float,frente:Vector3,tono:Color,tipo:=ROBLE)->void:
	var eje:=(b-a).normalized()
	var t:=eje.cross(frente).normalized()*(ancho*0.5)
	var f:=frente*(fondo*0.5)
	cara(a-t+f,b-t+f,b+t+f,a+t+f,frente,tono,tipo)
	cara(a-t-f,b-t-f,b+t-f,a+t-f,-frente,tono.darkened(0.18),tipo)
	for lado in [-1,1]:
		var w:Vector3=t*lado
		cara(a+w-f,b+w-f,b+w+f,a+w+f,w,tono.darkened(0.11),tipo)
	cara(a-t-f,a+t-f,a+t+f,a-t+f,-eje,tono.darkened(0.20),tipo)
	cara(b-t-f,b+t-f,b+t+f,b-t+f,eje,tono,tipo)

func perfil(a:Vector3,b:Vector3,r:float,s:float,tono:Color,tipo:=METAL,lados:=6)->void:
	var eje:=(b-a).normalized()
	var t:=eje.cross(U if absf(eje.y)<0.94 else Z).normalized()
	var f:=eje.cross(t)
	var base:=v.size()
	for j in lados:
		var ang:=TAU*j/lados
		var normal:=t*cos(ang)+f*sin(ang)
		punto(a+normal*r,normal,tono,tipo)
		punto(b+normal*s,normal,tono,tipo)
	for j in lados:
		var k:=base+j*2
		var l:=base+((j+1)%lados)*2
		tri(k,l,k+1)
		tri(l,l+1,k+1)

func hoja(p:Vector3,d:Vector3,frente:Vector3,w:float,tono:Color,tipo:=HOJA)->void:
	var t:=d.cross(frente).normalized()
	var k:=v.size()
	var a:=(frente+U*0.5).normalized()
	var b:=p+d*0.39
	punto(p,a,tono.darkened(0.45),tipo)
	punto(b-t*w,(a-t*0.49).normalized(),tono.darkened(0.16),tipo,0.41)
	punto(b+frente*w*0.58,a,tono.lightened(0.09),tipo,0.45)
	punto(b+t*w,(a+t*0.49).normalized(),tono,tipo,0.42)
	punto(p+d,a,tono.lightened(0.15),tipo,0.93)
	tri(k,k+1,k+2)
	tri(k,k+2,k+3)
	tri(k+1,k+2,k+4)
	tri(k+3,k+2,k+4)

func instalar(ciudad:Node3D,nombre:String,centro:Vector3,alcance:float)->void:
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/acceso_oeste.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	for i in v.size():v[i]-=centro
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	var niveles:={}
	if media.size()<idx.size() and not media.is_empty():niveles[0.012]=media
	if larga.size()<media.size() and not larga.is_empty():niveles[0.034]=larga
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],niveles)
	var nodo:=MeshInstance3D.new()
	nodo.mesh=malla
	nodo.name=nombre
	nodo.material_override=material
	nodo.position=centro-CENTRO
	nodo.visibility_range_end=alcance
	nodo.extra_cull_margin=0.18
	ciudad.add_child(nodo)
	v.clear()
	n.clear()
	c.clear()
	uv.clear()
	idx.clear()
	media.clear()
	larga.clear()
	nivel=0
