extends "res://juego3d/mundo/silleria_astrava.gd"
## Portadas de Astrava. Suelo local Y = 0, paso libre por +Z.
const ORO := Color("efb858")
const PIZARRA := Color("33384f")
const HIERRO := Color("242137")
const LUZ := {
	"piramide":Color("ffae38"), "torre_rayo":Color("46acff"), "cripta":Color("50e3d5"),
	"volcan":Color("ff530e"), "nido":Color("3bf39a"), "cueva":Color("67ddff"), "abismo":Color("b470ff")
}
const SUELO := {
	"piramide":Color("ae7946"), "torre_rayo":Color("535976"), "cripta":Color("535368"),
	"volcan":Color("3b303a"), "nido":Color("69765a"), "cueva":Color("7894ae"), "abismo":Color("39334d")
}
var tono: Color
var claro: Color

func construir(estilo: String) -> void:
	iniciar()
	tono = LUZ[estilo]
	claro = tono.lightened(.54)
	_camino(SUELO[estilo])
	match estilo:
		"torre_rayo": _torre()
		"piramide": _piramide()
		"cripta": _cripta()
		"cueva": _cueva()
		"nido": _nido()
		"abismo": _abismo()
		"volcan": _volcan()
	_ambiente(estilo)
	terminar()

## La V53 modela la garganta y el suelo continuo. Sólo añadir el sello activo,
## sin columnas, pavimento plano ni colisiones encima del sendero ascendente.
func construir_umbral_volcan() -> void:
	iniciar() # El nodo posee y libera el cuerpo vacío.
	tono = LUZ["volcan"]
	claro = tono.lightened(.54)
	velo(4.2,4.62,3,tono,1.46)
	_ambiente("volcan")

func _camino(piedra: Color) -> void:
	# Las juntas y las incrustaciones quedan a ras del suelo, sin peldaños físicos.
	for fila in 13:
		var ancho := 5 if fila<4 else 3
		var z := .52+fila
		for i in range(-ancho,ancho+1):
			if fila>=10 and abs(i)>1 and azar.randf()<.55:
				continue
			var c := variar(piedra,.12)
			if abs(i)==3: c=c.darkened(.28)
			caja(i*1.02,0,z,.99,.066,.976,c)
		if fila%3==1:
			caja(0,.041,z,.43,.018,.43,piedra.darkened(.42),0.,PI/4)
			caja(0,.054,z,.22,.015,.22,tono,.52,PI/4)
		for s in [-1,1]:
			if fila<10:
				caja(2.75*s,.041,z,.052,.016,.97,tono,.55)
				caja(3.36*s,.04,z,.045,.014,.98,piedra.lightened(.36))
	for s in [-1,1]:
		for z in [3.8,8.45]:
			var x: float = 4.32*s
			columna(x,0,z,.61,.28,piedra.darkened(.26),0,.46,8)
			columna(x,.28,z,.4,.65,piedra,0,.26,8)
			columna(x,.94,z,.42,.16,piedra.darkened(.5),0,.48,8)
			columna(x,1.1,z,.38,.06,tono,.86)
			cristal(Vector3(x,1.13,z),Vector3(x,1.77,z),.16,claro,.88)
			solido(x,.64,z,.82,1.28,.82)
		for i in 19:
			var pos := Vector3(azar.randf_range(4.9,11.6)*s,-.1,azar.randf_range(1.7,12.9))
			roca(pos,Vector3(.61,.42,.52)*azar.randf_range(.32,1.4),variar(piedra),i)

