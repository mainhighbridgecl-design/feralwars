"""Proyecto de Godot listo (y su .zip) del Gallo Espartano, con su corral de escenario, su tropa de cinco pollitos y un zorro de paja para entrenar.

Gallo_Espartano/ : project.godot, Visor.tscn y visor.gd (menú de acciones, pausa, cámara lenta, combate completo, con o sin rival, con o sin tropa),
Actor.tscn, sonido.gd, tropa_pollitos.gd, Gallo_Espartano.glb, pollitos/, corral/ (el escenario y el zorro), audio/ (un sonido por acción) y LEEME.txt.

Uso: python3 herramientas/gallo_espartano_paquete.py <gallo.glb> <Granja.glb> <Zorro.glb> <carpeta de los pollitos> <carpeta con los wav> <salida.zip> [video.mp4]
"""
import json, os, shutil, struct, sys, tempfile, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import gallo_espartano_pelea as K
import erizo_espadachin_paquete as ep

AVANCE = {'Caminar': .93, 'Avanzar': .72, 'Correr': 3.40}                    # m/s, medido con revisar_movimiento.py --pies GarraD,GarraI --piso 0.075
POLLITOS = ('Chispa', 'Nuez', 'Casquete', 'Bandera', 'Pulga')
S_ = lambda L: ', '.join('%.2f' % x for x in L[:-1]) + (' y ' if len(L) > 1 else '') + '%.2f' % L[-1]
#          acción, qué hace
ACCIONES = [('Idle', 'de guardia frente al gallinero, con el casco abierto; el huevo del cinturón se asoma a mirar'), ('Caminar', 'marcha de general: rodillas altas, la lanza de bastón y la cabeza de gallina'), ('Correr', 'a la carga, agachado detrás del escudo'),
            ('Revista', 'pasa revista a su tropa y despierta al que se durmió con un lanzazo en el suelo (4,05 s)'), ('Lustrar', 'le echa el aliento al escudo, lo frota con el ala y se arregla la cresta'), ('Dibujo', 'mira a escondidas el dibujo que lleva adentro del escudo y se le cae una lágrima'),
            ('Maiz', 'un grano de maíz en el suelo: el general se resiste, el gallo no'), ('Escarbar', 'escarba tres veces y revisa qué salió'), ('Recluta', 'el huevo se destapa solo y él lo vuelve a tapar'), ('Siesta', 'duerme parado en una pata, hasta que se le resbala la lanza'), ('Ejercicio', 'la kata de la lanza, con giro en la palma'),
            ('Alerta', 'te vio: clava la lanza (%.2f s) y el casco se cierra solo (%.2f s); termina en Guardia' % K.G_ALE), ('Guardia', 'en combate, detrás del escudo'), ('Avanzar', 'paso de falange: el escudo no se mueve'), ('Descansar', 'pasó el peligro: abre el casco y vuelve a Idle'),
            ('Estocada', 'pega a los %.2f s' % K.G_EST), ('Barrido', 'barre a la altura de las patas a los %.2f s' % K.G_BAR), ('Escudazo', 'pega con el escudo a los %.2f s' % K.G_ESC), ('Doble', 'pega a los %s s' % S_(K.G_DOB)),
            ('Patada', '«¡Este es... MI CORRAL!»: la patada pega a los %.2f s y empuja' % K.G_PAT), ('Espolonazo', 'colgado del aire, corta con los espolones a los %s s' % S_(K.G_ESP)), ('Escudo_volador', 'el escudo pega de ida a los %.2f s y de vuelta a los %.2f s, con un pollito arriba' % K.G_VOL),
            ('Jabalina', 'la lanza pega a los %.2f s y la espada a los %.2f s; dos pollitos le devuelven la lanza' % K.G_JAB), ('Falange', 'seis gallos de luz a sus costados: tres empujones a los %s s' % S_(K.G_FAL)),
            ('Lluvia', '«¡Fuego!»: siete lápices, clavos y fósforos desde los %.2f s, uno cada %.2f s; el suelo avisa antes' % (K.G_LLU[0], K.G_LLU[1] - K.G_LLU[0])), ('Testudo', 'la tortuga: un domo de escudos de luz que revienta a los %.2f s' % K.G_TES),
            ('Furia', 'golpea el escudo tres veces y a la cuarta (%.2f s) arde' % K.G_FUR[3]), ('Canto', 'EL CANTO DEL ALBA: siete puntas de la cresta se encienden, una cada %.2f s desde los %.2f; canta a los %.2f s y el rayo de sol barre el suelo hasta los %.2f s' % (K.PRENDE[1] - K.PRENDE[0], K.PRENDE[0], K.G_CAN, K.BARRE_T[1])),
            ('Impacto', 'le pegan'), ('Impacto_fuerte', 'sale despedido, cae sentado y el casco le queda girando'), ('Aturdido', 'mareado: ve pollitos'), ('Victoria', 'levanta la lanza con su tropa y canta cortito'),
            ('Muerte', 'aguanta de pie, saluda y cae sobre su escudo; sigue con Derrotado'), ('Derrotado', 'tendido sobre el escudo: los pollitos lo levantan en andas'), ('Aparecer', 'vuelve como vino al mundo: sale de un huevo gigante a los %.2f s' % K.G_APA)]
