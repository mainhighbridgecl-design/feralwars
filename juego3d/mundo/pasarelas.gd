extends RefCounted
## Cada tramo de madera ocupa tres por tres unidades. Mantener la cota, la
## sección y el sentido del paso también junto a los giros diagonales.
const UP:=Vector3.UP
static var material:ShaderMaterial
var malla:=SurfaceTool.new()
var tramo:Vector3
var eje:Vector3
var lado:Vector3
var dados:=RandomNumberGenerator.new()
var cantidad:=0
var estribos:=0

func _init()->void:
	malla.begin(Mesh.PRIMITIVE_TRIANGLES)

func caja(x:float,y:float,z:float,a:float,h:float,b:float,tinte:Color)->void:
	var p:=tramo+eje*x+lado*z+UP*y
	var dimensiones:=[eje*a*.5,UP*h*.5,lado*b*.5]
	for j in 3:
		var r:Vector3=dimensiones[(j+1)%3]
		var s:Vector3=dimensiones[(j+2)%3]
		for d in [-1.,1.]:
			var cara:Vector3=p+dimensiones[j]*d
			var normal:Vector3=dimensiones[j].normalized()*d
			var col:=tinte if normal.y>.5 else tinte.darkened(.28 if normal.y<-.5 else .1)
			var u:=r if r.cross(s).dot(normal)<0. else -r
			for v in [cara-u-s,cara+u-s,cara+u+s,cara-u-s,cara+u+s,cara-u+s]:
				malla.set_normal(normal)
				malla.set_color(col)
				malla.add_vertex(v)

func anexo(m,c:Vector2i,h:int)->bool:
	var l=m._losa_en.get(c)
	return l!=null and int(l[1])==1 and int(l[2])==0 and absi(int(l[0])-h)<=2

func segmento(m,c:Vector2i,y:int)->void:
	cantidad+=1
	var largo:=int(anexo(m,c+Vector2i(3,0),y))+int(anexo(m,c-Vector2i(3,0),y))
	var ancho:=int(anexo(m,c+Vector2i(0,3),y))+int(anexo(m,c-Vector2i(0,3),y))
	eje=Vector3.RIGHT if largo>=ancho else Vector3.BACK
	lado=eje.cross(UP)
	tramo=Vector3(c.x+1.5,y+1.,c.y+1.5)
	dados.seed=hash(c)
	# Bajo las juntas se ve madera oscura, sin huecos hacia el agua.
	caja(0.,-.49,0.,3.,.57,2.98,Color("604136"))
	for i in 7:
		var x:=float(i-3)*3./7.
		var madera:=Color("97603f").lerp(Color("d39258"),dados.randf())
		caja(x,-.115,0.,3./7.-.022,.23,3.,madera)
		for s in [-1.,1.]:
			caja(x,-.153,1.502*s,3./7.-.037,.115,.014,madera.darkened(.29))
			caja(x,.004,s*1.176,.077,.009,.077,Color("5a4640"))
	var hierro:=Color("484359")
	var bronce:=Color("dca557")
	for s in [-1.,1.]:
		caja(0.,-.609,1.316*s,3.,.745,.366,Color("714336"))
		caja(0.,-.902,1.488*s,3.,.096,.046,bronce.darkened(.32))
		for j in [-1.,1.]:
			caja(.986*j,-.602,1.316*s,.196,.785,.388,hierro)
			caja(.986*j,-.598,1.524*s,.114,.144,.044,bronce)
			caja(.986*j,-.303,1.521*s,.209,.056,.049,bronce)
	caja(0.,-.884,0.,.51,.225,2.857,Color("50333a"))
	estribo(m,c,y)

# Buscar el extremo real, incluidos los codos que solo se tocan por
# una esquina. El rebaje queda bajo el nivel de las tablas transitables.
func estribo(m,c:Vector2i,y:int)->void:
	var vecinos:=0
	var dir:=Vector2i.ZERO
	var cota:=0
	for dx in [-3,0,3]:
		for dz in [-3,0,3]:
			var delta:=Vector2i(dx,dz)
			if delta==Vector2i.ZERO:continue
			var q:=c+delta
			if anexo(m,q,y):
				vecinos+=1
				continue
			if dir!=Vector2i.ZERO and dir.length_squared()<=delta.length_squared():continue
			if m._relieve.has(q):
				cota=m._relieve[q].y
			elif m._losa_en.has(q) and int(m._losa_en[q][1])>1:
				var l=m._losa_en[q]
				cota=int(l[0])+int(l[1])
			else:continue
			dir=delta
	if vecinos!=1 or dir==Vector2i.ZERO:return
	estribos+=1
	eje=Vector3(dir.x,0.,dir.y).normalized()
	lado=eje.cross(UP)
	var diagonal:=dir.length_squared()>9
	var apoyo:=1.31 if diagonal else 1.06
	var separacion:=.42 if diagonal else 1.04
	var largo:=2.74 if diagonal else 1.94
	var fondo:=maxf(1.58,float(y+1-cota)+1.09)
	caja(apoyo,-.946,0.,.48,.38,2.*separacion+.46,Color("654332"))
	for s in [-1.,1.]:
		var z:float=s*separacion
		caja(apoyo,-(fondo+.91)*.5,z,.354,fondo-.91,.36,Color("684132"))
		caja(apoyo+largo*.5-.21,-fondo,z,largo,.39,.39,Color("593c38"))
		caja(apoyo,-fondo+.24,z,.396,.18,.406,Color("4b4757"))
		caja(apoyo,-1.16,z,.389,.118,.4,Color("ba8543"))

func terminar(padre:Node3D)->void:
	if cantidad==0:return
	malla.index()
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/patina.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var obj:=MeshInstance3D.new()
	obj.name="Tablones"
	obj.mesh=malla.commit()
	obj.material_override=material
	padre.add_child(obj)
