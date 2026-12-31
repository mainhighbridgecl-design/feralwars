extends Node3D

const Son := preload("res://juego3d/audio/son.gd")
## Mundo por zonas (regla de arquitectura del mundo, TAREAS.md).
## Lee juego/datos/mundo/indice.json (zonas con origen global y tamaño) y carga cada zona
## (<zona>.json) solo cuando un trozo cercano al jugador la necesita; arma y descarga trozos
## de TROZO×TROZO bloques alrededor del jugador, cruzando zonas sin pantallas de carga.
## Agregar una zona = agregar su archivo y una línea en el índice; este código no cambia.
## Las zonas grandes (continente central) vienen en PEDAZOS ("partes" en el índice, un archivo cada uno): se cargan y
## descargan por pedazo; para el nombre, el nivel y la música la zona sigue siendo una sola.
##
## Cada zona trae "cubos" (lista plana: x, y, z, lado, r, g, b, clase; clase 0 sólido, 1 agua, 2 lava, 3 decoración sin colisión)
## y "losas" (x, y, z, ancho, alto, r, g, b, clase): el tope de 1 o 2 bloques de una columna, para desniveles de 1 bloque.
## El último número también puede traer el color de la cara de arriba: clase + 4 * (r << 16 | g << 8 | b) (0 = mismo color).
## y "luces" (x, y, z, r, g, b, alcance), en bloques y coordenadas globales.

signal region_cambiada(nombre: String, nivel: String, bando: String)

const Accesos := preload("res://juego3d/mundo/accesos_astrava.gd")
const Portada := preload("res://juego3d/mundo/portada_astrava.gd")
var _portadas := {}   # El trozo central es dueño de la fachada, luces y colisiones.

const Capital := preload("res://juego3d/mundo/capital.gd")
## Ciudades grandes (Miraluna y Bastión del Alba): plano en juego/datos/ciudades.json.
const Ciudad := preload("res://juego3d/mundo/ciudad_grande.gd")
const Praderas := preload("res://juego3d/mundo/praderas.gd")
const Ladera:=preload("res://juego3d/mundo/ladera.gd")
const Claro := preload("res://juego3d/mundo/claro_norte.gd")
const Este:=preload("res://juego3d/mundo/oriente.gd")
const Punta:=preload("res://juego3d/mundo/punta_luna.gd")
const Costa := preload("res://juego3d/mundo/costa.gd")
const Rapidos := preload("res://juego3d/mundo/rapidos.gd")
const Senda := preload("res://juego3d/mundo/senda.gd")
## Círculo de los Elementos (santuarios): su explanada se aplana al leer las partes del mapa que toca.
const Circulo := preload("res://juego3d/santuarios/circulo.gd")
## Castillos reales (El Gran Guardián de los perros y La Gran Esfinge de los gatos): su podio se escribe al leer las partes del mapa que toca y el
## castillo se arma cuando el jugador se acerca (juego/datos/castillos.json).
const Castillo := preload("res://juego3d/mundo/castillo_real.gd")
var castillos := {}                  # bando -> castillo armado
var _praderas: Dictionary = {}
var _en_capital := false
var _sedes := {}
var capital: Capital
var _ultimo_centro := Vector2i(-9999,-9999)

const TROZO := 24                    # bloques por lado de cada trozo (múltiplo de 3)
const RADIO := 2                     # trozos cargados alrededor del jugador (5×5)
const RADIO_DESCARGA := 3
## Zonas que se leen por adelantado en otro hilo (a esta distancia en trozos, más allá de RADIO_DESCARGA): leer una
## zona grande del continente central tarda medio segundo en PC y más en el celular; hecho en el hilo principal
## congelaba el juego al cruzar de zona. El hilo solo arma tablas propias; el principal las junta con merge().
const PRECARGA := 4
const TROZOS_POR_CUADRO := 1
const ALTO_MURO := 10.0              # muro invisible sobre el agua y la lava
const ENERGIA_LUZ := 3.2
const ALCANCE_LUZ := 3.0             # multiplica el "alcance" de cada luz

@export_file("*.json") var ruta_indice := "res://juego/datos/mundo/indice.json"

var zonas: Array = []                # [{id, archivo, nombre, nivel, bando, rect: Rect2i}]
var _partes: Array = []              # lo que se carga: [{id, archivo, rect}] (una por zona, o sus pedazos)
var inicio := Vector2i.ZERO
var pos_muneco := Vector2i.ZERO
var objetivo: Node3D = null
var region_actual := -2

var _carpeta := ""
var _zonas_cargadas := {}            # id -> {"cubos": [...], "claves": [...]}
var _cubos_por_trozo := {}           # Vector2i -> {id de zona: Array de cubos (8 enteros c/u)}
var _luces_por_trozo := {}           # Vector2i -> {id de zona: Array de luces}
var _losas_por_trozo := {}           # Vector2i -> {id de zona: Array de losas (9 números c/u)}
var _losa_en := {}                   # Vector2i(x, z) del origen -> [y, alto, clase]: el tope de 1 o 2 bloques de una columna
var _ocupado := {}                   # Vector4i(x, y, z, lado) -> clase
const Contacto = preload("res://juego3d/mundo/contacto.gd")
var _suelo_contacto := {}
var _sombras: Contacto

const Decorado = preload("res://juego3d/mundo/vegetacion_viva.gd")
const Distribucion = preload("res://juego3d/mundo/distribucion.gd")
var _distribucion := Distribucion.new()
var _transicion:=preload("res://juego3d/mundo/transicion.gd").new()
const Paisaje = preload("res://juego3d/mundo/paisaje.gd")
const Cardon:=preload("res://juego3d/mundo/cardon.gd")
const Secano:=preload("res://juego3d/mundo/secano.gd")
const Glaciar:=preload("res://juego3d/mundo/glaciar.gd")
var _nevadas:={}
const Relieve:=preload("res://juego3d/mundo/relieve.gd")
const Estanque:=preload("res://juego3d/mundo/estanque.gd")
const Humedal:=preload("res://juego3d/mundo/humedal.gd")
const Barranca:=preload("res://juego3d/mundo/barranca.gd")
var _barrancas:={}
var _relieve:={}
const Carbon=preload("res://juego3d/mundo/carbon.gd")
var _carbon:Carbon
var _mar_islas:MeshInstance3D
var _islas_lejos:={} # Un fondo por sector, sin cuerpos físicos ni sombras.
var _arboles := {}
var _columnas := {}                  # Vector3i(x, z, lado) -> Array de y (orígenes de cubos)
var _lados := {}                     # tamaños de cubo usados
var _bloqueadas := {}                # Vector2i -> true (celdas ocupadas por objetos, como el muñeco)
var _trozos := {}                    # Vector2i -> Node3D
var _pendientes: Array[Vector2i] = []
var _material: ShaderMaterial = null
var _tareas := {}                     # id de zona -> id de tarea del WorkerThreadPool (leyendo en otro hilo)
var _listas := {}                     # id de zona -> tablas ya armadas por el hilo (falta juntarlas)
var _mutex := Mutex.new()
var _material_agua: ShaderMaterial = null


var _brisa := ShaderMaterial.new()
var _nivel_vegetacion := 2

func poner_calidad(n: int) -> void:
	_nivel_vegetacion = n
	if is_instance_valid(_carbon):_carbon.poner_calidad(n)
	for trozo in _trozos.values():
		for nodo in trozo.get_children():
			if nodo is Decorado:
				nodo.poner_calidad(n)

