extends RefCounted
## La fibra recorre Y. Las instancias giran sus ejes para seguir cada pieza.
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var col:=PackedColorArray()
var idx:=PackedInt32Array()
var medio:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func punto(p:Vector3,normal:Vector3,luz:float)->void:
	v.append(p)
	n.append(normal)
	col.append(Color(luz,luz,luz))

func tira()->void:
	var k:=v.size()-4
	idx.append_array(PackedInt32Array([k,k+1,k+3,k,k+3,k+2]))

func veta(normal:Vector3)->void:
	var u:=normal.cross(Vector3.UP)
	var origen:=normal*0.505
	var x:=rng.randf_range(-0.23,0.23)
	var y:=rng.randf_range(-0.3,0.3)
	var nudo:=rng.randf()<0.49
	var inicial:=idx.size()
	if nudo:
		for j in 2:
			for i in 13:
				var t:=TAU*i/12
				var r:=u*(0.071*cos(t)+0.008*sin(2*t))+Vector3.UP*0.041*sin(t)
				for escala in [0.0,0.58] if j==0 else [0.83,1.04]:
					punto(origen+u*x+Vector3.UP*y+r*escala,normal,0.44+j*0.17)
				if i>0:tira()
		medio.append_array(idx.slice(inicial))
	for j in 9:
		var primero:=v.size()
		var a:=-0.39+j*0.097+rng.randf_range(-0.02,0.02)
		var f:=rng.randf_range(10,24)
		var fase:=rng.randf()*TAU
		var tono:=rng.randf_range(0.52,0.79) if j%3 else 1.30
		var w:=rng.randf_range(0.009,0.022)
		var principio:=rng.randf_range(-0.49,-0.35)
		var fin:=rng.randf_range(0.33,0.49)
		for i in 16:
			var t:=i/15.0
			var b:=lerpf(principio,fin,t)
			var curva:=a+0.024*sin(f*b+fase)+0.009*cos(b*41+fase)
			if nudo:
				curva+=signf(a-x)*0.112*exp(-absf(a-x)*6.4-pow((b-y)*13,2))
			var d:=sin(t*PI)*w*(0.86+0.14*cos(39*b))
			for lado in [-1,1]:
				punto(origen+u*clampf(curva+lado*d,-0.44,0.44)+Vector3.UP*b,normal,tono)
			if i>0:tira()

		# La veta intermedia reutiliza seis de las dieciséis muestras originales.
		for i in range(0,15,3):
			var a0:=primero+2*i
			medio.append_array(PackedInt32Array([a0,a0+1,a0+7,a0,a0+7,a0+6]))

func construir(id:int)->ArrayMesh:
	rng.seed=5198+id*101
	var datos:=preload("res://juego3d/mundo/bordes_miraluna.gd").malla("fachada").surface_get_arrays(0)
	v=datos[Mesh.ARRAY_VERTEX].duplicate()
	n=datos[Mesh.ARRAY_NORMAL]
	idx=datos[Mesh.ARRAY_INDEX].duplicate()
	var lejos:=idx.duplicate()
	medio=idx.duplicate()
	for i in v.size():
		# Bisel corto en las puntas de las vigas largas.
		if absf(v[i].y)>0.4:
			v[i].y=signf(v[i].y)*(0.5-(0.5-absf(v[i].y))*0.16)
		col.append(Color.WHITE)
	for normal in [Vector3.LEFT,Vector3.RIGHT,Vector3.BACK,Vector3.FORWARD]:
		veta(normal)
	datos[Mesh.ARRAY_TANGENT]=null
	datos[Mesh.ARRAY_VERTEX]=v
	datos[Mesh.ARRAY_NORMAL]=n
	datos[Mesh.ARRAY_COLOR]=col
	datos[Mesh.ARRAY_INDEX]=idx
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.0035:medio,0.009:lejos})
	return m

static func orientar(t:Transform3D)->Transform3D:
	var eje:=t.basis.get_scale().abs().max_axis_index()
	var b:=t.basis
	if eje==0:t.basis=Basis(-b.y,b.x,b.z)
	if eje==2:t.basis=Basis(b.x,b.z,-b.y)
	return t

static func cerca(c,largo:float,cantidad:int)->void:
	var paso:=largo/cantidad
	for i in cantidad+1:
		var x:=-largo*0.5+i*paso
		c._forma("fachada",x,0.55,0,0.16,1.1,0.16,"925033")
		c._forma("fachada",x,1.09,0,0.192,0.058,0.192,"c5824c")
		c._forma("fachada",x,0.166,0,0.172,0.088,0.172,"473442")
		for y in [0.45,0.90]:
			if i<cantidad:
				c._forma("fachada",x+paso*0.5,y,0,paso-0.148,0.113,0.086,"ae673c" if i%2 else "98532e")
			for s in [-1,1]:
				c._forma("petalo",x,y,s*0.081,0.049,0.049,0.024,"d89a50")

static func mostrador(c,grande:bool)->void:
	var cuenta:=18 if grande else 9
	var z:=3.81 if grande else 0.539
	for i in cuenta:
		var x:=(i-(cuenta-1)*0.5)*(0.24 if grande else 0.238)
		if grande:
			c._forma("fachada",x,0.45,z-0.002,0.229,0.83,0.035,"ad613c" if i%2 else "9b5130")
		for y in [0.15,0.793]:
			c._forma("petalo",x,y,z+0.016 if grande else z,0.041,0.041,0.023,"43313a")
	for y in [0.074,0.844]:
		c._forma("fachada",0,y,z+0.002,4.35 if grande else 2.18,0.073,0.049,"744030")
