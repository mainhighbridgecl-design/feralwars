extends Node3D
## Intro de la historia: la «Crónica de las Bestias», un libro antiguo con láminas en mosaico
## que se abre sobre una mesa a la luz de una vela y pasa sus páginas. El sabio del bando la
## narra (subtítulos abajo). Al terminar, el personaje aparece en la capital frente al sabio
## (historia_mundo.gd) y empiezan las misiones.
## Arte: juego3d/historia/laminas/ (herramientas/libro_mosaicos.py). Textos: juego/datos/historia.json.
## PC: clic, Espacio o → pasa la página; ← o clic derecho vuelve; Esc salta.
## Celular: tocar la mitad derecha pasa la página, la izquierda vuelve; botón «Saltar».

const E := preload("res://juego3d/historia/estado_historia.gd")
const HUD := preload("res://juego/hud/hud.gd")
const SHADER := preload("res://juego3d/historia/pagina_curva.gdshader")
const MUNDO := "res://juego3d/escenas/principal3d.tscn"
const ENTRADA := "res://juego3d/escenas/entrada.tscn"
# Música del libro: "libro" (Chrono Cross), "libro_tactics" (marcha), "libro_epica" (orquesta y coro) o "libro_guerra" (suave, guerra y calma).
const MUSICA_LIBRO := "libro_guerra"
const DIR := "res://juego3d/historia/laminas/"
const F_TITULO := "res://juego/fuentes/Cardo-Bold.ttf"
const F_TEXTO := "res://juego/fuentes/CrimsonText-SemiBold.ttf"
const F_CURSIVA := "res://juego/fuentes/CrimsonText-Italic.ttf"
const F_UI := "res://juego/fuentes/Montserrat.ttf"

const PAG := Vector2i(720, 986)        # textura de cada cara de hoja
const ANCHO := 1.0                      # hoja en metros
const ALTO := 1.37
const GROSOR := 0.0035                  # separación entre hojas apiladas
const BLOQUE := 0.045                   # páginas «de relleno» bajo la historia
const TABLA := 0.02                     # tapas de cuero
const ROMANOS := ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII"]
const NITIDEZ := 1.35                   # las páginas se pintan a 1,35 veces su tamaño para que la letra se lea

## Para fotos y pruebas: muestra la versión de celular aunque sea PC.
static var forzar_celular := false
## Para fotos: no conecta ni cambia de escena al terminar.
static var sin_salida := false

var _celular := false
var _datos := {}
var _paginas: Array = []
var _hojas: Array = []                  # [{nodo, mat, giro}]
var _tapa: Node3D
var _abiertas := 0                      # 0 = cerrado; 1 = tapa abierta; 1 + n = n hojas pasadas
var _girando := false
var _pendiente := 0
var _listo := false
var _terminando := false
var _camara: Camera3D
var _cam_desde := Transform3D()
var _cam_hasta := Transform3D()
var _cam_t := 1.0
var _vela: OmniLight3D
var _llama: MeshInstance3D
var _cristal_luz: OmniLight3D
var _cristales: Array = []
var _tiempo := 0.0

# interfaz
var _ui: CanvasLayer
var _narra: PanelContainer
var _narra_quien: Label
var _narra_texto: Label
var _pista: Label
var _saltar: Button
var _negro: ColorRect
var _aviso: Label
var _caja_error: VBoxContainer
var _flechas: Array = []
var _f := {}
var _textos: Array = []


func _ready() -> void:
	_celular = forzar_celular or HUD.tactil()
	_datos = E.datos()
	_paginas = _datos.get("libro", {}).get("paginas", [])
	for k in ["titulo", "texto", "cursiva", "ui"]:
		_f[k] = load({"titulo": F_TITULO, "texto": F_TEXTO, "cursiva": F_CURSIVA, "ui": F_UI}[k])
	_armar_ambiente()
	_armar_mesa()
	_armar_libro()
	_armar_vela()
	_armar_cristal()
	_armar_polvo()
	_armar_camara()
	_armar_ui()
	await _pintar_todo()
	_listo = true
	_narrar("", "")
	var t := create_tween()
	t.tween_property(_negro, "color:a", 0.0, 1.4)
	if has_node("/root/Sonido"):
		get_node("/root/Sonido").musica(MUSICA_LIBRO)


# ------------------------------------------------------------------ escena

func _armar_ambiente() -> void:
	var we := WorldEnvironment.new()
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color("070403")
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color("4a3427")
	en.ambient_light_energy = 0.55
	en.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	en.tonemap_exposure = 1.05
	en.glow_enabled = true
	en.glow_intensity = 0.7
	en.glow_bloom = 0.04
	en.glow_hdr_threshold = 0.95
	en.adjustment_enabled = true
	en.adjustment_contrast = 1.06
	en.adjustment_saturation = 1.05
	we.environment = en
	add_child(we)
	# luz de luna fría desde la ventana (atrás a la derecha)
	var luna := DirectionalLight3D.new()
	luna.light_color = Color("7d8fc4")
	luna.light_energy = 0.32
	luna.rotation_degrees = Vector3(-58, 28, 0)
	add_child(luna)
	# luz suave que llena las páginas desde el lado del lector
	var llena := OmniLight3D.new()
	llena.position = Vector3(0.2, 2.2, 2.0)
	llena.light_color = Color("ffe2b8")
	llena.light_energy = 0.55
	llena.omni_range = 5.0
	add_child(llena)


