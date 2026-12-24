extends "res://juego3d/combate/criatura_comun.gd"
## Cabra montañista (Nv 17, Picos del Aullido; "kit": "cabra_montes" en monstruos.json). Se quebró un cuerno en su primera cumbre y se
## amarró un piolet; lleva gafas de glaciar, bufanda, cuerda en bandolera y una mochila con catalejo, banderita y una pica con gorrito.
## Lo común a todos está en criatura_comun.gd; lo suyo:
##   golpe normal   cabezazo con los cuernos o gancho con el piolet. Es el mismo daño y al mismo ritmo de siempre: solo cambia el gesto
##   garfio         de vez en cuando, en lugar de un golpe, si estás a unos dos bloques: revolea la cuerda y tira el garfio adonde quedó
##                  marcado en rojo. Si te alcanza pega lo mismo que un golpe, te aturde 0,8 s y te acerca un bloque de dos tirones. Se
##                  esquiva saliendo de la marca (hay 0,65 s)
##   salto          de vez en cuando, en lugar de un golpe: se baja las gafas (el aviso), salta altísimo y cae donde quedó marcado en rojo
##                  (más de un segundo antes). Pega lo mismo que un golpe; no aturde ni empuja
## Ningún ataque encierra al jugador: lo único que lo retiene es el aturdido corto del garfio, con la marca antes, y se suelta solo.
## Los segundos son los de las animaciones (herramientas/cabra_clips.py); los sonidos, de cabra_sonido.py --juego.

const GARFIO_APUNTA := 0.45          # hasta cuándo te sigue con la mirada; desde ahí queda la marca
const GARFIO_CAE := 1.10             # el garfio llega a la marca
const GARFIO_LEJOS := 2.10           # a cuántos bloques delante suyo cae (GARFIO_A en cabra_clips.py)
const GARFIO_RADIO := 0.80
const GARFIO_TIRONES := [1.40, 1.85]
const ATURDE := 0.8                  # segundos de aturdido si te engancha
const SALTO_APUNTA := 0.30
const SALTO_SUBE := 0.58             # despega
const SALTO_CAE := 1.38              # cae en la marca
const SALTO_LEJOS := 1.55            # MARCA_S en cabra_clips.py
const SALTO_RADIO := 0.95
const SALTO_ALTO := 1.20
const ROJO := Color(1.0, 0.30, 0.18, 0.95)

var _garfio := 5.0                   # segundos de pelea que faltan para el próximo
var _salto := 9.0
var _donde := Vector3.ZERO
var _enganchado := false


func _init() -> void:
	v_camina = 0.86
	v_corre = 3.3
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Catalejo": [3.0, "cabra_catalejo"], "Cumbre": [1.5, "cabra_cumbre"], "Frio": [2.5, "cabra_frio"], "Brujula": [2.5, "cabra_brujula"],
	}
	golpes = {"Cabezazo": [0.47, 2.0, "cabra_cabezazo"], "Gancho": [0.55, 1.5, "cabra_gancho"]}
	acciones = {
		"sorpresa": ["Te_vio", 1.3, 0.95, "cabra_alerta"], "gana": ["Baila", 1.0, 3.4, "cabra_victoria"],
		"burla": ["Cumbre", 1.2, 2.6, "cabra_burla"], "garfio": ["Garfio", 1.0, 2.45, "cabra_garfio"],
		"salto": ["Salto_cumbre", 1.0, 2.55, "cabra_salto"],
	}
	con_efectos = ["Te_vio", "Cumbre", "Frio", "Garfio", "Salto_cumbre", "Impacto", "Impacto_fuerte", "Baila", "Muerte"]
	voz = {"herido": ["cabra_herido_1", "cabra_herido_2", "cabra_herido_3"], "alerta": [""], "muere": ["cabra_muere"]}
	paso_sonido = "cabra_paso"
	rebote = 0.80


func _vivir(delta: float) -> void:
	if m._estado == "caza":
		_garfio -= delta
		_salto -= delta
	if _nombre != "salto":
		sube = 0.0


func _visto(accion: String, _puntos: Array) -> void:
	if accion == "garfio":
		_garfio = randf_range(10.0, 15.0)
	elif accion == "salto":
		_salto = randf_range(12.0, 18.0)


func _elegir_especial(dist: float) -> bool:
	if not m._alcanza_altura():
		return false
	var usa := ""
	if _salto <= 0.0 and dist > 0.9 and dist < 2.3:
		usa = "salto"
		_salto = randf_range(12.0, 18.0)
	elif _garfio <= 0.0 and dist > 1.5 and dist < 2.7:
		usa = "garfio"
		_garfio = randf_range(10.0, 15.0)
	if usa == "":
		return false
	m._enfriamiento = float(m.datos["enfriamiento"]) * float(m.mult_cadencia_estados)      # va en lugar de un golpe
	_enganchado = false
	return _hacer(usa)


func _paso(accion: String, _delta: float) -> void:
	var e := float(m._escala)
	match accion:
		"garfio":
			if _t < GARFIO_APUNTA:
				_mirar_jugador()                           # apunta mientras revolea
			if _pasa(GARFIO_APUNTA):
				_donde = m.global_position + _frente() * GARFIO_LEJOS * e
				Luz.marca(_mundo(), Vector3(_donde.x, _suelo(_donde) + 0.05, _donde.z), GARFIO_RADIO * e, GARFIO_CAE - GARFIO_APUNTA, ROJO)
			if _pasa(GARFIO_CAE) and _golpear_zona(_donde, GARFIO_RADIO * e):
				golpe_visual(m.victima().global_position)
				_enganchado = true
				_estado_a("aturdido", ATURDE, 0.0)
			for s in GARFIO_TIRONES:
				if _pasa(float(s)) and _enganchado:
					_estado_a("atraido", 0.22, 0.5)        # medio bloque hacia ella en cada tirón
		"salto":
			if _t < SALTO_APUNTA:
				_mirar_jugador()
			if _pasa(SALTO_APUNTA):
				_donde = m.global_position + _frente() * SALTO_LEJOS * e
				Luz.marca(_mundo(), Vector3(_donde.x, _suelo(_donde) + 0.05, _donde.z), SALTO_RADIO * e, SALTO_CAE - SALTO_APUNTA, ROJO)
			var u := clampf((_t - SALTO_SUBE) / (SALTO_CAE - SALTO_SUBE), 0.0, 1.0)
			sube = SALTO_ALTO * 4.0 * u * (1.0 - u) * e if _t > SALTO_SUBE and _t < SALTO_CAE else 0.0
			if _pasa(SALTO_CAE) and _golpear_zona(_donde, SALTO_RADIO * e):
				golpe_visual(m.victima().global_position)


## Un estado al jugador que maneja este juego (en las copias, nada: ese jugador ya lo recibe en el suyo).
func _estado_a(cual: String, s: float, valor: float) -> void:
	if m.replica:
		return
	var j := _jugador()
	var est = Estados.de(j) if j != null else null
	if est != null:
		est.aplicar(cual, s, valor, m.global_position, m)


## Sus golpes son de cuerno y de piolet: suenan secos.
func golpe_visual(objetivo: Vector3) -> void:
	Son.ef("impacto_contundente", objetivo, -9.0, 1.15)
	if _calidad < 3:
		Luz.destello(_mundo(), objetivo + Vector3.UP * 0.8, 0.9, 0.14, Color(1.0, 0.95, 0.85, 0.9))
