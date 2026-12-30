extends Control
## Personalizar al personaje: el gato vivo, en grande y girando, y al lado lo que se le puede cambiar (Vivo.RASGOS). Nada de esto toca la raza, la clase ni las
## habilidades: solo cómo se ve. Se usa en dos lugares:
##   al crearlo (entrada.gd), donde «Listo» devuelve lo elegido;
##   en la peluquería (juego3d/mundo/peluqueria.gd), donde cuesta oro: `precio` mayor que 0 cambia los botones de abajo y avisa con `paga`.
##
## Es la misma pantalla en PC y en celular: todo se toca con el dedo y nada depende de pasar el mouse por encima. Las opciones salen de datos.json de cada raza
## (Vivo.tonos): si se suma un color, aparece solo, y una raza que no tiene un rasgo no muestra su pestaña.
##
##     var p := Personalizar.new()
##     p.abrir(self, "gato_maine_coon", "macho", {"ojos": 0, "boca": 0, "tonos": [...]})
##     p.listo.connect(func(t): tonos = t)

signal listo(tonos: Array)
signal paga(tonos: Array)                        # la peluquería: quiere cambiarse por lo que cuesta (contestar con cobrado o no_alcanza)
signal cerrada

const Razas := preload("res://juego3d/jugador/razas.gd")
const Son := preload("res://juego3d/audio/son.gd")

## Cada rasgo: cuál es, en qué pestaña va, qué es, cómo se muestran sus opciones, columnas y filas de la grilla, y desde dónde mira la cámara. Los que van seguidos en
## la misma pestaña la comparten, con un botón para cada uno arriba de las opciones: lo último es lo que dice ese botón.
const PESTANAS := [
	["pelaje", "Pelaje", "Color del pelaje", "cola", 4, 3, "cuerpo"],
	["raya", "Rayas", "Color de las rayas", "cola", 4, 3, "cuerpo"],
	["dibujo", "Modelo", "Modelo de las rayas", "foto", 5, 2, "cuerpo"],
	["mirada", "Ojos", "Modelo de los ojos", "foto", 3, 2, "ojos", "Modelo"],
	["ojo", "Ojos", "Color de los ojos", "ojos", 4, 3, "ojos", "Color"],
	["claro", "Patas", "Pecho, guantes y calcetines", "foto", 4, 2, "cuerpo"],
	["nariz", "Nariz", "Nariz y almohadillas", "hocico", 3, 2, "nariz"],
	["marca", "Marcas", "Cicatrices y oreja mordida", "foto", 2, 2, "marcas"],
	["melena", "Melena", "Melena", "foto", 2, 2, "melena"],
]
## El Esfinge no tiene pelo: lo suyo es la piel y la tinta que lleva dibujada. Rasgo -> [pestaña, qué es, cómo se muestra, columnas, filas].
const SIN_PELO := ["gato_esfinge"]
const DE_PIEL := {"pelaje": ["Piel", "Color de la piel", "cara", 4, 3], "raya": ["Tinta", "Color de la tinta", "cara", 4, 3], "dibujo": ["Dibujos", "Dónde lleva la tinta", "foto", 3, 2]}
## Dónde se para la cámara: a qué altura mira, a qué distancia, y hacia dónde queda el gato (radianes; null = da la vuelta).
const CAMARA := {"cuerpo": [1.03, 6.35, null], "cara": [1.68, 3.0, -0.18], "ojos": [1.70, 2.25, -0.18], "nariz": [1.52, 3.7, 0.0], "marcas": [1.72, 3.0, 0.62], "melena": [1.45, 4.5, null]}
## Las fotos chicas de cada opción: [hacia dónde mira el gato, qué encuadra (centro x, centro y, alto; en bloques)]. Con dos, van lado a lado.
const TOMAS := {
	"mirada": [[0.0, Vector3(0.0, 1.39, 0.42)]],
	"dibujo": [[-1.05, Vector3(0.18, 0.96, 2.12)]],
	"claro": [[0.30, Vector3(0.02, 0.94, 2.10)]],
	"marca": [[0.72, Vector3(-0.21, 1.70, 0.46)], [0.72, Vector3(0.05, 1.41, 0.46)]],
	"melena": [[-0.30, Vector3(0.0, 1.28, 1.36)], [2.95, Vector3(0.0, 1.28, 1.36)]],
}
const TAM := Vector2(1640, 940)
const ESCENARIO := Rect2(36, 104, 748, 796)
const DERECHA := Rect2(822, 236, 782, 556)       # la grilla de muestras
const PASO := 12.0
const JUNTAS := 74.0                             # lo que baja la grilla cuando la pestaña es de dos rasgos (Modelo | Color)
const ROTULO := 42.0                             # lo que ocupa el nombre al pie de cada muestra
const CREMA := Color(0.98, 0.92, 0.78)
const DORADO := Color(1.0, 0.78, 0.32)
const PARA_VER := 1.0 / 0.774                    # los colores de datos.json ya vienen oscurecidos por el material del pelo: así se ven en la muestra como en el sol

var tonos: Array = Razas.tonos_de(null)
var raza := ""
var sexo := "macho"
var cara := {}
var precio := 0                                  # mayor que 0: es la peluquería
var oro := 0
var vivo: Node3D

var _al_abrir: Array = []
var _hay := {}                                   # lo que se puede elegir
var _p: Array = []                               # los rasgos de esta raza (filas de PESTANAS)
var _de_piel := false                            # es de SIN_PELO
var _grupos: Array = []                          # sus pestañas: [nombre, [qué filas de _p van adentro]]
var _pestana := 0
var _botones: Array[Button] = []
var _juntas: Array[Button] = []                  # los de adentro de una pestaña de dos rasgos
var _placa: Control
var _boton_si: Button
var _grilla: Control
var _que: Label
var _cual: Label
var _nota: Label
var _pivote: Node3D
var _cam: Camera3D
var _giro := 0.5
var _suelto := 99.0                              # segundos desde que dejaron de girarlo con el dedo
var _agarrado := false
var _reloj := 0.0
var _mira := 1.03
var _ojos := []                                  # en los perros y el Esfinge, dónde tiene los ojos y cuánto los separa (Vivo.los_ojos): la cámara y las fotos salen de ahí, sirve para cualquiera
var _toco := false                               # ya eligió algo
var _alto := 1.0                                 # las alturas de CAMARA son del Maine Coon: cuánto mide esta raza al lado suyo (en las fotos chicas todos miden lo mismo)
var _lejos := 7.2
var _mundo_mini: World3D
var _pivote_mini: Node3D
var _mini: Node3D                                # el gato de las fotos chicas: uno solo, quieto, al que se le va cambiando lo que se muestra
var _fotos := {}                                 # rasgo -> [[SubViewport, opción, giro], ...]
var _tanda := 0
var _foto: TextureRect                           # lo que se veía atrás al abrirla
var _cerrando := false
var _esperando := false                          # pagó y el servidor todavía no contesta: que no cambie nada mientras tanto
var _negrita: FontVariation
## Solo el creador usa el visor compartido. La peluquería conserva su propia cámara y su tarima.
var escenario: Control
var _opciones: Control



