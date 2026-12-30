extends "res://juego3d/mundo/capital.gd"
const CorteLunar:=preload("res://juego3d/mundo/corte_lunar.gd")
const MercadoAlba:=preload("res://juego3d/mundo/mercado_alba.gd")
const CentroAlba:=preload("res://juego3d/mundo/plaza_alba.gd")
const Bastion:=preload("res://juego3d/mundo/fortaleza_alba.gd")
const Muelle:=preload("res://juego3d/mundo/muelle_alba.gd")
const Madera17:=preload("res://juego3d/mundo/madera.gd")
## Ciudades grandes: Miraluna (gatos) y Bastión del Alba (perros), pensadas para muchos jugadores.
## El plano viene de juego/datos/ciudades.json (lo genera herramientas/ciudades.py). Coordenadas locales
## respecto al centro de la ciudad (+x este, +z sur); el centro es la aparición del bando más su "desfase".
## El suelo (losas, calles, terrazas, agua y el anillo de bosque) se escribe en los datos de cada zona al
## leerla, igual que la capital de antes; las piezas (murallas, torres, casas, salones) se arman con cajas,
## cilindros, conos y techos a dos aguas, repartidas en lotes por trozo para que lo lejano no se dibuje.

const Contacto := preload("res://juego3d/mundo/contacto.gd")
const RUTA := "res://juego/datos/ciudades.json"
const ALZA := {"T":3,"j":3,"1":1,"2":2,"r":-1}
const LADO_LOTE := 24.0
const VISTA := 80.0
const VISTA_ALTA := 150.0
const AGUA_CIUDAD := [66,140,210]
const TIERRA_LADO := [112,87,69]
const VIDRIO := "ffd27a"

static var _plano := {}

var _extra := {}                 # "malla|brillo" -> [[Transform3D, Color]]
var _patrullas := []             # [desde: Vector3, hasta: Vector3, nodo: Node3D]
var _cupulas: Array[Vector2] = []


# ------------------------------------------------------------------ datos (también en el hilo de carga)

## Se lee la primera vez en el hilo principal (mundo_zonas._ready), antes de que los hilos lo usen.
static func plano() -> Dictionary:
	if _plano.is_empty() and FileAccess.file_exists(RUTA):
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
		if d is Dictionary:
			_plano = d
	return _plano


static func tiene(bando: String) -> bool:
	return plano().has(bando)


static func centro(bando: String, sede: Vector3i) -> Vector2i:
	var p: Dictionary = plano().get(bando, {})
	var des: Array = p.get("desfase", [0, 0])
	return Vector2i(sede.x + int(des[0]), sede.z + int(des[1]))


## Rectángulo del mundo que toca la ciudad, con su anillo de bosque.
static func area(bando: String, sede: Vector3i) -> Rect2i:
	var p: Dictionary = plano().get(bando, {})
	if p.is_empty():
		return Rect2i(sede.x - 15, sede.z - 15, 31, 31)
	var c := centro(bando, sede)
	var filas: Array = p.filas
	var n: int = filas.size() * 3
	return Rect2i(c.x + int(p.x0), c.y + int(p.z0), n, n)


## ¿El punto (local al centro) queda dentro de la muralla?
static func dentro_de_muralla(bando: String, local: Vector2) -> bool:
	var p: Dictionary = plano().get(bando, {})
	if p.is_empty():
		return false
	var limite: float = p.muro
	if str(p.forma) == "cuadrada":
		return maxf(absf(local.x), absf(local.y)) <= limite
	return local.length() <= limite


## Celdas de 3 x 3 (índice x/3, z/3) donde no deben crecer matas: todo lo construido de las dos ciudades.
static func reservas(indice: Dictionary) -> Array:
	var salida := []
	var apariciones: Dictionary = indice.get("aparicion", {})
	for bando in apariciones:
		var p: Dictionary = plano().get(bando, {})
		if p.is_empty():
			continue
		var a: Dictionary = apariciones[bando]
		var c := centro(bando, Vector3i(int(a.x), int(a.y), int(a.z)))
		var i0 := floori((c.x + int(p.x0)) / 3.0)
		var j0 := floori((c.y + int(p.z0)) / 3.0)
		var filas: Array = p.filas
		for j in filas.size():
			var fila: String = filas[j]
			for i in fila.length():
				if not ".amp".contains(fila[i]):
					salida.append(Vector2i(i0 + i, j0 + j))
		for par in p.get("reservar", []):
			salida.append(Vector2i(i0 + int(par[0]), j0 + int(par[1])))
	return salida


