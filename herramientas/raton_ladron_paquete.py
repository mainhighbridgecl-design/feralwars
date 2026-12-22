"""Proyecto de Godot listo (y su .zip) del Ratón Ladrón (105): el mismo tipo de paquete que los de Astra.

Raton_Ladron/ : project.godot, Visor.tscn y visor.gd (menú de acciones, pausa, piso que corre), Actor.tscn, sonido.gd,
Raton_Ladron.glb, audio/ (un sonido por acción) y LEEME.txt.

Uso: python3 herramientas/raton_ladron_paquete.py <glb> <carpeta con los wav> <salida.zip> [video.mp4]
"""
import os, shutil, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raton_ladron_clips as rc

AVANCE = {'Caminar': .80, 'Correr': 2.36, 'Acechar': .167}         # m/s, medido con revisar_movimiento.py --pies GarraD,GarraI
#          acción, segundos, bucle, qué hace
ACCIONES = [('Idle', rc.T_IDLE, 'bucle', 'quieto: vigila de reojo y hace girar la daga'), ('Vigilar', rc.T_VIG, 'bucle', 'se estira y alumbra a los lados con el farol de la cola'), ('Olfatear', rc.T_OLF, '', 'huele algo rico y se le abren los ojos'),
            ('Frotar_manos', rc.T_FRO, '', 'guarda la daga y se frota las manos'), ('Contar_moneda', rc.T_CON, '', 'tira una moneda, la muerde y la guarda en el saco'), ('Limpiar_bigotes', rc.T_LIM, '', 'se lava la cara'), ('Risa', rc.T_RIS, '', 'se ríe tapándose la boca'),
            ('Caminar', rc.T_CAM, 'bucle', 'trotecito con el saco rebotando'), ('Correr', rc.T_COR, 'bucle', 'se escapa con el botín'), ('Acechar', rc.T_ACE, 'bucle', 'en puntas de pie'), ('Sorpresa', rc.T_SOR, '', 'te vio: salta y le sale un signo de exclamación'),
            ('Punalada', rc.T_PUN, '', 'pega a los %.2f s' % rc.G_PUN), ('Tajo_doble', rc.T_TAJ, '', 'pega a los %.2f y %.2f s' % (rc.G_TA1, rc.G_TA2)), ('Giro_de_saco', rc.T_GIR, '', 'golpe en círculo; pega desde %.2f s y queda mareado' % rc.G_GIR), ('Trampa', rc.T_TRA, '', 'tira una trampa a 0,76 m: se cierra a los %.2f s' % rc.G_TRA),
            ('Robar', rc.T_ROB, '', 'el manotazo: agarra a los %.2f s' % rc.G_ROB), ('Bomba_de_humo', rc.T_BOM, '', 'desaparece a los 0,60 s'), ('Aparecer', rc.T_APA, '', 'sale del humo de un salto'), ('Voltereta', rc.T_VOL, '', 'mortal hacia atrás en el lugar'), ('Impacto', rc.T_IMP, '', 'le pegan'), ('Impacto_fuerte', rc.T_FUE, '', 'cae sentado y se para'),
            ('Aturdido', rc.T_ATU, 'bucle', 'ojos girando y estrellas'), ('Victoria', rc.T_VIC, '', 'baile del botín'), ('Muerte', rc.T_MUE, '', 'se le abre el saco y vuela todo'), ('Derrotado', rc.T_DER, 'bucle', 'tirado con los ojos en equis')]

