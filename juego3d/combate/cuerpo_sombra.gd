extends "res://juego3d/combate/cuerpo_hielo.gd"
## Cuerpo vivo de los monstruos de la Sombra (c_sombra, dic 2026). Usa todo lo de cuerpo_hielo.gd (capas por pieza,
## respirar, mirar, acciones de espera, pasos, fases del ataque, tiro a distancia) y agrega sus 8 tipos:
##   nube          Lunito            flota, bracitos que reman, gorro que se bambolea; muere dormido y desinflado
##   diablillo     Sombrajo          galopa en cuatro patas, cola y alas nerviosas; muere retorciéndose (revienta en brasas)
##   heraldo       Heraldo Cabrío    se desliza rezando, cadenas y corona; muere hundiéndose en su sello
##   segador       Doliente          flota, mano que se estira, guadaña; muere: la túnica se infla y queda vacía
##   acechador     Acechador         zancadas, cabeza que cruje, boca del pecho; muere cayendo de espaldas
##   ojo           Ojo del Abismo    tentáculos que ondulan solos, ojo que mira; muere: se cierra y se desploma
##   golem_abismo  Gólem Abismal     rocas que flotan sueltas; muere: se le caen las rocas una por una
##   engendro      Engendro del Velo gatea en cuatro brazos, brazos de la espalda; muere: se hunde bajo el velo
## Las muertes usan _tm (segundos desde que murió; el cuerpo desaparece a los 2,5 s, monstruo3d.TIEMPO_KO).

const ACCIONES_SOMBRA := {
	"nube": {"bostezo": 2.4, "dormir": 3.6, "girar": 1.6, "saludo": 2.0},
	"diablillo": {"chillido": 1.6, "rascar": 1.8, "olfatear": 1.6, "acecho": 2.2},
	"heraldo": {"rezo": 3.4, "reverencia": 2.6, "ladeo": 2.4, "cadenas": 1.6},
	"segador": {"susurro": 3.0, "guadana": 3.0, "acecho": 2.6, "temblor": 1.4},
	"acechador": {"abrir": 2.6, "crujir": 2.0, "afilar": 2.4, "mirar": 3.0},
	"ojo": {"mirar": 3.0, "estirar": 2.6, "cerrar": 2.2, "latido": 1.8},
	"golem_abismo": {"rugido": 2.4, "desarmarse": 3.0, "golpe_suelo": 2.2, "mirar": 2.6},
	"engendro": {"manoteo": 2.6, "grito": 2.2, "olfateo": 2.4, "arrastre": 2.8},
}
const CARGA_TIRO_SOMBRA := {"sello": 0.62, "pena": 0.6, "garras": 0.6, "rayo_sangre": 0.69, "vacio": 0.62, "manos": 0.6}
const PIEZAS_TODAS := ["cuerpo", "torso", "nucleo"]

var _dir_tent := {}                # tentáculos del ojo: nombre -> dirección horizontal hacia la punta
var _tm := 0.0                     # segundos desde que murió


func preparar(monstruo: Node3D, t: String, modelo: Node3D) -> bool:
	var ok: bool = super.preparar(monstruo, t, modelo)
	for nombre in _p.keys():
		var s: String = str(nombre)
		if s.begins_with("tent") and _p[s] is MeshInstance3D:
			var c := (_p[s] as MeshInstance3D).get_aabb().get_center()
			var d := Vector3(c.x, 0.0, c.z)
			_dir_tent[s] = d.normalized() if d.length_squared() > 0.0001 else Vector3.RIGHT
	return ok


func _largo_paso() -> float:
	match tipo:
		"diablillo":
			return maxf(0.3, alto * 0.55)
		"acechador", "golem_abismo":
			return maxf(0.4, alto * 0.3)
		"engendro":
			return maxf(0.5, alto * 0.28)
	return maxf(0.35, alto * 0.45)


func _lista_acciones() -> Dictionary:
	if ACCIONES_SOMBRA.has(tipo):
		return ACCIONES_SOMBRA[tipo]
	return super._lista_acciones()


func _carga_tiro(que: String) -> float:
	if CARGA_TIRO_SOMBRA.has(que):
		return float(CARGA_TIRO_SOMBRA[que])
	return super._carga_tiro(que)


func _cuerpo_tipo() -> void:
	if str(m.get("_estado")) == "ko":
		_tm += _dt
	else:
		_tm = 0.0
	match tipo:
		"nube":
			_nube()
		"diablillo":
			_diablillo()
		"heraldo":
			_heraldo()
		"segador":
			_segador()
		"acechador":
			_acechador()
		"ojo":
			_ojo()
		"golem_abismo":
			_golem_abismo()
		"engendro":
			_engendro()
		_:
			super._cuerpo_tipo()


