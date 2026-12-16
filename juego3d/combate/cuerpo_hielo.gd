extends RefCounted
## Cuerpo vivo de los monstruos de hielo del Glaciar: mueve sus piezas una por una (fichas aprobadas, dic 2026).
## El modelo (herramientas/monstruos_hielo_3d.py) trae un nodo por pieza con el origen en su punto de giro
## (cuerpo, torso, cabeza, brazos, piernas, patas, carámbanos, manto, farol, halo...). Aquí se suman capas:
##   respirar y mecerse siempre · mirar alrededor · parpadear
##   acciones de espera propias de cada uno (cada 4 a 9 s, al azar)
##   caminar (pasos de verdad: trípode en las arañas, piernas y brazos contrarios, saltitos, deslizarse)
##   ataque (carga 0-55 % del aviso, golpe 55-80 %, vuelve) y la pose del especial (cuadro_forzado)
##   morir (cada uno a su manera; el estallido de hielo lo hace vida_hielo.gd)
## Ejes del modelo: adelante = +Z, arriba = +Y. Una pieza que cuelga (brazo, pierna, carámbano) va hacia adelante
## con rot.x negativo; una que está arriba de su pivote (cabeza, torso) se inclina adelante con rot.x positivo.
## Solo mueve nodos: no toca vértices, colisiones ni la red.

const CONTACTO := 0.55

var m: Node3D = null
var tipo := ""
var alto := 1.0
var _p := {}                       # nombre -> Node3D
var _reposo := {}                  # nombre -> Transform3D
var _dir_pata := {}                # patas de araña: nombre -> dirección horizontal hacia el pie
var _rot := {}                     # capas sumadas en el cuadro: nombre -> Vector3
var _pos := {}
var _esc := {}
var _t := 0.0
var _fase := 0.0                   # pasos
var _w_andar := 0.0
var _w_carga := 0.0
var _w_golpe := 0.0
var _w_esp := 0.0
var _w_ko := 0.0
var _accion := ""
var _t_accion := 0.0
var _dur_accion := 0.0
var _espera := 3.0
var _sem := 0
var _parpadeo := 2.0
var _cerrado := 0.0
var _mira := Vector2.ZERO          # hacia dónde mira la cabeza / el ojo (giro, cabeceo)
var _mira_meta := Vector2.ZERO
var _t_mira := 1.5
var _rng := RandomNumberGenerator.new()
var _w_tcarga := 0.0               # ataque a distancia (tiro_hielo.gd): carga y disparo
var _w_tiro := 0.0
const CARGA_TIRO := {"caramb": 0.48, "llama": 0.67, "fila": 0.54, "tela": 0.6, "penasco": 0.62, "rayo": 0.69}
var _dt := 0.0                     # el delta del cuadro (para los hijos)
var golpe_ahora := false           # vida_hielo.gd lo lee: true en el cuadro en que el golpe llega al suelo
var _golpe_antes := 0.0

const ACCIONES := {
	"rebote": {"mirar": 2.4, "derretirse": 2.6, "bostezo": 2.2, "sacudirse": 1.2},
	"flota": {"girar": 2.6, "sacudirse": 1.4, "mirar": 2.2},
	"espectro": {"farol": 3.2, "capucha": 3.0, "encorvarse": 2.8, "dedos": 2.4},
	"puntas": {"mirar": 3.0, "manos": 3.2, "cuello": 1.8, "hombros": 2.0},
	"arana": {"reacomodar": 2.6, "chasquear": 1.6, "amenaza": 2.8},
	"cria": {"tamborilear": 1.8, "limpiar": 2.4, "saltito": 1.0, "olfatear": 1.6},
	"golem": {"arrastrar": 3.4, "cabeza": 2.8, "pecho": 2.4, "sacudir": 1.6},
	"vigia": {"ladear": 3.6, "garras": 2.6, "mirar": 3.4, "inmovil": 3.0},
}


func preparar(monstruo: Node3D, t: String, modelo: Node3D) -> bool:
	m = monstruo
	tipo = t
	alto = float(m.get("datos").get("alto", 1.0))
	_rng.randomize()
	_espera = _rng.randf_range(2.0, 5.0)
	_sem = _rng.randi()
	if modelo == null:
		return false
	for n in modelo.find_children("*", "Node3D", true, false):
		var nodo := n as Node3D
		_p[str(nodo.name)] = nodo
		_reposo[str(nodo.name)] = nodo.transform
	for nombre in _p.keys():
		var s: String = str(nombre)
		if s.begins_with("pata_") and _p[s] is MeshInstance3D:
			var caja: AABB = (_p[s] as MeshInstance3D).get_aabb()
			var c := caja.get_center()
			var d := Vector3(c.x, 0.0, c.z)
			_dir_pata[s] = d.normalized() if d.length_squared() > 0.0001 else Vector3.RIGHT
	return _p.has("cuerpo") or _p.has("torso") or _p.has("nucleo")


