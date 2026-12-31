extends Node
## Los ataques especiales de los monstruos vistos por dos jugadores a la vez: a la izquierda, la pantalla del que está peleando (el que maneja
## al monstruo); a la derecha, la de otro jugador que está al lado. Entre los dos hay un servidor de mentira que pasa los mensajes como
## servidor/modulos/fauna_astra.lua, con la demora de una conexión de verdad. Abrir pruebas/ataques_a_la_vista.tscn y darle F6:
##   Tab  otro monstruo    1 a 9 (y Mayús + 1 a 9)  sus ataques especiales    P  que pelee por su cuenta
##   G  le pega el de la derecha (pasa a perseguirlo a él)    H  le pega el de la izquierda    WASD  camina el de la izquierda
## Video: --write-movie salida.avi con PELICULA="buho:3.0:tres+eclipse,mapache:1.3:rueda" (monstruo:distancia:ataques; "todos" = le pegan los dos)
## PUNTO=2317:478 lo hace pasar en ese lugar del mapa de verdad (RUMBO = para dónde mira el monstruo, en grados; HORA = 0..1, 0.25 mediodía).
##
## Sin mirar (PRUEBA=1): cada ataque especial de cada monstruo tiene que empezar en los dos, en el mismo lugar, contra el mismo jugador y con
## los mismos efectos; al que mira no le hace nada aunque esté parado en la marca; si lo cortan, se corta en los dos.
## SOLO=buho,leon_alba prueba esos nada más.

const Base := preload("res://pruebas/raton_ladron.gd")
const Actor := preload("res://juego3d/jugador/jugador3d.tscn")
const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const Remoto := preload("res://juego3d/red/jugador_remoto.gd")
const VIAJE := 0.06                   # segundos de un mensaje hasta el servidor, y otro tanto de vuelta
const PASO := 0.1                     # el servidor atiende diez veces por segundo

## Todos los que tienen ataques especiales: [cuáles, a qué distancia se para el jugador]
const TODOS := {
	"raton_ladron": [["trampa", "bomba"], 1.2],
	"cabra_montes": [["garfio", "salto"], 1.8],
	"buho": [["luna", "tres", "murcielagos", "mordisco", "paginas", "picada", "eclipse", "esfuma", "furia", "despega", "rasante", "lanza", "plumas", "rayo", "bombazo", "estrellas", "aterriza"], 3.0],
	"oso_nieves": [["palmadas", "embestida", "panzazo", "engana", "llave", "losa", "roca", "montanazo", "puas", "avalancha", "sal", "aplauso", "ventisca", "abanico", "aurora", "osa", "rabieta"], 1.6],
	"cocodrilo": [["mordida", "coletazo", "tunda", "sapazo", "giro", "panzazo", "ira", "fauces", "luciernagas", "burbuja", "marea", "sapos", "corona"], 2.6],
	"murcielago": [["estocadas", "ole", "taladro", "abrazo", "ataudazo", "caja", "finge", "rasante", "bandada", "sombra", "brindis", "serenata", "lampara", "lagrimas", "luna", "tocata", "rabieta"], 1.6],
	"escorpion": [["pinzazos", "aguijonazos", "agarra", "chancla", "estampida", "coletazo", "lanzame", "abajo", "lluvia", "cuna", "brillo", "ovillo", "cruz", "adentro", "colas", "tres", "rabieta"], 1.7],
	"escorpion_desierto": [["balacera", "culatazo", "lazo", "baila", "rodeo", "moneda", "voltereta", "dinamita", "duelo", "espejismos", "manos", "espuelas", "remolino", "aji", "reloj", "septimo", "rabieta"], 1.75],
	"dragon_esmeralda": [["zarpazo", "dentellada", "coletazo", "derrumbe", "aletazo", "embestida", "picada", "garra", "aliento", "raices", "lluvia", "prisma", "muralla", "estrella", "reflejo", "corazon", "furia"], 4.6],
	"cangrejo": [["combo", "pendulo", "contra", "cubre", "aparta", "arpon", "perla", "fuego"], 1.4],
	"cangrejo_gigante": [["pulgada", "combo", "aparta", "arpon", "perla", "serio", "fuego", "pendulo", "arpon", "cubre", "contra"], 2.2],
	"ardilla_bellotera": [["resorterazo", "rafaga", "coletazo", "rueda", "lluvia", "aleta", "voltereta", "escudo", "caida"], 1.3],
	"mapache": [["resorterazo", "rueda", "aleta", "lluvia"], 1.3],
	"gaviota": [["grito", "bandada", "picada"], 1.4],
	"pulpo": [["abanico", "cachetadas", "pirueta", "andanada", "look", "falda", "peinazo", "espejazo", "devuelve", "salon", "beso", "hipnosis", "perfume", "autografo", "reflejos", "ovacion", "berrinche"], 2.4],
	"leon_alba": [["rugido", "mordida", "coletazo", "salto", "embestida", "lanzas", "mirada", "caida", "aparta"], 2.6],
	"erizo": [["alfileres", "bola", "erizarse"], 1.2],
	"gallo_bravo": [["escudazo", "doble", "patada", "espolonazo", "jabalina", "volador", "lluvia", "falange", "testudo", "furia", "canto"], 2.4],
	"lobo_alfa": [["zarpazos", "comerte", "colmillos", "piedras", "oveja", "aullido", "furia", "soplare"], 2.8],
	"jabali_bravo": [["hachazo", "riff", "acorde", "puas", "mosh", "colmillazo", "acople", "bombo", "cuerda", "platillazo", "parlante", "salto", "molinete", "grito", "balada", "barro", "derrape", "solo"], 2.4], 
	"aguila_cumbres": [["tres", "media_luna", "trineo", "picada", "digno", "alas", "trenzas", "lanza", "rayo", "runas", "telar", "escudos", "ojo", "huevo", "lluvia", "cabalgata", "furia"], 2.4],
	"sapo": [["triple_corte", "patada_giratoria", "corte_fantasma", "caida", "bumeran", "rueda", "torbellino", "lluvia", "kunai", "emboscada", "clones", "lenguetazo", "niebla", "croac", "sustitucion", "invocacion"], 2.0],
	"lince_salvaje": [["combo", "baja_y_alta", "frontal", "codo", "defensa", "rodillazos", "cadera", "guadana", "llave", "barrida", "rodeado", "tacle", "salto", "furia"], 2.0],
	"halcon_piloto": [["garras", "aletazos", "picoteo", "rafaga", "teledirigida", "picada", "desde_el_sol", "rasante", "tirabuzon", "frenada", "rizo", "agarra", "vendaval", "cabezazo", "tonel", "cortina", "eyeccion", "barrera"], 2.0],
	"bisonte_blindado": [["escudazo", "cabezazo", "embestida", "cornada", "topadora", "barrido", "pisoton", "rompesuelo", "planchazo", "lazo", "abrazo", "bola", "resoplido", "bramido", "trineo", "muro", "devuelve", "estampida"], 2.4],
	"cuervo": [["picotazo", "aletazo", "cartas", "maleficio", "picada", "graznido"], 2.6],
	"salamandra_lava": [["bola", "clavazo", "cinco", "lluvia", "clavas", "luz_roja", "malabar", "salto", "aro", "ula", "trago", "pelotazo", "rebote", "foquitazo", "sombrero", "semaforazo", "aplausos", "gran_final"], 3.0],
	"zorrillo_granadero": [["granadazo", "tufo", "chispazo", "cebolla", "huevo", "aji", "rafaga", "mortero", "mina", "patada", "boleadoras", "calcetin", "culatazo", "coletazo", "salto_cohete", "trinchera", "cola_en_alto", "cinturon"], 4.0],
	"tigre_muay_thai": [["volado", "canillas", "paso", "picada", "novena", "clinch", "codos", "meteoro", "llamaradas", "zarpazo", "siete_punos", "molino", "juramento", "dragon", "cola", "palmas", "octava"], 3.0],
	"pantera_selva": [["uno_dos", "canillazo", "teep", "rodillazo", "codo", "clinch", "barrida", "contragolpe", "rayo_alto", "rayo_bajo", "gancho", "ocho_armas", "cien_patadas", "paso_rayo", "wai_khru", "dragon", "por_fin"], 3.0],
	"rata_granero": [["horcazo", "mordisco", "barrido", "ratonerazo", "peste", "llamada", "granos", "tres", "embestida", "caida", "remolino", "lanzamiento"], 2.4],
	"pulga_gigante": [["manazo", "patadas", "resortera", "plancha", "avion", "cuenta", "capazo", "cinturonazo", "pica_pica", "ronchas", "roncha_mayor", "destello", "ola", "esquinas", "invasion", "siglo", "relevo"], 2.4],
	"caracol_barro": [["farolazo", "bigotazo", "portazo", "cuello", "concha", "templazo", "campanazo", "coletazo", "baba", "shhh", "fatuos", "burbujas", "gotas", "espiral", "meditacion", "hora", "silencio"], 2.4],
	"armadillo_acorazado": [["lanzazo", "escudazo", "colazo", "justa", "rodada", "topo", "catapulta", "molinete", "guantazo", "titulos", "lenguazo", "colonia", "lanzas", "estandarte", "muralla", "caballo", "montura"], 2.4],
	"heraldo_cabrio": [["sentencia", "sello", "fuego", "liturgia"], 2.4],
	"hiena_punk": [["candadazo", "vaiven", "rompehuesos", "pintura", "firma", "raya", "paseo", "tobillo", "palanca", "patineta", "derrape", "hoyo", "carcajada", "bombardeo", "remolino", "globo", "pogo", "obra"], 2.4],
	"hiena_carronera": [["tajo", "marcha", "reves", "cabezazo", "desentierro", "aplaston", "bocado", "herrumbre", "red", "tambor", "cuerno", "estandarte", "aliento", "estofado", "soldado", "ariete", "mil_voces", "horda"], 3.2], "cangrejo_ermitano": [["caparazon"], 2.5],
	"cristaracnido": [["salto", "tiro"], 4.5], "golem_glaciar": [["embestida", "tiro"], 4.0], "vigia_sin_rostro": [["aullido", "tiro"], 4.0],
	"ojo_abismo": [["aullido", "tiro"], 4.0], "golem_abismal": [["embestida", "tiro"], 4.0], "engendro_velo": [["salto", "tiro"], 4.5],
	"carambalo": [["tiro"], 4.0], "espectro_helado": [["tiro"], 4.0], "errante_glacial": [["tiro"], 4.0],
	"doliente": [["tiro"], 4.0], "acechador_umbral": [["tiro"], 4.0],
}
const LEJOS := ["arpon", "perla", "resorterazo", "rafaga", "rueda", "salto", "embestida", "lanzas", "mirada", "caida", "jabalina", "volador", "alfileres", "bola"]      # estos, desde más lejos


