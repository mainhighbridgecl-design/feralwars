extends "res://juego3d/habilidades/recetas_esfinge.gd".Magia
## Cómo se mueven los quince tiros del Beagle rastreador y el ataque básico de sus tres armas. NO SE EDITA A MANO: lo escribe herramientas/beagle_a_godot.py a partir de herramientas/beagle_tiros.py,
## que es lo mismo que se ve en la película. Quién los lanza y dónde van las piezas está en recetas_beagle_rastreador.gd.
## Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. _carga_*: lo que se junta mientras apunta.

const X := Vector3.RIGHT
## Los materiales de las piezas: [cómo, color, ...]. Los de luz, tal como se ven en pantalla (pasado 1,1 dejan resplandor); en los haces y los bordes, cuánto le suman a lo de atrás; en los mate, el color
## (que multiplica al de cada punta) y la luz propia, lineales.
const MATERIAL := {
	"FueO": ["luz", Vector3(0.739, 0.190, 0.044)],
	"Fue": ["luz", Vector3(1.136, 0.565, 0.111)],
	"FueL": ["luz", Vector3(1.220, 1.040, 0.480)],
	"BruO": ["luz", Vector3(0.141, 0.537, 0.112)],
	"Bru": ["luz", Vector3(0.512, 1.066, 0.249)],
	"BruL": ["luz", Vector3(1.062, 1.209, 0.731)],
	"EspO": ["luz", Vector3(0.141, 0.373, 0.818)],
	"Esp": ["luz", Vector3(0.314, 0.774, 1.130)],
	"EspL": ["luz", Vector3(0.925, 1.170, 1.220)],
	"RojO": ["luz", Vector3(0.578, 0.029, 0.056)],
	"Roj": ["luz", Vector3(1.150, 0.126, 0.150)],
	"RojL": ["luz", Vector3(1.220, 0.738, 0.653)],
	"Blanco": ["luz", Vector3(1.262, 1.262, 1.218)],
	"Pluma": ["mate", Vector3(0.620, 0.620, 0.620), Vector3(0.010, 0.010, 0.010), 0.75],
	"Flor": ["mate", Vector3(0.620, 0.620, 0.620), Vector3(0.016, 0.016, 0.016), 0.75],
	"TelaS": ["mate", Vector3(0.620, 0.620, 0.620), Vector3(0.000, 0.000, 0.000), 0.75],
	"Madera": ["mate", Vector3(0.620, 0.620, 0.620), Vector3(0.000, 0.000, 0.000), 0.75],
	"Metal": ["mate", Vector3(0.620, 0.620, 0.620), Vector3(0.006, 0.006, 0.006), 0.75],
	"Negro": ["mate", Vector3(0.020, 0.014, 0.012), Vector3(0.004, 0.002, 0.001), 0.75],
	"HumoL": ["mate", Vector3(0.500, 0.440, 0.340), Vector3(0.150, 0.125, 0.090), 0.75],
	"Humo": ["mate", Vector3(0.360, 0.300, 0.225), Vector3(0.085, 0.068, 0.048), 0.75],
	"HumoO": ["mate", Vector3(0.200, 0.155, 0.110), Vector3(0.040, 0.029, 0.020), 0.75],
	"VeloN": ["velo", Vector3(0.131, 0.091, 0.070), 0.62],
	"VeloE": ["velo", Vector3(0.302, 0.637, 0.958), 0.36],
	"VeloF": ["velo", Vector3(1.000, 0.571, 0.161), 0.34],
	"HazF": ["haz", Vector3(0.482, 0.314, 0.122)],
	"HazB": ["haz", Vector3(0.281, 0.434, 0.164)],
	"HazE": ["haz", Vector3(0.207, 0.357, 0.451)],
	"BordeF": ["borde", Vector3(0.450, 0.207, 0.045)],
	"BordeE": ["borde", Vector3(0.144, 0.324, 0.450)],
	"FulgorF": ["fulgor", Vector3(0.227, 0.095, 0.018)],
	"FulgorB": ["fulgor", Vector3(0.092, 0.219, 0.035)],
	"FulgorE": ["fulgor", Vector3(0.065, 0.167, 0.270)],
	"FulgorR": ["fulgor", Vector3(0.337, 0.013, 0.017)],
}
## Los que en ella son otros.
const DE_ELLA := {
	"FueO": ["luz", Vector3(0.688, 0.083, 0.190)],
	"Fue": ["luz", Vector3(1.136, 0.340, 0.378)],
	"FueL": ["luz", Vector3(1.220, 0.907, 0.738)],
	"BruO": ["luz", Vector3(0.066, 0.505, 0.483)],
	"Bru": ["luz", Vector3(0.197, 1.053, 0.940)],
	"BruL": ["luz", Vector3(0.916, 1.209, 1.137)],
	"HumoL": ["mate", Vector3(0.600, 0.440, 0.410), Vector3(0.180, 0.115, 0.105), 0.75],
	"Humo": ["mate", Vector3(0.450, 0.290, 0.280), Vector3(0.110, 0.060, 0.058), 0.75],
	"HumoO": ["mate", Vector3(0.270, 0.155, 0.160), Vector3(0.055, 0.027, 0.029), 0.75],
	"VeloF": ["velo", Vector3(1.000, 0.386, 0.386), 0.34],
	"HazF": ["haz", Vector3(0.482, 0.223, 0.212)],
	"HazB": ["haz", Vector3(0.151, 0.434, 0.394)],
	"BordeF": ["borde", Vector3(0.450, 0.126, 0.117)],
	"FulgorF": ["fulgor", Vector3(0.227, 0.050, 0.045)],
	"FulgorB": ["fulgor", Vector3(0.031, 0.219, 0.179)],
}

var D := 6.0
var forma := 0                           # con qué arma es el ataque básico: 0 escopeta, 1 pistolas, 2 rifle
var k0 := 0                              # cuál de los tiros seguidos es


static func crece(w, T: float = 0.22) -> float:
	return 0.0 if w <= 0.0 else suave(w / T) * (1.0 + 0.16 * exp(-9.0 * w) * cos(16.0 * w))


static func sd(g: float) -> Vector3:
	return Vector3(sin(g), 0, cos(g))


static func entre(t_: float, t0: float, t1: float, ab: float = 0.15, ci: float = 0.3) -> float:
	return suave((t_ - t0) / ab) * (1.0 - suave((t_ - t1) / ci))


## Hojas de otoño en él, pétalos en ella: salen de golpe, el aire las frena, caen meciéndose y se quedan un rato en el suelo.
func _hojas(t0: float, p: Vector3, n: int, k0_: int, e: float, v: float, sube: float, dura: float) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > dura + 0.35:
		return
	var y0: float = _piso(p) + 0.03
	for i in _n(n):
		var q = _az(21, k0_, i)
		var g: float = q.randf_range(0.0, TAU)
		var f: float = q.randf()
		var r: float = v * q.randf_range(0.3, 1.0) * (1.0 - exp(-3.6 * w))
		var y: float = p.y + sube * q.randf_range(0.35, 1.0) * (1.0 - exp(-4.5 * w)) - 0.95 * maxf(0.0, w - 0.1) - 0.35 * w * w
		var x: Vector3 = p + dir_(g) * r
		var h: float = e * q.randf_range(0.7, 1.3) * suave(w / 0.05) * suave((dura + 0.35 - w) / 0.35)
		if y > y0:
			var m: float = 0.2 * sin(4.2 * w + TAU * f) * suave(w / 0.4)
			_p("Hoja%d" % (i % 6), Vector3(x.x - sin(g) * m, y, x.z + cos(g) * m), ry(g + 2.5 * w * (f - 0.5)) * rx(1.2 * sin(5.0 * w + i)) * rz(0.9 * cos(4.1 * w + 2.0 * i)), h)
		else:
			_p("Hoja%d" % (i % 6), Vector3(x.x, y0, x.z), ry(g + 3.0 * f), h)


## Copos de humo que salen hacia d, se frenan, suben y se achican.
func _humito(t0: float, p: Vector3, d: Vector3, n: int, k0_: int, e: float, lejos: float, dura: float) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > dura:
		return
	for i in _n(n):
		var q = _az(22, k0_, i)
		var T: float = dura * q.randf_range(0.55, 1.0)
		var u: float = w / T
		if u < 1.0:
			var r: Vector3 = Vector3(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5)
			var x: Vector3 = p + (d * q.randf_range(0.2, 1.0) + r * 0.55) * lejos * rapido(u) + Y * 0.45 * u * u * e * 3.0
			_p("Humo%d" % (i % 3), x, ry(TAU * q.randf() + 1.2 * w) * rx(0.9 * w), e * q.randf_range(0.65, 1.25) * (0.45 + 0.75 * rapido(u)) * suave((1.0 - u) / 0.55))