## Avance de la muerte entre dos momentos (0..1).
func _km(desde: float, hasta: float) -> float:
	return smoothstep(desde, hasta, _tm)


## Gira una pieza que sale hacia un lado (tentáculo, brazo abierto): alza = hacia arriba, barre = alrededor de Y.
func _rama(n: String, d: Vector3, alza: float, barre: float) -> void:
	if not _p.has(n):
		return
	var eje := d.cross(Vector3.UP).normalized()
	var b := Basis(eje, alza) * Basis(Vector3.UP, barre)
	_rot[n] = (_rot.get(n, Vector3.ZERO) as Vector3) + b.get_euler()


# ------------------------------------------------------------------ Lunito: nubecita dormilona

func _nube() -> void:
	var r := _resp(1.8)
	var w := _w_andar
	_o("cuerpo", Vector3(0, alto * (0.05 + sin(_t * (2.0 + w * 2.0)) * 0.05), 0))
	_s("cuerpo", Vector3(1.0 + r * 0.04, 1.0 + r * 0.05, 1.0 + r * 0.04))
	_r("cuerpo", Vector3(0.15 * w, 0, sin(_t * 1.1) * 0.05))
	_r("gorro", Vector3(-0.25 * w + sin(_t * 1.7) * 0.06, 0, -sin(_t * 1.1) * 0.12 + sin(_t * 2.3) * 0.05))
	_r("brazo_i", Vector3(sin(_t * 6.0) * 0.4 * w, 0, sin(_t * 2.2) * 0.12))
	_r("brazo_d", Vector3(-sin(_t * 6.0) * 0.4 * w, 0, -sin(_t * 2.2 + 1.0) * 0.12))
	_r("cuerpo", Vector3(0, _mira.x * 0.4, 0))
	_s("ojos", Vector3(1, 0.12 if _cerrado > 0.0 else 1.0, 1))
	var e := _env("bostezo")
	_s("cuerpo", Vector3(1.0 - e * 0.08, 1.0 + e * 0.15, 1.0 - e * 0.08))
	_s("ojos", Vector3(1, 1.0 - e * 0.85, 1))
	_r("brazo_i", Vector3(0, 0, -0.8 * e))
	_r("brazo_d", Vector3(0, 0, 0.8 * e))
	e = _env("dormir")                                  # se queda dormido flotando: cabecea
	_s("ojos", Vector3(1, 1.0 - e * 0.9, 1))
	_r("cuerpo", Vector3(0.12 * e * (0.5 + 0.5 * sin(_t * 1.3)), 0, 0.22 * e))
	_r("gorro", Vector3(0, 0, 0.45 * e))
	e = _env("girar")
	_r("cuerpo", Vector3(0, smoothstep(0.1, 0.9, _u()) * TAU * (1.0 if e > 0.0 else 0.0), 0))
	e = _env("saludo")
	_r("brazo_d", Vector3(-0.3 * e, 0, 1.3 * e + sin(_t * 14.0) * 0.3 * e))
	# cabezazo
	var c := _w_carga
	var g := _w_golpe
	_r("cuerpo", Vector3(-0.35 * c + 0.45 * g, 0, 0))
	_o("cuerpo", Vector3(0, 0, -alto * 0.08 * c + alto * 0.35 * g))
	_r("gorro", Vector3(-0.4 * g, 0, 0))
	# muere: se duerme, se desinfla y se le cae el gorro
	var k := _km(0.0, 1.6)
	_s("ojos", Vector3(1, 1.0 - _km(0.0, 0.3) * 0.9, 1))
	_s("cuerpo", Vector3(1.0 + k * 0.3, 1.0 - k * 0.7, 1.0 + k * 0.3))
	_o("cuerpo", Vector3(0, -alto * 0.05 * k, 0))
	_o("gorro", Vector3(alto * 0.3 * _km(0.3, 1.2), -alto * 0.25 * _km(0.3, 1.2), 0))
	_r("gorro", Vector3(0, 0, 1.3 * _km(0.3, 1.2)))


# ------------------------------------------------------------------ Sombrajo: diablillo en cuatro patas

