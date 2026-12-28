extends Node3D
## Escena principal 3D: mundo por zonas (juego/datos/mundo/indice.json, cargado por trozos) + jugador +
## muñeco + cámara + HUD. El Pantano Pulga de prueba sigue en el repo con juego3d/mundo/mundo3d.gd.
## Con sesión online (Red, desde juego3d/escenas/entrada.tscn) usa el personaje del servidor (raza, bando,
## última posición o la base de su bando) y muestra a los demás jugadores. Sin conexión (Red.sin_conexion) usa
## el personaje local, sin red: no hay otros jugadores y la posición se guarda en el equipo cada 10 s y al salir.

const Razas := preload("res://juego3d/jugador/razas.gd")
const Bases := preload("res://juego3d/red/bases.gd")
const Sincronia := preload("res://juego3d/red/sincronia.gd")
const Battleground := preload("res://juego3d/battleground/battleground.gd")
const PanelMercado := preload("res://juego/hud/panel_progreso.gd")
const Monstruos := preload("res://juego3d/combate/monstruos.gd")
const Bots := preload("res://juego3d/bots/bots.gd")
const Son := preload("res://juego3d/audio/son.gd")
const ParticulasAmbiente := preload("res://juego3d/ambiente/particulas_ambiente.gd")
const VegetacionPantano := preload("res://juego3d/ambiente/vegetacion_pantano.gd")
const PostalPantano := preload("res://juego3d/ambiente/postal_pantano.gd")
const CalidadAuto := preload("res://juego3d/ambiente/calidad_auto.gd")
const PanelProgreso := preload("res://juego/hud/panel_progreso.gd")
const REAPARECER_EN := 4.0        # segundos tumbado tras perder contra un monstruo
const GUARDAR_LOCAL_CADA := 10.0
const EXP_MUNECO := 50            # experiencia por derribar la barra del muñeco...
const NIVEL_MAX_MUNECO := 3       # ...solo mientras el personaje aprende (hasta nivel 3)

@onready var mundo = $Mundo3D
@onready var jugador = $Jugador3D
@onready var muneco = $Muneco3D
@onready var camara = $Camara
@onready var hud = $HUD
@onready var aviso_region = $AvisoRegion

var _local := false
var lanzador: Lanzador = null


## Teclas 1-4 en PC: lanzan la activa de cada slot. Espacio: saltar. G: montar / bajarse de la montura.
var aventura: Node

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_SPACE:
		jugador.saltar()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_G:
		jugador.alternar_montura()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and lanzador != null:
		var k: int = event.physical_keycode
		if k >= KEY_1 and k <= KEY_4:
			if not lanzador.lanzar_slot(k - KEY_1):
				pass
			get_viewport().set_input_as_handled()
	if event is InputEventKey and not event.pressed and lanzador != null:
		var k2: int = event.physical_keycode
		if k2 >= KEY_1 and k2 <= KEY_4:
			lanzador.soltar_slot(k2 - KEY_1)                # las que se cargan manteniendo (Disparo cargado)
			get_viewport().set_input_as_handled()


var _capa_bots: Control = null


## Activa / desactiva los bots (Opciones). Solo sin conexión.
func poner_bots(si: bool) -> void:
	var hay := get_node_or_null("Bots")
	if hay != null:
		hay.name = "BotsQuitando"
		hay.queue_free()
	if not si or not Red.sin_conexion:
		return
	var bots := Bots.new()
	bots.name = "Bots"
	bots.mundo = mundo
	bots.jugador = jugador
	bots.capa = _capa_bots
	bots.bando_jugador = str(Red.personaje.get("bando", "gatos"))
	add_child(bots)


