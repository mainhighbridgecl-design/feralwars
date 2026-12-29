extends Node
## Fotos de la pantalla de personalizar con el Esfinge: FOTOS=/carpeta SEXO=macho|hembra PASOS="p0,p1,pelaje=3,p2,..." (pN abre esa pestaña, rasgo=n elige). Una foto después de cada paso.
const Personalizar := preload("res://juego3d/escenas/personalizar.gd")

func _ready() -> void:
	seed(3)
	var p := Personalizar.new()
	p.precio = int(OS.get_environment("PRECIO"))
	p.oro = 500
	p.abrir(self, OS.get_environment("RAZA") if OS.get_environment("RAZA") != "" else "gato_esfinge", OS.get_environment("SEXO") if OS.get_environment("SEXO") != "" else "macho", {"ojos": 0, "boca": 0, "tonos": []})
	await get_tree().create_timer(0.3).timeout
	var i := 0
	for paso in OS.get_environment("PASOS").split(",", false):
		if paso.contains("="):
			p.elegir(paso.get_slice("=", 0), int(paso.get_slice("=", 1)))
		else:
			p._elegir_pestana(p._grupos[int(paso.substr(1))][1][0])
		RenderingServer.render_loop_enabled = false
		await get_tree().create_timer(1.6).timeout
		RenderingServer.render_loop_enabled = true
		await get_tree().create_timer(0.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%02d_%s.jpg" % [OS.get_environment("FOTOS"), i, paso.replace("=", "")], 0.92)
		i += 1
	get_tree().quit()