## Un juego: su mundo, su cámara, su jugador, el otro jugador visto por la red y su copia del monstruo.
class Juego extends SubViewport:
	var n := 0
	var arena: Node3D = null
	var fijos := []                   # lo que es del lugar y no se borra al cambiar de monstruo
	var cam := Base.Camara.new()
	var capa := Control.new()
	var yo: CharacterBody3D = null
	var otro: Node3D = null
	var m: Node3D = null
	var efectos := {}                 # clase de lo que apareció en el mundo -> cuántos
	var marcas := []                  # dónde aparecieron
	var cuenta := false

	var foco := Vector3.ZERO          # adónde mira la cámara cuando se está mirando

	func _init(k: int, lugar: Node3D) -> void:
		n = k
		arena = lugar
		own_world_3d = true
		render_target_update_mode = SubViewport.UPDATE_ALWAYS
		handle_input_locally = false
		add_child(arena)
		cam.fov = 50
		add_child(cam)
		capa.set_anchors_preset(Control.PRESET_FULL_RECT)
		capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(capa)
		arena.child_entered_tree.connect(func(q: Node) -> void:
			if cuenta and q is Node3D and not (q is CharacterBody3D):
				var c := q.get_class() if not (q is MeshInstance3D and q.top_level) else "Marca"
				efectos[c] = int(efectos.get(c, 0)) + 1
				_anotar.call_deferred(q))

	func _anotar(q: Node3D) -> void:
		if is_instance_valid(q) and q.is_inside_tree():
			marcas.append(q.global_position)


