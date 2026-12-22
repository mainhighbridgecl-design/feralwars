"""Proyecto de Godot listo (y su .zip) del Búho Hechicero (108), con su biblioteca de noche de escenario y un gato de rival.

Buho_Hechicero/ : project.godot, Visor.tscn y visor.gd (menú de acciones, pausa, cámara lenta, camina y vuela de verdad por la sala), Actor.tscn,
sonido.gd, Buho_Hechicero.glb, Biblioteca.glb, gato/ (el rival), audio/ (un sonido por acción) y LEEME.txt.

Uso: python3 herramientas/buho_hechicero_paquete.py <buho.glb> <biblioteca.glb> <carpeta con los wav> <salida.zip> [video.mp4]
"""
import os, shutil, sys, tempfile, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import buho_hechicero_clips as bc
import buho_hechicero_aire as ba
import erizo_espadachin_paquete as ep

AVANCE = {'Caminar': .58, 'Correr': 2.29, 'Volar': 2.60}                     # m/s, medido con revisar_movimiento.py --pies GarraD,GarraI --piso 0.06
VL = ', '.join('%.2f' % v for v in bc.VELAS_T)
#          acción, segundos, bucle, qué hace
ACCIONES = [('Idle', bc.T_IDLE, 'bucle', 'apoyado en su pluma, lee de reojo el atlas y mira a los lados'), ('Vigilar', bc.T_VIG, 'bucle', 'gira la cabeza casi entera, para un lado y para el otro'), ('Leer', bc.T_LEE, '', 'lee su atlas, se asombra y lo cierra de golpe'), ('Escribir', bc.T_ESC, '', 'escribe una runa en el aire y sale un murciélago de tinta'),
            ('Dormitar', bc.T_DOR, '', 'ronca con globito hasta que el librito lo despierta'), ('Encender_vela', bc.T_VEL, '', 'se le apaga una vela del sombrero y la prende con un chasquido'), ('Acicalarse', bc.T_ACI, '', 'abre un ala y se arregla las plumas'),
            ('Caminar', bc.T_CAM, 'bucle', 'camina con la pluma de bastón'), ('Correr', bc.T_COR, 'bucle', 'se arremanga la túnica y corre'), ('Volar', bc.T_VUE, 'bucle', 'vuela en silencio, con la pluma agarrada de las patas'), ('Sorpresa', bc.T_SOR, '', 'te vio: abre las alas de par en par; termina en Guardia'), ('Guardia', bc.T_GUA, 'bucle', 'en combate, con los libros girando a su alrededor'),
            ('Plumazo', bc.T_PLU, '', 'pega a los %.2f s' % bc.G_PLU), ('Aletazo', bc.T_ALE, '', 'pega a los %.2f s' % bc.G_ALE), ('Luna', bc.T_LUN, '', 'lanza la luna a los %.2f s' % bc.G_LUN), ('Tres_lunas', bc.T_TRE, '', 'salen a los %.2f, %.2f y %.2f s' % bc.G_TRE), ('Murcielagos', bc.T_MUR, '', 'cinco murciélagos de tinta, desde los %.2f s' % (bc.G_MUR + .04)),
            ('Mordisco', bc.T_MOR, '', 'el grimorio muerde a los %.2f y %.2f s' % bc.G_MOR), ('Paginas', bc.T_PAG, '', 'catorce páginas que cortan, desde los %.2f s' % bc.G_PAG), ('Picada', bc.T_PIC, '', 'salta, queda en el aire y cae con las garras a los %.2f s' % bc.G_PIC),
            ('Eclipse', bc.T_ECL, '', 'las cinco velas se apagan a los %s s y revienta a los %.2f s' % (VL, bc.G_ECL)), ('Parada', bc.T_PAR, '', 'para un golpe con el atlas a los %.2f s' % bc.G_PAR), ('Desaparecer', bc.T_DES, '', 'se envuelve en las alas y se esfuma'), ('Aparecer', bc.T_APA, '', 'sale de un remolino de estrellas'),
            ('Enfurecerse', bc.T_FUR, '', 'velas violetas, los libros en ronda y un anillo a los %.2f s' % bc.G_FUR), ('Impacto', bc.T_IMP, '', 'le pegan'), ('Impacto_fuerte', bc.T_FUE, '', 'cae sentado con el sombrero hasta los ojos'), ('Aturdido', bc.T_ATU, 'bucle', 'mareado: una pupila para cada lado'),
            ('Victoria', bc.T_VIC, '', 'cierra el libro, se ríe, abre las alas y saluda'), ('Muerte', bc.T_MUE, '', 'se le apagan las velas una por una y cae sobre sus alas; sigue con Derrotado'), ('Derrotado', bc.T_DER, 'bucle', 'descansa sobre su propia noche'),
            ('Despegar', ba.T_DSP, '', 'tira la pluma al piso, se le sube y despega; sigue con Flotar'), ('Flotar', ba.T_FLO, 'bucle', 'en el aire, parado sobre su pluma como en una tabla'), ('Rasante', ba.T_RAS, '', 'pasa de ida y de vuelta: pega a los %.2f y %.2f s, 2,45 m adelante' % ba.G_RAS), ('Lanza_pluma', ba.T_LAN, '', 'clava la pluma en el piso a los %.2f s, 2,75 m adelante, y la llama de vuelta' % ba.G_LAN),
            ('Lluvia_de_plumas', ba.T_LLP, '', 'quince plumas en tres tandas: se clavan desde los %.2f, %.2f y %.2f s' % tuple(g + ba.VUELA_P - .045 for g in ba.G_LLP)), ('Rayo_de_luna', ba.T_RAY, '', 'el rayo barre el piso de 1,75 a 4,70 m, entre los %.2f y los %.2f s' % ba.G_RAY), ('Bombazo', ba.T_BOM, '', 'el grimorio gigante cae a los %.2f s y mastica a los %.2f y %.2f s' % ba.G_BOM),
            ('Lluvia_de_estrellas', ba.T_EST, '', 'seis estrellas desde los %.2f s, una cada %.2f s, y la grande a los %.2f s' % (ba.G_EST[0], ba.G_EST[1] - ba.G_EST[0], ba.G_EST[6])), ('Impacto_aire', ba.T_IAI, '', 'le pegan arriba y casi se cae'), ('Derribado', ba.T_DRB, '', 'lo botan, le cae la pluma en la cabeza y se levanta; termina en Guardia'), ('Aterrizar', ba.T_ATE, '', 'baja planeando y agarra su pluma; termina en Guardia')]
