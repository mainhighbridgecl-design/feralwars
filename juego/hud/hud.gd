extends CanvasLayer
## HUD de la Fase 1 (arte de arte/hud/). Solo muestra datos y reenvía los controles;
## la lógica está en el Jugador.

signal movimiento(vector: Vector2)
signal ataque
signal saltar                         # botón de salto (solo celular; en PC la tecla Espacio)
signal salto_soltado                  # se soltó el botón de salto (volando en montura: deja de subir)
signal montura                        # botón de montura: monta o se baja (solo celular; en PC la tecla G)
signal primera_persona                # botón del ojo: pasa a la vista siguiente (detrás / primera persona / normal; en PC la V)
signal girar_camara(sentido: int)   # +1 / -1 mientras se mantiene un botón de flecha, 0 al soltar (solo celular)
signal habilidad(slot: int)         # tocó el slot 0..3 de habilidad (lanzar la activa equipada)
signal habilidad_soltada(slot: int) # soltó el slot (las que se cargan manteniendo apretado salen al soltar)

const BotonGirar := preload("res://juego/hud/boton_girar.gd")
const BotonOjo := preload("res://juego/hud/boton_ojo.gd")
const Son := preload("res://juego3d/audio/son.gd")
const BotonSalto := preload("res://juego/hud/boton_salto.gd")
const BotonMontura := preload("res://juego/hud/boton_montura.gd")
const Mapa := preload("res://juego/hud/mapa.gd")
const BotonProgreso := preload("res://juego/hud/boton_progreso.gd")
const PanelProgreso := preload("res://juego/hud/panel_progreso.gd")
const RelojSlot := preload("res://juego/hud/reloj_slot.gd")
const TEX_SLOT_VACIO := preload("res://arte/hud/slot_habilidad_vacio.png")
const TEX_PASIVA_VACIA := preload("res://arte/hud/slot_pasiva_vacio.png")
## Los botones de girar la cámara son solo para pantallas táctiles (en PC se usa Q / E).
static var forzar_botones_celular := false

const TEX_DIA := preload("res://arte/hud/icono_dia.png")
const TEX_NOCHE := preload("res://arte/hud/icono_noche.png")

const Chat := preload("res://juego/hud/chat.gd")
const RelojMundo := preload("res://juego/hud/reloj_mundo.gd")
const Razas := preload("res://juego3d/jugador/razas.gd")
## Opacidad de todo el HUD que se ve sobre el mapa (dic 2026: 95 %, deja ver un poco el mundo detrás).
## Los menús (personaje, mapa completo, gremio) van en sus propias capas y quedan opacos.
const OPACIDAD := 0.95
## Reloj del mundo: arriba a la derecha, centrado bajo el minimapa (el marco del minimapa va de -244 a -20).
const RELOJ_ANCHO := 150.0
const RELOJ_ALTO := 200.0
const RELOJ_ARRIBA := 252.0
var reloj_mundo: Control = null
var chat: Control = null
@onready var joystick = $Raiz/Joystick
@onready var boton_ataque = $Raiz/BotonAtaque
@onready var nombre: Label = $Raiz/PanelJugador/Nombre
@onready var clase: Label = $Raiz/PanelJugador/Clase
@onready var barra_vida: TextureProgressBar = $Raiz/PanelJugador/BarraVida
@onready var texto_vida: Label = $Raiz/PanelJugador/TextoVida
@onready var barra_mana: TextureProgressBar = $Raiz/PanelJugador/BarraMana
@onready var barra_exp: TextureProgressBar = $Raiz/PanelJugador/BarraExp
@onready var texto_energia: Label = $Raiz/PanelEnergia/Texto
@onready var texto_monedas: Label = $Raiz/PanelMonedas/Texto
@onready var icono_dia_noche: TextureRect = $Raiz/PanelDiaNoche/Icono
@onready var texto_dia_noche: Label = $Raiz/PanelDiaNoche/Texto


## Se puede volver al diseño Colmillos desde el inspector de la escena.
@export var interfaz_compacta := true
var campo: Control
var astra := preload("res://juego3d/astra/interfaz.gd").new()

func _ready() -> void:
	joystick.movido.connect(func(v: Vector2) -> void: movimiento.emit(v))
	boton_ataque.presionado.connect(func() -> void: ataque.emit())
	if tactil():
		_armar_botones_girar()
		_armar_boton_salto()
		_armar_boton_montura()
	else:
		# PC sin pantalla táctil: se mueve con WASD / flechas y gira con Q / E o el mouse
		joystick.visible = false
		joystick.set_process_input(false)
	_armar_boton_ojo()
	_armar_progreso()
	# HUD nuevo (dic 2026): fuera energía, oro (va en Equipo) y día/estación; en su lugar el reloj del mundo
	for n in ["PanelEnergia", "PanelMonedas", "PanelDiaNoche", "PanelEstacion"]:
		var nodo := $Raiz.get_node_or_null(n) as CanvasItem
		if nodo != null:
			nodo.visible = false
			nodo.set_process(false)
	reloj_mundo = Control.new()
	reloj_mundo.set_script(RelojMundo)
	reloj_mundo.name = "RelojMundo"
	reloj_mundo.anchor_left = 1.0
	reloj_mundo.anchor_right = 1.0
	reloj_mundo.offset_left = -132.0 - RELOJ_ANCHO / 2.0
	reloj_mundo.offset_right = reloj_mundo.offset_left + RELOJ_ANCHO
	reloj_mundo.offset_top = RELOJ_ARRIBA
	reloj_mundo.offset_bottom = RELOJ_ARRIBA + RELOJ_ALTO
	$Raiz.add_child(reloj_mundo)
	chat = Chat.new()                       # chat: abajo a la izquierda en PC; botón "Chat" en celular
	chat.name = "Chat"
	chat.celular = tactil()
	chat.compacto = interfaz_compacta
	$Raiz.add_child(chat)
	astra.hud = self
	$Raiz.add_child(astra)
	astra.poner_vida(int(barra_vida.value), int(barra_vida.max_value))
	if not interfaz_compacta:
		_pulir_ficha()
		_armar_colmillos()
	var bendiciones := preload("res://juego3d/hud/bendiciones.gd").new()
	bendiciones.name = "Bendiciones"
	$Raiz.add_child(bendiciones)
	if interfaz_compacta:
		campo = preload("res://juego/hud/hud_campo.gd").new()
		campo.hud = self
		campo.name = "Campo"
		$Raiz.add_child(campo)
	$Raiz.modulate.a = OPACIDAD