func _ambiente(estilo: String) -> void:
	var luz := OmniLight3D.new()
	luz.light_energy = 1.35
	luz.light_color = tono
	luz.position = Vector3(0,1.83,1.65)
	luz.omni_range = 6.2
	luz.distance_fade_enabled = true
	luz.distance_fade_begin = 21.0
	luz.distance_fade_length = 8.0
	add_child(luz)
	var nieve := estilo=="cueva"
	var chispas := CPUParticles3D.new()
	chispas.amount = 28 if estilo!="volcan" else 48
	chispas.lifetime = 2.6
	chispas.preprocess = 1.3
	chispas.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	chispas.emission_box_extents = Vector3(2.8,.18,.72)
	chispas.position = Vector3(0,4.5 if nieve else .25,1.27)
	chispas.direction = Vector3.DOWN if nieve else Vector3.UP
	chispas.gravity = Vector3(.11,-.23 if nieve else .18,0)
	chispas.initial_velocity_min = .6
	chispas.initial_velocity_max = 1.75
	chispas.spread = 25
	chispas.scale_amount_min = .28
	chispas.scale_amount_max = 1.
	chispas.visibility_range_end = 25.0
	chispas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := PrismMesh.new()
	m.size = Vector3(.075,.115,.074)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = claro
	m.material = mat
	chispas.mesh = m
	add_child(chispas)

func _sello(y: float, radio := .9) -> void:
	arco(Vector2(0,y),.165,radio-.035,radio,.053,claro,1.05,0,TAU,40,.0)
	arco(Vector2(0,y),.168,radio+.08,radio+.135,.046,tono,1.,0,TAU,12,.077)

func _torre() -> void:
	# Aguja de pizarra con pararrayos de bronce.
	var bronce := Color("d49a55")
	var azul := Color("34477a")
	columna(0,0,-5.18,5.,16.,PIZARRA,0,3.3,12)
	solido(0,8,-5.,7.4,16.,9.)
	for i in 5:
		var y := 6.+2.25*i
		var r := 4.58-.242*i
		columna(0,y,-5.18,r,.32,azul.darkened(.45),0,r+.14,12)
		columna(0,y+.32,-5.18,r+.14,.10,bronce,.14,r,12)
	for i in 12:
		var u := Vector3(sin(i*PI/6.),0,cos(i*PI/6.))
		var a := Vector3(0,5.5,-5.18)+u*4.5
		var b := Vector3(0,16.5,-5.18)+u*3.42
		vara(a,b,.24,bronce,0,.15)
		vara(a+u*.17,b+u*.17,.087,tono,.91)
		if i%2==0:
			cristal(b-u*.65,b+u*.59+Vector3.UP*4.2,.73,azul,.09)
			cristal(b+Vector3.UP*2.,b+u*.56+Vector3.UP*4.6,.22,claro,.94)
	columna(0,16,-5.18,3.48,2.,HIERRO,0,1.2,12)
	cristal(Vector3(0,17,-5.18),Vector3(0,24.5,-5.18),1.35,tono,.94)
	# Portada hexagonal y dos bobinas a los lados del acceso.
	caja(0,2.7,-1.45,8.15,5.4,2.9,azul.darkened(.39))
	solido(0,2.7,-1.45,8.15,5.4,2.9)
	velo(3.86,4.78,3,tono,1.54)
	for s in [-1,1]:
		# Conductores exteriores anclados en piedras con incrustaciones.
		for i in 2:
			var x: float = (6.+i*2.66)*s
			var z: float = -1.83-i*2.
			var h := 5.1-1.83*i
			columna(x,0,z,1.54,h,PIZARRA,0,.84,8)
			columna(x,h,z,.95,.21,bronce,.21)
			cristal(Vector3(x,h+.12,z),Vector3(x,h+1.98,z),.52,tono,.83)
			solido(x,h*.5,z,1.94,h,2.)
			for j in 4:
				columna(x,.2+j*.65,z,1.6-.1*j,.1,bronce,.08)
			linea(Vector2(x,.5),Vector2(x,h),z+1.45,.067,tono,.84)
		for i in 3:
			var x: float = (2.05+.29*i)*s
			var color := [tono,bronce,PIZARRA][i] as Color
			caja(x,1.72,.36,.26,3.44,.8,color,.95 if i==0 else .03)
			linea(Vector2(x,3.36),Vector2(0,4.86+.35*i),.45,.21,color,.83 if i==0 else .02)
		var dx: float = 3.47*s
		columna(dx,0,.4,.71,5.1,HIERRO,0,.52)
		solido(dx,2.7,.37,1.29,5.4,1.34)
		for j in 9:
			columna(dx,.34+j*.54,.4,.8,.2,bronce,.04,.76)
			columna(dx,.54+j*.54,.4,.674,.08,tono,.88,.65)
		cristal(Vector3(dx,5.,.4),Vector3(dx,7.62,.4),.44,tono,.82)
		trazo([Vector2(dx,6.8),Vector2(s*2.32,5.87),Vector2(s*2.69,5.84),Vector2(s*1.31,5.12)],.5,.054,claro,1.25)
	_sello(2.23,1.01)
	trazo([Vector2(.29,3.05),Vector2(-.4,2.13),Vector2(.34,2.28),Vector2(-.29,1.4)],.26,.10,claro,1.2)

