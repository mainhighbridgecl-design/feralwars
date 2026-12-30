extends RefCounted
## Dimensiones locales. Los huecos, vigas y vidrios conservan su posición.
## La cara exterior solo sobresale 2 a 4 cm del núcleo.
static func revestir(c,tipo:String,primero:int) -> void:
	var anterior:Transform3D=c._origen
	var lista:Array=c._lotes[0]
	for i in range(lista.size()-1,primero-1,-1):
		var t:Transform3D=lista[i][0]
		var tam:=t.basis.get_scale().abs()
		var w:=tam.x
		var h:=tam.y
		var d:=tam.z
		var base:=h<0.85
		match tipo:
			"casa":
				if not ((w>4.8 and d>5.8 and h>0.65) or (h>2.9 and w>0.8 and w<0.9 and d>0.8)):
					continue
			"salon":
				if not ((w>4 and d>4 and h>0.7) or (h>0.85 and h<0.95 and maxf(w,d)>4) or (is_equal_approx(h,2.4) and is_equal_approx(w,1.0) and is_equal_approx(d,1.0))):
					continue
			"puerta":
				if h<6.1 or w<2.9 or d<3.2:
					continue
			"caja":
				if h<2 or minf(w,d)<1.2:
					continue
			"montura":
				if h<2.9 or maxf(w,d)<3.5:
					continue
			"paloma":
				if w<1.1 or d<1.1:
					continue
			_:
				continue
		c._origen=Transform3D(t.basis.orthonormalized(),t.origin)
		var semilla:=hash(t.origin)
		var ladrillo:bool=tipo=="casa" and (posmod(floori(t.origin.x/8.0)+floori(t.origin.z/8.0),3)==1 or w<1)
		var tono:Color=lista[i][1]
		if base:
			tono=Color("828499") if c.felina else Color("747684")
		elif ladrillo:
			tono=Color("cf876a") if c.felina else Color("ad705d")
		elif tipo=="montura":
			tono=Color("bd9b80") if c.felina else Color("939197")
		elif tipo=="salon" or tipo=="casa":
			tono=tono.lerp(Color("d0c0ac") if c.felina else Color("a4abb2"),0.45)
		if tipo=="paloma" or tipo=="puerta":
			tono=tono.lerp(Color("b09f89"),0.36)
		lista.remove_at(i)
		c._forma("mortero",0,0,0,w,h,d,tono.darkened(0.31).to_html(false))
		_cuerpo(c,tam,tono,ladrillo,tipo,semilla)
	c._origen=anterior

static func _cuerpo(c,tam:Vector3,tono:Color,ladrillo:bool,tipo:String,semilla:int) -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=semilla
	var chico:=tipo=="paloma"
	var alto:=0.28 if ladrillo else (0.54 if tipo=="salon" else 0.41)
	var ancho:=0.62 if ladrillo else (1.16 if tipo=="salon" else 0.91)
	if chico:
		alto=0.22
		ancho=0.42
	var filas:=maxi(1,roundi(tam.y/alto))
	var paso:=tam.y/filas
	for lado in 4:
		var largo:=tam.x if lado%2==0 else tam.z
		var fondo:=tam.z if lado%2==0 else tam.x
		var giro:=lado*PI*0.5
		var normal:=Vector3(sin(giro),0,cos(giro))
		var eje:=Vector3(normal.z,0,-normal.x)
		var cuenta:=maxi(1,roundi(largo/ancho))
		var modulo:=largo/cuenta
		for j in filas:
			var y:=(j+0.5)*paso-tam.y*0.5
			var impar:=(j+lado)%2 if cuenta>1 else 0
			var x:=-largo*0.5
			for k in range(cuenta+impar):
				var fin:=largo*0.5
				if k<cuenta+impar-1:
					fin=(k+1-impar*0.5+rng.randf_range(-0.055,0.055))*modulo-largo*0.5
				var borde:=k==0 or k==cuenta+impar-1
				var tinte:=tono.lightened(0.13) if borde and not chico else tono
				var luz:=rng.randf_range(0.925,1.06)
				var matiz:=rng.randf_range(-0.022,0.022)
				var color:=Color(tinte.r*luz+matiz,tinte.g*luz,tinte.b*luz-matiz)
				var espesor:=rng.randf_range(0.029,0.043) if not chico else 0.014
				var pos:=normal*(fondo*0.5+espesor*0.5-0.004)+eje*((x+fin)*0.5)
				c._forma("ladrillo",pos.x,y,pos.z,fin-x-0.014,paso-0.013,espesor+0.008,color.to_html(false),false,giro)
				x=fin

## Bisel de cuatro caras. Solo diez triángulos y un frente simplificado a distancia.
static func malla() -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var f:=[Vector3(-0.477,-0.45,0.5),Vector3(0.477,-0.45,0.5),Vector3(0.477,0.45,0.5),Vector3(-0.477,0.45,0.5)]
	var b:=[Vector3(-0.5,-0.5,-0.5),Vector3(0.5,-0.5,-0.5),Vector3(0.5,0.5,-0.5),Vector3(-0.5,0.5,-0.5)]
	for i in [0,2,1,0,3,2]:
		st.add_vertex(f[i])
	for i in 4:
		var j:=(i+1)%4
		for p in [b[i],f[i],f[j],b[i],f[j],b[j]]:
			st.add_vertex(p)
	st.generate_normals()
	var a:=st.commit_to_arrays()
	var indices:=PackedInt32Array()
	for i in 30:
		indices.append(i)
	a[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{0.026:PackedInt32Array([0,1,2,3,4,5])})
	return mesh

static func anillo(c,r:float,y:float,h:float,tono:Color) -> void:
	var n:=maxi(16,roundi(TAU*r/1.1))
	var filas:=maxi(1,roundi(h/0.54))
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash(Vector2(r,y))
	for j in filas:
		for i in n:
			var a:=TAU*(i+0.5*(j%2))/n
			var radio:=r+0.016
			var color:=tono.darkened(rng.randf_range(0,0.13))
			c._forma("ladrillo",sin(a)*radio,y+(j+0.5)*h/filas,cos(a)*radio,2*r*tan(PI/n)-0.018,h/filas-0.018,0.125,color.to_html(false),false,a)
