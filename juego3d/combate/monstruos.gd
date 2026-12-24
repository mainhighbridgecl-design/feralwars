extends Node3D
## Aparición de monstruos: lee los puntos de juego/datos/mundo/indice.json ("monstruos": [{tipo, x, z}]), los
## campamentos extra de juego/datos/campamentos.json (mismo formato) y los
## datos de juego/datos/monstruos.json. Solo existen los que están cerca del jugador (los lejanos se borran y
## vuelven a aparecer al acercarse); los derrotados reaparecen en su punto después de "reaparece" segundos.
## Al derrotar uno, el jugador gana su experiencia (Red.progreso).
## El protocolo de fauna se activa tras la primera respuesta del servidor compatible.

signal botin(id: String, resultado: String)   # material o usable que soltó un monstruo: cuántos entraron ("2") o "lleno"
signal derrota(tipo: String)                   # el jugador derrotó un monstruo y le tocó premio (misiones de la historia)


const Monstruo := preload("res://juego3d/combate/monstruo3d.gd")
const RUTA_INDICE := "res://juego/datos/mundo/indice.json"
const RUTA_DATOS := "res://juego/datos/monstruos.json"
## Campamentos extra para farmear (herramientas/campamentos.py): se suman a los del índice del mundo.
const RUTA_CAMPAMENTOS := "res://juego/datos/campamentos.json"
const CERCA := 40.0               # bloques: aparecen
const LEJOS := 55.0               # bloques: se borran
const REVISAR_CADA := 0.5
const VE_ACTOS := 36.0            # bloques: más lejos que esto, los ataques especiales que hace contra otros no se dibujan

var mundo: Node = null
var jugador: Node3D = null
var capa: Control = null

var _datos := {}                  # id -> datos
var _puntos: Array = []           # [{tipo, x, z}]
var _sectores := {}               # Vector2i -> índices de aparición, sin duplicar datos
var _vivos := {}                  # índice del punto -> monstruo
var _vuelve_en := {}              # índice del punto -> segundos que faltan para reaparecer
var _renacen := {}                # los que ya cumplieron su espera: al aparecer pueden hacer su entrada (monstruo3d.renacido)
var _modelos := []                # comunes con esqueleto: pesan más que los de vóxeles, así que se cargan con el mundo (no al cruzarse con el primero)
var _pesados := {}                # élites, jefes y los de muchas técnicas: tipo -> su modelo (null mientras se carga en otro hilo)
var _t := 0.0


func _ready() -> void:
	Red.fauna.connect(_estado_fauna)
	Red.acto_fauna.connect(_acto_visto)
	Red.premio_fauna.connect(_premio_fauna)
	Red.botin_servidor.connect(_botin_del_servidor)
	var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA_DATOS))
	if d is Dictionary:
		for m in d.get("monstruos", []):
			_datos[str(m["id"])] = m
			if m.has("kit") and not _pesa(m):
				_modelos.append(load(_ruta_modelo(m)))
	for ruta in [RUTA_INDICE, RUTA_CAMPAMENTOS]:
		if not FileAccess.file_exists(ruta):
			continue
		var i = JSON.parse_string(FileAccess.get_file_as_string(ruta))
		if i is Dictionary:
			for p in i.get("monstruos", []):
				if _datos.has(str(p["tipo"])):
					var sector := _sector(Vector2(float(p["x"]), float(p["z"])))
					if not _sectores.has(sector):
						_sectores[sector] = []
					_sectores[sector].append(_puntos.size())
					_puntos.append(p)


var activos := {}
var _base_eventos := -1

func eventos(lista: Array, estados: Array) -> void:
	if _base_eventos < 0:
		_base_eventos = _puntos.size()
		for p in lista:
			var sector := _sector(Vector2(float(p.x),float(p.z)))
			if not _sectores.has(sector):
				_sectores[sector] = []
			_sectores[sector].append(_puntos.size())
			_puntos.append(p)
	for n in mini(estados.size(),lista.size()):
		var idx := _base_eventos + n
		activos[idx] = bool(estados[n])
		if not activos[idx] and _vivos.has(idx):
			if is_instance_valid(_vivos[idx]):
				_vivos[idx].queue_free()
			_vivos.erase(idx)

func _sector(p: Vector2) -> Vector2i:
	return Vector2i((p / CERCA).floor())


func _candidatos(pj: Vector2) -> Array:
	# Los vivos siguen bajo vigilancia incluso tras un teletransporte.
	var ids := _vivos.keys()
	var centro := _sector(pj)
	for x in range(centro.x - 1, centro.x + 2):
		for z in range(centro.y - 1, centro.y + 2):
			for idx in _sectores.get(Vector2i(x, z), []):
				if not _vivos.has(idx):
					ids.append(idx)
	ids.sort()  # mismo orden de aparición que al recorrer el índice completo
	return ids


