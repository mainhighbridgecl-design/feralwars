extends Node3D
## Una mascota acompañando a su dueño por el mundo: lo sigue, pelea sola contra lo que él pelea y le avisa al juego cada golpe que da.
## La misma sirve para la mía (decide, hace daño, cura) y para la de otro jugador («ajena»: sigue al suyo y repite lo que avisa la red, sin tocar a nadie).
##   Cuánto pega, qué estado deja y cada cuánto: juego/datos/mascotas.json (herramientas/mascotas.py).
##   Quién tiene cuál, y ponerla en el mundo: mascotas.gd. El modelo, sus animaciones y sus efectos: la carpeta de cada una.
## Pelea contra lo que ataca su dueño y contra lo que lo ataca a él, sea monstruo u otro jugador. No busca pelea sola.

## Un golpe suyo llegó y quitó eso.
signal dio(ataque: String, a_quien: Node3D, danio: int)
## Empezó un ataque que no es el básico (la red se lo cuenta a los demás).
signal empezo(ataque: String, contra: Node3D)

const Catalogo := preload("catalogo.gd")
const Elementos := preload("res://juego3d/combate/elementos.gd")
const Numero := preload("res://juego/combate/numero_flotante.gd")
const RUTA_CANTOS := "res://juego3d/mascotas/lumisan/cantos/cantos.gd"
## Las animaciones en que está atacando.
const ATACANDO := {
	"bastionte": [&"cornada_1", &"cornada_2", &"cuerno_barrido", &"cuerno_estocada", &"embestida", &"pisoton", &"provocacion", &"escudo", &"interceptar"],
	"lumisan": [&"chorrito_1", &"chorrito_2", &"coletazo", &"manantial_arcano"],
	"zarpamiel": [&"aranazo_1", &"aranazo_2", &"zarpazos", &"salto_zarpa", &"molinete", &"excavada", &"furia"],
	"cromante": [&"escupo_1", &"escupo_2", &"lenguetazo", &"brasa", &"copo", &"centella", &"prisma"],
	"astarco": [&"flecha_1", &"flecha_2", &"abanico", &"lluvia", &"marca", &"raices", &"brinco", &"coz", &"embestida_carga", &"embestida_corre", &"embestida_golpe", &"vuelo", &"primavera"]}
const EN_EL_SUELO: Array[StringName] = [&"ko", &"levantarse", &"aturdido", &"recuperar_aturdimiento", &"recuperar"]
## Bastionte y Lumisán avisan distinto que las otras cuándo llega su golpe.
const AVISOS := {&"cuerno_barrido": &"impacto_cuerno", &"cuerno_estocada": &"impacto_cuerno", &"embestida": &"impacto_embestida", &"pisoton": &"impacto_pisoton",
		&"provocacion": &"rugido", &"escudo": &"escudo_on", &"interceptar": &"impacto_intercepcion"}
const LLEGA_EN := {&"coletazo": 0.56, &"manantial_arcano": 1.12}
const CANTOS: Array[String] = ["canto_verde", "canto_azul", "canto_morado"]
const CONTROL: Array[String] = ["aturdido", "congelado", "paralizado", "petrificado", "derribado", "elevado", "aterrorizado"]
const SUBE := 2.3                                           # bloques que sube de un salto
const BAJA := 5.0                                           # y desde dónde se deja caer
const CAE := 24.0
const HUESO := 0.42                                         # qué tan adentro del borde de un grandote le apuntan (las mascotas están hechas para enemigos de este radio)

var id := ""
var dueno: Node3D = null                                    # jugador3d.gd, o jugador_remoto.gd si es ajena
var mundo: Node = null
var ajena := false
## El cuerpo: el nodo de la carpeta de cada una.
var m: Node3D = null
## Cuánto lleva juntado para el ataque del botón, de 0 a 1.
var carga := 0.0
var presa: Node3D = null
var guardada := false
var con_sonido := true: set = _poner_sonido

var _d := {}
var _reglas := {}
var _pasos := {}
var _quieto: StringName = &"idle"
var _espera := {}                                           # ataque -> segundos que faltan
var _entre := 0.0                                           # entre una habilidad y la siguiente
var _reloj := 0.0
var _vel := Vector3.ZERO
var _rumbo := 0.0                                           # hacia dónde va su dueño, sin los giros en el lugar
var _parada := false
var _blancos := {}                                          # enemigo -> Blanco
var _ultimo: Node3D = null                                  # lo último que atacó su dueño...
var _ultimo_hasta := 0.0
var _agresor: Node3D = null                                 # ...y lo último que lo atacó a él
var _agresor_hasta := 0.0
var _t_mira := 0.0
var _quiere_fuerte := 0.0
var _haciendo := {}                                         # el ataque en curso (una habilidad o el fuerte)
var _t_clip := 0.0
var _clip_era: StringName = &""
var _de := Vector3.ZERO                                     # de dónde partió, cuando la muevo yo
var _hasta := Vector3.ZERO
var _fuerza := 40.0
var _t_fuerza := 0.0
var _huellas: Array[Vector3] = []                           # por dónde anduvo su dueño: si hay algo al medio, va por ahí
var _desvio := Vector3.INF                                  # si no puede ir derecho, el punto por donde da la vuelta
var _t_ruta := 0.0
var _trabada := 0.0
var _lado := 1.0
var _atras := false
var _puesto := Vector3.INF                                  # peleando: adónde se corre para que su dueño la vea
var _se_corre := 0.0
var _corrida := 0.0                                         # hasta que pueda correrse de nuevo
var _vy := 0.0
var _en_aire := false
var _otro_piso := false
var _t_piso := 0.0
var _y := 0.0
var _pos_dueno := Vector3.ZERO
var _vel_dueno := Vector3.ZERO
var _quieto_desde := 0.0
var _duerme := false
var _era_ko := false
var _ultimo_control := {}                                   # jugador -> cuándo lo controló por última vez
var _calidad := 0
# Bastionte
var _senuelo: Senuelo = null
var _provocados: Array = []                                 # [monstruo, hasta]
var _provoca_hasta := 0.0
var _aguanta := 0.0
var _mareada := 0.0
var _golpazo := 0.0                                         # le pegaron fuerte a su dueño: hasta cuándo vale cruzarse
# Lumisán
var _cantos: Node3D = null
var _canta := {}


## Un enemigo, para la mascota: a los grandes les apunta al borde que tiene más cerca y no al centro.
class Blanco extends Node3D:
	var de: Node3D = null
	var desde: Node3D = null

	func _init() -> void:
		top_level = true

	func pon() -> void:
		if not is_instance_valid(de) or not is_instance_valid(desde): return
		var v := (desde.global_position - de.global_position) * Vector3(1, 0, 1)
		var suyo: Variant = de.get("radio")
		var r := maxf(0.0, (float(suyo) if suyo != null else 0.45) - HUESO)
		var sube: Variant = de._kit.get("sube") if de.get("_kit") != null else null      # el que va por el aire
		global_position = de.global_position + (v.normalized() * minf(r, v.length()) if v.length() > 0.05 else Vector3.ZERO) + Vector3.UP * (float(sube) if sube != null else 0.0)