func _piramide() -> void:
	var arena := Color("d39553")
	var turquesa := Color("187677")
	# Terrazas construidas y sólidas, separadas del relieve suavizado del desierto.
	for i in 7:
		var w := 21.-i*2.86
		var d := 12.6-i*1.67
		var y := i*1.58
		caja(0,y+.77,-6.3,w,1.54,d,variar(arena),0.,0.,.955)
		caja(0,y+1.49,-6.3,w+.06,.17,d+.12,arena.lightened(.18))
		solido(0,y+.79,-6.3,w*.975,1.58,d*.975)
		for j in range(-int(w*.32),int(w*.32)+1):
			caja(j*1.42,y+.71,-6.3+d*.5-.006,1.401,1.33,.045,variar(arena,.14))
	caja(0,11.72,-6.3,3.82,1.48,3.,ORO,.19,0.,.035)
	caja(0,2.6,-.5,8.8,5.2,1.,arena.darkened(.34))
	solido(0,2.6,-.5,8.8,5.2,1.)
	velo(3.93,4.39,0,tono,.74)
	for s in [-1,1]:
		var x: float = 2.68*s
		caja(x,2.35,.42,1.62,4.7,.95,arena,0,0,.88)
		for i in 3:
			var u: float = s*(1.96+i*.21)
			linea(Vector2(u,0),Vector2(u-s*.31,4.5),.92,.127,ORO if i!=1 else turquesa,.1)
		for j in 5:
			caja(2.91*s,.58+j*.8,.925,.44,.46,.076,turquesa)
			caja(2.91*s,.58+j*.8,.98,.21,.23,.12,ORO,.23,PI/4)
		solido(x,2.32,.48,1.67,4.64,1.0)
		# Guardianes felinos de basalto, con orejas y collares de oro.
		var g: float = 5.83*s
		caja(g,.27,1.63,2.95,.54,3.8,arena.lightened(.2))
		caja(g,1.72,1.21,2.24,2.6,2.4,HIERRO,0.,0.,.67)
		caja(g,2.87,1.4,2.15,.45,1.97,turquesa)
		caja(g,3.14,1.4,2.24,.13,2.13,ORO,.28)
		for j in 7:
			caja(g+(j-3)*.278,2.86,2.415,.115,.29,.086,ORO,.26)
		cristal(Vector3(g,1.68,2.39),Vector3(g,2.71,2.39),.29,turquesa,.53)
		arco(Vector2(g,2.26),2.408,.39,.44,.07,ORO,.37,0,TAU)
		caja(g,3.99,1.6,2.55,1.64,2.,HIERRO,0,0,.84)
		caja(g,3.63,2.56,.96,.55,.52,PIZARRA)
		caja(g,3.82,2.86,.38,.16,.16,ORO)
		for t in [-1,1]:
			caja(g+.74*t,5.19,1.65,.84,1.24,.91,HIERRO,0,0,.045)
			caja(g+.74*t,5.07,2.03,.46,.71,.18,ORO,.34,0,.05)
			for j in 3:
				caja(g+.71*t,3.46+j*.14,2.655,.53,.04,.062,ORO,.22)
			linea(Vector2(g+.28*t,4.06),Vector2(g+.83*t,4.22),2.63,.09,claro,1.08)
			caja(g+.67*t,1.09,2.71,.69,1.14,1.36,HIERRO)
			caja(g+.67*t,1.29,2.71,.74,.19,1.43,ORO)
		solido(g,2.36,1.65,2.55,4.72,3.52)
		caja(8.6*s,3.66,-.13,1.55,7.35,1.68,arena,0,0,.63)
		caja(8.6*s,8.13,-.13,1.05,1.61,1.04,ORO,.18,0,.04)
		solido(8.6*s,3.75,-.13,1.41,7.5,1.45)
		for j in 6:
			var z := .71-.04*j
			caja(8.6*s,1.+j,z,.43,.78,.085,turquesa)
			caja(8.6*s,1.+j,z+.06,.18,.47,.082,ORO,.39)
	caja(0,4.83,.52,7.91,.91,1.3,turquesa)
	for y in [4.42,5.24]:
		caja(0,y,.6,8.27,.14,1.41,ORO,.13)
	for s in [-1,1]:
		for j in 8:
			caja(s*(.76+.4*j),4.84,1.19,.29,.58-.04*j,.12,ORO,.16)
	vara(Vector3(0,4.85,1.11),Vector3(0,4.85,1.34),.61,ORO,.32,-1,16)
	_sello(2.15)
	for s in [-1,1]:
		trazo([Vector2(-.78,2.15),Vector2(0,2.15+s*.37),Vector2(.78,2.15)],.24,.063,claro,1.12)
	cristal(Vector3(0,1.86,.23),Vector3(0,2.48,.23),.16,claro,1.21)

