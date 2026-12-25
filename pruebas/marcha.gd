extends Node3D
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
var cam := Camera3D.new()
var jugadores := []
var entrada := Camera3D.new()

func _ready():
	seed(33)
	var sala := preload("res://juego3d/astra/caverna.gd").new()
	add_child(sala)
	sala.construir({"color":"58769a"},2)
	var ambiente := WorldEnvironment.new()
	ambiente.environment = Environment.new()
	ambiente.environment.background_mode = Environment.BG_COLOR
	ambiente.environment.background_color = Color("14203a")
	ambiente.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	ambiente.environment.ambient_light_color = Color("ced6f0")
	ambiente.environment.ambient_light_energy = 0.35
	add_child(ambiente)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-54,-32,0)
	sol.shadow_enabled = true
	sol.directional_shadow_max_distance = 22
	sol.light_color = Color("ffdfba")
	sol.light_energy = 0.65
	add_child(sol)
	add_child(cam)
	cam.fov = 34
	cam.current = true
	add_child(entrada)
	for r in ["gato_siames","perro_rottweiler"]:      # dos razas de cuadros: el Maine Coon ya sale con su propio esqueleto (pruebas/maine_coon.gd)
		var j = Actor.instantiate()
		add_child(j)
		j.poner_raza(r)
		j.poner_equipo({"casco":"legendario","armadura":"legendario","pantalones":"legendario","zapatos":"legendario","arma":"legendario"})
		var rig = j._esqueleto
		assert(rig.activa and rig.get_bone_count()==11 and rig._piezas.size()>=6)
		for pieza in rig._piezas:
			assert(pieza[0].mesh==pieza[2])
			var pesos: PackedFloat32Array = pieza[2].surface_get_arrays(0)[Mesh.ARRAY_WEIGHTS]
			for k in range(0,pesos.size(),4):
				assert(absf(pesos[k]+pesos[k+1]-1.0)<0.001)
		j.poner_calidad_visual(3)
		assert(not rig.activa and rig._piezas[0][0].mesh==rig._piezas[0][1])
		j.poner_calidad_visual(0)
		j.camara = entrada
		j.colocar(Vector3(-1.05 if jugadores.is_empty() else 1.05,0,-9))
		jugadores.append(j)
	var grabar := OS.get_environment("FOTOGRAMAS")
	var tiempo_destello := 0.0
	var comprobado := false
	for i in 168:
		for j in jugadores:
			j.entrada = Vector2.DOWN if (i<65 or i>=124) else Vector2.ZERO
			if i==75:
				j.atacar()
		# Muestra ambos destellos sin crear objetivos ni infligir daño.
		if i == 81:
			for j in jugadores:
				preload("res://juego3d/astra/impacto.gd").emitir(self,j.global_position+Vector3(0,0.9,0.85),j==jugadores[1],0)
		var t := float(i)/24.0
		var centro: Vector3 = jugadores[0].global_position + Vector3(1.05,0.92,0)
		cam.position = centro + Vector3(1.8*sin(t*1.3),1.35,4.55)
		cam.look_at(centro)
		if i==40:
			for j in jugadores:
				assert(j._esqueleto.marcha>0.9 and j.cuadro_activo==0)
				assert(j._esqueleto.get_bone_pose_rotation(5)!=Quaternion.IDENTITY)
		if i>81:
			tiempo_destello += get_process_delta_time()
		if not comprobado and tiempo_destello>0.45:
			comprobado = true
			assert(get_tree().get_node_count_in_group("chispas_astra")==0)
		if grabar=="":
			await get_tree().process_frame
		else:
			await RenderingServer.frame_post_draw
		if grabar!="":
			get_viewport().get_texture().get_image().save_png(grabar+"/%04d.png"%i)
	if not comprobado:
		await get_tree().create_timer(0.46).timeout
		assert(get_tree().get_node_count_in_group("chispas_astra")==0)
	print("OK marcha, equipo, calidad y destellos")
	get_tree().quit()
