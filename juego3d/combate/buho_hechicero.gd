extends "res://juego3d/combate/criatura_comun.gd"
## Búho hechicero (108), el primer ÉLITE ("kit": "buho" en monstruos.json). Sabio, vanidoso y con libros que muerden. Lo común a todas
## las criaturas está en criatura_comun.gd; lo suyo:
##   golpe normal   plumazo o aletazo. Mismo daño y al mismo ritmo que el búho de antes
##   en tierra      luna · tres lunas · murciélagos de tinta · el grimorio que muerde · páginas · picada · se esfuma y sale por otro lado;
##                  bajo la mitad de la vida se enfurece y suma el eclipse (se apagan sus cinco velas y revienta)
##   en el aire     cada tanto agranda su pluma, se le para encima como en una tabla y pelea desde arriba: rasante de ida y vuelta, la
##                  pluma como lanza, lluvia de plumas, rayo de luna, el grimorio gigante que se traga al jugador y, enfurecido, la lluvia
##                  de estrellas. Después aterriza. Si mientras vuela le sacan bastante vida o lo aturden, se cae y queda un rato mareado
## Todo lo que pega se avisa en el piso con tiempo de salir caminando. Cada especial va en lugar de golpes normales: a un jugador que no se
## mueve le quita, en total, lo mismo que antes (pruebas/buho_hechicero.tscn lo mide).
## Los segundos y los lugares son los de las animaciones (herramientas/buho_hechicero_clips.py y buho_hechicero_aire.py), en medidas del
## modelo: _en() las pasa al mundo. Los sonidos salen de buho_hechicero_sonidos.py --juego, ya corridos igual que acá (PLAN).

const E := 1.10                      # cuánto se agrandó el modelo (ESCALA en buho_hechicero.py)
const ROJO := Color(1.0, 0.30, 0.18, 0.95)
const NOCHE := Color(0.62, 0.42, 1.0)
const LUNA := Color(0.80, 0.93, 1.0)

## ataque: [segundo en que deja de apuntar, desde y hasta qué segundo va más lento, a qué velocidad, a cuánto delante suyo cae]
## Tiene que ser igual a PLAN en herramientas/buho_hechicero_sonidos.py.
const PLAN := {
	"luna": [0.28, 0.0, 0.44, 0.60, 0.0], "tres": [0.50, 0.20, 0.80, 0.62, 0.0], "murcielagos": [0.50, 0.0, 0.50, 0.75, 0.0],
	"mordisco": [0.10, 0.04, 0.34, 0.36, 0.0], "paginas": [0.42, 0.0, 0.50, 0.75, 0.0], "picada": [0.52, 0.0, 0.0, 1.0, 1.35],
	"eclipse": [2.60, 0.0, 0.0, 1.0, 2.35],
	"rasante": [0.24, 0.08, 0.46, 0.55, 2.45], "lanza": [0.34, 0.28, 0.90, 0.72, 2.75], "plumas": [0.34, 0.18, 0.60, 0.70, 2.80],
	"rayo": [0.62, 0.0, 0.0, 1.0, 3.00], "bombazo": [0.46, 0.40, 1.12, 0.85, 2.75], "estrellas": [1.05, 0.0, 0.0, 1.0, 2.75],
}
## En tierra: [distancia mínima, máxima, segundos para repetirlo, qué tan seguido lo elige, con qué parte de la vida se le desbloquea]
const TIERRA := {
	"luna": [1.4, 7.0, 9.0, 2.6, 1.0], "tres": [1.4, 6.5, 16.0, 2.0, 0.9], "murcielagos": [1.6, 6.0, 15.0, 2.2, 1.0],
	"mordisco": [0.0, 2.9, 8.0, 2.6, 1.0], "paginas": [1.2, 5.2, 14.0, 2.0, 1.0], "picada": [1.6, 5.0, 11.0, 2.2, 1.0],
	"esfuma": [0.0, 2.6, 17.0, 1.4, 0.85], "eclipse": [0.0, 5.5, 32.0, 2.4, 0.5],
}
const AIRE := ["rasante", "lanza", "plumas", "rayo", "bombazo"]      # y "estrellas" cuando está enfurecido
const PUESTO := 3.05                 # a cuánto del jugador se queda flotando
const AGUANTA := 0.20                # qué parte de su vida hay que sacarle mientras vuela para botarlo

const MURCI_T := 0.70                # sale uno cada 0,06
const PLUMAS_T := [0.925, 1.265, 1.605]      # cuándo se clava cada tanda
const PLUMAS_R := [[2.15, 1.75, 2.05, 1.70, 2.25], [2.85, 2.55, 2.95, 2.60, 2.80], [3.55, 3.85, 3.40, 3.80, 3.60]]
const PLUMAS_A := [[-26, -13, 0, 13, 26], [-20, -9, 3, 14, 23], [-17, -8, -1, 9, 17]]
const RAYO_0 := 1.26
const RAYO_1 := 2.62
const MUERDE := [1.26, 1.52, 1.72]
const ESCUPE := 2.06
const ESTRELLA_T := [2.30, 2.62, 2.94, 3.26, 3.58, 3.90, 4.52]
const ESTRELLA_A := [110, 254, 38, 182, 326, 74, 20]
const ESTRELLA_R := [1.45, 1.40, 1.55, 1.45, 1.35, 1.10, 0.0]

var cae_sola := true                 # estados.gd no lo tumba de lado ni le pone estrellitas: tiene lo suyo
var dura_aviso := 0.80               # segundos del aviso de su golpe normal: es grande y lento, se lo ve venir
var v_paseo := 0.75                  # pasea tranquilo, apoyado en su pluma

