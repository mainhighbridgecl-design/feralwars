extends "res://juego3d/combate/criatura_comun.gd"
## Erizo espadachín (107), del bosque ("kit": "erizo" en monstruos.json). Un mosquetero chiquito que se crió en un costurero: aguja con hebra de
## espada, dedal de casco, botón de escudo. Saluda, se atusa el bigote y reta a cualquiera, por grande que sea. Lo común a todos está en
## criatura_comun.gd; lo suyo:
##   golpe normal   estocada, tres estocadas, tajo doble, giro de capa o golpe con el botón. Es el mismo daño y al mismo ritmo de siempre
##   truco          de vez en cuando, en lugar de un golpe, uno de estos. Pega lo mismo que un golpe, se avisa en el piso y se esquiva:
##       alfileres  de lejos, saca tres del alfiletero y los tira en abanico
##       bola       de lejos, se hace una bola de púas, viene rodando en línea recta y sigue de largo
##       erizarse   de cerca, se encoge, tiembla y estalla en púas para todos lados: un paso atrás
##   parada         cada tanto desvía un golpe con un quite seco: le entra la mitad
## Los segundos son los de las animaciones (herramientas/erizo_espadachin_clips.py); los sonidos, de erizo_espadachin_sonidos.py --juego.

const Marca := preload("res://juego3d/combate/marca_piso.gd")
const ROJO := Color(1.0, 0.30, 0.18, 0.95)
const TIRA := 0.50                     # suelta los alfileres
const VUELO := 0.36                    # y cuánto vuelan, hasta dónde y con qué abertura
const ALCANCE := 3.9
const ABRE := 13.0
const RUEDA := 0.56                    # ya es una bola y sale rodando
const RAPIDEZ := 6.8
const ESTALLA := 0.60
const RADIO_PUAS := 1.15

var _truco := 5.0                      # segundos de pelea que faltan para el próximo
var _paro := -9.0                      # cuándo hizo la última parada
var _dir := Vector3.FORWARD
var _meta := Vector3.ZERO              # hasta dónde rueda
var _sale := Vector3.ZERO              # y desde dónde
var _tarda := 0.0
var _rueda := false
var _pego := false
var _marca: Node3D = null


func _init() -> void:
	v_camina = 0.36
	v_corre = 1.55
	desde_corre = 0.95
	espera_pelea = ["Guardia", 1.0]
	gestos = {
		"Vigilar": [2.4, "erizo_vigila"], "Atusar_bigote": [2.6, "erizo_bigote"], "Saludo": [2.0, "erizo_saluda"], "Pulir_aguja": [2.0, "erizo_pule"],
		"Practicar": [1.6, "erizo_practica"], "Zurcir_capa": [1.6, "erizo_zurce"],
	}
	golpes = {
		"Estocada": [0.34, 4.0, "erizo_estocada"], "Triple_estocada": [0.27, 2.0, "erizo_triple"], "Tajo_doble": [0.42, 2.4, "erizo_tajo"],
		"Golpe_de_boton": [0.36, 1.8, "erizo_boton"], "Giro_de_capa": [0.50, 1.4, "erizo_giro"],
	}
	acciones = {
		"sorpresa": ["Sorpresa", 1.5, 0.95, "erizo_sorpresa"], "aparece": ["Aparecer", 1.1, 1.3, "erizo_aparece"], "gana": ["Victoria", 1.0, 4.1, "erizo_victoria"],
		"burla": ["Ole", 1.0, 1.2, "erizo_ole"], "alfileres": ["Lanzar_alfileres", 0.85, 1.05, "erizo_lanza"], "bola": ["Hacerse_bola", 1.0, 99.0, "erizo_bola"],
		"erizarse": ["Erizarse", 1.0, 1.45, "erizo_eriza"],
	}
	con_efectos = ["Sorpresa", "Saludo", "Atusar_bigote", "Pulir_aguja", "Zurcir_capa", "Practicar", "Estocada", "Triple_estocada", "Tajo_doble", "Giro_de_capa",
		"Golpe_de_boton", "Parada", "Erizarse", "Hacerse_bola", "Rodar", "Salir_de_bola", "Lanzar_alfileres", "Ole", "Impacto", "Impacto_fuerte", "Aturdido",
		"Victoria", "Muerte", "Aparecer"]
	voz = {"herido": ["erizo_herido_1", "erizo_herido_2", "erizo_herido_3"], "alerta": [""], "muere": ["erizo_muere"]}
	paso_sonido = "erizo_paso"
	cuanto_cae = 3.3
	r_muerte = 1.15
	rebote = 0.72
	humo = [[0.0, Color(0.93, 0.88, 0.78, 0.0)], [0.15, Color(0.93, 0.88, 0.78, 0.75)], [1.0, Color(0.98, 0.95, 0.90, 0.0)]]