func _diablillo() -> void:
	var r := _resp(3.4)
	var w := _w_andar
	var f := _fase
	_s("torso", Vector3(1.0 + r * 0.03, 1.0 + r * 0.04, 1.0))
	_r("cola", Vector3(0.25 + sin(_t * 3.0) * 0.15 + 0.3 * w, sin(_t * 2.4) * 0.35, 0))
	_r("ala_i", Vector3(0, 0, sin(_t * 7.0) * 0.06 - sin(f * 2.0) * 0.5 * w))
	_r("ala_d", Vector3(0, 0, -sin(_t * 7.0) * 0.06 + sin(f * 2.0) * 0.5 * w))
	# la cabeza mira a tirones (nervioso)
	var tiron := floorf(_t * 2.5)
	_r("cabeza", Vector3(-_mira.y * 0.6, _mira.x * 0.9 + sin(tiron * 7.3) * 0.15, 0))
	# galope: manos y patas
	_r("brazo_i", Vector3(-sin(f) * 0.6 * w, 0, 0))
	_r("brazo_d", Vector3(-sin(f + 0.3) * 0.6 * w, 0, 0))
	_r("pierna_i", Vector3(sin(f + PI * 0.5) * 0.6 * w, 0, 0))
	_r("pierna_d", Vector3(sin(f + PI * 0.5 + 0.3) * 0.6 * w, 0, 0))
	_r("torso", Vector3(sin(f * 2.0) * 0.08 * w, 0, 0))
	_o("torso", Vector3(0, absf(sin(f)) * alto * 0.06 * w, 0))
	var e := _env("chillido")
	_r("cabeza", Vector3(-0.55 * e, sin(_t * 30.0) * 0.08 * e, 0))
	_r("ala_i", Vector3(0, 0, -0.7 * e))
	_r("ala_d", Vector3(0, 0, 0.7 * e))
	e = _env("rascar")
	_r("brazo_d", Vector3(-0.7 * e + sin(_t * 18.0) * 0.25 * e, 0, 0.2 * e))
	_r("cabeza", Vector3(0.2 * e, -0.3 * e, 0))
	e = _env("olfatear")
	_r("cabeza", Vector3(0.45 * e, sin(_t * 11.0) * 0.3 * e, 0))
	e = _env("acecho")
	_o("torso", Vector3(0, -alto * 0.08 * e, 0))
	_r("torso", Vector3(0.12 * e, 0, 0))
	_r("cola", Vector3(0, sin(_t * 9.0) * 0.4 * e, 0))
	# salto y desgarro
	var c := _w_carga
	var g := _w_golpe
	_o("torso", Vector3(0, -alto * 0.1 * c + alto * 0.25 * g, alto * 0.5 * g))
	_r("torso", Vector3(0.15 * c - 0.2 * g, 0, 0))
	_r("pierna_i", Vector3(0.3 * c - 0.5 * g, 0, 0))
	_r("pierna_d", Vector3(0.3 * c - 0.5 * g, 0, 0))
	_r("brazo_i", Vector3(-1.0 * g, 0, -0.2 * g))
	_r("brazo_d", Vector3(-1.0 * g, 0, 0.2 * g))
	_r("cabeza", Vector3(-0.3 * g, 0, 0))
	# muere: se retuerce, se da vuelta y se encoge hasta reventar en brasas (vida_sombra)
	var k := _km(0.0, 0.9)
	_r("torso", Vector3(0, _tm * 9.0 * k, 1.4 * k))
	for n in ["brazo_i", "brazo_d", "pierna_i", "pierna_d"]:
		_r(n, Vector3(1.0 * k + sin(_tm * 30.0) * 0.3 * k, 0, 0))
		_s(n, Vector3.ONE * (1.0 - _km(0.9, 1.1) * 0.95))
	_r("cola", Vector3(0.8 * k, sin(_tm * 25.0) * 0.6 * k, 0))
	_s("torso", Vector3.ONE * (1.0 - _km(0.9, 1.1) * 0.95))


# ------------------------------------------------------------------ Heraldo Cabrío: sacerdote que reza

