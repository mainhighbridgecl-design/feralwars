extends "res://juego3d/mundo/capital.gd"
## Mapa local de la sede. El eje +Z es la entrada. Sin escrituras de progreso.
const ENTRADA := Vector3(0,0.12,15.5)
const ETAPAS := [1,5,10]
const PIEDRAS := ["526077","606d81","738093","82909b"]
const MADERA := "713e32"
const AZUL := "2999ae"
var grado: int
var insignia: Array
var color_gremio: String
var azar := RandomNumberGenerator.new()
var piezas := 0

func generar(reino: String, etapa: int, figura: Array, color: String) -> void:
	assert(etapa in ETAPAS and reino in ["gatos","perros"] and piezas==0)
	bando_actual = reino
	felina = reino=="gatos"
	grado = etapa
	insignia = figura
	color_gremio = color
	techo = "253868" if felina else "92393a"
	borde = "27978e" if felina else "b25530"
	muro = "ffddae" if felina else "89929e"
	tela = "833ea4" if felina else "bb302d"
	azar.seed = 7301
	add_child(_cuerpo)
	_paisaje()
	_solar()
	_marco(0,-11)
	if grado==1:
		_tienda(1.45)
	else:
		_palacio()
	for s in [-1,1]:
		_marco(s*10,-2,-s*PI/2)
		if grado==1:
			_tienda(1.0)
		else:
			_casa(grado==10)
		if grado==10:
			_marco(s*11,7,-s*PI/2)
			_casa(false)
		_marco(s*6.6,10)
		if grado==1:
			_suministros()
		else:
			_fuente() if felina else _brasero()
		_marco(s*4.6,7)
		_pendón()
		_marco(s*6.5,-6)
		_arbol()
		_marco(s*11,11.7)
		_arbol()
		_marco(s*14,-6.4)
		_arbol()
		if grado<10:
			_marco(s*12,5.2)
			_arbol()
		for z in [-4.4,4.4,11.3]:
			_marco(s*3.2,z)
			_bloque(0,1.22,0,0.19,2.44,0.19,VIGA)
			_bloque(0,2.45,0,1.26,0.16,0.21,ORO)
			_farol(-s*0.46,1.96,0)
			_solido(0,1.25,0,0.27,2.5,0.27)
		_marco(s*5.1,2.5)
		_jardin_de_roca()
		if grado==10:
			_marco(s*5.35,-2.7)
			if felina:
				_fuente()
			else:
				_brasero()
		_marco(s*10,-11)
		if grado>=5:
			_torre(6 if grado==5 else 10)
		else:
			_arbol()
	if grado==10:
		for s in [-1,1]:
			_marco(s*4.52,-6.56)
			_bloque(0,3.2,0,0.46,6.4,0.45,VIGA)
			_bloque(0,6.47,0,2,0.19,0.38,ORO)
			_bandera(4.94,0.33,1.92)
			_solido(0,3.13,0,0.56,6.3,0.62)
	_marco(0,0)
	_centro()
	_cerco()
	_marco(0,0)
	_ronda()
	guardias[0].position.z = -5.28
	piezas = _lotes[0].size()+_lotes[1].size()
	_agrupar()


func _paisaje() -> void:
	_marco(0,0)
	_bloque(0,-5.7,0,430,1,430,"428fa3" if felina else "386981")
	for i in 46:
		var a := TAU*i/46
		var radio := azar.randf_range(41,83)
		var h := azar.randf_range(3,16)
		_marco(sin(a)*radio,cos(a)*radio,a)
		for j in 5:
			var w := 15.0-j*3.0
			var c := "526883" if felina else "545e70"
			if j==4 and h>14:
				c = "d5e8ee"
			_bloque(0,-6+h*(j+0.5)/5,0,w,h/5+0.03,w,c)
	for i in 80:
		var a := TAU*i/80
		var radio := azar.randf_range(25,37)
		_marco(sin(a)*radio,cos(a)*radio,a)
		var y := azar.randf_range(-4.5,1.7)
		_bloque(0,y-3.5,0,5.2,7,6.5,"45596a")
		_bloque(0,y,0,5.3,0.6,6.6,"537b5e")
		for j in 4:
			_bloque(0,y+1+j*1.14,0,3.5-j*0.86,1.4,3.5-j*0.86,["163d44","205355","286560","418470"][j])


