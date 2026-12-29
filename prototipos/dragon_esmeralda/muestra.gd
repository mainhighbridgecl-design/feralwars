extends "res://prototipos/lince/muestra.gd"
## El visor reserva Espacio para el paso y V para el vuelo.
## La partida mantiene sus teclas habituales.
var vuelo:=0.

func preparar_montura():
	jinete.montar("dragon_esmeralda")
	distancia=7.82

func _unhandled_input(e):
	super._unhandled_input(e)
	if grabando or not e is InputEventKey or e.echo:return
	if e.keycode==KEY_V:
		jinete.salto_tactil=e.pressed
		if e.pressed and jinete.is_on_floor():
			jinete._pedir_salto=true
	if e.keycode==KEY_8 and e.pressed:
		andar=false
		jinete._montura.automatico=false
		jinete._montura.reaccionar("rugido")

func _mirar():
	var previa:=distancia
	vuelo=lerpf(vuelo,jinete._montura.elevar_alas,.28)
	distancia+=vuelo*3.68
	super._mirar()
	cam.near=maxf(.05,cam.near-1.58*vuelo)
	distancia=previa

func _reiniciar():
	super._reiniciar()
	jinete.volando=false
	jinete.salto_tactil=false
	distancia=7.82
