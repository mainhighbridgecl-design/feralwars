extends "res://juego3d/combate/criatura_elite.gd"
## Lobo feroz, minijefe de la Montaña ("kit": "lobo_alfa" en monstruos.json; el id quedó del Lobo alfa de cajas, al que reemplaza). El lobo de todos los
## cuentos, ya con sus años: tranquilo camina como un caballero; en cuanto hay pelea, no queda nada de él. En la casita del hombro vive Merienda, la
## oveja que todos los días guarda para después. Lo que pega sale siempre de él: el hacha, las zarpas, los dientes, la panza, el salto, la manada y el
## soplido. Lo común a los grandes está en criatura_elite.gd; lo suyo:
##   golpe normal   hachazo o barrido. Mismo daño y mismo ritmo que el Lobo alfa
##   zarpazos       zarpazo, revés y portazo con la puerta del brazo: el tercero empuja
##   comerte        «¡Para verte mejor!... ¡y para COMERTE mejor!»: tarda, pero es la mordida más fuerte
##   colmillos      le echa el aliento al hacha, la entierra y una fila de colmillos de hielo corre en línea recta: al que alcanza lo congela, y al
##                  sacar el hacha revienta todo
##   piedras        escupe las cinco piedras que le cosieron en la panza, cada una a su círculo
##   oveja          se disfraza de oveja, bala, y salta encima
##   aullido        aúlla y le contesta la manada: cinco lobos de nieve que cruzan por sus carriles
##   furia          a media vida se arranca la caperuza; desde ahí corre y pega más seguido
##   soplare        «¡Soplaré... y soplaré... y volar te haré!»: tres soplidos, cada uno más largo. Los dos primeros empujan y frenan; el tercero, con
##                  cabeza de lobo, manda a volar. Queda sin aire dos segundos y medio: ahí hay que pegarle
## Los segundos y los lugares son los de herramientas/lobo_feroz_pelea.py; los sonidos, de lobo_feroz_sonidos.py --juego (PLAN y golpes corridos igual).

const CORRE_HIELO := 1.55                                      # cuándo sale el primer colmillo de hielo, y cada cuánto el que sigue
const CADA_HIELO := 0.046
const FILA_HIELO := [2.42, 2.765, 3.11, 3.455, 3.80, 4.145, 4.49, 4.835]
const SACA := 2.77                                             # saca el hacha: revienta
const PIEDRAS := [[1.05, 0.05, 3.00], [1.30, -0.95, 3.55], [1.50, 0.95, 3.35], [1.68, 0.15, 4.30], [1.84, -0.30, 2.35]]      # [cuándo la escupe, dónde cae]
const VUELA_PIEDRA := 0.56
const MANADA := [[1.26, -1.30], [1.43, 1.25], [1.60, -0.55], [1.77, 0.62], [1.94, 0.05]]      # [cuándo sale cada lobo, por qué carril]
const CRUZA := 1.15
## Los soplidos: [cuándo empieza a pegar, hasta cuándo, hasta dónde llega, veces su ataque, bloques que empuja]
const SOPLOS := [[1.25, 1.70, 3.0, 0.30, 0.9], [2.95, 3.48, 4.35, 0.40, 1.3], [5.50, 6.15, 5.9, 1.90, 3.0]]
const ABRE := 0.30                                             # radianes hacia cada lado
const APUNTA_SOPLO := [[0.0, 0.70, 2.6], [1.78, 2.38, 2.2], [3.50, 4.55, 1.6]]      # entre un soplido y otro corrige la puntería: [desde, hasta, radianes/s]. Cuando el abanico rojo deja de girar, hay que salirse

var _soplo: Node3D = null                                      # el abanico rojo del soplido que viene
var cae_sola := true                                           # estados.gd no lo tumba de lado ni le pone estrellitas: ve sus propios chanchitos