## Un anillo de humo: avanza, se abre y se adelgaza.
func _anillo(t0: float, p: Vector3, d: Vector3, r0: float, r1: float, e: float, lejos: float, dura: float, n: int) -> void:
	var u: float = (t - t0) / dura
	if u <= 0.0 or u >= 1.0:
		return
	var M: Basis = lleva(Z, d)
	var k: float = rapido(u)
	for i in _n(n):
		var g: float = TAU * i / n + 0.5 * u
		var o: Vector3 = M * Vector3(cos(g), sin(g), 0)
		_p("Humo%d" % (1 + i % 2), p + d * lejos * k + o * lerpf(r0, r1, k), M * rz(g) * rx(-5.0 * k), e * (0.55 + 0.55 * k) * suave((1.0 - u) / 0.65) * (1.0 + 0.16 * sin(2.4 * i)))


## El fogonazo en la boca del arma: dura un parpadeo, y deja humo.
func _fogon(t0: float, p: Vector3, d: Vector3, e: float, k0_: int) -> void:
	var w: float = t - t0
	if w < 0.0 or w > 0.8:
		return
	if w < 0.13:
		var k: float = e * (0.75 + 0.55 * suave(w / 0.03)) * (1.0 - 0.75 * suave((w - 0.04) / 0.09))
		_p("Fogon", p - d * 0.05 * e, lleva(Z, d) * rz(2.39 * k0_), k)
		_alumbra(p + d * 0.4, "F", 4.5 * e * (1.0 - w / 0.13))
	for i in _n(7):
		var q = _az(23, k0_, i)
		var T: float = q.randf_range(0.14, 0.3)
		if w < T:
			var r: Vector3 = uno(d * 1.5 + Vector3(q.randf() - 0.5, q.randf() - 0.35, q.randf() - 0.5) * 1.9)
			_q("BrilloF", p + r * (0.2 + 6.0 * w * (1.0 - 0.5 * w / T)) * e, lleva(Y, r), Vector3(0.05, 0.16, 0.05) * e * (1.0 - w / T))
	_humito(t0 + 0.02, p, d, 5, k0_, 0.2 * e, 0.8 * e, 0.62)


## Una bala: la estela corre de p a q. Lo que se ve es un trazo que se alcanza a seguir.
func _bala(t0: float, p: Vector3, q: Vector3, v: float, e: float, l: float, pieza: String) -> void:
	var w: float = t - t0
	var D_: float = (q - p).length()
	if w < 0.0 or D_ < 0.05 or w > D_ / v + 0.04:
		return
	var z: float = minf(D_, v * w + 0.25)
	_q(pieza, p + uno(q - p) * z, lleva(Z, q - p), Vector3(e, e, minf(l, maxf(0.15, z))))


## El hilo de luz que queda donde pasó la bala: se adelgaza y se va.
func _hilo(t0: float, p: Vector3, q: Vector3, e: float, dura: float, l: String) -> void:
	var u: float = (t - t0) / dura
	if u <= 0.0 or u >= 1.0:
		return
	var M: Basis = lleva(Z, q - p)
	var z: float = (q - p).length()
	_q("Barra" + l, p, M, Vector3(0.5 * e * (1.0 - u), 0.5 * e * (1.0 - u), z))
	_q("Fulgor" + l, p, M, Vector3(2.4 * e * (1.0 - u), 2.4 * e * (1.0 - u), z))


## El cartucho vacío: salta para su derecha, rebota y rueda.
func _vaina(t0: float, p: Vector3, k0_: int, pieza: String, e: float) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > 1.5:
		return
	var q = _az(24, k0_)
	var y0: float = _piso(p) + 0.3 * e
	var h: float = maxf(0.1, p.y - y0)
	var vy: float = q.randf_range(1.9, 2.6)
	var T: float = (vy + sqrt(vy * vy + 19.6 * h)) / 9.8
	var d: Vector3 = Vector3(-q.randf_range(0.9, 1.5), 0, q.randf_range(-0.5, 0.2))
	var y: float = p.y + vy * w - 4.9 * w * w if w < T else y0 + maxf(0.0, 1.5 * (w - T) - 4.9 * (w - T) * (w - T))
	var x: Vector3 = p + d * (w if w < T else T + 0.45 * (w - T))
	_p(pieza, Vector3(x.x, maxf(y0, y), x.z), ry(1.2 + 2.0 * minf(w, T)) * rx(-14.0 * minf(w, T + 0.3)), e * suave((1.5 - w) / 0.25))


## Donde pega la bala: el destello, chispas, humo y hojas o pétalos.
func _pega(t0: float, p: Vector3, r: float, k0_: int, n: int, l: String = "F") -> void:
	var w: float = t - t0
	if w <= 0.0 or w > 2.0:
		return
	var u: float = w / 0.24
	if u < 1.0:
		_p("Dest" + l, p, ry(k0_ + 2.0 * u) * rx(u + k0_), r * nace(u, 0.12, 0.7))
		_alumbra(p, l, 2.6 * r * (1.0 - u))
	for i in _n(6):
		var q = _az(25, k0_, i)
		var T: float = q.randf_range(0.28, 0.55)
		if w < T:
			var g: float = q.randf_range(0.0, TAU)
			_p("Brillo" + l, p + dir_(g) * q.randf_range(1.6, 3.4) * sqrt(r) * w + Y * maxf(0.05 - p.y, q.randf_range(1.2, 3.2) * w - 4.9 * w * w), ry(9.0 * w + i) * rx(5.0 * w), 0.13 * sqrt(r) * (1.0 - w * w / (T * T)))
	if n > 0:
		_humito(t0, p, Y, 3, k0_ + 40, 0.22 * r, 0.4, 0.55)
		_hojas(t0, p, n, k0_ + 40, 0.2, 1.15 * sqrt(r), 0.85, 0.95)


## Cosas con peso que salen volando, rebotan una vez y se achican.
func _volados(t0: float, p: Vector3, n: int, k0_: int, pieza: String, e: float, v0: float, v1: float, vy0: float, vy1: float, dura: float) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > dura:
		return
	var y0: float = _piso(p) + e * 0.4
	for i in _n(n):
		var q = _az(15, k0_, i)
		var g: float = TAU * (i + q.randf()) / n
		var vy: float = q.randf_range(vy0, vy1)
		var T: float = (vy + sqrt(vy * vy + 19.6 * maxf(0.0, p.y - y0))) / 9.8
		var y: float = maxf(y0, p.y + vy * w - 4.9 * w * w) if w < T else y0 + maxf(0.0, 0.35 * vy * (w - T) - 4.9 * (w - T) * (w - T))
		var x: Vector3 = p + dir_(g) * q.randf_range(v0, v1) * (w if w < T else T + 0.4 * (w - T))
		_p(pieza, Vector3(x.x, y, x.z), ry(g) * rx(9.0 * minf(w, T + 0.3)) * rz(4.0 * i), e * q.randf_range(0.6, 1.3) * suave((dura - w) / 0.25))


## Un arco en el suelo, de radio r y de ab radianes de ancho: hasta dónde llega el tiro.
func _arco(r: float, ab: float, l: String, e: float, n: int) -> void:
	for i in n:
		var g: float = ab * ((i + 0.5) / n - 0.5)
		var p: Vector3 = sd(g) * r
		_q("Teja" + l, p + Y * (_piso(p) + 0.02), ry(g), Vector3(r * ab / n, 1, e))


## La brújula: el aro gira para un lado y la rosa para el otro.
func _brujula(x: Vector3, M: Basis, e: float, l: String, ga: float, gr: float) -> void:
	_p("Brujula" + l, x, M * rz(ga), e)
	_p("Rosa" + l, x, M * rz(gr), e)


## Un sabueso que corre: f es en qué parte del galope va, y las orejas largas se le vuelan.
func _sabueso(p: Vector3, M: Basis, e: float, f: float, corre: float, boca: float, alza: float, oreja: float, pre: String) -> void:
	var h: float = 0.1 * absf(sin(TAU * f)) * corre
	var C: Basis = M * rx(-0.12 * sin(TAU * f) * corre - alza)
	var x: Vector3 = p + M * Vector3(0, 0.76 + h, 0) * e
	_p(pre + "T", x, C, e)
	var ca: Vector3 = x + C * Vector3(0, 0.24, 0.58) * e
	var N: Basis = C * rx(alza * 0.6 + 0.1 * sin(TAU * f + 0.6) * corre)
	_p(pre + "C", ca, N, e)
	_p(pre + "M", ca + N * Vector3(0, -0.075, 0.13) * e, N * rx(0.1 + 0.75 * boca), e)
	_p(pre + "O", ca + N * Vector3(0.165, 0.13, 0.01) * e, N * rz(0.22 + 0.62 * oreja + 0.3 * sin(TAU * f) * corre) * rx(0.75 * oreja), 1.05 * e)
	_p(pre + "O", ca + N * Vector3(-0.165, 0.13, 0.01) * e, N * rz(-0.22 - 0.62 * oreja - 0.3 * sin(TAU * f + 0.5) * corre) * rx(0.75 * oreja), 1.05 * e)
	_p(pre + "K", x + C * Vector3(0, 0.08, -0.54) * e, C * rz(0.35 * sin(TAU * f * 2.0)) * rx(-0.55 * corre), e)
	for i in 4:
		var de: bool = i < 2
		var g: float = f + (0.0 if de else 0.45) + 0.12 * (i % 2)
		var b_: float = sin(TAU * g) * 0.95 * corre
		var o: Vector3 = x + C * Vector3((0.115 if i % 2 == 0 else -0.115), (-0.1 if de else -0.06), (0.34 if de else -0.38)) * e
		var P: Basis = C * rx(-b_)
		_p(pre + "A", o, P, e)
		_p(pre + "B", o + P * Vector3(0, -0.34, 0) * e, P * rx((0.9 if de else -0.7) * maxf(0.0, cos(TAU * g)) * corre + (0.0 if de else 0.15)), e)