AIRE = [a for a, *_ in ACCIONES[-11:]]; COMBATE = ['Despegar', 'Rasante', 'Lanza_pluma', 'Lluvia_de_plumas', 'Impacto_aire', 'Rayo_de_luna', 'Bombazo', 'Lluvia_de_estrellas', 'Aterrizar']
SIGUE = {'Sorpresa': 'Guardia', 'Muerte': 'Derrotado', 'Desaparecer': 'Aparecer', **{a: 'Guardia' for a in ('Plumazo', 'Aletazo', 'Luna', 'Tres_lunas', 'Murcielagos', 'Mordisco', 'Paginas', 'Picada', 'Eclipse', 'Parada', 'Enfurecerse', 'Impacto', 'Impacto_fuerte', 'Derribado', 'Aterrizar')}, **{a: 'Flotar' for a in ('Despegar', 'Rasante', 'Lanza_pluma', 'Lluvia_de_plumas', 'Rayo_de_luna', 'Bombazo', 'Lluvia_de_estrellas', 'Impacto_aire')}}
#          a qué distancia se para el gato y en qué segundos recibe (negativo: ataca él)
RIVAL = {'Guardia': (2.6, []), 'Plumazo': (2.30, [bc.G_PLU]), 'Aletazo': (2.30, [bc.G_ALE]), 'Luna': (3.6, [.77]), 'Tres_lunas': (3.6, [1.11, 1.41, 1.71]), 'Murcielagos': (3.6, [1.19, 1.31, 1.43]), 'Mordisco': (2.75, list(bc.G_MOR)), 'Paginas': (3.6, [.77, .92, 1.07, 1.22, 1.37, 1.52, 1.67]), 'Picada': (2.55, [bc.G_PIC]),
         'Eclipse': (2.585, [bc.G_ECL]), 'Parada': (2.75, [-.05]), 'Impacto': (2.45, [-.01]), 'Impacto_fuerte': (2.5, [-.01]),
         'Despegar': (3.4, []), 'Flotar': (3.0, []), 'Rasante': (2.45, list(ba.G_RAS)), 'Lanza_pluma': (3.25, [ba.G_LAN]), 'Lluvia_de_plumas': (3.1, [g + .15 for g in ba.G_LLP]), 'Rayo_de_luna': (3.3, [1.96]), 'Bombazo': (2.75, list(ba.G_BOM)), 'Lluvia_de_estrellas': (2.75, list(ba.G_EST)), 'Impacto_aire': (1.9, [-.01]), 'Derribado': (1.9, [-.01]), 'Aterrizar': (3.4, [])}

