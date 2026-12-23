extends Node3D
## Los hechizos de Cromante: lo que se ve. Sin daño, sin empujes y sin reglas de combate: cuando algo llega, le avisa a él (avisa) y el juego decide.
## Todo nace en el mundo y se anima solo con el tiempo de cada estallido, así que no importa si después él se mueve.
##
##     fx.efecto(&"brasa")      # los nombres están en eventos.gd; los pide cromante.gd a tiempo con cada animación
##
## calidad: 0 completa, 1 y 2 más livianas, 3 la de los celulares viejos. ground_height: func(x, z) -> altura del suelo, para que lo del piso siga el terreno.
const S_PART := preload("particulas.gdshader")
const S_SUELO := preload("suelo.gdshader")
const S_FUEGO := preload("fuego.gdshader")
const S_LLAMA := preload("llama.gdshader")
const S_HIELO := preload("hielo.gdshader")
const S_GIRO := preload("giro.gdshader")
const S_RAYO := preload("rayo.gdshader")
const S_HAZ := preload("haz.gdshader")
const S_ESFERA := preload("esfera.gdshader")
const S_MUDA := preload("muda.gdshader")
const S_LIQUIDO := preload("liquido.gdshader")
const T_DIBUJOS := preload("dibujitos.png")
const T_MANCHAS := preload("manchas.png")
const T_ESCARCHA := preload("escarcha.png")
const T_RUIDO := preload("ruido.png")
const T_CELDAS := preload("../celdas.png")
const FORMAS := preload("formas.glb")
const Colores := preload("../colores.gd")
# los dibujitos
const SUAVE := 0
const DESTELLO := 1
const CHISPA := 2
const CORAZON := 3
const ZETA := 4
const GOTA := 5
const COPO := 6
const LLAMA := 7
const HUMO := 8                                             # y 9
const ESCAMA := 10
const ARO := 11
const ESTRELLA := 12
const TROZO := 13
const RAYITO := 14
const BURBUJA := 15

const ROJO := Color(1.0, 0.24, 0.16)
const NARANJA := Color(1.0, 0.50, 0.12)
const AMARILLO := Color(1.0, 0.84, 0.20)
const VERDE := Color(0.34, 0.90, 0.36)
const CELESTE := Color(0.28, 0.76, 1.0)
const VIOLETA := Color(0.62, 0.36, 1.0)
const ROSA := Color(1.0, 0.42, 0.74)
const TODOS: Array[Color] = [ROJO, NARANJA, AMARILLO, VERDE, CELESTE, VIOLETA, ROSA]
const NACAR: Array[Color] = [Color(0.96, 0.90, 1.0), Color(0.80, 0.94, 1.0), Color(1.0, 0.84, 0.92), Color(1.0, 0.96, 0.78), Color(0.80, 1.0, 0.90)]
const LUZ := Color(1.0, 0.97, 0.74)
const ELEMENTO := {&"fuego": {"color": Color(1.0, 0.40, 0.08), "claro": Color(1.0, 0.84, 0.36), "celda": LLAMA}, &"hielo": {"color": Color(0.36, 0.78, 1.0), "claro": Color(0.92, 1.0, 1.0), "celda": COPO}, &"rayo": {"color": Color(1.0, 0.78, 0.12), "claro": Color(1.0, 1.0, 0.76), "celda": RAYITO}}
const IDA := 0.50                                           # el copo: cuánto tarda en ir y en volver
const VUELTA := 0.48
const RAYO_DURA := 1.36                                     # el prisma: de 1.30 a 2.66 de su animación

var mago: Node3D
var calidad := 0
var ground_height := Callable()
var _vivos: Array[Dictionary] = []
var _azar := RandomNumberGenerator.new()
var _serie := 0
var dibujos: Texture2D = T_DIBUJOS                          # otra mascota que use estas mismas piezas puede traer los suyos
static var _mallas := {}


func _ready() -> void:
	set_process(false)


func efecto(nombre: StringName) -> void:
	if not is_inside_tree() or mago == null or not has_method("_" + String(nombre)):
		return
	_serie += 1
	_azar.seed = hash(_serie * 7919 + 13)
	call("_" + String(nombre))


func limpia() -> void:
	for b in _vivos:
		if is_instance_valid(b.root): b.root.queue_free()
	_vivos.clear()
	set_process(false)


func cuantos() -> int: return _vivos.size()


## Le cortaron el Prisma: el rayo se apaga ahí mismo y ya no revienta.
func corta() -> void:
	for b in _vivos:
		if b.has("rayo"):
			b.avisos.clear()
			b.life = b.age


func _process(dt: float) -> void:
	for i in range(_vivos.size() - 1, -1, -1):
		var b := _vivos[i]
		b.age += dt
		if b.age >= b.life or not is_instance_valid(b.root):
			_avisos(b, 1.0e9)
			if is_instance_valid(b.root): b.root.queue_free()
			_vivos.remove_at(i)
		else:
			_anima(b, b.age)
	if _vivos.is_empty(): set_process(false)


func _avisos(b: Dictionary, t: float) -> void:
	for q in b.avisos:
		if not q[2] and t >= float(q[0]):
			q[2] = true
			(q[1] as Callable).call()


func _anima(b: Dictionary, t: float) -> void:
	_avisos(b, t)
	for h in b.hace:
		if t >= float(h[0]) and t <= float(h[1]): (h[2] as Callable).call(t - float(h[0]))
	for c in b.capas:
		var s: float = t - c.delay
		var n: Node3D = c.node
		n.visible = s >= 0.0 and s < c.dur
		if not n.visible: continue
		if c.mat != null: (c.mat as ShaderMaterial).set_shader_parameter("t", s)
		else:                                                # una luz: sube de golpe y baja; con tiembla > 0, como un fuego
			var u: float = s / c.dur
			(n as OmniLight3D).light_energy = c.luz * minf(1.0, u * 9.0) * pow(1.0 - u, 1.5) * (1.0 - c.tiembla * (0.5 + 0.5 * sin(s * 31.0) * cos(s * 19.0)))


# ------------------------------------------------------------------ dónde está cada cosa
func _e() -> float: return mago.global_basis.get_scale().x
func _frente() -> Vector3: return mago.global_basis.z.normalized()
func _lado() -> Vector3: return mago.global_basis.x.normalized()
func _boca() -> Vector3: return mago.hueso("Cabeza", Vector3(0, 0.005, 0.585))
func _prisma_lugar() -> Vector3: return mago.hueso("Prisma")
func _blanco(alto := 0.45) -> Vector3: return mago.punto(mago.enemigo, alto)
func _piso(p: Vector3) -> Vector3: return Vector3(p.x, ground_height.call(p.x, p.z) if ground_height.is_valid() else mago.global_position.y, p.z)
func _foco() -> Vector3: return (mago.hueso("Mano_R") + mago.hueso("Mano_L")) * 0.5 + _frente() * 0.42 * _e() + Vector3.DOWN * 0.03 * _e()          # delante de sus manos, donde junta los tres colores
func _a_quien() -> Array: return [mago.enemigo]              # en una lista: si el enemigo desaparece mientras el hechizo viaja, una función que lo tenga agarrado da error en cada cuadro
func _gema(i: int) -> Vector3: return mago.hueso("Sombrero", Vector3([0.082, 0.0, -0.082][i], 0.045, 0.150))


# ------------------------------------------------------------------ prestarle un color: Chispa ilumina el prisma y el color le corre por la cola
func _presta_fuego() -> void: _presta(ELEMENTO[&"fuego"])
func _presta_hielo() -> void: _presta(ELEMENTO[&"hielo"])
func _presta_rayo() -> void: _presta(ELEMENTO[&"rayo"])


