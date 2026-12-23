extends "res://juego3d/mascotas/zarpamiel/efectos/zarpamiel_vfx.gd"
## Los tiros de Astarco: lo que se ve. Usa las mismas piezas que Cromante y Zarpamiel (estallidos que nacen en el mundo y se animan solos) y suma lo suyo:
## la flecha de pluma, la lluvia, la huella de Saeta, los copihues que se abren y la primavera que brota por donde pasa el tiro grande.
## Sin daño, sin empujes y sin reglas de combate: cuando una flecha llega le avisa a él (avisa) y el juego decide.
##
##     fx.efecto(&"flecha")      # los nombres están en eventos.gd; los pide astarco.gd a tiempo con cada animación
const S_COSA := preload("cosa.gdshader")
const S_SUELO_F := preload("suelo_flor.gdshader")
const S_MIRA := preload("mira.gdshader")
const S_ESPIRAL := preload("espiral.gdshader")
const S_FLOROTA := preload("florota.gdshader")
const S_RASTRO := preload("rastro.gdshader")
const DIBUJOS_A := preload("dibujitos.png")
const FORMAS_A := preload("formas.glb")
# los dibujitos que cambian
const PLUMON := 6
const PETALO := 7
const PLUMA := 14
const FLORCITA := 15

const ORO := Color(1.0, 0.74, 0.26)
const SAVIA := Color(1.0, 0.60, 0.12)
const NIEVE := Color(1.0, 0.98, 0.92)
const CORAL := Color(1.0, 0.36, 0.28)
const PLUMAS: Array[Color] = [Color(1, 1, 1), Color(0.92, 0.96, 1.0), Color(1.0, 0.95, 0.86)]
const PETALOS: Array[Color] = [Color(1.0, 0.36, 0.30), Color(1.0, 0.22, 0.24), Color(1.0, 0.54, 0.46), Color(1.0, 0.40, 0.34)]
const FLORES: Array[Color] = [Color(1.0, 0.42, 0.36), Color(1.0, 0.76, 0.78), Color(1.0, 0.92, 0.70), Color(0.74, 0.58, 1.0)]
const LARGO := 0.644                                        # cuánto mide la flecha que tiene en la cuerda, en medidas de él
const RAPIDEZ := 17.0                                       # bloques por segundo

var _llueve := Vector3.ZERO
var _mira_m: ShaderMaterial
var _mira_t := -99.0


func _ready() -> void:
	super()
	dibujos = DIBUJOS_A


static func _suya(nombre: String) -> Mesh:
	if not _mallas.has(nombre):
		var n := FORMAS_A.instantiate()
		for q in n.find_children("*", "MeshInstance3D", true, false): _mallas[str(q.name)] = (q as MeshInstance3D).mesh
		n.free()
	return _mallas[nombre]


# ------------------------------------------------------------------ dónde está cada cosa
func _boca() -> Vector3: return mago.hueso("Cabeza", Vector3(0, -0.04, 0.42))
func _cabeza(mas := Vector3(0, 0.30, 0.10)) -> Vector3: return mago.hueso("Cabeza", mas)
func _blanco(alto := 0.60) -> Vector3: return mago.punto(mago.enemigo, alto)
func _cuerda() -> Vector3: return mago.hueso("Cuerda")
func _punta_flecha() -> Vector3: return mago.hueso("Flecha", Vector3(0, 0, LARGO))


# ------------------------------------------------------------------ la flecha: vuela, deja un hilo de luz y va soltando plumón
## donde(u) da el lugar de la punta, u de 0 a 1. queda: cuánto se queda clavada, temblando.
func _vuelo(b: Dictionary, donde: Callable, t0: float, dura: float, gr: float, queda := 0.0) -> void:
	var es := _e()
	var m := _mat(S_COSA, {"modo": 0, "brillo": 0.9})
	var n := _malla(b, _suya("Pluma_Flecha"), m, dura + queda, t0, Vector3.ZERO, 3)
	var L := LARGO * es * (0.95 + 0.25 * gr)
	b.hace.append([t0, t0 + dura + queda, func(t: float) -> void:
		var u := clampf(t / dura, 0.0, 1.0)
		var p: Vector3 = donde.call(u)
		var v: Vector3 = ((donde.call(minf(u + 0.03, 1.0)) as Vector3) - (donde.call(minf(u + 0.03, 1.0) - 0.06) as Vector3)).normalized()
		var q := maxf(t - dura, 0.0)
		var ba := Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, 0.24 * exp(-q * 8.0) * sin(q * 46.0)) * Basis(Vector3.BACK, minf(t, dura) * 19.0)
		n.global_transform = Transform3D(ba.scaled(Vector3.ONE * L * (1.0 - smoothstep(queda - 0.25, queda, q) if queda > 0.0 else 1.0)), p)
		m.set_shader_parameter("brillo", 0.9 if t < dura else 1.2 * exp(-q * 6.0))])
	_rastro(b, donde, t0, dura, 0.24 * gr * es, 0.16, SAVIA)
	var ca: Array[Vector3] = []
	for i in 11: ca.append(donde.call(i / 10.0))
	_part(b, PLUMON, maxi(2, roundi(dura * 14.0 * gr)), 1.15, t0 + 0.02, {"lista": ca, "orden": 1.0, "retardo": dura, "riega": 0.06 * es, "vel": Vector2(0.1, 0.45), "sube": Vector2(-0.1, 0.5), "tam": Vector2(0.09, 0.16) * es, "colores": PLUMAS, "gira": 0.5, "gravedad": 0.9, "arrastre": 2.4, "ladeo": 0.24, "aparece": Vector2(0.06, 0.6), "tapa": 1.0})
	_part(b, SUAVE, maxi(3, roundi(dura * 34.0 * gr)), 0.40, t0, {"lista": ca, "orden": 1.0, "retardo": dura, "riega": 0.05 * es, "vel": Vector2(0.0, 0.25), "tam": Vector2(0.05, 0.10) * es, "colores": DORADOS, "titila": 0.3, "tapa": 0.1})


## El hilo de luz: memoria = cuántos segundos de camino se ven detrás de la punta.
func _rastro(b: Dictionary, donde: Callable, t0: float, dura: float, ancho: float, memoria: float, color: Color) -> void:
	var m := _mat(S_RASTRO, {"ancho": ancho, "color": color})
	var n := _malla(b, _cinta(), m, dura + memoria, t0, Vector3.ZERO, 8)
	n.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
	b.hace.append([t0, t0 + dura + memoria, func(t: float) -> void:
		var v := PackedVector3Array()
		for i in 12: v.append(donde.call(clampf((t - 0.026 - memoria * i / 11.0) / dura, 0.0, 1.0)))      # empieza detrás de la pluma, para que se vea
		m.set_shader_parameter("p", v)
		m.set_shader_parameter("ancho", minf(ancho, v[0].distance_to(v[11]) * 0.20))      # recién salida es corta: si no se angosta, se ve un cuadrado
		m.set_shader_parameter("fuerza", 1.0 - smoothstep(dura, dura + memoria, t))])


