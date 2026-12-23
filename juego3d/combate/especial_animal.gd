extends Node
## Ataques especiales de los minijefes de las monturas ("especial" en monstruos.json):
##   salto     (lince salvaje): se agacha, marca el suelo donde va a caer y salta encima del jugador.
##   aullido   (lobo alfa):     bajo el 60 % de vida aúlla: frena a quien esté cerca y entra en furia.
##   embestida (jabalí bravo):  escarba el suelo, marca una franja y embiste en línea recta.
##                              Si choca contra un desnivel o el agua, queda aturdido.
##   picado    (águila de las cumbres): chilla, marca el suelo bajo el jugador y cae en picado desde lo alto.
##   risa      (hiena carroñera): bajo el 70 % de vida se ríe: aterroriza a quien esté cerca y entra en furia.
##   rodar     (armadillo acorazado): se hace bola y rueda en línea recta dejando brasas; si choca, se aturde.
##   caparazon (cangrejo ermitaño): se mete en la caracola, junta agua y revienta en una ola que empuja.
##   acecho    (pantera de la selva): se pega al suelo y se oscurece, se acerca sin ruido y salta encima.
## Lo decide y daña solo el juego que maneja al monstruo; en los de los demás (réplicas) acto_red() hace lo mismo, contra
## ese jugador y sin tocar al que mira. Los desplazamientos son cortos para que el servidor los acepte.
## El monstruo pregunta intentar(dist) en la caza y ocupado() en cada cuadro.

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")

const COLORES := {
	"salto": [Color(0.77, 1.0, 0.34), Color(0.95, 0.85, 0.55), Color(1, 1, 1)],
	"aullido": [Color(1.0, 0.59, 0.16), Color(1.0, 0.82, 0.45), Color(0.85, 0.25, 0.1)],
	"embestida": [Color(1.0, 0.27, 0.18), Color(0.55, 0.4, 0.27), Color(0.75, 0.62, 0.45)],
	"picado": [Color(1.0, 0.75, 0.25), Color(0.55, 0.38, 0.22), Color(1, 1, 1)],
	"risa": [Color(1.0, 0.85, 0.25), Color(0.75, 0.6, 0.35), Color(0.55, 0.15, 0.12)],
	"rodar": [Color(1.0, 0.55, 0.15), Color(1.0, 0.85, 0.45), Color(0.35, 0.3, 0.3)],
	"caparazon": [Color(0.45, 0.85, 1.0), Color(0.85, 0.97, 1.0), Color(0.3, 0.6, 0.85)],
	"acecho": [Color(0.55, 1.0, 0.35), Color(0.12, 0.1, 0.16), Color(0.85, 1.0, 0.7)],
}
const PLUMAS := [Color(0.38, 0.25, 0.16), Color(0.84, 0.64, 0.29), Color(0.27, 0.18, 0.12)]
const POLVO := [Color(0.62, 0.52, 0.38), Color(0.5, 0.42, 0.3), Color(0.74, 0.66, 0.52)]

var m: Node3D = null              # el monstruo (monstruo3d.gd)
var tipo := ""
var _fase := ""                   # "" | aviso | accion | final
var _t := 0.0
var _enfriamiento := 4.0          # el primer especial llega a los pocos segundos de pelear
var _desde := Vector3.ZERO
var _hasta := Vector3.ZERO
var _furia := 0.0
var _aura: Node = null
var _marca: Node = null
var _cada := 0.0


func preparar(monstruo: Node3D, t: String) -> void:
	m = monstruo
	tipo = t


func ocupado() -> bool:
	return _fase != ""


func en_acto() -> bool:
	return _fase != ""


## A quién se lo hace: el jugador de este juego o, si al monstruo lo maneja otro, ese otro.
func _jugador() -> Node3D:
	var j: Node3D = m.victima()
	return j if j != null and is_instance_valid(j) else null


## El juego que lo maneja empezó su especial ("" = se lo cortaron). p: adónde va.
func acto_red(cual: String, p: Array) -> void:
	if _fase != "":
		_cortar()
	if cual != tipo or p.size() < 2:
		return
	_arrancar(Vector3(float(p[0]), _suelo(Vector3(float(p[0]), 0, float(p[1]))), float(p[1])))


