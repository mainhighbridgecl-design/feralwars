"""Proyecto de Godot listo (y su .zip) del Lobo Feroz, con el claro del bosque de escenario, las tres casas de los chanchitos y un leñador de paja para entrenar.

Lobo_Feroz/ : project.godot, Visor.tscn y visor.gd (menú de acciones, pausa, cámara lenta, combate completo, con o sin rival), Actor.tscn, sonido.gd,
Lobo_Feroz.glb, bosque/ (el escenario, las casas y el leñador), audio/ (un sonido por acción y los de las casas) y LEEME.txt.

Uso: python3 herramientas/lobo_feroz_paquete.py <lobo.glb> <carpeta con Bosque, Casa_* y Lenador> <carpeta con los wav> <salida.zip> [video.mp4]
"""
import os, shutil, sys, tempfile, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lobo_feroz_pelea as K
import lobo_feroz_clips as C
import erizo_espadachin_paquete as ep
import gallo_espartano_paquete as gp

AVANCE = {'Caminar': 1.01, 'Avanzar': .76, 'Correr': 5.50}                   # m/s, medido con revisar_movimiento.py
ESCENARIO = ('Bosque', 'Casa_paja', 'Casa_palos', 'Casa_ladrillos', 'Lenador')
S_ = gp.S_; R1, R2, R3 = K.ROMPE
#          acción, qué hace
ACCIONES = [('Idle', 'de paseo por el bosque, muy caballero: mastica una ramita y mira a Merienda de reojo'), ('Caminar', 'camina con el hacha de bastón'), ('Correr', 'cuando hay apuro, en cuatro patas'),
            ('Toc_toc', 'golpea tres veces en su propia puerta (%s s), pone la oreja y se hace pasar por la abuelita; como nadie abre, la sopla' % S_(C.G_TOC)), ('Para_despues', 'saca a Merienda de la casita para comérsela; ella le da un beso (3,84 s) y él la guarda para después'),
            ('Cuento', 'se pone los lentes, lee su propio cuento… y se come la última página'), ('Siesta', 'se duerme parado con el gorro de la abuela, hasta que se le resbala el hacha (6,10 s)'), ('Harina', 'se enharina la pata para parecer una mamá cabra, y estornuda'),
            ('Rascarse', 'se rasca la espalda con el hacha y la pata le zapatea sola'), ('Olfatear', 'aquí huele a chanchito'), ('Palillo', 'usa el hacha de palillo: tenía un ladrillo entre los dientes'),
            ('Alerta', 'te vio: revolea el hacha y ruge (%.2f s); Merienda cierra los postigos; termina en Guardia' % K.G_ALE), ('Guardia', 'en combate, agachado y gruñendo'), ('Avanzar', 'acecha a pasos largos'), ('Descansar', 'pasó el peligro: se arregla el moño y vuelve a Idle'),
            ('Hachazo', 'de arriba abajo: pega a los %.2f s y le cuesta sacarla' % K.G_HAC), ('Barrido', 'media vuelta con toda el hacha: pega a los %.2f s' % K.G_BAR), ('Zarpazos', 'zarpazo, revés y portazo: pega a los %s s' % S_(K.G_ZAR)),
            ('Comerte', '«¡Para verte mejor… y para COMERTE mejor!»: la mordida a los %.2f s' % K.G_COM), ('Arbol', '«¡Árbol vaaa!»: dos hachazos (%s s) y el pino cae a los %.2f s; el suelo avisa antes' % (S_(K.CORTA), K.G_ARB)),
            ('Piedras', 'escupe las cinco piedras que le cosieron en la panza, desde los %.2f s; cada una cae %.2f s después, donde avisa el suelo' % (K.G_PIE[0], K.V_PIE)), ('Oveja', 'se disfraza de oveja, bala, y salta encima: cae a los %.2f s' % K.G_OVE),
            ('Aullido', 'aúlla (%.2f s) y le contesta la manada: cinco lobos de nieve que cruzan desde los %.2f s' % (K.G_AUL, K.CORRE[0])), ('Furia', 'a media vida se arranca la caperuza (%.2f s)' % K.G_FUR),
            ('Soplare', '¡SOPLARÉ, Y SOPLARÉ, Y TU CASA DERRIBARÉ!: tres soplidos (%s s) y el gran reventón a los %.2f s; tres casitas de luz los van contando. Después Merienda hace «fff»' % (S_([a for a, _ in K.SOPLOS]), K.G_SOP)),
            ('Impacto', 'le pegan'), ('Impacto_fuerte', 'trastabilla y la capucha le tapa los ojos'), ('Aturdido', 'mareado: ve a los tres chanchitos muertos de la risa'), ('Victoria', 'aúlla, y Merienda lo acompaña'),
            ('Muerte', 'se le descose la panza (%.2f s), cae a los %.2f s, y Merienda lo tapa; sigue con Derrotado' % (K.REVIENTA, K.CAE)), ('Derrotado', 'dormido con su gorro, y ella encima'), ('Aparecer', 'cae un libro gigante, se abre solo y sale él a los %.2f s' % K.G_APA)]