func _armar_mesa() -> void:
	var img := Image.create(512, 512, false, Image.FORMAT_RGB8)
	var ruido := FastNoiseLite.new()
	ruido.seed = 31
	ruido.frequency = 0.012
	for y in 512:
		for x in 512:
			var n := ruido.get_noise_2d(x * 0.18, y * 2.2)
			var veta := 0.5 + 0.5 * sin(x * 0.045 + n * 9.0)
			var c := Color("1d0f07").lerp(Color("3c2211"), veta * 0.55 + n * 0.3)
			if (y + int(n * 40.0)) % 128 < 2:
				c = c.darkened(0.45)      # junta entre tablas
			img.set_pixel(x, y, c)
	img.generate_mipmaps()
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.uv1_scale = Vector3(1.6, 1.2, 1.0)
	m.roughness = 0.7
	var mesa := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(7.0, 0.12, 4.4)
	mesa.mesh = b
	mesa.material_override = m
	mesa.position = Vector3(0, -0.06, -0.3)
	add_child(mesa)


func _cuero(color: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.55
	m.metallic_specular = 0.35
	return m


func _caja(tam: Vector3, pos: Vector3, mat: Material, padre: Node3D = self) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = tam
	mi.mesh = b
	mi.material_override = mat
	mi.position = pos
	padre.add_child(mi)
	return mi


func _armar_libro() -> void:
	var cuero := _cuero(Color("3b1611"))
	var w := ANCHO + 0.035
	var h := ALTO + 0.07
	# contratapa (bajo la mitad derecha) y lomo
	_caja(Vector3(w, TABLA, h), Vector3(w * 0.5, TABLA * 0.5, 0), cuero)
	var lomo := MeshInstance3D.new()
	var cil := CylinderMesh.new()
	cil.top_radius = 0.034
	cil.bottom_radius = 0.034
	cil.height = h
	lomo.mesh = cil
	lomo.material_override = cuero
	lomo.rotation_degrees = Vector3(90, 0, 0)
	lomo.position = Vector3(0, 0.024, 0)
	add_child(lomo)
	# bloque de páginas: cantos con rayas finas
	var rayas := Image.create(8, 64, false, Image.FORMAT_RGB8)
	for y in 64:
		var c := Color("e9dcbc") if y % 8 < 6 else Color("b49b72")
		for x in 8:
			rayas.set_pixel(x, y, c)
	var mp := StandardMaterial3D.new()
	mp.albedo_texture = ImageTexture.create_from_image(rayas)
	mp.uv1_triplanar = true
	mp.uv1_scale = Vector3(1, 40, 40)
	mp.roughness = 0.9
	_caja(Vector3(ANCHO - 0.012, BLOQUE, ALTO - 0.012), Vector3(ANCHO * 0.5 - 0.004, TABLA + BLOQUE * 0.5, 0), mp)
	# hojas de la historia
	var n := _paginas.size() + 1
	for j in n:
		var mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(ANCHO, ALTO)
		pm.subdivide_width = 48
		pm.subdivide_depth = 1
		pm.center_offset = Vector3(ANCHO * 0.5, 0, 0)
		mi.mesh = pm
		mi.extra_cull_margin = 2.0
		var mat := ShaderMaterial.new()
		mat.shader = SHADER
		mat.set_shader_parameter("ancho", ANCHO)
		mi.material_override = mat
		add_child(mi)
		_hojas.append({"nodo": mi, "mat": mat, "giro": 0.0})
	# la altura de cada hoja depende de cuántas hay: se pone cuando ya están todas
	for j in n:
		_poner_giro(j, 0.0)
	# tapa: tabla rígida con la portada arriba y la guarda abajo
	_tapa = Node3D.new()
	add_child(_tapa)
	var grosor_tapa := 0.014
	_caja(Vector3(w, grosor_tapa * 0.8, h), Vector3(w * 0.5, 0, 0), cuero, _tapa)
	for lado in [1, -1]:
		var q := MeshInstance3D.new()
		var pl := PlaneMesh.new()
		pl.size = Vector2(w, h)
		q.mesh = pl
		var m := StandardMaterial3D.new()
		m.roughness = 0.5 if lado == 1 else 0.85
		m.metallic_specular = 0.45
		q.material_override = m
		q.position = Vector3(w * 0.5, grosor_tapa * 0.5 * lado, 0)
		if lado == -1:
			q.rotation_degrees = Vector3(0, 0, 180)
		q.name = "Portada" if lado == 1 else "Guarda"
		_tapa.add_child(q)
	_poner_tapa(0.0)


func _y_derecha(j: int) -> float:
	return TABLA + BLOQUE + (_hojas.size() - j) * GROSOR


func _y_izquierda(j: int) -> float:
	return 0.016 + (j + 1) * GROSOR


func _poner_giro(j: int, g: float) -> void:
	var hoja: Dictionary = _hojas[j]
	hoja["giro"] = g
	var mat: ShaderMaterial = hoja["mat"]
	var p := clampf(g / PI, 0.0, 1.0)
	mat.set_shader_parameter("giro", g)
	mat.set_shader_parameter("alto_reposo", lerpf(_y_derecha(j), _y_izquierda(j), p))
	# combada solo al pasar; acostada queda plana
	mat.set_shader_parameter("curva", 0.9)


func _poner_tapa(p: float) -> void:
	var cerrada := _y_derecha(0) + 0.009
	var abierta := 0.009
	_tapa.position = Vector3(0, lerpf(cerrada, abierta, smoothstep(0.0, 1.0, p)) + sin(p * PI) * 0.03, 0)
	_tapa.rotation = Vector3(0, 0, p * PI)


func _armar_vela() -> void:
	var raiz := Node3D.new()
	raiz.position = Vector3(-1.24, 0, -1.02)
	add_child(raiz)
	var bronce := StandardMaterial3D.new()
	bronce.albedo_color = Color("9c6b2c")
	bronce.metallic = 0.85
	bronce.roughness = 0.32
	var plato := MeshInstance3D.new()
	var c1 := CylinderMesh.new()
	c1.top_radius = 0.17
	c1.bottom_radius = 0.19
	c1.height = 0.025
	plato.mesh = c1
	plato.material_override = bronce
	plato.position.y = 0.0125
	raiz.add_child(plato)
	var cera := StandardMaterial3D.new()
	cera.albedo_color = Color("efe2c4")
	cera.roughness = 0.4
	cera.emission_enabled = true
	cera.emission = Color("ffb35c")
	cera.emission_energy_multiplier = 0.18
	var vela := MeshInstance3D.new()
	var c2 := CylinderMesh.new()
	c2.top_radius = 0.052
	c2.bottom_radius = 0.058
	c2.height = 0.42
	vela.mesh = c2
	vela.material_override = cera
	vela.position.y = 0.025 + 0.21
	raiz.add_child(vela)
	_llama = MeshInstance3D.new()
	var esf := SphereMesh.new()
	esf.radius = 0.5
	esf.height = 1.0
	_llama.mesh = esf
	var ml := StandardMaterial3D.new()
	ml.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ml.albedo_color = Color(1.0, 0.62, 0.22)
	ml.emission_enabled = true
	ml.emission = Color(1.0, 0.55, 0.15)
	ml.emission_energy_multiplier = 3.0
	_llama.material_override = ml
	_llama.position.y = 0.48
	_llama.scale = Vector3(0.03, 0.075, 0.03)
	raiz.add_child(_llama)
	_vela = OmniLight3D.new()
	_vela.position = Vector3(0, 0.56, 0)
	_vela.light_color = Color("ffa65a")
	_vela.light_energy = 2.4
	_vela.omni_range = 4.6
	_vela.omni_attenuation = 1.3
	raiz.add_child(_vela)


func _armar_cristal() -> void:
	# una esquirla de la Amatista Caída junto al libro: late con luz morada
	var raiz := Node3D.new()
	raiz.position = Vector3(1.3, 0, -1.0)
	add_child(raiz)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("5a2a9e")
	m.roughness = 0.12
	m.metallic_specular = 0.9
	m.emission_enabled = true
	m.emission = Color(0.42, 0.12, 1.0)
	m.emission_energy_multiplier = 1.2
	var piezas := [[Vector3(0, 0, 0), 0.34, 0.075, Vector3(6, 0, -8)], [Vector3(0.09, 0, 0.05), 0.22, 0.05, Vector3(-10, 30, 24)],
		[Vector3(-0.08, 0, 0.04), 0.18, 0.045, Vector3(14, 70, -22)], [Vector3(0.02, 0, -0.09), 0.15, 0.04, Vector3(-18, 10, 6)]]
	for p in piezas:
		var mi := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.0
		c.bottom_radius = float(p[2])
		c.height = float(p[1])
		c.radial_segments = 6
		c.rings = 1
		mi.mesh = c
		mi.material_override = m
		mi.position = Vector3(p[0]) + Vector3(0, float(p[1]) * 0.42, 0)
		mi.rotation_degrees = Vector3(p[3])
		raiz.add_child(mi)
		_cristales.append(mi)
	_cristal_luz = OmniLight3D.new()
	_cristal_luz.position = Vector3(0, 0.25, 0.05)
	_cristal_luz.light_color = Color("9a5cff")
	_cristal_luz.light_energy = 1.0
	_cristal_luz.omni_range = 1.0
	raiz.add_child(_cristal_luz)
	_cristales.append(m)


func _armar_polvo() -> void:
	var p := CPUParticles3D.new()
	p.amount = 90
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(2.2, 0.9, 1.3)
	p.position = Vector3(-0.2, 0.9, -0.1)
	p.direction = Vector3(0.2, 1, 0)
	p.spread = 70
	p.gravity = Vector3(0, -0.004, 0)
	p.initial_velocity_min = 0.01
	p.initial_velocity_max = 0.04
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.4
	var q := QuadMesh.new()
	q.size = Vector2(0.007, 0.007)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(1.0, 0.86, 0.6, 0.55)
	q.material = m
	p.mesh = q
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.2, 0.8, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	p.color_ramp = g
	add_child(p)


func _armar_camara() -> void:
	_camara = Camera3D.new()
	_camara.fov = 36.0
	_camara.near = 0.05
	add_child(_camara)
	_camara.make_current()
	_cam_hasta = _toma(0)
	_cam_desde = _cam_hasta
	_camara.transform = _cam_hasta


## Encuadre de cada momento: cerrado mira la portada; abierto, las dos páginas.
func _toma(abiertas: int) -> Transform3D:
	var t := Transform3D()
	if abiertas == 0:
		t.origin = Vector3(0.52, 1.72, 1.42)
		return t.looking_at(Vector3(0.52, 0.02, 0.02), Vector3.UP)
	var lejos := 0.86 if _celular else 0.88
	t.origin = Vector3(0, 2.34 * lejos, 1.6 * lejos)
	return t.looking_at(Vector3(0, 0.0, 0.17), Vector3.UP)


func _mover_camara(abiertas: int) -> void:
	_cam_desde = _camara.transform
	_cam_hasta = _toma(abiertas)
	_cam_t = 0.0


# ------------------------------------------------------------------ páginas pintadas

class Dibujo extends Control:
	var tipo := "orn"
	var color := Color("8a5a1c")
	func _draw() -> void:
		var w := size.x
		var h := size.y
		match tipo:
			"orn":
				var cy := h * 0.5
				draw_line(Vector2(0, cy), Vector2(w * 0.42, cy), color, 2.0, true)
				draw_line(Vector2(w * 0.58, cy), Vector2(w, cy), color, 2.0, true)
				var cx := w * 0.5
				var r := h * 0.45
				draw_colored_polygon(PackedVector2Array([Vector2(cx, cy - r), Vector2(cx + r, cy), Vector2(cx, cy + r), Vector2(cx - r, cy)]), color)
				draw_circle(Vector2(w * 0.42 - 6, cy), 3.5, color)
				draw_circle(Vector2(w * 0.58 + 6, cy), 3.5, color)
				draw_circle(Vector2(cx, cy), r * 0.32, Color("f1e2bd"))
			"rejilla":
				var paso := 54.0
				var oscuro := Color("5b1e17")
				var oro := Color("b4893f")
				var y := -paso
				var fila := 0
				while y < h + paso:
					var x := -paso + (paso * 0.5 if fila % 2 == 1 else 0.0)
					while x < w + paso:
						var c := Vector2(x, y)
						draw_colored_polygon(PackedVector2Array([c + Vector2(0, -20), c + Vector2(15, 0), c + Vector2(0, 20), c + Vector2(-15, 0)]), oro.darkened(0.15))
						draw_colored_polygon(PackedVector2Array([c + Vector2(0, -13), c + Vector2(9, 0), c + Vector2(0, 13), c + Vector2(-9, 0)]), oscuro)
						draw_circle(c, 3.0, oro)
						x += paso
					y += paso * 0.5
					fila += 1
			"marco":
				var oro2 := Color("b8893a")
				draw_rect(Rect2(Vector2(16, 16), size - Vector2(32, 32)), oro2, false, 3.0)
				draw_rect(Rect2(Vector2(26, 26), size - Vector2(52, 52)), oro2.darkened(0.3), false, 1.5)
				for esq in [Vector2(16, 16), Vector2(w - 16, 16), Vector2(16, h - 16), Vector2(w - 16, h - 16)]:
					draw_colored_polygon(PackedVector2Array([esq + Vector2(0, -11), esq + Vector2(11, 0), esq + Vector2(0, 11), esq + Vector2(-11, 0)]), oro2)
			"flecha":
				var pts := PackedVector2Array([Vector2(w * 0.25, h * 0.15), Vector2(w * 0.8, h * 0.5), Vector2(w * 0.25, h * 0.85)])
				draw_colored_polygon(pts, color)
				draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2], pts[0]]), Color(0, 0, 0, 0.5), 2.0, true)


