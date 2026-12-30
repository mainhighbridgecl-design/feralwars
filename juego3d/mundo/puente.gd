extends RefCounted
## Tablero del acceso oeste. Eje X de avance, fibra transversal en Z.
var rng:=RandomNumberGenerator.new()
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var col:=PackedColorArray()
var idx:=PackedInt32Array()
var lejos:=PackedInt32Array()
const MADERA:=["ad6036","be7846","c58451","a96038","bc7141","cb8950","b16a40"]

func punto(p:Vector3,c:Color,normal:=Vector3.UP)->void:
	v.append(p)
	n.append(normal)
	col.append(c)

func banda(k:int)->void:
	idx.append_array(PackedInt32Array([k,k+1,k+3,k,k+3,k+2]))

func anillo(p:Vector3,a:float,b:float,fraccion:float,c:Color)->void:
	if fraccion==0:
		var k:=v.size()
		for i in 10:
			var t:=i*TAU/10
			punto(p+Vector3(a*cos(t),0,b*sin(t)),c)
			if i>=2:
				idx.append_array(PackedInt32Array([k,k+i-1,k+i]))
		return
	for i in 17:
		var t:=i*TAU/16
		var radio:=Vector3(a*(cos(t)+0.16*sin(2*t+p.z)),0,b*sin(t))
		punto(p+radio*fraccion,c)
		punto(p+radio,c)
		if i>0:banda(v.size()-4)

func tabla(x:float,inicio:float,fin:float)->void:
	var h:=rng.randf_range(0.038,0.046)
	var base:=Color(MADERA[rng.randi_range(0,MADERA.size()-1)])
	var z:=(inicio+fin)*0.5
	var largo:=(fin-inicio)*0.5-0.009
	var ancho:=0.18
	var p:=Vector3(x,h,z)
	var k:=v.size()
	for lado in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
		var r:=Vector3(lado.x*ancho,0,lado.y*largo)
		punto(p+r-Vector3.UP*(h-0.004),base.darkened(0.56))
		punto(p+r-Vector3.UP*0.011,base.darkened(0.19))
		punto(p+r-Vector3(lado.x,0,lado.y)*0.013,base.lightened(0.065))
	for i in 4:
		var a:=k+3*i
		var b:=k+3*((i+1)%4)
		for j in 2:
			idx.append_array(PackedInt32Array([a+j,b+j,b+j+1,a+j,b+j+1,a+j+1]))
	var tapa:=PackedInt32Array([k+2,k+5,k+8,k+2,k+8,k+11])
	idx.append_array(tapa)
	lejos.append_array(tapa)
	var nucleo:=Vector3(rng.randf_range(-0.055,0.055),0.002,rng.randf_range(-largo*0.6,largo*0.6))
	var nudo:=rng.randf()<0.42
	if nudo:
		var escala:=0.88+0.28*sin(z*23+x*8)
		for i in 3:
			anillo(p+nucleo,(0.017+i*0.012)*escala,(0.044+i*0.032)*escala,0.0 if i==0 else 0.83,base.darkened(0.49-i*0.09))
	for j in 13:
		var u:=-0.146+j*0.024+rng.randf_range(-0.005,0.005)
		var fase:=rng.randf()*TAU
		var f:=rng.randf_range(2,7)
		var ancho_veta:=rng.randf_range(0.002,0.009)
		var tono:=base.darkened(rng.randf_range(0.12,0.32)) if j%3 else base.lightened(0.17)
		var desde:=-largo+0.035+rng.randf()*0.38
		var hasta:=largo-0.035-rng.randf()*0.36
		for i in 23:
			var t:=i/22.0
			var s:=lerpf(desde,hasta,t)
			var curva:=u+0.007*sin(f*s+fase)+0.003*cos(12*s+fase)
			if nudo:
				var d:=u-nucleo.x
				curva+=signf(d)*0.061*exp(-pow((s-nucleo.z)/0.19,2)-absf(d)*19)
			var w:=ancho_veta*sin(t*PI)*(0.8+0.2*sin(s*12+fase))
			for signo in [-1,1]:
				punto(p+Vector3(curva+w*signo,0.0015,s),tono)
			if i>0:banda(v.size()-4)
	for signo in [-1,1]:
		for lado in [-1,1]:
			var q:=p+Vector3(lado*0.098,0.003,signo*(largo-0.098))
			anillo(q,0.027,0.027,0.0,Color("513021"))
			anillo(q+Vector3.UP*0.001,0.019,0.019,0.0,Color("38343a"))
			anillo(q+Vector3.UP*0.002,0.013,0.013,0.0,Color("958675"))

func montar(c)->void:
	rng.seed=9456
	c._marco3(-79.5,0,0.5)
	c._forma("mortero",0,0.002,0,9,0.003,9,"412620")
	for i in 24:
		var cortes:=[-4.5,-1.5,1.5,4.5] if i%2==0 else [-4.5,-2.25,0.75,4.5]
		for j in 3:
			tabla(-4.3125+i*0.375,cortes[j],cortes[j+1])
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.036:lejos})
	var material:=StandardMaterial3D.new()
	material.vertex_color_use_as_albedo=true
	material.roughness=0.88
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	var piso:=MeshInstance3D.new()
	piso.mesh=m
	piso.name="TablonesOeste"
	piso.material_override=material
	piso.position=Vector3(-79.5,0,0.5)
	piso.visibility_range_end=95
	c.add_child(piso)
	for s in [-1,1]:
		c._forma("fachada",0,-0.165,s*4.52,9,0.42,0.22,"613825")
		c._forma("fachada",0,0.108,s*4.4,9,0.15,0.23,"834328")
		c._forma("fachada",-0.5,0.964,s*4.4,8.14,0.092,0.16,"a35b30")
		for i in 6:
			var x:=-4.5+1.6*i
			c._forma("fachada",x,0.49,s*4.4,0.21,1.23,0.21,"814527")
			for y in [0.24,0.91]:
				c._forma("fachada",x,y,s*4.4,0.23,0.117,0.23,"38323a")
				c._forma("bola",x,y,s*4.28,0.062,0.062,0.031,"c48a48")
			c._forma("fachada",x,1.11,s*4.4,0.254,0.082,0.254,"54312a")
			c._forma("fachada",x,1.162,s*4.4,0.222,0.035,0.222,"be7841")
			if i==0 or i==4:
				c._forma("suave_cil",x,1.234,s*4.4,0.302,0.132,0.302,"432438")
				c._forma("suave_cil",x,1.308,s*4.4,0.355,0.043,0.355,"db9e4d")
				c._forma("bola",x,1.514,s*4.4,0.312,0.408,0.312,"ffdf8c",true)
				c._forma("suave_cono",x,1.753,s*4.4,0.483,0.183,0.483,"31516b")
				c._forma("bola",x,1.863,s*4.4,0.098,0.106,0.098,"f9c05f")
