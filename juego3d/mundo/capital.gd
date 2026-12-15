extends Node3D
## Una capital por aparición del índice. Coordenadas locales respecto al centro de la plaza.
const NOMBRES := {"gatos":"Miraluna","perros":"Bastión del Alba"}
const OFICIOS := [
	[-5.6,-5,4,"Forja","Nara","Borin"],
	[5.6,-4,6,"Mercado","Milo","Ayla"],
	[-5.6,5,7,"Monturas","Suri","Roco"],
	[5.6,4,1,"Habilidades","Tao","Vera"]
]
const ORO := "edac48"
const VIGA := "432438"
const LUZ := "ffdf8c"
const PIEDRA := "657285"
var bando_actual: String
var felina: bool
var techo: String
var borde: String
var tela: String
var muro: String
var guardias: Array[Node3D] = []
var vecinos: Array[Node3D] = []
var _carteles: Array[Label3D] = []
var _lotes := [[],[]]
var _origen := Transform3D.IDENTITY
var _cuerpo := StaticBody3D.new()
var _reloj := 0.0

# Se ejecuta sobre la copia local de la zona en el hilo de carga. El suelo
# queda en la misma tabla de alturas y colisiones que el resto del mundo.
static func urbanizar(d: Dictionary, centro: Vector3i, bando: String, planicie := false) -> void:
	var suelo := {}
	for x in range(-4,5):
		for z in range(-4,5):
			suelo[Vector2i(centro.x-1+x*3,centro.z-1+z*3)] = centro.y
	# El valle del atlas original necesita escalones. Las nuevas praderas
	# llegan al nivel de la plaza y mantienen libres los cuatro accesos.
	if not planicie:
		for i in range(1,4):
			suelo[Vector2i(centro.x-1,centro.z-13-i*3)] = centro.y-i
		suelo[Vector2i(centro.x-16,centro.z-1)] = centro.y-1 if bando=="gatos" else centro.y
	for campo in ["cubos","losas"]:
		var originales: Array = d.get(campo,[])
		var paso := 8 if campo=="cubos" else 9
		var salida := []
		var inicio := 0
		for i in range(0,originales.size(),paso):
			var x := floori(float(originales[i])/3.0)*3
			var z := floori(float(originales[i+2])/3.0)*3
			if suelo.has(Vector2i(x,z)):
				if inicio<i:
					salida.append_array(originales.slice(inicio,i))
				inicio = i+paso
		salida.append_array(originales.slice(inicio))
		d[campo] = salida
	for celda in suelo:
		var h: int = suelo[celda]
		var cima := h-h%3
		for y in range(0,cima,3):
			d.cubos.append_array([celda.x,y,celda.y,3,107,83,67,0x7b9760<<2 if y+3==h else 0])
		if h>cima:
			d.losas.append_array([celda.x,cima,celda.y,3,h-cima,107,83,67,0x8a9662<<2])


func _marco(x: float,z: float,angulo := 0.0) -> void:
	_origen = Transform3D(Basis(Vector3.UP,angulo),Vector3(x,0,z))


func _bloque(x: float,y: float,z: float,w: float,h: float,d: float,color: String,brillo := false,giro := 0.0) -> void:
	var b := Basis(Vector3.UP,giro).scaled_local(Vector3(w,h,d))
	_lotes[int(brillo)].append([_origen*Transform3D(b,Vector3(x,y,z)),Color(color)])


func _solido(x: float,y: float,z: float,w: float,h: float,d: float) -> void:
	var c := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(w,h,d)
	c.shape = caja
	c.transform = _origen*Transform3D(Basis.IDENTITY,Vector3(x,y,z))
	_cuerpo.add_child(c)


func _agrupar() -> void:
	for n in 2:
		if _lotes[n].is_empty():
			continue
		var lote := MultiMeshInstance3D.new()
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.use_colors = true
		m.mesh = BoxMesh.new()
		m.instance_count = _lotes[n].size()
		for i in m.instance_count:
			m.set_instance_transform(i,_lotes[n][i][0])
			m.set_instance_color(i,_lotes[n][i][1])
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.roughness = 0.92
		if n==1:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			lote.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		lote.material_override = mat
		lote.multimesh = m
		add_child(lote)
	_lotes.clear()


func _farol(x: float,y: float,z: float) -> void:
	_bloque(x,y,z,0.38,0.54,0.38,LUZ,true)
	for s in [-1,1]:
		_bloque(x,y+s*0.31,z,0.48,0.1,0.48,VIGA)
	_bloque(x,y-0.49,z,0.09,0.3,0.09,tela)


