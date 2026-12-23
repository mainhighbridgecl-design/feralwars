extends Node3D
## Ardilla bellotera (Nv 3), la que todos farmean al empezar ("kit": "ardilla_bellotera" en monstruos.json). Va de hija del
## monstruo (monstruo3d.gd) y la hace un personaje: elige y mezcla sus animaciones, reacciona a lo que pasa y lanza sus ataques.
##
## En calma (no es agresiva) pasea a saltitos y cada tanto hace una de sus gracias: roe, le hace cariño a su bellota, la entierra y se
## arrepiente, busca en la cola, se le para la mariquita en la nariz. A veces está durmiendo, sobre todo de noche: si te acercas se
## despierta de un salto. Te sigue con la mirada, y si te arrimas mucho desconfía: te clava los ojos, retrocede apuntándote o se
## esconde (y se le ve la cola). Si pasa cerca el Ratón ladrón (el del cartel de «Se busca» que lleva en la cola), abraza su bellota y no
## le saca los ojos de encima. Si a una le pegan, las de al lado se asustan; si te ganan, bailan todas al mismo compás.
## Peleando:
##   bellotazo    el golpe normal (lo maneja monstruo3d.gd con su aviso): gira y pega con la cola como martillo
##   resorterazo  de lejos: apunta casi un segundo y dispara una bellota
##   rafaga       de lejos: se llena los cachetes y escupe seis seguidas
##   coletazo     de cerca, sobre todo si la atacan por atrás: barre un círculo y empuja
##   rueda        de lejos: marca por dónde va a pasar y rueda hecha una bola (derriba)
##   lluvia       bajo el 65 % de vida: sacude la cola, marca dónde caen cinco bellotas... y la última le cae a ella
##   aleta        bajo el 60 % de vida: se entierra y la cola viene hacia ti como aleta de tiburón; sale de un salto y pega.
##                Si le pegas a la cola mientras viene, sale antes de tiempo y no pega
##   voltereta    de cerca: se tira para atrás dando una vuelta y dispara
##   escudo       si le pegan seguido: se tapa con la cola y recibe menos daño
## Todo lo que pega se ve venir con tiempo de salir caminando. Solo decide y daña en el juego que maneja al monstruo; en los de los demás se
## la ve hacer los mismos ataques contra ese jugador (acto_red), y caminar, hacer sus gracias y mirar por su cuenta.
## Los segundos de cada cosa son los de las animaciones (herramientas/ardilla_clips.py). Cada animación con sonido tiene su .ogg calzado
## (juego/audio/efectos/ardilla_<animación>.ogg): va a la misma velocidad que la animación, así nunca se desfasan.

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")
const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const FACETADO := preload("res://juego3d/materiales/facetado.gdshader")
## Lo mismo sirve para el Mapache Chatarrero ("kit": "mapache"): mismo esqueleto y animaciones, sus sueltas en arte3d/monstruos/mapache/
## y su voz en juego/audio/efectos/mapache_*.ogg. preparar() elige las rutas según el kit.
var SUELTAS := "res://arte3d/monstruos/ardilla_bellotera/%s.glb"
var VOZ := "res://juego/audio/efectos/ardilla_%s.ogg"
var _pre := "ardilla_"
const VOL := -3.5                    # para que suene a la par de los demás monstruos
const LADRON := "raton_ladron"

const AVISO := Color(1.0, 0.40, 0.10, 1.0)

## ataque: [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"resorterazo": [2.2, 7.5, 5.0, 3.0, 1.0],
	"rafaga": [1.9, 6.0, 12.0, 2.0, 0.9],
	"coletazo": [0.0, 1.7, 8.0, 1.6, 1.0],
	"rueda": [2.6, 6.0, 9.0, 2.4, 1.0],
	"lluvia": [0.0, 6.5, 16.0, 2.2, 0.65],
	"aleta": [0.0, 7.0, 18.0, 2.4, 0.6],
	"voltereta": [0.0, 1.5, 9.0, 1.2, 0.95],
	"escudo": [0.0, 0.0, 13.0, 0.0, 1.0],              # no lo elige la caza: sale cuando le pegan seguido
	"susto": [0.0, 0.0, 6.0, 0.0, 1.0],
	"caida": [0.0, 0.0, 9.0, 0.0, 1.0],
	"tumbada": [0.0, 0.0, 0.0, 0.0, 1.0],
}
const CLIPS := {
	"resorterazo": "Resorterazo", "rafaga": "Rafaga", "coletazo": "Coletazo", "rueda": "Rueda", "lluvia": "Lluvia",
	"aleta": "Se_esconde", "voltereta": "Voltereta", "escudo": "Escudo", "susto": "Te_vio", "caida": "Golpe_fuerte", "tumbada": "Golpe_fuerte",
}
## Segundos en que, mientras lo hace, no se la puede llevar otro jugador (los que no están son reacciones: no la retienen).
const RETIENE := {"resorterazo": 2.2, "rafaga": 3.0, "coletazo": 1.7, "rueda": 2.4, "lluvia": 3.2, "aleta": 4.4, "voltereta": 1.0, "escudo": 2.9}
## Sus gracias en calma: cuánto dura y qué tan seguido la elige.
const GRACIAS := {
	"Vigila": [3.7, 2.0], "Roe": [4.4, 2.2], "Carino": [3.6, 2.0], "Esconde": [6.9, 1.4], "Mariquita": [5.0, 1.6], "Despensa": [4.1, 1.8],
	"Rie": [2.7, 0.0], "Duerme": [24.0, 0.5], "Te_vio": [1.8, 0.0], "Retrocede": [1.5, 0.0], "Se_esconde": [2.9, 0.0], "Sale": [1.65, 0.0], "Baila": [8.4, 0.0],
}
## A qué velocidad (bloques/s) calza el paso de cada animación con el suelo.
const V_CAMINA := 0.95
const V_CORRE := 2.28

var m: Node3D = null
var modelo: Node3D = null
var anim: AnimationPlayer = null
var esq: Skeleton3D = null
var mat: ShaderMaterial = null
var voz := {"herido": [""], "alerta": [""], "muere": [""]}      # sin los gruñidos de los demás: cada animación trae su sonido
var cae_sola := true                 # estados.gd no la tumba de lado ni le pone estrellitas: tiene sus animaciones
var _calidad := 1
var _hueso := {}                     # nombre -> índice en el esqueleto
var _pieles := {}                    # «Piel» de cerca, «PielMedia», «PielBaja» de lejos
var _piel := ""

var _ataque := ""                    # el que está haciendo ("" = ninguno)
var _fase := ""
var _t := 0.0                        # segundos de su animación
var _t0 := 0.0                       # lo mismo, en el cuadro anterior
var _ritmo := 1.0                    # a qué velocidad va (menos de 1 = se prepara más lento)
var _tono := 1.0                     # cada ardilla va un poco más rápido o más lento, y con la voz más aguda o más grave
var _espera := {}                    # ataque -> segundos que faltan para poder repetirlo
var _pausa := 1.0                    # respiro entre un especial y otro
var _ultimo := ""
var _bel := -1.0                     # segundos del bellotazo en curso (< 0: ninguno)
var _duele := 0.0                    # segundos que le quedan de quejarse
var _proximo_dolor := 0.0
var _seguidos := []                  # cuándo le pegaron las últimas veces
var _pego := false                   # este ataque ya le pegó al jugador
var _desde := Vector3.ZERO
var _hasta := Vector3.ZERO
var _dir := Vector3.FORWARD
var _marcas: Array[Vector3] = []
var _azar := RandomNumberGenerator.new()      # el de las cosas que tienen que caer en el mismo lugar en todos los juegos
var _acto_en := -99.0                # en las copias: cuándo avisaron el último ataque