PELEA = ['Estocada', 'Barrido', 'Escudazo', 'Doble', 'Patada', 'Espolonazo', 'Escudo_volador', 'Jabalina', 'Falange', 'Lluvia', 'Testudo', 'Furia', 'Canto', 'Impacto', 'Impacto_fuerte']
SIGUE = {'Alerta': 'Guardia', 'Muerte': 'Derrotado', **{a: 'Guardia' for a in PELEA}}
COMBATE = ['Alerta', 'Estocada', 'Barrido', 'Escudazo', 'Doble', 'Patada', 'Escudo_volador', 'Jabalina', 'Impacto_fuerte', 'Espolonazo', 'Lluvia', 'Testudo', 'Furia', 'Falange', 'Canto', 'Descansar', 'Victoria']
#          a qué distancia va el zorro, cuántos grados a su izquierda y los golpes: [segundo, hacia atrás, de lado, tope]
RIVAL = {'Alerta': (3.6, 0, []), 'Guardia': (3.3, 0, []), 'Estocada': (3.35, 0, [[K.G_EST, 4.4, .5]]), 'Barrido': (3.2, 0, [[K.G_BAR, 1.5, 5.0]]), 'Escudazo': (2.45, 0, [[K.G_ESC, 6.4, -.6]]), 'Doble': (3.45, 0, [[K.G_DOB[0], 3.8, .5], [K.G_DOB[1], 6.0, -.4]]), 'Patada': (2.35, 0, [[K.G_PAT, 10.5, .2, 1.38]]),
         'Espolonazo': (2.85, 0, [[K.G_ESP[0], 3.6, 1.5], [K.G_ESP[1], 3.6, -1.5], [K.G_ESP[2], 6.6, .3, .9]]), 'Escudo_volador': (4.3, 0, [[K.G_VOL[0], 5.2, 2.5], [K.G_VOL[1], -3.6, -2.5]]), 'Jabalina': (3.05, 0, [[K.G_JAB[0], 5.4, .8], [K.G_JAB[1], 4.6, -3.0]]), 'Falange': (3.33, 0, [[g, 4.4 + i, .5] for i, g in enumerate(K.G_FAL)]),
         'Lluvia': (3.6, 0, [[K.G_LLU[0], 1.8, 1.2], [K.G_LLU[3], 2.2, -1.2], [K.G_LLU[6], 2.6, 1.0]]), 'Testudo': (3.1, 0, [[K.G_TES, 9.0, 1.0, 1.2]]), 'Furia': (3.3, 0, []), 'Canto': (3.5, 21.6, [[3.86, 3.0, 0], [4.92, 5.5, 1.5, .9]]), 'Impacto': (3.0, 0, []), 'Impacto_fuerte': (3.0, 0, []), 'Aturdido': (3.0, 0, [])}
MOLINO = {'Barrido': (K.G_BAR, K.T_BAR + .3, -1), 'Impacto': (-.25, .9, -2), 'Impacto_fuerte': (-.12, 1.1, -3)}

