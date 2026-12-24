extends "res://juego3d/combate/criatura_comun.gd"
## Cocodrilo tirano, jefe del Pantano Pulga ("kit": "cocodrilo" en monstruos.json). Un rey que se nombró solo, con un remo de cetro, una corona
## torcida y dos sapos que le llevan la cola. Lo común a todas las criaturas está en criatura_comun.gd; lo suyo:
##   golpe normal   el remazo
##   físicos        mordida (tres) · coletazo · tunda con el remo · golf con el sapo gordo · giro de la muerte · panzazo desde el sapo · rabieta
##   mágicos        fauces de barro · luciérnagas · burbuja · ola de barro · lluvia de sapos · la corona gigante
## Bajo la mitad de la vida le da la rabieta: corre y pega más seguido, y se le suman los ataques más grandes.
## Todo lo que pega se avisa en el piso con tiempo de salir caminando. Cuatro ataques sujetan al que no se corrió: es siempre un aturdido corto
## (AGARRES dice cuánto), lo suelta solo, y entre uno y otro pasan TREGUA segundos por lo menos.
## Los segundos y los lugares son los de las animaciones (GOLPES en herramientas/tirano_ataques.py), en medidas del modelo: _en() las pasa al
## mundo. Los ataques mágicos caen donde está el jugador, cerca o lejos: _correr_efectos() estira la animación hasta ahí. Los sonidos salen de
## herramientas/tirano_juego_sonido.py, corridos igual que acá (PLAN).

const ROJO := Color(1.0, 0.26, 0.14, 0.95)
const BARRO := Color(0.62, 0.44, 0.24)
const LIMA := Color(0.80, 1.0, 0.42)
const DORADO := Color(1.0, 0.80, 0.34)
const PIEL_BURBUJA := preload("res://juego3d/materiales/burbuja_pantano.gdshader")

## ataque: [segundo en que deja de apuntar, a cuánto delante suyo cae, tramos en que la animación va a otra velocidad: [desde, hasta, cuál]]
## Los tramos tienen que ser iguales a PLAN en herramientas/tirano_juego_sonido.py.
const PLAN := {
	"mordida": [0.04, 2.10, [[0.0, 0.24, 0.36]]], "coletazo": [0.10, 0.0, [[0.10, 0.52, 0.55]]], "tunda": [0.06, 2.10, [[0.0, 0.36, 0.42]]],
	"sapazo": [1.45, 2.62, [[1.45, 1.80, 0.60]]], "giro": [0.10, 2.45, [[0.0, 0.45, 0.50], [0.62, 2.12, 1.40]]], "panzazo": [1.02, 1.80, []],
	"ira": [0.50, 0.0, []], "fauces": [1.12, 2.75, []], "luciernagas": [1.24, 2.75, []], "burbuja": [1.30, 2.80, [[2.22, 3.72, 1.36]]],
	"marea": [1.05, 2.75, []], "sapos": [0.75, 2.65, [[0.75, 1.10, 0.60]]], "corona": [1.00, 2.80, []],
}
## [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const ATAQUES := {
	"mordida": [0.0, 3.5, 8.0, 2.4, 1.0], "coletazo": [0.0, 2.9, 11.0, 2.0, 1.0], "tunda": [0.0, 3.6, 13.0, 2.0, 1.0],
	"sapazo": [1.9, 7.5, 15.0, 2.0, 1.0], "giro": [1.0, 3.9, 24.0, 2.0, 0.95], "panzazo": [1.4, 6.0, 15.0, 2.2, 1.0],
	"fauces": [1.6, 7.5, 24.0, 2.4, 1.0], "luciernagas": [1.6, 8.0, 17.0, 2.0, 1.0], "burbuja": [1.6, 7.0, 26.0, 2.0, 0.90],
	"marea": [1.4, 7.0, 18.0, 2.2, 1.0], "sapos": [1.4, 7.5, 22.0, 2.0, 0.85], "corona": [1.6, 7.5, 30.0, 3.0, 0.70],
	"ira": [0.0, 4.5, 40.0, 2.0, 0.49],
}
## Los que lo mueven a él hasta el jugador: cuánto puede retroceder y avanzar, y entre qué segundos.
const PASOS := {
	"mordida": [-0.5, 1.3, 0.04, 0.32], "tunda": [-0.5, 1.4, 0.06, 0.42], "giro": [-0.7, 1.5, 0.26, 0.60], "panzazo": [-0.5, 4.3, 1.07, 1.96],
}
## Los que caen donde esté el jugador: cuánto se puede acercar y alejar de donde caen en la animación.
const ALCANZA := {"sapazo": [-0.7, 5.0], "fauces": [-0.8, 4.8], "luciernagas": [-0.8, 5.2], "burbuja": [-0.8, 4.3], "marea": [-0.7, 4.2], "sapos": [-0.8, 4.8], "corona": [-0.8, 4.8]}
## Los que sujetan: desde y hasta qué segundo de la animación.
const AGARRES := {"giro": [0.60, 2.12], "fauces": [2.14, 2.94], "burbuja": [2.22, 3.72], "corona": [2.05, 2.95]}
const TREGUA := 13.0

