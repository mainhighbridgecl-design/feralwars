extends Node3D
## Lo que arde y lo que da corriente en los ataques del Tigre (fuego, el mismo del uppercut del Cangrejo boxeador) y de la Pantera (electricidad).
## Cada ataque trae su guion en juego/datos/ataques_*_muay_thai.json («efectos»: qué, cuándo, dónde y con cuánta fuerza), que sale de
## herramientas/muay_thai_guion.py: es el mismo con que se filman sus videos. Acá se dibuja cada cosa con las partículas de luces_suaves.gd, con
## relámpagos (rayos_vivos.gd) y, en la ulti, con el dragón (dragon_ulti.gd).
##     fx.empieza(guion)        al empezar un clip
##     fx.paso(t)               cada cuadro, después de mover los huesos; t: segundo del clip
##     fx.cortar()              se terminó o se lo cortaron
## Los lugares van medidos desde donde está parado, a su tamaño 1, con +x a su izquierda y +z hacia adelante. Los segundos son del clip.

const Luz := preload("res://juego3d/combate/luces_suaves.gd")
const Rayos := preload("res://juego3d/combate/rayos_vivos.gd")
const Dragon := preload("res://juego3d/combate/dragon_ulti.gd")

const BRAVO := [[0.0, Color(1.0, 0.72, 0.30, 0.0)], [0.10, Color(1.0, 0.60, 0.16, 0.85)], [0.35, Color(1.0, 0.30, 0.04, 0.80)], [0.70, Color(0.78, 0.10, 0.02, 0.55)],
	[1.0, Color(0.26, 0.03, 0.02, 0.0)]]
const SECO := [[0.0, Color(0.12, 0.07, 0.06, 0.0)], [0.2, Color(0.13, 0.08, 0.07, 0.40)], [1.0, Color(0.26, 0.21, 0.20, 0.0)]]
const PLASMA := [[0.0, Color(0.85, 0.97, 1.0, 0.0)], [0.10, Color(0.72, 0.92, 1.0, 0.90)], [0.40, Color(0.24, 0.58, 1.0, 0.75)], [1.0, Color(0.22, 0.16, 0.85, 0.0)]]
const CHISPA_R := [[0.0, Color(0.95, 1.0, 1.0, 1.0)], [0.4, Color(0.50, 0.82, 1.0, 1.0)], [1.0, Color(0.16, 0.30, 1.0, 0.0)]]
const MOTA := [[0.0, Color(0.60, 0.90, 1.0, 0.0)], [0.2, Color(0.75, 0.95, 1.0, 1.0)], [0.7, Color(0.35, 0.65, 1.0, 0.9)], [1.0, Color(0.25, 0.25, 1.0, 0.0)]]
const HUMO_R := [[0.0, Color(0.55, 0.65, 0.85, 0.0)], [0.15, Color(0.55, 0.65, 0.85, 0.30)], [1.0, Color(0.70, 0.78, 0.95, 0.0)]]
const CLARO := Color(0.72, 0.92, 1.0)
const CIAN := Color(0.30, 0.74, 1.0)
const AZUL := Color(0.15, 0.42, 1.0)
const VIOLETA := Color(0.55, 0.32, 1.0)
const NARANJA := Color(1.0, 0.46, 0.08)
const NUCLEO := [Color(1.0, 0.90, 0.52), Color(0.94, 0.98, 1.0)]      # el centro de una grieta de fuego y el de un relámpago
const TOPE := [760, 460, 230, 90]    # pedazos de relámpago a la vez, según la calidad
const CUANTAS := [1.0, 0.68, 0.40, 0.20]      # partículas, según la calidad
const CUERPO := ["Cadera", "Pecho", "Cabeza", "BrazoD", "BrazoI", "CanillaD", "CanillaI"]
const PIES := "_pies"

var fuego := true
var e := 1.6                         # el tamaño del mob
var kit: Node3D = null               # muay_thai.gd

var _guion: Array = []
var _i := 0
var _t := 0.0
var _base := Transform3D.IDENTITY
var _ix := {}                        # hueso -> su número
var _pega := {}                      # hueso -> nodo que lo sigue
var _chorros: Array = []             # lo que sigue saliendo: se corta si le cortan el ataque
var _cintas: Array = []              # [cinta, hueso, hasta qué segundo]
var _luego: Array = []               # [segundo, qué hacer]
var _rayos: Rayos = null
var _dragon: Dragon = null
var _d := {}                         # la ulti en curso


func preparar(k: Node3D, es_fuego: bool, escala: float) -> void:
	kit = k
	fuego = es_fuego
	e = escala


func _exit_tree() -> void:
	cortar()
	if _rayos != null and is_instance_valid(_rayos):
		_rayos.queue_free()
	_rayos = null


func empieza(guion: Array) -> void:
	cortar()
	_guion = guion
	_i = 0
	_t = 0.0


func cortar() -> void:
	_guion = []
	_luego.clear()
	for c in _chorros:
		if is_instance_valid(c):
			c.apagar()
	_chorros.clear()
	for c in _cintas:
		if is_instance_valid(c[0]):
			c[0].sigue = false
	_cintas.clear()
	if _rayos != null and is_instance_valid(_rayos):
		_rayos.cortar()
	if _dragon != null and is_instance_valid(_dragon):
		if _dragon.get_meta(&"t", 0.0) < 0.1:              # todavía no salía
			_dragon.queue_free()
			_dragon = null
			_d = {}


func _process(delta: float) -> void:
	if not _d.is_empty():
		_volar(delta)


func paso(t: float) -> void:
	_t = t
	for n in _pega:
		(_pega[n] as Node3D).global_position = _hueso(n)
	if _i < _guion.size() or not _luego.is_empty():
		_ubicar()
	while _i < _guion.size() and float(_guion[_i][1]["t"]) <= t:
		var q: Array = _guion[_i]
		_i += 1
		if kit._se_ve:
			_hacer(str(q[0]), q[1])
	for k in range(_luego.size() - 1, -1, -1):
		if t >= float(_luego[k][0]):
			var f: Callable = _luego[k][1]
			_luego.remove_at(k)
			f.call()
	for k in range(_cintas.size() - 1, -1, -1):
		var c: Array = _cintas[k]
		if not is_instance_valid(c[0]) or t > float(c[2]):
			if is_instance_valid(c[0]):
				c[0].sigue = false
			_cintas.remove_at(k)
		else:
			c[0].agregar(_hueso(str(c[1])))


func _hacer(q: String, d: Dictionary) -> void:
	match q:
		"arde": _arde(d)
		"enciende": _golpe(_hueso(str(d["n"])), Vector3.UP, float(d["k"]))
		"estela": _estela(d)
		"junta": _junta(d)
		"aura": _aura(_dura(d), float(d["k"]), float(d.get("r", 0.75)))
		"golpe": _golpe(_lug(d["p"]), _rumbo(d.get("d", [0, 0, 1])), float(d["k"]))
		"piso": _piso(_lug(d["p"], true), float(d["r"]) * e, float(d["k"]), int(d.get("grietas", 1)) == 1)
		"columna": _columna(d)
		"bala": _bala(d)
		"onda": _onda(d)
		"zona": _zona(d)
		"rayo": _rayo(d)
		"chispazo": _chispazo(float(d.get("dura", 0.25)), float(d["k"]))
		"polvo": _polvo(_lug(d["p"], true), float(d["k"]))
		"llamarada": _llamarada(_lug(d["p"], true), float(d["k"]))
		"estalla": _estalla(_lug(d["p"]), float(d["k"]))
		"corriente": _corriente(d)
		"surco": _surco(d)
		"tajos": _tajos(d)
		"hilo": _hilo(d)
		"soplo": _soplo(d)
		"bolita": _bolita(d)
		"dragon": _soltar_dragon(d)


# ------------------------------------------------------------------ medidas

func _cal() -> int:
	return clampi(int(kit._calidad), 0, 3)


func _n(x: float) -> int:
	return maxi(1, int(round(x * float(CUANTAS[_cal()]))))


