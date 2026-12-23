extends "res://juego3d/combate/criatura_comun.gd"
## Ratón ladrón (105), el primer monstruo que se encuentra ("kit": "raton_ladron" en monstruos.json). Lleva un cascabel de gato de
## cinturón, un farol en la cola y el botín en el saco. Lo común a todos está en criatura_comun.gd; lo suyo:
##   golpe normal   puñalada, tajo doble, le mete la mano al bolsillo o gira con el saco. Es el mismo daño y al mismo ritmo de siempre:
##                  solo cambia el gesto (no roba monedas de verdad)
##   trampa         de vez en cuando, en lugar de un golpe: tira una trampa de queso a los pies y se cierra casi un segundo después. Pega lo
##                  mismo que un golpe y se esquiva dando un paso atrás (el lugar queda marcado)
##   bomba de humo  una vez por pelea, y no siempre, cuando le queda poca vida: desaparece y sale por otro lado. No daña
## Los segundos son los de las animaciones (herramientas/raton_ladron_clips.py); los sonidos, de raton_ladron_sonidos.py --juego.

const TRAMPA_ADELANTE := 0.76        # a cuántos bloques delante suyo cae la trampa
const TRAMPA_CIERRA := 0.98
const TRAMPA_RADIO := 0.85
const HUMO_SALE := 0.47
const HUMO_TAPA := 0.62
const HUMO_FIN := 1.0
const ROJO := Color(1.0, 0.30, 0.18, 0.95)

var _trampa := 6.0                   # segundos de pelea que faltan para la próxima
var _donde := Vector3.ZERO
var _escapo := false


func _init() -> void:
	v_camina = 0.80
	v_corre = 2.36
	gestos = {
		"Olfatear": [3.0, "raton_olfatea"], "Frotar_manos": [2.5, "raton_manos"], "Contar_moneda": [2.5, "raton_moneda"],
		"Limpiar_bigotes": [2.0, "raton_bigotes"], "Vigilar": [2.0, ""], "Risa": [0.8, "raton_risa"], "Voltereta": [0.4, "raton_voltereta"],
	}
	golpes = {
		"Punalada": [0.34, 4.0, "raton_punalada"], "Tajo_doble": [0.31, 3.0, "raton_tajo"], "Robar": [0.40, 1.5, "raton_robar"],
		"Giro_de_saco": [0.52, 1.5, "raton_giro"],
	}
	acciones = {
		"sorpresa": ["Sorpresa", 1.5, 0.78, "raton_alerta"], "aparece": ["Aparecer", 1.15, 0.92, "raton_aparece"],
		"gana": ["Victoria", 1.0, 3.1, "raton_victoria"], "burla": ["Risa", 1.15, 1.85, "raton_risa"],
		"trampa": ["Trampa", 1.0, 1.35, "raton_trampa"], "bomba": ["Bomba_de_humo", 1.0, 9.0, "raton_bomba"],
	}
	con_efectos = ["Sorpresa", "Contar_moneda", "Punalada", "Tajo_doble", "Giro_de_saco", "Trampa", "Robar", "Bomba_de_humo", "Aparecer",
		"Voltereta", "Impacto", "Impacto_fuerte", "Victoria", "Muerte"]
	voz = {"herido": ["raton_herido_1", "raton_herido_2", "raton_herido_3"], "alerta": [""], "muere": ["raton_muere"]}
	paso_sonido = "raton_paso"
	r_muerte = 1.15
	rebote = 0.80


func _vivir(delta: float) -> void:
	if m._estado == "caza":
		_trampa -= delta
	elif m._estado == "paseo" and float(m.vida) >= float(m.vida_max):
		_escapo = false


func _visto(accion: String, _puntos: Array) -> void:
	if accion == "trampa":
		_trampa = randf_range(10.0, 16.0)
	elif accion == "bomba":
		_escapo = true


func _elegir_especial(dist: float) -> bool:
	if not _escapo and float(m.vida) < float(m.vida_max) * 0.4:
		_escapo = true
		if randf() < 0.5:
			return _hacer("bomba")
	if _trampa <= 0.0 and dist > 0.4 and dist < 1.7 and m._alcanza_altura():
		_trampa = randf_range(10.0, 16.0)
		m._enfriamiento = float(m.datos["enfriamiento"]) * float(m.mult_cadencia_estados)      # va en lugar de un golpe
		return _hacer("trampa")
	return false


func _paso(accion: String, delta: float) -> void:
	match accion:
		"trampa":
			if _t < 0.45:
				_mirar_jugador()                           # apunta hasta que la suelta
			if _pasa(0.45):
				_donde = m.global_position + _frente() * TRAMPA_ADELANTE * float(m._escala)
				Luz.marca(_mundo(), Vector3(_donde.x, _suelo(_donde) + 0.05, _donde.z), TRAMPA_RADIO * 0.95, TRAMPA_CIERRA - 0.45, ROJO)
			if _pasa(TRAMPA_CIERRA) and _golpear_zona(_donde, TRAMPA_RADIO):
				golpe_visual(m.victima().global_position)
		"bomba":
			if _pasa(HUMO_SALE):
				_nube(m.global_position + Vector3.UP * 0.35, 16, 1.25 * float(m._escala))
			if _pasa(HUMO_TAPA):
				oculto = true
			if _t >= HUMO_FIN:
				if m.replica and _aguarda(HUMO_FIN, delta):
					return                                 # por dónde sale lo dice el que lo maneja
				m.global_position = _salida()
				_antes = m.global_position
				_mirar_jugador()
				modelo.rotation.y = m._angulo
				_hacer("aparece", 0.0)
				oculto = false


## Por dónde sale del humo: si puede, a la espalda del jugador; si no, donde haya lugar; y si no, donde estaba.
func _salida() -> Vector3:
	var j := _jugador()
	if m.replica:                                          # no llegó el aviso: donde diga la red
		return Vector3(m.destino_red.x, _suelo(m.destino_red), m.destino_red.z)
	if j == null:
		return m.global_position
	var d := _plano(m.global_position - j.global_position)
	var frente := atan2(d.x, d.z)                          # de qué lado estaba
	for k in 14:
		var a := frente + PI + randf_range(-0.5, 0.5) * (1.0 + k * 0.35)
		var p := j.global_position + Vector3(sin(a), 0, cos(a)) * randf_range(1.9, 2.7)
		p.y = _suelo(p)
		if _celda_ok(p, m.global_position) and (k > 7 or absf(p.y - j.global_position.y) < 0.3):      # si puede, al mismo nivel
			return p
	return m.global_position
