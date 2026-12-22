extends Control
## Panel de Bendiciones de aventura. El servidor es el único que decide los minutos,
## las recompensas y los consumibles. Este HUD solo consulta y muestra su estado.
const MODOS := {
	"ninguna": "Pausar · ×1",
	"experiencia": "EXP ×2",
	"farmeo": "Botín ×2",
	"equilibrado": "Equilibrado ×1,5",
	"cartas": "Cartas ×1,25",
}
const NOMBRES := {
	"ninguna": "Normal",
	"experiencia": "Experiencia",
	"farmeo": "Farmeo",
	"equilibrado": "Equilibrado",
	"cartas": "Cazador de cartas",
}
const DORADO := Color(0.95, 0.78, 0.41)
const VERDE := Color(0.66, 0.95, 0.69)
var estado: Dictionary = {}
var entrada: Button
var panel: PanelContainer
var titulo: Label
var reloj: Label
var nota: Label
var metas: Label
var aviso: Label
var reclamar: Button
var consumir15: Button
var consumir30: Button
var modos: Dictionary = {}
var consultado := false
var _estado_personaje := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	entrada = _boton("Bendiciones · ×1")
	entrada.position = Vector2(size.x * 0.5 - 145.0, 12)
	entrada.size = Vector2(290, 48)
	entrada.tooltip_text = "Bendiciones de aventura; el farmeo base nunca se agota"
	entrada.pressed.connect(_abrir)
	add_child(entrada)
	panel = PanelContainer.new()
	panel.position = Vector2(maxf(12, size.x * 0.5 - 265.0), 68)
	panel.custom_minimum_size = Vector2(530, 0)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	var estilo := StyleBoxFlat.new()
	estilo.bg_color = Color(0.055, 0.065, 0.09, 0.98)
	estilo.border_color = DORADO
	estilo.set_border_width_all(2)
	estilo.set_corner_radius_all(10)
	estilo.content_margin_left = 22
	estilo.content_margin_right = 22
	estilo.content_margin_top = 18
	estilo.content_margin_bottom = 18
	panel.add_theme_stylebox_override("panel", estilo)
	add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 11)
	panel.add_child(v)
	var cab := HBoxContainer.new()
	v.add_child(cab)
	titulo = _etiqueta("Bendiciones de aventura", 26, DORADO)
	titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cab.add_child(titulo)
	var cerrar := _boton("Cerrar")
	cerrar.custom_minimum_size = Vector2(90, 40)
	cerrar.pressed.connect(func() -> void: panel.hide())
	cab.add_child(cerrar)
	reloj = _etiqueta("Consultando al servidor…", 26, VERDE)
	v.add_child(reloj)
	nota = _etiqueta("Rates normales ×1 sin límite", 18, Color(0.82, 0.88, 0.94))
	nota.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(nota)
	var rejilla := GridContainer.new()
	rejilla.columns = 2
	rejilla.add_theme_constant_override("h_separation", 8)
	rejilla.add_theme_constant_override("v_separation", 8)
	v.add_child(rejilla)
	for id in MODOS:
		var b := _boton(MODOS[id])
		b.toggle_mode = true
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(_seleccionar.bind(id))
		rejilla.add_child(b)
		modos[id] = b
	var regla := HSeparator.new()
	v.add_child(regla)
	metas = _etiqueta("Metas opcionales de caza", 19, Color.WHITE)
	metas.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(metas)
	reclamar = _boton("Reclamar premios pendientes")
	reclamar.pressed.connect(func() -> void: Red.bendicion_enviar("reclamar"))
	v.add_child(reclamar)
	var consumibles := HBoxContainer.new()
	consumibles.add_theme_constant_override("separation", 8)
	v.add_child(consumibles)
	consumir15 = _boton("+15 min (0)")
	consumir30 = _boton("+30 min (0)")
	for b in [consumir15, consumir30]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		consumibles.add_child(b)
	consumir15.pressed.connect(_usar.bind("bendicion_15"))
	consumir30.pressed.connect(_usar.bind("bendicion_30"))
	aviso = _etiqueta("", 18, DORADO)
	aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(aviso)
	panel.hide()
	resized.connect(_reubicar)
	_reubicar()
	Red.bendicion_estado.connect(actualizar)
	_refrescar()


func _reubicar() -> void:
	entrada.position = Vector2(maxf(12, size.x * 0.5 - 145.0), 12)
	panel.position = Vector2(maxf(12, size.x * 0.5 - 265.0), 68)