func _w() -> Node:
	return kit._mundo()


## Desde dónde se miden los lugares: donde queda parado cuando ya decidió hacia dónde pega.
func _ubicar() -> void:
	var ataca: bool = not kit._a.is_empty()
	var d: Vector3 = kit._dir if ataca else kit._frente()
	var o: Vector3 = kit._base() if ataca else kit.m.global_position
	_base = Transform3D(Basis(Vector3.UP.cross(d), Vector3.UP, d), o)


func _lug(p: Array, suelo := false) -> Vector3:
	var v := _base * (Vector3(float(p[0]), float(p[1]), float(p[2])) * e)
	if suelo:
		v.y = float(kit._suelo(v)) + 0.05
	return v


func _rumbo(d: Array) -> Vector3:
	return (_base.basis * Vector3(float(d[0]), float(d[1]), float(d[2]))).normalized()


## Dónde está ahora una parte de su cuerpo.
func _hueso(n: String) -> Vector3:
	if n == PIES or kit.esq == null:
		return kit.m.global_position + Vector3.UP * 0.05
	if not _ix.has(n):
		_ix[n] = kit.esq.find_bone(n)
	var i := int(_ix[n])
	if i < 0:
		return kit.m.global_position + Vector3.UP * 1.1 * e
	return (kit.esq.global_transform * kit.esq.get_bone_global_pose(i)).origin


func _sigue(n: String) -> Node3D:
	if not _pega.has(n):
		var q := Node3D.new()
		q.top_level = true
		add_child(q)
		_pega[n] = q
	(_pega[n] as Node3D).global_position = _hueso(n)
	return _pega[n]


## Cuántos segundos de verdad hay entre dos segundos del clip: mientras se prepara va más lento o más rápido.
func _real(a: float, b: float) -> float:
	var r: Array = kit._a.get("ritmos", [])
	if r.is_empty():
		return maxf(0.02, (b - a) / maxf(0.1, float(kit._ritmo)))
	var s := 0.0
	for i in r.size():
		var x0 := maxf(a, float(r[i][0]))
		var x1 := b if i == r.size() - 1 else minf(b, float(r[i + 1][0]))
		if x1 > x0:
			s += (x1 - x0) / maxf(0.1, float(r[i][1]))
	return maxf(0.02, s)


func _dura(d: Dictionary) -> float:
	return _real(maxf(_t, float(d["t"])), float(d["t1"]))


## Suelta algo que dura: si le cortan el ataque, se apaga.
func _pone(c: Node3D) -> Node3D:
	_chorros.append(c)
	if _chorros.size() > 40:
		_chorros = _chorros.filter(func(q: Variant) -> bool: return is_instance_valid(q))
	return c


func _r() -> Rayos:
	if _rayos == null or not is_instance_valid(_rayos):
		_rayos = Rayos.new(NUCLEO[0] if fuego else NUCLEO[1], TOPE[_cal()])
		_w().add_child(_rayos)
	return _rayos


## El ancho de una tira, desde el grueso que tiene en el video.
func _an(x: float) -> float:
	return x * e * 5.2


func _luz(p: Vector3, fuerza: float, alcance: float, dura: float) -> void:
	if _cal() < 2:
		Luz.relampago(_w(), p, Color(1.0, 0.50, 0.18) if fuego else Color(0.36, 0.62, 1.0), fuerza, alcance * e * 0.8, dura)


# ------------------------------------------------------------------ los ladrillos: llamas, lenguas y brasas; descarga, chispas y motas

func _llama(donde: Node3D, d: Dictionary) -> Node3D:
	var q := {"tex": "fogata", "tapa": 0.55, "curva": "llama", "color": Luz.FUEGO} if fuego else {"tex": "fogata", "tapa": 0.35, "curva": "llama", "color": PLASMA, "gira": 260.0}
	q.merge(d, true)
	return Luz.soltar_en(donde, Vector3.ZERO, q)


func _llama_en(p: Vector3, d: Dictionary) -> Node3D:
	var q := {"tex": "fogata", "tapa": 0.55, "curva": "llama", "color": Luz.FUEGO} if fuego else {"tex": "fogata", "tapa": 0.35, "curva": "llama", "color": PLASMA, "gira": 260.0}
	q.merge(d, true)
	return Luz.soltar(_w(), p, q)


func _lengua_en(p: Vector3, d: Dictionary) -> Node3D:
	var q := {"tex": "llama", "tapa": 0.6, "larga": 1.6, "curva": "llama", "color": Luz.FUEGO}
	q.merge(d, true)
	return Luz.soltar(_w(), p, q)


func _chispas_en(p: Vector3, d: Dictionary) -> Node3D:
	var q := {"tex": "trazo", "larga": 4.5, "color": Luz.CHISPA} if fuego else {"tex": "trazo", "larga": 6.0, "color": CHISPA_R}
	q.merge(d, true)
	return Luz.soltar(_w(), p, q)


## La estela: llamas que se deshilachan (como las espiras del Cangrejo) o una cinta de luz.
func _cinta(dura: float, grosor: float) -> Luz.Cinta:
	var c := Luz.cinta(_w(), fuego, dura, grosor, Color(1, 1, 1, 0.95) if fuego else Color(CIAN, 0.95))
	if fuego:
		(c.material_override as ShaderMaterial).set_shader_parameter("escala", 2.2)
		(c.material_override as ShaderMaterial).set_shader_parameter("viva", 1.0)
	return c


func _humo_en(p: Vector3, d: Dictionary) -> void:
	if _cal() < 3:
		var q := {"tex": "humo", "tapa": 1.0, "curva": "crece", "gira": 30.0, "color": SECO if fuego else HUMO_R}
		q.merge(d, true)
		Luz.soltar(_w(), p, q)


# ------------------------------------------------------------------ su cuerpo

## Una parte del cuerpo encendida: es la que va a pegar.
func _arde(d: Dictionary) -> void:
	var n := str(d["n"])
	var k := float(d["k"])
	var s := _dura(d)
	var a := _sigue(n)
	if fuego:
		_pone(_llama(a, {"n": _n(30.0 * sqrt(k)), "vida": 0.36, "dura": s, "r": 0.10 * k * e, "abre": 35.0, "vel": [0.4 * e, 1.4 * e], "grav": Vector3(0, 1.6 * e, 0), "tam": [0.19 * k * e, 0.46 * k * e]}))
		if _cal() == 0:
			_pone(Luz.soltar_en(a, Vector3.ZERO, {"tex": "trazo", "larga": 4.0, "n": 7, "vida": 0.6, "dura": s, "r": 0.12 * k * e, "abre": 120.0, "vel": [0.5 * e, 2.2 * e], "grav": Vector3(0, -2.0, 0),
					"tam": [0.04 * e, 0.08 * e], "color": Luz.CHISPA}))
		return
	_pone(_llama(a, {"n": _n(11.0 * sqrt(k)), "vida": 0.19, "dura": s, "r": 0.09 * k * e, "abre": 180.0, "vel": [0.2 * e, 0.8 * e], "tam": [0.17 * k * e, 0.36 * k * e]}))
	_r().poner(s, false, func(q: Rayos, _f: float) -> void:
		var p := _hueso(n)
		for _k in (2 if _cal() < 2 else 1):
			q.arco(p, randf_range(0.12, 0.22) * k * e, _an(0.0065 * sqrt(k)), Color(CIAN, 0.95))
		if randf() < 0.45:
			q.rayo(p, p + Rayos._al_azar() * 0.55 * k * e, _an(0.007), Color(AZUL if randf() < 0.7 else VIOLETA, 1.0), 1))