PROYECTO = '''config_version=5
[application]
config/name="Ratón ladrón"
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
[ext_resource type="PackedScene" path="res://Raton_Ladron.glb" id="2"]

[node name="RatonLadron" type="Node3D"]
script = ExtResource("1")

[node name="Modelo" parent="." instance=ExtResource("2")]

[node name="Voz" type="AudioStreamPlayer3D" parent="."]
position = Vector3(0, 0.4, 0)
unit_size = 2.0
max_distance = 28.0
volume_db = -4.0
'''
VISOR_T = '''[gd_scene load_steps=3 format=3]

[ext_resource path="res://visor.gd" type="Script" id="1"]
[ext_resource path="res://Actor.tscn" type="PackedScene" id="2"]

[node name="Visor" type="Node3D"]
script = ExtResource("1")

[node name="Raton" parent="." instance=ExtResource("2")]

[node name="Camara" type="Camera3D" parent="."]
fov = 40.0
current = true
'''
SONIDO = '''extends Node3D
# Ratón ladrón: junta cada acción con su sonido, prende la luz del farol y deja todo en su lugar al cambiar de acción.
# Para lanzar una acción: reproducir("Punalada")

@export var inicial: StringName = &"Idle"
@onready var animador: AnimationPlayer = $Modelo.find_children("*", "AnimationPlayer", true, false)[0]
const SONIDOS = {
%s}
var reposo := {}                       # cómo está cada pieza en reposo
var pistas := {}                       # qué piezas mueve cada acción
var farol := OmniLight3D.new()
var bicho: Node3D
var tamano := 1.0

func _ready() -> void:
 _colores()
 $Voz.tree_exiting.connect(detener)
 var raiz := animador.get_node(animador.root_node)
 for n in $Modelo.find_children("*", "Node3D", true, false):
  reposo[n] = n.transform
 var voz := raiz.get_path_to($Voz)
 for clip in animador.get_animation_list():
  var anim := animador.get_animation(clip)
  var usa := {}
  for i in anim.get_track_count():
   if anim.track_get_type(i) in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]:
    usa[raiz.get_node_or_null(anim.track_get_path(i))] = true
  pistas[String(clip)] = usa
  var clave := String(clip).trim_suffix("_loop")
  if SONIDOS.has(clave) and anim.find_track(voz, Animation.TYPE_AUDIO) == -1:
   var i := anim.add_track(Animation.TYPE_AUDIO)
   anim.track_set_path(i, voz)
   anim.audio_track_insert_key(i, 0.0, SONIDOS[clave])
 bicho = $Modelo.find_child("Luciernaga", true, false)
 farol.light_color = Color("f0ec74")
 farol.omni_range = 0.5
 bicho.add_child(farol)
 tamano = maxf(0.001, bicho.global_basis.get_scale().x)
 animador.animation_started.connect(_acomodar)
 reproducir(inicial)

# Las piezas que la acción nueva no mueve (humo, monedas, estelas) vuelven a su lugar: si no, quedarían a la vista.
func _acomodar(clip: StringName) -> void:
 var usa: Dictionary = pistas.get(String(clip), {})
 for n in reposo:
  if not usa.has(n):
   n.transform = reposo[n]

# Prende los colores por vértice: algunas versiones de Godot muestran el cuerpo blanco.
func _colores() -> void:
 for nodo in find_children("*", "MeshInstance3D", true, false):
  var malla := nodo as MeshInstance3D
  if malla == null or malla.mesh == null:
   continue
  for s in malla.mesh.get_surface_count():
   var mat := malla.mesh.surface_get_material(s) as StandardMaterial3D
   if mat != null and not mat.emission_enabled:
    mat.vertex_color_use_as_albedo = true
    mat.vertex_color_is_srgb = true                    # en Compatibility no cambia nada; en Mobile y Forward+ evita que se vea lavado

func reproducir(accion: StringName) -> void:
 var clip := String(accion)
 if not animador.has_animation(clip):
  clip += "_loop"
 if animador.has_animation(clip):
  animador.play(clip)

func detener() -> void:
 animador.stop()
 $Voz.stop()
 $Voz.stream = null

func _process(_delta: float) -> void:
 farol.light_energy = 0.15 * clampf(bicho.global_basis.get_scale().x / tamano, 0.0, 1.0)          # se apaga con la luciérnaga y cuando él desaparece
'''
VISOR = '''extends Node3D

var giro := 0.45
var altura := 0.20
var distancia := 1.6
var foco := Vector3(0, 0.42, 0)
var anim: AnimationPlayer
var actual := 0
var lento := false
const acciones = [%s]
# Marcas del piso: corren al andar para que se vea que avanza (las marchas son ciclos en el sitio). Metros por segundo.
const AVANCE = {%s}
var marcas := Node3D.new()

func _ready():
 get_tree().auto_accept_quit = false
 var fondo := Color("3f5275")
 var cielo := WorldEnvironment.new()
 var e := Environment.new()
 e.background_mode = Environment.BG_COLOR
 e.background_color = fondo
 e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
 e.ambient_light_color = Color(0.86, 0.88, 1.0)
 e.ambient_light_energy = 0.55
 e.glow_enabled = true
 e.glow_intensity = 0.35
 e.glow_strength = 0.85
 e.glow_hdr_threshold = 1.05
 e.fog_enabled = true
 e.fog_mode = Environment.FOG_MODE_DEPTH
 e.fog_light_color = fondo
 e.fog_density = 1.0
 e.fog_depth_begin = 3.5
 e.fog_depth_end = 13.0
 e.fog_sky_affect = 0.0
 cielo.environment = e
 add_child(cielo)
 for i in 2:
  var luz := DirectionalLight3D.new()
  luz.rotation_degrees = Vector3(-42, -32, 0) if i == 0 else Vector3(-18, 150, 0)
  luz.light_color = Color(1, 0.96, 0.90) if i == 0 else Color(0.72, 0.84, 1.0)
  luz.light_energy = 1.15 if i == 0 else 0.75
  luz.shadow_enabled = i == 0
  luz.shadow_blur = 1.4
  luz.directional_shadow_max_distance = 9.0
  add_child(luz)
 # cielo pintado en una esfera: se ve igual en cualquier versión de Godot
 var cupula := MeshInstance3D.new()
 var esfera := SphereMesh.new()
 esfera.radius = 40.0
 esfera.height = 80.0
 esfera.flip_faces = true
 cupula.mesh = esfera
 cupula.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 var grad := Gradient.new()
 grad.offsets = PackedFloat32Array([0.0, 0.30, 0.485, 0.5])
 grad.colors = PackedColorArray([Color("151b30"), Color("2a3858"), fondo, fondo])
 var tex := GradientTexture2D.new()
 tex.gradient = grad
 tex.fill_to = Vector2(0, 1)
 tex.width = 4
 tex.height = 512
 var pintura := StandardMaterial3D.new()
 pintura.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
 pintura.albedo_texture = tex
 pintura.disable_fog = true
 cupula.material_override = pintura
 add_child(cupula)
 var piso := MeshInstance3D.new()
 var m := PlaneMesh.new()
 m.size = Vector2(60, 60)
 var mat := StandardMaterial3D.new()
 mat.albedo_color = Color("232d43")
 m.material = mat
 piso.mesh = m
 piso.position.y = -0.008
 add_child(piso)
 _marcas()
 anim = $Raton.animador
 anim.animation_finished.connect(al_terminar)
 var fila := HBoxContainer.new()
 fila.position = Vector2(12, 12)
 add_child(fila)
 var menu := OptionButton.new()
 menu.focus_mode = Control.FOCUS_NONE
 for k in acciones:
  menu.add_item(k.replace("_", " "))
 menu.item_selected.connect(elegir)
 fila.add_child(menu)
 var btn := Button.new()
 btn.text = "Repetir"
 btn.focus_mode = Control.FOCUS_NONE
 btn.pressed.connect(repetir)
 fila.add_child(btn)
 var pausa := Button.new()
 pausa.text = "Pausa"
 pausa.focus_mode = Control.FOCUS_NONE
 pausa.pressed.connect(func():
  lento = !lento
  anim.speed_scale = 0.0 if lento else 1.0
  $Raton/Voz.stream_paused = lento
  pausa.text = "Continuar" if lento else "Pausa")
 fila.add_child(pausa)
 var info := Label.new()
 info.text = "   Arrastrar para girar   ·   Rueda para acercar   ·   Espacio para repetir"
 fila.add_child(info)
 actualizar()

func _marcas():
 var mat := StandardMaterial3D.new()
 mat.albedo_color = Color("2f3b58")
 for i in range(-14, 15):
  for cruz in 2:
   var raya := MeshInstance3D.new()
   var caja := BoxMesh.new()
   caja.size = Vector3(0.008, 0.002, 8.4) if cruz == 0 else Vector3(8.4, 0.002, 0.008)
   caja.material = mat
   raya.mesh = caja
   raya.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
   raya.position = Vector3(i * 0.3, -0.006, 0) if cruz == 0 else Vector3(0, -0.006, i * 0.3)
   marcas.add_child(raya)
 add_child(marcas)

func _process(delta):
 marcas.position.z = wrapf(marcas.position.z - AVANCE.get(acciones[actual], 0.0) * anim.speed_scale * delta, -0.15, 0.15)

func elegir(i: int):
 actual = i
 var a: String = acciones[i]
 giro = 1.0 if AVANCE.has(a) else 0.45
 altura = 0.42 if a in ["Muerte", "Derrotado"] else 0.20
 distancia = 2.05 if a in ["Muerte", "Derrotado", "Trampa", "Voltereta", "Sorpresa", "Giro_de_saco", "Victoria"] else 1.6
 foco = Vector3(0, 0.22, 0) if a in ["Muerte", "Derrotado"] else (Vector3(0, 0.36, 0.3) if a == "Trampa" else Vector3(0, 0.44, 0))
 actualizar()
 repetir()

func repetir():
 anim.stop()
 $Raton.reproducir(acciones[actual])
 $Raton/Voz.stream_paused = lento

func al_terminar(k):
 $Raton.reproducir("Derrotado" if k == "Muerte" else ("Aparecer" if k == "Bomba_de_humo" else "Idle"))

func actualizar():
 $Camara.position = foco + distancia * Vector3(sin(giro) * cos(altura), sin(altura), cos(giro) * cos(altura))
 $Camara.look_at(foco)

func _unhandled_input(e):
 if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
  giro -= e.relative.x * 0.009
  altura = clampf(altura + e.relative.y * 0.006, 0.045, 1.37)
 if e is InputEventMouseButton and e.pressed:
  if e.button_index == MOUSE_BUTTON_WHEEL_UP: distancia = maxf(0.55, distancia - 0.09)
  if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: distancia = minf(5.0, distancia + 0.09)
 if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
  repetir()
 actualizar()

func _notification(what):
 if what == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
  $Raton.detener()
  await get_tree().create_timer(0.15).timeout
  get_tree().quit()
'''
LEEME = '''FERAL WARS   /   105   Ratón ladrón

El primer mob que se farmea, hecho desde cero con el estilo de los modelos nuevos. Le roba a gatos y a perros, y todo lo que lleva es robado: el collar de un gato con su cascabel le sirve de cinturón, la daga es una espina de pescado, la hombrera es una tapa de botella, un botón cierra la correa, y en el saco lleva un pescado, un hueso, un ovillo de lana, queso, una copa y monedas. En el saco cuelga, de trofeo, la trampa de la que se escapó. En la punta de la cola lleva un farol con una luciérnaga.

Descomprime el paquete, importa Raton_Ladron/project.godot en Godot (4.7 o más nuevo) y pulsa F5. Arrastra para girar y usa la rueda para acercarte. Elige una acción en el menú y pulsa Espacio para repetirla.

El .glb trae el modelo y las 25 animaciones, con sus efectos adentro (humo, monedas, estelas de los tajos, la trampa). Actor.tscn le suma los sonidos y la luz del farol. Mantén la carpeta audio junto a sonido.gd. Para lanzar una acción usa reproducir("Punalada") en la instancia del actor: también guarda los efectos que hayan quedado a medias.

Mide %s m de alto con las orejas. Mira hacia +Z. Las marchas son ciclos en el sitio; para que los pies no patinen tiene que avanzar, en metros por segundo:
%s
El visor vuelve a Idle después de cada acción, salvo Muerte, que pasa a Derrotado, y Bomba_de_humo, que pasa a Aparecer. Es solo el modelo: sin inteligencia, daño ni colisiones. Todavía no está puesto en el juego.

%s
'''

