extends "res://juego3d/combate/criatura_elite.gd"
## Dragón Esmeralda, jefe de los Picos del Aullido ("kit" en monstruos.json). El último de su montaña: hace mil años que cuida un huevo que todavía no
## nace, y cada herida que le hicieron le sanó en esmeralda. Es grande, viejo y serio: casi no se apura, avisa con el cuerpo y pega una vez, bien.
## Con toda la vida pelea con el cuerpo; a media vida alguien miró el huevo («¡A ELLA NO!»), se le encienden las heridas y salen los de esmeralda.
## Lo común a los grandes está en criatura_elite.gd; lo suyo:
##   golpe normal   manotazo o mordisco. Mismo daño y mismo ritmo que el dragón de antes
##   zarpazo        barre todo lo que tiene delante: atrás, o a un costado
##   dentellada     estira el cuello en línea recta: al costado
##   coletazo       gira entero y la cola pasa a la altura de las rodillas: se salta, o se sale del círculo
##   derrumbe       se para en dos patas y deja caer la montaña: hay que salir de abajo
##   aletazo        el viento de las alas empuja lejos; quita poco
##   embestida      raspa el piso, baja los cuernos y cruza
##   picada         salta, se pierde arriba y cae en la marca
##   garra          «Bajo la garra»: lo aprieta un segundo contra el piso y lo suelta. Es el único que aturde
##   aliento        barre de un lado al otro; donde pasa crecen cristales. Se corre para donde va, o se le mete debajo
##   raices         tres hileras de cristal que corren por el piso: entre dos
##   lluvia         esquirlas que caen en sus círculos: entre los círculos
##   prisma         un cristal parte su aliento en tres: entre dos rayos
##   muralla        una ola de cristal que deja un pasillo sin rojo
##   estrella       seis rayos que giran despacio: caminar con ellos, entre dos
##   reflejo        pega él y, un momento después, su reflejo desde el costado
##   corazon        junta en el pecho toda la luz de la cumbre. Solo se salva el que se pone detrás de un cristal. Queda sin fuerzas: ahí hay que pegarle
## Regla de Rober: que ningún ataque encierre al jugador; un aturdido corto y nada más. Acá, uno solo entre los dieciséis (garra: 1 segundo, avisado,
## se suelta solo y no se repite antes de 16). Los demás quitan vida, empujan o frenan.
## Los segundos y los lugares son los de herramientas/dragon_esmeralda_jefe/esmeralda_clips.py; el modelo y los sonidos, de esmeralda_juego.py y
## esmeralda_sonidos_juego.py, en esa misma carpeta. Los cristales, en esmeraldas.gd.

const PINTA := preload("res://juego3d/materiales/esmeralda.gdshader")
const VITRAL := preload("res://arte3d/monstruos/dragon_esmeralda/vitral.png")
const REFLEJO := preload("res://juego3d/materiales/espiritu.gdshader")
const Gema := preload("res://juego3d/combate/esmeraldas.gd")
const VERDE := Gema.VERDE
const CLARO := Gema.CLARO
const BOCA := Vector3(0.0, -0.29, 0.96)                        # dónde está la boca, visto desde el hueso de la cabeza
const CORAZON := Vector3(0.0, -0.48, 1.93)                     # y el corazón, desde el del pecho
const HUEVO := Vector3(-3.05, 0, -0.1)                         # dónde le queda el huevo cuando duerme enroscado (medidas del modelo)

const ALIENTO := [1.32, 2.80]                                  # el chorro va de su izquierda a su derecha
const ABRE_ALIENTO := 30.0                                     # grados hacia cada lado
const RAICES := [0.0, -0.58, 0.58]                             # hacia dónde corre cada hilera (radianes)
const SALEN := [1.10, 1.26, 1.42]                              # y cuándo
const CAEN := 1.75                                             # la primera esquirla, y cada cuánto las otras
const CADA_ESQUIRLA := 0.11
const ESQUIRLAS := 10
const RAYOS := [-0.63, 0.0, 0.63]                              # los tres del prisma
const PRISMA := 6.6                                            # a cuánto delante brota
const OLA := [1.28, 0.95, 3.6, 11.6]                           # cuándo sale, cuánto tarda, de dónde a dónde llega
const ABRE_OLA := 1.36
const PASILLO := 0.26                                          # medio ancho del pasillo (radianes)
const GIRA_ESTRELLA := 21.0                                    # grados por segundo
const LARGO_ESTRELLA := 10.5
const REVIENTA := 4.0                                          # el corazón
const ALCANCE_CORAZON := 11.0
const TAPA := 0.36                                             # medio ancho de lo que tapa cada cristal (radianes)

## Una marca que da casi toda la vuelta: marca_piso.gd no pinta lo que queda detrás de un abanico, y acá eso también quema.
class Vuelta extends "res://juego3d/combate/marca_piso.gd":
	func _tapiz(mundo: Node, centro: Vector3, caja: Rect2, _hacia: Vector3) -> ArrayMesh:
		return super(mundo, centro, caja, Vector3.ZERO)

var cae_sola := true                                           # estados.gd no lo tumba de lado ni le pone estrellitas
var _semilla := 0                                              # lo que sale al azar, igual en todas las pantallas
var _cuello: Array[int] = []
var _huesos := {}
var _haces := []                                               # la luz que está soltando
var _cristales := []                                           # los que tapan, el prisma
var _abre: Node3D = null
var _copia: Node3D = null                                      # su reflejo
var _copia_anim: AnimationPlayer = null
var _estelas := []
var _brasa := 0.0                                              # cuánto se le encienden las heridas
var _carga := Vector2.ZERO                                     # por dónde va la luz que sube del corazón, y cuánta
var _luz: OmniLight3D = null
var _nube_: Node3D = null                                      # la tormenta de su furia
var _punta := Vector3.INF                                      # a dónde le apunta la boca
var _fijo := 0.0                                               # a cuánto cae el chorro
var _ang0 := 0.0
var _chispea := 0.0
var _cerca_ := 0.0
var _sin_nadie := 0.0
var _duerme := false
var _nido: Node3D = null
var _cascara: ShaderMaterial = null