const MUERDE := [[0.30, 1.80], [0.567, 2.10], [0.933, 2.50]]          # [segundo, a cuánto delante]
const MASTICA := [2.14, 2.46, 2.72]
const PESA := [2.05, 2.50, 2.86]
const LLUEVE := [[-0.55, 1.95], [0.50, 2.45], [-0.10, 3.05], [0.85, 3.30], [-0.95, 2.85], [0.05, 2.30]]      # dónde cae cada sapo; uno cada 0,24 s
const LLUEVE_T := 1.50
const BICHO_T := 2.17                                                 # la primera luciérnaga; las otras nueve, cada 0,105 s

var cae_sola := true                 # estados.gd no lo tumba de lado: tiene su propio mareo
var dura_aviso := 1.0                # segundos del aviso de su remazo: es grande y lento, se lo ve venir
var v_paseo := 0.62                  # pasea despacio: la cola la llevan otros

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _avance := 0.0                   # cuánto se mueve él para que caiga donde está el jugador
var _llega := Vector2.ZERO           # cuánto se corre lo que tira: adelante y arriba (medidas del modelo)
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _pausa := 1.5                    # respiro entre un especial y otro
var _espera := {}                    # especial -> segundos para poder repetirlo
var _veces := {}                     # especial -> cuántas veces lo hizo
var _tregua := 0.0                   # segundos que faltan para poder sujetar de nuevo
var _anterior := ""
var _furioso := false
var _fuerte := -9.0                  # cuándo hizo el último respingo grande

var _sueltos: Array[int] = []        # los huesos de los efectos
var _corona := -1
var _paje := [-1, -1]                # los dos sapos
var _pompa := -1
var _piel_pompa: MeshInstance3D = null

