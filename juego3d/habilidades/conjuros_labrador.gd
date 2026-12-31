extends "res://juego3d/habilidades/recetas_esfinge.gd".Magia
## Cómo se mueven los quince maleficios del Labrador brujo y el tiro de su báculo. NO SE EDITA A MANO: lo escribe herramientas/labrador_a_godot.py a partir de herramientas/labrador_conjuros.py,
## que es lo mismo que se ve en la película. Quién los lanza y dónde van las piezas está en recetas_labrador_brujo.gd.
## Cada uno es una función que en cada cuadro dice dónde va cada pieza, con t desde que empieza el gesto y sale, el segundo en que lo suelta. _carga_*: lo que se junta mientras lo carga.

const X := Vector3.RIGHT
## Los materiales de las piezas: [cómo, color, ...]. Los de luz, tal como se ven en pantalla (pasado 1,1 dejan resplandor); en los haces y los bordes, cuánto le suman a lo de atrás; en los mate, el color y
## la luz propia, lineales.
const MATERIAL := {
	"SombO": ["luz", Vector3(0.259, 0.075, 0.537)],
	"Somb": ["luz", Vector3(0.575, 0.172, 1.114)],
	"SombL": ["luz", Vector3(0.974, 0.662, 1.198)],
	"AlmaO": ["luz", Vector3(0.066, 0.558, 0.231)],
	"Alma": ["luz", Vector3(0.187, 1.130, 0.376)],
	"AlmaL": ["luz", Vector3(0.890, 1.220, 0.863)],
	"EspO": ["luz", Vector3(0.141, 0.373, 0.818)],
	"Esp": ["luz", Vector3(0.314, 0.774, 1.130)],
	"EspL": ["luz", Vector3(0.925, 1.170, 1.220)],
	"Blanco": ["luz", Vector3(1.262, 1.262, 1.218)],
	"Negro": ["mate", Vector3(0.016, 0.010, 0.030), Vector3(0.005, 0.002, 0.012), 0.75],
	"Hueso": ["mate", Vector3(0.520, 0.460, 0.350), Vector3(0.070, 0.055, 0.030), 0.75],
	"HuesoO": ["mate", Vector3(0.220, 0.170, 0.120), Vector3(0.020, 0.015, 0.010), 0.75],
	"Piedra": ["mate", Vector3(0.115, 0.115, 0.145), Vector3(0.008, 0.008, 0.012), 0.75],
	"PiedraL": ["mate", Vector3(0.200, 0.200, 0.245), Vector3(0.014, 0.014, 0.020), 0.75],
	"PiedraO": ["mate", Vector3(0.050, 0.050, 0.070), Vector3(0.003, 0.003, 0.005), 0.75],
	"Parpado": ["mate", Vector3(0.090, 0.030, 0.200), Vector3(0.035, 0.010, 0.075), 0.75],
	"Moho": ["mate", Vector3(0.050, 0.185, 0.030), Vector3(0.006, 0.050, 0.006), 0.75],
	"Bicho": ["mate", Vector3(0.085, 0.320, 0.050), Vector3(0.020, 0.100, 0.015), 0.75],
	"BichoL": ["mate", Vector3(0.320, 0.550, 0.170), Vector3(0.060, 0.140, 0.030), 0.75],
	"Corcho": ["mate", Vector3(0.240, 0.130, 0.060), Vector3(0.020, 0.010, 0.005), 0.75],
	"VeloN": ["velo", Vector3(0.091, 0.064, 0.150), 0.76],
	"VeloS": ["velo", Vector3(0.433, 0.175, 0.767), 0.42],
	"VeloA": ["velo", Vector3(0.161, 0.780, 0.317), 0.34],
	"VeloE": ["velo", Vector3(0.302, 0.637, 0.958), 0.36],
	"Vidrio": ["velo", Vector3(0.302, 0.919, 0.433), 0.40],
	"HazS": ["haz", Vector3(0.362, 0.194, 0.551)],
	"HazA": ["haz", Vector3(0.155, 0.443, 0.222)],
	"HazE": ["haz", Vector3(0.207, 0.357, 0.451)],
	"HazP": ["haz", Vector3(0.339, 0.346, 0.372)],
	"BordeS": ["borde", Vector3(0.310, 0.124, 0.620)],
	"BordeA": ["borde", Vector3(0.101, 0.560, 0.168)],
	"BordeE": ["borde", Vector3(0.144, 0.324, 0.450)],
	"FulgorS": ["fulgor", Vector3(0.106, 0.039, 0.242)],
	"FulgorA": ["fulgor", Vector3(0.044, 0.277, 0.078)],
	"FulgorP": ["fulgor", Vector3(0.084, 0.087, 0.101)],
}
## Los que en ella son otros.
const DE_ELLA := {
	"SombO": ["luz", Vector3(0.597, 0.083, 0.425)],
	"Somb": ["luz", Vector3(1.114, 0.184, 0.745)],
	"SombL": ["luz", Vector3(1.198, 0.782, 1.067)],
	"AlmaO": ["luz", Vector3(0.075, 0.578, 0.437)],
	"Alma": ["luz", Vector3(0.242, 1.130, 0.791)],
	"AlmaL": ["luz", Vector3(0.959, 1.220, 1.110)],
	"Negro": ["mate", Vector3(0.030, 0.010, 0.024), Vector3(0.012, 0.002, 0.008), 0.75],
	"Parpado": ["mate", Vector3(0.240, 0.035, 0.140), Vector3(0.080, 0.010, 0.045), 0.75],
	"Moho": ["mate", Vector3(0.030, 0.190, 0.110), Vector3(0.005, 0.045, 0.026), 0.75],
	"Bicho": ["mate", Vector3(0.060, 0.320, 0.190), Vector3(0.015, 0.100, 0.060), 0.75],
	"BichoL": ["mate", Vector3(0.280, 0.550, 0.400), Vector3(0.050, 0.140, 0.090), 0.75],
	"VeloN": ["velo", Vector3(0.150, 0.057, 0.124), 0.76],
	"VeloS": ["velo", Vector3(0.780, 0.161, 0.553), 0.42],
	"VeloA": ["velo", Vector3(0.211, 0.780, 0.571), 0.34],
	"Vidrio": ["velo", Vector3(0.332, 0.919, 0.712), 0.40],
	"HazS": ["haz", Vector3(0.551, 0.218, 0.417)],
	"HazA": ["haz", Vector3(0.180, 0.443, 0.344)],
	"BordeS": ["borde", Vector3(0.620, 0.149, 0.384)],
	"BordeA": ["borde", Vector3(0.123, 0.560, 0.358)],
	"FulgorS": ["fulgor", Vector3(0.242, 0.048, 0.140)],
	"FulgorA": ["fulgor", Vector3(0.055, 0.277, 0.172)],
}

var D := 6.0                             # cuánto dura lo que dura
var lobos: Array = []                    # la manada: [dónde, hacia dónde mira, cuánto corre (0 a 1), cuándo mordió, en qué parte del paso va]
var salida := 0.0


static func crece(w: float, T: float = 0.22) -> float:
	return 0.0 if w <= 0.0 else suave(w / T) * (1.0 + 0.16 * exp(-9.0 * w) * cos(16.0 * w))


static func rebota(u) -> float:
	return 1.0 + 0.22 * exp(-6.0 * u) * sin(11.0 * u) if u > 0.0 else 0.0


static func sd(g) -> Vector3:
	return Vector3(sin(g), 0, cos(g))


static func entre(t_, t0: float, t1: float, ab: float = 0.15, ci: float = 0.3) -> float:
	return suave((t_ - t0) / ab) * (1.0 - suave((t_ - t1) / ci))


## El fuego fatuo de él; en ella, una polilla de luz que aletea.
func _fatuo(p: Vector3, g: float, e: float, k: int) -> void:
	if ella:
		var al: float = 0.25 + 0.75 * absf(cos(15.0 * t + 2.1 * k))
		_q("Polilla", p + Y * 0.3 * e, ry(g) * rx(-0.75), Vector3(0.62 * e * al, 0.62 * e, 0.62 * e))
	else:
		_q("Fuego", p, ry(g + 0.4 * sin(5.0 * t + k)) * rz(0.18 * sin(4.0 * t + 1.7 * k)), Vector3(e, e * (1.0 + 0.14 * sin(17.0 * t + 2.0 * k)), e))


## Chispas que nacen, van de y0 a y1 y se apagan, una y otra vez, entre t0 y t1.
func _polvo(t0: float, t1: float, n: int, k0: int, e: float, pieza: String, p: Vector3, r: float, y0: float, y1: float) -> void:
	if t <= t0 or t >= t1 + 0.3:
		return
	var k: float = suave((t - t0) / 0.2) * suave((t1 + 0.3 - t) / 0.3)
	for i in _n(n):
		var q = _az(11, k0, i)
		var T: float = q.randf_range(0.7, 1.3)
		var u: float = fposmod((t - t0) / T + q.randf(), 1.0)
		var x: Vector3 = p + dir_(TAU * q.randf() + 0.8 * u) * r * sqrt(q.randf()) + Y * lerpf(y0, y1, u)
		_p(pieza, x, ry(3.0 * u + i), e * q.randf_range(0.6, 1.35) * nace(u, 0.25, 0.4) * k)


## Reventón: el destello, la onda y chispas con peso.
func _estallido(t0: float, p: Vector3, r: float, k0: int, l: String, n: int, onda: bool = true, vy0: float = 2.0, vy1: float = 4.0, brilla: bool = true) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > 0.9:
		return
	var u: float = w / 0.3
	if brilla and u < 1.0:
		_p("Dest" + l, p, ry(k0 + 2.0 * u) * rx(u), r * nace(u, 0.15, 0.7))
	u = w / 0.5
	if onda and u < 0.9:
		_q("Onda" + l, plano(p) + Y * (_piso(p) + 0.02), ry(k0), Vector3(1, 0.6 + 0.6 * (1.0 - u), 1) * r * (0.25 + rapido(u)))
	for i in _n(n):
		var q = _az(14, k0, i)
		var T: float = q.randf_range(0.45, 0.8)
		var g: float = q.randf_range(0.0, TAU)
		var v: float = q.randf_range(1.2, 2.6) * sqrt(r)
		var vy: float = q.randf_range(vy0, vy1)
		if w < T:
			_p("Brillo" + l, p + dir_(g) * v * w + Y * maxf(0.05 - p.y, vy * w - 4.9 * w * w), ry(9.0 * w + i) * rx(5.0 * w), 0.12 * (1.0 - w * w / (T * T)))


