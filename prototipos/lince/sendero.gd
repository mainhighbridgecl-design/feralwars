extends Node3D
## Pista de exhibición con piedras, hierba y árboles modelados en tres dimensiones.
var azar := RandomNumberGenerator.new()
var st := SurfaceTool.new()

func r(a: float,b: float) -> float:
	return azar.randf_range(a,b)

func tinta(h: String,f:float=1.) -> Color:
	var c:= Color(h)
	return Color(c.r*f,c.g*f,c.b*f)

func tri(a:Vector3,b:Vector3,c:Vector3,color:Color,arriba:Vector3):
	var n:Vector3 = (b-a).cross(c-a).normalized()
	if n.dot(arriba)<0:n = -n
	var m := st
	m.set_normal(n)
	m.set_color(color)
	m.add_vertex(a)
	m.add_vertex(b)
	m.add_vertex(c)

func rueda(c: Vector3,rx: float,rz: float,alto:float, rad:float, k: int, offset:float, ruido:float) -> Array:
	var R:=[]
	for j in k:
		var a:=TAU*j/k+offset
		var factor:=rad*r(1.-ruido,1.+ruido)
		R.append(c+Vector3(rx*cos(a)*factor,alto,rz*sin(a)*factor))
	return R

func roca(c: Vector3, dim:Vector3,t:String,k:=7, ruido:=.14):
	var offset:=r(0,PI)
	var baja:=rueda(c,dim.x,dim.z,-dim.y*.43,.80,k,offset,ruido)
	var media:=rueda(c,dim.x,dim.z,.05*dim.y,1.,k,offset+.10,ruido)
	var alta:=rueda(c,dim.x,dim.z,.68*dim.y,.76,k,offset+.18,ruido)
	var cima:=c+Vector3(.1*dim.x,dim.y,-.09*dim.z)
	for i in k:
		var lado:Vector3 = media[i]+media[i-1]-c*2.
		var tono:=tinta(t,r(.72,.92))
		tri(baja[i],baja[i-1],media[i],tono,lado)
		tri(media[i-1],baja[i-1],media[i],tono,lado)
		tri(media[i],media[i-1],alta[i],tinta(t,r(.86,.96)),lado)
		tri(alta[i-1],media[i-1],alta[i],tinta(t,r(.78,1.)),lado)
		tri(alta[i-1],alta[i],cima,tinta(t,r(.88,1.03)),Vector3.UP)
		if c.y>.9:tri(baja[i-1],baja[i],c-Vector3.UP*.73*dim.y,tinta(t,.65),Vector3.DOWN)

func palo(a:Vector3,b:Vector3,R:float,S:float,h:String,k:=7):
	var eje:=(b-a).normalized()
	var u:=eje.cross(Vector3.FORWARD).normalized()
	var v:=eje.cross(u)
	for i in k:
		var n1:=u*cos(TAU*i/k)+v*sin(TAU*i/k)
		var n2:=u*cos(TAU*(i+1)/k)+v*sin(TAU*(i+1)/k)
		var c:=tinta(h,r(.8,1.))
		tri(a+R*n1,a+R*n2,b+S*n1,c,n1)
		if S>0:tri(b+S*n1,b+S*n2,a+R*n2,c,n2)

func arbol(c:Vector3,esc:float,verde:bool):
	var base:=c + Vector3(0,2.48,0)*esc
	var fondo:="387063" if verde else "b34d20"
	var luz:="82a94e" if verde else "f9ac34"
	palo(c-Vector3.UP*.19,base,.34*esc,.139*esc,"624335")
	for j in 5:
		var dir:=Vector3(cos(j*1.255),0,sin(j*1.255))
		palo(c+.52*esc*Vector3.UP,c+dir*.76*esc,.148*esc,.064*esc,"715039",5)
		var p:=base+(dir*r(.7,1.34)+Vector3.UP*r(.3,1.36))*esc
		palo(base-Vector3.UP*.79*esc,p,.138*esc,.065*esc,"725139")
		roca(p,Vector3(1.28,.91,1.23)*esc,fondo)
		roca(p+Vector3.UP*.51*esc,Vector3(1.18,.81,1.09)*esc,luz)
	roca(base+Vector3.UP*1.45*esc,Vector3(1.61,1.27,1.64)*esc,luz)

func brotes(c:Vector3,a:float,h:String):
	for i in 5:
		var dir:=Vector3(sin(i*1.27),0,cos(i*1.27))
		var b:=c+dir*r(.02,.10)
		var ancho:=dir.cross(Vector3.UP)*.16*a
		tri(b+ancho,b-ancho,b+(dir*r(.12,.74)+Vector3.UP*r(.6,1.35))*a,tinta(h,r(.72,1.05)),Vector3.UP)