## Hace de servidor: quién maneja al monstruo, qué avisos pasan y a quién (las mismas reglas que fauna_astra.lua).
class Servidor extends RefCounted:
	var t := 0.0
	var tick := 0
	var dueno := 0
	var gen := 7
	var hp := 1000.0
	var lugar := Vector3.ZERO
	var acto := -1.0
	var antes := -1                    # a quién se lo acaba de sacar un golpe de otro, y cuándo
	var cambio := -99.0
	var va := []                       # [cuándo llega, datos]
	var vuelve := []                   # [cuándo llega, a quién, datos]
	var pos := [{}, {}]
	var pasados := []                  # los avisos que pasó

	func manda(quien: int, d: Dictionary) -> void:
		d.de = quien
		va.append([t + VIAJE, d])

	func avanza(delta: float) -> void:
		t += delta
		while t >= (tick + 1) * PASO:
			tick += 1
			_atender()

	func _a(quien: int, d: Dictionary) -> void:
		vuelve.append([tick * PASO + VIAJE, quien, d])

	func _atender() -> void:
		var ahora := tick * PASO
		while not va.is_empty() and float(va[0][0]) <= ahora:
			var d: Dictionary = va.pop_front()[1]
			match str(d.que):
				"pos":
					pos[d.de] = d
				"zona":
					if d.de == dueno:
						lugar = d.p
				"golpe":
					hp = maxf(0.0, hp - float(d.dano))
					if ahora >= acto and dueno != d.de:
						antes = dueno
						cambio = ahora
						dueno = d.de
				"acto":
					if d.corta:
						dueno = d.de
						antes = -1
					elif d.de != dueno:
						if ahora < acto or d.de != antes or ahora - cambio > 0.61:
							continue
						antes = dueno
						cambio = ahora
						dueno = d.de
					if d.a == "":
						acto = -1.0
					elif not str(d.a).begins_with("+"):
						acto = ahora + minf(8.0, d.s)
					pasados.append(d.a)
					_a(1 - int(d.de), {"que": "acto", "gen": gen, "a": d.a, "x": d.p.x, "z": d.p.z, "p": d.puntos})
		for k in 2:
			_a(k, {"que": "estado", "d": pos[1 - k]})
			if tick % 2 == 0:
				_a(k, {"que": "fauna", "gen": gen, "hp": hp, "x": lugar.x, "z": lugar.z, "local_ai": dueno == k, "espera": 0.0})

	func llegan(quien: int) -> Array:
		var r := []
		var quedan := []
		for v in vuelve:
			if int(v[1]) == quien and float(v[0]) <= t:
				r.append(v[2])
			else:
				quedan.append(v)
		vuelve = quedan
		return r


var juegos: Array[Juego] = []
var serv := Servidor.new()
var fichas := {}
var cual := "buho"
var fallos := 0
var fila := HBoxContainer.new()
var centro := Vector3.ZERO             # donde aparece el monstruo, y para dónde mira
var rumbo := 0.0
var letrero: Label = null             # abajo: el monstruo y lo que está haciendo (solo si se está mirando)
var _solo := OS.get_environment("PELICULA") == ""      # pelea por su cuenta
var _env := 0.0


func _ready() -> void:
	seed(int(OS.get_environment("SEMILLA")) if OS.get_environment("SEMILLA") != "" else 11)
	for f in JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/monstruos.json")).monstruos:
		fichas[f.id] = f
	add_child(fila)
	fila.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for k in 2:
		var j := Juego.new(k, Base.Claro.new() if OS.get_environment("PUNTO") == "" else load("res://juego3d/mundo/mundo_zonas.gd").new())
		var marco := SubViewportContainer.new()
		marco.stretch = true
		marco.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		marco.add_child(j)
		fila.add_child(marco)
		juegos.append(j)
		j.yo = Actor.instantiate()
		j.arena.add_child(j.yo)
		j.yo.poner_raza("gato_maine_coon" if k == 0 else "gato_siames")
		j.yo.camara = j.cam
		j.yo.vida = 100000000.0
		j.yo.mundo = j.arena
		if OS.get_environment("PUNTO") == "":
			_suelo(j.arena)
		else:
			_mapa(j.arena)
		j.fijos = j.arena.get_children()
		var e := Base.EstadosReloj.new()
		e.name = "Estados"
		e.objetivo = j.yo
		j.yo.add_child(e)
	for k in 2:
		var r := Remoto.new()
		juegos[k].arena.add_child(r)
		r.iniciar({"id": "j%d" % (1 - k), "nombre": "El otro jugador" if k == 0 else "El que pelea", "bando": "gatos", "raza": "gato_siames" if k == 0 else "gato_maine_coon", "x": 0, "y": 0, "z": 6, "vida": 100, "vm": 100}, "gatos", juegos[k].capa)
		juegos[k].otro = r
	if OS.get_environment("PRUEBA") != "":
		await _comprobar()
		return
	_pantalla()
	if OS.get_environment("PELICULA") != "":
		await _pelicula(OS.get_environment("PELICULA"))
		get_tree().quit()
		return
	_elegir(cual)


func _suelo(arena: Node3D) -> void:
	var cuerpo := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	var caja := BoxShape3D.new()
	caja.size = Vector3(90, 1, 90)
	forma.shape = caja
	cuerpo.add_child(forma)
	cuerpo.position.y = -0.5
	arena.add_child(cuerpo)


## El mapa de verdad alrededor de PUNTO.
func _mapa(mundo: Node3D) -> void:
	var q := OS.get_environment("PUNTO").split(":")
	centro = Vector3(float(q[0]) + 0.5, 0, float(q[1]) + 0.5)
	rumbo = deg_to_rad(float(OS.get_environment("RUMBO")))
	mundo.preparar(mundo.celda_de(centro))
	while not mundo._pendientes.is_empty():
		mundo._armar_trozo(mundo._pendientes.pop_front())
	mundo.set_process(false)
	centro.y = mundo.superficie(mundo.celda_de(centro))


## p, medido desde el monstruo mirando hacia +Z, en el mapa.
func _en(p: Vector3) -> Vector3:
	var g := centro + p.rotated(Vector3.UP, rumbo)
	g.y = juegos[0].arena.superficie(juegos[0].arena.celda_de(g))
	return g


## Un monstruo recién aparecido en los dos juegos, manejado por el primero. El jugador del primero queda a `d` bloques y el del segundo, a su lado.
func _nuevo(id: String, d: float, quieto := true) -> void:
	serv = Servidor.new()
	serv.lugar = centro
	var ficha: Dictionary = fichas[id].duplicate()
	ficha.agresivo = false
	serv.hp = float(ficha.vida)
	for j in juegos:
		if is_instance_valid(j.m):
			j.m.free()
		for q in j.arena.get_children():
			if not (q in j.fijos or q is CharacterBody3D or q == j.otro):
				q.free()
		j.efectos.clear()
		j.marcas.clear()
		_poner(j, ficha)
		j.yo.vida = 100000000.0
		j.yo.entrada = Vector2.ZERO
		for t in j.yo.get_node("Estados").activos.keys():
			j.yo.get_node("Estados").activos[t]["hasta"] = -1.0
	_parar(d)
	if quieto:
		_calmar()