## Escribe el suelo de la ciudad en los datos de una zona (o pedazo de zona) que la toca. Solo cambia las celdas
## de 3 x 3 que caen dentro de `rect`. `arboles` es la tabla de árboles de la zona (praderas): se quitan los que
## quedan bajo la ciudad y se agregan los del plano (cerezos, robles y pinos con el mismo modelo del mundo).
static func urbanizar_ciudad(d: Dictionary, rect: Rect2i, sede: Vector3i, bando: String, arboles: Dictionary) -> void:
	var p: Dictionary = plano().get(bando, {})
	if p.is_empty():
		return
	var alto := sede.y
	var c := centro(bando, sede)
	var x0 := c.x + int(p.x0)
	var z0 := c.y + int(p.z0)
	var filas: Array = p.filas
	var suelos: Dictionary = p.get("suelos", {})
	var limite: float = p.muro
	var borde_c: float = p.borde
	var cuadrada := str(p.forma) == "cuadrada"
	if not d.has("cubos"):
		d["cubos"] = []
	if not d.has("losas"):
		d["losas"] = []
	# Tope original de cada celda de 3: [altura, banderas del bloque de arriba].
	var tope := {}
	var cubos: Array = d.cubos
	for i in range(0, cubos.size(), 8):
		if int(cubos[i + 3]) != 3:
			continue
		var k := Vector2i(floori(float(cubos[i]) / 3.0) * 3, floori(float(cubos[i + 2]) / 3.0) * 3)
		var y := int(cubos[i + 1]) + 3
		if not tope.has(k) or y > int(tope[k][0]):
			tope[k] = [y, int(cubos[i + 7])]
	var losas: Array = d.losas
	for i in range(0, losas.size(), 9):
		if int(losas[i + 3]) != 3:
			continue
		var k := Vector2i(floori(float(losas[i]) / 3.0) * 3, floori(float(losas[i + 2]) / 3.0) * 3)
		var y := int(losas[i + 1]) + int(losas[i + 4])
		if not tope.has(k) or y > int(tope[k][0]):
			tope[k] = [y, int(losas[i + 8])]
	# Plano de alturas: celda -> [altura, tipo, banderas de arriba que se conservan].
	var plan := {}
	for j in filas.size():
		var fila: String = filas[j]
		for i in fila.length():
			var t: String = fila[i]
			if t == ".":
				continue
			var celda := Vector2i(x0 + i * 3, z0 + j * 3)
			if not rect.has_point(celda):
				continue
			var lx := float(int(p.x0) + i * 3) + 1.5
			var lz := float(int(p.z0) + j * 3) + 1.5
			var dist := maxf(absf(lx), absf(lz)) if cuadrada else Vector2(lx, lz).length()
			if t == "a" or t == "m" or (t == "w" and dist > limite):
				# Afuera de la muralla el suelo baja (o sube) de a poco hasta el terreno de siempre.
				var o = tope.get(celda)
				if o == null or (int(o[1]) & 3) != 0:
					continue
				var mezcla := smoothstep(0.0, 1.0, clampf((dist - limite) / maxf(borde_c - limite, 1.0), 0.0, 1.0))
				var h := roundi(lerpf(float(alto), float(o[0]), mezcla))
				if t == "a" and h == int(o[0]):
					continue
				plan[celda] = [h, t, int(o[1])]
			else:
				plan[celda] = [alto + int(ALZA.get(t, 0)), t, 0]
	if plan.is_empty():
		return
	# Fuera lo que había en esas celdas (bloques, losas, troncos, adornos).
	for campo in ["cubos", "losas"]:
		var originales: Array = d[campo]
		var paso := 8 if campo == "cubos" else 9
		var salida := []
		var inicio := 0
		for i in range(0, originales.size(), paso):
			var k := Vector2i(floori(float(originales[i]) / 3.0) * 3, floori(float(originales[i + 2]) / 3.0) * 3)
			if plan.has(k):
				if inicio < i:
					salida.append_array(originales.slice(inicio, i))
				inicio = i + paso
		salida.append_array(originales.slice(inicio))
		d[campo] = salida
	for k in arboles.keys():
		if plan.has(Vector2i(floori(k.x / 3.0) * 3, floori(k.y / 3.0) * 3)):
			arboles.erase(k)
	# Columnas nuevas.
	for celda in plan:
		var h: int = plan[celda][0]
		var t: String = plan[celda][1]
		if t == "w":
			var fondo := maxi(0, floori((h - 2) / 3.0) * 3)
			for y in range(0, fondo, 3):
				d.cubos.append_array([celda.x, y, celda.y, 3, TIERRA_LADO[0], TIERRA_LADO[1], TIERRA_LADO[2], (0xb7a26a << 2) if y + 3 == fondo else 0])
			d.losas.append_array([celda.x, fondo, celda.y, 3, maxi(1, h - 1 - fondo), AGUA_CIUDAD[0], AGUA_CIUDAD[1], AGUA_CIUDAD[2], 1])
			continue
		var lado := Color8(TIERRA_LADO[0], TIERRA_LADO[1], TIERRA_LADO[2])
		var arriba: int = plan[celda][2]
		if suelos.has(t):
			var par: Array = suelos[t]
			lado = Color(str(par[1]))
			arriba = (Color(str(par[0])).to_rgba32() >> 8) << 2
		var cima := h - posmod(h, 3)
		for y in range(0, cima, 3):
			d.cubos.append_array([celda.x, y, celda.y, 3, lado.r8, lado.g8, lado.b8, arriba if y + 3 == h else 0])
		if h > cima:
			d.losas.append_array([celda.x, cima, celda.y, 3, h - cima, lado.r8, lado.g8, lado.b8, arriba])
	# Faroles: fuera las luces viejas de esas celdas, adentro las del plano.
	var luces := []
	for l in d.get("luces", []):
		if not plan.has(Vector2i(floori(float(l[0]) / 3.0) * 3, floori(float(l[2]) / 3.0) * 3)):
			luces.append(l)
	for l in p.get("luces", []):
		var w := Vector2(c.x + float(l[0]), c.y + float(l[2]))
		if rect.has_point(Vector2i(floori(w.x), floori(w.y))):
			luces.append([w.x, alto + float(l[1]), w.y, 255, 210, 120, 3.0])
	d["luces"] = luces
	# El muñeco de entrenamiento queda junto a la llegada.
	var des: Array = p.get("muneco", [6, 6])
	var muneco := Vector2i(sede.x + int(des[0]), sede.z + int(des[1]))
	for o in d.get("objetos", []):
		if str(o.get("tipo", "")) != "muneco_entrenamiento":
			continue
		if dentro_de_muralla(bando, Vector2(float(o.x) - c.x, float(o.z) - c.y)) and rect.has_point(muneco):
			o["x"] = muneco.x
			o["z"] = muneco.y
			o["y"] = alto
	# Árboles del plano: el tronco en el centro de su celda, como los de las praderas.
	for a in p.get("arboles", []):
		var celda := Vector2i(floori((c.x + float(a[0])) / 3.0) * 3, floori((c.y + float(a[1])) / 3.0) * 3)
		var clave := celda + Vector2i.ONE
		if not rect.has_point(clave):
			continue
		var y := 0
		if plan.has(celda):
			if str(plan[celda][1]) == "w":
				continue
			y = int(plan[celda][0])
		elif tope.has(celda) and (int(tope[celda][1]) & 3) == 0:
			y = int(tope[celda][0])
		else:
			continue
		var cerca := false
		for dx in [-3, 0, 3]:
			for dz in [-3, 0, 3]:
				if arboles.has(clave + Vector2i(dx, dz)):
					cerca = true
		if cerca:
			continue
		var alto_arbol := int(a[3])
		arboles[clave] = {"y": y, "especie": int(a[2]), "alto": alto_arbol, "copa": alto_arbol, "nieve": false}
		for nivel in range(y, y + ceili(alto_arbol * 0.54)):
			d.cubos.append_array([clave.x, nivel, clave.y, 1, 87, 49, 57, 0])


# ------------------------------------------------------------------ la ciudad en pantalla

## La aparición queda donde la deja el índice: si al volver hay una pieza encima, se vuelve a la llegada.
func entrada_libre(pos: Vector3) -> Vector3:
	var local := to_local(pos)
	for forma in _cuerpo.get_children():
		var d: Vector3 = forma.transform.affine_inverse() * local
		var tam: Vector3 = forma.shape.size
		if absf(d.x) < tam.x * 0.5 + 0.38 and absf(d.z) < tam.z * 0.5 + 0.38 and absf(d.y) < tam.y * 0.5 + 1.0:
			var des: Array = plano()[bando_actual].get("desfase", [0, 0])
			return global_position + Vector3(0.5 - float(des[0]), 0, 0.5 - float(des[1]))
	return pos


## Celda del mundo dentro de la muralla (para el nombre de la región).
func adentro(c: Vector2i) -> bool:
	return dentro_de_muralla(bando_actual, Vector2(c.x + 0.5 - global_position.x, c.y + 0.5 - global_position.z))


const Tejados = preload("res://juego3d/mundo/tejados.gd")

func _tejado(y:float,w:float,d:float,n:int) -> void:
	var alto:=n*0.38
	_forma("fachada",0,y,0,w+0.07,0.26,d+0.07,borde)
	_forma("fachada",0,y-0.155,0,w-0.15,0.11,d-0.15,VIGA)
	_forma("pabellon" if felina else "dos_aguas",0,y+0.13,0,w,alto,d,techo)
	var largo:=d*0.30 if felina else d
	_forma("fachada",0,y+alto+0.155,0,w*0.16 if felina else 0.26,0.17,largo+0.08,borde)
	for s in [-1,1]:
		_forma("bola",0,y+alto+0.26,s*largo*0.5,0.19,0.19,0.19,ORO)
		for t in [-1,1]:
			_forma("fachada",s*(w*0.5-0.14),y-0.01,t*(d*0.5-0.14),0.27,0.31,0.27,ORO)

const Calles = preload("res://juego3d/mundo/calles.gd")
const Paseo = preload("res://juego3d/mundo/paseo.gd")
const Fabrica = preload("res://juego3d/mundo/albanileria.gd")

const Insignias := preload("res://juego3d/mundo/insignias.gd")
const RELIEVES := ["toldo","pendon","banderin","sello","creciente","roseton","chapitel"]
var _telas:ShaderMaterial
var _corte_lunar:=false
var _mercado_alba:=false
var _centro_alba:=false
var _mosaico:ShaderMaterial
var _luces_torre:Array[OmniLight3D]=[]
var _fortaleza:=false
var _en_porton:=false
var _anillo:ShaderMaterial
var _luces_puente:Array[OmniLight3D]=[]
var _puerto:=false
var _oeste:ShaderMaterial
var _surtidor:ShaderMaterial
var _cristales:ShaderMaterial
var _luces_canal:Array[OmniLight3D]=[]
var _ultimo_ocaso:=-1.0

