extends Node
const RedJuego := preload("res://juego3d/red/red_astra.gd")
var clientes := {}
var salas := {}
var cobros := {"ana":0,"bea":0}
var piezas := {}
var grupos := {}
var ultima := {}

func conectar(id: String) -> void:
	var c := RedJuego.new()
	add_child(c)
	clientes[id] = c
	c.servidor = "127.0.0.1"
	c.puerto = 37561
	c.seguro = false
	c.partida_id = "pruebas"
	c._ws = WebSocketPeer.new()
	c.aventura.connect(func(d: Dictionary):
		if d.has("puerta"):
			salas[id] = d
		if d.has("premio"):
			cobros[id] += 1
		if d.has("aviso"):
			ultima[id] = d.aviso)
	c.social.connect(func(d: Dictionary): grupos[id] = d.get("party",{}))
	c.progreso_servidor.connect(func(p: Dictionary,m: String):
		if m == "aventura":
			piezas[id] = p.inventario.duplicate())
	var err := c._ws.connect_to_url("ws://127.0.0.1:37561/"+id)
	assert(err == OK)
	while c._ws.get_ready_state() == WebSocketPeer.STATE_CONNECTING:
		await get_tree().process_frame
	assert(c._ws.get_ready_state() == WebSocketPeer.STATE_OPEN)
	var respuesta := await c._pedir_socket({"match_join":{"match_id":"pruebas"}})
	assert(respuesta.has("match"))
	c.en_mundo = true
	c.expedicion("hola")

func _ready() -> void:
	get_tree().create_timer(32).timeout.connect(func(): get_tree().quit(1))
	await conectar("ana")
	await conectar("bea")
	clientes.ana.accion_social("party_invitar","bea")
	await get_tree().create_timer(0.3).timeout
	clientes.bea.accion_social("party_aceptar")
	await get_tree().create_timer(0.3).timeout
	assert(grupos.ana.miembros.size()==2 and grupos.bea.miembros.size()==2)
	for c in clientes.values():
		c.expedicion("entrar",1)
	await get_tree().create_timer(0.4).timeout
	assert(salas.ana.activos == 2 and salas.bea.activos == 2)
	var vistas := {}
	for n in range(1,81):
		if cobros.ana and cobros.bea:
			break
		var d: Dictionary = salas.ana
		vistas[int(d.sala)] = true
		for c in clientes.values():
			c.enviar_movimiento(Vector3(d.cx+1,32,-1026),0,true)
			var golpe := {"gen":d.gen,"dano":500,"seq":n}
			c.expedicion("impacto",0,golpe)
			c.expedicion("impacto",0,golpe)
		await get_tree().create_timer(0.23).timeout
		if n == 1:
			await get_tree().create_timer(0.2).timeout
			assert(salas.ana.hp==d.hp-1000 and salas.bea.hp==salas.ana.hp)
	assert(vistas.size()==3 and cobros.ana==1 and cobros.bea==1)
	assert(piezas.ana.size()==1 and piezas.bea.size()==1)
	print("VICTORIA · 3 salas, dos premios únicos ",piezas)
	for c in clientes.values():
		c.salir_mundo()
	await get_tree().create_timer(1.3).timeout
	await conectar("ana")
	salas.clear()
	clientes.ana.expedicion("entrar",1)
	await get_tree().create_timer(0.4).timeout
	print("RECONEXIÓN ",salas,ultima)
	assert(salas.is_empty() and ultima.ana.contains("Descansa"))
	clientes.ana.salir_mundo()
	print("RED LOCAL OK")
	get_tree().quit()
