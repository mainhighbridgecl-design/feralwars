extends SceneTree
const A := preload("res://juego3d/combate/afinidad_estados.gd")


func _initialize() -> void:
	var elementos := ["agua", "fuego", "naturaleza", "electrico"]
	var tabla := [[1.0, 2.0, 1.0, 0.5], [0.5, 1.0, 2.0, 1.0],
		[1.0, 0.5, 1.0, 2.0], [2.0, 1.0, 0.5, 1.0]]
	for i in range(4):
		for j in range(4):
			assert(A.multiplicador(elementos[i], elementos[j]) == tabla[i][j])
		assert(A.multiplicador("", elementos[i]) == 1.0)
		assert(A.multiplicador("luz", elementos[i]) == 1.0)
	assert(A.multiplicador("viento", "electricidad") == 2.0)
	assert(A.multiplicador("fuego", "tierra") == 2.0)
	assert(A.multiplicador("electricidad", "hielo") == 2.0)
	var estados := {"congelado": {"hasta": 8.0, "orden_afinidad": 1},
		"quemado": {"hasta": 5.0, "orden_afinidad": 2}}
	assert(A.temporal(estados, 2.0) == "fuego")
	assert(A.temporal(estados, 5.0) == "agua")
	assert(A.temporal(estados, 8.0) == "")
	assert(A.temporal({"paralizado": {"hasta": 5.0}}, 2.0) == "electrico")
	assert(A.temporal({"electrificado": {"hasta": 5.0}}, 2.0) == "electrico")
	print("Afinidades: matriz, alias, prioridad, expiración y compatibilidad correctas")
	quit()