func _init() -> void:
	medida = 1.0
	v_camina = 2.3
	v_corre = 11.5
	desde_corre = 6.5
	v_paseo = 1.5
	dura_aviso = 1.30
	contacto_voz = 0.62
	boca = 4.5
	brillo = Color(0.30, 1.0, 0.58)
	gestos = {"Orgullo": [2.0, "esmeralda_orgullo"], "Pena": [1.4, "esmeralda_pena"], "Abre_las_alas": [1.4, "esmeralda_alas"]}
	golpes = {"Manotazo": [0.62, 3.0, "esmeralda_manotazo"], "Mordisco": [0.60, 2.4, "esmeralda_mordisco"]}
	acciones = {
		"sorpresa": ["Rugido", 1.0, 2.9, "esmeralda_rugido"], "aparece": ["Despierta", 1.25, 6.2, "esmeralda_despierta"], "gana": ["Desprecio", 1.0, 3.2, "esmeralda_desprecio"],
		"burla": ["Desconfia", 1.0, 4.3, "esmeralda_desconfia"], "furia": ["Furia", 1.0, 4.4, "esmeralda_furia"],
		"zarpazo": ["Zarpazo", 1.0, 2.2, "esmeralda_zarpazo"], "dentellada": ["Dentellada", 1.0, 2.1, "esmeralda_dentellada"], "coletazo": ["Coletazo", 1.0, 2.9, "esmeralda_coletazo"],
		"derrumbe": ["Derrumbe", 1.0, 2.6, "esmeralda_derrumbe"], "aletazo": ["Aletazo", 1.0, 2.4, "esmeralda_aletazo"], "embestida": ["Embestida", 1.0, 2.9, "esmeralda_embestida"],
		"picada": ["Picada", 1.0, 3.8, "esmeralda_picada"], "garra": ["Bajo_la_garra", 1.0, 3.3, "esmeralda_garra"], "aliento": ["Aliento", 1.0, 3.6, "esmeralda_aliento"],
		"raices": ["Raices", 1.0, 2.6, "esmeralda_raices"], "lluvia": ["Lluvia", 1.0, 3.3, "esmeralda_lluvia"], "prisma": ["Prisma", 1.0, 3.5, "esmeralda_prisma"],
		"muralla": ["Muralla", 1.0, 3.0, "esmeralda_muralla"], "estrella": ["Estrella", 1.0, 4.2, "esmeralda_estrella"], "reflejo": ["Zarpazo", 1.0, 2.55, "esmeralda_reflejo"],
		"corazon": ["Corazon", 1.0, 5.8, "esmeralda_corazon"],
	}
	# deja de apuntar, va más lento desde y hasta, a qué velocidad, a cuánto delante cae
	plan = {
		"zarpazo": [0.50, 0.30, 1.08, 0.66, 4.3], "dentellada": [0.52, 0.20, 1.00, 0.68, 5.4], "coletazo": [0.30, 0.30, 1.00, 0.62, 0.0], "derrumbe": [0.36, 0.36, 1.22, 0.62, 3.4],
		"aletazo": [0.40, 0.40, 1.05, 0.62, 0.0], "embestida": [0.45, 0.25, 1.00, 0.62, 0.0], "picada": [1.50, 1.50, 2.45, 0.80, 0.0], "garra": [0.42, 0.30, 1.05, 0.62, 4.15],
		"aliento": [0.45, 0.45, 1.10, 0.70, 0.0], "raices": [0.42, 0.42, 0.92, 0.62, 0.0], "lluvia": [0.80, 0.0, 0.0, 1.0, 0.0], "prisma": [0.36, 0.0, 0.0, 1.0, 8.4],
		"muralla": [0.36, 0.36, 1.00, 0.50, 0.0], "estrella": [0.30, 0.0, 0.0, 1.0, 0.0], "reflejo": [0.50, 0.30, 1.08, 0.66, 4.3], "corazon": [0.40, 0.0, 0.0, 1.0, 0.0],
	}
	# distancia mínima, máxima, segundos para repetirlo, qué tan seguido, con qué parte de la vida
	ataques = {
		"zarpazo": [0.0, 6.0, 11.0, 2.2, 1.0], "dentellada": [0.0, 7.0, 10.0, 2.2, 1.0], "coletazo": [0.0, 6.0, 15.0, 2.0, 1.0], "derrumbe": [0.0, 6.0, 17.0, 2.0, 1.0],
		"aletazo": [0.0, 6.5, 19.0, 1.6, 1.0], "embestida": [4.4, 11.0, 14.0, 2.4, 1.0], "picada": [4.0, 11.0, 18.0, 2.2, 1.0], "garra": [0.0, 6.2, 18.0, 1.6, 1.0],
		"aliento": [3.4, 9.5, 15.0, 2.6, 0.5], "raices": [0.0, 10.0, 13.0, 2.2, 0.5], "lluvia": [0.0, 11.0, 17.0, 2.2, 0.5], "prisma": [5.2, 11.0, 16.0, 2.2, 0.5],
		"muralla": [0.0, 10.0, 18.0, 2.2, 0.5], "estrella": [0.0, 9.0, 20.0, 2.0, 0.5], "reflejo": [0.0, 6.0, 16.0, 2.0, 0.5], "corazon": [0.0, 9.0, 42.0, 3.0, 0.5],
	}
	respiro = [2.0, 3.2]
	respiro_furioso = [1.3, 2.2]
	furia = "furia"
	tras_furia = "corazon"
	mult_furioso = 1.15
	voz = {"herido": ["esmeralda_herido_1", "esmeralda_herido_2", "esmeralda_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "esmeralda_paso"
	suena_muere = "esmeralda_muere"
	r_muerte = 1.25
	cuanto_cae = 9.6
	rebote = 0.62
	humo = [[0.0, Color(0.55, 1.0, 0.75, 0.0)], [0.15, Color(0.62, 0.95, 0.76, 0.6)], [1.0, Color(0.80, 1.0, 0.88, 0.0)]]


func preparar(monstruo: Node3D, kit: String) -> void:
	super(monstruo, kit)
	m._mat.shader = PINTA
	m._mat.set_shader_parameter("vitral", VITRAL)
	m._mat.set_shader_parameter("rim_color", Color(0.80, 0.95, 0.84))
	m._mat.set_shader_parameter("fuerza_rim", 0.45)


func _ready() -> void:
	_poner_nido()
	super()


func _montar() -> void:
	super()
	if esq == null:
		return
	_huesos.clear()
	_cuello.clear()
	for i in [3, 4, 5, 6, 7]:
		_cuello.append(esq.find_bone("cuello%d" % i))
	for q in _pieles:
		q.extra_cull_margin = 2.5                              # las alas abiertas se salen de la caja del modelo en reposo


func _exit_tree() -> void:
	super()
	_apagar_todo()
	if is_instance_valid(_nube_):
		_nube_.queue_free()
	if is_instance_valid(_nido):
		_nido.queue_free()


# ------------------------------------------------------------------ lugares

func _hueso(cual: String, corre := Vector3.ZERO) -> Vector3:
	if not _huesos.has(cual):
		_huesos[cual] = esq.find_bone(cual)
	return esq.global_transform * (esq.get_bone_global_pose(_huesos[cual]) * corre)


func _boca_() -> Vector3:
	return _hueso("Cabeza", BOCA)


## Hacia dónde queda `a` radianes a su izquierda de donde apunta, a `r` de él.
func _a(a: float, r: float) -> Vector3:
	return _en(sin(a) * r, cos(a) * r)


func _al_azar(n: int) -> float:
	return fposmod(sin(float(_semilla + 1) * 12.9898 + n * 78.233) * 43758.5453, 1.0)


# ------------------------------------------------------------------ elegir

## De los que alcanzan, uno de los que menos usó: son dieciséis, y tienen que llegar a verse todos.
func _sortear(tabla: Dictionary, cual: int, menos := "") -> String:
	if tabla.is_empty() or not ataques.has(tabla.keys()[0]):
		return super(tabla, cual, menos)
	var pocos := 999
	for k in tabla:
		pocos = mini(pocos, int(_usos.get(k, 0)))
	var quedan := {}
	for k in tabla:
		if int(_usos.get(k, 0)) <= pocos:
			quedan[k] = tabla[k]
	return super(quedan, cual, menos)

var _usos := {}


func _anotar(k: String) -> void:
	super(k)
	_usos[k] = int(_usos.get(k, 0)) + 1


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	if not m.replica:
		_semilla = randi() % 9000
	_apagar_todo()
	_duerme = false
	_lucecita = 0
	return super(nombre, mezcla)


func _puntos_de(_accion: String) -> Array:
	return [_semilla]


func _visto(accion: String, puntos: Array) -> void:
	super(accion, puntos)
	_semilla = int(puntos[0]) if not puntos.is_empty() else 0


## Con el jugador justo debajo no hay para qué lado empujar: hacia adelante.
func _empujar(s: float, bloques: float, desde: Vector3) -> void:
	var j := _jugador()
	if j != null and _plano(j.global_position - desde).length() < 0.4:
		desde = j.global_position - _dir
	super(s, bloques, desde)


## Es enorme: si el jugador se le metió debajo de la panza, entre golpe y golpe retrocede hasta volver a tenerlo delante.
func _apartarse(delta: float) -> void:
	if m.replica or m._estado != "caza" or _que != NADA or not m.puede_mover_estados:
		return
	var j := _jugador()
	if j == null:
		return
	var d := _plano(j.global_position - m.global_position)
	if d.length() > 2.9:
		return
	var atras := -Vector3(sin(float(m._angulo)), 0, cos(float(m._angulo)))
	for hacia in [atras, atras.rotated(Vector3.UP, 0.8), atras.rotated(Vector3.UP, -0.8)]:
		var p: Vector3 = m.global_position + hacia * 2.4 * delta
		if _celda_ok(p + hacia * 0.6, m.global_position) and _plano(p - m.origen).length() < float(m.LARGO_CORREA) - 6.0:
			m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
			return


# ------------------------------------------------------------------ dónde va a caer

func _avisar(accion: String) -> void:
	match accion:
		"zarpazo", "reflejo":
			_abanico(5.6, 1.0, _tarda(accion, 0.50, 1.25))
		"dentellada":
			_franja(_en(0, 1.6), _en(0, 7.2), 1.25, _tarda(accion, 0.52, 1.20))
		"coletazo":
			_marcar(m.global_position, 6.4, _tarda(accion, 0.30, 1.22))
		"derrumbe":
			_marcar(_en(0, 2.8), 4.0, _tarda(accion, 0.36, 1.45))
		"aletazo":
			_abanico(7.6, 0.80, _tarda(accion, 0.40, 1.28))
		"embestida":
			_fijo = _hasta_donde()
			_franja(_en(0, 0.5), _en(0, _fijo + 4.8), 1.9, _tarda(accion, 0.45, 1.10))
		"picada":
			var j := _jugador()
			_desde = m.global_position
			_corre_ = 0.0
			if j != null:
				var va := _plano(j.global_position - m.global_position)
				_corre_ = _camino(va.normalized(), maxf(0.0, va.length() - 1.8), 9.0)      # le caen encima las garras de adelante, no la panza
			_marcar(m.global_position + _dir * _corre_, 3.4, _tarda(accion, 1.50, 2.95))
		"garra":
			_marcar(_en(0.15, 4.15), 1.5, _tarda(accion, 0.42, 1.25))
		"aliento":
			var j := _jugador()
			_fijo = clampf(_plano(j.global_position - m.global_position).length() if j != null else 7.0, 5.0, 8.6)
			_abanico(9.6, deg_to_rad(ABRE_ALIENTO + 4.0), _tarda(accion, 0.45, ALIENTO[0]))
		"raices":
			for i in 3:
				_franja(_a(RAICES[i], 1.8), _a(RAICES[i], 10.6), 0.85, _tarda(accion, 0.42, SALEN[i]))
		"lluvia":
			for i in ESQUIRLAS:
				var p := _esquirla(i)
				var falta := CAEN + CADA_ESQUIRLA * i - 0.80
				_marcar(p, 1.35, falta)
				Gema.aguja(_mundo(), p, falta)
		"prisma":
			_franja(_en(0, 3.0), _en(0, PRISMA), 0.65, 1.62 - 0.36)
			for a in RAYOS:
				_franja(_en(0, PRISMA), _en(sin(a) * 7.0, PRISMA + cos(a) * 7.0), 0.75, 1.72 - 0.36)
			_cristales.append(Gema.brota(_mundo(), _en(0, PRISMA), 3.3, 2.50, {"malla": "prisma", "espera": 0.16, "sale": 0.28, "quiebra": true, "gira": 0.0}))
			Gema.polvareda(_mundo(), _en(0, PRISMA), 8, 1.2)
		"muralla":
			var seg := _tarda(accion, 0.36, OLA[0])
			var c := _pasillo()
			for lado in [[-ABRE_OLA, c - PASILLO], [c + PASILLO, ABRE_OLA]]:
				var q := _otra_marca()
				var medio := (float(lado[0]) + float(lado[1])) * 0.5
				q.abanico(m.mundo, _mundo(), m.global_position, _plano(_a(medio, 1.0) - m.global_position), _mide(OLA[3]), (float(lado[1]) - float(lado[0])) * 0.5, seg, ROJO)
		"estrella":
			_ang0 = deg_to_rad(30.0) * (1.0 if _al_azar(1) < 0.5 else -1.0)
			for k in 6:
				_franja(_a(_ang0 + TAU * k / 6.0, 1.6), _a(_ang0 + TAU * k / 6.0, LARGO_ESTRELLA), 0.65, 1.0)
		"corazon":
			_poner_corazon()


## Hasta dónde puede correr derecho sin meterse al agua, a un barranco ni irse lejos de su casa.
func _camino(hacia: Vector3, quiere: float, tope: float) -> float:
	var va := 0.0
	var antes: Vector3 = m.global_position
	while va < minf(quiere, tope):
		var p: Vector3 = m.global_position + hacia * (va + 0.5)
		if not _celda_ok(p, antes):
			break
		antes = p
		va += 0.5
	return minf(va, quiere)


func _hasta_donde() -> float:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position).length() if j != null else 5.0
	return _camino(_dir, clampf(d + 1.5, 5.0, 8.5), 8.5)


func _esquirla(i: int) -> Vector3:
	var j := _jugador()
	var c := _plano(j.global_position - m.global_position) if j != null else _dir * 6.0
	if _semilla_en != _semilla:                                # alrededor de donde estaba cuando empezó
		_semilla_en = _semilla
		_centro_lluvia = m.global_position + c
	if i == 0:
		return _al_suelo(_centro_lluvia)
	var a := i * 2.39996 + _al_azar(2) * TAU
	var r := 1.75 * sqrt(float(i)) + 0.35 * _al_azar(10 + i)
	return _al_suelo(_centro_lluvia + Vector3(cos(a), 0, sin(a)) * r)

var _semilla_en := -1
var _centro_lluvia := Vector3.ZERO


func _al_suelo(p: Vector3) -> Vector3:
	return Vector3(p.x, _suelo(p), p.z)


## Por dónde se pasa: a unos 30 grados de donde estaba el jugador, a un lado o al otro.
func _pasillo() -> float:
	return (0.50 + 0.14 * _al_azar(3)) * (1.0 if _al_azar(4) < 0.5 else -1.0)


## Los dos cristales que tapan, a los lados de donde está el jugador. La marca es todo el círculo menos lo que queda detrás de ellos.
func _poner_corazon() -> void:
	var dura := REVIENTA - 0.40
	var r := _mide(ALCANCE_CORAZON)
	var c := _tapados()
	for a in c:
		_cristales.append(Gema.brota(_mundo(), _a(a, 5.6), 3.6, dura + 0.12, {"malla": "prisma", "ancho": 4.6, "sale": 0.35, "quiebra": true, "gira": 0.4}))
		Gema.polvareda(_mundo(), _a(a, 5.6), 10, 1.4)
		var q := _otra_marca()                                  # delante del cristal no hay reparo
		q.abanico(m.mundo, _mundo(), m.global_position, _plano(_a(a, 1.0) - m.global_position), _mide(5.2), TAPA, dura, ROJO)
	var delante: float = (absf(float(c[1]) - float(c[0])) - TAPA * 2.0) * 0.5
	var medio: float = (float(c[0]) + float(c[1])) * 0.5
	var q := _otra_marca()
	q.abanico(m.mundo, _mundo(), m.global_position, _plano(_a(medio, 1.0) - m.global_position), r, delante, dura, ROJO)
	var v := Vuelta.new()
	_marcas.append(v)
	v.abanico(m.mundo, _mundo(), m.global_position, _plano(_a(medio + PI, 1.0) - m.global_position), r, PI - delante - TAPA * 2.0, dura, ROJO)


func _tapados() -> Array:
	return [-0.80, 0.80]


# ------------------------------------------------------------------ cada ataque

func _golpes(accion: String, delta: float) -> void:
	match accion:
		"sorpresa":
			if _pasa(0.95):
				_decir("¡VÁYANSE!", 1.5, true, 1.7)
				_rugir()
		"aparece":
			if _pasa(4.7):
				_decir("Otra vez… ladrones.", 1.9, false, 1.15)
		"gana":
			if _pasa(1.6):
				_decir("Ya no quedan valientes.", 1.8, false, 1.1)
		"furia":
			_furia_()
		"zarpazo":
			_zarpazo(1.0)
		"reflejo":
			_reflejo(delta)
		"dentellada":
			_acomodar(0.90, 1.14)
			if _pasa(1.20):
				_sacudir(0.20, 0.3)
				if _pegar(_en(0, 2.2), 1.2, 1.25, "", _en(0, 6.6)):
					_empujar(0.25, 1.4, m.global_position)
		"coletazo":
			_coletazo()
		"derrumbe":
			_acomodar(0.50, 1.30)
			if _pasa(1.45):
				_reventar(_en(0, 2.8), 2.2)
				_sacudir(0.42, 0.7)
				_grieta(_en(0, 2.8), 3.6, 9)
				if _pegar(_en(0, 2.8), 3.9, 1.50):
					_empujar(0.40, 2.6, m.global_position)
		"aletazo":
			_aletazo()
		"embestida":
			_embestida()
		"picada":
			_picada()
		"garra":
			_acomodar(0.70, 1.15)
			if _pasa(1.25):
				_sacudir(0.26, 0.4)
				_grieta(_en(0.15, 4.15), 1.5, 5)
				if _pegar(_en(0.15, 4.15), 1.4, 0.90):
					_estado_a("aturdido", 1.0, 0.0, m.global_position)      # el único
			if _pasa(1.60):
				_decir("Quieto.", 0.8, false, 1.0)
		"aliento":
			_aliento()
		"raices":
			_raices()
		"lluvia":
			_lluvia()
		"prisma":
			_prisma()
		"muralla":
			_muralla()
		"estrella":
			_estrella()
		"corazon":
			_corazon()


## El globo sale de su cabeza y no del medio del lomo: con lo largo que es, si no, parece que hablara otro.
func _decir(texto: String, dura := 1.2, grito := true, tam := 1.25) -> void:
	_sin_globo()
	if _tam <= 0.05:
		return
	if not is_instance_valid(_habla):
		_habla = Node3D.new()
		_habla.top_level = true
		add_child(_habla)
	_habla.global_position = _hueso("Cabeza")
	_globo = Globo.decir(_mundo(), _habla, 1.25, texto, grito, dura, tam)

var _habla: Node3D = null


func _rugir() -> void:
	_dir = Vector3(sin(float(m._angulo)), 0, cos(float(m._angulo)))
	_sacudir(0.32, 1.2)
	for i in 3:
		var p := _boca_() + _dir * (0.5 + i * 0.5)
		Luz.aro(_mundo(), p, _dir + Vector3.DOWN * 0.15, 0.4, 3.2 + i * 1.4, 0.5 + 0.14 * i, Color(0.80, 1.0, 0.88, 0.45))
	Gema.polvareda(_mundo(), m.global_position + _dir * 3.0, 14, 3.0, 1.3)


## La garra deja tres hilos de luz por donde pasa.
func _zarpazo(mult: float) -> void:
	_acomodar(0.95, 1.22)
	_estela("garraD", 1.08, 1.44)
	if _pasa(1.25):
		_sacudir(0.24, 0.35)
		_surcos(m.global_position, _dir)
		if _pegar_abanico(5.4, 1.0, mult):
			_empujar(0.25, 1.6, m.global_position)


func _surcos(de: Vector3, hacia: Vector3) -> void:
	var lado := Vector3(hacia.z, 0, -hacia.x)
	Gema.polvareda(_mundo(), _al_suelo(de + hacia * 4.2), 9, 1.7)
	Gema.trozos(_mundo(), _al_suelo(de + hacia * 4.0) + Vector3.UP * 0.2, 10, 5.0, 0.14, (hacia * 0.4 - lado + Vector3.UP * 0.6).normalized(), 40.0)


func _estela(hueso: String, desde: float, hasta: float) -> void:
	if _calidad >= 3:
		return
	if _pasa(desde) and _estelas.is_empty():
		for i in 3:
			_estelas.append(Luz.cinta(_mundo(), false, 0.24, 0.10 if i == 1 else 0.07, Color(0.55, 1.0, 0.76, 0.85)))
	if _t >= desde and _t <= hasta:
		for i in _estelas.size():
			_estelas[i].agregar(_hueso(hueso, Vector3(0, (i - 1) * 0.10, 0.45 + 0.05 * i)) + _dir * (i - 1) * 0.26)
	elif _t > hasta:
		_sin_estelas()


func _sin_estelas() -> void:
	for q in _estelas:
		if is_instance_valid(q):
			q.sigue = false
	_estelas.clear()


## La cola barre a la altura de las rodillas: pega cuando pasa, y saltando se la pasa por arriba.
func _coletazo() -> void:
	_estela("cola13", 1.0, 1.85)
	if _t < 1.02 or _t > 1.86:
		return
	if _pasa(1.10):
		_sacudir(0.12, 0.5)
	if int(_t * 30.0) % 3 == 0 and _calidad < 3:
		Gema.polvareda(_mundo(), _al_suelo(_hueso("cola12")), 1, 0.5, 1.1)
	var j := _jugador()
	if j == null or _dados.has("cola") or j.global_position.y - _suelo(j.global_position) > 0.45:
		return
	var p := _plano(j.global_position)
	for i in range(3, 13):
		var a := _plano(_hueso("cola%d" % i))
		var b := _plano(_hueso("cola%d" % (i + 1)))
		var q := a + (b - a) * clampf((p - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
		if (p - q).length() < 0.95 and _plano(p - m.global_position).length() < 6.4:
			if _dar(j, 1.15, "cola"):
				_empujar(0.30, 2.2, m.global_position)
			return


func _grieta(donde: Vector3, r: float, n: int) -> void:
	Gema.polvareda(_mundo(), donde, 16, r, 1.4)
	Gema.trozos(_mundo(), donde + Vector3.UP * 0.2, 16, 7.0, 0.18)
	if _calidad >= 3:
		return
	Luz.mancha(_mundo(), donde + Vector3.UP * 0.05, r * 0.95, 2.4, Color(0.05, 0.10, 0.08, 0.55))
	for i in n:
		var a := TAU * (i + 0.6 * _al_azar(30 + i)) / n
		var p := _al_suelo(donde + Vector3(cos(a), 0, sin(a)) * r * (0.72 + 0.26 * _al_azar(50 + i)))
		Gema.brota(_mundo(), p, 0.7 + 0.8 * _al_azar(70 + i), 1.3 + 0.3 * _al_azar(90 + i), {"inclina": Vector3(cos(a), 0, sin(a)) * 0.55, "espera": 0.05 * _al_azar(20 + i)})


func _aletazo() -> void:
	if _pasa(1.10):
		Gema.polvareda(_mundo(), _en(0, 2.5), 10, 2.5, 1.5)
	for i in 4:
		if _pasa(1.20 + 0.07 * i) and _calidad < 3:             # el viento, a lo largo del piso
			Luz.soltar(_mundo(), _en(0, 1.5) + Vector3.UP * 1.1, {"tex": "trazo", "tapa": 0.5, "n": 16, "vida": 0.55, "forma": "caja", "caja": Vector3(1.6, 0.9, 1.6), "dir": _dir, "abre": 34.0,
					"vel": [13.0, 21.0], "freno": 9.0, "larga": 7.0, "tam": [0.10, 0.18], "color": [[0.0, Color(0.9, 1.0, 0.95, 0.0)], [0.2, Color(0.86, 1.0, 0.93, 0.55)], [1.0, Color(0.8, 1.0, 0.9, 0.0)]]})
	if _pasa(1.28):
		_sacudir(0.26, 0.5)
		if _pegar_abanico(7.4, 0.80, 0.50):
			_empujar(0.55, 5.0, m.global_position)
			_empujar(0.45, 3.0, m.global_position)


## Corre él y no la animación: así llega justo adonde dice la franja.
func _embestida() -> void:
	if _pasa(0.45):
		_decir("¡FUERA!", 0.9, true, 1.3)
	for q in [0.45, 0.81]:
		if _pasa(q):
			Gema.polvareda(_mundo(), _al_suelo(_hueso("garraD")), 4, 0.8)
	if _t0 > 2.4 or _t < 1.05:
		return
	var u := clampf((_t - 1.05) / 0.95, 0.0, 1.0)
	var va := _fijo * (0.92 * u + 0.08 * smoothstep(1.95, 2.4, _t))
	var p := _desde + _dir * va
	m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
	if _t < 2.05:
		if int(_t * 30.0) % 3 == 0:
			Gema.polvareda(_mundo(), m.global_position, 2, 1.2, 1.2)
		if _pegar(_en(0, -1.0), 1.75, 1.40, "choque", _en(0, 4.7)):
			_sacudir(0.30, 0.4)
			var j := _jugador()
			if j != null:                                       # lo hace a un lado: si lo empujara derecho, le pasaría por encima
				var lado := Vector3(_dir.z, 0, -_dir.x) * (1.0 if _plano(j.global_position - m.global_position).dot(Vector3(_dir.z, 0, -_dir.x)) >= 0.0 else -1.0)
				_empujar(0.40, 4.4, j.global_position - lado - _dir * 0.35)


func _picada() -> void:
	sube = maxf(0.0, _hueso("Pecho").y - m.global_position.y - 3.0) if _t > 0.6 and _t < 3.0 else 0.0
	if _pasa(0.62):
		_sacudir(0.16, 0.3)
		Gema.polvareda(_mundo(), m.global_position, 18, 4.0, 1.6)
	if _t > 1.50 and _t0 < 2.60:                               # se corre mientras va por el aire
		var p := _desde + _dir * _corre_ * smoothstep(1.50, 2.55, _t)
		m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
	if _pasa(2.95):
		_reventar(m.global_position, 2.4)
		_sacudir(0.48, 0.8)
		_grieta(m.global_position, 3.4, 10)
		if _pegar(m.global_position, 3.3, 1.60):
			_empujar(0.45, 3.8, m.global_position - _dir * 0.8)


# ------------------------------------------------------------------ los de esmeralda

func _haz(i: int, color := VERDE, nucleo := CLARO) -> Node3D:
	while _haces.size() <= i:
		var q := Luz.Haz.new(color, nucleo)
		_mundo().add_child(q)
		_haces.append(q)
	return _haces[i]


func _sin_haces() -> void:
	for q in _haces:
		if is_instance_valid(q):
			q.queue_free()
	_haces.clear()


## Cuánto sale del chorro entre dos segundos (abre y cierra de golpe).
func _abierto(desde: float, hasta: float) -> float:
	return smoothstep(desde - 0.02, desde + 0.09, _t) * (1.0 - smoothstep(hasta, hasta + 0.14, _t))


func _aliento() -> void:
	if _pasa(ALIENTO[0]):
		_sacudir(0.16, 1.5)
	var f := _abierto(ALIENTO[0], ALIENTO[1])
	if f <= 0.01:
		if _t > ALIENTO[1]:
			_sin_haces()
		return
	var a := deg_to_rad(lerpf(ABRE_ALIENTO, -ABRE_ALIENTO, smoothstep(1.25, 2.85, _t)))
	_punta = _a(a, _fijo + 0.4) + Vector3.UP * 0.1
	var de := _boca_()
	_haz(0).apuntar(de, _punta, 0.36 + 0.05 * sin(_t * 47.0), f)
	_chispea -= get_process_delta_time()
	if _chispea <= 0.0:
		_chispea = 0.055
		Gema.chispas(_mundo(), _punta + Vector3.UP * 0.2, 6, 7.0)
		if _calidad < 3:
			Luz.soltar(_mundo(), _punta + Vector3.UP * 0.4, {"tex": "humo", "tapa": 0.6, "n": 2, "vida": 0.7, "r": 0.5, "abre": 60.0, "vel": [0.6, 2.0], "freno": 2.0, "tam": [1.0, 2.0], "curva": "crece",
					"color": [[0.0, Color(0.10, 0.75, 0.40, 0.0)], [0.2, Color(0.12, 0.72, 0.40, 0.30)], [1.0, Color(0.10, 0.40, 0.25, 0.0)]]})
	var paso := int((a + PI) / 0.105)
	if not _dados.has("c%d" % paso):                            # donde pasa crecen cristales, en toda la línea
		_dados["c%d" % paso] = true
		for r in [3.6, 5.4, 7.2, 9.0]:
			var b: float = a + (0.05 if int(r) % 2 == 0 else -0.05)
			Gema.brota(_mundo(), _a(b, r + 0.5 * _al_azar(paso + int(r))), 0.75 + 0.75 * _al_azar(paso * 3 + int(r)), 1.5, {"espera": absf(r - _fijo) * 0.018, "inclina": _plano(_a(a, 1.0) - m.global_position) * 0.35})
	if _pegar(_a(a, 2.9), 0.80, 1.20, "aliento", _a(a, 9.3)):
		_estado_a("frenado", 1.4, 30.0, m.global_position)


func _raices() -> void:
	if _pasa(1.10):
		_sacudir(0.30, 0.6)
		Gema.polvareda(_mundo(), _en(-1.0, 2.8), 10, 1.6)
	for i in 3:
		var de: float = SALEN[i]
		if _pasa(de):
			for k in 11:
				var r := 2.2 + k * 0.80
				var p := _a(RAICES[i], r) + Vector3(_dir.z, 0, -_dir.x) * (0.30 * (1.0 if k % 2 == 0 else -1.0))
				Gema.brota(_mundo(), _al_suelo(p), 1.0 + 0.75 * absf(sin(k * 1.9 + i)), 1.25, {"espera": k * 0.032, "inclina": _plano(_a(RAICES[i], 1.0) - m.global_position) * 0.5})
		if _t > de and _t0 < de + 0.40:
			var hasta := 2.2 + 8.0 * clampf((_t - de) / 0.35, 0.0, 1.0)
			if _pegar(_a(RAICES[i], 1.8), 0.80, 1.15, "raiz", _a(RAICES[i], hasta)):
				_empujar(0.20, 1.0, m.global_position)
				_estado_a("frenado", 1.4, 35.0, m.global_position)


func _lluvia() -> void:
	if _pasa(0.70):
		for i in 3:                                            # salen de su lomo
			Luz.soltar(_mundo(), _hueso("lomo2", Vector3(0, 1.0, -i * 0.7)), {"tex": "trazo", "tapa": 0.4, "n": 12, "vida": 0.6, "r": 0.5, "abre": 16.0, "vel": [15.0, 24.0], "larga": 9.0, "tam": [0.12, 0.22], "color": Gema.BRILLO})
	for i in ESQUIRLAS:
		if _pasa(CAEN + CADA_ESQUIRLA * i):
			var p := _esquirla(i)
			Gema.polvareda(_mundo(), p, 5, 1.0)
			Gema.chispas(_mundo(), p + Vector3.UP * 0.3, 8, 6.0)
			if i % 3 == 0:
				_sacudir(0.12, 0.15)
			if _pegar(p, 1.3, 0.80, "" if int(_dados.get("lluvia", 0)) < 2 else "lluvia"):
				_dados["lluvia"] = int(_dados.get("lluvia", 0)) + 1


func _prisma() -> void:
	var f := _abierto(1.58, 2.70)
	if _pasa(1.60):
		_sacudir(0.16, 1.1)
	if _pasa(2.78):
		for q in _cristales:
			if is_instance_valid(q):
				q.quebrar()
	if f <= 0.01:
		if _t > 2.7:
			_sin_haces()
		return
	var c := _en(0, PRISMA) + Vector3.UP * 1.7
	_punta = c
	_haz(0).apuntar(_boca_(), c, 0.20, f)
	_chispea -= get_process_delta_time()
	var salta := _chispea <= 0.0
	if salta:
		_chispea = 0.06
		Gema.chispas(_mundo(), c, 3, 5.0)
	for i in 3:
		var a: float = RAYOS[i]
		var hasta := _en(sin(a) * 6.8, PRISMA + cos(a) * 6.8) + Vector3.UP * 0.35
		_haz(i + 1, [Color(0.10, 0.92, 0.80), VERDE, Color(0.62, 1.0, 0.22)][i]).apuntar(c, hasta, 0.24, f)
		if salta:
			Gema.chispas(_mundo(), hasta, 2, 4.0)
		if _t > 1.72 and _t < 2.66:
			if _pegar(_en(sin(a) * 0.8, PRISMA + cos(a) * 0.8), 0.72, 1.25, "rayo", _en(sin(a) * 6.8, PRISMA + cos(a) * 6.8)):
				_empujar(0.25, 1.5, m.global_position)
	if _pasa(1.80):
		for a in RAYOS:
			for k in 4:
				Gema.brota(_mundo(), _al_suelo(_en(sin(a) * (2.0 + k * 1.4), PRISMA + cos(a) * (2.0 + k * 1.4))), 0.5 + 0.35 * _al_azar(k * 7), 1.35, {"espera": k * 0.05})


## Una ola que levanta el piso. Donde no hay rojo no se levanta nada.
func _muralla() -> void:
	if _pasa(OLA[0] - 0.06):
		_sacudir(0.34, 1.1)
	if _t < OLA[0] or _t0 > OLA[0] + OLA[1]:
		return
	var u := clampf((_t - OLA[0]) / OLA[1], 0.0, 1.0)
	var r := lerpf(OLA[2], OLA[3], u)
	var c := _pasillo()
	var fila := int(u * 7.0)
	if not _dados.has("f%d" % fila):
		_dados["f%d" % fila] = true
		var rr := lerpf(OLA[2], OLA[3], fila / 7.0) + 0.5
		var n := int(ABRE_OLA * 2.0 * rr / 1.45)
		for i in n:
			var a := -ABRE_OLA + ABRE_OLA * 2.0 * (i + 0.5) / n
			if absf(a - c) < PASILLO + 0.5 / rr:
				continue
			var hacia := _plano(_a(a, 1.0) - m.global_position)
			Gema.brota(_mundo(), _al_suelo(_a(a, rr)), 1.7 + 0.8 * _al_azar(fila * 31 + i), 0.55, {"malla": "muro", "ancho": 1.55, "gira": atan2(hacia.x, hacia.z), "sale": 0.10, "espera": 0.03 * _al_azar(i)})
			if i % 3 == 0:
				Gema.polvareda(_mundo(), _al_suelo(_a(a, rr)), 2, 0.8, 1.2)
	var j := _jugador()
	if j != null and not _dados.has("ola"):
		var d := _plano(j.global_position - m.global_position)
		var a := _dir.signed_angle_to(d.normalized(), Vector3.UP) if d.length() > 0.1 else 0.0
		if absf(d.length() - r) < 0.9 and absf(a) < ABRE_OLA and absf(a - c) > PASILLO and absf(j.global_position.y - m.global_position.y) < 2.6:
			if _dar(j, 1.35, "ola"):
				_empujar(0.35, 2.2, m.global_position)


func _estrella() -> void:
	if _pasa(1.28):
		_sacudir(0.26, 0.5)
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.08, 1.0, 10.0, 0.6, Color(VERDE, 0.9))
	var f := _abierto(1.30, 3.55)
	if f <= 0.01:
		if _t > 3.6:
			_sin_haces()
		return
	var g := _ang0 + deg_to_rad(GIRA_ESTRELLA) * (minf(_t, 3.6) - 1.30) * (-1.0 if _ang0 > 0.0 else 1.0)      # siempre hacia el jugador primero
	var llega := LARGO_ESTRELLA * smoothstep(1.26, 1.46, _t)
	_chispea -= get_process_delta_time()
	var salta := _chispea <= 0.0
	if salta:
		_chispea = 0.07
	for k in 6:
		var a := g + TAU * k / 6.0
		var fin := _a(a, maxf(2.0, llega))
		_haz(k).apuntar(_a(a, 1.5) + Vector3.UP * 0.30, fin + Vector3.UP * 0.30, 0.34 + 0.04 * sin(_t * 31.0 + k), f)
		if salta:
			Gema.chispas(_mundo(), _a(a, lerpf(2.0, llega, _al_azar(k * 41 + int(_t * 14.0)))) + Vector3.UP * 0.2, 2, 3.5, {"abre": 25.0})
		if _t > 1.42 and _t < 3.52:
			_pegar(_a(a, 1.6), 0.62, 0.62, "e%d" % int((_t - 1.42) / 0.70), fin)


## Su reflejo: el mismo zarpazo, 0,85 s después y desde el costado.
func _reflejo(delta: float) -> void:
	_zarpazo(0.85)
	var lado := 1.0 if _al_azar(5) < 0.5 else -1.0
	if _pasa(0.52):
		_sacar_copia(lado)
	if not is_instance_valid(_copia):
		return
	var sale := smoothstep(0.52, 0.95, _t) * (1.0 - smoothstep(2.25, 2.55, _t))
	_copia_mat.set_shader_parameter("alfa", 0.85 * sale)
	if _t > 1.02 and _copia_anim != null:
		_copia_anim.advance(delta * (0.80 if _t < 1.90 else 1.0))
	if _pasa(1.10):
		var q := _otra_marca()
		q.abanico(m.mundo, _mundo(), _copia.global_position, _copia_dir, _mide(5.4), 0.95, 2.20 - 1.10, ROJO)
	if _pasa(2.20):
		_sacudir(0.20, 0.3)
		_surcos(_copia.global_position, _copia_dir)
		Gema.chispas(_mundo(), _copia.global_position + _copia_dir * 4.0 + Vector3.UP * 0.8, 24, 8.0)
		var j := _jugador()
		if j != null and not _dados.has("copia"):
			var d := _plano(j.global_position - _copia.global_position)
			if d.length() < 5.2 and absf(d.normalized().angle_to(_copia_dir)) < 1.0 and absf(j.global_position.y - m.global_position.y) < 2.6:
				if _dar(j, 0.85, "copia"):
					_empujar(0.25, 1.4, _copia.global_position)

var _copia_mat: ShaderMaterial = null
var _copia_dir := Vector3.FORWARD


func _sacar_copia(lado: float) -> void:
	_copia = (m._escena_modelo as PackedScene).instantiate()
	if _copia_mat == null:
		_copia_mat = ShaderMaterial.new()
		_copia_mat.shader = REFLEJO
		_copia_mat.set_shader_parameter("tinte", Color(0.12, 0.95, 0.50))
		_copia_mat.set_shader_parameter("borde", Color(0.70, 1.0, 0.84))
		_copia_mat.set_shader_parameter("pinta", 0.92)
		_copia_mat.set_shader_parameter("cuerpo", 0.42)
	_copia_mat.set_shader_parameter("alfa", 0.0)
	for n in ["Piel", "PielMedia", "PielBaja"]:
		var q := _copia.find_child(n, true, false) as MeshInstance3D
		if q != null:
			q.visible = n == ("PielMedia" if _calidad < 3 else "PielBaja")
			q.material_override = _copia_mat
			q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			q.extra_cull_margin = 2.5
	_mundo().add_child(_copia)
	var j := _jugador()                                        # sale al costado de donde está el jugador, mirándolo
	var aca: Vector3 = _plano(j.global_position - m.global_position) if j != null else _dir * 4.3
	aca = _dir * clampf(aca.length(), 3.0, 7.0)
	_copia.global_position = _al_suelo(m.global_position + aca - _dir * 0.8 + Vector3(_dir.z, 0, -_dir.x) * 3.9 * lado)
	_copia_dir = _plano(m.global_position + aca - _copia.global_position).normalized()
	_copia.rotation.y = atan2(_copia_dir.x, _copia_dir.z)
	_copia_anim = _copia.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _copia_anim != null:
		_copia_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		_copia_anim.play("Zarpazo")
		_copia_anim.advance(0.0)
		_copia_anim.seek(0.30, true)
	Gema.chispas(_mundo(), _copia.global_position + Vector3.UP * 2.5, 30, 4.0, {"r": 2.4, "vida": 0.9, "grav": Vector3.ZERO})


## Se le va juntando la luz en el pecho: se ve cuánto falta. Cuando revienta, los cristales se parten pero taparon.
func _corazon() -> void:
	if _pasa(0.75):
		_decir("Mil años… cuidándote.", 2.2, false, 1.15)
	var pecho := _hueso("Pecho", CORAZON)
	if _t < REVIENTA:
		_chispea -= get_process_delta_time()
		if _chispea <= 0.0 and _t > 0.6:
			_chispea = lerpf(0.14, 0.05, _t / REVIENTA)
			_lucecita += 1
			var a := _al_azar(_lucecita) * TAU                  # la luz viene de todos lados hacia él
			var p := pecho + Vector3(cos(a), lerpf(-0.1, 0.7, _al_azar(_lucecita + 300)), sin(a)) * lerpf(4.0, 7.0, _al_azar(_lucecita + 600))
			Luz.soltar(_mundo(), p, {"tex": "trazo", "tapa": 0.3, "n": 2, "vida": 0.42, "r": 0.3, "dir": (pecho - p).normalized(), "abre": 3.0, "vel": [11.0, 14.0], "larga": 6.0, "tam": [0.07, 0.14], "color": Gema.BRILLO})
		return
	if _pasa(REVIENTA):
		_decir("¡CORAZÓN DE LA MONTAÑA!", 1.5, true, 1.35)
		_sacudir(0.60, 1.1)
		_reventar(m.global_position, 3.2)
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.10, 1.0, _mide(ALCANCE_CORAZON) * 1.15, 0.55, Color(CLARO, 1.0))
		Luz.onda(_mundo(), m.global_position + Vector3.UP * 0.14, 0.5, _mide(ALCANCE_CORAZON) * 0.8, 0.75, Color(VERDE, 0.9))
		Luz.relampago(_mundo(), pecho + _dir, VERDE, 9.0, 20.0, 0.7)
		Luz.destello(_mundo(), pecho, 9.0, 0.35, Color(0.70, 1.0, 0.82, 0.9), "suave")
		Gema.polvareda(_mundo(), m.global_position, 26, 6.0, 2.0)
		for i in 12:                                            # agujas que salen disparadas por el piso
			var a := TAU * i / 12.0
			Luz.soltar(_mundo(), _a(a, 2.0) + Vector3.UP * 0.8, {"tex": "trazo", "tapa": 0.35, "n": 5, "vida": 0.5, "r": 0.5, "dir": _plano(_a(a, 1.0) - m.global_position), "abre": 8.0, "vel": [17.0, 24.0], "larga": 9.0, "tam": [0.12, 0.22], "color": Gema.BRILLO})
		var j := _jugador()
		if j != null and not _tapado(j) and _pegar(m.global_position, ALCANCE_CORAZON - 0.2, 2.40, "corazon"):
			_empujar(0.45, 3.4, m.global_position)


var _lucecita := 0


## ¿Está detrás de uno de los cristales? (con un poco de manga ancha: el cuerpo asoma)
func _tapado(j: Node3D) -> bool:
	var d := _plano(j.global_position - m.global_position)
	if d.length() < _mide(5.4):
		return false
	var a := _dir.signed_angle_to(d.normalized(), Vector3.UP)
	for c in _tapados():
		if absf(wrapf(a - float(c), -PI, PI)) < TAPA + 0.04:
			return true
	return false


func _furia_() -> void:
	_encarar()
	if _pasa(0.6):
		_decir("Mil años…", 1.2, false, 1.1)
	if _pasa(2.10):
		_decir("¡A ELLA NO!", 2.0, true, 1.9)
		_rugir()
		_reventar(m.global_position, 2.6)
		_tormenta()
		var j := _jugador()
		if j != null and _plano(j.global_position - m.global_position).length() < 6.5:      # empuja, no daña
			_empujar(0.45, 3.4, m.global_position)
			_empujar(0.35, 1.8, m.global_position)


# ------------------------------------------------------------------ su luz

func _enfurecer() -> void:
	super()
	if m.replica or _nombre == "":
		return


## Nubes que giran sobre él mientras dura la furia: nada que parezca un rayo eléctrico, la luz viene de adentro.
func _tormenta() -> void:
	if _calidad >= 2 or is_instance_valid(_nube_):
		return
	_nube_ = Node3D.new()
	_mundo().add_child(_nube_)
	_nube_.global_position = m.global_position
	for q in [[9.0, 5.5, 14, Color(0.16, 0.24, 0.21, 0.50)], [10.0, 3.6, 9, Color(0.10, 0.42, 0.27, 0.32)]]:
		var c: Color = q[3]
		Luz.soltar(_nube_, _nube_.global_position + Vector3.UP * float(q[0]), {"tex": "humo", "tapa": 1.0, "n": int(q[2]), "vida": 5.0, "dura": -1.0, "forma": "anillo", "hueco": 0.25, "r": float(q[1]), "dir": Vector3.RIGHT, "abre": 180.0,
				"vel": [0.2, 0.7], "tam": [4.0, 7.0], "curva": "crece", "gira": 14.0, "color": [[0.0, Color(c, 0.0)], [0.25, c], [0.7, c], [1.0, Color(c, 0.0)]]})
	Luz.soltar(_nube_, _nube_.global_position + Vector3.UP * 0.4, {"tex": "chispa", "tapa": 0.2, "n": 26, "vida": 3.4, "dura": -1.0, "forma": "caja", "caja": Vector3(7, 0.4, 7), "dir": Vector3.UP, "abre": 12.0, "vel": [0.7, 1.8],
			"tam": [0.05, 0.14], "curva": "brilla", "color": Gema.BRILLO})


func _apagar_todo() -> void:
	_sin_haces()
	_sin_estelas()
	_punta = Vector3.INF
	_chispea = 0.0
	if is_instance_valid(_copia):
		_copia.queue_free()
	_copia = null
	_copia_anim = null
	for q in _cristales:
		if is_instance_valid(q) and not q.is_queued_for_deletion():
			q.quebrar()
	_cristales.clear()


func _soltar() -> void:
	if _nombre != "":
		_apagar_todo()
	super()


## La luz sube del corazón a la boca antes de soplar, y las heridas se encienden con la furia.
func _vivir(delta: float) -> void:
	super(delta)
	_apartarse(delta)
	var quiere := 0.0
	if _furioso:
		quiere = 0.42 + 0.12 * sin(_reloj * 2.3)
	var sube_ := Vector2(0.1, 0.0)
	match _nombre:
		"aliento":
			sube_ = _sube_luz(0.40, 1.25, 2.85)
		"prisma":
			sube_ = _sube_luz(0.75, 1.52, 2.78)
		"corazon":
			var k := clampf((_t - 0.5) / 3.4, 0.0, 1.0)
			quiere = maxf(quiere, 1.5 * k * k) if _t < REVIENTA + 0.1 else 0.05
			sube_ = Vector2(0.1, 2.2 * k) if _t < REVIENTA else _sube_luz(REVIENTA - 0.2, REVIENTA, REVIENTA + 0.8)
		"furia":
			quiere = maxf(quiere, 1.3 * smoothstep(0.5, 2.1, _t) * (1.0 - smoothstep(3.6, 4.8, _t)))
		"raices", "lluvia", "muralla", "estrella", "reflejo":
			quiere = maxf(quiere, 0.85 * smoothstep(0.2, 1.0, _t) * (1.0 - smoothstep(2.0, 3.0, _t)))
	_brasa = lerpf(_brasa, quiere, 1.0 - exp(-7.0 * delta))
	_carga = sube_ if sube_.y > _carga.y else Vector2(sube_.x if sube_.y > 0.0 else _carga.x, lerpf(_carga.y, sube_.y, 1.0 - exp(-8.0 * delta)))
	m._mat.set_shader_parameter("brasa", _brasa)
	m._mat.set_shader_parameter("carga", _carga.x)
	m._mat.set_shader_parameter("cargando", _carga.y)
	_alumbrar()
	if is_instance_valid(_nube_):
		_nube_.global_position = _nube_.global_position.lerp(m.global_position, 1.0 - exp(-1.2 * delta))
		if not _furioso or m._estado == "ko":
			for q in _nube_.get_children():
				q.emitting = false
			get_tree().create_timer(6.0).timeout.connect(_nube_.queue_free)
			_nube_ = null
	_cuidar(delta)


func _sube_luz(desde: float, hasta: float, fin: float) -> Vector2:
	if _t < desde or _t > fin + 0.4:
		return Vector2(0.9 if _t > fin else 0.1, 0.0)
	return Vector2(lerpf(0.1, 0.9, clampf((_t - desde) / (hasta - desde), 0.0, 1.0)), 1.6 * smoothstep(desde, desde + 0.2, _t) * (1.0 - smoothstep(fin, fin + 0.4, _t)))


## Una sola luz de verdad, en el pecho o donde esté soplando.
func _alumbrar() -> void:
	var cuanta := minf(_brasa * 0.9 + _carga.y * 0.8, 1.4) if _calidad < 2 else 0.0      # más fuerte le quemaba las patas y le salían manchas
	if cuanta < 0.05:
		if _luz != null:
			_luz.visible = false
		return
	if _luz == null:
		_luz = OmniLight3D.new()
		_luz.light_color = Color(0.22, 1.0, 0.52)
		_luz.omni_range = 9.0
		_luz.shadow_enabled = false
		_luz.top_level = true
		add_child(_luz)
	_luz.visible = true
	_luz.light_energy = cuanta
	_luz.global_position = _punta + Vector3.UP * 0.9 if _punta != Vector3.INF and not _haces.is_empty() else _hueso("Pecho", CORAZON) + _dir * 2.2


# ------------------------------------------------------------------ la cabeza

func _animar(delta: float) -> void:
	super(delta)
	if is_instance_valid(_globo) and is_instance_valid(_habla):
		_habla.global_position = _habla.global_position.lerp(_hueso("Cabeza"), 1.0 - exp(-9.0 * delta))
	if _punta != Vector3.INF and _que == ACCION and not _haces.is_empty() and _tam > 0.05:
		_apuntar_boca()


## Gira la cabeza lo que falte para que la boca mire justo adonde llega el chorro.
func _apuntar_boca() -> void:
	var g := esq.get_bone_global_pose(_cabeza)
	var va := (esq.global_transform.affine_inverse() * _punta - g.origin).normalized()
	var es := (g.basis * Vector3(0, -0.12, 1.0)).normalized()
	var falta := es.angle_to(va)
	if falta < 0.01:
		return
	_torcer(_cabeza, es.cross(va).normalized(), clampf(falta, 0.0, 0.7))


## Mira al jugador con todo el cuello, no solo con la cabeza.
func _girar_cabeza(delta: float) -> void:
	var quiere := 0.0
	var baja := 0.0
	var recoge := 0.0
	var rival := _jugador() if _en_pelea() else null
	if rival != null and _cabeza >= 0:                         # si el jugador está en un escalón más arriba, levanta el cuello lo mismo: si no, la cabeza le pasa por encima y lo tapa
		var sube_ := float(rival.global_position.y - m.global_position.y)
		var lejos := _plano(rival.global_position - m.global_position).length()
		if lejos < 9.0 and sube_ > 0.5:
			recoge = clampf(sube_ * 0.17, 0.0, 0.40)
		if _nombre == "corazon" and _t < REVIENTA - 0.3:       # se enrosca sobre su luz: con alguien pegado adelante, un poco más alto
			recoge = minf(recoge + 0.36 * (1.0 - smoothstep(5.2, 6.8, lejos)), 0.60)
	if _que == NADA and _cabeza >= 0 and not _duerme and not (m.replica and _en_pelea() and not m.ajeno()):
		var j := _jugador()
		if j != null:
			var d := _plano(j.global_position - m.global_position)
			var a := wrapf(atan2(d.x, d.z) - modelo.rotation.y, -PI, PI)
			if d.length() < (16.0 if _en_pelea() else 11.0) and absf(a) < 2.3:
				quiere = clampf(a, -1.35, 1.35)
				baja = clampf((7.0 - d.length()) * 0.05, 0.0, 0.22)
	_giro = lerpf(_giro, quiere, 1.0 - exp(-3.2 * delta))
	_baja = lerpf(_baja, baja, 1.0 - exp(-3.2 * delta))
	_recoge = lerpf(_recoge, recoge, 1.0 - exp(-3.2 * delta))
	if _recoge > 0.01:
		_torcer(_cuello[0], Vector3.LEFT, _recoge)
		_torcer(_cuello[1], Vector3.LEFT, _recoge * 0.7)
		_torcer(_cabeza, Vector3.RIGHT, _recoge * 1.5)
	if absf(_giro) > 0.01 or _baja > 0.01:
		for h in _cuello:
			_torcer(h, Vector3.UP, _giro * 0.14)
		_torcer(_cabeza, Vector3.UP, _giro * 0.30)
		_torcer(_cabeza, Vector3(cos(_giro), 0, -sin(_giro)), _baja)

var _baja := 0.0
var _recoge := 0.0


## La cámara va detrás del jugador y él es enorme: lo que se le viene encima a la cámara (un ala, el cuello, un cristal) se deshace en puntitos.
func _despejar() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or m.jugador == null or not is_instance_valid(m.jugador):
		return
	var c := 0.0
	if cam.projection == Camera3D.PROJECTION_PERSPECTIVE and _plano(m.global_position - m.jugador.global_position).length() < 16.0:
		c = clampf(cam.global_position.distance_to(m.jugador.global_position + Vector3.UP * 1.3) * 0.74, 0.0, 5.0)
	if absf(c - _cerca_) > 0.1:
		_cerca_ = c
		m._mat.set_shader_parameter("cerca", c)
		Gema.material().set_shader_parameter("cerca", c * 1.4)          # los cristales y el huevo, todo lo que tape al jugador
		if _cascara != null:
			_cascara.set_shader_parameter("cerca", c * 1.4)


# ------------------------------------------------------------------ el huevo

## Su nido, siempre en el mismo lugar respecto de su casa: si ahí no hay piso parejo, no se ve (es solo para mirarlo).
func _poner_nido() -> void:
	var r := 7.0
	for i in 8:
		var a := float((int(absf(m.origen.x) + absf(m.origen.z)) + i * 3) % 8) * TAU / 8.0
		var p: Vector3 = m.origen + Vector3(sin(a), 0, cos(a)) * r
		var h := _suelo(p)
		var bien := absf(h - _suelo(m.origen)) < 1.7
		for q in [Vector3(1, 0, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, 0, -1), Vector3(1, 0, 1), Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1)]:
			bien = bien and absf(_suelo(p + q) - h) < 0.05 and not m.mundo.es_agua_o_lava(m.mundo.celda_de(p + q))
		if bien:
			_armar_nido(Vector3(floorf(p.x) + 0.5, h, floorf(p.z) + 0.5))
			return