## Solo la cabeza, para morder.
func _cabezota(p: Vector3, M: Basis, e: float, boca: float, oreja: float, pre: String) -> void:
	_p(pre + "C", p, M * rx(-0.45 * boca), e)
	_p(pre + "M", p + M * Vector3(0, -0.075, 0.13) * e, M * rx(0.05 + 0.6 * boca), e)
	_p(pre + "O", p + M * Vector3(0.165, 0.13, 0.01) * e, M * rz(0.22 + 0.75 * oreja) * rx(0.7 * oreja), 1.05 * e)
	_p(pre + "O", p + M * Vector3(-0.165, 0.13, 0.01) * e, M * rz(-0.22 - 0.75 * oreja) * rx(0.7 * oreja), 1.05 * e)


## De la boca del arma al pecho del que eligió; si no eligió a nadie, derecho.
func _rumbo(p) -> Vector3:
	return uno(b - p) if plano(b - p).length() > 0.3 else Z


## Escopeta: cinco perdigones. Pistolas: una bala cada una. Rifle: un trazo largo que no se alcanza a seguir. t corre desde que sale.
func _basico() -> void:
	var d: Vector3 = uno(b - a)
	var D_: float = (b - a).length()
	var v: float = D_ / maxf(0.02, vuela)
	if forma == 0:
		_son("tiro", "bea_escopeta", a, -3.0)
		_fogon(0.0, a, d, 0.8, k0)
		_anillo(0.02, a, d, 0.08, 0.34, 0.15, 0.8, 0.5, 9)
		for i in 5:
			var q = _az(1, i)
			var r: Vector3 = Vector3(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5) * 0.55
			_bala(0.0, a + r * 0.1, b + r, v, 0.06, 0.55, "Trazo")
		_vaina(0.16, a - d * 0.75, k0, "Casquillo%d" % (k0 % 2), 0.15)
		_pega(vuela, b, 0.62, k0, 4)
	elif forma == 1:
		_son("tiro", "bea_pistola", a, -4.0)
		_fogon(0.0, a, d, 0.55, k0)
		_bala(0.0, a, b, v, 0.065, 0.8, "Trazo")
		_vaina(0.02, a - d * 0.35, k0, "Vaina", 0.1)
		_pega(vuela, b, 0.5, k0, 3)
	else:
		_son("tiro", "bea_rifle", a, -3.0)
		_fogon(0.0, a, d, 0.7, k0)
		_bala(0.0, a, b, v, 0.06, 2.2, "TrazoB")
		_hilo(0.02, a, a + d * minf(D_, v * t), 0.03, 0.3, "B")
		var u: float = t / 0.34
		if u < 1.0:
			_p("AroB", a + d * 0.5, lleva(Z, d), 0.06 + 0.34 * rapido(u) * (1.0 - 0.3 * u))
		_vaina(0.2, a - d * 1.0, k0, "Vaina", 0.13)
		_pega(vuela, b, 0.62, k0, 3, "B")


## Escopetazo: el cono se llena de perdigones y adelante va una ola de humo y hojas, con un anillo que rueda.
func _virote_certero() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var A: float = float(mec.get("alcance", 4.5))
	var ab: float = float(mec.get("angulo", 70.0)) * PI / 180.0
	_son("tiro", "bea_escopetazo", p, 1.0)
	_fogon(t0, p, Z, 1.6, 1)
	_anillo(t0 + 0.01, p, Z, 0.12, 0.72, 0.26, 2.2, 0.7, 12)
	var i: int
	var u: float
	var q
	var g: float
	for i__ in _n(16):
		i = i__
		q = _az(2, i)
		g = ab * ((i + 0.5) / 16.0 - 0.5) * 0.96
		var fi: Vector3 = sd(g) * (A * q.randf_range(0.82, 1.0)) + Y * q.randf_range(0.35, 1.35)
		_bala(t0 + 0.012 * (i % 3), p, fi, 26.0, 0.075, 0.9, "Trazo")
		u = (w - (fi - p).length() / 26.0) / 0.3
		if u > 0.0 and u < 1.0:
			_p("BrilloF", fi, ry(4.0 * w + i), 0.22 * nace(u, 0.15, 0.7))
	u = w / 0.3
	if u < 1.5:
		var k: float = minf(1.0, rapido(u))
		_arco(0.9 + (A - 0.9) * k, ab, "F", 0.9 * (1.0 - suave((u - 0.7) / 0.8)), 9)
	if w < 0.9:
		for i__ in _n(18):
			i = i__
			q = _az(3, i)
			g = ab * (q.randf() - 0.5)
			var f: float = w / q.randf_range(0.45, 0.85)
			if f < 1.0:
				var x: Vector3 = sd(g) * (0.8 + (A - 1.0) * rapido(1.3 * f) * q.randf_range(0.45, 1.0))
				_p("Humo%d" % (i % 3), x + Y * (_piso(x) + 0.12 + (0.25 + 0.7 * q.randf()) * f), ry(i + 2.0 * w) * rx(-3.0 * w), (0.14 + 0.34 * q.randf()) * suave(f / 0.12) * suave((1.0 - f) / 0.6))
	for i__ in 3:
		i = i__
		_hojas(t0 + 0.04 + 0.05 * i, sd((i - 1) * ab * 0.3) * (1.3 + 0.9 * i) + Y * 0.7, 7, i, 0.25, 1.3, 1.0, 1.15)
	_vaina(t0 + 0.42, p - Z * 0.8, 1, "Casquillo0", 0.19)
	i = 0
	for go in golpes:
		_pega(go[0] + 0.07, go[1] + Y * go[2] * 0.55, 1.0, 3 + i, 5)
		i += 1


## Cuatro tiros seguidos al mismo lugar. El último pega más fuerte y le deja la huella.
func _rafaga() -> void:
	var n: int = int(mec.get("golpes", 4))
	for i in n:
		var t0: float = sale + float(mec.get("retraso", 0.15)) + i * float(mec.get("cada", 0.15))
		if t >= t0:
			var p: Vector3 = _boca(i, t0, false)
			var x: Vector3 = _el() + Y * alto * (0.42 + 0.09 * i)
			var d: Vector3 = uno(x - p)
			var f: float = 1.0 + 0.45 * (1.0 if i == n - 1 else 0.0)
			_son("tiro%d" % i, "bea_escopeta", p, -1.0 + 1.5 * (f - 1.0), 1.0 + 0.05 * i)
			_fogon(t0, p, d, 0.85 * f, i)
			_anillo(t0 + 0.02, p, d, 0.08, 0.36, 0.14, 1.0, 0.42, 9)
			for j in 4:
				var q = _az(2, i, j)
				var r: Vector3 = Vector3(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5) * 0.45
				_bala(t0, p, x + r, 60.0, 0.06 * f, 1.1, "Trazo")
			_hilo(t0, p, x, 0.03 * f, 0.16, "F")
			_pega(t0 + (x - p).length() / 60.0, x + dir_(2.4 * i) * 0.12, 0.75 * f, 3 + i, 4 + int(4.0 * (f - 1.0)))
			_vaina(t0 + 0.05, p - d * 0.75, i, "Casquillo%d" % (i % 2), 0.15)
			var u: float = (t - t0 - 0.05) / 0.45
			if i == n - 1 and u > 0.0 and u < 1.0:
				var M: Basis = lleva(Z, -d)
				_p("AroF", x - d * 0.3, M, 1.15 * rapido(u) * (1.0 - 0.4 * u))


