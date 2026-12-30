extends RefCounted
## Cuatro siluetas compartidas. Las ramas usan la misma deformación en cada unión.
static var banco := {}
static var material: ShaderMaterial
var rng := RandomNumberGenerator.new()
var vertices := PackedVector3Array()
var normales := PackedVector3Array()
var colores := PackedColorArray()
var uv := PackedVector2Array()
var caras := PackedInt32Array()
var lejos := PackedInt32Array()
var detalle := false
var horizonte := PackedInt32Array()
var distante := PackedInt32Array()

# Solo se toman índices ya existentes. Así se conserva el color, la fase
# del viento y cualquier deformación aplicada al árbol completo.
func anillar(base:int,filas:Array,columnas:int,salto:int)->void:
	for j in range(1,filas.size()):
		for i in range(0,columnas,salto):
			var a:int=base+filas[j-1]*columnas+i
			var b:int=base+filas[j-1]*columnas+(i+salto)%columnas
			var paso:int=(filas[j]-filas[j-1])*columnas
			distante.append_array(PackedInt32Array([a,b,a+paso,b,b+paso,a+paso]))

func perfil_distante(base:int)->void:
	# Dos anillos de cinco lados formados por vértices de la misma copa.
	# Cada masa foliar cierra con sus dos polos. No hay planos hacia la cámara.
	var giro:=[0,2,5,7,10]
	for j in giro.size():
		var a:int=base+12+giro[j]
		var b:int=base+12+giro[(j+1)%giro.size()]
		distante.append_array(PackedInt32Array([a,b,a+24,b,b+24,a+24,base+6,b,a,base+54,a+24,b+24]))

func azar(a:float,b:float)->float:
	return rng.randf_range(a,b)

func dir(a:float)->Vector3:
	return Vector3(cos(a),0,sin(a))

func punto(p:Vector3,n:Vector3,c:Color,flex:=0.0)->void:
	vertices.append(p)
	normales.append(n.normalized())
	colores.append(c)
	uv.append(Vector2(flex,0))

func tri(a:int,b:int,c:int)->void:
	caras.append(a)
	caras.append(b)
	caras.append(c)
	if not detalle:
		lejos.append(a)
		lejos.append(b)
		lejos.append(c)

func rama(a:Vector3,b:Vector3,r:float,s:float,lados:=7)->void:
	var desde:=caras.size()
	var eje := (b-a).normalized()
	var u := eje.cross(Vector3.FORWARD if abs(eje.z)<0.85 else Vector3.RIGHT).normalized()
	var v := eje.cross(u)
	var inicio := vertices.size()
	for i in lados:
		var ang := TAU*i/lados
		var n := cos(ang)*u+sin(ang)*v
		var tono := Color("50313a").lerp(Color("956047"),azar(0.0,0.75))
		punto(a-eje*r*0.3+n*r,n,tono)
		punto(b+eje*s*0.3+n*s,n,tono)
	for i in lados:
		var k := inicio+2*i
		var j := inicio+2*((i+1)%lados)
		tri(k,k+1,j)
		tri(j,k+1,j+1)
	if r>0.025:
		horizonte.append_array(caras.slice(desde))
		if r>=0.06:
			# Tres o cuatro costillas bastan para mantener las bifurcaciones.
			var muestras:=4 if r>=0.12 else 3
			for i in muestras:
				var k:=inicio+2*roundi(float(i*lados)/muestras)
				var j:=inicio+2*(roundi(float((i+1)*lados)/muestras)%lados)
				distante.append_array(PackedInt32Array([k,k+1,j,j,k+1,j+1]))

func hoja(p:Vector3,e:Vector3,w:float,c:Color,f:=1.0)->void:
	var u := e.cross(Vector3.UP).normalized()*w
	var n := Vector3.UP.lerp(e.normalized(),0.32).normalized()
	var i := vertices.size()
	if p.y > 1.0:
		# Pétalo redondeado y estrecho en la base.
		var punta := p+e+Vector3.UP*w*0.32
		punto(p,n,c.darkened(0.08))
		punto(p+e*0.38+u*0.92,n,c,f*0.35)
		punto(punta-e*0.24+u*0.82,n,c,f*0.78)
		punto(punta+u*0.33,n,c.lightened(0.12),f)
		punto(punta-u*0.33,n,c.lightened(0.12),f)
		punto(punta-e*0.24-u*0.82,n,c,f*0.78)
		punto(p+e*0.38-u*0.92,n,c,f*0.35)
		for k in range(1,6):
			tri(i,i+k,i+k+1)
		return
	punto(p,n,c.darkened(0.16),0.0)
	punto(p+e*0.47+u,n,c,f*0.5)
	punto(p+e+Vector3.UP*w*0.48,n,c.lightened(0.12),f)
	punto(p+e*0.47-u,n,c,f*0.5)
	tri(i,i+1,i+2)
	tri(i,i+2,i+3)

