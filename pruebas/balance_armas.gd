extends Node3D
const A := preload("res://juego3d/combate/ataque_basico.gd")
const P := preload("res://juego3d/progresion/progresion.gd")
class JugadorPrueba extends "res://juego3d/jugador/jugador3d.gd":
	func _ready() -> void:
		set_physics_process(false)
		set_process(false)

class BlancoPrueba extends Node3D:
	var radio := 0.35
	var datos := {"alto": 1.8}
	var ko := false
	var invisible := false
	var visto := false
	var dano := 0
	func recibir_golpe(d: int, _de_bot := false) -> void:
		dano += d

var total := 0
var errores := 0
func comprobar(ok: bool, texto: String) -> void:
	total += 1
	if not ok:
		errores += 1
		push_error(texto)

func blanco(pos: Vector3) -> BlancoPrueba:
	var b := BlancoPrueba.new()
	add_child(b)
	b.position = pos
	b.add_to_group("objetivo_combate")
	return b

func _ready() -> void:
	var jugador := JugadorPrueba.new()
	var modelo := Node3D.new()
	modelo.name = "Modelo"
	jugador.add_child(modelo)
	add_child(jugador)
	# El pasivo de raza tiene que aplicar solamente al arco.
	jugador.raza = "gato_mau_egipcio"
	jugador.progreso = P.new()
	jugador.progreso.raza = "mau_egipcio"
	comprobar(jugador.raza_ataque() == "zarpazo", "Mau sin arma usa zarpazos")
	comprobar(is_equal_approx(jugador.alcance_ataque(), 1.6), "Mau desarmado conserva alcance normal")
	jugador.rarezas_equipo["arma"] = "normal"
	comprobar(is_equal_approx(jugador.alcance_ataque(), 11.0), "Mau con arco conserva su pasiva")
	# Configuraciones de Beagle y cálculo real de enfriamiento.
	jugador.raza = "perro_beagle"
	jugador.progreso.raza = "beagle"
	comprobar(is_equal_approx(A.mult_danio(jugador.raza_ataque()), 1.35), "escopeta principal")
	comprobar(is_equal_approx(jugador.alcance_ataque(), 4.5), "escopeta conserva alcance")
	comprobar(is_equal_approx(jugador.enfriamiento_ataque(), 1.0), "escopeta conserva cadencia")
	var principal := blanco(Vector3(0, 0, 2))
	var secundario := blanco(Vector3(0.6, 0, 2.2))
	var fuera := blanco(Vector3(3.0, 0, 0.5))
	var alto := blanco(Vector3(0, 8, 2))
	jugador._perdigones_cono(principal, 135)
	await get_tree().create_timer(0.4).timeout
	comprobar(secundario.dano == 88, "perdigón secundario 65% de daño")
	comprobar(principal.dano == 0, "el blanco principal no recibe doble impacto de perdigón")
	comprobar(fuera.dano == 0, "fuera del cono no recibe perdigones")
	comprobar(alto.dano == 0, "perdigones respetan la distancia 3D anterior")
	jugador.modo_arma = "rifle"
	comprobar(is_equal_approx(A.mult_danio(jugador.raza_ataque()), 2.3), "rifle conserva daño explosivo")
	comprobar(is_equal_approx(jugador.enfriamiento_ataque(), 2.0), "rifle ahora recarga dos segundos sin bonificaciones")
	comprobar(is_equal_approx(jugador.alcance_ataque(), 13.0), "rifle conserva alcance")
	jugador.modo_arma = "pistolas"
	comprobar(A.dos_armas(jugador.raza_ataque()) and is_equal_approx(A.DANIO_DOS_ARMAS, 0.6), "doble pistola intacta")
	comprobar(is_equal_approx(jugador.enfriamiento_ataque(), 1.0), "pistolas conservan cadencia")
	comprobar(is_equal_approx(jugador.alcance_ataque(), 7.5), "pistolas conservan alcance")
	comprobar(is_equal_approx(A.mult_danio("gato_maine_coon"), 1.0) and is_equal_approx(A.cadencia("gato_maine_coon"), 1.0), "mandoble intacto")
	comprobar(A.dos_armas("perro_rottweiler") and A.dos_armas("gato_siames") and A.dos_armas("gato_gato_negro"), "armas dobles de otras razas intactas")
	comprobar(is_equal_approx(A.alcance("perro_pastor_aleman"), 2.6), "lanza intacta")
	print("Balance de armas: ", total - errores, "/", total, " comprobaciones OK")
	get_tree().quit(1 if errores else 0)
