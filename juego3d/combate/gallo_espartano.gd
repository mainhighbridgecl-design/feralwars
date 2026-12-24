extends "res://juego3d/combate/criatura_elite.gd"
## Gallo espartano, minijefe del Pueblo ("kit": "gallo_bravo" en monstruos.json; el id quedó del Gallo bravo de cajas, al que reemplaza). Un general
## viejo de gallinero que se toma la guerra muy en serio: con el casco abierto se le ve la cara de abuelo; cuando pelea se le cierra de golpe y solo
## quedan los ojos. Lo siguen cinco pollitos hoplitas (tropa_pollitos.gd) que hacen lo que él hace, tarde y como pueden. Lo que pega sale siempre de él
## o de su tropa: la lanza, el escudo, los espolones, las jabalinas y la cresta. Lo común a los grandes está en criatura_elite.gd; lo suyo:
##   golpe normal   estocada o barrido con la lanza. Mismo daño y mismo ritmo que el Gallo bravo
##   escudazo       con el escudo por delante: aturde medio segundo
##   doble          dos lanzazos en línea, el segundo más largo
##   patada         «¡Este… es… MI CORRAL!»: manda lejos
##   espolonazo     salta y, colgado del aire, corta tres veces con los espolones. Así pelean los gallos
##   falange        «¡A MÍ!»: se forma una muralla de escudos de luz y empuja tres veces: hay que retroceder o rodearla
##   lluvia         «¡FUEGO!»: la tropa tira todas sus jabalinas, cada una a su círculo, y él se tapa con el escudo
##   jabalina       tira la lanza en línea recta; mientras los pollitos se la buscan, pelea con la espada
##   volador        tira el escudo como un disco: pega a la ida y a la vuelta, por otro lado
##   testudo        se mete debajo de un domo (casi no le entra nada) y a los dos segundos revienta: mejor alejarse que pegarle
##   furia          a media vida golpea el escudo con la lanza, ¡AU, AU, AU!; desde ahí corre y pega más seguido
##   canto          la cresta se le prende punta por punta: son siete, se pueden contar. A la séptima canta, sale el sol y con el escudo de espejo
##                  barre todo lo que tiene delante. Atrás suyo no llega. Queda sin aire: ahí hay que pegarle
## Los segundos y los lugares son los de herramientas/gallo_espartano_pelea.py; los sonidos, de gallo_espartano_sonidos.py --juego.

const Tropa := preload("res://juego3d/combate/tropa_pollitos.gd")
const FALANGE := [1.20, 1.95, 2.70]
const LANZAS := [[0.10, 2.05], [-0.85, 2.30], [0.95, 2.60], [-0.25, 3.00], [-1.35, 3.10], [1.40, 1.90], [0.50, 3.45]]      # dónde cae cada jabalina de la tropa
const CAE_LANZA := 1.66                                        # cuándo cae la primera, y cada cuánto las otras
const CADA_LANZA := 0.13
const CRESTA := 1.10                                           # cuándo prende la primera punta
const CANTA := 3.80
const BARRE := [4.10, 5.30]                                    # el rayo va de su derecha a su izquierda
const ABRE_RAYO := 46.0                                        # grados hacia cada lado
const LARGO_RAYO := 3.3

var cae_sola := true                                           # estados.gd no lo tumba de lado ni le pone estrellitas: ve sus propios pollitos
var tropa: Node3D = null
var _abre: Node3D = null                                       # el abanico rojo del rayo que viene