func _presta(e: Dictionary) -> void:
	var b := _nace()
	var es := _e()
	_haz(b, 5, 0.014 * es, 0.12, 0.34, func() -> Vector3: return mago.hueso("Chispa_Luz"), _prisma_lugar, LUZ, 0.9)
	_sigue(b, _part(b, DESTELLO, 1, 0.42, 0.15, {"tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.3, 1.1), "color": e.claro, "aparece": Vector2(0.15, 0.3), "tapa": 0.2}), _prisma_lugar)
	_sigue(b, _part(b, ARO, 1, 0.34, 0.17, {"tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.2, 1.0), "color": e.color, "aparece": Vector2(0.05, 0.2), "tapa": 0.3}), _prisma_lugar)
	var l: Array[Vector3] = []
	for i in range(12, 0, -1): l.append(mago.hueso("Cola_%d" % i))
	for q in ["Cadera", "Cuerpo", "Pecho", "Cuello"]: l.append(mago.hueso(q) + Vector3.UP * 0.20 * es)
	l.append(mago.hueso("Cabeza", Vector3(0, 0.12, 0.35)))
	_part(b, e.celda, 20, 0.50, 0.18, {"lista": l, "orden": 1.0, "retardo": 0.42, "riega": 0.10 * es, "vel": Vector2(0.10, 0.45), "sube": Vector2(0.25, 0.75), "tam": Vector2(0.085, 0.15) * es, "crece": Vector2(0.5, 1.0), "color": e.color, "varia": 0.35, "aparece": Vector2(0.15, 0.45), "tapa": 0.35, "gira": 0.4, "arrastre": 1.6})
	_part(b, SUAVE, 22, 0.44, 0.16, {"lista": l, "orden": 1.0, "retardo": 0.42, "riega": 0.12 * es, "vel": Vector2(0.05, 0.25), "sube": Vector2(0.2, 0.7), "tam": Vector2(0.05, 0.10) * es, "color": e.claro, "titila": 0.3, "tapa": 0.1})
	_fin(b)


# ------------------------------------------------------------------ ESCUPO, el ataque básico: ¡ptui!, un globo de pintura, cada vez de otro color
func _escupo() -> void:
	var c: Color = mago.pintura()
	var b := _globo(&"escupo", [c.darkened(0.45), c, c.lightened(0.62)], 0.0, 12.5, 0.150, &"plaf", 0.62)
	_fin(b)


## Un globo de líquido que sale de la boca, va en un arco bajo detrás del enemigo y le revienta encima. tonos: hondo, medio y claro. agua: 0 pintura, 1 agua.
## Lo usan Cromante (pintura) y Lumisán (agua). Devuelve el estallido sin terminar, para que cada uno le sume lo suyo antes de _fin().
func _globo(ataque: StringName, tonos: Array[Color], agua: float, rapidez: float, gr: float, sonido: StringName, volumen: float) -> Dictionary:
	var b := _nace()
	var es := _e()
	var de := _boca()
	var quien := _a_quien()
	var lugar := [_blanco(0.58)]
	var d := clampf(de.distance_to(lugar[0]) / rapidez, 0.10, 0.62)
	var alto := 0.050 * de.distance_to(lugar[0])
	var donde := func(u: float) -> Vector3:
		if mago._vale(quien[0]) and not quien[0] is Vector3: lugar[0] = mago.punto(quien[0], 0.58)
		return de.lerp(lugar[0], u) + Vector3.UP * alto * 4.0 * u * (1.0 - u)
	var ca: Array[Vector3] = []
	for i in 11: ca.append(donde.call(i / 10.0))
	var va := (ca[1] - ca[0]).normalized()
	# sale: un aro de aire, gotitas hacia adelante y una que se le cae
	_part(b, ARO, 1, 0.22, 0.0, {"en": de + va * 0.10 * es, "tam": Vector2(0.50, 0.50) * es, "crece": Vector2(0.25, 1.0), "color": tonos[2], "aparece": Vector2(0.02, 0.2), "tapa": 0.4})
	_goterones(b, de + va * 0.06 * es, 6, 0.0, tonos, agua, {"dir": va + Vector3.UP * 0.15, "abre": 0.42, "vel": Vector2(1.6, 4.2) * es, "tam": Vector2(0.018, 0.036) * es, "vida": 0.55})
	# vuela, tiritando, y va goteando
	var m := _liquido(tonos, agua, {"modo": 2, "semilla": _azar.randf() * 6.0, "cola": 0.42 + 0.10 * agua})
	var n := _malla(b, _gota(), m, d, 0.0, Vector3.ZERO, 3)
	b.hace.append([0.0, d, func(t: float) -> void:
		var u := clampf(t / d, 0.0, 1.0)
		var v: Vector3 = ((donde.call(minf(u + 0.03, 1.0)) as Vector3) - (donde.call(minf(u + 0.03, 1.0) - 0.06) as Vector3)).normalized()
		var g := gr * es * (0.55 + 0.45 * minf(1.0, t * 14.0))
		n.global_transform = Transform3D(Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * g), donde.call(u))])
	_part(b, GOTA, maxi(4, roundi(d * 34.0)), 0.42, 0.01, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.05 * es, "vel": Vector2(0.1, 0.5), "sube": Vector2(-0.2, 0.5), "tam": Vector2(0.05, 0.10) * es, "colores": [tonos[1], tonos[1], tonos[2]], "gravedad": 5.0, "larga": 1.3, "aparece": Vector2(0.05, 0.6), "tapa": lerpf(1.0, 0.75, agua)})
	b.avisos.append([d, func() -> void:
		var p: Vector3 = donde.call(1.0)
		var c := _nace()
		_salpica(c, p, -va, tonos, agua, gr / 0.150)
		_fin(c)
		mago.suena(sonido, volumen, p, randf_range(0.92, 1.10))
		mago.avisa(ataque, p, quien[0]), false])
	return b


## Revienta: la corona abierta hacia donde vino, goterones que caen y quedan aplastados, y la mancha en el suelo.
func _salpica(b: Dictionary, p: Vector3, hacia: Vector3, tonos: Array[Color], agua: float, gr: float) -> void:
	var pi := _piso(p)
	var n := _malla(b, _corona_l(), _liquido(tonos, agua, {"modo": 1, "vida": 0.34, "corre": Vector2(0.05, 0.22) * gr, "alto": 0.33 * gr, "dedos": 9.0, "semilla": _azar.randf() * 9.0}), 0.34, 0.0, p + hacia * 0.10, 3)
	var up := (hacia + Vector3.UP * 0.25).normalized()
	var x := up.cross(Vector3.UP if absf(up.y) < 0.95 else Vector3.RIGHT).normalized()
	n.basis = Basis(x, up, x.cross(up)).rotated(up, _azar.randf() * TAU)
	_part(b, DESTELLO, 1, 0.16, 0.0, {"en": p + hacia * 0.12, "tam": Vector2(0.95, 0.95) * gr, "crece": Vector2(0.5, 1.1), "color": tonos[2], "aparece": Vector2(0.04, 0.2), "tapa": 0.35})
	_part(b, ARO, 1, 0.24, 0.0, {"en": p + hacia * 0.10, "tam": Vector2(0.95, 0.95) * gr, "crece": Vector2(0.2, 1.0), "color": tonos[1].lightened(0.25), "aparece": Vector2(0.02, 0.2), "tapa": 0.6})
	_goterones(b, p + hacia * 0.08, 13, 0.0, tonos, agua, {"dir": hacia + Vector3.UP * 0.9, "abre": 0.95, "vel": Vector2(1.2, 3.3) * sqrt(gr), "tam": Vector2(0.024, 0.056) * gr, "vida": 1.15})
	_part(b, GOTA, 12, 0.42, 0.0, {"en": p, "aro": 0.06, "vel": Vector2(1.0, 2.8), "sube": Vector2(0.4, 2.6), "tam": Vector2(0.06, 0.12) * gr, "colores": [tonos[1], tonos[2]], "gravedad": 8.5, "larga": 1.25, "aparece": Vector2(0.03, 0.7), "tapa": lerpf(1.0, 0.7, agua)})
	if agua < 0.5: _suelo(b, 3, 0.52 * gr, 2.6, 0.20, pi, {"giro": _azar.randf() * TAU, "tinta": [tonos[1].lightened(0.30), tonos[1].lightened(0.22), tonos[1].lightened(0.12), tonos[1].lightened(0.40), tonos[1].lightened(0.22), tonos[1].lightened(0.30)]})
	else:
		_suelo(b, 1, 0.80 * gr, 0.50, 0.12, pi, {"corre": Vector2(0.10, 0.72) * gr, "tarda": 0.40, "ancho": 0.14, "color": tonos[1], "claro": tonos[2], "fuerza": 0.75})
		_suelo(b, 1, 0.55 * gr, 0.46, 0.26, pi, {"corre": Vector2(0.06, 0.46) * gr, "tarda": 0.36, "ancho": 0.10, "color": tonos[1], "claro": tonos[2], "fuerza": 0.55})


func _liquido(tonos: Array[Color], agua: float, p: Dictionary) -> ShaderMaterial:
	var q := {"hondo": tonos[0], "medio": tonos[1], "claro": tonos[2], "agua": agua}
	q.merge(p)
	return _mat(S_LIQUIDO, q)


## Gotas de verdad: vuelan, se estiran y quedan aplastadas en el suelo.
func _goterones(b: Dictionary, en: Vector3, n: int, delay: float, tonos: Array[Color], agua: float, p: Dictionary) -> void:
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in _n(n):
		var v := ((p.dir as Vector3).normalized() + Vector3(_azar.randf_range(-1, 1), _azar.randf_range(-1, 1), _azar.randf_range(-1, 1)) * float(p.abre)).normalized() * _azar.randf_range(p.vel.x, p.vel.y)
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * _azar.randf_range(p.tam.x, p.tam.y)), v.normalized() * 0.03))
		cu.append(Color(v.x, v.y, v.z, _azar.randf()))
	_muchas(b, _bolita_l(), tr, cu, [], _liquido(tonos, agua, {"modo": 0, "vida": p.vida, "piso": _piso(en).y + 0.02}), p.vida, delay, 2).position = en


# ------------------------------------------------------------------ BRASA: se le hincha la garganta y escupe un cometa de fuego
func _brasa() -> void:
	var b := _nace()
	var es := _e()
	var de := _boca()
	var a := _blanco(0.42)
	var d := clampf(de.distance_to(a) / 8.0, 0.26, 0.85)
	var alto := 0.075 * de.distance_to(a)
	var donde := func(u: float) -> Vector3: return de.lerp(a, u) + Vector3.UP * alto * 4.0 * u * (1.0 - u)
	var ca: Array[Vector3] = []
	for i in 15: ca.append(donde.call(i / 14.0))
	var va := (ca[1] - ca[0]).normalized()
	# en la boca: el fogonazo, un aro de humo y las chispas
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": de + va * 0.1, "tam": Vector2(1.2, 1.2) * es, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.86, 0.46), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
	_part(b, LLAMA, 12, 0.30, 0.0, {"en": de, "dir": va, "abre": 0.55, "vel": Vector2(1.0, 4.6) * es, "tam": Vector2(0.16, 0.30) * es, "crece": Vector2(0.7, 1.2), "color": Color(1.0, 0.62, 0.16), "al_final": Color(0.8, 0.10, 0.05, 1.0), "larga": 1.6, "arrastre": 4.0, "tapa": 0.35, "retardo": 0.06})
	_part(b, CHISPA, 14, 0.42, 0.0, {"en": de, "dir": va, "abre": 0.7, "vel": Vector2(2.0, 6.0) * es, "tam": Vector2(0.06, 0.12) * es, "color": Color(1.0, 0.80, 0.34), "larga": 3.0, "gravedad": 5.0, "arrastre": 2.0, "tapa": 0.1})
	# la bola, su cola y lo que va soltando
	var bo := _malla(b, _gota(), _mat(S_FUEGO, {"modo": 0, "ruido": T_RUIDO}), d, 0.0)
	var luz := _luz(b, d + 0.05, 0.0, de, NARANJA, 1.6, 3.4, 0.0)
	b.hace.append([0.0, d + 0.03, func(t: float) -> void:
		var u := clampf(t / d, 0.0, 1.0)
		var p: Vector3 = donde.call(u)
		var v: Vector3 = (donde.call(minf(u + 0.03, 1.0)) - donde.call(minf(u + 0.03, 1.0) - 0.03)).normalized()
		bo.global_transform = Transform3D(Basis.looking_at(-v, Vector3.UP if absf(v.y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * es * 0.27 * (0.55 + 0.45 * minf(1.0, t * 12.0))), p)
		if luz: luz.global_position = p])
	_part(b, SUAVE, 26, 0.34, 0.02, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.05 * es, "sube": Vector2(0.0, 0.4), "tam": Vector2(0.34, 0.56) * es, "crece": Vector2(1.0, 0.3), "color": Color(1.0, 0.46, 0.10, 0.8), "al_final": Color(0.8, 0.08, 0.05, 1.0), "tapa": 0.1})
	_part(b, LLAMA, 44, 0.44, 0.02, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.12 * es, "vel": Vector2(0.1, 0.6), "sube": Vector2(0.2, 1.0), "tam": Vector2(0.30, 0.54) * es, "crece": Vector2(1.0, 0.45), "color": Color(1.0, 0.58, 0.14), "al_final": Color(0.62, 0.06, 0.05, 1.0), "gira": 0.2, "tapa": 0.35})
	_part(b, HUMO, 14, 0.80, 0.10, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.06, "vel": Vector2(0.05, 0.25), "sube": Vector2(0.25, 0.60), "tam": Vector2(0.20, 0.32) * es, "crece": Vector2(0.5, 1.5), "color": Color(0.46, 0.38, 0.42, 0.26), "sortea": 2.0, "gira": 0.2, "aparece": Vector2(0.2, 0.4), "tapa": 1.0, "capa": 2})
	_part(b, CHISPA, 18, 0.50, 0.03, {"lista": ca, "orden": 1.0, "retardo": d, "riega": 0.10 * es, "vel": Vector2(0.3, 1.4), "sube": Vector2(-0.3, 1.2), "tam": Vector2(0.05, 0.10) * es, "color": Color(1.0, 0.78, 0.30), "larga": 2.4, "gravedad": 4.0, "tapa": 0.1})
	# llega: revienta y el suelo queda ardiendo
	var pi := _piso(a)
	_suelo(b, 0, 1.20, 3.3, d, pi, {"color": Color(1.0, 0.30, 0.05), "claro": Color(1.0, 0.80, 0.32), "giro": _azar.randf() * TAU})
	_suelo(b, 1, 1.75, 0.50, d, pi, {"corre": Vector2(0.2, 1.65), "tarda": 0.34, "ancho": 0.40, "color": Color(1.0, 0.36, 0.06), "claro": Color(1.0, 0.86, 0.46)})
	_malla(b, _bola(), _mat(S_FUEGO, {"modo": 1, "ruido": T_RUIDO, "vida": 0.46, "corre": Vector2(0.16, 0.86)}), 0.46, d, a)
	_part(b, DESTELLO, 1, 0.26, d, {"en": a, "tam": Vector2(2.3, 2.3), "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.92, 0.64), "aparece": Vector2(0.04, 0.15), "tapa": 0.2})
	_part(b, LLAMA, 40, 0.66, d, {"en": a, "aro": 0.15, "vel": Vector2(1.4, 5.0), "sube": Vector2(0.2, 4.0), "tam": Vector2(0.40, 0.80), "crece": Vector2(1.0, 0.5), "color": Color(1.0, 0.62, 0.16), "al_final": Color(0.60, 0.05, 0.04, 1.0), "arrastre": 4.2, "gira": 0.25, "tapa": 0.40})
	_part(b, HUMO, 11, 1.15, d + 0.10, {"en": a, "aro": 0.25, "vel": Vector2(0.5, 1.6), "sube": Vector2(0.8, 2.0), "tam": Vector2(0.42, 0.70), "crece": Vector2(0.5, 1.6), "color": Color(0.48, 0.38, 0.40, 0.42), "sortea": 2.0, "gira": 0.15, "aparece": Vector2(0.10, 0.30), "tapa": 1.0, "capa": 2})
	_part(b, CHISPA, 26, 0.75, d, {"en": a, "aro": 0.10, "vel": Vector2(1.6, 4.6), "sube": Vector2(1.6, 5.2), "tam": Vector2(0.08, 0.16), "color": Color(1.0, 0.82, 0.36), "larga": 3.0, "gravedad": 9.0, "arrastre": 1.4, "tapa": 0.1})
	_llamas(b, pi, 0.78, 19, d + 0.05, 2.8, Vector2(0.42, 1.05))
	_part(b, SUAVE, 16, 1.5, d + 0.3, {"en": pi + Vector3.UP * 0.1, "ancho": 1.5, "hondo": 1.5, "dir": Vector3.UP, "abre": 0.3, "vel": Vector2(0.4, 1.1), "tam": Vector2(0.035, 0.07), "color": Color(1.0, 0.62, 0.20), "retardo": 1.5, "ladeo": 0.25, "titila": 0.4, "arrastre": 0.4, "tapa": 0.0})
	_luz(b, 0.45, d, a + Vector3.UP * 0.4, Color(1.0, 0.62, 0.30), 4.2, 5.0)
	_luz(b, 2.6, d + 0.15, pi + Vector3.UP * 0.5, Color(1.0, 0.45, 0.16), 1.3, 3.2, 0.5)
	var quien := _a_quien()
	b.avisos.append([d, func() -> void:
		mago.suena(&"brasa_impacto", 0.95, a)
		mago.avisa(&"brasa", a, quien[0]), false])
	b.avisos.append([d + 0.12, func() -> void: mago.suena(&"brasa_arde", 0.5, pi), false])
	_fin(b)


## Llamas paradas en el suelo, cada una con su tamaño y su momento.
func _llamas(b: Dictionary, en: Vector3, radio: float, n: int, delay: float, vida: float, tam: Vector2) -> void:
	n = _n(n)
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	for i in n:
		var a := i * 2.39996 + _azar.randf() * 0.4
		var r := radio * sqrt((i + 0.4) / n)
		var p := _piso(en + Vector3(sin(a) * r, 0, cos(a) * r))
		var al := lerpf(tam.y, tam.x, r / radio) * _azar.randf_range(0.85, 1.15)
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * al), p - en))
		cu.append(Color(_azar.randf(), _azar.randf() * 0.25, vida * _azar.randf_range(0.62, 1.0), _azar.randf_range(0.80, 1.10)))
	_muchas(b, _cuadro(), tr, cu, [], _mat(S_LLAMA, {"ruido": T_RUIDO, "vida": vida}), vida + 0.3, delay, 5).position = en


