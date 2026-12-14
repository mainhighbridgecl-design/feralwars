extends CanvasLayer

const Sala := preload("res://juego3d/astra/caverna.gd")
const CAT := "res://juego/datos/aventura.json"
const AJUSTES := "user://aventura.cfg"
var datos: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CAT))
var juego: Node
var monstruos: Node
var clima: Node
var ciclo: Node
var capa := Control.new()
var interactuar := Sala.boton("",580)
var guia := Sala.boton("",430,64)
var reto := Sala.boton("",434,62)
var panel: Control
var estado := {}
var disponible := false
var sesion := ""
var tiempo := 0.0
var inicio := Vector3.ZERO
var paso := 0
var fase := ""
var config := ConfigFile.new()
var marcas: Array = []
var puntos := {}
var torres := {}
var sucesos := []
var evento := -1
var objetivo := {}
var _proxima := 0.0
var _tarea := 0.0
var _hora := 0.0
var _ultima := 0
var _bloqueo := 0.0
var _online := false
var _trofeo := ""
var _raton := Input.MOUSE_MODE_VISIBLE
var _eventos_anteriores := []

const CAPAS := ["todo","torre","mercader","recurso","evento","base"]
var filtro := 0

func etiqueta() -> String:
	return "Mapa · " + str(CAPAS[filtro]).capitalize()

func filtradas() -> Array:
	if filtro == 0:
		return marcas
	return marcas.filter(func(m): return m.tipo == CAPAS[filtro])

func tono(m: Dictionary) -> Color:
	return Color({"torre":"dbabfc","mercader":"ffd182","recurso":"83e6cb","evento":"ff7273"}[m.tipo])

func _ready() -> void:
	name = "Aventura"
	add_to_group("aventura")
	layer = 2
	add_child(capa)
	capa.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	config.load(AJUSTES)
	inicio = juego.jugador.global_position
	paso = clampi(int(config.get_value("guia","paso",0)),0,4)
	for b in [interactuar,guia,reto]:
		capa.add_child(b)
		b.hide()
	interactuar.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	interactuar.offset_left = -290
	interactuar.offset_right = 290
	interactuar.offset_top = -290
	interactuar.offset_bottom = -220
	interactuar.pressed.connect(_usar)
	guia.position = Vector2(25,390)
	guia.pressed.connect(_ayuda)
	reto.position = Vector2(25,468)
	reto.pressed.connect(_marcar)
	Red.aventura.connect(_recibir)
	juego.camara.presentar(1.8)
	_online = Red.en_mundo
	_actualizar_sesion()

func _actualizar_sesion() -> void:
	sesion = Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	_online = _online or Red.en_mundo
	disponible = false
	_eventos_anteriores.clear()
	torres.clear()
	_cerrar()
	if sesion != "":
		Red.expedicion("hola")

func _aviso(s: String) -> void:
	juego.hud.avisar_botin(s,Color("ffd58e"))

func _pasar(n: int) -> void:
	paso = n
	config.set_value("guia","paso",n)
	config.save(AJUSTES)

func _ayuda() -> void:
	if paso == 0:
		_pasar(4)
	elif paso == 1:
		juego.jugador.saltar()
	elif paso == 2:
		juego.hud.abrir_progreso(2)
	elif paso == 3:
		juego.hud.abrir_mapa()
		_pasar(4)

func _tutorial() -> void:
	if paso == 0 and juego.jugador.global_position.distance_to(inicio) > 4:
		_pasar(1)
	elif paso == 1 and juego.jugador.velocity.y > 0.4:
		_pasar(2)
	elif paso == 2 and is_instance_valid(juego.hud.panel_progreso):
		_pasar(3)
	guia.visible = paso < 4
	guia.text = ["1 · Avanza 4 bloques  /  Omitir","2 · Toca para saltar","3 · Revisa tu equipo","4 · Abre el mapa",""][paso]

func _marcar() -> void:
	if evento < 0:
		return
	var m: Dictionary = datos.sucesos[evento]
	juego.hud.poner_marcador(Vector2(m.x,m.z))
	_aviso("Destino marcado en el mapa")

func _eventos(lista: Array) -> void:
	if lista.size() != datos.sucesos.size() or lista == _eventos_anteriores:
		return
	_eventos_anteriores = lista.duplicate()
	sucesos = lista
	clima.frentes.clear()
	for i in lista.size():
		var m: Dictionary = datos.sucesos[i]
		if lista[i] and m.clima != "noche":
			clima.frentes[m.zona] = m.clima
	monstruos.eventos(datos.sucesos,lista)
	_refrescar_mapa()