## Botón de salto: a la derecha del joystick (fuera de su zona de toque).
func _armar_boton_salto() -> void:
	var b := TextureRect.new()
	b.set_script(BotonSalto)
	b.name = "Saltar"
	b.anchor_top = 1.0
	b.anchor_bottom = 1.0
	b.offset_left = 375.0
	b.offset_right = 495.0
	b.offset_top = -215.0
	b.offset_bottom = -95.0
	b.presionado.connect(func() -> void: saltar.emit())
	b.soltado.connect(func() -> void: salto_soltado.emit())
	$Raiz.add_child(b)


## Botón de montura (solo celular): más chico, sobre el de salto. En PC no hay botón (tecla G).
var boton_montura: Control = null


func _armar_boton_montura() -> void:
	var b := TextureRect.new()
	b.set_script(BotonMontura)
	b.name = "Montura"
	b.anchor_top = 1.0
	b.anchor_bottom = 1.0
	b.offset_left = 393.0
	b.offset_right = 477.0
	b.offset_top = -322.0
	b.offset_bottom = -238.0
	b.presionado.connect(func() -> void: montura.emit())
	$Raiz.add_child(b)
	boton_montura = b


## Enciende el botón de montura mientras va montado (no hace nada en PC, que no tiene botón).
func poner_montado(si: bool) -> void:
	if boton_montura != null:
		boton_montura.montado = si


## Botón del ojo (primera persona): bajo los de girar en celular; en PC en el mismo lugar (no hay botones de girar).
var boton_ojo: Control


func _armar_boton_ojo() -> void:
	var b := TextureRect.new()
	b.set_script(BotonOjo)
	b.name = "PrimeraPersona"
	b.anchor_left = 1.0
	b.anchor_right = 1.0
	b.offset_left = -178.0 if tactil() else -238.0
	b.offset_right = b.offset_left + 96.0
	b.offset_top = RELOJ_ARRIBA + RELOJ_ALTO + (124.0 if tactil() else 14.0)
	b.offset_bottom = b.offset_top + 96.0
	b.presionado.connect(func() -> void: primera_persona.emit())
	b.visible = false                       # una sola vista (detrás del personaje): el botón del ojo no se muestra
	$Raiz.add_child(b)
	boton_ojo = b


## ¿Pantalla táctil (celular)? En PC sin táctil se esconden el joystick y los botones de girar.
## (is_touchscreen_available() da true en PC porque el proyecto emula toques con el mouse: se mira la plataforma.)
static func tactil() -> bool:
	if forzar_botones_celular or OS.has_feature("mobile"):
		return true
	return OS.has_feature("web") and OS.has_feature("web_android") or OS.has_feature("web_ios")


## Dos botones redondos bajo el reloj del mundo (que va bajo el minimapa): girar a la izquierda y a la derecha.
func _armar_botones_girar() -> void:
	for i in 2:
		var b := TextureRect.new()
		b.set_script(BotonGirar)
		b.name = "GirarIzquierda" if i == 0 else "GirarDerecha"
		b.sentido = 1 if i == 0 else -1
		b.anchor_left = 1.0
		b.anchor_right = 1.0
		b.offset_left = -238.0 + i * 120.0
		b.offset_right = b.offset_left + 96.0
		b.offset_top = RELOJ_ARRIBA + RELOJ_ALTO + 14.0
		b.offset_bottom = b.offset_top + 96.0
		var pasos := 1 if i == 0 else -1
		b.presionado.connect(func() -> void: girar_camara.emit(pasos))
		b.soltado.connect(func() -> void: girar_camara.emit(0))
		$Raiz.add_child(b)


# ------------------------------------------------------------------ progreso: botón, panel y slots

var progreso: Progresion = null
var _retrato_tex: Texture2D = null
var _raza_clase := ""
var _raza_juego := ""
var _sexo_juego := "macho"
var _cara_juego := {}
var boton_progreso: Control
var panel_progreso: Control = null
const CAPA_PANEL := 20
var slots_activas: Array = []        # Slot1..Slot4 (alrededor del ataque)
var lanzador: Node = null            # Lanzador del jugador: enfriamientos de los slots
var _relojes: Array = []
var _base_slot := {}


# ------------------------------------------------------------------ mapa (minimapa, mapa completo con M, marcador)

var minimapa: Control                 # Mapa.Minimapa, dentro del marco de arriba a la derecha
var indicador: Control                # Mapa.Indicador: pin / flecha del marcador en la pantalla
var mapa_completo: Control = null     # Mapa.MapaCompleto mientras está abierto
var marcador = null                   # celda (Vector2) o null
var _jugador_mapa: Node3D
var _camara_mapa: Camera3D
var _mundo_mapa: Node
var _faro: Node3D = null
var _capa_mapa: CanvasLayer = null
var _mouse_antes := Input.MOUSE_MODE_VISIBLE


## La escena principal le pasa el jugador, la cámara y el mundo (para el minimapa, el marcador y su faro).
func poner_mundo(jugador_: Node3D, camara_: Camera3D, mundo_: Node) -> void:
	if jugador_.has_signal("golpe_dado") and not jugador_.is_connected("golpe_dado", astra.enfocar):
		jugador_.connect("golpe_dado", astra.enfocar)
	_jugador_mapa = jugador_
	_camara_mapa = camara_
	_mundo_mapa = mundo_
	var mini = Mapa.Minimapa.new()
	mini.name = "Mapa"
	mini.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mini.jugador = jugador_
	mini.camara = camara_
	mini.mundo = mundo_
	mini.abrir_mapa.connect(abrir_mapa)
	var marco := $Raiz/Minimapa as TextureRect
	marco.mouse_filter = Control.MOUSE_FILTER_PASS
	marco.add_child(mini)
	minimapa = mini
	var ind = Mapa.Indicador.new()
	ind.name = "IndicadorMarcador"
	ind.jugador = jugador_
	ind.camara = camara_
	$Raiz.add_child(ind)
	$Raiz.move_child(ind, 0)                  # debajo de los botones del HUD
	indicador = ind
	poner_marcador(Mapa.cargar_marcador(), false)


## Pone (Vector2 celda) o quita (null) el marcador: minimapa, indicador, faro y se guarda.
func poner_marcador(m, guardar := true) -> void:
	marcador = m
	if minimapa:
		minimapa.marcador = m
	if mapa_completo:
		mapa_completo.marcador = m
	if is_instance_valid(_faro):
		_faro.queue_free()
	_faro = null
	if m != null and _mundo_mapa != null:
		_faro = Mapa.Faro.new()
		_faro.name = "FaroMarcador"
		_mundo_mapa.get_parent().add_child(_faro)
		_faro.global_position = _punto_marcador()
	if indicador:
		indicador.activo = m != null
		if m != null:
			indicador.punto = _punto_marcador()
	if guardar:
		Mapa.guardar_marcador(m)