## La punta llega: destello, aro, chispas hacia adelante y una nube de plumón y pétalos.
func _da(b: Dictionary, a: Vector3, v: Vector3, t: float, gr: float) -> void:
	_part(b, DESTELLO, 1, 0.20 + 0.06 * gr, t, {"en": a, "tam": Vector2(1.25, 1.25) * gr, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.95, 0.76), "aparece": Vector2(0.04, 0.2), "tapa": 0.25})
	_part(b, ARO, 1, 0.26, t, {"en": a, "tam": Vector2(1.05, 1.05) * gr, "crece": Vector2(0.16, 1.0), "color": ORO, "aparece": Vector2(0.02, 0.2), "tapa": 0.5})
	_part(b, CHISPA, roundi(12 * gr), 0.36, t, {"en": a, "dir": v, "abre": 0.75, "vel": Vector2(1.8, 5.2) * sqrt(gr), "tam": Vector2(0.07, 0.13), "larga": 3.0, "colores": DORADOS, "gravedad": 5.0, "arrastre": 2.2, "tapa": 0.2})
	_part(b, PLUMON, roundi(6 * gr), 1.05, t, {"en": a, "aro": 0.08, "vel": Vector2(0.5, 1.7), "sube": Vector2(0.4, 1.9), "tam": Vector2(0.11, 0.19) * gr, "colores": PLUMAS, "gira": 0.8, "gravedad": 1.7, "arrastre": 2.6, "ladeo": 0.22, "aparece": Vector2(0.04, 0.6), "tapa": 1.0})
	_part(b, PETALO, roundi(4 * gr), 0.95, t, {"en": a, "aro": 0.06, "vel": Vector2(0.6, 1.9), "sube": Vector2(0.5, 2.0), "tam": Vector2(0.07, 0.12) * gr, "colores": PETALOS, "gira": 1.4, "gravedad": 2.4, "arrastre": 2.0, "ladeo": 0.16, "aparece": Vector2(0.04, 0.6), "tapa": 1.0})
	_luz(b, 0.24, t, a, ORO, 2.0 * gr, 3.2)


## De la cuerda al enemigo, siguiéndolo si se corre. Si Saeta lo marcó, la flecha se va por el costado y dobla en el aire para darle igual.
func _camino(quien: Array, de: Vector3, a: Vector3, lado := 0.0) -> Callable:
	var lugar := [a]
	var alto := 0.030 * de.distance_to(a)
	var s := (a - de).cross(Vector3.UP).normalized() * lado
	return func(u: float) -> Vector3:
		if mago._vale(quien[0]) and not quien[0] is Vector3: lugar[0] = mago.punto(quien[0], 0.60)
		return de.lerp(lugar[0], u) + Vector3.UP * (alto * 4.0 * u * (1.0 - u) + 0.35 * absf(lado) * sin(PI * u)) + s * sin(PI * pow(maxf(u, 0.0), 0.75))


func _suelta(b: Dictionary, de: Vector3, v: Vector3, gr: float) -> void:      # el golpe de la cuerda
	var es := _e()
	_part(b, ARO, 1, 0.22, 0.0, {"en": de + v * 0.35 * es, "tam": Vector2(0.62, 0.62) * es * gr, "crece": Vector2(0.25, 1.0), "color": ORO, "aparece": Vector2(0.02, 0.2), "tapa": 0.4})
	_part(b, CHISPA, roundi(8 * gr), 0.22, 0.0, {"en": de + v * 0.2 * es, "ancho": 0.5 * es, "alto": 0.2 * es, "dir": v, "abre": 0.10, "vel": Vector2(2.5, 6.0), "tam": Vector2(0.08, 0.15) * es, "larga": 3.4, "color": NIEVE, "tapa": 0.4, "retardo": 0.03})
	_part(b, PLUMON, roundi(3 * gr), 1.0, 0.0, {"en": mago.hueso("Garza"), "aro": 0.10 * es, "vel": Vector2(0.3, 0.9), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.09, 0.14) * es, "colores": PLUMAS, "gira": 0.7, "gravedad": 1.3, "arrastre": 2.0, "ladeo": 0.2, "tapa": 1.0})


# ------------------------------------------------------------------ FLECHA (el ataque básico) y el tiro en el aire del BRINCO
func _flecha() -> void: _tiro(&"flecha", 1.0)
func _brinco() -> void: _tiro(&"brinco", 1.35)


func _tiro(ataque: StringName, gr: float) -> void:
	var b := _nace()
	var es := _e()
	var quien := _a_quien()
	var a := _blanco(0.60)
	var cu := _cuerda()
	var v := (a - cu).normalized()
	var de := cu + v * LARGO * es
	var d := clampf(de.distance_to(a) / RAPIDEZ, 0.07, 0.62)
	var marcado: bool = mago.esta_marcado(quien[0])
	if marcado:
		gr *= 1.25
		d *= 1.12
	var donde := _camino(quien, de, a, (1.0 if _azar.randf() < 0.5 else -1.0) * minf(1.1, de.distance_to(a) * 0.20) if marcado else 0.0)
	_suelta(b, cu, v, gr)
	_vuelo(b, donde, 0.0, d, gr)
	b.avisos.append([d, func() -> void:
		var p: Vector3 = donde.call(1.0)
		var c := _nace()
		_da(c, p, v, 0.0, gr)
		if marcado:
			_mira_t = Time.get_ticks_msec() * 0.001
			_part(c, ESTRELLA, 6, 0.70, 0.0, {"en": p, "aro": 0.06, "vel": Vector2(1.0, 2.4), "sube": Vector2(1.0, 2.6), "tam": Vector2(0.09, 0.15), "colores": DORADOS, "gira": 1.2, "gravedad": 4.0, "tapa": 1.0})
		_fin(c)
		mago.suena(&"clava", 0.60 if ataque == &"flecha" else 0.90, p, randf_range(0.94, 1.08))
		mago.avisa(ataque, p, quien[0]), false])
	_fin(b)


func _brinco_salta() -> void:                                 # donde estaba parado quedan polvo, pasto y pétalos
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_polvo(b, p, 12, 0.0, 1.1 * es)
	_onda(b, 0, p, 0.0, 0.40, Vector2(0.3, 1.25) * es, Vector2(0.30, 0.06) * es, POLVO, Color(1, 0.99, 0.94))
	_part(b, PASTO, 12, 0.80, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.40 * es, "vel": Vector2(0.8, 1.9), "sube": Vector2(1.2, 2.8), "tam": Vector2(0.08, 0.14) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "arrastre": 1.4, "tapa": 1.0})
	_part(b, PETALO, 9, 1.0, 0.03, {"en": p + Vector3.UP * 0.4 * es, "aro": 0.35 * es, "vel": Vector2(0.4, 1.2), "sube": Vector2(0.8, 2.0), "tam": Vector2(0.07, 0.12) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 2.0, "ladeo": 0.2, "tapa": 1.0})
	_part(b, CHISPA, 10, 0.30, 0.02, {"en": p + Vector3.UP * 0.5 * es, "ancho": 0.7 * es, "alto": 0.7 * es, "dir": _frente() + Vector3.DOWN * 0.5, "abre": 0.06, "vel": Vector2(1.5, 3.4), "tam": Vector2(0.10, 0.18) * es, "larga": 3.4, "color": Color(1, 1, 1, 0.7), "tapa": 0.6})
	_fin(b)


# ------------------------------------------------------------------ ABANICO: tres plumas en la misma cuerda
func _abanico_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	for s in [-1.0, 1.0]:
		var m := _mat(S_COSA, {"modo": 0, "brillo": 0.5})
		var n := _malla(b, _suya("Pluma_Flecha"), m, 0.54, 0.0, Vector3.ZERO, 3)
		b.hace.append([0.0, 0.54, func(t: float) -> void:
			var k := smoothstep(0.02, 0.30, t)
			var h: Transform3D = mago.esqueleto.global_transform * mago.esqueleto.get_bone_global_pose(mago._h["Flecha"])
			n.global_transform = h * Transform3D(Basis(Vector3.UP, 0.27 * s * k), Vector3.ZERO) * Transform3D(Basis.from_scale(Vector3.ONE * LARGO), Vector3(0, 0, LARGO))
			m.set_shader_parameter("brillo", 0.4 + 0.9 * k)])
	_sigue(b, _part(b, SUAVE, 14, 0.34, 0.05, {"aro": 0.55 * _e(), "alto": 0.5 * _e(), "tam": Vector2(0.06, 0.11) * _e(), "colores": DORADOS, "iman": 1.0, "retardo": 0.22, "remolino": 0.35, "aparece": Vector2(0.2, 0.9), "crece": Vector2(1.0, 0.4), "tapa": 0.1}), _punta_flecha, true)
	_sigue(b, _part(b, DESTELLO, 1, 0.24, 0.32, {"tam": Vector2(0.80, 0.80) * _e(), "crece": Vector2(0.3, 1.0), "color": NIEVE, "aparece": Vector2(0.4, 0.6), "tapa": 0.2}), _punta_flecha)
	_fin(b)


