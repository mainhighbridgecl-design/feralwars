extends CanvasLayer

const Accesos := preload("res://juego3d/mundo/accesos_astrava.gd")
const Sala := preload("res://juego3d/astra/caverna.gd")
const HUD := preload("res://juego/hud/hud.gd")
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
var panel: Node3D
var salida := Sala.boton("Salir",280,68)
var _secuencia := 0
var _enviar_pos := 0.0
var _pendiente := false
var _reserva := 0
var _retomando := false
var _partida_anterior := ""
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
var _online := false
var _trofeo := ""
var _trofeo_icono: Texture2D = null      # ícono de lo que se ganó, para el aviso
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
	capa.modulate.a = HUD.OPACIDAD                       # misma transparencia que el resto del HUD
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
	add_child(salida)
	salida.set_anchors_preset(Control.PRESET_CENTER_TOP)
	salida.offset_left = -285
	salida.offset_right = 285
	salida.offset_top = 18
	salida.offset_bottom = 86
	salida.hide()
	salida.modulate.a = HUD.OPACIDAD
	salida.pressed.connect(_salir)
	Red.aventura.connect(_recibir)
	Red.desconectado.connect(_al_corte)
	Red.reconectado.connect(_al_regresar)
	juego.camara.presentar(1.8)
	_online = Red.en_mundo
	_actualizar_sesion()

func _al_corte() -> void:
	_reserva = int(estado.get("expedicion",0))
	_partida_anterior = sesion
	_actualizar_sesion()


func _al_regresar() -> void:
	_actualizar_sesion()
	var reserva := _reserva
	_reserva = 0
	if reserva > 0 and sesion != "" and sesion == _partida_anterior and not juego.jugador.ko:
		_retomando = true
		_pendiente = true
		Red.expedicion("reanudar",0,{"expedicion":reserva})


func _actualizar_sesion() -> void:
	sesion = Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	_online = _online or Red.en_mundo
	disponible = false
	_eventos_anteriores.clear()
	torres.clear()
	_cerrar()
	if sesion != "":
		Red.expedicion("hola")

func _aviso(s: String, icono: Texture2D = null) -> void:
	juego.hud.avisar_botin(s,Color("ffd58e"),icono)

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
	# la guía vieja (moverse, saltar, equipo, mapa) ahora es parte de las misiones de la historia
	# (juego/datos/historia.json): el botón queda escondido
	guia.visible = false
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
	for puesto in get_tree().get_nodes_in_group("atiende"):
		marcas.append_array(puesto.marcas())

func _recibir(d: Dictionary) -> void:
	if d.has("utc"):
		disponible = int(d.get("version",0)) == 2
		_hora = float(d.utc)
		_ultima = Time.get_ticks_msec()
	if d.get("sucesos") is Array:
		_eventos(d.sucesos)
	if d.get("torres") is Array:
		for t in d.torres:
			torres[int(t.i)] = t
		_refrescar_mapa()
	if d.has("aviso"):
		_retomando = false
		_pendiente = false
		_aviso(d.aviso)
	if d.has("premio"):
		var nombre := str(Progresion.cosa(d.premio).get("nombre",d.premio))
		_trofeo = "Recibiste " + nombre
		_trofeo_icono = Progresion.icono(str(d.premio))
		_aviso(_trofeo,_trofeo_icono)
	if d.has("salida"):
		_cerrar()
	elif d.has("puerta") and not Red.en_batalla and int(d.get("version",0)) == 2:
		if (_pendiente or is_instance_valid(panel)) and not juego.jugador.ko:
			_ver_sala(d)

func _ver_sala(d: Dictionary) -> void:
	var puerta: Dictionary = datos.puertas[int(d.puerta)-1]
	var n := int(d.sala)
	if not estado.is_empty() and int(d.gen)<int(estado.gen):
		return
	var nueva := not is_instance_valid(panel) or int(estado.gen)!=int(d.gen)
	estado = d
	_pendiente = false
	var j = juego.jugador
	if nueva:
		if not j.has_meta("regreso_caverna"):
			j.set_meta("regreso_caverna",j.global_position)
			if j.montura != "":
				j.desmontar()
			capa.hide()
			salida.show()
		elif is_instance_valid(panel):
			panel.free()
		panel = Sala.new()
		juego.add_child(panel)
		panel.global_position = Vector3(d.cx,Sala.ALTURA,-1024)
		panel.construir(puerta,n)
		if juego.lanzador:
			juego.lanzador.mundo = panel
		j.colocar(panel.global_position+Vector3(0,0,4))
		if juego.camara.objetivo == j:
			juego.camara.global_position = juego.camara._destino()
		var m := preload("res://juego3d/combate/monstruo3d.gd").new()
		panel.enemigo = m
		m.mundo = panel
		m.jugador = j
		m.capa = monstruos.capa
		panel.add_child(m)
		var ficha: Dictionary = monstruos._datos[puerta.salas[n-1]].duplicate()
		ficha.agresivo = true
		if n==3:
			ficha.rango = "jefe"
		m.preparar(ficha,panel.global_position+Vector3(0,0,-3))
		juego.hud.astra.enfocar(m,0)
		if is_instance_valid(juego.hud.minimapa):
			juego.hud.minimapa.sala = panel
		if Red.en_mundo:
			m.impacto_sala = _impacto.bind(int(d.gen))
		else:
			m.derrotado.connect(_derrota_local)
		_enviar_pos = 0
		if _retomando:
			_retomando = false
			_aviso("Expedición recuperada · Sala %d de 3" % n)
		else:
			_aviso(str(puerta.nombre)+" · "+str(ficha.nombre))
	salida.text = "Sala %d / 3    ·    Salir de la mazmorra" % n
	var rival = panel.enemigo
	var era_replica: bool = rival.replica
	if Red.en_mundo:
		rival.aplicar_red(d)
	if (nueva or era_replica) and not rival.replica and rival.vida > 0:
		rival._empezar_caza()

