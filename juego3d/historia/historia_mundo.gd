extends Node3D
## La historia en el mundo: el sabio del bando (con su atril y el libro abierto) y el capitán en la
## capital, la llegada después del libro de la intro y la cadena de misiones del capítulo 1
## (juego/datos/historia.json, "misiones"). El progreso se guarda por personaje (estado_historia.gd).
## Desde la versión 2 la cadena es también el tutorial: moverse, pelear, cazar, juntar materiales, forjar, equipar,
## refinar, atributos, habilidades, pociones, mercado, monturas y mapa. Las misiones con "meta" se cumplen solas
## cuando el jugador hace lo que piden (se revisa unas veces por segundo); las otras, hablando.
## Las últimas (18 a 22) son la quest para elegir clase, «El arma que te elige»: desde el nivel 10, el maestro de la plaza presta un arma de cada una
## de las 3 clases de tu raza (elegir_clase.gd, Red.clase) y el capitán toma el juramento, una sola vez y para siempre.
## Hablar: PC tecla T (o clic sobre el aviso); celular, el botón «Hablar».

const E := preload("res://juego3d/historia/estado_historia.gd")
const HUD := preload("res://juego/hud/hud.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
const Bases := preload("res://juego3d/red/bases.gd")
const Dialogo := preload("res://juego3d/historia/dialogo_historia.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Kit := preload("res://juego3d/habilidades/kit.gd")
const ElegirClase := preload("res://juego3d/historia/elegir_clase.gd")
const Clases := preload("res://juego3d/progresion/clases.gd")
const F_TITULO := "res://juego/fuentes/Cardo-Bold.ttf"
const F_TEXTO := "res://juego/fuentes/CrimsonText-SemiBold.ttf"
const DIR := "res://juego3d/historia/laminas/"
const DISTANCIA_HABLAR := 3.0
## "con" de las misiones que llevan a un oficio de la plaza -> índice en capital.gd OFICIOS (y en capital.vecinos).
const OFICIO := {"forja": 0, "mercado": 1, "monturas": 2, "habilidades": 3, "maestro": 3}
## Las que ya no hacen falta si el personaje juró su clase (jugó la quest en otro equipo: el avance de la historia queda en cada uno).
const DE_ELEGIR := ["llamado", "prestadas", "cazar_prestada", "juramento"]
const CERCA_MUNECO := 11.0
const REVISAR_CADA := 0.3

## Lugares en la plaza (coordenadas locales de la capital: centro de la plaza = 0,0; +z hacia el sur).
## sabio, atril, punto del jugador en la llegada, capitán (al lado del muñeco de práctica).
const LUGARES := {
	"gatos": {"sabio": Vector2(0, -6.6), "atril": Vector2(0, -5.55), "llegada": Vector2(0, -3.9), "capitan": Vector2(2.4, 8.6)},
	# Bastión del Alba tiene la Torre del Alba en el centro (radio 9, con su sólido): el sabio y el capitán van
	# en el anillo de la plaza, fuera de la torre
	"perros": {"sabio": Vector2(0, -15.6), "atril": Vector2(0, -14.55), "llegada": Vector2(0, -12.9), "capitan": Vector2(21.0, 16.0)},
}

var juego: Node          # principal3d (jugador, camara, hud, muneco, mundo)
var _celular := false
var _bando := "gatos"
var _datos := {}
var _misiones: Array = []
var _capital: Node3D
var _listo := false
var _npcs := {}          # "sabio" / "capitan" -> {raiz, modelo, aviso, nombre, titulo, base_y}
var _dialogo: Dialogo
var _escena := false     # hay una escena (llegada o diálogo): el jugador no se mueve
var _cam: Camera3D
var _cam_desde := Transform3D()
var _cam_hasta := Transform3D()
var _cam_t := 1.0
var _cam_dur := 1.0
var _ui: CanvasLayer
var _campo: Control
var _seguimiento: PanelContainer
var _seg_titulo: Label
var _seg_objetivo: Label
var _seg_pista: Label
var _p := -1               # paso actual (se lee una vez del archivo y se lleva aquí)
var _revisar := 0.0
var _avisos_oficio := {}   # índice del oficio -> Label3D "!" sobre el vecino de la plaza
var _boton: Button
var _cartel: PanelContainer
var _cartel_titulo: Label
var _cartel_texto: Label
var _negro: ColorRect
var _cerca := ""
var _elegir: ElegirClase
var _estreno := -9.0        # cuándo cambió de clase: un proyectil o un veneno de la anterior que llega tarde no cuenta para la nueva
var _abrir_en := -1.0      # terminó de probar una clase: en estos segundos se abre sola la pantalla para la siguiente
var _ocultos: Array = []   # otras capas de interfaz escondidas durante una escena
var _t := 0.0


func _ready() -> void:
	_celular = HUD.tactil()
	_datos = E.datos()
	_misiones = _datos.get("misiones", [])
	_bando = E.bando()
	_dialogo = Dialogo.new()
	_dialogo.celular = _celular
	add_child(_dialogo)
	_elegir = ElegirClase.new()
	_elegir.celular = _celular
	add_child(_elegir)
	if juego != null and juego.get("lanzador") != null:
		juego.lanzador.lanzada.connect(func(_id: String, _d: Dictionary) -> void: _al_probar(1))
	_cam = Camera3D.new()
	_cam.fov = 50
	add_child(_cam)
	_armar_ui()
	if juego != null and juego.get("muneco") != null:
		juego.muneco.derribado.connect(_al_derribar_muneco)
		juego.muneco.golpeado.connect(_al_probar.bind(0))
	if juego != null:
		var mons: Node = juego.get_node_or_null("Monstruos")
		if mons != null and mons.has_signal("derrota"):
			mons.derrota.connect(_al_derrotar_monstruo)
			if is_instance_valid(_campo):
				mons.derrota.connect(_anunciar_derrota.bind(mons))
	if E.recien_leido:
		_negro.color.a = 1.0


func _paso() -> int:
	if _p < 0:
		_p = E.paso()
	return _p


## Con quién o adónde lleva la misión ahora: la de probar las armas parte con el maestro y sigue en el muñeco.
func _con(m: Dictionary) -> String:
	var con := str(m.get("con", ""))
	if m.is_empty() or Red.progreso == null:
		return con
	if Red.progreso.nivel < int(m.get("nivel", 1)):
		return ""
	match str(m.get("meta", {}).get("tipo", "")):
		"probar":
			return "muneco" if Red.progreso.prestada() and not _probada(_mi_clase()) else con
		"cazar_prestada":
			return "caza" if Red.progreso.prestada() and E.base() == 1 else con
	return con


func _mision() -> Dictionary:
	var p := _paso()
	return _misiones[p] if p < _misiones.size() else {}


# ------------------------------------------------------------------ lugar y personajes

func _buscar_capital() -> void:
	var mundo: Node = juego.mundo
	var c = mundo.get("capital")
	if c is Node3D and is_instance_valid(c) and str(c.get("bando_actual")) == _bando:
		_capital = c
		_armar_personajes()
		_listo = true
		_actualizar()
		if E.recien_leido:
			E.recien_leido = false
			_llegada()


func _global(local: Vector2) -> Vector3:
	return _capital.to_global(Vector3(local.x, 0, local.y))


func _armar_personajes() -> void:
	var b: Dictionary = _datos.get("bandos", {}).get(_bando, {})
	var lug: Dictionary = LUGARES[_bando]
	for quien in ["sabio", "capitan"]:
		var d: Dictionary = b.get(quien, {})
		var raiz := Node3D.new()
		raiz.name = "Historia_" + quien
		_capital.add_child(raiz)
		var pos: Vector2 = lug[quien]
		raiz.position = Vector3(pos.x, 0, pos.y)
		var modelo := Node3D.new()
		raiz.add_child(modelo)
		var vivo = Razas.Vivo.de(Razas.cargar_modelos(str(d.get("raza", "gato_esfinge")), modelo, str(d.get("sexo", "macho")), {}))
		var sobra: float = vivo.sobra() if vivo != null else 0.0
		var nombre := Label3D.new()
		nombre.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		nombre.font = load(F_TITULO)
		nombre.text = "%s\n%s" % [d.get("nombre", ""), d.get("titulo", "")]
		nombre.modulate = Color("ffdf91")
		nombre.outline_modulate = Color(0.12, 0.05, 0.02)
		nombre.font_size = 44
		nombre.outline_size = 12
		nombre.pixel_size = 0.0065
		nombre.position.y = 2.55 + sobra
		nombre.visibility_range_end = 11.0
		raiz.add_child(nombre)
		var aviso := Label3D.new()
		aviso.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		aviso.font = load(F_TITULO)
		aviso.text = "!"
		aviso.font_size = 150
		aviso.outline_size = 26
		aviso.pixel_size = 0.0075
		aviso.modulate = Color("ffc93c")
		aviso.outline_modulate = Color(0.25, 0.08, 0.0)
		aviso.no_depth_test = true
		aviso.position.y = 3.35 + sobra
		raiz.add_child(aviso)
		_npcs[quien] = {"raiz": raiz, "modelo": modelo, "aviso": aviso, "nombre": str(d.get("nombre", "")), "titulo": str(d.get("titulo", ""))}
		if quien == "sabio":
			_baston(modelo)
		else:
			_estandarte(raiz)
	# el atril con el libro abierto, entre el sabio y la plaza
	var atril := _atril()
	_capital.add_child(atril)
	var pa: Vector2 = lug["atril"]
	atril.position = Vector3(pa.x, 0, pa.y)
	# el sabio mira hacia la plaza; el capitán, hacia el muñeco
	(_npcs["sabio"]["raiz"] as Node3D).rotation.y = 0.0
	var celda: Vector2i = Bases.muneco(_bando)
	var m := _capital.to_local(Vector3(celda.x + 0.5, 0, celda.y + 0.5))
	var rc: Node3D = _npcs["capitan"]["raiz"]
	rc.rotation.y = atan2(m.x - rc.position.x, m.z - rc.position.z)


func _mat(color: String, brillo := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(color)
	m.roughness = 0.6
	if brillo > 0.0:
		m.emission_enabled = true
		m.emission = Color(color)
		m.emission_energy_multiplier = brillo
	return m


func _caja(padre: Node3D, tam: Vector3, pos: Vector3, mat: Material, giro := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tam
	mi.mesh = b
	mi.material_override = mat
	mi.position = pos
	mi.rotation_degrees = giro
	padre.add_child(mi)
	return mi


## Bastón del sabio con una esquirla de la Amatista que late.
func _baston(modelo: Node3D) -> void:
	var b := Node3D.new()
	b.name = "Baston"
	b.position = Vector3(0.52, 0, 0.12)
	modelo.get_parent().add_child(b)
	var palo := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.045
	c.bottom_radius = 0.055
	c.height = 2.3
	palo.mesh = c
	palo.material_override = _mat("5a3a22")
	palo.position.y = 1.15
	b.add_child(palo)
	for i in 3:
		var garra := _caja(b, Vector3(0.05, 0.3, 0.05), Vector3(cos(i * TAU / 3.0) * 0.09, 2.35, sin(i * TAU / 3.0) * 0.09), _mat("c9a24a"))
		garra.rotation_degrees = Vector3(sin(i * TAU / 3.0) * 25.0, 0, -cos(i * TAU / 3.0) * 25.0)
	var cr := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.0
	cm.bottom_radius = 0.11
	cm.height = 0.4
	cm.radial_segments = 6
	cr.mesh = cm
	cr.material_override = _mat("8c4dff", 2.2)
	cr.position.y = 2.5
	cr.name = "Cristal"
	b.add_child(cr)
	var luz := OmniLight3D.new()
	luz.light_color = Color("a56bff")
	luz.light_energy = 1.4
	luz.omni_range = 4.0
	luz.position.y = 2.5
	luz.name = "Luz"
	b.add_child(luz)


## Estandarte del bando junto al capitán.
func _estandarte(raiz: Node3D) -> void:
	var tela := "833ea4" if _bando == "gatos" else "bb302d"
	var e := Node3D.new()
	e.position = Vector3(-0.85, 0, -0.35)
	raiz.add_child(e)
	_caja(e, Vector3(0.08, 3.2, 0.08), Vector3(0, 1.6, 0), _mat("4a3020"))
	_caja(e, Vector3(0.9, 0.06, 0.06), Vector3(0.0, 3.05, 0), _mat("c9a24a"))
	_caja(e, Vector3(0.8, 1.2, 0.03), Vector3(0, 2.38, 0.04), _mat(tela))
	_caja(e, Vector3(0.3, 0.3, 0.04), Vector3(0, 2.45, 0.06), _mat("edac48", 0.4), Vector3(0, 0, 45))


func _atril() -> Node3D:
	var a := Node3D.new()
	a.name = "Historia_atril"
	var madera := _mat("4b2c17")
	var oro := _mat("c9a24a")
	_caja(a, Vector3(0.7, 0.08, 0.5), Vector3(0, 0.04, 0), madera)
	_caja(a, Vector3(0.14, 1.0, 0.14), Vector3(0, 0.55, 0), madera)
	_caja(a, Vector3(0.24, 0.06, 0.24), Vector3(0, 1.05, 0), oro)
	var tabla := Node3D.new()
	tabla.position = Vector3(0, 1.14, 0)
	tabla.rotation_degrees = Vector3(28, 0, 0)    # inclinada hacia la plaza (+z)
	a.add_child(tabla)
	_caja(tabla, Vector3(0.82, 0.04, 0.56), Vector3.ZERO, madera)
	_caja(tabla, Vector3(0.84, 0.05, 0.04), Vector3(0, 0.03, 0.28), oro)
	# el libro abierto: lámina a la izquierda y texto a la derecha
	for lado in [-1, 1]:
		var hoja := MeshInstance3D.new()
		var pl := PlaneMesh.new()
		pl.size = Vector2(0.36, 0.5)
		hoja.mesh = pl
		var m := StandardMaterial3D.new()
		m.albedo_texture = load(DIR + ("presente.jpg" if lado == -1 else "papel.jpg"))
		m.roughness = 0.85
		hoja.material_override = m
		hoja.position = Vector3(lado * 0.185, 0.03 + 0.012, 0)
		hoja.rotation_degrees = Vector3(0, 0, -lado * 6)
		tabla.add_child(hoja)
	var vela := OmniLight3D.new()
	vela.light_color = Color("ffb070")
	vela.light_energy = 0.8
	vela.omni_range = 2.5
	vela.position = Vector3(0, 0.5, 0.1)
	tabla.add_child(vela)
	return a


# ------------------------------------------------------------------ interfaz

func _armar_ui() -> void:
	_ui = CanvasLayer.new()
	_ui.layer = 5
	add_child(_ui)
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.add_child(raiz)
	# seguimiento de la misión (derecha, a media altura)
	_seguimiento = PanelContainer.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.06, 0.035, 0.02, 0.74)
	st.border_color = Color("c9984a")
	st.border_width_left = 4
	st.set_corner_radius_all(10)
	st.content_margin_left = 18
	st.content_margin_right = 18
	st.content_margin_top = 10
	st.content_margin_bottom = 12
	_seguimiento.add_theme_stylebox_override("panel", st)
	if _celular:
		# celular: a la izquierda, bajo los avisos y sobre el joystick (a la derecha están los botones)
		_seguimiento.offset_left = 24.0
		_seguimiento.offset_right = 24.0 + 420.0
		_seguimiento.offset_top = 545.0
	else:
		# PC: a la derecha, bajo el minimapa
		_seguimiento.anchor_left = 1.0
		_seguimiento.anchor_right = 1.0
		_seguimiento.offset_left = -350.0
		_seguimiento.offset_right = -20.0
		_seguimiento.offset_top = 470.0
	_seguimiento.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_seguimiento)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	_seguimiento.add_child(v)
	_seg_titulo = Label.new()
	_seg_titulo.add_theme_font_override("font", load(F_TITULO))
	_seg_titulo.add_theme_font_size_override("font_size", 25 if _celular else 21)
	_seg_titulo.add_theme_color_override("font_color", Color("ffcf6a"))
	_seg_titulo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_seg_titulo)
	_seg_objetivo = Label.new()
	_seg_objetivo.add_theme_font_override("font", load(F_TEXTO))
	_seg_objetivo.add_theme_font_size_override("font_size", 26 if _celular else 22)
	_seg_objetivo.add_theme_color_override("font_color", Color("f3e6cc"))
	_seg_objetivo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_seg_objetivo)
	_seg_pista = Label.new()
	_seg_pista.add_theme_font_override("font", load(F_TEXTO))
	_seg_pista.add_theme_font_size_override("font_size", 18 if _celular else 17)
	_seg_pista.add_theme_color_override("font_color", Color("cdb894"))
	_seg_pista.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_seg_pista)
	_seguimiento.visible = false
	if juego != null and juego.get("hud") != null:
		_campo = juego.hud.get("campo")
	if _campo != null:
		st.bg_color = Color("081a2ada")
		st.border_color = Color("f3c47a")
		st.border_width_left = 3
		st.set_corner_radius_all(6)
		st.content_margin_left = 13
		st.content_margin_right = 10
		st.content_margin_bottom = 8
		st.content_margin_top = 7
		for l in [_seg_titulo, _seg_objetivo, _seg_pista]:
			l.remove_theme_font_override("font")
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_seg_titulo.add_theme_font_override("font", preload("res://juego/fuentes/CrimsonText-SemiBold.ttf"))
		_seg_titulo.add_theme_font_size_override("font_size", 27 if _celular else 22)
		_seg_objetivo.add_theme_font_size_override("font_size", 19 if _celular else 15)
		_seg_pista.add_theme_font_size_override("font_size", 17 if _celular else 15)
		_campo.conectar_mision(_seguimiento,_seg_pista)
	# botón / aviso para hablar
	_boton = Button.new()
	_boton.focus_mode = Control.FOCUS_NONE
	_boton.add_theme_font_override("font", load(F_TITULO))
	_boton.add_theme_font_size_override("font_size", 32 if _celular else 22)
	for estado in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color("5e140e") if estado == "normal" else Color("82221a")
		sb.border_color = Color("e8bb70")
		sb.set_border_width_all(3)
		sb.set_corner_radius_all(40 if _celular else 12)
		sb.content_margin_left = 28
		sb.content_margin_right = 28
		sb.shadow_color = Color(0, 0, 0, 0.5)
		sb.shadow_size = 8
		_boton.add_theme_stylebox_override(estado, sb)
	_boton.add_theme_color_override("font_color", Color("ffe6b0"))
	_boton.anchor_left = 0.5
	_boton.anchor_right = 0.5
	_boton.anchor_top = 1.0
	_boton.anchor_bottom = 1.0
	var bw := 380.0 if _celular else 360.0
	var bh := 92.0 if _celular else 56.0
	_boton.offset_left = -bw * 0.5
	_boton.offset_right = bw * 0.5
	_boton.offset_top = -(400.0 if _celular else 370.0)
	_boton.offset_bottom = _boton.offset_top + bh
	_boton.pressed.connect(_hablar)
	_boton.visible = false
	raiz.add_child(_boton)
	# cartel de misión nueva / cumplida (arriba al centro)
	_cartel = PanelContainer.new()
	var sc := StyleBoxFlat.new()
	sc.bg_color = Color(0.05, 0.03, 0.02, 0.82)
	sc.border_color = Color("e0b25a")
	sc.border_width_top = 3
	sc.border_width_bottom = 3
	sc.content_margin_left = 60
	sc.content_margin_right = 60
	sc.content_margin_top = 12
	sc.content_margin_bottom = 14
	_cartel.add_theme_stylebox_override("panel", sc)
	_cartel.anchor_left = 0.5
	_cartel.anchor_right = 0.5
	_cartel.offset_top = 150.0 if _celular else 120.0
	_cartel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_cartel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_cartel)
	var vc := VBoxContainer.new()
	vc.alignment = BoxContainer.ALIGNMENT_CENTER
	_cartel.add_child(vc)
	_cartel_titulo = Label.new()
	_cartel_titulo.add_theme_font_override("font", load(F_TITULO))
	_cartel_titulo.add_theme_font_size_override("font_size", 24 if _celular else 19)
	_cartel_titulo.add_theme_color_override("font_color", Color("e0b25a"))
	_cartel_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vc.add_child(_cartel_titulo)
	_cartel_texto = Label.new()
	_cartel_texto.add_theme_font_override("font", load(F_TITULO))
	_cartel_texto.add_theme_font_size_override("font_size", 42 if _celular else 34)
	_cartel_texto.add_theme_color_override("font_color", Color("fff1d2"))
	_cartel_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vc.add_child(_cartel_texto)
	_cartel.modulate.a = 0.0
	_negro = ColorRect.new()
	_negro.color = Color(0, 0, 0, 0)
	_negro.set_anchors_preset(Control.PRESET_FULL_RECT)
	_negro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_negro)


