extends Node3D
## Demostración sin credenciales, red ni cambios en la partida.
const Fondo := preload("res://juego3d/escenas/fondo_entrada.gd")
const Ciclo := preload("res://juego3d/ambiente/ciclo_dia_noche.gd")
const Clima := preload("res://juego3d/astra/clima.gd")
const Pulso := preload("res://juego3d/astra/pulso.gd")
const Vegetacion := preload("res://juego3d/ambiente/vegetacion_pantano.gd")
const MODOS := ["Atardecer", "Tormenta", "Nieve", "Niebla", "Luna"]
const TIEMPO := ["despejado", "tormenta", "nieve", "niebla", "despejado"]
const FASES := [0.465, 0.21, 0.29, 0.04, 0.74]
const ELEMENTOS := ["fuego", "electrico", "agua", "naturaleza", "oscuridad"]
var isla := Fondo.new()
var ciclo := Ciclo.new()
var clima := Clima.new()
var hud := preload("res://juego/hud/hud.tscn").instantiate()
var botones: Array[Button] = []
var modo := 0
var reloj := 0.0
var elapsed := 0.0
var automatico := true
var siguiente := 1.6
var turno := 0
var ancla := Node3D.new()
var junco := ShaderMaterial.new()
var bot_auto: Button

func _ready() -> void:
	add_child(isla)
	isla.set_process(false)
	ciclo.sol = isla.find_children("*", "DirectionalLight3D", false, false)[0]
	ciclo.ambiente = isla.find_children("*", "WorldEnvironment", false, false)[0]
	ciclo.direccion_solar_actualizada.connect(func(s: Vector3): isla._material_agua.set_shader_parameter("dir_sol", s))
	add_child(ciclo)
	add_child(ancla)
	clima.objetivo = ancla
	clima.ciclo = ciclo
	add_child(clima)
	clima.poner_calidad(1)
	var v := Vegetacion.new()
	var mesh := v._mesh_junco()
	v.free()
	junco.shader = preload("res://juego3d/astra/follaje.gdshader")
	junco.set_shader_parameter("junco", true)
	for c in isla._agua:
		if c.y < 4:
			continue
		for d in [Vector2i.LEFT, Vector2i.RIGHT]:
			var orilla: Vector2i = c + d
			if isla._agua.has(orilla) or not isla._alturas.has(orilla):
				continue
			var mata := MeshInstance3D.new()
			mata.mesh = mesh
			mata.material_override = junco
			mata.position = Vector3(orilla.x + 0.5, isla._alturas[orilla], orilla.y + 0.5)
			mata.scale = Vector3.ONE * 0.68
			add_child(mata)
	add_child(hud)
	for n in hud.get_node("Raiz").get_children():
		if n is CanvasItem and n.name != "PanelJugador" and n != hud.astra:
			n.hide()
	hud.poner_jugador("Nicolás", "Guerrero")
	hud.poner_vida(2000, 2000)
	hud.poner_mana(500, 500)
	hud.poner_exp(65, 100)
	var capa := CanvasLayer.new()
	capa.layer = 10
	add_child(capa)
	var fila := HBoxContainer.new()
	capa.add_child(fila)
	fila.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	fila.grow_horizontal = Control.GROW_DIRECTION_BOTH
	fila.grow_vertical = Control.GROW_DIRECTION_BEGIN
	fila.offset_top = -120
	fila.offset_bottom = -38
	fila.add_theme_constant_override("separation", 12)
	for i in MODOS.size():
		var b := _boton(fila, MODOS[i])
		b.pressed.connect(func(): _elegir(i, false))
		botones.append(b)
	bot_auto = _boton(fila, "Auto")
	bot_auto.pressed.connect(func(): _elegir((modo + 1) % MODOS.size(), true))
	_boton(fila, "Habilidad").pressed.connect(_lanzar)
	_elegir(0, true)
	_process(0)

func _boton(fila: HBoxContainer, texto: String) -> Button:
	var b := Button.new()
	b.text = texto
	b.custom_minimum_size = Vector2(200, 82)
	b.add_theme_font_size_override("font_size", 27)
	for estado in ["normal", "hover", "pressed"]:
		var s := StyleBoxFlat.new()
		s.bg_color = Color("142035f5") if estado == "normal" else Color("37536a")
		s.set_corner_radius_all(14)
		s.set_border_width_all(2)
		s.border_color = Color("d4a761")
		b.add_theme_stylebox_override(estado, s)
	fila.add_child(b)
	return b

func _elegir(i: int, auto: bool) -> void:
	reloj = 0.0
	modo = i
	automatico = auto
	ciclo._fase_fija = FASES[i]
	clima.forzar = TIEMPO[i]
	clima._revisar = 0.0
	clima.intensidad = 0.0
	siguiente = 1.25
	for k in botones.size():
		botones[k].self_modulate = Color("ffcf79") if k == modo else Color.WHITE
	bot_auto.text = "Auto ✓" if automatico else "Auto"

func _lanzar() -> void:
	turno += 1
	var gato := turno % 2 == 1
	var actor := isla._gato if gato else isla._perro
	isla._amagar(isla._modelos_gato if gato else isla._modelos_perro)
	hud.poner_vida(2000 - (turno % 5) * 350, 2000)
	hud.poner_mana(500 - (turno % 5) * 80, 500)
	await get_tree().create_timer(0.22).timeout
	if not is_inside_tree():
		return
	var punto := actor.global_position + Vector3.UP * 0.34
	var ctx := {"escena": self, "desde": punto, "dir": actor.basis.z.normalized(), "punto": punto,
		"mec": {"forma": "circulo", "radio": 1.4}}
	Pulso.lanzar(ctx, ELEMENTOS[modo], 0)

func _process(delta: float) -> void:
	reloj += delta
	if automatico and reloj >= 7.0:
		_elegir((modo + 1) % MODOS.size(), true)
	if reloj >= siguiente:
		siguiente += 2.6
		_lanzar()
	elapsed += delta
	var t := elapsed
	var centro := Vector3(0.5, 3.0, 1.3)
	var distancia := 32.0
	if modo == 1 or modo == 4:
		centro = isla._gato.position + Vector3.UP * 1.65
		distancia = 10.0
	elif modo == 2:
		centro = isla._perro.position + Vector3.UP * 1.5
		distancia = 10.0
	elif modo == 3:
		centro = Vector3(0, 1.75, 5.0)
		distancia = 12.0
	ancla.position = centro
	junco.set_shader_parameter("jugador", Vector3(3.0 * sin(t), 2, 5))
	junco.set_shader_parameter("viento", 0.5 + clima.intensidad)
	var giro := 0.28 * sin(t * 0.52)
	if modo == 1 or modo == 4:
		giro += 0.54
	elif modo == 2:
		giro -= 0.55
	isla.camara.position = centro + Vector3(sin(giro), 0.34, cos(giro)) * distancia
	isla.camara.look_at(centro)
	for actor in [isla._gato, isla._perro]:
		actor.scale.y = 2.2 + 0.03 * sin(t * 2.45)
		for modelo in actor.get_children():
			if modelo.visible:
				for mi in modelo.find_children("*", "MeshInstance3D", true, false):
					mi.material_override.set_shader_parameter("articulacion", Vector3(0.065 * sin(t), 0.04 * cos(t), 0))