def armar(glb, audio, salida, video=None, alto='0,85'):
    t = tempfile.mkdtemp(); d = os.path.join(t, 'Raton_Ladron'); os.makedirs(os.path.join(d, 'audio')); w = lambda n, s: open(os.path.join(d, n), 'w', encoding='utf-8').write(s)
    shutil.copy(glb, os.path.join(d, 'Raton_Ladron.glb'))
    for a, *_ in ACCIONES: shutil.copy(os.path.join(audio, a + '.wav'), os.path.join(d, 'audio', a + '.wav'))
    w('project.godot', PROYECTO); w('Actor.tscn', ACTOR); w('Visor.tscn', VISOR_T); w('sonido.gd', SONIDO % ''.join(' "%s": preload("res://audio/%s.wav"),\n' % (a[0], a[0]) for a in ACCIONES))
    w('visor.gd', VISOR % (', '.join('"%s"' % a[0] for a in ACCIONES), ', '.join('"%s": %.3f' % q for q in AVANCE.items())))
    co = lambda x, n=2: (('%%.%df' % n) % x).replace('.', ','); tabla = '\n'.join('%02d   %-17s %s s  %-6s %s' % (i + 1, a, co(s), b, q.replace('.', ',')) for i, (a, s, b, q) in enumerate(ACCIONES))
    w('LEEME.txt', LEEME % (alto, '   '.join('%s %s' % (k, co(v)) for k, v in AVANCE.items()), tabla))
    if os.path.exists(salida): os.remove(salida)
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(t):
            for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, t))
        if video: z.write(video, os.path.basename(video))
    return d

if __name__ == '__main__':
    print(armar(*sys.argv[1:])); print(os.path.getsize(sys.argv[3])//1024, 'KB')