var _consulta := 0.0
var _tick := -1
var _partida := ""
var _premios := {}

func _sincronizar(delta: float) -> void:
	var id := Red.partida_id if Red.en_mundo and not Red.en_batalla else ""
	if _partida != id:
		_partida = id
		_tick = -1
		_consulta = 0.0
		_premios.clear()
		if id != "":
			_vuelve_en.clear()
		for m in _vivos.values():
			if is_instance_valid(m):
				m.replica = false
				m.generacion = -1
				m.esperando_red = false
	if id.is_empty():
		return
	_consulta -= delta
	if _consulta > 0.0:
		return
	_consulta = 0.1 if _tick >= 0 else 1.0       # más seguido: los monstruos compartidos responden antes
	var zona := []
	for i in _vivos:
		var m = _vivos[i]
		if not is_instance_valid(m):
			continue
		var d := {"i": i, "tipo": _puntos[i].tipo, "gen": m.generacion}
		if not m.replica and m.generacion >= 0:
			d.x = snappedf(m.global_position.x, 0.01)
			d.z = snappedf(m.global_position.z, 0.01)
		zona.append(d)
	Red.consultar_fauna(_puntos.size(), zona)

func _estado_fauna(datos: Dictionary) -> void:
	if _partida != Red.partida_id or int(datos.get("v", 0)) != 1 or int(datos.t) <= _tick:
		return
	_tick = int(datos.t)
	_consulta = minf(_consulta, 0.2)
	if not datos.lista is Array:
		return
	for d in datos.lista:
		var i := int(d.i)
		var m = _vivos.get(i)
		if is_instance_valid(m):
			m.aplicar_red(d)
		if float(d.espera) > 0.0:
			_vuelve_en[i] = float(d.espera)

## Un ataque especial de un monstruo que maneja otro jugador: lo hace también acá, contra él (monstruo3d.acto_red).
func _acto_visto(d: Dictionary) -> void:
	if _partida != Red.partida_id or jugador == null:
		return
	var m = _vivos.get(int(d.get("i", -1)))
	if is_instance_valid(m) and m.global_position.distance_to(jugador.global_position) < VE_ACTOS:
		m.acto_red(d, _remoto(str(d.get("de", ""))))


## Otro jugador del mundo, por su id (sincronia.gd los pone en estos grupos). null si no se lo ve.
func _remoto(id: String) -> Node3D:
	for g in ["aliado_combate", "objetivo_combate"]:
		for n in get_tree().get_nodes_in_group(g):
			if n.has_method("es_jugador_red") and n.es_jugador_red() and str(n.id) == id:
				return n
	return null


func _avisar_acto(acto: String, dura: float, puntos: Array, corta: bool, m: Node3D) -> void:
	Red.avisar_acto(m.indice_red, m.generacion, acto, dura, m.global_position, puntos, corta)


func _premio_fauna(d: Dictionary) -> void:
	var i := int(d.i)
	if i < 0 or i >= _puntos.size() or d.tipo != _puntos[i].tipo or Red.progreso == null:
		return
	if int(_premios.get(i, -1)) >= int(d.gen):
		return
	_premios[i] = int(d.gen)
	derrota.emit(str(d.tipo))
	if not d.has("exp"):
		_recompensa(_datos[d.tipo])
		return
	# reparto del servidor: la experiencia que me tocó, el botín si me tocó y Hijo del Nilo si di el último golpe
	var ficha: Dictionary = _datos[d.tipo]
	if bool(d.get("ultimo", false)) and jugador != null and jugador.get("lanzador") != null:
		jugador.lanzador.al_derrotar_enemigo()
	if int(d.exp) > 0:
		Red.progreso.sumar_exp(int(d.exp))
	if bool(d.get("botin", false)):
		_soltar_botin(ficha)

func _process(delta: float) -> void:
	for k in _vuelve_en.keys():
		_vuelve_en[k] -= delta
		if _vuelve_en[k] <= 0.0:
			_vuelve_en.erase(k)
			_renacen[k] = true
	_t -= delta
	if _t > 0.0 or jugador == null or mundo == null:
		_sincronizar(delta)
		return
	_t = REVISAR_CADA
	var pj := Vector2(jugador.global_position.x, jugador.global_position.z)
	for idx in _candidatos(pj):
		var p: Dictionary = _puntos[idx]
		var d := pj.distance_to(Vector2(float(p["x"]), float(p["z"])))
		if _vivos.has(idx):
			var m = _vivos[idx]
			if not is_instance_valid(m):
				_vivos.erase(idx)
			elif d > LEJOS and m._estado != "ko":
				m.queue_free()
				_vivos.erase(idx)
		elif d < CERCA and not _vuelve_en.has(idx) and activos.get(idx,true):
			_aparecer(idx)
		elif d >= CERCA:
			_adelantar(str(p["tipo"]))
	_sincronizar(delta)