# ------------------------------------------------------------------ COPO: un copo gigante crece en su cola, sale girando como un disco, pega, y vuelve a su mano
func _copo_forma() -> void:
	var b := _nace()
	var es := _e()
	var m := _mat(S_HIELO, {"modo": 0})
	var n := _malla(b, forma("Copo"), m, 0.57, 0.0)
	var g := _mat(S_GIRO, {"modo": 0})
	var di := _malla(b, _disco(), g, 0.57, 0.0)
	b.hace.append([0.0, 0.57, func(t: float) -> void:
		var u := smoothstep(0.0, 0.42, t)
		var f := 4.0 * t + 34.0 * t * t
		var up := (Vector3.UP + _lado() * 0.5).normalized()
		var ba := Basis(up.cross(_frente()).normalized(), up, _frente()).orthonormalized() * Basis(Vector3.UP, f)
		var p := _prisma_lugar()
		n.global_transform = Transform3D(ba.scaled(Vector3.ONE * es * 0.50 * u * (1.0 + 0.10 * sin(t * 30.0) * u)), p)
		di.global_transform = Transform3D(ba.scaled(Vector3.ONE * es * 0.50 * u), p)
		m.set_shader_parameter("brillo", 0.8 * (1.0 - u) + 0.5 * smoothstep(0.42, 0.56, t))
		g.set_shader_parameter("fuerza", smoothstep(0.15, 0.55, t))])
	_sigue(b, _part(b, COPO, 16, 0.46, 0.0, {"aro": 0.75 * es, "alto": 0.5 * es, "vel": Vector2(0.0, 0.2), "tam": Vector2(0.07, 0.15) * es, "color": Color(0.80, 0.95, 1.0), "gira": 0.5, "iman": 1.0, "remolino": 0.5, "retardo": 0.22, "aparece": Vector2(0.2, 0.85), "crece": Vector2(1.2, 0.4), "tapa": 0.3}), _prisma_lugar, true)
	_sigue(b, _part(b, HUMO, 7, 0.60, 0.05, {"aro": 0.20 * es, "vel": Vector2(0.2, 0.6), "sube": Vector2(-0.5, 0.0), "tam": Vector2(0.24, 0.40) * es, "crece": Vector2(0.5, 1.4), "color": Color(0.84, 0.95, 1.0, 0.45), "sortea": 2.0, "gira": 0.2, "aparece": Vector2(0.2, 0.4), "tapa": 0.8, "retardo": 0.25}), _prisma_lugar)
	_fin(b)