## Empieza de verdad (elegido acá, o avisado por el juego que lo maneja), hacia `hasta`.
func _arrancar(hasta: Vector3) -> void:
	match tipo:
		"salto", "picado", "acecho":
			_arrancar_salto(hasta)
		"aullido", "risa":
			_empezar(1.6, 14.0 if tipo == "aullido" else 15.0)
			m.cuadro_forzado = "especial"
			Son.ef("lobo_aullido" if tipo == "aullido" else "animal_hiena", m.global_position, 0.0 if tipo == "aullido" else 2.0, 1.0)
		"embestida", "rodar":
			_arrancar_embestida(hasta)
		"caparazon":
			_empezar(CAPARAZON_ESCONDIDO, 12.0)
			m.cuadro_forzado = "especial"
			Son.ef("animal_cangrejo", m.global_position, 0.0, 0.8)
			_marca = Kit.marca_suelo(_mundo_padre(), m.global_position + Vector3(0, 0.06, 0), RADIO_OLA,
					Color(0.45, 0.85, 1.0, 0.45), CAPARAZON_ESCONDIDO, "circulo", true, 1.0)


## Lo eligió este juego: lo empieza y se lo avisa a los demás. s: segundos en que no se lo puede llevar otro jugador.
func _hacer(hasta: Vector3, s: float) -> bool:
	_arrancar(hasta)
	m.avisar_acto(tipo, s, [hasta.x, hasta.z])
	return true


func _mundo_padre() -> Node:
	return m.get_parent() if m.get_parent() != null else m


func _colores() -> Array:
	return COLORES.get(tipo, COLORES["salto"])


func _process(delta: float) -> void:
	if m == null or not is_instance_valid(m):
		return
	_enfriamiento = maxf(0.0, _enfriamiento - delta)
	_actualizar_furia(delta)
	if _fase == "":
		return
	if m.get("_estado") == "ko":
		_cortar()
		return
	_t += delta
	match tipo:
		"salto": _paso_salto(delta)
		"aullido": _paso_aullido(delta)
		"embestida", "rodar": _paso_embestida(delta)
		"picado", "acecho": _paso_salto(delta)
		"risa": _paso_aullido(delta)
		"caparazon": _paso_caparazon(delta)


## La caza pregunta si conviene el especial ahora. true = empezó (el monstruo no hace nada más).
func intentar(dist: float) -> bool:
	if _fase != "" or _enfriamiento > 0.0 or m.replica or not m.puede_mover_estados or not m.puede_atacar_estados:
		return false
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j):
		return false
	match tipo:
		"salto":
			if dist < 3.5 or dist > 8.0:
				return false
			return _empezar_salto(j)
		"aullido":
			if m.vida > m.vida_max * 0.6 or dist > 7.0:
				return false
			return _hacer(m.global_position, 1.6)
		"embestida", "rodar":
			if dist < 3.0 or dist > 9.0:
				return false
			return _empezar_embestida(j)
		"picado":
			if dist < 2.5 or dist > 9.0:
				return false
			return _empezar_salto(j)
		"acecho":
			if dist < 4.0 or dist > 10.0:
				return false
			return _empezar_salto(j)
		"risa":
			if m.vida > m.vida_max * 0.7 or dist > 7.0:
				return false
			return _hacer(m.global_position, 1.6)
		"caparazon":
			if dist > 4.5:
				return false
			return _hacer(m.global_position, CAPARAZON_ESCONDIDO + 0.5)
	return false


func _empezar(_dur_aviso: float, enfriamiento: float) -> void:
	_fase = "aviso"
	_t = 0.0
	_cada = 0.0
	_enfriamiento = enfriamiento
	_desde = m.global_position


func _cortar() -> void:
	_fase = ""
	m.cuadro_forzado = ""
	_aclarar()
	if m._cuadros.has("especial"):
		(m._cuadros["especial"] as Node3D).rotation = Vector3.ZERO
	if _marca != null and is_instance_valid(_marca):
		_marca.queue_free()
	_marca = null