## Cosas con peso que salen volando, rebotan una vez y se achican: piedras, cubos, huesos, vidrios.
func _volados(t0: float, p: Vector3, n: int, k0: int, pieza: String, e: float, v0: float, v1: float, vy0: float, vy1: float, dura: float) -> void:
	var w: float = t - t0
	if w <= 0.0 or w > dura * 1.2:
		return
	for i in _n(n):
		var q = _az(15, k0, i)
		var g: float = TAU * (i + 0.7 * q.randf()) / n
		var v: float = q.randf_range(v0, v1)
		var vy: float = q.randf_range(vy0, vy1)
		var T: float = dura * q.randf_range(0.8, 1.2)
		var z: float = q.randf_range(-1.0, 1.0)
		var es: float = e * q.randf_range(0.65, 1.3)
		if w > T:
			continue
		var h: float = maxf(0.0, p.y - _piso(p))
		var t1: float = (vy + sqrt(vy * vy + 19.6 * h)) / 9.8
		var y: float = p.y + vy * w - 4.9 * w * w
		if w > t1:
			y = _piso(p) + maxf(0.0, 0.38 * vy * (w - t1) - 4.9 * (w - t1) * (w - t1))
		_p(pieza, Vector3(p.x + cos(g) * v * w, y + 0.4 * es, p.z + sin(g) * v * w), ry(g) * rx(9.0 * w * (1.0 + z)) * rz(7.0 * w * z + i), es * suave(w / 0.05) * (1.0 - pow(w / T, 3)))


## Una corona de llamas de sombra que se abre.
func _corona(t0: float, p, r: float, n: int, k0: int, dura: float, alto_: float = 1.0) -> void:
	var u: float = (t - t0) / dura
	if u <= 0.0 or u >= 1.0:
		return
	for i in n:
		var q = _az(16, k0, i)
		var g: float = TAU * i / n + q.randf_range(-0.2, 0.2)
		var d: Vector3 = dir_(g)
		_p(("FuegoS" if i % 3 != 0 else "Fuego"), p + d * r * q.randf_range(0.7, 1.05) * (0.25 + 0.75 * rapido(u * 1.3)), lleva(Y, Y + d * (0.9 - 0.5 * u)) * ry(g), r * alto_ * q.randf_range(0.55, 0.95) * nace(u, 0.16, 0.62))


## Los fuegos que cuentan el tiempo: uno por segundo. Brotan uno detrás de otro y se van apagando de a uno.
func _velas(t0: float, p: Vector3, n: int, r: float, dura: float, e: float) -> void:
	for i in n:
		var g: float = TAU * i / n
		var x: Vector3 = p + sd(g) * r
		x.y = _piso(x)
		var w: float = t - t0 - 0.05 * i
		var ap: float = t0 + dura * (i + 1) / n
		var k: float = crece(w, 0.18) * (1.0 - suave((t - ap + 0.1) / 0.14))
		if k > 0.01:
			_p("HuesoN", x + Y * 0.1 * e, ry(g) * rz(0.9), 0.34 * e * k)
			_p("HuesoN", x + Y * 0.1 * e, ry(g + PI * 0.5) * rz(-0.9), 0.34 * e * k)
			_fatuo(x + Y * 0.16 * e, g, 0.62 * e * k, i)
		var u: float = (t - ap) / 0.6
		if u > 0.0 and u < 1.0:
			_p("BrilloA", x + Y * (0.35 * e + 0.7 * u), ry(3.0 * u), 0.22 * e * nace(u, 0.2, 0.5))


## Al que toca se le cierra una cáscara de piedra encima, y le crecen puntas de roca desde el suelo hasta que se quiebran.
func _petrifica(t0, p: Vector3, h, dura: float, k0: int) -> void:
	var w = t - t0
	if w <= 0.0 or w > dura + 0.9:
		return
	var u = w / 0.2
	var r: float = clampf(0.3 + 0.26 * h, 0.45, 1.6)
	if u < 1.25:
		var k: float = 1.0 + 0.75 * (1.0 - rapido(u))
		_q("Costra", p + Y * h * 0.52, ry(1.4 * (1.0 - rapido(u)) + k0), Vector3(r * 0.95, h * 0.6, r * 0.95) * k * suave(w / 0.05) * (1.0 - suave((u - 0.95) / 0.3)))
	for i in 8:
		var q = _az(17, k0, i)
		var g: float = TAU * (i + 0.5 * q.randf()) / 8.0
		var a_ = h * q.randf_range(0.3, 0.62)
		var e: float = crece(w - 0.012 * i, 0.12) * (1.0 - suave((w - dura) / 0.1))
		_q("Pico%d" % (i % 3), p + dir_(g) * r * q.randf_range(0.8, 1.1), lleva(Y, Y - dir_(g) * 0.28) * ry(g * 3.0), Vector3(0.9 * a_ + 0.12, a_ * 1.15, 0.9 * a_ + 0.12) * e)
	_estallido(t0 + 0.04, p + Y * h * 0.5, 0.75 * h, k0 + 40, "P", 7, false)
	_volados(t0 + dura, p + Y * h * 0.45, 12, k0 + 50, "Roca%d" % (k0 % 2), 0.17 * maxf(1.0, 0.7 * h), 0.9, 2.2, 1.6, 3.4, 0.75)
	_estallido(t0 + dura, p + Y * h * 0.45, 0.8 * h, k0 + 60, "P", 5, true)


## Un lobo entero. f: en qué parte del galope va (en vueltas); corre: de 0 parado a 1; boca y cab: cuánto abre la boca y hacia dónde sube la cabeza (negativo, arriba); alza: el cuerpo.
func _lobo(p: Vector3, g: float, e: float, f: float, corre: float, boca: float, cab: float, alza: float, som: bool, perro: bool) -> void:
	var pre: String = "Som" if som else "Lobo"
	var M: Basis = ry(g)
	var L: Basis = M * rx(alza + corre * 0.2 * sin(TAU * f))
	var q: Vector3 = p + Y * (0.79 + corre * 0.13 * absf(sin(TAU * f)) + 0.012 * sin(5.0 * t + f)) * e
	_p(pre + "T", q, L, e)
	var n: Vector3 = q + L * Vector3(0, 0.17, 0.52) * e
	var C: Basis = M * rx(cab + corre * 0.1 * sin(TAU * f + 1.0))
	_p(("PerroC" if perro else pre + "C"), n, C, e)
	_p(pre + "M", n + C * Vector3(0, -0.075, 0.12) * e, C * rx(boca), e)
	_p(pre + "K", q + L * Vector3(0, 0.03, -0.52) * e, L * ry(0.4 * sin(9.0 * t + 5.0 * f)) * rx(0.35 - 0.45 * corre + 0.12 * sin(TAU * f)), e)
	for i in 4:
		var x: float = 0.13 if i % 2 == 0 else -0.13
		var at: float = 1.0 if i > 1 else 0.0
		var ph: float = TAU * (f + [0.0, 0.14, 0.46, 0.6][i])
		var a1: float = 0.95 * corre * sin(ph) - 0.34 * at - alza * 0.6
		var a2: float = 0.42 * at + corre * (0.6 + 0.6 * cos(ph))
		var h: Vector3 = q + L * Vector3(x, -0.09, 0.36 - 0.8 * at) * e
		var U: Basis = M * rx(a1)
		_p(pre + "A", h, U, e)
		_p(pre + "B", h + U * Vector3(0, -0.34, 0) * e, U * rx(a2), e)


## Solo la cabeza, que muerde o que aúlla.
func _cabeza(p: Vector3, M: Basis, e: float, boca: float, som: bool, perro: bool) -> void:
	var pre: String = "Som" if som else "Lobo"
	_p(("PerroC" if perro else pre + "C"), p, M, e)
	_p(pre + "M", p + M * Vector3(0, -0.075, 0.12) * e, M * rx(boca), e)


## El golpe después de un maleficio de piedra: una piedra de tumba que gira, con sus medialunas verdes, y se parte al llegar.
func _tiro_de_piedra() -> void:
	var u: float = t / vuela
	var d: Vector3 = uno(b - a)
	if u < 1.0:
		var x: Vector3 = a.lerp(b, u)
		var e: float = 0.55 + 0.45 * minf(1.0, u * 5.0)
		var M: Basis = lleva(Z, d)
		_p("Roca0", x, M * rz(5.0 * t) * rx(11.0 * t), 0.44 * e)
		for j in 2:
			var g: float = PI * j + 13.0 * t
			_p("MediaA", x + M * Vector3(cos(g), sin(g), 0) * 0.31 * e, M * rz(g), 0.115 * e)
		_alumbra(x, "A", 1.0)
		for i in _n(7):
			var r: float = 0.26 + 0.17 * i
			if r < u * (b - a).length():
				_p(("Roca1" if i % 2 == 0 else "BrilloA"), x - d * r + Vector3(0.07 * sin(9.0 * i + 16.0 * t), 0.07 * cos(7.0 * i + 13.0 * t), 0), ry(i + 6.0 * t) * rx(2.0 * i), (0.17 if i % 2 == 0 else 0.11) * (1.0 - i / 7.5))
	var w: float = t / 0.18
	if w < 1.0:
		_p("DestA", a, rz(w), 0.34 * nace(w, 0.2, 0.6))
	_estallido(vuela, b, 0.66, 44, "A", 5, false)
	_volados(vuela, b, 7, 45, "Roca1", 0.24, 0.8, 1.9, 1.2, 2.8, 0.6)


## Un orbe de sombra con el corazón verde y dos medialunas que le dan vueltas.
func _tiro() -> void:
	if elemento == "naturaleza":
		_tiro_de_piedra()
		return
	var u: float = t / vuela
	var d: Vector3 = uno(b - a)
	if u < 1.0:
		var x: Vector3 = a.lerp(b, u)
		var e: float = 0.55 + 0.45 * minf(1.0, u * 5.0)
		var M: Basis = lleva(Z, d)
		_p("Orbe", x, M * rz(9.0 * t), 0.155 * e)
		_p("Cola", x - d * 0.02, lleva(Y, -d) * ry(7.0 * t), 0.24 * e)
		for j in 2:
			var g: float = PI * j + 15.0 * t
			_p("Media", x + M * Vector3(cos(g), sin(g), 0) * 0.29 * e, M * rz(g), 0.115 * e)
		_alumbra(x, "S", 1.3)
		for i in _n(8):
			var r: float = 0.3 + 0.15 * i
			if r < u * (b - a).length():
				_p(("BrilloS" if i % 3 != 0 else "BrilloA"), x - d * r + Vector3(0.06 * sin(9.0 * i + 20.0 * t), 0.06 * cos(7.0 * i + 17.0 * t), 0), ry(i), 0.12 * (1.0 - i / 8.0))
	var w: float = t / 0.18
	if w < 1.0:
		_p("DestS", a, rz(w), 0.36 * nace(w, 0.2, 0.6))
	w = t - vuela
	_estallido(vuela, b, 0.72, 40, "S", 6, false)
	_volados(vuela, b, 5, 41, "CuboN", 0.1, 0.8, 1.8, 1.0, 2.4, 0.5)
	if w > 0.0 and w < 0.36:
		var v: float = w / 0.36
		_p("AroS", b, lleva(Z, d) * rz(3.0 * v), 0.55 * rapido(v) * suave((1.0 - v) / 0.5))
		_fatuo(b + Y * (0.05 + 0.5 * v), 3.0 * v, 0.36 * nace(v, 0.2, 0.5), 3)