func _ready() -> void:
	_brisa.shader = Decorado.BRISA
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(_brisa)
	add_to_group("astra_calidad")
	if ruta_indice=="res://juego/datos/mundo/indice.json":add_to_group("mundo_exterior")
	_carpeta = ruta_indice.get_base_dir()
	if ruta_indice=="res://juego/datos/mundo/indice.json":
		_praderas = JSON.parse_string(FileAccess.get_file_as_string(Praderas.RUTA))
	var d: Dictionary = JSON.parse_string(FileAccess.open(ruta_indice, FileAccess.READ).get_as_text())
	if not _praderas.is_empty():
		_sombras = Contacto.new()
		add_child(_sombras)
		var aventura: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/aventura.json"))
		_distribucion.configurar(d,aventura)
		for p in aventura.puertas:
			if Accesos.SUELOS.has(p.get("estilo","")):
				_portadas[_trozo_de(Vector2i(p.x,p.z))] = p
	for z in d["zonas"]:
		var zz: Dictionary = z.duplicate()
		zz["rect"] = Rect2i(int(z["origen"]["x"]), int(z["origen"]["z"]), int(z["ancho"]), int(z["largo"]))
		zonas.append(zz)
		var partes: Array = z.get("partes", [])
		if partes.is_empty():
			_partes.append({"id": str(z["id"]), "archivo": str(z["archivo"]), "rect": zz["rect"]})
		for i in partes.size():
			var p: Dictionary = partes[i]
			_partes.append({"id": "%s#%d" % [z["id"], i], "archivo": str(p["archivo"]),
				"rect": Rect2i(int(p["origen"]["x"]), int(p["origen"]["z"]), int(p["ancho"]), int(p["largo"]))})
	for bando in d.get("aparicion",{}):
		if not Capital.NOMBRES.has(bando):
			continue
		var a: Dictionary = d.aparicion[bando]
		var pos := Vector3i(int(a.x),int(a.y),int(a.z))
		if _ciudad_grande(bando):
			# La ciudad grande toca varias partes del mapa: cada una escribe su pedazo de suelo.
			_sedes[bando] = pos
			var area := Ciudad.area(bando,pos)
			for parte in _partes:
				if (parte.rect as Rect2i).intersects(area):
					parte.sede = pos
					parte.faccion = bando
			continue
		for parte in _partes:
			if parte.rect.has_point(Vector2i(pos.x,pos.z)):
				parte.sede = pos
				parte.faccion = bando
				_sedes[bando] = pos
				break
	for p in _portadas.values():
		# Los accesos naturales ya tienen terreno y forma propios en V53.
		if p.estilo in ["cueva","volcan"]:continue
		var base := Rect2i(int(p.x)-13,int(p.z)-13,27,30)
		for parte in _partes:
			if (parte.rect as Rect2i).intersects(base):
				parte.acceso = p
	var area_circulo := Circulo.area()
	for parte in _partes:
		if (parte.rect as Rect2i).intersects(area_circulo):
			parte.circulo = true
	if not _praderas.is_empty():
		for b in Castillo.bandos():
			var area_castillo := Castillo.area(b)
			for parte in _partes:
				if (parte.rect as Rect2i).intersects(area_castillo):
					parte.castillo = true
	inicio = Vector2i(int(d["inicio"]["x"]), int(d["inicio"]["z"]))
	_material = ShaderMaterial.new()
	_material.shader = load("res://juego3d/materiales/cubo_mundo.gdshader")
	_material.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	_material_agua = ShaderMaterial.new()
	_material_agua.shader = load("res://juego3d/materiales/agua_pantano.gdshader")
	preload("res://juego3d/mundo/viento_miraluna.gd").registrar(_material_agua)
	_material_agua.set_shader_parameter("grano",preload("res://juego3d/materiales/grano_ladera.png"))
	_material_agua.set_shader_parameter("riberas",preload("res://juego3d/materiales/riberas_miraluna.png"))


## Arma de inmediato los trozos alrededor de una celda (al aparecer) y deja el resto en cola.
func preparar(c: Vector2i) -> void:
	var t := _trozo_de(c)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			_armar_trozo(t + Vector2i(dx, dz))
	_actualizar_cola(t)


func _process(_delta: float) -> void:
	if objetivo == null or objetivo.has_meta("regreso_caverna"):
		if _sombras!=null:
			_sombras.hide()
		return
	if _sombras!=null:
		_sombras.show()
		_sombras.actualizar(objetivo,self,_suelo_contacto,_nivel_vegetacion)
	var c := celda_de(objetivo.global_position)
	_precargar(_trozo_de(c))
	_actualizar_cola(_trozo_de(c))
	var n := 0
	while n < TROZOS_POR_CUADRO and not _pendientes.is_empty():
		_armar_trozo(_pendientes.pop_front())
		n += 1
	_revisar_region(c)


# ------------------------------------------------------------------ consultas