## Lo que persiguen los monstruos mientras Bastionte los provoca.
class Senuelo extends Node3D:
	var de: Node = null
	var ko := false
	var invisible := false
	var vida := 1.0
	var datos := {"alto": 1.5}

	func _init() -> void:
		top_level = true

	func recibir_danio(n: int, quien: Node = null) -> void:
		if is_instance_valid(de): de.aguanta_golpe(n, quien)

	## No le entra ningún estado: a Bastionte no lo tumban, no lo congelan ni se lo llevan (estados.gd lo pregunta).
	func mult_duracion_estado(_tipo: String) -> float: return 0.0


static func radio_de(o: Node) -> float:
	var r: Variant = o.get("radio")
	return float(r) if r != null else 0.45


## Su reloj: los segundos de juego que lleva (no los de la máquina: así da lo mismo cuando se graba o se prueba más rápido).
func _ahora() -> float: return _reloj


# ------------------------------------------------------------------ aparecer
func prepara(cual: String, de_quien: Node3D, el_mundo: Node, es_ajena := false) -> void:
	id = cual
	dueno = de_quien
	mundo = el_mundo
	ajena = es_ajena
	_d = Catalogo.datos(id)
	_reglas = Catalogo.reglas()
	_quieto = StringName(str(_d.get("quieto", "idle")))
	for k in _d.get("pasos", {}): _pasos[StringName(k)] = float(_d.pasos[k]) * float(_d.get("escala", 1.0))
	name = ("Mascota_%s" % id) if not ajena else ("Mascota_%s_%s" % [id, str(dueno.get("id"))])


func _ready() -> void:
	m = Catalogo.nueva(id)
	m.calidad = _calidad
	add_child(m)
	m.top_level = true
	m.scale = Vector3.ONE * float(_d.get("escala", 1.0))
	m.con_sonido = con_sonido
	m.ground_height = _suelo_suyo
	m.pega.connect(_pega)
	if m.has_signal("evento"): m.evento.connect(_evento)
	if "mira_a" in m: m.mira_a = dueno
	if "se_mueve" in m: m.se_mueve = true
	for q in ["se_enfurece", "se_carga", "gemas_solas"]:
		if q in m: m.set(q, false)                         # el ataque fuerte lo lleva la cuenta de acá
	if "alcance" in m: m.alcance = 7.0
	_pos_dueno = dueno.global_position
	_rumbo = _angulo_dueno()
	_quieto_desde = _ahora()
	aparece()


func poner_calidad(n: int) -> void:
	_calidad = n
	if m != null: m.calidad = n
	if _cantos != null: _cantos.calidad = n


func _poner_sonido(si: bool) -> void:
	con_sonido = si
	if m != null: m.con_sonido = si


## Al lado de su dueño, con una nubecita de su color.
func aparece() -> void:
	_vel = Vector3.ZERO
	_era_ko = false
	_mira_el_piso()
	_en_aire = false
	_vy = 0.0
	_trabada = 0.0
	_t_ruta = 0.0
	_elige_lado()
	var p := _al_lado()
	if _atras and not _libre(dueno.global_position, p): p = dueno.global_position
	_y = _suelo(p.x, p.z, dueno.global_position.y)
	m.anima(_quieto, 0.0)                                   # si venía a mitad de un ataque, que no la devuelva a donde estaba
	_haciendo = {}
	m.global_position = Vector3(p.x, _y, p.z)
	m.rotation.y = _rumbo
	_nube()


func _nube() -> void:
	var c := Catalogo.color(id)
	if is_inside_tree(): Kit.estallido(get_tree().current_scene, m.global_position + Vector3(0, 0.6, 0), [c, c.lerp(Color.WHITE, 0.6), Color.WHITE], 16, 2.6, 0.45, 0.12)


## No se ve ni pelea (su dueño va volando, está escondido o lo pidió), sin borrarla.
func guarda(si: bool) -> void:
	if si == guardada or m == null: return
	guardada = si
	_suelta_presa()
	_calla()
	_libera()
	if si: _nube()
	m.visible = not si
	m.process_mode = Node.PROCESS_MODE_DISABLED if si else Node.PROCESS_MODE_INHERIT
	if not si: aparece()


# ------------------------------------------------------------------ cada cuadro
func _process(dt: float) -> void:
	if not is_instance_valid(dueno) or m == null: return
	dt = minf(dt, 0.1)
	_reloj += dt
	_vel_dueno = _vel_dueno.lerp((dueno.global_position - _pos_dueno) / maxf(dt, 0.001) * Vector3(1, 0, 1), 1.0 - exp(-10.0 * dt))
	if (dueno.global_position - _pos_dueno).length() > 4.0:      # se teletransportó
		_vel_dueno = Vector3.ZERO
		_huellas.clear()
	if _huellas.is_empty() or ((dueno.global_position - _huellas[-1]) * Vector3(1, 0.5, 1)).length() > 0.6:
		_huellas.append(dueno.global_position)
		if _huellas.size() > 44: _huellas.remove_at(0)
	_pos_dueno = dueno.global_position
	if _vel_dueno.length() > 0.6:
		_quieto_desde = _ahora()
		_rumbo = lerp_angle(_rumbo, atan2(_vel_dueno.x, _vel_dueno.z), 1.0 - exp(-3.0 * dt))
	for k in _espera: _espera[k] = maxf(0.0, float(_espera[k]) - dt)
	_entre = maxf(0.0, _entre - dt)
	_quiere_fuerte = maxf(0.0, _quiere_fuerte - dt)
	_golpazo = maxf(0.0, _golpazo - dt)
	guarda(_debe_guardarse())
	if guardada: return
	if m.enemigo != null and not is_instance_valid(presa): _suelta_presa()      # desapareció del mundo de un cuadro a otro
	_t_piso -= dt
	if _t_piso <= 0.0: _mira_el_piso()
	for b in _blancos.values(): b.pon()
	_sigue_el_clip(dt)
	_junta(dt)
	_provoca_y_canta(dt)
	if _de_a_uno(dt): return                               # mareada, o su dueño está desmayado
	_t_mira -= dt
	if _t_mira <= 0.0:
		_t_mira = 0.25
		_elige_presa()
		if presa != null and not ajena: _busca_puesto()
	if presa != null: _pelea()
	elif not ajena: _sin_pelea()
	_anda(dt)


func _debe_guardarse() -> bool:
	if dueno.get("invisible") == true and not (ajena and dueno.get("visto") == true): return true      # que no lo delate
	var vuela: bool = dueno.get("volando") == true or dueno.get("_volando") == true
	return vuela and not bool(_d.get("vuela", false))


## Desmayado su dueño, se queda a su lado. Bastionte además se marea si lo provocado lo supera.
func _de_a_uno(dt: float) -> bool:
	if _mareada > 0.0:
		_mareada -= dt
		if _mareada <= 0.0: m.anima(&"recuperar_aturdimiento", 0.12)
		_anda(dt)
		return true
	var ko: bool = dueno.get("ko") == true
	if ko and not _era_ko:
		_era_ko = true
		_suelta_presa()
		_calla()
		_libera()
		m.anima(&"sorpresa", 0.1)
		_clip_era = &""
	elif ko:
		if not _ocupada() and _clip() == _quieto and _vel.length() < 0.3: m.anima(&"tristeza", 0.25)
	elif _era_ko:
		_era_ko = false
		m.anima(&"alegria", 0.2)
	if ko:
		_mira_a(dueno.global_position, dt, 5.0)
		_anda(dt)
	return ko