func _init() -> void:
	medida = 1.30
	v_camina = 1.01
	v_corre = 3.19
	corre_con = "Trotar"
	desde_corre = 1.7
	clip_acecha = "Avanzar"
	v_acecha = 0.76
	v_paseo = 1.0
	dura_aviso = 1.05
	contacto_voz = 0.5775
	boca = 2.6
	brillo = Color(0.62, 0.86, 1.0)
	gestos = {
		"Olfatear": [2.2, "lobo_olfatea"], "Toc_toc": [2.0, "lobo_toc"], "Para_despues": [1.8, "lobo_despues"], "Rascarse": [1.6, "lobo_rasca"],
		"Harina": [1.6, "lobo_harina"], "Palillo": [1.6, "lobo_palillo"], "Cuento": [1.5, "lobo_cuento"], "Siesta": [1.2, "lobo_siesta"],
	}
	golpes = {"Hachazo": [0.64, 3.0, "lobo_hachazo"], "Barrido": [0.62, 2.6, "lobo_barrido"]}
	acciones = {
		"sorpresa": ["Alerta", 1.2, 1.9, "lobo_alerta"], "aparece": ["Aparecer", 1.2, 4.2, "lobo_aparece"], "gana": ["Victoria", 1.0, 4.9, "lobo_victoria"],
		"burla": ["Descansar", 1.0, 1.7, "lobo_descansa"], "furia": ["Furia", 1.0, 2.6, "lobo_furia"], "zarpazos": ["Zarpazos", 1.0, 1.45, "lobo_zarpazos"],
		"comerte": ["Comerte", 1.0, 2.9, "lobo_comerte"], "colmillos": ["Colmillos", 1.0, 3.4, "lobo_colmillos"], "piedras": ["Piedras", 1.0, 2.9, "lobo_piedras"],
		"oveja": ["Oveja", 1.0, 3.7, "lobo_oveja"], "aullido": ["Aullido", 1.0, 3.7, "lobo_manada"], "soplare": ["Soplare", 1.0, 8.95, "lobo_soplare"],
	}
	# deja de apuntar, va más lento desde y hasta, a qué velocidad, a cuánto delante cae
	plan = {
		"zarpazos": [0.12, 0.0, 0.30, 0.45, 1.70], "comerte": [1.22, 1.20, 1.74, 0.58, 2.10], "colmillos": [0.70, 0.95, 1.38, 0.75, 0.0],
		"piedras": [0.66, 0.0, 0.0, 1.0, 3.10], "oveja": [1.70, 1.70, 2.12, 0.55, 2.08], "aullido": [0.60, 0.0, 0.0, 1.0, 0.0],
	}
	# distancia mínima, máxima, segundos para repetirlo, qué tan seguido, con qué parte de la vida
	ataques = {
		"zarpazos": [0.0, 3.4, 10.0, 2.4, 1.0], "comerte": [0.0, 4.2, 15.0, 2.0, 1.0], "colmillos": [1.8, 6.6, 14.0, 2.4, 1.0],
		"piedras": [2.4, 6.4, 15.0, 2.2, 1.0], "oveja": [1.6, 5.4, 18.0, 1.8, 0.9], "aullido": [0.0, 7.5, 26.0, 2.0, 0.8], "soplare": [0.0, 7.0, 36.0, 3.0, 0.5],
	}
	furia = "furia"
	tras_furia = "soplare"
	sin_efectos = ["Avanzar", "Caminar", "Guardia"]
	con_velos = ["Aullido", "Colmillos", "Comerte", "Harina", "Siesta", "Soplare", "Toc_toc"]
	voz = {"herido": ["lobo_herido_1", "lobo_herido_2", "lobo_herido_3"], "alerta": [""], "muere": [""]}
	paso_sonido = "lobo_paso"
	suena_muere = "lobo_muere"
	r_muerte = 1.12
	cuanto_cae = 5.25
	rebote = 0.55
	humo = [[0.0, Color(0.92, 0.96, 1.0, 0.0)], [0.15, Color(0.92, 0.96, 1.0, 0.8)], [1.0, Color(0.98, 0.99, 1.0, 0.0)]]