func celda_de(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


func zona_en(c: Vector2i) -> int:
	for i in zonas.size():
		if (zonas[i]["rect"] as Rect2i).has_point(c):
			return i
	return -1


## Altura del piso de una columna de bloques: arriba del primer tramo de cubos que empieza en y = 0.
## Para el HUD (minimapa, mapa, marcadores), que dibuja cada cuadro: NUNCA carga zonas desde el disco.
## Si la celda está lejos y su zona no está cargada devuelve `defecto`. (Antes el marcador de una misión a
## 1 km cargaba y descargaba su zona en cada cuadro: el juego bajaba de 60 a 7 FPS.)
func superficie_hud(c: Vector2i, defecto: float) -> float:
	if not celda_cargada(c):
		return defecto
	return superficie(c)


func _volcan()->Carbon:
	if not is_instance_valid(_carbon):
		_carbon=Carbon.new()
		_carbon.hide()
		add_child(_carbon)
		_carbon.iniciar()
		_carbon.poner_calidad(_nivel_vegetacion)
	return _carbon


func superficie(c: Vector2i) -> float:
	if not _praderas.is_empty() and Carbon.AREA.has_point(c):return _volcan().celda(c).x
	_asegurar_zonas(Rect2i(c, Vector2i.ONE))
	for lado in _lados:
		var o := Vector2i(floori(float(c.x) / lado) * lado, floori(float(c.y) / lado) * lado)
		var ys: Array = _columnas.get(Vector3i(o.x, o.y, lado), [])
		if ys.is_empty() or int(ys[0]) != 0:
			continue
		var t := 0
		for y in ys:
			if int(y) == t:
				t += lado
			elif int(y) > t:
				break
		var l = _losa_en.get(o)
		if l != null and int(l[0]) == t:
			t += int(l[1])
		return float(t)
	var l0 = _losa_en.get(Vector2i(floori(float(c.x) / 3) * 3, floori(float(c.y) / 3) * 3))
	if l0 != null and int(l0[0]) == 0:
		return float(l0[1])
	return 0.0


## Clase del bloque de arriba de una columna: 0 sólido, 1 agua, 2 lava, 3 decoración, -1 si no hay.
func clase_en(c: Vector2i) -> int:
	if not _praderas.is_empty() and Carbon.AREA.has_point(c):return 2 if _volcan().celda(c).y>0. else 0
	_asegurar_zonas(Rect2i(c, Vector2i.ONE))
	for lado in _lados:
		var o := Vector2i(floori(float(c.x) / lado) * lado, floori(float(c.y) / lado) * lado)
		var l = _losa_en.get(o)
		if l != null:
			return int(l[2])
		var ys: Array = _columnas.get(Vector3i(o.x, o.y, lado), [])
		if ys.is_empty():
			continue
		var k := Vector4i(o.x, int(ys[ys.size() - 1]), o.y, lado)
		if _ocupado.has(k):
			return int(_ocupado[k])
	return -1


## Punto 3D en el centro de la cara de arriba de una columna de bloques.
func centro_celda(c: Vector2i) -> Vector3:
	return Vector3(c.x + 0.5, superficie(c), c.y + 0.5)


func trozos_cargados() -> int:
	return _trozos.size()


# ------------------------------------------------------------------ zonas

func _asegurar_zonas(r: Rect2i) -> void:
	for z in _partes:
		if (z["rect"] as Rect2i).intersects(r) and not _zonas_cargadas.has(z["id"]):
			_cargar_zona(z)


## Empieza a leer en otro hilo las zonas que están a PRECARGA trozos más allá de las cargadas, y junta las que
## ya terminaron (en el hilo principal: merge() de tablas, rápido).
func _precargar(centro: Vector2i) -> void:
	var cerca := Rect2i((centro - Vector2i.ONE * (RADIO_DESCARGA + PRECARGA)) * TROZO,
			Vector2i.ONE * (2 * (RADIO_DESCARGA + PRECARGA) + 1) * TROZO)
	for z in _partes:
		var id: String = z["id"]
		if (z["rect"] as Rect2i).intersects(cerca) and not _zonas_cargadas.has(id) and not _tareas.has(id):
			_tareas[id] = WorkerThreadPool.add_task(_leer_en_hilo.bind(z), false, "zona " + id)
	for id in _tareas.keys():
		if WorkerThreadPool.is_task_completed(_tareas[id]):
			WorkerThreadPool.wait_for_task_completion(_tareas[id])
			_tareas.erase(id)
			_mutex.lock()
			var tablas = _listas.get(id)
			_listas.erase(id)
			_mutex.unlock()
			if tablas != null and not _zonas_cargadas.has(id):
				_juntar_zona(_zona_por_id(id), tablas)


## ¿Está cargado el pedazo de zona de esa celda? (fuera de las zonas no hay nada que cargar)
func celda_cargada(c: Vector2i) -> bool:
	for z in _partes:
		if (z["rect"] as Rect2i).has_point(c):
			return _zonas_cargadas.has(z["id"])
	return true


func _zona_por_id(id: String) -> Dictionary:
	for z in _partes:
		if z["id"] == id:
			return z
	return {}


func _leer_en_hilo(z: Dictionary) -> void:
	var tablas := _leer_zona(z)
	_mutex.lock()
	_listas[z["id"]] = tablas
	_mutex.unlock()


func _cargar_zona(z: Dictionary) -> void:
	var id: String = z["id"]
	if _tareas.has(id):                # ya la está leyendo otro hilo: se espera ese
		WorkerThreadPool.wait_for_task_completion(_tareas[id])
		_tareas.erase(id)
		_mutex.lock()
		var tablas = _listas.get(id)
		_listas.erase(id)
		_mutex.unlock()
		if tablas != null:
			_juntar_zona(z, tablas)
			return
	_juntar_zona(z, _leer_zona(z))


## ¿Este bando usa la ciudad grande? Solo en el mundo con praderas (el estilo actual) y si su plano existe.
func _ciudad_grande(bando) -> bool:
	return not _praderas.is_empty() and Ciudad.tiene(str(bando))


## Lee el archivo de una zona y arma sus tablas propias (sin tocar las del mundo: se puede correr en otro hilo).
func _leer_zona(z: Dictionary) -> Dictionary:
	var texto := FileAccess.get_file_as_string(_carpeta.path_join(str(z.archivo)))
	var d: Dictionary = JSON.parse_string(texto)
	var arboles := {}
	if _praderas.has(z.archivo):
		var plano: Dictionary = _praderas[z.archivo]
		if texto.replace("\r\n","\n").sha256_text()==plano.sha:
			arboles = Praderas.aplicar(d,plano)
		else:
			push_warning("Mapa editado, regenerar con herramientas/praderas.py: "+str(z.archivo))
	if z.has("sede"):
		if _ciudad_grande(z.faccion):
			Ciudad.urbanizar_ciudad(d,z.rect,z.sede,z.faccion,arboles)
		else:
			Capital.urbanizar(d,z.sede,z.faccion,not arboles.is_empty())
	if z.has("circulo"):
		Circulo.urbanizar(d,z.rect)
	if z.has("castillo"):
		Castillo.urbanizar(d,z.rect,arboles)
	if z.has("acceso"):
		Accesos.despejar(d,z.acceso,arboles)
	var cubos: Array = d["cubos"]
	var ocupado := {}
	var columnas := {}
	var lados := {}
	var cubos_t := {}
	var losa_en := {}
	var losas_t := {}
	var luces_t := {}
	var bloqueadas := {}
	var muneco = null
	for i in range(0, cubos.size(), 8):
		if (int(cubos[i + 7]) & 3) == 3:
			# adorno (flor, piedrita, fruto): puede tener medidas con decimales, no tapa caras ni cuenta como suelo
			_lista(cubos_t, _trozo_de(Vector2i(floori(float(cubos[i])), floori(float(cubos[i + 2]))))).append(cubos.slice(i, i + 8))
			continue
		var x := int(cubos[i]); var y := int(cubos[i + 1]); var zc := int(cubos[i + 2]); var s := int(cubos[i + 3])
		if s==1 and d.id=="c_islas" and int(cubos[i+4])==150 and int(cubos[i+5])==92 and int(cubos[i+6])==232:
			var pilar=preload("res://juego3d/mundo/pasarelas.gd").PILARES.get(Vector2i(x,zc))
			if pilar!=null:
				if y>=pilar.y:continue
				x=pilar.x
				zc=pilar.z
				cubos[i]=x
				cubos[i+2]=zc
		ocupado[Vector4i(x, y, zc, s)] = int(cubos[i + 7]) & 3
		lados[s] = true
		var kc := Vector3i(x, zc, s)
		if not columnas.has(kc):
			columnas[kc] = []
		columnas[kc].append(y)
		_lista(cubos_t, _trozo_de(Vector2i(x, zc))).append(cubos.slice(i, i + 8))
	for kc in columnas:
		columnas[kc].sort()
	var cimas := {}
	for lote in cubos_t.values():
		for c in lote:
			if c[3]!=1 or (int(c[7])&3)!=0 or posmod(int(c[0]),3)!=1 or posmod(int(c[2]),3)!=1:
				continue
			var centro := Vector2i(c[0],c[2])
			var ys: Array = columnas[Vector3i(centro.x,centro.y,1)]
			if c[1]==ys.back() and c[6]>210:
				cimas[centro] = true
			if not arboles.has(centro) and Paisaje.identificar(c,ys):
				var alto: int = ys.back()-ys[0]+1
				arboles[centro] = {"y":ys[0],"alto":alto,"copa":5 if alto==8 else (2 if c[4]<110 else 3)}
	for centro in arboles:
		arboles[centro].nieve = cimas.has(centro)
	# losas: x, y, z, ancho, alto, r, g, b, clase (+ color de arriba): la parte de arriba de la columna, de 1 o 2 bloques
	var losas: Array = d.get("losas", [])
	for i in range(0, losas.size(), 9):
		var o := Vector2i(int(losas[i]), int(losas[i + 2]))
		losa_en[o] = [int(losas[i + 1]), int(losas[i + 4]), int(losas[i + 8]) & 3]
		_lista(losas_t, _trozo_de(o)).append(losas.slice(i, i + 9))
	for l in d.get("luces", []):
		_lista(luces_t, _trozo_de(Vector2i(floori(float(l[0])), floori(float(l[2]))))).append(l)
	for o in d.get("objetos", []):
		bloqueadas[Vector2i(int(o["x"]), int(o["z"]))] = true
		if str(o["tipo"]) == "muneco_entrenamiento":
			muneco = Vector2i(int(o["x"]), int(o["z"]))
	var nevadas:={}
	if str(d.id)=="c_glaciar":
		# Usar la tapa pintada, excluyendo el agua, los senderos y las ruinas.
		for conjunto in [cubos_t,losas_t]:
			for lote in conjunto.values():
				for c in lote:
					if c[3]!=3:continue
					var flags:=int(c[-1])
					if (flags&3)!=0 or ((flags>>18)&255)<190 or ((flags>>2)&255)<216:continue
					var origen:=Vector2i(int(c[0]),int(c[2]))
					nevadas[origen]=int(c[1])+(int(c[4]) if c.size()==9 else 3)
	var relieve:=Relieve.leer(str(d.id),cubos_t,losas_t)
	if str(d.id) in ["pantano","p_cienaga"]:
		relieve=Humedal.seleccionar(str(d.id),cubos_t,losas_t)
	var prados:={}
	if str(d.id) in ["p_prado","p_villa","p_cienaga"]:
		prados=Barranca.prados(str(d.id),cubos_t,losas_t)
	return {"prados":prados,"relieve":relieve,"nevadas":nevadas,"arboles":arboles, "ocupado": ocupado, "columnas": columnas, "lados": lados, "cubos": cubos_t, "losa_en": losa_en,
		"losas": losas_t, "luces": luces_t, "bloqueadas": bloqueadas, "muneco": muneco,
		"claves": ocupado.keys(), "celdas_losa": losa_en.keys()}


static func _lista(mapa: Dictionary, t: Vector2i) -> Array:
	if not mapa.has(t):
		mapa[t] = []
	return mapa[t]


## Junta las tablas de una zona con las del mundo (hilo principal).
func _juntar_zona(z: Dictionary, tb: Dictionary) -> void:
	var id: String = z["id"]
	var ocupado: Dictionary = tb["ocupado"]
	var columnas: Dictionary = tb["columnas"]
	_nevadas.merge(tb.nevadas)
	_relieve.merge(tb.relieve)
	_barrancas.merge(tb.prados)
	if id=="c_islas" and _mar_islas==null:
		_mar_islas=Relieve.horizonte(_material_agua)
		add_child(_mar_islas)
		# Cargar solo en el archipiélago. Al acercarse, el detalle reemplaza
		# a la silueta en el mismo cuadro. No ampliar el radio de simulación.
		var escena:=load("res://juego3d/mundo/horizonte_islas.scn") as PackedScene
		if escena!=null:
			var fondo:=escena.instantiate()
			for parte in fondo.get_children():
				var sector:Vector2i=parte.get_meta("isla_lejana")
				_islas_lejos[sector]=parte
				parte.visible=not _trozos.has(sector)
			_mar_islas.add_child(fondo)
	_arboles.merge(tb.arboles)
	_ocupado.merge(ocupado, true)
	var antes := _columnas.size()
	_columnas.merge(columnas, false)
	if _columnas.size() != antes + columnas.size():
		# alguna columna ya era de otra zona (no pasa con zonas sin solaparse): se suman sus cubos
		for kc in columnas:
			if _columnas[kc] != columnas[kc]:
				for y in columnas[kc]:
					if not (_columnas[kc] as Array).has(y):
						_columnas[kc].append(y)
				_columnas[kc].sort()
	_lados.merge(tb["lados"])
	_losa_en.merge(tb["losa_en"], true)
	_bloqueadas.merge(tb["bloqueadas"])
	if tb["muneco"] != null:
		pos_muneco = tb["muneco"]
	for par in [[_cubos_por_trozo, tb["cubos"]], [_losas_por_trozo, tb["losas"]], [_luces_por_trozo, tb["luces"]]]:
		var mapa: Dictionary = par[0]
		var propias: Dictionary = par[1]
		for t in propias:
			if not mapa.has(t):
				mapa[t] = {}
			mapa[t][id] = propias[t]
	_zonas_cargadas[id] = {"prados":tb.prados.keys(),"relieve":tb.relieve.keys(),"nevadas":tb.nevadas.keys(),"arboles":tb.arboles.keys(), "claves": tb["claves"], "rect": z["rect"], "losas": tb["celdas_losa"]}


func _en(mapa: Dictionary, t: Vector2i, id) -> Array:
	if not mapa.has(t):
		mapa[t] = {}
	if not mapa[t].has(id):
		mapa[t][id] = []
	return mapa[t][id]


func _juntar(mapa: Dictionary, t: Vector2i) -> Array:
	var r := []
	for lista in mapa.get(t, {}).values():
		r.append_array(lista)
	return r


func _descargar_zonas_lejanas(centro: Vector2i) -> void:
	# más allá de lo que se precarga (si no, se descargaría lo que se acaba de leer por adelantado)
	var lejos := RADIO_DESCARGA + PRECARGA + 2
	var cerca := Rect2i((centro - Vector2i.ONE * lejos) * TROZO, Vector2i.ONE * (2 * lejos + 1) * TROZO)
	for id in _zonas_cargadas.keys():
		var info: Dictionary = _zonas_cargadas[id]
		var r: Rect2i = info["rect"]
		if r.intersects(cerca):
			continue
		if id=="c_islas" and _mar_islas!=null:
			_islas_lejos.clear()
			_mar_islas.free()
			_mar_islas=null
		for hierba in info.prados:_barrancas.erase(hierba)
		for suelo in info.relieve:_relieve.erase(suelo)
		for helada in info.nevadas:_nevadas.erase(helada)
		for centro_arbol in info.arboles:
			_arboles.erase(centro_arbol)
		for k in info["claves"]:
			_ocupado.erase(k)
			_columnas.erase(Vector3i(k.x, k.z, k.w))
		for o in info.get("losas", []):
			_losa_en.erase(o)
		for tx in range(floori(float(r.position.x) / TROZO), floori(float(r.end.x - 1) / TROZO) + 1):
			for tz in range(floori(float(r.position.y) / TROZO), floori(float(r.end.y - 1) / TROZO) + 1):
				for mapa in [_cubos_por_trozo, _luces_por_trozo, _losas_por_trozo]:
					if mapa.has(Vector2i(tx, tz)):
						mapa[Vector2i(tx, tz)].erase(id)
		_zonas_cargadas.erase(id)


# ------------------------------------------------------------------ trozos

func _trozo_de(c: Vector2i) -> Vector2i:
	return Vector2i(floori(float(c.x) / TROZO), floori(float(c.y) / TROZO))


func _rect_trozo(t: Vector2i) -> Rect2i:
	return Rect2i(t * TROZO, Vector2i(TROZO, TROZO))


func _trozo_valido(t: Vector2i) -> bool:
	var r := _rect_trozo(t)
	for z in zonas:
		if (z["rect"] as Rect2i).intersects(r):
			return true
	return false


func _actualizar_capital(centro: Vector2i) -> void:
	if centro==_ultimo_centro:
		return
	_ultimo_centro = centro
	_actualizar_castillos(centro)
	for bando in _sedes:
		var pos: Vector3i = _sedes[bando]
		var grande := _ciudad_grande(bando)
		var medio := Ciudad.centro(bando,pos) if grande else Vector2i(pos.x,pos.z)
		var distancia := (_trozo_de(medio)-centro).abs()
		# La ciudad grande se arma antes (es más ancha) y se suelta un trozo más lejos, para no rearmarla en el borde.
		var alcance := RADIO
		if grande:
			alcance = 6 if is_instance_valid(capital) and capital.bando_actual==bando else 5
		if maxi(distancia.x,distancia.y)<=alcance:
			if is_instance_valid(capital) and capital.bando_actual!=bando:
				capital.queue_free()
				capital = null
			if not is_instance_valid(capital):
				if grande:
					capital = Ciudad.new()
					add_child(capital)
					capital.position = Vector3(medio.x,pos.y,medio.y)
				else:
					capital = Capital.new()
					add_child(capital)
					capital.position = Vector3(pos)+Vector3(0.5,0,0.5)
				capital.construir(bando)
			return
	if is_instance_valid(capital):
		capital.queue_free()
		capital = null


## Arma el castillo real de cada bando cuando el trozo del jugador queda cerca y lo suelta al alejarse.
func _actualizar_castillos(centro: Vector2i) -> void:
	if _praderas.is_empty():
		return
	var aqui := Vector2((centro.x + 0.5) * TROZO, (centro.y + 0.5) * TROZO)
	for b in Castillo.bandos():
		var c := Castillo.centro(b)
		var d := aqui.distance_to(Vector2(c.x, c.z))
		var armado: bool = castillos.has(b) and is_instance_valid(castillos[b])
		if d < Castillo.CERCA and not armado:
			var nuevo = Castillo.new()
			add_child(nuevo)
			nuevo.position = c
			nuevo.construir(b)
			castillos[b] = nuevo
		elif d > Castillo.LEJOS and armado:
			castillos[b].queue_free()
			castillos.erase(b)


func _actualizar_cola(centro: Vector2i) -> void:
	_actualizar_capital(centro)
	for t in _trozos.keys():
		if maxi(absi(t.x - centro.x), absi(t.y - centro.y)) > RADIO_DESCARGA:
			for celda in _trozos[t].get_meta("pisos_contacto",[]):
				_suelo_contacto.erase(celda)
			if _islas_lejos.has(t):
				_trozos[t].hide()
				_islas_lejos[t].show()
			if _carbon!=null and Carbon.SECTORES.has_point(t):_carbon.sectores-=1
			_trozos[t].queue_free()
			_trozos.erase(t)
	if _carbon!=null and _carbon.sectores==0 and not Carbon.SECTORES.grow(RADIO_DESCARGA).has_point(centro):
		_carbon.hide()
		_carbon.queue_free()
		_carbon=null
	_descargar_zonas_lejanas(centro)
	_pendientes.clear()
	for dx in range(-RADIO, RADIO + 1):
		for dz in range(-RADIO, RADIO + 1):
			var t := centro + Vector2i(dx, dz)
			if not _trozos.has(t) and _trozo_valido(t):
				_pendientes.append(t)
	_pendientes.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return (a - centro).length_squared() < (b - centro).length_squared())