## Cada cuadro (vida_hielo.gd). Devuelve nada: deja las piezas puestas.
func vivir(delta: float) -> void:
	if m == null or not is_instance_valid(m):
		return
	_t += delta
	_dt = delta
	_rot.clear()
	_pos.clear()
	_esc.clear()
	var ko: bool = str(m.get("_estado")) == "ko"
	var andando: bool = m.get("_andando") == true
	var vel: float = float(m.get("datos").get("velocidad", 2.0)) * float(m.get("mult_furia"))
	var k := clampf(delta * 6.0, 0.0, 1.0)
	_w_ko = lerpf(_w_ko, 1.0 if ko else 0.0, clampf(delta * 3.0, 0.0, 1.0))
	_w_andar = lerpf(_w_andar, 1.0 if andando and not ko else 0.0, k)
	# ataque: fases del aviso; especial: la pose que pide especial_animal.gd
	var tt: float = float(m.get("_t_telegr"))
	var carga := 0.0
	var golpe := 0.0
	if tt >= 0.0 and not ko:
		var c := clampf(tt, 0.0, 1.0)
		carga = smoothstep(0.0, CONTACTO, c) * (1.0 - smoothstep(CONTACTO, 0.8, c))
		golpe = smoothstep(CONTACTO, 0.8, c) * (1.0 - smoothstep(0.8, 1.0, c))
	var forzado: String = str(m.get("cuadro_forzado"))
	var esp := 0.0
	match forzado:
		"carga":
			carga = maxf(carga, 1.0)
		"golpe":
			golpe = maxf(golpe, 1.0)
		"especial":
			esp = 1.0
	var kk := clampf(delta * 14.0, 0.0, 1.0)
	_w_carga = lerpf(_w_carga, carga, kk)
	_w_golpe = lerpf(_w_golpe, golpe, kk)
	_w_esp = lerpf(_w_esp, esp, clampf(delta * 8.0, 0.0, 1.0))
	golpe_ahora = _golpe_antes < 0.5 and golpe >= 0.5
	_golpe_antes = golpe
	var tiro := m.get_node_or_null("TiroHielo")         # mientras lanza a distancia no hace acciones de espera
	var ocupado := (tiro != null and float(tiro.get("progreso")) >= 0.0) or _w_andar > 0.3 or _w_carga > 0.05 or _w_golpe > 0.05 or _w_esp > 0.05 or ko
	# pasos: una zancada cada `paso` bloques
	var paso := _largo_paso()
	_fase += delta * (vel / paso) * PI * (1.0 if andando else 0.35 * _w_andar)
	_mirar(delta, ocupado)
	_acciones(delta, ocupado)
	_cuerpo_tipo()
	_tiro(delta)
	_aplicar()


## Largo de una zancada (bloques). Los hijos (cuerpo_sombra.gd) la cambian para sus tipos.
func _largo_paso() -> float:
	if tipo in ["arana", "cria"]:
		return maxf(0.25, alto * 0.45)
	return maxf(0.35, alto * (0.32 if tipo in ["puntas", "golem", "vigia"] else 0.5))


## Las acciones de espera del tipo (nombre -> duración). Los hijos agregan las suyas.
func _lista_acciones() -> Dictionary:
	return ACCIONES.get(tipo, {})


## Fracción del lanzamiento a distancia que es carga, por tipo de tiro.
func _carga_tiro(que: String) -> float:
	return float(CARGA_TIRO.get(que, 0.5))


## Mueve las piezas según el tipo (cada cuadro). Los hijos la reemplazan para sus tipos.
func _cuerpo_tipo() -> void:
	match tipo:
		"rebote":
			_escarchito()
		"flota":
			_carambalo()
		"espectro":
			_espectro()
		"puntas":
			_errante()
		"arana", "cria":
			_arana(tipo == "cria")
		"golem":
			_golem()
		"vigia":
			_vigia()


# ------------------------------------------------------------------ capas

func _r(n: String, v: Vector3) -> void:
	if _p.has(n):
		_rot[n] = (_rot.get(n, Vector3.ZERO) as Vector3) + v


func _o(n: String, v: Vector3) -> void:
	if _p.has(n):
		_pos[n] = (_pos.get(n, Vector3.ZERO) as Vector3) + v


func _s(n: String, v: Vector3) -> void:
	if _p.has(n):
		_esc[n] = (_esc.get(n, Vector3.ONE) as Vector3) * v


func _aplicar() -> void:
	for n in _p.keys():
		var nodo: Node3D = _p[n]
		if not is_instance_valid(nodo):
			continue
		var r: Vector3 = _rot.get(n, Vector3.ZERO)
		var o: Vector3 = _pos.get(n, Vector3.ZERO)
		var e: Vector3 = _esc.get(n, Vector3.ONE)
		var reposo: Transform3D = _reposo[n]
		nodo.transform = Transform3D(reposo.basis * Basis.from_euler(r).scaled(e), reposo.origin + o)


## Respiración: -1..1, más rápida al andar o pelear.
func _resp(ritmo: float) -> float:
	return sin(_t * ritmo * (1.0 + _w_andar * 0.8 + (_w_carga + _w_golpe) * 0.6))


