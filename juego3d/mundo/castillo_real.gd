extends Node3D
## Castillos reales de cada bando, al norte de su capital: El Gran Guardián de los perros (un perro colosal de piedra
## echado con una catedral gótica en el lomo, sobre el camino real de Bastión del Alba) y La Gran Esfinge de los gatos
## (una gata de mármol echada con la catedral de la Reina Aurelia en el lomo, al norte de Miraluna).
## Datos: juego/datos/castillos.json y la malla de cada uno en juego/datos/castillos/<bando>.bin; los genera
## herramientas/castillos/exportar.py con las mismas piezas de las imágenes de diseño.
##   - El podio (losas, escalinata, estanque y jardines) se escribe en los datos de cada zona al leerla
##     (urbanizar(), lo llama mundo_zonas.gd igual que con las ciudades grandes). En las celdas "libres" de
##     alrededor solo se quitan los árboles.
##   - El castillo en sí es una malla de triángulos con color (una parte con luz y sombra, otra que brilla: vidrieras,
##     braseros, ojos) y un mapa de alturas para el choque. mundo_zonas.gd lo arma cuando el jugador se acerca
##     (CERCA) y lo suelta al alejarse (LEJOS).
## Coordenadas locales: el centro del castillo a la altura del suelo de alrededor; +z es el sur (la entrada).

const RUTA := "res://juego/datos/castillos.json"
const CERCA := 260.0
const LEJOS := 320.0
const VISTA := 360.0
const TIERRA_LADO := Color8(112, 87, 69)

static var _datos := {}

var bando := ""


static func datos() -> Dictionary:
	if _datos.is_empty() and FileAccess.file_exists(RUTA):
		var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
		if d is Dictionary:
			_datos = d
	return _datos


## Bandos que tienen castillo.
static func bandos() -> Array:
	var salida := []
	var d := datos()
	for k in d:
		if d[k] is Dictionary and d[k].has("centro"):
			salida.append(str(k))
	return salida


## Centro en el mundo (x, altura del suelo, z).
static func centro(b: String) -> Vector3:
	var c: Array = datos()[b].centro
	return Vector3(float(c[0]), float(c[1]), float(c[2]))


## Rectángulo del mundo que toca el castillo (con un margen para las celdas de 3 de los bordes).
static func area(b: String) -> Rect2i:
	var o: Array = datos()[b].ocupa
	return Rect2i(int(o[0]), int(o[1]), int(o[2]), int(o[3])).grow(6)


## Celdas de 3 x 3 (índice x/3, z/3) donde no crecen matas: todo lo que ocupa el castillo.
static func reservas() -> Array:
	var salida := []
	for b in bandos():
		for lista in [datos()[b].celdas, datos()[b].libres]:
			for c in lista:
				salida.append(Vector2i(floori(float(c[0]) / 3.0), floori(float(c[1]) / 3.0)))
	return salida