func _armar_nido(p: Vector3) -> void:
	_nido = Node3D.new()
	_nido.name = "Huevo"
	_mundo().add_child(_nido)
	_nido.global_position = p
	_cascara = ShaderMaterial.new()
	_cascara.shader = PINTA
	_cascara.set_shader_parameter("rim_color", Color(0.6, 1.0, 0.8))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var azar := RandomNumberGenerator.new()
	azar.seed = 9
	var filas := 7
	var lados := 9
	var pt := func(i: int, k: int) -> Vector3:
		var v := float(i) / filas
		var rr := 0.50 * pow(sin(PI * pow(v, 0.86)), 0.82) if i > 0 and i < filas else 0.0
		var a := TAU * (k + 0.5 * (i % 2)) / lados
		return Vector3(cos(a) * rr, v * 1.46, sin(a) * rr)
	for i in filas:
		for k in lados:
			for t in [[pt.call(i, k), pt.call(i, k + 1), pt.call(i + 1, k)], [pt.call(i, k + 1), pt.call(i + 1, k + 1), pt.call(i + 1, k)]]:
				if (t[1] - t[0]).cross(t[2] - t[0]).length() > 0.0005:
					Gema._cara(st, [t[0], t[1], t[2]] if (t[1] - t[0]).cross(t[2] - t[0]).dot((t[0] + t[1] + t[2]) / 3.0 - Vector3(0, 0.62, 0)) > 0.0 else [t[0], t[2], t[1]],
							Color(0.13, 0.80, 0.45) * azar.randf_range(0.78, 1.15), azar.randf())
	var huevo := MeshInstance3D.new()
	huevo.mesh = st.commit()
	huevo.material_override = _cascara
	huevo.position.y = 0.10
	huevo.rotation.z = 0.08
	_nido.add_child(huevo)
	for i in 9:                                                # el nido: cristales acostados hacia afuera
		var a := TAU * i / 9.0
		var q := MeshInstance3D.new()
		q.mesh = Gema.malla("racimo", i % 4)
		q.material_override = Gema.material()
		var hacia := Vector3(cos(a), 0, sin(a))
		q.basis = Basis(Vector3.UP.cross(hacia).normalized(), 0.85) * Basis(Vector3.UP, a) * Basis.from_scale(Vector3.ONE * (0.42 + 0.18 * (i % 3)))
		q.position = hacia * 0.62
		_nido.add_child(q)


