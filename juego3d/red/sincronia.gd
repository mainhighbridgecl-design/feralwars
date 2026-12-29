extends Node
## Une la escena del mundo con la red: manda la posición del jugador (10 veces por segundo), crea y mueve a
## los otros jugadores, y muestra los golpes PvP (daño flotante), el KO (estrellitas) y la reaparición en la base.
## PvP: los golpes que me llegan los resuelvo yo con mis defensas (jugador3d.recibir_golpe_pvp) y le contesto al
## servidor cuánto me quitaron; los estados y los apoyos que me ponen otros jugadores se aplican aquí.

const Son := preload("res://juego3d/audio/son.gd")
const JugadorRemoto := preload("res://juego3d/red/jugador_remoto.gd")
const NumeroFlotante := preload("res://juego/combate/numero_flotante.gd")
const Bases := preload("res://juego3d/red/bases.gd")
const Cordada := preload("res://juego3d/habilidades/recetas_paladin.gd")
const ENVIO := 0.1                 # segundos entre envíos de posición

var jugador: CharacterBody3D = null
var mundo: Node = null
var hud: Node = null

var _remotos := {}                 # id -> JugadorRemoto
var _capa: Control = null
var _t := 0.0


var visita: CanvasLayer
var _modo_previo: int
var _raton_previo: int
var _camara_mundo: Camera3D
var _capas_previas: int

func _ready() -> void:
	Red.sede.connect(_sede)
	var cl := CanvasLayer.new()
	cl.layer = 0
	add_child(cl)
	_capa = Control.new()
	_capa.set_anchors_preset(Control.PRESET_FULL_RECT)
	_capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(_capa)
	Red.desconectado.connect(_sin_red)
	Red.reconectado.connect(_de_vuelta)
	Red.reconexion_agotada.connect(_sin_respuesta)
	Red.estado.connect(_estado)
	Red.golpe.connect(_golpe)
	Red.ko.connect(_ko)
	Red.reaparecer.connect(_reaparecer)
	Red.habilidad_vista.connect(_habilidad_vista)
	Red.revivir.connect(_revivir)
	Red.golpe_entrante.connect(_golpe_entrante)
	Red.estado_puesto.connect(_estado_puesto)
	Red.apoyo_entrante.connect(_apoyo_entrante)
	Red.cubrir_entrante.connect(_cubrir_entrante)
	_enviar()


func _sin_red() -> void:
	_terminar_visita()
	for remoto in _remotos.values():
		remoto.queue_free()
	_remotos.clear()
	hud.avisar_botin("Conexión perdida." if Red.en_batalla else "Conexión perdida. Reconectando…",Color("ffb76c"))


func _de_vuelta() -> void:
	_t = 0.0
	_enviar()
	hud.avisar_botin("Conexión recuperada",Color("7de3ab"))


func _sin_respuesta() -> void:
	hud.avisar_botin("Sin conexión. Vuelve a entrar al mundo.",Color("ffb76c"))


func _process(delta: float) -> void:
	if not Red.en_mundo:
		return
	_t += delta
	if _t + 0.000001 >= ENVIO:
		_t = fposmod(maxf(0.0,_t - ENVIO),ENVIO)
		_enviar()


func _enviar() -> void:
	if jugador != null and not jugador.ko:
		Red.enviar_movimiento(jugador.global_position, jugador.angulo(), jugador.caminando(), jugador.golpes, jugador._dur_ataque,
				jugador.punto_ataque, jugador.montura, jugador.volando, jugador.invisible, jugador.modo_arma if jugador.modo_arma != "" else jugador.elemento_golpe())


func _estado(lista: Array) -> void:
	if is_instance_valid(visita):
		return
	var vistos := {}
	for d in lista:
		var id := str(d.get("id", ""))
		if id == Red.usuario_id:
			continue                         # la barra sigue la vida del jugador (antes la pisaba la del PvP y nunca bajaba)
		vistos[id] = true
		if _remotos.has(id):
			_remotos[id].actualizar(d)
		else:
			var r := JugadorRemoto.new()
			mundo.get_parent().add_child(r)
			r.iniciar(d, str(Red.personaje.get("bando", "")), _capa)
			_remotos[id] = r
	for id in _remotos.keys():
		if not vistos.has(id):
			_remotos[id].queue_free()
			_remotos.erase(id)


