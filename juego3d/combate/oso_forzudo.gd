extends "res://juego3d/combate/criatura_comun.gd"
## Oso forzudo ("kit": "oso_nieves" en monstruos.json): Tonelada, un campeón de sumo que carga una montaña chica en la espalda, y Gramo, el
## lemming de treinta gramos que lo entrena desde su moño. Lo común a todas las criaturas está en criatura_comun.gd; lo suyo:
##   tranquilo      pasea con la montaña puesta. Al verte la suelta (atraviesa el piso) y pelea sin ella; cuando se le pasa, mete el brazo al
##                  hoyo y la saca
##   golpe normal   palmada de un lado o del otro, empujón o barrigazo. Mismo daño y al mismo ritmo que el oso de antes
##   físicos        lluvia de palmadas · embestida · panzazo · engañagatos · llave · da vuelta el piso · roca de hielo · el montañazo
##   mágicos        pisotón de hielo · avalancha · la sal de la suerte · el aplauso de la montaña · cerebro congelado · abanicazo ·
##                  ocho brazos de aurora · la Osa Mayor
##   rabieta        una sola vez, con menos de la mitad de la vida: «¡Con Gramo no!», tres olas cada vez más grandes
## Todo lo que pega se avisa en el piso con tiempo de salir caminando y cada especial va en lugar de golpes normales (pruebas/oso_forzudo.tscn
## lo mide). El único que agarra al jugador es la llave: cuenta como un aturdido de 1 segundo y lo suelta solo.
## Los segundos y los lugares son los de las animaciones (herramientas/oso_ataques.py), en bloques: _en() los pasa al mundo. Los sonidos salen
## de oso_sonido.py --juego, en esos mismos segundos.

const Globo := preload("res://juego3d/combate/globo_texto.gd")
const ROJO := Color(1.0, 0.30, 0.18, 0.95)
const HIELO := Color(0.55, 0.86, 1.0)
const NIEVE := [[0.0, Color(0.86, 0.94, 1.0, 0.0)], [0.12, Color(0.90, 0.96, 1.0, 0.75)], [1.0, Color(0.96, 0.98, 1.0, 0.0)]]
const LIGEROS := ["Idle", "Caminar", "Correr"]           # solo tienen copos y polvo: se dibujan si está muy cerca

## ataque: [segundo en que deja de apuntar, a cuánto delante suyo cae, cuánto se puede acercar o alejar (mínimo, máximo), entre qué segundos lo hace,
## y qué se mueve: "cuerpo" = va él, "suelo" = va solo lo que cae (él se queda en su lugar)]
const PLAN := {
	"palmadas": [0.20, 1.25, 0.0, 0.0, 0.0, 0.0, ""],
	"embestida": [0.80, 2.45, -0.9, 2.0, 1.20, 1.52, "cuerpo"],
	"panzazo": [0.62, 1.25, -0.6, 1.7, 0.74, 1.24, "cuerpo"],
	"engana": [0.20, 1.25, -0.2, 0.3, 0.20, 0.66, "cuerpo"],
	"llave": [0.22, 1.12, -0.3, 0.7, 0.24, 0.80, "cuerpo"],
	"losa": [0.40, 1.50, -0.3, 0.4, 0.40, 0.90, "cuerpo"],
	"roca": [1.35, 2.45, -1.1, 3.2, 1.86, 2.18, "suelo"],
	"montanazo": [1.05, 1.75, -0.6, 0.8, 1.05, 1.70, "cuerpo"],
	"puas": [0.55, 1.60, 0.0, 0.0, 0.0, 0.0, ""],
	"avalancha": [0.55, 1.60, 0.0, 0.0, 0.0, 0.0, ""],
	"sal": [1.00, 1.55, -0.6, 2.6, 1.05, 1.60, "suelo"],
	"aplauso": [1.00, 1.55, -0.5, 3.0, -1.0, 0.0, "suelo"],
	"ventisca": [2.05, 2.00, 0.0, 0.0, 0.0, 0.0, ""],
	"abanico": [0.85, 1.80, 0.0, 0.0, 0.0, 0.0, ""],
	"aurora": [0.95, 1.30, -0.3, 0.8, 0.95, 1.55, "cuerpo"],
	"osa": [2.45, 1.60, -0.7, 3.4, 2.45, 3.05, "suelo"],
}
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"palmadas": [0.0, 2.2, 10.0, 2.4, 1.0], "embestida": [1.3, 4.6, 12.0, 2.6, 1.0], "panzazo": [0.0, 3.0, 13.0, 2.2, 1.0],
	"engana": [0.0, 2.2, 10.0, 1.6, 1.0], "llave": [0.0, 1.9, 24.0, 1.3, 0.95], "losa": [0.0, 2.2, 14.0, 1.8, 1.0],
	"roca": [1.35, 5.8, 13.0, 2.6, 1.0], "montanazo": [0.6, 2.8, 18.0, 1.9, 0.85],
	"puas": [0.0, 3.0, 13.0, 2.1, 1.0], "avalancha": [1.2, 4.4, 16.0, 2.1, 1.0], "sal": [0.8, 4.2, 16.0, 1.9, 1.0],
	"aplauso": [0.9, 4.5, 17.0, 1.9, 0.95], "ventisca": [1.0, 3.8, 24.0, 1.6, 0.8], "abanico": [0.8, 4.0, 14.0, 2.1, 1.0],
	"aurora": [0.0, 2.2, 18.0, 1.7, 0.85], "osa": [1.0, 5.0, 32.0, 1.8, 0.65],
}
const ESPERA_DEL_RESTO := 1.8                            # segundos hasta que otro oso cercano puede empezar un especial: no llueven todos juntos