## Late más fuerte cuando él pelea. Si no hay nadie cerca, él se echa a dormir; si alguien se acerca, se levanta.
func _cuidar(delta: float) -> void:
	if _cascara != null:
		var ritmo := 1.6 if _furioso else (1.0 if _en_pelea() else 0.6)
		_late += delta * ritmo
		_cascara.set_shader_parameter("brasa", (0.35 + 0.9 * pow(0.5 + 0.5 * sin(_late * TAU), 5.0)) * (1.0 if m._estado != "ko" else 0.5))
	if m._estado != "paseo" or _que > GESTO:
		_sin_nadie = 0.0
		_visita = maxf(_visita, 8.0)
		if _duerme:
			_duerme = false
		return
	var j: Node3D = m.jugador
	var lejos := j == null or not is_instance_valid(j) or _plano(j.global_position - m.global_position).length() > 17.0
	if _duerme:
		if not lejos or _v > 0.3:
			_duerme = false
			_descanso = 6.0
			_una_vez("Despierta", GESTO, 0.3, 1.3)
			_sonar("esmeralda_despierta", 0.0, 1.0, 22.0)
			if not m.replica:
				m._espera = 5.6
		elif not m.replica:
			m._espera = 1.0
	elif _que == NADA and lejos and _v < 0.1:
		_sin_nadie += delta
		if _sin_nadie > 10.0:
			_duerme = true
	elif not lejos:
		_sin_nadie = 0.0
	if _nido == null or m.replica or _duerme or lejos:
		return
	_visita -= delta                                           # cada tanto va a ver el huevo, le echa el aliento tibio y espera que le conteste
	if _visita > 0.0 or _que != NADA:
		return
	var hacia := _plano(_nido.global_position - m.origen).normalized()
	var puesto := _nido.global_position - hacia * 5.0
	if _plano(m.global_position - puesto).length() > 0.6 and _visita > -14.0:
		m._destino = puesto
		m._espera = 0.0
		return
	if _visita <= -14.0:
		_visita = 20.0
		return
	m._espera = 9.0
	m._mirar(hacia)
	if modelo.transform.basis.z.normalized().dot(hacia) > 0.985:
		_visita = randf_range(28.0, 45.0)
		_una_vez("Ternura", GESTO, 0.4, 1.0)
		_sonar("esmeralda_ternura", 0.0, 1.0, 20.0)
		if j != null and _plano(j.global_position - m.global_position).length() < 14.0:
			_decir("Mil años… cuidándote.", 2.6, false, 1.0)