## Un orbe que se arma: la cáscara gira, tres medialunas le dan vueltas y le llegan cubos y fuegos.
func _junta_orbe(x: Vector3, k: float, e: float) -> void:
	_p("Orbe", x, ry(3.0 * t) * rx(2.0 * t), e * k * (1.0 + 0.05 * sin(TAU * 7.0 * t)))
	var g: float
	for j in 3:
		g = TAU * j / 3.0 + 7.0 * t
		var M: Basis = ry(0.5 * t) * rx(0.5 + 0.4 * j)
		_p(("Media" if j != 1 else "MediaA"), x + M * dir_(g) * e * 1.55 * k, M * rx(-PI * 0.5) * rz(-g), e * 0.46 * k)
	for i in _n(9):
		var q = _az(3, i)
		var u: float = fposmod(t * 1.5 + q.randf(), 1.0)
		g = TAU * q.randf() + 3.5 * u
		var r: float = e * 1.4 + 1.0 * (1.0 - u)
		_p(["CuboN", "CuboS", "BrilloA"][i % 3], x + Vector3(cos(g) * r, (q.randf() - 0.4) * 1.4 * (1.0 - u), sin(g) * r), ry(5.0 * u + i) * rx(4.0 * u), 0.085 * nace(u, 0.3, 0.25) * k)
	_alumbra(x, "S", 1.6 * k)


func _carga_orbe_sombrio() -> void:
	_son("junta", "lab_junta", _mano(), -3.0)
	_junta_orbe(_mano() + Y * 0.1 + Z * 0.1, suave((t - 0.1) / 0.4), 0.24)


## Una luna negra que viaja: revienta en una calavera de humo morado.
func _orbe_sombrio() -> void:
	var tp: float = sale + vuela
	var u: float
	if t < tp:
		u = (t - sale) / vuela
		var d: Vector3 = uno(b - a)
		var x: Vector3 = a.lerp(b, u)
		var e: float = 0.24 + 0.16 * suave(u * 3.0)
		var M: Basis = lleva(Z, d)
		_son("vuela", "lab_orbe", x)
		_p("Orbe", x, M * rz(8.0 * t), e)
		_p("BordeS", x, I, e * 1.45)
		_p("Cola", x, lleva(Y, -d) * ry(6.0 * t), e * 1.5)
		var g: float
		for j in 3:
			g = TAU * j / 3.0 + 13.0 * t
			_p(("Media" if j != 1 else "MediaA"), x + M * Vector3(cos(g), sin(g), 0) * e * 1.7, M * rz(g), e * 0.55)
		for j in 2:
			g = PI * j + 9.0 * t
			_fatuo(x - d * 0.75 + M * Vector3(cos(g), sin(g), 0) * 0.42, g, 0.3, j)
		for i in _n(12):
			var r: float = 0.6 + 0.24 * i
			if r < u * (b - a).length():
				_p(["BrilloS", "CuboN", "BrilloA"][i % 3], x - d * r + Vector3(sin(5.0 * i), cos(4.0 * i), sin(3.0 * i)) * 0.16, ry(i + 5.0 * t), 0.15 * (1.0 - i / 12.0))
		_alumbra(x, "S", 3.0)
	var w: float = t - tp
	if w <= 0.0:
		return
	_son("revienta", "lab_revienta", b, 1.0)
	var p: Vector3 = plano(b) + Y * _piso(b)
	_estallido(tp, b, 1.7, 0, "S", 14, true, 2.0, 5.0)
	_corona(tp, p, 1.25, 11, 1, 0.62, 0.9)
	_volados(tp, b, 12, 2, "CuboS", 0.15, 1.2, 3.2, 1.6, 4.4, 0.75)
	u = w / 0.34
	if u < 1.0:
		_p("BordeS", b, ry(u), R * (0.3 + 0.85 * rapido(u)) * suave((1.0 - u) / 0.4))
	u = (w - 0.03) / 0.95
	if u > 0.0 and u < 1.0:
		_p("CalaveraS", b + Y * (0.15 + 1.1 * rapido(u)), ry(_cam(b)) * rx(-0.2 + 0.2 * sin(9.0 * u)), 1.25 * (0.35 + 0.65 * rapido(u * 2.2)) * suave(u / 0.08) * suave((1.0 - u) / 0.35))
	var k: float = suave(w / 0.1) * (1.0 - suave((w - 0.75) / 0.4))
	if k > 0.01:
		_q("Sello", p + Y * 0.01, ry(1.6 * w), Vector3(1, 1, 1) * R * k)
		_q("HazS", p, I, Vector3(R * 0.9, 1.5, R * 0.9) * k)
	_alumbra(b, "S", 6.0 * (1.0 - minf(1.0, w / 0.6)))


## Se abre un hoyo negro adelante de él, y por el borde asoman las uñas.
func _carga_garras_del_abismo() -> void:
	var k: float = suave((t - 0.12) / 0.4)
	var p: Vector3 = Vector3(0, 0.01, 1.05)
	_son("hoyo", "lab_grunido", p, -4.0)
	_q("Hoyo", p, ry(0.7 * t), Vector3(0.72 * k, 1, 0.6 * k))
	for i in 5:
		var g: float = TAU * i / 5.0 + 0.5
		_p("Garra%d" % (i % 2), p + dir_(g) * 0.44 * k, ry(-g - PI * 0.5), 0.34 * k * (0.7 + 0.3 * sin(11.0 * t + 2.0 * i)))
	_polvo(0.15, 9.0, 10, 1, 0.1, "BrilloS", p, 0.6, 0.05, 1.1)
	_alumbra(p + Y * 0.4, "S", 1.2 * k)


## Una fila de zarpas gigantes de sombra sale del suelo, agarra y se hunde. A los que tocó los deja de piedra.
func _garras_del_abismo() -> void:
	var tp: float = sale + vuela
	var n: int = 6
	_son("salen", "lab_garras", Vector3(0, 0.5, 2.5), 1.0)
	var i: int
	for i__ in n:
		i = i__
		var z: float = 0.85 + 0.84 * i
		var p: Vector3 = Vector3((0.2 if i % 2 == 0 else -0.2), 0, z)
		p.y = _piso(p)
		var w: float = t - sale - 0.05 * i
		var k: float = crece(w, 0.13)
		var ci: float = suave((t - tp + 0.06) / 0.12)
		var hu: float = suave((t - tp - 0.42 - 0.03 * i) / 0.3)
		var a_: float = suave(w / 0.1) * (1.0 - suave((t - tp - 0.72 - 0.03 * i) / 0.25))
		if a_ > 0.01:
			_q("Hoyo", p + Y * (0.004 * i), ry(1.3 * i + 0.6 * w), Vector3(0.86 * a_, 1, 0.74 * a_))
		if k > 0.01 and hu < 1.0:
			var e: float = 1.32 if i % 2 == 0 else 1.18
			var gi: Basis = ry((0.45 if i % 2 == 0 else -0.45))
			_q("Zarpa", p - Y * 1.5 * hu + Y * 0.05 * sin(9.0 * w), gi * rx(-0.45 + 0.35 * rapido(w / 0.2) + 0.62 * ci * (1.0 - 0.5 * hu)), Vector3(e, e * (0.25 + 0.75 * k), e))
			for j in 3:
				var x: float = -1.0 + j
				_p("Garra%d" % (j % 2), p + Vector3(x * 0.52, -1.2 * hu, 0.28 - 0.18 * absf(x)), ry(x * 0.9) * rx(0.3 * ci), (0.62 + 0.1 * sin(5.0 * i + j)) * crece(w - 0.04 - 0.02 * j, 0.1) * (1.0 - hu))
		_volados(sale + 0.05 * i, p + Y * 0.05, 5, 10 + i, "CuboN", 0.12, 0.6, 1.8, 2.0, 3.8, 0.6)
		_estallido(sale + 0.05 * i, p + Y * 0.1, 0.65, 20 + i, "S", 4, true)
		_corona(sale + 0.05 * i, p, 0.48, 5, 30 + i, 0.55, 1.1)
	_alumbra(Vector3(0, 0.8, 2.6), "S", 4.0 * entre(t, sale, tp + 0.3, 0.1, 0.4))
	i = 0
	for g in golpes:
		_petrifica(g[0], g[1], g[2], float(mec.get("estado", {}).get("s", 1.0)), i)
		i += 1


## La luna del báculo se traga la luz de alrededor.
func _carga_rayo_oscuro() -> void:
	var x: Vector3 = _luna()
	var k: float = suave((t - 0.08) / 0.45)
	_son("junta", "lab_junta", x, -3.0, 0.8)
	_p("Nada", x, I, 0.17 * k)
	_p("BordeS", x, I, 0.3 * k * (1.0 + 0.08 * sin(50.0 * t)))
	var u: float
	for j in 2:
		u = fposmod(2.4 * t + 0.5 * j, 1.0)
		_p("AroS", x, ry(0.4 * t + j) * rx(0.5 + j), (0.85 - 0.62 * u) * nace(u, 0.25, 0.2) * k)
	for i in _n(8):
		var q = _az(4, i)
		u = fposmod(2.0 * t + q.randf(), 1.0)
		var d: Vector3 = uno(Vector3(q.randf() - 0.5, q.randf() - 0.5, q.randf() - 0.5))
		_q("Chispazo%d" % (i % 3), x + d * (0.95 - 0.7 * u), lleva(Z, -d), Vector3(0.7, 0.7, 0.34 * (1.0 - u) + 0.05) * nace(u, 0.2, 0.3) * k)
	_alumbra(x, "S", 2.0 * k)