const PALMAS_T := [0.43, 0.60, 0.77, 0.93, 1.10, 1.27]
const EMBISTE_T := [1.10, 1.20, 1.30, 1.40, 1.50, 1.54, 1.60, 2.00, 2.10, 2.20, 2.30, 2.40, 2.50, 2.60, 2.70, 2.80, 2.90, 3.02]
const EMBISTE_Z := [0.0, 0.02, 0.18, 0.64, 1.47, 1.72, 1.76, 1.76, 1.69, 1.55, 1.36, 1.14, 0.91, 0.67, 0.44, 0.25, 0.10, 0.0]      # por dónde va el cuerpo
const SALTA_T := [0.66, 0.80, 0.90, 1.00, 1.10, 1.20, 1.33]
const SALTA_Y := [0.0, 0.55, 0.92, 1.07, 1.04, 0.89, 0.0]
const GIRA_T := [1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 1.80, 1.90]
const GIRA_A := [0.0, 0.05, 0.27, 0.80, 1.66, 2.93, 4.64, 6.76, 9.41, 12.57]      # hacia dónde apuntan sus manos en la llave: dos vueltas
const PUAS_T := [1.20, 1.30, 1.40, 1.50, 1.60, 1.70]
const PUAS_R := [0.83, 1.27, 1.71, 2.15, 2.59, 3.03]
const BOLA_T := [1.00, 1.20, 1.40, 1.60, 1.80, 2.00]      # la del medio; las dos de los lados van 0,70 s después
const BOLA_Z := [0.90, 1.36, 1.95, 2.62, 3.34, 4.10]
const SAL_T := [1.67, 1.80, 1.93, 2.07, 2.20, 2.33]
const COME_T := [1.00, 1.24, 1.48]
const SOPLA_T := [2.80, 3.00, 3.20, 3.40, 3.60, 3.80]
const TORNADO_T := [1.77, 1.90, 2.00, 2.10, 2.20, 2.40, 2.60, 2.87]
const TORNADO_Z := [1.01, 1.23, 1.45, 1.74, 2.05, 2.62, 3.04, 3.76]
const BRAZOS_T := [1.80, 1.93, 2.07, 2.20, 2.33, 2.47, 2.60]
const OLAS := [[2.53, 1.25], [3.07, 1.95], [3.60, 2.75]]

var cae_sola := true                 # estados.gd no lo tumba de lado: tiene lo suyo
var dura_aviso := 0.70               # segundos del aviso de su golpe normal: es grande y pesado, se lo ve venir
var v_paseo := 0.55                  # pasea sin apuro, con la montaña a cuestas

static var _turno := 0               # cuadro desde el que otro oso puede empezar un especial