## Escribe el podio del castillo en los datos de una zona (o pedazo de zona). Solo cambia las celdas de 3 x 3 que
## caen dentro de `rect`. `arboles`: la tabla de árboles de la zona (se quitan los que quedan bajo el castillo).
static func urbanizar(d: Dictionary, rect: Rect2i, arboles: Dictionary) -> void:
	for b in bandos():
		if not rect.intersects(area(b)):
			continue
		var plan := {}
		for c in datos()[b].celdas:
			var celda := Vector2i(int(c[0]), int(c[1]))
			if rect.has_point(celda):
				plan[celda] = c
		var libres := {}
		for c in datos()[b].libres:
			var celda := Vector2i(int(c[0]), int(c[1]))
			if rect.has_point(celda):
				libres[celda] = true
		if plan.is_empty() and libres.is_empty():
			continue
		if not d.has("cubos"):
			d["cubos"] = []
		if not d.has("losas"):
			d["losas"] = []
		# Fuera lo que había: en el podio, todo; en las celdas libres, troncos, rocas chicas y adornos.
		for campo in ["cubos", "losas"]:
			var originales: Array = d[campo]
			var paso := 8 if campo == "cubos" else 9
			var salida := []
			var inicio := 0
			for i in range(0, originales.size(), paso):
				var k := Vector2i(floori(float(originales[i]) / 3.0) * 3, floori(float(originales[i + 2]) / 3.0) * 3)
				var quitar := plan.has(k) or (libres.has(k) and paso == 8 and float(originales[i + 3]) < 3.0)
				if quitar:
					if inicio < i:
						salida.append_array(originales.slice(inicio, i))
					inicio = i + paso
			salida.append_array(originales.slice(inicio))
			d[campo] = salida
		for k in arboles.keys():
			var celda := Vector2i(floori(k.x / 3.0) * 3, floori(k.y / 3.0) * 3)
			if plan.has(celda) or libres.has(celda):
				arboles.erase(k)
		var luces := []
		for l in d.get("luces", []):
			if not plan.has(Vector2i(floori(float(l[0]) / 3.0) * 3, floori(float(l[2]) / 3.0) * 3)):
				luces.append(l)
		d["luces"] = luces
		# Columnas nuevas: piedra hasta arriba, con el color del podio en la tapa.
		for celda in plan:
			var c: Array = plan[celda]
			var h := int(c[2])
			var arriba := (Color(str(c[4])).to_rgba32() >> 8) << 2
			var lado := Color(str(c[5]))
			if str(c[3]) == "w":
				var fondo := maxi(0, floori((h - 2) / 3.0) * 3)
				for y in range(0, fondo, 3):
					d.cubos.append_array([celda.x, y, celda.y, 3, TIERRA_LADO.r8, TIERRA_LADO.g8, TIERRA_LADO.b8, (0x9b968c << 2) if y + 3 == fondo else 0])
				d.losas.append_array([celda.x, fondo, celda.y, 3, maxi(1, h - 1 - fondo), 74, 163, 216, 1])
				continue
			var cima := h - posmod(h, 3)
			for y in range(0, cima, 3):
				d.cubos.append_array([celda.x, y, celda.y, 3, lado.r8, lado.g8, lado.b8, arriba if y + 3 == h else 0])
			if h > cima:
				d.losas.append_array([celda.x, cima, celda.y, 3, h - cima, lado.r8, lado.g8, lado.b8, arriba])


# ------------------------------------------------------------------ el castillo en pantalla

func construir(b: String) -> void:
	bando = b
	name = "Castillo_" + b
	var ruta := str(datos()[b].get("malla", ""))
	if not FileAccess.file_exists(ruta):
		push_warning("Falta la malla del castillo: " + ruta)
		return
	var v = bytes_to_var(FileAccess.get_file_as_bytes(ruta))
	if not (v is Array) or (v as Array).size() < 11:
		push_warning("Malla del castillo inválida: " + ruta)
		return
	for k in 2:
		var pos: PackedVector3Array = v[3 * k]
		if pos.is_empty():
			continue
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = pos
		arrays[Mesh.ARRAY_NORMAL] = v[3 * k + 1]
		arrays[Mesh.ARRAY_COLOR] = v[3 * k + 2]
		var malla := ArrayMesh.new()
		malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.roughness = 0.92
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		var mi := MeshInstance3D.new()
		mi.name = "Brilla" if k == 1 else "Piedra"
		if k == 1:
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.mesh = malla
		mi.material_override = mat
		mi.visibility_range_end = VISTA
		add_child(mi)
	# Choque: mapa de alturas de lo construido (donde no hay nada se hunde y manda el terreno).
	var ancho: int = v[7]
	var largo: int = v[8]
	var forma := HeightMapShape3D.new()
	forma.map_width = ancho
	forma.map_depth = largo
	forma.map_data = v[6]
	var choque := CollisionShape3D.new()
	choque.shape = forma
	choque.position = Vector3(float(v[9]) + (ancho - 1) * 0.5, 0.0, float(v[10]) + (largo - 1) * 0.5)
	var cuerpo := StaticBody3D.new()
	cuerpo.name = "Choque"
	cuerpo.add_child(choque)
	add_child(cuerpo)