# ------------------------------------------------------------------ su animación
func _clip() -> StringName:
	return m.clip() if m.has_method("clip") else StringName(m.anim.current_animation)


func atacando() -> bool: return ATACANDO[id].has(_clip())


## En medio de un ataque que todavía no puede encadenar con otro, o en el suelo.
func _ocupada() -> bool:
	var c := _clip()
	return EN_EL_SUELO.has(c) or (ATACANDO[id].has(c) and not m.puede_atacar())


## Lleva la cuenta del ataque en curso: los golpes que hay que avisar a mano y los pasos que da Bastionte.
func _sigue_el_clip(dt: float) -> void:
	var c := _clip()
	if c != _clip_era:
		_clip_era = c
		_t_clip = 0.0
		if not _haciendo.is_empty() and not str(c).begins_with(str(_haciendo.id)): _haciendo = {}
	var antes := _t_clip
	_t_clip += dt * m.anim.speed_scale
	if LLEGA_EN.has(c) and antes < float(LLEGA_EN[c]) and _t_clip >= float(LLEGA_EN[c]): _pega(c, m.global_position + m.global_basis.z.normalized() * 0.7, m.enemigo, 0)
	if id != "bastionte" or _haciendo.is_empty(): return
	var u := 0.0
	if c == &"embestida": u = pow(clampf((_t_clip - 0.62) / 0.83, 0.0, 1.0), 1.55)
	elif c == &"interceptar": u = smoothstep(0.38, 0.92, _t_clip)
	else: return
	if u > 0.0 and u < 1.0:
		var p := _de.lerp(_hasta, u)
		_pon(p, dt)
		var v := (_hasta - _de) * Vector3(1, 0, 1)
		if v.length() > 0.2: m.rotation.y = lerp_angle(m.rotation.y, atan2(v.x, v.z), 1.0 - exp(-14.0 * dt))


func _evento(clip: StringName, que: StringName) -> void:
	if AVISOS.get(clip, &"") == que: _pega(clip, m.global_position + m.global_basis.z.normalized() * (0.0 if clip == &"pisoton" else 1.0), m.enemigo, 0)


# ------------------------------------------------------------------ el suelo
## Dónde está parado su dueño puede no ser el suelo del mapa: el piso de un castillo, una caverna, una arena. Ahí se busca con un rayo.
func _mira_el_piso() -> void:
	_t_piso = 0.35
	var h: float = mundo.superficie(Vector2i(floori(dueno.global_position.x), floori(dueno.global_position.z)))
	var parado: bool = dueno.is_on_floor() if dueno is CharacterBody3D else true
	if parado: _otro_piso = absf(dueno.global_position.y - h) > 0.7


## La altura del piso en ese punto, para quien viene a la altura `y` (si no se dice, la de ella). El mapa la sabe sin buscar; se busca con un rayo
## donde dice algo raro: un hueco tapado, un puente, un árbol, o el piso de algo construido.
func _suelo(x: float, z: float, y := INF) -> float:
	var s: float = mundo.superficie(Vector2i(floori(x), floori(z)))
	if y == INF: y = m.global_position.y if m != null and m.is_inside_tree() else dueno.global_position.y
	if not _otro_piso and absf(s - y) < SUBE + 0.3 or not is_inside_tree(): return s
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, y + 1.95, z), Vector3(x, y - 9.0, z))
	q.hit_from_inside = true
	if dueno is CollisionObject3D: q.exclude = [(dueno as CollisionObject3D).get_rid()]
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty(): return dueno.global_position.y if _otro_piso else s
	return y + SUBE + 1.0 if (r.normal as Vector3) == Vector3.ZERO else float(r.position.y)      # nació adentro de algo macizo: por ahí no se pasa


## El piso, para sus saltos y sus efectos: que un árbol o un barranco al lado no la lleven para arriba ni para abajo.
func _suelo_suyo(x: float, z: float) -> float:
	var s := _suelo(x, z)
	var y := m.global_position.y
	if absf(s - y) < SUBE or (is_instance_valid(presa) and absf(s - presa.global_position.y) < 1.6): return s
	return y


## Un paso: no se mete donde el piso está más alto de lo que salta (un árbol, un muro): sigue de costado.
func _avanza(v: Vector3, dt: float) -> void:
	var p := m.global_position
	for q in [p + v * dt, p + Vector3(v.x * dt, 0, 0), p + Vector3(0, 0, v.z * dt)]:
		if _suelo(q.x, q.z) - p.y <= SUBE + 0.1:
			_pon(q, dt)
			return
	_vel = Vector3.ZERO
	_pon(p, dt)


## La deja en ese punto del piso. Los escalones grandes los sube de un salto y los barrancos los baja cayendo.
func _pon(p: Vector3, dt: float) -> void:
	var s := _suelo(p.x, p.z)
	_y = m.global_position.y
	if bool(_d.get("vuela", false)) and (dueno.get("volando") == true or dueno.get("_volando") == true):
		_en_aire = false
		_y = lerpf(_y, maxf(s, dueno.global_position.y - 0.4), 1.0 - exp(-8.0 * dt))
	elif _en_aire:
		_vy -= CAE * dt
		_y += _vy * dt
		if _y <= s and _vy <= 0.0:
			_y = s
			_en_aire = false
	else:
		var sube := _suelo(p.x + _vel.x * 0.2, p.z + _vel.z * 0.2) - _y
		if sube > 0.45 and sube <= SUBE + 0.1:
			_vy = sqrt(2.0 * CAE * (sube + 0.25))
			_en_aire = true
		elif _y - s > 0.6:
			_vy = 0.0
			_en_aire = true
		elif s - _y > SUBE + 0.1: pass
		else: _y = lerpf(_y, s, 1.0 - exp(-14.0 * dt))
	m.global_position = Vector3(p.x, _y, p.z)


## ¿Se puede ir derecho de un punto al otro? Sin paredes, agua ni escalones que no pueda saltar.
func _libre(a: Vector3, b: Vector3) -> bool:
	var v := (b - a) * Vector3(1, 0, 1)
	var n := ceili(v.length() / 0.5)
	if n == 0: return true
	if n > 30: return false
	var agua: bool = not bool(_d.get("vuela", false)) and mundo.has_method("es_agua_o_lava") and not _otro_piso
	var mira := get_world_3d().direct_space_state
	var ha := _suelo(a.x, a.z, a.y)
	if absf(ha - a.y) > 1.6: ha = a.y                       # quedó pegada a un árbol, o va por el aire
	var celda := Vector2i(floori(a.x), floori(a.z))
	var ini := Vector3(a.x, ha + 0.7, a.z)
	for i in range(1, n + 1):
		var p := a + v * (float(i) / n)
		var c := Vector2i(floori(p.x), floori(p.z))
		var h := ha
		if c != celda or _otro_piso:
			celda = c
			h = _suelo(p.x, p.z, ha)
			if h - ha > SUBE or ha - h > BAJA or (agua and mundo.es_agua_o_lava(c)): return false
		if i == n or absf(h - ha) > 0.3:                    # un rayo por cada tramo parejo
			var alto := maxf(h, ha) + 0.7
			var fin := Vector3(p.x, alto, p.z)
			var q := PhysicsRayQueryParameters3D.create(Vector3(ini.x, maxf(ini.y, alto if absf(h - ha) > 0.3 else ini.y), ini.z), fin)
			if dueno is CollisionObject3D: q.exclude = [(dueno as CollisionObject3D).get_rid()]
			if not mira.intersect_ray(q).is_empty(): return false
			ini = Vector3(p.x, h + 0.7, p.z)
		ha = h
	return true


