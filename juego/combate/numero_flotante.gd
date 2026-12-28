extends Control
## Una columna por objetivo y capa. El acumulado es visual, nunca aplica daño.
const DURACION := 1.05
const PAUSA := 1.35
const MAX_COLUMNAS := 32
const MAX_GOLPES := 5
const TINTA := Color("231c1a")
const CREMA := Color("fffbee")
const ORO := Color("ffde82")
const GRANATE := Color("741e13")
static var de_mascota := Color.TRANSPARENT
static var _fuente: FontVariation
var destino := ""
var seguir: Callable
var origen := Vector2.ZERO
var golpes: Array[Dictionary] = []
var cantidad := 0
var total := 0
var pausa := 0.0
var desplazamiento := 0.0
var _resumen_y := 0.0

static func crear(padre: Node, posicion: Vector2, valor: int, fuerte := false, objetivo: Variant = null, proyectar := Callable()) -> void:
	if valor <= 0 or not is_instance_valid(padre) or not padre.is_inside_tree():
		return
	if padre is Control and (posicion.x < -30 or posicion.y < -30):
		return
	var clave := "" if objetivo == null else ("n:" + str(objetivo.get_instance_id()) if objetivo is Object else "j:" + str(objetivo))
	var vivos := padre.get_tree().get_nodes_in_group("numeros_danio")
	var columna = null
	var vecinos: Array = []
	for otro in vivos:
		if otro.get_parent() != padre or otro.is_queued_for_deletion():
			continue
		if otro.destino == clave and (clave != "" or otro.origen.distance_to(posicion) < 36.0):
			columna = otro
		elif absf(otro.origen.y - posicion.y) < 170 and otro.pausa < DURACION:
			vecinos.append(otro)
	if columna == null:
		if vivos.size() >= MAX_COLUMNAS:
			vivos[0].remove_from_group("numeros_danio")
			vivos[0].queue_free()
		columna = new()
		columna.mouse_filter = MOUSE_FILTER_IGNORE
		columna.z_index = 4000
		columna.destino = clave
		padre.add_child(columna)
		columna.add_to_group("numeros_danio")
		# Dos monstruos juntos conservan sus cifras y su propio contador.
		for dx in [0, -155, 155, -280, 280]:
			var x: float = posicion.x + dx
			if padre is Control and (x < 70 or x > padre.get_viewport_rect().size.x - 70):
				continue
			var libre := true
			for v in vecinos:
				if absf(v.origen.x + v.desplazamiento - x) < 142:
					libre = false
					break
			if libre:
				columna.desplazamiento = dx
				break
	columna.origen = posicion
	columna.seguir = proyectar
	columna._agregar(valor, fuerte, de_mascota)

func _agregar(valor: int, fuerte: bool, mascota: Color) -> void:
	if _fuente == null:
		_fuente = FontVariation.new()
		_fuente.base_font = preload("res://juego/fuentes/Montserrat.ttf")
		_fuente.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 900}

	if pausa >= PAUSA:
		cantidad = 0
		total = 0
	pausa = 0
	cantidad += 1
	total += valor
	var tam := 64 if fuerte else 43
	if mascota.a > 0: tam = roundi(tam * 0.78)
	golpes.push_front({"texto":str(valor), "edad":0.0, "tam":tam, "fuerte":fuerte, "tinte":mascota})
	if golpes.size() > MAX_GOLPES:
		golpes.pop_back()
	_colocar()
	queue_redraw()

func _colocar() -> void:
	if seguir.is_valid():
		origen = seguir.call()
	position = origen + Vector2(desplazamiento, -69)
	if get_parent() is Control:
		var pantalla := get_viewport_rect().size
		visible = Rect2(Vector2.ZERO, pantalla).grow(24).has_point(origen)
		position.x = clampf(position.x, 87, pantalla.x - 87)
		position.y = clampf(position.y, 114, pantalla.y-24)

