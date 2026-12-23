extends "res://juego3d/mascotas/zarpamiel/efectos/zarpamiel_vfx.gd"
## Los tiros de Saeta, los golpes de Astarco y las cosas de los polluelos: lo que se ve. Usa las mismas piezas que Cromante y Zarpamiel (estallidos que nacen en el mundo
## y se animan solos) y suma lo suyo: la flecha de pluma, la lluvia, la marca, la enredadera, la savia de las astas y la primavera que brota por donde pasa el tiro grande.
## Sin daño, sin empujes y sin reglas de combate: cuando algo llega le avisa a él (avisa) y el juego decide.
##
##     fx.efecto(&"flecha")      # los nombres están en eventos.gd; los pide astarco.gd a tiempo con cada animación
const S_COSA := preload("cosa.gdshader")
const S_SUELO_F := preload("suelo_flor.gdshader")
const S_MIRA := preload("mira.gdshader")
const S_ESPIRAL := preload("espiral.gdshader")
const S_FLOROTA := preload("florota.gdshader")
const S_RASTRO := preload("rastro.gdshader")
const S_LAZO := preload("enredadera.gdshader")
const DIBUJOS_A := preload("dibujitos.png")
const FORMAS_A := preload("formas.glb")
# los dibujitos que cambian
const PLUMON := 6
const PETALO := 7
const NOTA := 10
const PLUMA := 14
const FLORCITA := 15

const ORO := Color(1.0, 0.74, 0.26)
const SAVIA := Color(1.0, 0.60, 0.12)
const NIEVE := Color(1.0, 0.98, 0.92)
const CORAL := Color(1.0, 0.36, 0.28)
const BROTE := Color(0.62, 0.94, 0.30)
const PLUMAS: Array[Color] = [Color(1, 1, 1), Color(0.92, 0.96, 1.0), Color(1.0, 0.95, 0.86)]
const PLUMAS_ALA: Array[Color] = [Color(0.36, 0.52, 0.78), Color(0.56, 0.72, 0.92), Color(0.92, 0.96, 1.0)]
const PETALOS: Array[Color] = [Color(1.0, 0.36, 0.30), Color(1.0, 0.22, 0.24), Color(1.0, 0.54, 0.46), Color(1.0, 0.40, 0.34)]
const FLORES: Array[Color] = [Color(1.0, 0.42, 0.36), Color(1.0, 0.76, 0.78), Color(1.0, 0.92, 0.70), Color(0.74, 0.58, 1.0)]
const NOTAS: Array[Color] = [Color(1.0, 0.86, 0.34), Color(1.0, 0.62, 0.50), Color(1.0, 0.97, 0.86)]
const VERDORES: Array[Color] = [Color(0.62, 0.94, 0.30), Color(0.86, 1.0, 0.46), Color(1.0, 0.90, 0.40)]
const LARGO := 0.574                                        # cuánto mide la flecha que tiene en la cuerda
const RAPIDEZ := 18.0                                       # bloques por segundo
const VIGA: Array[Vector3] = [Vector3(0.050, 0.168, 0.038), Vector3(0.099, 0.288, -0.007), Vector3(0.211, 0.456, -0.055), Vector3(0.353, 0.616, -0.032), Vector3(0.446, 0.765, 0.077), Vector3(0.461, 0.900, 0.201), Vector3(0.434, 0.991, 0.274)]      # por dónde sube el asta derecha, desde la cabeza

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
func _g() -> float: return _e() * 1.45                      # él es grande: el polvo de sus patas y lo que le sale del cuerpo también
func _boca() -> Vector3: return mago.hueso("Nariz", Vector3(0, -0.05, 0.02))
func _nariz() -> Vector3: return mago.hueso("Nariz", Vector3(0, 0, 0.02))
func _cabeza(mas := Vector3(0, 0.30, 0.05)) -> Vector3: return mago.hueso("Cabeza", mas)
func _ella_cabeza(mas := Vector3(0, 0.12, 0.0)) -> Vector3: return mago.hueso("G_Cabeza", mas)
func _pico_ella() -> Vector3: return mago.hueso("G_Pico", Vector3(0, 0, 0.17))
func _pollo(k: int, mas := Vector3(0, 0.06, 0)) -> Vector3: return mago.hueso("Pollo_%d_C" % k, mas)
func _nido(mas := Vector3(0, 0.08, 0)) -> Vector3: return mago.hueso("Nido", mas)
func _blanco(alto := 0.60) -> Vector3: return mago.punto(mago.enemigo, alto)
func _cuerda() -> Vector3: return mago.hueso("Cuerda")
func _punta_flecha() -> Vector3: return mago.hueso("Flecha", Vector3(0, 0, 0.50))


## Un punto del asta: u de 0 (la frente) a 1 (la punta más alta). lado: 1 la derecha, -1 la izquierda.
func _asta(u: float, lado: float) -> Vector3: return mago.hueso("Cabeza", _en(VIGA, u) * Vector3(lado, 1, 1))


# ------------------------------------------------------------------ la flecha: vuela, deja un hilo de luz y va soltando plumón
## donde(u) da el lugar de la punta, u de 0 a 1. queda: cuánto se queda clavada, temblando.
func _vuelo(b: Dictionary, donde: Callable, t0: float, dura: float, gr: float, queda := 0.0, color := SAVIA) -> void:
	var es := _e()
	var m := _mat(S_COSA, {"modo": 0, "brillo": 0.9, "luz_c": color.lerp(ORO, 0.4)})
	var n := _malla(b, _suya("Pluma_Flecha"), m, dura + queda, t0, Vector3.ZERO, 3)
	var L := LARGO * es * (0.95 + 0.30 * gr)
	b.hace.append([t0, t0 + dura + queda, func(t: float) -> void:
		var u := clampf(t / dura, 0.0, 1.0)
		var p: Vector3 = donde.call(u)
		var v: Vector3 = ((donde.call(minf(u + 0.03, 1.0)) as Vector3) - (donde.call(minf(u + 0.03, 1.0) - 0.06) as Vector3)).normalized()
		var q := maxf(t - dura, 0.0)
		var ba := Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, 0.24 * exp(-q * 8.0) * sin(q * 46.0)) * Basis(Vector3.BACK, minf(t, dura) * 19.0)
		n.global_transform = Transform3D(ba.scaled(Vector3.ONE * L * (1.0 - smoothstep(queda - 0.25, queda, q) if queda > 0.0 else 1.0)), p)
		m.set_shader_parameter("brillo", 0.9 if t < dura else 1.2 * exp(-q * 6.0))])
	_rastro(b, donde, t0, dura, 0.24 * gr * es, 0.17, color)
	var ca: Array[Vector3] = []
	for i in 11: ca.append(donde.call(i / 10.0))
	_part(b, PLUMON, maxi(2, roundi(dura * 14.0 * gr)), 1.15, t0 + 0.02, {"lista": ca, "orden": 1.0, "retardo": dura, "riega": 0.06 * es, "vel": Vector2(0.1, 0.45), "sube": Vector2(-0.1, 0.5), "tam": Vector2(0.09, 0.16) * es, "colores": PLUMAS, "gira": 0.5, "gravedad": 0.9, "arrastre": 2.4, "ladeo": 0.24, "aparece": Vector2(0.06, 0.6), "tapa": 1.0})
	_part(b, SUAVE, maxi(3, roundi(dura * 34.0 * gr)), 0.40, t0, {"lista": ca, "orden": 1.0, "retardo": dura, "riega": 0.05 * es, "vel": Vector2(0.0, 0.25), "tam": Vector2(0.05, 0.10) * es, "colores": DORADOS if color == SAVIA else VERDORES, "titila": 0.3, "tapa": 0.1})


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


## La cinta de luz que deja algo que se mueve con él (una punta de las astas, una pezuña): por donde pasó de verdad.
func _cola_luz(b: Dictionary, donde: Callable, delay: float, dura: float, ancho: float, memoria: float, color: Color) -> void:
	var m := _mat(S_RASTRO, {"ancho": ancho, "color": color})
	var n := _malla(b, _cinta(), m, dura + memoria, delay, Vector3.ZERO, 8)
	n.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
	var pu: Array = []
	b.hace.append([delay, delay + dura + memoria, func(t: float) -> void:
		if t <= dura: pu.push_front([donde.call(), t])
		while pu.size() > 2 and t - float(pu.back()[1]) > memoria: pu.pop_back()
		if pu.size() < 2:
			m.set_shader_parameter("fuerza", 0.0)
			return
		var v := PackedVector3Array()
		for i in 12: v.append(pu[mini(roundi(i * (pu.size() - 1) / 11.0), pu.size() - 1)][0])
		m.set_shader_parameter("p", v)
		m.set_shader_parameter("fuerza", 0.9 * smoothstep(0.0, 0.05, t) * (1.0 - smoothstep(dura, dura + memoria, t)))])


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
	var alto := 0.022 * de.distance_to(a)
	var s := (a - de).cross(Vector3.UP).normalized() * lado
	return func(u: float) -> Vector3:
		if mago._vale(quien[0]) and not quien[0] is Vector3: lugar[0] = mago.punto(quien[0], 0.60)
		return de.lerp(lugar[0], u) + Vector3.UP * (alto * 4.0 * u * (1.0 - u) + 0.35 * absf(lado) * sin(PI * u)) + s * sin(PI * pow(maxf(u, 0.0), 0.75))


func _suelta(b: Dictionary, de: Vector3, v: Vector3, gr: float) -> void:      # el golpe de la cuerda
	var es := _e()
	_part(b, ARO, 1, 0.22, 0.0, {"en": de + v * 0.40 * es, "tam": Vector2(0.70, 0.70) * es * gr, "crece": Vector2(0.25, 1.0), "color": ORO, "aparece": Vector2(0.02, 0.2), "tapa": 0.4})
	_part(b, CHISPA, roundi(8 * gr), 0.22, 0.0, {"en": de + v * 0.2 * es, "ancho": 0.25 * es, "alto": 0.6 * es, "dir": v, "abre": 0.10, "vel": Vector2(2.5, 6.0), "tam": Vector2(0.08, 0.15) * es, "larga": 3.4, "color": NIEVE, "tapa": 0.4, "retardo": 0.03})
	_part(b, PLUMON, roundi(3 * gr), 1.0, 0.0, {"en": mago.hueso("G_Mano_R"), "aro": 0.10 * es, "vel": Vector2(0.3, 0.9), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.09, 0.14) * es, "colores": PLUMAS, "gira": 0.7, "gravedad": 1.3, "arrastre": 2.0, "ladeo": 0.2, "tapa": 1.0})