func _vivir(delta: float) -> void:
	if m._estado == "caza":
		_truco -= delta


func _elegir_especial(dist: float) -> bool:
	if _truco > 0.0 or not m._alcanza_altura():
		return false
	if _jugador() == null:
		return false
	var cual := ""
	if dist < 1.5:
		if m._enfriamiento > 0.0:                          # va en lugar de un golpe: espera su turno
			return false
		cual = "erizarse"
	elif dist > 1.9 and dist < 5.0:
		cual = "bola" if (dist > 3.4 or randf() < 0.5) and _rueda_libre() else "alfileres"
	if cual == "" or cual == "alfileres" and dist > 3.6:
		return false
	_visto(cual, [])
	m._enfriamiento = float(m.datos["enfriamiento"]) * float(m.mult_cadencia_estados)
	return _hacer(cual)


## Hasta dónde rueda: por donde está el jugador, y sigue de largo.
func _hasta_donde() -> Vector3:
	var j := _jugador()
	var d := _plano(j.global_position - m.global_position) if j != null else _frente() * 3.0
	return m.global_position + d.normalized() * minf(d.length() + 1.4, 6.0)


## Rueda por el piso: nada de agua ni escalones altos en el camino.
func _rueda_libre() -> bool:
	var va := _hasta_donde()
	for k in 5:
		var a: Vector3 = m.global_position.lerp(va, k / 5.0)
		var b: Vector3 = m.global_position.lerp(va, (k + 1) / 5.0)
		if not _celda_ok(b, a) or absf(_suelo(b) - _suelo(a)) > 1.1:
			return false
	return true


func _visto(accion: String, puntos: Array) -> void:
	if accion in ["alfileres", "bola", "erizarse"]:
		_truco = randf_range(7.0, 12.0)
	if accion == "bola" and puntos.size() >= 2:
		_meta = Vector3(float(puntos[0]), 0, float(puntos[1]))


func _puntos_de(accion: String) -> Array:
	return [snappedf(_meta.x, 0.01), snappedf(_meta.z, 0.01)] if accion == "bola" else []


func _dura() -> float:
	return RUEDA + _tarda + 0.9 if _nombre == "bola" else super()


func _hacer(nombre: String, mezcla := 0.08) -> bool:
	_pego = false
	_rueda = false
	_sin_marca()
	if nombre == "bola":
		if not m.replica:                                  # (en las copias, la que llegó con el aviso: _visto)
			_meta = _hasta_donde()
		_sale = m.global_position
		_dir = _plano(_meta - _sale).normalized()
		_tarda = maxf(0.05, _plano(_meta - _sale).length() / RAPIDEZ)
	if not super(nombre, mezcla):
		return false
	if nombre == "bola":
		_fin = 99.0                                        # termina cuando se abre (_bola)
	return true


func _soltar() -> void:
	if _nombre != "" and _t < _planta - 0.1:
		_sin_marca()
	_rueda = false
	super()


func _sin_marca() -> void:
	if is_instance_valid(_marca):
		_marca.apagar()
	_marca = null