func _ready() -> void:
	add_to_group("usar_cosa")               # el panel (bolsa de la forja) usa pociones y pergaminos por aquí
	var nombre := "Mishi"
	var raza := "gato_maine_coon"
	var sexo := "macho"
	var cara := {}
	var inicio: Vector2i = mundo.inicio
	var online: bool = Red.en_mundo
	_local = Red.sin_conexion and not online and not Red.personaje.is_empty()
	if online or _local:
		nombre = Red.nombre
		raza = str(Red.personaje.get("raza", raza))
		sexo = Razas.sexo_valido(Red.personaje.get("sexo", sexo))
		cara = Razas.cara_de(Red.personaje)
		var p: Dictionary = Red.personaje
		if p.has("x") and p.get("x") != null and not Bases.fuera_de_casa(str(p.get("bando", "gatos")), float(p["x"]), float(p["z"])):
			inicio = Vector2i(floori(float(p["x"])), floori(float(p["z"])))
		else:
			var b := Bases.base(str(p.get("bando", "gatos")))
			inicio = Vector2i(floori(b.x), floori(b.z))
		jugador.poner_raza(raza, sexo, cara)
	Red.progreso = Progresion.nueva(raza, Red.personaje.get("progreso", {}))
	jugador.progreso = Red.progreso
	Red.progreso.cambio.connect(_al_cambiar_progreso)
	Red.progreso.nivel_subido.connect(_al_subir_nivel)
	muneco.derribado.connect(_al_derribar_muneco)
	jugador.poner_equipo(Red.progreso.rarezas_puestas())
	Red.progreso.equipo_cambiado.connect(func() -> void:
		jugador.poner_equipo(Red.progreso.rarezas_puestas())
		hud.poner_retrato_equipo(_raza, Red.progreso.rarezas_puestas(), _sexo, _cara, Red.progreso.clase_id)
		Son.ef("equipar"))
	Red.progreso.clase_cambiada.connect(_poner_nombre_clase)
	jugador.vida_cambiada.connect(func(a: int, m: int) -> void: hud.poner_vida(a, m))
	jugador.derrotado.connect(_al_perder)
	Red.progreso.cambio.connect(_marcar_progreso)
	Red.exp_ganada.connect(_al_ganar_exp)
	Red.progreso_servidor.connect(_al_corregir_progreso)

	var celda_muneco := Bases.muneco(str(Red.personaje.get("bando", "gatos")))
	mundo.preparar(celda_muneco)
	muneco.mundo = mundo
	muneco.colocar(celda_muneco)
	mundo.preparar(inicio)      # trozos alrededor de la aparición antes de poner al jugador
	mundo.objetivo = jugador
	mundo.region_cambiada.connect(aviso_region.mostrar)
	jugador.camara = camara
	jugador.mundo = mundo
	var entrada: Vector3 = mundo.centro_celda(inicio)
	if is_instance_valid(mundo.capital):
		entrada = mundo.capital.entrada_libre(entrada)
	jugador.colocar(entrada)
	camara.objetivo = jugador
	camara.global_position = camara._destino()
	var particulas := ParticulasAmbiente.new()          # luciérnagas, polen y bruma en el Pantano Pulga
	particulas.objetivo = jugador
	particulas.mundo = mundo
	add_child(particulas)
	var vegetacion := VegetacionPantano.new()          # árboles, juncos, rocas y troncos del Pantano
	vegetacion.objetivo = jugador
	vegetacion.mundo = mundo
	add_child(vegetacion)
	var postal := PostalPantano.new()                  # puente, torre, camino y arboledas del Pantano
	postal.objetivo = jugador
	postal.mundo = mundo
	add_child(postal)

	hud.movimiento.connect(func(v: Vector2) -> void: jugador.entrada = Vector2.ZERO if jugador.ko else v)
	hud.ataque.connect(jugador.atacar)
	hud.girar_camara.connect(camara.girar_continuo)
	hud.primera_persona.connect(camara.siguiente_vista)
	hud.saltar.connect(jugador.saltar)
	hud.saltar.connect(func() -> void: jugador.salto_tactil = true)        # volando: subir mientras se mantiene
	hud.salto_soltado.connect(func() -> void: jugador.salto_tactil = false)
	hud.montura.connect(jugador.alternar_montura)
	jugador.montura_cambiada.connect(func(m: String) -> void: hud.poner_montado(m != ""))
	hud.poner_mundo(jugador, camara, mundo)
	# estaciones (calendario e indicador en el HUD; aún no cambian el cielo)
	var calendario := preload("res://juego3d/ambiente/calendario_estaciones.gd").new()
	calendario.name = "CalendarioEstaciones"
	calendario.estacion_cambiada.connect(_mostrar_estacion)
	add_child(calendario)
	camara.vista_cambiada.connect(func(v: int) -> void: hud.boton_ojo.vista = v)
	# la última vista elegida en este equipo (la primera vez: detrás del personaje)
	camara.poner_vista(camara.vista_guardada(), false)

	# habilidades: maná, enfriamientos, lanzar desde los slots (o teclas 1-4 en PC)
	lanzador = Lanzador.new()
	lanzador.name = "Lanzador"
	lanzador.jugador = jugador
	lanzador.progreso = Red.progreso
	lanzador.mundo = mundo
	jugador.lanzador = lanzador
	add_child(lanzador)
	hud.lanzador = lanzador
	hud.habilidad.connect(lanzador.lanzar_slot)
	hud.habilidad_soltada.connect(lanzador.soltar_slot)
	lanzador.fallo.connect(hud.sacudir_slot)
	lanzador.mana_cambiado.connect(func(a: int, m: int) -> void: hud.poner_mana(a, m))
	lanzador.lanzada.connect(func(id: String, d: Dictionary) -> void:
		if Red.en_mundo:
			Red.lanzar_habilidad(id, d))
	# carga de las habilidades de mago: los demás la ven y el servidor anota desde cuándo carga
	lanzador.casteo_empezado.connect(func(id: String, s: float) -> void:
		if Red.en_mundo:
			Red.cargar_habilidad(id, s))
	lanzador.casteo_cortado.connect(func(id: String) -> void:
		if Red.en_mundo:
			Red.cargar_habilidad(id, 0.0))

	# Vida, maná y experiencia salen de la progresión; energía y día/noche aún son de la Fase 1.
	_nombre = nombre
	_raza = raza
	_sexo = sexo
	_cara = Razas.cara_de(cara)
	_poner_nombre_clase()
	hud.poner_retrato_equipo(raza, Red.progreso.rarezas_puestas(), sexo, _cara, Red.progreso.clase_id)   # el retrato muestra lo que lleva puesto
	_al_cambiar_progreso()
	hud.poner_energia(30, 30)
	Red.oro = int(Red.personaje.get("oro", Red.oro))
	hud.poner_monedas(Red.oro)                         # el panel de monedas muestra el oro
	Red.oro_cambio.connect(func(o: int, ganado: int) -> void:
		hud.poner_monedas(o)
		if ganado > 0:
			hud.avisar_botin("+%d de oro" % ganado, Color(1.0, 0.85, 0.35), hud.ICONO_ORO)
		_guardar_local())
	Red.mercado_aviso.connect(_al_aviso_mercado)
	Red.refinado.connect(_al_refinar)
	Red.look_cambiado.connect(_al_cambiar_look)
	# ciclo de día y noche (40 min, solo visual: no da ventaja a ningún bando); maneja el cielo, la luz y el ícono del HUD
	var ciclo := preload("res://juego3d/ambiente/ciclo_dia_noche.gd").new()
	ciclo.name = "CicloDiaNoche"
	ciclo.sol = $Sol
	ciclo.ambiente = $Ambiente
	ciclo.calendario = calendario
	mundo.region_cambiada.connect(ciclo.region)
	ciclo.cambio_de_dia.connect(hud.poner_dia)
	ciclo.direccion_solar_actualizada.connect(mundo.actualizar_sol_del_agua)
	add_child(ciclo)
	var clima := preload("res://juego3d/astra/clima.gd").new()
	clima.objetivo = jugador
	clima.mundo = mundo
	clima.ciclo = ciclo
	clima.vegetacion = vegetacion
	add_child(clima)


	# monstruos para farmear (cerca del jugador); barras y números en una capa sobre el mundo
	var capa_l := CanvasLayer.new()
	capa_l.layer = 0
	add_child(capa_l)
	var capa := Control.new()
	capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.set_anchors_preset(Control.PRESET_FULL_RECT)
	capa_l.add_child(capa)
	var monstruos := Monstruos.new()
	monstruos.name = "Monstruos"
	monstruos.mundo = mundo
	monstruos.jugador = jugador
	monstruos.capa = capa
	add_child(monstruos)
	monstruos.botin.connect(_al_recibir_botin)
	# sin conexión: 19 gatos y 20 perros manejados por el juego que farmean y pelean con el bando contrario
	_capa_bots = capa
	poner_bots(Bots.activados())

	if _local:
		var t := Timer.new()
		t.wait_time = GUARDAR_LOCAL_CADA
		t.autostart = true
		t.timeout.connect(_guardar_local)
		add_child(t)
		_guardar_local()
	var bg := Battleground.new()                       # Battleground: arena, marcador y vuelta al mundo
	bg.name = "Battleground"
	bg.jugador = jugador
	bg.mundo = mundo
	bg.hud = hud
	bg.aviso_region = aviso_region
	add_child(bg)
	if online:
		var s := Sincronia.new()
		s.name = "Sincronia"
		s.jugador = jugador
		s.mundo = mundo
		s.hud = hud
		add_child(s)
	var calidad := CalidadAuto.new()                   # mide FPS y baja/sube efectos para sostener 30 FPS en Android
	calidad.sol = get_node_or_null("Sol")
	calidad.ambiente = get_node_or_null("Ambiente")
	calidad.particulas = particulas
	calidad.vegetacion = vegetacion
	calidad.jugador = jugador
	add_child(calidad)
	# la calidad elegida en Opciones (Automático, o una fija)
	PanelProgreso.aplicar_calidad_guardada.call_deferred(get_tree())
	aventura = preload("res://juego3d/astra/aventura.gd").new()
	aventura.juego = self
	aventura.clima = clima
	aventura.ciclo = ciclo
	aventura.monstruos = monstruos
	add_child(aventura)
	# santuarios elementales: el Círculo de los Elementos y las mazmorras de grupo (juego3d/santuarios/)
	var santuarios := preload("res://juego3d/santuarios/santuarios.gd").new()
	santuarios.juego = self
	santuarios.monstruos = monstruos
	add_child(santuarios)
	# las mascotas: la mía y las de los otros jugadores (juego3d/mascotas/)
	var mascotas := preload("res://juego3d/mascotas/mascotas.gd").new()
	mascotas.name = "Mascotas"
	mascotas.juego = self
	mascotas.monstruos = monstruos
	add_child(mascotas)
	# la historia: el sabio, el capitán y las misiones del capítulo 1 (juego3d/historia/)
	var historia := preload("res://juego3d/historia/historia_mundo.gd").new()
	historia.name = "Historia"
	historia.juego = self
	add_child(historia)
	# la peluquería de Miraluna, para cambiarse el look pagando oro (juego3d/mundo/peluqueria.gd)
	var peluqueria := preload("res://juego3d/mundo/peluqueria.gd").new()
	peluqueria.name = "Peluqueria"
	peluqueria.juego = self
	add_child(peluqueria)