func abrir(donde: Node, r: String, s: String, c: Dictionary) -> void:
	raza = r
	sexo = s
	cara = Razas.cara_de(c)
	tonos = (cara["tonos"] as Array).duplicate()
	_al_abrir = tonos.duplicate()
	_hay = Razas.Vivo.tonos(raza, sexo)
	Muestra.de_perro = raza.begins_with("perro_")
	_alto = Razas.Vivo.portes.get(Razas.Vivo.cual(raza, sexo), 1.0) / Razas.Vivo.portes["gato_maine_coon"]
	_p = PESTANAS.filter(func(q: Array) -> bool: return (_hay.get(q[0], []) as Array).size() > 1)
	for i in _p.size():                                  # la que le dice de otra manera (en datos.json, «nombres»): el Mau tiene manchas y no rayas
		var suyo = (_hay.get("nombres", {}) as Dictionary).get(_p[i][0])
		if suyo != null:
			_p[i] = [_p[i][0], suyo[0], suyo[1]] + (_p[i] as Array).slice(3)
	_de_piel = raza in SIN_PELO
	if _de_piel:
		_p = _p.map(func(q: Array) -> Array: return q if not DE_PIEL.has(q[0]) else [q[0]] + DE_PIEL[q[0]] + q.slice(6))
	for i in _p.size():
		if _grupos.is_empty() or _grupos[-1][0] != _p[i][1]:
			_grupos.append([_p[i][1], []])
		_grupos[-1][1].append(i)
	if _grupos.size() == 1:                              # la que solo elige los ojos: una pestaña para cada cosa
		_grupos = _grupos[0][1].map(func(i: int) -> Array: return [_p[i][7] if _p[i].size() > 7 else _p[i][1], [i]])
	donde.add_child(self)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	if _negrita == null:
		_negrita = FontVariation.new()
		_negrita.base_font = get_theme_default_font()
		_negrita.variation_embolden = 0.9
	if escenario != null:
		_negrita.base_font = preload("res://juego/fuentes/Montserrat.ttf")
		_negrita.variation_embolden = 0.0
		_negrita.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 620}
		_agregar_opciones()
	else:
		_abrir_ventana()
	_elegir_pestana(0, false)
	_pintar(false)
	modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 1.0, 0.18)
	tw.tween_callback(_descansa_el_mundo.bind(true))
	Son.ef("ui_abrir")
	await get_tree().create_timer(0.5).timeout
	if not _cerrando and is_instance_valid(vivo):
		vivo.emocion("Saludo")


func _agregar_opciones() -> void:
	vivo = escenario.vivo
	_pivote = escenario.pivote
	_giro = -0.38
	_opciones = Control.new()
	_placa = _opciones
	_opciones.size = TAM
	_opciones.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_opciones)
	_armar_derecha(_opciones)
	var encabezado := _etiqueta("Pelaje y marcas",53)
	encabezado.label_settings.font = preload("res://juego/fuentes/Cardo-Bold.ttf")
	encabezado.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	encabezado.position = Vector2(DERECHA.position.x,-65)
	encabezado.size.x = DERECHA.size.x
	_opciones.add_child(encabezado)
	var cancelar := _boton("Cancelar","oscuro",Vector2(260,62))
	cancelar.flat = true
	cancelar.position = Vector2(DERECHA.get_center().x-130,921)
	cancelar.add_theme_font_size_override("font_size",24)
	cancelar.pressed.connect(cerrar)
	_opciones.add_child(cancelar)
	gui_input.connect(_girar)
	mouse_exited.connect(func(): _agarrado = false)
	mouse_default_cursor_shape = Control.CURSOR_DRAG
	resized.connect(_centrar_opciones)
	_centrar_opciones()


func _centrar_opciones() -> void:
	_opciones.scale = Vector2.ONE * 0.918
	_opciones.position = size * Vector2(0.782,0.50) - Vector2(DERECHA.get_center().x,460) * _opciones.scale


func _abrir_ventana() -> void:
	_foto_de_atras()
	var velo := ColorRect.new()
	velo.color = Color(0.03, 0.02, 0.07, 0.90)
	velo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	velo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(velo)
	var placa := Panel.new()
	var e := _caja(Color(0.08, 0.07, 0.15, 0.92), DORADO.darkened(0.15), 3, 28)
	e.shadow_color = Color(0, 0, 0, 0.45)
	e.shadow_size = 26
	e.shadow_offset = Vector2(0, 10)
	placa.add_theme_stylebox_override("panel", e)
	placa.set_anchors_preset(Control.PRESET_CENTER)
	placa.position = -TAM / 2.0
	placa.size = TAM
	add_child(placa)
	_placa = placa
	var titulo := _etiqueta(("Cámbiale el look a tu %s" if precio > 0 else "Personaliza a tu %s") % Razas.nombre(raza), 40)
	titulo.position = Vector2(52, 34)
	placa.add_child(titulo)
	_armar_escenario(placa)
	_armar_derecha(placa)


## El mundo casi no se ve detrás del velo: queda una foto suya, y mientras tanto no se lo sigue dibujando (en el celular es lo que más cuesta).
func _foto_de_atras() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var im := get_viewport().get_texture().get_image()
	if im == null or im.is_empty():
		return
	_foto = TextureRect.new()
	_foto.texture = ImageTexture.create_from_image(im)
	_foto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_foto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_foto)
	_foto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _descansa_el_mundo(si: bool) -> void:
	if is_inside_tree() and (not si or (_foto != null and not _cerrando)):
		get_viewport().disable_3d = si


func _exit_tree() -> void:
	_descansa_el_mundo(false)


# ------------------------------------------------------------------ el gato, en su tarima

func _armar_escenario(placa: Control) -> void:
	var fondo := TextureRect.new()
	var g := Gradient.new()
	g.set_color(0, Color(0.52, 0.40, 0.66, 0.95))
	g.set_color(1, Color(0.10, 0.08, 0.19, 0.0))
	g.add_point(0.45, Color(0.30, 0.22, 0.44, 0.80))
	var tx := GradientTexture2D.new()
	tx.gradient = g
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.46)
	tx.fill_to = Vector2(0.5, 1.0)
	fondo.texture = tx
	fondo.position = ESCENARIO.position
	fondo.size = ESCENARIO.size
	fondo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	placa.add_child(fondo)
	var marco := SubViewportContainer.new()
	marco.stretch = true
	marco.position = ESCENARIO.position
	marco.size = ESCENARIO.size
	marco.mouse_filter = Control.MOUSE_FILTER_STOP
	marco.mouse_default_cursor_shape = Control.CURSOR_DRAG
	marco.gui_input.connect(_girar)
	placa.add_child(marco)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	marco.add_child(vp)
	_luces(vp, true)
	_cam = Camera3D.new()
	_cam.fov = 26.0
	vp.add_child(_cam)
	_pivote = Node3D.new()
	vp.add_child(_pivote)
	_pivote.add_child(_tarima())
	vivo = _gato(_pivote)
	if raza.begins_with("perro") or _de_piel:
		_ojos = vivo.los_ojos()
	var pista := _etiqueta("Arrástralo para girarlo", 23)
	pista.label_settings.font_color = Color(1, 0.95, 0.85, 0.6)
	pista.position = Vector2(54, 88)
	placa.add_child(pista)
	_mover_camara(1.0)


## Uno sin nada puesto (así empieza a jugar), con todos los rasgos a mano para cambiárselos al vuelo.
func _gato(padre: Node3D) -> Node3D:
	var cuadros := Razas.cargar_modelos_equipo(raza, padre, {}, null, sexo, {"ojos": cara["ojos"], "boca": cara["boca"], "tonos": tonos.duplicate(), "probando": true})
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	return Razas.Vivo.de(cuadros)