var _presa: Node3D = null            # el jugador al que tiene sujeto
var _cuerpo: Node3D = null           # su modelo
var _cuerpo_base := Transform3D()
var _cuerpo_desde := Transform3D()
var _como := ""                      # con qué ataque
var _lo_agarro := false              # en las copias: avisaron que lo agarró
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.95
	v_corre = 4.75
	desde_corre = 1.7
	espera_pelea = ["Guardia", 1.0]
	gestos = {"Corona": [3.0, "tirano_corona"], "Trono": [2.2, "tirano_trono"], "Se_les_cae": [2.0, "tirano_cola"], "Dentista": [2.0, "tirano_dentista"],
			"Duerme": [1.6, "tirano_ronca"]}
	golpes = {"Remazo": [0.755, 1.0, "tirano_remazo"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.15, 2.1, "tirano_te_vio"], "gana": ["Celebra", 1.0, 5.2, "tirano_celebra"], "burla": ["Corona", 1.0, 4.4, "tirano_corona"],
		"mordida": ["Mordida", 1.0, 1.7, "tirano_mordida"], "coletazo": ["Coletazo", 1.0, 1.65, "tirano_coletazo"], "tunda": ["Tunda", 1.0, 2.5, "tirano_tunda"],
		"sapazo": ["Sapazo", 1.0, 3.5, "tirano_sapazo"], "giro": ["Giro_muerte", 1.0, 3.5, "tirano_giro"], "panzazo": ["Panzazo", 1.0, 3.6, "tirano_panzazo"],
		"ira": ["Ira", 1.0, 2.6, "tirano_ira"], "fauces": ["Fauces", 1.0, 3.7, "tirano_fauces"], "luciernagas": ["Luciernagas", 1.0, 4.0, "tirano_luciernagas"],
		"burbuja": ["Burbuja", 1.0, 4.5, "tirano_burbuja"], "marea": ["Marea", 1.0, 3.7, "tirano_marea"], "sapos": ["Lluvia_sapos", 1.0, 4.4, "tirano_lluvia"],
		"corona": ["Corona_pesada", 1.0, 4.2, "tirano_corona_pesada"],
	}
	voz = {"herido": ["tirano_herido_1", "tirano_herido_2", "tirano_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "tirano_paso"
	r_muerte = 1.10
	cuanto_cae = 4.9
	rebote = 0.55
	contacto_voz = 0.55


const SIN_EFECTOS := ["Caminar", "Guardia"]      # los únicos clips que no usan nada de PielEfectos

func _montar() -> void:
	super()
	if anim == null or esq == null:
		return
	if con_efectos.is_empty():
		for c in anim.get_animation_list():
			if c not in SIN_EFECTOS:
				con_efectos.append(c)
	_sueltos.clear()
	for i in esq.get_bone_count():
		if esq.get_bone_name(i).begins_with("Fx"):
			_sueltos.append(i)
	_corona = esq.find_bone("Corona")
	_paje = [esq.find_bone("PajeA"), esq.find_bone("PajeB")]
	_pompa = esq.find_bone("FxPompaB")


func _exit_tree() -> void:
	_soltar_presa()
	_callar()


# ------------------------------------------------------------------ qué ataque hace

func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	var desnivel := absf(j.global_position.y - m.global_position.y) if j != null else 99.0
	if desnivel > 3.4:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if not _furioso and vida < 0.5:
		_furioso = true
		m.mult_furia = 1.25                                    # corre y pega más seguido
		_espera["ira"] = float(ATAQUES["ira"][2])
		return _hacer("ira", 0.10)
	if _pausa > 0.0:
		return false
	var opciones := {}
	var menos := INF                                           # de los que puede hacer ahora, los que hizo menos veces: así muestra los catorce
	var d := dist / float(m._escala)
	for k in ATAQUES:
		var a: Array = ATAQUES[k]
		if float(_espera.get(k, 0.0)) <= 0.0 and d >= float(a[0]) and d <= float(a[1]) and vida <= float(a[4]) and k != _anterior and not (AGARRES.has(k) and _tregua > 0.0) \
				and (ALCANZA.has(k) or desnivel < 1.6):            # con un escalón en el medio, solo lo que tira
			opciones[k] = [float(a[3])]
			menos = minf(menos, float(_veces.get(k, 0.0)))
	for k in opciones.keys():
		if float(_veces.get(k, 0.0)) > menos:
			opciones.erase(k)
	if opciones.is_empty():
		return false
	var cual := _sortear(opciones, 0)
	_anota(cual)
	return _hacer(cual, 0.12)


func _anota(cual: String) -> void:
	_anterior = cual
	_veces[cual] = maxf(float(_veces.get(cual, 0.0)) + 1.0, float(_veces.values().max() if not _veces.is_empty() else 0.0) - 1.0)      # el recién desbloqueado no sale una y otra vez
	_espera[cual] = float(ATAQUES[cual][2])
	if AGARRES.has(cual):
		_tregua = TREGUA


# ------------------------------------------------------------------ ayudas

## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var p := m.global_position + (_dir * z + Vector3(_dir.z, 0, -_dir.x) * x) * float(m._escala)
	p.y = _suelo(p)
	return p


## Lo mismo para lo que tira: donde lo lleva _correr_efectos().
func _alla(x: float, z: float) -> Vector3:
	return _en(x, z + _llega.x * _cuanto(z))


## Cuánto de la distancia extra le toca a lo que en la animación está a `z` de él: nada a lo que tiene en las manos, toda a lo que cae.
func _cuanto(z: float) -> float:
	return smoothstep(0.9, float(PLAN[_nombre][1]) - 0.5, z) if ALCANZA.has(_nombre) else 0.0


## Segundos de verdad entre dos momentos de la animación.
func _tarda(accion: String, a: float, b: float) -> float:
	var s := b - a
	for q in PLAN[accion][2]:
		var parte := maxf(0.0, minf(b, float(q[1])) - maxf(a, float(q[0])))
		s += parte / float(q[2]) - parte
	return s


func _marcar(donde: Vector3, r: float, segundos: float) -> void:
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r * float(m._escala), maxf(0.12, segundos), ROJO, "anillo", 0.8)


func _franja(a: Vector3, b: Vector3, ancho: float, segundos: float) -> void:
	Luz.franja(_mundo(), a + Vector3.UP * 0.05, b + Vector3.UP * 0.05, ancho * float(m._escala), maxf(0.12, segundos), ROJO)


## Daña al jugador si está en el círculo, medido en el piso. mult: veces su ataque. clave: esa parte del ataque pega una sola vez.
## En las copias se ve el golpe si lo alcanza, y nada más: devuelve false, así no lo empuja, ni lo aturde, ni le sacude la cámara al que mira.
func _pegar(centro: Vector3, r: float, mult: float, clave := "") -> bool:
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)):
		return false
	if _plano(j.global_position - centro).length() > r * float(m._escala) or absf(j.global_position.y - centro.y) > 2.4:
		return false
	if clave != "":
		_dados[clave] = true
	if m.replica:
		golpe_visual(j.global_position)
		return false
	if float(m.fallo_estados) > 0.0 and randf() < float(m.fallo_estados):
		return false
	var danio := maxi(1, int(round(float(m.datos["ataque"]) * mult * float(m.mult_danio_estados) * randf_range(0.9, 1.1))))
	if j.has_method("recibir_danio"):
		j.recibir_danio(danio, m)
		if int(m.generacion) >= 0 and not m.impacto_sala.is_valid():
			Red.danio_fauna(m.indice_red, m.generacion, danio)      # para el reparto: quién aguantó más
	golpe_visual(j.global_position)
	return true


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
	var a := j.global_position + _plano(j.global_position - desde).normalized() * bloques
	if not m.mundo.es_agua_o_lava(m.mundo.celda_de(a)) and _plano(a - m.origen).length() < float(m.LARGO_CORREA) - 6.0 and _suelo(j.global_position) - _suelo(a) < 1.6:
		_estado_a("empujado", s, bloques, desde)