func _mirar(delta: float, ocupado: bool) -> void:
	_t_mira -= delta
	if _t_mira <= 0.0:
		_t_mira = _rng.randf_range(1.2, 3.5)
		_mira_meta = Vector2(_rng.randf_range(-0.6, 0.6), _rng.randf_range(-0.15, 0.2)) if not ocupado else Vector2.ZERO
	_mira = _mira.lerp(_mira_meta, clampf(delta * 3.0, 0.0, 1.0))
	_parpadeo -= delta
	if _parpadeo <= 0.0:
		_parpadeo = _rng.randf_range(2.0, 5.5)
		_cerrado = 0.14
	_cerrado = maxf(0.0, _cerrado - delta)


func _acciones(delta: float, ocupado: bool) -> void:
	if _accion != "":
		_t_accion += delta
		if _t_accion >= _dur_accion or ocupado:
			_accion = ""
			_espera = _rng.randf_range(4.0, 9.0)
		return
	if ocupado:
		return
	_espera -= delta
	if _espera <= 0.0:
		var lista: Dictionary = _lista_acciones()
		if lista.is_empty():
			return
		var nombres: Array = lista.keys()
		_accion = str(nombres[_rng.randi() % nombres.size()])
		_dur_accion = float(lista[_accion])
		_t_accion = 0.0
		_sem = _rng.randi()


## Envoltura de la acción en curso (0 -> 1 -> 0) y su progreso 0..1.
func _env(nombre: String) -> float:
	if _accion != nombre:
		return 0.0
	var u := _t_accion / maxf(_dur_accion, 0.01)
	return smoothstep(0.0, 0.18, u) * (1.0 - smoothstep(0.78, 1.0, u))


func _u() -> float:
	return clampf(_t_accion / maxf(_dur_accion, 0.01), 0.0, 1.0)


# ------------------------------------------------------------------ Escarchito: gelatina que rebota

func _escarchito() -> void:
	var r := _resp(2.2)
	var temblor := sin(_t * 9.0) * 0.012
	_s("cuerpo", Vector3(1.0 - r * 0.025 + temblor, 1.0 + r * 0.05, 1.0 - r * 0.025 - temblor))
	# saltitos al andar: estira arriba, se aplasta al caer
	var h := absf(sin(_fase))
	var suelo := 1.0 - smoothstep(0.0, 0.3, h)
	var w := _w_andar
	_o("cuerpo", Vector3(0, h * alto * 0.22 * w, 0))
	_s("cuerpo", Vector3(1.0 + suelo * 0.2 * w, 1.0 - suelo * 0.25 * w + h * 0.1 * w, 1.0 + suelo * 0.2 * w))
	_r("cuerpo", Vector3(cos(_fase) * 0.12 * w, 0, 0))
	_r("cristal", Vector3(sin(_t * 3.1) * 0.08 - cos(_fase) * 0.25 * w, 0, sin(_t * 2.3) * 0.1))
	# mirar y parpadear
	_r("cuerpo", Vector3(0, _mira.x * 0.6, 0))
	_s("ojos", Vector3(1, 0.12 if _cerrado > 0.0 else 1.0, 1))
	# acciones de espera
	var e := _env("derretirse")
	_s("cuerpo", Vector3(1.0 + e * 0.35, 1.0 - e * 0.45, 1.0 + e * 0.35))
	_r("cristal", Vector3(0, 0, e * 0.5))
	e = _env("bostezo")
	_s("cuerpo", Vector3(1.0 - e * 0.15, 1.0 + e * 0.3, 1.0 - e * 0.15))
	_s("ojos", Vector3(1, 1.0 - e * 0.85, 1))
	_r("cuerpo", Vector3(-e * 0.15, 0, 0))
	e = _env("sacudirse")
	_r("cuerpo", Vector3(0, sin(_t * 30.0) * 0.25 * e, sin(_t * 26.0) * 0.12 * e))
	e = _env("mirar")
	_r("cuerpo", Vector3(0, sin(_u() * TAU) * 0.8 * e, 0))
	# panzazo: se aplasta y se tira encima
	var c := _w_carga
	var g := _w_golpe
	_s("cuerpo", Vector3(1.0 + c * 0.3 - g * 0.1, 1.0 - c * 0.38 + g * 0.25, 1.0 + c * 0.3 - g * 0.1))
	_o("cuerpo", Vector3(0, g * alto * 0.35, g * alto * 0.45))
	_r("cuerpo", Vector3(g * 0.5, 0, 0))
	# muere derretido
	_s("cuerpo", Vector3(1.0 + _w_ko * 0.6, 1.0 - _w_ko * 0.8, 1.0 + _w_ko * 0.6))


# ------------------------------------------------------------------ Carámbalo: flota, carámbanos sueltos