func _golpe(d: Dictionary) -> void:
	var obj := str(d.get("objetivo", ""))
	var hab = d.get("habilidad")
	if hab is String and str(d.get("atacante", "")) == Red.usuario_id and int(d.get("vida", 1)) <= 0 \
			and jugador != null and jugador.get("lanzador") != null:
		jugador.lanzador.reiniciar_al_matar(hab)      # Corte relámpago: derribó a un jugador, queda lista otra vez
	var cabeza := Vector3.ZERO
	if obj == Red.usuario_id:
		cabeza = jugador.global_position + Vector3(0, 2.3 + jugador.sobra(), 0)
		if d.get("forzado", false):
			# no contesté a tiempo y lo resolvió el servidor: se pasa la misma fracción de su vida máxima a la mía
			Son.ef(jugador.sonido_voz("herido"), jugador.global_position + Vector3(0, 1, 0))
			jugador.perder_vida_pvp(float(d.get("danio", 0)) / maxf(1.0, float(d.get("vm", 2000))))
		elif int(d.get("cu", 0)) > 0:
			# me cubre un Pastor (Cubrir aliado): esa parte del golpe que ya me había quitado se la llevó él
			jugador.devolver_vida(int(d["cu"]))
		if d.get("sv", false) and jugador.get("lanzador") != null:
			jugador.devolver_vida(0, 1.0)
			jugador.lanzador.siete_vidas_usada(d["sv"])  # Gato negro: el servidor me dejó con 1 de vida ("vuelta": el Chamán del Mastín tibetano, que además se levanta solo)
	elif _remotos.has(obj):
		cabeza = _remotos[obj].cabeza()
	else:
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null:
		var p := cam.unproject_position(cabeza)
		if obj == Red.usuario_id and cam.get("primera_persona") == true:
			p = get_viewport().get_visible_rect().size * Vector2(0.5, 0.62)   # en primera persona: el daño que recibo, al centro
		elif cam.is_position_behind(cabeza):
			p = Vector2(-1000, -1000)
		NumeroFlotante.crear(_capa, p, int(d.get("danio", 0)), bool(d.get("cr", false)), obj)


## Otro jugador me pegó: aplico lo mío (como contra un monstruo) y le digo al servidor cuánto me quitó.
func _golpe_entrante(d: Dictionary) -> void:
	var final := 0
	if jugador != null and not jugador.ko:
		var de: Node3D = _remotos.get(str(d.get("atacante", "")))
		var lan = jugador.get("lanzador")
		if lan != null:
			lan.de_efecto = not d.has("habilidad") and not bool(d.get("fisico", false))      # espinas, veneno, un Aldabazo: sigue a otro golpe
		final = jugador.recibir_golpe_pvp(int(d.get("danio", 0)), de, bool(d.get("fisico", false)),
				clampf(float(d.get("ignora", 0.0)), 0.0, 1.0), bool(d.get("ejecuta", false)), bool(d.get("ne", false)),
				float(d.get("pr", 0.0)), bool(d.get("cr", false)), bool(d.get("df", d.get("fisico", false))))
		if lan != null:
			lan.de_efecto = false
	Red.golpe_resultado(int(d.get("n", 0)), final)


