extends Control

const PANEL := preload("res://juego3d/hud/bendiciones.gd")
var pruebas := 0
var errores := 0

func comprobar(condicion: bool, mensaje: String) -> void:
	pruebas += 1
	if not condicion:
		errores += 1
		push_error(mensaje)

func _ready() -> void:
	var p := PANEL.new()
	add_child(p)
	p.set_process(false)
	comprobar(p.entrada.text == "Bendiciones · ×1", "offline muestra base")
	comprobar(p.modos["experiencia"].disabled, "offline no habilita")
	Red.en_mundo = true
	Red.progreso = Progresion.nueva("gato_maine_coon")
	Red.progreso.bolsa["bendicion_15"] = 1
	Red.progreso.bolsa["bendicion_30"] = 1
	p.actualizar({"segundos": 5400, "maximo": 10800, "modo": "experiencia", "activo": true, "cazando": true})
	comprobar(p.reloj.text == "01:30:00 / 03:00:00", "reloj")
	comprobar(p.modos["experiencia"].button_pressed, "modo confirmado")
	comprobar(p.modos["farmeo"].disabled and p.modos["ninguna"].disabled, "combate bloquea cambios")
	comprobar(not p.consumir15.disabled, "consumible disponible")
	p.actualizar({"segundos": 10200, "modo": "ninguna", "pendientes": 1})
	comprobar(p.consumir15.disabled and p.consumir30.disabled, "evita gastar sobre tope")
	comprobar(not p.reclamar.disabled, "premio pendiente")
	p.actualizar({"segundos": 0, "modo": "ninguna", "pendientes": 0})
	comprobar(p.modos["cartas"].disabled, "saldo agotado")
	comprobar("Base ×1 siempre" in p.nota.text, "no hay fatiga")
	comprobar(p.modos["ninguna"].button_pressed and not p.consumir30.disabled, "puede reponer tiempo")
	Red.en_mundo = false
	Red.progreso = null
	print("BENDICIONES UI: %d/%d" % [pruebas-errores, pruebas])
	get_tree().quit(1 if errores else 0)
