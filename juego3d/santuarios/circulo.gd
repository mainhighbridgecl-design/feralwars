extends Node3D
## El Círculo de los Elementos: la explanada del continente central con los seis portales de los santuarios
## (datos en juego/datos/santuarios.json, herramientas/santuarios.py). Lo crea juego3d/santuarios/santuarios.gd
## cuando el jugador se acerca; el suelo lo aplana mundo_zonas.gd al leer la zona (urbanizar(), abajo).
##
## Coordenadas locales: el centro de la explanada en el suelo (y = 0).

const Lotes := preload("res://juego3d/santuarios/lotes.gd")
const RUTA := "res://juego/datos/santuarios.json"
const ANILLOS := 3                    # celdas de 3 alrededor de la explanada que bajan o suben en rampa
const PIEDRA := Color("8d8a83")
const PIEDRA_CLARA := Color("b9b2a3")
const PIEDRA_OSCURA := Color("55524e")
const ORO := Color("e8c46a")

static var _datos := {}

var portales: Array = []              # [{s (1..6), pos (Vector3 global), datos}]
var _cristales: Node3D
var _paneles: Array[MeshInstance3D] = []
var _t := 0.0


static func datos() -> Dictionary:
	if _datos.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
		if d is Dictionary:
			_datos = d
	return _datos


## Centro de la explanada (celda de 3 en el centro; x - 1 y z - 1 múltiplos de 3) y su altura.
static func centro() -> Vector3i:
	var l: Dictionary = datos().get("lugar", {})
	return Vector3i(int(l.get("x", 0)), int(l.get("y", 0)), int(l.get("z", 0)))


## El rectángulo del mapa que toca la explanada con sus rampas (para saber qué partes del mapa aplanar).
static func area() -> Rect2i:
	var c := centro()
	var m := int(datos().get("lugar", {}).get("medio", 7)) + ANILLOS
	return Rect2i(c.x - 1 - m * 3, c.z - 1 - m * 3, (2 * m + 1) * 3, (2 * m + 1) * 3)


## Aplana la explanada en la copia de la zona que se está leyendo (mismo método que Capital.urbanizar): las celdas
## de adentro quedan a la altura del centro, con losas de piedra, y las de los ANILLOS de afuera suben o bajan en
## rampa hasta el terreno de siempre. rect: el de la parte del mapa (solo se tocan sus celdas).
static func urbanizar(d: Dictionary, rect: Rect2i) -> void:
	var c := centro()
	var medio := int(datos().get("lugar", {}).get("medio", 7))
	# altura de cada columna (cubos de 3 desde y = 0, más la losa de arriba), solo de las celdas del área
	var zona := area()
	var ys := {}
	var cubos: Array = d.get("cubos", [])
	for i in range(0, cubos.size(), 8):
		if int(cubos[i + 3]) != 3 or (int(cubos[i + 7]) & 3) == 3:
			continue
		var celda := Vector2i(int(cubos[i]), int(cubos[i + 2]))
		if zona.has_point(celda):
			if not ys.has(celda):
				ys[celda] = []
			ys[celda].append(int(cubos[i + 1]))
	var alto := {}
	for celda in ys:
		var lista: Array = ys[celda]
		lista.sort()
		var t := 0
		for y in lista:
			if y == t:
				t += 3
			elif y > t:
				break
		alto[celda] = t
	var losas: Array = d.get("losas", [])
	for i in range(0, losas.size(), 9):
		var celda := Vector2i(int(losas[i]), int(losas[i + 2]))
		if alto.has(celda) and int(losas[i + 1]) == alto[celda]:
			alto[celda] += int(losas[i + 4])
	var suelo := {}
	for a in range(-medio - ANILLOS, medio + ANILLOS + 1):
		for b in range(-medio - ANILLOS, medio + ANILLOS + 1):
			var celda := Vector2i(c.x - 1 + a * 3, c.z - 1 + b * 3)
			if not rect.has_point(celda):
				continue
			var r := maxi(absi(a), absi(b)) - medio
			if r <= 0:
				# piedra bajo el círculo de losas; pasto en las esquinas
				suelo[celda] = [c.y, Vector2(a * 3, b * 3).length() <= 21.0]
			elif alto.has(celda) and alto[celda] > 0:
				suelo[celda] = [roundi(lerpf(float(c.y), float(alto[celda]), float(r) / (ANILLOS + 1))), false]
	if suelo.is_empty():
		return
	for campo in ["cubos", "losas"]:
		var originales: Array = d.get(campo, [])
		var paso := 8 if campo == "cubos" else 9
		var salida := []
		var inicio := 0
		for i in range(0, originales.size(), paso):
			var x := floori(float(originales[i]) / 3.0) * 3
			var z := floori(float(originales[i + 2]) / 3.0) * 3
			if suelo.has(Vector2i(x, z)):
				if inicio < i:
					salida.append_array(originales.slice(inicio, i))
				inicio = i + paso
		salida.append_array(originales.slice(inicio))
		d[campo] = salida
	for celda in suelo:
		var h: int = suelo[celda][0]
		var piedra: bool = suelo[celda][1]
		var cima := h - h % 3
		var arriba := (0x9b968c if piedra else 0x7b9760) << 2
		for y in range(0, cima, 3):
			d.cubos.append_array([celda.x, y, celda.y, 3, 112, 104, 92, arriba if y + 3 == h else 0])
		if h > cima:
			d.losas.append_array([celda.x, cima, celda.y, 3, h - cima, 112, 104, 92, arriba])


