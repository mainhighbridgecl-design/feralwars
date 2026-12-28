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
	await _toma("registro",59)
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
	inicio._abrir_gestion()
	await _toma("gestion",0)
	inicio.abrir_borrar()
	assert(not inicio.caja_cuenta.visible and inicio.caja_borrar.visible)
	await _toma("confirmar",0)
	inicio.cerrar_borrar()
	inicio._volver_acceso()
	inicio._pie_info.pressed.emit()
	await _toma("habilidades",0)
	inicio._cerrar_detalle()
	inicio._heroes[1].pressed.emit()
	await _toma("rottweiler",0)
	inicio._heroes[0].pressed.emit()
	assert(inicio.raza == "gato_maine_coon")
	inicio._pintar_lista({"activa":1,"ranuras":[
		{"nombre":"Mynekun","raza":"gato_maine_coon","bando":"gatos","nivel":45},
		{"nombre":"Thor","raza":"perro_rottweiler","bando":"perros","nivel":24}]})
	await _toma("personajes",82)
	assert(inicio._tarjetas.get_child_count() == 3)
	inicio._tarjetas.get_child(1).pressed.emit()
	assert(inicio._lista.activa == 1 and inicio._seleccion == 2)
	await _toma("seleccionPerro",45)
	inicio._eliminar_elegido()
	assert(inicio.caja_borrar_pj.visible and inicio._borrar_ranura == 2)
	await _toma("eliminar",0)
	inicio._borrar_nombre.text = "Incorrecto"
	inicio.confirmar_borrar_personaje()
	assert(inicio._borrar_texto.text.contains("no coincide"))
	inicio._volver_lista()
	assert(inicio._seleccion == 2)
	inicio._tarjetas.get_child(2).pressed.emit()
	await _toma("razas",78)
	assert(inicio._stats_raza.get_child_count() == 6)
	inicio._inspeccionar()
	await _toma("destrezas",63)
	inicio._cerrar_detalle()
	inicio._apariencia()
	await _toma("apariencia",69)
	for opcion in ["hembra","macho"]:
		var boton: Button = inicio._botones_sexo[opcion]
		assert(boton.text.is_empty() and boton.get_node("Simbolo").motivo == opcion)
		boton.pressed.emit()
		assert(inicio.sexo == opcion and boton.get_node("Simbolo").modulate == inicio.DORADO)
		assert(inicio._boton_personalizar.visible == inicio.se_personaliza())
	inicio._validar_nombre()
	assert(not inicio.mensaje_personaje.text.is_empty())
	inicio.cambiar_cara("ojos",1)
	assert(inicio.ojos == 1)
	inicio.abrir_personalizar()
	await _toma("pelaje",65)
	inicio._editor.elegir("pelaje",1)
	inicio._editor._elegir_pestana(3)
	inicio._editor.elegir("ojo",2)
	await _toma("ojos",64)
	inicio._editor._terminar()
	await get_tree().process_frame
	assert(inicio.tonos[0] == 1)
	inicio.abrir_personalizar()
	inicio._editor.elegir("pelaje",2)
	inicio._editor.cerrar(false)
	await get_tree().process_frame
	assert(inicio.tonos[0] == 1)
	assert(inicio._valle.visible)
	inicio._regresar_raza()
	inicio._volver_lista()
	assert(inicio.caja_lista.visible)
	inicio._pintar_lista({"activa":0,"ranuras":[]})
	await _toma("vacio",0)
	assert(inicio.caja_personaje.visible and inicio._paso_raza.visible)
	assert(inicio._volver_creador.text == "Cerrar sesión")
	inicio.elegir_bando("perros")
	inicio.elegir_raza("perro_golden_retriever")
	await _toma("perros",0)
	inicio._apariencia()
	await _toma("perroCara",0)
	assert(not inicio._boton_personalizar.visible)
	print("INICIO OK  ",inicio.size)
	get_tree().quit()

func _toma(nombre: String, duracion: int) -> void:
	for i in (25 if nombre == "inicio" else 11):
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