func _cripta() -> void:
	var cal := Color("9a99a6")
	var vino := Color("762744")
	caja(0,3.52,-4.62,12.4,7.04,9.05,PIZARRA)
	solido(0,3.52,-4.62,12.4,7.04,9.05)
	for j in 11:
		for i in range(-4,5):
			caja(1.31*i+.31*(j%2),.31+.64*j,-.07,1.28,.622,.123,variar(Color("59596d")))
	for nivel in 4:
		caja(0,7.19+nivel*.54,-4.62,12.92-1.28*nivel,.52,9.43-1.13*nivel,cal.darkened(.06*nivel))
	caja(0,10.38,-4.62,7.4,2.38,4.96,HIERRO,0,0,.18)
	velo(3.76,4.05,1,tono,.54)
	for s in [-1,1]:
		var x: float = s*5.71
		columna(x,0,-.5,1.48,8.8,PIZARRA,0,1.39,8)
		solido(x,4.39,-.5,2.61,8.78,2.66)
		for y in [.03,1.2,5.22,7.83,8.5]:
			columna(x,y,-.5,1.57,.27,cal,0,1.6,8)
		columna(x,8.77,-.5,1.74,4.69,HIERRO,0,.06,8)
		cristal(Vector3(x,13.,-.5),Vector3(x,14.35,-.5),.25,claro,.55)
		for k in 3:
			caja(x+.41*(k-1),6.47,.881,.145,1.56-.24*abs(k-1),.06,tono,.89)
		caja(x,3.52,.968,1.08,3.1,.08,vino)
		caja(x,3.52,1.023,.12,2.9,.04,ORO,.25)
		for j in [-1,1]:
			caja(x+j*.51,3.52,1.03,.05,3.13,.08,ORO,.31)
		for j in 7:
			columna(x,1.53+j*.82,-.5,1.43,.065,cal.darkened(.31),.013,1.44,8)
		arco(Vector2(x,3.65),1.067,.28,.36,.08,ORO,.13,0,TAU)
		for i in 3:
			var dx: float = s*(2.08+i*.47)
			columna(dx,0,.37,.24,2.16,cal.darkened(.1*i),0,.214)
			columna(dx,0,.37,.34,.39,PIZARRA)
			columna(dx,1.9,.37,.31,.24,ORO)
		caja(s*3.96,2.55,.16,.77,5.1,.94,cal,0,0,.81)
		caja(s*3.96,5.99,.16,1.01,1.78,1.,PIZARRA,0,0,.03)
		solido(s*3.02,2.65,.37,2.46,5.3,.7)
	for i in 3:
		arco(Vector2(0,2.15),.36,1.88+i*.47,2.32+i*.47,.78,cal.darkened(i*.13),0,0,PI,17)
	arco(Vector2(0,2.15),.79,2.32,2.4,.12,ORO,.17)
	caja(0,4.73,.88,.69,1.01,.39,ORO,.13,0,1.22)
	cristal(Vector3(0,4.42,1.14),Vector3(0,5.11,1.14),.181,tono,.84)
	for j in range(-4,5):
		caja(j*.94,7.15,.18,.45,.56,.27,PIZARRA)
		caja(j*.94,7.17,.36,.12,.38,.12,ORO,.26)
	arco(Vector2(0,6.14),.14,.6,.78,.35,cal,0,0,TAU)
	for i in 8:
		linea(Vector2(0,6.14),Vector2(0,6.14)+Vector2.from_angle(TAU*i/8.)*.56,.16,.048,tono,.72)
	_sello(2.05,.89)
	trazo([Vector2(-.51,1.8),Vector2(-.65,2.41),Vector2(-.27,2.11),Vector2(0,2.62),Vector2(.27,2.11),Vector2(.65,2.41),Vector2(.51,1.8),Vector2(-.51,1.8)],.21,.063,claro,1.12)
	linea(Vector2(-.54,1.61),Vector2(.54,1.61),.21,.049,claro,1.)