var _montana := true                 # la lleva puesta (tranquilo) o la soltó (peleando)
var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se corre, él o lo que cae, para que llegue donde está el jugador
var _mas := 0.0                      # de eso, lo que hay que sumarle a los lugares de la animación
var _avanzo := 0.0                   # lo que caminó con las palmadas
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _alcanzo := false                # el último golpe lo agarró (también en las copias, donde no hace nada)
var _pausa := 1.2                    # respiro entre un especial y otro
var _espera := {}                    # ataque -> segundos para poder repetirlo
var _anterior := ""
var _rabio := false
var _reserva := 0.0                  # vida que le cubre la nieve que se comió
var _mastica := true                 # nadie le pegó desde el último bocado

var _sale := Vector3.ZERO            # cuánto se alejó de su lugar en la embestida: el monstruo de verdad va con su cuerpo
var _hueso_suelo := -1
var _reposo_suelo := Vector3.ZERO
var _corrido := false

var _lo_agarro := false              # en las copias: avisaron que la llave agarró al jugador
var _agarrado: Node3D = null         # el jugador al que está haciendo girar
var _movidos := {}                   # cuerpo de jugador -> [segundos que lleva en el aire, los que dura, cuánto sube, desde dónde]
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.369
	v_corre = 1.56
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Pesas": [3.0, "oso_pesas"], "Te": [2.2, "oso_te"], "Ritual": [2.2, "oso_ritual"], "Trampolin": [2.0, "oso_trampolin"], "Siesta": [1.6, "oso_siesta"],
	}
	golpes = {
		"Palmada": [0.40, 3.0, "oso_palmada"], "Zurda": [0.40, 3.0, "oso_zurda"], "Empujon": [0.46, 1.8, "oso_empujon"], "Barrigazo": [0.43, 1.4, "oso_barrigazo"],
	}
	contacto_voz = 0.385
	acciones = {
		"sorpresa": ["Te_vio", 1.0, 2.4, "oso_te_vio"], "gana": ["Celebra", 1.0, 5.6, "oso_celebra"], "burla": ["Burla", 1.0, 2.5, "oso_burla"],
		"palmadas": ["Palmadas", 1.0, 2.35, "oso_palmadas"], "embestida": ["Embestida", 1.0, 3.10, "oso_embestida"], "panzazo": ["Panzazo", 1.0, 3.10, "oso_panzazo"],
		"engana": ["Enganagatos", 1.0, 1.70, "oso_enganagatos"], "llave": ["Llave", 1.0, 2.70, "oso_llave"], "losa": ["Losa", 1.0, 2.60, "oso_losa"],
		"roca": ["Roca", 1.0, 2.90, "oso_roca"], "montanazo": ["Montanazo", 1.0, 3.70, "oso_montanazo"], "puas": ["Pisoton", 1.0, 2.40, "oso_pisoton"],
		"avalancha": ["Avalancha", 1.0, 3.10, "oso_avalancha"], "sal": ["Sal", 1.0, 2.80, "oso_sal"], "aplauso": ["Aplauso", 1.0, 2.70, "oso_aplauso"],
		"ventisca": ["Ventisca", 1.0, 4.20, "oso_ventisca"], "abanico": ["Abanicazo", 1.0, 3.00, "oso_abanicazo"], "aurora": ["Aurora", 1.0, 3.70, "oso_aurora"],
		"osa": ["Osa_Mayor", 1.0, 4.60, "oso_osa_mayor"], "rabieta": ["Rabieta", 1.0, 5.20, "oso_rabieta"],
	}
	voz = {"herido": ["oso_herido_1", "oso_herido_2", "oso_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "oso_paso"
	r_muerte = 1.3
	cuanto_cae = 6.5                   # hasta que Gramo levanta al oso entero
	rebote = 0.82
	humo = NIEVE


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	for a in ATAQUES:
		_espera[a] = randf_range(0.0, 2.5)


func _ready() -> void:
	super()
	if m.renacido and _se_ve and _tam > 0.02:
		_nube(m.global_position + Vector3.UP * 0.6, 12, 1.4 * float(m._escala))


func _montar() -> void:
	super()
	if anim == null or esq == null:
		return
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c != "Guardia" and c not in LIGEROS:
				con_efectos.append(c)
	_hueso_suelo = esq.find_bone("Suelo")
	if _hueso_suelo >= 0:
		_reposo_suelo = esq.get_bone_rest(_hueso_suelo).origin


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
		if float(_espera.get(k, 0.0)) <= 0.0 and dist >= float(a[0]) and dist <= float(a[1]) and vida <= float(a[4]) and k != _anterior:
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


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	if nombre == "sorpresa" and not _montana:                  # ya venía peleando: no hay montaña que soltar
		return false
	_dados.clear()
	_corre_ = 0.0
	_mas = 0.0
	_avanzo = 0.0
	_mastica = true
	if not super(nombre, mezcla):
		return false
	_montana = false
	return true


func al_atacar(contacto: float) -> void:
	_montana = false
	super(contacto)


## Lo hizo en el juego que lo maneja: acá quedan las mismas cuentas.
func _visto(accion: String, _puntos: Array) -> void:
	if ATAQUES.has(accion):
		_anterior = accion
		_espera[accion] = float(ATAQUES[accion][2])
	elif accion == "rabieta":
		_rabio = true


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+agarra":
		_lo_agarro = _nombre == "llave"
	else:
		super(nombre, puntos)


## La nieve que se comió lo cubre: la mitad de cada golpe se la lleva ella, hasta que se acaba.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if _reserva <= 0.0:
		return danio
	var para := mini(danio >> 1, ceili(_reserva))
	_reserva -= para
	if _calidad < 3:
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 0.4, 1.3, 0.3, Color(HIELO, 0.8))
	return danio - para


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
	Son.ef("impacto_contundente", objetivo, -11.0, 0.9)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.8, 0.8, 0.12, Color(1.0, 0.95, 0.82, 0.85))