func _iluminar_ribera() -> void:
	if not felina:
		_ocaso()
		return
	for x in [9.3,17.5,25.5,33.5,41.7]:
		for z in [29.0,38.0]:
			var luz:=OmniLight3D.new()
			luz.position=Vector3(x,0.91,z)
			luz.light_color=Color("ffad62")
			luz.shadow_enabled=false
			luz.omni_range=4.7
			luz.omni_attenuation=1.28
			luz.distance_fade_enabled=true
			luz.distance_fade_begin=30.0
			luz.distance_fade_length=6.0
			luz.visible=false
			_luces_canal.append(luz)
			add_child(luz)
	for x in [-84.0,-77.6]:
		for z in [-3.9,4.9]:
			var luz:=OmniLight3D.new()
			luz.position=Vector3(x,1.514,z)
			luz.light_color=Color("ffaf5f")
			luz.omni_range=4.1
			luz.omni_attenuation=1.48
			luz.shadow_enabled=false
			luz.distance_fade_enabled=true
			luz.distance_fade_begin=26.0
			luz.distance_fade_length=6.0
			luz.visible=false
			_luces_canal.append(luz)
			add_child(luz)
	_ocaso()

func _ocaso() -> void:
	if _cristales==null:
		return
	var noche:=1.0-smoothstep(0.04,0.88,float(Engine.get_meta("dia",1.0)))
	if is_equal_approx(noche,_ultimo_ocaso):
		return
	_ultimo_ocaso=noche
	_cristales.set_shader_parameter("noche",noche)
	if _telas!=null:_telas.set_shader_parameter("noche",noche)
	if _mosaico!=null:
		_mosaico.set_shader_parameter("noche",noche)
		for luz in _luces_torre:
			luz.light_energy=3.25*noche
			luz.visible=noche>.002
	if _anillo!=null:
		_anillo.set_shader_parameter("noche",noche)
		for luz in _luces_puente:
			luz.light_energy=3.1*noche
			luz.visible=noche>.002
	if _oeste!=null:_oeste.set_shader_parameter("noche",noche)
	if _surtidor!=null:_surtidor.set_shader_parameter("noche",noche)
	for luz in _luces_canal:
		luz.light_energy=3.25*noche
		luz.visible=noche>0.002

func construir(bando: String) -> void:
	bando_actual = bando
	name = "Ciudad_" + bando
	_paleta(bando == "gatos")
	add_child(_cuerpo)
	var p: Dictionary = plano()[bando]
	for pieza in p.piezas:
		if str(pieza.t) == "cupula":
			_cupulas.append(Vector2(pieza.p[0], pieza.p[2]))
	_corte_lunar=felina and CorteLunar.compatible(p)
	_puerto=bando=="perros" and Muelle.compatible(p)
	_fortaleza=_puerto and Bastion.coincide(p)
	_centro_alba=_fortaleza and CentroAlba.trazado(p)
	_mercado_alba=_centro_alba and MercadoAlba.completo(p)
	for pieza in p.piezas:
		if _puerto and Muelle.barca(pieza):continue
		if _centro_alba and CentroAlba.incrustacion(pieza):continue
		var inicio:int=_lotes[0].size()
		var cristales:int=_lotes[1].size()
		_pieza(pieza)
		Tejados.carpinteria(self,pieza,cristales)
		Fabrica.revestir(self,str(pieza.t),inicio)
		Calles.jardineras(self,pieza)
		if felina and pieza.t=="casa":
			Paseo.enredadera(self,pieza)
	Calles.pavimentar(self,p)
	if bando == "gatos":
		Paseo.bancos(self)
		preload("res://juego3d/mundo/puente.gd").new().montar(self)
		_oeste=preload("res://juego3d/mundo/acceso_oeste.gd").new().montar(self)
		if _corte_lunar:CorteLunar.new().vestir(self,p)
		preload("res://juego3d/mundo/ribera.gd").decorar(self)
		preload("res://juego3d/mundo/pradera.gd").sembrar(self,p)
	elif _puerto:
		_oeste=Muelle.new().montar(self)
		if _fortaleza:_anillo=Bastion.new().vestir(self,p)
		if _centro_alba:_mosaico=CentroAlba.new().adornar(self,p)
		if _mercado_alba:MercadoAlba.new().abrir(self,p)
	_repartir()
	_iluminar_ribera()
	_ronda_ciudad(p.get("guardias", []))
	var oficios: Array = p.get("oficios", [])
	for i in OFICIOS.size():
		var datos: Array = OFICIOS[i].duplicate()
		var sitio: Array = oficios[i] if i < oficios.size() else [OFICIOS[i][0], 0, OFICIOS[i][1], 0]
		datos[0] = float(sitio[0])
		datos[1] = float(sitio[2])
		_vecino(datos, i)
		var actor: Node3D = vecinos[i]
		actor.position.y = float(sitio[1])
		actor.rotation.y = float(sitio[3])
		if _mercado_alba:
			# Elevar los pies a la tarima. La atención usa XZ y la etiqueta conserva su cota.
			actor.position.y+=MercadoAlba.TARIMA
			_carteles[i].position.y-=MercadoAlba.TARIMA


func _marco3(x: float, y: float, z: float, angulo := 0.0) -> void:
	_origen = Transform3D(Basis(Vector3.UP, angulo), Vector3(x, y, z))


static func _pos(pieza: Dictionary) -> Vector3:
	var v: Array = pieza.p
	return Vector3(v[0], v[1], v[2])


## Como _bloque, con otra malla: "cil" (cilindro), "cono", "techo" (a dos aguas, cumbrera a lo largo de z) o "bola".
func _forma(malla: String, x: float, y: float, z: float, w: float, h: float, d: float, color: String, brillo := false, giro := 0.0) -> void:
	var clave := malla + "|" + str(int(brillo))
	if not _extra.has(clave):
		_extra[clave] = []
	var b := Basis(Vector3.UP, giro).scaled_local(Vector3(w, h, d))
	_extra[clave].append([_origen * Transform3D(b, Vector3(x, y, z)), Color(color)])


func _pieza(p: Dictionary) -> void:
	match str(p.t):
		"muro": _muralla(p)
		"torre": _torreon(p)
		"puerta":
			var o := _pos(p)
			_marco3(o.x, o.y, o.z, float(p.g))
			_en_porton=true
			_puerta()
			_en_porton=false
		"caja":
			var o := _pos(p)
			var s: Array = p.s
			_marco3(o.x, o.y, o.z, float(p.get("g", 0.0)))
			_bloque(0, 0, 0, s[0], s[1], s[2], str(p.c), p.has("b"))
			if p.has("k"):
				_solido(0, 0, 0, s[0], s[1], s[2])
		"fuente": _fuente(p)
		"luna": _luna(p)
		"jardin":
			var o := _pos(p)
			_marco3(o.x, o.y, o.z, float(p.g))
			_jardin(-0.7, 0)
			_jardin(0.7, 0)
		"salon": _salon(p)
		"estandarte": _estandarte(p)
		"farol": _farola(p)
		"casa":
			var o := _pos(p)
			_marco3(o.x, o.y, o.z, float(p.g))
			var techo_base := techo
			var muro_base := muro
			techo = str(p.get("te", techo))
			muro = str(p.get("m", muro))
			var primer_tramo:int=_lotes[0].size()
			_casa(int(p.a) == 1)
			if _mercado_alba or _corte_lunar:MercadoAlba.retirar_toldo(_lotes[0],primer_tramo,_origen)
			techo = techo_base
			muro = muro_base
		"puesto": _mostrador(p)
		"tenderete": _tenderete(p)
		"valla": _valla(p)
		"montura": _cuadra(p)
		"tablero": _tablero(p)
		"paloma": _palomar(p)
		"torre_alba": _torre_alba(p)
		"cupula": _cupula(p)
		"esfera":
			var o := _pos(p)
			var r: float = p.r
			_marco3(o.x, o.y, o.z)
			_forma("bola", 0, 0, 0, r * 2, r * 2, r * 2, str(p.c), true)


