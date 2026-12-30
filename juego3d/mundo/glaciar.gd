extends RefCounted
## Relieve del Glaciar Bigote Blanco. Solo sustituye caras visibles de las
## columnas con nieve, manteniendo la altura de apoyo en el centro de cada tapa.
const AREA:=Rect2i(810,-333,324,513)
const LADOS:=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
static var material:ShaderMaterial
var ruido:=FastNoiseLite.new()
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var tintes:=PackedColorArray()
var uv:=PackedVector2Array()
var idx:=PackedInt32Array()
var mapa:={}
var muestras:={}
var rng:=RandomNumberGenerator.new()
var cotas:={}
var mundo
var cantidad:=0

func _init()->void:
	ruido.seed=634127
	ruido.frequency=1.0
	ruido.fractal_octaves=2
	ruido.fractal_gain=.39

func altura(c:Vector2i)->int:
	if mapa.has(c):return int(mapa[c])
	if not cotas.has(c):cotas[c]=int(mundo.superficie(c+Vector2i.ONE))
	return int(cotas[c])

func punto(pos:Vector3,normal:Vector3,tono:Color,cubierta:float,ao:float)->int:
	var i:=v.size()
	v.append(pos)
	n.append(normal)
	tintes.append(tono)
	uv.append(Vector2(cubierta,ao))
	return i

# Claves de media unidad en espacio mundial. Ambos sectores calculan la misma
# posición y la misma normal sin depender de la dirección de la carga.
func vertice(k:Vector3i)->int:
	if muestras.has(k):return muestras[k]
	var p:=Vector3(k)*.5
	var o:=Vector2i(floori(k.x/6.0)*3,floori(k.z/6.0)*3)
	var resto:=Vector2i(k.x-2*o.x,k.z-2*o.y)
	var dx:=1 if resto.x>=3 else -1
	var dz:=1 if resto.y>=3 else -1
	var ax:=mini(resto.x,6-resto.x)
	var az:=mini(resto.y,6-resto.y)
	var u:=.5 if ax==0 else (.225 if ax==1 else (.063 if ax==2 else 0.))
	var w:=.5 if az==0 else (.225 if az==1 else (.063 if az==2 else 0.))
	var e:=Vector2i(3*dx,0)
	var f:=Vector2i(0,3*dz)
	var a:=float(mapa.get(o,-1))
	var b:=float(mapa.get(o+e,-1)) if u>0. else a
	var c:=float(mapa.get(o+f,-1)) if w>0. else a
	var d:=float(mapa.get(o+e+f,-1)) if u*w>0. else minf(b,c)
	# Al tocar agua, caminos y otros materiales el borde permanece anclado.
	var union:=minf(minf(a,b),minf(c,d))<0.
	var terreno:=maxf(maxf(a,b),maxf(c,d))
	var fondo:=minf(minf(a,b),minf(c,d))
	var desnivel:=terreno-fondo
	var rellano:=absf(terreno-p.y)<.01
	var pie:=absf(fondo-p.y)<.01
	var l:=clampf(a-p.y,-.8,.8)
	var r:=clampf(b-p.y,-.8,.8)
	var t:=clampf(c-p.y,-.8,.8)
	var s:=clampf(d-p.y,-.8,.8)
	var pend:=Vector2(lerpf(l-r,t-s,w)*dx*u,lerpf(l-t,r-s,u)*dz)
	var normal:=Vector3(pend.x,0.017,pend.y)
	if rellano or pie:normal.y=.50
	if desnivel<=1.01:
		normal.y=1.14
	elif desnivel<2.1:
		normal.y=.57 if pie or rellano else .29
	if normal.length_squared()<.00001:normal=Vector3.UP
	var tapa:=1.0 if rellano or pie else 0.0
	if desnivel<1.1:tapa=1.0
	elif p.y>terreno-.62:tapa=maxf(tapa,.38)
	var ao:=1.-0.29*clampf(terreno-p.y,0.,1.)*(1. if pie else .25)*smoothstep(.6,2.6,desnivel)
	if union and (ax+az)>0 and (ax>0 and az>0):
		normal=Vector3.UP
		ao=1.0
		tapa=1.0
	var direccion:=Vector3.ZERO
	if not union and not (ax==3 and az==3):
		var fx:=ruido.get_noise_3dv(p*Vector3(.31,.22,.31))
		var fz:=ruido.get_noise_3dv(p*Vector3(.33,.25,.33)+Vector3(12.,-23.,87.))
		var rizo:=ruido.get_noise_3dv(p*.52+Vector3(1.5,1.1,2.6))
		var orilla:=1.-smoothstep(.0,3.,float(mini(ax,az)))
		var talud:=lerpf(lerpf(l,r,u),lerpf(t,s,u),w)
		var empuje:=clampf(talud*1.94,-.79,.79)
		direccion=Vector3(fx*.48+empuje*pend.x,0.,fz*.48+empuje*pend.y)*orilla
		if desnivel>=1.5:
			var faceta:=ruido.get_noise_3dv(p*Vector3(.185,.08,.185)+Vector3(65.,17.,5.))
			direccion+=normal.normalized()*clampf(.4*faceta+.16*rizo,-.15,.31)*orilla
		direccion.y=clampf(talud*(.92+.15*rizo),-.43,.43)+.152*rizo*orilla
		if desnivel<1.1:
			direccion.y=clampf(talud*1.06,-.44,.44)+.09*rizo*orilla
		if desnivel<.01:direccion.y=.11*rizo*orilla
		if ax==0 or az==0:
			direccion.y+=.039*fx
		if not rellano and not pie:
			direccion.y*=.37
	var i:=punto(p+direccion,normal.normalized(),Color.WHITE,tapa,ao)
	muestras[k]=i
	return i