func _heraldo() -> void:
	var r := _resp(1.0)
	var w := _w_andar
	_o("cuerpo", Vector3(0, alto * 0.025 * sin(_t * 1.2), 0))
	_s("cuerpo", Vector3(1.0 + r * 0.015, 1.0 + r * 0.02, 1.0 + r * 0.015))
	_r("cuerpo", Vector3(0.08 * w, 0, sin(_t * 0.7) * 0.02))
	_r("faldon", Vector3(sin(_t * 1.7) * 0.06 + 0.25 * w, 0, cos(_t * 1.3) * 0.05))
	for i in 3:
		_r("cadena%d" % i, Vector3(sin(_t * 1.9 + float(i) * 1.3) * 0.15 + 0.35 * w, 0, cos(_t * 1.5 + float(i)) * 0.1))
	_r("halo", Vector3(0, 0, _t * 0.4))
	_r("cabeza", Vector3(-_mira.y * 0.4 + sin(_t * 0.8) * 0.04, _mira.x * 0.5, 0))
	_r("brazo_i", Vector3(sin(_t * 9.0) * 0.015, 0, 0))                  # la vela tiembla
	_r("brazo_d", Vector3(sin(_t * 1.1) * 0.05, 0, 0))
	var e := _env("rezo")
	_r("brazo_d", Vector3(-1.4 * e, 0, -0.2 * e))
	_r("brazo_i", Vector3(-0.5 * e, 0, 0.2 * e))
	_r("cabeza", Vector3(-0.35 * e, 0, 0))
	_r("halo", Vector3(0, 0, _t * 2.0 * e))
	e = _env("reverencia")
	_r("cuerpo", Vector3(0.35 * e, 0, 0))
	_r("cabeza", Vector3(0.3 * e, 0, 0))
	e = _env("ladeo")
	_r("cabeza", Vector3(0, 0, sin(_u() * PI) * 0.5 * e * (1.0 if (_sem & 1) == 0 else -1.0)))
	e = _env("cadenas")
	_r("cuerpo", Vector3(0, sin(_t * 16.0) * 0.08 * e, 0))
	for i in 3:
		_r("cadena%d" % i, Vector3(sin(_t * 12.0 + float(i)) * 0.5 * e, 0, cos(_t * 10.0 + float(i)) * 0.4 * e))
	# golpe con la vela (si lo tienen encima)
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(0.6 * c - 1.4 * g, 0, 0.3 * c))
	_r("cuerpo", Vector3(-0.1 * c + 0.2 * g, -0.3 * c + 0.3 * g, 0))
	# muere: se hunde en el sello gritando, con los brazos al cielo
	var k := _km(0.2, 2.3)
	_o("cuerpo", Vector3(0, -alto * 0.95 * k, 0))
	_r("cabeza", Vector3(-0.7 * _km(0.0, 0.4), 0, 0))
	_r("brazo_i", Vector3(-1.8 * _km(0.0, 0.5), 0, 0.3 * _km(0.0, 0.5)))
	_r("brazo_d", Vector3(-2.2 * _km(0.0, 0.5), 0, -0.3 * _km(0.0, 0.5)))
	_r("halo", Vector3(0, 0, _tm * 6.0))


# ------------------------------------------------------------------ Doliente: segador de almas

func _segador() -> void:
	var r := _resp(1.0)
	var w := _w_andar
	_o("cuerpo", Vector3(0, alto * (0.04 + sin(_t * 1.4) * 0.035), 0))
	_s("cuerpo", Vector3(1.0 + r * 0.02, 1.0 + r * 0.025, 1.0 + r * 0.02))
	_r("cuerpo", Vector3(0.15 * w, 0, sin(_t * 0.9) * 0.03))
	_r("manto", Vector3(sin(_t * 1.3) * 0.03 + 0.08 * w, 0, sin(_t * 0.8) * 0.04))
	_r("faldon", Vector3(sin(_t * 2.2) * 0.09 + 0.35 * w, 0, cos(_t * 1.6) * 0.08))
	_r("cabeza", Vector3(-_mira.y * 0.4, _mira.x * 0.6, sin(_t * 0.6) * 0.05))
	_r("brazo_i", Vector3(sin(_t * 0.9) * 0.06 + 0.2 * w, sin(_t * 0.7) * 0.12, 0))   # la mano que se estira, tanteando
	_r("brazo_d", Vector3(sin(_t * 1.1 + 1.0) * 0.04 + 0.15 * w, 0, 0))
	_r("guadana", Vector3(sin(_t * 1.3) * 0.03, 0, sin(_t * 0.9) * 0.04))
	var e := _env("susurro")
	_r("cabeza", Vector3(0.2 * e, 0.2 * e, 0.3 * e))
	_r("brazo_i", Vector3(0.35 * e, 0, 0))
	e = _env("guadana")
	_r("brazo_d", Vector3(-0.8 * e, -0.2 * e, 0))
	_r("guadana", Vector3(0, 0, 0.4 * e))
	_r("cabeza", Vector3(0.15 * e, 0.45 * e, 0))
	e = _env("acecho")
	_r("cuerpo", Vector3(0.3 * e, 0, 0))
	_o("cuerpo", Vector3(0, -alto * 0.05 * e, alto * 0.05 * e))
	_r("brazo_i", Vector3(-0.5 * e, 0, 0))
	e = _env("temblor")
	_r("cuerpo", Vector3(sin(_t * 40.0) * 0.03 * e, 0, sin(_t * 37.0) * 0.04 * e))
	# guadañazo
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(0.6 * c - 1.2 * g, 0, 0.5 * c - 0.6 * g))
	_r("cuerpo", Vector3(0, -0.4 * c + 0.5 * g, 0))
	_r("guadana", Vector3(0, 0, 0.3 * c - 0.3 * g))
	# muere: la túnica se infla, el cuerpo se va y la guadaña cae
	var k := _km(0.0, 1.4)
	_s("manto", Vector3(1.0 + k * 0.5, 1.0 + k * 0.3, 1.0 + k * 0.5))
	_s("faldon", Vector3(1.0 + k * 0.7, 1.0 - k * 0.2, 1.0 + k * 0.7))
	_o("cuerpo", Vector3(0, alto * 0.25 * k, 0))
	_s("cabeza", Vector3.ONE * (1.0 - _km(0.6, 1.6) * 0.9))
	_r("cabeza", Vector3(-0.8 * k, 0, 0))
	_o("guadana", Vector3(0, -alto * 0.6 * _km(0.2, 0.9), 0))
	_r("guadana", Vector3(0, 0, 1.4 * _km(0.2, 0.9)))
	_s("cuerpo", Vector3.ONE * (1.0 - _km(1.4, 2.3) * 0.95))