# ------------------------------------------------------------------ FLECHA (el ataque básico), el tiro en el aire del BRINCO y el de la MARCA
func _flecha() -> void: _tiro(&"flecha", 1.0)
func _brinco() -> void: _tiro(&"brinco", 1.35)
func _marca_tiro() -> void: _tiro(&"marca", 1.10)


func _tiro(ataque: StringName, gr: float) -> void:
	var b := _nace()
	var es := _e()
	var quien := _a_quien()
	var a := _blanco(0.60)
	var cu := _cuerda()
	var v := (a - cu).normalized()
	var de := cu + v * LARGO * es
	var d := clampf(de.distance_to(a) / RAPIDEZ, 0.07, 0.62)
	var marcado: bool = mago.esta_marcado(quien[0]) and ataque != &"marca"
	if marcado:
		gr *= 1.25
		d *= 1.12
	var donde := _camino(quien, de, a, (1.0 if _azar.randf() < 0.5 else -1.0) * minf(1.1, de.distance_to(a) * 0.20) if marcado else 0.0)
	_suelta(b, cu, v, gr)
	_vuelo(b, donde, 0.0, d, gr, 0.0, CORAL if ataque == &"marca" else SAVIA)
	b.avisos.append([d, func() -> void:
		var p: Vector3 = donde.call(1.0)
		var c := _nace()
		_da(c, p, v, 0.0, gr)
		if marcado:
			_mira_t = Time.get_ticks_msec() * 0.001
			_part(c, ESTRELLA, 6, 0.70, 0.0, {"en": p, "aro": 0.06, "vel": Vector2(1.0, 2.4), "sube": Vector2(1.0, 2.6), "tam": Vector2(0.09, 0.15), "colores": DORADOS, "gira": 1.2, "gravedad": 4.0, "tapa": 1.0})
		_fin(c)
		if ataque == &"marca": _huella(quien)
		mago.suena(&"marca" if ataque == &"marca" else &"clava", 0.80 if ataque == &"marca" else (0.60 if ataque == &"flecha" else 0.90), p, 1.0 if ataque == &"marca" else randf_range(0.94, 1.08))
		mago.avisa(ataque, p, quien[0]), false])
	_fin(b)


func _brinco_salta() -> void:                                 # donde estaba parado quedan polvo, pasto y pétalos
	var b := _nace()
	var es := _g()
	var p := _piso(mago.global_position)
	_polvo(b, p, 14, 0.0, 1.2 * es)
	_onda(b, 0, p, 0.0, 0.40, Vector2(0.3, 1.25) * es, Vector2(0.30, 0.06) * es, POLVO, Color(1, 0.99, 0.94))
	_part(b, PASTO, 14, 0.80, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.40 * es, "vel": Vector2(0.8, 1.9), "sube": Vector2(1.2, 2.8), "tam": Vector2(0.08, 0.14) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "arrastre": 1.4, "tapa": 1.0})
	_part(b, PETALO, 12, 1.0, 0.03, {"en": _nido(), "aro": 0.25 * es, "vel": Vector2(0.4, 1.2), "sube": Vector2(0.8, 2.0), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 2.0, "ladeo": 0.2, "tapa": 1.0})
	_part(b, CHISPA, 12, 0.30, 0.02, {"en": p + Vector3.UP * 0.6 * es, "ancho": 0.7 * es, "alto": 0.9 * es, "dir": _frente() + Vector3.DOWN * 0.5, "abre": 0.06, "vel": Vector2(1.5, 3.4), "tam": Vector2(0.10, 0.18) * es, "larga": 3.4, "color": Color(1, 1, 1, 0.7), "tapa": 0.6})
	_fin(b)


# ------------------------------------------------------------------ ABANICO: tres plumas en la misma cuerda
func _abanico_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	for s in [-1.0, 1.0]:
		var m := _mat(S_COSA, {"modo": 0, "brillo": 0.5})
		var n := _malla(b, _suya("Pluma_Flecha"), m, 0.48, 0.0, Vector3.ZERO, 3)
		b.hace.append([0.0, 0.48, func(t: float) -> void:
			var k := smoothstep(0.02, 0.28, t)
			var h: Transform3D = mago.esqueleto.global_transform * mago.esqueleto.get_bone_global_pose(mago._h["Flecha"])
			var l: float = LARGO / float(mago.TALLA)
			n.global_transform = h * Transform3D(Basis(Vector3.UP, 0.27 * s * k), Vector3.ZERO) * Transform3D(Basis.from_scale(Vector3.ONE * l), Vector3(0, 0, l))
			m.set_shader_parameter("brillo", 0.4 + 0.9 * k)])
	_junta(b, 14, 0.05, 0.22, 1.0, DORADOS)
	_sigue(b, _part(b, DESTELLO, 1, 0.24, 0.26, {"tam": Vector2(0.80, 0.80) * _e(), "crece": Vector2(0.3, 1.0), "color": NIEVE, "aparece": Vector2(0.4, 0.6), "tapa": 0.2}), _punta_flecha)
	_fin(b)


## Lucecitas que vienen de alrededor y se meten en la punta de la flecha.
func _junta(b: Dictionary, n: int, delay: float, reparte: float, gr: float, colores: Array[Color]) -> void:
	var es := _e() * gr
	_sigue(b, _part(b, SUAVE, n, 0.36, delay, {"aro": 0.60 * es, "alto": 0.6 * es, "tam": Vector2(0.06, 0.12) * es, "colores": colores, "iman": 1.0, "retardo": reparte, "remolino": 0.35, "aparece": Vector2(0.2, 0.9), "crece": Vector2(1.0, 0.4), "tapa": 0.1}), _punta_flecha, true)


func _abanico() -> void:
	var b := _nace()
	var es := _e()
	var cu := _cuerda()
	var a := _blanco(0.60)
	var f := a - cu
	var otros := _los_otros(2)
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


## Los demás enemigos a mano, sin contar al principal.
func _los_otros(cuantos_: int) -> Array:
	var l: Array = []
	for q in mago.otros:
		if mago._vale(q) and l.size() < cuantos_ and not (q is Node3D and mago.enemigo is Node3D and q == mago.enemigo): l.append(q)
	return l


# ------------------------------------------------------------------ LLUVIA: ella salta del nido, una sube y caen muchas
func _lluvia_salta() -> void:
	var b := _nace()
	var es := _g()
	var p := _nido()
	_part(b, ARO, 1, 0.30, 0.0, {"en": p + Vector3.UP * 0.15, "tam": Vector2(1.3, 1.3) * es, "crece": Vector2(0.2, 1.0), "color": Color(1, 1, 1, 0.8), "aparece": Vector2(0.02, 0.2), "tapa": 0.5})
	_part(b, PLUMON, 9, 1.2, 0.0, {"en": p, "aro": 0.16 * es, "vel": Vector2(0.5, 1.4), "sube": Vector2(0.4, 1.8), "tam": Vector2(0.08, 0.13) * es, "colores": PLUMAS, "gira": 0.8, "gravedad": 1.4, "arrastre": 2.0, "ladeo": 0.24, "tapa": 1.0})
	_part(b, CHISPA, 9, 0.28, 0.0, {"en": p, "ancho": 0.5 * es, "hondo": 0.4 * es, "dir": Vector3.UP, "abre": 0.05, "vel": Vector2(2.0, 4.4), "tam": Vector2(0.08, 0.14) * es, "larga": 3.4, "color": Color(1, 1, 1, 0.7), "tapa": 0.6})
	_fin(b)