## Luz tibia de un lado (giro), azulada del otro y una de atrás que le dibuja el borde del pelo.
func _luces(vp: SubViewport, sombra: bool, giro := 0.62) -> void:
	for d in [[Vector3(-0.72, giro, 0), Color(1.0, 0.92, 0.80), 0.80, sombra], [Vector3(-0.25, -0.95, 0), Color(0.66, 0.76, 1.0), 0.38, false], [Vector3(-0.35, 2.75, 0), Color(1.0, 0.86, 0.62), 0.55, false]]:
		var l := DirectionalLight3D.new()
		l.rotation = d[0]
		l.light_color = d[1]
		l.light_energy = d[2]
		l.shadow_enabled = d[3]
		l.directional_shadow_max_distance = 12.0
		vp.add_child(l)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color(0.72, 0.72, 0.86)
	amb.environment.ambient_light_energy = 0.50
	vp.add_child(amb)


## Una tarima de piedra de doce lados con filo de oro, de caras planas como todo lo demás.
func _tarima() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 12
	var perfil := [[0.92, -0.20, Color(0.13, 0.11, 0.21)], [0.92, -0.13, Color(0.19, 0.16, 0.29)], [1.02, -0.13, Color(0.42, 0.27, 0.09)], [1.02, -0.06, Color(0.60, 0.41, 0.14)],
			[0.94, -0.06, Color(0.52, 0.35, 0.12)], [0.90, 0.0, Color(0.27, 0.23, 0.39)], [0.0, 0.0, Color(0.25, 0.22, 0.37)]]
	for i in perfil.size() - 1:
		for k in n:
			var a := TAU * k / n
			var b := TAU * (k + 1) / n
			var r0: float = perfil[i][0]
			var r1: float = perfil[i + 1][0]
			var p := [Vector3(cos(a) * r0, perfil[i][1], sin(a) * r0), Vector3(cos(b) * r0, perfil[i][1], sin(b) * r0),
					Vector3(cos(b) * r1, perfil[i + 1][1], sin(b) * r1), Vector3(cos(a) * r1, perfil[i + 1][1], sin(a) * r1)]
			var c: Color = perfil[i + 1][2]
			c = c.darkened(0.10 * float((k * 7) % 3) / 2.0)
			for t in [[0, 1, 2], [0, 2, 3]]:
				var nor: Vector3 = ((p[t[2]] as Vector3) - p[t[0]]).cross((p[t[1]] as Vector3) - p[t[0]])
				if nor.length_squared() < 1e-9:
					continue
				for q in t:
					st.set_normal(nor.normalized())
					st.set_color(c)
					st.add_vertex(p[q])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.9
	mi.material_override = m
	return mi


func _girar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_agarrado = e.pressed
	elif e is InputEventMouseMotion and _agarrado:        # el dedo también llega como mouse (emulate_mouse_from_touch)
		_giro += e.relative.x * 0.011
		_suelto = 0.0


func _process(delta: float) -> void:
	_reloj += delta
	_suelto += 0.0 if _agarrado else delta
	var fijo = _camara()[2]
	if _suelto > (2.5 if fijo == null else 1.4):
		if fijo == null:
			_giro += delta * 0.42
		else:                                             # de frente, meciéndose apenas
			_giro = lerp_angle(_giro, float(fijo) + 0.22 * sin(_reloj * 0.7), 1.0 - exp(-5.0 * delta))
	_mover_camara(1.0 - exp(-6.0 * delta))


## [a qué altura mira, a qué distancia, hacia dónde queda]. En los perros, para los ojos: la cabeza entera con su melena; si es lo primero que se ve, saluda de cuerpo entero y después se acerca.
func _camara() -> Array:
	var c: Array = CAMARA[_p[_pestana][6]]
	if _p[_pestana][6] != "ojos" or _ojos.is_empty():
		return [c[0] * _alto, c[1], c[2]]
	if _reloj > 2.9 or _toco or _p[0][6] != "ojos":
		return [_ojos[0].y - 0.62 * float(_ojos[1]), 17.5 * float(_ojos[1]), -0.18]
	return [CAMARA["cuerpo"][0] * _alto, CAMARA["cuerpo"][1] * _alto, -0.18]


func _mover_camara(k: float) -> void:
	var c := _camara()
	_mira = lerpf(_mira, c[0], k)
	_lejos = lerpf(_lejos, c[1], k)
	_pivote.rotation.y = _giro
	if escenario != null: return
	_cam.position = Vector3(0, _mira + _lejos * 0.07, _lejos)
	_cam.look_at(Vector3(0, _mira, 0))


# ------------------------------------------------------------------ lo que se elige

func _armar_derecha(placa: Control) -> void:
	var cols := mini(4, _grupos.size())
	var filas := ceili(_grupos.size() / float(cols))
	var tam := Vector2((DERECHA.size.x - (cols - 1) * PASO) / cols, minf(84.0, (150.0 - (filas - 1) * 10.0) / filas))
	var arriba := 30.0 + (150.0 - filas * tam.y - (filas - 1) * 10.0) / 2.0
	for i in _grupos.size():
		var dentro: Array = _grupos[i][1]
		var b := _pestana_nueva(_grupos[i][0], _p[dentro[-1]][0], Rect2(Vector2(DERECHA.position.x + i % cols * (tam.x + PASO), arriba + i / cols * (tam.y + 10.0)), tam), func() -> void:
			_elegir_pestana(_pestana if _pestana in dentro else dentro[0]))
		placa.add_child(b)
		_botones.append(b)
	_que = _etiqueta("", 28)
	_que.position = Vector2(DERECHA.position.x + 4, 189)
	placa.add_child(_que)
	_cual = _etiqueta("", 30)
	_cual.label_settings.font_color = DORADO
	_cual.position = Vector2(DERECHA.position.x, 187)
	_cual.size = Vector2(DERECHA.size.x - 4, 40)
	_cual.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	placa.add_child(_cual)
	_grilla = Control.new()
	_grilla.position = DERECHA.position
	_grilla.size = DERECHA.size
	placa.add_child(_grilla)
	_nota = _etiqueta("", 22)
	_nota.label_settings.font_color = Color(1, 0.95, 0.85, 0.75)
	_nota.position = Vector2(DERECHA.position.x + 4, DERECHA.end.y - 2)
	placa.add_child(_nota)
	var botones := [["Al azar", "azul", 236.0, _al_azar], ["El de siempre", "oscuro", 250.0, _el_de_siempre], ["Listo", "dorado", 272.0, _terminar]]
	if escenario != null: botones[1][0] = "Restablecer"
	if precio > 0:
		botones = [["Al azar", "azul", 172.0, _al_azar], ["Como estaba", "oscuro", 230.0, _como_estaba], ["", "dorado", 356.0, _pagar]]
		var x_ := _boton("Salir", "oscuro", Vector2(150, 60))
		x_.position = Vector2(ESCENARIO.position.x + 14, ESCENARIO.end.y - 64)
		x_.pressed.connect(cerrar)
		placa.add_child(x_)
	var x := DERECHA.position.x
	for d in botones:
		_boton_si = _boton(d[0], d[1], Vector2(d[2], 78))
		_boton_si.position = Vector2(x, 826)
		_boton_si.pressed.connect(d[3])
		placa.add_child(_boton_si)
		x += float(d[2]) + PASO


func _pestana_nueva(nombre: String, rasgo: String, donde: Rect2, al_tocar: Callable) -> Pestana:
	var b := Pestana.new()
	b.text = nombre
	b.rasgo = rasgo
	b.focus_mode = Control.FOCUS_NONE
	b.position = donde.position
	b.size = donde.size
	b.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	b.add_theme_font_size_override("font_size", 27 if nombre.length() < 7 else 23)      # «Manchas» le pisaba el dibujito
	b.add_theme_font_override("font", _negrita)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.pressed.connect(func() -> void:
		Son.ef("ui_clic")
		al_tocar.call())
	return b