## Un rayo morado con cabeza de lobo: corre con la boca abierta hasta el fondo y muerde.
func _rayo_oscuro() -> void:
	var w: float = t - sale
	if w < 0.03:
		a = _luna()
	var A: float = float(mec.get("alcance", 8.0))
	var fin_: Vector3 = Vector3(0, 1.05, A)
	var d: Vector3 = uno(fin_ - a)
	var D_: float = (fin_ - a).length()
	var v: float = 60.0
	var l: float = minf(D_, v * w)
	var e: float = suave((0.52 - w) / 0.24) * (1.0 + 0.12 * sin(TAU * 23.0 * t))
	var M: Basis = lleva(Z, d)
	_son("rayo", "lab_rayo", a, 1.0)
	var i: int
	var g
	var q
	var z: float
	if e > 0.01:
		_q("BarraS", a, M, Vector3(0.06 * e, 0.06 * e, l))
		_q("FulgorS", a, M, Vector3(0.17 * e, 0.17 * e, l))
		_q("FulgorS", a, M, Vector3(0.29 * e, 0.29 * e, l))
		var r
		for j in 2:
			r = 0.2 + 0.12 * j
			_q(("EspiralS" if j == 0 else "EspiralA"), a, lleva(Y, d) * ry((-15.0 if j == 0 else 17.0) * t), Vector3(r * e, l, r * e))
		for j in 4:
			z = fposmod(0.27 * j + 2.2 * w, 1.0) * l
			_p("AroS", a + d * z, M * rz(6.0 * t + j), (0.32 + 0.1 * sin(8.0 * z)) * e * suave(z / 1.0))
		for i__ in _n(18):
			i = i__
			q = _az(5, i, int(floor(t * 22.0)))
			z = q.randf() * l
			g = TAU * q.randf()
			r = M * Vector3(cos(g), sin(g), q.randf_range(-0.8, 0.8))
			_q("Chispazo%d" % (i % 3), a + d * z + r * 0.05, lleva(Z, r), Vector3(1.7, 1.7, q.randf_range(0.45, 1.05)) * e)
		_p("DestS", a, rz(5.0 * t), 0.62 * nace(minf(0.999, w / 0.34), 0.12, 0.6))
		_alumbra(a + d * l, "S", 4.0 * e)
	var u: float = w - D_ / v
	var k: float = suave(w / 0.04) * (1.0 - suave((u - 0.1) / 0.26))
	if k > 0.01:
		var mu: float = suave((u + 0.02) / 0.06)
		_cabeza(a + d * (l - 0.35 + 0.25 * mu), M * rx(0.1 * sin(40.0 * w)), 1.55 * k, lerpf(0.95, 0.1, mu), true, false)
		_p("Cola", a + d * (l - 0.4), lleva(Y, -d) * ry(9.0 * t), 0.62 * k)
	_estallido(sale + D_ / v, fin_, 1.15, 0, "S", 12, false, 1.0, 3.5)
	_volados(sale + D_ / v, fin_, 9, 1, "CuboN", 0.13, 0.8, 2.4, 1.4, 3.4, 0.7)
	i = 0
	for g__ in golpes:
		g = g__
		var x: Vector3 = g[1] + Y * g[2] * 0.55
		_estallido(g[0], x, 1.0, 3 + i, "S", 8, false)
		_volados(g[0], x, 6, 13 + i, "CuboS", 0.11, 0.8, 2.2, 1.2, 3.0, 0.6)
		i += 1
	for i__ in _n(18):
		i = i__
		q = _az(6, i)
		z = (i + 0.5) / 18.0
		u = (w - z * D_ / v - 0.1) / q.randf_range(0.5, 0.9)
		if u > 0.0 and u < 1.0:
			_p(("CuboN" if i % 2 == 0 else "BrilloS"), a + d * D_ * z + Vector3(q.randf_range(-0.2, 0.2), q.randf_range(-0.1, 0.2) + 0.45 * u, q.randf_range(-0.2, 0.2)), ry(4.0 * u + i) * rx(3.0 * u), 0.11 * nace(u, 0.1, 0.6))


## Hace girar un agujero negro chiquito sobre la palma.
func _carga_vacio() -> void:
	var x: Vector3 = _mano() + Y * 0.16
	var k: float = suave((t - 0.15) / 0.6)
	_son("junta", "lab_vacio_carga", x, -2.0)
	_p("Nada", x, I, 0.15 * k)
	_p("BordeS", x, I, 0.25 * k)
	_p("Remolino", x - Y * 0.02, rx(0.35) * ry(-9.0 * t), 0.52 * k)
	for i in _n(12):
		var q = _az(7, i)
		var u: float = fposmod(1.3 * t + q.randf(), 1.0)
		var g: float = TAU * q.randf() + 7.0 * u
		var r: float = 0.2 + 1.15 * (1.0 - u)
		_p(["CuboN", "CuboS", "CuboA"][i % 3], x + Vector3(cos(g) * r, (q.randf() - 0.6) * 1.1 * (1.0 - u), sin(g) * r), ry(7.0 * u) * rx(5.0 * u + i), 0.12 * (1.0 - 0.6 * u) * nace(u, 0.25, 0.1) * k)
	_alumbra(x, "S", 1.6 * k)


## Un agujero negro: el piso se vuelve remolino y se traga cubos, piedras y huesos. Al final se cierra de golpe y los escupe.
func _vacio() -> void:
	var w: float = t - sale
	var c_: Vector3 = c
	var R_: float = R
	var D_: float = D
	var u: float = w / 0.2
	var x: Vector3
	if u < 1.0:
		x = a.lerp(c_ + Y * 1.1, u) + Y * 0.8 * sin(PI * u)
		_p("Nada", x, I, 0.15 + 0.1 * u)
		_p("BordeS", x, I, 0.27 + 0.2 * u)
		_alumbra(x, "S", 2.0)
	w = w - 0.12
	var k: float = crece(w, 0.35) * (1.0 - suave((w - D_ + 0.05) / 0.22))
	_son("abre", "lab_vacio", c_ + Y, 1.0)
	if k > 0.01:
		var la: float = 1.0 + 0.1 * exp(-5.0 * fposmod(w, 1.0))
		_q("Hoyo", c_ + Y * 0.006, ry(-0.8 * t), Vector3(R_ * k, 1, R_ * k))
		_q("Remolino", c_ + Y * 0.02, ry(-4.2 * t), Vector3(R_ * 0.98 * k, 1.6, R_ * 0.98 * k))
		_q("Remolino", c_ + Y * 0.05, ry(-7.0 * t + 1.0), Vector3(R_ * 0.62 * k, 2.6, R_ * 0.62 * k))
		_q("HazS", c_, I, Vector3(R_ * 0.97 * k, 0.55, R_ * 0.97 * k))
		x = c_ + Y * (1.25 + 0.05 * sin(3.0 * t))
		_p("Nada", x, I, 0.44 * k * la)
		_p("BordeS", x, I, 0.74 * k * la)
		_q("Remolino", x - Y * 0.02, rz(0.32) * rx(0.22) * ry(-9.0 * t), Vector3(1.28, 0.6, 1.28) * k)
		_p("AroS", x, rz(0.32) * rx(0.22 + PI * 0.5) * rz(3.0 * t), 1.02 * k)
		_q("EspiralS", c_, ry(6.0 * t), Vector3(0.5 * k, 1.2, 0.5 * k))
		_alumbra(x, "S", 3.4 * k)
		var v: float
		for i in _n(34):
			var q = _az(8, i)
			var T: float = q.randf_range(1.0, 1.7)
			v = fposmod(w / T + q.randf(), 1.0)
			var g: float = TAU * q.randf() - 1.6 * v - 7.5 * v * v * v
			var r: float = (R_ * q.randf_range(0.75, 1.08) - 0.2) * (1.0 - v * v) + 0.12
			var y: float = 0.1 + 1.15 * v * v * v + 0.25 * sin(PI * v) * q.randf()
			var e: float = q.randf_range(0.11, 0.21) * suave(v / 0.12) * (1.0 - 0.75 * v * v) * suave((1.0 - v) / 0.06) * k
			var gi: Basis = ry(g + 4.0 * v) * rx(6.0 * v + i)
			if i % 6 == 5:
				_p("HuesoN", c_ + dir_(g) * r + Y * y, gi, 2.1 * e)
			elif i % 6 == 4:
				_p("Roca0", c_ + dir_(g) * r + Y * y, gi, 1.5 * e)
			else:
				_p(["CuboN", "CuboS", "CuboN", "CuboA"][i % 6], c_ + dir_(g) * r + Y * y, gi, e)
		for j in 3:
			v = fposmod(w * 0.8 + j / 3.0, 1.0)
			_q("OndaS", c_ + Y * 0.03, ry(-3.0 * v + j), Vector3(1, 0.5, 1) * R_ * (1.04 - 0.9 * v) * nace(v, 0.15, 0.2) * k)
	_velas(sale + 0.15, c_, int(D_), R_ * 0.97, D_ - 0.15, 0.8)
	var t1: float = sale + 0.12 + D_ + 0.14
	if t > t1:
		_son("cierra", "lab_revienta", c_ + Y, -1.0, 1.2)
	_estallido(t1, c_ + Y * 1.2, 1.7, 2, "S", 14, false, 1.0, 4.0)
	_volados(t1, c_ + Y * 1.2, 14, 3, "CuboS", 0.15, 1.2, 3.4, 1.0, 3.6, 0.8)
	_volados(t1, c_ + Y * 1.2, 5, 4, "HuesoN", 0.34, 1.0, 2.4, 1.6, 3.6, 0.85)


## La luna del báculo sube, se le despega y se empieza a tapar.
func _carga_eclipse() -> void:
	var x: Vector3 = _luna()
	var u: float = suave((t - 0.45) / 0.95)
	var k: float = suave((t - 0.35) / 0.4)
	var p: Vector3 = x.lerp(Vector3(0, 3.5, 0.3), u)
	_son("sube", "lab_eclipse_carga", p, -1.0)
	_p("Luna", p, ry(0.6 * t), (0.13 + 0.42 * u) * k)
	_p("Corona", p, ry(_cam(p)) * rx(-0.35) * rz(0.8 * t), (0.14 + 0.44 * u) * k)
	_p("BordeA", p, I, (0.24 + 0.52 * u) * k)
	_q("EspiralS", O, ry(-5.0 * t), Vector3(0.85 * k, 3.2 * u + 0.1, 0.85 * k))
	_q("HazS", O, I, Vector3(1.05 * k, 1.6 + 1.2 * u, 1.05 * k))
	_polvo(0.3, 9.0, 16, 1, 0.11, "BrilloA", O, 1.0, 0.1, 3.0)
	_alumbra(p, "A", 2.2 * k)