func _solar() -> void:
	_marco(0,0)
	_bloque(0,-3,0,35.9,5.8,35.9,"525466")
	_bloque(0,-0.24,0,36,0.48,36,"67976e" if felina else "819455")
	_solido(0,-0.5,0,36,1,36)
	for i in 4:
		_marco(0,0,i*PI/2)
		_solido(0,2,18,36,8,0.32)
		for j in 18:
			var h := azar.randf_range(0.6,4.8)
			_bloque(-17+2*j,-5.5+h/2,18,2.03,h,azar.randf_range(1,3),PIEDRAS[j%4])
	_marco(0,0)
	for x in range(-14,15):
		for z in range(-14,18):
			var camino := absi(x)<=2 or (absi(z)<=1 and absi(x)<10) or x*x+z*z<26
			if camino:
				var colores := ["998370","b2977a","b9a181"] if grado==1 else (["908594","a39aaa","9392a2"] if felina else ["929293","a2a09a","adaba1"])
				_bloque(x,0.018,z,0.994,0.044,0.994,colores[azar.randi_range(0,2)])
			elif azar.randf()<0.20:
				_bloque(x,0.013,z,0.85,0.04,0.68,"739f66" if felina else "929c53")
	for s in [-1,1]:
		for z in range(-7,17):
			_bloque(s*2.53,0.047,z,0.14,0.08,0.97,ORO if grado==10 else VIGA)
	if grado==10:
		_bloque(0,0.057,-5.6,3.2,0.038,6,tela)
		for s in [-1,1]:
			_bloque(s*1.38,0.08,-5.6,0.09,0.025,6,ORO)


func _pendón() -> void:
	_solido(0,2,0,0.36,4,0.36)
	_bloque(0,2.16,0,0.17,4.32,0.17,VIGA)
	_bloque(0,4.26,0,2.3,0.13,0.16,ORO)
	_bloque(0,4.54,0,0.23,0.47,0.23,ORO)
	_bandera(3.03,0.11,1.85)


func _bandera(y: float,z: float,w: float) -> void:
	_bloque(0,y,z,w,w*1.24,0.07,color_gremio)
	for s in [-1,1]:
		_bloque(s*w*0.475,y,z,w*0.05,w*1.26,0.09,ORO)
	for i in 4:
		_bloque(0,y-w*(0.63+i*0.065),z,w*(1-i*0.22),w*0.07,0.08,color_gremio)
	var u := w/12
	for j in 9:
		for i in 9:
			if insignia[j][i]=="1":
				_bloque((i-4)*u,y+(4-j)*u,z+0.05,u*1.01,u*1.01,0.045,"ffda83",true)


func _tienda(k: float) -> void:
	_solido(0,k,0,4.7*k,2*k,4.6*k)
	for j in 9:
		var ancho := (5.0-j*0.52)*k
		_bloque(0,(0.2+j*0.38)*k,0,ancho,0.41*k,4.8*k,tela if j%4==0 else "e4b579")
		_bloque(0,(0.2+j*0.38)*k,2.43*k,ancho*0.45,0.41*k,0.15*k,VIGA)
	_bloque(0,3.52*k,0,0.26*k,0.22*k,5.7*k,MADERA)
	_bandera(2.57*k,2.6*k,1.08*k)
	if felina:
		for s in [-1,1]:
			for j in 4:
				_bloque(s*(0.4+j*0.29)*k,(3.46+j*0.13)*k,2.35*k,0.36*k,0.25*k,0.28*k,ORO)
	else:
		for s in [-1,1]:
			_bloque(s*0.26*k,3.82*k,2.49*k,0.21*k,1.1*k,0.23*k,MADERA)
	for s in [-1,1]:
		_bloque(s*1.25*k,0.92*k,2.5*k,0.16*k,1.84*k,0.16*k,MADERA)
		_farol(s*1.25*k,1.98*k,2.5*k)


func _jardin_de_roca() -> void:
	_solido(0,0.31,0,3.8,0.62,2.4)
	_bloque(0,0.24,0,3.9,0.48,2.5,PIEDRA)
	_bloque(0,0.49,0,3.55,0.08,2.17,AZUL if felina else "53783e")
	for i in 14:
		var x := azar.randf_range(-1.52,1.52)
		var z := azar.randf_range(-0.85,0.85)
		_bloque(x,0.57,z,0.49,0.14,0.43,"477d58")
		_bloque(x,0.72,z,0.29,0.21,0.28,"ffa1c7" if felina else "ffb343")


