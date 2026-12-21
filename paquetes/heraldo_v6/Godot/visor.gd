extends Node3D

var giro := -0.22
var altura := 0.31
var distancia := 3.45
var anim: AnimationPlayer

func _ready():
 get_tree().auto_accept_quit = false
 var cielo := WorldEnvironment.new()
 var e := Environment.new()
 e.background_mode = Environment.BG_COLOR
 e.background_color = Color("473659")
 e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
 e.ambient_light_color = Color("bacfee")
 e.ambient_light_energy = 0.65
 e.glow_enabled = true
 e.glow_intensity = 0.84
 e.tonemap_mode = Environment.TONE_MAPPER_ACES
 e.fog_enabled = true
 e.fog_density = 0.011
 e.fog_light_color = Color("627391")
 cielo.environment = e
 add_child(cielo)
 for i in 2:
  var luz := DirectionalLight3D.new()
  luz.rotation_degrees = Vector3(-47,36,0) if i==0 else Vector3(-24,-146,0)
  luz.light_color = Color("eef4ff") if i==0 else Color("709dff")
  luz.light_energy = 1.36 if i==0 else 2.9
  luz.shadow_enabled = i==0
  add_child(luz)
 var piso := MeshInstance3D.new()
 var m := PlaneMesh.new()
 m.size = Vector2(180,180)
 var mat := StandardMaterial3D.new()
 mat.albedo_color = Color("241c32")
 mat.roughness = 0.43
 m.material = mat
 piso.mesh = m
 piso.position.y = -0.008
 add_child(piso)

 estado.position=Vector2(24,660)
 add_child(estado)
 $Heraldo.columna.connect(golpe)
 $Heraldo.sello.connect(func(): estado.text="Sello activo")
 anim = $Heraldo.animador
 anim.animation_finished.connect(al_terminar)
 actualizar()
 var fila := HBoxContainer.new()
 fila.position = Vector2(12,12)
 add_child(fila)
 var menu := OptionButton.new()
 menu.focus_mode = Control.FOCUS_NONE
 for k in acciones:
  menu.add_item(k.replace("_"," "))
 fila.add_child(menu)
 menu.item_selected.connect(elegir)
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
  $Heraldo/Voz.stream_paused = lento
  pausa.text = "Continuar" if lento else "Pausa")
 fila.add_child(pausa)
 var info := Label.new()
 info.text = "   Arrastrar para girar   ·   Rueda para acercar   ·   Espacio para repetir"
 fila.add_child(info)

var actual := 0
var lento := false
const acciones = ["Idle", "Procesion", "Retirada", "Vigilia", "Rezo", "Sentencia", "Sello_del_abismo", "Fuego_negro", "Liturgia", "Impacto", "Aturdido", "Victoria", "Muerte", "Cenizas", "Invocacion"]
func elegir(i: int):
 actual = i
 giro = -0.32
 altura = 0.31
 distancia = 3.45
 if i in [12,13,14]:
  distancia=3.85
  altura=0.47
  giro=-0.24
 if i in [6,7,8]:
  giro=-1.16
  altura=0.39
  distancia=4.28
 actualizar()
 repetir()

func repetir():
 vida=100
 estado.text=""
 anim.stop()
 $Heraldo.reproducir(acciones[actual])
 $Heraldo/Voz.stream_paused = lento

func al_terminar(k):
 $Heraldo.reproducir("Cenizas" if k=="Muerte" else "Idle")

func actualizar():
 var foco := Vector3(0,0.85,0.85 if actual in [6,7,8] else 0.0)
 $Camara.position = foco + distancia*Vector3(sin(giro)*cos(altura),sin(altura),cos(giro)*cos(altura))
 $Camara.look_at(foco)

func _unhandled_input(e):
 if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT or e is InputEventScreenDrag:
  giro -= e.relative.x*0.009
  altura = clampf(altura+e.relative.y*0.006,0.045,1.37)
 if e is InputEventMouseButton and e.pressed:
  if e.button_index == MOUSE_BUTTON_WHEEL_UP: distancia = maxf(0.47,distancia-0.075)
  if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: distancia = minf(4.5,distancia+0.075)
 if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_SPACE:
  repetir()
 actualizar()

func _notification(what):
 if what == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
  $Heraldo.detener()
  await get_tree().create_timer(0.15).timeout
  get_tree().quit()


var vida:=100
var estado:=Label.new()
func golpe(dano):
 vida=maxi(0,vida-dano)
 estado.text="Fuego negro    ·    Objetivo   %d / 100 PV"%vida