## Por dónde ir: derecho si se puede; si no, por las huellas de su dueño (la más nueva a la que llegue).
func _ruta(meta: Vector3) -> Vector3:
	var yo := m.global_position
	if _libre(yo, meta): return meta
	if _libre(yo, dueno.global_position): return dueno.global_position if (dueno.global_position - yo).length() > 1.4 else yo
	for i in range(_huellas.size() - 1, -1, -3):
		if (_huellas[i] - yo).length() < 13.0 and _libre(yo, _huellas[i]): return _huellas[i]
	return Vector3.INF


func _mira_a(p: Vector3, dt: float, prisa := 9.0) -> void:
	var v := (p - m.global_position) * Vector3(1, 0, 1)
	if v.length() > 0.1: m.rotation.y = lerp_angle(m.rotation.y, atan2(v.x, v.z), 1.0 - exp(-prisa * dt))


# ------------------------------------------------------------------ andar
func _angulo_dueno() -> float: return float(dueno.angulo()) if dueno.has_method("angulo") else 0.0


## Su lugar: atrás y al costado de su dueño, sin tapar la cámara.
func _al_lado() -> Vector3:
	var s: Array = _d.get("sitio", [-1.3, 1.2])
	var f := Vector3(sin(_rumbo), 0, cos(_rumbo))
	return dueno.global_position + (f * -1.15 if _atras else f * float(s[0]) + Vector3(f.z, 0, -f.x) * float(s[1]) * _lado)


## La derecha de la pantalla, por el suelo. La cámara va sobre el hombro derecho de su dueño: ahí es donde se la ve entera. ZERO para la de otro.
func _derecha() -> Vector3:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() and not ajena else null
	return (cam.global_basis.x * Vector3(1, 0, 1)).normalized() if cam != null else Vector3.ZERO


## Del lado en que se la ve. Si a ese costado hay una pared o un barranco, va del otro; si tampoco, atrás.
func _elige_lado() -> void:
	var p0 := dueno.global_position
	var de := Vector3(cos(_rumbo), 0, -sin(_rumbo)).dot(_derecha())
	if absf(de) > 0.35: _lado = signf(de)
	_atras = false
	for k in 2:
		var p := _al_lado()
		if absf(_suelo(p.x, p.z, p0.y) - p0.y) < 1.3 and _libre(p0, p): return
		_lado = -_lado
	_atras = true


## Peleando, a veces queda detrás de su dueño o de la cámara. Entonces se corre: las de lejos, al costado de él; las de cerca, a un costado del enemigo.
func _busca_puesto() -> void:
	var de := _derecha()
	if de == Vector3.ZERO or _corrida > 0.0 or bool(_d.get("pegada", false)): return
	var yo := m.global_position
	var w := (dueno.global_position - presa.global_position) * Vector3(1, 0, 1)
	var opciones := []
	if float(_d.basico.max) > 4.0:
		for s in [1.0, -1.0]: opciones.append(dueno.global_position + de * 2.3 * s - w.normalized() * 0.3)
		if (((opciones[0] as Vector3) - yo) * Vector3(1, 0, 1)).length() < 2.7: return
	else:
		if w.length() < 0.3 or w.length() > 5.0 or absf(w.signed_angle_to((yo - presa.global_position) * Vector3(1, 0, 1), Vector3.UP)) > 0.6: return
		for s in [1.0, -1.0]: opciones.append(presa.global_position + w.normalized().rotated(Vector3.UP, 1.2 * s) * (radio_de(presa) + float(_d.basico.max) * 0.72))
		opciones.sort_custom(func(x: Vector3, y: Vector3) -> bool: return (x - y).dot(de) > 0.0)
	for p: Vector3 in opciones:
		if absf(_suelo(p.x, p.z, yo.y) - yo.y) < 1.3 and _libre(yo, p):
			_puesto = p
			_se_corre = 1.3
			_corrida = 4.0
			return


func _anda(dt: float) -> void:
	var a := dueno.global_position - m.global_position
	var lejos := (a * Vector3(1, 0, 1)).length()
	if lejos > 18.0 or (absf(a.y) > 7.5 and lejos > 4.0) or _trabada > 2.2:
		_suelta_presa()
		aparece()
		return
	var pegada := bool(_d.get("pegada", false))              # pelea desde el lado de su dueño, y sin dejar de moverse
	if _ocupada() and not (pegada and atacando()):
		_vel = Vector3.ZERO
		var solita: bool = "se_mueve" in m
		if not solita and presa != null and _clip() != &"embestida" and _clip() != &"interceptar" and not EN_EL_SUELO.has(_clip()): _mira_a(_pies(presa), dt, 11.0)
		if not solita and _clip() != &"embestida" and _clip() != &"interceptar": _pon(m.global_position, dt)
		m.anim.speed_scale = 1.0
		return
	var meta := _al_lado()
	var va_a_pegar := presa != null and not pegada
	var tope := maxf(4.4, _vel_dueno.length() * 1.3 + 0.6)
	var llega := 0.35
	_se_corre = maxf(0.0, _se_corre - dt) if va_a_pegar else 0.0
	_corrida = maxf(0.0, _corrida - dt)
	if _se_corre > 0.0:
		meta = _puesto
		tope = maxf(tope, 6.0)
		_parada = false
		if ((meta - m.global_position) * Vector3(1, 0, 1)).length() < 0.4: _se_corre = 0.0
	elif va_a_pegar:
		var borde := _borde(presa)
		var quiere := float(_d.basico.max) * 0.72
		if borde > float(_d.basico.max) * 0.94:              # se acerca hasta donde le alcanza
			var v := (m.global_position - presa.global_position) * Vector3(1, 0, 1)
			meta = presa.global_position + v.normalized() * (radio_de(presa) + quiere)
			_parada = false
		else:
			meta = m.global_position
			_parada = true
	else:
		if lejos > 7.0: tope += (lejos - 7.0) * 1.2
	_t_ruta -= dt
	if _t_ruta <= 0.0:                                      # ¿hay algo al medio? Se mira cuatro veces por segundo
		_t_ruta = 0.25
		_desvio = Vector3.INF
		if not va_a_pegar and _vel_dueno.length() > 0.5:
			_elige_lado()
			meta = _al_lado()
		if not _parada:
			var por := _ruta(meta)
			if por == Vector3.INF:
				_trabada += 0.25
				_desvio = m.global_position
			else:
				if not va_a_pegar or lejos < 5.0: _trabada = 0.0
				if por != meta: _desvio = por
	if _desvio != Vector3.INF and not _parada: meta = _desvio
	var falta := (meta - m.global_position) * Vector3(1, 0, 1)
	if not va_a_pegar:                                      # con el dueño quieto no anda corrigiendo cada pasito
		if _parada and (falta.length() > 1.5 or (_vel_dueno.length() > 0.8 and falta.length() > 0.7)): _parada = false
		elif not _parada and falta.length() < llega and _vel_dueno.length() < 0.5: _parada = true
	var quiero := Vector3.ZERO if _parada else (falta * 2.8 + (Vector3.ZERO if va_a_pegar else _vel_dueno * 0.85)).limit_length(tope)
	_vel = _vel.lerp(quiero, 1.0 - exp(-7.0 * dt))
	if _parada and _vel.length() < 0.15: _vel = Vector3.ZERO
	_avanza(_vel, dt)
	var r := _vel.length()
	if presa != null and (r < 0.9 or pegada and atacando() or _se_corre > 0.0 and r < 2.0): _mira_a(_pies(presa), dt, 9.0)
	elif r > 0.45: m.rotation.y = lerp_angle(m.rotation.y, atan2(_vel.x, _vel.z), 1.0 - exp(-8.0 * dt))
	elif not _era_ko and _ahora() - _quieto_desde < 6.0: m.rotation.y = lerp_angle(m.rotation.y, _rumbo, 1.0 - exp(-2.0 * dt))
	_al_paso(r)