const Canteria = preload("res://juego3d/mundo/canteria.gd")

func _muralla(p: Dictionary) -> void:
	var a := Vector2(p.a[0], p.a[1])
	var b := Vector2(p.b[0], p.b[1])
	var dir := b - a
	var largo := dir.length()
	if largo < 0.05:
		return
	var medio := (a + b) * 0.5
	var h: float = p.h
	var e: float = p.e
	var c1 := str(p.c)
	var c2 := str(p.c2)
	_marco3(medio.x, float(p.y), medio.y, atan2(-dir.y, dir.x))
	_forma("mortero",0,h*0.5,0,largo+0.06,h,e,"636675" if felina else "494452")
	Canteria.lienzo(self,largo,h,e,c1,hash(medio))
	_solido(0, h * 0.5, 0, largo + 0.06, h, e)
	_forma("mortero",0,0.45,0,largo+0.08,0.9,e+0.5,"525664")
	_bloque(0, h + 0.12, 0, largo + 0.08, 0.24, e + 0.35, c2)
	var n := maxi(1, roundi(largo / 1.7))
	for k in n:
		var x := -largo * 0.5 + (k + 0.5) * largo / n
		for s in [-1, 1]:
			if felina:
				_forma("fachada",x,h+1.16,s*(e*0.5-0.05),largo/n*0.64,0.14,0.55,"b7bbc5")
			_bloque(x, h + 0.68, s * (e * 0.5 - 0.05), largo / n * 0.55, 0.9, 0.42, c1)


func _jardin(x:float,z:float) -> void:
	if not felina:
		super._jardin(x,z)
		return
	_bloque(x,0.23,z,1.19,0.46,2.78,"854639")
	_bloque(x,0.49,z,1.28,0.13,2.88,"d69350")
	_bloque(x,0.56,z,1.12,0.09,2.63,"553a35")
	_solido(x,0.33,z,1.2,0.66,2.8)
	var azar:=RandomNumberGenerator.new()
	azar.seed=hash(_origen*Vector3(x,0,z))
	for i in 10:
		var a:=x-0.27+(i%2)*0.52+azar.randf_range(-0.054,0.054)
		var b:=z-1.08+floorf(i/2.0)*0.53+azar.randf_range(-0.076,0.076)
		var alto:=azar.randf_range(0.84,1.05)
		var flor:String=["ff769f","fff5b5","ef4886","ffc1cc"][azar.randi_range(0,3)]
		_forma("petalo",a,0.711,b,0.741,0.448,0.68,"338156" if i%2 else "569243",false,i*0.71)
		_forma("petalo",a,alto-0.061,b,0.425,0.31,0.52,"89b74c",false,i*1.6)
		for j in 5:
			var ang:=TAU*j/5.0+alto*21.4
			_forma("petalo",a+sin(ang)*0.092,alto+0.099+0.043*cos(ang),b+cos(ang)*0.098,0.161,0.126,0.217,flor,false,ang)
		_forma("petalo",a,alto+0.133,b,0.158,0.142,0.154,"ffbd42")

func _puerta_del_alba()->bool:
	return _puerto and (_origen.origin.is_equal_approx(Vector3(-72.,0.,0.)) or (_fortaleza and _en_porton))

func _puerta() -> void:
	if _puerta_del_alba():
		# Se conservan los pilares, el dintel y todos sus sólidos.
		# En los tres puentes se sustituyen además las banderas rígidas.
		var primero:int=_lotes[0].size()
		super._puerta()
		var local:=_origen.affine_inverse()
		for j in range(_lotes[0].size()-1,primero-1,-1):
			var lugar:Vector3=local*_lotes[0][j][0].origin
			var bandera:=_fortaleza and _origen.origin.x>-71. and absf(lugar.y-8.54)<.01
			if bandera or is_equal_approx(lugar.z,1.75) or (is_equal_approx(lugar.z,1.85) and is_equal_approx(lugar.y,3.3)):
				_lotes[0].remove_at(j)
		return
	if not felina:
		super._puerta()
		return
	# Conservar el bastidor y todos los sólidos del generador original.
	var inicio:int=_lotes[0].size()
	super._puerta()
	var inversa:=_origen.affine_inverse()
	for i in range(_lotes[0].size()-1,inicio-1,-1):
		var pieza:Transform3D=_lotes[0][i][0]
		var p:=inversa*pieza.origin
		var pano:=absf(p.z-1.75)<0.01 and absf(absf(p.x)-4.1)<0.01
		var hilo:=absf(p.z-1.85)<0.01 and absf(p.y-3.3)<0.01
		if pano or hilo:_lotes[0].remove_at(i)
	for x in [-4.1,4.1]:
		_forma("pendon",x,5.59,1.994,1.76,4.97,1.0,tela)
		_forma("fachada",x,5.59,1.98,2.07,0.11,0.18,ORO)
		_forma("fachada",x,4.61,2.04,0.072,0.093,0.71,VIGA)
		for s in [-1,1]:_forma("bola",x+1.02*s,5.59,1.98,0.155,0.155,0.155,ORO)

func _escudo(y:float,z:float) -> void:
	if _puerta_del_alba():return
	if not felina:
		super._escudo(y,z)
		return
	var portico:=is_equal_approx(z,1.85)
	var escala:=0.84 if portico else 1.0
	var vuelo:=0.56 if portico else 0.0
	_forma("sello",0,y-0.08,z+vuelo,escala,escala,escala,"ffffff")
	_forma("fachada",0,y-0.08,z+vuelo*0.5-0.16,1.36,1.39,0.39+vuelo,VIGA)

func _farol(x:float,y:float,z:float) -> void:
	if _puerta_del_alba():
		super._farol(x,y,z+.55)
		return
	if not felina:
		super._farol(x,y,z)
		return
	if is_equal_approx(y,4.16) and is_equal_approx(z,2.0):z=2.35
	_forma("bola",x,y,z,0.455,0.634,0.455,LUZ,true)
	for s in [-1.0,1.0]:
		_forma("cil",x,y+s*0.27,z,0.35,0.074,0.35,VIGA)
		_forma("cil",x,y+s*0.212,z,0.37,0.028,0.37,ORO)
	_forma("cono",x,y+0.365,z,0.527,0.16,0.527,"314159")
	_forma("bola",x,y+0.451,z,0.117,0.117,0.117,ORO)
	_forma("cil",x,y-0.398,z,0.055,0.25,0.055,ORO)
	_forma("suave_cono",x,y-0.529,z,0.146,0.207,0.146,"cf3957")