func _estado_a(cual: String, s: float, valor: float, desde: Vector3) -> void:
	if m.replica:
		return
	var j := _jugador()
	var e: Estados = Estados.de(j) if j != null else null
	if e != null:
		e.aplicar(cual, s, valor, desde, m)


## Lo empuja `bloques` hacia el otro lado de `desde`, pero nunca al agua, a un barranco ni tan lejos de su casa que después tenga que dejarlo.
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


## Nieve que salta y un poco de luz fría donde pega fuerte (las púas, las ondas y los trozos vienen en la animación).
func _nevar(donde: Vector3, f: float) -> void:
	if _calidad >= 3:
		return
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.2, {"tex": "humo", "tapa": 1.0, "n": int(9 * f), "vida": 0.6, "r": 0.3 * f, "abre": 80.0, "vel": [1.2 * f, 3.0 * f], "freno": 4.0,
			"grav": Vector3(0, -1.5, 0), "tam": [0.25 * f, 0.6 * f], "curva": "crece", "color": NIEVE})
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 0.9, HIELO, 1.8 * f, 4.0 * f, 0.25)


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 1.0, db, tono, 0.0)
	if nombre != paso_sonido:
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
		if float(d[1]) <= 0.0:                               # lo tiene agarrado: lo mueve la llave
			continue
		d[0] = float(d[0]) + delta
		var u := clampf(float(d[0]) / float(d[1]), 0.0, 1.0)
		var q: Vector3 = Vector3(d[3]) * (1.0 - smoothstep(0.0, 0.8, u))
		c.position = Vector3(q.x, float(d[2]) * 4.0 * u * (1.0 - u), q.z)
		if u >= 1.0:
			_movidos.erase(c)


## Deja a los jugadores en su lugar, pase lo que pase (lo soltó, lo derrotaron, se fue).
func _devolver_todos() -> void:
	_agarrado = null
	_lo_agarro = false
	for c in _movidos:
		if is_instance_valid(c):
			c.position = Vector3.ZERO
	_movidos.clear()


func _soltar_agarrado() -> void:
	var j := _agarrado
	_agarrado = null
	_lo_agarro = false
	if j != null and is_instance_valid(j):
		_volar(j, 0.42, 0.9)


# ------------------------------------------------------------------ apuntar y acomodarse

## Mira al jugador, fija la puntería, avisa en el piso y se acerca lo que haga falta.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		_mirar_jugador()
		if accion == "aplauso":                                  # las manos ya se ven: lo siguen hasta que deja de apuntar
			var j := _jugador()
			if j != null:
				var quiere := clampf(_plano(j.global_position - m.global_position).length() / float(m._escala) - float(p[1]), float(p[2]), float(p[3]))
				_corre_ = lerpf(_corre_, quiere, 0.25)
	elif _pasa(float(p[0])):
		_fijar(accion)
	else:
		m._mirar(_dir)
	if str(p[6]) == "cuerpo":
		_acomodar(float(p[4]), float(p[5]), accion == "embestida")