var _nombre := ""
var _raza := ""
var _sexo := "macho"
var _cara := {}


## Cambió de look en la peluquería: se ve en el mundo, en el retrato y en el panel del personaje.
func _al_cambiar_look(d: Dictionary) -> void:
	if not d.get("ok", false):
		return
	_cara = Razas.cara_de(d)
	jugador.poner_cara(_cara)
	hud.poner_retrato_equipo(_raza, Red.progreso.rarezas_puestas(), _sexo, _cara, Red.progreso.clase_id)
	_guardar_local()


## Maine Coon · Guerrero
func _raza_clase() -> String:
	return "%s · %s" % [Razas.nombre(_raza), Razas.clase(_raza, Red.progreso.clase_id)]


## Al entrar y cuando cambia de clase (la eligió, o está probando una prestada).
func _poner_nombre_clase() -> void:
	if lanzador != null:
		lanzador.estrenar_clase()
	var foto := Razas.retrato(_raza, _sexo, Red.progreso.clase_id)
	hud.poner_retrato(foto)
	hud.poner_progreso(Red.progreso, foto, _raza_clase(), _raza, _sexo, _cara)


func _al_cambiar_progreso() -> void:
	var p := Red.progreso
	var v := p.valores()
	hud.poner_jugador("%s  Nv %d" % [_nombre, p.nivel], _raza_clase())
	if jugador.vida < 0.0 or jugador.vida > float(v["vida_max"]):
		jugador.vida = float(v["vida_max"])
	hud.poner_vida(int(jugador.vida), int(v["vida_max"]))
	if lanzador != null and lanzador.mana >= 0.0:
		hud.poner_mana(int(lanzador.mana), int(lanzador.mana_max()))
	else:
		hud.poner_mana(int(v["mana_max"]), int(v["mana_max"]))
	if p.en_nivel_max():
		hud.poner_exp(1, 1)
	else:
		hud.poner_exp(p.experiencia, p.exp_para_subir())
	Red.personaje["nivel"] = p.nivel
	Red.personaje["progreso"] = p.a_diccionario()