func cara(a:int,b:int,c:int,d:int)->void:
	if v[a].distance_squared_to(v[d])<v[b].distance_squared_to(v[c]):
		idx.append_array(PackedInt32Array([a,b,d,a,d,c]))
	else:
		idx.append_array(PackedInt32Array([a,b,c,c,b,d]))

func panel(inicio:Vector3i,eje:Vector3i,bajada:Vector3i,alto:int)->void:
	var tabla:=PackedInt32Array()
	tabla.resize(7*(alto+1))
	for j in alto+1:
		for i in 7:
			var k:=j*7+i
			tabla[k]=vertice(inicio+eje*i+bajada*j)
			if i*j>0:cara(tabla[k-8],tabla[k-7],tabla[k-1],tabla[k])

# Las venas de roca se anclan a las paredes. La nieve forma una visera
# irregular en las juntas altas. Los carámbanos nacen de la propia cornisa.
func roca(base:Vector3,eje:Vector3,fuera:Vector3,h:float)->void:
	var inicio:=v.size()
	var radio:=rng.randf_range(.59,1.13)
	var sesgo:=rng.randf_range(-.49,.49)
	var alto:=rng.randf_range(.5,.82)*minf(2.9,h)
	var tono:=Color("b3b1be").lerp(Color("d8edf6"),rng.randf())
	var fase:=rng.randf_range(-.3,.3)
	for nivel in 5:
		var t:float=[0.,.24,.79,.91,1.][nivel]
		var escala:float=[.76,1.,.73,.67,.28][nivel]
		var centro:=base+Vector3.UP*(t*alto-.24)+eje*(sesgo*t)-fuera*(.18+.22*t)
		for j in 7:
			var a:=TAU*j/7.+fase
			var dir:=eje*cos(a)+fuera*sin(a)
			var punto_roca:=centro+(eje*cos(a)*radio+fuera*sin(a)*.45)*escala*rng.randf_range(.83,1.11)
			punto_roca.y+=rng.randf_range(-.048,.048)
			var normal:=(dir+Vector3.UP*(.07 if nivel<3 else .9)).normalized()
			var hielo:=0.0 if nivel<3 else (.44 if nivel==3 else 1.)
			punto(punto_roca,normal,tono if nivel<4 else Color.WHITE,hielo,0.83 if nivel<2 else 1.)
		if nivel>0:
			for j in 7:
				var k:=inicio+(nivel-1)*7+j
				var b:=inicio+(nivel-1)*7+(j+1)%7
				cara(k,b,k+7,b+7)
	var centro_final:=punto(base+Vector3.UP*(alto-.19)+eje*sesgo-fuera*.4,Vector3.UP,Color.WHITE,1.,1.)
	for j in 7:
		idx.append_array(PackedInt32Array([centro_final,inicio+28+j,inicio+28+(j+1)%7]))