## La copia del monstruo que tiene ese juego, recién aparecida.
func _poner(j: Juego, ficha: Dictionary) -> void:
	var m: Node3D = Monstruo.new()
	m.mundo = j.arena
	m.jugador = j.yo
	m.capa = j.capa
	m.indice_red = 0
	m.al_acto = _avisa.bind(j.n)
	j.arena.add_child(m)
	m.preparar(ficha, centro)
	var e := Base.EstadosReloj.new()
	e.name = "Estados"
	e.objetivo = m
	m.add_child(e)
	m._espera = 9999.0
	m._angulo = rumbo
	m._modelo.rotation.y = rumbo
	m.aplicar_red({"gen": serv.gen, "hp": serv.hp, "x": serv.lugar.x, "z": serv.lugar.z, "local_ai": serv.dueno == j.n})
	j.m = m


func _parar(d: float) -> void:
	juegos[0].yo.colocar(_en(Vector3(0, 0, d)))
	juegos[1].yo.colocar(_en(Vector3(0.45, 0, d + 0.25)))
	for j in juegos:
		var p: Vector3 = juegos[1 - j.n].yo.global_position
		serv.pos[1 - j.n] = {"p": p}
		j.otro._destino = p
		j.otro.global_position = p
		_mirar(j)


func _mirar(j: Juego) -> void:
	j.cam.position = Vector3(-5.5, 4.5, -5.0)
	j.cam.look_at(Vector3(0, 0.8, 2.0))


func _avisa(acto: String, dura: float, puntos: Array, corta: bool, k: int) -> void:
	serv.manda(k, {"que": "acto", "a": acto, "s": dura, "p": juegos[k].m.global_position, "puntos": JSON.parse_string(JSON.stringify(puntos)), "corta": corta})


## Que no elija nada por su cuenta: los ataques los larga la prueba.
func _calmar() -> void:
	for j in juegos:
		var m := j.m
		if not is_instance_valid(m):
			continue
		m._enfriamiento = 9999.0
		if m._kit != null:
			for v in ["_pausa", "_vuela_en", "_trampa", "_truco", "_respira_aire", "_prox_contra", "_prox_cubre", "_descanso", "_prox_clase", "_respira"]:
				if m._kit.get(v) != null:
					m._kit.set(v, 9999.0)
		elif m._especial != null and m._especial._fase == "":
			m._especial._enfriamiento = 9999.0
		if m._tiro != null and not m._tiro.ocupado():
			m._tiro._enfriar = 9999.0


## Qué ataque está haciendo ("" = ninguno).
func _haciendo(m: Node3D) -> String:
	if not is_instance_valid(m):
		return ""
	if m._tiro != null and m._tiro.ocupado():
		return "tiro"
	if m._kit != null:
		return str(m._kit.get("_ataque")) if m._kit.get("_ataque") != null else (str(m._kit._nombre) if m._kit._que == m._kit.ACCION else "")
	return m._especial.tipo if m._especial != null and m._especial._fase != "" else ""


func _empezar(m: Node3D, a: String) -> bool:
	var dist: float = m._plano(juegos[0].yo.global_position - m.global_position).length()
	if a == "tiro":
		m._tiro._enfriar = 0.0
		return m._tiro.intentar(dist)
	if m._kit == null:
		m._especial._enfriamiento = 0.0
		m.vida = m.vida_max * 0.5
		return m._especial.intentar(dist)
	if m._kit.has_method("_empezar"):
		if m._kit.get("ataques") == null or m._kit.ataques.has(a):
			return m._kit._empezar(a)
	return m._kit._hacer(a, 0.12)


func _process(delta: float) -> void:
	Base.EstadosReloj.reloj += delta
	_env += delta
	if _env >= PASO:
		_env -= PASO
		for j in juegos:
			serv.manda(j.n, {"que": "pos", "p": j.yo.global_position, "todo": _como_esta(j.yo) if letrero != null else {}})
			if is_instance_valid(j.m) and not j.m.replica:
				serv.manda(j.n, {"que": "zona", "p": j.m.global_position})
	serv.avanza(delta)
	if letrero != null:
		_mirar_pelea(delta)
	for j in juegos:
		for d in serv.llegan(j.n):
			match str(d.que):
				"estado":
					if letrero != null and d.d.has("todo"):
						j.otro.actualizar(d.d.todo)
					elif d.d.has("p"):
						j.otro._destino = d.d.p
				"fauna":
					if is_instance_valid(j.m):
						j.m.aplicar_red(d)
				"acto":
					if is_instance_valid(j.m):
						j.m.acto_red(d, j.otro)


# ------------------------------------------------------------------ para mirar

const SE_LLAMA := {
	"dentellada": "Dentellada", "derrumbe": "Derrumbe", "garra": "Bajo la garra", "raices": "Raíces de esmeralda", "prisma": "Prisma", "muralla": "Muralla", "estrella": "Estrella de seis rayos", "reflejo": "Reflejo", "corazon": "Corazón de la montaña",
	"trampa": "Trampa", "bomba": "Bomba de humo", "aparece": "Aparece por la espalda", "luna": "Luna", "tres": "Tres lunas", "murcielagos": "Murciélagos",
	"mordisco": "Mordisco del grimorio", "paginas": "Páginas", "picada": "Picada", "eclipse": "Eclipse", "esfuma": "Se esfuma", "furia": "Se enfurece",
	"despega": "Se sube a su pluma", "rasante": "Vuelo rasante", "lanza": "Lanza", "plumas": "Lluvia de plumas", "rayo": "Rayo de luna", "bombazo": "El grimorio se lo traga",
	"estrellas": "Lluvia de estrellas", "aterriza": "Aterriza", "derribado": "Derribado", "combo": "Combo", "pendulo": "Péndulo", "contra": "Contragolpe",
	"cubre": "Se cubre", "aparta": "Se aparta", "arpon": "Gancho arpón", "perla": "Perla de marea", "fuego": "Uppercut de fuego", "pulgada": "Golpe de una pulgada",
	"serio": "Se pone serio", "resorterazo": "Resorterazo", "rafaga": "Ráfaga", "coletazo": "Coletazo", "rueda": "Rueda", "lluvia": "Lluvia de bellotas",
	"aleta": "Aleta", "voltereta": "Voltereta", "escudo": "Escudo", "rugido": "Rugido", "mordida": "Mordida", "salto": "Salto", "embestida": "Embestida",
	"lanzas": "Lanzas del alba", "mirada": "Mirada fulminante", "caida": "Caída del sol", "aullido": "Aullido", "picado": "Picada", "risa": "Risa",
	"rodar": "Rodada", "caparazon": "Caparazón", "acecho": "Acecho", "caramb": "Carámbanos", "tela": "Telaraña", "llama": "Llama de almas",
	"pena": "Pena", "fila": "Púas de hielo", "penasco": "Peñasco", "vacio": "Orbe de vacío", "rayo_sangre": "Rayo de sangre", "sello": "Sello", "garras": "Garras",
	"manos": "Manos del abismo", "zarpazos": "Zarpazos", "comerte": "¡Para comerte mejor!", "colmillos": "Colmillos de hielo", "piedras": "Escupe las piedras",
	"oveja": "Disfraz de oveja", "soplare": "¡Soplaré y soplaré!",
	"media_luna": "Media luna", "digno": "¿Digno?", "trenzas": "Látigo de trenzas", "runas": "Runas de trueno", "telar": "El telar", "escudos": "Muro de escudos", "ojo": "Ojo de águila", "cabalgata": "La cabalgata",
	"escudazo": "Escudazo", "doble": "Doble estocada", "patada": "¡Este es mi corral!", "espolonazo": "Espolonazo", "jabalina": "Jabalina", "volador": "Escudo volador",
	"alfileres": "Alfileres", "bola": "Bola de púas", "erizarse": "Se eriza", "falange": "La falange", "testudo": "La tortuga", "canto": "El canto del alba",
	"tunda": "Tunda", "sapazo": "Golf con el sapo", "giro": "Giro de la muerte", "panzazo": "Panzazo", "ira": "Rabieta real", "fauces": "Fauces de barro",
	"luciernagas": "Luciérnagas", "burbuja": "Burbuja", "marea": "Ola de barro", "sapos": "Lluvia de sapos", "corona": "Corona gigante",
	"pinzazos": "Pinzazos", "aguijonazos": "Aguijonazos", "chancla": "La chancla", "estampida": "Estampida de pantuflas", "lanzame": "¡Lánzame, mamá!", "abajo": "Por abajo", "cuna": "Canción de cuna",
	"brillo": "Brillo de luna", "ovillo": "Ovillo gigante", "cruz": "Punto cruz", "adentro": "¡Todos adentro!", "colas": "Siete colas", "agarra": "¡A picar!",
	"balacera": "Tiro rápido", "culatazo": "Culatazo", "lazo": "El lazo", "baila": "¡Baila!", "rodeo": "Rodeo en Rulo", "moneda": "La moneda", "dinamita": "Dinamita",
	"duelo": "Duelo al mediodía", "espejismos": "Espejismos", "espuelas": "Espuelas de sol", "remolino": "Remolino", "aji": "Ají", "reloj": "Se para el reloj", "septimo": "El séptimo tiro", "rabieta": "Rabieta",
}


