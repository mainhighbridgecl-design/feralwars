extends Node
func _ready():
	var estado:=GLTFState.new()
	var imp:=GLTFDocument.new()
	assert(imp.append_from_file(OS.get_environment("ARCHIVO"),estado)==OK)
	var modelo:=imp.generate_scene(estado,60)
	add_child(modelo)
	var ap:AnimationPlayer=modelo.find_child("*", true, false) as AnimationPlayer
	if not ap:ap=modelo.find_children("*","AnimationPlayer",true,false)[0]
	var clips:=ap.get_animation_list()
	print(clips)
	assert(clips.size()==11)
	var punta=modelo.find_child("borla",true,false)
	var pata=modelo.find_child("delD_pie",true,false)
	var jaw=modelo.find_child("mandibula",true,false)
	for anim in clips:
		ap.play(anim)
		ap.advance(0)
		var cen=punta.global_position
		var ini=pata.global_position
		var mx=0.
		var mx2=0.
		var miny=100.
		var hi=-100.
		var a=ap.current_animation_length
		for i in 121:
			ap.seek(a*i/120.,true)
			mx=maxf(mx,cen.distance_to(punta.global_position))
			mx2=maxf(mx2,ini.distance_to(pata.global_position))
			miny=minf(miny,jaw.rotation.x)
			hi=maxf(hi,jaw.rotation.x)
		assert(cen.distance_to(punta.global_position)<.001)
		assert(ini.distance_to(pata.global_position)<.001)
		print(anim," ", snapped(a,.001)," movimiento: ",snapped(mx,.001)," ",snapped(mx2,.001)," boca ",snapped(hi-miny,.001))
		if anim=="Carrera": assert(mx2>1.13 and mx>.32 and abs(a-1.)<.001)
		if anim=="Trote":assert(mx2>.66 and abs(a-4./3.)<.001)
		if anim=="Aullido":assert(hi-miny>.37)
		if anim=="Bostezo": assert(hi-miny>.55)
	print("GLB CORRECTO")
	get_tree().quit()