func _punto_marcador() -> Vector3:
	var c := Vector2i(int((marcador as Vector2).x), int((marcador as Vector2).y))
	var y := 0.0
	if _mundo_mapa != null and _mundo_mapa.has_method("superficie_hud"):
		y = float(_mundo_mapa.superficie_hud(c, 0.0))
	return Vector3(c.x + 0.5, y, c.y + 0.5)


func abrir_mapa() -> void:
	if mapa_completo != null:
		return
	_capa_mapa = CanvasLayer.new()
	_capa_mapa.layer = 21
	add_child(_capa_mapa)
	var mc = Mapa.MapaCompleto.new()
	mc.name = "MapaCompleto"
	mc.jugador = _jugador_mapa
	mc.mundo = _mundo_mapa
	mc.marcador = marcador
	mc.marcador_cambiado.connect(func(m) -> void:
		poner_marcador(m)
		Son.ef("ui_confirmar" if m != null else "ui_cerrar"))
	mc.cerrado.connect(cerrar_mapa)
	_capa_mapa.add_child(mc)
	mapa_completo = mc
	_mouse_antes = Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Son.ef("ui_abrir")


func cerrar_mapa() -> void:
	if mapa_completo == null:
		return
	mapa_completo = null
	_capa_mapa.queue_free()
	_capa_mapa = null
	Input.mouse_mode = _mouse_antes
	Son.ef("ui_cerrar")


## Teclas del menú del personaje en PC (sin tener que soltar el mouse con Escape). La misma tecla lo cierra.
## Índices de pestaña de panel_progreso.gd: 0 stats, 1 habilidades, 2 equipo, 3 opciones, 4 forja, 5 batalla,
## 6 mercado, 7 monturas.
const TECLAS_MENU := {
	KEY_C: 0,    # personaje / stats
	KEY_K: 1,    # habilidades
	KEY_I: 2,    # equipo e inventario
	KEY_U: 4,    # forja
	KEY_N: 7,    # monturas
	KEY_P: 8,    # mascotas
	KEY_L: 6,    # mercado
	KEY_B: 5,    # batalla
	KEY_O: 3,    # opciones
}
var _mouse_antes_panel := Input.MOUSE_MODE_VISIBLE


## M: abre / cierra el mapa completo. C, K, I, U, N, P, L, B, O: el menú del personaje en esa pestaña.
## (No mientras se escribe en el chat.)
func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and TECLAS_MENU.has(event.physical_keycode):
		var f := get_viewport().gui_get_focus_owner()
		if f is LineEdit or f is TextEdit:
			return
		var pest: int = TECLAS_MENU[event.physical_keycode]
		if is_instance_valid(panel_progreso):
			if int(panel_progreso.get("_pestana")) == pest:
				panel_progreso.cerrar_panel()
			else:
				panel_progreso.abrir(pest)
		else:
			_mouse_antes_panel = Input.mouse_mode
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE          # el mouse queda libre para usar el menú
			abrir_progreso(pest)
			if is_instance_valid(panel_progreso):
				panel_progreso.cerrado.connect(func() -> void: Input.mouse_mode = _mouse_antes_panel)
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_M:
		var foco := get_viewport().gui_get_focus_owner()
		if foco is LineEdit or foco is TextEdit:
			return
		if mapa_completo != null:
			cerrar_mapa()
		else:
			abrir_mapa()
		get_viewport().set_input_as_handled()


func _revisar_llegada() -> void:
	if marcador == null or _jugador_mapa == null or not is_instance_valid(_jugador_mapa):
		return
	var p := _jugador_mapa.global_position
	var m: Vector2 = (marcador as Vector2) + Vector2(0.5, 0.5)
	if Vector2(p.x, p.z).distance_to(m) <= Mapa.LLEGADA:
		poner_marcador(null)
		Son.ef("ui_confirmar")


func _process(_delta: float) -> void:
	_revisar_llegada()
	_revisar_eclipse()
	if lanzador == null or progreso == null:
		return
	for i in _relojes.size():
		var e: Array = lanzador.enfriamiento_slot(i)
		_relojes[i].poner(float(e[0]), float(e[1]))
	_poner_carga()


# ------------------------------------------------------------------ barra de carga (habilidades de mago)
## Abajo al centro, sobre la barra de acción en PC; en celular más grande y más arriba (entre el joystick y el botón
## de ataque). Se llena mientras carga y dice el nombre y lo que falta.
var _barra_carga: Panel = null
var _relleno_carga: ColorRect = null
var _texto_carga: Label = null
const CARGA_PC := {"ancho": 420.0, "alto": 34.0, "abajo": 400.0, "letra": 20}  # sobre los colmillos y su arco
const CARGA_CELULAR := {"ancho": 520.0, "alto": 46.0, "abajo": 300.0, "letra": 26}


func _crear_barra_carga() -> void:
	var m: Dictionary = CARGA_CELULAR if tactil() else CARGA_PC
	if interfaz_compacta and not tactil(): m = {"ancho": 360.0, "alto": 32.0, "abajo": 178.0, "letra": 18}
	var b := Panel.new()
	b.name = "BarraCarga"
	var st := StyleBoxFlat.new()
	st.bg_color = Color("101c30e6")
	st.border_color = Color("b39564")
	st.set_border_width_all(2)
	st.set_corner_radius_all(10)
	b.add_theme_stylebox_override("panel", st)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.anchor_left = 0.5
	b.anchor_right = 0.5
	b.anchor_top = 1.0
	b.anchor_bottom = 1.0
	b.offset_left = -float(m["ancho"]) / 2.0
	b.offset_right = float(m["ancho"]) / 2.0
	b.offset_bottom = -float(m["abajo"])
	b.offset_top = -float(m["abajo"]) - float(m["alto"])
	b.clip_contents = true
	var r := ColorRect.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.position = Vector2(4, 4)
	r.size = Vector2(0, float(m["alto"]) - 8.0)
	b.add_child(r)
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", int(m["letra"]))
	l.add_theme_color_override("font_color", Color(1.0, 0.95, 0.82))
	l.add_theme_color_override("font_outline_color", Color(0.06, 0.05, 0.08))
	l.add_theme_constant_override("outline_size", 6)
	b.add_child(l)
	b.visible = false
	$Raiz.add_child(b)
	_barra_carga = b
	_relleno_carga = r
	_texto_carga = l