## La animación según lo rápido que va, sin que le patinen las patas.
func _al_paso(r: float) -> void:
	var c := _clip()
	if r > 0.42:
		var va: StringName = &""
		var antes := 0.0
		for k in _pasos:                                      # de menor a mayor
			if va == &"" or r > sqrt(antes * float(_pasos[k])): va = k
			antes = float(_pasos[k])
		if atacando() and presa != null and (r < 1.2 or bool(_d.get("pegada", false))): return
		if va != c: m.anima(va, 0.2)
		m.anim.speed_scale = clampf(r / float(_pasos[va]), 0.75, 1.7)
		_duerme = false
	else:
		if _pasos.has(c) or c == &"": m.anima(_quieto, 0.22)      # "" = Lumisán terminó un gesto: no vuelve sola
		m.anim.speed_scale = 1.0


# ------------------------------------------------------------------ a quién
## Su dueño le pegó a este: vamos.
func ayuda_con(o: Node3D) -> void:
	if ajena or o == null: return
	_ultimo = o
	_ultimo_hasta = _ahora() + float(_reglas.get("memoria", 6))
	if presa == null: _t_mira = 0.0


## A su dueño lo atacó este (null: no se sabe quién). Bastionte recibe su parte: devuelve lo que le queda a su dueño.
func cubre(n: int, de: Node) -> int:
	if ajena: return n
	if de is Node3D and (de as Node3D).is_in_group("objetivo_combate"):
		_agresor = de
		_agresor_hasta = _ahora() + float(_reglas.get("memoria", 6))
		if presa == null: _t_mira = 0.0
	var parte := float(_d.get("cubre", 0)) / 100.0
	if parte <= 0.0 or guardada or _mareada > 0.0 or n <= 1 or (dueno.global_position - m.global_position).length() > 7.0: return n
	for h in _d.habilidades:
		if h.has("si_golpe") and n >= dueno.vida_max() * float(h.si_golpe) / 100.0: _golpazo = 0.8
	var suyo := int(n * parte)
	if suyo > 0:
		var hacia := ((de as Node3D).global_position - m.global_position).normalized() if de is Node3D and is_instance_valid(de) else m.global_basis.z.normalized()
		m.golpe_en(m.global_position + Vector3(0, 0.7, 0) + hacia * 0.6)
	return n - suyo


func _se_puede(o: Variant) -> bool:
	if not is_instance_valid(o) or not o is Node3D or not o.is_inside_tree() or o.get("ko") == true or o.get("_estado") == "ko": return false
	if ajena: return true                                   # la de otro puede estar peleando conmigo o con un aliado mío
	if not o.is_in_group("objetivo_combate") or o.get("esperando_red") == true or (o.get("vida") != null and float(o.get("vida")) <= 0.0): return false
	if o.get("invisible") == true and o.get("visto") != true: return false
	return (o.global_position - dueno.global_position).length() < float(_reglas.get("correa", 13)) + radio_de(o)


func _elige_presa() -> void:
	if ajena: return                                        # la elige su dueño: contra()
	var ahora := _ahora()
	var mejor: Node3D = null
	if ahora < _ultimo_hasta and _se_puede(_ultimo): mejor = _ultimo
	elif ahora < _agresor_hasta and _se_puede(_agresor): mejor = _agresor
	elif presa != null and _se_puede(presa) and _lo_persigue(presa): mejor = presa
	else:
		var cerca := float(_reglas.get("ve", 9))
		for o in get_tree().get_nodes_in_group("objetivo_combate"):
			if not _lo_persigue(o) or not _se_puede(o): continue
			var d: float = (o.global_position - dueno.global_position).length() - radio_de(o)
			if d < cerca:
				cerca = d
				mejor = o
	if mejor != presa: contra(mejor)


## Un monstruo que viene por su dueño (o por Bastionte, que es lo mismo).
func _lo_persigue(o: Node) -> bool:
	return is_instance_valid(o) and o.get("_estado") == "caza" and o.get("replica") != true and (o.get("jugador") == dueno or o.get("jugador") == _senuelo)


func contra(o: Node3D) -> void:
	if o == presa: return
	presa = o
	_parada = false
	if o == null: _suelta_presa()
	else:
		if "se_entretiene" in m: m.se_entretiene = false
		m.enemigo = _blanco(o)
		if "bulto" in m: m.bulto = clampf(radio_de(o) / 0.5, 0.8, 2.6)


func _suelta_presa() -> void:
	presa = null
	if m == null: return
	m.enemigo = null
	if "otros" in m: m.otros = []
	if "encadena" in m: m.encadena = []
	if "se_entretiene" in m: m.se_entretiene = true
	if not atacando():
		for k in _blancos.keys(): _borra_blanco(k)


func _blanco(o: Node3D) -> Blanco:
	for k in _blancos.keys():
		if not is_instance_valid(k): _borra_blanco(k)
	if not _blancos.has(o):
		var b := Blanco.new()
		b.de = o
		b.desde = m
		add_child(b)
		_blancos[o] = b
	_blancos[o].pon()
	return _blancos[o]


func _borra_blanco(k: Variant) -> void:
	if is_instance_valid(_blancos[k]): _blancos[k].queue_free()
	_blancos.erase(k)


## El enemigo de verdad detrás de lo que devuelve la mascota (null si ya no está).
func _de_verdad(q: Variant) -> Node3D:
	if not is_instance_valid(q): return null
	if q is Blanco: return (q as Blanco).de if is_instance_valid((q as Blanco).de) else null
	return q as Node3D


func _pies(o: Node3D) -> Vector3: return o.global_position


## De la mascota al borde de ese enemigo.
func _borde(o: Node3D) -> float:
	return maxf(0.0, ((o.global_position - m.global_position) * Vector3(1, 0, 1)).length() - radio_de(o))


