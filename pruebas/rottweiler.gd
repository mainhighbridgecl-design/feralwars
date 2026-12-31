extends "res://pruebas/golden_retriever.gd"
## El Rottweiler, de Berserker: la misma prueba que los demás (teclas, PRUEBA=1, FOTOS, POSES, RETRATO, LUCE y PANTALLA; en pruebas/maine_coon.gd y golden_retriever.gd), con él puesto.
## Abrir pruebas/rottweiler.tscn y darle F6. En el juego sale con sus cuadros de vóxeles hasta que Rober lo apruebe: se prende sacándolo de Vivo.apagadas
## (juego3d/jugador/personaje_vivo.gd). Acá sale prendido igual.

const Yunta := preload("res://juego3d/habilidades/recetas_yunta.gd")


func _init() -> void:
	super()
	raza = "perro_rottweiler"
	amigo_ = "perro_beagle"
	se_llama = "Rottweiler"
	clase_ = ""
	modo_ = ""
	marco_ = [Vector2i(1272, 1532), 2.80, Vector3(0.10, 0.98, 0.0), -0.92]          # casi de frente, con las dos hachas a la vista
	habs = ["doble_hachazo", "torbellino_de_hachas", "hachazo_de_lado", "hacha_voladora", "ejecutar", "rabia", "salto_furioso", "cabezazo", "pisoton_furioso", "frenesi",
		"grunido", "segundo_aire", "rugido_de_reto", "aguante_de_hierro", "imparable"]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Afila", "Secreto", "Sorpresa", "Se_estira"]


func _ready() -> void:
	Vivo.apagadas = []
	await super()


## Parte con el botón clásico: los suyos llevan la fragua adentro.
func _ojos_de() -> Array:
	return ["Botón clásico", "Globo", "Cachorro", "Luna", "Eclipse", "Brillo de sol"]


func _propias() -> void:
	await super()
	print("lo suyo:")
	await _quieto(1.0)
	var v: Vivo = actor.vivo
	_ok(v._mallas[v._nivel].has("casco_comun") and not v._mallas[v._nivel].has("casco_legendario"), "con el casco superior lleva el cuerno quebrado")
	actor.poner_equipo(ropa("L"))
	await _espera(0.3)
	v = actor.vivo
	_ok(not v._mallas[v._nivel].has("casco_comun") and v._mallas[v._nivel].has("casco_legendario") and v._mallas[v._nivel].has("arma_legendario"), "con el legendario, entero y encendido, y los filos al rojo")
	actor.poner_equipo(ropa("S"))
	await _espera(0.3)
	v = actor.vivo
	muneco.global_position = actor.global_position + Vector3(0, 0, 1.6)
	actor.atacar()
	var hubo := [0, 0]                                       # cintas de fuego y lo más lejos que estuvo un filo de su dueño
	await _espera(0.55, func(_t: float) -> void:
		hubo[0] = maxi(hubo[0], arena.get_children().filter(func(n: Node) -> bool: return n is Yunta.Luz.Cinta).size())
		hubo[1] = maxf(hubo[1], Yunta.filo(actor.vivo, "I").distance_to(actor.global_position + Vector3.UP)))
	_ok(hubo[0] >= 1 and hubo[1] < 2.6, "sus filos dejan fuego por donde pasan (%d cintas; el filo, a %.2f de él)" % hubo)
	await _espera(1.5)
	_ok(arena.get_children().filter(func(n: Node) -> bool: return n is Yunta.Luz.Cinta).is_empty(), "y se apaga solo")
	await _quieto(1.0)
	var prende: float = v._prende.length()
	actor.vida = actor.vida_max() * 0.30
	v._vida_antes = -1.0
	await _espera(0.4)
	_ok(v._prende.length() > prende + 0.15, "con poca vida se le encienden las brasas (%.2f, y sano %.2f)" % [v._prende.length(), prende])
	actor.vida = float(actor.vida_max())
	_lanzar("hacha_voladora")
	await _espera(0.45)
	_ok(v._escondido.has("Mandoble"), "lanza el hacha y la mano queda vacía")
	await _espera(1.2)
	_ok(not v._escondido.has("Mandoble") and v._esq.get_bone_pose_scale(v._esq.find_bone("Mandoble")).x > 0.9, "y le vuelve")