const ROPA := {"arma": "superior", "armadura": "superior", "pantalones": "superior", "zapatos": "superior"}


## Luz, pasto y carteles.
func _pantalla() -> void:
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	if OS.get_environment("PELICULA") == "":
		juegos[1].yo.camara = null                          # las teclas mueven solo al de la izquierda
	var capa := CanvasLayer.new()
	add_child(capa)
	for j in juegos:
		_vestir(j)
		j.yo.poner_equipo(ROPA)
		var l := _cartel(24)
		l.text = "La pantalla del que está peleando" if j.n == 0 else "La pantalla de otro jugador"
		l.anchor_left = 0.5 * j.n
		l.anchor_right = 0.5 * j.n + 0.5
		l.offset_top = 14
		capa.add_child(l)
	letrero = _cartel(30)
	letrero.anchor_right = 1.0
	letrero.anchor_top = 1.0
	letrero.anchor_bottom = 1.0
	letrero.offset_top = -58
	capa.add_child(letrero)


func _cartel(tam: int) -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_constant_override("outline_size", 9)
	l.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.1))
	return l


## El sol y el ambiente de la escena principal del juego, y un pasto en cuadros.
func _vestir(j: Juego) -> void:
	var estado := (load("res://juego3d/escenas/principal3d.tscn") as PackedScene).get_state()
	var luz := {}
	for i in estado.get_node_count():
		var cual_: String = estado.get_node_name(i)
		if cual_ in ["Sol", "Ambiente"]:
			luz[cual_] = DirectionalLight3D.new() if cual_ == "Sol" else WorldEnvironment.new()
			for k in estado.get_node_property_count(i):
				luz[cual_].set(estado.get_node_property_name(i, k), estado.get_node_property_value(i, k))
			j.add_child(luz[cual_])
	luz.Ambiente.environment = luz.Ambiente.environment.duplicate(true)
	var ciclo: Node = load("res://juego3d/ambiente/ciclo_dia_noche.gd").new()
	ciclo.sol = luz.Sol
	ciclo.ambiente = luz.Ambiente
	j.add_child(ciclo)
	ciclo.set_process(false)
	ciclo._fase_fija = float(OS.get_environment("HORA")) if OS.get_environment("HORA") != "" else 0.22
	ciclo.region("", "", "")
	for i in 30:
		ciclo._actualizar()
	if centro != Vector3.ZERO:
		j.cam.far = 400.0
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var azar := RandomNumberGenerator.new()
	azar.seed = 3
	for x in range(-32, 32):
		for z in range(-32, 32):
			st.set_color(Color(0.40, 0.58, 0.24).lerp(Color(0.33, 0.50, 0.20), azar.randf()))
			st.set_normal(Vector3.UP)
			for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				st.add_vertex(Vector3(x + q[0], 0, z + q[1]))
	var piso := MeshInstance3D.new()
	piso.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 1.0
	piso.material_override = mat
	j.arena.add_child(piso)
	j.fijos.append(piso)


## El que pelea queda delante; el otro, a un costado (desde ahí mira).
func _elegir(id: String, d := 0.0) -> void:
	cual = id
	d = float(TODOS[id][1]) if d <= 0.0 else d
	_nuevo(id, d, false)
	juegos[1].yo.colocar(_en(Vector3(-1.0, 0, 0.35).normalized() * maxf(d, 3.0)))
	for j in juegos:
		var q: Vector3 = juegos[1 - j.n].yo.global_position
		serv.pos[1 - j.n] = {"p": q}
		j.otro._destino = q
		j.otro.global_position = q
		j.yo._angulo = atan2(centro.x - j.yo.global_position.x, centro.z - j.yo.global_position.z)
		j.foco = Vector3.ZERO
	if _solo:
		juegos[0].m._empezar_caza()


## Lo que cada juego le cuenta a los demás de su jugador.
func _como_esta(y: Node3D) -> Dictionary:
	return {"x": y.global_position.x, "y": y.global_position.y, "z": y.global_position.z, "a": y._angulo, "m": y._moviendo, "g": y.golpes, "gd": y._dur_ataque,
			"gx": y.punto_ataque.x, "gz": y.punto_ataque.z, "vida": 100, "vm": 100, "eq": ROPA}


