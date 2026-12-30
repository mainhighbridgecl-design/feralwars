extends RefCounted
## Mallas visuales unitarias compartidas por los lotes de Miraluna.
static var _cache := {}

static func malla(tipo: String) -> Mesh:
	if _cache.has(tipo):
		return _cache[tipo]
	if tipo == "tronco":
		var cilindro := CylinderMesh.new()
		cilindro.top_radius = 0.42
		cilindro.bottom_radius = 0.58
		cilindro.height = 1.0
		cilindro.radial_segments = 20
		cilindro.rings = 1
		_cache[tipo] = cilindro
		return cilindro
	# Superficie redondeada con normales continuas incluso entre las caras.
	if tipo=="petalo":
		# Pétalo de cerezo con dos lóbulos, escotadura y nervio bajo.
		var contorno:=[Vector2(-0.5,0.),Vector2(-0.21,-0.19),Vector2(0.11,-0.36),Vector2(0.32,-0.341),Vector2(0.49,-0.22),Vector2(0.51,-0.11),Vector2(0.408,0.),Vector2(0.51,0.11),Vector2(0.49,0.22),Vector2(0.32,0.341),Vector2(0.11,0.36),Vector2(-0.21,0.19)]
		var v:=PackedVector3Array([Vector3(0.054,-0.055,0.)])
		var n:=PackedVector3Array([Vector3.UP])
		var uv:=PackedVector2Array([Vector2(0.554,0.5)])
		var tri:=PackedInt32Array()
		for i in contorno.size():
			var q:Vector2=contorno[i]
			v.append(Vector3(q.x,q.x*q.x*0.39+q.y*q.y*0.83,q.y))
			n.append(Vector3(-0.78*q.x,1.,-1.66*q.y).normalized())
			uv.append(q+Vector2(0.5,0.5))
			tri.append_array(PackedInt32Array([0,i+1,1+(i+1)%contorno.size()]))
		var ar:=[]
		ar.resize(Mesh.ARRAY_MAX)
		ar[Mesh.ARRAY_VERTEX]=v
		ar[Mesh.ARRAY_NORMAL]=n
		ar[Mesh.ARRAY_TEX_UV]=uv
		ar[Mesh.ARRAY_INDEX]=tri
		var flor:=ArrayMesh.new()
		flor.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar)
		_cache[tipo]=flor
		return flor
	if tipo == "flor":
		var esfera := SphereMesh.new()
		esfera.radius = 0.5
		esfera.height = 1.0
		esfera.radial_segments = 16 if tipo == "flor" else 8
		esfera.rings = 9 if tipo == "flor" else 4
		var datos := esfera.surface_get_arrays(0)
		var puntos: PackedVector3Array = datos[Mesh.ARRAY_VERTEX]
		var normales: PackedVector3Array = datos[Mesh.ARRAY_NORMAL]
		if tipo == "flor":
			for i in puntos.size():
				var n := puntos[i].normalized()
				var onda := sin(n.x*4.2+n.z*1.8)*cos(n.y*4.6-n.z*2.8)
				puntos[i] *= 1.14 + onda*0.065
				normales[i] = (n+Vector3(0.0,0.065*onda,0.0)).normalized()
		datos[Mesh.ARRAY_VERTEX] = puntos
		datos[Mesh.ARRAY_NORMAL] = normales
		var resultado := ArrayMesh.new()
		# Reutilizar los mismos vértices con menos triángulos a distancia.
		var lod := {}
		if tipo == "flor" and puntos.size() == 187:
			var ids := PackedInt32Array()
			for fila in range(0,10,2):
				for columna in range(0,16,2):
					var a: int = fila*17+columna
					ids.append_array(PackedInt32Array([a,a+2,a+34,a+2,a+36,a+34]))
			lod[0.048] = ids
		resultado.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],lod)
		_cache[tipo] = resultado
		return resultado
	var radio := float({"bisel":0.155,"farol":0.31,"fachada":0.06,"arco":0.14,"teja":0.11}.get(tipo,0.12))
	var interior := 0.5 - radio
	var pasos := [-0.5,-interior,interior,0.5]
	if tipo != "fachada":
		var medio := interior + radio*0.41421356
		pasos = [-0.5,-medio,-interior,interior,medio,0.5]
	var largo := pasos.duplicate()
	if tipo == "arco":
		for i in range(1,24):
			largo.append(lerpf(-interior,interior,i/24.0))
		largo.sort()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var k := pasos.size()
	var vertice := -1
	for eje in [Vector3.RIGHT,Vector3.LEFT,Vector3.UP,Vector3.DOWN,Vector3.BACK,Vector3.FORWARD]:
		var u: Vector3 = Vector3.RIGHT if eje.y != 0 else Vector3.UP
		var v: Vector3 = eje.cross(u)
		var ancho_v := largo if v.z != 0.0 else pasos
		var ancho_u := largo if u.z != 0.0 else pasos
		var columnas := ancho_u.size()
		for j in ancho_v.size():
			for i in columnas:
				var p: Vector3 = eje*0.5 + u*ancho_u[i] + v*ancho_v[j]
				var centro := p.clamp(-Vector3.ONE*interior,Vector3.ONE*interior)
				var normal := (p-centro).normalized()
				var q := centro + normal*radio
				if tipo == "arco":
					# Curva del remate sobre el puente. El piso permanece horizontal.
					q.y += 2.4*(1.0-4.0*q.z*q.z)
					normal = Vector3(normal.x,normal.y,normal.z+19.2*q.z*normal.y).normalized()
				elif tipo == "teja":
					var ancho := 0.53-0.94*q.y
					normal = Vector3(normal.x/ancho,normal.y+0.94*q.x*normal.x/ancho,normal.z).normalized()
					q.x *= ancho
				st.set_normal(normal)
				st.add_vertex(q)
				vertice += 1
				if i>0 and j>0:
					var fin := vertice
					for indice in [fin-columnas-1,fin-1,fin,fin-columnas-1,fin,fin-columnas]:
						st.add_index(indice)
	var datos_malla := st.commit_to_arrays()
	var niveles := {}
	if tipo != "arco" and tipo != "farol" and tipo != "teja":
		var lejano := PackedInt32Array()
		for cara in 6:
			var a := cara*k*k
			var fin := a+k*k-1
			lejano.append_array(PackedInt32Array([a,fin-k+1,fin,a,fin,a+k-1]))
		niveles[radio*0.46] = lejano
	var base := ArrayMesh.new()
	base.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos_malla,[],niveles)
	_cache[tipo] = base
	return _cache[tipo]
