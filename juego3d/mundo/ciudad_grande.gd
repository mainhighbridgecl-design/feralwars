extends "res://juego3d/mundo/capital.gd"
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


func construir(bando: String) -> void:
	bando_actual = bando
	name = "Ciudad_" + bando
	_paleta(bando == "gatos")
	add_child(_cuerpo)
	var p: Dictionary = plano()[bando]
	for pieza in p.piezas:
		if str(pieza.t) == "cupula":
			_cupulas.append(Vector2(pieza.p[0], pieza.p[2]))
	for pieza in p.piezas:
		_pieza(pieza)
	_repartir()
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
			_puerta()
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
			_casa(int(p.a) == 1)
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
	_bloque(0, h * 0.5, 0, largo + 0.06, h, e, c1)
	_solido(0, h * 0.5, 0, largo + 0.06, h, e)
	_bloque(0, 0.45, 0, largo + 0.08, 0.9, e + 0.5, c2)
	_bloque(0, h + 0.12, 0, largo + 0.08, 0.24, e + 0.35, c2)
	var n := maxi(1, roundi(largo / 1.7))
	for k in n:
		var x := -largo * 0.5 + (k + 0.5) * largo / n
		for s in [-1, 1]:
			_bloque(x, h + 0.68, s * (e * 0.5 - 0.05), largo / n * 0.55, 0.9, 0.42, c1)


func _torreon(p: Dictionary) -> void:
	var o := _pos(p)
	var r: float = p.r
	var h: float = p.h
	_marco3(o.x, o.y, o.z)
	_forma("cil", 0, h * 0.5, 0, r * 2, h, r * 2, str(p.m))
	_solido(0, h * 0.5, 0, r * 1.45, h, r * 1.45)
	_forma("cil", 0, 0.5, 0, r * 2 + 0.5, 1.0, r * 2 + 0.5, PIEDRA)
	_forma("cil", 0, h + 0.2, 0, r * 2 + 0.7, 0.4, r * 2 + 0.7, VIGA)
	var alto_techo := r * 1.9
	_forma("cono", 0, h + 0.4 + alto_techo * 0.5, 0, r * 2 + 1.0, alto_techo, r * 2 + 1.0, str(p.te))
	var punta := h + 0.4 + alto_techo
	_forma("bola", 0, punta + 0.1, 0, 0.45, 0.45, 0.45, ORO)
	_bloque(0, punta + 0.9, 0, 0.1, 1.4, 0.1, VIGA)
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
	_forma("cil", 0, 0.45, 0, r * 2, 0.9, r * 2, PIEDRA)
	_forma("cil", 0, 0.95, 0, r * 2 + 0.3, 0.14, r * 2 + 0.3, "f2d29a")
	_forma("cil", 0, 0.86, 0, r * 2 - 0.9, 0.1, r * 2 - 0.9, agua, true)
	_forma("cil", 0, 1.6, 0, r * 0.5, 3.2, r * 0.5, PIEDRA)
	_forma("cil", 0, 3.3, 0, r * 0.95, 0.35, r * 0.95, "f2d29a")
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
		_forma("techo", 0, h + 0.25 + alto_techo * 0.5, 0, d + 1.0, alto_techo, w + 1.0, str(p.te), false, PI / 2)
		_bloque(0, h + 0.3 + alto_techo, 0, w + 1.1, 0.3, 0.4, ORO)
	else:
		_forma("techo", 0, h + 0.25 + alto_techo * 0.5, 0, w + 1.0, alto_techo, d + 1.0, str(p.te))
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
	_bloque(0, h - 0.45 - h * 0.2, 0.16, 1.7, h * 0.4, 0.08, str(p.c))
	_bloque(0, h - 0.5 - h * 0.4, 0.17, 1.72, 0.2, 0.09, ORO)
	_forma("bola", 0, h + 0.15, 0, 0.35, 0.35, 0.35, ORO)


func _farola(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z)
	_bloque(0, 0.15, 0, 0.55, 0.3, 0.55, PIEDRA)
	_bloque(0, 1.5, 0, 0.18, 3.0, 0.18, VIGA)
	_solido(0, 1.5, 0, 0.25, 3.0, 0.25)
	_farol(0, 3.35, 0)
	_bloque(0, 3.75, 0, 0.62, 0.12, 0.62, techo)