func _lbl(padre: Node, texto: String, fuente: String, tam: int, color: Color, rect: Rect2, alinear := HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = texto
	l.add_theme_font_override("font", _f[fuente])
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = alinear
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.position = rect.position
	l.size = rect.size
	padre.add_child(l)
	return l


func _dibujo(padre: Node, tipo: String, rect: Rect2, color := Color("8a5a1c")) -> Dibujo:
	var d := Dibujo.new()
	d.tipo = tipo
	d.color = color
	d.position = rect.position
	d.size = rect.size
	padre.add_child(d)
	return d


func _lienzo(papel: Texture2D, tinte := Color.WHITE) -> SubViewport:
	var vp := SubViewport.new()
	vp.size = Vector2i(Vector2(PAG) * NITIDEZ)
	vp.size_2d_override = PAG
	vp.size_2d_override_stretch = true
	vp.transparent_bg = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var fondo := TextureRect.new()
	fondo.texture = papel
	fondo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fondo.stretch_mode = TextureRect.STRETCH_SCALE
	fondo.size = Vector2(PAG)
	fondo.modulate = tinte
	vp.add_child(fondo)
	return vp


## Página de texto (derecha): título, viñeta, letra capital y número de página.
func _pagina_texto(vp: SubViewport, i: int) -> void:
	var p: Dictionary = _paginas[i]
	var tinta := Color("3b230f")
	var rojo := Color("7a1a0f")
	_lbl(vp, "CRÓNICA DE LAS BESTIAS", "titulo", 15, Color("8d6d3e"), Rect2(90, 34, 560, 24))
	_lbl(vp, str(p.get("titulo", "")), "titulo", 40, rojo, Rect2(96, 70, 548, 110))
	_dibujo(vp, "orn", Rect2(230, 178, 280, 22))
	var cuerpo := E.texto(str(p.get("texto", "")))
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.scroll_active = false
	rt.position = Vector2(92, 218)
	rt.size = Vector2(566, 676)
	rt.add_theme_font_override("normal_font", _f["texto"])
	rt.add_theme_font_override("bold_font", _f["titulo"])
	rt.add_theme_font_override("italics_font", _f["cursiva"])
	var tam := 29
	rt.add_theme_font_size_override("normal_font_size", tam)
	rt.add_theme_font_size_override("bold_font_size", tam)
	rt.add_theme_constant_override("line_separation", 3)
	rt.add_theme_color_override("default_color", tinta)
	var primera := cuerpo.substr(0, 1)
	var resto := cuerpo.substr(1).replace("[", "[lb]")
	var ultimo := resto.rfind("\n\n")
	# la última frase de la última página va en negrita (el lema)
	if i == _paginas.size() - 1 and ultimo > 0:
		resto = resto.substr(0, ultimo + 2) + "[b]" + resto.substr(ultimo + 2) + "[/b]"
	rt.text = "[font_size=%d][color=#%s][b]%s[/b][/color][/font_size]%s" % [int(tam * 2.4), rojo.to_html(false), primera, resto]
	vp.add_child(rt)
	_textos.append(rt)
	_dibujo(vp, "orn", Rect2(300, 904, 140, 14), Color("a07a3a"))
	_lbl(vp, ROMANOS[i * 2 + 1] if i * 2 + 1 < ROMANOS.size() else str(i * 2 + 2), "titulo", 20, Color("7c5c30"), Rect2(300, 920, 140, 30))


## Lámina (izquierda): el mosaico en un marco dorado con su pie.
func _pagina_lamina(vp: SubViewport, i: int) -> void:
	var p: Dictionary = _paginas[i]
	var tex: Texture2D = load(DIR + str(p.get("lamina", "")) + ".jpg")
	var oro := Color("b98a3a")
	var marco := Panel.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color("231208")
	st.border_color = oro
	st.set_border_width_all(7)
	st.shadow_color = Color(0.2, 0.1, 0.02, 0.35)
	st.shadow_size = 10
	marco.add_theme_stylebox_override("panel", st)
	marco.position = Vector2(66, 64)
	marco.size = Vector2(588, 778)
	vp.add_child(marco)
	var img := TextureRect.new()
	img.texture = tex
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	img.position = Vector2(78, 76)
	img.size = Vector2(564, 754)
	vp.add_child(img)
	var filo := Panel.new()
	var st2 := StyleBoxFlat.new()
	st2.draw_center = false
	st2.border_color = Color("e9c77a")
	st2.set_border_width_all(2)
	filo.add_theme_stylebox_override("panel", st2)
	filo.position = Vector2(78, 76)
	filo.size = Vector2(564, 754)
	vp.add_child(filo)
	_lbl(vp, "LÁMINA " + ROMANOS[i], "titulo", 16, Color("8d6d3e"), Rect2(66, 30, 588, 24))
	_lbl(vp, str(p.get("pie", "")), "cursiva", 30, Color("4a2a12"), Rect2(66, 858, 588, 44))
	_dibujo(vp, "orn", Rect2(290, 912, 140, 14), Color("a07a3a"))


func _portadilla(vp: SubViewport) -> void:
	var libro: Dictionary = _datos.get("libro", {})
	var b: Dictionary = _datos.get("bandos", {}).get(E.bando(), {})
	var sab: Dictionary = b.get("sabio", {})
	_dibujo(vp, "marco", Rect2(30, 30, 660, 926))
	_lbl(vp, "~ FERAL WARS ~", "titulo", 20, Color("8d6d3e"), Rect2(80, 150, 560, 30))
	_lbl(vp, str(libro.get("titulo", "")), "titulo", 58, Color("7a1a0f"), Rect2(80, 200, 560, 170))
	_lbl(vp, str(libro.get("subtitulo", "")), "cursiva", 34, Color("4a2a12"), Rect2(80, 380, 560, 50))
	_dibujo(vp, "orn", Rect2(200, 452, 320, 24))
	_lbl(vp, "«" + str(libro.get("epigrafe", "")) + "»", "cursiva", 30, Color("3b230f"), Rect2(110, 540, 500, 130))
	_lbl(vp, "Leída por", "cursiva", 24, Color("6b4a22"), Rect2(80, 790, 560, 34))
	_lbl(vp, "%s, %s" % [sab.get("nombre", ""), sab.get("titulo", "")], "titulo", 26, Color("4a2a12"), Rect2(80, 826, 560, 40))


func _guarda(vp: SubViewport) -> void:
	var libro: Dictionary = _datos.get("libro", {})
	var r := _dibujo(vp, "rejilla", Rect2(0, 0, PAG.x, PAG.y))
	r.modulate = Color(1, 1, 1, 0.9)
	var placa := Panel.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color("ead9b0")
	st.border_color = Color("b98a3a")
	st.set_border_width_all(6)
	st.set_corner_radius_all(6)
	st.shadow_color = Color(0, 0, 0, 0.45)
	st.shadow_size = 14
	placa.add_theme_stylebox_override("panel", st)
	placa.position = Vector2(150, 330)
	placa.size = Vector2(420, 300)
	vp.add_child(placa)
	_lbl(vp, "EX LIBRIS", "titulo", 40, Color("7a1a0f"), Rect2(150, 372, 420, 56))
	_dibujo(vp, "orn", Rect2(250, 438, 220, 18))
	_lbl(vp, E.texto(str(libro.get("ex_libris", ""))), "cursiva", 30, Color("3b230f"), Rect2(180, 476, 360, 120))


func _colofon(vp: SubViewport) -> void:
	_dibujo(vp, "orn", Rect2(220, 420, 280, 24))
	_lbl(vp, "Aquí termina el libro primero.", "cursiva", 32, Color("3b230f"), Rect2(80, 460, 560, 50))
	_lbl(vp, "El segundo todavía no se ha escrito.", "cursiva", 26, Color("6b4a22"), Rect2(80, 512, 560, 40))


func _pintar_todo() -> void:
	var papel: Texture2D = load(DIR + "papel.jpg")
	var tapa: Texture2D = load(DIR + "tapa.jpg")
	var lienzos := {}
	var n := _hojas.size()
	for j in n:
		var fr := _lienzo(papel)
		if j == 0:
			_portadilla(fr)
		else:
			_pagina_texto(fr, j - 1)
		var ds := _lienzo(papel)
		if j < n - 1:
			_pagina_lamina(ds, j)
		else:
			_colofon(ds)
		lienzos[j] = [fr, ds]
	var g := _lienzo(papel, Color("8f3b2c"))
	_guarda(g)
	for k in 2:
		await RenderingServer.frame_post_draw
	# achica la letra de las páginas que no caben
	for rt in _textos:
		var r: RichTextLabel = rt
		var tam := r.get_theme_font_size("normal_font_size")
		while r.get_content_height() > r.size.y and tam > 20:
			tam -= 1
			r.add_theme_font_size_override("normal_font_size", tam)
			r.add_theme_font_size_override("bold_font_size", tam)
			r.text = r.text.replace("[font_size=%d]" % int((tam + 1) * 2.4), "[font_size=%d]" % int(tam * 2.4))
			await process_frame_or_draw()
			await process_frame_or_draw()
	for k in 3:
		await RenderingServer.frame_post_draw
	for j in n:
		var mat: ShaderMaterial = _hojas[j]["mat"]
		mat.set_shader_parameter("frente", _foto(lienzos[j][0]))
		mat.set_shader_parameter("dorso", _foto(lienzos[j][1]))
	var portada: MeshInstance3D = _tapa.get_node("Portada")
	(portada.material_override as StandardMaterial3D).albedo_texture = tapa
	var guarda: MeshInstance3D = _tapa.get_node("Guarda")
	(guarda.material_override as StandardMaterial3D).albedo_texture = _foto(g)


func process_frame_or_draw() -> void:
	await RenderingServer.frame_post_draw


func _foto(vp: SubViewport) -> Texture2D:
	var img := vp.get_texture().get_image()
	vp.queue_free()
	img.convert(Image.FORMAT_RGB8)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


# ------------------------------------------------------------------ interfaz

func _armar_ui() -> void:
	_ui = CanvasLayer.new()
	add_child(_ui)
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.add_child(raiz)
	# subtítulo del sabio
	_narra = PanelContainer.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.04, 0.025, 0.015, 0.78)
	st.border_color = Color("c9984a")
	st.border_width_top = 2
	st.set_corner_radius_all(16)
	st.content_margin_left = 34
	st.content_margin_right = 34
	st.content_margin_top = 14
	st.content_margin_bottom = 18
	_narra.add_theme_stylebox_override("panel", st)
	_narra.anchor_left = 0.08 if _celular else 0.18
	_narra.anchor_right = 0.92 if _celular else 0.82
	_narra.anchor_top = 1.0
	_narra.anchor_bottom = 1.0
	_narra.offset_top = -210 if _celular else -170
	_narra.offset_bottom = -24
	_narra.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_narra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_narra)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	_narra.add_child(v)
	_narra_quien = Label.new()
	_narra_quien.add_theme_font_override("font", _f["titulo"])
	_narra_quien.add_theme_font_size_override("font_size", 30 if _celular else 24)
	_narra_quien.add_theme_color_override("font_color", Color("e8bb70"))
	v.add_child(_narra_quien)
	_narra_texto = Label.new()
	_narra_texto.add_theme_font_override("font", _f["cursiva"])
	_narra_texto.add_theme_font_size_override("font_size", 40 if _celular else 31)
	_narra_texto.add_theme_color_override("font_color", Color("f5e9d0"))
	_narra_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_narra_texto.add_theme_constant_override("line_spacing", 2)
	v.add_child(_narra_texto)
	_narra.modulate.a = 0.0
	# pista de controles
	_pista = Label.new()
	_pista.add_theme_font_override("font", _f["ui"])
	_pista.add_theme_font_size_override("font_size", 32 if _celular else 24)
	_pista.add_theme_color_override("font_color", Color(1, 0.9, 0.72, 0.95))
	_pista.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	_pista.add_theme_constant_override("outline_size", 6)
	_pista.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pista.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_pista.anchor_left = 0.0
	_pista.anchor_right = 1.0
	_pista.offset_top = 26
	_pista.offset_bottom = 70
	_pista.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_pista)
	# flechas a los lados (en celular, las dos; en PC, solo la de seguir)
	for lado in [1, -1]:
		if lado == -1 and not _celular:
			continue
		var fl := _dibujo(raiz, "flecha", Rect2(0, 0, 10, 10), Color(1.0, 0.82, 0.45, 0.85))
		fl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tam := 84.0 if _celular else 56.0
		fl.anchor_left = 1.0 if lado == 1 else 0.0
		fl.anchor_right = fl.anchor_left
		fl.anchor_top = 0.5
		fl.anchor_bottom = 0.5
		fl.offset_left = -tam - 26 if lado == 1 else 26.0
		fl.offset_right = fl.offset_left + tam
		fl.offset_top = -tam * 0.5 - 40
		fl.offset_bottom = tam * 0.5 - 40
		fl.pivot_offset = Vector2(tam, tam) * 0.5
		if lado == -1:
			fl.scale.x = -1
		_flechas.append(fl)
	# saltar
	_saltar = Button.new()
	_saltar.text = "Saltar  »"
	_saltar.focus_mode = Control.FOCUS_NONE
	_saltar.add_theme_font_override("font", _f["titulo"])
	_saltar.add_theme_font_size_override("font_size", 32 if _celular else 21)
	for estado in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.06, 0.035, 0.02, 0.72) if estado == "normal" else Color(0.18, 0.1, 0.05, 0.85)
		sb.border_color = Color("c9984a")
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(12)
		sb.content_margin_left = 22
		sb.content_margin_right = 22
		sb.content_margin_top = 8
		sb.content_margin_bottom = 8
		_saltar.add_theme_stylebox_override(estado, sb)
	_saltar.add_theme_color_override("font_color", Color("f0d9a8"))
	_saltar.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	var bw := 210.0 if _celular else 150.0
	var bh := 80.0 if _celular else 52.0
	_saltar.offset_left = -bw - 28
	_saltar.offset_right = -28
	_saltar.offset_top = 24
	_saltar.offset_bottom = 24 + bh
	_saltar.pressed.connect(_terminar)
	raiz.add_child(_saltar)
	# fundido y aviso final
	_negro = ColorRect.new()
	_negro.color = Color(0, 0, 0, 1)
	_negro.set_anchors_preset(Control.PRESET_FULL_RECT)
	_negro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	raiz.add_child(_negro)
	_aviso = Label.new()
	_aviso.add_theme_font_override("font", _f["titulo"])
	_aviso.add_theme_font_size_override("font_size", 40 if _celular else 34)
	_aviso.add_theme_color_override("font_color", Color("e8bb70"))
	_aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_aviso.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_aviso.set_anchors_preset(Control.PRESET_FULL_RECT)
	_aviso.offset_left = 80
	_aviso.offset_right = -80
	_aviso.offset_bottom = -60
	_aviso.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_aviso.visible = false
	raiz.add_child(_aviso)
	_caja_error = VBoxContainer.new()
	_caja_error.alignment = BoxContainer.ALIGNMENT_CENTER
	_caja_error.add_theme_constant_override("separation", 14)
	_caja_error.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_caja_error.offset_top = -230
	_caja_error.offset_bottom = -90
	_caja_error.offset_left = -200
	_caja_error.offset_right = 200
	_caja_error.visible = false
	raiz.add_child(_caja_error)
	for par in [["Reintentar", _entrar], ["Volver al inicio", _volver]]:
		var b := Button.new()
		b.text = par[0]
		b.custom_minimum_size = Vector2(380, 78 if _celular else 56)
		b.add_theme_font_override("font", _f["titulo"])
		b.add_theme_font_size_override("font_size", 28 if _celular else 22)
		b.pressed.connect(par[1])
		_caja_error.add_child(b)
	_actualizar_pista()