## Trota con el que se le arranca y, si vuelve a su casa o está furioso, va al galope.
func _andar(delta: float) -> void:
	var galopa := _v > (3.9 if corre_con == "Correr" else 4.3)
	corre_con = "Correr" if galopa else "Trotar"
	v_corre = 5.50 if galopa else 3.19
	super(delta)


func _pensar(delta: float) -> void:
	super(delta)
	if m._estado != "ko" and not _estatua and not m.puede_atacar_estados and _efectos != null and _clip == "Aturdido":
		_efectos.visible = true                                # los tres chanchitos muertos de la risa


# ------------------------------------------------------------------ dónde va a caer

func _avisar(accion: String) -> void:
	match accion:
		"zarpazos":
			_marcar(_en(0, 1.50), 1.15, _tarda(accion, 0.12, 0.38))
		"comerte":
			_marcar(_en(0, 2.10), 1.10, _tarda(accion, 1.22, 1.86))
		"colmillos":
			_franja(_en(0, 1.20), _en(0, 5.70), 0.75, _tarda(accion, 0.70, CORRE_HIELO))
		"piedras":
			for p in PIEDRAS:
				_marcar(_en(float(p[1]), float(p[2])), 0.64, float(p[0]) + VUELA_PIEDRA - 0.66)
		"oveja":
			_marcar(_en(0, 2.08), 1.35, _tarda(accion, 1.70, 2.52))
		"aullido":
			for q in MANADA:
				_franja(_en(float(q[1]) * 1.02, -0.2), _en(float(q[1]) * 0.64, 4.9), 0.40, float(q[0]) + 0.42 * CRUZA - 0.60)


# ------------------------------------------------------------------ cada ataque

func _golpes(accion: String, delta: float) -> void:
	match accion:
		"zarpazos":
			_acomodar(0.12, 0.40)
			for i in 2:
				if _pasa([0.38, 0.68][i]):
					_pegar(_en(0, 1.45), 1.05, 0.40)
			if _pasa(1.02):                                    # el portazo
				_sacudir(0.10, 0.2)
				if _pegar(_en(0, 1.55), 1.10, 0.75):
					_empujar(0.25, 1.8, m.global_position)
		"comerte":
			if _pasa(0.80):
				_decir("¡Para verte mejor!", 0.62, true, 1.0)
			if _pasa(1.24):
				_decir("¡Y para COMERTE mejor!", 1.0)
			_acomodar(1.64, 1.86)
			if _pasa(1.86):
				_sacudir(0.18, 0.3)
				if _pegar(_en(0, 2.10), 1.05, 1.90):
					_reventar(_jugador().global_position if _jugador() != null else _en(0, 2.10), 0.9)
		"colmillos":
			_colmillos()
		"piedras":
			_acomodar(0.70, 1.02)
			for i in PIEDRAS.size():
				var p: Array = PIEDRAS[i]
				if _pasa(float(p[0]) + VUELA_PIEDRA):
					_pegar(_en(float(p[1]), float(p[2])), 0.60, 0.85, "piedra%d" % i)
					_sacudir(0.04, 0.12)
		"oveja":
			if _pasa(0.80):
				_decir("Beee…", 0.85, false, 1.1)
			_acomodar(2.12, 2.50)
			var pecho := (esq.global_transform * esq.get_bone_global_pose(_pecho)).origin.y - m.global_position.y
			sube = maxf(0.0, pecho - esq.get_bone_global_rest(_pecho).origin.y * float(m._escala)) if _t > 2.10 and _t < 2.52 else 0.0      # el nombre y la barra saltan con él
			if _pasa(2.52):
				var c := _en(0, 2.08)
				_reventar(c, 1.4)
				_sacudir(0.22, 0.4)
				if _pegar(c, 1.30, 1.35):
					_estado_a("derribado", 0.6, 0.0, c)
		"aullido":
			for i in MANADA.size():
				var u := (_t - float(MANADA[i][0])) / CRUZA
				if u > 0.25 and u < 1.0:
					var c := float(MANADA[i][1])
					if _pegar(_en(c * lerpf(1.15, 0.62, u), lerpf(-2.6, 5.0, u)), 0.60, 0.40, "lobo%d" % i):
						_estado_a("frenado", 1.2, 25.0, m.global_position)
		"furia":
			_encarar()
			if _pasa(0.74):
				_reventar(m.global_position, 1.6)
				_sacudir(0.20, 0.5)
				var j := _jugador()
				if j != null and _plano(j.global_position - m.global_position).length() < 3.4:      # empuja, no daña
					_empujar(0.35, 2.4, m.global_position)
		"soplare":
			_soplare(delta)