func _cartelito(arriba: String, texto: String) -> void:
	_cartel_titulo.text = arriba
	_cartel_texto.text = texto
	_cartel.reset_size()
	_cartel.offset_left = -_cartel.size.x * 0.5
	_cartel.offset_right = _cartel.size.x * 0.5
	var t := create_tween()
	t.tween_property(_cartel, "modulate:a", 1.0, 0.4)
	t.tween_interval(3.2)
	t.tween_property(_cartel, "modulate:a", 0.0, 0.8)
	if has_node("/root/Sonido"):
		get_node("/root/Sonido").efecto("ui_confirmar", null, -4.0)


## Seguimiento, avisos (!, ?) sobre los personajes y marcador del mapa según el paso.
func _actualizar() -> void:
	var m := _mision()
	for quien in _npcs:
		var av: Label3D = _npcs[quien]["aviso"]
		av.visible = not m.is_empty() and _con(m) == quien
		av.text = "?" if _paso() > 0 and str(m.get("id", "")).begins_with("volver") else "!"
	_poner_avisos_oficio(m)
	if m.is_empty() or _escena:
		_seguimiento.visible = false
		return
	_seguimiento.visible = E.visto()
	_seg_titulo.text = E.texto(str(m.get("titulo", "")))
	_seg_objetivo.text = _texto_objetivo(m)
	var pista := E.texto(str(m.get("pista_cel" if _celular else "pista_pc", "")))
	var premio := _texto_premio(m.get("premio", {}))
	if premio != "":
		pista = ("Premio: " + premio) if pista == "" else ("%s\nPremio: %s" % [pista, premio])
	_seg_pista.text = pista
	_seg_pista.visible = pista != ""
	if is_instance_valid(_campo): _campo.actualizar_seguimiento()