func _cueva() -> void:
	var hielo := Color("64afdb")
	var nieve := Color("dbf4ff")
	# Frente de glaciar, con estratos de hielo, nieve y estalactitas.
	caja(0,2.68,-3.53,7.35,5.36,7.,Color("234873"))
	solido(0,2.68,-3.53,7.35,5.36,7.)
	velo(4.21,4.43,1,tono,-.68)
	arco(Vector2(0,2.35),.1,2.04,2.85,1.37,hielo,.19,0,PI,11,.002)
	for i in 17:
		var x := azar.randf_range(-7.4,7.4)
		var z := azar.randf_range(-8.6,-3.8)
		var h := azar.randf_range(6.,9.8)-absf(x)*.44
		roca(Vector3(x,-.23,z),Vector3(3.1,h,3.1),variar(hielo),i*.81)
		roca(Vector3(x,h*.75,z),Vector3(2.43,h*.38,2.1),nieve,i*.72)
	for s in [-1,1]:
		for j in 6:
			var x: float = s*(2.94+j*1.19)
			var h := azar.randf_range(6.,8.4)-.65*j
			var z := azar.randf_range(-1.2,-.65)
			roca(Vector3(x,-.29,z),Vector3(1.28,h,2.46),variar(hielo),j)
			roca(Vector3(x,h*.75,z),Vector3(1.12,h*.29,2.02),nieve,j)
			cristal(Vector3(x,0,1.),Vector3(x+s*1.55,h*.81,1.63),.72,hielo,.17)
			cristal(Vector3(x,0,1.74),Vector3(x-s*.32,h*.4,2.5),.34,claro,.18)
		solido(s*5.91,2.3,-1.7,7.46,4.6,6.7)
		solido(s*5.,2.56,-6.5,6.5,5.12,4.2)
		for j in 8:
			var pos := Vector3(s*azar.randf_range(5.3,9.8),-.23,azar.randf_range(2.1,6.2))
			roca(pos,Vector3(1.35,.81,1.49),nieve,j)
	for j in 15:
		var a := PI*(.06+.88*j/14.)
		var base := Vector3(2.33*cos(a),2.35+2.32*sin(a),.94)
		vara(base,base-Vector3.UP*azar.randf_range(.46,1.25),.19,nieve,.2,.009,5)
	var centro := Vector2(0,2.11)
	for j in 6:
		var r := Vector2.from_angle(j*PI/3.+PI/6.)
		linea(centro,centro+r*.91,.24,.047,claro,1.18)
		for s in [-1,1]:
			linea(centro+r*.44,centro+r*.72+r.orthogonal()*.24*s,.24,.04,claro,1.18)
	_sello(2.11,1.05)