func _tejado(y: float,w: float,d: float,n: int) -> void:
	for i in n:
		var a := w-i*(w-0.9)/n
		var fondo := d-i*(d-0.9)/n if felina else d
		_bloque(0,y+i*0.38,0,a,0.43,fondo,borde if i==0 else techo)
		for s in [-1,1]:
			_bloque(s*a*0.49,y+i*0.38+0.19,0,0.14,0.1,fondo,borde)
			if felina and i<2:
				for t in [-1,1]:
					_bloque(s*a*0.47,y+i*0.38+0.32,t*fondo*0.47,0.51,0.34,0.51,ORO if i==0 else borde)
	_bloque(0,y+n*0.38,0,0.51,0.3,0.55 if felina else d+0.25,ORO)
	if felina:
		_bloque(0,y+n*0.38+0.53,0,0.23,1.02,0.23,ORO)


func _casa(alta: bool) -> void:
	var h := 5.6 if alta else 4.0
	_solido(0,h/2,0,5.0,h,6.0)
	_bloque(0,h/2,0,4.95,h,5.95,muro)
	_bloque(0,0.36,0,5.18,0.72,6.18,PIEDRA)
	for s in [-1,1]:
		for t in [-1,1]:
			_bloque(s*2.4,h/2,t*2.95,0.32,h,0.32,VIGA)
		for x in [-1.6,0,1.6]:
			_bloque(x,1.75,s*3,1.03,1.6,0.13,VIGA)
			_bloque(x,1.75,s*3.08,0.81,1.35,0.08,LUZ,true)
			_bloque(x,1.75,s*3.15,0.09,1.36,0.08,VIGA)
			_bloque(x,1.83,s*3.15,0.86,0.1,0.08,VIGA)
		for z in [-1.6,0,1.6]:
			_bloque(s*2.5,1.8,z,0.12,1.65,1.24,VIGA)
			_bloque(s*2.58,1.8,z,0.09,1.37,1.02,LUZ,true)
			_bloque(s*2.65,1.8,z,0.06,1.4,0.1,VIGA)
			_bloque(s*2.65,1.9,z,0.06,0.1,1.05,VIGA)
		if alta:
			for z in range(-2,3):
				_bloque(s*2.51,4.35,z,0.15,1.34,0.75,VIGA)
				_bloque(s*2.6,4.35,z,0.07,1.1,0.52,LUZ,true)
			for x in range(-2,3):
				_bloque(x,4.35,s*3,0.72,1.25,0.12,VIGA)
				_bloque(x,4.35,s*3.08,0.49,1.03,0.08,LUZ,true)
	for y in [0.75,3.12,h-0.18]:
		_bloque(0,y,0,5.37,0.27,6.33,VIGA)
	_bloque(0,1.43,3.18,1.36,2.86,0.19,"663949")
	_bloque(0,1.42,3.3,0.06,2.82,0.08,ORO)
	for i in 9:
		var color := tela if i%2==0 else "fff0bc"
		_bloque((i-4)*0.52,3.01,3.77,0.52,0.17,1.58,color)
		_bloque((i-4)*0.52,2.80,4.51,0.51,0.35,0.13,color)
	for s in [-1,1]:
		_farol(s*2.32,2.35,3.6)
	_tejado(h,6.1,7.1,6)
	if not felina:
		_bloque(1.36,h+1.26,-1.9,0.86,2.96,0.86,PIEDRA)
		_bloque(1.36,h+2.75,-1.9,1,0.3,1,VIGA)


func _escudo(y: float,z: float) -> void:
	var filas := ["1000001","1100011","1111111","1011101","1111111","0110110","0011100"] if felina else ["0010100","1010101","1000001","0011100","0111110","1111111","1100011"]
	_bloque(0,y,z,2.5,2.6,0.25,VIGA)
	_bloque(0,y,z+0.14,2.27,2.37,0.12,tela)
	for fila in 7:
		for i in 7:
			if filas[fila][i]=="1":
				_bloque((i-3)*0.27,y+(3-fila)*0.27,z+0.23,0.27,0.27,0.13,LUZ,true)