## Doble cañón: los dos caños juntos. Dos anillos de humo que ruedan, y el golpe de aire que los tumba.
func _disparo_doble() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var A: float = float(mec.get("alcance", 4.0))
	var ab: float = float(mec.get("angulo", 50.0)) * PI / 180.0
	_son("tiro", "bea_doble", p, 3.0)
	var i: int
	for i__ in 2:
		i = i__
		var l: float = 0.17 * (1.0 if i == 0 else -1.0)
		var d: Vector3 = sd(l * 0.7)
		_fogon(t0 + 0.02 * i, p + X * l, d, 2.0, i)
		_anillo(t0 + 0.01 + 0.04 * i, p + X * l, d, 0.16, 0.85, 0.27, 3.1, 0.85, 14)
	var u: float = w / 0.42
	if u < 1.0:
		_q("DomoF", Vector3(0, _piso(Z) + 0.02, 0.7) + Z * (A * 0.55) * rapido(u), rx(1.15), Vector3(1.5, 1.1, 1.5) * (0.35 + 0.95 * rapido(u)) * suave((1.0 - u) / 0.5))
	u = w / 0.26
	for i__ in 2:
		i = i__
		var k: float = rapido(u - 0.35 * i)
		if u - 0.35 * i > 0.0 and u < 2.0:
			_arco(0.8 + (A - 0.8) * k, ab, "F", (1.25 - 0.45 * i) * (1.0 - suave((u - 0.8) / 0.9)), 7)
	var q
	var g: float
	for i__ in _n(18):
		i = i__
		q = _az(2, i)
		g = ab * ((i + 0.5) / 18.0 - 0.5)
		var fi: Vector3 = sd(g) * (A * q.randf_range(0.85, 1.05)) + Y * q.randf_range(0.3, 1.5)
		_bala(t0 + 0.02 * (i % 2), p, fi, 28.0, 0.085, 1.0, "Trazo")
	if w < 1.0:
		for i__ in _n(26):
			i = i__
			q = _az(3, i)
			g = (ab + 0.3) * (q.randf() - 0.5)
			var f: float = w / q.randf_range(0.45, 0.95)
			if f < 1.0:
				var x: Vector3 = sd(g) * (0.8 + (A - 0.9) * rapido(1.4 * f) * sqrt(q.randf_range(0.2, 1.0)))
				_p("Humo%d" % (i % 3), x + Y * (_piso(x) + 0.2 + 0.7 * f * q.randf()), ry(i + 2.0 * w) * rx(-3.0 * w), (0.15 + 0.36 * q.randf()) * suave(f / 0.1) * suave((1.0 - f) / 0.6))
	for i__ in 4:
		i = i__
		_hojas(t0 + 0.03 + 0.03 * i, sd((i % 2 - 0.5) * ab * 0.6) * (1.0 + 0.9 * i) + Y * 0.6, 8, i, 0.27, 1.6, 1.5, 1.35)
	_vaina(t0 + 0.5, p - Z * 0.8 - Y * 0.2, 1, "Casquillo0", 0.2)
	_vaina(t0 + 0.54, p - Z * 0.8 - Y * 0.2, 2, "Casquillo1", 0.2)
	i = 0
	for go in golpes:
		_pega(go[0] + 0.06, go[1] + Y * go[2] * 0.55, 1.35, 3 + i, 7)
		i += 1


## Bala perforante: una bala maciza de bronce que gira, atraviesa todo y va dejando brújulas en el aire.
func _virote_perforante() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var A: float = float(mec.get("alcance", 7.0))
	var fin_: Vector3 = Vector3(0, minf(p.y, 1.05), A + 0.6)
	var d: Vector3 = uno(fin_ - p)
	var M: Basis = lleva(Z, d)
	var D_: float = (fin_ - p).length()
	var v: float = 26.0
	var z: float = minf(D_, v * w)
	_son("tiro", "bea_perforante", p, 1.5)
	_fogon(t0, p, d, 1.35, 1)
	_anillo(t0 + 0.02, p, d, 0.1, 0.55, 0.2, 1.5, 0.55, 10)
	if w < D_ / v:
		_p("Tapon", p + d * z, M * rz(30.0 * t), 0.42)
		_q("Trazo", p + d * (z - 0.1), M, Vector3(0.19, 0.19, minf(2.6, z + 0.2)))
		_q("EspiralF", p + d * (z - 0.15), lleva(Y, -d) * ry(26.0 * t), Vector3(0.24, minf(2.2, z + 0.1), 0.24))
		_alumbra(p + d * z, "F", 3.0)
	_hilo(t0 + 0.03, p, p + d * z, 0.055, 0.55, "F")
	var n: int = int(D_ / 1.05)
	var i: int
	var u: float
	for i__ in n:
		i = i__
		var xi: float = 0.8 + 1.05 * i
		u = (w - xi / v) / 0.55
		if u > 0.0 and u < 1.0:
			var e: float = (0.16 + 0.46 * rapido(u)) * (1.0 + 0.1 * (i % 2)) * suave((1.0 - u) / 0.35)
			_p(("BrujulaB" if i % 2 == 0 else "AroF"), p + d * xi, M * rz(2.0 * u + i), e)
	for i__ in 3:
		i = i__
		_hojas(t0 + (1.5 + 1.9 * i) / v, p + d * (1.5 + 1.9 * i), 5, i, 0.22, 0.8, 0.5, 1.0)
	_pega(t0 + D_ / v, fin_, 1.0, 1, 6)
	i = 0
	for go in golpes:
		var x: Vector3 = Vector3(p.x + d.x * go[1].z, go[1].y + minf(1.05, go[2] * 0.6), go[1].z)
		var h: float = t0 + maxf(0.0, go[1].z - p.z) / v
		_pega(h, x, 1.05, 3 + i, 5)
		u = (t - h) / 0.32
		if u > 0.0 and u < 1.0:
			_q("Fogon", x + d * 0.25, M, Vector3(0.8, 0.8, 1.3) * nace(u, 0.12, 0.7))
		i += 1


## Aliento de dragón: del caño sale un sabueso de fuego que corre hasta el fondo, y detrás de él arde todo el cono.
func _disparo_de_caceria() -> void:
	var t0: float = sale + float(mec.get("retraso", 0.3))
	var w: float = t - t0
	var p: Vector3 = _boca(0, (t0 if t >= t0 else t), false)
	var A: float = float(mec.get("alcance", 6.0))
	var ab: float = float(mec.get("angulo", 80.0)) * PI / 180.0
	var u: float
	var i: int
	var q
	var f: float
	if w < 0.0:
		u = 1.0 + w / 0.3
		p = _boca(9, t, false)
		_son("junta", "bea_aliento_carga", p, -2.0)
		for i__ in _n(9):
			i = i__
			q = _az(4, i)
			f = fposmod(2.4 * t + q.randf(), 1.0)
			var ra: Vector3 = uno(Vector3(q.randf() - 0.5, q.randf() - 0.5, q.randf() * 0.8))
			_p("BrilloF", p + ra * 0.8 * (1.0 - f), ry(6.0 * t + i), 0.1 * nace(f, 0.3, 0.3) * u)
		_p("DestF", p, rz(5.0 * t), 0.34 * u)
		_alumbra(p, "F", 2.0 * u)
		return
	_son("tiro", "bea_aliento", p, 3.0)
	_fogon(t0, p, Z, 2.3, 1)
	var T: float = 0.62
	u = w / T
	var z: float = 0.7 + (A - 1.1) * minf(1.0, u * (1.25 - 0.25 * u))
	var e: float = suave(w / 0.1) * (1.0 - suave((w - T) / 0.22))
	if e > 0.01:
		var x: Vector3 = Vector3(p.x * (1.0 - minf(1.0, 2.0 * u)), _piso(Z * z) + maxf(0.0, 0.5 * (1.0 - 2.2 * u)) + 0.34 * sin(PI * clampf((u - 0.72) / 0.28, 0.0, 1.0)), z)
		_sabueso(x, ry(0.0), 1.28 * e, 2.6 * w, 1.0, 0.55 + 0.45 * sin(20.0 * w), 0.1 * sin(TAU * 2.6 * w) + 0.3 * suave((u - 0.72) / 0.15), 1.0, "Can")
		_alumbra(x + Y * 0.9, "F", 5.0 * e)
		for i__ in _n(10):
			i = i__
			q = _az(5, i)
			f = fposmod(3.0 * w + q.randf(), 1.0)
			_p("Llama%d" % (i % 2), x + Vector3((q.randf() - 0.5) * 0.7, 0.35 + 0.8 * q.randf(), -0.3 - 1.7 * f), rx(-0.9) * ry(i), 0.55 * (1.0 - f) * suave(f / 0.1) * e)
	var n: int = 0
	var r: float
	var g: float
	var h: float
	var y: Vector3
	for j in 7:
		r = A * (0.16 + 0.135 * j)
		var m: int = 2 + j
		for i__ in m:
			i = i__
			q = _az(6, j, i)
			g = ab * ((i + 0.5) / m - 0.5) * 0.95 + 0.12 * (q.randf() - 0.5)
			h = w - T * (r / A) * 0.92 - 0.05 * q.randf()
			var fi: float = 1.35 + 0.7 * q.randf()
			if h > 0.0 and h < fi and (calidad > 0 or n % 2 == 0):
				var k: float = crece(h, 0.14) * suave((fi - h) / 0.55) * q.randf_range(0.75, 1.35) * (0.8 + 0.35 * r / A)
				y = sd(g) * r
				y = y + Y * _piso(y)
				_q("Llama%d" % (n % 2), y, ry(TAU * q.randf() + 0.5 * sin(6.0 * t + n)) * rz(0.16 * sin(8.0 * t + 2.0 * n)), Vector3(0.8, 1.1 + 0.18 * sin(15.0 * t + 1.7 * n), 0.8) * k)
			n += 1
	for i__ in 5:
		i = i__
		r = A * (0.3 if i < 2 else 0.74)
		g = (i - 0.5) * ab * 0.42 if i < 2 else (i - 3) * ab * 0.31
		h = w - T * r / A
		if h > 0.0 and h < 2.3:
			y = sd(g) * r
			_p("Quemado", y + Y * (_piso(y) + 0.004 * i), ry(1.7 * i), (1.05 if i < 2 else 1.55) * suave(h / 0.25) * suave((2.3 - h) / 0.5))
	if w > T and w < 1.9:
		_alumbra(Vector3(0, 0.8, A * 0.6), "F", 2.2 * (1.0 - (w - T) / 1.3))
	if u < 1.5:
		_arco(minf(A, z + 0.3), ab, "F", 1.0 * (1.0 - suave((u - 1.0) / 0.4)), 11)
	for i__ in _n(18):
		i = i__
		q = _az(7, i)
		var T2: float = q.randf_range(0.8, 1.6)
		f = fposmod(w / T2 + q.randf(), 1.0)
		y = sd(ab * (q.randf() - 0.5)) * A * sqrt(q.randf())
		if w > T * y.z / A and w < 1.9:
			_p("BrilloF", y + Y * (0.3 + 1.7 * f), ry(5.0 * t + i), 0.09 * nace(f, 0.2, 0.5) * suave((1.9 - w) / 0.4))
	_humito(t0 + 1.1, Vector3(0, 0.9, A * 0.5), Z, 9, 9, 0.34, 2.2, 1.3)
	_vaina(t0 + 0.85, p - Z * 0.8, 1, "Casquillo0", 0.19)
	i = 0
	for go in golpes:
		_pega(go[0] + T * 0.92 * minf(1.0, plano(go[1]).length() / A), go[1] + Y * go[2] * 0.5, 1.2, 3 + i, 3)
		i += 1