## Le pega ese jugador: el servidor le pasa el monstruo, si no está en medio de un ataque.
func _le_pega(k: int) -> void:
	var y := juegos[k].yo
	var ajeno := juegos[1 - k].m
	var antes: int = y.golpes
	ajeno.remove_from_group("objetivo_combate")             # los dos juegos comparten los grupos: que no le apunte al del otro
	y.atacar()
	ajeno.add_to_group("objetivo_combate")
	if y.golpes > antes and y._impacto != null:
		serv.manda(k, {"que": "golpe", "dano": maxi(1, y._danio_pendiente)})


## Cada cámara va detrás de su jugador y mira a la pelea.
func _mirar_pelea(delta: float) -> void:
	var m0 := juegos[0].m
	if not is_instance_valid(m0):
		return
	var alto := float(m0.datos.get("alto", 1.0)) * float(m0._escala)
	for j in juegos:
		if not is_instance_valid(j.m):
			continue
		var pelea: Vector3 = juegos[0].yo.global_position if j.n == 0 else j.otro.global_position
		var foco := (j.m.global_position * 0.62 + pelea * 0.38) + Vector3.UP * (0.35 + alto * 0.36)
		j.foco = foco if j.foco == Vector3.ZERO else j.foco.lerp(foco, 1.0 - exp(-3.0 * delta))
		var chico := alto < 1.8                                 # a los chicos los taparía el jugador
		var a := rumbo + deg_to_rad((58.0 if chico else 28.0) if j.n == 0 else -62.0)
		j.cam.global_position = j.foco + Vector3(sin(a), 0.62 if chico else 0.46, cos(a)).normalized() * ((3.6 if chico else 5.4) + alto * 1.05)
		j.cam.look_at(j.foco)
	var h := _haciendo(m0)
	if h == "" and juegos[0].m.replica:
		h = _haciendo(juegos[1].m)
	if h == "tiro":
		h = str(m0._tiro.tipo)
	if m0._estado != "ko":
		letrero.text = str(fichas[cual].nombre) + ("  ·  " + str(SE_LLAMA[h]) if SE_LLAMA.has(h) else "")


func _unhandled_input(ev: InputEvent) -> void:
	if letrero == null or not (ev is InputEventKey) or not ev.pressed or ev.echo:
		return
	match ev.keycode:
		KEY_TAB:
			_elegir(TODOS.keys()[(TODOS.keys().find(cual) + 1) % TODOS.size()])
		KEY_P:
			_solo = not _solo
			_elegir(cual)
		KEY_G, KEY_H:
			_le_pega(1 if ev.keycode == KEY_G else 0)
		_:
			var k: int = ev.keycode - KEY_1 + (9 if ev.shift_pressed else 0)
			if k >= 0 and k < TODOS[cual][0].size():
				_empezar(juegos[serv.dueno].m, TODOS[cual][0][k])


## Camina hacia `va` con su palanca, como lo haría una persona.
func _camina(j: Juego, va: Vector3) -> void:
	va.y = 0.0
	j.yo.entrada = Vector2.ZERO
	if va.length() > 0.25:
		var der := j.cam.global_basis.x
		var aba := j.cam.global_basis.z
		var dir := va.normalized()
		j.yo.entrada = Vector2(dir.dot(Vector3(der.x, 0, der.z).normalized()), dir.dot(Vector3(aba.x, 0, aba.z).normalized())) * clampf(va.length(), 0.3, 1.0)


func _pelicula(guion: String) -> void:
	for parte in guion.split(",", false):
		var q := parte.split(":")
		var d := float(q[1])
		for a in q[2].split("+", true):
			if a == "todos":                                # le pegan los dos y va cambiando de víctima
				_solo = true
				_elegir(q[0], d)
				await _espera(float(q[3]) if q.size() > 3 else 14.0, _entre_dos)
				continue
			if _solo or cual != q[0] or not is_instance_valid(juegos[0].m):
				_solo = false
				_elegir(q[0], d)
				juegos[0].m._estado = "caza"                    # primero lo ve (y se sorprende, si es de esos)
				_calmar()
				await _espera(1.3, func(_t: float) -> void: _calmar())
			juegos[0].m._estado = "caza"
			if a != "" and not _empezar(juegos[0].m, a):
				push_error("no empezó %s" % a)
			var espera := 0.0
			while espera < 0.55:
				await get_tree().process_frame
				_calmar()
				_camina(juegos[0], _en(Vector3(0, 0, d)) - juegos[0].yo.global_position)
				espera = espera + get_process_delta_time() if _haciendo(juegos[0].m) == "" and _haciendo(juegos[1].m) == "" else 0.0
		await _espera(0.4, func(_t: float) -> void: _calmar() if not _solo else null)


## Cada uno lo sigue y le pega.
func _entre_dos(_t: float) -> void:
	for j in juegos:
		if not is_instance_valid(j.m):
			continue
		var va: Vector3 = j.m.global_position - j.yo.global_position
		va.y = 0.0
		var cerca := float(j.m.radio) + 1.0
		_camina(j, va if va.length() > cerca + 0.35 else Vector3.ZERO)
		if va.length() < cerca + 0.6:
			_le_pega(j.n)


# ------------------------------------------------------------------ comprobación

func _ok(cond: bool, que: String) -> void:
	print("  %s  %s" % ["bien " if cond else "FALLA", que])
	if not cond:
		fallos += 1


func _espera(s: float, hacer := Callable()) -> void:
	var t := 0.0
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
		if hacer.is_valid():
			hacer.call(t)


func _comprobar() -> void:
	var solo := OS.get_environment("SOLO").split(",", false)
	for id in TODOS:
		if not solo.is_empty() and id not in solo:
			continue
		print("%s:" % fichas[id].nombre)
		if OS.get_environment("LINEA") != "":
			await _de_a_dos(id, 60.0)
			continue
		_nuevo(id, float(TODOS[id][1]))
		await _espera(0.5)
		for a in TODOS[id][0]:
			await _uno(id, a)
		await _se_corta(id)
		if id == "buho":
			await _llega_tarde()
		await _de_a_dos(id, 60.0)
	print("OK ataques a la vista de todos" if fallos == 0 else "FALLARON %d comprobaciones" % fallos)
	get_tree().quit(1 if fallos > 0 else 0)