func _init() -> void:
	medida = 1.285
	v_camina = 0.93
	v_corre = 3.40
	desde_corre = 1.5
	clip_acecha = "Avanzar"
	v_acecha = 0.72
	v_paseo = 0.92
	dura_aviso = 0.92
	contacto_voz = 0.506
	boca = 2.6
	brillo = Color(1.0, 0.78, 0.34)
	gestos = {
		"Revista": [2.0, "gallo_revista"], "Lustrar": [2.0, "gallo_lustra"], "Escarbar": [2.0, "gallo_escarba"], "Maiz": [1.8, "gallo_maiz"],
		"Recluta": [1.6, "gallo_recluta"], "Ejercicio": [1.6, "gallo_ejercicio"], "Dibujo": [1.5, "gallo_dibujo"], "Siesta": [1.2, "gallo_siesta"],
	}
	golpes = {"Estocada": [0.42, 3.0, "gallo_estocada"], "Barrido": [0.62, 2.4, "gallo_barrido"]}
	acciones = {
		"sorpresa": ["Alerta", 1.2, 1.7, "gallo_alerta"], "aparece": ["Aparecer", 1.15, 2.9, "gallo_aparece"], "gana": ["Victoria", 1.0, 4.9, "gallo_victoria"],
		"burla": ["Descansar", 1.0, 1.7, "gallo_descansa"], "furia": ["Furia", 1.0, 2.4, "gallo_furia"], "escudazo": ["Escudazo", 1.0, 1.05, "gallo_escudazo"],
		"doble": ["Doble", 1.0, 1.5, "gallo_doble"], "patada": ["Patada", 1.0, 2.1, "gallo_patada"], "espolonazo": ["Espolonazo", 1.0, 2.35, "gallo_espolonazo"],
		"falange": ["Falange", 1.0, 3.2, "gallo_falange"], "lluvia": ["Lluvia", 1.0, 3.0, "gallo_lluvia"], "jabalina": ["Jabalina", 1.0, 3.0, "gallo_jabalina"],
		"volador": ["Escudo_volador", 1.0, 2.3, "gallo_volador"], "testudo": ["Testudo", 1.0, 3.4, "gallo_testudo"], "canto": ["Canto", 1.0, 6.0, "gallo_canto"],
	}
	# deja de apuntar, va más lento desde y hasta, a qué velocidad, a cuánto delante cae
	plan = {
		"escudazo": [0.06, 0.0, 0.32, 0.34, 1.15], "doble": [0.10, 0.0, 0.28, 0.42, 1.95], "patada": [0.72, 0.72, 1.02, 0.44, 1.42],
		"espolonazo": [0.40, 0.34, 0.62, 0.50, 1.62], "falange": [0.58, 0.58, 1.04, 0.62, 0.0], "lluvia": [0.90, 0.0, 0.0, 1.0, 2.10],
		"jabalina": [0.34, 0.10, 0.66, 0.60, 0.0], "volador": [0.28, 0.0, 0.50, 0.55, 0.0], "testudo": [0.40, 0.0, 0.0, 1.0, 0.0],
	}
	# distancia mínima, máxima, segundos para repetirlo, qué tan seguido, con qué parte de la vida
	ataques = {
		"escudazo": [0.0, 3.2, 11.0, 2.0, 1.0], "doble": [0.0, 4.0, 9.0, 2.0, 1.0], "patada": [0.0, 3.2, 15.0, 2.0, 1.0], "espolonazo": [1.4, 4.4, 14.0, 2.2, 1.0],
		"jabalina": [2.6, 6.4, 13.0, 2.2, 1.0], "volador": [2.0, 5.6, 15.0, 2.0, 1.0], "lluvia": [2.0, 5.8, 17.0, 2.0, 0.9], "falange": [0.0, 3.8, 20.0, 1.8, 0.85],
		"testudo": [0.0, 3.0, 24.0, 1.6, 0.75], "canto": [0.0, 5.6, 38.0, 3.0, 0.5],
	}
	respiro = [1.7, 2.8]
	furia = "furia"
	tras_furia = "canto"
	sin_efectos = ["Avanzar", "Caminar", "Correr", "Guardia", "Idle"]
	con_velos = ["Canto", "Falange", "Testudo"]
	voz = {"herido": ["gallo_herido_1", "gallo_herido_2", "gallo_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "gallo_paso"
	suena_muere = "gallo_muere"
	r_muerte = 1.10
	cuanto_cae = 5.2
	rebote = 0.60
	humo = [[0.0, Color(0.96, 0.90, 0.76, 0.0)], [0.15, Color(0.96, 0.90, 0.76, 0.8)], [1.0, Color(1.0, 0.97, 0.88, 0.0)]]


# ------------------------------------------------------------------ la tropa

func _montar() -> void:
	super()
	if anim != null and tropa == null:
		tropa = Tropa.new()
		tropa.preparar(self)
		add_child(tropa)
		tropa.poner_calidad(_calidad)
		tropa.haz(_clip)


func poner_calidad(n: int) -> void:
	super(n)
	if tropa != null:
		tropa.poner_calidad(_calidad)


func _tocar(clip: String, mezcla := 0.18, ritmo := 1.0) -> void:
	var era := _clip
	super(clip, mezcla, ritmo)
	if tropa != null and _clip != era:
		tropa.cortan()
		tropa.haz(_clip)


func _animar(delta: float) -> void:
	super(delta)
	if tropa != null and _muerto < cuanto_cae:
		tropa.avanza(delta, _se_ve and _tam > 0.085)


func _morir(delta: float) -> void:
	var antes := _muerto
	super(delta)
	if tropa != null and antes < cuanto_cae and _muerto >= cuanto_cae:
		tropa.se_van()


# ------------------------------------------------------------------ dónde va a caer

func _avisar(accion: String) -> void:
	match accion:
		"escudazo":
			_marcar(_en(0, 1.15), 1.05, _tarda(accion, 0.06, 0.44))
		"doble":
			_franja(_en(0, 0.7), _en(0, 2.95), 0.62, _tarda(accion, 0.10, 0.42))
		"patada":
			_marcar(_en(0, 1.42), 1.05, _tarda(accion, 0.72, 1.12))
		"espolonazo":
			_marcar(_en(0, 1.62), 1.15, _tarda(accion, 0.40, 1.02))
		"falange":
			_muralla(_tarda(accion, 0.58, FALANGE[0]))
		"lluvia":
			for i in LANZAS.size():
				_marcar(_en(float(LANZAS[i][0]), float(LANZAS[i][1])), 0.62, CAE_LANZA + CADA_LANZA * i - 0.90)
		"jabalina":
			_franja(_en(0, 0.8), _en(0, 5.0), 0.55, _tarda(accion, 0.34, 0.86))
		"volador":
			_franja(_en(0, 0.9), _en(0, 5.1), 1.0, _tarda(accion, 0.28, 0.90))
		"testudo":
			_marcar(m.global_position, 2.70, 2.72 - 0.40)


func _muralla(segundos: float) -> void:
	_franja(_en(0.15, 0.05), _en(0.15, 2.70), 3.35, segundos)


# ------------------------------------------------------------------ cada ataque

func _golpes(accion: String, delta: float) -> void:
	match accion:
		"escudazo":
			_acomodar(0.10, 0.42)
			if _pasa(0.44):
				_sacudir(0.14, 0.25)
				if _pegar(_en(0, 1.15), 1.0, 1.00):
					_empujar(0.22, 1.2, m.global_position)
					_estado_a("aturdido", 0.6, 0.0, m.global_position)
		"doble":
			_acomodar(0.10, 0.40)
			if _pasa(0.42):
				_pegar(_en(0, 0.7), 0.56, 0.60, "", _en(0, 2.4))
			if _pasa(0.88):
				_pegar(_en(0, 0.7), 0.56, 0.80, "", _en(0, 2.9))
		"patada":
			if _pasa(0.28):
				_decir("¡Este…", 0.26, true, 0.9)
			if _pasa(0.50):
				_decir("…es…", 0.24, true, 0.9)
			if _pasa(0.70):
				_decir("¡MI CORRAL!", 1.1, true, 1.4)
			_acomodar(0.84, 1.10)
			if _pasa(1.12):
				_sacudir(0.24, 0.4)
				if _pegar(_en(0, 1.42), 1.0, 1.25):
					_reventar(_en(0, 1.6), 1.1)
					_empujar(0.45, 3.2, m.global_position)
					_estado_a("derribado", 0.5, 0.0, m.global_position)
		"espolonazo":
			_acomodar(0.60, 1.00)
			var pecho := (esq.global_transform * esq.get_bone_global_pose(_pecho)).origin.y - m.global_position.y
			sube = maxf(0.0, pecho - esq.get_bone_global_rest(_pecho).origin.y * float(m._escala)) if _t > 0.56 and _t < 1.84 else 0.0      # el nombre y la barra saltan con él
			for i in 3:
				if _pasa([1.02, 1.20, 1.44][i]) and _pegar(_en(0, 1.62), 1.10, [0.40, 0.40, 0.65][i]) and i == 2:
					_empujar(0.25, 1.4, m.global_position)
		"falange":
			if _pasa(0.28):
				_decir("¡A MÍ!", 0.9, true, 1.3)
			for i in 3:
				if _pasa(float(FALANGE[i])):
					_sacudir(0.10, 0.2)
					if _pegar(_en(-2.05, 1.38), 1.32, [0.50, 0.50, 0.75][i], "", _en(2.35, 1.38)):
						_estado_a("frenado", 0.8, 25.0, m.global_position)
						if i == 2:
							_empujar(0.35, 2.4, m.global_position)
					if i < 2:
						_muralla(float(FALANGE[i + 1]) - float(FALANGE[i]))
		"lluvia":
			if _pasa(0.76):
				_decir("¡FUEGO!", 1.0, true, 1.3)
			for i in LANZAS.size():
				if _pasa(CAE_LANZA + CADA_LANZA * i):
					_pegar(_en(float(LANZAS[i][0]), float(LANZAS[i][1])), 0.58, 0.85, "lanza%d" % i)
		"jabalina":
			if _t0 < 1.04 and _t > 0.86:                       # la lanza va por el aire
				if _pegar(_en(0, 0.8), 0.50, 1.10, "lanza", _en(0, lerpf(1.2, 4.9, clampf((_t - 0.84) / 0.18, 0.0, 1.0)))):
					_estado_a("frenado", 1.5, 30.0, m.global_position)
			if _pasa(1.36):
				_marcar(_en(0.10, 1.45), 1.05, 1.88 - _t)
			if _pasa(1.88):                                    # y mientras se la buscan, un tajo al que se acercó
				_pegar(_en(0.10, 1.45), 1.0, 0.70)
		"volador":
			_volador()
		"testudo":
			if _pasa(2.72):
				_decir("¡AU!", 0.8, true, 1.3)
				_reventar(m.global_position, 2.0)
				_sacudir(0.26, 0.5)
				if _pegar(m.global_position, 2.62, 1.45):
					_empujar(0.45, 3.0, m.global_position)
					_estado_a("derribado", 0.5, 0.0, m.global_position)
		"furia":
			_encarar()
			if _pasa(0.38):
				_decir("¡AU! ¡AU! ¡AU!", 0.95, true, 1.25)
			for g in [0.42, 0.68, 0.94]:
				if _pasa(g):
					_sacudir(0.05, 0.12)
			if _pasa(1.34):
				_reventar(m.global_position, 1.7)
				_sacudir(0.20, 0.5)
				var j := _jugador()
				if j != null and _plano(j.global_position - m.global_position).length() < 3.4:      # empuja, no daña
					_empujar(0.35, 2.4, m.global_position)
		"canto":
			_canto(delta)


## El disco sale por su derecha y vuelve por su izquierda: el que se corrió para un lado a la ida puede quedar en el camino de vuelta.
func _volador() -> void:
	if _pasa(0.92):
		_franja(_en(1.02, 4.3), _en(0.95, 1.0), 0.62, 1.42 - _t)
	if _t > 0.80 and _t < 1.22:
		var u := clampf((_t - 0.78) / 0.42, 0.0, 1.0)
		if _pegar(_en(lerpf(0.30, 0.05, u) - 0.55 * sin(PI * u), lerpf(1.05, 4.6, u)), 0.66, 0.80, "ida"):
			_empujar(0.18, 0.8, m.global_position)
	elif _t >= 1.22 and _t < 1.80:
		var u := clampf((_t - 1.20) / 0.62, 0.0, 1.0)
		var s := smoothstep(0.0, 1.0, u) * 0.5 + u * 0.5
		_pegar(_en(lerpf(0.05, 0.50, s) + 0.95 * sin(PI * u), lerpf(4.6, 0.45, s)), 0.66, 0.70, "vuelta")


## Se cuenta: siete puntas que se prenden. Mientras tanto gira despacio hacia el jugador, y el abanico rojo con él.
func _canto(delta: float) -> void:
	if _pasa(CRESTA):
		_marcar(m.global_position, 2.05, CANTA - _t)
		_abre = _abanico(LARGO_RAYO + 0.65, deg_to_rad(ABRE_RAYO + 6.0), float(BARRE[0]) - _t)
	if _t < 3.30:
		_seguir(1.5 if _t > 0.5 else 4.0, delta)
		if is_instance_valid(_abre):
			_abre.girar(_dir)
	if _pasa(CANTA):
		_decir("¡QUIQUIRIQUÍ!", 1.2, true, 1.6)
		_sacudir(0.28, 0.7)
		_reventar(m.global_position, 1.8)
		if _pegar(m.global_position, 2.0, 0.50):
			_empujar(0.35, 1.6, m.global_position)
	if _t > float(BARRE[0]) and _t0 < float(BARRE[1]):
		var a := _rayo(_t)
		if _pegar(_en(sin(a) * 0.7, cos(a) * 0.7), 0.36, 1.70, "rayo", _en(sin(a) * (LARGO_RAYO + 0.25), cos(a) * (LARGO_RAYO + 0.25))):
			_estado_a("quemado", 3.0, float(m.datos["ataque"]) * 0.45, m.global_position)
	if _t > float(BARRE[0]) + 0.2 and _t < float(BARRE[1]) + 0.5:      # y donde pasó queda ardiendo un momento
		for i in 5:
			var antes := _t - 0.2 - 0.13 * i
			if antes > float(BARRE[0]) and antes < float(BARRE[1]):
				var a := _rayo(antes)
				_pegar(_en(sin(a) * LARGO_RAYO, cos(a) * LARGO_RAYO), 0.40, 0.25, "brasas")


func _rayo(t: float) -> float:
	return deg_to_rad(lerpf(-ABRE_RAYO, ABRE_RAYO, smoothstep(0.0, 1.0, (t - float(BARRE[0])) / (float(BARRE[1]) - float(BARRE[0])))))


## Debajo del domo casi no le entra nada (y tapado con el escudo de la lluvia, la mitad).
func al_recibir(danio: int, _de_bot: bool) -> int:
	var tapa := 1.0
	if _nombre == "testudo" and _t > 0.70 and _t < 2.66:
		tapa = 0.30
	elif _nombre == "lluvia" and _t > 1.36 and _t < 2.60:
		tapa = 0.60
	if tapa >= 1.0:
		return danio
	if _reloj - _dolio > 0.12:
		_dolio = _reloj
		Son.ef("gallo_tapa", m.global_position + Vector3.UP * 1.4, 0.0, randf_range(0.94, 1.08))
		if _calidad < 3:
			Luz.destello(_mundo(), m.global_position + _frente() * 1.0 + Vector3.UP * 1.7, 0.9, 0.16, brillo)
	return maxi(1, int(danio * tapa))