## "60 de experiencia · 10 de oro · 2 Poción de vida I" (juego/datos/historia.json, "premio").
static func _texto_premio(p) -> String:
	if not p is Dictionary:
		return ""
	var partes: Array = []
	if int(p.get("exp", 0)) > 0:
		partes.append("%d de experiencia" % int(p["exp"]))
	if int(p.get("oro", 0)) > 0:
		partes.append("%d de oro" % int(p["oro"]))
	var cosas: Dictionary = p.get("cosas", {})
	for id in cosas:
		partes.append("%d %s" % [int(cosas[id]), str(Progresion.cosa(str(id)).get("nombre", id))])
	return " · ".join(partes)


## Paga el premio de la misión i (desde 0): en línea lo da el servidor (una sola vez por personaje); sin conexión,
## aquí. Avisa lo que ganó con los avisos de botín del HUD.
func _dar_premio(i: int, m: Dictionary) -> void:
	var p: Dictionary = m.get("premio", {}) if m.get("premio") is Dictionary else {}
	if p.is_empty() or Red.progreso == null:
		return
	var en_linea: bool = Red.premio_mision(i)
	var exp := int(p.get("exp", 0))
	var oro := int(p.get("oro", 0))
	var cosas: Dictionary = p.get("cosas", {})
	if not en_linea:
		if exp > 0:
			Red.progreso.sumar_exp(exp)
		if oro > 0:
			Red.sumar_oro_local(oro)
		for id in cosas:
			Red.progreso.recibir_cosa(str(id), int(cosas[id]))
	var hud: Node = juego.get("hud") if juego != null else null
	if hud == null or not hud.has_method("avisar_botin"):
		return
	var dorado := Color("ffd58e")
	if exp > 0:
		hud.avisar_botin("Premio · +%d de experiencia" % exp, dorado)
	if oro > 0:
		hud.avisar_botin("Premio · +%d de oro" % oro, dorado, load("res://arte/hud/icono_moneda.png"))
	for id in cosas:
		hud.avisar_botin("Premio · %d %s" % [int(cosas[id]), str(Progresion.cosa(str(id)).get("nombre", id))],
			dorado, Progresion.icono(str(id)))


