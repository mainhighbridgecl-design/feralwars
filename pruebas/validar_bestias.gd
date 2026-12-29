extends Node
## Abre la exportación externa, recorre todos los clips y compara sus extremos.
func _ready():
	var estado:=GLTFState.new()
	var imp:=GLTFDocument.new()
	var err:=imp.append_from_file(OS.get_environment("ARCHIVO"),estado)
	assert(err==OK)
	var animal:=imp.generate_scene(estado,60)
	add_child(animal)
	var ap:AnimationPlayer=animal.find_children("*","AnimationPlayer",true,false)[0]
	var clips:=ap.get_animation_list()
	var drag:=clips.has("Aleteo")
	assert(clips.size()==(14 if drag else 11))
	var punta=animal.find_child("borla",true,false)
	var pata=animal.find_child("delD_pie",true,false)
	var boca=animal.find_child("mandibula",true,false)
	var ala=animal.find_child("punta_a",true,false)
	var nodos=animal.find_children("*","Node3D",true,false)
	for anim in clips:
		ap.play(anim)
		ap.advance(0)
		var iniciales:=nodos.map(func(n):return n.global_transform)
		var cen=punta.global_position
		var ini=pata.global_position
		var mov:=0.
		var pies:=0.
		var minimo:=100.
		var maximo:=-100.
		var inferior:=100.
		var superior:=-100.
		var t:float=ap.current_animation_length
		for i in range(121):
			ap.seek(t*i/120.,true)
			mov=maxf(mov,cen.distance_to(punta.global_position))
			pies=maxf(pies,ini.distance_to(pata.global_position))
			minimo=minf(minimo,boca.rotation.x)
			maximo=maxf(maximo,boca.rotation.x)
			if drag:
				inferior=minf(inferior,ala.global_position.y)
				superior=maxf(superior,ala.global_position.y)
		for i in nodos.size():
			assert(nodos[i].global_transform.origin.distance_to(iniciales[i].origin)<.001)
			for eje in 3:assert(nodos[i].global_basis[eje].distance_to(iniciales[i].basis[eje])<.001)
		print(anim,"  ",snapped(t,.001)," s   cola ",snapped(mov,.001),"  pata ",snapped(pies,.001),"  boca ",snapped(maximo-minimo,.001),"  ala ",snapped(superior-inferior,.001) if drag else "—")
		if anim=="Carrera":assert(pies>.86 and mov>.037 and absf(t-1.)<.001)
		if anim=="Trote":assert(pies>.59 and absf(t-4./3.)<.001)
		if anim=="Rugido":assert(maximo-minimo>.45)
		if anim=="Bufido":assert(maximo-minimo>.1)
		if anim=="Aleteo":assert(superior-inferior>3.4)
		if anim=="Planeo":assert(superior-inferior<.9)
	print("GLB CORRECTO ",clips.size()," animaciones")
	get_tree().quit()