func _impacto(danio: int, gen: int) -> void:
	if estado.is_empty() or gen != int(estado.gen) or juego.jugador.ko:
		return
	_secuencia += 1
	Red.expedicion("impacto",0,{"gen":gen,"dano":danio,"seq":_secuencia})

func _derrota_local(m: Node3D) -> void:
	await get_tree().create_timer(0.65).timeout
	if not is_instance_valid(panel) or panel.enemigo != m or juego.jugador.ko:
		return
	if int(estado.sala)==3:
		_botin(int(estado.puerta))
		_aviso(_trofeo,_trofeo_icono)
		_cerrar()
	else:
		var d := estado.duplicate()
		d.sala += 1
		d.gen += 1
		_ver_sala(d)

func _salir() -> void:
	if Red.en_mundo and not Red.en_batalla:
		Red.expedicion("salir")
	_cerrar()

func _cerrar() -> void:
	_retomando = false
	_pendiente = false
	if is_instance_valid(panel):
		var j = juego.jugador
		if juego.lanzador:
			juego.lanzador.mundo = juego.mundo
		if j.has_meta("regreso_caverna"):
			if not j.ko:
				j.colocar(j.get_meta("regreso_caverna"))
				if juego.camara.objetivo == j:
					juego.camara.global_position = juego.camara._destino()
			j.remove_meta("regreso_caverna")
		panel.free()
		panel = null
		salida.hide()
		capa.show()
	estado = {}
	_trofeo = ""
	_trofeo_icono = null

func _limites() -> void:
	var j = juego.jugador
	if j.ko:
		_salir()
		return
	salida.visible = not is_instance_valid(juego.hud.panel_progreso) and not is_instance_valid(juego.hud.mapa_completo)
	var pos: Vector3 = j.global_position-panel.global_position
	if absf(pos.x)>11.6 or absf(pos.z)>11.6 or pos.y < -1 or pos.y>13:
		j.colocar(panel.global_position+Vector3(clampf(pos.x,-10,10),0,clampf(pos.z,-10,10)))
	if Red.en_mundo and not Red.en_batalla and tiempo>=_enviar_pos and is_instance_valid(panel.enemigo):
		_enviar_pos = tiempo+0.18
		var m = panel.enemigo
		if not m.replica and m.vida>0:
			Red.expedicion("posicion",0,{"gen":estado.gen,"x":m.global_position.x,"z":m.global_position.z})

func _botin(indice: int) -> void:
	var pj := Red.progreso
	var tramo := ceili(float(datos.puertas[indice-1].nivel)/10.0)
	var rareza := "legendario" if randf() < 0.2 else "epico"
	var opciones := []
	for o in Progresion.forja().piezas:
		if not o.get("accesorio", false) and o.tramo == tramo and o.rareza == rareza and pj.casa() in o.razas:
			opciones.append(o)
	if opciones.is_empty() or pj.inventario.size() >= Progresion.INVENTARIO_MAX:
		Red.sumar_oro_local(100)
		_trofeo = "100 de oro"
		_trofeo_icono = juego.hud.ICONO_ORO
	else:
		var pieza: Dictionary = opciones.pick_random()
		pj.inventario.append(pieza.id)
		pj.cambio.emit()
		_trofeo = "Recibiste " + str(pieza.nombre)
		_trofeo_icono = Progresion.icono(str(pieza.id))
	config.set_value("tiempos","descanso",Time.get_unix_time_from_system()+120.0)
	config.save(AJUSTES)