## Una luna negra con aro de fuego verde tapa el cielo. Abajo todo queda en sombra, y seis fuegos cuentan los segundos.
func _eclipse() -> void:
	var ts: float = sale
	var w: float = t - ts
	var c_: Vector3 = c
	var R_: float = R
	var D_: float = D + vuela
	_son("tapa", "lab_eclipse", c_ + Y * 2.0, 1.0)
	var su: float = suave(w / 0.42)
	var fin_: float = suave((w - D_ - 0.05) / 0.45)
	var x: Vector3 = Vector3(0, 3.5, 0.3).lerp(c_ + Vector3(0, 5.3, -0.9), su) + Y * (0.06 * sin(1.7 * t) + 1.2 * sin(PI * su))
	var k: float = 1.0 - fin_
	var e: float = lerpf(0.55, 1.18, su) * k * (1.0 + 0.04 * exp(-5.0 * fposmod(w - vuela, 1.0)))
	_p("Luna", x, ry(0.35 * t), e)
	_p("Corona", x, ry(_cam(x)) * rx(-0.45) * rz(0.55 * t), e * 1.02)
	_p("Corona", x, ry(_cam(x)) * rx(-0.45) * rz(-0.35 * t + 1.0), e * 1.1)
	_p("BordeA", x, I, e * 1.38)
	_alumbra(x - Y * 1.3, "A", 3.0 * k)
	var a_: float = crece(w - 0.1, 0.4) * k
	var j: int
	var g: float
	if a_ > 0.01:
		_q("Sombra", c_ + Y * 0.008, ry(0.1 * t), Vector3(R_ * a_, 1, R_ * a_))
		_q("Sello", c_ + Y * 0.03, ry(0.16 * t), Vector3(R_ * 0.98 * a_, 1, R_ * 0.98 * a_))
		_q("Sello2", c_ + Y * 0.035, ry(-0.26 * t), Vector3(R_ * 0.98 * a_, 1, R_ * 0.98 * a_))
		_q("HazS", c_, I, Vector3(R_ * 0.975 * a_, 1.0, R_ * 0.975 * a_))
		for j__ in 4:
			j = j__
			g = TAU * j / 4.0 + 0.5 * t
			_q("FuegoS", c_ + dir_(g) * R_ * 0.52 * a_, ry(-g), Vector3(0.55, 0.85 + 0.12 * sin(13.0 * t + j), 0.55) * a_)
	for j__ in int(D):
		j = j__
		var u: float = (w - vuela - j) / 0.42
		if u > 0.0 and u < 1.0:
			for i in 3:
				var q = _az(9, j, i)
				g = TAU * (i / 3.0 + 0.3 * q.randf())
				var p: Vector3 = c_ + dir_(g) * R_ * q.randf_range(0.25, 0.85)
				var d: Vector3 = p - x
				_q("BarraS", x, lleva(Z, d), Vector3(0.045, 0.045, d.length()) * Vector3(1, 1, 1) * nace(u, 0.1, 0.75))
				_q("FulgorS", x, lleva(Z, d), Vector3(0.22 * nace(u, 0.1, 0.75), 0.22 * nace(u, 0.1, 0.75), d.length()))
				_p("DestS", p + Y * 0.1, ry(i + u), 0.75 * nace(u, 0.15, 0.6))
				_q("OndaS", p + Y * 0.03, ry(j), Vector3(1, 0.6, 1) * 0.85 * rapido(u))
	_velas(ts + 0.25, c_, int(D), R_ * 0.97, D_ - 0.25, 1.0)
	_polvo(ts + 0.2, ts + D_, 26, 2, 0.1, "BrilloS", c_, R_ * 0.92, 0.05, 2.0)
	_polvo(ts + 0.2, ts + D_, 12, 3, 0.09, "CuboN", c_, R_ * 0.9, 0.05, 1.6)


func _pulga(p: Vector3, g: float, a_: float, e: float) -> void:
	_p("Pulga", p, ry(g) * rx(-a_), e)


## Le tira un puñado de pulgas: le saltan encima, le corren por el cuerpo y no lo dejan en paz.
func _maldicion_de_pulgas() -> void:
	var ts: float = sale
	var w: float = t - ts
	var p: Vector3 = _el()
	var h: float = alto
	var D_: float = float(mec.get("estado", {}).get("s", 6.0))
	var n: int = 10
	_son("salta", "lab_pulgas", a, 0.0)
	var r: float = clampf(0.22 + 0.17 * h, 0.34, 1.3)
	var i: int
	var k: float
	var q
	var g: float
	for i__ in n:
		i = i__
		q = _az(18, i)
		var T: float = q.randf_range(0.22, 0.34)
		var t0: float = 0.012 * i
		var u: float = (w - t0) / T
		g = TAU * q.randf()
		var y0: float = h * q.randf_range(0.3, 0.95)
		var meta: Vector3 = p + dir_(g) * r + Y * y0
		var e: float = q.randf_range(0.17, 0.24)
		var x: Vector3
		var d: Vector3
		if u > 0.0 and u < 1.0:
			x = a.lerp(meta, u) + Y * (0.7 + 0.5 * q.randf()) * 4.0 * u * (1.0 - u)
			d = meta - a
			_pulga(x, atan2(d.x, d.z), 0.9 * (1.0 - 2.0 * u), e * suave(u / 0.15))
			_p("BrilloA", x - uno(d) * 0.18, ry(i), 0.09)
		elif u >= 1.0 and w < D_:
			var T2: float = q.randf_range(0.45, 0.8)
			var j: float = floor((w - t0 - T) / T2)
			var v: float = fposmod((w - t0 - T) / T2, 1.0)
			var g1: float = g + 2.4 * j
			var g2: float = g + 2.4 * (j + 1.0)
			var h1: float = h * (0.22 + 0.8 * fposmod(0.37 * j + q.randf() * 0.0 + 0.618 * i, 1.0))
			var h2: float = h * (0.22 + 0.8 * fposmod(0.37 * (j + 1.0) + 0.618 * i, 1.0))
			var a_: Vector3 = p + dir_(g1) * r * (1.12 - 0.5 * (h1 / h) * (h1 / h)) + Y * h1
			var b_: Vector3 = p + dir_(g2) * r * (1.12 - 0.5 * (h2 / h) * (h2 / h)) + Y * h2
			k = clampf((v - 0.45) / 0.55, 0.0, 1.0)
			var o: Vector3 = dir_(g1).lerp(dir_(g2), k)
			x = a_.lerp(b_, k) + (o * 0.55 * r + Y * 0.45) * 4.0 * k * (1.0 - k)
			d = b_ - a_ if k > 0.0 else plano(a_ - p)
			var ti: float = 0.05 * sin(60.0 * t) * (1.0 if v > 0.25 and v < 0.45 else 0.0)
			_pulga(x + Y * ti, atan2(d.x, d.z), 0.8 * (1.0 - 2.0 * k) * (1.0 if k > 0.0 else 0.0), e * (1.0 - suave((w - D_ + 0.3) / 0.3)))
			if v < 0.16 and w > 0.5:
				_p("BrilloA", a_ + dir_(g1) * 0.08, ry(i + 9.0 * v), 0.16 * nace(v / 0.16, 0.3, 0.5))
	k = entre(w, 0.25, D_ - 0.3, 0.2, 0.3)
	if k > 0.01:
		_q("Sello2", p + Y * 0.012, ry(1.4 * t), Vector3(1, 1, 1) * (r + 0.45) * k)
		for i__ in _n(12):
			i = i__
			q = _az(19, i)
			g = TAU * q.randf() + (3.0 + 3.0 * q.randf()) * t * (1.0 if i % 2 == 0 else -1.0)
			_p("CuboA", p + dir_(g) * (r + 0.18 + 0.12 * sin(7.0 * t + i)) + Y * h * (0.2 + 0.8 * q.randf() + 0.08 * sin(11.0 * t + 2.0 * i)), ry(g), 0.038 * k)
	_estallido(ts + 0.24, p + Y * h * 0.6, 0.85, 0, "A", 8, false)
	_alumbra(p + Y * h * 0.6, "A", 1.6 * exp(-2.0 * maxf(0.0, w - 0.24)) * suave(w / 0.2))


## Se le encienden los ojos y delante se le arma un anillo de runas.
func _carga_mirada_de_piedra() -> void:
	var x: Vector3 = _cara()
	var k: float = suave((t - 0.2) / 0.6)
	_son("mira", "lab_mirada_carga", x, -3.0)
	for l in 2:
		var o: Vector3 = x + X * (0.13 if l == 0 else -0.13)
		_p("BrilloA", o + Z * 0.06, rz(1.5 * t), (0.2 + 0.05 * sin(30.0 * t)) * k)
		_p("BordeA", o, I, 0.13 * k)
	for i in 4:
		var g: float = TAU * i / 4.0 + 1.9 * t
		_p("Runa%d" % i, x + Vector3(cos(g) * 0.72, sin(g) * 0.62, 0.42), rz(0.12 * sin(3.0 * t + i)), 0.27 * crece(t - 0.25 - 0.1 * i, 0.2))
	_p("AroA", x + Z * 0.44, rz(-1.5 * t), 0.72 * k)
	_alumbra(x + Z * 0.3, "A", 1.6 * k)


## De los ojos le salen dos rayos verdes que se juntan en el otro y lo dejan hecho estatua.
func _mirada_de_piedra() -> void:
	var ts: float = sale
	var tp: float = ts + vuela
	var w: float = t - ts
	var x: Vector3 = _cara()
	var b_: Vector3 = _el() + Y * alto * 0.62
	_son("rayo", "lab_mirada", x, 0.0)
	var e: float = suave(w / 0.05) * (1.0 - suave((w - 0.42) / 0.18))
	var i: int
	var g
	var u: float
	if e > 0.01:
		var L: float
		var M: Basis
		var d: Vector3
		for l in 2:
			var o: Vector3 = x + X * (0.13 if l == 0 else -0.13)
			d = b_ - o
			L = d.length() * rapido(w / 0.16)
			M = lleva(Z, d)
			_q("BarraA", o, M, Vector3(0.036 * e, 0.036 * e, L))
			_q("FulgorA", o, M, Vector3(0.13 * e, 0.13 * e, L))
			_p("BrilloA", o, rz(9.0 * t), 0.36 * e)
		d = b_ - x
		L = d.length() * rapido(w / 0.16)
		M = lleva(Z, d)
		_q("FulgorP", x, M, Vector3(0.24 * e, 0.24 * e, L))
		for j in 6:
			u = fposmod(j / 6.0 + 1.9 * w, 1.0)
			_p("AroP", x + uno(d) * L * u, M * rz(4.0 * t + j), (0.2 + 0.42 * u) * e * nace(u, 0.15, 0.12))
		for i__ in _n(10):
			i = i__
			var q = _az(20, i)
			u = fposmod(q.randf() + 2.3 * w, 1.0)
			g = TAU * q.randf() + 5.0 * u
			_p("Roca%d" % (i % 2), x + uno(d) * L * u + M * Vector3(cos(g), sin(g), 0) * (0.16 + 0.22 * u), ry(9.0 * u + i) * rx(5.0 * u), 0.085 * e * nace(u, 0.2, 0.2))
		_alumbra(x.lerp(b_, 0.6), "A", 3.0 * e)
	i = 0
	for g__ in golpes:
		g = g__
		if i == 0:
			_son("piedra", "lab_piedra", g[1] + Y, 0.0)
			_petrifica(g[0], _el(), g[2], float(mec.get("estado", {}).get("s", 2.0)), 0)
			u = (t - g[0]) / 0.5
			if u > 0.0 and u < 1.0:
				_q("GrietaA", _el() + Y * 0.01, ry(0.7), Vector3(1, 1, 1) * (0.5 + 0.9 * rapido(u * 2.0)) * suave((1.0 - u) / 0.4))
		i += 1
	_estallido(tp, b_, 1.0, 9, "A", 8, false)


