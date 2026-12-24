extends "res://juego3d/combate/criatura_comun.gd"
## Murciélago dramático ("kit": "murcielago" en monstruos.json): el Conde, que se cree un vampiro de seiscientos años, y Crescendo, la araña
## violinista que le pone música colgada de su oreja. Lo común a todas las criaturas está en criatura_comun.gd; lo suyo:
##   tranquilo      pasea envuelto en su capa, que son sus alas. De lejos llega volando; de cerca pelea a capa y espada
##   golpe normal   tajo, revés, puntazo o capazo. Mismo daño que el murciélago de antes
##   físicos        tres estocadas · ¡Olé! · taladro · abrazo · ataudazo · caja de espadas · se hace el muerto · vuelo rasante
##   mágicos        bandada · su sombra · ¡A su salud! · serenata · lámpara · mar de lágrimas · luna de sangre · tocata
##   rabieta        una sola vez, con menos de la mitad de la vida: Crescendo le pone un 3 y él suelta tres ondas
## Todo lo que pega se avisa en el piso con tiempo de salir caminando y cada especial va en lugar de golpes normales
## (pruebas/murcielago_dramatico.tscn lo mide). Los segundos y los lugares son los de las animaciones (herramientas/murcielago_juego.py), en
## bloques: _en() los pasa al mundo. Los sonidos salen de murcielago_sonido.py --juego, en esos mismos segundos.
##
## LOS QUE ATRAPAN AL JUGADOR están en ENCIERROS, para ajustarlos en un solo lugar. Cuentan como un aturdido corto, se avisan con una marca, lo
## sueltan solos y entre uno y otro pasan ENTRE_ENCIERROS segundos, aunque haya varios murciélagos.

const Globo := preload("res://juego3d/combate/globo_texto.gd")
const Kit := preload("res://juego3d/habilidades/kit.gd")

## ataque: [estado que le pone al jugador, segundos]. "aturdido" = ni camina ni ataca · "enredado" = no camina, pero ataca · 0 segundos = pega
## y no lo atrapa. Las animaciones están hechas para estos segundos: con menos, lo suelta antes.
const ENCIERROS := {"abrazo": ["aturdido", 1.0], "caja": ["aturdido", 1.5], "serenata": ["enredado", 1.4], "luna": ["aturdido", 1.0]}
const ENTRE_ENCIERROS := 12.0

const ROJO := Color(1.0, 0.24, 0.22, 0.95)
const SANGRE := Color(1.0, 0.16, 0.24)
const LILA := Color(0.72, 0.52, 1.0)
const POLVO := [[0.0, Color(0.62, 0.55, 0.72, 0.0)], [0.12, Color(0.66, 0.58, 0.76, 0.6)], [1.0, Color(0.72, 0.66, 0.80, 0.0)]]
const SIN_EFECTOS := ["Idle", "Guardia", "Caminar", "Correr", "Volar"]

## ataque: [segundo en que deja de apuntar, a cuánto delante suyo cae, cuánto se puede acercar o alejar (mínimo, máximo), entre qué segundos lo hace,
## y qué se mueve: "cuerpo" = va él, "suelo" = va solo lo que cae (él se queda en su lugar)]
const PLAN := {
	"estocadas": [0.16, 1.15, 0.0, 0.0, 0.0, 0.0, ""],
	"taladro": [0.95, 1.16, -1.0, 3.2, 0.95, 1.42, "cuerpo"],
	"abrazo": [0.26, 0.90, -0.2, 1.7, 0.28, 0.76, "cuerpo"],
	"ataudazo": [0.46, 0.98, -0.4, 2.3, 0.48, 1.00, "cuerpo"],
	"caja": [0.18, 1.22, -0.5, 2.0, 0.18, 0.19, "suelo"],
	"finge": [1.52, 1.10, -0.3, 1.2, 1.86, 2.10, "cuerpo"],
	"rasante": [0.18, 2.10, -0.6, 2.6, 0.44, 1.10, "cuerpo"],
	"bandada": [0.45, 1.50, -0.8, 2.9, 0.45, 0.62, "suelo"],
	"sombra": [0.95, 1.55, -0.6, 2.0, 0.95, 1.48, "suelo"],
	"brindis": [0.80, 1.50, -0.6, 3.7, 0.80, 1.02, "suelo"],
	"serenata": [0.70, 1.35, -0.5, 2.6, 0.70, 0.98, "suelo"],
	"lampara": [1.02, 1.50, -0.8, 3.2, 1.02, 1.03, "suelo"],
	"lagrimas": [1.10, 1.40, 0.0, 0.0, 0.0, 0.0, ""],
	"luna": [0.95, 1.65, -0.8, 2.9, 0.95, 0.96, "suelo"],
	"tocata": [0.36, 1.75, 0.0, 0.0, 0.0, 0.0, ""],
}
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"estocadas": [0.0, 2.2, 10.0, 2.4, 1.0], "ole": [0.0, 2.4, 13.0, 1.7, 1.0], "taladro": [0.6, 4.2, 14.0, 2.2, 1.0],
	"abrazo": [0.0, 2.6, 24.0, 1.4, 0.95], "ataudazo": [0.0, 3.2, 15.0, 2.0, 1.0], "caja": [0.7, 3.2, 30.0, 1.3, 0.9],
	"finge": [0.0, 2.2, 24.0, 1.4, 0.8], "rasante": [0.8, 4.7, 12.0, 2.4, 1.0],
	"bandada": [0.7, 4.4, 15.0, 2.1, 1.0], "sombra": [0.7, 3.5, 15.0, 2.1, 1.0], "brindis": [0.9, 5.2, 18.0, 2.0, 0.9],
	"serenata": [0.8, 3.9, 24.0, 1.4, 1.0], "lampara": [0.7, 4.7, 15.0, 2.2, 1.0], "lagrimas": [0.4, 3.8, 16.0, 1.9, 0.95],
	"luna": [0.8, 4.5, 28.0, 1.4, 0.85], "tocata": [1.0, 5.0, 36.0, 1.7, 0.65],
}
const ESPERA_DEL_RESTO := 1.8        # segundos hasta que otro murciélago cercano puede empezar un especial: no llueven todos juntos