var _gracia := ""                    # lo que hace en calma ("" = nada)
var _tg := 0.0
var _dura := 0.0
var _siguen := []                    # gracias que vienen pegadas a esta
var _te_mira := false                # esta gracia es para alguien: se da vuelta hacia él
var _objetivo: Node3D = null         # para quién es, si no es para el jugador (el Ratón ladrón)
var _t_ladron := 1.0                 # cada cuánto se fija si anda cerca
var _muda := false                   # baila con la música de otra
var _descanso := 3.0
var _ultima_gracia := ""
var _desconfia := 0.0                # segundos hasta poder volver a desconfiar del que se acerca
var _cerca := 0.0                    # hace cuánto que hay alguien encima mientras duerme
var _susto_en := -1.0                # se asusta por algo que le pasó a una vecina

var _estado_antes := "paseo"
var _vida_antes := 0.0
var _gano := false
var _peleo := -99.0                  # cuándo peleó por última vez
var _muerta := -1.0
var _estatua := false
var _reloj := 0.0
var _v := 0.0
var _antes := Vector3.ZERO

var _atenta := 0.0                   # cuánto está mirando al jugador (0..1)
var _yaw := 0.0
var _pitch := 0.0
var _ojo := Vector2.ZERO
var _lejos := 6.0                    # distancia a la cámara
var _paso := 0.0                     # cada cuánto se mueve la animación (0 = todos los cuadros)
var _acum := 0.0
var _limpia := 0.0                   # segundos que le quedan de devolver a su reposo lo que la animación nueva no usa
var _t_nivel := 0.0
var _dia := -1.0                     # 0 de noche .. 1 de día
var _pantalla: VisibleOnScreenNotifier3D = null
var _voz: AudioStreamPlayer3D = null


func preparar(monstruo: Node3D, kit: String) -> void:
	m = monstruo
	if kit != "" and kit != "ardilla_bellotera":
		SUELTAS = "res://arte3d/monstruos/" + kit + "/%s.glb"
		VOZ = "res://juego/audio/efectos/" + kit + "_%s.ogg"
		_pre = kit + "_"
	name = "Especial"
	_tono = randf_range(0.95, 1.07)
	_descanso = randf_range(0.5, 7.0)
	for k in ATAQUES:
		_espera[k] = 0.0 if k in ["susto", "caida", "tumbada"] else randf_range(0.0, 2.0)


func _ready() -> void:
	_calidad = int(m.calidad_actual)
	_antes = m.global_position
	_vida_antes = float(m.vida)
	_montar()
	_malla("bellota")                                        # que no se carguen en pleno disparo
	_malla("estrella")
	if anim == null:
		return
	if m.renacido:                                           # reapareció: estaba escondida detrás de su cola
		_empezar_gracia("Sale", 0.0)
	elif not m.replica and m._estado == "paseo" and randf() < (0.45 if _es_de_noche() else 0.10):
		_empezar_gracia("Duerme", 0.0)
		_tg = randf() * 4.0


## Busca el esqueleto y las animaciones del modelo.
func _montar() -> void:
	modelo = m._modelo
	mat = m._mat
	anim = modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var lista := modelo.find_children("*", "Skeleton3D", true, false)
	esq = lista[0] as Skeleton3D if not lista.is_empty() else null
	if anim == null or esq == null:
		push_warning("Ardilla bellotera: el modelo no trae esqueleto o animaciones")
		return
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL      # la mueve _animar, a su ritmo
	_hueso.clear()
	for i in esq.get_bone_count():
		_hueso[esq.get_bone_name(i)] = i
	_ver_sueltos()
	_pieles.clear()
	_piel = ""
	for q in modelo.find_children("Piel*", "MeshInstance3D", true, false):
		(q as MeshInstance3D).extra_cull_margin = 2.5
		_pieles[str(q.name)] = q
	if _pantalla == null:
		_pantalla = VisibleOnScreenNotifier3D.new()
		_pantalla.aabb = AABB(Vector3(-1.3, -0.3, -1.3), Vector3(2.6, 2.4, 2.6))
		add_child(_pantalla)
	_dia = -1.0
	_poner("Idle", 0.0)
	anim.seek(randf() * 4.0, true)
	poner_calidad(_calidad)


func poner_calidad(n: int) -> void:
	_calidad = n
	_t_nivel = 0.0
	if esq != null:
		_nivel()


## Cuánto detalle y cuántos cuadros por segundo, según qué tan lejos está y si se ve: puede haber quince a la vez.
func _nivel() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	_lejos = cam.global_position.distance_to(m.global_position) if cam != null else 6.0
	var corte: Array = [[8.5, 17.0], [7.5, 15.0], [0.0, 11.0], [0.0, 0.0]][clampi(_calidad, 0, 3)]
	var margen := 0.8 if _piel == "PielMedia" else 0.0      # para que no salte de una a otra en el borde
	var quiere := "PielBaja"
	if _lejos < float(corte[0]) - margen:
		quiere = "Piel"
	elif _lejos < float(corte[1]) + margen:
		quiere = "PielMedia"
	if quiere != _piel and _pieles.has(quiere):
		_piel = quiere
		for k in _pieles:
			(_pieles[k] as MeshInstance3D).visible = k == quiere
	_paso = 0.0 if _lejos < 10.0 else (1.0 / 24.0 if _lejos < 18.0 else (1.0 / 12.0 if _lejos < 30.0 else 1.0 / 6.0))
	if _calidad >= 3:
		_paso = maxf(_paso, 1.0 / 20.0)
	if _pantalla != null and not _pantalla.is_on_screen() and DisplayServer.get_name() != "headless":
		_paso = maxf(_paso, 0.2)
	var dia := float(Engine.get_meta("dia", 1.0))          # de día le rebota mucha luz del suelo: así no se apaga bajo los árboles
	if absf(dia - _dia) > 0.02:
		_dia = dia
		mat.set_shader_parameter("fuerza_rebote", lerpf(0.30, 1.1, dia))
		mat.set_shader_parameter("fuerza_rim", lerpf(0.20, 0.42, dia))


func _es_de_noche() -> bool:
	return bool(Engine.get_meta("noche", false))


# ------------------------------------------------------------------ lo que le pregunta monstruo3d.gd

func ocupado() -> bool:
	return _ataque != "" or _gracia != "" or _duele > 0.0


## ¿Está en uno de sus ataques? (en las copias, mientras dura la mueve él y no la red)
func en_acto() -> bool:
	return _ataque != ""


## El juego que la maneja empezó este ataque ("" = se lo cortaron): acá hace lo mismo, contra ese jugador y sin tocar al que mira.
func acto_red(cual: String, p: Array) -> void:
	_acto_en = _reloj
	if cual == "":
		_cortar()
		return
	if anim == null or not ATAQUES.has(cual) or p.size() < 6 or _estatua or _muerta >= 0.0 or not m.puede_atacar_estados:
		return
	_tono = clampf(float(p[0]), 0.9, 1.1)                    # la misma velocidad que allá: si no, termina a destiempo
	_azar.seed = int(p[1])
	_hasta = Vector3(float(p[4]), 0, float(p[5]))
	_hasta.y = _suelo(_hasta)
	_arrancar(cual, Vector3(float(p[2]), 0, float(p[3])))
	_antes = m.global_position


## La caza pregunta si conviene un especial ahora. true = empezó uno.
func intentar(dist: float) -> bool:
	if ocupado() or _pausa > 0.0 or _bel >= 0.0 or anim == null or m.replica or not m.puede_mover_estados or not m.puede_atacar_estados:
		return false
	var j := _jugador()
	if j == null or absf(j.global_position.y - m.global_position.y) > 3.0:
		return false
	var opciones := []
	var total := 0.0
	var vida: float = float(m.vida) / maxf(1.0, float(m.vida_max))
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		var peso := float(a[3])
		if peso <= 0.0 or float(_espera[k]) > 0.0 or dist < float(a[0]) or dist > float(a[1]) or vida > float(a[4]) or k == _ultimo:
			continue
		if k == "coletazo" and _por_atras(j):
			peso *= 4.0
		opciones.append([k, peso])
		total += peso
	if dist < 1.6 and randf() < 0.55:                       # de cerca pelea sobre todo a bellotazos
		return false
	while not opciones.is_empty():
		var tiro := randf() * total
		var cual := 0
		for i in opciones.size():
			tiro -= float(opciones[i][1])
			if tiro <= 0.0:
				cual = i
				break
		if _empezar(str(opciones[cual][0])):
			return true
		total -= float(opciones[cual][1])                 # no pudo (no hay lugar para rodar o saltar): prueba otro
		opciones.remove_at(cual)
	return false


