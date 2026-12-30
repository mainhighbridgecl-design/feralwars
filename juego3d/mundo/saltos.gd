extends "res://juego3d/mundo/basamento.gd"
## De la lámina del foso (14) al lago (3). El agua visible no añade cuerpos.
## Coordenada longitudinal en segundos. En caída libre h=h0-g*t²/2.
const G:=9.8
const LAGO:=3.0
const NIVEL:=14.0
const FRENTE:=Vector3(-0.724,0,0.689)
const CAUCE:=Rect2i(135,504,9,18)
const CANAL:=Rect2i(144,528,3,9)
static var cristal:ShaderMaterial
static var mineral:ShaderMaterial

func guardar(padre:Node3D,nombre:String,centro:Vector3,es_agua:bool)->void:
	if es_agua:
		if cristal==null:
			cristal=ShaderMaterial.new()
			cristal.shader=preload("res://juego3d/mundo/cascada.gdshader")
			cristal.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		material=cristal
	else:
		if mineral==null:
			mineral=ShaderMaterial.new()
			mineral.shader=preload("res://juego3d/mundo/cantil.gdshader")
			mineral.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
		material=mineral
	instalar(padre,nombre,centro,96.0)
	# El padre del trozo está en el origen mundial, a diferencia de la capital.
	var nodo:=padre.get_node(NodePath(nombre)) as MeshInstance3D
	nodo.position=centro
	if es_agua:
		nodo.extra_cull_margin=2.8
		nodo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# El mismo punto y la misma normal unen el remanso a la cortina.
static func cresta(a:float,interior:bool)->Vector3:
	if interior:
		return Vector3(143.39+0.19*sin(a*2.17)+0.18*cos(a*3.7),14,528.0+a)
	var z:=512.68+a*0.975+0.29*sin(2.13*a)+0.34*sin(0.85*a)
	return Vector3(134.63+a,14,z)

static func rapidez(a:float,interior:bool)->float:
	if interior:return 1.58+0.24*cos(a*1.4)+0.081*sin(7.7*a)
	return 1.88+0.48*cos(1.3*a+0.21)+0.13*sin(4.1*a+0.43)

static func chorro(a:float,t:float,interior:bool)->Vector3:
	var p:=cresta(a,interior)
	var frente:Vector3=-X if interior else FRENTE
	var lat:=U.cross(frente)
	var paso:=t*rapidez(a,interior)
	return p+frente*paso+lat*(0.105*t*sin(a*3.1))-U*0.5*G*t*t

func dato(p:Vector3,dir:Vector3,ancho:float,reloj:float,canal:float,orla:float,tono:=0.7)->void:
	v.append(p)
	n.append(dir)
	uv.append(Vector2(ancho,reloj))
	c.append(Color(canal,orla,tono,1))

func cuadricula(k:int,stride:int)->void:
	tri(k-stride-1,k-stride,k)
	tri(k-stride-1,k,k-1)

func lamina(interior:bool)->void:
	var cortes:=63
	var filas:=8 if interior else 26
	var ancho:=9.0 if interior else 9.37
	for j in filas+1:
		var u:=float(j)/filas
		for i in cortes+1:
			var a:=ancho*i/cortes
			var fin:=cresta(a,interior)
			var inicio:=Vector3(147,14,528+a) if interior else Vector3(134.63+a,14,504.0)
			var p:=inicio.lerp(fin,u)
			var reloj:=-(1.0-u)*inicio.distance_to(fin)/rapidez(a,interior)
			var distancia:=minf(a,ancho-a)
			if not interior:
				distancia=minf(distancia,Vector2(p.x-145.6,p.z-508.1).length()-3.83)
			dato(p,U,a,reloj,0.0,1.0-smoothstep(0.02,0.77,distancia),0.6 if interior else 0.0)
			if i>0 and j>0:cuadricula(v.size()-1,cortes+1)