func _centro() -> void:
	_solido(0,0.68,0,3,1.36,3)
	for i in 16:
		var a := TAU*i/16
		_bloque(1.65*sin(a),0.23,1.65*cos(a),0.65,0.45,0.48,PIEDRAS[i%4],false,a)
	if grado==1 or not felina:
		for i in 7:
			var a := TAU*i/7
			_bloque(0.7*sin(a),0.4,0.7*cos(a),0.37,0.42,1.25,MADERA,false,a)
			_bloque(0.56*sin(a),0.92,0.56*cos(a),0.45,1.3+(i%3)*0.33,0.45,"ff661c",true)
		_bloque(0,1.14,0,0.79,2.16,0.8,"ffdb45",true)
		if grado==10:
			for i in 4:
				_marco(0,0,i*PI/2)
				_bloque(0,1.25,1.25,0.4,2.5,0.4,VIGA)
				_bloque(0,2.48,1.25,0.58,0.25,0.58,ORO)
	else:
		_bloque(0,0.24,0,2.75,0.41,2.75,AZUL)
		for i in 5:
			var a := TAU*i/5
			_bloque(sin(a),0.83,cos(a),0.4,1.3,0.4,"74e8ff",true,a)
		_bloque(0,1.03,0,1.14,1.55,1.14,"3f568f",false,0.78)
		_bloque(0,1.84,0,1.41,0.17,1.41,ORO,false,0.78)
		for i in 9:
			var a := 1.26-absf(i-4)*0.25
			_bloque(0,2.35+i*0.28,0,a,0.29,a,"91ffff" if i<5 else "dda8ff",true,0.77)


func _piso(y: float,w: float,h: float) -> void:
	_bloque(0,y+h/2,0,w,h,w,muro)
	for j in 4:
		var base := _origen
		_origen = base*Transform3D(Basis(Vector3.UP,j*PI/2),Vector3.ZERO)
		for s in [-1,1]:
			_bloque(s*w*0.48,y+h/2,w/2,0.44,h,0.47,VIGA if felina else PIEDRAS[0])
			for i in 2:
				var x: float = s*w*(0.20+i*0.14)
				_bloque(x,y+h*0.55,w/2+0.05,w*0.105,h*0.53,0.15,VIGA)
				_bloque(x,y+h*0.55,w/2+0.14,w*0.071,h*0.44,0.06,LUZ,true)
				_bloque(x,y+h*0.59,w/2+0.19,w*0.078,0.12,0.05,VIGA)
		_origen = base
	for altura in [y+0.25,y+h-0.2]:
		_bloque(0,altura,0,w+0.69,0.41,w+0.69,VIGA if felina else PIEDRAS[0])


func _corona(y: float,w: float) -> void:
	_bloque(0,y,0,w+0.54,0.42,w+0.54,PIEDRAS[0])
	var n := ceili(w/1.65)
	for s in [-1,1]:
		for i in n:
			var p := w*(float(i)/n-0.5)
			_bloque(p*s,y+0.59,s*w/2,0.85,0.98,0.66,PIEDRAS[2])
			_bloque(s*w/2,y+0.59,-s*p,0.66,0.98,0.85,PIEDRAS[2])


func _palacio() -> void:
	var pisos := 3 if grado==10 else 2
	_solido(0,pisos*2,0,9.6,pisos*4,9.6)
	for i in pisos:
		var w := 9.1-i*1.85
		var y := i*4.3
		_piso(y,w,4.3)
		if felina:
			_tejado(y+4.12,w+2.5,w+2.5,6 if i==pisos-1 else 3)
		else:
			_corona(y+4.3,w)
			if i==pisos-1:
				_tejado(y+4.4,w+0.83,w+0.8,8)
	_bloque(0,1.64,4.74,3.2,3.28,0.32,VIGA)
	_bloque(0,1.56,4.94,2.67,3.12,0.13,MADERA)
	for j in 5:
		_bloque((j-2)*0.51,1.56,5.02,0.054,3.1,0.08,VIGA)
	for s in [-1,1]:
		_bloque(s*1.55,2,5.17,0.29,4,0.38,ORO)
		_farol(s*2.0,3.39,5.28)
		_bloque(0,1.65+s*0.93,5.07,2.69,0.17,0.09,ORO)
	_bandera(6.64,4.06,2.35)
	if grado==10:
		_bandera(10.92,3.1,1.73)
	var alto := pisos*4.3+3.16
	_bloque(0,alto,0,0.21,2.7,0.21,ORO)
	if felina:
		for j in range(-6,7):
			var ext := roundi(sqrt(43-j*j))
			var hueco := roundi(sqrt(maxi(0,30-(j-1)*(j-1))))
			for i in range(-ext,ext+1):
				if absi(i-2)>hueco:
					_bloque(i*0.29,alto+2.65+j*0.29,0,0.3,0.3,0.5,"ffdb77",true)
	else:
		_bloque(1.91,alto+0.6,0,3.8,1.6,0.13,tela)
		_bloque(1.91,alto+0.6,0,3.8,0.19,0.16,ORO)


func _torre(h: float) -> void:
	_solido(0,h/2,0,4.15,h,4.15)
	_bloque(0,h/2,0,4.1,h,4.1,PIEDRAS[1])
	for s in [-1,1]:
		for t in [-1,1]:
			_bloque(s*2,h/2,t*2,0.42,h,0.42,PIEDRAS[0])
	for i in range(1,int(h),2):
		_bloque(0,i,0,4.56,0.27,4.56,PIEDRAS[0])
	_piso(h,4.21,2.65)
	if felina:
		_tejado(h+2.65,6.4,6.4,6)
	else:
		_corona(h+2.65,4.46)
		_bloque(0,h+4,0,0.16,3.5,0.16,MADERA)
		_bloque(1,h+5,0,2,1.04,0.14,tela)
	_bandera(h-1.42,2.32,1.94)