func _refrescar_mapa() -> void:
	marcas.clear()
	for i in datos.puestos.size():
		var p: Dictionary = datos.puestos[i]
		var m := p.duplicate()
		if p.tipo == "torre":
			m.nombre = "Torre · " + str(torres.get(i+1,{}).get("dueno","")).capitalize()
		if p.tipo == "recurso":
			m.nombre = Progresion.cosa(p.item).get("nombre","Recurso")
		marcas.append(m)
	for i in sucesos.size():
		if sucesos[i]:
			var m: Dictionary = datos.sucesos[i].duplicate()
			m.nombre = "Evento · " + str(m.clima)
			m.tipo = "evento"
			marcas.append(m)

func _recibir(d: Dictionary) -> void:
	if d.has("utc"):
		disponible = true
		_hora = float(d.utc)
		_ultima = Time.get_ticks_msec()
	if d.get("sucesos") is Array:
		_eventos(d.sucesos)
	if d.get("torres") is Array:
		for t in d.torres:
			torres[int(t.i)] = t
		_refrescar_mapa()
	if d.has("aviso"):
		_aviso(d.aviso)
	if d.has("premio"):
		var nombre := str(Progresion.cosa(d.premio).get("nombre",d.premio))
		_trofeo = "Recibiste " + nombre
		_aviso(_trofeo)
	if d.has("salida"):
		_cerrar()
	if d.has("puerta") and not Red.en_batalla:
		_ver_sala(d)

func _ver_sala(d: Dictionary) -> void:
	estado = d
	if not is_instance_valid(panel):
		panel = Sala.new()
		layer = 30
		add_child(panel)
		panel.accion.connect(_actuar)
		_raton = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		juego.hud._controles_activos(false)
		juego.jugador.entrada = Vector2.ZERO
		juego.jugador.control_externo = true
		juego.jugador.set_meta("incursion",true)
		juego.camara.set_process_input(false)
		juego.camara.set_process_unhandled_input(false)
		capa.hide()
	var p: Dictionary = datos.puertas[int(d.puerta)-1]
	var ficha: Dictionary = monstruos._datos[p.salas[int(d.sala)-1]]
	panel.actualizar(p,d,ficha)
	if d.get("fin") == "victoria" and _trofeo != "":
		panel.resultado.text = _trofeo

func _cerrar() -> void:
	if is_instance_valid(panel):
		panel.queue_free()
		panel = null
		juego.jugador.control_externo = false
		juego.jugador.remove_meta("incursion")
		juego.hud._controles_activos(true)
		juego.camara.set_process_input(true)
		juego.camara.set_process_unhandled_input(true)
		Input.mouse_mode = _raton
		capa.show()
		layer = 2
	estado = {}
	_trofeo = ""

func _actuar(op: String) -> void:
	if op == "salir":
		if Red.en_mundo:
			Red.expedicion("salir")
		_cerrar()
		return
	if estado.has("fin") or estado.is_empty() or tiempo < _bloqueo:
		return
	_bloqueo = tiempo + 1.0
	if Red.en_mundo:
		Red.expedicion(op,0,int(estado.turnos))
		return
	var d := estado.duplicate()
	var contra := 35 if int(d.turnos)%3 == 2 else 9
	if op == "curar":
		d.grupo = mini(100,int(d.grupo)+34)
	elif op == "guardia":
		contra = 0
		d.hp -= 14
	elif op == "atacar":
		d.hp -= 34
	d.turnos += 1
	d.accion = op.capitalize()
	if d.hp <= 0:
		if d.sala == 3:
			d.hp = 0
			d.fin = "victoria"
			_botin(int(d.puerta))
		else:
			d.sala += 1
			d.maximo = 60+40*d.sala
			d.hp = d.maximo
			d.grupo = mini(100,d.grupo+22)
	else:
		d.grupo = maxi(0,d.grupo-contra)
		if d.grupo == 0:
			d.fin = "derrota"
	_ver_sala(d)