func _poner_carga() -> void:
	var e: Array = lanzador.casteo_estado() if lanzador.has_method("casteo_estado") else [0.0, 0.0, "", Color.WHITE]
	var total := float(e[1])
	if total <= 0.0:
		if _barra_carga != null:
			_barra_carga.visible = false
		return
	if _barra_carga == null:
		_crear_barra_carga()
	_barra_carga.visible = true
	var f := clampf(1.0 - float(e[0]) / total, 0.0, 1.0)
	var c: Color = e[3]
	_relleno_carga.color = Color(c.r, c.g, c.b, 0.85)
	_relleno_carga.size.x = (_barra_carga.size.x - 8.0) * f
	_texto_carga.text = "%s  %s s" % [str(e[2]), String.num(float(e[0]), 1).replace(".", ",")]


## Eclipse (Brujo): quien está dentro no ve el minimapa (se oscurece el marco).
func _revisar_eclipse() -> void:
	if minimapa == null or _jugador_mapa == null or not is_instance_valid(_jugador_mapa):
		return
	var est := _jugador_mapa.get_node_or_null("Estados")
	var oscuro: bool = est != null and est.has_method("tiene") and est.tiene("eclipsado")
	if minimapa.visible == oscuro:
		minimapa.visible = not oscuro
		($Raiz/Minimapa as TextureRect).self_modulate = Color(0.25, 0.15, 0.35) if oscuro else Color.WHITE


## El slot tiembla: sin maná, en enfriamiento o vacío.
func sacudir_slot(i: int) -> void:
	var s: Control = slots_activas[i]
	if not _base_slot.has(i):
		_base_slot[i] = s.position
	var base: Vector2 = _base_slot[i]
	var t := s.create_tween()
	for k in 6:
		t.tween_property(s, "position", base + Vector2(10.0 if k % 2 == 0 else -10.0, 0), 0.035)
	t.tween_property(s, "position", base, 0.035)
	s.modulate = Color(1.0, 0.6, 0.6)
	t.parallel().tween_property(s, "modulate", Color.WHITE, 0.25)
	# si lo que faltó fue maná, el colmillo del maná parpadea rojo
	if (colmillos != null or campo != null) and progreso != null and i < progreso.activas.size() and progreso.activas[i] != "":
		var costo := Lanzador.costo_mana(float(progreso.habilidad(progreso.activas[i]).get("mana", 0)), progreso.nivel)
		if barra_mana.value < costo:
			if campo != null: campo.ficha.avisar_sin_mana()
			else: colmillos.avisar_sin_mana()


func _armar_progreso() -> void:
	# insignia con el nivel sobre la esquina del retrato; el retrato también abre el panel
	boton_progreso = Control.new()
	boton_progreso.set_script(BotonProgreso)
	boton_progreso.name = "BotonProgreso"
	boton_progreso.solo_aviso = true                 # el nivel ya va junto al nombre; aquí solo el aviso de puntos
	boton_progreso.position = Vector2(112, 6)
	boton_progreso.size = Vector2(24, 24)
	boton_progreso.presionado.connect(abrir_progreso)
	$Raiz/PanelJugador.add_child(boton_progreso)
	var ret: TextureRect = $Raiz/PanelJugador/Retrato
	ret.mouse_filter = Control.MOUSE_FILTER_STOP
	ret.gui_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
			abrir_progreso())
	slots_activas = [$Raiz/Slot1, $Raiz/Slot2, $Raiz/Slot3, $Raiz/Slot4]
	for i in slots_activas.size():
		var s: Control = slots_activas[i]
		s.pivot_offset = s.size / 2.0
		s.presionado.connect(func() -> void: habilidad.emit(i))
		if s.has_signal("soltado"):
			s.soltado.connect(func() -> void: habilidad_soltada.emit(i))
		var reloj := Control.new()
		reloj.set_script(RelojSlot)
		reloj.name = "Reloj"
		reloj.mouse_filter = Control.MOUSE_FILTER_IGNORE
		reloj.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		s.add_child(reloj)
		_relojes.append(reloj)
	# las pasivas ya no tienen slots: las aprendidas están siempre puestas (dic 2026)
	if not tactil() and not interfaz_compacta:
		_layout_pc()


## PC: barra de acción estilo MMO abajo al centro (ataque · 4 habilidades), compacta, con la tecla de cada una en
## una pastilla. En celular se queda el botón grande de ataque con las habilidades alrededor, cómodo para el pulgar.
func _layout_pc() -> void:
	if COLMILLOS_PC.get("abajo_centro", false):
		_layout_pc_colmillos()
		return
	const ALTO := 66.0
	const ATAQUE := 80.0
	const SEP := 8.0
	const ABAJO := 16.0
	var piezas: Array = []                  # [nodo, ancho, alto, tecla]
	piezas.append([boton_ataque, ATAQUE, ATAQUE, "Clic"])
	for i in slots_activas.size():
		piezas.append([slots_activas[i], ALTO, ALTO, str(i + 1)])
	var total := 0.0
	for pz in piezas:
		total += float(pz[1]) + SEP
	total -= SEP
	var x := -total / 2.0
	for pz in piezas:
		var n: Control = pz[0]
		var w: float = pz[1]
		var hgt: float = pz[2]
		n.anchor_left = 0.5
		n.anchor_right = 0.5
		n.anchor_top = 1.0
		n.anchor_bottom = 1.0
		n.offset_left = x
		n.offset_right = x + w
		n.offset_bottom = -ABAJO - (ATAQUE - hgt) / 2.0
		n.offset_top = n.offset_bottom - hgt
		n.pivot_offset = Vector2(w, hgt) / 2.0
		if n is TextureRect:
			(n as TextureRect).expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			(n as TextureRect).stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		if pz[3] != "":
			n.add_child(_tecla(pz[3], Vector2(w, hgt), n == boton_ataque))
		x += w + SEP
	# fondo de la barra
	var fondo := Panel.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color("0f1a2cd9")
	st.border_color = Color("c9a86a")
	st.set_border_width_all(2)
	st.border_width_top = 3
	st.set_corner_radius_all(18)
	st.shadow_color = Color(0, 0, 0, 0.35)
	st.shadow_size = 8
	st.shadow_offset = Vector2(0, 3)
	fondo.add_theme_stylebox_override("panel", st)
	fondo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fondo.anchor_left = 0.5
	fondo.anchor_right = 0.5
	fondo.anchor_top = 1.0
	fondo.anchor_bottom = 1.0
	fondo.offset_left = -total / 2.0 - 12.0
	fondo.offset_right = total / 2.0 + 12.0
	fondo.offset_top = -ABAJO - ATAQUE - 8.0
	fondo.offset_bottom = -ABAJO + 8.0
	$Raiz.add_child(fondo)
	$Raiz.move_child(fondo, 0)


