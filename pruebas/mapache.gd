extends "res://pruebas/ardilla.gd"
## El Mapache Chatarrero en un claro plano: la misma prueba que la ardilla (mismo guion de pelea, ardilla_bellotera.gd con "kit": "mapache").
## Abrir pruebas/mapache.tscn y darle F6. Las teclas y las variables (PRUEBA=1, FOTOS, MUNDO=1...) son las de pruebas/ardilla.gd;
## con MUNDO=1 pasa en Pueblo Tejado, donde vive.


func _id() -> String:
	return "mapache"


func _tonos_suelo() -> Array:
	return [Color(0.56, 0.52, 0.46), Color(0.50, 0.46, 0.41)]
