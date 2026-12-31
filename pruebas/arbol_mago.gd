extends SceneTree
## Desde la raíz: godot --headless --path . --script pruebas/arbol_mago.gd
func _initialize() -> void:
	var p := Progresion.nueva("gato_esfinge", {
		"nivel": 12, "puntos_stat": 33, "puntos_habilidad": 0,
		"rangos": {"esfinge__bola_de_fuego":5, "esfinge__llama_viva":1, "esfinge__dardo_de_fuego":1,
			"esfinge__muro_de_llamas":4, "esfinge__brasas":1},
		"activas": ["esfinge__bola_de_fuego", "esfinge__muro_de_llamas", "esfinge__dardo_de_fuego", ""]
	})
	assert(p.arbol_valido())
	assert(p.rango("esfinge__bola_de_fuego") == 5 and p.rango("esfinge__llama_viva") == 1)
	assert(p.rango("esfinge__muro_de_llamas") == 0 and p.puntos_habilidad == 4)
	assert(p.activas == ["esfinge__bola_de_fuego", "", "esfinge__dardo_de_fuego", ""])
	assert(p.pasivas.size() == 2 and is_equal_approx(p.pasiva("llama_viva"), 15.0))
	var otra := Progresion.nueva("gato_esfinge", p.a_diccionario())
	assert(otra.rangos == p.rangos and otra.puntos_habilidad == p.puntos_habilidad)
	assert(Progresion.habilidad_de("esfinge__prision_de_hielo")["fila"] == 0)
	assert(Progresion.habilidad_de("esfinge__nova_helada")["fila"] == 3)
	assert(is_equal_approx(Progresion.valor_pasiva_en("escarcha", 5), 16.0))
	assert(is_equal_approx(Progresion.valor_pasiva_en("conductor", 5), 24.0))
	print("ÁRBOL MAGO CLIENTE OK")
	quit()