## Lo que deja al pasar el puño, la canilla o la cola.
func _estela(d: Dictionary) -> void:
	var n := str(d["n"])
	var k := float(d["k"])
	var s := _dura(d)
	if _cal() < 3:
		var c := _cinta(0.10 + 0.6 * float(d.get("dura", 0.15)), (0.15 if fuego else 0.10) * minf(k, 1.8) * e)
		c.agregar(_hueso(n))
		_cintas.append([c, n, float(d["t1"])])
	_pone(_llama(_sigue(n), {"n": _n((34.0 if fuego else 16.0) * minf(k, 2.0)), "vida": 0.26 if fuego else 0.17, "dura": s, "r": 0.06 * e, "abre": 180.0, "vel": [0.05, 0.6 * e], "grav": Vector3(0, 1.2 * e if fuego else 0.0, 0),
			"tam": [0.24 * minf(k, 1.8) * e, 0.54 * minf(k, 1.8) * e]}))
	if not fuego:
		var antes := []
		_r().poner(s + 0.10, false, func(q: Rayos, f: float) -> void:
			antes.push_front(_hueso(n))
			if antes.size() > 7:
				antes.pop_back()
			var p := PackedVector3Array()
			for v in antes:
				p.append(Vector3(v) + Rayos._al_azar() * 0.05 * k * e)
			q.linea(p, _an(0.014 * k), Color(CIAN, minf(1.0, f * 3.0)), 0.1))


## La energía viene de todos lados hacia la mano.
func _junta(d: Dictionary) -> void:
	var n := str(d["n"])
	var k := float(d["k"])
	var s := _dura(d)
	var a := _sigue(n)
	var r := minf(1.5, 1.35 * k) * e
	_pone(Luz.soltar_en(a, Vector3.ZERO, {"tex": "trazo", "larga": 5.0, "n": _n(40.0 * k), "vida": 0.38, "dura": maxf(0.05, s - 0.10), "forma": "bola", "r": r, "afuera": true, "abre": 4.0, "vel": [-r / 0.36, -r / 0.46],
			"tam": [0.05 * e, 0.10 * e], "curva": "brilla", "color": Luz.ORO if fuego else MOTA}))
	_pone(_llama(a, {"n": _n(24.0 * k), "vida": 0.34, "dura": s, "r": 0.13 * k * e, "abre": 60.0, "vel": [0.3 * e, 1.3 * e], "grav": Vector3(0, 1.2 * e if fuego else 0.0, 0), "tam": [0.24 * k * e, 0.60 * k * e]}))
	var fin := float(d["t1"])
	_luego.append([fin - 0.05, func() -> void: Luz.destello(_w(), _hueso(n), 1.9 * k * e, 0.16, Color(1.0, 0.86, 0.5, 1.0) if fuego else Color(0.75, 0.93, 1.0, 1.0))])
	if fuego:
		return
	_r().poner(s, false, func(q: Rayos, f: float) -> void:
		var p := _hueso(n)
		for _k in int(1.0 + 3.0 * (1.0 - f)):
			q.rayo(p + Rayos._al_azar().normalized() * randf_range(0.5, 1.3) * k * e, p, _an(0.009), Color(AZUL if randf() < 0.6 else VIOLETA, 1.0), 2, 0.18)
		for _k in 2:
			q.arco(p, (0.10 + 0.16 * (1.0 - f)) * k * e, _an(0.009), Color(CIAN, 1.0)))


## Todo él encendido.
func _aura(s: float, k: float, r: float) -> void:
	if fuego:
		_pone(_aro_de_llamas(_sigue(PIES), s, k, r))
		if _cal() < 2:
			_pone(Luz.soltar_en(_sigue(PIES), Vector3.UP * 0.4 * e, {"tex": "chispa", "n": _n(16.0 * k), "vida": 1.0, "dura": s, "r": r * e, "abre": 25.0, "vel": [0.8 * e, 2.4 * e], "tam": [0.05 * e, 0.11 * e], "curva": "brilla", "color": Luz.ORO}))
		return
	_pone(Luz.soltar_en(_sigue(PIES), Vector3.UP * 0.2, {"tex": "destello", "n": _n(20.0 * k), "vida": 0.9, "dura": s, "r": r * 1.2 * e, "abre": 14.0, "vel": [0.8 * e, 2.8 * e], "tam": [0.06 * e, 0.16 * e], "curva": "brilla", "color": MOTA}))
	_r().poner(s, false, func(q: Rayos, f: float) -> void:
		var pie: Vector3 = kit.m.global_position + Vector3.UP * 0.05
		var se := minf(1.0, f * 6.0)
		for _k in int(1.0 + 2.5 * k):
			var g := randf() * TAU
			var a := pie + Vector3(sin(g), 0, cos(g)) * r * randf_range(0.5, 1.3) * e
			var g2 := g + randf_range(-0.7, 0.7)
			q.rayo(a, a + Vector3(sin(g2), 0, cos(g2)) * randf_range(0.5, 1.2) * k * e, _an(0.009), Color(AZUL, 0.9 * se), 1, 0.2, true)
		for _k in int(2.0 + 3.5 * k):
			q.arco(_hueso(CUERPO[randi() % CUERPO.size()]), randf_range(0.22, 0.40) * e, _an(0.0075), Color(CIAN, 0.9 * se))
		if randf() < 0.5 * k:
			var g := randf() * TAU
			q.rayo(pie + Vector3(sin(g), 0, cos(g)) * r * 1.4 * e, _hueso(CUERPO[randi() % 5]), _an(0.012), Color(CIAN, se), 2, 0.16))


func _aro_de_llamas(donde: Node3D, s: float, k: float, r: float) -> Node3D:
	return Luz.soltar_en(donde, Vector3.UP * 0.05, {"tex": "llama", "tapa": 0.6, "larga": 1.6, "n": _n(44.0 * k), "vida": 0.58, "dura": s, "forma": "anillo", "r": r * e, "hueco": 0.86, "abre": 8.0, "vel": [1.0 * e, 2.9 * e],
			"tam": [0.26 * sqrt(k) * e, 0.62 * sqrt(k) * e], "curva": "llama", "color": Luz.FUEGO})


func _chispazo(s: float, k: float) -> void:
	_aura(s, 0.8 * k, 0.75)
	Luz.destello(_w(), _hueso("Pecho"), 3.0 * k * e, 0.18, Color(1.0, 0.82, 0.45, 0.9) if fuego else Color(0.70, 0.90, 1.0, 0.95))


# ------------------------------------------------------------------ donde pega

func _golpe(p: Vector3, d: Vector3, k: float) -> void:
	var c := pow(k, 0.6)
	var w := _w()
	Luz.destello(w, p, 1.9 * c * e, 0.14, Color(1.0, 0.84, 0.48, 1.0) if fuego else Color(0.74, 0.93, 1.0, 1.0))
	Luz.destello(w, p, 1.6 * c * e, 0.26, Color(1.0, 0.42, 0.08, 0.45) if fuego else Color(0.20, 0.55, 1.0, 0.50), "suave")
	_llama_en(p, {"n": _n((20.0 if fuego else 9.0) * k + 4.0), "vida": 0.40 if fuego else 0.24, "r": 0.06 * e, "dir": d + Vector3.UP * 0.15, "abre": 110.0, "vel": [1.3 * e, 5.4 * e], "freno": 5.5, "tam": [0.28 * c * e, 0.84 * c * e]})
	if _cal() < 3:
		_chispas_en(p, {"n": _n(26.0 * k + 6.0), "vida": 0.55, "r": 0.05 * e, "dir": d + Vector3.UP * 0.25, "abre": 75.0, "vel": [2.5 * e, 9.0 * e], "grav": Vector3(0, -8.0, 0), "freno": 1.6, "tam": [0.05 * e, 0.10 * e]})
		Luz.aro(w, p, d, 0.12 * e, 1.0 * c * e, 0.28, Color(1.0, 0.55, 0.14, 0.9) if fuego else Color(0.45, 0.82, 1.0, 0.95))
	if k >= 0.8:
		_luz(p, 1.6 * k, 4.6, 0.30)
	if not fuego:
		_r().poner(0.17, true, func(q: Rayos, f: float) -> void:
			for i in int((4.0 + 5.0 * k) * (1.0 if _cal() < 2 else 0.5)):
				q.rayo(p, p + (d * 0.55 + Rayos._al_azar()).normalized() * randf_range(0.45, 1.35) * c * e, _an((0.015 if i < 2 else 0.009) * c * (0.4 + 0.6 * f)), Color(CLARO if i < 2 else AZUL if i % 3 else VIOLETA, 0.3 + 0.7 * f), 2))