## Pastilla con la tecla de un slot de la barra de PC (arriba a la izquierda; "Clic" abajo al centro del ataque).
func _tecla(texto: String, tam: Vector2, es_ataque: bool) -> Control:
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var st := StyleBoxFlat.new()
	st.bg_color = Color("1b2740f2")
	st.border_color = Color("c9a86a")
	st.set_border_width_all(1)
	st.set_corner_radius_all(8)
	st.content_margin_left = 5
	st.content_margin_right = 5
	st.content_margin_top = 0
	st.content_margin_bottom = 0
	p.add_theme_stylebox_override("panel", st)
	var l := Label.new()
	l.text = texto
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", 12 if es_ataque else 13)
	l.add_theme_color_override("font_color", Color(1.0, 0.92, 0.7))
	p.add_child(l)
	if es_ataque:
		p.position = Vector2(tam.x / 2.0 - 15.0, tam.y - 12.0)
	else:
		p.position = Vector2(-3, -5)
	return p


## La UI de progreso usa este objeto (Red.progreso). retrato y raza_clase son para la pestaña de habilidades.
func poner_progreso(p: Progresion, retrato: Texture2D, raza_clase: String, raza_juego := "", sexo_juego := "macho", cara_juego := {}) -> void:
	progreso = p
	_raza_juego = raza_juego
	if colmillos != null and raza_juego != "":
		colmillos.poner_bando(raza_juego)
	_sexo_juego = sexo_juego
	_cara_juego = cara_juego
	_retrato_tex = retrato
	_raza_clase = raza_clase
	if not p.cambio.is_connected(_al_cambiar_progreso):      # se vuelve a llamar cuando cambia de clase
		p.cambio.connect(_al_cambiar_progreso)
	_al_cambiar_progreso()


func _al_cambiar_progreso() -> void:
	if progreso == null:
		return
	boton_progreso.nivel = progreso.nivel
	poner_nivel(progreso.nivel)
	boton_progreso.aviso = progreso.puntos_stat > 0 or progreso.puntos_habilidad > 0
	# lo equipado en los slots (todavía no se lanzan: el lanzamiento y los efectos vienen después)
	for i in slots_activas.size():
		var id: String = progreso.activas[i]
		var tex: Texture2D = TEX_SLOT_VACIO
		if id != "":
			tex = PanelProgreso.icono(str(progreso.habilidad(id).get("icono", "")), "activa")
		slots_activas[i].textura_normal = tex
		slots_activas[i].texture = tex
	if campo != null: campo.barra.actualizar()


## Abre el panel (0 = stats, 1 = habilidades). Mientras está abierto, los controles del HUD no leen toques.
func abrir_progreso(pestana: int = -1) -> void:
	if progreso == null:
		return
	if is_instance_valid(panel_progreso):
		if pestana >= 0:
			panel_progreso.abrir(pestana)
		return
	panel_progreso = Control.new()
	panel_progreso.set_script(PanelProgreso)
	panel_progreso.name = "PanelProgreso"
	panel_progreso.progreso = progreso
	panel_progreso.retrato = _retrato_tex
	panel_progreso.raza_clase = _raza_clase
	panel_progreso.raza_juego = _raza_juego
	panel_progreso.sexo_juego = _sexo_juego
	panel_progreso.cara_juego = _cara_juego
	if pestana < 0:
		pestana = 1 if progreso.puntos_stat == 0 and progreso.puntos_habilidad > 0 else 0
	panel_progreso.abrir(pestana)
	panel_progreso.cerrado.connect(_controles_activos.bind(true))
	_controles_activos(false)
	movimiento.emit(Vector2.ZERO)
	# capa propia, por encima del HUD y de los avisos de región
	var capa := CanvasLayer.new()
	capa.name = "CapaProgreso"
	capa.layer = CAPA_PANEL
	add_child(capa)
	capa.add_child(panel_progreso)
	panel_progreso.cerrado.connect(capa.queue_free)
	Son.ef("ui_abrir")
	panel_progreso.cerrado.connect(func() -> void: Son.ef("ui_cerrar"))


func _controles_activos(si: bool) -> void:
	for n in $Raiz.get_children():
		if n == panel_progreso:
			continue
		n.set_process_input(si)
	joystick.set_process_input(si and tactil())
	if not si and joystick.has_method("_soltar"):
		joystick._soltar()


## Nombre y "Raza · Clase" en el panel. Si no caben juntos en la fila, achica la letra y, si aún no cabe,
## deja solo la clase (la raza ya se ve en el retrato).
const BORDE_DERECHO := 492.0        # px dentro del panel
const SEPARACION := 12.0


func poner_jugador(n: String, c: String) -> void:
	# "Lee  Nv 3": el nivel va en la insignia del retrato y el nombre queda solo
	if "  Nv " in n:
		poner_nivel(int(n.get_slice("  Nv ", 1)))
		n = n.get_slice("  Nv ", 0)
	nombre.text = n
	var ls_n: LabelSettings = nombre.label_settings
	var ls_c: LabelSettings = clase.label_settings
	var ancho_nombre := _ancho(n, ls_n.font_size)
	var libre := BORDE_DERECHO - (nombre.position.x + ancho_nombre) - SEPARACION
	var texto := c
	var tam := 19
	while tam > 15 and _ancho(texto, tam) > libre:
		tam -= 1
	if _ancho(texto, tam) > libre and " · " in c:
		texto = c.get_slice(" · ", 1)
		tam = 19
		while tam > 15 and _ancho(texto, tam) > libre:
			tam -= 1
	var lc := ls_c.duplicate() as LabelSettings
	lc.font_size = tam
	clase.label_settings = lc
	clase.text = texto
	clase.size = Vector2(_ancho(texto, tam) + 2, clase.size.y)
	clase.position.x = BORDE_DERECHO - clase.size.x
	if colmillos != null:
		_colocar_nombre_colmillos()
	if campo != null: campo.ficha.actualizar()


# ------------------------------------------------------------------ ficha del jugador (retrato, vida, maná, experiencia)

const ORO_FICHA := Color("dca656")
const TINTA_FICHA := Color(0.08, 0.06, 0.08)
var _insignia_nivel: Label = null
var _texto_exp: Label = null


