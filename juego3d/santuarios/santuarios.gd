extends CanvasLayer
## Santuarios elementales en el cliente (mazmorras de grupo como las del WoW). Servidor: servidor/modulos/santuarios.lua;
## datos: juego/datos/santuarios.json (herramientas/santuarios.py).
##   - Arma el Círculo de los Elementos (circulo.gd) cuando el jugador se acerca, y apaga los monstruos de su explanada.
##   - Junto a un portal muestra "Entrar"; la ventana dice los jefes, las dificultades (nivel que piden) y cuánto
##     botín queda esta semana en cada una.
##   - Adentro, del tamaño de una mazmorra del WoW (sala.gd arma el plano): fase "tramo" n, los grupos de esbirros
##     (esbirro.gd) del recorrido hasta el jefe n; al limpiarlos se abre su arena y empieza la fase "jefe" n
##     (jefe_santuario.gd, que se presenta cuando alguien llega); al caer se abre la salida y sigue el tramo n + 1.
##     Las vidas las lleva el servidor; cada monstruo lo mueve el cliente del jugador que está más cerca (l /
##     local_ai). Los esbirros solo existen cerca del jugador (CERCA_ESBIRRO). Arriba: santuario, dificultad, jefe
##     n/3 o el tramo, y Salir. Avisa el botín de cada jefe y al terminar vuelve al Círculo.
##   - La sala es otro lugar: al entrar la pantalla funde a negro, el mundo (terreno, clima, sol) se esconde, la
##     cámara usa el cielo de la sala y los botones de las expediciones se apagan; al salir vuelve todo.
##   - Sin servidor (pruebas): se juega igual en local, sin botín.

const Circulo := preload("res://juego3d/santuarios/circulo.gd")
const Sala := preload("res://juego3d/santuarios/sala.gd")
const Jefe := preload("res://juego3d/santuarios/jefe_santuario.gd")
const Esbirro := preload("res://juego3d/santuarios/esbirro.gd")
const HUD := preload("res://juego/hud/hud.gd")
const Son := preload("res://juego3d/audio/son.gd")
const CERCA := 110.0                 # a esta distancia del centro se arma el Círculo
const LEJOS := 140.0                 # y a esta se borra
const SIN_MONSTRUOS := 40.0          # puntos de monstruos apagados alrededor del centro
const ESCALA_JEFE := 1.4             # tamaño de los jefes en la arena (el último, más grande)
const ESCALA_ULTIMO := 1.7

var juego: Node                      # principal3d
var monstruos: Node
var circulo: Node3D = null
var sala: Node3D = null
var estado := {}
var jefe: Node3D = null              # el de la fase "jefe"
var esbirros := {}                   # i (1..n) -> esbirro de la fase "tramo" (solo los que están cerca)
var _presentado := false
var _revisar_en := 0.0             # el jefe de la fase ya hizo su entrada
const CERCA_ESBIRRO := 48.0          # a esta distancia aparece un esbirro
const LEJOS_ESBIRRO := 62.0          # y a esta se borra (si no está peleando)
var _instancia := ""                 # santuario|dificultad|lugar: cambia = otra sala

var _datos := {}
var _capa := Control.new()
var _entrar: Button
var _barra: Button
var _ventana: PanelContainer = null
var _portal := {}
var _bloqueos := {}                  # "s|dif|n" -> true
var _fin_semana := 0
var _secuencia := 0
var _enviar_pos := 0.0
var _t := 0.0
var _tarea := 0.0
var _apagados := false
var _local := false                  # sin servidor
var _negro := ColorRect.new()        # fundido al entrar y al salir
var _aislado := false