# ------------------------------------------------------------------ Acechador del Umbral

func _acechador() -> void:
	var r := _resp(1.2)
	var w := _w_andar
	var s := sin(_fase)
	_s("torso", Vector3(1.0 + r * 0.03, 1.0 + r * 0.02, 1.0 + r * 0.05))         # el pecho sube y baja
	_s("boca", Vector3(1.0 + maxf(0.0, r) * 0.12, 1.0, 1.0))
	_r("torso", Vector3(0.1 * w, s * 0.06 * w, s * 0.06 * w))
	_r("pierna_i", Vector3(-s * 0.35 * w, 0, 0))
	_r("pierna_d", Vector3(s * 0.35 * w, 0, 0))
	_r("brazo_i", Vector3(sin(_t * 0.7) * 0.06 + 0.25 * w + s * 0.12 * w, 0, 0))
	_r("brazo_d", Vector3(-sin(_t * 0.7) * 0.06 + 0.25 * w - s * 0.12 * w, 0, 0))
	_r("brazo2_i", Vector3(sin(_t * 2.0) * 0.08, 0, 0))
	_r("brazo2_d", Vector3(sin(_t * 2.0 + 1.0) * 0.08, 0, 0))
	var tiron := floorf(_t * 0.8)                       # la cabeza se mueve a tirones
	_r("cabeza", Vector3(-_mira.y * 0.4, _mira.x * 0.6 + sin(tiron * 3.1) * 0.2, sin(tiron * 5.7) * 0.12))
	var e := _env("abrir")
	_s("boca", Vector3(1.0 + e * 0.7, 1.0 + e * 0.1, 1.0 + e * 0.2))
	_r("brazo2_i", Vector3(0, 0, -0.7 * e))
	_r("brazo2_d", Vector3(0, 0, 0.7 * e))
	e = _env("crujir")
	var u := _u()
	_r("cabeza", Vector3(0, 0, 0.75 * e * smoothstep(0.1, 0.16, u) * (1.0 - smoothstep(0.7, 0.9, u))))
	_r("torso", Vector3(0, sin(u * TAU) * 0.2 * e, 0))
	e = _env("afilar")
	_r("brazo_i", Vector3(-0.9 * e, 0.45 * e + sin(_t * 10.0) * 0.15 * e, 0))
	_r("brazo_d", Vector3(-0.9 * e, -0.45 * e - sin(_t * 10.0) * 0.15 * e, 0))
	e = _env("mirar")
	_r("cabeza", Vector3(0, sin(u * TAU) * 1.0 * e, 0))
	# hozazo
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(-2.0 * c - 0.2 * g, 0, 0.5 * c - 0.5 * g))
	_r("torso", Vector3(0.05 * g, -0.4 * c + 0.45 * g, 0))
	_s("boca", Vector3(1.0 + c * 0.4, 1.0, 1.0))
	# muere: se dobla hacia atrás y cae de espaldas con la boca abierta
	var k := _km(0.0, 1.3)
	_r("torso", Vector3(-1.3 * k, 0, 0.1 * k))
	_o("torso", Vector3(0, -alto * 0.3 * k, -alto * 0.1 * k))
	_s("boca", Vector3(1.0 + k * 0.9, 1.0 + k * 0.2, 1.0))
	_r("pierna_i", Vector3(0.7 * k, 0, 0))
	_r("pierna_d", Vector3(0.9 * k, 0, 0))
	_r("brazo_i", Vector3(-0.6 * k, 0, -0.6 * k))
	_r("brazo_d", Vector3(-0.6 * k, 0, 0.6 * k))
	_s("torso", Vector3(1.0, 1.0 - _km(1.4, 2.3) * 0.8, 1.0))


# ------------------------------------------------------------------ Ojo del Abismo