## Un pisotón, o algo que cae: el fuego se abre en rueda y el piso se raja.
func _piso(p: Vector3, r: float, k: float, grietas := true) -> void:
	var c := sqrt(k)
	var w := _w()
	Luz.onda(w, p, 0.25 * e, 1.5 * r, 0.42, Color(1.0, 0.50, 0.12, 0.95) if fuego else Color(0.42, 0.80, 1.0, 0.95))
	if _cal() < 2:
		Luz.onda(w, p + Vector3.UP * 0.03, 0.25 * e, 2.1 * r, 0.58, Color(1.0, 0.36, 0.06, 0.6) if fuego else Color(0.25, 0.55, 1.0, 0.6))
	Luz.destello(w, p + Vector3.UP * 0.25 * e, 2.6 * c * e, 0.17, Color(1.0, 0.82, 0.45, 0.95) if fuego else Color(0.74, 0.92, 1.0, 0.95))
	Luz.mancha(w, p, 0.95 * r, 2.6, Color(0.10, 0.06, 0.05, 0.55) if fuego else Color(0.06, 0.08, 0.14, 0.45))
	_llama_en(p, {"n": _n((44.0 if fuego else 18.0) * k), "vida": 0.60 if fuego else 0.30, "forma": "anillo", "r": 0.30 * r, "afuera": true, "alza": 0.55, "abre": 14.0, "vel": [1.8 * r, 4.2 * r], "freno": 4.0, "tam": [0.40 * c * e, 1.0 * c * e],
			"color": BRAVO if fuego else PLASMA})
	if fuego:
		_lengua_en(p, {"n": _n(34.0 * k), "vida": 0.56, "forma": "anillo", "r": 0.45 * r, "abre": 12.0, "vel": [1.6 * e, 4.4 * e], "tam": [0.34 * c * e, 0.84 * c * e]})
	if _cal() < 3:
		_chispas_en(p, {"n": _n(42.0 * k), "vida": 0.85, "r": 0.2 * e, "abre": 62.0, "vel": [2.5 * e, 8.5 * e], "grav": Vector3(0, -10.0, 0), "tam": [0.05 * e, 0.11 * e]})
		_humo_en(p, {"n": _n(14.0 * k), "vida": 1.1, "forma": "anillo", "r": 0.4 * r, "afuera": true, "alza": 0.3, "abre": 20.0, "vel": [1.0 * r, 2.8 * r], "freno": 2.6, "tam": [0.5 * c * e, 1.3 * c * e]})
	_luz(p + Vector3.UP * 0.5 * e, 2.0 * k, 5.5, 0.6)
	if grietas and _cal() < 3:
		_grietas(p, r, c)


func _grietas(p: Vector3, r: float, c: float) -> void:
	var rajas := _rajas(p, r, c)
	_r().poner(1.5 if fuego else 0.85, true, func(q: Rayos, f: float) -> void:
		for i in (rajas.size() if fuego else int(rajas.size() * (0.4 + 0.6 * f))):
			var l: PackedVector3Array = rajas[i] if fuego else _raja(p, r, i, rajas.size())
			q.linea(l, _an((0.016 if fuego else 0.012) * c * (0.4 + 0.6 * f)), Color(NARANJA if fuego else CIAN if i % 3 else VIOLETA, minf(1.0, f * 1.6)), 0.1, true))


func _rajas(p: Vector3, r: float, c: float) -> Array:
	var o := []
	var m := int((7.0 if _cal() < 2 else 5.0) * c) + 2
	for i in m:
		o.append(_raja(p, r, i, m))
	return o


func _raja(p: Vector3, r: float, i: int, m: int) -> PackedVector3Array:
	var g := TAU * (i + randf_range(-0.3, 0.3)) / m
	var l := Rayos.quiebra(p, p + Vector3(sin(g), 0, cos(g)) * randf_range(0.6, 1.45) * r, 0.14, 3)
	for k in l.size():
		l[k].y = p.y + 0.02
	return l


## Una columna que sube del piso. esp: con dos espiras alrededor, como el uppercut del Cangrejo.
func _columna(d: Dictionary) -> void:
	var p := _lug(d["p"], true)
	var s := float(d["dura"])
	var r := float(d["r"]) * e
	var alto := float(d["alto"])
	var k := float(d["k"])
	var c := sqrt(k)
	Luz.onda(_w(), p, 0.3 * e, r * 2.6, 0.5, Color(1.0, 0.46, 0.10, 0.95) if fuego else Color(0.42, 0.80, 1.0, 0.95))
	Luz.mancha(_w(), p, r * 1.5, 2.4, Color(0.10, 0.06, 0.05, 0.50) if fuego else Color(0.06, 0.08, 0.14, 0.40))
	_pone(_llama_en(p, {"n": _n((64.0 if fuego else 26.0) * k), "vida": 0.60 if fuego else 0.26, "dura": s, "forma": "anillo", "r": r, "abre": 9.0, "vel": [2.2 * alto * e, 5.6 * alto * e], "tam": [0.50 * c * e, 1.12 * c * e]}))
	if fuego:
		_pone(_lengua_en(p, {"n": _n(38.0 * k), "vida": 0.52, "dura": s, "forma": "anillo", "r": r * 1.05, "abre": 8.0, "vel": [3.0 * alto * e, 6.8 * alto * e], "tam": [0.42 * c * e, 0.95 * c * e]}))
		_humo_en(p + Vector3.UP * 0.5 * e, {"n": _n(12.0 * k), "vida": 0.95, "dura": s, "r": r * 0.8, "abre": 14.0, "vel": [2.0 * alto * e, 4.6 * alto * e], "tam": [0.6 * c * e, 1.4 * c * e]})
	else:
		_pone(Luz.soltar(_w(), p, {"tex": "destello", "n": _n(50.0 * k), "vida": 0.8, "dura": s, "r": r * 1.1, "abre": 9.0, "vel": [2.0 * alto * e, 6.4 * alto * e], "tam": [0.08 * e, 0.20 * e], "curva": "brilla", "color": MOTA}))
		_r().poner(s, false, func(q: Rayos, f: float) -> void:
			for i in int(1.0 + 2.0 * k):
				q.rayo(p + Vector3(randfn(0.0, 0.9), 11.0, randfn(0.0, 0.9)) * e, p + Vector3(randfn(0.0, 0.12), 0.0, randfn(0.0, 0.12)) * e, _an((0.030 if i == 0 else 0.014) * c * (0.45 + 0.55 * f)), Color(CLARO if i == 0 else CIAN, 0.4 + 0.6 * f), 6 if i == 0 else 3, 0.11))
	_luz(p + Vector3.UP * 1.1 * alto * e, 2.2 * k, 6.5, s + 0.4)
	if int(d.get("esp", 1)) == 1 and _cal() < 3:
		_espiras(p, r, alto, k)


func _espiras(p: Vector3, r: float, alto: float, k: float) -> void:
	var c := sqrt(k)
	var w := _w()
	for j in 2:
		var lleva := [_cinta(0.36, 0.19 * c * e), 0.0]
		var a := Kit.animado(w, p, 1.7)
		_llama(a, {"n": _n((44.0 if fuego else 18.0) * k), "vida": 0.52 if fuego else 0.22, "dura": 0.52, "r": 0.08 * e, "abre": 40.0, "vel": [0.1 * e, 0.8 * e], "grav": Vector3(0, 0.6, 0), "tam": [0.34 * c * e, 0.82 * c * e]})
		a.paso = func(n: Node3D, f: float, _dt: float) -> void:
			var u := clampf(f * 1.7 / 0.52, 0.0, 1.0)
			for i in 5:                                    # da casi una vuelta en cada cuadro: la cinta lleva puntos intermedios
				var x := lerpf(float(lleva[1]), u, (i + 1) / 5.0)
				var g := TAU * 2.35 * (1.0 - pow(1.0 - x, 1.7)) + PI * j
				var rr := r * 1.35 * (1.0 - 0.32 * x)
				n.global_position = p + Vector3(sin(g) * rr, (0.15 + 2.0 * alto * x) * e, cos(g) * rr)
				if u < 1.0 and is_instance_valid(lleva[0]):
					lleva[0].agregar(n.global_position)
			lleva[1] = u
			if u >= 1.0 and is_instance_valid(lleva[0]):
				lleva[0].sigue = false