## Pule la ficha de arriba a la izquierda (dic 2026): el retrato en su propio marco con el nivel en una
## insignia, y las barras con su rótulo (HP, MP) y el porcentaje de experiencia, más fáciles de leer.
## La placa de fondo, la pista y el daño pendiente de la vida los pone juego3d/astra/interfaz.gd.
func _pulir_ficha() -> void:
	var ficha: Control = $Raiz/PanelJugador
	var ret: TextureRect = $Raiz/PanelJugador/Retrato
	if astra._linea != null:
		astra._linea.visible = false                    # el marco del retrato ya separa la foto de las barras
	# marco del retrato, con un brillo suave detrás del personaje
	var marco := Panel.new()
	marco.name = "MarcoRetrato"
	var e := StyleBoxFlat.new()
	e.bg_color = Color("1a2843")
	e.border_color = ORO_FICHA
	e.set_border_width_all(2)
	e.set_corner_radius_all(14)
	marco.add_theme_stylebox_override("panel", e)
	marco.position = Vector2(10, 8)
	marco.size = Vector2(124, 124)
	marco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var brillo := TextureRect.new()
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.45)
	g.fill_to = Vector2(0.5, 1.0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color("5d80bd", 0.8))
	g.gradient.set_color(1, Color("1a2843", 0.0))
	brillo.texture = g
	brillo.position = Vector2(4, 4)
	brillo.size = Vector2(116, 116)
	brillo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	brillo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	marco.add_child(brillo)
	ficha.add_child(marco)
	ficha.move_child(marco, ret.get_index())
	ret.position = Vector2(12, 8)
	ret.size = Vector2(120, 120)
	# insignia del nivel, colgando del borde de abajo del marco
	var placa := PanelContainer.new()
	placa.name = "InsigniaNivel"
	var pe := StyleBoxFlat.new()
	pe.bg_color = ORO_FICHA
	pe.border_color = Color("fff0c8")
	pe.set_border_width_all(2)
	pe.set_corner_radius_all(11)
	pe.content_margin_left = 10
	pe.content_margin_right = 10
	placa.add_theme_stylebox_override("panel", pe)
	placa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_insignia_nivel = Label.new()
	_insignia_nivel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_insignia_nivel.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_insignia_nivel.add_theme_font_size_override("font_size", 17)
	_insignia_nivel.add_theme_color_override("font_color", Color("2a1a10"))
	_insignia_nivel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	placa.add_child(_insignia_nivel)
	ficha.add_child(placa)
	placa.visible = false
	# barras: misma pista y relleno de siempre, estiradas a su alto real (antes se aplastaban con scale)
	for b in [barra_mana, barra_exp]:
		var tb := b as TextureProgressBar
		tb.scale = Vector2.ONE
		tb.nine_patch_stretch = true
		tb.stretch_margin_left = 12
		tb.stretch_margin_right = 12
	barra_mana.position = Vector2(150, 90)
	barra_mana.size = Vector2(330, 20)
	barra_exp.position = Vector2(150, 117)
	barra_exp.size = Vector2(330, 16)
	astra.mana.position = barra_mana.position + Vector2(0, -1)
	astra.mana.size = Vector2(330, 22)
	astra.mana.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	astra.mana.add_theme_font_size_override("font_size", 15)
	astra.mana.add_theme_color_override("font_outline_color", TINTA_FICHA)
	# brillo arriba de cada barra y su rótulo a la izquierda
	for fila in [[barra_vida, "HP", 15], [barra_mana, "MP", 13], [barra_exp, "", 0]]:
		var b: Control = fila[0]
		var luz := ColorRect.new()
		luz.color = Color(1, 1, 1, 0.13)
		luz.position = b.position + Vector2(10, 3)
		luz.size = Vector2(b.size.x - 20, maxf(2.0, b.size.y * 0.22))
		luz.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ficha.add_child(luz)
		if fila[1] != "":
			var r := Label.new()
			r.text = fila[1]
			r.position = b.position + Vector2(12, -1)
			r.size = Vector2(40, b.size.y + 2)
			r.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			r.add_theme_font_size_override("font_size", fila[2])
			r.add_theme_color_override("font_color", Color("fff3db"))
			r.add_theme_color_override("font_outline_color", TINTA_FICHA)
			r.add_theme_constant_override("outline_size", 4)
			r.mouse_filter = Control.MOUSE_FILTER_IGNORE
			ficha.add_child(r)
	_texto_exp = Label.new()
	_texto_exp.position = barra_exp.position + Vector2(0, -1)
	_texto_exp.size = Vector2(330, 18)
	_texto_exp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_texto_exp.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_texto_exp.add_theme_font_size_override("font_size", 12)
	_texto_exp.add_theme_color_override("font_color", Color("fff3db"))
	_texto_exp.add_theme_color_override("font_outline_color", TINTA_FICHA)
	_texto_exp.add_theme_constant_override("outline_size", 4)
	_texto_exp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ficha.add_child(_texto_exp)
	ficha.move_child(boton_progreso, -1)               # el aviso de puntos queda encima de todo


## Nivel en la insignia del retrato.
func poner_nivel(nivel: int) -> void:
	if campo != null:
		campo.ficha.nivel = nivel
		campo.ficha.actualizar()
	if colmillos != null:
		colmillos.poner_nivel(nivel)
	if _insignia_nivel == null:
		return
	_insignia_nivel.text = "Nv %d" % nivel
	var placa := _insignia_nivel.get_parent() as Control
	placa.visible = nivel > 0
	placa.reset_size()
	placa.position = Vector2(72.0 - placa.size.x / 2.0, 110.0)


func _ancho(t: String, tam: int) -> float:
	var f := nombre.get_theme_default_font()
	return f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x


func poner_retrato(tex: Texture2D) -> void:
	$Raiz/PanelJugador/Retrato.texture = tex
	if campo != null: campo.ficha.actualizar()
	if colmillos != null:
		colmillos.poner_retrato(tex)


var _vida_antes := -1


func poner_vida(actual: int, maximo: int) -> void:
	barra_vida.max_value = maximo
	astra.poner_vida(actual, maximo)
	if _vida_antes >= 0 and actual < _vida_antes:
		# golpe: destello rojo en la barra y el número
		var tw := barra_vida.create_tween()
		barra_vida.modulate = Color(1.6, 0.5, 0.5)
		tw.tween_property(barra_vida, "modulate", Color.WHITE, 0.35)
	_vida_antes = actual
	barra_vida.value = actual
	if campo != null: campo.ficha.actualizar()
	texto_vida.text = "%s / %s" % [_miles(actual), _miles(maximo)]
	if colmillos != null:
		colmillos.poner_vida(actual, maximo)


func poner_mana(actual: int, maximo: int) -> void:
	barra_mana.max_value = maximo
	astra.mana.text = "%d / %d" % [actual, maximo]
	barra_mana.value = actual
	if campo != null: campo.ficha.actualizar()
	if colmillos != null:
		colmillos.poner_mana(actual, maximo)


func poner_exp(actual: int, maximo: int) -> void:
	barra_exp.max_value = maximo
	barra_exp.value = actual
	if campo != null: campo.ficha.actualizar()
	if colmillos != null:
		colmillos.poner_exp(actual, maximo)
	if _texto_exp != null:
		_texto_exp.text = "EXP %d%%" % floori(100.0 * actual / maxi(maximo, 1))