func _ready() -> void:
	name = "Santuarios"
	layer = 2
	_datos = Circulo.datos()
	add_child(_capa)
	_capa.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_capa.modulate.a = HUD.OPACIDAD
	_entrar = _boton("", 560, 70)
	_entrar.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_entrar.offset_left = -280
	_entrar.offset_right = 280
	_entrar.offset_top = -380
	_entrar.offset_bottom = -310
	_entrar.pressed.connect(_abrir_ventana)
	_entrar.hide()
	_capa.add_child(_entrar)
	_barra = _boton("", 760, 64)
	_barra.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_barra.offset_left = -380
	_barra.offset_right = 380
	_barra.offset_top = 124
	_barra.offset_bottom = 188
	_barra.pressed.connect(_salir)
	_barra.hide()
	_capa.add_child(_barra)
	_negro.color = Color.BLACK
	_negro.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_negro.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_negro.modulate.a = 0.0
	_negro.hide()
	add_child(_negro)
	Red.santuario.connect(_recibir)


## Fundido desde negro (al llegar a la sala o al volver al mundo).
func _fundido() -> void:
	_negro.show()
	_negro.modulate.a = 1.0
	var tw := create_tween()
	tw.tween_interval(0.25)
	tw.tween_property(_negro, "modulate:a", 0.0, 0.8)
	tw.tween_callback(_negro.hide)


## Esconde (o vuelve a mostrar) el mundo mientras se está en la sala: terreno, clima, sol, el Círculo y los
## botones de las expediciones; la cámara usa el cielo de la sala.
func _aislar(si: bool) -> void:
	if _aislado == si:
		return
	_aislado = si
	var aventura = juego.get("aventura")
	var clima = aventura.get("clima") if aventura != null else null
	var nodos: Array = [juego.mundo, juego.get_node_or_null("Sol"), clima, circulo]
	if clima != null:
		nodos.append(clima.get("vegetacion"))
	for n in nodos:
		if n != null and is_instance_valid(n) and n is Node3D:
			n.visible = not si
	if aventura != null:
		aventura.process_mode = Node.PROCESS_MODE_DISABLED if si else Node.PROCESS_MODE_INHERIT
		var capa_av = aventura.get("capa")
		if capa_av != null:
			capa_av.visible = not si
		var salida_av = aventura.get("salida")
		if si and salida_av != null:
			salida_av.hide()
	juego.camara.environment = sala.ambiente if si and sala != null else null