## Un fogonazo que sale del piso.
func _llamarada(p: Vector3, k: float) -> void:
	var c := sqrt(k)
	if fuego:
		_lengua_en(p, {"n": _n(30.0 * k), "vida": 0.50, "r": 0.45 * c * e, "abre": 22.0, "vel": [2.6 * e, 7.5 * e], "tam": [0.34 * c * e, 0.90 * c * e]})
		_llama_en(p, {"n": _n(18.0 * k), "vida": 0.55, "r": 0.45 * c * e, "abre": 26.0, "vel": [1.5 * e, 4.6 * e], "tam": [0.40 * c * e, 1.0 * c * e], "color": BRAVO})
	else:
		Luz.soltar(_w(), p, {"tex": "destello", "n": _n(26.0 * k), "vida": 0.7, "r": 0.6 * c * e, "abre": 20.0, "vel": [2.0 * e, 6.5 * e], "tam": [0.08 * e, 0.20 * e], "curva": "brilla", "color": MOTA})


## Fuego: una bola que revienta. Electricidad: le contesta el cielo.
func _estalla(p: Vector3, k: float) -> void:
	var c := sqrt(k)
	var w := _w()
	Luz.destello(w, p, 3.0 * c * e, 0.17, Color(1.0, 0.85, 0.50, 1.0) if fuego else Color(0.78, 0.94, 1.0, 1.0))
	Luz.destello(w, p, 3.4 * c * e, 0.55, Color(1.0, 0.38, 0.06, 0.40) if fuego else Color(0.18, 0.50, 1.0, 0.45), "suave")
	_luz(p, 3.0 * k, 7.5, 0.7)
	_chispas_en(p, {"n": _n(48.0 * k), "vida": 0.9, "r": 0.2 * e, "abre": 180.0, "vel": [3.0 * e, 11.0 * e], "grav": Vector3(0, -9.0, 0), "freno": 1.0, "tam": [0.05 * e, 0.11 * e]})
	if fuego:
		_llama_en(p, {"n": _n(46.0 * k), "vida": 0.62, "r": 0.25 * c * e, "abre": 180.0, "vel": [1.4 * e, 6.6 * e], "freno": 3.8, "grav": Vector3(0, 1.5 * e, 0), "tam": [0.50 * c * e, 1.40 * c * e], "color": BRAVO})
		_humo_en(p, {"n": _n(12.0 * k), "vida": 1.1, "r": 0.3 * c * e, "abre": 180.0, "vel": [0.8 * e, 3.2 * e], "freno": 2.0, "tam": [0.7 * c * e, 1.7 * c * e]})
		return
	_del_cielo(p, 1.5 * k, 0.30)


## Un rayo que cae del cielo hasta ahí.
func _del_cielo(p: Vector3, k: float, s: float) -> void:
	var de := p + Vector3(randf_range(-0.8, 0.8), 12.0, randf_range(-0.8, 0.8)) * e
	_r().poner(s, true, func(q: Rayos, f: float) -> void:
		for i in 3 if _cal() < 2 else 2:
			q.rayo(de + Rayos._al_azar() * 0.4 * e, p, _an((0.026 if i == 0 else 0.012) * pow(k, 0.55) * (0.35 + 0.65 * f)), Color(CLARO if i == 0 else CIAN, 0.4 + 0.6 * f), 7 if i == 0 else 3, 0.10))


## Un pie que frena o alguien que cae.
func _polvo(p: Vector3, k: float) -> void:
	_humo_en(p, {"n": _n(8.0 * k + 3.0), "vida": 0.8, "forma": "anillo", "r": 0.14 * e, "afuera": true, "alza": 0.25, "abre": 24.0, "vel": [0.6 * e, (1.6 * k + 0.5) * e], "freno": 2.8, "tam": [0.24 * e, (0.45 + 0.4 * k) * e], "color": Luz.POLVO})
	if _cal() < 2:
		_chispas_en(p, {"n": _n(8.0 * k + 2.0), "vida": 0.45, "r": 0.1 * e, "abre": 70.0, "vel": [1.0 * e, 4.0 * e], "grav": Vector3(0, -8.0, 0), "tam": [0.04 * e, 0.08 * e]})


## Al que le pegan le queda el fuego o la corriente encima.
func prende(j: Node3D, s: float, k := 1.0) -> void:
	if _cal() >= 3 or not is_instance_valid(j):
		return
	var quien: WeakRef = weakref(j)
	var a := Kit.animado(_w(), j.global_position + Vector3.UP * 0.9, s + 0.8)
	a.paso = func(n: Node3D, _f: float, _dt: float) -> void:
		var el = quien.get_ref()
		if el != null:
			n.global_position = el.global_position + Vector3.UP * 0.9
	if fuego:
		_llama(a, {"n": _n(22.0 * k), "vida": 0.45, "dura": s, "forma": "caja", "caja": Vector3(0.28, 0.6, 0.28), "abre": 20.0, "vel": [0.8, 2.4], "tam": [0.28, 0.66]})
		return
	_r().poner(s, true, func(q: Rayos, f: float) -> void:
		var el = quien.get_ref()
		if el == null:
			return
		for _k in int(2.0 + 3.0 * k):
			q.arco(el.global_position + Vector3.UP * randf_range(0.3, 1.6), randf_range(0.35, 0.6), _an(0.008), Color(CIAN if randf() < 0.6 else AZUL, minf(1.0, f * 4.0))))


# ------------------------------------------------------------------ lo que viaja

## Una llama o una descarga que va de a hasta b. No revienta sola: eso viene aparte.
func _bala(d: Dictionary) -> void:
	var a := _lug(d["a"])
	var b := _lug(d["b"])
	var s := _dura(d)
	var k := float(d["k"])
	var c := pow(k, 0.6)
	var sube := float(d.get("arco", 0.0)) * e
	var n := str(d.get("n", ""))
	var v := Kit.animado(_w(), a, s + 0.9)
	v.paso = func(q: Node3D, f: float, _dt: float) -> void:
		var u := clampf(f * (s + 0.9) / s, 0.0, 1.0)
		q.global_position = a.lerp(b, u) + Vector3.UP * sube * 4.0 * u * (1.0 - u)
	_llama(v, {"n": _n((44.0 if fuego else 14.0) * k), "vida": 0.24 if fuego else 0.13, "dura": s, "r": 0.10 * c * e, "abre": 180.0, "vel": [0.2 * e, 1.4 * e], "tam": [0.34 * c * e, 0.84 * c * e]})
	if _cal() < 3:
		Luz.soltar_en(v, Vector3.ZERO, {"tex": "trazo", "larga": 4.5, "n": _n(26.0 * k), "vida": 0.40, "dura": s, "r": 0.1 * e, "dir": a - b, "abre": 50.0, "vel": [1.0 * e, 5.0 * e], "grav": Vector3(0, -3.0, 0), "tam": [0.04 * e, 0.09 * e],
				"color": Luz.CHISPA if fuego else CHISPA_R})
	if fuego:
		return
	_r().poner(s + 0.12, true, func(q: Rayos, f: float) -> void:
		var u := clampf((1.0 - f) * (s + 0.12) / s, 0.0, 1.0)
		var h := a.lerp(b, u) + Vector3.UP * sube * 4.0 * u * (1.0 - u)
		var o := _hueso(n) if n != "" else a
		var se := minf(1.0, f * (s + 0.12) / 0.12)
		for i in 3:
			q.rayo(o, h, _an((0.028 if i == 0 else 0.012) * c * se), Color(CLARO if i == 0 else AZUL if i == 1 else VIOLETA, se), 5 if i == 0 else 2, 0.08 + 0.04 * i)
		for _k in 3:
			q.arco(h, randf_range(0.18, 0.34) * c * e, _an(0.010 * c), Color(CIAN, se))
		q.rayo(h, Vector3(h.x + randfn(0.0, 0.5) * e, float(kit._suelo(h)) + 0.05, h.z + randfn(0.0, 0.5) * e), _an(0.011), Color(CIAN, se), 2, 0.18))