func _carga_mal_de_ojo() -> void:
	var x: Vector3 = _mano() + Z * 0.16 + Y * 0.05
	var k: float = suave((t - 0.1) / 0.35)
	_son("junta", "lab_junta", x, -4.0, 1.25)
	_ojo(x, ry(0.0), 0.17 * k, 0.25 + 0.5 * suave((t - 0.28) / 0.15) * (1.0 - 0.9 * nace((t - 0.46) / 0.12, 0.4, 0.4)))
	_alumbra(x, "S", 1.2 * k)


## El ojo malo. ab: cuánto se abre, de 0 a 1.
func _ojo(x: Vector3, M: Basis, e: float, ab: float) -> void:
	_p("Ojo", x, M, e * 0.96)
	_p("ParpadoA", x, M * rx(-1.05 * ab), e)
	_p("ParpadoB", x, M * rx(0.62 * ab), e)


## Arriba del otro se abre un ojo enorme, lo mira feo, pestañea una vez y se cierra. Le queda una runa encima.
func _mal_de_ojo() -> void:
	var ts: float = sale
	var w: float = t - ts
	var p: Vector3 = _el()
	var h: float = alto
	var y: float = h + 1.35
	var g: float = _cam(p)
	var D_: float = float(mec.get("estado", {}).get("s", 4.0))
	_son("abre", "lab_ojo", p + Y * y, 0.0)
	var k: float = crece(w + 0.06, 0.16) * (1.0 - suave((w - 1.55) / 0.22))
	if k > 0.01:
		var pe: float = nace((w - 0.72) / 0.2, 0.4, 0.45)
		var ab: float = suave((w - 0.02) / 0.12) * (1.0 - pe) * (1.0 - suave((w - 1.38) / 0.16))
		var M: Basis = ry(g + 0.3 * sin(2.6 * w)) * rx(0.34)
		var x: Vector3 = p + Y * (y + 0.07 * sin(4.0 * w))
		_ojo(x, M, 0.7 * k, ab)
		for j in 3:
			var q: float = fposmod(0.9 * w + j / 3.0, 1.0)
			_p("AroS", x, M * rz(2.0 * w), (0.85 + 0.55 * q) * nace(q, 0.2, 0.5) * k)
		_q("HazS", p, I, Vector3(0.7 * ab, y * 1.25, 0.7 * ab) * k)
		_q("Sello", p + Y * 0.012, ry(-1.8 * t), Vector3(1, 1, 1) * 1.1 * k)
		for i in 4:
			var a_: float = TAU * i / 4.0 - 2.2 * t
			_p("Runa%d" % ((i + 2) % 4), p + dir_(a_) * 1.02 + Y * h * 0.55, ry(PI * 0.5 - a_), 0.36 * crece(w - 0.05 * i, 0.2) * k)
		_alumbra(x - Y * 0.8, "S", 3.2 * k * ab)
	_estallido(ts, p + Y * h * 0.6, 1.1, 1, "S", 9, false)
	_estallido(ts + 1.6, p + Y * y, 0.9, 2, "S", 8, false)
	var e: float = crece(w - 1.62, 0.25) * (1.0 - suave((w - D_ + 0.3) / 0.3))
	_p("Runa2", p + Y * (h + 0.42 + 0.04 * sin(3.0 * t)), ry(g + 0.5 * sin(1.6 * t)), 0.42 * e)


## El frasco: lo agita, hierve y se le escapan burbujas.
func _carga_plaga() -> void:
	var x: Vector3 = _mano() + Y * 0.12
	var k: float = crece(t - 0.12, 0.25)
	_son("hierve", "lab_burbujas", x, -3.0)
	_p("Frasco", x, rz(0.35 * sin(19.0 * t) * suave((t - 0.4) / 0.2)) * rx(0.2 * sin(13.0 * t)), 0.34 * k)
	for i in _n(8):
		var q = _az(21, i)
		var u: float = fposmod(1.2 * t + q.randf(), 1.0)
		_p("Burbuja", x + Y * (0.24 + 0.75 * u) + dir_(TAU * q.randf()) * (0.04 + 0.16 * u) + X * 0.05 * sin(9.0 * u + i), I, 0.075 * q.randf_range(0.6, 1.4) * nace(u, 0.2, 0.12) * k)
	_alumbra(x, "A", 1.5 * k)


## El frasco vuela, se rompe y suelta una nube verde llena de burbujas. De la nube asoman calaveras.
func _plaga() -> void:
	var ts: float = sale
	var w: float = t - ts
	var c_: Vector3 = c
	var R_: float = R
	var D_: float = D
	var tv: float = 0.2
	var u: float = w / tv
	var x: Vector3
	var i: int
	var v: float
	if u < 1.0:
		x = a.lerp(c_ + Y * 0.2, u) + Y * 1.5 * 4.0 * u * (1.0 - u) * 0.6
		_p("Frasco", x, rx(16.0 * w) * rz(5.0 * w), 0.4)
		for i__ in 5:
			i = i__
			v = u - 0.09 * (i + 1)
			if v > 0.0:
				_p("Burbuja", a.lerp(c_ + Y * 0.2, v) + Y * 3.6 * v * (1.0 - v), I, 0.1 * (1.0 - 0.15 * i))
		_alumbra(x, "A", 1.8)
		return
	w = w - tv
	_son("rompe", "lab_frasco", c_, 0.0)
	_son("nube", "lab_plaga", c_ + Y * 0.5, 0.0)
	_estallido(ts + tv, c_ + Y * 0.25, 1.7, 0, "A", 14, true, 2.0, 5.0)
	_volados(ts + tv, c_ + Y * 0.2, 12, 1, "Trozo", 0.2, 1.0, 3.0, 1.6, 4.2, 0.8)
	var fin_: float = suave((w - D_ + tv) / 0.55)
	var k: float = crece(w, 0.45) * (1.0 - fin_)
	if k > 0.01:
		_q("Sello2", c_ + Y * 0.012, ry(0.4 * t), Vector3(R_ * k, 1, R_ * k) * 1.16)
		_q("HazA", c_, I, Vector3(R_ * 0.98 * k, 1.5 + 0.2 * sin(4.0 * t), R_ * 0.98 * k))
		_q("OndaA", c_ + Y * 0.02, ry(-0.3 * t), Vector3(R_ * k, 0.8, R_ * k))
		var r: float
		var g: float
		var q
		var e: float
		for i__ in 13:
			i = i__
			q = _az(22, i)
			g = TAU * 0.618 * i + (0.35 if i % 2 == 0 else -0.28) * t
			r = R_ * 0.8 * sqrt((i + 0.3) / 13.0)
			e = R_ * q.randf_range(0.27, 0.4) * (1.0 + 0.1 * sin(2.3 * t + 1.9 * i)) * crece(w - 0.03 * i, 0.4) * (1.0 - fin_)
			var y: float = 0.04 + 0.1 * q.randf() + 0.05 * sin(1.7 * t + i)
			_q("Nube%d" % (i % 2), c_ + dir_(g) * r + Y * y, ry(g + 0.4 * t), Vector3(1, 1.15, 1) * e)
			if i % 2 == 0:
				_q("Nube%d" % ((i + 1) % 2), c_ + dir_(g + 0.5) * r * 0.72 + Y * (y + 0.42 * e + 0.1 * sin(1.3 * t + 2.0 * i)), ry(-g - 0.5 * t), Vector3(1, 1.2, 1) * e * 0.66)
		for i__ in _n(20):
			i = i__
			q = _az(23, i)
			var T: float = q.randf_range(0.9, 1.6)
			v = fposmod(w / T + q.randf(), 1.0)
			g = TAU * q.randf()
			r = R_ * 0.86 * sqrt(q.randf())
			e = q.randf_range(0.07, 0.19)
			x = c_ + dir_(g) * r + Y * (0.3 + 1.25 * v) + X * 0.09 * sin(8.0 * v + i)
			_p("Burbuja", x, I, e * suave(v / 0.25) * (1.0 if v < 0.9 else 0.0) * k)
			if v >= 0.9:
				_p("BrilloA", x, ry(9.0 * v), 1.1 * e * nace((v - 0.9) / 0.1, 0.3, 0.6) * k)
		for i__ in 3:
			i = i__
			v = fposmod(w / 1.9 + i / 3.0, 1.0)
			g = TAU * (i / 3.0 + 0.21 * floor(w / 1.9 + i / 3.0)) + 0.4
			x = c_ + dir_(g) * R_ * 0.45 + Y * (0.35 + 1.55 * v)
			_p("Calavera", x, ry(_cam(x) + 0.5 * sin(3.0 * v)) * rx(-0.25), 0.88 * nace(v, 0.3, 0.4) * k)
		_alumbra(c_ + Y * 0.9, "A", 2.4 * k)
	_velas(ts + tv, c_, int(D_), R_ * 0.99, D_ - tv, 0.85)


## Las runas le dan la vuelta y arriba se va armando la calavera del primer perro.
func _carga_maldicion_ancestral() -> void:
	var k: float = suave((t - 0.2) / 0.6)
	_son("reza", "lab_ancestral_carga", Y, -1.0)
	for i in 6:
		var g: float = TAU * i / 6.0 + 1.5 * t
		_p("Runa%d" % (i % 4), dir_(g) * 1.18 + Y * (0.95 + 0.14 * sin(3.0 * t + i)), ry(PI * 0.5 - g), 0.44 * crece(t - 0.2 - 0.12 * i, 0.25))
	var e: float = suave((t - 0.55) / 0.7)
	var x: Vector3 = Vector3(0, 3.0 + 0.06 * sin(4.0 * t), 0.1)
	_p("Calavera", x, ry(_cam(x)) * rx(0.05), 0.86 * e)
	_q("EspiralA", O, ry(-4.0 * t), Vector3(0.95 * k, 2.6 * e + 0.1, 0.95 * k))
	_q("HazS", O, I, Vector3(1.25 * k, 1.3, 1.25 * k))
	_polvo(0.3, 9.0, 14, 1, 0.1, "BrilloA", O, 1.1, 0.1, 2.6)
	_alumbra(Vector3(0, 2.6, 0.5), "A", 2.2 * e)


