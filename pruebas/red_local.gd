extends Node
const RedJuego := preload("res://juego3d/red/red_astra.gd")
# El emparejamiento local sustituye únicamente al servicio HTTP de Nakama.
class ClienteLocal extends RedJuego:
	var intentos := 0
	var fallos := 0
	func rpc_servidor(_id: String, _datos: Dictionary) -> Dictionary:
		intentos += 1
		if fallos>0:
			fallos -= 1
			return {"error":"Sin red"}
		return {"match_id":"pruebas"}

	func _url_mundo() -> String:
		return "ws://127.0.0.1:37561/"+usuario_id

var clientes := {}
var salas := {}
var cobros := {"ana":0,"bea":0}
var piezas := {}
var grupos := {}
var ultima := {}

func conectar(id: String) -> void:
	var c := ClienteLocal.new()
	add_child(c)
	clientes[id] = c
	c.servidor = "127.0.0.1"
	c.puerto = 37561
	c.seguro = false
	c.partida_id = "pruebas"
	c.usuario_id = id
	c.token = "local"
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
	var error := await c.unirse_mundo()
	assert(error.is_empty())
	c.expedicion("hola")

class Frecuencia extends "res://juego3d/red/sincronia.gd":
	var envios := 0
	func _enviar() -> void:
		envios += 1


func _probar_movimiento() -> void:
	var r := preload("res://juego3d/red/jugador_remoto.gd").new()
	add_child(r)
	r.add_child(r._modelo)
	r.set_process(false)
	r.raza = "gato_maine_coon"
	r._destino = Vector3(5,0,0)
	r._angulo = 1.0
	Red.en_mundo = true
	for fps in [25,30,45,60,90,120]:
		r.position = Vector3.ZERO
		r._modelo.rotation = Vector3.ZERO
		var reloj := Frecuencia.new()
		for i in fps*2:
			reloj._process(1.0/fps)
			if i < fps/5:
				r._process(1.0/fps)
		assert(reloj.envios==20)
		assert(is_equal_approx(r.position.x,5.0*(1.0-exp(-2.4))))
		assert(is_equal_approx(r._modelo.rotation.y,1.0-exp(-2.4)))
		reloj._process(0.42)
		assert(reloj.envios==21)
		reloj.free()
	Red.en_mundo = false
	r.position = Vector3.ZERO
	r._process(0.12)
	assert(r.position.x>0 and r.position.x<5)
	r._destino = Vector3(90,0,0)
	r._process(1.0/60.0)
	assert(r.position==r._destino)
	r.free()
	print("MOVIMIENTO OK · 25/30/45/60/90/120 FPS, tirón y teletransporte")


func _ready() -> void:
	_probar_movimiento()
	get_tree().create_timer(65).timeout.connect(func(): get_tree().quit(1))
	await conectar("ana")
	# Corte inesperado dentro de una expedición sin botín, un intento
	# fallido y vuelta al mundo con la misma instancia de red.
	var ana = clientes.ana
	ana.expedicion("entrar",1)
	await get_tree().create_timer(0.8).timeout
	assert(salas.has("ana"))
	ana.fallos = 1
	ana._ws.close(1001)
	await ana.desconectado
	assert(not ana.en_mundo)
	await ana.reconectado
	assert(ana.en_mundo and ana.intentos==3 and ana._respuestas.is_empty())
	assert(cobros.ana==0)
	salas.clear()
	ana.expedicion("hola")
	print("RECUPERACIÓN OK · corte en sala, reintento y regreso al mundo")
	await conectar("bea")
	clientes.ana.accion_social("party_invitar","bea")
	await get_tree().create_timer(0.6).timeout
	clientes.bea.accion_social("party_aceptar")
	await get_tree().create_timer(0.6).timeout
	assert(grupos.ana.miembros.size()==2 and grupos.bea.miembros.size()==2)
	for c in clientes.values():
		c.expedicion("entrar",1)
	await get_tree().create_timer(0.7).timeout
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
			await get_tree().create_timer(0.4).timeout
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
	await get_tree().create_timer(0.7).timeout
	print("RECONEXIÓN ",salas,ultima)
	assert(salas.is_empty() and ultima.ana.contains("Descansa"))
	var ultimo = clientes.ana
	ultimo._ws.close(1001)
	await ultimo.desconectado
	ultimo.salir_mundo()
	await get_tree().create_timer(1.3).timeout
	assert(ultimo.intentos==1 and not ultimo.en_mundo)
	print("RED LOCAL OK")
	get_tree().quit()
