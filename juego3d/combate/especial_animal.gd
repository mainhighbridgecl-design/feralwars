extends Node
## Ataques especiales de los minijefes de las monturas ("especial" en monstruos.json):
##   salto     (lince salvaje): se agacha, marca el suelo donde va a caer y salta encima del jugador.
##   aullido   (lobo alfa):     bajo el 60 % de vida aúlla: frena a quien esté cerca y entra en furia.
##   embestida (jabalí bravo):  escarba el suelo, marca una franja y embiste en línea recta.
##                              Si choca contra un desnivel o el agua, queda aturdido.
## Solo corre en el cliente que maneja al monstruo (no en las réplicas). Los desplazamientos son cortos
## (≤ velocidad × 1.8 bloques) para que el servidor los acepte en un segundo como mucho.
## El monstruo pregunta intentar(dist) en la caza y ocupado() en cada cuadro.

const Estados := preload("res://juego3d/habilidades/estados.gd")
const Son := preload("res://juego3d/audio/son.gd")

const COLORES := {
	"salto": [Color(0.77, 1.0, 0.34), Color(0.95, 0.85, 0.55), Color(1, 1, 1)],
	"aullido": [Color(1.0, 0.59, 0.16), Color(1.0, 0.82, 0.45), Color(0.85, 0.25, 0.1)],
	"embestida": [Color(1.0, 0.27, 0.18), Color(0.55, 0.4, 0.27), Color(0.75, 0.62, 0.45)],
}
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
	if m.get("_estado") == "ko" or m.replica:
		_cortar()
		return
	_t += delta
	match tipo:
		"salto": _paso_salto(delta)
		"aullido": _paso_aullido(delta)
		"embestida": _paso_embestida(delta)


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
			_empezar(1.6, 14.0)
			m.cuadro_forzado = "especial"
			Son.ef("lobo_aullido", m.global_position, 0.0, 1.0)
			return true
		"embestida":
			if dist < 3.0 or dist > 9.0:
				return false
			return _empezar_embestida(j)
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


func _golpear_zona(centro: Vector3, r: float, mult: float, estado := "", s := 0.0, valor := 0.0) -> bool:
	var j: Node3D = m.jugador
	if j == null or not is_instance_valid(j) or j.get("ko") == true:
		return false
	if _plano(j.global_position - centro).length() > r or absf(j.global_position.y - centro.y) > 2.2:
		return false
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

func _empezar_salto(j: Node3D) -> bool:
	var d := _plano(j.global_position - m.global_position)
	var hasta := m.global_position + d.normalized() * minf(d.length(), SALTO_MAX)
	if not _celda_ok(hasta, m.global_position) or _plano(hasta - m.origen).length() > m.LARGO_CORREA:
		return false
	_empezar(AVISO_SALTO, 9.0)
	_hasta = Vector3(hasta.x, _suelo(hasta), hasta.z)
	m.cuadro_forzado = "carga"
	m._mirar(d)
	Son.ef("lince_rugido", m.global_position)
	_marca = Kit.marca_suelo(_mundo_padre(), _hasta + Vector3(0, 0.06, 0), RADIO_CAIDA, Color(0.77, 1.0, 0.34, 0.5),
			AVISO_SALTO + VUELO, "circulo", true, 1.2)
	return true


func _paso_salto(delta: float) -> void:
	match _fase:
		"aviso":
			m._mirar(_hasta - m.global_position)
			# se agacha y menea la cola: tiembla un poco mientras apunta
			m._modelo.position.x = sin(_t * 70.0) * 0.03
			if _t >= AVISO_SALTO:
				_fase = "accion"
				_t = 0.0
				m.cuadro_forzado = "especial"
				Son.ef("salto", m.global_position, -2.0, 0.8)
				Kit.estallido(_mundo_padre(), _desde + Vector3(0, 0.2, 0), POLVO, 12, 2.5, 0.45, 0.16, 6.0, 0.4, true)
		"accion":
			var f := clampf(_t / VUELO, 0.0, 1.0)
			var p := _desde.lerp(_hasta, f)
			p.y = lerpf(_desde.y, _hasta.y, f) + sin(PI * f) * 2.2
			m.global_position = p
			_cada -= delta
			if _cada <= 0.0 and m.calidad_actual < 3:
				_cada = 0.07
				_sombra(Color(0.77, 1.0, 0.34, 0.45), 0.35)
			if f >= 1.0:
				_fase = "final"
				_t = 0.0
				m.cuadro_forzado = "golpe"
				_aterrizar()
		"final":
			if _t >= 0.4:
				_cortar()