func flor(c:Vector3,h:String):
	var cima:=c+Vector3(r(-.05,.05),r(.15,.3),r(-.05,.05))
	palo(c,cima,.009,.005,"618338",3)
	for j in 5:
		var dir:=Vector3(cos(j*1.2566),0,sin(j*1.2566))*.087
		var lado:=dir.cross(Vector3.UP)*.45
		tri(cima-lado*.4,cima+lado*.4,cima+dir+Vector3.UP*.035,tinta(h),Vector3.UP)
	palo(cima,cima+Vector3.UP*.042,.025,0,"ffbe26",5)

func _ready():
	azar.seed=429
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var suelo:=StaticBody3D.new()
	var forma:=CollisionShape3D.new()
	forma.shape=BoxShape3D.new()
	forma.shape.size=Vector3(24,1,128)
	suelo.add_child(forma)
	suelo.position.y=-.5
	add_child(suelo)
	for z in range(-22,66):
		for x in range(-22,22):
			var p:=Vector3(x,-.035,z)
			var v:=Vector3.RIGHT
			var u:=Vector3.BACK
			var color:=tinta("987e58" if absi(x)<2 else "63813d",r(.93,1.07))
			tri(p,p+v,p+v+u,color,Vector3.UP)
			tri(p,p+v+u,p+u,color,Vector3.UP)
	var pavimento:=["9a8870","b7a07d","ac987e","b19e7d","a6947a","ac9b82"]
	for z in range(-37,108):
		for x in range(-3,4):
			if absi(x)>1 and r(0,1)<.45: continue
			var p:=Vector3(x*.765+(z%2)*.27,-.053,z*.587)
			roca(p,Vector3(r(.45,.50),r(.043,.057),r(.365,.415)),pavimento[azar.randi_range(0,5)],7,.065)
	for lado in [-1,1]:
		for j in 21:
			var p:=Vector3(lado*r(12.7 if lado<0 else 7.9,15),0,-18+j*3.85)
			roca(p,Vector3(r(2.,3.4),r(.82,3.3),r(2.,4.)), "548048",9)
			arbol(p,r(.98,1.9),j%4!=0)
		for j in 10:
			var p:=Vector3(lado*r(11.7 if lado<0 else 5.8,13.3 if lado<0 else 8.8),0,-12+j*6.31)
			if lado>0 or j%3!=0:arbol(p,r(.75,1.2),j%2==0)
		for j in 95:
			var p:=Vector3(lado*r(2.94,5.85),0,r(-9,44))
			roca(p,Vector3(r(.11,.82),r(.07,.66),r(.2,.64)),"778381" if j%3==0 else "628e38")
		for j in 600:
			var p:=Vector3(lado*r(1.68,5.18),-.023,r(-10,44))
			brotes(p,r(.11,.31),"7fa94b" if j%2 else "97b54d")
			if j%7==0:
				for l in 4:flor(p+Vector3(r(-.16,.16),0,r(-.17,.17)),["ffecba","f9ba1f","d491ce"][j%3])
		for j in 240:
			var p:=Vector3(lado*r(1.01,2.65),.002,r(-8,42))
			var d:=Vector3(r(-.14,.14),.006,r(-.11,.11))
			var v:=d.cross(Vector3.UP)*.52
			tri(p+d,p-v,p-d,tinta("d08b31"),Vector3.UP)
			tri(p+d,p+v,p-d,tinta("f5b33d"),Vector3.UP)
	for i in range(12):
		var p:=Vector3(-21.+i*4.,.03,r(-21.,-16.))
		roca(p,Vector3(r(3.,6.),r(2.3,6.),r(2.,3.)),"517453",8)
		arbol(p,r(1.05,2.),i%3!=1)
	for i in range(16):
		var p:=Vector3(15.+r(0.,3.),.02,i*3.7-14.)
		roca(p,Vector3(r(4.,7.),r(4.,8.5),r(4.,8.)),"547678",7)
	var h:=MeshInstance3D.new()
	h.mesh=st.commit()
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.albedo_color=Color("c9d0cc")
	mat.roughness=1.
	mat.metallic_specular=.12
	h.material_override=mat
	add_child(h)
	var amb:=WorldEnvironment.new()
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("94cbde")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("c0d7eb")
	env.ambient_light_energy=.46
	env.fog_enabled=true
	env.fog_light_color=Color("b5dae0")
	env.fog_light_energy=1.
	env.fog_mode=Environment.FOG_MODE_DEPTH
	env.fog_depth_begin=6.65
	env.fog_depth_end=28.
	env.fog_depth_curve=1.
	env.fog_density=1.0
	amb.environment=env
	add_child(amb)
	for a in [[-48,-32,"ffe0b1",.83],[-25,142,"ffdf9c",.68],[-35,65,"99caff",.25]]:
		var sol:=DirectionalLight3D.new()
		sol.rotation_degrees=Vector3(a[0],a[1],0)
		sol.light_energy=a[3]
		sol.light_color=Color(a[2])
		sol.shadow_enabled=a[0]==-48
		sol.directional_shadow_max_distance=19.
		sol.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		add_child(sol)