## Una media luna que avanza. baja: a ras de piso, y lo deja encendido.
func _onda(d: Dictionary) -> void:
	var a := _lug(d["a"])
	var b := _lug(d["b"])
	var s := _dura(d)
	var k := float(d["k"])
	var c := pow(k, 0.6)
	var ancho := float(d.get("w", 1.1)) * e
	var alza := float(d.get("alza", 0.55)) * e
	var baja := int(d.get("baja", 0)) == 1
	var va := (b - a).normalized()
	var lado := Vector3.UP.cross(va).normalized()
	var m := 5 if _cal() == 0 else 3
	var puntas := []
	for i in m:
		var g := -1.0 + 2.0 * i / (m - 1.0)
		var o := lado * g * ancho - va * g * g * ancho * 0.62 + Vector3.UP * (0.0 if baja else absf(g) * alza)
		puntas.append(o)
		var z := 1.0 - 0.40 * absf(g)
		var v := Kit.animado(_w(), a, s + 0.9)
		v.paso = func(q: Node3D, f: float, _dt: float) -> void:
			var t := f * (s + 0.9)
			var p := a.lerp(b, clampf(t / s, 0.0, 1.0)) + o * (0.45 + 0.55 * clampf(t / 0.12, 0.0, 1.0))
			if baja:
				p.y = float(kit._suelo(p)) + 0.35 * e if is_instance_valid(kit) else p.y
			q.global_position = p
		_llama(v, {"n": _n((26.0 if fuego else 8.0) * k * z * 5.0 / m), "vida": 0.34 if fuego else 0.15, "dura": s, "r": 0.12 * e, "abre": 70.0, "vel": [0.3 * e, 1.6 * e], "grav": Vector3(0, 1.4 * e if fuego else 0.0, 0), "tam": [0.36 * c * z * e, 0.90 * c * z * e]})
	if _cal() < 3:
		_r().poner(s, true, func(q: Rayos, f: float) -> void:
			var t := (1.0 - f) * s
			var h := a.lerp(b, clampf(t / s, 0.0, 1.0))
			var p := PackedVector3Array()
			for o in puntas:
				p.append(h + (o as Vector3) * (0.45 + 0.55 * clampf(t / 0.12, 0.0, 1.0)))
			var l := PackedVector3Array()
			for i in p.size() - 1:                         # suave en el fuego, quebrada en la electricidad
				for x in 4:
					l.append(p[i].cubic_interpolate(p[i + 1], p[maxi(i - 1, 0)], p[mini(i + 2, p.size() - 1)], x / 4.0) + (Vector3.ZERO if fuego else Rayos._al_azar() * 0.09 * e))
			l.append(p[p.size() - 1])
			q.linea(l, _an((0.040 if fuego else 0.024) * c), Color(NARANJA if fuego else CLARO, 1.0), 1.0)
			if not fuego:
				for _k in 3:
					var i := randi() % l.size()
					q.rayo(l[i], l[i] - va * randf_range(0.5, 1.4) * e + Rayos._al_azar() * 0.3 * e, _an(0.010), Color(AZUL, 1.0), 2))
	if baja:
		var z := {"a": d["a"], "b": d["b"], "t": d["t"], "t1": float(d["t1"]) + 0.9, "w": float(d.get("w", 1.1)) * 0.8, "k": k * 0.7, "sale": float(d["t1"]) - float(d["t"])}
		_zona(z)


## Una franja del piso que queda encendida. sale: cuánto tarda en llegar a la punta.
func _zona(d: Dictionary) -> void:
	var a := _lug(d["a"], true)
	var b := _lug(d["b"], true)
	var k := float(d["k"])
	var ancho := float(d["w"]) * e
	var sale := _real(float(d["t"]), float(d["t"]) + float(d.get("sale", 0.4)))
	var s := _dura(d)
	var largo := a.distance_to(b)
	if largo < 0.1:
		return
	var m := clampi(int(largo / (2.2 * e)), 1, 4 if _cal() < 2 else 2)
	if not fuego and ancho < 0.25 * e and _cal() > 0:      # una raya fina de corriente se ve sola: no gasta partículas
		m = 0
	for i in m:
		var u := (i + 0.5) / m
		var p := a.lerp(b, u)
		p.y = float(kit._suelo(p)) + 0.05
		var espera := sale * u
		Kit.animado(_w(), p, maxf(0.02, espera)).al_final = func(_q: Node3D) -> void:
			if is_instance_valid(self) and is_inside_tree() and kit.is_inside_tree():
				_trozo_de_zona(p, b - a, largo / m, ancho, k, maxf(0.1, s - espera))
	if fuego:
		return
	var va := (b - a) / largo
	var lado := Vector3.UP.cross(va).normalized()
	_r().poner(s, true, func(q: Rayos, f: float) -> void:
		var u1 := clampf((1.0 - f) * s / maxf(0.02, sale), 0.0, 1.0)
		var se := minf(1.0, f * s / 0.35)
		for _k in int((1.5 + 0.55 * largo / e) * k * (1.0 if _cal() < 2 else 0.5)) + 1:
			var p0 := a.lerp(b, randf() * u1) + lado * randf_range(-ancho, ancho) * 0.8
			var p1 := p0 + va * randf_range(-0.8, 0.8) * e + lado * randf_range(-0.6, 0.6) * ancho
			p1.y = p0.y
			q.rayo(p0, p1, _an(0.010), Color(CIAN if randf() < 0.5 else AZUL, se), 2, 0.2, true)
		if randf() < 0.5 * k:
			var p0 := a.lerp(b, randf() * u1)
			q.rayo(p0, p0 + Vector3(randfn(0.0, 0.3), randf_range(0.4, 1.0), randfn(0.0, 0.3)) * e, _an(0.010), Color(CIAN, se), 2))


func _trozo_de_zona(p: Vector3, va: Vector3, largo: float, ancho: float, k: float, s: float) -> void:
	var giro := atan2(va.x, va.z)
	var caja := Vector3(ancho * 0.8, 0.03, largo * 0.5)
	if _cal() < 3:
		Luz.mancha(_w(), p, maxf(ancho * 1.3, largo * 0.45), s + 0.8, Color(0.10, 0.06, 0.05, 0.42) if fuego else Color(0.06, 0.08, 0.14, 0.34))
	if fuego:
		var c := Luz.soltar(_w(), p, {"tex": "llama", "tapa": 0.6, "larga": 1.6, "n": _n(16.0 * k * largo / e + 4.0), "vida": 0.55, "dura": s, "forma": "caja", "caja": caja, "abre": 9.0, "vel": [0.9 * e, 2.8 * e], "tam": [0.26 * e, 0.68 * e], "curva": "llama", "color": Luz.FUEGO})
		c.rotation.y = giro
	else:
		var c := Luz.soltar(_w(), p, {"tex": "destello", "n": _n(5.0 * k * largo / e + 2.0), "vida": 0.7, "dura": s, "forma": "caja", "caja": caja, "abre": 14.0, "vel": [0.5 * e, 2.0 * e], "tam": [0.06 * e, 0.15 * e], "curva": "brilla", "color": MOTA})
		c.rotation.y = giro