func _ojo() -> void:
	var r := _resp(1.1)
	var w := _w_andar
	var c := _w_carga
	var g := _w_golpe
	_o("nucleo", Vector3(0, alto * (0.04 + sin(_t * 1.3) * 0.04), 0))
	_s("nucleo", Vector3(1.0 + r * 0.02, 1.0 + r * 0.02, 1.0 + r * 0.02))
	_r("nucleo", Vector3(0.18 * w, sin(_t * 0.5) * 0.1, sin(_t * 0.8) * 0.04))
	_r("ojo", Vector3(-_mira.y * 0.9, _mira.x * 1.0, 0))
	_s("ojo", Vector3(1.0, 0.15 if _cerrado > 0.0 else 1.0, 1.0))
	var e_est := _env("estirar")
	var e_lat := _env("latido")
	var i := 0
	for n in _dir_tent.keys():
		var d: Vector3 = _dir_tent[n]
		var fi := float(i) * 0.7
		var alza := sin(_t * 1.6 + fi) * 0.22 - 0.1 * w + e_est * 0.7 * sin(_u() * PI)
		var barre := cos(_t * 1.2 + fi) * 0.18 - 0.25 * w * (1.0 if d.x > 0.0 else -1.0)
		# azote: los dos de adelante se alzan y caen
		if i < 2 or i == 5 or i == 6:
			alza += 1.0 * c - 0.7 * g
		alza += 0.8 * _w_esp                                       # especial: se abren todos (mirada)
		alza -= 1.3 * _km(0.0, 0.8)                                # muere: se caen flácidos
		_rama(str(n), d, alza, barre + sin(_t * 20.0) * 0.1 * e_lat)
		i += 1
	var e := _env("mirar")
	_r("ojo", Vector3(0, sin(_u() * TAU) * 1.0 * e, 0))
	e = _env("cerrar")
	_s("ojo", Vector3(1.0, 1.0 - 0.85 * e, 1.0))
	_s("nucleo", Vector3(1.0 + e_lat * 0.06 * maxf(0.0, sin(_t * 14.0)), 1.0 + e_lat * 0.06 * maxf(0.0, sin(_t * 14.0)), 1.0))
	_s("ojo", Vector3(1.0 + _w_esp * 0.3, 1.0 + _w_esp * 0.3, 1.0))
	_o("nucleo", Vector3(0, 0, -alto * 0.05 * c))
	# muere: el ojo se cierra, los tentáculos caen y se desploma al suelo
	_s("ojo", Vector3(1.0, 1.0 - _km(0.0, 0.5) * 0.9, 1.0))
	_o("nucleo", Vector3(0, -alto * 0.35 * _km(0.3, 1.1), 0))
	_r("nucleo", Vector3(0.6 * _km(0.3, 1.1), 0, 0.2 * _km(0.3, 1.1)))


# ------------------------------------------------------------------ Gólem Abismal: rocas que flotan