func _lluvia_marca() -> void:
	var b := _nace()
	b["rayo"] = true
	_llueve = _piso(mago._cerca)
	_suelo_f(b, 0, 1.95, 2.35, 0.0, _llueve, {"tarda": 1.18, "giro": _azar.randf() * TAU})
	_junta(b, 14, 0.08, 0.30, 1.0, DORADOS)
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
	var n := _n(24)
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
		tr.append(Transform3D(ba.scaled(Vector3.ONE * _azar.randf_range(0.60, 0.76)), p - _llueve + d * 0.07))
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
func _senala() -> void:                                       # lo señala con el ala: unas rayitas desde la punta
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("G_Mano_R", Vector3(0, 0, 0.12))
	var v := (_blanco(0.7) - p).normalized()
	_part(b, CHISPA, 7, 0.34, 0.0, {"en": p, "dir": v, "abre": 0.22, "vel": Vector2(1.6, 3.6), "tam": Vector2(0.09, 0.15) * es, "larga": 2.8, "colores": DORADOS, "arrastre": 2.0, "tapa": 0.3})
	_part(b, DESTELLO, 1, 0.24, 0.0, {"en": p, "tam": Vector2(0.55, 0.55) * es, "crece": Vector2(0.4, 1.0), "color": NIEVE, "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
	_fin(b)


func _marca_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	_junta(b, 12, 0.0, 0.22, 0.9, PETALOS)
	_sigue(b, _part(b, FLORCITA, 1, 0.40, 0.04, {"tam": Vector2(0.20, 0.20) * es, "crece": Vector2(0.2, 1.0), "color": CORAL, "gira": 0.4, "aparece": Vector2(0.15, 0.92), "tapa": 1.0}), _punta_flecha)
	_fin(b)


func _huella(quien: Array) -> void:
	var b := _nace()
	var a: Vector3 = mago.punto(quien[0], 0.95)
	_part(b, ESTRELLA, 6, 0.70, 0.0, {"en": a, "aro": 0.05, "vel": Vector2(0.8, 2.0), "sube": Vector2(0.8, 2.2), "tam": Vector2(0.08, 0.14), "colores": DORADOS, "gira": 1.2, "gravedad": 3.6, "tapa": 1.0})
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
	_fin(b)


# ------------------------------------------------------------------ RAICES: la flecha pesada. Donde da, brota una enredadera que lo abraza y no lo suelta
func _raices_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _g()
	var pi := _piso(mago.global_position)
	_brotes(b, pi, 9, 0.45 * es, 1.05 * es, 0.10, 0.80, 1.5, Vector2(0.16, 0.28) * es)
	for k in 3:                                               # tensa en tres tirones: tres aros que se cierran en la punta
		var t: float = [0.10, 0.40, 0.66][k]
		_sigue(b, _part(b, ARO, 1, 0.24, t, {"tam": Vector2(0.95, 0.95) * _e() * (1.0 + 0.25 * k), "crece": Vector2(1.0, 0.12), "color": [BROTE, ORO, BROTE][k], "aparece": Vector2(0.10, 0.75), "tapa": 0.35}), _punta_flecha)
		_sigue(b, _part(b, DESTELLO, 1, 0.20, t + 0.20, {"tam": Vector2(0.55, 0.55) * _e() * (1.0 + 0.35 * k), "crece": Vector2(0.4, 1.0), "color": Color(0.92, 1.0, 0.66), "aparece": Vector2(0.05, 0.2), "tapa": 0.2}), _punta_flecha)
	# la fuerza sube del suelo por las patas, el cuello y las astas, hasta la flecha
	for s in [1.0, -1.0]:
		var l: Array[Vector3] = [mago.hueso("Pezuna_R" if s > 0.0 else "Pezuna_L"), mago.hueso("Pecho", Vector3(0.14 * s, -0.10, 0.15)), mago.hueso("Cuello_2", Vector3(0.10 * s, 0, 0)), _asta(0.0, s), _asta(0.5, s), _asta(1.0, s)]
		_part(b, SUAVE, 16, 0.42, 0.06, {"lista": l, "orden": 1.0, "retardo": 0.62, "riega": 0.04 * es, "sube": Vector2(0.2, 0.6), "tam": Vector2(0.09, 0.17) * es, "colores": VERDORES, "aparece": Vector2(0.15, 0.4), "tapa": 0.1})
	_junta(b, 26, 0.10, 0.62, 1.3, VERDORES)
	_fin(b)


func _raices() -> void:
	for q in _vivos: q.erase("rayo")
	var b := _nace()
	var es := _e()
	var quien := _a_quien()
	var a := _blanco(0.55)
	var cu := _cuerda()
	var v := (a - cu).normalized()
	var de := cu + v * LARGO * es
	var L := de.distance_to(a)
	var d := clampf(L / 22.0, 0.08, 0.55)
	var donde := _camino(quien, de, a)
	_suelta(b, cu, v, 2.0)
	_part(b, DESTELLO, 1, 0.28, 0.0, {"en": de, "tam": Vector2(1.9, 1.9) * es, "crece": Vector2(0.4, 1.1), "color": Color(0.94, 1.0, 0.72), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_vuelo(b, donde, 0.0, d, 1.9, 0.0, BROTE)
	for i in 2:                                               # dos zarcillos que se le enroscan mientras vuela
		var c := _malla(b, _tira(), _mat(S_ESPIRAL, {"a": de, "b": a, "dura": d, "radio": 0.17, "vueltas": L * 0.55, "fase": PI * i, "ancho": 0.10, "dentro": 5.0, "color": Color(0.36, 0.80, 0.22), "claro": Color(0.92, 1.0, 0.60)}), d + 0.7, 0.0, Vector3.ZERO, 7)
		c.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
	_retroceso(b, 1.0)
	for q in _los_otros(6):                                   # a los que atraviesa en el camino
		var p: Vector3 = mago.punto(q, 0.55)
		var u := clampf((p - de).dot(v) / maxf(L, 0.1), 0.0, 1.0)
		if u > 0.05 and u < 0.95 and (de.lerp(a, u) - p).length() < 0.8:
			var otro := [q]
			b.avisos.append([d * u, func() -> void:
				var c := _nace()
				_da(c, p, v, 0.0, 1.0)
				_fin(c)
				mago.suena(&"clava", 0.7, p)
				mago.avisa(&"raices", p, otro[0], 1), false])
	b.avisos.append([d, func() -> void:
		var p: Vector3 = donde.call(1.0)
		var c := _nace()
		_da(c, p, v, 0.0, 1.7)
		_fin(c)
		mago.suena(&"clava", 1.0, p, 0.78)
		mago.suena(&"enreda", 0.95, p)
		_enreda(_piso(p), quien)
		mago.avisa(&"raices", p, quien[0]), false])
	_fin(b)


## La enredadera: cinco tallos que salen del suelo, se le enroscan y florecen. Al final se secan solos.
func _enreda(en: Vector3, quien: Array) -> void:
	var b := _nace()
	var dura: float = mago.dura_raices
	var bulto: float = mago.bulto
	var lugar := [en]
	var pies := func() -> Vector3:
		if mago._vale(quien[0]) and not quien[0] is Vector3: lugar[0] = _piso(mago.punto(quien[0], 0.0))
		return lugar[0]
	_suelo_f(b, 1, 1.35 * bulto, dura + 0.5, 0.0, en, {"tarda": 0.45, "giro": _azar.randf() * TAU})
	_onda(b, 0, en, 0.0, 0.40, Vector2(0.3, 1.3) * bulto, Vector2(0.30, 0.06), Color(0.80, 0.94, 0.52), Color(1.0, 1.0, 0.86))
	_terrones(b, en + Vector3.UP * 0.04, 9, 0.0, Vector2(0.7, 1.8), Vector2(1.2, 2.8), Vector2(0.03, 0.07), 0.9)
	var tallos := 5 if calidad < 2 else 3
	var flores: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in tallos:
		var fase := TAU * i / tallos + _azar.randf() * 0.4
		var vue := (0.95 + 0.35 * _azar.randf()) * (1.0 if i % 2 == 0 else -1.0)
		var al := (0.62 + 0.36 * _azar.randf()) * bulto
		var tarda := 0.34 + 0.05 * i
		var ra := 0.30 * bulto * (0.95 + 0.14 * (i % 3))
		var m := _mat(S_LAZO, {"vida": dura, "tarda": tarda, "radio": ra, "lejos": 0.72 * bulto, "alto": al, "vueltas": vue, "fase": fase, "grueso": 0.038 * sqrt(bulto)})
		var n := _malla(b, _tubo_lazo(), m, dura, 0.02 * i, en, 2)
		n.custom_aabb = AABB(Vector3(-2, -0.5, -2) * bulto, Vector3(4, 3, 4) * bulto)
		b.hace.append([0.02 * i, 0.02 * i + dura, func(_t: float) -> void: n.global_position = pies.call()])
		for k in 3:                                           # hojas y copihues a lo largo del tallo
			var u: float = [0.46, 0.68, 0.90][k] + _azar.randf_range(-0.05, 0.05)
			var g := fase + u * vue * TAU
			var r := ra * (1.0 - 0.16 * smoothstep(0.65, 1.0, u))
			var fuera := Vector3(sin(g), 0.55, cos(g)).normalized()
			var ba := Basis(Quaternion(Vector3.UP, fuera)) * Basis(Vector3.UP, _azar.randf() * TAU)
			flores.append(Transform3D(ba.scaled(Vector3.ONE * _azar.randf_range(0.15, 0.23) * bulto), Vector3(sin(g) * r, al * pow(u, 1.15), cos(g) * r)))
			cu.append(Color(0.02 * i + tarda * (1.0 - sqrt(maxf(0.0, 1.0 - u))) + 0.03, dura - 0.55 - 0.3 * _azar.randf(), _azar.randf(), 0.0))
	for j in 3:
		var tr: Array[Transform3D] = []
		var cc: Array[Color] = []
		for i in flores.size():
			if i % 3 == j:
				tr.append(flores[i])
				cc.append(cu[i])
		var ma := _muchas(b, _suya("Brote_%d" % (j + 1)), tr, cc, [], _mat(S_COSA, {"modo": 2, "luz_c": Color(1.0, 0.94, 0.60)}), dura + 0.3, 0.0, 3)
		b.hace.append([0.0, dura + 0.3, func(_t: float) -> void: ma.global_position = pies.call()])
	_part(b, PASTO, 16, 0.85, 0.0, {"en": en + Vector3.UP * 0.05, "aro": 0.45 * bulto, "vel": Vector2(0.5, 1.4), "sube": Vector2(1.4, 3.2), "tam": Vector2(0.09, 0.15), "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "retardo": 0.12, "tapa": 1.0})
	_part(b, SUAVE, 18, 0.9, 0.05, {"en": en + Vector3.UP * 0.1, "aro": 0.42 * bulto, "alto": 0.2, "sube": Vector2(0.6, 1.6), "tam": Vector2(0.06, 0.12), "colores": VERDORES, "retardo": 0.30, "remolino": 0.5, "titila": 0.3, "tapa": 0.05})
	_part(b, PETALO, 12, 1.4, dura - 0.45, {"en": en + Vector3.UP * 0.5 * bulto, "aro": 0.30 * bulto, "alto": 0.6 * bulto, "vel": Vector2(0.2, 0.8), "sube": Vector2(0.1, 0.9), "tam": Vector2(0.08, 0.13), "colores": PETALOS, "gira": 1.0, "gravedad": 1.4, "ladeo": 0.25, "retardo": 0.2, "tapa": 1.0})
	_luz(b, 0.5, 0.0, en + Vector3.UP * 0.5, Color(0.80, 1.0, 0.46), 2.6, 3.4)
	_fin(b)


static func _tubo_lazo() -> Mesh: return _rejilla("tubo_lazo", 9, 72, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), cos(u * TAU), w), Vector3(sin(u * TAU), cos(u * TAU), 0), Vector2(u, w)])
static func _tira() -> Mesh: return _rejilla("espiral", 90, 1, func(u: float, w: float) -> Array: return [Vector3(w - 0.5, 0, u), Vector3.UP, Vector2(u, w)])


## El tiro los empuja a los dos para atrás: polvo y pasto desde las cuatro patas.
func _retroceso(b: Dictionary, gr: float) -> void:
	var es := _g()
	for h in ["Pezuna_R", "Pezuna_L", "Pata_R", "Pata_L"]:
		var p := _piso(mago.hueso(h))
		_part(b, HUMO, 4, 0.55, 0.02, {"en": p + Vector3.UP * 0.05, "dir": -_frente() + Vector3.UP * 0.35, "abre": 0.35, "vel": Vector2(0.7, 2.0) * gr, "tam": Vector2(0.18, 0.30) * es, "crece": Vector2(0.5, 1.5), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})
		_part(b, PASTO, 3, 0.70, 0.02, {"en": p + Vector3.UP * 0.04, "dir": -_frente() + Vector3.UP * 0.9, "abre": 0.4, "vel": Vector2(1.0, 2.6) * gr, "tam": Vector2(0.07, 0.12) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})


# ------------------------------------------------------------------ COZ: al que se le puso atrás
func _coz() -> void:
	var b := _nace()
	var es := _g()
	var p: Vector3 = (mago.hueso("Pata_R") + mago.hueso("Pata_L")) * 0.5
	var v := (-_frente() + Vector3.UP * 0.35).normalized()
	var quien := _a_quien()
	for h in ["Pata_R", "Pata_L"]: _cola_luz(b, func() -> Vector3: return mago.hueso(h), 0.0, 0.20, 0.16 * es, 0.16, Color(1.0, 0.86, 0.56))
	p += v * 0.30 * es
	_part(b, DESTELLO, 1, 0.26, 0.03, {"en": p, "tam": Vector2(1.5, 1.5) * es, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.95, 0.80), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	for i in 2: _part(b, ARO, 1, 0.32, 0.03 + 0.05 * i, {"en": p + v * 0.25 * i, "tam": Vector2(1.35, 1.35) * es * (1.0 - 0.25 * i), "crece": Vector2(0.15, 1.0), "color": [ORO, NIEVE][i], "aparece": Vector2(0.02, 0.2), "tapa": 0.5})
	_part(b, ESTRELLA, 7, 0.80, 0.03, {"en": p, "dir": v, "abre": 0.75, "vel": Vector2(1.6, 4.2), "tam": Vector2(0.08, 0.14) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 5.0, "tapa": 1.0})
	_part(b, CHISPA, 18, 0.40, 0.03, {"en": p, "dir": v, "abre": 0.60, "vel": Vector2(2.4, 6.6), "tam": Vector2(0.07, 0.13) * es, "larga": 3.0, "colores": DORADOS, "gravedad": 5.0, "arrastre": 2.0, "tapa": 0.2})
	_part(b, HUMO, 10, 0.55, 0.03, {"en": p, "aro": 0.12, "vel": Vector2(0.9, 2.4), "sube": Vector2(-0.4, 1.0), "tam": Vector2(0.20, 0.34) * es, "crece": Vector2(0.4, 1.4), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})
	_part(b, PASTO, 10, 0.8, 0.0, {"en": _piso(p), "aro": 0.2, "vel": Vector2(0.4, 1.2), "sube": Vector2(1.4, 3.0), "tam": Vector2(0.07, 0.12) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_luz(b, 0.30, 0.03, p, ORO, 2.6, 3.6)
	b.avisos.append([0.03, func() -> void:
		mago.suena(&"coz", 1.0, p)
		mago.avisa(&"coz", p, quien[0]), false])
	_fin(b)


# ------------------------------------------------------------------ EMBESTIDA: las astas encendidas por delante
func _embestida_junta() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _g()
	for s in [1.0, -1.0]:
		var l: Array[Vector3] = []
		for i in 7: l.append(_asta(i / 6.0, s))
		_part(b, SUAVE, 12, 0.40, 0.10, {"lista": l, "orden": 1.0, "retardo": 0.36, "riega": 0.03 * es, "tam": Vector2(0.12, 0.22) * es, "colores": DORADOS, "crece": Vector2(0.4, 1.1), "aparece": Vector2(0.15, 0.4), "tapa": 0.0})
	_fin(b)


func _embestida_estela() -> void:                             # cada tranco: la luz que dejan las astas, el viento, el polvo y el pasto
	var b := _nace()
	b["rayo"] = true
	var es := _g()
	var dura := 0.46
	for s in [1.0, -1.0]:
		for u in ([0.45, 0.75, 1.0] if calidad < 2 else [1.0]): _cola_luz(b, func() -> Vector3: return _asta(u, s), 0.0, dura, (0.15 if u > 0.9 else 0.10) * es, 0.22, SAVIA)
	for k in 2:
		var p := func() -> Vector3: return mago.global_position + _frente() * 0.9 * es + Vector3.UP * 0.75 * es
		_sigue(b, _part(b, CHISPA, 10, 0.24, dura * 0.5 * k, {"ancho": 1.3 * es, "alto": 1.1 * es, "hondo": 0.8 * es, "dir": -_frente(), "abre": 0.03, "vel": Vector2(1.2, 2.6), "tam": Vector2(0.14, 0.26) * es, "larga": 4.0, "color": Color(1.0, 0.96, 0.84, 0.75), "retardo": dura * 0.5, "arrastre": 0.6, "tapa": 0.5}), p)
	for k in 3:
		var t := dura * k / 3.0
		b.avisos.append([t, func() -> void:
			var c := _nace()
			var p := _piso(mago.global_position - _frente() * 0.25 * es)
			_part(c, HUMO, 5, 0.60, 0.0, {"en": p + Vector3.UP * 0.06, "ancho": 0.4 * es, "hondo": 0.5 * es, "dir": -_frente() + Vector3.UP * 0.5, "abre": 0.35, "vel": Vector2(0.8, 2.2), "tam": Vector2(0.20, 0.36) * es, "crece": Vector2(0.5, 1.6), "color": Color(POLVO, 0.75), "sortea": 2.0, "tapa": 0.95})
			_part(c, PASTO, 5, 0.8, 0.0, {"en": p + Vector3.UP * 0.05, "ancho": 0.4 * es, "dir": -_frente() + Vector3.UP, "abre": 0.4, "vel": Vector2(1.4, 3.2), "tam": Vector2(0.07, 0.13) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
			if k == 1: _part(c, PETALO, 4, 1.1, 0.0, {"en": _nido(), "aro": 0.25 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(0.2, 1.0), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.4, "ladeo": 0.2, "tapa": 1.0})
			_fin(c), false])
	_fin(b)


func _embestida_golpe() -> void:                              # de abajo hacia arriba: todo lo que había adelante sale volando
	var b := _nace()
	var es := _g()
	var f := _frente()
	var quien := _a_quien()
	var p := mago.global_position as Vector3 + f * 1.60 * _e() + Vector3.UP * 0.80 * _e()
	var pi := _piso(p)
	var v := (f + Vector3.UP * 0.9).normalized()
	for s in [1.0, -1.0]:
		for u in ([0.55, 1.0] if calidad < 2 else [1.0]): _cola_luz(b, func() -> Vector3: return _asta(u, s), 0.0, 0.22, 0.20 * es, 0.20, SAVIA)
	_part(b, DESTELLO, 1, 0.32, 0.0, {"en": p, "tam": Vector2(2.3, 2.3) * es, "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.93, 0.74), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	for i in 2: _part(b, ARO, 1, 0.40, 0.05 * i, {"en": p + v * 0.35 * i, "tam": Vector2(1.9, 1.9) * es * (1.0 - 0.22 * i), "crece": Vector2(0.15, 1.0), "color": [ORO, CORAL][i], "aparece": Vector2(0.02, 0.2), "tapa": 0.45})
	_part(b, CHISPA, 26, 0.50, 0.0, {"en": p, "dir": v, "abre": 0.65, "vel": Vector2(2.4, 8.0), "tam": Vector2(0.08, 0.15) * es, "larga": 3.0, "colores": DORADOS, "gravedad": 6.0, "arrastre": 1.8, "tapa": 0.15})
	_part(b, ESTRELLA, 8, 0.90, 0.0, {"en": p, "dir": v, "abre": 0.8, "vel": Vector2(1.6, 4.8), "tam": Vector2(0.08, 0.14) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 5.0, "tapa": 1.0})
	_part(b, PETALO, 24, 1.4, 0.0, {"en": p, "dir": v, "abre": 0.8, "vel": Vector2(1.2, 5.0), "tam": Vector2(0.08, 0.14) * es, "colores": PETALOS, "gira": 1.5, "gravedad": 2.4, "arrastre": 1.8, "ladeo": 0.25, "tapa": 1.0})
	_terrones(b, pi + Vector3.UP * 0.05, 14, 0.0, Vector2(1.6, 4.4), Vector2.ZERO, Vector2(0.05, 0.11), 1.1, v, 0.45)
	_polvo(b, pi, 14, 0.0, 1.3 * es)
	_onda(b, 0, pi, 0.0, 0.50, Vector2(0.3, 1.9) * es, Vector2(0.42, 0.08) * es, Color(1.0, 0.88, 0.62), Color(1, 0.99, 0.92))
	_luz(b, 0.40, 0.0, p, ORO, 4.0, 5.0)
	b.avisos.append([0.0, func() -> void: mago.avisa(&"embestida", p, quien[0]), false])
	_fin(b)


# ------------------------------------------------------------------ VUELO: ella pasa por encima sembrando plumas como cuchillos
func _despega() -> void:
	_lluvia_salta()


func _plumas() -> void:                                       # diez andanadas, una detrás de otra: salen de las dos alas, de donde estén en ese momento
	var b := _nace()
	b["rayo"] = true
	var blancos: Array = []
	if mago._vale(mago.enemigo): blancos.append(mago.enemigo)
	blancos.append_array(_los_otros(4))
	for k in 10:
		var quien := [blancos[k % blancos.size()] if not blancos.is_empty() else null]
		b.avisos.append([0.092 * k, func() -> void:
			_una_pluma(k, quien)
			if calidad < 2: _una_pluma(-1 - k, quien), false])
	_fin(b)


## k menor que 0: es de adorno, se clava al lado y no le avisa a nadie.
func _una_pluma(k: int, quien: Array) -> void:
	var b := _nace()
	var es := _e()
	var de: Vector3 = mago.hueso("G_Mano_R" if (k if k >= 0 else -k) % 2 == 0 else "G_Mano_L")
	var a: Vector3
	var suelo: bool = k < 0 or _azar.randf() < 0.25 or not mago._vale(quien[0])      # algunas se clavan en el pasto, al lado
	if mago._vale(quien[0]): a = mago.punto(quien[0], 0.55)
	else: a = _piso(mago.hueso("Garza") + _frente() * 0.8)
	if suelo:
		var g := _azar.randf() * TAU
		a = _piso(a + Vector3(sin(g), 0, cos(g)) * _azar.randf_range(0.25, 0.85))
	var v := (a - de).normalized()
	var d := clampf(de.distance_to(a) / 13.0, 0.10, 0.5)
	var m := _mat(S_COSA, {"modo": 0, "brillo": 0.6, "luz_c": Color(0.70, 0.86, 1.0)})
	var n := _malla(b, _suya("Pluma_Flecha"), m, d + (1.1 if suelo else 0.0), 0.0, Vector3.ZERO, 3)
	b.hace.append([0.0, d + 1.1, func(t: float) -> void:
		if mago._vale(quien[0]) and not quien[0] is Vector3 and not suelo: a = mago.punto(quien[0], 0.55)
		var u := clampf(t / d, 0.0, 1.0)
		var q := maxf(t - d, 0.0)
		n.global_transform = Transform3D((Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.RIGHT, 0.3 * exp(-q * 8.0) * sin(q * 46.0)) * Basis(Vector3.BACK, minf(t, d) * 26.0)).scaled(Vector3(0.80, 0.80, 0.62) * es * (1.0 - smoothstep(0.8, 1.1, q))), de.lerp(a, u))
		m.set_shader_parameter("brillo", 0.6 if t < d else 1.0 * exp(-q * 6.0))])
	_rastro(b, func(u: float) -> Vector3: return de.lerp(a, u), 0.0, d, 0.26 * es, 0.15, Color(0.42, 0.70, 1.0))
	_part(b, PLUMON, 2, 1.1, 0.0, {"en": de, "vel": Vector2(0.1, 0.5), "sube": Vector2(-0.2, 0.4), "tam": Vector2(0.10, 0.16) * es, "colores": PLUMAS_ALA, "gira": 0.7, "gravedad": 0.9, "ladeo": 0.28, "arrastre": 2.0, "tapa": 1.0})
	b.avisos.append([d, func() -> void:
		var c := _nace()
		_da(c, a, v, 0.0, 0.62 if suelo else 0.85)
		_fin(c)
		mago.suena(&"clava_suelo" if suelo else &"clava", 0.5 if k >= 0 else 0.25, a, randf_range(1.05, 1.35))
		if k >= 0: mago.avisa(&"vuelo", a, null if suelo else quien[0], k), false])
	_fin(b)


func _posa() -> void:                                         # vuelve al nido
	var b := _nace()
	var es := _g()
	_part(b, PLUMON, 7, 1.1, 0.0, {"en": _nido(), "aro": 0.14 * es, "vel": Vector2(0.4, 1.1), "sube": Vector2(0.3, 1.3), "tam": Vector2(0.08, 0.12) * es, "colores": PLUMAS, "gira": 0.8, "gravedad": 1.4, "arrastre": 2.0, "ladeo": 0.24, "tapa": 1.0})
	_part(b, HUMO, 5, 0.45, 0.0, {"en": _nido(), "aro": 0.12 * es, "vel": Vector2(0.5, 1.1), "sube": Vector2(0.0, 0.4), "tam": Vector2(0.12, 0.20) * es, "crece": Vector2(0.5, 1.4), "color": Color(POLVO, 0.55), "sortea": 2.0, "tapa": 0.9})
	_fin(b)


# ------------------------------------------------------------------ PRIMAVERA: toda la savia de las astas se va en una flecha
func _primavera_carga() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _g()
	var pi := _piso(mago.global_position)
	_suelo_f(b, 1, 1.75 * es, 3.4, 0.0, pi, {"tarda": 1.4, "giro": _azar.randf() * TAU})
	_brotes(b, pi, 16, 0.55 * es, 1.45 * es, 0.05, 1.25, 1.9, Vector2(0.18, 0.32) * es)
	for k in 8:                                               # ocho campanadas: la luz sube un escalón y salta a la flecha
		var t := 0.12 + 0.18 * k
		var u := (k + 1.0) / 8.0
		for s in [1.0, -1.0]:
			var de := _asta(u, s)
			var pe := _part(b, PETALO, 5, 0.55, t, {"en": de, "aro": 0.06 * es, "vel": Vector2(0.3, 1.0), "sube": Vector2(-0.2, 0.9), "tam": Vector2(0.07, 0.11) * es, "colores": PETALOS, "gira": 1.4, "iman": 1.0, "retardo": 0.12, "remolino": 0.35, "aparece": Vector2(0.08, 0.90), "crece": Vector2(1.0, 0.6), "tapa": 1.0})
			var lu := _part(b, SUAVE, 5, 0.50, t, {"en": de, "aro": 0.05 * es, "tam": Vector2(0.08, 0.14) * es, "colores": DORADOS, "iman": 1.0, "retardo": 0.10, "remolino": 0.35, "aparece": Vector2(0.1, 0.9), "tapa": 0.1})
			b.hace.append([t, t + 0.7, func(_t: float) -> void:
				for q in [pe, lu]: ((q as GeometryInstance3D).material_override as ShaderMaterial).set_shader_parameter("centro", _punta_flecha())])
			_part(b, DESTELLO, 1, 0.24, t, {"en": de, "tam": Vector2(0.60, 0.60) * es, "crece": Vector2(0.5, 1.0), "color": Color(1.0, 0.84, 0.56), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
		_sigue(b, _part(b, ARO, 1, 0.26, t + 0.46, {"tam": Vector2(0.55, 0.55) * _e() * (1.0 + 0.10 * k), "crece": Vector2(0.25, 1.0), "color": [CORAL, ORO][k % 2], "aparece": Vector2(0.03, 0.2), "tapa": 0.35}), _punta_flecha)
	var g := _mat(S_GIRO, {"modo": 1, "color": Color(1.0, 0.52, 0.18), "claro": Color(1.0, 0.96, 0.78)})
	var fl := _malla(b, _cuadro(), g, 1.72, 0.0, Vector3.ZERO, 8)
	var l := _luz(b, 1.76, 0.0, _punta_flecha(), Color(1.0, 0.66, 0.34), 2.8, 5.0, 0.2)
	b.hace.append([0.0, 1.72, func(t: float) -> void:
		fl.global_position = _punta_flecha()
		fl.scale = Vector3.ONE * _e() * (0.12 + 0.98 * smoothstep(0.4, 1.68, t)) * (0.92 + 0.08 * sin(t * 60.0))
		g.set_shader_parameter("fase", t * 6.0)
		g.set_shader_parameter("fuerza", smoothstep(0.25, 1.0, t))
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
	_part(b, DESTELLO, 1, 0.34, 0.0, {"en": de, "tam": Vector2(3.4, 3.4) * es, "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.92, 0.72), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	for i in 2: _part(b, ARO, 1, 0.40, 0.04 * i, {"en": de + v * 0.5 * i, "tam": Vector2(2.4, 2.4) * es * (1.0 - 0.25 * i), "crece": Vector2(0.15, 1.0), "color": [ORO, CORAL][i], "aparece": Vector2(0.02, 0.2), "tapa": 0.4})
	_part(b, PETALO, 26, 0.90, 0.0, {"en": de, "aro": 0.15 * es, "dir": v, "abre": 0.65, "vel": Vector2(1.5, 7.0), "tam": Vector2(0.10, 0.18) * es, "colores": PETALOS, "gira": 1.6, "gravedad": 1.6, "arrastre": 3.0, "ladeo": 0.15, "tapa": 1.0})
	_retroceso(b, 1.3)
	_onda(b, 0, _piso(mago.global_position), 0.0, 0.50, Vector2(0.4, 1.7) * _g(), Vector2(0.40, 0.08) * _g(), POLVO, Color(1, 0.99, 0.94))
	_luz(b, 0.40, 0.0, de, Color(1.0, 0.80, 0.50), 4.0, 5.0)
	# la flecha, tres veces más grande, con sus cintas
	var m := _mat(S_COSA, {"modo": 0, "brillo": 1.6})
	var n := _malla(b, _suya("Pluma_Flecha"), m, d, 0.0, Vector3.ZERO, 3)
	var g := _mat(S_GIRO, {"modo": 1, "color": Color(1.0, 0.52, 0.18), "claro": Color(1.0, 0.96, 0.78)})
	var fl := _malla(b, _cuadro(), g, d, 0.0, Vector3.ZERO, 8)
	var lu := _luz(b, d + 0.05, 0.0, de, ORO, 3.0, 4.5, 0.0)
	b.hace.append([0.0, d, func(t: float) -> void:
		var p: Vector3 = donde.call(clampf(t / d, 0.0, 1.0))
		n.global_transform = Transform3D((Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, t * 26.0)).scaled(Vector3(2.6, 2.6, 2.1) * LARGO * es), p)
		fl.global_position = p
		fl.scale = Vector3.ONE * es * (1.6 + 0.2 * sin(t * 70.0))
		g.set_shader_parameter("fase", t * 9.0)
		g.set_shader_parameter("fuerza", 1.0)
		if lu: lu.global_position = p])
	for i in 4:
		var c := _malla(b, _tira(), _mat(S_ESPIRAL, {"a": de, "b": a, "dura": d, "radio": [0.26, 0.26, 0.12, 0.40][i], "vueltas": L * [0.42, 0.42, 0.60, 0.26][i], "fase": [0.0, PI, 1.0, 2.0][i], "ancho": [0.17, 0.17, 0.08, 0.06][i], "dentro": [2.6, 2.6, 4.0, 2.2][i], "color": [CORAL, Color(1.0, 0.62, 0.20), NIEVE, ORO][i], "claro": Color(1.0, 0.95, 0.76)}), d + 1.4, 0.0, Vector3.ZERO, 7)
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


# ------------------------------------------------------------------ la savia que sube por las astas
## Llegó al escalón k (1 a 8): la luz corre por las dos astas hasta ahí.
func sube(k: int) -> void:
	if not is_inside_tree() or mago == null: return
	var b := _nace()
	var es := _g()
	for s in [1.0, -1.0]:
		var l: Array[Vector3] = []
		for i in 6: l.append(_asta(float(k) / 8.0 * i / 5.0, s))
		_part(b, SUAVE, 6, 0.36, 0.0, {"lista": l, "orden": 1.0, "retardo": 0.22, "riega": 0.015 * es, "tam": Vector2(0.10, 0.16) * es, "color": SAVIA, "crece": Vector2(0.5, 1.1), "aparece": Vector2(0.1, 0.3), "tapa": 0.0})
		_part(b, DESTELLO, 1, 0.32, 0.20, {"en": l[5], "tam": Vector2(0.48, 0.48) * es, "crece": Vector2(0.4, 1.0), "color": Color(1.0, 0.90, 0.62), "aparece": Vector2(0.08, 0.25), "tapa": 0.2})
		_part(b, SUAVE, 4, 0.80, 0.20, {"en": l[5], "aro": 0.03 * es, "vel": Vector2(0.1, 0.4), "sube": Vector2(0.1, 0.6), "tam": Vector2(0.030, 0.055) * es, "colores": DORADOS, "ladeo": 0.1, "titila": 0.3, "tapa": 0.1})
	_fin(b)


func _se_llena() -> void:                                     # los ocho: la luz llega a las puntas y revienta en chispas
	var b := _nace()
	var es := _g()
	for s in [1.0, -1.0]:
		var l: Array[Vector3] = []
		for i in 7: l.append(_asta(i / 6.0, s))
		_part(b, SUAVE, 16, 0.50, 0.0, {"lista": l, "orden": 1.0, "retardo": 0.30, "riega": 0.03 * es, "tam": Vector2(0.20, 0.32) * es, "crece": Vector2(0.4, 1.1), "color": SAVIA, "aparece": Vector2(0.1, 0.3), "tapa": 0.0})
		_part(b, DESTELLO, 5, 0.55, 0.25, {"lista": l, "riega": 0.10 * es, "tam": Vector2(0.26, 0.46) * es, "color": NIEVE, "retardo": 0.30, "tapa": 0.2})
		_part(b, PETALO, 9, 1.3, 0.20, {"lista": l, "riega": 0.12 * es, "vel": Vector2(0.3, 1.0), "sube": Vector2(0.5, 1.6), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.5, "ladeo": 0.22, "retardo": 0.2, "tapa": 1.0})
	_part(b, ARO, 1, 0.45, 0.30, {"en": _cabeza(Vector3(0, 0.55, 0.05)), "tam": Vector2(1.5, 1.5) * es, "crece": Vector2(0.15, 1.0), "color": ORO, "aparece": Vector2(0.02, 0.2), "tapa": 0.35})
	_luz(b, 0.7, 0.1, _cabeza(Vector3(0, 0.6, 0.1)), ORO, 3.0, 4.2)
	_fin(b)


func _chispita() -> void:                                     # mientras está llena, las puntas sueltan luciérnagas
	if _vivos.size() > 12: return
	var b := _nace()
	var es := _g()
	var p := _asta(_azar.randf_range(0.35, 1.0), 1.0 if _azar.randf() < 0.5 else -1.0)
	_part(b, SUAVE, 4, 1.2, 0.0, {"en": p, "aro": 0.05 * es, "sube": Vector2(0.1, 0.4), "tam": Vector2(0.032, 0.060) * es, "colores": DORADOS, "ladeo": 0.15, "titila": 0.4, "tapa": 0.0})
	if _azar.randf() < 0.4: _part(b, PETALO, 1, 1.9, 0.0, {"en": p, "sube": Vector2(-0.1, 0.1), "tam": Vector2(0.06, 0.09) * es, "colores": PETALOS, "gira": 0.9, "gravedad": 0.7, "ladeo": 0.35, "arrastre": 1.5, "aparece": Vector2(0.1, 0.75), "tapa": 1.0})
	_fin(b)


# ------------------------------------------------------------------ los polluelos
func _pio() -> void: _canta(1, 1, 0.0)
func _pio_2() -> void: _canta(2, 1, 0.0)


## Le sale una notita del pico y unas rayitas. k: 1 Pin, 2 Pon.
func _canta(k: int, n: int, delay: float) -> void:
	var b := _nace()
	_nota(b, k, n, delay)
	_fin(b)


func _nota(b: Dictionary, k: int, n: int, delay: float) -> void:
	var es := _e()
	var p := _pollo(k, Vector3(0.05, 0.10, 0.03))
	_part(b, NOTA, n, 1.0, delay, {"en": p, "dir": Vector3.UP + _lado() * 0.5, "abre": 0.45, "vel": Vector2(0.35, 0.60), "tam": Vector2(0.10, 0.14) * es, "colores": NOTAS, "retardo": 0.30 if n > 1 else 0.0, "arrastre": 1.2, "ladeo": 0.08, "gira": 0.10, "crece": Vector2(0.35, 1.15), "aparece": Vector2(0.10, 0.60), "tapa": 1.0})
	_part(b, CHISPA, 3, 0.20, delay, {"en": p, "dir": Vector3.UP * 0.4 + _lado(), "abre": 0.55, "vel": Vector2(0.7, 1.2), "tam": Vector2(0.045, 0.060) * es, "larga": 2.2, "color": NIEVE, "arrastre": 3.0, "tapa": 0.9})


func _pide() -> void:                                         # ¡comida! los dos a la vez
	var b := _nace()
	for t in [0.0, 0.22, 0.44]:
		_nota(b, 1, 1, t)
		_nota(b, 2, 1, t + 0.10)
	_fin(b)


func _bocado() -> void:                                       # se lo da en la boca: brillito y un corazón
	var b := _nace()
	var es := _e()
	var p := _pico_ella()
	_part(b, DESTELLO, 1, 0.26, 0.0, {"en": p, "tam": Vector2(0.34, 0.34) * es, "crece": Vector2(0.4, 1.0), "color": NIEVE, "aparece": Vector2(0.08, 0.25), "tapa": 0.3})
	_part(b, CORAZON, 2, 1.1, 0.10, {"en": p + Vector3.UP * 0.06 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.35, 0.60), "tam": Vector2(0.08, 0.12) * es, "colores": [Color(1.0, 0.40, 0.44), Color(1.0, 0.62, 0.58)], "retardo": 0.18, "ladeo": 0.08, "crece": Vector2(0.35, 1.0), "arrastre": 1.0, "aparece": Vector2(0.10, 0.60), "tapa": 1.0})
	_part(b, PLUMON, 2, 1.1, 0.05, {"en": p, "vel": Vector2(0.1, 0.4), "sube": Vector2(0.2, 0.6), "tam": Vector2(0.05, 0.08) * es, "colores": PLUMAS, "gira": 0.7, "gravedad": 0.8, "ladeo": 0.2, "tapa": 1.0})
	_fin(b)


func _pluma_suelta() -> void:                                 # se peina y se le sale una: baja hamacándose
	var b := _nace()
	var es := _e()
	var p := _pico_ella()
	_part(b, PLUMA, 1, 2.4, 0.0, {"en": p, "sube": Vector2(0.1, 0.2), "tam": Vector2(0.17, 0.20) * es, "colores": PLUMAS_ALA, "gira": 0.7, "gravedad": 0.55, "ladeo": 0.45, "arrastre": 1.2, "aparece": Vector2(0.05, 0.85), "tapa": 1.0})
	_part(b, PLUMON, 3, 1.5, 0.0, {"en": p, "aro": 0.05 * es, "vel": Vector2(0.1, 0.4), "sube": Vector2(0.1, 0.6), "tam": Vector2(0.06, 0.10) * es, "colores": PLUMAS, "gira": 0.7, "gravedad": 0.7, "ladeo": 0.28, "tapa": 1.0})
	_fin(b)


func _baba() -> void:                                         # el lengüetazo
	var b := _nace()
	var es := _e()
	var p := _pollo(1, Vector3(0.04, 0.06, 0.03))
	_part(b, GOTA, 7, 0.55, 0.0, {"en": p, "dir": Vector3.UP + _lado() * 0.6, "abre": 0.6, "vel": Vector2(0.6, 1.5), "tam": Vector2(0.035, 0.060) * es, "color": Color(0.80, 0.95, 1.0), "gravedad": 4.5, "arrastre": 1.2, "larga": 1.3, "tapa": 0.9})
	_part(b, CORAZON, 1, 1.0, 0.05, {"en": p + Vector3.UP * 0.12 * es, "dir": Vector3.UP, "abre": 0.2, "vel": Vector2(0.4, 0.5), "tam": Vector2(0.12, 0.13) * es, "color": Color(1.0, 0.46, 0.48), "crece": Vector2(0.35, 1.0), "arrastre": 1.0, "aparece": Vector2(0.10, 0.60), "tapa": 1.0})
	_fin(b)


func _sacudon() -> void:                                      # se sacude: gotitas para todos lados y queda hecho un pompón
	var b := _nace()
	var es := _e()
	var p := _pollo(1)
	_part(b, GOTA, 16, 0.50, 0.0, {"en": p, "aro": 0.06 * es, "vel": Vector2(0.9, 2.0), "sube": Vector2(0.3, 1.5), "tam": Vector2(0.030, 0.050) * es, "color": Color(0.80, 0.95, 1.0), "gravedad": 4.5, "arrastre": 1.2, "larga": 1.4, "retardo": 0.35, "tapa": 0.9})
	_part(b, PLUMON, 6, 1.2, 0.05, {"en": p, "aro": 0.05 * es, "vel": Vector2(0.3, 0.8), "sube": Vector2(0.3, 1.0), "tam": Vector2(0.05, 0.08) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 1.0, "retardo": 0.30, "ladeo": 0.2, "tapa": 1.0})
	_fin(b)


func _aleteito() -> void:                                     # Pin vuela: plumoncitos y rayitas de esfuerzo debajo de él
	var b := _nace()
	var es := _e()
	var p := func() -> Vector3: return _pollo(1, Vector3(0, -0.05, 0))
	_sigue(b, _part(b, PLUMON, 10, 0.9, 0.0, {"aro": 0.07 * es, "vel": Vector2(0.2, 0.6), "sube": Vector2(-0.5, 0.0), "tam": Vector2(0.045, 0.075) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 0.6, "ladeo": 0.15, "retardo": 0.9, "tapa": 1.0}), p)
	_sigue(b, _part(b, CHISPA, 14, 0.22, 0.0, {"aro": 0.10 * es, "dir": Vector3.DOWN, "abre": 0.15, "vel": Vector2(0.6, 1.1), "tam": Vector2(0.035, 0.055) * es, "larga": 2.4, "color": Color(1, 1, 1, 0.8), "retardo": 0.95, "arrastre": 2.0, "tapa": 0.8}), p)
	_fin(b)


func _atajada() -> void:                                      # ¡paf! cae en el ala de la mamá
	var b := _nace()
	var es := _e()
	var p := _pollo(1, Vector3(0, -0.03, 0))
	_part(b, PLUMON, 12, 1.2, 0.0, {"en": p, "aro": 0.06 * es, "vel": Vector2(0.4, 1.1), "sube": Vector2(0.2, 1.1), "tam": Vector2(0.05, 0.09) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 1.0, "ladeo": 0.2, "tapa": 1.0})
	_part(b, ESTRELLA, 3, 0.55, 0.0, {"en": p + Vector3.UP * 0.10 * es, "aro": 0.05, "vel": Vector2(0.4, 0.8), "sube": Vector2(0.6, 1.1), "tam": Vector2(0.05, 0.08) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 2.4, "tapa": 1.0})
	_part(b, CORAZON, 3, 1.1, 0.20, {"en": p + Vector3.UP * 0.16 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.35, 0.60), "tam": Vector2(0.08, 0.13) * es, "colores": [Color(1.0, 0.36, 0.42), Color(1.0, 0.62, 0.58)], "retardo": 0.35, "ladeo": 0.08, "crece": Vector2(0.35, 1.0), "arrastre": 1.0, "aparece": Vector2(0.10, 0.60), "tapa": 1.0})
	_fin(b)


# ------------------------------------------------------------------ lo de todos los días
func _plumitas() -> void:                                     # le pegan: vuelan plumas y pétalos, y los polluelos protestan
	var b := _nace()
	var es := _g()
	var p: Vector3 = mago.global_transform * Vector3(0, 1.25, 0.72)
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(1.0, 1.0) * es, "crece": Vector2(0.6, 1.1), "color": Color(1.0, 0.97, 0.90), "aparece": Vector2(0.05, 0.15), "tapa": 0.3})
	_part(b, ARO, 1, 0.26, 0.0, {"en": p, "tam": Vector2(0.90, 0.90) * es, "crece": Vector2(0.2, 1.0), "color": Color(1.0, 0.96, 0.90), "tapa": 0.6})
	_part(b, PLUMON, 9, 1.1, 0.03, {"en": mago.hueso("G_Pecho"), "aro": 0.14 * es, "vel": Vector2(0.5, 1.5), "sube": Vector2(0.5, 1.8), "tam": Vector2(0.08, 0.13) * es, "colores": PLUMAS, "gira": 0.9, "gravedad": 1.6, "arrastre": 2.0, "ladeo": 0.22, "tapa": 1.0})
	_part(b, PETALO, 7, 1.0, 0.02, {"en": _nido(), "aro": 0.20 * es, "vel": Vector2(0.3, 1.2), "sube": Vector2(0.6, 1.6), "tam": Vector2(0.05, 0.09) * es, "colores": PETALOS, "gira": 1.4, "gravedad": 2.2, "ladeo": 0.2, "tapa": 1.0})
	_fin(b)


func _picotazo() -> void:
	var b := _nace()
	var es := _g()
	var p := _pico_ella()
	_part(b, DESTELLO, 1, 0.18, 0.0, {"en": p, "tam": Vector2(0.55, 0.55) * es, "crece": Vector2(0.5, 1.1), "color": NIEVE, "aparece": Vector2(0.05, 0.2), "tapa": 0.3})
	_part(b, ESTRELLA, 5, 0.55, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.6, 1.5), "sube": Vector2(0.7, 1.7), "tam": Vector2(0.06, 0.10) * es, "colores": DORADOS, "gira": 1.2, "gravedad": 3.4, "tapa": 1.0})
	_fin(b)


func _mareo() -> void:                                        # estrellas alrededor de las dos cabezas; dura justo una vuelta de la animación
	var b := _nace()
	var es := _g()
	for q in [[_cabeza.bind(Vector3(0, 0.42, 0.06)), 0.34, 5, 0.10], [_ella_cabeza.bind(Vector3(0, 0.16, 0.02)), 0.17, 4, 0.07]]:
		var n := _part(b, ESTRELLA, q[2], 2.4, 0.0, {"aro": float(q[1]) * es, "tam": Vector2(1, 1) * float(q[3]) * es, "colores": DORADOS, "remolino": 1.3, "gira": 0.1, "aparece": Vector2(0.06, 0.60), "arrastre": 0.0, "tapa": 1.0})
		_sigue(b, n, q[0], true)
	_fin(b)
	b.life = 1.95


func _hojitas() -> void:                                      # sopla al olfatear: se mueve el pasto y salta una florcita
	var b := _nace()
	var es := _g()
	var p := _piso(_nariz()) + Vector3.UP * 0.05
	_part(b, PASTO, 6, 0.7, 0.0, {"en": p, "aro": 0.08 * es, "vel": Vector2(0.3, 0.9), "sube": Vector2(0.7, 1.6), "tam": Vector2(0.05, 0.09) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 4.0, "tapa": 1.0})
	_part(b, FLORCITA, 2, 1.1, 0.05, {"en": p, "aro": 0.06 * es, "vel": Vector2(0.2, 0.5), "sube": Vector2(0.7, 1.3), "tam": Vector2(0.06, 0.09) * es, "colores": FLORES, "gira": 1.0, "gravedad": 1.8, "ladeo": 0.12, "tapa": 1.0})
	_part(b, HUMO, 3, 0.45, 0.0, {"en": p, "dir": _frente() + Vector3.UP * 0.3, "abre": 0.5, "vel": Vector2(0.4, 0.9), "tam": Vector2(0.09, 0.15) * es, "crece": Vector2(0.4, 1.5), "color": Color(1, 1, 1, 0.45), "sortea": 2.0, "tapa": 0.9})
	_fin(b)


func _rasca() -> void:
	var b := _nace()
	var es := _g()
	var p: Vector3 = _piso(mago.hueso("Pezuna_R"))
	var f := -_frente() + Vector3.UP * 0.7
	_terrones(b, p + Vector3.UP * 0.04, 7, 0.0, Vector2(1.2, 3.0), Vector2.ZERO, Vector2(0.04, 0.08), 0.8, f, 0.35)
	_part(b, HUMO, 6, 0.50, 0.0, {"en": p + Vector3.UP * 0.05, "dir": f, "abre": 0.4, "vel": Vector2(0.7, 2.0), "tam": Vector2(0.14, 0.24) * es, "crece": Vector2(0.4, 1.4), "color": Color(POLVO, 0.7), "sortea": 2.0, "tapa": 0.95})
	_part(b, PASTO, 5, 0.70, 0.0, {"en": p + Vector3.UP * 0.04, "dir": f, "abre": 0.4, "vel": Vector2(1.0, 2.6), "tam": Vector2(0.06, 0.11) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_fin(b)


func _enojo() -> void:                                        # vapor por la nariz
	var b := _nace()
	var es := _g()
	for s in [-1.0, 1.0]:
		_part(b, HUMO, 8, 0.60, 0.0, {"en": mago.hueso("Nariz", Vector3(s * 0.03, 0, 0.03)), "dir": _lado() * s * 0.7 + _frente() * 0.8 + Vector3.DOWN * 0.35, "abre": 0.16, "vel": Vector2(1.4, 3.0) * es, "tam": Vector2(0.10, 0.17) * es, "crece": Vector2(0.3, 1.8), "color": Color(1.0, 0.96, 0.92, 0.80), "sortea": 2.0, "arrastre": 4.5, "retardo": 0.14, "tapa": 0.95})
	_fin(b)


func _grito() -> void:                                        # ella grita, y los hijos la ayudan
	var b := _nace()
	var es := _e()
	var p := _pico_ella()
	for i in 5:
		var d := (_frente() + (Vector3.UP * sin((i - 2) * 0.32) + _lado() * 0.12 * (i - 2))).normalized()
		_part(b, CHISPA, 1, 0.34, 0.0, {"en": p + d * 0.10 * es, "dir": d, "abre": 0.0, "vel": Vector2(1.4, 1.5), "tam": Vector2(0.13, 0.13) * es, "larga": 2.0, "color": NIEVE, "arrastre": 4.0, "tapa": 0.9})
	_nota(b, 1, 1, 0.14)
	_nota(b, 2, 1, 0.22)
	_fin(b)


func _sorpresa() -> void:
	var b := _nace()
	var es := _g()
	for q in [[_cabeza(Vector3(0, 0.12, 0.10)), 0.42, 7, 0.16], [_ella_cabeza(Vector3(0, 0.06, 0.02)), 0.20, 5, 0.09]]:
		for i in int(q[2]):
			var a := (i - (int(q[2]) - 1) * 0.5) * 0.42
			var d := (_lado() * sin(a) + Vector3.UP * cos(a)).normalized()
			_part(b, CHISPA, 1, 0.38, 0.0, {"en": (q[0] as Vector3) + d * float(q[1]) * es, "dir": d, "abre": 0.0, "vel": Vector2(1.1, 1.2) * es, "tam": Vector2(1, 1) * float(q[3]) * es, "color": NIEVE, "larga": 1.7, "arrastre": 5.0, "tapa": 0.9})
	_fin(b)


func _miedo() -> void:
	var b := _nace()
	var es := _g()
	for s in [-1.0, 1.0]:
		_part(b, GOTA, 4, 0.55, 0.0, {"en": _cabeza(Vector3(s * 0.16, 0.20, 0.10)), "dir": _lado() * s + Vector3.UP * 0.9, "abre": 0.4, "vel": Vector2(0.9, 1.7) * es, "tam": Vector2(0.06, 0.10) * es, "color": Color(0.72, 0.92, 1.0), "gravedad": 3.6, "arrastre": 1.2, "retardo": 0.35, "larga": 1.2, "aparece": Vector2(0.1, 0.6), "tapa": 0.95})
	_fin(b)


func _pena() -> void:                                         # dos lágrimas y un pétalo que se cae
	var b := _nace()
	var es := _g()
	for s in [1.0, -1.0]:
		var o := 0.10 if s > 0.0 else 0.55
		var n := _part(b, GOTA, 1, 0.95, o, {"tam": Vector2(0.085, 0.085) * es, "color": Color(0.66, 0.88, 1.0), "crece": Vector2(0.4, 1.0), "aparece": Vector2(0.15, 0.85), "tapa": 1.0})
		b.hace.append([o, o + 0.95, func(t: float) -> void:
			var u := smoothstep(0.10, 0.55, t)
			n.global_position = mago.hueso("Ojo_R" if s > 0.0 else "Ojo_L", Vector3(s * 0.045, -0.04 - 0.09 * u, 0.02 + 0.03 * u)) + Vector3.DOWN * 2.6 * maxf(0.0, t - 0.55) * maxf(0.0, t - 0.55)])
	_part(b, PETALO, 2, 1.6, 0.2, {"en": _cabeza(Vector3(0.10, 0.26, 0.10)), "aro": 0.05, "tam": Vector2(0.07, 0.09) * es, "colores": PETALOS, "gira": 0.8, "gravedad": 0.7, "ladeo": 0.3, "retardo": 0.4, "tapa": 1.0})
	_fin(b)


func _carinio() -> void:
	var b := _nace()
	var es := _g()
	for q in [[_cabeza(Vector3(0, 0.30, 0.20)), 5, 1.0], [_nido(Vector3(0.1, 0.25, 0)), 4, 0.65]]:
		_part(b, CORAZON, q[1], 1.15, 0.0, {"en": q[0], "ancho": 0.5 * es, "hondo": 0.2 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.45, 0.85), "tam": Vector2(0.09, 0.15) * es * float(q[2]), "colores": [Color(1.0, 0.36, 0.42), Color(1.0, 0.50, 0.46), Color(1.0, 0.66, 0.60)], "retardo": 0.85, "ladeo": 0.10, "gira": 0.06, "crece": Vector2(0.35, 1.0), "arrastre": 0.8, "aparece": Vector2(0.10, 0.60), "tapa": 1.0})
	_fin(b)


func _alegria() -> void:                                      # florcitas, pétalos y notas al compás
	var b := _nace()
	var es := _g()
	_part(b, FLORCITA, 14, 1.2, 0.0, {"en": _piso(mago.global_position) + Vector3.UP * 0.1, "aro": 0.62 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(1.4, 3.0), "tam": Vector2(0.08, 0.13) * es, "colores": FLORES, "retardo": 1.3, "gira": 1.0, "gravedad": 2.2, "arrastre": 1.2, "ladeo": 0.12, "tapa": 1.0})
	_part(b, PETALO, 10, 1.3, 0.0, {"en": _nido(Vector3(0, 0.2, 0)), "ancho": 0.7 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(0.4, 1.3), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "retardo": 1.2, "gira": 1.2, "gravedad": 1.4, "ladeo": 0.25, "tapa": 1.0})
	for k in 5: _nota(b, 1 + k % 2, 1, 0.10 + 0.28 * k)
	_fin(b)


func _triunfo() -> void:
	var b := _nace()
	var es := _g()
	var p := _cabeza(Vector3(0, 0.75, 0.05))
	for q in [[PETALO, 22, 0.09, 0.14, PETALOS], [PLUMON, 12, 0.10, 0.16, PLUMAS], [FLORCITA, 10, 0.08, 0.13, FLORES]]:
		_part(b, q[0], q[1], 1.8, 0.0, {"en": p, "aro": 0.30 * es, "vel": Vector2(0.6, 2.0) * es, "sube": Vector2(1.4, 3.4), "tam": Vector2(q[2], q[3]) * es, "colores": q[4], "gravedad": 2.4, "arrastre": 1.6, "gira": 1.2, "ladeo": 0.24, "aparece": Vector2(0.03, 0.72), "tapa": 1.0})
	_part(b, DESTELLO, 8, 0.6, 0.0, {"en": p, "aro": 0.50 * es, "alto": 0.5 * es, "tam": Vector2(0.24, 0.44) * es, "color": NIEVE, "retardo": 0.8, "tapa": 0.2})
	for k in 4: _nota(b, 1 + k % 2, 1, 0.30 + 0.20 * k)
	_fin(b)


func _saludo() -> void:                                       # como si les tiraran flores al escenario
	var b := _nace()
	var es := _g()
	_part(b, PETALO, 26, 1.9, 0.0, {"en": mago.global_position + Vector3.UP * 1.9 * es + _frente() * 0.45 * es, "ancho": 1.8 * es, "hondo": 1.8 * es, "alto": 0.4, "vel": Vector2(0.0, 0.3), "sube": Vector2(-0.4, 0.0), "tam": Vector2(0.07, 0.11) * es, "colores": PETALOS, "gravedad": 0.8, "ladeo": 0.35, "gira": 1.0, "retardo": 0.9, "aparece": Vector2(0.1, 0.8), "tapa": 1.0})
	_part(b, DESTELLO, 6, 0.6, 0.1, {"en": _cabeza(), "aro": 0.6 * es, "alto": 0.5 * es, "tam": Vector2(0.18, 0.32) * es, "color": NIEVE, "retardo": 0.8, "tapa": 0.2})
	_fin(b)


func _suenio() -> void:                                       # tres tamaños de zeta: la de él, la de ella y las de los chicos
	var b := _nace()
	for q in [[_cabeza(Vector3(0.05, 0.18, 0.30)), 0.19, 3, 0.0], [_ella_cabeza(Vector3(0.05, 0.16, 0)), 0.11, 2, 0.5], [_pollo(1, Vector3(0.05, 0.12, 0)), 0.065, 2, 0.9]]:
		_part(b, ZETA, q[2], 1.60, q[3], {"en": q[0], "dir": Vector3(0.10, 1.0, 0.05) + _lado() * 0.35, "abre": 0.10, "vel": Vector2(0.36, 0.46), "tam": Vector2(0.75, 1.0) * float(q[1]) * _e(), "color": Color(1.0, 0.99, 0.94), "retardo": 0.9, "orden": 1.0, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "arrastre": 0.4, "aparece": Vector2(0.15, 0.5), "tapa": 1.0})
	_fin(b)


func _recoge() -> void:
	var b := _nace()
	var es := _g()
	var q := _part(b, SUAVE, 12, 0.40, 0.0, {"en": _boca(), "aro": 0.24 * es, "vel": Vector2(-0.2, 0.2), "sube": Vector2(0.2, 0.7), "tam": Vector2(0.05, 0.10) * es, "colores": DORADOS, "iman": 1.0, "remolino": 0.4, "retardo": 0.08, "aparece": Vector2(0.1, 0.85), "tapa": 0.2})
	b.hace.append([0.0, 0.5, func(_t: float) -> void: (q.material_override as ShaderMaterial).set_shader_parameter("centro", _boca())])
	_part(b, DESTELLO, 1, 0.24, 0.02, {"en": _boca(), "tam": Vector2(0.45, 0.45) * es, "crece": Vector2(0.4, 1.0), "color": NIEVE, "aparece": Vector2(0.2, 0.3), "tapa": 0.2})
	_fin(b)


func _polvito() -> void:                                      # una pisada al galope
	if _vivos.size() > 14: return
	var b := _nace()
	var es := _g()
	var p := _piso(mago.global_position) + Vector3.UP * 0.05
	_part(b, HUMO, 4, 0.45, 0.0, {"en": p, "ancho": 0.35 * es, "hondo": 0.7 * es, "dir": -_frente() + Vector3.UP * 0.35, "abre": 0.35, "vel": Vector2(0.6, 1.8), "tam": Vector2(0.13, 0.22) * es, "crece": Vector2(0.4, 1.5), "color": Color(POLVO, 0.6), "sortea": 2.0, "tapa": 0.95})
	_part(b, PASTO, 3, 0.60, 0.0, {"en": p, "ancho": 0.35 * es, "hondo": 0.6 * es, "dir": -_frente() + Vector3.UP, "abre": 0.4, "vel": Vector2(1.0, 2.2), "tam": Vector2(0.05, 0.09) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_fin(b)


func _aterriza() -> void:
	var b := _nace()
	var es := _g()
	var p := _piso(mago.global_position)
	_polvo(b, p, 12, 0.0, 1.0 * es)
	_onda(b, 0, p, 0.0, 0.40, Vector2(0.35, 1.2) * es, Vector2(0.26, 0.06) * es, POLVO, Color(1, 0.99, 0.94))
	_part(b, PASTO, 8, 0.7, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.42 * es, "vel": Vector2(0.5, 1.3), "sube": Vector2(0.9, 2.0), "tam": Vector2(0.06, 0.10) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_fin(b)


func _polvareda() -> void:                                    # se deja caer
	var b := _nace()
	var es := _g()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 20, 0.80, 0.0, {"en": p + Vector3.UP * 0.06, "aro": 0.60 * es, "vel": Vector2(1.0, 2.4) * es, "sube": Vector2(0.1, 0.7), "tam": Vector2(0.24, 0.42) * es, "crece": Vector2(0.5, 1.5), "color": Color(POLVO, 0.80), "sortea": 2.0, "tapa": 0.95})
	_onda(b, 0, p, 0.0, 0.48, Vector2(0.5, 1.6) * es, Vector2(0.32, 0.08) * es, POLVO, Color(1, 0.99, 0.94))
	_part(b, PETALO, 16, 1.7, 0.0, {"en": _nido(), "aro": 0.30 * es, "vel": Vector2(0.4, 1.5), "sube": Vector2(0.8, 2.2), "tam": Vector2(0.06, 0.10) * es, "colores": PETALOS, "gira": 1.2, "gravedad": 1.6, "ladeo": 0.3, "tapa": 1.0})
	_part(b, PASTO, 10, 0.8, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.6 * es, "vel": Vector2(0.5, 1.4), "sube": Vector2(0.9, 2.0), "tam": Vector2(0.07, 0.12) * es, "colores": HOJAS, "gira": 1.4, "gravedad": 5.0, "tapa": 1.0})
	_fin(b)