var _dir := Vector3.FORWARD          # hacia dónde va el ataque en curso
var _desde := Vector3.ZERO
var _corre_ := 0.0                   # cuánto se acomoda, adelante o atrás, para que caiga donde está el jugador
var _dados := {}                     # qué partes de este ataque ya le pegaron
var _pausa := 1.5                    # respiro entre un especial y otro
var _espera := {}                    # especial de tierra -> segundos para poder repetirlo
var _anterior := ""

var _volando := false
var _bajando := false
var _vuela_en := 6.0                 # segundos de pelea que faltan para despegar
var _quedan := 0                     # ataques que le quedan en este vuelo
var _bolsa := []                     # los del aire, mezclados: no repite ninguno hasta haberlos usado todos
var _respira_aire := 0.0
var _saco := 0.0                     # vida que le sacaron en este vuelo
var _botar := false
var _no_avanza := 0.0                # segundos flotando lejos sin poder acercarse
var _no_llega := 0.0                 # se rindió: por estos segundos no lo vuelve a seguir por el aire
var _furioso := false
var _cayo_muerto := false
var _lo_trago := false               # en las copias: avisaron que el grimorio agarró al jugador
var _sin_noticias := 0.0             # en las copias: segundos flotando sin que llegue ningún aviso
var en_el_aire: bool:                # lo mira monstruo3d.gd: la altura es cosa suya
	get:
		return _volando or _alza > 0.0

## Mientras vuela, el monstruo de verdad sube con él y su modelo baja lo mismo: así los golpes, los números, las flechas y su nombre
## quedan a su altura, y el que está al lado lo alcanza con la espada.
var _alza := 0.0
var _piso := 0.0
var _sale := Vector3.ZERO            # lo mismo de costado: cuánto se alejó de su lugar en el rasante
var _junta_en := 0.1                 # si se lo cortan lejos, en cuántos segundos queda parado donde estaba su cuerpo
var _tragado: Node3D = null          # el jugador que está adentro del grimorio
var _voz: AudioStreamPlayer3D = null # el sonido de lo que está haciendo: si lo cortan, se apaga con él