## Un jugador le puso un estado a alguien: si soy yo, lo aplico de verdad (con mis inmunidades y cartas); si es
## otro, para que se vea (y cuente para mis golpes, como "marcado").
func _estado_puesto(d: Dictionary) -> void:
	var obj := str(d.get("objetivo", ""))
	var nodo: Node3D = jugador if obj == Red.usuario_id else _remotos.get(obj)
	if nodo == null or not is_instance_valid(nodo):
		return
	var quien: Node3D = _remotos.get(str(d.get("atacante", "")))
	var tipo := str(d.get("tipo", ""))
	var desde := Vector3(float(d.get("x", nodo.global_position.x)), nodo.global_position.y, float(d.get("z", nodo.global_position.z)))
	if quien != null and is_instance_valid(quien):
		desde = quien.global_position
	if d.has("cx"):                                     # el centro es otro: el tótem del Mastín tibetano, el lugar donde le clavaron la sombra
		desde = Vector3(float(d["cx"]), nodo.global_position.y, float(d["cz"]))
	if d.get("r") == true:                              # no le entró: lo resistió con sus stats o (f) está firme; lo decide el servidor
		var e := Estados.de(nodo)
		if d.get("b") == true:
			e.sin_golpe_hasta = 0.0
		if d.get("f") == true:
			e.firme(tipo)
		else:
			e.resistido(tipo)
		return
	Estados.desde_red = true
	if tipo == "revelar":
		Estados.de(nodo)._revelar()
	elif tipo == "sin_maldicion":                       # la lechuza las reventó todas
		Estados.de(nodo).quitar(["cuervo", "raton", "clavado", "hilo"])
	else:
		if d.get("b") == true:                          # de un golpe básico de magia: por un rato no le entra otro
			Estados.de(nodo).espera_de_golpe(float(d.get("s", 0)))
		Estados.de(nodo).aplicar(tipo, float(d.get("s", 0)), float(d.get("v", 0)), desde, quien)
	Estados.desde_red = false


## Un aliado me tiró una habilidad de apoyo: cura, cura en el tiempo, escudo, mejoras, sin KO, quitar estados.
func _apoyo_entrante(d: Dictionary) -> void:
	var lan = jugador.get("lanzador") if jugador != null else null
	if lan == null or jugador.ko:
		return
	var h := _habilidad(str(d.get("id", "")))
	if h.is_empty():
		return
	lan.aplicar_apoyo(h.get("mecanica", {}), clampf(float(d.get("m", 1.0)), 1.0, 2.0),
			{"de": str(d.get("de", "")), "du": float(d.get("du", 0.0)), "co": d.get("co", 0.0), "cu": float(d.get("cu", 1.0)), "v": int(d.get("v", 0))})
	if jugador.get("vivo") != null and is_instance_valid(jugador.vivo):
		jugador.vivo.siente("mimo")                      # lo ayudó un amigo: cuando se calme la cosa, ronronea


## Cubro a un aliado (Cubrir aliado, Cordada) y a él le pegó un monstruo: me llega su parte y la recibo como un golpe. El que aparece como atacante es
## el aliado: de él no me defiendo.
func _cubrir_entrante(d: Dictionary) -> void:
	if jugador == null or jugador.ko:
		return
	var de = _remotos.get(str(d.get("de", "")))
	var lan = jugador.get("lanzador")
	if lan != null:
		lan.de_efecto = true
	jugador.recibir_danio(maxi(0, int(d.get("d", 0))), de)
	if lan != null:
		lan.de_efecto = false
	if de != null and is_instance_valid(de) and Cordada.hay(jugador):
		Cordada.tiron(jugador, de)


## Habilidad por id en cualquier clase (para las de otros jugadores).
static func _habilidad(id: String) -> Dictionary:
	return Progresion.habilidad_de(id)


## Otro jugador carga una habilidad de mago: lanzador -> efectos de la carga (Lanzador.mostrar_carga).
var _cargas := {}