## i: el lugar del rasgo en _p. Si comparte la pestaña con otro, arriba quedan los dos botones para pasar de uno a otro.
func _elegir_pestana(i: int, suena := true) -> void:
	_pestana = i
	var q: Array = _p[i]
	for b in _juntas:
		_placa.remove_child(b)
		b.queue_free()
	_juntas.clear()
	var dentro: Array = _grupos.filter(func(g: Array) -> bool: return i in g[1])[0][1]
	var baja := JUNTAS if dentro.size() > 1 else 0.0
	if baja > 0.0:
		var ancho := (DERECHA.size.x - (dentro.size() - 1) * PASO) / dentro.size()
		for k in dentro.size():
			var cual: int = dentro[k]
			var b := _pestana_nueva(_p[cual][7], _p[cual][0], Rect2(DERECHA.position + Vector2(k * (ancho + PASO), 0), Vector2(ancho, JUNTAS - PASO)), _elegir_pestana.bind(cual))
			_placa.add_child(b)
			_juntas.append(b)
	_grilla.position = DERECHA.position + Vector2(0, baja)
	_grilla.size = DERECHA.size - Vector2(0, baja)
	if escenario != null:
		escenario.acercar(q[6] != "cuerpo")
	if suena:
		_suelto = 99.0
		if q[6] == "melena":                              # la melena se mira de espaldas, que es como se lo ve jugando
			_giro = 2.5
	for h in _grilla.get_children():
		_grilla.remove_child(h)
		h.queue_free()
	var lista: Array = _hay[q[0]]
	var cols: int = q[4]
	var filas: int = maxi(q[5], ceili(lista.size() / float(cols)))
	var celda := Vector2((_grilla.size.x - (cols - 1) * PASO) / cols, (_grilla.size.y - (filas - 1) * PASO) / filas)
	if q[3] == "foto" and not _fotos.has(q[0]):
		_armar_fotos(q[0], lista.size(), celda)
	for k in lista.size():
		var m := Muestra.new()
		m.en_entrada = escenario != null
		m.clase = q[3]
		m.nombre = str(lista[k]["n"])
		m.position = Vector2(k % cols, k / cols) * (celda + Vector2(PASO, PASO))
		m.size = celda
		m.fuente = _negrita
		if q[3] == "foto":
			for f in _fotos[q[0]]:
				if f[1] == k:
					m.fotos.append((f[0] as SubViewport).get_texture())
		m.pressed.connect(func() -> void: elegir(q[0], k))
		_grilla.add_child(m)
	_poner_al_dia()


## Elige la opción n de un rasgo (los nombres de Vivo.RASGOS).
func elegir(rasgo: String, n: int) -> void:
	var i: int = Razas.Vivo.RASGOS.find(rasgo)
	Son.ef("ui_clic")
	if tonos[i] == n or _esperando:
		return
	tonos[i] = n
	_toco = true
	_pintar(true)
	if rasgo == "nariz":                                  # que muestre las almohadillas
		vivo.emocion("Saludo")
	elif rasgo == "melena":
		vivo.emocion("Se_peina")


func opcion(rasgo: String) -> Dictionary:
	var lista: Array = _hay.get(rasgo, [])
	var n := int(tonos[Razas.Vivo.RASGOS.find(rasgo)])
	return lista[n] if n < lista.size() else {}


func _al_azar() -> void:
	if _esperando:
		return
	var antes := tonos.duplicate()
	while tonos == antes or _se_pierde():
		for q in _p:
			var i: int = Razas.Vivo.RASGOS.find(q[0])
			tonos[i] = randi() % (_hay[q[0]] as Array).size()
			if i > 3 and randf() < 0.5:                   # los detalles, la mitad de las veces como vienen: con todo cambiado parece un disfraz
				tonos[i] = 0
	Son.ef("ui_punto")
	_pintar(true)


## Rayas que casi no se distinguen del pelaje: al azar no salen (a mano, el que quiera).
func _se_pierde() -> bool:
	if not (_hay.has("pelaje") and _hay.has("raya")):
		return false
	var a := _color(opcion("pelaje")["muestra"])
	var b := _color(opcion("raya")["muestra"])
	return absf(a.get_luminance() - b.get_luminance()) + 0.6 * absf(a.h - b.h) < 0.16


func _el_de_siempre() -> void:
	Son.ef("ui_clic")
	tonos = Razas.tonos_de(null)
	_pintar(true)


func _como_estaba() -> void:
	Son.ef("ui_clic")
	if _esperando:
		return
	tonos = _al_abrir.duplicate()
	_pintar(true)


func _terminar() -> void:
	if _cerrando:
		return
	Son.ef("ui_confirmar")
	listo.emit(tonos.duplicate())
	cerrar(false)


func _pagar() -> void:
	if tonos != _al_abrir and oro >= precio and not _cerrando and not _esperando:
		_esperando = true
		_poner_al_dia()
		paga.emit(tonos.duplicate())


## La peluquería le contesta: ya cobró (se cierra) o no se pudo.
func cobrado() -> void:
	Son.ef("ui_confirmar")
	cerrar(false)


func no_alcanza(cuanto: int) -> void:
	oro = cuanto
	_esperando = false
	Son.ef("ui_error")
	_poner_al_dia()


func no_se_pudo(por_que: String) -> void:
	_esperando = false
	Son.ef("ui_error")
	_poner_al_dia()
	_nota.text = por_que


## En el juego, lo que se teclea es para esta pantalla: que no camine, ataque ni abra otro panel por detrás. Escape sale.
func _input(e: InputEvent) -> void:
	if escenario != null and e.is_action_pressed("ui_cancel") and not _cerrando:
		cerrar()
		get_viewport().set_input_as_handled()
	elif precio > 0 and e is InputEventKey and not _cerrando:
		if e.pressed and e.physical_keycode == KEY_ESCAPE:
			cerrar()
		get_viewport().set_input_as_handled()


func cerrar(suena := true) -> void:
	if _cerrando:
		return
	_cerrando = true
	set_process(false)
	_descansa_el_mundo(false)
	if suena:
		Son.ef("ui_cerrar")
	if escenario != null:
		vivo.pintar(_al_abrir.duplicate(),false)
		cerrada.emit()
		hide()
		queue_free()
		return
	cerrada.emit()
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.14)
	tw.tween_callback(queue_free)


func _pintar(brilla: bool) -> void:
	if vivo != null:
		vivo.pintar(tonos.duplicate(), brilla)
	_poner_al_dia()