var _late := 0.0
var _visita := 6.0


func _andar(delta: float) -> void:
	if _duerme and _v < 0.3:
		_tocar("Dormido", 0.8)
		return
	super(delta)


# ------------------------------------------------------------------ el final

## No cae: se enrosca, se tapa con el ala y se hace montaña. La esmeralda le sube desde el piso, y al final se va en luz.
func _morir(delta: float) -> void:
	if _muerto < 0.0:
		_apagar_todo()
		_sin_marcas()
		_furioso = false
		_piso_ = _suelo(m.global_position)
		m._mat.set_shader_parameter("piso", _piso_)
	var antes := _muerto
	super(delta)
	if antes < 0.0:
		return
	if antes < 2.2 and _muerto >= 2.2:
		_decir("Ahora… te toca a ti.", 2.6, false, 1.15)
	m._mat.set_shader_parameter("gema", clampf((_muerto - 5.4) / 2.6, 0.0, 1.0))
	m._mat.set_shader_parameter("disuelve", clampf((_muerto - 8.5) / 1.1, 0.0, 1.0))
	if _muerto > 8.4 and _muerto < 9.5 and int(_muerto * 20.0) != int(antes * 20.0):
		Gema.chispas(_mundo(), m.global_position + Vector3(randf_range(-2.4, 2.4), randf_range(0.2, 2.4), randf_range(-2.4, 3.4)), 6, 2.4, {"grav": Vector3(0, 1.6, 0), "vida": 1.1})
	if _muerto >= cuanto_cae:
		esq.scale = Vector3.ONE * 0.001

var _piso_ := 0.0


## Vuelve desde la piedra: la luz se junta y él ya está ahí, durmiendo.
func _process(delta: float) -> void:
	super(delta)
	if m == null or not is_instance_valid(m) or anim == null:
		return
	if _nombre == "aparece":
		m._mat.set_shader_parameter("piso", _suelo(m.global_position))
		m._mat.set_shader_parameter("disuelve", clampf(1.0 - _t / 1.4, 0.0, 1.0))
		m._mat.set_shader_parameter("gema", clampf(1.0 - (_t - 1.0) / 1.4, 0.0, 1.0))
	elif _nombre_antes == "aparece":
		m._mat.set_shader_parameter("disuelve", 0.0)
		m._mat.set_shader_parameter("gema", 0.0)
	_nombre_antes = _nombre

var _nombre_antes := ""