func _armar_trozo(t: Vector2i) -> void:
	if _trozos.has(t) or not _trozo_valido(t):
		return
	_asegurar_zonas(_rect_trozo(t).grow(3))      # también las vecinas, para tapar caras ocultas en la costura
	var nodo := Node3D.new()
	nodo.name = "Trozo_%d_%d" % [t.x, t.y]
	add_child(nodo)
	_transicion.iniciar(self)
	_trozos[t] = nodo
	if _portadas.has(t) and _portadas[t].estilo!="cueva":
		var p: Dictionary = _portadas[t]
		var portada := Portada.new()
		portada.name = "Entrada_" + str(p.estilo)
		portada.position = Accesos.centro(p)
		nodo.add_child(portada)
		if p.estilo=="volcan":
			portada.rotation.y = Accesos.GIRO_VOLCAN
			portada.construir_umbral_volcan()
		else:
			portada.construir(p.estilo)
	if _islas_lejos.has(t):_islas_lejos[t].hide()
	# La montaña sustituye los bloques y las barreras de lava de 49 sectores.
	if not _praderas.is_empty() and Carbon.SECTORES.has_point(t):
		_volcan().montar(self,t,nodo)
		return
	var cubos := _juntar(_cubos_por_trozo,t)
	var losas := _juntar(_losas_por_trozo,t)
	var pisos := {}
	var pasto := {}
	var grupos := _distribucion.grupos(_rect_trozo(t),cubos,losas,self,pasto,pisos) if not _praderas.is_empty() else []
	var claro=null
	if Claro.alcanza(_rect_trozo(t)) and _ciudad_grande("gatos"):
		claro=Claro.new()
		claro.cultivar(nodo,pisos,pasto,grupos,self)
	var loma=null
	var originales:=pisos
	if _rect_trozo(t).intersects(Ladera.ZONA) and _ciudad_grande("gatos"):
		loma=Ladera.new()
		originales=pisos.duplicate()
		loma.montar(nodo,pisos,pasto,grupos,self)
		for celda in originales:
			if not pisos.has(celda):
				var centro:=Vector2(celda*3)+Vector2(1.5,1.5)
				originales[celda]=loma.altura(centro)
	if _rect_trozo(t).intersects(Senda.AREA) and _ciudad_grande("gatos"):
		Senda.new().decorar(nodo,pisos,self)
	_suelo_contacto.merge(originales,true)
	nodo.set_meta("pisos_contacto",originales.keys())
	var restos:=[]
	_armar_cubos(nodo,cubos,_rect_trozo(t),grupos,pasto,loma,claro,restos)
	_armar_losas(nodo,losas,loma,claro)
	preload("res://juego3d/mundo/astrava.gd").montar(t,nodo)
	if not _relieve.is_empty():
		var rect:=_rect_trozo(t)
		if Humedal.PULGA.intersects(rect) or Humedal.GARRAPATA.intersects(rect):
			Humedal.new().modelar(self,nodo,rect,grupos,restos)
		else:
			Relieve.new().montar(self,nodo,rect,_relieve,cubos)
	if Barranca.AREA.intersects(_rect_trozo(t)) and not _barrancas.is_empty():
		Barranca.new().construir(self,nodo,_rect_trozo(t))
	if not _nevadas.is_empty() and Glaciar.AREA.intersects(_rect_trozo(t)):
		Glaciar.new().montar(self,nodo,_rect_trozo(t),_nevadas)
	if t.x>=3 and t.x<=6 and t.y>=17 and t.y<=23 and _ciudad_grande("gatos"):
		Costa.preparar(nodo,t,self)
	if t.x>=4 and t.x<=9 and t.y>=15 and t.y<=24 and _ciudad_grande("gatos"):
		Punta.montar(nodo,t)
	if (t.y==14 or t.y>=24 and t.y<=26) and _ciudad_grande("gatos"):
		Este.montar(nodo,t)
	var r := _rect_trozo(t)
	for c in _bloqueadas:
		if r.has_point(c):
			var cuerpo := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = Vector3(1, 3, 1)
			cs.shape = b
			cs.position = Vector3(c.x + 0.5, superficie(c) + 1.5, c.y + 0.5)
			cuerpo.add_child(cs)
			nodo.add_child(cuerpo)
	for l in _juntar(_luces_por_trozo, t):
		var luz := OmniLight3D.new()
		luz.position = Vector3(float(l[0]), float(l[1]), float(l[2]))
		luz.light_color = Color8(int(l[3]), int(l[4]), int(l[5]))
		luz.light_energy = ENERGIA_LUZ
		luz.omni_range = float(l[6]) * ALCANCE_LUZ
		luz.omni_attenuation = 0.6
		luz.shadow_enabled = false
		nodo.add_child(luz)