## Las marcas de lo elegido, los nombres y las muestras que dependen de lo demás (las rayas se muestran sobre el pelaje que tiene puesto).
func _poner_al_dia() -> void:
	var q: Array = _p[_pestana]
	var rasgo: String = q[0]
	var lista: Array = _hay[rasgo]
	var n := int(tonos[Razas.Vivo.RASGOS.find(rasgo)])
	_que.text = q[2]
	_cual.text = str(opcion(rasgo).get("n", ""))
	var liso: bool = str(opcion("dibujo").get("n", "")) in ["Liso", "Sin tinta"]
	var con_pelo: bool = _hay.has("pelaje")               # la que solo elige los ojos no trae estos
	var pelo: Array = _colores(opcion("pelaje")["c"], 1, 3) if con_pelo else []
	var raya: Array = _colores(opcion("raya")["c"], 0, 3) if _hay.has("raya") else []
	var ojo: Array = _colores(opcion("ojo")["c"], 0, 6, 1.0) if _hay.has("ojo") else []
	var piel: Array = opcion("pelaje")["c"].slice(10, 13) if con_pelo else []
	for k in _grilla.get_child_count():
		var m: Muestra = _grilla.get_child(k)
		m.elegida = k == n
		match rasgo:
			"pelaje":
				m.a = _colores(lista[k]["c"], 1, 3)
				m.b = m.a if liso else raya
				m.rosado = _colores(lista[k]["c"], 10, 3)
			"raya":
				m.a = pelo
				m.b = _colores(lista[k]["c"], 0, 3)
				m.anillos = true
				m.rosado = _colores(piel, 0, 3) if con_pelo else []
			"ojo":
				m.a = _colores(lista[k]["c"], 0, 6, 1.0)
			"nariz":
				m.a = _colores(lista[k].get("c", piel), 0, 3)
		m.queue_redraw()
	for p: Pestana in _botones + _juntas:
		p.pelo = pelo
		p.raya = pelo if liso and p.rasgo != "raya" else raya
		p.ojo = ojo
		p.de_piel = _de_piel
		if con_pelo:
			p.nariz = _colores(opcion("nariz").get("c", piel) if _hay.has("nariz") else piel, 0, 3)
			p.claro = _colores(opcion("pelaje")["c"], 6, 3)
		p.activa = p.rasgo == rasgo if p in _juntas else _pestana in _grupos[_botones.find(p)][1]
		p.vestir(self)
	var aviso := "Sin dibujos no se ve la tinta: elígelos en «Dibujos»." if _de_piel else "Con el modelo Liso no se ven las rayas: elige otro en «Modelo»."
	_nota.text = aviso if rasgo == "raya" and liso else ""
	if precio > 0:
		var cambia := tonos != _al_abrir
		_boton_si.text = "Cambiar · %d de oro" % precio
		_boton_si.disabled = not cambia or oro < precio or _esperando
		_nota.text = "Tienes %d de oro%s" % [oro, ": te faltan %d" % (precio - oro) if oro < precio else ("" if cambia else ". Elige lo que quieras cambiar: todo junto cuesta %d" % precio)]
	if q[3] == "foto":
		_sacar_fotos(rasgo)


static func _color(c: Array, k := 1.0) -> Color:
	return Color(minf(1.0, c[0] * k), minf(1.0, c[1] * k), minf(1.0, c[2] * k))


static func _colores(lista: Array, desde: int, cuantos: int, k := PARA_VER) -> Array:
	var out := []
	for i in cuantos:
		out.append(_color(lista[desde + i], k))
	return out


# ------------------------------------------------------------------ las fotos de cada opción, con los colores que lleva elegidos

## Un solo gato y una cámara por foto, todas en el mismo mundito: nueve gatos enteros serían mucho para un celular.
func _armar_fotos(rasgo: String, cuantas: int, celda: Vector2) -> void:
	if _mundo_mini == null:
		_mundo_mini = World3D.new()
	var tomas: Array = TOMAS[rasgo]
	var tam := Vector2i(int((celda.x - 8) / tomas.size()), int(celda.y - ROTULO - 6))
	var lista := []
	for k in cuantas:
		for t: Array in tomas:
			var vp := SubViewport.new()
			vp.world_3d = _mundo_mini
			vp.transparent_bg = true
			vp.msaa_3d = Viewport.MSAA_4X
			vp.size = tam
			vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
			add_child(vp)
			var ve: Vector3 = t[1]
			var cam := Camera3D.new()
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			cam.size = ve.z
			cam.position = Vector3(ve.x, ve.y, 8)
			vp.add_child(cam)
			lista.append([vp, k, float(t[0])])
	_fotos[rasgo] = lista
	if _mini == null:
		_luces(lista[0][0], false, -0.15)                  # más de frente que al grande: aquí no gira, y si no la cara queda en sombra
		_pivote_mini = Node3D.new()
		lista[0][0].add_child(_pivote_mini)
		_mini = _gato(_pivote_mini)
	if rasgo == "mirada" and not _ojos.is_empty():
		_encuadrar_ojos(lista)


## La cara entera, con los ojos al medio, esté donde esté.
func _encuadrar_ojos(lista: Array) -> void:
	var o: Array = _mini.los_ojos()
	for f: Array in lista:
		var cam := (f[0] as SubViewport).get_child(0) as Camera3D
		cam.size = float(o[1]) * 2.35
		cam.position = Vector3(0.0, (o[0] as Vector3).y - float(o[1]) * 0.22, 8.0)