func _puerta() -> void:
	for s in [-1,1]:
		var x: float = s*4.1
		_bloque(x,3.1,0,3.0,6.2,3.3,muro if felina else PIEDRA)
		_solido(x,3.1,0,3.0,6.2,3.3)
		for y in [0.37,3.8,5.86]:
			_bloque(x,y,0,3.35,0.42,3.65,VIGA)
		for t in [-1,1]:
			_bloque(x+t*1.37,3,1.6,0.26,6.0,0.25,borde if felina else "b3bbc2")
		_bloque(x,3.3,1.75,1.52,4.3,0.15,tela)
		for k in 4:
			_bloque(x,1.12-k*0.15,1.75,1.54-k*0.38,0.16,0.15,ORO)
		for k in [-1,1]:
			_bloque(x+k*0.51,3.3,1.85,0.07,4.2,0.07,ORO)
		_farol(x,4.16,2)
		if not felina:
			for a in [-1,0,1]:
				for b in [-1,0,1]:
					if a or b:
						_bloque(x+a*1.22,6.53,b*1.42,0.82,1,0.82,"919ca6")
			_bloque(x,7.37,0,0.12,3.7,0.12,VIGA)
			_bloque(x+s*0.92,8.54,0,1.8,1.14,0.14,tela)
			_bloque(x+s*0.94,8.54,0,1.86,0.16,0.17,ORO)
	_bloque(0,4.85,0,6,1.3,3.1,VIGA)
	_solido(0,4.85,0,5.2,1.3,3.1)
	_bloque(0,4.19,0,5.3,0.17,3.28,ORO)
	_escudo(5.22,1.85)
	if felina:
		_tejado(6.2,12.6,4.6,5)
		_bloque(0,8.55,0,4.45,1.66,2.66,VIGA)
		for i in range(-3,4):
			_bloque(i*0.57,8.55,1.36,0.41,1.14,0.12,LUZ,true)
		_tejado(9.34,6.54,4.1,4)
	else:
		_tejado(5.8,5.1,3.85,6)


func _arbol() -> void:
	_bloque(0,1.7,0,0.53,3.4,0.53,"573139")
	_solido(0,1.6,0,0.55,3.2,0.55)
	if felina:
		for i in 9:
			var x := sin(i*2.4)*1.38
			var z := cos(i*2.4)*1.38
			var y := 3.28+(i%3)*0.48
			_bloque(x/2,2.84,z/2,0.34,1,0.34,VIGA)
			_bloque(x,y,z,1.62,1.24,1.62,["b74374","f37199","ffadc0"][i%3])
			_bloque(x,y+0.61,z,1.17,0.35,1.17,"ffc3cd")
		_bloque(0,4.98,0,2.1,1.4,2.1,"ff9cbc")
	else:
		for i in 5:
			var a := 3.8-i*0.69
			_bloque(0,2.3+i*0.86,0,a,1.18,a,["163f42","18584a","227561","378565","67a767"][i],false,i*0.43)


func _plaza() -> void:
	var paleta := ["b99180","cea58c","d5ac97","c39782"] if felina else ["899399","a0a6a3","8b969e","a3a8aa"]
	for x in range(-13,14):
		for z in range(-13,14):
			if absi(x)>6 and absi(z)>2:
				continue
			var color: String = paleta[posmod(x*13+z*7+x*z,4)]
			if absi(x)==2 or absi(z)==2:
				color = "725367" if felina else "485568"
			_bloque(x,0.007,z,0.982,0.014,0.982,color)
	for i in 48:
		var a := TAU*i/48.0
		for r in [2.85,3.12]:
			_bloque(sin(a)*r,0.024,cos(a)*r,0.39,0.014,0.19,ORO if i%3 else VIGA,false,a)
	# Fuente al sur de la plaza. El sendero se bifurca a sus lados.
	for i in 16:
		var a := TAU*i/16
		_bloque(1.44*sin(a),0.29,5.75+1.44*cos(a),0.62,0.58,0.36,PIEDRA,false,a)
		_bloque(1.44*sin(a),0.61,5.75+1.44*cos(a),0.65,0.11,0.43,"f2d29a",false,a)
		_bloque(0.72*sin(a),0.4,5.75+0.72*cos(a),0.58,0.16,1.36,"48d6d8",true,a)
	_solido(0,0.33,5.75,2.89,0.66,2.89)
	_bloque(0,1.08,5.75,0.86,1.6,0.86,PIEDRA)
	_bloque(0,1.85,5.75,1.38,0.22,1.38,ORO)
	for i in 4:
		var a := i*PI/2
		_bloque(0.75*sin(a),1.15,5.75+0.75*cos(a),0.42,1.5,0.19,"70ecff",true,a)
	_bloque(0,2.22,5.75,0.45,0.69,0.45,LUZ,true,PI/4)
	_solido(0,1.44,5.75,1.43,2,1.43)
	for s in [-1,1]:
		for t in [-1,1]:
			var x: float = s*4.4
			var z: float = t*2.85
			_bloque(x,1.55,z,0.19,3.1,0.19,VIGA)
			_bloque(x,3.12,z,0.81,0.15,0.74,techo)
			_bloque(x,3.28,z,0.43,0.21,0.43,ORO)
			_farol(x,2.71,z)
			_solido(x,1.6,z,0.21,3.2,0.21)
			_bloque(s*6,0.42,t*7.76,2.4,0.22,0.72,"9c5236")
			for k in [-1,1]:
				_bloque(s*6+k*0.89,0.21,t*7.76,0.23,0.42,0.59,VIGA)
			_solido(s*6,0.25,t*7.76,2.4,0.5,0.72)