func _botin(indice: int) -> void:
	var pj := Red.progreso
	var tramo := ceili(float(datos.puertas[indice-1].nivel)/10.0)
	var rareza := "legendario" if randf() < 0.2 else "epico"
	var opciones := []
	for o in Progresion.forja().piezas:
		if o.tramo == tramo and o.rareza == rareza and pj.raza in o.razas:
			opciones.append(o)
	if opciones.is_empty() or pj.inventario.size() >= Progresion.INVENTARIO_MAX:
		Red.sumar_oro_local(100)
		_trofeo = "100 de oro"
	else:
		var pieza: Dictionary = opciones.pick_random()
		pj.inventario.append(pieza.id)
		pj.cambio.emit()
		_trofeo = "Recibiste " + str(pieza.nombre)
	config.set_value("tiempos","descanso",Time.get_unix_time_from_system()+120.0)
	config.save(AJUSTES)

func _usar() -> void:
	if objetivo.is_empty() or juego.jugador.ko or Red.en_batalla:
		return
	var p: Dictionary = objetivo.p
	var i := int(objetivo.i)
	var op := "entrar" if p.tipo == "mazmorra" else "puesto"
	_trofeo = ""
	if Red.en_mundo:
		if disponible:
			Red.expedicion(op,i)
		else:
			Red.expedicion("hola")
			_aviso("Esperando el módulo de aventuras del servidor")
		return
	if _online:
		return
	var ahora := Time.get_unix_time_from_system()
	if op == "entrar":
		if Red.progreso.nivel < p.nivel:
			_aviso("Necesitas nivel %d" % p.nivel)
		elif ahora < config.get_value("tiempos","descanso",0):
			_aviso("Descansa dos minutos entre victorias")
		else:
			_ver_sala({"puerta":i,"sala":1,"grupo":100,"hp":100,"maximo":100,"turnos":0,"activos":1})
	elif p.tipo == "recurso":
		if ahora < config.get_value("tiempos",str(i),0):
			_aviso("El recurso se está regenerando")
		elif Red.progreso.recibir_cosa(p.item)>0:
			config.set_value("tiempos",str(i),ahora+120)
			config.save(AJUSTES)
			_aviso("Recibiste " + str(Progresion.cosa(p.item).nombre))
		else:
			_aviso("Bolsa llena")
	elif p.tipo == "mercader":
		if Red.oro < 12:
			_aviso("Necesitas 12 de oro")
		elif Red.progreso.recibir_cosa("pocion_1")>0:
			Red.sumar_oro_local(-12)
			_aviso("Poción de vida I")
		else:
			_aviso("Bolsa llena")

func _crear_punto(p: Dictionary) -> Node3D:
	var nodo := Node3D.new()
	juego.add_child(nodo)
	var l := Label3D.new()
	l.name = "Leyenda"
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font_size = 42
	l.pixel_size = 0.009
	l.outline_size = 9
	l.modulate = Color("ffe6a1")
	l.position.y = 2.35
	nodo.add_child(l)
	if p.tipo == "mercader":
		var ruta := "res://arte3d/personajes/%s/quieto.glb" % p.modelo
		if ResourceLoader.exists(ruta):
			var actor := (load(ruta) as PackedScene).instantiate()
			nodo.add_child(actor)
			for mi in actor.find_children("*","MeshInstance3D",true,false):
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
				mi.material_override = mat
	else:
		var caja := MeshInstance3D.new()
		var m := BoxMesh.new()
		m.size = Vector3(0.44,4.2,0.44) if p.tipo == "torre" else Vector3.ONE*0.52
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color("83e6cb") if p.tipo == "recurso" else Color("dbabfc")
		mat.emission_enabled = true
		mat.emission = mat.albedo_color * 0.35
		m.material = mat
		caja.mesh = m
		caja.position.y = m.size.y/2.0 + 0.15
		caja.rotation_degrees.y = 45
		nodo.add_child(caja)
		l.position.y = 4.9 if p.tipo == "torre" else 1.25
	return nodo

