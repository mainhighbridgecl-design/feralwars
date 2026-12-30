extends RefCounted
## Cubiertas normalizadas. Una malla por perfil, con faldones continuos a distancia.
var vertices:=PackedVector3Array()
var normales:=PackedVector3Array()
var colores:=PackedColorArray()
var indices:=PackedInt32Array()
var lejos:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func cara(a:Vector3,b:Vector3,c:Vector3,d:Vector3,ref:Vector3,luz:float,base:=false) -> void:
	var normal:=(b-a).cross(c-a).normalized()
	var invertir:=normal.dot(ref)>0.0
	if not invertir:
		normal=-normal
	var k:=vertices.size()
	for punto in [a,b,c,d]:
		vertices.append(punto)
		normales.append(normal)
		colores.append(Color(luz,luz,luz))
	for i in ([0,2,1,0,3,2] if invertir else [0,1,2,0,2,3]):
		indices.append(k+i)
		if base:
			lejos.append(k+i)

func cubierta(tipo:String) -> ArrayMesh:
	rng.seed=871
	var cuatro:=tipo=="pabellon"
	var grande:=tipo=="salon_tejas"
	var filas:=11 if grande else 8
	var columnas:=26 if grande else 15
	var cima_x:=0.075 if cuatro else 0.012
	var cima_z:=0.146 if cuatro else 0.5
	for lado in 4:
		var dir:=Vector3.BACK.rotated(Vector3.UP,lado*PI/2.0)
		var eje:=Vector3.RIGHT.rotated(Vector3.UP,lado*PI/2.0)
		var extremo:=cima_z if lado%2==0 else cima_x
		var mitad:=cima_x if lado%2==0 else cima_z
		var pie:=dir*0.5
		var alto:=dir*extremo+Vector3.UP
		cara(pie-eje*0.5,pie+eje*0.5,alto+eje*mitad,alto-eje*mitad,dir,0.78,true)
		if not cuatro and lado%2==0:
			continue
		for j in filas:
			var t:=float(j)/filas
			var u:=float(j+1)/filas
			var inferior:=pie.lerp(alto,t)
			var superior:=pie.lerp(alto,u)
			var r:=lerpf(0.5,mitad,t)
			var s:=lerpf(0.5,mitad,u)
			var cuenta:=maxi(2,roundi(columnas*(r+s)))
			var salto:=0.022 if grande else 0.033
			for i in cuenta:
				var izq:=(i+0.015)*2.0/cuenta-1.0
				var der:=(i+0.985)*2.0/cuenta-1.0
				var luz:=rng.randf_range(0.83,1.0)
				var a:=inferior+eje*izq*r
				var b:=inferior+eje*der*r
				var c:=superior+eje*der*s+Vector3.UP*0.006
				var d:=superior+eje*izq*s+Vector3.UP*0.006
				var alza:=Vector3.UP*salto
				var centro:=(a+b)*0.5+alza*1.46
				var punta:=(d+c)*0.5+alza*0.35
				cara(a+alza,centro,punta,d,Vector3.UP,luz)
				cara(centro,b+alza,c,punta,Vector3.UP,luz*0.95)
				cara(a,(a+b)*0.5,centro,a+alza,dir,luz*0.66)
				cara((a+b)*0.5,b,b+alza,centro,dir,luz*0.66)
				cara(a,a+alza,d,d-Vector3.UP*0.006,-eje,luz*0.72)
				cara(b,b+alza,c,c-Vector3.UP*0.006,eje,luz*0.72)
	cara(Vector3(-cima_x,1,-cima_z),Vector3(cima_x,1,-cima_z),Vector3(cima_x,1,cima_z),Vector3(-cima_x,1,cima_z),Vector3.UP,0.95,true)
	var datos:=[]
	datos.resize(Mesh.ARRAY_MAX)
	datos[Mesh.ARRAY_VERTEX]=vertices
	datos[Mesh.ARRAY_NORMAL]=normales
	datos[Mesh.ARRAY_COLOR]=colores
	datos[Mesh.ARRAY_INDEX]=indices
	var m:=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,datos,[],{0.009:lejos})
	return m