## El objetivo con su avance: "Derrota monstruos  1 / 3", una línea por material, etc.
func _texto_objetivo(m: Dictionary) -> String:
	var meta: Dictionary = m.get("meta", {})
	var obj := E.texto(str(m.get("objetivo", "")))
	var pj: Progresion = Red.progreso
	if pj != null and pj.nivel < int(m.get("nivel", 1)):
		return "◆  %s   %d / %d" % [E.texto(str(m.get("objetivo_falta", obj))), pj.nivel, int(m["nivel"])]
	match str(meta.get("tipo", "")):
		"probar":
			if pj == null or (E.cuenta() == 0 and not pj.prestada()):
				return "◆  " + obj
			var lista := Clases.de_raza(pj.raza)
			var l := "◆  Clases probadas   %d / %d" % [lista.filter(_probada).size(), lista.size()]
			var id := _mi_clase()
			if pj.prestada() and not _probada(id):
				l += "\n◆  %s   golpe%s · habilidad%s" % [Clases.nombre(id), " ✓" if _marcada(id, 0) else "", " ✓" if _marcada(id, 1) else ""]
			return l
		"cazar_prestada":
			if pj == null or E.base() != 1 or not pj.prestada():
				return "◆  " + E.texto(str(m["objetivo_falta"]))
			return "◆  %s   %d / %d" % [obj, mini(E.cuenta(), int(meta["n"])), int(meta["n"])]
		"cazar":
			return "◆  %s   %d / %d" % [obj, mini(E.cuenta(), int(meta.get("n", 1))), int(meta.get("n", 1))]
		"materiales":
			# una línea por material (el objetivo general ya lo dijo el cartel de misión nueva)
			var lineas := []
			var cosas: Dictionary = meta.get("cosas", {})
			for id in cosas:
				var tiene := pj.cuantos(str(id)) if pj != null else 0
				lineas.append("◆  %s   %d / %d" % [str(Progresion.cosa(str(id)).get("nombre", id)), mini(tiene, int(cosas[id])), int(cosas[id])])
			return "\n".join(lineas)
		"atributo":
			if pj != null and pj.puntos_stat <= 0 and pj.puntos_puestos() <= 0 and m.has("objetivo_falta"):
				return "◆  " + E.texto(str(m["objetivo_falta"]))
	return "◆  " + obj