PELEA = ['Hachazo', 'Barrido', 'Zarpazos', 'Comerte', 'Arbol', 'Piedras', 'Oveja', 'Aullido', 'Furia', 'Soplare', 'Impacto', 'Impacto_fuerte']
SIGUE = {'Alerta': 'Guardia', 'Muerte': 'Derrotado', **{a: 'Guardia' for a in PELEA}}
COMBATE = ['Alerta', 'Hachazo', 'Barrido', 'Zarpazos', 'Comerte', 'Impacto_fuerte', 'Aturdido', 'Piedras', 'Arbol', 'Oveja', 'Furia', 'Aullido', 'Soplare', 'Descansar', 'Victoria']
#          a qué distancia va el leñador, cuánto a su izquierda y los golpes: [segundo, hacia atrás, de lado, tope]
RIVAL = {'Alerta': (4.2, 0, []), 'Guardia': (3.6, 0, []), 'Hachazo': (2.95, 0, [[K.G_HAC, 7.5, .6, .8]]), 'Barrido': (3.05, 0, [[K.G_BAR, 1.8, 5.5]]), 'Zarpazos': (2.62, 0, [[K.G_ZAR[0], 2, 3.6], [K.G_ZAR[1], 2, -3.8], [K.G_ZAR[2], 8.5, 0, .9]]),
         'Comerte': (3.35, 0, [[K.G_COM, 10.5, 1, 1.1]]), 'Arbol': (4.9, .85, [[K.G_ARB, 15, .8, 1.25]]), 'Piedras': (4.35, 0, [[K.G_PIE[0] + K.V_PIE, 5.5, .8], [K.G_PIE[2] + K.V_PIE, 3, -2.5], [K.G_PIE[3] + K.V_PIE, 6.5, .5, .8]]), 'Oveja': (3.75, 0, [[K.G_OVE, 11, .6, 1.2]]),
         'Aullido': (5.2, .4, [[t + .72, 3.6 + i*.5, (-1)**i*2.5, .8] for i, t in enumerate(K.CORRE)]), 'Furia': (4.2, 0, [[K.G_FUR, 2.5, 0]]), 'Impacto': (3.05, 0, []), 'Impacto_fuerte': (3.05, 0, []), 'Aturdido': (3.05, 0, [])}
MOLINO = {'Barrido': (K.G_BAR, K.T_BAR + .6, -2), 'Impacto': (-.25, .9, -2), 'Impacto_fuerte': (-.12, 1.1, -3)}
SACUDE = {'Aparecer': [[.20, 1.4], [K.G_APA, 1.9]], 'Alerta': [[K.G_ALE, 1]], 'Hachazo': [[K.G_HAC, 1.7]], 'Barrido': [[K.G_BAR, .8]], 'Zarpazos': [[K.G_ZAR[0], .4], [K.G_ZAR[1], .4], [K.G_ZAR[2], 1.4]], 'Comerte': [[K.G_COM, 2.2]], 'Arbol': [[K.CORTA[0], .5], [K.CORTA[1], .6], [K.G_ARB, 2.4]],
          'Piedras': [[g + K.V_PIE, .5] for g in K.G_PIE], 'Oveja': [[K.G_OVE, 2.2]], 'Impacto_fuerte': [[.03, 1.6], [.27, .6]], 'Furia': [[K.G_FUR, 2.4]], 'Aullido': [[K.G_AUL, .9]] + [[t + .72, .5] for t in K.CORRE], 'Soplare': [[K.SOPLOS[0][0], .7], [K.SOPLOS[1][0], 1], [K.SOPLOS[2][0], 1.6], [5.5, 1.2], [K.G_SOP, 2.4], [8.4, .5], [9.0, .8]], 'Muerte': [[.03, 1.4], [K.CAE, 1.9]], 'Siesta': [[6.10, .5]]}