PROYECTO = ep.PROYECTO.replace('Erizo espadachín', 'Búho hechicero')
ACTOR = ep.ACTOR.replace('Erizo_Espadachin', 'Buho_Hechicero').replace('ErizoEspadachin', 'BuhoHechicero').replace('Vector3(0, 0.4, 0)', 'Vector3(0, 1.8, 0)').replace('unit_size = 2.0', 'unit_size = 8.0').replace('max_distance = 28.0', 'max_distance = 60.0')
SONIDO = ep.SONIDO.replace('Erizo espadachín', 'Búho hechicero').replace('reproducir("Estocada")', 'reproducir("Luna")').replace('(polvo, alfileres, estelas)', '(lunas, murciélagos, humo)')
VISOR_T = '''[gd_scene load_steps=4 format=3]

[ext_resource path="res://visor.gd" type="Script" id="1"]
[ext_resource path="res://Actor.tscn" type="PackedScene" id="2"]
[ext_resource path="res://Biblioteca.glb" type="PackedScene" id="3"]

[node name="Visor" type="Node3D"]
script = ExtResource("1")

[node name="Biblioteca" parent="." instance=ExtResource("3")]

[node name="Buho" parent="." instance=ExtResource("2")]

[node name="Camara" type="Camera3D" parent="."]
fov = 40.0
near = 0.05
far = 140.0
current = true
'''
VISOR = '''extends Node3D

const ACCIONES = [%s]
const SIGUE = {%s}                        # con qué sigue cada acción (las demás vuelven a Idle)
const AVANCE = {%s}                       # metros por segundo: las marchas son ciclos en el sitio y aquí da vueltas a la alfombra
const RIVAL = {%s}                        # a qué distancia se para el gato y en qué segundos recibe (negativo: pega él)
const LUZ = {"Eclipse": [[0, 1], [1.35, 1], [1.75, .82], [2.15, .68], [2.55, .54], [2.95, .38], [3.70, .26], [3.80, 1.75], [4.10, 1.25], [4.7, 1.0]],
	"Enfurecerse": [[0, 1], [.9, .62], [1.08, .55], [1.12, 1.4], [1.5, 1.05], [2.2, 1]], "Muerte": [[0, 1], [.6, 1], [1.75, .66], [5.2, .72]],
	"Rayo_de_luna": [[0, 1], [.6, .80], [1.2, .62], [1.27, 1.45], [1.5, 1.15], [2.6, 1.15], [3.0, 1]], "Lluvia_de_estrellas": [[0, 1], [.7, .80], [.92, .66], [1.1, .95], [2.2, .78], [4.45, .62], [4.53, 1.8], [4.9, 1.2], [5.4, 1]]}
const AIRE = [%s]                        # las que van por el aire: la altura ya viene en la animación, el nodo no se mueve del piso
const COMBATE = [%s]                     # el botón «Combate aéreo» las encadena
const RUEDO = 2.1
const DUELO = Vector3(-1.20, 0, -0.95)                                  # dónde se para él cuando hay rival
const MIRA = 0.663                                                      # y hacia dónde mira (38 grados)
const DUELO_AIRE = Vector3(-1.30, 0, -1.75)
const MIRA_AIRE = 0.454
var cadena := -1
var giro := 0.30
var altura := 0.06
var distancia := 6.6
var foco := Vector3(0, 1.5, 0)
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
var ambiente: Environment
var luces := []
var fuerzas := []
var gato := Node3D.new()
var cuerpo := Node3D.new()
var quieto: Node3D
var pega: Node3D
@onready var buho: Node3D = $Buho

func _ready() -> void:
	get_tree().auto_accept_quit = false
	_ambiente()
	_pintar($Biblioteca, false)
	add_child(gato)
	gato.add_child(cuerpo)
	cuerpo.position.y = 0.55
	quieto = _gato("res://gato/quieto.glb")
	pega = _gato("res://gato/ataque.glb")
	anim = buho.animador
	anim.animation_finished.connect(_al_terminar)
	_menu()
	_preparar("Idle")
	_camara()

func _gato(ruta: String) -> Node3D:
	var n: Node3D = load(ruta).instantiate()
	n.position.y = -0.55
	cuerpo.add_child(n)
	_pintar(n, true)
	return n

func _pintar(n: Node, todo: bool) -> void:
	for m in n.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(s) as StandardMaterial3D
			if mat != null and (todo or not mat.emission_enabled):
				mat.vertex_color_use_as_albedo = true
				mat.vertex_color_is_srgb = true

func _ambiente() -> void:
	var e := Environment.new()
	ambiente = e
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("14122a")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.74, 1.0)
	e.ambient_light_energy = 0.50
	e.glow_enabled = true
	e.glow_intensity = 0.42
	e.glow_strength = 0.9
	e.glow_hdr_threshold = 1.0
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("1c1a38")
	e.fog_density = 1.0
	e.fog_depth_begin = 8.0
	e.fog_depth_end = 27.0
	e.fog_sky_affect = 0.0
	var cielo := WorldEnvironment.new()
	cielo.environment = e
	add_child(cielo)
	for i in 2:                                                             # la luz de las velas adelante y la de la luna atrás
		var luz := DirectionalLight3D.new()
		luz.rotation_degrees = Vector3(-33, -10, 0) if i == 0 else Vector3(-24, 172, 0)
		luz.light_color = Color(1, 0.92, 0.78) if i == 0 else Color(0.56, 0.70, 1.0)
		luz.light_energy = 1.08 if i == 0 else 0.85
		luz.shadow_enabled = i == 0
		luz.shadow_blur = 1.3
		luz.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		luz.directional_shadow_max_distance = 24.0
		add_child(luz)
		luces.append(luz)
		fuerzas.append(luz.light_energy)
	for q in [[Vector3(-4.0, 1.6, -4.2), Color(1, 0.62, 0.26), 2.6], [Vector3(4.2, 1.7, -3.6), Color(1, 0.62, 0.26), 2.6], [Vector3(0, 3.7, -7.0), Color(0.55, 0.70, 1.0), 2.4]]:
		var foquito := OmniLight3D.new()
		foquito.position = q[0]
		foquito.light_color = q[1]
		foquito.light_energy = q[2]
		foquito.omni_range = 5.5
		add_child(foquito)
		luces.append(foquito)
		fuerzas.append(foquito.light_energy)

# Con el eclipse se apaga la sala; con la furia, tiembla la luz.
func _alumbrar(k: float) -> void:
	for i in luces.size():
		luces[i].light_energy = fuerzas[i] * (k if i != 1 else lerpf(1.0, k, 0.55))
	ambiente.ambient_light_energy = 0.50 * lerpf(1.0, k, 0.60)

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
	_boton(fila, "Combate aéreo", func(_b):
		cadena = 0
		_camara_de("Rayo_de_luna", con_rival)
		_preparar(COMBATE[0])
		buho.reproducir(sonando))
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
	buho.get_node("Voz").stream_paused = pausado
	buho.get_node("Voz").pitch_scale = maxf(ritmo, 0.25)

# Pone a los dos donde esta acción los necesita. Si «sigue» a otra, nadie se mueve de donde quedó.
func _preparar(a: String, sigue := false) -> void:
	sonando = a
	antes = -1.0
	_alumbrar(1.0)
	if AVANCE.has(a):
		gato.visible = false
		foco_va = Vector3(0, 1.9 if a == "Volar" else 1.2, 0)
		return
	if sigue:
		return
	var duelo: bool = con_rival and RIVAL.has(a)
	gato.visible = duelo
	var donde := DUELO_AIRE if a in AIRE else DUELO
	var mira := MIRA_AIRE if a in AIRE else MIRA
	buho.position = donde if duelo else Vector3.ZERO
	buho.rotation.y = mira if duelo else 0.0
	if duelo:
		gato.position = donde + Vector3(sin(mira), 0, cos(mira)) * float(RIVAL[a][0])
		gato.rotation.y = mira + PI

func elegir(i: int) -> void:
	actual = i
	cadena = -1
	var a: String = ACCIONES[i]
	_camara_de(a, con_rival and RIVAL.has(a))
	repetir()

func _camara_de(a: String, duelo: bool) -> void:
	giro = 0.30
	altura = 0.06
	distancia = 6.6
	foco_va = Vector3(0, 1.55, 0)
	if AVANCE.has(a):
		giro = 0.0
		altura = 0.16
		distancia = 10.2
	elif duelo:
		giro = -0.14
		altura = 0.09
		distancia = 7.2
		foco_va = Vector3(-0.2, 1.42, 0)
	if a == "Eclipse" and duelo:                                            # desde acá, el sol negro tapa justo la luna de la ventana
		giro = -0.0905
		altura = 0.2205
		distancia = 8.35
		foco_va = Vector3(-0.02, 1.92, 0.10)
	elif a in AIRE:
		giro = -0.28 if duelo else 0.20
		altura = 0.05
		distancia = 12.0 if a == "Lluvia_de_estrellas" else (11.0 if a in ["Rayo_de_luna", "Bombazo"] else 9.6)
		foco_va = Vector3(-0.2 if duelo else 0.0, 2.95 if a == "Lluvia_de_estrellas" else (2.5 if a in ["Rayo_de_luna", "Bombazo"] else 2.05), 0)
	elif a == "Picada":
		distancia = 8.6
		foco_va.y = 1.9
	elif a in ["Muerte", "Derrotado"]:
		giro = 0.30
		altura = 0.72
		distancia = 7.0
		foco_va = Vector3(0, 0.6, -0.3)

func repetir() -> void:
	cadena = -1
	_preparar(ACCIONES[actual])
	buho.reproducir(sonando)

func _al_terminar(k: StringName) -> void:
	if cadena >= 0:
		cadena += 1
		if cadena < COMBATE.size():
			_preparar(COMBATE[cadena])
			buho.reproducir(sonando)
			return
		cadena = -1
	var a: String = SIGUE.get(String(k), "Idle")
	_preparar(a, true)
	buho.reproducir(a, 0.0 if k == &"Desaparecer" else 0.12)

func _process(delta: float) -> void:
	var paso := 0.0 if pausado else delta * ritmo
	if AVANCE.has(sonando):
		var r := RUEDO + (0.9 if sonando == "Volar" else 0.0)
		vuelta += AVANCE[sonando] / r * paso
		buho.position = Vector3(sin(vuelta) * r, 1.0 if sonando == "Volar" else 0.0, cos(vuelta) * r)
		buho.rotation.y = vuelta + PI / 2
	elif anim.current_animation == sonando:
		var t := anim.current_animation_position
		if LUZ.has(sonando):
			_alumbrar(_valor(LUZ[sonando], t))
		if gato.visible and RIVAL.has(sonando):
			for g in RIVAL[sonando][1]:
				if antes < absf(g) and t >= absf(g) and g > 0.0:
					rapidez += Vector2(5.5 if sonando in ["Eclipse", "Picada", "Rasante", "Lanza_pluma", "Bombazo"] else 2.6, randf_range(-1.3, 1.3))
			var ataca: bool = RIVAL[sonando][1].size() > 0 and float(RIVAL[sonando][1][0]) < 0.0 and t < 0.38
			quieto.visible = not ataca
			pega.visible = ataca
		antes = t
	cuerpo.visible = not (sonando == "Bombazo" and antes > %.2f and antes < 2.06)                                    # se lo tragó el grimorio
	for i in 4:                                                             # el gato se bambolea y vuelve
		rapidez += (-golpe * 150.0 - rapidez * 7.5) * paso / 4.0
		golpe += rapidez * paso / 4.0
	golpe = golpe.clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))
	cuerpo.rotation = Vector3(-golpe.x, 0, golpe.y)
	foco = foco.lerp(foco_va, 1.0 - exp(-6.0 * delta))
	_camara()

func _valor(L: Array, t: float) -> float:
	for i in range(1, L.size()):
		if t <= float(L[i][0]):
			return lerpf(float(L[i - 1][1]), float(L[i][1]), smoothstep(0.0, 1.0, (t - float(L[i - 1][0])) / (float(L[i][0]) - float(L[i - 1][0]))))
	return float(L[-1][1])

func _camara() -> void:
	$Camara.position = foco + distancia * Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
	$Camara.look_at(foco)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
		giro = clampf(giro - e.relative.x * 0.009, -1.15, 1.15)                 # atrás de la cámara no hay pared: la sala está abierta de ese lado
		altura = clampf(altura + e.relative.y * 0.006, 0.02, 1.37)
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			distancia = maxf(2.0, distancia - 0.35)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distancia = minf(13.0, distancia + 0.35)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
		repetir()

func _notification(que: int) -> void:
	if que == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		buho.detener()
		await get_tree().create_timer(0.15).timeout
		get_tree().quit()
'''
LEEME = '''FERAL WARS   /   108   Búho hechicero   ·   ÉLITE

Un mago viejo, sabio y cascarrabias que lleva la noche adentro de las alas: por fuera son plumas de búho; por dentro, estrellas y las fases de la luna. Su bastón es una pluma gigante de escribir con una perla en el medio. En el sombrero le arden cinco velas y lo siguen tres libros: un grimorio con dientes, un atlas de estrellas y un librito que no se le despega.

Descomprime el paquete, importa Buho_Hechicero/project.godot en Godot (4.7 o más nuevo) y pulsa F5. Arrastra para girar y usa la rueda para acercarte. Elige una acción en el menú y pulsa Espacio para repetirla. En los ataques aparece un gato de rival; el botón "Sin rival" lo saca, "Lento" muestra todo a un cuarto de velocidad y "Combate aéreo" encadena el despegue, los ataques desde arriba y el aterrizaje. Al caminar, correr y volar da vueltas por la alfombra.

Buho_Hechicero.glb trae el modelo y las 42 animaciones, con sus efectos adentro (lunas, murciélagos, páginas, plumas, estrellas, humo, el círculo y la columna del eclipse). Actor.tscn le suma los sonidos: mantén la carpeta audio junto a sonido.gd. Para lanzar una acción usa reproducir("Luna") en la instancia del actor; también guarda los efectos que hayan quedado a medias. Biblioteca.glb y gato son solo el escenario.

Mide 2,75 m de alto con el sombrero (un gato y medio) y unos 4 m con las alas abiertas. Mira hacia +Z. Las marchas son ciclos en el sitio; para que los pies no patinen tiene que avanzar, en metros por segundo:
%s
Las gracias salen de Idle y vuelven a Idle; lo de pelea sale de Guardia y vuelve a Guardia; lo del aire sale de Flotar y vuelve a Flotar (Despegar lo sube; Aterrizar y Derribado lo bajan). La altura del vuelo ya viene en la animación: el nodo se queda en el piso, donde está el monstruo. Es solo el modelo: sin inteligencia, daño ni colisiones. Todavía no está puesto en el juego.

%s
'''