func _cerco() -> void:
	for j in 4:
		_marco(0,0,j*PI/2)
		for i in range(-16,17):
			if j==0 and absi(i)<3:
				continue
			var h := 1.33 if grado==1 else (2.7 if grado==5 else 3.55)
			if grado==1:
				_bloque(i,h/2,16.8,0.84,h+0.22*(i%2),0.49,MADERA)
				_bloque(i,h*0.63,16.8,1.01,0.19,0.57,VIGA)
			else:
				_bloque(i,h/2,16.8,1,h,1.0,PIEDRAS[1+i%2])
				_bloque(i,h,16.8,1.01,0.32,1.31,techo if felina else PIEDRAS[0])
				if felina:
					_bloque(i,h+0.25,16.8,1.0,0.23,0.73,borde)
				elif i%2==0:
					_bloque(i,h+0.41,16.8,1,0.87,1,PIEDRAS[2])
		if j==0:
			for s in [-1,1]:
				_solido(s*9.6,1.6,16.8,14,3.2,1)
		else:
			_solido(0,1.6,16.8,34,3.2,1)
	for s in [-1,1]:
		for t in [-1,1]:
			_marco(s*15,t*15)
			if grado>=5:
				_torre(3.1 if grado==5 else 5.7)
			else:
				_arbol()
		if grado==10:
			for i in range(4):
				_marco(0,0,i*PI/2)
				for j in [6,10]:
					_bloque(s*j,2.5,17.4,1.5,2.76,0.08,tela)
					_bloque(s*j,2.19,17.46,0.22,2.14,0.09,ORO)
					_bloque(s*j,3.34,17.46,1.61,0.16,0.16,ORO)
		_marco(s*3.32,16.5)
		_pendón()
	if grado>=5:
		_marco(0,16.5)
		_bloque(0,4.5,0,8.4,0.55,1.5,VIGA)
		_solido(0,4.5,0,8.4,0.55,1.5)
		if felina:
			_tejado(4.81,9,2.9,3)
		else:
			_bloque(0,5.1,0,8.5,0.74,1.7,PIEDRAS[2])
			for i in range(-3,4,2):
				_bloque(i,5.76,0,1,0.68,1.7,PIEDRAS[1])


func _suministros() -> void:
	_solido(0,0.65,0,2.62,1.3,1.42)
	for p in [Vector2(-0.67,0),Vector2(0.67,0),Vector2(0,1.15)]:
		_bloque(p.x,p.y+0.56,0,1.22,1.08,1.23,"9c623c")
		for s in [-1,1]:
			_bloque(p.x+s*0.42,p.y+0.56,0,0.13,1.12,1.28,VIGA)
			_bloque(p.x,p.y+0.56+s*0.45,0,1.27,0.14,1.3,MADERA)


func _fuente() -> void:
	_solido(0,0.66,0,3.65,1.32,3.8)
	for j in 9:
		var w := 3.5-absf(j-4)*0.44
		_bloque(0,0.12,(j-4)*0.4,w+0.24,0.25,0.4,PIEDRAS[1])
		_bloque(0,0.26,(j-4)*0.4,w,0.08,0.42,AZUL)
	for i in 4:
		_bloque(0,0.57+0.62*i,-0.93,2.2-i*0.32,0.65,1.4-0.16*i,PIEDRAS[i])
		_bloque(0,0.57+0.62*i,-0.19-0.08*i,1.18-i*0.13,0.67,0.29,"6bd3ef",true)
		_bloque(0,0.87+0.62*i,-0.15-0.08*i,1.13-i*0.13,0.08,0.42,"ceffff",true)
	_bloque(0,0.4,0,1.62,0.18,0.69,"b1ffff",true)
	_farol(0,3.31,-0.95)


func _brasero() -> void:
	_solido(0,1.3,0,1.6,2.6,1.6)
	_bloque(0,1.05,0,1.13,2.1,1.13,PIEDRAS[0])
	for i in 3:
		_bloque(0,0.25+i*0.83,0,1.54,0.31,1.54,PIEDRAS[2])
	_bloque(0,2.13,0,1.9,0.29,1.9,MADERA)
	_bloque(0,2.34,0,2.1,0.17,2.1,ORO)
	for j in 3:
		_bloque(0,2.62+j*0.44,0,1.48-j*0.46,0.49,1.48-j*0.46,["ff5119","ff9823","ffda57"][j],true,j*0.52)
