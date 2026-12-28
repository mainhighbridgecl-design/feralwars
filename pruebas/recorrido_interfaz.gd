extends Node
## Escenas locales, sin iniciar sesión ni modificar partidas. OUT opcional para capturas.
const Entrada := preload("res://juego3d/escenas/entrada.tscn")
var salida := OS.get_environment("OUT")
var serie := OS.get_environment("TOMA")
var video := OS.get_environment("VIDEO") == "1"
var frame := 0

func _ready() -> void:
	Red.al_volver = "inicio"
	var inicio = Entrada.instantiate()
	add_child(inicio)
	await _toma("inicio",90)
	var limites := Rect2(Vector2.ZERO,inicio.size)
	assert(limites.encloses(inicio.caja_cuenta.get_global_rect()))
	for b in inicio._heroes:
		assert(limites.encloses(b.get_global_rect()) and not b.get_global_rect().intersects(inicio.caja_cuenta.get_global_rect()))
	assert(inicio.clave.secret)
	inicio._ojo.button_pressed = true
	assert(not inicio.clave.secret)
	inicio._alternar.pressed.emit()
	assert(inicio.clave.secret and inicio._confirmar.visible and not inicio.boton_gmail.visible)
	await _toma("registro",0)
	inicio._enviar()
	assert(not inicio.mensaje.text.is_empty())
	inicio.usuario.text = "Prueba"
	inicio.clave.text = "simulacion"
	inicio._confirmar.text = "otra"
	inicio._enviar()
	assert(inicio.mensaje.text.contains("coinciden"))
	inicio.usuario.clear()
	inicio.clave.clear()
	inicio._alternar.pressed.emit()
	assert(not inicio._registro and inicio.boton_gmail.visible and inicio._confirmar.text.is_empty())
	inicio.abrir_borrar()
	assert(not inicio.caja_cuenta.visible and inicio.caja_borrar.visible)
	inicio.cerrar_borrar()
	for i in 2:
		inicio._heroes[i].pressed.emit()
		var visor := inicio.get_child(-1)
		await _toma("maine" if i == 0 else "rottweiler",84 if i == 0 else 0)
		assert(inicio.raza == "gato_maine_coon")
		visor.queue_free()
		await get_tree().process_frame
	inicio.caja_cuenta.hide()
	inicio.boton_borrar.hide()
	inicio.caja_lista.show()
	inicio._pintar_lista({"activa":1,"ranuras":[
		{"nombre":"Mynekun","raza":"gato_maine_coon","bando":"gatos","nivel":45},
		{"nombre":"Thor","raza":"perro_rottweiler","bando":"perros","nivel":24}]})
	await _toma("personajes",72)
	assert(inicio._tarjetas.get_child_count() == 3)
	inicio.abrir_creador()
	await _toma("creador",69)
	assert(inicio._stats_raza.get_child_count() == 6)
	print("INICIO OK  ",inicio.size)
	get_tree().quit()

func _toma(nombre: String, duracion: int) -> void:
	for i in (25 if nombre == "inicio" else 4):
		await get_tree().process_frame
	if salida.is_empty(): return
	var n := maxi(1,duracion) if video else 1
	for i in n:
		await RenderingServer.frame_post_draw
		var imagen := get_viewport().get_texture().get_image()
		if i == 0:
			assert(imagen.save_png(salida.path_join(serie+nombre+".png")) == OK)
		if video and duracion > 0:
			assert(imagen.save_jpg(salida.path_join(serie+"entrada_%04d.jpg" % frame),0.97) == OK)
			frame += 1
		await get_tree().process_frame