PROYECTO = ep.PROYECTO.replace('Erizo espadachín', 'Gallo espartano')
ACTOR = ep.ACTOR.replace('Erizo_Espadachin', 'Gallo_Espartano').replace('ErizoEspadachin', 'GalloEspartano').replace('Vector3(0, 0.4, 0)', 'Vector3(0, 2.0, 0)').replace('unit_size = 2.0', 'unit_size = 9.0').replace('max_distance = 28.0', 'max_distance = 70.0')
SONIDO = ep.SONIDO.replace('Erizo espadachín', 'Gallo espartano').replace('(polvo, alfileres, estelas)', '(polvo, plumas, estelas)')
_a = '''			if mat != null and not mat.emission_enabled:
'''
assert SONIDO.count(_a) == 1
SONIDO = SONIDO.replace(_a, '''			if mat != null and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:      # los velos (el sol, el domo, los gallos de luz) suman luz en vez de tapar
				mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
				mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mat.albedo_color = Color(mat.emission.r, mat.emission.g, mat.emission.b, mat.albedo_color.a)
				mat.emission_enabled = false
				mat.cull_mode = BaseMaterial3D.CULL_DISABLED
				mat.disable_fog = true
			elif mat != null and mat.shading_mode != BaseMaterial3D.SHADING_MODE_UNSHADED and not mat.emission_enabled:
''')
VISOR_T = '''[gd_scene load_steps=5 format=3]

[ext_resource path="res://visor.gd" type="Script" id="1"]
[ext_resource path="res://Actor.tscn" type="PackedScene" id="2"]
[ext_resource path="res://corral/Granja.glb" type="PackedScene" id="3"]
[ext_resource path="res://corral/Zorro.glb" type="PackedScene" id="4"]

[node name="Visor" type="Node3D"]
script = ExtResource("1")

[node name="Granja" parent="." instance=ExtResource("3")]

[node name="Zorro" parent="." instance=ExtResource("4")]

[node name="Gallo" parent="." instance=ExtResource("2")]

[node name="Camara" type="Camera3D" parent="."]
fov = 34.0
near = 0.05
far = 420.0
current = true
'''
VISOR = '''extends Node3D
# Visor del Gallo Espartano: el corral, su tropa de cinco pollitos y un zorro de paja para entrenar.

const Tropa := preload("res://tropa_pollitos.gd")
const ACCIONES := [%s]
const SIGUE := {%s}                        # con qué sigue cada acción (las demás vuelven a Idle)
const AVANCE := {%s}                       # metros por segundo: las marchas son ciclos en el sitio y aquí da vueltas al corral
const RIVAL := {%s}                        # a qué distancia va el zorro, cuántos grados a su izquierda y cada golpe: [segundo, atrás, de lado, tope]
const MOLINO := {%s}                       # el zorro gira sobre el poste: [desde, hasta, vueltas]
const COMBATE := [%s]                      # el botón «Combate» las encadena
const LUZ := {"Canto": [[0, 1], [0.8, 0.92], [3.2, 0.34], [3.78, 0.28], [3.92, 1.35], [4.3, 1.12], [5.3, 1.05], [6.0, 1.0]],
	"Furia": [[0, 1], [0.9, 0.72], [1.30, 0.60], [1.40, 1.20], [2.2, 1.0]], "Muerte": [[0, 1], [3.0, 0.94], [4.6, 0.84]]}
const QUEMA := %.2f                        # el segundo del Canto en que el rayo de sol pasa por encima del zorro
const RUEDO := 2.5
const DUELO := Vector3(-0.55, 0, -0.45)                                 # dónde se para él cuando hay rival
const MIRA := 0.419                                                     # y hacia dónde mira (24 grados)
var cadena := -1
var giro := 0.18
var altura := 0.05
var distancia := 8.4
var foco := Vector3(0, 1.75, 0)
var foco_va := foco
var anim: AnimationPlayer
var actual := 0
var sonando := "Idle"
var vuelta := 0.0
var con_rival := true
var con_tropa := true
var ritmo := 1.0
var pausado := false
var antes := -1.0
var reloj := 0.0
var andas := 0.0                                                        # cuánto hace que los pollitos lo cargan
var ambiente: Environment
var cielo: ProceduralSkyMaterial
var luces: Array[DirectionalLight3D] = []
var fuerzas: Array[float] = []
var tropa: Node3D
var piezas := {}
var reposo := {}
var pintura: Array[StandardMaterial3D] = []
var humo: CPUParticles3D
var cuerpo := Vector2.ZERO                                              # el muñeco cuelga de un resorte: el cuerpo, su velocidad, la cabeza y la suya
var cuerpo_v := Vector2.ZERO
var cabeza := Vector2.ZERO
var cabeza_v := Vector2.ZERO
var tope := 0.55
var hollin := 0.0
@onready var gallo: Node3D = $Gallo
@onready var zorro: Node3D = $Zorro

func _ready() -> void:
	get_tree().auto_accept_quit = false
	_ambiente()
	_pintar($Granja, Color(0.535, 0.515, 0.515))                           # el corral, un tono más apagado que él
	_pintar(zorro, Color(0.60, 0.60, 0.60), true)
	for n in ["Torso", "Cabeza", "Cola", "BrazoD", "BrazoI", "OrejaD", "OrejaI"]:
		piezas[n] = zorro.find_child(n, true, false)
		reposo[n] = (piezas[n] as Node3D).transform
	tropa = Tropa.new()
	add_child(tropa)
	tropa.preparar(gallo, "res://pollitos")
	_pintar(tropa, Color(0, 0, 0, 0))
	anim = gallo.animador
	anim.animation_finished.connect(_al_terminar)
	_menu()
	_preparar("Idle")
	_camara()

func _pintar(n: Node, tono: Color, guardar := false) -> void:
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var malla := m as MeshInstance3D
		if malla.mesh == null:
			continue
		if "Efectos" in malla.name:
			malla.lod_bias = 128.0
			malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for s in malla.mesh.get_surface_count():
			var mat := malla.mesh.surface_get_material(s) as StandardMaterial3D
			if mat == null or mat.emission_enabled:
				continue
			mat.vertex_color_use_as_albedo = true
			mat.vertex_color_is_srgb = true
			if tono.a > 0.0:
				mat.albedo_color = tono
			if guardar and not pintura.has(mat):
				pintura.append(mat)

func _ambiente() -> void:
	cielo = ProceduralSkyMaterial.new()
	cielo.sky_top_color = Color("3b69ad")
	cielo.sky_horizon_color = Color("ffc283")
	cielo.sky_curve = 0.11
	cielo.ground_bottom_color = Color("6a5a4a")
	cielo.ground_horizon_color = Color("e8b98a")
	cielo.sun_angle_max = 17.0
	cielo.sun_curve = 0.07
	var s := Sky.new()
	s.sky_material = cielo
	var e := Environment.new()
	ambiente = e
	e.background_mode = Environment.BG_SKY
	e.sky = s
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("a9baf0")
	e.ambient_light_energy = 0.44
	e.glow_enabled = true
	e.glow_intensity = 0.42
	e.glow_strength = 0.9
	e.glow_hdr_threshold = 1.02
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.08
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("e8b488")
	e.fog_density = 0.85
	e.fog_depth_begin = 16.0
	e.fog_depth_end = 150.0
	e.fog_depth_curve = 0.9
	e.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	#         giro, color, fuerza, sombra: la de adelante, la del atardecer por la espalda y un poco de cielo
	for q in [[Vector3(-38, -34, 0), "fff0d6", 1.02, true], [Vector3(-13, 156, 0), "ffac5c", 0.62, false], [Vector3(-20, 70, 0), "8fb4ff", 0.30, false]]:
		var l := DirectionalLight3D.new()
		l.rotation_degrees = q[0]
		l.light_color = Color(str(q[1]))
		l.light_energy = q[2]
		l.shadow_enabled = q[3]
		l.shadow_blur = 1.2
		l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		l.directional_shadow_max_distance = 26.0
		l.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
		add_child(l)
		luces.append(l)
		fuerzas.append(l.light_energy)
	var sol := DirectionalLight3D.new()                                     # solo se ve en el cielo
	sol.rotation_degrees = Vector3(-11, 163, 0)
	sol.light_color = Color("ffe7bd")
	sol.light_energy = 1.5
	sol.sky_mode = DirectionalLight3D.SKY_MODE_SKY_ONLY
	sol.light_angular_distance = 1.5
	add_child(sol)
	humo = CPUParticles3D.new()                                             # lo que queda del zorro después del canto
	var bola := QuadMesh.new()
	var tinta := StandardMaterial3D.new()
	var degrade := GradientTexture2D.new()
	degrade.gradient = Gradient.new()
	degrade.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	degrade.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)])
	degrade.fill = GradientTexture2D.FILL_RADIAL
	degrade.fill_from = Vector2(0.5, 0.5)
	degrade.fill_to = Vector2(1.0, 0.5)
	tinta.albedo_texture = degrade
	tinta.albedo_color = Color(0.13, 0.11, 0.12, 0.42)
	tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tinta.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	tinta.vertex_color_use_as_albedo = true
	bola.material = tinta
	humo.mesh = bola
	humo.emitting = false
	humo.amount = 14
	humo.lifetime = 2.6
	humo.direction = Vector3(0, 1, -0.1)
	humo.spread = 12.0
	humo.gravity = Vector3.ZERO
	humo.initial_velocity_min = 0.7
	humo.initial_velocity_max = 1.0
	humo.scale_amount_min = 0.8
	humo.scale_amount_max = 1.5
	humo.position = Vector3(0, 1.7, 0)
	zorro.add_child(humo)

# Con el canto se apaga el corral; con la furia, tiembla la luz.
func _alumbrar(k: float) -> void:
	for i in luces.size():
		luces[i].light_energy = fuerzas[i] * (k if i != 1 else lerpf(1.0, k, 0.35))
	ambiente.ambient_light_energy = 0.44 * lerpf(1.0, k, 0.70)
	cielo.energy_multiplier = lerpf(1.0, k, 0.55)
	ambiente.fog_light_energy = lerpf(1.0, k, 0.55)

func _menu() -> void:
	var fila := HBoxContainer.new()
	fila.position = Vector2(12, 12)
	add_child(fila)
	var menu := OptionButton.new()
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
	_boton(fila, "Sin tropa", func(b):
		con_tropa = not con_tropa
		tropa.visible = con_tropa
		b.text = "Sin tropa" if con_tropa else "Con tropa")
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
	gallo.get_node("Voz").stream_paused = pausado
	gallo.get_node("Voz").pitch_scale = maxf(ritmo, 0.25)

# Pone a los dos donde esta acción los necesita. Si «sigue» a otra, nadie se mueve de donde quedó.
func _preparar(a: String, sigue := false) -> void:
	sonando = a
	antes = -1.0
	andas = 0.0
	_alumbrar(0.84 if a == "Derrotado" else 1.0)
	if a != "Derrotado":
		gallo.position.y = 0.0
		gallo.rotation.z = 0.0
	if not sigue:
		var duelo: bool = con_rival and RIVAL.has(a)
		hollin = 0.0
		zorro.visible = duelo
		tropa.estorbos = []
		if AVANCE.has(a):
			_ronda()
			tropa.al_lugar("columna", "Marcha")
		else:
			gallo.position = DUELO if duelo else Vector3.ZERO
			gallo.rotation.y = MIRA if duelo else 0.0
			if RIVAL.has(a) and a != "Alerta" and tropa.pollos[0]["lugar"] != "pelea":
				tropa.al_lugar("pelea", "Guardia")                                 # la tropa ya está en su puesto cuando empieza el golpe
		if duelo:
			var hacia := MIRA + deg_to_rad(float(RIVAL[a][1]))
			zorro.position = DUELO + Vector3(sin(hacia), 0, cos(hacia)) * float(RIVAL[a][0])
			zorro.rotation.y = MIRA + deg_to_rad(228.0)                        # de medio lado, para que se le vea la cara
			tropa.estorbos = [[Vector2(zorro.position.x, zorro.position.z), 0.80]]
	tropa.haz(a)

func _ronda() -> void:
	gallo.position = Vector3(sin(vuelta) * RUEDO, 0, 0.4 + cos(vuelta) * RUEDO)
	gallo.rotation.y = vuelta + PI / 2

func elegir(i: int) -> void:
	actual = i
	var a: String = ACCIONES[i]
	_camara_de(a, con_rival and RIVAL.has(a))
	repetir()

func combate() -> void:
	cadena = 0
	_camara_de(COMBATE[0], con_rival)
	_preparar(COMBATE[0])
	gallo.reproducir(sonando)

func repetir() -> void:
	cadena = -1
	_preparar(ACCIONES[actual])
	gallo.reproducir(sonando)

func _camara_de(a: String, duelo: bool) -> void:
	giro = 0.18
	altura = 0.05
	distancia = 8.4
	foco_va = Vector3(0, 1.75, 0)
	if AVANCE.has(a):
		giro = 0.0
		altura = 0.17
		distancia = 13.0
		foco_va = Vector3(0, 1.35, 0)
	elif duelo:
		giro = -0.66
		altura = 0.05
		distancia = 9.6
		foco_va = Vector3(0.40, 1.60, 0.95)
	if a == "Canto":
		giro = -0.20
		altura = 0.02
		distancia = 12.8
		foco_va = Vector3(0.10, 2.15, 0.5)
	elif a in ["Falange", "Lluvia", "Testudo", "Escudo_volador"]:
		giro = -0.50
		altura = 0.09
		distancia = 11.8 if a == "Falange" else 10.6
	elif a == "Espolonazo":
		altura = -0.02
		distancia = 10.0
		foco_va.y = 2.05
	elif a in ["Revista", "Victoria"]:
		giro = -0.55 if a == "Revista" else 0.10
		altura = 0.08
		distancia = 9.6
		foco_va = Vector3(0.1, 1.55, 0.9)
	elif a in ["Muerte", "Derrotado"]:
		giro = 0.56
		altura = 0.20
		distancia = 8.2
		foco_va = Vector3(0.25, 1.05, -0.2)
	elif a == "Aparecer":
		distancia = 9.6

func _al_terminar(k: StringName) -> void:
	if cadena >= 0:
		cadena += 1
		if cadena < COMBATE.size():
			var a: String = COMBATE[cadena]
			_camara_de(a, con_rival)
			_preparar(a, not RIVAL.has(a))
			gallo.reproducir(sonando)
			return
		cadena = -1
	var b: String = SIGUE.get(String(k), "Idle")
	_preparar(b, true)
	gallo.reproducir(b)

func _process(delta: float) -> void:
	var paso := 0.0 if pausado else delta * ritmo
	reloj += paso
	var t := 0.0
	if AVANCE.has(sonando):
		vuelta += AVANCE[sonando] / RUEDO * paso
		_ronda()
	elif sonando == "Derrotado":                                            # con el escudo o sobre el escudo
		andas += paso
		if con_tropa:
			var k := smoothstep(1.3, 1.9, andas)
			gallo.position.y = 0.64 * k + 0.025 * k * absf(sin(reloj * 9.8))
			gallo.rotation.z = 0.030 * k * sin(reloj * 9.8)
	elif anim.current_animation == sonando:
		t = anim.current_animation_position
		if LUZ.has(sonando):
			_alumbrar(_valor(LUZ[sonando], t))
	_zorro(t, paso)
	antes = t
	tropa.avanza(paso)
	foco = foco.lerp(foco_va, 1.0 - exp(-6.0 * delta))
	_camara()

func _zorro(t: float, paso: float) -> void:
	if not zorro.visible:
		humo.emitting = false
		return
	var hacia := zorro.position - gallo.position
	hacia.y = 0.0
	hacia = hacia.normalized().rotated(Vector3.UP, -zorro.rotation.y)
	if RIVAL.has(sonando):
		for g in RIVAL[sonando][2]:
			if antes < float(g[0]) and t >= float(g[0]):
				var f := float(g[1])
				var l := float(g[2])
				cuerpo_v += Vector2(f * hacia.z - l * hacia.x, -f * hacia.x - l * hacia.z)
				cabeza_v += -1.5 * f * Vector2(hacia.z, -hacia.x)
				tope = float(g[3]) if g.size() > 3 else 0.55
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
	_pieza("OrejaD", Basis.from_euler(Vector3(cabeza.x * 0.8, 0, 0)))
	_pieza("OrejaI", Basis.from_euler(Vector3(cabeza.x * 0.8, 0, 0)))
	if sonando == "Canto":
		hollin = maxf(hollin, clampf((t - QUEMA) / 0.35, 0.0, 1.0))
	humo.emitting = hollin > 0.5
	for mat in pintura:
		mat.albedo_color = Color(0.60, 0.60, 0.60).lerp(Color(0.085, 0.075, 0.08), hollin)

func _pieza(n: String, b: Basis) -> void:
	(piezas[n] as Node3D).transform = reposo[n] * Transform3D(b, Vector3.ZERO)

func _valor(L: Array, t: float) -> float:
	for i in range(1, L.size()):
		if t <= float(L[i][0]):
			return lerpf(float(L[i - 1][1]), float(L[i][1]), smoothstep(0.0, 1.0, (t - float(L[i - 1][0])) / (float(L[i][0]) - float(L[i - 1][0]))))
	return float(L[-1][1])

func _camara() -> void:
	$Camara.position = foco + distancia * Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
	$Camara.position.y = maxf($Camara.position.y, 0.16)
	$Camara.look_at(foco)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
		giro = wrapf(giro - e.relative.x * 0.009, -PI, PI)
		altura = clampf(altura + e.relative.y * 0.006, -0.10, 1.40)
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			distancia = maxf(2.0, distancia - 0.45)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distancia = minf(18.0, distancia + 0.45)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
		repetir()

func _notification(que: int) -> void:
	if que == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		gallo.detener()
		await get_tree().create_timer(0.15).timeout
		get_tree().quit()
'''
LEEME = '''FERAL WARS   /   Gallo espartano   ·   MINIJEFE

Un general viejo de gallinero que se toma la guerra muy en serio. Tranquilo, camina con el pecho afuera y el casco abierto, pasándoles revista a cinco pollitos que creen que son un ejército; en cuanto hay pelea, el casco se le cierra de un golpe y solo quedan los ojos, el escudo y la punta de la lanza. Nadie sabe que adentro del escudo lleva pegado el dibujo que ellos le hicieron.

Descomprime el paquete, importa Gallo_Espartano/project.godot en Godot (4.7 o más nuevo) y pulsa F5. Arrastra para girar y usa la rueda para acercarte. Elige una acción en el menú y pulsa Espacio para repetirla. En los ataques aparece un zorro de paja que recibe los golpes; "Sin rival" lo saca, "Sin tropa" manda a los pollitos a dormir, "Lento" muestra todo a un cuarto de velocidad y "Combate" encadena una pelea entera, del «te vio» a la victoria. Al caminar, avanzar y correr da vueltas por el corral.

Gallo_Espartano.glb trae el modelo y las 35 animaciones, con sus efectos adentro (estelas, plumas, polvo, la falange y el domo de luz, los lápices que llueven, el rayo de sol). Actor.tscn le suma los sonidos: mantén la carpeta audio junto a sonido.gd. Para lanzar una acción usa reproducir("Estocada") en la instancia del actor; también guarda los efectos que hayan quedado a medias.

pollitos trae a la tropa: Chispa (pelea con un fósforo prendido), Nuez (media nuez y un maíz en un palito), Casquete (el casco le queda grande y no ve nada), Bandera (lleva el estandarte) y Pulga (el más chico, siempre llega al final). Cada uno tiene sus 20 animaciones. tropa_pollitos.gd les da las órdenes: con preparar(gallo, "res://pollitos") los trae, con haz("Falange") hacen lo que les toca en esa acción del general y con avanza(delta) se mueven en cada cuadro. corral es solo el escenario.

Mide 3,66 m hasta la punta de la cresta (dos gatos) y mira hacia +Z. Las marchas son ciclos en el sitio; para que las patas no patinen tiene que avanzar, en metros por segundo:
%s
Las gracias salen de Idle y vuelven a Idle; lo de pelea sale de Guardia y vuelve a Guardia (Alerta entra y Descansar sale). Es solo el modelo: sin inteligencia, daño ni colisiones. Todavía no está puesto en el juego.

%s
'''