func _carambalo() -> void:
	var r := _resp(1.4)
	var w := _w_andar
	_o("nucleo", Vector3(0, alto * (0.06 + sin(_t * 2.1) * 0.05), 0))
	_r("nucleo", Vector3(0.25 * w, sin(_t * 0.6) * 0.35, sin(_t * 0.9) * 0.05))
	for i in 10:
		var n := "caramb_c" if i == 9 else "caramb%d" % i
		var f := float(i) * 0.83
		# se mecen sueltos; respiran abriéndose; al andar quedan atrás como estela
		_r(n, Vector3(sin(_t * 1.7 + f) * 0.1 + r * 0.04 + 0.35 * w, 0, cos(_t * 1.4 + f) * 0.1))
	_r("ojo", Vector3(-_mira.y * 0.8, _mira.x * 0.9, 0))
	_s("ojo", Vector3(1, 0.1 if _cerrado > 0.0 else 1.0, 1))
	var e := _env("girar")
	_r("nucleo", Vector3(0, smoothstep(0.1, 0.9, _u()) * TAU * (1.0 if e > 0.0 else 0.0), 0))
	e = _env("sacudirse")
	for i in 9:
		_r("caramb%d" % i, Vector3(sin(_t * 34.0 + i) * 0.22 * e, 0, cos(_t * 29.0 + i * 2.0) * 0.22 * e))
	e = _env("mirar")
	_r("ojo", Vector3(0, sin(_u() * TAU) * 0.9 * e, 0))
	# estocada: se echa atrás, los carámbanos se juntan apuntando al frente y se estiran
	var c := _w_carga
	var g := _w_golpe
	_o("nucleo", Vector3(0, c * alto * 0.08, -c * alto * 0.12 + g * alto * 0.3))
	for i in 10:
		var n := "caramb_c" if i == 9 else "caramb%d" % i
		_r(n, Vector3(c * 0.35 - g * 1.3, 0, 0))
		_s(n, Vector3(1, 1.0 + g * 0.35, 1))
	_s("ojo", Vector3(1.0 + g * 0.2, 1.0 - c * 0.5 + g * 0.2, 1))
	# muere: los carámbanos se sueltan y caen
	for i in 10:
		var n := "caramb_c" if i == 9 else "caramb%d" % i
		_o(n, Vector3(0, -_w_ko * alto * (0.6 + float(i % 3) * 0.15), 0))
		_r(n, Vector3(_w_ko * (0.6 + float(i % 4) * 0.3), 0, _w_ko * (float(i % 3) - 1.0) * 0.8))
	_o("nucleo", Vector3(0, -_w_ko * alto * 0.4, 0))


# ------------------------------------------------------------------ Espectro Helado

func _espectro() -> void:
	var r := _resp(1.1)
	var w := _w_andar
	_o("cuerpo", Vector3(0, alto * (0.05 + sin(_t * 1.6) * 0.04), 0))
	_s("cuerpo", Vector3(1.0 + r * 0.02, 1.0 + r * 0.03, 1.0 + r * 0.02))
	_r("cuerpo", Vector3(0.15 * w, 0, sin(_t * 1.1) * 0.03))
	_r("manto", Vector3(sin(_t * 1.3) * 0.03 + 0.08 * w, 0, sin(_t * 0.9) * 0.04))
	_r("faldon", Vector3(sin(_t * 2.3) * 0.09 + 0.3 * w, 0, cos(_t * 1.7) * 0.07))
	_r("cabeza", Vector3(-_mira.y * 0.5 + sin(_t * 0.7) * 0.04, _mira.x * 0.7, 0))
	_r("brazo_i", Vector3(sin(_t * 1.2) * 0.06 + 0.25 * w, 0, -0.04))
	_r("brazo_d", Vector3(sin(_t * 1.2 + 1.5) * 0.05 + 0.2 * w, 0, 0.04))
	_r("farol", Vector3(sin(_t * 2.0) * 0.12 + 0.35 * w, 0, cos(_t * 1.7) * 0.1))
	var e := _env("farol")
	_r("brazo_d", Vector3(-1.0 * e, -0.3 * e, 0))
	_r("farol", Vector3(1.0 * e, 0, 0))               # el farol sigue colgando derecho
	_r("cabeza", Vector3(0.35 * e, 0.35 * e, 0))
	e = _env("capucha")
	_r("cabeza", Vector3(0, sin(_u() * TAU) * 0.9 * e, sin(_u() * TAU) * 0.15 * e))
	e = _env("encorvarse")
	var u := _u()
	_r("cuerpo", Vector3(0.3 * e * (1.0 - smoothstep(0.5, 0.8, u)), 0, 0))
	_s("cuerpo", Vector3(1, 1.0 + 0.06 * e * smoothstep(0.5, 0.8, u), 1))
	e = _env("dedos")
	_r("brazo_i", Vector3(-0.7 * e, 0, -0.25 * e + sin(_t * 12.0) * 0.05 * e))
	# zarpazo: alza la mano de agujas y barre en diagonal
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_i", Vector3(-2.4 * c - 0.6 * g, 0.2 * c, -0.5 * c + 0.9 * g))
	_r("cuerpo", Vector3(-0.12 * c + 0.2 * g, 0.25 * c - 0.35 * g, 0))
	_r("cabeza", Vector3(0.2 * g, 0, 0))
	# especial (si algún día lo tiene): se alza con los brazos abiertos
	_r("brazo_i", Vector3(-1.2 * _w_esp, 0, -0.6 * _w_esp))
	_r("brazo_d", Vector3(-1.2 * _w_esp, 0, 0.6 * _w_esp))
	# muere: se hunde en el manto
	_o("cuerpo", Vector3(0, -_w_ko * alto * 0.25, 0))
	_s("cuerpo", Vector3(1.0 + _w_ko * 0.1, 1.0 - _w_ko * 0.45, 1.0 + _w_ko * 0.1))
	_r("cabeza", Vector3(_w_ko * 0.6, 0, 0))