## Lo que le crece alrededor de los pies y lo sujeta: raíces de roble en él, zarzas con rosas en ella.
func _agarra(t0, p, r: float, h: float, dura: float) -> void:
	var w = t - t0
	if w <= 0.0 or w > dura + 0.35:
		return
	var u
	for i in 5:
		var g: float = TAU * i / 5.0 + 0.35
		u = w - 0.035 * i
		var k: float = crece(u, 0.2) * suave((dura + 0.3 - u) / 0.3)
		var x: Vector3 = p + dir_(g) * r
		if k > 0.01:
			_q("Raiz%d" % (i % 3), Vector3(x.x, _piso(x) - 0.25 * (1.0 - minf(1.0, k)), x.z), ry(-PI / 2.0 - g + 0.1 * sin(3.0 * t + i)) * rx(0.35 * (1.0 - minf(1.0, k))), Vector3(r * 1.45, h * q_(i), r * 1.45) * k)
	u = w / 0.5
	if u < 1.0:
		_q("OndaB", p + Y * (_piso(p) + 0.02), ry(0.3), Vector3(1, 0.9, 1) * (r + 0.9 * rapido(u)) * suave((1.0 - u) / 0.4))


## Tiro a la rodilla: la bala va bajita, y donde pega brota lo que lo agarra de los pies.
func _cepo() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var x: Vector3 = _el() + Y * minf(0.38, alto * 0.28)
	var d: Vector3 = uno(x - p)
	var v: float = (x - p).length() / maxf(0.05, vuela)
	_son("tiro", "bea_pistola", p, 0.0, 0.92)
	_fogon(t0, p, d, 0.75, 1)
	_anillo(t0 + 0.02, p, d, 0.06, 0.28, 0.11, 0.7, 0.4, 8)
	_bala(t0, p, x, v, 0.085, 1.0, "TrazoB")
	var z: float = minf(vuela, w) * v
	_hilo(t0 + 0.05, p, p + d * z, 0.03, 0.45, "B")
	var i: int
	for i__ in _n(6):
		i = i__
		var h: float = (x - p).length() * (i + 0.7) / 6.0
		var u: float = (w - h / v) / 0.6
		if u > 0.0 and u < 1.0:
			var y: Vector3 = p + d * h
			_p("Huella", Vector3(y.x + 0.12 * (1.0 if i % 2 == 0 else -1.0), _piso(y) + 0.02, y.z), ry(atan2(d.x, d.z)), 0.15 * nace(u, 0.15, 0.5))
	_vaina(t0 + 0.02, p - d * 0.35, 1, "Vaina", 0.11)
	i = 0
	for go in golpes:
		_son("brota", "bea_raices", go[1], 1.0)
		_pega(go[0], go[1] + Y * 0.38, 0.85, 3 + i, 7, "B")
		_agarra(go[0], go[1], 0.62, 0.85, 1.5)
		i += 1


## Lluvia de plomo: tira para arriba, una y otra pistola, y cae plomo en todo el lugar, salva por salva.
func _red() -> void:
	var n: int = int(mec.get("golpes", 5))
	var ca: float = float(mec.get("cada", 0.2))
	var re: float = sale + float(mec.get("retraso", 0.2))
	var pi: Vector3 = Vector3(c.x, _piso(c), c.z)
	var fin_: float = re + n * ca + 0.15
	var e: float = entre(t, sale, fin_, 0.15, 0.35)
	var i: int
	var x: Vector3
	if e > 0.01:
		_q("OndaF", pi + Y * 0.02, ry(0.8 * t), Vector3(1, 0.9, 1) * R * (0.9 + 0.1 * e))
		for i__ in 8:
			i = i__
			var g: float = TAU * i / 8.0 + 0.5 * t
			x = pi + dir_(g) * R
			_q("TejaF", Vector3(x.x, _piso(x) + 0.02, x.z), ry(PI / 2.0 - g + PI), Vector3(0.55, 1, 0.42) * e)
	for i__ in n:
		i = i__
		var t0: float = re + i * ca
		if t >= t0:
			var p: Vector3 = _boca(i, t0, i % 2 == 1)
			var d: Vector3 = uno(Vector3(0.06 * (1.0 if i % 2 == 0 else -1.0), 0.8, 0.62))
			_son("tiro%d" % i, "bea_pistola", p, -1.0, 1.0 + 0.04 * (i % 2))
			_fogon(t0, p, d, 0.8, i)
			_bala(t0, p, p + d * 6.0, 42.0, 0.075, 1.6, "Trazo")
			_vaina(t0 + 0.02, p - d * 0.35, i, "Vaina", 0.11)
		for j in _n(11):
			var q = _az(2, i, j)
			x = pi + dir_(TAU * (j + q.randf()) / 11.0 + 1.3 * i) * R * 0.94 * sqrt(q.randf_range(0.05, 1.0))
			x = Vector3(x.x, _piso(x) + 0.05, x.z)
			var h: float = t0 + 0.1 * (q.randf() - 0.4)
			var a_: Vector3 = x + Vector3(-0.9, 7.0, -1.9)
			_bala(h - 0.17, a_, x, 44.0, 0.065, 1.5, "Trazo")
			var u: float = (t - h) / 0.38
			if u > 0.0 and u < 1.0:
				_p("BrilloF", x + Y * 0.15 * rapido(u), ry(j), 0.24 * nace(u, 0.12, 0.8))
				if j % 2 == 0:
					_p("Humo%d" % (1 + j % 2), x + Y * (0.1 + 0.45 * u), ry(3.0 * u + j), 0.24 * nace(u, 0.2, 0.7))
			if j % 4 == 0:
				_hojas(h, x + Y * 0.1, 2, 10 * i + j, 0.2, 0.55, 0.75, 0.9)
		if t >= t0:
			_son("cae%d" % i, "bea_lluvia", pi, 0.0, 1.0 + 0.05 * (i % 3))
	i = 0
	for go in golpes:
		_pega(go[0], go[1] + Y * go[2] * 0.6, 0.6, 3 + i, 2)
		i += 1