func _sacudir(fuerza: float, dur: float) -> void:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.global_position.distance_to(m.global_position) > 20.0:
		return
	var cam = j.get("camara")
	if cam != null and cam.has_method("sacudir"):
		cam.sacudir(fuerza, dur)


## Donde pega: una onda en el piso y, si el celular da, un fogonazo de luz. El barro, los terrones y las estrellas vienen con la animación.
func _reventar(donde: Vector3, f: float, color := BARRO) -> void:
	Luz.onda(_mundo(), donde + Vector3.UP * 0.06, 0.3 * f, 2.5 * f, 0.45, Color(color, 0.95))
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 1.2, color, 2.4 * f, 5.0 * f, 0.35)


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 1.3, db, tono, 0.0)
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


# ------------------------------------------------------------------ apuntar

## Lo que tienen todos: mira al jugador, fija la puntería, avisa en el piso, y va más lento o más rápido según el tramo.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		_mirar_jugador()
	elif _pasa(float(p[0])):
		_fijar(accion)
	else:
		m._mirar(_dir)
	_a_ritmo(accion)


func _a_ritmo(accion: String) -> void:
	var r := 1.0
	for q in PLAN[accion][2]:
		if _t >= float(q[0]) and _t < float(q[1]):
			r = float(q[2])
	if r != _ritmo:
		_ritmo = r
		anim.speed_scale = r


func _fijar(accion: String) -> void:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 2.5
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	_desde = m.global_position
	_avance = 0.0
	_llega = Vector2.ZERO
	var k := float(m._escala)
	var falta := d.length() - float(PLAN[accion][1]) * k
	if PASOS.has(accion) and m.puede_mover_estados:
		falta = clampf(falta, float(PASOS[accion][0]) * k, float(PASOS[accion][1]) * k)
		for parte in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * parte, _desde):
				_avance = falta * parte
				break
	elif ALCANZA.has(accion):
		_llega.x = clampf(falta / k, float(ALCANZA[accion][0]), float(ALCANZA[accion][1]))
		_llega.y = clampf((_suelo(_en(0, float(PLAN[accion][1]) + _llega.x)) - _suelo(m.global_position)) / k, -3.4, 3.4)      # en un escalón: a su altura
	_avisar(accion)


## Va hasta donde tiene que estar mientras da el paso, se tira o salta.
func _dar_el_paso(accion: String) -> void:
	var q: Array = PASOS[accion]
	if _avance == 0.0 or _t0 > float(q[3]):
		return
	var p := _desde + _dir * _avance * smoothstep(float(q[2]), float(q[3]), _t)
	m.global_position.x = p.x
	m.global_position.z = p.z
	m.global_position.y = lerpf(m.global_position.y, _suelo(p), 0.3)


## Dónde va a caer todo, en cuanto deja de apuntar.
func _avisar(accion: String) -> void:
	var fin := m.global_position
	m.global_position += _dir * _avance                      # las marcas, desde donde va a estar cuando pegue
	match accion:
		"mordida":
			_marcar(_en(0, 2.10), 1.15, _tarda(accion, 0.04, 0.60))
		"coletazo":
			_marcar(m.global_position, 2.45, _tarda(accion, 0.10, 0.80))
		"tunda":
			_marcar(_en(0, 2.05), 1.20, _tarda(accion, 0.06, 0.50))
		"sapazo":
			_franja(_en(0, 1.2), _alla(0, 2.62), 0.55, _tarda(accion, 1.45, 2.10))
			_marcar(_alla(0, 2.62), 1.05, _tarda(accion, 1.45, 2.14))
		"giro":
			_marcar(_en(0, 2.45), 1.05, _tarda(accion, 0.10, 0.60))
		"panzazo":
			_marcar(_en(0, 1.80), 1.50, _tarda(accion, 1.02, 2.08))
		"ira":
			_marcar(m.global_position, 3.30, _tarda(accion, 0.50, 1.66))
		"fauces":
			_marcar(_alla(0, 2.75), 1.25, _tarda(accion, 1.12, 2.14))
		"luciernagas":
			_marcar(_alla(0, 2.75), 1.10, _tarda(accion, 1.24, 2.25))
		"burbuja":
			_franja(_en(0, 1.4), _alla(0, 2.80), 0.55, _tarda(accion, 1.30, 2.15))
			_marcar(_alla(0, 2.80), 1.05, _tarda(accion, 1.30, 2.22))
		"marea":
			_franja(_en(0, 1.1), _en(0, 4.6 + maxf(0.0, _llega.x)), 1.9, _tarda(accion, 1.05, 2.60))
		"sapos":
			for i in 6:
				_marcar(_sapo(i), 0.68, _tarda(accion, 0.75, LLUEVE_T + 0.24 * i))
		"corona":
			_marcar(_alla(0, 2.80), 1.35, _tarda(accion, 1.00, 2.05))
	m.global_position = fin