func poner_energia(actual: int, maximo: int) -> void:
	texto_energia.text = "%d/%d" % [actual, maximo]


var _monedas := -1


func poner_monedas(cantidad: int) -> void:
	if _monedas >= 0 and cantidad > _monedas:
		Son.ef("moneda")
	_monedas = cantidad
	texto_monedas.text = _miles(cantidad)


## Aviso chico de botín a la izquierda, bajo los paneles de energía y monedas: las líneas se apilan y se desvanecen.
const BOTIN_LINEAS := 5
var _botin: VBoxContainer = null


const ICONO_ORO := preload("res://arte/hud/icono_moneda.png")
const BOTIN_ICONO := 30                          # lado del ícono del objeto a la izquierda del texto


## icono: el de la cosa que se recibe (oro, material, pieza…); sin ícono queda solo el texto, como antes.
func avisar_botin(texto: String, color: Color, icono: Texture2D = null) -> void:
	if campo != null:
		chat.sistema(texto)
	if _botin == null:
		_botin = VBoxContainer.new()
		_botin.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_botin.position = Vector2(20, _bajo_ficha())
		if campo != null:
			_botin.position = Vector2(285 if tactil() else 248, 155)
			_botin.scale = Vector2.ONE * 0.84
		_botin.add_theme_constant_override("separation", 2)
		$Raiz.add_child(_botin)
	var l := Label.new()
	l.text = texto
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", 22)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.05))
	l.add_theme_constant_override("outline_size", 6)
	var tarjeta := PanelContainer.new()
	tarjeta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var e := StyleBoxFlat.new()
	e.bg_color = Color("0b182be8")
	e.border_color = color
	e.border_width_left = 5
	e.set_corner_radius_all(7)
	e.content_margin_left = 16
	e.content_margin_right = 16
	e.content_margin_top = 6
	e.content_margin_bottom = 6
	tarjeta.add_theme_stylebox_override("panel",e)
	l.add_theme_constant_override("outline_size",2)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = clampf(l.get_theme_default_font().get_string_size(texto,HORIZONTAL_ALIGNMENT_LEFT,-1,22).x+4,160,408)
	if icono != null:
		var fila := HBoxContainer.new()
		fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fila.add_theme_constant_override("separation", 8)
		var ic := TextureRect.new()
		ic.texture = icono
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.custom_minimum_size = Vector2(BOTIN_ICONO, BOTIN_ICONO)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		fila.add_child(ic)
		fila.add_child(l)
		tarjeta.add_child(fila)
		e.content_margin_left = 10
	else:
		tarjeta.add_child(l)
	tarjeta.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_botin.add_child(tarjeta)
	while _botin.get_child_count() > BOTIN_LINEAS:
		var vieja := _botin.get_child(0)
		_botin.remove_child(vieja)
		vieja.queue_free()
	tarjeta.modulate.a = 0.0
	var tw := tarjeta.create_tween()
	tw.tween_property(tarjeta,"modulate:a",1.0,0.12)
	tw.tween_interval(3.0)
	tw.tween_property(tarjeta,"modulate:a",0.0,0.68)
	tw.tween_callback(tarjeta.queue_free)


func poner_dia(es_de_dia: bool) -> void:
	icono_dia_noche.texture = TEX_DIA if es_de_dia else TEX_NOCHE
	texto_dia_noche.text = "Día" if es_de_dia else "Noche"
	if reloj_mundo != null:
		reloj_mundo.es_dia = es_de_dia
		reloj_mundo.queue_redraw()


## Retrato con el personaje tal como está equipado (desnudo si no lleva nada): un visor 3D pequeño.
var _visor_retrato: Node3D = null
var _vp_retrato: SubViewport = null


func poner_retrato_equipo(raza: String, rarezas: Dictionary, sexo := "macho", cara := {}, clase := "") -> void:
	_cara_juego = cara                                    # el panel del personaje muestra la misma
	var ret: TextureRect = $Raiz/PanelJugador/Retrato
	if _vp_retrato == null:
		_vp_retrato = SubViewport.new()
		_vp_retrato.own_world_3d = true
		_vp_retrato.transparent_bg = true
		_vp_retrato.size = Vector2i(240, 240)
		_vp_retrato.render_target_update_mode = SubViewport.UPDATE_ONCE
		add_child(_vp_retrato)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 1.06 if interfaz_compacta else 1.6
		cam.position = Vector3(0.3, 1.94 if interfaz_compacta else 1.58, 4.0)
		cam.rotation = Vector3(-0.12, 0.09, 0)
		_vp_retrato.add_child(cam)
		var luz := DirectionalLight3D.new()
		luz.rotation = Vector3(-0.6, 0.5, 0)
		_vp_retrato.add_child(luz)
		var amb := WorldEnvironment.new()
		amb.environment = Environment.new()
		amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		amb.environment.ambient_light_color = Color(0.75, 0.72, 0.8)
		amb.environment.ambient_light_energy = 0.8
		_vp_retrato.add_child(amb)
		_visor_retrato = Node3D.new()
		_visor_retrato.rotation.y = 0.45
		_vp_retrato.add_child(_visor_retrato)
	for h in _visor_retrato.get_children():
		h.queue_free()
	var cuadros := Razas.cargar_modelos_equipo(raza, _visor_retrato, rarezas, null, sexo, cara, "", clase)
	for i in cuadros.size():
		cuadros[i].visible = i == 0
	ret.texture = _vp_retrato.get_texture()
	if campo != null: campo.ficha.actualizar()
	_vp_retrato.render_target_update_mode = SubViewport.UPDATE_ONCE
	if colmillos != null:
		colmillos.poner_bando(raza)
		colmillos.poner_retrato(ret.texture)


## 1812 -> "1.812" (separador de miles como en la referencia).
static func _miles(n: int) -> String:
	var s := str(absi(n))
	var r := ""
	while s.length() > 3:
		r = "." + s.substr(s.length() - 3) + r
		s = s.substr(0, s.length() - 3)
	return ("-" if n < 0 else "") + s + r


# ------------------------------------------------------------------ Colmillos de Luna (vida y maná, dic 2026)

const ColmillosLuna := preload("res://juego/hud/colmillos_luna.gd")
## Lugar y tamaño de los Colmillos de Luna, por separado para PC y para celular: cambiar uno no mueve el otro.
## pos: esquina de arriba a la izquierda del dibujo (600 x 420) dentro de Raiz; escala: tamaño en pantalla;
## nombre: dónde va el nombre (y la clase bajo él); bajo: dónde empiezan los avisos de botín.
const COLMILLOS_PC := {"abajo_centro": true, "escala": 0.8, "abajo": 14.0, "nombre": Vector2(24, 16), "bajo": 96.0,
		"radio": 184.0, "angulos": [250.0, 305.0, 0.0, 55.0, 110.0], "orejas": false}