const ESTOCADAS := [[0.40, 0.35, 1.15], [0.70, 0.35, 1.18], [1.30, 0.90, 1.22]]      # segundo, cuánto quita, a cuánto delante
const BAJA_T := [0.38, 0.50, 0.60, 0.70, 2.12, 2.20, 2.32, 2.40, 2.50, 2.60]
const BAJA_Z := [0.0, 0.54, 1.07, 1.16, 1.16, 0.96, 0.60, 0.40, 0.18, 0.0]            # por dónde va el cuerpo en el taladro
const TALADRO_T := [1.60, 1.77, 1.93, 2.10]
const VUELA_T := [0.28, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.42, 1.50, 1.60, 1.70, 1.80, 1.90, 2.00]
const VUELA_Z := [0.0, 0.0, 0.0, 0.12, 0.48, 0.98, 1.48, 1.91, 2.40, 2.73, 3.01, 3.24, 3.17, 2.53, 1.84, 1.10, 0.40, 0.0]      # y en el rasante
const MUERDE_T := [1.13, 1.37, 1.62]
const SABLES_T := [1.10, 1.40, 1.70]
const BANDADA_T := [1.00, 1.27, 1.53, 1.80, 2.07]
const ZARPAZOS := [[1.60, 0.5], [2.03, 0.5], [2.67, 0.8]]
const SORBOS_T := [1.40, 1.70, 2.00]
const NOTAS_T := [1.57, 1.80, 2.03, 2.27]
const OLA_T := [1.52, 1.80, 2.13, 2.33, 2.53, 2.73, 2.95]
const OLA_Z := [0.30, 0.72, 1.20, 1.74, 2.28, 2.82, 3.40]
const LUNA_T := [1.64, 1.80, 1.96, 2.12, 2.28]
const TUBOS_T := [1.20, 2.10, 2.50, 3.20, 3.60, 3.80]
const TODOS_T := 4.20                # el acorde del final: salen los seis juntos
const ONDAS := [[2.60, 1.50], [2.87, 1.85], [3.13, 2.20]]

## Los efectos que se corren con el jugador: todos según lo lejos que estén de él (lo que está a su lado se queda, lo que está en la marca se corre
## entero). Estos nacen a su lado pero trabajan allá: a cuánto de él ya se corren enteros.
const LLEGAN := {"FxDoble": 0.92, "FxSable": 0.42}

var cae_sola := true                 # estados.gd no lo tumba de lado: tiene lo suyo
var dura_aviso := 0.60               # segundos del aviso de su golpe normal
var v_paseo := 0.80                  # pasea con paso de conde

static var _turno := 0               # cuadro desde el que otro murciélago puede empezar un especial
static var _libre := 0               # cuadro desde el que alguno puede volver a atrapar al jugador

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se corre, él o lo que cae, para que llegue donde está el jugador
var _mas := 0.0                      # de eso, lo que hay que sumarle a los lugares de la animación
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _alcanzo := false                # el último golpe lo agarró (también en las copias, donde no hace nada)
var _pausa := 1.2                    # respiro entre un especial y otro
var _espera := {}                    # ataque -> segundos para poder repetirlo
var _anterior := ""
var _rabio := false
var _reserva := 0.0                  # lo que le cubre el jugo que se tomó
var _marcha := 0                     # 0 camina · 1 corre · 2 vuela

var _sale := Vector3.ZERO            # cuánto se alejó de su lugar volando: el monstruo de verdad va con su cuerpo
var _fx := []                        # huesos de los efectos: [hueso, desde qué distancia se corre entero (0 = la de la marca), nombre]
var _hueso_cuerpo := -1
var _puse := {}                      # hueso -> [dónde lo dejó la animación, dónde lo puse]
var _tubos := []                     # dónde sale cada tubo de la tocata (en el mundo)

