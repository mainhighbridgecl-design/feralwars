"""Proyecto de Godot listo (y su .zip) del Erizo Espadachín (107), con su costurero de escenario y un rival de práctica.

Erizo_Espadachin/ : project.godot, Visor.tscn y visor.gd (menú de acciones, pausa, cámara lenta, camina de verdad alrededor del ruedo),
Actor.tscn, sonido.gd, Erizo_Espadachin.glb, Costurero.glb, audio/ (un sonido por acción) y LEEME.txt.

Uso: python3 herramientas/erizo_espadachin_paquete.py <erizo.glb> <costurero.glb> <carpeta con los wav> <salida.zip> [video.mp4]
"""
import os, shutil, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import erizo_espadachin_clips as ec

AVANCE = {'Caminar': .39, 'Correr': 1.70, 'Rodar': 3.10}                     # m/s, medido con revisar_movimiento.py --pies PieD,PieI --piso 0.06
#          acción, segundos, bucle, qué hace
ACCIONES = [('Idle', ec.T_IDLE, 'bucle', 'quieto, en jarra: mira de reojo y se acomoda la capa'), ('Vigilar', ec.T_VIG, 'bucle', 'la aguja al hombro y la mano en la perilla: estudia el horizonte'), ('Atusar_bigote', ec.T_ATU_B, '', 'se enrosca el bigote y le brilla'),
            ('Pulir_aguja', ec.T_PUL, '', 'le echa vaho a la aguja, la pule y se mira en ella'), ('Zurcir_capa', ec.T_ZUR, '', 'remienda la capa con la espada'), ('Practicar', ec.T_PRA, '', 'estocadas al aire hasta que tropieza y disimula'), ('Saludo', ec.T_SAL, '', 'se saca el dedal y hace la reverencia antes del duelo'),
            ('Caminar', ec.T_CAM, 'bucle', 'desfila'), ('Correr', ec.T_COR, 'bucle', 'carga con la aguja por delante'), ('Sorpresa', ec.T_SOR, '', 'te vio: se le paran las púas y desenvaina; termina en Guardia'), ('Guardia', ec.T_GUA, 'bucle', 'en guardia, dando saltitos'),
            ('Estocada', ec.T_EST, '', 'pega a los %.2f s' % ec.G_EST), ('Triple_estocada', ec.T_TRI, '', 'cara, pies y medio: pega a los %.2f, %.2f y %.2f s' % (ec.G_TR1, ec.G_TR2, ec.G_TR3)), ('Tajo_doble', ec.T_TAJ, '', 'pega a los %.2f y %.2f s' % (ec.G_TA1, ec.G_TA2)),
            ('Giro_de_capa', ec.T_GIR, '', 'golpe en círculo: pega desde los %.2f s' % ec.G_GIR), ('Golpe_de_boton', ec.T_BOT, '', 'el escudazo: pega a los %.2f s' % ec.G_BOT), ('Lanzar_alfileres', ec.T_LAN, '', 'tres alfileres en abanico: salen a los %.2f s' % ec.G_LAN), ('Erizarse', ec.T_ERI, '', 'dispara púas alrededor a los %.2f s' % ec.G_ERI),
            ('Hacerse_bola', ec.T_HAC, '', 'se enrolla; sigue con Rodar'), ('Rodar', ec.T_ROD, 'bucle', 'la rueda de púas'), ('Salir_de_bola', ec.T_SAB, '', 'choca, rebota y cae parado en guardia'), ('Parada', ec.T_PAR, '', 'desvía un golpe a los %.2f s' % ec.G_PAR), ('Ole', ec.T_OLE, '', 'esquiva con una pirueta y taconea'),
            ('Impacto', ec.T_IMP, '', 'le pegan'), ('Impacto_fuerte', ec.T_FUE, '', 'cae de espaldas y queda clavado en sus propias púas'), ('Aturdido', ec.T_ATU, 'bucle', 've estrellas'), ('Victoria', ec.T_VIC, '', 'borda una E en el aire'),
            ('Muerte', ec.T_MUE, '', 'agoniza como en el teatro; sigue con Derrotado'), ('Derrotado', ec.T_DER, 'bucle', 'tirado, con una pluma en la nariz'), ('Aparecer', ec.T_APA, '', 'cae hecho bola y se desenrolla')]