func _torreon(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	var h: float = p.h
	_marco3(o.x, o.y, o.z)
	Canteria.torre(self,r,h,str(p.m),hash(o))
	_forma("suave_cil", 0, h * 0.5, 0, r * 2, h, r * 2, "aa907b" if felina else "686878")
	_solido(0, h * 0.5, 0, r * 1.45, h, r * 1.45)
	_forma("suave_cil", 0, 0.5, 0, r * 2 + 0.5, 1.0, r * 2 + 0.5, PIEDRA)
	_forma("suave_cil", 0, h + 0.2, 0, r * 2 + 0.7, 0.4, r * 2 + 0.7, VIGA)
	if _fortaleza and Bastion.del_anillo(p):return
	var alto_techo := r * 1.9
	if felina:
		_forma("chapitel",0,h+0.4+alto_techo*0.5,0,r+0.54,alto_techo,r+0.54,str(p.te))
		_forma("suave_cil",0,h+0.325,0,r*2+0.89,0.075,r*2+0.89,ORO)
		if o.is_zero_approx():
			# Fuste del surtidor, con cuatro rosetones.
			for y in [4.19,4.51,10.90,14.40,14.72]:
				_forma("suave_cil",0,y,0,3.42 if y==4.19 or y==14.72 else 3.27,0.119,3.42 if y==4.19 or y==14.72 else 3.27,ORO)
			for lado in 4:
				var a:=lado*PI*0.5
				_forma("roseton",1.63*sin(a),12.63,1.63*cos(a),1.04,1.04,1.04,"ffffff",false,a)
				_forma("fachada",1.858*sin(a),10.762,1.858*cos(a),1.79,0.086,0.482,ORO,false,a)
				_forma("pendon",2.022*sin(a),10.75,2.022*cos(a),1.52,5.89,1.0,"533b8e",false,a)
	else:
		_forma("cono", 0, h + 0.4 + alto_techo * 0.5, 0, r * 2 + 1.0, alto_techo, r * 2 + 1.0, str(p.te))
	var punta := h + 0.4 + alto_techo
	_forma("bola", 0, punta + 0.1, 0, 0.45, 0.45, 0.45, ORO)
	_bloque(0, punta + 0.9, 0, 0.1, 1.4, 0.1, VIGA)
	if felina:
		_forma("banderin",0.032,punta+1.2,0,1.64,0.74,1.0,str(p.pu))
	else:
		_bloque(0.45, punta + 1.3, 0, 0.8, 0.5, 0.06, str(p.pu))
	for k in 4:
		var a := k * TAU / 4 + PI / 4
		_bloque(sin(a) * r, h * 0.62, cos(a) * r, 0.5, 1.1, 0.5, VIDRIO, true, a)
		_bloque(sin(a) * (r + 0.05), h * 0.62 + 0.65, cos(a) * (r + 0.05), 0.75, 0.18, 0.55, VIGA, false, a)


func _fuente(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	var agua := str(p.c)
	_marco3(o.x, o.y, o.z)
	Fabrica.anillo(self,r,0,0.9,Color("9494a3"))
	Fabrica.anillo(self,r*0.25,0.9,2.3,Color("aaa2a0"))
	_forma("cil", 0, 0.45, 0, r * 2, 0.9, r * 2, PIEDRA)
	_forma("cil", 0, 0.95, 0, r * 2 + 0.3, 0.14, r * 2 + 0.3, "f2d29a")
	_forma("cil", 0, 1.6, 0, r * 0.5, 3.2, r * 0.5, PIEDRA)
	_forma("cil", 0, 3.3, 0, r * 0.95, 0.35, r * 0.95, "f2d29a")
	if felina:
		_surtidor=preload("res://juego3d/mundo/fuente.gd").new().crear(self,r)
	else:
		_forma("cil", 0, 0.86, 0, r * 2 - 0.9, 0.1, r * 2 - 0.9, agua, true)
		_forma("cil", 0, 3.43, 0, r * 0.8, 0.1, r * 0.8, agua, true)
		for k in 8:
			var a := k * TAU / 8
			_bloque(sin(a) * r * 0.32, 2.4, cos(a) * r * 0.32, 0.14, 1.6, 0.14, "70ecff", true, a)
	_solido(0, 0.45, 0, r * 1.45, 0.9, r * 1.45)
	_solido(0, 1.6, 0, r * 0.4, 3.2, r * 0.4)
	_marco3(o.x, o.y, o.z, PI / 4)
	_solido(0, 0.45, 0, r * 1.45, 0.9, r * 1.45)


## Media luna flotante: bolas de luz en arco, abierta hacia +x.
func _luna(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	_marco3(o.x, o.y, o.z, float(p.g))
	if felina:
		_forma("creciente",0,0,0,r,r,r,"ffffff")
		_forma("bola",r*0.36,r*0.115,0,r*0.225,r*0.225,r*0.225,"fff2bf",true)
		return
	for k in 13:
		var a := lerpf(0.75, TAU - 0.75, k / 12.0)
		var grueso := r * 0.42 * sin(a * 0.5) + 0.15
		_forma("bola", cos(a) * r * 0.85, sin(a) * r, 0, grueso * 1.6, grueso * 1.6, grueso, "fff2b8", true)


func _salon(p: Dictionary) -> void:
	var o := _pos(p)
	var w: float = p.w
	var d: float = p.d
	var h: float = p.h
	var pared := str(p.m)
	var vidrio := str(p.v)
	_marco3(o.x, o.y, o.z, float(p.g))
	_bloque(0, h * 0.5, 0, w - 0.3, h, d - 0.3, pared)
	_solido(0, h * 0.5, 0, w - 0.3, h, d - 0.3)
	_bloque(0, 0.4, 0, w + 0.2, 0.8, d + 0.2, PIEDRA)
	for s in [-1, 1]:
		for t in [-1, 1]:
			_bloque(s * (w * 0.5 - 0.2), h * 0.5, t * (d * 0.5 - 0.2), 0.6, h, 0.6, VIGA)
	for y in [h * 0.36, h - 0.25]:
		_bloque(0, y, 0, w + 0.05, 0.3, d + 0.05, VIGA)
	var filas := [2.2]
	if h >= 9.0:
		filas.append(h * 0.36 + 2.0)
	for y in filas:
		var nx := maxi(1, int((w - 3.0) / 2.6))
		for k in nx:
			var x := -(nx - 1) * 1.3 + k * 2.6
			for s in [-1, 1]:
				if s == 1 and y < 3.0 and absf(x) < 2.4:
					continue                # la puerta
				_bloque(x, y, s * (d * 0.5 - 0.1), 1.1, 1.6, 0.14, VIGA)
				_bloque(x, y, s * (d * 0.5 - 0.03), 0.85, 1.35, 0.1, vidrio, true)
		var nz := maxi(1, int((d - 3.0) / 2.6))
		for k in nz:
			var z := -(nz - 1) * 1.3 + k * 2.6
			for s in [-1, 1]:
				_bloque(s * (w * 0.5 - 0.1), y, z, 0.14, 1.6, 1.1, VIGA)
				_bloque(s * (w * 0.5 - 0.03), y, z, 0.1, 1.35, 0.85, vidrio, true)
	# puerta, escalón, faroles y escudo
	_bloque(0, 1.6, d * 0.5 - 0.05, 2.6, 3.2, 0.3, "663949")
	_bloque(0, 3.3, d * 0.5, 3.0, 0.25, 0.4, ORO)
	for s in [-1, 1]:
		_bloque(s * 1.4, 1.6, d * 0.5, 0.25, 3.3, 0.4, ORO)
		_farol(s * 2.1, 2.6, d * 0.5 + 0.35)
	_bloque(0, 0.15, d * 0.5 + 0.6, 3.6, 0.3, 1.2, PIEDRA)
	if h >= 8.0:
		_escudo(h * 0.36 + 1.9, d * 0.5 + 0.05)
	# techo
	var mundo_centro := Vector2(o.x, o.z)
	var con_cupula := false
	for c in _cupulas:
		if c.distance_to(mundo_centro) < 1.5:
			con_cupula = true
	_bloque(0, h + 0.12, 0, w + 0.9, 0.25, d + 0.9, str(p.bo))
	if con_cupula:
		for s in [-1, 1]:
			_bloque(0, h + 0.7, s * (d * 0.5 + 0.2), w + 0.6, 0.9, 0.4, pared)
			_bloque(s * (w * 0.5 + 0.2), h + 0.7, 0, 0.4, 0.9, d + 0.6, pared)
		return
	var alto_techo := minf(w, d) * 0.42
	if w >= d:
		_forma("salon_tejas", 0, h + 0.25, 0, d + 1.0, alto_techo, w + 1.0, str(p.te), false, PI / 2)
		_bloque(0, h + 0.3 + alto_techo, 0, w + 1.1, 0.3, 0.4, ORO)
	else:
		_forma("salon_tejas", 0, h + 0.25, 0, w + 1.0, alto_techo, d + 1.0, str(p.te))
		_bloque(0, h + 0.3 + alto_techo, 0, 0.4, 0.3, d + 1.1, ORO)
	var largo := maxf(w, d) * 0.5
	for s in [-1, 1]:
		var punta := Vector3(s * largo, h + 0.25 + alto_techo, 0) if w >= d else Vector3(0, h + 0.25 + alto_techo, s * largo)
		if felina:
			_forma("cono", punta.x, punta.y + 0.55, punta.z, 0.9, 1.2, 0.9, ORO)
		else:
			_bloque(punta.x * 0.6, punta.y - alto_techo * 0.2, punta.z * 0.6, 1.0, 2.4, 1.0, PIEDRA)


func _estandarte(p: Dictionary) -> void:
	var o := _pos(p)
	var h: float = p.h
	_marco3(o.x, o.y, o.z, float(p.g))
	_bloque(0, 0.3, 0, 0.8, 0.6, 0.8, PIEDRA)
	_bloque(0, h * 0.5, 0, 0.2, h, 0.2, VIGA)
	_solido(0, h * 0.5, 0, 0.3, h, 0.3)
	_bloque(0, h - 0.35, 0.12, 2.0, 0.12, 0.12, VIGA)
	if felina:
		_forma("pendon",0,h-0.35,0.25,1.77,h*0.49,1.0,str(p.c))
	else:
		_bloque(0, h - 0.45 - h * 0.2, 0.16, 1.7, h * 0.4, 0.08, str(p.c))
		_bloque(0, h - 0.5 - h * 0.4, 0.17, 1.72, 0.2, 0.09, ORO)
	_forma("bola", 0, h + 0.15, 0, 0.35, 0.35, 0.35, ORO)


func _farola(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z)
	if _centro_alba:
		_solido(0,1.5,0,0.25,3.0,0.25)
		return
	_bloque(0, 0.15, 0, 0.55, 0.3, 0.55, PIEDRA)
	_bloque(0, 1.5, 0, 0.18, 3.0, 0.18, VIGA)
	_solido(0, 1.5, 0, 0.25, 3.0, 0.25)
	_farol(0, 3.35, 0)
	_bloque(0, 3.75, 0, 0.62, 0.12, 0.62, techo)


## Mostrador de un oficio con su toldo. El eje local +z mira a los clientes; quien atiende queda detrás.
func _mostrador(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z, float(p.g))
	if _mercado_alba:
		_solido(0,0.5,3.4,4.4,1,0.8)
		return
	_puesto(int(p.i))
	if felina:Madera17.mostrador(self,true)
	for s in [-1, 1]:
		for z in [1.3, 4.0]:
			_bloque(s * 2.35, 1.55, z, 0.16, 3.1, 0.16, VIGA)
		_farol(s * 2.35, 2.5, 4.15)
	if felina:
		_forma("toldo",0,3.13,2.65,4.97,1.15,3.39,tela)
	else:
		for i in 9:
			_bloque((i - 4) * 0.54, 3.15, 2.65, 0.54, 0.14, 3.4, tela if i % 2 == 0 else "fff0bc")
	_bloque(0, 3.55, 4.3, 2.4, 0.6, 0.1, VIGA)
	_bloque(0, 3.55, 4.36, 2.1, 0.4, 0.05, ORO, true)


func _tenderete(p: Dictionary) -> void:
	var o := _pos(p)
	var color := str(p.c)
	_marco3(o.x, o.y, o.z, float(p.g))
	if _mercado_alba:
		_solido(0,0.45,0,2.2,0.9,1.0)
		return
	_bloque(0, 0.45, 0, 2.2, 0.9, 1.0, "864332")
	_bloque(0, 0.92, 0, 2.3, 0.12, 1.1, "cc8747")
	_solido(0, 0.45, 0, 2.2, 0.9, 1.0)
	for s in [-1, 1]:
		for t in [-1, 1]:
			_bloque(s * 1.15, 1.2, t * 0.95, 0.1, 2.4, 0.1, VIGA)
	if felina:
		_forma("toldo",0,2.42,0,2.57,1.0,2.18,color)
	else:
		for i in 5:
			_bloque((i - 2) * 0.5, 2.45, 0, 0.5, 0.12, 2.2, color if i % 2 == 0 else "fff0bc")
	if felina:
		Paseo.puesto(self,p)
		Madera17.mostrador(self,false)
		return
	var cosas := [color, ORO, "5edfbb"]
	for i in 3:
		_bloque((i - 1) * 0.65, 1.13, 0, 0.42, 0.3, 0.45, cosas[i])


func _valla(p: Dictionary) -> void:
	var a := Vector2(p.a[0], p.a[1])
	var b := Vector2(p.b[0], p.b[1])
	var dir := b - a
	var largo := dir.length()
	if largo < 0.05:
		return
	var medio := (a + b) * 0.5
	var color := str(p.c)
	_marco3(medio.x, float(p.y), medio.y, atan2(-dir.y, dir.x))
	var n := maxi(1, ceili(largo / 1.6))
	if _fortaleza and Bastion.del_puente(p):
		_solido(0,Bastion.PASAMANO*.5,0,largo,Bastion.PASAMANO,0.2)
		return
	if felina and not (is_equal_approx(medio.x,-80.0) and absf(medio.y-0.5)<5):
		Madera17.cerca(self,largo,n)
		_solido(0,0.55,0,largo,1.1,0.2)
		return
	for k in n + 1:
		_bloque(-largo * 0.5 + k * largo / n, 0.55, 0, 0.16, 1.1, 0.16, color)
	for y in [0.45, 0.9]:
		_bloque(0, y, 0, largo, 0.1, 0.08, color)
	_solido(0, 0.55, 0, largo, 1.1, 0.2)


## Cuadra de monturas: cobertizo abierto al frente (+z), fardos, bebedero y barra para atar.
func _cuadra(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z, float(p.g))
	_bloque(0, 1.5, -1.9, 6.0, 3.0, 0.25, VIGA)
	_solido(0, 1.5, -1.9, 6.0, 3.0, 0.3)
	for s in [-1, 1]:
		_bloque(s * 2.9, 1.5, -0.2, 0.25, 3.0, 3.6, VIGA)
		_solido(s * 2.9, 1.5, -0.2, 0.3, 3.0, 3.6)
		_bloque(s * 2.9, 1.5, 1.7, 0.3, 3.0, 0.3, VIGA)
	_forma("techo", 0, 3.7, -0.1, 4.8, 1.4, 6.8, techo, false, PI / 2)
	_bloque(0, 3.05, -0.1, 6.6, 0.2, 4.6, borde)
	for k in 3:
		_bloque(-1.6 + k * 1.6, 0.36, -1.1, 1.1, 0.72, 0.8, str(p.c))
		_bloque(-1.6 + k * 1.6, 0.36, -1.1, 0.12, 0.74, 0.82, "a75b35")
	_bloque(0, 0.3, 1.0, 2.4, 0.6, 0.6, "6b4a32")
	_bloque(0, 0.56, 1.0, 2.1, 0.06, 0.4, "48d6d8", true)
	for s in [-1, 1]:
		_bloque(s * 1.9, 0.6, 2.7, 0.18, 1.2, 0.18, VIGA)
	_bloque(0, 1.05, 2.7, 4.0, 0.14, 0.14, VIGA)


## Tablero de encargos: dos postes, papeles clavados y un tejadito.
func _tablero(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z, float(p.g))
	for s in [-1, 1]:
		_bloque(s * 1.7, 1.45, 0, 0.2, 2.9, 0.2, VIGA)
	_bloque(0, 1.8, 0, 3.2, 1.9, 0.15, "8a5a36")
	_solido(0, 1.45, 0, 3.6, 2.9, 0.3)
	for k in 6:
		_bloque(-1.0 + (k % 3) * 1.0, 1.35 + floorf(k / 3.0) * 0.85, 0.09, 0.62, 0.5, 0.03, "fff0bc" if k % 2 == 0 else "ffe39a")
	_forma("techo", 0, 3.15, 0, 0.9, 0.5, 3.9, techo, false, PI / 2)


## Palomar de viajes: poste, casita, techo de cono y palomas.
func _palomar(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z, float(p.g))
	_bloque(0, 0.6, 0, 0.2, 1.2, 0.2, VIGA)
	_bloque(0, 1.65, 0, 1.2, 0.9, 1.2, muro)
	for s in [-1, 1]:
		_bloque(s * 0.3, 1.65, 0.61, 0.28, 0.3, 0.03, "1a1424")
	_forma("cono", 0, 2.5, 0, 1.7, 0.8, 1.7, techo)
	for k in 3:
		var a := k * 2.1
		_bloque(sin(a) * 0.55, 2.19, cos(a) * 0.55, 0.24, 0.2, 0.34, "f2efe8", false, a)


## Torre del Alba: base ancha, cuatro tramos que se angostan, linterna encendida y techo de punta.
func _torre_alba(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	var h: float = p.h
	_marco3(o.x, o.y, o.z)
	_forma("suave_cil", 0, 1.5, 0, r * 2 + 1.0, 3.0, r * 2 + 1.0, PIEDRA)
	Fabrica.anillo(self,r+0.5,0,3,Color("8a8790"))
	var y := 3.0
	var tramo := (h - 11.0) / 4.0
	for i in 4:
		var radio := r * (0.82 - 0.1 * i)
		Fabrica.anillo(self,radio,y,tramo,Color("b5b4b7"))
		_forma("suave_cil", 0, y + tramo * 0.5, 0, radio * 2, tramo, radio * 2, muro)
		if not _centro_alba:
			_forma("suave_cil", 0, y + tramo, 0, radio * 2 + 0.4, 0.4, radio * 2 + 0.4, ORO)
			for k in 6:
				var a := k * TAU / 6 + i * 0.5
				_bloque(sin(a) * radio, y + tramo * 0.55, cos(a) * radio, 0.7, 1.6, 0.5, VIDRIO, true, a)
		y += tramo
	if not _centro_alba:
		var radio_luz := r * 0.38
		_forma("suave_cil", 0, y + 2.0, 0, radio_luz * 2, 4.0, radio_luz * 2, "ffd27a", true)
		for k in 6:
			var a := k * TAU / 6
			_bloque(sin(a) * radio_luz, y + 2.0, cos(a) * radio_luz, 0.3, 4.0, 0.3, VIGA, false, a)
		_forma("cono", 0, y + 4.0 + 3.0, 0, r * 1.2, 6.0, r * 1.2, techo)
		_forma("bola", 0, y + 10.2, 0, 0.9, 0.9, 0.9, ORO)
	_solido(0, h * 0.5, 0, r * 1.6, h, r * 1.6)
	_marco3(o.x, o.y, o.z, PI / 4)
	_solido(0, 1.5, 0, r * 1.6, 3.0, r * 1.6)


func _cupula(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	_marco3(o.x, o.y, o.z)
	_forma("cil", 0, 0.4, 0, r * 2 + 0.4, 0.8, r * 2 + 0.4, str(p.c2))
	_forma("bola", 0, 0.8, 0, r * 2, r * 1.5, r * 2, str(p.c))
	_forma("cil", 0, 0.8 + r * 0.75 + 0.4, 0, 0.5, 0.8, 0.5, str(p.cr))
	_forma("bola", 0, 0.8 + r * 0.75 + 1.1, 0, 0.7, 0.7, 0.7, str(p.cr), true)


static func _malla(tipo: String) -> Mesh:
	if tipo in RELIEVES:return Insignias.new().malla(tipo)
	if tipo.begins_with("roble"):
		return Madera17.new().construir(int(tipo.right(1)))
	if tipo.begins_with("adoquin"):
		return Calles.new().crear(int(tipo.right(1)))
	if tipo in ["pabellon","dos_aguas","salon_tejas"]:
		return Tejados.new().cubierta(tipo)
	if tipo == "ladrillo":
		return Fabrica.malla()
	if tipo == "sillar":
		return Canteria.sillar()
	if tipo in ["flor", "farol", "bisel", "fachada", "arco", "teja", "petalo"]:
		return preload("res://juego3d/mundo/bordes_miraluna.gd").malla(tipo)
	match tipo:
		"cil", "suave_cil":
			var m := CylinderMesh.new()
			m.top_radius = 0.5
			m.bottom_radius = 0.5
			m.height = 1.0
			m.radial_segments = 24 if tipo.begins_with("suave_") else 14
			m.rings = 1
			return m
		"cono", "suave_cono":
			var m := CylinderMesh.new()
			m.top_radius = 0.0
			m.bottom_radius = 0.5
			m.height = 1.0
			m.radial_segments = 24 if tipo.begins_with("suave_") else 14
			m.rings = 1
			return m
		"techo":
			return PrismMesh.new()
		"bola":
			var m := SphereMesh.new()
			m.radius = 0.5
			m.height = 1.0
			m.radial_segments = 12
			m.rings = 6
			return m
	return BoxMesh.new()


## Mantener los bloques densos a 24 m. Los adornos dispersos comparten lote
## en cuatro bloques contiguos sin mezclar materiales ni rangos de altura.
func _lado_lote(tipo:String) -> float:
	if not felina and (tipo.begins_with("roble") or tipo in ["bisel","fachada","teja","dos_aguas","mortero","sillar","ladrillo"]):return LADO_LOTE*1.5
	if (tipo in RELIEVES or tipo in ["cil","cono","suave_cil","suave_cono","bola","farol"]):
		return LADO_LOTE*2.0
	return LADO_LOTE

## Cada lote se deja de dibujar lejos de la cámara.
## Lo alto (torres, techos) se ve desde más lejos.
func _repartir() -> void:
	var fuentes := {"caja|0": _lotes[0], "caja|1": _lotes[1]}
	for clave in _extra:
		fuentes[clave] = _extra[clave]
	var materiales: Array[Material] = []
	for n in 2:
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.roughness = 0.92
		if n == 1:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		materiales.append(mat)
	_cristales=ShaderMaterial.new()
	_cristales.shader=preload("res://juego3d/materiales/cristales.gdshader")
	materiales.append(_cristales)
	_telas=ShaderMaterial.new()
	_telas.shader=preload("res://juego3d/mundo/insignias.gdshader")
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(_telas)
	materiales.append(_telas)
	var cantera:=ShaderMaterial.new()
	cantera.shader=preload("res://juego3d/mundo/patina.gdshader")
	cantera.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	materiales.append(cantera)
	var mallas := {}
	var lotes := {}
	for clave in fuentes:
		var partes: PackedStringArray = str(clave).split("|")
		for item in fuentes[clave]:
			var t: Transform3D = item[0]
			var lejos := t.origin.y > 14.0
			var forma := partes[0]
			match forma:
				"caja":
					var tam := t.basis.get_scale().abs()
					forma = "bisel" if tam[tam.max_axis_index()] < 3.0 and (not felina or Rect2(-10,8,62,44).has_point(Vector2(t.origin.x,t.origin.z))) else "fachada"
				"techo":
					forma = "teja"
				"cil","cono":
					if t.basis.get_scale().abs().length()>0.98:forma="suave_"+forma
			if partes[1]=="0" and forma in ["fachada","mortero","bisel"]:
				var tinte:Color=item[1]
				var codigo:=tinte.to_html(false)
				var medida:=t.basis.get_scale().abs()
				var tabla:=codigo in ["804639","944f39","ad613c","9b5130","bc754a","744030","c37a40","8a482b","ae673c","98532e","925033","814527","a35b30","834328","cc8747","553744","b08b70","e3a960","8a5a36","6b4a32","6d4f3a"]
				var viga:=codigo==VIGA and medida.y>1.07 and maxf(medida.x,medida.z)<0.72
				if (tabla or viga) and medida[medida.max_axis_index()]>0.28:
					var semilla:=hash(t.origin)
					forma="roble"+str(posmod(semilla,4))
					t=Madera17.orientar(t)
					if semilla&4:
						t.basis=Basis(-t.basis.x,-t.basis.y,t.basis.z)
					if semilla&8:
						t.basis=Basis(-t.basis.x,t.basis.y,-t.basis.z)
					item=[t,(Color("754031") if viga else tinte).darkened(posmod(semilla,10)*0.009)]
			var acabado:=partes[1]
			if forma in RELIEVES:acabado="3"
			if acabado=="0" and (forma in ["sillar","ladrillo","pabellon","dos_aguas","salon_tejas"] or forma.begins_with("adoquin")):
				acabado="4"
			if acabado=="1":
				var color:Color=item[1]
				if color.to_html(false) in ["ecac64","90baca","ffd79a","bde1e8","ffd989","ffdf8c","ffd27a"]:
					acabado="2"
			var lado:=_lado_lote(forma)
			var trozo:=Vector2i(floori(t.origin.x/lado),floori(t.origin.z/lado))
			var k := "%s|%s|%d|%d|%d" % [forma, acabado, int(lejos), trozo.x, trozo.y]
			if not lotes.has(k):
				lotes[k] = []
			lotes[k].append(item)
	for k in lotes:
		var partes: PackedStringArray = str(k).split("|")
		var tipo := partes[0]
		var brillo := int(partes[1])
		var lado:=_lado_lote(tipo)
		var centro_lote := Vector3((int(partes[3]) + 0.5) * lado, 0, (int(partes[4]) + 0.5) * lado)
		if not mallas.has(tipo):
			mallas[tipo] = _malla(tipo)
		var lista: Array = lotes[k]
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.use_colors = true
		m.mesh = mallas[tipo]
		m.instance_count = lista.size()
		for i in lista.size():
			var t: Transform3D = lista[i][0]
			m.set_instance_transform(i, Transform3D(t.basis, t.origin - centro_lote))
			m.set_instance_color(i, lista[i][1])
		var lote := MultiMeshInstance3D.new()
		lote.multimesh = m
		lote.material_override = materiales[brillo]
		lote.position = centro_lote
		lote.visibility_range_end = VISTA_ALTA if partes[2] == "1" else VISTA
		# Silueta del anillo. El núcleo de piedra debe seguir visible mientras
		# haya tejados o remates. La sillería menuda conserva el alcance corto.
		if _fortaleza and tipo in ["suave_cil","mortero"]:
			lote.visibility_range_end=VISTA_ALTA+16.
		if brillo==3:lote.extra_cull_margin=0.35
		if brillo in [1,2] or tipo=="creciente":
			lote.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(lote)
	_lotes = [[], []]
	_extra.clear()
	# Sombras de contacto bajo lo que toca el suelo, también por lote.
	var apoyos := {}
	for forma in _cuerpo.get_children():
		var tam: Vector3 = forma.shape.size
		var base_y: float = forma.position.y - tam.y * 0.5
		if absf(base_y - roundf(base_y)) > 0.08 or base_y < -1.5 or base_y > 3.5:
			continue
		var base: Vector3 = forma.position
		base.y = base_y + 0.016
		var trozo := Vector2i(floori(base.x / LADO_LOTE), floori(base.z / LADO_LOTE))
		if not apoyos.has(trozo):
			apoyos[trozo] = []
		var centro_lote := Vector3((trozo.x + 0.5) * LADO_LOTE, 0, (trozo.y + 0.5) * LADO_LOTE)
		apoyos[trozo].append([base - centro_lote, Vector2(tam.x, tam.z) + Vector2.ONE * 1.65, 0.58 if tam.x > 1.0 else 0.06, 0.36, forma.rotation.y])
	for trozo in apoyos:
		var nodo := Node3D.new()
		nodo.position = Vector3((trozo.x + 0.5) * LADO_LOTE, 0, (trozo.y + 0.5) * LADO_LOTE)
		add_child(nodo)
		Contacto.new().fijas(nodo, apoyos[trozo])


## Guardias que caminan ida y vuelta entre dos puntos (las puertas de la muralla).
func _ronda_ciudad(lista: Array) -> void:
	var modelo := "gato_maine_coon" if felina else "perro_rottweiler"
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
	mat.set_shader_parameter("luz_calida", Color("ebbbe4" if felina else "ffbd87"))
	for g in lista:
		var guardia := Node3D.new()
		add_child(guardia)
		for paso in ["camina1", "camina2"]:
			var actor := (load("res://arte3d/personajes/%s/%s.glb" % [modelo, paso]) as PackedScene).instantiate() as Node3D
			guardia.add_child(actor)
			for mi in actor.find_children("*", "MeshInstance3D", true, false):
				mi.material_override = mat
			actor.visible = paso == "camina1"
		var y := float(g[4])
		_patrullas.append([Vector3(g[0], y, g[1]), Vector3(g[2], y, g[3]), guardia])


func _process(delta: float) -> void:
	_ocaso()
	_reloj += delta
	for i in _patrullas.size():
		var desde: Vector3 = _patrullas[i][0]
		var hasta: Vector3 = _patrullas[i][1]
		var guardia: Node3D = _patrullas[i][2]
		var largo := maxf(desde.distance_to(hasta), 0.5)
		var t := fposmod(_reloj * 1.38 / largo + i * 0.37, 2.0)
		var ida := t < 1.0
		guardia.position = desde.lerp(hasta, t if ida else 2.0 - t)
		var dir := (hasta - desde) if ida else (desde - hasta)
		guardia.rotation.y = atan2(dir.x, dir.z)
		var paso := int(_reloj * 4.5 + i) % 2
		if not guardia.get_child(paso).visible:
			guardia.get_child(1 - paso).hide()
			guardia.get_child(paso).show()
	for i in vecinos.size():
		vecinos[i].scale.y = 1.0 + 0.016 * sin(_reloj * 2.0 + i * 1.7)
