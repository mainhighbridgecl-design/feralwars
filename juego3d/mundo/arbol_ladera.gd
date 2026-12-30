extends "res://juego3d/mundo/cerezo.gd"
## Las ocho variantes exteriores no comparten claves con el arbolado urbano.
func plantar_exterior(padre:Node3D,pos:Vector3,alto:int,roble:bool)->void:
	# El generador heredado reserva las claves 0–7. Banco propio para la ladera.
	verde=roble
	var semilla:=hash(Vector2i(pos.x,pos.z))
	var variante:=posmod(semilla,4)+(4 if verde else 0)
	# Se conserva la base del cerezo de la curva. La copa se abre al oeste
	# para despejar la visual hacia el sello, sin tocar la variante compartida.
	var curva:=not verde and Vector2i(pos.x,pos.z)==Vector2i(130,487)
	var clave:=(200 if curva else 100)+variante
	if not banco.has(clave):
		if curva:
			giro_curva=Basis(Vector3.UP,semilla%71*0.089)
			curvar=true
			banco[clave]=crear(variante)
		else:banco[clave]=crear(variante)
	if material==null:
		material=ShaderMaterial.new()
		material.shader=preload("res://juego3d/mundo/cerezo.gdshader")
		material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	var arbol:=MeshInstance3D.new()
	arbol.name="Roble" if verde else "Cerezo"
	arbol.mesh=banco[clave]
	arbol.material_override=material
	arbol.transform=Transform3D(Basis(Vector3.UP,semilla%71*0.089).scaled_local(Vector3(1,alto/6.0,1)),pos)
	arbol.extra_cull_margin=0.38
	padre.add_child(arbol)

var giro_curva:=Basis.IDENTITY
var curvar:=false

# Se ajustan las posiciones antes de construir la malla. Las ramas y sus
# brotes ya están unidos, y los tres niveles usan los mismos vértices.
func ajustar_copa()->void:
	if not curvar:return
	var inv:=giro_curva.transposed()
	var lateral:=Vector3(0.794,0,-0.608)
	var empuje:=Vector3(-1.53,1.32,0.83)
	for i in vertices.size():
		var p:=giro_curva*vertices[i]
		if p.y<0.85:continue
		var x:=p.dot(lateral)
		var a:=smoothstep(0.85,4.25,p.y)
		var b:=smoothstep(-1.35,1.49,x)
		var r:=smoothstep(1.45,2.92,p.y)
		var s:=1.0-smoothstep(3.84,5.6,p.y)
		vertices[i]=inv*(p+empuje*a*(0.42+0.58*b)+Vector3.UP*(0.77*b*r*s))
		var dx:=pendiente(-1.35,1.49,x)*(empuje*a*0.58+Vector3.UP*(0.77*r*s))
		var dy:=empuje*pendiente(0.85,4.25,p.y)*(0.42+0.58*b)
		dy+=Vector3.UP*(0.77*b*(pendiente(1.45,2.92,p.y)*s-r*pendiente(3.84,5.6,p.y)))
		var derivada:=Basis(Vector3.RIGHT+dx*lateral.x,Vector3.UP+dy,Vector3.BACK+dx*lateral.z)
		normales[i]=inv*(derivada.inverse().transposed()*(giro_curva*normales[i])).normalized()

static func pendiente(a:float,b:float,x:float)->float:
	var t:=clampf((x-a)/(b-a),0.0,1.0)
	return 6*t*(1.0-t)/(b-a)