var _lo_atrapo := false              # en las copias: avisaron que agarró al jugador
var _preso: Node3D = null            # el jugador que tiene atrapado
var _movidos := {}                   # cuerpo de jugador -> [segundos que lleva en el aire, los que dura, cuánto sube, desde dónde]
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.62
	v_corre = 1.55
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Luciernaga": [2.4, "murcielago_luciernaga"], "Sangre": [2.4, "murcielago_sangre"], "Capa": [3.0, "murcielago_capa"], "Siesta": [1.6, "murcielago_siesta"],
	}
	golpes = {
		"Tajo": [0.40, 3.0, "murcielago_tajo"], "Reves": [0.40, 3.0, "murcielago_reves"], "Puntazo": [0.40, 2.6, "murcielago_puntazo"],
		"Capazo": [0.43, 1.4, "murcielago_capazo"],
	}
	contacto_voz = 0.33
	acciones = {
		"sorpresa": ["Te_vio", 1.0, 2.3, "murcielago_te_vio"], "gana": ["Celebra", 1.0, 4.4, "murcielago_celebra"], "burla": ["Burla", 1.0, 2.4, "murcielago_burla"],
		"estocadas": ["Estocada", 1.0, 1.75, "murcielago_estocadas"], "ole": ["Capotazo", 1.0, 2.45, "murcielago_ole"], "taladro": ["Taladro", 1.0, 2.90, "murcielago_taladro"],
		"abrazo": ["Abrazo", 1.0, 2.45, "murcielago_abrazo"], "ataudazo": ["Ataudazo", 1.0, 3.60, "murcielago_ataudazo"], "caja": ["Caja_espadas", 1.0, 2.75, "murcielago_caja"],
		"finge": ["Finge", 1.0, 2.75, "murcielago_finge"], "rasante": ["Rasante", 1.0, 2.35, "murcielago_rasante"],
		"bandada": ["Bandada", 1.0, 3.20, "murcielago_bandada"], "sombra": ["Sombra", 1.0, 3.20, "murcielago_sombra"], "brindis": ["Brindis", 1.0, 3.45, "murcielago_brindis"],
		"serenata": ["Serenata", 1.0, 3.10, "murcielago_serenata"], "lampara": ["Lampara", 1.0, 2.80, "murcielago_lampara"], "lagrimas": ["Lagrimas", 1.0, 3.20, "murcielago_lagrimas"],
		"luna": ["Luna_roja", 1.0, 3.10, "murcielago_luna"], "tocata": ["Tocata", 1.0, 5.90, "murcielago_tocata"], "rabieta": ["Un_tres", 1.0, 4.00, "murcielago_rabieta"],
	}
	voz = {"herido": ["murcielago_herido_1", "murcielago_herido_2", "murcielago_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "murcielago_paso"
	r_muerte = 1.2
	cuanto_cae = 6.1                   # hasta que Crescendo le pone el 10
	rebote = 0.80
	humo = POLVO


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	for a in ATAQUES:
		_espera[a] = randf_range(0.0, 2.5)


func _ready() -> void:
	super()
	if m.renacido and _se_ve and _tam > 0.02:
		_nube(m.global_position + Vector3.UP * 0.5, 12, 1.1 * float(m._escala))


func _montar() -> void:
	super()
	if anim == null or esq == null:
		return
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c not in SIN_EFECTOS:
				con_efectos.append(c)
	_fx.clear()
	_puse.clear()
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n.begins_with("Fx"):
			var llega := 0.0
			for k in LLEGAN:
				if n.begins_with(k):
					llega = float(LLEGAN[k])
			_fx.append([i, llega, n])
	_hueso_cuerpo = esq.find_bone("Cuerpo")


func _exit_tree() -> void:
	_callar()
	_devolver_todos()


# ------------------------------------------------------------------ qué ataque conviene

func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if j == null or _pausa > 0.0 or absf(j.global_position.y - m.global_position.y) > 2.2 or Engine.get_physics_frames() < _turno:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if not _rabio and vida < 0.5 and dist < 4.0:
		_rabio = true
		_pedir_turno()
		return _hacer("rabieta", 0.12)
	var opciones := {}
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		if float(_espera.get(k, 0.0)) > 0.0 or dist < float(a[0]) or dist > float(a[1]) or vida > float(a[4]) or k == _anterior:
			continue
		if ENCIERROS.has(k) and not _puede_encerrar(j):
			continue
		opciones[k] = [float(a[3])]
	if opciones.is_empty():
		return false
	var cual := _sortear(opciones, 0)
	_anterior = cual
	_espera[cual] = float(ATAQUES[cual][2]) * randf_range(0.85, 1.2)
	_pedir_turno()
	return _hacer(cual, 0.12)


func _pedir_turno() -> void:
	_turno = Engine.get_physics_frames() + int(ESPERA_DEL_RESTO * Engine.physics_ticks_per_second)


## Atrapar al que otro ya tiene aturdido, o al que acaban de soltar, sería no dejarlo jugar.
func _puede_encerrar(j: Node3D) -> bool:
	var e := Estados.si_hay(j)
	return Engine.get_physics_frames() >= _libre and (e == null or not e.con_control())


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_corre_ = 0.0
	_mas = 0.0
	_tubos.clear()
	_desde = m.global_position - _sale
	if not super(nombre, mezcla):
		return false
	if ENCIERROS.has(nombre) and not m.replica:
		_libre = Engine.get_physics_frames() + int(ENTRE_ENCIERROS * Engine.physics_ticks_per_second)
	return true


## Lo hizo en el juego que lo maneja: acá quedan las mismas cuentas.
func _visto(accion: String, _puntos: Array) -> void:
	if ATAQUES.has(accion):
		_anterior = accion
		_espera[accion] = float(ATAQUES[accion][2])
	elif accion == "rabieta":
		_rabio = true


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+preso":
		_lo_atrapo = ENCIERROS.has(_nombre)
	elif nombre == "+ole":
		if _nombre == "ole":
			_dados["ole"] = true
			_decir_ole()
	else:
		super(nombre, puntos)


## Con el capote en la mano, el que le pega de cerca pasa de largo; y el jugo que se tomó se lleva la mitad de cada golpe hasta que se acaba.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if _nombre == "ole" and _t > 0.08 and _t < 1.05 and danio >= 0.012 * float(m.vida_max):
		if not m.replica and not _dados.has("ole") and _capea():
			_dados["ole"] = true
			_decir_ole()
			m.avisar_acto("+ole")
		if _dados.has("ole"):
			return maxi(1, int(danio * 0.1))
	if _reserva <= 0.0:
		return danio
	var para := mini(danio >> 1, ceili(_reserva))
	_reserva -= para
	if _calidad < 3:
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.3, 1.0, 0.3, Color(SANGRE, 0.8))
	return danio - para


## Esquiva al que lo ataca de cerca; al que le tira de lejos, no.
func _capea() -> bool:
	var j := _jugador()
	return j != null and _plano(j.global_position - m.global_position).length() < 3.0 * float(m._escala)


func _decir_ole() -> void:
	if _tam > 0.02:
		Globo.decir(_mundo(), m, alto * float(m._escala) + 0.25, "¡Olé!", true, 1.0, 0.85)


# ------------------------------------------------------------------ ayudas

## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var k := float(m._escala)
	var p := m.global_position - _sale + (_dir * (z + _mas) + Vector3(_dir.z, 0, -_dir.x) * x) * k
	p.y = _suelo(p)
	return p


func _marcar(donde: Vector3, r: float, segundos: float) -> void:
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r * float(m._escala), maxf(0.12, segundos), ROJO, "anillo", 0.8)


## (la franja se desvanece hacia los bordes: se dibuja más ancha de lo que pega, para que lo rojo tape todo)
func _franja(a: Vector3, b: Vector3, ancho: float, segundos: float) -> void:
	Luz.franja(_mundo(), a + Vector3.UP * 0.05, b + Vector3.UP * 0.05, ancho * 1.4 * float(m._escala), maxf(0.12, segundos), ROJO)


## Daña al jugador si está en el círculo o, con `otro`, en toda la franja. mult: veces su ataque. clave: esa parte pega una sola vez.
## En las copias se ve el golpe y nada más: devuelve false, así no lo empuja, ni lo aturde, ni le sacude la cámara al que mira.
func _pegar(centro: Vector3, r: float, mult: float, clave := "", otro := Vector3.INF) -> bool:
	_alcanzo = false
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)):
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	if _plano(j.global_position - cerca).length() > r * float(m._escala) or absf(j.global_position.y - centro.y) > 2.2:
		return false
	if clave != "":
		_dados[clave] = true
	_alcanzo = true
	if m.replica:
		golpe_visual(j.global_position)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		_alcanzo = false
		return false
	var danio := maxi(1, int(round(float(m.datos["ataque"]) * mult * float(m.mult_danio_estados) * randf_range(0.9, 1.1))))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	golpe_visual(j.global_position)
	return true