# ------------------------------------------------------------------ Errante Glacial

func _errante() -> void:
	var r := _resp(1.3)
	var w := _w_andar
	var s := sin(_fase)
	_s("torso", Vector3(1.0 + r * 0.015, 1.0 + r * 0.025, 1.0 + r * 0.02))
	_r("torso", Vector3(0.08 * w, sin(_fase) * 0.08 * w, s * 0.06 * w))
	_o("torso", Vector3(0, -absf(cos(_fase)) * alto * 0.02 * w, 0))
	_r("pierna_i", Vector3(-s * 0.45 * w, 0, 0))
	_r("pierna_d", Vector3(s * 0.45 * w, 0, 0))
	_r("brazo_i", Vector3(s * 0.35 * w + r * 0.03, 0, -0.04 * r))
	_r("brazo_d", Vector3(-s * 0.35 * w - r * 0.03, 0, 0.04 * r))
	_r("brazo_i", Vector3(0, 0, -r * 0.03))
	_r("brazo_d", Vector3(0, 0, r * 0.03))
	_r("cabeza", Vector3(-_mira.y * 0.5, _mira.x * 0.6, 0))
	var e := _env("mirar")
	_r("cabeza", Vector3(0, sin(_u() * TAU) * 0.8 * e, 0))
	_r("torso", Vector3(0, sin(_u() * TAU) * 0.2 * e, 0))
	e = _env("manos")
	_r("brazo_d", Vector3(-1.3 * e, 0.3 * e, 0.2 * e))
	_r("cabeza", Vector3(0.45 * e, 0.35 * e, 0))
	e = _env("cuello")
	var u := _u()
	var lado := 1.0 if (_sem & 1) == 0 else -1.0
	_r("cabeza", Vector3(0, 0, lado * 0.4 * e * (smoothstep(0.1, 0.25, u) - smoothstep(0.45, 0.6, u) * 2.0 + smoothstep(0.7, 0.85, u))))
	e = _env("hombros")
	var sube := sin(_u() * PI * 2.0) * 0.5 + 0.5
	_o("brazo_i", Vector3(0, alto * 0.025 * e * sube, 0))
	_o("brazo_d", Vector3(0, alto * 0.025 * e * sube, 0))
	_r("brazo_i", Vector3(0, 0, -0.25 * e * sube))
	_r("brazo_d", Vector3(0, 0, 0.25 * e * sube))
	# martillazo: los dos puños sobre la cabeza y al suelo
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_i", Vector3(-2.8 * c - 1.1 * g, 0, 0.35 * c))
	_r("brazo_d", Vector3(-2.8 * c - 1.1 * g, 0, -0.35 * c))
	_r("torso", Vector3(-0.22 * c + 0.4 * g, 0, 0))
	_r("cabeza", Vector3(-0.2 * c + 0.2 * g, 0, 0))
	# muere: cae de rodillas hacia adelante
	_r("torso", Vector3(0.9 * _w_ko, 0, 0))
	_o("torso", Vector3(0, -alto * 0.25 * _w_ko, 0))
	_r("pierna_i", Vector3(-1.1 * _w_ko, 0, 0))
	_r("pierna_d", Vector3(-1.1 * _w_ko, 0, 0))


# ------------------------------------------------------------------ Cristarácnido y Cristalito

## Levanta (alza) y lleva adelante/atrás (paso) una pata alrededor de su base.
func _pata(n: String, alza: float, paso: float) -> void:
	if not _p.has(n):
		return
	var d: Vector3 = _dir_pata.get(n, Vector3.RIGHT)
	var eje := d.cross(Vector3.UP).normalized()
	var adelante := -signf(d.x) if absf(d.x) > 0.01 else 1.0
	var b := Basis(eje, alza) * Basis(Vector3.UP, paso * adelante)
	_rot[n] = (_rot.get(n, Vector3.ZERO) as Vector3) + b.get_euler()