## Doble Eagle: seis tiros, una mano y la otra. Cada uno le prende una punta a la brújula del blanco; con el sexto se cierra.
func _boleadora() -> void:
	var n: int = int(mec.get("golpes", 6))
	var ca: float = float(mec.get("cada", 0.12))
	var x: Vector3 = _el() + Y * alto * 0.58
	var M: Basis = lleva(Z, uno(plano(-x) * 1.0 + Y * 0.25))
	var r: float = 0.55 + 0.28 * alto
	var k: float
	for i in n:
		var t0: float = sale + i * ca
		if t >= t0:
			var p: Vector3 = _boca(i, t0, i % 2 == 1)
			var g: float = TAU * i / n + PI / 2.0
			var y: Vector3 = x + M * Vector3(cos(g), sin(g), 0) * r * 0.36
			var d: Vector3 = uno(y - p)
			var h: float = t0 + (y - p).length() / 55.0
			_son("tiro%d" % i, "bea_eagle", p, 0.0, 1.0 + 0.03 * i)
			_fogon(t0, p, d, 1.0, i)
			_bala(t0, p, y, 55.0, 0.085, 1.3, "Trazo")
			_hilo(t0, p, y, 0.03, 0.18, "F")
			_vaina(t0 + 0.02, p - d * 0.35, i, "Vaina", 0.11)
			_pega(h, y, 0.66, 3 + i, 2)
			var u: float = (t - h) / 0.12
			k = suave(u) * (1.0 - suave((t - sale - n * ca - 0.32) / 0.22))
			if k > 0.01:
				_p("Estrellita", x + M * Vector3(cos(g), sin(g), 0) * r + M * Z * 0.25, M * rz(g), 0.26 * k * (1.0 + 0.8 * maxf(0.0, 1.0 - 0.5 * u)))
	var w: float = t - sale
	k = crece(w, 0.2) * (1.0 - suave((w - n * ca - 0.32) / 0.22))
	var f: float = w - n * ca - 0.05
	if k > 0.01:
		_brujula(x + M * Z * 0.25, M, r * k * (1.0 - 0.35 * suave(f / 0.12) + 0.5 * suave((f - 0.12) / 0.15)), "B", 1.5 * w, -2.2 * w)
	if f > 0.1:
		_son("cierra", "bea_brujula", x, 0.0)
		_pega(sale + n * ca + 0.15, x, 1.25, 20, 8, "B")


## Bala cegadora: la rosa de los vientos hecha luz. Todo se pone blanco un instante y quedan estrellas dando vueltas en los ojos.
func _trampa_de_humo() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var x: Vector3 = _el() + Y * alto * 0.78
	var d: Vector3 = uno(x - p)
	_son("tiro", "bea_pistola", p, 0.0, 1.1)
	_fogon(t0, p, d, 0.75, 1)
	_vaina(t0 + 0.02, p - d * 0.35, 1, "Vaina", 0.11)
	var y: Vector3
	if w < vuela:
		y = p.lerp(x, w / vuela) + Y * 0.25 * sin(PI * w / vuela)
		_p("Estrella", y, ry(_cam(y)) * rz(14.0 * t), 0.34 + 0.06 * sin(40.0 * t))
		_q("TrazoE", y, lleva(Z, d), Vector3(0.1, 0.1, minf(1.6, 0.2 + 12.0 * w)))
		_alumbra(y, "E", 3.0)
	var i: int
	var u
	for i__ in _n(12):
		i = i__
		var q = _az(2, i)
		var h: float = vuela * (i + 0.5) / 12.0
		u = (w - h) / 0.45
		if u > 0.0 and u < 1.0:
			_p("BrilloE", p.lerp(x, h / vuela) + Y * (0.25 * sin(PI * h / vuela) - 0.35 * u) + dir_(TAU * q.randf()) * 0.15 * u, ry(6.0 * u + i), 0.11 * nace(u, 0.15, 0.6))
	i = 0
	for go in golpes:
		y = go[1] + Y * go[2] * 0.8
		var f = t - go[0]
		_son("ciega", "bea_destello", y, 3.0)
		u = f / 0.55
		var j: int
		var k: float
		if u < 1.0:
			var c_: float = _cam(y)
			k = rapido(2.2 * u) * suave((1.0 - u) / 0.45)
			_p("Estrella", y, ry(c_) * rz(0.9 * u), 2.3 * k)
			_p("Estrella", y, ry(c_) * rz(PI / 8.0 - 0.7 * u), 1.4 * k)
			_p("BordeE", y, I, 0.4 + 1.9 * rapido(u) * suave((1.0 - u) / 0.25))
			_alumbra(y, "E", 7.0 * (1.0 - u))
			for j__ in 2:
				j = j__
				_p("AroE", y, ry(c_) * rx(0.5 * j), (0.4 + (1.5 + 0.6 * j) * rapido(u)) * suave((1.0 - u) / 0.3))
		_pega(go[0], y, 1.3, 3 + i, 4, "E")
		k = suave((f - 0.25) / 0.2) * suave((2.1 - f) / 0.3)
		if k > 0.01:
			for j__ in 5:
				j = j__
				var a_ = TAU * j / 5.0 + 3.6 * f
				_p("Estrellita", go[1] + Y * (go[2] + 0.16 + 0.05 * sin(6.0 * f + j)) + dir_(a_) * 0.42, ry(_cam(y)) * rz(2.0 * f + j), 0.13 * k)
		i += 1


## Danza de plomo: gira con los brazos abiertos y las hojas giran con él. Ocho vueltas de balas hacia todos lados.
func _campo_minado() -> void:
	var n: int = int(mec.get("golpes", 8))
	var ca: float = float(mec.get("cada", 0.25))
	var R_: float = float(mec.get("radio", 5.0))
	var w: float = t - sale
	var T: float = n * ca
	var o: Vector3 = _yo()
	var pi: Vector3 = Vector3(o.x, _piso(o), o.z)
	var e: float = entre(w, 0.0, T, 0.25, 0.45)
	if e > 0.01:
		_son("viento", "bea_danza", pi, 0.0)
		_q("OndaF", pi + Y * 0.02, ry(-1.2 * t), Vector3(1, 0.9, 1) * R_ * (0.35 + 0.65 * rapido(w / 0.5)))
		_q("EspiralB", pi, ry(9.0 * t), Vector3(1.15, 2.3, 1.15) * e)
		_q("EspiralF", pi + Y * 0.15, ry(7.0 * t + 2.0), Vector3(1.7, 1.7, 1.7) * e)
	var i: int
	var g: float
	for i__ in n:
		i = i__
		var t0: float = sale + i * ca
		if t >= t0:
			for j in 2:
				var p: Vector3 = _boca(2 * i + j, t0, j == 1)
				var d: Vector3 = uno(plano(p - o))
				_son("tiro%d" % i, "bea_eagle", p, -2.0, 1.0 + 0.03 * (i % 3))
				_fogon(t0, p, d, 0.95, 2 * i + j)
				_vaina(t0 + 0.02, p - d * 0.35, 2 * i + j, "Vaina", 0.11)
				for m in 3:
					g = atan2(d.x, d.z) + 0.34 * (m - 1)
					var qi: Vector3 = pi + sd(g) * R_
					var fi: Vector3 = Vector3(qi.x, _piso(qi) + 0.55, qi.z)
					_bala(t0 + 0.015 * absf(m - 1.0), p, fi, 30.0, 0.08, 1.3, "Trazo")
					var u: float = (t - t0 - R_ / 30.0) / 0.35
					if u > 0.0 and u < 1.0:
						_p("BrilloF", fi, ry(m + 4.0 * u), 0.28 * nace(u, 0.12, 0.8))
						_p("Humo%d" % (1 + m % 2), fi + Y * 0.3 * u, ry(3.0 * u), 0.26 * nace(u, 0.2, 0.7))
	var k: float = suave(w / 0.35) * suave((T + 0.9 - w) / 0.5)
	if k > 0.01:
		for i__ in _n(64):
			i = i__
			var q = _az(2, i)
			var f: float = q.randf()
			var h: float = fposmod(f + 0.3 * w * q.randf_range(0.6, 1.2), 1.0)
			var r: float = lerpf(0.7, R_ * 0.8, q.randf()) * (0.75 + 0.35 * h) + 1.2 * suave((w - T) / 0.9)
			g = TAU * q.randf() + 7.5 * w / (0.55 + 0.45 * r)
			var x: Vector3 = pi + dir_(g) * r
			_p("Hoja%d" % (i % 6), Vector3(x.x, pi.y + 0.08 + 2.4 * h * (1.0 - 0.1 * r), x.z), ry(-g) * rx(5.0 * w + i) * rz(3.0 * w), 0.36 * q.randf_range(0.75, 1.3) * k * nace(h, 0.1, 0.25))
	i = 0
	for go in golpes:
		_pega(go[0] + 0.08, go[1] + Y * go[2] * 0.6, 0.62, 3 + i, 2)
		i += 1


## La brújula roja sobre el blanco: da la vuelta y se para con un clic.
func _marca(x: Vector3, e: float, w: float, l: String) -> void:
	var M: Basis = ry(_cam(x))
	var f: float = suave(w / 0.45)
	_brujula(x, M, e, l, (1.0 - f) * 5.0, 2.0 * (1.0 - f) + 0.16 * sin(2.2 * w) * f)