func _fijar(accion: String) -> void:
	var p: Array = PLAN[accion]
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * float(p[1])
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	_desde = m.global_position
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


## Se corre entre dos momentos de la animación (corriendo, saltando o de un paso). En la embestida, además, el monstruo de verdad va con su cuerpo.
func _acomodar(t0: float, t1: float, embiste: bool) -> void:
	if _t < float(PLAN[_nombre][0]) or (_corre_ == 0.0 and not embiste):
		return
	var p := _desde + _dir * _corre_ * smoothstep(t0, t1, _t)
	_sale = _dir * _entre(EMBISTE_T, EMBISTE_Z, _t) * float(m._escala) if embiste else Vector3.ZERO
	p += _sale
	m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
	if embiste:
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


## Dónde va a caer todo, en cuanto deja de apuntar.
func _avisar(accion: String) -> void:
	var t0 := float(PLAN[accion][0])
	match accion:
		"palmadas":
			_franja(_en(0, 0.6), _en(0, 2.7), 0.80, 1.73 - t0)
		"embestida":
			_franja(_en(0, 0.6 - _mas), _en(0, 2.7), 0.95, 1.50 - t0)
		"panzazo":
			_marcar(_en(0, 1.25), 1.10, 1.33 - t0)
		"engana":
			_marcar(_en(0, 1.10), 1.10, 0.87 - t0)
		"llave":
			_marcar(_en(0, 1.15), 0.85, 0.90 - t0)
		"losa":
			_franja(_en(0, 0.9), _en(0, 2.5), 0.90, 1.13 - t0)
		"roca":
			_marcar(_en(0, 2.45), 1.05, 2.20 - t0)
		"montanazo":
			_marcar(_en(0, 1.75), 1.40, 1.93 - t0)
		"puas":
			for i in [-1, 0, 1]:
				var a := deg_to_rad(30.0 * i)
				_franja(_en(sin(a) * 0.7, cos(a) * 0.7), _en(sin(a) * 3.1, cos(a) * 3.1), 0.38, 1.60 - t0)
		"avalancha":
			_franja(_en(0, 0.8), _en(0, 4.2), 0.60, 1.60 - t0)
		"sal":
			_marcar(_en(0, 1.55), 1.10, 2.33 - t0)
		"aplauso":
			_franja(_en(-1.5, 1.55), _en(1.5, 1.55), 0.72, 1.80 - t0)
		"ventisca":
			_franja(_en(0, 0.7), _en(0, 4.0), 1.05, 3.30 - t0)
		"abanico":
			_franja(_en(0, 0.9), _en(0, 4.0), 0.75, 2.30 - t0)
		"aurora":
			_marcar(_en(0, 1.35), 1.20, 2.60 - t0)
		"osa":
			_marcar(_en(0, 1.60), 1.30, 3.73 - t0)


# ------------------------------------------------------------------ cada ataque