func _actualizar_pista() -> void:
	if _abiertas == 0:
		_pista.text = "Toca el libro para abrirlo" if _celular else "Haz clic o pulsa Espacio para abrir el libro"
	elif _abiertas == 1:
		_pista.text = "Toca la derecha para pasar la página · la izquierda para volver" if _celular else "Clic o Espacio: pasar la página   ·   Flecha izquierda: volver   ·   Esc: saltar"
	else:
		_pista.text = ""


## Pone el subtítulo con el texto escribiéndose de a poco.
func _narrar(quien: String, texto: String) -> void:
	var t := create_tween()
	if texto == "":
		t.tween_property(_narra, "modulate:a", 0.0, 0.25)
		return
	_narra_quien.text = quien
	_narra_texto.text = texto
	_narra_texto.visible_ratio = 0.0
	t.tween_property(_narra, "modulate:a", 1.0, 0.3)
	t.parallel().tween_property(_narra_texto, "visible_ratio", 1.0, clampf(texto.length() * 0.028, 0.6, 3.2))


func _narracion_actual() -> void:
	var b: Dictionary = _datos.get("bandos", {}).get(E.bando(), {})
	var sab: Dictionary = b.get("sabio", {})
	var quien := "%s, %s" % [sab.get("nombre", ""), sab.get("titulo", "")]
	if _abiertas == 0:
		_narrar("", "")
	elif _abiertas == 1:
		_narrar(quien, E.texto("Siéntate, {nombre}. Esta es la Crónica de las Bestias, y hoy te la voy a leer yo."))
	else:
		var p: Dictionary = _paginas[_abiertas - 2]
		_narrar(quien, E.texto(str(p.get("narra", ""))))