def duraciones(glb):
    f = open(glb, 'rb').read(); g = json.loads(f[20:20 + struct.unpack('<I', f[12:16])[0]]); return {a['name'].replace('_loop', ''): (max(g['accessors'][s['input']]['max'][0] for s in a['samplers']), a['name'].endswith('_loop')) for a in g['animations']}
def armar(glb, granja, zorro, pollitos, audio, salida, video=None):
    t = tempfile.mkdtemp(); d = os.path.join(t, 'Gallo_Espartano'); [os.makedirs(os.path.join(d, q)) for q in ('audio', 'pollitos', 'corral')]; w = lambda n, s: open(os.path.join(d, n), 'w', encoding='utf-8').write(s); D = duraciones(glb)
    assert sorted(D) == sorted(a for a, _ in ACCIONES), set(D) ^ {a for a, _ in ACCIONES}
    shutil.copy(glb, os.path.join(d, 'Gallo_Espartano.glb')); shutil.copy(granja, os.path.join(d, 'corral/Granja.glb')); shutil.copy(zorro, os.path.join(d, 'corral/Zorro.glb')); shutil.copy(os.path.join(os.path.dirname(AQUI), 'arte3d/pruebas/gallo/tropa_pollitos.gd'), os.path.join(d, 'tropa_pollitos.gd'))
    im = lambda ruta: w(ruta + '.import', ep.IMPORTA.replace('Erizo_Espadachin.glb', ruta)); im('Gallo_Espartano.glb')
    for p in POLLITOS: shutil.copy(os.path.join(pollitos, 'Pollito_%s.glb' % p), os.path.join(d, 'pollitos')); im('pollitos/Pollito_%s.glb' % p)
    for a, _ in ACCIONES: shutil.copy(os.path.join(audio, a + '.wav'), os.path.join(d, 'audio', a + '.wav'))
    li = lambda L: ', '.join('"%s"' % a for a in L); nu = lambda L: '[' + ', '.join(nu(x) if isinstance(x, (list, tuple)) else ('%.3f' % x).rstrip('0').rstrip('.') for x in L) + ']'; dic = lambda E, f: ', '.join('"%s": %s' % (k, f(v)) for k, v in E.items())
    w('project.godot', PROYECTO); w('Actor.tscn', ACTOR); w('Visor.tscn', VISOR_T); w('sonido.gd', SONIDO % ''.join('\t"%s": preload("res://audio/%s.wav"),\n' % (a, a) for a, _ in ACCIONES))
    w('visor.gd', VISOR % (li(a for a, _ in ACCIONES), dic(SIGUE, lambda v: '"%s"' % v), dic(AVANCE, lambda v: '%.2f' % v), dic(RIVAL, nu), dic(MOLINO, nu), li(COMBATE), 4.88))
    co = lambda x: ('%.2f' % x).replace('.', ','); pu = lambda s: ''.join(',' if c == '.' and 0 < i < len(s) - 1 and s[i - 1].isdigit() and s[i + 1].isdigit() else c for i, c in enumerate(s)); tabla = '\n'.join('%02d   %-15s %s s  %-6s %s' % (i + 1, a, co(D[a][0]), 'bucle' if D[a][1] else '', pu(q)) for i, (a, q) in enumerate(ACCIONES))
    w('LEEME.txt', LEEME % ('   '.join('%s %s' % (k, co(v)) for k, v in AVANCE.items()), tabla))
    if os.path.exists(salida): os.remove(salida)
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(t):
            for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, t))
        if video: z.write(video, os.path.basename(video))
    return d

if __name__ == '__main__':
    print(armar(*sys.argv[1:])); print(os.path.getsize(sys.argv[6])//1024, 'KB')