## Todas las piezas que tiene (inventario y puestas).
func _piezas(pj: Progresion) -> Array:
	var r: Array = pj.inventario.duplicate()
	for slot in pj.equipo:
		if str(pj.equipo[slot]) != "":
			r.append(str(pj.equipo[slot]))
	return r


func _pociones(pj: Progresion) -> int:
	var n := 0
	for id in pj.bolsa:
		if str(id).begins_with("pocion_"):
			n += int(pj.bolsa[id])
	return n


## ¿Ya hizo lo que pide la misión? Solo las que tienen "meta" (las otras se cumplen hablando o con el muñeco).
func _cumplida(m: Dictionary) -> bool:
	var meta: Dictionary = m.get("meta", {})
	var pj: Progresion = Red.progreso
	if meta.is_empty() or pj == null:
		return false
	var hud: Node = juego.get("hud") if juego != null else null
	match str(meta.get("tipo", "")):
		"probar":
			return Clases.de_raza(pj.raza).all(_probada)
		"cazar", "cazar_prestada":
			return E.cuenta() >= int(meta.get("n", 1))
		"materiales":
			var cosas: Dictionary = meta.get("cosas", {})
			for id in cosas:
				if pj.cuantos(str(id)) < int(cosas[id]):
					return false
			return true
		"forjar":
			for pieza in _piezas(pj):
				var o := Progresion.objeto(Progresion.base_de(str(pieza)))
				if o.has("receta") and str(o.get("rareza", "normal")) == "normal":
					return true
			return false
		"equipar":
			for slot in pj.equipo:
				if str(pj.equipo[slot]) != "":
					return true
			return false
		"refinar":
			for pieza in _piezas(pj):
				if Progresion.refinado_de(str(pieza)) > 0:
					return true
			return false
		"carta":
			for pieza in _piezas(pj):
				if not Progresion.cartas_de(str(pieza)).is_empty():
					return true
			return false
		"atributo":
			return pj.puntos_puestos() > 0
		"habilidad":
			for a in pj.activas:
				if str(a) != "":
					return true
			return false
		"pocion":
			if E.base() < 0:
				E.poner_base(_pociones(pj))
				return false
			return _pociones(pj) > E.base()
		"pestana":
			return hud != null and is_instance_valid(hud.get("panel_progreso")) \
				and int(hud.panel_progreso.get("_pestana")) == int(meta.get("n", -1))
		"mapa":
			return hud != null and hud.get("mapa_completo") != null
	return false


func _revisar_meta() -> void:
	var m := _mision()
	if m.is_empty() or not E.visto():
		return
	if Red.progreso != null and Red.progreso.jurada and str(m["id"]) in DE_ELEGIR:
		_avanzar()
		return
	if int(m.get("nivel", 0)) > 0 and Red.progreso != null and _seguimiento.visible:
		var ahora := _texto_objetivo(m)
		if ahora != _seg_objetivo.text:                    # subió de nivel: aparece el «!» de quien lo espera
			_actualizar()
			_marcar_objetivo()
	if not m.has("meta"):
		return
	if _cumplida(m):
		_avanzar()
	elif _seguimiento.visible:
		_seg_objetivo.text = _texto_objetivo(m)


func _anunciar_derrota(tipo: String, mons: Node) -> void:
	if not is_instance_valid(_campo) or not is_instance_valid(mons): return
	var datos = mons.get("_datos")
	var nombre := tipo.replace("_"," ").capitalize()
	if datos is Dictionary: nombre = str(datos.get(tipo,{}).get("nombre",nombre))
	juego.hud.chat.sistema("Has derrotado a %s." % nombre)


func _al_derrotar_monstruo(tipo: String) -> void:
	var m := _mision()
	var meta: Dictionary = m.get("meta", {})
	match str(meta.get("tipo", "")):
		"cazar":
			E.poner_cuenta(E.cuenta() + 1)
			_revisar = 0.0
		"cazar_prestada":
			var mons: Node = juego.get_node_or_null("Monstruos")
			var datos = mons.get("_datos") if mons != null else null
			var nv := int(datos.get(tipo, {}).get("nivel", 0)) if datos is Dictionary else 0
			if Red.progreso != null and Red.progreso.prestada() and E.base() == 1 and nv >= int(meta["nivel"]):
				E.poner_cuenta(E.cuenta() + 1)
				_revisar = 0.0


# ------------------------------------------------------------------ la quest de la clase

func _mi_clase() -> String:
	return Clases.actual(Red.progreso.raza, Red.progreso.clase_id)