func _arana(cria: bool) -> void:
	var r := _resp(2.6 if cria else 1.5)
	var w := _w_andar
	var c := _w_carga
	var g := _w_golpe
	var e_amenaza := _env("amenaza")
	var e_reac := _env("reacomodar")
	var e_tambor := _env("tamborilear")
	var e_limpiar := _env("limpiar")
	var e_salto := _env("saltito")
	# cuerpo: sube y baja con los pasos, respira
	_o("cuerpo", Vector3(0, absf(sin(_fase * 2.0)) * alto * 0.03 * w + r * alto * 0.006, 0))
	_r("cuerpo", Vector3(0, _mira.x * 0.25, sin(_fase) * 0.04 * w))
	_s("abdomen", Vector3(1.0 + r * 0.035, 1.0 + r * 0.045, 1.0 + r * 0.035))
	_r("abdomen", Vector3(sin(_t * 0.9) * 0.05 - 0.06 * w, sin(_fase) * 0.08 * w, 0))
	# quelíceros: mastican despacio
	var mastica := sin(_t * (5.0 if cria else 2.5)) * 0.06
	_r("queli_i", Vector3(mastica, 0, -mastica))
	_r("queli_d", Vector3(mastica, 0, mastica))
	# patas: trípode alternado (i0 d1 i2 d3 contra d0 i1 d2 i3)
	for lado in ["i", "d"]:
		for i in 4:
			var n := "pata_%s%d" % [lado, i]
			var grupo := (i + (0 if lado == "i" else 1)) % 2
			var f := _fase + (PI if grupo == 1 else 0.0)
			var alza := maxf(0.0, sin(f)) * 0.35 * w
			var paso := cos(f) * 0.28 * w
			# reposo: respiran apenas, cada una a su tiempo
			alza += sin(_t * 1.3 + float(i) * 1.7 + (0.0 if lado == "i" else 2.0)) * 0.015
			# reacomodar: una pata por vez se alza y se vuelve a apoyar
			if e_reac > 0.0:
				var turno := int(_u() * 3.0)
				var cual := (_sem + turno * 3) % 8
				if cual == i + (0 if lado == "i" else 4):
					var uu := fmod(_u() * 3.0, 1.0)
					alza += sin(uu * PI) * 0.45 * e_reac
					paso += sin(uu * PI) * 0.15 * e_reac
			if e_tambor > 0.0:
				alza += maxf(0.0, sin(_t * 22.0 + float(i) * 1.3 + (0.0 if lado == "i" else 0.7))) * 0.18 * e_tambor
			if e_salto > 0.0:
				alza += sin(_u() * PI) * 0.35 * e_salto
			if i == 0:
				# patas delanteras: amenaza, limpiar, estocada
				alza += 1.0 * e_amenaza + (1.2 * c - 0.25 * g) * (0.0 if cria else 1.0)
				paso += (0.35 * g) * (0.0 if cria else 1.0)
				alza += 0.55 * e_limpiar
				paso += sin(_t * 14.0) * 0.2 * e_limpiar + 0.3 * e_limpiar
			# salto (especial): se agacha en la carga y encoge las patas en el aire
			alza += -0.18 * c * (1.0 if cria else 0.4) + 0.75 * _w_esp
			# muere: patas encogidas
			alza += 1.1 * _w_ko
			_pata(n, alza, paso)
	# amenaza: se para en las patas de atrás
	_r("cuerpo", Vector3(-0.3 * e_amenaza, 0, 0))
	_o("cuerpo", Vector3(0, alto * 0.06 * e_amenaza + alto * 0.18 * sin(_u() * PI) * e_salto, 0))
	var olf := _env("olfatear")
	_r("cuerpo", Vector3(0.08 * olf, sin(_t * 9.0) * 0.3 * olf, 0))
	var chas := _env("chasquear")
	var ab := absf(sin(_t * 16.0)) * 0.4 * chas
	_r("queli_i", Vector3(ab * 0.5, 0, -ab))
	_r("queli_d", Vector3(ab * 0.5, 0, ab))
	_r("queli_i", Vector3(0.2 * e_limpiar * sin(_t * 10.0), 0, 0))
	_r("queli_d", Vector3(-0.2 * e_limpiar * sin(_t * 10.0), 0, 0))
	# ataque: la madre alza las patas y las clava; la cría se lanza a morder
	if cria:
		_r("cuerpo", Vector3(0.2 * c - 0.1 * g, 0, 0))
		_o("cuerpo", Vector3(0, -alto * 0.08 * c + alto * 0.1 * g, alto * 0.35 * g))
	else:
		_r("cuerpo", Vector3(-0.35 * c + 0.25 * g, 0, 0))
		_o("cuerpo", Vector3(0, alto * 0.05 * c, -alto * 0.04 * c + alto * 0.1 * g))
	var muerde := g * 0.5 - c * 0.3
	_r("queli_i", Vector3(muerde, 0, -absf(c) * 0.3))
	_r("queli_d", Vector3(muerde, 0, absf(c) * 0.3))
	# especial salto: cuerpo bajo al cargar, estirado en el aire
	_r("cuerpo", Vector3(-0.2 * _w_esp, 0, 0))
	# muere: se hunde
	_o("cuerpo", Vector3(0, -alto * 0.2 * _w_ko, 0))


# ------------------------------------------------------------------ Gólem de Glaciar