func _sapo(i: int) -> Vector3:
	return _alla(float(LLUEVE[i][0]), float(LLUEVE[i][1]))


# ------------------------------------------------------------------ cada ataque

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_avance = 0.0
	_llega = Vector2.ZERO
	_lo_agarro = false
	if not super(nombre, mezcla):
		return false
	if PLAN.has(nombre):
		_a_ritmo(nombre)
	return true


## Lo que dura de verdad, contando los tramos más lentos y más rápidos.
func _dura() -> float:
	return _tarda(_nombre, 0.0, minf(_planta, _fin)) if PLAN.has(_nombre) else super()


## El ataque que hizo en el juego que lo maneja: sus cuentas quedan como si lo hubiera elegido él.
func _visto(accion: String, _puntos: Array) -> void:
	if not ATAQUES.has(accion):
		return
	_anota(accion)
	if accion == "ira":
		_furioso = true
		m.mult_furia = 1.25


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+agarra":
		_lo_agarro = AGARRES.has(_nombre)
	else:
		super(nombre, puntos)


func _paso(accion: String, _delta: float) -> void:
	if not PLAN.has(accion):
		return
	_preparar(accion)
	if PASOS.has(accion):
		_dar_el_paso(accion)
	if AGARRES.has(accion):
		_sujetar(accion)
	match accion:
		"mordida":
			for i in 3:
				if _pasa(float(MUERDE[i][0])):
					var c := _en(0, float(MUERDE[i][1]))
					if _pegar(c, 1.0, [0.45, 0.45, 0.8][i]):
						_sacudir(0.07 + 0.04 * i, 0.15)
						if i == 2:
							_empujar(0.25, 1.4, m.global_position)
		"coletazo":
			if _pasa(0.76):
				_reventar(m.global_position, 1.0)
			if _t >= 0.74 and _t0 < 0.92 and _pegar(m.global_position, 2.40, 1.3, "cola"):
				_estado_a("frenado", 1.5, 30.0, m.global_position)
				_empujar(0.30, 2.2, m.global_position)
				_sacudir(0.14, 0.25)
		"tunda":
			for i in 2:
				if _pasa([0.44, 0.90][i]) and _pegar(_en(0, 1.95), 1.15, 0.55):
					_sacudir(0.08, 0.15)
			if _pasa(0.92):                                    # el tercero es la vuelta entera: otra marca, más grande
				_marcar(_en(0, 0.8), 2.35, _tarda(accion, 0.92, 1.70))
			if _pasa(1.70):
				_reventar(_en(0, 1.6), 1.1)
				if _pegar(_en(0, 0.8), 2.30, 1.1):
					_empujar(0.35, 2.6, m.global_position)
					_sacudir(0.18, 0.3)
		"sapazo":
			if _pasa(2.14):
				var c := _alla(0, 2.62)
				_reventar(c, 0.9)
				if _pegar(c, 1.0, 1.6):
					_empujar(0.35, 2.4, c - _dir)
					_sacudir(0.16, 0.3)
		"panzazo":
			sube = maxf(0.0, _alto_de(_pecho)) if _t > 1.05 and _t < 2.08 else 0.0      # el nombre y la barra saltan con él
			if _pasa(1.07):
				_nube(_en(0, 0.75) + Vector3.UP * 0.2, 8, 1.1 * float(m._escala))
			if _pasa(2.08):
				var c := _en(0, 1.80)
				_reventar(c, 1.5)
				_sacudir(0.24, 0.45)
				if _pegar(c, 1.45, 1.9):
					_empujar(0.35, 2.4, m.global_position)
		"ira":
			if _pasa(1.66):
				_reventar(m.global_position, 1.9)
				_sacudir(0.20, 0.6)
				if _pegar(m.global_position, 3.25, 0.8):
					_empujar(0.40, 2.8, m.global_position)
		"fauces":
			if _pasa(1.12):
				_reventar(_en(-0.9, 0.44), 0.7)
				_sacudir(0.08, 0.2)
			if _pasa(float(MASTICA[0])):
				_reventar(_alla(0, 2.75), 1.3)
				_sacudir(0.22, 0.4)
		"luciernagas":
			for i in 10:
				if _pasa(BICHO_T + 0.105 * i):
					if _pegar(_alla(0, 2.75), 1.05, 0.15 if i < 9 else 0.35) and i == 9:
						_empujar(0.25, 1.4, m.global_position)
			if _pasa(BICHO_T + 0.945):
				_reventar(_alla(0, 2.75), 1.1, LIMA)
				_sacudir(0.10, 0.2)
		"marea":
			if _t > 1.60 and _t < 3.05:
				var z := lerpf(1.10, 4.24, clampf((_t - 1.62) / 1.48, 0.0, 1.0)) + 0.30
				if _pegar(_en(0, z + _llega.x * _cuanto(z)), 1.35, 1.6, "ola"):
					_estado_a("frenado", 1.4, 25.0, m.global_position)
					_empujar(0.45, 2.8, m.global_position)
					_sacudir(0.18, 0.4)
		"sapos":
			for i in 6:
				if _pasa(LLUEVE_T + 0.24 * i):
					var c := _sapo(i)
					_reventar(c, 0.55)
					_sacudir(0.05, 0.1)
					if _pegar(c, 0.68, 0.55):
						_estado_a("frenado", 1.2, 30.0, c)
		"corona":
			if _pasa(1.30):
				Luz.columna(_mundo(), _alla(0, 2.80), 1.0, 6.5, 0.85, Color(DORADO, 0.55), Color(1.0, 0.94, 0.70, 0.75))
			if _pasa(float(PESA[0])):
				_reventar(_alla(0, 2.80), 1.8, DORADO)
				_sacudir(0.30, 0.55)