func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_corte", objetivo, -10.0, 1.1)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.8, 0.8, 0.12, Color(1.0, 0.86, 0.90, 0.85))


func _estado_a(cual: String, s: float, valor: float, desde: Vector3) -> void:
	if m.replica:
		return
	var j := _jugador()
	var e: Estados = Estados.de(j) if j != null else null
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


## Lo empuja `bloques` hacia el otro lado de `desde`, pero nunca al agua, a la lava, a un barranco ni tan lejos de su casa que después tenga que dejarlo.
func _empujar(s: float, bloques: float, desde: Vector3) -> void:
	var j := _jugador()
	if j == null or m.replica:
		return
	var hacia := _plano(j.global_position - desde)
	if hacia.length() < 0.05:
		hacia = _dir
		desde = j.global_position - _dir
	var a := j.global_position + hacia.normalized() * bloques
	if not m.mundo.es_agua_o_lava(m.mundo.celda_de(a)) and _plano(a - m.origen).length() < float(m.LARGO_CORREA) - 5.0 and _suelo(j.global_position) - _suelo(a) < 1.6:
		_estado_a("empujado", s, bloques, desde)


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if m.replica or j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 12.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Polvo que salta y un fogonazo donde pega fuerte (las ondas, grietas y chispas vienen en la animación).
func _levantar(donde: Vector3, f: float, color := LILA) -> void:
	if _calidad >= 3:
		return
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": int(8 * f), "vida": 0.6, "r": 0.3 * f, "abre": 80.0, "vel": [1.0 * f, 2.6 * f], "freno": 4.0,
			"grav": Vector3(0, -1.2, 0), "tam": [0.22 * f, 0.55 * f], "curva": "crece", "color": POLVO})
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 0.9, color, 1.7 * f, 3.8 * f, 0.25)


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 0.8, db, tono, 0.0)
	if nombre != paso_sonido and nombre != "murcielago_aletazo":
		_callar()
		_voz = v


func _callar() -> void:
	var v := _voz
	_voz = null
	if v != null and is_instance_valid(v) and v.playing:
		var baja := v.create_tween()
		baja.tween_property(v, "volume_db", v.volume_db - 40.0, 0.16)
		baja.tween_callback(v.finished.emit)


## Un valor entre dos momentos de una tabla (segundos, valores).
func _entre(ts: Array, vs: Array, t: float) -> float:
	if t <= float(ts[0]):
		return float(vs[0])
	for i in range(1, ts.size()):
		if t < float(ts[i]):
			return lerpf(float(vs[i - 1]), float(vs[i]), (t - float(ts[i - 1])) / (float(ts[i]) - float(ts[i - 1])))
	return float(vs[-1])


# ------------------------------------------------------------------ lo que le pasa al cuerpo del jugador (solo su modelo: el jugador de verdad no se mueve)

## El modelo de un jugador: el de este juego o uno de la red.
func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and j.get(p) is Node3D:
			return j.get(p)
	return null


## Lo lanza por el aire: sube `alto_` bloques y cae en su lugar (lo que lo corre es el empujón).
func _volar(j: Node3D, dura: float, alto_: float) -> void:
	var c := _cuerpo_de(j)
	if c != null and c != j:
		_movidos[c] = [0.0, dura, alto_, Vector3(c.position.x, 0, c.position.z)]


func _aplastar(j: Node3D, escala: Vector3) -> void:
	var c := _cuerpo_de(j)
	if c != null and c != j and not m.replica:               # se endereza solo (jugador3d.gd)
		c.scale = escala


func _mover_cuerpos(delta: float) -> void:
	for c in _movidos.keys():
		if not is_instance_valid(c):
			_movidos.erase(c)
			continue
		var d: Array = _movidos[c]
		if float(d[1]) <= 0.0:                               # lo tiene atrapado: lo mueve el ataque
			continue
		d[0] = float(d[0]) + delta
		var u := clampf(float(d[0]) / float(d[1]), 0.0, 1.0)
		var q: Vector3 = Vector3(d[3]) * (1.0 - smoothstep(0.0, 0.8, u))
		c.position = Vector3(q.x, float(d[2]) * 4.0 * u * (1.0 - u), q.z)
		if u >= 1.0:
			_movidos.erase(c)


## Deja a los jugadores en su lugar y a la vista, pase lo que pase (los soltó, los derrotaron, se fue).
func _devolver_todos() -> void:
	_soltar_preso()
	for c in _movidos:
		if is_instance_valid(c):
			c.position = Vector3.ZERO
	_movidos.clear()


# ------------------------------------------------------------------ los que atrapan

## Le pone el estado de ENCIERROS. true = quedó atrapado (el que es inmune recibe el golpe, pero no queda preso).
func _encerrar() -> void:
	var q: Array = ENCIERROS[_nombre]
	if m.replica or float(q[1]) <= 0.0:
		return
	_estado_a(str(q[0]), float(q[1]), 0.0, m.global_position)
	var j := _jugador()
	var e := Estados.si_hay(j) if j != null else null
	if e != null and e.tiene(str(q[0])):
		_atrapar(j)
		m.avisar_acto("+preso")


func _atrapar(j: Node3D) -> void:
	_lo_atrapo = false
	if j == null:
		return
	_preso = j
	var c := _cuerpo_de(j)
	if c == null or c == j:
		return
	if _nombre == "luna":
		_movidos[c] = [0.0, 0.0, 0.0, Vector3.ZERO]


## Lo tiene hasta el segundo `t1` de la animación. false = ya no (se libró antes con una carta o un escudo, o lo derrotaron).
func _lo_tiene(t1: float) -> bool:
	if _lo_atrapo and _preso == null and _t < t1:
		_atrapar(_jugador())
	if _preso == null:
		return false
	var e := Estados.si_hay(_preso) if is_instance_valid(_preso) else null
	if _jugador() != _preso or (not m.replica and _t < t1 - 0.05 and (e == null or not e.tiene(str(ENCIERROS[_nombre][0])))):
		_soltar_preso()
		return false
	return true