## Un ataque: lo larga en el primer juego y mira qué pasa en los dos.
func _uno(id: String, a: String) -> void:
	var j0 := juegos[0]
	var j1 := juegos[1]
	var kit = j0.m._kit
	var d := float(TODOS[id][1])
	if a in LEJOS and kit != null:
		d = 5.0 if id in ["leon_alba", "cangrejo_gigante"] else 4.0
	if kit != null and kit.get("tabla") is Dictionary:       # los de técnicas: cada una desde el medio de lo que alcanza
		d = clampf(lerpf(float(kit.ataques[a]["de"]), float(kit.ataques[a]["hasta"]), 0.5), 1.3, 5.5)
	for j in juegos:                                        # todos a su lugar, sin perder lo que lleva hecho (volando, serio...)
		j.m.global_position = Vector3(0, j.m.global_position.y, 0)
		j.m.destino_red = j.m.global_position
		j.m._alcanza_en = 0.0
		j.m._angulo = 0.0
		j.m._modelo.rotation.y = 0.0
		j.m.vida = j.m.vida_max
	serv.lugar = Vector3.ZERO
	_parar(d)
	_calmar()
	await _espera(0.35, func(_t: float) -> void: _calmar())
	for j in juegos:
		j.efectos.clear()
		j.marcas.clear()
		j.cuenta = true
	var vida := [j0.yo.vida, j1.yo.vida]
	var donde: Vector3 = j1.yo.global_position
	var empezo := _empezar(j0.m, a)
	if not empezo:
		_ok(false, "%-12s no empezó" % a)
		return
	var t := 0.0
	var demora := -1.0
	var fue := [[], []]                                     # lo que hizo cada uno, en orden
	var camino := [[], []]                                  # por dónde fue
	var quieto := 0.0
	var toco := false
	while t < 14.0 and quieto < 0.9:
		var dt := get_process_delta_time()
		for j in juegos:
			var h := _haciendo(j.m)
			if h != "" and (fue[j.n].is_empty() or fue[j.n][-1] != h):
				fue[j.n].append(h)
			var c: Vector3 = j.m.global_position            # donde se lo ve: en algunos ataques el clip lleva el cuerpo más allá de su lugar
			if kit != null and kit.has_method("_corrido") and kit.ocupado():
				c += j.m._kit._corrido()
			camino[j.n].append([t, c])
		if demora < 0.0 and not fue[1].is_empty():
			demora = t
		quieto = quieto + dt if _haciendo(j0.m) == "" and _haciendo(j1.m) == "" else 0.0
		toco = toco or not j1.yo.get_node("Estados").activos.is_empty() or Base.Estados.si_hay(j1.otro) != null
		if a == "ole" and t < 0.5 and t + dt >= 0.5:         # este espera que le peguen
			j0.m.recibir_golpe(50)
		if t > 0.3:
			_calmar()
		await get_tree().process_frame
		t += dt
	for j in juegos:
		j.cuenta = false
	var aparte := 0.0                                       # lo más que se separaron, descontando la demora
	for c in camino[0]:
		var cerca := INF
		for q in camino[1]:                                 # (un aviso puede tardar hasta un paso del servidor más que otro)
			if absf(float(q[0]) - float(c[0]) - demora) < 0.13:
				cerca = minf(cerca, Vector2(q[1].x - c[1].x, q[1].z - c[1].z).length())
		if cerca != INF:
			aparte = maxf(aparte, cerca)
	var final: float = Vector2(j0.m.global_position.x - j1.m.global_position.x, j0.m.global_position.z - j1.m.global_position.z).length()
	var n := [0, 0]
	for j in juegos:
		for c in j.efectos:
			n[j.n] += int(j.efectos[c])
	var lejos := 0.0                                        # qué tan lejos cayó cada cosa de su par en el otro juego
	for p in j0.marcas:
		var mejor := INF
		for q in j1.marcas:
			mejor = minf(mejor, p.distance_to(q))
		lejos = maxf(lejos, mejor)
	var perdio: float = (vida[0] - j0.yo.vida) / float(fichas[id].ataque)
	var bien: bool = fue[0] == fue[1] and demora > 0.0 and demora < 0.32 and aparte < 1.3 and final < 0.35 and n[1] >= int(n[0] * 0.75) and n[1] <= int(n[0] * 1.3) + 2 and lejos < 1.5
	var intacto: bool = j1.yo.vida == vida[1] and j1.yo.global_position.distance_to(donde) < 0.05 and not toco
	_ok(bien and intacto, "%-12s se ve %.2f s después%s · se separan %.2f y quedan a %.2f · efectos %d y %d (el más corrido, a %.2f) · al atacado le quita %.1f, al que mira %s" % [
			a, demora, "" if fue[0] == fue[1] else " PERO hizo %s y se vio %s" % [str(fue[0]), str(fue[1])], aparte, final, n[0], n[1], lejos, perdio, "nada" if intacto else "LO TOCA"])


## Lo congelan en pleno ataque: primero el que lo maneja, después el otro (que desde ahí pasa a manejarlo). Se corta en los dos juegos.
func _se_corta(id: String) -> void:
	var kit = juegos[0].m._kit
	if kit == null:                                         # a los minijefes animales y a los de hielo y sombra no se les corta (tampoco solos)
		return
	var a: String = {"dragon_esmeralda": "corazon", "tigre_muay_thai": "dragon", "pantera_selva": "dragon", "buho": "eclipse", "leon_alba": "caida", "raton_ladron": "trampa", "cangrejo": "arpon", "cangrejo_gigante": "arpon", "lobo_alfa": "soplare", "gallo_bravo": "canto", "erizo": "bola", "oso_nieves": "osa", "gaviota": "bandada", "pulpo": "ovacion", "cocodrilo": "fauces", "cabra_montes": "garfio", "murcielago": "tocata", "lince_salvaje": "furia", "halcon_piloto": "barrera", "bisonte_blindado": "muro", "hiena_punk": "obra", "jabali_bravo": "solo", "hiena_carronera": "horda", "zorrillo_granadero": "mortero", "salamandra_lava": "gran_final", "cuervo": "maleficio", "escorpion": "tres", "escorpion_desierto": "septimo", "rata_granero": "caida", "pulga_gigante": "ronchas", "caracol_barro": "gotas", "armadillo_acorazado": "caballo", "heraldo_cabrio": "liturgia"}.get(id, "lluvia")
	for k in 2:
		_nuevo(id, 3.0)
		await _espera(0.5, func(_t: float) -> void: _calmar())
		_empezar(juegos[0].m, a)
		await _espera(0.7)
		var iban := [_haciendo(juegos[0].m), _haciendo(juegos[1].m)]
		juegos[k].m.get_node("Estados").aplicar("congelado", 1.0)
		await _espera(0.6)
		var van := [_haciendo(juegos[0].m), _haciendo(juegos[1].m)]
		_ok(iban == [a, a] and van == ["", ""] and serv.dueno == k and juegos[0].m.replica == (k == 1) and juegos[1].m.replica == (k == 0),
				"%s en pleno ataque: iba por %s y quedó en %s; lo maneja el %s" % ["lo congela el atacado" if k == 0 else "lo congela el otro", str(iban), str(van), "atacado" if serv.dueno == 0 else "otro"])