SIGUE = {'Sorpresa': 'Guardia', 'Hacerse_bola': 'Rodar', 'Muerte': 'Derrotado', **{a: 'Guardia' for a in ('Estocada', 'Triple_estocada', 'Tajo_doble', 'Giro_de_capa', 'Golpe_de_boton', 'Lanzar_alfileres', 'Erizarse', 'Salir_de_bola', 'Parada', 'Ole', 'Impacto', 'Impacto_fuerte')}}
#          a qué distancia se para el rival y en qué segundos recibe (negativo: ataca él)
RIVAL = {'Guardia': (1.10, []), 'Sorpresa': (1.10, []), 'Parada': (1.10, [-.04]), 'Ole': (1.10, [-.10]), 'Impacto': (1.10, [-.01]), 'Impacto_fuerte': (1.10, [-.01]), 'Estocada': (1.10, [ec.G_EST]), 'Triple_estocada': (1.10, [ec.G_TR1, ec.G_TR2, ec.G_TR3]), 'Tajo_doble': (1.00, [ec.G_TA1, ec.G_TA2]), 'Giro_de_capa': (.96, [ec.G_GIR, ec.G_GIR + .22]), 'Golpe_de_boton': (.62, [ec.G_BOT]), 'Lanzar_alfileres': (1.30, [.77]), 'Erizarse': (.92, [ec.G_ERI + .06]), 'Hacerse_bola': (.40, []), 'Salir_de_bola': (.40, [.01])}