func _aterrizar() -> void:
	var padre := _mundo_padre()
	var c := _colores()
	Son.ef("aterrizar", _hasta, 0.0, 0.7)
	Son.ef("impacto_contundente", _hasta, -2.0, 0.9)
	Kit.anillo(padre, _hasta, 0.4, RADIO_CAIDA + 0.4, POLVO, 0.45, 26, 0.22, 1, 0.15)
	Kit.estallido(padre, _hasta + Vector3(0, 0.3, 0), POLVO + [c[0]], 22, 4.0, 0.55, 0.17, 9.0, 0.6)
	if m.calidad_actual < 2:
		Kit.destello(padre, _hasta + Vector3(0, 0.4, 0), c[0], 2.2, 0.2)
	if _golpear_zona(_hasta, RADIO_CAIDA, 1.5, "derribado", 0.7):
		Kit.corte_arco(padre, m.jugador.global_position, m._adelante(), 0.9, -0.9, 0.9, c, 0.3, 1.0, 3, 0.15, 0.6)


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
		if _t >= 0.6:
			_fase = "accion"
			Kit.anillo(padre, m.global_position, 0.4, RADIO_AULLIDO + 0.5, c, 0.6, 36, 0.24, 2, 0.2)
			if _golpear_zona(m.global_position, RADIO_AULLIDO, 0.4, "frenado", 3.0, 35.0):
				Kit.texto(padre, m.jugador.global_position + Vector3(0, 2.4, 0), "¡Frenado!", c[1], 40, 0.8)
			_entrar_en_furia()
	elif _fase == "accion" and _t >= 1.6:
		_cortar()


func _entrar_en_furia() -> void:
	_furia = FURIA
	m.mult_furia = 1.35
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
	_empezar(AVISO_EMBESTIDA, 10.0)
	_hasta = m.global_position + d.normalized() * EMBESTIDA_MAX
	m.cuadro_forzado = "carga"
	m._mirar(d)
	Son.ef("jabali_bufido", m.global_position)
	var medio := m.global_position.lerp(_hasta, 0.5)
	_marca = Kit.marca_suelo(_mundo_padre(), Vector3(medio.x, m.global_position.y + 0.06, medio.z), EMBESTIDA_MAX * 0.5,
			Color(1.0, 0.27, 0.18, 0.45), AVISO_EMBESTIDA + 0.2, "cuadro", true, 0.0)
	if _marca != null:
		_marca.rotation.y = atan2(d.x, d.z)
		_marca.scale = Vector3(ANCHO / EMBESTIDA_MAX * 2.0, 1, 1)
	return true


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
			# escarba: alterna la pata levantada con la de pie
			m.cuadro_forzado = "carga" if fmod(_t, 0.5) < 0.25 else "quieto"
			if _t >= AVISO_EMBESTIDA:
				_fase = "accion"
				_t = 0.0
				m.cuadro_forzado = "especial"
				Son.ef("hab_carrera", m.global_position, -2.0, 0.7)
		"accion":
			var paso := _plano(_hasta - m.global_position)
			var avance := RAPIDEZ_EMBESTIDA * delta
			var nueva := m.global_position + paso.normalized() * minf(avance, paso.length())
			if not _celda_ok(nueva, m.global_position) or _plano(nueva - m.origen).length() > m.LARGO_CORREA:
				_chocar()
				return
			m.global_position = Vector3(nueva.x, lerpf(m.global_position.y, _suelo(nueva), clampf(12.0 * delta, 0.0, 1.0)), nueva.z)
			_cada -= delta
			if _cada <= 0.0:
				_cada = 0.06
				Kit.estallido(padre, m.global_position + Vector3(0, 0.15, 0), POLVO, 4, 1.2, 0.5, 0.18, 3.0, 0.4)
			if _golpear_zona(m.global_position + m._adelante() * float(m.radio) * 0.6, ANCHO, 1.6, "empujado", 0.35, 3.0):
				var c := _colores()
				Son.ef("impacto_contundente", m.global_position, 0.0, 0.8)
				Kit.estallido(padre, m.jugador.global_position + Vector3(0, 1, 0), c + POLVO, 16, 4.0, 0.4, 0.16, 6.0)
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