## A cuánto del piso está un hueso, por encima de donde suele estar parado.
func _alto_de(hueso: int) -> float:
	return (esq.get_bone_global_pose(hueso).origin.y - esq.get_bone_global_rest(hueso).origin.y) * float(m._escala) if hueso >= 0 else 0.0


# ------------------------------------------------------------------ los que sujetan: un aturdido corto y lo suelta solo

func _sujetar(accion: String) -> void:
	var de := float(AGARRES[accion][0])
	if _pasa(de):
		var c := _en(0, 2.45) if accion == "giro" else _alla(0, float(PLAN[accion][1]))
		var r: float = {"giro": 0.95, "fauces": 1.15, "burbuja": 0.95, "corona": 1.25}[accion]
		var cuanto: float = {"giro": 0.6, "fauces": 1.0, "burbuja": 0.4, "corona": 1.2}[accion]
		if _pegar(c, r, cuanto):
			_agarrar(accion)
	if _lo_agarro and _presa == null and _t >= de and _t < float(AGARRES[accion][1]) - 0.1:      # en las copias: avisaron que lo agarró
		_agarrar(accion)
	if _presa == null:
		return
	var aqui: Vector3 = _presa.global_position if is_instance_valid(_presa) else m.global_position
	match accion:
		"giro":
			for s in [1.10, 1.60]:
				if _pasa(s):
					_pegar(aqui, 9.0, 0.25)
					_sacudir(0.10, 0.2)
			if _pasa(2.12):
				_pegar(aqui, 9.0, 0.7)
				_sacudir(0.16, 0.3)
				_empujar(0.40, 2.6, m.global_position)
		"fauces":
			for s in [MASTICA[1], MASTICA[2]]:
				if _pasa(float(s)):
					_pegar(aqui, 9.0, 0.4)
					_sacudir(0.10, 0.2)
		"burbuja":
			if _pasa(3.38):
				_pegar(aqui, 9.0, 0.6)
				_sacudir(0.10, 0.2)
				if _calidad < 3:
					Luz.soltar(_mundo(), aqui + Vector3.UP * 1.7, {"tex": "gotita", "tapa": 1.0, "n": 16, "vida": 0.6, "r": 0.8, "forma": "bola", "afuera": true, "vel": [1.5, 3.2],
							"grav": Vector3(0, -7, 0), "tam": [0.12, 0.26], "color": GOTAS})
			if _pasa(3.72):
				_pegar(aqui, 9.0, 0.5)
				_sacudir(0.14, 0.25)
		"corona":
			for s in [PESA[1], PESA[2]]:
				if _pasa(float(s)):
					_pegar(aqui, 9.0, 0.45)
					_sacudir(0.16, 0.2)

const GOTAS := [[0.0, Color(0.72, 0.92, 0.55, 1.0)], [0.8, Color(0.66, 0.86, 0.50, 0.9)], [1.0, Color(0.6, 0.8, 0.45, 0.0)]]


## Lo tiene: queda aturdido lo que dura el agarre, ni un momento más, y su cuerpo acompaña lo que se ve.
func _agarrar(accion: String) -> void:
	_lo_agarro = false
	var j := _jugador()
	if j == null:
		return
	_estado_a("aturdido", _tarda(accion, float(AGARRES[accion][0]), float(AGARRES[accion][1])), 0.0, m.global_position)
	var cuerpo := _cuerpo_de(j)
	var e := Estados.si_hay(j)
	if cuerpo == null or cuerpo == j or (not m.replica and (e == null or not e.tiene("aturdido"))):      # es inmune: le pega, pero no lo sujeta
		return
	if not m.replica:
		m.avisar_acto("+agarra")
	_presa = j
	_cuerpo = cuerpo
	_como = accion
	_cuerpo_base = cuerpo.transform
	_cuerpo_desde = cuerpo.global_transform