func _golem() -> void:
	var r := _resp(0.8)
	var w := _w_andar
	var s := sin(_fase)
	_s("torso", Vector3(1.0 + r * 0.012, 1.0 + r * 0.02, 1.0 + r * 0.018))
	_r("torso", Vector3(0.05 * w, 0, s * 0.09 * w))
	_o("torso", Vector3(0, -absf(cos(_fase)) * alto * 0.025 * w, 0))
	_r("pierna_i", Vector3(-s * 0.38 * w, 0, 0))
	_r("pierna_d", Vector3(s * 0.38 * w, 0, 0))
	_r("brazo_i", Vector3(s * 0.3 * w + r * 0.02, 0, 0))
	_r("brazo_d", Vector3(0.12 * w + sin(_fase * 2.0) * 0.05 * w, 0, r * 0.015))   # el puño arrastra
	_r("cabeza", Vector3(-_mira.y * 0.4, _mira.x * 0.45, 0))
	var e := _env("arrastrar")
	_r("brazo_d", Vector3(0.25 * e * sin(_u() * TAU), 0.35 * e * sin(_u() * PI), 0))
	_r("torso", Vector3(0, 0.15 * e * sin(_u() * PI), 0))
	e = _env("cabeza")
	_r("cabeza", Vector3(0, sin(_u() * TAU) * 0.6 * e, sin(_u() * TAU * 2.0) * 0.08 * e))
	e = _env("pecho")
	var u := _u()
	var golpecito := maxf(0.0, sin((u - 0.3) * TAU * 3.0)) * (1.0 if u > 0.3 and u < 0.8 else 0.0)
	_r("brazo_i", Vector3(-1.4 * e + 0.25 * golpecito, 0.4 * e, 0.6 * e))
	_r("torso", Vector3(-0.1 * e, 0, 0))
	e = _env("sacudir")
	_r("torso", Vector3(0, sin(_t * 18.0) * 0.06 * e, sin(_t * 23.0) * 0.08 * e))
	_r("cabeza", Vector3(0, sin(_t * 15.0) * 0.1 * e, 0))
	# puño de glaciar: echa el brazo enorme atrás y lo baja en arco
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(1.2 * c - 1.6 * g, 0, 0.45 * c))
	_r("torso", Vector3(-0.1 * c + 0.3 * g, -0.4 * c + 0.3 * g, 0))
	_r("brazo_i", Vector3(-0.3 * c, 0, 0))
	# embestida: baja la cabeza y los hombros
	var esp := maxf(_w_esp, 0.0)
	_r("torso", Vector3(0.4 * esp, 0, 0))
	_r("cabeza", Vector3(0.3 * esp, 0, 0))
	_r("brazo_i", Vector3(0.3 * esp, 0, 0))
	_r("brazo_d", Vector3(0.3 * esp, 0, 0))
	# muere: se desmorona hacia adelante
	_r("torso", Vector3(0.7 * _w_ko, 0, 0.15 * _w_ko))
	_o("torso", Vector3(0, -alto * 0.2 * _w_ko, 0))
	_r("cabeza", Vector3(0.6 * _w_ko, 0, 0))


# ------------------------------------------------------------------ Vigía Sin Rostro

func _vigia() -> void:
	var e_quieto := _env("inmovil")
	var vida := 1.0 - e_quieto * 0.95                  # "inmóvil": se congela del todo y después da un tirón
	var r := _resp(0.6) * vida
	var w := _w_andar
	var s := sin(_fase)
	_s("torso", Vector3(1.0 + r * 0.015, 1.0 + r * 0.02, 1.0 + r * 0.025))
	_r("torso", Vector3(0.1 * w, s * 0.05 * w, s * 0.05 * w))
	_o("torso", Vector3(0, -absf(cos(_fase)) * alto * 0.015 * w, 0))
	_r("pierna_i", Vector3(-s * 0.3 * w, 0, 0))
	_r("pierna_d", Vector3(s * 0.3 * w, 0, 0))
	var mece := sin(_t * 0.6) * 0.07 * vida
	_r("brazo_i", Vector3(mece + 0.15 * w + s * 0.1 * w, 0, 0))
	_r("brazo_d", Vector3(-mece + 0.15 * w - s * 0.1 * w, 0, 0))
	_r("cadena_i", Vector3(sin(_t * 1.4) * 0.12 * vida + 0.2 * w, 0, cos(_t * 1.1) * 0.08))
	_r("cadena_d", Vector3(sin(_t * 1.4 + 1.0) * 0.12 * vida + 0.2 * w, 0, cos(_t * 1.2) * 0.08))
	_r("halo", Vector3(0, 0, _t * 0.25 * vida))
	_r("cabeza", Vector3(-_mira.y * 0.3 * vida, _mira.x * 0.5 * vida, 0))
	var u := _u()
	var tiron := (1.0 - smoothstep(0.82, 0.9, u)) * smoothstep(0.78, 0.82, u) * e_quieto
	_r("cabeza", Vector3(0, 0, tiron * 0.25))
	# ladear: la cabeza se tuerce de golpe y se queda así, después vuelve despacio
	var e := _env("ladear")
	var lado := 1.0 if (_sem & 1) == 0 else -1.0
	_r("cabeza", Vector3(0.1 * e, 0, lado * 0.65 * smoothstep(0.08, 0.13, u) * (1.0 - smoothstep(0.6, 0.95, u)) * (1.0 if e > 0.0 else 0.0)))
	e = _env("garras")
	_r("brazo_d", Vector3(-0.5 * e, 0.2 * e, 0.1 * e))
	_r("brazo_d", Vector3(sin(_t * 8.0) * 0.05 * e, 0, 0))
	e = _env("mirar")
	_r("cabeza", Vector3(0, sin(u * TAU) * 1.0 * e, 0))
	_r("torso", Vector3(0, sin(u * TAU) * 0.15 * e, 0))
	# barrido: abre el brazo largo y barre de lado
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(-0.5 * c - 1.2 * g, 0, 1.3 * c - 0.5 * g))
	_r("torso", Vector3(0.1 * g, -0.5 * c + 0.6 * g, 0))
	_r("cabeza", Vector3(0, -0.3 * c + 0.3 * g, 0))
	# lamento (aullido): echa la cabeza atrás y abre los brazos
	var esp := _w_esp
	_r("cabeza", Vector3(-0.9 * esp, 0, 0))
	_r("torso", Vector3(-0.3 * esp, 0, 0))
	_r("brazo_i", Vector3(-0.3 * esp, 0, -0.55 * esp))
	_r("brazo_d", Vector3(-0.3 * esp, 0, 0.55 * esp))
	# muere: se dobla hacia adelante y el halo cae
	_r("torso", Vector3(1.1 * _w_ko, 0, 0))
	_o("torso", Vector3(0, -alto * 0.15 * _w_ko, 0))
	_o("halo", Vector3(0, -alto * 0.12 * _w_ko, 0))
	_r("halo", Vector3(0.8 * _w_ko, 0, 0))