PROYECTO = '''config_version=5
[application]
config/name="Erizo espadachín"
run/main_scene="res://Visor.tscn"
[display]
window/size/viewport_width=1280
window/size/viewport_height=720
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
anti_aliasing/quality/msaa_3d=2
'''
ACTOR = '''[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://sonido.gd" id="1"]
[ext_resource type="PackedScene" path="res://Erizo_Espadachin.glb" id="2"]

[node name="ErizoEspadachin" type="Node3D"]
script = ExtResource("1")

[node name="Modelo" parent="." instance=ExtResource("2")]

[node name="Voz" type="AudioStreamPlayer3D" parent="."]
position = Vector3(0, 0.4, 0)
unit_size = 2.0
max_distance = 28.0
volume_db = -4.0
'''
VISOR_T = '''[gd_scene load_steps=4 format=3]

[ext_resource path="res://visor.gd" type="Script" id="1"]
[ext_resource path="res://Actor.tscn" type="PackedScene" id="2"]
[ext_resource path="res://Costurero.glb" type="PackedScene" id="3"]

[node name="Visor" type="Node3D"]
script = ExtResource("1")

[node name="Costurero" parent="." instance=ExtResource("3")]

[node name="Erizo" parent="." instance=ExtResource("2")]

[node name="Camara" type="Camera3D" parent="."]
fov = 40.0
near = 0.02
current = true
'''
SONIDO = '''extends Node3D
# Erizo espadachín: junta cada acción con su sonido y guarda los efectos que hayan quedado a medias al cambiar de acción.
# Para lanzar una acción: reproducir("Estocada")

@export var inicial: StringName = &"Idle"
@onready var animador: AnimationPlayer = $Modelo.find_children("*", "AnimationPlayer", true, false)[0]
@onready var huesos: Skeleton3D = $Modelo.find_children("*", "Skeleton3D", true, false)[0]
const SONIDOS = {
%s}
var pistas := {}                       # qué huesos mueve cada acción
var repasar := 0.0
var ultima := ""

func _ready() -> void:
	_mallas()
	$Voz.tree_exiting.connect(detener)
	var raiz := animador.get_node(animador.root_node)
	var voz := raiz.get_path_to($Voz)
	for clip in animador.get_animation_list():
		var anim := animador.get_animation(clip)
		var usa := {}
		for i in anim.get_track_count():
			var ruta := anim.track_get_path(i)
			if ruta.get_subname_count() > 0:
				usa[huesos.find_bone(ruta.get_concatenated_subnames())] = true
		pistas[String(clip)] = usa
		if SONIDOS.has(String(clip)) and anim.find_track(voz, Animation.TYPE_AUDIO) == -1:
			var i := anim.add_track(Animation.TYPE_AUDIO)
			anim.track_set_path(i, voz)
			anim.audio_track_insert_key(i, 0.0, SONIDOS[String(clip)])
	reproducir(inicial, 0.0)

# Las piezas que la acción nueva no mueve (polvo, alfileres, estelas) vuelven a su lugar: si no, quedarían a la vista.
func _guardar() -> void:
	var usa: Dictionary = pistas.get(ultima, {})
	for i in huesos.get_bone_count():
		if not usa.has(i):
			huesos.reset_bone_pose(i)

# Prende los colores por vértice (algunas versiones de Godot muestran el cuerpo blanco) y cuida los efectos chicos.
func _mallas() -> void:
	for nodo in find_children("*", "MeshInstance3D", true, false):
		var malla := nodo as MeshInstance3D
		if malla == null or malla.mesh == null:
			continue
		if "Efectos" in malla.name:
			malla.lod_bias = 128.0                                 # si no, al alejarse Godot borra las estelas y las chispas
			malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for s in malla.mesh.get_surface_count():
			var mat := malla.mesh.surface_get_material(s) as StandardMaterial3D
			if mat != null and not mat.emission_enabled:
				mat.vertex_color_use_as_albedo = true
				mat.vertex_color_is_srgb = true                    # en Compatibility no cambia nada; en Mobile y Forward+ evita que se vea lavado

func reproducir(accion: StringName, mezcla := 0.12) -> void:
	if not animador.has_animation(accion):
		return
	ultima = String(accion)
	if animador.current_animation == ultima:
		animador.stop(true)
	_guardar()
	repasar = mezcla + 0.05
	animador.play(accion, mezcla)

func _process(delta: float) -> void:
	if repasar > 0.0:
		repasar -= delta
		_guardar()

func detener() -> void:
	animador.stop()
	$Voz.stop()
	$Voz.stream = null
'''
VISOR = '''extends Node3D

const ACCIONES = [%s]
const SIGUE = {%s}                        # con qué sigue cada acción (las demás vuelven a Idle)
const AVANCE = {%s}                       # metros por segundo: las marchas son ciclos en el sitio y aquí da vueltas al ruedo
const RIVAL = {%s}                        # a qué distancia se para el rival y en qué segundos recibe
const RUEDO = 0.70
const PISO = 0.012
const SALE = 1.46                                                       # desde dónde rueda: así choca de cara a la cámara
var giro := 0.55
var altura := 0.14
var distancia := 1.75
var foco := Vector3(0, 0.46, 0)
var foco_va := foco
var anim: AnimationPlayer
var actual := 0
var sonando := "Idle"
var vuelta := 0.0
var con_rival := true
var ritmo := 1.0
var pausado := false
var antes := 0.0
var golpe := Vector2.ZERO
var rapidez := Vector2.ZERO
var origen := Vector3.ZERO
var muneco: Node3D
var cuerpo: Node3D
var clavados: Node3D
@onready var erizo: Node3D = $Erizo

func _ready() -> void:
	get_tree().auto_accept_quit = false
	_ambiente()
	for m in $Costurero.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(s) as StandardMaterial3D
			if mat != null and not mat.emission_enabled:
				mat.vertex_color_use_as_albedo = true
				mat.vertex_color_is_srgb = true
	for n in ["TiroAlfiler", "TiroBoton", "Clavados"]:
		$Costurero.find_child(n, true, false).visible = false
	muneco = $Costurero.find_child("Muneco", true, false)
	cuerpo = $Costurero.find_child("MunecoCuerpo", true, false)
	clavados = $Costurero.find_child("Clavados", true, false)
	anim = erizo.animador
	anim.animation_finished.connect(_al_terminar)
	_menu()
	_preparar("Idle")
	_camara()

func _ambiente() -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("2a2030")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.80, 0.80, 1.0)
	e.ambient_light_energy = 0.50
	e.glow_enabled = true
	e.glow_intensity = 0.32
	e.glow_strength = 0.85
	e.glow_hdr_threshold = 1.05
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("3a2c40")
	e.fog_density = 1.0
	e.fog_depth_begin = 3.2
	e.fog_depth_end = 9.0
	e.fog_sky_affect = 0.0
	var cielo := WorldEnvironment.new()
	cielo.environment = e
	add_child(cielo)
	for i in 2:
		var luz := DirectionalLight3D.new()
		luz.rotation_degrees = Vector3(-44, -34, 0) if i == 0 else Vector3(-16, 152, 0)
		luz.light_color = Color(1, 0.93, 0.82) if i == 0 else Color(0.66, 0.78, 1.0)
		luz.light_energy = 1.12 if i == 0 else 0.62
		luz.shadow_enabled = i == 0
		luz.shadow_blur = 1.3
		luz.directional_shadow_max_distance = 11.0
		add_child(luz)
	# cielo pintado en una esfera: se ve igual en cualquier versión de Godot
	var esfera := SphereMesh.new()
	esfera.radius = 30.0
	esfera.height = 60.0
	esfera.flip_faces = true
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.32, 0.47, 0.5])
	grad.colors = PackedColorArray([Color("14101f"), Color("2b2136"), Color("4a3547"), Color("3a2c40")])
	var tex := GradientTexture2D.new()
	tex.gradient = grad
	tex.fill_to = Vector2(0, 1)
	tex.width = 4
	tex.height = 512
	var pintura := StandardMaterial3D.new()
	pintura.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pintura.albedo_texture = tex
	pintura.disable_fog = true
	var cupula := MeshInstance3D.new()
	cupula.mesh = esfera
	cupula.material_override = pintura
	cupula.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(cupula)

func _menu() -> void:
	var fila := HBoxContainer.new()
	fila.position = Vector2(12, 12)
	add_child(fila)
	var menu := OptionButton.new()
	menu.focus_mode = Control.FOCUS_NONE
	for k in ACCIONES:
		menu.add_item(k.replace("_", " "))
	menu.item_selected.connect(elegir)
	fila.add_child(menu)
	_boton(fila, "Repetir", func(_b): repetir())
	_boton(fila, "Pausa", func(b):
		pausado = not pausado
		b.text = "Continuar" if pausado else "Pausa"
		_ritmo())
	_boton(fila, "Lento", func(b):
		ritmo = 0.25 if ritmo == 1.0 else 1.0
		b.text = "Normal" if ritmo < 1.0 else "Lento"
		_ritmo())
	_boton(fila, "Sin rival", func(b):
		con_rival = not con_rival
		b.text = "Sin rival" if con_rival else "Con rival"
		_preparar(sonando))
	var info := Label.new()
	info.text = "   Arrastrar para girar   ·   Rueda para acercar   ·   Espacio para repetir"
	fila.add_child(info)

func _boton(fila: Node, texto: String, hace: Callable) -> void:
	var b := Button.new()
	b.text = texto
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(func(): hace.call(b))
	fila.add_child(b)

func _ritmo() -> void:
	anim.speed_scale = 0.0 if pausado else ritmo
	erizo.get_node("Voz").stream_paused = pausado
	erizo.get_node("Voz").pitch_scale = maxf(ritmo, 0.25)

func _en_ruedo(a: float) -> Vector3:
	return Vector3(sin(a) * RUEDO, PISO, cos(a) * RUEDO)

# Pone a los dos y a la cámara donde esta acción los necesita. Si «sigue» a otra, nadie se mueve de donde quedó.
func _preparar(a: String, sigue := false) -> void:
	var venia: bool = AVANCE.has(sonando)
	sonando = a
	antes = -1.0
	origen = erizo.position
	muneco.visible = con_rival and (RIVAL.has(a) or (a == "Rodar" and ACCIONES[actual] == "Hacerse_bola"))
	if not sigue:
		clavados.visible = false
	if AVANCE.has(a) or a == "Hacerse_bola" or (a == "Salir_de_bola" and venia):
		foco_va = Vector3(0, 0.40, 0)
		if a == "Hacerse_bola":                                                 # el rival lo espera al final de la vuelta
			vuelta = SALE
			erizo.position = _en_ruedo(vuelta)
			erizo.rotation.y = vuelta + PI / 2
			muneco.position = _en_ruedo(SALE - 0.61)
			muneco.rotation = Vector3(0, SALE - 0.61 - PI / 2 + 0.75, 0)
	elif not sigue:
		var d: float = RIVAL[a][0] if muneco.visible else 0.0
		erizo.position = Vector3(0, PISO, 0.28 if a == "Salir_de_bola" else -d * 0.40)
		erizo.rotation.y = 0.0
		origen = erizo.position
		muneco.position = erizo.position + Vector3(0, 0, d)
		muneco.rotation = Vector3(0, PI + 0.84, 0)                              # de medio lado: que se le vea la cara
		foco_va = Vector3(0, 0.24, 0) if a in ["Muerte", "Derrotado", "Impacto_fuerte"] else (Vector3(0.12, 0.52, 0) if a == "Victoria" else Vector3(0, 0.46, 0))

func elegir(i: int) -> void:
	actual = i
	var a: String = ACCIONES[i]
	var ronda: bool = AVANCE.has(a) or a == "Hacerse_bola"
	var duelo: bool = con_rival and RIVAL.has(a) and not ronda
	giro = -1.15 if duelo else (0.15 if a in ["Atusar_bigote", "Pulir_aguja", "Zurcir_capa", "Victoria", "Saludo", "Vigilar"] else 0.55)
	altura = 0.36 if a in ["Muerte", "Derrotado"] else (0.24 if ronda else 0.14)
	distancia = 2.7 if ronda else (2.15 if duelo or a in ["Muerte", "Victoria", "Practicar", "Aparecer"] else 1.75)
	repetir()

func repetir() -> void:
	_preparar(ACCIONES[actual])
	erizo.reproducir(sonando)

func _al_terminar(k: StringName) -> void:
	var a: String = SIGUE.get(String(k), "Idle")
	_preparar(a, muneco.visible or a == "Derrotado")
	erizo.reproducir(a)

func _process(delta: float) -> void:
	var paso := 0.0 if pausado else delta * ritmo
	if AVANCE.has(sonando):
		vuelta += AVANCE[sonando] / RUEDO * paso
		erizo.position = _en_ruedo(vuelta)
		erizo.rotation.y = vuelta + PI / 2
		if sonando == "Rodar" and ACCIONES[actual] == "Hacerse_bola" and vuelta > SALE + TAU - 1.15:          # llegó hasta el rival
			_preparar("Salir_de_bola", true)
			erizo.reproducir("Salir_de_bola", 0.0)
	elif anim.current_animation == sonando:
		var t := anim.current_animation_position
		if sonando == "Salir_de_bola":                                          # el choque lo devuelve
			erizo.position = origen - erizo.basis.z * 0.58 * smoothstep(0.0, 1.0, t / 1.05)
		if muneco.visible and RIVAL.has(sonando):
			for g in RIVAL[sonando][1]:
				if antes < absf(g) and t >= absf(g):
					rapidez += Vector2(3.0 * signf(g), randf_range(-1.4, 1.4))
					clavados.visible = clavados.visible or sonando == "Lanzar_alfileres"
		antes = t
	for i in 4:                                                             # el rival se bambolea y vuelve
		rapidez += (-golpe * 210.0 - rapidez * 6.5) * paso / 4.0
		golpe += rapidez * paso / 4.0
	golpe = golpe.clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5))
	cuerpo.rotation = Vector3(-golpe.x, 0, golpe.y)
	cuerpo.scale = Vector3(1 + golpe.x * 0.15, 1 - absf(golpe.x) * 0.18, 1 - golpe.x * 0.15)
	foco = foco.lerp(foco_va, 1.0 - exp(-6.0 * delta))
	_camara()

func _camara() -> void:
	$Camara.position = foco + distancia * Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
	$Camara.look_at(foco)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
		giro -= e.relative.x * 0.009
		altura = clampf(altura + e.relative.y * 0.006, 0.02, 1.37)
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			distancia = maxf(0.55, distancia - 0.09)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distancia = minf(4.2, distancia + 0.09)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
		repetir()

func _notification(que: int) -> void:
	if que == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		erizo.detener()
		await get_tree().create_timer(0.15).timeout
		get_tree().quit()
'''
IMPORTA = '''[remap]

importer="scene"
importer_version=1
type="PackedScene"

[deps]

source_file="res://Erizo_Espadachin.glb"

[params]

animation/import=true
animation/fps=60
meshes/generate_lods=true
meshes/ensure_tangents=false
nodes/use_name_suffixes=true
nodes/use_node_type_suffixes=true
'''
LEEME = '''FERAL WARS   /   107   Erizo espadachín

Se crió en un costurero y de ahí salió armado caballero. La espada es una aguja de coser con su hebra roja en el ojo; el casco, un dedal con una pluma; el escudo, un botón de abrigo mordido por un gato; la banda del pecho, una cinta de medir; y en la cadera lleva un alfiletero de tomate. Sus propias púas le rompen la capa, así que la remienda con la espada.

Descomprime el paquete, importa Erizo_Espadachin/project.godot en Godot (4.7 o más nuevo) y pulsa F5. Arrastra para girar y usa la rueda para acercarte. Elige una acción en el menú y pulsa Espacio para repetirla. En los ataques aparece Don Tomate, su rival de práctica; el botón "Sin rival" lo saca y "Lento" muestra todo a un cuarto de velocidad. Al caminar, correr y rodar da vueltas al ruedo.

Erizo_Espadachin.glb trae el modelo y las 30 animaciones, con sus efectos adentro (estelas, chispas, alfileres, púas, polvo). Actor.tscn le suma los sonidos: mantén la carpeta audio junto a sonido.gd. Para lanzar una acción usa reproducir("Estocada") en la instancia del actor; también guarda los efectos que hayan quedado a medias. Costurero.glb es solo el escenario.

Mide %s m de alto hasta el dedal y 0,95 con la pluma. Mira hacia +Z. Las marchas son ciclos en el sitio; para que los pies no patinen tiene que avanzar, en metros por segundo:
%s
Las gracias salen de Idle y vuelven a Idle; lo de pelea sale de Guardia y vuelve a Guardia. Es solo el modelo: sin inteligencia, daño ni colisiones. Todavía no está puesto en el juego.

%s
'''