def armar(glb, escena, audio, salida, video=None):
    t = tempfile.mkdtemp(); d = os.path.join(t, 'Buho_Hechicero'); os.makedirs(os.path.join(d, 'audio')); os.makedirs(os.path.join(d, 'gato')); w = lambda n, s: open(os.path.join(d, n), 'w', encoding='utf-8').write(s)
    shutil.copy(glb, os.path.join(d, 'Buho_Hechicero.glb')); shutil.copy(escena, os.path.join(d, 'Biblioteca.glb')); g = os.path.join(os.path.dirname(AQUI), 'arte3d/personajes/gato_maine_coon'); shutil.copy(os.path.join(g, 'quieto.glb'), os.path.join(d, 'gato/quieto.glb')); shutil.copy(os.path.join(g, 'ataque2.glb'), os.path.join(d, 'gato/ataque.glb'))
    for a, *_ in ACCIONES: shutil.copy(os.path.join(audio, a + '.wav'), os.path.join(d, 'audio', a + '.wav'))
    dic = lambda D, f: ', '.join('"%s": %s' % (k, f(v)) for k, v in D.items())
    w('project.godot', PROYECTO); w('Buho_Hechicero.glb.import', ep.IMPORTA.replace('Erizo_Espadachin', 'Buho_Hechicero')); w('Actor.tscn', ACTOR); w('Visor.tscn', VISOR_T); w('sonido.gd', SONIDO % ''.join('\t"%s": preload("res://audio/%s.wav"),\n' % (a[0], a[0]) for a in ACCIONES))
    li = lambda L: ', '.join('"%s"' % a for a in L); w('visor.gd', VISOR % (li(a[0] for a in ACCIONES), dic(SIGUE, lambda v: '"%s"' % v), dic(AVANCE, lambda v: '%.2f' % v), dic(RIVAL, lambda v: '[%.3f, [%s]]' % (v[0], ', '.join('%.2f' % x for x in v[1]))), li(AIRE), li(COMBATE), ba.G_BOM[0]))
    co = lambda x, n=2: (('%%.%df' % n) % x).replace('.', ','); tabla = '\n'.join('%02d   %-17s %s s  %-6s %s' % (i + 1, a, co(s), b, q.replace('.', ',')) for i, (a, s, b, q) in enumerate(ACCIONES))
    w('LEEME.txt', LEEME % ('   '.join('%s %s' % (k, co(v)) for k, v in AVANCE.items()), tabla))
    if os.path.exists(salida): os.remove(salida)
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(t):
            for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, t))
        if video: z.write(video, os.path.basename(video))
    return d

if __name__ == '__main__':
    print(armar(*sys.argv[1:])); print(os.path.getsize(sys.argv[4])//1024, 'KB')