## La fila de hielo corre: al que alcanza lo deja congelado hasta que saca el hacha, y ahí revienta con todo lo que quede en la línea.
func _colmillos() -> void:
	if _pasa(1.50):
		_sacudir(0.10, 0.2)
	for i in FILA_HIELO.size():
		if _pasa(CORRE_HIELO + CADA_HIELO * i) and _pegar(_en(0, float(FILA_HIELO[i])), 0.72, 0.35, "hielo"):
			_estado_a("congelado", SACA - _t + 0.06, 0.0, m.global_position)
	if _pasa(SACA):
		_sacudir(0.16, 0.35)
		if _pegar(_en(0, 1.9), 0.80, 1.00, "revienta", _en(0, 4.9)):
			_empujar(0.22, 1.0, m.global_position)
		if _calidad < 2:
			Luz.relampago(_mundo(), _en(0, 4.0) + Vector3.UP * 1.4, brillo, 3.0, 7.0, 0.3)


## Entre un soplido y otro corrige la puntería (el abanico rojo del suelo gira con él); mientras sopla, no.
func _soplare(delta: float) -> void:
	for i in 3:
		var a: Array = APUNTA_SOPLO[i]
		if _pasa(maxf(0.10, float(a[0]))):
			_soplo = _abanico(float(SOPLOS[i][2]), ABRE + 0.05, float(SOPLOS[i][0]) - _t)
		if _t >= float(a[0]) and _t < float(a[1]):
			_seguir(float(a[2]), delta)
			if is_instance_valid(_soplo):
				_soplo.girar(_dir)
	if _pasa(0.44):
		_decir("¡Soplaré!", 1.0)
	if _pasa(1.86):
		_decir("¡Y soplaré!", 1.0)
	if _pasa(3.50):
		_decir("¡Y VOLAR TE HARÉ!", 1.4, true, 1.45)
	for i in 3:
		var s: Array = SOPLOS[i]
		if _pasa(float(s[0])):
			_sacudir([0.05, 0.08, 0.14][i], 0.4)
		if _t < float(s[0]) or _t0 > float(s[1]):
			continue
		var hasta := float(s[2]) * clampf((_t - float(s[0])) / 0.24 + 0.2, 0.0, 1.0)      # el viento va llegando
		if i == 2:                                             # la cabeza de lobo de nieve sale de su boca y crece hasta cerrarse: muerde por donde pasa
			hasta = lerpf(1.9, 5.9, 1.0 - pow(1.0 - clampf((_t - 5.41) / 0.74, 0.0, 1.0), 1.7))
		if _pegar_abanico(hasta, ABRE, float(s[3]), "soplo%d" % i):
			_empujar([0.30, 0.38, 0.55][i], float(s[4]), m.global_position)
			if i < 2:
				_estado_a("frenado", 1.4, 30.0, m.global_position)
			else:
				_estado_a("derribado", 0.9, 0.0, m.global_position)
				_sacudir(0.30, 0.6)
	if _pasa(6.15):
		_reventar(_en(0, 4.9), 2.0)
		_sacudir(0.18, 0.5)
	if _pasa(8.86):                                            # el soplidito de Merienda
		_pegar(_en(0, 7.05), 0.7, 0.01)