func _enemigos_en(c: Vector3, r: float) -> Array[Node3D]:
	var l: Array[Node3D] = []
	for o in get_tree().get_nodes_in_group("objetivo_combate"):
		if o is Node3D and _se_puede(o) and ((o.global_position - c) * Vector3(1, 0, 1)).length() <= r + radio_de(o) and absf(o.global_position.y - c.y) < 3.4: l.append(o)
	return l


# ------------------------------------------------------------------ pelear
func _pelea() -> void:
	if ajena:
		if not _se_puede(presa): contra(null)
		elif m.puede_atacar() and _borde(presa) <= float(_d.basico.max) + 0.25: m.basico()
		return
	if not _se_puede(presa):
		var era := presa
		contra(null)
		if is_instance_valid(era) and era.get("datos") is Dictionary and str(era.datos.get("rango", "normal")) != "normal" and not atacando(): m.anima(&"victoria", 0.2)
		_t_mira = 0.0
		return
	if not m.puede_atacar(): return
	var lejos := _borde(presa)
	if _quiere_fuerte > 0.0 and lejos <= float(_d.fuerte.max):
		_usa(_d.fuerte)
		return
	if _se_corre > 0.0: return
	if _entre <= 0.0:
		for h in _d.habilidades:
			if _sirve(h, lejos):
				_usa(h)
				return
	if lejos <= float(_d.basico.max): m.basico()


## Fuera de la pelea también canta y cumple lo que le pidan.
func _sin_pelea() -> void:
	if not m.puede_atacar(): return
	if _quiere_fuerte > 0.0:
		if float(_d.fuerte.max) >= 90.0: _usa(_d.fuerte)
		else:
			var cerca := _enemigos_en(dueno.global_position, 9.0)
			cerca.sort_custom(func(a: Node3D, b: Node3D) -> bool: return _borde(a) < _borde(b))
			if not cerca.is_empty(): ayuda_con(cerca[0])
		return
	if _entre <= 0.0:
		for h in _d.habilidades:
			if CANTOS.has(str(h.id)) and _sirve(h, 0.0):
				_usa(h)
				return
	var quieto := _ahora() - _quieto_desde
	if quieto > 45.0 and not _duerme and _clip() == _quieto:
		_duerme = true
		m.anima(&"dormir", 0.5)
	elif _duerme and _clip() == &"dormir" and quieto < 1.0:
		_duerme = false
		m.anima(&"despertar", 0.2)


func _sirve(h: Dictionary, lejos: float) -> bool:
	if float(_espera.get(h.id, 0.0)) > 0.0 or lejos > float(h.get("max", 2)) or lejos < float(h.get("min", 0)): return false
	if h.has("si_golpe"): return _golpazo > 0.0
	if h.has("si_vida"): return (_canta.is_empty() or _canta.cual == "canto_morado") and _falta_vida(float(h.si_vida), float(h.radio))      # curar primero: corta el de correr
	if h.has("si_mana"): return _canta.is_empty() and dueno.get("lanzador") != null and dueno.lanzador.mana >= 0.0 and dueno.lanzador.mana < dueno.lanzador.mana_max() * float(h.si_mana) / 100.0
	if h.has("velocidad"): return _canta.is_empty() and _vel_dueno.length() > 2.0 and str(dueno.get("montura")) == "" and (dueno.global_position - m.global_position).length() < float(h.radio) * 0.8
	if bool(h.get("atras", false)):
		var v := (presa.global_position - m.global_position) * Vector3(1, 0, 1)
		return v.normalized().dot(m.global_basis.z.normalized()) < -0.25
	if int(h.get("juntos", 1)) > 1: return _enemigos_en(m.global_position, float(h.get("radio", 1.5))).size() >= int(h.juntos)
	if str(h.id) == "provocacion": return _provocables(float(h.radio)).size() > 0 and _provocados.is_empty()
	return true


func _usa(h: Dictionary) -> void:
	var cual := str(h.id)
	if cual == str(_d.fuerte.id):
		_quiere_fuerte = 0.0
		carga = 0.0
	_espera[cual] = float(h.get("espera", 0))
	_entre = 1.5
	if not ajena: empezo.emit(cual, presa)
	_haciendo = h
	if CANTOS.has(cual):
		_canto(cual, h)
		_haciendo = {}
		return
	if presa != null: _reparte(h)
	_de = m.global_position
	_hasta = _de
	match cual:
		"embestida":
			if id == "bastionte" and presa != null:
				var v := (presa.global_position - _de) * Vector3(1, 0, 1)
				_hasta = _de + v.normalized() * maxf(0.0, v.length() - radio_de(presa) - 0.75)
		"interceptar":                                        # adelante de su dueño, hacia el que le pegó
			var q: Node3D = _agresor if is_instance_valid(_agresor) else presa
			var v := (q.global_position - dueno.global_position) * Vector3(1, 0, 1) if q != null else Vector3(sin(_rumbo), 0, cos(_rumbo))
			_hasta = dueno.global_position + v.normalized() * minf(1.3, maxf(0.7, v.length() * 0.6))
			_golpazo = 0.0
	m.anima(StringName(cual), 0.1)


## A quiénes más les toca: el abanico, la centella y el vuelo reparten entre los que estén cerca.
func _reparte(h: Dictionary) -> void:
	m.enemigo = _blanco(presa)
	if not ("otros" in m or "encadena" in m): return
	var l := _enemigos_en(presa.global_position, 4.5) if not ajena else ([] as Array[Node3D])
	l.erase(presa)
	l.sort_custom(func(a: Node3D, b: Node3D) -> bool: return a.global_position.distance_to(presa.global_position) < b.global_position.distance_to(presa.global_position))
	var otros := []
	for o in l.slice(0, 2 if str(h.id) != "vuelo" else 4): otros.append(_blanco(o))
	if "otros" in m: m.otros = otros
	if "encadena" in m: m.encadena = otros


# ------------------------------------------------------------------ el ataque del botón
func fuerte_listo() -> bool: return carga >= 1.0 and not guardada and _mareada <= 0.0


## Lo pidió su dueño. Devuelve por qué no, o "" si va.
func pide_fuerte() -> String:
	if guardada: return "%s no está contigo ahora" % _d.nombre
	if dueno.get("ko") == true: return ""
	if carga < 1.0: return "%s: a %s le falta el %d %%" % [_d.fuerte.nombre, _d.nombre, ceili((1.0 - carga) * 100.0)]
	if float(_d.fuerte.max) < 90.0 and presa == null and _enemigos_en(dueno.global_position, 9.0).is_empty(): return "%s: no hay a quién" % _d.fuerte.nombre
	_quiere_fuerte = 4.0
	return ""