## Mira telescópica: el láser lo encuentra, y la brújula se le cierra encima.
func _marcar_presa() -> void:
	var t0: float = sale
	var w: float = t - t0
	var x: Vector3 = _el() + Y * alto * 0.62
	var e: float = entre(w, 0.0, 0.46, 0.06, 0.14)
	_son("mira", "bea_mira", _mira(), 0.0)
	var f: float
	var M: Basis
	var k: float
	if e > 0.01:
		var p: Vector3 = _mira()
		f = suave(w / 0.22)
		var y: Vector3 = x + X * 0.9 * (1.0 - f) * cos(9.0 * w) + Y * 0.5 * (1.0 - f) * sin(12.0 * w)
		var d: Vector3 = y - p
		M = lleva(Z, d)
		var l: float = d.length()
		k = 0.85 + 0.15 * sin(60.0 * t)
		_q("BarraR", p, M, Vector3(0.016 * e, 0.016 * e, l))
		_q("FulgorR", p, M, Vector3(0.06 * e * k, 0.06 * e * k, l))
		_p("BrilloR", p, rz(4.0 * t), 0.16 * e * k)
		_p("DestR", y, rz(3.0 * t), 0.22 * e * k)
		_alumbra(y, "R", 1.6 * e)
	f = w - 0.18
	if f > 0.0 and f < 1.15:
		k = suave(f / 0.12) * (1.0 - suave((f - 0.95) / 0.2))
		var r: float = (0.42 + 0.26 * alto) * lerpf(2.6, 1.0, rapido(f / 0.42)) * (1.0 + 0.14 * nace((f - 0.42) / 0.25, 0.3, 0.6))
		M = ry(_cam(x))
		_marca(x + M * Z * 0.45, r * k, f, "R")
		if f > 0.42:
			_son("clic", "bea_clic", x, 0.0)
			var u: float = (f - 0.42) / 0.35
			if u < 1.0:
				_p("AroR", x + M * Z * 0.45, M, r * (1.0 + 0.9 * rapido(u)) * suave((1.0 - u) / 0.4))
				_q("OndaR", _el() + Y * (_piso(_el()) + 0.02), I, Vector3(1, 0.9, 1) * (0.4 + 0.8 * rapido(u)) * suave((1.0 - u) / 0.4))


## Tiro de supresión: casi no suena ni brilla. Un trazo blanco derechito, y el que lo recibe queda viendo estrellas.
func _aullido_de_caceria() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var x: Vector3 = _el() + Y * alto * 0.85
	var d: Vector3 = uno(x - p)
	var D_: float = (x - p).length()
	var M: Basis = lleva(Z, d)
	_son("tiro", "bea_supresion", p, 0.0)
	_humito(t0, p, d, 4, 1, 0.15, 0.7, 0.5)
	var u: float = w / 0.1
	if u < 1.0:
		_p("BrilloE", p, M, 0.42 * (1.0 - u))
	_bala(t0, p, x, 70.0, 0.075, 3.0, "TrazoE")
	var z: float = minf(D_, 70.0 * w)
	_hilo(t0 + 0.02, p, p + d * z, 0.036, 0.5, "E")
	var n: int = int(D_ / 1.4)
	var i: int
	for i__ in n:
		i = i__
		var h: float = 0.7 + 1.4 * i
		u = (w - h / 70.0 - 0.02) / 0.42
		if u > 0.0 and u < 1.0:
			_p("AroE", p + d * h, M, (0.07 + 0.2 * rapido(u)) * suave((1.0 - u) / 0.5))
	i = 0
	for go in golpes:
		var y: Vector3 = go[1] + Y * go[2] * 0.88
		var f = t - go[0] - D_ / 70.0
		if f > 0.0:
			_son("campana", "bea_campana", y, 1.0)
		_pega(go[0] + D_ / 70.0, y, 1.0, 3 + i, 4, "E")
		var j: int
		for j__ in 3:
			j = j__
			u = (f - 0.1 * j) / 0.45
			if u > 0.0 and u < 1.0:
				_p("AroE", y, rx(PI / 2.0), (0.25 + 1.0 * rapido(u)) * suave((1.0 - u) / 0.4))
		var k: float = suave(f / 0.15) * suave((1.1 - f) / 0.2)
		if k > 0.01:
			for j__ in 6:
				j = j__
				var a_ = TAU * j / 6.0 + 5.0 * f
				_p("Estrellita", go[1] + Y * (go[2] + 0.18 + 0.06 * sin(7.0 * f + 2.0 * j)) + dir_(a_) * 0.46, ry(_cam(y)) * rz(2.5 * f + j), 0.16 * k)
		i += 1


## Culatazo: la madera pasa de lado a lado como una media luna, y saltan astillas.
func _mordisco() -> void:
	var t0: float = sale - 0.07
	var w: float = t - t0
	_son("zumba", "bea_culatazo", Vector3(0, 1.0, 0.8), 1.0)
	var u: float = w / 0.34
	var y: float = minf(1.25, 0.25 + alto * 0.6)
	var i: int
	if u > 0.0 and u < 1.0:
		var g: float = lerpf(-1.9, 0.9, rapido(1.6 * u))
		var k: float = suave(u / 0.12) * suave((1.0 - u) / 0.45)
		_q("Tajo", Vector3(0, y, 0.15), ry(g) * rz(0.22), Vector3(1.45, 1.5 * k, 1.45) * (0.75 + 0.25 * rapido(3.0 * u)))
		for i__ in _n(8):
			i = i__
			var f: float = u - 0.05 * i
			if f > 0.0:
				var a_: float = lerpf(-1.9, 0.9, rapido(1.6 * f)) + 0.9
				_p("BrilloF", Vector3(0, y + 0.05 * i * sin(3.0 * i), 0.15) + sd(a_) * 1.42, ry(5.0 * w + i), 0.14 * k)
	i = 0
	for go in golpes:
		var x: Vector3 = go[1] + Y * minf(y, go[2] * 0.75) - uno(plano(go[1])) * 0.25
		_son("pega", "bea_madera", x, 2.0)
		_pega(go[0], x, 1.25, 3 + i, 7)
		_volados(go[0], x, 9, 5 + i, "Astilla", 0.2, 1.0, 2.8, 1.2, 3.4, 0.8)
		u = (t - go[0]) / 0.4
		if u > 0.0 and u < 1.0:
			_p("AroF", x, lleva(Z, uno(plano(x))), (0.3 + 1.0 * rapido(u)) * suave((1.0 - u) / 0.4))
		i += 1


## Bala de alto calibre: un tiro que se lleva el aire por delante. Anillos de choque a todo lo largo, el suelo que se levanta a los dos lados y las hojas detrás.
func _persecucion_salvaje() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var A: float = float(mec.get("alcance", 15.0))
	var fin_: Vector3 = Vector3(0, minf(1.1, p.y), A)
	var d: Vector3 = uno(fin_ - p)
	var M: Basis = lleva(Z, d)
	var D_: float = (fin_ - p).length()
	var v: float = 62.0
	var z: float = minf(D_, v * w)
	_son("tiro", "bea_calibre", p, 4.0)
	_fogon(t0, p, d, 2.6, 1)
	var i: int
	for i__ in 2:
		i = i__
		_anillo(t0 + 0.01 + 0.05 * i, p, d, 0.16, 1.05 - 0.3 * i, 0.34, 1.0 + 1.4 * i, 0.9, 13)
	var u: float = w / 0.4
	if u < 1.0:
		_p("BordeF", p + d * 0.3, I, (0.3 + 1.9 * rapido(u)) * suave((1.0 - u) / 0.4))
		_q("OndaF", Vector3(0, _piso(O) + 0.02, 0), I, Vector3(1, 1, 1) * (0.5 + 2.1 * rapido(u)) * suave((1.0 - u) / 0.35))
	if w < D_ / v + 0.03:
		_p("Tapon", p + d * z, M * rz(40.0 * t), 0.6)
		_q("Trazo", p + d * (z - 0.15), M, Vector3(0.3, 0.3, minf(5.0, z + 0.3)))
		_alumbra(p + d * z, "F", 5.0)
	_hilo(t0 + 0.02, p, p + d * z, 0.11, 0.6, "F")
	var n: int = int(D_ / 1.5)
	var h: float
	var x: Vector3
	for i__ in n:
		i = i__
		h = 1.0 + 1.5 * i
		var f: float = w - h / v
		u = f / 0.6
		if u > 0.0 and u < 1.0:
			_p(("AroF" if i % 2 == 0 else "AroB"), p + d * h, M * rz(1.5 * u + i), (0.18 + (0.95 - 0.25 * (i % 2)) * rapido(u)) * suave((1.0 - u) / 0.45))
		for j in 2:
			var l: float = 1.0 if j == 0 else -1.0
			x = Vector3(p.x * (1.0 - h / D_) + l * (0.35 + 0.85 * rapido(f / 0.7)), 0, p.z + h)
			u = f / (0.75 + 0.15 * (i % 3))
			if u > 0.0 and u < 1.0:
				_p("Humo%d" % ((i + j) % 3), x + Y * (_piso(x) + 0.15 + 0.5 * u), ry(i + 2.0 * u) * rz(-3.0 * l * u), (0.34 + 0.08 * (i % 3)) * suave(u / 0.1) * suave((1.0 - u) / 0.65))
		if i % 2 == 0:
			_hojas(t0 + h / v + 0.02, p + d * h - Y * 0.5, 4, i, 0.25, 1.0, 1.3, 1.3)
	_pega(t0 + D_ / v, fin_, 1.3, 1, 5)
	_vaina(t0 + 0.62, p - d * 1.0, 1, "Vaina", 0.2)
	i = 0
	for go in golpes:
		x = Vector3(go[1].x * 0.5, go[1].y + minf(1.1, go[2] * 0.6), go[1].z)
		h = t0 + maxf(0.0, go[1].z - p.z) / v
		_pega(h, x, 1.5, 3 + i, 7)
		i += 1