## Mostrador de un oficio con su toldo. El eje local +z mira a los clientes; quien atiende queda detrás.
func _mostrador(p: Dictionary) -> void:
	var o := _pos(p)
	_marco3(o.x, o.y, o.z, float(p.g))
	_puesto(int(p.i))
	for s in [-1, 1]:
		for z in [1.3, 4.0]:
			_bloque(s * 2.35, 1.55, z, 0.16, 3.1, 0.16, VIGA)
		_farol(s * 2.35, 2.5, 4.15)
	for i in 9:
		_bloque((i - 4) * 0.54, 3.15, 2.65, 0.54, 0.14, 3.4, tela if i % 2 == 0 else "fff0bc")
	_bloque(0, 3.55, 4.3, 2.4, 0.6, 0.1, VIGA)
	_bloque(0, 3.55, 4.36, 2.1, 0.4, 0.05, ORO, true)


func _tenderete(p: Dictionary) -> void:
	var o := _pos(p)
	var color := str(p.c)
	_marco3(o.x, o.y, o.z, float(p.g))
	_bloque(0, 0.45, 0, 2.2, 0.9, 1.0, "864332")
	_bloque(0, 0.92, 0, 2.3, 0.12, 1.1, "cc8747")
	_solido(0, 0.45, 0, 2.2, 0.9, 1.0)
	for s in [-1, 1]:
		for t in [-1, 1]:
			_bloque(s * 1.15, 1.2, t * 0.95, 0.1, 2.4, 0.1, VIGA)
	for i in 5:
		_bloque((i - 2) * 0.5, 2.45, 0, 0.5, 0.12, 2.2, color if i % 2 == 0 else "fff0bc")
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
	_forma("cil", 0, 1.5, 0, r * 2 + 1.0, 3.0, r * 2 + 1.0, PIEDRA)
	var y := 3.0
	var tramo := (h - 11.0) / 4.0
	for i in 4:
		var radio := r * (0.82 - 0.1 * i)
		_forma("cil", 0, y + tramo * 0.5, 0, radio * 2, tramo, radio * 2, muro)
		_forma("cil", 0, y + tramo, 0, radio * 2 + 0.4, 0.4, radio * 2 + 0.4, ORO)
		for k in 6:
			var a := k * TAU / 6 + i * 0.5
			_bloque(sin(a) * radio, y + tramo * 0.55, cos(a) * radio, 0.7, 1.6, 0.5, VIDRIO, true, a)
		y += tramo
	var radio_luz := r * 0.38
	_forma("cil", 0, y + 2.0, 0, radio_luz * 2, 4.0, radio_luz * 2, "ffd27a", true)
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
	match tipo:
		"cil":
			var m := CylinderMesh.new()
			m.top_radius = 0.5
			m.bottom_radius = 0.5
			m.height = 1.0
			m.radial_segments = 14
			m.rings = 1
			return m
		"cono":
			var m := CylinderMesh.new()
			m.top_radius = 0.0
			m.bottom_radius = 0.5
			m.height = 1.0
			m.radial_segments = 14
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


## Reparte todas las piezas en lotes de 24 x 24: cada lote se deja de dibujar lejos de la cámara.
## Lo alto (torres, techos) se ve desde más lejos.
func _repartir() -> void:
	var fuentes := {"caja|0": _lotes[0], "caja|1": _lotes[1]}
	for clave in _extra:
		fuentes[clave] = _extra[clave]
	var materiales: Array[StandardMaterial3D] = []
	for n in 2:
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.roughness = 0.92
		if n == 1:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		materiales.append(mat)
	var mallas := {}
	var lotes := {}
	for clave in fuentes:
		var partes: PackedStringArray = str(clave).split("|")
		for item in fuentes[clave]:
			var t: Transform3D = item[0]
			var lejos := t.origin.y > 14.0
			var trozo := Vector2i(floori(t.origin.x / LADO_LOTE), floori(t.origin.z / LADO_LOTE))
			var k := "%s|%s|%d|%d|%d" % [partes[0], partes[1], int(lejos), trozo.x, trozo.y]
			if not lotes.has(k):
				lotes[k] = []
			lotes[k].append(item)
	for k in lotes:
		var partes: PackedStringArray = str(k).split("|")
		var tipo := partes[0]
		var brillo := int(partes[1])
		var centro_lote := Vector3((int(partes[3]) + 0.5) * LADO_LOTE, 0, (int(partes[4]) + 0.5) * LADO_LOTE)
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
		if brillo == 1:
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