func _init() -> void:
	v_camina = 0.58
	v_corre = 2.29
	gestos = {
		"Leer": [3.0, "buho_leer"], "Vigilar": [2.5, ""], "Acicalarse": [2.0, "buho_acicala"], "Escribir": [2.0, "buho_escribir"],
		"Encender_vela": [1.8, "buho_vela"], "Dormitar": [1.6, "buho_dormita"],
	}
	golpes = {"Plumazo": [0.42, 3.0, "buho_plumazo"], "Aletazo": [0.46, 2.0, "buho_aletazo"]}
	acciones = {
		"sorpresa": ["Sorpresa", 1.2, 1.6, "buho_sorpresa"], "aparece": ["Aparecer", 1.0, 1.6, "buho_aparece"], "gana": ["Victoria", 1.0, 4.9, "buho_victoria"],
		"furia": ["Enfurecerse", 1.0, 2.6, "buho_furia"], "luna": ["Luna", 1.0, 1.25, "buho_luna"], "tres": ["Tres_lunas", 1.0, 2.0, "buho_tres_lunas"],
		"murcielagos": ["Murcielagos", 1.0, 1.7, "buho_murcielagos"], "mordisco": ["Mordisco", 1.0, 1.25, "buho_mordisco"],
		"paginas": ["Paginas", 1.0, 2.0, "buho_paginas"], "picada": ["Picada", 1.0, 2.5, "buho_picada"], "eclipse": ["Eclipse", 1.0, 5.0, "buho_eclipse"],
		"esfuma": ["Desaparecer", 1.0, 99.0, "buho_esfuma"],
		"despega": ["Despegar", 1.0, 99.0, "buho_despega"], "rasante": ["Rasante", 1.0, 99.0, "buho_rasante"], "lanza": ["Lanza_pluma", 1.0, 99.0, "buho_lanza"],
		"plumas": ["Lluvia_de_plumas", 1.0, 99.0, "buho_plumas"], "rayo": ["Rayo_de_luna", 1.0, 99.0, "buho_rayo"], "bombazo": ["Bombazo", 1.0, 99.0, "buho_bombazo"],
		"estrellas": ["Lluvia_de_estrellas", 1.0, 99.0, "buho_estrellas"], "aterriza": ["Aterrizar", 1.0, 99.0, "buho_aterriza"],
		"derribado": ["Derribado", 1.0, 99.0, "buho_derribado"],
	}
	voz = {"herido": ["buho_herido_1", "buho_herido_2", "buho_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "buho_paso"
	r_muerte = 1.12
	cuanto_cae = 4.6
	rebote = 0.50
	contacto_voz = 0.44


const SIN_EFECTOS := ["Idle", "Guardia", "Vigilar", "Caminar", "Correr"]      # los únicos clips que no usan nada de PielEfectos

func _montar() -> void:
	super()
	if con_efectos.is_empty() and anim != null:
		for c in anim.get_animation_list():
			if c not in SIN_EFECTOS:
				con_efectos.append(c)


func _exit_tree() -> void:
	_escupir()
	_callar()


# ------------------------------------------------------------------ lo que le pregunta monstruo3d.gd

func ocupado() -> bool:
	return _volando or super()


func _elegir_especial(dist: float) -> bool:
	var j := _jugador()
	if j == null or absf(j.global_position.y - m.global_position.y) > 3.5:
		return false
	var vida := float(m.vida) / maxf(1.0, float(m.vida_max))
	if not _furioso and vida < 0.5:
		_furioso = true
		m.mult_furia = 1.25                                    # corre y pega más seguido
		_vuela_en = minf(_vuela_en, 5.0)
		return _hacer("furia")
	if _pausa > 0.0:
		return false
	if _vuela_en <= 0.0 and dist < 7.0:
		_quedan = 4 if _furioso else 3
		return _hacer("despega", 0.12)
	var opciones := {}
	for k in TIERRA:
		var a: Array = TIERRA[k]
		if float(_espera.get(k, 0.0)) <= 0.0 and dist >= float(a[0]) and dist <= float(a[1]) and vida <= float(a[4]) and k != _anterior:
			opciones[k] = [float(a[3])]
	if opciones.is_empty():
		return false
	var cual := _sortear(opciones, 0)
	_anterior = cual
	_espera[cual] = float(TIERRA[cual][2])
	return _hacer(cual, 0.12)


## Caminando no puede seguir (un escalón alto, el agua). De vuelta a su casa va volando bajito: pasa por encima. Persiguiendo a alguien,
## despega y lo sigue por el aire: tirarlo por un barranco o saltar un desnivel no alcanza para que lo pierda.
func sin_paso(objetivo: Vector3, paso: float) -> bool:
	var d := _plano(objetivo - m.global_position)
	if m._estado == "vuelta":
		m.global_position += d.normalized() * minf(paso, d.length())
		m.global_position.y = lerpf(m.global_position.y, _suelo(m.global_position), 0.15)
		m._mirar(d)
		return true
	if m._estado != "caza" or _no_llega > 0.0 or m.replica or _que >= GOLPE or not m.puede_atacar_estados or d.length() > 11.0 or absf(objetivo.y - m.global_position.y) > 5.0:
		return false
	_quedan = 4 if _furioso else 3
	return _hacer("despega", 0.12)


# ------------------------------------------------------------------ ayudas

## Por el aire pasa cualquier desnivel; sobre el agua no se mete, por si lo botan.
func _aire_ok(p: Vector3) -> bool:
	var c: Vector2i = m.mundo.celda_de(p)
	return not m.mundo.es_agua_o_lava(c) and _plano(p - m.origen).length() < float(m.LARGO_CORREA) - 1.0 and absf(_suelo(p) - _piso) < 5.0


## De medidas del modelo (x a su izquierda, z adelante) al piso del mundo.
func _en(x: float, z: float) -> Vector3:
	var k := E * float(m._escala)
	var p := m.global_position - _sale + (_dir * z + Vector3(_dir.z, 0, -_dir.x) * x) * k
	p.y = _suelo(p)
	return p


## Segundos de verdad entre dos momentos de la animación (se prepara más lento de lo que pega).
func _tarda(accion: String, a: float, b: float) -> float:
	var p: Array = PLAN[accion]
	var lento := maxf(0.0, minf(b, float(p[2])) - maxf(a, float(p[1])))
	return b - a - lento + lento / float(p[3])


func _a_ritmo(r: float) -> void:
	_ritmo = r
	anim.speed_scale = r


func _marcar(donde: Vector3, r: float, segundos: float, tex := "anillo") -> void:
	Luz.marca(_mundo(), donde + Vector3.UP * 0.05, r * E * float(m._escala), maxf(0.12, segundos), ROJO, tex, 0.8)


func _franja(a: Vector3, b: Vector3, ancho: float, segundos: float) -> void:
	Luz.franja(_mundo(), a + Vector3.UP * 0.05, b + Vector3.UP * 0.05, ancho * E * float(m._escala), maxf(0.12, segundos), ROJO)


## Daña al jugador si está en el círculo (medido en el piso, aunque él esté volando). mult: veces su ataque. Con `otro`, en toda la franja.
## En las copias se ve el golpe si lo alcanza, y nada más: devuelve false, así no lo empuja, ni lo aturde, ni le sacude la cámara al que mira.
func _pegar(centro: Vector3, r: float, mult: float, clave := "", otro := Vector3.INF) -> bool:
	var j := _jugador()
	if j == null or (clave != "" and _dados.has(clave)):
		return false
	var cerca := centro
	if otro != Vector3.INF:
		var a := _plano(otro - centro)
		cerca = centro + a * clampf(_plano(j.global_position - centro).dot(a) / maxf(a.length_squared(), 0.001), 0.0, 1.0)
	if _plano(j.global_position - cerca).length() > r * E * float(m._escala) or absf(j.global_position.y - centro.y) > 2.6:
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


## Fogonazo de noche donde pega: anillo en el piso y, si el celular da, un poco de luz y chispas de estrella.
func _reventar(donde: Vector3, f: float) -> void:
	Luz.onda(_mundo(), donde + Vector3.UP * 0.06, 0.3 * f, 2.6 * f, 0.45, Color(NOCHE, 0.95))
	if _calidad >= 3:
		return
	Luz.soltar(_mundo(), donde + Vector3.UP * 0.3, {"tex": "destello", "n": int(14 * f), "vida": 0.7, "r": 0.3 * f, "abre": 75.0, "vel": [1.6 * f, 4.8 * f], "freno": 3.0,
			"grav": Vector3(0, -5, 0), "tam": [0.12, 0.34], "curva": "brilla", "color": ESTRELLAS})
	if _calidad < 2:
		Luz.relampago(_mundo(), donde + Vector3.UP * 1.2, NOCHE, 3.4 * f, 6.0 * f, 0.4)

const ESTRELLAS := [[0.0, Color(0.85, 0.80, 1.0, 0.0)], [0.15, Color(1.0, 0.95, 0.75, 1.0)], [0.6, Color(0.75, 0.55, 1.0, 0.9)], [1.0, Color(0.35, 0.20, 0.8, 0.0)]]


## Sus sonidos van calzados con la animación: siempre al mismo tono, y si lo interrumpen se callan.
func _sonar(nombre: String, db := 0.0, tono := 1.0, hasta := 26.0) -> void:
	if nombre == "":
		return
	var cam := get_viewport().get_camera_3d()
	if cam != null and cam.projection != Camera3D.PROJECTION_ORTHOGONAL and cam.global_position.distance_to(m.global_position) > hasta:
		return
	var v := Son.ef(nombre, m.global_position + Vector3.UP * 1.5, db, tono, 0.0)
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


# ------------------------------------------------------------------ apuntar y acomodarse

## Lo que tienen todos: mira al jugador, fija la puntería, se prepara lento y pega rápido.
func _preparar(accion: String) -> void:
	var p: Array = PLAN[accion]
	if _t < float(p[0]):
		_mirar_jugador()
	elif _pasa(float(p[0])):
		_fijar(accion, float(p[4]))
	else:
		m._mirar(_dir)
	if float(p[3]) < 1.0:                                      # si es desde el comienzo, ya lo puso _hacer
		if _pasa(float(p[1])):
			_a_ritmo(float(p[3]))
		if _pasa(float(p[2])):
			_a_ritmo(1.0)


func _fijar(accion: String, lejos: float) -> void:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 3.0
	_dir = d.normalized() if d.length() > 0.1 else _frente()
	_desde = m.global_position
	_corre_ = 0.0
	if lejos > 0.0 and m.puede_mover_estados:
		var falta := d.length() - lejos * E * float(m._escala)
		falta = clampf(falta, -1.0, 3.6) if accion == "picada" else clampf(falta, -1.6, 1.8)
		for k in [1.0, 0.5]:
			if _celda_ok(_desde + _dir * falta * k, _desde):
				_corre_ = falta * k
				break
	_avisar(accion)


## Se desliza hasta donde tiene que estar entre dos momentos de la animación (va por el aire: no patina).
func _acomodar(t0: float, t1: float) -> void:
	if _corre_ == 0.0 or _t0 > t1:
		return
	var p := _desde + _dir * _corre_ * smoothstep(t0, t1, _t)
	m.global_position.x = p.x
	m.global_position.z = p.z
	if _alza <= 0.0:
		m.global_position.y = lerpf(m.global_position.y, _suelo(p), 0.3)


## Dónde va a caer todo, en cuanto deja de apuntar.
func _avisar(accion: String) -> void:
	var fin := m.global_position
	m.global_position += _dir * _corre_                      # las marcas, desde donde va a estar cuando pegue
	match accion:
		"luna":
			_franja(_en(0, 1.4), _en(0, 6.0), 0.75, _tarda(accion, 0.28, 0.62))
		"tres":
			_franja(_en(0, 1.4), _en(0, 5.6), 1.6, _tarda(accion, 0.50, 1.40))      # las otras dos se abren y se vuelven a juntar
		"murcielagos":
			_franja(_en(0, 1.6), _en(0, 5.2), 1.3, _tarda(accion, 0.50, 1.0))
		"mordisco":
			_marcar(_en(0, 2.35), 1.05, _tarda(accion, 0.10, 0.46))
		"paginas":
			_franja(_en(0, 1.4), _en(0, 5.0), 1.1, _tarda(accion, 0.42, 1.2))
		"picada":
			_marcar(_en(0, 1.35), 1.45, _tarda(accion, 0.52, 1.52))
		"eclipse":
			_marcar(_en(0, 2.35), 1.65, _tarda(accion, 2.60, 3.78))
		"rasante":
			_franja(_en(-0.55, 0.9), _en(-0.55, 4.6), 1.35, _tarda(accion, 0.24, 1.0))
		"lanza":
			_marcar(_en(0, 2.75), 1.45, _tarda(accion, 0.34, 1.04))
		"plumas":
			if _calidad < 3:
				for k in 3:
					for i in 5:
						_marcar(_pluma(k, i), 0.42, _tarda(accion, 0.34, PLUMAS_T[k]))
			else:
				_marcar(_en(0, 2.8), 1.5, _tarda(accion, 0.34, 1.6))
		"rayo":
			_franja(_en(0, 1.6), _en(0, 4.8), 1.0, _tarda(accion, 0.62, 2.45))
		"bombazo":
			_marcar(_en(0, 2.75), 1.30, _tarda(accion, 0.46, 1.26))
	m.global_position = fin


func _pluma(tanda: int, i: int) -> Vector3:
	var a := deg_to_rad(float(PLUMAS_A[tanda][i]))
	return _en(sin(a) * float(PLUMAS_R[tanda][i]), cos(a) * float(PLUMAS_R[tanda][i]))


func _estrella(i: int) -> Vector3:
	var a := deg_to_rad(float(ESTRELLA_A[i]))
	return _en(sin(a) * float(ESTRELLA_R[i]), 2.75 + cos(a) * float(ESTRELLA_R[i]) * 0.95)


# ------------------------------------------------------------------ cada ataque

func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_dados.clear()
	_corre_ = 0.0
	if not super(nombre, mezcla):
		return false
	if PLAN.has(nombre) and float(PLAN[nombre][1]) <= 0.0:
		_a_ritmo(float(PLAN[nombre][3]))
	return true


## El de tierra o el del aire que hizo en el juego que lo maneja. Si acá no estaba donde debía (recién llego, o me perdí algo), se pone.
func _visto(accion: String, _puntos: Array) -> void:
	_sin_noticias = 0.0
	if TIERRA.has(accion):
		_anterior = accion
		_espera[accion] = float(TIERRA[accion][2])
		_volando = false
	elif accion in AIRE or accion == "estrellas":
		_anterior = accion
		_bolsa.erase(accion)
		_quedan -= 1
		if not _volando:
			_piso = m.global_position.y - _alza
			_volando = true
			_botar = false
			_saco = 0.0
			_quedan = 1
		_bajando = false
	elif accion == "furia":
		_furioso = true
		m.mult_furia = 1.25
		_vuela_en = minf(_vuela_en, 5.0)
	elif accion == "despega":
		_quedan = 4 if _furioso else 3


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+traga":
		_lo_trago = _nombre == "bombazo"
	elif nombre in ["aterriza", "derribado"] and not _volando:      # acá ya estaba en el piso
		pass
	else:
		if nombre == "derribado":
			_volando = false
		super(nombre, puntos)


## Lo que dura de verdad, contando que se prepara más lento de lo que pega.
func _dura() -> float:
	return _tarda(_nombre, 0.0, minf(_planta, _fin)) if PLAN.has(_nombre) else super()


func _paso(accion: String, delta: float) -> void:
	if PLAN.has(accion) and accion != "eclipse":
		_preparar(accion)
	match accion:
		"furia":
			_encarar()
			if _pasa(1.10):
				_reventar(m.global_position, 1.5)
				_sacudir(0.14, 0.4)
				var j := _jugador()
				if j != null and _plano(j.global_position - m.global_position).length() < 3.2:      # empuja, no daña
					_empujar(0.35, 2.6, m.global_position)
		"luna":
			if _t > 0.54 and _t < 1.16:
				_pegar(_en(0, 1.05 + 5.0 * (_t - 0.54) / 0.62), 0.75, 1.1, "luna")
		"tres":
			for i in 3:
				var u := (_t - (0.86 + 0.30 * i)) / 0.60
				if u > 0.0 and u < 1.0:
					var lado := float([0, 1, -1][i])
					_pegar(_en(lado * (lerpf(0.62, -0.18, u) + 0.8 * sin(PI * u)), lerpf(0.95, 5.6, u)), 0.70, 0.6, "luna%d" % i)
		"murcielagos":
			for i in 5:
				var u := (_t - (MURCI_T + 0.06 * i)) / 1.0
				if u > 0.15 and u < 1.0:
					var s := 1.0 if i % 2 == 1 else -1.0
					var x := lerpf(-0.80 + 0.40 * i, (i - 2) * 0.22, pow(u, 1.35)) + s * (0.62 - 0.10 * i) * sin(PI * u) * cos(2.2 * u)
					if (_pegar(_en(x, lerpf(1.5 - 0.06 * i, 5.2, pow(u, 1.35))), 0.55, 0.4, "murci%d" % i) or m.replica) and _dados.size() >= 3:
						_dados.merge({"murci0": 1, "murci1": 1, "murci2": 1, "murci3": 1, "murci4": 1})      # tres mordiscos y basta
		"mordisco":
			if _pasa(0.46):
				_pegar(_en(0, 2.2), 1.0, 0.6)
			if _pasa(0.72):
				_pegar(_en(0, 2.45), 1.05, 0.7)
		"paginas":
			for k in 7:
				if _pasa(0.70 + 0.15 * k):
					_pegar(_en(0, 1.0), 0.80, 0.19, "", _en(0, 5.0))
		"picada":
			_acomodar(0.56, 1.46)
			var pecho := (esq.global_transform * esq.get_bone_global_pose(_pecho)).origin.y - m.global_position.y
			sube = maxf(0.0, pecho - esq.get_bone_global_rest(_pecho).origin.y * float(m._escala)) if _t < 1.52 else 0.0      # el nombre y la barra saltan con él
			if _pasa(1.52):
				var c := _en(0, 1.35)
				_reventar(c, 1.1)
				_sacudir(0.14, 0.3)
				if _pegar(c, 1.45, 1.35):
					_empujar(0.3, 2.2, c - _dir)
		"eclipse":
			_eclipse(delta)
		"esfuma":
			if _pasa(0.92):
				oculto = true
				_nube(m.global_position + Vector3.UP * 0.8, 10, 1.6 * float(m._escala))
			if _t >= 1.12:
				if m.replica and _aguarda(1.12, delta):
					return                                     # por dónde sale lo dice el que lo maneja
				m.global_position = _salida()
				_antes = m.global_position
				_mirar_jugador()
				modelo.rotation.y = m._angulo
				oculto = false
				_hacer("aparece", 0.0)
		"aparece":
			_encarar()
		"despega":
			_mirar_jugador()
			if _pasa(0.52):
				_volando = true
				_bajando = false
				_botar = false
				_saco = 0.0
				_piso = m.global_position.y
				_respira_aire = 0.5
			if _pasa(0.92):
				_nube(m.global_position + Vector3.UP * 0.2, 10, 1.3 * float(m._escala))
		"rasante":
			_acomodar(0.24, 0.50)
			_rasante()
		"lanza":
			_acomodar(0.34, 0.90)
			if _pasa(1.04):
				var c := _en(0, 2.75)
				_reventar(c, 1.5)
				_sacudir(0.20, 0.4)
				if _pegar(c, 1.45, 1.6):
					_estado_a("frenado", 2.0, 35.0, c)
		"plumas":
			_acomodar(0.34, 0.70)
			for k in 3:
				if _pasa(PLUMAS_T[k]):
					for i in 5:
						if _pegar(_pluma(k, i), 0.62, 0.8):      # una por tanda
							break
		"rayo":
			_acomodar(0.62, 1.10)
			_rayo()
		"bombazo":
			_acomodar(0.46, 1.10)
			_bombazo()
		"estrellas":
			_acomodar(1.05, 1.60)
			_estrellas()
		"aterriza":
			_mirar_jugador()
			if _pasa(0.44):
				_bajando = true
			if _pasa(1.04):
				_nube(m.global_position + Vector3.UP * 0.15, 6, 1.0 * float(m._escala))
		"derribado":
			if _pasa(0.58):
				_nube(m.global_position + Vector3.UP * 0.2, 12, 1.5 * float(m._escala))
				_sacudir(0.12, 0.25)


## Persigue despacio con el círculo mientras se apagan las velas; con la cuarta lo deja fijo y queda poco más de un segundo para salir.
func _eclipse(delta: float) -> void:
	var j := _jugador()
	if _t < 2.60:
		if j != null:
			var d := _plano(j.global_position - m.global_position)
			m._angulo = rotate_toward(float(m._angulo), atan2(d.x, d.z), 0.95 * delta)
			modelo.rotation.y = lerp_angle(modelo.rotation.y, m._angulo, 0.3)
			var p := m.global_position + _frente() * clampf(d.length() - 2.35 * E * float(m._escala), -1.0, 1.0) * 0.9 * delta
			if _t > 0.8 and m.puede_mover_estados and _celda_ok(p, m.global_position):
				m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.2), p.z)
	elif _pasa(2.60):
		_dir = _frente()
		_avisar("eclipse")
	if _pasa(3.78):
		var c := _en(0, 2.35)
		_reventar(c, 2.0)
		_sacudir(0.28, 0.6)
		if _calidad < 3:
			Luz.destello(_mundo(), c + Vector3.UP * 1.6, 7.0, 0.3, Color(LUNA, 0.8), "suave")
		if _pegar(c, 1.65, 2.4):
			_estado_a("derribado", 0.8, 0.0, c)


