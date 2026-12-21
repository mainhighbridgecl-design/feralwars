extends SceneTree
func _init():
 call_deferred("test")
func test():
 var v=load("res://Visor.tscn").instantiate()
 root.add_child(v)
 for i in v.acciones.size():
  v.elegir(i)
  var a=v.anim
  a.advance(0.02)
  assert(a.current_animation.begins_with(v.acciones[i]))
  var clip=a.get_animation(a.current_animation)
  assert(clip.find_track(a.get_node(a.root_node).get_path_to(v.get_node("Heraldo/Voz")),Animation.TYPE_AUDIO)!=-1)
  if i in [6,7,8]:
   var cetro=v.find_child("Baculo",true,false)
   var mano=v.find_child("DerechaMano",true,false)
   var error=0.0
   a.seek(clip.length*.12,true)
   var inicio=mano.global_position.z
   a.seek(clip.length*.32,true)
   print("Avance de la muñeca ",mano.global_position.z-inicio)
   assert(mano.global_position.z-inicio>.55)
   for j in range(32,84):
    a.seek(clip.length*j/100.0,true)
    var punta=cetro.to_global(Vector3(0,0.72,0))
    var direccion=punta.direction_to(Vector3(0,0.48,2.04))
    error=maxf(error,rad_to_deg(cetro.global_basis.y.angle_to(direccion)))
    assert(cetro.global_position.distance_to(mano.to_global(Vector3(-.1,0,.04)))<.002)
   print("Desviación máxima en grados ",error)
   assert(error<1)
  a.seek(clip.length*.63,true)
  for j in 2: v.get_node("Heraldo")._process(0)
  var actor=v.get_node("Heraldo")
  for lado in ["D","I"]:
   var rojo=actor.find_child("OjoRojo"+lado,true,false)
   var violeta=actor.find_child("OjoVioleta"+lado,true,false)
   var trazo=actor.find_child("RastroVioleta"+lado+"0",true,false)
   if i in [6,7,8]:
    assert(violeta.scale.x>2 and rojo.scale.x<.01 and trazo.scale.y>1)
    assert(actor.luces[0].light_energy>1.5)
   elif i<12:
    assert(violeta.scale.x<.01 and rojo.scale.x>1.5 and trazo.scale.y<.01)
   else:
    assert(actor.luces[0].light_energy<.01)
  assert(actor.eclipse.visible==(i in [6,7,8]))
  assert((actor.aura.light_energy>0.1)==(i in [6,7,8]))
  assert(v.vida==(70 if i in [7,8] else 100))
  assert(v.get_node("Heraldo").marcado==(i in [6,7,8]))
  print(i, " ", a.current_animation, " ",v.vida)
 print("OK")
 v.notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)
