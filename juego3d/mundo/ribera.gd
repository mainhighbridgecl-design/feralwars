extends RefCounted
static func decorar(c) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 47921
	var piedra := ["c0aa98","d2c0ab","bba796","cbb6a1","d7c5b0"]
	var mezcla := RandomNumberGenerator.new()
	mezcla.seed = 813
	for lado in [-1,1]:
		var borde: float = 33.5+4.5*lado
		c._marco3(0,0,borde)
		# Tramos de agua entre las murallas y los tableros de los tres puentes.
		for tramo in [Vector2i(-75,-51),Vector2i(-42,-9),Vector2i(9,42),Vector2i(51,75)]:
			_cuneta(c,tramo.x,tramo.y,lado,mezcla)
		# Mantener la secuencia original de las losas, faroles y pétalos.
		for i in 99:
			rng.randi_range(0,3)
		for i in 33:
			var x := 9.5+i
			rng.randi_range(0,4)
			for j in 5:
				c._forma("bisel",x,0.006,lado*(0.54+0.63*j),0.987,0.02,0.615,piedra[rng.randi_range(0,4)])
		for x in [9.3,17.5,25.5,33.5,41.7]:
			c._forma("cil",x,0.33,0,0.4,0.47,0.39,"735053")
			c._forma("farol",x,0.6,0,0.44,0.09,0.44,"dcb265")
			c._forma("bola",x,0.91,0,0.31,0.56,0.31,"ffd989",true)
			c._forma("farol",x,1.21,0,0.51,0.09,0.51,"443046")
			c._forma("cono",x,1.30,0,0.33,0.10,0.33,"783847")
			c._forma("bola",x,1.4,0,0.12,0.13,0.12,"ffcb65")
			for a in [-1,1]:
				for b in [-1,1]:
					c._forma("cil",x+a*0.16,0.91,b*0.16,0.036,0.56,0.036,"5f3537")
		for i in 120:
			var x := rng.randf_range(9.3,41.7)
			var z: float = lado*rng.randf_range(0.32,3.19)
			c._forma("petalo",x,0.026,z,0.095,0.009,0.058,"ffadc1" if i%3 else "ffe1cc",false,rng.randf()*PI)
	c._marco3(0,0,0)
	# Remate fino en los dos extremos del canal, sobre la pared ya existente.
	for lado in [-1,1]:
		var x: float = 25.5 + lado*16.5
		c._forma("arco",x,-0.155,33.5,0.35,0.16,9.0,"d7b88e")
		c._forma("arco",x,-0.335,33.5,0.32,0.21,9.0,"754052")
		c._forma("arco",x,-0.64,33.5,0.27,0.28,9.0,"b69c85")
		for j in 11:
			var u := (j-5)/10.0
			var z := 33.5+u*8.85
			var y := 0.4*(1.0-4.0*u*u)
			c._forma("cil",x,y-0.33,z,0.16,0.46,0.16,"743b42")
			c._forma("bola",x,y-0.102,z,0.19,0.18,0.19,"efbd6f")

	# Un solo lote sin físicas. El borde está a y=0 y el agua a y=-1.
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.use_colors = true
	mm.mesh = preload("res://juego3d/mundo/bordes_miraluna.gd").malla("petalo")
	mm.instance_count = 136
	for i in mm.instance_count:
		var signo := -1.0 if i%2==0 else 1.0
		var x:float = [13.5,19.5,28.5,37.5][(i/2)%4] + rng.randf_range(-1.28,1.28)
		var z := 33.5+signo*(4.5 if signo>0 else 6.75)
		var tam := rng.randf_range(0.062,0.116)
		var base := Basis(Vector3.UP,rng.randf()*TAU).scaled_local(Vector3(tam,0.012,tam*0.68))
		mm.set_instance_transform(i,Transform3D(base,Vector3(x,rng.randf_range(2.95,4.25),z)))
		mm.set_instance_custom_data(i,Color(rng.randf(),signo,rng.randf(),rng.randf()))
		mm.set_instance_color(i,Color("ff94ae") if i%3 else Color("fff1da"))
	var lote := MultiMeshInstance3D.new()
	lote.name = "PetalosCanal"
	lote.multimesh = mm
	lote.extra_cull_margin = 9.0
	lote.visibility_range_end = 54.0
	lote.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/mundo/petalos_canal.gdshader")
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(mat)
	lote.material_override = mat
	c.add_child(lote)


static func _cuneta(c, inicio:int, fin:int, lado:int, rng:RandomNumberGenerator) -> void:
	var largo := fin-inicio
	var centro := (inicio+fin)*0.5
	var giro := PI if lado>0 else 0.0
	# Juntas en sombra. El hormigón de la base queda bajo el nivel del agua.
	c._forma("mortero",centro,-0.54,0,largo,1.20,0.10,"515560")
	var tonos := [Color("a9a5a0"),Color("908f92"),Color("72787e"),Color("495e65")]
	for fila in 4:
		var y := -0.20-fila*0.285
		var a := float(inicio)
		for i in range(largo+(fila&1)):
			var b := minf(fin,inicio+i+1-0.5*(fila&1))
			var color := _cemento(tonos[fila],rng)
			var vuelo := rng.randf_range(0.092,0.111)
			c._forma("sillar",(a+b)*0.5,y,-lado*vuelo*0.5,b-a-0.016,0.273,vuelo,color,false,giro)
			a=b
	for i in largo:
		var x := inicio+i+0.5
		var tono := _cemento(Color("c7bfb1"),rng)
		c._forma("fachada",x,0.033,0,0.98,0.178,0.45,tono)
		# Solera trasera en las orillas sin pavimento de la plaza.
		if inicio!=9:
			c._forma("fachada",x,0.008,lado*0.50,0.978,0.06,0.54,_cemento(Color("aea8a1"),rng))
		if i%6==3:
			_rejilla(c,x,lado)


static func _cemento(base:Color,rng:RandomNumberGenerator) -> String:
	var valor := rng.randf_range(0.93,1.06)
	var matiz := rng.randf_range(-0.014,0.014)
	return Color(base.r*valor+matiz,base.g*valor,base.b*valor-matiz).to_html(false)


static func _rejilla(c,x:float,lado:int) -> void:
	# Marco de fundición y ranuras de desagüe enrasadas con el canto.
	c._forma("fachada",x,0.124,0,0.64,0.018,0.338,"696567")
	c._forma("mortero",x,0.134,0,0.568,0.009,0.272,"292e36")
	for k in range(-3,4):
		c._forma("mortero",x+k*0.076,0.14,0,0.029,0.012,0.28,"817d76")
	c._forma("fachada",x,-0.19,-lado*0.115,0.61,0.165,0.03,"4b4b50")
	c._forma("mortero",x,-0.19,-lado*0.132,0.53,0.10,0.012,"242b33")
	for k in range(-2,3):
		c._forma("mortero",x+k*0.096,-0.19,-lado*0.14,0.022,0.108,0.015,"77706a")