static func _boton(texto: String, ancho: float, alto: float) -> Button:
	var b := Button.new()
	b.text = texto
	b.custom_minimum_size = Vector2(ancho, alto)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 24)
	for e in ["normal", "hover", "pressed", "disabled"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color("101d31f2") if e == "normal" else (Color("1a2638e0") if e == "disabled" else Color("283c55f7"))
		s.border_color = Color("e8bb70") if e != "disabled" else Color("556478")
		s.set_border_width_all(2)
		s.set_corner_radius_all(11)
		s.content_margin_left = 14
		s.content_margin_right = 14
		b.add_theme_stylebox_override(e, s)
	b.add_theme_color_override("font_disabled_color", Color("8a96a8"))
	return b


# ------------------------------------------------------------------ el Círculo

func _centro_global() -> Vector3:
	var c := Circulo.centro()
	return Vector3(c.x + 0.5, c.y, c.z + 0.5)


func _revisar_circulo() -> void:
	var j: Node3D = juego.jugador
	var d := Vector2(j.global_position.x, j.global_position.z).distance_to(Vector2(_centro_global().x, _centro_global().z))
	if d < CERCA and not is_instance_valid(circulo):
		circulo = Circulo.new()
		juego.add_child(circulo)
		circulo.global_position = _centro_global()
		circulo.construir()
	elif d > LEJOS and is_instance_valid(circulo):
		circulo.queue_free()
		circulo = null
	if not _apagados and monstruos != null and monstruos.get("_puntos") is Array:
		_apagados = true
		var c := Vector2(_centro_global().x, _centro_global().z)
		var puntos: Array = monstruos._puntos
		for i in puntos.size():
			if c.distance_to(Vector2(float(puntos[i].x), float(puntos[i].z))) < SIN_MONSTRUOS:
				monstruos.activos[i] = false
				var vivo = monstruos._vivos.get(i)
				if is_instance_valid(vivo):
					vivo.queue_free()
				monstruos._vivos.erase(i)


func _revisar_portal() -> void:
	if is_instance_valid(_ventana):
		if _portal.is_empty() or not is_instance_valid(circulo) or circulo.portal_cerca(juego.jugador.global_position, 6.0).get("s") != _portal.s:
			_cerrar_ventana()
		return
	var libre: bool = sala == null and not Red.en_batalla and not juego.jugador.ko and not is_instance_valid(_ventana) \
			and not is_instance_valid(juego.hud.panel_progreso) and not is_instance_valid(juego.hud.mapa_completo)
	_portal = circulo.portal_cerca(juego.jugador.global_position) if libre and is_instance_valid(circulo) else {}
	_entrar.visible = not _portal.is_empty()
	if not _portal.is_empty():
		_entrar.text = "Entrar · %s" % str(_portal.datos.nombre)


# ------------------------------------------------------------------ ventana de entrada

func _abrir_ventana() -> void:
	if _portal.is_empty() or is_instance_valid(_ventana):
		return
	if Red.en_mundo and not Red.en_batalla:
		Red.santuario_enviar("bloqueos")
	_armar_ventana()


func _armar_ventana() -> void:
	if is_instance_valid(_ventana):
		_ventana.queue_free()
	var s: Dictionary = _portal.datos
	var indice := int(_portal.s)
	var color := Color(str(s.color))
	_ventana = PanelContainer.new()
	var fondo := StyleBoxFlat.new()
	fondo.bg_color = Color("0d1626f5")
	fondo.border_color = color.lerp(Color("e8bb70"), 0.4)
	fondo.set_border_width_all(3)
	fondo.set_corner_radius_all(18)
	fondo.content_margin_left = 30
	fondo.content_margin_right = 30
	fondo.content_margin_top = 22
	fondo.content_margin_bottom = 22
	fondo.shadow_color = Color(0, 0, 0, 0.5)
	fondo.shadow_size = 14
	_ventana.add_theme_stylebox_override("panel", fondo)
	_ventana.set_anchors_preset(Control.PRESET_CENTER)
	_ventana.custom_minimum_size = Vector2(780, 0)
	_capa.add_child(_ventana)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_ventana.add_child(v)
	v.add_child(_texto(str(s.nombre), 38, color.lightened(0.35)))
	v.add_child(_texto("Santuario de %s · Nv %d · Grupo de hasta %d" % [str(s.nombre_elemento), int(s.nivel),
			int(_datos.salas.max_grupo)], 21, Color("c9d4e4")))
	v.add_child(HSeparator.new())
	for k in s.jefes.size():
		var j: Dictionary = s.jefes[k]
		var t := "%d.  %s, %s  ·  Nv %d" % [k + 1, str(j.nombre), str(j.titulo), int(j.nivel)]
		if bool(j.ultimo):
			t += "  ·  último jefe"
		v.add_child(_texto(t, 21, Color("fff1d2") if bool(j.ultimo) else Color("dfe6f0")))
	v.add_child(HSeparator.new())
	v.add_child(_texto("Elige la dificultad", 24, Color("e8bb70")))
	var nivel: int = Red.progreso.nivel if Red.progreso != null else 1
	for dif in _datos.orden_dificultades:
		var d: Dictionary = _datos.dificultades[dif]
		var pide := mini(int(_datos.nivel_max), int(s.nivel) + int(d.nivel))
		var quedan := 0
		for n in s.jefes.size():
			if not _bloqueos.has("%d|%s|%d" % [indice, dif, n + 1]):
				quedan += 1
		var b := _boton("", 700, 66)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = "%s   ·   Nv %d   ·   Botín: %d de %d jefes   ·   %s" % [str(d.nombre), pide, quedan, s.jefes.size(), str(d.texto)]
		b.add_theme_font_size_override("font_size", 20)
		b.disabled = nivel < pide
		if b.disabled:
			b.text = "%s   ·   Necesitas nivel %d" % [str(d.nombre), pide]
		b.pressed.connect(_entrar_en.bind(indice, str(dif)))
		v.add_child(b)
	var nota := "El botín de cada jefe sale una vez por semana en cada dificultad (se renueva el miércoles)."
	if _fin_semana > 0:
		var falta := maxi(0, _fin_semana - int(Time.get_unix_time_from_system()))
		nota += "  Faltan %d d %d h." % [falta / 86400, (falta % 86400) / 3600]
	nota += "  La experiencia se gana siempre."
	var n := _texto(nota, 18, Color("9fb0c6"))
	n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	n.custom_minimum_size = Vector2(700, 0)
	v.add_child(n)
	var cerrar := _boton("Cerrar", 220, 56)
	cerrar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	cerrar.pressed.connect(_cerrar_ventana)
	v.add_child(cerrar)
	await get_tree().process_frame
	if is_instance_valid(_ventana):
		_ventana.position = (_capa.size - _ventana.size) / 2.0


func _texto(t: String, tam: int, c: Color) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_outline_color", Color(0.03, 0.04, 0.08))
	l.add_theme_constant_override("outline_size", 5)
	return l


func _cerrar_ventana() -> void:
	if is_instance_valid(_ventana):
		_ventana.queue_free()
	_ventana = null


func _entrar_en(indice: int, dif: String) -> void:
	_cerrar_ventana()
	if Red.en_mundo and not Red.en_batalla:
		_local = false
		Red.santuario_enviar("entrar", {"s": indice, "dif": dif})
		return
	# sin servidor: en local, sin botín
	_local = true
	_aplicar(_local_tramo(indice, dif, 1, 1))


# ------------------------------------------------------------------ red

func _recibir(d: Dictionary) -> void:
	if d.has("bloqueos"):
		_bloqueos.clear()
		for k in d.bloqueos:
			_bloqueos[str(k)] = true
		_fin_semana = int(d.get("fin_semana", 0))
		if is_instance_valid(_ventana) and not _portal.is_empty():
			_armar_ventana()
		return
	if d.has("aviso"):
		_aviso(str(d.aviso))
	if d.has("botin"):
		_avisar_botin(d)
	if d.has("completo"):
		var s = _datos.santuarios[int(estado.get("s", 1)) - 1] if not estado.is_empty() else {}
		juego.aviso_region.mostrar("¡Santuario completado!", str(s.get("nombre", "")))
		Son.ef("victoria_jefe")
	if d.has("especial"):
		var e: Dictionary = d.especial
		if sala != null and is_instance_valid(jefe) and int(e.gen) == int(estado.get("gen", -1)):
			jefe.lanzar_especial(int(e.k), Vector3(float(e.x), sala.global_position.y, float(e.z)))
	if d.has("golpe"):
		var g: Dictionary = d.golpe
		var m = _monstruo(int(g.get("i", 0)))
		if sala != null and is_instance_valid(m) and int(g.gen) == int(estado.get("gen", -1)):
			m.golpe_remoto()
	if d.has("salida"):
		_cerrar()
	elif d.has("sala") and not Red.en_batalla and not juego.jugador.ko:
		_aplicar(d)


func _avisar_botin(d: Dictionary) -> void:
	var b: Dictionary = d.botin if d.botin is Dictionary else {}
	if bool(d.get("bloqueado", false)):
		_aviso("%s: ya sacaste su botín esta semana (+%d exp)" % [str(d.get("jefe", "")), int(b.get("exp", 0))])
		return
	_aviso("Botín de %s · +%d exp" % [str(d.get("jefe", "")), int(b.get("exp", 0))])
	if int(b.get("oro", 0)) > 0:
		juego.hud.avisar_botin("+%d de oro" % int(b.oro), Color("ffd58e"), juego.hud.ICONO_ORO)
	for it in b.get("items", []):
		var id := str(it.id)
		juego.hud.avisar_botin("%d× %s" % [int(it.n), str(Progresion.cosa(id).get("nombre", id))], Color("cfe8ff"),
				Progresion.icono(id))
	if b.has("pieza"):
		var id := str(b.pieza)
		juego.hud.avisar_botin("¡%s!" % str(Progresion.cosa(id).get("nombre", id)), Color("ffb84d"), Progresion.icono(id))
		Son.ef("botin_epico")


func _aviso(t: String) -> void:
	juego.hud.avisar_botin(t, Color("ffd58e"))


# ------------------------------------------------------------------ la sala

## El monstruo i de la fase: 0 el jefe, 1..n un esbirro.
func _monstruo(i: int) -> Node3D:
	if i == 0:
		return jefe if is_instance_valid(jefe) else null
	var m = esbirros.get(i)
	return m if is_instance_valid(m) else null


func _aplicar(d: Dictionary) -> void:
	if not estado.is_empty() and int(d.gen) < int(estado.gen):
		return
	var s: Dictionary = _datos.santuarios[int(d.s) - 1]
	var j = juego.jugador
	var n := int(d.sala)
	var fase := str(d.get("fase", "tramo"))
	var clave := "%s|%s|%s|%s" % [d.s, d.dif, d.cx, d.cz]
	var nueva_sala := sala == null or clave != _instancia
	var nueva_fase := nueva_sala or int(estado.get("gen", -1)) != int(d.gen)
	estado = d
	if nueva_sala:
		_instancia = clave
		if not j.has_meta("regreso_santuario"):
			j.set_meta("regreso_santuario", j.global_position)
			if j.montura != "":
				j.desmontar()
		if sala != null:
			sala.free()
		jefe = null
		esbirros.clear()
		sala = Sala.new()
		juego.add_child(sala)
		sala.global_position = Vector3(float(d.cx), float(_datos.salas.y), float(d.cz))
		sala.construir(s)
		_aislar(true)
		juego.camara.environment = sala.ambiente
		_fundido()
		juego.aviso_region.mostrar(str(s.nombre), str(_datos.dificultades[str(d.dif)].nombre))
		if juego.lanzador:
			juego.lanzador.mundo = sala
		j.colocar(sala.global_position + sala.inicio(fase, n))
		if juego.camara.objetivo == j:
			juego.camara.global_position = juego.camara._destino()
		if is_instance_valid(juego.hud.minimapa):
			juego.hud.minimapa.sala = sala.foco
		_cerrar_ventana()
		_entrar.hide()
		_enviar_pos = 0.0
	# puertas: E<k> (entrada a la arena k) abierta si el tramo k ya se limpió; S<k> (salida) si el jefe k cayó
	for k in range(1, s.jefes.size() + 1):
		sala.poner_puerta("E%d" % k, k < n or (k == n and fase == "jefe"), not nueva_sala)
		sala.poner_puerta("S%d" % k, k < n, not nueva_sala)
	if nueva_fase:
		_nueva_fase(d, s, n, fase, nueva_sala)
	# texto de arriba
	var dif: Dictionary = _datos.dificultades[str(d.dif)]
	var texto := "%s  ·  %s  ·  " % [str(s.nombre), str(dif.nombre)]
	if bool(d.get("fin", false)):
		texto += "¡Completado!"
	elif fase == "tramo":
		var quedan := 0
		for e in d.get("esbirros", []):
			if int(e.hp) > 0:
				quedan += 1
		texto += "Camino al jefe %d  ·  Esbirros: %d" % [n, quedan]
	else:
		texto += "Jefe %d / %d" % [n, s.jefes.size()]
	_barra.text = texto + "    ·    Salir"
	_barra.show()
	_revisar_esbirros()
	if _local:
		return
	# vidas, posiciones y quién mueve cada monstruo (el servidor)
	if is_instance_valid(jefe) and fase == "jefe":
		var era_replica: bool = jefe.replica
		jefe.aplicar_red(d)
		if era_replica and not jefe.replica and jefe.vida > 0 and _cerca(jefe, 14.0):
			jefe._empezar_caza()
	if fase == "tramo":
		var lista: Array = d.get("esbirros", [])
		for i in esbirros:
			var m = esbirros[i]
			if is_instance_valid(m) and i - 1 < lista.size():
				var e: Dictionary = lista[i - 1]
				m.aplicar_red({"gen": d.gen, "hp": e.hp, "x": e.x, "z": e.z, "local_ai": bool(e.get("l", false))})


func _cerca(m: Node3D, r: float) -> bool:
	return m.global_position.distance_to(juego.jugador.global_position) < r


## Cambió la fase: se van los monstruos que quedaban vivos y aparecen los nuevos (los esbirros, al acercarse).
func _nueva_fase(d: Dictionary, s: Dictionary, n: int, fase: String, nueva_sala: bool) -> void:
	if is_instance_valid(jefe) and jefe.vida > 0:
		jefe.queue_free()
	for m in esbirros.values():
		if is_instance_valid(m) and m.vida > 0:
			m.queue_free()
	jefe = null
	esbirros.clear()
	sala.enemigo = null
	sala.foco.enemigo = null
	_presentado = false
	var gen := int(d.gen)
	if fase == "jefe" and not bool(d.get("fin", false)):
		var m := Jefe.new()
		_preparar(m)
		m.preparar(_ficha(s, n, str(d.dif)), Vector3(float(d.x), sala.global_position.y, float(d.z)))
		jefe = m
		sala.enemigo = m
		sala.foco.enemigo = m
		if _local:
			m.derrotado.connect(_derrota_local.bind(0))
		else:
			m.impacto_sala = _impacto.bind(0, gen)
			m.al_especial = _especial.bind(gen)
			m.al_golpe = _golpe.bind(0, gen)
		if not nueva_sala:
			_aviso("¡Se abrió la arena de %s!" % str(s.jefes[n - 1].nombre))
	elif fase == "tramo" and not nueva_sala:
		_aviso("¡Se abrió la salida! Sigue el camino hacia el jefe %d" % n)


## Esbirros que existen: los vivos a menos de CERCA_ESBIRRO del jugador; se borran los que quedan lejos sin pelear.
## El jefe hace su entrada cuando el jugador llega a su arena.
func _revisar_esbirros() -> void:
	if sala == null or estado.is_empty():
		return
	var j: Node3D = juego.jugador
	var n := int(estado.sala)
	if str(estado.get("fase", "")) == "jefe" and is_instance_valid(jefe) and not _presentado:
		var a: Dictionary = sala.plano.arenas[n - 1]
		var c := sala.global_position + Vector3(float(a.x), 0, float(a.z))
		if Vector2(j.global_position.x - c.x, j.global_position.z - c.z).length() < float(a.r) + 2.0:
			_presentado = true
			jefe.presentar()
			if juego.hud.get("astra") != null:
				juego.hud.astra.enfocar(jefe, 0)
	if str(estado.get("fase", "")) != "tramo":
		return
	var s: Dictionary = _datos.santuarios[int(estado.s) - 1]
	var tramo: Dictionary = s.plano.tramos[n - 1]
	var lista: Array = estado.get("esbirros", [])
	var gen := int(estado.gen)
	for k in lista.size():
		var i := k + 1
		var e: Dictionary = lista[k]
		var pos := Vector3(float(e.x), sala.global_position.y, float(e.z))
		var dist := Vector2(pos.x - j.global_position.x, pos.z - j.global_position.z).length()
		var m = esbirros.get(i)
		if is_instance_valid(m):
			if dist > LEJOS_ESBIRRO and m.vida > 0 and m.get("_estado") != "caza":
				m.queue_free()
				esbirros.erase(i)
			continue
		esbirros.erase(i)
		if int(e.hp) <= 0 or dist > CERCA_ESBIRRO:
			continue
		var nuevo := Esbirro.new()
		_preparar(nuevo)
		var ficha := _ficha_esbirro(str(e.tipo), tramo, str(estado.dif))
		ficha.vida = int(e.maximo)
		nuevo.preparar(ficha, pos)
		nuevo.vida = float(e.hp)
		esbirros[i] = nuevo
		if _local:
			nuevo.derrotado.connect(_derrota_local.bind(i))
		else:
			nuevo.impacto_sala = _impacto.bind(i, gen)
			nuevo.al_golpe = _golpe.bind(i, gen)
			nuevo.aplicar_red({"gen": gen, "hp": e.hp, "x": e.x, "z": e.z, "local_ai": bool(e.get("l", false))})


func _preparar(m: Node3D) -> void:
	m.mundo = sala
	m.jugador = juego.jugador
	m.capa = monstruos.capa
	sala.add_child(m)


## Lo que necesita monstruo3d de un jefe del santuario, con la dificultad aplicada.
func _ficha(s: Dictionary, n: int, dif: String) -> Dictionary:
	var j: Dictionary = s.jefes[n - 1]
	var d: Dictionary = _datos.dificultades[dif]
	var ataque := int(round(float(j.ataque) * float(d.ataque)))
	var escala := ESCALA_ULTIMO if bool(j.ultimo) else ESCALA_JEFE        # en la arena se ven más imponentes
	return {"id": str(j.id), "jefe": str(j.id), "nombre": str(j.nombre), "nivel": int(j.nivel), "rango": "jefe",
		"agresivo": true, "velocidad": float(j.velocidad), "alto": float(j.alto) * escala, "escala": escala,
		"radio": float(j.radio) * escala, "alcance": float(j.radio) * escala + 1.6,
		"enfriamiento": float(j.enfriamiento), "reaparece": 0,
		"vida": int(round(float(j.vida) * float(d.vida))), "ataque": ataque, "ataque_especial": int(ataque * 1.6),
		"exp": int(j.exp), "elemento": str(s.elemento), "especial_cada": float(j.especial_cada)}


## Un esbirro: el modelo y el tono del monstruo de monstruos.json, con la fuerza del tramo y la dificultad.
func _ficha_esbirro(tipo: String, tramo: Dictionary, dif: String) -> Dictionary:
	var base: Dictionary = monstruos._datos.get(tipo, {}).duplicate()
	var d: Dictionary = _datos.dificultades[dif]
	base.nivel = int(tramo.nivel)
	base.vida = int(round(float(tramo.vida) * float(d.vida)))
	base.ataque = int(round(float(tramo.ataque) * float(d.ataque)))
	base.exp = int(tramo.exp)
	base.agresivo = true
	base.rango = "normal"
	base.escala = float(base.get("escala", 1.0)) * 1.25
	return base


func _impacto(danio: int, i: int, gen: int) -> void:
	if estado.is_empty() or gen != int(estado.gen) or juego.jugador.ko:
		return
	_secuencia += 1
	Red.santuario_enviar("impacto", {"gen": gen, "i": i, "dano": danio, "seq": _secuencia})


func _especial(k: int, x: float, z: float, gen: int) -> void:
	if gen == int(estado.get("gen", -1)):
		Red.santuario_enviar("especial", {"gen": gen, "k": k, "x": x, "z": z})


func _golpe(i: int, gen: int) -> void:
	if gen == int(estado.get("gen", -1)):
		Red.santuario_enviar("golpe", {"gen": gen, "i": i})


# ------------------------------------------------------------------ sin servidor (pruebas)

func _local_tramo(indice: int, dif: String, n: int, gen: int) -> Dictionary:
	var s: Dictionary = _datos.santuarios[indice - 1]
	var t: Dictionary = s.plano.tramos[n - 1]
	var vida := int(float(t.vida) * float(_datos.dificultades[dif].vida))
	var lista := []
	for e in t.esbirros:
		lista.append({"tipo": e.tipo, "hp": vida, "maximo": vida, "x": float(_datos.salas.x) + float(e.x),
			"z": float(_datos.salas.z) + float(e.z), "l": true})
	return {"v": 1, "s": indice, "dif": dif, "sala": n, "fase": "tramo", "gen": gen, "esbirros": lista,
		"cx": float(_datos.salas.x), "cz": float(_datos.salas.z), "local_ai": true, "miembros": 1}


func _local_jefe(indice: int, dif: String, n: int, gen: int) -> Dictionary:
	var s: Dictionary = _datos.santuarios[indice - 1]
	var vm := int(float(s.jefes[n - 1].vida) * float(_datos.dificultades[dif].vida))
	var a: Dictionary = s.plano.arenas[n - 1]
	return {"v": 1, "s": indice, "dif": dif, "sala": n, "fase": "jefe", "hp": vm, "maximo": vm, "gen": gen,
		"cx": float(_datos.salas.x), "cz": float(_datos.salas.z), "x": float(_datos.salas.x) + float(a.x),
		"z": float(_datos.salas.z) + float(a.z), "local_ai": true, "miembros": 1}


func _derrota_local(_m: Node3D, i: int) -> void:
	await get_tree().create_timer(1.5).timeout
	if sala == null or estado.is_empty():
		return
	var s: Dictionary = _datos.santuarios[int(estado.s) - 1]
	var n := int(estado.sala)
	if i == 0:
		if n >= s.jefes.size():
			juego.aviso_region.mostrar("¡Santuario completado!", str(s.nombre))
			await get_tree().create_timer(4.0).timeout
			_cerrar()
			return
		_aplicar(_local_tramo(int(estado.s), str(estado.dif), n + 1, int(estado.gen) + 1))
		return
	var lista: Array = estado.get("esbirros", [])
	if i - 1 < lista.size():
		lista[i - 1].hp = 0
	for e in lista:
		if int(e.hp) > 0:
			_aplicar(estado)
			return
	_aplicar(_local_jefe(int(estado.s), str(estado.dif), n, int(estado.gen) + 1))


func _salir() -> void:
	if not _local and Red.en_mundo and not Red.en_batalla:
		Red.santuario_enviar("salir")
	_cerrar()


func _cerrar() -> void:
	if sala != null:
		var j = juego.jugador
		if juego.lanzador:
			juego.lanzador.mundo = juego.mundo
		if j.has_meta("regreso_santuario"):
			if not j.ko:
				j.colocar(j.get_meta("regreso_santuario"))
				if juego.camara.objetivo == j:
					juego.camara.global_position = juego.camara._destino()
			j.remove_meta("regreso_santuario")
		if is_instance_valid(juego.hud.minimapa):
			juego.hud.minimapa.sala = null
		_aislar(false)
		sala.free()
		sala = null
		_fundido()
	jefe = null
	esbirros.clear()
	_instancia = ""
	estado = {}
	_local = false
	_barra.hide()


## Que no se salga de la arena, y el dueño del jefe manda dónde está.
func _limites() -> void:
	var j = juego.jugador
	if j.ko:
		if _local:
			_cerrar()
		return
	_barra.visible = not is_instance_valid(juego.hud.panel_progreso) and not is_instance_valid(juego.hud.mapa_completo)
	var pos: Vector3 = j.global_position - sala.global_position
	if pos.y < -2.0 or pos.y > 16.0 or not (sala.pisable(pos.x, pos.z) or sala.pisable(pos.x + 1, pos.z)
			or sala.pisable(pos.x - 1, pos.z) or sala.pisable(pos.x, pos.z + 1) or sala.pisable(pos.x, pos.z - 1)):
		# se cayó o se salió: vuelve al comienzo de donde va el grupo
		j.colocar(sala.global_position + sala.inicio(str(estado.get("fase", "tramo")), int(estado.get("sala", 1))))
	sala.foco.global_position = j.global_position
	if not _local and Red.en_mundo and _t >= _enviar_pos:
		_enviar_pos = _t + 0.18
		var l := []
		for i in [0] + esbirros.keys():
			var m = _monstruo(i)
			if m != null and not m.replica and m.vida > 0:
				l.append({"i": i, "x": snappedf(m.global_position.x, 0.01), "z": snappedf(m.global_position.z, 0.01)})
		if not l.is_empty():
			Red.santuario_enviar("posicion", {"gen": estado.gen, "l": l})
	if _t >= _revisar_en:
		_revisar_en = _t + 0.3
		_revisar_esbirros()


func _process(delta: float) -> void:
	_t += delta
	if sala != null:
		_limites()
		if Red.en_batalla or (not _local and not Red.en_mundo):
			_cerrar()
		return
	_tarea -= delta
	if _tarea > 0.0:
		return
	_tarea = 0.25
	if Red.en_batalla:
		_entrar.hide()
		return
	_revisar_circulo()
	_revisar_portal()