## El archivo del modelo de una ficha: algunos se ven con uno que no lleva su id ("malla" o "modelo"; igual que monstruo3d._id_modelo).
static func _ruta_modelo(ficha: Dictionary) -> String:
	return "res://arte3d/monstruos/%s/modelo.glb" % str(ficha.get("malla", ficha.get("modelo", ficha["id"])))


## ¿Es de los que se cargan recién al acercarse? Los élites y jefes, y los que pelean con una tabla de técnicas aunque sean comunes.
static func _pesa(ficha: Dictionary) -> bool:
	return ficha.has("kit") and (str(ficha["rango"]) != "normal" or str(Monstruo.KITS.get(ficha["kit"], "")).ends_with("criatura_tecnica.gd"))


## Los élites y jefes con esqueleto pesan más: su modelo se va cargando en otro hilo mientras el jugador se acerca, para que no haya un tirón
## cuando aparecen. Queda cargado hasta salir del mundo.
func _adelantar(tipo: String) -> void:
	var ficha: Dictionary = _datos[tipo]
	if _pesa(ficha) and not _pesados.has(tipo):
		_pesados[tipo] = null
		ResourceLoader.load_threaded_request(_ruta_modelo(ficha))


func _aparecer(idx: int) -> void:
	var p: Dictionary = _puntos[idx]
	var c := Vector2i(floori(float(p["x"])), floori(float(p["z"])))
	var m := Monstruo.new()
	m.indice_red = idx
	m.renacido = _renacen.erase(idx)
	m.mundo = mundo
	m.jugador = jugador
	m.capa = capa
	m.al_acto = _avisar_acto.bind(m)
	add_child(m)
	var ficha: Dictionary = _datos[str(p["tipo"])]
	if _pesados.has(ficha.id) and _pesados[ficha.id] == null:
		_pesados[ficha.id] = ResourceLoader.load_threaded_get(_ruta_modelo(ficha))
	if p.has("clima"):
		ficha = ficha.duplicate()
		ficha["modelo"] = ficha.get("modelo",ficha.id)
		ficha.nombre = ("Nocturno · " if p.clima == "noche" else "Guardián · ") + str(ficha.nombre)
		ficha.vida = int(ficha.vida) * 2
		ficha.escala = float(ficha.get("escala",1.0)) * 1.25
		ficha.rango = "jefe"
	m.preparar(ficha, Vector3(float(p["x"]), mundo.superficie(c), float(p["z"])))
	m.derrotado.connect(func(mm: Node3D) -> void: _al_derrotar(idx, mm.get("ultimo_de_bot") == true, mm))
	_vivos[idx] = m
	if _tick >= 0:
		m.esperando_red = true
		_consulta = 0.0


func _al_derrotar(idx: int, de_bot := false, quien: Node3D = null) -> void:
	var d: Dictionary = _datos[str(_puntos[idx]["tipo"])]
	_vuelve_en[idx] = float(d["reaparece"])
	var m = _vivos.get(idx)
	if is_instance_valid(m) and m.generacion >= 0:
		return
	if Red.progreso != null and not de_bot:          # lo que derrota un bot no da experiencia ni botín
		Red.exp_monstruo(str(d["id"]))          # en línea el servidor valida y suma la misma exp
		_recompensa(d, quien)
		derrota.emit(str(d["id"]))


func _recompensa(d: Dictionary, quien: Node3D = null) -> void:
	if jugador != null and jugador.get("lanzador") != null:
		jugador.lanzador.al_derrotar_enemigo(quien)      # Hijo del Nilo, Sigue el rastro
	# cartas de experiencia: el servidor suma lo mismo (mira las cartas del equipo guardado)
	Red.progreso.sumar_exp(int(round(int(d["exp"]) * (1.0 + float(Red.progreso.efectos_cartas()["exp"]) / 100.0))))
	if not Red.en_mundo:
		_soltar_oro_local(d)                 # en línea el oro lo da el servidor (con la experiencia)
	_soltar_botin(d)


## En línea el botín lo sortea el servidor (P.soltar_botin, con el oro) y llega por Red.botin_servidor.
func _botin_del_servidor(cosas: Array, llenas: Array) -> void:
	for c in cosas:
		if c is Dictionary:
			botin.emit(str(c.get("id", "")), "%d" % int(c.get("n", 0)))
	for id in llenas:
		botin.emit(str(id), "lleno")