## Saca las fotos de a una por cuadro. Si mientras tanto cambian otra cosa, empieza de nuevo.
func _sacar_fotos(rasgo: String) -> void:
	_tanda += 1
	var mia := _tanda
	var i: int = Razas.Vivo.RASGOS.find(rasgo)
	for f: Array in _fotos[rasgo]:
		var t := tonos.duplicate()
		t[i] = f[1]
		_pivote_mini.rotation.y = f[2]
		_mini.pintar(t)
		(f[0] as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		if not is_inside_tree() or mia != _tanda:
			return
	_mini.process_mode = Node.PROCESS_MODE_DISABLED       # ya tiene su pose: que no gaste


# ------------------------------------------------------------------ letras y botones, los mismos de la entrada

static func _caja(fondo: Color, borde: Color, grosor: int, radio: int) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = fondo
	e.border_color = borde
	e.set_border_width_all(grosor)
	e.set_corner_radius_all(radio)
	return e


func _etiqueta(t: String, tam: int) -> Label:
	var l := Label.new()
	l.text = t
	var ls := LabelSettings.new()
	ls.font_size = tam
	ls.font_color = CREMA
	ls.outline_size = maxi(4, tam / 8) if escenario == null else 0
	ls.outline_color = Color(0.12, 0.08, 0.1)
	l.label_settings = ls
	return l


## hundido = 0 normal, 1 apretado (pierde el relieve de abajo y baja el texto).
func _estilo_boton(fondo: Color, hundido: int) -> StyleBoxFlat:
	if escenario != null:
		var plano := _caja(fondo,fondo.lightened(0.28),2,12)
		plano.content_margin_left = 14
		plano.content_margin_right = 14
		return plano
	var e := _caja(fondo, fondo.darkened(0.38), 0, 16)
	e.border_width_bottom = 2 if hundido else 7
	e.border_width_top = 5 if hundido else 0
	e.content_margin_left = 18
	e.content_margin_right = 18
	if hundido == 0:
		e.shadow_color = Color(0, 0, 0, 0.3)
		e.shadow_size = 6
		e.shadow_offset = Vector2(0, 4)
	return e


func _boton(t: String, tipo: String, tam: Vector2) -> Button:
	var b := Button.new()
	b.text = t
	b.size = tam
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.add_theme_font_size_override("font_size", 28)
	b.add_theme_font_override("font", _negrita)
	var fondo: Color = {"dorado": Color(1.0, 0.72, 0.2), "azul": Color(0.24, 0.47, 0.86)}.get(tipo, Color(0.2, 0.18, 0.32))
	if escenario != null:
		fondo = Color("f5bf63") if tipo == "dorado" else Color("16324a")
		b.add_theme_font_size_override("font_size", 26)
	var letra := Color(0.24, 0.12, 0.04) if tipo == "dorado" else (Color.WHITE if tipo == "azul" else CREMA)
	b.add_theme_stylebox_override("normal", _estilo_boton(fondo, 0))
	b.add_theme_stylebox_override("hover", _estilo_boton(fondo.lightened(0.12), 0))
	b.add_theme_stylebox_override("pressed", _estilo_boton(fondo.darkened(0.08), 1))
	b.add_theme_stylebox_override("disabled", _estilo_boton(fondo.darkened(0.45), 1))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for s in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(s, letra)
	b.add_theme_color_override("font_disabled_color", Color(1.0, 0.93, 0.78, 0.72))
	b.resized.connect(func() -> void: b.pivot_offset = b.size / 2.0)
	var escalar := func(s: float) -> void:
		b.create_tween().tween_property(b, "scale", Vector2.ONE * s, 0.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	b.button_down.connect(func() -> void: escalar.call(0.96))
	b.button_up.connect(func() -> void: escalar.call(1.0))
	return b


# ------------------------------------------------------------------ lo que se toca

## Una opción: la cola del gato con sus colores (o la cara, si no tiene pelo), un par de ojos, su nariz con su pata, o fotos suyas. Abajo, el nombre.
class Muestra extends Button:
	var clase := ""
	var nombre := ""
	var a := []
	var b := []
	var rosado := []
	var anillos := false
	var fotos: Array[Texture2D] = []
	var elegida := false
	var en_entrada := false
	var fuente: Font

	func _ready() -> void:
		focus_mode = Control.FOCUS_NONE
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		for s in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
			add_theme_stylebox_override(s, StyleBoxEmpty.new())
		mouse_entered.connect(queue_redraw)
		mouse_exited.connect(queue_redraw)
		button_down.connect(queue_redraw)
		button_up.connect(queue_redraw)

	func _draw() -> void:
		var caja := StyleBoxFlat.new()
		caja.set_corner_radius_all(18)
		caja.bg_color = Color(0.24, 0.20, 0.36, 0.95) if elegida else (Color(0.18, 0.15, 0.28, 0.92) if is_hovered() else Color(0.11, 0.09, 0.19, 0.88))
		if en_entrada:
			caja.set_corner_radius_all(12)
			caja.bg_color = Color("284358") if elegida or is_hovered() else Color("0e2335db")
		caja.border_color = DORADO if elegida else Color(1, 1, 1, 0.18 if en_entrada else 0.13)
		caja.set_border_width_all(4 if elegida else 2)
		if elegida:
			caja.shadow_color = Color(DORADO, 0.28)
			caja.shadow_size = 9
		draw_style_box(caja, Rect2(Vector2.ZERO, size))
		var baja := 2.0 if get_draw_mode() == DRAW_PRESSED else 0.0
		var alto := size.y - ROTULO
		var c := Vector2(size.x / 2.0, alto / 2.0 + 6.0 + baja)
		match clase:
			"foto":
				var w := (size.x - 8.0) / maxi(1, fotos.size())
				for i in fotos.size():
					draw_texture_rect(fotos[i], Rect2(4 + i * w, 6 + baja, w, alto - 6), false)
					if i > 0:                                       # una rayita entre foto y foto
						draw_line(Vector2(4 + i * w, 8 + baja), Vector2(4 + i * w, alto - 2), caja.bg_color, 5.0)
			"ojos":
				ojos(self, c, minf(size.x * 0.195, 37.0), a)
			"hocico":
				nariz(self, c + Vector2(-size.x * 0.21, 0), minf(size.x * 0.15, alto * 0.30), a)
				huella(self, c + Vector2(size.x * 0.20, 4), minf(size.x * 0.17, alto * 0.34), a)
			"cara":
				cabeza(self, c + Vector2(0, 5), minf(size.x, alto) * 0.42, a, b, rosado, anillos)
			_:
				cola(self, c + Vector2(4, -5), minf(size.x, alto) * 0.40, a, b, anillos)
		var tam := 24
		while tam > 17 and fuente.get_string_size(nombre, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > size.x - 14:
			tam -= 1
		draw_string(fuente, Vector2(4, size.y - 14), nombre, HORIZONTAL_ALIGNMENT_CENTER, size.x - 8, tam, DORADO if elegida else Color(1.0, 0.95, 0.86))

	static func _ovalo(c: Vector2, r: Vector2, giro := 0.0, n := 18) -> PackedVector2Array:
		var p := PackedVector2Array()
		for i in n:
			p.append(c + Vector2(cos(TAU * i / n) * r.x, sin(TAU * i / n) * r.y).rotated(giro))
		return p

	## La pata por debajo: cuatro deditos y la almohadilla grande.
	static func huella(q: CanvasItem, c: Vector2, r: float, t: Array) -> void:
		if t.size() < 3:
			return
		for paso in 2:
			var k := 1.0 if paso == 0 else 0.80
			var col: Color = t[1] if paso == 0 else (t[0] as Color).lerp(t[1], 0.35)
			var sube := Vector2(0, 0 if paso == 0 else -r * 0.045)
			for d in [[-0.70, -0.20, -0.30], [-0.27, -0.66, -0.10], [0.27, -0.66, 0.10], [0.70, -0.20, 0.30]]:
				q.draw_colored_polygon(_ovalo(c + Vector2(d[0], d[1]) * r + sube, Vector2(0.215, 0.30) * r * k, d[2]), col)
			var p := PackedVector2Array()
			for i in 30:
				var g := TAU * i / 30.0
				var x := cos(g)
				var y := sin(g)
				p.append(c + Vector2(0, 0.40) * r + sube + Vector2(x * (0.60 - 0.16 * maxf(0.0, -y)), y * 0.42 - 0.07 * cos(3.0 * g + PI) * maxf(0.0, y)) * r * k)
			q.draw_colored_polygon(p, col)

	## La nariz, de frente: un triángulo redondeado con sus dos hoyitos y el surco que baja a la boca.
	static func nariz(q: CanvasItem, c: Vector2, r: float, t: Array) -> void:
		if t.size() < 3:
			return
		q.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.07, 0.35) * r, c + Vector2(0.07, 0.35) * r, c + Vector2(0.05, 1.0) * r, c + Vector2(-0.05, 1.0) * r]), t[2])
		q.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.98, -0.42) * r, c + Vector2(-0.62, -0.68) * r, c + Vector2(0.62, -0.68) * r, c + Vector2(0.98, -0.42) * r, c + Vector2(0.86, -0.08) * r, c + Vector2(0.20, 0.52) * r, c + Vector2(-0.20, 0.52) * r, c + Vector2(-0.86, -0.08) * r]), t[1])
		q.draw_colored_polygon(PackedVector2Array([c + Vector2(-0.80, -0.44) * r, c + Vector2(-0.52, -0.60) * r, c + Vector2(0.52, -0.60) * r, c + Vector2(0.80, -0.44) * r, c + Vector2(0.44, -0.18) * r, c + Vector2(-0.44, -0.18) * r]), t[0])
		for lado in [-1, 1]:
			q.draw_colored_polygon(_ovalo(c + Vector2(0.46 * lado, 0.02) * r, Vector2(0.20, 0.10) * r, 0.62 * lado, 12), (t[2] as Color).darkened(0.35))

	## La cabeza del Esfinge en chiquito: la piel, lo rosado de las orejas y la nariz, y la tinta en la frente y alrededor de los ojos (marcada: más gruesa, para elegir su color).
	static func cabeza(q: CanvasItem, c: Vector2, r: float, piel: Array, tinta: Array, rosa: Array, marcada: bool) -> void:
		if piel.size() < 3 or tinta.size() < 3 or rosa.size() < 3:
			return
		var pone := func(p: Array, col: Color) -> void:
			q.draw_colored_polygon(PackedVector2Array(p.map(func(v: Vector2) -> Vector2: return c + v * r)), col)
		for l in [-1.0, 1.0]:
			pone.call([Vector2(1.04 * l, -1.08), Vector2(0.16 * l, -0.60), Vector2(0.76 * l, 0.02)], piel[2] if l > 0 else piel[1])
			pone.call([Vector2(0.94 * l, -0.90), Vector2(0.36 * l, -0.54), Vector2(0.70 * l, -0.12)], rosa[1] if l < 0 else (rosa[1] as Color).darkened(0.12))
		pone.call([Vector2(-0.46, -0.64), Vector2(0.46, -0.64), Vector2(0.78, -0.16), Vector2(0.64, 0.38), Vector2(0.28, 0.86), Vector2(-0.28, 0.86), Vector2(-0.64, 0.38), Vector2(-0.78, -0.16)], piel[1])
		pone.call([Vector2(-0.46, -0.64), Vector2(0.10, -0.64), Vector2(0.02, 0.10), Vector2(-0.60, 0.06), Vector2(-0.78, -0.16)], piel[0])
		pone.call([Vector2(0.46, -0.64), Vector2(0.78, -0.16), Vector2(0.64, 0.38), Vector2(0.28, 0.86), Vector2(0.34, 0.30)], piel[2])
		var g := 1.35 if marcada else 1.0
		pone.call([Vector2(0, -0.60), Vector2(0.10 * g, -0.34), Vector2(0, -0.10), Vector2(-0.10 * g, -0.34)], tinta[0])
		for l in [-1.0, 1.0]:
			pone.call([Vector2(0.20 * l, -0.58), Vector2((0.20 + 0.15 * g) * l, -0.50), Vector2(0.22 * l, -0.24), Vector2((0.27 - 0.09 * g) * l, -0.36)], tinta[1])
			pone.call([Vector2(0.10 * l, 0.06), Vector2(0.34 * l, -0.16), Vector2(0.62 * l, -0.12), Vector2(0.78 * l, -0.22 - 0.05 * g), Vector2(0.66 * l, 0.06), Vector2(0.40 * l, 0.16 + 0.03 * g)], tinta[1])
			pone.call([Vector2(0.18 * l, 0.03), Vector2(0.36 * l, -0.09), Vector2(0.58 * l, -0.06), Vector2(0.42 * l, 0.08)], Color(1.0, 0.97, 0.88))
			q.draw_circle(c + Vector2(0.38 * l, -0.01) * r, 0.070 * r, Color(0.06, 0.04, 0.06))
			pone.call([Vector2(0.62 * l, 0.22), Vector2(0.30 * l, 0.34), Vector2(0.60 * l, 0.22 + 0.10 * g)], tinta[1])
			pone.call([Vector2(0.54 * l, 0.44), Vector2(0.26 * l, 0.48), Vector2(0.48 * l, 0.44 + 0.10 * g)], tinta[1])
		pone.call([Vector2(-0.13, 0.30), Vector2(0.13, 0.30), Vector2(0, 0.46)], rosa[1])

	## La cola del gato en chiquito, hecha de mechones que se tapan como las tejas: del color del pelaje, con la punta y (si anillos) los anillos del color de las rayas.
	static func cola(q: CanvasItem, c: Vector2, r: float, pelo: Array, raya: Array, anillos: bool) -> void:
		if pelo.size() < 3 or raya.size() < 3:
			return
		if _forma.is_empty():
			_forma = _armar_cola()
		var tabla := PackedColorArray()                   # los colores de cada vértice salen de aquí: [zona * 7 + tono]
		for zona in 3:                                    # 0 pelaje, 1 anillo, 2 punta
			var t: Array = pelo if zona == 0 or (zona == 1 and not anillos) else raya
			for osc in 3:
				tabla.append((t[0] as Color).lerp(t[1], 0.25 + 0.15 * osc))
				tabla.append((t[1] as Color).lerp(t[2], 0.45 + 0.15 * osc))
			tabla.append((t[1] as Color).lerp(t[2], 0.6))
		var cual: PackedInt32Array = _forma[1]
		var colores := PackedColorArray()
		colores.resize(cual.size())
		for i in cual.size():
			colores[i] = tabla[cual[i]]
		var puntos: PackedVector2Array = Transform2D(0.0, Vector2(r, r), 0.0, c) * (_forma[0] as PackedVector2Array)
		RenderingServer.canvas_item_add_triangle_array(q.get_canvas_item(), PackedInt32Array(range(cual.size())), puntos, colores)

	static var _forma := []                               # [puntos, qué color de la tabla lleva cada uno]

	static func _armar_cola() -> Array:
		var puntos := PackedVector2Array()
		var cual := PackedInt32Array()
		var pone := func(p: Array, color: int) -> void:
			for v in p:
				puntos.append(v)
				cual.append(color)
		var n := 13
		var corte := func(t: float) -> Array:             # [centro, hacia dónde va, de través, medio ancho]
			var u := 1.0 - t
			var p0 := Vector2(-1.02, 0.10)
			var p1 := Vector2(-0.45, 1.10)
			var p2 := Vector2(0.72, 0.92)
			var p3 := Vector2(0.50, -0.98)
			var v := (3.0 * u * u * (p1 - p0) + 6.0 * u * t * (p2 - p1) + 3.0 * t * t * (p3 - p2)).normalized()
			var an := 0.17 + 0.27 * pow(sin(PI * clampf((t + 0.10) / 1.06, 0.0, 1.0)), 0.8)
			if t > 0.80:
				an *= 1.0 - (t - 0.80) / 0.20 * 0.72
			return [u * u * u * p0 + 3.0 * u * u * t * p1 + 3.0 * u * t * t * p2 + t * t * t * p3, v, Vector2(v.y, -v.x), an]
		for i in range(n, -1, -1):
			var k0: Array = corte.call(i / float(n) * 0.90)
			var p: Vector2 = k0[0]
			var v: Vector2 = k0[1]
			var q: Vector2 = k0[2]
			var an: float = k0[3]
			var zona := 2 if i >= n - 2 else (1 if i % 4 in [1, 2] else 0)
			if i < n:                                     # el cuerpo de la cola, debajo de los mechones
				var k1: Array = corte.call((i + 1) / float(n) * 0.90)
				var a: Vector2 = p + q * an * 0.8
				var b: Vector2 = p - q * an * 0.8
				var c: Vector2 = k1[0] - k1[2] * k1[3] * 0.8
				var d: Vector2 = k1[0] + k1[2] * k1[3] * 0.8
				pone.call([a, b, c, a, c, d], zona * 7 + 6)
			var m := 5 if an > 0.33 else (4 if an > 0.24 else 3)
			var l := 0.40 if i < n else 0.46
			var orden := range(m)
			orden.sort_custom(func(x: int, y: int) -> bool: return absf(x - (m - 1) / 2.0) > absf(y - (m - 1) / 2.0))
			for k: int in orden:                          # de los bordes hacia el medio
				var s := (k - (m - 1) / 2.0) / ((m - 1) / 2.0)
				var o: Vector2 = p + q * s * an * 0.80
				var dd := (v + q * s * (0.42 if i < n - 1 else 0.10)).normalized()
				var qq := Vector2(dd.y, -dd.x)
				var w := an * 1.15 / (m - 1)
				var raiz := o - dd * l * 0.42
				var punta := o + dd * l * 0.72
				var osc := (i * 5 + k * 3) % 3
				var luz := qq.dot(Vector2(-0.6, -0.8)) > 0.0      # la luz viene de arriba a la izquierda
				pone.call([raiz, o - qq * w - dd * 0.02, punta], zona * 7 + osc * 2 + (1 if luz else 0))
				pone.call([raiz, punta, o + qq * w - dd * 0.02], zona * 7 + osc * 2 + (0 if luz else 1))
		return [puntos, cual]

	## Los dos ojos del gato, cada uno con sus tres tonos (en los de dos colores, el que se ve a la derecha es el de su izquierda).
	## surtidos: uno con la pupila en raya y el otro con la pupila redonda (la pestaña del modelo de los ojos). En los perros, redonda siempre; surtidos: uno de color y el otro de botón.
	static var de_perro := false
	static func ojos(q: CanvasItem, c: Vector2, r: float, t: Array, surtidos := false) -> void:
		if t.size() < 6:
			return
		for lado in [-1, 1]:
			var de := 3 if lado < 0 else 0
			var o := c + Vector2(lado * r * 1.16, 0)
			var alm := func(k: float, baja: float) -> PackedVector2Array:
				var p := PackedVector2Array()
				for i in 22:
					var x := cos(TAU * i / 22.0)
					var y := sin(TAU * i / 22.0)
					p.append(o + Vector2(x * r * k, (y * absf(y) * 0.25 + y * 0.62) * r * k * (1.0 if y > 0 else 0.86) - lado * x * r * 0.16 * k + baja * r))
				return p
			q.draw_colored_polygon(alm.call(1.16, 0.0), Color(0.07, 0.05, 0.06))
			q.draw_colored_polygon(alm.call(1.0, 0.0), t[de + 2])
			q.draw_colored_polygon(alm.call(0.80, 0.07), t[de + 1])
			q.draw_colored_polygon(alm.call(0.52, 0.20), t[de])
			if de_perro:
				q.draw_circle(o, r * (0.86 if surtidos and lado > 0 else 0.52), Color(0.06, 0.04, 0.05))
				q.draw_circle(o + Vector2(0.20, -0.26) * r, r * (0.24 if surtidos and lado > 0 else 0.17), Color.WHITE)
				continue
			if surtidos and lado > 0:
				q.draw_circle(o + Vector2(0, -0.02) * r, r * 0.50, Color(0.06, 0.04, 0.05))
				q.draw_circle(o + Vector2(0.18, -0.22) * r, r * 0.17, Color.WHITE)
				continue
			q.draw_colored_polygon(PackedVector2Array([o + Vector2(0, -0.66) * r, o + Vector2(0.17, -0.1) * r, o + Vector2(0.13, 0.3) * r, o + Vector2(0, 0.64) * r, o + Vector2(-0.13, 0.3) * r, o + Vector2(-0.17, -0.1) * r]), Color(0.06, 0.04, 0.05))
			q.draw_circle(o + Vector2(0.26, -0.30) * r, r * 0.13, Color.WHITE)