## Un círculo de runas. Del medio sale la calavera gigante del primer perro, abre la boca y maldice a todos: a cada uno le queda una calaverita verde encima.
func _maldicion_ancestral() -> void:
	var ts: float = sale
	var tp: float = ts + vuela
	var w: float = t - ts
	var c_: Vector3 = c
	var R_: float = R
	_son("sale", "lab_ancestral", c_ + Y, 1.0)
	var fin_: float = suave((w - 2.1) / 0.45)
	var k: float = crece(w, 0.3) * (1.0 - fin_)
	var g: float
	var i: int
	if k > 0.01:
		_q("Sombra", c_ + Y * 0.008, ry(-0.2 * t), Vector3(R_ * 0.92 * k, 1, R_ * 0.92 * k))
		_q("Sello", c_ + Y * 0.02, ry(0.9 * t), Vector3(R_ * k, 1, R_ * k))
		_q("Sello2", c_ + Y * 0.03, ry(-1.4 * t), Vector3(R_ * k, 1, R_ * k))
		_q("HazS", c_, I, Vector3(R_ * 0.985 * k, 1.5, R_ * 0.985 * k))
		for i__ in 8:
			i = i__
			g = TAU * i / 8.0 + 1.1 * t
			_p("Runa%d" % (i % 4), c_ + dir_(g) * R_ * 0.84 + Y * (0.62 + 0.12 * sin(3.0 * t + i)), ry(PI * 0.5 - g), 0.62 * crece(w - 0.03 * i, 0.2) * (1.0 - fin_))
	g = _cam(c_)
	var su: float = rapido((w - 0.05) / 0.42)
	var gr: float = suave((t - tp + 0.05) / 0.1) * (1.0 - suave((t - tp - 0.7) / 0.3))
	var e: float = 2.35 * suave((w - 0.02) / 0.1) * (1.0 - fin_)
	var x: Vector3 = c_ + Y * (-0.7 + 2.5 * su + 0.08 * sin(3.0 * t) + 0.9 * fin_)
	_p("Calavera", x, ry(g + 0.05 * sin(31.0 * t) * gr) * rx(-0.12 - 0.34 * gr), e)
	var u: float = (t - tp) / 0.4
	if u > 0.0 and u < 1.0:
		_p("BordeA", x, I, R_ * (0.4 + 0.8 * rapido(u)) * suave((1.0 - u) / 0.5))
	_q("EspiralA", c_, ry(-5.0 * t), Vector3(1.1 * k, 2.4 * su + 0.05, 1.1 * k))
	var a_: float
	for i__ in 8:
		i = i__
		a_ = TAU * i / 8.0 + 0.7 * t
		_p(("FuegoS" if i % 2 == 0 else "Fuego"), c_ + dir_(a_) * 0.85 * k, lleva(Y, Y + dir_(a_) * 0.35) * ry(a_), (0.95 + 0.12 * sin(12.0 * t + i)) * k)
	for j in 4:
		u = (t - tp - 0.13 * j) / 0.62
		if u > 0.0 and u < 1.0:
			_q(("OndaA" if j % 2 == 0 else "OndaS"), c_ + Y * (0.03 + 0.01 * j), ry(j), Vector3(1, 1.4 * (1.0 - u) + 0.3, 1) * R_ * rapido(u))
			_p("AroA", x + sd(g) * (0.9 + 1.8 * u), ry(g) * rx(-0.2) * rz(2.0 * u), (0.35 + 1.1 * u) * suave((1.0 - u) / 0.4))
	_estallido(tp, c_ + Y * 0.2, 2.2, 1, "A", 14, false, 2.0, 5.0)
	_alumbra(c_ + Y * 1.8, "A", 5.0 * k * (0.5 + 0.5 * gr))
	i = 0
	for q in golpes:
		var v = t - q[0]
		var p = q[1]
		if v > 0.0:
			a_ = _cam(p)
			var y = q[2] + 0.6
			e = crece(v - 0.1, 0.3) * (1.0 - suave((v - 3.0) / 0.4))
			_p("Calavera", p + Y * (y - 0.9 * (1.0 - rapido((v - 0.1) / 0.4)) + 0.05 * sin(3.5 * t + i)), ry(a_ + 0.6 * sin(1.7 * t + i)), 0.58 * e)
			_corona(q[0], p, 0.55, 7, 20 + i, 0.6, 1.1)
			_q("EspiralS", p, ry(-6.0 * t), Vector3(0.55, q[2] * 1.1, 0.55) * entre(v, 0.0, 0.8, 0.12, 0.3))
		i += 1


## El hueso salta de uno en otro. Detrás corre un perro fantasma que lo quiere de vuelta, y al final lo agarra.
func _hueso_fantasma() -> void:
	var ts: float = sale
	var P: Array = [a]
	var T: Array = [ts]
	for g in puntos:
		P.append(g[1])
		T.append(maxf(g[0], T[T.size() - 1] + 0.05))
	var n: int = P.size()
	if n == 1:
		P.append(Vector3(0, 1.0, 4.0))
		T.append(ts + 0.25)
		n = 2
	_son("tira", "lab_hueso", a, 0.0)
	var ul = T[n - 1]
	var x = P[n - 1]
	var i: int
	var u: float
	for i__ in range(1, n):
		i = i__
		if t < T[i]:
			u = clampf((t - T[i - 1]) / float(T[i] - T[i - 1]), 0.0, 1.0)
			x = P[i - 1].lerp(P[i], u) + Y * (0.3 if i == 1 else 0.7) * 4.0 * u * (1.0 - u)
			break
	var w = t - ul
	if w > 0.0:
		x = P[n - 1] + Y * (0.3 + 2.4 * w - 3.2 * w * w)
	if w < 0.42:
		_p("HuesoE", x, ry(_cam(x)) * rz(19.0 * t), 0.74 * suave((0.42 - w) / 0.08))
		_alumbra(x, "E", 2.0)
	var r: float
	var y
	for i__ in _n(10):
		i = i__
		r = t - 0.014 * (i + 1)
		if r > ts and w < 0.4:
			y = P[n - 1]
			for j in range(1, n):
				if r < T[j]:
					u = clampf((r - T[j - 1]) / float(T[j] - T[j - 1]), 0.0, 1.0)
					y = P[j - 1].lerp(P[j], u) + Y * (0.3 if j == 1 else 0.7) * 4.0 * u * (1.0 - u)
					break
			if r < ul:
				_p(("BrilloE" if i % 2 == 0 else "BrilloA"), y + Vector3(0.05 * sin(9.0 * i), 0.05 * cos(7.0 * i), 0), ry(i + 9.0 * t), 0.18 * (1.0 - i / 10.0))
	r = t - 0.2
	var k: float = suave((t - ts) / 0.1) * (1.0 - suave((w - 0.62) / 0.3))
	if k > 0.01:
		var a_: Vector3 = plano(a) + Vector3(0, 0, -0.2)
		var b_: Vector3 = plano(P[1])
		u = 1.0
		for i__ in range(1, n):
			i = i__
			if r < T[i]:
				a_ = plano(P[i - 1]) if i > 1 else a_
				b_ = plano(P[i])
				u = clampf((r - T[i - 1]) / float(T[i] - T[i - 1]), 0.0, 1.0)
				break
			a_ = plano(P[i - 1])
			b_ = plano(P[i])
		var sa: float = suave((w - 0.1) / 0.3)
		y = 1.05 * sin(PI * clampf((w - 0.12) / 0.62, 0.0, 1.0))
		var p: Vector3 = a_.lerp(b_, u)
		p.y = _piso(p) + y
		var d: Vector3 = b_ - a_
		_lobo(p, atan2(d.x, d.z), 0.86 * k, 3.4 * (t - ts), 1.0 - 0.7 * sa, 0.65 - 0.5 * suave((w - 0.36) / 0.08), -0.55 * sa, -0.55 * sa, false, true)
	i = 0
	for g in puntos:
		_estallido(g[0], g[1], 1.05, i, "E", 8, false)
		u = (t - g[0]) / 0.42
		if u > 0.0 and u < 1.0:
			_p("AroE", g[1], lleva(Z, Z + Y * 0.3) * rz(3.0 * u), 0.75 * rapido(u) * suave((1.0 - u) / 0.5))
			_p("Tajo", g[1] + Y * 0.05, ry(atan2(-g[1].x, -g[1].z)), 0.72 * nace(u, 0.12, 0.6))
			_son("toc%d" % i, "lab_hueso_da", g[1], 0.0, 1.0 + 0.14 * i)
		i += 1


## Golpea el suelo con el báculo: se dibuja el círculo y se levantan ocho piedras con runas. Todos los de adentro quedan hechos estatua.
func _sello_de_piedra() -> void:
	var ts: float = sale
	var w: float = t - ts
	var R_: float = R
	var T: float = float(mec.get("estado", {}).get("s", 1.5))
	_son("golpe", "lab_sello", O, 1.0)
	var fin_: float = suave((w - T) / 0.35)
	var k: float = rapido(w / 0.14) * (1.0 - fin_)
	if k > 0.01:
		_q("SelloP", Y * 0.014, ry(0.25 * w), Vector3(R_ * k, 1, R_ * k))
		_q("GrietaA", Y * 0.022, ry(0.6), Vector3(R_ * 0.98 * k, 1, R_ * 0.98 * k))
		_q("HazA", O, I, Vector3(R_ * 0.98 * k, 0.55 + 1.6 * exp(-5.0 * w), R_ * 0.98 * k))
		_alumbra(Y * 0.8, "A", 1.5 * k + 4.0 * exp(-7.0 * w))
	var i: int
	var u: float
	var g
	for i__ in 8:
		i = i__
		g = TAU * (i + 0.5) / 8.0
		var p: Vector3 = sd(g) * R_ * 0.93
		p.y = _piso(p)
		var e: float = crece(w - 0.05 - 0.018 * i, 0.15)
		var hu: float = suave((w - T - 0.02 * i) / 0.35)
		_q("Lapida%d" % (i % 4), p - Y * 1.25 * hu, ry(g + PI) * rx(-0.1 + 0.05 * sin(3.0 * i)), Vector3(1.0, 0.15 + 0.85 * e, 1.0) * 0.86 * suave(e * 4.0))
		_volados(ts + 0.05 + 0.018 * i, p + Y * 0.05, 3, 10 + i, "Roca%d" % (i % 2), 0.13, 0.3, 1.2, 1.6, 3.2, 0.55)
		u = (w - 0.02 - 0.012 * i) / 0.45
		if u > 0.0 and u < 1.0:
			for j in 3:
				var r: float = R_ * (0.28 + 0.22 * j)
				var a_ = g + 0.26 * (j % 2)
				var v: float = (w - 0.03 - 0.05 * j) / 0.4
				_q("Pico%d" % ((i + j) % 3), sd(a_) * r, lleva(Y, Y + sd(a_) * 0.45) * ry(3.0 * i), Vector3(0.62, 0.72 + 0.12 * j, 0.62) * nace(v, 0.22, 0.45))
	_estallido(ts, Y * 0.12, 2.0, 0, "P", 16, true, 2.0, 4.6)
	u = w / 0.45
	if u > 0.0 and u < 1.0:
		_q("OndaA", Y * 0.03, ry(0.4), Vector3(1, 1.2 * (1.0 - u) + 0.3, 1) * R_ * 1.1 * rapido(u))
	i = 0
	for g__ in golpes:
		g = g__
		_petrifica(g[0], g[1], g[2], T, i)
		i += 1