static func carpinteria(ciudad,p:Dictionary,inicio:int) -> void:
	if p.t!="casa" and p.t!="salon":
		return
	var casa:bool=p.t=="casa"
	var origen:Transform3D=ciudad._origen
	var madera:="553744" if ciudad.felina else "4a3330"
	var marcos:Array=ciudad._lotes[1]
	for i in range(inicio,marcos.size()):
		var tr:Transform3D=marcos[i][0]
		var tam:=tr.basis.get_scale()
		if tam.y<1.0 or minf(tam.x,tam.z)>0.12:
			continue
		var local:=origen.affine_inverse()*tr.origin
		var lateral:=tam.x<tam.z
		if casa and not lateral and absf(local.x)<0.1 and local.z>0 and local.y<3:
			continue
		var giro:=signf(local.x)*PI*0.5 if lateral else (0.0 if local.z>0 else PI)
		var ancho:=maxf(tam.x,tam.z)
		var frente:=minf(tam.x,tam.z)*0.5
		ciudad._origen=Transform3D(origen.basis*Basis(Vector3.UP,giro),tr.origin)
		marcos[i][1]=Color("ecac64") if local.y<3 else Color("90baca")
		ciudad._forma("mortero",0,tam.y*0.26,frente+0.006,ancho,tam.y*0.48,0.01,"ffd79a" if local.y<3 else "bde1e8",true)
		if not casa or local.y>3:
			ciudad._forma("mortero",0,0,frente+0.042,0.052,tam.y,0.055,madera)
			ciudad._forma("mortero",0,0,frente+0.042,ancho,0.064,0.055,madera)
		ciudad._forma("fachada",0,-tam.y*0.5-0.076,frente,ancho+0.32,0.12,0.29,"b08b70")
		ciudad._forma("fachada",0,tam.y*0.5+0.07,frente,ancho+0.29,0.105,0.19,madera)
	ciudad._origen=origen
	var z:=3.28 if casa else float(p.d)*0.5+0.11
	if ciudad.felina:
		var alto:=5.6 if casa and int(p.get("a",0))==1 else 4.0
		var w:=5.37 if casa else float(p.w)+0.05
		var d:=6.33 if casa else float(p.d)+0.05
		var niveles:=[0.75,3.12,alto-0.18] if casa else [float(p.h)*0.36,float(p.h)-0.25]
		for nivel in niveles:
			for lado in [-1,1]:
				ciudad._forma("fachada",0,nivel,lado*(d*0.5+0.007),w,0.242,0.035,"744030")
				ciudad._forma("fachada",lado*(w*0.5+0.007),nivel,0,0.035,0.242,d,"744030")
				for s in [-1,1]:
					ciudad._forma("petalo",s*(w*0.5-0.14),nivel,lado*(d*0.5+0.027),0.074,0.074,0.039,"d69c54")
	var ancho_puerta:=1.32 if casa else 2.56
	var h:=2.78 if casa else 3.14
	for i in 8:
		var x:=(i-3.5)*ancho_puerta/8.0
		ciudad._forma("mortero",x,h*0.5,z,ancho_puerta/8-0.012,h,0.032,"804639" if i%3 else "944f39")
	for lado in [-1,1]:
		var x:float=lado*ancho_puerta*0.5
		ciudad._forma("fachada",x,h*0.5,z+0.02,0.105,h,0.13,madera)
		for y in [0.51,h-0.48]:
			ciudad._forma("fachada",x*0.7,y,z+0.05,ancho_puerta*0.32,0.085,0.07,"433541")
			if ciudad.felina:
				ciudad._forma("fachada",x*0.93,y,z+0.089,0.063,0.185,0.056,"473444")
				for f in [0.71,0.87]:
					ciudad._forma("petalo",x*f,y,z+0.091,0.045,0.045,0.029,"dfad59")
			ciudad._forma("bola",x*0.51,y,z+0.095,0.062,0.062,0.05,"dfad59")
		if ciudad.felina:
			ciudad._forma("fachada",lado*0.12,1.11,z+0.054,0.139,0.341,0.067,"45303b")
			for y in [0.984,1.246]:
				ciudad._forma("petalo",lado*0.12,y,z+0.09,0.038,0.038,0.025,"edac48")
		ciudad._forma("bola",lado*0.12,1.14,z+0.11,0.105,0.105,0.12,"edac48")