const BELLOTAZO_GOLPE := 0.60

## monstruo3d.gd empieza su golpe normal: el bellotazo, con más aviso que los demás (el contacto llega a los 0,55 s).
func al_atacar(_contacto: float) -> void:
	if anim == null:
		return
	m._dur_telegr = 1.0
	_bel = 0.0
	_ritmo = BELLOTAZO_GOLPE / (float(m.CONTACTO) * float(m._dur_telegr)) / _tono
	_poner("Bellotazo", 0.08, _ritmo)
	_suena("Bellotazo", -2.0)


## El bellotazo alcanzó al jugador.
func golpe_visual(objetivo: Vector3) -> void:
	_estrella(objetivo + Vector3(0, 1.0, 0), 1.5)
	_son("cola", objetivo, 0.0)
	_sacudir(0.05, 0.15)


## Le van a pegar: tapada con la cola recibe menos; si le pegan seguido, se tapa. Devuelve el daño que pasa.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if _ataque == "escudo" and _t > 0.18 and _t < 2.16:
		var j: Node3D = m.jugador
		var de := (j.global_position - m.global_position) if j != null and is_instance_valid(j) else _frente()
		var p := m.global_position + Vector3(0, 0.95, 0) + _plano(de).normalized() * 0.35
		_estrella(p, 0.9)
		_son("tapa", p, 0.0)
		Kit.texto(_mundo(), p + Vector3(0, 0.35, 0), "¡Tapada!", Color(1.0, 0.86, 0.5), 34, 0.6)
		return maxi(1, int(danio * 0.3))
	if danio >= 0.03 * float(m.vida_max):                   # las quemaduras y venenos no cuentan
		_seguidos.append(_reloj)
	while not _seguidos.is_empty() and _reloj - float(_seguidos[0]) > 2.4:
		_seguidos.pop_front()
	if danio < 0.3 * float(m.vida_max) and _seguidos.size() >= 3 and float(_espera["escudo"]) <= 0.0 and _ataque == "" and _bel < 0.0 and m._estado == "caza" and not m.replica \
			and m.puede_atacar_estados and float(m.vida) - danio > 0.0 and randf() < 0.65:
		_empezar("escudo")
	return danio


# ------------------------------------------------------------------ ayudas

## A quién le hace lo que está haciendo: el jugador de este juego o, si al monstruo lo maneja otro y están peleando, ese otro.
func _jugador() -> Node3D:
	var j: Node3D = m.victima()
	if j == null or not is_instance_valid(j) or j.get("ko") == true or j.get("invisible") == true:
		return null
	return j


func _dist_jugador() -> float:
	var j := _jugador()
	return _plano(j.global_position - m.global_position).length() if j != null else INF


func _mundo() -> Node:
	return m.get_parent() if m.get_parent() != null else m


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


func _suelo(p: Vector3) -> float:
	return float(m.mundo.superficie(m.mundo.celda_de(p)))


func _en_suelo(p: Vector3) -> Vector3:
	return Vector3(p.x, _suelo(p) + 0.06, p.z)


func _celda_ok(p: Vector3, desde: Vector3) -> bool:
	var c: Vector2i = m.mundo.celda_de(p)
	if m.mundo.es_agua_o_lava(c) or _plano(p - m.origen).length() > float(m.LARGO_CORREA):
		return false
	return absf(float(m.mundo.superficie(c)) - float(m.mundo.superficie(m.mundo.celda_de(desde)))) <= float(m.SUBE_MAX)


## Se corre hacia `p` si se puede pisar. false = no pudo.
func _mover(p: Vector3, delta: float) -> bool:
	if not _celda_ok(p, m.global_position):
		return false
	p.y = lerpf(m.global_position.y, _suelo(p), clampf(14.0 * delta, 0.0, 1.0))
	m.global_position = p
	return true


func _por_atras(j: Node3D) -> bool:
	var d := _plano(j.global_position - m.global_position)
	return d.length() > 0.2 and d.normalized().dot(_frente()) < 0.2


## Hacia dónde mira el cuerpo de verdad (el giro es suave).
func _frente() -> Vector3:
	return Vector3(sin(modelo.rotation.y), 0, cos(modelo.rotation.y))


func _mirar_jugador() -> void:
	var j := _jugador()
	if j != null:
		m._mirar(_plano(j.global_position - m.global_position))


## De quién se cuida ahora: del ladrón, si es por él, o del jugador.
func _de_quien() -> Node3D:
	return _objetivo if _objetivo != null and is_instance_valid(_objetivo) else _jugador()


## Un punto medido en el cuerpo (x al costado, y arriba, z adelante), en el mundo.
func _en(p: Vector3) -> Vector3:
	return modelo.global_transform * p


## Dónde está un hueso ahora mismo (en el mundo).
func _h(nombre: String) -> Transform3D:
	return esq.global_transform * esq.get_bone_global_pose(int(_hueso.get(nombre, 0)))


func _poner(clip: String, mezcla := 0.15, rapidez := 1.0) -> void:
	if not anim.has_animation(clip):
		return
	anim.speed_scale = rapidez * _tono
	if anim.current_animation == clip and anim.get_animation(clip).loop_mode != Animation.LOOP_NONE:
		return
	if anim.current_animation == clip:
		anim.stop(true)
	anim.play(clip, mezcla)
	_limpia = mezcla + 0.1


## Qué huesos no nombra cada animación (y otras sí): las estrellas, los ojos en X, la bandera... Si no se devuelven a su reposo al cambiar
## de animación, se quedan como los dejó la anterior. (El modo «deterministic» de Godot lo hace solo, pero mete la pose de reposo en cada mezcla.)
static var _sueltos_de := {}                         # uno por especie (ardilla, mapache): sus esqueletos pueden no ser iguales
var _sueltos := {}

func _ver_sueltos() -> void:
	if _sueltos_de.has(_pre):
		_sueltos = _sueltos_de[_pre]
		return
	_sueltos_de[_pre] = _sueltos
	var usa := {}
	var todos := {}
	for c in anim.get_animation_list():
		var a := anim.get_animation(c)
		var suyos := {}
		for i in a.get_track_count():
			var k := [int(_hueso.get(String(a.track_get_path(i).get_concatenated_subnames()), -1)), a.track_get_type(i)]
			if int(k[0]) >= 0:
				suyos[k] = true
				todos[k] = true
		usa[str(c)] = suyos
	for c in usa:
		var faltan := []
		for k in todos:
			if not usa[c].has(k):
				faltan.append(k)
		_sueltos[c] = faltan


func _a_reposo() -> void:
	for k in _sueltos.get(anim.current_animation, []):
		var i: int = k[0]
		var r := esq.get_bone_rest(i)
		match int(k[1]):
			Animation.TYPE_POSITION_3D:
				esq.set_bone_pose_position(i, r.origin)
			Animation.TYPE_ROTATION_3D:
				esq.set_bone_pose_rotation(i, r.basis.get_rotation_quaternion())
			Animation.TYPE_SCALE_3D:
				esq.set_bone_pose_scale(i, r.basis.get_scale())


func _pasa(s: float) -> bool:
	return _t0 < s and _t >= s


## Cambia la velocidad del ataque en curso: la animación, su reloj y su sonido, juntos.
func _a_ritmo(r: float) -> void:
	_ritmo = r
	anim.speed_scale = r * _tono
	if _voz != null and _voz.playing:
		_voz.pitch_scale = maxf(0.05, r * _tono)