## Lo suelta: a la vista y en su lugar. Si al Conde lo interrumpieron, el jugador también queda libre en ese momento.
func _soltar_preso(corta := true) -> void:
	var j := _preso
	_preso = null
	_lo_atrapo = false
	if j == null or not is_instance_valid(j):
		return
	var c := _cuerpo_de(j)
	if c != null and c != j and is_instance_valid(c):
		if not c.visible:                                      # estaba en el ataúd
			var cam = j.get("camara")
			c.visible = not (cam != null and is_instance_valid(cam) and cam.get("primera_persona") == true) \
					and not (j.has_method("oculto") and j.get("_enemigo") == true and j.oculto())      # uno de la red que se volvió invisible
		if _movidos.has(c):
			var y := maxf(0.0, c.position.y)
			_movidos.erase(c)
			c.position = Vector3.ZERO
			if y > 0.15 and corta:
				_volar(j, 0.35, y * 0.5)
	if corta and m != null and is_instance_valid(m) and not m.replica:
		var e := Estados.si_hay(j)
		for cual in ["aturdido", "enredado"]:
			if e != null and e.activos.has(cual) and e.activos[cual]["quien"] == m:
				e.activos[cual]["hasta"] = e._ahora()


# ------------------------------------------------------------------ apuntar y acomodarse

## Mira al jugador, fija la puntería, avisa en el piso y se acerca lo que haga falta.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		var j := _jugador()
		if j != null and (accion != "finge" or _t < 0.35):     # tirado en el piso no gira
			m._mirar(_plano(j.global_position - m.global_position + _sale))      # (si ya despegó, desde donde despegó)
	elif _pasa(float(p[0])):
		_fijar(accion)
	else:
		m._mirar(_dir)
	if str(p[6]) == "cuerpo":
		_acomodar(accion)


func _fijar(accion: String) -> void:
	var p: Array = PLAN[accion]
	var j := _jugador()
	_desde = m.global_position - _sale
	var d := _plano(j.global_position - _desde) if j != null else _frente() * float(p[1])
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	var falta := clampf(d.length() - float(p[1]) * float(m._escala), float(p[2]), float(p[3]))
	_corre_ = 0.0
	if str(p[6]) == "suelo":
		_corre_ = falta / float(m._escala)
	elif str(p[6]) == "cuerpo" and m.puede_mover_estados:
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * k, _desde):
				_corre_ = falta * k
				break
	_mas = _corre_ if str(p[6]) == "suelo" else _corre_ / float(m._escala)      # las marcas, donde va a pegar
	_avisar(accion)
	if str(p[6]) == "cuerpo":
		_mas = 0.0


## Se corre entre dos momentos de la animación. En los dos que vuela, además, el monstruo de verdad va con su cuerpo: se le puede pegar donde está.
func _acomodar(accion: String) -> void:
	var p: Array = PLAN[accion]
	var vuela: bool = accion in ["taladro", "rasante"]
	if not vuela and (_t < float(p[0]) or _corre_ == 0.0):
		return
	var q := _desde
	if _t >= float(p[0]):
		q += _dir * _corre_ * smoothstep(float(p[4]), float(p[5]), _t)
	if vuela:
		_sale = _frente() * float(m._escala) * (_entre(BAJA_T, BAJA_Z, _t) if accion == "taladro" else _entre(VUELA_T, VUELA_Z, _t))
		q += _sale
	m.global_position = Vector3(q.x, lerpf(m.global_position.y, _suelo(q), 0.3), q.z)
	if vuela:
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Dónde va a caer todo, en cuanto deja de apuntar.
func _avisar(accion: String) -> void:
	var t0 := float(PLAN[accion][0])
	match accion:
		"estocadas":
			_franja(_en(0, 0.5), _en(0, 1.9), 0.62, 1.30 - t0)
		"taladro":
			_marcar(_en(0, 1.16), 0.95, 1.60 - t0)
		"abrazo":
			_marcar(_en(0, 0.92), 0.80, 0.80 - t0)
		"ataudazo":
			_marcar(_en(0, 0.98), 0.95, 1.10 - t0)
		"caja":
			_marcar(_en(0, 1.22), 0.78, 0.73 - t0)
		"finge":
			_marcar(_en(0, 1.10), 1.02, 2.13 - t0)
		"rasante":
			_franja(_en(0, 0.3 - _mas), _en(0, 3.4), 0.85, 0.95 - t0)
		"bandada":
			_marcar(_en(0, 1.50), 0.95, 1.00 - t0)
		"sombra":
			_marcar(_en(0.06, 1.58), 0.95, 1.60 - t0)
		"brindis":
			_marcar(_en(0, 1.50), 0.75, 1.40 - t0)
		"serenata":
			_marcar(_en(0, 1.38), 0.85, 1.33 - t0)
		"lampara":
			_marcar(_en(0, 1.50), 1.12, 1.73 - t0)
		"lagrimas":
			_franja(_en(0, 0.5), _en(0, 3.8), 0.95, 1.90 - t0)
		"luna":
			_marcar(_en(0, 1.65), 0.95, 1.60 - t0)


# ------------------------------------------------------------------ cada ataque

