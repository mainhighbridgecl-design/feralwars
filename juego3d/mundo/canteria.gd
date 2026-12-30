extends RefCounted

# Sillar con la cara posterior empotrada en el mortero. Frente hacia +Z.
static func sillar() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var frente := PackedVector3Array()
	var base := PackedVector3Array()
	for p in [Vector2(-0.46,-0.5),Vector2(0.47,-0.5),Vector2(0.5,-0.43),Vector2(0.5,0.41),Vector2(0.46,0.5),Vector2(-0.47,0.5),Vector2(-0.5,0.43),Vector2(-0.5,-0.4)]:
		frente.append(Vector3(p.x*0.956,p.y*0.90,0.5))
		base.append(Vector3(p.x,p.y,-0.5))
	for i in 8:
		var j := (i+1)%8
		if i>0 and i<7:
			for v in [frente[0],frente[j],frente[i]]:
				st.add_vertex(v)
		for v in [base[i],frente[i],frente[j],base[i],frente[j],base[j]]:
			st.add_vertex(v)
	st.generate_normals()
	st.index()
	return st.commit()

static func tono(c:Color,rng:RandomNumberGenerator) -> String:
	var k := rng.randf_range(0.90,1.08)
	var t := rng.randf_range(-0.025,0.035)
	return Color(c.r*k+t,c.g*k,c.b*k-t).to_html(false)

static func lienzo(ciudad,largo:float,h:float,e:float,color:String,semilla:int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = semilla
	var filas := maxi(1,roundi((h-0.9)/0.55))
	var alto := (h-0.9)/filas
	for signo in [-1.0,1.0]:
		var giro := 0.0 if signo>0 else PI
		for fila in range(-2,filas):
			var pie := fila<0
			var paso := 0.45 if pie else alto
			var y := 0.9+(fila+0.5)*paso
			var radio := e*0.5+(0.25 if pie else 0.0)
			var piedra := Color("787e91") if pie else Color(color)
			if fila==filas-1:
				piedra = piedra.lightened(0.13)
			var n := maxi(1,roundi(largo/(1.58 if pie else 1.26)))
			var ancho := largo/n
			var x := -largo*0.5
			for i in range(n+(fila&1)):
				var fin := minf(largo*0.5,(i+1-0.5*(fila&1))*ancho-largo*0.5+rng.randf_range(-0.105,0.105))
				if i==n-1+(fila&1):
					fin = largo*0.5
				var relieve := rng.randf_range(0.055,0.105)
				ciudad._forma("sillar",(x+fin)*0.5,y,signo*(radio+relieve*0.5-0.01),fin-x-0.022,paso-0.022,relieve+0.02,tono(piedra,rng),false,giro)
				x = fin
		# Pilastras escalonadas entre las torres.
		var tramos := maxi(1,roundi(largo/8.5))
		for i in range(1,tramos):
			var x := largo*(float(i)/tramos-0.5)
			for j in filas:
				var extremo := j==0 or j==filas-1
				var ancho := 1.55 if extremo else (1.08 if j%2==0 else 1.22)
				ciudad._forma("fachada",x,0.9+(j+0.5)*alto,signo*(e*0.5+0.12),ancho,alto-0.014,0.55 if extremo else 0.36,tono(Color("bbc0c9") if extremo else Color("9195a4"),rng))

static func torre(ciudad,r:float,h:float,color:String,semilla:int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = semilla
	var filas := maxi(1,roundi((h-1.0)/0.55))
	var paso := (h-1.0)/filas
	var n := maxi(16,roundi(TAU*r/1.2))
	for j in range(-2,filas):
		var piedra := Color(color).lerp(Color("c3b3a3"),0.36)
		if j==0 or j==filas-1:
			piedra = Color("b5a38e")
		var anillo := j==floori(filas*0.4) or j==filas-1
		var radio_base := r
		var alto := paso
		if j<0:
			alto = 0.5
			radio_base += 0.25
			piedra = Color("858597")
		elif anillo:
			radio_base += 0.105
			piedra = Color("c49e78")
		for i in n:
			var a := TAU*(i+0.5*(j%2))/n
			var radio := radio_base+rng.randf_range(0.006,0.032)
			ciudad._forma("sillar",sin(a)*radio,1.0+(j+0.5)*alto,cos(a)*radio,2*radio_base*tan(PI/n)-0.025,alto-0.021,0.34 if anillo else 0.15,tono(piedra,rng),false,a)
