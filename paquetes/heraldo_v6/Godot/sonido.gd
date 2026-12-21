extends Node3D

@export var inicial: StringName = &"Idle"
@onready var animador: AnimationPlayer = $Modelo.find_children("*", "AnimationPlayer", true, false)[0]
signal sello
signal columna(dano: int)
@export var dano_columna := 30
var rojo: Node3D
var violeta: Node3D
var luces: Array[OmniLight3D]=[]
var aura: OmniLight3D
var eclipse: Node3D
var marcado := false
var aplicado := false
const SONIDOS = {
 "Idle": preload("res://audio/Idle.wav"),
 "Procesion": preload("res://audio/Procesion.wav"),
 "Retirada": preload("res://audio/Retirada.wav"),
 "Vigilia": preload("res://audio/Vigilia.wav"),
 "Rezo": preload("res://audio/Rezo.wav"),
 "Sentencia": preload("res://audio/Sentencia.wav"),
 "Sello_del_abismo": preload("res://audio/Sello_del_abismo.wav"),
 "Fuego_negro": preload("res://audio/Fuego_negro.wav"),
 "Liturgia": preload("res://audio/Liturgia.wav"),
 "Impacto": preload("res://audio/Impacto.wav"),
 "Aturdido": preload("res://audio/Aturdido.wav"),
 "Victoria": preload("res://audio/Victoria.wav"),
 "Muerte": preload("res://audio/Muerte.wav"),
 "Cenizas": preload("res://audio/Cenizas.wav"),
 "Invocacion": preload("res://audio/Invocacion.wav"),
}
func _ready() -> void:
 $Voz.tree_exiting.connect(detener)
 var raiz := animador.get_node(animador.root_node)
 var pista := raiz.get_path_to($Voz)
 for clip in animador.get_animation_list():
  var clave := String(clip).trim_suffix("_loop")
  if not SONIDOS.has(clave):
   continue
  var anim := animador.get_animation(clip)
  if anim.find_track(pista, Animation.TYPE_AUDIO) != -1:
   continue
  var i := anim.add_track(Animation.TYPE_AUDIO)
  anim.track_set_path(i, pista)
  anim.audio_track_insert_key(i, 0.0, SONIDOS[clave])

 var luz := OmniLight3D.new()
 luz.light_color=Color("ff1939")
 luz.omni_range=0.51
 luz.light_energy=0.68
 luz.position.z=0.12
 $Modelo.find_child("Granate",true,false).add_child(luz)
 eclipse=$Modelo.find_child("Eclipse",true,false)
 aura=OmniLight3D.new()
 aura.light_color=Color("bc40ff")
 aura.omni_range=0.96
 aura.light_energy=0
 $Modelo.find_child("Baculo",true,false).add_child(aura)
 aura.position=Vector3(0,0.48,0.115)
 rojo=$Modelo.find_child("OjoRojoD",true,false)
 violeta=$Modelo.find_child("OjoVioletaD",true,false)
 for lado in [-1,1]:
  var ojo=OmniLight3D.new()
  ojo.omni_range=0.175
  ojo.position=Vector3(lado*0.11,0.22,0.326)
  $Modelo.find_child("Craneo",true,false).add_child(ojo)
  luces.append(ojo)
 reproducir(inicial)

func _process(_dt):
 for ojo in luces:
  ojo.light_color=Color("ff0722").lerp(Color("ad20ff"),clampf(violeta.scale.x/1.7,0,1))
  ojo.light_energy=0.23*rojo.scale.x+0.39*violeta.scale.x*violeta.scale.x
 aura.light_energy=1.25*pow(maxf(0.0,eclipse.scale.y-0.01),2.0) if eclipse.visible else 0.0
 if not animador.is_playing(): return
 var k := animador.current_animation
 var t := animador.current_animation_position
 if k not in ["Sello_del_abismo","Fuego_negro","Liturgia"]: return
 if not marcado and t>=0.33*animador.current_animation_length:
  marcado=true
  sello.emit()
 if not aplicado and ((k=="Fuego_negro" and t>=1.55) or (k=="Liturgia" and t>=2.48)):
  aplicado=true
  columna.emit(dano_columna)

func reproducir(accion: StringName) -> void:
 var clip := String(accion)
 if not animador.has_animation(clip):
  clip += "_loop"
 if animador.has_animation(clip):
  eclipse.visible=clip in ["Sello_del_abismo","Fuego_negro","Liturgia"]
  aplicado=false
  marcado=false
  animador.play(clip)

func detener():
 animador.stop()
 $Voz.stop()
 $Voz.stream = null


