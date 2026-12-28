extends "res://juego3d/combate/criatura_elite.gd"
## Águila valkiria, minijefe de los Picos del Aullido ("kit": "aguila_cumbres" en monstruos.json; reemplaza al Águila de las Cumbres de cajas, con su id).
## Brunilda, la última valkiria: lleva trescientos años buscando a alguien digno, cada pelea es un examen y reprueba a todos. En la hombrera vive Chisme,
## una ardilla que le va con cuentos. Lo común a los grandes está en criatura_elite.gd; lo suyo:
##   golpe normal   estocada, barrido o escudazo. Mismo daño y mismo ritmo que el águila de antes
##   físicos        tres estocadas · media luna · el trineo (va y vuelve parada en su escudo) · la picada · ¿Digno? · golpe de alas · látigo de
##                  trenzas · la lanza que vuelve
##   mágicos        rayo en la lanza · runas de trueno · el telar · muro de escudos · ojo de águila · huevo de trueno · lluvia de lanzas · la cabalgata
##   furia          a media vida alguien dice «gallina»: tres anillos de trueno cada vez más grandes. Después se tapa el pico: ahí hay que pegarle
## Todo lo que pega se avisa en el piso con tiempo de salir caminando, y los que cubren mucho dejan dónde pararse: adentro de un cuadro del telar, entre dos
## escudos, donde ya cayó la runa o la lanza, en otro carril. La única que sujeta es «¿Digno?»: un aturdido de 1 segundo, y lo suelta sola.
## Los segundos y los lugares son los de herramientas/valkiria_ataques.py (corridos con RITMO, de valkiria_juego.py); los sonidos, de
## valkiria_sonido.py --juego.

const D := 1.75                                                # a cuánto delante caen sus ataques en la animación
const ENGANCHA := 1.0                                          # «¿Digno?»: lo levanta, lo mira un segundo y lo tira
const TIRA := 2.0
const CUELGA_T := [1.0, 1.10, 1.23, 1.82, 1.93, 2.0]
const CUELGA_Y := [0.0, 0.62, 0.80, 0.80, 0.68, 0.92]
const TRINEO_T := [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.78, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.86]
const TRINEO_Z := [0.52, 0.56, 0.75, 1.14, 1.75, 2.63, 3.12, 3.32, 3.35, 3.35, 3.29, 3.05, 2.55, 1.75, 1.05, 0.67, 0.53, 0.52]
const LANZA_T := [0.9, 1.0, 1.1, 1.2, 1.3, 1.42, 1.78, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4]
const LANZA_Z := [0.42, 1.63, 2.66, 3.48, 4.07, 4.40, 4.40, 3.97, 3.43, 2.79, 2.07, 1.29, 0.46]
const RUNAS := [[1.6, -0.62, D - 0.42], [2.1, 0.62, D - 0.42], [2.6, 0.0, D + 0.62]]      # [cuándo cae el rayo, dónde]
const TELAR := [[1.8, [-1.10, -0.02, 1.06]], [2.7, [-0.56, 0.52]]]      # [cuándo se levantan los hilos, por dónde pasan (a lo largo y a lo ancho)]
const LANZAS := [[1.5, -0.62, D + 0.35], [1.7, 0.66, D - 0.15], [1.9, -0.15, D - 0.72], [2.1, 0.30, D + 0.85], [2.3, -0.95, D - 0.35], [2.5, 0.95, D + 0.55]]
const CARRILES := [[2.6, -0.98], [3.1, 0.98], [3.6, 0.0]]      # la cabalgata: [cuándo pasan las águilas por D, por qué carril]
const ANILLOS := [[1.8, 1.15], [2.5, 1.75], [3.2, 2.35]]       # la rabieta
const SOLTAR_FOCO := 2.10                                      # «Ojo de águila»: hasta acá la mira lo sigue

const CON_CUERPO := ["trineo", "picada", "trenzas"]            # se va con el cuerpo: el monstruo de verdad lo acompaña, para que le peguen donde se la ve
const LEJOS := ["runas", "telar", "ojo", "huevo", "lluvia"]    # lo que cae se corre hasta donde está el jugador
const LEJOS_MAS := 1.75                                        # hasta cuánto (en medidas del modelo)
const ENTEROS := ["FxHilo", "FxLanza", "FxOjo", "FxHaz"]       # huesos que se corren enteros; los demás, según qué tan lejos de ella están
const DE_LA_LANZA := ["Lanza"]                                 # en la lluvia la última es la suya: va y vuelve de donde está el jugador
const DESLIZA := {"picada": 4.2, "tres": 1.2, "digno": 1.3}    # cuánto se puede acercar (bloques) mientras se prepara

var cae_sola := true                                           # estados.gd no la tumba de lado ni le pone estrellitas: ve sus propias gallinas