## Otra parte del mismo ataque: su reloj empieza de nuevo.
func _pasar_a(fase: String, clip: String, mezcla := 0.10, ritmo := 1.0) -> void:
	_fase = fase
	_t = -0.0001                                             # apenas antes de 0: así _pasa(0.0) avisa el primer cuadro
	_t0 = _t
	_ritmo = ritmo
	_poner(clip, mezcla, ritmo)


## Larga el sonido de una animación, calzado con ella. Una sola voz por ardilla: el nuevo corta al anterior.
func _suena(clip: String, db := -7.0) -> void:
	if _lejos > 26.0:
		return
	var ruta := VOZ % clip.to_lower()
	if not ResourceLoader.exists(ruta):
		return
	if _voz == null:
		_voz = AudioStreamPlayer3D.new()
		_voz.bus = "Efectos" if AudioServer.get_bus_index("Efectos") >= 0 else "Master"
		_voz.unit_size = 5.0
		_voz.max_distance = 30.0
		_voz.position.y = 0.6
		add_child(_voz)
	_voz.stream = load(ruta)
	_voz.volume_db = db + VOL
	_voz.pitch_scale = maxf(0.05, anim.speed_scale)
	_voz.play()


func _calla() -> void:
	if _voz != null and _voz.playing:
		_voz.stop()


## Un golpe suelto (ardilla_pega, ardilla_cae, ardilla_tapa, ardilla_cola...).
func _son(nombre: String, pos: Vector3, db := 0.0, tono := 1.0) -> void:
	Son.ef(_pre + nombre, pos, db, tono)


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 14.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Le quita vida al jugador (mult: veces su ataque) y le pone un estado. true = le dolió (no lo esquivó ni lo tapó un escudo).
func _danar(mult: float, estado := "", s := 0.0, valor := 0.0, desde := Vector3.INF) -> bool:
	var j := _jugador()
	if m.replica or j == null or not j.has_method("recibir_danio"):
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var base: float = float(m.datos["ataque"]) * mult * float(m.mult_danio_estados)
	var danio := maxi(1, int(round(randf_range(base * 0.9, base * 1.1))))
	var antes := float(j.get("vida"))                       # -1 = todavía no recibió ningún golpe
	j.recibir_danio(danio, m)
	if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
		Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	if estado != "" and j.get("ko") != true:
		var e := Estados.de(j)
		if e != null:
			e.aplicar(estado, s, valor, m.global_position if desde == Vector3.INF else desde, m)
	return float(j.get("vida")) < antes or (antes < 0.0 and float(j.get("vida")) >= 0.0)


## ¿Está el jugador dentro de ese círculo?
func _alcanza(centro: Vector3, r: float) -> bool:
	var j := _jugador()
	return j != null and _plano(j.global_position - centro).length() <= r and absf(j.global_position.y - centro.y) < 2.0


# ------------------------------------------------------------------ bellotas y estrellas sueltas

static var _mallas := {}
static var _mat_suelto: ShaderMaterial = null

