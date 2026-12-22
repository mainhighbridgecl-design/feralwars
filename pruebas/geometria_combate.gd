extends Node3D
## Ejecutar: godot --headless --path . res://pruebas/geometria_combate.tscn
const G := preload("res://juego3d/combate/geometria_combate.gd")
const N := preload("res://juego3d/habilidades/ninja.gd")

class JugadorPrueba extends "res://juego3d/jugador/jugador3d.gd":
	var arma_prueba := "gato_maine_coon"
	func _ready() -> void:
		set_physics_process(false)
		set_process(false)
	func raza_ataque() -> String:
		return arma_prueba

class Blanco extends Node3D:
	var radio := 0.35
	var datos := {"alto": 1.8}
	var ko := false
	var invisible := false
	var visto := false
	var recibidos := 0
	func recibir_danio(_danio: int, _de: Node = null) -> void:
		recibidos += 1

class SueloPrueba extends Node3D:
	func celda_de(_p: Vector3) -> Vector2i:
		return Vector2i.ZERO
	func superficie(_c: Vector2i) -> float:
		return global_position.y

class JefePrueba extends "res://juego3d/santuarios/jefe_santuario.gd":
	var avisos: Array[Vector3] = []
	var impactos: Array[Vector3] = []
	func _ready() -> void:
		set_process(false)
	func _marca(c: Vector3, _radio: float, _color: Color) -> Node3D:
		avisos.append(c)
		var m := Node3D.new()
		add_child(m)
		return m
	func _impacto(c: Vector3, _radio: float, _color: Color) -> void:
		impactos.append(c)

var errores := 0
var total := 0

func comprobar(ok: bool, nombre: String) -> void:
	total += 1
	if not ok:
		errores += 1
		push_error(nombre)

func blanco(p: Vector3) -> Blanco:
	var b := Blanco.new()
	add_child(b)
	b.position = p
	b.add_to_group("objetivo_combate")
	return b

func _ready() -> void:
	var p := JugadorPrueba.new()
	var modelo := Node3D.new()
	modelo.name = "Modelo"
	p.add_child(modelo)
	add_child(p)
	var alto := blanco(Vector3(0, 5, 0.5))
	var cerca := blanco(Vector3(0, 0, 1.4))
	comprobar(p.elegir_objetivo() == cerca, "da prioridad al enemigo alcanzable, no al de arriba")
	comprobar(not p.delante(alto, 2.2, true), "no golpea a través de 5 bloques de altura")
	comprobar(p.delante(cerca, 1.6, true), "golpe válido dentro del alcance")
	cerca.position.y = 1.0
	comprobar(p.delante(cerca, 1.6, true), "escalón de un bloque conserva el golpe")
	cerca.position.y = -5.0
	comprobar(not p.delante(cerca, 2.2, true), "no golpea un enemigo muy por debajo")
	comprobar(p.elegir_objetivo() == null, "ambos fuera de altura: sin objetivo")
	cerca.datos.alto = 5.0
	comprobar(p.delante(cerca, 2.2, true), "puede golpear el cuerpo de un jefe alto")
	cerca.datos.alto = 1.8
	cerca.position = Vector3(0, 0, -1.5)
	comprobar(not p.delante(cerca, 1.6, true), "el cono frontal no cambia")
	cerca.position = Vector3(0, 10, 0.5)
	p.arma_prueba = "gato_mau_egipcio"
	comprobar(p.elegir_objetivo() == alto, "a distancia permite un blanco elevado dentro del alcance 3D")
	alto.position.y = 11
	comprobar(p.elegir_objetivo() == null, "el arco no dispara verticalmente fuera de alcance")
	p.arma_prueba = "perro_husky_siberiano"
	cerca.position = Vector3(0, 3, 1)
	comprobar(N.modo_para(p, cerca) == "shuriken", "ninja usa shuriken si el golpe de espada no llega")
	comprobar(p.elegir_objetivo() == cerca, "ninja selecciona el blanco elevado alcanzable")
	cerca.position.y = 0
	comprobar(N.modo_para(p, cerca) == "ninjato", "ninja conserva la espada de cerca")
	comprobar(is_equal_approx(G.distancia_efectiva(Vector3.ZERO, Vector3(0, 0, 2), 0.4, 1.8, true), 1.6), "radio del objetivo conserva alcance horizontal")
	var evento := Vector3(16, 4, -11)
	seed(22)
	var cliente_a := G.centros_santuario(2, evento)
	seed(89)
	var cliente_b := G.centros_santuario(2, evento)
	comprobar(cliente_a == cliente_b, "tres círculos iguales con RNG distinto")
	comprobar(cliente_a.size() == 3, "el especial de furia conserva tres círculos")
	for c in cliente_a:
		comprobar(is_equal_approx(c.distance_to(evento), 2.6), "círculo a la distancia original")
	comprobar(G.centros_santuario(0, evento) == [evento], "círculo dirigido comparte origen")
	comprobar(G.centros_santuario(1, evento) == [evento], "onda usa posición transmitida")
	# Ejecuta el ataque real de JefeSantuario con dos réplicas.
	var suelo := SueloPrueba.new()
	add_child(suelo)
	suelo.position.y = evento.y
	var a := JefePrueba.new()
	var b := JefePrueba.new()
	for j in [a, b]:
		add_child(j)
		j.mundo = suelo
		j.datos = {"ataque": 100}
	a.global_position = evento
	b.global_position = evento + Vector3(8, 1, 0)
	var jugador_a := blanco(evento + Vector3(5, 0, 0))
	var jugador_b := blanco(evento + Vector3(5, 0, 0))
	a.jugador = jugador_a
	b.jugador = jugador_b
	seed(18)
	a.lanzar_especial(2, evento)
	seed(83)
	b.lanzar_especial(2, evento + Vector3(0, 3, 0))
	comprobar(a.avisos == b.avisos and a.avisos == cliente_a, "el jefe real dibuja los mismos tres avisos")
	await get_tree().create_timer(1.6).timeout
	comprobar(a.impactos == b.impactos and a.impactos == a.avisos, "las zonas reales de impacto respetan los avisos")
	comprobar(jugador_a.recibidos == 1 and jugador_b.recibidos == 1, "cada jugador sufre un solo impacto en el mismo sitio")
	a.avisos.clear()
	b.avisos.clear()
	a.impactos.clear()
	b.impactos.clear()
	a.lanzar_especial(1, evento)
	b.lanzar_especial(1, evento)
	comprobar(a.avisos == b.avisos and a.avisos == [evento], "onda real no se desplaza por la interpolación del jefe")
	await get_tree().create_timer(1.6).timeout
	comprobar(jugador_a.recibidos == 2 and jugador_b.recibidos == 2, "onda real igual para ambos clientes")
	print("Geometría de combate: ", total - errores, "/", total, " comprobaciones OK")
	get_tree().quit(1 if errores else 0)