## Lo que lleva probado cada clase va en la cuenta de la misión: 2 marcas por clase (0 = le pegó al muñeco, 1 = usó una habilidad).
func _marcada(id: String, que: int) -> bool:
	return E.cuenta() & (1 << (Clases.de_raza(Red.progreso.raza).find(id) * 2 + que)) != 0


func _probada(id: String) -> bool:
	return _marcada(id, 0) and _marcada(id, 1)


## Le pegó al muñeco (que = 0) o usó una habilidad cerca de él (que = 1) con el arma prestada.
func _al_probar(que: int) -> void:
	if str(_mision().get("meta", {}).get("tipo", "")) != "probar" or Red.progreso == null or not Red.progreso.prestada():
		return
	var id := _mi_clase()
	if _marcada(id, que) or _t - _estreno < 1.5:
		return
	if que == 1 and juego.jugador.global_position.distance_to(juego.muneco.global_position) > CERCA_MUNECO:
		return
	E.poner_cuenta(E.cuenta() | (1 << (Clases.de_raza(Red.progreso.raza).find(id) * 2 + que)))
	_actualizar()
	if _probada(id) and not Clases.de_raza(Red.progreso.raza).all(_probada):
		_abrir_en = 1.6                     # que alcance a ver el golpe antes de ofrecerle la siguiente


## Abre la pantalla de las 3 clases y hace lo que eligió. Devuelve true si se llevó una prestada (o juró).
func _elegir_clase(modo: String) -> bool:
	var pj: Progresion = Red.progreso
	var j = juego.jugador
	var id: String = await _elegir.elegir(modo, {"raza": j.raza, "sexo": j.sexo, "cara": j.cara, "actual": _mi_clase() if pj.prestada() else "",
			"probadas": Clases.de_raza(pj.raza).filter(_probada) if modo == "probar" and str(_mision().get("id", "")) == "prestadas" else [],
			"motivo": func(c: String) -> String: return pj.motivo_no_jurar(c)})
	if id == "":
		return false
	if modo == "probar" and id == _mi_clase() and pj.prestada():
		return true
	var que := "jurar" if modo == "jurar" else ("devolver" if id == "devolver" else "prestar")
	var no: String = Red.clase(que, id)
	if no != "":
		juego.hud.avisar_botin(no, Color("ff9a8a"))
		return false
	_estreno = _t
	# en línea lo hace el servidor: se espera su respuesta un momento
	var hasta := Time.get_ticks_msec() + 6000
	while not _quedo(que, id) and Time.get_ticks_msec() < hasta:
		await get_tree().process_frame
	if not _quedo(que, id):
		juego.hud.avisar_botin("El servidor no contestó: prueba de nuevo", Color("ff9a8a"))
		return false
	Son.ef("botin_legendario" if que == "jurar" else "cambio_arma", j.global_position + Vector3(0, 1, 0))
	Kit.estallido(get_tree().current_scene, j.global_position + Vector3(0, 1.0, 0), [Color("ffe2a0"), Color("ffc93c"), Color.WHITE],
			60 if que == "jurar" else 26, 3.4, 0.8, 0.1)
	return que != "devolver"


func _quedo(que: String, id: String) -> bool:
	var pj: Progresion = Red.progreso
	match que:
		"prestar": return pj.prestada() and pj.clase_id == id
		"devolver": return not pj.prestada()
	return pj.jurada


## "!" sobre el vecino de la plaza (Forja, Mercado, Monturas, Habilidades) cuando la misión lleva a él.
func _poner_avisos_oficio(m: Dictionary) -> void:
	if not is_instance_valid(_capital):
		return
	var vecinos = _capital.get("vecinos")
	if not vecinos is Array:
		return
	var cual := int(OFICIO.get(_con(m), -1))
	for i in (vecinos as Array).size():
		var v: Node3D = vecinos[i]
		if not is_instance_valid(v):
			continue
		if i == cual and not _avisos_oficio.has(i):
			var av := Label3D.new()
			av.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			av.font = load(F_TITULO)
			av.text = "!"
			av.font_size = 150
			av.outline_size = 26
			av.pixel_size = 0.0075
			av.modulate = Color("ffc93c")
			av.outline_modulate = Color(0.25, 0.08, 0.0)
			av.no_depth_test = true
			av.position.y = 3.2
			v.add_child(av)
			_avisos_oficio[i] = av
		if _avisos_oficio.has(i):
			(_avisos_oficio[i] as Label3D).visible = i == cual and not _escena


func _marcar_objetivo() -> void:
	if juego == null or juego.get("hud") == null:
		return
	var m := _mision()
	var hud: Node = juego.hud
	if m.is_empty():
		hud.poner_marcador(null, false)
		return
	var p := Vector3.ZERO
	var con := _con(m)
	match con:
		"muneco":
			var c: Vector2i = Bases.muneco(_bando)
			hud.poner_marcador(Vector2(c.x, c.y), false)
			return
		"campo", "caza", "recurso", "mercader":
			var lugar = _lugar_cercano(con)
			hud.poner_marcador(lugar, false)
			return
		"":
			hud.poner_marcador(null, false)
			return
		_:
			if OFICIO.has(con) and is_instance_valid(_capital) and _capital.get("vecinos") is Array:
				var vs: Array = _capital.get("vecinos")
				if int(OFICIO[con]) < vs.size():
					p = (vs[int(OFICIO[con])] as Node3D).global_position
			elif _npcs.has(con):
				p = (_npcs[con]["raiz"] as Node3D).global_position
	hud.poner_marcador(Vector2(floorf(p.x), floorf(p.z)), false)


## Celda del lugar más cercano al jugador: "campo" = monstruos de nivel bajo (hasta 3), "caza" = de los que pide la misión, "recurso" = punto de
## recurso de cobre, "mercader" = mercader de pociones. null si no hay.
func _lugar_cercano(con: String):
	var pj := Vector2(juego.jugador.global_position.x, juego.jugador.global_position.z)
	var mejor = null
	var menor := INF
	var lista: Array = []
	if con == "campo" or con == "caza":
		var desde := 1 if con == "campo" else int(_mision().get("meta", {}).get("nivel", 1))
		var hasta := 3 if con == "campo" else Red.progreso.nivel + 2
		var mons: Node = juego.get_node_or_null("Monstruos")
		if mons != null:
			for p in mons.get("_puntos"):
				var d: Dictionary = mons.get("_datos").get(str(p["tipo"]), {})
				if int(d.get("nivel", 99)) <= hasta and int(d.get("nivel", 99)) >= desde and str(d.get("rango", "normal")) == "normal" and not p.has("clima"):
					lista.append(Vector2(float(p["x"]), float(p["z"])))
	else:
		var av: Node = juego.get("aventura")
		if av != null:
			for p in av.datos.get("puestos", []):
				if con == "recurso" and str(p.get("tipo", "")) == "recurso" and str(p.get("item", "")).begins_with("mat_1_"):
					lista.append(Vector2(float(p["x"]), float(p["z"])))
				elif con == "mercader" and str(p.get("tipo", "")) == "mercader":
					lista.append(Vector2(float(p["x"]), float(p["z"])))
	for l in lista:
		var d := pj.distance_to(l)
		if d < menor:
			menor = d
			mejor = Vector2(floorf(l.x), floorf(l.y))
	return mejor