## Pega con lo que va: mientras pasa bajo, al que tenga al alcance de las alas. Va por la izquierda y vuelve por la derecha.
func _rasante() -> void:
	if _pasa(1.30):
		_dados.clear()
		_franja(_en(0.55, 4.6), _en(0.55, 0.9), 1.35, 0.95)
	var p := (esq.global_transform * esq.get_bone_global_pose(_pecho)).origin
	var puesto: Vector3 = m.global_position - _sale              # el monstruo de verdad va con su cuerpo: se le puede pegar cuando pasa
	_sale = _plano(p - puesto) * smoothstep(0.50, 0.75, _t) * (1.0 - smoothstep(2.95, 3.35, _t))
	m.global_position = puesto + _sale
	m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)
	var vuelta := _t > 1.62
	if (_t > 0.74 and _t < 1.34) or (_t > 1.98 and _t < 2.56):
		p.y = _suelo(p)
		if _pegar(p, 1.20, 0.8 if vuelta else 1.0, "vuelta" if vuelta else "ida"):
			_empujar(0.22, 1.4, p)
			_sacudir(0.10, 0.2)


func _rayo() -> void:
	if _pasa(RAYO_0):
		_sacudir(0.08, 1.2)
	if _t >= RAYO_0 and _t <= RAYO_1:
		var u := smoothstep(0.0, 1.0, (_t - RAYO_0) / (RAYO_1 - RAYO_0))
		var p := _en(0.42 * sin(TAU * 1.5 * u) * (1.0 - 0.4 * u), lerpf(1.75, 4.70, u))
		if _pegar(p, 0.80, 1.4, "rayo"):
			_empujar(0.25, 1.8, m.global_position)
		if _calidad < 2 and int(_t / 0.12) != int(_t0 / 0.12):
			Luz.relampago(_mundo(), p + Vector3.UP * 0.8, LUNA, 2.4, 4.0, 0.16)