func _golem_abismo() -> void:
	var r := _resp(0.7)
	var w := _w_andar
	var s := sin(_fase)
	_s("torso", Vector3(1.0 + r * 0.012, 1.0 + r * 0.02, 1.0 + r * 0.015))
	_r("torso", Vector3(0.05 * w, s * 0.05 * w, s * 0.09 * w))
	_o("torso", Vector3(0, -absf(cos(_fase)) * alto * 0.02 * w, 0))
	_r("pierna_i", Vector3(-s * 0.3 * w, 0, 0))
	_r("pierna_d", Vector3(s * 0.3 * w, 0, 0))
	_r("brazo_i", Vector3(s * 0.25 * w, 0, 0))
	_r("brazo_d", Vector3(-s * 0.25 * w, 0, 0))
	# las rocas sueltas nunca están quietas del todo
	_o("brazo_i", Vector3(0, sin(_t * 1.3) * alto * 0.008, 0))
	_o("brazo_d", Vector3(0, sin(_t * 1.3 + 1.7) * alto * 0.008, 0))
	_o("cabeza", Vector3(0, sin(_t * 1.1 + 0.6) * alto * 0.006, 0))
	_o("corona", Vector3(0, sin(_t * 1.6) * alto * 0.012, 0))
	_r("corona", Vector3(0, _t * 0.5, 0))
	_r("cabeza", Vector3(-_mira.y * 0.3, _mira.x * 0.4, 0))
	var e := _env("rugido")
	_r("cabeza", Vector3(-0.4 * e, 0, 0))
	_r("brazo_i", Vector3(-0.3 * e, 0, -0.6 * e))
	_r("brazo_d", Vector3(-0.3 * e, 0, 0.6 * e))
	_r("torso", Vector3(-0.15 * e, 0, 0))
	e = _env("desarmarse")                               # las rocas se separan y se vuelven a juntar
	var sep := sin(_u() * PI) * e
	_o("brazo_i", Vector3(-alto * 0.07 * sep, alto * 0.02 * sep, 0))
	_o("brazo_d", Vector3(alto * 0.07 * sep, alto * 0.02 * sep, 0))
	_o("cabeza", Vector3(0, alto * 0.06 * sep, alto * 0.02 * sep))
	_o("corona", Vector3(0, alto * 0.08 * sep, 0))
	_o("pierna_i", Vector3(-alto * 0.03 * sep, 0, 0))
	_o("pierna_d", Vector3(alto * 0.03 * sep, 0, 0))
	e = _env("golpe_suelo")
	var ug := _u()
	var alza := smoothstep(0.1, 0.5, ug) * (1.0 - smoothstep(0.55, 0.65, ug))
	_r("brazo_i", Vector3((-2.4 * alza + 0.3 * smoothstep(0.6, 0.7, ug)) * e, 0, 0))
	_r("brazo_d", Vector3((-2.4 * alza + 0.3 * smoothstep(0.6, 0.7, ug)) * e, 0, 0))
	_r("torso", Vector3((0.3 * smoothstep(0.55, 0.65, ug) - 0.15 * alza) * e, 0, 0))
	e = _env("mirar")
	_r("cabeza", Vector3(0, sin(ug * TAU) * 0.6 * e, 0))
	# puño
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(1.2 * c - 1.6 * g, 0, 0.45 * c))
	_r("torso", Vector3(-0.1 * c + 0.3 * g, -0.4 * c + 0.3 * g, 0))
	# embestida
	_r("torso", Vector3(0.4 * _w_esp, 0, 0))
	_r("cabeza", Vector3(0.3 * _w_esp, 0, 0))
	# muere: se le caen las rocas una por una (brazos, corona, cabeza, al final el torso)
	var orden := [["brazo_i", 0.0], ["corona", 0.15], ["brazo_d", 0.3], ["cabeza", 0.55], ["pierna_i", 0.8], ["pierna_d", 0.9], ["torso", 1.0]]
	for p in orden:
		var n: String = p[0]
		var k := _km(float(p[1]), float(p[1]) + 0.55)
		var lado := 1.0 if n.ends_with("_d") else (-1.0 if n.ends_with("_i") else 0.4)
		_o(n, Vector3(alto * 0.08 * lado * k, -alto * (0.45 if n != "torso" else 0.25) * k * k, alto * 0.03 * k))
		_r(n, Vector3(0.9 * k * lado, 0.4 * k, 0.6 * k * lado))


# ------------------------------------------------------------------ Engendro del Velo

func _engendro() -> void:
	var r := _resp(0.9)
	var w := _w_andar
	var f := _fase
	_s("torso", Vector3(1.0 + r * 0.025, 1.0 + r * 0.03, 1.0 + r * 0.025))
	_s("cabeza", Vector3(1.0 + sin(_t * 2.6) * 0.05, 1.0 + sin(_t * 2.6) * 0.05, 1.0))   # la boca se dilata
	_r("torso", Vector3(0.05 * w, sin(_t * 0.5) * 0.06, sin(f) * 0.05 * w))
	_r("espalda", Vector3(sin(_t * 3.7) * 0.08, sin(_t * 2.9) * 0.08, sin(_t * 4.3) * 0.06))
	# gatea en cuatro brazos: diagonales alternadas
	_r("brazo_i", Vector3(-sin(f) * 0.3 * w, 0, -maxf(0.0, sin(f)) * 0.2 * w))
	_r("pierna_d", Vector3(-sin(f) * 0.3 * w, 0, maxf(0.0, sin(f)) * 0.2 * w))
	_r("brazo_d", Vector3(-sin(f + PI) * 0.3 * w, 0, maxf(0.0, sin(f + PI)) * 0.2 * w))
	_r("pierna_i", Vector3(-sin(f + PI) * 0.3 * w, 0, -maxf(0.0, sin(f + PI)) * 0.2 * w))
	_o("torso", Vector3(0, absf(sin(f)) * alto * 0.02 * w, 0))
	var e := _env("manoteo")
	_r("espalda", Vector3(sin(_t * 9.0) * 0.3 * e - 0.2 * e, sin(_t * 7.0) * 0.25 * e, 0))
	e = _env("grito")
	_s("cabeza", Vector3(1.0 + 0.35 * e, 1.0 + 0.35 * e, 1.0))
	_r("torso", Vector3(-0.2 * e, 0, sin(_t * 30.0) * 0.02 * e))
	e = _env("olfateo")
	_o("torso", Vector3(0, -alto * 0.05 * e, 0))
	_r("torso", Vector3(0.1 * e, sin(_u() * TAU) * 0.35 * e, 0))
	e = _env("arrastre")
	_r("brazo_d", Vector3(-0.7 * e * sin(_u() * PI), 0, 0.3 * e))
	# manotazo
	var c := _w_carga
	var g := _w_golpe
	_r("brazo_d", Vector3(-1.2 * c + 0.4 * g, 0, 0.4 * c))
	_r("brazo_i", Vector3(-1.2 * c + 0.4 * g, 0, -0.4 * c))
	_r("torso", Vector3(-0.15 * c + 0.25 * g, 0, 0))
	_s("cabeza", Vector3(1.0 + 0.25 * g, 1.0 + 0.25 * g, 1.0))
	# salto (especial): se agacha y encoge los brazos en el aire
	for n in ["brazo_i", "brazo_d", "pierna_i", "pierna_d"]:
		_r(n, Vector3(0.5 * _w_esp, 0, 0))
	# muere: grita, se hunde y queda solo el velo vacío
	_s("cabeza", Vector3.ONE * (1.0 + 0.4 * _km(0.0, 0.4) - 1.2 * _km(0.8, 1.8)))
	var k := _km(0.4, 2.0)
	_o("torso", Vector3(0, -alto * 0.45 * k, 0))
	_s("torso", Vector3(1.0 + k * 0.15, 1.0 - k * 0.6, 1.0 + k * 0.15))
	_r("brazo_i", Vector3(0, 0, -0.8 * k))
	_r("brazo_d", Vector3(0, 0, 0.8 * k))
	_r("pierna_i", Vector3(0, 0, -0.8 * k))
	_r("pierna_d", Vector3(0, 0, 0.8 * k))
	_r("espalda", Vector3(-0.6 * _km(0.0, 0.5) + 1.2 * _km(0.6, 1.5), 0, 0))