func _abanico() -> void:
	var b := _nace()
	var es := _e()
	var cu := _cuerda()
	var a := _blanco(0.60)
	var f := a - cu
	var otros: Array = []
	for q in mago.otros:
		if mago._vale(q) and otros.size() < 2 and not (q is Node3D and mago.enemigo is Node3D and q == mago.enemigo): otros.append(q)
	_suelta(b, cu, f.normalized(), 1.5)
	for i in 3:
		var s: float = [0.0, -1.0, 1.0][i]
		var quien := [mago.enemigo if i == 0 else null]
		var al: Vector3 = a if i == 0 else cu + f.rotated(Vector3.UP, 0.27 * s) * 1.02
		if i > 0 and otros.size() >= i:
			quien = [otros[i - 1]]
			al = mago.punto(otros[i - 1], 0.60)
		var solo: bool = i > 0 and not mago._vale(quien[0])      # no hay a quién darle: se clava en el suelo
		if solo: al = _piso(al)
		var v := (al - cu).normalized()
		var de := cu + v * LARGO * es
		var d := clampf(de.distance_to(al) / RAPIDEZ, 0.07, 0.62)
		var donde := _camino(quien, de, al, 0.14 * s * de.distance_to(al))
		_vuelo(b, donde, 0.0, d, 1.15, 0.9 if solo else 0.0)
		b.avisos.append([d, func() -> void:
			var p: Vector3 = donde.call(1.0)
			var c := _nace()
			_da(c, p, v, 0.0, 0.75 if solo else 1.15)
			_fin(c)
			mago.suena(&"clava", 0.85, p, [1.0, 1.10, 0.92][i])
			mago.avisa(&"abanico", p, quien[0], i), false])
	_fin(b)


# ------------------------------------------------------------------ LLUVIA: una sube y caen muchas
func _lluvia_marca() -> void:
	var b := _nace()
	b["rayo"] = true
	_llueve = _piso(mago._cerca)
	_suelo_f(b, 0, 1.95, 2.25, 0.0, _llueve, {"tarda": 1.06, "giro": _azar.randf() * TAU})
	_sigue(b, _part(b, SUAVE, 14, 0.36, 0.05, {"aro": 0.55 * _e(), "alto": 0.5 * _e(), "tam": Vector2(0.06, 0.11) * _e(), "colores": DORADOS, "iman": 1.0, "retardo": 0.20, "remolino": 0.35, "aparece": Vector2(0.2, 0.9), "crece": Vector2(1.0, 0.4), "tapa": 0.1}), _punta_flecha, true)
	_fin(b)