# ------------------------------------------------------------------ control

func _unhandled_input(ev: InputEvent) -> void:
	if not _listo or _terminando:
		return
	var accion := 0
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_RIGHT, KEY_D, KEY_PAGEDOWN:
				accion = 1
			KEY_LEFT, KEY_A, KEY_BACKSPACE, KEY_PAGEUP:
				accion = -1
			KEY_ESCAPE:
				_terminar()
				return
	elif _celular and ev is InputEventScreenTouch and ev.pressed:
		accion = 1 if ev.position.x > get_viewport().get_visible_rect().size.x * 0.4 or _abiertas == 0 else -1
	elif not _celular and ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			accion = 1
		elif ev.button_index == MOUSE_BUTTON_RIGHT:
			accion = -1
	if accion == 0:
		return
	get_viewport().set_input_as_handled()
	if _girando:
		_pendiente = accion
		return
	_mover(accion)


func _mover(dir: int) -> void:
	var ultima := _hojas.size()            # con _abiertas == ultima se ve la última página
	if dir > 0:
		if _abiertas >= ultima:
			_terminar()
			return
		_girar(_abiertas, true)
	else:
		if _abiertas <= 1:
			return
		_girar(_abiertas - 1, false)


## cual: 0 = tapa; 1.. = hoja cual-1.
func _girar(cual: int, adelante: bool) -> void:
	_girando = true
	var dur := 1.5 if cual == 0 else 0.95
	if has_node("/root/Sonido"):
		get_node("/root/Sonido").efecto("pagina" if cual > 0 else "libro_abrir", null, -2.0)
	var desde := 0.0 if adelante else 1.0
	var hasta := 1.0 if adelante else 0.0
	_abiertas += 1 if adelante else -1
	_narrar("", "")
	if cual == 0 or (_abiertas <= 1 and not adelante):
		_mover_camara(_abiertas)
	var t := create_tween()
	t.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if cual == 0:
		t.tween_method(_poner_tapa, desde, hasta, dur)
	else:
		var j := cual - 1
		t.tween_method(func(p: float) -> void: _poner_giro(j, p * PI), desde, hasta, dur)
	await t.finished
	_girando = false
	_actualizar_pista()
	_narracion_actual()
	if _pendiente != 0:
		var p := _pendiente
		_pendiente = 0
		_mover(p)