# Fuste continuo con estrías que se retuercen y ensanchan hacia las raíces.
func tronco(a:Vector3,b:Vector3,c:Vector3)->void:
	var centros:=[Vector3.ZERO,a*0.28,a*0.64,a,a.lerp(b,0.47),b,b.lerp(c,0.54),c]
	var radios:=[0.41,0.321,0.267,0.246,0.231,0.224,0.211,0.188]
	var k:=vertices.size()
	for j in centros.size():
		for i in 32:
			var ang:=TAU*i/32.0+j*0.052+0.09*sin(j*1.3+i*0.6)
			var estria:=0.5+0.5*sin(i*2.16+0.36*j)
			var r:float=radios[j]*(0.904+0.15*estria+0.046*cos(5.0*ang))
			var tono:=Color("432838").lerp(Color("975947"),estria*0.79+azar(0.0,0.13))
			punto(centros[j]+dir(ang)*r,dir(ang+0.17*cos(i*2.16+j*0.36)),tono)
			if j>0:
				var x:=k+(j-1)*32+i
				var y:=k+(j-1)*32+(i+1)%32
				tri(x,y,x+32)
				tri(y,y+32,x+32)
	horizonte.append_array(caras)
	anillar(k,[0,1,3,5,7],32,4)
	detalle=true
	for i in 68:
		var anillo:=rng.randi_range(1,6)
		var u:=azar(0.12,0.87)
		var centro:Vector3=centros[anillo].lerp(centros[anillo+1],u)
		var radio:=lerpf(radios[anillo],radios[anillo+1],u)
		var ang:=azar(0,TAU)
		var d:=dir(ang)
		var q:=centro+d*radio*1.015
		var e:=dir(ang+PI/2)*azar(0.023,0.071)+Vector3.UP*azar(-0.012,0.012)
		var l:=vertices.size()
		var tono:=Color("b97d64") if i%3 else Color("3a1e2b")
		for v in [q-e,q+Vector3.UP*0.009,q+e,q-Vector3.UP*0.007]:
			punto(v,d,tono)
		tri(l,l+1,l+2)
		tri(l,l+2,l+3)
	detalle=false

func flor(p:Vector3,normal:Vector3,tam:float,tono:Color)->void:
	var n:=normal.normalized()
	var u:=n.cross(Vector3.UP if absf(n.y)<0.94 else Vector3.RIGHT).normalized()
	var v:=n.cross(u)
	var k:=vertices.size()
	punto(p,n,Color("e09643"),0.26)
	for i in 5:
		var a:=i*TAU/5.0
		var eje:=(cos(a)*u+sin(a)*v)*tam
		var lado:=n.cross(eje)
		var q:=p+n*tam*0.23
		var l:=vertices.size()
		punto(q+eje*0.71-lado*0.41,n,tono,0.48)
		punto(q+eje*1.04,n,tono.lightened(0.13),0.58)
		punto(q+eje*0.71+lado*0.41,n,tono,0.48)
		tri(k,l+1,l)
		tri(k,l+2,l+1)

var verde := false

func racimo(p:Vector3,r:float)->void:
	var tono:=(Color("155844") if verde else Color("c33769")).lerp(Color("86bd43") if verde else Color("ffb9cf"),clampf((p.y-2.6)*0.29+azar(-0.13,0.20),0.09,0.96))
	var inicio:=vertices.size()
	var fase:=azar(0,TAU)
	var forma:=Vector3(1.03,0.54,0.96)*r
	for j in 5:
		for i in 12:
			var a:=TAU*i/12.0+j*0.18
			var t:=-1.32+j*0.66
			var n:=dir(a)*cos(t)+Vector3.UP*sin(t)
			var escala:=0.92+0.12*sin(4*a+fase)+azar(-0.105,0.088)
			var luz:=clampf(0.13+n.y*0.47+azar(-0.13,0.16),0,0.72)
			var color:=tono.lerp(Color("d7e880") if verde else Color("ffe3dc"),luz).darkened(maxf(0,-n.y)*0.22)
			# Variación local de matiz sin alterar semillas ni ejes de las ramas.
			var sombra:=0.5+0.5*cos(a*3.0+fase+t*3.2)
			color=color.lerp(Color("146854") if verde else Color("a52c62"),0.27*sombra*(1.0-luz))
			var borde:=0.051*sin(a*7.0+t*2.8+fase)+0.043*sin(a*3.0-fase)
			punto(p+n*forma*(escala+borde),n,color)
			uv[uv.size()-1].y=1.0
	for j in 4:
		for i in 12:
			var k:=inicio+12*j+i
			var l:=inicio+12*j+(i+1)%12
			tri(k,l,k+12)
			tri(l,l+12,k+12)
	for j in range(1,11):
		tri(inicio,inicio+j+1,inicio+j)
		tri(inicio+48,inicio+48+j,inicio+49+j)
	# Tres anillos más ligeros para las vistas lejanas.
	for i in range(0,12,2):
		var k:=inicio+i
		var l:=inicio+(i+2)%12
		for salto in [0,24]:
			horizonte.append_array(PackedInt32Array([k+salto,l+salto,k+24+salto,l+salto,l+24+salto,k+24+salto]))
		if i>0 and i<10:
			horizonte.append_array(PackedInt32Array([inicio,l,k,inicio+48,k+48,l+48]))
	perfil_distante(inicio)
	# Cada brote parte de un vértice de la copa.
	for j in 39:
		detalle=j>=6
		var k:=inicio+(j*23)%60
		var q:=vertices[k]
		var n:=normales[k]
		var a:=atan2(n.z,n.x)
		var punta:=q+(n+dir(a)*0.36)*r*azar(0.08,0.16)
		var c:=colores[k].lerp(Color("d3ed70") if verde else Color("fff1e7"),azar(0.1,0.65))
		if j%5==0:
			rama(q-n*0.065,punta,0.014,0.006,3)
			hoja(punta,dir(a-0.78)*r*0.18-Vector3.UP*0.042,0.049,Color("3e803e") if verde else Color("873957"))
		else:
			hoja(q,punta-q+dir(a+1.3)*0.071,0.063,c)
		if j%2==0 and not verde:
			flor(punta,n+dir(a)*0.39,azar(0.061,0.112),c)
		else:
			hoja(q,dir(a-0.62)*r*0.24+Vector3.UP*azar(-0.12,0.08),0.072,tono)
	detalle=false

