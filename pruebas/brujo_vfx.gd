extends SceneTree
## godot --headless --path . --script pruebas/brujo_vfx.gd
const R := preload("res://juego3d/habilidades/recetas.gd")
const H := ["rayo_oscuro", "mirada_de_piedra", "plaga"]

class VivoPrueba extends Node3D:
	var raza := ""
	var clase := "brujo"

class ActorPrueba extends Node3D:
	var vivo: VivoPrueba

func _initialize() -> void:
	call_deferred("_probar")

func _probar() -> void:
	var datos = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/habilidades.json"))
	var ids: Array[String] = []
	for raza in datos["razas"]:
		if raza["id"] == "labrador":
			for rama in raza["ramas"]:
				for h in rama["habilidades"]:
					if h["tipo"] == "activa":
						ids.append(h["id"])
	if ids.size() != 15:
		push_error("Se esperaban 15 activas del Brujo en esta versión del catálogo")
		quit(1)
		return
	var comprobadas := 0
	for raza in ["perro_labrador", "perro_husky_siberiano", "perro_beagle"]:
		for sexo in ["", "_hembra"]:
			var q := ActorPrueba.new()
			q.vivo = VivoPrueba.new()
			q.vivo.raza = raza + sexo
			q.vivo.clase = "" if raza == "perro_labrador" else "brujo"
			q.add_child(q.vivo)
			root.add_child(q)
			for id in ids:
				if raza + sexo == "perro_labrador":          # él lleva los suyos a propósito: ver recetas_brujo.gd
					if R.RecetasBrujo.tiene(id, q) or not R.RecetasLabradorLuna.tiene(id, q) or not R.con_esqueleto(id, q):
						push_error("El Labrador macho perdió sus efectos propios: %s" % id)
						quit(1)
						return
					comprobadas += 1
					continue
				var esperada := "husky" if id.get_slice("__", 1) in H else "labrador"
				if R.RecetasBrujo.familia(id) != esperada or not R.RecetasBrujo.tiene(id, q) or not R.con_esqueleto(id, q):
					push_error("VFX no canónico: %s para %s" % [id, q.vivo.raza])
					quit(1)
					return
				comprobadas += 1
			q.free()
	if R.RecetasBrujo.familia("husky_siberiano__kawarimi") != "" or R.RecetasBrujo.familia("labrador__desconocido") != "":
		push_error("La receta compartida no debe interceptar habilidades ajenas")
		quit(1)
		return
	print("OK: %d combinaciones de raza/sexo/hechizo (15 × 6); no se interceptan habilidades ajenas." % comprobadas)
	quit()