func cortina(primero:float,ultimo:float,interior:bool,adelanto:=0.0)->void:
	var divisiones:=maxi(4,ceili(13*(ultimo-primero)))
	var filas:=23
	var frente:Vector3=-X if interior else FRENTE
	var base:=v.size()
	for j in filas+1:
		var t:=float(j)*1.548/filas
		for i in divisiones+1:
			var a:=lerpf(primero,ultimo,float(i)/divisiones)
			var p:=chorro(a,t,interior)+frente*adelanto*t
			var velocidad:=rapidez(a,interior)
			var normal:=(frente*G*t+U*velocidad).normalized()
			var canto:=minf(a-primero,ultimo-a)
			var vol:=0.5+0.24*sin(a*4.34+0.47)+0.21*cos(a*11.37)
			dato(p,normal,a,t,0.25,1.0-smoothstep(0.0,0.213,canto),vol if adelanto==0 else 1.0)
			if i>0 and j>0:cuadricula(v.size()-1,divisiones+1)
	if adelanto>0:return
	# Grosor de la lámina en los bordes libres. Se afina al aumentar la velocidad.
	for lado in [0,divisiones]:
		for j in filas+1:
			var k:int=base+j*(divisiones+1)+lado
			var t:=uv[k].y
			var f:=U.cross(frente)*(-1 if lado==0 else 1)
			dato(v[k],f,uv[k].x,t,0.25,0.94,0.74)
			dato(v[k]-frente*(0.28-0.11*t)-U*0.097,f,uv[k].x,t,0.25,0.13,0.21)
			if j>0:cuadricula(v.size()-1,2)

# Espuma volumétrica en la base, con lóbulos asimétricos y borde sumergido.
func espuma(centro:Vector3,radio:float,alto:float)->void:
	var fase:=azar(0,TAU)
	var k:=v.size()
	var pasos:=11
	dato(centro+U*alto,U,fase,0,0.52,0.86)
	for j in 4:
		var grado:float=[0.41,0.79,1.42,1.97][j]
		for i in pasos:
			var a:=i*TAU/pasos+fase
			var d:=(X*cos(a)+Z*sin(a))*sin(grado)
			var r:=radio*(1+0.16*sin(3*a+fase)+0.09*cos(5*a+fase))
			var p:=centro+d*r+U*alto*cos(grado)
			dato(p,(d+U*cos(grado)).normalized(),fase,j/3.0,0.52,1.0-j*0.29)
		for i in pasos:
			var q:=k+1+j*pasos+i
			var l:=k+1+j*pasos+((i+1)%pasos)
			if j==0:tri(k,q,l)
			else:
				tri(q-pasos,l-pasos,l)
				tri(q-pasos,l,q)

# La cara superior de cada gota sigue una parábola, sin proceso por partícula.
func gota(p:Vector3,f:Vector3)->void:
	var alt:=azar(0.26,1.92)
	var angulo:=atan2(-f.z,f.x)+azar(-1.72,1.72)
	var fase:=azar(0,1)
	var r:=azar(0.018,0.056)
	var k:=v.size()
	for q in [U*1.63,X,Z,-X,-Z,-U*1.66]:
		dato(p+q*r,q.normalized(),angulo,alt,0.95,fase,0.7)
	for i in 4:
		var j:=k+1+(i+1)%4
		tri(k,k+1+i,j)
		tri(k+5,j,k+1+i)

func salto(primero:float,ultimo:float,interior:bool)->void:
	nivel=0
	cortina(primero,ultimo,interior)
	var ancho:=ultimo-primero
	var f:Vector3=-X if interior else FRENTE
	if ancho>1.7:
		nivel=1
		for l in 3:
			var a:=lerpf(primero,ultimo,0.16+0.29*l)
			cortina(a,a+azar(0.047,0.116),interior,azar(0.07,0.33))
	for i in ceili(ancho*6):
		var a:=azar(primero,ultimo)
		var p:=chorro(a,sqrt(2*(NIVEL-LAGO)/G),interior)
		nivel=0 if i%2==0 else 1
		espuma(p+f*azar(-0.87,0.55)-U*0.014,azar(0.47,1.04),azar(0.33,0.92))
		nivel=1 if i%2 else 2
		espuma(p+f*azar(0.65,1.57),azar(0.35,0.82),azar(0.11,0.35))
		for j in 5:
			nivel=1 if j==0 else 2
			gota(p+f*azar(-0.19,0.6),f)
	nivel=0

func caidas(padre:Node3D,interior:bool)->void:
	rng.seed=27221 if interior else 27222
	lamina(interior)
	if interior:
		salto(0.07,1.32,true)
		salto(1.89,7.12,true)
		salto(7.88,8.83,true)
		guardar(padre,"SaltoDelArco",Vector3(143,9,532),true)
	else:
		salto(0.16,2.04,false)
		salto(2.83,7.12,false)
		salto(7.95,9.31,false)
		guardar(padre,"SaltoDelBosque",Vector3(137,9,516),true)
