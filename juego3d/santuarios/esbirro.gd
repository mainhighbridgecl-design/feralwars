extends "res://juego3d/combate/monstruo3d.gd"
## Esbirro de un pasillo de santuario: un monstruo de monstruos.json con la fuerza del santuario. Como el jefe
## (jefe_santuario.gd), su golpe normal también les llega a los demás del grupo: el que lo mueve avisa (al_golpe) y
## en los otros clientes golpe_remoto() hace el mismo golpe contra el jugador de ese cliente.

var al_golpe: Callable


func _atacar() -> void:
	super._atacar()
	if not replica and al_golpe.is_valid():
		al_golpe.call()


func golpe_remoto() -> void:
	if not replica or _estado == "ko" or _t_telegr >= 0.0 or jugador == null or not is_instance_valid(jugador):
		return
	_mirar(_plano(jugador.global_position - global_position))
	_atacar()