## Otro jugador lanzó una habilidad: se dibuja igual que la mía, sin daño (sus golpes y estados me llegan aparte).
## Con "c": empezó a cargarla (o se le cortó la carga), solo se ve la carga.
func _habilidad_vista(d: Dictionary) -> void:
	var r: Node3D = _remotos.get(str(d.get("lanzador", "")))
	var lan = jugador.get("lanzador")
	if r == null or lan == null:
		return
	var h := _habilidad(str(d.get("id", "")))
	if h.is_empty():
		return
	var mec: Dictionary = h.get("mecanica", {})
	var quien := str(d.get("lanzador", ""))
	if d.has("c"):                                   # empezó a cargarla (c = s) o la carga se cortó (c = 0)
		lan.quitar_carga(r, _cargas.get(quien, []))
		_cargas.erase(quien)
		if float(d["c"]) > 0.0:
			_cargas[quien] = lan.mostrar_carga(r, str(h["id"]), mec, clampf(float(d["c"]), 0.1, 3.0),
					str(h.get("elemento", "")))
		return
	if _cargas.has(quien):                           # la soltó: el efecto de la carga se va (la pose la pone el lanzamiento)
		lan.quitar_carga(r, _cargas[quien], false)
		_cargas.erase(quien)
	r.set_meta("lanzo", int(r.get_meta("lanzo", 0)) + 1)      # para el cuervo que lleve en la cabeza: atacó
	var dir := Vector3(float(d.get("dx", 0)), 0, float(d.get("dz", 1)))
	var punto := Vector3(float(d.get("px", r.global_position.x)), r.global_position.y, float(d.get("pz", r.global_position.z)))
	if float(d.get("du", 0.0)) > 0.0:                # Raíces del Golden: su tótem dura más (se ve igual de largo)
		mec = mec.duplicate()
		mec["duracion"] = float(mec.get("duracion", 0.0)) + clampf(float(d["du"]), 0.0, 5.0)
	lan.ejecutar(r, str(h["id"]), mec, true, dir, punto, int(d.get("v", 0)))


func _revivir(d: Dictionary) -> void:
	var obj := str(d.get("objetivo", ""))
	if obj == Red.usuario_id:
		jugador.poner_ko(false)
		jugador.curar_todo()
	elif _remotos.has(obj):
		_remotos[obj].poner_ko(false)


func _ko(d: Dictionary) -> void:
	var obj := str(d.get("objetivo", ""))
	if obj == Red.usuario_id:
		jugador.poner_ko(true)
	elif _remotos.has(obj):
		_remotos[obj].poner_ko(true)
		if str(d.get("atacante", "")) == Red.usuario_id and jugador != null and jugador.get("lanzador") != null:
			jugador.lanzador.al_derrotar_enemigo(_remotos[obj])      # Hijo del Nilo, Sigue el rastro


func _reaparecer(d: Dictionary) -> void:
	if str(d.get("objetivo", "")) != Red.usuario_id:
		return
	var base := Bases.base(str(Red.personaje.get("bando", "gatos")))
	if Red.en_batalla and d.has("x"):          # en el Battleground: la base de su bando en la arena
		base = Vector3(float(d["x"]), float(d.get("y", 9)), float(d["z"]))
	var c := Vector2i(floori(base.x), floori(base.z))
	mundo.preparar(c)
	jugador.colocar(mundo.centro_celda(c))
	jugador.poner_ko(false)
	jugador.curar_todo()
	_enviar()


func _sede(d: Dictionary) -> void:
	if d.op in ["salida","aviso"]:
		_terminar_visita()
		if not str(d.get("aviso","")).is_empty():
			hud.avisar_botin(d.aviso,Color("ffcb86"))
		return
	if d.op=="sala" and not is_instance_valid(visita):
		if not is_instance_valid(jugador) or jugador.ko:
			Red.visitar("salir")
			return
		var juego := get_parent()
		_camara_mundo = get_viewport().get_camera_3d()
		if is_instance_valid(_camara_mundo):
			_capas_previas = _camara_mundo.cull_mask
			_camara_mundo.cull_mask = 0
		_modo_previo = juego.process_mode
		_raton_previo = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		visita = preload("res://juego3d/mundo/visita_gremio.gd").new()
		add_child(visita)
		juego.process_mode = Node.PROCESS_MODE_DISABLED
	if is_instance_valid(visita):
		visita.recibir(d)


func _terminar_visita() -> void:
	if not is_instance_valid(visita):
		return
	visita.queue_free()
	visita = null
	if is_instance_valid(_camara_mundo):
		_camara_mundo.cull_mask = _capas_previas
	get_parent().process_mode = _modo_previo
	Input.mouse_mode = _raton_previo
	_t = 0.0