# ------------------------------------------------------------------ ataque a distancia (tiro_hielo.gd)

func _tiro(delta: float) -> void:
	var tiro := m.get_node_or_null("TiroHielo")
	var p := -1.0
	var que := ""
	var sale := false
	if tiro != null:
		p = float(tiro.get("progreso"))
		que = str(tiro.get("tipo"))
		sale = tiro.get("disparo") == true
	var cf: float = _carga_tiro(que)
	var c := 0.0
	if p >= 0.0:
		c = smoothstep(0.0, cf, p) * (1.0 - smoothstep(cf, minf(1.0, cf + 0.3), p))
	_w_tcarga = lerpf(_w_tcarga, c, clampf(delta * 12.0, 0.0, 1.0))
	if sale:
		_w_tiro = 1.0
	_w_tiro = maxf(0.0, _w_tiro - delta * (5.0 if que == "caramb" else 2.5))
	var tc := _w_tcarga
	var tg := _w_tiro
	if tc < 0.001 and tg < 0.001:
		return
	_pose_tiro(tc, tg)


## Pose del ataque a distancia: tc = carga (0..1), tg = disparo (1 al salir, baja solo).
func _pose_tiro(tc: float, tg: float) -> void:
	match tipo:
		"flota":                                        # carámbanos: apuntan al frente y salen de a uno
			_o("nucleo", Vector3(0, alto * 0.05 * tc, -alto * 0.08 * tc - alto * 0.06 * tg))
			for i in 10:
				var n := "caramb_c" if i == 9 else "caramb%d" % i
				_r(n, Vector3(-1.15 * tc, 0, sin(_t * 30.0 + float(i)) * 0.06 * tc))
			_s("ojo", Vector3(1.0 + tc * 0.15, 1.0 + tc * 0.15 - tg * 0.3, 1.0))
		"espectro":                                     # alza el farol y lo empuja hacia adelante
			_r("brazo_d", Vector3(-1.5 * tc - 0.4 * tg, 0.25 * tc, 0))
			_r("farol", Vector3(1.3 * tc, 0, 0))
			_r("cabeza", Vector3(-0.15 * tc + 0.15 * tg, 0.2 * tc, 0))
			_r("cuerpo", Vector3(-0.1 * tc + 0.18 * tg, 0, 0))
			_o("cuerpo", Vector3(0, alto * 0.05 * tc, 0))
		"puntas":                                       # puños arriba y al suelo: sale la fila
			_r("brazo_i", Vector3(-2.6 * tc - 1.0 * tg, 0, 0.3 * tc))
			_r("brazo_d", Vector3(-2.6 * tc - 1.0 * tg, 0, -0.3 * tc))
			_r("torso", Vector3(-0.2 * tc + 0.45 * tg, 0, 0))
			_r("cabeza", Vector3(-0.15 * tc + 0.25 * tg, 0, 0))
		"arana", "cria":                                # se encabrita, abre los colmillos y escupe
			_r("cuerpo", Vector3(-0.3 * tc + 0.25 * tg, 0, 0))
			_o("cuerpo", Vector3(0, alto * 0.06 * tc, alto * 0.06 * tg))
			_r("abdomen", Vector3(0.25 * tc, 0, 0))
			_r("queli_i", Vector3(-0.3 * tc + 0.4 * tg, 0, -0.45 * tc))
			_r("queli_d", Vector3(-0.3 * tc + 0.4 * tg, 0, 0.45 * tc))
			for lado in ["i", "d"]:
				_pata("pata_%s0" % lado, 0.5 * tc, 0.0)
		"golem":                                        # arranca el peñasco y lo lanza por arriba
			_r("brazo_d", Vector3(-2.7 * tc - 0.9 * tg, 0, 0.2 * tc))
			_r("torso", Vector3(-0.2 * tc + 0.35 * tg, -0.3 * tc + 0.3 * tg, 0))
			_r("brazo_i", Vector3(-0.4 * tc, 0, -0.3 * tc))
			_r("cabeza", Vector3(-0.2 * tc + 0.2 * tg, 0, 0))
		"vigia":                                        # se encorva y mira: el rayo sale de la rendija
			_r("torso", Vector3(0.2 * tc - 0.15 * tg, 0, 0))
			_r("cabeza", Vector3(0.15 * tc - 0.25 * tg, 0, sin(_t * 40.0) * 0.03 * tc))
			_r("brazo_i", Vector3(-0.2 * tc, 0, -0.35 * tc))
			_r("brazo_d", Vector3(-0.2 * tc, 0, 0.35 * tc))
			_r("halo", Vector3(0, 0, _t * 2.0 * tc))