PROYECTO = ep.PROYECTO.replace('Erizo espadachín', 'Lobo feroz')
ACTOR = ep.ACTOR.replace('Erizo_Espadachin', 'Lobo_Feroz').replace('ErizoEspadachin', 'LoboFeroz').replace('Vector3(0, 0.4, 0)', 'Vector3(0, 2.2, 0)').replace('unit_size = 2.0', 'unit_size = 10.0').replace('max_distance = 28.0', 'max_distance = 80.0')
SONIDO = gp.SONIDO.replace('Gallo espartano', 'Lobo feroz').replace('(polvo, plumas, estelas)', '(nieve, piedras, estelas)').replace('(el sol, el domo, los gallos de luz)', '(el aliento, la luna, la mordida)').replace('Estocada', 'Hachazo')
_a = 'mat.albedo_color = Color(mat.emission.r, mat.emission.g, mat.emission.b, mat.albedo_color.a)'; assert SONIDO.count(_a) == 1
SONIDO = SONIDO.replace(_a, 'mat.albedo_color = Color(mat.emission.r * 0.8, mat.emission.g * 0.8, mat.emission.b * 0.8, mat.albedo_color.a * 0.75)')
VISOR_T = '''[gd_scene load_steps=8 format=3]

[ext_resource path="res://visor.gd" type="Script" id="1"]
[ext_resource path="res://Actor.tscn" type="PackedScene" id="2"]
[ext_resource path="res://bosque/Bosque.glb" type="PackedScene" id="3"]
[ext_resource path="res://bosque/Lenador.glb" type="PackedScene" id="4"]
[ext_resource path="res://bosque/Casa_paja.glb" type="PackedScene" id="5"]
[ext_resource path="res://bosque/Casa_palos.glb" type="PackedScene" id="6"]
[ext_resource path="res://bosque/Casa_ladrillos.glb" type="PackedScene" id="7"]

[node name="Visor" type="Node3D"]
script = ExtResource("1")

[node name="Bosque" parent="." instance=ExtResource("3")]

[node name="Paja" parent="." instance=ExtResource("5")]

[node name="Palos" parent="." instance=ExtResource("6")]

[node name="Ladrillos" parent="." instance=ExtResource("7")]

[node name="Lenador" parent="." instance=ExtResource("4")]

[node name="Lobo" parent="." instance=ExtResource("2")]

[node name="Golpes" type="AudioStreamPlayer" parent="."]
volume_db = -7.0

[node name="Camara" type="Camera3D" parent="."]
fov = 30.0
near = 0.05
far = 420.0
current = true
'''
VISOR = '''extends Node3D
# Visor del Lobo Feroz: un claro del bosque de noche, nevando, con las tres casas de los chanchitos y un leñador de paja para entrenar.

const ACCIONES := [%s]
const SIGUE := {%s}                        # con qué sigue cada acción (las demás vuelven a Idle)
const AVANCE := {%s}                       # metros por segundo: las marchas son ciclos en el sitio y aquí da vueltas al claro
const RIVAL := {%s}                        # a qué distancia va el leñador, cuánto a su izquierda y cada golpe: [segundo, atrás, de lado, tope]
const MOLINO := {%s}                       # el leñador gira sobre el poste: [desde, hasta, vueltas]
const SACUDE := {%s}                       # cuándo tiembla la cámara y cuánto
const COMBATE := [%s]                      # el botón «Combate» las encadena
const LUZ := {"Furia": [[0, 1], [0.55, 0.70], [0.70, 0.62], [0.80, 1.25], [1.5, 1.0]], "Aullido": [[0, 1], [0.9, 0.80], [1.2, 1.05], [4.0, 1.0]],
	"Soplare": [[0, 1], [3.84, 1], [4.4, 0.85], [5.1, 0.60], [5.25, 1.15], [6.0, 1.0]], "Muerte": [[0, 1], [3.0, 0.95], [5.0, 0.86]]}
const VIENTO := [[0, 0], [1.1, 0], [1.2, 9], [1.7, 7], [2.2, 0], [2.8, 0], [2.95, 13], [3.5, 10], [3.9, 0], [5.1, -7], [5.2, 18], [6.1, 15], [6.5, 0]]      # hacia dónde se va la nieve con cada soplido
# las casas: dónde esperan (al fondo) y, cuando sopla, a cuántos metros delante de él y qué les pasa: [segundo, qué hace, sonido]
const CASAS := {"Paja": [Vector3(-6.2, 0.05, -9.4), 24.0, 5.8, [[%.2f, "Vuela", "Casa_paja"]]], "Palos": [Vector3(7.6, 0.05, -7.4), -24.0, 9.6, [[%.2f, "Vuela", "Casa_palos"]]],
	"Ladrillos": [Vector3(2.6, 0.05, -13.6), -8.0, 13.8, [[%.2f, "Tiembla", "Casa_tiembla"], [7.35, "Cae", "Casa_cae"]]]}
const RUEDO := 3.4
const DUELO := Vector3(-0.70, 0, -0.80)                                 # dónde se para él cuando hay rival
const MIRA := 0.419                                                     # y hacia dónde mira (24 grados)
const SOPLA := Vector3(-4.9, 0, -2.5)                                   # desde dónde sopla, y hacia dónde
const SOPLA_MIRA := 1.36
const COPOS := 800
const CAJA := Vector3(30, 12, 30)
var cadena := -1
var giro := 0.20
var altura := 0.04
var distancia := 10.4
var foco := Vector3(0, 1.95, 0)
var foco_va := foco
var anim: AnimationPlayer
var actual := 0
var sonando := "Idle"
var vuelta := 0.0
var con_rival := true
var ritmo := 1.0
var pausado := false
var antes := -1.0
var reloj := 0.0
var soplo := -1.0                                                       # segundos desde que empezó a soplar (sigue corriendo cuando la casa se cae sola)
var temblor := 0.0
var ambiente: Environment
var luces: Array[DirectionalLight3D] = []
var fuerzas: Array[float] = []
var piezas := {}
var reposo := {}
var nieve: MultiMesh
var copos := []
var deriva := Vector3.ZERO
var golpes := {}
var farol: OmniLight3D
var menu: OptionButton
var cuerpo := Vector2.ZERO                                              # el muñeco cuelga de un resorte: el cuerpo, su velocidad, la cabeza y la suya
var cuerpo_v := Vector2.ZERO
var cabeza := Vector2.ZERO
var cabeza_v := Vector2.ZERO
var tope := 0.55
@onready var lobo: Node3D = $Lobo
@onready var lena: Node3D = $Lenador

func _ready() -> void:
	get_tree().auto_accept_quit = false
	_ambiente()
	_pintar($Bosque, 1)
	_pintar(lena, 3)
	_pintar(lobo, 3)
	for n in CASAS:
		_pintar(get_node(n), 1)
		_animador(n).callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for n in ["Torso", "Cabeza", "Cola", "BrazoD", "BrazoI"]:
		piezas[n] = lena.find_child(n, true, false)
		reposo[n] = (piezas[n] as Node3D).transform
	for n in ["Casa_paja", "Casa_palos", "Casa_tiembla", "Casa_cae", "Golpe_paja"]:
		golpes[n] = load("res://audio/%%s.wav" %% n)
	$Golpes.max_polyphony = 4
	_nevada()
	anim = lobo.animador
	anim.animation_finished.connect(_al_terminar)
	_menu()
	_preparar("Idle")
	_camara()

func _animador(casa: String) -> AnimationPlayer:
	return get_node(casa).find_children("*", "AnimationPlayer", true, false)[0]

func _pintar(n: Node, capa: int) -> void:
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var malla := m as MeshInstance3D
		if malla.mesh == null:
			continue
		malla.layers = capa                                                   # a la capa 2 le pega la luz principal; el bosque se queda con la de la luna
		for s in malla.mesh.get_surface_count():
			var mat := malla.mesh.surface_get_material(s) as StandardMaterial3D
			if mat != null and not mat.emission_enabled and mat.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				mat.vertex_color_use_as_albedo = true
				mat.vertex_color_is_srgb = true

func _ambiente() -> void:
	var cielo := ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("081030")
	cielo.sky_horizon_color = Color("35559e")
	cielo.sky_curve = 0.20
	cielo.ground_bottom_color = Color("121a30")
	cielo.ground_horizon_color = Color("22386a")
	cielo.sun_angle_max = 0.0
	var s := Sky.new()
	s.sky_material = cielo
	var e := Environment.new()
	ambiente = e
	e.background_mode = Environment.BG_SKY
	e.sky = s
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("7d9bf0")
	e.ambient_light_energy = 0.46
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 1.6
	e.glow_enabled = true
	e.glow_intensity = 0.42
	e.glow_strength = 0.9
	e.glow_bloom = 0.0
	e.glow_hdr_threshold = 1.02
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.05
	e.adjustment_saturation = 1.14
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("2c4a8e")
	e.fog_density = 0.75
	e.fog_depth_begin = 18.0
	e.fog_depth_end = 120.0
	e.fog_depth_curve = 0.9
	e.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	#         color, fuerza, sombra, a quién le pega: la luna, la principal, el relleno del farol y los dos contraluces
	for q in [["9dbdff", 0.80, true, 0], ["fff0da", 1.0, true, 2], ["ffab66", 0.34, false, 2], ["86b2ff", 1.05, false, 2], ["86b2ff", 1.05, false, 2]]:
		var l := DirectionalLight3D.new()
		l.light_color = Color(str(q[0]))
		l.light_energy = q[1]
		l.shadow_enabled = q[2]
		l.shadow_blur = 1.4
		l.shadow_opacity = 0.80
		l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		l.directional_shadow_max_distance = 30.0
		l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
		l.light_specular = 0.35
		if q[3] > 0:
			l.light_cull_mask = q[3]
		add_child(l)
		luces.append(l)
		fuerzas.append(l.light_energy)
	luces[0].rotation_degrees = Vector3(-34, 150, 0)
	farol = OmniLight3D.new()
	farol.position = Vector3(-3.44, 2.54, 0.31)
	farol.light_color = Color("ff9a42")
	farol.light_energy = 2.2
	farol.omni_range = 7.5
	add_child(farol)

# La principal viene de al lado de la cámara y los contraluces de atrás: así se ve bien desde donde lo mires.
func _alumbrar(k: float) -> void:
	var g := rad_to_deg(giro)
	luces[1].rotation_degrees = Vector3(-33, g - 34, 0)
	luces[2].rotation_degrees = Vector3(-10, g + 62, 0)
	luces[3].rotation_degrees = Vector3(-26, g + 216, 0)
	luces[4].rotation_degrees = Vector3(-26, g + 144, 0)
	for i in luces.size():
		luces[i].light_energy = fuerzas[i] * (k if i < 3 else lerpf(1.0, k, 0.35))
	ambiente.ambient_light_energy = 0.46 * lerpf(1.0, k, 0.70)

func _nevada() -> void:
	nieve = MultiMesh.new()
	nieve.transform_format = MultiMesh.TRANSFORM_3D
	var hoja := QuadMesh.new()
	hoja.size = Vector2(0.085, 0.085)
	nieve.mesh = hoja
	nieve.instance_count = COPOS
	var degrade := GradientTexture2D.new()
	degrade.gradient = Gradient.new()
	degrade.gradient.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	degrade.gradient.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.75), Color(1, 1, 1, 0)])
	degrade.fill = GradientTexture2D.FILL_RADIAL
	degrade.fill_from = Vector2(0.5, 0.5)
	degrade.fill_to = Vector2(1.0, 0.5)
	degrade.width = 32
	degrade.height = 32
	var tinta := StandardMaterial3D.new()
	tinta.albedo_texture = degrade
	tinta.albedo_color = Color(0.80, 0.88, 1.0, 0.80)
	tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tinta.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	tinta.billboard_keep_scale = true
	tinta.disable_fog = true
	var todos := MultiMeshInstance3D.new()
	todos.multimesh = nieve
	todos.material_override = tinta
	todos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	todos.custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 40, 120))
	add_child(todos)
	for i in COPOS:
		copos.append([Vector3(randf(), randf(), randf()) * CAJA, randf_range(0.35, 1.25) * (1.6 if randf() < 0.10 else 1.0), randf_range(0, TAU), randf_range(0.8, 1.3)])

func _nevar(paso: float) -> void:
	var v := Vector3(0.30, -0.85, 0.12)
	if soplo >= 0.0:
		v += lobo.basis.z * _valor(VIENTO, soplo)
	deriva += v * paso
	for i in COPOS:
		var c: Array = copos[i]
		var r: float = c[3]
		var p: Vector3 = c[0] + deriva * r + Vector3(0.25 * sin(reloj * 0.9 * r + c[2]), 0, 0.25 * cos(reloj * 0.7 * r + c[2]))
		p = Vector3(fposmod(p.x, CAJA.x), fposmod(p.y, CAJA.y), fposmod(p.z, CAJA.z)) - Vector3(CAJA.x * 0.5, 0.2, CAJA.z * 0.5)
		nieve.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * float(c[1])), p))

func _menu() -> void:
	var fila := HBoxContainer.new()
	fila.position = Vector2(12, 12)
	add_child(fila)
	menu = OptionButton.new()
	menu.focus_mode = Control.FOCUS_NONE
	for k in ACCIONES:
		menu.add_item(str(k).replace("_", " "))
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
	_boton(fila, "Combate", func(_b): combate())
	_boton(fila, "Sin rival", func(b):
		con_rival = not con_rival
		b.text = "Sin rival" if con_rival else "Con rival"
		elegir(actual))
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
	for v in [lobo.get_node("Voz"), $Golpes]:
		v.stream_paused = pausado
		v.pitch_scale = maxf(ritmo, 0.25)

# Pone a cada uno donde esta acción lo necesita. Si «sigue» a otra, nadie se mueve de donde quedó.
func _preparar(a: String, sigue := false) -> void:
	sonando = a
	antes = -1.0
	menu.select(ACCIONES.find(a))
	if sigue:
		return
	var duelo: bool = con_rival and RIVAL.has(a)
	var espejo := -1.0 if a == "Zarpazos" else 1.0                             # la pata enharinada es la izquierda: se mira desde ese lado
	lena.visible = duelo
	soplo = 0.0 if a == "Soplare" else -1.0
	for n in CASAS:
		var c: Node3D = get_node(n)
		var q: Array = CASAS[n]
		c.visible = a != "Victoria"
		c.position = q[0] if soplo < 0.0 else SOPLA + Vector3(sin(SOPLA_MIRA), 0, cos(SOPLA_MIRA)) * float(q[2]) + Vector3(0, 0.05, 0)
		c.rotation.y = deg_to_rad(q[1]) if soplo < 0.0 else SOPLA_MIRA + deg_to_rad(208.0)
		for m in c.find_children("*", "MeshInstance3D", true, false):
			(m as MeshInstance3D).layers = 1 if soplo < 0.0 else 3
	_casas(-1.0)
	for n in ["Letrero", "FarolP", "Lena"]:                                      # que nada tape el soplido
		($Bosque.find_child(n, true, false) as Node3D).visible = soplo < 0.0
	farol.visible = soplo < 0.0
	if AVANCE.has(a):
		_ronda()
	elif a == "Soplare":
		lobo.position = SOPLA
		lobo.rotation.y = SOPLA_MIRA
	else:
		lobo.position = DUELO * Vector3(espejo, 1, 1) if duelo else Vector3.ZERO
		lobo.rotation.y = MIRA * espejo if duelo else 0.0
	if duelo:
		var r: Array = RIVAL[a]
		var g := lobo.rotation.y
		lena.position = lobo.position + Vector3(sin(g), 0, cos(g)) * float(r[0]) + Vector3(cos(g), 0, -sin(g)) * float(r[1])
		lena.rotation.y = g + deg_to_rad(222.0) * espejo                          # de medio lado, para que se le vea la cara

func _ronda() -> void:
	lobo.position = Vector3(sin(vuelta) * RUEDO, 0, -1.0 + cos(vuelta) * RUEDO)
	lobo.rotation.y = vuelta + PI / 2

func elegir(i: int) -> void:
	actual = i
	_camara_de(ACCIONES[i])
	repetir()

func combate() -> void:
	cadena = 0
	_camara_de(COMBATE[0])
	_preparar(COMBATE[0])
	lobo.reproducir(sonando)

func repetir() -> void:
	cadena = -1
	_preparar(ACCIONES[actual])
	lobo.reproducir(sonando)

func _mira(g: float, a: float, d: float, f: Vector3) -> void:
	giro = g
	altura = a
	distancia = d
	foco_va = f

func _camara_de(a: String) -> void:
	_mira(0.20, 0.04, 10.4, Vector3(0, 1.95, 0.1))
	if AVANCE.has(a):
		_mira(0.0, 0.16, 16.0, Vector3(0, 1.4, -1.0))
	elif con_rival and RIVAL.has(a):
		_mira(-0.66, 0.05, 12.8, Vector3(0.42, 1.80, 0.9))
	match a:
		"Zarpazos":
			if con_rival:
				_mira(0.78, 0.05, 12.4, Vector3(-0.30, 1.80, 0.8))
		"Arbol":
			_mira(-0.42, 0.07, 17.0, Vector3(0.90, 2.40, 1.5))
		"Piedras":
			_mira(-0.50, 0.07, 14.0, Vector3(0.70, 1.75, 1.2))
		"Aullido":
			_mira(-0.28, 0.04, 16.4, Vector3(0.40, 2.25, 0.9))
		"Furia":
			_mira(-0.10, 0.0, 11.0, Vector3(-0.55, 2.10, -0.3))
		"Soplare":
			_mira(0.06, 0.08, 19.6, Vector3(2.20, 2.30, -0.6))
		"Para_despues":
			_mira(-1.15, 0.06, 7.6, Vector3(-0.40, 2.25, 0.8))
		"Cuento":
			_mira(0.36, 0.03, 7.6, Vector3(0.05, 2.10, 0.6))
		"Rascarse":
			_mira(1.70, 0.10, 9.8, Vector3(0.10, 2.0, 0))
		"Muerte":
			_mira(-0.46, 0.12, 11.4, Vector3(0, 1.35, 0.2))
		"Derrotado":
			_mira(-0.46, 0.33, 5.0, Vector3(-0.06, 1.10, -0.40))
		"Aparecer":
			_mira(0.08, 0.09, 13.6, Vector3(0, 1.65, -0.5))

func _al_terminar(k: StringName) -> void:
	if cadena >= 0:
		cadena += 1
		if cadena < COMBATE.size():
			var a: String = COMBATE[cadena]
			var sigue: bool = not RIVAL.has(a) and a != "Soplare"
			if not sigue or a == "Victoria":
				_camara_de(a)
			_preparar(a, sigue and a != "Victoria")
			lobo.reproducir(sonando)
			return
		cadena = -1
	var b: String = SIGUE.get(String(k), "Idle")
	if b == "Derrotado":
		_mira(-0.46, 0.33, 5.0, Vector3(-0.06, 1.10, -0.40))
	_preparar(b, true)
	lobo.reproducir(b)

func _process(delta: float) -> void:
	var paso := 0.0 if pausado else delta * ritmo
	reloj += paso
	var t := 0.0
	var k := 0.86 if sonando == "Derrotado" else 1.0
	if AVANCE.has(sonando):
		vuelta += AVANCE[sonando] / RUEDO * paso
		_ronda()
	elif anim.current_animation == sonando:
		t = anim.current_animation_position
		if LUZ.has(sonando):
			k = _valor(LUZ[sonando], t)
	if soplo >= 0.0:
		soplo = t if sonando == "Soplare" else soplo + paso
		_casas(soplo)
	for q in SACUDE.get(sonando, []):
		if antes < float(q[0]) and t >= float(q[0]):
			temblor = maxf(temblor, float(q[1]))
	_muneco(t, paso)
	if cadena >= 0 and t > 0.0 and anim.get_animation(sonando).loop_mode != Animation.LOOP_NONE and t < antes:
		antes = -1.0
		_al_terminar(sonando)                                                  # las que son ciclos (el mareo), en el combate dan una sola vuelta
	else:
		antes = t
	_alumbrar(k)
	_nevar(paso)
	foco = foco.lerp(foco_va, 1.0 - exp(-6.0 * delta))
	temblor *= exp(-4.5 * delta)
	_camara()

# Cada casa, en el momento que le toca. t < 0: todas enteras.
func _casas(t: float) -> void:
	for n in CASAS:
		var ap := _animador(n)
		var hace := "Tiembla"
		var s := 0.0
		for q in CASAS[n][3]:
			if t >= float(q[0]):
				hace = q[1]
				s = clampf(t - float(q[0]), 0.0, ap.get_animation(hace).length - 0.001)
				if t - float(q[0]) < 0.1 and ap.get_meta("ultimo", "") != q[2]:
					ap.set_meta("ultimo", q[2])
					_suena(q[2])
		if t < 0.0:
			ap.set_meta("ultimo", "")
		if ap.current_animation != hace:
			ap.play(hace)
		ap.seek(s, true)

func _suena(que: String) -> void:
	$Golpes.stream = golpes[que]
	$Golpes.play()

func _muneco(t: float, paso: float) -> void:
	if not lena.visible:
		return
	var hacia := lena.position - lobo.position
	hacia.y = 0.0
	hacia = hacia.normalized().rotated(Vector3.UP, -lena.rotation.y)
	if RIVAL.has(sonando):
		for g in RIVAL[sonando][2]:
			if antes < float(g[0]) and t >= float(g[0]):
				var f := float(g[1])
				var l := float(g[2])
				cuerpo_v += Vector2(f * hacia.z - l * hacia.x, -f * hacia.x - l * hacia.z)
				cabeza_v += -1.5 * f * Vector2(hacia.z, -hacia.x)
				tope = float(g[3]) if g.size() > 3 else 0.55
				_suena("Golpe_paja")
	for i in 8:
		var h := paso / 8.0
		cuerpo_v += (-cuerpo * 118.0 - cuerpo_v * 5.2) * h
		cuerpo += cuerpo_v * h
		cabeza_v += (-(cabeza + cuerpo * 0.55) * 210.0 - cabeza_v * 7.0) * h
		cabeza += cabeza_v * h
	cuerpo = cuerpo.limit_length(tope)
	cabeza = cabeza.limit_length(0.7)
	var gira := 0.0
	if MOLINO.has(sonando):
		var m: Array = MOLINO[sonando]
		gira = TAU * float(m[2]) * (1.0 - pow(1.0 - clampf((t - float(m[0])) / (float(m[1]) - float(m[0])), 0.0, 1.0), 2.4))
	var w := sin(reloj * 1.7) * 0.012
	_pieza("Torso", Basis(Vector3.UP, gira) * Basis.from_euler(Vector3(cuerpo.x, 0, cuerpo.y + w)))
	_pieza("Cabeza", Basis.from_euler(Vector3(cabeza.x, 0.10 * sin(reloj * 0.9), cabeza.y - w * 2.0)))
	_pieza("BrazoD", Basis.from_euler(Vector3(0, -cuerpo_v.x * 0.035, -cabeza.x * 0.45)))
	_pieza("BrazoI", Basis.from_euler(Vector3(0, cuerpo_v.x * 0.035, cabeza.x * 0.45)))
	_pieza("Cola", Basis.from_euler(Vector3(cabeza.x * 0.8, sin(reloj * 1.3) * 0.18 + cabeza.y, 0)))

func _pieza(n: String, b: Basis) -> void:
	(piezas[n] as Node3D).transform = reposo[n] * Transform3D(b, Vector3.ZERO)

func _valor(L: Array, t: float) -> float:
	for i in range(1, L.size()):
		if t <= float(L[i][0]):
			return lerpf(float(L[i - 1][1]), float(L[i][1]), smoothstep(0.0, 1.0, (t - float(L[i - 1][0])) / (float(L[i][0]) - float(L[i - 1][0]))))
	return float(L[-1][1])

func _camara() -> void:
	$Camara.position = foco + distancia * Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
	$Camara.position.y = maxf($Camara.position.y, 0.22)
	$Camara.look_at(foco)
	if temblor > 0.01 and not pausado:
		$Camara.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * temblor * 0.045

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
		giro = wrapf(giro - e.relative.x * 0.009, -PI, PI)
		altura = clampf(altura + e.relative.y * 0.006, -0.10, 1.40)
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			distancia = maxf(2.0, distancia - 0.5)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distancia = minf(22.0, distancia + 0.5)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
		repetir()

func _notification(que: int) -> void:
	if que == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		lobo.detener()
		$Golpes.stop()
		await get_tree().create_timer(0.15).timeout
		get_tree().quit()
'''
LEEME = '''FERAL WARS   /   Lobo feroz   ·   MINIJEFE DE LA MONTAÑA

El lobo de todos los cuentos, ya con sus años. Se puso la caperuza de la nieta y el gorro de la abuela, lleva de hombreras la casa de paja y la de ladrillos y de escudo la puerta de la de palos, tiene la panza cosida y todavía le suenan las piedras. En la casita del hombro vive Merienda, la oveja que se iba a comer hace años: todos los días la guarda para después. Tranquilo camina como un caballero; en cuanto hay pelea, no queda nada de él.

Descomprime el paquete, importa Lobo_Feroz/project.godot en Godot (4.7 o más nuevo) y pulsa F5. Arrastra para girar y usa la rueda para acercarte. Elige una acción en el menú y pulsa Espacio para repetirla. En los ataques aparece un leñador de paja que recibe los golpes; "Sin rival" lo saca, "Lento" muestra todo a un cuarto de velocidad y "Combate" encadena una pelea entera, del «te vio» a la victoria. Con Soplare las tres casas se ponen en fila. Al caminar, avanzar y correr da vueltas por el claro.

Lobo_Feroz.glb trae el modelo y las 32 animaciones, con sus efectos adentro (estelas, nieve, el pino que cae, las piedras, el disfraz de oveja, la luna y la manada, los soplidos, el libro del que sale). Actor.tscn le suma los sonidos: mantén la carpeta audio junto a sonido.gd. Para lanzar una acción usa reproducir("Hachazo") en la instancia del actor; también guarda los efectos que hayan quedado a medias. La carpeta bosque es solo el escenario: el claro, las tres casas (cada una tiembla, vuela o se cae) y el leñador.

Mide 3,66 m hasta la punta de las orejas (dos gatos) y mira hacia +Z. Las marchas son ciclos en el sitio; para que las patas no patinen tiene que avanzar, en metros por segundo:
%s
Las gracias salen de Idle y vuelven a Idle; lo de pelea sale de Guardia y vuelve a Guardia (Alerta entra y Descansar sale). Es solo el modelo: sin inteligencia, daño ni colisiones. Todavía no está puesto en el juego.

%s
'''