const COLMILLOS_CELULAR := {"pos": Vector2(-92, -15), "escala": 0.9, "nombre": Vector2(348, 26), "bajo": 340.0,
		"orejas": false, "detalle_al_tocar": true}
var colmillos: Control = null
var _ficha_colmillos: Control = null


func _colmillos_cfg() -> Dictionary:
	return COLMILLOS_CELULAR if tactil() else COLMILLOS_PC


## Reemplaza la ficha de barras planas por los Colmillos de Luna. La ficha vieja queda escondida y sigue
## recibiendo los valores, así que el resto del juego no cambia.
func _armar_colmillos() -> void:
	var c := _colmillos_cfg()
	var ficha: Control = $Raiz/PanelJugador
	_ficha_colmillos = Control.new()
	_ficha_colmillos.name = "FichaColmillos"
	_ficha_colmillos.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$Raiz.add_child(_ficha_colmillos)
	$Raiz.move_child(_ficha_colmillos, ficha.get_index())
	colmillos = Control.new()
	colmillos.set_script(ColmillosLuna)
	colmillos.name = "ColmillosLuna"
	colmillos.orejas = c.get("orejas", true)
	colmillos.detalle_al_tocar = c.get("detalle_al_tocar", false)
	_ficha_colmillos.add_child(colmillos)
	colmillos.scale = Vector2.ONE * float(c.escala)
	if c.get("abajo_centro", false):
		# PC: abajo al centro, con la barra de habilidades alrededor (ver _layout_pc_colmillos)
		_ficha_colmillos.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		colmillos.anchor_left = 0.5
		colmillos.anchor_right = 0.5
		colmillos.anchor_top = 1.0
		colmillos.anchor_bottom = 1.0
		var s := float(c.escala)
		colmillos.offset_left = -ColmillosLuna.CENTRO.x * s
		colmillos.offset_right = colmillos.offset_left + ColmillosLuna.TAM.x
		colmillos.offset_top = -float(c.abajo) - COLMILLOS_BASE * s
		colmillos.offset_bottom = colmillos.offset_top + ColmillosLuna.TAM.y
	else:
		colmillos.position = c.pos
	colmillos.retrato_tocado.connect(abrir_progreso)
	ficha.visible = false
	nombre.reparent(_ficha_colmillos, false)
	clase.reparent(_ficha_colmillos, false)
	if c.get("abajo_centro", false):
		boton_progreso.reparent(colmillos, false)
		boton_progreso.scale = Vector2.ONE / float(c.escala)
		boton_progreso.position = ColmillosLuna.CENTRO + Vector2(60, -84)
	else:
		boton_progreso.reparent(_ficha_colmillos, false)
		boton_progreso.position = c.pos + (ColmillosLuna.CENTRO + Vector2(72, -72)) * float(c.escala)
	_colocar_nombre_colmillos()
	colmillos.poner_vida(int(barra_vida.value), int(barra_vida.max_value))
	colmillos.poner_mana(int(barra_mana.value), int(barra_mana.max_value))
	colmillos.poner_exp(int(barra_exp.value), int(barra_exp.max_value))
	colmillos.poner_retrato($Raiz/PanelJugador/Retrato.texture)


const COLMILLOS_BASE := 382.0       # px del dibujo desde arriba hasta la base de los colmillos
## Arco de habilidades de PC: arte hecho para radio 184 y ángulos 250/305/0/55/110 (COLMILLOS_PC).
const ARCO_HABILIDADES := preload("res://arte/hud/colmillos/arco_habilidades.png")
const ARCO_TAM := Vector2(580, 390)
const ARCO_CENTRO := Vector2(290, 244)  # centro de los colmillos dentro del arte


## PC con los colmillos abajo al centro: el ataque y las 4 habilidades en un arco alrededor de ellos
## (de abajo a la izquierda, por arriba, hasta abajo a la derecha). Solo PC: el celular no cambia.
func _layout_pc_colmillos() -> void:
	const ALTO := 72.0
	const ATAQUE := 88.0
	var c: Dictionary = COLMILLOS_PC
	var s := float(c.escala)
	var centro_y := -float(c.abajo) - (COLMILLOS_BASE - ColmillosLuna.CENTRO.y) * s
	var piezas: Array = [[boton_ataque, ATAQUE, "Clic"]]
	for i in slots_activas.size():
		piezas.append([slots_activas[i], ALTO, str(i + 1)])
	var angulos: Array = c.angulos
	for k in piezas.size():
		var n: Control = piezas[k][0]
		var w: float = piezas[k][1]
		var a := deg_to_rad(float(angulos[k]))
		var r := float(c.radio)
		var p := Vector2(sin(a) * r, centro_y - cos(a) * r)
		n.anchor_left = 0.5
		n.anchor_right = 0.5
		n.anchor_top = 1.0
		n.anchor_bottom = 1.0
		n.offset_left = p.x - w / 2.0
		n.offset_right = p.x + w / 2.0
		n.offset_top = p.y - w / 2.0
		n.offset_bottom = p.y + w / 2.0
		n.pivot_offset = Vector2(w, w) / 2.0
		if n is TextureRect:
			(n as TextureRect).expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			(n as TextureRect).stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		n.add_child(_tecla(piezas[k][2], Vector2(w, w), n == boton_ataque))
	# arco de piedra con engastes dorados donde va cada habilidad (arte al doble, se muestra a la mitad)
	var arco := TextureRect.new()
	arco.name = "ArcoHabilidades"
	arco.texture = ARCO_HABILIDADES
	arco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arco.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	arco.stretch_mode = TextureRect.STRETCH_SCALE
	arco.anchor_left = 0.5
	arco.anchor_right = 0.5
	arco.anchor_top = 1.0
	arco.anchor_bottom = 1.0
	arco.offset_left = -ARCO_CENTRO.x
	arco.offset_right = ARCO_TAM.x - ARCO_CENTRO.x
	arco.offset_top = centro_y - ARCO_CENTRO.y
	arco.offset_bottom = arco.offset_top + ARCO_TAM.y
	$Raiz.add_child(arco)
	$Raiz.move_child(arco, 0)


## Nombre arriba y la clase debajo, a la derecha del colmillo del maná.
func _colocar_nombre_colmillos() -> void:
	var c := _colmillos_cfg()
	nombre.position = c.nombre
	clase.position = c.nombre + Vector2(2, nombre.size.y + 2)


## Dónde empieza lo que va bajo la ficha del jugador (avisos de botín).
func _bajo_ficha() -> float:
	return float(_colmillos_cfg().bajo) if colmillos != null else 176.0