# ------------------------------------------------------------------ armar

func construir() -> void:
	var d := datos()
	var l := Lotes.new()
	_suelo(l)
	_centro(l)
	var lista: Array = d.get("santuarios", [])
	for i in lista.size():
		_portal(l, i, lista[i])
	_faroles(l, lista.size())
	l.volcar(self)
	var titulo := Label3D.new()
	titulo.text = str(d.get("lugar", {}).get("nombre", "Círculo de los Elementos"))
	titulo.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	titulo.font_size = 96
	titulo.pixel_size = 0.012
	titulo.outline_size = 18
	titulo.modulate = Color("fff1c8")
	titulo.outline_modulate = Color(0.1, 0.07, 0.05)
	titulo.position = Vector3(0, 9.2, 0)
	titulo.no_depth_test = false
	add_child(titulo)
	var luz := OmniLight3D.new()
	luz.position = Vector3(0, 6.5, 0)
	luz.omni_range = 16.0
	luz.light_energy = 1.4
	luz.light_color = Color("ffe8b8")
	add_child(luz)


func _suelo(l: Lotes) -> void:
	l.mover(0, 0, 0)
	var radio := 19.5
	for x in range(-20, 21):
		for z in range(-20, 21):
			var r := Vector2(x, z).length()
			if r > radio:
				continue
			var c := PIEDRA_CLARA if (x + z) % 2 == 0 else PIEDRA_CLARA.darkened(0.06)
			if absf(r - 9.0) < 0.55 or absf(r - 18.5) < 0.55:
				c = PIEDRA_OSCURA
			elif r < 7.0 and (x * 7 + z * 3) % 5 == 0:
				c = PIEDRA_CLARA.lightened(0.08)
			l.pieza(x, 0.05, z, 0.98, 0.1, 0.98, c)
	# un anillo de oro que une los portales
	for i in 96:
		var a := i * TAU / 96.0
		l.pieza(cos(a) * 13.5, 0.11, sin(a) * 13.5, 0.55, 0.03, 0.22, ORO, i % 4 == 0, -a + PI / 2)


