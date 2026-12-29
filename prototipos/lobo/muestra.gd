extends "res://prototipos/lince/muestra.gd"

func preparar_montura():
	jinete.montar("lobo")
	distancia=7.52

func _unhandled_input(e):
	super._unhandled_input(e)
	if not grabando and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_8:
		andar=false
		jinete._montura.automatico=false
		jinete._montura.reaccionar("aullido")

func _reiniciar():
	super._reiniciar()
	distancia=7.52