func suelo()->void:
	for i in 7:
		var d := dir(i*TAU/7+azar(-0.16,0.16))
		var fin := d*azar(0.46,0.69)+Vector3.UP*0.091
		rama(Vector3.UP*0.32,fin,0.135,0.049)
		rama(fin,fin+d*0.18-Vector3.UP*0.08,0.054,0.009)
	for i in 96:
		detalle = i>35
		var p := dir(i*2.4)*azar(0.38,0.82)+Vector3.UP*0.023
		var color := Color("22634c").lerp(Color("b4cd54"),azar(0.04,0.92))
		for j in 6:
			hoja(p,dir(azar(0,TAU))*azar(0.08,0.25)+Vector3.UP*azar(0.09,0.38),azar(0.018,0.055),color,0.52)
		if i%3==0:
			var q := p+Vector3.UP*azar(0.22,0.38)
			rama(p,q,0.008,0.005,3)
			for j in 5:
				hoja(q,dir(j*TAU/5.0)*0.081+Vector3.UP*0.034,0.032,Color("ffcf46") if i%2 else Color("fff7df"),0.14)
	detalle=false

func ajustar_copa()->void:
	# Las variantes urbanas conservan sus proporciones.
	pass

func crear(variante:int)->ArrayMesh:
	rng.seed=32891+variante*739
	var incl := dir(azar(0,TAU))
	var a := incl*0.12+Vector3.UP*0.78
	var b := incl*0.065+Vector3.UP*1.48
	var c := incl*0.33+Vector3.UP*2.19
	tronco(a,b,c)
	suelo()
	for i in 11:
		var ang := 2.399*i+variante*1.38
		var d := dir(ang)
		var arranque := b.lerp(c,0.38+i*0.054)
		var radio := azar(1.48,2.04) if i<7 else azar(0.32,1.07)
		var altura := 3.19+i*0.206+azar(-0.24,0.28)
		var fin := d*radio+Vector3.UP*altura+incl*0.19
		var nudo := arranque.lerp(fin,0.44)+dir(ang+1.5)*0.19-Vector3.UP*0.16
		var horquilla := nudo.lerp(fin,0.52)+dir(ang-1.5)*0.14
		rama(arranque,nudo,0.123,0.085)
		rama(nudo,horquilla,0.091,0.062)
		rama(horquilla,fin,0.067,0.029)
		racimo(fin,azar(0.76,1.03))
		for lado in [-1,1]:
			var punta := fin+dir(ang+lado*1.28)*azar(0.57,0.95)-Vector3.UP*azar(0.16,0.64)
			var medio := horquilla.lerp(punta,0.64)-Vector3.UP*0.11
			rama(horquilla,medio,0.045,0.029,5)
			rama(medio,punta,0.031,0.012,5)
			racimo(punta,azar(0.46,0.71))
	ajustar_copa()
	var datos := []
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=vertices
	datos[Mesh.ARRAY_NORMAL]=normales
	datos[Mesh.ARRAY_COLOR]=colores
	datos[Mesh.ARRAY_TEX_UV]=uv
	datos[Mesh.ARRAY_INDEX]=caras
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.036:lejos,0.11:horizonte,0.196:distante})
	return m

func plantar(padre:Node3D,pos:Vector3,alto:int,roble:=false)->void:
	verde=roble
	var semilla := hash(Vector2i(pos.x,pos.z))
	var variante := posmod(semilla,4)+(4 if verde else 0)
	if not banco.has(variante):
		banco[variante]=crear(variante)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/cerezo.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var arbol := MeshInstance3D.new()
	arbol.name="Roble" if verde else "Cerezo"
	arbol.mesh=banco[variante]
	arbol.material_override=material
	arbol.transform=Transform3D(Basis(Vector3.UP,semilla%71*0.089).scaled_local(Vector3(1,alto/6.0,1)),pos)
	arbol.extra_cull_margin=0.38
	padre.add_child(arbol)