## El Búho hechicero: el otro jugador llega cuando ya está volando; el que lo manejaba se va en pleno vuelo; lo derrotan en el aire.
func _llega_tarde() -> void:
	_nuevo("buho", 3.0)
	await _espera(0.4, func(_t: float) -> void: _calmar())
	var m0 := juegos[0].m
	m0._estado = "caza"
	_empezar(m0, "despega")
	await _espera(2.4, func(_t: float) -> void: _calmar())
	juegos[1].m.free()
	_poner(juegos[1], fichas.buho)
	await _espera(0.5, func(_t: float) -> void: _calmar())
	var m1 := juegos[1].m
	var antes: bool = m1._kit._volando
	_empezar(m0, "plumas")
	await _espera(1.6, func(_t: float) -> void: _calmar())
	_ok(m0._kit._volando and not antes and m1._kit._volando and m1._kit._nombre == "plumas" and absf(m1.global_position.y - m0.global_position.y) < 0.1,
			"el que llega cuando ya vuela lo ve volar desde el primer ataque (a %.1f bloques del piso, allá a %.1f)" % [m1.global_position.y, m0.global_position.y])
	await _espera(1.4, func(_t: float) -> void: _calmar())
	m1.recibir_golpe(5)                                     # el segundo le pega por primera vez: pasa a perseguirlo a él
	serv.manda(1, {"que": "golpe", "dano": 5})
	var clip := {}
	await _espera(0.5, func(_t: float) -> void:
		clip[m1._kit._clip] = true
		_calmar())
	var sigue: bool = not m1.replica and m1._kit._volando and m1.victima() == juegos[1].yo and not clip.has("Sorpresa")
	m1._kit._respira_aire = 0.0
	m1._kit._quedan = 2
	await _espera(0.5)
	_ok(sigue and m1._kit._volando and m1._kit._nombre in ["rasante", "lanza", "plumas", "rayo", "bombazo"] and m0.replica and _haciendo(m0) == _haciendo(m1),
			"le pega el otro en pleno vuelo: sigue en el aire y lo ataca a él (%s)" % m1._kit._nombre)
	serv.hp = 0.0
	var clips := [[], []]
	await _espera(3.2, func(_t: float) -> void:
		for j in juegos:
			if is_instance_valid(j.m) and (clips[j.n].is_empty() or clips[j.n][-1] != j.m._kit._clip):
				clips[j.n].append(j.m._kit._clip))
	_ok(clips[0].slice(-2) == ["Derribado", "Muerte"] and clips[1].slice(-2) == ["Derribado", "Muerte"], "lo derrotan en el aire: en los dos cae de su pluma y muere (%s · %s)" % [str(clips[0]), str(clips[1])])
	_nuevo("buho", 3.0)
	await _espera(0.4, func(_t: float) -> void: _calmar())
	juegos[0].m._estado = "caza"
	_empezar(juegos[0].m, "despega")
	await _espera(2.6, func(_t: float) -> void: _calmar())
	var volaba: bool = juegos[1].m._kit._volando
	serv.dueno = 1                                          # el que peleaba se desconectó, y el otro nunca lo tocó
	await _espera(3.0, func(_t: float) -> void: _calmar())
	_ok(volaba and not juegos[1].m.replica and not juegos[1].m._kit._volando and juegos[1].m._kit._alza <= 0.0, "se va el que peleaba y el otro nunca le pegó: aterriza y lo deja tranquilo")


## Los dos le pegan a la vez, como en grupo: el monstruo va cambiando de víctima, pero cada ataque especial se ve entero en los dos juegos.
func _de_a_dos(id: String, segundos: float) -> void:
	_nuevo(id, 2.0, false)
	for j in juegos:
		j.m._espera = 0.0
	var lugares := [Vector3(0, 0, 2.2), Vector3(-1.9, 0, -1.1)]
	if fichas[id].has("distancia") or juegos[0].m._kit == null:
		lugares = [Vector3(0, 0, 4.4), Vector3(-3.6, 0, -2.4)]
	var pega := [0.4, 0.9]
	var distinto := 0.0
	var peor := 0.0
	var visto := {}
	var antes := ["", ""]
	var cambios := 0
	var de := 0
	var t := 0.0
	while t < segundos:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		for j in juegos:
			j.yo.vida = 100000000.0
			if j.yo.global_position.distance_to(lugares[j.n]) > 0.3 and j.yo.get_node("Estados").activos.is_empty():
				j.yo.colocar(j.yo.global_position.move_toward(lugares[j.n], 3.0 * dt))
			pega[j.n] -= dt
			if pega[j.n] <= 0.0 and is_instance_valid(j.m) and j.m._plano(j.m.global_position - j.yo.global_position).length() < 12.0:
				pega[j.n] = randf_range(0.7, 1.1)
				var dano := maxi(1, int(j.m.vida_max * 0.004))
				if serv.hp < j.m.vida_max * 0.3:
					serv.hp = j.m.vida_max * 0.6
				j.m.recibir_golpe(dano)
				serv.manda(j.n, {"que": "golpe", "dano": dano})
		if serv.dueno != de:
			de = serv.dueno
			cambios += 1
		var h := [_haciendo(juegos[0].m), _haciendo(juegos[1].m)]
		for k in 2:
			if h[k] != antes[k] and OS.get_environment("LINEA") != "":
				print("      %6.2f  juego %d: %-12s (lo maneja %d; acá %s)" % [t, k, h[k], serv.dueno, "copia" if juegos[k].m.replica else "manda"])
			if h[k] != antes[k] and h[k] != "" and h[k] not in ["sorpresa", "gana", "burla", "susto"]:
				visto[h[k]] = visto.get(h[k], [0, 0])
				visto[h[k]][k] += 1
		antes = h.duplicate()
		for k in 2:                                         # el final del gesto, ya dado el ataque, no cuenta: donde lo manejan lo corta un golpe normal
			if not is_instance_valid(juegos[k].m) or not juegos[k].m._en_acto():
				h[k] = ""
		distinto = distinto + dt if h[0] != h[1] else 0.0
		peor = maxf(peor, distinto)
	var parejos := 0
	var total := 0
	for a in visto:
		total += maxi(visto[a][0], visto[a][1])
		parejos += mini(visto[a][0], visto[a][1])
	# (si los dos juegos empiezan uno distinto a la vez, vale el que llega primero al servidor y el otro se cambia: ese cuenta uno solo)
	_ok(total > 0 and parejos >= total * 0.8 and peor < 0.5 and cambios > 4, "de a dos, %d segundos: cambió %d veces de víctima; %d ataques especiales y %d de ellos en los dos juegos (lo más que tardaron en coincidir, %.2f s): %s" % [
			int(segundos), cambios, total, parejos, peor, str(visto)])