func _paso(accion: String, delta: float) -> void:
	if PLAN.has(accion):
		_preparar(accion)
	match accion:
		"sorpresa":
			if _pasa(0.86):                                    # la montaña cae y atraviesa el piso
				_sacudir(0.10, 0.25)
				_nevar(m.global_position - _frente() * 0.6, 1.1)
		"palmadas":
			_palmadas(delta)
		"embestida":
			if _t > 1.28 and _t < 1.62:
				var c := _en(0, _entre(EMBISTE_T, EMBISTE_Z, _t) + 0.45)
				if _pegar(c, 0.95, 1.8, "topon"):
					_empujar(0.38, 2.8, m.global_position - _dir)
					_sacudir(0.16, 0.3)
				if _alcanzo:
					_volar(_jugador(), 0.45, 0.9)
		"panzazo":
			sube = maxf(0.0, _entre(SALTA_T, SALTA_Y, _t)) * float(m._escala)      # el nombre y la barra saltan con él
			if _pasa(1.33):
				var c := _en(0, 1.20)
				_nevar(c, 1.2)
				_sacudir(0.18, 0.35)
				if _pegar(c, 1.05, 1.7):
					_empujar(0.25, 1.1, c - _dir * 0.6)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.45, 0.45, 1.45))
		"engana":
			if _pasa(0.87):
				if _pegar(_en(0, 1.10), 1.02, 0.7):
					_empujar(0.30, 2.4, m.global_position)
					_sacudir(0.10, 0.2)
		"llave":
			_llave()
		"losa":
			if _pasa(1.13):
				if _pegar(_en(0, 0.95), 0.85, 0.7, "", _en(0, 2.45)):
					_empujar(0.50, 1.6, m.global_position)
					_sacudir(0.14, 0.25)
				if _alcanzo:
					_dados["sube"] = true
					_volar(_jugador(), 0.54, 1.6)
			if _pasa(1.67) and _dados.has("sube"):               # y cae
				var j := _jugador()
				if j != null:
					_pegar(j.global_position, 1.0, 0.8)
					_aplastar(j, Vector3(1.3, 0.6, 1.3))
		"roca":
			if _pasa(2.20):
				var c := _en(0, 2.45)
				_nevar(c, 1.3)
				_sacudir(0.16, 0.3)
				if _pegar(c, 0.98, 1.8):
					_empujar(0.25, 1.0, c - _dir * 0.6)
		"montanazo":
			if _pasa(1.93):
				var c := _en(0, 1.75)
				_nevar(c, 1.7)
				_sacudir(0.26, 0.5)
				if _pegar(c, 1.32, 2.3):
					_empujar(0.30, 1.6, c - _dir * 0.8)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.4, 0.45, 1.4))
		"puas":
			for i in 6:
				if _pasa(PUAS_T[i]):
					for f in [-1, 0, 1]:
						var a := deg_to_rad(30.0 * f)
						if _pegar(_en(sin(a) * float(PUAS_R[i]), cos(a) * float(PUAS_R[i])), 0.42, 1.6, "puas"):
							_estado_a("frenado", 2.0, 35.0, m.global_position)
							_sacudir(0.08, 0.15)
		"avalancha":
			if _t > 1.10 and _t < 2.04:
				if _pegar(_en(0, _entre(BOLA_T, BOLA_Z, _t)), 0.58, 1.0, "medio"):
					_empujar(0.25, 0.9, m.global_position)
			if _pasa(1.20):
				for x in [-0.98, 0.98]:
					_franja(_en(x, 0.8), _en(x, 4.2), 0.60, 1.10)
			if _t > 1.80 and _t < 2.74:
				for x in [-0.98, 0.98]:
					if _pegar(_en(x, _entre(BOLA_T, BOLA_Z, _t - 0.70)), 0.55, 1.0, "lados"):
						_empujar(0.25, 0.9, m.global_position)
		"sal":
			for i in 6:
				if _pasa(SAL_T[i]):
					_pegar(_en(0, 1.55), 1.05, 0.30)
		"aplauso":
			if _pasa(1.80):
				var c := _en(0, 1.55)
				_nevar(c, 1.4)
				_sacudir(0.20, 0.35)
				_pegar(_en(-1.45, 1.55), 0.66, 1.9, "", _en(1.45, 1.55))
				if _alcanzo:
					_aplastar(_jugador(), Vector3(0.45, 1.3, 1.1))
		"ventisca":
			_ventisca()
		"abanico":
			if _t > 1.77 and _t < 2.90:
				var c := _en(0, _entre(TORNADO_T, TORNADO_Z, _t))
				if _pegar(c, 0.70, 1.6, "tornado"):
					_empujar(0.60, 1.8, m.global_position)
				if _alcanzo:
					_volar(_jugador(), 0.75, 1.5)
		"aurora":
			for i in 7:
				if _pasa(BRAZOS_T[i]):
					_pegar(_en(0, 1.30), 1.10, 0.16)
			if _pasa(2.93):
				_nevar(_en(0, 1.30), 1.0)
				_sacudir(0.14, 0.25)
				if _pegar(_en(0, 1.30), 1.15, 0.95):
					_empujar(0.30, 2.0, m.global_position)
		"osa":
			if _pasa(3.73):
				var c := _en(0, 1.60)
				_nevar(c, 1.8)
				_sacudir(0.28, 0.6)
				if _pegar(c, 1.22, 2.5):
					_empujar(0.30, 1.3, c - _dir * 0.8)
				if _alcanzo:
					_aplastar(_jugador(), Vector3(1.4, 0.4, 1.4))
		"rabieta":
			_rabieta()