## El grimorio cae encima y, si lo agarra, se lo traga: lo mastica dos veces y lo escupe.
func _bombazo() -> void:
	var c := _en(0, 2.75)
	if _pasa(float(MUERDE[0])):
		_reventar(c, 1.4)
		_sacudir(0.22, 0.45)
		if _pegar(c, 1.30, 1.0):
			_tragar()
	if _lo_trago and _tragado == null and _t >= float(MUERDE[0]) and _t < ESCUPE:
		_esconder(_jugador())
	for k in [1, 2]:
		if _pasa(float(MUERDE[k])) and _tragado != null:
			_pegar(_tragado.global_position, 3.0, 0.25)
			_sacudir(0.08, 0.15)
	if _pasa(ESCUPE) and _tragado != null:
		_escupir()
		_nube(c + Vector3.UP * 0.9, 8, 1.2)
		_empujar(0.35, 2.6, c - _dir * 1.5)


func _tragar() -> void:
	var j := _jugador()
	if j == null:
		return
	_estado_a("aturdido", _tarda("bombazo", float(MUERDE[0]), ESCUPE), 0.0, m.global_position)
	var e := Estados.si_hay(j)
	var cuerpo := j.get("modelo") as Node3D
	if cuerpo == null or cuerpo == j or e == null or not e.tiene("aturdido"):      # es inmune: le pega, pero no se lo traga
		return
	_esconder(j)
	m.avisar_acto("+traga")