## Fuego que corre por el piso siguiendo un camino curvo y lo deja encendido.
func _corriente(d: Dictionary) -> void:
	var p := PackedVector3Array()
	for q in d["pts"]:
		p.append(_lug(q, true))
	var s := _dura(d)
	var k := float(d["k"])
	var c := pow(k, 0.6)
	var queda := float(d.get("queda", 0.7))
	var v := Kit.animado(_w(), p[0], s + queda + 1.0)
	v.paso = func(q: Node3D, f: float, _dt: float) -> void:
		var x := clampf(f * (s + queda + 1.0) / s, 0.0, 1.0) * (p.size() - 1)
		var i := mini(int(x), p.size() - 2)
		q.global_position = p[i].lerp(p[i + 1], x - i) + Vector3.UP * 0.25 * e
	_llama(v, {"n": _n(60.0 * k), "vida": 0.36, "dura": s, "r": 0.20 * c * e, "abre": 50.0, "vel": [0.5 * e, 2.6 * e], "grav": Vector3(0, 2.0 * e, 0), "tam": [0.42 * c * e, 1.05 * c * e]})
	Luz.soltar_en(v, Vector3.DOWN * 0.2 * e, {"tex": "llama", "tapa": 0.6, "larga": 1.6, "n": _n(56.0 * k), "vida": 0.5 + queda, "dura": s, "r": 0.16 * c * e, "abre": 10.0, "vel": [0.3 * e, 1.0 * e], "tam": [0.26 * e, 0.66 * e], "curva": "llama", "color": Luz.FUEGO})
	if _cal() < 2:
		Luz.soltar_en(v, Vector3.ZERO, {"tex": "trazo", "larga": 4.5, "n": _n(26.0 * k), "vida": 0.7, "dura": s, "r": 0.2 * e, "abre": 50.0, "vel": [1.5 * e, 6.0 * e], "grav": Vector3(0, -8.0, 0), "tam": [0.05 * e, 0.10 * e], "color": Luz.CHISPA})


## Una raja del piso: se abre en t y revienta entera en t1.
func _surco(d: Dictionary) -> void:
	var a := _lug(d["a"], true)
	var b := _lug(d["b"], true)
	var s := _dura(d)
	var k := float(d["k"])
	var c := sqrt(k)
	var ancho := float(d["w"]) * e
	var l := Rayos.quiebra(a, b, 0.04, 5)
	for i in l.size():
		l[i].y = a.y + 0.02
	_r().poner(s + 0.9, true, func(q: Rayos, f: float) -> void:
		var t := (1.0 - f) * (s + 0.9)
		var n := clampi(int(l.size() * t / 0.10), 2, l.size())
		q.linea(l.slice(0, n), _an(0.030 * c), Color(NARANJA if fuego else CIAN, minf(1.0, f * (s + 0.9) / 0.8)), 0.4, true))
	_zona({"a": d["a"], "b": d["b"], "t": d["t"], "t1": d["t1"], "w": float(d["w"]) * 0.8, "k": 0.8 * k, "sale": 0.1})
	var va := b - a
	_luego.append([float(d["t1"]), func() -> void:
		var largo := va.length()
		var caja := Vector3(ancho * 0.6, 0.05, largo * 0.5)
		var x := [_llama_en(a.lerp(b, 0.5), {"n": _n(80.0 * k), "vida": 0.60, "forma": "caja", "caja": caja, "abre": 10.0, "vel": [2.2 * e, 7.0 * e], "tam": [0.42 * c * e, 1.10 * c * e], "color": BRAVO if fuego else PLASMA}),
				_chispas_en(a.lerp(b, 0.5), {"n": _n(60.0 * k), "vida": 0.9, "forma": "caja", "caja": caja, "abre": 28.0, "vel": [3.0 * e, 9.0 * e], "grav": Vector3(0, -10.0, 0), "tam": [0.05 * e, 0.11 * e]})]
		for q in x:
			(q as Node3D).rotation.y = atan2(va.x, va.z)
		_luz(a.lerp(b, 0.4) + Vector3.UP * e, 2.4 * k, 6.0, 0.6)])


## Las garras: cada dedo deja un arco en el aire, a distinta altura.
func _tajos(d: Dictionary) -> void:
	if _cal() >= 3:
		return
	var o: Array = d["C"]
	var r := float(d["r"])
	var y := float(d["y"])
	var g0 := deg_to_rad(float(d["g0"]))
	var g1 := deg_to_rad(float(d["g1"]))
	var s := float(d["dura"])
	var k := float(d["k"])
	var w := _w()
	var base := _base
	for j in (5 if _cal() == 0 else 4):
		var yy := y + (j - 2) * 0.27
		var rr := r * (1.0 - 0.05 * absf(j - 2.0))
		var lleva := [_cinta(0.26, 0.13 * k * e), 0.0]
		var v := Kit.animado(w, base.origin, s + 0.8)
		_llama(v, {"n": _n(26.0 * k), "vida": 0.30, "dura": s, "r": 0.06 * e, "abre": 60.0, "vel": [0.3 * e, 1.8 * e], "tam": [0.30 * e, 0.72 * e]})
		v.paso = func(q: Node3D, f: float, _dt: float) -> void:
			var u := clampf((f * (s + 0.8) - 0.008 * j) / s, 0.0, 1.0)
			for i in 6:
				var x := lerpf(float(lleva[1]), u, (i + 1) / 6.0)
				var g := lerpf(g0, g1, x)
				q.global_position = base * (Vector3(float(o[0]) + sin(g) * rr, yy + 0.55 * (0.5 - x), float(o[2]) + cos(g) * rr) * e)
				if u < 1.0 and is_instance_valid(lleva[0]):
					lleva[0].agregar(q.global_position)
			lleva[1] = u
			if u >= 1.0 and is_instance_valid(lleva[0]):
				lleva[0].sigue = false


# ------------------------------------------------------------------ relámpagos sueltos y gestos

func _rayo(d: Dictionary) -> void:
	var na := str(d.get("na", ""))
	var nb := str(d.get("nb", ""))
	var a := _lug(d["a"]) if d.has("a") else Vector3.ZERO
	var b := _lug(d["b"]) if d.has("b") else Vector3.ZERO
	var piso := int(d.get("piso", 0)) == 1
	if piso:
		a.y = float(kit._suelo(a)) + 0.06
		b.y = float(kit._suelo(b)) + 0.06
	var k := float(d["k"])
	var ch := float(d.get("ch", 0.12)) * 0.8
	var ramas := int(d.get("ramas", 5))
	var hebras := int(d.get("hebras", 2))
	if _cal() >= 2:
		ramas = int(ramas / 2.0)
		hebras = mini(hebras, 2)
	_r().poner(float(d.get("dura", 0.18)), false, func(q: Rayos, f: float) -> void:
		var p0 := _hueso(na) if na != "" else a
		var p1 := _hueso(nb) if nb != "" else b
		for i in hebras:
			q.rayo(p0, p1, _an((0.024 if i == 0 else 0.011) * pow(k, 0.55) * (0.35 + 0.65 * f)), Color(CLARO if i == 0 else CIAN, 0.4 + 0.6 * f), ramas if i == 0 else int(ramas / 2.0), ch * (1.0 + 0.3 * i), piso))


func _hilo(d: Dictionary) -> void:
	var na := str(d["na"])
	var nb := str(d["nb"])
	var k := float(d["k"])
	var hebras := int(d.get("hebras", 2))
	_r().poner(_dura(d), false, func(q: Rayos, f: float) -> void:
		var se := minf(1.0, minf(f, 1.0 - f) * 20.0 + 0.2)
		for i in hebras:
			q.rayo(_hueso(na), _hueso(nb), _an((0.018 if i == 0 else 0.010) * sqrt(k)), Color(CLARO if i == 0 else AZUL, se), 2, 0.14 + 0.05 * i))