func _malla(cual: String) -> Mesh:
	var ruta := SUELTAS % cual
	if not _mallas.has(ruta):
		var n: Node = (load(ruta) as PackedScene).instantiate()
		_mallas[ruta] = (n.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		n.free()
	return _mallas[ruta]


static func _material() -> ShaderMaterial:
	if _mat_suelto == null:
		_mat_suelto = ShaderMaterial.new()
		_mat_suelto.shader = FACETADO
	return _mat_suelto


## La estrella de los golpes: sale de un salto, gira y se va. Siempre mira a la cámara.
func _estrella(pos: Vector3, tam := 1.2, dur := 0.26) -> void:
	if _lejos > 30.0:
		return
	var a := Kit.animado(_mundo(), pos, dur)
	var mi := MeshInstance3D.new()
	mi.mesh = _malla("estrella")
	mi.material_override = _material()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.scale = Vector3.ONE * 0.01
	a.add_child(mi)
	var gira := randf() * TAU
	a.paso = func(n: Node3D, f: float, _dt: float) -> void:
		var cam := n.get_viewport().get_camera_3d()
		if cam == null:
			return
		var k := tam * (minf(1.0, f * 7.0) * (1.0 - smoothstep(0.55, 1.0, f)) + 0.12 * sin(f * PI)) + 0.001
		mi.global_transform = Transform3D(cam.global_basis.orthonormalized() * Basis(Vector3.BACK, gira + f * 1.4) * Basis().scaled(Vector3.ONE * k), n.global_position)


## Una bellota que vuela de verdad: pega si pasa cerca del jugador, rebota en él o en el piso y se va achicando.
class Bellota extends MeshInstance3D:
	var duena: WeakRef = null
	var vel := Vector3.ZERO
	var grav := 0.0
	var vida := 3.0
	var pega := true
	var mult := 1.0
	var radio := 0.5
	var sonido := "pega"
	var tam := 1.6
	var piso := -INF
	var eje := Vector3.RIGHT

	func _process(dt: float) -> void:
		vida -= dt
		if vida <= 0.0:
			queue_free()
			return
		vel.y -= grav * dt
		var antes := global_position
		var p := antes + vel * dt
		global_basis = (Basis(eje, 13.0 * dt) * global_basis.orthonormalized()).scaled(Vector3.ONE * tam * clampf(vida * 5.0, 0.01, 1.0))
		var o = duena.get_ref() if duena != null else null
		if o != null and is_instance_valid(o) and o.is_inside_tree():
			piso = o._suelo(p)
			if pega and o._bellota_llego(self, antes, p):
				rebota(Vector3(-vel.x * 0.18 + randf_range(-0.8, 0.8), 2.6, -vel.z * 0.18 + randf_range(-0.8, 0.8)))
				p = antes
		else:
			pega = false
		if p.y < piso + 0.07 and vel.y < 0.0:
			p.y = piso + 0.07
			if pega or vel.y < -2.0:
				if o != null and is_instance_valid(o) and o.is_inside_tree():
					o._son("cae", p, -8.0)
			rebota(Vector3(vel.x * 0.45, absf(vel.y) * 0.42, vel.z * 0.45))
		global_position = p

	func rebota(v: Vector3) -> void:
		vel = v
		grav = 14.0
		pega = false
		vida = minf(vida, 1.0)


func _tirar(desde: Vector3, vel: Vector3, mult: float, radio: float, tam := 1.6, grav := 0.0, sonido := "pega") -> Bellota:
	var b := Bellota.new()
	b.duena = weakref(self)
	b.mesh = _malla("bellota")
	b.material_override = _material()
	b.vel = vel
	b.mult = mult
	b.radio = radio
	b.tam = tam
	b.grav = grav
	b.sonido = sonido
	b.eje = Vector3(randf_range(-1, 1), randf_range(-0.3, 0.3), randf_range(-1, 1)).normalized()
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _calidad < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.scale = Vector3.ONE * tam
	b.position = desde
	_mundo().add_child(b)
	b.global_position = desde
	return b


## La llama cada bellota en vuelo: ¿pasó por el jugador en este cuadro?
func _bellota_llego(b: Bellota, a: Vector3, c: Vector3) -> bool:
	var j := _jugador()
	if j == null:
		return false
	var pecho := j.global_position + Vector3(0, 0.95, 0)
	var d := c - a
	var cerca := a + d * clampf((pecho - a).dot(d) / maxf(d.length_squared(), 0.0001), 0.0, 1.0)
	if _plano(pecho - cerca).length() > b.radio or absf(pecho.y - cerca.y) > 1.1:
		return false
	_estrella(cerca, 1.25 if b.sonido == "pega" else 0.85)
	_son(b.sonido, cerca, 0.0 if b.sonido == "pega" else -4.0)
	if _danar(b.mult):
		_pego = true
		if b.sonido == "pega":
			_sacudir(0.05, 0.14)
	return true


## Velocidad para que algo salga de `a` y llegue a `b` en `s` segundos con esa gravedad.
static func _tiro(a: Vector3, b: Vector3, s: float, grav: float) -> Vector3:
	return (b - a) / s + Vector3(0, 0.5 * grav * s, 0)


# ------------------------------------------------------------------ cada cuadro

func _process(delta: float) -> void:
	if m == null or not is_instance_valid(m) or m._modelo == null:
		return
	if modelo != m._modelo:
		_montar()
	if anim == null:
		return
	_reloj += delta
	_t_nivel -= delta
	if _t_nivel <= 0.0:
		_t_nivel = randf_range(0.18, 0.28)
		_nivel()
	_pausa = maxf(0.0, _pausa - delta)
	_desconfia = maxf(0.0, _desconfia - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	var paso := _plano(m.global_position - _antes).length() / maxf(delta, 0.001)
	_antes = m.global_position
	_v = lerpf(_v, minf(paso, 9.0), clampf(delta * 9.0, 0.0, 1.0))
	var e := Estados.si_hay(m)
	_mirar_lo_que_paso(e)
	if m._estado == "ko":
		_morir(delta)
	elif not _estatua:
		if _ataque != "":
			_t0 = _t
			_t += delta * _ritmo * _tono
			call("_" + _ataque, delta)
		elif _bel >= 0.0:
			_bellotazo(delta)
		elif e != null and e.tiene("aturdido"):
			_poner("Aturdida", 0.15)
		elif _duele > 0.0:
			_duele -= delta
		elif _gracia != "":
			_seguir_gracia(delta)
		elif m._estado == "paseo":
			_calma(delta)
		else:
			_andar()
	_animar(delta)


## La animación avanza a mano: así las que están lejos o fuera de la pantalla cuestan menos.
func _animar(delta: float) -> void:
	_acum += delta
	if _acum < _paso or _estatua:
		return
	var dt := _acum
	_acum = 0.0
	anim.advance(dt)
	if _limpia > 0.0:
		_limpia -= dt
		_a_reposo()
	if _lejos < 16.0:
		_mirada(dt)


## Qué cambió desde el cuadro anterior: le pegaron, empezó o terminó la pelea, la congelaron, ganó.
func _mirar_lo_que_paso(e: Estados) -> void:
	var estatua: bool = e != null and m._estado != "ko" and (e.tiene("congelado") or e.tiene("petrificado"))
	if estatua != _estatua:
		_estatua = estatua
		mat.set_shader_parameter("piedra", 1.0 if estatua and e.tiene("petrificado") else 0.0)
		if estatua:                                          # queda dura en la pose que tenía y pierde lo que estaba haciendo
			_interrumpir()
			_dejar_gracia()
			_bel = -1.0
			_duele = 0.0
			_calla()
	if m._estado == "ko":
		return
	var quito := _vida_antes - float(m.vida)
	_vida_antes = float(m.vida)
	if m._estado != _estado_antes:
		var era := _estado_antes
		_estado_antes = m._estado
		if m._estado == "caza":
			var dormia := _gracia == "Duerme"
			_dejar_gracia()
			if era != "caza":
				_avisar_vecinas()
				if not m.replica and m.puede_atacar_estados and (dormia or float(_espera["susto"]) <= 0.0):
					_empezar("susto")
		elif m._estado == "paseo":
			_descanso = randf_range(1.0, 4.0)
	if quito > 0.5 and not _estatua:
		_al_doler(quito / maxf(1.0, float(m.vida_max)))
	if not m.puede_atacar_estados and not _estatua:           # la aturdieron o la derribaron: pierde lo que estaba haciendo
		if _ataque != "" and _ataque != "tumbada":
			_interrumpir()
		if e != null and e.tiene("derribado") and _ataque != "tumbada" and not m.replica:
			_empezar("tumbada")
		_bel = -1.0
		_dejar_gracia()
	var j: Node3D = m.jugador
	var cayo: bool = j != null and is_instance_valid(j) and j.get("ko") == true
	if _peleando():
		_peleo = _reloj
	if cayo and not _gano and _reloj - _peleo < 0.6 and _plano(j.global_position - m.global_position).length() < 12.0:
		_gano = true
		_festejar(true)
	elif not cayo:
		_gano = false


## ¿Está peleando? (a las que maneja otro jugador se les nota por los ataques y por la vida)
func _peleando() -> bool:
	if m.replica:
		return _reloj - _acto_en < 6.0 or (m._estado == "caza" and float(m.vida) < float(m.vida_max))
	return m._estado == "caza"


## Camina a saltitos o corre en cuatro patas con la bellota en la boca, según lo rápido que vaya; quieta, respira o se pone en guardia.
func _andar() -> void:
	if _v > 1.9:
		_poner("Correr", 0.14, clampf(_v / V_CORRE, 0.7, 2.0) / _tono)
	elif _v > 0.2:
		_poner("Caminar", 0.18, clampf(_v / V_CAMINA, 0.7, 1.9) / _tono)
	elif _peleando():
		_poner("Guardia", 0.18)
	else:
		_poner("Idle", 0.3)


## La cabeza y los ojos siguen al jugador, encima de lo que esté haciendo la animación.
func _mirada(dt: float) -> void:
	var quiere := 0.0
	var ang := 0.0
	var alza := 0.0
	var j := _jugador()
	if j != null and not _estatua and m._estado != "ko" and anim.current_animation in ["Idle", "Guardia", "Caminar", "Retrocede"]:
		var d := j.global_position + Vector3(0, 1.45, 0) - (m.global_position + Vector3(0, 0.7 * modelo.scale.y, 0))
		var plano := _plano(d).length()
		ang = wrapf(atan2(d.x, d.z) - modelo.rotation.y, -PI, PI)
		if plano < 7.5 and absf(ang) < 2.0:
			quiere = 1.0 if anim.current_animation != "Caminar" else 0.6
			alza = -clampf(atan2(d.y, plano), -0.2, 0.75)
	_atenta = lerpf(_atenta, quiere, 1.0 - exp(-5.0 * dt))
	if quiere > 0.0:
		_yaw = lerpf(_yaw, clampf(ang, -1.05, 1.05), 1.0 - exp(-8.0 * dt))
		_pitch = lerpf(_pitch, alza, 1.0 - exp(-7.0 * dt))
		_ojo = _ojo.lerp(Vector2(clampf(ang - _yaw * 0.8, -0.5, 0.5), clampf(alza * 0.45, -0.32, 0.2)), 1.0 - exp(-20.0 * dt))      # los ojos llegan antes
	if _atenta < 0.01 or not _hueso.has("Cabeza"):
		return
	var k: int = _hueso["Cabeza"]
	esq.set_bone_pose_rotation(k, Quaternion(Vector3.UP, _yaw * 0.8 * _atenta) * Quaternion(Vector3.RIGHT, _pitch * 0.62 * _atenta) * esq.get_bone_pose_rotation(k))
	for n in ["GloboD", "GloboI"]:
		if _hueso.has(n):
			var i: int = _hueso[n]
			esq.set_bone_pose_rotation(i, Quaternion(Vector3.UP, _ojo.x * _atenta) * Quaternion(Vector3.RIGHT, _ojo.y * _atenta) * esq.get_bone_pose_rotation(i))


# ------------------------------------------------------------------ en calma

func _calma(delta: float) -> void:
	_andar()
	if m.replica:
		_descanso -= delta
		if _descanso <= 0.0 and _v < 0.1 and _lejos < 22.0 and not _peleando():
			_empezar_gracia(_elegir_gracia())
		return
	if _susto_en > 0.0:
		_susto_en -= delta
		if _susto_en <= 0.0:
			_empezar_gracia("Te_vio", 0.06, ["Vigila"], true)
			return
	var d := _dist_jugador()
	if d < 2.9 and _desconfia <= 0.0:
		_desconfiar()
		return
	_t_ladron -= delta
	if _t_ladron <= 0.0:
		_t_ladron = randf_range(0.7, 1.4)
		var l := _ladron_cerca(7.5) if _lejos < 26.0 else null
		if l != null:
			_t_ladron = randf_range(16.0, 32.0)
			_cuidarse_de(l)
			return
	var j := _jugador()
	if d < 4.5 and _v < 0.15 and _por_atras(j):               # la tienes atrás: se da vuelta a mirarte
		var a := atan2(j.global_position.x - m.global_position.x, j.global_position.z - m.global_position.z)
		modelo.rotation.y = lerp_angle(modelo.rotation.y, a, 1.0 - exp(-3.0 * delta))
		m._angulo = modelo.rotation.y
	if _v > 0.15:
		_descanso = maxf(_descanso, 0.8)
		return
	_descanso -= delta
	if _descanso <= 0.0 and _lejos < 24.0:
		_empezar_gracia(_elegir_gracia())


func _elegir_gracia() -> String:
	var total := 0.0
	var pesos := {}
	for k in GRACIAS:
		var p := float(GRACIAS[k][1])
		if k == "Duerme":
			p = 2.6 if _es_de_noche() else 0.4
		if k == _ultima_gracia:
			p *= 0.15
		pesos[k] = p
		total += p
	var tiro := randf() * total
	for k in pesos:
		tiro -= float(pesos[k])
		if tiro <= 0.0 and float(pesos[k]) > 0.0:
			return k
	return "Vigila"


## siguen: las que vienen pegadas a esta. a_ti: se da vuelta hacia el jugador.
func _empezar_gracia(cual: String, mezcla := 0.22, siguen := [], a_ti := false) -> void:
	_gracia = cual
	_ultima_gracia = cual
	_siguen = siguen
	_te_mira = a_ti
	_muda = false
	_tg = 0.0
	_cerca = 0.0
	_dura = float(GRACIAS[cual][0]) * (randf_range(0.8, 2.0) if cual == "Duerme" else 1.0)
	_poner(cual, mezcla, 1.7 if cual == "Retrocede" else 1.0)
	if cual != "Retrocede":
		_suena(cual, -3.0 if cual in ["Te_vio", "Baila", "Rie"] else (-13.0 if cual == "Duerme" else -8.0))


func _dejar_gracia() -> void:
	if _gracia == "":
		return
	_gracia = ""
	_siguen = []
	_te_mira = false
	_objetivo = null
	_muda = false
	_descanso = randf_range(3.0, 9.0)
	_calla()


func _seguir_gracia(delta: float) -> void:
	var t0 := _tg
	_tg += delta * _tono
	if m.replica and _v > 0.4:                              # la mueve otro jugador y ya se va
		_dejar_gracia()
		return
	if _te_mira and _tg < _dura - 0.6:
		var q := _de_quien()
		if q != null:
			m._mirar(_plano(q.global_position - m.global_position))
	match _gracia:
		"Duerme":
			if int(_tg / 4.0) != int(t0 / 4.0):
				_suena("Duerme", -13.0)
			_cerca = _cerca + delta if _dist_jugador() < 2.6 else 0.0
			if _cerca > 0.45 and not m.replica:               # alguien encima: despierta de un salto
				_desconfia = randf_range(12.0, 20.0)
				_empezar_gracia("Te_vio", 0.05, ["Vigila"], true)
				return
		"Baila":
			if _tg >= 4.2 and t0 < 4.2 and _dura > 5.0:
				_poner("Baila", 0.08)
				if not _muda:
					_suena("Baila", -3.0)
		"Retrocede":
			var j := _de_quien()
			if j != null:
				var d := _plano(m.global_position - j.global_position)
				if d.length() > 0.1 and d.length() < 4.0:
					_mover(m.global_position + d.normalized() * 0.42 * delta, delta)
	if _tg >= _dura:
		if not _siguen.is_empty():
			var sigue := str(_siguen[0])
			var resto := _siguen.slice(1)
			_empezar_gracia(sigue, 0.0 if sigue == "Sale" else 0.18, resto, _te_mira)
			return
		_dejar_gracia()


## Alguien se le acercó mucho: te clava los ojos, retrocede sin dejar de apuntarte, se esconde (casi) o se ríe de ti.
func _desconfiar() -> void:
	_desconfia = randf_range(13.0, 24.0)
	var r := randf()
	if r < 0.42:
		_empezar_gracia("Vigila", 0.12, [], true)
	elif r < 0.72:
		_empezar_gracia("Retrocede", 0.15, ["Vigila"], true)
	elif r < 0.90:
		_empezar_gracia("Se_esconde", 0.10, ["Sale"])
	else:
		_empezar_gracia("Te_vio", 0.05, ["Rie"], true)


## El Ratón ladrón, si anda por ahí (y no está metido en su humo).
func _ladron_cerca(r: float) -> Node3D:
	if not m.is_inside_tree():
		return null
	for o in m.get_tree().get_nodes_in_group("monstruos"):
		if is_instance_valid(o) and o != m and o.global_position.distance_to(m.global_position) < r and str(o.datos.get("id", "")) == LADRON \
				and o._estado != "ko" and not (o._kit != null and o._kit.get("oculto") == true):
			return o
	return null


## Anda cerca el ladrón: pega un salto y no le saca los ojos de encima, retrocede apuntándole o esconde la bellota detrás de la cola.
func _cuidarse_de(quien: Node3D) -> void:
	_objetivo = quien
	var r := randf()
	if r < 0.55:
		_empezar_gracia("Te_vio", 0.06, ["Vigila"], true)
	elif r < 0.8:
		_empezar_gracia("Retrocede", 0.15, ["Vigila"], true)
	else:
		_empezar_gracia("Se_esconde", 0.10, ["Sale"])


## Las otras ardillas en calma que tiene cerca.
func _vecinas(r: float) -> Array:
	var lista := []
	if not m.is_inside_tree():
		return lista
	for o in m.get_tree().get_nodes_in_group("monstruos"):
		if o == m or not is_instance_valid(o) or o.get("_kit") == null or o._estado != "paseo" or o.global_position.distance_to(m.global_position) > r:
			continue
		if str(o.datos.get("kit", "")) != str(m.datos.get("kit", "")):          # las ardillas con las ardillas, los mapaches con los mapaches
			continue
		if o._kit.has_method("_festejar"):
			lista.append(o._kit)
	return lista


func _avisar_vecinas() -> void:
	for k in _vecinas(5.5):
		if k._gracia in ["", "Vigila", "Roe", "Carino", "Despensa"] and k._susto_en <= 0.0 and k._desconfia <= 6.0 and randf() < 0.6:
			k._dejar_gracia()
			k._susto_en = randf_range(0.12, 0.6)
			k._desconfia = randf_range(9.0, 15.0)


## La que puso la música, si ya hay una bailando cerca.
func _quien_baila(r: float) -> Node3D:
	for o in m.get_tree().get_nodes_in_group("monstruos"):
		if is_instance_valid(o) and o != m and o._kit != null and o._kit.has_method("_quien_baila") and o._kit._gracia == "Baila" and not o._kit._muda \
				and o.global_position.distance_to(m.global_position) < r:
			return o._kit
	return null


## Le ganaron al jugador: bailan ella y las que estén cerca, todas al mismo compás. La música la pone una sola.
func _festejar(con_todas: bool, guia: Node3D = null) -> void:
	if _ataque != "":
		_cortar()
	_bel = -1.0
	m._terminar_telegr()
	if con_todas and guia == null:
		guia = _quien_baila(9.0)
	if guia != null:
		_tono = guia._tono
	_empezar_gracia("Baila", 0.12)
	if guia != null:
		_muda = true
		_calla()
		_tg = guia._tg
		anim.seek(guia.anim.current_animation_position, true)
	elif con_todas:
		for k in _vecinas(9.0):
			if k._gracia != "Duerme":
				k._festejar(false, self)


# ------------------------------------------------------------------ le pegan

func _al_doler(parte: float) -> void:
	if _ataque == "aleta" and _fase in ["nada", "marca"]:       # le pegaron en la cola: sale antes de tiempo y no pega
		_pego = true
		_estrella(m.global_position + Vector3(0, 0.6, 0), 1.3)
		_pasar_a("sale", "Sale", 0.05)
		_suena("Sale", -2.0)
		return
	if m.replica or _ataque in ["susto", "caida", "tumbada", "escudo"]:
		return
	if parte >= 0.30 and float(_espera["caida"]) <= 0.0 and m.puede_atacar_estados:
		_cortar()
		_empezar("caida")
	elif _ataque == "" and _bel < 0.0 and _duele <= 0.0 and _gracia == "" and _reloj > _proximo_dolor:
		_duele = 0.40
		_proximo_dolor = _reloj + 1.15
		_poner("Golpe", 0.05, 1.25)
		_suena("Golpe", -5.0)


# ------------------------------------------------------------------ empezar y terminar

func _empezar(cual: String) -> bool:
	var j := _jugador()
	if j == null and cual not in ["tumbada", "caida"]:
		return false
	var d := _plano(j.global_position - m.global_position) if j != null else _frente()
	var dir := d.normalized() if d.length() > 0.1 else _frente()
	match cual:
		"rueda":
			var largo := 0.0
			var quiere := clampf(d.length() + 1.3, 2.6, 5.4)
			while largo < quiere and _celda_ok(m.global_position + dir * (largo + 0.4), m.global_position + dir * largo):
				largo += 0.4
			if largo < 2.2:
				return false
			_hasta = m.global_position + dir * largo
		"voltereta":
			if not _celda_ok(m.global_position - dir * 1.2, m.global_position) or not _celda_ok(m.global_position - dir * 2.3, m.global_position - dir * 1.2):
				return false
	_azar.seed = randi() % 100000
	_arrancar(cual, dir)
	m.avisar_acto(cual, float(RETIENE.get(cual, 0.0)), [_tono, _azar.seed, dir.x, dir.z, _hasta.x, _hasta.z])
	return true


## Empieza de verdad (elegido acá, o avisado por el juego que la maneja).
func _arrancar(cual: String, dir: Vector3) -> void:
	_dejar_gracia()
	_duele = 0.0
	_bel = -1.0
	m._terminar_telegr()
	_ataque = cual
	_t = -0.0001
	_t0 = _t
	_ritmo = 1.0
	_pego = false
	_fase = ""
	_dir = dir
	_desde = m.global_position
	_marcas.clear()
	_espera[cual] = float(ATAQUES[cual][2])
	if cual not in ["susto", "caida", "tumbada", "escudo"]:
		_ultimo = cual
	_poner(str(CLIPS[cual]), 0.05 if cual in ["susto", "caida", "tumbada"] else 0.12)
	_suena(str(CLIPS[cual]), -2.0)


## Lo que le hizo un jugador (la congeló, la aturdió) le corta el ataque, en todos los juegos.
func _interrumpir() -> void:
	if RETIENE.has(_ataque):
		m.le_cortaron()
	_cortar()


func _cortar() -> void:
	if _ataque == "":
		return
	_ataque = ""
	_fase = ""
	_calla()
	_pausa = randf_range(1.4, 2.8)
	m._enfriamiento = maxf(float(m._enfriamiento), 0.35)


## Terminó bien el ataque: si pegó de lejos, a veces se ríe.
func _terminar() -> void:
	var se_rie := _pego and _dist_jugador() > 2.4 and randf() < 0.30
	_cortar()
	if se_rie:
		_empezar_gracia("Rie", 0.12, [], true)
		_pausa = 3.0


func _bellotazo(delta: float) -> void:
	var antes := _bel
	_bel += delta * _ritmo * _tono
	if antes < 0.60 and _bel >= 0.60:
		_sacudir(0.03, 0.10)
	if _bel >= 1.50 or (m._t_telegr < 0.0 and _bel > 1.10 and _v > 0.6):
		_bel = -1.0


## ¡Te vio!: salta del susto antes de pelear (más corto que cuando no pelea).
func _susto(_delta: float) -> void:
	if _pasa(0.0):
		_a_ritmo(1.25)
	_mirar_jugador()
	if _t >= 1.25:
		_cortar()
		_pausa = randf_range(0.1, 0.8)


## Le pegaron fuerte: sale volando, cae sentada con el casco en los ojos y se levanta furiosa.
func _caida(delta: float) -> void:
	if _t < 0.40:
		var j: Node3D = m.victima()
		if j != null and is_instance_valid(j):
			var d := _plano(m.global_position - j.global_position)
			if d.length() > 0.1:
				_mover(m.global_position + d.normalized() * 2.2 * delta, delta)
	if _pasa(1.0):
		_a_ritmo(1.25)
	if _t >= 2.65:
		_cortar()
		_pausa = 0.4


## Derribada por una habilidad: se queda sentada mientras dure y después se para.
func _tumbada(_delta: float) -> void:
	var e := Estados.si_hay(m)
	var sigue: bool = e != null and e.tiene("derribado")
	if sigue and _t > 0.95 and _t < 1.05:
		_a_ritmo(0.02)
	elif not sigue and _t < 1.95:
		if _t < 0.42:
			return
		_t = 1.98
		_t0 = _t
		anim.seek(_t, true)
		_a_ritmo(1.2)
	if _t >= 2.65:
		_cortar()
		_pausa = 0.4


## Se tapa con la cola. Al destaparse le da un latigazo al que esté encima.
func _escudo(_delta: float) -> void:
	if _t < 0.5:
		_mirar_jugador()
	if _pasa(2.24) and _alcanza(m.global_position, 1.45):
		if _danar(0.4, "empujado", 0.3, 2.0) or m.replica:
			_son("cola", m.victima().global_position, -2.0)
			_estrella(m.victima().global_position + Vector3(0, 0.9, 0), 1.1)
	if _t >= 2.85:
		_terminar()


# ------------------------------------------------------------------ ataques

const TIRO := 0.945
const V_BELLOTA := 10.5

## Resorterazo: carga, cierra un ojo, saca la lengua y suelta.
func _resorterazo(_delta: float) -> void:
	if _t < 0.86:
		_mirar_jugador()
	if _pasa(TIRO):
		var a := _en(Vector3(-0.03, 0.575, 0.46))
		var j := _jugador()
		var b := j.global_position + Vector3(0, 0.95, 0) if j != null else a + _frente() * 5.0
		if (b - a).normalized().dot(_frente()) < 0.4:          # se le pasó por el costado: dispara derecho
			b = a + _frente() * 5.0
		_tirar(a, (b - a).normalized() * V_BELLOTA, 0.9, 0.5, 1.7).vida = 0.85
	if _t >= 1.70:
		_terminar()


const RAFAGA_0 := 1.36
const RAFAGA_CADA := 0.135

## Ráfaga: se llena los cachetes a dos manos y las escupe todas.
func _rafaga(_delta: float) -> void:
	if _t < RAFAGA_0 - 0.08:
		_mirar_jugador()
	for i in 6:
		if _pasa(RAFAGA_0 + RAFAGA_CADA * i):
			var a := _en(Vector3(0, 0.575, 0.38))
			var j := _jugador()
			if i == 0 or j == null:
				_hasta = j.global_position + Vector3(0, 0.9, 0) if j != null else a + _frente() * 5.0
			else:                                             # lo sigue, pero de a poco: caminando de lado se esquivan casi todas
				_hasta = _hasta.lerp(j.global_position + Vector3(0, 0.9, 0), 0.22)
			var d := (_hasta - a).normalized()
			if d.dot(_frente()) < 0.4:
				d = _frente()
			d = d.rotated(Vector3.UP, deg_to_rad([0.0, 4.0, -4.0, 2.0, -6.0, 6.0][i]))
			_tirar(a, d * V_BELLOTA * 1.1, 0.32, 0.42, 1.25, 0.0, "pega_chica").vida = 0.75
	if _t >= 3.0:
		_terminar()


const COLETAZO_RADIO := 1.6

## Coletazo: se enrosca (lento, para que se vea venir), da una vuelta entera y barre todo.
func _coletazo(_delta: float) -> void:
	if _pasa(0.0):
		_a_ritmo(0.42)
		Luz.marca(_mundo(), _en_suelo(m.global_position), COLETAZO_RADIO, 0.88, AVISO, "anillo", -2.4)
	if _pasa(0.27):
		_a_ritmo(1.0)
	if _pasa(0.50) and _alcanza(m.global_position, COLETAZO_RADIO):
		if _danar(0.9, "empujado", 0.35, 2.4):
			_pego = true
			_sacudir(0.07, 0.18)
		_son("cola", m.victima().global_position, 0.0)
		_estrella(m.victima().global_position + Vector3(0, 0.9, 0), 1.5)
	if _t >= 1.25:
		_terminar()


## Rueda: marca por dónde va, se hace una bola y pasa por encima. Sale mareada.
func _rueda(delta: float) -> void:
	if _pasa(0.0):
		_a_ritmo(0.36)
		Luz.franja(_mundo(), _en_suelo(_desde + _dir * 0.4), _en_suelo(_hasta + _dir * 0.4), 0.62, 0.78, AVISO)
	if _t < 0.3:
		m._mirar(_dir)
	if _pasa(0.25):
		_a_ritmo(1.0)
	if _t > 0.27 and _t0 < 1.14:
		var k := clampf((_t - 0.27) / 0.87, 0.0, 1.0)
		k = k * k * (3.0 - 2.0 * k) * 0.4 + k * 0.6
		var p := _desde.lerp(_hasta, k)
		if not _mover(p, delta):
			_hasta = m.global_position
			_desde = m.global_position
		if not _pego and _alcanza(m.global_position + _dir * 0.2, 0.85):
			_pego = true
			if _danar(1.0, "derribado", 0.7):
				_sacudir(0.10, 0.22)
			_son("cola", m.victima().global_position, 1.0)
			_estrella(m.victima().global_position + Vector3(0, 0.7, 0), 1.7)
	if _t >= 1.86:
		_terminar()


const LLUVIA_SALE := [0.38, 0.475, 0.57, 0.665, 0.76]
const LLUVIA_CAE := [1.50, 1.62, 1.72, 1.84, 1.95]

## Lluvia: sacude la cola, las bellotas salen volando y caen donde está el jugador. La última le cae a ella en el casco (va en la animación).
func _lluvia(_delta: float) -> void:
	if _t < 0.3:
		_mirar_jugador()
	for i in 5:
		if _pasa(float(LLUVIA_SALE[i])):
			var j := _jugador()
			var c := j.global_position if j != null else m.global_position + _frente() * 2.5
			if i > 0:                                         # la primera, justo encima; las demás, alrededor
				var a := TAU * (i / 4.0 + 0.1) + _azar.randf_range(-0.4, 0.4)
				c += Vector3(cos(a), 0, sin(a)) * _azar.randf_range(0.8, 1.7)
			c = _en_suelo(c)
			_marcas.append(c)
			var s: float = (float(LLUVIA_CAE[i]) - float(LLUVIA_SALE[i])) / _tono
			Luz.marca(_mundo(), c, 0.72, s, AVISO, "anillo", 2.0)
			var desde := _h("Cola6").origin
			var b := _tirar(desde, _tiro(desde, c + Vector3(0, 0.1, 0), s, 12.0), 0.0, 0.0, 2.1, 12.0)
			b.pega = false
			b.vida = s + 0.9
		if _pasa(float(LLUVIA_CAE[i])) and i < _marcas.size():
			var c: Vector3 = _marcas[i]
			_son("cae", c, 0.0, 0.85)
			_estrella(c + Vector3(0, 0.12, 0), 1.0)
			Luz.onda(_mundo(), c, 0.15, 0.95, 0.3, Color(1.0, 0.62, 0.24, 0.8))
			if _alcanza(c, 0.72) and (_danar(0.5) or m.replica):
				_pego = true
				_son("pega", m.victima().global_position + Vector3(0, 1, 0), -2.0)
	if _t >= 3.2:
		_terminar()


const ALETA_V := 3.25
const ALETA_RADIO := 1.0

## Aleta de tiburón: se tira de cabeza al hoyo, la cola viene cortando la tierra hacia el jugador y sale de un salto.
func _aleta(delta: float) -> void:
	match _fase:
		"":
			if _t < 0.6:
				_mirar_jugador()
			if _t >= 1.12:
				_pasar_a("nada", "Aleta", 0.12)
				_suena("tierra", -3.0)
		"nada":
			if int(_t / 1.2) != int(_t0 / 1.2):
				_suena("tierra", -3.0)
			var j := _jugador()
			var d := _plano(j.global_position - m.global_position) if j != null else Vector3.ZERO
			if d.length() > 0.15:
				m._mirar(d)
				if d.length() > 0.45 and not _mover(m.global_position + d.normalized() * minf(ALETA_V * delta, d.length()), delta):
					_t = 9.0                                    # agua o un muro: hasta acá llega
			if _t > 2.6 or d.length() < 0.55:
				_fase = "marca"
				_t = 0.0
				_t0 = 0.0
				Luz.marca(_mundo(), _en_suelo(m.global_position), ALETA_RADIO, 0.80, AVISO, "anillo", 3.0)
		"marca":                                              # se queda quieta un instante: hay que correrse
			if _t >= 0.48:
				_pasar_a("sale", "Sale", 0.05)
				_suena("Sale", -1.0)
		"sale":
			if _pasa(0.32):
				_calla_tierra()
				if not _pego and _alcanza(m.global_position, ALETA_RADIO):
					_pego = true
					if _danar(1.1, "derribado", 0.6):
						_sacudir(0.10, 0.22)
					_son("cola", m.victima().global_position, 1.0)
					_estrella(m.victima().global_position + Vector3(0, 0.9, 0), 1.7)
			if _t >= 1.60:
				_terminar()


func _calla_tierra() -> void:
	if _calidad < 3:
		Luz.soltar(_mundo(), _en_suelo(m.global_position), {"tex": "humo", "tapa": 1.0, "n": 14, "vida": 0.6, "forma": "anillo", "r": 0.35, "afuera": true, "alza": 0.6,
				"vel": [0.8, 2.0], "freno": 3.0, "tam": [0.25, 0.55], "curva": "crece", "color": Luz.POLVO})


## Voltereta hacia atrás: toma distancia y, si puede, dispara al caer.
func _voltereta(delta: float) -> void:
	if _pasa(0.0):
		_hasta = _desde - _dir * 2.3
	m._mirar(_dir)
	if _t > 0.19 and _t0 < 0.71:
		_mover(_desde.lerp(_hasta, clampf((_t - 0.19) / 0.52, 0.0, 1.0)), delta)
	if _t >= 1.0:
		_cortar()
		if m.replica:                                         # si dispara, ya lo avisarán
			return
		var d := _dist_jugador()
		if float(_espera["resorterazo"]) <= 1.5 and d >= 1.6 and d < 7.0:
			_empezar("resorterazo")


# ------------------------------------------------------------------ muerte

const QUEDA := 5.0                   # desde acá se deshace
const DESHACE := 1.1

## Muere y desparrama todo; el gusanito saca la bandera blanca y después se va deshaciendo.
func _morir(delta: float) -> void:
	if _muerta < 0.0:
		_ataque = ""
		_gracia = ""
		_bel = -1.0
		_duele = 0.0
		_muerta = 0.0
		_estatua = false
		mat.set_shader_parameter("piedra", 0.0)
		m._t_ko = QUEDA + DESHACE
		modelo.rotation.z = 0.0
		mat.set_shader_parameter("piso", m.global_position.y)
		_poner("Muerte", 0.05)
		_suena("Muerte", -2.0)
		_avisar_vecinas()
		return
	_muerta += delta
	if _muerta * _tono >= 3.45:
		_poner("Derrotada", 0.12)
	if _muerta > QUEDA:
		mat.set_shader_parameter("disuelve", clampf((_muerta - QUEDA) / DESHACE, 0.0, 1.0))