def armar(glb, escena, audio, salida, video=None, alto='0,80'):
    t = tempfile.mkdtemp(); d = os.path.join(t, 'Erizo_Espadachin'); os.makedirs(os.path.join(d, 'audio')); w = lambda n, s: open(os.path.join(d, n), 'w', encoding='utf-8').write(s)
    shutil.copy(glb, os.path.join(d, 'Erizo_Espadachin.glb')); shutil.copy(escena, os.path.join(d, 'Costurero.glb'))
    for a, *_ in ACCIONES: shutil.copy(os.path.join(audio, a + '.wav'), os.path.join(d, 'audio', a + '.wav'))
    dic = lambda D, f: ', '.join('"%s": %s' % (k, f(v)) for k, v in D.items())
    w('project.godot', PROYECTO); w('Erizo_Espadachin.glb.import', IMPORTA); w('Actor.tscn', ACTOR); w('Visor.tscn', VISOR_T); w('sonido.gd', SONIDO % ''.join('\t"%s": preload("res://audio/%s.wav"),\n' % (a[0], a[0]) for a in ACCIONES))
    w('visor.gd', VISOR % (', '.join('"%s"' % a[0] for a in ACCIONES), dic(SIGUE, lambda v: '"%s"' % v), dic(AVANCE, lambda v: '%.2f' % v), dic(RIVAL, lambda v: '[%.2f, [%s]]' % (v[0], ', '.join('%.2f' % x for x in v[1])))))
    co = lambda x, n=2: (('%%.%df' % n) % x).replace('.', ','); tabla = '\n'.join('%02d   %-17s %s s  %-6s %s' % (i + 1, a, co(s), b, q.replace('.', ',')) for i, (a, s, b, q) in enumerate(ACCIONES))
    w('LEEME.txt', LEEME % (alto, '   '.join('%s %s' % (k, co(v)) for k, v in AVANCE.items()), tabla))
    if os.path.exists(salida): os.remove(salida)
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(t):
            for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, t))
        if video: z.write(video, os.path.basename(video))
    return d

if __name__ == '__main__':
    print(armar(*sys.argv[1:])); print(os.path.getsize(sys.argv[4])//1024, 'KB')