## Mientras está adentro del grimorio no se lo ve (en primera persona ya no se veía).
func _esconder(j: Node3D) -> void:
	_lo_trago = false
	var cuerpo := _cuerpo_de(j)
	if cuerpo != null:
		_tragado = j
		cuerpo.visible = false


## El modelo de un jugador: el de este juego o uno de la red.
func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and j.get(p) is Node3D:
			return j.get(p)
	return null


## Devuelve al jugador a la vista, pase lo que pase (lo escupió, lo derrotaron, se fue).
func _escupir() -> void:
	var j := _tragado
	_tragado = null
	_lo_trago = false
	if j == null or not is_instance_valid(j):
		return
	var cuerpo := _cuerpo_de(j)
	var cam = j.get("camara")
	if cuerpo != null and is_instance_valid(cuerpo):
		cuerpo.visible = not (cam != null and is_instance_valid(cam) and cam.get("primera_persona") == true) \
				and not (j.has_method("oculto") and j.get("_enemigo") == true and j.oculto())      # uno de la red que se volvió invisible


func _estrellas() -> void:
	for i in 7:
		var g := float(ESTRELLA_T[i])
		if _pasa(1.10 + 0.15 * i if i < 6 else 3.70):
			var salen := g - (1.10 + 0.15 * i if i < 6 else 3.70)
			_marcar(_estrella(i), 0.72 if i < 6 else 1.50, salen)
		if _pasa(g):
			var c := _estrella(i)
			_reventar(c, 0.8 if i < 6 else 2.0)
			_sacudir(0.07 if i < 6 else 0.30, 0.15 if i < 6 else 0.6)
			if _pegar(c, 0.78 if i < 6 else 1.50, 0.6 if i < 6 else 2.0) and i == 6:
				_estado_a("derribado", 0.7, 0.0, c)


