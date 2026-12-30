extends "res://juego3d/mundo/capital.gd"
## Decorado por trozo. Usa las mismas piezas que la fortaleza. El mapa
## conserva sus propios cuerpos físicos incluso en las costuras.

const PASTOS := {
	"gatos":Color("67976e"), "perros":Color("819455"),
	"neutral":Color("759554"), "arena":Color("719472"),
	"pantano":Color("5e896a"), "p_cienaga":Color("728951"),
	"c_selva":Color("549160"), "c_sombra":Color("536679")
}

# Cerezales de Astrava: en estas zonas neutrales algunos parches de bosque
# son cerezos con pétalos (el número es la parte de parches, de 100).
const CEREZALES := {
	"c_paso_oeste":38, "c_paso_este":38, "c_ruinas":45,
	"c_crater":55, "c_espinazo":30, "c_islas":60
}

static func cerezal(zona: String, x: float, z: float) -> bool:
	if not CEREZALES.has(zona):
		return false
	var parche := Vector2i(floori(x/24.0),floori(z/24.0))
	return posmod(hash(Vector3i(parche.x,77,parche.y)),100)<int(CEREZALES[zona])

func _init() -> void:
	_cuerpo.free()
	process_mode = Node.PROCESS_MODE_DISABLED

func _solido(_x: float,_y: float,_z: float,_w: float,_h: float,_d: float) -> void:
	pass

func terminar(padre: Node3D) -> void:
	if _lotes[0].is_empty() and _lotes[1].is_empty():
		queue_free()
		return
	_agrupar()
	padre.add_child(self)

# Los troncos del atlas están centrados en celdas de 3. Validar alto,
# separación y color de la base para excluir muros de ruinas y cactus.
static func identificar(c: Array, ys: Array) -> bool:
	if ys.size() not in [5,6,8] or ys[0] != c[1] or ys[1] != ys[0]+1:
		return false
	var r := int(c[4])
	var g := int(c[5])
	var b := int(c[6])
	if ys.size()==5:
		return (r<50 and g<42 and b<60) or (r>=79 and r<=88 and g<77 and b<62)
	return (r>=90 and r<=132 and g<95 and b<65) or (r>200 and g>190 and r>b+9)

# El centro pertenece a un único trozo. Las hojas antiguas pueden caer
# en otro, así que ambos consultan el mismo índice con dos unidades de margen.
static func mascara(rect: Rect2i, arboles: Dictionary) -> Dictionary:
	var cubos := {}
	for x in range(rect.position.x-2,rect.end.x+2,3):
		for z in range(rect.position.y-2,rect.end.y+2,3):
			var clave := Vector2i(x,z)
			if not arboles.has(clave):
				continue
			var arbol: Dictionary = arboles[clave]
			for j in arbol.alto:
				var radio := 2 if j >= arbol.copa else 0
				for dx in range(-radio,radio+1):
					for dz in range(-radio,radio+1):
						# Las copas de ocho bloques tienen una primera capa completa de 5 × 5.
						if absi(dx)+absi(dz)<4 or (arbol.alto==8 and j==5):
							cubos[Vector3i(x+dx,arbol.y+j,z+dz)] = true
	return cubos

func plantar(pos: Vector3, zona: String, gatos: bool, alto: int, nieve: bool, especie := 0) -> void:
	var variante := posmod(hash(Vector2i(pos.x,pos.z)),97)
	felina = (gatos and variante<76 and zona!="montana") or alto==8 or zona=="c_sombra"
	if especie!=0:
		felina = especie==3
	elif alto!=8 and cerezal(zona,pos.x,pos.z):
		felina = true
	if nieve:
		felina = false
	var escala := Vector3(1.0,alto/(5.7 if felina else 6.33),1.0)
	_origen = Transform3D(Basis(Vector3.UP,variante*0.61).scaled_local(escala),pos)
	if especie!=0:
		var ancho := 1.0+(alto-6)*0.088
		if especie==1:
			# Roble del atlas original, sin rotación. Las tres franjas
			# de la copa conservan la silueta 5x5 sin las cuatro esquinas.
			_origen = Transform3D(Basis.from_scale(Vector3(ancho,alto/6.0,ancho)),pos)
			_bloque(0,1.5,0,1.0/ancho,3,1.0/ancho,"7c5432")
			_bloque(0,4,0,5,2,3,"34803c")
			for lado in [-1,1]:
				_bloque(0,4,lado*2,3,2,1,"34803c")
			_bloque(0,5.5,0,3,1,3,"469648")
			return
		_origen.basis = _origen.basis.scaled_local(Vector3(ancho,1,ancho))
	var inicio: int = _lotes[0].size()
	_arbol()
	if nieve:
		for i in range(2,5):
			var a := 3.86-i*0.69
			_bloque(0,2.87+i*0.86,0,a,0.23,a,"e2f2ff",false,i*0.43)
	elif especie==0 and felina and (alto==8 or zona=="c_sombra"):
		var tonos := ["473765","78519a","b279d0","db9be3"] if zona=="c_sombra" else ["134642","1c6c51","40965f","8eb858"]
		for i in range(inicio+1,_lotes[0].size()):
			var pieza: Array = _lotes[0][i]
			if pieza[1]!=Color(VIGA):
				pieza[1] = Color(tonos[clampi(int((pieza[1].g-0.22)*6),0,3)])