const _DIRS := [Vector3i(0, 1, 0), Vector3i(0, -1, 0), Vector3i(1, 0, 0), Vector3i(-1, 0, 0), Vector3i(0, 0, 1), Vector3i(0, 0, -1)]


# UV2.y guarda el ancho y cuatro bits (-X,+X,-Z,+Z). Se calcula una vez
# por tapa con las tablas ya cargadas, incluso junto al límite de un trozo.
const BORDES := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]

func _contacto(x: int, z: int, y: int, a: int, h: int, clase: int) -> int:
	if clase > 1:
		return 0
	var bits := 0
	for i in 4:
		var v: Vector2i = Vector2i(x, z) + BORDES[i] * a
		# El agua forma espuma también contra tierra a ras de la superficie.
		var limite := y + h - (1 if clase == 1 else 0)
		var base := floori(float(limite) / a) * a
		var toca: bool = _ocupado.get(Vector4i(v.x, base, v.y, a), -1) == 0
		var l = _losa_en.get(v)
		if l != null and int(l[2]) == 0 and int(l[0]) <= limite and int(l[0]) + int(l[1]) > limite:
			toca = true
		if toca:
			bits |= 1 << i
	return 16 * a + bits if bits else 0


func columna_farol(c: Array) -> bool:
	if not ((c[4]==70 and c[5]==56 and c[6]==46) or (c[4]==255 and c[5]==226 and c[6]==140)):
		return false
	var ys: Array = _columnas[Vector3i(c[0],c[2],1)]
	return ys.size()==4 and ys[3]==ys[0]+3