## Lo que se junta mientras apunta: el láser fijo en la cabeza, las brújulas que se van cerrando y las estrellas que bajan al caño.
func _carga_jauria() -> void:
	var u: float = clampf(t / (sale - 0.2), 0.0, 1.0)
	var p: Vector3 = _mira()
	var x: Vector3 = _el() + Y * alto * 0.88
	var d: Vector3 = uno(x - p)
	var M: Basis = lleva(Z, d)
	_son("apunta", "bea_apunta", p, -1.0)
	var l: float = (x - p).length()
	var k: float = suave(t / 0.12) * (0.8 + 0.2 * sin(50.0 * t))
	_q("BarraR", p, M, Vector3(0.014 * k, 0.014 * k, l))
	_q("FulgorR", p, M, Vector3(0.055 * k, 0.055 * k, l))
	var f: float
	for i in 3:
		f = suave((u - 0.1 - 0.16 * i) / 0.5)
		var e: float = suave((u - 0.05 - 0.16 * i) / 0.2)
		if e > 0.01:
			_p(("AroE" if i % 2 == 0 else "BrujulaE"), p + d * (0.35 + 0.55 * i), M * rz((2.0 - i) * 3.0 * t), lerpf(1.1, 0.26 + 0.07 * i, f) * e)
	var N: Basis = ry(_cam(x))
	var r: float = lerpf(1.5, 0.34 + 0.1 * alto, rapido(u)) * suave(u / 0.15)
	_brujula(x + N * Z * 0.4, N, r, "R", 3.0 * (1.0 - u) * (1.0 - u) * 4.0, -2.0 * (1.0 - u))
	for i in _n(16):
		var q = _az(2, i)
		f = fposmod(1.5 * t + q.randf(), 1.0)
		var g: float = TAU * q.randf() + 2.0 * f
		var y: Vector3 = p + M * Vector3(cos(g), sin(g), 0.4) * 1.4 * (1.0 - f)
		_p(("Estrellita" if i % 4 == 0 else "BrilloE"), y, M * rz(4.0 * t + i), (0.1 if i % 4 == 0 else 0.08) * nace(f, 0.25, 0.25) * u)
	_p("DestE", p + d * 0.1, rz(4.0 * t), 0.4 * u)
	_alumbra(p, "E", 2.5 * u)


## Tiro a la cabeza: por donde va la bala corre el sabueso de estrellas, y el que muerde es él.
func _jauria() -> void:
	var t0: float = sale
	var w: float = t - t0
	var p: Vector3 = _boca(0, t0, false)
	var x: Vector3 = _el() + Y * alto * 0.88
	var d: Vector3 = uno(x - p)
	var D_: float = (x - p).length()
	var M: Basis = lleva(Z, d)
	_son("tiro", "bea_cabeza", p, 4.0)
	_fogon(t0, p, d, 1.5, 1)
	var u: float = w / 0.45
	if u < 1.0:
		_p("Estrella", p + d * 0.25, M * rz(1.2 * u), 1.5 * nace(u, 0.1, 0.75))
		_p("BordeE", p + d * 0.2, I, (0.3 + 1.3 * rapido(u)) * suave((1.0 - u) / 0.4))
	_bala(t0, p, x, 80.0, 0.11, 4.5, "TrazoE")
	_hilo(t0 + 0.01, p, p + d * minf(D_, 80.0 * w), 0.06, 0.75, "E")
	var T: float = 0.18 + D_ / 26.0
	var f: float = clampf((w - 0.04) / T, 0.0, 1.0)
	var z: float = D_ * f - 0.9 * suave(f / 0.2)
	var e: float = suave(w / 0.1) * (1.0 - suave((w - T - 0.02) / 0.1))
	var C: Basis = lleva(Z, uno(plano(d) + Y * d.y))
	if e > 0.01:
		var y: Vector3 = p + d * maxf(0.0, z) - Y * 0.95 * (1.0 - 0.35 * suave((f - 0.8) / 0.2))
		_sabueso(y, C, 1.18 * e, D_ * f / 2.1, 1.0, suave((f - 0.55) / 0.3), -0.1 + 0.25 * suave((f - 0.8) / 0.2), 1.0, "Est")
		_alumbra(y + Y * 0.8, "E", 4.0 * e)
	var n: int = int(D_ / 0.8)
	var h: float
	for i in n:
		var q = _az(3, i)
		h = 0.5 + 0.8 * i
		u = (w - 0.04 - T * h / D_) / 0.9
		if u > 0.0 and u < 1.0:
			var g: float = TAU * q.randf()
			_p(("Estrellita" if i % 2 == 0 else "BrilloE"), p + d * h + Vector3(cos(g) * d.z, sin(g), -cos(g) * d.x) * (0.15 + 0.35 * u) - Y * 0.25 * u, M * rz(3.0 * u + i), (0.15 if i % 2 == 0 else 0.12) * nace(u, 0.12, 0.6))
	var m: float = t0 + 0.04 + T
	h = t - m + 0.12
	if h > 0.0 and h < 0.62:
		var k: float = suave(h / 0.1) * suave((0.62 - h) / 0.22)
		var bo: float = 1.0 - suave((h - 0.1) / 0.05)
		_cabezota(x - d * (0.95 - 0.55 * suave((h - 0.06) / 0.08)) - Y * 0.1 + Y * 0.05 * sin(60.0 * h) * (1.0 - bo), C, 2.5 * k, bo, 0.9, "Est")
	if w > 0.1:
		_son("ladra", "bea_ladrido", p, 1.0)
	if t > m:
		_son("muerde", "bea_mordida", x, 3.0)
	_pega(m, x, 1.7, 2, 8, "E")
	u = (t - m) / 0.6
	if u > 0.0 and u < 1.0:
		_p("Estrella", x, ry(_cam(x)) * rz(0.8 * u), 2.1 * nace(u, 0.1, 0.75))
		_p("AroE", x, ry(_cam(x)), (0.3 + 1.9 * rapido(u)) * suave((1.0 - u) / 0.35))
		_q("OndaE", _el() + Y * (_piso(_el()) + 0.02), I, Vector3(1, 1, 1) * (0.4 + 1.9 * rapido(u)) * suave((1.0 - u) / 0.35))
		_alumbra(x, "E", 7.0 * (1.0 - u))
	_volados(m, x, 9, 7, "Estrellita", 0.17, 0.8, 2.6, 1.8, 4.2, 1.1)
	_vaina(t0 + 0.55, p - d * 1.0, 1, "Vaina", 0.16)


static func q_(i: int) -> float:
	return 1.0 - 0.16 * float(i % 3)


# ---------------------------------------------------------------- lo que pone recetas_beagle_rastreador.gd

## La boca del arma cuando salió el tiro i (izq: la de la otra mano).
func _boca(_i: int, _t0: float, _izq: bool) -> Vector3:
	return Vector3(-0.15, 1.2, 1.2)


func _mira() -> Vector3:
	return Vector3(-0.15, 1.35, 0.8)


func _yo() -> Vector3:
	return O


func _el() -> Vector3:
	return c


## Hacia dónde está la cámara: lo que tiene cara se da vuelta para que se la vean.
func _cam(_p_: Vector3) -> float:
	return 0.0


## Un sonido, una sola vez.
func _son(clave: String, n: String, p: Vector3, db := 0.0, tono := 1.0) -> void:
	if not _hecho.has(clave):
		_hecho[clave] = true
		_suena(n, p, db, tono)


static func uno(p: Vector3) -> Vector3:
	return p.normalized() if p.length_squared() > 1e-12 else Vector3.UP