## Salta directo a un momento (para fotos y pruebas).
func ir_a(abiertas: int) -> void:
	_abiertas = clampi(abiertas, 0, _hojas.size())
	_poner_tapa(1.0 if _abiertas >= 1 else 0.0)
	for j in _hojas.size():
		_poner_giro(j, PI if j < _abiertas - 1 else 0.0)
	_camara.transform = _toma(_abiertas)
	_cam_t = 1.0
	_cam_hasta = _camara.transform
	_actualizar_pista()
	_narracion_actual()


## Para fotos: deja una hoja a medio pasar.
func hoja_a_medias(j: int, p: float) -> void:
	_poner_giro(j, p * PI)


func esta_listo() -> bool:
	return _listo


func _terminar() -> void:
	if _terminando:
		return
	_terminando = true
	_saltar.visible = false
	_narrar("", "")
	var b: Dictionary = _datos.get("bandos", {}).get(E.bando(), {})
	var t := create_tween()
	t.tween_property(_negro, "color:a", 1.0, 1.1)
	await t.finished
	_aviso.text = "Entrando a %s…" % b.get("capital", "")
	_aviso.visible = true
	E.marcar_visto()
	E.recien_leido = true
	if sin_salida:
		return
	_entrar()


func _entrar() -> void:
	_caja_error.visible = false
	var red: Node = get_node_or_null("/root/Red")
	if red == null:
		return
	var err: String = await red.unirse_mundo()
	if err != "":
		_aviso.text = err
		_caja_error.visible = true
		return
	get_tree().change_scene_to_file(MUNDO)