func _jardin(x: float,z: float) -> void:
	_bloque(x,0.23,z,1.19,0.46,2.78,"854639")
	_bloque(x,0.49,z,1.28,0.13,2.88,"d69350")
	_bloque(x,0.63,z,1.12,0.24,2.63,"236351")
	_solido(x,0.33,z,1.2,0.66,2.8)
	for i in 10:
		var a := x-0.27+(i%2)*0.52
		var b := z-1.08+floorf(i/2.0)*0.53
		var alto := 0.76+0.1*(i%3)
		_bloque(a,alto,b,0.51,0.45,0.52,"429951" if i%2 else "74b840")
		var flor: String = ["ff8299","ffced6","eb5988"][i%3] if felina else ["ffb329","ff7045","fff2c0"][i%3]
		_bloque(a,alto+0.25,b,0.27,0.21,0.29,flor)


func _puesto(indice: int) -> void:
	# El eje local +Z mira hacia la plaza.
	_bloque(0,0.46,3.4,4.4,0.92,0.78,"864332")
	_bloque(0,0.93,3.4,4.53,0.15,0.86,"cc8747")
	_solido(0,0.5,3.4,4.4,1,0.8)
	for k in range(-2,3):
		_bloque(k*0.95,0.45,3.81,0.1,0.91,0.09,ORO)
	for s in [-1,1]:
		for i in 3:
			var x: float = s*(0.84+i*0.47)
			match indice:
				0: # Lingotes y brasero
					for fila in 2:
						_bloque(x,1.1+fila*0.18,3.4,0.38,0.16,0.52,ORO if s>0 else "aebacf")
				1: # Frascos
					var tono: String = ["e65065","5edfbb","6a8aff"][i]
					_bloque(x,1.21,3.4,0.32,0.42,0.32,tono,true)
					_bloque(x,1.47,3.4,0.16,0.14,0.16,"ffce7c")
				2: # Fardos de heno
					_bloque(x,1.24,3.4,0.44,0.48,0.59,"e9b944")
					_bloque(x,1.24,3.4,0.09,0.51,0.61,"a75b35")
				3: # Tomos
					_bloque(x,1.28,3.4,0.32,0.56,0.53,["963844","41498e","157577"][i])
					_bloque(x,1.35,3.68,0.27,0.08,0.05,ORO)


func _guirnalda(z: float) -> void:
	for i in range(-12,13):
		var x := i*0.53
		var y := 4.07+0.009*i*i
		_bloque(x,y,z,0.55,0.065,0.08,VIGA)
		if i%3==0 and i!=0:
			if felina:
				_farol(x,y-0.34,z)
			else:
				_bloque(x,y-0.26,z,0.53,0.52,0.08,tela)
				_bloque(x,y-0.6,z,0.31,0.17,0.08,ORO)


func _ronda() -> void:
	var modelo := "gato_maine_coon" if felina else "perro_rottweiler"
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
	mat.set_shader_parameter("luz_calida",Color("ebbbe4" if felina else "ffbd87"))
	for lado in [-1,1]:
		var guardia := Node3D.new()
		add_child(guardia)
		guardia.position.z = lado*8.75
		for paso in ["camina1","camina2"]:
			var actor := (load("res://arte3d/personajes/%s/%s.glb" % [modelo,paso]) as PackedScene).instantiate() as Node3D
			guardia.add_child(actor)
			for mi in actor.find_children("*","MeshInstance3D",true,false):
				mi.material_override = mat
			actor.visible = paso=="camina1"
		guardias.append(guardia)


# Al cargar una partida anterior puede haber una casa sobre la posición guardada.
func entrada_libre(pos: Vector3) -> Vector3:
	var local := to_local(pos)
	for forma in _cuerpo.get_children():
		if forma.position.y>3.6:
			continue
		var d: Vector3 = forma.transform.affine_inverse()*local
		var tam: Vector3 = forma.shape.size
		if absf(d.x)<tam.x*0.5+0.38 and absf(d.z)<tam.z*0.5+0.38:
			return global_position
	return pos