## ¿Puede pisar esa celda? (ni agua ni lava, sin un escalón más alto que lo que sube caminando)
func _celda_ok(p: Vector3, desde: Vector3) -> bool:
	var mundo = m.mundo
	var c: Vector2i = mundo.celda_de(p)
	if mundo.es_agua_o_lava(c):
		return false
	return absf(float(mundo.superficie(c)) - float(mundo.superficie(mundo.celda_de(desde)))) <= m.SUBE_MAX * 1.5


func _suelo(p: Vector3) -> float:
	return float(m.mundo.superficie(m.mundo.celda_de(p)))


func _plano(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


## true = lo alcanzó. En las réplicas es todo lo que hace: el daño y los estados los recibe en su juego.
func _golpear_zona(centro: Vector3, r: float, mult: float, estado := "", s := 0.0, valor := 0.0) -> bool:
	var j := _jugador()
	if j == null or j.get("ko") == true:
		return false
	if _plano(j.global_position - centro).length() > r or absf(j.global_position.y - centro.y) > 2.2:
		return false
	if m.replica:
		return true
	if m.fallo_estados > 0.0 and randf() < m.fallo_estados:
		return false
	var base: float = float(m.datos["ataque"]) * mult * m.mult_danio_estados
	if j.has_method("recibir_danio"):
		j.recibir_danio(int(round(randf_range(base * 0.9, base * 1.1))), m)
	if estado != "":
		var e := Estados.de(j)
		if e != null:
			e.aplicar(estado, s, valor, centro, m)
	return true


# ------------------------------------------------------------------ lince: salto

const SALTO_MAX := 5.5
const AVISO_SALTO := 0.85
const VUELO := 0.55
const RADIO_CAIDA := 1.9

## Lo que cambia del salto en cada uno: alcance, aviso, vuelo, altura del arco, radio, daño y estado al caer.
const SALTOS := {
	"salto": {"max": SALTO_MAX, "aviso": AVISO_SALTO, "vuelo": VUELO, "alto": 2.2, "radio": RADIO_CAIDA, "mult": 1.5,
		"estado": "derribado", "s": 0.7, "sonido": "lince_rugido", "pose_aviso": "carga", "pose_vuelo": "especial"},
	"picado": {"max": 7.0, "aviso": 1.0, "vuelo": 0.7, "alto": 5.0, "radio": 2.1, "mult": 1.7,
		"estado": "derribado", "s": 0.8, "sonido": "animal_aguila", "pose_aviso": "golpe", "pose_vuelo": "especial"},
	"acecho": {"max": 5.0, "aviso": 1.4, "vuelo": 0.45, "alto": 1.6, "radio": 1.8, "mult": 1.9,
		"estado": "debilitado", "s": 4.0, "sonido": "", "pose_aviso": "especial", "pose_vuelo": "golpe"},
}

func _salto() -> Dictionary:
	return SALTOS.get(tipo, SALTOS["salto"])


func _empezar_salto(j: Node3D) -> bool:
	var S := _salto()
	var d := _plano(j.global_position - m.global_position)
	var hasta := m.global_position + d.normalized() * minf(d.length(), float(S["max"]))
	if not _celda_ok(hasta, m.global_position) or _plano(hasta - m.origen).length() > m.LARGO_CORREA:
		return false
	return _hacer(Vector3(hasta.x, _suelo(hasta), hasta.z), float(S["aviso"]) + float(S["vuelo"]) + 0.4)


func _arrancar_salto(hasta: Vector3) -> void:
	var S := _salto()
	_empezar(float(S["aviso"]), 9.0 if tipo == "salto" else 11.0)
	_hasta = hasta
	m.cuadro_forzado = str(S["pose_aviso"])
	m._mirar(_plano(hasta - m.global_position))
	if str(S["sonido"]) != "":
		Son.ef(str(S["sonido"]), m.global_position, 1.0)
	var col: Color = _colores()[0]
	if tipo != "acecho":                     # la pantera no avisa: solo se le ven los ojos
		_marca = Kit.marca_suelo(_mundo_padre(), _hasta + Vector3(0, 0.06, 0), float(S["radio"]), Color(col, 0.5),
				float(S["aviso"]) + float(S["vuelo"]), "circulo", true, 1.2)
	else:
		_oscurecer()


func _paso_salto(delta: float) -> void:
	var S := _salto()
	match _fase:
		"aviso":
			if tipo == "acecho":
				# se arrastra pegada al suelo hacia el jugador, despacio (y el salto sale desde más cerca)
				var j := _jugador()
				if j != null:
					var d := _plano(j.global_position - m.global_position)
					var nueva := m.global_position + d.normalized() * minf(d.length() - 2.0, 1.2 * delta) if d.length() > 2.5 else m.global_position
					if nueva != m.global_position and _celda_ok(nueva, m.global_position) and _plano(nueva - m.origen).length() < m.LARGO_CORREA:
						m.global_position = Vector3(nueva.x, _suelo(nueva), nueva.z)
						_desde = m.global_position
					var h := m.global_position + d.normalized() * minf(d.length(), float(S["max"]))
					if _celda_ok(h, m.global_position):
						_hasta = Vector3(h.x, _suelo(h), h.z)
			elif tipo == "picado":
				# sube aleteando antes de caer
				m._modelo.position.y = minf(_t / float(S["aviso"]), 1.0) * 1.2 + sin(_t * 18.0) * 0.08
				_cada -= delta
				if _cada <= 0.0 and m.calidad_actual < 3:
					_cada = 0.2
					Kit.estallido(_mundo_padre(), m.global_position + Vector3(0, 0.3, 0), POLVO, 6, 2.0, 0.4, 0.14, 4.0, 0.3)
			m._mirar(_hasta - m.global_position)
			# se agacha y menea la cola: tiembla un poco mientras apunta
			if not m.replica or _t > 0.3:                         # (las réplicas primero se deslizan hasta su lugar: monstruo3d._ir_a)
				m._modelo.position.x = sin(_t * 70.0) * 0.03
			if _t >= float(S["aviso"]):
				_fase = "accion"
				_t = 0.0
				m.cuadro_forzado = str(S["pose_vuelo"])
				Son.ef("salto" if tipo != "picado" else "aleteo", m.global_position, -2.0, 0.8)
				if tipo == "acecho":
					Son.ef("animal_pantera", m.global_position, 2.0, 1.1)
				Kit.estallido(_mundo_padre(), _desde + Vector3(0, 0.2, 0), POLVO, 12, 2.5, 0.45, 0.16, 6.0, 0.4, true)
		"accion":
			var vuelo := float(S["vuelo"])
			var f := clampf(_t / vuelo, 0.0, 1.0)
			var p := _desde.lerp(_hasta, f)
			var arco := sin(PI * f) if tipo != "picado" else (1.0 - f * f) * (1.0 + 0.3 * sin(PI * f))   # el picado cae de lo alto
			p.y = lerpf(_desde.y, _hasta.y, f) + arco * float(S["alto"])
			m.global_position = p
			_cada -= delta
			if _cada <= 0.0 and m.calidad_actual < 3:
				_cada = 0.07
				_sombra(Color(_colores()[0], 0.45), 0.35)
				if tipo == "picado":
					Kit.estallido(_mundo_padre(), m.global_position + Vector3(0, 0.8, 0), PLUMAS, 3, 1.5, 0.8, 0.12, 1.5, 0.2)
			if f >= 1.0:
				_fase = "final"
				_t = 0.0
				m.cuadro_forzado = "golpe"
				_aterrizar()
		"final":
			if _t >= 0.4:
				_cortar()


func _aterrizar() -> void:
	var S := _salto()
	var padre := _mundo_padre()
	var c := _colores()
	var r := float(S["radio"])
	_aclarar()
	Son.ef("aterrizar", _hasta, 0.0, 0.7)
	Son.ef("impacto_contundente", _hasta, -2.0, 0.9 if tipo != "picado" else 0.7)
	Kit.anillo(padre, _hasta, 0.4, r + 0.4, POLVO, 0.45, 26, 0.22, 1, 0.15)
	Kit.estallido(padre, _hasta + Vector3(0, 0.3, 0), POLVO + [c[0]], 22, 4.0, 0.55, 0.17, 9.0, 0.6)
	if tipo == "picado":
		Kit.estallido(padre, _hasta + Vector3(0, 0.6, 0), PLUMAS, 18, 3.0, 1.0, 0.13, 2.0, 0.4)
	if m.calidad_actual < 2:
		Kit.destello(padre, _hasta + Vector3(0, 0.4, 0), c[0], 2.2, 0.2)
	if _golpear_zona(_hasta, r, float(S["mult"]), str(S["estado"]), float(S["s"]), 25.0):
		Kit.corte_arco(padre, m.victima().global_position, m._adelante(), 0.9, -0.9, 0.9, c, 0.3, 1.0, 3, 0.15, 0.6)


## Copia del modelo que se apaga en el lugar (estela de velocidad).
func _sombra(color: Color, dur: float) -> void:
	var s := Kit.silueta(m._modelo, color)
	var a := Kit.animado(_mundo_padre(), m._modelo.global_position, dur)
	a.add_child(s)
	a.global_transform = m._modelo.global_transform
	var mat: StandardMaterial3D = s.get_meta("material")
	a.paso = func(_n: Node3D, f: float, _dt: float) -> void:
		mat.albedo_color.a = color.a * (1.0 - f)


# ------------------------------------------------------------------ lobo: aullido y furia

const RADIO_AULLIDO := 5.5
const FURIA := 8.0

func _paso_aullido(delta: float) -> void:
	_cada -= delta
	var c := _colores()
	var padre := _mundo_padre()
	if _fase == "aviso":
		if _cada <= 0.0:
			_cada = 0.3
			# ondas del aullido que salen de la cabeza
			Kit.anillo(padre, m.global_position + m._adelante() * 0.5, 0.4, 2.6, [Color(c[0], 0.7), Color(c[1], 0.6)], 0.6, 24,
					0.16, 1, float(m.datos.get("alto", 2.0)) * 0.85, 0.25)
		if tipo == "risa":
			m._modelo.position.y = absf(sin(_t * 22.0)) * 0.12         # se sacude de la risa
		if _t >= 0.6:
			_fase = "accion"
			Kit.anillo(padre, m.global_position, 0.4, RADIO_AULLIDO + 0.5, c, 0.6, 36, 0.24, 2, 0.2)
			if tipo == "risa":
				if _golpear_zona(m.global_position, RADIO_AULLIDO, 0.3, "aterrorizado", 1.5):
					Kit.texto(padre, m.victima().global_position + Vector3(0, 2.4, 0), "¡Aterrado!", c[0], 40, 0.8)
			elif _golpear_zona(m.global_position, RADIO_AULLIDO, 0.4, "frenado", 3.0, 35.0):
				Kit.texto(padre, m.victima().global_position + Vector3(0, 2.4, 0), "¡Frenado!", c[1], 40, 0.8)
			_entrar_en_furia()
	elif _fase == "accion" and _t >= 1.6:
		_cortar()


func _entrar_en_furia() -> void:
	_furia = FURIA if tipo != "risa" else 6.0
	m.mult_furia = 1.35 if tipo != "risa" else 1.25
	if m._mat != null:
		m._mat.set_shader_parameter("luz_calida", Color(1.4, 0.78, 0.6))   # se enciende de rojo
	if m.calidad_actual < 3:
		_aura = Kit.aura(m, [Color(1.0, 0.3, 0.12, 0.8), Color(1.0, 0.6, 0.2, 0.7), Color(0.6, 0.1, 0.05, 0.7)], FURIA,
				float(m.radio) * 0.9, float(m.datos.get("alto", 2.0)) * m._escala, 0.05, 0.12)


func _actualizar_furia(delta: float) -> void:
	if _furia <= 0.0:
		return
	_furia -= delta
	if _furia <= 0.0 or m.get("_estado") == "ko":
		_furia = 0.0
		m.mult_furia = 1.0
		if m._mat != null:
			m._mat.set_shader_parameter("luz_calida", Color(1.12, 0.96, 0.78))   # valor del shader
		if _aura != null and is_instance_valid(_aura):
			_aura.queue_free()
		_aura = null


# ------------------------------------------------------------------ jabalí: embestida

const EMBESTIDA_MAX := 4.6
const AVISO_EMBESTIDA := 1.0
const RAPIDEZ_EMBESTIDA := 7.5
const ANCHO := 1.3

func _empezar_embestida(j: Node3D) -> bool:
	var d := _plano(j.global_position - m.global_position)
	if d.length() < 0.1:
		return false
	return _hacer(m.global_position + d.normalized() * (EMBESTIDA_MAX if tipo == "embestida" else 6.0), 2.4)


func _arrancar_embestida(hasta: Vector3) -> void:
	var d := _plano(hasta - m.global_position)
	_empezar(AVISO_EMBESTIDA, 10.0)
	_hasta = hasta
	m.cuadro_forzado = "carga"
	m._mirar(d)
	Son.ef("jabali_bufido" if tipo == "embestida" else "animal_armadillo", m.global_position)
	var medio := m.global_position.lerp(_hasta, 0.5)
	_marca = Kit.marca_suelo(_mundo_padre(), Vector3(medio.x, m.global_position.y + 0.06, medio.z), EMBESTIDA_MAX * 0.5,
			Color(1.0, 0.27, 0.18, 0.45), AVISO_EMBESTIDA + 0.2, "cuadro", true, 0.0)
	if _marca != null:
		_marca.rotation.y = atan2(d.x, d.z)
		_marca.scale = Vector3(ANCHO / EMBESTIDA_MAX * 2.0, 1, 1)


func _paso_embestida(delta: float) -> void:
	var padre := _mundo_padre()
	match _fase:
		"aviso":
			m._mirar(_hasta - m.global_position)
			_cada -= delta
			if _cada <= 0.0:
				_cada = 0.25
				var pata: Vector3 = m.global_position + m._adelante() * float(m.radio) * 0.7
				Kit.estallido(padre, pata + Vector3(0, 0.1, 0), POLVO, 6, 1.8, 0.4, 0.14, 7.0, 0.5)
				Son.ef("paso_piedra_%d" % (1 + randi() % 3), pata, -4.0, 0.7)
			# escarba: alterna la pata levantada con la de pie (el armadillo se va enrollando)
			if tipo == "embestida":
				m.cuadro_forzado = "carga" if fmod(_t, 0.5) < 0.25 else "quieto"
			else:
				m.cuadro_forzado = "carga" if _t < AVISO_EMBESTIDA * 0.5 else "especial"
			if _t >= AVISO_EMBESTIDA:
				_fase = "accion"
				_t = 0.0
				m.cuadro_forzado = "especial"
				Son.ef("hab_carrera", m.global_position, -2.0, 0.7)
		"accion":
			var paso := _plano(_hasta - m.global_position)
			var avance := (RAPIDEZ_EMBESTIDA if tipo == "embestida" else 8.5) * delta
			if tipo == "rodar" and m._cuadros.has("especial"):           # la bola gira hacia adelante
				(m._cuadros["especial"] as Node3D).rotation.x += avance / maxf(0.4, float(m.radio) * 0.8)
			var nueva := m.global_position + paso.normalized() * minf(avance, paso.length())
			if not _celda_ok(nueva, m.global_position) or _plano(nueva - m.origen).length() > m.LARGO_CORREA:
				_chocar()
				return
			m.global_position = Vector3(nueva.x, lerpf(m.global_position.y, _suelo(nueva), clampf(12.0 * delta, 0.0, 1.0)), nueva.z)
			_cada -= delta
			if _cada <= 0.0:
				_cada = 0.06
				Kit.estallido(padre, m.global_position + Vector3(0, 0.15, 0), POLVO, 4, 1.2, 0.5, 0.18, 3.0, 0.4)
				if tipo == "rodar" and m.calidad_actual < 3:            # brasas de las grietas de lava
					Kit.estallido(padre, m.global_position + Vector3(0, 0.3, 0), [_colores()[0], _colores()[1]], 3, 1.6, 0.6, 0.1, 4.0, 0.5)
			if _golpear_zona(m.global_position + m._adelante() * float(m.radio) * 0.6, ANCHO, 1.6 if tipo == "embestida" else 1.7,
					"empujado" if tipo == "embestida" else "derribado", 0.35 if tipo == "embestida" else 0.6, 3.0):
				var c := _colores()
				Son.ef("impacto_contundente", m.global_position, 0.0, 0.8)
				Kit.estallido(padre, m.victima().global_position + Vector3(0, 1, 0), c + POLVO, 16, 4.0, 0.4, 0.16, 6.0)
				_fase = "final"
				_t = 0.0
				m.cuadro_forzado = "golpe"
				return
			if paso.length() <= avance + 0.01:
				_fase = "final"
				_t = 0.0
				m.cuadro_forzado = "quieto"
		"final":
			if _t >= 0.45:
				_cortar()


## Se dio contra un desnivel o el agua: se aturde 1,5 s (estrellitas del estado).
func _chocar() -> void:
	var padre := _mundo_padre()
	Son.ef("impacto_contundente", m.global_position, 0.0, 0.6)
	Kit.estallido(padre, m.global_position + m._adelante() * float(m.radio) + Vector3(0, 0.5, 0), POLVO, 18, 3.5, 0.5, 0.18, 8.0)
	_cortar()
	var e := Estados.de(m)
	if e != null:
		e.aplicar("aturdido", 1.5)


# ------------------------------------------------------------------ cangrejo: caparazón y ola

const CAPARAZON_ESCONDIDO := 1.5
const RADIO_OLA := 3.6

func _paso_caparazon(delta: float) -> void:
	var padre := _mundo_padre()
	var c := _colores()
	_cada -= delta
	match _fase:
		"aviso":
			# metido en la caracola: tiembla y el agua sube a su alrededor
			if not m.replica or _t > 0.3:
				m._modelo.position.x = sin(_t * 50.0) * 0.04 * (_t / CAPARAZON_ESCONDIDO)
			if _cada <= 0.0 and m.calidad_actual < 3:
				_cada = 0.12
				Kit.chispas_suben(padre, m.global_position, [c[0], c[1]], 5, float(m.radio), 1.4, 0.6)
			if _t >= CAPARAZON_ESCONDIDO:
				_fase = "accion"
				_t = 0.0
				m.cuadro_forzado = "golpe"
				Son.ef("chapuzon", m.global_position, 2.0, 0.7)
				Son.ef("hab_agua", m.global_position, 0.0, 0.8)
				Kit.anillo(padre, m.global_position, 0.6, RADIO_OLA + 0.6, c, 0.6, 40, 0.26, 2, 0.2)
				Kit.estallido(padre, m.global_position + Vector3(0, 0.8, 0), c, 30, 5.0, 0.7, 0.16, 9.0, 0.5)
				if m.calidad_actual < 2:
					Kit.destello(padre, m.global_position + Vector3(0, 0.6, 0), c[1], 2.8, 0.25)
				_golpear_zona(m.global_position, RADIO_OLA, 1.4, "empujado", 0.4, 4.0)
		"accion":
			if _t >= 0.5:
				_cortar()


# ------------------------------------------------------------------ pantera: se oscurece al acechar

func _oscurecer() -> void:
	if m._mat != null:
		m._mat.set_shader_parameter("luz_calida", Color(0.45, 0.45, 0.55))


func _aclarar() -> void:
	if tipo == "acecho" and m._mat != null and _furia <= 0.0:
		m._mat.set_shader_parameter("luz_calida", Color(1.12, 0.96, 0.78))   # valor del shader


# ------------------------------------------------------------------ golpe normal de cada uno

## Lo llama el monstruo cuando su golpe normal alcanza al jugador.
func golpe_visual(objetivo: Vector3) -> void:
	if m.calidad_actual >= 3:
		return
	var padre := _mundo_padre()
	var c := _colores()
	var dir: Vector3 = m._adelante()
	match tipo:
		"salto":        # zarpazo: tres arañazos cruzados
			Son.ef("hab_garras", objetivo, -4.0, 0.85)
			for i in 3:
				Kit.corte_arco(padre, objetivo, dir, 0.75 + i * 0.12, -0.95, 0.95, [c[2], c[0]], 0.26, 0.7 + i * 0.25, 2, 0.12, 0.9)
		"aullido":      # mordisco: dos arcos que se cierran
			Son.ef("impacto_corte", objetivo, -3.0, 0.7)
			Kit.corte_arco(padre, objetivo, dir, 0.7, -1.2, 1.2, [Color(1, 1, 1), c[1]], 0.22, 1.35, 2, 0.13, 0.0)
			Kit.corte_arco(padre, objetivo, dir, 0.7, 1.95, 4.35, [Color(1, 1, 1), c[1]], 0.22, 0.75, 2, 0.13, 0.0)
		"embestida":    # cornada de colmillos con polvo
			Son.ef("impacto_contundente", objetivo, -4.0, 0.9)
			Kit.estallido(padre, objetivo + Vector3(0, 0.3, 0), POLVO, 10, 2.5, 0.4, 0.15, 7.0, 0.6)
			Kit.corte_arco(padre, objetivo, dir, 0.8, -0.7, 0.7, [Color(1, 0.97, 0.85), c[0]], 0.25, 0.6, 3, 0.14, -1.2)
		"picado":       # garras de rapaz: dos tajos de arriba abajo y plumas
			Son.ef("hab_garras", objetivo, -4.0, 1.1)
			for i in 2:
				Kit.corte_arco(padre, objetivo, dir, 0.7 + i * 0.15, -0.8, 0.8, [c[2], c[0]], 0.24, 0.9 + i * 0.3, 2, 0.12, 1.4)
			Kit.estallido(padre, objetivo + Vector3(0, 0.8, 0), PLUMAS, 6, 1.5, 0.7, 0.12, 2.0, 0.3)
		"risa":         # mordisco sucio de hiena
			Son.ef("impacto_corte", objetivo, -3.0, 0.8)
			Kit.corte_arco(padre, objetivo, dir, 0.7, -1.2, 1.2, [Color(1, 0.95, 0.8), c[0]], 0.22, 1.35, 2, 0.13, 0.0)
			Kit.corte_arco(padre, objetivo, dir, 0.7, 1.95, 4.35, [Color(1, 0.95, 0.8), c[0]], 0.22, 0.75, 2, 0.13, 0.0)
		"rodar":        # zarpazo de garras de excavar con chispas
			Son.ef("hab_garras", objetivo, -4.0, 0.7)
			Kit.corte_arco(padre, objetivo, dir, 0.8, -0.9, 0.9, [c[1], c[0]], 0.26, 0.8, 3, 0.14, 0.4)
			Kit.estallido(padre, objetivo + Vector3(0, 0.4, 0), [c[0], c[1]], 8, 2.2, 0.4, 0.1, 6.0, 0.4)
		"caparazon":    # tenazazo con salpicadura
			Son.ef("impacto_contundente", objetivo, -3.0, 1.1)
			Kit.corte_arco(padre, objetivo, dir, 0.75, -0.6, 0.6, [Color(1, 0.5, 0.3), c[1]], 0.28, 0.7, 3, 0.15, -1.4)
			Kit.estallido(padre, objetivo + Vector3(0, 0.5, 0), c, 10, 2.5, 0.5, 0.13, 7.0, 0.5)
		"acecho":       # zarpazo de felino: tres arañazos
			Son.ef("hab_garras", objetivo, -4.0, 0.95)
			for i in 3:
				Kit.corte_arco(padre, objetivo, dir, 0.75 + i * 0.12, -0.95, 0.95, [c[2], c[0]], 0.26, 0.7 + i * 0.25, 2, 0.12, 0.9)