func carambano(base:Vector3,largo:float,fuera:Vector3)->void:
	var inicio:=v.size()
	var radio:=clampf(largo*.126,.026,.099)
	var tono:=Color("95c9e8").lerp(Color("ebfaff"),rng.randf())
	for j in 5:
		var a:=TAU*j/5.
		var dir:=Vector3(cos(a),0.,sin(a))
		punto(base+dir*radio,dir,tono,2.,.76)
		punto(base+dir*radio*.57-Vector3.UP*largo*.34+fuera*.022,dir,tono,2.,.94)
	var punta:=punto(base+fuera*rng.randf_range(.014,.084)-Vector3.UP*largo,Vector3.DOWN,Color.WHITE,2.,1.)
	for j in 5:
		var k:=inicio+j*2
		var b:=inicio+((j+1)%5)*2
		cara(k,b,k+1,b+1)
		idx.append_array(PackedInt32Array([k+1,b+1,punta]))

func estrato(origen:Vector3i,eje:Vector3i,fuera:Vector3i,salto:int)->void:
	rng.seed=hash(Vector4i(origen.x,origen.y,origen.z,fuera.x+2*fuera.z))
	var frente:=Vector3(fuera)
	var rumbo:=Vector3(eje)
	if rng.randf()<.25:
		var k:=rng.randi_range(1,5)
		var centro:=v[vertice(origen+eje*k-Vector3i.UP*salto*2)]
		roca(centro,rumbo,frente,salto)
		if rng.randf()<.42:roca(centro+rumbo*.72,rumbo,frente,salto*.57)
	if rng.randf()>.41:return
	var posicion:=rng.randf_range(.6,3.4)
	var largo:=rng.randf_range(.48,.94)
	for j in rng.randi_range(3,8):
		if posicion>=5.85:break
		var inicio:=origen+eje*floori(posicion)
		var p:=v[vertice(inicio)].lerp(v[vertice(inicio+eje)],fposmod(posicion,1.))
		var q:=v[vertice(inicio+Vector3i.DOWN)].lerp(v[vertice(inicio+eje+Vector3i.DOWN)],fposmod(posicion,1.))
		var ancla:=p.lerp(q,.62)+frente*.02+Vector3.UP*.057
		carambano(ancla,largo*rng.randf_range(.35,1.14),frente)
		posicion+=rng.randf_range(.19,.47)

func celda(c:Vector2i,h:int)->void:
	cantidad+=1
	var medio:=Vector3i(c.x*2+3,h*2,c.y*2+3)
	panel(medio-Vector3i(3,0,3),Vector3i.RIGHT,Vector3i.BACK,6)
	for lado in LADOS:
		var vecino:Vector2i=c+lado*3
		var salto:=h-altura(vecino)
		if salto<=0:continue
		var eje:=Vector3i(lado.y,0,-lado.x)
		var fuera:=Vector3i(lado.x,0,lado.y)
		var origen:=medio+(fuera-eje)*3
		panel(origen,eje,Vector3i.DOWN,salto*2)
		if salto>=2 and mapa.has(vecino):estrato(origen,eje,fuera,salto)

func montar(m,nodo:Node3D,rect:Rect2i,tabla:Dictionary)->void:
	mundo=m
	mapa=tabla
	for z in range(rect.position.y,rect.end.y,3):
		for x in range(rect.position.x,rect.end.x,3):
			var c:=Vector2i(x,z)
			if mapa.has(c):celda(c,int(mapa[c]))
	if idx.is_empty():return
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=tintes
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_INDEX]=idx
	var malla:=ArrayMesh.new()
	malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/glaciar.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var obj:=MeshInstance3D.new()
	obj.name="Glaciar"
	obj.mesh=malla
	obj.material_override=material
	nodo.add_child(obj)
