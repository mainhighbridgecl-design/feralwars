extends RefCounted
## Decoración dispersa de zonas secas. Una sola superficie por sector.
## Las marcas del atlas son de clase 3 y no forman parte del suelo.
const UP:=Vector3.UP
static var material:ShaderMaterial
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var col:=PackedColorArray()
var uv:=PackedVector2Array()
var idx:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func poner(p:Vector3,normal:Vector3,tinte:Color,flex:=0.)->int:
	var i:=v.size()
	v.append(p)
	n.append(normal.normalized())
	col.append(tinte)
	uv.append(Vector2(flex,0.))
	return i

func cara(a:int,b:int,c:int)->void:
	idx.append_array(PackedInt32Array([a,b,c]))

func agave(p:Vector3)->void:
	var alto:=rng.randf_range(.76,1.04)
	var giro:=rng.randf()*TAU
	var verde:=Color("316658").lerp(Color("728948"),rng.randf())
	for i in 23:
		# La espiral exterior se abre hacia la arena. El centro queda erguido.
		var t:=float(i)/22.
		var a:=giro+i*2.39996+rng.randf_range(-.113,.113)
		var r:=Vector3(cos(a),0.,sin(a))
		var lado:=r.cross(UP)
		var eje:=(UP*(.20+.57*t)+r*(.64-.56*t))*alto*rng.randf_range(.86,1.07)
		var normal:=lado.cross(eje).normalized()
		var tono:=verde.lightened(.035+.2*t+rng.randf_range(.0,.1))
		var ancho:=rng.randf_range(.066,.091)*(1.-.49*t)*alto
		var base:=p+r*(.071-.054*t)-UP*.021
		var k:=poner(base,normal,verde.darkened(.47))
		for j in 2:
			var u:=.34 if j==0 else .69
			var centro:=base+eje*u+normal*(.14*u*(1.-u))
			var borde:=ancho*(1. if j==0 else .71)
			var centro_tono:=tono.darkened(.31) if j==0 else tono
			var f:=u*u*.18
			poner(centro+normal*borde*.55-lado*borde,normal+lado*.48,centro_tono.lightened(.11),f)
			poner(centro,normal,centro_tono,f)
			poner(centro+normal*borde*.55+lado*borde,normal-lado*.48,centro_tono.lightened(.13),f)
		poner(base+eje,normal,tono.lerp(Color("e2c482"),.57),.19)
		cara(k,k+1,k+2)
		cara(k,k+2,k+3)
		for j in [1,2]:
			cara(k+j,k+j+3,k+j+1)
			cara(k+j+1,k+j+3,k+j+4)
		cara(k+4,k+7,k+5)
		cara(k+5,k+7,k+6)

func canto(p:Vector3,tono:Color,escala:float)->void:
	var rot:=rng.randf()*TAU
	var altura:=rng.randf_range(.34,.63)*escala
	var perfil:=Vector3(rng.randf_range(.48,.61),0.,rng.randf_range(.32,.5))*escala
	var k:=v.size()
	var arriba:=p+UP*altura+Vector3(.082,0.,-.014)*escala
	for i in 7:
		var a:=rot+(i+rng.randf_range(-.14,.14))*TAU/7.
		var radial:=Vector3(cos(a),0.,sin(a))
		var d:=perfil*radial*rng.randf_range(.86,1.08)
		poner(p+d*.83-UP*.045,radial,tono.darkened(.42))
		poner(p+d+UP*altura*rng.randf_range(.3,.65),radial+UP*.18,tono.darkened(rng.randf()*.17))
		poner(arriba+d*rng.randf_range(.43,.76)-UP*altura*rng.randf_range(.045,.26),radial*.5+UP,tono.lightened(.09))
	var cima:=poner(arriba,UP,tono.lightened(.15))
	for i in 7:
		var a:=k+3*i
		var b:=k+3*((i+1)%7)
		for j in 2:
			cara(a+j,b+j,a+j+1)
			cara(a+j+1,b+j,b+j+1)
		cara(a+2,b+2,cima)

func detalle(pos:Vector3,lado:float,color:Color,mundo)->bool:
	# La caliza clara es otro adorno del desierto y el cañón.
	if is_equal_approx(lado,.6) and color==Color8(240,232,210):
		var c:=Vector2i(floori(pos.x),floori(pos.z))
		var zona:int=mundo.zona_en(c)
		if zona>=0 and mundo.zonas[zona].id in ["c_desierto","c_canon"]:
			var base:=pos+Vector3(.3,-.034,.3)
			rng.seed=hash(base)
			canto(base,Color("e3c397"),.71)
			var giro:=rng.randf()*TAU
			canto(base+Vector3(cos(giro),0.,sin(giro))*.34,Color("c69c71"),.29)
			return true
	var planta:=is_equal_approx(lado,.7) and color==Color8(90,150,70)
	if not planta and not (lado==1. and color in [Color8(196,160,100),Color8(176,140,90)]):return false
	var centro:=pos+Vector3(lado*.5,0.,lado*.5)
	rng.seed=hash(centro)
	if planta:
		agave(centro)
	else:
		canto(centro,color,1.)
		var a:=rng.randf()*TAU
		canto(centro+Vector3(cos(a),0.,sin(a))*.52,color.darkened(.14),.47)
	return true

func terminar(padre:Node3D)->void:
	if v.is_empty():return
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_TEX_UV]=uv
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/pradera.gdshader")
		preload("res://juego3d/mundo/viento_miraluna.gd").registrar(material)
	var obj:=MeshInstance3D.new()
	obj.mesh=malla
	obj.name="Secano"
	obj.material_override=material
	obj.extra_cull_margin=.08
	padre.add_child(obj)