func _volver() -> void:
	get_tree().change_scene_to_file(ENTRADA)


func _process(delta: float) -> void:
	_tiempo += delta
	# vela que titila
	var fl := sin(_tiempo * 11.0) * 0.08 + sin(_tiempo * 23.7) * 0.05 + sin(_tiempo * 3.1) * 0.06
	if _vela:
		_vela.light_energy = 2.4 * (1.0 + fl)
		_llama.scale = Vector3(0.03, 0.075 * (1.0 + fl * 0.8), 0.03)
		_llama.position.x = sin(_tiempo * 2.3) * 0.004
	# la esquirla late despacio, como la Herida
	var late := 0.5 + 0.5 * sin(_tiempo * 1.6)
	if _cristal_luz:
		_cristal_luz.light_energy = 0.7 + late * 0.8
		var m: StandardMaterial3D = _cristales[_cristales.size() - 1]
		m.emission_energy_multiplier = 0.9 + late * 0.9
	# cámara: viaje entre tomas y un respiro muy leve
	if _cam_t < 1.0:
		_cam_t = minf(_cam_t + delta / 1.6, 1.0)
		var s := smoothstep(0.0, 1.0, _cam_t)
		_camara.transform = _cam_desde.interpolate_with(_cam_hasta, s)
	else:
		var base := _cam_hasta
		base.origin += Vector3(sin(_tiempo * 0.37) * 0.008, sin(_tiempo * 0.53) * 0.006, 0)
		_camara.transform = base
	for fl2 in _flechas:
		var c: Control = fl2
		c.modulate.a = (0.55 + 0.45 * sin(_tiempo * 3.0)) * (0.0 if _girando or _terminando or not _listo else 1.0)
