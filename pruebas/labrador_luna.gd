extends "res://pruebas/golden_retriever.gd"
## El Labrador: la misma prueba que el Golden Retriever (teclas, PRUEBA=1, FOTOS, POSES, RETRATO, LUCE y CLASE), con él puesto. CLASE=chaman o rastreador lo pone de esa clase (y
## MODO=rifle o pistolas, con esa arma); sin nada, Brujo. La hembra tiene la suya: pruebas/perro_labrador_hembra.gd.

const LAS_SUYAS := {
	"": ["orbe_sombrio", "garras_del_abismo", "rayo_oscuro", "vacio", "eclipse", "maldicion_de_pulgas", "mirada_de_piedra", "mal_de_ojo", "plaga", "maldicion_ancestral",
		"hueso_fantasma", "sello_de_piedra", "espiritu_guardian", "aullido_fantasma", "manada_espectral"],
	"chaman": ["totem_de_vida", "toque_sanador", "semilla_de_vida", "circulo_ancestral", "gran_espiritu", "espiritu_del_rio", "lluvia_sanadora", "ola", "torrente", "tormenta_del_espiritu",
		"raices_atrapantes", "piel_de_roble", "espinas_del_bosque", "furia_del_roble", "bosque_vivo"],
	"rastreador": ["virote_certero", "rafaga", "disparo_doble", "virote_perforante", "disparo_de_caceria", "cepo", "red", "boleadora", "trampa_de_humo", "campo_minado", "marcar_presa",
		"aullido_de_caceria", "mordisco", "persecucion_salvaje", "jauria"]}

var _reloj: FileAccess                  # RELOJ=/archivo con reloj.so (herramientas/maine_coon_pelicula) y --fixed-fps: las fotos salen en el segundo pedido, tarde lo que tarde
var _van := 0.0


func _enter_tree() -> void:
	if OS.get_environment("RELOJ") != "":
		_reloj = FileAccess.open(OS.get_environment("RELOJ"), FileAccess.READ_WRITE)


func _process(delta: float) -> void:
	_van += delta
	if _reloj:
		_reloj.seek(0)
		_reloj.store_64(int(_van * 1e6) + 1)
		_reloj.flush()
	super(delta)


func _init() -> void:
	super()
	raza = "perro_labrador"
	se_llama = "Labrador"
	marco_ = [Vector2i(1272, 1532), {"": 2.72, "chaman": 2.80, "rastreador": 2.60}[clase_], Vector3(0.0, {"": 1.10, "chaman": 1.14, "rastreador": 1.06}[clase_], 0.0), -0.60]
	cuando_ = float(OS.get_environment("CUANDO")) if OS.get_environment("CUANDO") != "" else 2.95      # se está relamiendo; a los 0,5 pestañea
	habs = LAS_SUYAS[clase_]
	emociones = ["Saludo", "Risa", "Orgullo", "Victoria", "Baile", "Carino", "Tristeza", "Enojo", "Investiga" if clase_ == "rastreador" else "Olfatea", "Cava", "Comparte", "Pide"]


## Sus seis ojos: parte con los de botón clásico.
func _ojos_de() -> Array:
	return ["Botón clásico", "Luna", "Cachorro", "Eclipse", "Brillo de sol", "Globo"]