func _centro(l: Lotes) -> void:
	l.mover(0, 0, 0)
	# tres escalones redondos
	for paso in 3:
		var r := 5.0 - paso * 1.4
		var y := 0.15 + paso * 0.3
		for i in 24:
			var a := i * TAU / 24.0
			l.pieza(cos(a) * (r - 0.6), y, sin(a) * (r - 0.6), 1.4, 0.3, r * 0.3, PIEDRA if paso % 2 == 0 else PIEDRA_CLARA, false, -a + PI / 2)
		l.pieza(0, y, 0, r * 1.25, 0.3, r * 1.25, PIEDRA_CLARA.darkened(0.05 * paso))
	l.solido(0, 0.45, 0, 3.6, 0.9, 3.6)
	# el pedestal y la llama de los seis elementos encima
	l.pieza(0, 1.6, 0, 1.4, 1.6, 1.4, PIEDRA_OSCURA)
	l.pieza(0, 2.45, 0, 1.8, 0.2, 1.8, ORO)
	l.pieza(0, 0.85, 0, 1.8, 0.2, 1.8, ORO)
	l.solido(0, 1.6, 0, 1.6, 3.2, 1.6)
	_cristales = Node3D.new()
	_cristales.position = Vector3(0, 4.6, 0)
	add_child(_cristales)
	var nucleo := MeshInstance3D.new()
	var caja := BoxMesh.new()
	caja.size = Vector3.ONE * 0.9
	nucleo.mesh = caja
	nucleo.material_override = _brillo(Color("fff6dc"), 1.0)
	nucleo.rotation = Vector3(PI / 4, 0, PI / 4)
	_cristales.add_child(nucleo)
	var lista: Array = datos().get("santuarios", [])
	for i in lista.size():
		var a := i * TAU / lista.size()
		var cr := MeshInstance3D.new()
		var m := BoxMesh.new()
		m.size = Vector3(0.42, 0.7, 0.42)
		cr.mesh = m
		cr.material_override = _brillo(Color(str(lista[i].color)), 1.0)
		cr.position = Vector3(cos(a) * 1.6, 0, sin(a) * 1.6)
		cr.rotation.y = a
		_cristales.add_child(cr)