func _nido() -> void:
	var corteza := Color("52302a")
	var musgo := Color("30844c")
	var hueso := Color("e2ca8d")
	caja(0,2.16,-1.28,5.1,4.32,2.5,corteza)
	solido(0,2.16,-1.28,5.1,4.32,2.5)
	velo(4.26,4.37,1,tono,.74)
	arco(Vector2(0,2.32),.04,2.11,2.84,1.12,corteza,0.,0.,PI,12,.0)
	for s in [-1,1]:
		var pie := Vector3(3.34*s,-.35,-.7)
		var codo := Vector3(3.83*s,4.14,-.53)
		var copa := Vector3(1.78*s,6.4,-.4)
		vara(pie,codo,1.58,corteza,0,1.17,9)
		vara(codo,copa,1.21,corteza,0,.84)
		vara(copa,Vector3(-1.12*s,5.08,.0),.87,corteza,0,.48)
		solido(s*3.48,2.55,-.58,2.86,5.1,2.85)
		for i in 8:
			var a := i*.84
			var punta := Vector3((5.+sin(a)*2.)*s,.04,1.54+cos(a)*2.75)
			vara(pie+Vector3.UP*2.08,punta,.54,variar(corteza),0,.09)
		# Marfil a ambos lados de la boca del nido.
		for j in 3:
			var x: float = s*(2.63+1.43*j)
			var rodilla := Vector3(x+.34*s,1.96+.41*j,1.34)
			vara(Vector3(x,0,1.),rodilla,.52,hueso,0,.31)
			vara(rodilla,Vector3(x-.72*s,3.45+j*.55,1.07),.315,hueso.lightened(.18),0,.008)
		for i in 13:
			var x: float = s*azar.randf_range(.25,7.23)
			var z := azar.randf_range(-3.,.8)
			var y := 6.15+sin(i*3.6)*.81-.21*absf(x)
			roca(Vector3(x,y,z),Vector3(2.48,1.93,2.1),variar(musgo,.27),i)
			if absf(x)>2.73:
				vara(Vector3(x,y+.44,z),Vector3(x*.54,3.71,-.89),.31,corteza,0,.47)
			var extremo := Vector3(x+.1,maxf(y-azar.randf_range(.45,1.87),3.97),z+1.15)
			vara(Vector3(x,y+.31,z+1.),extremo,.067,musgo.darkened(.39),0,.015)
			if absf(x)>2.3:
				for k in 4:
					var brote := extremo+Vector3.UP*k*.25
					vara(brote,brote+Vector3(s*(.21 if k%2==0 else -.23),-.24,.12),.13,variar(Color("719a45")),.06,.008,4)
		for j in 9:
			var pos := Vector3(s*azar.randf_range(5.2,8.3),-.13,azar.randf_range(-5.,.1))
			roca(pos,Vector3(2.,3.9,2.35),Color("416658"),j)
		solido(s*6.56,1.68,-2.98,5.21,3.36,6.87)
		for i in 3:
			var x: float = s*(5.83+i*1.17)
			var z: float = 2.42+sin(i*2.)
			var y: float = 1.2+i*.32
			columna(x,.0,z,.43,.69,tono,.12,.63)
			columna(x,.69,z,.63,y-.3,tono,.28,.36)
			columna(x,y+.39,z,.365,.27,claro,.32,.13)
			columna(x,.7,z,.64,.1,claro,.75)
			solido(x,y*.5,z,1.,y,1.)
		# Helechos y hojas en la cornisa. El hueco central se mantiene despejado.
		for j in 20:
			var x: float = s*azar.randf_range(.66,7.29)
			var y: float = 5.86-.16*absf(x)+azar.randf_range(-.48,.76)
			var p := Vector3(x,y,azar.randf_range(1.33,1.88))
			roca(p,Vector3(1.18,1.23,1.06),variar(Color("478247"),.24),j)
			for k in 4:
				var t := azar.randf_range(-.9,.9)
				var q := p+Vector3(t,azar.randf_range(-.54,.17),azar.randf_range(.36,1.3))
				vara(p,q,.22,variar(Color("79ae51"),.25),.065,.016,4)
		for j in 10:
			var p := Vector3(s*azar.randf_range(5.1,9.9),0.,azar.randf_range(3.4,5.1))
			for k in 7:
				var t := TAU*k/7.
				var q := p+Vector3(cos(t),azar.randf_range(.44,1.4),sin(t))
				vara(p,q,.18,variar(Color("69994b"),.33),.075,.015,4)
		for i in 3:
			var x: float = s*(5.83+i*1.17)
			var z: float = 2.42+sin(i*2.)
			for j in 9:
				var a := TAU*j/9.
				var b := a+1.63
				vara(Vector3(x+.93*cos(a),.07,z+sin(a)),Vector3(x+.83*cos(b),.37,z+.85*sin(b)),.126,variar(Color("976537")))
	for i in 7:
		var a := .4+i*.39
		var desde := Vector3(2.44*cos(a),2.3+2.42*sin(a),.83)
		vara(desde,desde-Vector3.UP*(.29+.32*absf(cos(a))),.145,hueso,.09,.016)
	_sello(2.09,.97)
	for s in [-1,1]:
		trazo([Vector2(0,1.29),Vector2(.43*s,2.24),Vector2(0,2.92)],.24,.066,claro,1.1)
		trazo([Vector2(0,1.53),Vector2(.69*s,2.08),Vector2(.84*s,2.36)],.24,.044,claro,1.)
	cristal(Vector3(0,4.29,1.1),Vector3(0,5.56,1.18),.44,tono,.81)