## Botín (juego/datos/forja.json, herramientas/forja.py): materiales del tramo del monstruo y a veces usables.
## Ya no se suelta equipo listo: se forja con los materiales. Solo sin conexión: en línea lo sortea el servidor.
func _soltar_botin(d: Dictionary) -> void:
	if Red.en_mundo:
		return
	var f := Progresion.forja()
	var rango := str(d.get("rango", "normal"))
	var t := Progresion.tramo_de_nivel(int(d.get("nivel", 1)))
	var pb: Dictionary = f.get("botin", {}).get(rango, f.get("botin", {}).get("normal", {}))
	var pu: Dictionary = f.get("botin_usables", {}).get(rango, {})
	var ec: Dictionary = Red.progreso.efectos_cartas()
	var mas_mat := float(ec["materiales"]) / 100.0       # carta del Ratón ladrón: a veces un material más
	var mas_poc := 1.0 + float(ec["pociones"]) / 100.0   # carta del Mapache: más pociones
	var mb := 1.0                                        # Manos rápidas (Gato negro): +15% de botín
	if jugador != null and jugador.get("lanzador") != null:
		mb += jugador.lanzador.botin_extra()
	mas_poc *= mb
	var sale := {}
	if randf() < float(pb.get("comun", 0.0)) * mb:
		_sumar(sale, "mat_%d_%s" % [t, "a" if randf() < 0.6 else "b"], 1 if rango == "normal" else 3)
	if randf() < float(pb.get("comun_extra", 0.0)) * mb:
		_sumar(sale, "mat_%d_%s" % [t, "b" if randf() < 0.6 else "a"], 1 if rango == "normal" else 3)
	if randf() < float(pb.get("esencia", 0.0)) * mb:
		_sumar(sale, "mat_%d_esencia" % t, 1 if rango != "jefe" else 2)
	if randf() < float(pb.get("nucleo", 0.0)) * mb:
		_sumar(sale, "mat_%d_nucleo" % t, 1)
	if mas_mat > 0.0 and randf() < mas_mat:
		_sumar(sale, "mat_%d_%s" % [t, "a" if randf() < 0.5 else "b"], 1)
	if randf() < float(pu.get("pocion", 0.0)) * mas_poc:
		_sumar(sale, "pocion_%d" % t, 1 if rango == "normal" else 2)
	if randf() < float(pu.get("pergamino", 0.0)) * mb:
		_sumar(sale, "pergamino_regreso", 1)
	# material de montura: solo minijefes y jefes, cada uno el suyo (las versiones fuertes del centro, el de su modelo)
	var bm: Dictionary = f.get("botin_montura", {})
	var mat_mon := str(bm.get("por_monstruo", {}).get(str(d.get("modelo", d.get("id", ""))), ""))
	if mat_mon != "" and randf() < float(bm.get("prob", {}).get(rango, 0.0)):
		_sumar(sale, mat_mon, int(bm.get("cantidad", {}).get(rango, 1)))
	# carta del monstruo: la misma probabilidad para todos (también minijefes y jefes)
	if randf() < float(f.get("prob_carta", 0.0001)) and not Progresion.carta("carta_" + str(d.get("id", ""))).is_empty():
		_sumar(sale, "carta_" + str(d["id"]), 1)
	# barra de carta (como Ragnarok Origin): cada derrota con botín la llena un poco; llena, entrega la carta
	if Red.progreso.sumar_barra(str(d.get("id", "")), rango):
		_sumar(sale, "carta_" + str(d["id"]), 1)
	for id in sale:
		var entro := Red.progreso.recibir_cosa(id, int(sale[id]))
		botin.emit(id, "%d" % entro if entro > 0 else "lleno")


static var _reglas_oro := {}


## Oro sin conexión, con las mismas reglas que el servidor (juego/datos/mercado.json).
func _soltar_oro_local(d: Dictionary) -> void:
	if _reglas_oro.is_empty():
		var r0 = JSON.parse_string(FileAccess.get_file_as_string("res://juego/datos/mercado.json"))
		_reglas_oro = r0 if r0 is Dictionary else {"oro": {"normal": {}}}
	var reglas := _reglas_oro
	var r: Dictionary = reglas["oro"].get(str(d.get("rango", "normal")), reglas["oro"]["normal"])
	if randf() >= float(r.get("prob", 0.0)):
		return
	var n := int(floor(float(r.get("base", 1)) + int(d.get("nivel", 1)) * float(r.get("por_nivel", 0.0))))
	var oro := float(randi_range(maxi(1, ceili(n / 2.0)), maxi(1, n)))
	if jugador != null and jugador.get("lanzador") != null:
		oro *= 1.0 + jugador.lanzador.botin_extra()     # Manos rápidas: lo que sobra de la parte entera, al azar
	Red.sumar_oro_local(int(oro) + (1 if randf() < oro - floorf(oro) else 0))


static func _sumar(d: Dictionary, id: String, n: int) -> void:
	d[id] = int(d.get(id, 0)) + n