## Avanza detrás de las palmadas mientras el jugador siga delante; al que se hace a un lado, lo pierde.
func _palmadas(delta: float) -> void:
	var j := _jugador()
	if _t > 0.35 and _t < 1.65 and j != null and m.puede_mover_estados:
		var d := _plano(j.global_position - m.global_position)
		var largo := d.dot(_dir)
		var falta := minf(largo - 1.20 * float(m._escala), 2.2 * delta)
		if falta > 0.0 and _avanzo < 1.8 and (d - _dir * largo).length() < 1.0:
			var p := m.global_position + _dir * falta
			if _celda_ok(p, m.global_position):
				m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
				_avanzo += falta
	for t in PALMAS_T:
		if _pasa(t):
			if _pegar(_en(0, 1.15), 0.85, 0.20):
				_empujar(0.12, 0.28, m.global_position)
	if _pasa(1.73):
		if _pegar(_en(0, 1.25), 0.95, 0.90):
			_empujar(0.30, 2.0, m.global_position)
			_sacudir(0.14, 0.25)


## Lo agarra de la cintura, le da dos vueltas y lo tira. Es su único agarre: un aturdido de 1 segundo, y lo suelta solo.
func _llave() -> void:
	if _pasa(0.90) and _pegar(_en(0, 1.15), 0.85, 0.45):
		_estado_a("aturdido", 1.0, 0.0, m.global_position)
		var j := _jugador()
		var suyo := Estados.si_hay(j)
		if suyo != null and suyo.tiene("aturdido"):              # el que es inmune recibe el golpe, pero no lo hace girar
			_agarrar(j)
			m.avisar_acto("+agarra")
	if _lo_agarro and _agarrado == null and _t >= 0.90 and _t < 1.85:
		_agarrar(_jugador())
	if _agarrado == null:
		return
	var e := Estados.si_hay(_agarrado) if is_instance_valid(_agarrado) else null
	if _jugador() != _agarrado or (not m.replica and _t < 1.85 and (e == null or not e.tiene("aturdido"))):
		_soltar_agarrado()                                       # se libró antes (una carta, un escudo, lo derrotaron)
		return
	if _t < 1.90:
		var c := _cuerpo_de(_agarrado)
		var a := atan2(_dir.x, _dir.z) + _entre(GIRA_T, GIRA_A, _t)
		var lejos := 1.02 * float(m._escala)
		var va := m.global_position + Vector3(sin(a), 0, cos(a)) * lejos - _agarrado.global_position
		var entra := smoothstep(0.90, 1.10, _t)
		c.position = Vector3(va.x * entra, 0.35 * entra, va.z * entra)
		return
	_pegar(_agarrado.global_position, 1.0, 1.2)
	_sacudir(0.16, 0.3)
	_soltar_agarrado()
	_empujar(0.42, 3.0, m.global_position)


func _agarrar(j: Node3D) -> void:
	_lo_agarro = false
	var c := _cuerpo_de(j)
	if c == null or c == j:
		return
	_agarrado = j
	_movidos[c] = [0.0, 0.0, 0.0, Vector3.ZERO]


## Come nieve (cada bocado sin que le peguen lo cubre un poco más), se le congela el cerebro y le sale una ventisca.
func _ventisca() -> void:
	for t in COME_T:
		if _pasa(t):
			if _mastica:
				_reserva = minf(_reserva + float(m.vida_max) * 0.05, float(m.vida_max) * 0.15)
				if _calidad < 3:
					Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 1.3, 0.4, 0.3, Color(HIELO, 0.7))
			_mastica = true
	for t in SOPLA_T:
		if _pasa(t):
			if _pegar(_en(0, 1.0), 0.95, 0.30, "", _en(0, 3.6)):
				_empujar(0.15, 0.40, m.global_position)
				_estado_a("frenado", 1.5, 35.0, m.global_position)


