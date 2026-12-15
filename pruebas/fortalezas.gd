extends Node
const Vista := preload("res://juego3d/mundo/vista_fortaleza.gd")
const Consejo := preload("res://juego/hud/gremio.gd")
var carpeta := OS.get_environment("CAPTURA")

func _ready() -> void:
	var planos := "-- Generado por pruebas/fortalezas.gd con PLANOS=1. Cajas XZ del mapa.\nreturn {\n"
	for reino in ["gatos","perros"]:
		var ultimo := 0
		for n in [1,5,10]:
			var v := Vista.new()
			add_child(v)
			v.size = Vector2(1600,900)
			v.scale = get_viewport().get_visible_rect().size/v.size
			var indice := 0 if reino=="gatos" else 1
			v.preparar(reino,n,Consejo.SIMBOLOS[indice],Consejo.TINTAS[indice])
			await get_tree().physics_frame
			await get_tree().physics_frame
			assert(v.mapa.piezas>ultimo)
			ultimo = v.mapa.piezas
			planos += '  ["%s%d"]={\n' % [reino,n]
			for c in v.mapa._cuerpo.get_children():
				var medio: Vector3 = (c.transform.basis*(c.shape.size*0.5)).abs()
				if c.position.y+medio.y<0.05 or c.position.y-medio.y>1.9:
					continue
				planos += "    {%.3f,%.3f,%.3f,%.3f},\n" % [c.position.x-medio.x,c.position.z-medio.z,c.position.x+medio.x,c.position.z+medio.z]
			planos += "  },\n"
			var espacio := v.mapa.get_world_3d().direct_space_state
			var forma := CapsuleShape3D.new()
			forma.radius = 0.45
			forma.height = 1.85
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = forma
			for lado in [-1,1]:
				var puntos := [v.mapa.ENTRADA,Vector3(0,0,5),Vector3(lado*2.3,0,3),Vector3(lado*2.3,0,-3),Vector3(0,0,-4),Vector3(0,0,-5.5)]
				for j in range(1,puntos.size()):
					var origen: Vector3 = puntos[j-1]
					q.transform = Transform3D(Basis.IDENTITY,origen+Vector3.UP)
					q.motion = puntos[j]-origen
					assert(espacio.cast_motion(q)[0]==1.0)
					assert(not espacio.intersect_ray(PhysicsRayQueryParameters3D.create(origen+Vector3.UP,origen-Vector3.UP)).is_empty())
			print("OK ",reino," nivel ",n," · ",ultimo," bloques · acceso por ambos lados")
			if carpeta!="":
				await foto(v,reino+str(n))
				if n==10:
					v.cerca = true
					v.encuadrar()
					await foto(v,reino+"Plaza")
			v.queue_free()
			await get_tree().process_frame
	planos += "}\n"
	var ruta := "res://servidor/modulos/planos_sede.lua"
	if OS.get_environment("PLANOS")=="1":
		FileAccess.open(ruta,FileAccess.WRITE).store_string(planos)
	else:
		assert(planos==FileAccess.get_file_as_string(ruta))
	print("FORTALEZAS OK")
	get_tree().quit()


func foto(v: Vista,nombre: String) -> void:
	await RenderingServer.frame_post_draw
	v.visor.get_texture().get_image().save_png(carpeta+"/Fortaleza-"+nombre+".png")