# Clases visuales exclusivas de las caras superiores del terreno.
# La tierra incluye los caminos ocres y el suelo marrón descubierto.
static func _tapa(cl: int, ancho: int, pradera: bool, color: Color) -> int:
	if pradera:
		return 4
	if cl==0 and ancho>=3 and color.r>color.g*1.10 and color.g>color.b*1.14 and color.g<0.72:
		return 5
	return cl


func _pasto(x: int, z: int) -> Color:
	var indice := zona_en(Vector2i(x,z))
	if indice<0:
		return Paisaje.PASTOS.neutral
	var zona: Dictionary = zonas[indice]
	return Paisaje.PASTOS.get(zona.id,Paisaje.PASTOS.get(zona.bando,Paisaje.PASTOS.neutral))


func _armar_cubos(padre: Node3D, lista: Array, rect: Rect2i, grupos: Array, pasto: Dictionary, loma=null,claro=null,restos:=[]) -> void:
	if lista.is_empty():
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var st_agua := SurfaceTool.new()            # el agua va en su propia malla, con su shader animado
	st_agua.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hay_solido := false
	var hay_agua := false
	var choque := PackedVector3Array()
	var muros := StaticBody3D.new()
	muros.name = "Muros"
	var ocultos := Paisaje.mascara(rect,_arboles)
	var secano:=Secano.new()
	var laguna=Estanque.new() if Barranca.POZAS.intersects(rect) or Humedal.PULGA.intersects(rect) or Humedal.GARRAPATA.intersects(rect) else null
	if Cardon.AREA.intersects(rect) or Cardon.CANON.intersects(rect):
		Cardon.plantar(self,padre,lista,ocultos)
	if Relieve.ISLAS.intersects(rect) or Relieve.CRATER.intersects(rect):
		preload("res://juego3d/mundo/amatista.gd").new().montar(padre,lista,ocultos)
	# En algunas fortificaciones se superponen dos cubos de base.
	# La física conserva ambos y se instala una sola copa por raíz.
	var plantados:={}
	var bosque := Decorado.new()
	if not _praderas.is_empty():bosque.preparar_flora(self)
	bosque.restos=restos
	bosque._material_viento = _brisa
	bosque.poner_calidad(_nivel_vegetacion)
	var apoyos := []
	for item in grupos:
		var ancho: float = minf(2.72,item[2]*(2.6 if item[0]<6 else 2.24))
		if Humedal.propia(self,item[1]):continue
		apoyos.append([item[1],Vector2(ancho,ancho*0.89),0.12,0.37,item[3]])
	Distribucion.colocar(bosque,padre,grupos)
	if Relieve.ISLAS.intersects(rect):
		for celda in pasto.keys():
			if preload("res://juego3d/mundo/pasarelas.gd").despejar(Vector2(celda*3)+Vector2(1.5,1.5)):pasto.erase(celda)
	bosque.sembrar(pasto,grupos,self)
	for c in lista:
		var cl := int(c[7]) & 3
		var x := int(c[0]); var y := int(c[1]); var z := int(c[2]); var s := int(c[3])
		var natural:bool=loma!=null and loma.contiene(x,z)
		if natural and ((s==3 and cl==0) or cl==3):continue
		var planicie:bool=claro!=null and claro.contiene(x,z)
		if planicie and cl==3:continue
		var reemplazo := s==1 and cl==0 and ocultos.has(Vector3i(x,y,z))
		if s==1 and cl==0 and columna_farol(c):
			reemplazo = true
			if c[4]==255:
				bosque.farola(Vector3(x+0.5,y-3,z+0.5))
		elif reemplazo:
			var centro := Vector2i(x,z)
			var arbol: Dictionary = _arboles.get(centro,{})
			if not arbol.is_empty() and arbol.y==y and not plantados.has(centro):
				plantados[centro]=true
				var zona: Dictionary = zonas[zona_en(centro)]
				var raiz:=Vector3(x+0.5,y,z+0.5)
				if natural:raiz.y=loma.altura(Vector2(raiz.x,raiz.z))-0.1
				elif not Humedal.propia(self,raiz):apoyos.append([raiz,Vector2.ONE*2.92,0.13,0.40,0.0])
				bosque.plantar_local(raiz,zona.id,zona.bando=="gatos",arbol.alto,arbol.nieve,arbol.get("especie",0),self)
		var pos := Vector3(x, y, z)
		var lado := float(s)
		if cl == 3:
			pos = Vector3(float(c[0]), float(c[1]), float(c[2]))
			lado = float(c[3])
		var col := Color8(int(c[4]), int(c[5]), int(c[6]))
		if cl==3 and s==1 and x>=1056 and x<=1058 and y>=30 and y<=32 and absf(pos.z-166.4)<.01:continue
		if cl==3 and preload("res://juego3d/mundo/amatista.gd").esquirla(c):continue
		if cl==3 and Relieve.PERFILES.AREA.intersects(rect) and Relieve.PERFILES.fragmento(c,_relieve):continue
		if cl==3 and secano.detalle(pos,lado,col,self):continue
		if cl==3 and bosque.detalle(pos,lado,col):
			continue
		var arriba := int(c[7]) >> 2          # color propio de la cara de arriba (pasto sobre tierra), 0 = el mismo
		var col_arriba := col if arriba == 0 else Color8((arriba >> 16) & 255, (arriba >> 8) & 255, arriba & 255)
		var pradera := cl==0 and arriba!=0 and col_arriba.g>col_arriba.r*1.04 and col_arriba.g>col_arriba.b*1.08
		if pradera:
			col_arriba = _pasto(x,z)
		var tapa := _tapa(cl,s,pradera,col_arriba)
		var destino: SurfaceTool = st_agua if cl == 1 else st
		var tallado:=s==3 and cl==0 and (_relieve.has(Vector2i(x,z)) or _barrancas.has(Vector2i(x,z)))
		if tallado and _relieve.has(Vector2i(x,z)):
			var base:Vector4i=_relieve[Vector2i(x,z)]
			# Mantener las construcciones superpuestas que no son fustes de las ruinas.
			if base.z in [8,10,11] and y>=base.y+3*(base.w>>4):tallado=false
		if tallado==false and s==3 and cl==0 and y>=30 and x>=1047 and x<=1065 and Relieve.TRAVESIA.BOVEDA.bloque(x,y,z):tallado=true
		var hielo:=s==3 and cl==0 and y<int(_nevadas.get(Vector2i(x,z),0))
		for d in _DIRS:
			if d.y == -1 and y == 0:
				continue
			if cl != 3 and _ocupado.has(Vector4i(x + d.x * s, y + d.y * s, z + d.z * s, s)):
				continue
			if d.y == 1 and cl != 3 and _losa_en.has(Vector2i(x, z)) and int(_losa_en[Vector2i(x, z)][0]) == y + s:
				continue                    # la tapa una losa
			var q := _cara(pos, lado, d)
			var n := Vector3(d)
			var uv := [Vector2(0, 0), Vector2(lado, 0), Vector2(lado, lado), Vector2(0, lado)]
			if (q[1] - q[0]).cross(q[2] - q[0]).dot(n) > 0.0:
				q = [q[0], q[3], q[2], q[1]]
				uv = [uv[0], uv[3], uv[2], uv[1]]
			if reemplazo or hielo or tallado:
				choque.append_array(PackedVector3Array([q[0], q[1], q[2], q[0], q[2], q[3]]))
				continue
			# La malla de la caída sustituye solo el dibujo de las celdas elevadas.
			if not (planicie and cl==0 and s==3) and not (cl<=1 and s==3 and y+s>3 and (Costa.CAUCE.has_point(Vector2i(x,z)) or (cl==1 and (Punta.NACIMIENTO.has_point(Vector2i(x,z)) or Este.FOSO.has_point(Vector2i(x,z))))) and _ciudad_grande("gatos")):
				var contacto := _contacto(x, z, y, s, s, cl) if d.y == 1 else 0
				# Sólo el agua natural a cota 3 recibe el nuevo tratamiento.
				# Las caras, sus barreras originales y las zonas contiguas se conservan.
				if cl==1 and d.y==1 and s==3 and y==0 and laguna!=null:
					var origen:=Vector2i(x,z)
					if Humedal.PULGA.has_point(origen) or Humedal.GARRAPATA.has_point(origen):
						tapa=15
						var pesos:Array=laguna.orilla(self,origen,q)
						for j in 4:uv[j]+=pesos[j]
					elif Barranca.POZAS.has_point(origen):
						# Los cuatro pesos se obtienen igual a ambos lados de X 2142.
						tapa=16
						for j in 4:uv[j]+=laguna.bajio(self,Vector2i(q[j].x,q[j].z))
				for i in [0, 1, 2, 0, 2, 3]:
					destino.set_normal(n)
					destino.set_color(_transicion.color_en(Vector2i(roundi(q[i].x),roundi(q[i].z))) if pradera and d.y==1 and not _praderas.is_empty() else (col_arriba if d.y == 1 else col))
					destino.set_uv(uv[i])
					destino.set_uv2(Vector2(tapa if d.y==1 else cl, contacto))
					destino.add_vertex(q[i])
				if cl == 1:
					hay_agua = true
				else:
					hay_solido = true
			if cl != 3:                     # clase 3 = decoración (flores, piedritas, frutos): sin colisión
				choque.append_array(PackedVector3Array([q[0], q[1], q[2], q[0], q[2], q[3]]))
			if d.y == 1 and (cl == 1 or cl == 2):
				# agua y lava no se pisan: muro invisible sobre su cara de arriba
				var cs := CollisionShape3D.new()
				var b := BoxShape3D.new()
				b.size = Vector3(s, ALTO_MURO, s)
				cs.shape = b
				cs.position = Vector3(x + s * 0.5, y + s + ALTO_MURO * 0.5, z + s * 0.5)
				muros.add_child(cs)
	if laguna!=null:laguna.montar(padre)
	if not apoyos.is_empty():
		Contacto.new().fijas(padre,apoyos)
	secano.terminar(padre)
	bosque.terminar(padre)
	if hay_solido:
		_agregar_malla(padre, st, _material, "Cubos")
	if hay_agua:
		_agregar_malla(padre, st_agua, _material_agua, "Agua")
	var cuerpo := StaticBody3D.new()
	cuerpo.name = "Colision"
	var forma := ConcavePolygonShape3D.new()
	forma.backface_collision = true
	if choque.is_empty():
		cuerpo.free()
		padre.add_child(muros)
		return
	forma.set_faces(choque)
	var cs2 := CollisionShape3D.new()
	cs2.shape = forma
	cuerpo.add_child(cs2)
	padre.add_child(cuerpo)
	padre.add_child(muros)