func tronco(a:Vector3,b:Vector3,c:Vector3)->void:
	var pasos:=32
	var base:=vertices.size()
	var centros:=[Vector3.ZERO,a,b,c]
	var radios:=[0.46,0.27,0.232,0.185]
	var fase:=azar(0,TAU)
	var oscuro:=Color("422923") if verde else Color("4c2933")
	var claro:=Color("ac754b") if verde else Color("aa6453")
	for j in 25:
		var seg:=mini(j/8,2)
		var t:=(j-8*seg)/8.0
		var centro:Vector3=centros[seg].lerp(centros[seg+1],t)
		var r:=lerpf(radios[seg],radios[seg+1],1.0-pow(1.0-t,2.6) if seg==0 else t)
		for i in pasos:
			var ang:=i*TAU/pasos+sin(j*0.32+i*0.6)*0.036+j*0.008
			var surco:=sin(ang*12+sin(ang*4+j*0.32)+fase)
			var pliegue:=0.069*surco+0.046*sin(ang*5+fase)
			var tono:=oscuro.lerp(claro,clampf(0.45+0.29*surco+azar(-0.11,0.12),0,1))
			if j<5:tono=tono.lerp(Color("596237"),0.56*(1.0-j*0.2)*maxf(0.0,cos(ang*3+fase)))
			punto(centro+dir(ang)*r*(1+pliegue),dir(ang+0.19*cos(ang*12+fase)),tono)
			if j>0:
				var k:=base+(j-1)*pasos+i
				var l:=base+(j-1)*pasos+(i+1)%pasos
				tri(k,l,k+pasos)
				tri(l,l+pasos,k+pasos)
	anillar(base,[0,4,8,16,24],pasos,4)
	# Fuste simplificado a distancia.
	for j in range(0,24,4):
		for i in range(0,pasos,2):
			var k:=base+j*pasos+i
			var l:=base+j*pasos+(i+2)%pasos
			horizonte.append_array(PackedInt32Array([k,l,k+128,l,l+128,k+128]))
	detalle=true
	# Las fisuras siguen las propias filas del tronco y terminan en punta.
	for i in 74:
		var col:=rng.randi_range(0,31)
		var fila:=rng.randi_range(0,21)
		var largo:=mini(24-fila,rng.randi_range(2,7))
		var color:=oscuro.darkened(0.29) if i%4 else claro
		var ancho:=azar(0.005,0.019)
		for j in largo+1:
			var k:=base+(fila+j)*pasos+col
			var radial:=normales[k]
			var lado:=radial.cross(Vector3.UP)
			var p:=vertices[k]+radial*0.004
			var w:=ancho*sin(PI*(j+0.07)/(largo+0.14))
			var u:=vertices.size()
			punto(p-lado*w,radial,color)
			punto(p+lado*w,radial,color)
			if j>0:
				tri(u-2,u-1,u)
				tri(u-1,u+1,u)
	detalle=false
	# Dos bifurcaciones secundarias, con ramillas y hojas colgantes.
	for i in 2:
		var d:=dir(fase+i*3.4)
		var ini:=b.lerp(c,0.52+0.31*i)
		var medio:=ini+d*0.63+Vector3.UP*0.34
		var fin:=medio+d*0.58+Vector3.UP*0.53
		rama(ini,medio,0.13,0.086,9)
		rama(medio,fin,0.091,0.051,7)
		for lado in [-1,1]:
			var punta:Vector3=fin+d*0.55+d.cross(Vector3.UP)*lado*0.37+Vector3.UP*0.19
			rama(fin,punta,0.056,0.018,6)
			racimo(punta,azar(0.48,0.66))

func hoja(p:Vector3,e:Vector3,w:float,c:Color,f:=1.0)->void:
	if p.y<1.0 or not verde:
		super.hoja(p,e,w,c,f)
		return
	var u:=e.cross(Vector3.UP).normalized()*w
	var medio:=p+e*0.48
	var punta:=p+e*1.38-Vector3.UP*w*0.65
	var k:=vertices.size()
	punto(p,Vector3.UP,c.darkened(0.24))
	punto(medio+u,Vector3.UP,c.darkened(0.14),0.53*f)
	punto(medio+Vector3.UP*w*0.46,Vector3.UP,c.lightened(0.12),0.57*f)
	punto(medio-u,Vector3.UP,c,0.53*f)
	punto(punta,Vector3.UP,c.lightened(0.06),f)
	for t in [[0,1,2],[2,1,4],[0,2,3],[3,2,4]]:
		tri(k+t[0],k+t[1],k+t[2])