## El modelo de un jugador: el de este juego o uno de la red.
func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and j.get(p) is Node3D:
			return j.get(p)
	return null


## Mueve solo el modelo del jugador (él sigue parado en su lugar): lo sacude, lo hace flotar, lo clava. Va después de la animación.
func _llevar() -> void:
	if _presa == null:
		return
	if not is_instance_valid(_presa) or not is_instance_valid(_cuerpo) or _nombre != _como:
		_soltar_presa()
		return
	var hasta := float(AGARRES[_como][1])
	var u := _t - float(AGARRES[_como][0])
	var parado := _presa.global_transform * _cuerpo_base
	var t := parado
	match _como:
		"giro":                                                # de los pies, en la boca: gira con él y sale volando
			if _t < hasta:
				var cab := esq.global_transform * esq.get_bone_global_pose(_cabeza)
				var b := cab.basis.orthonormalized()
				var tendido := Basis(b.x, b.z, -b.y)
				t = _mezcla(_cuerpo_desde, Transform3D(tendido * Basis.from_scale(parado.basis.get_scale()), cab.origin + b * Vector3(0, -0.05, 0.72) * float(m._escala)), smoothstep(0.0, 0.16, u))
				_cuerpo_desde = _cuerpo_desde if u < 0.16 else t
			else:
				var f := clampf((_t - hasta) / 0.42, 0.0, 1.0)
				t = _mezcla(_cuerpo_desde, parado, f)
				t.origin.y += 3.4 * f * (1.0 - f)
				if f >= 1.0:
					_nube(_presa.global_position + Vector3.UP * 0.1, 6, 0.8)
					_soltar_presa()
					return
		"fauces":                                              # entre las dos quijadas, lo mastican
			var f := smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(hasta - 0.12, hasta, _t))
			t = Transform3D(Basis(Vector3(0.9, 0, 0.4).normalized(), 0.26 * f * sin(TAU * 4.0 * u)) * parado.basis, parado.origin + Vector3.UP * 0.22 * f * absf(sin(TAU * 2.0 * u)))
		"burbuja":                                             # flota dentro, dando vueltas despacio, y al reventar se cae
			var c := (esq.global_transform * esq.get_bone_global_pose(_pompa)).origin
			var gira := Basis(Vector3(0.3, 0.2, 1.0).normalized(), 2.4 * smoothstep(0.0, 1.2, u)) * parado.basis
			var adentro := Transform3D(gira, c - gira.y.normalized() * 0.80)
			if _t < 3.38:
				t = _mezcla(_cuerpo_desde, adentro, smoothstep(0.0, 0.22, u))
				_cuerpo_desde = _cuerpo_desde if u < 0.22 else t
			else:
				var f := clampf((_t - 3.38) / 0.34, 0.0, 1.0)
				t = _mezcla(_cuerpo_desde, parado, f * f)
		"corona":                                              # cada palmada lo clava un poco más, y después sale de un salto
			var hondo := 0.40 * smoothstep(0.0, 0.05, u) + 0.35 * smoothstep(0.45, 0.50, u) + 0.30 * smoothstep(0.81, 0.86, u)
			t.origin.y -= hondo * (1.0 - smoothstep(hasta - 0.06, hasta, _t))
	_cuerpo.global_transform = t
	if _t >= hasta and _como != "giro":
		_soltar_presa()


## De una postura a otra, sin perder el tamaño.
func _mezcla(a: Transform3D, b: Transform3D, f: float) -> Transform3D:
	var q := a.orthonormalized().interpolate_with(b.orthonormalized(), f)
	return Transform3D(q.basis * Basis.from_scale(b.basis.get_scale()), a.origin.lerp(b.origin, f))