## Losas (topes de 1 o 2 bloques de las columnas): caja ancho x alto x ancho, mismo material y colisión que los cubos.
func _armar_losas(padre: Node3D, lista: Array,loma=null,claro=null) -> void:
	if lista.is_empty():
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var st_agua := SurfaceTool.new()            # el agua va en su propia malla, con su shader animado
	st_agua.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rapidos = null
	var pasarela=null
	var hay_solido := false
	var hay_agua := false
	var choque := PackedVector3Array()
	var muros := StaticBody3D.new()
	for c in lista:
		var x := int(c[0]); var y := int(c[1]); var z := int(c[2]); var a := int(c[3]); var h := int(c[4])
		var cl := int(c[8]) & 3
		if loma!=null and a==3 and cl==0 and loma.contiene(x,z):continue
		var col := Color8(int(c[5]), int(c[6]), int(c[7]))
		var arriba := int(c[8]) >> 2
		var col_arriba := col if arriba == 0 else Color8((arriba >> 16) & 255, (arriba >> 8) & 255, arriba & 255)
		var pradera := cl==0 and arriba!=0 and col_arriba.g>col_arriba.r*1.04 and col_arriba.g>col_arriba.b*1.08
		if pradera:
			col_arriba = _pasto(x,z)
		var tapa := _tapa(cl,a,pradera,col_arriba)
		var destino: SurfaceTool = st_agua if cl == 1 else st
		var madera:=a==3 and h==1 and int(c[8])==0 and col==Color8(176,124,72) and Relieve.ISLAS.has_point(Vector2i(x,z))
		if madera and preload("res://juego3d/mundo/pasarelas.gd").reconoce(Vector2i(x,z)):
			if pasarela==null:pasarela=preload("res://juego3d/mundo/pasarelas.gd").new()
			pasarela.segmento(self,Vector2i(x,z),y)
			continue
		var x0 := float(x); var x1 := float(x + a); var y0 := float(y); var y1 := float(y + h); var z0 := float(z); var z1 := float(z + a)
		for d in _DIRS:
			if d.y == -1:
				continue
			if d.y == 0:
				# lado tapado por la columna vecina (cubo de 3 a la misma altura o losa igual o más alta)
				var v := Vector2i(x + d.x * a, z + d.z * a)
				if _ocupado.has(Vector4i(v.x, y, v.y, a)):
					continue
				var lv = _losa_en.get(v)
				if lv != null and int(lv[0]) == y and int(lv[1]) >= h:
					continue
			var q: Array
			var uv: Array
			if d.y == 1:
				q = [Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x0, y1, z1)]
				uv = [Vector2(0, 0), Vector2(a, 0), Vector2(a, a), Vector2(0, a)]
			elif d.x == 1:
				q = [Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x1, y0, z1), Vector3(x1, y0, z0)]
				uv = [Vector2(0, 0), Vector2(a, 0), Vector2(a, h), Vector2(0, h)]
			elif d.x == -1:
				q = [Vector3(x0, y1, z1), Vector3(x0, y1, z0), Vector3(x0, y0, z0), Vector3(x0, y0, z1)]
				uv = [Vector2(0, 0), Vector2(a, 0), Vector2(a, h), Vector2(0, h)]
			elif d.z == 1:
				q = [Vector3(x0, y1, z1), Vector3(x1, y1, z1), Vector3(x1, y0, z1), Vector3(x0, y0, z1)]
				uv = [Vector2(0, 0), Vector2(a, 0), Vector2(a, h), Vector2(0, h)]
			else:
				q = [Vector3(x1, y1, z0), Vector3(x0, y1, z0), Vector3(x0, y0, z0), Vector3(x1, y0, z0)]
				uv = [Vector2(0, 0), Vector2(a, 0), Vector2(a, h), Vector2(0, h)]
			var n := Vector3(d)
			if (q[1] - q[0]).cross(q[2] - q[0]).dot(n) > 0.0:
				q = [q[0], q[3], q[2], q[1]]
				uv = [uv[0], uv[3], uv[2], uv[1]]
			var contacto := _contacto(x, z, y, a, h, cl) if d.y == 1 else 0
			# Solo sustituir la superficie visible. Conservar q, choque y muros.
			var dibujar:bool=not (a==3 and cl==0 and ((claro!=null and claro.contiene(x,z)) or y<int(_nevadas.get(Vector2i(x,z),0)) or _relieve.has(Vector2i(x,z)) or _barrancas.has(Vector2i(x,z))))
			if cl==1 and a==3 and y+h>3 and (Costa.CAUCE.has_point(Vector2i(x,z)) or Costa.CANAL.has_point(Vector2i(x,z)) or (Punta.NACIMIENTO.has_point(Vector2i(x,z)) or Este.FOSO.has_point(Vector2i(x,z)))) and _ciudad_grande("gatos"):
				dibujar=false
			if cl == 1 and a == 3 and loma!=null and Rapidos.ZONA.has_point(Vector2i(x,z)) and _ciudad_grande("gatos"):
				if rapidos == null:rapidos = Rapidos.new(self,loma)
				if rapidos.activo:
					if d.y == 1:
						rapidos.tapa(st_agua,x,z,col_arriba)
						dibujar = false
					elif Rapidos.ZONA.has_point(Vector2i(x+d.x*a,z+d.z*a)):
						dibujar = false
			if dibujar:
				for i in [0, 1, 2, 0, 2, 3]:
					destino.set_normal(n)
					destino.set_color(_transicion.color_en(Vector2i(roundi(q[i].x),roundi(q[i].z))) if pradera and d.y==1 and not _praderas.is_empty() else (col_arriba if d.y == 1 else col))
					destino.set_uv(uv[i])
					destino.set_uv2(Vector2(tapa if d.y==1 else cl, contacto))
					destino.add_vertex(q[i])
			if cl == 1:
				hay_agua = hay_agua or dibujar or (rapidos!=null and rapidos.activo)
			elif dibujar:
				hay_solido = true
			choque.append_array(PackedVector3Array([q[0], q[1], q[2], q[0], q[2], q[3]]))
			if d.y == 1 and (cl == 1 or cl == 2):
				var cs := CollisionShape3D.new()
				var b := BoxShape3D.new()
				b.size = Vector3(a, ALTO_MURO, a)
				cs.shape = b
				cs.position = Vector3(x + a * 0.5, y + h + ALTO_MURO * 0.5, z + a * 0.5)
				muros.add_child(cs)
	if pasarela!=null:pasarela.terminar(padre)
	if hay_solido:
		_agregar_malla(padre, st, _material, "Losas")
	if hay_agua:
		if rapidos != null and rapidos.activo:st_agua.index()
		_agregar_malla(padre, st_agua, _material_agua, "LosasAgua")
	var cuerpo := StaticBody3D.new()
	var forma := ConcavePolygonShape3D.new()
	forma.backface_collision = true
	if choque.is_empty():
		cuerpo.free()
		padre.add_child(muros)
		return
	forma.set_faces(choque)
	var cs2 := CollisionShape3D.new()
	cs2.shape = forma
	cuerpo.add_child(cs2)
	padre.add_child(cuerpo)
	padre.add_child(muros)