func _vecino(oficio: Array,indice: int) -> void:
	var modelo := ("gato_angora" if indice%2 else "gato_maine_coon") if felina else ("perro_beagle" if indice%2 else "perro_rottweiler")
	var actor := (load("res://arte3d/personajes/"+modelo+"/quieto.glb") as PackedScene).instantiate() as Node3D
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
	for mi in actor.find_children("*","MeshInstance3D",true,false):
		mi.material_override = mat
	add_child(actor)
	actor.position = Vector3(oficio[0],0,oficio[1])
	actor.rotation.y = atan2(-actor.position.x,-actor.position.z)
	var l := Label3D.new()
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.modulate = Color("ffdf91")
	l.font_size = 42
	l.outline_size = 10
	l.pixel_size = 0.007
	l.position.y = 2.38
	l.text = oficio[4 if felina else 5]+" · "+oficio[3]
	l.visibility_range_end = 7.8
	actor.add_child(l)
	_carteles.append(l)
	vecinos.append(actor)


func _fachada(lado: int, fila: int) -> int:
	# En la isla felina, dejar libre la celda del muñeco de entrenamiento.
	return 11 if felina and lado==1 and fila==1 else 10*lado


func _paleta(gatos: bool) -> void:
	felina = gatos
	techo = "253868" if felina else "92393a"
	borde = "27978e" if felina else "b25530"
	muro = "ffddae" if felina else "89929e"
	tela = "833ea4" if felina else "bb302d"


func construir(bando: String) -> void:
	bando_actual = bando
	name = "Capital_"+bando
	_paleta(bando=="gatos")
	add_child(_cuerpo)
	_plaza()
	for s in [-1,1]:
		for t in [-1,1]:
			_jardin(s*2.99,t*4.62)
	_guirnalda(-6.6)
	_guirnalda(6.6)
	for s in [-1,1]:
		_marco(0,11*s,PI if s==1 else 0.0)
		_puerta()
		for t in [-1,1]:
			_marco(_fachada(s,t),6*t,-s*PI/2)
			_casa(t==1)
			_marco(9*s,11*t)
			_arbol()
	for i in OFICIOS.size():
		var sitio: Array = OFICIOS[i]
		_marco(_fachada(signf(sitio[0]),signi(sitio[1])),signi(sitio[1])*6,-signf(sitio[0])*PI/2)
		_puesto(i)
	var apoyos := []
	for forma in _cuerpo.get_children():
		var tam: Vector3 = forma.shape.size
		if absf(forma.position.y-tam.y*0.5)>0.08:
			continue
		var base: Vector3 = forma.position
		base.y = 0.016
		var ancho := Vector2(tam.x,tam.z)+Vector2.ONE*1.65
		apoyos.append([base,ancho,0.58 if tam.x>1.0 else 0.06,0.36,forma.rotation.y])
	preload("res://juego3d/mundo/contacto.gd").new().fijas(self,apoyos)
	_agrupar()
	_ronda()
	for i in OFICIOS.size():
		_vecino(OFICIOS[i],i)


func cercano(pj: Vector2) -> Dictionary:
	var mejor := 3.0
	var resultado := {}
	for i in vecinos.size():
		var v := vecinos[i]
		var dir := pj-Vector2(v.global_position.x,v.global_position.z)
		var d := dir.length()
		# De cerca, los faroles del toldo no deben tapar el nombre.
		var cartel := _carteles[i]
		if cartel.no_depth_test != (d<3.0):
			cartel.no_depth_test = d<3.0
		if d>0.15 and d<5.0:
			v.rotation.y = atan2(dir.x,dir.y)
		if d<mejor:
			mejor = d
			resultado = {"distancia":d,"pestana":OFICIOS[i][2],"nombre":OFICIOS[i][4 if felina else 5],"servicio":OFICIOS[i][3]}
	return resultado


func _process(delta: float) -> void:
	_reloj += delta
	for i in guardias.size():
		var guardia := guardias[i]
		var tramo := fposmod(_reloj*1.38+2.1+6*i,12.0)
		guardia.position.x = 3.0-absf(tramo-6.0)
		guardia.rotation.y = PI/2 if tramo<6 else -PI/2
		var paso := int(_reloj*4.5+i)%2
		if not guardia.get_child(paso).visible:
			guardia.get_child(1-paso).hide()
			guardia.get_child(paso).show()
	for i in vecinos.size():
		vecinos[i].scale.y = 1.0+0.016*sin(_reloj*2.0+i*1.7)