func _process(delta: float) -> void:
	pausa += delta
	if pausa >= PAUSA:
		remove_from_group("numeros_danio")
		queue_free()
		return
	# Al desvanecerse una línea, el total sigue flotando en vez de saltar hacia abajo.
	_resumen_y += (68.0 if pausa < 0.52 else -12.0) * delta
	modulate.a = 1.0 - smoothstep(PAUSA - 0.24,PAUSA,pausa)
	for g in golpes:
		g.edad += delta
	while not golpes.is_empty() and golpes.back().edad >= DURACION:
		golpes.pop_back()
	_colocar()
	queue_redraw()

func _rotulo(t: String, p: Vector2, tam: int, color: Color, borde: Color, grosor: int, fondo: int) -> void:
	var b := (p + Vector2(-_fuente.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x * 0.5, tam * 0.35)).round()
	draw_string_outline(_fuente, b + Vector2(1,fondo), t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, grosor + 2, Color("150f12da"))
	draw_string_outline(_fuente, b, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, grosor, borde)
	draw_string(_fuente, b, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, color)

func _draw() -> void:
	var y := -minf(pausa, 0.85) * 43.0
	var alto := 0.0
	for i in golpes.size():
		var g := golpes[i]
		var edad := float(g.edad)
		var fuerte := bool(g.fuerte)
		var tam := int(g.tam)
		# Golpe seco, pequeño rebote y ascenso. Las líneas anteriores se encogen.
		var escala := 1.0 - minf(0.38, i*0.09 + edad*0.13)
		escala *= lerpf(0.66,1.13,edad/0.08) if edad < 0.08 else 1.0 + 0.13*maxf(0.0,1.0-(edad-0.08)/0.14)
		var h := tam * escala * 0.91
		if i > 0: y -= (alto + h) * 0.5 + 2
		if get_parent() is Control and position.y + y - h * 0.5 < 38.0: break
		alto = h
		var tinte: Color = g.tinte
		var color := tinte if tinte.a > 0 else (Color("ffca47") if fuerte else CREMA)
		var a := 1.0 - smoothstep(DURACION - 0.28,DURACION,edad)
		# La opacidad incluye los bordes para que nunca quede una silueta vacía.
		draw_set_transform_matrix(Transform2D(Vector2(escala,0),Vector2(-0.2,1)*escala,Vector2(0,y)))
		_numero(g.texto,tam,color,fuerte,a)
	if cantidad >= 2 and (not (get_parent() is Control) or position.y > 51):
		_resumen_y = minf(_resumen_y, y - alto * 0.5 - 20)
		var arriba := _resumen_y
		if get_parent() is Control: arriba = maxf(22-position.y,arriba)
		draw_set_transform_matrix(Transform2D(Vector2(1,0),Vector2(-0.2,1),Vector2(-12,arriba)))
		_rotulo("%d HITS  %d" % [cantidad,total], Vector2.ZERO, 23, ORO, TINTA, 7, 2)

func _numero(t: String, tam: int, color: Color, fuerte: bool, a: float) -> void:
	var p := Vector2(-_fuente.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x * 0.5, tam * 0.35).round()
	var borde := GRANATE if fuerte else TINTA
	var ancho := 12 if fuerte else 9
	draw_string_outline(_fuente, p + Vector2(1,5 if fuerte else 3), t, HORIZONTAL_ALIGNMENT_LEFT,-1,tam,ancho+3,Color("170d11",0.86*a))
	draw_string_outline(_fuente, p, t, HORIZONTAL_ALIGNMENT_LEFT,-1,tam,ancho,Color(borde,a))
	if fuerte:
		draw_string(_fuente,p+Vector2(0,3),t,HORIZONTAL_ALIGNMENT_LEFT,-1,tam,Color("e57815",a))
	draw_string(_fuente,p,t,HORIZONTAL_ALIGNMENT_LEFT,-1,tam,Color(color,a))