## Una pestaña: su nombre y, en chiquito, lo que lleva elegido.
class Pestana extends Button:
	var rasgo := ""
	var pelo := []
	var raya := []
	var ojo := []
	var nariz := []
	var claro := []
	var de_piel := false
	var activa := false

	func vestir(casa: Control) -> void:
		var fondo := Color(1.0, 0.72, 0.2) if activa else Color(0.2, 0.18, 0.32)
		if casa.escenario != null:
			fondo = Color("f5bf63") if activa else Color("16324a")
			add_theme_font_size_override("font_size",25)
		var texto := Color(0.24, 0.12, 0.04) if activa else Color(1.0, 0.95, 0.86)
		for s in [["normal", fondo], ["hover", fondo.lightened(0.10)], ["pressed", fondo.darkened(0.06)], ["hover_pressed", fondo]]:
			var e: StyleBoxFlat = casa._estilo_boton(s[1], 0)
			e.content_margin_right = 16
			add_theme_stylebox_override(s[0], e)
		add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		for s in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
			add_theme_color_override(s, texto)
		queue_redraw()

	func _draw() -> void:
		var c := Vector2(38, size.y / 2.0 - 4)
		var tinta := Color(0.24, 0.12, 0.04) if activa else DORADO
		match rasgo:
			"ojo":
				Muestra.ojos(self, c + Vector2(4, 0), 15.0, ojo)
			"mirada":                                     # uno de cada modelo
				Muestra.ojos(self, c + Vector2(4, 0), 15.0, ojo, true)
			"dibujo":                                     # tres rayas en punta
				for i in 3:
					var y := c.y - 14 + i * 14
					draw_colored_polygon(PackedVector2Array([Vector2(c.x - 19, y - 4), Vector2(c.x + 2, y - 6), Vector2(c.x + 21, y + 1), Vector2(c.x + 1, y + 3), Vector2(c.x - 19, y + 5)]), tinta)
			"claro":                                      # la pata, con su guante y los deditos marcados
				if claro.size() == 3 and pelo.size() == 3:
					draw_colored_polygon(PackedVector2Array([c + Vector2(-11, -21), c + Vector2(11, -21), c + Vector2(13, 0), c + Vector2(-13, 0)]), pelo[1])
					draw_colored_polygon(PackedVector2Array([c + Vector2(-13, -3), c + Vector2(-8, -9), c + Vector2(-4, -3), c + Vector2(1, -10), c + Vector2(5, -3), c + Vector2(9, -8), c + Vector2(13, -3), c + Vector2(20, 8), c + Vector2(19, 17), c + Vector2(12, 21), c + Vector2(-12, 21), c + Vector2(-19, 17), c + Vector2(-20, 8)]), claro[0])
					for x in [-8.0, 0.0, 8.0]:
						draw_line(c + Vector2(x, 11), c + Vector2(x * 1.08, 21), (claro[2] as Color).darkened(0.35), 2.5)
			"nariz":
				Muestra.nariz(self, c + Vector2(0, 0), 19.0, nariz)
			"marca":                                      # tres garras
				for i in 3:
					var o := c + Vector2(-13 + i * 13, 0)
					draw_colored_polygon(PackedVector2Array([o + Vector2(7, -19), o + Vector2(5, -2), o + Vector2(-7, 19), o + Vector2(-1, -1)]), Color(0.66, 0.16, 0.20) if activa else Color(0.95, 0.48, 0.50))
			"melena":                                     # una trencita, con un cabo del color de las rayas
				if pelo.size() == 3 and raya.size() == 3:
					draw_colored_polygon(PackedVector2Array([c + Vector2(-4, 12), c + Vector2(4, 12), c + Vector2(9, 21), c + Vector2(3, 19), c + Vector2(0, 23), c + Vector2(-3, 19), c + Vector2(-9, 21)]), pelo[1])
					for i in 6:
						var lado := 1.0 if i % 2 else -1.0
						draw_colored_polygon(Muestra._ovalo(c + Vector2(lado * 4.6, -18 + i * 5.4), Vector2(9.2, 5.0), -0.70 * lado, 12), raya[1] if i % 3 == 1 else pelo[0 if i % 2 else 1])
					draw_rect(Rect2(c + Vector2(-5.5, 9), Vector2(11, 5)), raya[1])
			_ when de_piel:
				Muestra.cabeza(self, c + Vector2(0, 3), 21.0, pelo, raya, nariz, rasgo == "raya")
			_:
				Muestra.cola(self, c, 27.0, pelo, raya, rasgo == "raya")