func _abismo() -> void:
	# Óculo fracturado con agujas concéntricas y una luna en negativo.
	var violeta := Color("543a82")
	var centro := Vector2(0,2.55)
	velo(5.12,5.11,2,tono,1.92)
	arco(centro,-.23,2.45,3.04,1.13,HIERRO,0.,0.,TAU,28,.009)
	arco(centro,.38,2.52,2.61,.14,claro,.79,0.,TAU,28,.02)
	arco(centro,.36,2.92,3.06,.16,violeta,.55,0.,TAU,28,.008)
	for i in 18:
		var a := TAU*i/18.
		arco(centro,.03,3.18,3.67,.71,violeta,.12,a,a+.304,1)
		var v := Vector2.from_angle(a+.152)
		linea(centro+v*3.24,centro+v*3.56,.413,.049,tono,1.)
		if v.y>-.4 and i%2==0:
			var p := centro+v*3.58
			cristal(Vector3(p.x,p.y,.02),Vector3(p.x+v.x*1.55,p.y+v.y*1.55,.29),.41,PIZARRA,.19)
	solido(0,2.72,-.38,5.75,5.44,.78)
	for s in [-1,1]:
		for j in 3:
			var x: float = (4.8+j*1.82)*s
			var z: float = -1.03-1.48*j
			var h: float = [6.93,10.2,5.27][j]
			caja(x,h*.5,z,1.43,h,1.4,HIERRO,0.,PI/4,.61)
			cristal(Vector3(x,h-.04,z),Vector3(x,h+1.92,z),.66,violeta,.32)
			caja(x,h*.61,z+.81,.132,h*.49,.18,tono,.88)
			for k in 3:
				caja(x,h-.31-k*.36,z,1.18,.13,1.2,violeta,.17,PI/4)
			roca(Vector3(x,0,z),Vector3(1.7,2.,1.7),HIERRO)
			solido(x,h*.5,z,1.66,h,1.66)
		for j in 11:
			var x: float = azar.randf_range(4.14,8.13)*s
			var p := Vector3(x,azar.randf_range(1.3,5.36),azar.randf_range(-2.,1.27))
			cristal(p,p+Vector3(.24*s,.8,.0),.15,tono,.72)
	_sello(2.55,1.39)
	arco(centro,.26,.51,.98,.11,claro,1.12,PI*.39,PI*1.61,29,0.)
	vara(Vector3(.42,2.55,.19),Vector3(.42,2.55,.35),.165,claro,1.14,-1,10)