# ------------------------------------------------------------------ ataques a distancia

func _pose_tiro(tc: float, tg: float) -> void:
	match tipo:
		"heraldo":                                      # alza las velas y te marca con el sello
			_r("brazo_i", Vector3(-0.8 * tc + 0.6 * tg, 0, 0.2 * tc))
			_r("brazo_d", Vector3(-1.9 * tc + 1.0 * tg, 0, -0.2 * tc))
			_r("cabeza", Vector3(-0.4 * tc + 0.3 * tg, 0, 0))
			_r("cuerpo", Vector3(-0.05 * tc + 0.2 * tg, 0, 0))
			_r("halo", Vector3(0, 0, _t * 3.0 * tc))
		"segador":                                      # estira la mano y suelta el orbe de pena
			_r("brazo_i", Vector3(-0.8 * tc - 0.3 * tg, 0.2 * tc, 0))
			_r("cabeza", Vector3(0.2 * tc, 0, 0))
			_r("cuerpo", Vector3(0.12 * tc + 0.1 * tg, 0, 0))
		"acechador":                                    # alza las hoces y las clava en el suelo
			_r("brazo_i", Vector3(-2.4 * tc + 1.8 * tg, 0, 0.2 * tc))
			_r("brazo_d", Vector3(-2.4 * tc + 1.8 * tg, 0, -0.2 * tc))
			_r("torso", Vector3(-0.15 * tc + 0.4 * tg, 0, 0))
			_s("boca", Vector3(1.0 + 0.5 * tc, 1.0, 1.0))
		"ojo":                                          # entrecierra el ojo y dispara
			_s("ojo", Vector3(1.0 + 0.15 * tc, 1.0 - 0.45 * tc + 0.3 * tg, 1.0))
			_o("nucleo", Vector3(0, 0, -alto * 0.04 * tc - alto * 0.05 * tg))
			for n in _dir_tent.keys():
				_rama(str(n), _dir_tent[n], 0.4 * tc, 0.0)
		"golem_abismo":                                 # junta las manos sobre la cabeza y lanza el orbe
			_r("brazo_i", Vector3(-2.6 * tc - 0.9 * tg, 0, -0.45 * tc))
			_r("brazo_d", Vector3(-2.6 * tc - 0.9 * tg, 0, 0.45 * tc))
			_r("torso", Vector3(-0.2 * tc + 0.35 * tg, 0, 0))
			_r("cabeza", Vector3(-0.3 * tc + 0.2 * tg, 0, 0))
		"engendro":                                     # hunde las manos en el suelo y grita
			_o("torso", Vector3(0, -alto * 0.06 * tc, 0))
			_s("cabeza", Vector3(1.0 + 0.3 * tc, 1.0 + 0.3 * tc, 1.0))
			_r("espalda", Vector3(-0.4 * tc + 0.3 * tg, 0, 0))
			for n in ["brazo_i", "brazo_d", "pierna_i", "pierna_d"]:
				_r(n, Vector3(0.25 * tc - 0.2 * tg, 0, 0))
		_:
			super._pose_tiro(tc, tg)