func _paso(accion: String, delta: float) -> void:
	if PLAN.has(accion):
		_preparar(accion)
	match accion:
		"estocadas":
			_estocadas(delta)
		"ole":
			_ole(delta)
		"taladro":
			for i in 4:
				if _pasa(TALADRO_T[i]):
					var c := _en(0, 1.16)
					if i == 0:
						_levantar(c, 1.0)
						_sacudir(0.14, 0.3)
					_pegar(c, 0.88, 0.6 if i == 0 else 0.3)
					_dados.erase("taladra")
					if _alcanzo:
						_dados["taladra"] = true
						_aplastar(_jugador(), Vector3(1.25, 0.6, 1.25) if i == 0 else Vector3(1.1, 0.8, 1.1))
			if _pasa(2.16) and _dados.has("taladra"):
				_empujar(0.22, 0.9, _en(0, 1.16) - _dir)
		"abrazo":
			_abrazo()
		"ataudazo":
			if _pasa(1.10):
				var c := _en(0, 0.98)
				_levantar(c, 1.3)
				_sacudir(0.20, 0.35)
				if _pegar(c, 0.88, 1.7):
					_empujar(0.25, 1.2, c - _dir * 0.6)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.45, 0.4, 1.45))
		"caja":
			_caja()
		"finge":
			if _pasa(2.13):
				_sacudir(0.10, 0.2)
				if _pegar(_en(0, 1.05), 0.98, 1.7):
					_empujar(0.28, 1.6, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.40, 0.7)
		"rasante":
			if _t > 0.62 and _t < 1.32:
				if _pegar(_en(0, _entre(VUELA_T, VUELA_Z, _t) + 0.25), 0.80, 1.6, "pasa"):
					_empujar(0.30, 1.4, m.global_position - _dir)
					_sacudir(0.12, 0.25)
				if _alcanzo:
					_volar(_jugador(), 0.42, 0.6)
		"bandada":
			oculto = _t > 0.50 and _t < 2.60                   # es todos esos murciélagos: su nombre también se va
			for i in 5:
				if _pasa(BANDADA_T[i]):
					_pegar(_en(0, 1.50), 0.88, 0.32)
		"sombra":
			for z in ZARPAZOS:
				if _pasa(z[0]):
					var fuerte: bool = float(z[1]) > 0.6
					if _pegar(_en(0.06, 1.58), 0.88, float(z[1])) and fuerte:
						_empujar(0.25, 1.0, m.global_position)
						_sacudir(0.12, 0.25)
		"brindis":
			_brindis()
		"serenata":
			_serenata()
		"lampara":
			if _pasa(1.73):
				var c := _en(0, 1.50)
				_levantar(c, 1.4, Color(1.0, 0.72, 0.35))
				_sacudir(0.22, 0.4)
				if _pegar(c, 1.05, 1.4):
					_empujar(0.22, 0.8, c - _dir * 0.6)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.4, 0.45, 1.4))
			for t in [2.07, 2.40]:
				if _pasa(t):
					_pegar(_en(0, 1.50), 1.05, 0.2)
		"lagrimas":
			if _t > 1.52 and _t < 2.98:
				if _pegar(_en(-0.55, _entre(OLA_T, OLA_Z, _t)), 0.55, 1.5, "ola", _en(0.55, _entre(OLA_T, OLA_Z, _t))):
					_empujar(0.55, 2.4, m.global_position)
					_sacudir(0.10, 0.2)
				if _alcanzo:
					_volar(_jugador(), 0.55, 0.35)
		"luna":
			_luna()
		"tocata":
			_tocata()
		"rabieta":
			_rabieta()


## Avanza de puntillas detrás de las estocadas mientras el jugador siga delante; al que se hace a un lado, lo pierde.
func _estocadas(delta: float) -> void:
	var j := _jugador()
	if _t > 0.18 and _t < 1.24 and j != null and m.puede_mover_estados:
		var d := _plano(j.global_position - m.global_position)
		var largo := d.dot(_dir)
		var falta := minf(largo - 1.12 * float(m._escala), 2.0 * delta)
		if falta > 0.0 and _corre_ < 1.4 and (d - _dir * largo).length() < 0.9:
			var p := m.global_position + _dir * falta
			if _celda_ok(p, m.global_position):
				m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
				_corre_ += falta
	for e in ESTOCADAS:
		if _pasa(e[0]) and _pegar(_en(0, 0.75), 0.50, float(e[1]), "", _en(0, float(e[2]) + 0.35)) and float(e[1]) > 0.6:
			_empujar(0.25, 1.3, m.global_position)
			_sacudir(0.10, 0.2)


## Agita la capa como un torero. Si le pegan de cerca, lo esquiva, le pasa por el lado y lo pincha por la espalda; si nadie embiste, la guarda.
func _ole(delta: float) -> void:
	if _t < 1.05:
		_mirar_jugador()
		return
	if _t0 < 1.05:
		var j := _jugador()
		if not _dados.has("ole") and m.replica and _aguarda(1.04, delta):
			return
		var a := Vector3.INF
		if _dados.has("ole") and j != null:
			var d := _plano(j.global_position - m.global_position)
			_dir = d.normalized() if d.length() > 0.1 else _frente()
			_desde = m.global_position
			a = j.global_position + (_dir * 0.92 + Vector3(_dir.z, 0, -_dir.x) * 0.22) * float(m._escala)
			if not m.puede_mover_estados or d.length() > 3.4 or not _celda_ok(a, _desde):
				a = Vector3.INF
		if a == Vector3.INF:
			if not m.replica:
				m.le_cortaron()
			_soltar()
			_tocar("Guardia", 0.25)
			return
		_dados["va"] = a
		_dados["donde"] = Vector3(j.global_position.x, _suelo(j.global_position), j.global_position.z)
		_marcar(_dados["donde"], 0.72, 1.70 - 1.05)
	m._mirar(_dir)
	if _t < 1.62:
		var u := smoothstep(1.05, 1.52, _t)
		var p: Vector3 = _desde.lerp(_dados["va"], u) + Vector3(_dir.z, 0, -_dir.x) * 0.70 * float(m._escala) * sin(PI * u)
		m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
	if _pasa(1.70):
		if _pegar(_dados["donde"], 0.66, 1.2):
			_empujar(0.28, 1.2, m.global_position)
			_sacudir(0.10, 0.2)
		if _alcanzo:
			_volar(_jugador(), 0.36, 0.5)


## Lo envuelve en la capa, a la altura del cuello, y le da tres mordiscos. Aturdido de 1 segundo; después lo suelta solo.
func _abrazo() -> void:
	if _pasa(0.80) and _pegar(_en(0, 0.92), 0.74, 0.3):
		_encerrar()
	if not _lo_tiene(1.80):
		return
	var lugar := _preso.global_position - _dir * 0.80 * float(m._escala)      # queda justo delante suyo
	if _t < 1.2 and m.puede_mover_estados and _celda_ok(lugar, m.global_position):
		var p := m.global_position.lerp(lugar, 0.25)
		m.global_position = Vector3(p.x, m.global_position.y, p.z)
	for t in MUERDE_T:
		if _pasa(t):
			_pegar(_preso.global_position, 1.0, 0.3)
			if _jugador() != _preso:
				return
	if _t >= 1.80:
		_pegar(_preso.global_position, 1.0, 0.3)
		_soltar_preso(false)
		_empujar(0.25, 1.3, m.global_position)