func _volcan() -> void:
	# Coladas que asoman entre las columnas de basalto. El paso de escoria queda seco.
	var basalto := Color("362a35")
	var fuego := Color("ff7813")
	velo(4.2,4.62,3,tono,1.46)
	caja(0,2.41,-1.59,5.72,4.82,3.1,HIERRO)
	solido(0,2.41,-1.59,5.72,4.82,3.1)
	for s in [-1,1]:
		for i in 6:
			var x: float = (2.95+1.48*i)*s
			var h := azar.randf_range(4.3,8.2)-i*.46
			var z := azar.randf_range(-1.1,-.57)
			columna(x,0,z,1.26,h,variar(basalto),0.,1.05,6)
			columna(x,h,z,1.06,.14,fuego,.77,1.,6)
			columna(x,h+.14,z,1.03,.51,basalto.darkened(.25),0.,.81,6)
			columna(x,0,z-2.1,1.75,h*1.27,basalto,0.,1.17,6)
			var a := Vector2(x,h)
			for j in 5:
				var b := a+Vector2(azar.randf_range(.14,.52)*(-1 if j%2==0 else 1),-h*.194)
				linea(a,b,z+1.13,.115,Color("b02d11"),.58)
				linea(a,b,z+1.22,.046,fuego,1.19)
				if j%2==0:
					linea(b,b+Vector2(.46*s,-.45),z+1.12,.033,tono,.88)
				a = b
			roca(Vector3(x,-.18,1.41),Vector3(1.36,azar.randf_range(1.0,3.2),1.34),basalto)
			if i>1:
				var p := Vector3(x,.0,1.36)
				for k in 7:
					var q := p+Vector3(azar.randf_range(-.57,.58),0,azar.randf_range(.64,1.13))
					vara(p,q,.21,Color("cf3010"),.62,.17,5)
					vara(p+Vector3.UP*.11,q+Vector3.UP*.11,.117,fuego,.94,.099,5)
					if k%3==1:
						vara(p,p+Vector3(.91*s,.03,.64),.13,fuego,.89,.02)
					p=q
			solido(x,h*.5,-1.85,1.52,h,5.61)
		for i in 4:
			var pos := Vector3((2.76+i*1.1)*s,0.,-.23-i*.63)
			cristal(pos,pos+Vector3(-1.3*s,5.22+1.52*i,.67),1.12,basalto,.06)
		# Cuernos curvos que encuadran el portal.
		var raiz := Vector3(2.18*s,3.31,.42)
		var medio := Vector3(1.5*s,5.15,.66)
		vara(raiz,medio,.58,basalto,0,.41)
		vara(medio,Vector3(.19*s,6.38,.55),.41,basalto,0,.034)
		linea(Vector2(2.08*s,3.27),Vector2(0,4.67),.3,.093,fuego,1.02)
	cristal(Vector3(0,4.58,.63),Vector3(0,6.35,.68),.57,fuego,.89)
	_sello(2.21,1.04)
	trazo([Vector2(0,1.42),Vector2(-.6,1.89),Vector2(-.48,2.47),Vector2(-.25,2.24),
		Vector2(.03,3.11),Vector2(.59,2.19),Vector2(.43,1.72),Vector2(0,1.42)],.26,.071,claro,1.16)
	cristal(Vector3(0,1.59,.31),Vector3(0,2.31,.31),.18,claro,1.16)