func _al_subir_nivel(n: int) -> void:
	Son.ef("subir_nivel")
	if jugador.vivo != null:
		jugador.vivo.siente("nivel")
	aviso_region.mostrar("¡Nivel %d!" % n, "+%d puntos de atributo y +1 de habilidad" % Progresion.puntos_por_nivel())
	_guardar_local()


const NOMBRE_RAREZA := {"normal": "Normal", "superior": "Superior", "epico": "Épico", "legendario": "Legendario"}


## Material o usable que soltó un monstruo (resultado: cuántos entraron, o "lleno" si ya tenía el máximo).
func _al_recibir_botin(id: String, resultado: String) -> void:
	var c := Progresion.cosa(id)
	if str(c.get("tipo", "")) == "carta":
		Son.ef("botin_legendario")
		aviso_region.mostrar("¡%s!" % c.get("nombre", id), str(c.get("texto", "")))
	match str(c.get("clase", "")):
		"nucleo": Son.ef("botin_legendario")
		"esencia": Son.ef("botin_epico")
		_: Son.ef("botin_recoger")
	var color := Color(str(c.get("color", "#ffffff")))
	if resultado == "lleno":
		hud.avisar_botin("%s: ya tienes el máximo" % c.get("nombre", id), Color(0.8, 0.8, 0.8), Progresion.icono(id))
	else:
		hud.avisar_botin("+%s %s" % [resultado, c.get("nombre", id)], color.lerp(Color.WHITE, 0.35), Progresion.icono(id))
	_guardar_local()