func _rabieta() -> void:
	_encarar()
	if _pasa(1.95) and _tam > 0.03:
		Globo.decir(_mundo(), m, alto * float(m._escala) + 0.35, "¡Con Gramo no!", true, 1.5)
	for i in 3:
		var t := float(OLAS[i][0])
		var r := float(OLAS[i][1])
		if _pasa(t - 0.75):
			_marcar(m.global_position, r + 0.08, 0.75)
		if _pasa(t):
			_nevar(m.global_position, 1.1 + 0.3 * i)
			_sacudir(0.16 + 0.05 * i, 0.35)
			if _pegar(m.global_position, r, 0.9):
				_empujar(0.25, 0.8, m.global_position)


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_rabio = false                                           # volvió a su lugar: el próximo encuentro empieza de nuevo
		_reserva = 0.0
	if _clip == "Se_calma" and _que == GESTO and _t > 2.2:
		_montana = true                                          # ya la sacó del hoyo
	_mover_cuerpos(delta)
	if _sale != Vector3.ZERO and _nombre != "embestida":         # se la cortaron: se queda donde estaba su cuerpo
		_sale = _sale.move_toward(Vector3.ZERO, 6.0 * delta)
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


func _tocar(clip: String, mezcla := 0.18, ritmo := 1.0) -> void:
	super(clip, mezcla, ritmo)
	if _efectos != null and clip in LIGEROS:
		_efectos.visible = _nivel == 0 and _calidad < 2


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, _tono := 1.0) -> void:
	_callar()
	if _agarrado != null:
		_soltar_agarrado()
	super(clip, que, mezcla, ritmo, planta, sonido, db, 1.0)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.2:
		_callar()
	super()
	if _agarrado != null:
		_soltar_agarrado()
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 0.5)
	if ATAQUES.has(era) or era in ["rabieta", "sorpresa"]:
		_pausa = randf_range(0.4, 1.0) if era == "sorpresa" else randf_range(2.0, 3.6)


## Tranquilo va con la montaña puesta; peleando (y mientras vuelve a su casa) sin ella. Cuando se le pasa, la saca del hoyo.
func _andar(delta: float) -> void:
	var pelea: bool = _en_pelea() or m._estado in ["caza", "vuelta"]
	if pelea:
		_montana = false
	if _montana:
		if _v > 0.25:
			_corre = false
			_tocar("Caminar", 0.20, clampf(_v / v_camina, 0.6, 1.8))
			_pisar(delta, 0.70)
			_descanso = maxf(_descanso, 1.2)
		else:
			super(delta)
		return
	if _v > 0.25:
		_corre = true
		_tocar("Correr", 0.12, clampf(_v / v_corre, 0.5, 1.8))
		_pisar(delta, 0.70)
		return
	_corre = false
	if pelea:
		_tocar("Guardia", 0.18)
	elif not _se_ve:
		_montana = true
	else:
		_una_vez("Se_calma", GESTO, 0.18, 1.0, 0.0, "oso_se_calma")
		if not m.replica and m._estado == "paseo":
			m._espera = maxf(float(m._espera), _fin + 0.2)


func _pisar(delta: float, cada: float) -> void:
	_zancada += delta * anim.speed_scale
	if _zancada > cada:
		_zancada = 0.0
		_sonar(paso_sonido, 0.0, 1.0, 10.0)


func _doler(cuanto: float, primera: bool) -> void:
	_mastica = false
	super(cuanto, primera)


## Corre lo que cae hasta donde está el jugador: los efectos del modelo cuelgan del hueso «Suelo».
func _animar(delta: float) -> void:
	super(delta)
	if _hueso_suelo < 0:
		return
	var va := 0.0
	if _que == ACCION and PLAN.has(_nombre) and str(PLAN[_nombre][6]) == "suelo":
		var p: Array = PLAN[_nombre]
		va = _corre_ * (1.0 if float(p[4]) < 0.0 else smoothstep(float(p[4]), float(p[5]), _t))
	if va == 0.0 and not _corrido:
		return
	_corrido = va != 0.0
	var y := 0.0
	if _corrido and absf(va) > 0.3 and _t >= float(PLAN[_nombre][0]):      # si el piso de allá está más alto o más bajo
		y = clampf(_suelo(_en(0, float(PLAN[_nombre][1]))) - m.global_position.y, -1.6, 1.6) / float(m._escala) * clampf(va / _corre_, 0.0, 1.0)
	esq.set_bone_pose_position(_hueso_suelo, _reposo_suelo + Vector3(0, y, va))


func _morir(delta: float) -> void:
	var recien := _muerto < 0.0
	if recien:
		_devolver_todos()
	super(delta)
	if recien:
		_sonar("oso_muere")