def armar(glb, bosque, audio, salida, video=None):
    t = tempfile.mkdtemp(); d = os.path.join(t, 'Lobo_Feroz'); [os.makedirs(os.path.join(d, q)) for q in ('audio', 'bosque')]; w = lambda n, s: open(os.path.join(d, n), 'w', encoding='utf-8').write(s); D = gp.duraciones(glb)
    assert sorted(D) == sorted(a for a, _ in ACCIONES), set(D) ^ {a for a, _ in ACCIONES}
    shutil.copy(glb, os.path.join(d, 'Lobo_Feroz.glb')); im = lambda ruta: w(ruta + '.import', ep.IMPORTA.replace('Erizo_Espadachin.glb', ruta)); im('Lobo_Feroz.glb')
    for n in ESCENARIO: shutil.copy(os.path.join(bosque, n + '.glb'), os.path.join(d, 'bosque', n + '.glb')); im('bosque/%s.glb' % n)
    for a in [a for a, _ in ACCIONES] + ['Casa_paja', 'Casa_palos', 'Casa_tiembla', 'Casa_cae', 'Golpe_paja']: shutil.copy(os.path.join(audio, a + '.wav'), os.path.join(d, 'audio', a + '.wav'))
    li = lambda L: ', '.join('"%s"' % a for a in L); nu = lambda L: '[' + ', '.join(nu(x) if isinstance(x, (list, tuple)) else ('%.3f' % x).rstrip('0').rstrip('.') for x in L) + ']'; dic = lambda E, f: ', '.join('"%s": %s' % (k, f(v)) for k, v in E.items())
    w('project.godot', PROYECTO); w('Actor.tscn', ACTOR); w('Visor.tscn', VISOR_T); w('sonido.gd', SONIDO % ''.join('\t"%s": preload("res://audio/%s.wav"),\n' % (a, a) for a, _ in ACCIONES))
    w('visor.gd', VISOR % (li(a for a, _ in ACCIONES), dic(SIGUE, lambda v: '"%s"' % v), dic(AVANCE, lambda v: '%.2f' % v), dic(RIVAL, nu), dic(MOLINO, nu), dic(SACUDE, nu), li(COMBATE), K.SOPLOS[0][0] - .22, K.SOPLOS[1][0] - .22, K.SOPLOS[2][0] + .45))
    co = lambda x: ('%.2f' % x).replace('.', ','); pu = lambda s: ''.join(',' if c == '.' and 0 < i < len(s) - 1 and s[i - 1].isdigit() and s[i + 1].isdigit() else c for i, c in enumerate(s)); tabla = '\n'.join('%02d   %-15s %s s  %-6s %s' % (i + 1, a, co(D[a][0]), 'bucle' if D[a][1] else '', pu(q)) for i, (a, q) in enumerate(ACCIONES))
    w('LEEME.txt', LEEME % ('   '.join('%s %s' % (k, co(v)) for k, v in AVANCE.items()), tabla))
    if os.path.exists(salida): os.remove(salida)
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(t):
            for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, t))
        if video: z.write(video, os.path.basename(video))
    return d

if __name__ == '__main__':
    print(armar(*sys.argv[1:])); print(os.path.getsize(sys.argv[4])//1024, 'KB')
