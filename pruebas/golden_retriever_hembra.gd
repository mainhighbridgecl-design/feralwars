extends "res://pruebas/golden_retriever.gd"
## La Golden Retriever hembra: la misma prueba que él (teclas, PRUEBA=1, FOTOS, POSES, RETRATO, LUCE, CLASE y MODO), con ella puesta. Está prendida en
## el juego desde el 29-dic-2026; para apagarla, poner "perro_golden_retriever_hembra" en Vivo.apagadas (juego3d/jugador/personaje_vivo.gd). Acá sale prendida igual.


func _init() -> void:
	super()
	sexo = "hembra"
	se_llama = "Golden Retriever hembra"
	marco_ = [Vector2i(1272, 1532), 2.62, Vector3(0.0, 1.08, 0.0), -0.30 if clase_ == "guardian" else -0.42]      # casi de frente, para que se vea la cola; más girada, el bastón y la cola la achicaban
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Entierra", {"guardian": "Girasol", "rastreador": "Mapa"}.get(clase_, "Charco"), "Abejorro", "Deshoja"]


func _ready() -> void:
	Vivo.apagadas = []
	await super()


## Sus seis ojos: los mismos, pero ella parte con Brillo de sol.
func _ojos_de() -> Array:
	return ["Brillo de sol", "Cachorro", "Luna", "Eclipse", "Botón clásico", "Globo"]