# ------------------------------------------------------------------ usables (juego/datos/forja.json)

var _espera_pocion := 0.0              # Time.get_ticks_msec() hasta el que no se puede tomar otra poción
var _volviendo := false


func usar_cosa(id: String) -> void:
	var c := Progresion.cosa(id)
	if c.is_empty() or Red.progreso == null or not is_instance_valid(jugador) or jugador.ko:
		return
	match str(c.get("efecto", "")):
		"bendicion":
			if Red.en_mundo and not Red.en_batalla:
				Red.bendicion_enviar("usar", {"id": id})
			else:
				hud.avisar_botin("Las bendiciones se usan en el mundo conectado", Color(0.85, 0.85, 0.85))
		"curar":
			if Time.get_ticks_msec() < _espera_pocion:
				hud.avisar_botin("Espera %d s para otra poción" % ceili((_espera_pocion - Time.get_ticks_msec()) / 1000.0), Color(0.85, 0.85, 0.85))
				return
			# en la arena manda la vida del PvP (la lleva el servidor): no se mira la de los monstruos
			if not Red.en_batalla and (jugador.vida < 0.0 or jugador.vida >= jugador.vida_max()):
				hud.avisar_botin("Ya tienes la vida llena", Color(0.85, 0.85, 0.85))
				return
			if Red.progreso.cuantos(id) <= 0:
				return
			if Red.en_mundo:
				Red.usar(id)                     # antes de descontarla: el servidor la ve en la bolsa y cura el PvP
			Red.progreso.usar(id)
			_espera_pocion = Time.get_ticks_msec() + int(float(c.get("espera", 10.0)) * 1000.0)
			var mas := 1.0 + float(Red.progreso.efectos_cartas()["cura_pociones"]) / 100.0   # carta de la Rata de las ruinas
			jugador.curar(int(round(jugador.vida_max() * float(c.get("valor", 0.3)) * mas)))
			Son.ef("botin_recoger")
			hud.avisar_botin("Usaste %s" % c["nombre"], Color(1.0, 0.55, 0.6), Progresion.icono(id))
			_guardar_local()
		"regreso":
			if Red.en_batalla:
				hud.avisar_botin("No se puede usar en la batalla", Color(0.85, 0.85, 0.85))
				return
			if _volviendo or Red.progreso.usar(id).is_empty():
				return
			_volviendo = true
			_guardar_local()
			aviso_region.mostrar("Volviendo a la base…", "Pergamino de regreso")
			await get_tree().create_timer(float(c.get("espera", 3.0))).timeout
			_volviendo = false
			if not is_instance_valid(jugador) or jugador.ko:
				return
			var b := Bases.base(str(Red.personaje.get("bando", "gatos")))
			var cb := Vector2i(floori(b.x), floori(b.z))
			mundo.preparar(cb)
			jugador.colocar(mundo.centro_celda(cb))
			Son.ef("reaparecer")