## Lo mete en su ataúd y le clava tres sables, como el mago de feria que es. Aturdido de 1,5 segundos, el más largo; después la tapa se abre sola.
func _caja() -> void:
	if _pasa(0.73):
		_sacudir(0.10, 0.2)
		if _pegar(_en(0, 1.22), 0.72, 0.2):
			_encerrar()
	if not _lo_tiene(2.23):
		return
	var c := _cuerpo_de(_preso)
	if _t >= 0.80 and _t < 2.23 and c != null and c != _preso:   # ya cerró la tapa: está adentro
		c.visible = false
	for t in SABLES_T:
		if _pasa(t):
			_pegar(_preso.global_position, 1.0, 0.45)
			_sacudir(0.07, 0.12)
			if _jugador() != _preso:
				return
	if _t >= 2.23:
		_pegar(_preso.global_position, 1.0, 0.25)
		_soltar_preso(false)
		_aplastar(_jugador(), Vector3(0.75, 1.2, 0.75))
		_empujar(0.22, 0.9, m.global_position)


## Crescendo lo amarra con el pentagrama: no camina, pero puede pegar. Se corta solo con la última nota.
func _serenata() -> void:
	var c := _en(0, 1.38)
	if _pasa(1.33) and _pegar(c, 0.80, 0.15):
		_encerrar()
	for t in NOTAS_T:
		if _pasa(t):
			_pegar(c, 0.80, 0.15)
	if _pasa(2.73):
		if _pegar(c, 0.85, 0.65):
			_sacudir(0.10, 0.2)
	if _lo_tiene(2.73) and _t >= 2.73:
		_soltar_preso(false)


## La luna roja lo levanta en su luz y lo suelta. Aturdido de 1 segundo, el tiempo que está arriba.
func _luna() -> void:
	if _pasa(1.45):
		Luz.columna(_mundo(), _en(0, 1.65), 0.85 * float(m._escala), 4.2, 1.35, Color(1.0, 0.10, 0.16), Color(1.0, 0.55, 0.55))
	if _pasa(1.60) and _pegar(_en(0, 1.65), 0.88, 0.1):
		_encerrar()
	if _lo_tiene(2.60):
		var c := _cuerpo_de(_preso)
		if c != null and c != _preso:
			c.position = Vector3(0, 0.95 * smoothstep(1.60, 1.90, _t) * (1.0 - pow(smoothstep(2.40, 2.60, _t), 2.0)), 0)
		for t in LUNA_T:
			if _pasa(t):
				_pegar(_preso.global_position, 1.0, 0.12)
				if _jugador() != _preso:
					return
	if _pasa(2.60):
		_levantar(_en(0, 1.65), 1.4, SANGRE)
		if _preso != null:
			_pegar(_preso.global_position, 1.0, 1.2)
			_sacudir(0.20, 0.35)
			_soltar_preso(false)
			_aplastar(_jugador(), Vector3(1.4, 0.45, 1.4))


## Un vampiro de jugo lo muerde a distancia; por cada mordisco que dio, brinda y queda cubierto (la vida la lleva el servidor: curarse no puede).
func _brindis() -> void:
	for t in SORBOS_T:
		if _pasa(t):
			_pegar(_en(0, 1.50), 0.70, 0.5)
			if _alcanzo:                                         # (en las copias también: ahí se lo ve brindar igual)
				_dados["sorbos"] = int(_dados.get("sorbos", 0)) + 1
	if _pasa(3.05) and int(_dados.get("sorbos", 0)) > 0:
		_reserva = minf(_reserva + float(m.vida_max) * 0.05 * int(_dados["sorbos"]), float(m.vida_max) * 0.15)
		if _tam > 0.03:
			Globo.decir(_mundo(), m, alto * float(m._escala) + 0.25, "¡A su salud!", false, 1.2, 0.85)
		if _calidad < 3:
			Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 1.2, 0.3, 0.4, Color(SANGRE, 0.8))


## Toca el órgano y cada nota saca un tubo del suelo donde está el jugador en ese momento; en el acorde final salen todos otra vez.
func _tocata() -> void:
	var j := _jugador()
	for i in TUBOS_T.size():
		if _pasa(float(TUBOS_T[i]) - 0.72):
			var p := j.global_position if j != null else _en(0, 1.75)
			var d := _plano(p - m.global_position)
			if d.length() > 7.0:                                 # hasta ahí llega la música
				p = m.global_position + d.normalized() * 7.0
			p.y = _suelo(p)
			_tubos.append(p)
			_marcar(p, 0.62, 0.72)
		if _pasa(TUBOS_T[i]) and i < _tubos.size():
			_sacudir(0.07, 0.15)
			_brotar(_tubos[i], 0.8)
			_pegar(_tubos[i], 0.58, 0.35)
			if _alcanzo:
				_volar(_jugador(), 0.32, 0.45)
	if _pasa(TODOS_T - 0.75):
		for p in _tubos:
			_marcar(p, 0.68, 0.75)
	if _pasa(TODOS_T):
		_sacudir(0.24, 0.6)
		for i in _tubos.size():
			_brotar(_tubos[i], 1.0)
			if _pegar(_tubos[i], 0.64, 1.0, "todos"):
				_empujar(0.30, 1.2, _tubos[i])
			if _alcanzo:
				_volar(_jugador(), 0.45, 1.1)


## Astillas y luz al pie de un tubo (las de la animación están donde salían en el video, no donde sale este).
func _brotar(p: Vector3, f: float) -> void:
	if _calidad >= 3 or _tam < 0.03:
		return
	Luz.soltar(_mundo(), p + Vector3.UP * 0.15, {"tex": "chispa", "n": int(7 * f), "vida": 0.45, "r": 0.18, "abre": 60.0, "vel": [1.6 * f, 3.4 * f], "freno": 2.0,
			"grav": Vector3(0, -7, 0), "tam": [0.10, 0.22], "color": Luz.ORO})
	Luz.onda(_mundo(), p + Vector3.UP * 0.06, 0.2, 0.75 * f, 0.28, Color(1.0, 0.80, 0.45, 0.7))