func _sitios(pj: Vector2) -> void:
	var menor := 999.0
	objetivo = {}
	var hora := float(ciclo.hora_mundo)
	var ahora := Time.get_unix_time_from_system()
	for lista in [datos.puestos,datos.puertas]:
		for i in lista.size():
			var p: Dictionary = lista[i]
			var clave := str(p.tipo)+str(i)
			var pos := Vector2(p.x+0.5,p.z+0.5)
			var d := pj.distance_to(pos)
			if d > 38:
				if puntos.has(clave):
					puntos[clave].queue_free()
					puntos.erase(clave)
				continue
			if p.tipo != "mazmorra" and juego.mundo.celda_cargada(Vector2i(pos)) and juego.mundo.es_agua_o_lava(Vector2i(pos)):
				for paso_seco in [Vector2.LEFT,Vector2.RIGHT,Vector2.UP,Vector2.DOWN]:
					var alternativa: Vector2 = pos + paso_seco*3
					if juego.mundo.celda_cargada(Vector2i(alternativa)) and not juego.mundo.es_agua_o_lava(Vector2i(alternativa)):
						pos = alternativa
						break
			var nombre := str(p.nombre)
			var texto := ""
			match p.tipo:
				"mercader":
					var duerme := hora < 6 or hora >= 22
					var paseo := (hora-6.0)/16.0*TAU
					var siguiente := pos + Vector2(cos(paseo)*2.8,sin(paseo)*2.0)
					if not duerme and juego.mundo.celda_cargada(Vector2i(siguiente)) and not juego.mundo.es_agua_o_lava(Vector2i(siguiente)):
						pos = siguiente
					nombre += " · Descansa hasta las 6" if duerme else " · Mercader"
					if not duerme:
						texto = "Comprar poción  ·  12 de oro"
				"recurso":
					nombre = str(Progresion.cosa(p.item).get("nombre",p.item))
					texto = "Recoger " + nombre
				"torre":
					if not Red.en_mundo and not _online and d <= 7 and not juego.jugador.ko:
						var bando := str(Red.personaje.get("bando","gatos"))
						var t: Dictionary = torres.get(i+1,{"avance":0,"dueno":""})
						t.avance = clampi(int(t.avance) + (1 if bando == "gatos" else -1),-60,60)
						torres[i+1] = t
						if absi(int(t.avance)) == 60 and t.dueno != bando:
							t.dueno = bando
							_refrescar_mapa()
					var t: Dictionary = torres.get(i+1,{})
					var porcentaje := roundi(absf(float(t.get("avance",0)))*100.0/(15 if Red.en_mundo else 60))
					nombre += " · " + ("En disputa" if t.get("disputa",false) else str(t.get("dueno","")).capitalize()) + " %d%%" % porcentaje
				"mazmorra":
					texto = "Entrar · " + nombre
			var celda := Vector2i(floori(pos.x),floori(pos.y))
			if not juego.mundo.celda_cargada(celda):
				continue
			if not puntos.has(clave):
				puntos[clave] = _crear_punto(p)
			var nodo: Node3D = puntos[clave]
			nodo.global_position = Vector3(pos.x,juego.mundo.superficie(celda),pos.y)
			nodo.get_node("Leyenda").text = nombre
			if p.tipo == "mercader":
				nodo.rotation.y = atan2(pj.x-pos.x,pj.y-pos.y)
			d = pj.distance_to(pos)
			if d < menor and d <= (9.0 if p.tipo == "mazmorra" else 6.0) and texto != "":
				menor = d
				objetivo = {"p":p,"i":i+1}
				interactuar.text = texto
	interactuar.visible = not objetivo.is_empty()

func _process(delta: float) -> void:
	tiempo += delta
	_tarea -= delta
	if _tarea>0:
		return
	_tarea = 0.25
	var id := Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	if sesion != id:
		_actualizar_sesion()
	if not estado.is_empty() and (Red.en_batalla or juego.jugador.ko or (_online and not Red.en_mundo)):
		_actuar("salir")
	if not estado.is_empty() or Red.en_batalla:
		capa.hide()
		return
	_tutorial()
	capa.visible = not is_instance_valid(juego.hud.panel_progreso) and not is_instance_valid(juego.hud.mapa_completo)
	var pj := Vector2(juego.jugador.global_position.x,juego.jugador.global_position.z)
	_sitios(pj)
	if tiempo >= _proxima:
		_proxima = tiempo + (10.0 if _online and not disponible else 2.0)
		if not _online:
			var lista := []
			var tramo := floori(Time.get_unix_time_from_system()/240.0)
			for i in datos.sucesos.size():
				var nocturno: bool = datos.sucesos[i].clima == "noche"
				lista.append(ciclo._ultimo_estado == 0 if nocturno else (tramo+i+1)%3 == 0)
			_eventos(lista)
		elif not disponible and id != "":
			Red.expedicion("hola")
		evento = -1
		var distancia := INF
		for i in sucesos.size():
			if sucesos[i]:
				var p: Dictionary = datos.sucesos[i]
				var d := pj.distance_to(Vector2(p.x,p.z))
				if d<distancia:
					distancia=d
					evento=i
		reto.visible = evento >= 0
		if evento >= 0:
			var e: Dictionary = datos.sucesos[evento]
			reto.text = "Evento · %s · %d m" % [str(e.clima).capitalize(),int(distancia)]