## Aviso del mercado: el servidor manda qué pasó y con qué cosa; aquí se arma el texto con su nombre.
func _al_aviso_mercado(d: Dictionary) -> void:
	var cosa := str(d.get("cosa", ""))
	var n := int(d.get("n", 1))
	var nombre := PanelMercado.nombre_cosa(cosa)
	if n > 1:
		nombre = "%d x %s" % [n, nombre]
	var texto := str(d.get("texto", ""))
	match str(d.get("accion", "")):
		"vendiste": texto = "Vendiste %s por %d de oro" % [nombre, int(d.get("oro", 0))]
		"compraste": texto = "Compraste %s" % nombre
		"carta_sacada": texto = "Sacaste %s de la pieza por %d de oro" % [nombre, int(d.get("oro", 0))]
	hud.avisar_botin(texto, Color(1.0, 0.85, 0.35), Progresion.icono(cosa) if cosa != "" else null)
	if str(d.get("accion", "")) == "vendiste":
		Son.ef("moneda")


## Resultado del refinado (en línea lo manda el servidor; sin conexión, Red).
func _al_refinar(d: Dictionary) -> void:
	var n := int(d.get("nivel", 0))
	if bool(d.get("ok", false)):
		hud.avisar_botin("¡Refinado a +%d!" % n, Color(1.0, 0.85, 0.35), null)
		Son.ef("botin_epico")
	else:
		hud.avisar_botin("El refinado falló: la pieza quedó en +%d" % n, Color(0.9, 0.45, 0.4), null)


## Perdió contra un monstruo: queda KO un momento y vuelve a la base de su bando con la vida llena.
func _al_perder() -> void:
	Son.ef("ko_jugador")
	await get_tree().create_timer(REAPARECER_EN).timeout
	if not is_instance_valid(jugador):
		return
	var b := Bases.base(str(Red.personaje.get("bando", "gatos")))
	var c := Vector2i(floori(b.x), floori(b.z))
	mundo.preparar(c)
	jugador.colocar(mundo.centro_celda(c))
	jugador.poner_ko(false)
	jugador.curar_todo()
	Son.ef("reaparecer")


func _al_derribar_muneco() -> void:
	if Red.progreso.nivel < NIVEL_MAX_MUNECO:
		Red.progreso.sumar_exp(EXP_MUNECO)


# ---- guardar / enviar el progreso: al subir de nivel, al gastar puntos (agrupado cada medio segundo) y al salir
const GUARDAR_PROGRESO_TRAS := 0.5
var _progreso_pendiente := -1.0


func _marcar_progreso() -> void:
	if _progreso_pendiente < 0.0:
		_progreso_pendiente = GUARDAR_PROGRESO_TRAS


func _process(delta: float) -> void:
	if _progreso_pendiente >= 0.0:
		_progreso_pendiente -= delta
		if _progreso_pendiente < 0.0:
			_guardar_progreso()


func _guardar_progreso() -> void:
	if _local:
		_guardar_local()
	elif Red.en_mundo:
		Red.enviar_progreso()


## Experiencia que da el servidor (KO en PvP). Mismas reglas que en el servidor, así que quedan iguales.
func _al_ganar_exp(cantidad: int) -> void:
	Red.progreso.sumar_exp(cantidad)


## El servidor rechazó lo enviado: se vuelve a lo que él tiene como válido.
func _al_corregir_progreso(d: Dictionary, motivo: String) -> void:
	if motivo not in ["compra", "mercado", "aventura", "reinicio", "reconexion", "refinado", "carta", "mision", "clase"]:   # compras del Battleground y del mercado también llegan por aquí; reconexion: volvió a entrar y sigue con lo que tenía el servidor
		push_warning("El servidor corrigió el progreso: " + motivo)
	Red.progreso.desde_diccionario(d)
	Red.progreso.cambio.emit()


func _guardar_local() -> void:
	if _local and is_instance_valid(jugador) and not jugador.ko:
		# al salir el jugador puede estar ya fuera del árbol: su position es la global (cuelga de esta escena en el origen)
		var punto: Vector3 = jugador.global_position if jugador.is_inside_tree() else jugador.position
		Red.guardar_personaje_local(jugador.get_meta("regreso_caverna",punto))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED \
			or what == NOTIFICATION_WM_GO_BACK_REQUEST:
		_guardar_local()


func _exit_tree() -> void:
	_guardar_local()


## Indicador de estación del HUD (juego3d/ambiente/calendario_estaciones.gd).
func _mostrar_estacion(_actual: String, _siguiente: String) -> void:
	pass                                                # ahora lo muestra el reloj del mundo del HUD
