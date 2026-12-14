extends Node
const Entrada := preload("res://juego3d/escenas/entrada.gd")
var jugador := preload("res://juego3d/jugador/jugador3d.tscn").instantiate()
var camara := preload("res://juego3d/jugador/camara3d.gd").new()
var hud := preload("res://juego/hud/hud.tscn").instantiate()

func _ready() -> void:
	add_child(hud)
	add_child(jugador)
	add_child(camara)
	var entrada := Entrada.new()
	entrada.raza = "gato_maine_coon"
	entrada._negrita = FontVariation.new()
	entrada._negrita.base_font = ThemeDB.fallback_font
	entrada._inspeccionar()
	assert(entrada.find_children("*","SubViewport",true,false).size() == 1)
	entrada.free()
	var mons := preload("res://juego3d/combate/monstruos.gd").new()
	add_child(mons)
	mons.set_process(false)
	var av := preload("res://juego3d/astra/aventura.gd").new()
	av.juego = self
	av.monstruos = mons
	add_child(av)
	av.set_process(false)
	av.clima = preload("res://juego3d/astra/clima.gd").new()
	av._eventos([true,true,true,true,true,true,true])
	assert(mons._puntos.size()==2508 and not av.clima.frentes.is_empty())
	av._eventos([false,false,false,false,false,false,false])
	assert(av.clima.frentes.is_empty())
	av.clima.free()
	av._refrescar_mapa()
	av.filtro = 1
	assert(av.filtradas().size() == 7)
	for i in av.datos.puertas.size():
		for sala in range(1,4):
			av._ver_sala({"puerta":i+1,"sala":sala,"grupo":82,"hp":60+40*sala,"maximo":60+40*sala,"turnos":8,"activos":1})
			assert(av.panel.enemigo.get_child_count()>0)
			assert(av.panel.titulo.text.contains(av.datos.puertas[i].nombre))
		av._cerrar()
		assert(not jugador.control_externo)
	var p := preload("res://juego/hud/panel_progreso.gd").new()
	p.progreso = Progresion.nueva("gato_maine_coon")
	p.progreso.inventario = ["f1_casco_pesado_normal","f8_casco_pesado_legendario"]
	var anterior := p.progreso.rarezas_puestas().duplicate()
	p._ordenar = true
	p._filtro_equipo = "casco"
	assert(p._indices_visibles() == [1,0])
	p._sel_objeto = {"de":"inventario","id":p.progreso.inventario[1],"indice":1}
	assert(p._prueba().casco == "legendario" and p.progreso.rarezas_puestas()==anterior)
	p.free()
	print("OK 21 salas, filtros, previsualización y controles")
	get_tree().quit()
