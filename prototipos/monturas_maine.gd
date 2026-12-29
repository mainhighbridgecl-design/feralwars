extends RefCounted
## El jugador local y los demás clientes usan el mismo modelo para cada montura.
const Montura := preload("res://juego3d/jugador/montura.gd")
const PasoSilla := preload("res://prototipos/paso_silla.gd")
const Lince := preload("res://prototipos/lince/lince.gd")
const Lobo := preload("res://prototipos/lobo/lobo.gd")

const Jabali := preload("res://prototipos/jabali/jabali.gd")
const Dragon := preload("res://prototipos/dragon_esmeralda/dragon.gd")
const MODELOS := {"lince": Lince, "lobo": Lobo, "jabali": Jabali, "dragon_esmeralda": Dragon}

static func crear(id: String, jinete) -> Montura:
	# Los ajustes de piernas y riendas necesitan los huesos del Maine Coon original.
	var especie := Montura.modelo(id)
	if not MODELOS.has(especie) or jinete.raza != "gato_maine_coon" or not is_instance_valid(jinete.vivo):
		return Montura.new()
	var animal: Lince = MODELOS[especie].new()
	animal.jinete = jinete
	PasoSilla.new().iniciar(jinete, animal)
	return animal

static func retirar(animal: Montura) -> void:
	if animal is Lince:
		PasoSilla.new().iniciar(animal.jinete, null)
	animal.queue_free()