# Sustituye los adornos sin colisión del atlas. Las manzanas antiguas
# quedan fuera de la copa nueva, así que crecen en el arbusto cercano.
func detalle(pos: Vector3, lado: float, color: Color) -> bool:
	_origen = Transform3D(Basis(Vector3.UP,pos.x*3.7+pos.z),pos+Vector3(lado/2,0,lado/2))
	if color==Color8(220,56,52):
		return true
	if color==Color8(64,140,64):
		_bloque(0,0.33,0,1.27,0.66,1.16,"26584a")
		_bloque(-0.17,0.72,0,0.84,0.3,0.82,"44875b")
		_bloque(0.36,0.6,0.25,0.51,0.32,0.68,"639c59")
		_bloque(0.15,0.81,0.42,0.19,0.19,0.19,"eb5953")
	elif is_equal_approx(lado,0.467):
		_bloque(0,0.1,0,0.35,0.2,0.29,"498456")
		_bloque(-0.09,0.26,0,0.24,0.18,0.21,color.to_html(false))
		_bloque(0.17,0.19,0.06,0.15,0.15,0.16,color.to_html(false))
	elif lado<0.6 and color.g>color.r:
		_bloque(0,0.09,0,0.28,0.18,0.19,"578b53")
		_bloque(-0.12,0.15,0,0.12,0.3,0.14,"87ab60")
	elif lado==1 and color.r<=color.b:
		_bloque(-0.1,0.27,0,0.76,0.54,0.77,color.to_html(false))
		_bloque(0.36,0.16,0.22,0.42,0.32,0.42,color.darkened(0.16).to_html(false))
	else:
		return false
	return true

func sitio(tipo: String, tono: String) -> float:
	_paleta(true)
	borde = tono
	match tipo:
		"mazmorra":
			for s in [-1,1]:
				_bloque(1.76*s,1.68,0,0.51,3.45,0.65,VIGA)
				_bloque(1.76*s,0.28,0,0.85,0.56,0.91,PIEDRA)
				_bloque(1.76*s,2.93,0,0.81,0.24,0.85,ORO)
				_farol(1.76*s,2.31,0.53)
			_bloque(0,3.27,0,4.6,0.42,0.88,techo)
			_tejado(3.56,5.1,1.95,3)
			_bloque(0,3.31,0.53,0.66,0.66,0.23,tono,true,PI/4)
			return 6.0
		"torre":
			_bloque(0,0.24,0,1.47,0.48,1.47,PIEDRA)
			_bloque(0,1.6,0,0.76,2.6,0.76,"384864")
			for i in 3:
				_bloque(0,0.57+i*1.09,0,0.97,0.15,0.97,ORO)
			_bloque(0,3.41,0,0.91,1.12,0.91,tono,true)
			for x in [-1,1]:
				for z in [-1,1]:
					_bloque(0.46*x,3.41,0.46*z,0.12,1.16,0.12,VIGA)
			_tejado(4,1.85,1.85,2)
			return 6.1
		_:
			_bloque(0,0.09,0,0.83,0.18,0.83,PIEDRA,false,PI/4)
			for i in 3:
				var h := 0.79 if i==1 else 0.45
				_bloque((i-1)*0.28,0.16+h/2.0,i*0.09,0.22,h,0.22,tono,true,i*0.71)
			return 1.41


func farola(pos: Vector3) -> void:
	_origen = Transform3D(Basis.IDENTITY,pos)
	_bloque(0,0.24,0,0.93,0.48,0.93,PIEDRA)
	_bloque(0,1.71,0,0.44,3.4,0.44,VIGA)
	_bloque(0,2.98,0,0.81,0.12,0.81,ORO)
	_bloque(0,3.46,0,0.69,0.85,0.69,LUZ,true)
	_bloque(0,3.94,0,1.04,0.15,1.04,VIGA)
	_bloque(0,4.09,0,0.64,0.17,0.64,ORO)
