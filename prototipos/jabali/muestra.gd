extends "res://prototipos/lince/muestra.gd"
## Espacio avanza o frena. 8 activa el bufido. Los demás gestos se conservan.
func preparar_montura():
	jinete.montar("jabali")
	distancia=7.13

func _unhandled_input(e):
	super._unhandled_input(e)
	if not grabando and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_8:
		andar=false
		jinete._montura.automatico=false
		jinete._montura.reaccionar("bufido")

func _reiniciar():
	super._reiniciar()
	distancia=7.13
