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
var bancos := {}
var sedes := {}
var padrones := {}
var salas := {}
const EQUIPO := ["ana","bea","cami","dani","ema","fe"]
var cobros := {}
var piezas := {}
var grupos := {}
var ultima := {}

func conectar(id: String) -> void:
	var c := ClienteLocal.new()
	add_child(c)
	clientes[id] = c
	if not cobros.has(id):
		cobros[id] = 0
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
	c.sede.connect(func(d: Dictionary):
		sedes[id] = d
		if d.op=="sala":
			padrones[id] = d.lista)
	c.banco.connect(func(d: Dictionary): bancos[id]=d)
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
	var inicio: Dictionary = salas.ana
	salas.clear()
	ana.expedicion("reanudar",0,{"expedicion":inicio.expedicion})
	await get_tree().create_timer(0.7).timeout
	assert(salas.ana.gen==inicio.gen and salas.ana.hp==inicio.hp)
	ana.expedicion("salir")
	await get_tree().create_timer(0.7).timeout
	salas.clear()
	print("RECUPERACIÓN OK · volvió a la sala individual")
	ana.visitar("entrar")
	await get_tree().create_timer(0.7).timeout
	assert(sedes.ana.op=="aviso")
	ana.accion_social("gremio_crear","Aurora")
	await get_tree().create_timer(0.7).timeout
	assert(ana.social_actual.gremio.lider=="ana")
	for id in EQUIPO.slice(1):
		await conectar(id)
		ana.accion_social("gremio_invitar",id)
		ana.accion_social("party_invitar",id)
	await get_tree().create_timer(0.7).timeout
	for id in EQUIPO.slice(1):
		clientes[id].accion_social("party_aceptar")
		clientes[id].accion_social("gremio_aceptar")
	await get_tree().create_timer(0.7).timeout
	for id in EQUIPO:
		assert(grupos[id].miembros.size()==6)
	for id in EQUIPO:
		clientes[id].visitar("entrar")
	await get_tree().create_timer(0.8).timeout
	for id in EQUIPO:
		assert(padrones[id].size()==6 and sedes[id].nombre=="Aurora")
	clientes.fe._ws.close(1001)
	await clientes.fe.desconectado
	await clientes.fe.reconectado
	assert(padrones.ana.size()==5)
	clientes.fe.visitar("entrar")
	await get_tree().create_timer(0.8).timeout
	assert(padrones.ana.size()==6 and padrones.fe.size()==6)
	var z: float = padrones.ana[0].z
	ana.visitar("andar",Vector2.UP)
	await get_tree().create_timer(0.8).timeout
	assert(sedes.bea.lista[0].z<z and sedes.bea.lista[0].z>=z-2.1)
	ana.enviar_movimiento(Vector3(0,32,-1010),0.0,false)
	ana.expedicion("entrar",1)
	for id in EQUIPO:
		clientes[id].visitar("salir")
	await get_tree().create_timer(0.7).timeout
	for id in EQUIPO:
		assert(sedes[id].op=="salida" and sedes[id].z> -900)
	assert(salas.is_empty())
	print("SEDE OK · permiso, seis visitas, movimiento compartido y retorno al mundo")
	ana.accion_social("gremio_ascender","bea")
	ana.accion_social("gremio_blason","3-4")
	await get_tree().create_timer(0.7).timeout
	assert(clientes.bea.social_actual.gremio.blason=="3-4")
	for i in 2:
		ana.operar_banco("banco_depositar","Aurora",0,"oro",20)
	await get_tree().create_timer(0.7).timeout
	assert(bancos.ana.oro==20 and ana.oro==30 and bancos.ana.revision==1)
	clientes.bea.operar_banco("banco_retirar","Aurora",1,"oro",1)
	await get_tree().create_timer(0.7).timeout
	assert(not bancos.bea.ok)
	clientes.cami.operar_banco("banco_depositar","Aurora",1,"mat_1_a",5)
	await get_tree().create_timer(0.7).timeout
	assert(bancos.cami.bolsa.mat_1_a==1 and bancos.cami.materiales.mat_1_a==5)
	clientes.bea.operar_banco("banco_retirar","Aurora",2,"mat_1_a",3)
	await get_tree().create_timer(0.7).timeout
	assert(bancos.bea.bolsa.mat_1_a==9 and bancos.bea.materiales.mat_1_a==2)
	print("BANCO OK · depósito repetido, permisos, bolsa y retiro de oficial")
	clientes.cami.accion_social("gremio_transferir","bea")
	ana.expedicion("entrar",1)
	await get_tree().create_timer(0.6).timeout
	for id in EQUIPO.slice(1):
		clientes[id].expedicion("entrar",1)
	await get_tree().create_timer(0.8).timeout
	assert(salas.ana.activos==6 and salas.ana.local_ai)
	var primera: Dictionary = salas.ana
	# Un golpe por jugador debe dejar vivo al primer enemigo para detectar
	# duplicados antes de la desconexión, incluso si se ajusta su vida.
	var primer_golpe := ceili(float(primera.hp) / (EQUIPO.size() + 1))
	for c in clientes.values():
		for repetido in 2:
			c.expedicion("impacto",0,{"gen":primera.gen,"dano":primer_golpe,"seq":1})
	await get_tree().create_timer(0.7).timeout
	assert(salas.ana.gen==primera.gen and salas.ana.hp==primera.hp-EQUIPO.size()*primer_golpe)
	ana._ws.close(1001)
	await ana.desconectado
	ana.fallos = 1
	for id in EQUIPO.slice(1):
		clientes[id].expedicion("impacto",0,{"gen":primera.gen,"dano":500,"seq":2})
	await get_tree().create_timer(0.8).timeout
	var segunda: Dictionary = salas.bea
	assert(segunda.activos==5 and segunda.sala==2)
	var lideres := 0
	for id in EQUIPO.slice(1):
		if salas[id].local_ai:
			lideres += 1
	assert(lideres==1)
	clientes.bea.expedicion("impacto",0,{"gen":segunda.gen,"dano":500,"seq":3})
	await ana.reconectado
	salas.erase("ana")
	ana.expedicion("reanudar",0,{"expedicion":primera.expedicion})
	await get_tree().create_timer(0.7).timeout
	assert(salas.ana.gen==segunda.gen and not salas.ana.local_ai and salas.ana.activos==6)
	assert(salas.ana.hp==segunda.hp-500)
	print("GRUPO OK · 6 → 5 → 6, relevo y sala 2 con daño conservado")
	var vistas := {1:true}
	for n in range(4,81):
		if cobros.values().min()>0:
			break
		var d: Dictionary = salas.ana
		vistas[int(d.sala)] = true
		for c in clientes.values():
			c.enviar_movimiento(Vector3(d.cx+1,32,-1026),0,true)
			var golpe := {"gen":d.gen,"dano":500,"seq":n}
			c.expedicion("impacto",0,golpe)
			c.expedicion("impacto",0,golpe)
		await get_tree().create_timer(0.23).timeout
	assert(vistas.size()==3)
	for id in EQUIPO:
		assert(cobros[id]==1 and piezas[id].size()==1)
		var g: Dictionary = clientes[id].social_actual.gremio
		assert(g.lider=="ana" and g.renombre==300 and g.miembros.size()==6)
		assert(g.miembros.all(func(m): return m.aporte==1))
		assert(g.miembros.any(func(m): return m.id=="bea" and m.rango=="Oficial"))
	print("GREMIO OK · seis aportes y dos metas, 300 de renombre")
	print("VICTORIA · 3 salas, seis premios únicos ",piezas)
	for c in clientes.values():
		c.salir_mundo()
	await get_tree().create_timer(1.3).timeout
	await conectar("ana")
	salas.clear()
	clientes.ana.accion_social("banco_ver")
	clientes.ana.expedicion("entrar",1)
	await get_tree().create_timer(0.7).timeout
	print("RECONEXIÓN ",salas,ultima)
	assert(salas.is_empty() and ultima.ana.contains("Descansa"))
	assert(clientes.ana.social_actual.gremio.renombre==300)
	assert(bancos.ana.oro==20 and bancos.ana.historial.size()==3 and bancos.ana.materiales.mat_1_a==2)
	var ultimo = clientes.ana
	ultimo._ws.close(1001)
	await ultimo.desconectado
	ultimo.salir_mundo()
	await get_tree().create_timer(1.3).timeout
	assert(ultimo.intentos==1 and not ultimo.en_mundo)
	print("RED LOCAL OK")
	get_tree().quit()