## Por dónde sale cuando se esfuma: lejos, para volver a tirar magia; si no hay lugar, donde estaba.
func _salida() -> Vector3:
	var j := _jugador()
	if m.replica:                                              # no llegó el aviso: donde diga la red
		return Vector3(m.destino_red.x, _suelo(m.destino_red), m.destino_red.z)
	if j == null:
		return m.global_position
	var d := _plano(m.global_position - j.global_position)
	var frente := atan2(d.x, d.z)
	for k in 16:
		var a := frente + PI + randf_range(-0.6, 0.6) * (1.0 + k * 0.3)
		var p := j.global_position + Vector3(sin(a), 0, cos(a)) * randf_range(3.8, 5.2)
		p.y = _suelo(p)
		if _celda_ok(p, m.global_position) and (k > 8 or absf(p.y - j.global_position.y) < 1.2):
			return p
	return m.global_position


# ------------------------------------------------------------------ en el aire

## Parado sobre su pluma, entre un ataque y otro: se queda a una distancia cómoda y elige el próximo.
func _flotar(delta: float) -> void:
	_tocar("Flotar", 0.18)
	if m.replica:                                              # qué hace y adónde va lo dice el que lo maneja
		m.recuerda(3.0)
		_mirar_jugador()
		_sin_noticias += delta
		if _sin_noticias > 14.0:                               # el que lo manejaba se fue sin avisar
			_hacer("aterriza", 0.15)
		return
	var j := _jugador()
	var lejos := INF if j == null else _plano(j.global_position - m.global_position).length()
	if j == null or lejos > 11.0 or m._estado != "caza" or _plano(m.global_position - m.origen).length() > float(m.LARGO_CORREA) - 0.5 \
			or absf(j.global_position.y - _piso) > 5.0:
		_hacer("aterriza", 0.15)
		return
	if _botar:
		_caerse()
		return
	_mirar_jugador()
	var falta := lejos - PUESTO * float(m._escala)
	if absf(falta) > 0.35 and m.puede_mover_estados:
		var p := m.global_position + _plano(j.global_position - m.global_position).normalized() * signf(falta) * minf(absf(falta), 3.6 * float(m.mult_estados) * delta)
		if _aire_ok(p):
			m.global_position.x = p.x
			m.global_position.z = p.z
			_no_avanza = 0.0
		elif lejos >= 5.4:
			_no_avanza += delta
			if _no_avanza > 2.0:                               # del otro lado del agua: lo deja ir
				_no_avanza = 0.0
				_no_llega = 6.0
				_hacer("aterriza", 0.15)
				return
	_respira_aire -= delta
	if _respira_aire > 0.0 or not m.puede_atacar_estados:
		return
	if _quedan <= 0:
		_hacer("aterriza", 0.15)
	elif lejos < 5.4 and lejos > 1.0:
		_quedan -= 1
		_hacer("estrellas" if _furioso and _quedan == 2 else _del_aire(), 0.15)      # la segunda: después puede que ya lo hayan botado


func _del_aire() -> String:
	if _bolsa.is_empty():
		_bolsa = AIRE.duplicate()
		_bolsa.shuffle()
	for k in _bolsa.size():
		var cual: String = _bolsa[k]
		if cual == _anterior:                                   # que no salga dos veces seguidas el mismo
			continue
		if cual == "rasante" and not (_celda_ok(m.global_position + _frente() * 2.6, m.global_position) and _celda_ok(m.global_position + _frente() * 5.2, m.global_position)):
			continue                                            # hay un muro o agua por donde pasaría
		_bolsa.remove_at(k)
		_anterior = cual
		return cual
	_bolsa.clear()
	_anterior = "plumas" if _anterior != "plumas" else "rayo"
	return _anterior


## Lo botaron de su pluma: cae, la pluma le cae encima y queda un rato sentado. En una copia (acá lo aturdieron), desde ahora lo maneja este juego.
func _caerse() -> void:
	_botar = false
	_volando = false
	_hacer("derribado", 0.10)
	if m.replica:
		m.avisar_acto("derribado", _dura(), [], true)


## Sube y baja al monstruo de verdad (y a su modelo lo mismo, al revés).
func _elevar(delta: float) -> void:
	var quiere := 0.0
	if _volando and not _bajando and not (_nombre == "despega" and _t < 0.9):
		var j: Node3D = m.victima()
		quiere = clampf((j.global_position.y if j != null and is_instance_valid(j) else _piso) + 1.65 - _piso, 0.2, 1.6)
	if _alza <= 0.0 and quiere <= 0.0:
		return
	_piso = lerpf(_piso, _suelo(m.global_position), 1.0 - exp(-7.0 * delta))
	_alza = move_toward(_alza, quiere, 3.6 * delta)
	m.global_position.y = _piso + _alza
	m._pivote.position.y = -_alza