func _avanzar() -> void:
	var antes := _mision()
	_dar_premio(_paso(), antes)
	_p = _paso() + 1
	E.poner_paso(_p)
	var ahora := _mision()
	if antes.has("fin"):
		_cartelito(E.texto(str(antes["fin"][0])), E.texto(str(antes["fin"][1])))
		_marcar_objetivo()
	elif ahora.is_empty():
		if juego != null and juego.get("hud") != null:
			juego.hud.poner_marcador(null, false)
	elif str(ahora.get("titulo", "")) != str(antes.get("titulo", "")):
		_cartelito("NUEVA MISIÓN", E.texto(str(ahora.get("titulo", ""))))
		_marcar_objetivo()
	else:
		_cartelito(E.texto(str(ahora.get("titulo", ""))).to_upper(), E.texto(str(ahora.get("objetivo", ""))))
		_marcar_objetivo()
	_actualizar()


func _al_derribar_muneco() -> void:
	if str(_mision().get("con", "")) == "muneco":
		_avanzar()


# ------------------------------------------------------------------ hablar

func _lineas(dialogo: Array) -> Array:
	var r: Array = []
	for l in dialogo:
		var quien := str(l[0])
		var nom := str(_npcs.get(quien, {}).get("nombre", E.texto("{%s}" % quien)))
		r.append([nom, E.texto(str(l[1]))])
	return r


func _hablar() -> void:
	if _cerca == "" or _escena or _dialogo.abierto():
		return
	var m := _mision()
	var lineas: Array
	var cuenta := false
	var quien := _cerca
	if quien == "maestro":
		await _con_el_maestro(m)
		return
	if not m.is_empty() and _con(m) == _cerca and m.has("dialogo"):
		lineas = _lineas(m["dialogo"])
		cuenta = true
	else:
		var charla: Dictionary = _datos.get("charla", {})
		var cual := "despues" if m.is_empty() else "durante"
		lineas = _lineas([[_cerca, str(charla.get(_cerca, {}).get(cual, "..."))]])
	if cuenta and str(m["id"]) == "juramento":
		await _conversar(quien, lineas, true)
		if await _elegir_clase("jurar"):
			_dialogo.abrir(_lineas(m["despues"]))
			await _dialogo.terminado
			await _salir_escena()
			_avanzar()
		else:
			_salir_escena()
		return
	await _conversar(quien, lineas)
	if cuenta:
		_avanzar()


## El maestro presta las armas: en su misión, y también después, para cambiarla o devolverla mientras no haya jurado.
func _con_el_maestro(m: Dictionary) -> void:
	var le_toca := _con(m) == "maestro"
	var charla := [["maestro", str(_datos.get("charla", {}).get("maestro", {}).get("durante", "..."))]]
	var primera := le_toca and (E.cuenta() == 0 if str(m["id"]) == "prestadas" else E.base() != 1)
	await _conversar("maestro", _lineas(m["dialogo"] if primera else charla), true)
	if await _elegir_clase("probar") and str(m.get("id", "")) == "cazar_prestada" and E.base() != 1:
		E.poner_base(1)
	_salir_escena()
	_marcar_objetivo()


## Conversación con cámara de cine: el personaje mira al que habla, el que habla al personaje. Con `sigue`, la escena queda abierta al terminar.
func _conversar(quien: String, lineas: Array, sigue := false) -> void:
	_entrar_escena()
	var npc: Node3D = _npcs[quien]["raiz"] if _npcs.has(quien) else _capital.vecinos[OFICIO[quien]]
	var j: Node3D = juego.jugador
	juego.jugador.mirar_a(npc.global_position, 999.0)
	_mirar_npc(quien, j.global_position)
	_cam_a(_toma_conversacion(npc.global_position, j.global_position), 0.9)
	_dialogo.abrir(lineas)
	await _dialogo.terminado
	if not sigue:
		_salir_escena()


func _mirar_npc(quien: String, punto: Vector3) -> void:
	if not _npcs.has(quien):
		return            # los vecinos de la plaza ya miran al que se les acerca
	var raiz: Node3D = _npcs[quien]["raiz"]
	var l: Vector3 = (raiz.get_parent() as Node3D).to_local(punto) - raiz.position
	if quien == "sabio":
		return            # el sabio se queda tras su atril
	var t := create_tween()
	t.tween_property(raiz, "rotation:y", atan2(l.x, l.z), 0.4)


func _toma_conversacion(npc: Vector3, jug: Vector3) -> Transform3D:
	var d := (npc - jug)
	d.y = 0
	d = d.normalized()
	var lado := d.cross(Vector3.UP).normalized()
	# por encima del hombro, del lado que da a la plaza (más abierto que el de las casas)
	var centro := _capital.global_position if is_instance_valid(_capital) else jug
	var a := jug - d * 1.7 + lado * 1.35 + Vector3.UP * 1.75
	var b := jug - d * 1.7 - lado * 1.35 + Vector3.UP * 1.75
	var t := Transform3D()
	t.origin = a if a.distance_to(centro) <= b.distance_to(centro) else b
	return t.looking_at(npc.lerp(jug, 0.3) + Vector3.UP * 1.15, Vector3.UP)


func _entrar_escena() -> void:
	_escena = true
	_boton.visible = false
	_seguimiento.visible = false
	var j = juego.jugador
	j.entrada = Vector2.ZERO
	j.velocity = Vector3.ZERO
	j.control_externo = true
	juego.hud.visible = false
	_ocultos.clear()
	for n in juego.find_children("*", "CanvasLayer", true, false):
		var c := n as CanvasLayer
		if c.visible and c != juego.hud and c != _ui and c != _dialogo and c != _elegir:
			c.visible = false
			_ocultos.append(c)
	_cam.global_transform = juego.camara.global_transform
	_cam.fov = juego.camara.fov
	_cam.make_current()