func _usar() -> void:
	if objetivo.is_empty() or juego.jugador.ko or Red.en_batalla:
		return
	if objetivo.has("atiende"):                             # el que tiene su propio puesto (la peluquería)
		if is_instance_valid(objetivo.atiende):
			objetivo.atiende.atender()
		return
	if objetivo.has("pestana"):
		var ciudad = juego.mundo.get("capital")
		if is_instance_valid(ciudad):
			var punto: Vector3 = juego.jugador.global_position
			var actual: Dictionary = ciudad.cercano(Vector2(punto.x,punto.z))
			if actual.get("pestana")==objetivo.pestana:
				juego.hud.abrir_progreso(objetivo.pestana)
		return
	var p: Dictionary = objetivo.p
	var i := int(objetivo.i)
	var op := "entrar" if p.tipo == "mazmorra" else "puesto"
	# La lista se refresca cada cuarto de segundo. Validar también al pulsar.
	if op == "entrar" and not Accesos.puede_entrar(p,juego.jugador.global_position):
		objetivo = {}
		interactuar.hide()
		return
	_trofeo = ""
	_trofeo_icono = null
	if Red.en_mundo:
		if disponible:
			if op == "entrar":
				_pendiente = true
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
			_ver_sala({"puerta":i,"sala":1,"gen":1,"cx":-1024})
	elif p.tipo == "recurso":
		if ahora < config.get_value("tiempos",str(i),0):
			_aviso("El recurso se está regenerando")
		elif Red.progreso.recibir_cosa(p.item)>0:
			config.set_value("tiempos",str(i),ahora+120)
			config.save(AJUSTES)
			_aviso("Recibiste " + str(Progresion.cosa(p.item).nombre),Progresion.icono(str(p.item)))
		else:
			_aviso("Bolsa llena")
	elif p.tipo == "mercader":
		if Red.oro < 12:
			_aviso("Necesitas 12 de oro")
		elif Red.progreso.recibir_cosa("pocion_1")>0:
			Red.sumar_oro_local(-12)
			_aviso("Poción de vida I",Progresion.icono("pocion_1"))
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
	if p.tipo == "mazmorra" and Accesos.SUELOS.has(p.get("estilo","")):
		# La arquitectura pertenece al mundo. Aquí sólo se gestiona su nombre.
		l.position = Vector3(0,5.85,1.45)
		if p.estilo=="cueva":l.position.z=10.65
		elif p.estilo=="volcan":l.position=l.position.rotated(Vector3.UP,Accesos.GIRO_VOLCAN)
		l.pixel_size = 0.008
		l.visibility_range_end = 34.0
	elif p.tipo == "mercader":
		l.visibility_range_end = 8.0
		var ruta := "res://arte3d/personajes/%s/quieto.glb" % p.modelo
		if ResourceLoader.exists(ruta):
			var actor := (load(ruta) as PackedScene).instantiate()
			nodo.add_child(actor)
			for mi in actor.find_children("*","MeshInstance3D",true,false):
				var mat := ShaderMaterial.new()
				mat.shader = preload("res://juego3d/materiales/voxel.gdshader")
				mi.material_override = mat
	else:
		var piezas := preload("res://juego3d/mundo/paisaje.gd").new()
		var tono := str(p.get("color","83e6cb" if p.tipo=="recurso" else "dbabfc"))
		l.position.y = piezas.sitio(p.tipo,tono)
		piezas.terminar(nodo)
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
					var siguiente := pos + Vector2(cos(paseo)*1.2,sin(paseo)*1.5)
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
			var al_alcance := Accesos.puede_entrar(p,juego.jugador.global_position) if p.tipo == "mazmorra" else d <= 6.0
			if p.tipo == "mazmorra":
				# Al llegar, el botón ya presenta el nombre. Mantener la fachada despejada.
				nodo.get_node("Leyenda").visible = not al_alcance
			if d < menor and al_alcance and texto != "":
				menor = d
				objetivo = {"p":p,"i":i+1}
				interactuar.text = texto
	var ciudad = juego.mundo.get("capital")
	if is_instance_valid(ciudad):
		var vecino: Dictionary = ciudad.cercano(pj)
		if not vecino.is_empty() and vecino.distancia<menor:
			menor = vecino.distancia
			objetivo = vecino
			interactuar.text = "%s · %s" % [vecino.nombre,vecino.servicio]
	for puesto in get_tree().get_nodes_in_group("atiende"):
		var quien: Dictionary = puesto.cercano(pj)
		if not quien.is_empty() and quien.distancia<menor:
			menor = quien.distancia
			objetivo = quien
			interactuar.text = "%s · %s" % [quien.nombre,quien.servicio]
	interactuar.visible = not objetivo.is_empty()

func _process(delta: float) -> void:
	tiempo += delta
	if is_instance_valid(panel):
		_limites()
	_tarea -= delta
	if _tarea>0:
		return
	_tarea = 0.25
	var id := Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	if sesion != id:
		_actualizar_sesion()
	if not estado.is_empty() and (Red.en_batalla or juego.jugador.ko or (_online and not Red.en_mundo)):
		_salir()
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