func _portal(l: Lotes, i: int, s: Dictionary) -> void:
	var p: Dictionary = s.portal
	var c := centro()
	var local := Vector3(float(p.x) - (c.x + 0.5), 0, float(p.z) - (c.z + 0.5))
	var ang := float(p.angulo)
	# el portal mira al centro: su eje "ancho" es tangente al círculo
	l.mover(local.x, 0, local.z, -ang - PI / 2)
	var color := Color(str(s.color))
	var tono := color.darkened(0.55)
	# tarima
	l.pieza(0, 0.12, 0.6, 5.2, 0.24, 3.4, PIEDRA)
	l.pieza(0, 0.26, 0.6, 4.6, 0.06, 2.8, tono)
	# columnas y dintel
	for lado in [-1, 1]:
		l.pieza(lado * 2.25, 3.0, 0, 1.0, 6.0, 1.0, PIEDRA_CLARA)
		l.pieza(lado * 2.25, 0.35, 0, 1.3, 0.5, 1.3, PIEDRA_OSCURA)
		l.pieza(lado * 2.25, 5.7, 0, 1.25, 0.3, 1.25, ORO)
		l.solido(lado * 2.25, 3.0, 0, 1.0, 6.0, 1.0)
		for y in [1.6, 3.2, 4.6]:
			l.pieza(lado * 2.25, y, 0.52, 0.28, 0.28, 0.06, color, true, 0, PI / 4)
		# braseros a los lados
		l.pieza(lado * 3.6, 0.6, 1.4, 0.7, 1.2, 0.7, PIEDRA_OSCURA)
		l.pieza(lado * 3.6, 1.28, 1.4, 0.9, 0.16, 0.9, ORO)
		l.pieza(lado * 3.6, 1.55, 1.4, 0.5, 0.4, 0.5, color, true, PI / 4)
		l.solido(lado * 3.6, 0.7, 1.4, 0.8, 1.4, 0.8)
	l.pieza(0, 6.25, 0, 5.8, 0.7, 1.3, PIEDRA_CLARA)
	l.pieza(0, 6.7, 0, 6.2, 0.2, 1.5, ORO)
	l.pieza(0, 6.25, 0.66, 1.0, 0.5, 0.06, color, true, 0, PI / 4)
	# el velo del portal: un panel del color del elemento que late (en _process)
	var velo := MeshInstance3D.new()
	var plano := BoxMesh.new()
	plano.size = Vector3(3.5, 5.4, 0.08)
	velo.mesh = plano
	velo.material_override = _brillo(color, 0.55)
	velo.transform = l.marco * Transform3D(Basis.IDENTITY, Vector3(0, 3.0, 0))
	velo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(velo)
	_paneles.append(velo)
	var luz := OmniLight3D.new()
	luz.transform = l.marco * Transform3D(Basis.IDENTITY, Vector3(0, 2.8, 1.6))
	luz.light_color = color
	luz.light_energy = 1.6
	luz.omni_range = 7.0
	add_child(luz)
	var chispas := CPUParticles3D.new()
	chispas.transform = l.marco * Transform3D(Basis.IDENTITY, Vector3(0, 0.4, 0.3))
	chispas.amount = 26
	chispas.lifetime = 2.2
	chispas.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	chispas.emission_box_extents = Vector3(1.6, 0.1, 0.4)
	chispas.direction = Vector3.UP
	chispas.spread = 12.0
	chispas.gravity = Vector3(0, 0.6, 0)
	chispas.initial_velocity_min = 0.6
	chispas.initial_velocity_max = 1.4
	chispas.scale_amount_min = 0.05
	chispas.scale_amount_max = 0.11
	var malla := BoxMesh.new()
	malla.size = Vector3.ONE
	chispas.mesh = malla
	chispas.material_override = _brillo(color.lightened(0.3), 1.0)
	add_child(chispas)
	var cartel := Label3D.new()
	cartel.text = "%s\nNv %d" % [str(s.nombre), int(s.nivel)]
	cartel.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	cartel.font_size = 56
	cartel.pixel_size = 0.01
	cartel.outline_size = 14
	cartel.modulate = color.lightened(0.45)
	cartel.outline_modulate = Color(0.08, 0.06, 0.05)
	cartel.transform = l.marco * Transform3D(Basis.IDENTITY, Vector3(0, 7.9, 0))
	add_child(cartel)
	portales.append({"s": i + 1, "pos": l.marco * Vector3(0, 0, 1.4), "datos": s})   # local: delante del velo


func _faroles(l: Lotes, n: int) -> void:
	# faroles entre los portales, en el borde de la explanada
	for i in n:
		var a := (i + 0.5) * TAU / n - PI / 2
		l.mover(cos(a) * 17.5, 0, sin(a) * 17.5, -a)
		l.pieza(0, 1.4, 0, 0.5, 2.8, 0.5, PIEDRA_OSCURA)
		l.pieza(0, 2.95, 0, 0.7, 0.3, 0.7, ORO)
		l.pieza(0, 3.35, 0, 0.45, 0.5, 0.45, Color("ffe2a0"), true)
		l.pieza(0, 3.7, 0, 0.7, 0.2, 0.7, ORO)
		l.solido(0, 1.4, 0, 0.5, 2.8, 0.5)


func _brillo(c: Color, alfa: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(c.r, c.g, c.b, alfa)
	if alfa < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


## El portal más cercano a una posición (a menos de "hasta"), o {}.
func portal_cerca(pos: Vector3, hasta := 3.6) -> Dictionary:
	var mejor := {}
	var d_mejor := hasta
	var local := to_local(pos)
	for p in portales:
		var d := Vector2(local.x - p.pos.x, local.z - p.pos.z).length()
		if d < d_mejor:
			d_mejor = d
			mejor = p
	return mejor


func _process(delta: float) -> void:
	_t += delta
	if is_instance_valid(_cristales):
		_cristales.rotation.y += delta * 0.6
		_cristales.position.y = 4.6 + sin(_t * 1.3) * 0.18
	for i in _paneles.size():
		var m := _paneles[i].material_override as StandardMaterial3D
		m.albedo_color.a = 0.42 + 0.16 * sin(_t * 2.2 + i)