# ------------------------------------------------------------------ lo que cambia de las demás criaturas

func _vivir(delta: float) -> void:
	_pausa = maxf(0.0, _pausa - delta)
	_no_llega = maxf(0.0, _no_llega - delta)
	for k in _espera:
		_espera[k] = maxf(0.0, float(_espera[k]) - delta)
	if m._estado == "caza":
		if not _volando:
			_vuela_en -= delta
	elif m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_furioso = false                                       # volvió a su lugar: el próximo encuentro empieza de nuevo
		m.mult_furia = 1.0
		_vuela_en = 6.0
	_elevar(delta)
	if _sale != Vector3.ZERO and _nombre != "rasante":         # se lo cortaron en pleno rasante: se queda donde estaba su cuerpo
		_sale = _sale.move_toward(Vector3.ZERO, 5.5 * delta / _junta_en)
		m._pivote.position = Vector3(-_sale.x, m._pivote.position.y, -_sale.z)


func _pensar(delta: float) -> void:
	if m._estado != "ko" and (_volando or _nombre == "derribado"):
		var e := Estados.si_hay(m)
		var estatua: bool = e != null and (e.tiene("congelado") or e.tiene("petrificado"))
		if not estatua and not _estatua and not m.puede_atacar_estados:      # lo aturdieron arriba: se cae, y sigue cayendo aunque esté aturdido
			_vida = float(m.vida)
			if _nombre != "derribado":
				_caerse()
			_t0 = _t
			_t += delta * _ritmo
			_paso("derribado", delta)
			if _t >= _fin:
				_soltar()
			return
	super(delta)
	if m._estado != "ko" and not _estatua and not m.puede_atacar_estados and _efectos != null and _clip == "Aturdido":
		_efectos.visible = true                                # sus estrellitas son las suyas


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	_callar()
	_escupir()
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)


func _soltar() -> void:
	var era := _nombre
	if _t < _fin - 0.15:
		_callar()
	super()
	_escupir()
	if era == "despega":
		_respira_aire = 0.35
	elif era in AIRE or era == "estrellas":
		_respira_aire = randf_range(0.30, 0.75)
	elif era in ["aterriza", "derribado"]:
		_volando = false
		_bajando = false
		_vuela_en = randf_range(7.0, 10.0) if _furioso else randf_range(10.0, 14.0)
		_pausa = 1.6
	elif TIERRA.has(era) or era in ["furia", "aparece"]:
		_pausa = randf_range(0.9, 1.7) if _furioso else randf_range(1.5, 2.6)
	if era != "":
		m._enfriamiento = maxf(float(m._enfriamiento), 0.6)


func _andar(delta: float) -> void:
	if _volando:
		_flotar(delta)
		return
	if _v > 0.3 and m._estado == "vuelta":                     # a su casa vuelve volando bajito, con la pluma en las patas
		_tocar("Volar", 0.20, clampf(_v / 2.60, 0.7, 1.7))
		return
	if _v <= 0.3 and _en_pelea():
		_corre = false
		_tocar("Guardia", 0.18)
		return
	super(delta)


## Le pegaron. Arriba se tambalea en su pluma; si ya le sacaron bastante en este vuelo, se cae apenas puede.
func _doler(cuanto: float, primera: bool) -> void:
	if not _volando:
		super(cuanto, primera)
		return
	_saco += cuanto
	if _saco > float(m.vida_max) * AGUANTA and not _botar:
		_botar = true
		if not m.replica and _nombre in ["lanza", "plumas", "rayo", "bombazo"] and _tragado == null:      # el rasante y las estrellas los termina, y recién ahí se cae
			_caerse()
			return
	if _que == NADA and _reloj - _dolio > 1.4 and _respira_aire > 0.25:
		_una_vez("Impacto_aire", DOLOR, 0.06, 1.25, 99.0, "buho_se_queja")
		_dolio = _reloj
	else:
		_sacudon = 0.8


func _cambio(venia: String, ahora: String) -> void:
	if ahora == "caza" and venia == "paseo":
		_vuela_en = minf(_vuela_en, 6.0)
		_pausa = 1.2
		if _volando:                                           # peleaba con otro y ahora le pegué yo
			return
	super(venia, ahora)


## Se le apagan las velas una por una y se va de espaldas. Si lo derrotan en el aire, primero se cae de su pluma y ahí mismo se va de espaldas.
func _morir(delta: float) -> void:
	if _muerto >= 0.0:
		super(delta)
		return
	if not _cayo_muerto and not _volando and _alza <= 0.05 and sube < 0.5:      # (sube: en pleno salto de la picada)
		_ultima(0.05, 0.0)
		return
	if not _cayo_muerto:
		_soltar()
		_cayo_muerto = true
		_volando = false
		m._t_ko = 99.0
		_una_vez("Derribado", MUERTE, 0.08, 1.15, 0.0, "buho_derribado")
		return
	_t0 = _t
	_t += delta * _ritmo
	_paso("derribado", delta)
	if _t >= 1.0:
		_ultima(0.30, 2.25)


## Empieza la animación de la muerte desde el segundo `desde` (el final es el mismo).
func _ultima(mezcla: float, desde: float) -> void:
	_soltar()
	_estatua = false
	m._mat.set_shader_parameter("piedra", 0.0)
	_muerto = desde / r_muerte
	m._t_ko = cuanto_cae - _muerto + 0.5
	_una_vez("Muerte", MUERTE, mezcla, r_muerte, 0.0, "buho_muere")
	if desde > 0.0:
		anim.seek(desde)
		if _voz != null and is_instance_valid(_voz):
			_voz.seek(_muerto)
	_mirar_camara()