## Se junta peleando; tranquila, a la mitad. Se le ve en el cuerpo: la miel de Zarpamiel, la savia de las astas, las gemas del sombrero.
func _junta(dt: float) -> void:
	if ajena or _haciendo.get("id", "") == str(_d.fuerte.id): return      # mientras lo suelta, el gasto lo muestra ella
	var antes := carga
	carga = minf(1.0, carga + dt / float(_d.fuerte.carga_s) * (1.0 if presa != null else 0.5))
	match id:
		"zarpamiel":
			if absf(m.furia - carga) > 0.02 or (carga >= 1.0 and antes < 1.0): m.furia = carga
		"astarco":
			if m.savia != int(carga * 8.0): m.savia = int(carga * 8.0)
		"lumisan":
			for h in _d.habilidades:
				if CANTOS.has(str(h.id)): m.recarga(StringName(str(h.id)), 1.0 - float(_espera.get(h.id, 0.0)) / float(h.espera))      # sus branquias dicen cuál canto tiene listo
		"cromante":
			for k in 3:
				if carga >= (k + 1) / 3.0 and antes < (k + 1) / 3.0: m.prende([&"fuego", &"hielo", &"rayo"][k])


# ------------------------------------------------------------------ llegó un golpe
func _pega(ataque: StringName, donde: Vector3, quien: Variant, parte: int) -> void:
	if ajena or guardada: return
	var a := Catalogo.ataque(id, str(ataque))
	if a.is_empty(): return
	match str(ataque):
		"provocacion", "escudo", "interceptar": _protege(a)
		"manantial_arcano":
			_canto("canto_verde", a)
			return
	var r := Catalogo.radio(a, parte)
	var p := Catalogo.pct(a, parte)
	var a_quienes: Array[Node3D] = []
	if str(ataque) == "provocacion": return
	if r > 0.0: a_quienes = _enemigos_en(donde, r)
	else:
		var q := _de_verdad(quien)
		if q == null: q = presa
		if q != null and _se_puede(q): a_quienes = [q]
	for o in a_quienes: _dana(o, p, a, parte)


## Lo que vale su dueño pegando: su ataque medio o su poder, el que sea mayor.
func fuerza() -> float:
	if _ahora() > _t_fuerza:
		_t_fuerza = _ahora() + 1.0
		var pr: Variant = dueno.get("progreso")
		if pr != null:
			var v: Dictionary = pr.valores()
			_fuerza = maxf((float(v.ataque_min) + float(v.ataque_max)) * 0.5, float(v.poder))
	return _fuerza


func _dana(o: Node3D, p: float, a: Dictionary, parte: int) -> void:
	var n := fuerza() * p / 100.0 * randf_range(0.92, 1.08)
	var est := Estados.si_hay(o)
	if est != null: n *= est.mult_danio_recibido()
	var de_red := _es_jugador(o)
	var elem := str(a.get("elemento", _d.get("elemento", "") if str(a.id) != str(_d.basico.id) else ""))
	if not de_red: n *= Elementos.multiplicador(elem, Elementos.de_objetivo(o))
	var final := maxi(1, int(round(n)))
	if p > 0.0:
		if de_red: Red.golpe_mascota(str(o.id), final, str(a.id))
		else:
			Red.es_de_mascota = true                         # cuenta para derrotarlo, no para el premio al que más pegó
			Red.mascota_provoca = str(a.id) == "provocacion"
			Numero.de_mascota = Catalogo.color(id).lerp(Color.WHITE, 0.35)      # se distingue de los de su dueño
			o.recibir_golpe(final)
			Numero.de_mascota = Color(0, 0, 0, 0)
			Red.es_de_mascota = false
			Red.mascota_provoca = false
		dio.emit(str(a.id), o, final)
	for e in a.get("estados", []):
		if e.has("parte") and int(e.parte) != parte: continue
		_estado(o, str(e.tipo), float(e.s), float(e.get("valor", 0)), de_red)


func _estado(o: Node3D, tipo: String, s: float, valor: float, de_red: bool) -> void:
	if not is_instance_valid(o) or o.get("ko") == true: return
	if CONTROL.has(tipo):
		if de_red:
			if _ahora() - float(_ultimo_control.get(o, -99.0)) < float(_reglas.get("control_jugador_cada", 8)): return
			_ultimo_control[o] = _ahora()
			s *= float(_reglas.get("control_jugador", 0.6))
		elif o.get("datos") is Dictionary and str(o.datos.get("rango", "normal")) == "jefe": s *= float(_reglas.get("control_jefe", 0.5))
	if tipo in ["quemado", "veneno"]: valor = valor / 100.0 * fuerza()
	var e := Estados.de(o)
	if e == null: return
	var ya: bool = e._visual.has(tipo)
	e.aplicar(tipo, s, valor, m.global_position, dueno)
	if tipo == "marcado" and not ya: e._quitar_visual(tipo)      # la marca de la mascota ya se dibuja sola: con la cruz de las habilidades encima no se vería nada


static func _es_jugador(o: Node) -> bool: return o.has_method("es_jugador_red") and o.es_jugador_red()


# ------------------------------------------------------------------ Bastionte: provocar y cubrir
func _provocables(r: float) -> Array:
	return _enemigos_en(m.global_position, r).filter(func(o: Node3D) -> bool:
		return o.has_method("aplicar_red") and not (o.get("_kit") != null and str(o.datos.get("rango", "normal")) != "normal"))      # a los jefes con cuerpo propio no: agarran y llevan a su víctima


func _protege(a: Dictionary) -> void:
	if a.has("escudo"):
		var c := Catalogo.color(id)
		Estados.de(dueno).escudo(dueno.vida_max() * float(a.escudo) / 100.0, float(a.dura), Color(1.0, 0.84, 0.45, 0.13), c.lerp(Color(1.0, 0.88, 0.55), 0.45))
	if str(a.id) == "interceptar": return
	_provoca_hasta = _ahora() + 0.8
	_aguanta = maxf(_aguanta, dueno.vida_max() * float(a.get("aguante", 60)) / 100.0)
	if _senuelo == null:
		_senuelo = Senuelo.new()
		_senuelo.de = self
		add_child(_senuelo)
	_senuelo.global_position = m.global_position
	for o in _provocables(float(a.radio)):
		_dana(o, 2.0, {"id": str(a.id)}, 0)                 # apenas un toque: así el monstruo que seguía a otro pasa a ser cosa de su dueño
	_toma(float(a.radio), float(a.dura))


func _toma(r: float, s: float) -> void:
	for o in _provocables(r):
		if o.get("replica") == true or o.get("jugador") != dueno: continue
		o.jugador = _senuelo
		if o._estado != "caza": o._empezar_caza()
		_provocados.append([o, _ahora() + s])
		Kit.texto(get_tree().current_scene, o.global_position + Vector3(0, float(o.datos.get("alto", 1.5)) + 0.7, 0), "!", Color(1.0, 0.35, 0.25), 72, 0.8)


func _libera(solo_vencidos := false) -> void:
	for q in _provocados.duplicate():
		if solo_vencidos and is_instance_valid(q[0]) and _ahora() < float(q[1]) and q[0].get("_estado") != "ko": continue
		if is_instance_valid(q[0]) and is_instance_valid(dueno) and q[0].jugador == _senuelo: q[0].jugador = dueno
		_provocados.erase(q)