func _copo() -> void:
	var b := _nace()
	var es := _e()
	var de := _prisma_lugar()
	var a := _blanco(0.42)
	var f := a - de
	f.y = 0.0
	var L := maxf(f.length(), 0.5)
	f = f / L
	var la := Vector3.UP.cross(f)
	var pi := _piso(a)
	var h := pi.y + 0.42
	var fin := a + f * 0.95
	fin.y = h
	var ma: Vector3 = mago.global_transform * Vector3(0.30, 0.56, 0.52)
	var c1 := _curva([de, Vector3(de.x, lerpf(de.y, h, 0.75), de.z) + f * L * 0.42 + la * 0.30 * L, Vector3(a.x, h, a.z) + la * 0.10, fin])
	var c2 := _curva([fin, Vector3(a.x, h, a.z) - la * 0.24, Vector3(de.x, lerpf(ma.y, h, 0.6), de.z) + f * L * 0.45 - la * 0.32 * L, ma])
	var l1 := c1.get_baked_length()
	var l2 := c2.get_baked_length()
	var donde := func(t: float) -> Vector3:
		if t < IDA: return c1.sample_baked(l1 * (1.0 - pow(1.0 - t / IDA, 1.45)))
		return c2.sample_baked(l2 * pow(clampf((t - IDA) / VUELTA, 0.0, 1.0), 1.35))
	var ca: Array[Vector3] = []
	var t1 := 0.0
	var t2 := IDA
	for i in 41:
		var t := (IDA + VUELTA) * i / 40.0
		var p: Vector3 = donde.call(t)
		ca.append(p)
		var q := Vector2(p.x - a.x, p.z - a.z).length()
		if t <= IDA and q < Vector2(ca[roundi(t1 / (IDA + VUELTA) * 40.0)].x - a.x, ca[roundi(t1 / (IDA + VUELTA) * 40.0)].z - a.z).length(): t1 = t
		if t > IDA and (t2 == IDA or q < Vector2(ca[roundi(t2 / (IDA + VUELTA) * 40.0)].x - a.x, ca[roundi(t2 / (IDA + VUELTA) * 40.0)].z - a.z).length()): t2 = t
	var T := IDA + VUELTA
	var m := _mat(S_HIELO, {"modo": 0})
	var n := _malla(b, forma("Copo"), m, T + 0.66, 0.0)
	var g := _mat(S_GIRO, {"modo": 0})
	var di := _malla(b, _disco(), g, T, 0.0)
	var luz := _luz(b, T + 0.1, 0.0, de, CELESTE, 1.3, 3.0, 0.0)
	b.hace.append([0.0, T + 0.66, func(t: float) -> void:
		var p: Vector3 = donde.call(minf(t, T))
		var v: Vector3 = donde.call(minf(t + 0.02, T)) - donde.call(maxf(minf(t + 0.02, T) - 0.04, 0.0))
		var esc := lerpf(0.50, 0.80, smoothstep(0.0, 0.12, t)) * lerpf(1.0, 0.31, smoothstep(IDA + 0.22, T, t))
		var gi := 15.0 * t + 6.0
		var mano: Vector3 = mago.hueso("Mano_R") + (Vector3.UP * 0.21 + _lado() * 0.10 + _frente() * 0.10) * es
		if t > T:                                             # en la mano: se para derecho como una flor, gira despacito y se derrite
			var w := t - T
			p = mano
			esc = 0.31 * 0.80 * (1.0 + 0.22 * exp(-w * 9.0) * cos(w * 24.0)) * (1.0 - smoothstep(0.40, 0.64, w))
			gi = 15.0 * T + 6.0 + 2.4 * w
			v = Vector3.ZERO
		else: p = p.lerp(mano, smoothstep(T - 0.16, T, t))
		var curva: float = clampf(la.dot(v.normalized()) if v.length() > 0.001 else 0.0, -1.0, 1.0)
		var up := (Vector3.UP - la * 0.45 * curva * signf(IDA - t)).normalized()
		up = up.lerp((_frente() + _lado() * 0.35).normalized(), smoothstep(T - 0.18, T + 0.05, t)).normalized()
		var x := up.cross(f if absf(up.dot(f)) < 0.7 else Vector3.UP).normalized()
		var ba := Basis(x, up, x.cross(up)) * Basis(Vector3.UP, gi)
		n.global_transform = Transform3D(ba.scaled(Vector3.ONE * es * esc), p)
		di.global_transform = Transform3D(ba.scaled(Vector3.ONE * es * esc * 1.14), p)
		m.set_shader_parameter("brillo", 0.6 * exp(-t * 7.0) + 0.7 * exp(-absf(t - t1) * 16.0) + 0.7 * exp(-absf(t - t2) * 16.0))
		if luz: luz.global_position = p])
	_part(b, COPO, 34, 0.80, 0.02, {"lista": ca, "orden": 1.0, "retardo": T, "riega": 0.26 * es, "vel": Vector2(0.1, 0.5), "sube": Vector2(-0.1, 0.4), "tam": Vector2(0.07, 0.16) * es, "color": Color(0.86, 0.97, 1.0), "gira": 0.6, "gravedad": 0.7, "ladeo": 0.15, "aparece": Vector2(0.06, 0.4), "tapa": 0.35})
	_part(b, HUMO, 22, 0.70, 0.02, {"lista": ca, "orden": 1.0, "retardo": T, "riega": 0.10 * es, "vel": Vector2(0.1, 0.3), "sube": Vector2(-0.4, 0.0), "tam": Vector2(0.30, 0.46) * es, "crece": Vector2(0.6, 1.4), "color": Color(0.80, 0.93, 1.0, 0.34), "sortea": 2.0, "gira": 0.2, "aparece": Vector2(0.1, 0.3), "tapa": 0.7, "capa": 2})
	for i in 6:                                               # la escarcha que va dejando en el pasto
		var t := T * (i + 0.8) / 7.5
		_suelo(b, 2, 0.52 + 0.10 * _azar.randf(), 1.9, t, _piso(donde.call(t)), {"tarda": 0.35, "giro": _azar.randf() * TAU, "color": Color(0.62, 0.88, 1.0), "claro": Color(0.98, 1.0, 1.0), "fuerza": 0.75})
	for i in 2:
		var t: float = [t1, t2][i]
		var gr := 1.0 if i == 0 else 0.75
		var q := Vector3(a.x, h + 0.05, a.z)
		_part(b, DESTELLO, 1, 0.22, t, {"en": q, "tam": Vector2(1.9, 1.9) * gr, "crece": Vector2(0.5, 1.1), "color": Color(0.90, 1.0, 1.0), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
		_part(b, ARO, 1, 0.30, t, {"en": q, "tam": Vector2(1.7, 1.7) * gr, "crece": Vector2(0.2, 1.0), "color": Color(0.56, 0.88, 1.0), "aparece": Vector2(0.02, 0.2), "tapa": 0.3})
		_esquirlas(b, q, roundi(11 * gr), t, Vector2(1.4, 3.6), Vector2(1.6, 4.2), Vector2(0.16, 0.34) * gr, 0.85, pi.y)
		_part(b, COPO, 12, 0.75, t, {"en": q, "aro": 0.15, "vel": Vector2(1.0, 2.8), "sube": Vector2(0.4, 2.2), "tam": Vector2(0.10, 0.20), "color": Color(0.90, 1.0, 1.0), "gira": 0.7, "gravedad": 2.4, "arrastre": 2.6, "tapa": 0.35})
		_luz(b, 0.30, t, q, Color(0.66, 0.90, 1.0), 2.4 * gr, 3.4)
	_suelo(b, 2, 1.25, 3.4, t1, pi, {"tarda": 0.40, "giro": _azar.randf() * TAU, "color": Color(0.52, 0.84, 1.0), "claro": Color(0.98, 1.0, 1.0)})
	_part(b, COPO, 12, 1.4, t1 + 0.25, {"en": pi + Vector3.UP * 0.15, "ancho": 1.3, "hondo": 1.3, "alto": 0.3, "dir": Vector3.UP, "abre": 0.4, "vel": Vector2(0.10, 0.35), "tam": Vector2(0.05, 0.10), "color": Color(0.86, 0.97, 1.0), "retardo": 1.6, "ladeo": 0.2, "gira": 0.4, "arrastre": 0.5, "tapa": 0.3})
	var flor := func() -> Vector3: return mago.hueso("Mano_R") + (Vector3.UP * 0.21 + _lado() * 0.10 + _frente() * 0.10) * es
	_sigue(b, _part(b, DESTELLO, 5, 0.40, T, {"aro": 0.24 * es, "alto": 0.4 * es, "tam": Vector2(0.16, 0.30) * es, "color": Color(0.90, 1.0, 1.0), "retardo": 0.35, "tapa": 0.2}), flor)
	_sigue(b, _part(b, COPO, 12, 0.60, T + 0.46, {"aro": 0.12 * es, "vel": Vector2(0.3, 0.9), "sube": Vector2(0.1, 0.9), "tam": Vector2(0.06, 0.11) * es, "color": Color(0.90, 1.0, 1.0), "gira": 0.6, "gravedad": 1.2, "tapa": 0.4}), flor)
	var quien := _a_quien()
	b.avisos.append([t1, func() -> void:
		mago.suena(&"copo_corta", 0.9, a)
		mago.avisa(&"copo", a, quien[0], 0), false])
	b.avisos.append([t2, func() -> void:
		mago.suena(&"copo_corta", 0.7, a)
		mago.avisa(&"copo", a, quien[0], 1), false])
	_fin(b)


func _esquirlas(b: Dictionary, en: Vector3, n: int, delay: float, sale: Vector2, sube: Vector2, tam: Vector2, vida: float, piso: float) -> void:
	for j in 3:
		var tr: Array[Transform3D] = []
		var cu: Array[Color] = []
		for i in maxi(1, roundi(_n(n) / 3.0)):
			var a := _azar.randf() * TAU
			var v := Vector3(sin(a), 0, cos(a)) * _azar.randf_range(sale.x, sale.y) + Vector3.UP * _azar.randf_range(sube.x, sube.y)
			tr.append(Transform3D(Basis.from_euler(Vector3(_azar.randf(), _azar.randf(), _azar.randf()) * TAU).scaled(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), v * 0.03))
			cu.append(Color(v.x, v.y, v.z, _azar.randf()))
		_muchas(b, forma("Esquirla_%d" % (j + 1)), tr, cu, [], _mat(S_HIELO, {"modo": 1, "vida": vida, "piso": piso}), vida, delay, 1).position = en


# ------------------------------------------------------------------ CENTELLA: la cola por encima de la cabeza, como un escorpión, y el rayo salta de uno a otro
func _centella_carga() -> void:
	var b := _nace()
	var es := _e()
	var de: Array[String] = ["Cresta_1", "Cresta_2", "Cresta_3", "Cresta_4", "Cola_4", "Cola_8", "Sombrero_3", "Lobulo_R_Punta", "Lobulo_L_Punta"]
	for i in _n(5):
		var r := _rayo(b, Vector3.ZERO, Vector3.ONE, 0.03 * i, 0.53 - 0.03 * i, 0.013 * es, 0, {"quiebre": 0.22, "fuerza": 0.95})
		var u := [-1]
		var q := [de[_azar.randi() % de.size()], "Prisma"]
		b.hace.append([0.0, 0.53, func(t: float) -> void:
			var k := int(t * 15.0 + i * 0.37)
			if k != u[0]:
				u[0] = k
				q[0] = de[(k * 7 + i * 5) % de.size()]
				q[1] = "Prisma" if (k + i) % 3 != 0 else de[(k * 3 + i * 2 + 4) % de.size()]
			r.set_shader_parameter("a", mago.hueso(q[0], Vector3(0, 0.05, 0)))
			r.set_shader_parameter("b", mago.hueso(q[1]))
			r.set_shader_parameter("fuerza", 0.95 if (k * 5 + i * 3) % 4 != 0 else 0.0)])
	_suelo(b, 5, 1.15 * es, 0.56, 0.0, _piso(mago.global_position), {"color": Color(1.0, 0.76, 0.14), "claro": Color(1.0, 1.0, 0.84), "fuerza": 0.8})
	_part(b, CHISPA, 22, 0.40, 0.0, {"en": _piso(mago.global_position) + Vector3.UP * 0.04, "aro": 0.60 * es, "dir": Vector3.UP, "abre": 0.12, "vel": Vector2(0.8, 2.6), "tam": Vector2(0.05, 0.10) * es, "larga": 3.2, "color": Color(1.0, 0.90, 0.40), "retardo": 0.30, "arrastre": 1.0, "tapa": 0.1})
	_sigue(b, _part(b, SUAVE, 14, 0.34, 0.05, {"aro": 0.55 * es, "alto": 0.6 * es, "tam": Vector2(0.07, 0.13) * es, "color": Color(1.0, 0.94, 0.50), "iman": 1.0, "retardo": 0.26, "remolino": 0.35, "aparece": Vector2(0.2, 0.9), "crece": Vector2(1.0, 0.4), "tapa": 0.1}), _prisma_lugar, true)
	var g := _mat(S_GIRO, {"modo": 1, "color": Color(1.0, 0.82, 0.20), "claro": Color(1.0, 1.0, 0.90)})
	var fl := _malla(b, _cuadro(), g, 0.56, 0.0)
	b.hace.append([0.0, 0.56, func(t: float) -> void:
		fl.global_position = _prisma_lugar()
		fl.scale = Vector3.ONE * es * (0.35 + 1.0 * smoothstep(0.10, 0.52, t)) * (0.85 + 0.15 * sin(t * 70.0))
		g.set_shader_parameter("fase", t * 9.0)
		g.set_shader_parameter("fuerza", smoothstep(0.02, 0.35, t))])
	_fin(b)


func _centella() -> void:
	var b := _nace()
	var es := _e()
	var l: Array = [mago.enemigo if mago._vale(mago.enemigo) else mago.punto(null, 0.45)]
	for q in mago.encadena:
		if mago._vale(q) and l.size() < 5: l.append(q)
	var de := _prisma_lugar()
	_part(b, DESTELLO, 1, 0.24, 0.0, {"en": de, "tam": Vector2(1.7, 1.7) * es, "crece": Vector2(0.6, 1.1), "color": Color(1.0, 1.0, 0.80), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_part(b, CHISPA, 16, 0.42, 0.0, {"en": de, "aro": 0.05, "vel": Vector2(1.4, 4.0) * es, "sube": Vector2(-1.0, 3.0), "tam": Vector2(0.06, 0.12) * es, "larga": 3.0, "color": Color(1.0, 0.90, 0.40), "gravedad": 6.0, "tapa": 0.1})
	_luz(b, 0.34, 0.0, de, Color(1.0, 0.92, 0.55), 3.4, 5.0)
	for i in l.size():
		var a: Vector3 = mago.punto(l[i], 0.50)
		var t := 0.075 * i
		var gr := 1.0 if i == 0 else 0.80
		_rayo(b, de, a, t, 0.40, 0.055 * gr, 5 if i == 0 else 3, {"quiebre": 0.085 if i == 0 else 0.13, "comba": 0.0 if i == 0 else 0.22})
		_pulso_rayo(b, de, a, t + 0.17, 0.30, 0.042 * gr)
		var pi := _piso(a)
		_part(b, DESTELLO, 1, 0.26, t, {"en": a, "tam": Vector2(2.0, 2.0) * gr, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 1.0, 0.82), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
		_part(b, RAYITO, 9, 0.34, t, {"en": a, "aro": 0.30, "alto": 0.5, "vel": Vector2(0.6, 1.8), "sube": Vector2(-0.4, 1.2), "tam": Vector2(0.26, 0.44) * gr, "color": Color(1.0, 0.88, 0.30), "gira": 1.0, "retardo": 0.16, "titila": 0.6, "tapa": 0.25})
		_part(b, CHISPA, 18, 0.55, t, {"en": a, "aro": 0.08, "vel": Vector2(1.6, 4.4), "sube": Vector2(0.6, 4.2), "tam": Vector2(0.07, 0.13), "larga": 3.4, "color": Color(1.0, 0.92, 0.46), "gravedad": 9.0, "arrastre": 1.4, "tapa": 0.1})
		_suelo(b, 5, 1.25 * gr, 0.55, t, pi, {"color": Color(1.0, 0.76, 0.14), "claro": Color(1.0, 1.0, 0.86)})
		_suelo(b, 0, 0.55 * gr, 1.8, t, pi, {"color": Color(1.0, 0.60, 0.10), "claro": Color(1.0, 0.95, 0.60), "giro": _azar.randf() * TAU})
		_luz(b, 0.36, t, a, Color(1.0, 0.90, 0.50), 3.0 * gr, 3.8)
		for j in _n(3):                                       # se queda tiritando: arquitos que lo recorren
			var r := _rayo(b, a, a, t + 0.10, 0.62, 0.016, 0, {"quiebre": 0.24, "fuerza": 0.9})
			var sitio := [mago.punto(l[i], 0.0)]
			b.hace.append([t + 0.10, t + 0.72, func(s: float) -> void:
				var k := floorf(s * 17.0) + j * 5.0
				var x := fposmod(sin(k * 12.9 + j) * 437.5, 1.0) * TAU
				var y := fposmod(sin(k * 7.3 + j * 2.0) * 911.3, 1.0)
				if mago._vale(l[i]): sitio[0] = mago.punto(l[i], 0.0)
				var ce: Vector3 = sitio[0]
				r.set_shader_parameter("a", ce + Vector3(sin(x) * 0.34, 0.12 + y * 0.6, cos(x) * 0.34))
				r.set_shader_parameter("b", ce + Vector3(sin(x + 2.2) * 0.34, 0.75 - y * 0.5, cos(x + 2.2) * 0.34))
				r.set_shader_parameter("fuerza", 0.9 if int(k) % 4 != 1 else 0.0)])
		b.avisos.append([t, func() -> void:
			if i > 0: mago.suena(&"centella_salta", 0.75, a)
			mago.avisa(&"centella", a, l[i], i), false])
		de = a
	_fin(b)


## El segundo golpe del mismo rayo, más fino: por eso parpadea.
func _pulso_rayo(b: Dictionary, de: Vector3, a: Vector3, delay: float, vida: float, ancho: float) -> void:
	_rayo(b, de, a, delay, vida, ancho, 2, {"quiebre": 0.10})


# ------------------------------------------------------------------ PRISMA: luz blanca, el prisma la parte en tres colores, y los tres pegan juntos
func _prisma_junta() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	_suelo(b, 4, 1.45 * es, 2.45, 0.0, _piso(mago.global_position), {"tarda": 0.7})
	for i in 3:                                               # cada gema suelta su color, que da vueltas hasta meterse en el prisma
		var co: Color = [ROJO.lerp(NARANJA, 0.35), CELESTE, AMARILLO][i]
		var bo: Array[Node3D] = []
		for j in 6: bo.append(_part(b, SUAVE if j > 0 else DESTELLO, 1, 0.80, 0.0, {"tam": Vector2.ONE * es * [0.95, 0.42, 0.34, 0.27, 0.20, 0.14][j], "color": co.lightened(0.12 if j == 0 else 0.0), "aparece": Vector2(0.08, 0.90), "tapa": 0.1}))
		b.hace.append([0.0, 0.80, func(t: float) -> void:
			for j in bo.size():
				var u := clampf((t - 0.028 * j) / 0.66, 0.0, 1.0)
				u = u * u * (3.0 - 2.0 * u)
				var p := _gema(i).lerp(_prisma_lugar(), u)
				var x := u * TAU * 1.6 + i * TAU / 3.0
				p += (Vector3.UP * cos(x) + _lado() * sin(x)) * 0.42 * es * sin(PI * minf(u * 1.15, 1.0)) + Vector3.UP * 0.22 * es * sin(PI * u)
				bo[j].global_position = p])
		_sigue(b, _part(b, ARO, 1, 0.30, 0.0, {"tam": Vector2(0.34, 0.34) * es, "crece": Vector2(0.2, 1.0), "color": co, "aparece": Vector2(0.05, 0.2), "tapa": 0.2}), _gema.bind(i))
		_sigue(b, _part(b, ARO, 1, 0.30, 0.58 + 0.05 * i, {"tam": Vector2(0.80, 0.80) * es, "crece": Vector2(0.2, 1.0), "color": co, "aparece": Vector2(0.05, 0.2), "tapa": 0.2}), _prisma_lugar)
	_haz(b, 5, 0.030 * es, 0.34, 1.84, func() -> Vector3: return mago.hueso("Chispa_Luz"), _prisma_lugar, LUZ, 1.0)
	# el prisma parte la luz en tres: cada rayo le rodea la cabeza por un lado, y él los junta delante de las manos
	for i in 3: _haz(b, 5, 0.034 * es, 0.58 + 0.05 * i, 1.61 - 0.05 * i, _prisma_lugar, _foco, [ROJO.lerp(NARANJA, 0.35), CELESTE, AMARILLO][i], 1.0, 0.14, [Vector3(-0.62, 0.10, 0), Vector3(0.62, 0.10, 0), Vector3(0, 0.62, 0)][i] * es)
	var g := _mat(S_GIRO, {"modo": 1, "arco": 1.0})
	var fl := _malla(b, _cuadro(), g, 0.30, 0.60, Vector3.ZERO, 8)
	b.hace.append([0.60, 0.90, func(t: float) -> void:
		fl.global_position = _foco()
		fl.scale = Vector3.ONE * es * (0.2 + 1.25 * smoothstep(0.0, 0.28, t)) * (0.9 + 0.1 * sin(t * 60.0))
		g.set_shader_parameter("fase", t * 9.0)
		g.set_shader_parameter("fuerza", smoothstep(0.0, 0.12, t))])
	_sigue(b, _part(b, SUAVE, 18, 0.26, 0.58, {"aro": 0.55 * es, "alto": 0.5 * es, "tam": Vector2(0.08, 0.15) * es, "colores": TODOS, "iman": 1.0, "retardo": 0.12, "aparece": Vector2(0.2, 0.9), "tapa": 0.1}), _foco, true)
	_sigue(b, _part(b, SUAVE, 20, 0.40, 0.25, {"aro": 0.70 * es, "alto": 0.7 * es, "tam": Vector2(0.06, 0.12) * es, "colores": TODOS, "iman": 1.0, "retardo": 0.42, "remolino": 0.5, "aparece": Vector2(0.2, 0.9), "tapa": 0.1}), _prisma_lugar, true)
	_part(b, ESTRELLA, 12, 0.9, 0.10, {"en": _piso(mago.global_position) + Vector3.UP * 0.05, "aro": 1.0 * es, "dir": Vector3.UP, "abre": 0.15, "vel": Vector2(0.5, 1.3), "tam": Vector2(0.06, 0.11) * es, "colores": TODOS, "gira": 0.6, "retardo": 0.9, "arrastre": 0.6, "aparece": Vector2(0.15, 0.5), "tapa": 0.6})
	_fin(b)


func _prisma() -> void:
	var b := _nace()
	b["rayo"] = true
	var es := _e()
	var a := _blanco(0.50)
	var pi := _piso(a)
	var de := _foco
	var quien := _a_quien()
	var lugar := [a, 0.0]
	var ha := func() -> Vector3: return lugar[0]
	b.hace.append([0.0, RAYO_DURA + 0.1, func(t: float) -> void:      # el rayo sigue al enemigo si se corre
		if mago._vale(quien[0]): lugar[0] = (lugar[0] as Vector3).lerp(mago.punto(quien[0], 0.50), 1.0 - exp(-9.0 * (t - float(lugar[1]))))
		lugar[1] = t])
	var ra := 0.105 * es + 0.075
	_haz(b, 0, ra * 1.55, 0.0, RAYO_DURA, de, ha, Color.WHITE, 1.0, 0.09)
	_haz(b, 1, ra * 0.42, 0.0, RAYO_DURA, de, ha, Color.WHITE, 1.0, 0.09)
	for i in 3: _haz(b, 2 + i, ra * 0.26, 0.0, RAYO_DURA, de, ha, [ROJO.lerp(NARANJA, 0.3), CELESTE, AMARILLO][i], 1.0, 0.13)
	var g1 := _mat(S_GIRO, {"modo": 1, "arco": 1.0})
	var f1 := _malla(b, _cuadro(), g1, RAYO_DURA, 0.0)
	var g2 := _mat(S_GIRO, {"modo": 1, "arco": 1.0})
	var f2 := _malla(b, _cuadro(), g2, RAYO_DURA, 0.07)
	var l1 := _luz(b, RAYO_DURA + 0.2, 0.0, _foco(), Color(1.0, 0.95, 0.90), 2.4, 4.2, 0.2)
	b.hace.append([0.0, RAYO_DURA, func(t: float) -> void:
		var q := smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(RAYO_DURA - 0.10, RAYO_DURA, t))
		f1.global_position = _foco()
		f1.scale = Vector3.ONE * es * (1.45 + 0.18 * sin(t * 41.0)) * (0.4 + 0.6 * q)
		f2.global_position = lugar[0]
		f2.scale = Vector3.ONE * (1.9 + 0.26 * sin(t * 37.0)) * (0.4 + 0.6 * q)
		if l1: l1.light_color = Color.from_hsv(fposmod(t * 0.9, 1.0), 0.45, 1.0)
		for g in [g1, g2]:
			g.set_shader_parameter("fase", t * 7.0)
			g.set_shader_parameter("fuerza", q)])
	# mientras quema: gotas de pintura que saltan para todos lados
	_sigue(b, _part(b, GOTA, 60, 0.70, 0.08, {"aro": 0.12, "vel": Vector2(1.4, 4.4), "sube": Vector2(0.6, 4.6), "tam": Vector2(0.09, 0.20), "colores": TODOS, "retardo": RAYO_DURA - 0.15, "gravedad": 9.5, "arrastre": 1.0, "larga": 1.25, "aparece": Vector2(0.03, 0.75), "tapa": 1.0}), ha)
	_sigue(b, _part(b, SUAVE, 30, 0.36, 0.08, {"aro": 0.10, "vel": Vector2(0.8, 3.0), "sube": Vector2(-0.4, 2.4), "tam": Vector2(0.18, 0.40), "colores": TODOS, "retardo": RAYO_DURA - 0.1, "tapa": 0.1}), ha)
	for i in 5:
		var t := 0.10 + 0.255 * i
		_sigue(b, _part(b, ARO, 1, 0.34, t, {"tam": Vector2(1.9, 1.9), "crece": Vector2(0.15, 1.0), "color": TODOS[(i * 2) % 7], "aparece": Vector2(0.02, 0.2), "tapa": 0.25}), ha)
		b.avisos.append([t, func() -> void: mago.avisa(&"prisma", lugar[0], quien[0], i), false])
	_suelo(b, 3, 1.55, 4.6, 0.30, pi, {"giro": _azar.randf() * TAU, "tinta": TODOS})
	var l2 := _luz(b, RAYO_DURA + 0.1, 0.05, a + Vector3.UP * 0.3, Color(1.0, 0.86, 1.0), 2.6, 4.0, 0.25)
	if l2: b.hace.append([0.05, RAYO_DURA + 0.1, func(_t: float) -> void: l2.global_position = lugar[0] + Vector3.UP * 0.3])
	b.avisos.append([RAYO_DURA, func() -> void: _prisma_estalla(lugar[0], quien), false])
	_fin(b)


## Y al final revienta, donde esté el enemigo en ese momento.
func _prisma_estalla(a: Vector3, quien: Array) -> void:
	var b := _nace()
	var pi := _piso(a)
	var f := 0.0
	_malla(b, _bola(), _mat(S_ESFERA, {"modo": 0, "celdas": T_CELDAS, "vida": 0.62, "corre": Vector2(0.25, 1.95)}), 0.62, f, a)
	_malla(b, _bola(), _mat(S_ESFERA, {"modo": 0, "celdas": T_CELDAS, "vida": 0.50, "corre": Vector2(0.15, 1.25), "fuerza": 0.8}), 0.50, f + 0.10, a)
	_part(b, DESTELLO, 1, 0.34, f, {"en": a, "tam": Vector2(3.4, 3.4), "crece": Vector2(0.4, 1.1), "color": Color(1.0, 0.98, 1.0), "aparece": Vector2(0.04, 0.2), "tapa": 0.2})
	_part(b, GOTA, 46, 0.95, f, {"en": a, "aro": 0.12, "vel": Vector2(1.8, 5.6), "sube": Vector2(1.6, 6.2), "tam": Vector2(0.11, 0.25), "colores": TODOS, "gravedad": 10.5, "arrastre": 0.9, "larga": 1.25, "aparece": Vector2(0.03, 0.8), "tapa": 1.0})
	_part(b, ESTRELLA, 18, 1.25, f, {"en": a, "aro": 0.10, "vel": Vector2(0.8, 3.0), "sube": Vector2(1.4, 4.4), "tam": Vector2(0.10, 0.20), "colores": TODOS, "gravedad": 3.6, "arrastre": 1.8, "gira": 1.2, "aparece": Vector2(0.03, 0.6), "tapa": 0.8})
	_part(b, HUMO, 12, 1.1, f + 0.03, {"en": a, "aro": 0.35, "vel": Vector2(0.8, 2.2), "sube": Vector2(0.2, 1.4), "tam": Vector2(0.50, 0.85), "crece": Vector2(0.5, 1.4), "colores": TODOS, "alfa": 0.40, "sortea": 2.0, "gira": 0.15, "aparece": Vector2(0.08, 0.25), "tapa": 0.75, "capa": 2})
	for i in 3: _suelo(b, 1, 2.7, 0.62, f + 0.07 * i, pi, {"corre": Vector2(0.2, 2.6 - 0.35 * i), "tarda": 0.44, "ancho": 0.42, "color": [ROJO, AMARILLO, CELESTE][i], "claro": Color.WHITE})
	for i in _n(6):
		var an := i * TAU / 6.0 + _azar.randf() * 0.7
		var q := _piso(a + Vector3(sin(an), 0, cos(an)) * _azar.randf_range(1.2, 2.1))
		_suelo(b, 3, _azar.randf_range(0.35, 0.62), 3.4, f + 0.32 + 0.07 * _azar.randf(), q, {"giro": _azar.randf() * TAU, "tinta": _baraja(TODOS)})
	_luz(b, 0.55, f, a + Vector3.UP * 0.4, Color(1.0, 0.95, 1.0), 5.0, 6.0)
	b.avisos.append([f, func() -> void:
		mago.suena(&"prisma_estalla", 1.0, a)
		mago.avisa(&"prisma", a, quien[0], 9), false])
	_fin(b)


# ------------------------------------------------------------------ LENGÜETAZO: le chupa el color al enemigo
func _lengua() -> void:
	var b := _nace()
	var es := _e()
	var de := _boca()
	var v := (_blanco(0.5) - de).normalized()
	_part(b, CHISPA, 9, 0.20, 0.0, {"en": de + v * 0.2, "ancho": 0.3 * es, "alto": 0.25 * es, "dir": v, "abre": 0.05, "vel": Vector2(3.0, 6.5), "tam": Vector2(0.10, 0.17) * es, "larga": 3.4, "color": Color(1.0, 0.92, 0.96, 0.7), "tapa": 0.4, "retardo": 0.04})
	_part(b, ARO, 1, 0.22, 0.0, {"en": de + v * 0.12, "tam": Vector2(0.42, 0.42) * es, "crece": Vector2(0.3, 1.0), "color": Color(1.0, 0.86, 0.92, 0.8), "tapa": 0.4})
	_fin(b)


func _chupa() -> void:
	var b := _nace()
	var es := _e()
	var a: Vector3 = _blanco(0.5) if mago._vale(mago.enemigo) else mago.hueso("Lengua_Punta", Vector3(0, 0, 0.05))
	var fi: Dictionary = Colores.dato(mago.nombre_robado())
	var cs: Array[Color] = []
	for q in ["fondo", "dibujo", "fondo", "punta"]: cs.append(Color(str(fi[q])))
	_part(b, ARO, 1, 0.26, 0.0, {"en": a, "tam": Vector2(0.95, 0.95), "crece": Vector2(0.15, 1.0), "color": cs[0].lightened(0.3), "aparece": Vector2(0.02, 0.2), "tapa": 0.6})
	_part(b, DESTELLO, 1, 0.18, 0.0, {"en": a, "tam": Vector2(1.0, 1.0), "crece": Vector2(0.5, 1.1), "color": Color(1.0, 1.0, 0.96), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
	_part(b, GOTA, 14, 0.42, 0.0, {"en": a, "aro": 0.05, "vel": Vector2(0.8, 2.4), "sube": Vector2(0.6, 2.6), "tam": Vector2(0.07, 0.14), "colores": cs, "gravedad": 8.0, "larga": 1.2, "aparece": Vector2(0.03, 0.7), "tapa": 1.0})
	# el color sale del enemigo y corre por la lengua hasta la boca
	var tr := _part(b, GOTA, 26, 0.26, 0.02, {"en": a, "aro": 0.26, "alto": 0.55, "vel": Vector2(0.0, 0.3), "sube": Vector2(-0.1, 0.3), "tam": Vector2(0.09, 0.17), "crece": Vector2(1.0, 0.5), "colores": cs, "iman": 1.0, "retardo": 0.12, "larga": 1.5, "aparece": Vector2(0.10, 0.92), "tapa": 0.95})
	var tr2 := _part(b, SUAVE, 16, 0.26, 0.02, {"en": a, "aro": 0.26, "alto": 0.55, "tam": Vector2(0.10, 0.18), "colores": cs, "iman": 1.0, "retardo": 0.14, "aparece": Vector2(0.10, 0.92), "tapa": 0.2})
	b.hace.append([0.0, 0.45, func(_t: float) -> void:
		for q in [tr, tr2]: ((q as GeometryInstance3D).material_override as ShaderMaterial).set_shader_parameter("centro", _boca())])
	_sigue(b, _part(b, DESTELLO, 3, 0.34, 0.24, {"aro": 0.08 * es, "vel": Vector2(0.2, 0.7), "sube": Vector2(0.2, 0.8), "tam": Vector2(0.16, 0.28) * es, "color": cs[0].lightened(0.4), "retardo": 0.06, "tapa": 0.2}), _boca)
	b.avisos.append([0.0, func() -> void: mago.avisa(&"lenguetazo", a, mago.enemigo), false])
	_fin(b)


# ------------------------------------------------------------------ CAMUFLAJE: se borra, y deja la piel vacía parada en su lugar para que le peguen a ella
func _camufla() -> void:
	var b := _nace()
	var es := _e()
	var c: Vector3 = mago.hueso("Cuerpo")
	_malla(b, _bola(), _mat(S_ESFERA, {"modo": 1, "celdas": T_CELDAS, "vida": 0.70, "corre": Vector2(0.45, 1.05) * es}), 0.70, 0.0, c)
	var l: Array[Vector3] = []
	for q in ["Cola_10", "Cola_6", "Cola_2", "Cadera", "Cuerpo", "Pecho", "Cuello", "Cabeza", "Sombrero"]: l.append(mago.hueso(q) + Vector3.UP * 0.08 * es)
	_part(b, ESCAMA, 30, 0.95, 0.0, {"lista": l, "riega": 0.34 * es, "vel": Vector2(0.2, 0.8), "sube": Vector2(0.3, 1.2), "tam": Vector2(0.06, 0.12) * es, "colores": NACAR, "gira": 0.8, "retardo": 0.35, "ladeo": 0.25, "gravedad": -0.3, "crece": Vector2(1.0, 0.2), "aparece": Vector2(0.1, 0.5), "tapa": 0.8})
	_suelo(b, 1, 1.4 * es, 0.55, 0.0, _piso(mago.global_position), {"corre": Vector2(1.25, 0.15) * es, "tarda": 0.45, "ancho": 0.24, "color": Color(0.74, 0.86, 1.0), "claro": Color.WHITE, "fuerza": 0.8})
	_fin(b)
	if calidad < 3: _muda()


## La muda: una copia quieta de la pose de este momento, translúcida, que se deshace sola a los 3 segundos. El juego puede hacer que los enemigos le peguen a ella.
func _muda() -> void:
	var b := _nace()
	var sk: Skeleton3D = mago.esqueleto.duplicate()
	for q in sk.get_children():
		if not q is MeshInstance3D: q.queue_free()
	var m := _mat(S_MUDA, {"celdas": T_CELDAS, "celdas_n": T_CELDAS, "vida": 3.0})
	b.root.add_child(sk)
	sk.global_transform = mago.esqueleto.global_transform
	for i in sk.get_bone_count(): sk.set_bone_pose(i, mago.esqueleto.get_bone_pose(i))
	for q in sk.get_children():
		if q is MeshInstance3D:
			q.visible = str(q.name) == ("Piel" if calidad < 1 else "PielBaja")
			q.material_override = m
			q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.capas.append({"node": sk, "mat": m, "delay": 0.0, "dur": 3.0, "luz": 0.0, "tiembla": 0.0})
	_part(b, ESCAMA, 26, 0.9, 1.9, {"en": mago.hueso("Cuerpo"), "ancho": 0.7, "alto": 0.7, "hondo": 1.5, "dir": Vector3.UP, "abre": 0.7, "vel": Vector2(0.1, 0.5), "tam": Vector2(0.05, 0.10), "colores": NACAR, "gira": 0.8, "retardo": 0.9, "ladeo": 0.3, "gravedad": 1.4, "aparece": Vector2(0.1, 0.5), "tapa": 0.8})
	b["muda"] = true
	_fin(b)


func _reaparece() -> void:
	var b := _nace()
	var es := _e()
	var c: Vector3 = mago.hueso("Cuerpo")
	_malla(b, _bola(), _mat(S_ESFERA, {"modo": 1, "celdas": T_CELDAS, "vida": 0.50, "corre": Vector2(0.55, 1.35) * es}), 0.50, 0.0, c)
	_part(b, HUMO, 12, 0.70, 0.0, {"en": c, "aro": 0.35 * es, "vel": Vector2(0.8, 2.0) * es, "sube": Vector2(0.0, 1.0), "tam": Vector2(0.30, 0.50) * es, "crece": Vector2(0.5, 1.4), "colores": NACAR, "alfa": 0.7, "sortea": 2.0, "gira": 0.2, "aparece": Vector2(0.05, 0.2), "tapa": 0.9})
	_part(b, ESTRELLA, 14, 0.95, 0.05, {"en": c + Vector3.UP * 0.25 * es, "aro": 0.25 * es, "vel": Vector2(0.8, 2.2) * es, "sube": Vector2(1.6, 3.6), "tam": Vector2(0.09, 0.17) * es, "colores": TODOS, "gravedad": 4.6, "arrastre": 1.6, "gira": 1.0, "aparece": Vector2(0.04, 0.6), "tapa": 0.9})
	_part(b, DESTELLO, 6, 0.55, 0.10, {"en": c + Vector3.UP * 0.4 * es, "aro": 0.55 * es, "alto": 0.6 * es, "tam": Vector2(0.24, 0.44) * es, "color": Color(1.0, 0.98, 0.86), "retardo": 0.35, "tapa": 0.2})
	_suelo(b, 1, 1.6 * es, 0.50, 0.0, _piso(mago.global_position), {"corre": Vector2(0.3, 1.5) * es, "tarda": 0.38, "ancho": 0.30, "color": Color(0.80, 0.72, 1.0), "claro": Color.WHITE})
	_fin(b)


# ------------------------------------------------------------------ ESTORNUDO: ¡chís! y pintura para todos lados
func _estornudo() -> void:
	var b := _nace()
	var es := _e()
	var de := _boca()
	var v := (_frente() + Vector3.DOWN * 0.25).normalized()
	_part(b, GOTA, 64, 0.80, 0.0, {"en": de, "dir": v + Vector3.UP * 0.12, "abre": 0.62, "vel": Vector2(3.0, 10.5) * es, "tam": Vector2(0.09, 0.24) * es, "colores": TODOS, "gravedad": 7.0, "arrastre": 3.0, "larga": 1.35, "retardo": 0.09, "aparece": Vector2(0.03, 0.75), "tapa": 1.0})
	_part(b, HUMO, 9, 0.60, 0.0, {"en": de, "dir": v, "abre": 0.35, "vel": Vector2(1.5, 4.2) * es, "tam": Vector2(0.18, 0.32) * es, "crece": Vector2(0.4, 1.7), "colores": NACAR, "alfa": 0.6, "sortea": 2.0, "arrastre": 4.0, "aparece": Vector2(0.05, 0.2), "tapa": 0.8})
	_part(b, ESTRELLA, 5, 0.70, 0.02, {"en": de, "dir": v + Vector3.UP * 0.8, "abre": 0.6, "vel": Vector2(1.2, 3.0) * es, "tam": Vector2(0.09, 0.14) * es, "colores": TODOS, "gravedad": 4.0, "gira": 1.0, "tapa": 0.9})
	for i in _n(8):
		var q := _piso(mago.global_position + _frente() * _azar.randf_range(1.05, 2.7) * es + _lado() * _azar.randf_range(-0.8, 0.8) * es)
		_suelo(b, 3, _azar.randf_range(0.30, 0.62) * es, 3.2, 0.18 + 0.04 * i, q, {"giro": _azar.randf() * TAU, "tinta": _baraja(TODOS)})
	_fin(b)


# ------------------------------------------------------------------ lo de todos los días
func _destine() -> void:                                       # se le va el color: queda en un charquito debajo de él
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position) + _lado() * 0.12 * es
	_suelo(b, 3, 1.15 * es, 4.6, 0.0, p, {"giro": _azar.randf() * TAU, "tinta": [ROSA, CELESTE, AMARILLO, VERDE.lightened(0.2), VIOLETA.lightened(0.2), NARANJA], "fuerza": 0.95})
	b["charco"] = true
	_part(b, HUMO, 9, 0.60, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.45 * es, "vel": Vector2(0.8, 1.8), "sube": Vector2(0.1, 0.5), "tam": Vector2(0.24, 0.40) * es, "crece": Vector2(0.5, 1.4), "color": Color(0.86, 0.80, 0.82, 0.55), "sortea": 2.0, "tapa": 0.95})
	_part(b, GOTA, 14, 0.90, 0.05, {"en": mago.hueso("Cuerpo"), "ancho": 0.6 * es, "hondo": 1.0 * es, "alto": 0.2, "dir": Vector3.DOWN, "abre": 0.4, "vel": Vector2(0.0, 0.4), "tam": Vector2(0.05, 0.10) * es, "colores": TODOS, "gravedad": 4.0, "retardo": 0.6, "larga": 1.3, "aparece": Vector2(0.1, 0.8), "tapa": 1.0})
	_fin(b)


func _revive() -> void:                                        # y vuelve: la pintura se le junta y le sube
	for q in _vivos:
		if q.has("charco"): q.life = q.age
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_suelo(b, 3, 1.15 * es, 0.85, 0.0, p, {"giro": _azar.randf() * TAU, "tinta": [ROSA, CELESTE, AMARILLO, VERDE.lightened(0.2), VIOLETA.lightened(0.2), NARANJA], "al_reves": 1.0})
	_part(b, GOTA, 26, 0.60, 0.05, {"en": p + Vector3.UP * 0.05, "aro": 0.85 * es, "vel": Vector2(-0.3, 0.1), "sube": Vector2(0.8, 2.0), "tam": Vector2(0.06, 0.13) * es, "colores": TODOS, "iman": 1.0, "centro": mago.hueso("Cuerpo") + Vector3.UP * 0.25 * es, "remolino": 0.55, "retardo": 0.45, "larga": 1.3, "aparece": Vector2(0.12, 0.85), "tapa": 0.95})
	_suelo(b, 1, 1.4 * es, 0.55, 0.45, p, {"corre": Vector2(0.3, 1.25) * es, "tarda": 0.42, "ancho": 0.26, "color": ROSA, "claro": Color.WHITE})
	_part(b, DESTELLO, 6, 0.55, 0.45, {"en": mago.hueso("Cuerpo") + Vector3.UP * 0.3 * es, "aro": 0.5 * es, "alto": 0.5 * es, "tam": Vector2(0.20, 0.36) * es, "color": Color(1.0, 0.97, 0.88), "retardo": 0.3, "tapa": 0.2})
	_fin(b)


func _gotas() -> void:                                         # le pegan: saltan gotitas de color
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.global_transform * Vector3(0, 0.64, 0.80)
	_part(b, DESTELLO, 1, 0.20, 0.0, {"en": p, "tam": Vector2(0.95, 0.95) * es, "crece": Vector2(0.6, 1.1), "color": Color(1.0, 0.98, 0.92), "aparece": Vector2(0.05, 0.15), "tapa": 0.3})
	_part(b, GOTA, 16, 0.55, 0.0, {"en": p, "aro": 0.06, "vel": Vector2(1.0, 2.8), "sube": Vector2(0.8, 3.0), "tam": Vector2(0.06, 0.13) * es, "colores": NACAR + TODOS, "gravedad": 8.0, "larga": 1.25, "aparece": Vector2(0.03, 0.7), "tapa": 1.0})
	_part(b, ARO, 1, 0.24, 0.0, {"en": p, "tam": Vector2(0.80, 0.80) * es, "crece": Vector2(0.2, 1.0), "color": Color(1.0, 0.94, 1.0), "tapa": 0.4})
	_fin(b)


func _confeti() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Sombrero_2") + Vector3.UP * 0.1
	for q in [[ESTRELLA, 14, 0.10, 0.18], [ESCAMA, 16, 0.07, 0.12], [GOTA, 8, 0.06, 0.10]]:
		_part(b, q[0], q[1], 1.35, 0.0, {"en": p, "aro": 0.10 * es, "vel": Vector2(0.6, 2.0) * es, "sube": Vector2(1.6, 3.8), "tam": Vector2(q[2], q[3]) * es, "colores": TODOS, "gravedad": 3.6, "arrastre": 1.7, "gira": 1.4, "ladeo": 0.18, "aparece": Vector2(0.03, 0.72), "tapa": 1.0})
	_part(b, DESTELLO, 6, 0.6, 0.0, {"en": p, "aro": 0.35 * es, "tam": Vector2(0.24, 0.42) * es, "color": Color(1.0, 0.97, 0.84), "retardo": 0.4, "tapa": 0.2})
	_fin(b)


func _alegria() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Sombrero")
	_part(b, BURBUJA, 10, 1.35, 0.0, {"en": p, "aro": 0.42 * es, "vel": Vector2(0.1, 0.5), "sube": Vector2(0.4, 1.0), "tam": Vector2(0.09, 0.19) * es, "colores": TODOS, "retardo": 1.0, "ladeo": 0.18, "arrastre": 0.7, "gravedad": -0.2, "aparece": Vector2(0.12, 0.8), "tapa": 0.4})
	_part(b, ESTRELLA, 9, 0.85, 0.0, {"en": p, "aro": 0.35 * es, "vel": Vector2(0.4, 1.1), "sube": Vector2(0.8, 1.9), "tam": Vector2(0.07, 0.13) * es, "colores": TODOS, "retardo": 0.9, "gira": 1.0, "gravedad": 1.8, "tapa": 0.9})
	_fin(b)


func _enojo() -> void:                                         # vapor por la nariz
	var b := _nace()
	var es := _e()
	for s in [-1.0, 1.0]:
		_part(b, HUMO, 7, 0.62, 0.0, {"en": mago.hueso("Cabeza", Vector3(s * 0.05, 0.10, 0.54)), "dir": _lado() * s * 0.75 + _frente() * 0.9 + Vector3.UP * 0.25, "abre": 0.18, "vel": Vector2(1.4, 3.0) * es, "tam": Vector2(0.13, 0.22) * es, "crece": Vector2(0.3, 1.8), "color": Color(1.0, 0.92, 0.88, 0.75), "sortea": 2.0, "arrastre": 4.5, "retardo": 0.14, "tapa": 0.95})
	_part(b, LLAMA, 9, 0.45, 0.0, {"en": mago.hueso("Sombrero", Vector3(0, -0.05, -0.12)), "aro": 0.22 * es, "vel": Vector2(0.1, 0.4), "sube": Vector2(0.7, 1.6), "tam": Vector2(0.10, 0.18) * es, "color": Color(1.0, 0.50, 0.14), "al_final": Color(0.8, 0.05, 0.10, 1.0), "retardo": 0.4, "tapa": 0.3})
	_fin(b)


func _miedo() -> void:
	var b := _nace()
	var es := _e()
	for s in [-1.0, 1.0]:
		_part(b, GOTA, 4, 0.55, 0.0, {"en": mago.hueso("Cabeza", Vector3(s * 0.28, 0.28, 0.22)), "dir": _lado() * s + Vector3.UP * 0.9, "abre": 0.4, "vel": Vector2(0.9, 1.7) * es, "tam": Vector2(0.08, 0.13) * es, "color": Color(0.72, 0.92, 1.0), "gravedad": 3.6, "arrastre": 1.2, "retardo": 0.35, "larga": 1.2, "aparece": Vector2(0.1, 0.6), "tapa": 0.95})
	_fin(b)


func _pena() -> void:                                          # una nubecita que le llueve encima
	var b := _nace()
	var es := _e()
	var n := func() -> Vector3: return mago.hueso("Sombrero_2") + Vector3.UP * 0.52 * es
	_sigue(b, _part(b, HUMO, 8, 1.35, 0.0, {"ancho": 0.44 * es, "hondo": 0.24 * es, "alto": 0.07 * es, "tam": Vector2(0.28, 0.40) * es, "crece": Vector2(0.8, 1.1), "color": Color(0.52, 0.58, 0.76, 0.95), "sortea": 2.0, "aparece": Vector2(0.15, 0.78), "tapa": 1.0}), n)
	_sigue(b, _part(b, GOTA, 26, 0.42, 0.12, {"ancho": 0.44 * es, "hondo": 0.24 * es, "tam": Vector2(0.035, 0.055) * es, "color": Color(0.60, 0.84, 1.0), "gravedad": 5.0, "retardo": 0.95, "larga": 1.9, "arrastre": 0.0, "aparece": Vector2(0.1, 0.85), "tapa": 0.8}), n)
	_fin(b)


func _carinio() -> void:
	var b := _nace()
	var es := _e()
	_part(b, CORAZON, 6, 1.10, 0.0, {"en": mago.hueso("Sombrero", Vector3(0, 0.06, 0.10)), "ancho": 0.55 * es, "dir": Vector3.UP, "abre": 0.35, "vel": Vector2(0.45, 0.85), "tam": Vector2(0.11, 0.19) * es, "colores": [Color(1.0, 0.36, 0.52), Color(1.0, 0.56, 0.70), Color(1.0, 0.44, 0.44)], "retardo": 0.75, "ladeo": 0.10, "gira": 0.06, "crece": Vector2(0.35, 1.05), "aparece": Vector2(0.12, 0.6), "arrastre": 0.8, "tapa": 0.95})
	_fin(b)


func _sorpresa() -> void:
	var b := _nace()
	var es := _e()
	for i in 7:
		var a := (i - 3) * 0.40
		var d := (_lado() * sin(a) + Vector3.UP * cos(a)).normalized()
		_part(b, CHISPA, 1, 0.36, 0.0, {"en": mago.hueso("Sombrero", Vector3(0, 0.05, 0.05)) + d * 0.48 * es, "dir": d, "abre": 0.0, "vel": Vector2(1.2, 1.3) * es, "tam": Vector2(0.19, 0.19) * es, "color": TODOS[i].lightened(0.35), "larga": 1.6, "arrastre": 5.0, "aparece": Vector2(0.1, 0.35), "tapa": 0.7})
	_fin(b)


func _suenio() -> void:                                        # sueña en colores
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Cabeza", Vector3(0.10, 0.20, 0.45))
	_part(b, ZETA, 2, 1.40, 0.0, {"en": p, "dir": Vector3(0.35, 1.0, 0.1), "abre": 0.1, "vel": Vector2(0.40, 0.50), "tam": Vector2(0.09, 0.14) * es, "color": Color(0.88, 0.90, 1.0), "retardo": 0.5, "crece": Vector2(0.35, 1.25), "ladeo": 0.10, "arrastre": 0.4, "aparece": Vector2(0.15, 0.5), "tapa": 0.8})
	_part(b, BURBUJA, 3, 1.60, 0.1, {"en": p, "dir": Vector3(0.2, 1.0, 0.2), "abre": 0.3, "vel": Vector2(0.25, 0.45), "tam": Vector2(0.08, 0.17) * es, "colores": TODOS, "retardo": 0.8, "crece": Vector2(0.2, 1.1), "ladeo": 0.14, "arrastre": 0.3, "aparece": Vector2(0.15, 0.85), "tapa": 0.35})
	_fin(b)


func _cabezazo() -> void:                                      # Chispa le da en la nariz
	var b := _nace()
	var es := _e()
	var p := _boca() + Vector3.UP * 0.07 * es
	_part(b, DESTELLO, 1, 0.22, 0.0, {"en": p, "tam": Vector2(0.62, 0.62) * es, "crece": Vector2(0.5, 1.1), "color": Color(1.0, 0.98, 0.80), "aparece": Vector2(0.05, 0.2), "tapa": 0.2})
	_part(b, ESTRELLA, 5, 0.65, 0.0, {"en": p, "aro": 0.05, "vel": Vector2(0.5, 1.2), "sube": Vector2(0.8, 1.8), "tam": Vector2(0.07, 0.11) * es, "color": Color(1.0, 0.90, 0.40), "gira": 1.0, "gravedad": 3.0, "tapa": 0.9})
	_fin(b)


func _humito() -> void:                                        # se le escapa un hipo de humo
	var b := _nace()
	var es := _e()
	var p := _boca()
	_part(b, HUMO, 5, 0.95, 0.0, {"en": p, "dir": _frente() + Vector3.UP * 0.9, "abre": 0.2, "vel": Vector2(0.3, 0.8), "tam": Vector2(0.10, 0.18) * es, "crece": Vector2(0.4, 1.6), "color": Color(0.42, 0.38, 0.46, 0.6), "sortea": 2.0, "arrastre": 1.6, "retardo": 0.12, "aparece": Vector2(0.15, 0.35), "tapa": 0.95})
	_part(b, ARO, 1, 0.85, 0.05, {"en": p, "dir": _frente() + Vector3.UP * 0.7, "abre": 0.0, "vel": Vector2(0.55, 0.55), "tam": Vector2(0.26, 0.26) * es, "crece": Vector2(0.3, 1.1), "color": Color(0.62, 0.58, 0.66, 0.7), "arrastre": 1.2, "tapa": 0.9})
	_fin(b)


func _recoge() -> void:
	var b := _nace()
	var es := _e()
	var p: Vector3 = mago.hueso("Lengua_Punta")
	var q := _part(b, SUAVE, 12, 0.40, 0.0, {"en": p, "aro": 0.30 * es, "vel": Vector2(-0.2, 0.2), "sube": Vector2(0.3, 0.9), "tam": Vector2(0.06, 0.12) * es, "colores": TODOS, "iman": 1.0, "remolino": 0.4, "retardo": 0.08, "aparece": Vector2(0.1, 0.85), "tapa": 0.2})
	b.hace.append([0.0, 0.5, func(_t: float) -> void: (q.material_override as ShaderMaterial).set_shader_parameter("centro", _boca())])
	_sigue(b, _part(b, DESTELLO, 1, 0.26, 0.30, {"tam": Vector2(0.55, 0.55) * es, "crece": Vector2(0.4, 1.0), "color": Color(1.0, 0.98, 0.86), "aparece": Vector2(0.2, 0.3), "tapa": 0.2}), _boca)
	_fin(b)


func _polvito() -> void:
	if _vivos.size() > 14: return
	var b := _nace()
	var es := _e()
	_part(b, HUMO, 5, 0.40, 0.0, {"en": _piso(mago.global_position) + Vector3.UP * 0.05 - _frente() * 0.25 * es, "ancho": 0.45 * es, "hondo": 0.4 * es, "dir": -_frente() + Vector3.UP * 0.35, "abre": 0.35, "vel": Vector2(0.6, 1.8), "tam": Vector2(0.14, 0.24) * es, "crece": Vector2(0.5, 1.4), "color": Color(0.88, 0.84, 0.80, 0.55), "sortea": 2.0, "tapa": 0.95})
	_fin(b)


func _aterriza() -> void:
	var b := _nace()
	var es := _e()
	var p := _piso(mago.global_position)
	_part(b, HUMO, 11, 0.55, 0.0, {"en": p + Vector3.UP * 0.05, "aro": 0.40 * es, "vel": Vector2(1.2, 2.4) * es, "sube": Vector2(0.1, 0.5), "tam": Vector2(0.20, 0.34) * es, "crece": Vector2(0.5, 1.4), "color": Color(0.88, 0.84, 0.80, 0.70), "sortea": 2.0, "tapa": 0.95})
	_suelo(b, 1, 1.2 * es, 0.34, 0.0, p, {"corre": Vector2(0.35, 1.1) * es, "tarda": 0.28, "ancho": 0.20, "color": Color(0.90, 0.88, 0.92), "claro": Color.WHITE, "fuerza": 0.6})
	_fin(b)


# ------------------------------------------------------------------ las piezas con que se arman
func _nace() -> Dictionary:
	var r := Node3D.new()
	r.top_level = true
	add_child(r)
	r.global_transform = Transform3D.IDENTITY
	return {"root": r, "capas": [], "hace": [], "avisos": [], "age": 0.0, "life": 0.0}


func _fin(b: Dictionary) -> void:
	var v := 0.0
	for c in b.capas: v = maxf(v, c.delay + c.dur)
	for h in b.hace: v = maxf(v, h[1])
	for q in b.avisos: v = maxf(v, float(q[0]))
	b.life = v + 0.04
	while _vivos.size() >= 26:
		var x: Dictionary = _vivos.pop_front()
		_avisos(x, 1.0e9)
		if is_instance_valid(x.root): x.root.queue_free()
	_vivos.append(b)
	set_process(true)
	_anima(b, 0.0)


func _n(k: int) -> int: return maxi(1, roundi(k * [1.0, 0.75, 0.5, 0.3][clampi(calidad, 0, 3)]))


func _baraja(l: Array[Color]) -> Array[Color]:
	var r: Array[Color] = []
	var i := _azar.randi() % l.size()
	for k in 6: r.append(l[(i + (k / 3)) % l.size()] if k < 5 else l[(i + 2) % l.size()])
	return r


static func _mat(s: Shader, p: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = s
	for c in p: m.set_shader_parameter(c, p[c])
	return m


func _malla(b: Dictionary, malla: Mesh, mat: ShaderMaterial, dur: float, delay: float, en := Vector3.ZERO, orden := 4) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = malla
	_listo(n, mat, orden)
	b.root.add_child(n)
	n.position = en
	n.visible = false
	b.capas.append({"node": n, "mat": mat, "delay": delay, "dur": dur, "luz": 0.0, "tiembla": 0.0})
	return n


func _listo(n: GeometryInstance3D, mat: ShaderMaterial, orden: int) -> void:
	n.material_override = mat
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	n.sorting_offset = orden * 0.5
	n.custom_aabb = AABB(Vector3(-9, -4, -9), Vector3(18, 10, 18))


func _muchas(b: Dictionary, malla: Mesh, tr: Array, cu: Array, colores: Array, mat: ShaderMaterial, vida: float, delay: float, orden: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                                     # sin color por instancia, en Compatibility con INSTANCE_CUSTOM salen negras
	mm.use_custom_data = true
	mm.mesh = malla
	mm.instance_count = tr.size()
	for i in tr.size():
		mm.set_instance_transform(i, tr[i])
		mm.set_instance_custom_data(i, cu[i])
		mm.set_instance_color(i, colores[i] if i < colores.size() else Color.WHITE)
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	_listo(n, mat, orden)
	b.root.add_child(n)
	n.visible = false
	b.capas.append({"node": n, "mat": mat, "delay": delay, "dur": vida, "luz": 0.0, "tiembla": 0.0})
	return n


## Un puñado de dibujitos. p: en (o lista, un camino); aro o ancho/alto/hondo (cómo se reparten) y riega; dir + abre, o vel hacia afuera y sube; tam, color o
## colores, y todo lo que entiende particulas.gdshader. Todo en medidas del mundo.
func _part(b: Dictionary, celda: int, n: int, vida: float, delay: float, p: Dictionary) -> GeometryInstance3D:
	n = n if n < 3 else _n(n)
	var en: Vector3 = p.get("en", Vector3.ZERO)
	var lista: Array = p.get("lista", [])
	if not lista.is_empty(): en = lista[0]
	var aro: float = p.get("aro", 0.0)
	var caja := Vector3(p.get("ancho", 0.0), p.get("alto", 0.0), p.get("hondo", 0.0))
	var riega: float = p.get("riega", 0.0)
	var vel: Vector2 = p.get("vel", Vector2.ZERO)
	var sube: Vector2 = p.get("sube", Vector2.ZERO)
	var tam: Vector2 = p.get("tam", Vector2(0.1, 0.1))
	var abre: float = p.get("abre", 0.35)
	var orden: float = p.get("orden", 0.0)
	var colores: Array = p.get("colores", [])
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	var co: Array[Color] = []
	for i in n:
		var a := i * 2.39996 + _azar.randf_range(-0.3, 0.3)
		var af := Vector3(sin(a), 0, cos(a))
		var q := af * aro * _azar.randf_range(0.82, 1.12) + Vector3(_azar.randf_range(-0.5, 0.5), _azar.randf_range(-0.5, 0.5), _azar.randf_range(-0.5, 0.5)) * caja
		if riega > 0.0: q += Vector3(_azar.randf_range(-1, 1), _azar.randf_range(-1, 1), _azar.randf_range(-1, 1)) * riega
		if not lista.is_empty():
			var x := (float(i) / maxi(n - 1, 1) if orden > 0.0 else _azar.randf()) * (lista.size() - 1)
			var j := mini(int(x), lista.size() - 1)
			q += (lista[j] as Vector3).lerp(lista[mini(j + 1, lista.size() - 1)], x - j) - en
		var v: Vector3
		if p.has("dir"): v = ((p.dir as Vector3).normalized() + Vector3(_azar.randf_range(-1, 1), _azar.randf_range(-1, 1), _azar.randf_range(-1, 1)) * abre).normalized() * _azar.randf_range(vel.x, vel.y)
		else: v = af * _azar.randf_range(vel.x, vel.y) + Vector3(0, _azar.randf_range(sube.x, sube.y), 0)
		tr.append(Transform3D(Basis.from_scale(Vector3.ONE * _azar.randf_range(tam.x, tam.y)), q))
		cu.append(Color(v.x, v.y, v.z, (i + 0.5) / n if orden > 0.0 else _azar.randf()))
		var c: Color = colores[_azar.randi() % colores.size()] if not colores.is_empty() else p.get("color", Color.WHITE)
		c = c.lightened(_azar.randf_range(0.0, p.get("varia", 0.16)))
		if p.has("alfa"): c.a = p.alfa
		co.append(c)
	var re: float = p.get("retardo", 0.0)
	var m := _mat(S_PART, {"dibujo": dibujos, "celda": float(celda), "vida": vida, "orden": orden, "centro": p.get("centro", en), "aparece": p.get("aparece", Vector2(0.08, 0.35)), "tapa": p.get("tapa", 0.8), "retardo": re})
	for q in ["sortea", "arrastre", "gravedad", "crece", "larga", "gira", "ladeo", "remolino", "iman", "titila", "al_final"]:
		if p.has(q): m.set_shader_parameter(q, p[q])
	var g := _muchas(b, _cuadro(), tr, cu, co, m, vida + re, delay, p.get("capa", 7))
	g.position = en
	return g


## Lo lleva pegado a un lugar que se mueve. iman = true: además, ese lugar es el centro hacia donde se juntan.
func _sigue(b: Dictionary, n: GeometryInstance3D, donde: Callable, iman := false) -> void:
	b.hace.append([0.0, 9.0e8, func(_t: float) -> void:
		var p: Vector3 = donde.call()
		n.global_position = p
		if iman: (n.material_override as ShaderMaterial).set_shader_parameter("centro", p)])
	b.hace.back()[1] = b.capas.back().delay + b.capas.back().dur


func _suelo(b: Dictionary, dibujo: int, radio: float, vida: float, delay: float, en: Vector3, p: Dictionary) -> void:
	var q := {"dibujo": dibujo, "radio": radio, "vida": vida, "tarda": vida, "celdas": T_CELDAS, "ruido": T_RUIDO}
	if dibujo == 2: q["mapa"] = T_ESCARCHA
	if dibujo == 3: q["mapa"] = T_MANCHAS
	for k in p:
		if k == "tinta":
			var v := PackedVector3Array()
			for i in 6:
				var c := (p.tinta[i % p.tinta.size()] as Color).srgb_to_linear()
				v.append(Vector3(c.r, c.g, c.b))
			q["tinta"] = v
		else: q[k] = p[k]
	var malla: Mesh = _disco()
	if ground_height.is_valid() and calidad < 3: malla = _disco_relieve(en, radio)
	_malla(b, malla, _mat(S_SUELO, q), vida, delay, en + Vector3(0, 0.030 + 0.004 * dibujo, 0), -5 + dibujo)


func _luz(b: Dictionary, vida: float, delay: float, en: Vector3, color: Color, fuerza: float, alcance: float, tiembla := 0.0) -> OmniLight3D:
	if calidad > 1: return null
	var l := OmniLight3D.new()
	l.light_color = color
	l.omni_range = alcance
	l.light_energy = 0.0
	l.shadow_enabled = false
	b.root.add_child(l)
	l.position = en
	b.capas.append({"node": l, "mat": null, "delay": delay, "dur": vida, "luz": fuerza * 0.42, "tiembla": tiembla})
	return l


func _haz(b: Dictionary, modo: int, radio: float, delay: float, dur: float, de: Callable, a: Callable, color: Color, fuerza: float, llega := 0.10, comba := Vector3.ZERO) -> void:
	var m := _mat(S_HAZ, {"modo": modo, "radio": radio, "color": color, "ruido": T_RUIDO, "fuerza": 0.0, "comba": comba})
	var n := _malla(b, _tubo() if modo != 5 and calidad < 2 else _tubo_simple(), m, dur, delay, Vector3.ZERO, 6 if modo > 1 else (5 if modo == 0 else 7))
	b.hace.append([delay, delay + dur, func(t: float) -> void:
		var p: Vector3 = de.call()
		var d: Vector3 = a.call() - p
		if d.length_squared() < 0.000004: d = Vector3.BACK * 0.002      # recién sale: todavía no tiene largo
		var l := maxf(d.length(), 0.01)
		d /= d.length()
		n.global_transform = Transform3D(Basis.looking_at(-d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT), p)
		m.set_shader_parameter("largo", l)
		m.set_shader_parameter("avance", clampf(t / llega, 0.0, 1.03))
		var q := 1.0 - smoothstep(dur - 0.12, dur, t)
		m.set_shader_parameter("radio", radio * (0.15 + 0.85 * q) * (1.0 + 0.5 * exp(-t * 14.0)))
		m.set_shader_parameter("fuerza", fuerza * q)])


## Un rayo. ramas: cuántas le salen. Devuelve su material, para moverle las puntas.
func _rayo(b: Dictionary, de: Vector3, a: Vector3, delay: float, vida: float, ancho: float, ramas: int, p: Dictionary) -> ShaderMaterial:
	var m := _mat(S_RAYO, {"a": de, "b": a, "vida": vida, "ancho": ancho, "semilla": _azar.randf() * 90.0})
	for q in p: m.set_shader_parameter(q, p[q])
	var tr: Array[Transform3D] = []
	var cu: Array[Color] = []
	var L := de.distance_to(a)
	for i in (1 if ramas == 0 else 2) + _n(ramas) * (1 if ramas > 0 else 0):
		tr.append(Transform3D.IDENTITY)
		if i < (1 if ramas == 0 else 2): cu.append(Color(0, 0, 0, 0))
		else: cu.append(Color(_azar.randf_range(0.15, 0.80), _azar.randf_range(-1.0, 1.0), _azar.randf_range(-1.0, 1.0), L * _azar.randf_range(0.14, 0.30)))
	_muchas(b, _cinta(), tr, cu, [], m, vida, delay, 8).custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 800, 8000))
	return m


# ------------------------------------------------------------------ mallas (una sola vez para todas las mascotas)
static func forma(nombre: String) -> Mesh:
	if not _mallas.has(nombre):
		var n := FORMAS.instantiate()
		for q in n.find_children("*", "MeshInstance3D", true, false): _mallas[str(q.name)] = (q as MeshInstance3D).mesh
		n.free()
	return _mallas[nombre]


static func _cuadro() -> Mesh:
	if not _mallas.has("cuadro"): _mallas["cuadro"] = QuadMesh.new()          # de 1 x 1, mirando a +Z
	return _mallas["cuadro"]


## f(u, v) -> [punto, normal, uv]
static func _rejilla(clave: String, a: int, n: int, f: Callable) -> Mesh:
	if _mallas.has(clave): return _mallas[clave]
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for i in a + 1:
		for j in n + 1:
			var q: Array = f.call(float(i) / a, float(j) / n)
			v.append(q[0])
			nn.append(q[1])
			uv.append(q[2])
	for i in a:
		for j in n:
			var o := i * (n + 1) + j
			ix.append_array([o, o + 1, o + n + 1, o + 1, o + n + 2, o + n + 1])
	var s := []
	s.resize(Mesh.ARRAY_MAX)
	s[Mesh.ARRAY_VERTEX] = v
	s[Mesh.ARRAY_NORMAL] = nn
	s[Mesh.ARRAY_TEX_UV] = uv
	s[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s)
	if clave != "": _mallas[clave] = m
	return m


static func _disco() -> Mesh: return _rejilla("disco", 1, 1, func(u: float, w: float) -> Array: return [Vector3(u * 2.0 - 1.0, 0, w * 2.0 - 1.0), Vector3.UP, Vector2(u, w)])


func _disco_relieve(c: Vector3, radio: float) -> Mesh:
	var n := 12 if calidad < 2 else 7
	return _rejilla("", n, n, func(u: float, w: float) -> Array:
		var p := Vector3(u * 2.0 - 1.0, 0, w * 2.0 - 1.0)
		var y: float = ground_height.call(c.x + p.x * radio, c.z + p.z * radio)
		return [Vector3(p.x, clampf(y - c.y, -1.2, 1.2), p.z), Vector3.UP, Vector2(u, w)])


static func _bola() -> Mesh:
	return _rejilla("bola", 32, 16, func(u: float, w: float) -> Array:
		var p := Vector3(sin(u * TAU) * sin(w * PI), cos(w * PI), cos(u * TAU) * sin(w * PI))
		return [p, p, Vector2(u, w)])


## La gota de fuego: la cabeza hacia +Z y la cola larga hacia atrás.
static func _gota() -> Mesh:
	return _rejilla("gota", 20, 22, func(u: float, w: float) -> Array:
		var r := sqrt(maxf(0.0, 1.0 - pow(1.0 - w / 0.24, 2.0))) if w < 0.24 else pow(1.0 - (w - 0.24) / 0.76, 0.85)
		var d := Vector3(sin(u * TAU), cos(u * TAU), 0)
		return [d * r * 0.95 + Vector3(0, 0, 0.85 - 4.6 * w), (d + Vector3(0, 0, 0.9 - w * 2.0)).normalized(), Vector2(u, w)])


static func _corona_l() -> Mesh: return _rejilla("corona_l", 108, 16, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), w, cos(u * TAU)), Vector3(sin(u * TAU), 0, cos(u * TAU)), Vector2(u, w)])
static func _bolita_l() -> Mesh:
	return _rejilla("bolita_l", 12, 8, func(u: float, w: float) -> Array:
		var p := Vector3(sin(u * TAU) * sin(w * PI), cos(w * PI), cos(u * TAU) * sin(w * PI))
		return [p, p, Vector2(u, w)])
static func _tubo() -> Mesh: return _rejilla("tubo", 14, 96, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), cos(u * TAU), w), Vector3(sin(u * TAU), cos(u * TAU), 0), Vector2(u, w)])
static func _tubo_simple() -> Mesh: return _rejilla("tubo_simple", 8, 26, func(u: float, w: float) -> Array: return [Vector3(sin(u * TAU), cos(u * TAU), w), Vector3(sin(u * TAU), cos(u * TAU), 0), Vector2(u, w)])
static func _cinta() -> Mesh: return _rejilla("cinta", 44, 1, func(u: float, w: float) -> Array: return [Vector3(w - 0.5, 0, u), Vector3.UP, Vector2(u, w)])


## Las tres curvas del copo pasan por estos lugares, redondeando las esquinas.
static func _curva(p: Array) -> Curve3D:
	var c := Curve3D.new()
	c.bake_interval = 0.08
	for i in p.size():
		var a: Vector3 = p[maxi(i - 1, 0)]
		var d: Vector3 = p[mini(i + 1, p.size() - 1)]
		var t := (d - a) / 6.0
		c.add_point(p[i], -t, t)
	return c