func _rabieta() -> void:
	_encarar()
	if _pasa(1.35) and _tam > 0.03:
		Globo.decir(_mundo(), m, alto * float(m._escala) + 0.3, "¡¿Un TRES?!", true, 1.4)
	for o in ONDAS:
		var t := float(o[0])
		var r := float(o[1])
		if _pasa(t - 0.80):
			_marcar(m.global_position, r + 0.08, 0.80)
		if _pasa(t):
			_levantar(m.global_position, 0.7 * r, SANGRE)
			_sacudir(0.10 + 0.05 * r, 0.35)
			if _pegar(m.global_position, r, 0.9):
				_empujar(0.22, 0.6, m.global_position)


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_rabio = false                                           # volvió a su lugar: el próximo encuentro empieza de nuevo
		_reserva = 0.0
	_mover_cuerpos(delta)
	if _sale != Vector3.ZERO and _nombre not in ["taladro", "rasante"]:      # se lo cortaron: se queda donde estaba su cuerpo
		_sale = _sale.move_toward(Vector3.ZERO, 6.0 * delta)
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Las notas que se le escapan al violín cuando está quieto: solo de muy cerca.
func _tocar(clip: String, mezcla := 0.18, ritmo := 1.0) -> void:
	super(clip, mezcla, ritmo)
	if _efectos != null and clip == "Idle":
		_efectos.visible = _nivel == 0 and _calidad < 2


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, _tono := 1.0) -> void:
	_callar()
	if _preso != null:
		_soltar_preso()
	super(clip, que, mezcla, ritmo, planta, sonido, db, 1.0)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.2:
		_callar()
	super()
	if _preso != null:
		_soltar_preso()
	_lo_atrapo = false
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 0.5)
	if ATAQUES.has(era) or era in ["rabieta", "sorpresa"]:
		_pausa = randf_range(0.4, 1.0) if era == "sorpresa" else randf_range(2.0, 3.6)


## Pasea caminando, se apura de puntillas y, si el jugador está lejos, vuela.
func _andar(delta: float) -> void:
	if _v <= 0.3:
		_marcha = 0
		super(delta)
		return
	var antes := _marcha
	_marcha = 2 if _v > (1.8 if _marcha == 2 else 2.2) else (1 if _v > (0.95 if _marcha >= 1 else 1.15) else 0)
	_corre = _marcha > 0
	_descanso = maxf(_descanso, 1.2)
	match _marcha:
		0:
			_tocar("Caminar", 0.18, clampf(_v / v_camina, 0.6, 1.9))
			_pisar(delta, 0.60, paso_sonido, 7.0)
		1:
			_tocar("Correr", 0.12, clampf(_v / v_corre, 0.7, 1.6))
			_pisar(delta, 0.57, paso_sonido, 9.0)
		2:
			_tocar("Volar", 0.16 if antes < 2 else 0.12, clampf(_v / 2.1, 0.8, 1.7))
			_pisar(delta, 0.60, "murcielago_aletazo", 11.0)


func _pisar(delta: float, cada: float, que: String, hasta: float) -> void:
	_zancada += delta * anim.speed_scale
	if _zancada > cada:
		_zancada = 0.0
		_sonar(que, 0.0, 1.0, hasta)


## Corre lo que cae hasta donde está el jugador, saca cada tubo donde toca y, en el abrazo, lo sube hasta el cuello.
func _animar(delta: float) -> void:
	super(delta)
	if not _se_ve and m._estado != "ko":
		return
	var va := 0.0
	var y := 0.0
	var alza := 0.0
	var meta := 1.0
	if _que == ACCION and PLAN.has(_nombre):
		var p: Array = PLAN[_nombre]
		if str(p[6]) == "suelo" and _t >= float(p[0]):
			va = _corre_ * smoothstep(float(p[4]), float(p[5]), _t)
			meta = float(p[1]) * 0.85
			if absf(va) > 0.3:                                   # si el piso de allá está más alto o más bajo
				y = clampf(_suelo(_en(0, float(p[1]))) - m.global_position.y, -1.6, 1.6) / float(m._escala)
		elif _nombre == "abrazo" and _preso != null or _dados.has("alza"):
			_dados["alza"] = true
			alza = 0.42 * smoothstep(0.80, 0.98, _t) * (1.0 - smoothstep(1.86, 2.10, _t))
	if va == 0.0 and alza == 0.0 and _nombre != "tocata":
		_reponer()
		return
	if alza != 0.0:
		_correr_hueso(_hueso_cuerpo, Vector3(0, alza, 0))
	if _nombre == "tocata":
		_poner_tubos()
		return
	for f in _fx:
		if esq.get_bone_pose_scale(f[0]).x < 0.05:
			continue
		if va != 0.0:
			var q := clampf(_en_reposo(f[0]).z / (float(f[1]) if float(f[1]) > 0.0 else meta), 0.0, 1.0)
			_correr_hueso(f[0], Vector3(0, y * q, va * q))
		elif alza != 0.0:
			_correr_hueso(f[0], Vector3(0, alza, 0))


## Dónde dejó la animación un hueso, aunque ya lo haya corrido.
func _en_reposo(b: int) -> Vector3:
	var p := esq.get_bone_pose_position(b)
	return _puse[b][0] if _puse.has(b) and p.is_equal_approx(_puse[b][1]) else p


func _correr_hueso(b: int, cuanto: Vector3) -> void:
	var p := _en_reposo(b)
	_puse[b] = [p, p + cuanto]
	esq.set_bone_pose_position(b, p + cuanto)


func _reponer() -> void:
	for b in _puse:
		if esq.get_bone_pose_position(b).is_equal_approx(_puse[b][1]):
			esq.set_bone_pose_position(b, _puse[b][0])
	_puse.clear()


## Los tubos salen donde estaba el jugador en cada nota. Las chispas de la animación, que salían en otro lado, se apagan (las pone _brotar).
func _poner_tubos() -> void:
	var al_modelo := esq.global_transform.affine_inverse()
	for f in _fx:
		var n: String = f[2]
		var cual := -1
		if n.begins_with("FxColumna"):
			cual = int(n.trim_prefix("FxColumna")) % 6
		elif n in ["FxOnda", "FxGrieta"]:
			cual = 0
		elif _t > 0.98 and (n.begins_with("FxChispa") or n.begins_with("FxEstrella") or n.begins_with("FxPolvo")):
			esq.set_bone_pose_scale(f[0], Vector3.ONE * 0.001)
			continue
		if cual < 0 or cual >= _tubos.size():
			continue
		var p: Vector3 = al_modelo * _tubos[cual]
		var r := _en_reposo(f[0])
		_correr_hueso(f[0], Vector3(p.x - r.x, p.y, p.z - r.z))


func _morir(delta: float) -> void:
	var recien := _muerto < 0.0
	if recien:
		_devolver_todos()
	super(delta)
	if recien:
		_sonar("murcielago_muere")