## Un golpe de los que provocó.
func aguanta_golpe(n: int, quien: Node) -> void:
	Red.aguanto_mascota = Engine.get_process_frames()       # aguantar con la mascota tampoco da el premio al que más aguantó
	_aguanta -= n
	var hacia := ((quien as Node3D).global_position - m.global_position).normalized() if quien is Node3D else m.global_basis.z.normalized()
	m.golpe_en(m.global_position + Vector3(0, 0.7, 0) + hacia * 0.7)
	if m.has_method("suena"): m.suena(&"recibe_dano", 0.45)
	if _aguanta <= 0.0 and atacando() and str(_haciendo.get("id", "")) == str(_d.fuerte.id): _aguanta = 1.0      # levantando la muralla no lo tumban: sería pedirla y que no salga
	if _aguanta <= 0.0 and _mareada <= 0.0:
		_libera()
		_suelta_presa()
		_mareada = 2.6
		m.anima(&"aturdido", 0.1)
	elif _clip() in [_quieto, &"caminar", &"correr"]: m.anima(&"recibir_golpe", 0.06)


# ------------------------------------------------------------------ Lumisán: cantar
func _provoca_y_canta(dt: float) -> void:
	if _senuelo != null: _senuelo.global_position = m.global_position
	if not _provocados.is_empty(): _libera(true)
	if _ahora() < _provoca_hasta and _haciendo.has("radio"): _toma(float(_haciendo.radio), float(_haciendo.get("dura", 4.0)))
	if _canta.is_empty(): return
	_canta.queda = float(_canta.queda) - dt
	_cantos.set_recipients(_adentro(float(_canta.h.radio)))
	if float(_canta.queda) <= 0.0: _canta = {}


## Quiénes reciben el canto: su dueño primero y después los de su grupo, los más cercanos, hasta tres.
func _adentro(r: float) -> Array:
	var l := []
	var c := m.global_position
	if ((dueno.global_position - c) * Vector3(1, 0, 1)).length() <= r: l.append(dueno)
	if ajena: return l
	var ids := []
	var pa: Variant = Red.social_actual.get("party", {})
	if pa is Dictionary:
		for q in pa.get("miembros", []): ids.append(str(q.get("id", "")))
	var otros := get_tree().get_nodes_in_group("aliado_combate").filter(func(o: Node) -> bool:
		return o is Node3D and o.get("ko") != true and ids.has(str(o.get("id"))) and ((o.global_position - c) * Vector3(1, 0, 1)).length() <= r)
	otros.sort_custom(func(x: Node3D, y: Node3D) -> bool: return x.global_position.distance_to(c) < y.global_position.distance_to(c))
	return (l + otros).slice(0, 3)


func _falta_vida(menos_de: float, r: float) -> bool:
	for q in _adentro(r):
		var total := float(q.vida_max()) if q.has_method("vida_max") else float(q.get("vm"))
		if float(q.vida) >= 0.0 and float(q.vida) < total * menos_de / 100.0: return true
	return false


func _canto(cual: String, h: Dictionary) -> void:
	if _cantos == null:
		_cantos = load(RUTA_CANTOS).new()
		_cantos.calidad = _calidad
		get_parent().add_child(_cantos)
		_cantos.singer = m.boca
		_cantos.ground_height = _suelo
		_cantos.compas.connect(_pulso)
	_canta = {"h": h, "cual": cual, "queda": float(h.get("dura", 6.0))}
	_cantos.start_song(StringName(cual), m, float(h.radio), float(h.get("dura", 6.0)))
	m.cantar(StringName(cual), float(h.get("dura", 6.0)))
	m.suena(StringName(cual), 0.62)
	_entre = 1.2
	if h.has("cura"): _llega(float(h.cura), 0.0, 0.0, bool(h.get("limpia", false)))
	if h.has("velocidad"): _llega(0.0, 0.0, float(h.velocidad))


func _pulso(n: int) -> void:
	if _canta.is_empty(): return
	var h: Dictionary = _canta.h
	_llega(float(h.get("cura_s", 0)), float(h.get("mana_s", 0)), float(h.get("velocidad", 0)), false, n)


## Le llega a cada uno de los que están adentro. A mi dueño se lo doy yo; a los de su grupo se los manda el servidor (mascotas.lua).
func _llega(cura: float, mana: float, velocidad: float, limpia := false, n := 0) -> void:
	var l := _adentro(float(_canta.h.radio))
	for q in l:
		_cantos.pulse_at(q.global_position, q)
		if q == dueno and not ajena: recibe_canto(dueno, cura, mana, velocidad, limpia)
	if not l.is_empty(): m.suena(StringName("pulso_" + {"canto_verde": "verde", "canto_azul": "azul", "canto_morado": "morado"}[_canta.cual]), 0.5)
	if ajena: return
	var de_red := l.filter(func(q: Node) -> bool: return q != dueno).map(func(q: Node) -> String: return str(q.id))
	if not de_red.is_empty(): Red.canto_mascota(str(_canta.h.id), n, de_red)


## Lo que hace un canto en el jugador de este juego.
static func recibe_canto(j: Node3D, cura: float, mana: float, velocidad: float, limpia: bool) -> void:
	if j == null or j.get("ko") == true: return
	if cura > 0.0 and j.vida >= 0.0 and j.vida < j.vida_max():
		var n := maxi(1, int(round(j.vida_max() * cura / 100.0)))
		j.curar(n)
		Kit.texto(j.get_tree().current_scene, j.global_position + Vector3(randf_range(-0.3, 0.3), 2.3, 0), "+%d" % n, Color(0.5, 1.0, 0.5), 52 if cura >= 4.0 else 36)
	var lan: Variant = j.get("lanzador")
	if lan == null: return
	if mana > 0.0 and lan.mana >= 0.0 and lan.mana < lan.mana_max():
		var n := maxi(1, int(round(lan.mana_max() * mana / 100.0)))
		lan.mana = minf(lan.mana_max(), lan.mana + n)
		lan.mana_cambiado.emit(int(lan.mana), int(lan.mana_max()))
		Kit.texto(j.get_tree().current_scene, j.global_position + Vector3(randf_range(-0.3, 0.3), 2.3, 0), "+%d" % n, Color(0.45, 0.75, 1.0), 36)
	if velocidad > 0.0 and lan.mejora_valor("velocidad") <= velocidad: lan.mejoras["velocidad"] = {"valor": velocidad, "hasta": Time.get_ticks_msec() / 1000.0 + 1.25}
	if limpia:
		var e := Estados.si_hay(j)
		if e != null: e.quitar_malos()


func _calla() -> void:
	_canta = {}
	if _cantos != null: _cantos.stop_song()
	if m != null and m.has_method("callar"): m.callar()


# ------------------------------------------------------------------ la de otro jugador
## Su dueño avisó: empezó este ataque contra este (null si no se lo ve).
func repite(cual: String, contra_quien: Node3D) -> void:
	var h := Catalogo.ataque(id, cual)
	if not ajena or h.is_empty() or guardada or m == null: return
	if contra_quien != null: contra(contra_quien)
	if presa == null and float(h.get("max", 2)) < 90.0: return
	match id:                                               # que se le vea juntado lo que va a gastar
		"zarpamiel": if cual == "furia": m.furia = 1.0
		"astarco": if cual == "primavera": m.savia = 8
	_usa(h)
	if cual == "manantial_arcano": get_tree().create_timer(1.12).timeout.connect(func() -> void: if is_instance_valid(self) and not guardada: _canto("canto_verde", h))


func _exit_tree() -> void:
	_libera()
	if is_instance_valid(_cantos): _cantos.queue_free()