func _lluvia() -> void:
	for q in _vivos: q.erase("rayo")                          # ya la soltó: si lo interrumpen ahora, igual llueve
	var b := _nace()
	var es := _e()
	var v: Vector3 = mago.punteria()
	var cu := _cuerda()
	var de := cu + v * LARGO * es
	_suelta(b, cu, v, 1.4)
	_vuelo(b, func(u: float) -> Vector3: return de + v * 9.0 * u, 0.0, 0.42, 1.2)
	_part(b, DESTELLO, 1, 0.30, 0.38, {"en": de + v * 8.0, "tam": Vector2(1.8, 1.8), "crece": Vector2(0.4, 1.1), "color": NIEVE, "aparece": Vector2(0.1, 0.3), "tapa": 0.2})
	var n := _n(22)
	var cae := 0.20
	var en := 0.44
	var dura := 0.88
	var d := (_frente() * 0.30 + Vector3.DOWN).normalized()
	var tr: Array[Transform3D] = []
	var cu_: Array[Color] = []
	var pu: Array[Vector3] = []
	var gi := _azar.randf() * TAU
	for i in n:
		var an := gi + i * 2.39996 * 2.0
		var r := 1.70 * sqrt(fposmod(i * 0.618 + 0.13, 1.0))
		var p := _piso(_llueve + Vector3(sin(an) * r, 0, cos(an) * r))
		pu.append(p)
		var ba := Basis.looking_at(-d, Vector3.RIGHT) * Basis(Vector3.BACK, _azar.randf() * TAU) * Basis(Vector3.RIGHT, _azar.randf_range(-0.10, 0.10))
		tr.append(Transform3D(ba.scaled(Vector3.ONE * _azar.randf_range(0.58, 0.72)), p - _llueve + d * 0.07))
		cu_.append(Color(dura * (i + 0.5) / n, 8.0, _azar.randf(), _azar.randf_range(0.55, 0.95)))
	_muchas(b, _suya("Pluma_Flecha"), tr, cu_, [], _mat(S_COSA, {"modo": 1, "cae": cae, "brillo": 0.15}), dura + cae + 1.3, en, 3).position = _llueve
	var o := en + cae * 0.96                                  # cada polvito nace en el orden y el momento en que se clava su pluma
	_part(b, CHISPA, n, 0.16, en + cae * 0.30, {"lista": pu.map(func(q: Vector3) -> Vector3: return q - d * 1.5), "orden": 1.0, "retardo": dura, "dir": d, "abre": 0.0, "vel": Vector2(9.0, 11.0), "tam": Vector2(0.30, 0.42), "larga": 3.2, "arrastre": 0.0, "color": Color(1.0, 0.88, 0.56), "aparece": Vector2(0.1, 0.5), "tapa": 0.3})
	_part(b, HUMO, n, 0.42, o, {"lista": pu, "orden": 1.0, "retardo": dura, "riega": 0.05, "vel": Vector2(0.2, 0.8), "sube": Vector2(0.2, 0.8), "tam": Vector2(0.18, 0.30), "crece": Vector2(0.4, 1.4), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})
	_part(b, DESTELLO, n, 0.18, o, {"lista": pu.map(func(q: Vector3) -> Vector3: return q + Vector3.UP * 0.08), "orden": 1.0, "retardo": dura, "tam": Vector2(0.55, 0.80), "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.92, 0.66), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
	_part(b, PLUMON, n, 1.2, o, {"lista": pu, "orden": 1.0, "retardo": dura, "riega": 0.05, "vel": Vector2(0.2, 0.8), "sube": Vector2(0.8, 1.9), "tam": Vector2(0.10, 0.17), "colores": PLUMAS, "gira": 0.8, "gravedad": 1.5, "arrastre": 2.0, "ladeo": 0.24, "tapa": 1.0})
	_part(b, PASTO, roundi(n * 0.7), 0.7, o, {"lista": pu, "orden": 1.0, "retardo": dura, "vel": Vector2(0.4, 1.2), "sube": Vector2(1.0, 2.2), "tam": Vector2(0.07, 0.12), "colores": HOJAS, "gira": 1.4, "gravedad": 5.5, "tapa": 1.0})
	for i in 10:
		var k := mini(n - 1, roundi((i + 0.5) / 10.0 * n))
		var p := pu[k]
		b.avisos.append([o + dura * (k + 0.5) / n, func() -> void:
			mago.suena(&"clava_suelo", 0.55, p, randf_range(0.86, 1.18))
			mago.avisa(&"lluvia", p, null, i), false])
	_fin(b)


# ------------------------------------------------------------------ MARCA: «ese»
func _despega() -> void:
	var b := _nace()
	_part(b, PLUMON, 6, 1.1, 0.0, {"en": mago.hueso("Garza"), "aro": 0.12 * _e(), "vel": Vector2(0.3, 1.0), "sube": Vector2(-0.4, 0.8), "tam": Vector2(0.09, 0.15) * _e(), "colores": PLUMAS, "gira": 0.7, "gravedad": 1.2, "arrastre": 2.0, "ladeo": 0.22, "tapa": 1.0})
	_fin(b)


func _huella() -> void:
	var b := _nace()
	var quien := _a_quien()
	var a := _blanco(0.95)
	var f := _frente()
	_part(b, DESTELLO, 1, 0.24, 0.0, {"en": a - f * 0.12, "tam": Vector2(1.15, 1.15), "crece": Vector2(0.5, 1.1), "color": NIEVE, "aparece": Vector2(0.04, 0.2), "tapa": 0.25})
	_part(b, ESTRELLA, 6, 0.70, 0.0, {"en": a, "aro": 0.05, "vel": Vector2(0.8, 2.0), "sube": Vector2(0.8, 2.2), "tam": Vector2(0.08, 0.14), "colores": DORADOS, "gira": 1.2, "gravedad": 3.6, "tapa": 1.0})
	_part(b, PLUMON, 5, 1.0, 0.0, {"en": a, "aro": 0.08, "vel": Vector2(0.5, 1.4), "sube": Vector2(0.4, 1.6), "tam": Vector2(0.10, 0.16), "colores": PLUMAS, "gira": 0.8, "gravedad": 1.6, "ladeo": 0.2, "tapa": 1.0})
	var dura: float = mago.dura_marca
	for q in _vivos:
		if q.has("mira"): q.life = q.age
	b["mira"] = true
	var lugar := [a + Vector3.UP * 0.42]
	var m := _mat(S_MIRA, {"vida": dura, "tam": 0.60})
	var n := _malla(b, _cuadro(), m, dura, 0.05, lugar[0], 10)
	_mira_m = m
	_mira_t = -99.0
	b.hace.append([0.05, dura, func(_t: float) -> void:
		if mago._vale(quien[0]): lugar[0] = mago.punto(quien[0], 0.95) + Vector3.UP * 0.42
		elif not quien[0] is Vector3: m.set_shader_parameter("vida", 0.0)      # ya no está
		n.global_position = lugar[0]
		m.set_shader_parameter("golpe", Time.get_ticks_msec() * 0.001 - _mira_t)])
	b.avisos.append([0.0, func() -> void: mago.avisa(&"marca", a, quien[0]), false])
	_fin(b)


# ------------------------------------------------------------------ PRIMAVERA: los ocho copihues se deshojan y toda esa fuerza se va en una flecha
func _primavera_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var pi := _piso(mago.global_position)
	_suelo_f(b, 1, 1.75 * es, 3.0, 0.0, pi, {"tarda": 1.2, "giro": _azar.randf() * TAU})
	_brotes(b, pi, 13, 0.55 * es, 1.45 * es, 0.05, 1.10, 1.7, Vector2(0.20, 0.36) * es)
	for k in 8:
		var t := 0.10 + 0.15 * k
		var de: Vector3 = mago.hueso(mago.COPIHUES[k], Vector3(0, -0.05, 0))
		var pe := _part(b, PETALO, 9, 0.55, t, {"en": de, "aro": 0.06 * es, "vel": Vector2(0.3, 1.0), "sube": Vector2(-0.2, 0.9), "tam": Vector2(0.08, 0.13) * es, "colores": PETALOS, "gira": 1.4, "iman": 1.0, "retardo": 0.12, "remolino": 0.35, "aparece": Vector2(0.08, 0.90), "crece": Vector2(1.0, 0.6), "tapa": 1.0})
		var lu := _part(b, SUAVE, 6, 0.50, t, {"en": de, "aro": 0.05 * es, "tam": Vector2(0.09, 0.16) * es, "colores": DORADOS, "iman": 1.0, "retardo": 0.10, "remolino": 0.35, "aparece": Vector2(0.1, 0.9), "tapa": 0.1})
		b.hace.append([t, t + 0.7, func(_t: float) -> void:
			for q in [pe, lu]: ((q as GeometryInstance3D).material_override as ShaderMaterial).set_shader_parameter("centro", _punta_flecha())])
		_part(b, DESTELLO, 1, 0.22, t, {"en": de, "tam": Vector2(0.60, 0.60) * es, "crece": Vector2(0.5, 1.0), "color": Color(1.0, 0.80, 0.62), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
		_sigue(b, _part(b, ARO, 1, 0.26, t + 0.46, {"tam": Vector2(0.50, 0.50) * es * (1.0 + 0.09 * k), "crece": Vector2(0.25, 1.0), "color": [CORAL, ORO][k % 2], "aparece": Vector2(0.03, 0.2), "tapa": 0.35}), _punta_flecha)
	var g := _mat(S_GIRO, {"modo": 1, "color": Color(1.0, 0.52, 0.18), "claro": Color(1.0, 0.96, 0.78)})
	var fl := _malla(b, _cuadro(), g, 1.50, 0.0, Vector3.ZERO, 8)
	var l := _luz(b, 1.55, 0.0, _punta_flecha(), Color(1.0, 0.66, 0.34), 2.4, 4.0, 0.2)
	b.hace.append([0.0, 1.50, func(t: float) -> void:
		fl.global_position = _punta_flecha()
		fl.scale = Vector3.ONE * es * (0.15 + 1.25 * smoothstep(0.3, 1.45, t)) * (0.92 + 0.08 * sin(t * 60.0))
		g.set_shader_parameter("fase", t * 6.0)
		g.set_shader_parameter("fuerza", smoothstep(0.15, 0.9, t))
		if l: l.global_position = _punta_flecha()])
	_fin(b)


func _primavera() -> void:
	for q in _vivos: q.erase("rayo")
	var b := _nace()
	var es := _e()
	var quien := _a_quien()
	var cu := _cuerda()
	var a := _blanco(0.62)
	var v := (a - cu).normalized()
	var de := cu + v * LARGO * es
	var L := de.distance_to(a)
	var d := clampf(L / 21.0, 0.12, 0.60)
	var donde := func(u: float) -> Vector3: return de.lerp(a, u)
	# sale: un estampido en la punta y un golpe de aire hacia atrás
	_part(b, DESTELLO, 1, 0.34, 0.0, {"en": de, "tam": Vector2(3.0, 3.0) * es, "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.92, 0.72), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	for i in 2: _part(b, ARO, 1, 0.40, 0.04 * i, {"en": de + v * 0.5 * i, "tam": Vector2(2.2, 2.2) * es * (1.0 - 0.25 * i), "crece": Vector2(0.15, 1.0), "color": [ORO, CORAL][i], "aparece": Vector2(0.02, 0.2), "tapa": 0.4})
	_part(b, PETALO, 26, 0.90, 0.0, {"en": de, "aro": 0.15 * es, "dir": v, "abre": 0.65, "vel": Vector2(1.5, 7.0), "tam": Vector2(0.10, 0.18) * es, "colores": PETALOS, "gira": 1.6, "gravedad": 1.6, "arrastre": 3.0, "ladeo": 0.15, "tapa": 1.0})
	_polvo(b, _piso(mago.global_position), 14, 0.0, 1.3 * es)
	_onda(b, 0, _piso(mago.global_position), 0.0, 0.50, Vector2(0.4, 1.9) * es, Vector2(0.42, 0.08) * es, POLVO, Color(1, 0.99, 0.94))
	_luz(b, 0.40, 0.0, de, Color(1.0, 0.80, 0.50), 4.0, 5.0)
	# la flecha, tres veces más grande, con sus cintas
	var m := _mat(S_COSA, {"modo": 0, "brillo": 1.6})
	var n := _malla(b, _suya("Pluma_Flecha"), m, d, 0.0, Vector3.ZERO, 3)
	var g := _mat(S_GIRO, {"modo": 1, "color": Color(1.0, 0.52, 0.18), "claro": Color(1.0, 0.96, 0.78)})
	var fl := _malla(b, _cuadro(), g, d, 0.0, Vector3.ZERO, 8)
	var lu := _luz(b, d + 0.05, 0.0, de, ORO, 3.0, 4.5, 0.0)
	b.hace.append([0.0, d, func(t: float) -> void:
		var p: Vector3 = donde.call(clampf(t / d, 0.0, 1.0))
		n.global_transform = Transform3D((Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, t * 26.0)).scaled(Vector3(2.4, 2.4, 1.9) * LARGO * es), p)
		fl.global_position = p
		fl.scale = Vector3.ONE * es * (1.5 + 0.2 * sin(t * 70.0))
		g.set_shader_parameter("fase", t * 9.0)
		g.set_shader_parameter("fuerza", 1.0)
		if lu: lu.global_position = p])
	for i in 4:
		var c := _malla(b, _rejilla("espiral", 90, 1, func(u: float, w: float) -> Array: return [Vector3(w - 0.5, 0, u), Vector3.UP, Vector2(u, w)]), _mat(S_ESPIRAL, {"a": de, "b": a, "dura": d, "radio": [0.26, 0.26, 0.12, 0.40][i], "vueltas": L * [0.42, 0.42, 0.60, 0.26][i], "fase": [0.0, PI, 1.0, 2.0][i], "ancho": [0.17, 0.17, 0.08, 0.06][i], "dentro": [2.6, 2.6, 3.4, 2.2][i], "color": [CORAL, SAVIA, NIEVE, ORO][i], "claro": Color(1.0, 0.95, 0.78)}), d + 1.4, 0.0, Vector3.ZERO, 7)
		c.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
	var ca: Array[Vector3] = []
	for i in 13: ca.append(donde.call(i / 12.0))
	_part(b, PETALO, roundi(L * 5.0), 1.30, 0.02, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.22, "vel": Vector2(0.4, 1.6), "sube": Vector2(-0.2, 1.4), "tam": Vector2(0.09, 0.16), "colores": PETALOS, "gira": 1.4, "gravedad": 1.5, "arrastre": 1.8, "ladeo": 0.25, "aparece": Vector2(0.03, 0.6), "tapa": 1.0})
	_part(b, PLUMON, roundi(L * 2.0), 1.40, 0.02, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.18, "vel": Vector2(0.3, 1.1), "sube": Vector2(0.0, 1.2), "tam": Vector2(0.11, 0.18), "colores": PLUMAS, "gira": 0.8, "gravedad": 1.0, "arrastre": 2.0, "ladeo": 0.25, "tapa": 1.0})
	_part(b, SUAVE, roundi(L * 6.0), 0.60, 0.0, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.12, "vel": Vector2(0.0, 0.5), "tam": Vector2(0.10, 0.22), "colores": DORADOS, "titila": 0.3, "tapa": 0.1})
	# por donde pasó, brota la primavera
	var pasos := maxi(3, roundi(L / 0.55))
	for i in pasos:
		var u := (i + 0.6) / pasos
		_suelo_f(b, 1, 0.62, 2.8, d * u + 0.04, _piso(donde.call(u)), {"tarda": 0.40, "giro": _azar.randf() * TAU})
	var pu: Array[Vector3] = []
	var ti: Array[float] = []
	var s := v.cross(Vector3.UP).normalized()
	for i in _n(roundi(L * 5.0)):
		var u := (i + 0.5) / maxf(1.0, _n(roundi(L * 5.0)))
		pu.append(_piso(donde.call(u) + s * _azar.randf_range(0.08, 0.55) * (1.0 if i % 2 == 0 else -1.0)))
		ti.append(d * u + 0.04 + _azar.randf() * 0.10)
	_brotan(b, pu, ti, 2.1, Vector2(0.26, 0.46))
	for i in 4:                                               # lo que atraviesa en el camino
		var u := (i + 1.0) / 5.0
		b.avisos.append([d * u, func() -> void: mago.avisa(&"primavera", donde.call(u), null, i), false])
	b.avisos.append([d, func() -> void: _florece_ahi(a, quien), false])
	_fin(b)


## Y donde clava, se abre una flor gigante.
func _florece_ahi(a: Vector3, quien: Array) -> void:
	if mago._vale(quien[0]) and not quien[0] is Vector3: a = mago.punto(quien[0], 0.62)
	var b := _nace()
	var pi := _piso(a)
	var vida := 1.85
	for q in [[9, 0.0, 1.75, 0.0], [6, 1.0, 1.25, 0.06]]:
		var tr: Array[Transform3D] = []
		var cu: Array[Color] = []
		for i in int(q[0]):
			tr.append(Transform3D(Basis.from_scale(Vector3.ONE * float(q[2]) * _azar.randf_range(0.94, 1.06)), Vector3.ZERO))
			cu.append(Color((i + _azar.randf_range(-0.10, 0.10)) / float(q[0]) + float(q[1]) * 0.08, q[1], _azar.randf(), float(q[3]) + 0.02 * _azar.randf()))
		_muchas(b, _rejilla("petalo", 8, 12, func(u: float, w: float) -> Array: return [Vector3(u - 0.5, w, 0), Vector3.BACK, Vector2(u, w)]), tr, cu, [], _mat(S_FLOROTA, {"vida": vida}), vida, 0.0, 2 + int(q[1])).position = pi + Vector3.UP * 0.02
	_part(b, DESTELLO, 1, 0.38, 0.0, {"en": a, "tam": Vector2(4.2, 4.2), "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.94, 0.76), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_part(b, SUAVE, 1, 1.3, 0.05, {"en": pi + Vector3.UP * 0.45, "tam": Vector2(1.9, 1.9), "crece": Vector2(0.8, 1.1), "color": Color(1.0, 0.72, 0.28, 0.75), "aparece": Vector2(0.1, 0.4), "tapa": 0.0})
	_suelo_f(b, 1, 2.9, 3.6, 0.0, pi, {"tarda": 0.65, "giro": _azar.randf() * TAU})
	_suelo_f(b, 2, 3.2, 0.85, 0.02, pi, {"tarda": 0.75, "giro": _azar.randf() * TAU})
	_brotes(b, pi, 20, 1.25, 2.55, 0.16, 0.45, 2.2, Vector2(0.28, 0.50))
	_onda(b, 0, pi, 0.0, 0.62, Vector2(0.4, 2.9), Vector2(0.62, 0.12), Color(1.0, 0.80, 0.66), Color(1.0, 0.98, 0.90))
	_part(b, PETALO, 46, 1.70, 0.0, {"en": a, "aro": 0.25, "vel": Vector2(1.4, 5.4), "sube": Vector2(1.2, 5.6), "tam": Vector2(0.12, 0.22), "colores": PETALOS, "gira": 1.6, "gravedad": 3.0, "arrastre": 1.8, "ladeo": 0.30, "aparece": Vector2(0.02, 0.65), "tapa": 1.0})
	_part(b, PLUMON, 16, 1.70, 0.04, {"en": a, "aro": 0.2, "vel": Vector2(0.8, 3.0), "sube": Vector2(1.4, 4.0), "tam": Vector2(0.14, 0.24), "colores": PLUMAS, "gira": 0.9, "gravedad": 1.6, "arrastre": 1.8, "ladeo": 0.28, "tapa": 1.0})
	_part(b, CHISPA, 28, 0.65, 0.0, {"en": a, "aro": 0.10, "vel": Vector2(2.0, 6.4), "sube": Vector2(0.8, 6.0), "tam": Vector2(0.09, 0.18), "larga": 3.0, "colores": DORADOS, "gravedad": 8.0, "arrastre": 1.4, "tapa": 0.1})
	_part(b, SUAVE, 26, 1.9, 0.25, {"en": pi + Vector3.UP * 0.1, "ancho": 3.4, "hondo": 3.4, "dir": Vector3.UP, "abre": 0.25, "vel": Vector2(0.4, 1.3), "tam": Vector2(0.04, 0.08), "colores": DORADOS, "retardo": 1.2, "ladeo": 0.25, "titila": 0.4, "arrastre": 0.4, "tapa": 0.0})
	_luz(b, 0.60, 0.0, a + Vector3.UP * 0.5, Color(1.0, 0.78, 0.50), 6.0, 7.0)
	_luz(b, 1.9, 0.2, pi + Vector3.UP * 0.6, Color(1.0, 0.56, 0.36), 1.6, 4.0, 0.15)
	b.avisos.append([0.0, func() -> void:
		mago.suena(&"florota", 1.0, a)
		mago.avisa(&"primavera", a, quien[0], 99), false])
	_fin(b)


# ------------------------------------------------------------------ las matas que brotan
func _brotes(b: Dictionary, en: Vector3, n: int, r0: float, r1: float, delay: float, reparte: float, dura: float, tam: Vector2) -> void:
	var pu: Array[Vector3] = []
	var ti: Array[float] = []
	for i in _n(n):
		var an := i * 2.39996 + _azar.randf() * 0.5
		var u := (i + 0.5) / _n(n)
		pu.append(_piso(en + Vector3(sin(an), 0, cos(an)) * lerpf(r0, r1, sqrt(u))))
		ti.append(delay + reparte * u)
	_brotan(b, pu, ti, dura, tam)


func _brotan(b: Dictionary, pu: Array[Vector3], ti: Array[float], dura: float, tam: Vector2) -> void:
	if pu.is_empty(): return
	var medio := (pu[0] + pu[pu.size() - 1]) * 0.5
	var ult := 0.0
	for x in ti: ult = maxf(ult, x)
	for j in 3:
		var tr: Array[Transform3D] = []
		var cu: Array[Color] = []
		for i in pu.size():
			if i % 3 != j: continue
			tr.append(Transform3D((Basis(Vector3.UP, _azar.randf() * TAU) * Basis(Vector3.RIGHT, _azar.randf_range(-0.2, 0.2))).scaled(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), pu[i] - medio))
			cu.append(Color(ti[i], dura * _azar.randf_range(0.7, 1.0), _azar.randf(), 0.0))
		if not tr.is_empty(): _muchas(b, _suya("Brote_%d" % (j + 1)), tr, cu, [], _mat(S_COSA, {"modo": 2, "luz_c": Color(1.0, 0.94, 0.60)}), ult + dura + 0.4, 0.0, 1).position = medio


func _suelo_f(b: Dictionary, dibujo: int, radio: float, vida: float, delay: float, en: Vector3, p: Dictionary) -> void:
	var q := {"dibujo": dibujo, "radio": radio, "vida": vida, "ruido": T_RUIDO}
	q.merge(p, true)
	_malla(b, _disco_relieve(en, radio) if ground_height.is_valid() and calidad < 3 else _disco(), _mat(S_SUELO_F, q), vida, delay, en + Vector3(0, 0.022 + 0.004 * dibujo, 0), -8 + dibujo)


# ------------------------------------------------------------------ los copihues
## Se abre el número k: salta el polen y se le caen dos pétalos.
func abre(k: int) -> void:
	if not is_inside_tree() or mago == null: return
	var b := _nace()
	var es := _e()
	var p := func() -> Vector3: return mago.hueso(mago.COPIHUES[k], Vector3(0, -0.05, 0))
	_sigue(b, _part(b, DESTELLO, 1, 0.34, 0.05, {"tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.4, 1.0), "color": Color(1.0, 0.90, 0.66), "aparece": Vector2(0.08, 0.25), "tapa": 0.2}), p)
	_part(b, SUAVE, 9, 0.85, 0.05, {"en": p.call(), "aro": 0.05 * es, "vel": Vector2(0.2, 0.6), "sube": Vector2(0.0, 0.7), "tam": Vector2(0.035, 0.065) * es, "colores": DORADOS, "ladeo": 0.1, "gravedad": 0.4, "tapa": 0.2})
	_part(b, PETALO, 3, 1.1, 0.06, {"en": p.call(), "aro": 0.04 * es, "vel": Vector2(0.3, 0.8), "sube": Vector2(0.2, 0.9), "tam": Vector2(0.05, 0.08) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.6, "ladeo": 0.18, "tapa": 1.0})
	_fin(b)


func _se_llena() -> void:                                     # los ocho: la luz sube por las astas
	var b := _nace()
	var es := _e()
	for s in ["R", "L"]:
		var l: Array[Vector3] = [mago.hueso("Asta_%s_1" % s), mago.hueso("Asta_%s_2" % s), mago.hueso("Flor_%s_4" % s)]
		_part(b, SUAVE, 10, 0.50, 0.0, {"lista": l, "orden": 1.0, "retardo": 0.30, "riega": 0.03 * es, "tam": Vector2(0.24, 0.38) * es, "crece": Vector2(0.4, 1.1), "color": SAVIA, "aparece": Vector2(0.1, 0.3), "tapa": 0.0})
		_part(b, DESTELLO, 4, 0.55, 0.25, {"lista": l, "riega": 0.12 * es, "tam": Vector2(0.28, 0.48) * es, "color": NIEVE, "retardo": 0.30, "tapa": 0.2})
		_part(b, PETALO, 9, 1.3, 0.20, {"lista": l, "riega": 0.14 * es, "vel": Vector2(0.3, 1.0), "sube": Vector2(0.5, 1.6), "tam": Vector2(0.07, 0.11) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.5, "ladeo": 0.22, "retardo": 0.2, "tapa": 1.0})
	_part(b, ARO, 1, 0.45, 0.30, {"en": _cuerda(), "tam": Vector2(1.7, 1.7) * es, "crece": Vector2(0.15, 1.0), "color": ORO, "aparece": Vector2(0.02, 0.2), "tapa": 0.35})
	_luz(b, 0.7, 0.1, _cuerda(), ORO, 3.0, 4.2)
	_fin(b)


func _petalito() -> void:                                     # mientras está lleno se le va cayendo algún pétalo, y brilla el polen
	if _vivos.size() > 12: return
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso(mago.COPIHUES[_azar.randi() % 8], Vector3(0, -0.05, 0))
	_part(b, PETALO, 1, 1.9, 0.0, {"en": p, "sube": Vector2(-0.1, 0.1), "tam": Vector2(0.07, 0.10) * es, "colores": PETALOS, "gira": 0.9, "gravedad": 0.7, "ladeo": 0.35, "arrastre": 1.5, "aparece": Vector2(0.1, 0.75), "tapa": 1.0})
	_part(b, SUAVE, 3, 1.1, 0.0, {"en": p, "aro": 0.06 * es, "sube": Vector2(0.1, 0.4), "tam": Vector2(0.035, 0.060) * es, "colores": DORADOS, "ladeo": 0.15, "titila": 0.4, "tapa": 0.0})
	_fin(b)


# ------------------------------------------------------------------ ESTORNUDO: ¡achís! y se le escapa un tiro
func _polen() -> void:
	var b := _nace()
	var es := _e()
	var na := func() -> Vector3: return mago.hueso("Nariz", Vector3(0, 0, 0.06))
	var q := _part(b, SUAVE, 14, 0.85, 0.0, {"en": _cabeza(Vector3(0, 0.45, 0.25)), "ancho": 0.7 * es, "alto": 0.2 * es, "vel": Vector2(0.0, 0.2), "sube": Vector2(-0.2, 0.1), "tam": Vector2(0.035, 0.060) * es, "color": Color(1.0, 0.86, 0.30), "iman": 1.0, "retardo": 0.35, "remolino": 0.15, "aparece": Vector2(0.15, 0.9), "tapa": 0.5})
	b.hace.append([0.0, 1.2, func(_t: float) -> void: (q.material_override as ShaderMaterial).set_shader_parameter("centro", na.call())])
	_fin(b)


func _estornudo() -> void:
	var b := _nace()
	var es := _e()
	var de := _boca()
	var v := (_frente() + Vector3.DOWN * 0.45).normalized()
	_part(b, HUMO, 12, 0.60, 0.0, {"en": de, "dir": v, "abre": 0.35, "vel": Vector2(1.6, 4.8) * es, "tam": Vector2(0.18, 0.32) * es, "crece": Vector2(0.4, 1.7), "color": Color(1.0, 0.97, 0.90, 0.75), "sortea": 2.0, "arrastre": 4.0, "aparece": Vector2(0.05, 0.2), "tapa": 0.9})
	_part(b, GOTA, 16, 0.55, 0.0, {"en": de, "dir": v, "abre": 0.45, "vel": Vector2(2.0, 6.0) * es, "tam": Vector2(0.04, 0.09) * es, "color": Color(0.80, 0.95, 1.0), "gravedad": 7.0, "arrastre": 2.6, "larga": 1.4, "tapa": 0.95})
	var l: Array[Vector3] = []
	for k in 8: l.append(mago.hueso(mago.COPIHUES[k]))
	_part(b, PETALO, 26, 1.4, 0.0, {"lista": l, "riega": 0.06 * es, "dir": _frente() + Vector3.UP * 0.5, "abre": 0.8, "vel": Vector2(0.8, 3.4), "tam": Vector2(0.07, 0.12) * es, "colores": PETALOS, "gira": 1.6, "gravedad": 2.2, "arrastre": 2.4, "ladeo": 0.25, "tapa": 1.0})
	_part(b, PLUMON, 8, 1.3, 0.03, {"en": mago.hueso("Garza"), "aro": 0.12 * es, "vel": Vector2(0.6, 1.8), "sube": Vector2(0.6, 2.0), "tam": Vector2(0.09, 0.15) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 1.4, "arrastre": 2.0, "ladeo": 0.24, "tapa": 1.0})
	# la flecha que se escapa: sube, da la vuelta y se clava al lado de él
	var o := _cuerda() + Vector3.UP * 0.3 * es
	var fin := _piso(mago.global_position + _frente() * 1.25 * es + _lado() * 0.72 * es)
	var donde := func(u: float) -> Vector3: return o.lerp(fin, u) + Vector3.UP * 2.6 * es * 4.0 * u * (1.0 - u)
	_vuelo(b, donde, 0.02, 0.80, 1.0, 1.3)
	b.avisos.append([0.82, func() -> void:
		var c := _nace()
		_da(c, fin + Vector3.UP * 0.05, Vector3.UP, 0.0, 0.6)
		_fin(c)
		mago.suena(&"clava_suelo", 0.8, fin, 0.95), false])
	_fin(b)


# ------------------------------------------------------------------ lo de todos los días
func _plumitas() -> void:                                     # le pegan: vuelan plumas y pétalos
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.global_transform * Vector3(0, 0.66, 0.50)
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(1.0, 1.0) * es, "crece": Vector2(0.6, 1.1), "color": Color(1.0, 0.97, 0.90), "aparece": Vector2(0.05, 0.15), "tapa": 0.3})
	_part(b, ARO, 1, 0.26, 0.0, {"en": p, "tam": Vector2(0.90, 0.90) * es, "crece": Vector2(0.2, 1.0), "color": Color(1.0, 0.96, 0.90), "tapa": 0.6})
	_part(b, PLUMON, 7, 1.1, 0.03, {"en": mago.hueso("Garza"), "aro": 0.10 * es, "vel": Vector2(0.5, 1.5), "sube": Vector2(0.5, 1.8), "tam": Vector2(0.09, 0.15) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 1.6, "arrastre": 2.0, "ladeo": 0.22, "tapa": 1.0})
	_part(b, PETALO, 3 + mago.flores, 1.0, 0.02, {"en": _cabeza(Vector3(0, 0.45, 0.05)), "ancho": 0.6 * es, "alto": 0.3 * es, "vel": Vector2(0.3, 1.2), "sube": Vector2(0.2, 1.2), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "gira": 1.4, "gravedad": 2.2, "ladeo": 0.2, "tapa": 1.0})
	_fin(b)


func _picotazo() -> void:
	var b := _nace()
	var es := _e()
	var p := _cabeza(Vector3(0, 0.24, 0.14))
	_part(b, DESTELLO, 1, 0.18, 0.0, {"en": p, "tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.5, 1.1), "color": NIEVE, "aparece": Vector2(0.05, 0.2), "tapa": 0.3})
	_part(b, ESTRELLA, 5, 0.55, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.6, 1.5), "sube": Vector2(0.7, 1.7), "tam": Vector2(0.08, 0.13) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 3.4, "tapa": 1.0})
	_fin(b)


func _rasca() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = _piso(mago.hueso("Pezuna_R"))
	var f := -_frente() + Vector3.UP * 0.7
	_terrones(b, p + Vector3.UP * 0.04, 6, 0.0, Vector2(1.2, 2.8), Vector2.ZERO, Vector2(0.03, 0.07), 0.8, f, 0.35)
	_part(b, HUMO, 5, 0.50, 0.0, {"en": p + Vector3.UP * 0.05, "dir": f, "abre": 0.4, "vel": Vector2(0.7, 1.8), "tam": Vector2(0.14, 0.24) * es, "crece": Vector2(0.4, 1.4), "color": Color(POLVO, 0.7), "sortea": 2.0, "tapa": 0.95})
	_fin(b)


func _enojo() -> void:                                        # vapor por la nariz
	var b := _nace()
	var es := _e()
	for s in [-1.0, 1.0]:
		_part(b, HUMO, 7, 0.60, 0.0, {"en": mago.hueso("Nariz", Vector3(s * 0.03, 0, 0.03)), "dir": _lado() * s * 0.7 + _frente() * 0.8 + Vector3.DOWN * 0.35, "abre": 0.16, "vel": Vector2(1.4, 3.0) * es, "tam": Vector2(0.11, 0.19) * es, "crece": Vector2(0.3, 1.8), "color": Color(1.0, 0.96, 0.92, 0.80), "sortea": 2.0, "arrastre": 4.5, "retardo": 0.14, "tapa": 0.95})
	_fin(b)


func _miedo() -> void:
	var b := _nace()
	var es := _e()
	for s in [-1.0, 1.0]:
		_part(b, GOTA, 4, 0.55, 0.0, {"en": _cabeza(Vector3(s * 0.24, 0.20, 0.12)), "dir": _lado() * s + Vector3.UP * 0.9, "abre": 0.4, "vel": Vector2(0.9, 1.7) * es, "tam": Vector2(0.07, 0.11) * es, "color": Color(0.72, 0.92, 1.0), "gravedad": 3.6, "arrastre": 1.2, "retardo": 0.35, "larga": 1.2, "aparece": Vector2(0.1, 0.6), "tapa": 0.95})
	_fin(b)


func _pena() -> void:                                         # dos lágrimas y un pétalo que se cae
	var b := _nace()
	var es := _e()
	for s in [1.0, -1.0]:
		var o := 0.10 if s > 0.0 else 0.55
		var n := _part(b, GOTA, 1, 0.95, o, {"tam": Vector2(0.10, 0.10) * es, "color": Color(0.66, 0.88, 1.0), "crece": Vector2(0.4, 1.0), "aparece": Vector2(0.15, 0.85), "tapa": 1.0})
		b.hace.append([o, o + 0.95, func(t: float) -> void:
			var u := smoothstep(0.10, 0.55, t)
			n.global_position = _cabeza(Vector3(s * 0.150, 0.03 - 0.09 * u, 0.27 + 0.02 * u)) + Vector3.DOWN * 2.6 * maxf(0.0, t - 0.55) * maxf(0.0, t - 0.55)])
	_part(b, PETALO, 2, 1.6, 0.2, {"en": _cabeza(Vector3(0.30, 0.42, 0.05)), "aro": 0.05, "tam": Vector2(0.08, 0.10) * es, "colores": PETALOS, "gira": 0.8, "gravedad": 0.7, "ladeo": 0.3, "retardo": 0.4, "tapa": 1.0})
	_fin(b)


func _carinio() -> void:
	var b := _nace()
	var es := _e()
	_part(b, CORAZON, 6, 1.10, 0.0, {"en": _cabeza(Vector3(0, 0.30, 0.30)), "ancho": 0.6 * es, "hondo": 0.2 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.45, 0.85), "tam": Vector2(0.11, 0.19) * es, "colores": [Color(1.0, 0.36, 0.42), Color(1.0, 0.50, 0.46), Color(1.0, 0.66, 0.60)], "retardo": 0.75, "ladeo": 0.10, "gira": 0.06, "crece": Vector2(0.35, 1.05), "aparece": Vector2(0.12, 0.6), "arrastre": 0.8, "tapa": 0.95})
	_fin(b)


func _alegria() -> void:                                      # florcitas y pétalos al compás
	var b := _nace()
	var es := _e()
	_part(b, FLORCITA, 12, 1.2, 0.0, {"en": _piso(mago.global_position) + Vector3.UP * 0.1, "aro": 0.62 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(1.2, 2.6), "tam": Vector2(0.08, 0.14) * es, "colores": FLORES, "retardo": 1.1, "gira": 1.0, "gravedad": 2.2, "arrastre": 1.2, "ladeo": 0.12, "tapa": 1.0})
	_part(b, PETALO, 9, 1.3, 0.0, {"en": _cabeza(Vector3(0, 0.55, 0.05)), "ancho": 0.7 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "retardo": 1.0, "gira": 1.2, "gravedad": 1.4, "ladeo": 0.25, "tapa": 1.0})
	_fin(b)


func _triunfo() -> void:
	var b := _nace()
	var es := _e()
	var p := _cabeza(Vector3(0, 0.60, 0.05))
	for q in [[PETALO, 18, 0.09, 0.15, PETALOS], [PLUMON, 12, 0.11, 0.18, PLUMAS], [FLORCITA, 8, 0.09, 0.14, FLORES]]:
		_part(b, q[0], q[1], 1.6, 0.0, {"en": p, "aro": 0.16 * es, "vel": Vector2(0.6, 2.0) * es, "sube": Vector2(1.4, 3.4), "tam": Vector2(q[2], q[3]) * es, "colores": q[4], "gravedad": 2.6, "arrastre": 1.6, "gira": 1.2, "ladeo": 0.24, "aparece": Vector2(0.03, 0.72), "tapa": 1.0})
	_part(b, DESTELLO, 7, 0.6, 0.0, {"en": p, "aro": 0.45 * es, "alto": 0.4 * es, "tam": Vector2(0.24, 0.44) * es, "color": NIEVE, "retardo": 0.7, "tapa": 0.2})
	_fin(b)


func _saludo() -> void:                                       # como si le tiraran flores al escenario
	var b := _nace()
	var es := _e()
	_part(b, PETALO, 20, 1.7, 0.0, {"en": mago.global_position + Vector3.UP * 1.9 * es + _frente() * 0.35 * es, "ancho": 1.7 * es, "hondo": 1.7 * es, "alto": 0.4, "vel": Vector2(0.0, 0.3), "sube": Vector2(-0.4, 0.0), "tam": Vector2(0.07, 0.12) * es, "colores": PETALOS, "gravedad": 0.8, "ladeo": 0.35, "gira": 1.0, "retardo": 0.8, "aparece": Vector2(0.1, 0.8), "tapa": 1.0})
	_part(b, DESTELLO, 6, 0.6, 0.1, {"en": _cabeza(), "aro": 0.6 * es, "alto": 0.5 * es, "tam": Vector2(0.20, 0.36) * es, "color": NIEVE, "retardo": 0.8, "tapa": 0.2})
	_fin(b)


func _suenio() -> void:
	var b := _nace()
	var es := _e()
	_part(b, ZETA, 3, 1.50, 0.0, {"en": _cabeza(Vector3(-0.10, 0.24, 0.36)), "dir": Vector3(0.30, 1.0, 0.05), "abre": 0.10, "vel": Vector2(0.42, 0.52), "tam": Vector2(0.09, 0.15) * es, "color": Color(1.0, 0.99, 0.94), "retardo": 0.9, "orden": 1.0, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "arrastre": 0.4, "aparece": Vector2(0.15, 0.5), "tapa": 1.0})
	_fin(b)


func _recoge() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("G_Pico", Vector3(0, 0, 0.12))
	var q := _part(b, SUAVE, 12, 0.40, 0.0, {"en": p, "aro": 0.30 * es, "vel": Vector2(-0.2, 0.2), "sube": Vector2(0.3, 0.9), "tam": Vector2(0.06, 0.12) * es, "colores": DORADOS, "iman": 1.0, "remolino": 0.4, "retardo": 0.08, "aparece": Vector2(0.1, 0.85), "tapa": 0.2})
	b.hace.append([0.0, 0.5, func(_t: float) -> void: (q.material_override as ShaderMaterial).set_shader_parameter("centro", mago.hueso("G_Pico", Vector3(0, 0, 0.12)))])
	_part(b, DESTELLO, 1, 0.24, 0.02, {"en": p, "tam": Vector2(0.50, 0.50) * es, "crece": Vector2(0.4, 1.0), "color": NIEVE, "aparece": Vector2(0.2, 0.3), "tapa": 0.2})
	_fin(b)


func _polvareda() -> void:                                    # se deja caer
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 18, 0.80, 0.0, {"en": p + Vector3.UP * 0.06, "aro": 0.55 * es, "vel": Vector2(1.0, 2.4) * es, "sube": Vector2(0.1, 0.7), "tam": Vector2(0.24, 0.42) * es, "crece": Vector2(0.5, 1.5), "color": Color(POLVO, 0.80), "sortea": 2.0, "tapa": 0.95})
	_onda(b, 0, p, 0.0, 0.48, Vector2(0.5, 1.6) * es, Vector2(0.32, 0.08) * es, POLVO, Color(1, 0.99, 0.94))
	_part(b, PETALO, 16, 1.7, 0.0, {"en": _cabeza(Vector3(0, 0.40, 0.05)), "aro": 0.35 * es, "vel": Vector2(0.4, 1.5), "sube": Vector2(0.8, 2.2), "tam": Vector2(0.07, 0.12) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.6, "ladeo": 0.3, "tapa": 1.0})
	_part(b, PASTO, 9, 0.8, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.5 * es, "vel": Vector2(0.5, 1.4), "sube": Vector2(0.9, 2.0), "tam": Vector2(0.07, 0.12) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_fin(b)