## Un labrador fantasma corre alrededor de él y no deja que nada lo toque. Cuando se le acaba el tiempo, se despide con un aullido.
func _espiritu_guardian() -> void:
	var ts: float = sale
	var w: float = t - ts
	var D_: float = D
	var c_: Vector3 = _yo()
	_son("llega", "lab_guardian", c_ + Y, 0.0)
	var k: float = crece(w, 0.3) * (1.0 - suave((w - D_ + 0.05) / 0.35))
	var ad: float = suave((w - D_ + 0.9) / 0.35)
	var r: float = 1.42
	var vu: float = 3.6
	var g: float = -vu * w + 0.5 * vu * maxf(0.0, w - D_ + 0.9) * ad
	if k > 0.01:
		var p: Vector3 = c_ + dir_(g) * r * (0.5 + 0.5 * suave(w / 0.35))
		p.y = _piso(p) + 0.1 + 0.03 * sin(6.0 * t)
		_lobo(p, -g + PI, 0.8 * k, 2.1 * w, 1.0 - ad, 0.1 + 0.55 * ad, -0.1 - 0.8 * ad, -0.1 * ad, false, true)
		for j in _n(9):
			var a_: float = g + 0.24 * (j + 1.6)
			_p(("BrilloE" if j % 3 != 0 else "BrilloA"), c_ + dir_(a_) * r + Y * (0.55 + 0.2 * sin(7.0 * a_ + j)), ry(3.0 * t + j), 0.17 * (1.0 - j / 9.0) * k * (1.0 - ad))
		var la: float = 1.0 + 0.03 * sin(5.0 * t)
		_p("BordeE", c_ + Y * 1.02, ry(0.3 * t), 1.28 * k * la)
		_q("SelloE", c_ + Y * 0.014, ry(0.5 * t), Vector3(1, 1, 1) * 1.62 * k)
		_q("HazE", c_, I, Vector3(1.55 * k, 0.75, 1.55 * k))
		for j in 2:
			_q("EspiralE", c_, ry((4.0 if j == 0 else -3.0) * t), Vector3(1.2 + 0.1 * j, 1.9, 1.2 + 0.1 * j) * k * (0.35 + 0.65 * exp(-1.5 * w)))
		_alumbra(p + Y * 0.6, "E", 1.8 * k)
	_estallido(ts, c_ + Y * 0.9, 1.35, 0, "E", 12, true)
	_estallido(ts + D_, c_ + Y * 1.0, 1.3, 1, "E", 14, false)


## Aúlla, y detrás se levanta la cabeza enorme del lobo que lo acompaña, que aúlla con él. Las ondas dejan a todos sin ver.
func _aullido_fantasma() -> void:
	var ts: float = sale
	var w: float = t - ts
	var R_: float = R
	_son("aulla", "lab_aullido", Y * 1.6, 2.0)
	var k: float = crece(w, 0.22) * (1.0 - suave((w - 0.95) / 0.3))
	var i: int
	if k > 0.01:
		_cabeza(Vector3(0, 2.2 + 0.4 * rapido(w / 0.3), -1.05), rx(-0.62 + 0.04 * sin(37.0 * w)), 3.7 * k, 0.62 + 0.05 * sin(41.0 * w), false, false)
		for i__ in 2:
			i = i__
			_p("LoboT", Vector3(0, 1.75 - 0.75 * i + 0.35 * rapido(w / 0.3), -1.35 - 0.1 * i), rx(-1.25) * rz(0.05 * sin(33.0 * w)), (3.0 - 0.7 * i) * k)
		_q("HazE", Vector3(0, 0, -0.6), I, Vector3(1.15 * k, 3.2, 1.15 * k))
		_alumbra(Vector3(0, 2.4, 0.2), "E", 3.5 * k)
	var j: int
	var u: float
	for j__ in 5:
		j = j__
		u = (w - 0.02 - 0.15 * j) / 0.6
		if u > 0.0 and u < 1.0:
			var r: float = R_ * rapido(u)
			_q("OndaE", Y * (0.02 + 0.006 * j), ry(j), Vector3(1, 1.8 * (1.0 - u) + 0.4, 1) * r)
			_p("AroE", Vector3(0, 2.75 + 2.1 * u, 0.3 + 1.25 * u), rx(-0.95) * rz(2.0 * u + j), (0.25 + 1.35 * u) * suave((1.0 - u) / 0.4))
			if j % 2 == 0:
				_q("DomoE", O, I, Vector3(r, r * 0.62, r) * suave((1.0 - u) / 0.35))
	var g
	for i__ in _n(18):
		i = i__
		var q = _az(24, i)
		u = (w - 0.4 * q.randf()) / q.randf_range(0.5, 0.9)
		g = TAU * q.randf()
		if u > 0.0 and u < 1.0:
			_p("BrilloE", dir_(g + 0.4 * u) * R_ * rapido(u) * q.randf_range(0.5, 1.0) + Y * (0.4 + 1.5 * q.randf()), ry(5.0 * u + i), 0.2 * nace(u, 0.2, 0.6))
	i = 0
	for g__ in golpes:
		g = g__
		var v: float = (t - g[0]) / 1.5
		if v > 0.0 and v < 1.0:
			for j__ in 4:
				j = j__
				var a_: float = TAU * (j / 4.0 + 0.9 * v * 1.5) + i
				_p(("Media" if j % 2 == 0 else "MediaA"), g[1] + Vector3(cos(a_) * 0.38, g[2] + 0.24 + 0.05 * sin(9.0 * v + j), sin(a_) * 0.38), ry(-a_), 0.12 * nace(v, 0.1, 0.2))
		_estallido(g[0], g[1] + Y * g[2] * 0.6, 0.9, 5 + i, "E", 5, false)
		i += 1


## Se abre un remolino verde detrás de él y se asoman las orejas.
func _carga_manada_espectral() -> void:
	var p: Vector3 = Vector3(0, 0, -1.5)
	var k: float = suave((t - 0.2) / 0.8)
	_son("abre", "lab_manada_carga", p, -1.0)
	_q("Hoyo", p + Y * 0.004, ry(-0.6 * t), Vector3(1.45 * k, 1, 1.45 * k))
	_q("SelloE", p + Y * 0.03, ry(0.8 * t), Vector3(1.55 * k, 1, 1.55 * k))
	_q("EspiralA", p, ry(-6.0 * t), Vector3(1.1 * k, 1.9 * k + 0.05, 1.1 * k))
	_q("EspiralE", p, ry(5.0 * t), Vector3(1.4 * k, 1.2 * k + 0.05, 1.4 * k))
	_q("HazE", p, I, Vector3(1.42 * k, 1.4, 1.42 * k))
	var so: float = suave((t - 0.85) / 0.5)
	for i in 4:
		var g: float = TAU * (i + 0.5) / 4.0
		_cabeza(p + dir_(g) * 0.62 + Y * (-0.42 + 0.72 * so + 0.04 * sin(6.0 * t + 2.0 * i)), ry(0.35 * cos(g)) * rx(0.12 * sin(3.0 * t + i)), 0.92 * so, 0.06, false, false)
	_polvo(0.3, 9.0, 16, 1, 0.12, "BrilloE", p, 1.3, 0.1, 2.0)
	_alumbra(p + Y * 0.8, "E", 2.0 * k)


## Salen cuatro lobos del remolino, aúllan y se van encima de los enemigos. Cada lobo es [dónde, hacia dónde mira, cuánto corre, cuándo mordió, lo que lleva andado].
func _manada_espectral() -> void:
	var ts: float = sale
	var w: float = t - ts
	var p: Vector3 = Vector3(0, 0, -1.5)
	_son("sale", "lab_manada", p + Y, 2.0)
	var k: float = 1.0 - suave((w - 0.55) / 0.6)
	if k > 0.01:
		_q("Hoyo", p + Y * 0.004, ry(-0.6 * t), Vector3(1.45 * k, 1, 1.45 * k))
		_q("SelloE", p + Y * 0.03, ry(0.8 * t), Vector3(1.55 * k, 1, 1.55 * k))
		_q("EspiralA", p, ry(-6.0 * t), Vector3(1.1 * k, 1.9 * k, 1.1 * k) * suave((0.35 - w) / 0.35))
		_q("HazE", p, I, Vector3(1.42 * k, 2.2, 1.42 * k) * (0.2 + 0.8 * suave((0.6 - w) / 0.6)))
		_alumbra(p + Y * 0.8, "E", 4.0 * k)
	_estallido(ts, p + Y * 0.5, 2.2, 0, "E", 18, true, 2.5, 5.0)
	_polvo(ts, ts + 0.9, 14, 1, 0.13, "BrilloA", p, 1.3, 0.1, 2.4)
	var i: int = 0
	for l in lobos:
		var v: float = w - 0.04 * i
		var au: float = nace((v - 0.3) / 0.6, 0.25, 0.3) * (1.0 - minf(1.0, 2.0 * l[2]))
		var mo = t - l[3]
		var mu: float = nace(mo / 0.38, 0.25, 0.4)
		var e: float = 0.92 * crece(v, 0.25) * (1.0 - suave((w - D + 0.1) / 0.4))
		var y: float = 1.1 * sin(PI * clampf(v / 0.42, 0.0, 1.0)) + 0.3 * mu
		var q: Vector3 = l[0] + Y * y + sd(l[1]) * 0.3 * mu
		_lobo(q, l[1], e, l[4], maxf(l[2], 0.8 * (1.0 - suave(v / 0.42))), 0.1 + 0.7 * au + 0.75 * mu, -0.05 - 0.8 * au - 0.25 * mu, -0.28 * mu, false, false)
		if mo > 0.0 and mo < 0.3:
			_p("Tajo", l[0] + sd(l[1]) * 0.95 + Y * 0.8, ry(l[1] + PI), 0.8 * nace(mo / 0.3, 0.15, 0.6))
			_p("DestE", l[0] + sd(l[1]) * 0.95 + Y * 0.8, ry(9.0 * mo), 0.62 * nace(mo / 0.24, 0.15, 0.6))
		i += 1
	_alumbra(p + Y, "E", 0.2)


# ---------------------------------------------------------------- lo que pone recetas_labrador_brujo.gd

func _luna() -> Vector3:
	return _cubo()


func _cara() -> Vector3:
	return Vector3(0, 1.6, 0.4)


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