func _paso(accion: String, _delta: float) -> void:
	match accion:
		"alfileres":
			if _t < 0.17:
				_mirar_jugador()
			elif _pasa(0.17):
				_dir = _frente()
				_marca = Marca.new()
				_marca.abanico(m.mundo, _mundo(), m.global_position, _dir, ALCANCE * float(m._escala), deg_to_rad(ABRE + 5.0), (TIRA + 0.18 - _t) / _ritmo, ROJO)
			if _t > TIRA and _t0 < TIRA + VUELO and not _pego:
				var u := clampf((_t - TIRA) / VUELO, 0.0, 1.0)
				for a in [-ABRE, 0.0, ABRE]:
					var hacia := _dir.rotated(Vector3.UP, deg_to_rad(a))
					var j := _jugador()
					if j != null and not _pego:
						var d := _plano(j.global_position - m.global_position)
						var largo := d.dot(hacia)
						if largo > 0.0 and largo < ALCANCE * u * float(m._escala) + 0.3 and (d - hacia * largo).length() < 0.42:
							_pega_una(j.global_position)
		"bola":
			_bola()
		"erizarse":
			if _pasa(0.06):
				_marca = Marca.new()
				_marca.circulo(m.mundo, _mundo(), Vector3(m.global_position.x, _suelo(m.global_position), m.global_position.z), RADIO_PUAS * float(m._escala), (ESTALLA - _t) / _ritmo, ROJO)
			if _pasa(ESTALLA):
				_pega_una(m.global_position, RADIO_PUAS)


## Tres animaciones seguidas en una sola acción: se hace bola, rueda hasta donde apuntó (lo atropella si no se corrió) y se abre de un salto.
func _bola() -> void:
	if _pasa(0.05):
		var piso := Vector3(_sale.x, _suelo(_sale), _sale.z)
		_marca = Marca.new()
		_marca.franja(m.mundo, _mundo(), piso, piso + _dir * _plano(_meta - _sale).length(), 0.55 * float(m._escala), RUEDA + _tarda * 0.5, ROJO)
	m._mirar(_dir)
	var va := _t - RUEDA
	if va < 0.0:
		return
	if va < _tarda:
		if not _rueda:
			_rueda = true
			_tocar("Rodar", 0.0, 1.0)
			_sonar("erizo_rueda")
		var p := _sale.lerp(Vector3(_meta.x, _sale.y, _meta.z), va / _tarda)
		p.y = lerpf(m.global_position.y, _suelo(p), 0.35)
		m.global_position = p
		_antes = p                                         # no es que camine: que no le mueva las piernas al terminar
		if not _pego:
			_pega_una(p, 0.72)
	elif _rueda:
		_rueda = false
		_tocar("Salir_de_bola", 0.0, 1.0)
		_sonar("erizo_sale")
		_fin = _t + anim.get_animation("Salir_de_bola").length
		_planta = _t + 0.85


## Una sola vez por truco, lo mismo que un golpe normal.
func _pega_una(donde: Vector3, r := 0.6) -> void:
	if _pego or not _golpear_zona(donde, r * float(m._escala)):
		return
	_pego = true
	golpe_visual(m.victima().global_position)


## Desvía el golpe con la aguja: le entra la mitad.
func al_recibir(danio: int, _de_bot: bool) -> int:
	if anim == null or m._estado != "caza" or _que >= GOLPE or _v > 0.7 or not m.puede_atacar_estados or _reloj - _paro < 8.0 or float(m.vida) - danio <= 0.0:
		return danio
	if danio < 0.02 * float(m.vida_max) or randf() > 0.35:      # las quemaduras y los venenos no se paran
		return danio
	_paro = _reloj
	_una_vez("Parada", DOLOR, 0.04, 1.1, 0.4, "erizo_para")
	return maxi(1, int(danio * 0.5))


func _doler(cuanto: float, primera: bool) -> void:
	if _reloj - _paro > 0.4:
		super(cuanto, primera)
