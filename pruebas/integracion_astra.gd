extends Node
const Principal := preload("res://juego3d/escenas/principal3d.tscn")
const HUD := preload("res://juego/hud/hud.tscn")
const Pulso := preload("res://juego3d/astra/pulso.gd")
const Clima := preload("res://juego3d/astra/clima.gd")
const Vegetacion := preload("res://juego3d/ambiente/vegetacion_pantano.gd")
const Ciclo := preload("res://juego3d/ambiente/ciclo_dia_noche.gd")

class Suelo:
	extends Node
	func celda_de(p: Vector3) -> Vector2i:
		return Vector2i(floori(p.x), floori(p.z))
	func superficie(_c: Vector2i) -> float:
		return 0.0

func _ready() -> void:
	var hud := HUD.instantiate()
	add_child(hud)
	hud.poner_vida(1200, 2000)
	hud.poner_mana(33, 80)
	assert(hud.astra.mana.text == "33 / 80")
	assert(hud.astra.rastro.size.x > 192.0)
	var v := Vegetacion.new()
	add_child(v)
	assert(v._hojas.size() == 2)
	var ciclo := Ciclo.new()
	ciclo.sol = DirectionalLight3D.new()
	ciclo.ambiente = WorldEnvironment.new()
	ciclo.ambiente.environment = Environment.new()
	add_child(ciclo.sol)
	add_child(ciclo.ambiente)
	add_child(ciclo)
	var clima := Clima.new()
	clima.objetivo = v
	clima.ciclo = ciclo
	clima.vegetacion = v
	add_child(clima)
	clima.forzar = "tormenta"
	clima._process(4.0)
	ciclo._actualizar()
	assert(clima.lluvia.emitting and not clima.nieve.emitting and ciclo.nubosidad > 0.8)
	clima.forzar = "nieve"
	clima._process(4.0)
	clima._process(4.0)
	assert(clima.nieve.emitting and not clima.lluvia.emitting)
	clima.poner_calidad(3)
	assert(clima.nieve.amount == 32)
	var ctx := {"escena": self, "mec": {"forma": "area"}, "dir": Vector3.RIGHT, "punto": Vector3.ZERO, "desde": Vector3.ZERO}
	Pulso.lanzar(ctx, "fuego", 1)
	Pulso.lanzar(ctx, "agua", 3)
	assert(get_tree().get_node_count_in_group("astra_pulso") == 1)
	var mobs := preload("res://juego3d/combate/monstruos.gd").new()
	mobs.mundo = Suelo.new()
	add_child(mobs.mundo)
	add_child(mobs)
	var i := 0
	while mobs._puntos[i].tipo != "raton_ladron":
		i += 1
	mobs._aparecer(i)
	var raton = mobs._vivos[i]
	var d := {"i": i, "gen": 4, "hp": 190, "local_ai": false, "x": raton.origen.x, "z": raton.origen.z, "espera": 0}
	var paquete := {"v": 1, "t": 4, "lista": [d]}
	Red.en_mundo = true
	Red._recibir({"match_data": {"match_id": Red.partida_id, "op_code": "72",
		"data": Marshalls.utf8_to_base64(JSON.stringify(paquete))}})
	Red.en_mundo = false
	assert(raton.replica and raton.generacion == 4)
	hud.astra.enfocar(raton, 10)
	d.hp = 97
	paquete.t = 6
	mobs._estado_fauna(paquete)
	assert(raton.vida == 97)
	d.hp = 0
	d.espera = 25
	paquete.t = 5
	mobs._estado_fauna(paquete)
	assert(raton.vida == 97)
	paquete.t = 8
	mobs._estado_fauna(paquete)
	assert(raton._estado == "ko" and mobs._vuelve_en[i] == 25)
	print("INTEGRACION ASTRA OK")
	get_tree().quit()
