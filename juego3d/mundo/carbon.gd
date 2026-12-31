extends Node3D
## Superficie única, con suelo y límites de lava construidos por sector.
## El signo de UV2.x indica qué lado de la orilla ocupa la lava.
const AREA:=Rect2i(1152,528,168,168)
const SECTORES:=Rect2i(48,22,7,7)
const LADO:=281
const SALTOS:=40
const PASO:=.6
const ASTRAVA=preload("res://juego3d/mundo/astrava.gd")
var malla:PackedVector3Array
var orilla:PackedVector2Array
var sectores:=0

func poner_calidad(n:int)->void:
	$Hito_volcan/AstravaCalima.visible=n<2

func iniciar()->void:
	name="Carbon49"
	ASTRAVA.montar(Vector2i(51,25),self)
	var datos:Array=$Hito_volcan/AstravaCaldera.mesh.surface_get_arrays(0)
	malla=datos[Mesh.ARRAY_VERTEX]
	orilla=datos[Mesh.ARRAY_TEX_UV2]
	assert(malla.size()==LADO*LADO and orilla.size()==malla.size())

## Interpolar en el mismo triángulo que usa la malla, incluida su diagonal.
func leer(p:Vector2)->Vector2:
	var v:=(p-Vector2(AREA.position))/PASO
	var x:=clampi(floori(v.x),0,LADO-2)
	var z:=clampi(floori(v.y),0,LADO-2)
	var i:=x+LADO*z
	var j:=i+1+LADO
	var u:=clampf(v.x-x,0.,1.)
	var w:=clampf(v.y-z,0.,1.)
	var k:=i+1 if u>=w else i+LADO
	var a:=1.-maxf(u,w)
	var b:=minf(u,w)
	var c:=absf(u-w)
	return Vector2(a*malla[i].y+b*malla[j].y+c*malla[k].y,a*orilla[i].x+b*orilla[j].x+c*orilla[k].x)

func celda(c:Vector2i)->Vector2:
	return leer(Vector2(c)+Vector2(.5,.5))

static func _forma(padre:Node3D,nombre:String,v:PackedVector3Array)->void:
	if v.is_empty():return
	var cuerpo:=StaticBody3D.new()
	cuerpo.name=nombre
	var forma:=ConcavePolygonShape3D.new()
	forma.backface_collision=true
	forma.set_faces(v)
	var cs:=CollisionShape3D.new()
	cs.shape=forma
	cuerpo.add_child(cs)
	padre.add_child(cuerpo)

func _corte(i:int,j:int)->Vector3:
	return malla[i].lerp(malla[j],orilla[i].x/(orilla[i].x-orilla[j].x))

func _triangulo(i:int,j:int,k:int,piso:PackedVector3Array,muros:PackedVector3Array)->void:
	piso.append(malla[i])
	piso.append(malla[j])
	piso.append(malla[k])
	var a:=orilla[i].x>0.
	var b:=orilla[j].x>0.
	var c:=orilla[k].x>0.
	if a==b and a==c:return
	var p:=_corte(i,j) if a!=b else _corte(i,k)
	var q:=_corte(j,k) if b!=c else _corte(i,k)
	if Vector2(p.x-q.x,p.z-q.z).length_squared()<.00000001:return
	_pared(p-Vector3.UP*.35,q-Vector3.UP*.35,p+Vector3.UP*10.,q+Vector3.UP*10.,muros)

static func _pared(a:Vector3,b:Vector3,c:Vector3,d:Vector3,caras:PackedVector3Array)->void:
	if absf(c.y-a.y)>.0001:
		caras.append(a)
		caras.append(b)
		caras.append(c)
	if absf(d.y-b.y)>.0001:
		caras.append(c)
		caras.append(b)
		caras.append(d)

## Coser el perímetro con la columna vecina y partir la cara si cambia el signo del desnivel.
func _borde(mundo,inicio:int,paso:int,dir:Vector2,caras:PackedVector3Array)->void:
	var y:=0.
	for s in SALTOS:
		var i:=inicio+s*paso
		var a:=malla[i]
		var b:=malla[i+paso]
		if s%5==0:
			var vecino:=Vector2(a.x,a.z)+dir*.5+Vector2(b.x-a.x,b.z-a.z)*2.5
			y=mundo.superficie(Vector2i(vecino.floor()))
		var c:=Vector3(a.x,y,a.z)
		var d:=Vector3(b.x,y,b.z)
		if (a.y-y)*(b.y-y)<0.:
			var mitad:=a.lerp(b,(y-a.y)/(b.y-a.y))
			_pared(a,mitad,c,mitad,caras)
			_pared(mitad,b,mitad,d,caras)
		else:_pared(a,b,c,d,caras)

func montar(mundo,t:Vector2i,nodo:Node3D)->void:
	sectores+=1
	show()
	var local:=(t-SECTORES.position)*SALTOS
	var primero:=local.y*LADO+local.x
	var piso:=PackedVector3Array()
	var muros:=PackedVector3Array()
	var falda:=PackedVector3Array()
	for z in SALTOS:
		for x in SALTOS:
			var i:=primero+LADO*z+x
			_triangulo(i,i+1,i+1+LADO,piso,muros)
			_triangulo(i,i+1+LADO,i+LADO,piso,muros)
	if local.x==0:_borde(mundo,primero,LADO,Vector2.LEFT,falda)
	if local.y==0:_borde(mundo,primero,1,Vector2.UP,falda)
	if local.x+SALTOS==LADO-1:_borde(mundo,primero+SALTOS,LADO,Vector2.RIGHT,falda)
	if local.y+SALTOS==LADO-1:_borde(mundo,primero+LADO*SALTOS,1,Vector2.DOWN,falda)
	if not falda.is_empty():
		piso.append_array(falda)
		var st:=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_color(Color("453939"))
		st.set_uv(Vector2.ZERO)
		st.set_uv2(Vector2.ZERO)
		for p in falda:st.add_vertex(p)
		st.generate_normals()
		var obj:=MeshInstance3D.new()
		obj.name="BordeCarbon"
		obj.mesh=st.commit()
		obj.material_override=ASTRAVA.materiales["AstravaTalla"]
		nodo.add_child(obj)
	_forma(nodo,"SueloCarbon",piso)
	_forma(nodo,"LimiteLava",muros)
	var centros:=[]
	for x in 8:
		for z in 8:
			var c:=t*8+Vector2i(x,z)
			var dato:=celda(c*3+Vector2i.ONE)
			if dato.y>0.:continue
			centros.append(c)
			mundo._suelo_contacto[c]=dato.x
	nodo.set_meta("pisos_contacto",centros)