var _mas := 0.0                                                # cuánto más lejos que en la animación cae lo suyo
var _foco := Vector3.ZERO                                      # dónde está la mira de «Ojo de águila»
var _sale := Vector3.ZERO                                      # cuánto se alejó su cuerpo de su lugar
var _sigue := 0.0                                              # se lo cortaron lejos: cuánto acompaña todavía a su cuerpo, hasta que la mezcla termina
var _cadera := -1
var _reposo_cadera := Vector3.ZERO
var _fx := []                                                  # huesos de los efectos: [hueso, se corre entero, nombre]
var _huesos_lanza := []
var _puse := {}                                                # hueso -> [dónde lo dejó la animación, dónde lo puse]
var _colgado: Node3D = null                                    # el jugador que tiene en la lanza
var _lo_colgo := false                                         # en las copias: avisaron que lo enganchó
var _movidos := {}                                             # cuerpo de jugador -> [segundos que lleva en el aire, los que dura, cuánto sube, desde dónde]


func _init() -> void:
	medida = 1.60
	v_camina = 0.69
	v_corre = 2.85
	desde_corre = 1.05
	clip_acecha = "Acecha"
	v_acecha = 0.45
	v_paseo = 0.70
	dura_aviso = 0.95
	contacto_voz = 0.5225
	boca = 1.95
	brillo = Color(0.55, 0.92, 1.0)
	gestos = {
		"Lustra": [2.2, "valkiria_lustra"], "Cuento": [2.2, "valkiria_cuento"], "Lista": [2.0, "valkiria_lista"], "Canto": [2.0, "valkiria_canto"],
		"Siesta": [1.2, "valkiria_siesta"],
	}
	golpes = {"Estocada": [0.44, 3.0, "valkiria_estocada"], "Barrido": [0.46, 2.4, "valkiria_barrido"], "Escudazo": [0.45, 2.0, "valkiria_escudazo"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.15, 2.4, "valkiria_te_vio"], "aparece": ["Aparecer", 1.0, 2.4, "valkiria_aparece"], "gana": ["Celebra", 1.0, 6.2, "valkiria_celebra"],
		"burla": ["Burla", 1.0, 3.5, "valkiria_burla"], "furia": ["Rabieta", 1.0, 5.3, "valkiria_rabieta"],
		"tres": ["Tres_estocadas", 1.0, 2.35, "valkiria_tres"], "media_luna": ["Media_luna", 1.0, 2.35, "valkiria_media_luna"],
		"trineo": ["Trineo", 1.0, 3.5, "valkiria_trineo"], "picada": ["Picada", 1.0, 3.45, "valkiria_picada"], "digno": ["Digno", 1.0, 3.2, "valkiria_digno"],
		"alas": ["Golpe_de_alas", 1.0, 2.2, "valkiria_alas"], "trenzas": ["Latigo_de_trenzas", 1.0, 2.45, "valkiria_trenzas"],
		"lanza": ["Lanza_que_vuelve", 1.0, 3.0, "valkiria_lanza"], "rayo": ["Rayo_en_la_lanza", 1.0, 2.9, "valkiria_rayo"],
		"runas": ["Runas_de_trueno", 1.0, 3.15, "valkiria_runas"], "telar": ["El_telar", 1.0, 3.4, "valkiria_telar"],
		"escudos": ["Muro_de_escudos", 1.0, 2.75, "valkiria_escudos"], "ojo": ["Ojo_de_aguila", 1.0, 3.45, "valkiria_ojo"],
		"huevo": ["Huevo_de_trueno", 1.0, 3.75, "valkiria_huevo"], "lluvia": ["Lluvia_de_lanzas", 1.0, 3.75, "valkiria_lluvia"],
		"cabalgata": ["La_cabalgata", 1.0, 6.1, "valkiria_cabalgata"],
	}
	# deja de apuntar, va más lento desde y hasta, a qué velocidad, a cuánto delante cae (0 = no se acomoda ella)
	plan = {
		"tres": [0.14, 0.0, 0.48, 0.60, 1.60], "media_luna": [0.16, 0.0, 0.60, 0.62, 1.45], "trineo": [0.55, 0.55, 0.92, 0.65, 0.0],
		"picada": [1.14, 1.14, 1.62, 0.70, D], "digno": [0.24, 0.24, 0.80, 0.72, 1.65], "alas": [0.20, 0.0, 0.62, 0.62, 1.40],
		"trenzas": [0.16, 0.0, 0.50, 0.58, 1.45], "lanza": [0.38, 0.38, 0.74, 0.58, 0.0], "rayo": [1.14, 1.14, 1.60, 0.70, 0.0],
		"runas": [0.62, 0.0, 0.0, 1.0, 0.0], "telar": [0.62, 0.0, 0.0, 1.0, 0.0], "escudos": [0.60, 0.0, 0.0, 1.0, 0.0],
		"ojo": [SOLTAR_FOCO, SOLTAR_FOCO, 2.50, 0.58, 0.0], "huevo": [2.0, 0.0, 0.0, 1.0, 0.0], "lluvia": [0.62, 0.0, 0.0, 1.0, 0.0],
		"cabalgata": [1.62, 0.0, 0.0, 1.0, 0.0],
	}
	# distancia mínima, máxima (bloques), segundos para repetirlo, qué tan seguido, con qué parte de la vida
	ataques = {
		"tres": [0.0, 3.4, 24.0, 2.2, 1.0], "media_luna": [0.0, 2.9, 24.0, 2.0, 1.0], "trineo": [0.9, 4.8, 30.0, 2.2, 1.0], "picada": [1.4, 7.5, 28.0, 2.4, 1.0],
		"digno": [0.0, 3.2, 32.0, 1.5, 1.0], "alas": [0.0, 3.0, 26.0, 1.9, 1.0], "trenzas": [0.0, 3.0, 24.0, 2.0, 1.0], "lanza": [1.0, 6.0, 26.0, 2.2, 1.0],
		"rayo": [0.8, 4.8, 28.0, 2.2, 1.0], "runas": [1.0, 5.2, 28.0, 2.2, 1.0], "telar": [0.9, 5.0, 32.0, 1.9, 0.9], "escudos": [0.0, 4.4, 28.0, 2.0, 1.0],
		"ojo": [1.0, 7.0, 32.0, 2.0, 0.9], "huevo": [1.1, 5.2, 34.0, 1.8, 1.0], "lluvia": [1.0, 5.0, 34.0, 2.0, 0.8], "cabalgata": [0.8, 6.4, 45.0, 2.6, 0.5],
	}
	furia = "furia"
	tras_furia = "cabalgata"
	con_velos = ["Ojo_de_aguila", "Muerte"]                    # el haz de la mira y el puente
	respiro = [2.1, 3.3]
	sin_efectos = ["Idle", "Guardia", "Acecha", "Volar"]
	voz = {"herido": ["valkiria_herido_1", "valkiria_herido_2", "valkiria_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "valkiria_paso"
	suena_muere = "valkiria_muere"
	cuanto_cae = 6.3                                           # hasta que se abre el puente y se va por él
	rebote = 0.60
	humo = [[0.0, Color(0.72, 0.95, 1.0, 0.0)], [0.15, Color(0.75, 0.93, 1.0, 0.75)], [1.0, Color(0.86, 0.80, 1.0, 0.0)]]


func preparar(monstruo: Node3D, k: String) -> void:
	super(monstruo, k)
	for a in ataques:                                          # que no empiece siempre con los mismos
		_espera[a] = randf_range(0.0, 3.0)


func _montar() -> void:
	super()
	if anim == null or esq == null:
		return
	_puse.clear()
	_fx.clear()
	_huesos_lanza.clear()
	for i in esq.get_bone_count():
		var n := esq.get_bone_name(i)
		if n.begins_with("Fx"):
			var entero := false
			for k in ENTEROS:
				entero = entero or n.begins_with(k)
			_fx.append([i, entero, n])
		elif n in DE_LA_LANZA:
			_huesos_lanza.append(i)
	_cadera = esq.find_bone("Cadera")
	_reposo_cadera = esq.get_bone_global_rest(_cadera).origin if _cadera >= 0 else Vector3.ZERO


func _exit_tree() -> void:
	super()
	_devolver_todos()


# ------------------------------------------------------------------ qué ataque conviene

## El trineo y la picada la llevan lejos: solo si hay por dónde.
func _alcanza(k: String, dist: float, vida: float) -> bool:
	if not super(k, dist, vida):
		return false
	var j := _jugador()
	if j == null:
		return false
	if k == "digno":
		var e := Estados.si_hay(j)
		return e == null or not e.tiene("aturdido")
	if k == "trineo":
		var va := _plano(j.global_position - m.global_position).normalized()
		for z in [1.6, 2.6, 3.45]:
			if not _celda_ok(m.global_position + va * _mide(z), m.global_position):
				return false
	return true


func acto_red(nombre: String, puntos: Array) -> void:
	if nombre == "+cuelga":
		_lo_colgo = _nombre == "digno"
	else:
		super(nombre, puntos)


# ------------------------------------------------------------------ apuntar

## De medidas del modelo al piso del mundo, contando lo que se corrió lo que cae.
func _alla(x: float, z: float) -> Vector3:
	return _en(x, z + _mas)


func _fijar(accion: String, lejos: float, mas := 1.8) -> void:
	_mas = 0.0
	if accion in LEJOS and accion != "ojo":
		var j := _jugador()
		if j != null:
			_mas = clampf(_plano(j.global_position - m.global_position).length() / _mide(1.0) - D, -1.05, LEJOS_MAS)
	super(accion, lejos, float(DESLIZA.get(accion, mas)))


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_mas = 0.0
	_lo_colgo = false
	return super(nombre, mezcla)


# ------------------------------------------------------------------ dónde va a caer

func _avisar(accion: String) -> void:
	var t0 := float(plan[accion][0])
	match accion:
		"tres":
			_franja(_en(0, 0.45), _en(0, 2.65), 0.48, _tarda(accion, t0, 0.70))
		"media_luna":
			_abanico(2.05, 1.45, _tarda(accion, t0, 0.90))
		"trineo":
			_franja(_en(0, 0.40), _en(0, 3.75), 0.62, _tarda(accion, t0, 1.35))
		"picada":
			_marcar(_en(0, D), 1.0, _tarda(accion, t0, 2.0))
		"digno":
			_marcar(_en(0, 1.65), 0.72, _tarda(accion, t0, ENGANCHA))
		"alas":
			_abanico(2.15, 1.05, _tarda(accion, t0, 0.90))
		"trenzas":
			_marcar(_en(0, 0.86), 1.22, _tarda(accion, t0, 0.90))
		"lanza":
			_franja(_en(0, 0.40), _en(0, 4.60), 0.44, _tarda(accion, t0, 1.02))
		"rayo":
			_franja(_en(0, 0.45), _en(0, 3.60), 0.46, _tarda(accion, t0, 1.90))
		"runas":
			for r in RUNAS:
				_marcar(_alla(float(r[1]), float(r[2])), 0.80, float(r[0]) - t0)
		"telar":
			_trama(0, float(TELAR[0][0]) - t0)
		"escudos":
			for i in 8:
				var a := TAU * i / 8.0
				_franja(_en(sin(a) * 0.55, cos(a) * 0.55), _en(sin(a) * 3.25, cos(a) * 3.25), 0.27, 1.75 - t0)
		"ojo":
			if _foco == Vector3.ZERO:
				_foco = _en_foco()
			_marcar(_foco, 0.74, _tarda(accion, t0, 2.70))
		"huevo":
			_marcar(_alla(0, D), 0.95, 3.10 - t0)
		"lluvia":
			for l in LANZAS:
				_marcar(_alla(float(l[1]), float(l[2])), 0.42, float(l[0]) - t0)
		"cabalgata":
			_carril(0, 0.96)


func _trama(cual: int, segundos: float) -> void:
	for x in TELAR[cual][1]:
		_franja(_alla(float(x), D - 1.55), _alla(float(x), D + 1.55), 0.20, segundos)
		_franja(_alla(-1.55, D + float(x)), _alla(1.55, D + float(x)), 0.20, segundos)


func _carril(cual: int, segundos: float) -> void:
	var x := float(CARRILES[cual][1])
	_franja(_en(x, 0.10), _en(x, 4.6), 0.46, segundos)


## «Ojo de águila»: la mira va detrás del jugador, apenas más lenta que él.
func _en_foco() -> Vector3:
	var j := _jugador()
	if j == null:
		return _foco if _foco != Vector3.ZERO else _en(0, D)
	return Vector3(j.global_position.x, _suelo(j.global_position), j.global_position.z)


# ------------------------------------------------------------------ cada ataque

func _golpes(accion: String, delta: float) -> void:
	match accion:
		"sorpresa":
			if _pasa(0.62):
				_decir("¿Eres digno?", 0.9, false, 1.15)
			if _pasa(1.60):
				_sacudir(0.12, 0.3)
		"aparece":
			sube = 3.4 * medida * pow(1.0 - clampf(_t / 0.90, 0.0, 1.0), 1.5)
			if _pasa(1.36):
				_sacudir(0.14, 0.3)
		"burla":
			if _pasa(0.78):
				_decir("¡NO DIGNO!", 0.8)
		"gana":
			if _pasa(4.95):
				_decir("Nadie vio nada", 1.2, false, 1.05)
		"furia":
			_rabieta()
		"tres":
			_acomodar(0.14, 0.62)
			for i in 2:
				if _pasa([0.70, 1.0][i]):
					_pegar(_en(0, 0.95), 0.42, 0.40, "", _en(0, 2.30))
			if _pasa(1.60):
				_reventar(_en(0, 1.9), 0.8)
				_sacudir(0.12, 0.2)
				if _pegar(_en(0, 0.95), 0.44, 0.85, "", _en(0, 2.60)):
					_empujar(0.25, 1.6, m.global_position)
		"media_luna":
			_acomodar(0.16, 0.70)
			if _pasa(0.90):
				_pegar_abanico(2.0, 1.42, 0.65)
				_abanico(2.05, 1.45, 0.70)
			if _pasa(1.60):
				_sacudir(0.10, 0.2)
				if _pegar_abanico(2.0, 1.42, 0.85):
					_empujar(0.25, 1.8, m.global_position)
		"trineo":
			_trineo()
		"picada":
			_acomodar(1.14, 1.95)
			if _pasa(2.0):
				var c := _en(0, D)
				_reventar(c, 1.6)
				_sacudir(0.26, 0.5)
				if _pegar(c, 0.95, 1.80):
					_empujar(0.30, 1.6, c - _dir * 0.5)
		"digno":
			_digno()
		"alas":
			_acomodar(0.20, 0.72)
			if _pasa(0.90):
				_pegar_abanico(2.10, 1.02, 0.50)
				_abanico(2.15, 1.05, 0.60)
			if _pasa(1.50):
				_sacudir(0.12, 0.25)
				if _pegar_abanico(2.10, 1.02, 0.85):
					_empujar(0.45, 3.2, m.global_position)
		"trenzas":
			_acomodar(0.16, 0.60)
			for i in 3:
				if _pasa([0.90, 1.20, 1.50][i]) and _pegar(_centro(0.86), 1.15, [0.40, 0.40, 0.60][i]) and i == 2:
					_empujar(0.28, 1.9, _centro(0.86) - _dir * 0.6)
		"lanza":
			_lanza()
		"rayo":
			if _pasa(1.10):
				_reventar(m.global_position, 0.7)
			if _pasa(1.90):
				_reventar(_en(0, 3.0), 1.0)
				_sacudir(0.18, 0.35)
				if _pegar(_en(0, 0.80), 0.42, 1.75, "", _en(0, 3.50)):
					_empujar(0.25, 1.3, m.global_position)
		"runas":
			for i in 3:
				var r: Array = RUNAS[i]
				if _pasa(float(r[0])):
					var c := _alla(float(r[1]), float(r[2]))
					_reventar(c, 0.8)
					_sacudir(0.08, 0.18)
					_pegar(c, 0.78, 0.55)
		"telar":
			_telar()
		"escudos":
			if _pasa(1.70):
				_sacudir(0.08, 0.2)
			if _t > 1.70 and _t < 2.32:                        # salen los ocho a la vez, en línea recta
				var lejos := 0.72 + 2.6 * pow((_t - 1.70) / 0.62, 0.9)
				for i in 8:
					var a := TAU * i / 8.0
					if _pegar(_en(sin(a) * maxf(0.4, lejos - 0.45), cos(a) * maxf(0.4, lejos - 0.45)), 0.25, 1.50, "escudo", _en(sin(a) * lejos, cos(a) * lejos)):
						_empujar(0.28, 2.0, m.global_position)
		"ojo":
			_ojo(delta)
		"huevo":
			if _pasa(0.92):
				_decir("¡No es mío!", 0.9)
			if _t < 2.0:
				_mirar_jugador()
			if _pasa(3.10):
				var c := _alla(0, D)
				_reventar(c, 1.5)
				_sacudir(0.20, 0.4)
				if _pegar(c, 0.90, 1.75):
					_empujar(0.30, 1.8, c - _dir * 0.6)
		"lluvia":
			_lluvia()
		"cabalgata":
			_cabalgata()


## Un punto delante de su lugar, aunque su cuerpo ya se haya ido para allá.
func _centro(z: float) -> Vector3:
	return _en(0, z)


## Tira el escudo, se sube y pasa por encima; frena, da la vuelta y pasa otra vez.
func _trineo() -> void:
	if _pasa(1.02):
		_decir("¡Yujuuu!", 0.8, true, 0.95)
	if _t > 1.05 and _t < 1.80:
		var z := _entre(TRINEO_T, TRINEO_Z, _t)
		if _pegar(_en(0, maxf(0.7, z - 0.25)), 0.58, 0.80, "ida", _en(0, z + 0.35)):
			_sacudir(0.10, 0.2)
	if _pasa(1.74):
		_franja(_en(0, 3.75), _en(0, 0.40), 0.62, 0.72)
	if _t > 2.12 and _t < 2.80:
		var z := _entre(TRINEO_T, TRINEO_Z, _t)
		if _pegar(_en(0, z + 0.25), 0.58, 0.80, "vuelta", _en(0, maxf(0.7, z - 0.35))):
			_sacudir(0.12, 0.25)
			_empujar(0.28, 1.6, _en(0, z + 1.0) if z > 1.2 else m.global_position)


## Lo engancha con la cruz de la lanza y Chisme lo revisa con la lupa: un aturdido de 1 segundo. Reprobado: lo tira.
func _digno() -> void:
	_acomodar(0.24, 0.90)
	if _pasa(ENGANCHA) and _pegar(_en(0, 1.65), 0.66, 0.50):
		_estado_a("aturdido", TIRA - ENGANCHA, 0.0, m.global_position)
		var j := _jugador()
		var suyo := Estados.si_hay(j)
		if suyo != null and suyo.tiene("aturdido"):            # el que es inmune recibe el golpe, pero no queda colgado
			_colgar(j)
			m.avisar_acto("+cuelga")
	if _lo_colgo and _colgado == null and _t >= ENGANCHA and _t < TIRA - 0.1:
		_colgar(_jugador())
	if _colgado == null:
		return
	if _pasa(1.27):
		_decir("¿Digno?", 0.6, false, 1.2)
	if _pasa(1.88):
		_decir("¡NO DIGNO!", 0.9)
	var e := Estados.si_hay(_colgado) if is_instance_valid(_colgado) else null
	if _jugador() != _colgado or (not m.replica and _t < TIRA - 0.06 and (e == null or not e.tiene("aturdido"))):
		_soltar_colgado()                                      # se libró antes (una carta, un escudo, lo derrotaron)
		return
	if _t < TIRA:
		var va := _en(0, D - 0.16) - _colgado.global_position
		var entra := smoothstep(ENGANCHA, ENGANCHA + 0.15, _t)
		_cuerpo_de(_colgado).position = Vector3(va.x * entra, _mide(_entre(CUELGA_T, CUELGA_Y, _t)), va.z * entra)
		return
	var j := _colgado
	_soltar_colgado()
	_sacudir(0.14, 0.25)
	_pegar(j.global_position, 1.0, 0.90)
	_empujar(0.42, 3.0, m.global_position)


## La lanza va sola hasta el fondo de la franja y vuelve cuando la silba.
func _lanza() -> void:
	if _t > 0.90 and _t < 1.42:
		var z := _entre(LANZA_T, LANZA_Z, _t)
		_pegar(_en(0, maxf(0.7, z - 0.9)), 0.40, 0.75, "ida", _en(0, z + 0.1))
	if _pasa(1.42):
		_franja(_en(0, 4.60), _en(0, 0.40), 0.44, 0.66)
	if _pasa(1.50):
		_decir("Ya vuelve", 0.7, false, 1.0)
	if _t > 1.80 and _t < 2.38:
		var z := _entre(LANZA_T, LANZA_Z, _t)
		if _pegar(_en(0, z + 0.7), 0.40, 0.90, "vuelta", _en(0, maxf(0.7, z - 0.1))):
			_sacudir(0.10, 0.2)


## Dos tramas de hilos: se está a salvo adentro de cualquier cuadro. La segunda sale corrida.
func _telar() -> void:
	if _pasa(1.95):
		_trama(1, float(TELAR[1][0]) - 1.95)
	for i in 2:
		if not _pasa(float(TELAR[i][0])):
			continue
		_reventar(_alla(0, D), 1.0)
		_sacudir(0.10, 0.25)
		for x in TELAR[i][1]:
			var a := _pegar(_alla(float(x), D - 1.5), 0.17, 1.35, "hilo%d" % i, _alla(float(x), D + 1.5))
			var b := _pegar(_alla(-1.5, D + float(x)), 0.17, 1.35, "hilo%d" % i, _alla(1.5, D + float(x)))
			if a or b:
				_estado_a("frenado", 1.4, 30.0, m.global_position)


## La mira lo sigue en celeste; cuando se queda quieta y roja, ahí cae el rayo.
func _ojo(delta: float) -> void:
	if _t < SOLTAR_FOCO:
		var va := _en_foco()
		_foco = va if _foco == Vector3.ZERO or _t < 0.6 else _foco.lerp(va, 1.0 - exp(-9.0 * delta))
	if _pasa(SOLTAR_FOCO + 0.02):
		_decir("Te vi", 0.7, false, 1.15)
	if _pasa(2.70):
		_reventar(_foco, 1.5)
		_sacudir(0.24, 0.45)
		if _pegar(_foco, 0.72, 1.80):
			_empujar(0.25, 1.0, _foco - _dir * 0.5)


## Seis lanzas de a una: donde ya cayó una, no vuelve a caer nada. La última es la de ella, al medio.
func _lluvia() -> void:
	for i in LANZAS.size():
		var l: Array = LANZAS[i]
		if _pasa(float(l[0])):
			_sacudir(0.03, 0.1)
			_pegar(_alla(float(l[1]), float(l[2])), 0.40, 0.55)
	if _pasa(2.10):
		_marcar(_alla(0, D), 0.88, 0.90)
	if _pasa(2.52):
		_decir("Y la mía", 0.6, false, 1.1)
	if _pasa(3.0):
		var c := _alla(0, D)
		_reventar(c, 1.5)
		_sacudir(0.22, 0.45)
		if _pegar(c, 0.84, 1.70):
			_empujar(0.28, 1.5, c - _dir * 0.6)


## Tres bandadas de águilas de luz, una por carril, y al final ella por el del medio.
func _cabalgata() -> void:
	if _pasa(2.36):
		_decir("¡HERMANAS!", 0.9, true, 1.4)
	for i in 3:
		var h := float(CARRILES[i][0])
		if i > 0 and _pasa(h - 0.96):
			_carril(i, 0.96)
		var u := (_t - h + 0.52) / 1.15
		if u > 0.32 and u < 0.92:
			var x := float(CARRILES[i][1])
			var z := -2.6 + 8.0 * u
			if _pegar(_en(x, maxf(0.3, z - 0.5)), 0.44, 0.80, "bandada%d" % i, _en(x, z + 0.3)):
				_sacudir(0.10, 0.2)
	if _pasa(4.02):
		_franja(_en(0, 0.10), _en(0, 4.2), 0.55, 0.98)
	if _pasa(5.02):
		_reventar(_en(0, D), 2.0)
		_sacudir(0.30, 0.6)
		if _pegar(_en(0, 0.70), 0.53, 1.80, "", _en(0, 4.1)):
			_empujar(0.38, 2.4, m.global_position)


func _rabieta() -> void:
	if _t < 3.4:
		_encarar()
	for i in 3:
		var h := float(ANILLOS[i][0])
		var r := float(ANILLOS[i][1])
		if _pasa(h - 0.80):
			_marcar(m.global_position, r + 0.06, 0.80)
		if _pasa(h - 0.28):
			_decir(["¡NO SOY!", "¡UNA!", "¡GALLINA!"][i], 0.55, true, 1.2 + 0.15 * i)
		if _pasa(h):
			_reventar(m.global_position, 1.2 + 0.4 * i)
			_sacudir(0.14 + 0.06 * i, 0.35)
			if _pegar(m.global_position, r, [0.60, 0.70, 0.90][i]) and i == 2:
				_empujar(0.35, 2.4, m.global_position)
	if _pasa(4.0):
		_decir("co-co-coó", 0.9, false, 1.1)


## Un valor entre dos momentos de una tabla (segundos, valores).
func _entre(ts: Array, vs: Array, t: float) -> float:
	if t <= float(ts[0]):
		return float(vs[0])
	for i in range(1, ts.size()):
		if t < float(ts[i]):
			return lerpf(float(vs[i - 1]), float(vs[i]), (t - float(ts[i - 1])) / (float(ts[i]) - float(ts[i - 1])))
	return float(vs[-1])


func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_corte", objetivo, -9.0, 1.05)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.9, 0.9, 0.14, Color(brillo.lightened(0.4), 0.9))


# ------------------------------------------------------------------ el jugador colgado (solo su modelo: el jugador de verdad no se mueve)

func _cuerpo_de(j: Node3D) -> Node3D:
	for p in ["modelo", "_modelo"]:
		if j != null and j.get(p) is Node3D:
			return j.get(p)
	return null


func _colgar(j: Node3D) -> void:
	_lo_colgo = false
	var c := _cuerpo_de(j)
	if c == null or c == j:
		return
	_colgado = j
	_movidos[c] = [0.0, 0.0, 0.0, Vector3.ZERO]


## Lo suelta: cae a donde está parado de verdad.
func _soltar_colgado() -> void:
	var j := _colgado
	_colgado = null
	_lo_colgo = false
	var c := _cuerpo_de(j) if j != null and is_instance_valid(j) else null
	if c != null and _movidos.has(c):
		_movidos[c] = [0.0, 0.45, 0.8, c.position]


func _mover_cuerpos(delta: float) -> void:
	for c in _movidos.keys():
		if not is_instance_valid(c):
			_movidos.erase(c)
			continue
		var d: Array = _movidos[c]
		if float(d[1]) <= 0.0:                                 # lo tiene en la lanza: lo mueve _digno
			continue
		d[0] = float(d[0]) + delta
		var u := clampf(float(d[0]) / float(d[1]), 0.0, 1.0)
		c.position = Vector3(d[3]) * (1.0 - u) + Vector3.UP * float(d[2]) * 4.0 * u * (1.0 - u)
		if u >= 1.0:
			c.position = Vector3.ZERO
			_movidos.erase(c)


## Deja a los jugadores en su lugar, pase lo que pase (se la derrotó, se fue).
func _devolver_todos() -> void:
	_colgado = null
	_lo_colgo = false
	for c in _movidos:
		if is_instance_valid(c):
			c.position = Vector3.ZERO
	_movidos.clear()


# ------------------------------------------------------------------ cada cuadro

func _vivir(delta: float) -> void:
	super(delta)
	_mover_cuerpos(delta)
	if _que == GESTO and _tam > 0.05:
		match _clip:
			"Canto":
				if _pasa(1.02):
					_decir("¡Ho-jo-to-hóoo!", 1.7)
				elif _pasa(3.55):
					_decir("co-co-co-cóoo…", 1.3, false, 0.9)
			"Cuento":
				if _pasa(3.10):
					_decir("¿¡Gallina!?", 1.1)
			"Lista":
				if _pasa(5.42):
					_decir("No digno", 0.9, false, 1.0)


func _soltar() -> void:
	var era := _nombre
	super()
	if ataques.has(era):                                       # después de cada examen toma aire: ahí se le pega
		m._enfriamiento = maxf(float(m._enfriamiento), 1.3)
	if _colgado != null:
		_soltar_colgado()
	_foco = Vector3.ZERO


func _una_vez(clip: String, que: int, mezcla: float, ritmo: float, planta := 0.0, sonido := "", db := 0.0, tono := 1.0) -> void:
	if _colgado != null:
		_soltar_colgado()
	super(clip, que, mezcla, ritmo, planta, sonido, db, tono)


## Corre con el que se le arranca; enfurecida, o si vuelve a su nido, va volando.
func _andar(delta: float) -> void:
	var vuela := _v > (3.55 if corre_con == "Volar" else 3.9)
	corre_con = "Volar" if vuela else "Correr"
	v_corre = 4.8 if vuela else 2.85
	paso_sonido = "valkiria_aletazo" if vuela else "valkiria_paso"
	super(delta)
	sube = move_toward(sube, _mide(0.60) if _clip == "Volar" else 0.0, 3.0 * delta)


## Mientras se va con su cuerpo, las cuentas del ataque se hacen desde su lugar.
func _pensar(delta: float) -> void:
	var era := _sale
	if _nombre in CON_CUERPO:
		_v = 0.0                                               # no está corriendo: es la animación
	m.global_position -= era
	super(delta)
	m.global_position += era
	if era != Vector3.ZERO and _nombre not in CON_CUERPO:      # se la cortaron en medio: se queda donde estaba su cuerpo
		_sale = Vector3.ZERO
		_sigue = 1.0
		_antes = m.global_position


func _animar(delta: float) -> void:
	super(delta)
	if _cadera < 0:
		return
	_ir_con_el_cuerpo(delta)
	_correr_lo_que_cae()


func _ir_con_el_cuerpo(delta: float) -> void:
	var yendo := _que == ACCION and _nombre in CON_CUERPO
	if not yendo and _sale == Vector3.ZERO and _sigue <= 0.0:
		return
	var d := (esq.get_bone_global_pose(_cadera).origin - _reposo_cadera) * float(m._escala)
	var f := _frente()
	var q := f * d.z + Vector3(f.z, 0, -f.x) * d.x             # dónde está su cuerpo, visto desde su lugar
	if yendo:
		_sigue = 0.0
		q *= clampf((_t - 0.5) / 0.3, 0.0, 1.0)
		var p := m.global_position - _sale + q
		m.global_position = Vector3(p.x, lerpf(m.global_position.y, _suelo(p), 0.3), p.z)
		_antes = m.global_position
		_sale = q
		if _nombre == "picada":
			sube = clampf(d.y, 0.0, 3.0) if d.y > 0.25 else 0.0
	else:
		if q.length() < 0.3:
			_sigue = move_toward(_sigue, 0.0, delta * 4.0)
		q *= _sigue
	m._pivote.position = Vector3(-q.x, m._pivote.position.y, -q.z)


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


## Las runas, los hilos, la mira, el pollito y las lanzas caen donde está el jugador, no a la distancia fija de la animación.
func _correr_lo_que_cae() -> void:
	if _que != ACCION or _nombre not in LEJOS or not _se_ve:
		if not _puse.is_empty():
			_reponer()
		return
	var va := Vector3(0, 0, _mas * medida)
	if _nombre == "ojo":                                       # la mira de la animación también se pasea: se le resta
		var al_modelo := esq.global_transform.affine_inverse()
		var b := esq.find_bone("FxOjo")
		var suya := _en_reposo(b)
		va = al_modelo * (_foco if _foco != Vector3.ZERO else _en_foco()) - Vector3(suya.x, 0, suya.z)
	elif absf(_mas) > 0.02:
		va.y = clampf(_suelo(_alla(0, D)) - m.global_position.y, -1.6, 1.6)      # si el piso de allá está más alto o más bajo
	if va.length_squared() < 0.0004:
		return
	for f in _fx:
		if esq.get_bone_pose_scale(f[0]).x < 0.04:
			continue
		var q := 1.0
		var z := _en_reposo(f[0]).z / medida
		if _nombre == "huevo":                                 # el huevo cae a sus pies; el pollito corre hasta donde está el jugador
			q = clampf((z - 0.85) / 0.70, 0.0, 1.0)
		elif not f[1]:
			q = clampf((z - 0.55) / 0.55, 0.0, 1.0)
		if q > 0.0:
			_correr_hueso(f[0], va * q)
	if _nombre == "lluvia" and _t > 2.62 and _t < 3.38:
		for b in _huesos_lanza:
			_correr_hueso(b, va * clampf((_en_reposo(b).z / medida - 0.35) / 1.2, 0.0, 1.0))


func _morir(delta: float) -> void:
	if _muerto < 0.0:
		_devolver_todos()
	super(delta)