func _boton(t: String) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(140, 42)
	b.add_theme_font_size_override("font_size", 20)
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return b


func _etiqueta(t: String, puntos: int, color: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", puntos)
	l.add_theme_color_override("font_color", color)
	return l


func _abrir() -> void:
	panel.visible = not panel.visible
	if panel.visible:
		if Red.en_mundo and not Red.en_batalla:
			Red.bendicion_enviar("estado")
		_refrescar()


func _seleccionar(id: String) -> void:
	# No predecir el cambio local: si el servidor lo rechaza, se conserva el modo real.
	Red.bendicion_enviar("modo", {"modo": id})
	_refrescar()


func _usar(id: String) -> void:
	Red.bendicion_enviar("usar", {"id": id})


func _tiempo(s: int) -> String:
	return "%02d:%02d:%02d" % [floori(float(s) / 3600), floori(float(s % 3600) / 60), s % 60]


func actualizar(d: Dictionary) -> void:
	estado = d.duplicate()
	consultado = true
	_estado_personaje = str(d.get("personaje", ""))
	if not str(d.get("aviso", "")).is_empty():
		aviso.text = str(d["aviso"])
	_refrescar()


func _process(_delta: float) -> void:
	var online: bool = Red.en_mundo and not Red.en_batalla
	var personaje := str(Red.personaje.get("nombre", ""))
	if not online:
		if consultado or not estado.is_empty():
			consultado = false
			estado.clear()
			_refrescar()
		return
	if not consultado or (_estado_personaje != "" and personaje != "" and _estado_personaje != personaje):
		consultado = true
		_estado_personaje = personaje
		estado.clear()
		Red.bendicion_enviar("estado")
		_refrescar()
	if panel.visible:
		_consumibles()


func _consumibles() -> void:
	var disponible := int(estado.get("segundos", 0))
	var cap := int(estado.get("maximo", 10800))
	var n15: int = Red.progreso.cuantos("bendicion_15") if Red.progreso != null else 0
	var n30: int = Red.progreso.cuantos("bendicion_30") if Red.progreso != null else 0
	consumir15.text = "+15 min (%d)" % n15
	consumir30.text = "+30 min (%d)" % n30
	consumir15.disabled = estado.is_empty() or n15 <= 0 or disponible + 900 > cap
	consumir30.disabled = estado.is_empty() or n30 <= 0 or disponible + 1800 > cap


func _refrescar() -> void:
	if not is_instance_valid(entrada) or not is_instance_valid(panel):
		return
	var disponible := int(estado.get("segundos", 0))
	var cap := int(estado.get("maximo", 10800))
	var modo := str(estado.get("modo", "ninguna"))
	var activo := bool(estado.get("activo", false))
	var cazando := bool(estado.get("cazando", false))
	var online: bool = Red.en_mundo and not Red.en_batalla
	entrada.text = "%s · %s" % [NOMBRES.get(modo, "Normal"), _tiempo(disponible)] if online and not estado.is_empty() else "Bendiciones · ×1"
	entrada.modulate = VERDE if activo else (DORADO if disponible > 0 else Color.WHITE)
	reloj.text = "%s / %s" % [_tiempo(disponible), _tiempo(cap)] if not estado.is_empty() else ("Consultando al servidor…" if online else "Sin conexión · rates ×1")
	nota.text = "Base ×1 siempre. %s\nRenovación diaria 05:00 UTC." % ("Bendición gastándose en combate." if activo else ("Cambia de modo al terminar la pelea." if cazando else "Activa o pausa cuando quieras."))
	metas.text = "Misión diaria: %d/%d (15 min)%s\nLogro semanal: %d/%d (30 min)%s" % [
		int(estado.get("diarias", 0)), int(estado.get("objetivo_diario", 30)), " ✓" if estado.get("diario_cobrado", false) else "",
		int(estado.get("semanales", 0)), int(estado.get("objetivo_semanal", 200)), " ✓" if estado.get("semanal_cobrado", false) else "",
	]
	for id in modos:
		var b: Button = modos[id]
		b.set_pressed_no_signal(id == modo)
		b.disabled = not online or estado.is_empty() or (cazando and id != modo) or (id != "ninguna" and disponible <= 0)
	reclamar.disabled = not online or int(estado.get("pendientes", 0)) <= 0
	_consumibles()