## Devuelve su cuerpo a su lugar, pase lo que pase (lo soltó, se lo cortaron, lo derrotaron, se fue).
func _soltar_presa() -> void:
	if _presa != null and _cuerpo != null and is_instance_valid(_cuerpo):
		_cuerpo.transform = _cuerpo_base
		if is_instance_valid(_presa) and _presa.get("ko") == true:
			_cuerpo.rotation.x = -PI / 2.0                      # quedó tendido, como siempre
	_presa = null
	_cuerpo = null
	_como = ""
	_lo_agarro = false


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	_tregua = maxf(0.0, _tregua - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_furioso = false                                       # volvió a su lugar: el próximo encuentro empieza de nuevo
		m.mult_furia = 1.0


func _pensar(delta: float) -> void:
	super(delta)
	if m._estado != "ko" and not _estatua and not m.puede_atacar_estados and _efectos != null and _clip == "Aturdido":
		_efectos.visible = true                                # sus estrellitas son las suyas


func _animar(delta: float) -> void:
	super(delta)
	if _debe > 0.0:                                            # no se ve: no se movió nada
		if _presa != null:
			_llevar()
		return
	_correr_efectos()
	_llevar()
	_dibujar_burbuja()


## Lo que tira llega hasta el jugador, esté cerca o lejos: los efectos (y el sapo pelota y la corona) se corren adelante a medida que se
## alejan de él. En el panzazo, al revés: él salta y los sapos se quedan donde estaban, y después lo alcanzan corriendo.
func _correr_efectos() -> void:
	if _nombre == "panzazo" and _avance != 0.0:
		var atras := -_dir.dot(m.global_position - _desde) / float(m._escala) * (1.0 - smoothstep(2.5, 3.6, _t))
		for h in _paje:
			_correr(h, Vector3(0, 0, atras))
		return
	if _llega == Vector2.ZERO or not ALCANZA.has(_nombre):
		return
	var todo := Vector3(0, _llega.y, _llega.x)
	for h in _sueltos:
		if esq.get_bone_pose_scale(h).x > 0.01 or esq.get_bone_pose_scale(h).y > 0.01:
			var f := _cuanto(esq.get_bone_pose_position(h).z)
			if f > 0.001:
				_correr(h, todo * f)
	if _nombre == "sapazo":
		_correr(_paje[1], todo * smoothstep(1.895, 2.14, _t) * (1.0 - smoothstep(2.85, 3.75, _t)))
	elif _nombre == "corona" and _corona >= 0:
		var g := esq.get_bone_global_pose(_corona)
		var f := _cuanto(g.origin.z)
		if f > 0.001:
			var madre := esq.get_bone_global_pose(esq.get_bone_parent(_corona))
			esq.set_bone_pose_position(_corona, madre.affine_inverse() * (g.origin + todo * f))


func _correr(hueso: int, cuanto: Vector3) -> void:
	if hueso >= 0:
		esq.set_bone_pose_position(hueso, esq.get_bone_pose_position(hueso) + cuanto)


## La piel de la burbuja, transparente: los brillos y los aros vienen con la animación.
func _dibujar_burbuja() -> void:
	var tam := esq.get_bone_pose_scale(_pompa).x if _pompa >= 0 and _clip == "Burbuja" and _que == ACCION else 0.0
	if tam < 0.03:
		if _piel_pompa != null:
			_piel_pompa.visible = false
		return
	if _piel_pompa == null:
		_piel_pompa = MeshInstance3D.new()
		var esfera := SphereMesh.new()
		esfera.radial_segments = 32
		esfera.rings = 16
		esfera.radius = 0.985
		esfera.height = 1.97
		_piel_pompa.mesh = esfera
		var mat := ShaderMaterial.new()
		mat.shader = PIEL_BURBUJA
		_piel_pompa.material_override = mat
		_piel_pompa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_piel_pompa.top_level = true
		add_child(_piel_pompa)
	_piel_pompa.visible = true
	_piel_pompa.global_transform = esq.global_transform * esq.get_bone_global_pose(_pompa)


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar()
	_soltar_presa()
	if clip == "Muerte":
		sonido = "tirano_muere"
		mezcla = 0.22 if _t_en_el_aire else mezcla
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)

var _t_en_el_aire := false           # lo derrotaron en pleno salto

func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.15:
		_callar()
	_t_en_el_aire = sube > 0.3
	super()
	_soltar_presa()
	if ATAQUES.has(era):
		_pausa = randf_range(1.0, 1.9) if _furioso else randf_range(1.9, 3.2)
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 0.5)


## Corre sin apuro: arrastra la cola y a los dos que se la llevan.
func _andar(delta: float) -> void:
	super(delta)
	if _corre and _clip == corre_con:
		anim.speed_scale = clampf(_v / v_corre, 0.46, 1.4)


## Le pegaron. Es un jefe: no pega un respingo con cada golpe, solo de vez en cuando; si el golpe fue grande, se tambalea.
func _doler(cuanto: float, primera: bool) -> void:
	if _que >= GOLPE or _v > 0.7 or primera or _reloj - _dolio < 1.6:
		_sacudon = maxf(_sacudon, 0.55)
	elif cuanto > float(m.vida_max) * 0.06 and _reloj - _fuerte > 9.0:
		_una_vez("Impacto_fuerte", DOLOR, 0.05, 1.15, 0.8)
		_fuerte = _reloj
		_dolio = _reloj
	else:
		_una_vez("Impacto", DOLOR, 0.05, 1.10)
		_dolio = _reloj


func _cambio(venia: String, ahora: String) -> void:
	if ahora == "caza" and venia == "paseo":
		_pausa = 1.2
	super(venia, ahora)