func _salir_escena() -> void:
	var j = juego.jugador
	_cam_a(juego.camara.global_transform, 0.6)
	await get_tree().create_timer(0.6).timeout
	juego.camara.make_current()
	j.control_externo = false
	juego.hud.visible = true
	for c in _ocultos:
		if is_instance_valid(c):
			(c as CanvasLayer).visible = true
	_ocultos.clear()
	_escena = false
	_cerca = ""          # que se vuelva a mirar quién está cerca (si no, el botón «Hablar» queda escondido)
	_actualizar()


func _cam_a(destino: Transform3D, dur: float) -> void:
	_cam_desde = _cam.global_transform
	_cam_hasta = destino
	_cam_t = 0.0
	_cam_dur = dur


## Después del libro: el personaje aparece frente al sabio, que cierra la crónica.
func _llegada() -> void:
	var lug: Dictionary = LUGARES[_bando]
	var j = juego.jugador
	var pos := _global(lug["llegada"])
	pos.y = juego.jugador.global_position.y if absf(juego.jugador.global_position.y - pos.y) < 3.0 else pos.y
	j.colocar(pos)
	var sabio: Node3D = _npcs["sabio"]["raiz"]
	_entrar_escena()
	j.mirar_a(sabio.global_position, 999.0)
	_dialogo.franjas(true)
	# primero el libro sobre el atril, de cerca, como en la intro; después se abre la toma
	var atril := _global(lug["atril"]) + Vector3.UP * 1.2
	var hacia: Vector3 = (j.global_position as Vector3) - atril
	hacia.y = 0
	hacia = hacia.normalized()
	var t0 := Transform3D()
	t0.origin = atril + hacia * 0.7 + Vector3.UP * 0.55
	t0 = t0.looking_at(atril + Vector3.UP * 0.02, Vector3.UP)
	_cam.global_transform = t0
	_cam_desde = t0
	_cam_hasta = t0
	_cam_t = 1.0
	var t := create_tween()
	t.tween_property(_negro, "color:a", 0.0, 1.6)
	await get_tree().create_timer(1.2).timeout
	_cam_a(_toma_conversacion(sabio.global_position, j.global_position), 3.2)
	await get_tree().create_timer(3.0).timeout
	var m := _mision()
	if str(m.get("con", "")) == "sabio" and m.has("dialogo"):
		_dialogo.abrir(_lineas(m["dialogo"]))
		await _dialogo.terminado
		await _salir_escena()
		_avanzar()
	else:
		_dialogo.franjas(false)
		_salir_escena()


## El maestro conversa cuando su misión lleva a él y mientras tengas un arma prestada.
func _maestro_atiende() -> bool:
	if Red.progreso == null or not _capital.get("vecinos") is Array or _capital.vecinos.size() <= OFICIO["maestro"]:
		return false
	return Red.progreso.prestada() or _con(_mision()) == "maestro"


## Terminó de probar una con el muñeco: la pantalla se abre ahí mismo para tomar la siguiente.
func _siguiente_prueba() -> void:
	_entrar_escena()
	await _elegir_clase("probar")
	await _salir_escena()
	_marcar_objetivo()


# ------------------------------------------------------------------ cada cuadro

func _unhandled_input(ev: InputEvent) -> void:
	if _escena or _cerca == "":
		return
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_T:
		get_viewport().set_input_as_handled()
		_hablar()


func _process(delta: float) -> void:
	_t += delta
	if juego == null:
		return
	if not _listo:
		_buscar_capital()
		if E.recien_leido:
			_negro.color.a = 1.0
		return
	if not is_instance_valid(_capital):
		_listo = false
		_npcs.clear()
		_avisos_oficio.clear()
		return
	_revisar -= delta
	if _revisar <= 0.0 and not _escena and not _dialogo.abierto():
		_revisar = REVISAR_CADA
		_revisar_meta()
	# cámara de las escenas
	if _cam_t < 1.0:
		_cam_t = minf(_cam_t + delta / maxf(_cam_dur, 0.01), 1.0)
		var s := smoothstep(0.0, 1.0, _cam_t)
		_cam.global_transform = _cam_desde.interpolate_with(_cam_hasta, s)
	# personajes vivos: respiran, el aviso flota, el cristal late
	for quien in _npcs:
		var n: Dictionary = _npcs[quien]
		var mod: Node3D = n["modelo"]
		mod.scale = Vector3(1.0, 1.0 + sin(_t * 2.1 + (1.0 if quien == "sabio" else 0.0)) * 0.012, 1.0)
		var av: Label3D = n["aviso"]
		av.position.y = 3.35 + sin(_t * 3.0) * 0.1
		av.scale = Vector3.ONE * (1.0 + sin(_t * 6.0) * 0.06)
	for i in _avisos_oficio:
		var ao: Label3D = _avisos_oficio[i]
		if is_instance_valid(ao):
			ao.position.y = 3.2 + sin(_t * 3.0) * 0.1
	var b: Node3D = _npcs["sabio"]["raiz"].get_node_or_null("Baston")
	if b:
		var luz: OmniLight3D = b.get_node("Luz")
		luz.light_energy = 1.1 + sin(_t * 1.6) * 0.5
	if _escena:
		return
	if _abrir_en > 0.0:
		_abrir_en -= delta
		if _abrir_en <= 0.0:
			_siguiente_prueba()
			return
	# ¿cerca de alguien para hablar?
	var j: Node3D = juego.jugador
	var cerca := ""
	var mejor := DISTANCIA_HABLAR
	for quien in _npcs:
		var d := (_npcs[quien]["raiz"] as Node3D).global_position.distance_to(j.global_position)
		if d < mejor:
			mejor = d
			cerca = quien
	if _maestro_atiende() and (_capital.vecinos[OFICIO["maestro"]] as Node3D).global_position.distance_to(j.global_position) < mejor:
		cerca = "maestro"
	if cerca != _cerca:
		_cerca = cerca
		if cerca == "":
			_boton.visible = false
		else:
			var nom := str(_npcs[cerca]["nombre"]) if _npcs.has(cerca) else E.texto("{%s}" % cerca)
			_boton.text = ("Hablar con %s" % nom) if _celular else ("[T]  Hablar con %s" % nom)
			_boton.visible = E.visto()