func _soplo(d: Dictionary) -> void:
	var k := float(d["k"])
	var s := _dura(d)
	var a := _sigue(str(d["n"]))
	var r := _rumbo(d.get("d", [0, 0.25, 1]))
	_pone(Luz.soltar_en(a, r * 0.35 * e, {"tex": "trazo" if not fuego else "chispa", "larga": 0.0 if fuego else 5.0, "n": _n(30.0 * k), "vida": 1.0 if fuego else 0.4, "dura": s, "r": 0.05 * e, "dir": r, "abre": 20.0, "vel": [0.8 * e, 3.2 * e], "freno": 1.4,
			"grav": Vector3(0, 0.6, 0), "tam": [0.05 * e, 0.11 * e], "curva": "brilla", "color": Luz.ORO if fuego else CHISPA_R}))
	if fuego:
		_pone(_llama(a, {"n": _n(12.0 * k), "vida": 0.34, "dura": s, "r": 0.05 * e, "dir": r, "abre": 14.0, "vel": [1.0 * e, 2.8 * e], "tam": [0.12 * e, 0.34 * e]}))


## Una chispa sola entre las manos; en v la suelta y se va para arriba, cada vez más chica.
func _bolita(d: Dictionary) -> void:
	var na := str(d["na"])
	var nb := str(d["nb"])
	var k := float(d["k"])
	var s := _dura(d)
	var suelta := _real(float(d["t"]), float(d["v"]))
	var alto := float(d.get("alto", 0.10)) * e
	var ult := [Vector3.ZERO]
	var v := Kit.animado(_w(), _hueso(na), s)
	v.paso = func(q: Node3D, f: float, _dt: float) -> void:
		var t := f * s
		if t < suelta:
			ult[0] = (_hueso(na) + _hueso(nb)) * 0.5 + Vector3.UP * alto
		var u := maxf(0.0, t - suelta)
		q.global_position = Vector3(ult[0]) + Vector3(0.10 * sin(2.2 * u), 0.22 * u + 0.24 * u * u, 0.04 * sin(1.7 * u)) * e
	Luz.soltar_en(v, Vector3.ZERO, {"tex": "destello", "n": 5, "vida": 0.35, "dura": maxf(0.1, s - 0.4), "r": 0.02 * e, "vel": [0.0, 0.05], "tam": [0.15 * k * e, 0.28 * k * e], "curva": "brilla", "color": Luz.ORO if fuego else MOTA})


# ------------------------------------------------------------------ la ulti

func _soltar_dragon(d: Dictionary) -> void:
	var sale: Array = d["p0"]
	var p := _lug(sale)
	var w := _w()
	if _dragon != null and is_instance_valid(_dragon):
		_dragon.queue_free()
	_dragon = Dragon.new()
	w.add_child(_dragon)
	_dragon.lanzar(fuego, _base, Vector3(float(sale[0]), float(sale[1]), float(sale[2])), e, 1.0 if fuego else -1.0)
	_dragon.caer_en(_lug([0, 0, float(d["zc"])], true))
	_d = {"t": 0.0, "dragon": _dragon, "colas": [], "lugar": false, "cayo": false}
	var va := _base.basis.z
	for i in (3 if _cal() < 2 else 1):
		Luz.aro(w, p + va * 0.5 * i * e, va, 0.3 * e, (2.0 + 0.9 * i) * e, 0.42 + 0.06 * i, Color(1.0, 0.52, 0.12, 0.95) if fuego else Color(0.45, 0.82, 1.0, 0.95))
	_estalla(p, 1.2)
	_piso(_lug([0, 0, 0.2], true), 1.3 * e, 1.1, false)
	kit._sacudir(0.16, 0.45)
	if _cal() < 3:
		for z in ([-0.4, -2.4, -4.6, -7.0, -9.4] if _cal() == 0 else [-0.6, -4.0, -8.0]):
			(_d["colas"] as Array).append([float(z), null])
	if not fuego:
		var est := _d
		_r().poner(Dragon.FIN, true, func(q: Rayos, _f: float) -> void: _corriente_del_dragon(q, est))


## El dragón vuela solo: aunque al que lo soltó lo corten, termina de caer.
func _volar(delta: float) -> void:
	if _dragon == null or not is_instance_valid(_dragon):
		_d = {}
		return
	_d["t"] = float(_d["t"]) + delta
	var t := float(_d["t"])
	_dragon.set_meta(&"t", t)
	if not bool(_d["lugar"]) and t < Dragon.RUGE:           # ya se sabe dónde estabas: ahí cae
		var donde: Vector3 = kit.donde_cae()
		if donde != Vector3.INF:
			_d["lugar"] = true
			_dragon.caer_en(donde)
	if t >= Dragon.CAE and not bool(_d["cayo"]):
		_d["cayo"] = true
		_cae()
	for c in _d["colas"]:
		var z := float(c[0])
		if _dragon.afuera(t, z):
			var p := _dragon.punto(t, z, 0.25)
			if c[1] == null:
				var n := Node3D.new()
				_dragon.get_parent().add_child(n)
				n.global_position = p
				c[1] = n
				var ch := _llama(n, {"n": _n(40.0 if fuego else 16.0), "vida": 0.50 if fuego else 0.20, "dura": 2.6, "r": 0.34 * e, "abre": 60.0, "vel": [0.3 * e, 1.8 * e], "grav": Vector3(0, 1.6 * e if fuego else 0.0, 0), "tam": [0.50 * e, 1.20 * e]})
				n.set_meta(&"chorro", ch)
			(c[1] as Node3D).global_position = p
		elif c[1] != null and is_instance_valid(c[1]) and (c[1] as Node3D).has_meta(&"chorro"):
			var n := c[1] as Node3D
			var ch = n.get_meta(&"chorro")
			if is_instance_valid(ch):
				ch.apagar()
			n.remove_meta(&"chorro")
			Kit.animado(n, n.position, 1.2).al_final = n.queue_free.unbind(1)
	if not _dragon.paso(t):
		_dragon.queue_free()
		_dragon = null
		_d = {}


func _corriente_del_dragon(q: Rayos, vuelo: Dictionary) -> void:
	if not is_instance_valid(vuelo["dragon"]):
		return
	var dr: Dragon = vuelo["dragon"]
	var t := float(vuelo["t"])
	for i in (7 if _cal() == 0 else 4 if _cal() == 1 else 2):
		var z := randf_range(-10.5, 0.6)
		if not dr.afuera(t, z):
			continue
		var a: Vector3 = dr.punto(t, z, randf_range(-0.3, 0.45))
		var b: Vector3 = dr.punto(t, z - randf_range(0.8, 2.2), randf_range(-0.4, 0.9)) + Rayos._al_azar() * 0.5 * e
		q.rayo(a, b, _an(0.014), Color(CLARO if i == 0 else CIAN if i % 3 else VIOLETA, 1.0), 3, 0.16)
		if t < Dragon.SUBE and i < 2:                       # a ras de piso, le salta corriente al suelo
			q.rayo(a, Vector3(a.x + randfn(0.0, 0.6) * e, float(kit._suelo(a)) + 0.05, a.z + randfn(0.0, 0.6) * e), _an(0.013), Color(AZUL, 1.0), 2, 0.18)


## Se clava de cabeza.
func _cae() -> void:
	var p: Vector3 = kit.donde_cae()
	if p == Vector3.INF:
		p = _dragon.punto(Dragon.CAE, 0.0)
		p.y = float(kit._suelo(p))
	p.y += 0.05
	_ubicar()
	_piso(p, 1.7 * e, 2.2)
	_estalla(p + Vector3.UP * 0.5 * e, 1.9)
	_llama_en(p, {"n": _n((90.0 if fuego else 40.0)), "vida": 0.70 if fuego else 0.30, "dura": 0.55, "forma": "anillo", "r": 0.95 * e, "abre": 11.0, "vel": [3.4 * e, 9.5 * e], "tam": [0.80 * e, 1.9 * e], "color": BRAVO if fuego else PLASMA})
	if fuego:
		_lengua_en(p, {"n": _n(60.0), "vida": 0.60, "dura": 0.6, "forma": "anillo", "r": 1.15 * e, "abre": 13.0, "vel": [4.5 * e, 11.0 * e], "tam": [0.60 * e, 1.4 * e]})
	else:
		_del_cielo(p, 4.0, 0.45)
		_del_cielo(p + Vector3(0.9, 0, -0.6) * e, 2.0, 0.55)
	kit._sacudir(0.30, 0.55)