## Confirma la malla de un SurfaceTool con su material y la agrega al trozo.
## El ciclo de día y noche le pasa al agua dónde está el sol (de noche la luna está enfrente).
func actualizar_sol_del_agua(hacia_sol: Vector3) -> void:
	preload("res://juego3d/mundo/astrava.gd").luz(hacia_sol)
	if _material_agua != null:
		_material_agua.set_shader_parameter("dir_sol", hacia_sol)


func _agregar_malla(padre: Node3D, st: SurfaceTool, material: Material, nombre: String) -> void:
	st.set_material(material)
	var mi := MeshInstance3D.new()
	mi.name = nombre
	mi.mesh = st.commit()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	padre.add_child(mi)


## Cuatro esquinas de la cara de un cubo (origen o, lado s) en la dirección d.
func _cara(o: Vector3, s: float, d: Vector3i) -> Array:
	var x0 := o.x; var y0 := o.y; var z0 := o.z
	var x1 := x0 + s; var y1 := y0 + s; var z1 := z0 + s
	if d.y == 1:
		return [Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x0, y1, z1)]
	if d.y == -1:
		return [Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, z1), Vector3(x0, y0, z1)]
	if d.x == 1:
		return [Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3(x1, y0, z1), Vector3(x1, y0, z0)]
	if d.x == -1:
		return [Vector3(x0, y1, z1), Vector3(x0, y1, z0), Vector3(x0, y0, z0), Vector3(x0, y0, z1)]
	if d.z == 1:
		return [Vector3(x0, y1, z1), Vector3(x1, y1, z1), Vector3(x1, y0, z1), Vector3(x0, y0, z1)]
	return [Vector3(x1, y1, z0), Vector3(x0, y1, z0), Vector3(x0, y0, z0), Vector3(x1, y0, z0)]


# ------------------------------------------------------------------ regiones

func _revisar_region(c: Vector2i) -> void:
	var r := zona_en(c)
	var dentro := false
	if is_instance_valid(capital):
		if capital.has_method("adentro"):
			dentro = capital.call("adentro",c)
		else:
			var delta := (c-celda_de(capital.global_position)).abs()
			dentro = maxi(delta.x,delta.y)<=13
	if r == region_actual and dentro==_en_capital:
		return
	var cambio := r!=region_actual
	_en_capital = dentro
	region_actual = r
	if r >= 0:
		var g: Dictionary = zonas[r]
		var nombre: String = Capital.NOMBRES.get(g.bando,g.nombre) if dentro else g.nombre
		region_cambiada.emit(nombre, str(g.get("nivel", "")), str(g.get("bando", "")))
		if cambio:
			Son.zona(str(g["id"]))


## ¿La columna termina en agua o lava? (los monstruos no la pisan)
func es_agua_o_lava(c: Vector2i) -> bool:
	if not _praderas.is_empty() and Carbon.AREA.has_point(c):return _volcan().celda(c).y>0.
	var h := superficie(c)
	var l = _losa_en.get(Vector2i(floori(float(c.x) / 3) * 3, floori(float(c.y) / 3) * 3))
	if l != null and int(l[0]) + int(l[1]) == int(h):
		return int(l[2]) == 1 or int(l[2]) == 2
	for lado in _lados:
		var o := Vector2i(floori(float(c.x) / lado) * lado, floori(float(c.y) / lado) * lado)
		var cl = _ocupado.get(Vector4i(o.x, int(h) - int(lado), o.y, int(lado)), -1)
		if cl == 1 or cl == 2:
			return true
	return false
